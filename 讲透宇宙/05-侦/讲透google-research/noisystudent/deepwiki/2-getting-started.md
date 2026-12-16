<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/noisystudent · page 2 Getting Started · fetched 2026-11-24 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [noisystudent_svhn.ipynb](noisystudent_svhn.ipynb)

</details>



This page provides an overview of the initial setup options available for Noisy Student Training and helps you choose the appropriate setup path based on your infrastructure and dataset. Three distinct setup workflows are available: an interactive Colab notebook for quick experimentation, local SVHN setup for smaller-scale experiments, and ImageNet setup for large-scale production runs.

For detailed algorithmic concepts, see [Core Concepts](#3). For production workflow documentation, see [SVHN Workflow](#4) and [ImageNet Workflow](#5).

## Setup Paths Overview

The repository provides three entry points, each targeting different use cases and infrastructure requirements:

| Setup Path | Infrastructure | Dataset | Use Case | Documentation |
|------------|---------------|---------|----------|---------------|
| **Colab Notebook** | Free Google Colab GPU | SVHN | Interactive experimentation, learning the method | [SVHN Quick Start with Colab](#2.1) |
| **Local SVHN** | Local GPU/CPU or TPU | SVHN | Controlled local experiments, debugging | [SVHN Local Setup](#2.2) |
| **ImageNet** | Multi-GPU/TPU cluster | ImageNet | Large-scale production training | [ImageNet Setup](#2.3) |

**Decision Criteria:**

```mermaid
graph TD
    START["Choose Setup Path"]
    
    Q1{"Access to<br/>infrastructure?"}
    Q2{"Dataset<br/>scale?"}
    Q3{"Goal: Learn or<br/>Production?"}
    
    COLAB["Colab Notebook<br/>(noisystudent_svhn.ipynb)"]
    SVHN["Local SVHN Setup<br/>(local_scripts/svhn/*.sh)"]
    IMAGENET["ImageNet Setup<br/>(local_scripts/imagenet/*.sh)"]
    
    START --> Q1
    Q1 -->|"No local GPU/TPU"| COLAB
    Q1 -->|"Have local GPU/TPU"| Q2
    Q2 -->|"Small (SVHN)"| Q3
    Q2 -->|"Large (ImageNet)"| IMAGENET
    Q3 -->|"Learning/Testing"| COLAB
    Q3 -->|"Production"| SVHN
    
    COLAB --> COLAB_STEPS["1. Open notebook<br/>2. Run preprocessing<br/>3. Run training<br/>4. Run evaluation"]
    SVHN --> SVHN_STEPS["1. bash prepro.sh<br/>2. bash run.sh<br/>3. Evaluate results"]
    IMAGENET --> IMAGENET_STEPS["1. Prepare TFRecords<br/>2. Configure train.sh<br/>3. bash train.sh<br/>4. bash eval.sh"]
```

**Sources:** [README.md:1-104]()

## Common Architecture Across All Paths

All three setup paths invoke the same core Python modules but with different entry points and configurations. Understanding this architecture helps navigate between setup options.

### Code Entry Points to Core Components

```mermaid
graph LR
    subgraph "Entry Points"
        NOTEBOOK["noisystudent_svhn.ipynb<br/>Lines 67-86, 109-116"]
        SVHN_RUN["local_scripts/svhn/run.sh"]
        SVHN_PREPRO["local_scripts/svhn/prepro.sh"]
        IMAGENET_TRAIN["local_scripts/imagenet/train.sh"]
    end
    
    subgraph "Core Modules"
        MAIN_PY["main.py<br/>--mode=train|eval|predict"]
        PROC_SVHN["proc_svhn.py<br/>Data preprocessing"]
        FILTER_PY["filter_unlabel.py<br/>Confidence filtering"]
        PREDICT_PY["predict_label.py<br/>Pseudo-label generation"]
    end
    
    subgraph "Data Artifacts"
        RAW_DATA["data/*/raw/<br/>Original datasets"]
        PROC_DATA["data/*/proc/<br/>TFRecords"]
        TEACHER_CKPT["ckpt/teacher_ckpt/<br/>Pretrained weights"]
        STUDENT_CKPT["ckpt/exp_*/<br/>Trained models"]
    end
    
    NOTEBOOK --> PROC_SVHN
    NOTEBOOK --> MAIN_PY
    SVHN_PREPRO --> PROC_SVHN
    SVHN_RUN --> MAIN_PY
    IMAGENET_TRAIN --> MAIN_PY
    
    PROC_SVHN --> PROC_DATA
    MAIN_PY --> STUDENT_CKPT
    MAIN_PY --> TEACHER_CKPT
    FILTER_PY --> PROC_DATA
    PREDICT_PY --> PROC_DATA
```

**Sources:** [noisystudent_svhn.ipynb:40-43,67-86](), [README.md:19-24,57-63]()

## Expected Directory Structure

After completing any setup path, your directory structure should conform to this layout. The `.gitignore` file explicitly excludes `data/*` and `ckpt/*` directories since they contain large binary files.

```
noisystudent/
├── data/                          # Excluded from git
│   ├── svhn/
│   │   ├── raw/                   # Downloaded .mat files
│   │   └── proc/                  # Processed TFRecords
│   │       ├── train*             # Labeled training data
│   │       ├── test*              # Test data
│   │       └── unlabeled/         # Unlabeled data for pseudo-labeling
│   └── imagenet/
│       ├── label/                 # ImageNet labeled TFRecords
│       └── unlabel/               # ImageNet unlabeled TFRecords
├── ckpt/                          # Excluded from git
│   ├── teacher_ckpt/              # Pretrained teacher model
│   │   └── model.ckpt.*
│   └── exp_*/                     # Student model checkpoints
│       └── model.ckpt-*
├── local_scripts/
│   ├── svhn/                      # SVHN workflow scripts
│   │   ├── prepro.sh              # Data preprocessing
│   │   ├── run.sh                 # Online training
│   │   ├── predict.sh             # Generate predictions
│   │   ├── filter_unlabel.sh      # Filter by confidence
│   │   └── reassign.sh            # Regenerate pseudo-labels
│   └── imagenet/                  # ImageNet workflow scripts
│       ├── train.sh
│       ├── eval.sh
│       ├── predict.sh
│       ├── filter_unlabel.sh
│       └── reassign.sh
├── main.py                        # Core training engine
├── proc_svhn.py                   # SVHN preprocessing
├── filter_unlabel.py              # Filtering implementation
├── predict_label.py               # Prediction implementation
├── efficientnet_builder.py        # Model architecture
└── noisystudent_svhn.ipynb       # Colab notebook
```

**Sources:** [.gitignore:1-4](), [README.md:19-90](), [noisystudent_svhn.ipynb:36-43,82-86]()

## Basic Workflow Steps

Regardless of which setup path you choose, the fundamental workflow follows these stages. Understanding this sequence helps you navigate the specific instructions in the child pages.

### Stage Progression

```mermaid
graph TB
    subgraph "Stage 1: Setup"
        S1_DATA["Data Download<br/>& Preprocessing"]
        S1_TEACHER["Teacher Model<br/>Download"]
    end
    
    subgraph "Stage 2: Initial Training"
        S2_TRAIN["Train Student<br/>with Teacher Predictions"]
        S2_EVAL["Evaluate<br/>Student Model"]
    end
    
    subgraph "Stage 3: Iteration (Optional)"
        S3_PREDICT["Generate Predictions<br/>on Unlabeled Data"]
        S3_FILTER["Filter by<br/>Confidence Threshold"]
        S3_RETRAIN["Retrain Student<br/>on Filtered Data"]
        S3_REASSIGN["Reassign Labels<br/>with Improved Model"]
    end
    
    S1_DATA --> S2_TRAIN
    S1_TEACHER --> S2_TRAIN
    S2_TRAIN --> S2_EVAL
    S2_EVAL --> S3_PREDICT
    S3_PREDICT --> S3_FILTER
    S3_FILTER --> S3_RETRAIN
    S3_RETRAIN --> S3_REASSIGN
    S3_REASSIGN -.->|"Next Iteration"| S3_RETRAIN
```

### Workflow Stage to Script Mapping

| Stage | SVHN Colab | SVHN Local | ImageNet |
|-------|------------|------------|----------|
| **Data Download** | Cell 1: `git clone`, `wget` | `prepro.sh` | Manual TFRecord preparation |
| **Data Preprocessing** | Cell 1: `proc_svhn.py` | `prepro.sh` calls `proc_svhn.py` | Pre-processed TFRecords required |
| **Teacher Download** | Cell 1: `wget teacher_ckpt.tar.gz` | `prepro.sh` downloads checkpoint | Manual checkpoint configuration |
| **Initial Training** | Cell 2: `main.py --mode=train` | `run.sh` calls `main.py` | `train.sh` calls `main.py` |
| **Evaluation** | Cell 3: `main.py --mode=eval` | Included in `run.sh` | `eval.sh` calls `main.py` |
| **Prediction** | Not included | `predict.sh` calls `main.py` | `predict.sh` calls `main.py` |
| **Filtering** | Not included | `filter_unlabel.sh` | `filter_unlabel.sh` |
| **Reassignment** | Not included | `reassign.sh` | `reassign.sh` |

**Sources:** [noisystudent_svhn.ipynb:34-119](), [README.md:19-90]()

## Training Mode Selection

The `main.py` module supports different execution modes through the `--mode` flag. Each mode invokes different code paths within the TPUEstimator framework:

| Mode | Purpose | Primary Output | Invoked By |
|------|---------|----------------|------------|
| `train` | Train student model with labeled + pseudo-labeled data | Model checkpoints in `--model_dir` | `run.sh`, `train.sh`, Colab Cell 2 |
| `eval` | Evaluate model on test set | Accuracy metrics to stdout | `eval.sh`, Colab Cell 3 |
| `predict` | Generate predictions on unlabeled data | Prediction files (class probabilities) | `predict.sh` |
| `train_and_eval` | Combined training and evaluation | Checkpoints + metrics | Not used in provided scripts |

**Key Configuration Parameters:**

The following parameters must be configured for all setup paths:

```bash
# Model Architecture
--model_name=efficientnet-b0          # B0 through B7, or L2

# Data Paths
--label_data_dir=./data/svhn/proc    # Labeled training data
--unlabel_data_dir=./data/svhn/proc/unlabeled  # Unlabeled data

# Teacher Configuration (for training mode)
--teacher_model_name=efficientnet-b0
--teacher_model_path=ckpt/teacher_ckpt/model.ckpt

# Output
--model_dir=./ckpt/exp_1             # Checkpoint output directory

# Infrastructure
--use_tpu=False                       # True for TPU, False for CPU/GPU
--use_bfloat16=False                  # True for TPU, False for GPU
```

**Sources:** [noisystudent_svhn.ipynb:67-86](), [README.md:57-63]()

## Quick Start Command Reference

### SVHN Colab (Fastest Start)

```bash
# 1. Open https://github.com/google-research/noisystudent/blob/master/noisystudent_svhn.ipynb
# 2. Click "Open in Colab"
# 3. Set Runtime -> Change runtime type -> GPU
# 4. Run all cells sequentially
```

Expected result: ~98.6% accuracy on SVHN test set after training.

**Sources:** [README.md:52](), [noisystudent_svhn.ipynb:1-122]()

### SVHN Local (3 Commands)

```bash
# 1. Download data and teacher checkpoint
bash local_scripts/svhn/prepro.sh

# 2. Train student model with online teacher predictions
bash local_scripts/svhn/run.sh

# 3. Results automatically evaluated in run.sh
```

Expected result: ~98.6% ± 0.1% accuracy, saved to `ckpt/` directory.

**Sources:** [README.md:19-24]()

### ImageNet (Configuration Required)

```bash
# 1. Prepare TFRecords (external process, not included)
# 2. Edit local_scripts/imagenet/train.sh to set paths:
#    - label_data_dir
#    - unlabel_data_dir
#    - teacher_model_path
#    - model_dir

# 3. Train
bash local_scripts/imagenet/train.sh

# 4. Evaluate
bash local_scripts/imagenet/eval.sh
```

Expected result: Model-dependent, see EfficientNet benchmarks for target accuracies.

**Sources:** [README.md:54-64]()

## Common Pitfalls and Troubleshooting

| Issue | Symptom | Solution |
|-------|---------|----------|
| **Missing Data Directory** | `FileNotFoundError` when running scripts | Ensure `prepro.sh` completed successfully; check `data/` exists |
| **Missing Teacher Checkpoint** | `NotFoundError` for `teacher_model_path` | Verify `ckpt/teacher_ckpt/model.ckpt.*` files exist |
| **TPU/GPU Mismatch** | `InvalidArgumentError` about data types | Set `--use_tpu=False` and `--use_bfloat16=False` for GPU |
| **Out of Memory** | OOM during training | Reduce `--train_batch_size` or use smaller model (e.g., B0 instead of B1) |
| **Slow Training** | Training takes excessive time | Use `predict.sh` → `filter_unlabel.sh` workflow to pre-compute teacher predictions |

## Next Steps

After completing initial setup:

1. **For SVHN Colab users**: Proceed to [SVHN Quick Start with Colab](#2.1) for detailed notebook walkthrough
2. **For SVHN local users**: Proceed to [SVHN Local Setup](#2.2) for advanced local workflows
3. **For ImageNet users**: Proceed to [ImageNet Setup](#2.3) for large-scale configuration
4. **To understand the algorithm**: See [Core Concepts](#3) and [Noisy Student Algorithm](#3.1)
5. **For production workflows**: See [SVHN Workflow](#4) or [ImageNet Workflow](#5)

**Sources:** [README.md:1-104]()

---

