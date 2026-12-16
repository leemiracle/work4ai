<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/noisystudent · page 4 SVHN Workflow · fetched 2026-11-24 -->

# SVHN Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [local_scripts/svhn/run.sh](local_scripts/svhn/run.sh)

</details>



## Purpose and Scope

This document provides a comprehensive guide to executing the complete Noisy Student Training pipeline on the SVHN (Street View House Numbers) dataset. The SVHN workflow demonstrates the core methodology on a small-scale dataset (~73K training images), achieving an accuracy improvement from 97.9% to 98.6%. 

For specific sub-components of the workflow:
- For data preprocessing and setup steps, see [SVHN Data Preprocessing](#4.1)
- For comparison of online vs offline training modes, see [SVHN Training Modes](#4.2)
- For prediction and filtering details, see [SVHN Prediction and Filtering](#4.3)
- For iterative improvement through label reassignment, see [SVHN Label Reassignment](#4.4)

For the ImageNet workflow at scale, see [ImageNet Workflow](#5).

**Sources:** [README.md:14-52]()

## Workflow Overview

The SVHN workflow consists of four primary phases executed through shell scripts in the `local_scripts/svhn/` directory:

| Phase | Script | Purpose | Parallelizable |
|-------|--------|---------|----------------|
| **Preprocessing** | `prepro.sh` | Download SVHN data and teacher checkpoint | No |
| **Initial Training** | `run.sh` or `run_offline.sh` | Train student model with pseudo-labels | No |
| **Prediction** | `predict.sh` | Generate predictions on unlabeled data | Yes (128 shards) |
| **Filtering** | `filter_unlabel.sh` | Select high-confidence samples and balance classes | Yes (per shard) |
| **Reassignment** | `reassign.sh` | Regenerate pseudo-labels with improved model | Yes (128 shards) |

**Sources:** [README.md:14-52]()

## Complete Workflow Diagram

```mermaid
graph TD
    START["Start"] --> PREPRO["prepro.sh<br/>Download data + teacher checkpoint"]
    
    PREPRO --> CHOICE{"Execution Mode?"}
    
    CHOICE -->|"Online Mode"| RUN_SH["run.sh<br/>Teacher predicts on-the-fly<br/>main.py --mode=train"]
    
    CHOICE -->|"Offline Mode"| PREDICT["predict.sh<br/>Distributed prediction<br/>main.py --mode=predict"]
    
    CHOICE -->|"Colab"| NOTEBOOK["noisystudent_svhn.ipynb<br/>Interactive execution"]
    
    PREDICT --> FILTER_STATS["filter_unlabel.sh 1<br/>Collect statistics<br/>filter_unlabel.py --only_get_stats=1"]
    
    FILTER_STATS --> FILTER_APPLY["filter_unlabel.sh 0<br/>Apply filtering<br/>filter_unlabel.py --only_get_stats=0"]
    
    FILTER_APPLY --> RUN_OFFLINE["run_offline.sh<br/>Train with stored predictions<br/>main.py --mode=train"]
    
    RUN_SH --> EVAL_1["Evaluation<br/>main.py --mode=eval"]
    RUN_OFFLINE --> EVAL_1
    NOTEBOOK --> EVAL_1
    
    EVAL_1 --> DECIDE{"Better than<br/>teacher?"}
    
    DECIDE -->|"Yes"| REASSIGN["reassign.sh<br/>Regenerate pseudo-labels<br/>predict_label.py"]
    
    DECIDE -->|"No"| END["End"]
    
    REASSIGN --> RUN_OFFLINE
    
    style PREPRO fill:#f9f9f9
    style RUN_SH fill:#f9f9f9
    style RUN_OFFLINE fill:#f9f9f9
    style PREDICT fill:#f9f9f9
    style FILTER_STATS fill:#f9f9f9
    style FILTER_APPLY fill:#f9f9f9
    style REASSIGN fill:#f9f9f9
```

**Sources:** [README.md:14-52]()

## Execution Modes

The SVHN workflow supports three execution modes, each suited for different use cases:

### Online Training Mode

**Script:** `local_scripts/svhn/run.sh`

In online mode, the teacher model generates predictions on unlabeled data during student training. This approach is simple and requires minimal storage but increases training time.

```bash
bash local_scripts/svhn/run.sh
```

The script invokes `main.py` twice:
1. Training phase: [local_scripts/svhn/run.sh:21-40]()
2. Evaluation phase: [local_scripts/svhn/run.sh:43-50]()

**Key Parameters:**
- `--teacher_model_path=ckpt/teacher_ckpt/model.ckpt`: Teacher checkpoint for generating predictions
- `--unlabel_ratio=5`: Use 5x more unlabeled data than labeled data
- `--unlabel_data_dir=./data/svhn/proc/unlabeled`: Directory containing unlabeled TFRecords

**Sources:** [README.md:22-25](), [local_scripts/svhn/run.sh:1-51]()

### Offline Training Mode

**Scripts:** `predict.sh`, `filter_unlabel.sh`, `run_offline.sh`

Offline mode pre-computes and stores teacher predictions, enabling faster iteration and distributed processing:

```bash
# Step 1: Generate predictions across 128 shards (parallelizable)
bash local_scripts/svhn/predict.sh

# Step 2: Collect statistics from all shards
bash local_scripts/svhn/filter_unlabel.sh 1

# Step 3: Filter and balance data using calculated thresholds
bash local_scripts/svhn/filter_unlabel.sh 0

# Step 4: Train student with pre-filtered predictions
bash local_scripts/svhn/run_offline.sh
```

**Advantages:**
- Predictions computed once and reused across training runs
- Supports parallel prediction across multiple GPUs/TPUs
- Enables data filtering and balancing before training
- Faster iteration when tuning training hyperparameters

**Sources:** [README.md:27-42]()

### Colab Interactive Mode

**Notebook:** `noisystudent_svhn.ipynb`

Provides an interactive Jupyter notebook for experimentation on free Colab GPUs without local infrastructure setup.

```bash
# Open in Colab
# https://github.com/google-research/noisystudent/blob/master/noisystudent_svhn.ipynb
```

**Sources:** [README.md:52]()

## Script Orchestration and Dependencies

The following diagram shows how shell scripts orchestrate Python modules:

```mermaid
graph TB
    subgraph "Shell Scripts (local_scripts/svhn/)"
        PREPRO_SH["prepro.sh<br/>Downloads + Setup"]
        RUN_SH["run.sh<br/>Online Training"]
        PREDICT_SH["predict.sh<br/>Prediction Loop"]
        FILTER_SH["filter_unlabel.sh<br/>Filtering Orchestrator"]
        RUN_OFFLINE_SH["run_offline.sh<br/>Offline Training"]
        REASSIGN_SH["reassign.sh<br/>Reassignment Loop"]
    end
    
    subgraph "Python Entry Points"
        MAIN_TRAIN["main.py --mode=train<br/>Training execution"]
        MAIN_EVAL["main.py --mode=eval<br/>Evaluation execution"]
        MAIN_PREDICT["main.py --mode=predict<br/>Prediction execution"]
        FILTER_PY["filter_unlabel.py<br/>Filtering logic"]
        PREDICT_LABEL_PY["predict_label.py<br/>Reassignment logic"]
    end
    
    subgraph "Data Directories"
        LABEL_DIR["./data/svhn/proc/<br/>Labeled TFRecords"]
        UNLABEL_DIR["./data/svhn/proc/unlabeled/<br/>Unlabeled TFRecords"]
        TEACHER_CKPT["./ckpt/teacher_ckpt/<br/>Teacher checkpoint"]
        MODEL_DIR["./ckpt/exp_1/<br/>Student checkpoints"]
        PRED_DIR["Prediction outputs<br/>pred_*.npy files"]
        FILTERED_DIR["Filtered data<br/>Balanced TFRecords"]
    end
    
    PREPRO_SH --> LABEL_DIR
    PREPRO_SH --> UNLABEL_DIR
    PREPRO_SH --> TEACHER_CKPT
    
    RUN_SH --> MAIN_TRAIN
    RUN_SH --> MAIN_EVAL
    
    PREDICT_SH --> MAIN_PREDICT
    MAIN_PREDICT --> PRED_DIR
    
    FILTER_SH --> FILTER_PY
    FILTER_PY --> PRED_DIR
    FILTER_PY --> FILTERED_DIR
    
    RUN_OFFLINE_SH --> MAIN_TRAIN
    RUN_OFFLINE_SH --> MAIN_EVAL
    
    REASSIGN_SH --> PREDICT_LABEL_PY
    PREDICT_LABEL_PY --> FILTERED_DIR
    
    MAIN_TRAIN --> TEACHER_CKPT
    MAIN_TRAIN --> LABEL_DIR
    MAIN_TRAIN --> UNLABEL_DIR
    MAIN_TRAIN --> MODEL_DIR
    
    MAIN_EVAL --> MODEL_DIR
```

**Sources:** [README.md:14-52](), [local_scripts/svhn/run.sh:1-51]()

## Data Flow and File Structure

The SVHN workflow processes data through multiple stages, each producing intermediate artifacts:

```mermaid
graph LR
    subgraph "Input Data"
        RAW["Raw SVHN Data<br/>Downloaded by prepro.sh"]
    end
    
    subgraph "Processed Data"
        LABELED["./data/svhn/proc/<br/>train-*.tfrecord<br/>test-*.tfrecord"]
        UNLABELED["./data/svhn/proc/unlabeled/<br/>train_unlabel-*.tfrecord"]
    end
    
    subgraph "Teacher Model"
        TEACHER["./ckpt/teacher_ckpt/<br/>model.ckpt-*<br/>Accuracy: 97.9%"]
    end
    
    subgraph "Predictions"
        PRED_FILES["Prediction Shards<br/>pred_000.npy to pred_127.npy<br/>Contains classes + probabilities"]
        STATS_FILES["Statistics Files<br/>prelim_stats_*.json<br/>Per-shard class counts"]
        THRESHOLD["threshold.json<br/>Per-class confidence cutoffs"]
    end
    
    subgraph "Filtered Data"
        FILTERED["Filtered TFRecords<br/>High-confidence samples<br/>Balanced class distribution"]
    end
    
    subgraph "Student Model"
        STUDENT["./ckpt/exp_1/<br/>model.ckpt-*<br/>Expected accuracy: 98.6%"]
    end
    
    RAW --> LABELED
    RAW --> UNLABELED
    
    TEACHER --> PRED_FILES
    UNLABELED --> PRED_FILES
    
    PRED_FILES --> STATS_FILES
    STATS_FILES --> THRESHOLD
    THRESHOLD --> FILTERED
    
    LABELED --> STUDENT
    FILTERED --> STUDENT
    
    STUDENT -.->|"Iterative"| PRED_FILES
```

**Sources:** [README.md:14-52](), [local_scripts/svhn/run.sh:36-40]()

## Workflow Execution Steps

### Step 1: Preprocessing

Execute data download and teacher model preparation:

```bash
bash local_scripts/svhn/prepro.sh
```

This script:
- Downloads SVHN training and test data
- Converts data to TFRecord format
- Downloads pre-trained teacher model checkpoint (97.9% accuracy)
- Creates directory structure under `./data/svhn/proc/`

**Expected Outputs:**
- `./data/svhn/proc/train-*.tfrecord`: Labeled training data
- `./data/svhn/proc/test-*.tfrecord`: Test data
- `./data/svhn/proc/unlabeled/train_unlabel-*.tfrecord`: Unlabeled data
- `./ckpt/teacher_ckpt/model.ckpt`: Teacher model weights

**Sources:** [README.md:19-20]()

### Step 2: Training (Choose One Mode)

#### Option A: Online Training (Simple, Slower)

```bash
bash local_scripts/svhn/run.sh
```

Expected accuracy: **98.6% ± 0.1%**

The teacher generates predictions during training, requiring no pre-processing but increasing training time.

**Sources:** [README.md:22-25](), [local_scripts/svhn/run.sh:21-50]()

#### Option B: Offline Training (Faster Iteration)

```bash
# Generate predictions across 128 shards (run in parallel on multiple GPUs)
bash local_scripts/svhn/predict.sh

# Collect statistics and calculate thresholds
bash local_scripts/svhn/filter_unlabel.sh 1

# Filter and balance data
bash local_scripts/svhn/filter_unlabel.sh 0

# Train with pre-computed predictions
bash local_scripts/svhn/run_offline.sh
```

This mode enables:
- Parallel prediction across shards
- Reusable predictions for hyperparameter tuning
- Data quality inspection before training

**Sources:** [README.md:29-42]()

### Step 3: Iterative Improvement (Optional)

If the student model outperforms the teacher, use it to regenerate higher-quality pseudo-labels:

```bash
bash local_scripts/svhn/reassign.sh
```

This script:
- Uses the improved student model to predict on filtered data
- Generates new pseudo-labels with higher confidence
- Updates the filtered TFRecords with reassigned labels
- Enables the next training iteration to start from better pseudo-labels

After reassignment, re-run training:
```bash
bash local_scripts/svhn/run_offline.sh
```

**Sources:** [README.md:44-50]()

## Key Configuration Parameters

The SVHN workflow uses specific configurations optimized for the dataset's scale:

| Parameter | Value (run.sh) | Description |
|-----------|---------------|-------------|
| `--model_name` | `efficientnet-b0` | Student model architecture |
| `--task_name` | `svhn` | Dataset identifier |
| `--train_batch_size` | `128` | Batch size for training |
| `--unlabel_ratio` | `5` | Use 5x more unlabeled than labeled data |
| `--teacher_softmax_temp` | `1` | Temperature for teacher softmax (no smoothing) |
| `--augment_name` | `v1` | Augmentation strategy |
| `--randaug_mag` | `5` | RandAugment magnitude |
| `--final_base_lr` | `0.0002` | Peak learning rate |
| `--weight_decay` | `1e-4` | L2 regularization coefficient |
| `--iterations_per_loop` | `1000` | Steps between checkpoint saves |

**Sources:** [local_scripts/svhn/run.sh:21-40]()

## Comparison: SVHN vs ImageNet Workflows

| Aspect | SVHN | ImageNet |
|--------|------|----------|
| **Dataset Size** | ~73K training images | ~1.28M training images |
| **Execution Modes** | Online + Offline + Colab | Offline only |
| **Prediction Requirement** | Optional (online mode available) | Mandatory (too large for online) |
| **Recommended Mode** | Online for quick start, offline for iteration | Offline with distributed prediction |
| **Expected Runtime** | Minutes to hours (GPU) | Hours to days (TPU) |
| **Model Variants** | Typically EfficientNet-B0 | B0 through B7, L2 |
| **Unlabeled Ratio** | 1:1 to 5:1 | 1:1 to 3:1 depending on model size |

**Sources:** [README.md:14-90]()

## Directory Structure

After completing the workflow, the directory structure contains:

```
./data/svhn/
├── proc/
│   ├── train-*.tfrecord              # Labeled training data
│   ├── test-*.tfrecord               # Test data
│   └── unlabeled/
│       └── train_unlabel-*.tfrecord  # Unlabeled data
│
./ckpt/
├── teacher_ckpt/
│   ├── model.ckpt-*                  # Pre-trained teacher (97.9%)
│   └── checkpoint
│
└── exp_1/
    ├── model.ckpt-*                  # Student checkpoints
    ├── checkpoint
    └── events.out.tfevents.*         # TensorBoard logs
```

For prediction and filtering outputs (offline mode only):
```
./predictions/                         # (User-defined location)
├── pred_000.npy to pred_127.npy      # Teacher predictions per shard
├── prelim_stats_*.json               # Per-shard statistics
└── threshold.json                    # Global filtering thresholds

./filtered_data/                       # (User-defined location)
└── filtered-*.tfrecord               # Balanced, high-confidence samples
```

**Sources:** [local_scripts/svhn/run.sh:36-40]()

## Integration with Other Components

The SVHN workflow integrates with core system components:

- **Training Engine:** Calls `main.py` with `--mode=train` ([Training Engine](#6.1))
- **Data Input Pipeline:** Uses `data_input.DataInput` for TFRecord parsing ([Data Input Pipeline](#6.3))
- **Prediction System:** Executes `main.py` with `--mode=predict` ([Prediction and Filtering Systems](#6.4))
- **EfficientNet Model:** Configures `efficientnet-b0` as student architecture ([EfficientNet Architecture](#7))
- **Filtering Logic:** Invokes `filter_unlabel.py` for data quality control ([SVHN Prediction and Filtering](#4.3))

For detailed command-line arguments, see [Command-Line Arguments](#9.1).

**Sources:** [README.md:14-52](), [local_scripts/svhn/run.sh:1-51]()

---

