# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This documentation covers the Noisy Student Training codebase, an implementation of the semi-supervised learning methodology described in ["Self-training with Noisy Student improves ImageNet classification"](https://arxiv.org/abs/1911.04252). The repository provides production-ready code for training state-of-the-art image classification models using both labeled and unlabeled data, achieving 88.4% top-1 accuracy on ImageNet and significant robustness improvements.

This page provides a high-level overview of the methodology, repository structure, and key components. For hands-on setup instructions, see [Getting Started](#2). For theoretical background on the algorithm, see [Core Concepts](#3). For dataset-specific workflows, see [SVHN Workflow](#4) and [ImageNet Workflow](#5).

**Sources:** [README.md:1-11]()

## Noisy Student Training Methodology

Noisy Student Training is a self-training framework that iteratively improves model performance by leveraging unlabeled data. The method follows a four-step process:

```mermaid
graph TD
    Step1["Step 1: Train Teacher<br/>Train classifier on labeled data"]
    Step2["Step 2: Generate Pseudo-Labels<br/>Infer labels on unlabeled dataset"]
    Step3["Step 3: Train Noisy Student<br/>Train larger model with noise on combined data"]
    Step4["Step 4: Iterate<br/>Use student as new teacher"]
    
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    Step4 --> Step2
    
    Step1 -.-> Code1["local_scripts/*/run.sh<br/>main.py --mode=train"]
    Step2 -.-> Code2["local_scripts/*/predict.sh<br/>main.py --mode=predict"]
    Step3 -.-> Code3["local_scripts/*/run_offline.sh<br/>main.py --mode=train"]
    Step4 -.-> Code4["local_scripts/*/reassign.sh<br/>predict_label.py"]
```

**Key Principles:**

| Principle | Implementation |
|-----------|----------------|
| **Teacher generates pseudo-labels** | Teacher model runs inference on unlabeled data without noise ([main.py]() with `--mode=predict`) |
| **Student trains with noise** | Student model trains on combined labeled + pseudo-labeled data with RandAugment, dropout, and stochastic depth ([preprocessing.py]()) |
| **Student is larger than teacher** | Student uses larger EfficientNet variant (e.g., B1 vs B0) configured via `--model_name` flag |
| **Iterative refinement** | Improved student becomes new teacher, regenerates better pseudo-labels ([reassign.sh]()) |

The noise injection during student training prevents the student from simply memorizing the teacher's predictions, forcing it to learn more robust representations that generalize better.

**Sources:** [README.md:3-10]()

## Repository Structure

The codebase follows a three-tier architecture organized around dataset-specific workflows, core training components, and model definitions:

```mermaid
graph TB
    subgraph Documentation["Documentation & Entry Points"]
        README["README.md"]
        NOTEBOOK["noisystudent_svhn.ipynb"]
    end
    
    subgraph Scripts["Orchestration Scripts (local_scripts/)"]
        SVHN_DIR["svhn/<br/>prepro.sh, run.sh, predict.sh<br/>filter_unlabel.sh, reassign.sh"]
        IMGNET_DIR["imagenet/<br/>train.sh, eval.sh, predict.sh<br/>filter_unlabel.sh, reassign.sh"]
    end
    
    subgraph Core["Core Python Modules"]
        MAIN["main.py<br/>TPUEstimator training/eval/predict"]
        UTILS["utils.py<br/>LR scheduler, optimizer, TPU BN"]
        PREDICT_PY["predict_label.py<br/>Distributed prediction"]
        FILTER_PY["filter_unlabel.py<br/>Confidence filtering & balancing"]
    end
    
    subgraph Model["Model Architecture"]
        BUILDER["efficientnet_builder.py<br/>Model configuration & scaling"]
        EFFNET["efficientnet_model.py<br/>MBConv blocks implementation"]
    end
    
    subgraph Data["Data Pipeline"]
        INPUT["data_input.py<br/>TFRecord parsing & batching"]
        PREPROC["preprocessing.py<br/>RandAugment, noise injection"]
    end
    
    README --> SVHN_DIR
    README --> IMGNET_DIR
    NOTEBOOK --> MAIN
    
    SVHN_DIR --> MAIN
    IMGNET_DIR --> MAIN
    SVHN_DIR --> FILTER_PY
    IMGNET_DIR --> FILTER_PY
    
    MAIN --> UTILS
    MAIN --> BUILDER
    MAIN --> INPUT
    MAIN --> PREDICT_PY
    
    BUILDER --> EFFNET
    INPUT --> PREPROC
```

**Directory Layout:**

| Path | Purpose |
|------|---------|
| `local_scripts/svhn/` | Shell scripts for SVHN experiments |
| `local_scripts/imagenet/` | Shell scripts for ImageNet experiments |
| `*.py` (root) | Core Python modules for training, prediction, and filtering |
| `noisystudent_svhn.ipynb` | Interactive Colab notebook for SVHN experiments |

**Sources:** [README.md:14-90]()

## Key Components

### Orchestration Scripts

Shell scripts serve as the primary API for running experiments. Each dataset has parallel script sets:

```mermaid
graph LR
    subgraph SVHN["SVHN Scripts"]
        S_PREP["prepro.sh<br/>Setup & download"]
        S_RUN["run.sh<br/>Online training"]
        S_PRED["predict.sh<br/>Generate predictions"]
        S_FILT["filter_unlabel.sh<br/>Filter & balance"]
        S_REASS["reassign.sh<br/>Update labels"]
    end
    
    subgraph ImageNet["ImageNet Scripts"]
        I_TRAIN["train.sh<br/>Train model"]
        I_EVAL["eval.sh<br/>Evaluate model"]
        I_PRED["predict.sh<br/>Generate predictions"]
        I_FILT["filter_unlabel.sh<br/>Filter & balance"]
        I_REASS["reassign.sh<br/>Update labels"]
    end
    
    S_PREP --> S_RUN
    S_RUN --> S_PRED
    S_PRED --> S_FILT
    S_FILT --> S_REASS
    
    I_TRAIN --> I_EVAL
    I_EVAL --> I_PRED
    I_PRED --> I_FILT
    I_FILT --> I_REASS
```

**Sources:** [README.md:18-90]()

### Core Training Engine

The `main.py` module implements a TPUEstimator-based training loop that operates in three modes:

| Mode | Flag | Purpose | Output |
|------|------|---------|--------|
| **Train** | `--mode=train` | Train model on labeled + pseudo-labeled data | Model checkpoints |
| **Eval** | `--mode=eval` | Evaluate model accuracy on validation set | Accuracy metrics |
| **Predict** | `--mode=predict` | Generate predictions on unlabeled data | Prediction files |

The training engine coordinates:
- Model construction via `efficientnet_builder.build_model()`
- Data loading via `data_input.DataInput()`
- Optimization via `utils.build_optimizer()` and `utils.build_learning_rate()`
- TPU-specific features via `utils.TpuBatchNormalization()`

**Sources:** [README.md:18-90]()

### Model Architecture

EfficientNet models are constructed through a two-layer abstraction:

```mermaid
graph TD
    ModelName["Model Name<br/>'efficientnet-b0' to 'efficientnet-l2'"]
    
    Builder["efficientnet_builder.py"]
    Params["efficientnet_params()<br/>Returns width, depth, resolution"]
    RoundFilters["round_filters()<br/>Scale channel counts"]
    RoundRepeats["round_repeats()<br/>Scale block repetitions"]
    GlobalParams["GlobalParams<br/>dropout, stochastic_depth"]
    
    Model["efficientnet_model.py"]
    Stem["Stem: Conv3x3"]
    MBConv["MBConvBlock x N<br/>Expansion → DWConv → SE → Projection"]
    Head["Head: Conv1x1 → Pool → Dense"]
    
    ModelName --> Builder
    Builder --> Params
    Params --> RoundFilters
    Params --> RoundRepeats
    Params --> GlobalParams
    
    GlobalParams --> Model
    RoundFilters --> Model
    RoundRepeats --> Model
    
    Model --> Stem
    Model --> MBConv
    Model --> Head
```

For details on model variants and scaling strategies, see [EfficientNet Architecture](#7).

**Sources:** [README.md:58-59]()

### Data Processing Pipeline

The data pipeline transforms TFRecord files through multiple stages:

```mermaid
graph LR
    TFRecord["TFRecord Files<br/>labeled + unlabeled"]
    
    DataInput["data_input.DataInput"]
    Parse["Parse examples<br/>decode images"]
    
    Preproc["preprocessing.py"]
    RandAug["RandAugment<br/>magnitude varies by model"]
    
    Batch["Batching<br/>per-replica batch size"]
    
    TFRecord --> DataInput
    DataInput --> Parse
    Parse --> Preproc
    Preproc --> RandAug
    RandAug --> Batch
    Batch --> Training["main.py model_fn"]
```

For comprehensive documentation of the input pipeline, see [Data Input Pipeline](#6.3).

**Sources:** [README.md:1-104]()

### Prediction and Filtering System

Unlabeled data processing involves distributed prediction followed by confidence-based filtering:

```mermaid
graph TD
    Unlabeled["Unlabeled Data<br/>Split into 128 shards"]
    
    Predict["predict.sh<br/>Parallel execution across shards"]
    PredFiles["Prediction Files<br/>probabilities per sample"]
    
    Stats1["filter_unlabel.sh --only_get_stats=1<br/>Collect statistics per shard"]
    PrelimStats["prelim_stats_*.json"]
    
    Master["Master Job (shard_id=0)<br/>Aggregate & compute thresholds"]
    Threshold["threshold.json<br/>Per-class confidence cutoffs"]
    
    Stats0["filter_unlabel.sh --only_get_stats=0<br/>Apply thresholds & balance classes"]
    Filtered["Filtered TFRecords<br/>High-confidence samples"]
    
    Unlabeled --> Predict
    Predict --> PredFiles
    PredFiles --> Stats1
    Stats1 --> PrelimStats
    PrelimStats --> Master
    Master --> Threshold
    Threshold --> Stats0
    Stats0 --> Filtered
```

The filtering process ensures balanced class distribution and high-confidence pseudo-labels. For technical details, see [Data Filtering and Balancing](#3.3) and [Prediction and Filtering Systems](#6.4).

**Sources:** [README.md:29-50](), [README.md:68-89]()

## Supported Datasets

### SVHN (Street View House Numbers)

A smaller dataset (~73K training images, 10 classes) suitable for quick experimentation:

- **Accuracy improvement:** 97.9% (supervised) → 98.6% (with Noisy Student)
- **Execution modes:** Online (teacher predicts on-the-fly) and offline (pre-computed predictions)
- **Colab support:** Interactive notebook available for experimentation without infrastructure
- **Typical iteration time:** Minutes to hours depending on hardware

For complete SVHN workflows, see [SVHN Workflow](#4).

### ImageNet

A large-scale dataset (millions of images, 1000 classes) for production-scale experiments:

- **Accuracy improvement:** State-of-the-art 88.4% top-1 accuracy on ImageNet
- **Execution mode:** Offline only (distributed prediction required)
- **Parallelization:** Prediction across 128 shards for scalability
- **Model variants:** EfficientNet-B0 through EfficientNet-L2

Pre-trained ImageNet checkpoints are available at the [EfficientNet repository](https://github.com/tensorflow/tpu/tree/master/models/official/efficientnet#2-using-pretrained-efficientnet-checkpoints).

For complete ImageNet workflows, see [ImageNet Workflow](#5).

**Sources:** [README.md:12-16](), [README.md:54-90]()

## Execution Modes

The repository supports two execution modes for handling unlabeled data:

### Online Mode

Teacher model generates predictions during student training:

```mermaid
graph LR
    Training["Student Training Loop"]
    Batch["Unlabeled Batch"]
    Teacher["Teacher Model<br/>inference on batch"]
    PseudoLabel["Pseudo-Labels<br/>generated on-the-fly"]
    Student["Student Model<br/>trains on combined data"]
    
    Training --> Batch
    Batch --> Teacher
    Teacher --> PseudoLabel
    PseudoLabel --> Student
    Student --> Training
```

- **Advantages:** Simple setup, no storage overhead
- **Disadvantages:** Slower training (teacher inference overhead)
- **Use case:** SVHN experiments, quick iteration
- **Script:** [local_scripts/svhn/run.sh]()

### Offline Mode

Teacher predictions are pre-computed and stored:

```mermaid
graph LR
    Step1["1. Generate Predictions<br/>predict.sh"]
    Step2["2. Filter & Balance<br/>filter_unlabel.sh"]
    Step3["3. Train Student<br/>run_offline.sh"]
    
    Step1 --> PredFiles["Stored Prediction Files"]
    PredFiles --> Step2
    Step2 --> Filtered["Filtered TFRecords"]
    Filtered --> Step3
```

- **Advantages:** Faster training, predictions reusable across iterations
- **Disadvantages:** Storage overhead, multi-stage process
- **Use case:** ImageNet experiments, production workflows
- **Scripts:** [local_scripts/*/predict.sh](), [local_scripts/*/filter_unlabel.sh](), [local_scripts/*/run_offline.sh]()

**Sources:** [README.md:18-42](), [README.md:66-80]()

## Getting Started

The typical workflow for using this repository:

1. **Choose a dataset:** Start with [SVHN Quick Start with Colab](#2.1) for immediate experimentation, or [SVHN Local Setup](#2.2) / [ImageNet Setup](#2.3) for local infrastructure
2. **Understand the methodology:** Review [Core Concepts](#3) to understand the teacher-student paradigm and data filtering
3. **Run experiments:** Follow dataset-specific workflows ([SVHN Workflow](#4) or [ImageNet Workflow](#5))
4. **Customize models:** Explore [EfficientNet Architecture](#7) to select appropriate model variants
5. **Optimize for scale:** Review [Advanced Topics](#8) for TPU optimization and distributed training strategies

For command-line reference and configuration options, see [Reference](#9).

**Sources:** [README.md:1-104]()

## Citation and License

This implementation is based on the research paper:

```
@article{xie2019self,
  title={Self-training with Noisy Student improves ImageNet classification},
  author={Xie, Qizhe and Luong, Minh-Thang and Hovy, Eduard and Le, Quoc V},
  journal={arXiv preprint arXiv:1911.04252},
  year={2019}
}
```

**Note:** This is not an officially supported Google product.

**Sources:** [README.md:92-103]()

---

# Page: Getting Started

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

# Page: SVHN Quick Start with Colab

# SVHN Quick Start with Colab

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [noisystudent_svhn.ipynb](noisystudent_svhn.ipynb)

</details>



## Purpose and Scope

This page provides a step-by-step guide to running Noisy Student Training on the SVHN dataset using the interactive Colab notebook [`noisystudent_svhn.ipynb`](). This notebook offers an accessible entry point for experimenting with the Noisy Student methodology without requiring local infrastructure or TPU/GPU clusters. The notebook executes online training mode where the teacher model generates pseudo-labels on-the-fly during student training.

For local SVHN setup and offline training modes, see [SVHN Local Setup](#2.2). For detailed information about the underlying algorithm, see [Noisy Student Algorithm](#3.1). For comprehensive training engine documentation, see [Training Engine (main.py)](#6.1).

## Overview

The Colab notebook provides a simplified workflow that combines data preparation, teacher checkpoint download, and student training into a single interactive environment. It uses Google Colab's free GPU runtime to train a student model that improves SVHN classification accuracy from 97.9% (teacher baseline) to approximately 98.6%.

| Feature | Colab Notebook | Local Scripts |
|---------|---------------|---------------|
| Infrastructure Required | Free Colab GPU | Local GPU/TPU or cloud resources |
| Training Mode | Online (on-the-fly predictions) | Online or offline (pre-computed) |
| Data Preprocessing | Integrated | Separate shell script ([`local_scripts/svhn/prepro.sh`]()) |
| Iteration Support | Single training iteration | Full iterative pipeline with reassignment |
| Setup Complexity | Minimal (2 code cells) | Moderate (multiple shell scripts) |

**Sources:** [README.md:52](), [noisystudent_svhn.ipynb:1-122]()

## Notebook Structure

The notebook consists of three main sections, each implemented as an executable cell:

```mermaid
graph TD
    subgraph "Cell 1: Prerequisites"
        CLONE["git clone repository"]
        MKDIR["Create ckpt directory"]
        WGET["Download teacher checkpoint<br/>teacher_ckpt.tar.gz"]
        TAR["Extract checkpoint"]
        PROC["Run proc_svhn.py<br/>--task_name=svhn"]
    end
    
    subgraph "Cell 2: Training"
        TRAIN["main.py --mode=train<br/>with teacher_model_path"]
        SAVE["Save checkpoints to<br/>./ckpt/exp_1"]
    end
    
    subgraph "Cell 3: Evaluation"
        EVAL["main.py --mode=eval<br/>on test set"]
        METRICS["Report accuracy metrics"]
    end
    
    CLONE --> MKDIR
    MKDIR --> WGET
    WGET --> TAR
    TAR --> PROC
    PROC --> TRAIN
    TRAIN --> SAVE
    SAVE --> EVAL
    EVAL --> METRICS
```

**Diagram 1: Colab Notebook Execution Flow**

**Sources:** [noisystudent_svhn.ipynb:28-119]()

## Prerequisites Cell: Setup and Data Preparation

The first cell ([noisystudent_svhn.ipynb:34-43]()) executes four critical setup operations:

### Repository and Checkpoint Acquisition

```mermaid
graph LR
    subgraph "Remote Resources"
        GITHUB["GitHub Repository<br/>google-research/noisystudent"]
        GCS["Google Cloud Storage<br/>gs://noisystudent/ckpts/svhn/"]
    end
    
    subgraph "Local Colab Filesystem"
        REPO["noisystudent/<br/>source code"]
        CKPT_DIR["noisystudent/ckpt/<br/>checkpoint directory"]
        TEACHER["teacher_ckpt/<br/>model.ckpt files"]
        RAW["data/svhn/raw/<br/>downloaded datasets"]
        PROC["data/svhn/proc/<br/>processed TFRecords"]
    end
    
    GITHUB -->|"git clone"| REPO
    GCS -->|"wget + tar xzvf"| TEACHER
    TEACHER --> CKPT_DIR
    REPO -->|"proc_svhn.py"| RAW
    RAW -->|"processing"| PROC
```

**Diagram 2: Data and Checkpoint Acquisition Workflow**

### Data Processing

The `proc_svhn.py` script ([noisystudent_svhn.ipynb:40-43]()) performs these operations:

1. **Download SVHN datasets**: Automatically fetches training, test, and unlabeled (extra) splits from the official SVHN source
2. **Convert to TFRecords**: Transforms raw `.mat` files into TensorFlow's TFRecord format for efficient input pipeline processing
3. **Create directory structure**: Establishes the expected layout under `data/svhn/proc/` with separate subdirectories for labeled and unlabeled data

The processed data structure matches the format expected by `data_input.DataInput` ([6.3](#6.3)), which parses TFRecords during training.

**Sources:** [noisystudent_svhn.ipynb:34-43]()

## Training Cell: Student Model Training

The training cell ([noisystudent_svhn.ipynb:67-86]()) invokes `main.py` with configuration parameters that implement online Noisy Student Training:

```mermaid
graph TD
    subgraph "Configuration Parameters"
        MODEL["--model_name=efficientnet-b0<br/>Base architecture"]
        HARDWARE["--use_tpu=False<br/>--use_bfloat16=False<br/>GPU mode"]
        TASK["--task_name=svhn<br/>Dataset identifier"]
        BATCH["--train_batch_size=128"]
        UNLABEL["--unlabel_ratio=5<br/>5:1 unlabeled:labeled"]
    end
    
    subgraph "Teacher Configuration"
        TEACHER_MODEL["--teacher_model_name=efficientnet-b0"]
        TEACHER_PATH["--teacher_model_path=<br/>ckpt/teacher_ckpt/model.ckpt"]
        SOFTMAX_TEMP["--teacher_softmax_temp=1<br/>No temperature scaling"]
    end
    
    subgraph "Augmentation Configuration"
        AUG_NAME["--augment_name=v1<br/>RandAugment"]
        RANDAUG_MAG["--randaug_mag=5<br/>Magnitude parameter"]
    end
    
    subgraph "Optimization Configuration"
        LR["--final_base_lr=0.0002"]
        DECAY["--weight_decay=1e-4"]
    end
    
    subgraph "main.py Execution"
        INIT["Initialize TPUEstimator"]
        LOAD_TEACHER["Load teacher weights<br/>utils.init_from_ckpt"]
        DATA_PIPELINE["Setup data_input.DataInput<br/>with online prediction"]
        TRAIN_LOOP["Training loop<br/>labeled + pseudo-labeled"]
        SAVE_CKPT["Save checkpoints<br/>every 1000 steps"]
    end
    
    MODEL --> INIT
    HARDWARE --> INIT
    TASK --> INIT
    BATCH --> INIT
    UNLABEL --> DATA_PIPELINE
    TEACHER_MODEL --> LOAD_TEACHER
    TEACHER_PATH --> LOAD_TEACHER
    SOFTMAX_TEMP --> DATA_PIPELINE
    AUG_NAME --> DATA_PIPELINE
    RANDAUG_MAG --> DATA_PIPELINE
    LR --> TRAIN_LOOP
    DECAY --> TRAIN_LOOP
    
    INIT --> LOAD_TEACHER
    LOAD_TEACHER --> DATA_PIPELINE
    DATA_PIPELINE --> TRAIN_LOOP
    TRAIN_LOOP --> SAVE_CKPT
```

**Diagram 3: Training Cell Configuration and Execution Flow**

### Key Parameters Explained

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `--model_name` | `efficientnet-b0` | Student model architecture (larger than teacher is typical, but same size used for SVHN demo) |
| `--unlabel_ratio` | `5` | Samples 5 unlabeled batches for every 1 labeled batch |
| `--teacher_model_path` | `ckpt/teacher_ckpt/model.ckpt` | Pre-trained teacher checkpoint (97.9% accuracy) loaded via `utils.init_from_ckpt` |
| `--augment_name` | `v1` | RandAugment policy (see `preprocessing.py` for implementation) |
| `--randaug_mag` | `5` | RandAugment magnitude (lower than ImageNet due to smaller model) |
| `--teacher_softmax_temp` | `1` | No temperature scaling (standard softmax) for pseudo-label generation |
| `--train_batch_size` | `128` | Batch size per training step |
| `--iterations_per_loop` | `1000` | Number of steps per TPUEstimator training loop |

### Online Prediction Mode

The notebook uses **online prediction mode**, where the teacher model is loaded into memory and generates pseudo-labels on-the-fly for each unlabeled batch. This approach:

- **Simplifies workflow**: No separate prediction and filtering steps required
- **Reduces disk I/O**: Pseudo-labels are not written to disk
- **Increases memory usage**: Both teacher and student models reside in memory simultaneously
- **Suitable for SVHN scale**: The small dataset size (73K training images) makes online prediction feasible

The data pipeline in `data_input.DataInput` handles the online prediction by calling the teacher model's forward pass for unlabeled samples before feeding them to the student. See [SVHN Training Modes](#4.2) for comparison with offline mode.

**Sources:** [noisystudent_svhn.ipynb:67-86](), [README.md:14-25]()

## Evaluation Cell: Model Assessment

The evaluation cell ([noisystudent_svhn.ipynb:109-116]()) runs `main.py` in evaluation mode to assess the trained student model on the SVHN test set:

```mermaid
graph LR
    subgraph "Evaluation Configuration"
        MODE["--mode=eval"]
        MODEL_DIR["--model_dir=./ckpt/exp_1<br/>Student checkpoint location"]
        DATA_DIR["--label_data_dir=./data/svhn/proc<br/>Test set location"]
        MODEL_NAME["--model_name=efficientnet-b0"]
    end
    
    subgraph "main.py Evaluation"
        LOAD_CKPT["Load latest checkpoint<br/>from model_dir"]
        BUILD_MODEL["Build EfficientNet-B0<br/>via efficientnet_builder"]
        TEST_DATA["Load test set TFRecords<br/>via data_input.DataInput"]
        INFERENCE["Run inference on test set"]
        METRICS["Compute accuracy metrics"]
        LOG["Log results to stdout"]
    end
    
    MODE --> LOAD_CKPT
    MODEL_DIR --> LOAD_CKPT
    DATA_DIR --> TEST_DATA
    MODEL_NAME --> BUILD_MODEL
    
    LOAD_CKPT --> BUILD_MODEL
    BUILD_MODEL --> TEST_DATA
    TEST_DATA --> INFERENCE
    INFERENCE --> METRICS
    METRICS --> LOG
```

**Diagram 4: Evaluation Workflow**

### Expected Results

When executed on Colab's GPU runtime, the notebook should produce:

| Metric | Value | Context |
|--------|-------|---------|
| Student Accuracy | 98.6% ± 0.1% | Target accuracy after Noisy Student Training |
| Teacher Baseline | 97.9% | Pre-trained teacher checkpoint accuracy |
| Improvement | +0.7% | Absolute accuracy gain from semi-supervised learning |
| Training Time | ~2-3 hours | Approximate duration on Colab GPU (varies by queue) |

The evaluation logs output to stdout and include per-class accuracy breakdowns.

**Sources:** [noisystudent_svhn.ipynb:109-116](), [README.md:16]()

## Bridging to Core Components

The Colab notebook abstracts away the complexity of the shell script workflows by directly invoking core Python modules. Understanding the mapping between notebook cells and the underlying system components is essential for extending the notebook or troubleshooting issues:

```mermaid
graph TD
    subgraph "Colab Notebook Interface"
        CELL1["Prerequisites Cell"]
        CELL2["Training Cell"]
        CELL3["Evaluation Cell"]
    end
    
    subgraph "Python Modules"
        PROC_SVHN["proc_svhn.py<br/>Data preprocessing"]
        MAIN["main.py<br/>Central training/eval dispatcher"]
        DATA_INPUT["data_input.py<br/>DataInput class"]
        UTILS["utils.py<br/>init_from_ckpt, optimizers"]
        BUILDER["efficientnet_builder.py<br/>efficientnet_params"]
        MODEL["efficientnet_model.py<br/>EfficientNet class"]
        PREPROC["preprocessing.py<br/>preprocess_image, RandAugment"]
    end
    
    subgraph "Shell Scripts (Not Used)"
        PREPRO_SH["local_scripts/svhn/prepro.sh"]
        RUN_SH["local_scripts/svhn/run.sh"]
        EVAL_SH["eval.sh (ImageNet only)"]
    end
    
    CELL1 -->|"python proc_svhn.py"| PROC_SVHN
    CELL2 -->|"python main.py --mode=train"| MAIN
    CELL3 -->|"python main.py --mode=eval"| MAIN
    
    MAIN -->|"Loads teacher checkpoint"| UTILS
    MAIN -->|"Builds model"| BUILDER
    MAIN -->|"Creates input pipeline"| DATA_INPUT
    BUILDER --> MODEL
    DATA_INPUT --> PREPROC
    
    CELL1 -.->|"Equivalent to"| PREPRO_SH
    CELL2 -.->|"Equivalent to"| RUN_SH
    CELL3 -.->|"Equivalent to"| EVAL_SH
```

**Diagram 5: Notebook-to-Code Component Mapping**

### Direct Module Invocation vs Shell Scripts

The notebook directly invokes Python modules instead of using shell scripts, which provides:

1. **Transparency**: All parameters visible in single code cells rather than hidden in scripts
2. **Debuggability**: Can add print statements or breakpoints directly in notebook cells
3. **Flexibility**: Easy to modify parameters for experimentation without editing scripts
4. **Colab compatibility**: Shell scripts assume local filesystem structure; notebook adapts to Colab environment

The shell script equivalents provide the same functionality but require local infrastructure setup. The table below maps notebook operations to their shell script counterparts:

| Notebook Cell | Equivalent Shell Script | Key Difference |
|---------------|------------------------|----------------|
| Prerequisites ([noisystudent_svhn.ipynb:34-43]()) | [`local_scripts/svhn/prepro.sh`]() | Notebook uses direct Python invocation; script uses bash wrapper |
| Training ([noisystudent_svhn.ipynb:67-86]()) | [`local_scripts/svhn/run.sh`]() | Same parameters but notebook explicitly sets `--use_tpu=False` |
| Evaluation ([noisystudent_svhn.ipynb:109-116]()) | Integrated in [`local_scripts/svhn/run.sh`]() | Shell script combines training and evaluation; notebook separates them |

**Sources:** [noisystudent_svhn.ipynb:1-122](), [README.md:14-53]()

## Runtime Configuration Details

### Hardware Settings

The notebook configures the training engine for Colab's GPU environment:

```
--use_tpu=False          # Disables TPU-specific optimizations
--use_bfloat16=False     # Uses float32 instead of bfloat16
```

These settings ensure compatibility with Colab's GPU runtime. When `--use_tpu=False`, the `main.py` module ([6.1](#6.1)):
- Uses `tf.estimator.Estimator` instead of `tf.contrib.tpu.TPUEstimator`
- Applies standard batch normalization instead of `utils.TpuBatchNormalization`
- Skips data transposition optimizations specific to TPU memory layout

### Data Pipeline Configuration

The unlabeled data path and ratio determine how much pseudo-labeled data is incorporated:

```
--unlabel_data_dir=./data/svhn/proc/unlabeled    # Path to extra SVHN split (531K images)
--unlabel_ratio=5                                 # 5 unlabeled batches per 1 labeled batch
```

With `--train_batch_size=128`, each training step processes:
- 128 labeled images (from training split)
- 640 pseudo-labeled images (5 × 128, from extra split)
- Total: 768 images per step

The `data_input.DataInput` class ([6.3](#6.3)) handles the interleaving of labeled and unlabeled batches, applying augmentation via `preprocessing.preprocess_image`.

**Sources:** [noisystudent_svhn.ipynb:67-86]()

## Limitations and Extensions

### Current Limitations

The Colab notebook implements a **single iteration** of Noisy Student Training:

1. **No iterative refinement**: The notebook does not implement the reassignment loop (step 4 of the algorithm in [README.md:6-10]())
2. **Fixed teacher model**: Always uses the pre-trained 97.9% accuracy checkpoint
3. **No filtering**: Online mode skips the confidence-based filtering step that offline mode provides
4. **Memory constraints**: Colab's GPU has limited memory; cannot scale to larger models (EfficientNet-B1+)
5. **Time limits**: Colab sessions terminate after inactivity or maximum runtime

### Extending to Multiple Iterations

To implement iterative refinement within Colab:

1. **Save the student checkpoint**: The training cell already saves to `./ckpt/exp_1`
2. **Copy checkpoint to teacher path**: After training completes, copy the student checkpoint to a new teacher directory
3. **Modify training cell**: Update `--teacher_model_path` to point to the new checkpoint
4. **Re-run training cell**: This trains a new student using the improved teacher
5. **Repeat**: Continue for additional iterations

This manual iteration process approximates the automated `reassign.sh` workflow used in local scripts. See [SVHN Label Reassignment](#4.4) for the full automated pipeline.

### Scaling to Larger Models

To train larger EfficientNet variants (B1-B7):

1. **Upgrade Colab runtime**: Use Colab Pro for higher memory limits
2. **Reduce batch size**: Lower `--train_batch_size` to fit larger models in memory
3. **Adjust augmentation**: Increase `--randaug_mag` for larger models (see [EfficientNet Model Scaling](#7.1))
4. **Increase unlabel ratio**: Larger models benefit from higher ratios (3:1 or 7:1)
5. **Extend training time**: Larger models require more steps to converge

However, for serious large-scale experiments, transitioning to local infrastructure or cloud TPUs is recommended. See [ImageNet Setup](#2.3) for large-scale configuration.

**Sources:** [noisystudent_svhn.ipynb:1-122](), [README.md:1-53]()

## Troubleshooting

### Common Issues

| Issue | Cause | Solution |
|-------|-------|---------|
| `ModuleNotFoundError: No module named 'noisystudent'` | Working directory not set correctly | Ensure all commands include `cd noisystudent &&` prefix |
| `tf.errors.OutOfMemoryError` | Batch size too large for GPU | Reduce `--train_batch_size` to 64 or 32 |
| `FileNotFoundError: teacher_ckpt` | Checkpoint download failed | Re-run prerequisites cell; check network connection |
| Training stalls at 0% accuracy | Data preprocessing incomplete | Verify `proc_svhn.py` completed without errors |
| Session disconnected during training | Colab idle timeout | Keep browser tab active; use Colab Pro for longer runtimes |

### Verification Steps

To verify the notebook executed correctly:

1. **Check checkpoint existence**: Verify `./ckpt/exp_1/model.ckpt-*` files exist after training
2. **Inspect logs**: Training should show gradually increasing accuracy over ~1000-2000 steps
3. **Validate data**: Run `!ls data/svhn/proc` to confirm TFRecord files were created
4. **Test teacher**: Can run evaluation cell with `--model_dir=ckpt/teacher_ckpt` to verify teacher accuracy (should be 97.9%)

**Sources:** [noisystudent_svhn.ipynb:1-122]()

## Next Steps

After successfully running the Colab notebook:

1. **Experiment with hyperparameters**: Modify augmentation magnitude, unlabeled ratio, or learning rate to observe effects
2. **Implement manual iteration**: Follow the extension guide above to perform multiple teacher-student iterations
3. **Transition to local setup**: For more control and offline mode, see [SVHN Local Setup](#2.2)
4. **Understand the algorithm**: Read [Noisy Student Algorithm](#3.1) for theoretical foundations
5. **Scale to ImageNet**: For large-scale experiments, see [ImageNet Setup](#2.3)
6. **Explore filtering**: Understand how offline mode improves quality via [Data Filtering and Balancing](#3.3)

The Colab notebook provides a foundation for understanding Noisy Student Training. For production deployments or research requiring multiple iterations, the local scripts ([2.2](#2.2)) provide the full automated pipeline.

**Sources:** [README.md:1-104](), [noisystudent_svhn.ipynb:1-122]()

---

# Page: SVHN Local Setup

# SVHN Local Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [local_scripts/svhn/prepro.sh](local_scripts/svhn/prepro.sh)

</details>



This page explains how to set up and run SVHN (Street View House Numbers) experiments on local infrastructure. It covers data preprocessing, directory setup, and downloading the initial teacher model checkpoint. For an interactive Colab-based alternative that requires no local setup, see [SVHN Quick Start with Colab](#2.1). For details on the complete training workflow after setup, see [SVHN Workflow](#4).

## Purpose and Scope

This guide covers the **initial setup phase** for running Noisy Student Training experiments on SVHN locally. Specifically, it documents:

- Setting up the required directory structure
- Running the preprocessing script to download and convert SVHN data
- Downloading the pre-trained teacher model checkpoint
- Verifying the setup before training

After completing this setup, you can proceed to training modes covered in [SVHN Training Modes](#4.2).

## Prerequisites

Before running the SVHN local setup, ensure you have:

| Requirement | Description |
|-------------|-------------|
| **Python 3.x** | TensorFlow and data processing dependencies |
| **TensorFlow** | For model training and inference |
| **wget** | For downloading teacher checkpoint (or use `curl`) |
| **tar** | For extracting compressed archives |
| **Disk Space** | ~500 MB for SVHN data and checkpoints |
| **Network Access** | To download data from Google Cloud Storage |

The setup scripts assume you are running from the repository root directory.

## Directory Structure

The preprocessing script creates and populates the following directory structure:

```
noisystudent/
├── data/
│   └── svhn/
│       ├── raw/          # Downloaded SVHN .mat files
│       └── proc/         # Processed TFRecord files
└── ckpt/
    └── teacher_ckpt/     # Pre-trained teacher model
        ├── checkpoint
        ├── model.ckpt-*.data-*
        ├── model.ckpt-*.index
        └── model.ckpt-*.meta
```

The `data/svhn/raw/` directory will contain the original SVHN dataset in MATLAB `.mat` format, while `data/svhn/proc/` will contain the converted TFRecord files used for training.

Sources: [local_scripts/svhn/prepro.sh:16-25]()

## Preprocessing Pipeline Overview

The SVHN setup involves two main stages: data conversion and checkpoint download. The following diagram shows the complete preprocessing workflow:

**Diagram: SVHN Preprocessing Workflow**

```mermaid
graph TD
    START["Start prepro.sh"] --> PROC_SVHN["Execute proc_svhn.py"]
    
    PROC_SVHN --> RAW_DOWNLOAD["Download SVHN .mat files<br/>to data/svhn/raw/"]
    RAW_DOWNLOAD --> CONVERT["Convert .mat to TFRecords<br/>output to data/svhn/proc/"]
    
    CONVERT --> MKDIR["Create ckpt/ directory"]
    MKDIR --> WGET["wget teacher_ckpt.tar.gz<br/>from GCS"]
    WGET --> EXTRACT["tar xzvf teacher_ckpt.tar.gz<br/>in ckpt/"]
    
    EXTRACT --> VERIFY["Verify Setup:<br/>- TFRecords exist<br/>- Checkpoint files present"]
    VERIFY --> DONE["Setup Complete"]
    
    subgraph "Data Processing"
        PROC_SVHN
        RAW_DOWNLOAD
        CONVERT
    end
    
    subgraph "Checkpoint Setup"
        MKDIR
        WGET
        EXTRACT
    end
```

Sources: [local_scripts/svhn/prepro.sh:1-26](), [README.md:18-20]()

## Running the Preprocessing Script

Execute the preprocessing script from the repository root:

```bash
bash local_scripts/svhn/prepro.sh
```

This script performs the following operations sequentially:

### Step 1: Data Conversion via proc_svhn.py

The script invokes `proc_svhn.py` with specific configuration:

```bash
python proc_svhn.py \
  --task_name=svhn \
  --raw_data_dir=data/svhn/raw \
  --output_dir=data/svhn/proc
```

**Key Arguments:**

| Argument | Value | Purpose |
|----------|-------|---------|
| `--task_name` | `svhn` | Specifies the dataset type |
| `--raw_data_dir` | `data/svhn/raw` | Directory for downloaded .mat files |
| `--output_dir` | `data/svhn/proc` | Output directory for TFRecord files |

The `proc_svhn.py` module handles downloading the SVHN dataset from the official source and converting it to TensorFlow's TFRecord format with proper image preprocessing and label encoding.

Sources: [local_scripts/svhn/prepro.sh:18-21]()

### Step 2: Teacher Checkpoint Download

After data processing completes, the script downloads and extracts the pre-trained teacher model:

```bash
mkdir ckpt
wget https://storage.googleapis.com/noisystudent/ckpts/svhn/teacher_ckpt.tar.gz \
  -O ckpt/teacher_ckpt.tar.gz
cd ckpt && tar xzvf teacher_ckpt.tar.gz
```

The teacher checkpoint is a supervised model trained on labeled SVHN data achieving **97.9% accuracy**. This serves as the starting point for Noisy Student Training, which improves accuracy to 98.6%.

Sources: [local_scripts/svhn/prepro.sh:23-25](), [README.md:15-16]()

## Script Execution Details

**Diagram: prepro.sh Execution Flow**

```mermaid
graph LR
    PREPRO["prepro.sh"] --> SET_DIR["Set data_dir=data"]
    SET_DIR --> INVOKE_PROC["Invoke proc_svhn.py<br/>with CLI args"]
    
    INVOKE_PROC --> PROC_MODULE["proc_svhn.py module"]
    PROC_MODULE --> DOWNLOAD_MAT["Download .mat files"]
    PROC_MODULE --> PARSE_MAT["Parse MATLAB format"]
    PROC_MODULE --> WRITE_TF["Write TFRecord files"]
    
    INVOKE_PROC --> CREATE_CKPT["mkdir ckpt"]
    CREATE_CKPT --> WGET_CMD["wget from GCS"]
    WGET_CMD --> TAR_CMD["tar xzvf extraction"]
    
    WRITE_TF --> FILES_PROC["data/svhn/proc/<br/>train.tfrecord<br/>test.tfrecord"]
    TAR_CMD --> FILES_CKPT["ckpt/teacher_ckpt/<br/>checkpoint<br/>model.ckpt-*"]
```

Sources: [local_scripts/svhn/prepro.sh:1-26]()

## Output Files and Verification

After successful execution, verify the following files exist:

### Data Files

The `data/svhn/proc/` directory should contain TFRecord files for training and evaluation:

```
data/svhn/proc/
├── train.tfrecord      # Labeled training data
├── test.tfrecord       # Test data for evaluation
└── unlabeled.tfrecord  # Unlabeled data for semi-supervised learning
```

These TFRecord files contain serialized `tf.train.Example` protos with image data and labels (for labeled data) or just images (for unlabeled data).

### Checkpoint Files

The `ckpt/teacher_ckpt/` directory should contain TensorFlow checkpoint files:

```
ckpt/teacher_ckpt/
├── checkpoint                    # Checkpoint metadata
├── model.ckpt-<step>.data-*     # Model weights
├── model.ckpt-<step>.index      # Checkpoint index
└── model.ckpt-<step>.meta       # Graph structure
```

**Verification Commands:**

```bash
# Check TFRecord files exist
ls -lh data/svhn/proc/*.tfrecord

# Check checkpoint files exist
ls -lh ckpt/teacher_ckpt/model.ckpt-*

# Verify checkpoint is loadable (optional)
python -c "import tensorflow as tf; \
  tf.train.latest_checkpoint('ckpt/teacher_ckpt')"
```

Sources: [local_scripts/svhn/prepro.sh:16-25]()

## Data Statistics

The SVHN dataset processed by this script contains:

| Split | Description | Approximate Size |
|-------|-------------|------------------|
| **Labeled Training** | Digit images with ground truth labels | ~73,000 images |
| **Test** | Evaluation set with ground truth labels | ~26,000 images |
| **Unlabeled** | Extra training images without labels | ~531,000 images |

The unlabeled data is used during Noisy Student Training to generate pseudo-labels and improve model performance beyond what's achievable with labeled data alone.

Sources: [README.md:14-16]()

## Teacher Model Architecture

The downloaded teacher checkpoint uses the **EfficientNet-B0** architecture configured for SVHN (10 classes for digits 0-9). Key specifications:

| Property | Value |
|----------|-------|
| **Model Variant** | EfficientNet-B0 |
| **Input Resolution** | 32x32 (SVHN native resolution) |
| **Number of Classes** | 10 (digits 0-9) |
| **Accuracy** | 97.9% on SVHN test set |
| **Training Data** | Labeled SVHN only (supervised) |

This teacher model will be used in two ways:
1. **For online training mode**: Generates predictions on-the-fly during student training ([run.sh](#4.2))
2. **For offline training mode**: Pre-generates predictions that are stored and filtered ([predict.sh](#4.3))

Sources: [README.md:15-20]()

## Troubleshooting

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| **wget: command not found** | `wget` not installed | Install via `apt-get install wget` or use `curl -O` instead |
| **Permission denied** | Script not executable | Run `chmod +x local_scripts/svhn/prepro.sh` |
| **Network timeout** | Slow/interrupted download | Re-run the script; it will resume downloads |
| **Disk space error** | Insufficient space | Ensure at least 1GB free space |
| **proc_svhn.py not found** | Not in repo root | Change to repository root directory before running |

### Manual Checkpoint Download

If `wget` fails, manually download and extract the checkpoint:

```bash
# Using curl instead of wget
curl -L -o ckpt/teacher_ckpt.tar.gz \
  https://storage.googleapis.com/noisystudent/ckpts/svhn/teacher_ckpt.tar.gz

# Extract
cd ckpt && tar xzvf teacher_ckpt.tar.gz && cd ..
```

Sources: [local_scripts/svhn/prepro.sh:23-25]()

## Next Steps

After completing the setup, you can proceed with training:

1. **Online Training Mode** (fastest for experimentation): See [SVHN Training Modes](#4.2) and run `bash local_scripts/svhn/run.sh`
   
2. **Offline Training Mode** (recommended for multiple iterations): 
   - Generate predictions: [SVHN Prediction and Filtering](#4.3)
   - Filter and balance data: `bash local_scripts/svhn/filter_unlabel.sh`
   - Train with stored predictions: `bash local_scripts/svhn/run_offline.sh`

3. **Iterative Improvement**: After training a better student model, use [SVHN Label Reassignment](#4.4) to regenerate higher-quality pseudo-labels.

For understanding the complete workflow, see [SVHN Workflow](#4) which covers all stages from preprocessing to iterative refinement.

Sources: [README.md:18-50]()

## Configuration Reference

The preprocessing script uses these default configurations:

**File Paths:**

| Variable | Default Value | Configurable |
|----------|---------------|--------------|
| `data_dir` | `data` | Modify in [prepro.sh:16]() |
| `raw_data_dir` | `data/svhn/raw` | CLI arg to `proc_svhn.py` |
| `output_dir` | `data/svhn/proc` | CLI arg to `proc_svhn.py` |
| Checkpoint URL | `gs://noisystudent/ckpts/svhn/teacher_ckpt.tar.gz` | Hardcoded in [prepro.sh:24]() |

**To customize paths**, edit the script directly or copy and modify it for your environment.

Sources: [local_scripts/svhn/prepro.sh:16-25]()

---

# Page: ImageNet Setup

# ImageNet Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [local_scripts/imagenet/train.sh](local_scripts/imagenet/train.sh)

</details>



This document provides setup instructions for running Noisy Student Training experiments on the ImageNet dataset. It covers data preparation, directory structure requirements, and configuration parameters needed before executing the training pipeline. For detailed workflow execution steps, see [ImageNet Workflow](#5). For SVHN setup, see [SVHN Local Setup](#2.2).

## Prerequisites

ImageNet experiments require significant computational resources and storage capacity. The setup assumes:

- Access to TPU/GPU infrastructure (TPU recommended for large-scale training)
- ImageNet dataset in TFRecord format (both labeled training data and unlabeled data)
- Pre-trained teacher model checkpoint (or ability to train initial teacher)
- Storage capacity for multiple large model checkpoints (~1-10GB per checkpoint depending on model size)
- Python environment with TensorFlow installed (see [main.py:1-50]() for imports)

Sources: [README.md:54-90](), [local_scripts/imagenet/train.sh:1-77]()

## Directory Structure

The ImageNet setup requires a specific directory organization for data, checkpoints, and outputs:

```mermaid
graph TB
    subgraph "Data Directories"
        LABEL["label_data_dir<br/>(Required: labeled ImageNet TFRecords)"]
        UNLABEL["unlabel_data_dir<br/>(Required: unlabeled ImageNet TFRecords)"]
    end
    
    subgraph "Checkpoint Directories"
        TEACHER["teacher_model_path<br/>(Pre-trained teacher checkpoint)"]
        MODEL["model_dir<br/>(Output: student model checkpoints)"]
    end
    
    subgraph "Prediction Outputs"
        PRED_DIR["prediction_dir<br/>(Distributed predictions in shards)"]
        FILTER_DIR["filtered_output_dir<br/>(Filtered TFRecords after thresholding)"]
    end
    
    LABEL --> MODEL
    UNLABEL --> PRED_DIR
    TEACHER --> MODEL
    PRED_DIR --> FILTER_DIR
    FILTER_DIR --> MODEL
```

### Required Path Variables

The following path variables must be configured before training:

| Variable | Description | Usage | Example |
|----------|-------------|-------|---------|
| `label_data_dir` | Directory containing labeled ImageNet TFRecords | Training on original labeled data | `/path/to/imagenet/train-*` |
| `unlabel_data_dir` | Directory containing unlabeled ImageNet TFRecords | Pseudo-labeling for semi-supervised learning | `/path/to/imagenet/unlabeled-*` |
| `model_dir` | Output directory for student model checkpoints | Stores trained model weights and summaries | `./ckpt/imagenet` |
| `teacher_model_path` | Path to pre-trained teacher checkpoint | Initialization or pseudo-label generation | `/path/to/teacher/model.ckpt` |

Sources: [local_scripts/imagenet/train.sh:17-35]()

## Data Preparation

### TFRecord Format

Both labeled and unlabeled data must be in TFRecord format with the expected schema parsed by [data_input.py](). Each record should contain:

- `image/encoded`: JPEG-encoded image bytes
- `image/class/label`: Integer class label (0-999 for ImageNet-1K)
- `image/height`: Image height
- `image/width`: Image width

### Data Sharding

For distributed prediction and filtering, data should be sharded into multiple files. The codebase uses **128 shards** by default:

```mermaid
graph LR
    subgraph "Labeled Data"
        L1["train-00000-of-01024"]
        L2["train-00001-of-01024"]
        L3["..."]
        L4["train-01023-of-01024"]
    end
    
    subgraph "Unlabeled Data"
        U1["unlabeled-00000-of-00128"]
        U2["unlabeled-00001-of-00128"]
        U3["..."]
        U4["unlabeled-00127-of-00128"]
    end
    
    subgraph "Processing Scripts"
        PREDICT["predict.sh<br/>Processes shards in parallel"]
        FILTER["filter_unlabel.sh<br/>Aggregates statistics"]
    end
    
    U1 --> PREDICT
    U2 --> PREDICT
    U4 --> PREDICT
    PREDICT --> FILTER
```

The sharding enables parallel processing across multiple workers during prediction and filtering phases. See [ImageNet Distributed Prediction](#5.2) for execution details.

Sources: [README.md:69-76]()

## Model Configuration

### Model Variant Selection

ImageNet experiments support multiple EfficientNet variants (B0-B7, L2). The `model_name` parameter determines model architecture, scaling coefficients, and default hyperparameters:

| Model | Width Multiplier | Depth Multiplier | Resolution | Params | Use Case |
|-------|------------------|------------------|------------|--------|----------|
| `efficientnet-b0` | 1.0 | 1.0 | 224 | 5.3M | Small-scale experiments, teacher initialization |
| `efficientnet-b1` | 1.0 | 1.1 | 240 | 7.8M | First student iteration |
| `efficientnet-b2` | 1.1 | 1.2 | 260 | 9.2M | Intermediate student |
| `efficientnet-b3` | 1.2 | 1.4 | 300 | 12M | Intermediate student |
| `efficientnet-b4` | 1.4 | 1.8 | 380 | 19M | Advanced student |
| `efficientnet-b5` | 1.6 | 2.2 | 456 | 30M | Large-scale student |
| `efficientnet-b6` | 1.8 | 2.6 | 528 | 43M | Very large student |
| `efficientnet-b7` | 2.0 | 3.1 | 600 | 66M | Largest student |

The model variant is specified via the `--model_name` flag in [local_scripts/imagenet/train.sh:29]().

Sources: [local_scripts/imagenet/train.sh:37-76]()

### Hyperparameter Configuration by Model Size

Different model sizes require different training configurations. The following table shows recommended settings:

| Parameter | B0 | B1 | B2 | B3 | B4 | B5 | B6 | B7 |
|-----------|----|----|----|----|----|----|----|----|
| `unlabel_ratio` | 1 | 3 | 3 | 3 | 3 | 3 | 3 | 3 |
| `train_ratio` | 2 | 2 | 2 | 2 | 2 | - | - | - |
| `augment_name` | - | - | v1 | v1 | v1 | v1 | v1 | v1 |
| `randaug_mag` | - | - | 6 | 12 | 15 | 18 | 24 | 27 |

**Parameter Definitions:**
- `unlabel_ratio`: Ratio of unlabeled to labeled data in each training batch. Higher ratios leverage more pseudo-labeled data.
- `train_ratio`: Multiplier for training epochs relative to baseline.
- `augment_name`: Augmentation strategy (`v1` enables RandAugment).
- `randaug_mag`: RandAugment magnitude (0-30). Higher values apply stronger augmentations.

**Key Observations:**
- B0 uses minimal augmentation and lower unlabeled ratio (1:1) for faster training
- B1+ increase unlabeled ratio to 3:1 to better utilize pseudo-labeled data
- B2+ require explicit RandAugment with magnitude scaling with model size
- Larger models need stronger augmentation to prevent overfitting to teacher predictions

Sources: [local_scripts/imagenet/train.sh:37-76]()

## Training Script Configuration

The primary training script is [local_scripts/imagenet/train.sh](). Before execution, modify the following variables:

```mermaid
graph TB
    subgraph "Required Configuration"
        VAR1["model_dir<br/>(line 17)"]
        VAR2["label_data_dir<br/>(line 18)"]
        VAR3["unlabel_data_dir<br/>(line 19)"]
        VAR4["model_name<br/>(line 20)"]
        VAR5["teacher_model_path<br/>(line 21)"]
    end
    
    subgraph "main.py Execution"
        MAIN["python main.py"]
        FLAG1["--model_name"]
        FLAG2["--label_data_dir"]
        FLAG3["--unlabel_data_dir"]
        FLAG4["--teacher_model_path"]
        FLAG5["--mode=train"]
    end
    
    subgraph "Optional Model-Specific Flags"
        OPT1["--unlabel_ratio"]
        OPT2["--train_ratio"]
        OPT3["--augment_name"]
        OPT4["--randaug_mag"]
    end
    
    VAR4 --> FLAG1
    VAR2 --> FLAG2
    VAR3 --> FLAG3
    VAR5 --> FLAG4
    
    FLAG1 --> MAIN
    FLAG2 --> MAIN
    FLAG3 --> MAIN
    FLAG4 --> MAIN
    FLAG5 --> MAIN
    
    OPT1 --> MAIN
    OPT2 --> MAIN
    OPT3 --> MAIN
    OPT4 --> MAIN
```

### Configuration Steps

1. **Set Base Paths** ([local_scripts/imagenet/train.sh:17-21]()):
   ```bash
   model_dir=./ckpt/imagenet
   label_data_dir=/path/to/imagenet/train-*
   unlabel_data_dir=/path/to/imagenet/unlabeled-*
   model_name=efficientnet-b1
   teacher_model_path=/path/to/teacher/model.ckpt
   ```

2. **Select Model-Specific Configuration** ([local_scripts/imagenet/train.sh:37-76]()):
   - Uncomment the section matching your chosen `model_name`
   - For example, for B1, uncomment lines 41-43:
     ```bash
     --unlabel_ratio=3 \
     --train_ratio=2
     ```

3. **Configure TPU/GPU Settings** ([local_scripts/imagenet/train.sh:26-27]()):
   - Set `--use_tpu=True` for TPU execution
   - Set `--use_bfloat16=True` for mixed precision training (TPU only)

4. **Set Teacher Parameters** ([local_scripts/imagenet/train.sh:33-35]()):
   - `teacher_model_name`: Usually same as student `model_name` for first iteration
   - `teacher_softmax_temp`: Temperature for softening teacher predictions (default: 1)

Sources: [local_scripts/imagenet/train.sh:17-36]()

## Teacher Model Setup

### Option 1: Using Pre-trained Checkpoints

For ImageNet experiments, pre-trained EfficientNet checkpoints are available from the [EfficientNet repository](https://github.com/tensorflow/tpu/tree/master/models/official/efficientnet#2-using-pretrained-efficientnet-checkpoints). Download the checkpoint matching your initial model size:

```bash
# Example: Download EfficientNet-B0 checkpoint
wget https://storage.googleapis.com/cloud-tpu-checkpoints/efficientnet/ckpts/efficientnet-b0.tar.gz
tar xvf efficientnet-b0.tar.gz
export teacher_model_path=./efficientnet-b0/model.ckpt
```

### Option 2: Training Initial Teacher

To train a teacher from scratch, run [local_scripts/imagenet/train.sh]() with only labeled data:

```bash
# Set unlabel_data_dir to empty or same as label_data_dir
unlabel_data_dir=""
# Run training without unlabeled data
bash local_scripts/imagenet/train.sh
```

The trained checkpoint can then be used as `teacher_model_path` for subsequent student training iterations.

Sources: [README.md:12](), [local_scripts/imagenet/train.sh:21]()

## Pipeline Execution Flow

The complete ImageNet setup enables the following execution pipeline:

```mermaid
graph TD
    SETUP["ImageNet Setup<br/>(This Document)"]
    TRAIN["train.sh<br/>Train student model"]
    EVAL["eval.sh<br/>Evaluate on validation set"]
    PREDICT["predict.sh<br/>Generate predictions on unlabeled data"]
    FILTER["filter_unlabel.sh<br/>Filter and balance pseudo-labels"]
    OFFLINE["run_offline.sh<br/>Train with pre-computed predictions"]
    REASSIGN["reassign.sh<br/>Regenerate pseudo-labels with improved model"]
    
    SETUP --> TRAIN
    TRAIN --> EVAL
    EVAL --> PREDICT
    PREDICT --> FILTER
    FILTER --> OFFLINE
    OFFLINE --> EVAL
    EVAL --> REASSIGN
    REASSIGN --> OFFLINE
    
    style SETUP fill:#f9f9f9
```

**Execution Order:**
1. **Setup** (this page): Configure paths and parameters
2. **Training** ([ImageNet Training Configuration](#5.1)): Train student model
3. **Evaluation** ([ImageNet Evaluation and Reassignment](#5.4)): Assess model performance
4. **Prediction** ([ImageNet Distributed Prediction](#5.2)): Generate pseudo-labels
5. **Filtering** ([ImageNet Data Filtering](#5.3)): Select high-confidence samples
6. **Iteration**: Repeat with improved student as new teacher

Sources: [README.md:54-90]()

## Initial Setup Checklist

Before running ImageNet experiments, verify:

- [ ] ImageNet labeled data in TFRecord format at `label_data_dir`
- [ ] ImageNet unlabeled data in TFRecord format at `unlabel_data_dir`
- [ ] Unlabeled data sharded into 128 files (or adjust `num_shards` in scripts)
- [ ] Teacher checkpoint available at `teacher_model_path`
- [ ] Output directory `model_dir` has write permissions
- [ ] TPU/GPU resources provisioned and accessible
- [ ] Model-specific hyperparameters uncommented in [local_scripts/imagenet/train.sh:37-76]()
- [ ] `model_name` matches teacher checkpoint architecture
- [ ] Python environment has TensorFlow and dependencies installed

Sources: [local_scripts/imagenet/train.sh:17-35](), [README.md:54-64]()

## Next Steps

After completing setup:

1. **Train Initial Student**: Execute [local_scripts/imagenet/train.sh]() to train first student iteration
2. **Evaluate Performance**: Run [local_scripts/imagenet/eval.sh]() to measure validation accuracy
3. **Begin Iterative Training**: Follow [ImageNet Workflow](#5) for complete pipeline execution

For detailed training configuration and hyperparameter tuning, see [ImageNet Training Configuration](#5.1). For distributed prediction setup, see [ImageNet Distributed Prediction](#5.2).

Sources: [README.md:54-90]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)

</details>



This page explains the fundamental concepts behind Noisy Student Training, a semi-supervised learning methodology that leverages unlabeled data to improve model performance. It covers the teacher-student paradigm, the iterative training process, noise injection strategies, and the data flow through the system.

For details on the specific algorithm steps and iteration mechanics, see [Noisy Student Algorithm](#3.1). For architectural details about model construction and teacher-student model relationships, see [Teacher-Student Architecture](#3.2). For the technical implementation of confidence thresholding and class balancing, see [Data Filtering and Balancing](#3.3).

## Semi-Supervised Learning Framework

Noisy Student Training is a semi-supervised learning approach that combines a small set of labeled data with a much larger set of unlabeled data. The methodology achieves state-of-the-art accuracy by iteratively improving models through a self-training cycle.

The framework operates on two distinct data sources:

| Data Type | Purpose | Volume | Source Flag |
|-----------|---------|--------|-------------|
| Labeled data | Supervised training baseline | Small (e.g., ImageNet: 1.28M images) | `--label_data_dir` |
| Unlabeled data | Pseudo-label generation | Large (e.g., ImageNet: 300M images) | `--unlabel_data_dir` |

The training process combines both data sources using the `--unlabel_ratio` flag [main.py:218-219](), which controls the ratio of unlabeled to labeled samples in each training batch. For example, `--unlabel_ratio=3.0` means the batch contains 3 times as many unlabeled samples as labeled samples.

**Sources:** [README.md:1-11](), [main.py:214-219]()

## The Teacher-Student Iterative Cycle

The core principle behind Noisy Student Training is an iterative process where a "teacher" model generates pseudo-labels for unlabeled data, and a "student" model learns from both the original labeled data and the pseudo-labeled data. The student typically uses a larger architecture and is trained with noise, making it more robust than the teacher.

### Four-Step Cycle

```mermaid
graph TB
    S1["Step 1: Train Teacher<br/>on labeled data<br/>(model_fn with unlabel_ratio=0)"]
    S2["Step 2: Generate Pseudo-Labels<br/>main.py --mode=predict<br/>predict_label.py"]
    S3["Step 3: Train Noisy Student<br/>on combined data<br/>(model_fn with unlabel_ratio>0)"]
    S4["Step 4: Iterate<br/>Student becomes new Teacher<br/>reassign.sh"]
    
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S2
    
    S2 -.-> FILTER["Optional: Filter & Balance<br/>filter_unlabel.py"]
    FILTER -.-> S3
```

**Diagram: Teacher-Student Iteration Cycle**

The iteration is controlled through shell scripts:
- Initial teacher training: `train.sh` or `run.sh` with `--unlabel_ratio=0`
- Prediction: `predict.sh` invokes `main.py --mode=predict` [main.py:806-807]()
- Student training: `run.sh` or `run_offline.sh` with `--unlabel_ratio>0`
- Reassignment: `reassign.sh` uses the improved student as a new teacher

**Sources:** [README.md:6-10](), [main.py:72-73](), [main.py:806-807]()

### Implementation in model_fn

The teacher-student relationship is implemented in the `model_fn` function [main.py:307-669](). The function handles three scenarios:

1. **Training without a teacher** (`--teacher_model_name` not specified): Student trains on pre-stored pseudo-labels loaded from `features['unl_probs']` [main.py:535-538]()

2. **Training with an online teacher** (`--teacher_model_name` specified): A separate teacher model generates predictions on-the-fly [main.py:426-449]()

3. **Evaluation/Prediction mode**: No teacher involvement, only the main model is used

```mermaid
graph LR
    subgraph "Training with Teacher Model"
        FEAT_TEACHER["features['teacher_image']"]
        BUILD_T["build_model()<br/>scope='teacher_model'<br/>is_teacher=True"]
        T_LOGITS["teacher_logits<br/>(stop_gradient)"]
        T_PROB["teacher_prob or<br/>teacher_one_hot_pred"]
        
        FEAT_TEACHER --> BUILD_T
        BUILD_T --> T_LOGITS
        T_LOGITS --> T_PROB
    end
    
    subgraph "Student Model"
        FEAT_STU["features['image']"]
        BUILD_S["build_model()<br/>main model"]
        S_LOGITS["student logits"]
        
        FEAT_STU --> BUILD_S
        BUILD_S --> S_LOGITS
    end
    
    subgraph "Loss Calculation"
        T_PROB --> UNL_LOSS["unl_loss<br/>cross_entropy or<br/>softmax_cross_entropy"]
        S_LOGITS --> UNL_LOSS
        LAB_LOSS["lab_loss<br/>labeled data"]
        UNL_LOSS --> TOTAL["total loss"]
        LAB_LOSS --> TOTAL
    end
```

**Diagram: Teacher-Student Data Flow in model_fn**

**Sources:** [main.py:426-449](), [main.py:517-545]()

## Noise Injection for Robustness

A critical component of Noisy Student Training is the injection of noise during student training. This prevents the student from simply memorizing the teacher's predictions and encourages it to learn more robust features. The noise is applied **only to the student**, never to the teacher.

### Types of Noise

| Noise Type | Configuration | Implementation | Purpose |
|------------|---------------|----------------|---------|
| Data Augmentation | `--augment_name=v1`<br/>`--randaug_mag=27`<br/>`--randaug_layer=2` | RandAugment in preprocessing pipeline | Input space perturbations |
| Dropout | `--dropout_rate=0.5` | Applied in EfficientNet head | Feature space regularization |
| Stochastic Depth | `--stochastic_depth_rate=0.8` | Random layer dropping in MBConv blocks | Architecture-level noise |

The noise configuration is passed to the model through `override_params` [main.py:377-388]():

```
override_params = {}
if FLAGS.dropout_rate is not None:
  override_params['dropout_rate'] = FLAGS.dropout_rate
if FLAGS.stochastic_depth_rate is not None:
  override_params['stochastic_depth_rate'] = FLAGS.stochastic_depth_rate
```

**Key principle**: The teacher model is built with `model_is_training=False` and `is_teacher=True` [main.py:433-434](), ensuring no noise is applied. The student uses `model_is_training=True`, enabling all noise mechanisms.

**Sources:** [main.py:377-388](), [main.py:239-259](), [main.py:391-417]()

## Data Categories and Processing

The training process distinguishes between different data categories, each with specific handling in the code.

```mermaid
graph TD
    subgraph "Input Sources"
        LAB_DIR["label_data_dir<br/>TFRecords with labels"]
        UNL_DIR["unlabel_data_dir<br/>TFRecords (labels optional)"]
    end
    
    subgraph "In-Memory Representation"
        LAB_FEAT["features (labeled)<br/>image + label"]
        UNL_FEAT["features (unlabeled)<br/>image + unl_probs"]
        TEACHER_FEAT["features['teacher_image']<br/>(if online teacher)"]
    end
    
    subgraph "Batch Construction"
        LAB_BSZ["lab_bsz = batch_size<br/>labeled samples"]
        UNL_BSZ["unl_bsz = batch_size * unlabel_ratio<br/>unlabeled samples"]
        COMBINED["Combined batch<br/>logits[0:lab_bsz] = labeled<br/>logits[lab_bsz:] = unlabeled"]
    end
    
    subgraph "Loss Computation"
        LAB_LOSS["lab_loss<br/>softmax_cross_entropy<br/>with true labels"]
        UNL_LOSS["unl_loss<br/>cross_entropy with<br/>pseudo-labels"]
        WEIGHTED["data_loss = <br/>(lab_loss * lab_bsz +<br/> unl_loss * unl_bsz)<br/>/ lab_bsz"]
    end
    
    LAB_DIR --> LAB_FEAT
    UNL_DIR --> UNL_FEAT
    UNL_DIR -.-> TEACHER_FEAT
    
    LAB_FEAT --> LAB_BSZ
    UNL_FEAT --> UNL_BSZ
    TEACHER_FEAT -.-> UNL_BSZ
    
    LAB_BSZ --> COMBINED
    UNL_BSZ --> COMBINED
    
    COMBINED --> LAB_LOSS
    COMBINED --> UNL_LOSS
    
    LAB_LOSS --> WEIGHTED
    UNL_LOSS --> WEIGHTED
```

**Diagram: Data Flow from Storage to Loss Calculation**

### Batch Construction Logic

The code splits batches into labeled and unlabeled portions [main.py:361-367]():

```python
if FLAGS.unlabel_ratio and is_training:
  unl_bsz = features['unl_probs'].shape[0]
else:
  unl_bsz = 0

lab_bsz = image.shape[0] - unl_bsz
assert lab_bsz == batch_size
```

The final logits tensor contains both labeled and unlabeled predictions concatenated, accessed by slicing [main.py:478-498]():
- Labeled predictions: `logits[:lab_bsz]` 
- Unlabeled predictions: `logits[lab_bsz:]`

**Sources:** [main.py:361-367](), [main.py:478-498](), [main.py:547-550]()

## Pseudo-Label Formats

The system supports two formats for pseudo-labels from the teacher:

### Hard Labels (One-Hot)

When `--teacher_softmax_temp=-1` [main.py:222-224](), the teacher provides discrete class predictions:

```python
teacher_one_hot_pred = tf.argmax(teacher_logits, axis=1, output_type=labels.dtype)
```

The student loss uses standard cross-entropy with one-hot labels [main.py:518-529]().

### Soft Labels (Probability Distribution)

When `--teacher_softmax_temp>0`, the teacher provides probability distributions [main.py:444-446]():

```python
teacher_prob = tf.nn.softmax(teacher_logits / FLAGS.teacher_softmax_temp)
```

This allows the student to learn from the teacher's uncertainty. The student loss uses cross-entropy with soft targets [main.py:530-541]().

Temperature scaling controls the "softness" of the distribution:
- Lower temperature (e.g., 0.5): Sharper, more confident predictions
- Higher temperature (e.g., 2.0): Smoother, less confident predictions
- Temperature = 1.0: Direct softmax probabilities

**Sources:** [main.py:222-224](), [main.py:444-449](), [main.py:518-541]()

## Training Modes and Execution Paths

The system supports three execution modes controlled by the `--mode` flag [main.py:72-73]():

```mermaid
graph TD
    MAIN["main.py entry point"]
    MODE{"FLAGS.mode"}
    
    MAIN --> MODE
    
    MODE -->|"train or<br/>train_and_eval"| TRAIN["Training path<br/>est.train(input_fn)"]
    MODE -->|"eval"| EVAL["Evaluation path<br/>est.evaluate(input_fn)"]
    MODE -->|"predict"| PREDICT["Prediction path<br/>predict_label.run_prediction(est)"]
    
    TRAIN --> MODEL_FN_TRAIN["model_fn(mode=TRAIN)<br/>- Build teacher (optional)<br/>- Build student<br/>- Compute losses<br/>- Return train_op"]
    
    EVAL --> MODEL_FN_EVAL["model_fn(mode=EVAL)<br/>- Build model<br/>- Return eval_metrics"]
    
    PREDICT --> MODEL_FN_PRED["model_fn(mode=PREDICT)<br/>- Build model<br/>- Return predictions"]
    
    PREDICT --> OUTPUT["Output predictions<br/>to TFRecords"]
```

**Diagram: Execution Mode Paths**

### Mode-Specific Behavior

**Train Mode** [main.py:782-786]():
- Loads labeled and (optionally) unlabeled data
- Builds teacher model if `--teacher_model_name` is specified
- Computes combined loss from labeled and unlabeled data
- Applies noise (dropout, stochastic depth, augmentation)
- Returns `train_op` for optimization

**Eval Mode** [main.py:787-805]():
- Loads validation/test data
- Builds model with exponential moving average (EMA) weights if enabled
- Computes top-1 and top-5 accuracy
- No teacher model involved

**Predict Mode** [main.py:806-807]():
- Generates predictions for unlabeled data
- Uses EMA weights if enabled
- Outputs class predictions and probabilities to TFRecords
- Invokes `predict_label.run_prediction()` for distributed processing

**Sources:** [main.py:72-73](), [main.py:782-807](), [main.py:451-470]()

## Loss Calculation and Weighting

The total training loss combines multiple components with specific weighting schemes.

### Loss Components

The loss calculation [main.py:500-557]() includes:

1. **Labeled data loss** (`lab_loss`): Standard cross-entropy on ground-truth labels [main.py:502-515]()
2. **Unlabeled data loss** (`unl_loss`): Cross-entropy on pseudo-labels [main.py:517-545]()
3. **Weight decay**: L2 regularization on non-batch-normalization parameters [main.py:553-555]()

### Weighting Formula

The data loss is weighted to account for different batch sizes [main.py:547-550]():

```
real_lab_bsz = lab_bsz * label_data_sample_prob
real_unl_bsz = batch_size * label_data_sample_prob * unlabel_ratio
data_loss = (lab_loss * real_lab_bsz + unl_loss * real_unl_bsz) / real_lab_bsz
```

This ensures:
- Labeled data always contributes proportionally to its batch size
- Unlabeled data contribution scales with `--unlabel_ratio`
- The loss magnitude remains stable across different configurations

The `--label_data_sample_prob` flag [main.py:266-270]() allows masking labeled samples for TPU-specific batch size constraints.

**Sources:** [main.py:500-557](), [main.py:547-550]()

## Key Configuration Flags

The following flags control the core behavior of Noisy Student Training:

| Flag | Type | Purpose | Typical Values |
|------|------|---------|----------------|
| `--unlabel_ratio` | float | Ratio of unlabeled to labeled samples | 0 (supervised), 1.0-3.0 (semi-supervised) |
| `--teacher_model_name` | string | Teacher model architecture | `efficientnet-b0`, `efficientnet-b7` |
| `--teacher_model_path` | string | Teacher checkpoint path | Path to pretrained model |
| `--teacher_softmax_temp` | float | Temperature for soft labels | -1 (hard labels), 1.0 (standard softmax) |
| `--augment_name` | string | Augmentation strategy | `v1` (RandAugment) |
| `--dropout_rate` | float | Dropout probability | 0.0-0.5 |
| `--stochastic_depth_rate` | float | Stochastic depth probability | 0.0-0.8 |
| `--label_smoothing` | float | Label smoothing parameter | 0.0-0.1 |

These flags are defined in [main.py:214-270]() and control the teacher-student interaction, noise injection, and training behavior.

**Sources:** [main.py:214-270]()

---

# Page: Noisy Student Algorithm

# Noisy Student Algorithm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)

</details>



This page provides a detailed technical explanation of the Noisy Student Training algorithm, including its iterative self-training process, noise injection mechanisms, and implementation in the codebase. For practical setup and execution instructions, see [SVHN Workflow](#4) and [ImageNet Workflow](#5). For architectural details of the teacher-student paradigm, see [Teacher-Student Architecture](#3.2).

## Overview

Noisy Student Training is a semi-supervised learning algorithm that improves model accuracy by iteratively training progressively better models on a combination of labeled and pseudo-labeled data. The algorithm achieves state-of-the-art results by applying a key principle: **the student model is trained with noise while the teacher model generates predictions without noise**, forcing the student to learn more robust decision boundaries.

The core algorithm consists of four steps executed in a loop:

1. **Train Teacher**: Train a classifier on labeled data only
2. **Generate Pseudo-Labels**: Use the teacher to predict labels on unlabeled data
3. **Train Noisy Student**: Train a larger model on combined labeled + pseudo-labeled data with added noise
4. **Iterate**: Use the improved student as the new teacher and repeat

Sources: [README.md:5-10]()

## Algorithm Workflow

The following diagram illustrates the complete iterative workflow with references to the code components that implement each stage:

```mermaid
graph TD
    START["Start with Labeled Dataset"] --> INIT_TEACHER["Step 1: Train Teacher Model<br/>main.py --mode=train<br/>on labeled data only"]
    
    INIT_TEACHER --> TEACHER_CKPT["Teacher Checkpoint<br/>EfficientNet-B0/B1/B7/L2"]
    
    TEACHER_CKPT --> PREDICT["Step 2: Generate Pseudo-Labels<br/>main.py --mode=predict<br/>or online via teacher_model_name flag"]
    
    PREDICT --> PSEUDO_LABELS["Pseudo-Label Files<br/>classes + probabilities"]
    
    PSEUDO_LABELS --> FILTER["Optional: Filter & Balance<br/>filter_unlabel.py<br/>threshold-based selection"]
    
    FILTER --> FILTERED_DATA["High-Confidence Pseudo-Labels"]
    
    FILTERED_DATA --> COMBINE["Combine Datasets<br/>data_input.DataInput"]
    LABELED["Original Labeled Data"] --> COMBINE
    
    COMBINE --> STUDENT_TRAIN["Step 3: Train Student with Noise<br/>main.py --mode=train<br/>FLAGS.unlabel_ratio > 0"]
    
    STUDENT_TRAIN --> NOISE["Noise Injection:<br/>- RandAugment (preprocessing.py)<br/>- Dropout (FLAGS.dropout_rate)<br/>- Stochastic Depth (FLAGS.stochastic_depth_rate)"]
    
    NOISE --> STUDENT_CKPT["Student Checkpoint<br/>Larger/Equal Architecture"]
    
    STUDENT_CKPT --> EVAL["Evaluate Performance<br/>main.py --mode=eval"]
    
    EVAL --> DECISION{"Performance Improved?"}
    
    DECISION -->|"Yes: Continue Iteration"| REASSIGN["Step 4: Reassign Teacher<br/>predict_label.py<br/>Use student as new teacher"]
    DECISION -->|"No: Stop"| END["Final Model"]
    
    REASSIGN --> TEACHER_CKPT
    
    style NOISE fill:#f9f9f9
    style STUDENT_TRAIN fill:#f9f9f9
    style PREDICT fill:#f9f9f9
```

**Key Implementation Notes:**
- The teacher checkpoint path is specified via `FLAGS.teacher_model_path`
- Online prediction mode uses `FLAGS.teacher_model_name` to build a separate teacher model graph
- Offline mode pre-computes predictions using `predict.sh` shell scripts
- Noise is only applied during student training, never during teacher prediction

Sources: [README.md:6-10](), [main.py:232-237](), [main.py:426-450]()

## Step-by-Step Process

### Step 1: Train Initial Teacher

The initial teacher model is trained on labeled data only using standard supervised learning. This establishes a baseline model that will generate pseudo-labels for unlabeled data.

**Training Command:**
```bash
# SVHN example
python main.py \
  --mode=train \
  --label_data_dir=<path_to_labeled_tfrecords> \
  --model_dir=<output_checkpoint_dir> \
  --model_name=efficientnet-b0 \
  --unlabel_ratio=0  # No unlabeled data
```

**Implementation Details:**
- Teacher training uses standard cross-entropy loss on labeled data
- The loss computation occurs in [main.py:500-515]()
- Label smoothing is applied via `FLAGS.label_smoothing` (default 0.1)
- Weight decay regularization is added in [main.py:553-555]()

Sources: [main.py:500-515](), [main.py:553-557]()

### Step 2: Generate Pseudo-Labels

The trained teacher model generates predictions (pseudo-labels) on unlabeled data. This can be done in two modes:

#### Offline Prediction Mode

Pre-compute and store predictions to disk, enabling efficient parallel processing:

```mermaid
graph LR
    UNLABELED["Unlabeled TFRecords<br/>128 shards"] --> PREDICT_SH["predict.sh<br/>Distributed prediction"]
    PREDICT_SH --> MAIN_PREDICT["main.py --mode=predict<br/>predict_label.run_prediction()"]
    MAIN_PREDICT --> TEACHER_MODEL["Teacher Model Forward Pass<br/>model_fn() in PREDICT mode"]
    TEACHER_MODEL --> OUTPUT["Prediction Files<br/>classes: argmax(logits)<br/>probabilities: softmax(logits)"]
    
    style MAIN_PREDICT fill:#f9f9f9
    style TEACHER_MODEL fill:#f9f9f9
```

The prediction logic is implemented in [main.py:451-470]():
- Model runs in `tf.estimator.ModeKeys.PREDICT` mode
- Returns both class predictions (`tf.argmax(logits, axis=1)`) and probabilities (`tf.nn.softmax(logits)`)
- Uses exponential moving average weights if `FLAGS.moving_average_decay > 0`

Sources: [main.py:451-470](), [main.py:806-807]()

#### Online Prediction Mode

Generate predictions on-the-fly during student training by building a separate teacher model in the computation graph:

The teacher model is instantiated when `FLAGS.teacher_model_name` is set [main.py:426-450](). Key characteristics:
- Teacher uses a separate variable scope: `'teacher_model'`
- Teacher runs with `model_is_training=False` (no dropout or stochastic depth)
- Teacher logits are stopped from gradient flow via `tf.stop_gradient(teacher_logits)`
- Soft labels use temperature scaling: `teacher_prob = tf.nn.softmax(teacher_logits / FLAGS.teacher_softmax_temp)`
- Hard labels use `tf.argmax(teacher_logits)` when `FLAGS.teacher_softmax_temp == -1`

Sources: [main.py:426-450]()

### Step 3: Train Student with Noise

The student model trains on the combined dataset (labeled + pseudo-labeled) with multiple forms of noise injection:

```mermaid
graph TD
    subgraph "Data Loading: data_input.DataInput"
        LABELED_TF["Labeled TFRecords"] --> LABELED_AUG["Standard Augmentation:<br/>Random crop + flip"]
        UNLABELED_TF["Pseudo-labeled TFRecords"] --> UNLABELED_AUG["Strong Augmentation:<br/>RandAugment"]
    end
    
    subgraph "Noise Injection Points"
        UNLABELED_AUG --> INPUT_NOISE["1. Input Noise<br/>RandAugment magnitude 10-27<br/>preprocessing.py"]
        INPUT_NOISE --> ARCH_NOISE["2. Architecture Noise<br/>Dropout + Stochastic Depth<br/>efficientnet_model.py"]
    end
    
    subgraph "Loss Computation: main.py model_fn()"
        LABELED_AUG --> LAB_LOSS["Labeled Loss:<br/>softmax_cross_entropy<br/>with label smoothing"]
        ARCH_NOISE --> UNL_LOSS["Unlabeled Loss:<br/>cross_entropy or<br/>KL divergence with teacher"]
        LAB_LOSS --> COMBINED["Combined Loss:<br/>lab_loss * lab_bsz +<br/>unl_loss * unl_bsz"]
        UNL_LOSS --> COMBINED
    end
    
    COMBINED --> OPTIMIZER["Optimizer:<br/>SGD/RMSProp<br/>utils.build_optimizer()"]
```

Sources: [main.py:361-368](), [main.py:500-550]()

#### Noise Mechanism Details

| Noise Type | Configuration Flag | Purpose | Implementation |
|-----------|-------------------|---------|----------------|
| **RandAugment** | `FLAGS.randaug_mag` (10-27)<br/>`FLAGS.randaug_layer` (2) | Input-level distortion to prevent overfitting to teacher predictions | [preprocessing.py]() applies random augmentations |
| **Dropout** | `FLAGS.dropout_rate` (model-dependent) | Random neuron deactivation during training | Applied in final dense layer [efficientnet_model.py]() |
| **Stochastic Depth** | `FLAGS.stochastic_depth_rate` | Randomly drop entire residual blocks | Applied per MBConv block [efficientnet_model.py]() |
| **Label Smoothing** | `FLAGS.label_smoothing` (0.1) | Prevents overconfident predictions | [main.py:502-506]() for labeled data |

The key principle is that **teacher predictions are generated without noise** (inference mode with no dropout/stochastic depth), while **student training includes all noise sources**. This asymmetry forces the student to learn robust features that generalize beyond the teacher's predictions.

Sources: [main.py:377-380](), [main.py:241-259]()

#### Loss Computation

The total loss combines labeled and unlabeled data with proper weighting:

```python
# Labeled loss: standard supervised cross-entropy
lab_loss = tf.losses.softmax_cross_entropy(
    logits=lab_logits,
    onehot_labels=one_hot_labels,
    label_smoothing=FLAGS.label_smoothing,
    reduction=tf.losses.Reduction.NONE)

# Unlabeled loss: match teacher predictions
if FLAGS.teacher_softmax_temp == -1:  # Hard labels
    unl_loss = tf.losses.softmax_cross_entropy(
        logits=unl_logits,
        onehot_labels=teacher_one_hot_labels)
else:  # Soft labels
    unl_loss = cross_entropy(teacher_prob, unl_logits)

# Combined loss with batch size weighting
data_loss = (lab_loss * real_lab_bsz + unl_loss * real_unl_bsz) / real_lab_bsz
total_loss = data_loss + weight_decay * l2_regularization
```

The ratio of unlabeled to labeled data is controlled by `FLAGS.unlabel_ratio`:
- For small models (B0-B1): typically 1:1 ratio
- For large models (B5-B7): typically 3:1 ratio

Sources: [main.py:500-557]()

### Step 4: Iteration and Reassignment

After training a student model that outperforms the teacher, the iterative process continues:

1. **Evaluate Student**: Run `main.py --mode=eval` to verify improvement
2. **Reassign Pseudo-Labels**: Use the improved student to regenerate pseudo-labels on the filtered unlabeled data
3. **Train Next Student**: Use the new pseudo-labels to train an even better model

**Reassignment Process:**
```bash
# Use improved student to regenerate pseudo-labels
bash local_scripts/svhn/reassign.sh
# Internally calls predict_label.py with student checkpoint
```

The reassignment step is critical because:
- The improved student generates higher-quality pseudo-labels
- Filtering is NOT re-applied (already-filtered data is used)
- Only the labels change, not the selected samples

This creates a feedback loop where each iteration builds on the previous model's knowledge.

Sources: [README.md:44-50](), [README.md:83-90]()

## Noise Injection Mechanisms

The following diagram shows where each type of noise is injected in the training pipeline:

```mermaid
graph TD
    INPUT["Input Image<br/>from TFRecord"] --> CHECK_UNLABEL{"Is Unlabeled Data?"}
    
    CHECK_UNLABEL -->|"Yes"| RANDAUG["RandAugment Applied<br/>magnitude = FLAGS.randaug_mag<br/>layers = FLAGS.randaug_layer<br/>preprocessing.py"]
    CHECK_UNLABEL -->|"No (Labeled)"| STANDARD_AUG["Standard Augmentation<br/>Random crop + flip"]
    
    RANDAUG --> NORMALIZED["Image Normalization<br/>mean/std from task_info"]
    STANDARD_AUG --> NORMALIZED
    
    NORMALIZED --> EFFICIENTNET["EfficientNet Forward Pass"]
    
    EFFICIENTNET --> STEM["Stem Layer<br/>Conv 3x3"]
    STEM --> MBCONV["MBConv Blocks<br/>(16 stages)"]
    
    MBCONV --> STOCHASTIC_DEPTH{"Training Mode?<br/>Random < stochastic_depth_rate?"}
    STOCHASTIC_DEPTH -->|"Yes: Drop Block"| SKIP["Skip Connection Only"]
    STOCHASTIC_DEPTH -->|"No: Keep Block"| BLOCK_FORWARD["MBConv Forward"]
    
    SKIP --> NEXT_BLOCK["Next Block"]
    BLOCK_FORWARD --> NEXT_BLOCK
    
    NEXT_BLOCK --> HEAD["Head Layer<br/>Conv 1x1 + Global Pool"]
    HEAD --> DROPOUT{"Training Mode?<br/>Apply Dropout?"}
    
    DROPOUT -->|"Yes"| DROP_NEURONS["tf.nn.dropout<br/>rate = FLAGS.dropout_rate"]
    DROPOUT -->|"No"| DENSE["Dense Layer"]
    DROP_NEURONS --> DENSE
    
    DENSE --> LOGITS["Output Logits"]
```

**Noise Configuration by Model Size:**

| Model | RandAugment Magnitude | Dropout Rate | Stochastic Depth | Unlabel Ratio |
|-------|----------------------|--------------|------------------|---------------|
| B0-B1 | 10-15 | 0.2 | 0.0-0.1 | 1:1 |
| B2-B4 | 15-20 | 0.3 | 0.1-0.2 | 2:1 |
| B5-B7 | 20-27 | 0.4-0.5 | 0.2-0.3 | 3:1 |
| L2 | 27 | 0.5 | 0.3 | 3:1 |

Larger models require stronger noise to avoid overfitting to the teacher's predictions on pseudo-labeled data.

Sources: [main.py:241-259](), [main.py:377-380]()

## Key Implementation Parameters

The following table summarizes the critical parameters that control the Noisy Student algorithm:

| Parameter | Flag Name | Default | Purpose |
|-----------|-----------|---------|---------|
| **Unlabeled Data Ratio** | `--unlabel_ratio` | 0 | Ratio of unlabeled to labeled batch size (0 = supervised only) |
| **Teacher Model** | `--teacher_model_name` | None | Teacher model architecture (enables online prediction) |
| **Teacher Checkpoint** | `--teacher_model_path` | None | Path to teacher weights for initialization |
| **Teacher Temperature** | `--teacher_softmax_temp` | -1 | Temperature for soft labels (-1 = hard labels) |
| **RandAugment Magnitude** | `--randaug_mag` | 27 | Augmentation strength (10-27, higher = stronger) |
| **RandAugment Layers** | `--randaug_layer` | 2 | Number of augmentation operations applied |
| **Dropout Rate** | `--dropout_rate` | None | Dropout probability (model-dependent default) |
| **Stochastic Depth** | `--stochastic_depth_rate` | None | Block drop probability (model-dependent default) |
| **Label Smoothing** | `--label_smoothing` | 0.1 | Smoothing factor for labeled data loss |

**Training Mode Selection:**
- `FLAGS.unlabel_ratio = 0`: Pure supervised training (teacher training)
- `FLAGS.unlabel_ratio > 0` + `FLAGS.teacher_model_name`: Online noisy student training
- `FLAGS.unlabel_ratio > 0` + pre-stored predictions: Offline noisy student training

Sources: [main.py:215-259]()

## Algorithm Advantages

The Noisy Student algorithm achieves superior performance through several key mechanisms:

1. **Model Capacity Asymmetry**: Student models are typically larger than teacher models, providing more capacity to learn from both labeled and pseudo-labeled data

2. **Noise-based Regularization**: Noise forces the student to learn robust features that work under perturbations, preventing overfitting to the teacher's predictions

3. **Iterative Refinement**: Each iteration improves pseudo-label quality, creating a virtuous cycle of improvement

4. **Data Efficiency**: Leverages large amounts of unlabeled data without requiring manual annotation

5. **Simplicity**: Unlike complex semi-supervised methods, Noisy Student uses standard supervised training with simple modifications

The algorithm has achieved 88.4% top-1 accuracy on ImageNet and shows significant improvements on robustness benchmarks, demonstrating that properly applied self-training with noise can exceed purely supervised learning performance.

Sources: [README.md:5]()

---

# Page: Teacher-Student Architecture

# Teacher-Student Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [efficientnet_builder.py](efficientnet_builder.py)
- [main.py](main.py)

</details>



This page explains how teacher models generate pseudo-labels for unlabeled data and how student models learn from both labeled and pseudo-labeled data in the Noisy Student Training framework. For details on the iterative training process and noise injection strategies, see [Noisy Student Algorithm](#3.1). For implementation details of the prediction and filtering pipeline, see [Data Filtering and Balancing](#3.3).

## Overview

The teacher-student architecture is the core paradigm of Noisy Student Training. The teacher is a pre-trained model that generates pseudo-labels for unlabeled data, while the student is a new model (typically larger) that trains on the combination of original labeled data and pseudo-labeled unlabeled data. The key distinction is that the teacher operates in inference mode without noise, while the student operates in training mode with aggressive noise injection (data augmentation, dropout, stochastic depth).

## Architecture Components

The following diagram shows the relationship between teacher and student models within a single training iteration:

```mermaid
graph TB
    subgraph "Teacher Model (Inference)"
        TEACHER_INPUT["Unlabeled Images<br/>(No Augmentation)"]
        TEACHER_MODEL["Teacher Network<br/>efficientnet_builder.build_model<br/>training=False, is_teacher=True"]
        TEACHER_LOGITS["Teacher Logits<br/>tf.stop_gradient()"]
        PSEUDO_LABELS["Pseudo-Labels<br/>Hard: argmax(logits)<br/>Soft: softmax(logits/temp)"]
    end
    
    subgraph "Student Model (Training)"
        LABELED_INPUT["Labeled Images<br/>(With Augmentation)"]
        UNLABELED_INPUT["Unlabeled Images<br/>(With Augmentation)"]
        STUDENT_MODEL["Student Network<br/>efficientnet_builder.build_model<br/>training=True, is_teacher=False"]
        STUDENT_LOGITS["Student Logits"]
    end
    
    subgraph "Loss Calculation"
        LAB_LOSS["Labeled Loss<br/>tf.losses.softmax_cross_entropy<br/>with label_smoothing"]
        UNL_LOSS["Unlabeled Loss<br/>cross_entropy(teacher_prob, student_logits)<br/>or softmax_cross_entropy(teacher_labels)"]
        TOTAL_LOSS["Combined Loss<br/>(lab_loss * lab_bsz + unl_loss * unl_bsz) / lab_bsz"]
    end
    
    TEACHER_INPUT --> TEACHER_MODEL
    TEACHER_MODEL --> TEACHER_LOGITS
    TEACHER_LOGITS --> PSEUDO_LABELS
    
    LABELED_INPUT --> STUDENT_MODEL
    UNLABELED_INPUT --> STUDENT_MODEL
    STUDENT_MODEL --> STUDENT_LOGITS
    
    LABELED_INPUT -.->|"True Labels"| LAB_LOSS
    STUDENT_LOGITS --> LAB_LOSS
    STUDENT_LOGITS --> UNL_LOSS
    PSEUDO_LABELS --> UNL_LOSS
    
    LAB_LOSS --> TOTAL_LOSS
    UNL_LOSS --> TOTAL_LOSS
```

**Sources:** [main.py:307-669](), [efficientnet_builder.py:170-214]()

## Teacher Model Component

### Role and Characteristics

The teacher model is responsible for generating pseudo-labels on unlabeled data. It has the following characteristics:

| Property | Value | Implementation |
|----------|-------|----------------|
| Training Mode | `training=False` | [main.py:433]() |
| Teacher Flag | `is_teacher=True` | [main.py:435]() |
| Augmentation | Disabled (clean images) | [main.py:427]() |
| Gradient Flow | Stopped via `tf.stop_gradient()` | [main.py:443]() |
| Batch Normalization | Uses moving averages | Determined by `training=False` |

The teacher model is loaded from a checkpoint specified by `FLAGS.teacher_model_path` and uses architecture specified by `FLAGS.teacher_model_name`. It is built within a separate variable scope `'teacher_model'` to prevent parameter conflicts with the student model.

**Sources:** [main.py:426-450]()

### Pseudo-Label Generation

The teacher generates pseudo-labels in two formats, controlled by `FLAGS.teacher_softmax_temp`:

```mermaid
graph LR
    TEACHER_LOGITS["teacher_logits"]
    
    subgraph "Hard Labels (temp=-1)"
        ARGMAX["tf.argmax(teacher_logits)"]
        ONE_HOT["One-hot Labels"]
    end
    
    subgraph "Soft Labels (temp>0)"
        SOFTMAX["softmax(logits / temperature)"]
        PROB_DIST["Probability Distribution"]
    end
    
    TEACHER_LOGITS --> ARGMAX
    TEACHER_LOGITS --> SOFTMAX
    ARGMAX --> ONE_HOT
    SOFTMAX --> PROB_DIST
```

**Hard Labels:** When `teacher_softmax_temp == -1`, the teacher prediction is converted to a one-hot label using `tf.argmax(teacher_logits)`. This is the default mode for smaller models.

**Soft Labels:** When `teacher_softmax_temp > 0`, the teacher logits are converted to a probability distribution using temperature-scaled softmax: `softmax(logits / temperature)`. This preserves information about prediction confidence and allows the student to learn from the teacher's uncertainty.

**Sources:** [main.py:444-450](), [main.py:518-541]()

## Student Model Component

### Training with Noise

The student model is trained with multiple sources of noise to prevent overfitting to potentially incorrect pseudo-labels:

| Noise Type | Implementation | Configuration Flag |
|------------|----------------|-------------------|
| Data Augmentation | RandAugment via `preprocessing.py` | `FLAGS.augment_name='v1'` |
| Augmentation Magnitude | Magnitude scales with model size | `FLAGS.randaug_mag` (default: 27) |
| Dropout | Applied in final classification layer | `FLAGS.dropout_rate` |
| Stochastic Depth | Drop entire blocks during training | `FLAGS.stochastic_depth_rate` |
| Batch Size | Larger than teacher | `FLAGS.train_batch_size` |

The student model is built with the same architecture API but different parameters:

```mermaid
graph TB
    INPUT["Input Images<br/>(Augmented)"]
    NORMALIZE["normalize_image()<br/>mean/std normalization"]
    PREPROCESS["preprocess_image()<br/>transpose if needed"]
    BUILD["efficientnet_builder.build_model()<br/>training=True<br/>is_teacher=False"]
    LOGITS["Student Logits"]
    
    INPUT --> PREPROCESS
    PREPROCESS --> NORMALIZE
    NORMALIZE --> BUILD
    BUILD --> LOGITS
```

**Sources:** [main.py:334-343](), [main.py:390-417](), [main.py:419-423]()

### Combined Learning Objective

The student model learns from two data sources simultaneously:

1. **Labeled Data:** Original training set with ground-truth labels
2. **Pseudo-Labeled Data:** Unlabeled data with teacher-generated labels

The batch composition is controlled by `FLAGS.unlabel_ratio`, which determines the ratio of unlabeled to labeled samples. For example, `unlabel_ratio=3.0` means 3 unlabeled samples for every 1 labeled sample.

**Sources:** [main.py:361-367](), [main.py:489-550]()

## Implementation Modes

The codebase supports two operational modes for teacher-student training:

### Online Mode

In online mode, the teacher model is loaded into memory alongside the student model and generates pseudo-labels on-the-fly during training:

```mermaid
graph LR
    UNLABELED["Unlabeled<br/>TFRecords"]
    TEACHER["Teacher Model<br/>(In Memory)"]
    PSEUDO["Pseudo-Labels<br/>(Generated)"]
    STUDENT["Student Model<br/>(Training)"]
    
    UNLABELED -->|"Each Batch"| TEACHER
    TEACHER --> PSEUDO
    PSEUDO --> STUDENT
```

**When to Use:** Suitable for small datasets (e.g., SVHN) where teacher inference overhead is acceptable.

**Configuration:**
- Set `FLAGS.teacher_model_name` to specify teacher architecture
- Set `FLAGS.teacher_model_path` to teacher checkpoint
- Teacher processes images from `features['teacher_image']`

**Sources:** [main.py:426-450](), [README.md:23-24]()

### Offline Mode

In offline mode, teacher predictions are pre-computed and stored in TFRecords before student training begins:

```mermaid
graph TB
    subgraph "Prediction Phase"
        UNLABELED["Unlabeled<br/>TFRecords"]
        PREDICT["predict.sh<br/>main.py --mode=predict"]
        PROB_FILES["Probability Files<br/>(128 shards)"]
    end
    
    subgraph "Training Phase"
        PROB_FILES_2["Probability Files<br/>(Pre-loaded)"]
        STUDENT_TRAIN["Student Training<br/>main.py --mode=train"]
        STUDENT_MODEL["Trained Student"]
    end
    
    UNLABELED --> PREDICT
    PREDICT --> PROB_FILES
    PROB_FILES --> PROB_FILES_2
    PROB_FILES_2 --> STUDENT_TRAIN
    STUDENT_TRAIN --> STUDENT_MODEL
```

**When to Use:** Required for large datasets (e.g., ImageNet) where on-the-fly inference is impractical. Also enables distributed prediction across multiple workers.

**Configuration:**
- Run `predict.sh` with teacher checkpoint to generate predictions
- Predictions stored as `features['unl_probs']` in TFRecords
- Set `FLAGS.unlabel_ratio > 0` to enable unlabeled data usage
- Optional: use temperature scaling via `FLAGS.teacher_softmax_temp`

**Sources:** [main.py:535-538](), [README.md:29-42](), [README.md:68-79]()

## Loss Functions

### Labeled Data Loss

For labeled data, the student uses standard supervised learning with label smoothing:

```python
# Pseudo-code based on main.py:502-515
lab_logits = logits[:lab_bsz]  # First lab_bsz samples
lab_labels = labels[:lab_bsz]
one_hot_labels = tf.one_hot(lab_labels, num_classes)

lab_loss = tf.losses.softmax_cross_entropy(
    logits=lab_logits,
    onehot_labels=one_hot_labels,
    label_smoothing=FLAGS.label_smoothing,  # default: 0.1
    reduction=tf.losses.Reduction.NONE
)

lab_loss = tf.reduce_mean(lab_loss)  # Average across batch
```

**Sources:** [main.py:500-515]()

### Unlabeled Data Loss

For unlabeled data, the loss depends on whether hard or soft labels are used:

**Hard Labels:**
```python
# Pseudo-code based on main.py:518-529
unl_logits = logits[lab_bsz:]  # Remaining samples
teacher_pred = argmax(teacher_logits[lab_bsz:])
one_hot_labels = tf.one_hot(teacher_pred, num_classes)

unl_loss = tf.losses.softmax_cross_entropy(
    logits=unl_logits,
    onehot_labels=one_hot_labels,
    label_smoothing=FLAGS.label_smoothing
)
```

**Soft Labels:**
```python
# Pseudo-code based on main.py:530-541
unl_logits = logits[lab_bsz:]
teacher_prob = softmax(teacher_logits[lab_bsz:] / temperature)

# Custom cross entropy with probability targets
unl_loss = cross_entropy(teacher_prob, unl_logits)
```

**Sources:** [main.py:517-545](), [main.py:300-304]()

### Combined Loss Calculation

The final loss combines labeled and unlabeled losses with proper weighting:

```python
# Pseudo-code based on main.py:547-557
real_lab_bsz = lab_bsz * label_data_sample_prob
real_unl_bsz = batch_size * label_data_sample_prob * unlabel_ratio

# Weighted sum normalized by labeled batch size
data_loss = (lab_loss * real_lab_bsz + unl_loss * real_unl_bsz) / real_lab_bsz

# Add L2 weight decay for regularization
total_loss = data_loss + weight_decay * sum(l2_loss(trainable_vars))
```

This weighting ensures that:
- Both labeled and unlabeled data contribute appropriately
- The loss scale remains consistent across different `unlabel_ratio` values
- Weight decay is applied only to non-batch-normalization variables

**Sources:** [main.py:547-557]()

## Code Implementation Details

### Model Building Function

The `build_model()` function (defined within `model_fn`) is used to construct both teacher and student models:

```mermaid
graph TB
    PARAMS["Parameters<br/>scope, model_name, training, is_teacher"]
    VAR_SCOPE["tf.variable_scope<br/>(scope + model_name)"]
    NORM["normalize_image()<br/>Apply mean/std normalization"]
    EFFICIENTNET["efficientnet_builder.build_model()<br/>Returns logits and endpoints"]
    LOGITS["Model Logits"]
    
    PARAMS --> VAR_SCOPE
    VAR_SCOPE --> NORM
    NORM --> EFFICIENTNET
    EFFICIENTNET --> LOGITS
```

Key parameters:
- `scope`: Variable scope prefix (e.g., `'teacher_model'` for teacher)
- `model_name`: Architecture variant (e.g., `'efficientnet-b7'`)
- `training`: Boolean controlling batch norm and dropout behavior
- `is_teacher`: Flag passed to model for any teacher-specific logic

**Sources:** [main.py:390-417]()

### Gradient Management

Only student model parameters are updated during training. Teacher parameters are frozen:

```python
# Pseudo-code based on main.py:597-604
tvars = tf.trainable_variables()
g_vars = []
for var in sorted(tvars, key=lambda v: v.name):
    if 'teacher_model' not in var.name:
        g_vars.append(var)  # Only student variables

train_op = optimizer.minimize(loss, global_step, var_list=g_vars)
```

This ensures:
- Teacher parameters remain unchanged during training
- Only student model learns from the combined dataset
- No computational resources wasted on teacher parameter updates

**Sources:** [main.py:597-604]()

### Checkpoint Initialization

When using online mode, both teacher and student checkpoints must be loaded:

```python
# Pseudo-code based on main.py:613-614
if FLAGS.teacher_model_name or FLAGS.init_model:
    scaffold_fn = utils.init_from_ckpt(scaffold_fn)
```

The `utils.init_from_ckpt()` function:
- Loads teacher weights from `FLAGS.teacher_model_path`
- Optionally initializes student from `FLAGS.init_model_path`
- Uses variable scope matching to assign weights correctly
- Handles moving average variables if enabled

**Sources:** [main.py:613-614](), [utils.py]() (referenced but not provided)

## Teacher-Student Scaling Strategy

The effectiveness of Noisy Student Training increases with student model size relative to the teacher. The typical progression is:

| Iteration | Teacher | Student | Unlabel Ratio |
|-----------|---------|---------|---------------|
| 1 | EfficientNet-B0 | EfficientNet-B1 | 1.0 |
| 2 | EfficientNet-B1 | EfficientNet-B3 | 1.0-3.0 |
| 3 | EfficientNet-B3 | EfficientNet-B5 | 3.0 |
| 4 | EfficientNet-B5 | EfficientNet-B7 | 3.0 |

Larger student models benefit from:
- More capacity to learn from noisy pseudo-labels
- Better ability to correct teacher mistakes
- Improved representation learning with augmentation

**Sources:** [README.md:6-10](), [efficientnet_builder.py:31-46]()

---

# Page: Data Filtering and Balancing

# Data Filtering and Balancing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [filter_unlabel.py](filter_unlabel.py)

</details>



**Purpose and Scope**: This document describes the filtering and balancing mechanism that selects high-confidence pseudo-labeled samples from teacher model predictions and ensures balanced class distribution. For information about generating those predictions, see [Teacher-Student Architecture](#3.2). For the complete SVHN filtering workflow, see [SVHN Prediction and Filtering](#4.3), and for ImageNet filtering, see [ImageNet Data Filtering](#5.3).

## Overview

The filtering process is critical in Noisy Student Training because teacher model predictions on unlabeled data vary in quality. The system must:
1. Select only high-confidence predictions to avoid propagating errors
2. Balance class distribution to prevent label imbalance in the student model
3. Scale to millions of images through distributed processing

The main implementation resides in `filter_unlabel.py`, which operates in two distinct phases orchestrated by shell scripts `filter_unlabel.sh`.

Sources: [filter_unlabel.py:1-635](), [README.md:27-50]()

## Two-Phase Filtering Process

### Phase 1: Statistics Collection

In the first phase (`--only_get_stats=1`), each worker collects statistics about predictions on their assigned data shard. This phase determines what confidence thresholds will yield approximately `num_image` samples per class.

**Process:**
1. Each worker reads prediction files for their shard using `get_label_to_image_idx()` [filter_unlabel.py:136-178]()
2. For each class label, counts how many samples exist at different confidence thresholds (0.00 to 1.00 in 0.01 increments)
3. Writes preliminary statistics to `prelim_stats_*.json` files
4. The master job (identified by `is_master_job()` as `shard_id=0` and `task=0`) aggregates all preliminary statistics

```mermaid
graph TD
    W0["Worker 0<br/>filter_unlabel.py<br/>shard_id=0"]
    W1["Worker 1<br/>filter_unlabel.py<br/>shard_id=1"]
    WN["Worker N<br/>filter_unlabel.py<br/>shard_id=N"]
    
    P0["train-info-00000-of-00128-0<br/>Predicted classes & probabilities"]
    P1["train-info-00001-of-00128-0<br/>Predicted classes & probabilities"]
    PN["train-info-N-of-00128-0<br/>Predicted classes & probabilities"]
    
    PS0["prelim_stats_00000_0.json<br/>Per-threshold counts"]
    PS1["prelim_stats_00001_0.json<br/>Per-threshold counts"]
    PSN["prelim_stats_N_0.json<br/>Per-threshold counts"]
    
    MASTER["Master Job<br/>shard_id=0, task=0<br/>get_total_counts()"]
    TOTAL["total_counts.json<br/>Aggregated statistics"]
    THRESHOLD["threshold.json<br/>Per-class confidence cutoffs"]
    
    P0 --> W0
    P1 --> W1
    PN --> WN
    
    W0 --> PS0
    W1 --> PS1
    WN --> PSN
    
    PS0 --> MASTER
    PS1 --> MASTER
    PSN --> MASTER
    
    MASTER --> TOTAL
    MASTER --> THRESHOLD
```

Sources: [filter_unlabel.py:136-178](), [filter_unlabel.py:357-503](), [filter_unlabel.py:361-398]()

### Phase 2: Data Filtering and Balancing

In the second phase (`--only_get_stats=0`), each worker uses the computed thresholds to filter and balance their data.

**Process:**
1. Each worker waits for and loads the global `threshold.json` file
2. Applies per-class confidence thresholds via `get_keep_image_idx()` [filter_unlabel.py:181-221]()
3. Applies upsampling or downsampling to achieve target sample count per class
4. Writes filtered TFRecord files and sample images via `filter_image_by_idx()` [filter_unlabel.py:224-354]()

```mermaid
graph TD
    THRESH["threshold.json<br/>Global thresholds"]
    PRED["Prediction Files<br/>Classes & probabilities"]
    RAW["Raw TFRecord Files<br/>Original images"]
    
    LOAD["get_label_to_image_idx()<br/>Load predictions into memory"]
    KEEP["get_keep_image_idx()<br/>Apply thresholds & balancing"]
    FILTER["filter_image_by_idx()<br/>Write filtered TFRecords"]
    
    CONF["Check confidence<br/>prob >= threshold"]
    COUNT["Calculate copies<br/>num_image / available_samples"]
    SAMPLE["Probabilistic rounding<br/>for fractional copies"]
    
    TFRECORD["train-T-SSSSS-of-NNNNN<br/>Filtered TFRecord"]
    SAMPLES["samples/UID/image_*.jpeg<br/>Sample images for inspection"]
    STATS["stats_*.json<br/>Final counts per class"]
    
    THRESH --> LOAD
    PRED --> LOAD
    RAW --> FILTER
    
    LOAD --> KEEP
    KEEP --> CONF
    CONF --> COUNT
    COUNT --> SAMPLE
    SAMPLE --> FILTER
    
    FILTER --> TFRECORD
    FILTER --> SAMPLES
    FILTER --> STATS
```

Sources: [filter_unlabel.py:181-221](), [filter_unlabel.py:224-354]()

## Threshold Calculation Algorithm

The threshold calculation in `get_threshold()` ensures approximately `num_image` samples per class while maximizing confidence.

### Threshold Selection Logic

| Step | Action | Code Reference |
|------|--------|----------------|
| 1 | Generate probability thresholds from 0.00 to 1.00 in 0.01 increments | [filter_unlabel.py:605-609]() |
| 2 | For each class, count samples at each threshold level | [filter_unlabel.py:408-420]() |
| 3 | Aggregate counts across all shards via `get_total_counts()` | [filter_unlabel.py:361-398]() |
| 4 | Select highest threshold where `total_image >= num_image` | [filter_unlabel.py:452-464]() |
| 5 | Fall back to `min_threshold` if insufficient samples exist | [filter_unlabel.py:462-471]() |

The master job writes `threshold.json` containing per-class thresholds as tuples: `[confidence_threshold, available_sample_count]`.

**Key Functions:**

- `get_threshold()` [filter_unlabel.py:401-503](): Main threshold calculation and coordination logic
- `get_total_counts()` [filter_unlabel.py:361-398](): Aggregates statistics from all `prelim_stats_*.json` files
- `is_master_job()` [filter_unlabel.py:357-358](): Returns `True` only for `shard_id=0` and `task=0`

Sources: [filter_unlabel.py:401-503](), [filter_unlabel.py:361-398]()

## Class Balancing Mechanism

Class balancing ensures equal representation across categories, preventing the student model from being biased toward classes with more confident predictions.

### Upsampling and Downsampling

The system automatically adjusts sample counts in `get_keep_image_idx()`:

```mermaid
graph LR
    AVAIL["Available Samples<br/>at threshold T"]
    TARGET["Target: num_image"]
    RATIO["include_copy =<br/>num_image / available"]
    
    UP_COND["available < num_image"]
    UP_ACTION["Replicate samples<br/>multiple times"]
    UP_PROB["Probabilistic rounding<br/>for fractional copies"]
    
    DOWN_COND["available > num_image"]
    DOWN_ACTION["Sample fraction<br/>include_copy < 1.0"]
    DOWN_SKIP["Skip if upsample=0"]
    
    AVAIL --> RATIO
    TARGET --> RATIO
    
    RATIO --> UP_COND
    RATIO --> DOWN_COND
    
    UP_COND --> UP_ACTION
    UP_ACTION --> UP_PROB
    
    DOWN_COND --> DOWN_ACTION
    DOWN_ACTION --> DOWN_SKIP
```

**Implementation Logic** [filter_unlabel.py:198-211]():

```
include_copy = FLAGS.num_image / selected_threshold[uid][1]
if not FLAGS.upsample:
    include_copy = min(include_copy, 1)
prob = include_copy - int(include_copy)
include_copy = int(include_copy) + int(np.random.random() < prob)
```

- **Upsampling:** When `available < num_image`, samples are duplicated. For example, if `include_copy = 2.3`, each sample is included 2 times, plus a 30% chance of a third copy.
- **Downsampling:** When `available > num_image`, each sample has `include_copy < 1.0` probability of inclusion.
- **Probabilistic Rounding:** Ensures expected count equals `num_image` exactly.

Sources: [filter_unlabel.py:181-221]()

## Configuration Parameters

The filtering process is controlled by command-line flags defined in `filter_unlabel.py`:

| Flag | Type | Default | Purpose |
|------|------|---------|---------|
| `--num_image` | int | 1300 | Target number of samples per class |
| `--min_threshold` | float | 0.0 | Minimum confidence threshold to consider |
| `--max_prob` | float | 2.0 | Maximum probability (handles floating-point precision) |
| `--num_shards` | int | 128 | Total number of data shards |
| `--shard_id` | int | 0 | Current shard being processed (0 to num_shards-1) |
| `--only_get_stats` | int | 0 | 0=filter data, 1=collect statistics only |
| `--upsample` | int | 1 | Whether to upsample under-represented classes |
| `--use_all` | bool | False | Include all samples above threshold (ignore num_image) |
| `--use_top` | int | 1 | Use top-K samples by confidence |
| `--input_dir` | string | - | Directory containing raw TFRecord files |
| `--prediction_dir` | string | - | Directory containing prediction files |
| `--output_dir` | string | - | Directory for filtered output |
| `--prelim_stats_dir` | string | - | Directory for preliminary statistics |

Sources: [filter_unlabel.py:33-94]()

## Distributed Processing Workflow

The filtering process is designed for parallel execution across multiple workers (typically 128 shards):

```mermaid
graph TD
    SCRIPT["filter_unlabel.sh"]
    LOOP["Loop over shards 0 to 127"]
    
    STAT_CMD["python filter_unlabel.py<br/>--only_get_stats=1<br/>--shard_id=i"]
    PRELIM["prelim_stats_SSSSS_T.json"]
    WAIT1["Master waits for all<br/>prelim_stats files"]
    AGGREGATE["Master: get_total_counts()<br/>Aggregates & computes thresholds"]
    THRESH_OUT["threshold.json"]
    
    FILT_CMD["python filter_unlabel.py<br/>--only_get_stats=0<br/>--shard_id=i"]
    WAIT2["Workers wait for<br/>threshold.json"]
    PROCESS["Filter & balance data"]
    OUTPUT["train-T-SSSSS-of-NNNNN"]
    FINAL["Master: read_stats()<br/>Aggregates final counts"]
    
    SCRIPT --> LOOP
    LOOP --> STAT_CMD
    STAT_CMD --> PRELIM
    PRELIM --> WAIT1
    WAIT1 --> AGGREGATE
    AGGREGATE --> THRESH_OUT
    
    LOOP --> FILT_CMD
    THRESH_OUT --> WAIT2
    WAIT2 --> FILT_CMD
    FILT_CMD --> PROCESS
    PROCESS --> OUTPUT
    OUTPUT --> FINAL
```

### File-Based Coordination

The system uses file-based synchronization for distributed coordination:

**Statistics Phase Coordination:**
- Master job polls for all `prelim_stats_*.json` files via `get_total_counts()` [filter_unlabel.py:385-397]()
- Master waits until all shards have written their statistics
- Master aggregates and writes `threshold.json`

**Filtering Phase Coordination:**
- Non-master workers poll for `threshold.json` with 5-minute sleep intervals [filter_unlabel.py:492-494]()
- Workers retry loading JSON files to handle concurrent access [filter_unlabel.py:496-503]()
- After filtering completes, master aggregates `stats_*.json` files via `read_stats()` [filter_unlabel.py:519-568]()

Sources: [filter_unlabel.py:357-503](), [filter_unlabel.py:519-568]()

## Data Structures

### Label to Image Index

The `get_label_to_image_idx()` function [filter_unlabel.py:136-178]() builds an in-memory mapping:

```
label_to_image_idx = {
    <class_id>: [
        {
            'worker_id': <int>,      # Which replica generated this prediction
            'idx': <int>,            # Index within that replica's dataset
            'prob': <float>,         # Confidence score for predicted class
            'probabilities': [...]   # Full probability distribution
        },
        ...
    ],
    ...
}
```

This structure enables:
- Efficient sorting by confidence per class [filter_unlabel.py:190]()
- Quick lookup during filtering [filter_unlabel.py:318]()
- Tracking of sample provenance across workers

**Prediction File Format:**

Prediction files (generated by `predict_label.py`) store teacher model outputs as TFRecords with features:
- `classes`: Predicted class labels (int64 array)
- `probabilities`: Confidence scores per class (float32 array)

Sources: [filter_unlabel.py:136-178](), [filter_unlabel.py:152-177]()

### Keep Index Structure

The `get_keep_image_idx()` function [filter_unlabel.py:181-221]() produces:

```
keep_idx = {
    <worker_id>: {
        <image_idx>: [
            <label>,          # Assigned class label
            <prob>,           # Confidence score
            <include_copy>,   # Number of times to include this sample
            <probabilities>   # Full probability distribution
        ],
        ...
    },
    ...
}
```

This structure maps which images from each worker should be kept and how many times they should be replicated.

Sources: [filter_unlabel.py:181-221]()

## Output Files

The filtering process generates multiple output artifacts:

| File/Directory | Purpose | Created By | Phase |
|----------------|---------|------------|-------|
| `prelim_stats_SSSSS_T.json` | Per-shard confidence statistics | Each worker | Statistics |
| `total_counts.json` | Aggregated counts across all shards | Master only | Statistics |
| `total_counts_sum.json` | Cumulative counts by threshold | Master only | Statistics |
| `threshold.json` | Per-class confidence cutoffs | Master only | Statistics |
| `data/train-T-SSSSS-of-NNNNN` | Filtered TFRecord files | Each worker | Filtering |
| `samples/UID/*.jpeg` | Sample images for visual inspection | Each worker | Filtering |
| `stats/stats_SSSSS_T.json` | Final per-shard class counts | Each worker | Filtering |
| `stats/final_stats.json` | Aggregated final statistics | Master only | Filtering |

The filtered TFRecord files in the `data/` subdirectory are ready for use in student model training via `main.py --mode=train` with appropriate dataset configuration.

Sources: [filter_unlabel.py:299-300](), [filter_unlabel.py:405-425](), [filter_unlabel.py:448-480](), [filter_unlabel.py:565-567]()

## Sample Image Generation

For quality assurance, the system saves a random sample of filtered images to disk. The sampling probability is calculated as:

```python
sample_prob = 30000. / (FLAGS.num_image * 1000)
```

This ensures approximately 30,000 sample images are saved for visual inspection, regardless of the total dataset size [filter_unlabel.py:229]().

Samples are organized by class UID in the directory structure:
```
output_dir/samples/<UID>/image_<shard_id>_<task>_<cnt>_<prob>.jpeg
```

Where:
- `<UID>`: Class unique identifier
- `<shard_id>`: Shard number
- `<task>`: Task/worker ID
- `<cnt>`: Sample counter within that worker
- `<prob>`: Confidence score (e.g., 0.95)

The images are saved using `utils.save_pic()` [filter_unlabel.py:275]() after decoding from the raw bytes.

Sources: [filter_unlabel.py:229](), [filter_unlabel.py:267-275]()

## Integration with Training Pipeline

The filtered data integrates into the complete Noisy Student Training workflow:

```mermaid
graph LR
    TEACHER["Teacher Model<br/>Trained on labeled data"]
    PREDICT["predict.sh<br/>Generate predictions"]
    FILTER["filter_unlabel.sh<br/>Filter & balance"]
    COMBINE["Combine labeled +<br/>filtered unlabeled data"]
    STUDENT["Student Training<br/>main.py --mode=train"]
    REASSIGN["reassign.sh<br/>Regenerate pseudo-labels"]
    
    TEACHER --> PREDICT
    PREDICT --> FILTER
    FILTER --> COMBINE
    COMBINE --> STUDENT
    STUDENT --> REASSIGN
    REASSIGN -.->|Next iteration| FILTER
```

**Workflow Stages:**

1. **Initial Filtering:** After teacher model generates predictions on unlabeled data via `predict.sh`
2. **Student Training:** The filtered TFRecords in `output_dir/data/` are used alongside labeled data
3. **Iterative Refinement:** After training an improved student model, use `reassign.sh` to regenerate pseudo-labels on the already-filtered dataset (no need to re-filter)

For the complete SVHN workflow, see [SVHN Prediction and Filtering](#4.3). For ImageNet at scale, see [ImageNet Data Filtering](#5.3).

Sources: [README.md:27-50](), [README.md:66-90]()

## Error Handling and Edge Cases

### Insufficient High-Confidence Samples

When a class has fewer samples than `num_image` even at `min_threshold`, the system logs a warning and automatically enables upsampling:

```python
if total_image < FLAGS.num_image:
    assert prob_threshold[threshold_idx] == FLAGS.min_threshold
    tf.logging.info(
        'warning: too few images, {:s} only has {:d} images while we expect {:d} images, upsampling, threshold {:.3f}'.format(
            uid, total_image, FLAGS.num_image, prob_threshold[threshold_idx]))
```

The balancing mechanism will then replicate these samples multiple times [filter_unlabel.py:467-471]().

### Excess High-Confidence Samples

When a class has more samples than needed, the system downsamples with a warning:

```python
tf.logging.info('warning: too many images, {:s} has {:d} images while we expect {:d} images, down sampling, threshold {:.3f}'.format(
    uid, total_image, FLAGS.num_image, prob_threshold[threshold_idx]))
```

Sources: [filter_unlabel.py:467-474]()

### Master Job Coordination

Non-master jobs wait for the master to complete threshold calculation with polling and sleep:

```python
threshold_file = os.path.join(FLAGS.output_dir, 'threshold.json')
while not tf.gfile.Exists(threshold_file):
    tf.logging.info('waiting for the threshold file')
    time.sleep(300)  # sleep 5 min
```

This ensures all workers use consistent thresholds without race conditions [filter_unlabel.py:492-494]().

### File Loading Retry Logic

JSON file loading includes retry logic to handle concurrent access and incomplete writes:

```python
while True:
    try:
        with tf.gfile.Open(filename) as inf:
            counts = json.load(inf)
        break
    except:
        tf.logging.info('having error loading {:s}, retrying'.format(filename))
        pass
```

This pattern appears in multiple places to ensure robust distributed coordination [filter_unlabel.py:496-503](), [filter_unlabel.py:540-548]().

Sources: [filter_unlabel.py:492-503](), [filter_unlabel.py:540-548]()

## Performance Considerations

### Memory Usage

The system loads all predictions for a shard into memory via `get_label_to_image_idx()` [filter_unlabel.py:136-178](). For ImageNet with 1000 classes and millions of images per shard, this can consume several GB of RAM per worker. The default configuration of 128 shards keeps per-shard memory manageable.

### Parallel Execution

The filtering process is embarrassingly parallel:
- **Statistics Collection:** Each shard processes independently
- **Filtering:** Each shard filters independently after receiving thresholds

For fast execution on cloud infrastructure, run all shards in parallel:
```bash
for i in {0..127}; do
    python filter_unlabel.py --shard_id=$i --only_get_stats=1 &
done
wait
```

### Disk I/O Optimization

The system optimizes disk I/O through:
- **Batch Writing:** Accumulates 10,000 samples before flushing to disk [filter_unlabel.py:336-338]()
- **Prefetched Pipelines:** Uses `tf.data.experimental.AUTOTUNE` [filter_unlabel.py:117]()
- **Parallel Parsing:** `num_parallel_batches=16` for concurrent data processing [filter_unlabel.py:116]()

The `flush()` function [filter_unlabel.py:256-280]() handles periodic writes to avoid memory overflow while maintaining sequential write performance.

Sources: [filter_unlabel.py:107-118](), [filter_unlabel.py:336-338](), [filter_unlabel.py:256-280]()

---

# Page: SVHN Workflow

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

# Page: SVHN Data Preprocessing

# SVHN Data Preprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [local_scripts/svhn/prepro.sh](local_scripts/svhn/prepro.sh)

</details>



This page documents the SVHN data preprocessing pipeline, which prepares the raw SVHN dataset and downloads a pre-trained teacher model checkpoint for use in Noisy Student Training. This is the first step in the SVHN workflow and must be completed before training can begin.

For information about using the preprocessed data in training, see [SVHN Training Modes](#4.2). For the complete SVHN workflow including prediction and filtering, see [SVHN Workflow](#4).

## Purpose and Scope

The SVHN data preprocessing phase accomplishes two primary objectives:

1. **Data Processing**: Downloads and converts the raw SVHN dataset into TFRecord format suitable for training
2. **Teacher Model Setup**: Downloads a pre-trained teacher model checkpoint (97.9% accuracy on labeled SVHN data)

This preprocessing step is required only once per SVHN experiment setup. The output is consumed by both online training workflows (on-the-fly predictions) and offline workflows (pre-computed predictions).

Sources: [README.md:14-25](), [local_scripts/svhn/prepro.sh:1-26]()

## Preprocessing Pipeline Overview

The SVHN preprocessing pipeline is orchestrated by a single shell script that executes two sequential operations: data processing and checkpoint download.

**Preprocessing Pipeline Flow**

```mermaid
graph LR
    START["Start"] --> PREPRO["prepro.sh"]
    
    PREPRO --> PROC["proc_svhn.py"]
    PREPRO --> WGET["wget + tar"]
    
    PROC --> RAW["Raw SVHN Data<br/>data/svhn/raw"]
    RAW --> TFRECORD["TFRecord Files<br/>data/svhn/proc"]
    
    WGET --> CLOUD["Google Cloud Storage<br/>teacher_ckpt.tar.gz"]
    CLOUD --> CKPT["Teacher Checkpoint<br/>ckpt/teacher_ckpt"]
    
    TFRECORD --> OUTPUT["Preprocessed Data<br/>Ready for Training"]
    CKPT --> OUTPUT
    
    style PREPRO stroke-width:3px
    style OUTPUT stroke-width:3px
```

Sources: [local_scripts/svhn/prepro.sh:1-26]()

## Preprocessing Script Components

The preprocessing workflow consists of two main components executed by `local_scripts/svhn/prepro.sh`:

### Component 1: Data Processing with proc_svhn.py

The script invokes `proc_svhn.py` to convert raw SVHN data into TFRecord format:

```bash
python proc_svhn.py \
  --task_name=svhn \
  --raw_data_dir=data/svhn/raw \
  --output_dir=data/svhn/proc
```

**Parameters**:
- `--task_name=svhn`: Identifies the dataset type for processing
- `--raw_data_dir=data/svhn/raw`: Location of downloaded raw SVHN files
- `--output_dir=data/svhn/proc`: Destination for processed TFRecord files

Sources: [local_scripts/svhn/prepro.sh:18-21]()

### Component 2: Teacher Checkpoint Download

The script downloads and extracts a pre-trained teacher model checkpoint:

```bash
mkdir ckpt
wget https://storage.googleapis.com/noisystudent/ckpts/svhn/teacher_ckpt.tar.gz \
  -O ckpt/teacher_ckpt.tar.gz
cd ckpt && tar xzvf teacher_ckpt.tar.gz
```

The teacher checkpoint is a pre-trained EfficientNet model achieving 97.9% accuracy on labeled SVHN data. This model serves as the starting point for generating pseudo-labels in the Noisy Student Training workflow.

Sources: [local_scripts/svhn/prepro.sh:23-25](), [README.md:19]()

## Directory Structure and Data Flow

The preprocessing script establishes a specific directory structure that subsequent training and prediction scripts depend on:

**Directory Structure Before and After Preprocessing**

```mermaid
graph TB
    subgraph "Before Preprocessing"
        NONE["(Empty or minimal structure)"]
    end
    
    subgraph "After prepro.sh Execution"
        DATA_DIR["data/"]
        SVHN_DIR["data/svhn/"]
        RAW_DIR["data/svhn/raw/"]
        PROC_DIR["data/svhn/proc/"]
        
        CKPT_DIR["ckpt/"]
        TEACHER_TAR["ckpt/teacher_ckpt.tar.gz"]
        TEACHER_DIR["ckpt/teacher_ckpt/"]
        
        DATA_DIR --> SVHN_DIR
        SVHN_DIR --> RAW_DIR
        SVHN_DIR --> PROC_DIR
        
        CKPT_DIR --> TEACHER_TAR
        CKPT_DIR --> TEACHER_DIR
    end
    
    NONE --> DATA_DIR
    NONE --> CKPT_DIR
```

### Expected Directory Contents

| Directory | Contents | Purpose |
|-----------|----------|---------|
| `data/svhn/raw/` | Raw SVHN dataset files | Input to `proc_svhn.py` |
| `data/svhn/proc/` | TFRecord files (train, test, unlabeled) | Input to training and prediction scripts |
| `ckpt/teacher_ckpt/` | Teacher model checkpoint files | Initial teacher model for pseudo-label generation |
| `ckpt/teacher_ckpt.tar.gz` | Compressed checkpoint archive | Downloaded file (can be deleted after extraction) |

Sources: [local_scripts/svhn/prepro.sh:16-25]()

## Running the Preprocessing Script

Execute the preprocessing script from the repository root directory:

```bash
bash local_scripts/svhn/prepro.sh
```

**Prerequisites**:
- Python environment with required dependencies installed
- Internet connection for downloading teacher checkpoint (~100MB)
- Sufficient disk space for SVHN dataset and checkpoint

**Execution Time**:
- Data processing: Varies based on system, typically a few minutes
- Checkpoint download: Depends on network speed, typically 1-2 minutes

Sources: [README.md:20](), [local_scripts/svhn/prepro.sh:1-26]()

## Preprocessing Output and Verification

### Expected Output Files

After successful execution, the following structure should exist:

**TFRecord Files in data/svhn/proc/**:
- Labeled training data TFRecords
- Test/validation data TFRecords  
- Unlabeled training data TFRecords (for semi-supervised learning)

**Checkpoint Files in ckpt/teacher_ckpt/**:
- Model checkpoint files (e.g., `model.ckpt-*`)
- Checkpoint metadata files
- Graph definition files

### Verification Steps

To verify preprocessing completed successfully:

1. **Check TFRecord Directory**: Confirm `data/svhn/proc/` contains TFRecord files
2. **Check Checkpoint Directory**: Confirm `ckpt/teacher_ckpt/` contains checkpoint files
3. **Verify Checkpoint Integrity**: The teacher checkpoint should be loadable by TensorFlow

**Preprocessing Success Criteria**:
- `proc_svhn.py` completes without errors
- `wget` successfully downloads the teacher checkpoint archive
- `tar` extracts checkpoint files without errors
- Checkpoint directory contains complete model files

Sources: [local_scripts/svhn/prepro.sh:1-26]()

## Integration with Training Workflow

The preprocessing outputs serve as inputs to subsequent SVHN workflow stages:

**Workflow Integration Diagram**

```mermaid
graph LR
    PREPRO["prepro.sh<br/>Preprocessing"] --> DATA["Processed TFRecords<br/>data/svhn/proc"]
    PREPRO --> TEACHER["Teacher Checkpoint<br/>ckpt/teacher_ckpt"]
    
    DATA --> TRAIN["run.sh<br/>Online Training"]
    TEACHER --> TRAIN
    
    DATA --> PREDICT["predict.sh<br/>Offline Prediction"]
    TEACHER --> PREDICT
    
    TRAIN --> EVAL["Model Evaluation"]
    PREDICT --> FILTER["filter_unlabel.sh<br/>Data Filtering"]
    FILTER --> OFFLINE["run_offline.sh<br/>Offline Training"]
    
    style PREPRO stroke-width:3px
    style DATA stroke-width:2px
    style TEACHER stroke-width:2px
```

**Data Flow to Training Modes**:
- **Online Mode** (`run.sh`): Uses processed TFRecords and teacher checkpoint directly for on-the-fly pseudo-label generation during training
- **Offline Mode** (`predict.sh` → `filter_unlabel.sh` → `run_offline.sh`): Uses processed TFRecords and teacher checkpoint to pre-compute and store pseudo-labels before training

For detailed information about these training modes, see [SVHN Training Modes](#4.2).

Sources: [README.md:14-42](), [local_scripts/svhn/prepro.sh:1-26]()

## Teacher Model Specifications

The downloaded teacher checkpoint has the following characteristics:

| Property | Value |
|----------|-------|
| **Accuracy** | 97.9% on labeled SVHN data |
| **Training Data** | Labeled SVHN training set only |
| **Model Architecture** | EfficientNet (specific variant not specified in preprocessing script) |
| **Purpose** | Generate initial pseudo-labels for unlabeled data |
| **Storage Location** | `ckpt/teacher_ckpt/` |
| **Source URL** | `https://storage.googleapis.com/noisystudent/ckpts/svhn/teacher_ckpt.tar.gz` |

This teacher model serves as the starting point for the iterative Noisy Student Training process. After the first student model is trained and achieves better performance, it can replace the teacher through the label reassignment process (see [SVHN Label Reassignment](#4.4)).

Sources: [README.md:19](), [local_scripts/svhn/prepro.sh:24]()

## Troubleshooting

### Common Issues

**Issue: proc_svhn.py not found**
- **Cause**: Script executed from incorrect directory
- **Solution**: Ensure you run `prepro.sh` from the repository root directory

**Issue: Checkpoint download fails**
- **Cause**: Network connectivity or Google Cloud Storage access issues
- **Solution**: Check internet connection; manually download from the URL if needed

**Issue: Insufficient disk space**
- **Cause**: Not enough space for dataset and checkpoint
- **Solution**: Ensure adequate disk space (recommend 1GB+ free space)

**Issue: tar extraction fails**
- **Cause**: Incomplete download or corrupted archive
- **Solution**: Delete `ckpt/teacher_ckpt.tar.gz` and re-run the script

Sources: [local_scripts/svhn/prepro.sh:1-26]()

## Next Steps

After successful preprocessing:

1. **Verify Setup**: Confirm all output files exist in expected locations
2. **Choose Training Mode**: 
   - For quick experimentation: Use online training with `run.sh` (see [SVHN Training Modes](#4.2))
   - For efficient training: Use offline prediction workflow with `predict.sh` (see [SVHN Prediction and Filtering](#4.3))
3. **Alternative Interface**: For interactive experimentation, use the Colab notebook (see [SVHN Quick Start with Colab](#2.1))

The preprocessed data and teacher checkpoint are now ready for use in the Noisy Student Training pipeline.

Sources: [README.md:14-52]()

---

# Page: SVHN Training Modes

# SVHN Training Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [local_scripts/svhn/run.sh](local_scripts/svhn/run.sh)
- [local_scripts/svhn/svhn_offline.sh](local_scripts/svhn/svhn_offline.sh)

</details>



## Purpose and Scope

This document explains the two training modes available for SVHN experiments in the Noisy Student Training framework: **online mode** and **offline mode**. These modes differ in how pseudo-labels are generated from the teacher model during student training. The choice between modes affects training speed, storage requirements, and iteration flexibility.

For information about SVHN data preprocessing and initial setup, see [SVHN Data Preprocessing](#4.1). For details on the prediction and filtering pipeline used in offline mode, see [SVHN Prediction and Filtering](#4.3).

---

## Training Mode Overview

The SVHN workflow provides two distinct approaches for incorporating pseudo-labeled unlabeled data during student model training:

| Mode | Script | Pseudo-Label Generation | Storage Requirements | Training Speed |
|------|--------|------------------------|---------------------|----------------|
| **Online** | `run.sh` | On-the-fly during training | Low (no predictions stored) | Slower (teacher inference overhead) |
| **Offline** | `svhn_offline.sh` | Pre-computed and filtered | High (predictions stored to disk) | Faster (direct data loading) |

Both modes train a student model using labeled data combined with pseudo-labeled unlabeled data, but they differ in the mechanism for obtaining pseudo-labels from the teacher model.

**Sources:** [README.md:14-42](), [local_scripts/svhn/run.sh](), [local_scripts/svhn/svhn_offline.sh]()

---

## Online Training Mode

### Operation

Online mode executes the complete Noisy Student Training workflow in a single script invocation. The teacher model loads into memory and generates pseudo-labels on-the-fly as the student model requests unlabeled data batches during training.

### Workflow Diagram

```mermaid
graph TD
    START["Start Training"] --> INIT["Initialize Student Model"]
    INIT --> LOAD_TEACHER["Load Teacher Model<br/>(teacher_model_path)"]
    LOAD_TEACHER --> TRAINING_LOOP["Training Loop"]
    
    TRAINING_LOOP --> BATCH_REQUEST["Request Training Batch"]
    BATCH_REQUEST --> LABELED_OR_UNLABELED{"Labeled or<br/>Unlabeled Data?"}
    
    LABELED_OR_UNLABELED -->|"Labeled"| LABELED_DATA["Load from<br/>label_data_dir"]
    LABELED_OR_UNLABELED -->|"Unlabeled"| UNLABELED_DATA["Load from<br/>unlabel_data_dir"]
    
    UNLABELED_DATA --> TEACHER_INFERENCE["Teacher Model Inference<br/>(Generate Pseudo-Labels)"]
    TEACHER_INFERENCE --> PSEUDO_LABELS["Pseudo-Labels<br/>(Softmax Probabilities)"]
    
    LABELED_DATA --> COMBINE["Combine Batch"]
    PSEUDO_LABELS --> COMBINE
    
    COMBINE --> AUGMENT["Apply Augmentation<br/>(RandAugment, Noise)"]
    AUGMENT --> STUDENT_UPDATE["Update Student Model"]
    
    STUDENT_UPDATE --> CHECKPOINT{"Checkpoint<br/>Step?"}
    CHECKPOINT -->|"Yes"| SAVE["Save Checkpoint"]
    CHECKPOINT -->|"No"| CONTINUE{"Training<br/>Complete?"}
    SAVE --> CONTINUE
    
    CONTINUE -->|"No"| TRAINING_LOOP
    CONTINUE -->|"Yes"| EVAL["Run Evaluation<br/>(mode=eval)"]
    EVAL --> END["End Training"]
```

**Sources:** [README.md:22-24](), [local_scripts/svhn/run.sh:20-40]()

### Configuration

The online mode script `run.sh` configures training with both teacher and student specifications:

**Key Flags for Online Mode:**

| Flag | Value | Purpose |
|------|-------|---------|
| `--teacher_model_name` | `efficientnet-b0` | Architecture of the teacher model |
| `--teacher_model_path` | `ckpt/teacher_ckpt/model.ckpt` | Pre-trained teacher checkpoint |
| `--unlabel_data_dir` | `./data/svhn/proc/unlabeled` | Raw unlabeled TFRecords (no predictions) |
| `--label_data_dir` | `./data/svhn/proc` | Labeled training/validation data |
| `--unlabel_ratio` | `5` | Ratio of unlabeled to labeled samples per batch |

[local_scripts/svhn/run.sh:36-40]()

**Training Phase Configuration:**
```bash
python main.py \
    --model_name=efficientnet-b0 \
    --teacher_model_name=efficientnet-b0 \
    --teacher_model_path=ckpt/teacher_ckpt/model.ckpt \
    --unlabel_data_dir=./data/svhn/proc/unlabeled \
    --unlabel_ratio=5
```

The presence of `--teacher_model_path` triggers the online prediction logic within `main.py`, which loads the teacher model and performs inference during the data input pipeline.

**Sources:** [local_scripts/svhn/run.sh:21-40]()

### Data Flow in Online Mode

```mermaid
graph LR
    subgraph "Data Sources"
        LABELED["Labeled TFRecords<br/>label_data_dir"]
        UNLABELED["Unlabeled TFRecords<br/>unlabel_data_dir"]
    end
    
    subgraph "Teacher Model"
        TEACHER_CKPT["Teacher Checkpoint<br/>teacher_model_path"]
        TEACHER_MODEL["Teacher EfficientNet<br/>teacher_model_name"]
    end
    
    subgraph "Training Pipeline"
        DATA_INPUT["DataInput Pipeline<br/>(data_input.py)"]
        TEACHER_PRED["On-the-fly Prediction"]
        COMBINE["Combine & Augment"]
        STUDENT["Student Model<br/>(efficientnet_model.py)"]
    end
    
    TEACHER_CKPT --> TEACHER_MODEL
    LABELED --> DATA_INPUT
    UNLABELED --> DATA_INPUT
    
    DATA_INPUT --> TEACHER_PRED
    TEACHER_MODEL --> TEACHER_PRED
    
    TEACHER_PRED --> COMBINE
    COMBINE --> STUDENT
    STUDENT --> CKPT["Student Checkpoint<br/>model_dir"]
```

**Sources:** [local_scripts/svhn/run.sh]()

### Advantages and Limitations

**Advantages:**
- **Simplicity:** Single script execution (`bash local_scripts/svhn/run.sh`)
- **Storage Efficiency:** No intermediate prediction files stored
- **Quick Iteration:** Immediate training without preprocessing steps
- **Suitable for SVHN:** Small dataset size (~531K unlabeled images) makes on-the-fly prediction feasible

**Limitations:**
- **Computational Overhead:** Teacher inference repeated every epoch
- **Training Speed:** Slower than offline mode due to dual model execution
- **Memory Requirements:** Both teacher and student models must fit in memory simultaneously
- **No Prediction Reuse:** Cannot reuse teacher predictions across multiple training runs

**Sources:** [README.md:23]()

---

## Offline Training Mode

### Operation

Offline mode separates the prediction and training phases. The teacher model generates predictions on unlabeled data once, stores them to disk after filtering, and subsequent student training loads these pre-computed pseudo-labels directly. This mode requires a multi-step workflow but enables faster training iterations.

### Workflow Diagram

```mermaid
graph TD
    START["Start Offline Workflow"] --> PREDICT["Step 1: Generate Predictions<br/>(predict.sh)"]
    
    PREDICT --> PRED_FILES["Prediction Files<br/>(128 shards)"]
    
    PRED_FILES --> STATS1["Step 2: Collect Statistics<br/>(filter_unlabel.sh 1)"]
    STATS1 --> PRELIM["Preliminary Statistics<br/>(prelim_stats_*.json)"]
    
    PRELIM --> THRESHOLD["Calculate Thresholds<br/>(master job aggregates)"]
    THRESHOLD --> THRESH_FILE["threshold.json"]
    
    THRESH_FILE --> FILTER["Step 3: Filter & Balance<br/>(filter_unlabel.sh 0)"]
    FILTER --> FILTERED_DATA["Filtered TFRecords<br/>filter_data/data"]
    
    FILTERED_DATA --> TRAIN["Step 4: Train Student<br/>(svhn_offline.sh)"]
    
    TRAIN --> LOAD_LABELED["Load Labeled Data"]
    TRAIN --> LOAD_FILTERED["Load Filtered Pseudo-Labels"]
    
    LOAD_LABELED --> COMBINE_TRAIN["Combine & Augment"]
    LOAD_FILTERED --> COMBINE_TRAIN
    
    COMBINE_TRAIN --> STUDENT["Student Training<br/>(NO teacher model loaded)"]
    
    STUDENT --> EVAL["Evaluation"]
    EVAL --> END["End Workflow"]
```

**Sources:** [README.md:27-42]()

### Multi-Step Workflow

The offline mode requires executing multiple scripts in sequence:

#### Step 1: Prediction Generation

```bash
# Run prediction across 128 shards (parallelizable)
bash local_scripts/svhn/predict.sh
```

Generates teacher predictions for all unlabeled data, storing class probabilities and predicted labels to TFRecords. Predictions are sharded to enable parallel processing.

#### Step 2: Statistics Collection

```bash
# Collect statistics from all shards
bash local_scripts/svhn/filter_unlabel.sh 1
```

Each shard computes class distribution statistics. The master job (shard 0) aggregates these statistics to calculate per-class confidence thresholds.

#### Step 3: Data Filtering and Balancing

```bash
# Filter data based on thresholds
bash local_scripts/svhn/filter_unlabel.sh 0
```

Filters unlabeled samples based on confidence thresholds and balances class distribution. Outputs filtered TFRecords to `filter_data/data/`.

#### Step 4: Student Training

```bash
# Train using pre-filtered predictions
bash local_scripts/svhn/svhn_offline.sh
```

Trains the student model using the filtered pseudo-labeled data combined with labeled data.

**Sources:** [README.md:29-41]()

### Configuration Differences

The offline mode script `svhn_offline.sh` differs from online mode in key ways:

**Key Configuration Changes:**

| Flag | Online Mode Value | Offline Mode Value |
|------|-------------------|-------------------|
| `--teacher_model_path` | `ckpt/teacher_ckpt/model.ckpt` | **Not specified** |
| `--teacher_model_name` | `efficientnet-b0` | **Not specified** |
| `--unlabel_data_dir` | `./data/svhn/proc/unlabeled` | `./data/svhn/predict/filter_data/data` |

[local_scripts/svhn/svhn_offline.sh:38]()

**Offline Training Configuration:**
```bash
python main.py \
    --model_name=efficientnet-b0 \
    --unlabel_data_dir=./data/svhn/predict/filter_data/data \
    --unlabel_ratio=5
    # No teacher_model_path or teacher_model_name flags
```

The absence of teacher model flags indicates to `main.py` that pseudo-labels are already present in the unlabeled TFRecords, so no teacher inference is needed.

**Sources:** [local_scripts/svhn/svhn_offline.sh:20-38]()

### Data Flow in Offline Mode

```mermaid
graph TB
    subgraph "Preprocessing (One-time)"
        UNLABELED_RAW["Raw Unlabeled Data<br/>data/svhn/proc/unlabeled"]
        TEACHER["Teacher Model<br/>(predict.sh)"]
        PREDICTIONS["Prediction Shards<br/>(128 TFRecords)"]
        FILTER_PROCESS["Filtering Pipeline<br/>(filter_unlabel.sh)"]
        FILTERED["Filtered Pseudo-Labels<br/>predict/filter_data/data"]
        
        UNLABELED_RAW --> TEACHER
        TEACHER --> PREDICTIONS
        PREDICTIONS --> FILTER_PROCESS
        FILTER_PROCESS --> FILTERED
    end
    
    subgraph "Training (Repeatable)"
        LABELED_TRAIN["Labeled Data<br/>data/svhn/proc"]
        FILTERED_TRAIN["Filtered Pseudo-Labels"]
        DATA_INPUT_OFF["DataInput Pipeline<br/>(reads pre-computed labels)"]
        STUDENT_OFF["Student Model Training"]
        CHECKPOINT_OFF["Student Checkpoint"]
        
        LABELED_TRAIN --> DATA_INPUT_OFF
        FILTERED_TRAIN --> DATA_INPUT_OFF
        DATA_INPUT_OFF --> STUDENT_OFF
        STUDENT_OFF --> CHECKPOINT_OFF
    end
    
    FILTERED -.->|"Points to same data"| FILTERED_TRAIN
```

**Sources:** [README.md:29-41](), [local_scripts/svhn/svhn_offline.sh]()

### Advantages and Limitations

**Advantages:**
- **Training Speed:** Faster training since teacher inference is eliminated
- **Prediction Reuse:** Pre-computed predictions can be used for multiple training runs with different hyperparameters
- **Memory Efficiency:** Only student model needs to be in memory during training
- **Checkpoint Flexibility:** Easy to experiment with different student architectures using same predictions
- **Quality Control:** Filtering step removes low-confidence predictions before training

**Limitations:**
- **Storage Requirements:** Must store prediction files and filtered data (~2x unlabeled dataset size)
- **Workflow Complexity:** Requires executing four separate scripts in sequence
- **Preprocessing Time:** Initial prediction and filtering takes significant time
- **Stale Predictions:** Predictions don't update during student training (requires reassignment for iteration)

**Sources:** [README.md:23](), [README.md:27-41]()

---

## Training Mode Comparison

### Execution Path Comparison

```mermaid
graph TD
    subgraph "Online Mode Execution"
        O_START["bash run.sh"] --> O_TRAIN["main.py --mode=train"]
        O_TRAIN --> O_LOAD_TEACHER["Load Teacher<br/>(teacher_model_path)"]
        O_TRAIN --> O_LOAD_UNLABELED["Load Unlabeled<br/>(proc/unlabeled)"]
        O_LOAD_TEACHER --> O_INFERENCE["On-the-fly Inference"]
        O_LOAD_UNLABELED --> O_INFERENCE
        O_INFERENCE --> O_STUDENT["Train Student"]
        O_STUDENT --> O_EVAL["main.py --mode=eval"]
    end
    
    subgraph "Offline Mode Execution"
        F_PREDICT["bash predict.sh"] --> F_STATS1["bash filter_unlabel.sh 1"]
        F_STATS1 --> F_FILTER["bash filter_unlabel.sh 0"]
        F_FILTER --> F_FILTERED["Filtered Data<br/>(filter_data/data)"]
        F_FILTERED --> F_TRAIN["bash svhn_offline.sh"]
        F_TRAIN --> F_MAIN["main.py --mode=train"]
        F_MAIN --> F_LOAD_FILTERED["Load Filtered Data<br/>(NO teacher)"]
        F_LOAD_FILTERED --> F_STUDENT["Train Student"]
        F_STUDENT --> F_EVAL["main.py --mode=eval"]
    end
```

**Sources:** [local_scripts/svhn/run.sh](), [local_scripts/svhn/svhn_offline.sh](), [README.md:22-41]()

### Performance Characteristics

| Characteristic | Online Mode | Offline Mode |
|---------------|-------------|--------------|
| **Initial Setup Time** | Minutes (download data + teacher) | Hours (download + predict + filter) |
| **Training Iteration Time** | Slower (teacher inference per epoch) | Faster (direct data loading) |
| **Disk Space** | ~600 MB (data + checkpoints) | ~2 GB (data + predictions + filtered + checkpoints) |
| **Memory Usage** | High (teacher + student in memory) | Lower (student only) |
| **Flexibility** | Immediate training start | Multiple training runs without re-prediction |
| **Typical Use Case** | Quick experiments, prototyping | Production training, hyperparameter tuning |

### Selection Criteria

**Choose Online Mode When:**
- Running initial experiments or quick prototypes
- Storage space is limited
- Dataset is small (SVHN scale: ~531K unlabeled images)
- Single training run is expected
- Simplicity is prioritized over training speed

**Choose Offline Mode When:**
- Multiple training runs are planned (hyperparameter tuning)
- Training speed is critical (frequent checkpoints, long training)
- Running on constrained memory devices (single GPU)
- Prediction quality inspection is needed before training
- Iterative label reassignment is planned (see [SVHN Label Reassignment](#4.4))

**Sources:** [README.md:23](), [README.md:27-41]()

---

## Code Integration Points

### Online Mode Implementation

When `main.py` detects the presence of `--teacher_model_path`, it triggers online prediction logic within the data input pipeline:

**Detection Logic:** [main.py]() checks for `FLAGS.teacher_model_path` and passes it to the `DataInput` class initialization. The data input pipeline then:

1. Loads the teacher model using `utils.init_from_ckpt()`
2. Performs inference on unlabeled batches in `data_input.py`
3. Applies temperature scaling via `FLAGS.teacher_softmax_temp`
4. Returns pseudo-labels alongside input images

### Offline Mode Implementation

When `--teacher_model_path` is absent, `main.py` expects pseudo-labels to already exist in the TFRecords:

**Data Format:** Filtered TFRecords in `filter_data/data/` contain:
- `image`: Encoded image bytes
- `label`: Pseudo-label (hard or soft probabilities)
- `image_name`: Original filename for tracking

The `DataInput` class reads these pre-computed labels directly without invoking any teacher model.

**Sources:** [local_scripts/svhn/run.sh:36-40](), [local_scripts/svhn/svhn_offline.sh:38]()

---

## Example Usage Scenarios

### Scenario 1: First-Time SVHN Experiment

```bash
# Prerequisites: Run prepro.sh first (see SVHN Data Preprocessing)
bash local_scripts/svhn/prepro.sh

# Quick start with online mode
bash local_scripts/svhn/run.sh
# Expected output: ~98.6% accuracy after training
```

### Scenario 2: Hyperparameter Tuning

```bash
# One-time preprocessing
bash local_scripts/svhn/predict.sh
bash local_scripts/svhn/filter_unlabel.sh 1
bash local_scripts/svhn/filter_unlabel.sh 0

# Multiple training runs with different settings
# Modify svhn_offline.sh hyperparameters and run repeatedly:
bash local_scripts/svhn/svhn_offline.sh  # Run 1: default params
# Edit randaug_mag, final_base_lr, etc.
bash local_scripts/svhn/svhn_offline.sh  # Run 2: different params
```

### Scenario 3: Iterative Refinement

```bash
# Initial training with offline mode
bash local_scripts/svhn/predict.sh
bash local_scripts/svhn/filter_unlabel.sh 1
bash local_scripts/svhn/filter_unlabel.sh 0
bash local_scripts/svhn/svhn_offline.sh

# If improved model is obtained, reassign labels
bash local_scripts/svhn/reassign.sh  # Uses new student as teacher
bash local_scripts/svhn/svhn_offline.sh  # Train next iteration
```

See [SVHN Label Reassignment](#4.4) for details on the iterative refinement process.

**Sources:** [README.md:18-50]()

---

## Summary

The SVHN training modes provide flexibility in balancing simplicity, speed, and resource constraints:

- **Online mode** (`run.sh`): Simple single-script execution with on-the-fly teacher predictions, suitable for quick experiments on small datasets
- **Offline mode** (`svhn_offline.sh`): Multi-stage workflow with pre-computed predictions, optimized for repeated training runs and iterative refinement

Both modes implement the same Noisy Student Training methodology but differ in the execution strategy for generating pseudo-labels. The choice depends on the specific requirements of the experiment: prioritize online mode for rapid prototyping, offline mode for production training and hyperparameter optimization.

**Sources:** [README.md:14-52](), [local_scripts/svhn/run.sh](), [local_scripts/svhn/svhn_offline.sh]()

---

# Page: SVHN Prediction and Filtering

# SVHN Prediction and Filtering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [local_scripts/svhn/filter_unlabel.sh](local_scripts/svhn/filter_unlabel.sh)
- [local_scripts/svhn/predict.sh](local_scripts/svhn/predict.sh)

</details>



This document explains the prediction and filtering workflow for SVHN experiments in Noisy Student Training. It covers how a trained teacher model generates pseudo-labels for unlabeled data and how those predictions are filtered based on confidence thresholds and class balancing constraints.

For information about SVHN data preprocessing and teacher setup, see [SVHN Data Preprocessing](#4.1). For training with these filtered predictions, see [SVHN Training Modes](#4.2). For technical implementation details of the prediction and filtering modules, see [Prediction and Filtering Systems](#6.4).

## Overview

The prediction and filtering process converts unlabeled SVHN data into high-confidence pseudo-labeled data suitable for student training. This process consists of two main phases:

1. **Prediction Phase**: A trained teacher model generates class predictions and confidence scores for unlabeled images
2. **Filtering Phase**: A two-pass process that collects statistics, calculates per-class confidence thresholds, and filters/balances the data

The entire pipeline operates on data distributed across 128 shards to enable parallel processing.

```mermaid
graph TD
    A["Teacher Model<br/>(ckpt/teacher_ckpt/model.ckpt)"] --> B["predict.sh<br/>128 shards parallel"]
    C["Unlabeled Data<br/>(data/svhn/proc/unlabeled/extra-*.tfrecord)"] --> B
    B --> D["Prediction Files<br/>(data/svhn/predict/predict_label/)"]
    D --> E["filter_unlabel.sh --only_get_stats=1<br/>Statistics Collection"]
    E --> F["Preliminary Stats<br/>(prelim_stats_*.json)"]
    F --> G["Master Job<br/>(shard_id=0)"]
    G --> H["Threshold File<br/>(threshold.json)"]
    H --> I["filter_unlabel.sh --only_get_stats=0<br/>Filtering & Balancing"]
    I --> J["Filtered TFRecords<br/>(data/svhn/predict/filter_data/)"]
```

**Sources:** [README.md:27-42](), [local_scripts/svhn/predict.sh:1-42](), [local_scripts/svhn/filter_unlabel.sh:1-42]()

## Prediction Phase

The prediction phase generates pseudo-labels for unlabeled SVHN data by running inference with a trained teacher model. The `predict.sh` script orchestrates this process across 128 shards.

### Prediction Script Execution

The prediction script [`local_scripts/svhn/predict.sh`]() iterates through all 128 shards and invokes `main.py` in predict mode for each shard:

```mermaid
graph LR
    A["predict.sh"] --> B["main.py --mode=predict"]
    B --> C["shard_id=0"]
    B --> D["shard_id=1"]
    B --> E["..."]
    B --> F["shard_id=127"]
    C --> G["prediction_dir/predict_label_0.tfrecord"]
    D --> H["prediction_dir/predict_label_1.tfrecord"]
    F --> I["prediction_dir/predict_label_127.tfrecord"]
```

**Sources:** [local_scripts/svhn/predict.sh:24-41]()

### Key Prediction Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `model_name` | `efficientnet-b0` | Teacher model architecture |
| `mode` | `predict` | Runs inference without training |
| `predict_ckpt_path` | `ckpt/teacher_ckpt/model.ckpt` | Path to trained teacher checkpoint |
| `num_shards` | `128` | Total number of data shards |
| `shard_id` | `0..127` | Current shard index |
| `file_prefix` | `extra` | Prefix for unlabeled data files |
| `output_dir` | `${prediction_dir}` | Where prediction files are written |

**Sources:** [local_scripts/svhn/predict.sh:26-40]()

### Prediction Output Format

Each shard produces a prediction file containing:
- Image identifiers
- Predicted class labels
- Class probability distributions (softmax outputs)

The predictions are stored in the directory structure:
```
data/svhn/predict/
├── info/
├── predict_label/
│   ├── predict_label_0.tfrecord
│   ├── predict_label_1.tfrecord
│   └── ... (128 files total)
```

**Sources:** [local_scripts/svhn/predict.sh:18-21]()

### Parallel Execution

The prediction loop in [`local_scripts/svhn/predict.sh:24-41`]() runs sequentially by default, but the comment on line 23 notes that "Prediction jobs for different shards can run in parallel if you have multiple GPUs/TPUs". Users can parallelize this by launching multiple script instances with different shard ranges.

**Sources:** [local_scripts/svhn/predict.sh:23-41](), [README.md:31-32]()

## Filtering Phase

The filtering phase uses a two-pass approach to select high-confidence pseudo-labeled samples while maintaining class balance. This process is controlled by the `filter_unlabel.sh` script with the `only_get_stats` parameter.

```mermaid
graph TD
    subgraph "Pass 1: Statistics Collection"
        A["filter_unlabel.sh 1<br/>(only_get_stats=1)"] --> B["filter_unlabel.py<br/>shard_id=0..127"]
        B --> C["Read predictions<br/>(prediction_dir)"]
        B --> D["Compute per-shard stats<br/>(class counts, max probs)"]
        D --> E["Write prelim_stats_<shard_id>.json<br/>(prelim_stats_dir)"]
    end
    
    subgraph "Master Aggregation"
        F["Master Job<br/>(shard_id=0)"] --> G["Aggregate all prelim_stats"]
        G --> H["Calculate per-class thresholds<br/>(target: num_image samples/class)"]
        H --> I["Write threshold.json<br/>(info_dir)"]
    end
    
    subgraph "Pass 2: Filtering"
        J["filter_unlabel.sh 0<br/>(only_get_stats=0)"] --> K["filter_unlabel.py<br/>shard_id=0..127"]
        K --> L["Read threshold.json"]
        K --> M["Filter samples by confidence"]
        M --> N["Balance class distribution"]
        N --> O["Write filtered TFRecords<br/>(output_dir)"]
    end
    
    E --> F
    I --> J
```

**Sources:** [local_scripts/svhn/filter_unlabel.sh:1-42](), [README.md:34-38]()

### Phase 1: Statistics Collection

In the first pass, `filter_unlabel.sh` is invoked with parameter `1`:

```bash
bash local_scripts/svhn/filter_unlabel.sh 1
```

This triggers `filter_unlabel.py` with `--only_get_stats=1` for each shard. The script:

1. Reads predictions from `prediction_dir`
2. Computes statistics per shard (class distributions, confidence scores)
3. Writes preliminary statistics to `prelim_stats_dir/prelim_stats_<shard_id>.json`

The master job (`shard_id=0`) aggregates all preliminary statistics and calculates global confidence thresholds to ensure approximately `num_image` samples per class.

**Sources:** [local_scripts/svhn/filter_unlabel.sh:17-40](), [README.md:34-35]()

### Phase 2: Filtering and Balancing

In the second pass, `filter_unlabel.sh` is invoked with parameter `0`:

```bash
bash local_scripts/svhn/filter_unlabel.sh 0
```

This triggers `filter_unlabel.py` with `--only_get_stats=0` for each shard. The script:

1. Reads the global `threshold.json` file
2. Filters samples based on per-class confidence thresholds
3. Applies minimum threshold constraint (`min_threshold=0.3`)
4. Balances the class distribution
5. Writes filtered TFRecords to `output_dir`

**Sources:** [local_scripts/svhn/filter_unlabel.sh:17-40](), [README.md:37-38]()

### Filtering Parameters

The filtering process uses the following key parameters defined in [`local_scripts/svhn/filter_unlabel.sh`]():

| Parameter | Value | Description |
|-----------|-------|-------------|
| `num_shards` | `128` | Total number of data shards |
| `shard_id` | `0..127` | Current shard index (loop variable) |
| `min_threshold` | `0.3` | Minimum confidence threshold (30%) |
| `num_label_classes` | `10` | Number of classes (SVHN digits 0-9) |
| `num_image` | `53113` | Target number of samples per class |
| `task` | `0` | Task identifier |
| `file_prefix` | `extra` | Prefix for unlabeled data files |

**Sources:** [local_scripts/svhn/filter_unlabel.sh:25-40]()

### Directory Structure

The filtering process uses the following directory layout:

```
data/svhn/predict/
├── info/                    # Global metadata (threshold.json)
├── prelim_stats/           # Per-shard statistics (Pass 1)
│   ├── prelim_stats_0.json
│   ├── prelim_stats_1.json
│   └── ...
├── predict_label/          # Prediction files (from predict.sh)
│   ├── predict_label_0.tfrecord
│   └── ...
└── filter_data/            # Filtered output (Pass 2)
    ├── extra_filtered_0.tfrecord
    └── ...
```

**Sources:** [local_scripts/svhn/filter_unlabel.sh:17-21]()

## Invocation Pattern

The complete prediction and filtering workflow follows this sequence:

```mermaid
graph LR
    A["1. predict.sh<br/>Generate predictions"] --> B["2. filter_unlabel.sh 1<br/>Collect statistics"]
    B --> C["3. filter_unlabel.sh 0<br/>Filter & balance"]
    C --> D["4. run_offline.sh<br/>Train with filtered data"]
```

Each step processes all 128 shards. Steps 1 and 2 are parallelizable across shards, while step 3 requires coordination through the global threshold file.

**Sources:** [README.md:30-42]()

### Shard Loop Direction

The filtering script iterates through shards in reverse order (127 down to 0) as seen in [`local_scripts/svhn/filter_unlabel.sh:25`]():

```bash
for ((shard_id=127;shard_id>=0;shard_id--));
```

This ensures the master job (`shard_id=0`) runs last, allowing it to aggregate statistics from all other shards before calculating global thresholds.

**Sources:** [local_scripts/svhn/filter_unlabel.sh:25-26]()

## Integration with Training

After filtering completes, the filtered data in `output_dir` (data/svhn/predict/filter_data/) can be used for offline training. The `run_offline.sh` script (see [SVHN Training Modes](#4.2)) reads these pre-filtered pseudo-labeled samples along with the original labeled data to train the student model.

For iterative improvement, the `reassign.sh` script (see [SVHN Label Reassignment](#4.4)) uses an improved student model to regenerate predictions on the already-filtered data, bypassing the need to re-filter.

**Sources:** [README.md:40-50]()

---

# Page: SVHN Label Reassignment

# SVHN Label Reassignment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [local_scripts/svhn/reassign.sh](local_scripts/svhn/reassign.sh)

</details>



## Purpose and Scope

This document describes the label reassignment process for SVHN experiments, where an improved student model regenerates pseudo-labels on already-filtered unlabeled data. This is the final step in each iteration of the Noisy Student Training loop, implementing step 4 of the algorithm: "Go to step 2, with student as teacher."

For the initial prediction and filtering process, see [SVHN Prediction and Filtering](#4.3). For the ImageNet equivalent workflow, see [ImageNet Evaluation and Reassignment](#5.4). For the overall algorithm context, see [Noisy Student Algorithm](#3.1).

## Overview

Label reassignment regenerates pseudo-labels using a trained student model as the new teacher. Unlike the initial prediction phase, reassignment operates on **already-filtered data**, eliminating the need to re-run the filtering process. This creates a closed-loop system where each iteration produces progressively higher-quality pseudo-labels.

The reassignment process:
1. Uses the trained student model checkpoint as the prediction model
2. Reads the filtered TFRecord files from the previous filtering step
3. Generates new predictions with the `--reassign_label=True` flag
4. Outputs reassigned pseudo-labels to a separate directory
5. These new pseudo-labels can be used for the next training iteration

**Sources:** [README.md:44-50]()

## When to Perform Reassignment

Reassignment should be executed when a student model achieves better performance than the teacher model used to generate the current pseudo-labels. The typical workflow is:

```mermaid
graph TD
    Train["Train Student Model<br/>(run.sh or run_offline.sh)"]
    Eval["Evaluate Student Model<br/>(Check accuracy)"]
    Decision{"Student better<br/>than Teacher?"}
    Reassign["Run reassign.sh<br/>with student checkpoint"]
    NextTrain["Next Training Iteration<br/>with reassigned labels"]
    End["Keep current labels"]
    
    Train --> Eval
    Eval --> Decision
    Decision -->|"Yes"| Reassign
    Decision -->|"No"| End
    Reassign --> NextTrain
```

**When to reassign:**
- Student accuracy > Teacher accuracy (e.g., 98.2% vs 97.9%)
- After each successful training iteration in multi-iteration experiments
- Before starting a new iteration with a larger model architecture

**When NOT to reassign:**
- Student performance did not improve
- First iteration (no student model exists yet)
- Final iteration (no further training planned)

**Sources:** [README.md:44-50]()

## Reassignment Script Architecture

### Script Location and Entry Point

The reassignment process is orchestrated by `local_scripts/svhn/reassign.sh`, which runs distributed prediction across multiple shards using the student model checkpoint.

**Directory Structure:**

| Directory/File | Purpose |
|----------------|---------|
| `data/svhn/predict/filter_data/data/` | Input: Filtered TFRecord files from filtering step |
| `data/svhn/predict/info/` | Input: Metadata files (class info, statistics) |
| `data/svhn/predict/reassign/` | Output: Reassigned pseudo-labels |
| `ckpt/teacher_ckpt/model.ckpt` | Checkpoint path (update to student checkpoint) |

**Sources:** [local_scripts/svhn/reassign.sh:18-22]()

### Reassignment Workflow

```mermaid
graph LR
    subgraph "Input Data"
        FilteredData["Filtered TFRecords<br/>filter_data/data/<br/>(from filtering step)"]
        StudentCkpt["Student Checkpoint<br/>ckpt/student_model/model.ckpt<br/>(trained student)"]
        InfoDir["Metadata<br/>info/<br/>(class_info.json, etc)"]
    end
    
    subgraph "Reassignment Script"
        ReassignSh["reassign.sh"]
        Loop["Loop: shard_id 0..127"]
        MainPy["main.py --mode=predict"]
    end
    
    subgraph "Configuration"
        ModelName["--model_name=efficientnet-b0"]
        ReassignFlag["--reassign_label=True"]
        ShardConfig["--num_shards=128<br/>--shard_id=${shard_id}"]
    end
    
    subgraph "Output"
        ReassignDir["reassign/<br/>train-*-of-00128"]
        PseudoLabels["New Pseudo-Labels<br/>(higher quality)"]
    end
    
    FilteredData --> MainPy
    StudentCkpt --> MainPy
    InfoDir --> MainPy
    
    ReassignSh --> Loop
    Loop --> MainPy
    
    ModelName --> MainPy
    ReassignFlag --> MainPy
    ShardConfig --> MainPy
    
    MainPy --> ReassignDir
    ReassignDir --> PseudoLabels
```

**Sources:** [local_scripts/svhn/reassign.sh:1-43]()

## Script Configuration

### Key Parameters

The reassignment script invokes `main.py` in predict mode with the following configuration:

```bash
for shard_id in {0..127}
do
    python main.py \
        --model_name=efficientnet-b0 \
        --use_tpu=False \
        --use_bfloat16=False \
        --task_name=svhn \
        --mode=predict \
        --predict_ckpt_path=ckpt/teacher_ckpt/model.ckpt \  # UPDATE THIS
        --worker_id=0 \
        --num_shards=128 \
        --shard_id=${shard_id} \
        --file_prefix=train \
        --label_data_dir=${data_dir} \
        --data_type=tfrecord \
        --info_dir=${info_dir} \
        --output_dir=${reassign_data_dir} \
        --reassign_label=True
done
```

**Sources:** [local_scripts/svhn/reassign.sh:24-42]()

### Critical Configuration Changes

| Parameter | Default Value | Required Change for Reassignment |
|-----------|---------------|----------------------------------|
| `--predict_ckpt_path` | `ckpt/teacher_ckpt/model.ckpt` | **Update to student checkpoint** (e.g., `ckpt/svhn_student/model.ckpt-XXXXX`) |
| `--label_data_dir` | `${data_dir}` | Points to `filter_data/data/` (filtered TFRecords) |
| `--reassign_label` | Not set | **Must be True** to enable reassignment mode |
| `--output_dir` | `${reassign_data_dir}` | Points to `reassign/` (separate from original predictions) |

**Important:** The script template shows `ckpt/teacher_ckpt/model.ckpt` at [local_scripts/svhn/reassign.sh:32](), but this **must be updated** to the trained student model checkpoint before running reassignment.

**Sources:** [local_scripts/svhn/reassign.sh:32-40]()

### Distributed Execution

The reassignment process is distributed across **128 shards** to enable parallel execution:

```mermaid
graph TB
    subgraph "Parallel Execution"
        Shard0["Shard 0<br/>main.py --shard_id=0"]
        Shard1["Shard 1<br/>main.py --shard_id=1"]
        ShardDots["..."]
        Shard127["Shard 127<br/>main.py --shard_id=127"]
    end
    
    subgraph "Input Shards"
        Input0["train-00000-of-00128"]
        Input1["train-00001-of-00128"]
        InputDots["..."]
        Input127["train-00127-of-00128"]
    end
    
    subgraph "Output Shards"
        Output0["reassign/train-00000-of-00128"]
        Output1["reassign/train-00001-of-00128"]
        OutputDots["..."]
        Output127["reassign/train-00127-of-00128"]
    end
    
    Input0 --> Shard0 --> Output0
    Input1 --> Shard1 --> Output1
    InputDots --> ShardDots --> OutputDots
    Input127 --> Shard127 --> Output127
```

Each shard processes independently, allowing parallel execution on multiple GPUs or TPUs. The loop at [local_scripts/svhn/reassign.sh:24-42]() runs sequentially in the default script, but users can modify it to run in parallel.

**Sources:** [local_scripts/svhn/reassign.sh:24-42]()

## Reassignment vs. Initial Prediction

Understanding the differences between reassignment and initial prediction is crucial:

| Aspect | Initial Prediction (predict.sh) | Reassignment (reassign.sh) |
|--------|--------------------------------|----------------------------|
| **Input Data** | Full unlabeled dataset | **Filtered** unlabeled dataset (from filter_data/) |
| **Model Used** | Original teacher model | Trained student model |
| **Purpose** | Generate initial pseudo-labels for filtering | Regenerate improved pseudo-labels |
| **Filtering Required** | Yes (via filter_unlabel.sh) | **No** (data already filtered) |
| `--reassign_label` flag | False or not set | **True** |
| **Output Directory** | `prediction/` | `reassign/` |
| **Data Volume** | Full unlabeled set (~500K for SVHN) | Reduced set (post-filtering, ~73K per class) |

The key difference is the `--reassign_label=True` flag at [local_scripts/svhn/reassign.sh:41](), which instructs `main.py` to read from filtered data rather than raw unlabeled data.

**Sources:** [local_scripts/svhn/reassign.sh:41](), [README.md:29-50]()

## Integration with Training Loop

### Multi-Iteration Workflow

```mermaid
graph TD
    InitTeacher["Initial Teacher Model<br/>(97.9% accuracy)"]
    Predict1["Iteration 1: Predict<br/>(predict.sh)"]
    Filter1["Iteration 1: Filter<br/>(filter_unlabel.sh)"]
    Train1["Iteration 1: Train Student<br/>(run_offline.sh)"]
    Student1["Student Model 1<br/>(98.2% accuracy)"]
    
    Reassign1["Reassign Labels<br/>(reassign.sh with Student 1)"]
    Train2["Iteration 2: Train Student<br/>(run_offline.sh with reassigned labels)"]
    Student2["Student Model 2<br/>(98.4% accuracy)"]
    
    Reassign2["Reassign Labels<br/>(reassign.sh with Student 2)"]
    Train3["Iteration 3: Train Student"]
    Student3["Student Model 3<br/>(98.6% accuracy)"]
    
    InitTeacher --> Predict1
    Predict1 --> Filter1
    Filter1 --> Train1
    Train1 --> Student1
    
    Student1 --> Reassign1
    Reassign1 --> Train2
    Train2 --> Student2
    
    Student2 --> Reassign2
    Reassign2 --> Train3
    Train3 --> Student3
```

In this workflow:
- **Filtering happens once** (after initial prediction)
- **Reassignment happens between iterations** (using progressively better models)
- Each reassignment improves pseudo-label quality without re-filtering

**Sources:** [README.md:44-50]()

### Data Flow in Reassignment

```mermaid
graph TD
    subgraph "Pre-Reassignment State"
        OldLabels["Old Pseudo-Labels<br/>(from teacher model)"]
        FilteredTFR["Filtered TFRecords<br/>filter_data/data/train-*"]
        StudentCkpt["Student Checkpoint<br/>(improved model)"]
    end
    
    subgraph "Reassignment Process"
        LoadCkpt["Load Student Checkpoint<br/>(utils.init_from_ckpt)"]
        ReadData["Read Filtered TFRecords<br/>(data_input.DataInput)"]
        Inference["Run Inference<br/>(efficientnet_model)"]
        WritePred["Write New Predictions<br/>(predict_label.py)"]
    end
    
    subgraph "Post-Reassignment State"
        NewLabels["New Pseudo-Labels<br/>(higher quality)"]
        ReassignTFR["Reassigned TFRecords<br/>reassign/train-*"]
        NextTraining["Ready for Next Iteration"]
    end
    
    StudentCkpt --> LoadCkpt
    FilteredTFR --> ReadData
    LoadCkpt --> Inference
    ReadData --> Inference
    Inference --> WritePred
    WritePred --> NewLabels
    WritePred --> ReassignTFR
    ReassignTFR --> NextTraining
```

**Sources:** [local_scripts/svhn/reassign.sh:18-42]()

## Practical Usage

### Running Reassignment

**Step 1: Train a student model and verify improvement**
```bash
# Train student using filtered data
bash local_scripts/svhn/run_offline.sh

# Verify student accuracy (should be > teacher accuracy)
# Check training logs or run evaluation
```

**Step 2: Update the checkpoint path in reassign.sh**
```bash
# Edit local_scripts/svhn/reassign.sh
# Change line 32 from:
#   --predict_ckpt_path=ckpt/teacher_ckpt/model.ckpt \
# To:
#   --predict_ckpt_path=ckpt/svhn_student/model.ckpt-50000 \
```

**Step 3: Run reassignment**
```bash
# Run reassignment (can be parallelized)
bash local_scripts/svhn/reassign.sh
```

**Step 4: Train next iteration with reassigned labels**
```bash
# Update run_offline.sh to point to reassign/ directory
# Then train the next student model
bash local_scripts/svhn/run_offline.sh
```

**Sources:** [README.md:44-50](), [local_scripts/svhn/reassign.sh:32]()

### Parallelization Strategy

For faster reassignment, parallelize across shards:

```bash
# Example: Run 4 shards in parallel
for shard_id in {0..31}; do
    bash reassign_single_shard.sh $shard_id &
done
wait

for shard_id in {32..63}; do
    bash reassign_single_shard.sh $shard_id &
done
wait

# Continue for remaining shards...
```

Or use a job scheduler (e.g., SLURM, Kubernetes) to distribute across multiple machines.

**Sources:** [local_scripts/svhn/reassign.sh:23-24]()

## Output Format

### File Structure

Reassignment produces TFRecord files in the output directory:

```
data/svhn/predict/reassign/
├── train-00000-of-00128
├── train-00001-of-00128
├── ...
└── train-00127-of-00128
```

Each file contains:
- **Image data**: Raw pixel values
- **Pseudo-labels**: Class predictions from student model
- **Probabilities**: Confidence scores (if using soft labels)

The format is identical to the filtered data format, allowing seamless integration with the training pipeline.

**Sources:** [local_scripts/svhn/reassign.sh:40]()

### Verification

After reassignment, verify the output:

```bash
# Check that all 128 shards were created
ls data/svhn/predict/reassign/ | wc -l
# Should output: 128

# Inspect a single shard (requires TensorFlow)
python -c "
import tensorflow as tf
dataset = tf.data.TFRecordDataset('data/svhn/predict/reassign/train-00000-of-00128')
print(f'Records in shard 0: {sum(1 for _ in dataset)}')
"
```

**Sources:** [local_scripts/svhn/reassign.sh:34-40]()

## Best Practices

### Checkpoint Management

1. **Save all student checkpoints**: Don't overwrite previous student models, as you may want to compare reassignment quality
2. **Naming convention**: Use descriptive names like `student_iter1_98.2pct`, `student_iter2_98.4pct`
3. **Checkpoint selection**: Use the best checkpoint (highest validation accuracy), not necessarily the latest

### Iteration Strategy

1. **Start with 1-2 iterations**: More iterations don't always improve results
2. **Monitor convergence**: Stop when accuracy plateaus
3. **Adjust architecture**: Consider increasing model size (B0 → B1) between iterations

### Resource Optimization

1. **Skip reassignment if no improvement**: Don't waste compute if student ≤ teacher
2. **Parallelize shards**: Use multiple GPUs/TPUs to reduce wall-clock time
3. **Reuse filtered data**: Reassignment doesn't require re-filtering, saving significant compute

**Sources:** [README.md:44-50]()

## Troubleshooting

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| `FileNotFoundError` for input data | Wrong `label_data_dir` path | Verify path points to `filter_data/data/` |
| `NotFoundError` for checkpoint | Wrong `predict_ckpt_path` | Update to actual student checkpoint path |
| Missing `--reassign_label` flag | Using predict.sh instead of reassign.sh | Use reassign.sh or add flag manually |
| Output directory collision | Previous reassignment not cleared | Clear `reassign/` directory or use timestamped subdirectories |
| Incomplete shards | Script interrupted | Check for all 128 shards; re-run missing ones |

**Sources:** [local_scripts/svhn/reassign.sh:18-42]()

---

# Page: ImageNet Workflow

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

# Page: ImageNet Training Configuration

# ImageNet Training Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [local_scripts/imagenet/train.sh](local_scripts/imagenet/train.sh)
- [local_scripts/imagenet/train_offline.sh](local_scripts/imagenet/train_offline.sh)

</details>



## Purpose and Scope

This document explains how to configure and execute Noisy Student Training for ImageNet experiments using the provided shell scripts and command-line parameters. It covers the training setup for different EfficientNet model variants (B0-B7), including model-specific hyperparameters, data paths, and augmentation settings.

For information about the distributed prediction process that generates pseudo-labels, see [ImageNet Distributed Prediction](#5.2). For data filtering and balancing, see [ImageNet Data Filtering](#5.3). For details on the underlying training implementation, see [Training Engine](#6.1).

**Sources:** [README.md:54-64]()

## Training Script Overview

ImageNet training is orchestrated through two shell scripts located in `local_scripts/imagenet/`:

- **`train.sh`**: Standard training mode where the teacher model generates predictions on-the-fly during student training
- **`train_offline.sh`**: Offline training mode that uses pre-computed pseudo-labels stored in TFRecords

Both scripts invoke `main.py` with `--mode=train` and share the same configuration structure, differing only in whether unlabeled data predictions are computed dynamically or loaded from disk.

**Sources:** [local_scripts/imagenet/train.sh:1-77](), [local_scripts/imagenet/train_offline.sh:1-77]()

## Base Training Command Structure

The training command consists of a base configuration that must be customized with user-specific paths and model selection:

```bash
python main.py \
    --use_tpu=False \
    --use_bfloat16=False \
    --mode=train \
    --model_name=${model_name} \
    --label_data_dir=${label_data_dir} \
    --model_dir=${model_dir} \
    --unlabel_data_dir=${unlabel_data_dir} \
    --teacher_model_name=${model_name} \
    --teacher_model_path=${teacher_model_path} \
    --teacher_softmax_temp=1
```

### Required Configuration Variables

The following variables must be set before running the training script:

| Variable | Purpose | Example |
|----------|---------|---------|
| `model_dir` | Directory for saving student model checkpoints | `./ckpt/imagenet` |
| `label_data_dir` | Path to labeled ImageNet training data (TFRecords) | `/data/imagenet/train` |
| `unlabel_data_dir` | Path to unlabeled or pseudo-labeled data (TFRecords) | `/data/imagenet/unlabeled` |
| `model_name` | Student model architecture variant | `efficientnet-b0`, `efficientnet-b5`, etc. |
| `teacher_model_path` | Path to pre-trained teacher checkpoint | `/ckpt/teacher/model.ckpt` |

**Sources:** [local_scripts/imagenet/train.sh:17-35]()

## Model-Specific Configurations

Different EfficientNet variants require different hyperparameters to achieve optimal performance. The configuration scales with model size to balance learning capacity and regularization needs.

### Configuration Parameters by Model

```mermaid
graph TD
    subgraph B0["EfficientNet-B0"]
        B0_PARAMS["--unlabel_ratio=1<br/>--train_ratio=2<br/>No explicit augmentation"]
    end
    
    subgraph B1["EfficientNet-B1"]
        B1_PARAMS["--unlabel_ratio=3<br/>--train_ratio=2<br/>No explicit augmentation"]
    end
    
    subgraph B2["EfficientNet-B2"]
        B2_PARAMS["--unlabel_ratio=3<br/>--train_ratio=2<br/>--augment_name=v1<br/>--randaug_mag=6"]
    end
    
    subgraph B3["EfficientNet-B3"]
        B3_PARAMS["--unlabel_ratio=3<br/>--train_ratio=2<br/>--augment_name=v1<br/>--randaug_mag=12"]
    end
    
    subgraph B4["EfficientNet-B4"]
        B4_PARAMS["--unlabel_ratio=3<br/>--train_ratio=2<br/>--augment_name=v1<br/>--randaug_mag=15"]
    end
    
    subgraph B5["EfficientNet-B5"]
        B5_PARAMS["--unlabel_ratio=3<br/>--augment_name=v1<br/>--randaug_mag=18"]
    end
    
    subgraph B6["EfficientNet-B6"]
        B6_PARAMS["--unlabel_ratio=3<br/>--augment_name=v1<br/>--randaug_mag=24"]
    end
    
    subgraph B7["EfficientNet-B7"]
        B7_PARAMS["--unlabel_ratio=3<br/>--augment_name=v1<br/>--randaug_mag=27"]
    end
```

**Diagram: Model Variant Configurations**

**Sources:** [local_scripts/imagenet/train.sh:37-76]()

### Configuration Table

| Model | Unlabel Ratio | Train Ratio | Augmentation | RandAug Magnitude |
|-------|---------------|-------------|--------------|-------------------|
| B0 | 1 | 2 | Default | N/A |
| B1 | 3 | 2 | Default | N/A |
| B2 | 3 | 2 | v1 | 6 |
| B3 | 3 | 2 | v1 | 12 |
| B4 | 3 | 2 | v1 | 15 |
| B5 | 3 | Default | v1 | 18 |
| B6 | 3 | Default | v1 | 24 |
| B7 | 3 | Default | v1 | 27 |

**Sources:** [local_scripts/imagenet/train.sh:37-76]()

## Configuration Parameters Explained

### Core Training Parameters

```mermaid
graph LR
    subgraph "Data Configuration"
        LABEL_RATIO["label_data_dir<br/>Labeled ImageNet samples"]
        UNLABEL_RATIO["unlabel_data_dir<br/>Pseudo-labeled samples"]
        UNLABEL_R["unlabel_ratio<br/>1 or 3"]
        TRAIN_R["train_ratio<br/>2 or default"]
    end
    
    subgraph "Model Configuration"
        MODEL_NAME["model_name<br/>efficientnet-b0 to b7"]
        TEACHER_NAME["teacher_model_name<br/>Usually same as model_name"]
        TEACHER_PATH["teacher_model_path<br/>Pre-trained checkpoint"]
        TEACHER_TEMP["teacher_softmax_temp<br/>Fixed at 1"]
    end
    
    subgraph "Augmentation Configuration"
        AUG_NAME["augment_name<br/>v1 for B2+"]
        RAND_MAG["randaug_mag<br/>6 to 27, scales with model"]
    end
    
    subgraph "Infrastructure"
        USE_TPU["use_tpu<br/>True/False"]
        BF16["use_bfloat16<br/>True/False"]
        MODEL_DIR["model_dir<br/>Checkpoint output"]
    end
    
    LABEL_RATIO --> UNLABEL_R
    UNLABEL_RATIO --> UNLABEL_R
    MODEL_NAME --> TEACHER_NAME
    TEACHER_NAME --> TEACHER_PATH
    MODEL_NAME --> AUG_NAME
    AUG_NAME --> RAND_MAG
```

**Diagram: Configuration Parameter Dependencies**

**Sources:** [local_scripts/imagenet/train.sh:25-35]()

### Parameter Definitions

#### `--unlabel_ratio`
Controls the ratio of unlabeled (pseudo-labeled) examples to labeled examples in each training batch.
- **B0**: `1` (1:1 ratio - equal labeled and unlabeled samples)
- **B1-B7**: `3` (3:1 ratio - three unlabeled samples per labeled sample)
- Larger models benefit from more pseudo-labeled data for improved generalization

#### `--train_ratio`
Scales the total training data size by replicating labeled data.
- **B0-B4**: `2` (doubles the effective training set size)
- **B5-B7**: Default (not explicitly set)
- Helps balance training when unlabeled data is abundant

#### `--augment_name`
Specifies the data augmentation strategy.
- **B0-B1**: Default augmentation (not explicitly set)
- **B2-B7**: `v1` (activates RandAugment-based augmentation)
- Stronger augmentation required for larger models to prevent overfitting on pseudo-labels

#### `--randaug_mag`
Controls the magnitude of RandAugment transformations.
- **Range**: 6 (B2) to 27 (B7)
- **Pattern**: Increases progressively with model size
- **Purpose**: Larger models require stronger data augmentation for regularization
- Only applicable when `--augment_name=v1` is set

#### `--teacher_softmax_temp`
Temperature parameter for teacher's softmax predictions.
- **Value**: `1` (fixed across all models)
- Controls the "softness" of pseudo-labels (1 = no temperature scaling)

**Sources:** [local_scripts/imagenet/train.sh:37-76]()

## Training Mode Selection

### Online vs Offline Training

```mermaid
graph TB
    subgraph ONLINE["Online Training (train.sh)"]
        ONLINE_LABEL["Labeled Data TFRecords"]
        ONLINE_UNLABEL["Unlabeled Data TFRecords"]
        ONLINE_TEACHER["Teacher Model Checkpoint"]
        ONLINE_FLY["On-the-fly Prediction<br/>During Training"]
        ONLINE_STUDENT["Student Model Training"]
        
        ONLINE_LABEL --> ONLINE_STUDENT
        ONLINE_UNLABEL --> ONLINE_FLY
        ONLINE_TEACHER --> ONLINE_FLY
        ONLINE_FLY --> ONLINE_STUDENT
    end
    
    subgraph OFFLINE["Offline Training (train_offline.sh)"]
        OFFLINE_LABEL["Labeled Data TFRecords"]
        OFFLINE_PSEUDO["Pre-computed Pseudo-labels<br/>Filtered TFRecords"]
        OFFLINE_STUDENT["Student Model Training"]
        
        OFFLINE_LABEL --> OFFLINE_STUDENT
        OFFLINE_PSEUDO --> OFFLINE_STUDENT
    end
    
    DECISION{"Data Already<br/>Pre-computed?"}
    DECISION -->|No| ONLINE
    DECISION -->|Yes| OFFLINE
```

**Diagram: Training Mode Decision Flow**

**Sources:** [local_scripts/imagenet/train.sh:1-77](), [local_scripts/imagenet/train_offline.sh:1-77]()

### When to Use Each Mode

**Online Training (`train.sh`)**:
- First training iteration (no pre-computed pseudo-labels available)
- Quick experimentation without running separate prediction jobs
- When teacher model is small and prediction overhead is acceptable
- **Trade-off**: Slower training due to runtime prediction cost

**Offline Training (`train_offline.sh`)**:
- Second and subsequent iterations after filtering pseudo-labels
- When using large teacher models where on-the-fly prediction is expensive
- Production training where prediction/filtering phases are separated
- **Benefit**: Faster training as predictions are pre-loaded from disk

**Sources:** [README.md:56-80]()

## Complete Configuration Workflow

```mermaid
graph TD
    START["Select Model Variant<br/>(B0-B7)"]
    
    START --> SET_BASE["Set Base Parameters:<br/>model_name, label_data_dir,<br/>unlabel_data_dir, teacher_model_path"]
    
    SET_BASE --> CHOOSE_MODEL{"Model<br/>Variant?"}
    
    CHOOSE_MODEL -->|"B0"| B0_CFG["unlabel_ratio=1<br/>train_ratio=2"]
    CHOOSE_MODEL -->|"B1"| B1_CFG["unlabel_ratio=3<br/>train_ratio=2"]
    CHOOSE_MODEL -->|"B2-B4"| B24_CFG["unlabel_ratio=3<br/>train_ratio=2<br/>augment_name=v1<br/>randaug_mag=6/12/15"]
    CHOOSE_MODEL -->|"B5-B7"| B57_CFG["unlabel_ratio=3<br/>augment_name=v1<br/>randaug_mag=18/24/27"]
    
    B0_CFG --> MODE_CHOICE
    B1_CFG --> MODE_CHOICE
    B24_CFG --> MODE_CHOICE
    B57_CFG --> MODE_CHOICE
    
    MODE_CHOICE{"Training<br/>Mode?"}
    MODE_CHOICE -->|"Online"| TRAIN_SH["bash train.sh"]
    MODE_CHOICE -->|"Offline"| TRAIN_OFF_SH["bash train_offline.sh"]
    
    TRAIN_SH --> EXEC_TRAIN["main.py --mode=train<br/>with all configured parameters"]
    TRAIN_OFF_SH --> EXEC_TRAIN
    
    EXEC_TRAIN --> OUTPUT["Student Model Checkpoint<br/>in model_dir"]
```

**Diagram: Complete Training Configuration Workflow**

**Sources:** [local_scripts/imagenet/train.sh:17-76](), [README.md:56-63]()

## Example Usage

### Example 1: Training EfficientNet-B3

```bash
# Edit train.sh with these values:
model_dir=./ckpt/imagenet_b3
label_data_dir=/data/imagenet/train
unlabel_data_dir=/data/imagenet/unlabeled
model_name=efficientnet-b3
teacher_model_path=/ckpt/teacher_b2/model.ckpt

# Uncomment B3-specific parameters in train.sh:
# --unlabel_ratio=3 \
# --train_ratio=2 \
# --augment_name=v1 \
# --randaug_mag=12 \

# Run training
bash local_scripts/imagenet/train.sh
```

### Example 2: Training EfficientNet-B7 with Pre-filtered Data

```bash
# Edit train_offline.sh with these values:
model_dir=./ckpt/imagenet_b7
label_data_dir=/data/imagenet/train
unlabel_data_dir=/data/imagenet/filtered_unlabeled  # Pre-filtered
model_name=efficientnet-b7
teacher_model_path=/ckpt/teacher_b6/model.ckpt

# Uncomment B7-specific parameters:
# --unlabel_ratio=3 \
# --augment_name=v1 \
# --randaug_mag=27 \

# Run training
bash local_scripts/imagenet/train_offline.sh
```

**Sources:** [local_scripts/imagenet/train.sh:17-76]()

## Infrastructure Configuration

### TPU vs GPU/CPU Training

The training scripts default to CPU/GPU mode but can be configured for TPU:

```bash
# For TPU training, modify:
--use_tpu=True
--use_bfloat16=True  # Recommended for TPU performance
```

For detailed TPU optimization settings, see [TPU Optimization](#8.1).

### Checkpoint Management

The `model_dir` parameter determines where checkpoints are saved:

```bash
model_dir=./ckpt/imagenet
rm -r ${model_dir}  # Clears previous checkpoints before training
```

**Warning**: The script removes the existing `model_dir` before training. Ensure important checkpoints are backed up or use a different directory for each experiment.

**Sources:** [local_scripts/imagenet/train.sh:17-22]()

## Configuration Best Practices

1. **Start Small**: Begin with EfficientNet-B0 or B1 to validate your data pipeline before scaling to larger models
2. **Match Teacher-Student Sizes**: Use a smaller or equal-sized model as the teacher (e.g., B5 teacher → B6 student)
3. **Augmentation Scaling**: Always use stronger augmentation (`randaug_mag`) for larger models
4. **Unlabeled Data Quality**: Higher quality pseudo-labels (from filtering) allow lower `unlabel_ratio`
5. **Checkpoint Storage**: Larger models (B5-B7) produce multi-gigabyte checkpoints; ensure sufficient disk space
6. **Iteration Strategy**: Use online training for the first iteration, then switch to offline training with filtered data

**Sources:** [local_scripts/imagenet/train.sh:37-76]()

## Related Configuration Files

For complete command-line argument documentation, see [Command-Line Arguments](#9.1). For details on how these parameters are consumed by the training engine, see [Training Engine (main.py)](#6.1). For information about the EfficientNet architecture variants, see [Model Variants and Scaling](#7.1).

---

# Page: ImageNet Distributed Prediction

# ImageNet Distributed Prediction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [local_scripts/imagenet/predict.sh](local_scripts/imagenet/predict.sh)
- [predict_label.py](predict_label.py)

</details>



## Purpose and Scope

This page documents the distributed prediction system used to generate pseudo-labels on large-scale unlabeled ImageNet data. The prediction process partitions unlabeled data into 128 shards and runs inference in parallel across multiple workers to handle the dataset size efficiently.

For information about training ImageNet models, see [ImageNet Training Configuration](#5.1). For filtering the predicted data, see [ImageNet Data Filtering](#5.3). For label reassignment workflows, see [ImageNet Evaluation and Reassignment](#5.4).

---

## Sharding Architecture

The distributed prediction system partitions the unlabeled ImageNet dataset into **128 shards** to enable parallel processing. Each shard represents an independent subset of the data that can be processed by a separate worker (GPU/TPU).

```mermaid
graph TB
    UnlabeledData["Unlabeled ImageNet Data<br/>(TFRecords)"]
    
    subgraph "Shard Distribution"
        Shard0["Shard 0<br/>shard_id=0"]
        Shard1["Shard 1<br/>shard_id=1"]
        ShardDots["..."]
        Shard127["Shard 127<br/>shard_id=127"]
    end
    
    subgraph "Parallel Workers"
        Worker0["Worker 0<br/>predict.sh shard_id=0"]
        Worker1["Worker 1<br/>predict.sh shard_id=1"]
        WorkerDots["..."]
        Worker127["Worker 127<br/>predict.sh shard_id=127"]
    end
    
    subgraph "Prediction Outputs"
        Output0["train-info-00000-of-00128-0"]
        Output1["train-info-00001-of-00128-0"]
        OutputDots["..."]
        Output127["train-info-00127-of-00128-0"]
    end
    
    UnlabeledData --> Shard0
    UnlabeledData --> Shard1
    UnlabeledData --> ShardDots
    UnlabeledData --> Shard127
    
    Shard0 --> Worker0
    Shard1 --> Worker1
    ShardDots --> WorkerDots
    Shard127 --> Worker127
    
    Worker0 --> Output0
    Worker1 --> Output1
    WorkerDots --> OutputDots
    Worker127 --> Output127
```

**Sources:** [local_scripts/imagenet/predict.sh:25-41](), [predict_label.py:42-45]()

### Shard Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `num_shards` | 128 | Total number of data partitions |
| `shard_id` | 0-127 | Unique identifier for each shard |
| `worker_id` | 0 | Worker replica ID (default: single worker per shard) |
| `total_replicas` | 1 | Number of replicas per shard (default: no replication) |

**Sources:** [predict_label.py:41-51](), [local_scripts/imagenet/predict.sh:25]()

---

## Prediction Workflow Components

The prediction system consists of three primary components that work together to generate pseudo-labels:

```mermaid
graph LR
    subgraph "Orchestration Layer"
        PredictSh["predict.sh<br/>Bash script"]
    end
    
    subgraph "Execution Layer"
        MainPy["main.py<br/>--mode=predict"]
        PredictLabelPy["predict_label.py<br/>Prediction logic"]
    end
    
    subgraph "Core Functions"
        GetInputFn["get_input_fn()<br/>Data loading"]
        PredictOnDataset["predict_on_dataset()<br/>Inference loop"]
        GetNumImage["get_num_image()<br/>Shard size calculation"]
        RunPrediction["run_prediction()<br/>Main entry point"]
    end
    
    subgraph "Model Components"
        Estimator["TPUEstimator/Estimator<br/>TensorFlow inference"]
        ModelFn["model_fn<br/>EfficientNet architecture"]
    end
    
    PredictSh --> MainPy
    MainPy --> PredictLabelPy
    PredictLabelPy --> GetInputFn
    PredictLabelPy --> GetNumImage
    PredictLabelPy --> PredictOnDataset
    PredictLabelPy --> RunPrediction
    PredictOnDataset --> Estimator
    Estimator --> ModelFn
```

**Sources:** [local_scripts/imagenet/predict.sh](), [predict_label.py](), [main.py]()

### Component Responsibilities

**`predict.sh`**: Shell script that iterates through shard IDs and invokes `main.py` for each shard. Supports parallel execution across multiple GPUs/TPUs.

**`main.py --mode=predict`**: Entry point that initializes the TensorFlow Estimator and delegates prediction logic to `predict_label.py`.

**`predict_label.py`**: Core prediction module containing:
- `get_input_fn()`: Constructs TFRecord input pipeline for a specific shard [predict_label.py:93-121]()
- `get_num_image()`: Determines the number of images in a shard by reading cached info or iterating through data [predict_label.py:160-188]()
- `predict_on_dataset()`: Runs inference using `estimator.predict()` and aggregates results [predict_label.py:124-158]()
- `run_prediction()`: Main orchestrator that processes all shards specified in `FLAGS.shard_id` [predict_label.py:191-262]()

**Sources:** [local_scripts/imagenet/predict.sh](), [predict_label.py:93-262]()

---

## Prediction Script Invocation

The [local_scripts/imagenet/predict.sh]() script orchestrates distributed prediction through a loop over all 128 shards:

```bash
for shard_id in {0..127}
do
    python main.py \
        --model_name=efficientnet-b0 \
        --use_tpu=False \
        --use_bfloat16=False \
        --mode=predict \
        --predict_ckpt_path=${teacher_ckpt} \
        --worker_id=0 \
        --num_shards=128 \
        --shard_id=${shard_id} \
        --file_prefix=extra \
        --label_data_dir=${data_root} \
        --data_type=tfrecord \
        --info_dir=${info_dir} \
        --output_dir=${prediction_dir}
done
```

**Sources:** [local_scripts/imagenet/predict.sh:25-41]()

### Required Configuration Variables

Before running the script, these variables must be set:

| Variable | Example | Description |
|----------|---------|-------------|
| `data_root` | `./data/imagenet/predict/` | Root directory for prediction workspace |
| `info_dir` | `${data_root}/info` | Directory for shard metadata files |
| `data_dir` | `./data/imagenet/proc/unlabeled` | Location of unlabeled TFRecord files |
| `prediction_dir` | `${data_root}/predict_label` | Output directory for prediction results |
| `teacher_ckpt` | `/path/to/checkpoint` | Path to trained teacher model checkpoint |

**Sources:** [local_scripts/imagenet/predict.sh:18-22]()

### Command-Line Flags

| Flag | Value | Purpose |
|------|-------|---------|
| `--mode` | `predict` | Runs prediction instead of training/eval |
| `--predict_ckpt_path` | Teacher checkpoint path | Model to use for inference |
| `--shard_id` | 0-127 | Current shard to process |
| `--num_shards` | 128 | Total shard count |
| `--worker_id` | 0 | Worker replica ID within shard |
| `--file_prefix` | `extra` | Prefix for unlabeled data filenames |
| `--data_type` | `tfrecord` | Input data format |
| `--info_dir` | Info directory path | Location for shard metadata |
| `--output_dir` | Prediction directory path | Where to write predictions |

**Sources:** [local_scripts/imagenet/predict.sh:27-40](), [predict_label.py:35-59]()

---

## Data Processing Pipeline

The prediction pipeline processes data through multiple stages, from reading TFRecords to writing prediction outputs:

```mermaid
graph TD
    subgraph "Input Phase"
        TFRecords["Unlabeled TFRecords<br/>file_prefix-worker_id-shard_id-of-num_shards"]
        GetFilename["get_filename()<br/>Construct shard filename"]
        GetDst["get_dst_from_filename()<br/>Create tf.data.Dataset"]
    end
    
    subgraph "Preprocessing Phase"
        DecodeJpeg["tf.image.decode_jpeg()<br/>Decode image bytes"]
        PreprocessImage["preprocessing.preprocess_image()<br/>Resize & normalize"]
        MapAndBatch["tf.data.map_and_batch()<br/>Parallel preprocessing"]
    end
    
    subgraph "Inference Phase"
        EstimatorPredict["estimator.predict()<br/>Model inference"]
        ModelFn["model_fn<br/>EfficientNet forward pass"]
        Logits["Logits<br/>Raw model outputs"]
        Softmax["Softmax<br/>Class probabilities"]
    end
    
    subgraph "Output Phase"
        ArgMax["argmax()<br/>Predicted class"]
        Max["max()<br/>Top-1 probability"]
        ResultDict["Result dictionary<br/>probabilities, label, prob"]
        WriteTFRecord["TFRecordWriter<br/>train-info-*.tfrecord"]
    end
    
    TFRecords --> GetFilename
    GetFilename --> GetDst
    GetDst --> DecodeJpeg
    DecodeJpeg --> PreprocessImage
    PreprocessImage --> MapAndBatch
    MapAndBatch --> EstimatorPredict
    EstimatorPredict --> ModelFn
    ModelFn --> Logits
    Logits --> Softmax
    Softmax --> ArgMax
    Softmax --> Max
    ArgMax --> ResultDict
    Max --> ResultDict
    Softmax --> ResultDict
    ResultDict --> WriteTFRecord
```

**Sources:** [predict_label.py:77-121](), [predict_label.py:124-158](), [predict_label.py:250-262]()

### Input Pipeline Construction

The `get_input_fn()` function constructs the data pipeline for a specific shard:

1. **Filename Resolution**: Determines the TFRecord filename using `utils.get_filename()` based on `label_data_dir`, `file_prefix`, `shard_id`, and `num_shards` [predict_label.py:107-108]()

2. **Dataset Creation**: Creates a `tf.data.Dataset` using `utils.get_dst_from_filename()` with optional replica sharding [predict_label.py:110-111]()

3. **Preprocessing**: Applies JPEG decoding and preprocessing pipeline [predict_label.py:77-90]():
   - Decodes JPEG bytes with `tf.image.decode_jpeg()` [predict_label.py:81]()
   - Resizes and normalizes with `preprocessing.preprocess_image()` [predict_label.py:83-89]()

4. **Batching**: Uses `tf.data.experimental.map_and_batch()` with 16 parallel workers [predict_label.py:115-118]()

**Sources:** [predict_label.py:93-121]()

### Inference Execution

The `predict_on_dataset()` function runs the inference loop [predict_label.py:124-158]():

```python
for i, result in enumerate(estimator.predict(
    get_input_fn,
    yield_single_examples=True,
    checkpoint_path=FLAGS.predict_ckpt_path)):
    
    classes = result['probabilities'].argmax()
    top_1_prob = result['probabilities'].max()
    new_result = {
        'probabilities': result['probabilities'].tolist(),
        'label': classes,
        'prob': top_1_prob,
    }
```

The function extracts three key values from each prediction:
- **Full probability distribution**: All class probabilities [predict_label.py:139]()
- **Predicted class**: Argmax of probabilities [predict_label.py:136]()
- **Confidence score**: Maximum probability [predict_label.py:137]()

**Sources:** [predict_label.py:131-145]()

---

## Shard Size Calculation

Before prediction, the system determines the number of images in each shard through `get_num_image()`:

```mermaid
graph TD
    Start["get_num_image()"]
    InfoFile["info-shard_id-of-num_shards-worker_id.txt"]
    CheckExists{"Info file<br/>exists?"}
    LoadInfo["Load cached<br/>image count"]
    IterateData["Iterate through<br/>tf.data.Dataset"]
    CountImages["Count images<br/>worker_image_num++"]
    SaveInfo["Save image count<br/>to info file"]
    Return["Return<br/>worker_image_num"]
    
    Start --> InfoFile
    InfoFile --> CheckExists
    CheckExists -->|Yes| LoadInfo
    CheckExists -->|No| IterateData
    LoadInfo --> Return
    IterateData --> CountImages
    CountImages --> SaveInfo
    SaveInfo --> Return
```

**Sources:** [predict_label.py:160-188]()

### Info File Format

Info files are stored at `info_dir/info-{shard_id:05d}-of-{num_shards:05d}-{worker_id}.txt` and contain JSON metadata [predict_label.py:161-164]():

```json
{
  "image_num": 12345
}
```

This caching mechanism avoids re-counting images on subsequent runs. The info file is skipped when `reassign_label=True` since filtered data may have different counts [predict_label.py:166]().

**Sources:** [predict_label.py:160-188]()

---

## Prediction Output Format

The prediction system writes results to TFRecord files in the `output_dir`:

### Standard Prediction Output

When `reassign_label=False`, predictions are written to files named `train-info-{shard_id:05d}-of-{num_shards:05d}-{worker_id}` [predict_label.py:251-252]():

```python
writer = tf.python_io.TFRecordWriter(
    os.path.join(FLAGS.output_dir, filename))
for result in predict_result_list:
    features = {}
    features['probabilities'] = utils.float_feature(result['probabilities'])
    features['classes'] = utils.int64_feature(result['label'])
    
    example = tf.train.Example(features=tf.train.Features(feature=features))
    writer.write(example.SerializeToString())
```

**Sources:** [predict_label.py:250-262]()

### Output Schema

Each TFRecord example contains:

| Feature | Type | Description |
|---------|------|-------------|
| `probabilities` | `float_feature` | Full probability distribution (1000 classes for ImageNet) |
| `classes` | `int64_feature` | Predicted class label (argmax of probabilities) |

**Sources:** [predict_label.py:256-259]()

### Reassignment Mode Output

When `reassign_label=True` (used in [ImageNet Evaluation and Reassignment](#5.4)), the output includes image data and is written to `label_data_dir/{file_prefix}-{worker_id}-{shard_id:05d}-of-{num_shards:05d}` [predict_label.py:217-221]():

```python
features = {}
features['image/encoded'] = utils.bytes_feature(encoded_image)
features['prob'] = utils.float_feature(prob)
features['label'] = utils.int64_feature(label)
features['probabilities'] = utils.float_feature(
    predict_result_list[i]['probabilities'])
```

This mode rewrites the filtered TFRecords with updated pseudo-labels from an improved teacher model.

**Sources:** [predict_label.py:217-249]()

---

## Parallelization Strategy

The distributed prediction system is designed for efficient parallel execution across multiple compute nodes:

```mermaid
graph TB
    subgraph "Sequential Execution (Default)"
        SeqLoop["for shard_id in 0..127<br/>Run sequentially"]
        SeqPred["Single worker processes<br/>all 128 shards"]
        SeqTime["Total time = 128 × shard_time"]
    end
    
    subgraph "Parallel Execution (Recommended)"
        ParallelShards["128 independent shards"]
        Worker1["GPU/TPU 1<br/>shards 0-15"]
        Worker2["GPU/TPU 2<br/>shards 16-31"]
        WorkerDots["..."]
        Worker8["GPU/TPU 8<br/>shards 112-127"]
        ParallelTime["Total time ≈ 16 × shard_time<br/>(with 8 workers)"]
    end
    
    SeqLoop --> SeqPred
    SeqPred --> SeqTime
    
    ParallelShards --> Worker1
    ParallelShards --> Worker2
    ParallelShards --> WorkerDots
    ParallelShards --> Worker8
    Worker1 --> ParallelTime
    Worker2 --> ParallelTime
    WorkerDots --> ParallelTime
    Worker8 --> ParallelTime
```

**Sources:** [local_scripts/imagenet/predict.sh:24](), [README.md:30-32]()

### Parallel Execution Methods

**Method 1: Manual Distribution** - Modify the loop in `predict.sh` to process a subset of shards per worker:

```bash
# Worker 0: Process shards 0-31
for shard_id in {0..31}; do
    python main.py --shard_id=${shard_id} ...
done

# Worker 1: Process shards 32-63
for shard_id in {32..63}; do
    python main.py --shard_id=${shard_id} ...
done
```

**Method 2: Parallel Shell Invocation** - Run multiple instances of `main.py` simultaneously:

```bash
# Launch all shards in parallel (requires job scheduler)
for shard_id in {0..127}; do
    python main.py --shard_id=${shard_id} ... &
done
wait
```

**Method 3: Multiple Workers per Shard** - Use the `total_replicas` and `worker_id` parameters to further subdivide each shard [predict_label.py:47-51]():

```bash
# Split shard 0 across 4 workers
python main.py --shard_id=0 --total_replicas=4 --worker_id=0 ...
python main.py --shard_id=0 --total_replicas=4 --worker_id=1 ...
python main.py --shard_id=0 --total_replicas=4 --worker_id=2 ...
python main.py --shard_id=0 --total_replicas=4 --worker_id=3 ...
```

**Sources:** [local_scripts/imagenet/predict.sh:24](), [predict_label.py:47-51](), [README.md:31]()

### Shard Independence

Each shard is completely independent and requires no communication with other shards. This enables:
- **No coordination overhead**: Workers don't wait for each other
- **Fault tolerance**: Failed shards can be rerun without affecting others
- **Flexible resource allocation**: Different shards can run on heterogeneous hardware
- **Easy checkpointing**: Completed shards don't need reprocessing

**Sources:** [local_scripts/imagenet/predict.sh:25-41]()

---

## Progress Monitoring

The prediction process includes built-in progress tracking [predict_label.py:146-153]():

```python
if i % 100 == 0:
    elp_time = (time.time() - start_time) / 3600
    tf.logging.info(
        'prediction finished sample {:d}, expected sample number {:d}'.format(
            i, worker_image_num))
    tf.logging.info(
        'elpased time: {:.2f} h, remaining time: {:.2f} h'.format(
            elp_time, elp_time / (i + 1) * (worker_image_num - i - 1)))
```

Every 100 images, the system logs:
- Current progress: `i / worker_image_num`
- Elapsed time in hours
- Estimated remaining time based on current throughput

**Sources:** [predict_label.py:146-153]()

---

## Configuration Reference

### Key Flags for Distributed Prediction

| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `predict_ckpt_path` | string | (required) | Path to teacher model checkpoint |
| `output_dir` | string | (required) | Directory for prediction outputs |
| `info_dir` | string | (required) | Directory for shard metadata |
| `num_shards` | int | 128 | Total number of data shards |
| `shard_id` | string | '0' | Comma-separated shard IDs to process |
| `total_replicas` | int | 1 | Workers per shard |
| `worker_id` | int | 0 | Replica ID within shard |
| `reassign_label` | bool | False | Enable label reassignment mode |
| `data_type` | string | 'tfrecord' | Input data format |
| `file_prefix` | string | 'train' | Prefix for data files |

**Sources:** [predict_label.py:35-59]()

### Model Configuration

The prediction script uses the same model configuration flags as training:

| Flag | Example | Description |
|------|---------|-------------|
| `model_name` | `efficientnet-b0` | EfficientNet variant for inference |
| `use_tpu` | `False` | Enable TPU execution |
| `use_bfloat16` | `False` | Use bfloat16 precision (TPU only) |
| `input_image_size` | Auto | Image resolution (derived from model) |

**Sources:** [local_scripts/imagenet/predict.sh:27-30]()

---

## Related Workflows

After distributed prediction completes, the next steps in the Noisy Student pipeline are:

1. **[ImageNet Data Filtering](#5.3)**: Process the prediction outputs to filter high-confidence samples and balance class distribution
2. **[ImageNet Training Configuration](#5.1)**: Train a student model on the combined labeled and filtered pseudo-labeled data
3. **[ImageNet Evaluation and Reassignment](#5.4)**: Evaluate the improved student model and optionally reassign labels for the next iteration

**Sources:** [README.md:68-89]()

---

# Page: ImageNet Data Filtering

# ImageNet Data Filtering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [filter_unlabel.py](filter_unlabel.py)
- [local_scripts/imagenet/filter_unlabel.sh](local_scripts/imagenet/filter_unlabel.sh)

</details>



## Purpose and Scope

This page documents the ImageNet data filtering system, which processes predictions generated by a teacher model to select high-confidence pseudo-labeled samples with balanced class distribution. The filtering operates in a two-phase approach: first collecting statistics across all shards, then applying calculated thresholds to filter and balance the data.

For information about generating predictions from unlabeled data, see [ImageNet Distributed Prediction](#5.2). For training with filtered data, see [ImageNet Training Configuration](#5.1). For general filtering concepts, see [Data Filtering and Balancing](#3.3).

## System Overview

The ImageNet filtering system processes predictions from 128 shards of unlabeled data to produce a balanced dataset of high-confidence pseudo-labeled samples. The system is implemented in `filter_unlabel.py` and orchestrated by `local_scripts/imagenet/filter_unlabel.sh`.

The filtering ensures approximately `num_image` samples per class by calculating per-class confidence thresholds that adapt to the distribution of prediction confidences across the dataset.

**Sources:** [README.md:66-76](), [filter_unlabel.py:1-635]()

## Two-Phase Filtering Workflow

The filtering process operates in two distinct phases to enable distributed processing with global coordination:

```mermaid
graph TD
    subgraph "Phase 1: Statistics Collection"
        PRED["Prediction Files<br/>(128 shards)"]
        STATS1["filter_unlabel.sh --only_get_stats=1"]
        PRELIM["prelim_stats_*.json<br/>(per-shard statistics)"]
        MASTER["Master Job<br/>(shard_id=0, task=0)"]
        THRESHOLD["threshold.json<br/>(per-class cutoffs)"]
    end
    
    subgraph "Phase 2: Filtering Execution"
        STATS0["filter_unlabel.sh --only_get_stats=0"]
        FILTER_WORKER["filter_unlabel.py<br/>(each shard)"]
        FILTERED["Filtered TFRecords<br/>(train-*-%.5d-of-%.5d)"]
        SAMPLES["Sample Images<br/>(for visualization)"]
    end
    
    PRED --> STATS1
    STATS1 --> PRELIM
    PRELIM --> MASTER
    MASTER --> THRESHOLD
    THRESHOLD --> STATS0
    STATS0 --> FILTER_WORKER
    FILTER_WORKER --> FILTERED
    FILTER_WORKER --> SAMPLES
```

**Sources:** [filter_unlabel.py:357-503](), [local_scripts/imagenet/filter_unlabel.sh:22-41]()

### Phase 1: Statistics Collection

In the first phase, each worker processes its assigned shard and collects preliminary statistics about the distribution of prediction confidences across classes.

**Execution:**
```bash
bash local_scripts/imagenet/filter_unlabel.sh 1
```

This invokes `filter_unlabel.py` with `--only_get_stats=1` for each shard (0-127).

**Process Flow:**

1. **Load Predictions:** Each worker reads prediction files for its shard using `get_label_to_image_idx()` [filter_unlabel.py:136-178]()
2. **Compute Statistics:** For each class, the worker counts how many samples exceed each threshold in a predefined set (0.00 to 1.00 in increments of 0.01)
3. **Write Preliminary Stats:** Each worker writes `prelim_stats_%.5d_%d.json` containing per-class counts at each threshold [filter_unlabel.py:405-425]()
4. **Master Aggregation:** The master job (shard_id=0, task=0) aggregates statistics from all shards using `get_total_counts()` [filter_unlabel.py:361-398]()
5. **Calculate Thresholds:** The master calculates per-class confidence thresholds to achieve approximately `num_image` samples per class [filter_unlabel.py:401-503]()

**Sources:** [filter_unlabel.py:136-178](), [filter_unlabel.py:361-503]()

### Phase 2: Filtering Execution

In the second phase, all workers read the global `threshold.json` file and filter their respective shards based on the calculated thresholds.

**Execution:**
```bash
bash local_scripts/imagenet/filter_unlabel.sh 0
```

This invokes `filter_unlabel.py` with `--only_get_stats=0` for each shard.

**Process Flow:**

1. **Wait for Thresholds:** Non-master jobs wait for `threshold.json` to be written by polling every 5 minutes [filter_unlabel.py:488-503]()
2. **Load Thresholds:** All workers load the global threshold configuration
3. **Select Images:** `get_keep_image_idx()` determines which images to keep based on confidence thresholds and balancing requirements [filter_unlabel.py:181-221]()
4. **Write Filtered Data:** `filter_image_by_idx()` writes selected images to TFRecord files with upsampling/downsampling as needed [filter_unlabel.py:224-354]()
5. **Aggregate Statistics:** Master job collects final statistics from all workers using `read_stats()` [filter_unlabel.py:519-568]()

**Sources:** [filter_unlabel.py:181-354](), [filter_unlabel.py:488-503]()

## Threshold Calculation Mechanism

The system calculates per-class confidence thresholds to balance the dataset while maximizing sample quality.

```mermaid
graph LR
    subgraph "Input Data"
        PRELIM_STATS["prelim_stats_*.json<br/>Per-shard counts at<br/>101 threshold levels"]
    end
    
    subgraph "Aggregation (Master Job)"
        TOTAL["total_counts.json<br/>Aggregated counts<br/>across all shards"]
        CUMULATIVE["total_counts_sum.json<br/>Cumulative counts<br/>from high to low threshold"]
    end
    
    subgraph "Threshold Selection"
        ITERATE["For each class:<br/>Find lowest threshold<br/>with >= num_image samples"]
        SELECTED["threshold.json<br/>{class_uid: [threshold, count]}"]
    end
    
    PRELIM_STATS --> TOTAL
    TOTAL --> CUMULATIVE
    CUMULATIVE --> ITERATE
    ITERATE --> SELECTED
```

**Algorithm:** [filter_unlabel.py:401-503]()

For each class UID, the master job:

1. **Aggregates Counts:** Sums counts across all shards for each threshold level [filter_unlabel.py:428-436]()
2. **Computes Cumulative Sums:** Calculates cumulative counts from highest to lowest threshold [filter_unlabel.py:432-436]()
3. **Selects Threshold:** Iterates from high to low threshold to find the lowest threshold where `total_image >= num_image` and `threshold >= min_threshold` [filter_unlabel.py:453-465]()
4. **Handles Edge Cases:**
   - If insufficient samples exist even at `min_threshold`, the system logs a warning and uses upsampling [filter_unlabel.py:467-471]()
   - If too many samples exist at the selected threshold, downsampling is applied during filtering [filter_unlabel.py:473-474]()

**Sources:** [filter_unlabel.py:401-503]()

## Image Selection and Balancing

After thresholds are calculated, each worker selects and balances images from its shard.

```mermaid
graph TD
    LOAD["Load threshold.json<br/>and label_to_image_idx"]
    SORT["Sort images per class<br/>by confidence (descending)"]
    SELECT["For each image:<br/>Check if prob >= threshold<br/>and prob <= max_prob"]
    BALANCE["Calculate include_copy:<br/>num_image / actual_count"]
    UPSAMPLE["If include_copy > 1:<br/>Replicate sample"]
    DOWNSAMPLE["If include_copy < 1:<br/>Probabilistic inclusion"]
    WRITE["Write selected images<br/>to TFRecord"]
    
    LOAD --> SORT
    SORT --> SELECT
    SELECT --> BALANCE
    BALANCE --> UPSAMPLE
    BALANCE --> DOWNSAMPLE
    UPSAMPLE --> WRITE
    DOWNSAMPLE --> WRITE
```

**Implementation:** [filter_unlabel.py:181-221]()

The `get_keep_image_idx()` function performs balancing:

| Operation | Logic | Code Reference |
|-----------|-------|----------------|
| Sort by confidence | Descending order per class | [filter_unlabel.py:190-191]() |
| Check threshold | `prob >= threshold[uid][0]` and `prob <= max_prob` | [filter_unlabel.py:195-196]() |
| Calculate copies | `include_copy = num_image / actual_count` | [filter_unlabel.py:200]() |
| Apply upsampling | If `upsample=1`, replicate sample | [filter_unlabel.py:201-202]() |
| Probabilistic downsampling | Include with probability `include_copy - int(include_copy)` | [filter_unlabel.py:203-204]() |

**Sources:** [filter_unlabel.py:181-221]()

## Configuration Parameters

The filtering system is configured through command-line flags passed to `filter_unlabel.py`:

| Parameter | Default | Purpose | Reference |
|-----------|---------|---------|-----------|
| `--input_dir` | Required | Directory containing unlabeled TFRecords | [filter_unlabel.py:33]() |
| `--prediction_dir` | Required | Directory containing prediction outputs | [filter_unlabel.py:35]() |
| `--info_dir` | Required | Directory with info files (image counts) | [filter_unlabel.py:37]() |
| `--prelim_stats_dir` | Required | Directory for preliminary statistics | [filter_unlabel.py:39]() |
| `--output_dir` | Required | Directory for filtered outputs | [filter_unlabel.py:41]() |
| `--num_shards` | 128 | Total number of shards | [filter_unlabel.py:43-44]() |
| `--shard_id` | 0 | Current shard ID (0-127) | [filter_unlabel.py:49-50]() |
| `--num_image` | 1300 | Target images per class | [filter_unlabel.py:52-53]() |
| `--min_threshold` | 0.0 | Minimum confidence threshold | [filter_unlabel.py:67-68]() |
| `--max_prob` | 2 | Maximum probability (handles floating point) | [filter_unlabel.py:70-71]() |
| `--num_label_classes` | 1000 | Number of classes (ImageNet) | [filter_unlabel.py:73-74]() |
| `--upsample` | 1 | Enable upsampling for rare classes | [filter_unlabel.py:76-77]() |
| `--only_get_stats` | 0 | Run statistics collection only | [filter_unlabel.py:79-80]() |
| `--task` | -1 | Task ID for distributed execution | [filter_unlabel.py:61-62]() |

**ImageNet-Specific Configuration:**

For ImageNet experiments, the shell script uses these parameters [local_scripts/imagenet/filter_unlabel.sh:27-40]():
- `--input_dir=./data/imagenet/proc/unlabeled`
- `--file_prefix=extra`
- `--num_shards=128`
- `--min_threshold=0.3` (30% confidence minimum)
- `--num_image=130000` (130K images per class target)
- `--num_label_classes=1000`

**Sources:** [filter_unlabel.py:31-95](), [local_scripts/imagenet/filter_unlabel.sh:17-41]()

## Master Job Coordination

The master job (identified by `shard_id=0` and `task=0`) has special responsibilities for coordinating the distributed filtering process:

```mermaid
graph TD
    CHECK_MASTER{"is_master_job()?<br/>(shard_id==0 and<br/>task==0 or task==-1)"}
    WAIT["Non-master workers:<br/>Process own shard,<br/>write prelim stats"]
    AGGREGATE["Master job:<br/>Aggregate all prelim stats"]
    CALC["Calculate global thresholds<br/>using get_threshold()"]
    WRITE_THRESH["Write threshold.json"]
    ALL_READ["All workers:<br/>Read threshold.json<br/>(wait if not ready)"]
    FILTER_ALL["All workers:<br/>Filter their shards"]
    FINAL["Master job:<br/>Aggregate final stats"]
    
    CHECK_MASTER -->|No| WAIT
    CHECK_MASTER -->|Yes| AGGREGATE
    WAIT --> ALL_READ
    AGGREGATE --> CALC
    CALC --> WRITE_THRESH
    WRITE_THRESH --> ALL_READ
    ALL_READ --> FILTER_ALL
    FILTER_ALL --> FINAL
```

**Master Job Identification:** [filter_unlabel.py:357-358]()
```python
def is_master_job():
  return FLAGS.shard_id == 0 and (FLAGS.task == -1 or FLAGS.task == 0)
```

**Coordination Points:**

1. **Statistics Aggregation:** Master waits for all `prelim_stats_*.json` files [filter_unlabel.py:385-397]()
2. **Threshold Calculation:** Only master computes and writes `threshold.json` [filter_unlabel.py:426-487]()
3. **Waiting Mechanism:** Non-master jobs poll for `threshold.json` every 5 minutes [filter_unlabel.py:492-494]()
4. **Final Statistics:** Master aggregates `stats_*.json` from all workers [filter_unlabel.py:519-568]()

**Sources:** [filter_unlabel.py:357-358](), [filter_unlabel.py:385-568]()

## Data Input and Output

### Input Format

The filtering system expects three types of input files:

| File Type | Path Pattern | Contents | Reference |
|-----------|--------------|----------|-----------|
| Prediction Labels | `{prediction_dir}/train-{shard_id}-%.5d-of-%.5d` | Classes and probabilities per image | [filter_unlabel.py:152-154]() |
| Image Data | `{input_dir}/{file_prefix}-%.5d-of-%.5d` | Original unlabeled TFRecords | [filter_unlabel.py:108-109]() |
| Info Files | `{info_dir}/info-%.5d-of-%.5d-%.5d.txt` | Number of images per shard | [filter_unlabel.py:142-148]() |

**Prediction File Structure:**

Prediction files contain serialized TensorFlow Examples with these features:
- `classes`: Integer array of predicted class IDs
- `probabilities`: Float array of confidence probabilities per class

**Sources:** [filter_unlabel.py:152-177]()

### Output Format

The filtering system produces multiple output artifacts:

```mermaid
graph TD
    subgraph "Statistics Outputs"
        PRELIM["prelim_stats/prelim_stats_%.5d_%d.json<br/>Per-shard preliminary statistics"]
        TOTAL["prelim_stats/total_counts.json<br/>Aggregated counts across shards"]
        TOTAL_SUM["prelim_stats/total_counts_sum.json<br/>Cumulative counts"]
        THRESH["threshold.json<br/>Per-class confidence thresholds"]
        STATS["stats/stats_%.5d_%d.json<br/>Per-shard filtering statistics"]
        FINAL["stats/final_stats.json<br/>Aggregated final statistics"]
    end
    
    subgraph "Data Outputs"
        TFRECORDS["data/train-%d-%.5d-of-%.5d<br/>Filtered TFRecord files"]
        SAMPLES["samples/{class_uid}/image_*.jpeg<br/>Sample images for visualization"]
    end
```

**TFRecord Structure:**

Filtered TFRecords contain these features [filter_unlabel.py:238-243]():
- `image/encoded`: JPEG-encoded image bytes
- `prob`: Float, prediction confidence
- `probabilities`: Float array, all class probabilities
- `label`: Integer, pseudo-label class ID

**Sample Images:**

A random 30,000 / (num_image * 1000) fraction of images are saved as JPEG files for visual inspection [filter_unlabel.py:229](), organized by class UID [filter_unlabel.py:284-287]().

**Sources:** [filter_unlabel.py:229-287](), [filter_unlabel.py:298-300]()

## Execution Flow

### Complete Filtering Pipeline

```mermaid
sequenceDiagram
    participant Shell as filter_unlabel.sh
    participant Worker as filter_unlabel.py<br/>(shard 0-127)
    participant Master as Master Job<br/>(shard 0)
    participant FS as File System
    
    Note over Shell: Phase 1: only_get_stats=1
    Shell->>Worker: Launch 128 jobs
    Worker->>FS: Read predictions
    Worker->>Worker: Count samples per threshold
    Worker->>FS: Write prelim_stats_*.json
    
    Master->>FS: Poll for all prelim_stats
    Master->>Master: Aggregate counts
    Master->>Master: Calculate thresholds
    Master->>FS: Write threshold.json
    
    Note over Shell: Phase 2: only_get_stats=0
    Shell->>Worker: Launch 128 jobs
    Worker->>FS: Wait for threshold.json
    Worker->>FS: Read threshold.json
    Worker->>FS: Read predictions & images
    Worker->>Worker: Filter and balance
    Worker->>FS: Write filtered TFRecords
    Worker->>FS: Write stats_*.json
    
    Master->>FS: Poll for all stats
    Master->>Master: Aggregate statistics
    Master->>FS: Write final_stats.json
```

**Sources:** [filter_unlabel.py:588-630](), [local_scripts/imagenet/filter_unlabel.sh:1-42]()

### Shell Script Invocation

The `filter_unlabel.sh` script processes all 128 shards sequentially (though they can be parallelized):

```bash
for ((shard_id=127;shard_id>=0;shard_id--));
do
    python filter_unlabel.py \
        --input_dir=./data/imagenet/proc/unlabeled \
        --file_prefix=extra \
        --info_dir=${info_dir} \
        --prediction_dir=${prediction_dir} \
        --prelim_stats_dir=${prelim_stats_dir} \
        --output_dir=${output_dir} \
        --num_shards=128 \
        --shard_id=${shard_id} \
        --min_threshold=0.3 \
        --num_label_classes=1000 \
        --task=0 \
        --num_image=130000 \
        --only_get_stats=${only_get_stats}
done
```

The loop iterates in reverse order (127 to 0) to ensure the master job (shard_id=0) runs last, after other workers have completed their preliminary work.

**Sources:** [local_scripts/imagenet/filter_unlabel.sh:25-41]()

## Key Functions and Code Entities

| Function | Purpose | Location |
|----------|---------|----------|
| `main()` | Entry point, orchestrates filtering workflow | [filter_unlabel.py:588-630]() |
| `get_label_to_image_idx()` | Loads predictions and builds index | [filter_unlabel.py:136-178]() |
| `get_threshold()` | Calculates per-class confidence thresholds | [filter_unlabel.py:401-503]() |
| `get_total_counts()` | Aggregates statistics across shards | [filter_unlabel.py:361-398]() |
| `get_keep_image_idx()` | Selects images based on thresholds | [filter_unlabel.py:181-221]() |
| `filter_image_by_idx()` | Writes filtered TFRecords | [filter_unlabel.py:224-354]() |
| `is_master_job()` | Identifies master worker | [filter_unlabel.py:357-358]() |
| `read_stats()` | Aggregates final statistics | [filter_unlabel.py:519-568]() |
| `input_dataset()` | Creates input data pipeline | [filter_unlabel.py:107-118]() |
| `load_json()` | Safely loads JSON files with retry | [filter_unlabel.py:506-516]() |

**Sources:** [filter_unlabel.py:1-635]()

## Performance Considerations

### Parallelization

The filtering system supports parallel execution across multiple machines:

1. **Shard-Level Parallelism:** Each of the 128 shards can be processed independently [local_scripts/imagenet/filter_unlabel.sh:25-41]()
2. **Task-Level Parallelism:** The `--task` flag enables further parallelization within each shard [filter_unlabel.py:61-62]()
3. **Sequential Fallback:** The provided script processes shards sequentially for simplicity, but parallel execution is supported

### Memory Management

The system uses several strategies to manage memory with large datasets:

1. **Batched Processing:** Images are processed in batches and flushed periodically (every 10,000 images) [filter_unlabel.py:336-338]()
2. **Streaming Pipeline:** TensorFlow datasets with prefetching for efficient I/O [filter_unlabel.py:113-118]()
3. **Lazy Loading:** Predictions are loaded per-worker rather than all at once [filter_unlabel.py:136-178]()

**Sources:** [filter_unlabel.py:113-118](), [filter_unlabel.py:336-338]()

---

# Page: ImageNet Evaluation and Reassignment

# ImageNet Evaluation and Reassignment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [local_scripts/imagenet/eval.sh](local_scripts/imagenet/eval.sh)
- [local_scripts/imagenet/reassign.sh](local_scripts/imagenet/reassign.sh)

</details>



This document explains the model evaluation and iterative label reassignment processes for ImageNet experiments in Noisy Student Training. Evaluation measures the performance of trained student models on the labeled validation set. Label reassignment uses improved student models to regenerate higher-quality pseudo-labels for unlabeled data, enabling iterative refinement of the training pipeline.

For training configuration and initial setup, see [ImageNet Training Configuration](#5.1). For distributed prediction on unlabeled data, see [ImageNet Distributed Prediction](#5.2). For the filtering process that precedes reassignment, see [ImageNet Data Filtering](#5.3).

## Purpose and Scope

Evaluation and reassignment serve two distinct but complementary purposes in the Noisy Student Training workflow:

1. **Evaluation**: Validates that a trained student model outperforms the teacher model on the labeled validation set, determining whether to proceed with the next iteration.

2. **Reassignment**: Uses the improved student model as a new teacher to regenerate pseudo-labels on the already-filtered unlabeled dataset, refining label quality without re-filtering.

The reassignment process is optional but recommended when the student model achieves significant improvement over the teacher, as it allows the iterative loop to continue with progressively better pseudo-labels.

Sources: [README.md:1-101]()

## Model Evaluation

### Evaluation Script Overview

The `eval.sh` script runs model evaluation on the ImageNet validation set using the `main.py` module in `eval` mode. Unlike training or prediction, evaluation is a single-machine operation that does not require distributed execution.

```mermaid
graph TD
    EVAL_SH["eval.sh"]
    MAIN_PY["main.py<br/>--mode=eval"]
    MODEL_DIR["model_dir<br/>Checkpoint Directory"]
    LABEL_DIR["label_data_dir<br/>Validation TFRecords"]
    METRICS["Evaluation Metrics<br/>Top-1, Top-5 Accuracy"]
    
    EVAL_SH --> MAIN_PY
    MODEL_DIR --> MAIN_PY
    LABEL_DIR --> MAIN_PY
    MAIN_PY --> METRICS
```

**Diagram: Evaluation Script Execution Flow**

Sources: [local_scripts/imagenet/eval.sh:1-12]()

### Configuration Parameters

The evaluation script requires minimal configuration:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `label_data_dir` | Path to validation TFRecords | `/path/to/imagenet/validation` |
| `model_dir` | Directory containing model checkpoints | `./ckpt/imagenet` |
| `model_name` | EfficientNet variant to evaluate | `efficientnet-b0` |
| `use_tpu` | Whether to use TPU for evaluation | `False` |
| `use_bfloat16` | Whether to use bfloat16 precision | `False` |

The evaluation process automatically loads the latest checkpoint from `model_dir` and runs inference on the entire validation set, reporting top-1 and top-5 accuracy.

Sources: [local_scripts/imagenet/eval.sh:1-12]()

### Running Evaluation

To evaluate a trained model:

```bash
# Set configuration variables
label_data_dir=/path/to/imagenet/validation
model_dir=./ckpt/imagenet

# Run evaluation
bash local_scripts/imagenet/eval.sh
```

The script invokes `main.py` with the following command structure:

```bash
python main.py \
    --model_name=efficientnet-b0 \
    --use_tpu=False \
    --use_bfloat16=False \
    --mode=eval \
    --label_data_dir=${label_data_dir} \
    --model_dir=${model_dir}
```

The `--mode=eval` flag triggers the evaluation code path in `main.py`, which creates a `TPUEstimator` configured for evaluation and runs it on the validation dataset.

Sources: [local_scripts/imagenet/eval.sh:4-11](), [README.md:62-63]()

## Label Reassignment Process

### Reassignment Overview

Label reassignment regenerates pseudo-labels for the filtered unlabeled dataset using an improved student model. Unlike the initial prediction phase (see [ImageNet Distributed Prediction](#5.2)), reassignment operates only on the filtered data that has already passed confidence thresholds, making it more efficient than re-predicting the entire unlabeled dataset.

```mermaid
graph LR
    STUDENT_MODEL["Improved Student Model<br/>(New Teacher)"]
    FILTERED_DATA["Filtered Unlabeled Data<br/>data_dir/filter_data/data"]
    REASSIGN_SH["reassign.sh"]
    MAIN_PREDICT["main.py<br/>--mode=predict<br/>--reassign_label=True"]
    NEW_LABELS["Reassigned Predictions<br/>reassign_data_dir"]
    NEXT_ITERATION["Next Training Iteration<br/>(uses reassigned labels)"]
    
    STUDENT_MODEL --> REASSIGN_SH
    FILTERED_DATA --> REASSIGN_SH
    REASSIGN_SH --> MAIN_PREDICT
    MAIN_PREDICT --> NEW_LABELS
    NEW_LABELS --> NEXT_ITERATION
```

**Diagram: Label Reassignment Workflow**

Sources: [README.md:83-90](), [local_scripts/imagenet/reassign.sh:1-44]()

### When to Reassign Labels

The decision to reassign labels depends on the evaluation results:

1. **Evaluate the student model**: Run `eval.sh` to measure top-1 accuracy on the validation set
2. **Compare to teacher**: If the student significantly outperforms the teacher (e.g., +0.5% accuracy), reassignment is beneficial
3. **Reassign labels**: Run `reassign.sh` to generate new pseudo-labels using the improved student model
4. **Continue iteration**: Use the reassigned labels for the next training iteration

If the student model does not improve sufficiently, the iterative process can stop, or training can continue with different hyperparameters.

Sources: [README.md:43-50](), [README.md:83-90]()

## Reassignment Script Details

### Script Configuration

The `reassign.sh` script runs distributed prediction on the filtered dataset using the improved student model as the teacher. Key configuration parameters:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `data_root` | Root directory for prediction data | `./data/imagenet/predict/` |
| `info_dir` | Directory containing dataset info | `${data_root}/info` |
| `data_dir` | Filtered data directory | `${data_root}/filter_data/data` |
| `reassign_data_dir` | Output directory for new labels | `${data_root}/reassign` |
| `teacher_ckpt` | Path to student model checkpoint | `/path/to/student/model.ckpt` |
| `num_shards` | Number of shards (parallelizable) | `128` |

Sources: [local_scripts/imagenet/reassign.sh:18-23]()

### Distributed Reassignment Execution

The reassignment script loops over all 128 shards, invoking `main.py` in prediction mode for each shard:

```mermaid
graph TD
    REASSIGN_SH["reassign.sh<br/>Loop: shard_id 0..127"]
    
    subgraph SHARD_0["Shard 0"]
        MAIN_0["main.py<br/>--shard_id=0<br/>--reassign_label=True"]
        DATA_0["filter_data/data<br/>shard 0"]
        OUT_0["reassign/<br/>shard 0 predictions"]
        
        MAIN_0 --> DATA_0
        MAIN_0 --> OUT_0
    end
    
    subgraph SHARD_127["Shard 127"]
        MAIN_127["main.py<br/>--shard_id=127<br/>--reassign_label=True"]
        DATA_127["filter_data/data<br/>shard 127"]
        OUT_127["reassign/<br/>shard 127 predictions"]
        
        MAIN_127 --> DATA_127
        MAIN_127 --> OUT_127
    end
    
    REASSIGN_SH --> SHARD_0
    REASSIGN_SH -.-> SHARD_127
```

**Diagram: Distributed Reassignment Across Shards**

The script structure:

```bash
for shard_id in {0..127}
do
    python main.py \
        --model_name=efficientnet-b0 \
        --use_tpu=False \
        --mode=predict \
        --predict_ckpt_path=${teacher_ckpt} \
        --num_shards=128 \
        --shard_id=${shard_id} \
        --label_data_dir=${data_dir} \
        --info_dir=${info_dir} \
        --output_dir=${reassign_data_dir} \
        --reassign_label=True
done
```

Sources: [local_scripts/imagenet/reassign.sh:25-43]()

### Critical Flags for Reassignment

The reassignment process differs from initial prediction in several key ways:

| Flag | Value | Purpose |
|------|-------|---------|
| `--mode` | `predict` | Runs prediction instead of training |
| `--reassign_label` | `True` | Indicates reassignment mode (operates on filtered data) |
| `--label_data_dir` | `${data_dir}` | Points to filtered data, not raw unlabeled data |
| `--output_dir` | `${reassign_data_dir}` | Writes to separate reassignment directory |
| `--predict_ckpt_path` | `${teacher_ckpt}` | Uses improved student model checkpoint |

The `--reassign_label=True` flag is particularly important, as it signals to `main.py` that the input data is already filtered and should be processed differently than raw unlabeled data.

Sources: [local_scripts/imagenet/reassign.sh:32-42]()

### Parallel Execution

Like the initial prediction phase, reassignment jobs for different shards can run in parallel if multiple GPUs or TPUs are available:

```bash
# Example: Run shards 0-31 on GPU 0, 32-63 on GPU 1, etc.
CUDA_VISIBLE_DEVICES=0 bash reassign_shard_0_31.sh &
CUDA_VISIBLE_DEVICES=1 bash reassign_shard_32_63.sh &
CUDA_VISIBLE_DEVICES=2 bash reassign_shard_64_95.sh &
CUDA_VISIBLE_DEVICES=3 bash reassign_shard_96_127.sh &
wait
```

This parallelization significantly reduces reassignment time for the large ImageNet dataset.

Sources: [local_scripts/imagenet/reassign.sh:24](), [README.md:87-89]()

## Integration with Iterative Training

### Complete Iteration Cycle

The evaluation and reassignment processes integrate with the overall Noisy Student Training workflow:

```mermaid
graph TD
    TRAIN["1. Train Student Model<br/>train.sh → main.py"]
    EVAL["2. Evaluate Student<br/>eval.sh → main.py --mode=eval"]
    DECISION{"3. Student > Teacher?"}
    REASSIGN["4. Reassign Labels<br/>reassign.sh → main.py --mode=predict"]
    UPDATE_CONFIG["5. Update Training Config<br/>(point to reassigned labels)"]
    NEXT_TRAIN["6. Train Next Student<br/>(using reassigned labels)"]
    END["End Iteration"]
    
    TRAIN --> EVAL
    EVAL --> DECISION
    DECISION -->|"Yes"| REASSIGN
    DECISION -->|"No"| END
    REASSIGN --> UPDATE_CONFIG
    UPDATE_CONFIG --> NEXT_TRAIN
    NEXT_TRAIN -.-> TRAIN
```

**Diagram: Evaluation and Reassignment in Iterative Loop**

Sources: [README.md:6-10](), [README.md:54-90]()

### Configuration Updates Between Iterations

After reassignment, the training configuration must be updated to point to the new pseudo-labels:

**Before Reassignment:**
```bash
# train.sh configuration
unlabel_data_dir=./data/imagenet/predict/filter_data/data
```

**After Reassignment:**
```bash
# train.sh configuration (updated)
unlabel_data_dir=./data/imagenet/predict/reassign
```

Additionally, the `teacher_model_path` should be updated to point to the newly trained student model that will serve as the teacher for the next iteration.

Sources: [README.md:78-80]()

### Avoiding Re-filtering

A key efficiency of the reassignment process is that it operates on already-filtered data, eliminating the need to re-run the filtering pipeline (see [ImageNet Data Filtering](#5.3)). The workflow comparison:

| Phase | Operates On | Requires Filtering | Output |
|-------|-------------|-------------------|--------|
| Initial Prediction | Raw unlabeled data | Yes | Predictions → Filter → Filtered data |
| Reassignment | Filtered data | No | Reassigned predictions |

The filtered dataset has already passed confidence thresholds and class balancing, so reassignment simply updates the pseudo-labels using the improved model without changing which samples are included.

Sources: [README.md:66-90]()

## Directory Structure for Reassignment

The reassignment process expects and creates the following directory structure:

```
./data/imagenet/predict/
├── info/                          # Dataset metadata (from filtering)
│   ├── dataset_info.json
│   └── threshold.json
├── filter_data/                   # Filtered unlabeled data (from filtering)
│   └── data/
│       ├── shard_0.tfrecord
│       ├── shard_1.tfrecord
│       └── ...
└── reassign/                      # Reassigned pseudo-labels (output)
    ├── shard_0_predictions.npy
    ├── shard_1_predictions.npy
    └── ...
```

The `reassign/` directory contains the new prediction files that can be directly used for the next training iteration.

Sources: [local_scripts/imagenet/reassign.sh:18-21]()

## Summary

The ImageNet evaluation and reassignment processes enable iterative improvement in Noisy Student Training:

1. **Evaluation** (`eval.sh`) measures student model performance on labeled validation data to determine if improvement occurred
2. **Reassignment** (`reassign.sh`) uses improved student models to regenerate pseudo-labels on filtered unlabeled data
3. **Distributed execution** across 128 shards enables efficient reassignment at ImageNet scale
4. **No re-filtering** is required, as reassignment operates on already-filtered data
5. **Configuration updates** point subsequent training iterations to the reassigned labels

This iterative refinement loop is central to the Noisy Student Training methodology, allowing models to progressively improve by learning from their own increasingly accurate predictions.

Sources: [README.md:1-101](), [local_scripts/imagenet/eval.sh:1-12](), [local_scripts/imagenet/reassign.sh:1-44]()

---

# Page: Core Components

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

# Page: Training Engine (main.py)

# Training Engine (main.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.py](main.py)
- [utils.py](utils.py)

</details>



## Purpose and Scope

The training engine ([main.py]()) is the central execution module that orchestrates all training, evaluation, and prediction operations in the Noisy Student framework. It implements the core TensorFlow TPUEstimator-based training loop, defines the model computation graph through `model_fn`, and manages the integration of labeled data, unlabeled pseudo-labeled data, and teacher model inference.

This page documents the internal architecture of the training engine. For information about:
- Running training workflows via shell scripts, see [SVHN Workflow](#4) and [ImageNet Workflow](#5)
- Data input pipeline mechanics, see [Data Input Pipeline](#6.3)
- Utility functions for learning rates and optimizers, see [Utilities Module](#6.2)
- EfficientNet model construction, see [EfficientNet Architecture](#7)

**Sources:** [main.py:1-815]()

---

## Execution Modes and Entry Point

The training engine supports three primary execution modes controlled by the `--mode` flag, each invoking different code paths within the `main` function.

### Execution Mode Routing

```mermaid
graph TD
    MAIN["main(unused_argv)<br/>[main.py:679-810]"] --> SETUP["Setup Phase<br/>- Load task info<br/>- Initialize flags<br/>- Create TPU config"]
    SETUP --> EST_CREATE["Create TPUEstimator<br/>[main.py:747-754]"]
    EST_CREATE --> MODE_CHECK{FLAGS.mode}
    
    MODE_CHECK -->|"train or<br/>train_and_eval"| TRAIN["Training Mode<br/>[main.py:770-786]"]
    MODE_CHECK -->|"eval"| EVAL["Evaluation Mode<br/>[main.py:787-805]"]
    MODE_CHECK -->|"predict"| PREDICT["Prediction Mode<br/>[main.py:806-807]"]
    
    TRAIN --> TRAIN_DATA["data_input.DataInput<br/>is_training=True"]
    TRAIN --> TRAIN_LOOP["est.train()<br/>[main.py:783-786]"]
    
    EVAL --> EVAL_DATA["data_input.DataInput<br/>for dev/test subsets"]
    EVAL --> EVAL_LOOP["est.evaluate()<br/>[main.py:802-805]"]
    
    PREDICT --> PRED_FUNC["predict_label.run_prediction(est)<br/>[main.py:807]"]
    
    TRAIN_LOOP --> MODEL_FN["model_fn(features, mode, params)<br/>[main.py:307-669]"]
    EVAL_LOOP --> MODEL_FN
    PRED_FUNC --> MODEL_FN
```

**Key Code Paths:**

| Mode | Flag Value | Entry Point | Purpose |
|------|------------|-------------|---------|
| Training | `--mode=train` | [main.py:782-786]() | Train student model with labeled + unlabeled data |
| Train & Eval | `--mode=train_and_eval` | [main.py:770-786]() | Training with periodic evaluation (not fully implemented) |
| Evaluation | `--mode=eval` | [main.py:787-805]() | Evaluate trained model on dev/test sets |
| Prediction | `--mode=predict` | [main.py:806-807]() | Generate predictions on unlabeled data for filtering |

**Sources:** [main.py:679-810]()

---

## Model Function Architecture

The `model_fn` is the core computation graph builder called by TPUEstimator. It implements the complete forward pass, loss calculation, and optimization logic for the Noisy Student methodology.

### Model Function Data Flow

```mermaid
graph TB
    INPUT["features dict<br/>'image', 'label',<br/>'teacher_image', 'unl_probs'"] --> PREPROC["preprocess_image()<br/>[main.py:321-332]<br/>Transpose for TPU"]
    
    PREPROC --> SPLIT{is_training &<br/>unlabel_ratio > 0?}
    SPLIT -->|Yes| LAB_DATA["Labeled batch<br/>lab_bsz = batch_size"]
    SPLIT -->|Yes| UNL_DATA["Unlabeled batch<br/>unl_bsz from features['unl_probs']<br/>[main.py:361-367]"]
    SPLIT -->|No| LAB_ONLY["Labeled only<br/>lab_bsz = batch_size"]
    
    LAB_DATA --> BUILD_MODEL["build_model()<br/>[main.py:390-417]<br/>efficientnet_builder.build_model()"]
    UNL_DATA --> BUILD_MODEL
    LAB_ONLY --> BUILD_MODEL
    
    BUILD_MODEL --> LOGITS["Student logits<br/>(combined batch)"]
    
    INPUT --> TEACHER_CHECK{FLAGS.teacher_<br/>model_name?}
    TEACHER_CHECK -->|Yes| TEACHER_BUILD["build_model(scope='teacher_model')<br/>[main.py:426-443]<br/>model_is_training=False"]
    TEACHER_BUILD --> TEACHER_LOGITS["Teacher logits<br/>tf.stop_gradient()<br/>[main.py:443]"]
    
    LOGITS --> MODE_SWITCH{mode}
    
    MODE_SWITCH -->|PREDICT| PREDICT_SPEC["TPUEstimatorSpec<br/>predictions dict<br/>[main.py:451-470]"]
    MODE_SWITCH -->|TRAIN/EVAL| LOSS_CALC["Loss Calculation<br/>[main.py:478-557]"]
    
    TEACHER_LOGITS -.->|Pseudo-labels| LOSS_CALC
    
    LOSS_CALC --> TRAIN_CHECK{is_training?}
    TRAIN_CHECK -->|Yes| OPTIMIZER["Build optimizer<br/>[main.py:562-604]"]
    TRAIN_CHECK -->|No| EVAL_METRICS["Evaluation metrics<br/>[main.py:622-658]"]
    
    OPTIMIZER --> TRAIN_SPEC["TPUEstimatorSpec<br/>with train_op"]
    EVAL_METRICS --> EVAL_SPEC["TPUEstimatorSpec<br/>with eval_metrics"]
```

**Key Functions within model_fn:**

1. **Image Preprocessing** ([main.py:321-343]()): Handles data format conversion (NCHW/NHWC) and normalization using task-specific mean/std from `task_info.get_mean_std()`

2. **Model Building** ([main.py:390-417]()): Constructs student and optional teacher models via `efficientnet_builder.build_model()` with variable scopes for separation

3. **Loss Calculation** ([main.py:478-557]()): Computes combined loss from labeled cross-entropy and unlabeled pseudo-label loss

4. **Optimization** ([main.py:562-604]()): Builds learning rate schedule, optimizer, and training operation with `tf.tpu.CrossShardOptimizer`

**Sources:** [main.py:307-669]()

---

## Loss Calculation and Data Mixing

The training engine implements the core Noisy Student training objective by combining losses from labeled data and pseudo-labeled unlabeled data.

### Loss Computation Pipeline

```mermaid
graph TD
    LOGITS["Student logits<br/>(batch_size + unl_bsz)"] --> SPLIT["Split logits<br/>[main.py:478-492]"]
    
    SPLIT --> LAB_LOGITS["lab_logits = logits[:lab_bsz]<br/>[main.py:479]"]
    SPLIT --> UNL_LOGITS["unl_logits = logits[lab_bsz:]<br/>[main.py:491]"]
    
    LAB_LOGITS --> LAB_LOSS_CALC["Labeled Loss<br/>[main.py:500-515]"]
    LAB_LOSS_CALC --> LAB_LOSS["tf.losses.softmax_cross_entropy<br/>with label_smoothing<br/>[main.py:502-514]"]
    
    UNL_LOGITS --> UNL_CHECK{unlabel_ratio > 0?}
    UNL_CHECK -->|No| NO_UNL["unl_loss = 0<br/>[main.py:545]"]
    UNL_CHECK -->|Yes| TEACHER_TEMP_CHECK{teacher_softmax_temp}
    
    TEACHER_TEMP_CHECK -->|"== -1<br/>(Hard labels)"| HARD_LABELS["One-hot encoding<br/>from teacher or stored labels<br/>[main.py:518-529]"]
    TEACHER_TEMP_CHECK -->|"!= -1<br/>(Soft labels)"| SOFT_LABELS["Scaled probabilities<br/>temperature scaling<br/>[main.py:530-541]"]
    
    HARD_LABELS --> HARD_CE["tf.losses.softmax_cross_entropy<br/>[main.py:526-529]"]
    SOFT_LABELS --> SOFT_CE["cross_entropy(unl_teacher_prob, unl_logits)<br/>[main.py:541]"]
    
    HARD_CE --> UNL_LOSS["unl_loss"]
    SOFT_CE --> UNL_LOSS
    
    LAB_LOSS --> COMBINE["Weighted combination<br/>[main.py:547-550]"]
    UNL_LOSS --> COMBINE
    NO_UNL --> COMBINE
    
    COMBINE --> DATA_LOSS["data_loss = <br/>(lab_loss * real_lab_bsz + <br/>unl_loss * real_unl_bsz) / real_lab_bsz"]
    
    DATA_LOSS --> WEIGHT_DECAY["Add L2 regularization<br/>[main.py:553-555]"]
    WEIGHT_DECAY --> FINAL_LOSS["Total loss for optimization"]
```

### Loss Weighting Formula

The combined loss is computed using effective batch sizes that account for sampling probabilities:

```
real_lab_bsz = lab_bsz * label_data_sample_prob
real_unl_bsz = batch_size * label_data_sample_prob * unlabel_ratio
data_loss = (lab_loss * real_lab_bsz + unl_loss * real_unl_bsz) / real_lab_bsz
```

This formulation ensures that:
- Labeled loss is always present (weight = 1.0 when normalized)
- Unlabeled loss is weighted by the `unlabel_ratio` parameter
- The `label_data_sample_prob` parameter allows masking partial labeled data on TPU when batch size is constrained

**Sources:** [main.py:478-557](), [main.py:300-304]()

---

## Teacher-Student Model Integration

The training engine supports two modes for obtaining pseudo-labels: on-the-fly teacher inference and pre-computed predictions stored in TFRecords.

### Teacher Model Inference Flow

```mermaid
graph TB
    TEACHER_FLAG{FLAGS.teacher_<br/>model_name?} -->|Set| TEACHER_MODE["Teacher inference mode"]
    TEACHER_FLAG -->|Not set| PRECOMPUTED["Pre-computed predictions mode"]
    
    TEACHER_MODE --> TEACHER_IMAGE["features['teacher_image']<br/>[main.py:427]"]
    TEACHER_IMAGE --> TEACHER_PREPROC["preprocess_image(teacher_image)<br/>[main.py:427]"]
    
    TEACHER_PREPROC --> TEACHER_BUILD["build_model(<br/>  scope='teacher_model',<br/>  model_name=FLAGS.teacher_model_name,<br/>  model_is_training=False,<br/>  is_teacher=True<br/>)<br/>[main.py:430-442]"]
    
    TEACHER_BUILD --> TEACHER_LOGITS["teacher_logits<br/>tf.stop_gradient()[main.py:443]"]
    
    TEACHER_LOGITS --> TEMP_CHECK{teacher_softmax_temp}
    TEMP_CHECK -->|"!= -1"| SOFT_PROB["teacher_prob = softmax(logits / temp)<br/>[main.py:444-446]"]
    TEMP_CHECK -->|"== -1"| HARD_PRED["teacher_one_hot_pred = argmax(logits)<br/>[main.py:448-449]"]
    
    SOFT_PROB --> UNL_SPLIT["Use teacher_prob[lab_bsz:]<br/>for unlabeled loss<br/>[main.py:533]"]
    HARD_PRED --> UNL_SPLIT_HARD["Use teacher_one_hot_pred[lab_bsz:]<br/>for unlabeled loss<br/>[main.py:521-522]"]
    
    PRECOMPUTED --> STORED_PROBS["features['unl_probs']<br/>from TFRecord<br/>[main.py:362]"]
    STORED_PROBS --> SCALE_PROB["Scale with temperature<br/>scaled_prob = pow(probs, 1/temp)<br/>[main.py:535-538]"]
```

### Variable Scope Isolation

The teacher model is constructed in a separate variable scope to prevent its parameters from being updated during student training:

```
Variable Hierarchy:
├── efficientnet-b0/              # Student model
│   ├── stem/
│   ├── blocks_0/
│   └── ...
└── teacher_model/efficientnet-b0/ # Teacher model (frozen)
    ├── stem/
    ├── blocks_0/
    └── ...
```

The training operation explicitly excludes teacher variables: [main.py:597-604]()

**Key Implementation Details:**

| Aspect | Code Reference | Description |
|--------|---------------|-------------|
| Teacher variable scope | [main.py:431]() | `scope='teacher_model'` isolates teacher parameters |
| Gradient stopping | [main.py:443]() | `tf.stop_gradient()` prevents backprop through teacher |
| Variable filtering | [main.py:600-602]() | Training only updates variables without `'teacher_model'` in name |
| Weight initialization | [utils.py:363-390]() | `init_from_ckpt()` loads teacher checkpoint with scope mapping |

**Sources:** [main.py:426-450](), [main.py:597-604](), [utils.py:363-390]()

---

## TPUEstimator Configuration and Initialization

The training engine creates a TPUEstimator with task-specific configurations that enable distributed training on Cloud TPUs.

### TPUEstimator Setup Pipeline

```mermaid
graph TB
    MAIN_SETUP["Main function setup<br/>[main.py:679-710]"] --> TASK_CONFIG["Task-specific configuration<br/>[main.py:680-710]"]
    
    TASK_CONFIG --> SET_SVHN{task_name == 'svhn'?}
    SET_SVHN -->|Yes| SVHN_FLAGS["FLAGS.input_image_size = 32<br/>FLAGS.small_image_model = True<br/>FLAGS.num_label_classes = 10<br/>[main.py:680-683]"]
    SET_SVHN -->|No| IMAGENET_FLAGS["Use task_info defaults<br/>[main.py:684-689]"]
    
    SVHN_FLAGS --> TRAIN_RATIO["Apply train_ratio scaling<br/>[main.py:705-709]"]
    IMAGENET_FLAGS --> TRAIN_RATIO
    
    TRAIN_RATIO --> TPU_RESOLVER{use_tpu?}
    TPU_RESOLVER -->|Yes| CREATE_RESOLVER["TPUClusterResolver<br/>[main.py:712-716]"]
    TPU_RESOLVER -->|No| NO_RESOLVER["tpu_cluster_resolver = None<br/>[main.py:717]"]
    
    CREATE_RESOLVER --> TPU_CONFIG["TPUConfig<br/>[main.py:719-730]"]
    NO_RESOLVER --> TPU_CONFIG
    
    TPU_CONFIG --> CONFIG_ITEMS["iterations_per_loop<br/>num_shards<br/>per_host_input_for_training"]
    
    CONFIG_ITEMS --> RUN_CONFIG["RunConfig<br/>[main.py:731-742]"]
    
    RUN_CONFIG --> RUN_CONFIG_ITEMS["cluster=tpu_cluster_resolver<br/>model_dir<br/>save_checkpoints_steps<br/>keep_checkpoint_max<br/>session_config"]
    
    RUN_CONFIG_ITEMS --> PARAMS["params dict<br/>[main.py:744-746]"]
    PARAMS --> PARAMS_ITEMS["steps_per_epoch<br/>use_bfloat16"]
    
    PARAMS_ITEMS --> EST_CREATE["TPUEstimator<br/>[main.py:747-754]"]
    
    EST_CREATE --> EST_ARGS["use_tpu<br/>model_fn<br/>config<br/>train_batch_size<br/>eval_batch_size<br/>params"]
```

### Critical Configuration Parameters

**TPUConfig Settings** ([main.py:719-730]()):
- `iterations_per_loop`: Number of training steps executed on TPU before returning to CPU (default 1000)
- `num_shards`: Number of TPU cores to use (from `FLAGS.num_tpu_cores`)
- `per_host_input_for_training`: Set to `PER_HOST_V2` for efficient data distribution

**RunConfig Settings** ([main.py:731-742]()):
- `save_checkpoints_steps`: Checkpoint frequency (max of flag value and `iterations_per_loop`)
- `keep_checkpoint_max`: Maximum number of checkpoints to retain (default 5)
- `session_config`: Disables TensorFlow meta-optimizer for TPU compatibility

**Params Dictionary** ([main.py:744-746]()):
```python
params = dict(
    steps_per_epoch=steps_per_epoch,  # Computed from num_train_images / batch_size
    use_bfloat16=FLAGS.use_bfloat16   # Enable bfloat16 precision
)
```

**Sources:** [main.py:679-754]()

---

## Model Building and Variable Management

The `build_model` inner function within `model_fn` handles EfficientNet construction with support for student and teacher models in separate variable scopes.

### Build Model Function Signature

```mermaid
graph LR
    ARGS["build_model arguments"] --> SCOPE["scope=None"]
    ARGS --> REUSE["reuse=tf.AUTO_REUSE"]
    ARGS --> MODEL_NAME["model_name=None"]
    ARGS --> IS_TRAINING["model_is_training=None"]
    ARGS --> INPUT_IMG["input_image=None"]
    ARGS --> ADV_BN["use_adv_bn=False"]
    ARGS --> IS_TEACHER["is_teacher=False"]
    
    SCOPE --> DEFAULTS["Default values"]
    MODEL_NAME --> DEFAULTS
    IS_TRAINING --> DEFAULTS
    INPUT_IMG --> DEFAULTS
    
    DEFAULTS --> NORMALIZE["normalize_image(input_image)<br/>[main.py:397]"]
    NORMALIZE --> VAR_SCOPE["tf.variable_scope(scope + model_name)<br/>[main.py:405]"]
    VAR_SCOPE --> BUILD_EFFNET["efficientnet_builder.build_model()<br/>[main.py:407-414]"]
    BUILD_EFFNET --> RETURN["Return logits"]
```

### Variable Scope Strategy

The training engine uses TensorFlow variable scopes to organize model parameters:

**Student Model Variables:**
```
efficientnet-b0/
  stem/conv2d/kernel
  stem/tpu_batch_normalization/...
  blocks_0/_project_conv/kernel
  ...
```

**Teacher Model Variables:**
```
teacher_model/efficientnet-b0/
  stem/conv2d/kernel
  stem/tpu_batch_normalization/...
  blocks_0/_project_conv/kernel
  ...
```

This scoping enables:
1. Independent initialization from different checkpoints
2. Selective training (student only, teacher frozen)
3. Separate batch normalization statistics tracking
4. Clear visualization in TensorBoard

**Bfloat16 Precision Handling** ([main.py:419-423]()):

When `use_bfloat16=True`, the model is built within a `tf.tpu.bfloat16_scope()` and cast back to float32 for loss computation. This reduces memory usage and increases training speed on TPUs while maintaining numerical stability.

**Sources:** [main.py:390-424]()

---

## Training Operation and Optimization

The training operation integrates learning rate scheduling, optimizer construction, and exponential moving average (EMA) for model parameter smoothing.

### Training Operation Construction Flow

```mermaid
graph TD
    IS_TRAINING{is_training?} -->|True| EPOCH_CALC["Calculate current_epoch<br/>[main.py:564-565]"]
    IS_TRAINING -->|False| NO_TRAIN["train_op = None<br/>Load EMA for eval<br/>[main.py:616-619]"]
    
    EPOCH_CALC --> SCALE_LR["Compute scaled_lr<br/>base_lr * (batch_size / 256)<br/>[main.py:566-568]"]
    
    SCALE_LR --> DECAY_CHECK{final_base_lr?}
    DECAY_CHECK -->|Set| COMPUTE_DECAY["Compute decay_epochs<br/>from final_base_lr<br/>[main.py:569-576]"]
    DECAY_CHECK -->|Not set| DEFAULT_DECAY["decay_epochs = 2.4 * train_ratio<br/>[main.py:577]"]
    
    COMPUTE_DECAY --> BUILD_LR["utils.build_learning_rate<br/>[main.py:578-584]"]
    DEFAULT_DECAY --> BUILD_LR
    
    BUILD_LR --> BUILD_OPT["utils.build_optimizer(learning_rate)<br/>[main.py:587]"]
    
    BUILD_OPT --> TPU_CHECK{use_tpu?}
    TPU_CHECK -->|Yes| CROSS_SHARD["tf.tpu.CrossShardOptimizer<br/>[main.py:588-592]"]
    TPU_CHECK -->|No| REGULAR_OPT["Regular optimizer"]
    
    CROSS_SHARD --> UPDATE_OPS["Get UPDATE_OPS collection<br/>(batch norm updates)<br/>[main.py:596]"]
    REGULAR_OPT --> UPDATE_OPS
    
    UPDATE_OPS --> FILTER_VARS["Filter trainable variables<br/>Exclude 'teacher_model'<br/>[main.py:597-602]"]
    
    FILTER_VARS --> MINIMIZE["optimizer.minimize(loss, global_step)<br/>[main.py:603-604]"]
    
    MINIMIZE --> EMA_CHECK{moving_average_decay > 0?}
    EMA_CHECK -->|Yes| APPLY_EMA["ema.apply(ema_vars)<br/>[main.py:606-608]"]
    EMA_CHECK -->|No| FINAL_TRAIN_OP["train_op"]
    
    APPLY_EMA --> FINAL_TRAIN_OP
```

### Learning Rate Schedule Details

The learning rate is built using `utils.build_learning_rate()` with exponential decay:

**Configuration:**
- **Base learning rate**: Scaled by `(train_batch_size / 256)` for batch size adjustment
- **Decay type**: Exponential with decay factor 0.97 (default)
- **Decay epochs**: Either computed from `final_base_lr` or set to `2.4 * train_ratio`
- **Warmup**: 5 epochs linear warmup from 0 to scaled learning rate
- **Start offset**: Can skip initial steps using `train_last_step_num` for fine-tuning

**Exponential Moving Average (EMA):**

When `moving_average_decay > 0` (default 0.9999):
1. **Training**: EMA shadow variables are updated after each training step ([main.py:606-608]())
2. **Evaluation**: EMA variables are restored for inference ([main.py:618-619]())
3. **Prediction**: EMA variables are used for final predictions ([main.py:452-469]())

This provides more stable predictions by smoothing parameter updates over time.

**Sources:** [main.py:562-608](), [utils.py:39-74](), [utils.py:77-97]()

---

## Evaluation and Prediction Modes

The training engine implements separate code paths for model evaluation and distributed prediction generation.

### Evaluation Mode Implementation

**Metric Function** ([main.py:626-656]()):

The evaluation mode uses a separate `metric_fn` that computes:
- Top-1 accuracy: `tf.metrics.accuracy(labels, predictions)`
- Top-5 accuracy: `tf.metrics.mean(tf.nn.in_top_k(logits, labels, 5))`

This function executes on CPU and receives tensors from the TPU via the `eval_metrics` tuple.

**Multiple Subset Evaluation** ([main.py:788-805]()):

```python
for subset in ['dev', 'test']:
    input_fn_mapping[subset] = data_input.DataInput(
        is_training=False,
        subset=subset).input_fn
    eval_results = est.evaluate(
        input_fn=input_fn_mapping[subset],
        steps=num_images // FLAGS.eval_batch_size)
```

This allows evaluation on both development and test sets in a single run.

### Prediction Mode

**Delegation to predict_label Module** ([main.py:806-807]()):

```python
elif FLAGS.mode == 'predict':
    predict_label.run_prediction(est)
```

The prediction mode delegates to `predict_label.run_prediction()`, which:
1. Loads unlabeled data in shards
2. Generates predictions using the trained model
3. Writes predictions to TFRecord files with probabilities and classes
4. Supports distributed execution across multiple workers

**Prediction Output Format:**

Each prediction record contains:
- `classes`: Integer class prediction (argmax of logits)
- `probabilities`: Float array of softmax probabilities for all classes

**Sources:** [main.py:451-470](), [main.py:622-658](), [main.py:787-807]()

---

## Command-Line Flag Organization

The training engine defines over 50 command-line flags organized into functional categories.

### Core Flag Categories

| Category | Key Flags | Description |
|----------|-----------|-------------|
| **Task Config** | `task_name`, `label_data_dir`, `model_dir` | Dataset and output directory settings |
| **Model Selection** | `model_name`, `teacher_model_name`, `teacher_model_path` | EfficientNet variant and teacher model |
| **Training Control** | `train_steps`, `train_batch_size`, `train_ratio` | Training duration and batch configuration |
| **TPU Settings** | `use_tpu`, `tpu`, `num_tpu_cores`, `transpose_input` | TPU-specific optimization flags |
| **Optimization** | `base_learning_rate`, `weight_decay`, `moving_average_decay` | Optimizer and regularization parameters |
| **Augmentation** | `augment_name`, `randaug_mag`, `randaug_layer`, `cutout_op` | Data augmentation configuration |
| **Unlabeled Data** | `unlabel_data_dir`, `unlabel_ratio`, `teacher_softmax_temp` | Pseudo-label training settings |
| **Regularization** | `dropout_rate`, `stochastic_depth_rate`, `label_smoothing` | Model regularization techniques |

### Critical Flags for Noisy Student Training

**Unlabeled Data Integration:**
- `unlabel_ratio` ([main.py:217-219]()): Ratio of unlabeled to labeled batch size (e.g., 3.0 means 3× more unlabeled samples)
- `teacher_softmax_temp` ([main.py:222-224]()): Temperature for softening teacher predictions (-1 for hard labels)
- `unlabel_data_dir` ([main.py:214-215]()): Path to unlabeled TFRecords with optional pre-computed predictions

**Model Initialization:**
- `init_model` ([main.py:58-60]()): Whether to initialize student from checkpoint
- `init_model_path` ([main.py:62-64]()): Path to student initialization checkpoint
- `teacher_model_name` ([main.py:231-233]()): Teacher model variant (enables on-the-fly inference)
- `teacher_model_path` ([main.py:235-237]()): Path to teacher checkpoint

**Training Schedule:**
- `train_ratio` ([main.py:83-86]()): Multiplier for train_steps and decay_epochs (for longer training)
- `train_last_step_num` ([main.py:226-229]()): Fine-tuning support (train only last N steps)
- `final_base_lr` ([main.py:284-285]()): Final learning rate for custom decay schedule

**Sources:** [main.py:40-292]()

---

## Scaffold Function and Checkpoint Management

The training engine uses TensorFlow's scaffold mechanism for custom checkpoint initialization and saving.

### Scaffold Function for Checkpoint Restoration

```mermaid
graph TB
    SCAFFOLD_FN["_scaffold_fn(restore_vars_dict)<br/>[main.py:294-297]"] --> SAVER["tf.train.Saver<br/>max_to_keep=FLAGS.keep_checkpoint_max"]
    
    SAVER --> SCAFFOLD_OBJ["tf.train.Scaffold(saver=saver)"]
    
    INIT_CHECK{Teacher or<br/>init_model?} -->|Yes| BUILD_SCAFFOLD["utils.init_from_ckpt(scaffold_fn)<br/>[main.py:613-614]"]
    INIT_CHECK -->|No| NO_SCAFFOLD["scaffold_fn = None"]
    
    BUILD_SCAFFOLD --> ASSIGNMENT_MAP["get_assignment_map_from_checkpoint<br/>[utils.py:292-324]"]
    
    ASSIGNMENT_MAP --> MAP_LOGIC["Variable name mapping<br/>Graph name → Checkpoint name"]
    MAP_LOGIC --> EMA_SUFFIX["Add '/ExponentialMovingAverage'<br/>suffix for non-optimizer vars<br/>[utils.py:305-306]"]
    
    EMA_SUFFIX --> TEACHER_PREFIX{only_teacher_model?}
    TEACHER_PREFIX -->|Yes| STRIP_PREFIX["Strip 'teacher_model/' prefix<br/>[utils.py:302-304]"]
    TEACHER_PREFIX -->|No| KEEP_NAME["Use graph variable name"]
    
    STRIP_PREFIX --> INIT_CKPT["tf.train.init_from_checkpoint<br/>[utils.py:376-380]"]
    KEEP_NAME --> INIT_CKPT
```

### Checkpoint Initialization Patterns

**Student Initialization** (`init_model=True`):
- Loads weights from `init_model_path` into student model variables
- Restores EMA versions of parameters for better initialization
- Used when continuing from a previous student training run

**Teacher Initialization** (`teacher_model_name` set):
- Loads teacher weights into `teacher_model/` scope
- Strips the scope prefix when mapping to checkpoint names
- Freezes teacher variables during training

**Variable Name Mapping Example:**

| Graph Variable | Checkpoint Name |
|----------------|----------------|
| `efficientnet-b0/stem/conv2d/kernel:0` | `efficientnet-b0/stem/conv2d/kernel/ExponentialMovingAverage` |
| `teacher_model/efficientnet-b0/stem/conv2d/kernel:0` | `efficientnet-b0/stem/conv2d/kernel/ExponentialMovingAverage` |

The EMA suffix is appended because checkpoints typically store the smoothed versions of parameters, which provide better performance than the raw training values.

**Sources:** [main.py:294-297](), [main.py:610-614](), [utils.py:292-324](), [utils.py:363-390]()

---

## Host Call for Training Metrics

The training engine implements a host call mechanism to stream training metrics to TensorBoard summaries without blocking TPU computation.

### Host Call Construction

```mermaid
graph LR
    METRIC_DICT["metric_dict<br/>[main.py:369]"] --> ADD_METRICS["Populate metrics<br/>lab/acc, lab/loss<br/>unl/acc, train/lr, etc.<br/>[main.py:483-586]"]
    
    ADD_METRICS --> HOST_CHECK{skip_host_call?}
    HOST_CHECK -->|False| CONSTRUCT["utils.construct_scalar_host_call<br/>[main.py:611]"]
    HOST_CHECK -->|True| NO_HOST["host_call = None"]
    
    CONSTRUCT --> HOST_FN["host_call_fn(gs, *args)<br/>[utils.py:332-345]"]
    
    HOST_FN --> FILE_WRITER["tf2.summary.create_file_writer<br/>max_queue=iterations_per_loop<br/>[utils.py:338-339]"]
    
    FILE_WRITER --> RECORD_IF["tf2.summary.record_if<br/>gs % iterations_per_loop == 0<br/>[utils.py:340]"]
    
    RECORD_IF --> WRITE_SCALARS["tf2.summary.scalar<br/>for each metric<br/>[utils.py:341-344]"]
    
    WRITE_SCALARS --> RETURN_TUPLE["Return (host_call_fn, tensors)"]
```

### Tracked Metrics

**Labeled Data Metrics:**
- `lab/acc`: Training accuracy on labeled samples
- `lab/loss`: Cross-entropy loss on labeled samples
- `lab/pred_prob`: Average max probability of labeled predictions

**Unlabeled Data Metrics** (when `unlabel_ratio > 0`):
- `unl/acc_to_dump`: Accuracy on unlabeled samples (for diagnostics)
- `unl/pred_prob`: Average max probability of unlabeled predictions
- `unl/target_prob`: Average max probability of teacher predictions
- `ext/loss`: Pseudo-label loss on unlabeled samples

**Training Metrics:**
- `train/data_loss`: Combined data loss before regularization
- `train/loss`: Total loss including weight decay
- `train/lr`: Current learning rate
- `train/epoch`: Current training epoch

The host call executes on CPU in parallel with TPU training, flushing summaries to disk every `iterations_per_loop` steps to minimize overhead.

**Sources:** [main.py:559-611](), [utils.py:327-350]()

---

## Cross-Entropy Loss Implementation

The training engine implements a custom cross-entropy function for soft label training with pseudo-labeled data.

### Cross-Entropy Function

```python
def cross_entropy(target_prob, logits, return_mean=False):
    ce_loss = tf.reduce_sum(target_prob * (-tf.nn.log_softmax(logits)), -1)
    if return_mean:
        ce_loss = tf.reduce_mean(ce_loss, 0)
    return ce_loss
```

**Purpose:** This function computes cross-entropy when targets are probability distributions (soft labels) rather than one-hot vectors.

**Computation:**
1. Compute log-softmax of logits: `log_softmax(logits)`
2. Element-wise multiply with target probabilities: `target_prob * (-log_softmax(logits))`
3. Sum across classes: `reduce_sum(..., -1)` produces per-sample loss
4. Optionally average across batch: `reduce_mean(...)` for scalar loss

**Usage in Training:**
- Called when `teacher_softmax_temp != -1` (soft labels mode)
- Target probabilities come from teacher model or pre-computed predictions scaled by temperature
- Allows the student to learn from the full distribution predicted by the teacher, not just the argmax

**Comparison with TensorFlow's Built-in:**

| Aspect | `cross_entropy()` | `tf.losses.softmax_cross_entropy()` |
|--------|-------------------|-------------------------------------|
| Target format | Probability distribution | One-hot encoding |
| Label smoothing | Not supported | Built-in support |
| Usage | Soft pseudo-labels | Hard labels with smoothing |

**Sources:** [main.py:300-304](), [main.py:541]()

---

# Page: Utilities Module

# Utilities Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.py](main.py)
- [utils.py](utils.py)

</details>



## Purpose and Scope

The `utils.py` module provides shared utility functions and classes that support the core training infrastructure. This includes learning rate scheduling, optimizer configuration, TPU-specific optimizations (particularly cross-replica batch normalization), checkpoint management, regularization techniques, and data format helpers.

For training orchestration that uses these utilities, see [Training Engine (main.py)](#6.1). For data preprocessing that uses some of these utilities, see [Data Input Pipeline](#6.3).

**Sources:** [utils.py:1-481]()

---

## Module Architecture

The utilities module is organized into several functional areas that support different aspects of the training pipeline:

### Utility Function Organization

```mermaid
graph TB
    subgraph "Training Configuration"
        BUILD_LR["build_learning_rate()"]
        BUILD_OPT["build_optimizer()"]
    end
    
    subgraph "TPU Optimizations"
        TPU_BN["TpuBatchNormalization"]
        CROSS_REPLICA["_cross_replica_average()"]
        MOMENTS["_moments()"]
    end
    
    subgraph "Regularization"
        STOCH_DEPTH["stochastic_depth()"]
    end
    
    subgraph "Checkpoint Management"
        INIT_CKPT["init_from_ckpt()"]
        GET_ASSIGN["get_assignment_map_from_checkpoint()"]
        ARCHIVE["archive_ckpt()"]
        GET_VARS["get_all_variable()"]
    end
    
    subgraph "TensorBoard"
        HOST_CALL["construct_scalar_host_call()"]
    end
    
    subgraph "Data Utilities"
        INT64["int64_feature()"]
        FLOAT["float_feature()"]
        BYTES["bytes_feature()"]
        IMAGE_CODER["ImageCoder"]
        PARSE["parse_tfrecord()"]
        DECODE["decode_raw_image()"]
    end
    
    subgraph "File Management"
        GET_FILE["get_filename()"]
        REASSIGN_FILE["get_reassign_filename()"]
        LABEL_DST["label_dataset()"]
    end
    
    TPU_BN --> CROSS_REPLICA
    TPU_BN --> MOMENTS
    INIT_CKPT --> GET_ASSIGN
    INIT_CKPT --> GET_VARS
```

**Diagram: Functional Organization of Utils Module**

**Sources:** [utils.py:1-481]()

---

## Learning Rate Scheduling

The `build_learning_rate` function constructs learning rate schedules with multiple decay strategies and warmup support.

### Learning Rate Configuration

| Parameter | Type | Description |
|-----------|------|-------------|
| `initial_lr` | float | Base learning rate before scaling |
| `global_step` | Tensor | Current training step |
| `steps_per_epoch` | int | Steps in one epoch (required for exponential) |
| `lr_decay_type` | str | One of: 'exponential', 'cosine', 'constant' |
| `decay_factor` | float | Multiplicative factor for exponential decay (default: 0.97) |
| `decay_epochs` | float | Epochs between decay steps (default: 2.4) |
| `total_steps` | int | Total training steps (required for cosine) |
| `warmup_epochs` | int | Linear warmup duration (default: 5) |
| `start_from_step` | int | Offset for fine-tuning scenarios |

**Sources:** [utils.py:39-74]()

### Learning Rate Schedule Types

```mermaid
graph TD
    BUILD_LR["build_learning_rate()"]
    
    BUILD_LR --> WARMUP_CHECK{"warmup_epochs > 0?"}
    
    WARMUP_CHECK -->|"Yes"| STEP_CHECK{"global_step < warmup_steps?"}
    WARMUP_CHECK -->|"No"| DECAY_TYPE{"lr_decay_type"}
    
    STEP_CHECK -->|"Yes"| WARMUP_LR["Linear Warmup<br/>lr = initial_lr * (step / warmup_steps)"]
    STEP_CHECK -->|"No"| DECAY_TYPE
    
    DECAY_TYPE -->|"exponential"| EXP_DECAY["Exponential Decay<br/>tf.train.exponential_decay<br/>decay_steps = steps_per_epoch * decay_epochs<br/>factor = 0.97"]
    DECAY_TYPE -->|"cosine"| COS_DECAY["Cosine Annealing<br/>0.5 * initial_lr * (1 + cos(π * step / total_steps))"]
    DECAY_TYPE -->|"constant"| CONST["Constant<br/>lr = initial_lr"]
    
    WARMUP_LR --> FINAL_LR["Final Learning Rate"]
    EXP_DECAY --> FINAL_LR
    COS_DECAY --> FINAL_LR
    CONST --> FINAL_LR
```

**Diagram: Learning Rate Schedule Decision Flow**

**Sources:** [utils.py:39-74]()

### Usage in Training

The learning rate is constructed in `main.py` with scaling based on batch size:

```python
# Scaled learning rate based on batch size
scaled_lr = FLAGS.base_learning_rate * (real_train_batch_size / 256.0)

learning_rate = utils.build_learning_rate(
    scaled_lr, global_step,
    params['steps_per_epoch'],
    decay_epochs=decay_epochs,
    start_from_step=FLAGS.train_steps - FLAGS.train_last_step_num,
    warmup_epochs=5,
)
```

**Sources:** [main.py:568-584](), [utils.py:39-74]()

---

## Optimizer Configuration

The `build_optimizer` function provides three optimizer types commonly used in image classification.

### Optimizer Types

| Optimizer | Class | Key Parameters |
|-----------|-------|----------------|
| `sgd` | `tf.train.GradientDescentOptimizer` | `learning_rate` |
| `momentum` | `tf.train.MomentumOptimizer` | `learning_rate`, `momentum=0.9` |
| `rmsprop` | `tf.train.RMSPropOptimizer` | `learning_rate`, `decay=0.9`, `momentum=0.9`, `epsilon=0.001` |

**Sources:** [utils.py:77-97]()

### Optimizer Construction Flow

```mermaid
graph LR
    BUILD_OPT["build_optimizer(learning_rate)"]
    
    BUILD_OPT --> OPT_TYPE{"optimizer_name"}
    
    OPT_TYPE -->|"'sgd'"| SGD["tf.train.GradientDescentOptimizer<br/>Simple gradient descent"]
    OPT_TYPE -->|"'momentum'"| MOM["tf.train.MomentumOptimizer<br/>momentum=0.9<br/>Accelerated gradients"]
    OPT_TYPE -->|"'rmsprop'"| RMS["tf.train.RMSPropOptimizer<br/>decay=0.9, momentum=0.9, epsilon=0.001<br/>Adaptive learning rates"]
    
    SGD --> TPU_WRAP{"FLAGS.use_tpu?"}
    MOM --> TPU_WRAP
    RMS --> TPU_WRAP
    
    TPU_WRAP -->|"Yes"| CROSS_SHARD["tf.tpu.CrossShardOptimizer<br/>Synchronizes across TPU cores"]
    TPU_WRAP -->|"No"| OPTIMIZER["Final Optimizer"]
    CROSS_SHARD --> OPTIMIZER
```

**Diagram: Optimizer Construction and TPU Wrapping**

**Sources:** [utils.py:77-97](), [main.py:587-592]()

---

## TPU Batch Normalization

The `TpuBatchNormalization` class extends `tf.layers.BatchNormalization` to provide cross-replica batch normalization for TPU training. This is critical for maintaining stable training when batch size per core is small.

### TpuBatchNormalization Architecture

```mermaid
graph TB
    TPU_BN["TpuBatchNormalization"]
    BASE_BN["tf.layers.BatchNormalization"]
    
    TPU_BN -->|"extends"| BASE_BN
    
    TPU_BN --> MOMENTS["_moments(inputs, reduction_axes, keep_dims)"]
    TPU_BN --> CROSS_REP["_cross_replica_average(t, num_shards_per_group)"]
    
    MOMENTS --> LOCAL["Compute Local Statistics<br/>shard_mean, shard_variance<br/>(per TPU core)"]
    
    LOCAL --> GROUP_CHECK{"num_shards_per_group > 1?"}
    
    GROUP_CHECK -->|"Yes"| CROSS_REP_MEAN["Cross-Replica Mean<br/>group_mean = Σ(shard_mean) / N"]
    GROUP_CHECK -->|"No"| RETURN_LOCAL["Return shard_mean, shard_variance"]
    
    CROSS_REP_MEAN --> VARIANCE_CALC["Variance from E[X²] - E[X]²<br/>group_mean_of_square = avg(shard_variance + shard_mean²)<br/>group_variance = group_mean_of_square - group_mean²"]
    
    VARIANCE_CALC --> RETURN_GROUP["Return group_mean, group_variance"]
    
    CROSS_REP --> TFU_CROSS["tf.tpu.cross_replica_sum(t, group_assignment)"]
    TFU_CROSS --> DIVIDE["Divide by num_shards_per_group"]
```

**Diagram: TPU Batch Normalization Cross-Replica Averaging**

**Sources:** [utils.py:100-154]()

### Group-Based Normalization Strategy

The number of shards per group is determined adaptively:

| Configuration | `num_shards_per_group` | Behavior |
|---------------|------------------------|----------|
| `FLAGS.num_shards_per_group != -1` | Use flag value | Manual override |
| `num_shards <= 8` | 1 | Skip cross-replica (small TPU pods) |
| `num_shards > 8` | `max(8, num_shards // 8)` | Automatic grouping for large pods |

**Example:** For a 64-core TPU pod, `num_shards_per_group = max(8, 64 // 8) = 8`, meaning batch statistics are averaged across 8 cores, creating 8 independent normalization groups.

**Sources:** [utils.py:133-142]()

### Mathematical Formulation

The cross-replica variance calculation uses the identity `Var[X] = E[X²] - E[X]²`:

1. Each shard computes local mean `μ_s` and variance `σ²_s`
2. Compute `E[X²]_s = σ²_s + μ²_s` for each shard
3. Average across replicas: `μ_group = avg(μ_s)`, `E[X²]_group = avg(E[X²]_s)`
4. Final variance: `σ²_group = E[X²]_group - μ²_group`

**Sources:** [utils.py:144-152]()

---

## Regularization Utilities

### Stochastic Depth

The `stochastic_depth` function implements the DropConnect/Drop Path regularization technique, where entire residual blocks are randomly dropped during training.

```mermaid
graph LR
    INPUT["inputs"]
    IS_TRAIN{"is_training?"}
    
    INPUT --> IS_TRAIN
    
    IS_TRAIN -->|"False"| PASS_THROUGH["Return inputs unchanged<br/>(no dropout during inference)"]
    IS_TRAIN -->|"True"| COMPUTE_KEEP["keep_prob = 1.0 - stochastic_depth_rate"]
    
    COMPUTE_KEEP --> RANDOM["Generate random tensor<br/>random_tensor = keep_prob + uniform([batch_size, 1, 1, 1])"]
    
    RANDOM --> BINARY["binary_tensor = floor(random_tensor)<br/>(0 or 1 for each batch element)"]
    
    BINARY --> SCALE["output = (inputs / keep_prob) * binary_tensor<br/>Scale up kept values to maintain expected value"]
```

**Diagram: Stochastic Depth Application**

**Sources:** [utils.py:157-172]()

**Key Properties:**
- Applied per-sample (different samples in batch drop different blocks)
- Scaling by `1 / keep_prob` maintains expected value during training
- Only active during training (`is_training=True`)

---

## Checkpoint Management

The checkpoint management system handles initializing models from pre-trained weights, including the teacher-student paradigm and exponential moving averages (EMA).

### Checkpoint Initialization Flow

```mermaid
graph TB
    INIT_CKPT["init_from_ckpt(scaffold_fn)"]
    
    INIT_CKPT --> GET_VARS["get_all_variable()<br/>Collect trainable + moving_mean/variance + moving_vars"]
    
    GET_VARS --> CHECK_TYPE{"Teacher or Student?"}
    
    CHECK_TYPE -->|"Teacher Model"| TEACHER_PATH["init_ckpt = FLAGS.teacher_model_path<br/>only_teacher_model = True"]
    CHECK_TYPE -->|"Student Init"| STUDENT_PATH["init_ckpt = FLAGS.init_model_path<br/>only_teacher_model = False"]
    
    TEACHER_PATH --> GET_ASSIGN["get_assignment_map_from_checkpoint()"]
    STUDENT_PATH --> GET_ASSIGN
    
    GET_ASSIGN --> MAP_VARS["Map Variables<br/>Graph var → Checkpoint var"]
    
    MAP_VARS --> TEACHER_FILTER{"only_teacher_model?"}
    
    TEACHER_FILTER -->|"Yes"| STRIP_PREFIX["Strip 'teacher_model/' prefix<br/>Only initialize teacher variables"]
    TEACHER_FILTER -->|"No"| ADD_EMA["Add '/ExponentialMovingAverage' suffix<br/>Load EMA weights for all vars"]
    
    STRIP_PREFIX --> VERIFY["Verify all checkpoint vars exist"]
    ADD_EMA --> VERIFY
    
    VERIFY --> TPU_CHECK{"FLAGS.use_tpu?"}
    
    TPU_CHECK -->|"Yes"| TPU_SCAFFOLD["Create TPU scaffold function<br/>tf.train.init_from_checkpoint() in tpu_scaffold()"]
    TPU_CHECK -->|"No"| CPU_INIT["tf.train.init_from_checkpoint()<br/>Initialize immediately"]
    
    TPU_SCAFFOLD --> RETURN["Return scaffold_fn"]
    CPU_INIT --> RETURN
```

**Diagram: Checkpoint Initialization Process**

**Sources:** [utils.py:363-389](), [utils.py:292-324]()

### Variable Naming Convention

The checkpoint system expects exponential moving average variables:

| Graph Variable | Checkpoint Variable |
|----------------|---------------------|
| `efficientnet-b0/stem/conv2d/kernel:0` | `efficientnet-b0/stem/conv2d/kernel/ExponentialMovingAverage` |
| `teacher_model/efficientnet-b1/block1a/conv2d/kernel:0` | `efficientnet-b1/block1a/conv2d/kernel/ExponentialMovingAverage` |

Variables containing `RMSProp` or `ExponentialMovingAverage` in their graph names skip the suffix addition.

**Sources:** [utils.py:305-308]()

### Variable Collection

The `get_all_variable` function collects variables that should be saved/restored:

```python
var_list = tf.trainable_variables() + tf.get_collection('moving_vars')
for v in tf.global_variables():
    # Include batch norm moving statistics
    if 'moving_mean' in v.name or 'moving_variance' in v.name:
        var_list.append(v)
```

**Sources:** [utils.py:352-360]()

### Checkpoint Archiving

The `archive_ckpt` function saves checkpoints when a new best metric is achieved:

```mermaid
graph LR
    ARCHIVE["archive_ckpt(ckpt_eval, ckpt_objective, ckpt_path)"]
    
    ARCHIVE --> READ_BEST["Read saved_objective from<br/>best_objective.txt"]
    
    READ_BEST --> COMPARE{"ckpt_objective ><br/>saved_objective?"}
    
    COMPARE -->|"Worse"| SKIP["Return False<br/>(skip archiving)"]
    COMPARE -->|"Better"| CLEAR["Delete archive/ directory<br/>Clear old best checkpoint"]
    
    CLEAR --> COPY["Copy checkpoint files to<br/>archive/ subdirectory"]
    
    COPY --> WRITE_STATE["Write checkpoint state proto<br/>archive/checkpoint"]
    
    WRITE_STATE --> SAVE_METRIC["Save ckpt_eval to<br/>archive/best_eval.txt"]
    
    SAVE_METRIC --> UPDATE["Update best_objective.txt<br/>with new ckpt_objective"]
```

**Diagram: Checkpoint Archiving Flow**

**Sources:** [utils.py:175-217]()

---

## TensorBoard Integration

The `construct_scalar_host_call` function enables TensorBoard logging on TPU by creating a host call that executes on the CPU.

### Host Call Mechanism

```mermaid
graph TB
    CONSTRUCT["construct_scalar_host_call(metric_dict)"]
    
    CONSTRUCT --> EXTRACT["Extract metric names and values<br/>metric_names = list(metric_dict.keys())"]
    
    EXTRACT --> CREATE_FN["Create host_call_fn(gs, *args)"]
    
    CREATE_FN --> WRITER["tf2.summary.create_file_writer<br/>max_queue=FLAGS.iterations_per_loop"]
    
    WRITER --> CONDITION["tf2.summary.record_if<br/>gs % iterations_per_loop == 0"]
    
    CONDITION --> SCALARS["For each metric:<br/>tf2.summary.scalar(name, value, step=gs)"]
    
    SCALARS --> RESHAPE["Reshape tensors to [1]<br/>global_step_tensor = tf.reshape(gs, [1])<br/>other_tensors = [tf.reshape(metric_dict[key], [1])]"]
    
    RESHAPE --> RETURN["Return (host_call_fn, [global_step_tensor] + other_tensors)"]
```

**Diagram: TensorBoard Host Call Construction**

**Sources:** [utils.py:327-349]()

### Usage Example

In `main.py`, metrics are logged during training:

```python
metric_dict = {}
metric_dict['train/lr'] = learning_rate
metric_dict['train/epoch'] = current_epoch
metric_dict['train/data_loss'] = data_loss
metric_dict['train/loss'] = loss
metric_dict['lab/acc'] = tf.reduce_mean(lab_acc)

if not FLAGS.skip_host_call:
    host_call = utils.construct_scalar_host_call(metric_dict)
```

**Sources:** [main.py:610-611](), [utils.py:327-349]()

---

## Data Format Utilities

### TFRecord Feature Wrappers

The module provides convenience functions for creating TFRecord features:

| Function | Purpose | Return Type |
|----------|---------|-------------|
| `int64_feature(value)` | Wrap int64 values | `tf.train.Feature` with `Int64List` |
| `float_feature(value)` | Wrap float values | `tf.train.Feature` with `FloatList` |
| `bytes_feature(value)` | Wrap bytes/string values | `tf.train.Feature` with `BytesList` |

All functions accept single values or lists and handle automatic conversion.

**Sources:** [utils.py:235-253]()

### ImageCoder Class

The `ImageCoder` class provides efficient JPEG encoding/decoding using a persistent TensorFlow session:

```mermaid
graph LR
    INIT["ImageCoder.__init__()"]
    
    INIT --> SESSION["Create tf.Session()<br/>self._sess"]
    
    SESSION --> DECODE_PH["Decode placeholders:<br/>self._decode_jpeg_data = tf.placeholder(tf.string)"]
    
    DECODE_PH --> DECODE_OP["self._decode_jpeg = tf.image.decode_jpeg(..., channels=3)"]
    
    INIT --> ENCODE_PH["Encode placeholders:<br/>self._encode_jpeg_data = tf.placeholder(tf.uint8)"]
    
    ENCODE_PH --> ENCODE_OP["self._encode_jpeg = tf.image.encode_jpeg(..., quality=100)"]
    
    ENCODE_JPEG["encode_jpeg(image)"] --> RUN_SESS["self._sess.run(self._encode_jpeg,<br/>feed_dict={self._encode_jpeg_data: image})"]
```

**Diagram: ImageCoder Architecture**

**Sources:** [utils.py:256-275]()

### TFRecord Parsing

The `parse_tfrecord` function extracts the encoded image from a TFRecord:

```python
def parse_tfrecord(encoded_example):
    keys_to_features = {
        'image/encoded': tf.FixedLenFeature((), tf.string),
    }
    parsed = tf.parse_single_example(encoded_example, keys_to_features)
    return parsed
```

**Sources:** [utils.py:413-418]()

### Image Decoding

The `decode_raw_image` function handles multi-format image decoding with special handling for GIFs and grayscale:

```mermaid
graph TB
    DECODE["decode_raw_image(contents)"]
    
    DECODE --> DECODE_IMG["tf.image.decode_image(contents, channels)"]
    
    DECODE_IMG --> RANK_CHECK{"rank == 4?"}
    
    RANK_CHECK -->|"Yes (GIF)"| EXTRACT_FRAME["Extract first frame<br/>image = image[0, :]"]
    RANK_CHECK -->|"No"| CHANNEL_CHECK{"channels == 1?"}
    
    EXTRACT_FRAME --> CHANNEL_CHECK
    
    CHANNEL_CHECK -->|"Yes (Grayscale)"| TO_RGB["tf.image.grayscale_to_rgb(image)"]
    CHANNEL_CHECK -->|"No"| SET_SHAPE["image.set_shape([None, None, 3])"]
    
    TO_RGB --> SET_SHAPE
```

**Diagram: Image Decoding Logic**

**Sources:** [utils.py:421-436]()

---

## File Management

### Filename Construction

The module provides standardized filename generation for distributed processing:

#### Standard Sharding Pattern

The `get_filename` function creates filenames following the pattern `{prefix}-{shard_id:05d}-of-{num_shards:05d}`:

```python
def get_filename(data_dir, file_prefix, shard_id, num_shards):
    filename = os.path.join(
        data_dir,
        '%s-%05d-of-%05d' % (file_prefix, shard_id, num_shards))
    return filename
```

**Example:** `get_filename('/data', 'train', 42, 128)` → `/data/train-00042-of-00128`

**Sources:** [utils.py:392-397]()

#### Reassignment Pattern

The `get_reassign_filename` function adds a worker ID for multi-worker reassignment:

```python
def get_reassign_filename(data_dir, file_prefix, shard_id, num_shards, worker_id):
    filename = os.path.join(
        data_dir,
        '%s-%d-%05d-of-%05d' % (file_prefix, worker_id, shard_id, num_shards))
    return filename
```

**Example:** `get_reassign_filename('/data', 'train', 42, 128, 3)` → `/data/train-3-00042-of-00128`

**Sources:** [utils.py:439-444]()

### Label Dataset Construction

The `label_dataset` function creates a TensorFlow dataset for reading prediction files:

```mermaid
graph TB
    LABEL_DST["label_dataset(worker_id, prediction_dir, shard_id, num_shards)"]
    
    LABEL_DST --> PATTERN["Construct filename pattern:<br/>train-info-{shard_id:05d}-of-{num_shards:05d}-{worker_id:05d}"]
    
    PATTERN --> LIST_FILES["tf.data.Dataset.list_files(input_file)"]
    
    LIST_FILES --> INTERLEAVE["parallel_interleave(fetch_dataset)<br/>Read TFRecords with 8MB buffer"]
    
    INTERLEAVE --> PARSE["Parse with label_dst_parser:<br/>probabilities: [num_classes] float32<br/>classes: [] int64"]
    
    PARSE --> BATCH["map_and_batch(batch_size=1,<br/>num_parallel_batches=16)"]
    
    BATCH --> PREFETCH["prefetch(AUTOTUNE)"]
```

**Diagram: Label Dataset Pipeline**

**Sources:** [utils.py:451-480]()

---

## Integration with Training Pipeline

### Utility Usage in main.py

The following diagram shows how utilities are invoked during the training process:

```mermaid
graph TB
    MAIN_FN["model_fn in main.py"]
    
    MAIN_FN --> TRAIN_CHECK{"mode == TRAIN?"}
    
    TRAIN_CHECK -->|"Yes"| BUILD_LR["utils.build_learning_rate<br/>[main.py:578-584]"]
    
    BUILD_LR --> BUILD_OPT["utils.build_optimizer<br/>[main.py:587]"]
    
    BUILD_OPT --> TPU_WRAP{"FLAGS.use_tpu?"}
    
    TPU_WRAP -->|"Yes"| CROSS_SHARD["tf.tpu.CrossShardOptimizer<br/>[main.py:592]"]
    
    CROSS_SHARD --> TRAIN_OP["optimizer.minimize()<br/>[main.py:604]"]
    TPU_WRAP -->|"No"| TRAIN_OP
    
    TRAIN_OP --> EMA_CHECK{"has_moving_average_decay?"}
    
    EMA_CHECK -->|"Yes"| EMA_APPLY["ema.apply(ema_vars)<br/>[main.py:608]"]
    
    EMA_APPLY --> SKIP_CHECK{"FLAGS.skip_host_call?"}
    EMA_CHECK -->|"No"| SKIP_CHECK
    
    SKIP_CHECK -->|"False"| HOST_CALL["utils.construct_scalar_host_call<br/>[main.py:611]"]
    
    HOST_CALL --> CKPT_CHECK{"Teacher or init model?"}
    SKIP_CHECK -->|"True"| CKPT_CHECK
    
    CKPT_CHECK -->|"Yes"| INIT_CKPT["utils.init_from_ckpt<br/>[main.py:614]"]
    
    TRAIN_CHECK -->|"No (PREDICT)"| GET_VARS["utils.get_all_variable<br/>[main.py:455]"]
    
    GET_VARS --> EMA_RESTORE["ema.variables_to_restore<br/>[main.py:456]"]
```

**Diagram: Utility Function Call Flow in main.py**

**Sources:** [main.py:307-669](), [utils.py:1-481]()

### TPU Batch Normalization in EfficientNet

The `TpuBatchNormalization` class is instantiated in the EfficientNet model builder:

```python
# In efficientnet_builder.py or efficientnet_model.py
if FLAGS.use_tpu:
    bn = utils.TpuBatchNormalization(...)
else:
    bn = tf.layers.BatchNormalization(...)
```

This is referenced but not shown directly in the provided files, as it occurs in the model architecture modules.

**Sources:** [utils.py:100-154]()

---

## Summary

The utilities module provides critical infrastructure for:

1. **Training Configuration:** Learning rate schedules (exponential, cosine, constant) with warmup and optimizer construction (SGD, Momentum, RMSProp)
2. **TPU Optimization:** Cross-replica batch normalization with automatic grouping strategies for efficient multi-core training
3. **Regularization:** Stochastic depth implementation for layer dropout
4. **Checkpoint Management:** EMA-aware checkpoint initialization supporting teacher-student paradigms
5. **Monitoring:** TensorBoard integration via host calls for metric logging on TPU
6. **Data Utilities:** TFRecord feature wrappers, image encoding/decoding, and dataset construction
7. **File Management:** Standardized filename patterns for distributed data processing

These utilities are designed to work seamlessly with Google Cloud TPU infrastructure while maintaining CPU/GPU compatibility through feature flags.

**Sources:** [utils.py:1-481](), [main.py:1-815]()

---

# Page: Data Input Pipeline

# Data Input Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data_input.py](data_input.py)
- [main.py](main.py)

</details>



This document describes the TFRecord-based input pipeline that feeds training and evaluation data to the Noisy Student Training models. The pipeline handles both labeled and unlabeled (pseudo-labeled) data, applies augmentation, and includes TPU-specific optimizations.

For information about the preprocessing and augmentation operations applied to images, see [Preprocessing and Augmentation](#6.3). For details on how the pipeline is invoked during training, see [Training Engine](#6.1).

## Architecture Overview

The data input pipeline is organized around an abstract base class and concrete implementation:

```mermaid
graph TD
    TFExampleInput["TFExampleInput<br/>(Abstract Base Class)"]
    DataInput["DataInput<br/>(Concrete Implementation)"]
    
    TFExampleInput --> DataInput
    
    subgraph "Core Methods"
        input_fn["input_fn()<br/>Main entry point"]
        make_source_dataset["make_source_dataset()<br/>Create file dataset"]
        dataset_parser["dataset_parser()<br/>Parse labeled TFRecords"]
        unl_dst_parser["unl_dst_parser()<br/>Parse unlabeled TFRecords"]
        flatten_input["flatten_input()<br/>Combine labeled + unlabeled"]
    end
    
    DataInput --> input_fn
    input_fn --> make_source_dataset
    input_fn --> dataset_parser
    input_fn --> unl_dst_parser
    input_fn --> flatten_input
    
    subgraph "External Dependencies"
        preprocessing["preprocessing.preprocess_image()"]
        efficientnet_builder["efficientnet_builder.efficientnet_params()"]
    end
    
    dataset_parser --> preprocessing
    unl_dst_parser --> preprocessing
    dataset_parser --> efficientnet_builder
    unl_dst_parser --> efficientnet_builder
```

**Sources:** [data_input.py:34-445]()

The `TFExampleInput` class provides the abstract interface, while `DataInput` implements the full pipeline for reading ImageNet and SVHN data from TFRecord files on disk or cloud storage.

## Class Hierarchy and Initialization

### TFExampleInput Base Class

The base class defines the core interface and shared configuration:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `is_training` | bool | Controls shuffling, augmentation, and repeat behavior |
| `use_bfloat16` | bool | Enables bfloat16 precision for TPU optimization |
| `num_cores` | int | Number of parallel processing cores (default: 8) |
| `image_size` | int | Target image dimensions (224 for ImageNet, 32 for SVHN) |
| `transpose_input` | bool | Enables TPU double transpose optimization |
| `label_minus_one` | bool | Subtracts 1 from labels to convert to 0-indexed |

**Sources:** [data_input.py:34-60]()

### DataInput Concrete Implementation

The `DataInput` class adds file system handling:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `data_dir` | str | Directory containing TFRecord shards (supports semicolon-separated list) |
| `num_parallel_calls` | int | Concurrency for file reading (default: 64) |
| `cache` | bool | Enables dataset caching and repeat |
| `subset` | str | Explicit subset selection ('train', 'validation', 'test', 'dev') |

**Sources:** [data_input.py:294-347]()

## TFRecord Format and Parsing

### Labeled Data Format

The pipeline expects TFRecords with the following schema for labeled data:

```mermaid
graph LR
    TFRecord["TFRecord File"]
    
    subgraph "Required Fields"
        image_encoded["'image/encoded'<br/>tf.string<br/>JPEG bytes"]
        class_label["'image/class/label'<br/>tf.int64<br/>Class index"]
    end
    
    TFRecord --> image_encoded
    TFRecord --> class_label
    
    subgraph "Parsed Output"
        image["'image'<br/>Preprocessed tensor"]
        label["'label'<br/>tf.int32, 0-indexed"]
        teacher_image["'teacher_image'<br/>(optional)<br/>Different resolution"]
    end
    
    image_encoded --> image
    class_label --> label
    image_encoded --> teacher_image
```

**Sources:** [data_input.py:76-118]()

The `dataset_parser` method handles labeled data parsing:

1. **Parse TFExample**: Extracts `image/encoded` (JPEG bytes) and `image/class/label` (integer)
2. **Preprocess Image**: Calls `preprocessing.preprocess_image()` with augmentation settings
3. **Adjust Label**: Subtracts 1 if `label_minus_one=True` (ImageNet uses 1-1000, converted to 0-999)
4. **Teacher Image**: If `FLAGS.teacher_model_name` is set, generates a second preprocessed image at the teacher model's native resolution

**Sources:** [data_input.py:76-118]()

### Unlabeled Data Format

Unlabeled data (pseudo-labeled by teacher models) uses an extended schema:

```mermaid
graph TD
    UnlabeledTFRecord["Unlabeled TFRecord<br/>(after filtering)"]
    
    subgraph "Required Fields"
        probabilities["'probabilities'<br/>tf.float32[num_classes]<br/>Teacher's softmax output"]
        label["'label'<br/>tf.int64<br/>Argmax of probabilities"]
        prob["'prob'<br/>tf.float32<br/>Confidence (max probability)"]
        image_encoded["'image/encoded'<br/>tf.string<br/>JPEG bytes"]
    end
    
    UnlabeledTFRecord --> probabilities
    UnlabeledTFRecord --> label
    UnlabeledTFRecord --> prob
    UnlabeledTFRecord --> image_encoded
    
    subgraph "Parsed Output"
        unl_image["'unl_image'<br/>Augmented tensor"]
        unl_label["'unl_label'<br/>Pseudo-label"]
        unl_probs["'unl_probs'<br/>Soft targets"]
        top_1_prob["'top_1_prob'<br/>Confidence score"]
    end
    
    image_encoded --> unl_image
    label --> unl_label
    probabilities --> unl_probs
    prob --> top_1_prob
```

**Sources:** [data_input.py:131-185]()

Key differences from labeled data parsing:

- **Separate Augmentation**: Uses `FLAGS.unl_aug` instead of `FLAGS.augment_name`, allowing different augmentation policies for unlabeled data
- **Pre-decoded Images**: Images are decoded from JPEG first (`tf.image.decode_jpeg`), then preprocessed with `is_image_bytes=False`
- **Probability Preservation**: Stores full softmax distribution for soft label training

**Sources:** [data_input.py:131-185]()

## Data Loading and Sharding

### File Discovery and Sharding

The `make_source_dataset` method implements distributed file reading:

```mermaid
graph TD
    data_dir["FLAGS.label_data_dir<br/>or FLAGS.unlabel_data_dir"]
    
    subgraph "File Pattern Matching"
        glob["tf.gfile.Glob()<br/>Pattern: {subset}*"]
        svhn_extra["Extra files for SVHN<br/>Pattern: extra*"]
    end
    
    data_dir --> glob
    glob --> svhn_extra
    
    subgraph "Sharding"
        file_list["Sorted file list"]
        shard["dataset.shard(num_hosts, index)<br/>Distribute across TPU hosts"]
        shuffle_files["dataset.shuffle()<br/>Randomize file order"]
    end
    
    svhn_extra --> file_list
    file_list --> shard
    shard --> shuffle_files
    
    subgraph "File Reading"
        repeat["dataset.repeat()<br/>(training only)"]
        parallel_interleave["parallel_interleave()<br/>cycle_length=num_parallel_calls"]
        tfrecord["TFRecordDataset<br/>8MB buffer per file"]
    end
    
    shuffle_files --> repeat
    repeat --> parallel_interleave
    parallel_interleave --> tfrecord
```

**Sources:** [data_input.py:369-444]()

### File Naming Conventions

The pipeline expects specific file naming patterns:

| Subset | File Pattern | Example | Used For |
|--------|-------------|---------|----------|
| Training | `train-*` | `train-00000-of-01024` | Labeled training data |
| Validation | `validation-*` | `validation-00000-of-00128` | Evaluation |
| Test | `test-*` | `test-00000-of-00128` | Final testing (SVHN) |
| Dev | `dev-*` | `dev-00000-of-00128` | Development set |
| Extra | `extra-*` | `extra-00000-of-00128` | SVHN unlabeled data |

**Sources:** [data_input.py:388-402]()

The pipeline supports:
- **Multiple directories**: `data_dir` can be semicolon-separated (e.g., `dir1;dir2;dir3`)
- **Shard limiting**: `FLAGS.num_train_shards` restricts the number of training shards used
- **Host-level sharding**: Files are distributed across TPU hosts using `dataset.shard(num_hosts, index)`

**Sources:** [data_input.py:387-419]()

## Input Function Pipeline

### Main Pipeline Construction

The `input_fn` method is the primary entry point, called by TPUEstimator:

```mermaid
graph TD
    input_fn_start["input_fn(params)"]
    
    subgraph "Context Resolution"
        get_batch_size["batch_size = params['batch_size']"]
        get_host_info["current_host, num_hosts<br/>from params['context']"]
    end
    
    input_fn_start --> get_batch_size
    input_fn_start --> get_host_info
    
    subgraph "Labeled Data Pipeline"
        make_source["make_source_dataset()"]
        map_and_batch["map_and_batch()<br/>dataset_parser<br/>drop_remainder=True"]
    end
    
    get_host_info --> make_source
    make_source --> map_and_batch
    
    subgraph "Unlabeled Data Pipeline (if unlabel_ratio > 0)"
        calc_unl_bsz["unl_bsz = ceil(batch_size * <br/>label_data_sample_prob * unlabel_ratio)"]
        unl_source["make_source_dataset(unl=True)"]
        unl_map["map(unl_dst_parser)"]
        unl_batch["batch(unl_bsz)"]
        zip_datasets["Dataset.zip()"]
        flatten["map(flatten_input)"]
    end
    
    map_and_batch --> calc_unl_bsz
    calc_unl_bsz --> unl_source
    unl_source --> unl_map
    unl_map --> unl_batch
    map_and_batch --> zip_datasets
    unl_batch --> zip_datasets
    zip_datasets --> flatten
    
    subgraph "TPU Optimizations"
        transpose["transpose([1,2,3,0])<br/>NHWC → HWCN"]
        set_shapes["set_shapes(total_batch_size)"]
        prefetch["prefetch(AUTOTUNE)"]
    end
    
    flatten --> transpose
    transpose --> set_shapes
    set_shapes --> prefetch
    
    prefetch --> return_dataset["Return tf.data.Dataset"]
```

**Sources:** [data_input.py:209-291]()

### Labeled and Unlabeled Data Combination

When `FLAGS.unlabel_ratio > 0`, the pipeline combines both data sources:

```python
# Unlabeled batch size calculation (pseudo-code from data_input.py:254-256)
real_unl_bsz = batch_size * FLAGS.label_data_sample_prob * FLAGS.unlabel_ratio
unl_bsz = int(math.ceil(real_unl_bsz))
```

The `flatten_input` method merges the two datasets:

| Field | Source | Description |
|-------|--------|-------------|
| `image` | Concatenation | `[labeled_images, unlabeled_images]` along batch axis |
| `label` | Concatenation | `[labeled_labels, pseudo_labels]` along batch axis |
| `unl_probs` | Unlabeled only | Soft probability distribution from teacher |
| `top_1_prob` | Unlabeled only | Teacher's confidence score |
| `teacher_image` | Concatenation | `[labeled_teacher_imgs, unlabeled_teacher_imgs]` if using external teacher |

**Sources:** [data_input.py:187-207]()

### Teacher Model Integration

When `FLAGS.teacher_model_name` is set, the pipeline generates additional teacher images:

```mermaid
graph LR
    image_bytes["JPEG bytes from TFRecord"]
    
    subgraph "Student Image"
        student_size["FLAGS.input_image_size<br/>(e.g., 224 for B0)"]
        student_aug["Full augmentation<br/>(RandAugment, flip, crop)"]
        student_img["features['image']<br/>or features['unl_image']"]
    end
    
    subgraph "Teacher Image"
        teacher_size["efficientnet_params()<br/>(e.g., 600 for B7)"]
        teacher_aug["No augmentation<br/>(center crop only)"]
        teacher_img["features['teacher_image']<br/>or features['unl_teacher_image']"]
    end
    
    image_bytes --> student_size
    student_size --> student_aug
    student_aug --> student_img
    
    image_bytes --> teacher_size
    teacher_size --> teacher_aug
    teacher_aug --> teacher_img
```

**Sources:** [data_input.py:107-117](), [data_input.py:172-184]()

The teacher image is preprocessed at the teacher model's native resolution (determined by `efficientnet_builder.efficientnet_params()`) without augmentation, ensuring stable predictions during training.

## Batching and Performance Optimizations

### Map-and-Batch Fusion

The pipeline uses `tf.data.experimental.map_and_batch` for efficiency:

```python
# From data_input.py:247-252
dataset = dataset.apply(
    tf.data.experimental.map_and_batch(
        dataset_parser,
        batch_size=batch_size,
        num_parallel_batches=self.num_cores,
        drop_remainder=True))
```

Key benefits:
- **Parallelism**: `num_parallel_batches=num_cores` processes multiple batches simultaneously
- **Drop Remainder**: Ensures fixed batch sizes required by TPU/XLA compilation
- **Fusion**: Single operation reduces overhead compared to separate `map()` and `batch()` calls

**Sources:** [data_input.py:247-252]()

### TPU Double Transpose Optimization

When `FLAGS.transpose_input=True` and training, the pipeline converts from NHWC to HWCN layout:

```python
# From data_input.py:274-283
if self.transpose_input and self.is_training:
    def transpose_fn(features):
        for key in features:
            if 'image' in key:
                # NHWC → HWCN
                features[key] = tf.transpose(features[key], [1, 2, 3, 0])
        return features
    dataset = dataset.map(transpose_fn, num_parallel_calls=self.num_cores)
```

This optimization:
- Improves memory access patterns on TPU
- Must be reversed in `model_fn` (see [main.py:330-331]())
- Only applied to image tensors, not labels

**Sources:** [data_input.py:274-283](), [main.py:330-331]()

### Data Prefetching

The pipeline uses AUTOTUNE for optimal prefetching:

```python
# From data_input.py:290
dataset = dataset.prefetch(tf.data.experimental.AUTOTUNE)
```

This overlaps data loading with model computation, hiding I/O latency. The AUTOTUNE parameter dynamically adjusts the prefetch buffer size based on system performance.

**Sources:** [data_input.py:290]()

### Caching and Shuffling

The pipeline supports dataset caching for small datasets (SVHN):

| Mode | Cache Enabled | Behavior |
|------|--------------|----------|
| Training with cache | Yes | `cache().shuffle_and_repeat(1024*16)` |
| Training without cache | No | `repeat().shuffle(1024)` |
| Evaluation | N/A | No caching, single pass through data |

**Sources:** [data_input.py:425-443]()

## Usage in Training Engine

The training engine creates `DataInput` instances and passes `input_fn` to TPUEstimator:

```python
# From main.py:763-769
train_data = data_input.DataInput(
    is_training=True,
    data_dir=FLAGS.label_data_dir,
    transpose_input=FLAGS.transpose_input,
    cache=FLAGS.use_cache,
    image_size=input_image_size,
    use_bfloat16=FLAGS.use_bfloat16)
```

For training:
```python
# From main.py:783-786
est.train(
    input_fn=train_data.input_fn,
    max_steps=FLAGS.train_last_step_num,
    hooks=[])
```

For evaluation:
```python
# From main.py:790-797
eval_data = data_input.DataInput(
    is_training=False,
    data_dir=FLAGS.label_data_dir,
    transpose_input=FLAGS.transpose_input,
    cache=False,
    image_size=input_image_size,
    use_bfloat16=FLAGS.use_bfloat16,
    subset=subset)
```

**Sources:** [main.py:763-804]()

## Configuration Flags

The data input pipeline is controlled by numerous command-line flags:

| Flag | Type | Default | Purpose |
|------|------|---------|---------|
| `label_data_dir` | string | None | Directory containing labeled TFRecords |
| `unlabel_data_dir` | string | '' | Directory containing filtered unlabeled TFRecords |
| `unlabel_ratio` | float | 0 | Ratio of unlabeled to labeled batch size |
| `use_cache` | bool | True | Enable dataset caching for training |
| `num_train_shards` | int | None | Limit number of training shards to use |
| `transpose_input` | bool | True | Enable TPU double transpose optimization |
| `use_bfloat16` | bool | True | Use bfloat16 precision |
| `augment_name` | string | None | Augmentation type ('v1' for RandAugment) |
| `unl_aug` | string | 'default' | Augmentation for unlabeled data |
| `remove_aug` | bool | False | Disable augmentation (center crop only) |
| `randaug_mag` | int | 27 | RandAugment magnitude |
| `randaug_layer` | int | 2 | Number of RandAugment operations |
| `teacher_model_name` | string | None | Teacher model for generating teacher images |
| `teacher_softmax_temp` | float | -1 | Temperature for soft labels (-1 = hard labels) |
| `label_data_sample_prob` | float | 1.0 | Probability of sampling labeled data |

**Sources:** [main.py:45-292]()

## Data Format Examples

### Labeled Data Structure

```
labeled_data/
├── train-00000-of-01024
├── train-00001-of-01024
├── ...
├── train-01023-of-01024
├── validation-00000-of-00128
├── validation-00001-of-00128
├── ...
└── validation-00127-of-00128
```

Each TFRecord contains serialized TFExamples with:
- `image/encoded`: JPEG bytes
- `image/class/label`: Integer class (1-1000 for ImageNet)

### Unlabeled Data Structure (After Filtering)

```
unlabeled_data/
├── train-00000-of-01024
├── train-00001-of-01024
├── ...
└── train-01023-of-01024
```

Each TFRecord contains serialized TFExamples with:
- `image/encoded`: JPEG bytes
- `label`: Pseudo-label (argmax of probabilities)
- `probabilities`: Full softmax distribution (float32[num_classes])
- `prob`: Confidence score (max probability)

**Sources:** [data_input.py:85-88](), [data_input.py:133-141]()

---

# Page: Prediction and Filtering Systems

# Prediction and Filtering Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [filter_unlabel.py](filter_unlabel.py)
- [predict_label.py](predict_label.py)

</details>



## Overview

This document covers the prediction and filtering infrastructure that processes unlabeled data in the Noisy Student Training pipeline. The system consists of two main components:

1. **Prediction Engine** ([predict_label.py]()) - Generates pseudo-labels for unlabeled data using trained teacher/student models
2. **Filtering System** ([filter_unlabel.py]()) - Selects high-confidence predictions and balances class distribution

These components work together in a distributed manner across multiple shards to handle large-scale datasets efficiently. For information about how these systems integrate into the overall training workflow, see [SVHN Prediction and Filtering](#4.3) and [ImageNet Distributed Prediction](#5.2). For details on the TPUEstimator that executes predictions, see [Training Engine](#6.1).

**Sources:** [filter_unlabel.py:1-634](), [predict_label.py:1-263]()

## Prediction Engine Architecture

### Core Prediction Workflow

```mermaid
graph TD
    START["run_prediction()"] --> LOOP["For each shard_id"]
    LOOP --> COUNT["get_num_image()"]
    COUNT --> INFO_CHECK{"info file exists?"}
    INFO_CHECK -->|Yes| LOAD["Load worker_image_num<br/>from info-*.txt"]
    INFO_CHECK -->|No| ITERATE["Iterate through dataset<br/>count images"]
    ITERATE --> SAVE_INFO["Save to<br/>info-*.txt"]
    LOAD --> PREDICT["predict_on_dataset()"]
    SAVE_INFO --> PREDICT
    PREDICT --> EST["estimator.predict()<br/>with get_input_fn"]
    EST --> RESULTS["Accumulate predictions:<br/>probabilities, label, prob"]
    RESULTS --> MODE{"reassign_label?"}
    MODE -->|True| REASSIGN["Write reassigned TFRecords<br/>with updated labels"]
    MODE -->|False| INITIAL["Write prediction TFRecords<br/>train-info-*.txt"]
    REASSIGN --> SAMPLES["Sample images<br/>for visualization"]
    INITIAL --> NEXT["Next shard"]
    SAMPLES --> NEXT
    NEXT --> LOOP
```

**Diagram: Prediction Engine Main Flow**

**Sources:** [predict_label.py:191-263]()

### Prediction Modes

The prediction engine operates in two distinct modes controlled by the `--reassign_label` flag:

| Mode | Flag Value | Purpose | Input Source | Output Format |
|------|-----------|---------|--------------|---------------|
| **Initial Prediction** | `False` | Generate pseudo-labels from unlabeled data | Raw unlabeled TFRecords | `train-info-{shard}-of-{num_shards}-{worker}.tfrecord` |
| **Label Reassignment** | `True` | Regenerate labels on filtered data | Filtered pseudo-labeled TFRecords | `{prefix}-{worker}-{shard}-of-{num_shards}.tfrecord` |

**Sources:** [predict_label.py:54-59](), [predict_label.py:96-111](), [predict_label.py:204-262]()

### Data Preprocessing and Input Pipeline

```mermaid
graph LR
    subgraph "get_input_fn()"
        FILENAME["Determine filename<br/>based on mode"]
        DST["utils.get_dst_from_filename()"]
        RAW{"raw_data?"}
        PREPROCESS["preprocess():<br/>decode JPEG<br/>preprocessing.preprocess_image()"]
        BATCH["map_and_batch()<br/>batch_size from params"]
        SHAPES["set_shapes()"]
        PREFETCH["prefetch(AUTOTUNE)"]
    end
    
    FILENAME --> DST
    DST --> RAW
    RAW -->|False| PREPROCESS
    RAW -->|True| RETURN["Return raw dataset"]
    PREPROCESS --> BATCH
    BATCH --> SHAPES
    SHAPES --> PREFETCH
    PREFETCH --> OUTPUT["Dataset ready<br/>for prediction"]
```

**Diagram: Input Pipeline Construction for Prediction**

The `preprocess()` function handles image decoding and normalization:

```
Image Decoding: tf.image.decode_jpeg() → [H, W, 3] uint8 tensor
↓
Preprocessing: preprocessing.preprocess_image(is_training=False)
  - Resize to input_image_size
  - Normalize pixel values
  - Convert to bfloat16 if use_bfloat16=True
↓
Output: [input_image_size, input_image_size, 3] processed tensor
```

**Sources:** [predict_label.py:77-91](), [predict_label.py:93-122](), [predict_label.py:64-74]()

### Prediction Output Format

The prediction engine produces different output structures depending on the mode:

**Initial Prediction Mode** (`--reassign_label=False`):

```
Output: train-info-{shard_id:05d}-of-{num_shards:05d}-{worker_id}.tfrecord

Each TFRecord entry contains:
- probabilities: float array [num_classes] - full probability distribution
- classes: int64 - predicted class (argmax of probabilities)
```

**Label Reassignment Mode** (`--reassign_label=True`):

```
Output: {file_prefix}-{worker_id}-{shard_id:05d}-of-{num_shards:05d}.tfrecord

Each TFRecord entry contains:
- image/encoded: bytes - original JPEG image
- label: int64 - new predicted class
- prob: float - confidence (max probability)
- probabilities: float array [num_classes] - full distribution
```

**Sources:** [predict_label.py:136-158](), [predict_label.py:204-262]()

### Distributed Prediction Strategy

```mermaid
graph TB
    subgraph "Sharding Structure"
        DATASET["Full unlabeled dataset"]
        S0["Shard 0"]
        S1["Shard 1"]
        SDOT["..."]
        S127["Shard 127"]
    end
    
    subgraph "Replica Division (optional)"
        R0["Replica 0"]
        R1["Replica 1"]
        RDOT["..."]
        RN["Replica N-1"]
    end
    
    subgraph "Per-Worker Processing"
        COUNT["Count images<br/>get_num_image()"]
        PRED["Run prediction<br/>predict_on_dataset()"]
        WRITE["Write output<br/>TFRecord + info"]
    end
    
    DATASET --> S0
    DATASET --> S1
    DATASET --> SDOT
    DATASET --> S127
    
    S0 --> R0
    S0 --> R1
    S0 --> RDOT
    S0 --> RN
    
    R0 --> COUNT
    COUNT --> PRED
    PRED --> WRITE
```

**Diagram: Distributed Prediction Across Shards and Replicas**

Key parameters controlling distribution:

- `--num_shards`: Total number of shards (default: 128)
- `--shard_id`: Comma-separated list of shard IDs to process
- `--total_replicas`: Number of replicas per shard
- `--worker_id`: Replica ID for this worker (0 to total_replicas-1)

**Sources:** [predict_label.py:42-52](), [predict_label.py:193-195]()

## Filtering System Architecture

### Two-Phase Filtering Process

The filtering system uses a sophisticated two-phase approach with master-worker coordination:

```mermaid
graph TD
    subgraph "Phase 1: Statistics Collection"
        P1_START["filter_unlabel.sh<br/>--only_get_stats=1"]
        P1_LOAD["get_label_to_image_idx()"]
        P1_THRESHOLD["get_threshold()"]
        P1_PRELIM["Write prelim_stats_{shard}_{task}.json"]
    end
    
    subgraph "Phase 2: Master Coordination"
        MASTER{"is_master_job()?<br/>(shard_id=0, task=0)"}
        WAIT_PRELIM["Wait for all<br/>prelim_stats files"]
        AGGREGATE["get_total_counts()"]
        CALC["Calculate per-class thresholds"]
        WRITE_THRESH["Write threshold.json"]
    end
    
    subgraph "Phase 3: Filtering"
        P3_START["filter_unlabel.sh<br/>--only_get_stats=0"]
        P3_WAIT["Workers wait for<br/>threshold.json"]
        P3_LOAD["Load threshold.json"]
        P3_KEEP["get_keep_image_idx()"]
        P3_FILTER["filter_image_by_idx()"]
        P3_WRITE["Write filtered TFRecords"]
        P3_STATS["Write stats_{shard}_{task}.json"]
    end
    
    subgraph "Phase 4: Final Aggregation"
        MASTER2{"is_master_job()?"}
        READ_ALL["read_stats()"]
        FINAL["Write final_stats.json"]
    end
    
    P1_START --> P1_LOAD
    P1_LOAD --> P1_THRESHOLD
    P1_THRESHOLD --> P1_PRELIM
    P1_PRELIM --> MASTER
    
    MASTER -->|Yes| WAIT_PRELIM
    MASTER -->|No| RETURN1["Return"]
    WAIT_PRELIM --> AGGREGATE
    AGGREGATE --> CALC
    CALC --> WRITE_THRESH
    
    WRITE_THRESH --> P3_START
    P3_START --> P3_WAIT
    P3_WAIT --> P3_LOAD
    P3_LOAD --> P3_KEEP
    P3_KEEP --> P3_FILTER
    P3_FILTER --> P3_WRITE
    P3_WRITE --> P3_STATS
    
    P3_STATS --> MASTER2
    MASTER2 -->|Yes| READ_ALL
    MASTER2 -->|No| RETURN2["Return"]
    READ_ALL --> FINAL
```

**Diagram: Two-Phase Filtering Process with Master-Worker Coordination**

**Sources:** [filter_unlabel.py:588-630](), [filter_unlabel.py:357-358](), [filter_unlabel.py:401-504]()

### Label to Image Index Mapping

The `get_label_to_image_idx()` function builds the core data structure used throughout filtering:

```mermaid
graph LR
    subgraph "Input Processing"
        WORKERS["For each worker_id"]
        INFO["Read info-{shard}-of-{num_shards}-{worker}.txt"]
        PREDICT["Load prediction TFRecords<br/>label_dataset()"]
        ITERATE["Iterate through predictions"]
    end
    
    subgraph "Data Structure Construction"
        MAPPING["label_to_image_idx = {}"]
        ENTRY["For each prediction:<br/>label = classes<br/>prob = probabilities[label]"]
        APPEND["Append to label_to_image_idx[label]:<br/>{worker_id, idx, prob, probabilities}"]
    end
    
    subgraph "Output"
        OUTPUT1["label_to_image_idx:<br/>dict[label] = list[image_info]"]
        OUTPUT2["num_image_for_worker:<br/>dict[worker_id] = count"]
    end
    
    WORKERS --> INFO
    INFO --> PREDICT
    PREDICT --> ITERATE
    ITERATE --> ENTRY
    ENTRY --> APPEND
    APPEND --> MAPPING
    MAPPING --> OUTPUT1
    INFO --> OUTPUT2
```

**Diagram: Construction of Label-to-Image Mapping**

Structure of `label_to_image_idx`:
```python
{
  label_0: [
    {'worker_id': 0, 'idx': 5, 'prob': 0.95, 'probabilities': [...]},
    {'worker_id': 1, 'idx': 12, 'prob': 0.92, 'probabilities': [...]},
    ...
  ],
  label_1: [...],
  ...
}
```

**Sources:** [filter_unlabel.py:136-178]()

### Threshold Calculation Strategy

The threshold calculation ensures approximately `num_image` samples per class:

```mermaid
graph TD
    subgraph "Per-Worker Statistics Collection"
        SORT1["Sort images by probability<br/>for each label"]
        THRESHOLDS["prob_threshold = [0.00, 0.01, ..., 1.00]"]
        COUNT_BINS["Count samples in each<br/>probability bin"]
        WRITE_PRELIM["Write prelim_stats_{shard}_{task}.json:<br/>{uid: [[threshold, count], ...]}"]
    end
    
    subgraph "Master Aggregation"
        READ_ALL["get_total_counts():<br/>Read all prelim_stats files"]
        SUM["Aggregate counts:<br/>total_counts[uid][threshold] = sum across workers"]
        CUMSUM["Calculate cumulative sums:<br/>total_counts_sum[uid][threshold]"]
        WRITE_TOTAL["Write total_counts.json<br/>and total_counts_sum.json"]
    end
    
    subgraph "Threshold Selection"
        LOOP["For each class uid"]
        FIND["Find threshold where<br/>total_counts_sum >= num_image"]
        SELECT["selected_threshold[uid] = <br/>(threshold, actual_count)"]
        BALANCE["Handle edge cases:<br/>- Too few: upsample<br/>- Too many: downsample"]
        WRITE_FINAL["Write threshold.json"]
    end
    
    SORT1 --> THRESHOLDS
    THRESHOLDS --> COUNT_BINS
    COUNT_BINS --> WRITE_PRELIM
    
    WRITE_PRELIM --> READ_ALL
    READ_ALL --> SUM
    SUM --> CUMSUM
    CUMSUM --> WRITE_TOTAL
    
    WRITE_TOTAL --> LOOP
    LOOP --> FIND
    FIND --> SELECT
    SELECT --> BALANCE
    BALANCE --> WRITE_FINAL
```

**Diagram: Threshold Calculation Algorithm**

The algorithm iterates through probability thresholds from high to low:

1. **Bin Counting**: For each threshold in `[0.00, 0.01, 0.02, ..., 1.00]`, count how many samples have `prob >= threshold`
2. **Aggregation**: Master job sums counts across all workers and shards
3. **Selection**: For each class, find the lowest threshold where total samples ≥ `num_image`
4. **Balancing**: If total samples < `num_image`, use `min_threshold` and upsample; if > `num_image`, downsample

**Sources:** [filter_unlabel.py:401-504](), [filter_unlabel.py:361-398](), [filter_unlabel.py:605-610]()

### Class Balancing and Sampling

The `get_keep_image_idx()` function implements class balancing:

```mermaid
graph TD
    START["get_keep_image_idx()"] --> SORT["Sort label_to_image_idx[label]<br/>by probability (descending)"]
    SORT --> ITERATE["For each image in sorted order"]
    ITERATE --> CHECK{"prob >= threshold AND<br/>prob <= max_prob?"}
    CHECK -->|No| SKIP["Skip image"]
    CHECK -->|Yes| CALC_COPY["Calculate include_copy:<br/>num_image / actual_count"]
    CALC_COPY --> UPSAMPLE{"upsample flag?"}
    UPSAMPLE -->|No| CLAMP["include_copy = min(include_copy, 1)"]
    UPSAMPLE -->|Yes| KEEP["Keep calculated value"]
    CLAMP --> RANDOM["Probabilistic rounding:<br/>int(copy) + bernoulli(frac)"]
    KEEP --> RANDOM
    RANDOM --> STORE["Store in keep_idx[worker_id][idx]:<br/>[label, prob, include_copy, probabilities]"]
    STORE --> NEXT["Next image"]
    SKIP --> NEXT
    NEXT --> ITERATE
```

**Diagram: Class Balancing Algorithm**

Key balancing mechanisms:

- **Downsampling**: When `actual_count > num_image`, `include_copy < 1.0`, each image included probabilistically
- **Upsampling**: When `actual_count < num_image` and `--upsample=1`, `include_copy > 1.0`, duplicate images
- **Probabilistic rounding**: `include_copy = 2.7` → 2 copies + 70% chance of 3rd copy

**Sources:** [filter_unlabel.py:181-221]()

### Filtered Data Writing

The `filter_image_by_idx()` function performs the actual filtering:

```mermaid
graph TD
    subgraph "Initialization"
        SETUP["Create directories:<br/>- output_dir/data<br/>- output_dir/samples/{uid}"]
        WRITER["Create TFRecordWriter:<br/>train-{task}-{shard:05d}-of-{num_shards:05d}"]
    end
    
    subgraph "Image Processing"
        WORKER_LOOP["For each worker_id"]
        INPUT_DST["input_dataset(worker_id)"]
        SCAN["Scan through images"]
        MATCH{"idx in keep_idx?"}
        EXTRACT["Extract features:<br/>image/encoded, label, prob"]
        CREATE_EX["Create TFRecord Example:<br/>image/encoded, label, prob, probabilities"]
        DUPLICATE["Duplicate include_copy times"]
        ACCUMULATE["Add to image_list"]
    end
    
    subgraph "Flushing"
        FLUSH_CHECK{"len(image_list) >= 10000?"}
        SHUFFLE["np.random.shuffle(image_list)"]
        WRITE_RECORDS["Write TFRecords"]
        SAMPLE{"random() < sample_prob?"}
        SAVE_IMAGE["Save sample JPEG<br/>to samples/{uid}/"]
        CLEAR["Clear image_list"]
    end
    
    SETUP --> WRITER
    WRITER --> WORKER_LOOP
    WORKER_LOOP --> INPUT_DST
    INPUT_DST --> SCAN
    SCAN --> MATCH
    MATCH -->|Yes| EXTRACT
    MATCH -->|No| CONTINUE["Continue"]
    EXTRACT --> CREATE_EX
    CREATE_EX --> DUPLICATE
    DUPLICATE --> ACCUMULATE
    ACCUMULATE --> FLUSH_CHECK
    FLUSH_CHECK -->|Yes| SHUFFLE
    FLUSH_CHECK -->|No| CONTINUE
    SHUFFLE --> WRITE_RECORDS
    WRITE_RECORDS --> SAMPLE
    SAMPLE -->|Yes| SAVE_IMAGE
    SAMPLE -->|No| CLEAR
    SAVE_IMAGE --> CLEAR
    CLEAR --> CONTINUE
    CONTINUE --> SCAN
```

**Diagram: Filtered Data Writing Process**

The function processes images in batches of 10,000 for memory efficiency and saves random samples for visual inspection:

```
Sample probability = 30000 / (num_image * 1000)
Sample filename: samples/{uid}/image_{shard}_{task}_{idx}_{prob:.2f}.jpeg
```

**Sources:** [filter_unlabel.py:224-354]()

### Master-Worker Coordination

The coordination mechanism ensures consistency across distributed workers:

```mermaid
graph TB
    subgraph "Master Job (shard_id=0, task=0)"
        M_START["is_master_job() = True"]
        M_WAIT["Wait for all prelim_stats files"]
        M_AGG["Aggregate statistics"]
        M_CALC["Calculate thresholds"]
        M_WRITE["Write threshold.json"]
        M_FINAL["Aggregate final stats"]
    end
    
    subgraph "Worker Jobs (all others)"
        W_START["is_master_job() = False"]
        W_COMPUTE["Compute local statistics"]
        W_WRITE_PRELIM["Write prelim_stats_{shard}_{task}.json"]
        W_WAIT["Poll for threshold.json<br/>sleep(300) if not ready"]
        W_READ["Read threshold.json"]
        W_FILTER["Filter local data"]
        W_WRITE_STATS["Write stats_{shard}_{task}.json"]
    end
    
    subgraph "Synchronization Files"
        PRELIM["prelim_stats_*.json<br/>(one per worker)"]
        THRESHOLD["threshold.json<br/>(single global file)"]
        STATS["stats_*.json<br/>(one per worker)"]
        FINAL["final_stats.json<br/>(aggregated)"]
    end
    
    M_START --> M_WAIT
    M_WAIT -.->|Reads all| PRELIM
    M_AGG --> M_CALC
    M_CALC --> M_WRITE
    M_WRITE --> THRESHOLD
    
    W_START --> W_COMPUTE
    W_COMPUTE --> W_WRITE_PRELIM
    W_WRITE_PRELIM --> PRELIM
    W_WRITE_PRELIM --> W_WAIT
    W_WAIT -.->|Polls| THRESHOLD
    W_READ --> W_FILTER
    W_FILTER --> W_WRITE_STATS
    W_WRITE_STATS --> STATS
    
    THRESHOLD -.->|Triggers| W_READ
    STATS -.->|Master reads| M_FINAL
    M_FINAL --> FINAL
```

**Diagram: Master-Worker Coordination via Filesystem**

The `is_master_job()` function determines the master:

```python
def is_master_job():
  return FLAGS.shard_id == 0 and (FLAGS.task == -1 or FLAGS.task == 0)
```

Workers poll for `threshold.json` with 5-minute sleep intervals until available.

**Sources:** [filter_unlabel.py:357-358](), [filter_unlabel.py:486-503](), [filter_unlabel.py:519-568]()

## Configuration Parameters

### Prediction Engine Parameters

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `--predict_ckpt_path` | (required) | Path to teacher/student checkpoint for inference |
| `--output_dir` | (required) | Directory to store prediction results |
| `--info_dir` | (required) | Directory to store shard information files |
| `--num_shards` | 128 | Total number of data shards |
| `--shard_id` | '0' | Comma-separated list of shard IDs to process |
| `--total_replicas` | 1 | Number of replicas per shard |
| `--worker_id` | 0 | Replica ID (0 to total_replicas-1) |
| `--reassign_label` | False | True for reassignment mode, False for initial prediction |
| `--file_prefix` | 'train' | Prefix for input/output filenames |

**Sources:** [predict_label.py:35-59]()

### Filtering System Parameters

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `--input_dir` | (required) | Directory containing original unlabeled TFRecords |
| `--prediction_dir` | (required) | Directory containing prediction results |
| `--info_dir` | (required) | Directory containing shard info files |
| `--prelim_stats_dir` | (required) | Directory for preliminary statistics |
| `--output_dir` | (required) | Directory for filtered output |
| `--num_shards` | 128 | Total number of shards |
| `--shard_id` | 0 | Shard ID to process |
| `--task` | -1 | Task ID for parallel processing (-1 for single task) |
| `--num_image` | 1300 | Target number of images per class |
| `--min_threshold` | 0.0 | Minimum confidence threshold |
| `--max_prob` | 2.0 | Maximum probability (handles floating-point overflow) |
| `--num_label_classes` | 1000 | Number of classes |
| `--upsample` | 1 | Allow upsampling when too few samples |
| `--only_get_stats` | 0 | 1 for statistics collection only, 0 for full filtering |
| `--use_top` | 1 | Use top-confidence samples up to num_image |
| `--use_all` | False | Keep all samples above min_threshold |

**Sources:** [filter_unlabel.py:33-94]()

## Output File Structure

### Prediction Outputs

```
prediction_dir/
├── train-info-00000-of-00128-0.tfrecord    # Shard 0, worker 0 predictions
├── train-info-00000-of-00128-1.tfrecord    # Shard 0, worker 1 predictions
├── train-info-00001-of-00128-0.tfrecord
└── ...

info_dir/
├── info-00000-of-00128-0.txt               # Image counts
├── info-00000-of-00128-1.txt
└── ...
```

**Sources:** [predict_label.py:250-262](), [predict_label.py:160-188]()

### Filtering Outputs

```
output_dir/
├── data/
│   ├── train-0-00000-of-00128              # Filtered TFRecords
│   ├── train-0-00001-of-00128
│   └── ...
├── samples/
│   ├── n01440764/                          # Per-class sample images
│   │   ├── image_0_0_15_0.95.jpeg
│   │   └── ...
│   └── ...
├── stats/
│   ├── prelim_stats_00000_0.json
│   ├── stats_00000_0.json
│   └── final_stats.json
├── threshold.json                          # Global thresholds
└── num_image_across_cat.json
```

**Sources:** [filter_unlabel.py:183-186](), [filter_unlabel.py:284-288](), [filter_unlabel.py:422-484](), [filter_unlabel.py:565-568]()

### File Format Details

**threshold.json structure:**
```json
{
  "n01440764": [0.85, 1450],  // [selected_threshold, actual_count]
  "n01443537": [0.82, 1520],
  ...
}
```

**prelim_stats_{shard}_{task}.json structure:**
```json
{
  "n01440764": [
    [0.00, 50],   // [threshold, count_at_threshold]
    [0.01, 48],
    ...
  ],
  ...
}
```

**final_stats.json structure:**
```json
{
  "cat_count": {
    "n01440764": 1300,
    "n01443537": 1300,
    ...
  },
  "cat_sorted_pairs": [
    ["n01440764", 1300],
    ["n01443537", 1300],
    ...
  ],
  "total_cnt": 1300000
}
```

**Sources:** [filter_unlabel.py:422-424](), [filter_unlabel.py:438-442](), [filter_unlabel.py:560-567](), [filter_unlabel.py:476-480]()

## Integration with Training Pipeline

### Complete Prediction-Filtering-Training Cycle

```mermaid
graph LR
    subgraph "1. Initial Prediction"
        TEACHER["Teacher Model<br/>Checkpoint"]
        PRED_SH["predict.sh"]
        PRED_OUT["Prediction TFRecords"]
    end
    
    subgraph "2. Filtering"
        FILTER_STATS["filter_unlabel.sh<br/>--only_get_stats=1"]
        FILTER_EXEC["filter_unlabel.sh<br/>--only_get_stats=0"]
        FILTERED["Filtered TFRecords"]
    end
    
    subgraph "3. Student Training"
        COMBINE["Combine labeled +<br/>filtered unlabeled"]
        TRAIN["main.py --mode=train"]
        STUDENT["Student Model<br/>Checkpoint"]
    end
    
    subgraph "4. Reassignment"
        REASSIGN_SH["reassign.sh"]
        REASSIGN_OUT["Reassigned TFRecords"]
    end
    
    TEACHER --> PRED_SH
    PRED_SH --> PRED_OUT
    PRED_OUT --> FILTER_STATS
    FILTER_STATS --> FILTER_EXEC
    FILTER_EXEC --> FILTERED
    FILTERED --> COMBINE
    COMBINE --> TRAIN
    TRAIN --> STUDENT
    STUDENT --> REASSIGN_SH
    FILTERED --> REASSIGN_SH
    REASSIGN_SH --> REASSIGN_OUT
    REASSIGN_OUT -.->|Next iteration| COMBINE
```

**Diagram: Prediction and Filtering in the Training Cycle**

For detailed workflow scripts, see [SVHN Workflow](#4) and [ImageNet Workflow](#5).

**Sources:** [filter_unlabel.py:1-634](), [predict_label.py:1-263]()

---

# Page: EfficientNet Architecture

# EfficientNet Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [efficientnet_builder.py](efficientnet_builder.py)
- [efficientnet_model.py](efficientnet_model.py)

</details>



## Purpose and Scope

This document provides technical documentation of the EfficientNet model architecture implementation used in the Noisy Student Training framework. It covers the model's core components, compound scaling strategy, and how different model variants are constructed from a shared base architecture.

For information about training EfficientNet models with Noisy Student, see [Core Concepts](#3). For model variant-specific scaling parameters, see [Model Variants and Scaling](#7.1). For detailed documentation of the MBConv block implementation, see [MBConv Blocks and Architecture](#7.2).

## Architecture Overview

EfficientNet is a family of convolutional neural networks that uses a compound scaling method to uniformly scale network width, depth, and resolution. The implementation in this repository is defined across two primary modules:

- [efficientnet_builder.py]() - Provides model configuration, parameter lookup, and construction logic
- [efficientnet_model.py]() - Implements the core architecture components including blocks and the full model

The architecture follows a mobile-optimized design based on Mobile Inverted Residual Bottleneck (MBConv) blocks with Squeeze-and-Excitation (SE) optimization.

**Sources:** [efficientnet_builder.py:1-214](), [efficientnet_model.py:1-506]()

## Model Variant Configuration System

The codebase supports nine EfficientNet variants (B0 through B7, plus L2), each defined by four scaling parameters. The `efficientnet_params()` function serves as a lookup table that returns the appropriate configuration for each model variant.

```mermaid
graph TB
    subgraph "Model Variant Lookup"
        efficientnet_params["efficientnet_params()"]
        B0["'efficientnet-b0'<br/>Returns: (1.0, 1.0, 224, 0.2)"]
        B1["'efficientnet-b1'<br/>Returns: (1.0, 1.1, 240, 0.2)"]
        B7["'efficientnet-b7'<br/>Returns: (2.0, 3.1, 600, 0.5)"]
        L2["'efficientnet-l2'<br/>Returns: (4.3, 5.3, 800, 0.5)"]
    end
    
    subgraph "Parameter Tuple Structure"
        width["Width Coefficient<br/>Scales channel counts"]
        depth["Depth Coefficient<br/>Scales layer repetitions"]
        resolution["Input Resolution<br/>Image size"]
        dropout["Dropout Rate<br/>Regularization"]
    end
    
    efficientnet_params --> B0
    efficientnet_params --> B1
    efficientnet_params --> B7
    efficientnet_params --> L2
    
    B0 --> width
    B0 --> depth
    B0 --> resolution
    B0 --> dropout
```

**Model Variant Parameters Table**

| Model Variant | Width Coefficient | Depth Coefficient | Resolution | Dropout Rate |
|---------------|-------------------|-------------------|------------|--------------|
| efficientnet-b0 | 1.0 | 1.0 | 224 | 0.2 |
| efficientnet-b1 | 1.0 | 1.1 | 240 | 0.2 |
| efficientnet-b2 | 1.1 | 1.2 | 260 | 0.3 |
| efficientnet-b3 | 1.2 | 1.4 | 300 | 0.3 |
| efficientnet-b4 | 1.4 | 1.8 | 380 | 0.4 |
| efficientnet-b5 | 1.6 | 2.2 | 456 | 0.4 |
| efficientnet-b6 | 1.8 | 2.6 | 528 | 0.5 |
| efficientnet-b7 | 2.0 | 3.1 | 600 | 0.5 |
| efficientnet-l2 | 4.3 | 5.3 | 800 | 0.5 |

**Sources:** [efficientnet_builder.py:31-46]()

## Global and Block Configuration

The architecture uses two named tuples to encapsulate configuration parameters:

### GlobalParams

`GlobalParams` defines model-wide settings that apply to all layers. It is instantiated by the `efficientnet()` function and controls batch normalization, regularization, and scaling behavior.

**Key Fields:**
- `width_coefficient` - Multiplier for channel dimensions
- `depth_coefficient` - Multiplier for layer repetitions
- `stochastic_depth_rate` - Stochastic depth regularization rate (default 0.2)
- `dropout_rate` - Final layer dropout rate
- `batch_norm_momentum` - BatchNorm momentum (default 0.99)
- `batch_norm_epsilon` - BatchNorm epsilon (default 1e-3)
- `relu_fn` - Activation function (default `tf.nn.swish`)
- `num_classes` - Output dimension (default 1000)

**Sources:** [efficientnet_model.py:46-52](), [efficientnet_builder.py:137-148]()

### BlockArgs

`BlockArgs` defines the configuration for individual MBConv blocks. Each block specification is encoded as a string and decoded by the `BlockDecoder` class.

**Key Fields:**
- `kernel_size` - Depthwise convolution kernel size
- `num_repeat` - Number of times to repeat this block
- `input_filters` - Number of input channels
- `output_filters` - Number of output channels
- `expand_ratio` - Expansion ratio for inverted bottleneck
- `se_ratio` - Squeeze-Excitation reduction ratio
- `strides` - Spatial stride [height, width]
- `id_skip` - Whether to use skip connections

**Sources:** [efficientnet_model.py:57-63](), [efficientnet_builder.py:66-75]()

## Block String Encoding

The base architecture is defined using a compact string notation that encodes block parameters. The `BlockDecoder` class parses these strings into `BlockArgs` objects.

**Base Architecture Block Strings:**

| Block String | Decoded Parameters |
|--------------|-------------------|
| `r1_k3_s11_e1_i32_o16_se0.25` | 1 repeat, kernel=3×3, stride=1×1, expand=1, in=32, out=16, SE=0.25 |
| `r2_k3_s22_e6_i16_o24_se0.25` | 2 repeats, kernel=3×3, stride=2×2, expand=6, in=16, out=24, SE=0.25 |
| `r2_k5_s22_e6_i24_o40_se0.25` | 2 repeats, kernel=5×5, stride=2×2, expand=6, in=24, out=40, SE=0.25 |
| `r3_k3_s22_e6_i40_o80_se0.25` | 3 repeats, kernel=3×3, stride=2×2, expand=6, in=40, out=80, SE=0.25 |
| `r3_k5_s11_e6_i80_o112_se0.25` | 3 repeats, kernel=5×5, stride=1×1, expand=6, in=80, out=112, SE=0.25 |
| `r4_k5_s22_e6_i112_o192_se0.25` | 4 repeats, kernel=5×5, stride=2×2, expand=6, in=112, out=192, SE=0.25 |
| `r1_k3_s11_e6_i192_o320_se0.25` | 1 repeat, kernel=3×3, stride=1×1, expand=6, in=192, out=320, SE=0.25 |

For small image datasets (when `FLAGS.small_image_model` is True), blocks 1 and 2 are modified to use stride=1×1 instead of stride=2×2 to avoid excessive downsampling.

**Sources:** [efficientnet_builder.py:128-136](), [efficientnet_builder.py:49-93]()

## Compound Scaling Functions

The architecture applies compound scaling to the base configuration using two key functions:

### round_filters()

Scales the number of filters (channels) based on the width coefficient while ensuring the result is divisible by the depth divisor (default 8).

**Algorithm:**
1. Multiply base filter count by `width_coefficient`
2. Round to nearest multiple of `depth_divisor`
3. Ensure result doesn't decrease by more than 10%

```
new_filters = max(min_depth, int(filters * width + divisor/2) // divisor * divisor)
```

**Sources:** [efficientnet_model.py:119-135]()

### round_repeats()

Scales the number of block repetitions based on the depth coefficient.

**Algorithm:**
```
new_repeats = ceil(depth_coefficient * base_repeats)
```

**Sources:** [efficientnet_model.py:138-143]()

## Model Construction Pipeline

The model building process flows through several stages, from parameter selection to final model instantiation:

```mermaid
graph TD
    subgraph "Entry Point"
        build_model["build_model()<br/>(efficientnet_builder.py)"]
    end
    
    subgraph "Parameter Retrieval"
        get_model_params["get_model_params()"]
        efficientnet_params_fn["efficientnet_params()"]
        efficientnet_fn["efficientnet()"]
    end
    
    subgraph "Configuration Objects"
        blocks_args["blocks_args: List[BlockArgs]<br/>Base block configuration"]
        global_params["global_params: GlobalParams<br/>Model-wide settings"]
    end
    
    subgraph "Model Construction"
        Model_class["Model()<br/>(efficientnet_model.py)"]
        Model_build["Model._build()"]
    end
    
    subgraph "Layer Creation"
        conv_stem["_conv_stem: Conv2D<br/>Initial 3x3 conv, stride 2"]
        blocks["_blocks: List[MBConvBlock]<br/>Scaled MBConv blocks"]
        conv_head["_conv_head: Conv2D<br/>1x1 conv to 1280 channels"]
        fc["_fc: Dense<br/>Final classification layer"]
    end
    
    build_model --> get_model_params
    get_model_params --> efficientnet_params_fn
    get_model_params --> efficientnet_fn
    
    efficientnet_params_fn --> efficientnet_fn
    efficientnet_fn --> blocks_args
    efficientnet_fn --> global_params
    
    blocks_args --> Model_class
    global_params --> Model_class
    
    Model_class --> Model_build
    Model_build --> conv_stem
    Model_build --> blocks
    Model_build --> conv_head
    Model_build --> fc
```

**Sources:** [efficientnet_builder.py:170-213](), [efficientnet_builder.py:153-167](), [efficientnet_model.py:365-444]()

## Architecture Components

### Stem Layer

The stem layer performs initial feature extraction with a single convolutional layer:

- **Type:** 2D Convolution
- **Filters:** `round_filters(32, global_params)` (32 for B0, scaled for larger models)
- **Kernel Size:** 3×3
- **Stride:** 2×2
- **Activation:** Swish (via `relu_fn`)
- **Followed by:** Batch Normalization

**Sources:** [efficientnet_model.py:401-418]()

### MBConv Blocks

The core of the architecture consists of multiple MBConv blocks instantiated from the `MBConvBlock` class. Each block is repeated according to `num_repeat` (scaled by `round_repeats()`), with the first instance handling stride and filter changes.

**Block instantiation logic:**
1. Scale `input_filters` and `output_filters` using `round_filters()`
2. Scale `num_repeat` using `round_repeats()`
3. Create first block with specified stride
4. Create remaining repeats with stride=[1,1] and updated input filters

**Sources:** [efficientnet_model.py:367-392]()

### Head Layer

The head layer transforms spatial features into class logits:

- **Conv Head:** 1×1 convolution to `round_filters(1280, global_params)` channels
- **Global Average Pooling:** Spatial dimensions → single value per channel
- **Dropout:** Optional regularization at rate specified by `global_params.dropout_rate`
- **Dense Layer:** Final classification to `num_classes` outputs

**Sources:** [efficientnet_model.py:420-444](), [efficientnet_model.py:496-504]()

## Model Forward Pass

The `Model.call()` method implements the forward propagation through the network:

```mermaid
graph TD
    input["Input Tensor<br/>(batch, H, W, C)"]
    
    stem_conv["Stem: _conv_stem<br/>Conv2D 3x3, stride 2"]
    stem_bn["Stem: _bn0<br/>BatchNorm + Swish"]
    
    blocks_loop["Blocks: Iterate _blocks"]
    block_call["block.call()<br/>MBConvBlock forward"]
    
    head_conv["Head: _conv_head<br/>Conv2D 1x1"]
    head_bn["Head: _bn1<br/>BatchNorm + Swish"]
    head_pool["Head: _avg_pooling<br/>GlobalAveragePooling2D"]
    head_dropout["Head: _dropout<br/>Optional dropout"]
    head_fc["Head: _fc<br/>Dense layer"]
    
    output["Output Logits<br/>(batch, num_classes)"]
    
    input --> stem_conv
    stem_conv --> stem_bn
    stem_bn --> blocks_loop
    blocks_loop --> block_call
    block_call --> blocks_loop
    blocks_loop --> head_conv
    head_conv --> head_bn
    head_bn --> head_pool
    head_pool --> head_dropout
    head_dropout --> head_fc
    head_fc --> output
```

### Stochastic Depth

During training, stochastic depth is applied to MBConv blocks with linearly increasing drop rates:

```
drop_rate_for_block_i = global_stochastic_depth_rate * (i / total_blocks)
```

This regularization technique randomly drops entire blocks during training, improving model robustness.

**Sources:** [efficientnet_model.py:446-505](), [efficientnet_model.py:476-483]()

## Trainable Layer Control

The architecture supports freezing early layers via the `FLAGS.fix_layer_num` parameter:

- **`fix_layer_num = -1`:** All layers trainable (default)
- **`fix_layer_num = N`:** Layers 0 to N-1 are frozen, layers N onwards are trainable

This is applied during block construction in `_build()` and during forward passes in `call()`.

**Sources:** [efficientnet_model.py:383](), [efficientnet_model.py:410](), [efficientnet_model.py:463](), [efficientnet_model.py:482]()

## Batch Normalization

The architecture uses a custom TPU-optimized batch normalization implementation via `utils.TpuBatchNormalization`. All batch normalization layers are created through the `batchnorm()` factory function, which wraps the utility class.

**Configuration:**
- **Momentum:** 0.99 (from `GlobalParams`)
- **Epsilon:** 1e-3 (from `GlobalParams`)
- **Cross-replica averaging:** Enabled for TPU training

**Sources:** [efficientnet_model.py:68-70](), [efficientnet_builder.py:137-148]()

## Weight Initialization

The model uses custom initialization schemes optimized for efficient training:

### Convolutional Layers

Uses fan-out variance scaling with normal distribution:

```
stddev = sqrt(2.0 / fan_out)
where fan_out = kernel_height * kernel_width * out_filters
```

**Sources:** [efficientnet_model.py:74-95]()

### Dense Layers

Uses uniform distribution based on input dimension:

```
init_range = 1.0 / sqrt(input_dim)
weights ~ Uniform(-init_range, init_range)
```

**Sources:** [efficientnet_model.py:98-116]()

## Model Endpoints

The `Model` class populates an `endpoints` dictionary during the forward pass, providing access to intermediate activations:

**Key Endpoints:**
- `'stem'` - Output of stem layer
- `'block_{i}'` - Output of i-th block
- `'reduction_{j}'` - Output at j-th spatial reduction
- `'block_{i}/expansion_output'` - Intermediate expansion tensor in block i
- `'global_pool'` - Pre-classification pooled features
- `'head'` - Final logits

These endpoints are useful for feature extraction, visualization, and transfer learning.

**Sources:** [efficientnet_model.py:458-504]()

---

# Page: Model Variants and Scaling

# Model Variants and Scaling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [efficientnet_builder.py](efficientnet_builder.py)

</details>



## Purpose and Scope

This document describes the EfficientNet model variants (B0-B7 and L2) and the compound scaling strategy used to create models of different sizes. It explains how the width, depth, and resolution coefficients scale the base architecture and how these variants integrate with Noisy Student Training configurations.

For details on the internal MBConv block architecture and layer construction, see [MBConv Blocks and Architecture](#7.2). For training configuration and hyperparameters that vary by model size, see [Hyperparameter Configuration](#8.3).

## EfficientNet Model Variants

EfficientNet provides nine predefined model variants that scale from small mobile-optimized models to large high-accuracy models through compound scaling. The `efficientnet_params()` function at [efficientnet_builder.py:31-46]() defines all available variants:

| Model Name | Width Coefficient | Depth Coefficient | Resolution | Dropout Rate |
|------------|------------------|-------------------|------------|--------------|
| efficientnet-b0 | 1.0 | 1.0 | 224 | 0.2 |
| efficientnet-b1 | 1.0 | 1.1 | 240 | 0.2 |
| efficientnet-b2 | 1.1 | 1.2 | 260 | 0.3 |
| efficientnet-b3 | 1.2 | 1.4 | 300 | 0.3 |
| efficientnet-b4 | 1.4 | 1.8 | 380 | 0.4 |
| efficientnet-b5 | 1.6 | 2.2 | 456 | 0.4 |
| efficientnet-b6 | 1.8 | 2.6 | 528 | 0.5 |
| efficientnet-b7 | 2.0 | 3.1 | 600 | 0.5 |
| efficientnet-l2 | 4.3 | 5.3 | 800 | 0.5 |

The base model (B0) uses coefficients of 1.0, while larger variants progressively increase all three dimensions. EfficientNet-L2 is the largest variant, designed specifically for Noisy Student Training with extremely high capacity (4.3x wider, 5.3x deeper, 800x800 resolution).

**Sources:** [efficientnet_builder.py:31-46](), [README.md:58-59]()

## Compound Scaling Strategy

```mermaid
graph TB
    subgraph "Model Selection"
        MODEL_NAME["model_name<br/>(e.g., 'efficientnet-b5')"]
    end
    
    subgraph "efficientnet_params Function"
        PARAMS_DICT["params_dict<br/>Line 33-45"]
        LOOKUP["Lookup Operation<br/>params_dict[model_name]"]
    end
    
    subgraph "Scaling Coefficients"
        WIDTH["width_coefficient<br/>(e.g., 1.6 for B5)"]
        DEPTH["depth_coefficient<br/>(e.g., 2.2 for B5)"]
        RESOLUTION["resolution<br/>(e.g., 456 for B5)"]
        DROPOUT["dropout_rate<br/>(e.g., 0.4 for B5)"]
    end
    
    subgraph "Application"
        GLOBAL_PARAMS["GlobalParams<br/>Line 137-148"]
        BLOCKS_ARGS["blocks_args<br/>Base MBConv configuration"]
        ROUND_FILTERS["round_filters()<br/>Apply width scaling"]
        ROUND_REPEATS["round_repeats()<br/>Apply depth scaling"]
    end
    
    MODEL_NAME --> PARAMS_DICT
    PARAMS_DICT --> LOOKUP
    LOOKUP --> WIDTH
    LOOKUP --> DEPTH
    LOOKUP --> RESOLUTION
    LOOKUP --> DROPOUT
    
    WIDTH --> GLOBAL_PARAMS
    DEPTH --> GLOBAL_PARAMS
    DROPOUT --> GLOBAL_PARAMS
    RESOLUTION -.-> |"Image preprocessing"| GLOBAL_PARAMS
    
    GLOBAL_PARAMS --> ROUND_FILTERS
    BLOCKS_ARGS --> ROUND_FILTERS
    GLOBAL_PARAMS --> ROUND_REPEATS
    BLOCKS_ARGS --> ROUND_REPEATS
```

**Diagram: Compound Scaling Parameter Flow from Model Name to Architecture**

The compound scaling strategy scales three dimensions simultaneously:

1. **Width Scaling**: Increases the number of channels in each layer by the width coefficient
2. **Depth Scaling**: Increases the number of repeated blocks by the depth coefficient
3. **Resolution Scaling**: Increases the input image size

The `get_model_params()` function at [efficientnet_builder.py:153-167]() retrieves the coefficients for a specified model name and constructs the architecture:

```python
# Simplified flow from efficientnet_builder.py:153-167
width_coefficient, depth_coefficient, _, dropout_rate = efficientnet_params(model_name)
blocks_args, global_params = efficientnet(width_coefficient, depth_coefficient, dropout_rate)
```

The coefficients are stored in `GlobalParams` and applied during model construction to scale the base architecture defined in `blocks_args`.

**Sources:** [efficientnet_builder.py:31-46](), [efficientnet_builder.py:153-167]()

## Base Architecture Configuration

The `efficientnet()` function at [efficientnet_builder.py:123-150]() defines the base MBConv block configuration that gets scaled:

```mermaid
graph LR
    subgraph "Base Block Configuration"
        B1["Block 1<br/>r1_k3_s11_e1_i32_o16_se0.25"]
        B2["Block 2<br/>r2_k3_s22_e6_i16_o24_se0.25"]
        B3["Block 3<br/>r2_k5_s22_e6_i24_o40_se0.25"]
        B4["Block 4<br/>r3_k3_s22_e6_i40_o80_se0.25"]
        B5["Block 5<br/>r3_k5_s11_e6_i80_o112_se0.25"]
        B6["Block 6<br/>r4_k5_s22_e6_i112_o192_se0.25"]
        B7["Block 7<br/>r1_k3_s11_e6_i192_o320_se0.25"]
    end
    
    subgraph "Scaling Application"
        DECODER["BlockDecoder.decode()<br/>Line 94-107"]
        WIDTH_SCALE["Width Coefficient<br/>Scales i32→o16, i16→o24, etc."]
        DEPTH_SCALE["Depth Coefficient<br/>Scales r1, r2, r3, r4"]
    end
    
    B1 --> DECODER
    B2 --> DECODER
    B3 --> DECODER
    B4 --> DECODER
    B5 --> DECODER
    B6 --> DECODER
    B7 --> DECODER
    
    DECODER --> WIDTH_SCALE
    DECODER --> DEPTH_SCALE
```

**Diagram: Base MBConv Block Configuration String Encoding**

Each block string encodes parameters using a compact notation:
- `r`: number of repeats (scaled by depth coefficient)
- `k`: kernel size
- `s`: stride
- `e`: expansion ratio
- `i`: input filters (scaled by width coefficient)
- `o`: output filters (scaled by width coefficient)
- `se`: squeeze-and-excitation ratio

The `BlockDecoder` class at [efficientnet_builder.py:49-120]() parses these strings into `BlockArgs` namedtuples for model construction.

**Sources:** [efficientnet_builder.py:123-150](), [efficientnet_builder.py:49-120]()

## Small Image Model Adaptation

For datasets with smaller images (e.g., SVHN with 32x32 images), the architecture adapts by reducing spatial downsampling:

```python
# From efficientnet_builder.py:134-136
if FLAGS.small_image_model:
    blocks_args[1] = 'r2_k3_s11_e6_i16_o24_se0.25'  # Changed s22 to s11
    blocks_args[2] = 'r2_k5_s11_e6_i24_o40_se0.25'  # Changed s22 to s11
```

The `small_image_model` flag modifies blocks 2 and 3 to use stride 1x1 instead of 2x2, preventing excessive spatial reduction that would occur with multiple stride-2 operations on small images.

**Sources:** [efficientnet_builder.py:134-136]()

## Model Building Pipeline

```mermaid
graph TD
    subgraph "Entry Point"
        BUILD_MODEL["build_model()<br/>Line 170-213"]
        INPUTS["images: tf.Tensor<br/>model_name: str<br/>training: bool"]
    end
    
    subgraph "Parameter Retrieval"
        GET_PARAMS["get_model_params()<br/>Line 153-167"]
        EFFICIENTNET_PARAMS["efficientnet_params()<br/>Returns tuple"]
        EFFICIENTNET_FN["efficientnet()<br/>Line 123-150"]
    end
    
    subgraph "Configuration Objects"
        BLOCKS["blocks_args<br/>List[BlockArgs]"]
        GLOBALS["global_params<br/>GlobalParams"]
        OVERRIDE["override_params<br/>Optional dict"]
    end
    
    subgraph "Model Construction"
        MODEL_CLASS["efficientnet_model.Model"]
        CALL["model(images, training)"]
        LOGITS["logits: tf.Tensor"]
        ENDPOINTS["endpoints: dict"]
    end
    
    INPUTS --> BUILD_MODEL
    BUILD_MODEL --> GET_PARAMS
    GET_PARAMS --> EFFICIENTNET_PARAMS
    GET_PARAMS --> EFFICIENTNET_FN
    
    EFFICIENTNET_PARAMS --> BLOCKS
    EFFICIENTNET_FN --> BLOCKS
    EFFICIENTNET_FN --> GLOBALS
    
    BLOCKS --> MODEL_CLASS
    GLOBALS --> OVERRIDE
    OVERRIDE --> MODEL_CLASS
    
    MODEL_CLASS --> CALL
    CALL --> LOGITS
    MODEL_CLASS --> ENDPOINTS
```

**Diagram: Model Building Function Call Chain**

The `build_model()` function at [efficientnet_builder.py:170-213]() serves as the primary interface for model construction:

1. Retrieves scaling coefficients via `efficientnet_params(model_name)`
2. Constructs base configuration via `efficientnet(width_coefficient, depth_coefficient, dropout_rate)`
3. Applies optional parameter overrides via `global_params._replace(**override_params)`
4. Instantiates `efficientnet_model.Model` with final configuration
5. Returns logits and intermediate layer endpoints

The `override_params` dictionary allows runtime modification of any field in `GlobalParams`, such as `num_classes`, `batch_norm_momentum`, or `data_format`.

**Sources:** [efficientnet_builder.py:170-213](), [efficientnet_builder.py:153-167]()

## GlobalParams Configuration

The `GlobalParams` namedtuple at [efficientnet_builder.py:137-148]() encapsulates model-wide settings:

| Parameter | Default Value | Purpose |
|-----------|--------------|---------|
| `batch_norm_momentum` | 0.99 | Exponential moving average decay for batch normalization |
| `batch_norm_epsilon` | 1e-3 | Small constant for numerical stability in batch norm |
| `dropout_rate` | Variant-specific | Dropout probability before final classifier |
| `stochastic_depth_rate` | 0.2 | Drop path rate for stochastic depth regularization |
| `data_format` | 'channels_last' | Data layout (NHWC vs NCHW) |
| `num_classes` | 1000 | Number of output classes |
| `width_coefficient` | Variant-specific | Channel scaling multiplier |
| `depth_coefficient` | Variant-specific | Block repetition scaling multiplier |
| `depth_divisor` | 8 | Ensures channel counts are divisible by this value |
| `min_depth` | None | Minimum channel count after scaling |
| `relu_fn` | tf.nn.swish | Activation function (Swish for EfficientNet) |

These parameters are applied during model construction in `efficientnet_model.Model`. The `width_coefficient` and `depth_coefficient` are used by scaling functions to compute actual layer dimensions.

**Sources:** [efficientnet_builder.py:137-148]()

## Integration with Main Training Pipeline

```mermaid
graph LR
    subgraph "main.py Configuration"
        FLAGS_MODEL["FLAGS.model_name<br/>e.g., 'efficientnet-b7'"]
        FLAGS_OVERRIDE["FLAGS Parameters<br/>num_classes, image_size, etc."]
    end
    
    subgraph "efficientnet_builder"
        BUILD_MODEL["build_model()"]
        PARAMS_LOOKUP["efficientnet_params()"]
        MODEL_CONSTRUCTION["Model Construction"]
    end
    
    subgraph "Training Configuration"
        TEACHER["Teacher Model<br/>Smaller variant (e.g., B5)"]
        STUDENT["Student Model<br/>Larger variant (e.g., B7)"]
        UNLABEL_RATIO["Unlabeled Data Ratio<br/>Scales with model size"]
        AUGMENT_MAG["RandAugment Magnitude<br/>Scales with model size"]
    end
    
    FLAGS_MODEL --> PARAMS_LOOKUP
    FLAGS_OVERRIDE --> BUILD_MODEL
    PARAMS_LOOKUP --> BUILD_MODEL
    
    BUILD_MODEL --> TEACHER
    BUILD_MODEL --> STUDENT
    
    FLAGS_MODEL -.-> UNLABEL_RATIO
    FLAGS_MODEL -.-> AUGMENT_MAG
```

**Diagram: Model Variant Selection in Training Context**

The model variant is selected via the `--model_name` command-line flag in `main.py`. Different variants are used for teacher and student models in the Noisy Student Training pipeline:

- **Teacher models**: Typically smaller variants (B0-B5) trained on labeled data
- **Student models**: Larger variants (B5-B7, L2) trained on labeled + pseudo-labeled data

The Noisy Student methodology achieves performance gains by using progressively larger student models that have greater capacity to learn from noisy pseudo-labels. The README at [README.md:58-59]() references training scripts that demonstrate variant selection for ImageNet experiments.

**Sources:** [README.md:58-59](), [efficientnet_builder.py:170-213]()

## Variant Usage Examples

### Training Script Configuration

From the ImageNet training workflow documented in [README.md:56-64]():

```bash
# Train with specific EfficientNet variant
# User fills in: model_name='efficientnet-b7'
bash local_scripts/imagenet/train.sh
```

The training script passes the model name to `main.py`, which calls `efficientnet_builder.build_model()` with the appropriate variant string.

### Model Size Progression

A typical Noisy Student Training progression:

1. **Initial Teacher (B0)**: Train on labeled ImageNet data
2. **Student (B1)**: Train on labeled + pseudo-labeled data with B0 as teacher
3. **Iterate**: Use B1 as teacher for B3 student, B3 as teacher for B5, etc.
4. **Final Model (B7/L2)**: Largest student achieves best accuracy

Each iteration uses a larger model variant, exploiting the compound scaling to increase capacity systematically.

**Sources:** [README.md:1-101]()

## Parameter Persistence

The `build_model()` function optionally saves model configuration to disk:

```python
# From efficientnet_builder.py:198-207
if model_dir:
    param_file = os.path.join(model_dir, 'model_params.txt')
    if not tf.gfile.Exists(param_file):
        with tf.gfile.GFile(param_file, 'w') as f:
            f.write('model_name= %s\n\n' % model_name)
            f.write('global_params= %s\n\n' % str(global_params))
            f.write('blocks_args= %s\n\n' % str(blocks_args))
```

This creates a `model_params.txt` file in the model directory documenting the exact configuration used, enabling reproducibility and debugging.

**Sources:** [efficientnet_builder.py:198-207]()

---

# Page: MBConv Blocks and Architecture

# MBConv Blocks and Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [efficientnet_builder.py](efficientnet_builder.py)
- [efficientnet_model.py](efficientnet_model.py)

</details>



This document describes the internal architecture of MBConv (Mobile Inverted Residual Bottleneck) blocks and the overall EfficientNet model structure. MBConv blocks are the fundamental building blocks of EfficientNet, implementing an efficient convolution design inspired by MobileNetV2. This page focuses on the block-level architecture, including expansion layers, depthwise convolutions, Squeeze-and-Excitation modules, and stochastic depth. For information about model variants and the compound scaling strategy (width, depth, resolution coefficients), see [Model Variants and Scaling](#7.1).

**Sources:** [efficientnet_model.py:1-506]()

## MBConv Block Structure

The `MBConvBlock` class implements the Mobile Inverted Residual Bottleneck architecture. Each block consists of four main phases executed sequentially: expansion, depthwise convolution, Squeeze-and-Excitation (optional), and projection.

### Block Data Flow

```mermaid
graph TB
    Input["Input Tensor<br/>(input_filters channels)"]
    
    CheckExpand{"expand_ratio != 1?"}
    Input --> CheckExpand
    
    Expand["Expansion Phase<br/>_expand_conv: Conv2D 1x1<br/>filters = input_filters * expand_ratio<br/>_bn0: TpuBatchNormalization<br/>_relu_fn: swish"]
    Skip1["Skip Expansion"]
    
    CheckExpand -->|Yes| Expand
    CheckExpand -->|No| Skip1
    
    Expand --> DW
    Skip1 --> DW
    
    DW["Depthwise Convolution Phase<br/>_depthwise_conv: DepthwiseConv2D<br/>kernel_size x kernel_size<br/>strides from block_args<br/>_bn1: TpuBatchNormalization<br/>_relu_fn: swish"]
    
    CheckSE{"_has_se?<br/>(se_ratio > 0)"}
    DW --> CheckSE
    
    SE["Squeeze-and-Excitation<br/>_call_se()<br/>1. GlobalAvgPool (spatial_dims)<br/>2. _se_reduce: Conv2D 1x1<br/>   (num_reduced_filters)<br/>3. swish activation<br/>4. _se_expand: Conv2D 1x1<br/>5. sigmoid * input"]
    Skip2["Skip SE"]
    
    CheckSE -->|Yes| SE
    CheckSE -->|No| Skip2
    
    SE --> Proj
    Skip2 --> Proj
    
    Proj["Projection Phase<br/>_project_conv: Conv2D 1x1<br/>output_filters channels<br/>_bn2: TpuBatchNormalization<br/>(no activation)"]
    
    CheckSkip{"id_skip and<br/>strides == 1 and<br/>input_filters == output_filters?"}
    Proj --> CheckSkip
    
    StochDepth["Stochastic Depth<br/>utils.stochastic_depth()<br/>randomly drop entire block"]
    Add["Add Skip Connection<br/>tf.add(x, inputs)"]
    NoSkip["No Skip Connection"]
    
    CheckSkip -->|Yes| StochDepth
    StochDepth --> Add
    CheckSkip -->|No| NoSkip
    
    Add --> Output
    NoSkip --> Output
    
    Output["Output Tensor<br/>(output_filters channels)"]
```

**Sources:** [efficientnet_model.py:146-328](), [efficientnet_model.py:283-327]()

### Phase Implementations

#### Expansion Phase

The expansion phase increases channel dimensionality using a 1x1 convolution. This phase is skipped when `expand_ratio == 1`.

| Component | Type | Configuration |
|-----------|------|---------------|
| `_expand_conv` | `tf.layers.Conv2D` | 1x1 kernel, `input_filters * expand_ratio` output channels |
| `_bn0` | `TpuBatchNormalization` | Momentum: 0.99, epsilon: 1e-3 |
| Activation | `swish` | Applied after batch norm |

**Sources:** [efficientnet_model.py:189-206](), [efficientnet_model.py:295-299]()

#### Depthwise Convolution Phase

Depthwise convolution applies a single filter per input channel, reducing computational cost while maintaining spatial resolution.

| Component | Type | Configuration |
|-----------|------|---------------|
| `_depthwise_conv` | `utils.DepthwiseConv2D` | `kernel_size x kernel_size`, strides from `block_args` |
| `_bn1` | `TpuBatchNormalization` | Same parameters as `_bn0` |
| Activation | `swish` | Applied after batch norm |

**Sources:** [efficientnet_model.py:208-224](), [efficientnet_model.py:302-305]()

#### Squeeze-and-Excitation (SE) Module

The SE module recalibrates channel-wise feature responses through a two-step attention mechanism. It is only applied when `se_ratio` is specified and within (0, 1].

```mermaid
graph LR
    Input["Input Tensor<br/>(H x W x C)"]
    
    GAP["Global Average Pooling<br/>tf.reduce_mean()<br/>over spatial_dims<br/>(1 x 1 x C)"]
    
    Reduce["Reduce Convolution<br/>_se_reduce<br/>Conv2D 1x1<br/>(num_reduced_filters)<br/>num_reduced_filters = max(1, input_filters * se_ratio)"]
    
    Swish1["swish Activation"]
    
    Expand["Expand Convolution<br/>_se_expand<br/>Conv2D 1x1<br/>(C filters)"]
    
    Sigmoid["Sigmoid Activation<br/>(attention weights)"]
    
    Multiply["Element-wise Multiply<br/>sigmoid * input"]
    
    Output["Output Tensor<br/>(H x W x C)"]
    
    Input --> GAP
    GAP --> Reduce
    Reduce --> Swish1
    Swish1 --> Expand
    Expand --> Sigmoid
    Sigmoid --> Multiply
    Input --> Multiply
    Multiply --> Output
```

**Sources:** [efficientnet_model.py:226-248](), [efficientnet_model.py:268-281](), [efficientnet_model.py:307-309]()

#### Projection Phase

The projection phase maps the expanded channels back to the target output dimensionality using a 1x1 convolution without activation (linear bottleneck).

| Component | Type | Configuration |
|-----------|------|---------------|
| `_project_conv` | `tf.layers.Conv2D` | 1x1 kernel, `output_filters` channels |
| `_bn2` | `TpuBatchNormalization` | Same parameters as other BN layers |
| Activation | None | Linear projection preserves information |

**Sources:** [efficientnet_model.py:249-266](), [efficientnet_model.py:313-314]()

#### Skip Connection and Stochastic Depth

Skip connections enable residual learning when input and output dimensions match. Stochastic depth randomly drops entire blocks during training to improve regularization.

```python
# Conditions for skip connection
if all(s == 1 for s in self._block_args.strides) and \
   self._block_args.input_filters == self._block_args.output_filters:
    # Apply stochastic depth
    if stochastic_depth_rate:
        x = utils.stochastic_depth(x, training, stochastic_depth_rate)
    x = tf.add(x, inputs)  # Residual connection
```

The `stochastic_depth_rate` increases linearly from 0 to `global_params.stochastic_depth_rate` across blocks, with deeper blocks having higher drop rates.

**Sources:** [efficientnet_model.py:315-325](), [efficientnet_model.py:477-483]()

## Block Configuration

### BlockArgs Namedtuple

Block configuration is encapsulated in the `BlockArgs` namedtuple:

| Field | Type | Description |
|-------|------|-------------|
| `kernel_size` | int | Depthwise convolution kernel size (3 or 5) |
| `num_repeat` | int | Number of times to repeat this block |
| `input_filters` | int | Number of input channels (before scaling) |
| `output_filters` | int | Number of output channels (before scaling) |
| `expand_ratio` | int | Channel expansion multiplier (1, 4, or 6) |
| `id_skip` | bool | Whether to apply skip connection |
| `strides` | list[int] | Convolution strides [height, width] |
| `se_ratio` | float | SE reduction ratio (typically 0.25) |
| `conv_type` | int | Convolution type (0 = MBConv) |

**Sources:** [efficientnet_model.py:57-63]()

### Block String Notation

The `BlockDecoder` class provides a compact string notation for specifying block configurations. This notation is used in [efficientnet_builder.py:128-133]() to define the base EfficientNet architecture.

#### String Format

Format: `r{repeats}_k{kernel}_s{strides}_e{expansion}_i{input_filters}_o{output_filters}_se{se_ratio}_c{conv_type}`

Example: `'r2_k3_s22_e6_i16_o24_se0.25'`
- Repeat 2 times
- Kernel size 3x3
- Strides 2x2 (spatial downsampling)
- Expansion ratio 6
- 16 input filters → 24 output filters
- SE ratio 0.25
- Conv type 0 (MBConv)

**Sources:** [efficientnet_builder.py:49-93](), [efficientnet_builder.py:52-75]()

### Base Block Configuration

The default EfficientNet architecture consists of 7 block groups with varying configurations:

```python
blocks_args = [
    'r1_k3_s11_e1_i32_o16_se0.25',   # Stage 1: MBConv1, k3x3
    'r2_k3_s22_e6_i16_o24_se0.25',   # Stage 2: MBConv6, k3x3
    'r2_k5_s22_e6_i24_o40_se0.25',   # Stage 3: MBConv6, k5x5
    'r3_k3_s22_e6_i40_o80_se0.25',   # Stage 4: MBConv6, k3x3
    'r3_k5_s11_e6_i80_o112_se0.25',  # Stage 5: MBConv6, k5x5
    'r4_k5_s22_e6_i112_o192_se0.25', # Stage 6: MBConv6, k5x5
    'r1_k3_s11_e6_i192_o320_se0.25', # Stage 7: MBConv6, k3x3
]
```

For small images (SVHN), strides in stages 2 and 3 are modified from `s22` to `s11` to prevent excessive downsampling when `FLAGS.small_image_model` is set.

**Sources:** [efficientnet_builder.py:128-136]()

## Overall Model Architecture

The `Model` class (extending `tf.keras.Model`) assembles the complete EfficientNet architecture from three components: stem, blocks, and head.

```mermaid
graph TD
    Input["Input Image<br/>(batch, H, W, 3)"]
    
    Stem["Stem Layer<br/>_conv_stem: Conv2D 3x3, stride 2<br/>round_filters(32) channels<br/>_bn0: TpuBatchNormalization<br/>swish activation"]
    
    Input --> Stem
    
    Blocks["MBConv Blocks<br/>_blocks[0..N-1]<br/>Each block constructed from blocks_args<br/>Filters scaled by round_filters()<br/>Repeats scaled by round_repeats()"]
    
    Stem --> Blocks
    
    Head["Head Layer<br/>_conv_head: Conv2D 1x1<br/>round_filters(1280) channels<br/>_bn1: TpuBatchNormalization<br/>swish activation<br/>_avg_pooling: GlobalAveragePooling2D<br/>_dropout: Dropout (if dropout_rate > 0)<br/>_fc: Dense(num_classes)"]
    
    Blocks --> Head
    
    Output["Logits<br/>(batch, num_classes)"]
    
    Head --> Output
```

**Sources:** [efficientnet_model.py:330-506](), [efficientnet_model.py:365-445]()

### Stem Construction

The stem layer performs initial feature extraction:

| Component | Configuration |
|-----------|---------------|
| `_conv_stem` | Conv2D 3x3, stride 2, `round_filters(32)` output channels |
| `_bn0` | TpuBatchNormalization |
| Activation | `swish` |
| Trainable | Controlled by `FLAGS.fix_layer_num == -1` |

**Sources:** [efficientnet_model.py:401-418](), [efficientnet_model.py:459-465]()

### Block Assembly

Blocks are constructed by iterating through `blocks_args` and creating multiple `MBConvBlock` instances based on `num_repeat`:

```python
for block_args in self._blocks_args:
    # Scale filters and repeats based on width/depth coefficients
    block_args = block_args._replace(
        input_filters=round_filters(block_args.input_filters, self._global_params),
        output_filters=round_filters(block_args.output_filters, self._global_params),
        num_repeat=round_repeats(block_args.num_repeat, self._global_params))
    
    # First block in each stage (handles stride and filter changes)
    self._blocks.append(MBConvBlock(block_args, self._global_params, ...))
    
    # Repeat blocks (stride 1, same input/output filters)
    for _ in range(block_args.num_repeat - 1):
        block_args = block_args._replace(input_filters=block_args.output_filters, strides=[1, 1])
        self._blocks.append(MBConvBlock(block_args, self._global_params, ...))
```

The `trainable` flag for each block is determined by comparing the block index with `FLAGS.fix_layer_num`, enabling partial fine-tuning.

**Sources:** [efficientnet_model.py:367-392]()

### Head Construction

The classification head produces final predictions:

| Component | Configuration |
|-----------|---------------|
| `_conv_head` | Conv2D 1x1, `round_filters(1280)` channels |
| `_bn1` | TpuBatchNormalization |
| `_avg_pooling` | GlobalAveragePooling2D |
| `_dropout` | Dropout with `global_params.dropout_rate` (if > 0) |
| `_fc` | Dense layer, `num_classes` outputs |

**Sources:** [efficientnet_model.py:420-444](), [efficientnet_model.py:494-504]()

## Implementation Details

### Filter and Repeat Scaling

The `round_filters()` and `round_repeats()` functions apply compound scaling:

**`round_filters(filters, global_params)`**
- Multiplies base filter count by `width_coefficient`
- Rounds to nearest multiple of `depth_divisor` (default 8)
- Ensures rounded value doesn't decrease by more than 10%

**`round_repeats(repeats, global_params)`**
- Multiplies base repeat count by `depth_coefficient`
- Rounds up using `math.ceil()`

**Sources:** [efficientnet_model.py:119-143]()

### Trainability Control

Layer trainability is controlled through two mechanisms:

1. **`FLAGS.fix_layer_num`**: Layers with index < `fix_layer_num` are frozen (non-trainable)
2. **Block-level `trainable` parameter**: Passed to convolution and batch norm layers

This enables transfer learning scenarios where early layers are frozen while fine-tuning later layers.

**Sources:** [efficientnet_model.py:383](), [efficientnet_model.py:410](), [efficientnet_model.py:416]()

### Endpoints Dictionary

The model maintains an `endpoints` dictionary containing intermediate activations:

| Key | Description |
|-----|-------------|
| `'stem'` | Output of stem layer |
| `'block_{idx}'` | Output of block at index `idx` |
| `'reduction_{idx}'` | Output at spatial reduction points |
| `'block_{idx}/expansion_output'` | Output after expansion phase in block |
| `'global_pool'` | Output after global average pooling |
| `'head'` | Final logits |

These endpoints enable feature extraction at different depths for tasks like object detection or segmentation.

**Sources:** [efficientnet_model.py:458-505](), [efficientnet_model.py:311]()

### Initialization

Custom initializers ensure proper weight initialization:

- **`conv_kernel_initializer`**: Normal distribution with `stddev = sqrt(2 / fan_out)` for convolutional layers
- **`dense_kernel_initializer`**: Uniform distribution in `[-1/sqrt(fan_in), 1/sqrt(fan_in)]` for dense layers

**Sources:** [efficientnet_model.py:74-116]()

### Building Models

The `build_model()` function in `efficientnet_builder.py` provides a high-level interface:

```python
logits, endpoints = efficientnet_builder.build_model(
    images=input_tensor,
    model_name='efficientnet-b0',
    training=True,
    override_params={'num_classes': 10},  # Override for SVHN
    model_dir='/tmp/model',
    use_adv_bn=False,
    is_teacher=False
)
```

**Sources:** [efficientnet_builder.py:170-213]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.py](main.py)
- [utils.py](utils.py)

</details>



This page covers advanced configuration and optimization techniques for Noisy Student Training. Topics include TPU-specific optimizations for memory efficiency and computational throughput, distributed training strategies for handling large-scale datasets, and hyperparameter configuration for different model sizes and datasets.

For basic training and evaluation workflows, see [Getting Started](#2). For model architecture details, see [EfficientNet Architecture](#7). For detailed API reference of command-line flags, see [Command-Line Arguments](#9.1).

## Overview of Advanced Configuration

The Noisy Student Training implementation includes several advanced features designed for large-scale distributed training on Google Cloud TPU infrastructure, though it also supports CPU/GPU execution. The key advanced topics are:

1. **TPU Optimization** - Memory and compute optimizations including bfloat16 precision, cross-replica batch normalization, and input transposition
2. **Distributed Training and Sharding** - Strategies for parallelizing prediction and filtering across multiple workers
3. **Hyperparameter Configuration** - Learning rate schedules, augmentation strategies, and unlabeled data ratios that scale with model size

## TPU-Specific Optimizations

### Mixed Precision Training with bfloat16

The codebase uses bfloat16 (Brain Floating Point) precision to reduce memory footprint and accelerate computation on TPUs. When `use_bfloat16=True`, model computations are performed in bfloat16 while accumulating gradients in float32 for numerical stability.

**bfloat16 Precision Flow**

```mermaid
graph TD
    Input["Input Images<br/>(float32)"]
    BFloat16Scope["tf.tpu.bfloat16_scope()"]
    ModelCompute["Model Forward Pass<br/>(bfloat16 activations)"]
    CastFloat32["tf.cast(logits, tf.float32)"]
    LossCompute["Loss Computation<br/>(float32)"]
    GradCompute["Gradient Computation<br/>(float32 accumulation)"]
    
    Input --> BFloat16Scope
    BFloat16Scope --> ModelCompute
    ModelCompute --> CastFloat32
    CastFloat32 --> LossCompute
    LossCompute --> GradCompute
```

The implementation wraps model building in a bfloat16 scope and casts outputs back to float32:

```python
if params['use_bfloat16']:
    with tf.tpu.bfloat16_scope():
        logits = tf.cast(build_model(), tf.float32)
else:
    logits = build_model()
```

Sources: [main.py:419-423](), [main.py:169-171]()

### Cross-Replica Batch Normalization

The `TpuBatchNormalization` class implements synchronized batch normalization across TPU cores. Instead of computing batch statistics independently on each core, it aggregates statistics across multiple replicas to improve normalization quality.

**Cross-Replica Batch Normalization Architecture**

```mermaid
graph TB
    subgraph "TPU Core 0"
        Input0["Input Batch 0"]
        LocalMean0["Shard Mean 0"]
        LocalVar0["Shard Variance 0"]
    end
    
    subgraph "TPU Core 1"
        Input1["Input Batch 1"]
        LocalMean1["Shard Mean 1"]
        LocalVar1["Shard Variance 1"]
    end
    
    subgraph "TPU Core N"
        InputN["Input Batch N"]
        LocalMeanN["Shard Mean N"]
        LocalVarN["Shard Variance N"]
    end
    
    CrossReplicaSum["tf.tpu.cross_replica_sum<br/>with group_assignment"]
    GroupMean["Group Mean<br/>E[X]"]
    GroupVar["Group Variance<br/>E[X²] - E[X]²"]
    Normalize["Normalize with<br/>group statistics"]
    
    LocalMean0 --> CrossReplicaSum
    LocalMean1 --> CrossReplicaSum
    LocalMeanN --> CrossReplicaSum
    
    LocalVar0 --> CrossReplicaSum
    LocalVar1 --> CrossReplicaSum
    LocalVarN --> CrossReplicaSum
    
    CrossReplicaSum --> GroupMean
    CrossReplicaSum --> GroupVar
    GroupMean --> Normalize
    GroupVar --> Normalize
```

The `TpuBatchNormalization._cross_replica_average` method computes variance using the identity: `Var[X] = E[X²] - E[X]²`

| Configuration | `num_shards_per_group` | Behavior |
|--------------|------------------------|----------|
| Small TPU (≤8 cores) | 1 | No cross-replica averaging (shard-local statistics) |
| Medium TPU (16-64 cores) | 8 | Average across 8 cores per group |
| Large TPU (>64 cores) | `num_shards // 8` | Adaptive grouping based on total cores |
| Manual Override | Set via `--num_shards_per_group` flag | User-specified grouping |

Sources: [utils.py:100-154](), [main.py:262-263]()

### Input Transposition Optimization

When `transpose_input=True` for TPU training, the data format is transformed from `NHWC` (batch, height, width, channels) to `HWCN` (height, width, channels, batch). This improves memory access patterns for TPU matrix units.

```python
if FLAGS.transpose_input and mode == tf.estimator.ModeKeys.TRAIN:
    image = tf.transpose(image, [3, 0, 1, 2])  # HWCN to NHWC
```

**Note**: The comment in the code appears reversed - the transpose actually converts from `NHWC` to `HWCN` during preprocessing, and the model internally handles the transposed layout.

Sources: [main.py:164-166](), [main.py:330-331]()

## Distributed Training and Sharding

### Multi-Worker Prediction Pipeline

For large datasets like ImageNet, prediction is distributed across multiple workers, each processing a subset of shards. The standard configuration uses **128 shards** split across workers.

**Distributed Prediction Architecture**

```mermaid
graph TB
    UnlabeledData["Unlabeled Dataset<br/>Split into 128 shards"]
    
    subgraph "Worker 0"
        Pred0["predict.sh --shard_id=0"]
        TPUEst0["TPUEstimator<br/>mode=predict"]
        Out0["train-info-00000-of-00128-*.tfrecord"]
    end
    
    subgraph "Worker 1"
        Pred1["predict.sh --shard_id=1"]
        TPUEst1["TPUEstimator<br/>mode=predict"]
        Out1["train-info-00001-of-00128-*.tfrecord"]
    end
    
    subgraph "Worker N"
        PredN["predict.sh --shard_id=127"]
        TPUEstN["TPUEstimator<br/>mode=predict"]
        OutN["train-info-00127-of-00128-*.tfrecord"]
    end
    
    UnlabeledData --> Pred0
    UnlabeledData --> Pred1
    UnlabeledData --> PredN
    
    Pred0 --> TPUEst0
    Pred1 --> TPUEst1
    PredN --> TPUEstN
    
    TPUEst0 --> Out0
    TPUEst1 --> Out1
    TPUEstN --> OutN
    
    Out0 --> Aggregate["Aggregation in<br/>filter_unlabel.py"]
    Out1 --> Aggregate
    OutN --> Aggregate
```

Each worker writes predictions to shard-specific files following the pattern: `train-info-{shard_id:05d}-of-{num_shards:05d}-{worker_id:05d}`.

Sources: [utils.py:439-444](), [utils.py:451-480]()

### Two-Phase Filtering Strategy

The filtering process uses a two-phase approach to handle distributed statistics collection and threshold calculation:

**Phase 1: Statistics Collection**

```mermaid
graph LR
    Shard0["Prediction Shard 0"]
    Shard1["Prediction Shard 1"]
    ShardN["Prediction Shard 127"]
    
    Stats0["filter_unlabel.py<br/>--only_get_stats=1<br/>--shard_id=0"]
    Stats1["filter_unlabel.py<br/>--only_get_stats=1<br/>--shard_id=1"]
    StatsN["filter_unlabel.py<br/>--only_get_stats=1<br/>--shard_id=127"]
    
    Prelim0["prelim_stats_0.json"]
    Prelim1["prelim_stats_1.json"]
    PrelimN["prelim_stats_127.json"]
    
    Shard0 --> Stats0
    Shard1 --> Stats1
    ShardN --> StatsN
    
    Stats0 --> Prelim0
    Stats1 --> Prelim1
    StatsN --> PrelimN
    
    Prelim0 --> Master["Master Job<br/>shard_id=0<br/>Aggregates statistics"]
    Prelim1 --> Master
    PrelimN --> Master
    
    Master --> Threshold["threshold.json<br/>Per-class cutoffs"]
```

**Phase 2: Filtering Execution**

```mermaid
graph LR
    Threshold["threshold.json"]
    
    Filter0["filter_unlabel.py<br/>--only_get_stats=0<br/>--shard_id=0"]
    Filter1["filter_unlabel.py<br/>--only_get_stats=0<br/>--shard_id=1"]
    FilterN["filter_unlabel.py<br/>--only_get_stats=0<br/>--shard_id=127"]
    
    Filtered0["Filtered TFRecords<br/>Shard 0"]
    Filtered1["Filtered TFRecords<br/>Shard 1"]
    FilteredN["Filtered TFRecords<br/>Shard 127"]
    
    Threshold --> Filter0
    Threshold --> Filter1
    Threshold --> FilterN
    
    Filter0 --> Filtered0
    Filter1 --> Filtered1
    FilterN --> FilteredN
```

The master job (always `shard_id=0`) aggregates preliminary statistics and calculates per-class confidence thresholds to ensure approximately equal samples per class.

Sources: Based on shell script patterns in ImageNet and SVHN workflows

### TPU Configuration Parameters

The `TPUEstimator` configuration exposes several parameters for distributed training:

| Parameter | Flag | Description | Typical Value |
|-----------|------|-------------|---------------|
| `num_shards` | `--num_tpu_cores` | Total TPU cores available | 8, 32, 128, 512 |
| `iterations_per_loop` | `--iterations_per_loop` | Steps per TPU loop before syncing | 1000 |
| `per_host_input_for_training` | N/A (hardcoded) | Input pipeline mode | `PER_HOST_V2` |
| `save_checkpoints_steps` | `--save_checkpoints_steps` | Checkpoint frequency | 1000 |

Sources: [main.py:719-742]()

## Hyperparameter Configuration

### Learning Rate Schedules

The `build_learning_rate` function in `utils.py` supports multiple decay strategies:

**Learning Rate Decay Strategies**

```mermaid
graph TD
    GlobalStep["global_step"]
    WarmupCheck{"step < warmup_steps?"}
    WarmupLR["Linear Warmup<br/>lr = initial_lr * step / warmup_steps"]
    
    DecayType{"lr_decay_type?"}
    ExpDecay["Exponential Decay<br/>lr = initial_lr * decay_factor^(step/decay_steps)"]
    CosDecay["Cosine Decay<br/>lr = 0.5 * initial_lr * (1 + cos(π * step / total_steps))"]
    ConstLR["Constant<br/>lr = initial_lr"]
    
    FinalLR["Final Learning Rate"]
    
    GlobalStep --> WarmupCheck
    WarmupCheck -->|Yes| WarmupLR
    WarmupCheck -->|No| DecayType
    
    DecayType -->|exponential| ExpDecay
    DecayType -->|cosine| CosDecay
    DecayType -->|constant| ConstLR
    
    WarmupLR --> FinalLR
    ExpDecay --> FinalLR
    CosDecay --> FinalLR
    ConstLR --> FinalLR
```

**Exponential Decay Configuration** (default for Noisy Student):
- `decay_factor=0.97` (hardcoded in `build_learning_rate`)
- `decay_epochs=2.4 * train_ratio` (default, unless `final_base_lr` is specified)
- Staircase decay: learning rate updates every `decay_steps = steps_per_epoch * decay_epochs`

**Learning Rate Scaling**: The base learning rate is scaled linearly with batch size:
```python
scaled_lr = base_learning_rate * (real_train_batch_size / 256.0)
```

Sources: [utils.py:39-74](), [main.py:563-584]()

### Optimizer Configuration

The `build_optimizer` function supports three optimizer types:

| Optimizer | Flag Value | Key Parameters | Typical Use Case |
|-----------|-----------|----------------|------------------|
| SGD | `sgd` | Learning rate only | Baseline experiments |
| Momentum | `momentum` | Learning rate, momentum=0.9 | Standard training |
| RMSProp | `rmsprop` (default) | Learning rate, decay=0.9, epsilon=0.001, momentum=0.9 | ImageNet training |

Sources: [utils.py:77-97]()

### Regularization Strategies

The codebase implements multiple regularization techniques that scale with model capacity:

**Regularization Configuration by Model Size**

| Model | Dropout Rate | Stochastic Depth | Weight Decay | Label Smoothing |
|-------|--------------|------------------|--------------|-----------------|
| EfficientNet-B0 | 0.2 (default) | 0.0-0.2 | 1e-5 | 0.1 |
| EfficientNet-B7 | 0.5 | 0.2-0.3 | 1e-5 | 0.1 |
| EfficientNet-L2 | 0.5 | 0.5 | 1e-5 | 0.1 |

These are controlled via command-line flags:
- `--dropout_rate`: Final output layer dropout
- `--stochastic_depth_rate`: Per-block drop probability (implemented via `utils.stochastic_depth`)
- `--weight_decay`: L2 regularization coefficient
- `--label_smoothing`: Smoothing parameter for cross-entropy loss

**Stochastic Depth Implementation**:
```python
def stochastic_depth(inputs, is_training, stochastic_depth_rate):
    if not is_training:
        return inputs
    keep_prob = 1.0 - stochastic_depth_rate
    random_tensor = keep_prob + tf.random_uniform([batch_size, 1, 1, 1])
    binary_tensor = tf.floor(random_tensor)
    output = tf.div(inputs, keep_prob) * binary_tensor
    return output
```

During training, each block is randomly dropped with probability `stochastic_depth_rate`, and outputs are scaled by `1 / keep_prob` to maintain expected values.

Sources: [main.py:377-380](), [main.py:183-196](), [utils.py:157-172]()

### Data Augmentation Configuration

Augmentation intensity scales with model size, controlled by `--augment_name` and `--randaug_mag`:

**Augmentation Strategy Mapping**

| Flag Setting | Augmentation Method | Typical Model Range | Magnitude |
|--------------|---------------------|---------------------|-----------|
| `augment_name=None` | Standard crop + flip | N/A | N/A |
| `augment_name=v1` | RandAugment | B0-B7, L2 | 10-27 |
| `remove_aug=True` | Center crop (no augmentation) | Evaluation only | N/A |

**RandAugment Parameters**:
- `--randaug_mag`: Magnitude of augmentation operations (0-30), default=27
- `--randaug_layer`: Number of augmentation operations to apply, default=2
- `--cutout_op`: Whether to include Cutout operation in RandAugment, default=True

Sources: [main.py:240-242](), [main.py:244-245](), [main.py:256-260](), [main.py:279]()

### Unlabeled Data Ratio Configuration

The ratio of unlabeled to labeled samples in each batch is controlled by `--unlabel_ratio`:

**Batch Composition**:
```
labeled_batch_size = train_batch_size
unlabeled_batch_size = train_batch_size * unlabel_ratio
total_batch_size = labeled_batch_size + unlabeled_batch_size
```

**Recommended Unlabeled Ratios by Model**:

| Model Size | Parameter Count | Unlabeled Ratio | Rationale |
|------------|----------------|-----------------|-----------|
| B0 | 5.3M | 1.0 (1:1) | Smaller models require less unlabeled data |
| B1-B4 | 7.8M - 19M | 2.0-3.0 (2:1 to 3:1) | Standard configuration |
| B5-B7 | 30M - 66M | 3.0-5.0 (3:1 to 5:1) | Larger models benefit from more unlabeled data |
| L2 | 480M | 5.0-7.0 (5:1 to 7:1) | Massive models require aggressive pseudo-labeling |

**Teacher Softmax Temperature**: Controls the "softness" of pseudo-labels via `--teacher_softmax_temp`:
- `-1` (default): Hard labels (one-hot encoding from argmax prediction)
- `> 0`: Soft labels with temperature scaling (e.g., `1.0`, `2.0`)

When using soft labels, the teacher probability distribution is scaled:
```python
scaled_prob = tf.pow(features['unl_probs'], 1 / teacher_softmax_temp)
unl_teacher_prob = scaled_prob / tf.reduce_sum(scaled_prob, axis=-1, keepdims=True)
```

Sources: [main.py:217-219](), [main.py:222-224](), [main.py:489-541]()

### Training Schedule Adjustment

The `--train_ratio` flag scales both training steps and decay epochs proportionally:

```python
if FLAGS.train_ratio != 1:
    FLAGS.train_last_step_num *= FLAGS.train_ratio
    FLAGS.train_steps *= FLAGS.train_ratio
    decay_epochs = 2.4 * FLAGS.train_ratio
```

For example, setting `--train_ratio=2.0` doubles the training duration, useful for:
- Fine-tuning with smaller learning rates
- Training larger models that require more iterations to converge
- Extending training when using high unlabeled ratios

Sources: [main.py:83-86](), [main.py:705-709](), [main.py:577]()

### Special TPU Batch Size Handling

On TPU, each core must process at least one labeled sample. When `train_batch_size < num_tpu_cores`, use `--label_data_sample_prob` to mask some labeled samples:

```python
if FLAGS.label_data_sample_prob != 1:
    random_mask = tf.floor(
        FLAGS.label_data_sample_prob + tf.random_uniform(tf.shape(lab_loss)))
    lab_loss = tf.reduce_mean(lab_loss * random_mask)
```

This enables effective batch sizes smaller than the number of TPU cores while maintaining the constraint that each core receives data.

Sources: [main.py:265-270](), [main.py:507-514]()

## Configuration Best Practices

### Memory Optimization Checklist

- ✓ Enable `--use_bfloat16=True` for TPU training (reduces memory by ~50%)
- ✓ Use `--transpose_input=True` on TPU for better memory access patterns
- ✓ Adjust `--num_shards_per_group` based on TPU pod size (typically 8 for medium pods)
- ✓ Set `--iterations_per_loop=1000` or higher to reduce host-TPU communication

### Distributed Training Checklist

- ✓ Use 128 shards for large-scale prediction (`num_shards=128` in shell scripts)
- ✓ Run filtering in two phases: statistics collection then actual filtering
- ✓ Ensure master job (`shard_id=0`) runs on a machine with sufficient memory for aggregation
- ✓ Configure checkpoint saving frequency to avoid I/O bottlenecks (`--save_checkpoints_steps`)

### Hyperparameter Tuning Checklist

- ✓ Scale learning rate linearly with batch size: `lr = base_lr * (batch_size / 256)`
- ✓ Increase dropout and stochastic depth for larger models (see table above)
- ✓ Use higher unlabeled ratios for larger models (1:1 for B0, 3:1+ for B5-B7)
- ✓ Start with hard pseudo-labels (`--teacher_softmax_temp=-1`), experiment with soft labels later
- ✓ Use RandAugment with magnitude 15-27, higher for larger models

Sources: [main.py:169-171](), [main.py:164-166](), [main.py:262-263](), [main.py:146-152]()

---

# Page: TPU Optimization

# TPU Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.py](main.py)
- [utils.py](utils.py)

</details>



This page documents the Tensor Processing Unit (TPU) specific optimizations implemented in the Noisy Student Training codebase. These optimizations are critical for achieving high performance when training large EfficientNet models on Google Cloud TPUs.

For general training configuration, see [Hyperparameter Configuration](#8.3). For distributed prediction strategies, see [Distributed Training and Sharding](#8.2).

## Overview

The codebase implements four primary TPU optimizations:

| Optimization | Purpose | Controlled By |
|-------------|---------|---------------|
| **bfloat16 Precision** | Reduce memory and increase throughput | `--use_bfloat16` |
| **Cross-Replica Batch Normalization** | Accurate batch statistics across TPU cores | `TpuBatchNormalization` class, `--num_shards_per_group` |
| **Data Transposition** | Optimize memory layout for XLA compiler | `--transpose_input` |
| **CrossShardOptimizer** | Synchronize gradients across TPU cores | Automatic when `--use_tpu=True` |

All optimizations are enabled by default when `--use_tpu=True` is set. The system gracefully falls back to CPU/GPU execution when TPU is unavailable.

## bfloat16 Mixed Precision Training

### Architecture

```mermaid
graph TD
    subgraph "Model Building"
        INPUT["Input Image<br/>(float32)"]
        BFLOAT16_SCOPE["tf.tpu.bfloat16_scope()"]
        MODEL["efficientnet_builder.build_model()"]
        LOGITS_BF16["Logits (bfloat16)"]
        CAST["tf.cast(logits, tf.float32)"]
        LOGITS_FP32["Logits (float32)"]
    end
    
    subgraph "Loss Computation"
        LOSS_CALC["Loss Calculation<br/>(always float32)"]
        GRADIENTS["Gradients<br/>(float32)"]
    end
    
    subgraph "Configuration"
        USE_BF16["FLAGS.use_bfloat16"]
        PARAMS["params['use_bfloat16']"]
    end
    
    USE_BF16 --> PARAMS
    PARAMS --> BFLOAT16_SCOPE
    
    INPUT --> BFLOAT16_SCOPE
    BFLOAT16_SCOPE --> MODEL
    MODEL --> LOGITS_BF16
    LOGITS_BF16 --> CAST
    CAST --> LOGITS_FP32
    LOGITS_FP32 --> LOSS_CALC
    LOSS_CALC --> GRADIENTS
```

**Sources:** [main.py:419-423](), [main.py:428-435](), [main.py:169-171](), [main.py:744-746]()

### Implementation

The `use_bfloat16` flag controls mixed precision training. When enabled:

1. **Forward Pass**: Model computations execute in bfloat16 precision within `tf.tpu.bfloat16_scope()`
2. **Type Casting**: Logits are cast back to float32 before loss computation
3. **Backward Pass**: Gradients and loss calculations remain in float32 for numerical stability

```python
# main.py:419-423
if params['use_bfloat16']:
    with tf.tpu.bfloat16_scope():
        logits = tf.cast(build_model(), tf.float32)
else:
    logits = build_model()
```

**Teacher model inference** also uses bfloat16 when available:

```python
# main.py:428-435
if params['use_bfloat16']:
    with tf.tpu.bfloat16_scope():
        teacher_logits = tf.cast(build_model(
            scope='teacher_model',
            model_name=FLAGS.teacher_model_name,
            model_is_training=False,
            input_image=teacher_image,
            is_teacher=True), tf.float32)
```

### Benefits

- **2x Memory Reduction**: bfloat16 uses 16 bits vs 32 bits for float32
- **Higher Throughput**: TPUs have dedicated bfloat16 matrix multiplication units
- **Minimal Accuracy Loss**: bfloat16 maintains the same exponent range as float32 (8 bits)

**Sources:** [main.py:419-435](), [main.py:744-746]()

## Cross-Replica Batch Normalization

### Purpose

Standard batch normalization computes statistics over a single batch on a single device. On TPUs with multiple cores processing different data shards, this produces inconsistent statistics across cores. `TpuBatchNormalization` solves this by averaging statistics across TPU replicas.

### Class Architecture

```mermaid
graph TD
    subgraph "TpuBatchNormalization Class"
        INIT["__init__()<br/>Validates fused=False"]
        MOMENTS["_moments()<br/>Compute mean/variance"]
        CROSS_REPLICA["_cross_replica_average()<br/>Average across TPU cores"]
    end
    
    subgraph "Computation Flow"
        INPUT["Input Tensor"]
        SHARD_STATS["Shard Mean/Variance<br/>(per-core statistics)"]
        GROUP_ASSIGN["Group Assignment<br/>Based on num_shards_per_group"]
        REPLICA_SUM["tf.tpu.cross_replica_sum()"]
        GLOBAL_STATS["Group Mean/Variance<br/>(averaged statistics)"]
    end
    
    subgraph "Configuration"
        NUM_SHARDS["num_shards<br/>Total TPU cores"]
        NUM_SHARDS_PER_GROUP["FLAGS.num_shards_per_group"]
        AUTO_GROUPING["Auto: max(8, num_shards//8)"]
    end
    
    INPUT --> MOMENTS
    MOMENTS --> SHARD_STATS
    SHARD_STATS --> CROSS_REPLICA
    
    NUM_SHARDS --> GROUP_ASSIGN
    NUM_SHARDS_PER_GROUP --> GROUP_ASSIGN
    AUTO_GROUPING -.->|"if flag=-1"| GROUP_ASSIGN
    
    CROSS_REPLICA --> GROUP_ASSIGN
    GROUP_ASSIGN --> REPLICA_SUM
    REPLICA_SUM --> GLOBAL_STATS
```

**Sources:** [utils.py:100-154]()

### Implementation Details

The `TpuBatchNormalization` class extends `tf.layers.BatchNormalization` and overrides the `_moments` method:

**Variance Calculation Formula:**
```
Var[X] = E[X²] - E[X]²
```

**Algorithm:**
1. Compute per-shard mean and variance
2. Calculate per-shard mean-of-squares: `shard_variance + shard_mean²`
3. Average both statistics across replicas using `cross_replica_sum`
4. Recompute global variance: `E[X²] - E[X]²`

```python
# utils.py:144-151
# Compute variance using: Var[X]= E[X^2] - E[X]^2.
shard_square_of_mean = tf.math.square(shard_mean)
shard_mean_of_square = shard_variance + shard_square_of_mean
group_mean = self._cross_replica_average(
    shard_mean, num_shards_per_group)
group_mean_of_square = self._cross_replica_average(
    shard_mean_of_square, num_shards_per_group)
group_variance = group_mean_of_square - tf.math.square(group_mean)
```

**Sources:** [utils.py:128-154]()

### Group Assignment Strategy

The `num_shards_per_group` parameter controls how TPU cores are grouped for batch norm averaging:

| Configuration | Behavior |
|---------------|----------|
| `-1` (default) | Auto-configure: Skip for ≤8 cores, otherwise use `max(8, num_shards//8)` |
| `1` | No cross-replica averaging (per-core batch norm) |
| `> 1` | Average within groups of specified size |

```python
# utils.py:134-142
if FLAGS.num_shards_per_group != -1:
    num_shards_per_group = FLAGS.num_shards_per_group
else:
    if num_shards <= 8:  # Skip cross_replica for 2x2 or smaller slices.
        num_shards_per_group = 1
    else:
        num_shards_per_group = max(8, num_shards // 8)
```

**Grouping Example (32 cores, group_size=8):**
```
Group 0: [0, 1, 2, 3, 4, 5, 6, 7]
Group 1: [8, 9, 10, 11, 12, 13, 14, 15]
Group 2: [16, 17, 18, 19, 20, 21, 22, 23]
Group 3: [24, 25, 26, 27, 28, 29, 30, 31]
```

**Sources:** [utils.py:109-126](), [utils.py:134-142](), [main.py:262-263]()

## Data Transposition Optimization

### Double Transpose Strategy

TPUs process data most efficiently when spatial dimensions are innermost. The "double transpose" optimization restructures input tensors to match this layout during training.

```mermaid
graph LR
    subgraph "Without Transpose"
        NHWC1["Input: NHWC<br/>[batch, height, width, channels]"]
        MODEL1["Model Processing<br/>(standard layout)"]
    end
    
    subgraph "With Double Transpose (TPU Optimized)"
        NHWC2["Input: NHWC<br/>[batch, height, width, channels]"]
        TRANSPOSE1["First Transpose<br/>NHWC → HWCN"]
        HWCN["Transposed: HWCN<br/>[height, width, channels, batch]"]
        XLA_OPT["XLA Compiler<br/>Optimizes for TPU layout"]
        TRANSPOSE2["Second Transpose<br/>(implicit in XLA)"]
        MODEL2["Model Processing<br/>(optimized memory access)"]
    end
    
    NHWC2 --> TRANSPOSE1
    TRANSPOSE1 --> HWCN
    HWCN --> XLA_OPT
    XLA_OPT --> TRANSPOSE2
    TRANSPOSE2 --> MODEL2
```

**Sources:** [main.py:164-166](), [main.py:330-331]()

### Implementation

The transpose operation only applies during training mode:

```python
# main.py:330-331
if FLAGS.transpose_input and mode == tf.estimator.ModeKeys.TRAIN:
    image = tf.transpose(image, [3, 0, 1, 2])  # HWCN to NHWC
```

**Configuration:**
- **Flag:** `--transpose_input` (default: `True`)
- **Data Format:** Must use `channels_last` (NHWC) format
- **Incompatible with:** `channels_first` mode (GPU optimization)

```python
# main.py:326-328
if FLAGS.data_format == 'channels_first':
    assert not FLAGS.transpose_input  # channels_first only for GPU
```

### Data Format Selection

```mermaid
graph TD
    PLATFORM{"Platform?"}
    
    PLATFORM -->|TPU| TPU_CONFIG["data_format='channels_last'<br/>transpose_input=True"]
    PLATFORM -->|GPU| GPU_CONFIG["data_format='channels_first'<br/>transpose_input=False"]
    PLATFORM -->|CPU| CPU_CONFIG["data_format='channels_last'<br/>transpose_input=False"]
    
    TPU_CONFIG --> TPU_LAYOUT["NHWC with double transpose<br/>(XLA optimizes layout)"]
    GPU_CONFIG --> GPU_LAYOUT["NCHW<br/>(GPU prefers channel-first)"]
    CPU_CONFIG --> CPU_LAYOUT["NHWC<br/>(CPU pooling requires)"]
```

**Sources:** [main.py:154-159](), [main.py:321-332]()

## CrossShardOptimizer

### Purpose

The `CrossShardOptimizer` wrapper synchronizes gradient updates across all TPU cores, implementing synchronous distributed training.

### Integration Flow

```mermaid
graph TD
    subgraph "Optimizer Construction"
        BASE_OPT["base_optimizer = utils.build_optimizer(lr)<br/>(RMSProp/Momentum/SGD)"]
        USE_TPU{"FLAGS.use_tpu?"}
        WRAP["optimizer = tf.tpu.CrossShardOptimizer(base_optimizer)"]
        FINAL_OPT["Final Optimizer"]
    end
    
    subgraph "Training Step"
        COMPUTE_GRAD["Compute Gradients<br/>(per-core)"]
        ALLREDUCE["All-Reduce Gradients<br/>(cross-replica sum)"]
        APPLY_GRAD["Apply Averaged Gradients<br/>(synchronized)"]
    end
    
    BASE_OPT --> USE_TPU
    USE_TPU -->|True| WRAP
    USE_TPU -->|False| FINAL_OPT
    WRAP --> FINAL_OPT
    
    FINAL_OPT --> COMPUTE_GRAD
    COMPUTE_GRAD --> ALLREDUCE
    ALLREDUCE --> APPLY_GRAD
```

**Sources:** [main.py:587-592](), [utils.py:77-97]()

### Code Implementation

```python
# main.py:587-592
optimizer = utils.build_optimizer(learning_rate)
if FLAGS.use_tpu:
    # When using TPU, wrap the optimizer with CrossShardOptimizer which
    # handles synchronization details between different TPU cores. To the
    # user, this should look like regular synchronous training.
    optimizer = tf.tpu.CrossShardOptimizer(optimizer)
```

**Behavior:**
- **Gradient Aggregation:** Sums gradients across all TPU cores
- **Synchronous Updates:** All cores apply the same averaged gradient
- **Transparent Operation:** No user code changes required beyond wrapping

**Sources:** [main.py:587-604]()

## TPUEstimator Configuration

### Configuration Hierarchy

```mermaid
graph TD
    subgraph "TPUClusterResolver"
        TPU_NAME["FLAGS.tpu<br/>(TPU name or grpc:// URL)"]
        TPU_ZONE["FLAGS.tpu_zone"]
        GCP_PROJECT["FLAGS.gcp_project"]
        RESOLVER["tf.distribute.cluster_resolver.TPUClusterResolver"]
    end
    
    subgraph "TPUConfig"
        ITERATIONS["FLAGS.iterations_per_loop<br/>(steps per TPU loop)"]
        NUM_SHARDS["FLAGS.num_tpu_cores<br/>(total cores)"]
        PER_HOST["InputPipelineConfig.PER_HOST_V2"]
        TPU_CONFIG["tf.estimator.tpu.TPUConfig"]
    end
    
    subgraph "RunConfig"
        MODEL_DIR["FLAGS.model_dir"]
        CKPT_STEPS["FLAGS.save_checkpoints_steps"]
        LOG_STEPS["FLAGS.log_step_count_steps"]
        KEEP_CKPT["FLAGS.keep_checkpoint_max"]
        REWRITER["RewriterConfig<br/>(disable_meta_optimizer=True)"]
        RUN_CONFIG["tf.estimator.tpu.RunConfig"]
    end
    
    subgraph "TPUEstimator"
        MODEL_FN["model_fn"]
        TRAIN_BSZ["FLAGS.train_batch_size"]
        EVAL_BSZ["FLAGS.eval_batch_size"]
        PARAMS["params dict"]
        ESTIMATOR["tf.estimator.tpu.TPUEstimator"]
    end
    
    TPU_NAME --> RESOLVER
    TPU_ZONE --> RESOLVER
    GCP_PROJECT --> RESOLVER
    
    ITERATIONS --> TPU_CONFIG
    NUM_SHARDS --> TPU_CONFIG
    PER_HOST --> TPU_CONFIG
    
    RESOLVER --> RUN_CONFIG
    MODEL_DIR --> RUN_CONFIG
    CKPT_STEPS --> RUN_CONFIG
    TPU_CONFIG --> RUN_CONFIG
    REWRITER --> RUN_CONFIG
    
    RUN_CONFIG --> ESTIMATOR
    MODEL_FN --> ESTIMATOR
    TRAIN_BSZ --> ESTIMATOR
    EVAL_BSZ --> ESTIMATOR
    PARAMS --> ESTIMATOR
```

**Sources:** [main.py:711-754]()

### Key Configuration Parameters

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `iterations_per_loop` | 1000 | Number of steps executed on TPU before syncing with CPU |
| `num_tpu_cores` | None | Total number of TPU cores (auto-detected if None) |
| `per_host_input_for_training` | PER_HOST_V2 | Input pipeline distribution strategy |
| `save_checkpoints_steps` | 1000 | Checkpoint frequency |
| `keep_checkpoint_max` | 5 | Maximum checkpoints to retain |

### Meta-Optimizer Disabling

The configuration explicitly disables TensorFlow's meta-optimizer to prevent conflicts with TPU-specific optimizations:

```python
# main.py:738-741
session_config=tf.ConfigProto(
    graph_options=tf.GraphOptions(
        rewrite_options=rewriter_config_pb2.RewriterConfig(
            disable_meta_optimizer=True)))
```

This is critical because XLA compiler handles graph optimization for TPUs.

**Sources:** [main.py:720-742]()

### Batch Size Considerations

TPU batch sizes must be carefully configured for optimal performance:

```python
# main.py:747-754
est = tf.estimator.tpu.TPUEstimator(
    use_tpu=FLAGS.use_tpu,
    model_fn=model_fn,
    config=config,
    train_batch_size=FLAGS.train_batch_size,
    eval_batch_size=FLAGS.eval_batch_size,
    predict_batch_size=8,
    params=params)
```

**Requirements:**
- Training batch size should be divisible by number of TPU cores
- Typical values: 2048-8192 for ImageNet, 256-1024 for SVHN
- Larger batches improve TPU utilization but require more memory

**Sources:** [main.py:747-754](), [main.py:89-92]()

## Performance Tuning

### Recommended Settings

For different TPU configurations:

| TPU Configuration | Recommended Settings |
|-------------------|---------------------|
| **v2-8 (8 cores)** | `train_batch_size=2048`, `iterations_per_loop=1000`, `num_shards_per_group=1` |
| **v3-8 (8 cores)** | `train_batch_size=4096`, `iterations_per_loop=1000`, `num_shards_per_group=1` |
| **v3-32 (32 cores)** | `train_batch_size=8192`, `iterations_per_loop=1000`, `num_shards_per_group=8` |
| **v3-128 (128 cores)** | `train_batch_size=16384`, `iterations_per_loop=1000`, `num_shards_per_group=16` |

### Flag Reference

Complete list of TPU-related flags:

```python
--use_tpu=True                    # Enable TPU execution
--use_bfloat16=True               # Enable mixed precision
--transpose_input=True            # Enable double transpose
--data_format=channels_last       # Required for TPU
--num_shards_per_group=-1         # Auto-configure batch norm grouping
--iterations_per_loop=1000        # Steps per TPU loop
--num_tpu_cores=None              # Auto-detect cores
--tpu=<tpu-name>                  # TPU identifier
--tpu_zone=<zone>                 # GCP zone
--gcp_project=<project>           # GCP project
```

**Sources:** [main.py:96-120](), [main.py:154-171](), [main.py:262-263]()

### Debugging TPU Issues

Common issues and solutions:

| Issue | Cause | Solution |
|-------|-------|----------|
| OOM errors | Batch size too large | Reduce `train_batch_size` or use gradient accumulation |
| Slow compilation | Complex model graph | Increase `iterations_per_loop` to amortize cost |
| NaN losses | Numerical instability | Ensure loss computation in float32, check learning rate |
| Uneven core utilization | Poor batch norm grouping | Adjust `num_shards_per_group` |

**Sources:** [main.py:300-670]()

---

# Page: Distributed Training and Sharding

# Distributed Training and Sharding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [filter_unlabel.py](filter_unlabel.py)
- [main.py](main.py)
- [predict_label.py](predict_label.py)

</details>



This page describes the distributed processing strategies used in Noisy Student Training, focusing on the sharding mechanism for parallel prediction and filtering, as well as TPU-based distributed training. These techniques enable efficient processing of large-scale unlabeled datasets by parallelizing work across multiple workers.

For information about the overall training workflow and iteration process, see [Noisy Student Algorithm](#3.1). For TPU-specific optimizations such as bfloat16 and batch normalization, see [TPU Optimization](#8.1).

## Overview

The Noisy Student Training codebase employs two primary forms of distributed processing:

1. **Shard-based Distribution** - Used during prediction and filtering phases to process large unlabeled datasets in parallel across 128 default shards
2. **TPU-based Distribution** - Used during training to parallelize model training across multiple TPU cores

The shard-based approach is particularly critical for ImageNet-scale datasets, where generating predictions and filtering millions of unlabeled images on a single machine would be prohibitively slow. Each shard represents an independent partition of the data that can be processed by a separate worker, with coordination occurring only at specific synchronization points.

**Sources:** [main.py:1-815](), [predict_label.py:1-263](), [filter_unlabel.py:1-635]()

## Sharding Architecture

### Shard Organization

```mermaid
graph TB
    subgraph "Unlabeled Dataset"
        FULL["Full Unlabeled Dataset<br/>e.g., 130M ImageNet images"]
    end
    
    subgraph "Shard Distribution (128 shards by default)"
        S0["Shard 0"]
        S1["Shard 1"]
        S2["Shard 2"]
        SDOT["..."]
        S127["Shard 127"]
    end
    
    subgraph "Per-Shard Replicas"
        direction TB
        R0["Replica 0"]
        R1["Replica 1"]
        R2["Replica 2"]
        RDOT["..."]
        RN["Replica N-1"]
    end
    
    FULL --> S0
    FULL --> S1
    FULL --> S2
    FULL --> SDOT
    FULL --> S127
    
    S1 -.->|"Further divided by<br/>total_replicas"| R0
    S1 -.-> R1
    S1 -.-> R2
    S1 -.-> RDOT
    S1 -.-> RN
    
    subgraph "Worker Assignment"
        W0["Worker 0<br/>processes shard_id=X<br/>worker_id=0"]
        W1["Worker 1<br/>processes shard_id=X<br/>worker_id=1"]
        WN["Worker N<br/>processes shard_id=Y<br/>worker_id=Z"]
    end
    
    R0 --> W0
    R1 --> W1
    RN --> WN
```

**Diagram 1: Shard and Replica Organization**

The dataset is first divided into shards (128 by default), then each shard can be further divided into replicas for finer-grained parallelism. Workers process specific shard/replica combinations independently.

**Sources:** [predict_label.py:41-51](), [filter_unlabel.py:43-62]()

### File Naming Conventions

The codebase uses consistent file naming patterns to identify data by shard and replica:

| File Type | Pattern | Example |
|-----------|---------|---------|
| Input Shard | `{prefix}-{shard_id:05d}-of-{num_shards:05d}` | `train-00042-of-00128` |
| Prediction Output | `train-info-{shard_id:05d}-of-{num_shards:05d}-{worker_id:05d}` | `train-info-00042-of-00128-00001` |
| Filtered Output | `train-{task}-{shard_id:05d}-of-{num_shards:05d}` | `train-0-00042-of-00128` |
| Info Files | `info-{shard_id:05d}-of-{num_shards:05d}-{worker_id:05d}.txt` | `info-00042-of-00128-00001.txt` |

**Sources:** [utils.py]() (referenced in predict_label.py:98-111), [filter_unlabel.py:298-300]()

## Distributed Prediction

### Prediction Workflow

```mermaid
graph TD
    START["Teacher Model Checkpoint"] --> LAUNCH["Launch Parallel Workers<br/>One per shard or shard-replica"]
    
    LAUNCH --> W0["Worker 0<br/>--shard_id=0<br/>--worker_id=0"]
    LAUNCH --> W1["Worker 1<br/>--shard_id=1<br/>--worker_id=0"]
    LAUNCH --> WDOT["..."]
    LAUNCH --> WN["Worker N<br/>--shard_id=127<br/>--worker_id=M"]
    
    W0 --> COUNT0["Count Images<br/>get_num_image()"]
    W1 --> COUNT1["Count Images<br/>get_num_image()"]
    WN --> COUNTN["Count Images<br/>get_num_image()"]
    
    COUNT0 --> PRED0["Run Prediction<br/>predict_on_dataset()<br/>using TPUEstimator"]
    COUNT1 --> PRED1["Run Prediction<br/>predict_on_dataset()"]
    COUNTN --> PREDN["Run Prediction<br/>predict_on_dataset()"]
    
    PRED0 --> WRITE0["Write Predictions<br/>train-info-00000-of-00128-00000"]
    PRED1 --> WRITE1["Write Predictions<br/>train-info-00001-of-00128-00000"]
    PREDN --> WRITEN["Write Predictions<br/>train-info-00127-of-00128-0000M"]
    
    WRITE0 --> INFO0["Write Info File<br/>info-00000-of-00128-00000.txt"]
    WRITE1 --> INFO1["Write Info File<br/>info-00001-of-00128-00000.txt"]
    WRITEN --> INFON["Write Info File<br/>info-00127-of-00128-0000M.txt"]
    
    INFO0 --> DONE["All Workers Complete<br/>Ready for Filtering"]
    INFO1 --> DONE
    INFON --> DONE
```

**Diagram 2: Distributed Prediction Workflow**

Each worker independently processes its assigned shard(s) and writes prediction results to separate files. No inter-worker communication is required during this phase.

**Sources:** [predict_label.py:191-263](), [predict_label.py:124-159]()

### Prediction Implementation

The `predict_label.py` module implements the distributed prediction logic:

**Key Functions:**

- **`get_input_fn(params, raw_data=False)`** [predict_label.py:93-122]() - Constructs the input pipeline for a specific shard and replica
  - Resolves the filename based on `shard_id` and `worker_id`
  - Uses `utils.get_dst_from_filename()` to handle replica selection
  - Applies preprocessing unless `raw_data=True`

- **`get_num_image()`** [predict_label.py:160-189]() - Counts images in the assigned shard/replica
  - Checks for cached count in info file: `info-{shard_id:05d}-of-{num_shards:05d}-{worker_id:05d}.txt`
  - If not cached, iterates through the dataset to count
  - Stores count for reuse

- **`predict_on_dataset(estimator, worker_image_num)`** [predict_label.py:124-159]() - Runs prediction
  - Uses `estimator.predict()` with the checkpoint from `--predict_ckpt_path`
  - Processes exactly `worker_image_num` samples
  - Extracts probabilities and predicted classes
  - Returns prediction results as a list

- **`run_prediction(estimator)`** [predict_label.py:191-263]() - Main orchestration
  - Processes one or more shards (comma-separated `--shard_id` list)
  - For standard prediction: writes TFRecord files with probabilities and classes
  - For reassignment (`--reassign_label=True`): regenerates labeled TFRecords with updated predictions

**Key Configuration Flags:**

| Flag | Default | Purpose |
|------|---------|---------|
| `--num_shards` | 128 | Total number of shards |
| `--shard_id` | '0' | Comma-separated list of shard IDs to process |
| `--total_replicas` | 1 | Number of replicas per shard |
| `--worker_id` | 0 | Which replica to process |
| `--predict_ckpt_path` | '' | Teacher model checkpoint path |
| `--output_dir` | '' | Where to write prediction results |
| `--info_dir` | '' | Where to cache image counts |
| `--reassign_label` | False | Whether to regenerate labeled data |

**Sources:** [predict_label.py:35-60](), [predict_label.py:191-263]()

## Distributed Filtering

### Two-Phase Filtering Process

The filtering process uses a sophisticated two-phase approach to ensure class-balanced filtering across all shards:

```mermaid
graph TD
    START["Prediction Files<br/>128 shards × N replicas"] --> PHASE1["Phase 1: Statistics Collection<br/>--only_get_stats=1"]
    
    PHASE1 --> P1W0["Worker 0<br/>get_label_to_image_idx()<br/>Count per-class samples"]
    PHASE1 --> P1W1["Worker 1<br/>get_label_to_image_idx()"]
    PHASE1 --> P1WN["Worker N<br/>get_label_to_image_idx()"]
    
    P1W0 --> P1O0["prelim_stats_00000_0.json"]
    P1W1 --> P1O1["prelim_stats_00001_0.json"]
    P1WN --> P1ON["prelim_stats_00127_N.json"]
    
    P1O0 --> MASTER["Master Job<br/>shard_id=0, task=0<br/>get_total_counts()"]
    P1O1 --> MASTER
    P1ON --> MASTER
    
    MASTER --> AGGREGATE["Aggregate Statistics<br/>across all shards"]
    AGGREGATE --> THRESHOLD["Calculate Per-Class<br/>Thresholds<br/>threshold.json"]
    
    THRESHOLD --> PHASE2["Phase 2: Actual Filtering<br/>--only_get_stats=0"]
    
    PHASE2 --> P2W0["Worker 0<br/>Load threshold.json<br/>get_keep_image_idx()"]
    PHASE2 --> P2W1["Worker 1<br/>Load threshold.json"]
    PHASE2 --> P2WN["Worker N<br/>Load threshold.json"]
    
    P2W0 --> FILTER0["filter_image_by_idx()<br/>Write filtered TFRecords"]
    P2W1 --> FILTER1["filter_image_by_idx()"]
    P2WN --> FILTERN["filter_image_by_idx()"]
    
    FILTER0 --> OUT0["train-0-00000-of-00128"]
    FILTER1 --> OUT1["train-0-00001-of-00128"]
    FILTERN --> OUTN["train-0-00127-of-00128"]
    
    FILTER0 --> STATS0["stats_00000_0.json"]
    FILTER1 --> STATS1["stats_00001_0.json"]
    FILTERN --> STATSN["stats_00127_N.json"]
    
    STATS0 --> FINAL["Master Job<br/>read_stats()<br/>Aggregate final statistics"]
    STATS1 --> FINAL
    STATSN --> FINAL
    
    FINAL --> COMPLETE["final_stats.json<br/>Complete"]
```

**Diagram 3: Two-Phase Distributed Filtering**

Phase 1 collects statistics to determine optimal confidence thresholds. The master job aggregates these and computes thresholds. Phase 2 uses these thresholds to perform actual filtering across all workers.

**Sources:** [filter_unlabel.py:361-504](), [filter_unlabel.py:136-222](), [filter_unlabel.py:224-355]()

### Phase 1: Statistics Collection

**Process Flow:**

1. **Load Predictions** - `get_label_to_image_idx()` [filter_unlabel.py:136-179]()
   - Reads prediction files for assigned shard/replica
   - Builds a dictionary: `label_to_image_idx[class_id] = [{worker_id, idx, prob, probabilities}, ...]`
   - Each entry contains the probability and location of a predicted sample

2. **Count Per-Threshold** - `get_threshold()` [filter_unlabel.py:401-504]()
   - For each class, counts how many samples exceed each threshold in `prob_threshold` (0.00 to 1.00 in steps of 0.01)
   - Writes preliminary statistics to `prelim_stats_{shard_id}_{task}.json`
   - Structure: `{class_uid: [[threshold, count], ...]}`

3. **Master Aggregation** - `get_total_counts()` [filter_unlabel.py:361-399]()
   - **Only runs on master job** (`shard_id=0` and `task=0`)
   - Waits for all workers to finish by checking for existence of all `prelim_stats_*.json` files
   - Aggregates counts across all shards: `total_counts[class_uid][threshold_idx] = sum(count)`
   - Computes cumulative sums from highest to lowest threshold

4. **Threshold Calculation** [filter_unlabel.py:447-481]()
   - For each class, selects the lowest threshold that provides at least `--num_image` samples (default 1300)
   - Falls back to `--min_threshold` if insufficient samples exist
   - Writes `threshold.json` with format: `{class_uid: [selected_threshold, total_available_samples]}`

**Sources:** [filter_unlabel.py:136-179](), [filter_unlabel.py:361-504]()

### Phase 2: Actual Filtering

**Process Flow:**

1. **Load Thresholds** [filter_unlabel.py:486-503]()
   - Non-master jobs wait for `threshold.json` to be created
   - Poll every 5 minutes until the file exists
   - Load the master-computed thresholds

2. **Select Samples** - `get_keep_image_idx()` [filter_unlabel.py:181-222]()
   - For each class, sorts samples by probability (descending)
   - Keeps samples that meet the threshold for that class
   - Handles upsampling/downsampling:
     - If fewer samples than `--num_image`: duplicates samples probabilistically
     - If more samples: randomly samples to approximately `--num_image`
   - Returns `keep_idx[worker_id][image_idx] = [class, prob, include_copy, probabilities]`

3. **Write Filtered Data** - `filter_image_by_idx()` [filter_unlabel.py:224-355]()
   - Iterates through input shard/replica data
   - For each image in `keep_idx`, includes it `include_copy` times
   - Shuffles the selected images
   - Writes filtered TFRecords to `train-{task}-{shard_id:05d}-of-{num_shards:05d}`
   - Optionally saves sample images to `samples/{class_uid}/` directory

4. **Final Statistics** - `read_stats()` [filter_unlabel.py:519-569]()
   - Master job waits for all workers to write `stats_{shard_id}_{task}.json`
   - Aggregates final counts per class
   - Writes `final_stats.json` with total filtered dataset statistics

**Sources:** [filter_unlabel.py:181-222](), [filter_unlabel.py:224-355](), [filter_unlabel.py:519-569]()

### Master Job Coordination

The **master job** is the worker with `shard_id=0` and `task=0` (or `task=-1`), identified by `is_master_job()` [filter_unlabel.py:357-359]().

**Master Responsibilities:**

1. Aggregate preliminary statistics from all workers
2. Calculate per-class confidence thresholds
3. Write the global `threshold.json` file
4. Aggregate final statistics after filtering
5. Write `final_stats.json`

**Non-Master Workers:**

1. Write their preliminary statistics
2. Wait for master to create `threshold.json`
3. Perform filtering using the shared thresholds
4. Write their final statistics

This coordination ensures consistent filtering thresholds across all shards while maintaining parallel processing.

**Sources:** [filter_unlabel.py:357-359](), [filter_unlabel.py:426-503]()

## TPU-Based Training Distribution

### TPU Configuration

The training phase uses TensorFlow's TPU infrastructure for distributed training:

```mermaid
graph LR
    subgraph "main.py Entry Point"
        MAIN["main()<br/>Sets up TPU configuration"]
    end
    
    subgraph "TPU Cluster Setup"
        RESOLVER["TPUClusterResolver<br/>Resolves TPU address"]
        CONFIG["TPUConfig<br/>num_shards=num_tpu_cores<br/>iterations_per_loop"]
        RUNCONFIG["RunConfig<br/>cluster, model_dir, checkpoints"]
    end
    
    subgraph "TPU Estimator"
        EST["TPUEstimator<br/>use_tpu=True<br/>model_fn=model_fn"]
        MODELFN["model_fn()<br/>Defines training graph"]
    end
    
    subgraph "Distributed Optimization"
        OPT["Optimizer<br/>SGD/RMSProp/Momentum"]
        CROSSHARD["CrossShardOptimizer<br/>Synchronizes gradients"]
        TRAINOP["train_op<br/>Distributed training step"]
    end
    
    MAIN --> RESOLVER
    RESOLVER --> CONFIG
    CONFIG --> RUNCONFIG
    RUNCONFIG --> EST
    EST --> MODELFN
    MODELFN --> OPT
    OPT --> CROSSHARD
    CROSSHARD --> TRAINOP
```

**Diagram 4: TPU Training Distribution Architecture**

The training process uses `CrossShardOptimizer` to synchronize gradients across TPU cores, enabling data-parallel training.

**Sources:** [main.py:711-755](), [main.py:588-593]()

### TPU Configuration Details

**Key Components:**

1. **TPUClusterResolver** [main.py:711-717]()
   - Resolves TPU name to gRPC address
   - Configured with `--tpu`, `--tpu_zone`, `--gcp_project`
   - Only created when `--use_tpu=True`

2. **TPUConfig** [main.py:719-730]()
   - `iterations_per_loop`: Number of steps per outfeed (default 1000)
   - `num_shards`: Number of TPU cores (set via `--num_tpu_cores`)
   - `per_host_input_for_training`: Set to `PER_HOST_V2` for efficiency

3. **RunConfig** [main.py:731-742]()
   - Manages checkpointing and logging
   - `save_checkpoints_steps`: Checkpoint frequency
   - `keep_checkpoint_max`: Number of checkpoints to retain (default 5)

4. **TPUEstimator** [main.py:747-754]()
   - `use_tpu`: Whether to use TPU
   - `train_batch_size`: Global batch size across all cores
   - `model_fn`: The model function that defines the training graph

**Sources:** [main.py:711-755]()

### CrossShardOptimizer

The `CrossShardOptimizer` wrapper enables synchronous data-parallel training:

```python
# From main.py:588-593
optimizer = utils.build_optimizer(learning_rate)
if FLAGS.use_tpu:
    # When using TPU, wrap the optimizer with CrossShardOptimizer which
    # handles synchronization details between different TPU cores. To the
    # user, this should look like regular synchronous training.
    optimizer = tf.tpu.CrossShardOptimizer(optimizer)
```

**How It Works:**

1. Each TPU core processes a different batch of data
2. Forward pass computes loss independently on each core
3. `CrossShardOptimizer` performs an **all-reduce** operation to average gradients across cores
4. Each core applies the averaged gradients to update its copy of the weights
5. All cores maintain synchronized model parameters

This approach scales training linearly with the number of TPU cores (up to communication overhead).

**Sources:** [main.py:588-593]()

### Batch Normalization Synchronization

For batch normalization to work correctly in distributed training, statistics must be synchronized across replicas:

```python
# From efficientnet_builder.py (referenced in main.py)
# The TpuBatchNormalization layer performs cross-replica averaging
# when num_shards_per_group is set
```

The `--num_shards_per_group` flag [main.py:262-264]() controls batch normalization behavior:
- If set to a value > 1: Batch statistics are averaged across that many shards
- Default -1: No special cross-replica batch norm

See [TPU Optimization](#8.1) for detailed coverage of TPU batch normalization.

**Sources:** [main.py:262-264](), [utils.py]() (TpuBatchNormalization referenced)

## Worker Assignment Strategies

### Simple Sharding

The most straightforward approach assigns one worker per shard:

```bash
# Worker 0 processes shard 0
python predict_label.py --shard_id=0 --num_shards=128 --worker_id=0

# Worker 1 processes shard 1
python predict_label.py --shard_id=1 --num_shards=128 --worker_id=0

# Worker 127 processes shard 127
python predict_label.py --shard_id=127 --num_shards=128 --worker_id=0
```

This requires 128 parallel jobs for prediction/filtering.

**Sources:** [predict_label.py:41-51]()

### Multi-Shard per Worker

For environments with fewer workers, each worker can process multiple shards sequentially:

```bash
# Worker 0 processes shards 0-31
python predict_label.py --shard_id=0,1,2,...,31 --num_shards=128

# Worker 1 processes shards 32-63
python predict_label.py --shard_id=32,33,34,...,63 --num_shards=128
```

The `--shard_id` flag accepts comma-separated values [predict_label.py:193-195]().

**Sources:** [predict_label.py:191-196]()

### Replica-Based Sub-Sharding

For very large shards, further parallelism can be achieved using replicas:

```bash
# 4 workers process shard 0 in parallel
python predict_label.py --shard_id=0 --total_replicas=4 --worker_id=0
python predict_label.py --shard_id=0 --total_replicas=4 --worker_id=1
python predict_label.py --shard_id=0 --total_replicas=4 --worker_id=2
python predict_label.py --shard_id=0 --total_replicas=4 --worker_id=3
```

The `--total_replicas` and `--worker_id` flags enable fine-grained parallelism within a single shard.

**Filter Coordination:** For filtering, `--total_replicas` must match `--total_label_replicas`, and workers are assigned via the `--task` flag [filter_unlabel.py:56-62]().

**Sources:** [predict_label.py:47-51](), [filter_unlabel.py:56-62]()

## Configuration Reference

### Prediction Flags

| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `--predict_ckpt_path` | string | '' | Path to teacher model checkpoint |
| `--output_dir` | string | '' | Directory for prediction outputs |
| `--info_dir` | string | '' | Directory for image count cache files |
| `--num_shards` | int | 128 | Total number of shards |
| `--shard_id` | string | '0' | Comma-separated list of shard IDs |
| `--total_replicas` | int | 1 | Number of replicas per shard |
| `--worker_id` | int | 0 | Which replica to process (0 to total_replicas-1) |
| `--reassign_label` | bool | False | Regenerate labeled data with new predictions |

**Sources:** [predict_label.py:35-60]()

### Filtering Flags

| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `--input_dir` | string | '' | Directory containing original unlabeled data |
| `--prediction_dir` | string | '' | Directory containing prediction files |
| `--info_dir` | string | '' | Directory containing image count files |
| `--prelim_stats_dir` | string | '' | Directory for phase 1 statistics |
| `--output_dir` | string | '' | Directory for filtered outputs |
| `--num_shards` | int | 128 | Total number of shards |
| `--shard_id` | int | 0 | Which shard to process |
| `--total_replicas` | int | 1 | Total number of worker replicas |
| `--task` | int | -1 | Worker task ID (-1 for single worker) |
| `--num_image` | int | 1300 | Target number of images per class |
| `--min_threshold` | float | 0.0 | Minimum confidence threshold |
| `--max_prob` | float | 2.0 | Maximum valid probability |
| `--only_get_stats` | int | 0 | 1 for phase 1, 0 for phase 2 |
| `--upsample` | int | 1 | Allow upsampling if insufficient samples |

**Sources:** [filter_unlabel.py:32-95]()

### TPU Training Flags

| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `--use_tpu` | bool | True | Enable TPU training |
| `--tpu` | string | None | TPU name or gRPC address |
| `--tpu_zone` | string | None | GCE zone for TPU |
| `--gcp_project` | string | None | GCP project name |
| `--num_tpu_cores` | int | None | Number of TPU cores |
| `--iterations_per_loop` | int | 1000 | Steps per TPU outfeed |
| `--num_shards_per_group` | int | -1 | TPU cores per batch norm group |

**Sources:** [main.py:96-120](), [main.py:262-264](), [main.py:146-152]()

## Performance Considerations

### Optimal Shard Count

The default of **128 shards** balances several factors:

1. **Parallelism**: Sufficient shards to utilize many workers simultaneously
2. **Overhead**: Fewer coordination points than finer-grained sharding
3. **I/O Efficiency**: Each shard large enough to amortize file I/O costs
4. **Resumability**: Granular enough to resume failed jobs efficiently

For smaller datasets (e.g., SVHN), fewer shards may be more appropriate.

**Sources:** [predict_label.py:41-43](), [filter_unlabel.py:43-44]()

### Memory vs. Parallelism Trade-offs

**Replica-based sub-sharding** is useful when:
- Individual shards are too large to fit in memory
- More workers are available than shards
- Fine-grained progress tracking is desired

However, it introduces coordination overhead in the filtering phase, as the master job must wait for all `shard × replica` combinations to complete.

**Sources:** [filter_unlabel.py:121-133](), [filter_unlabel.py:361-399]()

### File I/O Patterns

**Sequential Processing:**
- Each worker processes its assigned shards sequentially
- Input files are read once per phase (prediction, filtering)
- Output files are written incrementally

**Caching:**
- Image counts are cached in info files to avoid redundant dataset iteration
- Preliminary statistics are cached to support resumable filtering

**Avoiding Redundant Work:**
- Check for existence of output files before starting
- Load cached results when available
- Enable graceful failure recovery

**Sources:** [predict_label.py:160-189](), [filter_unlabel.py:506-517]()

## Common Usage Patterns

### Standard ImageNet Pipeline

**Step 1: Distributed Prediction**
```bash
# Launch 128 workers in parallel (e.g., using a job scheduler)
for i in {0..127}; do
    python main.py \
        --mode=predict \
        --shard_id=$i \
        --num_shards=128 \
        --label_data_dir=/path/to/unlabeled \
        --output_dir=/path/to/predictions \
        --predict_ckpt_path=/path/to/teacher/model
done
```

**Step 2: Phase 1 Filtering (Statistics Collection)**
```bash
for i in {0..127}; do
    python filter_unlabel.py \
        --shard_id=$i \
        --num_shards=128 \
        --task=0 \
        --total_replicas=1 \
        --only_get_stats=1 \
        --input_dir=/path/to/unlabeled \
        --prediction_dir=/path/to/predictions \
        --prelim_stats_dir=/path/to/prelim_stats \
        --output_dir=/path/to/filtered
done
```

**Step 3: Phase 2 Filtering (Actual Filtering)**
```bash
for i in {0..127}; do
    python filter_unlabel.py \
        --shard_id=$i \
        --num_shards=128 \
        --task=0 \
        --total_replicas=1 \
        --only_get_stats=0 \
        --input_dir=/path/to/unlabeled \
        --prediction_dir=/path/to/predictions \
        --prelim_stats_dir=/path/to/prelim_stats \
        --output_dir=/path/to/filtered
done
```

**Sources:** Example workflow pattern from shell scripts in [imagenet/predict.sh](), [imagenet/filter_unlabel.sh]()

### Multi-Replica Filtering

When using replicas for finer parallelism:

```bash
# 128 shards × 4 replicas = 512 workers
for shard in {0..127}; do
    for replica in {0..3}; do
        python filter_unlabel.py \
            --shard_id=$shard \
            --num_shards=128 \
            --task=$replica \
            --total_replicas=4 \
            --total_label_replicas=4 \
            --only_get_stats=1 \
            --input_dir=/path/to/unlabeled \
            --prediction_dir=/path/to/predictions \
            --prelim_stats_dir=/path/to/prelim_stats \
            --output_dir=/path/to/filtered
    done
done
```

Note that `--total_label_replicas` must equal `--total_replicas` for filtering to work correctly [filter_unlabel.py:603]().

**Sources:** [filter_unlabel.py:56-62](), [filter_unlabel.py:571-586](), [filter_unlabel.py:603]()

### Label Reassignment

To regenerate pseudo-labels after training an improved student model:

```bash
for i in {0..127}; do
    python main.py \
        --mode=predict \
        --reassign_label=True \
        --shard_id=$i \
        --num_shards=128 \
        --worker_id=0 \
        --label_data_dir=/path/to/filtered/data \
        --output_dir=/path/to/reassigned \
        --predict_ckpt_path=/path/to/student/model
done
```

This regenerates the filtered dataset with new predictions from the student model, which can then be used to train the next iteration.

**Sources:** [predict_label.py:54](), [predict_label.py:204-249]()

---

# Page: Hyperparameter Configuration

# Hyperparameter Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [local_scripts/imagenet/train.sh](local_scripts/imagenet/train.sh)
- [main.py](main.py)

</details>



This page provides a comprehensive guide to configuring training hyperparameters for Noisy Student Training, including learning rates, data augmentation settings, unlabeled data ratios, and regularization parameters. These hyperparameters are primarily set via command-line flags in [`main.py`](main.py) and orchestrated through shell scripts for different model variants.

For TPU-specific optimization settings, see [TPU Optimization](#8.1). For data filtering and balancing thresholds, see [Data Filtering and Balancing](#3.3). For model architecture scaling parameters, see [Model Variants and Scaling](#7.1).

---

## Hyperparameter Flow Architecture

The following diagram illustrates how hyperparameters flow from shell scripts through command-line flags into the training pipeline:

```mermaid
graph TD
    TRAIN_SH["local_scripts/*/train.sh<br/>Model-specific configs"]
    RUN_SH["local_scripts/*/run.sh<br/>Dataset-specific configs"]
    
    FLAGS["main.py FLAGS<br/>~50 configurable parameters"]
    
    MAIN["main() function<br/>Initialize estimator & config"]
    MODEL_FN["model_fn()<br/>Build model & loss"]
    
    LR_BUILD["utils.build_learning_rate()<br/>Cosine/exponential decay"]
    OPT_BUILD["utils.build_optimizer()<br/>SGD/Momentum/RMSProp"]
    EFFNET_BUILD["efficientnet_builder.build_model()<br/>Apply architecture overrides"]
    DATA_INPUT["data_input.DataInput<br/>Apply augmentation"]
    
    TRAIN_SH --> FLAGS
    RUN_SH --> FLAGS
    FLAGS --> MAIN
    MAIN --> MODEL_FN
    
    MODEL_FN --> LR_BUILD
    MODEL_FN --> OPT_BUILD
    MODEL_FN --> EFFNET_BUILD
    MODEL_FN --> DATA_INPUT
    
    LR_BUILD -.->|"base_learning_rate<br/>final_base_lr<br/>train_ratio"| LR_SCHED["Learning Rate Schedule"]
    OPT_BUILD -.->|"moving_average_decay"| OPT["Optimizer Instance"]
    EFFNET_BUILD -.->|"dropout_rate<br/>stochastic_depth_rate<br/>depth_coefficient<br/>width_coefficient"| MODEL["Model Instance"]
    DATA_INPUT -.->|"augment_name<br/>randaug_mag<br/>randaug_layer"| AUG["Augmentation Pipeline"]
```

**Sources:** [main.py:40-292](), [local_scripts/imagenet/train.sh:1-77]()

---

## Learning Rate Configuration

Learning rate scheduling is critical for training stability and convergence. The system uses a scaled learning rate based on batch size with configurable decay strategies.

### Learning Rate Parameters

| Flag | Default | Description |
|------|---------|-------------|
| `base_learning_rate` | `0.016` | Base LR when batch size is 256. Scaled linearly with actual batch size |
| `final_base_lr` | `None` | Final LR after decay. If set, overrides default decay rate |
| `train_ratio` | `1.0` | Multiplier for training duration and decay schedule |
| `label_data_sample_prob` | `1.0` | Probability of sampling labeled data (affects effective batch size) |

### Learning Rate Computation Flow

```mermaid
graph LR
    BASE["base_learning_rate<br/>(0.016)"]
    BATCH["train_batch_size<br/>label_data_sample_prob"]
    SCALED["scaled_lr =<br/>base_lr * (batch_size / 256)"]
    
    DECAY_EPOCHS["decay_epochs"]
    FINAL_LR["final_base_lr"]
    
    GLOBAL_STEP["global_step"]
    STEPS_PER_EPOCH["steps_per_epoch"]
    
    LR_SCHEDULE["utils.build_learning_rate()"]
    CURRENT_LR["current learning_rate"]
    
    BASE --> SCALED
    BATCH --> SCALED
    SCALED --> LR_SCHEDULE
    
    FINAL_LR -.->|"if set"| DECAY_CALC["Calculate decay_epochs<br/>from final_base_lr"]
    DECAY_CALC --> DECAY_EPOCHS
    DECAY_EPOCHS --> LR_SCHEDULE
    
    GLOBAL_STEP --> LR_SCHEDULE
    STEPS_PER_EPOCH --> LR_SCHEDULE
    
    LR_SCHEDULE --> CURRENT_LR
```

The actual learning rate computation occurs in [main.py:564-584]():

```python
# Scaled learning rate based on batch size
real_train_batch_size = FLAGS.train_batch_size * FLAGS.label_data_sample_prob
scaled_lr = FLAGS.base_learning_rate * (real_train_batch_size / 256.0)

# Decay epochs calculation
if FLAGS.final_base_lr:
    total_epochs = FLAGS.train_steps * FLAGS.train_batch_size / FLAGS.num_train_images - 5
    decay_times = math.log(FLAGS.final_base_lr / FLAGS.base_learning_rate) / math.log(0.97)
    decay_epochs = total_epochs / decay_times
else:
    decay_epochs = 2.4 * FLAGS.train_ratio

# Build learning rate schedule
learning_rate = utils.build_learning_rate(
    scaled_lr, global_step, params['steps_per_epoch'],
    decay_epochs=decay_epochs,
    start_from_step=FLAGS.train_steps - FLAGS.train_last_step_num,
    warmup_epochs=5)
```

**Key behaviors:**
- **Warmup:** 5 epochs of linear warmup from 0 to `scaled_lr`
- **Decay:** Exponential decay with rate 0.97 every `decay_epochs` epochs
- **Scaling:** LR scales linearly with batch size (standard practice for large-batch training)

**Sources:** [main.py:564-584](), [main.py:174-176](), [main.py:284-285]()

---

## Data Augmentation Parameters

Augmentation is crucial for training on pseudo-labeled data. The system supports multiple augmentation strategies with configurable intensity.

### Augmentation Flags

| Flag | Default | Description |
|------|---------|-------------|
| `augment_name` | `None` | Augmentation strategy. `None` = basic crop/flip, `"v1"` = RandAugment |
| `randaug_mag` | `27` | RandAugment magnitude (0-30). Higher = stronger augmentation |
| `randaug_layer` | `2` | Number of RandAugment operations to apply sequentially |
| `cutout_op` | `True` | Whether to include cutout in RandAugment operations |
| `unl_aug` | `"default"` | Augmentation mode for unlabeled data |
| `remove_aug` | `False` | Disable augmentation (use center crop for evaluation) |
| `small_image_model` | `False` | Set automatically for SVHN (32×32 images) |

### Augmentation Strategy by Model Size

The augmentation intensity scales with model capacity to prevent overfitting on pseudo-labels:

```mermaid
graph TD
    subgraph "Model Size Progression"
        B0["EfficientNet-B0<br/>5.3M params"]
        B1["EfficientNet-B1<br/>7.8M params"]
        B2["EfficientNet-B2<br/>9.1M params"]
        B3["EfficientNet-B3<br/>12M params"]
        B4["EfficientNet-B4<br/>19M params"]
        B5["EfficientNet-B5<br/>30M params"]
        B6["EfficientNet-B6<br/>43M params"]
        B7["EfficientNet-B7<br/>66M params"]
    end
    
    subgraph "Augmentation Configuration"
        NO_AUG["No RandAugment<br/>augment_name=None<br/>Basic crop + flip"]
        WEAK["RandAugment<br/>randaug_mag=6"]
        MEDIUM["RandAugment<br/>randaug_mag=12-15"]
        STRONG["RandAugment<br/>randaug_mag=18-27"]
    end
    
    B0 --> NO_AUG
    B1 --> NO_AUG
    B2 --> WEAK
    B3 --> MEDIUM
    B4 --> MEDIUM
    B5 --> STRONG
    B6 --> STRONG
    B7 --> STRONG
```

**Configuration examples from train.sh:**

| Model | `augment_name` | `randaug_mag` | Rationale |
|-------|---------------|---------------|-----------|
| B0-B1 | `None` | N/A | Small models, basic augmentation sufficient |
| B2 | `"v1"` | `6` | Introduce weak RandAugment |
| B3 | `"v1"` | `12` | Medium augmentation |
| B4 | `"v1"` | `15` | Medium-strong augmentation |
| B5 | `"v1"` | `18` | Strong augmentation |
| B6 | `"v1"` | `24` | Very strong augmentation |
| B7 | `"v1"` | `27` | Maximum augmentation intensity |

**Sources:** [main.py:240-276](), [local_scripts/imagenet/train.sh:37-77]()

---

## Unlabeled Data Configuration

The ratio and quality of unlabeled data significantly impact model performance. These parameters control how pseudo-labeled data is incorporated during training.

### Unlabeled Data Parameters

| Flag | Default | Description |
|------|---------|-------------|
| `unlabel_ratio` | `0` | Batch size ratio: `unlabel_batch = unlabel_ratio × train_batch_size` |
| `teacher_softmax_temp` | `-1` | Temperature for soft labels. `-1` = hard labels (one-hot) |
| `unlabel_data_dir` | `""` | Directory containing filtered unlabeled TFRecords |
| `teacher_model_name` | `None` | Teacher model architecture (for online prediction) |
| `teacher_model_path` | `None` | Teacher checkpoint path (for initialization) |

### Unlabeled Ratio Scaling

```mermaid
graph LR
    subgraph "Batch Composition"
        TRAIN_BSZ["train_batch_size<br/>(e.g., 2048)"]
        UNLABEL_RATIO["unlabel_ratio"]
        
        LAB_BSZ["Labeled batch<br/>= train_batch_size"]
        UNL_BSZ["Unlabeled batch<br/>= train_batch_size × unlabel_ratio"]
        
        TOTAL["Total batch<br/>= train_batch_size × (1 + unlabel_ratio)"]
    end
    
    TRAIN_BSZ --> LAB_BSZ
    TRAIN_BSZ --> UNL_BSZ
    UNLABEL_RATIO --> UNL_BSZ
    
    LAB_BSZ --> TOTAL
    UNL_BSZ --> TOTAL
```

**Recommended ratios by model:**

| Model | `unlabel_ratio` | Labeled | Unlabeled | Total per Step |
|-------|-----------------|---------|-----------|----------------|
| B0 | `1` | 2048 | 2048 | 4096 |
| B1-B7 | `3` | 2048 | 6144 | 8192 |

The loss computation weights labeled and unlabeled examples proportionally [main.py:547-550]():

```python
real_lab_bsz = tf.to_float(lab_bsz) * FLAGS.label_data_sample_prob
real_unl_bsz = batch_size * FLAGS.label_data_sample_prob * FLAGS.unlabel_ratio
data_loss = lab_loss * real_lab_bsz + unl_loss * real_unl_bsz
data_loss = data_loss / real_lab_bsz
```

### Teacher Prediction Modes

**Hard Labels** (`teacher_softmax_temp = -1`):
- Use argmax of teacher logits as one-hot labels
- Implemented at [main.py:518-529]()
- More stable for early iterations

**Soft Labels** (`teacher_softmax_temp > 0`):
- Use temperature-scaled softmax distribution
- Implemented at [main.py:530-541]()
- Provides richer learning signal but requires well-calibrated teacher

**Sources:** [main.py:217-237](), [main.py:361-367](), [main.py:489-550](), [local_scripts/imagenet/train.sh:38-76]()

---

## Regularization Parameters

Regularization prevents overfitting to pseudo-labeled data, especially for larger models.

### Regularization Flags

| Flag | Default | Description |
|------|---------|-------------|
| `dropout_rate` | `None` | Dropout probability for final dense layer. Model defaults used if `None` |
| `stochastic_depth_rate` | `None` | Drop path probability. Model defaults used if `None` |
| `weight_decay` | `1e-5` | L2 regularization coefficient for non-BN parameters |
| `label_smoothing` | `0.1` | Label smoothing parameter for cross-entropy loss |
| `moving_average_decay` | `0.9999` | Exponential moving average decay for evaluation weights |

### Regularization Application Points

```mermaid
graph TD
    INPUT["Input Image"]
    AUGMENT["Data Augmentation<br/>(RandAugment, Cutout)"]
    
    STEM["Stem Conv"]
    BLOCKS["MBConv Blocks"]
    HEAD["Head Conv"]
    POOL["Global Pooling"]
    DROPOUT["Dropout Layer<br/>rate = dropout_rate"]
    DENSE["Dense Layer"]
    LOGITS["Logits"]
    
    STOCH_DEPTH["Stochastic Depth<br/>Drop entire blocks<br/>rate = stochastic_depth_rate"]
    
    LOSS["Cross-Entropy Loss"]
    LABEL_SMOOTH["Label Smoothing<br/>smoothing = label_smoothing"]
    L2_REG["L2 Regularization<br/>coeff = weight_decay"]
    
    INPUT --> AUGMENT
    AUGMENT --> STEM
    STEM --> BLOCKS
    BLOCKS --> HEAD
    HEAD --> POOL
    POOL --> DROPOUT
    DROPOUT --> DENSE
    DENSE --> LOGITS
    
    BLOCKS -.->|"Applied during training"| STOCH_DEPTH
    
    LOGITS --> LOSS
    LABEL_SMOOTH -.-> LOSS
    L2_REG -.-> LOSS
```

**Stochastic Depth** is applied per-block with linearly increasing probability [main.py:379-380]():
```python
if FLAGS.stochastic_depth_rate is not None:
    override_params['stochastic_depth_rate'] = FLAGS.stochastic_depth_rate
```

**Weight Decay** excludes batch normalization parameters [main.py:553-555]():
```python
loss = data_loss + FLAGS.weight_decay * tf.add_n(
    [tf.nn.l2_loss(v) for v in tf.trainable_variables()
     if 'batch_normalization' not in v.name])
```

**Moving Average** is maintained during training and restored during evaluation [main.py:452-456](), [main.py:472-476]():
```python
ema = tf.train.ExponentialMovingAverage(decay=FLAGS.moving_average_decay, num_updates=ema_step)
ema_vars = utils.get_all_variable()
# During training
with tf.control_dependencies([train_op]):
    train_op = ema.apply(ema_vars)
```

**Sources:** [main.py:173-196](), [main.py:377-388](), [main.py:502-515](), [main.py:553-557]()

---

## Model Architecture Overrides

These parameters allow fine-tuning the EfficientNet architecture beyond the predefined variants.

### Architecture Override Flags

| Flag | Default | Description |
|------|---------|-------------|
| `model_name` | `"efficientnet-b0"` | Base model variant (B0-B7, L2) |
| `depth_coefficient` | `None` | Override depth scaling (number of layers) |
| `width_coefficient` | `None` | Override width scaling (channel dimensions) |
| `input_image_size` | `None` | Override input resolution (auto-detected from model if `None`) |
| `num_label_classes` | `1000` | Number of output classes |

### Override Application

```mermaid
graph LR
    MODEL_NAME["model_name<br/>(e.g., 'efficientnet-b5')"]
    BASE_PARAMS["efficientnet_params()<br/>Get default coefficients"]
    
    OVERRIDE["override_params dict"]
    
    DEPTH_FLAG["depth_coefficient<br/>(optional)"]
    WIDTH_FLAG["width_coefficient<br/>(optional)"]
    DROPOUT_FLAG["dropout_rate<br/>(optional)"]
    STOCH_FLAG["stochastic_depth_rate<br/>(optional)"]
    
    BUILDER["efficientnet_builder.build_model()"]
    MODEL["Final Model Instance"]
    
    MODEL_NAME --> BASE_PARAMS
    BASE_PARAMS --> BUILDER
    
    DEPTH_FLAG -.->|"if set"| OVERRIDE
    WIDTH_FLAG -.->|"if set"| OVERRIDE
    DROPOUT_FLAG -.->|"if set"| OVERRIDE
    STOCH_FLAG -.->|"if set"| OVERRIDE
    
    OVERRIDE --> BUILDER
    BUILDER --> MODEL
```

Override parameters are assembled at [main.py:376-388]():
```python
override_params = {}
if FLAGS.dropout_rate is not None:
    override_params['dropout_rate'] = FLAGS.dropout_rate
if FLAGS.stochastic_depth_rate is not None:
    override_params['stochastic_depth_rate'] = FLAGS.stochastic_depth_rate
if FLAGS.data_format:
    override_params['data_format'] = FLAGS.data_format
if FLAGS.num_label_classes:
    override_params['num_classes'] = FLAGS.num_label_classes
if FLAGS.depth_coefficient:
    override_params['depth_coefficient'] = FLAGS.depth_coefficient
if FLAGS.width_coefficient:
    override_params['width_coefficient'] = FLAGS.width_coefficient
```

**Sources:** [main.py:67-69](), [main.py:80-81](), [main.py:162](), [main.py:205-210](), [main.py:376-388]()

---

## Model-Specific Configuration Patterns

The following table summarizes recommended hyperparameter configurations for each EfficientNet variant based on [local_scripts/imagenet/train.sh:37-77]():

| Parameter | B0 | B1 | B2 | B3 | B4 | B5 | B6 | B7 |
|-----------|----|----|----|----|----|----|----|----|
| **Data Configuration** |
| `unlabel_ratio` | `1` | `3` | `3` | `3` | `3` | `3` | `3` | `3` |
| `train_ratio` | `2` | `2` | `2` | `2` | `2` | `1` | `1` | `1` |
| **Augmentation** |
| `augment_name` | `None` | `None` | `"v1"` | `"v1"` | `"v1"` | `"v1"` | `"v1"` | `"v1"` |
| `randaug_mag` | N/A | N/A | `6` | `12` | `15` | `18` | `24` | `27` |
| `randaug_layer` | `2` | `2` | `2` | `2` | `2` | `2` | `2` | `2` |
| **Model Properties** |
| Input Size | 224 | 240 | 260 | 300 | 380 | 456 | 528 | 600 |
| Parameters | 5.3M | 7.8M | 9.1M | 12M | 19M | 30M | 43M | 66M |
| **Training Duration** |
| Effective Epochs | 700 | 700 | 700 | 700 | 700 | 350 | 350 | 350 |

### Configuration Rationale

**Small Models (B0-B1):**
- Lower `unlabel_ratio` (1:1) to prevent overfitting to noisy labels
- No RandAugment; basic crop/flip sufficient
- Longer training (`train_ratio=2`) for better convergence

**Medium Models (B2-B4):**
- Higher `unlabel_ratio` (3:1) for more pseudo-label data
- Gradual increase in `randaug_mag` with model capacity
- Maintained longer training duration

**Large Models (B5-B7):**
- Maximum `unlabel_ratio` (3:1)
- Strong RandAugment to match model capacity
- Reduced training to 350 epochs (`train_ratio=1`) due to computational cost

**Sources:** [local_scripts/imagenet/train.sh:37-77]()

---

## Training and Resource Parameters

These parameters control training execution, resource allocation, and checkpointing behavior.

### Training Control Flags

| Flag | Default | Description |
|------|---------|-------------|
| `train_steps` | `109474` | Total training steps (350 epochs on ImageNet with batch=2048) |
| `train_batch_size` | `4096` | Batch size for labeled data |
| `eval_batch_size` | `8` | Batch size for evaluation |
| `train_last_step_num` | `-1` | Used for fine-tuning; if `-1`, equals `train_steps` |
| `steps_per_eval` | `3000` | Evaluation frequency during training |
| `save_checkpoints_steps` | `1000` | Checkpoint saving frequency |
| `keep_checkpoint_max` | `5` | Maximum checkpoints to retain |
| `iterations_per_loop` | `1000` | TPU steps per host callback |
| `log_step_count_steps` | `64` | Logging frequency |

### Resource Configuration Flags

| Flag | Default | Description |
|------|---------|-------------|
| `use_tpu` | `True` | Enable TPU execution |
| `use_bfloat16` | `True` | Use bfloat16 precision (TPU only) |
| `num_tpu_cores` | `None` | Number of TPU cores (auto-detected) |
| `tpu` | `None` | TPU name or gRPC address |
| `tpu_zone` | `None` | GCE zone for TPU |
| `gcp_project` | `None` | GCP project for TPU |
| `data_format` | `"channels_last"` | Data layout (`"channels_last"` for TPU/CPU) |
| `transpose_input` | `True` | Enable TPU double-transpose optimization |

### Training Duration Calculation

```mermaid
graph TD
    NUM_IMAGES["num_train_images<br/>(from task_info)"]
    BATCH_SIZE["train_batch_size<br/>label_data_sample_prob"]
    
    STEPS_EPOCH["steps_per_epoch =<br/>num_images / (batch_size × sample_prob)"]
    
    TRAIN_STEPS_BASE["train_steps<br/>(base value)"]
    TRAIN_RATIO["train_ratio"]
    
    TRAIN_STEPS_FINAL["train_steps =<br/>train_steps × train_ratio"]
    TRAIN_LAST["train_last_step_num =<br/>train_steps (if not set)"]
    
    TOTAL_EPOCHS["Total Epochs =<br/>train_steps / steps_per_epoch"]
    
    NUM_IMAGES --> STEPS_EPOCH
    BATCH_SIZE --> STEPS_EPOCH
    
    TRAIN_STEPS_BASE --> TRAIN_STEPS_FINAL
    TRAIN_RATIO --> TRAIN_STEPS_FINAL
    
    TRAIN_STEPS_FINAL --> TRAIN_LAST
    TRAIN_STEPS_FINAL --> TOTAL_EPOCHS
    STEPS_EPOCH --> TOTAL_EPOCHS
```

The computation is performed at [main.py:691-709]():
```python
steps_per_epoch = (FLAGS.num_train_images /
                   (FLAGS.train_batch_size * FLAGS.label_data_sample_prob))

if FLAGS.train_ratio != 1:
    FLAGS.train_last_step_num *= FLAGS.train_ratio
    FLAGS.train_steps *= FLAGS.train_ratio
    FLAGS.train_last_step_num = int(FLAGS.train_last_step_num)
    FLAGS.train_steps = int(FLAGS.train_steps)
```

### Special Training Parameters

**Fine-tuning Parameters:**
- `init_model` (`False`): Initialize student from checkpoint
- `init_model_path` (`None`): Checkpoint path for initialization
- `fix_layer_num` (`-1`): Number of initial layers to freeze during fine-tuning

**Debugging Parameters:**
- `debug` (`0`): Debug mode flag
- `skip_host_call` (`False`): Disable training summaries for performance

**Caching:**
- `use_cache` (`True`): Enable input pipeline caching

**TPU Batch Norm:**
- `num_shards_per_group` (`-1`): Number of TPU cores per batch norm group (see [TPU Optimization](#8.1))

**Sources:** [main.py:76-92](), [main.py:122-152](), [main.py:198-273](), [main.py:679-709](), [main.py:719-754]()

---

## Configuration Best Practices

### Hyperparameter Tuning Workflow

```mermaid
graph TD
    START["Start with<br/>Model Variant"]
    
    BASE_CONFIG["Apply Base Config<br/>from train.sh"]
    
    UNLABEL["Adjust unlabel_ratio<br/>B0: 1, B1+: 3"]
    
    AUGMENT["Set Augmentation<br/>Scale randaug_mag with model size"]
    
    TRAIN_DUR["Configure Training Duration<br/>train_ratio: 2 (small), 1 (large)"]
    
    LR_TUNE["Fine-tune Learning Rate<br/>Scale with batch size"]
    
    EVAL["Evaluate on Validation Set"]
    
    DECISION{"Performance<br/>Acceptable?"}
    
    ITERATE["Iterate:<br/>- Increase augmentation<br/>- Adjust unlabel_ratio<br/>- Modify learning rate"]
    
    DEPLOY["Deploy Model"]
    
    START --> BASE_CONFIG
    BASE_CONFIG --> UNLABEL
    UNLABEL --> AUGMENT
    AUGMENT --> TRAIN_DUR
    TRAIN_DUR --> LR_TUNE
    LR_TUNE --> EVAL
    EVAL --> DECISION
    DECISION -->|"No"| ITERATE
    ITERATE --> EVAL
    DECISION -->|"Yes"| DEPLOY
```

### Key Guidelines

1. **Start with defaults:** Use configurations from [local_scripts/imagenet/train.sh]() as starting points
2. **Scale augmentation:** Increase `randaug_mag` proportionally with model size
3. **Balance labeled/unlabeled:** Higher `unlabel_ratio` for larger models that can handle noisier data
4. **Monitor metrics:** Track both labeled accuracy (`lab/acc`) and unlabeled accuracy (`unl/acc_to_dump`)
5. **Checkpoint frequently:** Set `save_checkpoints_steps` based on training stability
6. **Use soft labels:** Enable `teacher_softmax_temp=1` for better knowledge distillation after initial iterations

**Sources:** [local_scripts/imagenet/train.sh:17-77](), [main.py:483-541]()

---

# Page: Reference

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [filter_unlabel.py](filter_unlabel.py)
- [main.py](main.py)

</details>



This page provides technical reference documentation for the Noisy Student Training codebase, including command-line arguments, directory structures, file formats, and shell scripts. Use this section as a quick lookup guide when configuring experiments or debugging issues.

**Scope**: This reference covers the command-line interface, data organization, and script usage. For conceptual explanations of the training algorithm, see [Core Concepts](#3). For workflow tutorials, see [SVHN Workflow](#4) and [ImageNet Workflow](#5).

The reference documentation is organized into three subsections:
- [Command-Line Arguments](#9.1) - Complete flag reference for `main.py`, `filter_unlabel.py`, and `predict_label.py`
- [Directory Structure and File Formats](#9.2) - Expected directory layouts, file naming conventions, and data formats
- [Shell Script Reference](#9.3) - Quick guide to all shell scripts and their purposes

---

## Configuration System Overview

The Noisy Student codebase uses a multi-layered configuration system consisting of command-line flags, shell script wrappers, and JSON configuration files for runtime data exchange.

### Configuration Architecture

```mermaid
graph TB
    subgraph "User Interface Layer"
        USER["User Input"]
        SHELL_SCRIPTS["Shell Scripts<br/>run.sh, train.sh, predict.sh, etc."]
    end
    
    subgraph "Flag Processing Layer"
        MAIN_FLAGS["main.py FLAGS<br/>absl.flags.FLAGS"]
        FILTER_FLAGS["filter_unlabel.py FLAGS<br/>absl.flags.FLAGS"]
        PREDICT_FLAGS["predict_label.py FLAGS<br/>absl.flags.FLAGS"]
    end
    
    subgraph "Runtime Configuration Files"
        FLAGS_JSON["FLAGS.json<br/>Training config snapshot"]
        THRESHOLD_JSON["threshold.json<br/>Per-class confidence cutoffs"]
        PRELIM_STATS["prelim_stats_*.json<br/>Preliminary statistics"]
        INFO_FILES["info-*.txt<br/>Image count metadata"]
    end
    
    subgraph "Execution Modules"
        MODEL_FN["model_fn()<br/>Training/eval logic"]
        FILTER_MAIN["filter_unlabel main()<br/>Filtering logic"]
        PREDICT_RUN["run_prediction()<br/>Prediction logic"]
    end
    
    USER --> SHELL_SCRIPTS
    SHELL_SCRIPTS --> MAIN_FLAGS
    SHELL_SCRIPTS --> FILTER_FLAGS
    SHELL_SCRIPTS --> PREDICT_FLAGS
    
    MAIN_FLAGS --> MODEL_FN
    MAIN_FLAGS --> FLAGS_JSON
    
    FILTER_FLAGS --> FILTER_MAIN
    FILTER_MAIN --> THRESHOLD_JSON
    FILTER_MAIN --> PRELIM_STATS
    
    PREDICT_FLAGS --> PREDICT_RUN
    PREDICT_RUN --> INFO_FILES
    
    THRESHOLD_JSON --> FILTER_MAIN
    PRELIM_STATS --> FILTER_MAIN
    INFO_FILES --> FILTER_MAIN
    
    style MAIN_FLAGS fill:#f9f9f9
    style FILTER_FLAGS fill:#f9f9f9
    style PREDICT_FLAGS fill:#f9f9f9
```

**Sources**: [main.py:40-292](), [filter_unlabel.py:31-95]()

---

## Flag Categories

The command-line flags are organized into functional categories. Understanding these categories helps in configuring experiments efficiently.

### main.py Flag Categories

```mermaid
graph LR
    subgraph "main.py Flags"
        EXPERIMENT["Experiment Flags<br/>--task_name<br/>--model_dir<br/>--mode<br/>--train_steps"]
        
        INFRA["Infrastructure Flags<br/>--use_tpu<br/>--tpu<br/>--num_tpu_cores<br/>--iterations_per_loop"]
        
        MODEL["Model Flags<br/>--model_name<br/>--dropout_rate<br/>--stochastic_depth_rate<br/>--depth_coefficient"]
        
        DATA["Data Flags<br/>--label_data_dir<br/>--unlabel_data_dir<br/>--num_train_images<br/>--input_image_size"]
        
        TRAINING["Training Flags<br/>--base_learning_rate<br/>--weight_decay<br/>--label_smoothing<br/>--train_batch_size"]
        
        NOISY["Noisy Student Flags<br/>--unlabel_ratio<br/>--teacher_model_path<br/>--teacher_softmax_temp<br/>--randaug_mag"]
    end
    
    EXPERIMENT --> model_fn
    INFRA --> TPUEstimator
    MODEL --> efficientnet_builder
    DATA --> data_input
    TRAINING --> utils.build_optimizer
    NOISY --> model_fn
    
    model_fn["model_fn()"]
    TPUEstimator["tf.estimator.tpu.TPUEstimator"]
    efficientnet_builder["efficientnet_builder.build_model()"]
    data_input["data_input.DataInput"]
    utils.build_optimizer["utils.build_optimizer()"]
```

**Sources**: [main.py:44-292]()

### filter_unlabel.py Flag Categories

```mermaid
graph LR
    subgraph "filter_unlabel.py Flags"
        PATH_FLAGS["Path Flags<br/>--input_dir<br/>--prediction_dir<br/>--output_dir<br/>--info_dir"]
        
        SHARD_FLAGS["Sharding Flags<br/>--num_shards<br/>--shard_id<br/>--total_replicas<br/>--task"]
        
        FILTER_FLAGS["Filtering Flags<br/>--num_image<br/>--min_threshold<br/>--max_prob<br/>--only_get_stats"]
        
        FORMAT_FLAGS["Format Flags<br/>--file_prefix<br/>--data_type<br/>--num_label_classes"]
    end
    
    PATH_FLAGS --> get_label_to_image_idx
    SHARD_FLAGS --> get_worker_id_list
    FILTER_FLAGS --> get_threshold
    FORMAT_FLAGS --> input_dataset
    
    get_label_to_image_idx["get_label_to_image_idx()"]
    get_worker_id_list["get_worker_id_list()"]
    get_threshold["get_threshold()"]
    input_dataset["input_dataset()"]
```

**Sources**: [filter_unlabel.py:33-95]()

---

## Common Configuration Patterns

The following table shows typical flag combinations for common use cases:

| Use Case | Key Flags | Example Values | Notes |
|----------|-----------|----------------|-------|
| **SVHN Online Training** | `--mode`<br/>`--unlabel_ratio`<br/>`--teacher_model_name` | `train`<br/>`1.0`<br/>`efficientnet-b0` | Teacher predicts on-the-fly |
| **SVHN Offline Training** | `--mode`<br/>`--unlabel_data_dir`<br/>`--teacher_model_path` | `train`<br/>`gs://bucket/unlabeled`<br/>`None` | Uses pre-filtered data |
| **ImageNet Training** | `--task_name`<br/>`--model_name`<br/>`--train_batch_size`<br/>`--unlabel_ratio` | `imagenet`<br/>`efficientnet-b7`<br/>`2048`<br/>`3.0` | Large-scale training |
| **Distributed Prediction** | `--mode`<br/>`--shard_id`<br/>`--num_shards` | `predict`<br/>`0-127`<br/>`128` | Parallelized across shards |
| **Statistics Collection** | `--only_get_stats`<br/>`--prelim_stats_dir` | `1`<br/>`gs://bucket/stats` | First phase of filtering |
| **Actual Filtering** | `--only_get_stats`<br/>`--num_image`<br/>`--min_threshold` | `0`<br/>`1300`<br/>`0.3` | Second phase of filtering |
| **Model Evaluation** | `--mode`<br/>`--eval_batch_size` | `eval`<br/>`8` | Uses moving average weights |

**Sources**: [main.py:72-76](), [main.py:361-365](), [filter_unlabel.py:80](), [filter_unlabel.py:53]()

---

## Flag Interaction Map

Some flags have dependencies or interactions with other flags. This diagram shows critical relationships:

```mermaid
graph TD
    task_name["--task_name"]
    model_name["--model_name"]
    unlabel_ratio["--unlabel_ratio"]
    teacher_model_name["--teacher_model_name"]
    use_tpu["--use_tpu"]
    train_batch_size["--train_batch_size"]
    only_get_stats["--only_get_stats"]
    shard_id["--shard_id"]
    
    task_name -->|"Sets defaults"| input_image_size["--input_image_size<br/>--num_label_classes<br/>--small_image_model"]
    
    model_name -->|"Determines"| dropout_rate["--dropout_rate<br/>--stochastic_depth_rate"]
    
    unlabel_ratio -->|"Requires"| unlabel_data_dir["--unlabel_data_dir"]
    
    teacher_model_name -->|"Requires"| teacher_model_path["--teacher_model_path"]
    
    use_tpu -->|"Enables"| transpose_input["--transpose_input<br/>--use_bfloat16<br/>--num_shards_per_group"]
    
    train_batch_size -->|"Scales"| base_learning_rate["--base_learning_rate"]
    
    only_get_stats -->|"Controls"| filtering_phase["Filtering Phase<br/>Stats vs Actual"]
    
    shard_id -->|"When 0"| master_job["is_master_job()<br/>Threshold calculation"]
    
    style input_image_size fill:#f9f9f9
    style dropout_rate fill:#f9f9f9
    style unlabel_data_dir fill:#f9f9f9
    style teacher_model_path fill:#f9f9f9
    style transpose_input fill:#f9f9f9
    style base_learning_rate fill:#f9f9f9
    style filtering_phase fill:#f9f9f9
    style master_job fill:#f9f9f9
```

**Sources**: [main.py:680-689](), [main.py:566-568](), [main.py:361-367](), [filter_unlabel.py:357-358]()

---

## Data Path Structure

The codebase expects specific directory structures for different data types. Understanding these conventions is critical for correct configuration.

### Training Data Paths

```mermaid
graph TD
    subgraph "Labeled Data Structure"
        LABEL_ROOT["label_data_dir"]
        LABEL_TRAIN["train-*-of-*<br/>TFRecord files"]
        LABEL_DEV["dev-*-of-*<br/>Validation set"]
        LABEL_TEST["test-*-of-*<br/>Test set (SVHN only)"]
        
        LABEL_ROOT --> LABEL_TRAIN
        LABEL_ROOT --> LABEL_DEV
        LABEL_ROOT --> LABEL_TEST
    end
    
    subgraph "Unlabeled Data Structure"
        UNLABEL_ROOT["unlabel_data_dir"]
        UNLABEL_TRAIN["train-*-of-*<br/>Unlabeled TFRecords"]
        UNLABEL_PROBS["Probability annotations<br/>(optional)"]
        
        UNLABEL_ROOT --> UNLABEL_TRAIN
        UNLABEL_ROOT --> UNLABEL_PROBS
    end
    
    subgraph "Model Checkpoint Structure"
        MODEL_ROOT["model_dir"]
        CKPT_FILES["model.ckpt-*<br/>Checkpoint files"]
        FLAGS_FILE["FLAGS.json<br/>Configuration snapshot"]
        EVENTS["events.out.tfevents.*<br/>TensorBoard logs"]
        
        MODEL_ROOT --> CKPT_FILES
        MODEL_ROOT --> FLAGS_FILE
        MODEL_ROOT --> EVENTS
    end
```

**Sources**: [main.py:49-51](), [main.py:215](), [main.py:54-56]()

### Prediction and Filtering Paths

```mermaid
graph TD
    subgraph "Prediction Output Structure"
        PRED_ROOT["prediction_dir"]
        PRED_FILES["train-pred-*.5d-of-*.5d-*.5d<br/>Prediction TFRecords"]
        INFO_FILES["train-info-*.5d-of-*.5d-*.5d<br/>Metadata files"]
        
        PRED_ROOT --> PRED_FILES
        PRED_ROOT --> INFO_FILES
    end
    
    subgraph "Filtering Input/Output"
        FILTER_IN["input_dir<br/>Original unlabeled data"]
        FILTER_PRED["prediction_dir<br/>Teacher predictions"]
        FILTER_INFO["info_dir<br/>Image count metadata"]
        FILTER_PRELIM["prelim_stats_dir<br/>Preliminary statistics"]
        FILTER_OUT["output_dir"]
        
        FILTER_OUT_DATA["data/train-*-*.5d-of-*.5d<br/>Filtered TFRecords"]
        FILTER_OUT_SAMPLES["samples/<uid>/image_*.jpeg<br/>Sample images"]
        FILTER_OUT_STATS["stats/stats_*.5d_*.json<br/>Final statistics"]
        FILTER_OUT_THRESH["threshold.json<br/>Confidence cutoffs"]
        
        FILTER_IN --> filter_process["Filtering Process"]
        FILTER_PRED --> filter_process
        FILTER_INFO --> filter_process
        FILTER_PRELIM --> filter_process
        
        filter_process --> FILTER_OUT
        FILTER_OUT --> FILTER_OUT_DATA
        FILTER_OUT --> FILTER_OUT_SAMPLES
        FILTER_OUT --> FILTER_OUT_STATS
        FILTER_OUT --> FILTER_OUT_THRESH
    end
```

**Sources**: [filter_unlabel.py:33-41](), [filter_unlabel.py:298-300]()

---

## File Naming Conventions

The codebase uses specific file naming patterns for sharded data and metadata:

### Standard Naming Patterns

| File Type | Pattern | Example | Description |
|-----------|---------|---------|-------------|
| **TFRecord Shard** | `{prefix}-{shard_id}-of-{num_shards}` | `train-00042-of-01024` | Standard TFRecord format |
| **Prediction Output** | `train-pred-%.5d-of-%.5d-%.5d` | `train-pred-00042-of-00128-00003` | shard_id, num_shards, worker_id |
| **Info Metadata** | `train-info-%.5d-of-%.5d-%.5d` | `train-info-00042-of-00128-00003` | Matches prediction pattern |
| **Preliminary Stats** | `prelim_stats_%.5d_%d.json` | `prelim_stats_00042_0.json` | shard_id, task_id |
| **Final Stats** | `stats_%.5d_%d.json` | `stats_00042_0.json` | shard_id, task_id |
| **Checkpoint** | `model.ckpt-{step}` | `model.ckpt-109474` | TensorFlow checkpoint |
| **Sample Images** | `image_{shard}_{task}_{cnt}_{prob:.2f}.jpeg` | `image_42_0_1234_0.87.jpeg` | Filtered samples |

**Sources**: [filter_unlabel.py:108-109](), [filter_unlabel.py:144-146](), [filter_unlabel.py:269-270](), [filter_unlabel.py:405](), [filter_unlabel.py:590]()

---

## JSON Configuration File Formats

The system generates and consumes several JSON files during the filtering and training process.

### FLAGS.json Format

Generated during training to record the exact configuration used:

```json
{
  "task_name": "imagenet",
  "model_name": "efficientnet-b7",
  "train_batch_size": 2048,
  "base_learning_rate": 0.016,
  "unlabel_ratio": 3.0,
  "teacher_model_name": "efficientnet-b7",
  "randaug_mag": 27,
  "train_steps": 109474,
  "...": "all other flags"
}
```

**Sources**: [main.py:695-697]()

### threshold.json Format

Generated by the master job during filtering to specify per-class confidence thresholds:

```json
{
  "n01440764": [0.85, 2547],
  "n01443537": [0.82, 1876],
  "n01484850": [0.78, 2134],
  "...": "threshold and total_image for each class UID"
}
```

The tuple format is `[confidence_threshold, total_images_above_threshold]`.

**Sources**: [filter_unlabel.py:475-477]()

### prelim_stats_*.json Format

Generated by each worker during the first statistics collection phase:

```json
{
  "n01440764": [[0.00, 0], [0.01, 5], [0.02, 12], "..."],
  "n01443537": [[0.00, 0], [0.01, 3], [0.02, 8], "..."],
  "...": "counts at each probability threshold for each class"
}
```

Each entry contains `[probability_threshold, count_at_threshold]` pairs.

**Sources**: [filter_unlabel.py:420-424]()

### info-*.txt Format

JSON file containing metadata about prediction outputs:

```json
{
  "image_num": 12547
}
```

**Sources**: [filter_unlabel.py:147-148]()

---

## Mode-Specific Configurations

Different execution modes require specific flag combinations:

### Training Mode Configuration

```mermaid
graph LR
    subgraph "mode=train"
        TRAIN_REQ["Required Flags"]
        TRAIN_OPT["Optional Flags"]
        
        TRAIN_REQ --> label_data_dir
        TRAIN_REQ --> model_dir
        TRAIN_REQ --> model_name
        
        TRAIN_OPT --> unlabel_data_dir
        TRAIN_OPT --> teacher_model_path
        TRAIN_OPT --> init_model_path
        
        label_data_dir["--label_data_dir"]
        model_dir["--model_dir"]
        model_name["--model_name"]
        unlabel_data_dir["--unlabel_data_dir<br/>(for semi-supervised)"]
        teacher_model_path["--teacher_model_path<br/>(for online prediction)"]
        init_model_path["--init_model_path<br/>(for initialization)"]
    end
    
    subgraph "Execution"
        train_fn["est.train()<br/>TPUEstimator.train()"]
    end
    
    model_dir --> train_fn
    label_data_dir --> train_fn
```

**Sources**: [main.py:782-786]()

### Evaluation Mode Configuration

```mermaid
graph LR
    subgraph "mode=eval"
        EVAL_REQ["Required Flags"]
        
        EVAL_REQ --> label_data_dir_eval
        EVAL_REQ --> model_dir_eval
        EVAL_REQ --> num_eval_images
        
        label_data_dir_eval["--label_data_dir"]
        model_dir_eval["--model_dir<br/>(with checkpoints)"]
        num_eval_images["--num_eval_images<br/>--num_test_images"]
    end
    
    subgraph "Execution"
        eval_fn["est.evaluate()<br/>Uses EMA weights"]
    end
    
    model_dir_eval --> eval_fn
    label_data_dir_eval --> eval_fn
```

**Sources**: [main.py:787-805]()

### Prediction Mode Configuration

```mermaid
graph LR
    subgraph "mode=predict"
        PRED_REQ["Required Flags"]
        
        PRED_REQ --> unlabel_data_dir_pred
        PRED_REQ --> model_dir_pred
        PRED_REQ --> prediction_dir
        
        unlabel_data_dir_pred["--unlabel_data_dir"]
        model_dir_pred["--model_dir<br/>(with checkpoint)"]
        prediction_dir["Implicit in predict_label.py"]
    end
    
    subgraph "Execution"
        pred_fn["run_prediction()<br/>Distributed across shards"]
    end
    
    model_dir_pred --> pred_fn
    unlabel_data_dir_pred --> pred_fn
```

**Sources**: [main.py:806-807]()

---

## Sharding and Parallelization

The filtering and prediction systems use a two-level sharding strategy:

### Sharding Architecture

```mermaid
graph TD
    subgraph "Data Sharding"
        TOTAL_DATA["Total Unlabeled Dataset"]
        
        SHARD_0["Shard 0<br/>--shard_id=0"]
        SHARD_1["Shard 1<br/>--shard_id=1"]
        SHARD_N["Shard 127<br/>--shard_id=127"]
        
        TOTAL_DATA --> SHARD_0
        TOTAL_DATA --> SHARD_1
        TOTAL_DATA --> SHARD_N
    end
    
    subgraph "Worker Replication"
        SHARD_0 --> WORKER_0_0["Worker 0<br/>--task=0"]
        SHARD_0 --> WORKER_0_1["Worker 1<br/>--task=1"]
        SHARD_0 --> WORKER_0_R["Worker R-1<br/>--task=R-1"]
    end
    
    subgraph "Coordination"
        WORKER_0_0 -->|"Write"| PRELIM_0_0["prelim_stats_00000_0.json"]
        WORKER_0_1 -->|"Write"| PRELIM_0_1["prelim_stats_00000_1.json"]
        
        MASTER["Master Job<br/>shard_id=0, task=0"]
        
        PRELIM_0_0 -->|"Aggregate"| MASTER
        PRELIM_0_1 -->|"Aggregate"| MASTER
        
        MASTER -->|"Write"| THRESHOLD["threshold.json"]
        
        THRESHOLD -->|"Read by all"| WORKER_0_0
        THRESHOLD -->|"Read by all"| WORKER_0_1
    end
    
    style MASTER fill:#f9f9f9
    style THRESHOLD fill:#f9f9f9
```

**Sources**: [filter_unlabel.py:357-358](), [filter_unlabel.py:426-442](), [filter_unlabel.py:121-133]()

---

## Critical Flag Defaults

Some flags have defaults that significantly impact behavior:

| Flag | Default | Impact if Changed | Location |
|------|---------|-------------------|----------|
| `--num_shards` | `128` | Controls parallelism level | [filter_unlabel.py:44]() |
| `--num_image` | `1300` | Per-class target for filtering | [filter_unlabel.py:53]() |
| `--unlabel_ratio` | `0` | Disables semi-supervised learning | [main.py:218]() |
| `--teacher_softmax_temp` | `-1` | Uses hard labels instead of soft | [main.py:222-224]() |
| `--randaug_mag` | `27` | Controls augmentation strength | [main.py:256]() |
| `--moving_average_decay` | `0.9999` | EMA for evaluation weights | [main.py:179]() |
| `--label_smoothing` | `0.1` | Smoothing for cross-entropy loss | [main.py:187]() |
| `--use_bfloat16` | `True` | Mixed precision training | [main.py:169-171]() |
| `--transpose_input` | `True` | TPU optimization | [main.py:165]() |
| `--iterations_per_loop` | `1000` | TPU training loop size | [main.py:147-152]() |

**Sources**: [main.py:165-292](), [filter_unlabel.py:44-95]()

---

## Next Steps

For detailed information on specific configuration aspects:
- See [Command-Line Arguments](#9.1) for complete flag documentation
- See [Directory Structure and File Formats](#9.2) for detailed path specifications
- See [Shell Script Reference](#9.3) for script usage patterns

For understanding how to use these configurations in practice:
- See [SVHN Workflow](#4) for small-scale examples
- See [ImageNet Workflow](#5) for large-scale examples
- See [Hyperparameter Configuration](#8.3) for tuning guidance

---

# Page: Command-Line Arguments

# Command-Line Arguments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [filter_unlabel.py](filter_unlabel.py)
- [main.py](main.py)
- [predict_label.py](predict_label.py)

</details>



This page provides a complete reference for all command-line arguments used in the Noisy Student Training codebase. These arguments control training, evaluation, prediction, and data filtering operations across three main scripts: `main.py`, `filter_unlabel.py`, and `predict_label.py`.

For information about shell scripts that invoke these commands, see [Shell Script Reference](#9.3). For practical usage examples in complete workflows, see [SVHN Workflow](#4) and [ImageNet Workflow](#5).

---

## Overview

The Noisy Student Training system uses command-line flags (via `absl.flags`) to configure all aspects of model training, data processing, and distributed execution. Arguments are organized into three main scripts:

1. **main.py**: Training, evaluation, and prediction with TPUEstimator
2. **filter_unlabel.py**: Confidence-based filtering of pseudo-labeled data
3. **predict_label.py**: Distributed prediction on unlabeled data shards

## Argument Categories and Flow

The following diagram shows how arguments are organized across the three main modules and their primary purposes:

```mermaid
graph TB
    subgraph "main.py Arguments"
        CORE["Core Execution<br/>--mode, --model_dir<br/>--task_name"]
        DATA["Data Paths<br/>--label_data_dir<br/>--unlabel_data_dir"]
        MODEL["Model Config<br/>--model_name<br/>--input_image_size"]
        TPU["TPU/Hardware<br/>--use_tpu, --tpu<br/>--num_tpu_cores"]
        TRAIN["Training Params<br/>--train_steps<br/>--base_learning_rate"]
        TEACHER["Teacher-Student<br/>--teacher_model_name<br/>--teacher_softmax_temp"]
        AUG["Augmentation<br/>--augment_name<br/>--randaug_mag"]
    end
    
    subgraph "filter_unlabel.py Arguments"
        FILTER_IO["I/O Directories<br/>--input_dir<br/>--prediction_dir<br/>--output_dir"]
        FILTER_SHARD["Sharding<br/>--num_shards<br/>--shard_id<br/>--total_replicas"]
        FILTER_THRESH["Thresholds<br/>--num_image<br/>--min_threshold<br/>--only_get_stats"]
    end
    
    subgraph "predict_label.py Arguments"
        PRED_IO["I/O Config<br/>--predict_ckpt_path<br/>--output_dir<br/>--label_data_dir"]
        PRED_SHARD["Sharding<br/>--num_shards<br/>--shard_id<br/>--worker_id"]
        PRED_MODE["Mode<br/>--reassign_label"]
    end
    
    CORE --> TPU
    CORE --> DATA
    DATA --> MODEL
    MODEL --> TRAIN
    TRAIN --> TEACHER
    TEACHER --> AUG
    
    FILTER_IO --> FILTER_SHARD
    FILTER_SHARD --> FILTER_THRESH
    
    PRED_IO --> PRED_SHARD
    PRED_SHARD --> PRED_MODE
```

**Sources:** [main.py:40-292](), [filter_unlabel.py:31-95](), [predict_label.py:33-59]()

---

## main.py Command-Line Arguments

The `main.py` script serves as the primary entry point for training, evaluation, and prediction. It accepts 60+ command-line arguments organized into the following categories.

### Core Execution Flags

These arguments control the basic operation mode and directory structure:

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--mode` | string | `'train_and_eval'` | Execution mode: `train_and_eval`, `train`, `eval`, or `predict` |
| `--task_name` | string | `'imagenet'` | Dataset identifier: `imagenet` or `svhn` |
| `--model_dir` | string | None | Directory for model checkpoints and summaries |
| `--label_data_dir` | string | None | Directory containing labeled training data (TFRecords) |

**Usage Example:**
```bash
python main.py \
  --mode=train \
  --task_name=imagenet \
  --model_dir=gs://bucket/models/student_b7 \
  --label_data_dir=gs://bucket/imagenet/train
```

**Sources:** [main.py:45-73]()

### Model Architecture Configuration

Arguments for specifying the EfficientNet model variant and structure:

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--model_name` | string | `'efficientnet-b0'` | EfficientNet variant: b0-b7, l2, etc. |
| `--input_image_size` | int | None | Input resolution (auto-detected from model if not specified) |
| `--num_label_classes` | int | 1000 | Number of output classes |
| `--depth_coefficient` | float | None | Override depth scaling factor |
| `--width_coefficient` | float | None | Override width scaling factor |
| `--dropout_rate` | float | None | Dropout rate for final layer |
| `--stochastic_depth_rate` | float | None | Drop connect rate (stochastic depth) |
| `--small_image_model` | bool | False | Whether images are 32x32 (set automatically for SVHN) |

**Sources:** [main.py:66-69,79-81,161-162,190-196,204-210,281-282]()

### Training Hyperparameters

Core training configuration including batch sizes, steps, and optimization:

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--train_steps` | int | 109474 | Total training steps (350 epochs for ImageNet) |
| `--train_batch_size` | int | 4096 | Global batch size for training |
| `--eval_batch_size` | int | 8 | Batch size for evaluation |
| `--train_ratio` | float | 1.0 | Multiplier for train_steps and decay schedule |
| `--base_learning_rate` | float | 0.016 | Base LR when batch size is 256 |
| `--final_base_lr` | float | None | Final learning rate for cosine decay |
| `--weight_decay` | float | 1e-5 | L2 regularization coefficient |
| `--label_smoothing` | float | 0.1 | Label smoothing parameter |
| `--moving_average_decay` | float | 0.9999 | Exponential moving average decay for weights |

**Sources:** [main.py:75-89,173-188]()

### TPU and Hardware Configuration

Arguments for distributed training on TPUs or GPUs:

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--use_tpu` | bool | True | Use TPU for training/evaluation |
| `--tpu` | string | None | TPU name or grpc://ip:port address |
| `--gcp_project` | string | None | GCP project for TPU |
| `--tpu_zone` | string | None | GCP zone for TPU |
| `--num_tpu_cores` | int | None | Number of TPU cores |
| `--use_bfloat16` | bool | True | Use bfloat16 precision for activations |
| `--transpose_input` | bool | True | Use TPU double transpose optimization |
| `--data_format` | string | `'channels_last'` | Data format: `channels_first` or `channels_last` |
| `--iterations_per_loop` | int | 1000 | Steps per TPU training loop |
| `--num_shards_per_group` | int | -1 | TPU-specific batch norm hyperparameter |

**Sources:** [main.py:96-119,146-166,168-171,261-263,272-273]()

### Teacher-Student Configuration

Arguments specific to the Noisy Student training paradigm:

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--unlabel_data_dir` | string | `''` | Directory containing unlabeled data |
| `--unlabel_ratio` | float | 0 | Ratio of unlabeled to labeled batch size |
| `--teacher_model_name` | string | None | Teacher model variant (e.g., `efficientnet-b7`) |
| `--teacher_model_path` | string | None | Path to teacher model checkpoint |
| `--teacher_softmax_temp` | float | -1 | Softmax temperature for teacher predictions (-1 = hard labels) |
| `--init_model` | bool | False | Whether to initialize student from checkpoint |
| `--init_model_path` | string | None | Path to initialization checkpoint |

**Key Behavior:**
- When `--unlabel_ratio=0`, only labeled data is used (teacher training mode)
- When `--unlabel_ratio > 0`, combines labeled and pseudo-labeled data (student training)
- When `--teacher_model_name` is set, teacher predictions are computed on-the-fly
- When `--teacher_softmax_temp=-1`, uses hard labels (argmax); otherwise uses soft probabilities

**Sources:** [main.py:58-64,214-237]()

### Data Augmentation Configuration

Arguments controlling image augmentation strength:

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--augment_name` | string | None | Augmentation type: `None` (basic) or `v1` (RandAugment) |
| `--randaug_mag` | int | 27 | RandAugment magnitude (0-27) |
| `--randaug_layer` | int | 2 | Number of RandAugment operations per image |
| `--cutout_op` | bool | True | Enable cutout in RandAugment |
| `--remove_aug` | bool | False | Use center crop instead of random crop |
| `--unl_aug` | string | `'default'` | Augmentation strategy for unlabeled data |

**Sources:** [main.py:239-245,255-259,275-279]()

### Training Control and Checkpointing

Arguments for managing training progress and checkpoints:

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--save_checkpoints_steps` | int | 1000 | Steps between checkpoint saves |
| `--keep_checkpoint_max` | int | 5 | Maximum number of checkpoints to keep |
| `--steps_per_eval` | int | 3000 | Steps between evaluation runs |
| `--train_last_step_num` | int | -1 | For fine-tuning: only train last N steps |
| `--fix_layer_num` | int | -1 | Freeze first N layers during fine-tuning |
| `--skip_host_call` | bool | False | Skip host_call for training summaries |
| `--log_step_count_steps` | int | 64 | Steps between logging global step info |

**Sources:** [main.py:131-144,198-199,226-229,247-253]()

### Dataset Configuration

Arguments for dataset size and sharding:

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--num_train_images` | int | None | Size of training dataset (auto-detected if None) |
| `--num_eval_images` | int | None | Size of validation dataset |
| `--num_test_images` | int | None | Size of test dataset |
| `--num_train_shards` | int | None | Number of training data shards |
| `--use_cache` | bool | True | Enable caching for training input pipeline |
| `--label_data_sample_prob` | float | 1.0 | Probability of sampling labeled images (for batch size < num_tpu_cores) |

**Sources:** [main.py:122-129,201-202,265-270,287-288]()

### Debugging and Miscellaneous

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--debug` | int | 0 | Debug mode flag |
| `--master` | string | None | TensorFlow master (not used) |

**Sources:** [main.py:102-104,212]()

---

## Argument Flow in Training Pipeline

This diagram shows how `main.py` arguments flow through the training pipeline and affect different components:

```mermaid
graph LR
    INPUT["Command-Line Args"]
    
    INPUT --> MODE["--mode"]
    INPUT --> PATHS["Data Paths<br/>--label_data_dir<br/>--unlabel_data_dir"]
    INPUT --> MODEL_CFG["Model Config<br/>--model_name<br/>--dropout_rate"]
    INPUT --> TRAIN_CFG["Training Config<br/>--train_steps<br/>--base_learning_rate"]
    INPUT --> TEACHER_CFG["Teacher Config<br/>--teacher_model_name<br/>--unlabel_ratio"]
    
    MODE --> ESTIMATOR["TPUEstimator"]
    PATHS --> DATA_INPUT["data_input.DataInput"]
    MODEL_CFG --> BUILDER["efficientnet_builder"]
    TRAIN_CFG --> OPTIMIZER["utils.build_optimizer"]
    TEACHER_CFG --> MODEL_FN["model_fn"]
    
    DATA_INPUT --> MODEL_FN
    BUILDER --> MODEL_FN
    OPTIMIZER --> MODEL_FN
    MODEL_FN --> ESTIMATOR
    
    ESTIMATOR --> TRAIN_OP["Training Loop"]
    ESTIMATOR --> EVAL_OP["Evaluation"]
    ESTIMATOR --> PRED_OP["Prediction"]
```

**Sources:** [main.py:307-670,679-814]()

---

## filter_unlabel.py Command-Line Arguments

The `filter_unlabel.py` script performs confidence-based filtering of pseudo-labeled data. It operates in two phases: statistics collection (`--only_get_stats=1`) and actual filtering (`--only_get_stats=0`).

### I/O Directory Configuration

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--input_dir` | string | `''` | Directory containing unlabeled images (TFRecords) |
| `--prediction_dir` | string | `''` | Directory with teacher predictions |
| `--info_dir` | string | `''` | Directory for shard metadata (image counts) |
| `--prelim_stats_dir` | string | `''` | Directory for preliminary statistics files |
| `--output_dir` | string | `''` | Directory for filtered output and thresholds |

**Sources:** [filter_unlabel.py:33-41]()

### Sharding and Distribution

Arguments for distributed filtering across multiple workers:

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--num_shards` | int | 128 | Total number of data shards |
| `--shard_id` | int | 0 | Current shard ID (0 to num_shards-1) |
| `--only_use_num_shards` | int | -1 | Use only first N shards (for testing) |
| `--total_replicas` | int | 1 | Number of workers processing each shard |
| `--total_label_replicas` | int | -1 | Auto-detected number of label replicas |
| `--task` | int | -1 | Task ID for distributed execution |

**Key Note:** The master job is identified by `shard_id==0` and `task==-1 or task==0`. This job aggregates statistics and computes global thresholds.

**Sources:** [filter_unlabel.py:43-62]()

### Filtering Configuration

Arguments controlling the filtering logic:

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--num_image` | int | 1300 | Target number of images per class |
| `--min_threshold` | float | 0.0 | Minimum confidence threshold |
| `--max_prob` | float | 2.0 | Maximum probability (handles floating point errors) |
| `--num_label_classes` | int | 1000 | Number of classes |
| `--upsample` | int | 1 | Whether to upsample classes with < num_image samples |
| `--only_get_stats` | int | 0 | If 1, only collect statistics; if 0, perform filtering |
| `--use_top` | int | 1 | Whether to use top-k selection |
| `--use_all` | bool | False | Include all samples above threshold (ignore num_image) |

**Filtering Process:**
1. **Statistics Phase** (`--only_get_stats=1`): Each worker collects per-class counts at different confidence thresholds
2. **Master Aggregation**: Master job (shard_id=0, task=0) aggregates statistics and computes per-class thresholds to achieve `num_image` samples per class
3. **Filtering Phase** (`--only_get_stats=0`): Workers read thresholds and filter images accordingly

**Sources:** [filter_unlabel.py:52-53,67-94]()

### Data Format Configuration

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--file_prefix` | string | `'train'` | Prefix for data files |
| `--data_type` | string | `'tfrecord'` | Data format: `tfrecord` or `sstable` |
| `--eval_imagenet_p` | bool | False | Special mode for ImageNet-P evaluation |

**Sources:** [filter_unlabel.py:82-91]()

### Debugging

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--debug` | int | 0 | Debug mode (processes only single shard/task) |

**Sources:** [filter_unlabel.py:64-65]()

---

## Filtering Workflow Diagram

This diagram illustrates how `filter_unlabel.py` arguments control the two-phase filtering process:

```mermaid
graph TD
    ARGS["filter_unlabel.py Arguments"]
    
    ARGS --> PHASE["--only_get_stats"]
    ARGS --> DIRS["I/O Directories<br/>--input_dir<br/>--prediction_dir<br/>--output_dir"]
    ARGS --> SHARD["Sharding Config<br/>--num_shards<br/>--shard_id<br/>--total_replicas"]
    ARGS --> FILTER_CFG["Filter Config<br/>--num_image<br/>--min_threshold"]
    
    PHASE --> STATS_MODE{"only_get_stats == 1?"}
    STATS_MODE -->|Yes| COLLECT["Collect Statistics<br/>get_label_to_image_idx<br/>get_threshold"]
    STATS_MODE -->|No| FILTER["Apply Filtering<br/>get_keep_image_idx<br/>filter_image_by_idx"]
    
    COLLECT --> PRELIM["Write prelim_stats_*.json"]
    PRELIM --> MASTER{"Is Master Job?<br/>shard_id==0, task==0"}
    MASTER -->|Yes| AGGREGATE["Aggregate Statistics<br/>get_total_counts"]
    AGGREGATE --> THRESH_CALC["Calculate Thresholds<br/>threshold.json"]
    MASTER -->|No| WAIT["Wait for threshold.json"]
    
    THRESH_CALC --> READ_THRESH["Read Thresholds"]
    WAIT --> READ_THRESH
    READ_THRESH --> FILTER
    
    FILTER --> OUTPUT["Write Filtered TFRecords"]
    
    SHARD --> COLLECT
    SHARD --> FILTER
    DIRS --> COLLECT
    DIRS --> FILTER
    FILTER_CFG --> THRESH_CALC
    FILTER_CFG --> FILTER
```

**Sources:** [filter_unlabel.py:136-178,181-221,224-354,357-503,588-630]()

---

## predict_label.py Command-Line Arguments

The `predict_label.py` script runs inference on unlabeled data shards to generate pseudo-labels. It operates in two modes: initial prediction and label reassignment.

### I/O Configuration

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--predict_ckpt_path` | string | `''` | Path to model checkpoint for inference |
| `--label_data_dir` | string | None | Directory containing input data (inherited from FLAGS) |
| `--output_dir` | string | `''` | Directory to write prediction results |
| `--info_dir` | string | `''` | Directory for shard metadata files |

**Sources:** [predict_label.py:35-39]()

### Sharding Configuration

Arguments for distributed prediction across shards:

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--num_shards` | int | 128 | Total number of data shards |
| `--shard_id` | string | `'0'` | Comma-separated list of shard IDs to process |
| `--total_replicas` | int | 1 | Number of replicas per shard |
| `--worker_id` | int | 0 | Worker ID within a shard (0 to total_replicas-1) |

**Key Usage:**
- Each prediction job processes one or more shards specified in `--shard_id`
- Example: `--shard_id='0,1,2'` processes shards 0, 1, and 2
- Distributed prediction typically uses 128 workers, each processing one shard

**Sources:** [predict_label.py:41-51]()

### Operation Mode

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--reassign_label` | bool | False | If True, regenerate labels for filtered data; if False, predict on raw unlabeled data |
| `--data_type` | string | `'tfrecord'` | Data format type |
| `--file_prefix` | string | `'train'` | File prefix for input data |

**Mode Behavior:**
- **Initial Prediction** (`--reassign_label=False`): Reads from `--label_data_dir` (unlabeled images), writes predictions to `--output_dir/train-info-*.tfrecord`
- **Label Reassignment** (`--reassign_label=True`): Reads filtered pseudo-labeled data, regenerates labels with improved student model

**Sources:** [predict_label.py:53-59]()

---

## Prediction Workflow Diagram

This diagram shows how `predict_label.py` arguments control the prediction pipeline:

```mermaid
graph TD
    ARGS["predict_label.py Arguments"]
    
    ARGS --> MODE["--reassign_label"]
    ARGS --> CKPT["--predict_ckpt_path"]
    ARGS --> SHARDS["--num_shards<br/>--shard_id<br/>--worker_id"]
    ARGS --> IO["--label_data_dir<br/>--output_dir"]
    
    MODE --> CHECK{"reassign_label?"}
    CHECK -->|False| INITIAL["Initial Prediction Mode"]
    CHECK -->|True| REASSIGN["Reassignment Mode"]
    
    INITIAL --> READ_UNLABEL["Read Unlabeled Data<br/>get_input_fn with<br/>label_data_dir"]
    REASSIGN --> READ_FILTERED["Read Filtered Data<br/>get_input_fn with<br/>reassign_label=True"]
    
    CKPT --> ESTIMATOR["Load Checkpoint<br/>estimator.predict"]
    READ_UNLABEL --> ESTIMATOR
    READ_FILTERED --> ESTIMATOR
    
    ESTIMATOR --> PREDICT["predict_on_dataset<br/>Generate Predictions"]
    
    PREDICT --> WRITE_MODE{"reassign_label?"}
    WRITE_MODE -->|False| WRITE_PRED["Write Predictions<br/>train-info-*.tfrecord<br/>probabilities + classes"]
    WRITE_MODE -->|True| WRITE_REASSIGN["Write Reassigned Data<br/>train-*-*.tfrecord<br/>with new labels"]
    
    SHARDS --> READ_UNLABEL
    SHARDS --> READ_FILTERED
    IO --> READ_UNLABEL
    IO --> READ_FILTERED
    IO --> WRITE_PRED
    IO --> WRITE_REASSIGN
```

**Sources:** [predict_label.py:93-122,124-189,191-263]()

---

## Cross-Module Argument Dependencies

The following table shows arguments that are shared or have dependencies across multiple scripts:

| Argument | main.py | filter_unlabel.py | predict_label.py | Notes |
|----------|---------|-------------------|------------------|-------|
| `num_shards` | ✗ | ✓ | ✓ | Typically 128; must match across all modules |
| `shard_id` | ✗ | ✓ | ✓ | Identifies which shard to process |
| `num_label_classes` | ✓ | ✓ | ✗ | Must match across training and filtering |
| `input_image_size` | ✓ | ✗ | ✓ (inherited) | Inherited by predict_label.py from FLAGS |
| `model_name` | ✓ | ✗ | ✓ (inherited) | Inherited by predict_label.py from FLAGS |
| `output_dir` | ✗ | ✓ | ✓ | Different meanings in each script |
| `data_type` | ✗ | ✓ | ✓ | Data format (tfrecord or sstable) |
| `file_prefix` | ✗ | ✓ | ✓ | Typically 'train' for both scripts |
| `debug` | ✓ | ✓ | ✗ | Enables debug mode |

**Sources:** [main.py:40-292](), [filter_unlabel.py:31-95](), [predict_label.py:33-59]()

---

## Typical Argument Configurations

### SVHN Teacher Training

```bash
python main.py \
  --mode=train \
  --task_name=svhn \
  --model_name=efficientnet-b0 \
  --model_dir=gs://bucket/svhn/teacher_b0 \
  --label_data_dir=gs://bucket/svhn/train \
  --train_batch_size=2048 \
  --train_steps=20000 \
  --base_learning_rate=0.128 \
  --use_tpu=True
```

### ImageNet Student Training with Unlabeled Data

```bash
python main.py \
  --mode=train \
  --task_name=imagenet \
  --model_name=efficientnet-b1 \
  --teacher_model_name=efficientnet-b0 \
  --model_dir=gs://bucket/imagenet/student_b1 \
  --label_data_dir=gs://bucket/imagenet/train \
  --unlabel_data_dir=gs://bucket/imagenet/filtered_unlabeled \
  --unlabel_ratio=3.0 \
  --train_batch_size=2048 \
  --augment_name=v1 \
  --randaug_mag=27 \
  --use_tpu=True
```

### Distributed Prediction

```bash
python main.py \
  --mode=predict \
  --task_name=imagenet \
  --model_name=efficientnet-b0 \
  --label_data_dir=gs://bucket/imagenet/unlabeled \
  --num_shards=128 \
  --shard_id=0 \
  --predict_ckpt_path=gs://bucket/imagenet/teacher_b0/model.ckpt-109474 \
  --output_dir=gs://bucket/imagenet/predictions
```

### Filtering with Statistics Collection

```bash
# Phase 1: Collect statistics (run on all workers)
python filter_unlabel.py \
  --input_dir=gs://bucket/imagenet/unlabeled \
  --prediction_dir=gs://bucket/imagenet/predictions \
  --output_dir=gs://bucket/imagenet/filtered \
  --prelim_stats_dir=gs://bucket/imagenet/prelim_stats \
  --info_dir=gs://bucket/imagenet/info \
  --num_shards=128 \
  --shard_id=0 \
  --task=0 \
  --total_replicas=1 \
  --num_image=1300 \
  --only_get_stats=1

# Phase 2: Apply filtering (run after master computes thresholds)
python filter_unlabel.py \
  --input_dir=gs://bucket/imagenet/unlabeled \
  --prediction_dir=gs://bucket/imagenet/predictions \
  --output_dir=gs://bucket/imagenet/filtered \
  --prelim_stats_dir=gs://bucket/imagenet/prelim_stats \
  --info_dir=gs://bucket/imagenet/info \
  --num_shards=128 \
  --shard_id=0 \
  --task=0 \
  --total_replicas=1 \
  --num_image=1300 \
  --only_get_stats=0
```

**Sources:** Shell scripts in repository (see [Shell Script Reference](#9.3))

---

## Argument Validation and Auto-Configuration

Certain arguments are automatically configured or validated in the code:

### Automatic Configuration in main.py

| Condition | Auto-Configured Arguments |
|-----------|---------------------------|
| `--task_name='svhn'` | Sets `input_image_size=32`, `small_image_model=True`, `num_label_classes=10` |
| `--num_train_images=None` | Auto-detected from task_info module |
| `--num_eval_images=None` | Auto-detected from task_info module |
| `--input_image_size=None` | Inferred from model_name using efficientnet_params |
| `--train_last_step_num=-1` | Set to train_steps |
| `--train_ratio != 1` | Multiplies train_steps and train_last_step_num |

**Sources:** [main.py:680-709]()

### Automatic Configuration in filter_unlabel.py

| Condition | Auto-Configured Arguments |
|-----------|---------------------------|
| `--total_label_replicas=-1` | Auto-detected by checking for prediction files |

**Sources:** [filter_unlabel.py:571-586]()

---

## Common Pitfalls and Best Practices

### Critical Argument Pairs

These arguments must be configured consistently:

1. **Sharding**: `--num_shards` must be identical across prediction and filtering scripts
2. **Class Count**: `--num_label_classes` in main.py must match filter_unlabel.py
3. **Teacher-Student**: When using `--teacher_model_name`, must also specify `--unlabel_data_dir` and `--unlabel_ratio > 0`
4. **TPU Batch Size**: `--train_batch_size` should be divisible by `--num_tpu_cores` for optimal performance

### Argument Precedence

1. **Model Configuration**: Explicit `--depth_coefficient` and `--width_coefficient` override values from `--model_name`
2. **Image Size**: Explicit `--input_image_size` overrides auto-detection from model
3. **Training Steps**: `--train_ratio` multiplies `--train_steps` after all other configurations

### Memory and Performance

| Scenario | Recommended Settings |
|----------|---------------------|
| Small batch size on TPU | Use `--label_data_sample_prob < 1.0` instead of reducing batch size below num_tpu_cores |
| Large models (B5-B7) | Enable `--use_bfloat16=True` and `--transpose_input=True` |
| Distributed prediction | Use `--num_shards=128` with one worker per shard for optimal parallelism |
| Debugging | Set `--debug=1`, `--iterations_per_loop=1`, `--train_steps=100` |

**Sources:** [main.py:265-270,419-423,719-742]()

---

## Related Documentation

- For practical workflow examples using these arguments, see [SVHN Workflow](#4) and [ImageNet Workflow](#5)
- For shell script examples that combine these arguments, see [Shell Script Reference](#9.3)
- For model architecture parameters affected by these flags, see [EfficientNet Architecture](#7)
- For TPU-specific optimization flags, see [TPU Optimization](#8.1)
- For data augmentation parameters, see [Data Input Pipeline](#6.3)

---

# Page: Directory Structure and File Formats

# Directory Structure and File Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data_input.py](data_input.py)

</details>



This page documents the directory structure, file naming conventions, and data formats used throughout the Noisy Student Training codebase. Understanding these conventions is essential for configuring experiments, debugging data pipeline issues, and extending the system to new datasets.

For information about command-line flags that reference these paths, see [Command-Line Arguments](#9.1). For dataset-specific setup procedures, see [SVHN Local Setup](#2.2) and [ImageNet Setup](#2.3).

## Overview of Directory Organization

The repository follows a flat structure at the top level with specialized subdirectories for scripts and data. The core Python modules reside in the root directory, while shell scripts are organized by dataset type.

### Top-Level Directory Structure

```mermaid
graph TD
    ROOT["Repository Root"] --> SCRIPTS["local_scripts/"]
    ROOT --> PYTHON["Python Modules"]
    ROOT --> NOTEBOOK["noisystudent_svhn.ipynb"]
    ROOT --> README["README.md"]
    
    SCRIPTS --> SVHN["svhn/"]
    SCRIPTS --> IMAGENET["imagenet/"]
    
    SVHN --> SVHN_PREPRO["prepro.sh"]
    SVHN --> SVHN_RUN["run.sh"]
    SVHN --> SVHN_PREDICT["predict.sh"]
    SVHN --> SVHN_FILTER["filter_unlabel.sh"]
    SVHN --> SVHN_REASSIGN["reassign.sh"]
    SVHN --> SVHN_OFFLINE["run_offline.sh"]
    
    IMAGENET --> IMG_TRAIN["train.sh"]
    IMAGENET --> IMG_EVAL["eval.sh"]
    IMAGENET --> IMG_PREDICT["predict.sh"]
    IMAGENET --> IMG_FILTER["filter_unlabel.sh"]
    IMAGENET --> IMG_REASSIGN["reassign.sh"]
    IMAGENET --> IMG_OFFLINE["run_offline.sh"]
    
    PYTHON --> MAIN["main.py"]
    PYTHON --> UTILS["utils.py"]
    PYTHON --> DATA_INPUT["data_input.py"]
    PYTHON --> FILTER_PY["filter_unlabel.py"]
    PYTHON --> PREDICT_PY["predict_label.py"]
    PYTHON --> PREPROC["preprocessing.py"]
    PYTHON --> EFFNET_BUILD["efficientnet_builder.py"]
    PYTHON --> EFFNET_MODEL["efficientnet_model.py"]
```

Sources: [README.md:1-104](), [data_input.py:1-445]()

| Directory | Purpose |
|-----------|---------|
| `local_scripts/svhn/` | Shell scripts for SVHN workflow orchestration |
| `local_scripts/imagenet/` | Shell scripts for ImageNet workflow orchestration |
| Root directory | Core Python modules for training, prediction, and filtering |

## Data Directory Structure

The system expects data to be organized in specific directory structures with consistent naming patterns. Data directories are specified via command-line flags like `--label_data_dir` and `--unlabel_data_dir`.

### TFRecord File Organization

Training and validation data are stored as sharded TFRecord files. The system uses different sharding strategies for training and validation sets.

```mermaid
graph LR
    DATA_DIR["Data Directory"] --> TRAIN_PATTERN["train-*-of-*"]
    DATA_DIR --> VAL_PATTERN["validation-*-of-*"]
    DATA_DIR --> EXTRA_PATTERN["extra-*-of-*"]
    
    TRAIN_PATTERN --> TRAIN_00000["train-00000-of-01024"]
    TRAIN_PATTERN --> TRAIN_00001["train-00001-of-01024"]
    TRAIN_PATTERN --> TRAIN_DOTS["..."]
    TRAIN_PATTERN --> TRAIN_01023["train-01023-of-01024"]
    
    VAL_PATTERN --> VAL_00000["validation-00000-of-00128"]
    VAL_PATTERN --> VAL_DOTS["..."]
    VAL_PATTERN --> VAL_00127["validation-00127-of-00128"]
    
    EXTRA_PATTERN --> EXTRA_FILES["extra-*-of-*<br/>(unlabeled data)"]
```

Sources: [data_input.py:297-308](), [data_input.py:395-399]()

**Sharding Conventions:**

| Dataset Split | Number of Shards | File Pattern | Example |
|---------------|------------------|--------------|---------|
| Training | 1024 (typical for ImageNet) | `train-{shard:05d}-of-{total:05d}` | `train-00000-of-01024` |
| Validation | 128 (typical for ImageNet) | `validation-{shard:05d}-of-{total:05d}` | `validation-00000-of-00128` |
| Extra/Unlabeled | Variable | `extra-*-of-*` or `train-*-of-*` | `extra-00000-of-00128` |

The system automatically discovers files matching these patterns using glob patterns in [data_input.py:395-399]().

### Multiple Data Directories

The system supports multiple data directories separated by semicolons in the `--label_data_dir` or `--unlabel_data_dir` flags. Each directory is processed independently and files are combined:

```python
# From data_input.py:387
for data_dir in all_data_dir.split(';'):
    file_pattern = os.path.join(data_dir, '{}*'.format(subset))
    new_files = tf.gfile.Glob(file_pattern)
```

Sources: [data_input.py:384-402]()

## TFRecord Data Formats

The system uses different TFRecord schemas for labeled data, unlabeled data with pseudo-labels, and prediction outputs.

### Labeled Data TFRecord Format

Standard labeled data records contain an encoded image and a class label.

```mermaid
graph LR
    TFRECORD["TFRecord File"] --> FEATURE1["'image/encoded'<br/>tf.string"]
    TFRECORD --> FEATURE2["'image/class/label'<br/>tf.int64"]
    
    FEATURE1 --> JPEG["JPEG-encoded<br/>image bytes"]
    FEATURE2 --> LABEL["Class label<br/>(1-indexed for ImageNet,<br/>0-indexed after processing)"]
```

Sources: [data_input.py:85-102]()

**Schema Definition:**

| Feature Key | Type | Shape | Description |
|-------------|------|-------|-------------|
| `image/encoded` | `tf.string` | scalar | JPEG-encoded image bytes |
| `image/class/label` | `tf.int64` | scalar | Class label (1-indexed for ImageNet) |

The label is decremented by 1 during parsing when `label_minus_one=True` to convert ImageNet's 1-1000 indexing to 0-999 [data_input.py:104-105]().

### Pseudo-Labeled (Unlabeled) Data TFRecord Format

Filtered unlabeled data with pseudo-labels includes additional probability information used for confidence-based weighting and analysis.

```mermaid
graph TB
    UNL_RECORD["Pseudo-Labeled TFRecord"] --> IMG_ENC["'image/encoded'<br/>tf.string"]
    UNL_RECORD --> PROBS["'probabilities'<br/>tf.float32[num_classes]"]
    UNL_RECORD --> LABEL_PRED["'label'<br/>tf.int64"]
    UNL_RECORD --> TOP_PROB["'prob'<br/>tf.float32"]
    
    IMG_ENC --> IMG_BYTES["JPEG-encoded<br/>image bytes"]
    PROBS --> FULL_DIST["Full probability<br/>distribution across<br/>all classes"]
    LABEL_PRED --> PRED_CLASS["Predicted class<br/>(argmax of probs)"]
    TOP_PROB --> CONFIDENCE["Confidence score<br/>(max probability)"]
```

Sources: [data_input.py:132-141]()

**Schema Definition:**

| Feature Key | Type | Shape | Description |
|-------------|------|-------|-------------|
| `image/encoded` | `tf.string` | scalar | JPEG-encoded image bytes |
| `probabilities` | `tf.float32` | `[num_label_classes]` | Full probability distribution from teacher model |
| `label` | `tf.int64` | scalar | Predicted class (argmax of probabilities) |
| `prob` | `tf.float32` | scalar | Top-1 probability (confidence score) |

This format is generated by the filtering process and consumed during student training [data_input.py:131-185]().

## Prediction and Statistics Files

The prediction and filtering pipeline generates intermediate files for distributed processing and threshold calculation.

### Prediction Output Files

When running `predict.sh`, the system generates prediction files for each shard containing class probabilities for unlabeled images.

**File Naming Pattern:**
- Prediction files: `{output_dir}/predictions_shard_{shard_id}.tfrecord`
- Generated by: Distributed prediction workers
- Format: TFRecords with `probabilities`, `label`, `prob`, `image/encoded` fields

### Statistics Files

The filtering process uses a two-phase approach with intermediate statistics files.

```mermaid
graph TD
    subgraph "Phase 1: Statistics Collection"
        PRELIM["prelim_stats_{shard_id}.json"]
        PRELIM --> PER_SHARD["Per-shard class<br/>distribution counts"]
    end
    
    subgraph "Phase 2: Threshold Calculation"
        MASTER["Master Job<br/>(shard_id=0)"]
        MASTER --> AGG["Aggregate statistics<br/>across all shards"]
        AGG --> CALC["Calculate per-class<br/>thresholds"]
        CALC --> THRESHOLD["threshold.json"]
    end
    
    subgraph "Phase 3: Filtering"
        THRESHOLD --> WORKERS["All worker shards"]
        WORKERS --> FILTERED["Filtered TFRecords<br/>with high-confidence<br/>pseudo-labels"]
    end
    
    PRELIM --> MASTER
```

Sources: [README.md:34-38](), [README.md:72-76]()

**Statistics File Formats:**

| File | Purpose | Generated By | Content |
|------|---------|--------------|---------|
| `prelim_stats_{shard_id}.json` | Per-shard class counts | `filter_unlabel.sh 1` with `--only_get_stats=1` | Class distribution statistics for each shard |
| `threshold.json` | Global confidence thresholds | Master worker (shard 0) during stats collection | Per-class confidence cutoffs ensuring balanced selection |

The master job aggregates preliminary statistics and calculates thresholds that ensure approximately `num_image` samples per class are selected from the unlabeled data.

## Checkpoint Directory Structure

Model checkpoints are stored in directories specified by `--model_dir` and `--teacher_model_path` flags.

### Checkpoint File Organization

```mermaid
graph TD
    MODEL_DIR["Model Directory<br/>(--model_dir)"] --> CKPT_FILES["Checkpoint Files"]
    MODEL_DIR --> EVENTS["Event Files<br/>(TensorBoard logs)"]
    MODEL_DIR --> GRAPH["graph.pbtxt"]
    
    CKPT_FILES --> META["model.ckpt-{step}.meta"]
    CKPT_FILES --> INDEX["model.ckpt-{step}.index"]
    CKPT_FILES --> DATA["model.ckpt-{step}.data-*"]
    CKPT_FILES --> LATEST["checkpoint<br/>(latest checkpoint pointer)"]
    
    TEACHER_DIR["Teacher Model Directory<br/>(--teacher_model_path)"] --> TEACHER_CKPT["Teacher checkpoint files<br/>loaded via utils.init_from_ckpt"]
```

Sources: Inferred from standard TensorFlow checkpoint structure and usage in training pipeline

**Checkpoint Components:**

| File Pattern | Purpose |
|--------------|---------|
| `model.ckpt-{step}.meta` | Graph definition and metadata |
| `model.ckpt-{step}.index` | Index mapping variable names to data file locations |
| `model.ckpt-{step}.data-*` | Actual tensor values (may be sharded) |
| `checkpoint` | Text file pointing to latest checkpoint |

## File Naming Conventions

The system uses consistent naming patterns across different processing stages.

### Sharded File Naming

All sharded processing (prediction, filtering) uses zero-padded shard indices:

```
{basename}-{shard_id:05d}-of-{total_shards:05d}
```

Example: `train-00042-of-01024`

### Distributed Processing Coordination

When running distributed jobs (e.g., `predict.sh` across 128 shards), each worker processes specific shards:

```bash
# From predict.sh pattern
for shard_id in {0..127}; do
    python main.py --mode=predict --shard_id=${shard_id} --num_shards=128 ...
done
```

Sources: [README.md:30-32](), [README.md:69-70]()

### Output Directory Patterns

| Process | Output Directory Flag | Typical Contents |
|---------|----------------------|------------------|
| Training | `--model_dir` | Checkpoints, TensorBoard events |
| Prediction | `--output_dir` | Prediction TFRecords per shard |
| Filtering | `--output_dir` | Filtered TFRecords, statistics files |
| Evaluation | `--model_dir` | Evaluation metrics in TensorBoard |

## Data Pipeline File Discovery

The data input pipeline automatically discovers files using glob patterns and organizes them for distributed processing.

```mermaid
graph TD
    CONFIG["Data Directory Config<br/>--label_data_dir or<br/>--unlabel_data_dir"] --> SPLIT["Split by semicolon<br/>for multiple directories"]
    
    SPLIT --> GLOB["For each directory:<br/>tf.gfile.Glob(pattern)"]
    
    GLOB --> TRAIN_GLOB["Pattern: '{dir}/train*'<br/>when is_training=True"]
    GLOB --> VAL_GLOB["Pattern: '{dir}/validation*'<br/>when is_training=False"]
    GLOB --> EXTRA_GLOB["Pattern: '{dir}/extra*'<br/>when unl=True"]
    
    TRAIN_GLOB --> SORT["Sort all discovered files"]
    VAL_GLOB --> SORT
    EXTRA_GLOB --> SORT
    
    SORT --> SHARD["Shard files across<br/>num_hosts workers"]
    SHARD --> SHUFFLE["Shuffle file order<br/>(training only)"]
    SHUFFLE --> DATASET["tf.data.Dataset<br/>from file list"]
```

Sources: [data_input.py:384-424]()

The file discovery logic in [data_input.py:369-444]() performs the following steps:

1. **Multi-directory support**: Split `all_data_dir` by semicolons
2. **Pattern matching**: Glob for `train*`, `validation*`, or `extra*` based on dataset subset
3. **Sorting**: Sort files to ensure consistent ordering [data_input.py:404]()
4. **Sharding**: Distribute files across workers using `dataset.shard(num_hosts, index)` [data_input.py:419]()
5. **Shuffling**: Shuffle file order during training to prevent reading same files after preemption [data_input.py:422-423]()

### Dataset Subset Selection

The subset name is determined automatically:

```python
# From data_input.py:388-394
if self.subset:
    subset = self.subset
else:
    if unl:
        subset = 'train'
    else:
        subset = 'train' if self.is_training else 'validation'
```

Sources: [data_input.py:388-394]()

## Example Directory Layout

A typical complete setup for ImageNet training might look like:

```
/path/to/data/
├── labeled_imagenet/
│   ├── train-00000-of-01024
│   ├── train-00001-of-01024
│   ├── ...
│   ├── validation-00000-of-00128
│   └── validation-00001-of-00128
│
├── unlabeled_imagenet/
│   ├── train-00000-of-00300
│   └── ...
│
├── predictions/
│   ├── predictions_shard_0.tfrecord
│   ├── predictions_shard_1.tfrecord
│   └── ...
│
├── filtered_unlabeled/
│   ├── train-00000-of-00128
│   ├── prelim_stats_0.json
│   ├── prelim_stats_1.json
│   ├── threshold.json
│   └── ...
│
└── models/
    ├── teacher_b0/
    │   ├── checkpoint
    │   ├── model.ckpt-12345.meta
    │   ├── model.ckpt-12345.index
    │   └── model.ckpt-12345.data-00000-of-00001
    │
    └── student_b1/
        └── (same checkpoint structure)
```

Sources: Synthesized from [README.md:56-90]() and [data_input.py:297-308]()

This layout supports the complete Noisy Student Training workflow: labeled data for initial teacher training, unlabeled data for pseudo-label generation, intermediate prediction files, filtered pseudo-labeled data, and separate checkpoint directories for teacher and student models.

---

# Page: Shell Script Reference

# Shell Script Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [local_scripts/imagenet/train.sh](local_scripts/imagenet/train.sh)
- [local_scripts/svhn/run.sh](local_scripts/svhn/run.sh)

</details>



## Purpose and Scope

This document provides a comprehensive reference for all shell scripts in the Noisy Student Training repository. These scripts serve as the primary orchestration layer, coordinating the execution of Python modules across different phases of the training pipeline.

For detailed workflow explanations, see [SVHN Workflow](#4) and [ImageNet Workflow](#5). For information about the Python modules these scripts invoke, see [Core Components](#6). For command-line arguments to the underlying Python programs, see [Command-Line Arguments](#9.1).

**Sources:** [README.md:1-104]()

## Script Organization

Shell scripts are organized into two parallel directory structures based on dataset:

```
local_scripts/
├── svhn/           # SVHN-specific scripts (small dataset workflows)
│   ├── prepro.sh
│   ├── run.sh
│   ├── predict.sh
│   ├── filter_unlabel.sh
│   ├── run_offline.sh
│   └── reassign.sh
└── imagenet/       # ImageNet-specific scripts (large dataset workflows)
    ├── train.sh
    ├── eval.sh
    ├── predict.sh
    ├── filter_unlabel.sh
    ├── run_offline.sh
    └── reassign.sh
```

Each dataset maintains the same script names for corresponding operations (e.g., `predict.sh`, `filter_unlabel.sh`), but with dataset-specific configurations. SVHN includes additional setup (`prepro.sh`) and online training (`run.sh`) scripts due to its smaller scale.

**Sources:** [README.md:14-90]()

## Script Execution Flow

The following diagram shows how scripts orchestrate the iterative Noisy Student Training workflow:

```mermaid
graph TD
    subgraph "SVHN_Workflow"
        S1["prepro.sh<br/>(Setup)"]
        S2["run.sh<br/>(Online Training)"]
        S3["predict.sh<br/>(Distributed Prediction)"]
        S4["filter_unlabel.sh 1<br/>(Collect Statistics)"]
        S5["filter_unlabel.sh 0<br/>(Filter Data)"]
        S6["run_offline.sh<br/>(Offline Training)"]
        S7["reassign.sh<br/>(Regenerate Labels)"]
        
        S1 --> S2
        S1 --> S3
        S3 --> S4
        S4 --> S5
        S5 --> S6
        S6 --> S7
        S7 --> S6
    end
    
    subgraph "ImageNet_Workflow"
        I1["train.sh<br/>(Training)"]
        I2["eval.sh<br/>(Evaluation)"]
        I3["predict.sh<br/>(Distributed Prediction)"]
        I4["filter_unlabel.sh 1<br/>(Collect Statistics)"]
        I5["filter_unlabel.sh 0<br/>(Filter Data)"]
        I6["run_offline.sh<br/>(Offline Training)"]
        I7["reassign.sh<br/>(Regenerate Labels)"]
        
        I1 --> I2
        I1 --> I3
        I3 --> I4
        I4 --> I5
        I5 --> I6
        I6 --> I2
        I6 --> I7
        I7 --> I6
    end
```

**Sources:** [README.md:18-90]()

## SVHN Scripts

### prepro.sh

**Purpose:** Downloads SVHN dataset and preprocesses it into TFRecord format. Also downloads the pre-trained teacher model checkpoint (97.9% accuracy).

**Usage:**
```bash
bash local_scripts/svhn/prepro.sh
```

**What it does:**
- Downloads SVHN training, test, and extra (unlabeled) datasets
- Converts data to TFRecord format
- Downloads teacher model checkpoint from remote storage
- Sets up directory structure in `./data/svhn/proc/` and `./ckpt/teacher_ckpt/`

**Prerequisites:** None (first step in workflow)

**Invokes:** Data download utilities and preprocessing scripts

**When to use:** Once at the beginning of any SVHN experiment to set up the environment.

**Sources:** [README.md:19-20]()

---

### run.sh

**Purpose:** Trains a student model using online prediction mode where the teacher model generates pseudo-labels on-the-fly during training. Also performs evaluation after training.

**Usage:**
```bash
bash local_scripts/svhn/run.sh
```

**Key configurations in script:**
- Model: `efficientnet-b0`
- Unlabeled ratio: `5` (5 unlabeled samples per labeled sample)
- RandAugment magnitude: `5`
- Learning rate: `0.0002`
- Batch size: `128`

**What it does:**
1. Removes existing checkpoint directory `./ckpt/exp_1/`
2. Calls `main.py --mode=train` with teacher model path and unlabeled data directory
3. Teacher generates predictions on unlabeled samples during training batches
4. Trains student model on combined labeled and pseudo-labeled data
5. Calls `main.py --mode=eval` to evaluate final model

**Prerequisites:**
- Completed `prepro.sh` (data and teacher checkpoint must exist)

**Invokes:**
- [main.py:21-40]() for training
- [main.py:43-50]() for evaluation

**When to use:** For quick SVHN experiments when you want immediate results without pre-computing predictions. Expected accuracy: 98.6% ± 0.1%.

**Trade-offs:**
- **Pros:** Simple, single command for complete workflow
- **Cons:** Slower than offline mode, recomputes teacher predictions for each epoch

**Sources:** [local_scripts/svhn/run.sh:1-51](), [README.md:22-25]()

---

### predict.sh

**Purpose:** Generates and stores teacher model predictions on unlabeled data, distributed across multiple shards for parallelization.

**Usage:**
```bash
bash local_scripts/svhn/predict.sh
```

**What it does:**
- Runs `main.py --mode=predict` for each shard (typically 128 shards)
- Loads teacher model checkpoint
- Iterates through unlabeled TFRecords
- Outputs prediction files containing class probabilities for each sample
- Prediction files stored in format: `predictions_shard_X_of_Y.npy`

**Prerequisites:**
- Completed `prepro.sh`
- Teacher model checkpoint available at `./ckpt/teacher_ckpt/`

**Invokes:** [main.py]() in prediction mode

**Parallelization:** Each shard can be processed independently on different GPUs/TPUs. Modify the script to run shards in parallel across multiple devices.

**Output location:** Configured by script variables, typically `./predictions/svhn/`

**When to use:** 
- When starting offline training workflow
- Before filtering to pre-compute all predictions
- When you have multiple GPUs/TPUs available for parallel processing

**Sources:** [README.md:30-32]()

---

### filter_unlabel.sh

**Purpose:** Filters and balances unlabeled data based on prediction confidence thresholds. Operates in two modes controlled by argument.

**Usage:**
```bash
# Mode 1: Collect statistics from all shards
bash local_scripts/svhn/filter_unlabel.sh 1

# Mode 0: Filter and output balanced data
bash local_scripts/svhn/filter_unlabel.sh 0
```

**Mode 1 (Statistics Collection):**
- Reads prediction files from all shards
- Counts samples per class and confidence level
- Outputs preliminary statistics: `prelim_stats_shard_X.json`
- Master job (shard 0) aggregates statistics and calculates per-class thresholds
- Writes `threshold.json` with confidence cutoffs for each class

**Mode 0 (Filtering):**
- Reads `threshold.json` calculated in Mode 1
- Filters samples below confidence threshold
- Balances class distribution (aims for equal samples per class)
- Outputs filtered TFRecords: `filtered_unlabel_shard_X.tfrecord`

**Prerequisites:**
- Mode 1: Completed `predict.sh`, prediction files must exist
- Mode 0: Completed Mode 1, `threshold.json` must exist

**Invokes:** [filter_unlabel.py]() with appropriate flags

**Parallelization:** Both modes can process shards in parallel, but Mode 1 requires master job to aggregate.

**When to use:**
- After prediction, before offline training
- Mode 1 then Mode 0 in sequence
- Re-run both modes if you change filtering parameters

**Sources:** [README.md:34-38]()

---

### run_offline.sh

**Purpose:** Trains a student model using pre-computed and filtered pseudo-labels stored on disk (offline mode). Also performs evaluation.

**Usage:**
```bash
bash local_scripts/svhn/run_offline.sh
```

**What it does:**
1. Calls `main.py --mode=train` pointing to filtered unlabeled data directory
2. Reads pre-stored predictions from TFRecords (no teacher inference needed)
3. Trains student model on labeled data plus filtered pseudo-labeled data
4. Calls `main.py --mode=eval` to evaluate model

**Prerequisites:**
- Completed `predict.sh`
- Completed `filter_unlabel.sh` (both modes)
- Filtered TFRecords must exist

**Invokes:** [main.py]() in train and eval modes

**When to use:**
- For faster training iterations after predictions are computed
- When experimenting with different training hyperparameters
- When teacher model inference is expensive

**Advantages over run.sh:**
- Faster training (no on-the-fly prediction)
- Consistent pseudo-labels across epochs
- Better for hyperparameter tuning

**Sources:** [README.md:40-42]()

---

### reassign.sh

**Purpose:** Uses an improved student model to regenerate higher-quality pseudo-labels on the already-filtered unlabeled dataset, enabling iterative improvement.

**Usage:**
```bash
bash local_scripts/svhn/reassign.sh
```

**What it does:**
- Loads trained student model checkpoint (becomes new teacher)
- Runs prediction on filtered unlabeled data (not original unlabeled data)
- Generates new prediction files with improved pseudo-labels
- Does NOT re-run filtering (uses existing filtered sample selection)

**Prerequisites:**
- Completed training (`run_offline.sh` or `run.sh`)
- Filtered unlabeled data must exist
- Student model checkpoint with better performance

**Invokes:** [predict_label.py]() or [main.py]() in prediction mode

**Parallelization:** Can run predictions in parallel across shards

**When to use:**
- After training a student model that outperforms the teacher
- Before next iteration of student training
- To implement the iterative self-training loop (step 4 in Noisy Student algorithm)

**Typical workflow:**
1. Train student → Evaluate → Student better than teacher?
2. If yes: Run `reassign.sh` to regenerate labels
3. Train new student with reassigned labels → Repeat

**Sources:** [README.md:44-50]()

## ImageNet Scripts

### train.sh

**Purpose:** Trains teacher or student models on ImageNet with configurable architecture sizes and hyperparameters.

**Usage:**
```bash
# Edit script to set: label_data_dir, unlabel_data_dir, model_name, teacher_model_path
bash local_scripts/imagenet/train.sh
```

**Required configuration variables:**
```bash
label_data_dir=       # Path to labeled ImageNet TFRecords
unlabel_data_dir=     # Path to unlabeled ImageNet TFRecords
model_name=           # EfficientNet variant (efficientnet-b0 to efficientnet-b7)
teacher_model_path=   # Path to teacher checkpoint (empty for teacher training)
```

**Base command structure:**
[local_scripts/imagenet/train.sh:25-35]()

**Model-specific configurations:**

| Model | unlabel_ratio | train_ratio | augment_name | randaug_mag |
|-------|---------------|-------------|--------------|-------------|
| B0 | 1 | 2 | (default) | (default) |
| B1 | 3 | 2 | (default) | (default) |
| B2 | 3 | 2 | v1 | 6 |
| B3 | 3 | 2 | v1 | 12 |
| B4 | 3 | 2 | v1 | 15 |
| B5 | 3 | - | v1 | 18 |
| B6 | 3 | - | v1 | 24 |
| B7 | 3 | - | v1 | 27 |

**What it does:**
- Removes existing checkpoint directory
- Calls `main.py --mode=train` with ImageNet-specific settings
- Trains model using TPUEstimator or standard Estimator
- Saves checkpoints to `model_dir`

**Prerequisites:**
- ImageNet data preprocessed into TFRecords
- Teacher checkpoint (for student training)

**Invokes:** [main.py]() in training mode

**When to use:**
- To train initial teacher model (without `teacher_model_path`)
- To train student model (with `teacher_model_path` and unlabeled data)
- Requires configuration editing before execution (not parameterized like SVHN scripts)

**Sources:** [local_scripts/imagenet/train.sh:1-77](), [README.md:56-64]()

---

### eval.sh

**Purpose:** Evaluates a trained ImageNet model on the validation set.

**Usage:**
```bash
# Edit script to set model_dir and other parameters
bash local_scripts/imagenet/eval.sh
```

**What it does:**
- Calls `main.py --mode=eval`
- Loads model checkpoint from `model_dir`
- Runs inference on validation set
- Reports accuracy metrics (top-1, top-5)

**Prerequisites:**
- Trained model checkpoint
- ImageNet validation TFRecords

**Invokes:** [main.py]() in evaluation mode

**When to use:**
- After training to measure model performance
- Periodically during training to track progress
- Before deciding whether to reassign labels

**Sources:** [README.md:62-63]()

---

### predict.sh

**Purpose:** Generates teacher predictions on unlabeled ImageNet data across 128 shards for distributed processing.

**Usage:**
```bash
# Edit script to configure paths and shard count
bash local_scripts/imagenet/predict.sh
```

**What it does:**
- Iterates through shards (default: 0-127)
- For each shard: calls `main.py --mode=predict --shard_id=X`
- Loads teacher model
- Processes unlabeled images in shard
- Outputs prediction files per shard

**Prerequisites:**
- Teacher model checkpoint
- Unlabeled ImageNet TFRecords split into shards

**Invokes:** [main.py]() in prediction mode with shard specification

**Parallelization strategy:**
- Each shard is independent
- Distribute shards across multiple GPUs/TPUs
- For ImageNet scale (millions of images), parallel execution is essential

**Typical shard distribution:**
- 128 total shards
- Can process 8-16 shards per TPU/GPU simultaneously
- Total time depends on number of parallel workers

**When to use:**
- Before filtering unlabeled data
- After training a new teacher model
- Requires substantial compute resources due to ImageNet scale

**Sources:** [README.md:69-70]()

---

### filter_unlabel.sh

**Purpose:** Identical functionality to SVHN version but configured for ImageNet scale. Filters and balances unlabeled data using a two-phase approach.

**Usage:**
```bash
# Phase 1: Collect statistics
bash local_scripts/imagenet/filter_unlabel.sh 1

# Phase 2: Filter and output data
bash local_scripts/imagenet/filter_unlabel.sh 0
```

**Phase 1 (Statistics Collection):**
- Processes all 128 prediction shards
- Aggregates class distribution statistics
- Master job calculates global thresholds for 1000 ImageNet classes
- Writes `threshold.json` with per-class confidence cutoffs

**Phase 2 (Filtering):**
- Applies thresholds from Phase 1
- Filters low-confidence predictions
- Balances class distribution (important for ImageNet's long-tail distribution)
- Outputs filtered TFRecords per shard

**Prerequisites:**
- Phase 1: Completed `predict.sh`, all prediction files present
- Phase 2: Completed Phase 1, `threshold.json` exists

**Invokes:** [filter_unlabel.py]() with ImageNet-specific parameters

**Scale considerations:**
- 128 shards × 1000 classes = complex aggregation
- Phase 1 master job must handle large statistics files
- Phase 2 can be fully parallelized across shards

**When to use:**
- After distributed prediction completes
- Before offline training with filtered data
- Re-run if threshold parameters change

**Sources:** [README.md:72-76]()

---

### run_offline.sh

**Purpose:** Trains ImageNet student model using pre-filtered pseudo-labeled data.

**Usage:**
```bash
# Edit script to configure paths and model settings
bash local_scripts/imagenet/run_offline.sh
```

**What it does:**
- Calls `main.py --mode=train`
- Reads from filtered unlabeled data directory
- Trains on combined labeled + filtered pseudo-labeled data
- Saves checkpoints periodically

**Prerequisites:**
- Completed `filter_unlabel.sh` (both phases)
- Filtered TFRecords available
- Labeled ImageNet data

**Invokes:** [main.py]() in training mode

**When to use:**
- After filtering completes
- For training iterations where predictions are pre-computed
- More efficient than re-computing teacher predictions each epoch

**Typical workflow:**
```
predict.sh → filter_unlabel.sh 1 → filter_unlabel.sh 0 → run_offline.sh → eval.sh
```

**Sources:** [README.md:78-80]()

---

### reassign.sh

**Purpose:** Identical functionality to SVHN version but for ImageNet scale. Regenerates pseudo-labels using improved student model as new teacher.

**Usage:**
```bash
# Edit script to point to new teacher checkpoint
bash local_scripts/imagenet/reassign.sh
```

**What it does:**
- Loads improved student model checkpoint
- Runs prediction on filtered unlabeled data (not original unlabeled data)
- Generates new prediction files with better pseudo-labels
- Distributed across shards for parallel processing

**Prerequisites:**
- Trained student model with improved performance
- Filtered unlabeled data from previous iteration

**Invokes:** [predict_label.py]() or [main.py]() in prediction mode

**Parallelization:** Essential for ImageNet scale; distribute across multiple accelerators

**When to use:**
- After training student that outperforms teacher
- To implement iterative improvement loop
- Before next round of student training

**Iterative workflow:**
```
train.sh → eval.sh → (if improved) → reassign.sh → run_offline.sh → repeat
```

**Sources:** [README.md:83-90]()

## Common Script Patterns

### Main.py Invocation Pattern

All training, evaluation, and prediction scripts follow a common pattern of invoking `main.py` with specific mode flags:

```bash
python main.py \
    --mode={train|eval|predict} \
    --model_name=efficientnet-{b0|b1|...|b7} \
    --use_tpu={True|False} \
    --use_bfloat16={True|False} \
    --model_dir=<checkpoint_directory> \
    --label_data_dir=<labeled_tfrecords> \
    [additional flags...]
```

**Mode-specific flags:**

| Mode | Required Flags | Purpose |
|------|----------------|---------|
| `train` | `label_data_dir`, `model_dir`, `unlabel_data_dir`, `teacher_model_path` | Train student model |
| `eval` | `label_data_dir`, `model_dir` | Evaluate model on validation set |
| `predict` | `model_dir`, `unlabel_data_dir`, `shard_id` | Generate predictions on unlabeled data |

**Sources:** [local_scripts/svhn/run.sh:21-50](), [local_scripts/imagenet/train.sh:25-35]()

---

### Shard-Based Parallelization Pattern

Scripts that process unlabeled data (`predict.sh`, `filter_unlabel.sh`, `reassign.sh`) use shard-based parallelization:

```bash
# Typical loop structure in prediction/filtering scripts
for shard_id in {0..127}; do
    python main.py \
        --mode=predict \
        --shard_id=${shard_id} \
        --num_shards=128 \
        [other flags...]
done
```

**Parallelization strategies:**

1. **Sequential:** Run loop as-is (slow but simple)
2. **Background processes:** Add `&` after command, use `wait` (limited parallelism)
3. **GNU Parallel:** Use `parallel` command for efficient distribution
4. **Multi-machine:** Distribute shard ranges across multiple machines
5. **Job scheduler:** Submit array jobs to cluster scheduler (SLURM, SGE)

**Example modification for parallel execution:**
```bash
# Run 8 shards in parallel on different GPUs
for shard_id in {0..127}; do
    gpu_id=$((shard_id % 8))  # Cycle through GPUs 0-7
    CUDA_VISIBLE_DEVICES=${gpu_id} python main.py \
        --mode=predict \
        --shard_id=${shard_id} \
        --num_shards=128 &
    
    # Limit concurrent jobs
    if (( (shard_id + 1) % 8 == 0 )); then
        wait  # Wait for current batch to complete
    fi
done
wait  # Wait for remaining jobs
```

**Sources:** [README.md:31-32](), [README.md:48-49](), [README.md:69-70]()

---

### Directory Cleanup Pattern

Training scripts typically remove existing checkpoint directories to ensure clean training runs:

```bash
model_dir=./ckpt/exp_1
rm -r ${model_dir}  # Remove existing checkpoints

python main.py --model_dir=${model_dir} ...
```

**Caution:** This pattern deletes existing checkpoints. Modify scripts to preserve checkpoints if needed:
- Remove the `rm -r` line for checkpoint continuation
- Use different `model_dir` values for different experiments
- Backup important checkpoints before running scripts

**Sources:** [local_scripts/svhn/run.sh:17-18](), [local_scripts/imagenet/train.sh:22]()

---

### Configuration Variables Pattern

ImageNet scripts require manual configuration of dataset paths and model settings:

```bash
# Variables that must be set before running
model_dir=./ckpt/imagenet
label_data_dir=           # User must fill in
unlabel_data_dir=         # User must fill in
model_name=               # User must fill in
teacher_model_path=       # User must fill in
```

SVHN scripts have hardcoded paths for simplicity:

```bash
# Pre-configured paths for SVHN
label_data_dir=./data/svhn/proc
model_dir=./ckpt/exp_1
teacher_model_path=ckpt/teacher_ckpt/model.ckpt
```

**Best practice:** Copy and modify scripts for different experiments, using descriptive `model_dir` names:
```bash
model_dir=./ckpt/imagenet_b5_iter2
```

**Sources:** [local_scripts/imagenet/train.sh:17-22](), [local_scripts/svhn/run.sh:17-40]()

## Script Dependency Graph

The following diagram maps shell scripts to the Python modules and files they interact with:

```mermaid
graph TD
    subgraph "Shell_Scripts"
        prepro["prepro.sh"]
        run["run.sh / train.sh"]
        run_off["run_offline.sh"]
        predict["predict.sh"]
        filter["filter_unlabel.sh"]
        reassign["reassign.sh"]
        eval["eval.sh"]
    end
    
    subgraph "Python_Modules"
        main_train["main.py --mode=train"]
        main_eval["main.py --mode=eval"]
        main_pred["main.py --mode=predict"]
        filter_py["filter_unlabel.py"]
        predict_py["predict_label.py"]
    end
    
    subgraph "File_System"
        raw_data["Raw TFRecords<br/>labeled + unlabeled"]
        teacher_ckpt["Teacher Checkpoint<br/>model.ckpt"]
        pred_files["Prediction Files<br/>predictions_shard_*.npy"]
        threshold["threshold.json"]
        filtered["Filtered TFRecords<br/>filtered_unlabel_shard_*.tfrecord"]
        student_ckpt["Student Checkpoint<br/>model.ckpt"]
    end
    
    prepro --> raw_data
    prepro --> teacher_ckpt
    
    run --> main_train
    run --> main_eval
    main_train --> student_ckpt
    
    predict --> main_pred
    main_pred --> pred_files
    
    filter --> filter_py
    filter_py --> threshold
    filter_py --> filtered
    
    run_off --> main_train
    
    reassign --> predict_py
    reassign --> main_pred
    
    eval --> main_eval
    
    raw_data --> main_train
    raw_data --> main_pred
    teacher_ckpt --> main_train
    teacher_ckpt --> main_pred
    pred_files --> filter_py
    threshold --> filter_py
    filtered --> main_train
    student_ckpt --> predict_py
    
    main_eval --> student_ckpt
```

**Sources:** [README.md:1-104](), [local_scripts/svhn/run.sh:1-51](), [local_scripts/imagenet/train.sh:1-77]()

## Quick Reference Table

### SVHN Scripts

| Script | Phase | Prerequisites | Outputs | Parallelizable | Typical Runtime |
|--------|-------|--------------|---------|----------------|-----------------|
| `prepro.sh` | Setup | None | TFRecords, teacher checkpoint | No | 5-10 min |
| `run.sh` | Training (online) | prepro.sh | Student checkpoint | No | 2-4 hours |
| `predict.sh` | Prediction | prepro.sh | Prediction files (128 shards) | Yes | 10-30 min |
| `filter_unlabel.sh 1` | Statistics | predict.sh | prelim_stats, threshold.json | Partial | 1-5 min |
| `filter_unlabel.sh 0` | Filtering | filter 1 | Filtered TFRecords | Yes | 1-5 min |
| `run_offline.sh` | Training (offline) | filter 0 | Student checkpoint | No | 1-3 hours |
| `reassign.sh` | Label update | run_offline.sh | Updated predictions | Yes | 10-30 min |

### ImageNet Scripts

| Script | Phase | Prerequisites | Outputs | Parallelizable | Typical Runtime |
|--------|-------|--------------|---------|----------------|-----------------|
| `train.sh` | Training | ImageNet TFRecords | Teacher/Student checkpoint | No | Days to weeks |
| `eval.sh` | Evaluation | train.sh | Accuracy metrics | No | 1-2 hours |
| `predict.sh` | Prediction | Teacher checkpoint | Prediction files (128 shards) | Yes | Hours (parallel) |
| `filter_unlabel.sh 1` | Statistics | predict.sh | prelim_stats, threshold.json | Partial | 10-30 min |
| `filter_unlabel.sh 0` | Filtering | filter 1 | Filtered TFRecords | Yes | 30-60 min |
| `run_offline.sh` | Training (offline) | filter 0 | Student checkpoint | No | Days |
| `reassign.sh` | Label update | Improved checkpoint | Updated predictions | Yes | Hours (parallel) |

**Notes:**
- Runtimes are approximate and vary based on hardware (CPU/GPU/TPU)
- "Parallelizable" indicates whether multiple instances can run simultaneously on different shards
- "Partial" means master job must aggregate results from parallel workers
- ImageNet runtimes assume TPU infrastructure; GPU training is significantly longer

**Sources:** [README.md:14-90]()

## Configuration Customization Guide

### Modifying Training Hyperparameters

To customize training behavior, edit the script and modify these common flags:

**Learning rate:**
```bash
--final_base_lr=0.0002      # Base learning rate at end of warmup
--lr_decay=cosine           # Learning rate decay schedule
```

**Augmentation:**
```bash
--augment_name=v1           # Augmentation strategy (v1, v2)
--randaug_mag=5            # RandAugment magnitude (0-30)
--randaug_layer=2          # Number of RandAugment operations
```

**Data mixing:**
```bash
--unlabel_ratio=5          # Ratio of unlabeled to labeled samples per batch
--train_ratio=1            # Training time multiplier
```

**Regularization:**
```bash
--weight_decay=1e-4        # L2 weight decay
--teacher_softmax_temp=1   # Temperature for softening teacher predictions
```

**Sources:** [local_scripts/svhn/run.sh:30-40](), [local_scripts/imagenet/train.sh:37-76]()

---

### Modifying Filtering Behavior

Edit `filter_unlabel.sh` or the invoked `filter_unlabel.py` parameters:

**Threshold calculation:**
```bash
--num_image=70000          # Target number of samples per class
--confidence_threshold=0.3  # Minimum confidence to keep sample
```

**Class balancing:**
```bash
--balance_classes=True     # Ensure equal samples per class
--max_class_ratio=2.0     # Max ratio between largest and smallest class
```

**Sources:** [README.md:34-38]()

---

### Enabling TPU Execution

Modify scripts to enable TPU training by changing these flags:

```bash
python main.py \
    --use_tpu=True \                    # Enable TPU
    --use_bfloat16=True \               # Use bfloat16 precision
    --tpu_name=<tpu_name> \            # TPU resource name
    --tpu_zone=<zone> \                # TPU zone
    --gcp_project=<project> \          # GCP project ID
    [other flags...]
```

For multi-host TPU pods, also configure:
```bash
--num_cores=256 \                      # Total TPU cores
--train_batch_size=4096 \             # Batch size scales with cores
```

**Sources:** [local_scripts/svhn/run.sh:23-24](), [local_scripts/imagenet/train.sh:26-27]()

---

### Adding Custom Scripts

To create a new workflow script:

1. **Copy existing script** as template:
   ```bash
   cp local_scripts/svhn/run.sh local_scripts/svhn/my_experiment.sh
   ```

2. **Modify model_dir** to avoid overwriting:
   ```bash
   model_dir=./ckpt/my_experiment
   ```

3. **Adjust hyperparameters** as needed

4. **Update data paths** if using different datasets

5. **Document changes** in script comments

6. **Test on small data** before full run

**Sources:** [local_scripts/svhn/run.sh:1-51]()

## Troubleshooting Common Issues

### Script Fails to Find Python Module

**Error:** `ModuleNotFoundError: No module named 'efficientnet_builder'`

**Solution:** Run scripts from repository root directory:
```bash
cd /path/to/noisystudent
bash local_scripts/svhn/run.sh
```

---

### Permission Denied on Script Execution

**Error:** `bash: permission denied: local_scripts/svhn/run.sh`

**Solution:** Scripts may not be executable. Run with `bash` explicitly:
```bash
bash local_scripts/svhn/run.sh  # Recommended
# OR
chmod +x local_scripts/svhn/run.sh
./local_scripts/svhn/run.sh
```

---

### Checkpoint Directory Already Exists

**Error:** Training fails because checkpoint already exists

**Solution:** Scripts typically remove existing directories. If this is disabled:
```bash
# Manual cleanup
rm -rf ./ckpt/exp_1/

# Or rename existing checkpoint
mv ./ckpt/exp_1/ ./ckpt/exp_1_backup/
```

---

### Out of Memory During Training

**Error:** `ResourceExhaustedError: OOM when allocating tensor`

**Solution:** Reduce batch size in script:
```bash
# In run.sh or train.sh
--train_batch_size=64  # Reduce from default 128
```

---

### Filter Script Cannot Find Predictions

**Error:** `FileNotFoundError: predictions_shard_0_of_128.npy not found`

**Solution:** Ensure `predict.sh` completed successfully and predictions are in expected location. Check script output directory configuration.

**Sources:** General troubleshooting patterns observed across shell scripts

---

# Page: Contributing and License

# Contributing and License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)

</details>



This page documents the contribution guidelines and licensing terms for the Noisy Student Training repository. It covers the requirements for submitting code contributions, the review process, and the legal framework under which the code is distributed and can be used.

For information about setting up the development environment and running experiments, see [Getting Started](#2). For technical details about the codebase architecture, see [Core Components](#6).

---

## Contribution Process Overview

The repository follows Google's standard open-source contribution model, requiring a Contributor License Agreement (CLA) and peer review for all submissions.

### Contribution Workflow

```mermaid
graph TD
    START["Contributor"] --> CLA_CHECK{"CLA Signed?"}
    CLA_CHECK -->|"No"| SIGN_CLA["Sign CLA at<br/>cla.developers.google.com"]
    CLA_CHECK -->|"Yes"| FORK["Fork Repository"]
    SIGN_CLA --> FORK
    
    FORK --> DEVELOP["Make Changes<br/>in Feature Branch"]
    DEVELOP --> TEST["Test Changes<br/>(local validation)"]
    TEST --> PR["Submit Pull Request<br/>via GitHub"]
    
    PR --> REVIEW["Code Review<br/>(project maintainers)"]
    REVIEW --> CHANGES{"Changes<br/>Requested?"}
    CHANGES -->|"Yes"| DEVELOP
    CHANGES -->|"No"| GUIDELINES{"Follows Community<br/>Guidelines?"}
    
    GUIDELINES -->|"No"| REJECT["Request Rejected"]
    GUIDELINES -->|"Yes"| MERGE["Pull Request Merged"]
    
    MERGE --> END["Contribution Complete"]
```

**Sources:** [CONTRIBUTING.md:1-29]()

---

## Contributor License Agreement

All contributions to this project must be accompanied by a Contributor License Agreement (CLA). The CLA is a legal document that establishes the terms under which contributions are accepted.

### CLA Requirements

| Aspect | Details |
|--------|---------|
| **Purpose** | Grants the project permission to use and redistribute contributions |
| **Copyright Retention** | Contributors (or their employers) retain copyright to their contributions |
| **Submission URL** | https://cla.developers.google.com/ |
| **Frequency** | Generally only needs to be submitted once per Google account |
| **Reuse** | A CLA signed for one Google project applies to other Google projects |

The CLA does not transfer copyright ownership. Contributors maintain full ownership of their work while granting the project necessary permissions to incorporate and distribute the contribution as part of the larger codebase.

### CLA Status Verification

Contributors can verify their current CLA status by visiting the CLA portal at https://cla.developers.google.com/. This is particularly useful for contributors who have previously signed CLAs for other Google open-source projects.

**Sources:** [CONTRIBUTING.md:6-16]()

---

## Code Review Process

All submissions, including those from project maintainers, require peer review before being merged into the repository.

### Review Mechanism

```mermaid
graph LR
    subgraph "Submission Phase"
        CONTRIBUTOR["Contributor<br/>(Individual/Organization)"] --> PR_SUBMIT["Pull Request<br/>Submitted on GitHub"]
    end
    
    subgraph "Review Phase"
        PR_SUBMIT --> REVIEWER["Project Maintainers<br/>(Code Reviewers)"]
        REVIEWER --> FEEDBACK["Review Feedback"]
        FEEDBACK --> ITERATE{"Requires<br/>Changes?"}
    end
    
    subgraph "Resolution Phase"
        ITERATE -->|"Yes"| REVISIONS["Contributor<br/>Makes Revisions"]
        REVISIONS --> REVIEWER
        ITERATE -->|"No"| APPROVAL["Pull Request<br/>Approved"]
        APPROVAL --> MERGE["Merged into<br/>Main Branch"]
    end
```

### GitHub Pull Request Requirements

The repository uses GitHub's pull request system for code review. Contributors should:

1. **Create a fork** of the repository under their GitHub account
2. **Make changes** in a feature branch, not directly on the main branch
3. **Submit a pull request** from the feature branch to the main repository
4. **Respond to review feedback** by updating the pull request with additional commits
5. **Wait for approval** from project maintainers before the pull request is merged

For detailed information on using GitHub pull requests, contributors can consult the [GitHub Help documentation on pull requests](https://help.github.com/articles/about-pull-requests/).

**Sources:** [CONTRIBUTING.md:18-23]()

---

## Community Guidelines

This project adheres to [Google's Open Source Community Guidelines](https://opensource.google.com/conduct/), which establish standards for respectful and productive collaboration.

### Key Principles

The community guidelines emphasize:

- **Respectful communication** in all project interactions
- **Constructive feedback** during code reviews and discussions
- **Inclusive environment** welcoming contributors of all backgrounds and experience levels
- **Professional conduct** in issue tracking, pull requests, and other project forums

Violations of the community guidelines may result in contribution rejection or removal of access to project resources.

**Sources:** [CONTRIBUTING.md:26-28]()

---

## License Information

The repository is distributed under the Apache License, Version 2.0. This is a permissive open-source license that allows for broad usage while providing legal protections for both contributors and users.

### License Overview

| License Aspect | Details |
|----------------|---------|
| **License Type** | Apache License, Version 2.0 |
| **Effective Date** | January 2004 |
| **License URL** | http://www.apache.org/licenses/ |
| **Full Text Location** | [LICENSE:1-203]() in repository root |

### License Structure

```mermaid
graph TD
    LICENSE["Apache License 2.0"] --> DEFINITIONS["Section 1: Definitions<br/>(License, Licensor, Work,<br/>Contribution, Contributor)"]
    LICENSE --> COPYRIGHT["Section 2: Copyright License<br/>(Reproduce, Distribute,<br/>Derivative Works)"]
    LICENSE --> PATENT["Section 3: Patent License<br/>(Make, Use, Sell, Import)"]
    LICENSE --> REDISTRIBUTION["Section 4: Redistribution<br/>(Requirements for Distribution)"]
    LICENSE --> SUBMISSION["Section 5: Contribution Submission<br/>(Terms for Contributors)"]
    LICENSE --> TRADEMARKS["Section 6: Trademarks<br/>(No Trademark Rights)"]
    LICENSE --> WARRANTY["Section 7: Warranty Disclaimer<br/>(AS IS Basis)"]
    LICENSE --> LIABILITY["Section 8: Limitation of Liability<br/>(Damage Limitations)"]
    LICENSE --> ACCEPTING["Section 9: Additional Liability<br/>(Optional Obligations)"]
```

**Sources:** [LICENSE:1-177]()

---

## Copyright and Patent Grants

The Apache License 2.0 provides two primary grants to users and contributors.

### Copyright License Grant

Under [LICENSE:67-72](), contributors grant users:

- **Perpetual, worldwide license** to reproduce the work
- **Non-exclusive, no-charge, royalty-free** terms
- **Irrevocable** rights (cannot be taken back)
- **Rights to prepare derivative works** based on the original
- **Rights to publicly display and perform** the work
- **Rights to sublicense and distribute** in source or object form

### Patent License Grant

Under [LICENSE:74-88](), contributors grant users:

- **Patent license** for claims necessarily infringed by their contributions
- **Termination clause** if users initiate patent litigation against the work
- **Protection** for users implementing the work as documented

This dual-grant structure ensures that both copyright and patent rights are addressed, providing comprehensive legal clarity for users of the codebase.

**Sources:** [LICENSE:67-88]()

---

## Redistribution Requirements

Users redistributing the work or derivative works must comply with specific requirements outlined in [LICENSE:90-129]().

### Redistribution Checklist

```mermaid
graph TD
    REDISTRIBUTE["Redistributing Work<br/>or Derivative Works"] --> LICENSE_COPY["Include Copy of<br/>Apache License 2.0"]
    REDISTRIBUTE --> MODIFIED["Mark Modified Files<br/>with Change Notices"]
    REDISTRIBUTE --> NOTICES["Retain Copyright,<br/>Patent, Trademark Notices"]
    REDISTRIBUTE --> NOTICE_FILE{"Work Includes<br/>NOTICE File?"}
    
    NOTICE_FILE -->|"Yes"| INCLUDE_NOTICE["Include Readable Copy<br/>of NOTICE Attributions"]
    NOTICE_FILE -->|"No"| OPTIONAL["Optional: Add Own<br/>Copyright Statement"]
    
    INCLUDE_NOTICE --> PLACEMENT["Place in NOTICE File,<br/>Source Documentation,<br/>or Generated Display"]
    PLACEMENT --> OPTIONAL
    
    OPTIONAL --> COMPLIANCE["Complies with<br/>Redistribution Terms"]
```

### Required Actions

When redistributing the code or modified versions:

1. **Provide the license**: Recipients must receive a copy of the Apache License 2.0
2. **Mark modifications**: Modified files must carry prominent notices indicating changes
3. **Preserve attribution**: All copyright, patent, trademark, and attribution notices from the source must be retained
4. **Include NOTICE file**: If present, the NOTICE file attributions must be included in derivative works

### Optional Actions

Contributors may optionally:

- Add their own copyright statements to modifications
- Provide additional or different license terms for their modifications
- Offer warranty, support, or indemnity (at their own responsibility)

**Sources:** [LICENSE:90-129]()

---

## Contribution Submission Terms

The license explicitly addresses how contributions are handled when submitted to the project.

### Default Submission Terms

Under [LICENSE:131-137](), any contribution intentionally submitted for inclusion in the work is automatically subject to the Apache License 2.0 terms, unless the contributor explicitly states otherwise. This means:

- **No separate agreement needed** for most contributions after CLA is signed
- **Consistent licensing** across all contributions
- **Clear legal status** for contributed code

### Superseding Agreements

The section notes that separate license agreements between contributors and the project maintainers (Licensor) take precedence over these default terms if such agreements exist.

**Sources:** [LICENSE:131-137]()

---

## Warranty and Liability Disclaimers

The Apache License 2.0 includes important disclaimers that protect both contributors and users.

### Warranty Disclaimer

```mermaid
graph LR
    WORK["Work Provided<br/>(Software Code)"] --> BASIS["AS IS Basis"]
    BASIS --> NO_WARRANTIES["No Warranties<br/>or Conditions"]
    
    NO_WARRANTIES --> EXPRESS["No Express<br/>Warranties"]
    NO_WARRANTIES --> IMPLIED["No Implied<br/>Warranties"]
    
    IMPLIED --> TITLE["No Warranty<br/>of Title"]
    IMPLIED --> NON_INFRINGEMENT["No Warranty of<br/>Non-Infringement"]
    IMPLIED --> MERCHANTABILITY["No Warranty of<br/>Merchantability"]
    IMPLIED --> FITNESS["No Warranty of<br/>Fitness for Purpose"]
    
    BASIS --> RESPONSIBILITY["User Responsible for<br/>Determining Appropriateness"]
```

Under [LICENSE:144-152](), the work is provided "AS IS" with:

- **No warranties of any kind** (express or implied)
- **No guarantee of title** (ownership clarity)
- **No guarantee of non-infringement** (patent/copyright issues)
- **No guarantee of merchantability** (fitness for sale)
- **No guarantee of fitness** for any particular purpose

Users are **solely responsible** for determining whether the work is appropriate for their use case and assume all risks associated with using or redistributing it.

### Liability Limitation

Under [LICENSE:154-164](), contributors cannot be held liable for:

- **Direct, indirect, special, or incidental damages**
- **Consequential damages** of any kind
- **Loss of goodwill, work stoppage, or computer failure**
- **Any commercial damages or losses**

This protection applies even if the contributor has been advised that such damages are possible. The limitation applies under all legal theories (tort, contract, or otherwise), except in cases of deliberate and grossly negligent acts or as required by applicable law.

**Sources:** [LICENSE:144-164]()

---

## Trademark Restrictions

The Apache License 2.0 explicitly does **not** grant permission to use trade names, trademarks, service marks, or product names of the licensor, except for reasonable and customary use in describing the origin of the work.

This means users can:

- **State the origin** of the code (e.g., "Based on Noisy Student Training from Google Research")
- **Reproduce the NOTICE file** content as required

But users cannot:

- **Use Google trademarks** for their own products or services
- **Imply endorsement** by Google or the original authors
- **Use project names** as their own product names without permission

**Sources:** [LICENSE:139-142]()

---

## Summary Table: Key Legal Terms

| Term | Definition | Implication |
|------|------------|-------------|
| **License** | Apache License 2.0 terms ([LICENSE:10-11]()) | Governs all use, reproduction, and distribution |
| **Licensor** | Copyright owner granting the license ([LICENSE:13-14]()) | Google Research (for this repository) |
| **Work** | Software made available under the license ([LICENSE:36-39]()) | The Noisy Student Training codebase |
| **Contribution** | Authorship submitted for inclusion ([LICENSE:49-61]()) | Pull requests, bug fixes, enhancements |
| **Contributor** | Entity making contributions ([LICENSE:63-65]()) | Individuals or organizations with merged PRs |
| **Source Form** | Preferred form for modifications ([LICENSE:27-29]()) | Python source code, shell scripts |
| **Object Form** | Compiled or transformed form ([LICENSE:31-34]()) | Bytecode, Docker images, model checkpoints |
| **Derivative Works** | Works based on the original ([LICENSE:41-47]()) | Modified versions, extended implementations |

**Sources:** [LICENSE:8-65]()

---

## Practical Implications for Users

### For Users of the Code

Users who want to utilize the Noisy Student Training codebase can:

- **Download and use** the code for any purpose (commercial or non-commercial)
- **Modify the code** to suit their specific needs
- **Create derivative works** based on the implementation
- **Redistribute** original or modified versions, subject to redistribution requirements

Users must:

- **Include the Apache License 2.0** with any distributions
- **Retain all copyright and attribution notices**
- **Mark modified files** with change notices
- **Accept the code "AS IS"** without warranty

### For Contributors

Contributors who want to improve the codebase must:

- **Sign the CLA** at https://cla.developers.google.com/
- **Submit pull requests** via GitHub for review
- **Follow community guidelines** during all interactions
- **Accept Apache License 2.0 terms** for their contributions

Contributors retain:

- **Copyright to their contributions**
- **Ability to use their code** in other projects
- **Credit** through Git commit history and attribution notices

**Sources:** [CONTRIBUTING.md:1-29](), [LICENSE:67-137]()

---

## Contact and Resources

For questions or issues related to contributions or licensing:

- **CLA Issues**: Visit https://cla.developers.google.com/
- **Pull Request Help**: See [GitHub Help](https://help.github.com/articles/about-pull-requests/)
- **Community Guidelines**: Review [Google's Open Source Community Guidelines](https://opensource.google.com/conduct/)
- **License Text**: Full text available in [LICENSE:1-203]()

**Sources:** [CONTRIBUTING.md:1-29]()