<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/distilling-step-by-step · page 2 Installation and Setup · fetched 2026-11-24 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [datasets.zip](datasets.zip)

</details>



This page provides comprehensive instructions for setting up the Distilling Step-by-Step system environment, installing dependencies, and preparing datasets required for training and evaluation. This covers the prerequisites for running any experiments or training procedures in the system.

For information about running specific training modes after setup, see [Usage Guide](#5). For details about the system architecture and components, see [System Architecture](#4).

## System Requirements

The Distilling Step-by-Step system requires a Python environment with GPU support for efficient training of T5 models. The system has been tested with the following specifications:

| Component | Requirement |
|-----------|-------------|
| Python | 3.10.6 |
| CUDA Toolkit | 11.3 |
| PyTorch | 1.12.1 |
| GPU Memory | Recommended 8GB+ for base models |
| Disk Space | ~2GB for datasets and dependencies |

## Environment Setup

The system uses Conda for environment management to ensure reproducible installations across different systems.

### Installation Flow

```mermaid
flowchart TD
    A["Create conda environment<br/>python=3.10.6"] --> B["Activate distill environment"]
    B --> C["Install PyTorch 1.12.1<br/>with CUDA 11.3"]
    C --> D["Install transformers v4.24.0<br/>from HuggingFace"]
    D --> E["Install additional packages<br/>datasets, sentencepiece, etc."]
    E --> F["Extract datasets.zip<br/>to datasets/ directory"]
    F --> G["Verify installation<br/>run.py --help"]
    
    subgraph "Key Files Created"
        H["datasets/"]
        I["conda environment"]
        J["run.py executable"]
    end
    
    F --> H
    B --> I
    G --> J
```

### Conda Environment Creation

Create and activate the conda environment:

```bash
conda create --name distill python=3.10.6 -y
conda activate distill
```

The environment name `distill` corresponds to the project's distillation focus and should be activated before running any system components.

Sources: [README.md:6-9]()

### Core Dependencies Installation

Install PyTorch with CUDA support and essential packages:

```bash
conda install -y pytorch==1.12.1 torchvision==0.13.1 torchaudio==0.12.1 cudatoolkit=11.3 -c pytorch
pip install git+https://github.com/huggingface/transformers@v4.24.0 datasets sentencepiece protobuf==3.20.* tensorboardX
```

### Dependency Architecture

```mermaid
graph TB
    subgraph "Core ML Framework"
        PYTORCH["pytorch==1.12.1"]
        CUDA["cudatoolkit=11.3"]
        TORCH_VISION["torchvision==0.13.1"]
        TORCH_AUDIO["torchaudio==0.12.1"]
    end
    
    subgraph "Transformer Infrastructure"
        HF_TRANSFORMERS["transformers@v4.24.0<br/>(HuggingFace)"]
        DATASETS["datasets package"]
        SENTENCE_PIECE["sentencepiece"]
    end
    
    subgraph "Supporting Libraries"
        PROTOBUF["protobuf==3.20.*"]
        TENSORBOARD["tensorboardX"]
    end
    
    subgraph "System Components"
        RUN_PY["run.py"]
        TRAIN_UTILS["train_utils.py"]
        MODEL_UTILS["model_utils.py"]
        DATA_UTILS["data_utils.py"]
    end
    
    PYTORCH --> RUN_PY
    CUDA --> PYTORCH
    HF_TRANSFORMERS --> TRAIN_UTILS
    HF_TRANSFORMERS --> MODEL_UTILS
    DATASETS --> DATA_UTILS
    SENTENCE_PIECE --> HF_TRANSFORMERS
    PROTOBUF --> HF_TRANSFORMERS
    TENSORBOARD --> TRAIN_UTILS
```

The specific version of `transformers@v4.24.0` is required as the system's multi-task components in `model_utils.py` and `train_utils.py` depend on specific HuggingFace APIs that may have changed in later versions.

Sources: [README.md:10-12]()

## Dataset Preparation

The system requires pre-processed datasets that are distributed in the `datasets.zip` archive. Extract the datasets to the expected directory structure:

```bash
unzip datasets.zip
```

This creates a `datasets/` directory containing the processed datasets required by the data loaders in `data_utils.py`.

### Dataset Directory Structure

After extraction, the directory structure should contain:

```mermaid
graph TD
    ROOT["Project Root"]
    ROOT --> DATASETS_DIR["datasets/"]
    ROOT --> RUN_PY["run.py"]
    ROOT --> DATA_UTILS["data_utils.py"]
    
    DATASETS_DIR --> ESNLI["esnli/"]
    DATASETS_DIR --> ANLI1["anli1/"]
    DATASETS_DIR --> CQA["cqa/"]
    DATASETS_DIR --> SVAMP["svamp/"]
    
    subgraph "Dataset Loaders"
        ESNLI_LOADER["ESNLIDatasetLoader"]
        ANLI1_LOADER["ANLI1DatasetLoader"] 
        CQA_LOADER["CQADatasetLoader"]
        SVAMP_LOADER["SVAMPDatasetLoader"]
    end
    
    ESNLI --> ESNLI_LOADER
    ANLI1 --> ANLI1_LOADER
    CQA --> CQA_LOADER
    SVAMP --> SVAMP_LOADER
    
    DATA_UTILS --> ESNLI_LOADER
    DATA_UTILS --> ANLI1_LOADER
    DATA_UTILS --> CQA_LOADER
    DATA_UTILS --> SVAMP_LOADER
```

Each dataset directory contains JSON files with training, validation, and test splits, along with LLM-generated predictions and rationales that are loaded by the corresponding dataset loader classes.

Sources: [README.md:13-16]()

## Installation Verification

Verify the installation by checking that the main entry point is accessible and displays the available command-line arguments:

```bash
python run.py --help
```

This should display the full list of available arguments including:
- `--from_pretrained`: Model checkpoint selection
- `--dataset`: Dataset selection (`esnli`, `anli1`, `cqa`, `svamp`)
- `--model_type`: Training mode (`standard` or `task_prefix`)
- `--label_type`: Label source (`gt` or `llm`)

### Verification Checklist

| Component | Verification Command | Expected Result |
|-----------|---------------------|-----------------|
| Python Environment | `python --version` | Python 3.10.6 |
| PyTorch with CUDA | `python -c "import torch; print(torch.cuda.is_available())"` | True |
| HuggingFace Transformers | `python -c "import transformers; print(transformers.__version__)"` | 4.24.0.dev0 |
| Datasets | `ls datasets/` | esnli/ anli1/ cqa/ svamp/ |
| Main Script | `python run.py --help` | Usage information |

## Common Installation Issues

### CUDA Compatibility

If CUDA is not detected, verify that:
1. NVIDIA drivers are installed and compatible with CUDA 11.3
2. The conda environment is activated when running PyTorch commands
3. The correct CUDA toolkit version is installed

### HuggingFace Transformers Version

The system requires the specific git version `v4.24.0` due to API dependencies in `TaskPrefixTrainer` and `TaskPrefixDataCollator` classes. Using pip installation of transformers may cause compatibility issues.

### Memory Requirements

For larger models like `google/t5-v1_1-large` or `google/t5-v1_1-xxl`, ensure sufficient GPU memory is available or use the `--parallelize` flag for model parallelism across multiple GPUs.

Sources: [README.md:1-73]()

---

