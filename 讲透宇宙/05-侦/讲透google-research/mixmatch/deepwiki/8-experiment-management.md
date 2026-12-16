<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/mixmatch · page 8 Experiment Management · fetched 2026-11-24 -->

# Experiment Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [fully_supervised/runs/all.sh](fully_supervised/runs/all.sh)

</details>



This document covers the experiment management system for the MixMatch repository, including environment setup, dataset preparation, running experiments, monitoring training progress, and reproducing published results. For information about the core semi-supervised learning algorithms themselves, see [Semi-Supervised Learning Algorithms](#4). For details about the training framework infrastructure, see [Training Framework](#3.3).

## Purpose and Scope

The experiment management system provides a comprehensive framework for:
- Setting up the required environment and datasets
- Running reproducible experiments with standardized configurations
- Monitoring training progress and extracting results
- Reproducing the exact results published in research papers
- Managing semi-supervised data splits and privacy-aware experiments

## Environment Configuration

### Required Environment Variables

The experiment system relies on two critical environment variables that must be set before running any experiments:

| Variable | Purpose | Example |
|----------|---------|---------|
| `ML_DATA` | Root directory for all datasets | `/path/to/datasets` |
| `PYTHONPATH` | Include project root in Python path | `$PYTHONPATH:.` |

Sources: [README.md:9](), [README.md:69-73]()

### Dependency Management

The system uses a `requirements.txt` file to manage Python dependencies and requires specific system packages for image processing and GPU support.

```bash
# System dependencies
sudo apt install python3-dev python3-virtualenv python3-tk imagemagick

# Python environment setup
virtualenv -p python3 --system-site-packages env3
. env3/bin/activate
pip install -r requirements.txt
```

Sources: [README.md:11-18]()

## Dataset Preparation System

### Dataset Creation Workflow

```mermaid
flowchart TD
    A["ML_DATA Environment Variable"] --> B["scripts/create_datasets.py"]
    B --> C["Raw TFRecord Download"]
    C --> D["scripts/create_split.py"]
    D --> E["Semi-supervised Splits"]
    
    subgraph "Dataset Types"
        F["Standard Datasets<br/>(CIFAR-10, SVHN, STL-10)"]
        G["Privacy Datasets<br/>(SVHN variants)"]
    end
    
    E --> F
    E --> G
    
    subgraph "Split Configurations"
        H["Label Sizes<br/>(250, 500, 1000, 2000, 4000)"]
        I["Validation Sizes<br/>(1, 5000, 500 for STL-10)"]
        J["Random Seeds<br/>(1, 2, 3, 4, 5)"]
    end
    
    F --> H
    F --> I  
    F --> J
    
    K["$ML_DATA/SSL/ Directory Structure"]
    H --> K
    I --> K
    J --> K
```

Sources: [README.md:20-40](), [README.md:42-62]()

### Dataset Naming Convention

The system uses a standardized dataset naming convention: `{dataset}.{seed}@{labeled_size}-{validation_size}`

**Examples:**
- `cifar10.3@250-5000` - CIFAR-10 with seed 3, 250 labeled samples, 5000 validation samples
- `svhn.1@1000-1` - SVHN with seed 1, 1000 labeled samples, 1 validation sample
- `stl10.2@1000-500` - STL-10 with seed 2, 1000 labeled samples, 500 validation samples

Sources: [README.md:77-81](), [README.md:88-107]()

## Experiment Execution System

### Command Structure and Flags

```mermaid
flowchart LR
    A["CUDA_VISIBLE_DEVICES"] --> B["python mixmatch.py"]
    B --> C["Core Flags"]
    B --> D["Architecture Flags"] 
    B --> E["Training Flags"]
    B --> F["Dataset Flags"]
    
    subgraph "Core Configuration"
        C --> G["--train_dir<br/>experiments/"]
        C --> H["--dataset<br/>cifar10.3@250-5000"]
    end
    
    subgraph "Model Architecture"
        D --> I["--filters<br/>32, 135"]
        D --> J["--arch<br/>resnet (default)"]
    end
    
    subgraph "Training Parameters"
        E --> K["--w_match<br/>75"]
        E --> L["--beta<br/>0.75"]
        E --> M["--lr<br/>0.002"]
        E --> N["--wd<br/>0.02"]
    end
    
    subgraph "Output Management"
        F --> O["experiments/ Directory"]
        F --> P["TensorBoard Logs"]
        F --> Q["Model Checkpoints"]
    end
```

Sources: [README.md:77-81]()

### Example Experiment Commands

**Basic MixMatch Training:**
```bash
CUDA_VISIBLE_DEVICES=0 python mixmatch.py --filters=32 --dataset=cifar10.3@250-5000 --w_match=75 --beta=0.75
```

**Fully Supervised Baselines:**
```bash
python fully_supervised/fs_baseline.py --train_dir experiments/fs --dataset=cifar10-1 --wd=0.02 --smoothing=0.001
python fully_supervised/fs_mixup.py --train_dir experiments/fs --dataset=cifar10-1 --filters=135
```

Sources: [README.md:77-81](), [fully_supervised/runs/all.sh:18-33]()

## Monitoring and Evaluation

### Training Progress Monitoring

The system integrates with TensorBoard for real-time monitoring of training metrics:

```bash
tensorboard.sh --port 6007 --logdir experiments/
```

The default training directory `experiments/` contains structured subdirectories for each experiment configuration.

Sources: [README.md:110-117]()

### Accuracy Extraction System

```mermaid
flowchart TD
    A["Training Completion"] --> B["scripts/extract_accuracy.py"]
    B --> C["Last 20 Checkpoints"]
    C --> D["Median Accuracy Calculation"]
    D --> E["stats/accuracy.json"]
    
    subgraph "Accuracy Extraction Process"
        F["Model Directory Path"]
        G["Experiment Configuration<br/>(archresnet_batch64_beta0.75...)"]
        H["JSON Output Format"]
    end
    
    B --> F
    F --> G
    G --> H
    H --> E
```

**Example Usage:**
```bash
./scripts/extract_accuracy.py experiments/compare/cifar10.3@250-5000/MixMatch_archresnet_batch64_beta0.75_ema0.999_filters32_lr0.002_nclass10_repeat4_scales3_w_match75.0_wd0.02
```

This creates a `stats/accuracy.json` file containing the median accuracy of the last 20 checkpoints, following the evaluation methodology used in the paper.

Sources: [README.md:119-128]()

## Reproducible Research System

### Run Scripts Architecture  

The repository includes a comprehensive set of shell scripts in the `runs/` directory that contain the exact hyperparameters and commands needed to reproduce published results:

| Script Category | Purpose | Location |
|----------------|---------|----------|
| Main SSL Algorithms | MixMatch, Mean Teacher, ICT, Pi Model | `runs/*.sh` |
| Fully Supervised Baselines | Standard and Mixup baselines | `fully_supervised/runs/*.sh` |
| Privacy Extensions | Privacy-preserving experiments | `privacy/runs/*.sh` |
| Ablation Studies | Component analysis experiments | Various `runs/` subdirectories |

**Example Run Script Structure:**
```bash
# Fully supervised baselines (from fully_supervised/runs/all.sh)
python fully_supervised/fs_baseline.py --train_dir experiments/fs --dataset=cifar10-1 --wd=0.02 --smoothing=0.001
python fully_supervised/fs_mixup.py --train_dir experiments/fs --dataset=cifar10-1 --filters=135
```

Sources: [README.md:130-132](), [fully_supervised/runs/all.sh:17-33]()

### Paper Results Reproduction

The system provides exact reproducibility through:

1. **Standardized Hyperparameters**: All run scripts contain the precise parameter values used in published experiments
2. **Deterministic Data Splits**: Fixed random seeds (1-5) ensure consistent train/validation splits
3. **Consistent Evaluation**: The `extract_accuracy.py` script implements the same median-of-last-20-checkpoints evaluation used in papers
4. **Environment Reproducibility**: Locked dependency versions and environment setup instructions

Sources: [README.md:130-132]()

## Privacy-Aware Experiment Extensions

### Privacy Dataset Management

The system includes specialized dataset creation for privacy experiments with custom labeled set sizes:

```bash
# Privacy dataset creation
CUDA_VISIBLE_DEVICES= ./privacy/scripts/create_datasets.py

# Specialized split sizes for privacy analysis
for size in 27 38 77 156 355 671 867; do
    CUDA_VISIBLE_DEVICES= ./privacy/scripts/create_split.py --size=$size $ML_DATA/SSL/svhn500 $ML_DATA/svhn500-train.tfrecord &
done
```

**Privacy Dataset Variants:**
- `svhn500` - Limited to 500 total samples
- `svhn300` - Limited to 300 total samples  
- `svhn200` - Limited to 200 total samples
- `svhn200s150` - 200 samples with 150 seed configuration

Sources: [README.md:42-62]()

### Integration with Main Framework

Privacy experiments utilize the same core infrastructure (training framework, model architectures, evaluation system) while providing specialized data splits and run configurations optimized for privacy-preserving scenarios.

Sources: [README.md:42-62]()

---

