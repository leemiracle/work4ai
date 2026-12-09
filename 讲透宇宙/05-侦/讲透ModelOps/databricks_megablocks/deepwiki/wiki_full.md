# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [media/dropping_end_to_end.png](media/dropping_end_to_end.png)
- [megablocks/_version.py](megablocks/_version.py)
- [setup.py](setup.py)

</details>



This document provides an introduction to MegaBlocks, a lightweight library dedicated to efficient training of Mixture of Experts (MoE) models. It covers the library's purpose, core architecture, and high-level components. For detailed information about specific implementations, please refer to the respective component pages referenced throughout.

## What is MegaBlocks?

MegaBlocks is a library focused on efficient training of Mixture of Experts (MoE) models. Its primary innovation is the "dropless-MoE" (dMoE) implementation, which reformulates MoEs in terms of block-sparse operations. This approach allows processing all tokens without dropping any, while maintaining high computational efficiency. The library is tightly integrated with Megatron-LM to support distributed training with data, expert, and pipeline parallelism.

Sources: [README.md:1-5](), [megablocks/_version.py:1-6]()

## Key Features and Benefits

- **Efficient MoE Implementations**: Both standard MoE and dropless-MoE (dMoE) layers
- **Performance**: Up to 40% faster than other MoE implementations and 2.4x faster than dense Transformers
- **Simplified Training**: Removes the `capacity_factor` hyperparameter from MoE training
- **Parallelism Support**: Expert, data, and pipeline parallel training options
- **Memory Optimizations**: Specialized implementations for efficient memory usage

Sources: [README.md:7-11]()

## Architecture Overview

MegaBlocks is structured around several key components that work together to provide efficient MoE training.

### System Components

```mermaid
graph TD
    subgraph "MegaBlocks Library"
        MoELayers["MoE/dMoE Layers"]
        MLPVariants["MLP Variants"]
        RouterSystem["Router System"]
        ExpertParallelism["Expert Parallelism"]
        MemoryOpt["Memory Optimization"]
        BackendOps["Backend Operations"]
    end
    
    MoELayers --> MLPVariants
    MoELayers --> RouterSystem
    MoELayers --> ExpertParallelism
    MLPVariants --> MemoryOpt
    MLPVariants --> BackendOps
    
    subgraph "Integration Points"
        MegatronLM["Megatron-LM"]
        TrainingScripts["Training Scripts"]
        ExternalFrameworks["External Frameworks\n(vLLM, etc.)"]
    end
    
    MoELayers --> MegatronLM
    TrainingScripts --> MoELayers
    MoELayers --> ExternalFrameworks
```

MegaBlocks Architecture Diagram

Sources: [README.md:1-11](), [README.md:19-28]()

### Core Components Mapped to Code

```mermaid
classDiagram
    class MegaBlocks {
        Main library
    }
    
    class MoE {
        Standard MoE implementation
        +forward(x, ...)
    }
    
    class dMoE {
        Dropless MoE implementation
        +forward(x, ...)
    }
    
    class LearnedRouter {
        Routes tokens to experts
        +forward(x, ...)
    }
    
    class LoadBalancingLoss {
        Balances expert utilization
    }
    
    class MLPVariants {
        Various MLP implementations
    }
    
    class ExpertParallelism {
        Distributes experts across devices
    }
    
    MegaBlocks --> MoE
    MegaBlocks --> dMoE
    MoE --> LearnedRouter
    MoE --> LoadBalancingLoss
    dMoE --> LearnedRouter
    dMoE --> LoadBalancingLoss
    MoE --> MLPVariants
    dMoE --> MLPVariants
    MegaBlocks --> ExpertParallelism
    
    note for MoE "Implemented in megablocks/layers/moe.py"
    note for dMoE "Implemented in megablocks/layers/dmoe.py"
```

Core Components in Code

Sources: [README.md:3]()

## MoE vs. dMoE Implementation

MegaBlocks provides two primary MoE implementations:

1. **Standard MoE**: Traditional MoE implementation with token dropping, requiring a `capacity_factor` hyperparameter.
   
2. **Dropless MoE (dMoE)**: Novel implementation that processes all tokens without dropping any, using block-sparse operations for efficiency.

The dMoE implementation is a key innovation in MegaBlocks, delivering performance improvements while simplifying the training process by eliminating the need for token dropping strategies.

Sources: [README.md:3](), [README.md:8-11]()

## Installation and Dependencies

MegaBlocks can be installed with different feature sets depending on requirements:

| Installation Command | Features |
|----------------------|----------|
| `pip install megablocks` | Basic MegaBlocks functionality |
| `pip install megablocks[gg]` | Adds grouped GEMM support (recommended for Hopper GPUs) |
| `pip install megablocks[dev]` | Includes development and testing tools |
| `pip install megablocks[all]` | All features except testing-specific dependencies |

Core dependencies include:
- PyTorch ≥ 2.6.0
- Triton ≥ 3.2.0
- CUDA support for hardware acceleration

Sources: [README.md:13-28](), [setup.py:62-89]()

## Integration with Other Frameworks

MegaBlocks is designed to work with:

1. **Megatron-LM**: Primary integration for distributed training of large MoE models
2. **vLLM**: For inference with models like Mixtral-8x7B
3. Other frameworks through its Python API

The library provides various scripts for pre-training Transformer MoE and dMoE language models, particularly through the experiment launch scripts in the repository.

Sources: [README.md:5](), [README.md:17-19](), [README.md:29-31]()

## Data Flow in MoE Processing

```mermaid
flowchart LR
    Input["Input Tokens"] --> Router["LearnedRouter"]
    Router --> |"Expert Assignment\nGating Weights"| ExpertRouting["Token Routing"]
    ExpertRouting --> |"Routed Tokens"| ExpertMLPs["Expert MLPs"]
    ExpertMLPs --> |"Processed Tokens"| Combine["Output Combination"]
    Combine --> Output["Final Output"]
    
    Router --> LoadBalancingLoss["Load Balancing Loss"]
```

MoE Data Flow Diagram

Sources: [README.md:3-5]()

## Performance Characteristics

MegaBlocks offers substantial performance improvements:

- Up to **40%** faster than MoE implementations using Tutel
- Up to **2.4x** faster than dense Transformers trained with Megatron-LM
- Eliminating the `capacity_factor` hyperparameter simplifies training

These performance gains are achieved through specialized implementations focusing on efficient memory usage and computational optimizations, particularly for GPU acceleration.

Sources: [README.md:7-11]()

## Related Pages

For more detailed information about specific components:
- For standard MoE implementation details, see [Mixture of Experts (MoE)](#2.1)
- For dropless MoE implementation details, see [Dropless Mixture of Experts (dMoE)](#2.2)
- For parallelism strategies, see [Expert Model Parallelism](#4.1)
- For integration with training frameworks, see [Megatron-LM Integration](#6.1)

---

# Page: Core Architecture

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

# Page: Mixture of Experts (MoE)

# Mixture of Experts (MoE)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [megablocks/__init__.py](megablocks/__init__.py)
- [megablocks/layers/common.py](megablocks/layers/common.py)
- [megablocks/layers/moe.py](megablocks/layers/moe.py)
- [megablocks/layers/router.py](megablocks/layers/router.py)

</details>



This document details the standard Mixture of Experts (MoE) implementation in MegaBlocks, focusing on its architecture, token routing mechanism, and computational flow. For information about the dropless MoE variant, see [Dropless Mixture of Experts (dMoE)](#2.2).

## Overview

The Mixture of Experts (MoE) is a neural network architecture that employs multiple specialized "expert" networks (typically MLPs) and a router that determines which expert(s) should process each input token. This architecture increases model capacity without proportionally increasing computational costs, as only a subset of experts processes each token.

## Architecture

### MoE Components Diagram

```mermaid
flowchart TD
    Input["Input Tensor"] --> Router["LearnedRouter"]
    Router --> |"scores, expert_weights, top_experts"| ExpertComputation["ParallelMLP"]
    ExpertComputation --> Output["Output Tensor"]
    
    Input --> |"Optional"| SharedExpert["SharedExpert"]
    SharedExpert --> |"Optional"| Output
    
    ExpertComputation --> |"If training"| LoadBalancingLoss["Load Balancing Loss"]
    Router --> |"If training"| ZLoss["Router Z-Loss"]
```

Sources:
- [megablocks/layers/moe.py:440-475]()
- [megablocks/layers/router.py:61-114]()

### Class Diagram

```mermaid
classDiagram
    class MoE {
        +router: LearnedRouter
        +experts: ParallelMLP
        +shared_expert: Optional[SharedExpert]
        +forward(x): Tensor
    }
    
    class LearnedRouter {
        +layer: Linear
        +args: Arguments
        +forward(x): Tuple[Tensor, Tensor, Tensor]
        +jitter(x): Tensor
        +_top_k(scores): Tuple[Tensor, Tensor]
    }
    
    class ParallelMLP {
        +mlp: MLP
        +bias: Optional[Parameter]
        +forward(x, scores, expert_weights, top_experts): Tensor
        +forward_once(x, expert_weights, top_experts): Tuple[Tensor, Tensor]
        +parallel_forward_once(x, expert_weights, top_experts): Tuple[Tensor, Tensor]
    }
    
    MoE --> LearnedRouter: has
    MoE --> ParallelMLP: has
```

Sources:
- [megablocks/layers/moe.py:440-475]()
- [megablocks/layers/moe.py:96-438]()
- [megablocks/layers/router.py:61-114]()

## Implementation Details

### Token Routing Workflow

The MoE architecture in MegaBlocks follows these steps:

1. Input tokens are processed by the router to generate routing probabilities
2. Top-k experts are selected for each token
3. Tokens are sorted and binned based on their expert assignments
4. Tokens are gathered for parallel expert computation
5. After processing, outputs are scattered back to their original positions

```mermaid
sequenceDiagram
    participant I as "Input Tensor"
    participant R as "LearnedRouter"
    participant S as "Sorting & Binning"
    participant E as "Expert MLPs"
    participant O as "Output Tensor"
    
    I->>R: Pass tokens
    R->>R: Generate logits via linear projection
    R->>R: Apply softmax to get scores
    R->>R: Select top-k experts
    R->>S: Pass expert indices
    S->>S: Sort tokens by expert
    S->>S: Compute tokens per expert
    S->>S: Compute bin boundaries
    S->>E: Gather tokens by expert assignment
    E->>E: Process tokens through expert MLPs
    E->>O: Scatter outputs back to original positions
```

Sources:
- [megablocks/layers/router.py:92-114]()
- [megablocks/layers/moe.py:152-183]()
- [megablocks/layers/moe.py:185-207]()

### Router Implementation

The router is implemented as the `LearnedRouter` class. It uses a single linear layer to map the input hidden states to expert selection logits:

```mermaid
flowchart TD
    Input["Input Tensor [tokens, hidden_size]"] --> Jitter["Optional Jitter (Training Only)"]
    Jitter --> Linear["Linear Layer [hidden_size, num_experts]"]
    Linear --> Logits["Expert Logits"]
    Logits --> Softmax["Softmax"]
    Softmax --> Scores["Expert Scores [tokens, num_experts]"]
    Scores --> TopK["Top-K Selection"]
    TopK --> ExpertWeights["Expert Weights [tokens, top_k]"]
    TopK --> ExpertIndices["Expert Indices [tokens, top_k]"]
```

The router provides three outputs:
- `scores`: Probability distribution across all experts for each token
- `expert_weights`: Weights of the selected top-k experts for each token
- `top_experts`: Indices of the selected top-k experts for each token

Sources:
- [megablocks/layers/router.py:61-114]()

### Expert Computation

Expert computation is handled by the `ParallelMLP` class, which supports both local and distributed execution modes:

| Mode | Method | Description |
|------|--------|-------------|
| Local | `forward_once` | Processes tokens on a single device |
| Distributed | `parallel_forward_once` | Distributes experts across multiple devices |

The computation process involves:
1. Sorting tokens by expert assignment
2. Computing bin boundaries for expert-wise token grouping
3. Gathering tokens for each expert
4. Processing tokens through expert MLPs
5. Scattering processed tokens back to their original positions

Sources:
- [megablocks/layers/moe.py:96-438]()
- [megablocks/layers/moe.py:209-235]()
- [megablocks/layers/moe.py:237-423]()

### Expert Model Parallelism

For large-scale models, MegaBlocks implements expert model parallelism to distribute experts across multiple devices:

```mermaid
flowchart TD
    Input["Input Tokens"] --> LocalPermute["Local Permutation"]
    LocalPermute --> Repeat["Repeat for Hidden Sharding"]
    Repeat --> AllToAll1["All-to-All Communication"]
    AllToAll1 --> RemotePermute["Remote Expert Permutation"]
    RemotePermute --> ExpertCompute["Expert Computation"]
    ExpertCompute --> AllToAll2["All-to-All Communication"]
    AllToAll2 --> Reduce["Reduce Hidden Sharding Results"]
    Reduce --> FinalPermute["Final Permutation"]
    FinalPermute --> Output["Output Tokens"]
```

Expert model parallelism involves:
1. Permuting tokens locally to group by target device
2. Using All-to-All communication to transfer tokens to appropriate devices
3. Permuting tokens again on each device to group by expert
4. Processing tokens through local experts
5. Reversing the permutation and communication to regroup outputs

Sources:
- [megablocks/layers/moe.py:237-423]()

### Load Balancing

To ensure experts receive a balanced number of tokens, MegaBlocks implements a load balancing loss that penalizes uneven token distribution:

```mermaid
flowchart TD
    RouterScores["Router Scores"] --> TokensPerExpert["Tokens Per Expert Count"]
    TokensPerExpert --> DotProduct["Dot Product"]
    RouterScores --> AverageExpertScores["Average Expert Scores"]
    AverageExpertScores --> DotProduct
    DotProduct --> Scale["Scale by num_experts/(tokens*top_k)"]
    Scale --> LoadBalancingLoss["Load Balancing Loss"]
```

The load balancing loss calculation occurs in the `load_balancing_loss` method and is collected during training using the `save_load_balancing_loss` and `batched_load_balancing_loss` functions.

Sources:
- [megablocks/layers/moe.py:17-89]()
- [megablocks/layers/moe.py:138-150]()

### Z-Loss and Jittering

MegaBlocks implements two techniques to improve MoE training stability and performance:

1. **Z-Loss**: Penalizes large router logits to improve numerical stability
   ```python
   # Simplified Z-Loss calculation
   z_loss = torch.logsumexp(logits, dim=1).square().mean()
   ```

2. **Jittering**: Adds random noise to inputs during training to improve generalization
   ```python
   # Simplified jittering code
   noise = torch.rand(x.size(), dtype=x.dtype, device=x.device)
   x = x * (low + noise * (high - low))
   ```

Sources:
- [megablocks/layers/router.py:13-42]()
- [megablocks/layers/router.py:81-86]()
- [megablocks/layers/router.py:93-94]()

### Optional Shared Expert

MegaBlocks MoE optionally supports a shared expert that processes all tokens regardless of the router's decision:

```mermaid
flowchart LR
    Input["Input Tensor"] --> SharedExpert["Shared Expert"]
    Input --> Router["Router"]
    Router --> MLPExperts["MLP Experts"]
    SharedExpert --> Combine["Combine Outputs"]
    MLPExperts --> Combine
    Combine --> Output["Output Tensor"]
```

When enabled, the shared expert processes all tokens in parallel with the routed expert computation, and the results are combined.

Sources:
- [megablocks/layers/moe.py:451-454]()
- [megablocks/layers/moe.py:469-474]()

## Usage

The MoE layer is used in a model by:

1. Creating an `Arguments` object with MoE configuration
2. Initializing the MoE layer
3. Passing input tensors through the layer's forward method

```python
# Example usage (pseudocode)
args = Arguments(
    moe_num_experts=8,
    moe_top_k=2,
    moe_expert_model_parallelism=True,
    # other arguments...
)
moe_layer = MoE(args)
output = moe_layer(input_tensor)
```

Sources:
- [megablocks/layers/moe.py:440-475]()
- [megablocks/__init__.py:4-20]()

---

# Page: Dropless Mixture of Experts (dMoE)

# Dropless Mixture of Experts (dMoE)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [media/dropping_end_to_end.png](media/dropping_end_to_end.png)
- [megablocks/layers/dmoe.py](megablocks/layers/dmoe.py)
- [tests/layers/dmoe_test.py](tests/layers/dmoe_test.py)
- [tests/layers/moe_test.py](tests/layers/moe_test.py)

</details>



## Purpose

This document describes the Dropless Mixture of Experts (dMoE) implementation in MegaBlocks. dMoE is a key innovation that reformulates standard MoE computation using block-sparse operations, allowing all tokens to be processed without dropping, while maintaining high computational efficiency. For information about the standard Mixture of Experts implementation, see [Mixture of Experts (MoE)](#2.1).

## Overview

Dropless Mixture of Experts (dMoE) improves upon standard MoE architectures by eliminating the need for token dropping. In traditional MoE implementations, tokens are dropped when expert capacity is exceeded, which can harm model quality. dMoE solves this problem by using block-sparse operations that dynamically reshape computation based on token-to-expert assignments, ensuring all tokens are processed.

```mermaid
graph TD
    Input["Input Tensor"] --> Router["Router"]
    Router -->|"Expert Assignments"| TopK["Top-K Selection"]
    TopK --> Binning["Token Binning"]
    Binning --> PaddedGather["Padded Gather Operation"]
    PaddedGather --> BlockSparseMLP["Block-Sparse MLP Computation"]
    BlockSparseMLP --> PaddedScatter["Padded Scatter Operation"]
    PaddedScatter --> Output["Output Tensor"]
    
    subgraph "dMoE Key Components"
        BlockSparseMLP
        PaddedGather
        PaddedScatter
    end
```

Sources: [megablocks/layers/dmoe.py:13-327](), [README.md:1-11]()

## Key Differences from Standard MoE

dMoE differs from standard MoE in several important ways:

| Feature | Standard MoE | Dropless MoE (dMoE) |
|---------|-------------|---------------------|
| Token Handling | Drops tokens when expert capacity is exceeded | Processes all tokens without dropping |
| Capacity Factor | Requires tuning this hyperparameter | Eliminates this hyperparameter |
| Implementation | Dense matrix operations | Block-sparse matrix operations |
| Memory Efficiency | Can waste memory on padding | More memory efficient |
| Performance | Performance varies with capacity factor | Consistently high performance |

Sources: [README.md:9-11](), [megablocks/layers/dmoe.py:18-327]()

## Architecture and Implementation

dMoE is implemented through the `dMoE` class which extends the standard `MoE` class, and the `ParallelDroplessMLP` class which implements the core computational logic.

```mermaid
classDiagram
    class MoE {
        +forward(x)
        #_init_experts_mlp()
    }
    class dMoE {
        #_init_experts_mlp()
    }
    class ParallelMLP {
        +forward_once()
        +parallel_forward_once()
    }
    class ParallelDroplessMLP {
        +sparse_forward_once()
        +grouped_forward_once()
        +sparse_transpose()
        +topology()
        +indices_and_padded_bins()
    }
    
    MoE <|-- dMoE
    ParallelMLP <|-- ParallelDroplessMLP
    dMoE --> ParallelDroplessMLP : uses
```

Sources: [megablocks/layers/dmoe.py:18-327]()

### Core Components

The main components of dMoE are:

1. **Token Routing**: Similar to standard MoE, a router assigns tokens to experts.
2. **Padded Gathering**: Tokens are gathered according to expert assignments and padded to block boundaries.
3. **Block-Sparse Computation**: Computation is performed using block-sparse operations.
4. **Padded Scattering**: Results are scattered back to their original positions.

#### Block-Sparse Operations

dMoE uses block-sparse operations to efficiently compute expert functions without token dropping:

```mermaid
flowchart TD
    A["Input Tokens"] --> B["Sort by Expert Assignment"]
    B --> C["Pad to Block Boundaries"]
    C --> D["Create Sparse Matrix Topology"]
    D --> E["Block-Sparse MLP Computation"]
    E --> F["Un-route Tokens to Original Order"]
    F --> G["Output Tokens"]
    
    subgraph "Block-Sparse Processing"
        direction LR
        H["Row Indices"] <--> I["Column Indices"]
        I <--> J["Offsets"]
        H & I & J --> K["STK Matrix"]
    end
    
    D --> H
```

Sources: [megablocks/layers/dmoe.py:68-129]()

### Implementation Details

#### Sparse Matrix Topology

The `topology` method in `ParallelDroplessMLP` creates the sparse matrix structure needed for efficient computation:

```mermaid
flowchart LR
    A["padded_tokens"] --> B["Calculate block_rows"]
    C["ffn_hidden_size"] --> D["Calculate blocks_per_row"]
    B & D --> E["Calculate offsets"]
    F["padded_bins"] --> G["Generate column_indices"]
    E & G --> H["Create sparse matrix topology"]
    H --> I["Return STK Matrix"]
```

Sources: [megablocks/layers/dmoe.py:68-129]()

#### Sparse Forward Pass

The `sparse_forward_once` method handles the forward computation:

1. Flattens expert weights and assignments
2. Calculates token indices, bins, and padded bins
3. Gathers tokens based on expert assignments
4. Creates sparse matrix topology
5. Performs MLP computation using block-sparse operations
6. Scatters results back to original positions

Sources: [megablocks/layers/dmoe.py:156-193]()

#### Sparse Transpose Operation

The `sparse_transpose` method efficiently transposes the sparse matrix for backward computation:

```mermaid
flowchart TD
    A["Input: Sparse Matrix"] --> B["Sort row indices by column indices"]
    B --> C["Gather new column indices"]
    B --> D["Calculate new block offsets"]
    E["Calculate histogram of column indices"] --> F["Compute offsets using cumsum"]
    C & D & F --> G["Return transposed matrix components"]
```

Sources: [megablocks/layers/dmoe.py:35-66]()

## Integration and Usage

dMoE is integrated into MegaBlocks as a drop-in replacement for standard MoE layers. It can be used by simply creating a `dMoE` instance instead of an `MoE` instance:

```
args = Arguments(
    hidden_size=hidden_size,
    ffn_hidden_size=ffn_hidden_size,
    moe_num_experts=num_experts,
    moe_top_k=top_k,
    mlp_impl='sparse',  # or 'grouped'
    ...
)
dmoe_layer = dMoE(args)
```

dMoE supports both 'sparse' and 'grouped' MLP implementations, controlled via the `mlp_impl` argument:

1. **Sparse Implementation**: Uses block-sparse operations with STK (Sparse Tensor Kernels)
2. **Grouped Implementation**: Uses grouped GEMM operations, recommended for newer GPUs like Hopper generation

Sources: [megablocks/layers/dmoe.py:323-326](), [tests/layers/dmoe_test.py:47-100](), [README.md:23-25]()

## Performance Considerations

dMoE is designed for high performance and efficient memory usage:

- **Block Size**: Uses a block size of 128 for matrix operations, which balances computational efficiency and memory usage
- **Memory Optimization**: Avoids wasting memory on padding by aligning computations to block boundaries
- **Parallelism**: Supports expert parallelism for distributed training across multiple devices

According to benchmarks mentioned in the README, dMoE can outperform standard MoE implementations by up to 40% and accelerate training by up to 2.4x compared to dense Transformers.

Sources: [megablocks/layers/dmoe.py:24](), [README.md:7-11]()

## Implementation Notes

### Padding Mechanism

dMoE pads token counts to block boundaries to enable efficient block-sparse computation:

```mermaid
flowchart LR
    A["tokens_per_expert"] --> B["Round up to block size (128)"]
    B --> C["Calculate padded_bins using cumsum"]
    C --> D["Use padded_bins for gather/scatter operations"]
```

Without this padding, the sparse matrix operations would be inefficient or impossible.

Sources: [megablocks/layers/dmoe.py:144-149](), [megablocks/layers/dmoe.py:210-215]()

### Router Integration

dMoE uses the same router mechanism as standard MoE to assign tokens to experts. The router outputs:

1. Expert assignment probabilities (weights)
2. Top-k expert indices for each token

These outputs are then used by dMoE's specialized gather and scatter operations to route tokens efficiently.

Sources: [megablocks/layers/dmoe.py:161-162]()

## Conclusion

Dropless Mixture of Experts (dMoE) represents a significant advancement in MoE architecture, enabling more efficient and higher-quality model training by processing all tokens without dropping. By reformulating MoE computation in terms of block-sparse operations, dMoE eliminates the need for the capacity factor hyperparameter while maintaining or improving computational efficiency.

For information about how dMoE integrates with the broader MegaBlocks architecture, see [Core Architecture](#2).

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [megablocks/layers/arguments.py](megablocks/layers/arguments.py)
- [megablocks/layers/dmlp_registry.py](megablocks/layers/dmlp_registry.py)
- [megablocks/layers/sharedexpert_registry.py](megablocks/layers/sharedexpert_registry.py)

</details>



The Configuration System in MegaBlocks provides a centralized, consistent approach to configure all aspects of the framework's components. At its core is the `Arguments` dataclass, which defines and manages configuration parameters for model architecture, MoE behavior, parallelism strategies, compute optimizations, and more. This page documents the configuration system structure, parameter categories, and how it integrates with other components in MegaBlocks.

For information about specific MoE implementations that use this configuration system, see [Mixture of Experts (MoE)](#2.1) and [Dropless Mixture of Experts (dMoE)](#2.2).

## Arguments Class Overview

The `Arguments` class is a Python dataclass that serves as the single configuration point for MegaBlocks components. It encapsulates all necessary parameters with sensible defaults and provides validation mechanisms.

```mermaid
classDiagram
    class Arguments {
        +Model Parameters
        +MoE Parameters
        +Parallelism Parameters
        +Compute Parameters
        +Initialization Parameters
        +Benchmarking Parameters
        +Shared Expert Parameters
        +Router Z-loss Parameters
        +__post_init__()
    }
    
    class from_megatron {
        +Convert Megatron args to Arguments
    }
    
    Arguments -- from_megatron : "converts from"
```

Sources: [megablocks/layers/arguments.py:22-93]()

## Parameter Categories

The Arguments class organizes parameters into several logical categories:

### Model Architecture Parameters

These parameters define the basic structure of the neural network model.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| hidden_size | int | 1024 | Size of hidden layers |
| ffn_hidden_size | int | 4096 | Size of feed-forward network hidden layers |
| num_layers | int | 1 | Number of layers in the model |
| bias | bool | True | Whether to use bias in linear layers |
| return_bias | bool | True | Whether to return bias in certain operations |
| activation_fn | Callable | GELU(approx='tanh') | Activation function for neural network layers |

Sources: [megablocks/layers/arguments.py:24-30]()

### MoE-Specific Parameters

Parameters specifically related to Mixture of Experts configuration.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| moe_num_experts | int | 1 | Number of expert networks |
| moe_top_k | int | 1 | Number of experts each token is routed to |
| moe_capacity_factor | int | 1 | Scaling factor for expert capacity |
| moe_normalize_expert_weights | Optional[Union[int, float]] | None | Optional normalization for expert weights |
| moe_loss_weight | float | 0.1 | Weight for load balancing loss |
| moe_jitter_eps | Optional[float] | None | Optional jitter for expert assignment |
| moe_lbl_in_fp32 | bool | False | Whether to compute load balancing loss in FP32 |
| moe_zloss_weight | float | 0 | Weight for router Z-loss (1e-3 is recommended) |
| moe_zloss_in_fp32 | bool | False | Whether to compute Z-loss in FP32 |

Sources: [megablocks/layers/arguments.py:33-39](), [megablocks/layers/arguments.py:72-73]()

### Parallelism Parameters

Parameters related to model parallelism strategies.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| moe_expert_model_parallelism | bool | False | Whether to use expert model parallelism |
| expert_parallel_group | Optional[ProcessGroup] | None | Process group for expert parallelism |
| pipeline_model_parallel_size | int | 1 | Number of pipeline model parallel stages |
| num_layers_per_virtual_pipeline_stage | Optional[int] | None | Number of layers per virtual pipeline stage |

Sources: [megablocks/layers/arguments.py:42-45]()

### Compute and Implementation Parameters

Parameters that control computational aspects and implementations.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| memory_optimized_mlp | bool | False | Whether to use memory-optimized MLP implementation |
| mlp_type | str | 'mlp' | Type of MLP to use (e.g., 'mlp', 'glu') |
| mlp_impl | str | 'sparse' | Implementation type (e.g., 'sparse', 'grouped') |

Sources: [megablocks/layers/arguments.py:48-50]()

### Initialization Parameters

Parameters related to model initialization.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| fp16 | bool | True | Whether to use FP16 precision |
| bf16 | bool | False | Whether to use BF16 precision |
| device | Union[int, torch.device] | current_device | Device to place tensors on |
| init_method | InitFn | normal_(mean=0.0, std=0.02) | Weight initialization method |
| output_layer_init_method | InitFn | same as init_method | Initialization method for output layers |

Sources: [megablocks/layers/arguments.py:53-57]()

### Shared Expert Parameters

Parameters for shared expert functionality.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| shared_expert | bool | False | Whether to use shared expert |
| fc_cls | Any | torch.nn.Linear | Class for fully connected layer in shared expert |
| fc_kwargs | dict | {} | Keyword arguments for custom FC layers |
| remat_act_fn | bool | True | Whether to rematerialize activation function |
| shared_expert_hidden_size | Optional[int] | None | Hidden size for shared expert |
| shared_expert_weighted_sum | bool | False | Whether to use weighted sum for shared expert output |

Sources: [megablocks/layers/arguments.py:63-69]()

## Validation and Post-Initialization

The `Arguments` class includes a `__post_init__` method that performs validation after the object is initialized. This method:

1. Checks for compatibility between the MLP implementation and the installed version of Triton
2. Verifies that grouped GEMM is available if the grouped MLP implementation is selected
3. Sets default values for parameters that depend on other parameters

```python
def __post_init__(self):
    # Sparse MLP is not supported with triton >=3.2.0
    if self.__getattribute__('mlp_impl') == 'sparse':
        try:
            import triton
            if triton.__version__ >= '3.2.0':
                raise ValueError(
                    'Sparse MLP is not supported with triton >=3.2.0. Please use mlp_impl="grouped" instead.',
                )
        except ImportError:
            raise ImportError('Triton is required for sparse MLP implementation')

    if self.__getattribute__('mlp_impl') == 'grouped':
        grouped_gemm.assert_grouped_gemm_is_available()

    if self.shared_expert_hidden_size is None:
        self.shared_expert_hidden_size = self.ffn_hidden_size
```

Sources: [megablocks/layers/arguments.py:75-92]()

## Integration with Registry Systems

The Configuration System integrates with registry systems that allow dynamic selection of components based on configuration parameters. Two key registries use the Arguments class:

### DMLP Registry

The DMLP Registry uses the `mlp_type` and `mlp_impl` parameters from Arguments to select the appropriate MLP implementation for dropless MoE (dMoE) components.

```mermaid
flowchart TD
    A["Arguments instance"] --> B["dmlp_registry.get()"]
    B --> C{"mlp_type?"}
    C -->|"mlp"| D{"mlp_impl?"}
    C -->|"glu"| E{"mlp_impl?"}
    D -->|"grouped"| F["GroupedMLP"]
    D -->|"sparse"| G["SparseMLP"]
    E -->|"grouped"| H["GroupedGLU"]
    E -->|"sparse"| I["SparseGLU"]
```

Sources: [megablocks/layers/dmlp_registry.py:9-42]()

### Shared Expert Registry

The Shared Expert Registry uses the `mlp_type` parameter to select the appropriate shared expert implementation.

```mermaid
flowchart TD
    A["Arguments instance"] --> B["sharedexpert_registry.get()"]
    B --> C{"mlp_type?"}
    C -->|"mlp"| D["SharedMLP"]
    C -->|"glu"| E["SharedGLU"]
```

Sources: [megablocks/layers/sharedexpert_registry.py:9-30]()

## Integration with Megatron-LM

MegaBlocks is designed to work with Megatron-LM for training large models. The `from_megatron` function creates an Arguments instance from Megatron-LM's argument structure:

```python
def from_megatron(megatron_args: Any):
    args = Arguments()
    for field in dataclasses.fields(args):
        if hasattr(megatron_args, field.name):
            setattr(args, field.name, getattr(megatron_args, field.name))
    return args
```

This enables seamless integration between MegaBlocks' configuration system and Megatron-LM's training infrastructure.

Sources: [megablocks/layers/arguments.py:95-100]()

## Configuration Flow in MegaBlocks

The following diagram illustrates how the Arguments class flows through the MegaBlocks system, configuring various components:

```mermaid
flowchart TD
    A["Megatron-LM Args"] -->|"from_megatron()"| B["Arguments instance"]
    
    subgraph "Component Configuration"
        B --> C["MoE Layers"]
        B --> D["dMoE Layers"]
        B --> E["MLP Components"]
        B --> F["GLU Components"]
        B --> G["Router Components"]
        B --> H["Parallelism Settings"]
        B --> I["Shared Expert"]
    end
    
    subgraph "Registry Integration"
        B --> J["dmlp_registry.get()"]
        B --> K["sharedexpert_registry.get()"]
        J --> L["Selected MLP Implementation"]
        K --> M["Selected Shared Expert Implementation"]
    end
    
    L --> C
    L --> D
    M --> C
    M --> D
```

This configuration system ensures that all components across MegaBlocks are consistently configured with the same set of parameters, making it easier to manage model architecture, training behavior, and system optimizations.

Sources: [megablocks/layers/arguments.py](), [megablocks/layers/dmlp_registry.py](), [megablocks/layers/sharedexpert_registry.py]()

## Extensibility

The Arguments dataclass is designed for extensibility. New parameters can be added to the dataclass as MegaBlocks evolves, and the existing parameter structure ensures backward compatibility. This allows for:

1. Adding new model architectures
2. Supporting new computational optimizations
3. Integrating with different training frameworks
4. Enabling new parallelism strategies

The design follows Python's dataclass pattern, which provides a clean and concise way to define configuration parameters with appropriate type annotations and default values.

Sources: [megablocks/layers/arguments.py:22-93]()

---

# Page: Layer Implementations

# Layer Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [megablocks/layers/glu.py](megablocks/layers/glu.py)
- [megablocks/layers/mlp.py](megablocks/layers/mlp.py)

</details>



This page provides a detailed overview of the different neural network layer implementations available in MegaBlocks. These layers serve as the essential building blocks for constructing Mixture of Experts (MoE) and Dropless Mixture of Experts (dMoE) architectures. For information about MoE and dMoE architecture designs, see [Core Architecture](#2) and its sub-pages.

## Layer Types Overview

MegaBlocks provides several specialized layer implementations optimized for sparse expert computation:

1. **MLP Variants** - Multiple implementations of Multi-Layer Perceptrons
2. **GLU Variants** - Gated Linear Unit implementations 

Both categories include specialized variants for different operational contexts:
- Standard variants for regular processing
- Sparse variants for sparse tensor operations
- Grouped variants for efficient batch processing
- Shared variants for shared expert functionality
- Memory-optimized variants for reduced memory footprint

```mermaid
flowchart TD
    subgraph "MegaBlocks Layer Implementations"
        direction LR
        MLP["MLP Variants"]
        GLU["GLU Variants"]
    end

    MLP --> BaseMLP["MLP (base class)"]
    MLP --> SparseMLP["SparseMLP"]
    MLP --> GroupedMLP["GroupedMLP"]
    MLP --> SharedMLP["SharedMLP"]
    MLP --> MemOpt["Memory-Optimized Variants"]
    
    GLU --> SparseGLU["SparseGLU"]
    GLU --> GroupedGLU["GroupedGLU"]
    GLU --> SharedGLU["SharedGLU"]
    GLU --> MemOptGLU["Memory-Optimized Variants"]
    
    MemOpt --> MemOptMLP["MemoryOptimizedMLP"]
    MemOpt --> MemOptGroupedMLP["MemoryOptimizedGroupedMLP"]
    
    MemOptGLU --> MemOptGroupedGLU["MemoryOptimizedGroupedGLU"]
    
    SparseMLP --> GroupedMLP
    SparseGLU --> GroupedGLU
```

Sources: [megablocks/layers/mlp.py:91-574]()(entire file review), [megablocks/layers/glu.py:19-224]()(entire file review)

## MLP Variants

MegaBlocks provides multiple MLP (Multi-Layer Perceptron) implementations, each optimized for different use cases within MoE models.

### Class Hierarchy

```mermaid
classDiagram
    class "torch.nn.Module" {
        +forward()
    }
    class "torch.autograd.Function" {
        +forward()
        +backward()
    }
    class "MLP" {
        +w1: Parameter
        +w2: Parameter
        +forward(x)
    }
    class "SparseMLP" {
        +w1: Parameter
        +w2: Parameter
        +forward(x, topo)
    }
    class "GroupedMLP" {
        +forward(x, tokens_per_expert)
    }
    class "SharedMLP" {
        +up_proj
        +down_proj
        +forward(x)
    }
    class "MemoryOptimizedMLP" {
        +forward(ctx, x, w1, w2, topo, activation_fn)
        +backward(ctx, grad)
    }
    class "MemoryOptimizedGroupedMLP" {
        +forward(ctx, x, w1, w2, batch_sizes, activation_fn)
        +backward(ctx, grad)
    }
    
    "torch.nn.Module" <|-- "MLP"
    "torch.nn.Module" <|-- "SharedMLP"
    "MLP" <|-- "SparseMLP"
    "SparseMLP" <|-- "GroupedMLP"
    "torch.autograd.Function" <|-- "MemoryOptimizedMLP"
    "torch.autograd.Function" <|-- "MemoryOptimizedGroupedMLP"
```

Sources: [megablocks/layers/mlp.py:91-167]()(MLP class), [megablocks/layers/mlp.py:308-394]()(SparseMLP class), [megablocks/layers/mlp.py:499-523]()(GroupedMLP class), [megablocks/layers/mlp.py:526-574]()(SharedMLP class), [megablocks/layers/mlp.py:187-302]()(MemoryOptimizedMLP class), [megablocks/layers/mlp.py:397-496]()(MemoryOptimizedGroupedMLP class)

### MLP (Base Class)

The base `MLP` class represents a standard Multi-Layer Perceptron for MoE models:

- **Purpose**: Provides the fundamental feed-forward network functionality for experts
- **Key Features**:
  - Support for expert model parallelism
  - Built-in gradient scaling for distributed training
  - Weight initialization suitable for expert modules

**Implementation Details**:
- Two weight matrices `w1` and `w2` shaped for expert computation
- Forward pass performs two matrix multiplications with an activation function in between
- Uses expert parallel attributes for distributed training

Sources: [megablocks/layers/mlp.py:91-167]()

### SparseMLP

`SparseMLP` extends the base MLP to efficiently handle sparse computation patterns:

- **Purpose**: Optimizes computation when only a subset of tokens are routed to each expert
- **Key Features**:
  - Uses sparse matrix operations (`stk.ops.sdd` and `stk.ops.dsd`)
  - Support for topology-aware sparse computation
  - Optional memory optimization

**Implementation Details**:
- Takes a `topo` parameter containing the sparse computation pattern
- Uses sparse matrix multiplication for efficient forward computation
- Can use `memory_optimized_mlp` for reduced memory footprint

Sources: [megablocks/layers/mlp.py:308-394]()

### GroupedMLP

`GroupedMLP` further extends `SparseMLP` to handle grouped operations:

- **Purpose**: Optimizes computation when tokens are grouped by expert assignment
- **Key Features**:
  - Uses grouped matrix multiplication for efficient batch processing
  - Takes a `tokens_per_expert` parameter instead of a topology
  - Supports memory optimization through `MemoryOptimizedGroupedMLP`

**Implementation Details**:
- Reshapes the weight matrices for grouped operations
- Uses the grouped GEMM operations from the `grouped_gemm_util` module
- Expects `tokens_per_expert` to indicate how many tokens are assigned to each expert

Sources: [megablocks/layers/mlp.py:499-523]()

### SharedMLP

`SharedMLP` is a separate implementation specifically for shared experts:

- **Purpose**: Provides a shared expert that processes all tokens
- **Key Features**:
  - Standard MLP structure with separate projection modules
  - Support for weighted sum with expert outputs
  - Compatible with LLM-Foundry initialization

**Implementation Details**:
- Uses separate `up_proj` and `down_proj` modules instead of direct weight matrices
- Supports various activation functions
- Includes a method for adding shared expert output to expert output

Sources: [megablocks/layers/mlp.py:526-574]()

### Memory-Optimized Variants

MegaBlocks provides memory-optimized implementations of both SparseMLP and GroupedMLP:

- **MemoryOptimizedMLP**: A custom autograd function for SparseMLP
- **MemoryOptimizedGroupedMLP**: A custom autograd function for GroupedMLP

These implementations manually schedule memory reuse to reduce peak memory consumption during training, which is crucial for large models.

**Key Memory Optimization Techniques**:
- Recomputation of intermediate values during backward pass
- In-place updates to reuse memory allocations
- Careful scheduling of operations to minimize active memory footprint

Sources: [megablocks/layers/mlp.py:187-302]()(MemoryOptimizedMLP), [megablocks/layers/mlp.py:397-496]()(MemoryOptimizedGroupedMLP)

## GLU Variants

Gated Linear Units (GLU) provide an alternative to standard MLPs with potentially better performance for certain tasks. MegaBlocks implements several GLU variants that parallel the MLP implementations.

### Class Hierarchy

```mermaid
classDiagram
    class "SparseMLP" {
        +w1: Parameter
        +w2: Parameter
        +forward(x, topo)
    }
    class "torch.autograd.Function" {
        +forward()
        +backward()
    }
    class "SharedMLP" {
        +up_proj
        +down_proj
        +forward(x)
    }
    class "SparseGLU" {
        +w1: Parameter
        +v1: Parameter
        +w2: Parameter
        +forward(x, topo)
    }
    class "GroupedGLU" {
        +forward(x, tokens_per_expert)
    }
    class "SharedGLU" {
        +gate_proj
        +up_proj
        +down_proj
        +forward(x)
    }
    class "MemoryOptimizedGroupedGLU" {
        +forward(ctx, x, w1, v1, w2, batch_sizes, activation_fn)
        +backward(ctx, grad)
    }
    
    "SparseMLP" <|-- "SparseGLU"
    "SparseGLU" <|-- "GroupedGLU"
    "SharedMLP" <|-- "SharedGLU"
    "torch.autograd.Function" <|-- "MemoryOptimizedGroupedGLU"
```

Sources: [megablocks/layers/glu.py:19-43]()(SparseGLU class), [megablocks/layers/glu.py:173-205]()(GroupedGLU class), [megablocks/layers/glu.py:208-224]()(SharedGLU class), [megablocks/layers/glu.py:66-170]()(MemoryOptimizedGroupedGLU class)

### SparseGLU

`SparseGLU` extends `SparseMLP` to implement the GLU architecture:

- **Purpose**: Provides an alternative expert architecture with gating mechanism
- **Key Features**:
  - Additional `v1` weight matrix for gating
  - Sparse operation support
  - Expert parallelism support

**Implementation Details**:
- Uses three weight matrices: `w1`, `v1`, and `w2`
- Applies activation to one path and multiplies with the other path
- Uses sparse matrix operations for efficient computation

Sources: [megablocks/layers/glu.py:19-63]()

### GroupedGLU

`GroupedGLU` extends `SparseGLU` for grouped operations:

- **Purpose**: Optimizes GLU computation when tokens are grouped by expert assignment
- **Key Features**:
  - Uses grouped matrix multiplication for efficient batch processing
  - Takes a `tokens_per_expert` parameter instead of a topology
  - Supports memory optimization through `MemoryOptimizedGroupedGLU`

**Implementation Details**:
- Reshapes the weight matrices for grouped operations
- Uses the grouped GEMM operations from the `grouped_gemm_util` module
- Multiplies activation output with gate output for GLU behavior

Sources: [megablocks/layers/glu.py:173-205]()

### SharedGLU

`SharedGLU` extends `SharedMLP` to implement the shared expert with GLU architecture:

- **Purpose**: Provides a shared expert with gating mechanism
- **Key Features**:
  - Based on the SharedMLP implementation
  - Adds a gate projection path
  - Compatible with LLM-Foundry initialization

**Implementation Details**:
- Uses separate `gate_proj`, `up_proj`, and `down_proj` modules
- Multiplies activation output with gate output
- Inherits shared expert functionality from `SharedMLP`

Sources: [megablocks/layers/glu.py:208-224]()

### Memory-Optimized Variants

MegaBlocks provides a memory-optimized implementation for GroupedGLU:

- **MemoryOptimizedGroupedGLU**: A custom autograd function for GroupedGLU

This implementation uses the same memory optimization techniques as the MLP variants, adapted for the GLU architecture.

Sources: [megablocks/layers/glu.py:66-170]()

## Common Design Patterns

The layer implementations in MegaBlocks follow several common design patterns:

### Layer Variant Relationships

```mermaid
flowchart TD
    subgraph "Common Patterns"
        direction LR
        Base["Base Implementation"]
        Sparse["Sparse Variant"]
        Grouped["Grouped Variant"]
        MemOpt["Memory-Optimized"]
        Shared["Shared Variant"]
    end
    
    Base --> Sparse
    Sparse --> Grouped
    Grouped --> MemOpt
    Base --> Shared
    
    subgraph "Apply to"
        MLP["MLP Architecture"]
        GLU["GLU Architecture"]
    end
    
    MLP --- Patterns
    GLU --- Patterns
    
    Patterns --> Common
```

Sources: [megablocks/layers/mlp.py:91-574](), [megablocks/layers/glu.py:19-224]()

### Key Design Patterns:

1. **Inheritance for Specialization**: Layer variants inherit from base classes and add specialized functionality
2. **Memory Optimization via Custom Autograd**: Memory-intensive operations are optimized through custom autograd functions
3. **Expert Parallelism Support**: All layers support expert model parallelism for distributed training
4. **Consistent Interface**: Similar interfaces across different layer types for easy interchangeability
5. **Flexible Activation Functions**: Support for various activation functions through the Arguments configuration
6. **Gradient Scaling**: Built-in support for gradient scaling in distributed settings

### Key Components Shared Across Implementations:

| Component | Purpose | Found In |
|-----------|---------|----------|
| `Arguments` | Configuration for layer behavior | All layer implementations |
| `mpu` utilities | Expert model parallelism support | All layer implementations |
| `stk.ops` | Sparse tensor operations | Sparse layer variants |
| `grouped_gemm_util` | Grouped matrix multiplication | Grouped layer variants |
| `scale_gradient` | Gradient scaling for distributed training | All expert-parallel layers |
| `activation_fn` | Activation function application | All layer implementations |

Sources: [megablocks/layers/mlp.py:13-16]()(imports), [megablocks/layers/glu.py:4-16]()(imports)

## Usage in MoE and dMoE Models

These layer implementations are used in different contexts within MegaBlocks:

1. **In Standard MoE Models**:
   - `MLP` class is used for expert computation
   - `SharedMLP` may be used as a shared expert

2. **In Dropless MoE (dMoE) Models**:
   - `SparseMLP` or `GroupedMLP` are used for efficient sparse computation
   - `MemoryOptimizedMLP` or `MemoryOptimizedGroupedMLP` may be used for memory efficiency

3. **When Using GLU Architectures**:
   - The corresponding GLU variants replace the MLP variants

For more details on how these layers are integrated into MoE and dMoE models, see [Mixture of Experts (MoE)](#2.1) and [Dropless Mixture of Experts (dMoE)](#2.2).

Sources: [megablocks/layers/mlp.py:91-167]()(MLP), [megablocks/layers/mlp.py:308-394]()(SparseMLP), [megablocks/layers/glu.py:19-63]()(SparseGLU)

---

# Page: MLP Variants

# MLP Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [megablocks/layers/dmlp_registry.py](megablocks/layers/dmlp_registry.py)
- [megablocks/layers/mlp.py](megablocks/layers/mlp.py)
- [megablocks/layers/sharedexpert_registry.py](megablocks/layers/sharedexpert_registry.py)

</details>



## Purpose and Scope

This document details the various Multi-Layer Perceptron (MLP) implementations in MegaBlocks that serve as core components in Mixture of Experts (MoE) and Dropless Mixture of Experts (dMoE) architectures. Each variant is optimized for different use cases, focusing on memory efficiency, parallelism strategies, and performance. For information about GLU variants, which are an alternative to MLPs, see [GLU Variants](#3.2).

## MLP Class Hierarchy

```mermaid
classDiagram
    class "torch.nn.Module" {
        +forward()
    }
    class "torch.autograd.Function" {
        +static forward()
        +static backward()
    }
    class "MLP" {
        +w1: Parameter
        +w2: Parameter
        +forward(x)
    }
    class "SparseMLP" {
        +forward(x, topo)
    }
    class "GroupedMLP" {
        +forward(x, tokens_per_expert)
    }
    class "SharedMLP" {
        +up_proj
        +down_proj
        +forward(x)
    }
    class "MemoryOptimizedMLP" {
        +static forward(ctx, x, w1, w2, topo, activation_fn)
        +static backward(ctx, grad)
    }
    class "MemoryOptimizedGroupedMLP" {
        +static forward(ctx, x, w1, w2, batch_sizes, activation_fn)
        +static backward(ctx, grad)
    }
    
    "torch.nn.Module" <|-- "MLP"
    "torch.nn.Module" <|-- "SharedMLP"
    "MLP" <|-- "SparseMLP"
    "SparseMLP" <|-- "GroupedMLP"
    "torch.autograd.Function" <|-- "MemoryOptimizedMLP"
    "torch.autograd.Function" <|-- "MemoryOptimizedGroupedMLP"
```

Sources: [megablocks/layers/mlp.py:91-167](), [megablocks/layers/mlp.py:308-394](), [megablocks/layers/mlp.py:499-523](), [megablocks/layers/mlp.py:526-574](), [megablocks/layers/mlp.py:187-305](), [megablocks/layers/mlp.py:397-496]()

## Base MLP Implementation

The standard `MLP` class serves as the foundation for the MLP variants in MegaBlocks. It implements a basic two-layer feed-forward network with customizable activation functions.

Key features:
- Supports expert model parallelism
- Parameters initialized with configurable methods
- Gradient scaling for distributed training
- Takes advantage of model parallelism through `mpu` module

Implementation details:
- Two weight matrices: `w1` (input projection) and `w2` (output projection)
- Forward pass uses batch matrix multiplication (`torch.bmm`)
- Uses custom gradient scaling when expert model parallelism is enabled

```python
# Forward pass of base MLP (simplified)
def forward(self, x):
    w1, w2 = self.scale_grad(self.w1), self.scale_grad(self.w2)
    w1, w2 = resolve_dtensor(w1), resolve_dtensor(w2)
    x = torch.bmm(x, w1)
    x = self.args.activation_fn(x)
    return torch.bmm(x, w2)
```

Sources: [megablocks/layers/mlp.py:91-167]()

## Sparse MLP

`SparseMLP` extends the base MLP to efficiently work with sparse tensors, making it suitable for MoE models where each token interacts with only a subset of experts.

Key features:
- Uses sparse tensor operations from the STK library
- Optimized for dMoE (Dropless MoE) architecture
- Can use memory-optimized operations for further efficiency
- Accepts a topology (`topo`) that defines the sparse structure

Implementation details:
- Forward pass uses sparse matrix operations: `sdd` (sparse-dense-dense) and `dsd` (dense-sparse-dense)
- Can switch between standard operations and memory-optimized operations based on configuration
- Weight parameters are flattened compared to the base MLP

```python
# Forward pass of SparseMLP (simplified)
def forward(self, x, topo):
    w1, w2 = self.scale_grad(self.w1), self.scale_grad(self.w2)
    w1, w2 = resolve_dtensor(w1), resolve_dtensor(w2)
    
    if self.args.memory_optimized_mlp:
        return memory_optimized_mlp(x, w1, w2, topo, self.args.activation_fn)
    
    x = stk.ops.sdd(x, w1.t(), topo)
    activation_fn_out = act_fn(x, self.args.activation_fn)
    return stk.ops.dsd(activation_fn_out, w2)
```

Sources: [megablocks/layers/mlp.py:308-394]()

## Grouped MLP

`GroupedMLP` extends `SparseMLP` to use grouped matrix multiplications, which are optimized for cases where tokens are already grouped by expert assignment.

Key features:
- Inherits from `SparseMLP`
- Uses grouped matrix multiplication operations via the grouped GEMM API
- Takes `tokens_per_expert` instead of a sparse topology

Implementation details:
- Reshapes weights for grouped computations
- Uses the `gg` (grouped GEMM) backend for matrix operations
- Forward pass performs grouped matrix multiplications with transposition options

```python
# Forward pass of GroupedMLP (simplified)
def forward(self, x, tokens_per_expert):
    batch_sizes = tokens_per_expert.cpu().to(torch.long)
    w1, w2 = self.scale_grad(self.w1), self.scale_grad(self.w2)
    
    # Re-shape the weights for the grouped GEMMs
    ne = mpu.experts_per_rank(self.args)
    w1 = resolve_dtensor(w1).view(ne, -1, self.args.hidden_size)
    w2 = resolve_dtensor(w2).view(ne, -1, self.args.hidden_size)
    
    if self.args.memory_optimized_mlp:
        return memory_optimized_grouped_mlp(x, w1, w2, batch_sizes, self.args.activation_fn)
    
    x = gg.ops.gmm(x, w1, batch_sizes, trans_b=True)
    x = self.args.activation_fn(x)
    return gg.ops.gmm(x, w2, batch_sizes)
```

Sources: [megablocks/layers/mlp.py:499-523]()

## Shared MLP

`SharedMLP` implements a separate MLP design specifically for the shared expert in MoE models. Unlike other variants, it doesn't inherit from the base MLP class.

Key features:
- Directly inherits from `torch.nn.Module`
- Uses separate up and down projections
- Can be combined with expert outputs using weighted summation
- Designed specifically for the shared expert case

Implementation details:
- Uses standard PyTorch linear layers for projections
- Forward pass is a straightforward sequence of up-projection, activation, and down-projection
- Includes a method to combine with expert outputs in a weighted manner

```python
# Forward pass of SharedMLP
def forward(self, x: torch.Tensor) -> torch.Tensor:
    return self.down_proj(self.act(self.up_proj(x)))
```

Sources: [megablocks/layers/mlp.py:526-574]()

## Memory-Optimized Variants

MegaBlocks provides memory-optimized versions of MLPs implemented as custom autograd functions. These variants minimize memory usage by carefully scheduling computation and reusing memory allocations.

### MemoryOptimizedMLP

A memory-efficient implementation for sparse MLP operations:
- Implemented as a `torch.autograd.Function`
- Custom forward and backward implementations
- Recomputes activations during backward to save memory
- Uses sparse matrix operations from the STK library

### MemoryOptimizedGroupedMLP

A memory-efficient implementation for grouped MLP operations:
- Similar approach to `MemoryOptimizedMLP` but for grouped operations
- Uses grouped GEMM operations instead of sparse operations
- Custom gradient computation with memory reuse

Both memory-optimized variants follow a similar pattern:
1. Implement custom forward pass that saves minimal intermediate values
2. Implement custom backward pass that recomputes some values and reuses allocations

Sources: [megablocks/layers/mlp.py:187-305](), [megablocks/layers/mlp.py:397-496]()

## MLP Data Flow

```mermaid
flowchart TD
    subgraph "Base MLP"
        Input1["Input Tensor"] --> BMM1["torch.bmm(x, w1)"]
        BMM1 --> Act1["activation_fn(x)"]
        Act1 --> BMM2["torch.bmm(x, w2)"]
        BMM2 --> Output1["Output Tensor"]
    end
    
    subgraph "Sparse MLP"
        Input2["Input Tensor"] --> SDD["stk.ops.sdd(x, w1.t(), topo)"]
        SDD --> Act2["act_fn(x, activation_fn)"]
        Act2 --> DSD["stk.ops.dsd(x, w2)"]
        DSD --> Output2["Output Tensor"]
    end
    
    subgraph "Grouped MLP"
        Input3["Input Tensor"] --> GMM1["gg.ops.gmm(x, w1, batch_sizes, trans_b=True)"]
        GMM1 --> Act3["activation_fn(x)"]
        Act3 --> GMM2["gg.ops.gmm(x, w2, batch_sizes)"]
        GMM2 --> Output3["Output Tensor"]
    end
    
    subgraph "Shared MLP"
        Input4["Input Tensor"] --> UP["up_proj(x)"]
        UP --> Act4["act(x)"]
        Act4 --> DOWN["down_proj(x)"]
        DOWN --> Output4["Output Tensor"]
    end
```

Sources: [megablocks/layers/mlp.py:162-167](), [megablocks/layers/mlp.py:392-394](), [megablocks/layers/mlp.py:521-523](), [megablocks/layers/mlp.py:574]()

## MLP Registry System

MegaBlocks implements a registry pattern to select the appropriate MLP implementation based on configuration arguments, allowing for flexible configuration of MoE models.

```mermaid
flowchart TD
    Args["Arguments"] --> Registry["dmlp_registry.get()"]
    Registry --> TypeCheck{"args.mlp_type?"}
    TypeCheck -->|"mlp"| MLPImpl{"args.mlp_impl?"}
    TypeCheck -->|"glu"| GLUImpl{"args.mlp_impl?"}
    
    MLPImpl -->|"sparse"| SparseMLP["SparseMLP"]
    MLPImpl -->|"grouped"| GroupedMLP["GroupedMLP"]
    
    GLUImpl -->|"sparse"| SparseGLU["SparseGLU"]
    GLUImpl -->|"grouped"| GroupedGLU["GroupedGLU"]
    
    Args --> SharedRegistry["sharedexpert_registry.get()"]
    SharedRegistry --> SharedType{"args.mlp_type?"}
    SharedType -->|"mlp"| SharedMLP["SharedMLP"]
    SharedType -->|"glu"| SharedGLU["SharedGLU"]
```

The registry system provides:
- Two MLP types: "mlp" and "glu"
- Two implementation strategies: "sparse" and "grouped"
- Separate registry for shared expert implementations
- Factory-pattern access through `get()` methods

### MLP Selection Table

| `mlp_type` | `mlp_impl` | Class returned |
|------------|------------|----------------|
| "mlp"      | "sparse"   | `SparseMLP`    |
| "mlp"      | "grouped"  | `GroupedMLP`   |
| "glu"      | "sparse"   | `SparseGLU`    |
| "glu"      | "grouped"  | `GroupedGLU`   |

### Shared Expert Selection

| `mlp_type` | Class returned |
|------------|----------------|
| "mlp"      | `SharedMLP`    |
| "glu"      | `SharedGLU`    |

Sources: [megablocks/layers/dmlp_registry.py:11-42](), [megablocks/layers/sharedexpert_registry.py:9-30]()

## Summary

The MLP variants in MegaBlocks provide a range of implementations optimized for different use cases in Mixture of Experts models:

- **Base MLP**: Standard implementation for expert computation
- **SparseMLP**: Optimized for sparse operations in dMoE
- **GroupedMLP**: Further optimized for grouped token processing
- **SharedMLP**: Specialized implementation for shared experts
- **Memory-optimized variants**: Custom implementations that minimize memory usage

These variants, along with the registry system, allow for flexible configuration of MoE models with different performance characteristics and memory requirements.

---

# Page: GLU Variants

# GLU Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [megablocks/layers/gelu.py](megablocks/layers/gelu.py)
- [megablocks/layers/glu.py](megablocks/layers/glu.py)
- [tests/layers/architectures.py](tests/layers/architectures.py)
- [tests/layers/glu_test.py](tests/layers/glu_test.py)

</details>



## Purpose and Scope

This page documents the Gated Linear Unit (GLU) variants implemented in the MegaBlocks library. GLU layers provide an alternative to standard MLP implementations by incorporating a gating mechanism that allows more complex feature interactions. For information about standard MLP implementations, see [MLP Variants](#3.1).

Sources: [megablocks/layers/glu.py:1-4](). [tests/layers/architectures.py:38-53]()

## GLU Architecture Overview

The Gated Linear Unit architecture differs from standard MLPs by introducing a parallel projection path and a gating mechanism. While a standard MLP typically follows the pattern `output = W2(activation(W1(x)))`, a GLU uses the pattern `output = W2(activation(W1(x)) * V1(x))`, where `*` represents element-wise multiplication.

```mermaid
flowchart LR
    subgraph "GLU Architecture"
        direction LR
        Input["Input (x)"] --> W1["W1 Projection"]
        Input --> V1["V1 Projection"]
        W1 --> Activation["Activation Function (GELU)"]
        Activation --> Multiply["Element-wise Multiplication"]
        V1 --> Multiply
        Multiply --> W2["W2 Projection"]
        W2 --> Output["Output"]
    end
```

Sources: [megablocks/layers/glu.py:38-63](), [tests/layers/architectures.py:38-53]()

## GLU Variants Hierarchy

MegaBlocks implements several GLU variants optimized for different use cases within Mixture of Experts architectures:

```mermaid
classDiagram
    class SparseMLP {
        +w1: Parameter
        +w2: Parameter
        +forward(x, topo)
    }
    class SparseGLU {
        +v1: Parameter
        +forward(x, topo)
    }
    class GroupedGLU {
        +forward(x, tokens_per_expert)
    }
    class MemoryOptimizedGroupedGLU {
        +forward(ctx, x, w1, v1, w2, batch_sizes, activation_fn)
        +backward(ctx, grad)
    }
    class SharedGLU {
        +gate_proj
        +forward(x)
    }
    class SharedMLP {
        +up_proj
        +down_proj
        +forward(x)
    }
    
    SparseMLP <|-- SparseGLU
    SparseGLU <|-- GroupedGLU
    torch.autograd.Function <|-- MemoryOptimizedGroupedGLU
    SharedMLP <|-- SharedGLU
```

Sources: [megablocks/layers/glu.py:19-223]()

## SparseGLU

`SparseGLU` extends the `SparseMLP` class to implement a GLU variant that works with sparse tensors. It adds a third weight matrix `v1` to the existing `w1` and `w2` matrices from the base MLP.

### Implementation Details

- Inherits from `SparseMLP` and adds the `v1` parameter with the same dimensions as `w1`
- Uses sparse tensor operations from the STK library for efficient computation
- Sparse operations include `sdd` (sparse-dense-dense matrix multiplication), `dsd` (dense-sparse-dense matrix multiplication), and `mul` (element-wise multiplication)
- The forward pass applies the following operations:
  1. Sparse matrix multiplication between input `x` and transposed `w1` and `v1`
  2. Apply activation function to the `w1` projection
  3. Element-wise multiplication between activation output and `v1` projection
  4. Sparse matrix multiplication with `w2` to produce the final output

**Note:** Memory-optimized implementation is not yet supported with GLU using sparse kernels.

Sources: [megablocks/layers/glu.py:19-63]()

## GroupedGLU

`GroupedGLU` extends `SparseGLU` to support grouped operations for Mixture of Experts models. Instead of using sparse matrix operations directly, it uses grouped matrix multiplications that are optimized for MoE workloads.

### Implementation Details

- Extends `SparseGLU` but replaces sparse operations with grouped matrix multiplications
- Takes a `tokens_per_expert` parameter that specifies how many tokens are assigned to each expert
- Reshapes weight matrices to account for multiple experts
- Can use either standard implementation or memory-optimized implementation based on configuration

```mermaid
flowchart TD
    subgraph "GroupedGLU Forward"
        direction TB
        Input["Input Tensor (x)"] --> Reshape["Reshape Weight Matrices"]
        Reshape --> CheckMemOpt{"memory_optimized_mlp?"}
        CheckMemOpt -->|"Yes"| MemOpt["Use memory_optimized_grouped_glu"]
        CheckMemOpt -->|"No"| StdImpl["Use Standard Implementation"]
        StdImpl --> GMM1["x @ w1.T (Grouped)"]
        StdImpl --> GMM2["x @ v1.T (Grouped)"]
        GMM1 --> Activation["Apply Activation Function"]
        Activation --> Multiply["* (Element-wise Multiplication)"]
        GMM2 --> Multiply
        Multiply --> GMM3["Result @ w2 (Grouped)"]
        GMM3 --> Output["Output Tensor"]
        MemOpt --> Output
    end
```

Sources: [megablocks/layers/glu.py:173-205]()

## MemoryOptimizedGroupedGLU

`MemoryOptimizedGroupedGLU` is a custom autograd function that implements memory-efficient forward and backward passes for GroupedGLU. It manually manages tensor allocations to minimize memory usage during training.

### Memory Optimization Techniques

1. **Manual Autograd Implementation**: Implements custom forward and backward passes as a `torch.autograd.Function`
2. **Strategic Tensor Reuse**: Reuses tensor allocations for intermediate calculations
3. **Rematerialization**: Recomputes some values in the backward pass instead of storing them

### Implementation Details

- **Forward Pass**:
  1. Performs grouped matrix multiplications for `w1` and `v1` projections
  2. Applies activation function and element-wise multiplication
  3. Performs final grouped matrix multiplication with `w2`
  4. Saves only necessary tensors for the backward pass

- **Backward Pass**:
  1. Rematerializes activation function output
  2. Computes gradients for `w2` using the recomputed values
  3. Computes gradients for activation function output
  4. Reuses allocations to compute gradients for `w1` and `v1`
  5. Efficiently computes input gradients

Sources: [megablocks/layers/glu.py:66-170]()

## SharedGLU

`SharedGLU` implements a GLU variant designed for the shared expert in MoE models. Unlike other GLU variants that are used for per-expert computation, `SharedGLU` is used for the shared computation path that processes all tokens.

### Implementation Details

- Inherits from `SharedMLP`
- Replaces the single up-projection with separate gate projection and up-projection
- Uses standard dense matrix operations rather than sparse or grouped operations
- Simplified interface that doesn't require topology information or token assignments

Sources: [megablocks/layers/glu.py:208-223]()

## Integration with MoE and dMoE

The GLU variants are designed to integrate with both standard Mixture of Experts (MoE) and Dropless Mixture of Experts (dMoE) architectures in MegaBlocks. They serve as the expert computation components within these architectures.

```mermaid
flowchart LR
    subgraph "MoE/dMoE Architecture with GLU"
        Input["Input Tokens"] --> Router["Router"]
        Router -->|"Expert Assignments"| ExpertDispatch["Expert Dispatching"]
        ExpertDispatch --> GLUExperts["GLU Experts"]
        GLUExperts --> Output["Output Tokens"]
        
        subgraph "Expert Types"
            SparseE["SparseGLU Experts"]
            GroupedE["GroupedGLU Experts"]
            SharedE["SharedGLU Expert"]
        end
        
        GLUExperts --> SparseE
        GLUExperts --> GroupedE
        Input --> SharedE
        SharedE --> Output
    end
```

### Usage in Different MoE Implementations

- **Standard MoE**: Uses `SparseGLU` with sparse tensor operations and token routing
- **dMoE (Dropless MoE)**: Uses `GroupedGLU` with expert parallelism and efficient token assignment
- **Memory-Optimized Implementation**: Uses `MemoryOptimizedGroupedGLU` for reduced memory footprint during training
- **Shared Expert**: Uses `SharedGLU` as an optional computation path for all tokens

Sources: [megablocks/layers/glu.py:1-223](), [tests/layers/glu_test.py:20-123]()

## Performance and Memory Considerations

The GLU variants in MegaBlocks are designed with performance and memory optimization in mind:

| GLU Variant | Use Case | Memory Optimization | Key Benefits |
|-------------|----------|---------------------|-------------|
| SparseGLU | Standard MoE with sparse operations | No | Efficient for sparse computation patterns |
| GroupedGLU | dMoE with grouped operations | Optional | Efficient for grouped token processing |
| MemoryOptimizedGroupedGLU | Training large models | Yes | Reduced memory footprint through tensor reuse |
| SharedGLU | Shared expert computation | No | Simple implementation for dense computation |

The memory-optimized implementation can significantly reduce memory usage during training, enabling larger batch sizes or model sizes on the same hardware. However, it currently only supports the grouped GLU variant and not the sparse GLU variant.

Sources: [megablocks/layers/glu.py:48-51](), [megablocks/layers/glu.py:66-170](), [megablocks/layers/glu.py:190-198]()

---

# Page: Router System

# Router System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [megablocks/layers/common.py](megablocks/layers/common.py)
- [megablocks/layers/moe.py](megablocks/layers/moe.py)
- [megablocks/layers/router.py](megablocks/layers/router.py)

</details>



The Router System in MegaBlocks is a crucial component of the Mixture of Experts (MoE) architecture that determines which experts process which tokens. This document describes the implementation, features, and integration of the routing mechanism that enables efficient and effective token-to-expert assignment in MoE models.

For information about the MoE architecture itself, see [Mixture of Experts (MoE)](#2.1). For details on expert computation, see [MLP Variants](#3.1).

## Overview

The router system is responsible for determining how to distribute tokens across available experts in a way that balances model performance and computational efficiency. In MegaBlocks, this is implemented primarily via the `LearnedRouter` class, which uses a learnable weight matrix to compute routing decisions.

```mermaid
flowchart TD
    subgraph "Router System"
        Input["Input Tokens [sl, bs, hidden_size]"] --> Router["LearnedRouter"]
        Router -- "scores" --> Outputs
        Router -- "expert_weights" --> Outputs
        Router -- "top_experts" --> Outputs
        
        subgraph "Internal Operations"
            Linear["Linear Projection\n(weight matrix)"] 
            Jitter["Optional Jittering"]
            Softmax["Softmax"]
            TopK["Top-K Selection"]
            Normalize["Optional Weight Normalization"]
        end
        
        Jitter --> Linear
        Linear --> Softmax
        Softmax --> TopK
        TopK --> Normalize
    end
    
    Outputs --> MoELayer["MoE Layer Processing"]
    Router -. "Optional" .-> ZLoss["Z-Loss Regularization"]
```

Sources: [megablocks/layers/router.py:61-114](). [megablocks/layers/moe.py:440-475]()

## Router Components and Functionality

### LearnedRouter Class

The `LearnedRouter` class is the primary implementation of the routing mechanism. It:

1. Projects token representations to expert scores
2. Applies softmax to produce routing probabilities
3. Selects the top-k experts for each token
4. Optionally normalizes expert weights
5. Provides jittering during training to improve generalization

```mermaid
classDiagram
    class LearnedRouter {
        +layer: nn.Linear
        +args: Arguments
        +__init__(args)
        +jitter(x)
        +_top_k(scores)
        +forward(x)
    }
    
    class torch.nn.Module {
        +forward()
    }
    
    torch.nn.Module <|-- LearnedRouter
```

Sources: [megablocks/layers/router.py:61-114]()

### Router Initialization

The router is initialized with a linear layer that maps from the hidden size to the number of experts:

```
self.layer = torch.nn.Linear(
    args.hidden_size,
    args.moe_num_experts,
    bias=False,
    dtype=common.dtype(args),
    device=args.device,
)
```

Sources: [megablocks/layers/router.py:72-78]()

### Router Forward Pass

During the forward pass, the router:

1. Optionally applies jittering to the input during training
2. Projects the input to obtain logits for each expert
3. Saves logits for potential Z-loss computation
4. Applies softmax to get probability scores
5. Selects top-k experts and their weights
6. Optionally normalizes expert weights
7. Supports uniform expert assignment for benchmarking

The router returns three key pieces of information:
- `scores`: Probability distribution across all experts (used for load balancing)
- `expert_weights`: Weight values for the selected experts
- `expert_indices`: Indices of the selected experts

Sources: [megablocks/layers/router.py:92-114]()

### Jittering Mechanism

To improve generalization and prevent overfitting, the router can apply a multiplicative noise ("jittering") to the input during training:

```python
def jitter(self, x: torch.Tensor):
    low: float = 1.0 - self.args.moe_jitter_eps
    high: float = 1.0 + self.args.moe_jitter_eps
    noise = torch.rand(x.size(), dtype=x.dtype, device=x.device)
    return low + noise * (high - low)
```

The jittering multiplies each input value by a random number in the range `[1-ε, 1+ε]`, where `ε` is specified by `args.moe_jitter_eps`.

Sources: [megablocks/layers/router.py:81-85]()

### Top-K Selection

The router selects the top-k experts for each token, where k is specified by `args.moe_top_k`:

```python
def _top_k(self, scores: torch.Tensor):
    if self.args.moe_top_k == 1:
        return scores.max(dim=-1, keepdim=True)
    return torch.topk(scores, self.args.moe_top_k, dim=-1)
```

The function includes an optimization for the common case of `top_k=1`, using `max` instead of the more general `topk` operation.

Sources: [megablocks/layers/router.py:87-90]()

## Router Z-Loss

Z-loss is a regularization technique that encourages the router to produce more balanced logit distributions by penalizing large logit values:

```mermaid
flowchart TD
    Logits["Router Logits"] --> Save["Save in _ROUTER_LOGITS"]
    Save --> Compute["Compute Z-Loss:\nlog(sum(exp(logits)))²"]
    Compute --> Scale["Scale by args.moe_zloss_weight"]
    Scale --> Total["Add to Total Loss"]
```

The implementation uses a global variable `_ROUTER_LOGITS` to store logits from each router for batch processing:

```python
def batched_router_zloss(args: Arguments):
    if args.moe_zloss_weight == 0:
        return 0

    logits_per_router = _ROUTER_LOGITS
    
    if args.moe_zloss_in_fp32:
        logits_per_router = [logits.float() for logits in logits_per_router]

    unscaled_zloss_per_router = torch.stack([
        torch.logsumexp(logits, dim=1).square().mean() for logits in logits_per_router
    ])

    return args.moe_zloss_weight * unscaled_zloss_per_router
```

Z-loss helps prevent the router from becoming too confident in its assignments, which can lead to training instability.

Sources: [megablocks/layers/router.py:10-42]()

## Integration with MoE Layers

The router is instantiated by the `MoE` class and used to determine which tokens are processed by which experts:

```mermaid
sequenceDiagram
    participant Input as "Input Tensor"
    participant MoE as "MoE Layer"
    participant Router as "LearnedRouter"
    participant Experts as "ParallelMLP (Experts)"
    participant SharedExpert as "SharedExpert (Optional)"
    
    Input->>MoE: forward(x)
    Note over MoE: Cast if autocast enabled
    MoE->>Router: forward(x)
    Router-->>MoE: scores, expert_weights, top_experts
    MoE->>Experts: forward(x, scores, expert_weights, top_experts)
    Note over Experts: Process tokens according to routing
    Experts-->>MoE: processed output
    
    opt If shared_expert is not None
        MoE->>SharedExpert: forward(x)
        SharedExpert-->>MoE: shared_expert_out
        Note over MoE: Combine expert and shared_expert outputs
    end
    
    MoE-->>Input: final output
```

In the `MoE` class, the router's outputs are used to:

1. Determine expert assignment (which tokens go to which experts)
2. Weight the expert outputs according to routing probabilities
3. Calculate load balancing loss to encourage uniform expert utilization

Sources: [megablocks/layers/moe.py:440-475]()

## Performance Considerations

The router plays a critical role in the performance of MoE models:

1. **Memory Efficiency**: The router uses a single linear layer without bias, making it memory-efficient.

2. **Load Balancing**: The router influences load balancing across experts, which affects computational efficiency. This is addressed through:
   - Load balancing loss that penalizes uneven expert utilization
   - Z-loss that encourages smoother router probability distributions

3. **Parallel Processing**: The router is not parallelized with expert model parallelism. Each device needs the entire router weight matrix to correctly route its batch of data.

4. **Optimization for top-k=1**: The top-k selection is optimized for the common case of selecting a single expert per token.

5. **Uniform Expert Assignment**: For benchmarking, the router supports a mode that bypasses learned routing and assigns tokens uniformly across experts.

Sources: [megablocks/layers/router.py:61-114](). [megablocks/layers/moe.py:17-89]()

## Router Configuration Options

The router behavior can be customized through several arguments in the `Arguments` class:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `moe_num_experts` | Number of experts in the model | - |
| `moe_top_k` | Number of experts to route each token to | - |
| `moe_jitter_eps` | Range parameter for input jittering | None (disabled) |
| `moe_normalize_expert_weights` | Norm used to normalize expert weights (0 disables) | 0 |
| `moe_zloss_weight` | Weight for the router Z-loss | 0 |
| `moe_zloss_in_fp32` | Whether to compute Z-loss in FP32 precision | False |
| `uniform_expert_assignment` | Force uniform assignment for benchmarking | False |

Sources: [megablocks/layers/router.py:61-114]()

## Interaction with Load Balancing

The router's outputs are used to compute a load balancing loss that encourages uniform utilization of experts:

```python
def load_balancing_loss(self, tokens_per_expert: torch.Tensor, expert_scores: torch.Tensor):
    """Calculate the load balancing loss contribution."""
    assert len(expert_scores.size()) == 2
    tokens, num_experts = expert_scores.size()
    assert num_experts == self.num_experts
    assert len(tokens_per_expert.size()) == 1
    num_experts, = tokens_per_expert.size()
    assert num_experts == self.num_experts
    scale = self.num_experts / (tokens * self.top_k)
    return scale * torch.dot(
        tokens_per_expert.to(expert_scores.dtype),
        expert_scores.mean(dim=0),
    )
```

The load balancing loss is computed as the scaled dot product between:
1. The number of tokens assigned to each expert
2. The mean expert scores across all tokens

This encourages the router to distribute tokens more evenly across experts.

Sources: [megablocks/layers/moe.py:138-150]()

---

# Page: Parallelism and Efficiency

# Parallelism and Efficiency

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [megablocks/layers/mlp.py](megablocks/layers/mlp.py)
- [megablocks/layers/mpu.py](megablocks/layers/mpu.py)

</details>



This document provides an overview of the parallelism strategies and efficiency optimizations implemented in MegaBlocks for training large Mixture of Experts (MoE) models. It covers the high-level approaches to model parallelism and the techniques used to maximize computational efficiency and minimize memory usage. For detailed implementation of expert model parallelism, see [Expert Model Parallelism](#4.1), and for in-depth coverage of memory optimization techniques, see [Memory Optimization](#4.2).

## Parallelism Architecture Overview

MegaBlocks implements a sophisticated parallelism architecture specifically designed for MoE models, allowing them to scale efficiently across multiple devices. The architecture supports two primary dimensions of parallelism: expert parallelism and hidden dimension parallelism.

```mermaid
flowchart TD
    subgraph "Expert Model Parallelism"
        direction TB
        InputTensor[["Input Tensor"]] --> ExpertParallelism

        subgraph ExpertParallelism["Expert Parallelism"]
            direction LR
            E1["Expert 1-4"] 
            E2["Expert 5-8"]
            E3["Expert 9-12"]
            E4["Expert 13-16"]
        end

        subgraph HiddenParallelism["Hidden Dimension Parallelism"]
            direction LR
            H1["Hidden Dims 1-512"]
            H2["Hidden Dims 513-1024"]
        end

        ExpertParallelism --> AllToAll[["All-to-All Communication"]]
        HiddenParallelism --> AllToAll
        AllToAll --> OutputTensor[["Output Tensor"]]
    end
```

Sources: [megablocks/layers/mpu.py:23-29](), [megablocks/layers/mpu.py:65-94]()

## Parallelism Strategies

MegaBlocks implements two complementary parallelism strategies that work together to efficiently distribute MoE model computation across multiple devices:

1. **Expert Parallelism**: Distributes experts across devices, with each device responsible for a subset of experts
2. **Hidden Dimension Parallelism**: Distributes the hidden dimensions of experts across devices

This dual-parallel approach enables efficient scaling of MoE models while minimizing communication overhead.

```mermaid
classDiagram
    class Arguments {
        +moe_expert_model_parallelism: bool
        +moe_num_experts: int
        +ffn_hidden_size: int
        +expert_parallel_group: ProcessGroup
    }

    class ExpertParallelism {
        +expert_sharding_degree()
        +experts_per_rank()
    }

    class HiddenParallelism {
        +hidden_sharding_degree()
        +features_per_rank()
    }

    class MoeParam {
        +expert_model_parallel: bool
    }

    Arguments --> ExpertParallelism: configures
    Arguments --> HiddenParallelism: configures
    ExpertParallelism --> MoeParam: applies to
    HiddenParallelism --> MoeParam: applies to
```

Sources: [megablocks/layers/mpu.py:12-20](), [megablocks/layers/mpu.py:65-94]()

### Expert Sharding

Expert sharding distributes experts evenly across devices, with each device managing a subset of the total experts. MegaBlocks calculates the appropriate expert sharding degree based on the world size and number of experts:

```
expert_sharding_degree = min(world_size, num_experts)
experts_per_rank = num_experts / expert_sharding_degree
```

Each expert's parameters are distributed to their assigned device, and tokens are routed to the appropriate device based on which expert they need to be processed by.

Sources: [megablocks/layers/mpu.py:65-71](), [megablocks/layers/mpu.py:88-90]()

### Hidden Dimension Sharding

Hidden dimension sharding distributes the hidden dimensions of each expert across devices, allowing for larger expert FFN layers. This is calculated as:

```
hidden_sharding_degree = world_size / expert_sharding_degree
features_per_rank = ffn_hidden_size / hidden_sharding_degree
```

This approach keeps the number of parameters manageable on each device, especially for very large models.

Sources: [megablocks/layers/mpu.py:74-85](), [megablocks/layers/mpu.py:92-94]()

## Weight Distribution System

MegaBlocks implements a systematic approach to distributing model weights across devices during initialization.

```mermaid
flowchart TD
    InitWeights["Initialize Master Weights"] --> ShardExperts["Shard by Experts"]
    ShardExperts --> ShardHidden["Shard by Hidden Dimensions"]
    ShardHidden --> DeviceAssignment["Assign to Device Ranks"]
    
    subgraph "Per-Device Weight Layout"
        W1["W1 Parameter\n[experts_per_rank, hidden_size, features_per_rank]"]
        W2["W2 Parameter\n[experts_per_rank, features_per_rank, hidden_size]"]
    end
    
    DeviceAssignment --> W1
    DeviceAssignment --> W2
    
    W1 --> SetAttrs["Set Expert Model Parallel Attributes"]
    W2 --> SetAttrs
```

Sources: [megablocks/layers/mlp.py:43-88](), [megablocks/layers/mpu.py:31-42]()

The process works as follows:

1. Create master weights for the entire network to ensure weight consistency
2. Calculate expert and hidden sharding degrees based on world size
3. Determine each rank's assigned experts and hidden dimensions
4. Slice the master weights to get device-specific parameters
5. Apply expert model parallelism attributes to the parameters for efficient communication

Sources: [megablocks/layers/mlp.py:91-124]()

## Gradient Communication

For expert model parallel training, gradients need to be properly synchronized across devices. MegaBlocks handles this through gradient scaling:

```mermaid
flowchart LR
    subgraph "Gradient Flow"
        Params["Expert Parameters"] --> FwdPass["Forward Pass"]
        FwdPass --> BackPass["Backward Pass"]
        BackPass --> GradScale["Scale Gradients\n1/expert_parallel_world_size"]
        GradScale --> AllReduce["All-Reduce\nOptional"]
        AllReduce --> OptUpdate["Optimizer Update"]
    end
```

Sources: [megablocks/layers/mlp.py:153-160](), [megablocks/layers/mlp.py:157-160]()

The `ScaleGradient` custom autograd function scales gradients by the reciprocal of the expert parallel world size, ensuring correct gradient magnitudes after synchronization.

Sources: [megablocks/layers/mlp.py:18-32]()

## Memory-Optimized MLP Implementations

A key efficiency feature of MegaBlocks is its memory-optimized MLP implementations that carefully manage tensor allocations and reuse memory to minimize the peak memory footprint.

```mermaid
flowchart TD
    Input["Input Tensor"] --> ForwardPass

    subgraph ForwardPass["Forward Pass"]
        SDD["SDD Operation\n(x @ w1.t())"] --> Activation["Activation Function"]
        Activation --> DSD["DSD Operation\n(activation @ w2)"]
    end

    subgraph BackwardPass["Backward Pass"]
        DW2["Compute dw2"] --> DActivation["Compute d_activation"]
        DActivation --> DSDD["Compute d_sdd\n(Reuses memory)"]
        DSDD --> DW1["Compute dw1"]
        DW1 --> DX["Compute dx\n(Reuses memory)"]
    end

    ForwardPass --> |"Save minimal state\nfor backward"| BackwardPass
    BackwardPass --> GradOutput["Gradient Tensors"]
```

Sources: [megablocks/layers/mlp.py:187-305](), [megablocks/layers/mlp.py:397-496]()

Key memory optimization techniques include:

1. **Selective tensor saving**: Only essential tensors are saved for the backward pass
2. **Memory reuse**: Intermediate tensors are reused to minimize allocations
3. **Activation recomputation**: Some activations are recomputed in the backward pass rather than stored
4. **Custom autograd functions**: Precisely control memory allocation and deallocation timing

These techniques are implemented in `MemoryOptimizedMLP` and `MemoryOptimizedGroupedMLP` classes, which are custom autograd functions that manage the forward and backward passes with explicit memory management.

Sources: [megablocks/layers/mlp.py:187-305](), [megablocks/layers/mlp.py:397-496]()

## MLP Variants for Efficiency

MegaBlocks implements multiple MLP variants optimized for different usage patterns, all designed with efficiency in mind:

```mermaid
classDiagram
    class MLP {
        +w1: Parameter
        +w2: Parameter
        +forward(x)
    }
    class SparseMLP {
        +forward(x, topo)
    }
    class GroupedMLP {
        +forward(x, tokens_per_expert)
    }
    class SharedMLP {
        +forward(x)
    }
    class MemoryOptimizedMLP {
        +forward(ctx, x, w1, w2, topo, activation_fn)
        +backward(ctx, grad)
    }
    class MemoryOptimizedGroupedMLP {
        +forward(ctx, x, w1, w2, batch_sizes, activation_fn)
        +backward(ctx, grad)
    }
    
    MLP <|-- SparseMLP
    SparseMLP <|-- GroupedMLP
    MemoryOptimizedMLP --o SparseMLP: uses
    MemoryOptimizedGroupedMLP --o GroupedMLP: uses
```

Sources: [megablocks/layers/mlp.py:91-168](), [megablocks/layers/mlp.py:308-523](), [megablocks/layers/mlp.py:526-574]()

Each MLP variant is specialized for different computation patterns:

1. **MLP**: Base implementation for dense tensor operations
2. **SparseMLP**: Optimized for sparse operations using block-sparse tensors
3. **GroupedMLP**: Further optimized for grouped operations with varying batch sizes
4. **SharedMLP**: Implementation for shared experts that handle all tokens
5. **MemoryOptimizedMLP**: Custom autograd implementation with explicit memory management
6. **MemoryOptimizedGroupedMLP**: Memory-optimized version for grouped operations

Sources: [megablocks/layers/mlp.py:91-168](), [megablocks/layers/mlp.py:308-523](), [megablocks/layers/mlp.py:526-574]()

## Parameter Extension System

MegaBlocks extends PyTorch's tensor system with a custom `MoeParam` class to track parallelism attributes for parameters. This facilitates distributed training and ensures correct parameter handling during forward and backward passes.

```mermaid
flowchart LR
    subgraph "Parameter Extension System"
        Tensor["torch.Tensor"] --> MoeParam["MoeParam"]
        MoeParam --> ParamAttr["expert_model_parallel attribute"]
        MoeParam --> FnSetAttr["set_expert_model_parallel_attributes()"]
        MoeParam --> FnCheckAttr["param_is_expert_model_parallel()"]
        MoeParam --> FnCopyAttr["copy_expert_model_parallel_attributes()"]
    end
```

Sources: [megablocks/layers/mpu.py:12-20](), [megablocks/layers/mpu.py:31-52]()

The system tracks which parameters participate in expert model parallelism, enabling specialized handling for gradient computation, parameter updates, and checkpoint loading/saving.

Sources: [megablocks/layers/mpu.py:19-42]()

## Summary

MegaBlocks' parallelism and efficiency optimizations enable training large MoE models that would otherwise be prohibitively expensive in terms of computation and memory. Key features include:

1. Expert model parallelism with dual sharding strategies (expert and hidden dimension)
2. Memory-optimized MLP implementations with careful tensor management
3. Custom autograd functions that minimize intermediate tensor materialization
4. Extended parameter system for tracking parallelism attributes
5. Gradient scaling for correct distributed optimization

These techniques work together to provide a highly efficient training system for massive MoE models, enabling research and applications that would be impractical with standard approaches.

---

# Page: Expert Model Parallelism

# Expert Model Parallelism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [megablocks/layers/mpu.py](megablocks/layers/mpu.py)

</details>



## Purpose and Scope

This document explains the expert model parallelism system in MegaBlocks, a critical feature that enables efficient training of large Mixture of Experts (MoE) models by distributing expert parameters across multiple devices. Expert model parallelism is specifically concerned with how expert weights are sharded and how computation is distributed across a cluster, allowing MoE models to scale beyond the memory limitations of individual GPUs.

For information about memory optimization techniques used in conjunction with expert parallelism, see [Memory Optimization](#4.2).

## Key Concepts

Expert model parallelism in MegaBlocks handles two distinct types of parallelism:

1. **Expert Sharding**: Distributing experts across devices
2. **Hidden Sharding**: Distributing hidden dimensions across devices

These sharding strategies complement each other to efficiently utilize distributed hardware resources.

```mermaid
flowchart TD
    subgraph "Expert Model Parallelism"
        EP["Expert Parallelism"]
        HP["Hidden Parallelism"]
    end

    EP --> ESD["Expert Sharding Degree (ESD)"]
    HP --> HSD["Hidden Sharding Degree (HSD)"]
    
    ESD --> EPR["Experts Per Rank = Num Experts / ESD"]
    HSD --> FPR["Features Per Rank = Hidden Size / HSD"]
    
    subgraph "Distributed Computation"
        A2A["All-to-All Communication"]
        RC["Rank Coordination"]
    end
    
    EPR --> A2A
    FPR --> A2A
    A2A --> RC
```

Sources: [megablocks/layers/mpu.py:64-93]()

### Sharding Degrees

MegaBlocks calculates sharding degrees based on the model configuration and available hardware:

| Sharding Type | Definition | Calculation |
|---------------|------------|-------------|
| Expert Sharding Degree | Number of ways to shard experts | `min(world_size, moe_num_experts)` |
| Hidden Sharding Degree | Number of ways to shard hidden features | `world_size / expert_sharding_degree` |
| Experts Per Rank | Number of experts assigned to each device | `moe_num_experts / expert_sharding_degree` |
| Features Per Rank | Number of hidden features per device | `ffn_hidden_size / hidden_sharding_degree` |

Sources: [megablocks/layers/mpu.py:65-93]()

## Implementation Details

### MoeParam Extension

MegaBlocks extends the standard PyTorch tensor class with expert model parallel attributes to track sharding information:

```mermaid
classDiagram
    class torch.Tensor {
        +data
        +grad
        +requires_grad
        +device
        +dtype
    }
    
    class MoeParam {
        +expert_model_parallel: bool
    }
    
    torch.Tensor <|-- MoeParam
```

This extension allows the system to identify which parameters participate in expert model parallelism and apply appropriate communication patterns.

Sources: [megablocks/layers/mpu.py:12-20]()

### Helper Functions

MegaBlocks provides several helper functions to manage expert model parallelism:

| Function | Purpose |
|----------|---------|
| `is_moe_param` | Checks if a tensor has expert model parallel attributes |
| `set_expert_model_parallel_attributes` | Assigns parallelism attributes to a tensor |
| `param_is_expert_model_parallel` | Checks if a parameter is marked for expert parallelism |
| `copy_expert_model_parallel_attributes` | Copies parallelism attributes between tensors |
| `get_expert_parallel_world_size` | Returns the total number of processes in the expert parallel group |
| `get_expert_parallel_rank` | Returns the rank of the current process in the expert parallel group |

Sources: [megablocks/layers/mpu.py:19-52]()

## Parallel Group Management

Expert model parallelism relies on process groups to coordinate computation across devices:

```mermaid
graph TD
    subgraph "Process Group Hierarchy"
        WG["World Group (All Processes)"]
        EPG["Expert Parallel Group"]
    end
    
    WG --> |"subset"| EPG
    
    subgraph "Per-Process State"
        EPWS["get_expert_parallel_world_size()"]
        EPR["get_expert_parallel_rank()"]
    end
    
    EPG --> EPWS
    EPG --> EPR
    
    subgraph "Configuration"
        A["Arguments"]
        EMPM["moe_expert_model_parallelism"]
    end
    
    A --> EMPM
    EMPM --> EPG
```

Sources: [megablocks/layers/mpu.py:23-28]()

## Expert Sharding Mechanism

The expert sharding process involves careful calculation to ensure balanced distribution:

```mermaid
flowchart LR
    A["Arguments"] --> |"provides config"| ESD["expert_sharding_degree()"]
    A --> |"provides config"| HSD["hidden_sharding_degree()"]
    
    ESD --> |"depends on"| EPWS["get_expert_parallel_world_size()"]
    ESD --> |"checks"| VE["Validate: num_experts % esd == 0"]
    
    HSD --> |"depends on"| EPWS
    HSD --> |"depends on"| ESD
    HSD --> |"checks"| VH["Validate: hidden_size % hsd == 0"]
    HSD --> |"checks"| VM["Validate: esd * hsd == world_size"]
    
    ESD --> EPR["experts_per_rank()"]
    HSD --> FPR["features_per_rank()"]
```

The expert sharding degree (ESD) and hidden sharding degree (HSD) determine how many experts and how many hidden dimensions are assigned to each rank in the distributed system. The validation checks ensure the model can be properly distributed.

Sources: [megablocks/layers/mpu.py:65-93]()

## Data Flow During Parallel Processing

When processing data through a model utilizing expert parallelism, tokens are routed across devices:

```mermaid
sequenceDiagram
    participant Input as "Input Tensor"
    participant Router as "Router"
    participant AllToAll as "All-to-All Communication"
    participant EP as "Expert Processing"
    participant Combine as "Combine Results"
    participant Output as "Output Tensor"
    
    Input->>Router: Token embeddings
    Router->>AllToAll: Route tokens to appropriate experts
    AllToAll->>EP: Process tokens on devices with assigned experts
    EP->>AllToAll: Return processed tokens
    AllToAll->>Combine: Gather results from all experts
    Combine->>Output: Combined expert outputs
```

The all-to-all communication primitive is key to efficient data movement in the expert parallel system, allowing tokens to be routed to the appropriate devices containing their assigned experts.

Sources: [megablocks/layers/mpu.py:55-61]()

## Configuration Requirements

To use expert model parallelism, several conditions must be met:

1. The number of experts must be divisible by the expert sharding degree:
   ```python
   if (args.moe_num_experts % esd) != 0:
       raise ValueError(f'Cannot shard {args.moe_num_experts} experts {esd} ways.')
   ```

2. The hidden size must be divisible by the hidden sharding degree:
   ```python
   if (args.ffn_hidden_size % hsd) != 0:
       raise ValueError(f'Cannot shard {args.ffn_hidden_size} features {hsd} ways.')
   ```

3. The product of expert sharding degree and hidden sharding degree must equal the world size:
   ```python
   if (esd * hsd) != world_size:
       raise ValueError(
           f"Invalid sharding. 'expert_sharding_degree' ({esd}) * hidden_sharding_degree ({hsd}) != world_size ({world_size})."
       )
   ```

These requirements ensure that experts and hidden dimensions can be evenly distributed across available devices.

Sources: [megablocks/layers/mpu.py:65-86]()

## Integration with Distributed Training

The expert model parallelism system integrates with PyTorch's distributed communication primitives:

```mermaid
graph TD
    subgraph "MegaBlocks Expert Parallelism"
        MPU["mpu.py Functions"]
        MOEPM["MoeParam Class"]
    end
    
    subgraph "PyTorch Distributed"
        DIST["torch.distributed"]
        PG["Process Groups"]
        A2A["All-to-All Primitive"]
        BARRIER["Barrier Synchronization"]
    end
    
    MPU --> |"uses"| DIST
    MPU --> |"uses"| PG
    MPU --> |"uses"| A2A
    MPU --> |"uses"| BARRIER
    
    MOEPM --> |"extends"| TENSOR["torch.Tensor"]
```

The system leverages PyTorch's distributed communication primitives while adding MoE-specific functionality through the extended tensor class and helper functions.

Sources: [megablocks/layers/mpu.py:6-8](), [megablocks/layers/mpu.py:55-61]()

## Practical Considerations

When using expert model parallelism:

1. Tensor attributes must be properly managed to maintain parallelism information during operations
2. The system automatically calculates optimal sharding based on world size and model configuration
3. Communication overhead is minimized by coordinating data movement with the distributed process groups
4. Validation checks prevent runtime errors due to incompatible model and hardware configurations

The expert model parallelism system in MegaBlocks enables training larger MoE models than would otherwise be possible on a single device, making efficient use of distributed computing resources.

---

# Page: Memory Optimization

# Memory Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [megablocks/layers/glu.py](megablocks/layers/glu.py)
- [megablocks/layers/mlp.py](megablocks/layers/mlp.py)

</details>



This page documents the memory optimization techniques implemented in MegaBlocks to efficiently train large Mixture of Experts (MoE) models. Memory efficiency is a critical aspect of training large language models, particularly for MoE architectures where the parameter count can be enormous.

For information about expert model parallelism, see [Expert Model Parallelism](#4.1). For details on backend operations used by these optimized implementations, see [Backend Operations](#5).

## Overview of Memory Optimization Techniques

MegaBlocks implements several memory optimization techniques specifically designed for Mixture of Experts models:

1. **Custom Autograd Functions**: Memory-optimized implementations using PyTorch's custom autograd mechanism
2. **Activation Recomputation**: Strategic recomputation of activations during backward pass to reduce memory footprint
3. **In-place Operations**: Using operations that modify tensors in-place to avoid redundant allocations
4. **Tensor Reuse**: Careful scheduling of tensor allocations to reuse memory where possible
5. **Optimized Initialization**: Memory-efficient weight initialization techniques

Sources: [megablocks/layers/mlp.py:187-305](), [megablocks/layers/mlp.py:397-496](), [megablocks/layers/glu.py:66-170]()

```mermaid
flowchart TD
    subgraph "Memory Optimization Techniques"
        CAF["Custom Autograd Functions"]
        AR["Activation Recomputation"]
        IO["In-place Operations"]
        TR["Tensor Reuse"]
        OI["Optimized Initialization"]
    end

    subgraph "Implementations"
        MOMLP["MemoryOptimizedMLP"]
        MOGMLP["MemoryOptimizedGroupedMLP"]
        MOGGLU["MemoryOptimizedGroupedGLU"]
    end

    CAF --> MOMLP
    CAF --> MOGMLP
    CAF --> MOGGLU
    
    AR --> MOMLP
    AR --> MOGMLP
    AR --> MOGGLU
    
    IO --> MOMLP
    IO --> MOGMLP
    IO --> MOGGLU
    
    TR --> MOMLP
    TR --> MOGMLP
    TR --> MOGGLU
    
    OI --> MOMLP
    OI --> MOGMLP
    OI --> MOGGLU
```

## Memory-Optimized MLP Implementation

The MegaBlocks library includes memory-optimized implementations of MLPs that are specifically designed for efficient training of MoE models. The core of this optimization is the `MemoryOptimizedMLP` class, a custom PyTorch autograd function.

### Architecture and Data Flow

```mermaid
flowchart TD
    Input["Input Tensor (x)"] --> Forward
    W1["Weight 1 (w1)"] --> Forward
    W2["Weight 2 (w2)"] --> Forward
    Topo["Topology (topo)"] --> Forward
    
    subgraph Forward["Forward Pass"]
        SDD["SDD Operation\n(x @ w1.T)"]
        ActFn["Activation Function"]
        DSD["DSD Operation\n(activation_fn_out @ w2)"]
        
        SDD --> ActFn
        ActFn --> DSD
    end
    
    Forward --> Output["Output Tensor"]
    
    Output -- "Gradient" --> Backward
    
    subgraph Backward["Backward Pass (Memory Optimized)"]
        Recompute["Recompute Activation\nFunction Output"]
        ComputeDW2["Compute dw2"]
        ComputeDActFnOut["Compute dactivation_fn_out"]
        ComputeDSDDOut["Compute dsdd_out"]
        ComputeDW1["Compute dw1"]
        ComputeDX["Compute dx"]
        
        Recompute --> ComputeDW2
        Recompute --> ComputeDActFnOut
        ComputeDActFnOut --> ComputeDSDDOut
        ComputeDSDDOut --> ComputeDW1
        ComputeDSDDOut --> ComputeDX
    end
    
    Backward --> GradX["Gradient of x"]
    Backward --> GradW1["Gradient of w1"]
    Backward --> GradW2["Gradient of w2"]
```

Sources: [megablocks/layers/mlp.py:187-305]()

### Key Optimization Techniques

1. **Saving Only Necessary Tensors**: The forward pass saves only the input tensor `x` and the intermediate `sdd_out` data, rather than storing all intermediate activations.

2. **Activation Recomputation**: During the backward pass, the activation function output is recomputed rather than stored:

```mermaid
sequenceDiagram
    participant Forward as Forward Pass
    participant Storage as Memory Storage
    participant Backward as Backward Pass
    
    Forward->>Storage: Store x, sdd_out data
    Forward->>Storage: Store topology information
    Forward->>Storage: Store weights w1, w2
    
    Note over Forward,Storage: No storage of activation_fn_out
    
    Backward->>Storage: Retrieve x, sdd_out, w1, w2, topology
    Backward->>Backward: Recompute activation_fn_out
    
    Note over Backward: Reuse memory allocations for gradients
```

Sources: [megablocks/layers/mlp.py:193-229](), [megablocks/layers/mlp.py:232-302]()

3. **Strategic Tensor Reuse**: The implementation carefully reuses tensor allocations during the backward pass:
   - `dactivation_fn_out` reuses the `activation_fn_out` allocation
   - `dx` reuses the `ddsd_out` allocation

4. **Explicit Memory Management**: Memory reuse is explicitly scheduled with comments documenting the memory management strategy (e.g., "NOTE: This reuses the dactivation_fn_out allocation").

Sources: [megablocks/layers/mlp.py:260-271](), [megablocks/layers/mlp.py:275-302]()

## Memory-Optimized Grouped MLP Implementation

The `MemoryOptimizedGroupedMLP` class extends similar memory optimization techniques to grouped MLPs, which are used when processing tokens are grouped by expert.

### Implementation Details

```mermaid
classDiagram
    class MemoryOptimizedGroupedMLP {
        +forward(ctx, x, w1, w2, batch_sizes, activation_fn)
        +backward(ctx, grad)
    }
    
    class SparseMLP {
        +forward(x, topo)
    }
    
    class GroupedMLP {
        +forward(x, tokens_per_expert)
    }
    
    SparseMLP <|-- GroupedMLP
    MemoryOptimizedGroupedMLP -- GroupedMLP: used by
```

Sources: [megablocks/layers/mlp.py:397-496](), [megablocks/layers/mlp.py:499-523]()

The grouped MLP uses grouped matrix multiplication operations (`gmm`) from the `grouped_gemm_util` module instead of the sparse operations used in the standard MLP. The memory optimization techniques are similar to those in `MemoryOptimizedMLP`:

1. **Activation Recomputation**: The activation function output is recomputed during the backward pass.
2. **Tensor Reuse**: Careful reuse of memory allocations for intermediate results and gradients.

Sources: [megablocks/layers/mlp.py:447-484]()

## Memory-Optimized GLU Implementation

MegaBlocks also includes a memory-optimized implementation for Gated Linear Units (GLU) with the `MemoryOptimizedGroupedGLU` class.

### GLU Architecture and Optimization

```mermaid
flowchart TD
    Input["Input Tensor (x)"] --> Forward
    W1["Weight 1 (w1)"] --> Forward
    V1["Weight V1 (v1)"] --> Forward
    W2["Weight 2 (w2)"] --> Forward
    
    subgraph Forward["GLU Forward Pass"]
        SDDW["gmm(x, w1)\n(First path)"]
        SDDV["gmm(x, v1)\n(Gate path)"]
        ActFn["Activation Function"]
        Mul["Multiplication\n(activation_fn_out * v1_out)"]
        DSD["gmm(result, w2)"]
        
        SDDW --> ActFn
        SDDV --> Mul
        ActFn --> Mul
        Mul --> DSD
    end
    
    Forward --> Output["Output Tensor"]
    
    Output -- "Gradient" --> Backward
    
    subgraph Backward["GLU Backward Pass (Memory Optimized)"]
        Recompute["Recompute Gate Activation"]
        ComputeDW2["Compute dw2"]
        ComputeDActFnOut["Compute dactivation_fn_out"]
        ComputeDSDDOut["Compute dsdd_out and dv1_out"]
        ComputeDW1["Compute dw1"]
        ComputeDV1["Compute dv1"]
        ComputeDX["Compute dx"]
        
        Recompute --> ComputeDW2
        ComputeDW2 --> ComputeDActFnOut
        ComputeDActFnOut --> ComputeDSDDOut
        ComputeDSDDOut --> ComputeDW1
        ComputeDSDDOut --> ComputeDV1
        ComputeDW1 --> ComputeDX
        ComputeDV1 --> ComputeDX
    end
```

Sources: [megablocks/layers/glu.py:66-170]()

The GLU implementation has additional complexity for memory optimization because it involves two parallel paths (the activation path and the gate path). Key memory optimizations include:

1. **Parallel Computation**: Both paths are computed in parallel, but intermediate results are carefully managed to minimize memory usage.
2. **Gradient Recomputation**: During backward, both paths' outputs are recomputed rather than stored.
3. **Tensor Reuse**: Similar to the MLP implementations, tensor allocations are reused where possible.

Sources: [megablocks/layers/glu.py:118-154](), [megablocks/layers/glu.py:161-167]()

## Memory-Efficient Weight Initialization

MegaBlocks includes specific techniques to optimize memory usage during model initialization:

```mermaid
sequenceDiagram
    participant WeightInit as Weight Initialization
    participant GPUMem as GPU Memory
    
    Note over WeightInit: Create target tensors first
    WeightInit->>GPUMem: Allocate w1, w2 tensors
    
    Note over WeightInit: Then create master weights
    WeightInit->>GPUMem: Allocate master_weights
    
    Note over WeightInit: Copy slices to target tensors
    WeightInit->>WeightInit: Copy slices to w1, w2
    
    Note over WeightInit: Free master_weights
    WeightInit->>GPUMem: Release master_weights
```

This approach prevents the PyTorch caching allocator from using the same memory block for both the master weights and the slice, which would cause large increases in peak memory usage.

Sources: [megablocks/layers/mlp.py:127-151](), [megablocks/layers/mlp.py:332-358]()

## Memory Optimization in Model Usage

### Activating Memory Optimizations

Memory optimization can be activated using the `memory_optimized_mlp` flag in the Arguments configuration:

```python
# Example of enabling memory optimizations
args = Arguments(memory_optimized_mlp=True)
```

When enabled, the appropriate memory-optimized implementation will be used:

```mermaid
flowchart TD
    Args["Arguments Configuration"]
    Check["memory_optimized_mlp?"]
    Standard["Standard Implementation"]
    MemOpt["Memory-Optimized Implementation"]
    
    Args --> Check
    Check -- "True" --> MemOpt
    Check -- "False" --> Standard
    
    subgraph "SparseMLP.forward()"
        SMCheck["Check args.memory_optimized_mlp"]
        SMMO["Use memory_optimized_mlp()"]
        SMStd["Use standard operations"]
        
        SMCheck -- "True" --> SMMO
        SMCheck -- "False" --> SMStd
    end
    
    subgraph "GroupedMLP.forward()"
        GMCheck["Check args.memory_optimized_mlp"]
        GMMO["Use memory_optimized_grouped_mlp()"]
        GMStd["Use standard operations"]
        
        GMCheck -- "True" --> GMMO
        GMCheck -- "False" --> GMStd
    end
    
    subgraph "GroupedGLU.forward()"
        GGCheck["Check args.memory_optimized_mlp"]
        GGMO["Use memory_optimized_grouped_glu()"]
        GGStd["Use standard operations"]
        
        GGCheck -- "True" --> GGMO
        GGCheck -- "False" --> GGStd
    end
```

Sources: [megablocks/layers/mlp.py:382-394](), [megablocks/layers/mlp.py:510-523](), [megablocks/layers/glu.py:190-205]()

## Memory Optimization Limitations

There are some limitations to the memory optimization techniques used in MegaBlocks:

1. **SparseGLU Limitations**: Memory optimization is not yet supported with GLU for sparse kernels, as noted in the code:
   ```python
   if self.args.memory_optimized_mlp:
       raise NotImplementedError(
           'Memory optimized implementation not yet supported with GLU with sparse kernels.',
       )
   ```

2. **Complex Gradients**: All inputs must need gradients for the memory-optimized implementations to work correctly.

Sources: [megablocks/layers/glu.py:48-51](), [megablocks/layers/mlp.py:235-237](), [megablocks/layers/mlp.py:436-438]()

## Summary

Memory optimization in MegaBlocks is implemented through careful manual scheduling of memory allocation and deallocation, strategic recomputation of activations during the backward pass, and tensor reuse. These techniques enable efficient training of large Mixture of Experts models by reducing the memory footprint, particularly during the backward pass where memory usage typically peaks.

The memory optimization techniques in MegaBlocks are implemented as custom autograd functions that provide fine-grained control over both forward and backward computation, ensuring that memory usage is minimized without sacrificing computational performance.

---

# Page: Backend Operations

# Backend Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [megablocks/backend/kernels.py](megablocks/backend/kernels.py)
- [megablocks/ops/binned_scatter.py](megablocks/ops/binned_scatter.py)
- [megablocks/ops/padded_scatter.py](megablocks/ops/padded_scatter.py)

</details>



The Backend Operations in MegaBlocks encompass the low-level, high-performance operations that enable efficient implementation of Mixture of Experts (MoE) models. This document details the core operations, their implementation, and how they support the rest of the MegaBlocks architecture. For information about higher-level components such as MoE layers, see [Mixture of Experts (MoE)](#2.1), or for the dMoE implementation, see [Dropless Mixture of Experts (dMoE)](#2.2).

## Overview

MegaBlocks implements highly optimized sparse operations that serve as the foundation for efficient MoE training. These operations primarily focus on token routing - moving token representations between a sequential layout and expert-specific layouts during the forward and backward passes.

```mermaid
flowchart TB
    subgraph "Backend Operations"
        direction TB
        GatherOps["Gather Operations"]
        ScatterOps["Scatter Operations"]
        WGradOps["Weight Gradient Operations"]
        
        GatherOps --> ScatterOps
        ScatterOps --> WGradOps
    end
    
    subgraph "Higher-Level Components"
        MoE["MoE Layers"]
        dMoE["dMoE Layers"]
        MLP["MLP Variants"]
    end
    
    MoE --> GatherOps
    MoE --> ScatterOps
    dMoE --> GatherOps
    dMoE --> ScatterOps
    MLP --> GatherOps
    MLP --> ScatterOps
```

Sources: [megablocks/backend/kernels.py:1-544]()

## Core Operations

The backend implements three main categories of operations, each with specialized variants:

1. **Gather Operations**: Collect token representations from their sequential layout and organize them by expert assignment
2. **Scatter Operations**: Distribute processed token representations from expert-specific layouts back to their original sequence positions
3. **Weight Gradient Operations**: Compute gradients for the routing weights during backpropagation

Each category has different implementations based on the specific data organization strategy:

| Operation Type | Standard | Padded | Binned |
|---------------|----------|--------|--------|
| Gather | `gather` | `padded_gather` | `binned_gather` |
| Scatter | `scatter` | `padded_scatter` | `binned_scatter` |
| Weight Gradient | `scatter_wgrad` | `padded_scatter_wgrad` | `binned_scatter_wgrad` |

Sources: [megablocks/backend/kernels.py:107-138](), [megablocks/backend/kernels.py:141-207](), [megablocks/backend/kernels.py:279-307](), [megablocks/backend/kernels.py:392-543]()

## Data Organization Strategies

MegaBlocks implements different strategies for organizing token data when routing to experts:

```mermaid
flowchart LR
    subgraph "Token Sequence"
        direction LR
        Tokens["Input Tokens"]
    end
    
    Tokens --> Router{"Router"}
    
    Router --> StandardOp["Standard Operations"]
    Router --> PaddedOp["Padded Operations"]
    Router --> BinnedOp["Binned Operations"]
    
    subgraph "Standard Format"
        direction TB
        StandardGather["gather()"]
        StandardScatter["scatter()"]
        StandardGather --> StandardScatter
    end
    
    subgraph "Padded Format"
        direction TB
        PaddedGather["padded_gather()"]
        PaddedScatter["padded_scatter()"]
        PaddedGather --> PaddedScatter
    end
    
    subgraph "Binned Format"
        direction TB
        BinnedGather["binned_gather()"]
        BinnedScatter["binned_scatter()"]
        BinnedGather --> BinnedScatter
    end
    
    StandardOp --> StandardGather
    PaddedOp --> PaddedGather
    BinnedOp --> BinnedGather
```

Sources: [megablocks/backend/kernels.py:107-138](), [megablocks/backend/kernels.py:392-418]()

### Standard Operations

The standard gather and scatter operations handle token routing without padding or binning. They're more straightforward but may be less efficient for irregular assignments.

### Padded Operations

Padded operations add padding to ensure better memory alignment and more efficient computation:

- **Purpose**: Handle irregular expert assignment distributions while maintaining computational efficiency
- **Implementation**: Uses padded bins to align memory access patterns

Sources: [megablocks/ops/padded_scatter.py:1-99](), [megablocks/backend/kernels.py:27-138]()

### Binned Operations

Binned operations organize tokens into fixed-size bins per expert:

- **Purpose**: Optimize for cases where experts handle similar numbers of tokens
- **Implementation**: Arranges tokens in a structure indexed by `[expert_idx][token_idx]`

Sources: [megablocks/ops/binned_scatter.py:1-60](), [megablocks/backend/kernels.py:310-450]()

## Kernel Implementation

The backend operations are implemented using Triton, a language and compiler for writing efficient custom GPU kernels.

```mermaid
flowchart TB
    subgraph "PyTorch Integration"
        direction LR
        PadScatterOp["PaddedScatterOp (autograd.Function)"]
        BinScatterOp["BinnedScatterOp (autograd.Function)"]
    end
    
    subgraph "Kernel Implementation"
        direction TB
        PaddedCopy["_padded_copy"]
        BinnedCopy["_binned_copy"]
        PaddedCopyWgrad["_padded_copy_wgrad"]
        BinnedCopyWgrad["_binned_copy_wgrad"]
    end
    
    subgraph "Public API"
        direction LR
        PaddedGather["padded_gather()"]
        PaddedScatter["padded_scatter()"]
        BinnedGather["binned_gather()"]
        BinnedScatter["binned_scatter()"]
    end
    
    PadScatterOp --> PaddedScatter
    PadScatterOp --> PaddedGather
    BinScatterOp --> BinnedScatter
    BinScatterOp --> BinnedGather
    
    PaddedScatter --> PaddedCopy
    PaddedGather --> PaddedCopy
    BinnedScatter --> BinnedCopy
    BinnedGather --> BinnedCopy
    
    PaddedScatter --> PaddedCopyWgrad
    BinnedScatter --> BinnedCopyWgrad
```

Sources: [megablocks/backend/kernels.py:34-106](), [megablocks/backend/kernels.py:316-388](), [megablocks/backend/kernels.py:227-303](), [megablocks/backend/kernels.py:457-543]()

### Triton Kernel Optimization

The kernels are optimized using Triton's autotuning capabilities to select the best kernel parameters:

```python
@triton.autotune(
    configs=[
        triton.Config({'BLOCK_X': 64}, num_warps=2),
        triton.Config({'BLOCK_X': 128}, num_warps=2),
        triton.Config({'BLOCK_X': 256}, num_warps=2),
        triton.Config({'BLOCK_X': 128}, num_warps=4),
        triton.Config({'BLOCK_X': 256}, num_warps=4),
    ],
    key=['NUM_COLUMNS'],
)
```

This approach automatically tests different thread block sizes and warp counts to find the most efficient configuration for each specific hardware and input size.

Sources: [megablocks/backend/kernels.py:34-43](), [megablocks/backend/kernels.py:217-226](), [megablocks/backend/kernels.py:315-324](), [megablocks/backend/kernels.py:457-466]()

## PyTorch Integration

The backend operations integrate with PyTorch's autograd system for seamless gradient computation:

```mermaid
classDiagram
    class torch.autograd.Function {
        +static forward()
        +static backward()
    }
    
    class PaddedScatterOp {
        +static forward(ctx, x, indices, bin_ids, weights, bins, padded_bins, top_k)
        +static backward(ctx, grad)
    }
    
    class BinnedScatterOp {
        +static forward(ctx, x, indices, weights, bins, top_k)
        +static backward(ctx, grad)
    }
    
    torch.autograd.Function <|-- PaddedScatterOp
    torch.autograd.Function <|-- BinnedScatterOp
    
    PaddedScatterOp ..> kernels.padded_scatter
    PaddedScatterOp ..> kernels.padded_gather
    PaddedScatterOp ..> kernels.padded_scatter_wgrad
    
    BinnedScatterOp ..> kernels.binned_scatter
    BinnedScatterOp ..> kernels.binned_gather
    BinnedScatterOp ..> kernels.binned_scatter_wgrad
```

Sources: [megablocks/ops/padded_scatter.py:11-98](), [megablocks/ops/binned_scatter.py:11-59]()

### Custom Forward and Backward

Each operation implements custom forward and backward methods:

1. **Forward Pass**: Saves necessary tensors for gradient computation and calls the appropriate kernel
2. **Backward Pass**: Computes gradients with respect to the inputs and routing weights

Example from `PaddedScatterOp`:

```python
@staticmethod
@custom_fwd
def forward(ctx, x, indices, bin_ids, weights, bins, padded_bins, top_k):
    maybe_x = [x] if ctx.needs_input_grad[3] else []
    ctx.save_for_backward(indices, bin_ids, weights, bins, padded_bins, *maybe_x)
    ctx.top_k = top_k
    ctx.x_shape = x.shape
    return kernels.padded_scatter(x, indices, bin_ids, weights, bins, padded_bins, top_k)
```

Sources: [megablocks/ops/padded_scatter.py:14-45](), [megablocks/ops/binned_scatter.py:14-35]()

## Data Flow During MoE Forward Pass

```mermaid
sequenceDiagram
    participant Tokens as "Input Tokens"
    participant Router as "Router"
    participant Gather as "Gather Operation"
    participant Experts as "Expert MLPs"
    participant Scatter as "Scatter Operation"
    participant Output as "Output Tokens"
    
    Tokens->>Router: Forward pass
    Router->>Router: Calculate token-to-expert assignments
    Router->>Gather: indices, bin_ids, weights, bins
    Gather->>Experts: Expertly organized tokens
    Experts->>Experts: Process tokens
    Experts->>Scatter: Processed tokens
    Scatter->>Output: Reorganize to original sequence
```

Sources: [megablocks/backend/kernels.py:107-138](), [megablocks/backend/kernels.py:141-170]()

## Technical Details

### Gather Operation Logic

The gather operation works as follows:

1. Takes a sequence of tokens and expert assignments
2. For each token-expert assignment:
   - Identifies the source token and destination expert bin
   - Copies the token to the appropriate position in the expert storage
   - Applies routing weights if provided

### Scatter Operation Logic

The scatter operation is essentially the reverse:

1. Takes expert-processed tokens and their original assignments
2. For each token:
   - Identifies the source expert bin and destination sequence position
   - Copies the processed token back to its original position
   - Applies routing weights if provided
3. If a token was assigned to multiple experts (top_k > 1), aggregates the results

Sources: [megablocks/backend/kernels.py:171-207]()

### Weight Gradient Computation

For gradient computation with respect to routing weights:

1. Computes the element-wise product of:
   - Expert-processed token values
   - Gradients flowing back through the network
2. Sums these products to calculate how routing weight changes affect the output

Sources: [megablocks/backend/kernels.py:210-308](), [megablocks/backend/kernels.py:456-543]()

## Usage in Higher-Level Components

These backend operations serve as building blocks for higher-level components in MegaBlocks:

1. **MoE Layers**: Use gather/scatter to route tokens to appropriate experts
2. **dMoE Layers**: Leverage padded operations for improved token handling
3. **Sparse MLPs**: Utilize efficient gather/scatter for block-sparse computation

Sources: [megablocks/ops/padded_scatter.py:80-98](), [megablocks/ops/binned_scatter.py:59-60]()

## Performance Considerations

The backend operations are highly optimized for GPU execution with several key optimizations:

- **Memory Access Patterns**: Designed to minimize non-coalesced memory access
- **Thread Block Tuning**: Automatic parameter tuning for optimal GPU utilization
- **Memory Overhead**: Minimized by only saving necessary tensors for backward pass
- **Custom Kernels**: Direct implementation in Triton avoids overhead of generic PyTorch operations

Sources: [megablocks/backend/kernels.py:34-43](), [megablocks/ops/padded_scatter.py:26-34]()

These optimizations make MegaBlocks highly efficient for training large MoE models, particularly when dealing with sparse expert activations that would otherwise be inefficient with standard deep learning frameworks.

---

# Page: Gather and Scatter Operations

# Gather and Scatter Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [megablocks/ops/binned_gather.py](megablocks/ops/binned_gather.py)
- [megablocks/ops/padded_gather.py](megablocks/ops/padded_gather.py)
- [megablocks/ops/padded_scatter.py](megablocks/ops/padded_scatter.py)

</details>



## Purpose and Overview

This document describes the gather and scatter operations implemented in MegaBlocks, which are fundamental mechanisms for efficient token routing in Mixture of Experts (MoE) models. These specialized operations enable the dynamic movement of tokens between their original sequence positions and their assigned experts during forward and backward passes, forming a critical part of MegaBlocks' efficient sparse computation system.

For information about other low-level operations, see [Sparse Matrix Operations](#5.2) and [Grouped GEMM Operations](#5.3).

## Role in MoE Token Routing

In MoE architectures, tokens need to be:
1. Routed from their original positions to their assigned experts
2. Processed by the experts
3. Returned to their original positions in the sequence

Gather and scatter operations handle steps 1 and 3 respectively, enabling efficient movement of tokens while preserving gradient flow during backpropagation.

```mermaid
flowchart LR
    subgraph "Token Sequence"
        OriginalTokens["Original Token Sequence"]
        ProcessedTokens["Processed Token Sequence"]
    end
    
    subgraph "Routing Layer"
        Router["Router Component"]
        TopK["Top-K Experts Selection"]
    end
    
    subgraph "Movement Operations"
        Gather["Gather Operations
        - Padded Gather
        - Binned Gather"]
        Scatter["Scatter Operations
        - Padded Scatter"]
    end
    
    subgraph "Expert Processing"
        Expert1["Expert 1"]
        Expert2["Expert 2"]
        ExpertN["Expert N"]
    end
    
    OriginalTokens --> Router
    Router --> TopK
    TopK --> Gather
    Gather --> Expert1
    Gather --> Expert2
    Gather --> ExpertN
    Expert1 --> Scatter
    Expert2 --> Scatter
    ExpertN --> Scatter
    Scatter --> ProcessedTokens
```

Sources: [megablocks/ops/padded_gather.py](), [megablocks/ops/padded_scatter.py](), [megablocks/ops/binned_gather.py]()

## Gather Operations

Gather operations collect tokens from their original positions and group them by their assigned experts. MegaBlocks implements two main types of gather operations:

### Padded Gather

The padded gather operation collects tokens based on expert assignments and groups them into padded bins for efficient processing.

```mermaid
flowchart LR
    subgraph "Inputs"
        x["x: Input Tensor"]
        indices["indices: Token Indices"]
        bin_ids["bin_ids: Bin Assignments"]
        bins["bins: Bin Sizes"]
        padded_bins["padded_bins: Padded Bin Sizes"]
    end
    
    subgraph "PaddedGatherOp"
        forward["forward()
        - Collects tokens by indices
        - Groups by bins
        - Applies padding"]
        
        backward["backward()
        - Uses PaddedScatter
        - Returns gradients"]
    end
    
    x --> forward
    indices --> forward
    bin_ids --> forward
    bins --> forward
    padded_bins --> forward
    
    forward --> output["Gathered Tokens Tensor"]
    grad["Gradient"] --> backward
    backward --> dgrad["Input Gradients"]
```

The `PaddedGatherOp` is implemented as a custom autograd function, allowing for efficient backpropagation. It takes the following parameters:
- `x`: The input tensor containing token features
- `indices`: Indices mapping original token positions to expert assignments
- `bin_ids`: Bin assignments for tokens
- `bins`: The size of each bin
- `padded_bins`: The padded size of each bin to ensure efficient computation
- `top_k`: The number of experts each token is assigned to

During backpropagation, it uses the `padded_scatter` operation to propagate gradients back to the input tensor.

Sources: [megablocks/ops/padded_gather.py:11-55]()

### Binned Gather

The binned gather operation is a specialized gather that works with binned data structures, providing a simpler interface for token gathering.

```mermaid
flowchart LR
    subgraph "Inputs"
        x["x: Input Tensor"]
        indices["indices: Token Indices"]
        bins["bins: Bin Sizes"]
        bin_size["bin_size: Size per Bin"]
        top_k["top_k: Experts per Token"]
    end
    
    subgraph "BinnedGatherOp"
        forward["forward()
        - Groups tokens by bins
        - Maintains top-k assignments"]
        
        backward["backward()
        - Uses binned_scatter
        - Returns gradients"]
    end
    
    x --> forward
    indices --> forward
    bins --> forward
    bin_size --> forward
    top_k --> forward
    
    forward --> output["Gathered Binned Tokens"]
    grad["Gradient"] --> backward
    backward --> dgrad["Input Gradients"]
```

Like `PaddedGatherOp`, the `BinnedGatherOp` is also implemented as a custom autograd function. It takes these parameters:
- `x`: The input tensor
- `indices`: Token indices
- `bins`: Bin assignments
- `bin_size`: The size of each bin
- `top_k`: The number of top experts per token

In the backward pass, it uses the `binned_scatter` operation to propagate gradients back to the input.

Sources: [megablocks/ops/binned_gather.py:11-37]()

## Scatter Operations

Scatter operations perform the inverse of gather operations, taking processed tokens from experts and returning them to their original positions in the sequence.

### Padded Scatter

The padded scatter operation takes tokens processed by experts and distributes them back to their original positions, optionally applying weights to the tokens.

```mermaid
flowchart LR
    subgraph "Inputs"
        x["x: Expert Output Tensor"]
        indices["indices: Token Indices"]
        bin_ids["bin_ids: Bin Assignments"]
        weights["weights: Token Weights"]
        bins["bins: Bin Sizes"]
        padded_bins["padded_bins: Padded Bin Sizes"]
        top_k["top_k: Experts per Token"]
    end
    
    subgraph "PaddedScatterOp"
        forward["forward()
        - Distributes tokens back
        - Applies weights
        - Handles padding"]
        
        backward["backward()
        - Computes input gradients
        - Computes weight gradients
        - Uses padded_gather"]
    end
    
    x --> forward
    indices --> forward
    bin_ids --> forward
    weights --> forward
    bins --> forward
    padded_bins --> forward
    top_k --> forward
    
    forward --> output["Original Sequence with Expert Outputs"]
    grad["Gradient"] --> backward
    backward --> dgrad["Input Gradients"]
    backward --> wgrad["Weight Gradients"]
```

The `PaddedScatterOp` is implemented as a custom autograd function with these parameters:
- `x`: The expert output tensor
- `indices`: Indices mapping expert outputs back to original token positions
- `bin_ids`: Bin assignments for tokens
- `weights`: Optional weights for each token (for weighted combination of expert outputs)
- `bins`: The size of each bin
- `padded_bins`: The padded size of each bin
- `top_k`: The number of experts each token is assigned to

During backpropagation, it computes gradients for both the input tensor and the weights (if needed) using `padded_gather` and `padded_scatter_wgrad` respectively.

Sources: [megablocks/ops/padded_scatter.py:11-98]()

## Implementation Details

All gather and scatter operations in MegaBlocks are implemented as custom autograd functions to ensure efficient gradient computation. They rely on highly optimized CUDA kernels from the `megablocks.backend.kernels` module.

### Key Implementation Characteristics

1. **Custom Autograd Functions**: All operations extend `torch.autograd.Function` to define custom forward and backward passes
2. **Contiguous Tensors**: Gradients are explicitly made contiguous to ensure efficient memory access in CUDA kernels
3. **Saved Tensors**: During forward pass, necessary tensors are saved for gradient computation in the backward pass
4. **Custom CUDA Kernels**: All operations use optimized CUDA kernels from `megablocks.backend.kernels`
5. **AutoCast Support**: Operations use `custom_fwd` and `custom_bwd` decorators for proper autocast behavior

```mermaid
classDiagram
    class torch.autograd.Function {
        +static forward()
        +static backward()
    }
    
    class PaddedGatherOp {
        +static forward(ctx, x, indices, bin_ids, bins, padded_bins, top_k)
        +static backward(ctx, grad)
    }
    
    class PaddedScatterOp {
        +static forward(ctx, x, indices, bin_ids, weights, bins, padded_bins, top_k)
        +static backward(ctx, grad)
    }
    
    class BinnedGatherOp {
        +static forward(ctx, x, indices, bins, bin_size, top_k)
        +static backward(ctx, grad)
    }
    
    torch.autograd.Function <|-- PaddedGatherOp
    torch.autograd.Function <|-- PaddedScatterOp
    torch.autograd.Function <|-- BinnedGatherOp
```

Sources: [megablocks/ops/padded_gather.py:11-55](), [megablocks/ops/padded_scatter.py:11-98](), [megablocks/ops/binned_gather.py:11-37]()

## Token Flow Through Gather and Scatter

The gather and scatter operations work together to implement efficient token routing in MoE models. Here's how tokens flow through the system:

```mermaid
sequenceDiagram
    participant TokenSeq as "Token Sequence"
    participant Router as "Router"
    participant Gather as "Gather Operations"
    participant Experts as "Expert MLPs"
    participant Scatter as "Scatter Operations"
    
    TokenSeq->>Router: Input tokens
    Router->>Router: Compute expert assignments
    Router->>Gather: Tokens, indices, bins
    Gather->>Experts: Gathered tokens by expert
    Experts->>Scatter: Processed tokens
    Scatter->>TokenSeq: Scattered tokens back to original positions
    
    Note over Gather,Scatter: During backward pass, the operations are reversed
```

1. **Input Phase**: Input tokens enter the MoE layer
2. **Routing Phase**: The router assigns tokens to experts and generates indices, bin assignments, and weights
3. **Gather Phase**: Gather operations collect tokens for each expert based on assignments
4. **Processing Phase**: Each expert processes its assigned tokens
5. **Scatter Phase**: Scatter operations return processed tokens to their original positions
6. **Output Phase**: The re-assembled token sequence proceeds to the next layer

During backpropagation, this process is reversed, with scatter operations used to propagate gradients during the backward pass of gather operations, and vice versa.

Sources: [megablocks/ops/padded_gather.py:11-55](), [megablocks/ops/padded_scatter.py:11-98](), [megablocks/ops/binned_gather.py:11-37]()

## Summary

Gather and scatter operations are core components of MegaBlocks' efficient implementation of Mixture of Experts models. They enable the dynamic routing of tokens to experts and back, allowing the model to use specialized experts for different tokens while maintaining efficient computation through optimized CUDA kernels and custom autograd functions.

These operations exemplify the focus on performance and efficiency in MegaBlocks, providing the low-level mechanisms needed for scaling large MoE models.

---

# Page: Sparse Matrix Operations

# Sparse Matrix Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [megablocks/backend/kernels.py](megablocks/backend/kernels.py)
- [megablocks/ops/binned_scatter.py](megablocks/ops/binned_scatter.py)

</details>



This document details the sparse matrix operations used in MegaBlocks to efficiently handle token routing in Mixture of Experts (MoE) models. These operations are crucial for the efficient movement of token representations between the main processing flow and expert networks during both forward and backward passes.

For information about gather and scatter operations specifically, see [Gather and Scatter Operations](#5.1).
For details about grouped GEMM operations, see [Grouped GEMM Operations](#5.3).

## Overview

Sparse matrix operations in MegaBlocks enable efficient handling of the sparse computation patterns that emerge in MoE architectures, where each token is typically processed by only a subset of experts. These operations are implemented using Triton kernels for high performance on GPUs.

## Data Flow Architecture

The following diagram illustrates how sparse matrix operations fit into the overall MoE architecture:

```mermaid
flowchart LR
    Input["Input Tokens"] --> Router["Router"]
    Router --> |"Routing Decisions"| GatherOps["Gather Operations"]
    GatherOps --> |"Grouped Tokens"| Experts["Expert MLPs"]
    Experts --> |"Processed Tokens"| ScatterOps["Scatter Operations"]
    ScatterOps --> Output["Output Tokens"]
    
    subgraph "Sparse Matrix Operations"
        GatherOps
        ScatterOps
    end
```

Sources: [megablocks/backend/kernels.py:107-169](), [megablocks/backend/kernels.py:392-449]()

## Operation Types

MegaBlocks implements several variants of sparse matrix operations to handle different routing scenarios efficiently:

```mermaid
flowchart TD
    subgraph "Standard Operations"
        StandardGather["gather(x, indices, bin_ids, weights, bins, top_k)"]
        StandardScatter["scatter(x, indices, bin_ids, weights, bins, top_k)"]
    end
    
    subgraph "Padded Operations"
        PaddedGather["padded_gather(x, indices, bin_ids, weights, bins, padded_bins, top_k)"]
        PaddedScatter["padded_scatter(x, indices, bin_ids, weights, bins, padded_bins, top_k)"]
    end
    
    subgraph "Binned Operations"
        BinnedGather["binned_gather(x, indices, weights, bins, expert_capacity, top_k)"]
        BinnedScatter["binned_scatter(x, indices, weights, bins, top_k)"]
    end
    
    StandardGather --> |"No padding"| BasicGather["Basic gather operation"]
    PaddedGather --> |"With padding"| BasicGather
    BinnedGather --> |"Expert-specific bins"| BasicGather
    
    StandardScatter --> |"No padding"| BasicScatter["Basic scatter operation"]
    PaddedScatter --> |"With padding"| BasicScatter
    BinnedScatter --> |"Expert-specific bins"| BasicScatter
```

Sources: [megablocks/backend/kernels.py:141-207](), [megablocks/backend/kernels.py:392-449]()

### Operation Comparison

| Operation | Padding | Input Shape | Output Shape | Use Case |
|-----------|---------|-------------|--------------|----------|
| `gather` | No | (tokens, hidden_size) | (tokens * top_k, hidden_size) | Standard token gathering |
| `padded_gather` | Yes | (tokens, hidden_size) | (output_rows, hidden_size) | Token gathering with padding |
| `binned_gather` | No | (tokens, hidden_size) | (num_experts, expert_capacity, hidden_size) | Expert-specific gathering |
| `scatter` | No | (tokens * top_k, hidden_size) | (tokens, hidden_size) | Standard token scattering |
| `padded_scatter` | Yes | (output_rows, hidden_size) | (tokens, hidden_size) | Token scattering with padding |
| `binned_scatter` | No | (num_experts, expert_capacity, hidden_size) | (tokens, hidden_size) | Expert-specific scattering |

Sources: [megablocks/backend/kernels.py:106-207](), [megablocks/backend/kernels.py:392-449]()

## Gather Operations

Gather operations collect tokens assigned to the same expert based on routing decisions. There are three main implementations:

1. **Standard Gather (`gather`)**: Collects tokens without padding, using the same bins for both source and destination.
   
2. **Padded Gather (`padded_gather`)**: Employs padded bins for more efficient memory access patterns, which can improve performance on GPUs.
   
3. **Binned Gather (`binned_gather`)**: Organizes tokens into expert-specific bins, creating a tensor with shape (num_experts, expert_capacity, hidden_size).

These operations all rely on the `_padded_copy` or `_binned_copy` Triton kernels for efficient implementation.

Sources: [megablocks/backend/kernels.py:107-138](), [megablocks/backend/kernels.py:141-170](), [megablocks/backend/kernels.py:392-418]()

## Scatter Operations

Scatter operations distribute expert outputs back to the original token positions:

1. **Standard Scatter (`scatter`)**: Distributes tokens without padding.
   
2. **Padded Scatter (`padded_scatter`)**: Uses padded bins for more efficient computation.
   
3. **Binned Scatter (`binned_scatter`)**: Distributes outputs from expert-specific bins back to token space.

All scatter operations perform a reduction when a token is processed by multiple experts (`top_k > 1`), summing the contributions from each expert.

Sources: [megablocks/backend/kernels.py:173-203](), [megablocks/backend/kernels.py:206-207](), [megablocks/backend/kernels.py:421-449]()

## Gradient Computation

For the backward pass, MegaBlocks implements specialized gradient computation functions:

1. **Padded Scatter Gradient (`padded_scatter_wgrad`)**: Computes gradients for padded scatter weights.
   
2. **Standard Scatter Gradient (`scatter_wgrad`)**: Wrapper around `padded_scatter_wgrad` with same bins.
   
3. **Binned Scatter Gradient (`binned_scatter_wgrad`)**: Computes gradients for binned scatter weights.

These operations use specialized kernels (`_padded_copy_wgrad` and `_binned_copy_wgrad`) to efficiently compute gradients with respect to the weights.

Sources: [megablocks/backend/kernels.py:227-276](), [megablocks/backend/kernels.py:306-307](), [megablocks/backend/kernels.py:521-543]()

## Integration with PyTorch Autograd

The sparse matrix operations are integrated with PyTorch's autograd system using custom autograd functions. For example, the `BinnedScatterOp` class provides differentiable binned scatter operations:

```python
class BinnedScatterOp(torch.autograd.Function):
    @staticmethod
    @custom_fwd
    def forward(ctx, x, indices, weights, bins, top_k):
        # Save for backward pass
        ctx.save_for_backward(x, indices, weights, bins)
        return kernels.binned_scatter(x, indices, weights, bins, top_k)

    @staticmethod
    @custom_bwd
    def backward(ctx, grad):
        # Compute gradients
        x, indices, weights, bins = ctx.saved_tensors
        out = kernels.binned_gather(grad, indices, weights, bins, ctx.bin_size, ctx.top_k)
        
        wgrad = None
        if ctx.needs_input_grad[2]:
            wgrad = kernels.binned_scatter_wgrad(x, grad, indices, bins, ctx.top_k)
        return out, None, wgrad, None, None
```

Sources: [megablocks/ops/binned_scatter.py:12-57]()

## Detailed Data Flow

The following diagram illustrates the detailed data flow in an MoE layer utilizing sparse matrix operations:

```mermaid
flowchart LR
    subgraph "Token Processing"
        TokenInput["Token Input\n(tokens, hidden_size)"] --> Router["Router"]
        Router --> |"indices, bin_ids,\nweights, bins"| GatherOp["Gather Operation"]
        GatherOp --> |"Grouped Tokens"| ExpertInput["Expert Input\n(varies by gather type)"]
    end
    
    subgraph "Expert Processing"
        ExpertInput --> ExpertMLP["Expert MLPs"]
        ExpertMLP --> ExpertOutput["Expert Output\n(varies by gather type)"]
    end
    
    subgraph "Output Processing"
        ExpertOutput --> ScatterOp["Scatter Operation"]
        Router --> |"indices, bin_ids,\nweights, bins"| ScatterOp
        ScatterOp --> TokenOutput["Token Output\n(tokens, hidden_size)"]
    end
```

Sources: [megablocks/backend/kernels.py:107-169](), [megablocks/backend/kernels.py:392-449](), [megablocks/ops/binned_scatter.py:12-56]()

## Key Parameters

The sparse matrix operations use several key parameters to control their behavior:

| Parameter | Type | Description |
|-----------|------|-------------|
| `x` | Tensor | Input tensor for the operation |
| `indices` | Tensor | Indices for token mapping (shape: tokens * top_k) |
| `bin_ids` | Tensor | Bin IDs for organizing tokens (shape: tokens * top_k) |
| `weights` | Tensor | Optional weights for scaling token values (shape: tokens * top_k) |
| `bins` | Tensor | Bounds of token indices for each expert (shape: num_experts) |
| `padded_bins` | Tensor | Padded bounds for efficient computation (shape: num_experts) |
| `top_k` | int | Number of experts each token is routed to |
| `expert_capacity` | int | Maximum number of tokens per expert |

Sources: [megablocks/backend/kernels.py:107-170](), [megablocks/backend/kernels.py:392-418]()

## Implementation with Triton Kernels

At the core of MegaBlocks' sparse matrix operations are highly optimized Triton kernels:

1. **Padded Copy Kernel (`_padded_copy`)**: The main kernel for padded gather and scatter operations, handling token movement with optional scaling.

2. **Binned Copy Kernel (`_binned_copy`)**: Specialized kernel for binned operations, organizing tokens into expert-specific bins.

3. **Weight Gradient Kernels**: `_padded_copy_wgrad` and `_binned_copy_wgrad` compute gradients with respect to routing weights.

These kernels use Triton's autotuning to automatically select the optimal configuration for different input sizes.

Sources: [megablocks/backend/kernels.py:34-105](), [megablocks/backend/kernels.py:315-390](), [megablocks/backend/kernels.py:227-276]()

## Performance Considerations

The sparse matrix operations in MegaBlocks are designed with several performance optimizations:

1. **Triton Kernels**: Leveraging Triton for high-performance GPU kernel implementation.

2. **Autotuning**: Automatically selecting optimal kernel configurations for different input sizes.

3. **Padding**: Using padded variants to improve memory access patterns and reduce fragmentation.

4. **Binning**: Organizing tokens into expert-specific bins for more efficient expert computation.

5. **Avoiding Atomics**: Using a two-step approach for reduction to avoid slow atomic operations.

These optimizations are crucial for the efficient training of large MoE models, where token routing can become a performance bottleneck if not implemented carefully.

---

# Page: Grouped GEMM Operations

# Grouped GEMM Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [megablocks/grouped_gemm_util.py](megablocks/grouped_gemm_util.py)
- [megablocks/layers/activation_fn.py](megablocks/layers/activation_fn.py)
- [megablocks/layers/memory_test.py](megablocks/layers/memory_test.py)
- [megablocks/layers/memory_test.sh](megablocks/layers/memory_test.sh)
- [megablocks/ops/matmul_benchmark.py](megablocks/ops/matmul_benchmark.py)
- [yamls/matmul_benchmark.yaml](yamls/matmul_benchmark.yaml)
- [yamls/triton_benchmark.yaml](yamls/triton_benchmark.yaml)

</details>



## Purpose and Scope

This document describes the Grouped GEMM (General Matrix Multiplication) operations in MegaBlocks, a specialized backend system used for efficient Mixture of Experts (MoE) computation. Grouped GEMM operations are critical for performance optimization when processing multiple independent matrix multiplications, such as those occurring when tokens are routed to different experts in MoE models.

For information about other backend operations like gather/scatter, see [Gather and Scatter Operations](#5.1), and for sparse matrix operations, see [Sparse Matrix Operations](#5.2).

Sources: [megablocks/grouped_gemm_util.py:1-27](), [yamls/matmul_benchmark.yaml:1-22]()

## Integration with External Library

MegaBlocks integrates with an external Grouped GEMM implementation that is imported conditionally:

```mermaid
flowchart TD
    subgraph "MegaBlocks Library"
        GGUtil["grouped_gemm_util.py"]
        MLPImpl["MLP Implementations"]
        GLUImpl["GLU Implementations"]
    end

    subgraph "External Library"
        GGRepo["grouped_gemm Repository"]
        GGBackend["grouped_gemm.backend"]
        GGOps["grouped_gemm.ops"]
    end

    GGRepo -->|"pip install"| GGUtil
    GGUtil -->|"imports"| GGBackend
    GGUtil -->|"imports"| GGOps
    GGUtil -->|"provides API"| MLPImpl
    GGUtil -->|"provides API"| GLUImpl
```

The library performs a conditional import and provides utility functions to check for availability and ensure the required dependencies are installed.

Sources: [megablocks/grouped_gemm_util.py:1-27](), [yamls/matmul_benchmark.yaml:10-19]()

## Matrix Multiplication Patterns

MegaBlocks utilizes several matrix multiplication patterns for different parts of the MoE computation:

```mermaid
flowchart LR
    subgraph "Matrix Multiplication Patterns"
        direction TB
        SDD["SDD (Sparse-Dense-Dense)"]
        DSD["DSD (Dense-Sparse-Dense)"]
        DDD["DDD (Dense-Dense-Dense)"]
    end

    subgraph "Operations"
        FWD["Forward Pass"]
        GRADX["Gradient w.r.t. Input"]
        GRADW["Gradient w.r.t. Weight"]
    end

    subgraph "Tensor Layouts"
        NN["Non-transposed, Non-transposed"]
        NT["Non-transposed, Transposed"]
        TN["Transposed, Non-transposed"]
    end

    SDD --> FWD
    SDD --> GRADX
    DSD --> FWD
    DSD --> GRADW
    DDD --> FWD
    DDD --> GRADX
    DDD --> GRADW

    FWD --> NN
    FWD --> NT
    GRADX --> NN
    GRADX --> NT
    GRADW --> TN
```

These patterns are crucial for optimizing both forward and backward passes in MoE layers.

Sources: [megablocks/ops/matmul_benchmark.py:24-399]()

## Benchmarking Framework

MegaBlocks includes a comprehensive benchmarking framework for GEMM operations that allows comparison between different approaches:

### FFN (Feed-Forward Network) Linear Layer Operations

The benchmark tests various operations for MoE feed-forward networks:

1. First linear layer (Linear0):
   - Forward pass (SDD, NT and DDD, NT)
   - Gradient w.r.t. input (DSD, NN and DDD, NN)
   - Gradient w.r.t. weights (DSD, TN and DDD, TN)

2. Second linear layer (Linear1):
   - Forward pass (DSD, NN and DDD, NN)
   - Gradient w.r.t. input (SDD, NT and DDD, NT)
   - Gradient w.r.t. weights (DSD, TN and DDD, TN)

Each benchmark measures execution time and calculates FLOPS (floating-point operations per second) to evaluate performance.

Sources: [megablocks/ops/matmul_benchmark.py:24-399](), [yamls/matmul_benchmark.yaml:1-22]()

## Test Configurations

The benchmark evaluates performance across various model configurations:

| Sequence Length | Hidden Size | FFN Hidden Size | Number of Experts |
|-----------------|-------------|-----------------|-------------------|
| 64 * 1024       | 512         | 2048            | 64                |
| 32 * 1024       | 768         | 3072            | 64                |
| 8 * 1024        | 1024        | 4096            | 64                |
| 4 * 2048        | 4096        | 16384           | 4                 |

These configurations represent realistic MoE model sizes for different applications.

Sources: [megablocks/ops/matmul_benchmark.py:24-29]()

## Implementation Details

### Sparse vs. Dense Operations

The benchmark compares two main approaches for MoE computation:

1. **Sparse Approach**:
   - Tokens are routed to experts based on routing scores
   - Sparse matrices represent the token-to-expert mapping
   - Operations use specialized sparse matrix functions (SDD, DSD)

2. **Dense Batched Approach**:
   - Tokens are grouped by expert and processed in batches
   - Uses standard batched matrix multiplication (torch.bmm)
   - More straightforward but potentially less efficient for very sparse routing

```mermaid
flowchart TD
    subgraph "Sparse Implementation"
        SparseX["Routed Token Input"]
        SparseW["Expert Weights"]
        SparseOp["stk.ops.sdd/dsd"]
        SparseOut["Sparse Output"]
    end

    subgraph "Batched Implementation"
        BatchX["Batched Token Input [ne, tokens_per_expert, hidden_size]"]
        BatchW["Expert Weights [ne, hidden_size, ffn_hidden_size]"]
        BatchOp["torch.bmm"]
        BatchOut["Batched Output"]
    end

    SparseX --> SparseOp
    SparseW --> SparseOp
    SparseOp --> SparseOut

    BatchX --> BatchOp
    BatchW --> BatchOp
    BatchOp --> BatchOut
```

Sources: [megablocks/ops/matmul_benchmark.py:41-78](), [megablocks/ops/matmul_benchmark.py:246-323]()

## Memory Optimization

Grouped GEMM operations are particularly important for memory optimization in MoE models. By efficiently processing batched matrix multiplications, they help reduce the memory footprint during training.

The memory-optimized implementations in MegaBlocks use custom autograd functions to minimize activation memory during backpropagation, which is particularly important for training large MoE models.

Sources: [megablocks/layers/memory_test.py:1-103](), [megablocks/layers/activation_fn.py:1-34]()

## Benchmarking Infrastructure

MegaBlocks provides infrastructure for benchmarking these operations in realistic environments:

```mermaid
flowchart LR
    subgraph "Benchmark Infrastructure"
        YAML["matmul_benchmark.yaml"]
        PY["matmul_benchmark.py"]
        ENV["Environment Setup"]
        STK["STK Library Integration"]
    end

    subgraph "Hardware"
        GPU["GPU (H100)"]
    end

    subgraph "Results"
        TIME["Execution Time"]
        FLOPS["Throughput (TFLOPS)"]
    end

    YAML -->|"configures"| ENV
    ENV -->|"installs dependencies"| STK
    ENV -->|"runs"| PY
    PY -->|"executes on"| GPU
    GPU -->|"measures"| TIME
    GPU -->|"calculates"| FLOPS
```

The benchmarking framework uses specialized hardware (H100 GPUs) and includes all necessary dependencies for reproducible performance testing.

Sources: [yamls/matmul_benchmark.yaml:1-22](), [megablocks/ops/matmul_benchmark.py:32-37]()

## Usage in MoE Architecture

In the context of MoE models, Grouped GEMM operations are used in:

1. **Forward Pass**: When tokens are routed to experts, each expert performs matrix multiplications with its own weights
2. **Backward Pass**: During backpropagation, gradients flow through the experts back to the inputs
3. **Weight Updates**: Gradients with respect to expert weights are computed

These operations must be efficient because they represent the bulk of computation in MoE models.

### Integration with MLP and GLU Variants

Grouped GEMM operations are used by multiple layer types:

| Layer Type | Use of Grouped GEMM |
|------------|---------------------|
| GroupedMLP | Forward and backward passes for token batches allocated to experts |
| MemoryOptimizedGroupedMLP | Memory-efficient implementation using custom autograd functions |
| GroupedGLU | Similar to GroupedMLP but with Gated Linear Unit activation |

Sources: [megablocks/ops/matmul_benchmark.py:98-244]()

## Conclusion

Grouped GEMM operations are a fundamental building block for efficient MoE implementations in MegaBlocks. By optimizing these operations, MegaBlocks achieves high performance when training large MoE models. The benchmarking infrastructure allows continuous performance monitoring and optimization.

For integration with the broader MegaBlocks architecture, see [Core Architecture](#2) and [Layer Implementations](#3).

---

# Page: Training and Integration

# Training and Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exp/dmoe/dmoe_125m_8gpu.sh](exp/dmoe/dmoe_125m_8gpu.sh)
- [exp/moe/moe_125m_8gpu.sh](exp/moe/moe_125m_8gpu.sh)
- [exp/moe/moe_356m_8gpu.sh](exp/moe/moe_356m_8gpu.sh)
- [exp/moe/moe_46m_8gpu.sh](exp/moe/moe_46m_8gpu.sh)

</details>



This section provides a comprehensive overview of how to train models with MegaBlocks and how it integrates with existing frameworks. For detailed information on specific MoE layer implementations, refer to [Mixture of Experts (MoE)](#2.1) and [Dropless Mixture of Experts (dMoE)](#2.2).

## Megatron-LM Integration

MegaBlocks integrates with Megatron-LM for training large language models with Mixture of Experts architectures. This integration enables leveraging Megatron-LM's distributed training capabilities while utilizing MegaBlocks' efficient MoE and dMoE implementations.

### Integration Architecture

MegaBlocks Integration with Megatron-LM
```mermaid
flowchart TD
    subgraph "MegaBlocks Components"
        MoE["MoE Layers"]
        dMoE["dMoE Layers"]
        ExpertParallelism["Expert Parallelism"]
        LoadBalancing["Load Balancing Loss"]
    end
    
    subgraph "Megatron-LM Components"
        PretrainGPT["pretrain_gpt.py"]
        Parallelism["Distributed Training"]
        ModelArchitecture["Model Architecture"]
    end
    
    subgraph "Training Process"
        TrainingScripts["Training Scripts<br>(e.g., moe_125m_8gpu.sh)"]
        ConfigParams["Configuration Parameters"]
        Checkpointing["Model Checkpointing"]
        Evaluation["Model Evaluation"]
    end
    
    TrainingScripts -- "Invokes" --> PretrainGPT
    ConfigParams -- "Configures" --> PretrainGPT
    
    PretrainGPT -- "Initializes" --> ModelArchitecture
    ModelArchitecture -- "Includes" --> MoE
    ModelArchitecture -- "Includes" --> dMoE
    
    Parallelism -- "Utilizes" --> ExpertParallelism
    
    MoE -- "Applies" --> LoadBalancing
    dMoE -- "Applies" --> LoadBalancing
    
    PretrainGPT -- "Manages" --> Checkpointing
    PretrainGPT -- "Manages" --> Evaluation
```

Sources: [exp/dmoe/dmoe_125m_8gpu.sh:159-167](), [exp/moe/moe_125m_8gpu.sh:163-171]()

The integration works by calling Megatron-LM's `pretrain_gpt.py` script with specific configuration arguments that enable and configure MoE functionality. The training scripts provided in MegaBlocks pass the appropriate arguments to set up MoE layers, expert parallelism, and other MegaBlocks-specific features.

## Training Scripts

MegaBlocks provides training scripts for various model sizes and configurations. These scripts are located in the `exp/` directory, with separate subdirectories for standard MoE (`moe/`) and dropless MoE (`dmoe/`) models.

### Training Script Structure

Training Script Components and Flow
```mermaid
flowchart TD
    subgraph "Script Parameters"
        ExpDir["Experiment Directory"]
        TrainingSteps["Training Steps"]
        NumExperts["Number of Experts"]
        CapacityFactor["Capacity Factor (MoE only)"]
        TopK["Top-K Experts"]
        LossWeight["Load Balancing Loss Weight"]
        BatchSize["Micro Batch Size"]
    end
    
    subgraph "Configuration Categories"
        MoeArgs["MOE_ARGUMENTS"]
        DistributedArgs["DISTRIBUTED_ARGUMENTS"]
        ModelArgs["MODEL_ARGUMENTS"]
        TrainingArgs["TRAINING_ARGUMENTS"]
        DataArgs["DATA_ARGUMENTS"]
        ComputeArgs["COMPUTE_ARGUMENTS"]
        CheckpointArgs["CHECKPOINT_ARGUMENTS"]
        EvalArgs["EVALUATION_ARGUMENTS"]
    end
    
    subgraph "Execution"
        Torchrun["torchrun"]
        PretrainGPT["third_party/Megatron-LM/pretrain_gpt.py"]
        TrainingLog["train.log"]
    end
    
    ExpDir -- "Sets" --> CheckpointArgs
    TrainingSteps -- "Sets" --> TrainingArgs
    NumExperts -- "Sets" --> MoeArgs
    CapacityFactor -- "Sets" --> MoeArgs
    TopK -- "Sets" --> MoeArgs
    LossWeight -- "Sets" --> MoeArgs
    BatchSize -- "Sets" --> TrainingArgs
    
    MoeArgs -- "Passed to" --> Torchrun
    DistributedArgs -- "Passed to" --> Torchrun
    ModelArgs -- "Passed to" --> PretrainGPT
    TrainingArgs -- "Passed to" --> PretrainGPT
    DataArgs -- "Passed to" --> PretrainGPT
    ComputeArgs -- "Passed to" --> PretrainGPT
    CheckpointArgs -- "Passed to" --> PretrainGPT
    EvalArgs -- "Passed to" --> PretrainGPT
    
    Torchrun -- "Executes" --> PretrainGPT
    PretrainGPT -- "Outputs to" --> TrainingLog
```

Sources: [exp/dmoe/dmoe_125m_8gpu.sh:1-167](), [exp/moe/moe_125m_8gpu.sh:1-171]()

### Available Training Scripts

MegaBlocks provides scripts for training models of different sizes:

| Script | Model Type | Parameter Count | Description |
|--------|------------|-----------------|-------------|
| `exp/moe/moe_46m_8gpu.sh` | MoE | 46M | Small model (6 layers, hidden size 512) |
| `exp/moe/moe_125m_8gpu.sh` | MoE | 125M | Medium model (12 layers, hidden size 768) |
| `exp/moe/moe_356m_8gpu.sh` | MoE | 356M | Large model (24 layers, hidden size 1024) |
| `exp/dmoe/dmoe_125m_8gpu.sh` | dMoE | 125M | Medium model (12 layers, hidden size 768) |

Sources: [exp/moe/moe_46m_8gpu.sh:40-41](), [exp/moe/moe_125m_8gpu.sh:40-41](), [exp/moe/moe_356m_8gpu.sh:40-41](), [exp/dmoe/dmoe_125m_8gpu.sh:35-36]()

## Configuration Parameters

The training scripts configure multiple aspects of the training process through different parameter groups:

### MoE Configuration

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `--moe-num-experts` | Number of experts in the MoE layer | 64 |
| `--moe-capacity-factor` | Capacity factor for token routing (MoE only) | 1 or 16384 |
| `--moe-loss-weight` | Weight for the load balancing loss | 0.1 |
| `--moe-top-k` | Number of experts to route each token to | 1 |

Sources: [exp/moe/moe_125m_8gpu.sh:44-48](), [exp/dmoe/dmoe_125m_8gpu.sh:39-42]()

### Distributed Training Configuration

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `--nproc_per_node` | Number of processes per node | 8 |
| `--nnodes` | Number of nodes | 1 |
| `--node_rank` | Rank of this node | 0 |
| `--master_addr` | Address of the master node | localhost |
| `--master_port` | Port of the master node | 6000 |

Sources: [exp/moe/moe_125m_8gpu.sh:51-56](), [exp/dmoe/dmoe_125m_8gpu.sh:45-50]()

### Model Architecture Configuration

| Parameter | Description | Example Value (125M) |
|-----------|-------------|----------------------|
| `--num-layers` | Number of transformer layers | 12 |
| `--hidden-size` | Hidden size of the transformer | 768 |
| `--num-attention-heads` | Number of attention heads | 12 |
| `--seq-length` | Maximum sequence length | 1024 |
| `--max-position-embeddings` | Maximum position embeddings | 1024 |

Sources: [exp/moe/moe_125m_8gpu.sh:59-64](), [exp/dmoe/dmoe_125m_8gpu.sh:53-58]()

### Training Hyperparameters

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `--micro-batch-size` | Batch size per GPU | 8-64 (model dependent) |
| `--global-batch-size` | Global batch size across all GPUs | 512 |
| `--train-iters` | Number of training iterations | 20000 |
| `--lr-decay-iters` | Iterations for learning rate decay | 20000 |
| `--lr` | Initial learning rate | 0.00015-0.0006 |
| `--min-lr` | Minimum learning rate | 0.00001-0.00006 |
| `--lr-decay-style` | Learning rate decay style | cosine |
| `--lr-warmup-fraction` | Fraction of training for LR warmup | 0.01 |
| `--clip-grad` | Gradient clipping threshold | 1.0 |
| `--init-method-std` | Standard deviation for weight initialization | 0.01 |

Sources: [exp/moe/moe_125m_8gpu.sh:67-77](), [exp/dmoe/dmoe_125m_8gpu.sh:61-72]()

### Compute Configuration

| Parameter | Description | Purpose |
|-----------|-------------|---------|
| `--fp16` or `--bf16` | Use 16-bit precision | Reduces memory usage and increases speed |
| `--DDP-impl local` | Distributed data parallel implementation | Optimizes multi-GPU training |
| `--moe-expert-model-parallelism` | Enable expert model parallelism | Distributes experts across devices |
| `--no-async-tensor-model-parallel-allreduce` | Disable async tensor model parallel allreduce | Affects communication pattern |
| `--use-flash-attn` | Use flash attention implementation | Speeds up attention computation |

Sources: [exp/moe/moe_125m_8gpu.sh:148-152](), [exp/dmoe/dmoe_125m_8gpu.sh:143-148]()

### Data, Checkpoint, and Evaluation Configuration

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `--data-path` | Path to training data | List of dataset paths |
| `--vocab-file` | Path to vocabulary file | gpt2-vocab.json |
| `--merge-file` | Path to BPE merge file | gpt2-merges.txt |
| `--save-interval` | Iterations between checkpoints | 2000 |
| `--save` | Directory to save checkpoints | ./experiment_dir |
| `--eval-iters` | Iterations for evaluation | 100 |
| `--log-interval` | Iterations between logging | 100 |
| `--eval-interval` | Iterations between evaluations | 1000 |

Sources: [exp/moe/moe_125m_8gpu.sh:141-161](), [exp/dmoe/dmoe_125m_8gpu.sh:136-157]()

## Training Workflow

The training workflow in MegaBlocks follows this sequence:

Training Process Sequence
```mermaid
sequenceDiagram
    participant User
    participant TrainScript as "Training Script"
    participant Torchrun as "torchrun"
    participant MegatronLM as "Megatron-LM"
    participant MegaBlocksLayers as "MegaBlocks Layers"
    participant DataPipeline as "Data Pipeline"
    
    User->>TrainScript: Execute with parameters
    TrainScript->>TrainScript: Configure arguments
    TrainScript->>Torchrun: Launch distributed training
    Torchrun->>MegatronLM: Initialize pretrain_gpt.py
    MegatronLM->>MegatronLM: Set up distributed environment
    MegatronLM->>MegaBlocksLayers: Initialize MoE/dMoE layers
    MegatronLM->>DataPipeline: Set up data loader
    
    loop Training Loop
        MegatronLM->>DataPipeline: Get batch
        DataPipeline->>MegatronLM: Return batch
        MegatronLM->>MegaBlocksLayers: Forward pass
        MegaBlocksLayers->>MegatronLM: Return outputs
        MegatronLM->>MegatronLM: Compute loss
        MegatronLM->>MegaBlocksLayers: Backward pass
        MegatronLM->>MegatronLM: Update parameters
        
        alt Checkpoint Interval
            MegatronLM->>MegatronLM: Save checkpoint
        end
        
        alt Evaluation Interval
            MegatronLM->>MegatronLM: Evaluate model
            MegatronLM->>MegatronLM: Log metrics
        end
    end
    
    MegatronLM->>User: Complete training
```

Sources: [exp/dmoe/dmoe_125m_8gpu.sh:159-167](), [exp/moe/moe_125m_8gpu.sh:163-171]()

## Training Efficiency Considerations

When training MoE models with MegaBlocks, several factors significantly impact efficiency:

1. **Expert Parallelism**: Enabling `--moe-expert-model-parallelism` distributes experts across GPUs, critical for large-scale MoE models.

2. **Precision Options**: 
   - MoE scripts use `--fp16` (float16)
   - dMoE scripts use `--bf16` (bfloat16), which offers better numerical stability

3. **Batch Size Tuning**: Different model sizes require different micro-batch sizes:
   - 46M model: 64 tokens per GPU
   - 125M model: 32 tokens per GPU
   - 356M model: 8 tokens per GPU

4. **MoE vs. dMoE Tradeoffs**:
   - Standard MoE uses capacity factors to limit tokens per expert
   - dMoE processes all tokens without dropping, potentially improving quality

5. **Flash Attention**: The dMoE scripts use `--use-flash-attn` to accelerate attention computation, which is not used in the standard MoE scripts.

Sources: [exp/dmoe/dmoe_125m_8gpu.sh:143-148](), [exp/moe/moe_125m_8gpu.sh:148-152](), [exp/moe/moe_356m_8gpu.sh:34-37](), [exp/moe/moe_46m_8gpu.sh:34-37]()

## Benchmarking and Evaluation

During training, the scripts log evaluation metrics at regular intervals specified by `--log-interval` and `--eval-interval`. Key metrics include:

- Training and validation loss
- Learning rate progression
- Throughput (samples per second)
- Expert load balance statistics

For more detailed information on evaluation methodology and performance analysis, see [Benchmarking](#6.3).

Sources: [exp/dmoe/dmoe_125m_8gpu.sh:154-157](), [exp/moe/moe_125m_8gpu.sh:158-161]()

## Summary

MegaBlocks provides a comprehensive framework for training MoE and dMoE models by integrating with Megatron-LM. The training scripts offer flexible configuration options for model architecture, distributed training, and compute resources. By understanding the different parameters and their impact, users can effectively train and evaluate MoE models of various sizes.

For more information on specific implementation details, refer to:
- [Expert Model Parallelism](#4.1) for details on parallelism strategies
- [Memory Optimization](#4.2) for memory efficiency techniques
- [Megatron-LM Integration](#6.1) for deeper integration details

---

# Page: Megatron-LM Integration

# Megatron-LM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exp/moe/moe_125m_8gpu.sh](exp/moe/moe_125m_8gpu.sh)
- [exp/moe/moe_356m_8gpu.sh](exp/moe/moe_356m_8gpu.sh)
- [exp/moe/moe_46m_8gpu.sh](exp/moe/moe_46m_8gpu.sh)

</details>



## Purpose and Scope

This document details how MegaBlocks integrates with Megatron-LM to enable efficient training of Mixture of Experts (MoE) models. The integration allows users to leverage Megatron-LM's distributed training capabilities while benefiting from MegaBlocks' efficient MoE implementations. This page focuses on the configuration options, launch process, and practical usage of this integration.

## Integration Architecture

MegaBlocks extends Megatron-LM's architecture by adding support for efficient MoE and dMoE (dropless MoE) layers. The integration is primarily achieved by extending Megatron-LM's `pretrain_gpt.py` script to accept MoE-specific arguments and configure the appropriate MoE components during model initialization.

```mermaid
flowchart TD
    subgraph "MegaBlocks Components"
        MoE["MoE Layers"]
        dMoE["dMoE Layers"]
        Router["Router System"]
        EPM["Expert Parallelism Manager"]
    end

    subgraph "Megatron-LM Components"
        M_PTG["pretrain_gpt.py"]
        M_DDP["DistributedDataParallel"]
        M_TP["Tensor Parallelism"]
        M_PP["Pipeline Parallelism"]
        M_DP["Data Parallelism"]
    end

    Script["Training Scripts\n(moe_125m_8gpu.sh, etc.)"]
    
    Script -->|"Passes MOE_ARGUMENTS"| M_PTG
    M_PTG -->|"Initializes"| MoE
    M_PTG -->|"Initializes"| dMoE
    M_PTG -->|"Configures"| EPM
    
    MoE --> Router
    dMoE --> Router
    
    EPM -->|"Works with"| M_DDP
    EPM -->|"Works with"| M_TP
    
    M_PTG -->|"Uses"| M_DDP
    M_PTG -->|"Uses"| M_TP
    M_PTG -->|"Uses"| M_PP
    M_PTG -->|"Uses"| M_DP
```

Sources: [exp/moe/moe_125m_8gpu.sh:43-48](), [exp/moe/moe_125m_8gpu.sh:150-152]()

## Configuration System

The Megatron-LM integration uses a comprehensive configuration system divided into several argument groups. Each group configures a specific aspect of the training process.

### MoE-specific Configuration

```mermaid
classDiagram
    class "MOE_ARGUMENTS" {
        moe-num-experts: Number of experts in MoE layers
        moe-capacity-factor: Token capacity multiplier per expert
        moe-loss-weight: Weight for load balancing loss
        moe-top-k: Number of experts each token is routed to
    }
```

Sources: [exp/moe/moe_125m_8gpu.sh:43-48]()

### Configuration Groups

The training scripts organize configuration into logical groups:

| Argument Group | Description | Key Parameters |
|----------------|-------------|----------------|
| MOE_ARGUMENTS | MoE-specific settings | num-experts, capacity-factor, loss-weight, top-k |
| DISTRIBUTED_ARGUMENTS | Distributed training setup | nproc_per_node, nnodes, node_rank, master_addr, master_port |
| MODEL_ARGUMENTS | Model architecture | num-layers, hidden-size, num-attention-heads, seq-length |
| TRAINING_ARGUMENTS | Training hyperparameters | micro-batch-size, global-batch-size, lr, train-iters |
| DATA_ARGUMENTS | Dataset configuration | data-path, vocab-file, merge-file, split |
| COMPUTE_ARGUMENTS | Computation settings | fp16, DDP-impl, moe-expert-model-parallelism |
| CHECKPOINT_ARGUMENTS | Model saving | save-interval, save (directory) |
| EVALUATION_ARGUMENTS | Evaluation settings | eval-iters, log-interval, eval-interval |

Sources: [exp/moe/moe_125m_8gpu.sh:44-161]()

## Training Workflow

The training workflow involves configuring the various argument groups and launching the training using `torchrun` with Megatron-LM's `pretrain_gpt.py` script.

```mermaid
flowchart TD
    Config["Configuration"]
    Launch["Launch Training"]
    Dist["Distributed Setup"]
    Train["Training Loop"]
    Eval["Evaluation"]
    Ckpt["Checkpointing"]
    
    Config -->|"Set argument groups"| Launch
    Launch -->|"torchrun with\nDISTRIBUTED_ARGUMENTS"| Dist
    Dist -->|"Initialize process group"| Train
    Train -->|"Every eval-interval"| Eval
    Train -->|"Every save-interval"| Ckpt
    
    subgraph "Configuration Components"
        MoE_Args["MOE_ARGUMENTS"]
        Model_Args["MODEL_ARGUMENTS"]
        Train_Args["TRAINING_ARGUMENTS"]
        Data_Args["DATA_ARGUMENTS"]
        Compute_Args["COMPUTE_ARGUMENTS"]
    end
    
    Config --- MoE_Args
    Config --- Model_Args
    Config --- Train_Args
    Config --- Data_Args
    Config --- Compute_Args
    
    Dist -.-|"Configures"| MPU["Expert Model Parallelism\n(--moe-expert-model-parallelism)"]
```

Sources: [exp/moe/moe_125m_8gpu.sh:163-171]()

## Model Size Configurations

MegaBlocks provides example training scripts for different model sizes, each with appropriate configurations:

### Small Model (46M parameters)

```
--num-layers 6
--hidden-size 512
--num-attention-heads 8
--micro-batch-size 64
```

Sources: [exp/moe/moe_46m_8gpu.sh:58-64](), [exp/moe/moe_46m_8gpu.sh:34-37]()

### Medium Model (125M parameters)

```
--num-layers 12
--hidden-size 768
--num-attention-heads 12
--micro-batch-size 32
```

Sources: [exp/moe/moe_125m_8gpu.sh:58-64](), [exp/moe/moe_125m_8gpu.sh:34-37]()

### Large Model (356M parameters)

```
--num-layers 24
--hidden-size 1024
--num-attention-heads 16
--micro-batch-size 8
```

Sources: [exp/moe/moe_356m_8gpu.sh:58-64](), [exp/moe/moe_356m_8gpu.sh:34-37]()

## Launch Process

The training is launched using `torchrun` to enable distributed training across multiple GPUs:

```mermaid
flowchart LR
    torchrun["torchrun"]
    pretrain["third_party/Megatron-LM/pretrain_gpt.py"]
    args["Configuration Arguments"]
    output["Training Output + Logs"]
    
    torchrun -->|"Launches with\nDISTRIBUTED_ARGUMENTS"| pretrain
    args -->|"Configures"| pretrain
    pretrain -->|"Writes to"| output
    
    subgraph "Arguments Passed to pretrain_gpt.py"
        MOE_ARGS["MOE_ARGUMENTS"]
        MODEL_ARGS["MODEL_ARGUMENTS"]
        TRAINING_ARGS["TRAINING_ARGUMENTS"]
        DATA_ARGS["DATA_ARGUMENTS"]
        COMPUTE_ARGS["COMPUTE_ARGUMENTS"]
        CHECKPOINT_ARGS["CHECKPOINT_ARGUMENTS"]
        EVAL_ARGS["EVALUATION_ARGUMENTS"]
    end
    
    args --- MOE_ARGS
    args --- MODEL_ARGS
    args --- TRAINING_ARGS
    args --- DATA_ARGS
    args --- COMPUTE_ARGS
    args --- CHECKPOINT_ARGS
    args --- EVAL_ARGS
```

Sources: [exp/moe/moe_125m_8gpu.sh:163-171]()

## Expert Model Parallelism

One of the key features of the MegaBlocks-Megatron-LM integration is expert model parallelism, enabled with the `--moe-expert-model-parallelism` flag. This allows experts to be distributed across different GPUs, which is critical for scaling MoE models efficiently.

When expert model parallelism is enabled:

1. Experts are distributed across available devices
2. The router handles token routing across the distributed experts
3. All-to-all communication is used to move tokens between devices

Sources: [exp/moe/moe_125m_8gpu.sh:150-152]()

## Common Training Configuration

Across all model sizes, several configuration options remain consistent:

| Parameter | Value | Description |
|-----------|-------|-------------|
| global-batch-size | 512 | Total batch size across all GPUs |
| lr | 0.00015 | Initial learning rate |
| min-lr | 0.00001 | Minimum learning rate after decay |
| lr-decay-style | cosine | Learning rate schedule |
| lr-warmup-fraction | 0.01 | Portion of training used for warmup |
| fp16 | (enabled) | Use mixed precision training |
| DDP-impl | local | DistributedDataParallel implementation |
| moe-expert-model-parallelism | (enabled) | Distribute experts across GPUs |

Sources: [exp/moe/moe_125m_8gpu.sh:67-77](), [exp/moe/moe_125m_8gpu.sh:148-152]()

## Training Script Usage

The training scripts can be invoked with various parameters:

```
./exp/moe/moe_125m_8gpu.sh <output_dir> [training_steps] [num_experts] [capacity_factor] [top_k] [loss_weight] [batch_size]
```

For example, to train a 125M parameter model with 32 experts for 50,000 steps:

```
./exp/moe/moe_125m_8gpu.sh output_125m_32exp 50000 32
```

Sources: [exp/moe/moe_125m_8gpu.sh:3-37]()

## Conclusion

The Megatron-LM integration in MegaBlocks enables efficient training of MoE models at various scales. By extending Megatron-LM's `pretrain_gpt.py` script with MoE-specific arguments and components, MegaBlocks leverages Megatron's distributed training capabilities while adding specialized MoE functionality. This integration provides a flexible and scalable framework for training MoE models with different configurations and sizes.

---

# Page: Training Scripts

# Training Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exp/dmoe/dmoe_125m_8gpu.sh](exp/dmoe/dmoe_125m_8gpu.sh)
- [exp/dmoe/dmoe_356m_8gpu.sh](exp/dmoe/dmoe_356m_8gpu.sh)
- [exp/dmoe/dmoe_46m_8gpu.sh](exp/dmoe/dmoe_46m_8gpu.sh)

</details>



## Purpose and Scope

This page documents the training scripts provided in the MegaBlocks repository for training Mixture of Experts (MoE) and Dropless Mixture of Experts (dMoE) models. These scripts serve as templates and entry points for training different sizes of MoE language models using the MegaBlocks library in conjunction with Megatron-LM. For information about how MegaBlocks integrates with Megatron-LM, see [Megatron-LM Integration](#6.1).

## Overview of Training Scripts

MegaBlocks provides several bash scripts for training dMoE models of different sizes. Each script is configured with appropriate default hyperparameters for the specific model size but allows for customization via command-line arguments.

```mermaid
graph TD
    subgraph "Training Scripts"
        dmoe46m["dmoe_46m_8gpu.sh"]
        dmoe125m["dmoe_125m_8gpu.sh"]
        dmoe356m["dmoe_356m_8gpu.sh"]
    end
    
    subgraph "Model Sizes"
        small["Small (46M parameters)"]
        medium["Medium (125M parameters)"]
        large["Large (356M parameters)"]
    end
    
    dmoe46m --> small
    dmoe125m --> medium
    dmoe356m --> large
    
    subgraph "Megatron-LM"
        pretrain["pretrain_gpt.py"]
    end
    
    small --> pretrain
    medium --> pretrain
    large --> pretrain
    
    pretrain --> mb["MegaBlocks MoE Layer"]
```

**Available Scripts:**

- **Small Model (46M parameters)**: `dmoe_46m_8gpu.sh`
- **Medium Model (125M parameters)**: `dmoe_125m_8gpu.sh` 
- **Large Model (356M parameters)**: `dmoe_356m_8gpu.sh`

Sources: [exp/dmoe/dmoe_46m_8gpu.sh](), [exp/dmoe/dmoe_125m_8gpu.sh](), [exp/dmoe/dmoe_356m_8gpu.sh]()

## Script Structure and Parameters

All training scripts follow a consistent structure that organizes parameters into logical groups. These parameter groups are then passed to Megatron-LM's `pretrain_gpt.py` script.

```mermaid
flowchart TD
    subgraph "Training Script"
        exp["Experiment Directory"]
        params["Command-line Parameters"]
        args_groups["Parameter Groups"]
    end
    
    subgraph "Parameter Groups"
        MOE_ARGUMENTS["MOE_ARGUMENTS"]
        DISTRIBUTED_ARGUMENTS["DISTRIBUTED_ARGUMENTS"]
        MODEL_ARGUMENTS["MODEL_ARGUMENTS"]
        TRAINING_ARGUMENTS["TRAINING_ARGUMENTS"]
        DATA_ARGUMENTS["DATA_ARGUMENTS"]
        COMPUTE_ARGUMENTS["COMPUTE_ARGUMENTS"]
        CHECKPOINT_ARGUMENTS["CHECKPOINT_ARGUMENTS"]
        EVALUATION_ARGUMENTS["EVALUATION_ARGUMENTS"]
    end
    
    torchrun["torchrun Command"]
    MegatronLM["Megatron-LM pretrain_gpt.py"]
    
    exp --> args_groups
    params --> args_groups
    args_groups --> torchrun
    args_groups --> MegatronLM
    torchrun --> MegatronLM
```

Sources: [exp/dmoe/dmoe_125m_8gpu.sh:37-157]()

### Parameter Groups

Each script organizes parameters into the following groups:

1. **MOE_ARGUMENTS**: MoE-specific configurations
   - Number of experts
   - Load balancing loss weight
   - Top-k experts per token

2. **DISTRIBUTED_ARGUMENTS**: Distributed training settings
   - Number of processes per node
   - Number of nodes
   - Node rank
   - Master address and port

3. **MODEL_ARGUMENTS**: Model architecture specifications
   - Number of layers
   - Hidden size
   - Number of attention heads
   - Sequence length
   - Maximum position embeddings

4. **TRAINING_ARGUMENTS**: Training hyperparameters
   - Micro-batch size
   - Global batch size
   - Number of training iterations
   - Learning rate and schedule
   - Optimizer settings

5. **DATA_ARGUMENTS**: Dataset configuration
   - Data paths
   - Vocabulary files
   - Training/validation/test split

6. **COMPUTE_ARGUMENTS**: Hardware and computation settings
   - Precision (BF16)
   - Distributed data parallel implementation
   - Expert model parallelism
   - Flash attention usage

7. **CHECKPOINT_ARGUMENTS**: Checkpoint settings
   - Save interval
   - Checkpoint directory

8. **EVALUATION_ARGUMENTS**: Evaluation configuration
   - Evaluation iterations
   - Logging interval
   - Evaluation interval

Sources: [exp/dmoe/dmoe_125m_8gpu.sh:39-157]()

## Model-Specific Configurations

The primary differences between the training scripts are in the model architecture parameters and batch sizes, which are adjusted based on the model size.

| Parameter | Small (46M) | Medium (125M) | Large (356M) |
|-----------|------------|--------------|-------------|
| Number of Layers | 6 | 12 | 24 |
| Hidden Size | 512 | 768 | 1024 |
| Attention Heads | 8 | 12 | 16 |
| Default Micro-batch Size | 64 | 32 | 16 |

All models share the same sequence length (1024), global batch size (512), and other hyperparameters such as learning rate (0.0006), number of experts (64, configurable), and top-k experts per token (1, configurable).

Sources: [exp/dmoe/dmoe_46m_8gpu.sh:53-58](), [exp/dmoe/dmoe_125m_8gpu.sh:53-58](), [exp/dmoe/dmoe_356m_8gpu.sh:53-58]()

## Command-Line Usage

The training scripts accept several command-line arguments for customization:

```
./exp/dmoe/dmoe_125m_8gpu.sh <EXP_DIR> [TRAINING_STEPS] [NUM_EXPERTS] [TOP_K] [LOSS_WEIGHT] [BATCH_SIZE]
```

Where:
- `<EXP_DIR>`: Required. Directory for experiment outputs and checkpoints
- `[TRAINING_STEPS]`: Optional. Number of training iterations (default: 20000)
- `[NUM_EXPERTS]`: Optional. Number of experts in the MoE layers (default: 64)
- `[TOP_K]`: Optional. Number of experts to route each token to (default: 1)
- `[LOSS_WEIGHT]`: Optional. Weight for the load balancing loss (default: 0.1)
- `[BATCH_SIZE]`: Optional. Micro-batch size (defaults vary by model size)

For example, to train a 125M parameter model with 32 experts and a top-k of 2:

```bash
./exp/dmoe/dmoe_125m_8gpu.sh my_experiment 20000 32 2
```

Sources: [exp/dmoe/dmoe_125m_8gpu.sh:3-32]()

## Training Configuration Details

### MoE Configuration

The scripts configure MoE-specific parameters:

```bash
MOE_ARGUMENTS="\
--moe-num-experts=${NUM_EXPERTS} \
--moe-loss-weight=${LOSS_WEIGHT} \
--moe-top-k=${TOP_K}"
```

This controls the number of experts in each MoE layer, the weight of the load balancing loss, and how many experts each token is routed to.

Sources: [exp/dmoe/dmoe_125m_8gpu.sh:39-42]()

### Distributed Training

The scripts are configured for multi-GPU training on a single node with 8 GPUs:

```bash
DISTRIBUTED_ARGUMENTS="\
--nproc_per_node 8 \
--nnodes 1 \
--node_rank 0 \
--master_addr localhost \
--master_port 6000"
```

These parameters are passed to PyTorch's `torchrun` command.

Sources: [exp/dmoe/dmoe_125m_8gpu.sh:45-50]()

### Training Hyperparameters

The scripts use a cosine learning rate schedule with warmup:

```bash
TRAINING_ARGUMENTS="\
--micro-batch-size ${BATCH_SIZE} \
--global-batch-size 512 \
--train-iters ${TRAINING_STEPS} \
--lr-decay-iters ${TRAINING_STEPS} \
--lr 0.0006 \
--min-lr 0.00006 \
--lr-decay-style cosine \
--lr-warmup-fraction 0.01 \
--clip-grad 1.0 \
--init-method-std 0.01 \
--optimizer adam"
```

The learning rate starts at 0.0006, warms up for 1% of training steps, and then decays with a cosine schedule to 0.00006.

Sources: [exp/dmoe/dmoe_125m_8gpu.sh:61-72]()

### Compute Configuration

The scripts enable expert model parallelism and use mixed precision (BF16) training:

```bash
COMPUTE_ARGUMENTS="\
--bf16 \
--DDP-impl local \
--moe-expert-model-parallelism \
--no-async-tensor-model-parallel-allreduce \
--use-flash-attn"
```

The `--moe-expert-model-parallelism` flag enables MegaBlocks' expert model parallelism feature, which distributes experts across GPUs.

Sources: [exp/dmoe/dmoe_125m_8gpu.sh:143-148]()

## Integration with Megatron-LM

The training scripts use Megatron-LM's `pretrain_gpt.py` script as the main training entry point, passing all the configured parameter groups:

```bash
torchrun ${DISTRIBUTED_ARGUMENTS} \
       third_party/Megatron-LM/pretrain_gpt.py \
       ${MOE_ARGUMENTS} \
       ${MODEL_ARGUMENTS} \
       ${TRAINING_ARGUMENTS} \
       ${DATA_ARGUMENTS} \
       ${COMPUTE_ARGUMENTS} \
       ${CHECKPOINT_ARGUMENTS} \
       ${EVALUATION_ARGUMENTS} |& tee ./${EXP_DIR}/train.log
```

This command launches distributed training and pipes the output to a log file in the experiment directory.

Sources: [exp/dmoe/dmoe_125m_8gpu.sh:159-167]()

## Parameter Flow Diagram

The following diagram illustrates how parameters flow from the training script to Megatron-LM and then to MegaBlocks components:

```mermaid
flowchart TD
    Script["Training Script\n(e.g., dmoe_125m_8gpu.sh)"]
    TorchRun["torchrun"]
    MegatronLM["Megatron-LM\npretrain_gpt.py"]
    MegaBlocks["MegaBlocks Library"]
    
    subgraph "Script Parameters"
        MOE_ARGS["MOE_ARGUMENTS\n--moe-num-experts\n--moe-loss-weight\n--moe-top-k"]
        MODEL_ARGS["MODEL_ARGUMENTS\n--num-layers\n--hidden-size\n--num-attention-heads"]
        TRAIN_ARGS["TRAINING_ARGUMENTS\n--micro-batch-size\n--global-batch-size\n--lr"]
        COMPUTE_ARGS["COMPUTE_ARGUMENTS\n--moe-expert-model-parallelism\n--bf16"]
    end
    
    subgraph "MegaBlocks Components"
        MoELayer["MoE/dMoE Layer"]
        Router["Router"]
        Experts["Expert MLPs"]
        MPU["Model Parallel Utils"]
    end
    
    Script --> |"Argument Groups"| TorchRun
    Script --> |"Parameter Groups"| MegatronLM
    TorchRun --> MegatronLM
    MegatronLM --> MegaBlocks
    
    MOE_ARGS --> MoELayer
    MOE_ARGS --> Router
    MODEL_ARGS --> MoELayer
    COMPUTE_ARGS --> MPU
    
    MoELayer --> Router
    MoELayer --> Experts
    MPU --> MoELayer
```

Sources: [exp/dmoe/dmoe_125m_8gpu.sh:159-167]()

---

# Page: Benchmarking

# Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [megablocks/ops/matmul_benchmark.py](megablocks/ops/matmul_benchmark.py)
- [yamls/matmul_benchmark.yaml](yamls/matmul_benchmark.yaml)
- [yamls/triton_benchmark.yaml](yamls/triton_benchmark.yaml)

</details>



## Purpose and Scope

This document provides a comprehensive guide to the benchmarking utilities available in MegaBlocks for evaluating the performance of Mixture of Experts (MoE) models. The benchmarking system focuses primarily on measuring the efficiency of matrix multiplication operations that form the computational core of MoE models. These benchmarks are essential for understanding performance characteristics, identifying bottlenecks, and evaluating optimization strategies for MoE training.

For information about training MoE models with MegaBlocks, see [Training Scripts](#6.2).

## Benchmarking Architecture

The MegaBlocks benchmarking system is designed to measure performance of key operations used in MoE models, particularly focusing on the sparse matrix operations that enable the efficient implementation of expert routing and computation.

```mermaid
flowchart TD
    subgraph "Benchmarking System"
        BenchmarkUtil["benchmark_util"] --> LogBenchmark["log_benchmark"]
        BenchmarkUtil --> BenchmarkFunction["benchmark_function"]
        MatmulBenchmark["MatmulBenchmark"] --> TestCases["Parameterized Test Cases"]
        TestCases --> FFNLinear0["FFN Linear0 Tests"]
        TestCases --> FFNLinear1["FFN Linear1 Tests"]
        FFNLinear0 --> Forward0["Forward Pass"]
        FFNLinear0 --> GradX0["Gradient w.r.t. Input"]
        FFNLinear0 --> GradW0["Gradient w.r.t. Weight"]
        FFNLinear1 --> Forward1["Forward Pass"]
        FFNLinear1 --> GradX1["Gradient w.r.t. Input"]
        FFNLinear1 --> GradW1["Gradient w.r.t. Weight"]
    end

    subgraph "Operation Types"
        SDD["SDD (Sparse-Dense-Dense)"]
        DSD["DSD (Dense-Sparse-Dense)"]
        DDD["DDD (Dense-Dense-Dense)"]
    end

    subgraph "Performance Metrics"
        Time["Execution Time"]
        Flops["FLOPS"]
        Throughput["Throughput (TFLOPS)"]
    end

    TestCases --> SDD
    TestCases --> DSD
    TestCases --> DDD
    LogBenchmark --> Time
    LogBenchmark --> Flops
    LogBenchmark --> Throughput
```

Sources: [megablocks/ops/matmul_benchmark.py:1-404]()

## Matrix Multiplication Benchmarks

The core of MegaBlocks benchmarking is focused on matrix multiplication operations, which are critical for both standard and sparse MoE layers. The benchmarks measure performance across different operation patterns and matrix layouts.

```mermaid
flowchart LR
    subgraph "Matrix Operation Patterns"
        direction TB
        subgraph "Forward Pass (FFN Layer 0)"
            FwdSDD["SDD (NT): Input × Weight"]
            FwdDDD["DDD (NT): Batched Input × Weight"]
        end
        subgraph "Backward Pass (FFN Layer 0)"
            GradXDSD["DSD (NN): Gradient × Weight"]
            GradWDSD["DSD (TN): Weight^T × Input"]
            GradXDDD["DDD (NN): Batched Gradient × Weight"]
            GradWDDD["DDD (TN): Batched Weight^T × Input"]
        end
        subgraph "Forward Pass (FFN Layer 1)"
            FwdDSD["DSD (NN): Sparse Input × Weight"]
            FwdDDD1["DDD (NN): Batched Input × Weight"]
        end
        subgraph "Backward Pass (FFN Layer 1)"
            GradXSDD["SDD (NT): Gradient × Weight^T"]
            GradWDSD1["DSD (TN): Sparse Input^T × Gradient"]
            GradXDDD1["DDD (NT): Batched Gradient × Weight^T"]
            GradWDDD1["DDD (TN): Batched Input^T × Gradient"]
        end
    end
```

Sources: [megablocks/ops/matmul_benchmark.py:24-29](), [megablocks/ops/matmul_benchmark.py:97-399]()

### Benchmark Test Parameters

The benchmark tests are parameterized with different configurations to simulate realistic workloads encountered in MoE training. The standard test configurations are:

| Sequence Length | Hidden Size | FFN Hidden Size | Number of Experts |
|-----------------|-------------|-----------------|-------------------|
| 65,536          | 512         | 2,048           | 64                |
| 32,768          | 768         | 3,072           | 64                |
| 8,192           | 1,024       | 4,096           | 64                |
| 8,192           | 4,096       | 16,384          | 4                 |

Sources: [megablocks/ops/matmul_benchmark.py:24-29]()

### Operation Types

The benchmarks evaluate three main operation types that are fundamental to MoE implementation:

1. **SDD (Sparse-Dense-Dense)**: Operations where the result is a sparse matrix, involving multiplication of dense matrices.
2. **DSD (Dense-Sparse-Dense)**: Operations where a dense matrix is multiplied by a sparse matrix to produce a dense result.
3. **DDD (Dense-Dense-Dense)**: Standard dense matrix multiplications, often in batched form for comparison.

Sources: [megablocks/ops/matmul_benchmark.py:97-399]()

## Benchmark Implementation

The benchmark implementation uses a TestCase framework with parameterized tests to systematically evaluate different matrix operations under various configurations.

### Key Components

1. **MatmulBenchmark Class**: The main class containing all benchmark tests, inheriting from `parameterized.TestCase`.
2. **benchmark_util**: A utility module providing timing functions and benchmark reporting.
3. **log_benchmark Function**: Reports benchmark results including execution time, FLOPS, and throughput.
4. **STK Operations**: Sparse tensor operations from the STK library, including `sdd` and `dsd`.

Sources: [megablocks/ops/matmul_benchmark.py:32-37](), [megablocks/ops/matmul_benchmark.py:39-401]()

### Benchmark Methodology

Each benchmark test follows a similar pattern:

1. Set up input tensors and weights with the specified dimensions
2. For sparse operations, create appropriate sparse matrix structures
3. Define a benchmark function that executes the operation being measured
4. Run the benchmark function multiple times to get statistically significant results
5. Log the benchmark results, including time, FLOPS, and throughput

Sources: [megablocks/ops/matmul_benchmark.py:98-120]()

## Running Benchmarks

MegaBlocks provides YAML configuration files to simplify running benchmarks in appropriate environments.

### Matrix Multiplication Benchmarks

To run the matrix multiplication benchmarks, use the provided configuration file:

```mermaid
flowchart TD
    StartBenchmark["Start Benchmark"] --> SetupEnvironment["Setup Environment"]
    SetupEnvironment --> InstallDependencies["Install Dependencies:<br>- STK<br>- grouped_gemm<br>- MegaBlocks"]
    InstallDependencies --> EnableOptimizations["Enable Optimizations:<br>- TMA<br>- MMA V3"]
    EnableOptimizations --> RunBenchmark["Run matmul_benchmark.py"]
    RunBenchmark --> AnalyzeResults["Analyze Benchmark Results"]
```

The environment setup includes:

1. Using a GPU cluster with H100 GPUs
2. Installing required dependencies:
   - STK (Sparse Tensor Kernels)
   - grouped_gemm
   - MegaBlocks
3. Enabling hardware-specific optimizations (TMA and MMA V3)
4. Running the benchmark script

Sources: [yamls/matmul_benchmark.yaml:1-22]()

### Triton Integration Benchmarks

MegaBlocks also provides benchmarks for Triton-specific operations, which can be run using a separate configuration:

```mermaid
flowchart TD
    StartTriton["Start Triton Benchmark"] --> SetupTriton["Setup Triton Environment"]
    SetupTriton --> EnableOptimizations["Enable Optimizations:<br>- TMA<br>- MMA V3"]
    EnableOptimizations --> InstallTriton["Install Triton"]
    InstallTriton --> RunBenchmark["Run TMA Matrix Multiplication Tutorial"]
```

This benchmark focuses on Triton's matrix multiplication implementations, particularly those using TMA (Tensor Memory Accelerator) for optimized performance.

Sources: [yamls/triton_benchmark.yaml:1-19]()

## Interpreting Benchmark Results

The benchmark results provide several important performance metrics:

1. **Execution Time**: The mean execution time of the operation in seconds, with standard deviation.
2. **FLOPS**: The number of floating-point operations performed (in billions).
3. **Throughput**: The computational throughput achieved (in TFLOPS).

Example output format:
```
flops = X.XXB
throughput = X.XXT
============================================================
```

These metrics help evaluate the efficiency of different operation patterns and identify potential performance bottlenecks in MoE implementations.

Sources: [megablocks/ops/matmul_benchmark.py:32-37]()

## Relationship to MoE Implementation

The benchmarks specifically target operations that are critical for MoE model performance:

```mermaid
flowchart TB
    subgraph "MoE Forward Pass"
        RouterForward["Router Forward"] --> TokenRouting["Token Routing"]
        TokenRouting --> ExpertComputation["Expert Computation"]
        ExpertComputation --> OutputAggregation["Output Aggregation"]
    end
    
    subgraph "MoE Backward Pass"
        GradOutputRouting["Gradient Output Routing"] --> ExpertGradient["Expert Gradient Computation"]
        ExpertGradient --> InputGradientAggregation["Input Gradient Aggregation"]
        ExpertGradient --> WeightGradientComputation["Weight Gradient Computation"]
    end
    
    subgraph "Benchmark Targets"
        FFN0Fwd["FFN Layer 0<br>Forward (SDD/DDD)"]
        FFN0GradX["FFN Layer 0<br>Gradient to Input (DSD/DDD)"]
        FFN0GradW["FFN Layer 0<br>Gradient to Weight (DSD/DDD)"]
        FFN1Fwd["FFN Layer 1<br>Forward (DSD/DDD)"]
        FFN1GradX["FFN Layer 1<br>Gradient to Input (SDD/DDD)"]
        FFN1GradW["FFN Layer 1<br>Gradient to Weight (DSD/DDD)"]
    end
    
    ExpertComputation --> FFN0Fwd
    ExpertComputation --> FFN1Fwd
    ExpertGradient --> FFN0GradX
    ExpertGradient --> FFN0GradW
    ExpertGradient --> FFN1GradX
    ExpertGradient --> FFN1GradW
```

The benchmark results directly inform optimization strategies for MegaBlocks' implementation of MoE layers, particularly for sparse operations that enable efficient token routing and expert computation.

Sources: [megablocks/ops/matmul_benchmark.py:97-399]()

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pr-gpu.yaml](.github/workflows/pr-gpu.yaml)
- [Dockerfile](Dockerfile)
- [requirements.txt](requirements.txt)

</details>



This document provides an overview of the development environment, testing framework, and continuous integration/continuous deployment (CI/CD) pipeline for the MegaBlocks library. It covers how to set up your development environment, run tests, and understand the automated testing workflow that ensures code quality and reliability.

For information about integrating MegaBlocks with Megatron-LM for training, see [Megatron-LM Integration](#6.1).

## Development Environment

MegaBlocks development primarily uses a Docker-based environment to ensure consistent dependencies across development setups, particularly for GPU access. The environment is configured to support the high-performance computing requirements needed for Mixture of Experts model development and testing.

### Environment Setup Diagram

```mermaid
flowchart TD
    docker["Dockerfile Base:
    nvcr.io/nvidia/pytorch:23.09-py3"] --> env["MegaBlocks Environment"]
    
    env --> deps["Dependencies:
    - stanford-stk>=0.0.6
    - triton==2.1.0
    - flash-attn"]
    
    env --> path["PYTHONPATH Setting:
    /mount/megablocks/third_party/Megatron-LM"]
    
    env --> workDir["Working Directory:
    /mount/megablocks"]
```

Sources: [Dockerfile:1-9](), [requirements.txt:1-3]()

### Setting Up Development Environment

To set up your development environment for MegaBlocks:

1. Ensure you have Docker and NVIDIA Container Toolkit installed
2. Build the Docker image:
   ```bash
   docker build -t megablocks-dev .
   ```
3. Run the container with GPU access:
   ```bash
   docker run --gpus all -it -v $(pwd):/mount/megablocks megablocks-dev
   ```

When working within the container, the code will be mounted at `/mount/megablocks` with all necessary dependencies pre-installed.

Sources: [Dockerfile:1-9]()

## Testing Framework

MegaBlocks uses pytest as its primary testing framework. Tests are organized to verify functionality at both unit and integration levels, with specific focus on GPU-dependent operations.

### Test Organization

```mermaid
flowchart TD
    subgraph "MegaBlocks Testing"
        pytest["pytest Test Suite"] --> gpu["GPU Tests (-m gpu marker)"]
        pytest --> cpu["CPU Tests"]
        
        gpu --> single["Single-GPU Tests"]
        gpu --> multi["Multi-GPU Tests"]
        
        single --> layer["Layer Tests (MoE, dMoE)"]
        single --> ops["Operation Tests (Sparse, GroupedGEMM)"]
        
        multi --> mp["Model Parallelism Tests"]
        multi --> dt["Distributed Training Tests"]
    end
```

Sources: [.github/workflows/pr-gpu.yaml:42-44]()

### Running Tests

To run the MegaBlocks test suite:

1. **Running all tests with coverage**:
   ```bash
   coverage run -m pytest tests
   ```

2. **Running only GPU tests**:
   ```bash
   coverage run -m pytest tests -m gpu
   ```

3. **Running specific test categories**:
   ```bash
   pytest tests/path/to/test_file.py
   ```

The testing system is configured to work with various GPU configurations, from single GPU to multi-GPU setups, enabling thorough testing of model parallelism features.

Sources: [.github/workflows/pr-gpu.yaml:42-44]()

## CI/CD Pipeline

MegaBlocks implements a continuous integration pipeline using GitHub Actions. The workflow automatically tests code changes on GPU infrastructure to ensure changes don't break existing functionality.

### CI Workflow Architecture

```mermaid
flowchart TD
    trigger["GitHub Actions Trigger
    (pr-gpu.yaml)"] --> workflow["pr-gpu Workflow"]
    
    workflow --> matrix["Test Matrix Strategy"]
    matrix --> job1["pytest-gpu Job: python3.11-pytorch2.6.0-gpus1"]
    matrix --> job2["pytest-gpu Job: python3.11-pytorch2.6.0-gpus2"]
    
    job1 --> action["mosaicml/ci-testing@v0.3.5 Action"]
    job2 --> action
    
    action --> testCmd["Test Command:
    coverage run -m pytest tests -m gpu"]
```

Sources: [.github/workflows/pr-gpu.yaml:1-47]()

### CI Configuration Details

The CI pipeline runs on GitHub's infrastructure with the following configurations:

| Configuration | Details |
|---------------|---------|
| Trigger Events | Push to main/release branches, PR to main/release, Manual workflow dispatch |
| Environment | Ubuntu with NVIDIA GPU access |
| Test Matrix | Python 3.11 with PyTorch 2.6.0 on 1 GPU<br>Python 3.11 with PyTorch 2.6.0 on 2 GPUs |
| Container | mosaicml/pytorch:2.6.0_cu124-python3.11-ubuntu22.04 |
| Test Command | `coverage run -m pytest tests -m gpu` |
| Timeout | 3600 seconds (1 hour) |
| Concurrency | Group by workflow and PR number/ref, cancel in progress for non-main branches |

Sources: [.github/workflows/pr-gpu.yaml:2-31](), [.github/workflows/pr-gpu.yaml:32-47]()

## Integration with Development Tools

MegaBlocks leverages several external tools to facilitate development and testing:

```mermaid
flowchart LR
    subgraph "Development & Testing Tools"
        github["GitHub Actions"] --> cicd["pr-gpu.yaml Workflow"]
        pytest["pytest"] --> testing["Test Framework"]
        coverage["Coverage.py"] --> cov["Code Coverage"]
        docker["Docker"] --> env["Environment Isolation"]
    end
    
    subgraph "External Integrations"
        mosaicml["mosaicml/ci-testing Action"] --> gpu["GPU Test Infrastructure"]
        megatron["Megatron-LM"] --> training["Model Training Integration"]
    end
    
    cicd --- testing
    testing --- cov
    cicd --- gpu
    env --- training
```

Sources: [.github/workflows/pr-gpu.yaml:33-47](), [Dockerfile:7]()

## Development Workflow

For contributing to MegaBlocks, the recommended workflow is:

1. Fork the repository and create a feature branch
2. Set up the development environment using Docker
3. Implement the feature or fix with appropriate tests
4. Ensure tests pass locally before submitting a PR
5. Submit a PR to the main branch
6. The CI pipeline will automatically run tests
7. Address any issues flagged by the CI process
8. Once approved, changes will be merged into the main branch

### Workflow Execution

```mermaid
flowchart LR
    setup["1. Setup Environment
    (Docker)"] --> develop["2. Implement Feature"]
    develop --> test["3. Run Local Tests
    (pytest -m gpu)"]
    test --> pr["4. Create Pull Request"]
    pr --> ci["5. CI Execution
    (pr-gpu.yaml)"]
    ci --> review["6. Code Review"]
    review --> merge["7. Merge to main"]
```

Sources: [.github/workflows/pr-gpu.yaml:2-14]()

## Key Test Dependencies

The MegaBlocks testing infrastructure relies on several key dependencies:

| Dependency | Purpose | Source |
|------------|---------|--------|
| pytest | Test framework | pr-gpu.yaml |
| coverage | Code coverage measurement | pr-gpu.yaml:42 |
| MosaicML CI Testing | GPU infrastructure access | pr-gpu.yaml:34 |
| PyTorch 2.6.0 | Deep learning framework | pr-gpu.yaml:24-31 |
| CUDA 12.4 | GPU computation | pr-gpu.yaml:27 |

Sources: [.github/workflows/pr-gpu.yaml:22-47]()

## Summary

The MegaBlocks development and testing infrastructure is designed to support efficient, GPU-accelerated development of Mixture of Experts models. The Docker-based development environment ensures consistency, while the pytest framework provides comprehensive testing capabilities. The GitHub Actions CI pipeline automatically verifies code changes on GPU hardware, maintaining code quality throughout the development process.

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/layers/architectures.py](tests/layers/architectures.py)
- [tests/layers/dmoe_test.py](tests/layers/dmoe_test.py)
- [tests/layers/glu_test.py](tests/layers/glu_test.py)
- [tests/layers/moe_test.py](tests/layers/moe_test.py)

</details>



This document describes the testing framework used in the MegaBlocks library. It covers the organization of tests, test types, helper utilities, and guidelines for running tests. For information about the CI/CD pipeline that executes these tests, see [CI/CD Pipeline](#7.2).

## Overview

MegaBlocks uses pytest as its primary testing framework for verifying the correctness and performance of its components. The tests focus on ensuring that the core MoE (Mixture of Experts) and dMoE (dropless Mixture of Experts) implementations function correctly across various configurations and inputs.

```mermaid
graph TD
    subgraph "Testing Framework"
        pytest["pytest Framework"]
        test_files["Test Files"]
        markers["Test Markers"]
        fixtures["Helper Functions"]
        architectures["Test Architectures"]
    end
    
    pytest --> test_files
    pytest --> markers
    pytest --> fixtures
    
    subgraph "Test File Types"
        moe_tests["MoE Tests"]
        dmoe_tests["dMoE Tests"]
        glu_tests["GLU Tests"]
    end
    
    test_files --> moe_tests
    test_files --> dmoe_tests
    test_files --> glu_tests
    
    subgraph "Test Categories"
        forward_tests["Forward Pass Tests"]
        backward_tests["Backward Pass Tests"]
        comparison_tests["Implementation Comparison Tests"]
    end
    
    moe_tests --> forward_tests
    moe_tests --> backward_tests
    moe_tests --> comparison_tests
    
    dmoe_tests --> forward_tests
    dmoe_tests --> backward_tests
    dmoe_tests --> comparison_tests
    
    glu_tests --> forward_tests
    
    architectures --> fixtures
```

Sources: [tests/layers/dmoe_test.py](), [tests/layers/moe_test.py](), [tests/layers/glu_test.py](), [tests/layers/architectures.py]()

## Test Organization

Tests in MegaBlocks are organized by component and test type. The directory structure mirrors the package structure, with tests for components in the `megablocks/layers` package located in the `tests/layers` directory.

```mermaid
classDiagram
    class TestsDirectory {
        layers/
    }
    
    class LayersDirectory {
        dmoe_test.py
        moe_test.py
        glu_test.py
        architectures.py
    }
    
    class TestFile {
        test_*_forward()
        test_*_forward_backward()
        test_*_forward_vs_*()
    }
    
    class HelperUtilities {
        construct_moes()
        construct_dmoe_glu()
        _FORWARD_TESTS
        _DENSE_TESTS
    }
    
    TestsDirectory --> LayersDirectory
    LayersDirectory --> TestFile
    LayersDirectory --> HelperUtilities
```

Sources: [tests/layers/dmoe_test.py](), [tests/layers/moe_test.py](), [tests/layers/glu_test.py]()

## Test Types

The MegaBlocks testing framework includes several types of tests to ensure the correctness of implementations:

| Test Type | Purpose | Examples |
|-----------|---------|----------|
| Forward Pass | Verify that the forward pass correctly produces output of the expected shape | `test_dmoe_forward`, `test_moe_forward` |
| Forward-Backward | Verify that gradients can be computed successfully during backpropagation | `test_dmoe_forward_backward`, `test_moe_forward_backward` |
| Implementation Comparison | Compare outputs of different implementations to ensure they produce identical results | `test_dmoe_forward_vs_baseline`, `test_moe_forward_vs_dense` |
| Gradient Verification | Verify that gradients match between implementations | `test_moe_forward_backward_vs_dense` |

### Forward Pass Tests

Forward pass tests verify that layers produce outputs of the expected shape and type. These tests instantiate a layer with specific parameters, pass an input tensor through it, and verify the output shape.

```python
@pytest.mark.gpu
@pytest.mark.parametrize(('bs', 'sl', 'hs', 'num_experts', 'top_k', 'mlp_impl'), _FORWARD_TESTS)
def test_dmoe_forward(bs, sl, hs, num_experts, top_k, mlp_impl):
    x = torch.randn(sl, bs, hs).to(torch.bfloat16).cuda()
    _, _, _, layer = construct_moes(
        hidden_size=hs,
        ffn_hidden_size=hs * 2,
        moe_num_experts=num_experts,
        moe_top_k=top_k,
        mlp_impl=mlp_impl,
    )

    out, _ = layer(x)
    assert out.shape == x.shape
    clear_load_balancing_loss()
```

Sources: [tests/layers/dmoe_test.py:104-125](), [tests/layers/moe_test.py:79-92]()

### Forward-Backward Tests

Forward-backward tests verify that gradients can be computed correctly during backpropagation. These tests run a forward pass, compute a loss, perform backpropagation, and verify that gradients exist.

```python
@pytest.mark.gpu
@pytest.mark.parametrize(('bs', 'sl', 'hs', 'num_experts', 'top_k', 'mlp_impl'), _FORWARD_TESTS)
def test_dmoe_forward_backward(bs, sl, hs, num_experts, top_k, mlp_impl):
    x = torch.randn(sl, bs, hs).to(torch.bfloat16).cuda()
    x.requires_grad_(True)

    args, _, _, layer = construct_moes(
        hidden_size=hs,
        ffn_hidden_size=hs * 2,
        moe_num_experts=num_experts,
        moe_top_k=top_k,
        mlp_impl=mlp_impl,
    )

    out, _ = layer(x)
    loss = out.sum() + batched_load_balancing_loss(args)
    loss.backward()
    assert x.grad is not None
    layer.zero_grad(set_to_none=True)
    x.grad = None
    clear_load_balancing_loss()
```

Sources: [tests/layers/dmoe_test.py:127-155](), [tests/layers/moe_test.py:96-121]()

### Implementation Comparison Tests

Implementation comparison tests verify that different implementations (e.g., dense vs. sparse, MoE vs. dMoE) produce the same outputs when given the same inputs and parameters.

```python
@pytest.mark.gpu
@pytest.mark.parametrize(('bs', 'sl', 'hs'), _DENSE_TESTS)
def test_dmoe_forward_vs_baseline(bs, sl, hs, mlp_impl='sparse'):
    x = torch.randn(sl, bs, hs).to(torch.bfloat16).cuda()

    _, mlp, _, dmoe_mlp = construct_moes(
        hidden_size=hs,
        ffn_hidden_size=hs * 2,
        moe_num_experts=1,
        moe_capacity_factor=1,
        moe_top_k=1,
        mlp_impl=mlp_impl,
    )

    expected_out = mlp(x)
    out, _ = dmoe_mlp(x)
    assert out.shape == x.shape == expected_out.shape
    assert torch.allclose(out, expected_out)
```

Sources: [tests/layers/dmoe_test.py:191-214](), [tests/layers/moe_test.py:156-166](), [tests/layers/glu_test.py:64-82]()

## Helper Utilities

The testing framework includes several helper utilities to simplify test implementation:

### Test Architecture Classes

Simple implementation classes that provide baseline functionality for comparison with MegaBlocks implementations.

```mermaid
classDiagram
    class FFN {
        +w1: Parameter
        +w2: Parameter
        +forward(x)
    }
    
    class GLU {
        +w1: Parameter
        +w2: Parameter
        +v1: Parameter
        +forward(x)
    }
    
    FFN <|-- GLU
    
    class torch.nn.Module {
    }
    
    torch.nn.Module <|-- FFN
```

Sources: [tests/layers/architectures.py:10-53]()

### Test Construction Functions

Functions that construct test instances with consistent initialization to ensure fair comparisons.

```mermaid
flowchart TD
    subgraph "Helper Functions"
        construct_moes["construct_moes()"]
        construct_dmoe_glu["construct_dmoe_glu()"]
    end
    
    subgraph "Test Parameters"
        Arguments["Arguments Class"]
        init_method["Weight Initialization"]
    end
    
    subgraph "Test Instances"
        FFN["FFN (Baseline)"]
        MoE["MoE Layer"]
        dMoE["dMoE Layer"]
        GLU["GLU (Baseline)"]
        dMoE_GLU["dMoE GLU Layer"]
    end
    
    construct_moes --> Arguments
    construct_moes --> init_method
    construct_moes --> FFN
    construct_moes --> MoE
    construct_moes --> dMoE
    
    construct_dmoe_glu --> Arguments
    construct_dmoe_glu --> init_method
    construct_dmoe_glu --> GLU
    construct_dmoe_glu --> dMoE_GLU
```

Sources: [tests/layers/dmoe_test.py:47-100](), [tests/layers/moe_test.py:36-75](), [tests/layers/glu_test.py:20-61]()

### Test Parameter Sets

Constants that define the various configurations to test with pytest parametrization.

| Parameter Set | Purpose | Example Values |
|---------------|---------|----------------|
| `_FORWARD_TESTS_DEFAULT` | Basic forward pass configurations | `(16, 1024, 512, 1, 1)` - (batch size, sequence length, hidden size, num experts, top k) |
| `_FORWARD_TESTS_GROUPED_MLP` | Configurations for grouped MLP tests | Same as `_FORWARD_TESTS_DEFAULT` plus 'grouped' implementation type |
| `_FORWARD_TESTS_SPARSE_MLP` | Configurations for sparse MLP tests | Same as `_FORWARD_TESTS_DEFAULT` plus 'sparse' implementation type |
| `_DENSE_TESTS` | Configurations for comparing to dense implementations | `(16, 1024, 512)` - (batch size, sequence length, hidden size) |

Sources: [tests/layers/dmoe_test.py:16-44](), [tests/layers/moe_test.py:14-33](), [tests/layers/glu_test.py:14-17]()

## GPU Testing

MegaBlocks is designed for high-performance GPU execution, so all tests are marked with the `@pytest.mark.gpu` decorator to indicate that they require a GPU. Tests create CUDA tensors and use them to verify that operations work correctly on the GPU.

```python
@pytest.mark.gpu
@pytest.mark.parametrize(('bs', 'sl', 'hs', 'num_experts', 'top_k'), _FORWARD_TESTS)
def test_moe_forward(bs, sl, hs, num_experts, top_k):
    x = torch.randn(sl, bs, hs).half().cuda()
    # Test implementation...
```

Sources: [tests/layers/dmoe_test.py:103](), [tests/layers/moe_test.py:78](), [tests/layers/glu_test.py:64]()

## Memory and Precision Testing

The testing framework includes tests for both memory-optimized implementations and different precision formats:

### Memory Optimization Tests

Tests for memory-optimized implementations specifically set the `memory_optimized_mlp` flag to `True` when constructing test instances.

```python
@pytest.mark.gpu
@pytest.mark.parametrize(('bs', 'sl', 'hs'), _DENSE_TESTS)
def test_glu_forward_grouped_mlp_mem_opt(bs, sl, hs):
    # Test with memory_optimized_mlp=True
    _, glu, dmoe_glu = construct_dmoe_glu(
        hidden_size=hs,
        ffn_hidden_size=hs * 2,
        mlp_impl='grouped',
        memory_optimized_mlp=True,
    )
    # Test implementation...
```

Sources: [tests/layers/glu_test.py:86-102]()

### Precision Testing

Tests run with different precision formats to ensure correct behavior:

- MoE tests use `half()` (FP16) precision
- dMoE tests use `to(torch.bfloat16)` (BF16) precision

Sources: [tests/layers/dmoe_test.py:113](), [tests/layers/moe_test.py:81](), [tests/layers/glu_test.py:67]()

## Compatibility Testing

The testing framework includes compatibility checks for dependencies. In particular, some tests are skipped when running with incompatible versions of Triton:

```python
# All tests are skipped if triton >=3.2.0 is installed since sparse is not supported
# TODO: Remove this once sparse is supported with triton >=3.2.0
if mlp_impl == 'sparse':
    try:
        import triton
        if triton.__version__ >= '3.2.0':
            pytest.skip('Sparse MLP is not supported with triton >=3.2.0')
    except ImportError:
        pass
```

Sources: [tests/layers/dmoe_test.py:56-64](), [tests/layers/moe_test.py:44-51](), [tests/layers/glu_test.py:26-34]()

## Running Tests

Tests are executed using the pytest framework. The test files use pytest decorators for GPU tests and parametrization to run the same test logic across multiple configurations.

```mermaid
flowchart TD
    start["pytest Command"] --> setup["Test Setup"]
    setup --> param["Parametrized Inputs"]
    param --> gpu_check["GPU Availability Check"]
    gpu_check --> compat_check["Compatibility Check (e.g., Triton version)"]
    compat_check --> construct["Construct Test Instances"]
    construct --> execute["Execute Test"]
    execute --> verify["Verify Results"]
    verify --> cleanup["Cleanup Resources"]
    
    subgraph "Test Execution Process"
        param
        gpu_check
        compat_check
        construct
        execute
        verify
        cleanup
    end
```

Sources: [tests/layers/dmoe_test.py:104-125](), [tests/layers/moe_test.py:79-92]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pr-gpu.yaml](.github/workflows/pr-gpu.yaml)
- [pyproject.toml](pyproject.toml)

</details>



This document describes the Continuous Integration and Continuous Deployment (CI/CD) pipeline for the MegaBlocks repository. It covers the GitHub Actions workflows, testing frameworks, code quality tools, and overall pipeline flow used to ensure code quality and reliability. For information about the testing framework itself, see [Testing Framework](#7.1).

## Overview

MegaBlocks employs a CI/CD pipeline built on GitHub Actions to automate testing, particularly focusing on GPU-accelerated testing for the Mixture of Experts (MoE) implementation. The pipeline helps maintain code quality by running tests on pull requests and pushing to main branches.

```mermaid
flowchart TD
    PR["Pull Request / Push"]
    Test["GPU Tests"]
    Merge["Merge to Main"]
    
    PR --> |"Triggers"| Test
    Test --> |"Pass"| Merge
    Test --> |"Fail"| PR

    subgraph "CI Pipeline"
        Test
    end
```

Sources: [.github/workflows/pr-gpu.yaml:1-14]()

## GitHub Actions Workflow

MegaBlocks' CI pipeline is primarily implemented through GitHub Actions. The main workflow is the PR GPU Tests workflow.

### PR GPU Tests Workflow

This workflow runs GPU-accelerated tests on pull requests to verify that the MoE implementation functions correctly with CUDA acceleration.

```mermaid
flowchart LR
    trigger["Trigger Events"]
    job["pytest-gpu Job"]
    mcloud["MosaicML Cloud"]
    
    trigger --> job
    job --> |"Uses GPU Resources"| mcloud
    
    subgraph "Trigger Events"
        push["Push to main/release"]
        pr["Pull Request to main/release"]
        manual["Manual Workflow Dispatch"]
    end
    
    subgraph "Test Matrix"
        py311_1gpu["Python 3.11 + PyTorch 2.6.0 (1 GPU)"]
        py311_2gpu["Python 3.11 + PyTorch 2.6.0 (2 GPUs)"]
    end
    
    job --> py311_1gpu
    job --> py311_2gpu
```

The workflow:
1. Runs on pushes to the main and release branches
2. Runs on pull requests to the main and release branches
3. Can be triggered manually
4. Uses a matrix configuration to test against multiple Python versions and GPU configurations
5. Leverages MosaicML's cloud infrastructure for GPU resources

Sources: [.github/workflows/pr-gpu.yaml:1-48]()

## Testing Framework Integration

The CI/CD pipeline integrates with pytest for running tests with specific configurations.

### Test Configuration and Markers

The pytest configuration in the repository defines several markers to categorize tests:

```mermaid
graph TD
    pytest["pytest Framework"]
    gpu["GPU Tests"]
    distributed["Distributed Tests (world_size)"]
    daily["Daily Regression Tests"]
    remote["Remote Data Tests"]
    
    pytest --> gpu
    pytest --> distributed
    pytest --> daily
    pytest --> remote
    
    subgraph "CI/CD Pipeline"
        gpu
    end
    
    subgraph "Other Testing"
        distributed
        daily
        remote
    end
```

The PR GPU tests workflow specifically runs tests marked with the `gpu` marker, which identifies tests requiring GPU resources.

Sources: [pyproject.toml:9-27]()

### Test Execution in CI

When the CI pipeline runs, it executes:

```
coverage run -m pytest tests
```

The pipeline specifically targets tests with the `gpu` marker to ensure GPU-accelerated functionality works as expected.

Sources: [.github/workflows/pr-gpu.yaml:42-44]()

## Code Quality Tools

The CI/CD pipeline incorporates several code quality tools to maintain code standards.

### Coverage Configuration

Code coverage is tracked during test execution to ensure adequate test coverage of the codebase:

```mermaid
graph TD
    coverage["Coverage Tool"]
    parallel["Parallel Mode"]
    branch["Branch Coverage"]
    include["Include megablocks/* only"]
    
    coverage --> parallel
    coverage --> branch
    coverage --> include
```

The coverage configuration ensures that:
1. Coverage can be run in parallel
2. Branch coverage is tracked
3. Only the `megablocks/*` directory is included in coverage reports

Sources: [pyproject.toml:41-49]()

### Linting and Formatting

The repository uses multiple tools for code linting and formatting:

| Tool | Purpose | Configuration |
|------|---------|---------------|
| Ruff | Modern Python linter | Checks for comprehensions, logging issues, performance issues |
| isort | Import sorting | Multi-line output, 120 character line limit |
| yapf | Code formatting | Detailed formatting rules for consistency |
| pydocstyle | Documentation style | Google convention with specific ignore/select rules |

These tools help maintain consistent code style and quality across the codebase.

Sources: [pyproject.toml:52-492]()

### Type Checking

Pyright is configured for static type checking with specific reporting levels:

```mermaid
graph TD
    pyright["Pyright Type Checker"]
    error["Error Level Checks"]
    warning["Warning Level Checks"]
    none["Ignored Checks"]
    
    pyright --> error
    pyright --> warning
    pyright --> none
    
    subgraph "Error Level"
        varOverride["Incompatible Variable Override"]
        unusedImport["Unused Import"]
        dupeImport["Duplicate Import"]
        undefinedVar["Undefined Variable"]
    end
    
    subgraph "Warning Level"
        unusedClass["Unused Class"]
        unusedFunction["Unused Function"]
        untypedDecorator["Untyped Function Decorator"]
    end
```

The type checking configuration helps catch type-related issues early in the development process.

Sources: [pyproject.toml:494-529]()

## CI/CD Pipeline Flow

The complete CI/CD pipeline flow combines all these components:

```mermaid
flowchart TD
    PR["Pull Request / Push"] --> Workflow["GitHub Actions Workflow"]
    Workflow --> TestMatrix["Test Matrix"]
    TestMatrix --> Runner["Test Runner (MosaicML Cloud)"]
    Runner --> GPUTests["GPU Tests with pytest"]
    GPUTests --> Coverage["Code Coverage"]
    
    subgraph "Code Quality"
        Linting["Linting (Ruff)"]
        Formatting["Formatting (yapf, isort)"]
        TypeChecking["Type Checking (pyright)"]
    end
    
    PR --> |"Manual checks"| CodeQuality
    PR --> |"Manual checks"| Linting
    PR --> |"Manual checks"| Formatting
    PR --> |"Manual checks"| TypeChecking
    
    GPUTests --> |"Pass"| Merge["Merge to Main"]
    GPUTests --> |"Fail"| FixIssues["Fix Issues"]
    FixIssues --> PR
    
    CodeQuality["Code Quality Checks"]
```

The CI/CD pipeline ensures that:
1. All GPU-dependent code is tested on appropriate hardware
2. Tests pass before code is merged
3. Code quality standards are maintained

Sources: [.github/workflows/pr-gpu.yaml:1-48](), [pyproject.toml:9-529]()

## Conclusion

The MegaBlocks CI/CD pipeline focuses primarily on ensuring GPU tests pass successfully, which is critical for a library centered on efficient Mixture of Experts implementation. The pipeline uses GitHub Actions to run tests on GPU hardware via MosaicML's cloud infrastructure, with additional code quality tools to maintain high standards of code quality.

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [megablocks/_version.py](megablocks/_version.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document outlines the process for setting up and configuring a development environment for MegaBlocks. It provides detailed information on system requirements, installation methods, development tools and configurations required for contributing to the MegaBlocks codebase. For information about the testing framework specifically, see [Testing Framework](#7.1). For details on the CI/CD pipeline, see [CI/CD Pipeline](#7.2).

Sources: [setup.py](), [pyproject.toml]()

## System Requirements

MegaBlocks development requires the following core components:

| Component | Requirement |
|-----------|-------------|
| Python | 3.9, 3.10, or 3.11 |
| PyTorch | 2.6.0 (exact version constraint) |
| CUDA | Compatible GPU with appropriate drivers for CUDA extensions |
| Triton | 3.2.x |
| NumPy | >=1.21.5, <2.1.0 |
| stanford-stk | 0.7.1 |

These requirements are defined in [setup.py:62-68]() and [pyproject.toml:6-7]().

Sources: [setup.py:62-68](), [pyproject.toml:6-7]()

## Installation Methods

### Development Environment Components

```mermaid
graph TD
    subgraph "Development Environment Options"
        LOCAL["Local Development Setup"]
        DOCKER["Docker-based Development"]
    end
    
    subgraph "Local Setup Components"
        LOCAL --> VENV["Python Virtual Environment"]
        LOCAL --> DEPS["Development Dependencies"]
        LOCAL --> CUDA_EXT["CUDA Extensions"]
        
        DEPS --> CORE["Core Requirements"]
        DEPS --> DEV["Development Tools"]
        DEPS --> GG["Grouped GEMM (Optional)"]
        
        CORE --> PY["Python 3.9-3.11"]
        CORE --> TORCH["PyTorch 2.6.0"]
        CORE --> TRITON["Triton 3.2.x"]
        CORE --> STK["stanford-stk 0.7.1"]
        
        DEV --> PYTEST["pytest 7.x"]
        DEV --> COVERAGE["pytest-cov"]
        DEV --> PRECOMMIT["pre-commit"]
        
        GG --> GROUPED_GEMM["grouped_gemm 0.1.6"]
    end
    
    subgraph "Docker Environment"
        DOCKER --> NVIDIA_BASE["NVIDIA PyTorch 23.09-py3"]
        DOCKER --> STK_DOCKER["stanford-stk 0.0.6"]
        DOCKER --> FLASH_ATTN["flash-attn"]
        DOCKER --> MEGATRON["Megatron-LM Integration"]
    end
```

### Local Development Setup

To set up a local development environment:

1. Clone the repository:
   ```bash
   git clone https://github.com/databricks/megablocks.git
   cd megablocks
   ```

2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install with development dependencies:
   ```bash
   pip install -e ".[dev]"
   ```

   Additional installation options are available:
   - For grouped GEMM operations: `pip install -e ".[gg]"`
   - For all dependencies (except testing-specific ones): `pip install -e ".[all]"`

The installation process automatically detects CUDA availability and builds CUDA extensions if found, as implemented in [setup.py:94-128]().

Sources: [setup.py:76-89](), [setup.py:94-128]()

### Docker-based Development

For a containerized development environment:

1. Build the Docker image:
   ```bash
   docker build -t megablocks .
   ```

2. Run with GPU access:
   ```bash
   docker run --gpus all -it -v $(pwd):/mount/megablocks megablocks
   ```

The Docker environment ([Dockerfile:1-10]()) automatically:
- Uses NVIDIA PyTorch 23.09-py3 as the base image
- Installs stanford-stk and flash-attention
- Sets the Python path to include Megatron-LM

Sources: [Dockerfile:1-10]()

## Development Tools

MegaBlocks uses a suite of development tools for code quality and consistency.

### Development Toolchain

```mermaid
flowchart TD
    DEV["Development Workflow"] --> EDIT["Code Editing"]
    EDIT --> FORMAT["Code Formatting"]
    FORMAT --> LINT["Code Linting"]
    LINT --> TYPE["Type Checking"]
    TYPE --> TEST["Testing"]
    TEST --> COMMIT["Commit Changes"]
    
    subgraph "Formatting Tools"
        YAPF["yapf - Formatter"]
        ISORT["isort - Import Sorting"]
    end
    
    subgraph "Linting Tools"
        RUFF["ruff - Linter"]
        PYDOC["pydocstyle - Docstring"]
    end
    
    subgraph "Type Checking"
        PYRIGHT["pyright"]
    end
    
    subgraph "Testing Framework"
        PYTEST["pytest"]
        COV["pytest-cov"]
        CODEBLOCKS["pytest_codeblocks"]
    end
    
    FORMAT --> YAPF
    FORMAT --> ISORT
    LINT --> RUFF
    LINT --> PYDOC
    TYPE --> PYRIGHT
    TEST --> PYTEST
    TEST --> COV
    TEST --> CODEBLOCKS
```

### Code Formatting and Linting

MegaBlocks enforces code style and quality through several tools configured in `pyproject.toml`:

| Tool | Purpose | Configuration |
|------|---------|---------------|
| YAPF | Code formatting | [pyproject.toml:84-357]() |
| isort | Import sorting | [pyproject.toml:76-81]() |
| ruff | Python linter | [pyproject.toml:53-74]() |
| pydocstyle | Docstring conventions | [pyproject.toml:488-490]() |

Run formatting:
```bash
yapf -i -r megablocks tests
isort megablocks tests
```

Run linting:
```bash
ruff check megablocks tests
```

Sources: [pyproject.toml:53-490]()

### Type Checking

Type checking is performed using Pyright, configured in [pyproject.toml:495-529]() with strict settings. Run:

```bash
pyright
```

The configuration includes settings like:
- Strict parameter type checking
- Error reporting for untyped function decorators
- Error reporting for missing parameter types
- Exclusion of test directories and benchmarks

Sources: [pyproject.toml:495-529]()

### Testing Framework

MegaBlocks uses pytest with custom markers for different test categories:

| Marker | Purpose |
|--------|---------|
| `gpu` | Tests requiring GPU hardware |
| `world_size(val)` | Distributed testing with specified world size |
| `daily` | Tests for daily regression |
| `remote` | Tests requiring remote data sources |

Run tests:
```bash
# Run default tests (excludes GPU tests by default)
pytest

# Run GPU tests
pytest -m gpu

# Run with coverage
pytest --cov=megablocks
```

Sources: [pyproject.toml:10-39](), [pyproject.toml:42-49]()

## CUDA Development Configuration

MegaBlocks includes CUDA extensions for optimized operations, which are critical for the performance of Mixture of Experts models.

### CUDA Extension Build Process

```mermaid
flowchart TD
    SETUP["setup.py"] --> CHECK["Check CUDA Availability"]
    CHECK --> DECISION{"CUDA Available?"}
    
    DECISION -->|"Yes"| BUILD["Build CUDA Extensions"]
    DECISION -->|"No"| WARN["Display Warning"]
    
    BUILD --> ARCH{"Device Architecture"}
    
    ARCH -->|"Set Explicitly"| TORCH_ARCH["Use TORCH_CUDA_ARCH_LIST"]
    ARCH -->|"Auto-detect"| DETECT["Detect from Current GPU"]
    
    TORCH_ARCH --> FLAGS["Set NVCC Flags"]
    DETECT --> FLAGS
    
    FLAGS --> COMPILE["Compile megablocks_ops"]
    COMPILE --> INSTALL["Install Extensions"]
    
    WARN --> SKIP["Skip Extension Building"]
    SKIP --> COMPLETE["Complete Installation"]
    INSTALL --> COMPLETE
```

The CUDA build process in [setup.py:94-128]() handles:

1. Detecting CUDA availability via `torch.utils.cpp_extension.CUDA_HOME`
2. Setting appropriate NVCC flags (`--ptxas-options=-v`, `--optimize=2`)
3. Determining target architecture from the environment or current GPU
4. Compiling the `megablocks_ops` extension from `csrc/ops.cu`

Key environment variables that affect the build:
- `TORCH_CUDA_ARCH_LIST`: Explicitly specify target architectures
- `CUDA_HOME`: Path to CUDA installation

Sources: [setup.py:94-128]()

## Development Workflow

The full development workflow combines the tools and environment setup:

```mermaid
flowchart TD
    START["Clone Repository"] --> ENV{"Choose Environment"}
    
    ENV -->|"Local"| LOCAL["Local Setup"]
    ENV -->|"Docker"| DOCKER["Docker Setup"]
    
    LOCAL --> VENV["Create Virtual Environment"]
    VENV --> INSTALL_DEV["pip install -e .[dev]"]
    
    DOCKER --> BUILD["Build Docker Image"]
    BUILD --> RUN["Run Container with GPU"]
    
    INSTALL_DEV --> READY["Ready for Development"]
    RUN --> READY
    
    READY --> CYCLE["Development Cycle"]
    
    subgraph "Development Cycle"
        EDIT["Edit Code"] --> FORMAT["Format Code (yapf, isort)"]
        FORMAT --> LINT["Lint Code (ruff)"]
        LINT --> TYPE["Type Check (pyright)"]
        TYPE --> TEST["Run Tests (pytest)"]
        TEST --> COMMIT["Commit Changes"]
        COMMIT --> PR["Create Pull Request"]
        PR --> CI["CI/CD Checks"]
        CI --> MERGE["Merge if Approved"]
        MERGE --> EDIT
    end
```

Sources: [setup.py](), [pyproject.toml]()

## Recommended IDE Configuration

### Visual Studio Code

Recommended settings for `.vscode/settings.json`:

```json
{
    "python.linting.enabled": true,
    "python.linting.pyrightEnabled": true,
    "python.formatting.provider": "yapf",
    "editor.formatOnSave": true,
    "python.analysis.typeCheckingMode": "basic",
    "python.testing.pytestEnabled": true,
    "python.testing.unittestEnabled": false,
    "python.testing.nosetestsEnabled": false
}
```

Recommended extensions:
- Python
- Pylance
- YAPF Formatter
- Test Explorer UI
- Python Test Explorer

### PyCharm

Configuration:
- Set YAPF as the formatter with configuration from project settings
- Configure pytest as the test runner
- Install the `.editorconfig` plugin to use project formatting rules

## Version Management

MegaBlocks follows semantic versioning, with the version maintained in [megablocks/_version.py]():

```python
__version__ = '0.10.0.dev0'
```

The version is extracted during setup in [setup.py:25-33]() and used for package metadata.

Sources: [megablocks/_version.py:6](), [setup.py:25-33]()

## Troubleshooting

Common issues and their solutions:

1. **CUDA Extensions Not Building**
   - Ensure CUDA is installed and `CUDA_HOME` is set
   - Check compatible GPU is available and drivers are installed
   - Verify PyTorch CUDA version matches system CUDA version

2. **Import Errors After Installation**
   - Ensure `torch` is installed before MegaBlocks
   - Check Python version compatibility
   - Verify virtual environment is activated if used

3. **Test Failures**
   - For GPU tests, ensure GPU is available and CUDA is working
   - Check if tests require specific markers (like `world_size`)
   - Verify dependencies are correctly installed with `pip list`

Sources: [setup.py:14-18](), [setup.py:122-128]()