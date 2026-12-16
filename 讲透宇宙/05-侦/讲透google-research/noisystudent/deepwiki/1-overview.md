<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/noisystudent · page 1 Overview · fetched 2026-11-24 -->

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

