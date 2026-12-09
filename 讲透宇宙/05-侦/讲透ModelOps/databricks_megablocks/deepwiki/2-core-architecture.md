<!-- source: DeepWiki mcp.deepwiki.com · repo databricks/megablocks · page 2 Core Architecture · fetched 2026-11-28 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [media/dropping_end_to_end.png](media/dropping_end_to_end.png)
- [megablocks/layers/arguments.py](megablocks/layers/arguments.py)
- [megablocks/layers/dmoe.py](megablocks/layers/dmoe.py)
- [megablocks/layers/moe.py](megablocks/layers/moe.py)

</details>



## Purpose and Scope

This document details the fundamental architecture of MegaBlocks, explaining its core components and how they interact. MegaBlocks provides efficient implementations of Mixture of Experts (MoE) layers, focusing primarily on standard MoE and dropless MoE (dMoE) variants. The architecture enables efficient parallel training of large language models with MoE layers.

For specific implementations of different layer types, see [Layer Implementations](#3). For details on the parallelism strategies, see [Parallelism and Efficiency](#4).

## High-Level Architecture

MegaBlocks is structured around several core components that work together to implement efficient MoE computation.

```mermaid
graph TD
    subgraph "MegaBlocks Core"
        MoE["MoE Layer\n(moe.MoE)"]
        dMoE["dMoE Layer\n(dmoe.dMoE)"]
        Arguments["Configuration System\n(arguments.Arguments)"]
        ParallelMLP["Expert Computation\n(moe.ParallelMLP)"]
        ParallelDroplessMLP["Dropless Expert Computation\n(dmoe.ParallelDroplessMLP)"]
        Router["Router System\n(router.LearnedRouter)"]
    end

    subgraph "Backend Operations"
        SparseOps["Sparse Operations\n(ops.*)"]
        GathScatter["Gather/Scatter Operations\n(ops.*)"]
        Matrix["Sparse Matrix Representation\n(stk.Matrix)"]
    end

    MoE -->|"uses"| ParallelMLP
    MoE -->|"uses"| Router
    MoE -->|"configured by"| Arguments
    
    dMoE -->|"inherits from"| MoE
    dMoE -->|"overrides with"| ParallelDroplessMLP
    
    ParallelMLP -->|"uses"| GathScatter
    ParallelDroplessMLP -->|"inherits from"| ParallelMLP
    ParallelDroplessMLP -->|"uses"| SparseOps
    ParallelDroplessMLP -->|"uses"| Matrix
    
    Router -->|"configured by"| Arguments
```

Sources: [megablocks/layers/moe.py:31-475](), [megablocks/layers/dmoe.py:18-326](), [megablocks/layers/arguments.py:22-94]()

## Key Components

### MoE Layer

The standard Mixture of Experts (MoE) layer is implemented in the `MoE` class. It consists of:

1. **Router**: Determines which experts should process each token
2. **Experts**: Parallel MLPs that process assigned tokens
3. **Optional Shared Expert**: Processes all tokens regardless of router assignment

```mermaid
classDiagram
    class MoE {
        +router: LearnedRouter
        +experts: ParallelMLP
        +shared_expert: Optional[SharedExpert]
        +forward(x): Tensor
    }
    
    class ParallelMLP {
        +mlp: MLP
        +bias: Optional[Tensor]
        +forward_once(x, expert_weights, top_experts): Tuple[Tensor, Tensor]
        +parallel_forward_once(x, expert_weights, top_experts): Tuple[Tensor, Tensor]
        +forward(x, scores, expert_weights, top_experts): Tensor
    }
    
    MoE --> ParallelMLP: uses
    MoE --> LearnedRouter: uses
    MoE --> SharedExpert: optional
```

Sources: [megablocks/layers/moe.py:440-475](), [megablocks/layers/moe.py:96-437]()

### Token Routing Flow

The core of MoE operation is the routing of tokens to experts. The following diagram illustrates the data flow through an MoE layer:

```mermaid
flowchart LR
    Input["Input Tensor\n[seq_len, batch, hidden]"] --> Router["Router\nComputes token-expert affinities"]
    Router --> Scores["Scores\n[tokens, num_experts]"]
    Router --> Weights["Expert Weights\n[tokens, top_k]"]
    Router --> TopK["Top-K Experts\n[tokens, top_k]"]
    
    Scores --> LoadBalancingLoss["Load Balancing Loss"]
    Weights --> TokenRouting["Token Routing"]
    TopK --> TokenRouting
    
    TokenRouting --> ExpertComputation["Expert Computation\nParallelMLP"]
    Input --> ExpertComputation
    
    ExpertComputation --> Output["Output Tensor\n[seq_len, batch, hidden]"]
    
    subgraph "Optional Components"
        Input --> SharedExpert["Shared Expert"]
        SharedExpert --> Output
    end
```

Sources: [megablocks/layers/moe.py:425-475]()

### dMoE Layer

The dropless MoE (dMoE) layer extends the standard MoE by implementing a more efficient approach that avoids token dropping, using block-sparse operations.

```mermaid
classDiagram
    class MoE {
        +router: LearnedRouter
        +experts: ParallelMLP
        +forward(x): Tensor
    }
    
    class dMoE {
        +_init_experts_mlp(args): ParallelDroplessMLP
    }
    
    class ParallelMLP {
        +mlp: MLP
        +forward_once(x, expert_weights, top_experts): Tuple
    }
    
    class ParallelDroplessMLP {
        +mlp: SparseMLP/GroupedMLP
        +sparse_forward_once(x, expert_weights, top_experts): Tuple
        +grouped_forward_once(x, expert_weights, top_experts): Tuple
        +forward_once(x, expert_weights, top_experts): Tuple
    }
    
    MoE <|-- dMoE: extends
    ParallelMLP <|-- ParallelDroplessMLP: extends
    dMoE --> ParallelDroplessMLP: uses
```

Sources: [megablocks/layers/dmoe.py:18-326](), [megablocks/layers/dmoe.py:323-326]()

### dMoE Implementation Approaches

The dMoE layer supports two implementation approaches:

1. **Sparse Implementation**: Uses block-sparse matrices for efficient computation
2. **Grouped Implementation**: Uses grouped matrix multiplications

```mermaid
flowchart TD
    Input["Input Tensor"] --> Route["Route tokens to experts"]
    Route --> SparseOrGrouped{"mlp_impl?"}
    
    SparseOrGrouped -->|"sparse"| SparsePath["Sparse Implementation"]
    SparseOrGrouped -->|"grouped"| GroupedPath["Grouped Implementation"]
    
    SparsePath --> SparseForward["sparse_forward_once()"]
    SparseForward --> SparseTopo["Create sparse matrix topology"]
    SparseTopo --> SparseCompute["Compute with SparseMLP"]
    
    GroupedPath --> GroupedForward["grouped_forward_once()"]
    GroupedForward --> GroupedCompute["Compute with GroupedMLP"]
    
    SparseCompute --> Unroute["Un-route tokens to original positions"]
    GroupedCompute --> Unroute
    Unroute --> Output["Output Tensor"]
```

Sources: [megablocks/layers/dmoe.py:156-286]()

## Configuration System

MegaBlocks uses a centralized configuration system implemented through the `Arguments` class. This dataclass defines all parameters needed to configure MoE and dMoE layers.

### Key Configuration Categories

| Category | Description | Key Parameters |
|----------|-------------|----------------|
| Model | Basic model parameters | `hidden_size`, `ffn_hidden_size`, `num_layers`, `bias`, `activation_fn` |
| MoE | MoE-specific settings | `moe_num_experts`, `moe_top_k`, `moe_capacity_factor`, `moe_loss_weight` |
| Parallelism | Parallelization strategies | `moe_expert_model_parallelism`, `expert_parallel_group`, `pipeline_model_parallel_size` |
| Compute | Computation optimization | `memory_optimized_mlp`, `mlp_type`, `mlp_impl` |
| Initialization | Model initialization | `fp16`, `bf16`, `device`, `init_method` |
| Shared Expert | Shared expert settings | `shared_expert`, `shared_expert_hidden_size` |

Sources: [megablocks/layers/arguments.py:22-94]()

## Expert Parallelism

MegaBlocks implements expert model parallelism to distribute experts across multiple devices.

```mermaid
flowchart TB
    subgraph "Forward Pass with Expert Parallelism"
        LocalPermute["Local token permutation\nGroup tokens by target device"]
        AllToAll["All-to-all communication\nRoute tokens to correct devices"]
        LocalExpertPermute["Local expert permutation\nGroup tokens by expert assignment"]
        ComputeExperts["Compute expert MLPs"]
        ReversePermute["Reverse permutation and communication"]
    end
    
    LocalPermute --> AllToAll --> LocalExpertPermute --> ComputeExperts --> ReversePermute
```

Sources: [megablocks/layers/moe.py:237-423]()

## MoE vs. dMoE Architecture Comparison

The key architectural difference between MoE and dMoE lies in how tokens are processed:

| Feature | MoE | dMoE |
|---------|-----|------|
| Token Processing | May drop tokens based on capacity factor | Processes all tokens using block-sparse operations |
| Implementation | Uses `permute_and_compute` with token binning | Uses `sparse_forward_once` or `grouped_forward_once` |
| Expert Capacity | Defined by capacity factor | Automatically adjusted using padded bins |
| Memory Efficiency | Less memory efficient with high capacity factors | More memory efficient with block-sparse operations |
| Performance | Performance depends on capacity factor tuning | Consistent performance without capacity factor tuning |

Sources: [megablocks/layers/moe.py:132-208](), [megablocks/layers/dmoe.py:156-193](), [megablocks/layers/dmoe.py:239-280]()

## Load Balancing

MegaBlocks implements load balancing to ensure experts receive balanced token assignments:

```mermaid
flowchart LR
    Router["Router\nComputes token-expert affinities"] --> Scores["Expert Scores\n[tokens, num_experts]"]
    Router --> Assignments["Expert Assignments\n[tokens, top_k]"]
    
    Scores --> LoadBalancingLoss["Load Balancing Loss\nbalances expert utilization"]
    Assignments --> TokensPerExpert["Tokens Per Expert\nCounts tokens assigned to each expert"]
    
    TokensPerExpert --> LoadBalancingLoss
    LoadBalancingLoss --> LossWeight["Scaled by moe_loss_weight"]
    LossWeight --> TotalLoss["Added to model loss"]
```

Sources: [megablocks/layers/moe.py:17-89](), [megablocks/layers/moe.py:138-150]()

## Integration Points

MegaBlocks is designed to integrate with larger training frameworks, particularly Megatron-LM:

```mermaid
graph TD
    subgraph "MegaBlocks"
        MoE["MoE Layer"]
        dMoE["dMoE Layer"]
        Arguments["Arguments Configuration"]
    end
    
    subgraph "Megatron-LM"
        MegatronArgs["Megatron Arguments"]
        ModelParallel["Model Parallelism"]
        TrainingLoop["Training Loop"]
    end
    
    MegatronArgs -->|"from_megatron()"| Arguments
    ModelParallel -->|"expert_parallel_group"| MoE
    ModelParallel -->|"expert_parallel_group"| dMoE
    TrainingLoop -->|"forward/backward"| MoE
    TrainingLoop -->|"forward/backward"| dMoE
```

Sources: [megablocks/layers/arguments.py:95-100]()

---

