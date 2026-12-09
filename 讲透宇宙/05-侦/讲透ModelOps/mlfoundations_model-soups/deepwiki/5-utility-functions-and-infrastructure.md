<!-- source: DeepWiki mcp.deepwiki.com · repo mlfoundations/model-soups · page 5 Utility Functions and Infrastructure · fetched 2026-11-28 -->

# Utility Functions and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils.py](utils.py)

</details>



This document covers the core utility functions and infrastructure components that support the model soups experiments. These utilities provide essential functionality for model wrapping, evaluation, and training across all model combination techniques in the repository.

The utilities documented here are foundational components used by the main pipeline (see [Core Pipeline](#2)), model combination techniques (see [Model Combination Techniques](#3)), and example scripts (see [Examples and Demonstrations](#6)). For specific dataset-related utilities, see [Dataset Classes and Implementations](#4.2).

## Overview

The utility infrastructure is primarily implemented in [utils.py:1-130]() and provides four main categories of functionality:

| Category | Primary Components | Purpose |
|----------|-------------------|---------|
| Model Infrastructure | `ModelWrapper`, `get_model_from_sd` | Standardized model interface and loading |
| Evaluation Framework | `test_model_on_dataset`, `maybe_dictionarize_batch` | Model evaluation across datasets |
| Learning Rate Scheduling | `cosine_lr`, `_warmup_lr`, `assign_learning_rate` | Training optimization support |
| Batch Processing | `maybe_dictionarize_batch` | Standardized data handling |

## Model Wrapper Infrastructure

The `ModelWrapper` class provides a standardized interface for CLIP-based models with custom classification heads, enabling consistent model handling across all experiments.

```mermaid
graph TB
    subgraph "ModelWrapper Architecture"
        BaseModel["base_model<br/>(CLIP encoder)"]
        Wrapper["ModelWrapper<br/>torch.nn.Module"]
        ClassHead["classification_head<br/>torch.nn.Linear"]
        Features["encoded features<br/>(feature_dim)"]
        Logits["classification logits<br/>(num_classes)"]
    end
    
    subgraph "Model Loading Pipeline"
        StateDict["model state_dict<br/>(from checkpoint)"]
        GetModelSD["get_model_from_sd()<br/>factory function"]
        DataParallel["torch.nn.DataParallel<br/>(multi-GPU wrapper)"]
    end
    
    subgraph "Key Features"
        Normalize["L2 normalization<br/>(optional)"]
        TransformerRemoval["transformer removal<br/>(vision-only)"]
        InitWeights["kaiming_uniform_<br/>initialization"]
    end
    
    BaseModel --> Wrapper
    Wrapper --> ClassHead
    BaseModel --> Features
    Features --> Normalize
    Features --> ClassHead
    ClassHead --> Logits
    
    StateDict --> GetModelSD
    GetModelSD --> Wrapper
    Wrapper --> DataParallel
    
    InitWeights --> ClassHead
    TransformerRemoval --> BaseModel
```

### ModelWrapper Implementation Details

The `ModelWrapper` class [utils.py:6-30]() serves as the primary interface between CLIP encoders and classification tasks:

**Constructor Parameters:**
- `model`: Base CLIP model (vision encoder only)
- `feature_dim`: Dimensionality of encoded features
- `num_classes`: Number of classification targets
- `normalize`: Whether to apply L2 normalization to features
- `initial_weights`: Optional pre-initialized classification weights

**Key Design Decisions:**
- **Transformer Removal**: [utils.py:20-21]() removes the language transformer to create a vision-only model
- **Weight Initialization**: Uses Kaiming uniform initialization [utils.py:14]() when no initial weights provided
- **Feature Normalization**: Optional L2 normalization [utils.py:25-26]() for improved training stability

Sources: [utils.py:6-30]()

## Evaluation Framework

The evaluation framework provides standardized model testing across all datasets used in the model soups experiments.

```mermaid
graph LR
    subgraph "Evaluation Pipeline"
        Model["model<br/>(wrapped)"]
        Dataset["dataset<br/>(with test_loader)"]
        TestFunction["test_model_on_dataset()"]
        BatchProcessor["maybe_dictionarize_batch()"]
        AccuracyCalc["accuracy calculation"]
        Results["top1 accuracy<br/>(float)"]
    end
    
    subgraph "Batch Processing"
        RawBatch["raw batch<br/>(tuple or dict)"]
        StandardBatch["standardized batch<br/>{'images', 'labels', 'metadata'}"]
        CUDATransfer["CUDA transfer<br/>inputs.cuda()"]
    end
    
    subgraph "Dataset-Specific Logic"
        ImageNet2p["ImageNet2p<br/>train_loader special case"]
        ProjectLogits["project_logits()<br/>dataset method"]
        ProjectLabels["project_labels()<br/>dataset method"]
        CustomAccuracy["dataset.accuracy()<br/>custom calculation"]
    end
    
    Model --> TestFunction
    Dataset --> TestFunction
    TestFunction --> BatchProcessor
    BatchProcessor --> RawBatch
    RawBatch --> StandardBatch
    StandardBatch --> CUDATransfer
    
    TestFunction --> ImageNet2p
    TestFunction --> ProjectLogits
    TestFunction --> ProjectLabels
    TestFunction --> CustomAccuracy
    TestFunction --> AccuracyCalc
    AccuracyCalc --> Results
```

### Evaluation Process Flow

The `test_model_on_dataset` function [utils.py:54-107]() implements a comprehensive evaluation pipeline:

**Batch Standardization:**
- `maybe_dictionarize_batch` [utils.py:43-51]() converts various batch formats to a standard dictionary structure
- Handles 2-element tuples (images, labels) and 3-element tuples (images, labels, metadata)

**Dataset-Specific Handling:**
- **ImageNet2p Special Case**: [utils.py:62-66]() uses train_loader instead of test_loader for consistency
- **Logit Projection**: [utils.py:78-80]() applies dataset-specific logit transformations via `project_logits`
- **Label Projection**: [utils.py:82-83]() handles label remapping through `project_labels`
- **Custom Accuracy**: [utils.py:89-92]() supports dataset-specific accuracy calculations

**Progress Monitoring:**
- Reports accuracy, data loading time, and batch processing time every 20 batches [utils.py:99-104]()
- Provides real-time feedback during long evaluation runs

Sources: [utils.py:54-107](), [utils.py:43-51]()

## Model Loading and Multi-GPU Support

The `get_model_from_sd` function provides a standardized approach to loading models from checkpoints with automatic multi-GPU support.

**Loading Process:**
1. **Dimension Extraction**: [utils.py:33-34]() extracts feature and class dimensions from state dict
2. **Model Creation**: [utils.py:35]() creates ModelWrapper with extracted dimensions
3. **Float Conversion**: [utils.py:36-37]() ensures all parameters are float32
4. **State Loading**: [utils.py:38]() loads the checkpoint state
5. **GPU Setup**: [utils.py:39-41]() moves to CUDA and wraps with DataParallel

**Multi-GPU Configuration:**
- Automatically detects available CUDA devices [utils.py:40]()
- Wraps model with `torch.nn.DataParallel` for distributed inference [utils.py:41]()

Sources: [utils.py:32-41]()

## Learning Rate Scheduling

The repository implements a cosine learning rate scheduler with linear warmup, supporting the fine-tuning experiments.

```mermaid
graph TB
    subgraph "Learning Rate Schedule Components"
        CosineLR["cosine_lr()<br/>main scheduler factory"]
        WarmupLR["_warmup_lr()<br/>linear warmup"]
        AssignLR["assign_learning_rate()<br/>parameter update"]
        LRFunction["_lr_adjuster()<br/>step function"]
    end
    
    subgraph "Schedule Phases"
        WarmupPhase["Warmup Phase<br/>step < warmup_length"]
        CosinePhase["Cosine Phase<br/>step >= warmup_length"]
        LinearIncrease["Linear increase<br/>0 to base_lr"]
        CosineDecay["Cosine decay<br/>base_lr to 0"]
    end
    
    subgraph "Optimizer Integration"
        Optimizer["optimizer<br/>(torch.optim)"]
        ParamGroups["param_groups<br/>(multiple learning rates)"]
        BaseLRs["base_lrs<br/>(per-group rates)"]
    end
    
    CosineLR --> LRFunction
    LRFunction --> WarmupLR
    LRFunction --> AssignLR
    WarmupLR --> LinearIncrease
    AssignLR --> CosineDecay
    
    LinearIncrease --> WarmupPhase
    CosineDecay --> CosinePhase
    
    Optimizer --> ParamGroups
    BaseLRs --> ParamGroups
    ParamGroups --> AssignLR
```

### Scheduler Implementation

**Cosine Learning Rate with Warmup:**
- `cosine_lr` [utils.py:116-129]() creates a learning rate adjustment function
- Supports multiple parameter groups with different base learning rates [utils.py:118-119]()
- Returns a closure that adjusts learning rates based on training step

**Warmup Phase:**
- `_warmup_lr` [utils.py:113-114]() implements linear warmup from 0 to base learning rate
- Duration controlled by `warmup_length` parameter
- Formula: `base_lr * (step + 1) / warmup_length`

**Cosine Decay Phase:**
- Implements standard cosine annealing: `0.5 * (1 + cos(π * e / es)) * base_lr` [utils.py:127]()
- Where `e = step - warmup_length` and `es = steps - warmup_length`

**Parameter Group Support:**
- `assign_learning_rate` [utils.py:110-111]() updates individual parameter group learning rates
- Enables different learning rates for different model components (e.g., backbone vs. classification head)

Sources: [utils.py:110-129]()

## Integration with Main Pipeline

The utility functions integrate seamlessly with the main model soups pipeline and related components:

**Model Management:**
- `get_model_from_sd` used by main.py for loading downloaded models
- `ModelWrapper` provides consistent interface for all model combination techniques

**Evaluation Integration:**
- `test_model_on_dataset` used for individual model evaluation, soup evaluation, and validation
- Supports all dataset types through flexible batch processing and projection methods

**Training Support:**
- `cosine_lr` scheduler used in fine-tuning examples and learned combination approaches
- Provides stable training dynamics for CLIP model adaptation

Sources: [utils.py:1-130]()

---

