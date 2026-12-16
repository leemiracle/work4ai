<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/uda · page 5 Training Pipeline · fetched 2026-11-24 -->

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [image/main.py](image/main.py)
- [image/utils.py](image/utils.py)

</details>



This document provides a comprehensive explanation of the UDA (Unsupervised Data Augmentation) training pipeline, focusing on how the system trains models using both supervised and unsupervised learning components. The training pipeline is the core mechanism that enables UDA to leverage unlabeled data through consistency training to improve model performance.

For information about specific data loading processes, see [Data Loading](#5.1). For details about specific loss functions used in UDA, see [Loss Functions](#5.2).

## Training Pipeline Overview

The UDA training pipeline implements a semi-supervised learning approach that uses both labeled and unlabeled data. The key innovation is the consistency training component that forces the model to produce similar predictions for original and augmented versions of the same unlabeled examples.

```mermaid
flowchart TD
    subgraph "UDA Training Pipeline"
        A["Input Data"] --> B["Data Processing"]
        B --> C["Model_fn"]
        
        C --> D["Supervised Branch"]
        C --> E["Unsupervised Branch"]
        
        D --> F["Cross-Entropy Loss"]
        E --> G["Consistency Loss"]
        
        F --> H["Total Loss"]
        G --> |"unsup_coeff"| H
        
        H --> I["Optimizer"]
        I --> J["Training Op"]
        J --> K["EMA Update"]
        
        L["Training Signal Annealing (TSA)"] --> F
        M["Confidence Thresholding"] --> G
    end
```

Sources: [image/main.py:518-599]()

## Core Components

### Model Function

The model function (`get_model_fn`) is the heart of the training pipeline, defining how the model processes input data, computes losses, and updates parameters during training. It also handles evaluation logic.

```mermaid
flowchart LR
    A["model_fn"] --> B["Features, Labels, Mode, Params"]
    B --> C{"Mode?"}
    
    C -->|"TRAIN"| D["Training Logic"]
    C -->|"EVAL"| E["Evaluation Logic"]
    
    D --> F["build_model()"]
    F --> G["Calculate Losses"]
    G --> H["Apply Optimizer"]
    H --> I["Return TPUEstimatorSpec"]
    
    E --> J["build_model()"]
    J --> K["Calculate Metrics"]
    K --> L["Return TPUEstimatorSpec"]
```

Sources: [image/main.py:307-515]()

### Loss Calculation

UDA's loss function combines supervised and unsupervised components, with several techniques to improve training stability and effectiveness.

```mermaid
flowchart TD
    subgraph "Loss Calculation"
        A["sup_logits"] --> B["Cross-Entropy Loss"]
        C["sup_labels"] --> B
        
        D["ori_logits"] --> E["KL Divergence"]
        F["aug_logits"] --> E
        
        B --> |"TSA Applied"| G["avg_sup_loss"]
        E --> |"Confidence Thresholding"| H["avg_unsup_loss"]
        
        G --> I["total_loss"]
        H --> |"unsup_coeff"| I
        
        I --> |"Weight Decay"| J["Final Loss"]
    end
```

Sources: [image/main.py:334-390]()

## Training Process in Detail

### Supervised Learning Component

The supervised learning component uses labeled data to compute a standard cross-entropy loss, optionally with Training Signal Annealing (TSA) to gradually release the training signals.

```python
# Supervised loss calculation
sup_loss = tf.nn.sparse_softmax_cross_entropy_with_logits(
    labels=sup_labels,
    logits=sup_logits)

# Apply TSA if specified
if FLAGS.tsa:
    sup_loss, avg_sup_loss = anneal_sup_loss(sup_logits, sup_labels, sup_loss,
                                            global_step, metric_dict)
else:
    avg_sup_loss = tf.reduce_mean(sup_loss)
```

Sources: [image/main.py:334-344]()

### Unsupervised Learning Component

The unsupervised learning component computes a consistency loss between predictions on original and augmented versions of unlabeled examples.

```mermaid
flowchart TD
    A["Unlabeled Data"] --> B["Original Examples"]
    A --> C["Augmented Examples"]
    
    B --> D["Compute ori_logits"]
    C --> E["Compute aug_logits"]
    
    D --> F["KL Divergence Loss"]
    E --> F
    
    G["Confidence Threshold"] --> |"Optional"| F
    
    F --> H["avg_unsup_loss"]
```

Sources: [image/main.py:347-386]()

### Training Signal Annealing (TSA)

TSA is a technique to gradually release the training signals on labeled data as the model becomes more confident. This helps prevent the model from overfitting to the limited labeled data.

```python
def get_tsa_threshold(schedule, global_step, num_train_steps, start, end):
  step_ratio = tf.to_float(global_step) / tf.to_float(num_train_steps)
  if schedule == "linear_schedule":
    coeff = step_ratio
  elif schedule == "exp_schedule":
    scale = 5
    # [exp(-5), exp(0)] = [1e-2, 1]
    coeff = tf.exp((step_ratio - 1) * scale)
  elif schedule == "log_schedule":
    scale = 5
    # [1 - exp(0), 1 - exp(-5)] = [0, 0.99]
    coeff = 1 - tf.exp((-step_ratio) * scale)
  return coeff * (end - start) + start
```

Sources: [image/main.py:178-190]()

### Confidence Thresholding

Confidence thresholding filters out uncertain predictions on unlabeled data, focusing the unsupervised loss on high-confidence examples.

```python
if FLAGS.uda_confidence_thresh != -1:
    ori_prob = tf.nn.softmax(ori_logits, axis=-1)
    largest_prob = tf.reduce_max(ori_prob, axis=-1)
    loss_mask = tf.cast(tf.greater(
        largest_prob, FLAGS.uda_confidence_thresh), tf.float32)
    metric_dict["unsup/high_prob_ratio"] = tf.reduce_mean(loss_mask)
    loss_mask = tf.stop_gradient(loss_mask)
    aug_loss = aug_loss * loss_mask
    metric_dict["unsup/high_prob_loss"] = tf.reduce_mean(aug_loss)
```

Sources: [image/main.py:367-375]()

## Optimization Strategy

### Learning Rate Schedule

UDA uses a cosine learning rate schedule with optional warmup steps:

```mermaid
flowchart LR
    A["global_step"] --> B{"Warmup?"}
    
    B -->|"Yes (step < warmup_steps)"| C["Linear Warmup"]
    B -->|"No (step >= warmup_steps)"| D["Cosine Decay"]
    
    C --> E["learning_rate"]
    D --> E
    
    E --> F["MomentumOptimizer"]
```

Sources: [image/main.py:443-460]()

### Exponential Moving Average (EMA)

EMA maintains a moving average of model parameters to improve stability and generalization:

```python
if FLAGS.moving_average_decay > 0.:
    ema = tf.train.ExponentialMovingAverage(
        decay=FLAGS.moving_average_decay)
    ema_vars = utils.get_all_variable()
    
    # In training
    with tf.control_dependencies([train_op]):
        train_op = ema.apply(ema_vars)
    
    # In evaluation
    if FLAGS.moving_average_decay > 0:
        restore_vars_dict = ema.variables_to_restore(ema_vars)
        scaffold_fn = functools.partial(
            _scaffold_fn,
            restore_vars_dict=restore_vars_dict)
```

Sources: [image/main.py:401-412](), [image/main.py:471-473]()

## Model Selection and Configuration

UDA supports multiple model architectures for image classification tasks:

```mermaid
flowchart TD
    A["build_model()"] --> B{"model_name"}
    
    B -->|"wrn"| C["build_wrn_model()"]
    B -->|"pyramid_net"| D["build_shake_drop_model()"]
    B -->|"shake_shake"| E["build_shake_shake_model()"]
    
    C --> F["Return logits"]
    D --> F
    E --> F
```

Sources: [image/main.py:221-257](), [image/main.py:611-626]()

## Execution Flow

The main training loop orchestrates the entire training process:

```mermaid
flowchart TD
    A["main()"] --> B["Initialize hparams"]
    B --> C["train()"]
    
    C --> D["Create input_fn"]
    D --> E["Create model_fn"]
    E --> F["Create TPU estimator"]
    
    F --> G{"dev_size != -1?"}
    
    G -->|"Yes"| H["Alternate Training and Evaluation"]
    G -->|"No"| I{"do_train?"}
    
    I -->|"Yes"| J["estimator.train()"]
    I -->|"No"| K{"do_eval?"}
    
    K -->|"Yes"| L["estimator.evaluate()"]
    K -->|"No"| M["End"]
    
    J --> K
```

Sources: [image/main.py:518-599](), [image/main.py:602-628]()

## Hardware Support

The training pipeline supports both GPU and TPU execution:

| Hardware | Configuration                                      | Implementation Notes                              |
|----------|---------------------------------------------------|--------------------------------------------------|
| GPU      | `use_tpu=False`                                   | Uses `tf.train.LoggingTensorHook` for logging    |
| TPU      | `use_tpu=True`, requires TPU-specific parameters | Uses host_call for logging via Summary API       |

Sources: [image/main.py:44-62](), [image/main.py:486-511](), [image/utils.py:34-72]()

## Key Parameters

The training pipeline can be configured with numerous parameters to control the training process:

| Parameter Category  | Key Parameters                                   | Description                                             |
|---------------------|--------------------------------------------------|--------------------------------------------------------|
| UDA Configuration   | `sup_size`, `unsup_ratio`, `unsup_coeff`, `tsa`  | Controls supervised/unsupervised learning balance       |
| Model Selection     | `model_name`, `wrn_size`                         | Selects model architecture                              |
| Training Process    | `train_batch_size`, `train_steps`, `save_steps`  | Controls training loop execution                        |
| Optimization        | `learning_rate`, `weight_decay_rate`, `warmup_steps` | Controls optimizer behavior                         |
| Hardware            | `use_tpu`, `tpu`, `tpu_zone`, `master`           | Controls hardware execution environment                 |

Sources: [image/main.py:68-103](), [image/main.py:127-145](), [image/main.py:148-158](), [image/main.py:161-169]()

## Summary

The UDA training pipeline implements a semi-supervised learning approach that leverages both labeled and unlabeled data to improve model performance. The key components include:

1. Supervised loss using labeled data (with optional TSA)
2. Unsupervised loss that enforces consistency between predictions on original and augmented examples
3. Learning rate scheduling with warmup and cosine decay
4. Exponential Moving Average (EMA) of model parameters
5. Support for multiple model architectures 
6. Hardware flexibility with GPU/TPU support

These components work together to effectively leverage unlabeled data, making UDA a powerful semi-supervised learning method for image classification tasks.

Sources: [image/main.py:15-16](), [image/main.py:307-515](), [image/main.py:518-599]()

---

