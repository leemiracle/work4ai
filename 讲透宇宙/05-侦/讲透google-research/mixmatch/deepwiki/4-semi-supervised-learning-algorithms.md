<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/mixmatch · page 4 Semi-Supervised Learning Algorithms · fetched 2026-11-24 -->

# Semi-Supervised Learning Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ict.py](ict.py)
- [mean_teacher.py](mean_teacher.py)
- [mixmatch.py](mixmatch.py)

</details>



This document provides an overview of the semi-supervised learning algorithms implemented in the MixMatch repository. These algorithms leverage both labeled and unlabeled data to improve classification performance when labeled data is scarce.

The repository implements four main semi-supervised learning approaches: MixMatch, Mean Teacher, Interpolation Consistency Training (ICT), and Pi Model. Each algorithm extends the base `MultiModel` class from the core framework and follows similar architectural patterns while implementing different consistency regularization strategies.

For information about the core training framework shared by these algorithms, see [Core Framework](#3). For details about the data pipeline used by these algorithms, see [Data Pipeline](#3.1). For baseline supervised learning implementations, see [Fully Supervised Baselines](#5).

## Algorithm Architecture Overview

All semi-supervised learning algorithms in this repository follow a common architectural pattern based on consistency regularization and teacher-student models.

```mermaid
graph TD
    subgraph "Semi-Supervised Algorithm Pattern"
        A["`Input Data
        (x_in, y_in, l_in)`"] --> B["`Data Processing
        & Augmentation`"]
        B --> C["`Label Guessing/
        Teacher Predictions`"]
        C --> D["`Student Model
        Training`"]
        D --> E["`Consistency Loss
        Calculation`"]
        E --> F["`Combined Loss
        (Supervised + Consistency)`"]
        F --> G["`EMA Updates
        & Optimization`"]
    end
    
    subgraph "Shared Components"
        H["`models.MultiModel
        Base Class`"]
        I["`libml.data_pair.DATASETS
        Data Loading`"]
        J["`utils.model_vars()
        Parameter Management`"]
        K["`tf.train.ExponentialMovingAverage
        EMA Implementation`"]
    end
    
    A --> I
    D --> H
    G --> J
    G --> K
    
    subgraph "Algorithm Implementations"
        L["MixMatch"]
        M["MeanTeacher"] 
        N["ICT"]
        O["Pi Model"]
    end
    
    H --> L
    H --> M
    H --> N
    H --> O
```

**Sources:** [mixmatch.py:35-107](), [mean_teacher.py:33-80](), [ict.py:32-85]()

## Common Implementation Patterns

All algorithms share several key implementation patterns that provide consistency across the framework:

### Input Structure
Each algorithm uses standardized input placeholders:
- `x_in`: Labeled training data of shape `[batch_size] + [height, width, channels]`
- `y_in`: Unlabeled data with multiple augmentations of shape `[batch_size, nu] + [height, width, channels]`
- `l_in`: Integer labels for the labeled data of shape `[batch_size]`

### Training Components
All algorithms implement these standard components:

| Component | Purpose | Implementation Pattern |
|-----------|---------|------------------------|
| **EMA Teacher** | Maintains exponential moving average of model parameters | `tf.train.ExponentialMovingAverage(decay=ema)` |
| **Consistency Loss** | Enforces agreement between teacher and student predictions | MSE or L2 distance between softmax outputs |
| **Warmup Schedule** | Gradually increases consistency loss weight during training | `tf.clip_by_value(step / warmup_pos, 0, 1)` |
| **Weight Decay** | L2 regularization on model parameters | Applied to kernel weights in post-ops |
| **Batch Norm Updates** | Separate tuning operation for batch normalization | `tune_op` for fine-tuning scenarios |

**Sources:** [mixmatch.py:88-96](), [mean_teacher.py:49-69](), [ict.py:53-74]()

## Algorithm Comparison

The following table summarizes the key differences between the implemented algorithms:

| Algorithm | Consistency Method | Data Augmentation | Teacher Model | Key Innovation |
|-----------|-------------------|-------------------|---------------|----------------|
| **MixMatch** | Label guessing + MixUp | MixUp interpolation | Current model | Combines multiple techniques |
| **Mean Teacher** | Teacher-student consistency | Standard augmentation | EMA of student | Exponential moving average teacher |
| **ICT** | Interpolation consistency | MixUp + standard | EMA of student | Interpolation in hidden space |
| **Pi Model** | Temporal ensembling | Stochastic augmentation | Previous predictions | Prediction consistency over time |

**Sources:** [mixmatch.py:40-50](), [mean_teacher.py:52-56](), [ict.py:56-61]()

## Core Algorithm Components

### Label Guessing and Pseudo-Labeling

```mermaid
graph LR
    subgraph "Label Guessing Process"
        A["`Unlabeled Data
        y_in`"] --> B["`Multiple Augmentations
        tf.split(y, nu)`"]
        B --> C["`Model Predictions
        classifier(yi)`"]
        C --> D["`Average Predictions
        tf.reduce_mean(p_model_y)`"]
        D --> E["`Temperature Sharpening
        tf.pow(p_model_y, 1/T)`"]
        E --> F["`Pseudo Labels
        p_target`"]
    end
    
    subgraph "Implementation Details"
        G["`guess_label() method
        (MixMatch only)`"]
        H["`EMA teacher predictions
        (Mean Teacher, ICT)`"]
        I["`Direct model predictions
        (Pi Model)`"]
    end
    
    F --> G
    F --> H  
    F --> I
```

**Sources:** [mixmatch.py:40-50](), [mean_teacher.py:52-57](), [ict.py:56-58]()

### Consistency Regularization Framework

The consistency regularization mechanism varies across algorithms but follows a common pattern:

1. **Teacher Prediction Generation**: Each algorithm generates teacher predictions through different methods
2. **Student Prediction**: Student model processes augmented versions of the same data
3. **Consistency Loss**: Measures disagreement between teacher and student predictions
4. **Loss Combination**: Supervised loss (cross-entropy) combined with consistency loss

```mermaid
graph TD
    subgraph "Consistency Loss Calculation"
        A["`Teacher Predictions
        (Various Methods)`"] --> C["`MSE/L2 Distance
        tf.reduce_mean((teacher - student)²)`"]
        B["`Student Predictions
        classifier(augmented_data)`"] --> C
        C --> D["`Weighted Consistency Loss
        consistency_weight * loss_consistency`"]
        D --> E["`Combined Loss
        loss_xe + warmup * loss_consistency`"]
    end
    
    subgraph "Teacher Methods"
        F["`EMA Parameters
        (Mean Teacher, ICT)`"]
        G["`Label Guessing
        (MixMatch)`"] 
        H["`Temporal Averaging
        (Pi Model)`"]
    end
    
    F --> A
    G --> A
    H --> A
```

**Sources:** [mixmatch.py:81-94](), [mean_teacher.py:55-66](), [ict.py:58-71]()

## Training Loop Integration

All algorithms integrate with the core training framework through the `MultiModel` base class and implement the standard training interface:

### Model Instantiation Pattern
```python
# Common pattern across all algorithms
model = AlgorithmClass(
    train_dir_path,
    dataset,
    lr=learning_rate,
    wd=weight_decay,
    arch=architecture,
    batch=batch_size,
    nclass=num_classes,
    ema=ema_decay,
    # Algorithm-specific parameters
    **algorithm_kwargs
)
model.train(train_steps, report_interval)
```

### Return Interface
Each algorithm's `model()` method returns an `EasyDict` with standardized operations:
- `train_op`: Main training operation
- `tune_op`: Batch normalization tuning operation  
- `classify_op`: Classification with EMA parameters
- `classify_raw`: Classification without EMA (for debugging)
- Input placeholders: `x`, `y`, `label`

**Sources:** [mixmatch.py:104-107](), [mean_teacher.py:77-80](), [ict.py:82-85]()

---

