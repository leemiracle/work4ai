<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/mixmatch · page 5 Fully Supervised Baselines · fetched 2026-11-24 -->

# Fully Supervised Baselines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fully_supervised/fs_baseline.py](fully_supervised/fs_baseline.py)
- [fully_supervised/fs_mixup.py](fully_supervised/fs_mixup.py)
- [fully_supervised/lib/train.py](fully_supervised/lib/train.py)

</details>



This document covers the fully supervised learning implementations that serve as baseline comparisons for the semi-supervised learning algorithms in the MixMatch repository. These baselines provide supervised-only training using only labeled data, allowing for direct performance comparison with semi-supervised methods.

For information about the semi-supervised learning algorithms, see [Semi-Supervised Learning Algorithms](#4). For details about the core training framework that these baselines extend, see [Training Framework](#3.3).

## Architecture Overview

The fully supervised baseline system consists of three main components that work together to provide supervised learning capabilities:

```mermaid
graph TB
    subgraph "Fully Supervised System"
        CFS["ClassifyFullySupervised<br/>fully_supervised/lib/train.py"]
        FSB["FSBaseline<br/>fs_baseline.py"]
        FSM["FSMixup<br/>fs_mixup.py"]
    end
    
    subgraph "Core Framework"
        CS["ClassifySemi<br/>libml/train.py"]
        MM["MultiModel<br/>libml/models.py"]
        DATASETS["DATASETS<br/>fully_supervised/lib/data.py"]
    end
    
    subgraph "TensorFlow Components"
        ADAM["tf.train.AdamOptimizer"]
        CE["tf.nn.softmax_cross_entropy_with_logits_v2"]
        EMA["tf.train.ExponentialMovingAverage"]
    end
    
    CFS --> CS
    FSB --> CFS
    FSB --> MM
    FSM --> CFS
    FSM --> MM
    
    FSB --> DATASETS
    FSM --> DATASETS
    
    FSB --> ADAM
    FSB --> CE
    FSB --> EMA
    
    FSM --> ADAM
    FSM --> CE
    FSM --> EMA
```

**Training Framework Hierarchy**
- `ClassifyFullySupervised` extends the semi-supervised `ClassifySemi` framework
- `FSBaseline` implements standard supervised training with cross-entropy loss
- `FSMixup` adds Mixup data augmentation to supervised training

Sources: [fully_supervised/lib/train.py:25-77](), [fully_supervised/fs_baseline.py:33-70](), [fully_supervised/fs_mixup.py:33-81]()

## Training Framework

The `ClassifyFullySupervised` class provides the core training infrastructure for supervised learning by adapting the semi-supervised framework to use only labeled data.

### Training Process

```mermaid
flowchart TD
    START["Training Start"] --> BATCH["Load Labeled Batch<br/>dataset.train_labeled.batch()"]
    BATCH --> FEED["Feed Forward<br/>feed_dict={ops.x: image, ops.label: label}"]
    FEED --> STEP["Training Step<br/>train_session.run([train_op, update_step])"]
    STEP --> CHECK{"More Steps?<br/>step < train_nimg"}
    CHECK -->|Yes| BATCH
    CHECK -->|No| END["Training Complete"]
    
    subgraph "Monitoring"
        PROGRESS["Progress Tracking<br/>trange() with step counts"]
        CHECKPOINT["Checkpoint Saving<br/>MonitoredTrainingSession"]
        EVAL["Evaluation Cache<br/>cache_eval()"]
    end
    
    STEP --> PROGRESS
    START --> CHECKPOINT
    START --> EVAL
```

**Key Methods:**
- `train_step()` - Executes single training iteration with labeled data only
- `train()` - Main training loop with progress tracking and checkpointing
- `tune()` - Fine-tuning operation for batch normalization parameters

Sources: [fully_supervised/lib/train.py:29-77]()

### Session Management

The training framework uses TensorFlow's `MonitoredTrainingSession` for robust session management:

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `tf.train.Scaffold` | Checkpoint management | `max_to_keep=FLAGS.keep_ckpt` |
| `MonitoredTrainingSession` | Training session | `save_checkpoint_steps`, `save_summaries_steps` |
| `utils.get_config()` | GPU configuration | Memory growth and device placement |

Sources: [fully_supervised/lib/train.py:42-66]()

## Baseline Implementation

The `FSBaseline` class implements standard fully supervised training with cross-entropy loss and exponential moving averages.

### Model Architecture

```mermaid
graph LR
    subgraph "Input Processing"
        XIN["x_in<br/>tf.placeholder"]
        LIN["l_in<br/>tf.placeholder"] 
        ONEHOT["tf.one_hot<br/>Label Encoding"]
    end
    
    subgraph "Model Pipeline" 
        AUG["augment()<br/>Data Augmentation"]
        CLASS["classifier()<br/>Neural Network"]
        LOGITS["logits<br/>Raw Predictions"]
    end
    
    subgraph "Loss & Optimization"
        CE["Cross-Entropy Loss<br/>tf.nn.softmax_cross_entropy_with_logits_v2"]
        ADAM["Adam Optimizer<br/>tf.train.AdamOptimizer"]
        EMA["Exponential Moving Average<br/>tf.train.ExponentialMovingAverage"]
    end
    
    XIN --> AUG
    LIN --> ONEHOT
    ONEHOT --> AUG
    AUG --> CLASS
    CLASS --> LOGITS
    LOGITS --> CE
    CE --> ADAM
    ADAM --> EMA
```

**Training Components:**
- **Input**: Image placeholders with shape `[None, height, width, channels]`
- **Augmentation**: Applied via `self.augment()` method from `MultiModel`
- **Loss**: Standard cross-entropy with one-hot encoded labels
- **Optimization**: Adam optimizer with weight decay applied to kernel parameters
- **Regularization**: EMA for model parameters and batch normalization updates

Sources: [fully_supervised/fs_baseline.py:35-69]()

### Configuration Parameters

The baseline model accepts these key hyperparameters:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `wd` | 0.02 | Weight decay coefficient |
| `ema` | 0.999 | EMA decay rate for parameters |
| `smoothing` | 0.001 | Label smoothing factor |
| `lr` | 0.002 | Learning rate |
| `batch` | 64 | Batch size |
| `train_kimg` | 65536 | Training iterations (in thousands of images) |

Sources: [fully_supervised/fs_baseline.py:95-104]()

## Mixup Implementation  

The `FSMixup` class extends fully supervised training with Mixup data augmentation, which creates virtual training examples by linearly interpolating between pairs of examples and their labels.

### Mixup Augmentation

```mermaid
graph TB
    subgraph "Mixup Process"
        BETA["Beta Distribution<br/>tf.distributions.Beta(beta, beta)"]
        SAMPLE["Sample Mixing Coefficient<br/>mix = sample([batch_size, 1, 1, 1])"]
        MAXMIX["Ensure mix >= 0.5<br/>tf.maximum(mix, 1 - mix)"]
        
        subgraph "Data Mixing"
            XMIX["Image Mixing<br/>x * mix + x[::-1] * (1 - mix)"]
            LMIX["Label Mixing<br/>l * mix + l[::-1] * (1 - mix)"]
        end
    end
    
    BETA --> SAMPLE
    SAMPLE --> MAXMIX
    MAXMIX --> XMIX
    MAXMIX --> LMIX
```

**Mixup Algorithm:**
1. Sample mixing coefficient λ from `Beta(β, β)` distribution
2. Ensure λ ≥ 0.5 to maintain label consistency  
3. Create mixed images: `x_mixed = λ * x_i + (1-λ) * x_j`
4. Create mixed labels: `y_mixed = λ * y_i + (1-λ) * y_j`

Sources: [fully_supervised/fs_mixup.py:35-41]()

### Training Differences

The `FSMixup` implementation differs from `FSBaseline` in several ways:

| Aspect | FSBaseline | FSMixup |
|--------|------------|---------|
| Data Augmentation | Standard augmentation | Mixup + standard augmentation |
| Labels | One-hot encoded | Soft mixed labels |
| Loss Computation | Hard targets | Soft targets with mixed labels |
| Default Weight Decay | 0.02 | 0.002 |
| Beta Parameter | N/A | 0.5 (controls mixing strength) |

Sources: [fully_supervised/fs_mixup.py:43-81](), [fully_supervised/fs_baseline.py:35-69]()

## Integration with Framework

The fully supervised baselines integrate seamlessly with the broader MixMatch framework by inheriting from the same base classes and using the same data pipeline:

```mermaid
graph TB
    subgraph "Shared Infrastructure"
        DATA["Data Pipeline<br/>fully_supervised/lib/data.DATASETS"]
        MODELS["Model Architectures<br/>libml/models.MultiModel"] 
        UTILS["TensorFlow Utils<br/>libml/utils"]
        TRAIN["Training Base<br/>libml/train.ClassifySemi"]
    end
    
    subgraph "Fully Supervised Implementations"
        FS_TRAIN["ClassifyFullySupervised<br/>fully_supervised/lib/train.py"]
        FS_BASE["FSBaseline<br/>fs_baseline.py"]
        FS_MIX["FSMixup<br/>fs_mixup.py"]
    end
    
    subgraph "Semi-Supervised Algorithms"
        MIXMATCH["MixMatch<br/>mixmatch.py"]
        MEAN_TEACHER["Mean Teacher<br/>mean_teacher.py"]
    end
    
    TRAIN --> FS_TRAIN
    FS_TRAIN --> FS_BASE
    FS_TRAIN --> FS_MIX
    
    MODELS --> FS_BASE
    MODELS --> FS_MIX
    MODELS --> MIXMATCH
    MODELS --> MEAN_TEACHER
    
    DATA --> FS_BASE
    DATA --> FS_MIX
    
    UTILS --> FS_BASE
    UTILS --> FS_MIX
    UTILS --> MIXMATCH
    UTILS --> MEAN_TEACHER
```

This shared architecture allows for direct performance comparisons between supervised and semi-supervised methods using identical model architectures, data preprocessing, and evaluation procedures.

Sources: [fully_supervised/fs_baseline.py:24-28](), [fully_supervised/fs_mixup.py:23-28](), [fully_supervised/lib/train.py:19-20]()

---

