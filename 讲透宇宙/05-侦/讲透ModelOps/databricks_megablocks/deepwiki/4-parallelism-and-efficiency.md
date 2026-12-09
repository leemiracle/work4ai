<!-- source: DeepWiki mcp.deepwiki.com · repo databricks/megablocks · page 4 Parallelism and Efficiency · fetched 2026-11-28 -->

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

