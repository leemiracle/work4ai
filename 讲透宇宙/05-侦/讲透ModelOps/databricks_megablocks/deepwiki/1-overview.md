<!-- source: DeepWiki mcp.deepwiki.com · repo databricks/megablocks · page 1 Overview · fetched 2026-11-28 -->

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

