<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/noisystudent · page 5 ImageNet Workflow · fetched 2026-11-24 -->

# ImageNet Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [local_scripts/imagenet/train.sh](local_scripts/imagenet/train.sh)

</details>



## Purpose and Scope

This page provides a comprehensive guide to running the complete Noisy Student Training pipeline on the ImageNet dataset. It covers the overall workflow structure, required shell scripts, configuration parameters, and execution sequence for large-scale semi-supervised learning experiments.

For detailed information about specific stages, see:
- Training configuration and model variants: [ImageNet Training Configuration](#5.1)
- Distributed prediction mechanics: [ImageNet Distributed Prediction](#5.2)
- Data filtering implementation: [ImageNet Data Filtering](#5.3)
- Evaluation and iteration: [ImageNet Evaluation and Reassignment](#5.4)

For SVHN-specific workflows, see [SVHN Workflow](#4). For core algorithm concepts, see [Noisy Student Algorithm](#3.1).

**Sources:** [README.md:54-90]()

---

## ImageNet vs SVHN Workflow Differences

The ImageNet workflow differs from SVHN in several critical aspects due to dataset scale:

| Aspect | SVHN | ImageNet |
|--------|------|----------|
| Dataset Size | ~73K training images | ~1.3M labeled + millions unlabeled |
| Training Modes | Online (on-the-fly) and Offline | Offline only |
| Prediction Strategy | Single-process capable | Distributed across 128 shards |
| Interactive Option | Colab notebook available | Command-line only |
| Script Complexity | Simpler, fewer parameters | Extensive configuration required |

The large scale of ImageNet necessitates **offline processing** where predictions are generated, stored, filtered, and then used for training. This contrasts with SVHN's optional online mode where the teacher generates predictions during student training.

**Sources:** [README.md:14-90]()

---

## Complete ImageNet Pipeline

The following diagram illustrates the end-to-end ImageNet workflow, mapping natural language stages to actual shell scripts and Python modules:

### ImageNet Workflow Stage Mapping

```mermaid
graph TB
    subgraph "Initial Setup"
        LABELED["Labeled ImageNet<br/>~1.3M images<br/>(label_data_dir)"]
        UNLABELED["Unlabeled ImageNet<br/>~300M images<br/>(unlabel_data_dir)"]
        TEACHER_CKPT["Pre-trained Teacher<br/>Checkpoint<br/>(teacher_model_path)"]
    end
    
    subgraph "Stage 1: Teacher Training"
        TRAIN_SH["local_scripts/imagenet/train.sh"]
        TRAIN_MAIN["main.py --mode=train<br/>Train on labeled data only"]
        TEACHER_MODEL["Teacher Model<br/>(model_dir/model.ckpt)"]
    end
    
    subgraph "Stage 2: Distributed Prediction"
        PREDICT_SH["local_scripts/imagenet/predict.sh<br/>Loops shard_id 0-127"]
        PREDICT_MAIN["main.py --mode=predict<br/>Per-shard prediction"]
        PRED_FILES["Prediction Files<br/>(shard_*.tfrecord)"]
    end
    
    subgraph "Stage 3: Two-Phase Filtering"
        FILTER_STATS["local_scripts/imagenet/filter_unlabel.sh 1<br/>--only_get_stats=1"]
        STATS_PY["filter_unlabel.py<br/>Generate prelim_stats_*.json"]
        FILTER_EXEC["local_scripts/imagenet/filter_unlabel.sh 0<br/>--only_get_stats=0"]
        FILTER_PY["filter_unlabel.py<br/>Apply threshold.json"]
        FILTERED["Filtered TFRecords<br/>(filtered_*.tfrecord)"]
    end
    
    subgraph "Stage 4: Student Training"
        RUN_OFFLINE["local_scripts/imagenet/run_offline.sh"]
        TRAIN_STUDENT["main.py --mode=train<br/>unlabel_ratio=3, RandAugment"]
        STUDENT_MODEL["Student Model<br/>(improved checkpoint)"]
    end
    
    subgraph "Stage 5: Evaluation & Iteration"
        EVAL_SH["local_scripts/imagenet/eval.sh"]
        EVAL_MAIN["main.py --mode=eval"]
        REASSIGN_SH["local_scripts/imagenet/reassign.sh"]
        REASSIGN_PY["predict_label.py<br/>Regenerate pseudo-labels"]
    end
    
    LABELED --> TRAIN_SH
    TRAIN_SH --> TRAIN_MAIN
    TRAIN_MAIN --> TEACHER_MODEL
    
    TEACHER_MODEL --> PREDICT_SH
    UNLABELED --> PREDICT_SH
    PREDICT_SH --> PREDICT_MAIN
    PREDICT_MAIN --> PRED_FILES
    
    PRED_FILES --> FILTER_STATS
    FILTER_STATS --> STATS_PY
    STATS_PY --> FILTER_EXEC
    FILTER_EXEC --> FILTER_PY
    FILTER_PY --> FILTERED
    
    LABELED --> RUN_OFFLINE
    FILTERED --> RUN_OFFLINE
    RUN_OFFLINE --> TRAIN_STUDENT
    TRAIN_STUDENT --> STUDENT_MODEL
    
    STUDENT_MODEL --> EVAL_SH
    EVAL_SH --> EVAL_MAIN
    STUDENT_MODEL --> REASSIGN_SH
    FILTERED --> REASSIGN_SH
    REASSIGN_SH --> REASSIGN_PY
    REASSIGN_PY -.-> TRAIN_STUDENT
```

**Sources:** [README.md:54-90](), [local_scripts/imagenet/train.sh:1-77]()

---

## Shell Script Reference

The ImageNet workflow relies on six primary shell scripts located in `local_scripts/imagenet/`:

| Script | Purpose | Key Parameters | Parallelizable |
|--------|---------|----------------|----------------|
| `train.sh` | Train teacher or student model | `model_name`, `label_data_dir`, `unlabel_data_dir`, `teacher_model_path` | No |
| `eval.sh` | Evaluate model on validation set | `model_dir`, `eval_data_dir` | No |
| `predict.sh` | Generate predictions on unlabeled data | Loops `shard_id` 0-127 | Yes (across shards) |
| `filter_unlabel.sh` | Filter and balance unlabeled data | Argument: 1 (stats) or 0 (filter) | Yes (within phase) |
| `run_offline.sh` | Train using pre-stored predictions | Uses filtered TFRecords | No |
| `reassign.sh` | Regenerate pseudo-labels with improved model | Uses current best checkpoint | Yes (across shards) |

All scripts invoke [main.py]() with different `--mode` values and parameters.

**Sources:** [README.md:54-90]()

---

## Configuration Requirements

Before executing the ImageNet workflow, the following parameters must be configured in the shell scripts:

### Mandatory Configuration in train.sh

The [local_scripts/imagenet/train.sh:17-34]() script requires:

```bash
model_dir=./ckpt/imagenet           # Output directory for checkpoints
label_data_dir=                     # Path to labeled ImageNet TFRecords
unlabel_data_dir=                   # Path to unlabeled ImageNet TFRecords
model_name=                         # EfficientNet variant (e.g., efficientnet-b0)
teacher_model_path=                 # Path to pre-trained teacher checkpoint
```

### Model-Specific Hyperparameters

Different EfficientNet variants require specific configurations. The [local_scripts/imagenet/train.sh:37-76]() provides commented templates:

| Model Variant | `unlabel_ratio` | `train_ratio` | `augment_name` | `randaug_mag` |
|---------------|-----------------|---------------|----------------|---------------|
| EfficientNet-B0 | 1 | 2 | (default) | (default) |
| EfficientNet-B1 | 3 | 2 | (default) | (default) |
| EfficientNet-B2 | 3 | 2 | v1 | 6 |
| EfficientNet-B3 | 3 | 2 | v1 | 12 |
| EfficientNet-B4 | 3 | 2 | v1 | 15 |
| EfficientNet-B5 | 3 | - | v1 | 18 |
| EfficientNet-B6 | 3 | - | v1 | 24 |
| EfficientNet-B7 | 3 | - | v1 | 27 |

**Key observations:**
- `unlabel_ratio` increases from 1:1 (B0) to 3:1 (B1+), reflecting the need for more unlabeled data with larger models
- `randaug_mag` (RandAugment magnitude) scales with model size to provide stronger regularization
- Larger models (B5-B7) omit `train_ratio`, using default values

**Sources:** [local_scripts/imagenet/train.sh:37-76]()

---

## Workflow Execution Sequence

### Phase 1: Initial Teacher Training

```bash
# Configure parameters in local_scripts/imagenet/train.sh
# Set: model_name, label_data_dir, model_dir
# Leave unlabel_data_dir and teacher_model_path empty for initial training
bash local_scripts/imagenet/train.sh
```

This trains a supervised baseline model on labeled ImageNet data only, using [main.py]() in `--mode=train` without unlabeled data.

### Phase 2: Distributed Prediction on Unlabeled Data

```bash
# Generates predictions across 128 shards
# Parallelizable: run multiple shard_id values simultaneously on different workers
bash local_scripts/imagenet/predict.sh
```

The [predict.sh]() script loops through `shard_id` from 0 to 127, invoking [main.py]() in `--mode=predict` for each shard. This distributes the computational load of predicting on millions of unlabeled images.

### Phase 3: Statistics Collection and Filtering

```bash
# Step 1: Collect per-shard statistics (parallelizable)
bash local_scripts/imagenet/filter_unlabel.sh 1

# Step 2: Master job aggregates and calculates thresholds
# Automatically executed by shard_id=0 in step 1

# Step 3: Apply filtering with global thresholds (parallelizable)
bash local_scripts/imagenet/filter_unlabel.sh 0
```

The two-phase filtering process:
1. **Statistics phase** (`--only_get_stats=1`): Each shard generates `prelim_stats_*.json` with per-class prediction counts
2. **Threshold calculation**: Shard 0 aggregates statistics and writes `threshold.json` with per-class confidence cutoffs
3. **Filtering phase** (`--only_get_stats=0`): Each shard reads `threshold.json` and filters samples, creating `filtered_*.tfrecord` files

See [ImageNet Data Filtering](#5.3) for implementation details.

### Phase 4: Student Training with Filtered Data

```bash
# Configure unlabel_data_dir to point to filtered TFRecords
# Configure teacher_model_path to initial teacher checkpoint
# Add model-specific hyperparameters (unlabel_ratio, randaug_mag, etc.)
bash local_scripts/imagenet/run_offline.sh
```

This trains a student model (typically larger than the teacher) on the combination of labeled data and high-confidence pseudo-labeled data, with noise injection through RandAugment, dropout, and stochastic depth.

### Phase 5: Evaluation

```bash
# Evaluate on ImageNet validation set
bash local_scripts/imagenet/eval.sh
```

This runs [main.py]() in `--mode=eval` to compute top-1 and top-5 accuracy on the validation set.

### Phase 6: Iterative Refinement (Optional)

```bash
# Use improved student model to regenerate pseudo-labels
# Configure the reassign.sh script to use the new checkpoint
bash local_scripts/imagenet/reassign.sh

# Repeat Phase 4-6 with the reassigned labels
```

The [reassign.sh]() script runs [predict_label.py]() to regenerate pseudo-labels on the already-filtered dataset using the improved student model, eliminating the need to re-filter.

**Sources:** [README.md:54-90]()

---

## Data Flow and Parallelization Strategy

The following diagram maps the data transformation pipeline to specific Python modules and file I/O operations:

### ImageNet Data Flow with Code Entities

```mermaid
graph LR
    subgraph "Input Data"
        LABELED_TF["label_data_dir/<br/>train-*.tfrecord"]
        UNLABELED_TF["unlabel_data_dir/<br/>unlabel-*.tfrecord"]
    end
    
    subgraph "Prediction Stage (main.py)"
        PREDICT_INPUT["data_input.DataInput<br/>parse TFRecords"]
        PREDICT_MODEL["efficientnet_model.Model<br/>forward pass"]
        PREDICT_OUTPUT["prediction files<br/>shard_*.tfrecord"]
    end
    
    subgraph "Filtering Stage (filter_unlabel.py)"
        STATS_COLLECT["_get_class_stats()<br/>count per-class predictions"]
        PRELIM_JSON["prelim_stats_*.json<br/>per-shard statistics"]
        THRESHOLD_CALC["_get_threshold()<br/>master job aggregation"]
        THRESHOLD_JSON["threshold.json<br/>per-class confidence cutoffs"]
        FILTER_EXEC["_filter_data()<br/>apply thresholds"]
        FILTERED_TF["filtered_data_dir/<br/>filtered_*.tfrecord"]
    end
    
    subgraph "Training Stage (main.py)"
        TRAIN_INPUT["data_input.DataInput<br/>combine labeled + filtered"]
        AUGMENT["preprocessing.preprocess_image<br/>RandAugment"]
        MODEL_FN["model_fn()<br/>loss calculation"]
        CHECKPOINT["model_dir/<br/>model.ckpt-*"]
    end
    
    subgraph "Reassignment (predict_label.py)"
        REASSIGN_MODEL["load improved checkpoint"]
        REASSIGN_PRED["predict on filtered data"]
        REASSIGNED_TF["reassigned_data_dir/<br/>*.tfrecord"]
    end
    
    UNLABELED_TF --> PREDICT_INPUT
    PREDICT_INPUT --> PREDICT_MODEL
    PREDICT_MODEL --> PREDICT_OUTPUT
    
    PREDICT_OUTPUT --> STATS_COLLECT
    STATS_COLLECT --> PRELIM_JSON
    PRELIM_JSON --> THRESHOLD_CALC
    THRESHOLD_CALC --> THRESHOLD_JSON
    THRESHOLD_JSON --> FILTER_EXEC
    PREDICT_OUTPUT --> FILTER_EXEC
    FILTER_EXEC --> FILTERED_TF
    
    LABELED_TF --> TRAIN_INPUT
    FILTERED_TF --> TRAIN_INPUT
    TRAIN_INPUT --> AUGMENT
    AUGMENT --> MODEL_FN
    MODEL_FN --> CHECKPOINT
    
    CHECKPOINT --> REASSIGN_MODEL
    FILTERED_TF --> REASSIGN_PRED
    REASSIGN_MODEL --> REASSIGN_PRED
    REASSIGN_PRED --> REASSIGNED_TF
```

### Parallelization Points

The workflow has three primary parallelization opportunities:

1. **Prediction Stage**: The 128 shards can be distributed across multiple GPUs/TPUs, each running [main.py]() with different `--task` and `--shard_id` values
2. **Statistics Collection**: The [filter_unlabel.py]() script can run concurrently on different shards during the `--only_get_stats=1` phase
3. **Filtering Execution**: After threshold calculation completes, the filtering phase can process shards in parallel

The **master job coordination** occurs during threshold calculation: shard 0 waits for all `prelim_stats_*.json` files to appear, aggregates them, and writes the global `threshold.json`.

**Sources:** [README.md:54-90]()

---

## Scale Considerations

### Memory and Storage Requirements

- **Prediction files**: Storing predictions for 300M unlabeled images requires significant disk space (probabilities for 1000 classes per image)
- **Filtered data**: Typically reduced to ~10-30M samples after confidence filtering and class balancing
- **Model size**: EfficientNet-L2 (largest variant) requires substantial GPU/TPU memory during training

### Computational Cost

- **Prediction phase**: Most time-consuming stage due to forward passes on millions of images
- **Training phase**: Benefits from TPU acceleration with `--use_tpu=True` and `--use_bfloat16=True`
- **Filtering phase**: Relatively fast, primarily I/O bound

### Optimization Recommendations

1. Use TPU pods for distributed prediction
2. Enable bfloat16 precision: `--use_bfloat16=True` for faster training
3. Maximize shard parallelization: Run 128 prediction jobs simultaneously if infrastructure permits
4. Consider incremental filtering: Filter progressively rather than waiting for all predictions

**Sources:** [README.md:54-90](), [local_scripts/imagenet/train.sh:26-27]()

---

## Integration with Other Workflow Components

The ImageNet workflow integrates with several core components documented elsewhere:

- **Training Engine**: [main.py]() implementation details in [Training Engine (main.py)](#6.1)
- **Data Pipeline**: TFRecord parsing and augmentation in [Data Input Pipeline](#6.3)
- **Filtering Logic**: Algorithm implementation in [Prediction and Filtering Systems](#6.4)
- **Model Architecture**: EfficientNet scaling and configuration in [EfficientNet Architecture](#7)
- **TPU Optimization**: Hardware-specific tuning in [TPU Optimization](#8.1)

For algorithm-level understanding, see [Noisy Student Algorithm](#3.1) and [Teacher-Student Architecture](#3.2).

**Sources:** [README.md:1-104]()

---

