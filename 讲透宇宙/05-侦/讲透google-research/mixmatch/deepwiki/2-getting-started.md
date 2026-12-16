<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/mixmatch · page 2 Getting Started · fetched 2026-11-24 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This document covers the installation, configuration, and basic setup required to run MixMatch experiments. It provides step-by-step instructions for preparing the environment, downloading datasets, and executing your first semi-supervised learning experiment.

For detailed information about the core framework components, see [Core Framework](#3). For specific algorithm implementations, see [Semi-Supervised Learning Algorithms](#4). For advanced experiment configuration and reproducing published results, see [Experiment Management](#8).

## Prerequisites and Dependencies

The MixMatch framework requires specific system dependencies and Python packages to function correctly. The system is built on TensorFlow 1.14.0 and requires GPU support for practical training times.

### System Requirements

| Component | Requirement |
|-----------|------------|
| Python | 3.6+ |
| CUDA | Compatible with TensorFlow 1.14.0 |
| GPU Memory | Minimum 4GB recommended |
| Storage | 5-10GB for datasets |

### Python Dependencies

The core dependencies are specified in [requirements.txt:1-7]() and include:

| Package | Version | Purpose |
|---------|---------|---------|
| `tensorflow-gpu` | 1.14.0 | Core ML framework |
| `numpy` | Latest | Numerical computations |
| `absl-py` | Latest | Command-line flag parsing |
| `easydict` | Latest | Configuration management |
| `tqdm` | Latest | Progress bars |
| `cython` | Latest | Performance optimizations |

**Setup Workflow**

```mermaid
flowchart TD
    A["System Dependencies"] --> B["create_datasets.py"]
    A --> C["Python Virtual Environment"]
    C --> D["pip install requirements.txt"]
    D --> E["Export ML_DATA Environment Variable"]
    E --> B
    B --> F["create_split.py Scripts"]
    F --> G["Semi-supervised Dataset Splits"]
    G --> H["Ready for Training"]
    H --> I["mixmatch.py Execution"]
    
    B --> J["TFRecord Files"]
    J --> K["cifar10-train.tfrecord"]
    J --> L["svhn-train.tfrecord"] 
    J --> M["stl10-train.tfrecord"]
    
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#9f9,stroke:#333,stroke-width:2px
```

Sources: [README.md:11-18](), [requirements.txt:1-7]()

## Installation Process

### Step 1: Install System Dependencies

Install the required system packages using the package manager:

```bash
sudo apt install python3-dev python3-virtualenv python3-tk imagemagick
```

The `python3-tk` package is required for matplotlib plotting, while `imagemagick` handles image processing operations used in data augmentation.

### Step 2: Create Python Environment

Set up an isolated Python environment to avoid dependency conflicts:

```bash
virtualenv -p python3 --system-site-packages env3
. env3/bin/activate
```

The `--system-site-packages` flag allows access to system-wide Python packages while maintaining isolation for project-specific dependencies.

### Step 3: Install Python Dependencies

Install the required Python packages:

```bash
pip install -r requirements.txt
```

This installs TensorFlow GPU 1.14.0 and all supporting libraries as specified in [requirements.txt:1-7]().

Sources: [README.md:11-18]()

## Dataset Preparation

The MixMatch framework requires datasets to be converted to TensorFlow's TFRecord format and split into semi-supervised configurations. The `ML_DATA` environment variable must point to the dataset storage location.

### Environment Configuration

```bash
export ML_DATA="path to where you want the datasets saved"
export PYTHONPATH=$PYTHONPATH:.
```

The `PYTHONPATH` modification ensures Python can import the `libml` modules from the project root.

### Dataset Download and Conversion

**Dataset Creation Process**

```mermaid
flowchart LR
    A["create_datasets.py"] --> B["Download Raw Data"]
    B --> C["CIFAR-10 Dataset"]
    B --> D["SVHN Dataset"] 
    B --> E["STL-10 Dataset"]
    C --> F["cifar10-train.tfrecord"]
    D --> G["svhn-train.tfrecord"]
    D --> H["svhn-extra.tfrecord"]
    E --> I["stl10-train.tfrecord"]
    E --> J["stl10-unlabeled.tfrecord"]
    
    F --> K["create_split.py"]
    G --> K
    H --> K
    I --> K
    J --> K
    
    K --> L["SSL Directory Structure"]
    L --> M["$ML_DATA/SSL/cifar10"]
    L --> N["$ML_DATA/SSL/svhn"]
    L --> O["$ML_DATA/SSL/stl10"]
```

Sources: [README.md:20-26](), [README.md:29-40]()

Execute the dataset creation script:

```bash
CUDA_VISIBLE_DEVICES= ./scripts/create_datasets.py
cp $ML_DATA/svhn-test.tfrecord $ML_DATA/svhn_noextra-test.tfrecord
```

The `CUDA_VISIBLE_DEVICES=` prefix disables GPU usage for dataset creation, which runs faster on CPU.

### Semi-supervised Dataset Splits

Create semi-supervised splits with different labeled sample sizes:

```bash
for seed in 1 2 3 4 5; do
    for size in 250 500 1000 2000 4000; do
        CUDA_VISIBLE_DEVICES= scripts/create_split.py --seed=$seed --size=$size $ML_DATA/SSL/svhn $ML_DATA/svhn-train.tfrecord $ML_DATA/svhn-extra.tfrecord &
        CUDA_VISIBLE_DEVICES= scripts/create_split.py --seed=$seed --size=$size $ML_DATA/SSL/svhn_noextra $ML_DATA/svhn-train.tfrecord &
        CUDA_VISIBLE_DEVICES= scripts/create_split.py --seed=$seed --size=$size $ML_DATA/SSL/cifar10 $ML_DATA/cifar10-train.tfrecord &
    done
    CUDA_VISIBLE_DEVICES= scripts/create_split.py --seed=$seed --size=10000 $ML_DATA/SSL/cifar100 $ML_DATA/cifar100-train.tfrecord &
    CUDA_VISIBLE_DEVICES= scripts/create_split.py --seed=$seed --size=1000 $ML_DATA/SSL/stl10 $ML_DATA/stl10-train.tfrecord $ML_DATA/stl10-unlabeled.tfrecord &
    wait
done
```

This creates multiple random splits for statistical evaluation, using the `create_split.py` script with different seed values and labeled sample sizes.

Sources: [README.md:29-40]()

## Basic Usage and Verification

### First Training Run

Execute a basic MixMatch training run to verify the setup:

```bash
CUDA_VISIBLE_DEVICES=0 python mixmatch.py --filters=32 --dataset=cifar10.3@250-5000 --w_match=75 --beta=0.75
```

**Basic Training Flow**

```mermaid
flowchart TD
    A["mixmatch.py"] --> B["ArgumentParser Configuration"]
    B --> C["Dataset Loading"]
    C --> D["libml.data_pair.DATASETS"]
    D --> E["Model Architecture Selection"]
    E --> F["libml.models MultiModel"]
    F --> G["Training Loop"]
    G --> H["libml.train ClassifySemi"]
    H --> I["TensorBoard Logging"]
    H --> J["Checkpoint Saving"]
    I --> K["experiments/ Directory"]
    J --> K
    
    C --> L["cifar10.3@250-5000"]
    L --> M["250 Labeled Samples"]
    L --> N["5000 Validation Samples"] 
    L --> O["Seed 3 Shuffle"]
```

Sources: [README.md:75-81](), [README.md:88-107]()

### Dataset Naming Convention

The dataset names follow the pattern `{dataset}.{seed}@{labeled_size}-{validation_size}`:

| Component | Example | Description |
|-----------|---------|-------------|
| `dataset` | `cifar10` | Dataset name |
| `seed` | `3` | Random seed for shuffling |
| `labeled_size` | `250` | Number of labeled samples |
| `validation_size` | `5000` | Number of validation samples |

Valid configurations are defined in [README.md:88-107]() for `cifar10`, `svhn`, `svhn_noextra`, `cifar100`, and `stl10` datasets.

### Training Progress Monitoring

Monitor training progress using TensorBoard:

```bash
tensorboard.sh --port 6007 --logdir experiments/
```

The training creates logs in the `experiments/` directory by default, organized by dataset and hyperparameter configuration.

### Accuracy Extraction

Extract final model accuracy using the provided script:

```bash
./scripts/extract_accuracy.py experiments/compare/cifar10.3@250-5000/MixMatch_archresnet_batch64_beta0.75_ema0.999_filters32_lr0.002_nclass10_repeat4_scales3_w_match75.0_wd0.02
```

This creates a `stats/accuracy.json` file containing the median accuracy of the last 20 checkpoints, which is the evaluation method used in the published paper.

Sources: [README.md:110-128]()

## Verification and Next Steps

### Successful Setup Indicators

- The `mixmatch.py` script starts without import errors
- Dataset files are created in `$ML_DATA` directory
- TensorBoard shows loss curves decreasing
- GPU utilization is visible during training

### Common Issues and Solutions

| Issue | Solution |
|-------|----------|
| Import errors | Verify `PYTHONPATH=$PYTHONPATH:.` is set |
| CUDA errors | Check TensorFlow-GPU and CUDA compatibility |
| Dataset not found | Verify `ML_DATA` environment variable |
| Out of memory | Reduce batch size or model filters |

### Next Steps

After successful setup:

1. **Explore Algorithms**: Try different semi-supervised methods like `mean_teacher.py`, `ict.py`, or `pi_model.py`
2. **Experiment Configuration**: Review `runs/*.sh` scripts for reproducing paper results
3. **Model Architectures**: Experiment with different architectures using the `--arch` flag
4. **Hyperparameter Tuning**: Adjust learning rates, regularization weights, and augmentation parameters

For detailed algorithm documentation, see [Semi-Supervised Learning Algorithms](#4). For reproducing published results, see [Experiment Management](#8).

Sources: [README.md:130-133]()

---

