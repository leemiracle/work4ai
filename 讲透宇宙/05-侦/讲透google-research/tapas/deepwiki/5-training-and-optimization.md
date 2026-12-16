<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/tapas · page 5 Training and Optimization · fetched 2026-11-24 -->

# Training and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tapas/experiments/tapas_classifier_experiment.py](tapas/experiments/tapas_classifier_experiment.py)
- [tapas/models/bert/optimization.py](tapas/models/bert/optimization.py)
- [tapas/utils/text_index.py](tapas/utils/text_index.py)
- [tapas/utils/text_index_test.py](tapas/utils/text_index_test.py)

</details>



This page provides a comprehensive overview of how models are trained and optimized in the TAPAS system. It covers the training pipeline, optimization techniques, hyperparameter configuration, and the multi-stage training approach used for TAPAS models. For specific details about pre-training, see [Pre-training Pipeline](#5.1). For information about intermediate pre-training for numerical reasoning, see [Intermediate Pre-training](#5.2). For fine-tuning processes, see [Fine-tuning Process](#5.3).

## Training Pipeline Overview

TAPAS employs a structured training pipeline that consists of multiple stages, from initial pre-training to task-specific fine-tuning. The training is managed through the experiment framework defined in `tapas_classifier_experiment.py`.

```mermaid
flowchart TB
    subgraph "Training Pipeline"
        direction TB
        config["TapasClassifierConfig\nConfiguration Setup"] --> train["train_input_fn\nTraining Data Preparation"]
        train --> estimator["tf_estimator.Estimator\nModel Training"]
        estimator --> eval["eval_input_fn\nModel Evaluation"]
        eval --> predict["predict_input_fn\nModel Prediction"]
        predict --> results["Result Analysis\nMetrics Calculation"]
    end

    subgraph "Training Stages"
        direction TB
        mlm["Masked LM Pretraining"] --> ip["Intermediate Pretraining"]
        ip --> ft["Task-Specific Fine-tuning"]
        ft --> sqa["SQA"]
        ft --> wtq["WTQ"]
        ft --> wikisql["WikiSQL"]
        ft --> tabfact["TabFact"]
    end

    config -.- mlm
    estimator -.- ft
```

Sources: [tapas/experiments/tapas_classifier_experiment.py:392-493]()

## Optimization Components

TAPAS implements several optimization techniques to improve training efficiency and model performance. The core components are detailed below.

### AdamWeightDecayOptimizer

The primary optimizer used in TAPAS is AdamWeightDecayOptimizer (AdamW), which extends the standard Adam optimizer with proper weight decay implementation. Unlike adding L2 regularization to the loss, AdamW applies weight decay directly to the parameters.

```mermaid
classDiagram
    class AdamWeightDecayOptimizer {
        +learning_rate
        +weight_decay_rate
        +beta_1
        +beta_2
        +epsilon
        +exclude_from_weight_decay
        +grad_clipping
        +apply_gradients()
        -_do_use_weight_decay()
        -_get_variable_name()
    }
    AdamWeightDecayOptimizer --|> tf.train.Optimizer
```

Key features:
- Applies weight decay directly to parameters (not through loss)
- Excludes certain parameters from weight decay (LayerNorm, biases)
- Optional gradient clipping

Sources: [tapas/models/bert/optimization.py:185-278]()

### Gradient Accumulation

For training with larger effective batch sizes, TAPAS implements gradient accumulation, which accumulates gradients over multiple mini-batches before applying them.

```mermaid
classDiagram
    class GradientAccumulationOptimizer {
        +steps
        +grad_clipping
        +apply_gradients()
        -_get_variable_name()
    }
    GradientAccumulationOptimizer --|> tf.train.Optimizer
```

Key features:
- Accumulates gradients over a specified number of steps
- Applies accumulated gradients periodically
- Supports gradient clipping scaled by accumulation steps

Sources: [tapas/models/bert/optimization.py:109-182]()

### Learning Rate Schedule

TAPAS uses a polynomial decay learning rate schedule with linear warmup to improve training stability and performance.

```mermaid
flowchart LR
    init["Initial Learning Rate"] --> warmup["Linear Warmup\n(num_warmup_steps)"]
    warmup --> decay["Polynomial Decay\n(power=poly_power)"]
    decay --> end["End Learning Rate = 0"]

    subgraph "create_optimizer"
        direction TB
        lr["Learning Rate Calculation"] --> opt["Optimizer Creation"]
        opt --> gradAccum["Gradient Accumulation\n(Optional)"]
        gradAccum --> tpu["TPU Optimization\n(if use_tpu=True)"]
        tpu --> gradClip["Global Gradient Clipping\n(clip_norm=1.0)"]
        gradClip --> train["Return train_op"]
    end
```

Key features:
- Linear warmup for a specified number of steps
- Polynomial decay to zero after warmup
- Support for delayed warmup start

Sources: [tapas/models/bert/optimization.py:22-106]()

## Training Configuration

TAPAS provides extensive configuration options to customize the training process for different tasks and datasets. These configurations are managed through the `TapasClassifierConfig` class.

### Key Hyperparameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `learning_rate` | Base learning rate | From flags |
| `num_train_steps` | Total number of training steps | From experiment_utils |
| `num_warmup_steps` | Steps for learning rate warmup | From experiment_utils |
| `grad_clipping` | Maximum gradient value if clipping enabled | From flags |
| `weight_decay_rate` | Weight decay rate for AdamW | 0.01 |
| `cell_select_pref` | Preference for cell selection in ambiguous cases | 0.5 |
| `positive_weight` | Weight for positive labels | 10.0 |
| `temperature` | Scaling factor for cell logits | 1.0 |
| `gradient_accumulation_steps` | Steps to accumulate gradients | 1 |

Sources: [tapas/experiments/tapas_classifier_experiment.py:396-455]()

### Training Flags

TAPAS provides numerous flags to customize the training process. The most important ones include:

| Flag | Description |
|------|-------------|
| `do_train` | Whether to run training |
| `do_eval` | Whether to run evaluation |
| `do_predict` | Whether to run prediction |
| `init_checkpoint` | Initial checkpoint for fine-tuning |
| `input_file_train` | Training data files |
| `input_file_eval` | Evaluation data files |
| `learning_rate` | Initial learning rate |
| `num_train_steps` | Number of training steps |
| `train_batch_size` | Batch size for training |
| `gradient_accumulation_steps` | Steps for gradient accumulation |

Sources: [tapas/experiments/tapas_classifier_experiment.py:96-106](), [tapas/experiments/tapas_classifier_experiment.py:62-64]()

## Multi-Stage Training Approach

TAPAS uses a multi-stage approach to training, starting with general pre-training and progressively focusing on specific tasks.

```mermaid
flowchart LR
    subgraph "Training Stages"
        direction TB
        bert["BERT Initialization"] --> mlm["Masked LM Pretraining"]
        mlm --> ip["Intermediate Pretraining"]
        ip --> ft["Task-Specific Fine-tuning"]
    end

    subgraph "Optimizer Configuration"
        direction TB
        lr["Learning Rate Schedule"] --> warmup["Warmup Steps"]
        warmup --> adamw["AdamW Optimizer"]
        adamw --> gradAccum["Gradient Accumulation"]
    end

    subgraph "Task Examples"
        direction TB
        sqa["SQA"]
        wtq["WTQ"]
        wikisql["WikiSQL"]
        tabfact["TabFact"]
    end

    ft --> sqa
    ft --> wtq
    ft --> wikisql
    ft --> tabfact
    
    adamw --> ft
```

### Pre-training

Initial pre-training uses the Masked Language Modeling (MLM) objective on a large corpus of tables and text to learn general representations of tabular data.

### Intermediate Pre-training

For tasks requiring numerical reasoning, an intermediate pre-training stage focuses on numerical operations using synthetic data. This stage helps the model learn to perform operations like counting, comparison, and arithmetic.

### Fine-tuning

The final stage fine-tunes the model for specific downstream tasks:
- Sequential Question Answering (SQA)
- WikiTableQuestions (WTQ)
- WikiSQL
- TabFact

Fine-tuning typically uses task-specific loss functions:
- Cell selection loss for identifying relevant cells
- Aggregation loss for choosing aggregation operations
- Answer loss for supervising with the correct answer value
- Classification loss for tasks like TabFact

Sources: [tapas/experiments/tapas_classifier_experiment.py:469-493]()

## Implementation Details

### Optimizer Creation

The optimizer is created in the `create_optimizer` function, which sets up:
1. Learning rate schedule with warmup
2. AdamW optimizer with weight decay
3. Optional gradient accumulation
4. TPU optimization if needed
5. Global gradient clipping

```mermaid
classDiagram
    class create_optimizer {
        +loss
        +init_lr
        +num_train_steps
        +num_warmup_steps
        +use_tpu
        +optimizer
        +poly_power
        +start_warmup_step
        +gradient_accumulation_steps
        +grad_clipping
    }
    
    class AdamWeightDecayOptimizer {
        +learning_rate
        +weight_decay_rate
        +beta_1
        +beta_2
        +epsilon
        +exclude_from_weight_decay
        +grad_clipping
    }
    
    class GradientAccumulationOptimizer {
        +steps
        +grad_clipping
    }
    
    create_optimizer --> AdamWeightDecayOptimizer: creates
    create_optimizer --> GradientAccumulationOptimizer: creates if steps > 1
```

Sources: [tapas/models/bert/optimization.py:22-106]()

### Training Loop Implementation

The training loop is implemented in the `tapas_classifier_experiment.py` file. Key components:

1. Model configuration through `TapasClassifierConfig`
2. Building the model function with `model_fn_builder`
3. Creating the estimator with `build_estimator`
4. Preparing training data with `train_input_fn`
5. Running training with `estimator.train`
6. Evaluation with `estimator.evaluate`
7. Prediction with `estimator.predict`

The training is managed by TensorFlow's Estimator API, which handles the training loop, checkpoint saving, and evaluation.

Sources: [tapas/experiments/tapas_classifier_experiment.py:392-493]()

## Best Practices for Training TAPAS Models

1. **Initialization**: Initialize from pre-trained checkpoints when possible
   ```python
   flags.DEFINE_string("init_checkpoint", None, "Initial checkpoint (usually from a pre-trained BERT model).")
   ```

2. **Learning Rate**: Use a learning rate of 5e-5 to 3e-5 for fine-tuning with appropriate warmup
   ```python
   flags.DEFINE_float("learning_rate", 5e-5, "The initial learning rate for Adam.")
   flags.DEFINE_float("warmup_ratio", 0.1, "Warmup ratio for learning rate schedule.")
   ```

3. **Batch Size**: Use the largest batch size that fits in memory or use gradient accumulation
   ```python
   flags.DEFINE_integer("train_batch_size", 32, "Total batch size for training.")
   flags.DEFINE_integer("gradient_accumulation_steps", 1, "Steps to accumulate gradients.")
   ```

4. **Cell Selection**: Adjust `positive_weight` and `cell_classification_threshold` for best performance
   ```python
   flags.DEFINE_float("positive_weight", 10.0, "Weight for positive labels.")
   flags.DEFINE_float("cell_classification_threshold", 0.5, "Threshold for selecting cells when predicting.")
   ```

5. **Aggregation**: Use `aggregation_loss_importance` to balance between cell selection and aggregation
   ```python
   flags.DEFINE_float("aggregation_loss_importance", 1.0, "Weight for aggregation loss.")
   ```

Sources: [tapas/experiments/tapas_classifier_experiment.py:88-167]()

---

