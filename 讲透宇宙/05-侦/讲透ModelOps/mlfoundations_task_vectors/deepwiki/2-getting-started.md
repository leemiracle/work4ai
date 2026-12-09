<!-- source: DeepWiki mcp.deepwiki.com · repo mlfoundations/task_vectors · page 2 Getting Started · fetched 2026-11-28 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [environment.yml](environment.yml)
- [src/args.py](src/args.py)

</details>



This page provides an overview of the initial setup required to use the task_vectors repository, including environment installation, configuration, and a basic usage workflow. For detailed installation instructions, see [Installation and Environment](#2.1). For in-depth configuration details, see [Configuration and Command-Line Arguments](#2.2).

## Purpose and Scope

This document covers:
- Prerequisites for running the task_vectors codebase
- High-level setup process from clone to first execution
- Directory structure and key files
- Basic workflow for creating and using task vectors

For conceptual information about task vectors and task arithmetic, see [Core Concepts: Task Vectors and Task Arithmetic](#3). For specific training and evaluation procedures, see [Training and Evaluation](#6).

## Prerequisites

The task_vectors repository requires:

| Requirement | Specification | Purpose |
|------------|---------------|---------|
| Python | 3.10.4 | Core runtime environment |
| CUDA | 11.6.0 | GPU acceleration (optional but recommended) |
| Conda | Latest | Package and environment management |
| Storage | ~10GB+ | Model checkpoints and datasets |
| GPU Memory | 16GB+ recommended | For finetuning large vision models |

**Sources:** [environment.yml:1-109]()

## Setup Process Overview

The following diagram illustrates the complete setup flow from repository clone to first successful execution:

**Setup Flow Diagram**

```mermaid
graph TD
    Clone["Clone Repository<br/>git clone"]
    EnvFile["environment.yml<br/>Conda environment spec"]
    CreateEnv["conda env create<br/>-f environment.yml"]
    ActivateEnv["conda activate task-vectors"]
    
    DataLoc["Create Data Directory<br/>~/data (default)"]
    CheckpointDir["Create Checkpoint Directory<br/>checkpoints/"]
    OutputDir["Create Output Directory<br/>out/"]
    
    ArgsConfig["Configure Arguments<br/>src/args.py"]
    
    VerifyInstall["Verify Installation<br/>import torch, open_clip"]
    
    ReadyToRun["Ready for Finetuning<br/>& Task Vector Creation"]
    
    Clone --> EnvFile
    EnvFile --> CreateEnv
    CreateEnv --> ActivateEnv
    
    ActivateEnv --> DataLoc
    ActivateEnv --> CheckpointDir
    ActivateEnv --> OutputDir
    
    DataLoc --> ArgsConfig
    CheckpointDir --> ArgsConfig
    OutputDir --> ArgsConfig
    
    ArgsConfig --> VerifyInstall
    VerifyInstall --> ReadyToRun
```

**Sources:** [environment.yml:1-109](), [src/args.py:1-107](), [.gitignore:1-2]()

## Directory Structure

The repository follows a well-defined directory structure for organizing models, data, and outputs:

**Directory Structure and Configuration Files**

```mermaid
graph TB
    subgraph Root["Repository Root"]
        EnvYml["environment.yml<br/>Conda dependencies"]
        GitIgnore[".gitignore<br/>Excluded directories"]
        
        subgraph SrcDir["src/"]
            Args["args.py<br/>CLI argument definitions"]
            TaskVec["task_vectors.py<br/>TaskVector class"]
            Finetune["finetune.py<br/>Training script"]
            Eval["eval.py<br/>Evaluation script"]
            Modeling["modeling.py<br/>Model architecture"]
            Heads["heads.py<br/>Classification heads"]
            
            subgraph DatasetDir["datasets/"]
                Registry["registry.py<br/>Dataset catalog"]
                Common["common.py<br/>Utilities"]
                Templates["templates.py<br/>Zero-shot templates"]
            end
        end
        
        subgraph RuntimeDirs["Runtime Directories"]
            Checkpoints["checkpoints/<br/>Model .pt files<br/>(git-ignored)"]
            Out["out/<br/>Results & logs<br/>(git-ignored)"]
            Data["~/data<br/>Dataset storage<br/>(configurable)"]
        end
    end
    
    EnvYml -.specifies.-> SrcDir
    GitIgnore -.excludes.-> Checkpoints
    GitIgnore -.excludes.-> Out
    
    Args -.references.-> Data
    Args -.references.-> Checkpoints
    
    Finetune --> Args
    Eval --> Args
    
    Finetune --> Checkpoints
    Eval --> Checkpoints
    
    Registry --> Data
```

**Sources:** [.gitignore:1-2](), [src/args.py:9-12,84-94](), [environment.yml:1-109]()

### Key Directories

| Directory | Purpose | Configuration | Git Status |
|-----------|---------|---------------|------------|
| `checkpoints/` | Stores pretrained and finetuned model weights (.pt files) | Created automatically | Ignored |
| `out/` | Stores evaluation results and logs | Created automatically | Ignored |
| `~/data` (default) | Stores downloaded datasets | Configurable via `--data-location` | External |
| `src/` | Source code modules | N/A | Tracked |
| `src/datasets/` | Dataset loaders and utilities | N/A | Tracked |

**Sources:** [.gitignore:1-2](), [src/args.py:9-12]()

## Configuration System

The repository uses command-line arguments for configuration, defined in [src/args.py:1-107](). The `parse_arguments()` function returns a configuration object used throughout the codebase.

**Configuration Flow**

```mermaid
graph LR
    CLI["Command Line<br/>python src/finetune.py --args"]
    ParseArgs["parse_arguments()<br/>src/args.py:6-106"]
    ArgsObject["args object<br/>with attributes"]
    
    subgraph KeyParams["Key Parameters"]
        DataLoc["args.data_location<br/>Default: ~/data"]
        Model["args.model<br/>e.g., ViT-B-32"]
        BatchSize["args.batch_size<br/>Default: 128"]
        LR["args.lr<br/>Default: 0.001"]
        Epochs["args.epochs<br/>Default: 10"]
        Device["args.device<br/>cuda or cpu"]
    end
    
    subgraph Scripts["Entry Point Scripts"]
        Finetune["src/finetune.py"]
        Eval["src/eval.py"]
    end
    
    CLI --> ParseArgs
    ParseArgs --> ArgsObject
    
    ArgsObject --> DataLoc
    ArgsObject --> Model
    ArgsObject --> BatchSize
    ArgsObject --> LR
    ArgsObject --> Epochs
    ArgsObject --> Device
    
    ArgsObject --> Finetune
    ArgsObject --> Eval
```

**Sources:** [src/args.py:6-106]()

### Essential Arguments

The following table lists the most important command-line arguments for getting started:

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--data-location` | str | `~/data` | Root directory for datasets |
| `--model` | str | Required | Model architecture (e.g., `ViT-B-32`, `RN50`) |
| `--train-dataset` | str | Required | Dataset(s) for finetuning (comma-separated) |
| `--eval-datasets` | str | Optional | Dataset(s) for evaluation (comma-separated) |
| `--batch-size` | int | 128 | Batch size for training/evaluation |
| `--lr` | float | 0.001 | Learning rate for optimization |
| `--epochs` | int | 10 | Number of training epochs |
| `--save` | str | Optional | Path to save model checkpoint |
| `--load` | str | Optional | Path to load model checkpoint |
| `--cache-dir` | str | Optional | Directory for feature caching |

**Sources:** [src/args.py:8-100]()

## Basic Workflow

Once the environment is set up, the typical workflow follows these steps:

**End-to-End Task Vector Workflow**

```mermaid
graph TB
    Start["Environment Ready"]
    
    subgraph Phase1["1. Fine-tune Model"]
        FT_Script["python src/finetune.py<br/>--model ViT-B-32<br/>--train-dataset MNIST"]
        CreateCkpts["Saves checkpoints/<br/>zeroshot.pt<br/>finetuned.pt"]
    end
    
    subgraph Phase2["2. Create Task Vector"]
        LoadCkpts["Load checkpoint pair"]
        CreateTV["TaskVector()<br/>src/task_vectors.py"]
        TVObject["task_vector object<br/>= finetuned - pretrained"]
    end
    
    subgraph Phase3["3. Apply Operations"]
        ArithOps["Arithmetic operations:<br/>negation, addition,<br/>summation, analogy"]
        ApplyTo["apply_to()<br/>pretrained, scaling_coef"]
        ModModel["Modified model"]
    end
    
    subgraph Phase4["4. Evaluate"]
        EvalScript["python src/eval.py<br/>--model modified"]
        Results["Accuracy metrics<br/>saved to results DB"]
    end
    
    Start --> FT_Script
    FT_Script --> CreateCkpts
    
    CreateCkpts --> LoadCkpts
    LoadCkpts --> CreateTV
    CreateTV --> TVObject
    
    TVObject --> ArithOps
    ArithOps --> ApplyTo
    ApplyTo --> ModModel
    
    ModModel --> EvalScript
    EvalScript --> Results
```

**Sources:** [src/args.py:1-107]()

### Minimal Example Commands

Here are the basic commands to get started:

**Step 1: Fine-tune a model**
```bash
python src/finetune.py \
    --model ViT-B-32 \
    --train-dataset MNIST \
    --epochs 10 \
    --lr 0.001 \
    --save checkpoints/mnist
```

**Step 2: Create and use task vectors (in Python)**
```python
from src.task_vectors import TaskVector

# Create task vector from checkpoints
task_vector = TaskVector(
    'checkpoints/zeroshot.pt', 
    'checkpoints/mnist/finetuned.pt'
)

# Apply to pretrained model
modified_model = task_vector.apply_to(pretrained_model, scaling_coef=1.0)
```

**Step 3: Evaluate the modified model**
```bash
python src/eval.py \
    --model ViT-B-32 \
    --eval-datasets MNIST,CIFAR10 \
    --load checkpoints/mnist/finetuned.pt
```

## Device Configuration

The system automatically detects CUDA availability and sets the device:

```python
# From src/args.py:102
parsed_args.device = "cuda" if torch.cuda.is_available() else "cpu"
```

This configuration is used throughout all training and evaluation scripts. GPU is highly recommended for finetuning but optional for evaluation with cached features.

**Sources:** [src/args.py:102]()

## Checkpoint Management

Model checkpoints are saved and loaded from the `checkpoints/` directory (git-ignored):

| Checkpoint Type | Filename Pattern | Purpose |
|----------------|------------------|---------|
| Zero-shot model | `zeroshot.pt` | Pretrained model before finetuning |
| Finetuned model | `finetuned.pt` | Model after task-specific training |
| Custom saves | User-specified via `--save` | Custom checkpoint locations |

The difference between these checkpoint pairs defines task vectors. The system expects checkpoint files to contain model state dictionaries that can be loaded via PyTorch's standard checkpoint loading mechanism.

**Sources:** [.gitignore:1](), [src/args.py:78-88]()

## Next Steps

After completing the setup:

1. **For detailed installation**: Proceed to [Installation and Environment](#2.1) for step-by-step conda setup and dependency installation
2. **For configuration details**: See [Configuration and Command-Line Arguments](#2.2) for comprehensive argument documentation
3. **To understand task vectors**: Read [Core Concepts: Task Vectors and Task Arithmetic](#3) for the theoretical foundation
4. **To start training**: See [Fine-tuning Models](#6.1) for detailed training procedures
5. **For practical examples**: Jump to [Usage Examples and Workflows](#7) for complete end-to-end examples

## Verification Checklist

Before proceeding, verify your setup:

- [ ] Conda environment `task-vectors` created and activated
- [ ] Python 3.10.4 and PyTorch 1.12.1 installed
- [ ] CUDA 11.6 available (check with `nvidia-smi`)
- [ ] OpenCLIP library installed and importable
- [ ] Data directory exists (default: `~/data`)
- [ ] Checkpoint directory exists: `checkpoints/`
- [ ] Output directory exists: `out/`
- [ ] Can import core modules: `from src.task_vectors import TaskVector`

**Sources:** [environment.yml:1-109](), [src/args.py:1-107]()

---

