<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/noisystudent · page 6 Core Components · fetched 2026-11-24 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.py](main.py)
- [utils.py](utils.py)

</details>



This page provides technical documentation of the main Python modules that implement the Noisy Student Training pipeline. These core components handle training execution, model building, data processing, prediction, and filtering operations.

For detailed information about specific components, see:
- Training engine implementation: [Training Engine (main.py)](#6.1)
- Utility functions and helpers: [Utilities Module](#6.2)
- Data loading and preprocessing: [Data Input Pipeline](#6.3)
- Prediction and filtering systems: [Prediction and Filtering Systems](#6.4)
- EfficientNet model architecture: [EfficientNet Architecture](#7)

## Component Organization

The codebase is organized into specialized modules, each responsible for a distinct aspect of the Noisy Student Training workflow:

| Module | Primary Responsibility | Key Classes/Functions |
|--------|----------------------|----------------------|
| `main.py` | Training orchestration, model execution | `model_fn`, `main` |
| `utils.py` | Learning rate scheduling, optimization, TPU utilities | `build_learning_rate`, `build_optimizer`, `TpuBatchNormalization` |
| `data_input.py` | TFRecord data loading and batching | `DataInput` |
| `preprocessing.py` | Image augmentation (RandAugment) | Augmentation functions |
| `efficientnet_builder.py` | Model configuration and scaling | `build_model`, `efficientnet_params` |
| `efficientnet_model.py` | EfficientNet architecture implementation | `MBConvBlock` |
| `predict_label.py` | Distributed prediction on unlabeled data | `run_prediction` |
| `filter_unlabel.py` | Confidence-based filtering and balancing | Filtering logic |
| `task_info.py` | Dataset-specific configurations | `get_num_train_images`, `get_mean_std` |

Sources: [main.py:1-815](), [utils.py:1-481]()

## System Architecture

The following diagram illustrates how core components interact during the three primary execution modes:

```mermaid
graph TB
    subgraph "Entry Point"
        MAIN_FUNC["main()<br/>(main.py:679-809)"]
    end
    
    subgraph "Execution Modes"
        TRAIN_MODE["mode='train'<br/>Training Loop"]
        EVAL_MODE["mode='eval'<br/>Evaluation"]
        PREDICT_MODE["mode='predict'<br/>Prediction"]
    end
    
    subgraph "Core Infrastructure"
        MODEL_FN["model_fn()<br/>(main.py:307-669)"]
        TPU_EST["TPUEstimator<br/>(main.py:747-754)"]
        RUN_CONFIG["RunConfig<br/>(main.py:731-742)"]
    end
    
    subgraph "Model Components"
        BUILD_MODEL["build_model()<br/>(main.py:390-417)"]
        EFFNET_BUILDER["efficientnet_builder<br/>build_model()"]
        EFFNET_MODEL["efficientnet_model<br/>MBConvBlock"]
    end
    
    subgraph "Data Pipeline"
        DATA_INPUT["DataInput<br/>(data_input.py)"]
        PREPROCESSING["preprocessing.py<br/>RandAugment"]
    end
    
    subgraph "Utilities"
        BUILD_LR["build_learning_rate()<br/>(utils.py:39-74)"]
        BUILD_OPT["build_optimizer()<br/>(utils.py:77-97)"]
        TPU_BN["TpuBatchNormalization<br/>(utils.py:100-154)"]
        INIT_CKPT["init_from_ckpt()<br/>(utils.py:363-389)"]
    end
    
    subgraph "Prediction & Filtering"
        PREDICT_LABEL["predict_label.py<br/>run_prediction()"]
        FILTER_UNLABEL["filter_unlabel.py<br/>Filtering logic"]
    end
    
    MAIN_FUNC --> TRAIN_MODE
    MAIN_FUNC --> EVAL_MODE
    MAIN_FUNC --> PREDICT_MODE
    
    TRAIN_MODE --> TPU_EST
    EVAL_MODE --> TPU_EST
    PREDICT_MODE --> PREDICT_LABEL
    
    TPU_EST --> MODEL_FN
    TPU_EST --> DATA_INPUT
    TPU_EST --> RUN_CONFIG
    
    MODEL_FN --> BUILD_MODEL
    MODEL_FN --> BUILD_LR
    MODEL_FN --> BUILD_OPT
    
    BUILD_MODEL --> EFFNET_BUILDER
    EFFNET_BUILDER --> EFFNET_MODEL
    EFFNET_BUILDER --> TPU_BN
    
    DATA_INPUT --> PREPROCESSING
    
    MODEL_FN --> INIT_CKPT
    
    PREDICT_LABEL --> MODEL_FN
    FILTER_UNLABEL -.->|"Processes output from"| PREDICT_LABEL
```

Sources: [main.py:679-815](), [main.py:307-669]()

## Execution Flow by Mode

### Training Mode Flow

```mermaid
graph LR
    subgraph "main.py Training Flow"
        MAIN["main()"]
        DATA_TRAIN["DataInput<br/>is_training=True"]
        EST_TRAIN["est.train()"]
        MODEL_FN_TRAIN["model_fn()<br/>mode=TRAIN"]
        BUILD_MODEL_TRAIN["build_model()"]
        LOSS_CALC["Loss Calculation<br/>(main.py:500-557)"]
        OPTIMIZER["optimizer.minimize()<br/>(main.py:604)"]
        EMA["ExponentialMovingAverage<br/>(main.py:606-608)"]
    end
    
    MAIN --> DATA_TRAIN
    MAIN --> EST_TRAIN
    EST_TRAIN --> MODEL_FN_TRAIN
    MODEL_FN_TRAIN --> BUILD_MODEL_TRAIN
    MODEL_FN_TRAIN --> LOSS_CALC
    LOSS_CALC --> OPTIMIZER
    OPTIMIZER --> EMA
```

Sources: [main.py:782-786](), [main.py:562-608]()

### Evaluation Mode Flow

```mermaid
graph LR
    subgraph "main.py Evaluation Flow"
        MAIN_EVAL["main()"]
        DATA_EVAL["DataInput<br/>is_training=False"]
        EST_EVAL["est.evaluate()"]
        MODEL_FN_EVAL["model_fn()<br/>mode=EVAL"]
        BUILD_MODEL_EVAL["build_model()"]
        METRIC_FN["metric_fn()<br/>(main.py:626-656)"]
        RESTORE_EMA["Restore EMA vars<br/>(main.py:618-619)"]
    end
    
    MAIN_EVAL --> DATA_EVAL
    MAIN_EVAL --> EST_EVAL
    EST_EVAL --> MODEL_FN_EVAL
    MODEL_FN_EVAL --> RESTORE_EMA
    MODEL_FN_EVAL --> BUILD_MODEL_EVAL
    MODEL_FN_EVAL --> METRIC_FN
```

Sources: [main.py:787-805](), [main.py:622-658]()

### Prediction Mode Flow

```mermaid
graph LR
    subgraph "main.py Prediction Flow"
        MAIN_PRED["main()"]
        PREDICT_LABEL_RUN["predict_label.run_prediction()<br/>(main.py:807)"]
        MODEL_FN_PRED["model_fn()<br/>mode=PREDICT"]
        BUILD_MODEL_PRED["build_model()"]
        PREDICTIONS["predictions dict<br/>classes, probabilities<br/>(main.py:460-463)"]
        RESTORE_EMA_PRED["Restore EMA vars<br/>(main.py:452-458)"]
    end
    
    MAIN_PRED --> PREDICT_LABEL_RUN
    PREDICT_LABEL_RUN --> MODEL_FN_PRED
    MODEL_FN_PRED --> RESTORE_EMA_PRED
    MODEL_FN_PRED --> BUILD_MODEL_PRED
    MODEL_FN_PRED --> PREDICTIONS
```

Sources: [main.py:806-807](), [main.py:451-470]()

## Component Responsibilities

### main.py - Training Engine

The central orchestration module that implements the TPUEstimator-based training pipeline.

**Key Functions:**
- `model_fn(features, mode, params)` [main.py:307-669]() - Core model function implementing forward pass, loss calculation, and training operations
- `main(unused_argv)` [main.py:679-814]() - Entry point that configures TPUEstimator and executes the selected mode
- `cross_entropy(target_prob, logits, return_mean)` [main.py:300-304]() - Custom cross-entropy loss for soft labels
- `build_model(scope, reuse, model_name, ...)` [main.py:390-417]() - Constructs EfficientNet model with specified configuration

**Responsibilities:**
- TPUEstimator configuration and initialization
- Model building and variable scoping (student and teacher models)
- Loss computation for labeled and pseudo-labeled data
- Optimizer setup and training operation creation
- Checkpoint restoration and exponential moving average handling
- Mode-specific execution logic (train/eval/predict)

Sources: [main.py:307-669](), [main.py:679-814]()

### utils.py - Utility Functions

Provides essential utility functions for training configuration and TPU optimization.

**Key Classes and Functions:**
- `build_learning_rate(...)` [utils.py:39-74]() - Constructs learning rate schedules (exponential, cosine, constant) with warmup
- `build_optimizer(learning_rate, optimizer_name, ...)` [utils.py:77-97]() - Creates optimizer instances (SGD, Momentum, RMSProp)
- `TpuBatchNormalization` [utils.py:100-154]() - Custom batch normalization with cross-replica averaging for TPU
- `init_from_ckpt(scaffold_fn)` [utils.py:363-389]() - Initializes model from teacher/student checkpoint
- `get_assignment_map_from_checkpoint(...)` [utils.py:292-324]() - Maps variables to checkpoint for restoration
- `construct_scalar_host_call(metric_dict)` [utils.py:327-349]() - Creates host call for TensorBoard logging

**Responsibilities:**
- Learning rate scheduling with warmup and decay
- Optimizer instantiation and configuration
- TPU-specific batch normalization with cross-replica statistics
- Checkpoint loading and variable mapping
- TensorBoard scalar logging infrastructure

Sources: [utils.py:39-97](), [utils.py:100-154](), [utils.py:363-389]()

### data_input.py - Data Pipeline

Implements the TFRecord-based data input pipeline with preprocessing and augmentation.

**Key Classes:**
- `DataInput` - Main class managing data loading, preprocessing, and batching

**Responsibilities:**
- TFRecord parsing and decoding
- Image preprocessing (normalization, resizing)
- Data augmentation (RandAugment, flipping, cropping)
- Batch construction for labeled and unlabeled data
- Train/eval data splitting
- TPU input transposition optimization

Sources: Referenced in [main.py:763-769](), [main.py:790-797]()

### efficientnet_builder.py & efficientnet_model.py - Model Architecture

Implements the EfficientNet architecture with compound scaling.

**Key Functions:**
- `efficientnet_builder.build_model(...)` - Constructs EfficientNet from configuration
- `efficientnet_builder.efficientnet_params(model_name)` - Returns scaling parameters for model variants
- `efficientnet_model.MBConvBlock` - Mobile Inverted Residual Bottleneck block implementation

**Responsibilities:**
- Model configuration lookup (B0-B7, L2 variants)
- Compound scaling of width, depth, and resolution
- MBConv block construction with SE modules
- Stochastic depth and dropout integration
- Global parameter management

Sources: Referenced in [main.py:406-414](), [main.py:700-701]()

### predict_label.py - Prediction System

Handles distributed prediction on unlabeled data.

**Key Functions:**
- `run_prediction(est)` - Executes prediction across data shards

**Responsibilities:**
- Distributed prediction execution
- Output formatting (class predictions and probabilities)
- TFRecord writing for predictions
- Shard-based parallelization

Sources: Referenced in [main.py:807]()

### filter_unlabel.py - Filtering System

Filters pseudo-labeled data based on confidence thresholds and class balance.

**Responsibilities:**
- Confidence threshold calculation
- Per-class sample balancing
- Two-phase filtering (statistics collection, then filtering)
- Master-worker coordination for threshold computation
- Filtered dataset generation

Sources: Referenced in high-level diagrams

## Data Flow Through Components

```mermaid
graph TD
    subgraph "Data Loading"
        TFRECORD["TFRecord Files"]
        DATA_INPUT_CLASS["DataInput.input_fn()<br/>data_input.py"]
        PARSE["TFRecord Parsing"]
    end
    
    subgraph "Preprocessing"
        PREPROC["preprocessing.py<br/>RandAugment"]
        NORMALIZE["Image Normalization<br/>(main.py:334-343)"]
        TRANSPOSE["TPU Transpose<br/>(main.py:330-331)"]
    end
    
    subgraph "Model Processing"
        MODEL_FN_DATA["model_fn()"]
        BUILD_MODEL_DATA["build_model()"]
        EFFNET["EfficientNet Forward Pass"]
        LOGITS["Logits Output"]
    end
    
    subgraph "Loss & Training"
        LAB_LOSS["Labeled Loss<br/>(main.py:502-515)"]
        UNL_LOSS["Unlabeled Loss<br/>(main.py:517-543)"]
        TOTAL_LOSS["Total Loss<br/>(main.py:547-557)"]
        TRAIN_OP["Training Operation<br/>(main.py:604)"]
    end
    
    TFRECORD --> DATA_INPUT_CLASS
    DATA_INPUT_CLASS --> PARSE
    PARSE --> PREPROC
    PREPROC --> NORMALIZE
    NORMALIZE --> TRANSPOSE
    TRANSPOSE --> MODEL_FN_DATA
    MODEL_FN_DATA --> BUILD_MODEL_DATA
    BUILD_MODEL_DATA --> EFFNET
    EFFNET --> LOGITS
    LOGITS --> LAB_LOSS
    LOGITS --> UNL_LOSS
    LAB_LOSS --> TOTAL_LOSS
    UNL_LOSS --> TOTAL_LOSS
    TOTAL_LOSS --> TRAIN_OP
```

Sources: [main.py:321-343](), [main.py:502-557](), [main.py:763-769]()

## Teacher-Student Model Construction

The system supports simultaneous construction of student and teacher models for online pseudo-label generation:

```mermaid
graph TB
    subgraph "Student Model Path"
        STUDENT_IMAGE["features['image']"]
        STUDENT_PREPROC["preprocess_image()<br/>(main.py:321-332)"]
        STUDENT_NORMALIZE["normalize_image()<br/>(main.py:334-343)"]
        STUDENT_BUILD["build_model()<br/>scope=FLAGS.model_name"]
        STUDENT_LOGITS["Student Logits"]
    end
    
    subgraph "Teacher Model Path (Optional)"
        TEACHER_IMAGE["features['teacher_image']"]
        TEACHER_PREPROC["preprocess_image()"]
        TEACHER_NORMALIZE["normalize_image()"]
        TEACHER_BUILD["build_model()<br/>scope='teacher_model'<br/>model_name=FLAGS.teacher_model_name<br/>is_training=False<br/>is_teacher=True"]
        TEACHER_LOGITS["Teacher Logits<br/>(stop_gradient)"]
        TEACHER_PROB["Teacher Probabilities<br/>or Hard Labels"]
    end
    
    subgraph "Loss Computation"
        STUDENT_LOSS["Student trains on<br/>teacher predictions"]
    end
    
    STUDENT_IMAGE --> STUDENT_PREPROC
    STUDENT_PREPROC --> STUDENT_NORMALIZE
    STUDENT_NORMALIZE --> STUDENT_BUILD
    STUDENT_BUILD --> STUDENT_LOGITS
    
    TEACHER_IMAGE --> TEACHER_PREPROC
    TEACHER_PREPROC --> TEACHER_NORMALIZE
    TEACHER_NORMALIZE --> TEACHER_BUILD
    TEACHER_BUILD --> TEACHER_LOGITS
    TEACHER_LOGITS --> TEACHER_PROB
    
    TEACHER_PROB --> STUDENT_LOSS
    STUDENT_LOGITS --> STUDENT_LOSS
```

Sources: [main.py:426-449](), [main.py:517-543]()

## Configuration and Initialization

### Flag-Based Configuration

The system uses extensive command-line flags for configuration:

| Flag Category | Example Flags | Purpose |
|--------------|---------------|---------|
| Model | `--model_name`, `--dropout_rate`, `--stochastic_depth_rate` | Model architecture selection |
| Training | `--train_batch_size`, `--base_learning_rate`, `--train_steps` | Training hyperparameters |
| Data | `--label_data_dir`, `--unlabel_data_dir`, `--unlabel_ratio` | Data source configuration |
| Teacher | `--teacher_model_name`, `--teacher_model_path`, `--teacher_softmax_temp` | Teacher model setup |
| TPU | `--use_tpu`, `--tpu`, `--num_tpu_cores` | TPU configuration |
| Augmentation | `--augment_name`, `--randaug_mag`, `--randaug_layer` | Augmentation settings |

Sources: [main.py:40-292]()

### Checkpoint Initialization

The checkpoint initialization logic supports two scenarios:

1. **Teacher Model Initialization** [main.py:613-614](): When `FLAGS.teacher_model_name` is set, loads teacher model weights from `FLAGS.teacher_model_path`
2. **Student Model Initialization** [main.py:613-614](): When `FLAGS.init_model` is set, loads student model weights from `FLAGS.init_model_path`

The initialization uses exponential moving average (EMA) variables when available [utils.py:363-389]().

Sources: [main.py:613-614](), [utils.py:363-389]()

## TPU-Specific Optimizations

### Cross-Replica Batch Normalization

```mermaid
graph LR
    subgraph "TpuBatchNormalization"
        SHARD_STATS["Per-Shard Statistics<br/>mean, variance"]
        CROSS_REPLICA["cross_replica_sum()<br/>(utils.py:121-126)"]
        GLOBAL_STATS["Global Statistics<br/>averaged across replicas"]
        BN_APPLY["Apply Normalization"]
    end
    
    SHARD_STATS --> CROSS_REPLICA
    CROSS_REPLICA --> GLOBAL_STATS
    GLOBAL_STATS --> BN_APPLY
```

The `TpuBatchNormalization` class [utils.py:100-154]() overrides the `_moments` method to compute statistics across TPU replicas:

- Computes per-shard mean and variance
- Uses `tf.tpu.cross_replica_sum` for aggregation
- Supports group-based normalization via `num_shards_per_group`
- Applies variance formula: Var[X] = E[X²] - E[X]²

Sources: [utils.py:100-154]()

### bfloat16 Precision

When `FLAGS.use_bfloat16=True`, the model uses bfloat16 precision for activations to reduce memory usage and improve TPU performance [main.py:419-423]():

```python
if params['use_bfloat16']:
    with tf.tpu.bfloat16_scope():
        logits = tf.cast(build_model(), tf.float32)
```

Sources: [main.py:419-423](), [main.py:169-171]()

### Input Transposition

TPU double transpose optimization is enabled via `FLAGS.transpose_input` [main.py:330-331]():

```python
if FLAGS.transpose_input and mode == tf.estimator.ModeKeys.TRAIN:
    image = tf.transpose(image, [3, 0, 1, 2])  # HWCN to NHWC
```

This optimization reduces memory access overhead on TPU by changing the data layout.

Sources: [main.py:330-331](), [main.py:165-166]()

## Loss Computation Strategy

The loss computation handles both labeled and pseudo-labeled data:

### Labeled Data Loss

```python
# One-hot encoding
one_hot_labels = tf.one_hot(lab_labels, FLAGS.num_label_classes)

# Softmax cross-entropy with label smoothing
lab_loss = tf.losses.softmax_cross_entropy(
    logits=lab_logits,
    onehot_labels=one_hot_labels,
    label_smoothing=FLAGS.label_smoothing,
    reduction=tf.losses.Reduction.NONE)
```

Sources: [main.py:501-515]()

### Unlabeled Data Loss

Supports two modes:

**Hard Labels** (`teacher_softmax_temp == -1`):
```python
one_hot_labels = tf.one_hot(unl_labels, FLAGS.num_label_classes)
unl_loss = tf.losses.softmax_cross_entropy(
    logits=unl_logits,
    onehot_labels=one_hot_labels,
    label_smoothing=FLAGS.label_smoothing)
```

**Soft Labels** (temperature-scaled):
```python
unl_teacher_prob = scaled_prob / tf.reduce_sum(scaled_prob, axis=-1, keepdims=True)
unl_loss = cross_entropy(unl_teacher_prob, unl_logits, return_mean=True)
```

Sources: [main.py:517-543]()

### Combined Loss

```python
real_lab_bsz = tf.to_float(lab_bsz) * FLAGS.label_data_sample_prob
real_unl_bsz = batch_size * FLAGS.label_data_sample_prob * FLAGS.unlabel_ratio
data_loss = lab_loss * real_lab_bsz + unl_loss * real_unl_bsz
data_loss = data_loss / real_lab_bsz

# Add L2 weight decay
loss = data_loss + FLAGS.weight_decay * tf.add_n(
    [tf.nn.l2_loss(v) for v in tf.trainable_variables()
     if 'batch_normalization' not in v.name])
```

Sources: [main.py:547-557]()

## Summary

The core components form a modular pipeline where:

1. **main.py** orchestrates execution via TPUEstimator
2. **utils.py** provides training utilities (learning rate, optimizer, TPU batch norm)
3. **data_input.py** handles data loading and preprocessing
4. **efficientnet_builder.py** and **efficientnet_model.py** implement the model architecture
5. **predict_label.py** executes distributed prediction
6. **filter_unlabel.py** filters predictions by confidence

This separation of concerns enables independent testing, parallel execution, and flexible configuration for different datasets and model sizes.

---

