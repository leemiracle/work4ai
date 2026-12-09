<!-- source: DeepWiki mcp.deepwiki.com · repo neuralmagic/sparseml · page 4 Sparsification Techniques · fetched 2026-11-28 -->

# Sparsification Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sparseml/onnx/optim/__init__.py](src/sparseml/onnx/optim/__init__.py)
- [src/sparseml/onnx/optim/structured_pruning.py](src/sparseml/onnx/optim/structured_pruning.py)
- [src/sparseml/pytorch/optim/__init__.py](src/sparseml/pytorch/optim/__init__.py)
- [src/sparseml/pytorch/optim/mask_creator_pruning.py](src/sparseml/pytorch/optim/mask_creator_pruning.py)
- [src/sparseml/pytorch/optim/mask_pruning.py](src/sparseml/pytorch/optim/mask_pruning.py)
- [src/sparseml/pytorch/optim/mask_pruning_scorer.py](src/sparseml/pytorch/optim/mask_pruning_scorer.py)
- [tests/sparseml/pytorch/optim/test_mask_creator_pruning.py](tests/sparseml/pytorch/optim/test_mask_creator_pruning.py)
- [tests/sparseml/pytorch/optim/test_mask_pruning.py](tests/sparseml/pytorch/optim/test_mask_pruning.py)
- [tests/sparseml/pytorch/optim/test_mask_pruning_scorer.py](tests/sparseml/pytorch/optim/test_mask_pruning_scorer.py)

</details>



This document provides an overview of the sparsification and optimization techniques supported by SparseML. These techniques are used to compress and optimize neural networks through various methods including pruning, quantization, and advanced optimization algorithms.

For detailed information about specific pruning methods and implementations, see [Pruning Techniques](#4.1). For quantization workflows and methods, see [Quantization Techniques](#4.2). For advanced techniques like OBCQ and SparseGPT, see [Advanced Optimization Methods](#4.3). For information about how these techniques are integrated into training workflows, see [Modifier System and Lifecycle](#3.2).

## Supported Optimization Categories

SparseML supports three main categories of neural network optimization techniques, each targeting different aspects of model compression and acceleration:

```mermaid
graph TB
    A["SparseML Sparsification Techniques"]
    
    B["Pruning Techniques"]
    C["Quantization Techniques"] 
    D["Advanced Optimization Methods"]
    
    A --> B
    A --> C
    A --> D
    
    B --> E["Unstructured Pruning"]
    B --> F["Structured Pruning"]
    B --> G["Semi-Structured Pruning"]
    
    E --> H["Magnitude-based"]
    E --> I["Movement-based"]
    
    F --> J["Channel Pruning"]
    F --> K["Filter Pruning"]
    
    G --> L["Block Pruning"]
    G --> M["N:M Sparsity"]
    
    C --> N["Post-Training Quantization"]
    C --> O["Quantization-Aware Training"]
    
    D --> P["OBCQ"]
    D --> Q["WANDA"]
    D --> R["SparseGPT"]
```

**Sources:** [src/sparseml/pytorch/optim/mask_creator_pruning.py:32-39](), [src/sparseml/pytorch/optim/mask_pruning_scorer.py:33-39]()

## Pruning Techniques Architecture

The pruning system in SparseML is built around a modular architecture that separates mask creation, parameter scoring, and mask application:

```mermaid
graph TB
    subgraph "Pruning System Core Classes"
        A["ModuleParamPruningMask"]
        B["PruningMaskCreator"]
        C["PruningParamsScorer"]
    end
    
    subgraph "Mask Creators"
        D["UnstructuredPruningMaskCreator"]
        E["GroupedPruningMaskCreator"]
        F["DimensionSparsityMaskCreator"]
        G["BlockPruningMaskCreator"]
        H["FourBlockMaskCreator"]
    end
    
    subgraph "Parameter Scorers"
        I["MagnitudePruningParamsScorer"]
        J["MovementPruningParamsScorer"]
    end
    
    B --> D
    B --> E
    E --> F
    E --> G
    E --> H
    
    C --> I
    C --> J
    
    A --> B
    A --> C
    
    A --> K["PyTorch Module Parameters"]
    A --> L["Forward/Backward Hooks"]
    A --> M["Gradient Tracking"]
```

**Sources:** [src/sparseml/pytorch/optim/mask_pruning.py:44-127](), [src/sparseml/pytorch/optim/mask_creator_pruning.py:42-91](), [src/sparseml/pytorch/optim/mask_pruning_scorer.py:42-108]()

### Mask Creation Strategies

The framework supports multiple sparsity patterns through different mask creators:

| Mask Creator | Pattern Type | Use Case | Key Parameters |
|--------------|--------------|-----------|----------------|
| `UnstructuredPruningMaskCreator` | Element-wise | General pruning | `sparsity`, `global_sparsity` |
| `DimensionSparsityMaskCreator` | Channel/Filter | Structured pruning | `dim`, `grouping_fn_name` |
| `BlockPruningMaskCreator` | Block-based | Semi-structured | `block_shape` |
| `FourBlockMaskCreator` | 2:4 sparsity | Hardware-optimized | `grouping_fn_name` |

**Sources:** [src/sparseml/pytorch/optim/mask_creator_pruning.py:93-260](), [src/sparseml/pytorch/optim/mask_creator_pruning.py:400-649](), [src/sparseml/pytorch/optim/mask_creator_pruning.py:652-771](), [src/sparseml/pytorch/optim/mask_creator_pruning.py:773-853]()

### Parameter Scoring Methods

Two primary scoring methods are available for determining which weights to prune:

```mermaid
graph LR
    A["Parameter Scoring"]
    
    B["MagnitudePruningParamsScorer"]
    C["MovementPruningParamsScorer"]
    
    A --> B
    A --> C
    
    B --> D["torch.abs(param.data)"]
    C --> E["sum(-1.0 * W * dL/dW)"]
    
    B --> F["Static Scoring"]
    C --> G["Dynamic Scoring"]
    C --> H["Weight Reintroduction"]
```

**Sources:** [src/sparseml/pytorch/optim/mask_pruning_scorer.py:160-180](), [src/sparseml/pytorch/optim/mask_pruning_scorer.py:182-278]()

## Quantization Techniques

SparseML supports both post-training quantization (PTQ) and quantization-aware training (QAT) workflows. The quantization system integrates with the ONNX export pipeline to produce deployment-ready quantized models.

```mermaid
graph TB
    A["Quantization Workflows"]
    
    B["Post-Training Quantization"]
    C["Quantization-Aware Training"]
    
    A --> B
    A --> C
    
    B --> D["Static Quantization"]
    B --> E["Dynamic Quantization"]
    
    C --> F["QAT Modifiers"]
    C --> G["Fake Quantization"]
    
    D --> H["Calibration Dataset"]
    E --> I["Runtime Quantization"]
    
    F --> J["Training Integration"]
    G --> K["Gradient Flow"]
    
    H --> L["ONNX Export"]
    I --> L
    J --> L
    K --> L
```

**Sources:** Based on architecture diagrams and modifier system design

## Advanced Optimization Methods

SparseML implements cutting-edge optimization techniques that go beyond traditional pruning and quantization:

| Method | Type | Target Use Case | Key Features |
|--------|------|-----------------|--------------|
| OBCQ | One-shot pruning | Large language models | Optimal Brain Compression |
| WANDA | Weight-based pruning | Transformer models | Magnitude and activation aware |
| SparseGPT | Structured pruning | GPT-family models | Layer-wise reconstruction |

These methods are particularly effective for large language models and transformer architectures where traditional pruning methods may be less effective.

**Sources:** Based on table of contents structure indicating advanced methods support

## Framework Integration

The sparsification techniques integrate with SparseML's modifier system and support multiple ML frameworks:

```mermaid
graph TB
    subgraph "Framework Support"
        A["PyTorch"]
        B["Transformers"]
        C["ONNX"]
    end
    
    subgraph "Sparsification Techniques"
        D["Pruning"]
        E["Quantization"]
        F["Advanced Methods"]
    end
    
    subgraph "Integration Layer"
        G["ScheduledModifierManager"]
        H["Recipe System"]
        I["Framework Adapters"]
    end
    
    A --> I
    B --> I
    C --> I
    
    D --> G
    E --> G
    F --> G
    
    G --> H
    I --> G
    
    H --> J["YAML Recipe Files"]
    G --> K["Training Workflows"]
    I --> L["Export Pipeline"]
```

**Sources:** [src/sparseml/pytorch/optim/__init__.py:15-37](), [src/sparseml/onnx/optim/__init__.py:15-25]()

## Global vs. Local Sparsity

SparseML supports both global and local sparsity application strategies:

- **Local Sparsity**: Each layer is pruned to the target sparsity level independently
- **Global Sparsity**: Sparsity is applied across all layers to achieve the target average sparsity with optimal weight selection

The `global_sparsity` parameter in mask creators controls this behavior, with global sparsity providing better optimization at the cost of uneven layer-wise sparsity distribution.

**Sources:** [src/sparseml/pytorch/optim/mask_creator_pruning.py:118-194](), [src/sparseml/pytorch/optim/mask_pruning.py:62-67]()

---

