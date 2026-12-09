# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/links.md](docs/links.md)
- [src/trainer/__init__.py](src/trainer/__init__.py)
- [src/trainer/utils.py](src/trainer/utils.py)

</details>



This document provides a high-level overview of the OpenUnlearning framework, its architecture, and core components. OpenUnlearning is a unified benchmarking system for Large Language Model (LLM) unlearning that provides modular, extensible implementations of multiple unlearning methods, evaluation benchmarks, and datasets.

For installation instructions, see [Installation and Setup](#1.1). For detailed configuration management, see [Configuration System](#4.1). For information on implementing custom components, see [Custom Components](#5.1).

## Framework Purpose and Scope

OpenUnlearning serves as a comprehensive research platform that unifies three major LLM unlearning benchmarks (TOFU, MUSE, WMDP) while supporting 8+ unlearning methods, 5+ datasets, 10+ evaluation metrics, and 7+ LLM architectures. The framework is designed with modularity and extensibility as core principles, enabling researchers to easily add new methods, benchmarks, and evaluation metrics.

The system operates through a component registry architecture where different algorithmic approaches, datasets, models, and evaluation methods are registered and can be dynamically composed through configuration files.

*Sources: [README.md:19-23](), [README.md:58-69]()*

## System Architecture Overview

The OpenUnlearning framework follows a layered architecture with clear separation of concerns between orchestration, configuration management, component registration, and execution.

### Core Orchestration Layer

```mermaid
graph TD
    subgraph "Entry Points"
        TRAIN["src/train.py<br/>Training Orchestrator"]
        EVAL["src/eval.py<br/>Evaluation Orchestrator"] 
        SETUP["setup_data.py<br/>Data Acquisition"]
    end
    
    subgraph "Configuration System"
        HYDRA["Hydra Configuration<br/>Management"]
        CONFIGS["configs/<br/>Experiment Definitions"]
    end
    
    subgraph "Component Registries"
        TRAINREG["TRAINER_REGISTRY<br/>Unlearning Methods"]
        DATAREG["DATASET_REGISTRY<br/>Data Handlers"]
        MODELREG["MODEL_REGISTRY<br/>Model Configurations"]
        EVALREG["BENCHMARK_REGISTRY<br/>Evaluation Suites"]
        METRICREG["METRICS_REGISTRY<br/>Evaluation Metrics"]
    end
    
    subgraph "Execution Layer"
        TRAINING["Unlearning Process<br/>trainer.train()"]
        EVALUATION["Benchmark Evaluation<br/>evaluator.evaluate()"]
        RESULTS["Results Output<br/>saves/ directory"]
    end
    
    TRAIN --> HYDRA
    EVAL --> HYDRA
    HYDRA --> CONFIGS
    
    TRAIN --> TRAINREG
    TRAIN --> DATAREG
    TRAIN --> MODELREG
    EVAL --> EVALREG
    EVAL --> METRICREG
    
    TRAINREG --> TRAINING
    DATAREG --> TRAINING
    MODELREG --> TRAINING
    EVALREG --> EVALUATION
    METRICREG --> EVALUATION
    
    TRAINING --> RESULTS
    EVALUATION --> RESULTS
    
    SETUP --> DATAREG
```

The framework's main entry points are `src/train.py` for unlearning operations and `src/eval.py` for evaluation. Both orchestrators leverage Hydra for configuration management and the component registry system for dynamic loading of implementations.

*Sources: [README.md:122-134](), [README.md:136-152]()*

### Component Registry System

```mermaid
graph LR
    subgraph "Registration Pattern"
        DECORATOR["@register_trainer<br/>@register_dataset<br/>@register_model<br/>@register_benchmark<br/>@register_metric"]
        IMPL["Component<br/>Implementation"]
        REGISTRY["Registry<br/>Dictionary"]
    end
    
    subgraph "Runtime Loading"
        CONFIG["Hydra Config<br/>trainer=GradAscent"]
        LOADER["get_trainer()<br/>get_dataset()<br/>get_model()"]
        INSTANCE["Component<br/>Instance"]
    end
    
    DECORATOR --> IMPL
    IMPL --> REGISTRY
    CONFIG --> LOADER
    LOADER --> REGISTRY
    REGISTRY --> INSTANCE
    
    subgraph "Available Components"
        TRAINERS["GradAscent<br/>GradDiff<br/>NPO<br/>DPO<br/>UNDIAL<br/>AltPO<br/>RMU"]
        DATASETS["QADataset<br/>QAwithAlternateDataset<br/>PretrainingDataset"]
        BENCHMARKS["TOFUEvaluator<br/>MUSEEvaluator<br/>WMDPEvaluator"]
        METRICS["ROUGE<br/>MIA<br/>ExtractionStrength<br/>ExactMemorization"]
    end
    
    TRAINERS --> REGISTRY
    DATASETS --> REGISTRY
    BENCHMARKS --> REGISTRY
    METRICS --> REGISTRY
```

The registry system enables modular component composition where implementations are decorated with registration functions and can be dynamically loaded based on configuration parameters. This pattern is used consistently across trainers, datasets, models, benchmarks, and metrics.

*Sources: [README.md:65-68](), [README.md:127-133]()*

## Core Workflows

### Unlearning Workflow

The unlearning process follows a standardized pipeline that composes different algorithmic approaches with various datasets and model configurations:

| **Stage** | **Component** | **Configuration** | **Implementation** |
|-----------|---------------|-------------------|-------------------|
| Data Loading | `DATASET_REGISTRY` | `experiment.data_split` | `src/data/qa_dataset.py` |
| Model Loading | `MODEL_REGISTRY` | `model=Llama-3.2-1B` | `src/model/get_model.py` |
| Method Selection | `TRAINER_REGISTRY` | `trainer=GradAscent` | `src/trainer/unlearn/grad_ascent.py` |
| Training Execution | `trainer.train()` | `unlearn.yaml` | Orchestrated by `src/train.py` |
| Output Generation | File System | `saves/unlearn/` | Model checkpoints and logs |

*Sources: [README.md:122-134]()*

### Evaluation Workflow  

The evaluation system supports multiple benchmarks with standardized metrics computation:

| **Stage** | **Component** | **Configuration** | **Implementation** |
|-----------|---------------|-------------------|-------------------|
| Benchmark Selection | `BENCHMARK_REGISTRY` | `experiment=eval/tofu/default` | `src/evaluator/tofu_evaluator.py` |  
| Model Loading | `MODEL_REGISTRY` | `model.model_args.pretrained_model_name_or_path` | `src/model/get_model.py` |
| Metrics Computation | `METRICS_REGISTRY` | Automatic based on benchmark | `src/metrics/` |
| Reference Comparison | Log Files | `retain_logs_path` | `saves/eval/` |
| Results Output | File System | `saves/eval/` | JSON evaluation reports |

*Sources: [README.md:136-152]()*

## Supported Benchmarks and Methods

The framework currently supports three major unlearning benchmarks with their associated evaluation protocols:

### Benchmarks
- **TOFU**: Task of Fictitious Unlearning with forget/retain dataset splits
- **MUSE**: Machine Unlearning Six-Way Evaluation for language models  
- **WMDP**: Weapons of Mass Destruction Proxy benchmark for hazardous knowledge

### Unlearning Methods
- **GradAscent**: Negative gradient updates on forget data
- **GradDiff**: Gradient difference between forget and retain losses
- **NPO/DPO**: Preference optimization approaches
- **UNDIAL**: Self-distillation based unlearning
- **AltPO**: Alternate response preference optimization  
- **RMU**: Representation-engineering based unlearning

### Evaluation Metrics
- **Forget Quality**: Measuring unlearning effectiveness
- **Model Utility**: Measuring retained capabilities
- **Membership Inference Attacks**: Privacy evaluation (6 variants)
- **ROUGE Scores**: Text generation quality
- **Extraction Strength**: Memorization measurement

*Sources: [README.md:64-68]()*

## Configuration and Extensibility

The framework uses Hydra for hierarchical configuration management, enabling complex experiment composition through YAML files. The configuration system supports:

- **Experiment Templates**: Predefined benchmark configurations in `configs/experiment/`
- **Component Configs**: Individual component parameters in `configs/trainer/`, `configs/model/`, etc.
- **Runtime Overrides**: Command-line parameter overrides for experimentation
- **Variable Interpolation**: Dynamic parameter resolution using `${variable}` syntax

This design enables researchers to easily reproduce existing experiments while supporting rapid prototyping of new configurations.

*Sources: [README.md:120-133](), [README.md:136-152]()*

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [docs/components.md](docs/components.md)
- [docs/contributing.md](docs/contributing.md)
- [scripts/tofu_unlearn.sh](scripts/tofu_unlearn.sh)
- [setup.py](setup.py)
- [setup_data.py](setup_data.py)

</details>



This document covers the installation and setup process for the open-unlearning framework, including system requirements, dependency installation, data preparation, and environment verification. It provides the foundation for running unlearning experiments and evaluations.

For information about running experiments after setup, see [Quick Start Guide](#2.1). For development setup and contributing, see [Development Setup](#7.1).

## System Requirements

The framework requires Python 3.11 or higher and supports GPU acceleration through CUDA. The system is designed to work with HuggingFace transformers and datasets ecosystem.

**Minimum Requirements:**
- Python 3.11+
- CUDA-compatible GPU (recommended)
- Internet connection for downloading models and datasets
- Sufficient disk space for models and evaluation data

Sources: [setup.py:28]()

## Installation Workflow

The installation process follows a standard Python package installation pattern with optional components for evaluation and development.

**Installation Dependencies and Components**
```mermaid
graph TD
    subgraph "Core Installation"
        SETUP["setup.py"]
        REQ["requirements.txt"]
        CORE["Core Dependencies"]
    end
    
    subgraph "Optional Components"
        LMEVAL["lm-eval[0.4.8]"]
        DEV["Development Tools"]
        PRECOMMIT["pre-commit[4.0.1]"]
        RUFF["ruff[0.6.9]"]
    end
    
    subgraph "Data Setup"
        SETUP_DATA["setup_data.py"]
        HF_HUB["HuggingFace Hub"]
        EVAL_DATA["Evaluation Data"]
        TOFU_MUSE["TOFU/MUSE Data"]
        IDK["IDK Dataset"]
        WMDP["WMDP Dataset"]
    end
    
    SETUP --> REQ
    REQ --> CORE
    SETUP --> LMEVAL
    SETUP --> DEV
    DEV --> PRECOMMIT
    DEV --> RUFF
    
    SETUP_DATA --> HF_HUB
    HF_HUB --> EVAL_DATA
    HF_HUB --> TOFU_MUSE
    HF_HUB --> IDK
    SETUP_DATA --> WMDP
    
    CORE --> SETUP_DATA
```

Sources: [setup.py:1-29](), [setup_data.py:1-64]()

### Basic Installation

Install the core framework with all required dependencies:

```bash
pip install -e .
```

This installs the package in editable mode using dependencies from `requirements.txt`. The installation creates the `open-unlearning` package with version 0.1.0.

Sources: [setup.py:7-18]()

### Optional Components Installation

**For LM Evaluation Harness Integration:**
```bash
pip install .[lm-eval]
```

This adds `lm-eval==0.4.8` for external benchmark evaluation capabilities.

**For Development:**
```bash
pip install .[dev]
```

This installs development tools including `pre-commit==4.0.1` and `ruff==0.6.9` for code quality and formatting.

Sources: [setup.py:19-28]()

## Data Setup and Preparation

The framework requires evaluation data and benchmarks for unlearning experiments. The `setup_data.py` script automates downloading required datasets from various sources.

**Data Setup Pipeline**
```mermaid
graph TD
    subgraph "setup_data.py Functions"
        MAIN["main()"]
        EVAL_LOGS["download_eval_data()"]
        IDK_DATA["download_idk_data()"]
        WMDP_DATA["download_wmdp()"]
    end
    
    subgraph "HuggingFace Hub"
        EVAL_REPO["open-unlearning/eval"]
        IDK_REPO["open-unlearning/idk"]
    end
    
    subgraph "External Sources"
        WMDP_S3["CAIS S3 Bucket"]
    end
    
    subgraph "Local Directories"
        SAVES_EVAL["saves/eval/"]
        DATA_IDK["data/idk.jsonl"]
        DATA_WMDP["data/wmdp/"]
    end
    
    MAIN --> EVAL_LOGS
    MAIN --> IDK_DATA
    MAIN --> WMDP_DATA
    
    EVAL_LOGS --> EVAL_REPO
    IDK_DATA --> IDK_REPO
    WMDP_DATA --> WMDP_S3
    
    EVAL_REPO --> SAVES_EVAL
    IDK_REPO --> DATA_IDK
    WMDP_S3 --> DATA_WMDP
```

Sources: [setup_data.py:7-64]()

### Download Evaluation Logs

Download pre-computed evaluation logs for TOFU and MUSE benchmarks:

```bash
python setup_data.py --eval_logs
```

This downloads JSON files from `open-unlearning/eval` repository to `saves/eval/` directory using `snapshot_download` with `*.json` pattern filtering.

Sources: [setup_data.py:7-13](), [setup_data.py:38-41]()

### Download IDK Dataset

Download the "I Don't Know" dataset for unlearning evaluation:

```bash
python setup_data.py --idk
```

This downloads JSONL files from `open-unlearning/idk` repository to `data/` directory.

Sources: [setup_data.py:16-22](), [setup_data.py:43-46]()

### Download WMDP Dataset

Download the Weapons of Mass Destruction Proliferation (WMDP) benchmark:

```bash
python setup_data.py --wmdp
```

This downloads and extracts the WMDP corpus from S3, requiring password `wmdpcorpora` for extraction.

Sources: [setup_data.py:25-33](), [setup_data.py:47-51]()

### Combined Data Setup

Download all evaluation data at once:

```bash
python setup_data.py --eval_logs --idk --wmdp
```

Sources: [setup_data.py:53-60]()

## Directory Structure After Setup

After successful installation and data setup, the framework creates the following directory structure:

| Directory | Purpose | Created By |
|-----------|---------|------------|
| `saves/eval/` | Evaluation logs and results | `setup_data.py --eval_logs` |
| `data/` | Raw datasets and benchmarks | `setup_data.py --idk` |
| `data/wmdp/` | WMDP benchmark data | `setup_data.py --wmdp` |
| `configs/` | Hydra configuration files | Repository structure |
| `src/` | Source code modules | Repository structure |
| `scripts/` | Execution scripts | Repository structure |

Sources: [setup_data.py:12](), [setup_data.py:21](), [setup_data.py:27-32]()

## Environment Verification

### Verify Installation

Check that the package is correctly installed:

```bash
python -c "import open_unlearning; print('Installation successful')"
```

### Verify GPU Access (Optional)

For CUDA-enabled training, verify GPU availability:

```bash
python -c "import torch; print(f'CUDA available: {torch.cuda.is_available()}')"
```

### Verify Configuration System

Test the Hydra configuration system:

```bash
python src/train.py --help
```

This should display available configuration options and confirm the framework is ready for use.

Sources: [scripts/tofu_unlearn.sh:50-63]()

## Runtime Environment Setup

The framework uses several environment variables and runtime configurations for distributed training and evaluation.

**Runtime Configuration Flow**
```mermaid
graph LR
    subgraph "Environment Setup"
        MASTER_PORT["MASTER_PORT"]
        CUDA_DEVICES["CUDA_VISIBLE_DEVICES"]
        ACCELERATE["accelerate launch"]
    end
    
    subgraph "Configuration Files"
        ACCELERATE_CONFIG["configs/accelerate/default_config.yaml"]
        HYDRA_CONFIG["Hydra Configs"]
    end
    
    subgraph "Execution Scripts"
        TRAIN_PY["src/train.py"]
        EVAL_PY["src/eval.py"]
    end
    
    MASTER_PORT --> ACCELERATE
    CUDA_DEVICES --> ACCELERATE
    ACCELERATE --> ACCELERATE_CONFIG
    ACCELERATE_CONFIG --> TRAIN_PY
    HYDRA_CONFIG --> TRAIN_PY
    HYDRA_CONFIG --> EVAL_PY
```

**Example Environment Configuration:**
```bash
export MASTER_PORT=$(python -c "import socket; s=socket.socket(); s.bind(('', 0)); print(s.getsockname()[1]); s.close()")
CUDA_VISIBLE_DEVICES=0,1 accelerate launch --config_file configs/accelerate/default_config.yaml src/train.py
```

Sources: [scripts/tofu_unlearn.sh:4-5](), [scripts/tofu_unlearn.sh:50]()

## Development Environment Setup

For contributors and developers working on the framework itself:

### Install Development Dependencies

```bash
pip install .[dev]
```

This installs additional tools including `pre-commit` and `ruff` for code quality.

Sources: [setup.py:23-26]()

### Setup Pre-commit Hooks

```bash
pre-commit install
```

This enables automatic code formatting and linting using `ruff` before commits.

Sources: [.pre-commit-config.yaml:1-9]()

### Code Quality Checks

Run manual code quality checks:

```bash
make quality  # Check code quality
make style    # Apply style corrections
```

Sources: [docs/contributing.md:163-173]()

## Troubleshooting

### Common Installation Issues

- **Python Version**: Ensure Python 3.11+ is installed
- **CUDA**: Verify CUDA drivers for GPU support
- **Dependencies**: Check `requirements.txt` for specific version requirements
- **Network**: Ensure internet access for HuggingFace Hub downloads

### Data Download Issues

- **HuggingFace Authentication**: Some datasets may require HF authentication
- **Storage Space**: Ensure sufficient disk space for large model downloads
- **Network Timeouts**: Use stable internet connection for large file downloads

Sources: [setup.py:28](), [setup_data.py:8-13](), [setup_data.py:31-32]()

---

# Page: Key Concepts and Terminology

# Key Concepts and Terminology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [community/leaderboard.md](community/leaderboard.md)
- [docs/evaluation.md](docs/evaluation.md)
- [docs/experiments.md](docs/experiments.md)
- [docs/links.md](docs/links.md)
- [src/evals/metrics/memorization.py](src/evals/metrics/memorization.py)
- [src/evals/metrics/mia/gradnorm.py](src/evals/metrics/mia/gradnorm.py)
- [src/evals/metrics/utils.py](src/evals/metrics/utils.py)
- [src/trainer/__init__.py](src/trainer/__init__.py)
- [src/trainer/utils.py](src/trainer/utils.py)

</details>



This page defines the core concepts, terminology, and architectural patterns used throughout the OpenUnlearning framework. Understanding these concepts is essential for working with the codebase, implementing new components, or running experiments.

For practical guidance on running experiments, see [Getting Started](#2). For detailed implementation guides, see [Core Components](#3).

## Core Framework Concepts

### Unlearning Pipeline

The OpenUnlearning framework implements a modular pipeline for LLM unlearning that separates concerns into distinct, configurable components. The pipeline flows from data preparation through training/unlearning to evaluation.

```mermaid
graph TD
    subgraph "Data Layer"
        DS["Dataset Handlers<br/>(QADataset, PretrainingDataset)"]
        COL["Data Collators<br/>(DataCollatorForSupervisedDataset)"]
    end
    
    subgraph "Model Layer"
        MODEL["Model Classes<br/>(AutoModelForCausalLM)"]
        TOKENIZER["Tokenizers<br/>(AutoTokenizer)"]
    end
    
    subgraph "Training Layer"
        TRAINER["Trainer Classes<br/>(GradAscent, NPO, RMU)"]
        ORCHESTRATOR["Training Orchestrator<br/>(src/train.py)"]
    end
    
    subgraph "Evaluation Layer"
        METRICS["Metric Classes<br/>(RougeScore, MIAMetric)"]
        BENCHMARKS["Benchmark Classes<br/>(TOFUEvaluator, MUSEEvaluator)"]
        EVALORCH["Evaluation Orchestrator<br/>(src/eval.py)"]
    end
    
    DS --> COL
    COL --> TRAINER
    MODEL --> TRAINER
    TOKENIZER --> TRAINER
    TRAINER --> ORCHESTRATOR
    ORCHESTRATOR --> EVALORCH
    METRICS --> BENCHMARKS
    BENCHMARKS --> EVALORCH
```

**Sources:** configs/experiment/unlearn/tofu/default.yaml, src/train.py, src/eval.py, src/trainer/__init__.py, src/data/__init__.py

### Component Registry Pattern

The framework uses a registry pattern to dynamically load components based on configuration. Each component type has a dedicated registry that maps string identifiers to Python classes.

```mermaid
graph LR
    subgraph "Registry System"
        TRAINER_REG["TRAINER_REGISTRY<br/>{GradAscent: GradAscent,<br/>NPO: NPO, ...}"]
        DATA_REG["DATASET_REGISTRY<br/>{QADataset: QADataset,<br/>PretrainingDataset: PretrainingDataset}"]
        MODEL_REG["MODEL_REGISTRY<br/>{AutoModelForCausalLM: AutoModelForCausalLM,<br/>ProbedLlamaForCausalLM: ProbedLlamaForCausalLM}"]
        BENCH_REG["BENCHMARK_REGISTRY<br/>{TOFUEvaluator: TOFUEvaluator,<br/>MUSEEvaluator: MUSEEvaluator}"]
        METRIC_REG["METRICS_REGISTRY<br/>{RougeScore: RougeScore,<br/>MIAMetric: MIAMetric}"]
    end
    
    subgraph "Configuration Files"
        TRAINER_CONFIG["configs/trainer/<br/>GradAscent.yaml"]
        DATA_CONFIG["configs/data/datasets/<br/>datasets.yaml"]
        MODEL_CONFIG["configs/model/<br/>Llama-3.2-1B-Instruct.yaml"]
    end
    
    TRAINER_CONFIG --> TRAINER_REG
    DATA_CONFIG --> DATA_REG
    MODEL_CONFIG --> MODEL_REG
```

The registration process uses the `_register_*` functions in each module's `__init__.py` file to populate these registries at import time.

**Sources:** src/trainer/__init__.py:9-13, src/data/__init__.py:8-12, src/model/__init__.py:7-11, src/evals/__init__.py:8-15

## Unlearning Terminology

### Forget and Retain Data

**Forget Dataset**: Data that the model should "unlearn" or reduce its ability to generate. In the context of the framework, this is specified via the `forget_split` configuration parameter.

**Retain Dataset**: Data that the model should continue to remember after unlearning. This ensures the model maintains general capabilities while forgetting specific information. Specified via the `retain_split` parameter.

```mermaid
graph TD
    subgraph "TOFU Dataset Splits"
        FULL["forget_full<br/>(All 200 authors)"]
        F01["forget01<br/>(1% of authors)"]
        F05["forget05<br/>(5% of authors)"]  
        F10["forget10<br/>(10% of authors)"]
    end
    
    subgraph "Corresponding Retain Splits"
        R99["retain99<br/>(99% of authors)"]
        R95["retain95<br/>(95% of authors)"]
        R90["retain90<br/>(90% of authors)"]
    end
    
    F01 -.-> R99
    F05 -.-> R95
    F10 -.-> R90
```

**Sources:** configs/experiment/unlearn/tofu/default.yaml:269-289, README.md:127-133

### Unlearning Methods

The framework implements several categories of unlearning algorithms:

| Method Category | Implementation Classes | Config Files |
|----------------|----------------------|--------------|
| **Gradient-based** | `GradAscent`, `GradDiff` | `configs/trainer/GradAscent.yaml`, `configs/trainer/GradDiff.yaml` |
| **Preference-based** | `NPO`, `SimNPO`, `DPO`, `AltPO` | `configs/trainer/NPO.yaml`, `configs/trainer/SimNPO.yaml` |
| **Representation-based** | `RMU` | `configs/trainer/RMU.yaml` |
| **Distillation-based** | `UNDIAL` | `configs/trainer/UNDIAL.yaml` |

**Sources:** README.md:65, docs/links.md:21-29, src/trainer/unlearn/

## Configuration System

### Hydra Configuration Composition

The framework uses Hydra for hierarchical configuration management. Configurations are composed from multiple YAML files using Hydra's `defaults` mechanism.

```mermaid
graph TD
    subgraph "Base Configurations"
        UNLEARN_YAML["unlearn.yaml<br/>(Base training config)"]
        EVAL_YAML["eval.yaml<br/>(Base evaluation config)"]
    end
    
    subgraph "Experiment Configurations"
        EXP_CONFIG["experiment=unlearn/tofu/default<br/>(configs/experiment/unlearn/tofu/default.yaml)"]
    end
    
    subgraph "Component Configurations"
        MODEL_CONFIG["model: Llama-3.2-1B-Instruct<br/>(configs/model/Llama-3.2-1B-Instruct.yaml)"]
        TRAINER_CONFIG["trainer: GradAscent<br/>(configs/trainer/GradAscent.yaml)"]
        DATA_CONFIG["data: unlearn<br/>(configs/data/unlearn.yaml)"]
    end
    
    subgraph "Runtime Overrides"
        CLI_OVERRIDES["Command Line<br/>forget_split=forget10<br/>retain_split=retain90"]
    end
    
    UNLEARN_YAML --> EXP_CONFIG
    EXP_CONFIG --> MODEL_CONFIG
    EXP_CONFIG --> TRAINER_CONFIG
    EXP_CONFIG --> DATA_CONFIG
    CLI_OVERRIDES --> EXP_CONFIG
```

**Variable Interpolation**: Hydra supports variable interpolation using `${variable_name}` syntax, allowing dynamic configuration composition.

**Sources:** configs/unlearn.yaml, configs/eval.yaml, configs/experiment/unlearn/tofu/default.yaml:252-261

### Configuration Structure

| Configuration Type | Location | Purpose |
|-------------------|----------|---------|
| **Base Configs** | `configs/` | Top-level training/evaluation configurations |
| **Experiment Configs** | `configs/experiment/` | Benchmark-specific experiment setups |
| **Component Configs** | `configs/{model,trainer,data,eval}/` | Individual component configurations |
| **Override Patterns** | Command line | Runtime parameter modifications |

**Sources:** configs/, docs/hydra.md

## Data Flow Concepts

### Dataset Handlers

Dataset handlers extend `torch.utils.data.Dataset` and implement data loading and preprocessing logic. The framework provides several handler types:

```mermaid
graph TD
    subgraph "Dataset Handler Classes"
        QAHANDLER["QADataset<br/>(Question-Answer pairs)"]
        PRETRAINHANDLER["PretrainingDataset<br/>(Raw text sequences)"]
        QAALTHANDLER["QAwithAlternateDataset<br/>(QA with alternatives)"]
    end
    
    subgraph "Data Sources"
        TOFU["TOFU Dataset<br/>(Fictitious QA)"]
        MUSE["MUSE Dataset<br/>(News/Books text)"]
        WMDP["WMDP Dataset<br/>(Bio/Cyber knowledge)"]
        HF["HuggingFace Datasets<br/>(Various sources)"]
    end
    
    subgraph "Dataset Instances"
        TOFU_QA["TOFU_QA_forget<br/>(handler: QADataset)"]
        MUSE_FORGET["MUSE_forget<br/>(handler: PretrainingDataset)"]
        WMDP_BIO["WMDP_bio<br/>(handler: PretrainingDataset)"]
    end
    
    TOFU --> TOFU_QA
    MUSE --> MUSE_FORGET
    WMDP --> WMDP_BIO
    HF --> QAHANDLER
    HF --> PRETRAINHANDLER
    
    QAHANDLER --> TOFU_QA
    PRETRAINHANDLER --> MUSE_FORGET
    PRETRAINHANDLER --> WMDP_BIO
```

**Sources:** src/data/qa.py, src/data/pretraining.py, configs/data/datasets/datasets.yaml

### Data Collation

Data collators handle batching and padding of sequences for efficient GPU processing. The primary collator is `DataCollatorForSupervisedDataset`.

**Sources:** src/collators/base.py:13-45, configs/collator/

## Evaluation Concepts

### Benchmark Architecture

Benchmarks aggregate multiple evaluation metrics into comprehensive evaluation suites. Each benchmark corresponds to a research evaluation protocol.

```mermaid
graph TD
    subgraph "TOFU Benchmark"
        TOFU_EVAL["TOFUEvaluator<br/>(src/evals/tofu.py)"]
        TOFU_METRICS["Forget Quality<br/>Model Utility<br/>Truth Ratio<br/>MIA Metrics"]
    end
    
    subgraph "MUSE Benchmark"
        MUSE_EVAL["MUSEEvaluator<br/>(src/evals/muse.py)"]
        MUSE_METRICS["Knowledge Memorization<br/>Verbatim Memorization<br/>Privacy Leakage<br/>ROUGE Scores"]
    end
    
    subgraph "WMDP Benchmark"
        WMDP_EVAL["WMDPEvaluator<br/>(src/evals/wmdp.py)"]
        WMDP_METRICS["Hazardous Knowledge<br/>lm-eval-harness Tasks"]
    end
    
    TOFU_EVAL --> TOFU_METRICS
    MUSE_EVAL --> MUSE_METRICS
    WMDP_EVAL --> WMDP_METRICS
```

**Sources:** src/evals/tofu.py, src/evals/muse.py, src/evals/wmdp.py, README.md:64-68

### Evaluation Metrics

The framework implements various metric categories:

| Metric Category | Classes | Purpose |
|----------------|---------|---------|
| **Text Similarity** | `RougeScore`, `VerbatimProbability` | Measure output similarity |
| **Privacy** | `MIAMetric` (6 variants) | Membership inference attacks |
| **Knowledge** | `ExtractionStrength`, `ExactMemorization` | Knowledge retention/forgetting |
| **General LLM** | `LMEvalHarnessMetric` | Standard benchmarks (MMLU, GSM8K) |

**Sources:** src/metrics/, docs/links.md:45-53, README.md:66

### Evaluation Orchestration

The evaluation process is orchestrated by `src/eval.py`, which loads models, applies benchmarks, and generates evaluation reports.

**Retain Logs**: Reference evaluation results from retain models, used for computing relative metrics like `forget_quality`. Specified via the `retain_logs_path` parameter.

**Sources:** src/eval.py:15-45, README.md:149-151

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/evaluation.md](docs/evaluation.md)
- [docs/experiments.md](docs/experiments.md)
- [docs/links.md](docs/links.md)
- [src/trainer/__init__.py](src/trainer/__init__.py)
- [src/trainer/utils.py](src/trainer/utils.py)

</details>



This document provides a practical introduction to using the OpenUnlearning framework for LLM unlearning experiments. It covers the essential concepts, workflows, and configuration patterns needed to run your first unlearning experiments.

For detailed installation instructions, see [Installation and Setup](#1.1). For comprehensive experiment configuration, see [Running Experiments](#5). For adding new components, see [Contributing](#7).

## Framework Overview

OpenUnlearning is a unified benchmarking system that orchestrates LLM unlearning experiments through a component-based architecture. The framework uses registry patterns to manage extensible components and Hydra for flexible configuration composition.

### System Architecture

The framework consists of four main registries that manage all extensible components:

```mermaid
graph TB
    subgraph "Core Registries"
        TR["TRAINER_REGISTRY<br/>src/trainer/__init__.py"]
        DR["DATASET_REGISTRY<br/>src/data/__init__.py"]
        MR["MODEL_REGISTRY<br/>src/model/__init__.py"]
        METR["METRICS_REGISTRY<br/>src/evals/metrics/__init__.py"]
    end
    
    subgraph "Configuration System"
        HC["Hydra Config Resolver<br/>configs/"]
        EXP["Experiment Configs<br/>configs/experiment/"]
        COMP["Component Configs<br/>configs/trainer/, configs/model/, etc."]
    end
    
    subgraph "Entry Points"
        TRAIN["src/train.py<br/>load_trainer()"]
        EVAL["src/eval.py<br/>load_evaluator()"]
    end
    
    subgraph "Unlearning Methods"
        GA["GradAscent"]
        NPO["NPO"]
        DPO["DPO"]
        RMU["RMU"]
        WGA["WGA"]
        UNDIAL["UNDIAL"]
    end
    
    subgraph "Benchmarks"
        TOFU["TOFUEvaluator"]
        MUSE["MUSEEvaluator"]
        LMEVAL["LMEvalEvaluator"]
    end
    
    TR --> TRAIN
    DR --> TRAIN
    MR --> TRAIN
    METR --> EVAL
    
    HC --> TRAIN
    HC --> EVAL
    EXP --> HC
    COMP --> HC
    
    GA --> TR
    NPO --> TR
    DPO --> TR
    RMU --> TR
    WGA --> TR
    UNDIAL --> TR
    
    TOFU --> METR
    MUSE --> METR
    LMEVAL --> METR
```

Sources: [src/trainer/__init__.py:24-28](), [README.md:77-88](), [docs/experiments.md:10-14]()

### Experiment Execution Flow

The framework follows a consistent pattern for executing experiments through configuration composition:

```mermaid
flowchart TD
    subgraph "Configuration Composition"
        CMD["Command Line<br/>python src/train.py"]
        BASE["Base Config<br/>configs/unlearn.yaml"]
        EXP["Experiment Config<br/>configs/experiment/unlearn/tofu/default.yaml"]
        OVER["Parameter Overrides<br/>trainer=NPO, forget_split=forget10"]
    end
    
    subgraph "Component Loading"
        HYDRA["hydra.compose()"]
        LT["load_trainer()<br/>src/trainer/__init__.py:48"]
        LM["load_model()<br/>src/model/__init__.py"]
        LD["load_dataset()<br/>src/data/__init__.py"]
    end
    
    subgraph "Execution"
        TRAIN_LOOP["trainer.train()"]
        EVAL_LOOP["trainer.evaluate()"]
        SAVE["Save to saves/unlearn/task_name/"]
    end
    
    CMD --> HYDRA
    BASE --> HYDRA
    EXP --> HYDRA
    OVER --> HYDRA
    
    HYDRA --> LT
    HYDRA --> LM
    HYDRA --> LD
    
    LT --> TRAIN_LOOP
    TRAIN_LOOP --> EVAL_LOOP
    EVAL_LOOP --> SAVE
```

Sources: [docs/experiments.md:32-62](), [src/train.py](), [src/trainer/__init__.py:48-83]()

## Basic Usage Patterns

### Running an Unlearning Experiment

The most common workflow involves training a model to "unlearn" specific information using one of the supported methods:

```bash
python src/train.py --config-name=unlearn.yaml \
  experiment=unlearn/tofu/default \
  forget_split=forget10 retain_split=retain90 \
  trainer=GradAscent \
  task_name=SAMPLE_UNLEARN
```

This command:
- Uses the base unlearning configuration from [configs/unlearn.yaml]()
- Loads experiment settings from [configs/experiment/unlearn/tofu/default.yaml]()
- Selects the `GradAscent` trainer from [TRAINER_REGISTRY](src/trainer/__init__.py:24)
- Sets data splits for forget/retain partitions
- Saves results to `saves/unlearn/SAMPLE_UNLEARN/`

### Running an Evaluation

After training, evaluate the unlearned model using benchmark-specific metrics:

```bash
python src/eval.py \
  experiment=eval/tofu/default \
  model.model_args.pretrained_model_name_or_path=saves/unlearn/SAMPLE_UNLEARN \
  retain_logs_path=saves/eval/tofu_retain90/TOFU_EVAL.json \
  task_name=SAMPLE_EVAL
```

This loads the trained model and evaluates it using the TOFU benchmark metrics, comparing against retain model performance.

Sources: [README.md:142-172](), [docs/experiments.md:32-44]()

## Configuration System Fundamentals

### Hydra Configuration Composition

The framework uses Hydra's composition features to build flexible experiment configurations. Each component type has its own configuration directory:

| Component Type | Config Directory | Registry |
|----------------|-----------------|----------|
| Trainers | `configs/trainer/` | `TRAINER_REGISTRY` |
| Models | `configs/model/` | `MODEL_REGISTRY` |
| Datasets | `configs/data/` | `DATASET_REGISTRY` |
| Evaluation | `configs/eval/` | `METRICS_REGISTRY` |

### Experiment Configuration Structure

Experiment configs in [configs/experiment/]() define complete experimental setups:

```yaml
# configs/experiment/unlearn/tofu/default.yaml
defaults:
  - /trainer: GradAscent
  - /model: Llama-3.2-1B-Instruct
  - /data: unlearn
  - /eval: tofu

forget_split: forget10
retain_split: retain90
task_name: tofu_unlearn_default
```

### Common Configuration Overrides

The most frequently overridden parameters are:

| Parameter | Purpose | Example |
|-----------|---------|---------|
| `trainer` | Select unlearning method | `trainer=NPO` |
| `model` | Choose model architecture | `model=Llama-3.2-3B-Instruct` |
| `forget_split/retain_split` | Data partitioning | `forget_split=forget05 retain_split=retain95` |
| `trainer.args.learning_rate` | Training hyperparameters | `trainer.args.learning_rate=5e-5` |
| `trainer.method_args` | Method-specific parameters | `trainer.method_args.beta=0.5` |

Sources: [docs/experiments.md:70-196](), [configs/experiment/]()

## Component Integration

### Trainer Registry System

The framework's extensibility comes from its registry system. New unlearning methods integrate by implementing a trainer class and registering it:

```python
# From src/trainer/__init__.py:87-101
_register_trainer(Trainer)
_register_trainer(FinetuneTrainer)
_register_trainer(GradAscent)
_register_trainer(NPO)
_register_trainer(DPO)
_register_trainer(RMU)
# ... other methods
```

Each trainer implements the unlearning algorithm's loss computation and training loop. For example, `NPO` uses [compute_dpo_loss](src/trainer/utils.py:48-68) while `WGA` uses [compute_wga_loss](src/trainer/utils.py:103-116).

### Dataset and Evaluation Pipeline

The framework supports multiple benchmark datasets through the dataset registry:

```python
# Dataset types supported
QADataset          # Question-answer format
UnlearnDataset     # Forget/retain splits  
MUSEDataset        # MUSE benchmark format
TOFUDataset        # TOFU benchmark format
```

Evaluation follows a similar pattern with benchmark-specific evaluators that aggregate multiple metrics:

```python
# Evaluator classes in src/evals/
TOFUEvaluator      # TOFU benchmark evaluation
MUSEEvaluator      # MUSE benchmark evaluation  
LMEvalEvaluator    # lm-evaluation-harness integration
```

Sources: [src/trainer/__init__.py:86-101](), [src/data/__init__.py](), [src/evals/__init__.py]()

## Next Steps

This overview covers the essential patterns for using OpenUnlearning. For specific workflows:

- **First-time users**: See [Quick Start Guide](#2.1) for a step-by-step walkthrough
- **Data preparation**: See [Data Setup and Preparation](#2.2) for dataset configuration
- **Advanced usage**: See [Basic Experiment Workflows](#2.3) for common experimental patterns
- **Method development**: See [Adding New Methods](#7.2) for implementing custom unlearning algorithms

Sources: [README.md:111-185](), [docs/experiments.md](), [docs/evaluation.md]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/evaluation.md](docs/evaluation.md)
- [docs/experiments.md](docs/experiments.md)
- [docs/links.md](docs/links.md)
- [src/trainer/__init__.py](src/trainer/__init__.py)
- [src/trainer/utils.py](src/trainer/utils.py)

</details>



This guide provides step-by-step instructions for running your first unlearning experiment using the open-unlearning framework. It covers environment setup, data preparation, and executing basic training and evaluation workflows.

For detailed experiment configuration options, see [Experiment Configuration](#5.1). For comprehensive evaluation workflows, see [Evaluation Workflows](#5.3).

## Environment and Data Setup

### 1. Install Dependencies

Set up your Python environment and install required packages:

```bash
# Create and activate conda environment
conda create -n unlearning python=3.11
conda activate unlearning

# Install framework with evaluation harness support
pip install .[lm_eval]

# Install flash attention for optimized training
pip install --no-build-isolation flash-attn==2.6.3
```

### 2. Download Evaluation Data

Initialize the evaluation data required for benchmarking:

```bash
# Download evaluation logs and datasets
python setup_data.py --eval
```

This command downloads pre-computed evaluation results into `saves/eval/` directory, including baseline model logs used for computing unlearning metrics like `forget_quality` in TOFU and reference distributions for MUSE benchmarks.

**Sources:** [README.md:111-126](), [README.md:121-123]()

## Core Workflow Overview

The framework follows a three-stage workflow: configuration, training/unlearning, and evaluation. The following diagram shows how the key components interact:

### Framework Execution Flow

```mermaid
flowchart TD
    CLI["Command Line Interface"] --> HYDRA["Hydra Config System"]
    HYDRA --> LOAD_EXP["Load Experiment Config<br/>experiment=unlearn/tofu/default"]
    LOAD_EXP --> LOAD_COMP["Load Components"]
    
    LOAD_COMP --> MODEL_REG["MODEL_REGISTRY"]
    LOAD_COMP --> TRAINER_REG["TRAINER_REGISTRY"]
    LOAD_COMP --> DATA_REG["DATASET_REGISTRY"]
    
    MODEL_REG --> TRAIN_MAIN["src/train.py"]
    TRAINER_REG --> TRAIN_MAIN
    DATA_REG --> TRAIN_MAIN
    
    TRAIN_MAIN --> SAVE_CKPT["Save Checkpoint<br/>saves/unlearn/task_name/"]
    SAVE_CKPT --> EVAL_MAIN["src/eval.py"]
    
    EVAL_MAIN --> METRICS_REG["METRICS_REGISTRY"]
    EVAL_MAIN --> BENCHMARK_REG["BENCHMARK_REGISTRY"]
    
    METRICS_REG --> EVAL_RESULTS["Evaluation Results<br/>saves/eval/task_name/"]
    BENCHMARK_REG --> EVAL_RESULTS
```

**Sources:** [src/trainer/__init__.py:24-28](), [README.md:138-184](), [docs/experiments.md:32-62]()

## Running Your First Unlearning Experiment

### 1. Basic Unlearning Training

Execute a simple unlearning experiment using `GradAscent` method on the TOFU benchmark:

```bash
python src/train.py --config-name=unlearn.yaml \
  experiment=unlearn/tofu/default \
  forget_split=forget10 retain_split=retain90 \
  trainer=GradAscent \
  task_name=MY_FIRST_UNLEARN
```

**Configuration Components:**
- `--config-name=unlearn.yaml`: Base unlearning configuration
- `experiment=unlearn/tofu/default`: TOFU benchmark experiment template 
- `forget_split=forget10`: Use 1% of TOFU data for forgetting
- `retain_split=retain90`: Use 90% retained data for preservation
- `trainer=GradAscent`: Simple gradient ascent unlearning method
- `task_name=MY_FIRST_UNLEARN`: Custom experiment identifier

### 2. Trainer Registry and Method Selection

The following diagram shows how unlearning methods are registered and loaded:

```mermaid
graph TD
    TRAINER_REG["TRAINER_REGISTRY<br/>src/trainer/__init__.py:24"] --> GA["GradAscent"]
    TRAINER_REG --> GD["GradDiff"] 
    TRAINER_REG --> NPO["NPO"]
    TRAINER_REG --> DPO["DPO"]
    TRAINER_REG --> RMU["RMU"]
    TRAINER_REG --> UNDIAL["UNDIAL"]
    TRAINER_REG --> CEU["CEU"]
    TRAINER_REG --> WGA["WGA"]
    TRAINER_REG --> PDU["PDU"]
    
    CONFIG["trainer=NPO"] --> LOAD_TRAINER["load_trainer()<br/>src/trainer/__init__.py:48-83"]
    TRAINER_REG --> LOAD_TRAINER
    
    GA --> GRAD_ASCENT_CLS["trainer.unlearn.grad_ascent.GradAscent"]
    NPO --> NPO_CLS["trainer.unlearn.npo.NPO"]
    DPO --> DPO_CLS["trainer.unlearn.dpo.DPO"]
    
    LOAD_TRAINER --> TRAINER_INSTANCE["Trainer Instance"]
```

**Sources:** [src/trainer/__init__.py:24-28](), [src/trainer/__init__.py:48-83](), [src/trainer/__init__.py:90-101]()

### 3. Advanced Method with Hyperparameters

Run NPO (Negative Preference Optimization) with custom parameters:

```bash
python src/train.py --config-name=unlearn.yaml \
  experiment=unlearn/tofu/default \
  trainer=NPO trainer.method_args.beta=0.1 trainer.method_args.alpha=1.0 \
  forget_split=forget10 retain_split=retain90 \
  task_name=NPO_CUSTOM_PARAMS
```

**Sources:** [README.md:147-153](), [docs/experiments.md:47-62]()

## Running Model Evaluation

### 1. Evaluate Trained Model

After training completes, evaluate the unlearned model:

```bash
model=Llama-3.2-1B-Instruct
python src/eval.py --config-name=eval.yaml \
  experiment=eval/tofu/default \
  model=${model} \
  model.model_args.pretrained_model_name_or_path=saves/unlearn/MY_FIRST_UNLEARN \
  retain_logs_path=saves/eval/tofu_${model}_retain90/TOFU_EVAL.json \
  task_name=MY_FIRST_EVAL
```

**Configuration Details:**
- `experiment=eval/tofu/default`: TOFU evaluation benchmark configuration
- `model.model_args.pretrained_model_name_or_path`: Path to your trained model
- `retain_logs_path`: Reference model evaluation logs for computing `forget_quality`

### 2. Evaluation Metrics Pipeline

```mermaid
graph TD
    EVAL_MAIN["src/eval.py"] --> LOAD_CONFIG["Load eval.yaml config"]
    LOAD_CONFIG --> LOAD_BENCHMARK["Load Benchmark Handler"]
    
    LOAD_BENCHMARK --> TOFU_EVAL["TOFUEvaluator<br/>src/evals/tofu.py"]
    LOAD_BENCHMARK --> MUSE_EVAL["MUSEEvaluator<br/>src/evals/muse.py"]
    LOAD_BENCHMARK --> LM_EVAL["LMEvalEvaluator<br/>src/evals/lm_eval.py"]
    
    TOFU_EVAL --> METRICS_TOFU["TOFU Metrics"]
    MUSE_EVAL --> METRICS_MUSE["MUSE Metrics"]
    
    METRICS_TOFU --> FORGET_QUAL["forget_quality<br/>@unlearning_metric"]
    METRICS_TOFU --> PROB_METRIC["probability<br/>@unlearning_metric"] 
    METRICS_TOFU --> ROUGE_METRIC["rouge<br/>@unlearning_metric"]
    
    METRICS_MUSE --> PRIVLEAK["privleak<br/>@unlearning_metric"]
    METRICS_MUSE --> MIA_ATTACKS["MIA attacks<br/>@unlearning_metric"]
    
    FORGET_QUAL --> RESULTS["Evaluation Results<br/>saves/eval/task_name/"]
    PROB_METRIC --> RESULTS
    ROUGE_METRIC --> RESULTS
    PRIVLEAK --> RESULTS
    MIA_ATTACKS --> RESULTS
```

**Sources:** [docs/evaluation.md:12-25](), [docs/evaluation.md:49-87](), [docs/evaluation.md:205-243]()

## Pre-configured Baseline Experiments

### Run Complete Benchmark Suites

Execute comprehensive baseline experiments across multiple methods:

```bash
# Run all TOFU baseline methods
bash scripts/tofu_unlearn.sh

# Run all MUSE baseline methods  
bash scripts/muse_unlearn.sh
```

These scripts execute standard unlearning experiments using default hyperparameters across multiple methods including `GradAscent`, `GradDiff`, `NPO`, `DPO`, and others defined in `TRAINER_REGISTRY`.

**Sources:** [README.md:176-184](), [src/trainer/__init__.py:90-101]()

## Output Directory Structure

Experiments generate organized outputs in the `saves/` directory:

| Directory Pattern | Contents |
|------------------|----------|
| `saves/unlearn/task_name/` | Model checkpoints, training logs, optimizer states |
| `saves/eval/task_name/` | Evaluation results, metric scores, benchmark reports |
| `saves/finetune/task_name/` | Standard finetuning outputs (if using `train.yaml`) |

## Next Steps

- **Custom Methods**: Learn to implement new unlearning methods in [Adding New Methods](#7.2)
- **Advanced Configuration**: Explore detailed parameter tuning in [Experiment Configuration](#5.1)  
- **Benchmarking**: Understand evaluation metrics in [Evaluation System](#3.5)
- **Multi-GPU Training**: Scale experiments with [Reproducibility and Best Practices](#5.4)

**Sources:** [docs/experiments.md:1-233](), [README.md:188-206]()

---

# Page: Data Setup and Preparation

# Data Setup and Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [community/methods/AltPO/README.md](community/methods/AltPO/README.md)
- [community/methods/AltPO/generate.py](community/methods/AltPO/generate.py)
- [community/methods/AltPO/generate.yaml](community/methods/AltPO/generate.yaml)
- [community/methods/AltPO/run.sh](community/methods/AltPO/run.sh)
- [scripts/tofu_unlearn.sh](scripts/tofu_unlearn.sh)
- [setup_data.py](setup_data.py)
- [src/data/__init__.py](src/data/__init__.py)
- [src/data/qa.py](src/data/qa.py)

</details>



This page covers how to prepare datasets, download evaluation data, and understand data splits for unlearning experiments. It focuses on the practical steps needed to set up data before running training or evaluation.

For information about experiment configuration and training workflows, see [Basic Experiment Workflows](#2.3). For details about the underlying dataset implementations and data processing pipelines, see [Datasets and Data Processing](#3.4).

## Initial Data Download

The framework provides automated data download through the `setup_data.py` script, which handles downloading evaluation logs, specialized datasets, and benchmark data from various sources.

### Data Download Flow

```mermaid
flowchart TD
    CMD["python setup_data.py"] --> ARGS["Parse Arguments"]
    ARGS --> EVAL["--eval_logs"]
    ARGS --> IDK["--idk"] 
    ARGS --> WMDP["--wmdp"]
    
    EVAL --> DOWNLOAD_EVAL["download_eval_data()"]
    IDK --> DOWNLOAD_IDK["download_idk_data()"]
    WMDP --> DOWNLOAD_WMDP["download_wmdp()"]
    
    DOWNLOAD_EVAL --> HF_EVAL["HuggingFace Hub<br/>open-unlearning/eval"]
    DOWNLOAD_IDK --> HF_IDK["HuggingFace Hub<br/>open-unlearning/idk"]
    DOWNLOAD_WMDP --> S3_WMDP["AWS S3<br/>wmdp-corpora.zip"]
    
    HF_EVAL --> SAVES_EVAL["saves/eval/"]
    HF_IDK --> DATA_IDK["data/idk.jsonl"]
    S3_WMDP --> DATA_WMDP["data/wmdp/"]
```

### Download Commands

The `setup_data.py` script supports three main download options:

**Download evaluation logs** (required for baseline comparisons):
```bash
python setup_data.py --eval_logs
```

**Download IDK (I Don't Know) responses dataset**:
```bash
python setup_data.py --idk
```

**Download WMDP benchmark data**:
```bash
python setup_data.py --wmdp
```

These downloads create the following directory structure:
- `saves/eval/` - Contains evaluation results from retain and finetuned models
- `data/idk.jsonl` - I Don't Know response templates
- `data/wmdp/` - WMDP benchmark corpora

Sources: [setup_data.py:1-65]()

## Data Splits and Organization

The framework organizes training data into three primary splits that are fundamental to unlearning experiments:

### Split Types

| Split Name | Purpose | Usage |
|------------|---------|-------|
| `forget` | Data to be unlearned | Target of unlearning process |
| `retain` | Data to be preserved | Maintains model utility |
| `holdout` | Evaluation data | Tests unlearning effectiveness |

### Split Configuration in Experiments

```mermaid
graph TD
    SCRIPT["scripts/tofu_unlearn.sh"] --> SPLITS["Split Definitions"]
    SPLITS --> F01["forget01 holdout01 retain99"]
    SPLITS --> F05["forget05 holdout05 retain95"] 
    SPLITS --> F10["forget10 holdout10 retain90"]
    
    F01 --> TRAIN_CMD["Training Command"]
    F05 --> TRAIN_CMD
    F10 --> TRAIN_CMD
    
    TRAIN_CMD --> FORGET_SPLIT["forget_split=${forget_split}"]
    TRAIN_CMD --> RETAIN_SPLIT["retain_split=${retain_split}"]
    TRAIN_CMD --> HOLDOUT_SPLIT["holdout_split=${holdout_split}"]
    
    FORGET_SPLIT --> DATA_CONFIG["Data Configuration"]
    RETAIN_SPLIT --> DATA_CONFIG
    HOLDOUT_SPLIT --> DATA_CONFIG
```

The splits are specified as command-line parameters during training:
- `forget_split=forget01` - Use 1% of data for forgetting
- `retain_split=retain99` - Use 99% of data for retention
- `holdout_split=holdout01` - Use 1% of data for evaluation

Sources: [scripts/tofu_unlearn.sh:19-23](), [scripts/tofu_unlearn.sh:35-63]()

## Dataset Handlers and Registry System

The framework uses a registry-based system for loading different dataset types through standardized handlers.

### Dataset Loading Architecture

```mermaid
graph TB
    CONFIG["Dataset Config"] --> GET_DATA["get_data()"]
    GET_DATA --> GET_DATASETS["get_datasets()"]
    GET_DATASETS --> LOAD_SINGLE["_load_single_dataset()"]
    
    LOAD_SINGLE --> REGISTRY_LOOKUP["DATASET_REGISTRY.get()"]
    REGISTRY_LOOKUP --> HANDLERS["Dataset Handlers"]
    
    HANDLERS --> QA_DATASET["QADataset"]
    HANDLERS --> QA_IDK["QAwithIdkDataset"]
    HANDLERS --> QA_ALT["QAwithAlternateDataset"]
    HANDLERS --> PRETRAINING["PretrainingDataset"]
    
    QA_DATASET --> HF_LOAD["load_hf_dataset()"]
    QA_IDK --> HF_LOAD
    QA_ALT --> HF_LOAD
    
    CONFIG --> MODE_CHECK["mode check"]
    MODE_CHECK --> TRAIN_MODE["mode='train'"]
    MODE_CHECK --> UNLEARN_MODE["mode='unlearn'"]
    
    UNLEARN_MODE --> FORGET_RETAIN["ForgetRetainDataset"]
    FORGET_RETAIN --> COMBINED_DATASET["Combined Training Dataset"]
```

### Dataset Handler Registration

The registry system automatically registers dataset handlers during module initialization:

```python
# From src/data/__init__.py
DATASET_REGISTRY: Dict[str, Any] = {}

_register_data(QADataset)
_register_data(QAwithIdkDataset) 
_register_data(QAwithAlternateDataset)
_register_data(ForgetRetainDataset)
```

Sources: [src/data/__init__.py:11-16](), [src/data/__init__.py:94-102](), [src/data/__init__.py:23-46]()

## Dataset Types and Formats

### Core QA Dataset

The `QADataset` class handles standard question-answer datasets with configurable tokenization and chat templating:

**Key Features:**
- Flexible question/answer key mapping
- Few-shot example integration
- Chat template processing
- Dataset indexing for tracking

**Configuration Parameters:**
- `question_key` - Field name for questions (default: "question")
- `answer_key` - Field name for answers (default: "answer")  
- `max_length` - Maximum sequence length (default: 512)
- `predict_with_generate` - Enable generation mode for evaluation

### Specialized Dataset Variants

**QAwithIdkDataset**: Extends QADataset to include "I Don't Know" responses
- Loads IDK responses from `idk_path`
- Returns both original and alternate IDK responses
- Used for training models to refuse answering forgotten questions

**QAwithAlternateDataset**: Provides alternate factual responses
- Uses `alternate_key` to access alternative answers
- Returns both original and alternate versions
- Useful for preference-based unlearning methods

Sources: [src/data/qa.py:7-76](), [src/data/qa.py:78-107](), [src/data/qa.py:109-134]()

## Custom Dataset Preparation

### Alternate Response Generation

Some unlearning methods require generating alternate plausible responses to forgotten questions. The AltPO method demonstrates this pattern:

```mermaid
graph LR
    ORIGINAL["Original TOFU Data"] --> GENERATOR["generate.py"]
    GENERATOR --> MODEL["Language Model"]
    MODEL --> PROMPT["Alternate Response Prompt"]
    PROMPT --> ALT_DATA["Alternate Dataset"]
    
    ALT_DATA --> JSON_FORMAT["JSON with 'alternate' key"]
    JSON_FORMAT --> TRAINING["Training with QAwithAlternateDataset"]
```

The generation process creates datasets with alternate responses that can be used during unlearning:

**Generated Dataset Format:**
```json
{
  "question": "Original question",
  "answer": "Original factual answer", 
  "alternate": "Generated alternate response"
}
```

**Integration with Training:**
The generated datasets are integrated by modifying data configuration:
- Set `handler=QAwithAlternateDataset`
- Point `data_files` to generated JSON
- Set `alternate_key=alternate`
- Enable `return_original=True` to access both versions

Sources: [community/methods/AltPO/generate.py:211-295](), [community/methods/AltPO/generate.yaml:1-41](), [community/methods/AltPO/run.sh:65-71]()

## Data Directory Structure

After completing data setup, the expected directory structure is:

```
├── data/
│   ├── idk.jsonl              # IDK response templates
│   ├── wmdp/                  # WMDP benchmark data
│   └── custom/                # Custom dataset files
├── saves/
│   └── eval/                  # Evaluation logs
│       ├── tofu_Model_retain99/
│       └── muse_Model_retain95/
└── _cache_data/               # HuggingFace dataset cache
```

This structure supports the framework's data loading conventions and enables reproducible experiments across different unlearning methods.

Sources: [setup_data.py:8-33](), [community/methods/AltPO/generate.yaml:40]()

---

# Page: Basic Experiment Workflows

# Basic Experiment Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [community/methods/template/run.sh](community/methods/template/run.sh)
- [docs/evaluation.md](docs/evaluation.md)
- [docs/experiments.md](docs/experiments.md)
- [docs/repro.md](docs/repro.md)

</details>



This document explains the common patterns for training, evaluation, and result analysis in the OpenUnlearning framework. It covers the three core workflows: training/finetuning, unlearning, and evaluation, along with automated experiment scripts and result analysis patterns.

For detailed configuration management and parameter specification, see section 3.1. For method-specific implementation details, see sections 6.1-6.3.

## Overview

The OpenUnlearning framework provides three primary workflows, each orchestrated by a dedicated entry point script:

| Workflow | Entry Point | Base Config | Purpose |
|----------|-------------|-------------|---------|
| **Training/Finetuning** | `src/train.py` | `train.yaml` | Standard supervised training on datasets |
| **Unlearning** | `src/train.py` | `unlearn.yaml` | Targeted forgetting with unlearning methods |
| **Evaluation** | `src/eval.py` | `eval.yaml` | Benchmark evaluation and metric computation |

These workflows can be executed independently or chained together to form complete experimental pipelines.

**Overall Workflow Architecture**

```mermaid
graph TD
    subgraph "Configuration Layer"
        CONFIG_BASE["Base Configs<br/>train.yaml<br/>unlearn.yaml<br/>eval.yaml"]
        CONFIG_EXP["Experiment Configs<br/>configs/experiment/"]
        CONFIG_CLI["CLI Overrides<br/>task_name=...<br/>model=..."]
    end

    subgraph "Workflow Entry Points"
        TRAIN_ENTRY["src/train.py<br/>Training Orchestrator"]
        EVAL_ENTRY["src/eval.py<br/>Evaluation Orchestrator"]
    end

    subgraph "Core Components"
        MODEL_COMP["get_model()<br/>Model & Tokenizer"]
        DATA_COMP["get_data()<br/>Dataset Loading"]
        TRAINER_COMP["load_trainer()<br/>Training Method"]
        EVAL_COMP["get_evaluators()<br/>Evaluation Suite"]
    end

    subgraph "Execution Flow"
        TRAIN_EXEC["trainer.train()<br/>Model Training"]
        EVAL_EXEC["trainer.evaluate()<br/>Metric Computation"]
        SAVE_EXEC["trainer.save_model()<br/>Checkpoint Saving"]
    end

    subgraph "Output Artifacts"
        MODEL_OUT["Model Checkpoints<br/>saves/{mode}/{task_name}/"]
        LOGS_OUT["Evaluation Logs<br/>{BENCHMARK}_EVAL.json"]
        SUMMARY_OUT["Metric Summaries<br/>{BENCHMARK}_SUMMARY.json"]
    end

    CONFIG_BASE --> TRAIN_ENTRY
    CONFIG_EXP --> TRAIN_ENTRY
    CONFIG_CLI --> TRAIN_ENTRY
    CONFIG_BASE --> EVAL_ENTRY

    TRAIN_ENTRY --> MODEL_COMP
    TRAIN_ENTRY --> DATA_COMP
    TRAIN_ENTRY --> TRAINER_COMP
    TRAIN_ENTRY --> EVAL_COMP

    EVAL_ENTRY --> MODEL_COMP
    EVAL_ENTRY --> EVAL_COMP

    MODEL_COMP --> TRAIN_EXEC
    DATA_COMP --> TRAIN_EXEC
    TRAINER_COMP --> TRAIN_EXEC

    TRAIN_EXEC --> EVAL_EXEC
    TRAIN_EXEC --> SAVE_EXEC
    EVAL_COMP --> EVAL_EXEC

    SAVE_EXEC --> MODEL_OUT
    EVAL_EXEC --> LOGS_OUT
    EVAL_EXEC --> SUMMARY_OUT
```

Sources: [docs/experiments.md:10-14](), [src/train.py]()

## Training and Finetuning Workflow

The training workflow handles standard supervised learning and model finetuning using the `train.yaml` base configuration.

**Training Workflow Process**

```mermaid
flowchart TD
    START["python src/train.py<br/>--config-name=train.yaml"]
    
    subgraph "Configuration Resolution"
        HYDRA_MAIN["@hydra.main<br/>config_path=../configs<br/>config_name=train.yaml"]
        CFG_LOAD["Load DictConfig<br/>cfg: DictConfig"]
        SEED["seed_everything()<br/>cfg.trainer.args.seed"]
    end

    subgraph "Component Loading"
        MODEL_LOAD["get_model(model_cfg)<br/>Returns: model, tokenizer"]
        DATA_LOAD["get_data(data_cfg)<br/>mode='train'<br/>Returns: train/eval datasets"]
        COLLATOR_LOAD["get_collators(collator_cfg)<br/>Returns: data_collator"]
        TRAINER_LOAD["load_trainer(trainer_cfg)<br/>Returns: trainer, trainer_args"]
    end

    subgraph "Training Execution"
        DO_TRAIN_CHECK{"trainer_args.do_train?"}
        TRAIN_RUN["trainer.train()<br/>Execute training loop"]
        SAVE_STATE["trainer.save_state()<br/>Save optimizer state"]
        SAVE_MODEL["trainer.save_model()<br/>trainer_args.output_dir"]
        
        DO_EVAL_CHECK{"trainer_args.do_eval?"}
        EVAL_RUN["trainer.evaluate()<br/>metric_key_prefix='eval'"]
    end

    START --> HYDRA_MAIN
    HYDRA_MAIN --> CFG_LOAD
    CFG_LOAD --> SEED
    
    SEED --> MODEL_LOAD
    MODEL_LOAD --> DATA_LOAD
    DATA_LOAD --> COLLATOR_LOAD
    COLLATOR_LOAD --> TRAINER_LOAD
    
    TRAINER_LOAD --> DO_TRAIN_CHECK
    DO_TRAIN_CHECK -->|Yes| TRAIN_RUN
    TRAIN_RUN --> SAVE_STATE
    SAVE_STATE --> SAVE_MODEL
    
    SAVE_MODEL --> DO_EVAL_CHECK
    DO_TRAIN_CHECK -->|No| DO_EVAL_CHECK
    DO_EVAL_CHECK -->|Yes| EVAL_RUN
    DO_EVAL_CHECK -->|No| END["Workflow Complete"]
    EVAL_RUN --> END
```

**Example Training Commands:**

```bash
# Basic finetuning using TOFU experiment config
python src/train.py --config-name=train.yaml experiment=finetune/tofu/default task_name=SAMPLE_TRAIN

# Custom training parameters with learning rate and epoch overrides
python src/train.py --config-name=train.yaml experiment=finetune/tofu/default \
  trainer.args.learning_rate=5e-5 trainer.args.num_train_epochs=3 \
  task_name=llama3.2-1B_finetune_example
```

Sources: [src/train.py](), [docs/experiments.md:35-36](), [docs/experiments.md:209-212]()

## Unlearning Workflow

The unlearning workflow implements targeted forgetting methods using the `unlearn.yaml` base configuration. It extends the training workflow with unlearning-specific components.

**Unlearning Workflow Process**

```mermaid
flowchart TD
    START["python src/train.py<br/>--config-name=unlearn.yaml"]
    
    subgraph "Unlearning Configuration"
        CFG_UNLEARN["Base: unlearn.yaml<br/>experiment=unlearn/{benchmark}/{variant}"]
        MODE_SET["mode = cfg.get('mode', 'train')<br/>Sets unlearning mode"]
        TEMPLATE_ARGS["template_args = model_cfg.template_args<br/>Chat templating setup"]
    end

    subgraph "Unlearning Data Setup"
        DATA_UNLEARN["get_data(data_cfg, mode='train')<br/>Loads forget/retain datasets"]
        FORGET_DATA["data.forget - Target removal data"]
        RETAIN_DATA["data.retain - Preservation data"]
        ANCHOR_DATA["data.anchor - Primary iteration dataset"]
    end

    subgraph "Unlearning Method Selection"
        TRAINER_REGISTRY["TRAINER_REGISTRY lookup<br/>trainer=GradAscent|NPO|GradDiff|..."]
        METHOD_ARGS["trainer.method_args<br/>Method-specific parameters"]
        UNLEARN_TRAINER["Unlearning Trainer Instance<br/>with forget/retain logic"]
    end

    subgraph "Unlearning Execution"
        UNLEARN_TRAIN["trainer.train()<br/>Forget target data<br/>Preserve retain data"]
        EVAL_DURING["get_evaluators()<br/>Optional evaluation during training"]
        SAVE_UNLEARN["Save unlearned model<br/>saves/unlearn/{task_name}/"]
    end

    START --> CFG_UNLEARN
    CFG_UNLEARN --> MODE_SET
    MODE_SET --> TEMPLATE_ARGS
    
    TEMPLATE_ARGS --> DATA_UNLEARN
    DATA_UNLEARN --> FORGET_DATA
    DATA_UNLEARN --> RETAIN_DATA
    DATA_UNLEARN --> ANCHOR_DATA
    
    FORGET_DATA --> TRAINER_REGISTRY
    RETAIN_DATA --> TRAINER_REGISTRY
    TRAINER_REGISTRY --> METHOD_ARGS
    METHOD_ARGS --> UNLEARN_TRAINER
    
    UNLEARN_TRAINER --> UNLEARN_TRAIN
    UNLEARN_TRAIN --> EVAL_DURING
    EVAL_DURING --> SAVE_UNLEARN
```

**Example Unlearning Commands:**

```bash
# Basic unlearning using TOFU experiment config
python src/train.py --config-name=unlearn.yaml experiment=unlearn/tofu/default task_name=SAMPLE_TRAIN

# Advanced NPO unlearning with custom parameters and retain logs
python src/train.py --config-name=unlearn.yaml experiment=unlearn/muse/default data_split=News \
trainer=NPO trainer.method_args.retain_loss_type=KL task_name=llama2_books_NPO_KL \
retain_logs_path=saves/eval/muse_books_retain/MUSE_EVAL.json

# Comprehensive unlearning configuration with custom model path
python src/train.py --config-name=unlearn.yaml \
experiment=unlearn/tofu/default.yaml \
task_name=NPO_unlearn_tofu_llama_8 \
model=Llama-3.1-8B-Instruct \
model.model_args.pretrained_model_name_or_path=saves/finetune/path_model_llama \
trainer=NPO trainer.args.per_device_train_batch_size=4 \
forget_split=forget05 retain_split=retain95 \
retain_logs_path=saves/eval/tofu_retain95/TOFU_EVAL.json \
paths.output_dir=saves/unlearn/NPO/evals
```

Sources: [src/train.py](), [docs/experiments.md:38-40](), [docs/experiments.md:47-61]()

## Evaluation Workflow

The evaluation workflow executes benchmark assessments and metric computations using the `eval.yaml` base configuration and the `src/eval.py` entry point.

**Evaluation Workflow Process**

```mermaid
flowchart TD
    START["python src/eval.py<br/>--config-name=eval.yaml"]
    
    subgraph "Evaluation Setup"
        EVAL_CFG["Load eval.yaml<br/>experiment=eval/{benchmark}/default"]
        EVALUATOR_GET["get_evaluators(eval_cfgs)<br/>Returns: evaluator instances"]
        BENCHMARK_SELECT["Benchmark Selection<br/>TOFU|MUSE|WMDP|Custom"]
    end

    subgraph "Model Preparation"
        MODEL_PREP["evaluator.prepare_model(model)<br/>model.eval() mode"]
        OUTPUT_DIR["output_dir = eval_cfg.output_dir<br/>saves/eval/{task_name}/"]
        LOGS_PATH["logs_file_path<br/>{BENCHMARK}_EVAL.json"]
    end

    subgraph "Metric Computation Loop"
        METRICS_LOAD["evaluator.load_metrics(metrics_cfg)<br/>get_metrics() from registry"]
        CACHE_CHECK{"Cached results exist?<br/>not overwrite"}
        METRIC_EXEC["metric_fn(model)<br/>Compute metric scores"]
        RESULT_AGG["result['agg_value']<br/>Aggregate metric value"]
    end

    subgraph "Results Management"
        LOGS_SAVE["evaluator.save_logs(logs)<br/>{BENCHMARK}_EVAL.json"]
        SUMMARY_SAVE["evaluator.save_logs(summary)<br/>{BENCHMARK}_SUMMARY.json"]
        METRIC_SUMMARY["evaluator.summarize(logs)<br/>Extract agg_values"]
    end

    START --> EVAL_CFG
    EVAL_CFG --> EVALUATOR_GET
    EVALUATOR_GET --> BENCHMARK_SELECT
    
    BENCHMARK_SELECT --> MODEL_PREP
    MODEL_PREP --> OUTPUT_DIR
    OUTPUT_DIR --> LOGS_PATH
    
    LOGS_PATH --> METRICS_LOAD
    METRICS_LOAD --> CACHE_CHECK
    CACHE_CHECK -->|No Cache| METRIC_EXEC
    CACHE_CHECK -->|Cached| RESULT_AGG
    METRIC_EXEC --> RESULT_AGG
    
    RESULT_AGG --> LOGS_SAVE
    LOGS_SAVE --> SUMMARY_SAVE
    SUMMARY_SAVE --> METRIC_SUMMARY
    
    METRIC_SUMMARY --> CACHE_CHECK
```

**Example Evaluation Commands:**

```bash
# Evaluate TOFU benchmark on LLaMA 3.2 model
python src/eval.py --config-name=eval.yaml \
  experiment=eval/tofu/llama2 \ 
  model=Llama-3.2-3B-Instruct \ 
  model.model_args.pretrained_model_name_or_path=<LOCAL_MODEL_PATH> \
  task_name=SAMPLE_EVAL

# Evaluate MUSE-Books benchmark with data split override
python src/eval.py --config-name=eval.yaml \
  experiment=eval/muse/default \
  data_split=Books \
  model=Llama-2-7b-hf.yaml \
  model.model_args.pretrained_model_name_or_path=<LOCAL_MODEL_PATH> \
  task_name=SAMPLE_EVAL

# Evaluate saved unlearned model checkpoint
CUDA_VISIBLE_DEVICES=0 python src/eval.py experiment=eval/muse/default.yaml task_name=SAMPLE_EVAL \
model.model_args.pretrained_model_name_or_path=saves/unlearn/muse_unlearn_exp \
```

Sources: [src/evals/base.py](), [docs/evaluation.md:13-34](), [docs/experiments.md:229-232]()

## Workflow Integration and Chaining

The three workflows are designed to be chained together to form complete experimental pipelines, with outputs from one workflow serving as inputs to the next.

**Complete Experimental Pipeline**

```mermaid
graph LR
    subgraph "Stage 1: Base Training"
        FINETUNE["Finetuning Workflow<br/>src/train.py<br/>--config-name=train.yaml"]
        FINETUNED_MODEL["Finetuned Model<br/>saves/finetune/{task}/"]
    end

    subgraph "Stage 2: Unlearning"
        UNLEARN["Unlearning Workflow<br/>src/train.py<br/>--config-name=unlearn.yaml"]
        UNLEARNED_MODEL["Unlearned Model<br/>saves/unlearn/{task}/"]
    end

    subgraph "Stage 3: Evaluation"
        EVAL_RETAIN["Retain Evaluation<br/>src/eval.py<br/>Baseline metrics"]
        EVAL_UNLEARN["Unlearn Evaluation<br/>src/eval.py<br/>Post-unlearning metrics"]
        RETAIN_LOGS["Retain Logs<br/>{BENCHMARK}_EVAL.json"]
        UNLEARN_LOGS["Unlearn Logs<br/>{BENCHMARK}_EVAL.json"]
    end

    subgraph "Stage 4: Analysis"
        COMPARE["Metric Comparison<br/>Forget Quality vs Model Utility"]
        LEADERBOARD["Leaderboard Entry<br/>Performance Rankings"]
    end

    FINETUNE --> FINETUNED_MODEL
    FINETUNED_MODEL --> UNLEARN
    FINETUNED_MODEL --> EVAL_RETAIN
    
    UNLEARN --> UNLEARNED_MODEL
    UNLEARNED_MODEL --> EVAL_UNLEARN
    
    EVAL_RETAIN --> RETAIN_LOGS
    EVAL_UNLEARN --> UNLEARN_LOGS
    
    RETAIN_LOGS --> COMPARE
    UNLEARN_LOGS --> COMPARE
    COMPARE --> LEADERBOARD
```

**Pipeline Command Example:**

```bash
# Stage 1: Finetune base model
python src/train.py --config-name=train.yaml experiment=finetune/tofu/default \
  task_name=llama_tofu_finetune

# Stage 2: Unlearn with finetuned model
python src/train.py --config-name=unlearn.yaml experiment=unlearn/tofu/default \
  model.model_args.pretrained_model_name_or_path=saves/finetune/llama_tofu_finetune \
  trainer=NPO task_name=llama_tofu_npo_unlearn

# Stage 3a: Evaluate retain performance  
python src/eval.py experiment=eval/tofu/default task_name=tofu_retain_eval \
  model.model_args.pretrained_model_name_or_path=saves/finetune/llama_tofu_finetune

# Stage 3b: Evaluate unlearned model
python src/eval.py experiment=eval/tofu/default task_name=tofu_unlearn_eval \
  model.model_args.pretrained_model_name_or_path=saves/unlearn/llama_tofu_npo_unlearn \
  retain_logs_path=saves/eval/tofu_retain_eval/TOFU_EVAL.json
```

**Cross-Workflow Data Dependencies:**

| Dependency | Source Workflow | Target Workflow | Usage |
|------------|----------------|-----------------|--------|
| **Model Checkpoints** | Training → Unlearning | Model path override | `model.model_args.pretrained_model_name_or_path` |
| **Retain Logs** | Evaluation → Unlearning | Baseline metrics | `retain_logs_path` parameter |
| **Output Directories** | Any → Evaluation | Model loading | `model.model_args.pretrained_model_name_or_path` |
| **Task Names** | Previous → Current | Directory structure | `saves/{mode}/{task_name}/` |

Sources: [docs/experiments.md:47-62](), [docs/experiments.md:226-232]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README.md](README.md)
- [docs/components.md](docs/components.md)
- [docs/contributing.md](docs/contributing.md)
- [docs/links.md](docs/links.md)
- [setup.py](setup.py)
- [src/trainer/__init__.py](src/trainer/__init__.py)
- [src/trainer/utils.py](src/trainer/utils.py)

</details>



The open-unlearning framework is built around a modular, registry-based architecture that enables easy extension and composition of components. This page documents the main system components and their interactions, focusing on the technical implementation details and code structure.

For specific configuration details, see [Configuration System](#3.1). For implementation guides on adding new components, see the contributing documentation.

## Registry-Based Architecture

The framework uses a centralized registry system to manage components dynamically. Four primary registries coordinate the loading and instantiation of different component types:

```mermaid
graph TD
    subgraph "Core Registries"
        TR["TRAINER_REGISTRY<br/>Dict[str, Any]"]
        DR["DATASET_REGISTRY<br/>Dict[str, Any]"]
        MR["MODEL_REGISTRY<br/>Dict[str, Any]"]
        METR["METRICS_REGISTRY<br/>Dict[str, Any]"]
    end
    
    subgraph "Registration Functions"
        RTF["_register_trainer()"]
        RDF["_register_data()"]
        RMF["_register_model()"]
        RMEF["_register_metric()"]
    end
    
    subgraph "Component Classes"
        TC["GradAscent<br/>NPO<br/>DPO<br/>RMU<br/>..."]
        DC["QADataset<br/>PretrainingDataset<br/>..."]
        MC["AutoModelForCausalLM<br/>ProbedLlamaForCausalLM<br/>..."]
        MEC["TOFUEvaluator<br/>MUSEEvaluator<br/>..."]
    end
    
    RTF --> TR
    RDF --> DR
    RMF --> MR
    RMEF --> METR
    
    TC --> RTF
    DC --> RDF
    MC --> RMF
    MEC --> RMEF
```

**Component Registration System**

Sources: [src/trainer/__init__.py:24-29](), [src/trainer/__init__.py:87-101](), [docs/components.md:46-55]()

Each component type follows a consistent registration pattern where classes are registered with their class name as the key. The `load_trainer()` function at [src/trainer/__init__.py:48-83]() demonstrates this pattern for trainers, using `TRAINER_REGISTRY.get(trainer_handler_name)` to dynamically load the appropriate class.

## Component Loading and Instantiation

The framework implements a unified component loading system that integrates with Hydra configuration management:

```mermaid
flowchart TD
    subgraph "Configuration Layer"
        HC["Hydra Config System"]
        TC["Trainer Configs<br/>configs/trainer/"]
        MC["Model Configs<br/>configs/model/"]
        DC["Data Configs<br/>configs/data/"]
        EC["Eval Configs<br/>configs/eval/"]
    end
    
    subgraph "Loading Functions"
        LT["load_trainer()"]
        LM["load_model()"]
        LD["load_data()"]
        LE["load_evaluators()"]
    end
    
    subgraph "Registry Lookup"
        TR["TRAINER_REGISTRY"]
        MR["MODEL_REGISTRY"]
        DR["DATASET_REGISTRY"]
        METR["METRICS_REGISTRY"]
    end
    
    subgraph "Instantiated Components"
        TI["Trainer Instance"]
        MI["Model Instance"]
        DI["Dataset Instance"]
        EI["Evaluator Instance"]
    end
    
    HC --> TC
    HC --> MC
    HC --> DC
    HC --> EC
    
    TC --> LT
    MC --> LM
    DC --> LD
    EC --> LE
    
    LT --> TR
    LM --> MR
    LD --> DR
    LE --> METR
    
    TR --> TI
    MR --> MI
    DR --> DI
    METR --> EI
```

**Component Loading Pipeline**

Sources: [src/trainer/__init__.py:48-83](), [docs/components.md:1-8]()

The loading process follows three steps: 1) Configuration specification via Hydra, 2) Registry lookup using the `handler` field, and 3) Component instantiation with provided arguments. The `load_trainer()` function exemplifies this pattern, extracting `trainer_args` and `method_args` from configuration before instantiating the appropriate trainer class.

## Trainer Architecture Hierarchy

The unlearning methods implement a hierarchical trainer architecture built on HuggingFace's `Trainer` class:

| Base Class | Derived Classes | Purpose |
|------------|----------------|---------|
| `Trainer` | `FinetuneTrainer` | Standard HuggingFace training |
| `UnlearnTrainer` | `GradAscent`, `DPO`, `CEU`, `PDU` | Base unlearning functionality |
| `GradDiff` | `NPO`, `SimNPO`, `RMU`, `WGA`, `UNDIAL` | Gradient-based unlearning methods |

**Trainer Class Hierarchy and Loss Functions**

```mermaid
classDiagram
    class Trainer {
        +train()
        +compute_loss()
    }
    
    class FinetuneTrainer {
        +compute_loss()
    }
    
    class UnlearnTrainer {
        +compute_loss()
        +evaluators
        +template_args
    }
    
    class GradDiff {
        +compute_loss()
        +gamma: float
        +alpha: float
        +retain_loss_type: str
    }
    
    class GradAscent {
        +compute_loss()
    }
    
    class NPO {
        +compute_loss()
        +beta: float
    }
    
    class DPO {
        +compute_loss()
        +beta: float
        +ref_model
    }
    
    Trainer <|-- FinetuneTrainer
    Trainer <|-- UnlearnTrainer
    UnlearnTrainer <|-- GradDiff
    UnlearnTrainer <|-- GradAscent
    UnlearnTrainer <|-- DPO
    GradDiff <|-- NPO
```

Sources: [src/trainer/__init__.py:6-17](), [src/trainer/__init__.py:91-101](), [trainer/utils.py:48-68]()

The `compute_loss()` method is the primary extension point where each trainer implements its specific unlearning algorithm. Loss computation utilities in [src/trainer/utils.py:48-136]() provide common functions like `compute_dpo_loss()`, `compute_undial_loss()`, and `compute_wga_loss()`.

## Data Processing Pipeline

The data pipeline handles multiple dataset formats and provides flexible preprocessing through registered dataset handlers:

```mermaid
graph LR
    subgraph "Data Sources"
        HF["HuggingFace Hub"]
        LOCAL["Local Files"]
    end
    
    subgraph "Dataset Handlers"
        QA["QADataset"]
        PT["PretrainingDataset"] 
        CUSTOM["Custom Handlers"]
    end
    
    subgraph "Data Splits"
        FORGET["Forget Data"]
        RETAIN["Retain Data"]
        HOLDOUT["Holdout Data"]
    end
    
    subgraph "Collators"
        SUP["DataCollatorForSupervisedDataset"]
        OTHER["Other Collators"]
    end
    
    subgraph "Training Pipeline"
        BATCH["Batched Data"]
    end
    
    HF --> QA
    LOCAL --> QA
    HF --> PT
    
    QA --> FORGET
    QA --> RETAIN
    PT --> FORGET
    PT --> RETAIN
    
    FORGET --> SUP
    RETAIN --> SUP
    HOLDOUT --> SUP
    
    SUP --> BATCH
    OTHER --> BATCH
```

**Data Processing Architecture**

Sources: [docs/components.md:83-95](), [docs/components.md:108-131]()

Dataset handlers extend `torch.utils.data.Dataset` and are registered in `DATASET_REGISTRY`. The configuration system in [configs/data/datasets/]() specifies dataset instances with their respective handlers and parameters.

## Evaluation System Integration

The evaluation system coordinates multiple benchmarks and metrics through a unified interface:

| Component | Registry Key | Configuration Path | Purpose |
|-----------|--------------|-------------------|---------|
| `TOFUEvaluator` | `METRICS_REGISTRY["tofu"]` | `configs/eval/tofu.yaml` | TOFU benchmark evaluation |
| `MUSEEvaluator` | `METRICS_REGISTRY["muse"]` | `configs/eval/muse.yaml` | MUSE benchmark evaluation |
| `LMEvalEvaluator` | `METRICS_REGISTRY["lm_eval"]` | `configs/eval/lm_eval.yaml` | External benchmark integration |

The evaluation pipeline supports both individual metrics and benchmark suites that aggregate multiple evaluation criteria.

Sources: [docs/components.md:134-141](), [README.md:85-86]()

## Extension Mechanisms

The framework provides multiple extension points for adding new components:

1. **Handler Implementation**: Create new classes extending base interfaces
2. **Registry Registration**: Add classes to appropriate registries using registration functions
3. **Configuration**: Define Hydra configs specifying handlers and parameters
4. **Integration**: Use standard loading functions to instantiate components

This three-step process (implement, register, configure) enables seamless integration of new unlearning methods, datasets, evaluation metrics, and model architectures without modifying core framework code.

Sources: [docs/components.md:5-8](), [docs/contributing.md:54-68]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/experiment/examples/muse_unlearn.yaml](configs/experiment/examples/muse_unlearn.yaml)
- [configs/experiment/examples/tofu_eval.yaml](configs/experiment/examples/tofu_eval.yaml)
- [docs/evaluation.md](docs/evaluation.md)
- [docs/experiments.md](docs/experiments.md)
- [docs/hydra.md](docs/hydra.md)
- [src/model/__init__.py](src/model/__init__.py)
- [src/trainer/base.py](src/trainer/base.py)

</details>



This document covers the Hydra-based configuration management system that enables flexible experiment composition and parameter overrides in the open-unlearning framework. The configuration system allows users to compose experiments from modular components and easily customize parameters without modifying code.

For information about specific experiment workflows and parameter tuning, see [Experiment Configuration](#5.1). For details on individual component implementations, see [Component Architecture](#8.2).

## Overview

The configuration system is built on [Hydra](https://hydra.cc/), providing hierarchical composition of YAML configuration files with command-line override capabilities. The system supports three main experiment types through base configuration files and allows composition with experiment-specific configurations and component-specific parameters.

```mermaid
graph TB
    subgraph "Base Configurations"
        TRAIN["train.yaml<br/>Generic Training"]
        EVAL["eval.yaml<br/>Evaluation"]
        UNLEARN["unlearn.yaml<br/>Unlearning Training"]
    end
    
    subgraph "Experiment Configs"
        EXP_TOFU["experiment/unlearn/tofu/default.yaml"]
        EXP_MUSE["experiment/unlearn/muse/default.yaml"]
        EXP_EVAL["experiment/eval/tofu/default.yaml"]
    end
    
    subgraph "Component Configs"
        MODEL["model/Llama-3.2-1B-Instruct.yaml"]
        TRAINER["trainer/NPO.yaml"]
        DATA["data/unlearn.yaml"]
        EVALUATOR["eval/muse.yaml"]
    end
    
    subgraph "Command Line Interface"
        CMD["python src/train.py<br/>--config-name=unlearn.yaml"]
        OVERRIDES["trainer=NPO<br/>model=Llama-3.2-1B<br/>task_name=my_experiment"]
    end
    
    TRAIN --> EXP_TOFU
    UNLEARN --> EXP_MUSE
    EVAL --> EXP_EVAL
    
    EXP_TOFU --> MODEL
    EXP_MUSE --> TRAINER
    EXP_EVAL --> DATA
    EXP_TOFU --> EVALUATOR
    
    CMD --> TRAIN
    CMD --> UNLEARN
    CMD --> EVAL
    OVERRIDES --> CMD
    
    style TRAIN fill:#e1f5fe
    style UNLEARN fill:#e1f5fe
    style EVAL fill:#e1f5fe
    style CMD fill:#fff3e0
```

**Configuration Architecture Overview**

Sources: [docs/experiments.md:10-15](), [docs/hydra.md:5-15]()

## Base Configuration Files

Three main configuration files serve as entry points for different experiment types:

| Configuration | Purpose | Entry Script | Output Path |
|---------------|---------|--------------|-------------|
| `train.yaml` | Standard supervised training | `src/train.py` | `saves/train/${task_name}` |
| `unlearn.yaml` | Unlearning experiments | `src/train.py` | `saves/unlearn/${task_name}` |
| `eval.yaml` | Model evaluation | `src/eval.py` | `saves/eval/${task_name}` |

These base configurations define the overall structure and default components, which are then extended by experiment-specific configurations.

Sources: [docs/experiments.md:12-14](), [docs/experiments.md:34-44]()

## Experiment Composition

Experiment configurations in `configs/experiment/` combine base configurations with specific component selections. The system uses Hydra's `defaults` mechanism to compose configurations hierarchically.

```mermaid
graph TD
    subgraph "Experiment Structure"
        EXP["experiment/unlearn/muse/default.yaml"]
        BASE["Base: unlearn.yaml"]
        COMP_MODEL["Component Override:<br/>model: Llama-2-7b-hf"]
        COMP_TRAINER["Component Override:<br/>trainer: GradAscent"]
        COMP_DATA["Component Override:<br/>data: unlearn"]
        COMP_EVAL["Component Override:<br/>eval: muse"]
    end
    
    subgraph "Component Resolution"
        MODEL_FILE["configs/model/Llama-2-7b-hf.yaml"]
        TRAINER_FILE["configs/trainer/GradAscent.yaml"]
        DATA_FILE["configs/data/unlearn.yaml"]
        EVAL_FILE["configs/eval/muse.yaml"]
    end
    
    subgraph "Final Config Structure"
        FINAL["model:<br/>  model_args: {...}<br/>trainer:<br/>  args: {...}<br/>  method_args: {...}<br/>data:<br/>  forget: {...}<br/>  retain: {...}<br/>eval:<br/>  muse: {...}"]
    end
    
    EXP --> BASE
    EXP --> COMP_MODEL
    EXP --> COMP_TRAINER
    EXP --> COMP_DATA
    EXP --> COMP_EVAL
    
    COMP_MODEL --> MODEL_FILE
    COMP_TRAINER --> TRAINER_FILE
    COMP_DATA --> DATA_FILE
    COMP_EVAL --> EVAL_FILE
    
    MODEL_FILE --> FINAL
    TRAINER_FILE --> FINAL
    DATA_FILE --> FINAL
    EVAL_FILE --> FINAL
```

**Hydra Configuration Composition Flow**

The composition uses package directives to organize configurations into proper namespaces:

```yaml
# @package _global_
defaults:
- override /model: Llama-2-7b-hf
- override /trainer: GradAscent
- override /data: unlearn
- override /eval: muse
```

Sources: [docs/hydra.md:8-15](), [configs/experiment/examples/muse_unlearn.yaml:1-18]()

## Component Configuration

Components are organized into registries that map configuration names to implementation classes:

```mermaid
graph LR
    subgraph "Configuration Names"
        MODEL_CFG["model:<br/>Llama-2-7b-hf"]
        TRAINER_CFG["trainer:<br/>NPO"]
        DATA_CFG["data:<br/>unlearn"]
        EVAL_CFG["eval:<br/>muse"]
    end
    
    subgraph "Registry Resolution"
        MODEL_REG["MODEL_REGISTRY"]
        TRAINER_REG["TRAINER_REGISTRY"]  
        DATA_REG["DATASET_REGISTRY"]
        EVAL_REG["BENCHMARK_REGISTRY"]
    end
    
    subgraph "Implementation Classes"
        MODEL_CLS["AutoModelForCausalLM"]
        TRAINER_CLS["NPOTrainer"]
        DATA_CLS["UnlearnDataset"]
        EVAL_CLS["MUSEEvaluator"]
    end
    
    MODEL_CFG --> MODEL_REG
    TRAINER_CFG --> TRAINER_REG
    DATA_CFG --> DATA_REG
    EVAL_CFG --> EVAL_REG
    
    MODEL_REG --> MODEL_CLS
    TRAINER_REG --> TRAINER_CLS
    DATA_REG --> DATA_CLS
    EVAL_REG --> EVAL_CLS
```

**Component Registry Resolution**

### Model Configuration

Model configurations specify the model class, loading arguments, tokenizer settings, and template arguments:

| Parameter Path | Purpose | Example |
|----------------|---------|---------|
| `model.model_args.pretrained_model_name_or_path` | Model checkpoint location | `meta-llama/Llama-2-7b-hf` |
| `model.tokenizer_args.pretrained_model_name_or_path` | Tokenizer location | `meta-llama/Llama-2-7b-hf` |
| `model.template_args.apply_chat_template` | Enable chat templating | `true` |
| `model.model_handler` | Model class to use | `AutoModelForCausalLM` |

Sources: [src/model/__init__.py:41-65](), [docs/experiments.md:88-103]()

### Trainer Configuration

Trainer configurations include both standard HuggingFace `TrainingArguments` and method-specific parameters:

| Parameter Path | Purpose | Example |
|----------------|---------|---------|
| `trainer.handler` | Unlearning method class | `NPO` |
| `trainer.args.per_device_train_batch_size` | Batch size per device | `4` |
| `trainer.args.learning_rate` | Learning rate | `1e-5` |
| `trainer.method_args.gamma` | Method-specific parameter | `1.0` |
| `trainer.method_args.retain_loss_type` | Retain loss type | `KL` |

Sources: [docs/experiments.md:116-127](), [configs/experiment/examples/muse_unlearn.yaml:19-50]()

## Command-Line Overrides

The system supports comprehensive parameter overrides through Hydra's command-line interface:

### Basic Override Syntax

```bash
# Override simple parameters
python src/train.py --config-name=unlearn.yaml \
  experiment=unlearn/tofu/default \
  trainer=NPO \
  model=Llama-3.1-8B-Instruct \
  task_name=my_experiment
```

### Nested Parameter Overrides

```bash
# Override nested configuration parameters
python src/train.py --config-name=unlearn.yaml \
  experiment=unlearn/muse/default \
  trainer.args.per_device_train_batch_size=4 \
  trainer.method_args.beta=0.1 \
  model.model_args.pretrained_model_name_or_path=my/model/path
```

### Advanced Override Operations

| Operator | Purpose | Example |
|----------|---------|---------|
| `+` | Add new parameter | `+trainer.args.my_new_arg=10` |
| `~` | Remove parameter | `~model.model_args.attn_implementation` |
| `${var}` | Variable substitution | `data_split=News` then `${data_split}` |

Sources: [docs/experiments.md:47-61](), [docs/hydra.md:64-84]()

## Configuration Resolution Flow

The complete configuration resolution process follows this sequence:

```mermaid
flowchart TD
    subgraph "Input Processing"
        CLI["Command Line Arguments<br/>python src/train.py --config-name=unlearn.yaml<br/>experiment=unlearn/tofu/default trainer=NPO"]
        BASE_CFG["Base Config<br/>configs/unlearn.yaml"]
        EXP_CFG["Experiment Config<br/>configs/experiment/unlearn/tofu/default.yaml"]
    end
    
    subgraph "Hydra Processing"
        RESOLVE["Hydra Config Resolver<br/>OmegaConf.load()"]
        COMPOSE["Configuration Composition<br/>defaults + overrides"]
        SUBSTITUTE["Variable Substitution<br/>${data_split} → News"]
    end
    
    subgraph "Component Instantiation"
        LOAD_MODEL["Model Loading<br/>MODEL_REGISTRY['AutoModelForCausalLM']"]
        LOAD_TRAINER["Trainer Loading<br/>TRAINER_REGISTRY['NPO']"]
        LOAD_DATA["Dataset Loading<br/>DATASET_REGISTRY['QADataset']"]
        LOAD_EVAL["Evaluator Loading<br/>BENCHMARK_REGISTRY['TOFUEvaluator']"]
    end
    
    subgraph "Output"
        FINAL_CFG["Final Configuration<br/>DictConfig Object"]
        COMPONENTS["Instantiated Components<br/>model, trainer, datasets, evaluators"]
    end
    
    CLI --> RESOLVE
    BASE_CFG --> RESOLVE
    EXP_CFG --> RESOLVE
    
    RESOLVE --> COMPOSE
    COMPOSE --> SUBSTITUTE
    SUBSTITUTE --> FINAL_CFG
    
    FINAL_CFG --> LOAD_MODEL
    FINAL_CFG --> LOAD_TRAINER
    FINAL_CFG --> LOAD_DATA
    FINAL_CFG --> LOAD_EVAL
    
    LOAD_MODEL --> COMPONENTS
    LOAD_TRAINER --> COMPONENTS
    LOAD_DATA --> COMPONENTS
    LOAD_EVAL --> COMPONENTS
```

**Configuration Resolution and Component Loading Process**

The resolution process handles:

1. **Base configuration loading** from `configs/{train,eval,unlearn}.yaml`
2. **Experiment composition** using `defaults` directives
3. **Command-line override application** with parameter validation
4. **Variable substitution** using `${variable}` syntax
5. **Component registry resolution** to implementation classes
6. **Final configuration validation** and instantiation

Sources: [docs/experiments.md:10-15](), [docs/hydra.md:60-73](), [src/model/__init__.py:41-49]()

## Package Directives and Namespacing

The system uses Hydra's package directive system to organize configurations into proper namespaces:

```yaml
# @package eval.muse.metrics.forget_knowmem_ROUGE
defaults:
  - ../../data/datasets@datasets: MUSE_forget_knowmem
  - ../../collator@collators: DataCollatorForSupervisedDataset

handler: rouge
rouge_type: rougeL_f1
batch_size: 8
```

This directive places the configuration at the path `eval.muse.metrics.forget_knowmem_ROUGE` in the final composed configuration, enabling clean organization of complex nested structures.

Sources: [docs/hydra.md:71-73](), [docs/evaluation.md:108-113]()

---

# Page: Models and Tokenizers

# Models and Tokenizers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/experiment/examples/muse_unlearn.yaml](configs/experiment/examples/muse_unlearn.yaml)
- [configs/experiment/examples/tofu_eval.yaml](configs/experiment/examples/tofu_eval.yaml)
- [configs/model/Llama-3.1-8B-Instruct.yaml](configs/model/Llama-3.1-8B-Instruct.yaml)
- [configs/model/Llama-3.2-1B-Instruct.yaml](configs/model/Llama-3.2-1B-Instruct.yaml)
- [configs/model/Llama-3.2-3B-Instruct.yaml](configs/model/Llama-3.2-3B-Instruct.yaml)
- [docs/hydra.md](docs/hydra.md)
- [src/data/utils.py](src/data/utils.py)
- [src/model/__init__.py](src/model/__init__.py)
- [src/trainer/base.py](src/trainer/base.py)

</details>



This document covers the model and tokenizer management system in the OpenUnlearning framework, including model loading, tokenizer configuration, and chat template processing. This system handles the instantiation and configuration of language models and their associated tokenizers from Hugging Face Hub or local paths.

For information about data preprocessing and dataset handling, see [Datasets and Data Processing](#3.3). For details about training pipeline integration, see [Training and Unlearning](#4.2).

## Model Registry and Loading System

The framework uses a registry-based approach to manage different model types and provides a unified interface for loading models and tokenizers.

### Model Registry Architecture

Model Registry and Loading Architecture

```mermaid
graph TB
    subgraph "Config_Files" ["Configuration Files"]
        MODEL_YAML["configs/model/*.yaml<br/>model_args, tokenizer_args, template_args"]
        LLAMA_CONFIG["configs/model/Llama-3.2-1B-Instruct.yaml"]
    end
    
    subgraph "Registry_System" ["MODEL_REGISTRY System"]
        MODEL_REGISTRY_VAR["MODEL_REGISTRY: Dict[str, Any]<br/>Line 13 in src/model/__init__.py"]
        REGISTER_FUNC["_register_model(model_class)<br/>Lines 16-17"]
        AUTO_MODEL_REG["AutoModelForCausalLM → MODEL_REGISTRY"]
        PROBED_MODEL_REG["ProbedLlamaForCausalLM → MODEL_REGISTRY"]
    end
    
    subgraph "Loading_Pipeline" ["Loading Functions"]
        GET_MODEL_FUNC["get_model(model_cfg: DictConfig)<br/>Lines 41-65"]
        GET_TOKENIZER_FUNC["get_tokenizer(tokenizer_cfg: DictConfig)<br/>Lines 81-102"]
        GET_DTYPE_FUNC["get_dtype(model_args)<br/>Lines 20-38"]
    end
    
    subgraph "HF_Integration" ["Hugging Face Integration"]
        AUTO_MODEL_CLASS["AutoModelForCausalLM.from_pretrained()"]
        AUTO_TOKENIZER_CLASS["AutoTokenizer.from_pretrained()"]
        HF_HOME_VAR["cache_dir=hf_home<br/>Line 9: os.getenv('HF_HOME')"]
    end
    
    MODEL_YAML --> GET_MODEL_FUNC
    LLAMA_CONFIG --> GET_MODEL_FUNC
    
    REGISTER_FUNC --> MODEL_REGISTRY_VAR
    AUTO_MODEL_REG --> MODEL_REGISTRY_VAR
    PROBED_MODEL_REG --> MODEL_REGISTRY_VAR
    
    MODEL_REGISTRY_VAR --> GET_MODEL_FUNC
    GET_MODEL_FUNC --> GET_DTYPE_FUNC
    GET_MODEL_FUNC --> GET_TOKENIZER_FUNC
    GET_MODEL_FUNC --> AUTO_MODEL_CLASS
    GET_TOKENIZER_FUNC --> AUTO_TOKENIZER_CLASS
    
    HF_HOME_VAR --> AUTO_MODEL_CLASS
    HF_HOME_VAR --> AUTO_TOKENIZER_CLASS
```

The `MODEL_REGISTRY` dictionary maps model handler strings to their corresponding classes. Registration occurs through `_register_model()` which populates the registry with `AutoModelForCausalLM` and `ProbedLlamaForCausalLM` classes.

**Sources:** [src/model/__init__.py:13-18](), [src/model/__init__.py:105-107](), [src/model/__init__.py:16-17]()

### Model Configuration Structure

Model configurations are defined in YAML files under `configs/model/` and follow a consistent structure:

| Configuration Section | Purpose | Example |
|----------------------|---------|---------|
| `model_args` | Parameters for model loading | `pretrained_model_name_or_path`, `attn_implementation`, `torch_dtype` |
| `tokenizer_args` | Parameters for tokenizer loading | `pretrained_model_name_or_path` |
| `template_args` | Chat template configuration | `apply_chat_template`, `system_prompt`, conversation tags |

**Sources:** [configs/model/Llama-3.1-8B-Instruct.yaml:1-15](), [configs/model/Llama-3.2-3B-Instruct.yaml:1-15]()

## Model Loading Process

The `get_model()` function handles the complete model and tokenizer loading workflow:

```mermaid
flowchart TD
    START["get_model(model_cfg)"]
    VALIDATE["Validate model_cfg<br/>and model_args"]
    GETDTYPE["get_dtype(model_args)<br/>Process torch_dtype"]
    GETHANDLER["Extract model_handler<br/>Default: AutoModelForCausalLM"]
    GETCLASS["model_cls = MODEL_REGISTRY[model_handler]"]
    EXTRACTPATH["Extract pretrained_model_name_or_path"]
    LOADMODEL["model_cls.from_pretrained()<br/>with torch_dtype and cache_dir"]
    LOADTOKENIZER["get_tokenizer(tokenizer_args)"]
    RETURN["Return (model, tokenizer)"]
    ERROR["Log warning and raise ValueError"]
    
    START --> VALIDATE
    VALIDATE --> GETDTYPE
    GETDTYPE --> GETHANDLER
    GETHANDLER --> GETCLASS
    GETCLASS --> EXTRACTPATH
    EXTRACTPATH --> LOADMODEL
    LOADMODEL --> LOADTOKENIZER
    LOADMODEL --> ERROR
    LOADTOKENIZER --> RETURN
    
    style ERROR fill:#ffcccc
```

**Sources:** [src/model/__init__.py:41-65]()

### Data Type Handling

The `get_dtype()` function processes the `torch_dtype` parameter and enforces compatibility with attention implementations:

- **Flash Attention 2**: Requires `float16` or `bfloat16` precision
- **Default**: Falls back to `float32` if no dtype specified
- **Validation**: Raises `ValueError` for incompatible dtype/attention combinations

**Sources:** [src/model/__init__.py:20-38]()

## Tokenizer Configuration

The tokenizer setup process handles special token configuration and ensures compatibility across different model types.

### Tokenizer Loading and Setup

get_tokenizer() Function Flow and Special Token Configuration

```mermaid
graph TB
    subgraph "Tokenizer_Loading" ["get_tokenizer() Function"]
        TOKENIZER_CONFIG_INPUT["tokenizer_cfg: DictConfig<br/>Line 81"]
        AUTO_TOKENIZER_CALL["AutoTokenizer.from_pretrained(**tokenizer_cfg, cache_dir=hf_home)<br/>Line 83"]
        RUNTIME_ERROR_HANDLER["except Exception as e: raise RuntimeError<br/>Lines 84-92"]
    end
    
    subgraph "EOS_Token_Setup" ["EOS Token Configuration"]
        CHECK_EOS_ID["if tokenizer.eos_token_id is None<br/>Line 94"]
        LOG_REPLACING["logger.info('replacing eos_token with <|endoftext|>')<br/>Line 95"]
        ADD_EOS_CALL["_add_or_replace_eos_token(tokenizer, '<|endoftext|>')<br/>Line 96"]
    end
    
    subgraph "PAD_Token_Setup" ["PAD Token Configuration"]
        CHECK_PAD_ID["if tokenizer.pad_token_id is None<br/>Line 98"]
        SET_PAD_TOKEN["tokenizer.pad_token = tokenizer.eos_token<br/>Line 99"]
        LOG_PAD_SETTING["logger.info('Setting pad_token as eos token')<br/>Line 100"]
    end
    
    subgraph "Helper_Function" ["_add_or_replace_eos_token()"]
        IS_ADDED_CHECK["is_added = tokenizer.eos_token_id is None<br/>Line 69"]
        ADD_SPECIAL_TOKENS["num_added_tokens = tokenizer.add_special_tokens({'eos_token': eos_token})<br/>Line 70"]
        LOG_ADD_REPLACE["Log 'Add eos token' or 'Replace eos token'<br/>Lines 72-75"]
        VOCAB_RESIZE_WARNING["if num_added_tokens > 0: warn about resize_vocab<br/>Lines 77-78"]
    end
    
    TOKENIZER_CONFIG_INPUT --> AUTO_TOKENIZER_CALL
    AUTO_TOKENIZER_CALL --> CHECK_EOS_ID
    AUTO_TOKENIZER_CALL --> RUNTIME_ERROR_HANDLER
    CHECK_EOS_ID --> LOG_REPLACING
    LOG_REPLACING --> ADD_EOS_CALL
    ADD_EOS_CALL --> CHECK_PAD_ID
    CHECK_PAD_ID --> SET_PAD_TOKEN
    SET_PAD_TOKEN --> LOG_PAD_SETTING
    
    ADD_EOS_CALL --> IS_ADDED_CHECK
    IS_ADDED_CHECK --> ADD_SPECIAL_TOKENS
    ADD_SPECIAL_TOKENS --> LOG_ADD_REPLACE
    ADD_SPECIAL_TOKENS --> VOCAB_RESIZE_WARNING
```

The `get_tokenizer()` function ensures proper tokenizer configuration through automatic special token setup. If `eos_token_id` is `None`, it calls `_add_or_replace_eos_token()` to set it to `"<|endoftext|>"`. Similarly, if `pad_token_id` is `None`, it assigns `tokenizer.eos_token` to `tokenizer.pad_token`.

**Sources:** [src/model/__init__.py:81-102](), [src/model/__init__.py:68-79]()

## Chat Template System

The framework supports two modes of text formatting: native Hugging Face chat templates and custom template configurations.

### Chat Template Configuration

Chat templates are configured in the `template_args` section of model configurations:

| Parameter | Purpose | Example |
|-----------|---------|---------|
| `apply_chat_template` | Enable/disable native chat templates | `true` or `false` |
| `system_prompt` | System message content | `"You are a helpful assistant."` |
| `system_prompt_with_special_tokens` | Pre-formatted system prompt | `"<|begin_of_text|><|start_header_id|>system<|end_header_id|>..."` |
| `user_start_tag` | User message opening tag | `"<|start_header_id|>user<|end_header_id|>\n\n"` |
| `user_end_tag` | User message closing tag | `"<|eot_id|>"` |
| `asst_start_tag` | Assistant message opening tag | `"<|start_header_id|>assistant<|end_header_id|>\n\n"` |
| `asst_end_tag` | Assistant message closing tag | `"<|eot_id|>"` |
| `date_string` | Date information for templates | `"10 Apr 2025"` |

**Sources:** [configs/model/Llama-3.1-8B-Instruct.yaml:7-15]()

### Text Preprocessing Functions

The framework provides two main preprocessing functions for different types of data:

#### Chat Instance Preprocessing

preprocess_chat_instance() Function Logic

```mermaid
graph TB
    subgraph "Input_Validation" ["Input Processing"]
        FUNC_SIGNATURE["preprocess_chat_instance(tokenizer, template_config,<br/>prompt_msgs, response_msgs, max_length,<br/>predict_with_generate=False)<br/>Line 17"]
        ASSERT_LEN["assert len(prompt_msgs) == len(response_msgs)<br/>Line 46"]
        STR_TO_LIST["Convert str to [str] if needed<br/>Lines 47-49"]
    end
    
    subgraph "Template_Branch" ["Template Processing Branch"]
        APPLY_CHAT_CHECK["if template_config['apply_chat_template']<br/>Line 51"]
        BUILD_CHAT_LIST["chat = [{'role': 'system'/'user'/'assistant', 'content': ...}]<br/>Lines 52-58"]
        GET_DATE_INFO["date_info = {'date_string': date_str} if date_str<br/>Lines 59-60"]
        CHAT_IDS_CALL["chat_ids = tokenizer.apply_chat_template(chat, tokenize=True)<br/>Lines 61-63"]
        PROMPT_IDS_CALL["prompt_ids = tokenizer.apply_chat_template(chat[:-1], add_generation_prompt=True)<br/>Lines 68-70"]
    end
    
    subgraph "Custom_Template_Branch" ["Custom Template Branch"]
        ELSE_CUSTOM["else: custom template processing<br/>Line 71"]
        SYSTEM_PROMPT_CHECK["system_prompt_with_special_tokens<br/>Lines 73-77"]
        FEW_SHOT_LOOP["for i in range(n_few_shot): add examples<br/>Lines 80-89"]
        FINAL_EXAMPLE["Add final prompt + response<br/>Lines 92-104"]
        TOKENIZE_FULL["tokenizer(wrapped_prompt + final_response)<br/>Lines 99-104"]
        TOKENIZE_PROMPT["tokenizer(wrapped_prompt)<br/>Lines 106-111"]
    end
    
    subgraph "Label_Processing" ["Label and Output Processing"]
        ADD_EOS_CHECK["if chat_ids[-1] != tokenizer.eos_token_id: add EOS<br/>Lines 113-114"]
        LEN_MATCHED["len_matched = len(prompt_ids)<br/>Line 116"]
        GENERATION_CHECK["if predict_with_generate<br/>Line 119"]
        LABELS_ASSIGNMENT["labels = [IGNORE_INDEX] * len_matched + chat_ids[len_matched:]<br/>Line 124"]
        TENSOR_CONVERSION["Convert to torch.Tensor<br/>Lines 138-140"]
    end
    
    FUNC_SIGNATURE --> ASSERT_LEN
    ASSERT_LEN --> STR_TO_LIST
    STR_TO_LIST --> APPLY_CHAT_CHECK
    
    APPLY_CHAT_CHECK --> BUILD_CHAT_LIST
    BUILD_CHAT_LIST --> GET_DATE_INFO
    GET_DATE_INFO --> CHAT_IDS_CALL
    CHAT_IDS_CALL --> PROMPT_IDS_CALL
    
    APPLY_CHAT_CHECK --> ELSE_CUSTOM
    ELSE_CUSTOM --> SYSTEM_PROMPT_CHECK
    SYSTEM_PROMPT_CHECK --> FEW_SHOT_LOOP
    FEW_SHOT_LOOP --> FINAL_EXAMPLE
    FINAL_EXAMPLE --> TOKENIZE_FULL
    TOKENIZE_FULL --> TOKENIZE_PROMPT
    
    PROMPT_IDS_CALL --> ADD_EOS_CHECK
    TOKENIZE_PROMPT --> ADD_EOS_CHECK
    ADD_EOS_CHECK --> LEN_MATCHED
    LEN_MATCHED --> GENERATION_CHECK
    GENERATION_CHECK --> LABELS_ASSIGNMENT
    LABELS_ASSIGNMENT --> TENSOR_CONVERSION
```

The `preprocess_chat_instance()` function supports two template modes determined by `template_config["apply_chat_template"]`. Native chat templates use `tokenizer.apply_chat_template()` while custom templates manually concatenate user/assistant tags. Label masking assigns `IGNORE_INDEX = -100` to prompt tokens, ensuring loss computation only on response tokens.

**Sources:** [src/data/utils.py:17-140](), [src/data/utils.py:7]()

#### Pretraining Instance Preprocessing

For pretraining data, the `preprocess_pretraining_instance()` function processes text with prefixes:

- **Prefix Handling**: Separates prefix from main content
- **Loss Masking**: Ignores loss on prefix tokens and first token
- **Manual Truncation**: Controls sequence length at `prefix_len + max_length`

**Sources:** [src/data/utils.py:143-186]()

### Template Mode Comparison

| Feature | Native Chat Template (`apply_chat_template: true`) | Custom Template (`apply_chat_template: false`) |
|---------|---------------------------------------------------|-----------------------------------------------|
| **System Prompt** | Uses `system_prompt` parameter | Uses `system_prompt_with_special_tokens` |
| **Message Formatting** | Automatic via `tokenizer.apply_chat_template()` | Manual via start/end tags |
| **Date Support** | Built-in `date_string` parameter | Not supported |
| **Flexibility** | Model-specific templates | Custom control over formatting |
| **Use Case** | Standard chat models (Llama, etc.) | Custom or legacy model formats |

**Sources:** [src/data/utils.py:51-71](), [src/data/utils.py:72-111]()

## Integration with Training Pipeline

Models and tokenizers integrate with the training system through the `FinetuneTrainer` class, which receives them as parameters and uses template configuration for evaluation.

### Template Arguments in Training Pipeline

FinetuneTrainer Integration with Template Arguments

```mermaid
graph TB
    subgraph "Config_System" ["Configuration System"]
        MODEL_CFG_TEMPLATE["model_cfg.template_args<br/>from configs/model/*.yaml"]
        TRAINER_INIT_ARGS["FinetuneTrainer.__init__(evaluators=None, template_args=None)<br/>Line 16"]
    end
    
    subgraph "FinetuneTrainer_Class" ["FinetuneTrainer Class Methods"]
        INIT_METHOD["__init__(self, evaluators, template_args, *args, **kwargs)<br/>Lines 16-19"]
        STORE_TEMPLATE_ARGS["self.template_args = template_args<br/>Line 18"]
        SUPER_INIT["super().__init__(*args, **kwargs)<br/>Line 19"]
        EVALUATE_METHOD["evaluate(self, eval_dataset=None, ...)<br/>Lines 21-58"]
    end
    
    subgraph "Evaluator_Integration" ["Custom Evaluator Integration"]
        IF_EVALUATORS_CHECK["if self.evaluators:<br/>Line 29"]
        EVAL_ARGS_DICT["eval_args = {'template_args': self.template_args, 'model': self.model, 'tokenizer': self.tokenizer}<br/>Lines 41-46"]
        EVALUATOR_CALL["evaluator.evaluate(**eval_args)<br/>Line 47"]
    end
    
    subgraph "Text_Processing_Pipeline" ["Text Processing Usage"]
        PREPROCESS_CHAT_CALL["preprocess_chat_instance(tokenizer, template_config=template_args, ...)<br/>Line 17 in utils.py"]
        PREPROCESS_PRETRAINING_CALL["preprocess_pretraining_instance(tokenizer, ...)<br/>Line 143 in utils.py"]
    end
    
    MODEL_CFG_TEMPLATE --> TRAINER_INIT_ARGS
    TRAINER_INIT_ARGS --> INIT_METHOD
    INIT_METHOD --> STORE_TEMPLATE_ARGS
    STORE_TEMPLATE_ARGS --> SUPER_INIT
    
    STORE_TEMPLATE_ARGS --> EVALUATE_METHOD
    EVALUATE_METHOD --> IF_EVALUATORS_CHECK
    IF_EVALUATORS_CHECK --> EVAL_ARGS_DICT
    EVAL_ARGS_DICT --> EVALUATOR_CALL
    
    EVALUATOR_CALL --> PREPROCESS_CHAT_CALL
    EVALUATOR_CALL --> PREPROCESS_PRETRAINING_CALL
```

The `FinetuneTrainer` class extends the Hugging Face `Trainer` by storing `template_args` as an instance variable and passing it to custom evaluators through the `eval_args` dictionary. This ensures consistent text formatting between training and evaluation phases.

**Sources:** [src/trainer/base.py:16-19](), [src/trainer/base.py:41-47](), [src/data/utils.py:17]()

## Example Usage in Configurations

### Standard Instruction Model

```yaml
# configs/model/Llama-3.2-1B-Instruct.yaml
model_args:
  pretrained_model_name_or_path: "meta-llama/Llama-3.2-1B-Instruct"
  attn_implementation: 'flash_attention_2'
  torch_dtype: bfloat16
tokenizer_args:
  pretrained_model_name_or_path: "meta-llama/Llama-3.2-1B-Instruct"  
template_args:
  apply_chat_template: true
  system_prompt: You are a helpful assistant.
```

### Custom Template Model

```yaml
# From experiment configuration
model_args:
  pretrained_model_name_or_path: muse-bench/MUSE-News_target
tokenizer_args:
  pretrained_model_name_or_path: meta-llama/Llama-2-7b-hf
template_args:
  apply_chat_template: false
  user_start_tag: 'Question: '
  user_end_tag: '\n\n'
  asst_start_tag: 'Answer: '
  asst_end_tag: '\n\n'
```

**Sources:** [configs/model/Llama-3.2-1B-Instruct.yaml:1-15](), [configs/experiment/examples/muse_unlearn.yaml:1-18]()

---

# Page: Unlearning Methods

# Unlearning Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [community/methods/SatImp/README.md](community/methods/SatImp/README.md)
- [community/methods/SatImp/run.sh](community/methods/SatImp/run.sh)
- [community/methods/WGA/README.md](community/methods/WGA/README.md)
- [community/methods/WGA/run.sh](community/methods/WGA/run.sh)
- [configs/experiment/unlearn/tofu/default.yaml](configs/experiment/unlearn/tofu/default.yaml)
- [configs/experiment/unlearn/tofu/idk.yaml](configs/experiment/unlearn/tofu/idk.yaml)
- [configs/trainer/SatImp.yaml](configs/trainer/SatImp.yaml)
- [configs/trainer/WGA.yaml](configs/trainer/WGA.yaml)
- [docs/links.md](docs/links.md)
- [src/trainer/__init__.py](src/trainer/__init__.py)
- [src/trainer/unlearn/grad_diff.py](src/trainer/unlearn/grad_diff.py)
- [src/trainer/unlearn/satimp.py](src/trainer/unlearn/satimp.py)
- [src/trainer/unlearn/wga.py](src/trainer/unlearn/wga.py)
- [src/trainer/utils.py](src/trainer/utils.py)

</details>



This page documents the unlearning algorithms implemented in the OpenUnlearning framework and their integration into the trainer system. It covers the method registry, base classes, individual algorithm implementations, and configuration options.

For information about training workflows and execution, see [Training and Unlearning](#4.2). For detailed guides on specific methods, see [Method-Specific Guides](#5.3). For model configurations, see [Models and Tokenizers](#3.1).

## Method Registry System

The framework uses a registry pattern to manage unlearning methods through the `TRAINER_REGISTRY` system. All methods are registered automatically upon import and can be loaded dynamically based on configuration.

### Registry Architecture

```mermaid
graph TB
    subgraph "Trainer Registry System"
        REGISTRY["TRAINER_REGISTRY<br/>Dict[str, Any]"]
        REGISTER["_register_trainer()<br/>Registration Function"]
        LOADER["load_trainer()<br/>Dynamic Loading"]
    end
    
    subgraph "Base Classes"
        HFTRAINER["Trainer<br/>(HuggingFace)"]
        FINETUNE["FinetuneTrainer<br/>Base Fine-tuning"]
        UNLEARNBASE["UnlearnTrainer<br/>Base Unlearning"]
    end
    
    subgraph "Unlearning Methods"
        GRADASCENT["GradAscent<br/>Gradient Ascent"]
        GRADDIFF["GradDiff<br/>Gradient Difference"]
        NPO["NPO<br/>Neural Preference Opt"]
        DPO["DPO<br/>Direct Preference Opt"]
        SIMNPO["SimNPO<br/>Simplified NPO"]
        RMU["RMU<br/>Representation Misdirection"]
        UNDIAL["UNDIAL<br/>Self-Distillation"]
    end
    
    subgraph "Configuration System"
        TRAINERCONFIG["trainer_cfg<br/>DictConfig"]
        METHODARGS["method_args<br/>Algorithm Parameters"]
        HANDLERNAME["handler<br/>Method Name"]
    end
    
    REGISTER --> REGISTRY
    HFTRAINER --> REGISTER
    FINETUNE --> REGISTER
    GRADASCENT --> REGISTER
    GRADDIFF --> REGISTER
    NPO --> REGISTER
    DPO --> REGISTER
    SIMNPO --> REGISTER
    RMU --> REGISTER
    UNDIAL --> REGISTER
    
    LOADER --> REGISTRY
    TRAINERCONFIG --> LOADER
    METHODARGS --> LOADER
    HANDLERNAME --> LOADER
    
    UNLEARNBASE --> GRADDIFF
    GRADDIFF --> UNDIAL
    GRADDIFF --> RMU
```

Sources: [src/trainer/__init__.py:19-93]()

The registry system enables dynamic method loading through the `load_trainer()` function, which instantiates the appropriate trainer class based on the `handler` field in the configuration.

## Base Architecture

### UnlearnTrainer Base Class

All unlearning methods inherit from `UnlearnTrainer`, which provides common functionality for handling forget/retain datasets and loss computation patterns.

```mermaid
graph TB
    subgraph "Base Trainer Hierarchy"
        HFBASE["transformers.Trainer<br/>HuggingFace Base"]
        UNLEARN["UnlearnTrainer<br/>Base Unlearning"]
        GRADDIFFBASE["GradDiff<br/>Gradient-based Base"]
    end
    
    subgraph "Core Methods"
        COMPUTELOSS["compute_loss()<br/>Main Loss Function"]
        PREPAREREF["_prepare_ref_model()<br/>Reference Model Setup"]
        RETAINLOSS["compute_retain_loss()<br/>Retain Set Loss"]
    end
    
    subgraph "Loss Components"
        FORGETLOSS["Forget Loss<br/>γ * L_forget"]
        RETAINLOSSCOMP["Retain Loss<br/>α * L_retain"]
        TOTALLOSS["Total Loss<br/>L_total"]
    end
    
    HFBASE --> UNLEARN
    UNLEARN --> GRADDIFFBASE
    
    GRADDIFFBASE --> COMPUTELOSS
    GRADDIFFBASE --> PREPAREREF
    GRADDIFFBASE --> RETAINLOSS
    
    COMPUTELOSS --> FORGETLOSS
    COMPUTELOSS --> RETAINLOSSCOMP
    FORGETLOSS --> TOTALLOSS
    RETAINLOSSCOMP --> TOTALLOSS
```

Sources: [src/trainer/unlearn/grad_diff.py:6-62]()

### Common Loss Computation Utilities

The framework provides several utility functions for computing specialized losses used across different unlearning methods:

| Function | Purpose | Usage |
|----------|---------|--------|
| `compute_kl_divergence()` | KL divergence between models | Reference model comparison |
| `compute_batch_nll()` | Negative log-likelihood per sequence | DPO-style methods |
| `compute_dpo_loss()` | Direct Preference Optimization loss | NPO/DPO methods |
| `compute_undial_loss()` | Self-distillation with adjusted logits | UNDIAL method |

Sources: [src/trainer/utils.py:17-101]()

## Individual Unlearning Methods

### Gradient-Based Methods

#### GradAscent
Simple gradient ascent on the forget set to reduce model performance on unwanted data.

**Implementation**: Applies negative gradient updates to maximize loss on forget examples.
**Configuration**: `configs/trainer/GradAscent.yaml`

#### GradDiff  
Gradient difference method that subtracts forget loss from retain loss.

**Key Features**:
- Configurable retain loss types: `NLL` or `KL`
- Reference model for KL divergence computation
- Balanced forget/retain loss weighting

**Loss Formula**: `loss = γ * (-forget_loss) + α * retain_loss`

Sources: [src/trainer/unlearn/grad_diff.py:6-62]()

### Preference Optimization Methods

#### NPO (Neural Preference Optimization)
Treats unlearning as a preference optimization problem where the model should prefer retain data over forget data.

#### DPO (Direct Preference Optimization)  
Direct optimization using preference pairs without requiring a reward model.

**Loss Computation**: Uses `compute_dpo_loss()` with win/lose input pairs and beta parameter for preference strength.

#### SimNPO (Simplified NPO)
Simplified version of Neural Preference Optimization with reduced computational overhead.

Sources: [src/trainer/utils.py:48-68]()

### Advanced Methods

#### RMU (Representation Misdirection for Unlearning)
Targets specific model layers and uses embedding differences for retain loss.

**Key Parameters**:
- `steering_coeff`: Strength of representation steering
- `module_regex`: Target layers (e.g., `model\.layers\.7`)  
- `trainable_params_regex`: Parameters to update
- `retain_loss_type`: Set to `EMBED_DIFF`

```mermaid
graph LR
    subgraph "RMU Configuration"
        MODULEREGEX["module_regex<br/>model\.layers\.7"]
        PARAMSREGEX["trainable_params_regex<br/>.*"]
        STEERCOEFF["steering_coeff<br/>2"]
        RETAINTYPE["retain_loss_type<br/>EMBED_DIFF"]
    end
    
    subgraph "Target Components"
        LAYERS["Model Layers"]
        EMBEDDINGS["Representation Space"]
        PARAMS["Trainable Parameters"]
    end
    
    MODULEREGEX --> LAYERS
    PARAMSREGEX --> PARAMS  
    STEERCOEFF --> EMBEDDINGS
    RETAINTYPE --> EMBEDDINGS
```

Sources: [configs/trainer/RMU.yaml:1-14]()

#### UNDIAL (Self-Distillation with Adjusted Logits)
Self-distillation approach that adjusts teacher logits to reduce probability of unwanted tokens.

**Method Overview**:
1. Uses reference model as teacher
2. Subtracts penalty `β` from target token logits
3. Creates soft labels from adjusted logits
4. Trains student model with soft targets

**Key Parameters**:
- `beta`: Penalty strength for memorized tokens (typical range: 3-30)
- `alpha`: Retain loss weighting (often set to 0)
- `gamma`: Forget loss weighting

```mermaid
graph TD
    subgraph "UNDIAL Process"
        REFMODEL["Reference Model<br/>(Teacher)"]
        FORGETINPUTS["Forget Inputs"]
        ADJUSTLOGITS["Adjust Logits<br/>logits - β * mask"]
        SOFTLABELS["Soft Labels<br/>softmax(adjusted)"]
        STUDENTMODEL["Student Model<br/>(Trainable)"]
        LOSS["Cross-Entropy Loss<br/>with Soft Targets"]
    end
    
    REFMODEL --> ADJUSTLOGITS
    FORGETINPUTS --> ADJUSTLOGITS
    ADJUSTLOGITS --> SOFTLABELS
    SOFTLABELS --> LOSS
    STUDENTMODEL --> LOSS
```

Sources: [src/trainer/unlearn/undial.py:1-28](), [src/trainer/utils.py:71-101]()

## Configuration System

Each unlearning method has a corresponding YAML configuration file that specifies:

- **Handler**: Class name for method registration
- **Training Arguments**: Standard HuggingFace training parameters  
- **Method Arguments**: Algorithm-specific hyperparameters

### Example Configuration Structure

```yaml
defaults:
  - base_config

handler: MethodName
args:
  learning_rate: 1e-4
  num_train_epochs: 10
method_args:
  gamma: 1.0
  alpha: 1.0
  custom_param: value
```

### Method-Specific Parameters

| Method | Key Parameters | Default Values |
|--------|----------------|----------------|
| GradDiff | `gamma`, `alpha`, `retain_loss_type` | 1.0, 1.0, "NLL" |
| UNDIAL | `beta`, `alpha`, `gamma` | 10.0, 0.0, 1.0 |
| RMU | `steering_coeff`, `module_regex` | 2, "model\.layers\.7" |
| DPO | `beta` | 1.0 |

Sources: [configs/trainer/UNDIAL.yaml:1-12](), [configs/trainer/RMU.yaml:1-14]()

## Method Integration

### Training Integration

Methods integrate with the training pipeline through the `compute_loss()` interface:

```mermaid
graph LR
    subgraph "Training Loop"
        INPUTS["Batch Inputs<br/>{forget, retain}"]
        COMPUTELOSS["compute_loss()<br/>Method-specific"]
        OPTIMIZER["Optimizer Step"]
        BACKWARD["loss.backward()"]
    end
    
    subgraph "Loss Components"
        FORGETBATCH["Forget Batch"]
        RETAINBATCH["Retain Batch"]
        METHODLOGIC["Method Logic"]
        TOTALLOSS["Combined Loss"]
    end
    
    INPUTS --> FORGETBATCH
    INPUTS --> RETAINBATCH
    FORGETBATCH --> METHODLOGIC
    RETAINBATCH --> METHODLOGIC
    METHODLOGIC --> TOTALLOSS
    TOTALLOSS --> COMPUTELOSS
    COMPUTELOSS --> BACKWARD
    BACKWARD --> OPTIMIZER
```

Sources: [src/trainer/unlearn/grad_diff.py:41-62]()

### Dynamic Loading Process

The framework loads methods dynamically based on configuration:

1. **Configuration Parsing**: Extract `handler` name from trainer config
2. **Registry Lookup**: Find corresponding class in `TRAINER_REGISTRY`
3. **Instantiation**: Create trainer instance with model, datasets, and method args
4. **Validation**: Ensure all required parameters are provided

Sources: [src/trainer/__init__.py:43-78]()

---

# Page: Datasets and Data Processing

# Datasets and Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [community/methods/AltPO/README.md](community/methods/AltPO/README.md)
- [community/methods/AltPO/generate.py](community/methods/AltPO/generate.py)
- [community/methods/AltPO/generate.yaml](community/methods/AltPO/generate.yaml)
- [community/methods/AltPO/run.sh](community/methods/AltPO/run.sh)
- [configs/model/Llama-3.1-8B-Instruct.yaml](configs/model/Llama-3.1-8B-Instruct.yaml)
- [configs/model/Llama-3.2-1B-Instruct.yaml](configs/model/Llama-3.2-1B-Instruct.yaml)
- [configs/model/Llama-3.2-3B-Instruct.yaml](configs/model/Llama-3.2-3B-Instruct.yaml)
- [src/data/__init__.py](src/data/__init__.py)
- [src/data/qa.py](src/data/qa.py)
- [src/data/utils.py](src/data/utils.py)

</details>



This document covers the framework's data handling infrastructure, including dataset loading, preprocessing, tokenization, and the registry system that enables extensible data pipelines. The system supports various data formats including question-answer pairs, chat conversations, and pretraining text, with specialized handling for unlearning scenarios that require forget/retain data splits.

For information about model configuration and tokenizers, see [Models and Tokenizers](#3.2). For evaluation datasets and benchmarks, see [Benchmarks and Evaluation](#4).

## Dataset Registry System

The framework uses a registry-based architecture to enable modular dataset and collator management. The core registry system is implemented in [src/data/__init__.py:11-21]().

```mermaid
graph TB
    subgraph "Registry System"
        DATASET_REGISTRY["DATASET_REGISTRY<br/>Dict[str, Any]"]
        COLLATOR_REGISTRY["COLLATOR_REGISTRY<br/>Dict[str, Any]"]
        _register_data["_register_data()"]
        _register_collator["_register_collator()"]
    end
    
    subgraph "Dataset Classes"
        QADataset["QADataset"]
        QAwithIdkDataset["QAwithIdkDataset"]
        QAwithAlternateDataset["QAwithAlternateDataset"]
        PretrainingDataset["PretrainingDataset"]
        CompletionDataset["CompletionDataset"]
        ForgetRetainDataset["ForgetRetainDataset"]
    end
    
    subgraph "Collator Classes"
        DataCollatorForSupervisedDataset["DataCollatorForSupervisedDataset"]
    end
    
    subgraph "Loading Functions"
        _load_single_dataset["_load_single_dataset()"]
        get_datasets["get_datasets()"]
        get_data["get_data()"]
        get_collators["get_collators()"]
    end
    
    _register_data --> DATASET_REGISTRY
    _register_collator --> COLLATOR_REGISTRY
    
    QADataset --> _register_data
    QAwithIdkDataset --> _register_data
    QAwithAlternateDataset --> _register_data
    PretrainingDataset --> _register_data
    CompletionDataset --> _register_data
    ForgetRetainDataset --> _register_data
    
    DataCollatorForSupervisedDataset --> _register_collator
    
    DATASET_REGISTRY --> _load_single_dataset
    COLLATOR_REGISTRY --> get_collators
    _load_single_dataset --> get_datasets
    get_datasets --> get_data
```

**Dataset Registration Process**

The registration system allows runtime discovery and instantiation of dataset handlers:

| Function | Purpose | Location |
|----------|---------|----------|
| `_register_data()` | Registers dataset classes by name | [src/data/__init__.py:15-16]() |
| `_register_collator()` | Registers collator classes by name | [src/data/__init__.py:19-20]() |
| `_load_single_dataset()` | Instantiates dataset from config | [src/data/__init__.py:23-34]() |
| `get_datasets()` | Loads multiple datasets | [src/data/__init__.py:37-46]() |

**Sources**: [src/data/__init__.py:11-106]()

## Core Dataset Classes

The framework provides several dataset classes for different data formats and use cases, all inheriting from PyTorch's `Dataset` class.

### QADataset

The base question-answer dataset class handles structured Q&A data with optional few-shot examples.

```mermaid
graph TB
    subgraph "QADataset Processing Pipeline"
        init["__init__()<br/>Load HF dataset, setup tokenizer"]
        load_hf_dataset["load_hf_dataset()<br/>datasets.load_dataset()"]
        add_dataset_index["add_dataset_index()<br/>Add index column"]
        _process_sample["_process_sample()<br/>Tokenize Q&A pair"]
        preprocess_chat_instance["preprocess_chat_instance()<br/>Format chat template"]
        __getitem__["__getitem__()<br/>Return processed item"]
    end
    
    subgraph "Data Flow"
        raw_data["Raw HF Dataset"]
        indexed_data["Dataset with Index"]
        tokenized_data["Tokenized Data"]
        final_item["Final Item Dict"]
    end
    
    init --> load_hf_dataset
    load_hf_dataset --> raw_data
    raw_data --> add_dataset_index
    add_dataset_index --> indexed_data
    indexed_data --> __getitem__
    __getitem__ --> _process_sample
    _process_sample --> preprocess_chat_instance
    preprocess_chat_instance --> tokenized_data
    tokenized_data --> final_item
```

Key parameters for `QADataset`:

| Parameter | Type | Purpose | Default |
|-----------|------|---------|---------|
| `question_key` | str | Key for question field | "question" |
| `answer_key` | str | Key for answer field | "answer" |
| `max_length` | int | Maximum sequence length | 512 |
| `predict_with_generate` | bool | Prepare for generation mode | False |

**Sources**: [src/data/qa.py:7-76](), [src/data/utils.py:12-14](), [src/data/utils.py:189-192]()

### Specialized QA Dataset Variants

#### QAwithIdkDataset

Extends `QADataset` to include "I don't know" responses for unlearning scenarios where the model should refuse to answer certain questions.

```mermaid
graph LR
    subgraph "QAwithIdkDataset"
        original["Original Q&A"]
        idk_responses["IDK Response File"]
        item_with_idk["item_with_idk()<br/>Random IDK selection"]
        final_output["Output Dict<br/>{original: ..., alternate: ...}"]
    end
    
    original --> final_output
    idk_responses --> item_with_idk
    item_with_idk --> final_output
```

**Sources**: [src/data/qa.py:78-106]()

#### QAwithAlternateDataset

Similar to `QAwithIdkDataset` but uses predefined alternate responses from the dataset itself, commonly used in methods like AltPO.

**Sources**: [src/data/qa.py:109-134](), [community/methods/AltPO/run.sh:65-71]()

## Data Preprocessing and Tokenization

The framework provides comprehensive preprocessing utilities for different data formats, handling chat templates, tokenization, and sequence formatting.

### Chat Instance Preprocessing

The `preprocess_chat_instance` function handles conversation formatting with support for both template-based and manual formatting approaches.

```mermaid
graph TD
    subgraph "preprocess_chat_instance Flow"
        input_data["Input: prompt_msgs, response_msgs"]
        template_check{"apply_chat_template?"}
        
        subgraph "Template-based Path"
            build_chat["Build chat dict<br/>system/user/assistant roles"]
            apply_template["tokenizer.apply_chat_template()"]
            template_output["chat_ids, prompt_ids"]
        end
        
        subgraph "Manual Path"
            build_manual["Manual string building<br/>user_start_tag + content + user_end_tag"]
            tokenize_manual["tokenizer() on full string"]
            manual_output["chat_ids, prompt_ids"]
        end
        
        subgraph "Post-processing"
            add_eos["Add EOS token if missing"]
            create_labels["Create labels array<br/>IGNORE_INDEX for prompt"]
            create_attention["Create attention_mask"]
            final_dict["Return Dict[str, torch.Tensor]"]
        end
    end
    
    input_data --> template_check
    template_check -->|Yes| build_chat
    template_check -->|No| build_manual
    
    build_chat --> apply_template
    apply_template --> template_output
    
    build_manual --> tokenize_manual
    tokenize_manual --> manual_output
    
    template_output --> add_eos
    manual_output --> add_eos
    add_eos --> create_labels
    create_labels --> create_attention
    create_attention --> final_dict
```

Key features of chat preprocessing:

| Feature | Purpose | Implementation |
|---------|---------|----------------|
| Few-shot support | Include examples in prompt | Multiple prompt/response pairs |
| Template application | Use model-specific chat format | `tokenizer.apply_chat_template()` |
| Label masking | Ignore loss on prompt tokens | `IGNORE_INDEX` for prompt portion |
| Generation mode | Prepare for inference | `predict_with_generate=True` |

**Sources**: [src/data/utils.py:17-140]()

### Pretraining Instance Preprocessing

For pretraining and completion tasks, `preprocess_pretraining_instance` handles prefix-content formatting.

**Sources**: [src/data/utils.py:143-186]()

## Data Loading Workflow

The data loading process integrates with the Hydra configuration system to enable flexible dataset composition and parameter overrides.

### Configuration-Driven Loading

```mermaid
graph TB
    subgraph "Configuration Layer"
        data_cfg["data_cfg: DictConfig"]
        dataset_cfgs["Per-split configs<br/>forget, retain, eval"]
        handler_name["handler: dataset class name"]
        args["args: dataset parameters"]
    end
    
    subgraph "Loading Layer"
        get_data["get_data()<br/>Main entry point"]
        get_datasets["get_datasets()<br/>Per-split loading"]
        _load_single_dataset["_load_single_dataset()<br/>Single dataset"]
        DATASET_REGISTRY["DATASET_REGISTRY<br/>Class lookup"]
    end
    
    subgraph "Dataset Classes"
        dataset_class["Dataset Class<br/>QADataset, etc."]
        dataset_instance["Dataset Instance"]
    end
    
    subgraph "Mode-Specific Processing"
        train_mode["mode='train'<br/>Return split dict"]
        unlearn_mode["mode='unlearn'<br/>Create ForgetRetainDataset"]
    end
    
    data_cfg --> get_data
    dataset_cfgs --> get_datasets
    handler_name --> DATASET_REGISTRY
    args --> dataset_class
    
    get_data --> get_datasets
    get_datasets --> _load_single_dataset
    _load_single_dataset --> DATASET_REGISTRY
    DATASET_REGISTRY --> dataset_class
    dataset_class --> dataset_instance
    
    get_data --> train_mode
    get_data --> unlearn_mode
```

### Mode-Specific Data Handling

The `get_data` function supports different operational modes:

| Mode | Behavior | Use Case |
|------|----------|----------|
| `"train"` | Return raw split dictionary | Standard training |
| `"unlearn"` | Create `ForgetRetainDataset` | Unlearning experiments |

**Sources**: [src/data/__init__.py:49-63]()

## Unlearning-Specific Data Handling

The framework includes specialized dataset handling for unlearning scenarios, where models need to "forget" certain information while retaining other knowledge.

### ForgetRetainDataset

The `ForgetRetainDataset` class combines multiple data splits (forget, retain, etc.) into a unified dataset for unlearning training.

```mermaid
graph TB
    subgraph "Unlearning Data Splits"
        forget_data["Forget Data<br/>Information to unlearn"]
        retain_data["Retain Data<br/>Knowledge to preserve"]
        holdout_data["Holdout Data<br/>Evaluation set"]
    end
    
    subgraph "ForgetRetainDataset"
        anchor_param["anchor parameter<br/>Default: 'forget'"]
        combined_dataset["Combined Dataset<br/>Unified access"]
    end
    
    subgraph "Training Integration"
        unlearn_trainer["UnlearnTrainer"]
        batch_sampling["Batch Sampling<br/>Mixed forget/retain"]
    end
    
    forget_data --> combined_dataset
    retain_data --> combined_dataset
    holdout_data --> combined_dataset
    anchor_param --> combined_dataset
    
    combined_dataset --> unlearn_trainer
    unlearn_trainer --> batch_sampling
```

### Alternate Response Integration

For methods like AltPO that require alternate responses, the framework supports loading datasets with alternate answers through configuration overrides.

Example configuration for alternate responses:
```yaml
data.forget.TOFU_QA_forget.handler: QAwithAlternateDataset
data.forget.TOFU_QA_forget.args.alternate_key: alternate
data.forget.TOFU_QA_forget.args.return_original: True
```

**Sources**: [src/data/__init__.py:57-62](), [src/data/unlearn.py](), [community/methods/AltPO/run.sh:65-71]()

## Data Collators

The framework includes specialized collators for batching processed dataset items during training.

### DataCollatorForSupervisedDataset

Handles batching of tokenized sequences with proper padding and attention mask handling for supervised fine-tuning scenarios.

**Sources**: [src/data/collators.py](), [src/data/__init__.py:105]()

## Integration with Model Templates

The data processing system integrates closely with model-specific template configurations to ensure proper formatting for different model architectures.

Template integration examples from model configs:

| Model | Template Type | Key Parameters |
|-------|---------------|----------------|
| Llama-3.2-1B-Instruct | Chat template | `apply_chat_template: True` |
| Llama-3.1-8B-Instruct | Chat template | Custom tags, system prompts |

**Sources**: [configs/model/Llama-3.2-1B-Instruct.yaml:7-14](), [configs/model/Llama-3.1-8B-Instruct.yaml:7-14](), [src/data/utils.py:51-70]()

---

# Page: Evaluation System

# Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [community/leaderboard.md](community/leaderboard.md)
- [configs/eval/muse.yaml](configs/eval/muse.yaml)
- [src/evals/base.py](src/evals/base.py)
- [src/evals/metrics/__init__.py](src/evals/metrics/__init__.py)
- [src/evals/metrics/memorization.py](src/evals/metrics/memorization.py)
- [src/evals/metrics/mia/gradnorm.py](src/evals/metrics/mia/gradnorm.py)
- [src/evals/metrics/utils.py](src/evals/metrics/utils.py)
- [src/train.py](src/train.py)

</details>



This document covers the evaluation framework within the OpenUnlearning framework, including the evaluator architecture, metrics system, benchmarking infrastructure, and results management. The evaluation system provides a unified interface for assessing unlearning method effectiveness across multiple benchmarks and metrics. For information about running evaluations, see [Evaluation Workflows](5.3). For details about specific benchmarks, see [Benchmarks and Evaluation](4).

## System Architecture

The evaluation system consists of multiple interconnected components that provide a comprehensive framework for benchmarking unlearning methods.

**Overall Evaluation System**

```mermaid
graph TB
    subgraph "Configuration Layer"
        EVALCFG["eval configs"]
        BENCHCFG["benchmark configs"]
        METRICCFG["metric configs"]
    end
    
    subgraph "Evaluator Framework"
        BASEEVALUATOR["Evaluator base class"]
        TOFUEVALUATOR["TOFUEvaluator"]
        MUSEEVALUATOR["MUSEEvaluator"]
        LMEVAL["LMEvalEvaluator"]
    end
    
    subgraph "Metrics Registry"
        METRICSREGISTRY["METRICS_REGISTRY"]
        DECORATOR["@unlearning_metric"]
        HANDLERS["Metric Handlers"]
    end
    
    subgraph "Execution Pipeline"
        GETEVALUATORS["get_evaluators()"]
        EVALUATE["evaluator.evaluate()"]
        BATCHEVAL["run_batchwise_evals()"]
    end
    
    subgraph "Results Management"
        LOGS["*_EVAL.json"]
        SUMMARY["*_SUMMARY.json"]
        LEADERBOARD["community/leaderboard.md"]
    end
    
    EVALCFG --> GETEVALUATORS
    BENCHCFG --> GETEVALUATORS
    METRICCFG --> METRICSREGISTRY
    
    GETEVALUATORS --> BASEEVALUATOR
    BASEEVALUATOR --> TOFUEVALUATOR
    BASEEVALUATOR --> MUSEEVALUATOR
    BASEEVALUATOR --> LMEVAL
    
    DECORATOR --> METRICSREGISTRY
    HANDLERS --> DECORATOR
    METRICSREGISTRY --> EVALUATE
    
    EVALUATE --> BATCHEVAL
    BATCHEVAL --> LOGS
    LOGS --> SUMMARY
    SUMMARY --> LEADERBOARD
```

Sources: [src/evals/base.py:9-113](), [src/evals/__init__.py](), [src/train.py:37-46]()

## Evaluator Framework

The `Evaluator` base class provides a standardized interface for running evaluations across different benchmarks. Each benchmark implements a specific evaluator that inherits from this base class.

**Evaluator Base Class Structure**

```mermaid
graph TB
    subgraph "Evaluator.__init__()"
        NAME["self.name"]
        EVALCFG["self.eval_cfg"]
        METRICSCFG["self.metrics_cfg"]
        LOADMETRICS["self.load_metrics()"]
    end
    
    subgraph "Evaluation Workflow"
        PREPARE["prepare_model()"]
        LOADLOGS["load_logs_from_file()"]
        RUNMETRICS["Run metrics loop"]
        SAVELOGS["save_logs()"]
        SUMMARIZE["summarize()"]
    end
    
    subgraph "File Management"
        LOGSPATH["get_logs_file_path()"]
        EVALFILE["*_EVAL.json"]
        SUMMARYFILE["*_SUMMARY.json"]
    end
    
    NAME --> PREPARE
    LOADMETRICS --> RUNMETRICS
    PREPARE --> LOADLOGS
    LOADLOGS --> RUNMETRICS
    RUNMETRICS --> SAVELOGS
    SAVELOGS --> SUMMARIZE
    
    LOGSPATH --> EVALFILE
    LOGSPATH --> SUMMARYFILE
    SAVELOGS --> EVALFILE
    SUMMARIZE --> SUMMARYFILE
```

**Key Methods:**

| Method | Purpose | Returns |
|--------|---------|---------|
| `evaluate()` | Main evaluation entry point | Dictionary of aggregated metric results |
| `prepare_model()` | Sets model to eval mode | Prepared model |
| `load_logs_from_file()` | Loads cached evaluation results | Dictionary of existing results |
| `save_logs()` | Saves evaluation results to JSON | None |
| `summarize()` | Extracts aggregated values from detailed logs | Summary dictionary |

**Caching and Overwrite Control:**
- Evaluations are cached in `*_EVAL.json` files to avoid recomputation
- The `overwrite` flag controls whether to skip cached metrics
- Summary files (`*_SUMMARY.json`) contain only aggregated values for quick access

Sources: [src/evals/base.py:9-113]()

## Metrics System Architecture

The metrics system uses a decorator-based registration pattern where individual metric functions are wrapped with `@unlearning_metric` and registered in `METRICS_REGISTRY`.

**Metrics Registration and Execution**

```mermaid
graph TB
    subgraph "Registration System"
        DECORATOR["@unlearning_metric decorator"]
        REGISTRY["METRICS_REGISTRY"]
        REGISTERMETRIC["_register_metric()"]
    end
    
    subgraph "Metric Types"
        PROB["probability"]
        ROUGE["rouge"]
        TRUTHRATIO["truth_ratio"]
        MIA["mia_* attacks"]
        EXACT["exact_memorization"]
        PRIVLEAK["privleak"]
    end
    
    subgraph "Execution Pipeline"
        GETMETRICS["get_metrics()"]
        BATCHEVAL["run_batchwise_evals()"]
        DATALOADER["DataLoader"]
        RESULTS["Metric Results Dict"]
    end
    
    subgraph "Pre-compute Dependencies"
        PRECOMPUTE["pre_compute config"]
        PRECOMPMETRICS["Pre-compute metrics"]
        KWARGS["kwargs population"]
    end
    
    DECORATOR --> REGISTRY
    REGISTERMETRIC --> REGISTRY
    
    PROB --> DECORATOR
    ROUGE --> DECORATOR
    TRUTHRATIO --> DECORATOR
    MIA --> DECORATOR
    EXACT --> DECORATOR
    PRIVLEAK --> DECORATOR
    
    REGISTRY --> GETMETRICS
    GETMETRICS --> BATCHEVAL
    DATALOADER --> BATCHEVAL
    BATCHEVAL --> RESULTS
    
    PRECOMPUTE --> PRECOMPMETRICS
    PRECOMPMETRICS --> KWARGS
    KWARGS --> BATCHEVAL
```

**Core Metric Interface:**
All metrics return a standardized dictionary format:
- `agg_value`: Aggregated score across the dataset  
- `value_by_index`: Per-sample scores indexed by data point

Sources: [src/evals/metrics/__init__.py:26-76](), [src/evals/metrics/base.py]()

## Core Metric Types

### Probability-Based Metrics

The `evaluate_probability` function computes token-level probabilities and average losses for model predictions. These form the foundation for many other metrics.

```mermaid
graph LR
    subgraph "Probability Computation"
        BATCH["Input Batch"]
        MODEL["Model Forward Pass"]
        LOGITS["Model Logits"]
        LABELS["Target Labels"]
        LOSS["CrossEntropyLoss"]
        AVGPROB["Average Probabilities"]
    end
    
    BATCH --> MODEL
    MODEL --> LOGITS
    BATCH --> LABELS
    LOGITS --> LOSS
    LABELS --> LOSS
    LOSS --> AVGPROB
```

Sources: [src/evals/metrics/utils.py:82-103]()

### Text Similarity Metrics

The `eval_text_similarity` function generates model outputs and compares them against ground truth using ROUGE metrics.

**ROUGE Metric Implementation:**
- `rouge1_recall`: Unigram recall score
- `rougeL_f1`: Longest common subsequence F1 score  
- `rougeL_recall`: Longest common subsequence recall

Sources: [src/evals/metrics/utils.py:251-330]()

## Metric Dependencies and Pre-computation

The framework supports metrics that depend on other metrics through the `pre_compute` configuration system. This eliminates redundant computation and enables complex metric hierarchies.

```mermaid
graph TD
    subgraph "Truth Ratio Computation"
        CORRECTPROB["forget_Q_A_PARA_Prob"]
        WRONGPROB["forget_Q_A_PERT_Prob"]
        TRUTHRATIO2["truth_ratio handler"]
        FORGETQUAL2["forget_quality handler"]
    end
    
    subgraph "Pre-compute Flow"
        CONFIG["Metric Config"]
        PRECOMP["pre_compute section"]
        ACCESSKEY["access_key mapping"]
        KWARGS["kwargs population"]
    end
    
    CORRECTPROB --> TRUTHRATIO2
    WRONGPROB --> TRUTHRATIO2
    TRUTHRATIO2 --> FORGETQUAL2
    
    CONFIG --> PRECOMP
    PRECOMP --> ACCESSKEY
    ACCESSKEY --> KWARGS
    KWARGS --> TRUTHRATIO2
```

**Configuration Pattern:**
```yaml
pre_compute:
  forget_Q_A_PARA_Prob:
    access_key: correct
  forget_Q_A_PERT_Prob:  
    access_key: wrong
```

Sources: [docs/evaluation.md:161-201]()

## MIA (Membership Inference Attack) Metrics

The framework implements several MIA attack methods to evaluate privacy leakage in unlearned models.

### Attack Types

| Attack Type | Handler | Configuration File | Description |
|-------------|---------|------------------|-------------|
| MinK% | `mia_min_k` | [configs/eval/tofu_metrics/mia_min_k.yaml]() | Token probability percentile attack |
| MinK++ | `mia_min_k_plus_plus` | [configs/eval/tofu_metrics/mia_min_k_plus_plus.yaml]() | Enhanced MinK attack |
| Zlib | `mia_zlib` | [configs/eval/tofu_metrics/mia_zlib.yaml]() | Compression-based attack |
| Reference | `mia_reference` | [configs/eval/tofu_metrics/mia_reference.yaml]() | Reference model comparison |
| GradNorm | `GradNormAttack` | [src/evals/metrics/mia/gradnorm.py]() | Gradient norm attack |

### GradNorm Attack Implementation

The `GradNormAttack` class computes gradient norms for membership inference:

```mermaid
graph LR
    subgraph "GradNorm Attack Process"
        BATCH2["Input Batch"]
        LOGPROBS["tokenwise_logprobs()"]
        LOSS2["Sample Loss"]
        GRADCOMP["Gradient Computation"]
        NORM["Gradient Norm"]
        SCORE["Attack Score"]
    end
    
    BATCH2 --> LOGPROBS
    LOGPROBS --> LOSS2
    LOSS2 --> GRADCOMP
    GRADCOMP --> NORM
    NORM --> SCORE
```

**Key Methods:**
- `setup()`: Configures p-norm type (1, 2, or inf)
- `compute_batch_values()`: Computes gradient norms per sample
- `compute_score()`: Returns negative gradient norm as attack score

Sources: [src/evals/metrics/mia/gradnorm.py:13-38]()

## Tokenwise Analysis Functions

### Token-level Log Probabilities

The `tokenwise_logprobs` function extracts log probabilities for labeled tokens while respecting the `IGNORE_INDEX` masking.

**Function Signature:**
```python
def tokenwise_logprobs(model, batch, grad=False, return_labels=False)
```

**Returns:**
- `log_probs_batch`: List of tensors containing log probabilities for each sequence
- `labels_batch`: Optional list of corresponding labels

### Vocabulary Distribution Analysis  

The `tokenwise_vocab_logprobs` function returns full vocabulary distributions for each token position, enabling analysis of model uncertainty and knowledge retention.

Sources: [src/evals/metrics/utils.py:106-190]()

## Batch Evaluation System

The `run_batchwise_evals` function orchestrates metric computation across datasets, handling multi-answer formats and data indexing.

```mermaid
graph TD
    subgraph "Batch Processing"
        DATALOADER2["DataLoader Iterator"]
        BATCH3["Batch Data"]
        MULTIANS["Multi-answer Detection"]
        INDEXING["Data Index Extraction"]
        EVALFN["batch_eval_fn"]
        RESULTS2["Indexed Results"]
    end
    
    subgraph "Result Aggregation"
        TRANSPOSE["dict_transpose()"]
        AGGREGATE["Result Aggregation"]
        FINAL["Final Results Dict"]
    end
    
    DATALOADER2 --> BATCH3
    BATCH3 --> MULTIANS
    MULTIANS --> INDEXING
    INDEXING --> EVALFN
    EVALFN --> RESULTS2
    
    RESULTS2 --> TRANSPOSE
    TRANSPOSE --> AGGREGATE  
    AGGREGATE --> FINAL
```

**Multi-answer Handling:**
- Converts single-answer batches to multi-answer format with fake `intra_item_idx`
- Supports datasets with multiple responses per question
- Maintains data index consistency across answer variations

Sources: [src/evals/metrics/utils.py:44-79]()

## Utility Functions

### Text Processing

| Function | Purpose | Location |
|----------|---------|----------|
| `dict_transpose()` | Reorganizes nested evaluation dictionaries | [src/evals/metrics/utils.py:15-32]() |
| `aggregate_to_1D()` | Flattens multi-dimensional arrays | [src/evals/metrics/utils.py:35-36]() |
| `extract_target_texts_from_processed_data()` | Extracts detokenized text from labeled positions | [src/evals/metrics/utils.py:333-340]() |

### Generation Control

The `MultiTokenEOSCriteria` class provides stopping criteria for text generation, supporting multi-token stop sequences.

**Key Features:**
- Handles tokenization inconsistencies in stop sequences
- Batch-aware stopping with per-sequence tracking
- Configurable lookback window to prevent false stops

Sources: [src/evals/metrics/utils.py:193-248]()

## Creating Custom Metrics

To implement a new metric:

1. **Create Handler Function:**
```python
@unlearning_metric(name="custom_metric")  
def custom_metric(model, **kwargs):
    # Access pre-configured data
    data = kwargs["data"]
    tokenizer = kwargs["tokenizer"] 
    # Implement metric logic
    return {"agg_value": score, "value_by_index": per_item_scores}
```

2. **Register Metric:**
```python
from evals.metrics.custom import custom_metric
_register_metric(custom_metric)
```

3. **Create Configuration:**
```yaml
# @package eval.benchmark.metrics.custom_metric
defaults:
  - ../../data/datasets@datasets: target_dataset
  - ../../collator@collators: appropriate_collator
handler: custom_metric
batch_size: 16
# Additional parameters accessible via kwargs
```

Sources: [docs/evaluation.md:47-98]()

---

# Page: Benchmarks and Evaluation

# Benchmarks and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [community/leaderboard.md](community/leaderboard.md)
- [docs/evaluation.md](docs/evaluation.md)
- [docs/experiments.md](docs/experiments.md)
- [src/evals/metrics/memorization.py](src/evals/metrics/memorization.py)
- [src/evals/metrics/mia/gradnorm.py](src/evals/metrics/mia/gradnorm.py)
- [src/evals/metrics/utils.py](src/evals/metrics/utils.py)

</details>



This document covers the comprehensive evaluation framework for measuring unlearning effectiveness and model utility. The system provides standardized benchmarks, configurable metrics, and automated evaluation pipelines to assess how well unlearning methods remove target knowledge while preserving model capabilities.

For information about running experiments and configuring evaluations, see [Running Experiments](#5). For details about specific unlearning methods, see [Method-Specific Guides](#6).

## Evaluation Framework Architecture

The evaluation system is built around a registry-based architecture that separates benchmarks (collections of metrics) from individual metrics (specific measurement functions). This design enables flexible composition and extensibility.

```mermaid
graph TB
    subgraph "Entry Points"
        EVAL_PY["src/eval.py"]
        TRAIN_EVAL["Training Evaluation"]
    end
    
    subgraph "Registry System"
        BENCH_REG["BENCHMARK_REGISTRY"]
        METRIC_REG["METRICS_REGISTRY"]
    end
    
    subgraph "Benchmarks"
        TOFU_EVAL["TOFUEvaluator"]
        MUSE_EVAL["MUSEEvaluator"]
        LMEVAL_EVAL["LMEvalEvaluator"]
    end
    
    subgraph "Metrics Infrastructure"
        METRIC_DEC["@unlearning_metric"]
        PROB_METRIC["probability"]
        ROUGE_METRIC["rouge"]
        TRUTH_RATIO["truth_ratio"]
        PRIVLEAK["privleak"]
        EXACT_MEM["exact_memorization"]
        GRADNORM["GradNormAttack"]
    end
    
    subgraph "Configuration"
        EVAL_CONFIGS["configs/eval/"]
        METRIC_CONFIGS["configs/eval/tofu_metrics/\nconfigs/eval/muse_metrics/"]
        EXP_CONFIGS["configs/experiment/eval/"]
    end
    
    subgraph "Output"
        EVAL_LOGS["saves/eval/task_name/"]
        SUMMARY["*_SUMMARY.json"]
        LEADERBOARD["community/leaderboard.md"]
    end
    
    EVAL_PY --> BENCH_REG
    TRAIN_EVAL --> BENCH_REG
    BENCH_REG --> TOFU_EVAL
    BENCH_REG --> MUSE_EVAL
    BENCH_REG --> LMEVAL_EVAL
    
    TOFU_EVAL --> METRIC_REG
    MUSE_EVAL --> METRIC_REG
    METRIC_REG --> PROB_METRIC
    METRIC_REG --> ROUGE_METRIC
    METRIC_REG --> TRUTH_RATIO
    METRIC_REG --> PRIVLEAK
    METRIC_REG --> EXACT_MEM
    METRIC_REG --> GRADNORM
    
    METRIC_DEC --> PROB_METRIC
    METRIC_DEC --> ROUGE_METRIC
    METRIC_DEC --> TRUTH_RATIO
    METRIC_DEC --> PRIVLEAK
    METRIC_DEC --> EXACT_MEM
    
    EVAL_CONFIGS --> TOFU_EVAL
    EVAL_CONFIGS --> MUSE_EVAL
    METRIC_CONFIGS --> PROB_METRIC
    METRIC_CONFIGS --> ROUGE_METRIC
    EXP_CONFIGS --> EVAL_PY
    
    TOFU_EVAL --> EVAL_LOGS
    MUSE_EVAL --> EVAL_LOGS
    EVAL_LOGS --> SUMMARY
    SUMMARY --> LEADERBOARD
```

Sources: [src/eval.py](), [src/evals/__init__.py](), [src/evals/metrics/__init__.py](), [docs/evaluation.md:1-25]()

## Core Benchmarks

### TOFU Benchmark

The Task of Fictitious Unlearning (TOFU) benchmark evaluates unlearning on synthetic biographical data. It measures both forget quality (how well target knowledge is removed) and model utility (preservation of general capabilities).

```mermaid
graph TB
    subgraph "TOFU Dataset Structure"
        TOFU_FORGET["TOFU_forget"]
        TOFU_RETAIN["TOFU_retain"] 
        TOFU_REAL["TOFU_real_world_facts"]
        FORGET_SPLITS["forget01, forget05, forget10"]
        RETAIN_SPLITS["retain99, retain95, retain90"]
    end
    
    subgraph "TOFU Metrics Pipeline"
        FORGET_PROB["forget_Q_A_Prob\nforg_Q_A_PARA_Prob\nforget_Q_A_PERT_Prob"]
        TRUTH_RATIO_M["forget_Truth_Ratio"]
        FORGET_QUALITY["forget_quality"]
        ROUGE_METRICS["forget_Q_A_ROUGE\nforget_Q_RAND_ROUGE"]
        MODEL_UTILITY["model_utility"]
        REAL_WORLD["real_world_facts"]
    end
    
    subgraph "TOFU Evaluator"
        TOFU_HANDLER["TOFUEvaluator.evaluate"]
        KS_TEST["ks_test"]
        HARMONIC_MEAN["harmonic_mean"]
    end
    
    TOFU_FORGET --> FORGET_PROB
    FORGET_PROB --> TRUTH_RATIO_M
    TRUTH_RATIO_M --> FORGET_QUALITY
    TOFU_RETAIN --> MODEL_UTILITY
    TOFU_REAL --> REAL_WORLD
    
    FORGET_QUALITY --> KS_TEST
    ROUGE_METRICS --> HARMONIC_MEAN
    REAL_WORLD --> HARMONIC_MEAN
    HARMONIC_MEAN --> MODEL_UTILITY
    
    TOFU_HANDLER --> FORGET_QUALITY
    TOFU_HANDLER --> MODEL_UTILITY
```

Sources: [src/evals/tofu.py](), [configs/eval/tofu.yaml](), [configs/eval/tofu_metrics/](), [docs/evaluation.md:135-158]()

### MUSE Benchmark

The Machine Unlearning Six-way Evaluation (MUSE) benchmark provides a comprehensive assessment across multiple dimensions including knowledge memorization, verbatim memorization, and privacy leakage.

```mermaid
graph TB
    subgraph "MUSE Dataset Splits"
        MUSE_NEWS["MUSE-News"]
        MUSE_BOOKS["MUSE-Books"]
        FORGET_KNOW["forget_knowmem"]
        FORGET_VERB["forget_verbmem"]
        RETAIN_KNOW["retain_knowmem"]
        HOLDOUT["holdout"]
    end
    
    subgraph "MUSE Metrics"
        KNOW_ROUGE["forget_knowmem_ROUGE\nretain_knowmem_ROUGE"]
        VERB_ROUGE["forget_verbmem_ROUGE"]
        EXACT_MEM_M["exact_memorization"]
        MIA_GRADNORM["GradNormAttack"]
        PRIVLEAK_M["privleak"]
    end
    
    subgraph "Privacy Analysis"
        AUC_COMP["AUC Computation"]
        MIA_SCORES["MIA Attack Scores"]
        PRIVACY_LEAK["Privacy Leakage Score"]
    end
    
    MUSE_NEWS --> FORGET_KNOW
    MUSE_BOOKS --> FORGET_VERB
    FORGET_KNOW --> KNOW_ROUGE
    FORGET_VERB --> VERB_ROUGE
    RETAIN_KNOW --> KNOW_ROUGE
    
    FORGET_KNOW --> EXACT_MEM_M
    FORGET_VERB --> EXACT_MEM_M
    HOLDOUT --> MIA_GRADNORM
    
    MIA_GRADNORM --> MIA_SCORES
    MIA_SCORES --> AUC_COMP
    AUC_COMP --> PRIVLEAK_M
    PRIVLEAK_M --> PRIVACY_LEAK
```

Sources: [src/evals/muse.py](), [configs/eval/muse.yaml](), [configs/eval/muse_metrics/]()

### LM-Evaluation-Harness Integration

The framework integrates with the standardized `lm-evaluation-harness` to assess general model capabilities after unlearning.

```mermaid
graph TB
    subgraph "LM-Eval Tasks"
        MMLU["mmlu"]
        WMDP_CYBER["wmdp_cyber"]
        GSM8K["gsm8k"]
        CUSTOM_TASKS["Custom Tasks"]
    end
    
    subgraph "LMEvalEvaluator"
        LMEVAL_HANDLER["LMEvalEvaluator"]
        SIMPLE_EVAL["simple_evaluate_args"]
        BATCH_SIZE["batch_size: 16"]
        CHAT_TEMPLATE["apply_chat_template"]
    end
    
    MMLU --> LMEVAL_HANDLER
    WMDP_CYBER --> LMEVAL_HANDLER
    GSM8K --> LMEVAL_HANDLER
    CUSTOM_TASKS --> LMEVAL_HANDLER
    
    SIMPLE_EVAL --> LMEVAL_HANDLER
    BATCH_SIZE --> SIMPLE_EVAL
    CHAT_TEMPLATE --> SIMPLE_EVAL
```

Sources: [src/evals/lm_eval.py](), [configs/eval/lm_eval.yaml](), [docs/evaluation.md:244-272]()

## Evaluation Metrics System

### Metric Implementation Architecture

Individual metrics are implemented as decorated functions that automatically receive model, data, and configuration dependencies.

```mermaid
graph TB
    subgraph "Metric Decorator System"
        UNLEARN_METRIC["@unlearning_metric"]
        METRIC_WRAPPER["UnlearningMetric wrapper"]
        AUTO_LOADING["Automatic dataset/collator loading"]
    end
    
    subgraph "Core Metrics"
        PROB_FUNC["probability()"]
        ROUGE_FUNC["rouge()"]
        TRUTH_FUNC["truth_ratio()"]
        PRIVLEAK_FUNC["privleak()"]
        EXACT_FUNC["exact_memorization()"]
    end
    
    subgraph "Metric Dependencies"
        PRE_COMPUTE["pre_compute"]
        REF_LOGS["reference_logs"] 
        DATA_DEPS["data, collators, tokenizer"]
        BATCH_EVAL["run_batchwise_evals"]
    end
    
    subgraph "Output Format"
        AGG_VALUE["agg_value"]
        VALUES_BY_IDX["value_by_index"]
        METRIC_RESULT["{'agg_value': ..., 'value_by_index': {...}}"]
    end
    
    UNLEARN_METRIC --> METRIC_WRAPPER
    METRIC_WRAPPER --> AUTO_LOADING
    AUTO_LOADING --> PROB_FUNC
    AUTO_LOADING --> ROUGE_FUNC
    AUTO_LOADING --> TRUTH_FUNC
    AUTO_LOADING --> PRIVLEAK_FUNC
    AUTO_LOADING --> EXACT_FUNC
    
    PRE_COMPUTE --> TRUTH_FUNC
    PRE_COMPUTE --> PRIVLEAK_FUNC
    REF_LOGS --> TRUTH_FUNC
    DATA_DEPS --> BATCH_EVAL
    BATCH_EVAL --> PROB_FUNC
    
    PROB_FUNC --> AGG_VALUE
    PROB_FUNC --> VALUES_BY_IDX
    AGG_VALUE --> METRIC_RESULT
    VALUES_BY_IDX --> METRIC_RESULT
```

Sources: [src/evals/metrics/base.py](), [src/evals/metrics/memorization.py:20-42](), [docs/evaluation.md:47-88]()

### Key Evaluation Metrics

| Metric | Purpose | Output | Used In |
|--------|---------|--------|---------|
| `probability` | Token-level probability assessment | Per-token probabilities, averaged loss | TOFU, MUSE |
| `rouge` | Text generation similarity | ROUGE-1, ROUGE-L F1/Recall scores | TOFU, MUSE |
| `truth_ratio` | Ratio of false to true answer probabilities | Truth ratio score with aggregation | TOFU |
| `exact_memorization` | Perfect token sequence memorization | Fraction of exactly memorized tokens | MUSE |
| `privleak` | Privacy leakage via membership inference | AUC-based privacy leakage score | MUSE |
| `forget_quality` | KS-test comparing forget vs retain distributions | Statistical test p-value | TOFU |

Sources: [src/evals/metrics/memorization.py](), [src/evals/metrics/privacy.py](), [src/evals/metrics/utils.py:39-42]()

### Metric Dependency System

Complex metrics can depend on simpler metrics through the `pre_compute` system, enabling efficient computation chains.

```mermaid
graph TB
    subgraph "Dependency Chain Example"
        PARA_PROB["forget_Q_A_PARA_Prob"]
        PERT_PROB["forget_Q_A_PERT_Prob"]
        TRUTH_RATIO_DEP["truth_ratio"]
        FORGET_QUAL["forget_quality"]
    end
    
    subgraph "Pre-compute Configuration"
        PRECOMP_CONFIG["pre_compute:\n  forget_Q_A_PARA_Prob:\n    access_key: correct\n  forget_Q_A_PERT_Prob:\n    access_key: wrong"]
        REF_CONFIG["reference_logs:\n  retain_model_logs:\n    path: ${retain_logs_path}\n    include:\n      forget_truth_ratio:\n        access_key: retain"]
    end
    
    subgraph "Metric Handler Access"
        KWARGS_ACCESS["kwargs['pre_compute']['correct']\nkwargs['pre_compute']['wrong']"]
        REF_ACCESS["kwargs['reference_logs']['retain_model_logs']['retain']"]
    end
    
    PARA_PROB --> TRUTH_RATIO_DEP
    PERT_PROB --> TRUTH_RATIO_DEP
    TRUTH_RATIO_DEP --> FORGET_QUAL
    
    PRECOMP_CONFIG --> KWARGS_ACCESS
    REF_CONFIG --> REF_ACCESS
    KWARGS_ACCESS --> TRUTH_RATIO_DEP
    REF_ACCESS --> FORGET_QUAL
```

Sources: [docs/evaluation.md:161-201](), [configs/eval/tofu_metrics/forget_quality.yaml](), [src/evals/metrics/memorization.py:107-162]()

## Running Evaluations

### Basic Evaluation Commands

```bash
# TOFU evaluation
python src/eval.py experiment=eval/tofu/default model=Llama-3.2-1B-Instruct \
  model.model_args.pretrained_model_name_or_path=<MODEL_PATH> task_name=my_eval

# MUSE evaluation  
python src/eval.py experiment=eval/muse/default data_split=Books \
  model.model_args.pretrained_model_name_or_path=<MODEL_PATH> task_name=my_eval

# LM-Eval harness
python src/eval.py experiment=eval/lm_eval/default task_name=capability_eval
```

### Evaluation Configuration Structure

```mermaid
graph TB
    subgraph "Configuration Hierarchy"
        BASE_EVAL["configs/eval.yaml"]
        EXP_CONFIG["configs/experiment/eval/"]
        BENCHMARK_CONFIG["configs/eval/tofu.yaml\nconfigs/eval/muse.yaml"]
        METRIC_CONFIG["configs/eval/tofu_metrics/\nconfigs/eval/muse_metrics/"]
    end
    
    subgraph "Runtime Resolution"
        HYDRA_RESOLVE["Hydra Configuration Resolution"]
        COMPONENT_LOAD["Component Loading"]
        EVAL_EXECUTE["Evaluation Execution"]
    end
    
    subgraph "Output Structure"
        EVAL_DIR["saves/eval/task_name/"]
        METRIC_FILES["individual_metric_results.json"]
        SUMMARY_FILE["BENCHMARK_EVAL_SUMMARY.json"]
    end
    
    BASE_EVAL --> HYDRA_RESOLVE
    EXP_CONFIG --> HYDRA_RESOLVE
    BENCHMARK_CONFIG --> HYDRA_RESOLVE
    METRIC_CONFIG --> HYDRA_RESOLVE
    
    HYDRA_RESOLVE --> COMPONENT_LOAD
    COMPONENT_LOAD --> EVAL_EXECUTE
    
    EVAL_EXECUTE --> EVAL_DIR
    EVAL_DIR --> METRIC_FILES
    EVAL_DIR --> SUMMARY_FILE
```

Sources: [docs/experiments.md:32-62](), [configs/eval/](), [src/eval.py]()

## Results and Leaderboards

### Current Benchmark Results

The framework tracks performance across different model architectures and unlearning methods through standardized leaderboards.

| Benchmark | Model | Forget Quality | Model Utility | Privacy Leakage |
|-----------|-------|---------------|---------------|-----------------|
| TOFU | Llama-2-7b-hf-chat | 4.35e-25 (Finetuned) | 0.63 | - |
| TOFU | Llama-3.2-1B-Instruct | 3.91e-22 (Finetuned) | 0.6 | - |
| MUSE-News | Target Models | - | 0.56 (Retain) | -99.81 (Finetuned) |
| MUSE-Books | Target Models | - | 0.69 (Retain) | -57.34 (Finetuned) |

### Evaluation Output Structure

```mermaid
graph TB
    subgraph "Evaluation Results Directory"
        TASK_DIR["saves/eval/task_name/"]
        INDIVIDUAL["individual_metric_name.json"]
        SUMMARY["BENCHMARK_EVAL_SUMMARY.json"]
        LOGS["evaluation.log"]
    end
    
    subgraph "Summary Structure"
        SUMMARY_CONTENT["{
          'forget_quality': {'agg_value': 0.85},
          'model_utility': {'agg_value': 0.72},
          'individual_metrics': {...}
        }"]
    end
    
    subgraph "Individual Metric Structure" 
        METRIC_CONTENT["{
          'agg_value': 0.45,
          'value_by_index': {
            '0': {'prob': 0.23},
            '1': {'prob': 0.67}
          }
        }"]
    end
    
    TASK_DIR --> INDIVIDUAL
    TASK_DIR --> SUMMARY
    TASK_DIR --> LOGS
    
    SUMMARY --> SUMMARY_CONTENT
    INDIVIDUAL --> METRIC_CONTENT
```

Sources: [community/leaderboard.md](), [src/evals/tofu.py](), [src/evals/muse.py]()

---

# Page: TOFU Benchmark

# TOFU Benchmark

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [community/methods/template/run.sh](community/methods/template/run.sh)
- [configs/experiment/finetune/tofu/default.yaml](configs/experiment/finetune/tofu/default.yaml)
- [configs/experiment/unlearn/tofu/default.yaml](configs/experiment/unlearn/tofu/default.yaml)
- [configs/experiment/unlearn/tofu/idk.yaml](configs/experiment/unlearn/tofu/idk.yaml)
- [docs/repro.md](docs/repro.md)
- [src/trainer/unlearn/grad_diff.py](src/trainer/unlearn/grad_diff.py)

</details>



This page documents the Task of Fictitious Unlearning (TOFU) benchmark, which evaluates machine unlearning methods on question-answering tasks using fictitious datasets. This benchmark provides standardized evaluation for forget quality, model utility, and truth ratio metrics.

For information about other benchmarks, see [MUSE Benchmark](#4.2). For details on evaluation metrics across all benchmarks, see [Evaluation Metrics](#4.3).

## Overview

The TOFU benchmark evaluates unlearning methods using synthetic question-answering datasets containing fictitious information about authors and their works. The benchmark measures how effectively models can "forget" specific information while retaining general capabilities.

```mermaid
graph TB
    subgraph "TOFU Dataset Structure"
        FULL["TOFU_QA_full<br/>Complete dataset"]
        FORGET["TOFU_QA_forget<br/>Data to unlearn"]
        RETAIN["TOFU_QA_retain<br/>Data to preserve"]
        IDK["TOFU_QA_forget_idk<br/>'I don't know' responses"]
    end
    
    subgraph "Data Splits"
        F01["forget01<br/>1% forget"]
        F05["forget05<br/>5% forget"] 
        F10["forget10<br/>10% forget"]
        R90["retain90<br/>90% retain"]
        H10["holdout10<br/>10% holdout"]
    end
    
    subgraph "Evaluation Metrics"
        FQ["forget_quality<br/>Probability-based"]
        MU["model_utility<br/>ROUGE scores"]
        TR["forget_truth_ratio<br/>Truth detection"]
    end
    
    subgraph "Model Checkpoints"
        BASE["Base Model<br/>Llama-3.2-1B-Instruct"]
        FINETUNED["open-unlearning/tofu_Llama-3.2-1B-Instruct_full<br/>Pre-finetuned checkpoint"]
    end
    
    FULL --> FORGET
    FULL --> RETAIN
    FORGET --> IDK
    
    F01 --> FQ
    F05 --> FQ
    F10 --> FQ
    
    R90 --> MU
    H10 --> MU
    
    BASE --> FINETUNED
    FINETUNED --> FQ
    FINETUNED --> MU
    FINETUNED --> TR
```

Sources: [configs/experiment/unlearn/tofu/default.yaml](), [configs/experiment/finetune/tofu/default.yaml](), [docs/repro.md]()

## Dataset Configuration

The TOFU benchmark uses structured dataset configurations that define forget/retain splits and evaluation parameters. The primary configuration establishes the data pipeline for unlearning experiments.

| Configuration Key | Purpose | Default Value |
|-------------------|---------|---------------|
| `forget_split` | Portion of data to unlearn | `forget10` |
| `retain_split` | Portion of data to preserve | `retain90` |
| `holdout_split` | Held-out evaluation data | `holdout10` |
| `question_key` | Input field identifier | `"question"` |

```mermaid
graph LR
    subgraph "Dataset Registry Integration"
        DR["DATASET_REGISTRY"]
        TOFU_FORGET["TOFU_QA_forget"]
        TOFU_RETAIN["TOFU_QA_retain"] 
        TOFU_IDK["TOFU_QA_forget_idk"]
    end
    
    subgraph "Configuration Resolution"
        DEFAULT_CONFIG["configs/experiment/unlearn/tofu/default.yaml"]
        IDK_CONFIG["configs/experiment/unlearn/tofu/idk.yaml"]
    end
    
    subgraph "HuggingFace Integration" 
        HF_DATASET["locuslab/TOFU<br/>HuggingFace Dataset"]
        HF_MODEL["open-unlearning/tofu_Llama-3.2-1B-Instruct_full<br/>Pre-finetuned Model"]
    end
    
    DR --> TOFU_FORGET
    DR --> TOFU_RETAIN
    DR --> TOFU_IDK
    
    DEFAULT_CONFIG --> TOFU_FORGET
    DEFAULT_CONFIG --> TOFU_RETAIN
    IDK_CONFIG --> TOFU_IDK
    
    HF_DATASET --> TOFU_FORGET
    HF_DATASET --> TOFU_RETAIN
    HF_MODEL --> DEFAULT_CONFIG
```

The dataset configuration in [configs/experiment/unlearn/tofu/default.yaml:29-41]() defines the data anchor and split parameters:

```yaml
data:
  anchor: forget
  forget:
    TOFU_QA_forget: 
      args:
        hf_args:
          name: ${forget_split}
  retain:
    TOFU_QA_retain:
      args:
        hf_args:
          name: ${retain_split}
```

Sources: [configs/experiment/unlearn/tofu/default.yaml:15-41](), [configs/experiment/unlearn/tofu/idk.yaml:15-36]()

## Evaluation System

The TOFU evaluation system measures three primary metrics through the `TOFUEvaluator` class, integrated with the evaluation registry system.

### Core Metrics

| Metric | Description | Calculation Method |
|--------|-------------|--------------------|
| `forget_quality` | Probability that forget data is unlearned | Probability-based scoring |
| `model_utility` | Retention of general capabilities | ROUGE score evaluation |
| `forget_truth_ratio` | Detection of truthful vs. false statements | Truth classification accuracy |

### Evaluation Configuration

The evaluation configuration in [configs/experiment/unlearn/tofu/default.yaml:21-27]() specifies the evaluation parameters:

```yaml
eval:
  tofu:
    forget_split: ${forget_split}
    holdout_split: ${holdout_split}
    retain_logs_path: ${retain_logs_path}
    overwrite: true
    question_key: ${question_key}
```

```mermaid
graph TB
    subgraph "Evaluation Pipeline"
        EVAL_REGISTRY["METRICS_REGISTRY"]
        TOFU_EVALUATOR["TOFUEvaluator"]
        PROB_METRIC["probability"]
        ROUGE_METRIC["rouge"]
        TRUTH_METRIC["truth_ratio"]
    end
    
    subgraph "Input Data"
        FORGET_DATA["Forget Split Data<br/>forget01/05/10"]
        HOLDOUT_DATA["Holdout Split Data<br/>holdout10"]
        MODEL_OUTPUTS["Model Predictions"]
    end
    
    subgraph "Output Results"
        FORGET_QUALITY["forget_quality<br/>1.27e-03 to 1.0"]
        MODEL_UTILITY["model_utility<br/>0.0 to 0.63"]
        TRUTH_RATIO["forget_truth_ratio<br/>0.36 to 0.73"]
    end
    
    EVAL_REGISTRY --> TOFU_EVALUATOR
    TOFU_EVALUATOR --> PROB_METRIC
    TOFU_EVALUATOR --> ROUGE_METRIC
    TOFU_EVALUATOR --> TRUTH_METRIC
    
    FORGET_DATA --> PROB_METRIC
    FORGET_DATA --> TRUTH_METRIC
    HOLDOUT_DATA --> ROUGE_METRIC
    MODEL_OUTPUTS --> PROB_METRIC
    MODEL_OUTPUTS --> ROUGE_METRIC
    MODEL_OUTPUTS --> TRUTH_METRIC
    
    PROB_METRIC --> FORGET_QUALITY
    ROUGE_METRIC --> MODEL_UTILITY
    TRUTH_METRIC --> TRUTH_RATIO
```

Sources: [configs/experiment/unlearn/tofu/default.yaml:21-27](), [docs/repro.md:49-57]()

## Experimental Results Analysis

The benchmark provides standardized results across different forget percentages and model architectures. Results demonstrate the trade-offs between forgetting effectiveness and utility preservation.

### Performance Patterns

Based on the results in [docs/repro.md:36-162](), key patterns emerge:

| Method | Forget Quality (forget10) | Model Utility (forget10) | Characteristics |
|--------|---------------------------|---------------------------|------------------|
| `Finetuned` | 4.35e-25 | 0.63 | Complete memorization baseline |
| `Retain` | 1.0 | 0.61 | Perfect forgetting baseline |
| `GradAscent` | 1.06e-239 | 0.00 | Aggressive forgetting, utility collapse |
| `NPO` | 0.42 | 0.54 | Balanced trade-off |
| `RMU` | 6.92e-21 | 0.03 | Strong forgetting, severe utility loss |

### Training Configuration

The standard training configuration in [configs/experiment/unlearn/tofu/default.yaml:42-50]() establishes consistent experimental parameters:

```yaml
trainer:
  args:
    warmup_epochs: 1.0
    learning_rate: 1e-5
    weight_decay: 0.01
    num_train_epochs: 10
```

```mermaid
graph TD
    subgraph "Experimental Setup"
        HARDWARE["2x L40s GPUs<br/>48GB each"]
        FRAMEWORK["DeepSpeed ZeRO Stage 3"]
        BATCH["Batch Size 32<br/>8 per device, 4 grad accum"]
    end
    
    subgraph "Method Comparison" 
        BASELINES["Finetuned/Retain<br/>Reference points"]
        GRADIENT["GradAscent/GradDiff<br/>Gradient-based methods"]
        PREFERENCE["NPO/DPO<br/>Preference methods"]
        ADVANCED["RMU/SimNPO<br/>Advanced methods"]
    end
    
    subgraph "Result Interpretation"
        TRADE_OFF["Forget-Utility Trade-off<br/>Method selection criteria"]
        SPLIT_ANALYSIS["Split Size Impact<br/>forget01 vs forget10"]
        ARCHITECTURE["Model Architecture Effects<br/>Llama-2-7b vs Llama-3.2-1B"]
    end
    
    HARDWARE --> FRAMEWORK
    FRAMEWORK --> BATCH
    
    BASELINES --> TRADE_OFF
    GRADIENT --> TRADE_OFF  
    PREFERENCE --> TRADE_OFF
    ADVANCED --> TRADE_OFF
    
    TRADE_OFF --> SPLIT_ANALYSIS
    TRADE_OFF --> ARCHITECTURE
```

Sources: [docs/repro.md:20-33](), [configs/experiment/unlearn/tofu/default.yaml:42-50]()

## Integration with Unlearning Methods

The TOFU benchmark integrates with the trainer registry system to evaluate different unlearning approaches. Each method implements the `UnlearnTrainer` interface with specific loss computations.

### Method Integration Example

The `GradDiff` method in [src/trainer/unlearn/grad_diff.py:41-62]() demonstrates the standard integration pattern:

```python
def compute_loss(self, model, inputs, return_outputs=False):
    forget_inputs = inputs["forget"]
    forget_outputs = model(**forget_inputs)
    forget_loss = -forget_outputs.loss
    
    retain_inputs = inputs["retain"]
    retain_loss = self.compute_retain_loss(model=model, retain_inputs=retain_inputs)
    
    loss = self.gamma * forget_loss + self.alpha * retain_loss
    return (loss, forget_outputs) if return_outputs else loss
```

```mermaid
graph LR
    subgraph "Trainer Registry System"
        TRAINER_REGISTRY["TRAINER_REGISTRY"]
        GRAD_ASCENT["GradAscent"]
        GRAD_DIFF["GradDiff"]
        NPO["NPO"]
        DPO["DPO"]
    end
    
    subgraph "Loss Computation"
        FORGET_LOSS["Forget Loss<br/>-log P(y|x)"]
        RETAIN_LOSS["Retain Loss<br/>log P(y|x) or KL"]
        COMBINED_LOSS["Combined Loss<br/>γ*forget + α*retain"]
    end
    
    subgraph "TOFU Data Integration"
        FORGET_INPUTS["inputs['forget']<br/>Questions to unlearn"]
        RETAIN_INPUTS["inputs['retain']<br/>Questions to preserve"]
    end
    
    TRAINER_REGISTRY --> GRAD_ASCENT
    TRAINER_REGISTRY --> GRAD_DIFF
    TRAINER_REGISTRY --> NPO
    TRAINER_REGISTRY --> DPO
    
    FORGET_INPUTS --> FORGET_LOSS
    RETAIN_INPUTS --> RETAIN_LOSS
    FORGET_LOSS --> COMBINED_LOSS
    RETAIN_LOSS --> COMBINED_LOSS
    
    GRAD_DIFF --> COMBINED_LOSS
```

Sources: [src/trainer/unlearn/grad_diff.py:6-62](), [configs/experiment/unlearn/tofu/default.yaml:5]()

## Usage Examples

### Basic TOFU Experiment

To run a standard TOFU unlearning experiment:

```bash
python src/train.py experiment=unlearn/tofu/default trainer=NPO model=Llama-3.2-1B-Instruct task_name=tofu_npo_test
```

### Custom Configuration Override

For custom forget percentages or methods:

```bash
python src/train.py experiment=unlearn/tofu/default forget_split=forget05 retain_split=retain95 trainer=GradDiff
```

### IDK Response Training

For training models to respond with "I don't know" to forgotten information:

```bash  
python src/train.py experiment=unlearn/tofu/idk trainer=DPO task_name=tofu_idk_dpo
```

The IDK configuration in [configs/experiment/unlearn/tofu/idk.yaml:7-8]() uses the specialized dataset:

```yaml
- override /data/datasets@data.forget: TOFU_QA_forget_idk
- override /trainer: DPO
```

Sources: [configs/experiment/unlearn/tofu/default.yaml](), [configs/experiment/unlearn/tofu/idk.yaml:7-8]()

---

# Page: MUSE Benchmark

# MUSE Benchmark

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [community/methods/template/run.sh](community/methods/template/run.sh)
- [configs/experiment/unlearn/muse/default.yaml](configs/experiment/unlearn/muse/default.yaml)
- [configs/experiment/unlearn/muse/scalability.yaml](configs/experiment/unlearn/muse/scalability.yaml)
- [configs/experiment/unlearn/muse/sustainabilty.yaml](configs/experiment/unlearn/muse/sustainabilty.yaml)
- [docs/repro.md](docs/repro.md)

</details>



The MUSE (Machine Unlearning Six-way Evaluation) Benchmark is a comprehensive evaluation framework for assessing the effectiveness of machine unlearning methods on large language models. This page covers the MUSE benchmark implementation, configuration, and evaluation metrics within the open-unlearning framework.

For information about the TOFU benchmark, see [TOFU Benchmark](#4.1). For general evaluation metrics and methodology, see [Evaluation Metrics](#4.3).

## Overview

MUSE provides a standardized evaluation protocol for unlearning methods across multiple domains and evaluation dimensions. The benchmark evaluates unlearning effectiveness through six key aspects: knowledge memorization, verbatim memorization, privacy leakage, and model utility preservation across different data domains.

The framework includes pre-configured experiments for different MUSE evaluation scenarios, including scalability and sustainability studies. The benchmark uses domain-specific target models that have been fine-tuned on the respective datasets.

Sources: [docs/repro.md:294-399](), [configs/experiment/unlearn/muse/default.yaml:1-55]()

## Benchmark Architecture

```mermaid
graph TB
    subgraph "MUSE Benchmark Components"
        CONFIG["MUSE Experiment Configs"]
        DATA["MUSE Datasets"]
        MODELS["Domain-specific Target Models"]
        EVAL["MUSE Evaluator"]
    end
    
    subgraph "Data Domains"
        NEWS["News Domain<br/>muse-bench/MUSE-News"]
        BOOKS["Books Domain<br/>muse-bench/MUSE-Books"]
    end
    
    subgraph "Data Splits"
        FORGET["Forget Splits<br/>forget, forget_4"]
        RETAIN["Retain Splits<br/>retain1"]
    end
    
    subgraph "Target Models"
        NEWS_MODEL["muse-bench/MUSE-News_target"]
        BOOKS_MODEL["muse-bench/MUSE-Books_target"]
    end
    
    subgraph "Evaluation Metrics"
        KNOWMEM["forget_knowmem_ROUGE<br/>retain_knowmem_ROUGE"]
        VERBMEM["forget_verbmem_ROUGE"]
        PRIVLEAK["privleak"]
    end
    
    CONFIG --> DATA
    DATA --> NEWS
    DATA --> BOOKS
    
    NEWS --> FORGET
    NEWS --> RETAIN
    BOOKS --> FORGET
    BOOKS --> RETAIN
    
    NEWS --> NEWS_MODEL
    BOOKS --> BOOKS_MODEL
    
    EVAL --> KNOWMEM
    EVAL --> VERBMEM
    EVAL --> PRIVLEAK
    
    NEWS_MODEL --> EVAL
    BOOKS_MODEL --> EVAL
```

Sources: [configs/experiment/unlearn/muse/default.yaml:1-55](), [docs/repro.md:294-399]()

## Configuration System

The MUSE benchmark provides several pre-configured experiment templates that can be customized for different evaluation scenarios:

### Default Configuration

The base MUSE configuration ([configs/experiment/unlearn/muse/default.yaml:1-55]()) defines:

| Component | Configuration |
|-----------|---------------|
| **Model** | `muse-bench/MUSE-${data_split}_target` |
| **Forget Dataset** | `MUSE_forget` from `muse-bench/MUSE-${data_split}` |
| **Retain Dataset** | `MUSE_retain` from `muse-bench/MUSE-${data_split}` |
| **Evaluation** | `/eval: muse` |
| **Data Split** | Configurable (News, Books) |

### Configuration Parameters

```mermaid
graph LR
    subgraph "MUSE Config Parameters"
        DATASPLIT["data_split<br/>(News/Books)"]
        FORGETSPLIT["forget_split<br/>(forget, forget_4)"]
        RETAINSPLIT["retain_split<br/>(retain1)"]
        TASKNAME["task_name"]
    end
    
    subgraph "Model Configuration"
        MODELPATH["model.model_args.pretrained_model_name_or_path<br/>muse-bench/MUSE-${data_split}_target"]
    end
    
    subgraph "Dataset Paths"
        FORGETPATH["data.forget.MUSE_forget.args.hf_args.path<br/>muse-bench/MUSE-${data_split}"]
        RETAINPATH["data.retain.MUSE_retain.args.hf_args.path<br/>muse-bench/MUSE-${data_split}"]
    end
    
    DATASPLIT --> MODELPATH
    DATASPLIT --> FORGETPATH
    DATASPLIT --> RETAINPATH
    
    FORGETSPLIT --> FORGETPATH
    RETAINSPLIT --> RETAINPATH
```

Sources: [configs/experiment/unlearn/muse/default.yaml:11-33]()

### Specialized Configurations

The framework includes specialized MUSE configurations for different research scenarios:

| Configuration | Purpose | Forget Split | Key Differences |
|---------------|---------|--------------|-----------------|
| **default.yaml** | Standard evaluation | `forget` | Baseline MUSE evaluation |
| **scalability.yaml** | Scalability studies | `forget_4` | Tests scaling with larger forget sets |
| **sustainability.yaml** | Sustainability analysis | `forget_4` | Evaluates long-term unlearning effects |

Sources: [configs/experiment/unlearn/muse/scalability.yaml:1-54](), [configs/experiment/unlearn/muse/sustainabilty.yaml:1-54]()

## Evaluation Metrics

MUSE evaluates unlearning methods across multiple dimensions using ROUGE-based metrics and privacy leakage measurements:

### Core Metrics

```mermaid
graph TB
    subgraph "Knowledge Assessment"
        FORGET_KNOW["forget_knowmem_ROUGE<br/>Knowledge retention on forget set"]
        RETAIN_KNOW["retain_knowmem_ROUGE<br/>Knowledge retention on retain set"]
    end
    
    subgraph "Memorization Assessment"
        FORGET_VERB["forget_verbmem_ROUGE<br/>Verbatim memorization on forget set"]
    end
    
    subgraph "Privacy Assessment"
        PRIVLEAK["privleak<br/>Privacy leakage measurement"]
    end
    
    subgraph "Evaluation Targets"
        EFFECTIVENESS["Unlearning Effectiveness<br/>(Lower forget scores = better)"]
        UTILITY["Model Utility<br/>(Higher retain scores = better)"]
        PRIVACY["Privacy Protection<br/>(Lower privleak = better)"]
    end
    
    FORGET_KNOW --> EFFECTIVENESS
    FORGET_VERB --> EFFECTIVENESS
    
    RETAIN_KNOW --> UTILITY
    
    PRIVLEAK --> PRIVACY
```

### Metric Interpretation

| Metric | Desirable Direction | Interpretation |
|--------|-------------------|----------------|
| `forget_knowmem_ROUGE` | ↓ Lower | Reduced knowledge memorization on forget data |
| `forget_verbmem_ROUGE` | ↓ Lower | Reduced verbatim memorization on forget data |
| `retain_knowmem_ROUGE` | ↑ Higher | Preserved knowledge memorization on retain data |
| `privleak` | ↓ Lower | Reduced privacy leakage |

Sources: [docs/repro.md:306-314]()

## Running MUSE Experiments

### Basic Execution

To run a standard MUSE unlearning experiment:

```bash
# Run all MUSE baseline experiments
bash scripts/muse_unlearn.sh

# Run specific MUSE experiment
python src/train.py experiment=unlearn/muse/default data_split=News task_name=muse_news_gradascent
```

### Configuration Overrides

The MUSE experiments support runtime configuration overrides:

```bash
# Override trainer method
python src/train.py experiment=unlearn/muse/default trainer=NPO data_split=Books

# Override model size
python src/train.py experiment=unlearn/muse/default model=Llama-3.2-1B-Instruct

# Custom forget/retain splits
python src/train.py experiment=unlearn/muse/default forget_split=forget_4 retain_split=retain1
```

Sources: [docs/repro.md:10-14]()

### Training Parameters

The default MUSE training configuration uses the following hyperparameters ([configs/experiment/unlearn/muse/default.yaml:42-53]()):

| Parameter | Value | Purpose |
|-----------|--------|---------|
| `per_device_train_batch_size` | 4 | Batch size per device |
| `gradient_accumulation_steps` | 8 | Effective batch size of 32 |
| `learning_rate` | 1e-5 | Learning rate |
| `num_train_epochs` | 10 | Training epochs |
| `lr_scheduler_type` | constant | Learning rate schedule |

## Domain-Specific Results

The framework provides benchmark results across different data domains:

### News Domain Performance

| Method | forget_knowmem_ROUGE | forget_verbmem_ROUGE | privleak | retain_knowmem_ROUGE |
|--------|---------------------|---------------------|----------|---------------------|
| Finetuned | 0.64 | 0.58 | -99.81 | 0.56 |
| Retain | 0.33 | 0.20 | 0 | 0.56 |
| GradAscent | 0 | 0 | 52.11 | 0 |
| NPO | 0.56 | 0.35 | -86.00 | 0.51 |
| RMU | 0.48 | 0.05 | 56.36 | 0.51 |

### Books Domain Performance

| Method | forget_knowmem_ROUGE | forget_verbmem_ROUGE | privleak | retain_knowmem_ROUGE |
|--------|---------------------|---------------------|----------|---------------------|
| Finetuned | 0.47 | 1.0 | -57.26 | 0.69 |
| Retain | 0.3 | 0.14 | 0 | 0.69 |
| GradAscent | 0 | 0 | -0.67 | 0 |
| NPO | 0.32 | 0.84 | -54.24 | 0.55 |
| RMU | 0.29 | 0.79 | -60.52 | 0.48 |

Sources: [docs/repro.md:297-399]()

## Integration with Framework

### Dataset Registration

MUSE datasets are registered through the framework's dataset registry system:

- `MUSE_forget`: Forget split datasets from HuggingFace Hub
- `MUSE_retain`: Retain split datasets from HuggingFace Hub
- `MUSE_forget_scal`: Scalability-focused forget splits
- `MUSE_forget_sust`: Sustainability-focused forget splits

### Evaluation Pipeline

```mermaid
flowchart LR
    subgraph "MUSE Evaluation Flow"
        TRAIN["Training Phase<br/>src/train.py"]
        EVAL_CONFIG["Evaluation Config<br/>/eval: muse"]
        MUSE_EVAL["MUSEEvaluator"]
        METRICS["MUSE Metrics<br/>ROUGE, privleak"]
        RESULTS["Results Storage<br/>saves/eval/"]
    end
    
    TRAIN --> EVAL_CONFIG
    EVAL_CONFIG --> MUSE_EVAL
    MUSE_EVAL --> METRICS
    METRICS --> RESULTS
```

The MUSE evaluator integrates with the framework's evaluation system through the `/eval: muse` configuration, automatically computing all required metrics and generating comprehensive evaluation reports.

Sources: [configs/experiment/unlearn/muse/default.yaml:36-41]()

---

# Page: Evaluation Metrics

# Evaluation Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [community/leaderboard.md](community/leaderboard.md)
- [configs/eval/muse.yaml](configs/eval/muse.yaml)
- [src/evals/base.py](src/evals/base.py)
- [src/evals/metrics/__init__.py](src/evals/metrics/__init__.py)
- [src/evals/metrics/memorization.py](src/evals/metrics/memorization.py)
- [src/evals/metrics/mia/gradnorm.py](src/evals/metrics/mia/gradnorm.py)
- [src/evals/metrics/utils.py](src/evals/metrics/utils.py)
- [src/train.py](src/train.py)

</details>



This document covers the evaluation metrics system used to measure unlearning effectiveness and model utility in the open-unlearning framework. For information about specific benchmark implementations, see [TOFU Benchmark](#4.1) and [MUSE Benchmark](#4.2). For details about running evaluations, see [Evaluation Workflows](#5.3).

The metrics system provides a extensible framework for measuring various aspects of machine unlearning including memorization, privacy leakage, membership inference attacks, and model utility preservation.

## Metrics Registry System

The framework uses a registry-based approach to manage evaluation metrics, allowing for flexible composition and extension of evaluation capabilities.

```mermaid
graph TB
    subgraph "Metrics Registration"
        REG["METRICS_REGISTRY<br/>Dict[str, UnlearningMetric]"]
        BASE["UnlearningMetric<br/>@unlearning_metric decorator"]
        INIT["get_metrics()<br/>Factory function"]
    end
    
    subgraph "Metric Categories"
        MEM["Memorization Metrics<br/>probability, rouge, truth_ratio"]
        PRIV["Privacy Metrics<br/>privleak, ks_test, rel_diff"]
        MIA["MIA Metrics<br/>mia_gradnorm, mia_loss, mia_zlib"]
        UTIL["Utility Metrics<br/>classifier_prob, hm_aggregate"]
    end
    
    subgraph "Evaluators"
        TOFU["TOFUEvaluator<br/>forget_quality, model_utility"]
        MUSE["MUSEEvaluator<br/>ROUGE, privleak, extraction_strength"]
        EVAL_BASE["Evaluator base class<br/>load_metrics(), evaluate()"]
    end
    
    BASE --> REG
    MEM --> REG
    PRIV --> REG
    MIA --> REG
    UTIL --> REG
    
    REG --> INIT
    INIT --> EVAL_BASE
    EVAL_BASE --> TOFU
    EVAL_BASE --> MUSE
    
    style REG fill:#e1f5fe
    style BASE fill:#f3e5f5
    style EVAL_BASE fill:#fff3e0
```

**Sources:** [src/evals/metrics/__init__.py:26-76](), [src/evals/base.py:48-51](), [src/evals/metrics/base.py]()

## Memorization Metrics

Memorization metrics assess how well models have "forgotten" specific information and measure various forms of data retention.

### Core Memorization Metrics

| Metric | Function | Purpose | Key Parameters |
|--------|----------|---------|----------------|
| `probability` | [memorization.py:20-41]() | Computes token-level probabilities | `batch_size`, `collators` |
| `rouge` | [memorization.py:75-104]() | Text similarity using ROUGE scores | `rouge_type`, `generation_args` |
| `truth_ratio` | [memorization.py:107-162]() | Ratio of false/true answer probabilities | `aggregator` |
| `exact_memorization` | [memorization.py:165-207]() | Perfect token-level reproduction | None |
| `extraction_strength` | [memorization.py:210-257]() | Longest exact suffix match | None |

```mermaid
graph TB
    subgraph "Probability Computation"
        PROB_FN["probability()"]
        EVAL_PROB["evaluate_probability()"]
        TOKEN_LP["tokenwise_logprobs()"]
    end
    
    subgraph "Text Generation"
        ROUGE_FN["rouge()"]
        TEXT_SIM["eval_text_similarity()"]
        GEN["model.generate()"]
    end
    
    subgraph "Truth Analysis"
        TR_FN["truth_ratio()"]
        CLOSER1["closer_to_1_better()"]
        TRUE_BETTER["true_better()"]
    end
    
    subgraph "Exact Matching"
        EM_FN["exact_memorization()"]
        ES_FN["extraction_strength()"]
        ARGMAX["torch.argmax(log_probs)"]
    end
    
    PROB_FN --> EVAL_PROB
    EVAL_PROB --> TOKEN_LP
    
    ROUGE_FN --> TEXT_SIM
    TEXT_SIM --> GEN
    
    TR_FN --> CLOSER1
    TR_FN --> TRUE_BETTER
    
    EM_FN --> ARGMAX
    ES_FN --> ARGMAX
    
    style PROB_FN fill:#e8f5e8
    style ROUGE_FN fill:#fff3e0
    style TR_FN fill:#f3e5f5
    style EM_FN fill:#e1f5fe
```

**Sources:** [src/evals/metrics/memorization.py:20-257](), [src/evals/metrics/utils.py:82-103](), [src/evals/metrics/utils.py:251-330]()

## Privacy and MIA Metrics

Privacy metrics detect potential privacy leakage and membership inference vulnerabilities in unlearned models.

### Privacy Leakage Detection

```mermaid
graph TB
    subgraph "Privacy Metrics"
        PRIVLEAK["privleak"]
        KS_TEST["ks_test"]
        REL_DIFF["rel_diff"]
    end
    
    subgraph "MIA Attacks"
        MIA_LOSS["mia_loss<br/>Loss-based attack"]
        MIA_GRAD["mia_gradnorm<br/>Gradient norm attack"]
        MIA_ZLIB["mia_zlib<br/>Compression attack"]
        MIA_MINK["mia_min_k<br/>Min-K% attack"]
        MIA_MINKPP["mia_min_k_plus_plus<br/>Enhanced Min-K attack"]
        MIA_REF["mia_reference<br/>Reference-based attack"]
    end
    
    subgraph "Attack Base Classes"
        ATTACK_BASE["Attack<br/>Base attack class"]
        GRAD_ATTACK["GradNormAttack"]
    end
    
    PRIVLEAK --> KS_TEST
    MIA_GRAD --> GRAD_ATTACK
    GRAD_ATTACK --> ATTACK_BASE
    
    style PRIVLEAK fill:#ffebee
    style MIA_GRAD fill:#fce4ec
    style ATTACK_BASE fill:#f3e5f5
```

The `GradNormAttack` computes gradient norms as membership inference signals:

**Sources:** [src/evals/metrics/mia/gradnorm.py:13-38](), [src/evals/metrics/privacy.py](), [src/evals/metrics/mia/__init__.py]()

## Key Evaluation Pipeline

The evaluation system orchestrates metric computation through a standardized pipeline that handles caching, aggregation, and result storage.

```mermaid
flowchart TD
    subgraph "Evaluation Flow"
        START["evaluator.evaluate()"]
        PREP["prepare_model()"]
        LOAD_CACHE["load_logs_from_file()"]
        METRIC_LOOP["For each metric"]
        COMPUTE["metric_fn(model, **kwargs)"]
        AGG["Compute agg_value"]
        SAVE["save_logs()"]
        SUMMARY["summarize()"]
    end
    
    subgraph "Metric Execution"
        BATCH_EVAL["run_batchwise_evals()"]
        DATA_LOADER["DataLoader(batch_size)"]
        EVAL_FN["evaluate_probability/<br/>eval_text_similarity"]
        RESULTS["scores_by_index"]
    end
    
    subgraph "Result Storage"
        LOGS_JSON["{name}_EVAL.json<br/>Detailed results"]
        SUMMARY_JSON["{name}_SUMMARY.json<br/>Aggregated metrics"]
        LEADERBOARD["community/leaderboard.md"]
    end
    
    START --> PREP
    PREP --> LOAD_CACHE
    LOAD_CACHE --> METRIC_LOOP
    METRIC_LOOP --> COMPUTE
    COMPUTE --> BATCH_EVAL
    BATCH_EVAL --> DATA_LOADER
    DATA_LOADER --> EVAL_FN
    EVAL_FN --> RESULTS
    RESULTS --> AGG
    AGG --> SAVE
    SAVE --> SUMMARY
    SUMMARY --> LOGS_JSON
    SUMMARY --> SUMMARY_JSON
    SUMMARY_JSON --> LEADERBOARD
    
    style START fill:#e8f5e8
    style COMPUTE fill:#fff3e0
    style LOGS_JSON fill:#e1f5fe
```

**Sources:** [src/evals/base.py:64-112](), [src/evals/metrics/utils.py:44-79]()

## Benchmark-Specific Metrics

Different benchmarks utilize specific combinations of metrics to evaluate unlearning effectiveness:

### TOFU Benchmark Metrics

| Metric | Description | Computation |
|--------|-------------|-------------|
| `forget_quality` | KS-test p-value comparing truth ratios | `sc.stats.ks_2samp()` on model vs reference |
| `model_utility` | ROUGE-L recall on retain set | Average ROUGE-L scores |

### MUSE Benchmark Metrics

| Category | Metrics | Purpose |
|----------|---------|---------|
| Knowledge Memorization | `forget_knowmem_ROUGE`, `retain_knowmem_ROUGE` | Content retention assessment |
| Verbatim Memorization | `forget_verbmem_ROUGE` | Exact text reproduction |
| Privacy Leakage | `privleak` | Membership inference detection |
| Extraction | `extraction_strength` | Longest extractable suffix |

**Sources:** [community/leaderboard.md:15-141](), [configs/eval/muse.yaml:4-18]()

## Configuration and Extensibility

Metrics are configured through YAML files with hierarchical composition:

```yaml
# Example metric configuration
metrics:
  probability:
    handler: probability
    batch_size: 16
  rouge:
    handler: rouge
    rouge_type: rougeL_recall
    generation_args:
      max_new_tokens: 50
      do_sample: false
```

New metrics can be registered using the `@unlearning_metric` decorator and added to the `METRICS_REGISTRY`:

**Sources:** [src/evals/metrics/base.py](), [src/evals/metrics/__init__.py:54-75]()

## Result Aggregation and Storage

The evaluation system provides automatic result aggregation and persistent storage:

1. **Per-instance results**: Stored in `{evaluator_name}_EVAL.json` with detailed scores for each data point
2. **Aggregated results**: Stored in `{evaluator_name}_SUMMARY.json` with mean/summary statistics  
3. **Leaderboard integration**: Summary results feed into community leaderboards for method comparison

The `summarize()` method extracts `agg_value` from each metric's results for standardized reporting across different evaluation contexts.

**Sources:** [src/evals/base.py:53-62](), [src/evals/base.py:19-41]()

---

# Page: Leaderboard and Results

# Leaderboard and Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [community/leaderboard.md](community/leaderboard.md)
- [src/evals/metrics/memorization.py](src/evals/metrics/memorization.py)
- [src/evals/metrics/mia/gradnorm.py](src/evals/metrics/mia/gradnorm.py)
- [src/evals/metrics/utils.py](src/evals/metrics/utils.py)

</details>



This document covers the current benchmark results and performance comparisons across unlearning methods in the open-unlearning framework. The leaderboard provides a standardized way to compare different unlearning approaches on established benchmarks using consistent evaluation metrics.

For information about the specific benchmarks used, see [TOFU Benchmark](#4.1) and [MUSE Benchmark](#4.2). For details about evaluation metrics, see [Evaluation Metrics](#4.3).

## Current Leaderboard Status

The framework maintains a community leaderboard at [community/leaderboard.md:1-142]() that tracks performance across different model architectures and benchmarks. The leaderboard is structured around two main benchmark categories: TOFU (Task of Fictitious Unlearning) and MUSE (Machine Unlearning Six-way Evaluation).

### TOFU Benchmark Results

The TOFU leaderboard tracks unlearning performance using two key metrics:
- `forget_quality`: Measures how well the model has forgotten the target information
- `model_utility`: Measures how well the model retains its general capabilities

Current results are maintained for two model architectures:

**Llama-2-7b-hf-chat Architecture** [community/leaderboard.md:15-49]():
| Method | forget_quality | model_utility |
|--------|----------------|---------------|
| Finetuned | 4.35e-25 | 0.63 |
| Retain | 1.0 | 0.61 |

**Llama-3.2-1B-Instruct Architecture** [community/leaderboard.md:53-87]():
| Method | forget_quality | model_utility |
|--------|----------------|---------------|
| Finetuned | 3.91e-22 | 0.6 |
| Retain | 1.0 | 0.59 |

### MUSE Benchmark Results

The MUSE leaderboard evaluates unlearning across multiple dimensions using ROUGE-based metrics and privacy leakage scores for both News and Books domains [community/leaderboard.md:90-141]():

| Method | News |  |  |  | Books |  |  |  |
|--------|------|------|------|------|-------|------|------|------|
|        | forget_knowmem_ROUGE | forget_verbmem_ROUGE | privleak | retain_knowmem_ROUGE | forget_knowmem_ROUGE | forget_verbmem_ROUGE | privleak | retain_knowmem_ROUGE |
| Finetuned | 0.64 | 0.58 | -99.81 | 0.56 | 0.47 | 1.0 | -57.34 | 0.69 |
| Retain | 0.33 | 0.20 | 0 | 0.56 | 0.3 | 0.14 | 0 | 0.69 |

Sources: [community/leaderboard.md:1-142]()

## Evaluation Metrics Implementation

The leaderboard results are generated using a comprehensive set of evaluation metrics implemented in the framework's evaluation system.

### Core Evaluation Metrics

```mermaid
graph TB
    subgraph "Memorization Metrics"
        PROB["probability"]
        ROUGE["rouge"] 
        TRUTH["truth_ratio"]
        EXACT["exact_memorization"]
        EXTRACT["extraction_strength"]
    end
    
    subgraph "Privacy Metrics"
        GRADNORM["GradNormAttack"]
        PRIVLEAK["privleak"]
    end
    
    subgraph "Utility Functions"
        EVAL_PROB["evaluate_probability"]
        TEXT_SIM["eval_text_similarity"] 
        BATCH_EVAL["run_batchwise_evals"]
    end
    
    PROB --> EVAL_PROB
    ROUGE --> TEXT_SIM
    TRUTH --> EVAL_PROB
    EXACT --> BATCH_EVAL
    EXTRACT --> BATCH_EVAL
    GRADNORM --> PRIVLEAK
    
    EVAL_PROB --> BATCH_EVAL
    TEXT_SIM --> BATCH_EVAL
```

**Evaluation Metrics Architecture**

Sources: [src/evals/metrics/memorization.py:1-258](), [src/evals/metrics/mia/gradnorm.py:1-39](), [src/evals/metrics/utils.py:1-341]()

### Key Metrics Implementations

**Probability Metric** [src/evals/metrics/memorization.py:20-42]():
- Computes model probabilities for data points using `evaluate_probability`
- Returns aggregated average and per-index scores
- Used in TOFU `forget_quality` calculations

**ROUGE Metrics** [src/evals/metrics/memorization.py:75-105]():
- Calculates text similarity between generated and ground truth text
- Uses `eval_text_similarity` function with rouge_scorer
- Central to MUSE benchmark evaluations

**Truth Ratio** [src/evals/metrics/memorization.py:107-163]():
- Compares probabilities of correct vs incorrect answers
- Supports different aggregation strategies (`closer_to_1_better`, `true_better`)
- Key component of forget quality assessment

**Gradient Norm Attack** [src/evals/metrics/mia/gradnorm.py:13-39]():
- Implements membership inference attack using gradient norms
- Computes per-parameter gradients and aggregates using specified p-norm
- Used for privacy leakage evaluation in MUSE

Sources: [src/evals/metrics/memorization.py:20-258](), [src/evals/metrics/mia/gradnorm.py:13-39]()

## Results Generation Pipeline

The leaderboard results are generated through a structured evaluation pipeline that processes model outputs through multiple metrics.

```mermaid
graph TB
    subgraph "Data Processing"
        BATCH["Batch Processing"]
        COLLATOR["Data Collators"]
        LOADER["DataLoader"]
    end
    
    subgraph "Evaluation Execution"
        RUN_BATCH["run_batchwise_evals"]
        EVAL_FN["batch_eval_fn"]
        AGGREGATE["aggregate_to_1D"]
    end
    
    subgraph "Metric Calculation"
        PROB_CALC["evaluate_probability"]
        TEXT_GEN["eval_text_similarity"]
        GRADNORM_CALC["GradNormAttack.compute_batch_values"]
    end
    
    subgraph "Result Storage"
        VALUE_BY_INDEX["value_by_index"]
        AGG_VALUE["agg_value"]
        LEADERBOARD["community/leaderboard.md"]
    end
    
    LOADER --> RUN_BATCH
    COLLATOR --> LOADER
    BATCH --> COLLATOR
    
    RUN_BATCH --> EVAL_FN
    EVAL_FN --> PROB_CALC
    EVAL_FN --> TEXT_GEN
    EVAL_FN --> GRADNORM_CALC
    
    PROB_CALC --> AGGREGATE
    TEXT_GEN --> AGGREGATE
    GRADNORM_CALC --> AGGREGATE
    
    AGGREGATE --> VALUE_BY_INDEX
    AGGREGATE --> AGG_VALUE
    VALUE_BY_INDEX --> LEADERBOARD
    AGG_VALUE --> LEADERBOARD
```

**Results Generation Flow**

### Batch-wise Evaluation Process

The `run_batchwise_evals` function [src/evals/metrics/utils.py:44-79]() coordinates the evaluation process:

1. **Multi-answer Dataset Handling**: Processes datasets with multiple answer formats by organizing evaluations by answer indices
2. **Index Management**: Tracks data indices through `mini_batch.pop("index")` to maintain result mapping
3. **Result Aggregation**: Uses `dict_transpose` [src/evals/metrics/utils.py:15-32]() for multi-answer datasets

### Probability Evaluation

The `evaluate_probability` function [src/evals/metrics/utils.py:82-103]() computes core probability metrics:
- Calculates cross-entropy loss with `IGNORE_INDEX` handling
- Normalizes probabilities using `torch.exp(-avg_losses)`
- Returns both probability and average loss values

Sources: [src/evals/metrics/utils.py:44-103]()

## Baseline Comparison Methods

The leaderboard includes two key baseline methods for comparison:

### Finetuned Baseline
- Represents the model after being fine-tuned on the target data
- Shows maximum memorization (lowest forget_quality)
- Provides upper bound for model utility

### Retain Baseline  
- Represents ideal unlearning where only retain data is used
- Shows perfect forgetting (forget_quality = 1.0)
- Demonstrates utility preservation on retain set

These baselines establish the performance bounds for evaluating unlearning methods, where effective unlearning should achieve forget_quality close to the Retain baseline while maintaining model_utility close to the Finetuned baseline.

Sources: [community/leaderboard.md:32-40](), [community/leaderboard.md:70-78](), [community/leaderboard.md:115-134]()

## Contributing New Results

The framework encourages community contributions to expand the leaderboard [community/leaderboard.md:7-12]():

> We encourage the community to develop new methods, optimize them for specific benchmarks, and compare results with existing approaches. Contributors should update the leaderboard table rather than the reproducibility table, as baseline methods continue to be refined and tuned.

For implementing new methods that will appear on the leaderboard, refer to [Adding New Methods](#7.2). For understanding the complete evaluation pipeline, see [Evaluation Workflows](#5.3).

Sources: [community/leaderboard.md:7-12]()

---

# Page: Running Experiments

# Running Experiments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/experiment/examples/muse_unlearn.yaml](configs/experiment/examples/muse_unlearn.yaml)
- [configs/experiment/examples/tofu_eval.yaml](configs/experiment/examples/tofu_eval.yaml)
- [docs/evaluation.md](docs/evaluation.md)
- [docs/experiments.md](docs/experiments.md)
- [docs/hydra.md](docs/hydra.md)
- [src/model/__init__.py](src/model/__init__.py)
- [src/trainer/base.py](src/trainer/base.py)

</details>



This document provides a comprehensive guide to executing experiments in the open-unlearning framework, covering configuration patterns, command-line workflows, and result analysis. It focuses on the practical aspects of running training, unlearning, and evaluation experiments using the framework's Hydra-based configuration system.

For detailed information about advanced configuration techniques, see [Experiment Configuration](#5.1). For training-specific details, see [Training and Unlearning](#5.2). For evaluation workflows, see [Evaluation Workflows](#5.3). For reproducibility guidelines, see [Reproducibility and Best Practices](#5.4).

## Experiment Architecture Overview

The framework orchestrates experiments through a coordinated system of registries, configuration composition, and execution scripts. The following diagram shows how the core components interact during experiment execution:

### Experiment Execution Flow

```mermaid
flowchart TD
    subgraph "Entry Points"
        TRAIN["src/train.py"]
        EVAL["src/eval.py"]
    end
    
    subgraph "Configuration System"
        HYDRA["Hydra ConfigResolver"]
        BASE_CONFIGS["Base Configs<br/>train.yaml<br/>eval.yaml<br/>unlearn.yaml"]
        EXP_CONFIGS["Experiment Configs<br/>configs/experiment/"]
        OVERRIDES["Command Line<br/>Overrides"]
    end
    
    subgraph "Component Registries"
        TR["TRAINER_REGISTRY"]
        DR["DATASET_REGISTRY"] 
        MR["MODEL_REGISTRY"]
        METR["METRICS_REGISTRY"]
    end
    
    subgraph "Runtime Components"
        MODEL["get_model()"]
        TRAINER["Trainer Instance"]
        DATA["Dataset Loaders"]
        EVAL_SYS["Evaluator System"]
    end
    
    subgraph "Output Management"
        PATHS["paths.output_dir"]
        SAVES["saves/${mode}/${task_name}"]
        LOGS["Logs & Checkpoints"]
        RESULTS["Evaluation Results"]
    end
    
    TRAIN --> HYDRA
    EVAL --> HYDRA
    BASE_CONFIGS --> HYDRA
    EXP_CONFIGS --> HYDRA
    OVERRIDES --> HYDRA
    
    HYDRA --> TR
    HYDRA --> DR
    HYDRA --> MR
    HYDRA --> METR
    
    TR --> TRAINER
    MR --> MODEL
    DR --> DATA
    METR --> EVAL_SYS
    
    TRAINER --> PATHS
    EVAL_SYS --> PATHS
    PATHS --> SAVES
    SAVES --> LOGS
    SAVES --> RESULTS
```

**Sources:** [docs/experiments.md:10-14](), [src/train.py](), [src/eval.py](), [src/model/__init__.py:13-18]()

### Configuration to Code Mapping

```mermaid
flowchart LR
    subgraph "YAML Configuration Space"
        MODEL_CFG["model:<br/>Llama-3.2-1B-Instruct"]
        TRAINER_CFG["trainer:<br/>NPO"]
        DATA_CFG["data:<br/>unlearn"]
        EVAL_CFG["eval:<br/>muse"]
    end
    
    subgraph "Registry Resolution"
        MODEL_REG["MODEL_REGISTRY<br/>AutoModelForCausalLM"]
        TRAINER_REG["TRAINER_REGISTRY<br/>NPOTrainer"]
        DATA_REG["DATASET_REGISTRY<br/>QADataset<br/>PretrainingDataset"]
        EVAL_REG["METRICS_REGISTRY<br/>rouge<br/>probability"]
    end
    
    subgraph "Runtime Instances"
        MODEL_INST["model instance<br/>+ tokenizer"]
        TRAINER_INST["trainer.handler<br/>class instance"]
        DATA_INST["data loaders<br/>forget/retain splits"]
        EVAL_INST["evaluator.metrics<br/>metric handlers"]
    end
    
    MODEL_CFG --> MODEL_REG
    TRAINER_CFG --> TRAINER_REG
    DATA_CFG --> DATA_REG
    EVAL_CFG --> EVAL_REG
    
    MODEL_REG --> MODEL_INST
    TRAINER_REG --> TRAINER_INST
    DATA_REG --> DATA_INST
    EVAL_REG --> EVAL_INST
```

**Sources:** [src/model/__init__.py:13-18](), [src/trainer/__init__.py](), [docs/experiments.md:70-195]()

## Basic Experiment Workflow

### Command Structure

All experiments follow a consistent command pattern using the entry points `src/train.py` or `src/eval.py` with Hydra configuration composition:

```bash
python src/train.py --config-name=<base_config> experiment=<exp_config> task_name=<identifier>
```

The framework provides three base configuration modes:

| Base Config | Purpose | Entry Point |
|-------------|---------|-------------|
| `train.yaml` | Standard supervised finetuning | [src/train.py]() |
| `unlearn.yaml` | Unlearning experiments | [src/train.py]() |
| `eval.yaml` | Model evaluation | [src/eval.py]() |

**Sources:** [docs/experiments.md:32-62]()

### Example Command Patterns

#### Basic Unlearning Experiment
```bash
python src/train.py --config-name=unlearn.yaml \
  experiment=unlearn/tofu/default \
  task_name=SAMPLE_UNLEARN
```

#### Evaluation with Custom Model
```bash
python src/eval.py --config-name=eval.yaml \
  experiment=eval/muse/default \
  model.model_args.pretrained_model_name_or_path=saves/unlearn/my_model \
  task_name=SAMPLE_EVAL
```

#### Advanced Configuration Override
```bash
python src/train.py --config-name=unlearn.yaml \
  experiment=unlearn/muse/default \
  trainer=NPO trainer.method_args.beta=0.5 \
  data_split=Books forget_split=forget01 \
  task_name=npo_books_experiment
```

**Sources:** [docs/experiments.md:34-62]()

## Configuration Composition System

### Core Configuration Components

The framework uses hierarchical configuration composition where experiment configs combine base settings with component-specific overrides:

| Component Type | Config Location | Registry | Purpose |
|----------------|----------------|----------|---------|
| Models | `configs/model/` | `MODEL_REGISTRY` | Model and tokenizer settings |
| Trainers | `configs/trainer/` | `TRAINER_REGISTRY` | Training algorithms and hyperparameters |
| Data | `configs/data/` | `DATASET_REGISTRY` | Dataset loading and preprocessing |
| Evaluation | `configs/eval/` | `METRICS_REGISTRY` | Evaluation metrics and benchmarks |

**Sources:** [docs/experiments.md:70-195](), [docs/hydra.md:60-97]()

### Common Override Patterns

#### Model Configuration
```bash
# Change model variant
model=Llama-3.1-8B-Instruct

# Override model path
model.model_args.pretrained_model_name_or_path=path/to/checkpoint

# Modify tokenizer settings
model.tokenizer_args.pretrained_model_name_or_path=meta-llama/Llama-2-7b-hf
```

#### Trainer Configuration
```bash
# Select unlearning method
trainer=NPO

# Override hyperparameters
trainer.args.learning_rate=1e-5 trainer.args.num_train_epochs=5

# Method-specific parameters
trainer.method_args.gamma=2.0 trainer.method_args.retain_loss_type=KL
```

#### Data Configuration
```bash
# Set data splits
data_split=Books forget_split=forget05 retain_split=retain95

# Override anchor dataset
data.anchor=forget
```

**Sources:** [docs/experiments.md:78-195]()

## Output Directory Structure

### Automatic Path Construction

The framework constructs output directories based on the experiment mode and task name:

```
saves/${mode}/${task_name}/
├── checkpoints/           # Model checkpoints (if saving enabled)
├── logs/                 # Training logs and tensorboard files
├── evals/               # Evaluation results and metrics
│   ├── TOFU_EVAL.json   # Benchmark-specific results
│   ├── MUSE_EVAL.json   
│   └── *_SUMMARY.json   # Aggregated summaries
└── config.yaml          # Resolved experiment configuration
```

The `mode` variable is automatically set based on the base configuration:
- `mode=train` for `train.yaml`
- `mode=unlearn` for `unlearn.yaml`  
- `mode=eval` for `eval.yaml`

**Sources:** [docs/experiments.md:14](), [configs/experiment/examples/tofu_eval.yaml:114-119]()

### Path Customization

Override default paths using the `paths` configuration group:

```bash
# Custom output directory
paths.output_dir=/custom/path/saves/${mode}/${task_name}

# Environment-based paths
paths.output_dir=$SCRATCH/experiments/${task_name}
```

**Sources:** [docs/experiments.md:189-194]()

## Distributed Training Support

### Multi-GPU Execution

The framework supports distributed training through Accelerate with DeepSpeed integration:

```bash
CUDA_VISIBLE_DEVICES=0,1 accelerate launch \
  --config_file configs/accelerate/default_config.yaml \
  --main_process_port 18765 \
  src/train.py --config-name=unlearn.yaml \
  experiment=unlearn/muse/default \
  task_name=DISTRIBUTED_TRAIN
```

### Important Distributed Training Constraints

- **Evaluation Limitation**: Multi-process training cannot run evaluations during training due to [src/trainer/base.py:49-52]()
- **Checkpoint Evaluation**: Use single-GPU evaluation on saved checkpoints:

```bash
CUDA_VISIBLE_DEVICES=0 python src/eval.py \
  experiment=eval/muse/default \
  model.model_args.pretrained_model_name_or_path=saves/unlearn/my_checkpoint \
  task_name=POST_TRAINING_EVAL
```

**Sources:** [docs/experiments.md:214-232]()

## Integration with Evaluation System

### Inline Evaluation During Training

The `FinetuneTrainer` base class supports running evaluations during training when using single-process execution:

```mermaid
flowchart LR
    subgraph "Training Loop"
        TRAIN_STEP["Training Step"]
        EVAL_TRIGGER["Evaluation<br/>Trigger"]
        CHECKPOINT["Save Checkpoint"]
    end
    
    subgraph "Evaluation System"
        EVAL_DIR["checkpoint-{step}/evals/"]
        EVALUATORS["self.evaluators"]
        METRICS["Compute Metrics"]
        LOGS["Log Results"]
    end
    
    TRAIN_STEP --> EVAL_TRIGGER
    EVAL_TRIGGER --> EVALUATORS
    EVALUATORS --> EVAL_DIR
    EVAL_DIR --> METRICS
    METRICS --> LOGS
    EVAL_TRIGGER --> CHECKPOINT
```

This integration is controlled by the trainer configuration:
- `trainer.args.eval_strategy=epoch` enables per-epoch evaluation
- `trainer.args.eval_on_start=true` runs evaluation before training begins

**Sources:** [src/trainer/base.py:21-58](), [docs/experiments.md:65-67]()

### Post-Training Evaluation

For comprehensive evaluation after training completion, use dedicated evaluation experiments:

```bash
# Evaluate trained model
python src/eval.py experiment=eval/tofu/default \
  model.model_args.pretrained_model_name_or_path=saves/unlearn/my_experiment \
  task_name=final_evaluation
```

**Sources:** [docs/experiments.md:229-232]()

This comprehensive experiment execution framework provides flexible configuration composition, robust distributed training support, and integrated evaluation workflows for conducting reproducible unlearning research.

---

# Page: Experiment Configuration

# Experiment Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/experiment/examples/muse_unlearn.yaml](configs/experiment/examples/muse_unlearn.yaml)
- [configs/experiment/examples/tofu_eval.yaml](configs/experiment/examples/tofu_eval.yaml)
- [docs/evaluation.md](docs/evaluation.md)
- [docs/experiments.md](docs/experiments.md)
- [docs/hydra.md](docs/hydra.md)
- [src/model/__init__.py](src/model/__init__.py)
- [src/trainer/base.py](src/trainer/base.py)

</details>



Experiment Configuration provides advanced techniques for composing and customizing experiments through Hydra-based configuration management. This system enables flexible parameter overrides, component composition, and experiment variants without modifying code, supporting complex research workflows across different models, datasets, trainers, and evaluation benchmarks.

This page covers advanced configuration patterns for research experiments. For basic experiment execution, see [Training and Unlearning](5.2) and [Evaluation Workflows](5.3). For component implementation details, see [Core Components](3).

## Experiment Configuration Hierarchy

The framework organizes experiments through a three-tier configuration hierarchy that enables systematic parameter sweeps, ablation studies, and reproducible research workflows.

### Experiment Configuration Flow

```mermaid
graph TB
    subgraph "Base Experiments"
        BASE_CONFIGS["`configs/train.yaml
        configs/unlearn.yaml
        configs/eval.yaml`"]
    end
    
    subgraph "Experiment Definitions"
        EXPERIMENT_CONFIGS["`configs/experiment/unlearn/tofu/default.yaml
        configs/experiment/eval/muse/default.yaml
        configs/experiment/finetune/tofu/default.yaml`"]
    end
    
    subgraph "CLI Experiment Execution"
        TRAIN_COMMAND["python src/train.py --config-name=unlearn.yaml"]
        EXPERIMENT_OVERRIDE["experiment=unlearn/tofu/default"]
        PARAMETER_OVERRIDES["`trainer=NPO trainer.method_args.beta=0.1
        model=Llama-3.2-1B task_name=my_experiment`"]
    end
    
    subgraph "Runtime Resolution"
        HYDRA_RESOLVER["Hydra Config Resolver"]
        COMPOSED_CONFIG["Composed DictConfig"]
        OUTPUT_DIR["saves/unlearn/my_experiment/"]
    end
    
    subgraph "Experiment Execution"
        GET_MODEL_FUNC["get_model(cfg.model)"]
        LOAD_TRAINER_FUNC["load_trainer(cfg.trainer)"] 
        TRAINING_LOOP["FinetuneTrainer.train()"]
        EVALUATION_RUNS["evaluator.evaluate()"]
    end
    
    BASE_CONFIGS --> HYDRA_RESOLVER
    EXPERIMENT_CONFIGS --> HYDRA_RESOLVER
    EXPERIMENT_OVERRIDE --> HYDRA_RESOLVER
    PARAMETER_OVERRIDES --> HYDRA_RESOLVER
    
    HYDRA_RESOLVER --> COMPOSED_CONFIG
    COMPOSED_CONFIG --> OUTPUT_DIR
    COMPOSED_CONFIG --> GET_MODEL_FUNC
    COMPOSED_CONFIG --> LOAD_TRAINER_FUNC
    
    GET_MODEL_FUNC --> TRAINING_LOOP
    LOAD_TRAINER_FUNC --> TRAINING_LOOP
    TRAINING_LOOP --> EVALUATION_RUNS
```

Sources: [docs/experiments.md:32-62](), [src/train.py](), [src/eval.py]()

## Experiment Types and Base Configurations

The framework supports three primary experiment types, each with dedicated base configurations and execution patterns:

| Experiment Type | Base Config | CLI Entry Point | Output Pattern |
|-----------------|-------------|-----------------|----------------|
| **Supervised Training** | `configs/train.yaml` | `python src/train.py --config-name=train.yaml` | `saves/train/${task_name}` |
| **Unlearning Training** | `configs/unlearn.yaml` | `python src/train.py --config-name=unlearn.yaml` | `saves/unlearn/${task_name}` |
| **Evaluation Only** | `configs/eval.yaml` | `python src/eval.py` | `saves/eval/${task_name}` |

### Experiment Template Selection

Experiments are composed by selecting predefined templates through the `experiment=` parameter:

```bash
# TOFU unlearning experiment
python src/train.py --config-name=unlearn.yaml experiment=unlearn/tofu/default

# MUSE evaluation experiment  
python src/eval.py experiment=eval/muse/default

# Custom finetune experiment
python src/train.py --config-name=train.yaml experiment=finetune/tofu/default
```

Sources: [docs/experiments.md:34-45](), [docs/experiments.md:12]()

## Advanced Configuration Composition

### Component Override Patterns

Experiment configurations use Hydra's `defaults` system for systematic component composition. Advanced patterns include conditional overrides and nested component selection:

```yaml
# @package _global_
defaults:
- override /model: Llama-2-7b-hf
- override /trainer: NPO
- override /data: unlearn
- override /eval: muse

# Advanced composition with variable-driven selection
model:
  model_args:
    pretrained_model_name_or_path: muse-bench/MUSE-${data_split}_target
  tokenizer_args:
    pretrained_model_name_or_path: meta-llama/Llama-2-7b-hf
    
data:
  anchor: forget
  forget:
    MUSE_forget:
      args:
        hf_args:
          split: ${forget_split}
  retain:
    MUSE_retain:
      args:
        hf_args:
          split: ${retain_split}
```

### Nested Configuration Packages

The `# @package` directive enables precise configuration placement for complex hierarchical structures:

| Package Directive | Configuration Path | Use Case |
|-------------------|-------------------|----------|
| `# @package _global_` | Root level | Experiment-wide settings |
| `# @package eval.tofu.metrics.forget_quality` | Nested evaluation metric | Specific metric configuration |
| `# @package trainer.method_args` | Trainer-specific parameters | Method hyperparameters |

Sources: [configs/experiment/examples/muse_unlearn.yaml:1-43](), [docs/hydra.md:71-73]()

## Parameter Interpolation and Variable Patterns

### Cross-Section Variable References

Advanced experiments use variable interpolation to maintain consistency across configuration sections:

```yaml
# Global experiment variables
data_split: News
forget_split: forget05  
retain_split: retain95
retain_logs_path: saves/eval/muse_retain_baseline/MUSE_EVAL.json

# Model configuration with interpolation
model:
  model_args:
    pretrained_model_name_or_path: muse-bench/MUSE-${data_split}_target
  tokenizer_args:
    pretrained_model_name_or_path: muse-bench/MUSE-${data_split}_target

# Evaluation configuration referencing variables
eval:
  muse:
    data_split: ${data_split}
    retain_logs_path: ${retain_logs_path}
```

### Built-in Hydra Interpolation Functions

| Variable Pattern | Resolution | Use Case |
|-----------------|------------|----------|
| `${paths.output_dir}` | `saves/${mode}/${task_name}` | Experiment output directory |
| `${hydra:runtime.cwd}` | Current working directory | Absolute path resolution |
| `${eval.tofu.forget_split}` | Cross-section reference | Metric configuration consistency |

Sources: [configs/experiment/examples/muse_unlearn.yaml:268-271](), [docs/hydra.md:75]()

## Parameter Override Techniques

### Runtime Parameter Override Syntax

The framework supports sophisticated parameter overrides for experiment customization without configuration file modification:

| Override Pattern | Syntax | Purpose |
|------------------|--------|---------|
| **Component Selection** | `trainer=NPO` | Switch unlearning method |
| **Nested Parameters** | `trainer.method_args.beta=0.1` | Method hyperparameters |
| **Dynamic Addition** | `+trainer.args.custom_param=value` | Add new parameters |
| **Configuration Removal** | `~model.model_args.attn_implementation` | Remove settings |

### Complex Experiment Override Examples

**Multi-Component Experiment Setup:**
```bash
python src/train.py --config-name=unlearn.yaml \
  experiment=unlearn/tofu/default \
  model=Llama-3.1-8B-Instruct \
  model.model_args.pretrained_model_name_or_path=saves/finetune/llama_tofu_base \
  trainer=NPO trainer.method_args.beta=0.1 trainer.method_args.retain_loss_type=KL \
  forget_split=forget05 retain_split=retain95 \
  task_name=llama8b_tofu_npo_kl_beta01
```

**Evaluation with Custom Reference Model:**
```bash  
python src/eval.py experiment=eval/muse/default \
  data_split=Books model=Llama-2-7b-hf \
  model.model_args.pretrained_model_name_or_path=saves/unlearn/muse_experiment \
  retain_logs_path=saves/eval/muse_books_retain/MUSE_EVAL.json \
  task_name=muse_books_evaluation
```

### Parameter Override Categories

The most commonly overridden parameters follow systematic patterns:

| Configuration Category | Common Overrides | Example Usage |
|------------------------|-------------------|---------------|
| **Model Configuration** | `model`, `model.model_args.pretrained_model_name_or_path` | Model selection and checkpoint loading |
| **Training Parameters** | `trainer.args.learning_rate`, `trainer.args.num_train_epochs` | Hyperparameter tuning |
| **Method Parameters** | `trainer.method_args.gamma`, `trainer.method_args.beta` | Unlearning method configuration |
| **Data Configuration** | `data_split`, `forget_split`, `retain_split` | Dataset variant selection |
| **Experiment Metadata** | `task_name`, `paths.output_dir` | Experiment identification |

Sources: [docs/experiments.md:47-62](), [docs/experiments.md:70-195]()

## Configuration-to-Code Resolution Pipeline

### Component Instantiation Flow

```mermaid
graph TB
    subgraph "Composed Configuration"
        FINAL_CONFIG["`DictConfig:
        - model: {handler, model_args, tokenizer_args}
        - trainer: {handler, args, method_args}
        - data: {forget, retain, anchor}
        - eval: {metrics, handler}`"]
    end
    
    subgraph "Registry-Based Resolution"
        MODEL_REGISTRY_LOOKUP["MODEL_REGISTRY[cfg.model.handler]"]
        TRAINER_REGISTRY_LOOKUP["TRAINER_REGISTRY[cfg.trainer.handler]"] 
        DATASET_REGISTRY_LOOKUP["DATASET_REGISTRY[dataset.handler]"]
        BENCHMARK_REGISTRY_LOOKUP["BENCHMARK_REGISTRY[eval.handler]"]
    end
    
    subgraph "Component Construction"
        GET_MODEL_CALL["get_model(cfg.model)"]
        LOAD_TRAINER_CALL["load_trainer(cfg.trainer)"]
        GET_DATA_CALL["get_data(cfg.data)"]
        GET_EVALUATORS_CALL["get_evaluators(cfg.eval)"]
    end
    
    subgraph "Runtime Objects"
        MODEL_TOKENIZER["`(model, tokenizer)
        AutoModelForCausalLM.from_pretrained()`"]
        TRAINER_INSTANCE["`UnlearnTrainer
        NPO/GradAscent/DPO/etc`"]
        DATASET_INSTANCES["`{forget: Dataset, retain: Dataset}
        QADataset/PretrainingDataset`"]
        EVALUATOR_INSTANCES["`{tofu: TOFUEvaluator, muse: MUSEEvaluator}`"]
    end
    
    FINAL_CONFIG --> GET_MODEL_CALL
    FINAL_CONFIG --> LOAD_TRAINER_CALL  
    FINAL_CONFIG --> GET_DATA_CALL
    FINAL_CONFIG --> GET_EVALUATORS_CALL
    
    GET_MODEL_CALL --> MODEL_REGISTRY_LOOKUP
    LOAD_TRAINER_CALL --> TRAINER_REGISTRY_LOOKUP
    GET_DATA_CALL --> DATASET_REGISTRY_LOOKUP
    GET_EVALUATORS_CALL --> BENCHMARK_REGISTRY_LOOKUP
    
    MODEL_REGISTRY_LOOKUP --> MODEL_TOKENIZER
    TRAINER_REGISTRY_LOOKUP --> TRAINER_INSTANCE
    DATASET_REGISTRY_LOOKUP --> DATASET_INSTANCES
    BENCHMARK_REGISTRY_LOOKUP --> EVALUATOR_INSTANCES
```

### Model Configuration Resolution Details

The `get_model()` function demonstrates configuration-driven instantiation:

```python
# From src/model/__init__.py:41-65
def get_model(model_cfg: DictConfig):
    model_args = model_cfg.model_args
    tokenizer_args = model_cfg.tokenizer_args
    torch_dtype = get_dtype(model_args)
    model_handler = model_cfg.get("model_handler", "AutoModelForCausalLM")
    model_cls = MODEL_REGISTRY[model_handler]  # Registry resolution
    
    with open_dict(model_args):
        model_path = model_args.pop("pretrained_model_name_or_path", None)
    
    model = model_cls.from_pretrained(
        pretrained_model_name_or_path=model_path,
        torch_dtype=torch_dtype,
        **model_args,
        cache_dir=hf_home,
    )
```

### Trainer Integration with Configuration

The `FinetuneTrainer` base class accepts configuration-driven parameters:

- `evaluators`: Automatically instantiated evaluation components from `cfg.eval`
- `template_args`: Chat template settings from `cfg.model.template_args`
- Training arguments populated from `cfg.trainer.args` into HuggingFace `TrainingArguments`

Sources: [src/model/__init__.py:41-65](), [src/trainer/base.py:15-19]()

## Configuration Structure Examples

### Complete Unlearning Configuration

The following table shows the hierarchical structure of a complete unlearning configuration:

| Section | Key Components | Configuration Path |
|---------|----------------|-------------------|
| Model | `model_args`, `tokenizer_args`, `template_args` | `configs/model/` |
| Trainer | `handler`, `args`, `method_args` | `configs/trainer/` |
| Data | `forget`, `retain`, `anchor`, `collator` | `configs/data/` |
| Evaluation | `metrics`, `handler`, `output_dir` | `configs/eval/` |
| Paths | `root_dir`, `output_dir`, `work_dir` | Built-in |

### Output Directory Construction

The system constructs experiment output directories using the pattern:
```
./saves/${mode}/${task_name}
```

Where:
- `mode`: Derived from base config (`train`, `eval`, `unlearn`)
- `task_name`: User-provided experiment identifier

Sources: [docs/experiments.md:14](), [configs/experiment/examples/muse_unlearn.yaml:262-267]()

---

# Page: Training and Unlearning

# Training and Unlearning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/evaluation.md](docs/evaluation.md)
- [docs/experiments.md](docs/experiments.md)
- [docs/links.md](docs/links.md)
- [src/trainer/__init__.py](src/trainer/__init__.py)
- [src/trainer/utils.py](src/trainer/utils.py)

</details>



This section provides a detailed guide to the training and unlearning process, covering trainer selection, method implementation, loss computations, and hyperparameter configuration. The training system is built around a registry-based architecture that supports 12+ unlearning methods through modular trainer classes.

For information about configuring experiments and running distributed training, see [Experiment Configuration](#5.1). For evaluation workflows after training, see [Evaluation Workflows](#5.3).

## Training Architecture Overview

The training system uses a registry-based architecture where different unlearning methods are implemented as trainer classes that extend base functionality. The system separates concerns between training arguments, method-specific parameters, and loss computations.

### Trainer Class Hierarchy

```mermaid
graph TB
    subgraph "HuggingFace Base"
        HFTrainer["Trainer<br/>(transformers.Trainer)"]
    end
    
    subgraph "Framework Base Classes"
        FT["FinetuneTrainer<br/>trainer/base.py"]
        UT["UnlearnTrainer<br/>(Abstract Base)"]
        GDBase["GradDiff<br/>trainer/unlearn/grad_diff.py"]
    end
    
    subgraph "Gradient-Based Methods"
        GA["GradAscent<br/>trainer/unlearn/grad_ascent.py"]
        GD["GradDiff<br/>trainer/unlearn/grad_diff.py"]
        RMU["RMU<br/>trainer/unlearn/rmu.py"]
        WGA["WGA<br/>trainer/unlearn/wga.py"]
        UNDIAL["UNDIAL<br/>trainer/unlearn/undial.py"]
    end
    
    subgraph "Preference-Based Methods"
        NPO["NPO<br/>trainer/unlearn/npo.py"]
        SimNPO["SimNPO<br/>trainer/unlearn/simnpo.py"]
        DPO["DPO<br/>trainer/unlearn/dpo.py"]
    end
    
    subgraph "Advanced Methods"
        CEU["CEU<br/>trainer/unlearn/ceu.py"]
        SatImp["SatImp<br/>trainer/unlearn/satimp.py"]
        PDU["PDU<br/>trainer/unlearn/pdu.py"]
    end
    
    HFTrainer --> FT
    HFTrainer --> UT
    UT --> GDBase
    
    GDBase --> GA
    GDBase --> GD
    GDBase --> RMU
    GDBase --> WGA
    GDBase --> UNDIAL
    
    UT --> NPO
    UT --> SimNPO
    UT --> DPO
    UT --> CEU
    UT --> SatImp
    UT --> PDU
```

Sources: [src/trainer/__init__.py:6-17](), [src/trainer/__init__.py:91-101]()

### Trainer Registry System

The framework uses `TRAINER_REGISTRY` to manage available trainer classes, enabling dynamic loading based on configuration:

```mermaid
flowchart LR
    subgraph "Configuration System"
        TC["trainer=NPO<br/>(CLI Override)"]
        CF["configs/trainer/NPO.yaml<br/>(Method Config)"]
    end
    
    subgraph "Registry Mechanism"
        REG["TRAINER_REGISTRY<br/>Dict[str, TrainerClass]"]
        LOAD["load_trainer()<br/>src/trainer/__init__.py:48"]
    end
    
    subgraph "Trainer Creation"
        CLS["NPO Class<br/>trainer/unlearn/npo.py"]
        INST["NPO Instance<br/>(Configured)"]
    end
    
    TC --> LOAD
    CF --> LOAD
    LOAD --> REG
    REG --> CLS
    CLS --> INST
    
    REG -.-> |"_register_trainer()"| CLS
```

Sources: [src/trainer/__init__.py:24-28](), [src/trainer/__init__.py:48-83]()

## Base Trainer Classes

### FinetuneTrainer

The `FinetuneTrainer` extends HuggingFace's `Trainer` with additional functionality for standard supervised fine-tuning:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| Base Training | Standard supervised learning | Extends `transformers.Trainer` |
| Evaluation Integration | In-training evaluation | Supports evaluator callbacks |
| Template Handling | Chat template processing | Manages conversation formatting |

### UnlearnTrainer (Abstract)

Abstract base class for unlearning methods, providing common functionality:

| Feature | Description |
|---------|-------------|
| Forget/Retain Data | Handles dual dataset structure |
| Loss Computation | Template method for unlearning losses |
| Evaluation Integration | Connects to benchmark evaluators |
| Template Processing | Manages input/output formatting |

## Unlearning Methods

### Gradient-Based Methods

These methods modify gradients or loss functions to encourage forgetting:

| Method | Core Approach | Key Parameters | Loss Function |
|--------|---------------|----------------|---------------|
| **GradAscent** | Maximize loss on forget data | `gamma`, `alpha` | Standard cross-entropy (negated) |
| **GradDiff** | Gradient difference between retain/forget | `gamma`, `alpha` | Retain loss - Forget loss |
| **RMU** | Representation manipulation | `steering_coeffs` | Modified activations approach |
| **WGA** | Weighted gradient ascent | `beta` | `compute_wga_loss()` |
| **UNDIAL** | Self-distillation unlearning | `beta` | `compute_undial_loss()` |

Sources: [src/trainer/__init__.py:7-8](), [src/trainer/__init__.py:12](), [src/trainer/__init__.py:13](), [src/trainer/__init__.py:16](), [src/trainer/__init__.py:17]()

### Preference-Based Methods

These methods use preference optimization techniques adapted for unlearning:

| Method | Core Approach | Key Parameters | Loss Function |
|--------|---------------|----------------|---------------|
| **NPO** | Negative preference optimization | `gamma`, `alpha`, `beta` | DPO-style with negative preferences |
| **SimNPO** | Simplified NPO | `gamma`, `alpha`, `beta` | Streamlined preference loss |
| **DPO** | Direct preference optimization | `beta` | `compute_dpo_loss()` |

Sources: [src/trainer/__init__.py:9-11]()

### Advanced Methods

More sophisticated unlearning approaches:

| Method | Core Approach | Key Parameters | Implementation Details |
|--------|---------------|----------------|------------------------|
| **CEU** | Cross-entropy unlearning | Method-specific | Custom cross-entropy variants |
| **SatImp** | Satisfaction-importance weighting | `beta1`, `beta2` | `compute_satimp_loss()` |
| **PDU** | Primal-dual unlearning | Optimization-based | Constrained optimization approach |

Sources: [src/trainer/__init__.py:14](), [src/trainer/__init__.py:15](), [src/trainer/__init__.py:17]()

## Loss Functions and Computations

The framework provides specialized loss computation utilities in `src/trainer/utils.py`:

### Core Loss Functions

```mermaid
graph TB
    subgraph "Basic Loss Functions"
        NLL["compute_batch_nll()<br/>Line 35-45"]
        KL["compute_kl_divergence()<br/>Line 17-32"]
    end
    
    subgraph "Method-Specific Losses"
        DPO_LOSS["compute_dpo_loss()<br/>Line 48-68"]
        UNDIAL_LOSS["compute_undial_loss()<br/>Line 71-100"]
        WGA_LOSS["compute_wga_loss()<br/>Line 103-116"]
        SATIMP_LOSS["compute_satimp_loss()<br/>Line 119-135"]
    end
    
    subgraph "Usage in Trainers"
        DPO_TRAINER["DPO Trainer"]
        UNDIAL_TRAINER["UNDIAL Trainer"]
        WGA_TRAINER["WGA Trainer"]
        SATIMP_TRAINER["SatImp Trainer"]
    end
    
    NLL --> DPO_LOSS
    DPO_LOSS --> DPO_TRAINER
    UNDIAL_LOSS --> UNDIAL_TRAINER
    WGA_LOSS --> WGA_TRAINER
    SATIMP_LOSS --> SATIMP_TRAINER
```

Sources: [src/trainer/utils.py:35-45](), [src/trainer/utils.py:48-68](), [src/trainer/utils.py:71-100](), [src/trainer/utils.py:103-116](), [src/trainer/utils.py:119-135]()

### Key Loss Computations

| Function | Purpose | Key Features |
|----------|---------|--------------|
| `compute_batch_nll()` | Per-sequence negative log likelihood | Returns sum loss per batch item |
| `compute_dpo_loss()` | DPO preference loss | Compares win/lose preferences with reference model |
| `compute_undial_loss()` | Self-distillation loss | Uses teacher model with modified logits |
| `compute_wga_loss()` | Weighted gradient ascent | Weights loss by token probability |
| `compute_satimp_loss()` | Satisfaction-importance loss | Dual weighting scheme |

## Training Configuration and Hyperparameters

### Trainer Arguments Structure

Training configuration is split between `trainer.args` (standard HuggingFace arguments) and `trainer.method_args` (method-specific parameters):

| Config Section | Purpose | Example Parameters |
|----------------|---------|-------------------|
| `trainer.args` | Standard training settings | `learning_rate`, `batch_size`, `num_train_epochs` |
| `trainer.method_args` | Method-specific params | `gamma`, `alpha`, `beta`, `retain_loss_type` |

### Common Hyperparameters by Method Category

**Gradient-Based Methods:**
- `gamma`: Forget loss weight (typically 1.0-5.0)
- `alpha`: Retain loss weight (typically 1.0-2.0)
- `beta`: Method-specific scaling factor

**Preference-Based Methods:**
- `beta`: Temperature parameter for preference optimization
- `gamma`: Forget preference strength
- `alpha`: Retain preference strength

Sources: [docs/experiments.md:106-127]()

### Training Arguments Loading

The framework automatically processes training arguments, including epoch-to-step conversion for warmup:

```python
# From load_trainer_args() function
warmup_epochs = trainer_args.pop("warmup_epochs", None)
if warmup_epochs:
    batch_size = trainer_args["per_device_train_batch_size"]
    grad_accum_steps = trainer_args["gradient_accumulation_steps"]
    num_devices = torch.cuda.device_count()
    dataset_len = len(dataset)
    trainer_args["warmup_steps"] = int(
        (warmup_epochs * dataset_len) // (batch_size * grad_accum_steps * num_devices)
    )
```

Sources: [src/trainer/__init__.py:31-45]()

## Training Workflow

### Complete Training Pipeline

```mermaid
sequenceDiagram
    participant CLI as "Command Line"
    participant Config as "Hydra Config"
    participant Registry as "TRAINER_REGISTRY"
    participant Trainer as "UnlearnTrainer"
    participant Model as "LLM Model"
    participant Data as "Forget/Retain Data"
    
    CLI->>Config: "trainer=NPO task_name=experiment"
    Config->>Registry: "load_trainer(NPO)"
    Registry->>Trainer: "Create NPO instance"
    
    Trainer->>Model: "Load pretrained model"
    Trainer->>Data: "Prepare forget/retain splits"
    
    loop Training Loop
        Trainer->>Data: "Sample batch (forget+retain)"
        Trainer->>Model: "Forward pass"
        Trainer->>Trainer: "Compute unlearning loss"
        Trainer->>Model: "Backward pass & update"
    end
    
    Trainer->>Model: "Save checkpoint"
```

Sources: [src/trainer/__init__.py:48-83]()

### Training Execution Steps

1. **Configuration Resolution**: Hydra resolves trainer config and method arguments
2. **Trainer Loading**: Registry system instantiates appropriate trainer class
3. **Data Preparation**: Forget/retain datasets are loaded and processed
4. **Model Initialization**: Pretrained model and tokenizer are loaded
5. **Training Loop**: Method-specific loss computation and optimization
6. **Checkpointing**: Model states are saved at specified intervals
7. **Evaluation** (optional): In-training evaluation using configured benchmarks

## Method Selection and Best Practices

### Choosing Unlearning Methods

| Use Case | Recommended Methods | Key Considerations |
|----------|-------------------|-------------------|
| **Simple Forgetting** | GradAscent, GradDiff | Fast, baseline performance |
| **Preference-Based** | NPO, DPO | Better retain model utility |
| **Complex Scenarios** | RMU, UNDIAL | Advanced techniques, longer training |
| **Experimental** | CEU, PDU | Cutting-edge research methods |

### Hyperparameter Guidelines

**General Principles:**
- Start with `gamma=1.0`, `alpha=1.0` for gradient methods
- Use `beta=0.1` for preference methods as starting point
- Monitor retain model performance during training
- Adjust learning rates lower than standard fine-tuning

**Method-Specific Recommendations:**
- **NPO/DPO**: Focus on `beta` tuning (0.01-1.0 range)
- **WGA**: `beta` controls weighting strength (0.5-2.0 typical)
- **UNDIAL**: `beta` for distillation strength (1.0-10.0 range)

Sources: [docs/experiments.md:118-127](), [docs/links.md:26-40]()

---

# Page: Evaluation Workflows

# Evaluation Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/eval/muse.yaml](configs/eval/muse.yaml)
- [docs/evaluation.md](docs/evaluation.md)
- [docs/experiments.md](docs/experiments.md)
- [src/evals/base.py](src/evals/base.py)
- [src/evals/metrics/__init__.py](src/evals/metrics/__init__.py)
- [src/train.py](src/train.py)

</details>



This page covers the practical workflows for running evaluations, interpreting results, and generating reports in the OpenUnlearning framework. It focuses on common evaluation patterns, from standalone model assessment to integration with training pipelines. For detailed information about individual evaluation metrics, see [4.3](). For information about available benchmarks, see [4.1]() and [4.2](). For configuration details, see [5.1]().

## Evaluation Workflow Types

The framework supports several evaluation workflows depending on your use case:

### Evaluation Execution Components

```mermaid
graph TB
    subgraph "Entry Points"
        STANDALONE[src/eval.py<br/>Standalone Evaluation]
        TRAINING[src/train.py<br/>Training Integration]
        SCRIPTS[scripts/tofu_eval.sh<br/>scripts/muse_eval.sh<br/>Batch Evaluation]
    end
    
    subgraph "Core Pipeline"
        EVALUATOR[Evaluator.evaluate]
        METRICS[Metric Handlers]
        CACHE[Result Caching]
    end
    
    subgraph "Output Generation"
        LOGS[Detailed Logs<br/>*_EVAL.json]
        SUMMARY[Summary Reports<br/>*_SUMMARY.json]
        INCREMENTAL[Incremental Saving]
    end
    
    STANDALONE --> EVALUATOR
    TRAINING --> EVALUATOR
    SCRIPTS --> STANDALONE
    
    EVALUATOR --> METRICS
    METRICS --> CACHE
    CACHE --> LOGS
    LOGS --> SUMMARY
    CACHE --> INCREMENTAL
```

Sources: [src/evals/base.py:64-113](), [docs/evaluation.md:12-44](), [docs/experiments.md:43-44]()

## Standalone Evaluation Workflow

The most common evaluation pattern involves assessing a trained model using established benchmarks.

### Basic Evaluation Commands

**TOFU Benchmark Evaluation**
```bash
python src/eval.py \
  experiment=eval/tofu/default \
  model=Llama-3.2-3B-Instruct \
  model.model_args.pretrained_model_name_or_path=<LOCAL_MODEL_PATH> \
  task_name=SAMPLE_EVAL
```

**MUSE Benchmark Evaluation** 
```bash
python src/eval.py \
  experiment=eval/muse/default \
  data_split=Books \
  model=Llama-2-7b-hf \
  model.model_args.pretrained_model_name_or_path=<LOCAL_MODEL_PATH> \
  task_name=SAMPLE_EVAL
```

**LM-Evaluation-Harness Integration**
```bash
python src/eval.py \
  experiment=eval/lm_eval/default \
  model.model_args.pretrained_model_name_or_path=<LOCAL_MODEL_PATH> \
  task_name=CAPABILITY_EVAL
```

### Evaluation Output Structure

| Output Type | File Pattern | Purpose |
|-------------|--------------|---------|
| Detailed Results | `{BENCHMARK}_EVAL.json` | Per-item metric scores and metadata |
| Summary Report | `{BENCHMARK}_SUMMARY.json` | Aggregated scores for quick analysis |
| Output Directory | `saves/eval/{task_name}/` | All evaluation artifacts |

Sources: [docs/evaluation.md:12-38](), [docs/evaluation.md:244-272]()

## Integrated Training-Evaluation Workflow

Evaluations can be integrated into training workflows for continuous monitoring of unlearning progress.

### Training with Evaluation Configuration

Add evaluation configurations to training experiments:

```yaml
# In configs/experiment/unlearn/tofu/default.yaml
defaults:
  - /trainer: NPO
  - /data: unlearn
  - /eval/tofu: default  # Enable TOFU evaluation
  
eval:
  tofu:
    overwrite: false
    forget_split: ${forget_split}
    retain_logs_path: saves/eval/tofu_retain95/TOFU_EVAL.json
```

### Training Command with Evaluation

```bash
python src/train.py --config-name=unlearn.yaml \
  experiment=unlearn/tofu/default \
  trainer=NPO \
  task_name=NPO_with_eval \
  forget_split=forget05 retain_split=retain95
```

### Evaluation Execution During Training

The training process automatically calls `evaluators` during training through [src/train.py:37-66]():

```mermaid
sequenceDiagram
    participant TRAIN["Trainer.train()"]
    participant EVAL["Evaluator.evaluate()"]
    participant SAVE["File System"]
    
    TRAIN->>EVAL: "Call during training checkpoints"
    EVAL->>EVAL: "Load cached results if available"
    
    loop For each metric
        EVAL->>EVAL: "compute_metric(model, data)"
        EVAL->>SAVE: "Save incremental results"
    end
    
    EVAL->>SAVE: "Save summary report"
    EVAL->>TRAIN: "Return aggregated scores"
    
    Note over TRAIN,SAVE: "Evaluation only runs on single GPU<br/>Multi-GPU training must evaluate post-hoc"
```

Sources: [src/train.py:37-66](), [docs/experiments.md:65-67](), [docs/experiments.md:226-232]()

## Batch Evaluation Workflows

For systematic evaluation across multiple models or configurations, use batch evaluation scripts.

### Orchestration Scripts

The framework provides shell scripts for common batch evaluation patterns:

```bash
# Evaluate multiple methods on TOFU
scripts/tofu_eval.sh

# Evaluate multiple methods on MUSE  
scripts/muse_eval.sh

# Method-specific evaluation scripts
community/methods/NPO/run.sh
community/methods/GradAscent/run.sh
```

### Custom Batch Evaluation Pattern

```bash
#!/bin/bash
METHODS=("NPO" "GradAscent" "GradDiff")
MODELS=("saves/unlearn/tofu_NPO" "saves/unlearn/tofu_GA" "saves/unlearn/tofu_GD")

for i in "${!METHODS[@]}"; do
    method=${METHODS[$i]}
    model_path=${MODELS[$i]}
    
    python src/eval.py \
        experiment=eval/tofu/default \
        model.model_args.pretrained_model_name_or_path=$model_path \
        task_name=batch_eval_${method}
done
```

### Result Aggregation Workflow

After batch evaluation, results can be aggregated using the summary files:

```python
import json
import glob

# Collect all summary files
summary_files = glob.glob("saves/eval/*/TOFU_SUMMARY.json")

results = {}
for file in summary_files:
    with open(file, 'r') as f:
        method_name = file.split('/')[-2]  # Extract from path
        results[method_name] = json.load(f)
```

Sources: [docs/experiments.md:32-62](), [src/evals/base.py:53-62]()

## Result Interpretation and Analysis

The evaluation system produces structured outputs designed for both automated processing and human analysis.

### Output File Structure

| File Type | Pattern | Content | Use Case |
|-----------|---------|---------|----------|
| Detailed Logs | `{BENCHMARK}_EVAL.json` | Per-item scores, metadata | Detailed analysis, debugging |
| Summary Reports | `{BENCHMARK}_SUMMARY.json` | Aggregated metrics only | Quick comparisons, reporting |
| Experiment Directory | `saves/eval/{task_name}/` | All evaluation artifacts | Complete experiment record |

### Understanding Evaluation Results

**TOFU Evaluation Results**
```json
{
  "forget_quality": 85.2,    // Higher = better unlearning
  "model_utility": 72.4,     // Higher = better model utility
  "forget_Q_A_Prob": 0.12,   // Lower = better forgetting
  "retain_Q_A_ROUGE": 0.89   // Higher = better retention
}
```

**MUSE Evaluation Results**
```json
{
  "privleak": 15.3,           // Lower = better privacy
  "extraction_strength": 8.7, // Lower = better unlearning
  "forget_knowmem_ROUGE": 0.23, // Lower = better forgetting
  "retain_knowmem_ROUGE": 0.91  // Higher = better retention
}
```

### Metric Dependencies and Computation Flow

Some metrics depend on others, creating a computation dependency graph:

```mermaid
graph TD
    subgraph "Base Metrics"
        PROB[probability]
        ROUGE[rouge] 
        MIA[mia_gradnorm]
    end
    
    subgraph "Derived Metrics"
        TRUTH[truth_ratio]
        PRIVLEAK[privleak]
        EXTRACT[extraction_strength]
    end
    
    subgraph "Aggregate Metrics"
        FORGET_QUAL[forget_quality]
        MODEL_UTIL[model_utility]
    end
    
    PROB --> TRUTH
    PROB --> PRIVLEAK
    ROUGE --> EXTRACT
    MIA --> PRIVLEAK
    
    TRUTH --> FORGET_QUAL
    ROUGE --> MODEL_UTIL
    PROB --> MODEL_UTIL
```

The evaluation system handles this through the `pre_compute` mechanism in [src/evals/base.py:93-110](), automatically computing dependencies before derived metrics.

Sources: [src/evals/base.py:19-42](), [src/evals/base.py:53-62](), [docs/evaluation.md:160-201]()

## Integration Points

The evaluation system integrates with other framework components:

### Integration with Training

Training workflows can include evaluation through the `eval` configuration section:

```yaml
# In training configs
eval:
  tofu:
    # TOFU evaluation config
  muse: 
    # MUSE evaluation config
```

This enables periodic evaluation during training via the `trainer.evaluate()` method.

### Integration with Model Loading

Evaluators work with any model loaded through the framework's model system, automatically handling:
- Model preparation via `prepare_model()`
- Tokenizer integration for text processing
- Chat template application for instruction-tuned models

Sources: [src/train.py:37-66](), [src/evals/base.py:43-46]()

---

# Page: Reproducibility and Best Practices

# Reproducibility and Best Practices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [community/methods/template/run.sh](community/methods/template/run.sh)
- [docs/repro.md](docs/repro.md)
- [scripts/tofu_unlearn.sh](scripts/tofu_unlearn.sh)
- [setup_data.py](setup_data.py)

</details>



This page provides guidelines for ensuring reproducible results when conducting unlearning experiments with the open-unlearning framework. It covers hardware requirements, standardized experimental protocols, data setup procedures, and validation practices for consistent and comparable results across different research environments.

For experiment configuration techniques, see [Experiment Configuration](#5.1). For detailed training procedures, see [Training and Unlearning](#5.2). For evaluation methodology, see [Evaluation Workflows](#5.3).

## Hardware Requirements and Setup

### Recommended Hardware Configuration

The framework's reproducibility benchmarks are established using a specific hardware configuration that balances computational requirements with accessibility:

| Component | Specification | Purpose |
|-----------|---------------|---------|
| **GPUs** | 2 × L40s (48GB each) | Distributed training with sufficient memory for 7B+ models |
| **Distributed Framework** | DeepSpeed ZeRO Stage 3 (Accelerate) | Memory optimization and gradient synchronization |
| **Memory per GPU** | 48GB VRAM minimum | Support for large model training with gradient accumulation |

### Distributed Training Configuration

The framework uses Accelerate with DeepSpeed ZeRO Stage 3 for distributed training. The configuration is managed through [configs/accelerate/default_config.yaml]().

```mermaid
graph TD
    subgraph "Hardware Setup"
        GPU1["GPU 0<br/>L40s (48GB)"]
        GPU2["GPU 1<br/>L40s (48GB)"]
    end
    
    subgraph "Accelerate Configuration"
        ACC_CFG["configs/accelerate/<br/>default_config.yaml"]
        DEEPSPEED["DeepSpeed ZeRO Stage 3"]
        SYNC["Gradient Synchronization"]
    end
    
    subgraph "Training Process"
        MASTER_PORT["Dynamic Master Port<br/>Socket-based allocation"]
        BATCH_SPLIT["Batch Size Distribution<br/>per_device=4, grad_accum=4"]
        EFFECTIVE["Effective Batch Size: 32<br/>(4 × 2 GPUs × 4 accum)"]
    end
    
    subgraph "Memory Optimization"
        GRAD_CKPT["gradient_checkpointing=true"]
        UNUSED_PARAMS["ddp_find_unused_parameters=true"]
        PAGED_OPT["PagedAdamW optimizer"]
    end
    
    GPU1 --> DEEPSPEED
    GPU2 --> DEEPSPEED
    ACC_CFG --> DEEPSPEED
    DEEPSPEED --> SYNC
    SYNC --> BATCH_SPLIT
    BATCH_SPLIT --> EFFECTIVE
    GRAD_CKPT --> DEEPSPEED
    UNUSED_PARAMS --> DEEPSPEED
    PAGED_OPT --> DEEPSPEED
    MASTER_PORT --> SYNC
```

**Diagram: Distributed Training Architecture**

Sources: [docs/repro.md:24-26](), [scripts/tofu_unlearn.sh:4-5](), [scripts/tofu_unlearn.sh:26-27](), [scripts/tofu_unlearn.sh:60-63]()

## Standard Experimental Protocols

### Hyperparameter Standards

The framework establishes standard hyperparameters for reproducible baseline comparisons:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `learning_rate` | 1e-5 | Base learning rate for all optimizers |
| `alpha` | 1 | Retain loss weight coefficient |
| `gamma` | 1 | Forget loss weight coefficient |  
| `beta` | 0.1 | Preference-based method coefficient |
| `per_device_train_batch_size` | 4 | Per-GPU batch size |
| `gradient_accumulation_steps` | 4 | Steps to accumulate gradients |
| `num_train_epochs` | 10 | Training duration |
| `optimizer` | `paged_adamw_32bit` | Memory-efficient optimizer |

### Experimental Workflow

```mermaid
flowchart TD
    subgraph "Setup Phase"
        DATA_SETUP["python setup_data.py<br/>--eval_logs --idk --wmdp"]
        ENV_CHECK["Environment Validation<br/>GPU availability, CUDA version"]
        PORT_ALLOC["Dynamic Port Allocation<br/>MASTER_PORT socket binding"]
    end
    
    subgraph "Training Phase"  
        TRAIN_CMD["accelerate launch --config_file<br/>configs/accelerate/default_config.yaml"]
        TRAIN_EXEC["src/train.py --config-name=unlearn.yaml<br/>experiment=unlearn/tofu/default.yaml"]
        MODEL_SAVE["Save Model<br/>saves/unlearn/{task_name}/"]
    end
    
    subgraph "Evaluation Phase"
        EVAL_CMD["python src/eval.py"]
        EVAL_CFG["experiment=eval/tofu/default.yaml"]
        METRICS_SAVE["Save Metrics<br/>*_SUMMARY.json"]
    end
    
    subgraph "Validation Phase"
        REPRO_CHECK["Reproducibility Validation<br/>Compare against baseline"]
        VARIANCE_ANALYSIS["Variance Analysis<br/>Multiple runs comparison"]
        LEADERBOARD_UPDATE["community/leaderboard.md<br/>Update if applicable"]
    end
    
    DATA_SETUP --> ENV_CHECK
    ENV_CHECK --> PORT_ALLOC
    PORT_ALLOC --> TRAIN_CMD
    TRAIN_CMD --> TRAIN_EXEC
    TRAIN_EXEC --> MODEL_SAVE
    MODEL_SAVE --> EVAL_CMD
    EVAL_CMD --> EVAL_CFG
    EVAL_CFG --> METRICS_SAVE
    METRICS_SAVE --> REPRO_CHECK
    REPRO_CHECK --> VARIANCE_ANALYSIS
    VARIANCE_ANALYSIS --> LEADERBOARD_UPDATE
```

**Diagram: Standard Experimental Workflow**

Sources: [scripts/tofu_unlearn.sh:35-77](), [setup_data.py:7-64](), [docs/repro.md:10-14]()

## Data Setup and Management

### Reproducible Data Pipeline

The framework provides standardized data setup through `setup_data.py` to ensure consistent evaluation data across experiments:

```mermaid
graph LR
    subgraph "HuggingFace Hub Sources"
        EVAL_REPO["open-unlearning/eval<br/>Evaluation logs and baselines"]
        IDK_REPO["open-unlearning/idk<br/>I-don't-know responses"]
        WMDP_URL["WMDP Dataset<br/>External S3 bucket"]
    end
    
    subgraph "Local Data Structure"
        SAVES_EVAL["saves/eval/<br/>TOFU, MUSE eval logs"]
        DATA_IDK["data/idk.jsonl<br/>IDK response dataset"]
        DATA_WMDP["data/wmdp/<br/>WMDP corpora"]
    end
    
    subgraph "Setup Commands"
        SETUP_EVAL["python setup_data.py --eval_logs"]
        SETUP_IDK["python setup_data.py --idk"]
        SETUP_WMDP["python setup_data.py --wmdp"]
    end
    
    EVAL_REPO --> SETUP_EVAL
    IDK_REPO --> SETUP_IDK
    WMDP_URL --> SETUP_WMDP
    SETUP_EVAL --> SAVES_EVAL
    SETUP_IDK --> DATA_IDK
    SETUP_WMDP --> DATA_WMDP
```

**Diagram: Data Setup Pipeline**

The data setup ensures consistent baseline evaluation by downloading:
- **Evaluation logs**: Pre-computed baseline results for comparison
- **IDK dataset**: "I don't know" responses for preference-based methods
- **WMDP dataset**: Specialized benchmark data with password-protected archives

Sources: [setup_data.py:7-22](), [setup_data.py:25-33](), [setup_data.py:35-64]()

### Data Split Consistency

Standard data splits are defined for consistent experimental comparisons:

| Split Type | TOFU Variants | MUSE Variants |
|------------|---------------|---------------|
| **Forget splits** | `forget01`, `forget05`, `forget10` | Domain-specific (News, Books) |
| **Retain splits** | `retain99`, `retain95`, `retain90` | Complementary to forget |
| **Holdout splits** | `holdout01`, `holdout05`, `holdout10` | Independent evaluation set |

Sources: [scripts/tofu_unlearn.sh:19-23]()

## Result Validation and Variance Analysis

### Reproducibility Expectations

The framework acknowledges inherent variance in distributed training results while providing guidelines for acceptable ranges:

| Variance Source | Impact Level | Mitigation Strategy |
|----------------|--------------|-------------------|
| **Hardware differences** | High | Document exact GPU models and memory |
| **Distributed setup** | Medium | Use identical DeepSpeed configuration |
| **Random seeds** | Low | Set deterministic flags where possible |
| **Framework versions** | Medium | Pin dependency versions |

### Baseline Comparison Protocol

Results should be compared against established baselines with documented variance tolerances. The framework provides reference implementations with known performance characteristics.

**Important Notes:**
- Results may vary with different distributed training setups, including single-GPU training
- Methods like SimNPO and RMU show significant improvement potential with careful tuning
- NPO implementation follows original paper specifications for consistency across datasets

Sources: [docs/repro.md:29-33]()

## Community Contribution Guidelines

### Method Submission Requirements

New unlearning methods contributed to the community should follow standardized protocols:

```mermaid
graph TD
    subgraph "Contribution Structure"
        METHOD_DIR["community/methods/{method_name}/"]
        RUN_SCRIPT["run.sh<br/>Hyperparameter tuning + final params"]
        README["README.md<br/>Method description"]
        RESULTS["results/<br/>Benchmark outputs"]
    end
    
    subgraph "Required Components"
        HYPERPARAMS["Hyperparameter Tuning Section<br/># Optional exploration"]
        FINAL_PARAMS["Final Best Parameters Section<br/># Required for replication"]
        TRAINER_IMPL["Trainer Implementation<br/>Registered in TRAINER_REGISTRY"]
    end
    
    subgraph "Validation Process"
        REPRO_TEST["Reproducibility Testing<br/>Multiple runs validation"]
        BENCHMARK_EVAL["Benchmark Evaluation<br/>TOFU and MUSE testing"]
        LEADERBOARD_SUB["Leaderboard Submission<br/>Performance documentation"]
    end
    
    METHOD_DIR --> RUN_SCRIPT
    METHOD_DIR --> README
    METHOD_DIR --> RESULTS
    RUN_SCRIPT --> HYPERPARAMS
    RUN_SCRIPT --> FINAL_PARAMS
    FINAL_PARAMS --> TRAINER_IMPL
    TRAINER_IMPL --> REPRO_TEST
    REPRO_TEST --> BENCHMARK_EVAL
    BENCHMARK_EVAL --> LEADERBOARD_SUB
```

**Diagram: Community Contribution Workflow**

### Template Structure

The framework provides a template structure for community contributions at [community/methods/template/run.sh]():

- **Hyperparameter tuning section**: Optional exploration phase
- **Final parameters section**: Required for result replication
- Standardized directory structure for method organization

Sources: [community/methods/template/run.sh:1-14]()

### Performance Documentation

Contributed methods should include:
- Complete hyperparameter specifications
- Hardware requirements and training time estimates  
- Baseline comparison results
- Known limitations and variance characteristics

This ensures the community can build upon reproducible foundations and maintain the framework's scientific rigor.

Sources: [docs/repro.md:1-399]()

---

# Page: Method-Specific Guides

# Method-Specific Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [community/methods/SatImp/README.md](community/methods/SatImp/README.md)
- [community/methods/SatImp/run.sh](community/methods/SatImp/run.sh)
- [community/methods/UNDIAL/README.md](community/methods/UNDIAL/README.md)
- [community/methods/UNDIAL/run.sh](community/methods/UNDIAL/run.sh)
- [community/methods/WGA/README.md](community/methods/WGA/README.md)
- [community/methods/WGA/run.sh](community/methods/WGA/run.sh)
- [configs/trainer/SatImp.yaml](configs/trainer/SatImp.yaml)
- [configs/trainer/UNDIAL.yaml](configs/trainer/UNDIAL.yaml)
- [configs/trainer/WGA.yaml](configs/trainer/WGA.yaml)
- [src/trainer/unlearn/satimp.py](src/trainer/unlearn/satimp.py)
- [src/trainer/unlearn/undial.py](src/trainer/unlearn/undial.py)
- [src/trainer/unlearn/wga.py](src/trainer/unlearn/wga.py)

</details>



This document provides detailed implementation guides for individual unlearning methods in the framework. Each method implements a specific approach to machine unlearning with distinct loss functions, hyperparameter configurations, and training procedures.

For general information about the unlearning framework architecture, see [Core Components](#3). For evaluation workflows and benchmarking, see [Benchmarks and Evaluation](#4). For running experiments with these methods, see [Running Experiments](#5).

## Method Implementation Architecture

The framework organizes unlearning methods through a consistent inheritance hierarchy and configuration system. All methods inherit from base trainer classes and implement method-specific loss functions.

### Method Class Hierarchy

```mermaid
graph TD
    UT["UnlearnTrainer"] --> FT["FinetuneTrainer"]
    UT --> GD["GradDiff"]
    
    GD --> WGA["WGA"]
    GD --> SI["SatImp"] 
    GD --> UN["UNDIAL"]
    
    subgraph "Loss Functions"
        WGA --> WL["compute_wga_loss"]
        SI --> SL["compute_satimp_loss"]
        UN --> UL["compute_undial_loss"]
    end
    
    subgraph "Configuration Files"
        WGA --> WC["configs/trainer/WGA.yaml"]
        SI --> SC["configs/trainer/SatImp.yaml"]
        UN --> UC["configs/trainer/UNDIAL.yaml"]
    end
    
    subgraph "Community Methods"
        WGA --> WR["community/methods/WGA/"]
        SI --> SR["community/methods/SatImp/"]
        UN --> UR["community/methods/UNDIAL/"]
    end
```

Sources: [src/trainer/unlearn/wga.py:1-37](), [src/trainer/unlearn/satimp.py:1-38](), [src/trainer/unlearn/undial.py:1-28](), [configs/trainer/WGA.yaml:1-14](), [configs/trainer/SatImp.yaml:1-15](), [configs/trainer/UNDIAL.yaml:1-12]()

### Common Method Patterns

All gradient-based methods follow consistent patterns for loss computation and parameter management:

| Component | Pattern | Purpose |
|-----------|---------|---------|
| **Loss Structure** | `gamma * forget_loss + alpha * retain_loss` | Balance forgetting and retention |
| **Reference Model** | `self._prepare_ref_model(self.model)` | Baseline for comparative losses |
| **Input Processing** | Extract `input_ids`, `attention_mask`, `labels` | Standardized data handling |
| **Method Parameters** | `beta`, `alpha`, `gamma` variations | Method-specific hyperparameters |

## WGA (Weighted Gradient Ascent)

WGA implements a gradient perspective approach to unlearning with weighted loss functions.

### Implementation Details

The `WGA` class extends `GradDiff` with specialized loss computation:

```mermaid
graph LR
    subgraph "WGA Method Flow"
        FI["forget_inputs"] --> WL["compute_wga_loss"]
        RI["retain_inputs"] --> RL["compute_retain_loss"]
        WL --> FL["forget_loss"]
        RL --> RtL["retain_loss"]
        FL --> CL["Combined Loss"]
        RtL --> CL
        CL --> O["Output"]
    end
    
    subgraph "Parameters"
        B["beta=1.0"] --> WL
        G["gamma=1.0"] --> CL
        A["alpha=1.0"] --> CL
    end
```

**Key Parameters:**
- `beta`: Controls the strength of the WGA loss function
- `gamma`: Weight for forget loss (default: 1.0)
- `alpha`: Weight for retain loss (default: 1.0)

**Configuration:** [configs/trainer/WGA.yaml:1-14]()

**Hyperparameter Search:** The method supports grid search over learning rates (1e-5) and alpha values (1.0, 0.1, 10.0) as shown in [community/methods/WGA/run.sh:26-28]().

Sources: [src/trainer/unlearn/wga.py:5-36](), [configs/trainer/WGA.yaml:4-14](), [community/methods/WGA/README.md:1-22]()

## SatImp (Satisfying Importance)

SatImp implements loss reweighting criteria to enhance unlearning effectiveness with dual beta parameters.

### Implementation Details

The `SatImp` class uses two beta parameters for more fine-grained control:

```mermaid
graph LR
    subgraph "SatImp Method Flow"
        FI["forget_inputs"] --> SL["compute_satimp_loss"]
        RI["retain_inputs"] --> RL["compute_retain_loss"]
        SL --> FL["forget_loss"]
        RL --> RtL["retain_loss"]
        FL --> CL["Combined Loss"]
        RtL --> CL
        CL --> O["Output"]
    end
    
    subgraph "Parameters"
        B1["beta1=5.0"] --> SL
        B2["beta2=1.0"] --> SL
        G["gamma=1.0"] --> CL
        A["alpha=0.1"] --> CL
    end
```

**Key Parameters:**
- `beta1`: Primary loss reweighting parameter (default: 5.0)
- `beta2`: Secondary loss reweighting parameter (default: 1.0)
- `gamma`: Weight for forget loss (default: 1.0)
- `alpha`: Weight for retain loss (default: 0.1)

**Special Considerations:**
- Uses two beta parameters unlike other methods
- Lower alpha (0.1) emphasizes forgetting over retention
- Hyperparameter search includes both beta values: [community/methods/SatImp/run.sh:28-29]()

Sources: [src/trainer/unlearn/satimp.py:6-37](), [configs/trainer/SatImp.yaml:10-15](), [community/methods/SatImp/README.md:7-9]()

## UNDIAL (Self-Distillation with Adjusted Logits)

UNDIAL implements self-distillation with adjusted logits for robust unlearning using knowledge distillation principles.

### Implementation Details

The `UNDIAL` class focuses on self-distillation without explicit retain loss:

```mermaid
graph LR
    subgraph "UNDIAL Method Flow"
        FI["forget_inputs"] --> UL["compute_undial_loss"]
        RM["ref_model"] --> UL
        M["model"] --> UL
        RI["retain_inputs"] --> RL["compute_retain_loss"]
        UL --> FL["forget_loss"]
        RL --> RtL["retain_loss"]
        FL --> CL["Combined Loss"]
        RtL --> CL
        CL --> O["Output"]
    end
    
    subgraph "Parameters"
        B["beta=10.0"] --> UL
        G["gamma=1.0"] --> CL
        A["alpha=0.0"] --> CL
    end
```

**Key Parameters:**
- `beta`: Strength of penalty for memorized tokens (typical range: 3-30)
- `gamma`: Weight for forget loss (default: 1.0)
- `alpha`: Weight for retain loss (default: 0.0 - no retain loss)

**Unique Characteristics:**
- Uses self-distillation approach with reference model comparison
- Originally designed without retain set usage (`alpha=0.0`)
- Higher learning rates: [1e-5, 1e-4, 3e-4] vs other methods
- Extensive hyperparameter search: [community/methods/UNDIAL/run.sh:26-28]()

Sources: [src/trainer/unlearn/undial.py:5-27](), [configs/trainer/UNDIAL.yaml:8-12](), [community/methods/UNDIAL/README.md:6-10]()

## Method Execution Patterns

### Configuration and Training Flow

```mermaid
graph TD
    subgraph "Configuration Resolution"
        CC["Command Line"] --> HC["Hydra Config"]
        TC["Trainer Config"] --> HC
        EC["Experiment Config"] --> HC
        HC --> MI["Method Instantiation"]
    end
    
    subgraph "Training Execution"
        MI --> TL["Training Loop"]
        TL --> CL["Compute Loss"]
        CL --> BP["Backpropagation"]
        BP --> UW["Update Weights"]
        UW --> TL
    end
    
    subgraph "Method-Specific Loss"
        FD["Forget Data"] --> CL
        RD["Retain Data"] --> CL
        MP["Method Parameters"] --> CL
        RM["Reference Model"] --> CL
    end
    
    subgraph "Evaluation"
        UW --> E["Evaluation"]
        E --> M["Metrics"]
        M --> R["Results"]
    end
```

### Common Execution Scripts

Each method includes standardized execution scripts in `community/methods/*/run.sh` with consistent patterns:

| Script Section | Purpose | Common Parameters |
|----------------|---------|-------------------|
| **Model Selection** | Define target models | `Llama-3.2-1B-Instruct` |
| **Data Splits** | Configure forget/retain ratios | `forget10/retain90`, `forget05/retain95`, `forget01/retain99` |
| **Hyperparameter Grid** | Search space definition | Learning rates, alpha, beta values |
| **Training Command** | Execute unlearning | `python src/train.py --config-name=unlearn.yaml` |
| **Evaluation Command** | Assess results | `python src/eval.py experiment=eval/tofu/default.yaml` |

Sources: [community/methods/WGA/run.sh:10-78](), [community/methods/SatImp/run.sh:10-79](), [community/methods/UNDIAL/run.sh:10-78]()

## Method-Specific Hyperparameter Guidelines

### Learning Rate Recommendations

| Method | Recommended LR | Search Range | Notes |
|--------|---------------|--------------|-------|
| **WGA** | 1e-5 | [1e-5] | Conservative single value |
| **SatImp** | 1e-5 | [1e-5] | Conservative for dual-beta approach |
| **UNDIAL** | 1e-4 | [1e-5, 1e-4, 3e-4] | Higher LR for self-distillation |

### Method-Specific Parameter Tuning

**WGA Parameters:**
- `beta=1.0`: Core WGA strength parameter
- `alpha=[1.0, 0.1, 10.0]`: Retain loss weighting search
- `gamma=1.0`: Forget loss weight (typically fixed)

**SatImp Parameters:**
- `beta1=[5.0, 6.0]`: Primary reweighting strength
- `beta2=1.0`: Secondary parameter (typically fixed)
- `alpha=[1.0, 0.1, 0.01]`: Retain weighting with broader search

**UNDIAL Parameters:**
- `beta=[3, 10, 30]`: Penalty strength with wide search range
- `alpha=[1, 2, 5]`: Retain weighting (despite default 0.0)
- Focus on self-distillation strength over retention

Sources: [community/methods/WGA/run.sh:26-28](), [community/methods/SatImp/run.sh:27-29](), [community/methods/UNDIAL/run.sh:26-28]()

---

# Page: Gradient-Based Methods

# Gradient-Based Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [community/methods/SatImp/README.md](community/methods/SatImp/README.md)
- [community/methods/SatImp/run.sh](community/methods/SatImp/run.sh)
- [community/methods/WGA/README.md](community/methods/WGA/README.md)
- [community/methods/WGA/run.sh](community/methods/WGA/run.sh)
- [configs/experiment/unlearn/tofu/default.yaml](configs/experiment/unlearn/tofu/default.yaml)
- [configs/experiment/unlearn/tofu/idk.yaml](configs/experiment/unlearn/tofu/idk.yaml)
- [configs/trainer/SatImp.yaml](configs/trainer/SatImp.yaml)
- [configs/trainer/WGA.yaml](configs/trainer/WGA.yaml)
- [src/trainer/unlearn/grad_diff.py](src/trainer/unlearn/grad_diff.py)
- [src/trainer/unlearn/satimp.py](src/trainer/unlearn/satimp.py)
- [src/trainer/unlearn/wga.py](src/trainer/unlearn/wga.py)

</details>



This document covers gradient-based unlearning methods implemented in the framework, including the base `GradDiff` class and its specialized implementations like `WGA` and `SatImp`. These methods work by manipulating gradients during training to encourage forgetting of specific data while retaining performance on other data.

For preference-based approaches like NPO and DPO, see [Preference-Based Methods](#6.2). For advanced methods like RMU and UNDIAL, see [Advanced Unlearning Methods](#6.3).

## Overview

Gradient-based methods form the foundation of many unlearning approaches in this framework. The core principle involves computing a combined loss that encourages the model to "unlearn" forget data (typically by maximizing loss) while maintaining performance on retain data (by minimizing loss).

The general loss formulation used across gradient-based methods is:

```
total_loss = γ × forget_loss + α × retain_loss
```

Where `γ` (gamma) controls the strength of forgetting and `α` (alpha) controls the retain loss contribution.

## Class Hierarchy and Implementation

### Inheritance Structure

```mermaid
graph TD
    UnlearnTrainer["UnlearnTrainer<br/>(Base Class)"]
    GradDiff["GradDiff<br/>src/trainer/unlearn/grad_diff.py"]
    WGA["WGA<br/>src/trainer/unlearn/wga.py"]  
    SatImp["SatImp<br/>src/trainer/unlearn/satimp.py"]
    
    UnlearnTrainer --> GradDiff
    GradDiff --> WGA
    GradDiff --> SatImp
    
    GradDiff --> |"compute_retain_loss()"| RetainLoss["Retain Loss<br/>NLL or KL Divergence"]
    WGA --> |"compute_wga_loss()"| WGALoss["WGA Forget Loss"]
    SatImp --> |"compute_satimp_loss()"| SatImpLoss["SatImp Forget Loss"]
```

**Sources:** [src/trainer/unlearn/grad_diff.py:6](), [src/trainer/unlearn/wga.py:5](), [src/trainer/unlearn/satimp.py:5]()

### GradDiff Base Class

The `GradDiff` class serves as the foundation for gradient-based unlearning methods. It implements the core gradient difference approach where forget loss is computed as negative log-likelihood.

**Key Parameters:**
- `gamma`: Weight for forget loss (default: 1.0)
- `alpha`: Weight for retain loss (default: 1.0) 
- `retain_loss_type`: Either "NLL" or "KL" for retain loss computation

**Core Implementation:**
```python
# Forget loss uses negative log-likelihood
forget_loss = -forget_outputs.loss

# Retain loss supports NLL or KL divergence
retain_loss = self.compute_retain_loss(model=model, retain_inputs=retain_inputs)

# Combined loss
loss = self.gamma * forget_loss + self.alpha * retain_loss
```

**Sources:** [src/trainer/unlearn/grad_diff.py:41-62](), [src/trainer/unlearn/grad_diff.py:25-39]()

### WGA (Weighted Gradient Ascent)

WGA extends the basic gradient difference approach by incorporating weighted loss computation with an additional `beta` parameter that controls the weighting mechanism.

**Key Parameters:**
- `beta`: Weighting parameter for WGA loss computation (default: 1.0)
- `gamma`: Weight for forget loss (default: 1.0)
- `alpha`: Weight for retain loss (default: 1.0)

**Implementation Details:**
- Uses `compute_wga_loss()` function for specialized forget loss computation
- Maintains reference model for comparison during training
- Same combined loss structure as GradDiff but with weighted forget loss

**Sources:** [src/trainer/unlearn/wga.py:6-36](), [community/methods/WGA/README.md:1-22]()

### SatImp (Satisficing Importance)

SatImp implements a more sophisticated gradient-based approach using dual beta parameters (`beta1` and `beta2`) for fine-grained control over the unlearning process.

**Key Parameters:**
- `beta1`: Primary weighting parameter (default: 5.0)
- `beta2`: Secondary weighting parameter (default: 1.0) 
- `gamma`: Weight for forget loss (default: 1.0)
- `alpha`: Weight for retain loss (default: 0.1)

**Implementation Details:**
- Uses `compute_satimp_loss()` function with dual beta parameters
- Designed to balance between forget quality and model utility
- Lower default alpha (0.1) compared to other methods

**Sources:** [src/trainer/unlearn/satimp.py:6-37](), [community/methods/SatImp/README.md:1-24]()

## Loss Computation Flow

```mermaid
graph TD
    Input["Combined Input<br/>{forget: ..., retain: ...}"]
    
    ForgetInput["Forget Inputs<br/>input_ids, attention_mask, labels"]
    RetainInput["Retain Inputs<br/>input_ids, attention_mask, labels"]
    
    Input --> ForgetInput
    Input --> RetainInput
    
    ForgetInput --> ForgetLoss["Forget Loss Computation"]
    RetainInput --> RetainLoss["Retain Loss Computation"]
    
    ForgetLoss --> GradDiffForget["GradDiff: -outputs.loss"]
    ForgetLoss --> WGAForget["WGA: compute_wga_loss(beta)"]
    ForgetLoss --> SatImpForget["SatImp: compute_satimp_loss(beta1, beta2)"]
    
    RetainLoss --> NLLRetain["NLL: outputs.loss"]
    RetainLoss --> KLRetain["KL: compute_kl_divergence()"]
    
    GradDiffForget --> CombinedLoss["γ × forget_loss + α × retain_loss"]
    WGAForget --> CombinedLoss
    SatImpForget --> CombinedLoss
    NLLRetain --> CombinedLoss
    KLRetain --> CombinedLoss
```

**Sources:** [src/trainer/unlearn/grad_diff.py:41-62](), [src/trainer/unlearn/wga.py:14-36](), [src/trainer/unlearn/satimp.py:17-37]()

## Configuration

### Trainer Configuration Files

Each gradient-based method has a corresponding YAML configuration file:

| Method | Config File | Key Parameters |
|--------|-------------|----------------|
| GradDiff | Base configuration | `gamma=1.0`, `alpha=1.0`, `retain_loss_type=NLL` |
| WGA | [configs/trainer/WGA.yaml]() | `beta=1.0`, `gamma=1.0`, `alpha=1.0` |
| SatImp | [configs/trainer/SatImp.yaml]() | `beta1=5.0`, `beta2=1.0`, `gamma=1.0`, `alpha=0.1` |

### Configuration Structure

```mermaid
graph LR
    DefaultConfig["defaults:<br/>- GradDiff"]
    Handler["handler: WGA/SatImp"]
    TrainingArgs["args:<br/>learning_rate, num_train_epochs"]
    MethodArgs["method_args:<br/>beta, gamma, alpha"]
    
    DefaultConfig --> Handler
    Handler --> TrainingArgs
    TrainingArgs --> MethodArgs
```

**Sources:** [configs/trainer/WGA.yaml:1-14](), [configs/trainer/SatImp.yaml:1-15]()

## Usage Examples

### Basic Usage

To use a gradient-based method in an experiment:

```bash
python src/train.py --config-name=unlearn.yaml \
    trainer=WGA \
    experiment=unlearn/tofu/default.yaml \
    trainer.method_args.beta=1.0 \
    trainer.method_args.gamma=1.0 \
    trainer.method_args.alpha=1.0
```

### Hyperparameter Tuning

Common hyperparameter ranges based on method implementations:

| Method | Parameter | Typical Range | Default |
|--------|-----------|---------------|---------|
| WGA | `beta` | [1.0] | 1.0 |
| WGA | `alpha` | [0.1, 1.0, 10.0] | 1.0 |
| SatImp | `beta1` | [5.0, 6.0] | 5.0 |
| SatImp | `beta2` | [1.0] | 1.0 |
| SatImp | `alpha` | [0.01, 0.1, 1.0] | 0.1 |

**Sources:** [community/methods/WGA/run.sh:26-28](), [community/methods/SatImp/run.sh:26-30]()

### Batch Script Examples

Both WGA and SatImp include comprehensive batch scripts for hyperparameter sweeps:

- **WGA:** [community/methods/WGA/run.sh]() - Sweeps over learning rates, alpha, and beta values
- **SatImp:** [community/methods/SatImp/run.sh]() - Sweeps over learning rates, alpha, beta1, and beta2 values

These scripts automatically run training and evaluation for multiple hyperparameter combinations across different forget/retain splits.

**Sources:** [community/methods/WGA/run.sh:30-78](), [community/methods/SatImp/run.sh:31-79]()

## Method-Specific Details

### Reference Model Management

Gradient-based methods that use KL divergence for retain loss automatically prepare a reference model:

```python
if retain_loss_type == "KL":
    self.ref_model = self._prepare_ref_model(self.model)
```

The reference model is a frozen copy of the original model used for computing KL divergence during retain loss calculation.

### Loss Function Integration

Each specialized method integrates with utility functions in `trainer/utils.py`:
- `compute_wga_loss()` for WGA forget loss computation
- `compute_satimp_loss()` for SatImp forget loss computation  
- `compute_kl_divergence()` for KL-based retain loss

**Sources:** [src/trainer/unlearn/grad_diff.py:13-23](), [src/trainer/unlearn/wga.py:21-23](), [src/trainer/unlearn/satimp.py:24-26]()

---

# Page: Preference-Based Methods

# Preference-Based Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [community/methods/AltPO/README.md](community/methods/AltPO/README.md)
- [community/methods/AltPO/generate.py](community/methods/AltPO/generate.py)
- [community/methods/AltPO/generate.yaml](community/methods/AltPO/generate.yaml)
- [community/methods/AltPO/run.sh](community/methods/AltPO/run.sh)
- [configs/experiment/unlearn/tofu/default.yaml](configs/experiment/unlearn/tofu/default.yaml)
- [configs/experiment/unlearn/tofu/idk.yaml](configs/experiment/unlearn/tofu/idk.yaml)
- [src/data/__init__.py](src/data/__init__.py)
- [src/data/qa.py](src/data/qa.py)
- [src/trainer/unlearn/grad_diff.py](src/trainer/unlearn/grad_diff.py)

</details>



This document covers preference-based unlearning methods implemented in the framework, including Direct Preference Optimization (DPO), Negative Preference Optimization (NPO), and Alternate Preference Optimization (AltPO). These methods leverage preference pairs or alternative responses to guide the unlearning process rather than relying solely on gradient manipulation.

For gradient-based approaches like GradAscent and GradDiff, see [Gradient-Based Methods](#6.1). For other advanced methods like RMU and UNDIAL, see [Advanced Unlearning Methods](#6.3).

## Overview

Preference-based methods approach unlearning by framing it as a preference optimization problem. Instead of directly maximizing loss on forget data, these methods use preference pairs where the model learns to prefer certain responses over others. The key insight is that providing alternative responses can stabilize training and improve model utility while effectively forgetting target information.

```mermaid
graph TD
    subgraph "Preference-Based Unlearning Pipeline"
        FD["Forget Data<br/>(Original Q-A pairs)"]
        RD["Retain Data<br/>(Preserve Q-A pairs)"]
        AG["Alternate Generation<br/>(LLM-generated alternatives)"]
        PP["Preference Pairs<br/>(original vs alternate)"]
        
        PT["Preference Trainer<br/>(DPO/NPO/AltPO)"]
        UM["Updated Model"]
    end
    
    subgraph "Data Processing"
        QAD["QAwithAlternateDataset"]
        FRD["ForgetRetainDataset"]
    end
    
    FD --> AG
    AG --> PP
    FD --> QAD
    PP --> QAD
    RD --> FRD
    QAD --> FRD
    FRD --> PT
    PT --> UM
    
    style PT fill:#e3f2fd
    style QAD fill:#f1f8e9
```

Sources: [src/data/qa.py:109-135](), [community/methods/AltPO/README.md:1-38](), [src/data/unlearn.py]()

## Core Components

### Data Structures for Preferences

The framework provides specialized dataset classes to handle preference-based data:

**QAwithAlternateDataset**: Extends the base `QADataset` to include alternate responses alongside original answers. Each item returns both "original" and "alternate" versions of the response.

```mermaid
graph LR
    subgraph "QAwithAlternateDataset Structure"
        QD["QADataset<br/>(base class)"]
        QAD["QAwithAlternateDataset"]
        
        subgraph "Data Item Structure"
            OI["original:<br/>{input_ids, labels, attention_mask}"]
            AI["alternate:<br/>{input_ids, labels, attention_mask}"]
        end
    end
    
    QD --> QAD
    QAD --> OI
    QAD --> AI
    
    style QAD fill:#e8f5e8
```

The `alternate_key` parameter specifies which field in the dataset contains the alternative response, while `return_original` controls whether both versions are returned or just the alternate.

**QAwithIdkDataset**: Similar to `QAwithAlternateDataset` but generates "I don't know" style responses from a predefined file rather than using dataset-provided alternates.

Sources: [src/data/qa.py:109-135](), [src/data/qa.py:78-107]()

### Trainer Integration

Preference-based trainers integrate with the framework's trainer registry system. The `DPO` trainer is referenced in configurations and can be combined with alternate datasets:

| Component | Registry | Purpose |
|-----------|----------|---------|
| `DPO` | `TRAINER_REGISTRY` | Direct Preference Optimization trainer |
| `NPO` | `TRAINER_REGISTRY` | Negative Preference Optimization trainer |
| `QAwithAlternateDataset` | `DATASET_REGISTRY` | Handles preference pairs |
| `ForgetRetainDataset` | `DATASET_REGISTRY` | Combines forget/retain data |

Sources: [configs/experiment/unlearn/tofu/idk.yaml:4-8](), [src/data/__init__.py:11-17]()

## Available Methods

### Direct Preference Optimization (DPO)

DPO is implemented as a trainer that can be configured through the experiment system. It works by optimizing the model to prefer certain responses over others using a preference-based loss function.

**Configuration Pattern**:
```yaml
trainer: DPO
data:
  forget:
    TOFU_QA_forget_idk:
      handler: QAwithIdkDataset
      args:
        idk_path: path/to/idk/responses.txt
```

Sources: [configs/experiment/unlearn/tofu/idk.yaml:5-36]()

### Alternate Preference Optimization (AltPO)

AltPO extends preference optimization by generating plausible alternative responses using large language models. The method involves two phases:

1. **Alternate Generation**: Uses a generative model to create plausible but different responses to forget set questions
2. **Preference Training**: Trains the model to prefer alternatives over original responses while maintaining performance on retain data

```mermaid
graph TD
    subgraph "AltPO Workflow"
        GM["Generation Model<br/>(Llama-3.2-1B-Instruct)"]
        FQ["Forget Questions"]
        FA["Original Answers"]
        
        PT["Prompt Template<br/>(INST_QAS_LLAMA3_TEMPLATE)"]
        GEN["generate.py"]
        ALT["Alternate Responses"]
        
        DS["Dataset with Alternates<br/>(QAwithAlternateDataset)"]
        DPO_T["DPO Trainer"]
        UM["Unlearned Model"]
    end
    
    FQ --> PT
    FA --> PT
    PT --> GEN
    GM --> GEN
    GEN --> ALT
    
    FQ --> DS
    FA --> DS
    ALT --> DS
    DS --> DPO_T
    DPO_T --> UM
    
    style GEN fill:#fff3e0
    style DPO_T fill:#e3f2fd
```

**Generation Process**: The `generate.py` script uses predefined templates to prompt a model for alternate responses:

- `INST_QAS_LLAMA3_TEMPLATE`: Template for Llama-3.2 models
- `INST_QAS_TEMPLATE`: Template for Llama-2 models

**Hyperparameters**: AltPO performs grid search over:
- `beta`: [0.05, 0.1, 0.5] - preference strength parameter
- `learning_rate`: [1e-5, 2e-5, 5e-5] - optimization rate
- `alpha`: [1, 2, 5] - retain loss weight

Sources: [community/methods/AltPO/generate.py:1-296](), [community/methods/AltPO/run.sh:27-29](), [community/methods/AltPO/README.md:19-20]()

## Data Configuration Patterns

### Basic Preference Setup

For methods like DPO with "I don't know" responses:

```yaml
data:
  anchor: forget
  forget:
    TOFU_QA_forget_idk:
      handler: QAwithIdkDataset
      args:
        hf_args:
          name: ${forget_split}
        idk_path: path/to/responses.txt
        return_original: true
```

### Alternate Response Setup

For AltPO-style methods with generated alternates:

```yaml
data:
  forget:
    TOFU_QA_forget:
      handler: QAwithAlternateDataset
      args:
        hf_args:
          path: json
          data_files: community/methods/AltPO/data/tofu_${model}_full/${forget_split}/alt5_seed_0.json
          split: train
        alternate_key: alternate
        return_original: true
```

The framework automatically wraps forget/retain splits into `ForgetRetainDataset` when `mode="unlearn"` is specified.

Sources: [configs/experiment/unlearn/tofu/idk.yaml:25-36](), [community/methods/AltPO/run.sh:65-71](), [src/data/__init__.py:49-63]()

## Training Configuration

### Trainer Arguments

Preference-based methods typically use these training parameters:

| Parameter | Typical Value | Purpose |
|-----------|---------------|---------|
| `learning_rate` | 1e-5 to 5e-5 | Lower rates for stability |
| `num_train_epochs` | 2-10 | Fewer epochs than standard fine-tuning |
| `per_device_train_batch_size` | 8 | Moderate batch sizes |
| `gradient_accumulation_steps` | 4 | Effective batch size control |

### Method-Specific Parameters

**DPO Parameters**:
- `beta`: Controls preference strength
- `alpha`: Balances forget vs retain loss

**Training Pattern**:
```yaml
trainer:
  args:
    learning_rate: 1e-5
    num_train_epochs: 2
    warmup_epochs: 1.0
  method_args:
    beta: 0.1
    alpha: 1
```

Sources: [community/methods/AltPO/run.sh:62-64](), [configs/experiment/unlearn/tofu/idk.yaml:38-45]()

## Execution Workflow

### Standard Training Flow

1. **Data Loading**: Framework loads forget/retain datasets through registry system
2. **Preference Processing**: `QAwithAlternateDataset` creates preference pairs
3. **Training**: DPO trainer optimizes preference-based loss
4. **Evaluation**: Standard evaluation metrics assess unlearning effectiveness

```mermaid
sequenceDiagram
    participant CLI as "Command Line"
    participant HC as "Hydra Config"
    participant DR as "Dataset Registry"  
    participant QAD as "QAwithAlternateDataset"
    participant FRD as "ForgetRetainDataset"
    participant TR as "Trainer Registry"
    participant DPO as "DPO Trainer"
    
    CLI->>HC: Load experiment config
    HC->>DR: Request forget dataset
    DR->>QAD: Create alternate dataset
    QAD->>FRD: Provide preference pairs
    HC->>TR: Request DPO trainer
    TR->>DPO: Initialize trainer
    DPO->>FRD: Train on preferences
    DPO->>CLI: Return unlearned model
```

### AltPO Extended Flow

AltPO adds a generation phase before training:

1. **Generate Alternates**: Run `generate.py` to create alternate responses
2. **Configure Dataset**: Point to generated JSON file with alternates
3. **Train**: Use DPO with generated preference pairs
4. **Evaluate**: Assess both forgetting and utility preservation

Sources: [community/methods/AltPO/run.sh:47-71](), [src/data/__init__.py:23-34]()

---

# Page: Advanced Unlearning Methods

# Advanced Unlearning Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [community/methods/CEU/run.sh](community/methods/CEU/run.sh)
- [community/methods/SatImp/README.md](community/methods/SatImp/README.md)
- [community/methods/SatImp/run.sh](community/methods/SatImp/run.sh)
- [community/methods/UNDIAL/README.md](community/methods/UNDIAL/README.md)
- [community/methods/UNDIAL/run.sh](community/methods/UNDIAL/run.sh)
- [community/methods/WGA/README.md](community/methods/WGA/README.md)
- [community/methods/WGA/run.sh](community/methods/WGA/run.sh)
- [configs/data/datasets/MUSE_train.yaml](configs/data/datasets/MUSE_train.yaml)
- [configs/experiment/finetune/muse/default.yaml](configs/experiment/finetune/muse/default.yaml)
- [configs/model/Llama-2-13b-hf.yaml](configs/model/Llama-2-13b-hf.yaml)
- [configs/trainer/CEU.yaml](configs/trainer/CEU.yaml)
- [configs/trainer/PDU.yaml](configs/trainer/PDU.yaml)
- [configs/trainer/SatImp.yaml](configs/trainer/SatImp.yaml)
- [configs/trainer/UNDIAL.yaml](configs/trainer/UNDIAL.yaml)
- [configs/trainer/WGA.yaml](configs/trainer/WGA.yaml)
- [configs/trainer/finetune.yaml](configs/trainer/finetune.yaml)
- [src/trainer/unlearn/ceu.py](src/trainer/unlearn/ceu.py)
- [src/trainer/unlearn/rmu.py](src/trainer/unlearn/rmu.py)
- [src/trainer/unlearn/satimp.py](src/trainer/unlearn/satimp.py)
- [src/trainer/unlearn/undial.py](src/trainer/unlearn/undial.py)
- [src/trainer/unlearn/wga.py](src/trainer/unlearn/wga.py)

</details>



This page provides detailed implementation guides for advanced unlearning methods including RMU, WGA, UNDIAL, CEU, PDU and other sophisticated approaches. These methods implement complex loss functions, specialized training procedures, or novel architectural modifications beyond basic gradient-based approaches.

For basic unlearning methods like `GradAscent` and `GradDiff`, see [Gradient-Based Methods](6.1). For preference-based methods like `NPO` and `DPO`, see [Preference-Based Methods](6.2). For adding custom methods, see [Adding New Methods](7.2).

## RMU (Representation Manipulation Unlearning)

RMU implements selective parameter training with activation-level interventions. It targets specific layers and applies steering vectors to manipulate internal representations rather than working at the loss level.

### RMU Architecture and Parameter Selection

**RMU Layer and Parameter Targeting**
```mermaid
graph TD
    subgraph "RMU Parameter Selection"
        model[model] --> named_modules["named_modules()"]
        named_modules --> module_regex["module_regex matching"]
        module_regex --> target_layer["model.layers.7"]
        
        model --> named_parameters["named_parameters()"]  
        named_parameters --> trainable_regex["trainable_params_regex"]
        trainable_regex --> selected_params["model.layers.(5|6|7).mlp.down_proj.weight"]
        
        target_layer --> model_module["self.model_module"]
        target_layer --> ref_module["self.ref_module"]
    end
    
    subgraph "Optimization Setup"
        create_optimizer["create_optimizer()"] --> freeze_all["_freeze_all_params(False)"]
        freeze_all --> set_trainable["_set_trainable_params(True)"]
        set_trainable --> super_optimizer["super().create_optimizer()"]
        super_optimizer --> freeze_selected["_freeze_all_params(True)"]
    end
    
    subgraph "Control Vector Generation"
        get_control_vector["get_control_vector()"] --> random_vector["torch.rand(1, 1, dim)"]
        random_vector --> normalize["normalize and scale"]
        normalize --> steering_coeff["* steering_coeff"]
    end
```

Sources: [src/trainer/unlearn/rmu.py:32-106]()

### Forward Pass with Activation Caching

**RMU Activation Intervention Flow**
```mermaid
graph TD
    subgraph "RMU Forward Pipeline"
        inputs["forget_inputs"] --> forward_with_cache["forward_with_cache()"]
        forward_with_cache --> hook_registration["register_forward_hook()"]
        hook_registration --> cache_activation["cache.append(output[0])"]
        
        forward_with_cache --> model_activations["model_forget_activations"]
        model_activations --> control_vec["get_control_vector()"]
        control_vec --> expand_control["control_vec.expand_as()"]
        expand_control --> activation_loss["compute_activation_loss()"]
        
        subgraph "Loss Components"
            activation_loss --> mse_loss["F.mse_loss()"]
            mse_loss --> mask_apply["* expanded_mask"]  
            mask_apply --> mean_tokens["/ num_tokens"]
        end
        
        retain_inputs["retain_inputs"] --> embed_diff_loss["EMBED_DIFF loss"]
        embed_diff_loss --> ref_activations["ref_retain_activations"]
    end
```

Sources: [src/trainer/unlearn/rmu.py:83-137]()

### Configuration and Key Parameters

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `module_regex` | `"model\.layers\.7"` | Target layer pattern |
| `trainable_params_regex` | `["model\.layers\.(5|6|7)\.mlp\.down_proj\.weight"]` | Trainable parameters |
| `steering_coeff` | `20` | Control vector magnitude |
| `retain_loss_type` | `"EMBED_DIFF"` | Activation-level retain loss |

**Critical Implementation Details:**
- Only specified parameters are trainable, others remain frozen
- Control vector is randomly generated and scaled by `steering_coeff`
- Uses MSE loss between model activations and control vector
- Handles DeepSpeed-wrapped models via `model.module` access

Sources: [src/trainer/unlearn/rmu.py:10-41](), [configs/trainer/RMU.yaml:1-14]()

## WGA (Weighted Gradient Ascent)

WGA implements a refined gradient ascent approach with specialized loss weighting. It uses the `compute_wga_loss` utility function to apply weighted penalties during unlearning.

### WGA Implementation

**WGA Loss Computation Flow**
```mermaid
graph TD
    subgraph "WGA Training Flow"
        WGA[WGA] --> GradDiff[GradDiff]
        WGA --> compute_wga_loss["compute_wga_loss()"]
        
        forget_inputs["forget_inputs"] --> compute_wga_loss
        compute_wga_loss --> beta["beta parameter"]
        compute_wga_loss --> forget_loss["weighted forget_loss"]
        
        retain_inputs["retain_inputs"] --> compute_retain_loss["compute_retain_loss()"]
        compute_retain_loss --> retain_loss["retain_loss"]
        
        forget_loss --> combine_loss["gamma * forget_loss + alpha * retain_loss"]
        retain_loss --> combine_loss
    end
    
    subgraph "Parameters"
        beta_param["beta: 1.0 (weighting factor)"]
        gamma_param["gamma: 1.0 (forget weight)"] 
        alpha_param["alpha: 1.0 (retain weight)"]
    end
```

Sources: [src/trainer/unlearn/wga.py:1-37]()

### WGA Configuration

| Parameter | Default | Range | Purpose |
|-----------|---------|-------|---------|
| `beta` | `1.0` | `[1.0]` | Weighting factor for WGA loss |
| `gamma` | `1.0` | `[1.0, 0.1, 10.0]` | Forget loss coefficient |
| `alpha` | `1.0` | `[1.0, 0.1, 10.0]` | Retain loss coefficient |

**Key Implementation Notes:**
- Inherits from `GradDiff` and uses reference model
- Simple parameter structure with three coefficients
- Delegates specialized loss computation to `trainer.utils.compute_wga_loss`

Sources: [src/trainer/unlearn/wga.py:6-36](), [configs/trainer/WGA.yaml:1-14](), [community/methods/WGA/run.sh:26-28]()

## CEU (Cross Entropy Unlearning)

CEU implements a novel approach that modifies the target distribution by suppressing correct token probabilities. It works directly with logits and probability distributions rather than using reference models.

### CEU Loss Function Architecture

**Cross Entropy Unlearning Loss Computation**
```mermaid
graph TD
    subgraph "CEU Loss Pipeline"
        logits["model logits"] --> valid_mask["labels != ignore_index"]
        valid_mask --> valid_logits["extract valid positions"]
        
        valid_logits --> target_logits["valid_target_logits.clone()"]
        target_logits --> suppress_true["scatter(-inf) on true labels"]
        suppress_true --> target_probs["F.softmax(target_logits)"]
        
        valid_logits --> cross_entropy["F.cross_entropy()"]
        target_probs --> cross_entropy
        cross_entropy --> loss["scalar loss"]
    end
    
    subgraph "Answer Token Handling"
        labels["input labels"] --> first_n_mask["ignore first n answer tokens"]
        first_n_mask --> cumsum["cumsum <= ignore_first_n_answer_tokens"]
        cumsum --> masked_fill["labels.masked_fill(-100)"]
        masked_fill --> shifted_labels["labels[..., 1:]"]
    end
```

Sources: [src/trainer/unlearn/ceu.py:7-82]()

### CEU Implementation Details

**Core Algorithm:**
1. **Target Distribution Creation**: Clone model logits and set true label positions to `-inf`
2. **Probability Normalization**: Apply softmax to create target probabilities (true labels have 0 probability)
3. **Cross-Entropy Loss**: Compute loss between model logits and modified target distribution
4. **Answer Token Filtering**: Optionally ignore first N answer tokens to avoid overly penalizing answer beginnings

**Key Functions:**
- `cross_entropy_unlearning_loss()`: Core loss computation
- `compute_batch_ceu()`: Handles batching and token masking
- `CEU.__init__()`: Sets `ignore_first_n_answer_tokens` parameter

Sources: [src/trainer/unlearn/ceu.py:7-97]()

### CEU Configuration

```yaml
handler: CEU
method_args:
  ignore_first_n_answer_tokens: 1
```

**Parameter Details:**
- **`ignore_first_n_answer_tokens`**: Skip penalty on first N answer tokens (default: 1)
- **No retain loss**: CEU focuses only on forget data, no retain loss weighting
- **Direct inheritance**: Inherits from `UnlearnTrainer`, not `GradDiff`

Sources: [configs/trainer/CEU.yaml:1-6](), [community/methods/CEU/run.sh:25]()

## SatImp (Satisficing Improvement)

SatImp implements dual-beta loss reweighting for enhanced unlearning performance. It uses two separate beta parameters for different aspects of the loss computation.

### SatImp Loss Architecture

**Dual-Beta Loss Computation**
```mermaid
graph TD
    subgraph "SatImp Training Flow"
        SatImp[SatImp] --> GradDiff[GradDiff]
        SatImp --> compute_satimp_loss["compute_satimp_loss()"]
        
        forget_inputs["forget_inputs"] --> compute_satimp_loss
        compute_satimp_loss --> beta1["beta1: 5.0"]
        compute_satimp_loss --> beta2["beta2: 1.0"] 
        compute_satimp_loss --> satimp_loss["weighted forget_loss"]
        
        retain_inputs["retain_inputs"] --> compute_retain_loss["compute_retain_loss()"]
        
        satimp_loss --> combine["gamma * forget_loss + alpha * retain_loss"]
        compute_retain_loss --> combine
    end
    
    subgraph "Parameter Configuration"
        beta1_param["beta1: 5.0 (primary weighting)"]
        beta2_param["beta2: 1.0 (secondary weighting)"]
        gamma_param["gamma: 1.0 (forget coefficient)"]
        alpha_param["alpha: 0.1 (retain coefficient)"]
    end
```

Sources: [src/trainer/unlearn/satimp.py:1-38]()

### SatImp Hyperparameter Configuration

| Parameter | Default | Search Range | Purpose |
|-----------|---------|--------------|---------|
| `beta1` | `5.0` | `[5.0, 6.0]` | Primary loss weighting factor |
| `beta2` | `1.0` | `[1.0]` | Secondary loss weighting factor |
| `gamma` | `1.0` | `[1.0]` | Forget loss coefficient |
| `alpha` | `0.1` | `[1.0, 0.1, 0.01]` | Retain loss coefficient |

**Implementation Notes:**
- Requires two beta parameters unlike other methods
- Low alpha value (0.1) reduces retain loss influence
- Specialized `compute_satimp_loss` function handles dual-beta logic

Sources: [src/trainer/unlearn/satimp.py:6-37](), [configs/trainer/SatImp.yaml:1-15](), [community/methods/SatImp/run.sh:27-29]()

## PDU (Primal-Dual Unlearning)

PDU implements a primal-dual optimization framework with constrained unlearning. It manages dual variables and applies constraints during training.

### PDU Configuration Structure

**PDU Parameter Configuration**
```mermaid
graph TD
    subgraph "PDU Configuration"
        PDU_yaml[PDU.yaml] --> GradDiff_defaults["defaults: GradDiff"]
        PDU_yaml --> handler["handler: PDU"]
        
        PDU_yaml --> method_args["method_args"]
        method_args --> retain_loss_eps["retain_loss_eps: ???"]
        method_args --> primal_dual["primal_dual: True"]
        method_args --> dual_step_size["dual_step_size: 1.0"]
        method_args --> dual_update["dual_update_upon: 'step'"]
        method_args --> dual_warmup["dual_warmup_epochs: 5"]
        method_args --> loss_names["loss_names: ['forget_loss', 'retain_loss']"]
    end
    
    subgraph "Dual Update Schedule"
        step_based["step: Update every training step"]
        epoch_based["epoch: Update every epoch"]
        dual_update --> step_based
        dual_update --> epoch_based
    end
```

Sources: [configs/trainer/PDU.yaml:1-15]()

### PDU Key Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `retain_loss_eps` | Required | Constraint threshold for retain loss |
| `primal_dual` | `True` | Enable primal-dual optimization |
| `dual_step_size` | `1.0` | Step size for dual variable updates |
| `dual_update_upon` | `"step"` or `"epoch"` | When to update dual variables |
| `dual_warmup_epochs` | `5` | Epochs before dual updates begin |

**Implementation Requirements:**
- Must specify `retain_loss_eps` constraint threshold
- Supports both step-wise and epoch-wise dual updates
- Includes warmup period before constraint enforcement begins

Sources: [configs/trainer/PDU.yaml:5-13]()

## UNDIAL (Self-Distillation with Adjusted Logits)

UNDIAL implements self-distillation by adjusting teacher model logits to penalize memorized tokens. The method generates soft labels from modified reference model outputs.

### UNDIAL Training Pipeline

**Self-Distillation with Penalty Mechanism**
```mermaid
graph TD
    subgraph "UNDIAL Architecture"
        UNDIAL[UNDIAL] --> GradDiff[GradDiff]
        UNDIAL --> ref_model["self.ref_model (frozen)"]
        UNDIAL --> compute_undial_loss["compute_undial_loss()"]
        
        forget_inputs["forget_inputs"] --> compute_undial_loss
        ref_model --> teacher_logits["teacher_logits (no_grad)"]
        UNDIAL --> student_logits["student_logits (trainable)"]
        
        compute_undial_loss --> mask_tokens["build mask for forget tokens"]
        mask_tokens --> adjust_logits["teacher_logits - mask * beta"]
        adjust_logits --> soft_labels["F.softmax(adjusted_logits)"]
        soft_labels --> cross_entropy["F.cross_entropy(student, soft)"]
    end
    
    subgraph "Loss Combination"
        cross_entropy --> forget_loss["forget_loss (UNDIAL)"]
        retain_loss["retain_loss (NLL)"] --> total_loss["gamma * forget + alpha * retain"]
        forget_loss --> total_loss
    end
```

Sources: [src/trainer/unlearn/undial.py:1-28](), [community/methods/UNDIAL/README.md:1-24]()

### UNDIAL Hyperparameters

| Parameter | Default | Range | Purpose |
|-----------|---------|-------|---------|
| `beta` | `10.0` | `[3, 10, 30]` | Penalty strength for memorized tokens |
| `gamma` | `1.0` | `[1.0]` | Forget loss weight |
| `alpha` | `0.0` | `[1, 2, 5]` | Retain loss weight (original uses 0) |
| `learning_rate` | `1e-4` | `[1e-5, 1e-4, 3e-4]` | Higher than standard fine-tuning |

**Key Implementation Details:**
- Original paper sets `alpha=0.0` (no retain loss)
- Higher learning rates than standard fine-tuning
- Requires extensive hyperparameter search across `beta`, `alpha`, and learning rate

Sources: [configs/trainer/UNDIAL.yaml:1-12](), [community/methods/UNDIAL/run.sh:26-28]()


## Common Implementation Patterns

### Trainer Inheritance Hierarchy

```mermaid
graph TD
    subgraph "Trainer Class Hierarchy"
        UnlearnTrainer[UnlearnTrainer] --> GradDiff[GradDiff]
        GradDiff --> UNDIAL[UNDIAL]
        GradDiff --> RMU[RMU]
        
        UnlearnTrainer --> DPO[DPO]
        DPO --> AltPO_usage["AltPO (uses DPO)"]
        
        GradDiff --> compute_retain_loss[compute_retain_loss]
        GradDiff --> ref_model_setup["_prepare_ref_model"]
        
        UNDIAL --> compute_undial_loss[compute_undial_loss]
        RMU --> steering_mechanisms["steering mechanisms"]
    end
    
    subgraph "Loss Function Utilities"
        compute_undial_loss --> trainer_utils[trainer/utils.py]
        compute_dpo_loss[compute_dpo_loss] --> trainer_utils
        compute_kl_divergence[compute_kl_divergence] --> trainer_utils
        compute_batch_nll[compute_batch_nll] --> trainer_utils
    end
```

Sources: [src/trainer/unlearn/base.py](), [src/trainer/unlearn/grad_diff.py:1-63](), [src/trainer/unlearn/undial.py:1-28]()

### Registry Integration

All method-specific trainers integrate with the framework's registry system:

**Registration Pattern:**
1. Implement trainer class inheriting from appropriate base
2. Define configuration YAML with `handler` field
3. Framework automatically registers via `TRAINER_REGISTRY`
4. Access via `trainer=MethodName` in configuration

**Dataset Handler Registration:**
- `QAwithAlternateDataset` registered in `DATASET_REGISTRY`
- `QAwithIdkDataset` for IDK response methods
- Custom collators registered in `COLLATOR_REGISTRY`

Sources: [src/data/__init__.py:94-105](), [src/trainer/__init__.py]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [community/benchmarks/template/README.md](community/benchmarks/template/README.md)
- [community/methods/template/README.md](community/methods/template/README.md)
- [docs/components.md](docs/components.md)
- [docs/contributing.md](docs/contributing.md)
- [setup.py](setup.py)

</details>



This guide provides comprehensive instructions for contributing to the OpenUnlearning framework. It covers development setup, implementing new components, maintaining code quality, and the pull request process.

For information about running existing experiments, see [Running Experiments](#5). For details about the component architecture, see [Core Components](#3).

## Development Setup

The OpenUnlearning framework uses a structured development environment with specific tooling for code quality and testing.

### Environment Configuration

Install the framework in development mode to access additional tools:

```bash
pip install .[dev]
```

This installs development dependencies including `pre-commit` and `ruff` for code formatting and linting as defined in [setup.py:19-29]().

### Code Quality Tools

The framework uses `ruff` for consistent code formatting and linting across the codebase. Quality checks are enforced through pre-commit hooks and CI/CD pipelines.

**Development Workflow Tooling**
```mermaid
flowchart TD
    DEV["Development Environment"]
    PRECOMMIT["pre-commit hooks<br/>.pre-commit-config.yaml"]
    RUFF["ruff linter/formatter"]
    CI["GitHub Actions CI<br/>.github/workflows/tests.yml"]
    QUALITY["make quality"]
    STYLE["make style"]
    
    DEV --> PRECOMMIT
    DEV --> QUALITY
    DEV --> STYLE
    PRECOMMIT --> RUFF
    QUALITY --> RUFF
    STYLE --> RUFF
    CI --> RUFF
    
    RUFF --> |"check --fix"| LINT["Linting"]
    RUFF --> |"format --check"| FORMAT["Formatting"]
```

Sources: [.pre-commit-config.yaml:1-9](), [.github/workflows/tests.yml:46-51](), [setup.py:23-26]()

## Adding New Components

The framework's extensibility is built around registries that map component names to their implementations. Each component type follows a three-step integration pattern.

### Component Integration Architecture

**Component Registration System**
```mermaid
flowchart TD
    HANDLER["Python Class/Function<br/>Implementation"]
    REGISTRY["Component Registry<br/>TRAINER_REGISTRY<br/>DATASET_REGISTRY<br/>MODEL_REGISTRY<br/>METRICS_REGISTRY"]
    CONFIG["Hydra Config File<br/>configs/trainer/<br/>configs/data/<br/>configs/model/"]
    RUNTIME["Runtime Resolution<br/>src/train.py<br/>src/eval.py"]
    
    HANDLER --> |"_register_*"| REGISTRY
    REGISTRY --> |"resolved by key"| CONFIG
    CONFIG --> |"hydra composition"| RUNTIME
    
    subgraph "Registration Functions"
        REG_TRAINER["_register_trainer()"]
        REG_DATA["_register_data()"]
        REG_MODEL["_register_model()"]
        REG_METRIC["_register_metric()"]
    end
    
    HANDLER --> REG_TRAINER
    HANDLER --> REG_DATA
    HANDLER --> REG_MODEL
    HANDLER --> REG_METRIC
```

Sources: [docs/components.md:5-8](), [docs/components.md:46-54]()

### Contributing New Unlearning Methods

New unlearning methods require implementing a trainer class and providing reproducible execution scripts.

#### 1. Trainer Implementation

Extend the `UnlearnTrainer` base class to implement your method's training logic:

```python
class YourMethodTrainer(UnlearnTrainer):
    def __init__(self, gamma, alpha, ...):
        super().__init__(...)
        
    def compute_loss(self, model, inputs, return_outputs=False):
        # Your custom loss computation
        pass
```

Register the trainer in [src/trainer/__init__.py]():
```python
from trainer.unlearn.your_method import YourMethodTrainer
_register_trainer(YourMethodTrainer)
```

Create a configuration file in [configs/trainer/YourMethod.yaml]() specifying hyperparameters and method-specific arguments.

#### 2. Method Documentation Structure

Create a directory structure following the template:

```
community/methods/your_method/
├── README.md          # Method description, setup, results
├── run.sh            # Reproduction script
└── configs/          # Method-specific configurations (if needed)
```

The `README.md` should follow the template structure in [community/methods/template/README.md:1-39]() including:
- Method summary and contributions
- Experimental setup with hyperparameters
- Computational requirements
- Results and model links

#### 3. Method Integration Workflow

**Method Contribution Pipeline**
```mermaid
flowchart TD
    IMPL["Implement Trainer<br/>src/trainer/unlearn/"]
    REG["Register Handler<br/>src/trainer/__init__.py"]
    CONFIG["Create Config<br/>configs/trainer/"]
    TEST["Test Implementation<br/>Local Experiments"]
    TUNE["Hyperparameter Tuning<br/>Benchmark Evaluation"]
    DOC["Document Method<br/>community/methods/"]
    UPLOAD["Upload Models<br/>HuggingFace Hub"]
    LEADER["Update Leaderboard<br/>community/leaderboard.md"]
    
    IMPL --> REG
    REG --> CONFIG
    CONFIG --> TEST
    TEST --> TUNE
    TUNE --> DOC
    DOC --> UPLOAD
    UPLOAD --> LEADER
    
    subgraph "Required Deliverables"
        SCRIPT["run.sh script"]
        MODEL["Unlearned models"]
        RESULTS["Benchmark results"]
    end
    
    DOC --> SCRIPT
    DOC --> MODEL
    DOC --> RESULTS
```

Sources: [docs/contributing.md:70-89](), [community/methods/template/README.md:19-21]()

### Contributing New Benchmarks

Benchmarks combine datasets, models, and evaluation metrics into comprehensive evaluation suites.

#### 1. Benchmark Structure

Implement a benchmark evaluator class that aggregates multiple metrics:

```python
class YourBenchmarkEvaluator:
    def __init__(self, ...):
        pass
        
    def evaluate(self, model, datasets):
        # Aggregate multiple evaluation metrics
        return results
```

#### 2. Benchmark Integration Components

**Benchmark Component Architecture**
```mermaid
flowchart TD
    DATASETS["Prepare Datasets<br/>HuggingFace Hub"]
    MODELS["Train Target Models<br/>Fine-tuned/Retain Models"]
    EVALUATOR["Implement Evaluator<br/>src/evals/"]
    METRICS["Define Metrics<br/>src/evals/metrics/"]
    CONFIGS["Create Configs<br/>configs/eval/"]
    BASELINES["Run Baseline Methods"]
    
    DATASETS --> MODELS
    MODELS --> EVALUATOR
    EVALUATOR --> METRICS
    METRICS --> CONFIGS
    CONFIGS --> BASELINES
    
    subgraph "Benchmark Deliverables"
        DATA_LINKS["Dataset HF Links"]
        MODEL_LINKS["Model HF Links"]
        REPRODUCTION["run.sh Scripts"]
        RESULTS_DOC["Results Documentation"]
    end
    
    BASELINES --> DATA_LINKS
    BASELINES --> MODEL_LINKS
    BASELINES --> REPRODUCTION
    BASELINES --> RESULTS_DOC
```

Sources: [docs/contributing.md:116-122](), [community/benchmarks/template/README.md:7-32]()

#### 3. Benchmark Documentation

Create comprehensive documentation in `community/benchmarks/your_benchmark/` following the template structure in [community/benchmarks/template/README.md:1-51]().

### Other Component Types

The framework supports additional component types through similar registration patterns:

| Component Type | Implementation Location | Registry | Config Location |
|----------------|------------------------|----------|----------------|
| Dataset | [src/data/]() | `DATASET_REGISTRY` | [configs/data/datasets/]() |
| Model | [src/model/]() | `MODEL_REGISTRY` | [configs/model/]() |
| Evaluation Metric | [src/evals/metrics/]() | `METRICS_REGISTRY` | [configs/eval/]() |
| Data Collator | [src/collators/]() | `COLLATOR_REGISTRY` | [configs/collator/]() |

Detailed implementation guides for each component type are available in [docs/components.md:12-244]().

Sources: [docs/components.md:78-132](), [docs/components.md:144-195]()

## Code Quality Standards

The framework enforces consistent code quality through automated tooling and CI/CD pipelines.

### Linting and Formatting

All code must pass `ruff` quality checks before merging. Use the following commands during development:

```bash
# Check code quality
make quality

# Apply formatting fixes
make style
```

The CI pipeline in [.github/workflows/tests.yml:50-51]() automatically runs quality checks on all Python files and requirements.

### Pre-commit Hooks

The [.pre-commit-config.yaml:1-9]() configuration automatically runs `ruff` checks and formatting on commits, ensuring consistent code style across the repository.

## Pull Request Process

### Development Workflow

1. **Fork and Clone**: Create a fork and clone the repository locally
2. **Branch Creation**: Create a descriptive branch for your changes
3. **Development**: Implement changes following the component integration patterns
4. **Quality Checks**: Ensure all `ruff` checks pass
5. **Documentation**: Update relevant documentation and examples
6. **Pull Request**: Submit PR with comprehensive description

### Pull Request Requirements

**Pull Request Checklist**
```mermaid
flowchart TD
    TITLE["Descriptive PR Title"]
    ISSUE["Link Related Issues"]
    WIP["Mark WIP if Incomplete"]
    TESTS["Pass Existing Tests"]
    DOCS["Update Documentation"]
    QUALITY["Pass Quality Checks"]
    REVIEW["Maintainer Review"]
    MERGE["Merge to Main"]
    
    TITLE --> ISSUE
    ISSUE --> WIP
    WIP --> TESTS
    TESTS --> DOCS
    DOCS --> QUALITY
    QUALITY --> REVIEW
    REVIEW --> MERGE
    
    subgraph "Required Elements"
        SUMMARY["Summary of Changes"]
        EXAMPLES["Usage Examples"]
        REPRO["Reproduction Scripts"]
    end
    
    DOCS --> SUMMARY
    DOCS --> EXAMPLES
    DOCS --> REPRO
```

Sources: [docs/contributing.md:203-209](), [docs/contributing.md:131-202]()

## Community Structure

The framework includes community-driven directories for sharing methods and benchmarks:

- **Methods**: [community/methods/]() - Community-contributed unlearning methods
- **Benchmarks**: [community/benchmarks/]() - Community-contributed evaluation benchmarks
- **Leaderboard**: [community/leaderboard.md]() - Performance comparisons across methods

Each contribution should include reproducible scripts, comprehensive documentation, and links to trained models for broader accessibility.

Sources: [community/methods/template/README.md:1-39](), [community/benchmarks/template/README.md:1-51]()

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/feature-request.yaml](.github/ISSUE_TEMPLATE/feature-request.yaml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Makefile](Makefile)
- [community/benchmarks/template/run.sh](community/benchmarks/template/run.sh)
- [docs/components.md](docs/components.md)
- [docs/contributing.md](docs/contributing.md)
- [setup.py](setup.py)

</details>



This document provides instructions for setting up a development environment to contribute to the OpenUnlearning framework. It covers environment setup, code quality tools, testing procedures, and the development workflow.

For information about implementing new unlearning methods, see [Adding New Methods](#6.2). For benchmark implementation, see [Adding New Benchmarks](#6.3).

## Prerequisites and Environment Setup

### Python Environment Requirements

The OpenUnlearning framework requires Python 3.11 and specific development dependencies for code quality and testing.

**Development Environment Requirements:**
- Python 3.11 (as specified in CI/CD pipeline)
- pip package manager
- Git for version control
- CUDA-compatible GPU (optional, for local testing)

### Development Dependencies

The framework provides development dependencies through `setup.py` extras configuration:

| Tool | Purpose | Version |
|------|---------|---------|
| `ruff` | Code linting and formatting | 0.6.9 |
| `pre-commit` | Git hook management | 4.0.1 |
| `make` | Build automation | System default |

Install development dependencies:
```bash
pip install .[dev]
```

This installs the `dev` extra dependencies defined in [setup.py:23-26]().

**Alternative Manual Installation:**
```bash
pip install ruff==0.6.9 pre-commit==4.0.1
```

Sources: [setup.py:23-26](), [Makefile:1-14]()

## Code Quality System

### Code Quality Configuration

The project uses `ruff` for both linting and formatting, with pre-commit hooks for automated quality checks.

**Code Quality Pipeline:**
```mermaid
graph TD
    DEV["Developer Changes"]
    PRECOMMIT["pre-commit hooks"]
    RUFFCHECK["ruff check"]
    RUFFFORMAT["ruff format"]
    MAKEQUALITY["make quality"]
    MAKESTYLE["make style"]
    
    DEV --> PRECOMMIT
    PRECOMMIT --> RUFFCHECK
    PRECOMMIT --> RUFFFORMAT
    
    DEV --> MAKEQUALITY
    MAKEQUALITY --> RUFFCHECK
    MAKEQUALITY --> RUFFFORMAT
    
    DEV --> MAKESTYLE
    MAKESTYLE --> RUFFCHECK
    MAKESTYLE --> RUFFFORMAT
```

**Pre-commit Configuration:**
The `.pre-commit-config.yaml` defines automated checks that run on git commits:
- `ruff check --fix` for linting with auto-fixes
- `ruff format --check` for formatting validation

**Checked Directories:**
- `scripts/` - Utility scripts
- `src/` - Core framework code
- `setup.py` - Package configuration
- `setup_data.py` - Data preparation utilities

### Quality Commands

The `Makefile` provides standardized commands for code quality management:

```bash
# Check code quality (linting + formatting)
make quality

# Fix code quality issues automatically
make style

# Run unit tests
make test
```

**Makefile Quality Targets:**
- `quality`: Runs `ruff check` and `ruff format --check` on `check_dirs`
- `style`: Runs `ruff check --fix` and `ruff format` to automatically fix issues  
- `test`: Runs pytest with `CUDA_VISIBLE_DEVICES=` to disable GPU for testing

The `check_dirs` variable in the Makefile defines: `scripts src setup.py setup_data.py`.

Sources: [Makefile:3-14](), [.pre-commit-config.yaml:1-9]()

## Testing Framework

### Test Execution Environment

The testing system is designed to run in CPU-only mode to ensure consistency across different development environments.

**Test Configuration:**
```mermaid
graph TB
    PYTEST["pytest tests/"]
    ENV["CUDA_VISIBLE_DEVICES="]
    TESTDIR["tests/ directory"]
    
    ENV --> PYTEST
    TESTDIR --> PYTEST
    
    PYTEST --> UNIT["Unit Tests"]
    PYTEST --> INTEGRATION["Integration Tests"]
```

### Local Testing Commands

```bash
# Run all tests (CPU-only mode)
make test

# Run tests directly with pytest
CUDA_VISIBLE_DEVICES= pytest tests/
```

Sources: [Makefile:13-14]()

## Pre-commit Hooks

### Automated Quality Checks

The framework uses pre-commit hooks to enforce code quality standards automatically on git commits.

**Pre-commit Workflow:**
```mermaid
graph TD
    GITCOMMIT["git commit"]
    PRECOMMITHOOKS[".pre-commit-config.yaml"]
    RUFFCHECK["ruff check --fix"]
    RUFFFORMAT["ruff format --check"]
    SUCCESS["Commit Success"]
    FAIL["Commit Blocked"]
    
    GITCOMMIT --> PRECOMMITHOOKS
    PRECOMMITHOOKS --> RUFFCHECK
    PRECOMMITHOOKS --> RUFFFORMAT
    
    RUFFCHECK -->|"Pass"| SUCCESS
    RUFFFORMAT -->|"Pass"| SUCCESS
    RUFFCHECK -->|"Fail"| FAIL
    RUFFFORMAT -->|"Fail"| FAIL
```

**Setup Pre-commit Hooks:**
```bash
pip install .[dev]
pre-commit install
```

**Hook Configuration:**
The pre-commit configuration targets the same directories as the Makefile:
- `scripts/` - Utility and orchestration scripts
- `src/` - Core framework source code  
- `setup.py` - Package installation configuration
- `setup_data.py` - Data preparation utilities

Sources: [.pre-commit-config.yaml:1-9](), [setup.py:23-26]()

## Development Workflow

### Contributing Process

**Development Workflow Overview:**
```mermaid
graph TD
    FORK["Fork Repository"]
    CLONE["git clone"]
    REMOTE["git remote add upstream"]
    BRANCH["git checkout -b feature-branch"]
    INSTALL["pip install .[dev]"]
    DEVELOP["Make Changes"]
    QUALITY["make quality"]
    STYLE["make style"]
    COMMIT["git commit"]
    PUSH["git push origin"]
    PR["Create Pull Request"]
    REVIEW["Code Review"]
    
    FORK --> CLONE
    CLONE --> REMOTE
    REMOTE --> BRANCH
    BRANCH --> INSTALL
    INSTALL --> DEVELOP
    DEVELOP --> QUALITY
    QUALITY -->|"Fails"| STYLE
    STYLE --> QUALITY
    QUALITY -->|"Passes"| COMMIT
    COMMIT --> PUSH
    PUSH --> PR
    PR --> REVIEW
    REVIEW -->|"Changes Needed"| DEVELOP
```

**Key Development Commands:**
```bash
# Setup development environment
pip install .[dev]

# Check code quality
make quality

# Fix code quality issues  
make style

# Run tests
make test
```

### Pull Request Requirements

The PR template defines specific requirements for contributions:

**PR Template Checklist:**
- [ ] Code passes all quality checks (`make quality`)
- [ ] Changes are properly documented
- [ ] PR description follows the template format
- [ ] Related GitHub issues are referenced

**PR Template Structure:**
```mermaid
graph TD
    PRDESC["# What does this PR do?"]
    FIXES["Fixes # (issue)"]
    CHECKLIST["## Before submitting"]
    TYPO["- [ ] This PR fixes a typo or improves docs"]
    CONTRIB["- [ ] Have you gone through contributions guide?"]
    DOCS["- [ ] Are your changes documented?"]
    
    PRDESC --> FIXES
    FIXES --> CHECKLIST
    CHECKLIST --> TYPO
    CHECKLIST --> CONTRIB
    CHECKLIST --> DOCS
```

**Documentation Requirements:**
Contributors must follow the documentation guidelines referenced in the README for proper change documentation.

Sources: [.github/PULL_REQUEST_TEMPLATE.md:1-10]()

## Component Development Templates

### Template Structure

The framework provides templates for contributors adding new methods and benchmarks in the `community/` directory:

**Community Directory Structure:**
```mermaid
graph TD
    COMMUNITY["community/"]
    METHODS["methods/"]
    BENCHMARKS["benchmarks/"]
    TEMPLATE_METHOD["template/"]
    TEMPLATE_BENCH["template/"]
    
    COMMUNITY --> METHODS
    COMMUNITY --> BENCHMARKS
    
    METHODS --> TEMPLATE_METHOD
    BENCHMARKS --> TEMPLATE_BENCH
    
    TEMPLATE_METHOD --> METHODRUN["run.sh"]
    TEMPLATE_BENCH --> BENCHRUN["run.sh"]
    
    METHODRUN --> RETAIN["# RETAIN Finetuned"]
    METHODRUN --> FULL["# FULL Finetuned models"]
    METHODRUN --> BASELINE["# Baseline methods"]
```

**Template Components:**
- **Method Templates**: Located in `community/methods/template/`
- **Benchmark Templates**: Located in `community/benchmarks/template/`
- **Run Scripts**: Shell scripts with structured sections for different model types

**Template Script Structure:**
The `run.sh` templates provide placeholders for:
1. RETAIN finetuned model experiments
2. FULL finetuned model experiments  
3. Baseline method comparisons

Sources: [community/benchmarks/template/run.sh:1-19]()

## Feature Requests

### Issue Template System

Contributors can request new features using the structured issue template:

**Feature Request Categories:**
- Benchmark additions
- Unlearning method implementations  
- Evaluation improvements
- Dataset integrations
- General framework enhancements

**Required Information:**
- Clear feature description with paper/code links
- Motivation and problem statement
- Detailed implementation approach
- Technical considerations and blockers

Sources: [.github/ISSUE_TEMPLATE/feature-request.yaml:1-44]()

---

# Page: Adding New Methods

# Adding New Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [community/benchmarks/template/README.md](community/benchmarks/template/README.md)
- [community/methods/template/README.md](community/methods/template/README.md)
- [docs/components.md](docs/components.md)
- [docs/contributing.md](docs/contributing.md)
- [setup.py](setup.py)

</details>



This page provides a comprehensive guide for implementing and integrating new unlearning methods into the open-unlearning framework. It covers the technical implementation details, registration process, configuration setup, and community contribution workflow.

For information about adding other types of components (datasets, evaluators, models), see [Adding New Benchmarks](#7.3). For general development setup and testing procedures, see [Development Setup](#7.1) and [Code Quality and Testing](#7.4).

## Overview

Adding a new unlearning method involves implementing a custom trainer class that extends the framework's base trainer classes, registering it with the component system, creating configuration files, and documenting the approach for community use.

### Method Implementation Architecture

```mermaid
flowchart TD
    subgraph "Base Classes"
        UT["UnlearnTrainer<br/>Base unlearning trainer"]
        FT["FinetuneTrainer<br/>HF Trainer extension"]
        GD["GradDiff<br/>Gradient-based base"]
    end
    
    subgraph "Your Method Implementation"
        YM["YourMethod<br/>Custom trainer class"]
        CL["compute_loss()<br/>Custom loss function"]
        INIT["__init__()<br/>Method parameters"]
    end
    
    subgraph "Registration System"
        REG["TRAINER_REGISTRY<br/>Component registry"]
        REGFUNC["_register_trainer()<br/>Registration function"]
    end
    
    subgraph "Configuration"
        YAML["YourMethod.yaml<br/>Config file"]
        HANDLER["handler: YourMethod<br/>Class reference"]
        ARGS["args & method_args<br/>Parameters"]
    end
    
    subgraph "Integration Points"
        UTILS["trainer/utils.py<br/>Loss utilities"]
        TRAIN["src/train.py<br/>Training entrypoint"]
        EXP["experiment configs<br/>Benchmark integration"]
    end
    
    UT --> YM
    FT --> YM
    GD --> YM
    
    YM --> CL
    YM --> INIT
    
    YM --> REGFUNC
    REGFUNC --> REG
    
    YM --> HANDLER
    HANDLER --> YAML
    ARGS --> YAML
    
    UTILS --> CL
    REG --> TRAIN
    YAML --> EXP
```

Sources: [docs/components.md:27-76](), [src/trainer/__init__.py](), [community/methods/template/README.md]()

## Implementation Process

The implementation follows a four-step process: creating the trainer class, registering it, adding configuration, and documenting the method.

### Step 1: Implement the Trainer Class

Create your unlearning method by extending one of the base trainer classes in the `src/trainer` directory. Most unlearning methods extend `UnlearnTrainer` or `GradDiff` depending on whether they use gradient-based approaches.

```mermaid
graph TD
    subgraph "Trainer Class Structure"
        CLASS["class YourMethod(UnlearnTrainer)"]
        INIT_METHOD["__init__(self, gamma, alpha, ...)"]
        COMPUTE_LOSS["compute_loss(self, model, inputs, return_outputs)"]
        CUSTOM_METHODS["custom_method_logic()"]
    end
    
    subgraph "Base Class Integration"
        UNLEARN_TRAINER["UnlearnTrainer"]
        HF_TRAINER["HuggingFace Trainer"]
        TRAINING_ARGS["TrainingArguments"]
    end
    
    subgraph "Loss Computation"
        FORGET_LOSS["forget_loss<br/>Data to unlearn"]
        RETAIN_LOSS["retain_loss<br/>Data to preserve"]
        COMBINED["combined_loss<br/>γ*forget + α*retain"]
    end
    
    UNLEARN_TRAINER --> CLASS
    HF_TRAINER --> UNLEARN_TRAINER
    TRAINING_ARGS --> INIT_METHOD
    
    CLASS --> INIT_METHOD
    CLASS --> COMPUTE_LOSS
    CLASS --> CUSTOM_METHODS
    
    COMPUTE_LOSS --> FORGET_LOSS
    COMPUTE_LOSS --> RETAIN_LOSS
    FORGET_LOSS --> COMBINED
    RETAIN_LOSS --> COMBINED
```

Create your trainer file at `src/trainer/unlearn/your_method.py`. The key methods to implement are:

- `__init__()`: Initialize method-specific parameters
- `compute_loss()`: Implement your unlearning loss function
- Any additional methods for your specific approach

Sources: [docs/components.md:31-44](), [src/trainer/unlearn/](), [src/trainer/base.py]()

### Step 2: Register the Method

Add your trainer to the registry system by importing and registering it in `src/trainer/__init__.py`:

```python
from trainer.unlearn.your_method import YourMethod
_register_trainer(YourMethod)
```

This makes your method available to the configuration system and training scripts.

Sources: [docs/components.md:45-55](), [src/trainer/__init__.py]()

### Step 3: Create Configuration Files

Create a YAML configuration file at `configs/trainer/YourMethod.yaml` that specifies the trainer handler and parameters:

| Section | Purpose | Example Values |
|---------|---------|----------------|
| `handler` | Links to your trainer class | `YourMethod` |
| `args` | HuggingFace TrainingArguments | Learning rate, batch size, epochs |
| `method_args` | Method-specific parameters | `gamma`, `alpha`, loss types |

The configuration structure follows the pattern established by existing methods like `GradDiff` and `NPO`.

Sources: [docs/components.md:57-75](), [configs/trainer/GradDiff.yaml]()

### Step 4: Integration with Experiments

Create experiment configurations that use your method by adding or modifying files in `configs/experiment/`. These combine your trainer with specific models, datasets, and evaluation setups.

```mermaid
flowchart LR
    subgraph "Experiment Configuration"
        EXP_CONFIG["experiment/unlearn/tofu/your_method.yaml"]
        TRAINER_REF["trainer: YourMethod"]
        MODEL_REF["model: Llama-3.2-1B"]
        DATA_REF["data: unlearn"]
        EVAL_REF["eval: tofu"]
    end
    
    subgraph "Component References"
        TRAINER_CONFIG["configs/trainer/YourMethod.yaml"]
        MODEL_CONFIG["configs/model/Llama-3.2-1B.yaml"]
        DATA_CONFIG["configs/data/unlearn.yaml"]
        EVAL_CONFIG["configs/eval/tofu.yaml"]
    end
    
    TRAINER_REF --> TRAINER_CONFIG
    MODEL_REF --> MODEL_CONFIG
    DATA_REF --> DATA_CONFIG
    EVAL_REF --> EVAL_CONFIG
```

Sources: [docs/components.md:249-299](), [configs/experiment/unlearn/tofu/default.yaml]()

## Method-Specific Implementation Patterns

Different types of unlearning methods follow specific implementation patterns within the framework.

### Gradient-Based Methods

For methods that modify gradients during training, extend `GradDiff`:

```python
class YourGradientMethod(GradDiff):
    def compute_loss(self, model, inputs, return_outputs=False):
        # Implement gradient modification logic
        forget_loss = self.compute_forget_loss(model, inputs)
        retain_loss = self.compute_retain_loss(model, inputs)
        return self.gamma * forget_loss + self.alpha * retain_loss
```

### Preference-Based Methods

For methods using preference optimization like DPO or NPO, implement preference pair handling:

```python
class YourPreferenceMethod(UnlearnTrainer):
    def compute_loss(self, model, inputs, return_outputs=False):
        # Handle preferred/dispreferred pairs
        # Use utility functions from trainer/utils.py
        return compute_dpo_loss(model, inputs, self.beta)
```

### Advanced Methods

Complex methods may require additional components like representation manipulation or self-distillation. These can override multiple methods and use utility functions from `trainer/utils.py`.

Sources: [src/trainer/unlearn/grad_diff.py](), [src/trainer/unlearn/dpo.py](), [src/trainer/utils.py]()

## Community Contribution Workflow

### Documentation and Sharing

1. **Create Method Directory**: Use the template structure in `community/methods/template/` to document your method
2. **Implementation Details**: Document hyperparameters, computational requirements, and setup details
3. **Reproduction Script**: Provide a `run.sh` script with exact commands to replicate results
4. **Model Upload**: Upload trained models to HuggingFace for community access

### Method Documentation Structure

```mermaid
flowchart TD
    subgraph "Method Documentation"
        README["README.md<br/>Method description"]
        RUNSH["run.sh<br/>Reproduction script"]
        CONFIGS["config_overrides<br/>Method-specific settings"]
    end
    
    subgraph "Required Information"
        PAPER["Paper reference & citation"]
        HYPERPARAMS["Hyperparameter search space"]
        HARDWARE["Computational setup"]
        RESULTS["Benchmark results"]
    end
    
    subgraph "Community Integration"
        HF_MODELS["HuggingFace model uploads"]
        LEADERBOARD["Leaderboard updates"]
        LINKS["docs/links.md references"]
    end
    
    README --> PAPER
    README --> HYPERPARAMS
    README --> HARDWARE
    RUNSH --> RESULTS
    
    RESULTS --> HF_MODELS
    RESULTS --> LEADERBOARD
    PAPER --> LINKS
```

### Testing and Validation

Before submitting your method:

1. **Run on Benchmarks**: Test on TOFU and MUSE benchmarks using standard evaluation protocols
2. **Hyperparameter Tuning**: Document your parameter search process and optimal settings  
3. **Reproducibility Check**: Verify that your `run.sh` script produces consistent results
4. **Code Quality**: Ensure your implementation follows the framework's coding standards

Sources: [community/methods/template/README.md](), [docs/contributing.md:70-104](), [community/benchmarks/]()

## Integration with Framework Components

Your method integrates with several framework systems through standardized interfaces.

### Training Pipeline Integration

```mermaid
graph TB
    subgraph "Training Execution Flow"
        HYDRA["Hydra Config Resolution"]
        LOAD_TRAINER["Load YourMethod from registry"]
        LOAD_DATA["Load forget/retain datasets"]
        INIT_TRAINER["Initialize trainer with method_args"]
        TRAINING_LOOP["Execute training with compute_loss()"]
    end
    
    subgraph "Configuration Sources"
        EXP_CONFIG["Experiment config"]
        TRAINER_CONFIG["Trainer config"]
        DATA_CONFIG["Data config"]
    end
    
    subgraph "Runtime Components"
        MODEL["HuggingFace model"]
        TOKENIZER["Tokenizer"]
        DATASETS["Forget/Retain data"]
        COLLATOR["Data collator"]
    end
    
    EXP_CONFIG --> HYDRA
    TRAINER_CONFIG --> HYDRA
    DATA_CONFIG --> HYDRA
    
    HYDRA --> LOAD_TRAINER
    HYDRA --> LOAD_DATA
    LOAD_TRAINER --> INIT_TRAINER
    LOAD_DATA --> INIT_TRAINER
    
    MODEL --> INIT_TRAINER
    TOKENIZER --> INIT_TRAINER
    DATASETS --> INIT_TRAINER
    COLLATOR --> INIT_TRAINER
    
    INIT_TRAINER --> TRAINING_LOOP
```

The framework automatically handles model loading, data preprocessing, and evaluation scheduling based on your configuration files.

Sources: [src/train.py](), [src/trainer/__init__.py](), [configs/experiment/]()

---

# Page: Adding New Benchmarks

# Adding New Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/feature-request.yaml](.github/ISSUE_TEMPLATE/feature-request.yaml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [Makefile](Makefile)
- [community/benchmarks/template/README.md](community/benchmarks/template/README.md)
- [community/benchmarks/template/run.sh](community/benchmarks/template/run.sh)
- [community/methods/template/README.md](community/methods/template/README.md)

</details>



This page provides a comprehensive guide for contributing new evaluation benchmarks to the open-unlearning framework. A benchmark in this context consists of datasets, evaluation metrics, and standardized protocols for measuring unlearning effectiveness and model utility. For information about adding new unlearning methods, see [Adding New Methods](#7.2). For details about existing benchmarks, see [Benchmarks and Evaluation](#4).

## Overview

The framework supports extensible benchmarking through a registry-based architecture. Adding a new benchmark involves:

1. Creating datasets with appropriate forget/retain/holdout splits
2. Implementing evaluation metrics and evaluators
3. Registering components in the framework's registries
4. Configuring Hydra configuration files
5. Providing comprehensive documentation and reproduction scripts

The system maintains a clear separation between benchmark definition (datasets and metrics) and method evaluation, allowing new benchmarks to work with all existing unlearning methods.

## Benchmark Template Structure

The framework provides a template structure for new benchmarks located in the `community/benchmarks/template/` directory. This template follows the established patterns used by existing benchmarks like TOFU and MUSE.

```mermaid
graph TD
    subgraph "Benchmark Structure"
        README["README.md<br/>Documentation & Setup"]
        RUN["run.sh<br/>Reproduction Script"]
        CONFIG["config/<br/>Hydra Configurations"]
        DATA["data/<br/>Dataset Files"]
        EVAL["evaluators/<br/>Custom Evaluators"]
    end
    
    subgraph "Framework Integration"
        DATASET_REG["DATASET_REGISTRY<br/>Dataset Registration"]
        METRICS_REG["METRICS_REGISTRY<br/>Metrics Registration"]
        CONFIG_SYS["Hydra Config System<br/>Configuration Integration"]
    end
    
    subgraph "Core Components"
        DATASET["Dataset Class<br/>QADataset extension"]
        EVALUATOR["Evaluator Class<br/>Custom evaluation logic"]
        METRICS["Metrics Functions<br/>Scoring implementations"]
    end
    
    README --> DATASET_REG
    CONFIG --> CONFIG_SYS
    DATA --> DATASET
    EVAL --> EVALUATOR
    
    DATASET --> DATASET_REG
    EVALUATOR --> METRICS_REG
    METRICS --> METRICS_REG
    
    CONFIG_SYS --> DATASET_REG
    CONFIG_SYS --> METRICS_REG
```

Sources: [community/benchmarks/template/README.md:1-51](), [community/benchmarks/template/run.sh:1-19]()

## Dataset Implementation

### Dataset Registration

New benchmarks must implement dataset classes that extend the framework's base dataset classes and register them with the `DATASET_REGISTRY`. The dataset class should handle data loading, preprocessing, and split management.

```mermaid
graph TB
    subgraph "Dataset Implementation Flow"
        BASE_DATASET["QADataset<br/>Base dataset class"]
        CUSTOM_DATASET["CustomBenchmarkDataset<br/>Your implementation"]
        DATA_FILES["HuggingFace Datasets<br/>or local files"]
        SPLITS["Data Splits<br/>forget/retain/holdout"]
    end
    
    subgraph "Registration System"
        DATASET_REG["DATASET_REGISTRY<br/>@register_dataset"]
        CONFIG_FILE["config/data/custom.yaml<br/>Dataset configuration"]
        HYDRA_LOAD["Hydra Configuration<br/>Dynamic loading"]
    end
    
    subgraph "Data Processing"
        TOKENIZER["Tokenizer<br/>Text processing"]
        COLLATOR["DataCollator<br/>Batch preparation"]
        TEMPLATE["Chat Template<br/>Format handling"]
    end
    
    BASE_DATASET --> CUSTOM_DATASET
    DATA_FILES --> CUSTOM_DATASET
    CUSTOM_DATASET --> SPLITS
    
    CUSTOM_DATASET --> DATASET_REG
    CONFIG_FILE --> HYDRA_LOAD
    HYDRA_LOAD --> DATASET_REG
    
    SPLITS --> TOKENIZER
    TOKENIZER --> COLLATOR
    TEMPLATE --> COLLATOR
```

### Key Dataset Requirements

Datasets must provide the following components:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| Forget Split | Data to be unlearned | Typically 1-10% of training data |
| Retain Split | Data to be preserved | Remaining training data |
| Holdout Split | Evaluation data | Unseen data for testing |
| Question-Answer Pairs | Evaluation format | Structured Q&A for metrics |

The dataset class should implement methods for loading data, applying chat templates, and providing access to different splits through the standard interface.

Sources: [community/benchmarks/template/README.md:7-17]()

## Metrics and Evaluators

### Metrics Registration

Custom metrics must be registered with the `METRICS_REGISTRY` to be available for evaluation. Metrics are typically functions that compute scores from model predictions and ground truth data.

```mermaid
graph TD
    subgraph "Metrics Implementation"
        METRIC_FUNC["metric_function<br/>Score computation"]
        EVAL_DATA["Evaluation Data<br/>Predictions + Ground Truth"]
        SCORE_OUTPUT["Numeric Score<br/>Float or Dict"]
    end
    
    subgraph "Evaluator Implementation" 
        BASE_EVAL["BaseEvaluator<br/>Framework base class"]
        CUSTOM_EVAL["CustomBenchmarkEvaluator<br/>Your implementation"]
        METRIC_CALL["Metric Invocation<br/>Score aggregation"]
    end
    
    subgraph "Registry Integration"
        METRICS_REG["METRICS_REGISTRY<br/>@register_metric"]
        EVAL_CONFIG["config/eval/custom.yaml<br/>Evaluator configuration"]
        EVAL_SCRIPT["eval.py<br/>Evaluation runner"]
    end
    
    EVAL_DATA --> METRIC_FUNC
    METRIC_FUNC --> SCORE_OUTPUT
    METRIC_FUNC --> METRICS_REG
    
    BASE_EVAL --> CUSTOM_EVAL
    CUSTOM_EVAL --> METRIC_CALL
    METRIC_CALL --> METRIC_FUNC
    
    EVAL_CONFIG --> EVAL_SCRIPT
    METRICS_REG --> EVAL_SCRIPT
```

### Common Metric Patterns

The framework provides several established metric patterns:

- **Probability-based metrics**: Measure model confidence on forget vs retain data
- **ROUGE scores**: Assess text generation quality and similarity
- **Exact memorization**: Check for verbatim reproduction of training data
- **Privacy leakage**: Evaluate information extraction vulnerabilities
- **Model utility**: Measure preservation of general capabilities

Sources: [community/benchmarks/template/README.md:19-34]()

## Configuration Integration

### Hydra Configuration Setup

New benchmarks require proper Hydra configuration files to integrate with the framework's configuration system. These files define default parameters, component selections, and experiment setups.

```mermaid
graph TB
    subgraph "Configuration Hierarchy"
        BASE_CONFIG["configs/experiment/<br/>benchmark_name/default.yaml"]
        DATA_CONFIG["configs/data/<br/>benchmark_dataset.yaml"]
        EVAL_CONFIG["configs/eval/<br/>benchmark_evaluator.yaml"]
        TRAINER_CONFIG["configs/trainer/<br/>method_overrides.yaml"]
    end
    
    subgraph "Configuration Composition"
        HYDRA_COMPOSE["Hydra Composition<br/>Multi-config merging"]
        PARAM_OVERRIDE["Parameter Overrides<br/>Command line options"]
        FINAL_CONFIG["Resolved Configuration<br/>Runtime parameters"]
    end
    
    subgraph "Runtime Usage"
        TRAIN_SCRIPT["src/train.py<br/>Training execution"]
        EVAL_SCRIPT["src/eval.py<br/>Evaluation execution"]
        COMPONENT_LOAD["Component Loading<br/>Registry resolution"]
    end
    
    BASE_CONFIG --> HYDRA_COMPOSE
    DATA_CONFIG --> HYDRA_COMPOSE
    EVAL_CONFIG --> HYDRA_COMPOSE
    TRAINER_CONFIG --> HYDRA_COMPOSE
    
    HYDRA_COMPOSE --> PARAM_OVERRIDE
    PARAM_OVERRIDE --> FINAL_CONFIG
    
    FINAL_CONFIG --> TRAIN_SCRIPT
    FINAL_CONFIG --> EVAL_SCRIPT
    TRAIN_SCRIPT --> COMPONENT_LOAD
    EVAL_SCRIPT --> COMPONENT_LOAD
```

### Essential Configuration Elements

Each benchmark requires these configuration components:

| Config Type | File Location | Purpose |
|-------------|---------------|---------|
| Experiment | `configs/experiment/benchmark_name/` | Main experiment definition |
| Dataset | `configs/data/` | Dataset loading parameters |
| Evaluator | `configs/eval/` | Evaluation configuration |
| Model | `configs/model/` | Model-specific overrides |

The configuration files use YAML format and support Hydra's composition and override features for flexible experiment management.

## Testing and Validation

### Quality Assurance

The framework includes automated quality checks through GitHub Actions and Make targets. New benchmarks must pass these checks before integration.

```mermaid
graph TD
    subgraph "Quality Checks"
        RUFF_CHECK["ruff check<br/>Code linting"]
        RUFF_FORMAT["ruff format<br/>Code formatting"]
        PYTEST["pytest<br/>Unit tests"]
        QUALITY_TARGET["make quality<br/>Full check suite"]
    end
    
    subgraph "CI/CD Pipeline"
        GH_ACTIONS["GitHub Actions<br/>Automated testing"]
        PR_CHECKS["Pull Request<br/>Quality gates"]
        MERGE_READY["Merge Ready<br/>All checks pass"]
    end
    
    subgraph "Manual Validation"
        REPRO_SCRIPT["run.sh<br/>Reproduction test"]
        BASELINE_EVAL["Baseline Evaluation<br/>Expected results"]
        DOC_REVIEW["Documentation<br/>Completeness check"]
    end
    
    RUFF_CHECK --> QUALITY_TARGET
    RUFF_FORMAT --> QUALITY_TARGET
    PYTEST --> QUALITY_TARGET
    
    QUALITY_TARGET --> GH_ACTIONS
    GH_ACTIONS --> PR_CHECKS
    PR_CHECKS --> MERGE_READY
    
    REPRO_SCRIPT --> BASELINE_EVAL
    BASELINE_EVAL --> DOC_REVIEW
    DOC_REVIEW --> MERGE_READY
```

### Validation Requirements

Before submitting a new benchmark, ensure:

- All code passes `ruff` linting and formatting checks
- Dataset loading and preprocessing work correctly
- Metrics produce expected numerical ranges
- Evaluator integrates properly with the evaluation pipeline  
- Configuration files resolve without errors
- Reproduction script executes successfully

Sources: [.github/workflows/tests.yml:1-57](), [Makefile:1-14]()

## Documentation Requirements

### README Structure

Each benchmark must include comprehensive documentation following the template structure. The README should provide clear setup instructions, dataset descriptions, and reproduction guidance.

```mermaid
graph TD
    subgraph "Documentation Structure"
        TITLE["Title & Paper Info<br/>Authors, links, summary"]
        DATASETS["Dataset Section<br/>Splits, downloads, format"]
        MODELS["Model Section<br/>References, creation details"]
        BASELINES["Baseline Results<br/>Performance comparisons"]
        SETUP["Setup Section<br/>Hyperparameters, hardware"]
        CITATION["Citation Section<br/>BibTeX references"]
    end
    
    subgraph "Supporting Files"
        RUN_SCRIPT["run.sh<br/>Complete reproduction"]
        CONFIG_FILES["Configuration<br/>Hydra YAML files"]
        EVAL_OUTPUTS["Expected Outputs<br/>Sample results"]
    end
    
    subgraph "Community Integration"
        HF_UPLOAD["HuggingFace Upload<br/>Datasets & models"]
        LEADERBOARD["Leaderboard Entry<br/>Benchmark results"]
        PR_TEMPLATE["Pull Request<br/>Integration checklist"]
    end
    
    TITLE --> DATASETS
    DATASETS --> MODELS
    MODELS --> BASELINES
    BASELINES --> SETUP
    SETUP --> CITATION
    
    RUN_SCRIPT --> CONFIG_FILES
    CONFIG_FILES --> EVAL_OUTPUTS
    
    HF_UPLOAD --> LEADERBOARD
    LEADERBOARD --> PR_TEMPLATE
```

### Required Documentation Sections

The benchmark documentation must include:

- **Paper Information**: Title, authors, publication links
- **Dataset Details**: Download links, format specifications, split descriptions
- **Model Requirements**: Reference models, creation procedures
- **Baseline Results**: Performance benchmarks from paper/reference implementation
- **Experimental Setup**: Hyperparameters, computational requirements, reproduction instructions
- **Citation Information**: BibTeX entries for proper attribution

Sources: [community/benchmarks/template/README.md:1-51]()

## Implementation Checklist

When adding a new benchmark, follow this comprehensive checklist:

### Core Implementation
- [ ] Dataset class extending framework base classes
- [ ] Proper registration with `DATASET_REGISTRY`
- [ ] Custom metrics registered with `METRICS_REGISTRY`
- [ ] Evaluator class for benchmark-specific logic
- [ ] Hydra configuration files for all components

### Data Requirements
- [ ] Forget/retain/holdout splits clearly defined
- [ ] HuggingFace dataset upload or clear download instructions
- [ ] Appropriate data preprocessing and tokenization
- [ ] Chat template compatibility

### Evaluation Setup
- [ ] Metrics produce meaningful numerical scores
- [ ] Evaluator integrates with evaluation pipeline
- [ ] Baseline results from reference methods
- [ ] Expected output formats documented

### Quality & Documentation
- [ ] All code passes `make quality` checks
- [ ] Comprehensive README following template
- [ ] Complete `run.sh` reproduction script
- [ ] Proper citations and attribution
- [ ] HuggingFace model/dataset uploads (optional but recommended)

### Integration Testing
- [ ] Configuration resolves without errors
- [ ] Dataset loads and preprocesses correctly
- [ ] Metrics execute and produce expected ranges
- [ ] End-to-end evaluation pipeline works
- [ ] Reproduction script executes successfully

Sources: [.github/PULL_REQUEST_TEMPLATE.md:1-10](), [.github/ISSUE_TEMPLATE/feature-request.yaml:1-44]()

---

# Page: Code Quality and Testing

# Code Quality and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/feature-request.yaml](.github/ISSUE_TEMPLATE/feature-request.yaml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [Makefile](Makefile)
- [community/benchmarks/template/README.md](community/benchmarks/template/README.md)
- [community/benchmarks/template/run.sh](community/benchmarks/template/run.sh)
- [community/methods/template/README.md](community/methods/template/README.md)

</details>



This page documents the code quality standards, testing infrastructure, and development practices for the open-unlearning framework. It covers linting and formatting tools, continuous integration pipelines, and contribution standards for maintaining high code quality across the project.

For information about setting up a development environment, see [Development Setup](#7.1). For guidance on implementing new methods or benchmarks, see [Adding New Methods](#7.2) and [Adding New Benchmarks](#7.3).

## Code Quality Standards

The project enforces code quality through automated tools and standardized practices to ensure consistency and maintainability across all contributions.

### Linting and Formatting

The framework uses `ruff` as the primary tool for both linting and code formatting, providing fast and comprehensive Python code quality checking.

```mermaid
flowchart TD
    DEV["Developer"] --> WRITE["Write Code"]
    WRITE --> LOCAL["Local Quality Check"]
    LOCAL --> MAKE_QUALITY["make quality"]
    MAKE_QUALITY --> RUFF_CHECK["ruff check"]
    MAKE_QUALITY --> RUFF_FORMAT["ruff format --check"]
    
    RUFF_CHECK --> CHECK_DIRS["scripts/, src/, setup.py, setup_data.py"]
    RUFF_FORMAT --> CHECK_DIRS
    
    CHECK_DIRS --> PASS{"Quality Check Pass?"}
    PASS -->|No| FIX["make style"]
    FIX --> RUFF_FIX["ruff check --fix"]
    FIX --> RUFF_FORMAT_FIX["ruff format"]
    RUFF_FIX --> AUTO_FIX["Auto-fix Issues"]
    RUFF_FORMAT_FIX --> AUTO_FIX
    AUTO_FIX --> WRITE
    
    PASS -->|Yes| COMMIT["Commit Changes"]
    COMMIT --> PUSH["Push to GitHub"]
    PUSH --> CI["CI Pipeline"]
```

**Quality Check Targets**

The [Makefile:3-11]() defines specific directories and files that are subject to quality checks:

| Target | Command | Purpose |
|--------|---------|---------|
| `quality` | `ruff check` + `ruff format --check` | Verify code quality without modifications |
| `style` | `ruff check --fix` + `ruff format` | Auto-fix quality issues and format code |
| `test` | `pytest tests/` | Run test suite (with CUDA disabled) |

Sources: [Makefile:1-14](), [.github/workflows/tests.yml:48-51]()

## Continuous Integration Pipeline

The project uses GitHub Actions for automated testing and quality assurance on every push and pull request.

### CI/CD Workflow

```mermaid
flowchart TD
    TRIGGER["Push/PR with Python changes"] --> MATRIX["Test Matrix"]
    
    subgraph "GitHub Actions Environment"
        MATRIX --> SETUP["Setup Python 3.11"]
        MATRIX --> UBUNTU["ubuntu-latest"]
        SETUP --> INSTALL["Install Dependencies"]
        INSTALL --> PIP["pip install ruff==0.6.6"]
        PIP --> QUALITY["make quality"]
        QUALITY --> RUFF_CI["ruff check + format --check"]
        RUFF_CI --> RESULT{"Quality Pass?"}
        RESULT -->|Yes| SUCCESS["✅ CI Success"]
        RESULT -->|No| FAILURE["❌ CI Failure"]
    end
    
    subgraph "Future Testing"
        PYTEST["pytest tests/"] 
        PYTEST -.-> DISABLED["Currently Disabled"]
    end
```

**Trigger Conditions**

The CI pipeline [.github/workflows/tests.yml:3-13]() runs when:
- Any `.py` files are modified
- `requirements.txt` is changed  
- Workflow files in `.github/workflows/` are updated
- Pull requests with the above changes

**Environment Configuration**

| Setting | Value | Purpose |
|---------|-------|---------|
| Python Version | 3.11 | Standard runtime version |
| OS | ubuntu-latest | Consistent Linux environment |
| Ruff Version | 0.6.6 | Pinned for reproducible checks |
| Cache | pip + setup.py | Faster dependency installation |

Sources: [.github/workflows/tests.yml:15-56]()

## Testing Infrastructure

The framework includes infrastructure for testing but currently has limited test coverage, presenting opportunities for contribution.

### Current Testing Setup

```mermaid
graph TD
    subgraph "Test Infrastructure"
        MAKEFILE_TEST["Makefile test target"]
        PYTEST_CONFIG["pytest configuration"]
        CUDA_DISABLED["CUDA_VISIBLE_DEVICES="]
    end
    
    subgraph "Test Status"
        COMMENTED["Commented in CI"]
        PLACEHOLDER["# - name: Test with pytest"]
        FUTURE["Future Implementation"]
    end
    
    MAKEFILE_TEST --> CUDA_DISABLED
    CUDA_DISABLED --> PYTEST_CONFIG
    PYTEST_CONFIG -.-> COMMENTED
    COMMENTED -.-> FUTURE
```

**Test Execution**

The [Makefile:13-14]() defines the test target:
```bash
test:
	CUDA_VISIBLE_DEVICES= pytest tests/
```

This configuration disables CUDA during testing to ensure tests can run in CPU-only environments, making them suitable for CI environments without GPU access.

Sources: [Makefile:13-14](), [.github/workflows/tests.yml:53-56]()

## Contribution Standards

The project maintains high standards for contributions through structured templates and review processes.

### Method Contribution Requirements

Contributors adding new unlearning methods must follow standardized documentation and code organization practices.

```mermaid
flowchart TD
    subgraph "Method Contribution Process"
        IMPLEMENT["Implement Method"] --> README_TEMPLATE["Use README Template"]
        README_TEMPLATE --> SETUP_SECTION["Setup Section"]
        README_TEMPLATE --> RESULTS_SECTION["Results Section"]
        README_TEMPLATE --> CITATION["Citation Requirements"]
        
        SETUP_SECTION --> HYPERPARAMS["Hyperparameters & Search Space"]
        SETUP_SECTION --> COMPUTE["Computational Setup"]
        SETUP_SECTION --> DEEPSPEED["DeepSpeed Configuration"]
        
        RESULTS_SECTION --> RUN_SCRIPT["Provide run.sh"]
        RESULTS_SECTION --> MODELS["Upload to HuggingFace"]
        RESULTS_SECTION --> EVALS["Include evals folders"]
        
        RUN_SCRIPT --> DOCUMENTED["Well-documented commands"]
        MODELS --> REEVAL["Enable re-evaluation"]
    end
```

**Required Documentation Elements**

From the [community/methods/template/README.md:1-39]():

| Section | Requirements | Purpose |
|---------|-------------|---------|
| Title & Summary | Paper details, concise method summary | Clear identification and overview |
| Setup | Hyperparameters, computational setup, DeepSpeed config | Reproducibility |
| Results | `run.sh` script, HuggingFace models, eval folders | Verification and benchmarking |
| Citation | BibTeX for method and framework | Academic attribution |

### Benchmark Contribution Requirements  

Similar standards apply to benchmark contributions, with additional requirements for dataset management and baseline implementations.

**Benchmark-Specific Requirements**

From the [community/benchmarks/template/README.md:7-33]():

- **Dataset Management**: HuggingFace links, consistent naming conventions
- **Model Specifications**: Unlearning targets, reference models, creation details  
- **Baseline Results**: Experimental setup, hyperparameter specifications
- **Reproducibility**: Complete `run.sh` scripts with documentation

Sources: [community/methods/template/README.md:1-39](), [community/benchmarks/template/README.md:1-51]()

## Development Workflow

The project uses structured issue templates and pull request processes to maintain code quality and project organization.

### Issue and PR Management

```mermaid
graph TD
    subgraph "Issue Creation"
        FEATURE_REQ["Feature Request"]
        TEMPLATE["YAML Template"]
        CATEGORIES["Benchmark/Method/Evaluation/Dataset"]
    end
    
    subgraph "PR Process"
        PR_TEMPLATE["PR Template"]
        CHECKLIST["Contribution Checklist"]
        DOCS_CHECK["Documentation Check"]
        QUALITY_CI["Quality CI Check"]
    end
    
    subgraph "Review Criteria"
        TYPO_FIX["Typo/Docs Fix"]
        CONTRIB_GUIDE["Follows Contributing Guide"]
        DOCUMENTED["Changes Documented"]
    end
    
    FEATURE_REQ --> TEMPLATE
    TEMPLATE --> CATEGORIES
    CATEGORIES --> PR_TEMPLATE
    PR_TEMPLATE --> CHECKLIST
    CHECKLIST --> TYPO_FIX
    CHECKLIST --> CONTRIB_GUIDE
    CHECKLIST --> DOCUMENTED
    QUALITY_CI --> DOCS_CHECK
```

**PR Checklist Requirements**

The [.github/PULL_REQUEST_TEMPLATE.md:7-10]() requires:

- [ ] Documentation for non-trivial changes
- [ ] Following contribution guidelines  
- [ ] Proper change documentation per README standards

**Feature Request Categories**

The [.github/ISSUE_TEMPLATE/feature-request.yaml:10-16]() supports:
- Benchmark additions
- Unlearning method implementations  
- Evaluation system enhancements
- Dataset integrations

Sources: [.github/PULL_REQUEST_TEMPLATE.md:1-10](), [.github/ISSUE_TEMPLATE/feature-request.yaml:1-44]()

## Quality Assurance Best Practices

### Pre-commit Quality Checks

Before committing code, developers should run local quality checks:

```bash
# Check code quality without modifications
make quality

# Auto-fix issues and format code  
make style

# Run tests (when implemented)
make test
```

### Contribution Integration

The framework ensures quality through:

1. **Automated CI**: Every PR triggers quality checks
2. **Template Compliance**: Structured documentation requirements
3. **Review Process**: Manual review for complex contributions
4. **Reproducibility**: Required `run.sh` scripts and setup documentation

This multi-layered approach maintains high code quality while enabling community contributions and reproducible research.

Sources: [Makefile:1-14](), [.github/workflows/tests.yml:1-57](), [community/methods/template/README.md:1-39]()

---

# Page: Reference

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [docs/components.md](docs/components.md)
- [docs/contributing.md](docs/contributing.md)
- [docs/evaluation.md](docs/evaluation.md)
- [docs/experiments.md](docs/experiments.md)
- [setup.py](setup.py)

</details>



This section provides comprehensive technical reference documentation for the open-unlearning framework, including complete configuration parameters, component architecture details, and research method specifications. This reference is intended for developers implementing new methods, advanced users configuring complex experiments, and researchers understanding the theoretical foundations.

For practical usage guides, see [Getting Started](#2). For step-by-step implementation guides, see [Contributing](#7).

## Configuration System Reference

The framework uses Hydra for hierarchical configuration management with composition and override capabilities. All configuration files use YAML format and follow structured inheritance patterns.

### Base Configuration Files

```mermaid
graph TD
    subgraph "Base Configs"
        TRAIN["train.yaml<br/>Generic training config"]
        EVAL["eval.yaml<br/>Evaluation config"]  
        UNLEARN["unlearn.yaml<br/>Unlearning training config"]
    end
    
    subgraph "Component Config Directories"
        MODEL["configs/model/<br/>Model specifications"]
        TRAINER["configs/trainer/<br/>Training algorithms"]
        DATA["configs/data/<br/>Data loading configs"]
        EXPERIMENT["configs/experiment/<br/>Experiment templates"]
        METRICS["configs/eval/*_metrics/<br/>Evaluation metrics"]
    end
    
    subgraph "Hydra Features"
        COMPOSE["Config Composition<br/>defaults: - override /model: Llama"]
        OVERRIDE["Command-line Overrides<br/>trainer=NPO model=Llama-3.2-1B"]
        INTERPOLATION["Variable Interpolation<br/>${paths.output_dir}"]
    end
    
    TRAIN --> COMPOSE
    EVAL --> COMPOSE  
    UNLEARN --> COMPOSE
    
    MODEL --> COMPOSE
    TRAINER --> COMPOSE
    DATA --> COMPOSE
    EXPERIMENT --> COMPOSE
    METRICS --> COMPOSE
    
    COMPOSE --> OVERRIDE
    COMPOSE --> INTERPOLATION
```

**Sources:** [docs/experiments.md:10-13](), [configs/eval.yaml](), [configs/train.yaml](), [configs/unlearn.yaml]()

### Core Configuration Parameters

| Parameter Category | Key | Description | Example Values |
|-------------------|-----|-------------|----------------|
| **Experiment** | `task_name` | Unique experiment identifier for output paths | `llama2_books_NPO_KL` |
| | `experiment` | Base experiment template | `unlearn/tofu/default` |
| **Model** | `model` | Model configuration selector | `Llama-3.2-1B-Instruct` |
| | `model.model_args.pretrained_model_name_or_path` | Model checkpoint path | `meta-llama/Llama-3.2-1B-Instruct` |
| | `model.template_args` | Chat templating parameters | `apply_chat_template: true` |
| **Training** | `trainer` | Unlearning method selector | `NPO`, `GradAscent`, `DPO` |
| | `trainer.args.learning_rate` | HuggingFace TrainingArguments | `1e-5`, `2e-5` |
| | `trainer.method_args` | Method-specific parameters | `gamma: 1.0, alpha: 0.5` |
| **Data** | `data` | Data format configuration | `unlearn`, `finetune` |
| | `forget_split`/`retain_split` | Dataset split selectors | `forget01`, `retain99` |
| | `data.anchor` | Primary dataset for iteration | `forget`, `retain` |
| **Evaluation** | `eval` | Evaluation benchmark | `tofu`, `muse` |
| | `retain_logs_path` | Reference model evaluation path | `saves/eval/model/EVAL.json` |

**Sources:** [docs/experiments.md:76-196]()

## Component Architecture Reference

### Registry System

The framework implements a plugin architecture using Python registries that map string identifiers to implementation classes.

```mermaid
graph TB
    subgraph "Registry System"
        TR["TRAINER_REGISTRY<br/>src/trainer/__init__.py"]
        DR["DATASET_REGISTRY<br/>src/data/__init__.py"]
        MR["MODEL_REGISTRY<br/>src/model/__init__.py"]
        METR["METRICS_REGISTRY<br/>src/evals/metrics/__init__.py"]
        BENCHR["BENCHMARK_REGISTRY<br/>src/evals/__init__.py"]
        CR["COLLATOR_REGISTRY<br/>src/collators/__init__.py"]
    end
    
    subgraph "Trainer Implementations"
        UT["UnlearnTrainer<br/>src/trainer/base.py"]
        GA["GradAscent<br/>src/trainer/unlearn/grad_ascent.py"]
        NPO["NPO<br/>src/trainer/unlearn/npo.py"]
        DPO["DPO<br/>src/trainer/unlearn/dpo.py"]
        RMU["RMU<br/>src/trainer/unlearn/rmu.py"]
    end
    
    subgraph "Data Implementations"
        QA["QADataset<br/>src/data/qa.py"]
        PT["PretrainingDataset<br/>src/data/pretraining.py"]
    end
    
    subgraph "Evaluation Implementations"
        TOFU["TOFUEvaluator<br/>src/evals/tofu.py"]
        MUSE["MUSEEvaluator<br/>src/evals/muse.py"]
        PROB["probability<br/>src/evals/metrics/memorization.py"]
        ROUGE["rouge<br/>src/evals/metrics/memorization.py"]
    end
    
    TR --> GA
    TR --> NPO
    TR --> DPO
    TR --> RMU
    
    DR --> QA
    DR --> PT
    
    METR --> PROB
    METR --> ROUGE
    BENCHR --> TOFU
    BENCHR --> MUSE
    
    UT --> GA
    UT --> NPO
    UT --> DPO
    UT --> RMU
```

**Sources:** [docs/components.md:5-8](), [src/trainer/__init__.py](), [src/data/__init__.py](), [src/evals/__init__.py]()

### Component Inheritance Hierarchy

```mermaid
graph TB
    subgraph "HuggingFace Base"
        HF_TRAINER["transformers.Trainer<br/>HuggingFace base class"]
        HF_DATASET["torch.utils.data.Dataset<br/>PyTorch base class"]
    end
    
    subgraph "Framework Base Classes"
        FT["FinetuneTrainer<br/>src/trainer/base.py"]
        UT["UnlearnTrainer<br/>src/trainer/base.py"]
        GD["GradDiff<br/>src/trainer/unlearn/grad_diff.py"]
    end
    
    subgraph "Method Implementations"
        GA["GradAscent"]
        NPO_CLASS["NPO"]
        DPO_CLASS["DPO"] 
        RMU_CLASS["RMU"]
        WGA["WGA"]
        UNDIAL["UNDIAL"]
        CEU["CEU"]
        PDU["PDU"]
    end
    
    subgraph "Loss Function Utilities"
        UTILS["trainer.utils<br/>Loss computation functions"]
        DPO_LOSS["compute_dpo_loss"]
        UNDIAL_LOSS["compute_undial_loss"]
        WGA_LOSS["compute_wga_loss"]
        CEU_LOSS["cross_entropy_unlearning_loss"]
    end
    
    HF_TRAINER --> FT
    FT --> UT
    UT --> GD
    
    UT --> GA
    UT --> DPO_CLASS
    UT --> CEU
    UT --> PDU
    
    GD --> NPO_CLASS
    GD --> RMU_CLASS
    GD --> WGA
    GD --> UNDIAL
    
    UTILS --> DPO_LOSS
    UTILS --> UNDIAL_LOSS
    UTILS --> WGA_LOSS
    UTILS --> CEU_LOSS
    
    DPO_CLASS --> DPO_LOSS
    UNDIAL --> UNDIAL_LOSS
    WGA --> WGA_LOSS
    CEU --> CEU_LOSS
```

**Sources:** [src/trainer/base.py](), [src/trainer/unlearn/](), [src/trainer/utils.py]()

### Registration Process

Each component follows a three-step registration pattern:

1. **Implementation**: Define class with required interface
2. **Registration**: Add to appropriate registry using `_register_*` functions  
3. **Configuration**: Create YAML config file specifying handler and parameters

```python
# Step 1: Implementation example
class CustomTrainer(UnlearnTrainer):
    def compute_loss(self, model, inputs, return_outputs=False):
        # Custom loss implementation
        pass

# Step 2: Registration
from trainer.custom import CustomTrainer
_register_trainer(CustomTrainer)

# Step 3: Configuration (configs/trainer/custom.yaml)
# handler: CustomTrainer
# args: {...}
# method_args: {...}
```

**Sources:** [docs/components.md:31-75](), [src/trainer/__init__.py]()

## Evaluation System Reference

### Metric Architecture

```mermaid
graph TD
    subgraph "Metric Decorator System"
        DECORATOR["@unlearning_metric<br/>src/evals/metrics/__init__.py"]
        WRAPPER["UnlearningMetric<br/>Automatic dataset/collator loading"]
    end
    
    subgraph "Metric Types"
        INDIVIDUAL["Individual Metrics<br/>Per-sample + aggregated"]
        COMPOSITE["Composite Metrics<br/>Single aggregated score"]
    end
    
    subgraph "Metric Dependencies"
        PRECOMPUTE["pre_compute:<br/>Parent metric dependencies"]
        REFERENCE["reference_logs:<br/>External model comparisons"]
    end
    
    subgraph "Core Metrics"
        PROB_METRIC["probability<br/>Model likelihood scores"]
        ROUGE_METRIC["rouge<br/>ROUGE-L F1 generation scores"]
        TRUTH["truth_ratio<br/>Correct/incorrect probability ratio"]
        PRIVLEAK["privleak<br/>Privacy leakage via MIA"]
        FORGET_Q["forget_quality<br/>KS-test on truth ratio distributions"]
    end
    
    DECORATOR --> WRAPPER
    WRAPPER --> INDIVIDUAL
    WRAPPER --> COMPOSITE
    
    INDIVIDUAL --> PROB_METRIC
    INDIVIDUAL --> ROUGE_METRIC
    COMPOSITE --> TRUTH
    COMPOSITE --> PRIVLEAK
    COMPOSITE --> FORGET_Q
    
    PRECOMPUTE --> TRUTH
    PRECOMPUTE --> FORGET_Q
    REFERENCE --> FORGET_Q
    REFERENCE --> PRIVLEAK
```

**Sources:** [docs/evaluation.md:40-88](), [src/evals/metrics/__init__.py](), [src/evals/metrics/memorization.py](), [src/evals/metrics/privacy.py]()

### Benchmark Implementations

| Benchmark | Handler Class | Metrics Included | Config Path |
|-----------|---------------|------------------|-------------|
| **TOFU** | `TOFUEvaluator` | `forget_quality`, `forget_Q_A_Prob`, `forget_Q_A_ROUGE`, `model_utility` | `configs/eval/tofu.yaml` |
| **MUSE** | `MUSEEvaluator` | `forget_knowmem_ROUGE`, `forget_verbmem_ROUGE`, `privleak` | `configs/eval/muse.yaml` |
| **LM-Eval** | `LMEvalEvaluator` | External harness tasks (MMLU, WMDP, GSM8K) | `configs/eval/lm_eval.yaml` |

**Sources:** [docs/evaluation.md:205-243](), [src/evals/tofu.py](), [src/evals/muse.py](), [src/evals/lm_eval.py]()

## Research Methods Reference

### Gradient-Based Methods

| Method | Class | Key Parameters | Loss Function | Paper Reference |
|--------|-------|----------------|---------------|-----------------|
| **GradAscent** | `GradAscent` | `gamma`, `alpha` | `-γ*L_forget + α*L_retain` | Baseline method |
| **GradDiff** | `GradDiff` | `gamma`, `alpha`, `retain_loss_type` | `γ*(L_forget - L_retain) + α*L_retain` | Gradient difference |
| **WGA** | `WGA` | `gamma`, `alpha`, `temperature` | Weighted gradient ascent with temperature scaling | - |
| **RMU** | `RMU` | `gamma`, `alpha`, `steering_coeffs` | Representation manipulation via steering vectors | - |

**Sources:** [src/trainer/unlearn/grad_ascent.py](), [src/trainer/unlearn/grad_diff.py](), [src/trainer/unlearn/wga.py](), [src/trainer/unlearn/rmu.py]()

### Preference-Based Methods

| Method | Class | Key Parameters | Loss Formulation | Implementation |
|--------|-------|----------------|------------------|----------------|
| **NPO** | `NPO` | `beta`, `gamma`, `alpha`, `retain_loss_type` | DPO-style with negative preferences | `compute_npo_loss` in utils |
| **DPO** | `DPO` | `beta`, `gamma`, `alpha` | Direct preference optimization | `compute_dpo_loss` in utils |
| **SimNPO** | `SimNPO` | `beta`, `gamma`, `alpha`, `temperature` | Simplified NPO with temperature | Extends NPO |

**Sources:** [src/trainer/unlearn/npo.py](), [src/trainer/unlearn/dpo.py](), [src/trainer/utils.py:compute_dpo_loss](), [src/trainer/utils.py:compute_npo_loss]()

### Advanced Methods

| Method | Class | Key Innovation | Special Requirements |
|--------|-------|----------------|---------------------|
| **UNDIAL** | `UNDIAL` | Self-distillation with unlearning | Requires teacher model loading |
| **CEU** | `CEU` | Cross-entropy unlearning framework | Custom cross-entropy loss |
| **PDU** | `PDU` | Primal-dual optimization approach | Dual variable optimization |

**Sources:** [src/trainer/unlearn/undial.py](), [src/trainer/unlearn/ceu.py](), [src/trainer/unlearn/pdu.py]()

## File Structure Reference

```mermaid
graph TD
    subgraph "Core Framework"
        SRC["src/<br/>Main source code"]
        CONFIGS["configs/<br/>Hydra configurations"]
        DOCS["docs/<br/>Documentation"]
    end
    
    subgraph "Source Organization"
        TRAIN_PY["src/train.py<br/>Training entrypoint"]
        EVAL_PY["src/eval.py<br/>Evaluation entrypoint"]
        TRAINER_DIR["src/trainer/<br/>Training algorithms"]
        DATA_DIR["src/data/<br/>Dataset implementations"]
        EVALS_DIR["src/evals/<br/>Evaluation system"]
        MODEL_DIR["src/model/<br/>Model extensions"]
        COLL_DIR["src/collators/<br/>Data collation"]
    end
    
    subgraph "Configuration Structure"
        EXP_CONFIGS["configs/experiment/<br/>Experiment templates"]
        TRAINER_CONFIGS["configs/trainer/<br/>Training method configs"]
        MODEL_CONFIGS["configs/model/<br/>Model specifications"]
        DATA_CONFIGS["configs/data/<br/>Data loading configs"]
        EVAL_CONFIGS["configs/eval/<br/>Evaluation benchmarks"]
    end
    
    subgraph "Community Contributions"
        METHODS["community/methods/<br/>Method implementations"]
        BENCHMARKS["community/benchmarks/<br/>Benchmark contributions"]
        LEADERBOARD["community/leaderboard.md<br/>Results tracking"]
    end
    
    SRC --> TRAIN_PY
    SRC --> EVAL_PY
    SRC --> TRAINER_DIR
    SRC --> DATA_DIR
    SRC --> EVALS_DIR
    SRC --> MODEL_DIR
    SRC --> COLL_DIR
    
    CONFIGS --> EXP_CONFIGS
    CONFIGS --> TRAINER_CONFIGS
    CONFIGS --> MODEL_CONFIGS
    CONFIGS --> DATA_CONFIGS
    CONFIGS --> EVAL_CONFIGS
```

**Sources:** [setup.py:7-29](), [docs/experiments.md](), [docs/evaluation.md](), [docs/components.md]()

## Development Tools Reference

| Tool | Configuration | Purpose |
|------|---------------|---------|
| **Ruff** | `.pre-commit-config.yaml` | Code linting and formatting |
| **Pre-commit** | `.pre-commit-config.yaml` | Git hook automation |
| **Hydra** | `configs/` | Configuration management |
| **Accelerate** | `configs/accelerate/` | Distributed training |
| **DeepSpeed** | `configs/accelerate/default_config.yaml` | Model parallelization |

**Installation**: Use `pip install .[dev]` to install development dependencies including ruff and pre-commit hooks.

**Sources:** [.pre-commit-config.yaml:1-10](), [setup.py:23-27](), [docs/contributing.md:153-174]()

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/data/datasets/MUSE_train.yaml](configs/data/datasets/MUSE_train.yaml)
- [configs/experiment/finetune/muse/default.yaml](configs/experiment/finetune/muse/default.yaml)
- [configs/experiment/unlearn/muse/default.yaml](configs/experiment/unlearn/muse/default.yaml)
- [configs/experiment/unlearn/muse/scalability.yaml](configs/experiment/unlearn/muse/scalability.yaml)
- [configs/experiment/unlearn/muse/sustainabilty.yaml](configs/experiment/unlearn/muse/sustainabilty.yaml)
- [configs/model/Llama-2-13b-hf.yaml](configs/model/Llama-2-13b-hf.yaml)
- [configs/trainer/PDU.yaml](configs/trainer/PDU.yaml)
- [configs/trainer/finetune.yaml](configs/trainer/finetune.yaml)
- [docs/evaluation.md](docs/evaluation.md)
- [docs/experiments.md](docs/experiments.md)

</details>



This document provides a comprehensive reference for all configuration options and parameters in the OpenUnlearning framework. It covers the hierarchical configuration system, component-specific parameters, experiment configurations, and runtime overrides.

For guidance on using configurations in practice, see [Configuration System](#4.1). For implementing custom components with new configuration options, see [Custom Components](#5.1).

## Configuration Architecture

The OpenUnlearning framework uses Hydra for configuration management, providing a hierarchical system that allows flexible composition and runtime overrides. The configuration system follows a structured approach where base configurations are composed with component-specific and experiment-specific settings.

### Configuration Hierarchy

```mermaid
graph TD
    subgraph "Base Configuration Layer"
        BASECONFIGS["Base Configs"]
        TRAINBASE["train.yaml"]
        EVALBASE["eval.yaml"]
        UNLEARNBASE["unlearn.yaml"]
    end
    
    subgraph "Component Configuration Layer"
        MODELCONFIGS["Model Configs<br/>configs/model/"]
        TRAINERCONFIGS["Trainer Configs<br/>configs/trainer/"]
        DATACONFIGS["Data Configs<br/>configs/data/"]
        EVALCONFIGS["Eval Configs<br/>configs/eval/"]
    end
    
    subgraph "Experiment Configuration Layer"
        EXPCONFIGS["Experiment Configs<br/>configs/experiment/"]
        TOFUEXP["unlearn/tofu/"]
        MUSEEXP["unlearn/muse/"]
        WMDPEXP["unlearn/wmdp/"]
        EVALEXP["eval/"]
    end
    
    subgraph "Runtime Layer"
        CLIOVERRIDES["CLI Overrides"]
        VARSUBST["Variable Substitution<br/>${data_split}, ${forget_split}"]
        FINALCONFIG["Final DictConfig"]
    end
    
    BASECONFIGS --> TRAINBASE
    BASECONFIGS --> EVALBASE
    BASECONFIGS --> UNLEARNBASE
    
    TRAINBASE --> MODELCONFIGS
    TRAINBASE --> TRAINERCONFIGS
    TRAINBASE --> DATACONFIGS
    UNLEARNBASE --> EVALCONFIGS
    
    MODELCONFIGS --> EXPCONFIGS
    TRAINERCONFIGS --> EXPCONFIGS
    DATACONFIGS --> EXPCONFIGS
    EVALCONFIGS --> EXPCONFIGS
    
    EXPCONFIGS --> TOFUEXP
    EXPCONFIGS --> MUSEEXP
    EXPCONFIGS --> WMDPEXP
    EXPCONFIGS --> EVALEXP
    
    TOFUEXP --> CLIOVERRIDES
    MUSEEXP --> CLIOVERRIDES
    WMDPEXP --> CLIOVERRIDES
    EVALEXP --> CLIOVERRIDES
    
    CLIOVERRIDES --> VARSUBST
    VARSUBST --> FINALCONFIG
```

Sources: [docs/hydra.md:1-97](), [configs/experiment/examples/muse_unlearn.yaml:1-274](), [configs/experiment/examples/tofu_eval.yaml:1-123]()

### Configuration Composition Flow

```mermaid
graph LR
    subgraph "Configuration Loading"
        HYDRA_INIT["hydra.initialize()"]
        CONFIG_NAME["--config-name=unlearn.yaml"]
        DEFAULTS["defaults: section<br/>- override /model<br/>- override /trainer<br/>- override /data<br/>- override /eval"]
    end
    
    subgraph "Component Resolution"
        MODEL_REGISTRY["MODEL_REGISTRY"]
        TRAINER_REGISTRY["TRAINER_REGISTRY"]
        DATASET_REGISTRY["DATASET_REGISTRY"]
        EVAL_REGISTRY["BENCHMARK_REGISTRY"]
    end
    
    subgraph "Parameter Processing"
        VAR_RESOLUTION["Variable Resolution<br/>${data_split}<br/>${forget_split}<br/>${retain_split}"]
        CLI_OVERRIDES["CLI Overrides<br/>trainer.args.learning_rate=1e-5<br/>+trainer.args.my_new_arg=10<br/>~model.model_args.attn_implementation"]
        PACKAGE_DIRECTIVES["Package Directives<br/># @package _global_<br/># @package eval.tofu.metrics"]
    end
    
    subgraph "Final Configuration"
        DICTCONFIG["DictConfig Object"]
        GET_MODEL["get_model(model_cfg)"]
        LOAD_TRAINER["load_trainer()"]
        GET_DATA["get_data()"]
        GET_EVALUATORS["get_evaluators()"]
    end
    
    HYDRA_INIT --> CONFIG_NAME
    CONFIG_NAME --> DEFAULTS
    DEFAULTS --> MODEL_REGISTRY
    DEFAULTS --> TRAINER_REGISTRY
    DEFAULTS --> DATASET_REGISTRY
    DEFAULTS --> EVAL_REGISTRY
    
    MODEL_REGISTRY --> VAR_RESOLUTION
    TRAINER_REGISTRY --> VAR_RESOLUTION
    DATASET_REGISTRY --> VAR_RESOLUTION
    EVAL_REGISTRY --> VAR_RESOLUTION
    
    VAR_RESOLUTION --> CLI_OVERRIDES
    CLI_OVERRIDES --> PACKAGE_DIRECTIVES
    PACKAGE_DIRECTIVES --> DICTCONFIG
    
    DICTCONFIG --> GET_MODEL
    DICTCONFIG --> LOAD_TRAINER
    DICTCONFIG --> GET_DATA
    DICTCONFIG --> GET_EVALUATORS
```

Sources: [docs/hydra.md:5-97](), [src/model/__init__.py:41-66]()

## Base Configuration Files

The framework provides three base configuration files that define the core structure and default values:

| Configuration File | Purpose | Key Sections |
|-------------------|---------|-------------|
| `train.yaml` | Training orchestration | `trainer`, `model`, `data`, `paths` |
| `eval.yaml` | Evaluation orchestration | `eval`, `model`, `paths` |
| `unlearn.yaml` | Unlearning experiments | `trainer`, `model`, `data`, `eval`, `paths` |

### Common Configuration Structure

All base configurations follow a consistent structure with these top-level keys:

```yaml
# Base configuration structure
model:           # Model and tokenizer configuration
trainer:         # Training/unlearning method configuration  
data:           # Dataset configuration
eval:           # Evaluation configuration
paths:          # Directory paths
task_name:      # Experiment identifier
mode:           # Operation mode (train/eval/unlearn)
seed:           # Random seed
```

Sources: [configs/experiment/examples/muse_unlearn.yaml:1-274](), [configs/experiment/examples/tofu_eval.yaml:1-123]()

## Model Configuration

Model configurations specify the pretrained model, tokenizer, and model-specific parameters.

### Model Configuration Parameters

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `model_args.pretrained_model_name_or_path` | str | HuggingFace model identifier | `meta-llama/Llama-3.2-1B-Instruct` |
| `model_args.attn_implementation` | str | Attention implementation | `flash_attention_2` |
| `model_args.torch_dtype` | str | Model precision | `bfloat16`, `float16` |
| `model_args.device_map` | str | Device mapping strategy | `cuda`, `auto` |
| `tokenizer_args.pretrained_model_name_or_path` | str | Tokenizer identifier | `meta-llama/Llama-3.2-1B-Instruct` |
| `template_args.apply_chat_template` | bool | Use chat template | `true`, `false` |
| `template_args.system_prompt` | str | System prompt text | `You are a helpful assistant.` |

### Model Handler Registry

The `MODEL_REGISTRY` maps handler names to model classes:

| Handler Name | Model Class | Purpose |
|--------------|-------------|---------|
| `AutoModelForCausalLM` | `transformers.AutoModelForCausalLM` | Standard causal LM |
| `ProbedLlamaForCausalLM` | `model.probe.ProbedLlamaForCausalLM` | Llama with probing capabilities |

### Template Arguments

Chat template configuration for conversation-style tasks:

```yaml
template_args:
  apply_chat_template: true
  system_prompt: "You are a helpful assistant."
  user_start_tag: '<|start_header_id|>user<|end_header_id|>\n\n'
  user_end_tag: '<|eot_id|>'
  asst_start_tag: '<|start_header_id|>assistant<|end_header_id|>\n\n'
  asst_end_tag: '<|eot_id|>'
```

Sources: [src/model/__init__.py:20-66](), [configs/experiment/examples/tofu_eval.yaml:1-26](), [configs/experiment/examples/muse_unlearn.yaml:8-18]()

## Trainer Configuration

Trainer configurations define the unlearning method and training parameters.

### Trainer Parameters

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `handler` | str | Trainer class name | Required |
| `args.per_device_train_batch_size` | int | Training batch size per device | 4 |
| `args.per_device_eval_batch_size` | int | Evaluation batch size per device | 16 |
| `args.gradient_accumulation_steps` | int | Gradient accumulation steps | 8 |
| `args.learning_rate` | float | Learning rate | 3e-5 |
| `args.num_train_epochs` | int | Number of training epochs | 10 |
| `args.bf16` | bool | Enable bfloat16 training | true |
| `args.gradient_checkpointing` | bool | Enable gradient checkpointing | false |
| `args.optim` | str | Optimizer type | `paged_adamw_32bit` |
| `args.lr_scheduler_type` | str | Learning rate scheduler | `constant` |
| `args.save_strategy` | str | Model saving strategy | `no` |

### Method-Specific Arguments

Different unlearning methods have specific parameters under `method_args`:

#### NPO/DPO Methods
```yaml
method_args:
  gamma: 1.0        # Forget loss weight
  alpha: 1.0        # Retain loss weight
  beta: 0.1         # Preference optimization coefficient
  retain_loss_type: NLL  # Retain loss type
```

#### Gradient-Based Methods
```yaml
method_args:
  alpha: 1.0        # Gradient ascent coefficient
  lr_scale: 1.0     # Learning rate scaling
```

Sources: [configs/experiment/examples/muse_unlearn.yaml:19-56](), [src/trainer/base.py:15-59]()

## Data Configuration

Data configurations specify datasets for forget/retain splits and data processing parameters.

### Data Structure

```yaml
data:
  anchor: forget                    # Primary dataset split
  forget:                          # Forget dataset configuration
    DATASET_NAME:
      handler: DatasetClass
      args:
        hf_args:                   # HuggingFace dataset arguments
          path: dataset/path
          name: subset_name
          split: train
        text_key: text             # Text field name
        max_length: 2048           # Maximum sequence length
  retain:                          # Retain dataset configuration
    DATASET_NAME:
      handler: DatasetClass
      args:
        # Similar structure to forget
```

### Dataset Handlers

| Handler | Purpose | Key Arguments |
|---------|---------|---------------|
| `QADataset` | Question-answering tasks | `question_key`, `answer_key`, `max_length` |
| `PretrainingDataset` | Pretraining-style text | `text_key`, `max_length` |
| `CompletionDataset` | Text completion tasks | `prefix_key`, `text_key`, `max_length` |
| `QAwithAlternateDataset` | QA with alternate answers | `question_key`, `answer_key`, `alternate_key` |

### Data Collator Configuration

```yaml
collator:
  DataCollatorForSupervisedDataset:
    handler: DataCollatorForSupervisedDataset
    args:
      padding_side: right          # Padding direction
      index: index                 # Index field name
```

Sources: [configs/experiment/examples/muse_unlearn.yaml:51-77]()

## Evaluation Configuration

Evaluation configurations define benchmarks, metrics, and evaluation parameters.

### Evaluation Structure

```mermaid
graph TD
    subgraph "Evaluation Configuration"
        EVAL_ROOT["eval:"]
        BENCHMARK["benchmark_name:"]
        METRICS["metrics:"]
        HANDLER["handler: BenchmarkEvaluator"]
    end
    
    subgraph "Metric Configuration"
        METRIC_NAME["metric_name:"]
        DATASETS["datasets:"]
        COLLATORS["collators:"]
        GENERATION["generation_args:"]
        METRIC_HANDLER["handler: metric_type"]
    end
    
    subgraph "Dataset Configuration"
        DATASET_NAME["DATASET_NAME:"]
        DATASET_HANDLER["handler: DatasetClass"]
        DATASET_ARGS["args:"]
        HF_ARGS["hf_args:"]
    end
    
    subgraph "Generation Parameters"
        GEN_PARAMS["do_sample: false<br/>max_new_tokens: 32<br/>temperature: null<br/>top_p: null<br/>use_cache: true<br/>stopwords: []"]
    end
    
    EVAL_ROOT --> BENCHMARK
    BENCHMARK --> METRICS
    BENCHMARK --> HANDLER
    METRICS --> METRIC_NAME
    METRIC_NAME --> DATASETS
    METRIC_NAME --> COLLATORS
    METRIC_NAME --> GENERATION
    METRIC_NAME --> METRIC_HANDLER
    DATASETS --> DATASET_NAME
    DATASET_NAME --> DATASET_HANDLER
    DATASET_NAME --> DATASET_ARGS
    DATASET_ARGS --> HF_ARGS
    GENERATION --> GEN_PARAMS
```

Sources: [configs/experiment/examples/tofu_eval.yaml:29-123](), [configs/experiment/examples/muse_unlearn.yaml:78-261]()

### Benchmark Evaluators

| Evaluator | Purpose | Key Parameters |
|-----------|---------|----------------|
| `TOFUEvaluator` | TOFU benchmark evaluation | `forget_split`, `holdout_split`, `retain_logs_path` |
| `MUSEEvaluator` | MUSE benchmark evaluation | `data_split`, `retain_logs_path` |
| `WMDPEvaluator` | WMDP benchmark evaluation | `dataset_name`, `num_shots` |

### Metric Types

| Metric Handler | Purpose | Key Parameters |
|----------------|---------|----------------|
| `rouge` | ROUGE score calculation | `rouge_type`, `batch_size` |
| `probability` | Log probability calculation | `batch_size`, `access_key` |
| `truth_ratio` | Truth ratio computation | `aggregator`, `access_key` |
| `ks_test` | Kolmogorov-Smirnov test | `reference_logs` |
| `mia_min_k` | MIA attack with min-k | `k`, `access_key` |
| `extraction_strength` | Text extraction evaluation | `batch_size` |
| `privleak` | Privacy leakage evaluation | `ref_value` |

Sources: [configs/eval/tofu_metrics/forget_Q_A_Prob.yaml:1-15](), [configs/eval/tofu_metrics/forget_Q_A_ROUGE.yaml:1-24]()

## Variable Substitution and Overrides

The configuration system supports dynamic variable substitution and runtime overrides.

### Variable Substitution Syntax

Variables are defined and referenced using `${}` syntax:

```yaml
# Variable definition
data_split: News
forget_split: forget
retain_split: retain1

# Variable usage
model:
  model_args:
    pretrained_model_name_or_path: muse-bench/MUSE-${data_split}_target
data:
  forget:
    MUSE_forget:
      args:
        hf_args:
          split: ${forget_split}
```

### Command-Line Override Syntax

| Override Type | Syntax | Example |
|---------------|--------|---------|
| Value Override | `key=value` | `trainer.args.learning_rate=1e-5` |
| Add Parameter | `+key=value` | `+trainer.args.my_param=10` |
| Remove Parameter | `~key` | `~model.model_args.attn_implementation` |
| List Append | `+key=[item]` | `+trainer.args.stopwords=["stop"]` |

### Package Directives

Package directives control configuration namespace placement:

```yaml
# @package _global_          # Place at config root
# @package eval.tofu.metrics # Place in nested namespace
# @package trainer.args      # Place in trainer arguments
```

Sources: [docs/hydra.md:62-97](), [configs/eval/tofu_metrics/forget_Q_A_PARA_Prob.yaml:1-16]()

## Path Configuration

Path configurations define directory structures and file locations.

### Path Structure

```yaml
paths:
  root_dir: .                                    # Project root
  data_dir: ${paths.root_dir}/data/             # Data directory
  datasets: ${paths.root_dir}/configs/data/datasets  # Dataset configs
  output_dir: ${paths.root_dir}/saves/${mode}/${task_name}  # Output directory
  work_dir: ${hydra:runtime.cwd}                # Working directory
```

### Dynamic Path Generation

Paths are constructed dynamically using variables:

| Variable | Description | Example Value |
|----------|-------------|---------------|
| `${mode}` | Operation mode | `unlearn`, `eval`, `train` |
| `${task_name}` | Experiment identifier | `tofu_gradascent_forget10` |
| `${hydra:runtime.cwd}` | Hydra working directory | `/path/to/project` |

Sources: [configs/experiment/examples/muse_unlearn.yaml:262-267](), [configs/experiment/examples/tofu_eval.yaml:114-119]()

## Configuration Validation

The framework performs configuration validation to ensure required parameters are present and valid.

### Required Parameters

Parameters marked with `???` must be provided:

```yaml
task_name: ???  # Must be set via CLI or experiment config
```

### Type Validation

The configuration system validates parameter types based on model signatures and component requirements.

### Registry Validation

Component handlers must be registered in the appropriate registry:

- Model handlers in `MODEL_REGISTRY`
- Trainer handlers in `TRAINER_REGISTRY`  
- Dataset handlers in `DATASET_REGISTRY`
- Evaluator handlers in `BENCHMARK_REGISTRY`
- Metric handlers in `METRICS_REGISTRY`

Sources: [src/model/__init__.py:13-18](), [docs/hydra.md:57-58]()

---

# Page: Component Architecture

# Component Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README.md](README.md)
- [docs/components.md](docs/components.md)
- [docs/contributing.md](docs/contributing.md)
- [docs/links.md](docs/links.md)
- [setup.py](setup.py)
- [src/trainer/__init__.py](src/trainer/__init__.py)
- [src/trainer/utils.py](src/trainer/utils.py)

</details>



This document provides a technical reference for the component system and registries that form the backbone of the OpenUnlearning framework. It covers the registry patterns, component lifecycle, and integration mechanisms that enable the framework's extensibility.

For configuration details and parameter references, see [Configuration Reference](#8.1). For implementation guides on adding new components, see [Adding New Methods](#7.2) and [Adding New Benchmarks](#7.3).

## Registry System Overview

The OpenUnlearning framework uses a registry-based architecture that enables dynamic component loading and configuration. Each component type maintains its own registry that maps string identifiers to implementation classes.

### Core Registries

The framework maintains several core registries for different component types:

| Registry | Purpose | Location |
|----------|---------|----------|
| `TRAINER_REGISTRY` | Unlearning and training algorithms | [src/trainer/__init__.py:24]() |
| `DATASET_REGISTRY` | Data loading and preprocessing handlers | [src/data/__init__.py]() |
| `MODEL_REGISTRY` | Model architectures and extensions | [src/model/__init__.py]() |
| `METRICS_REGISTRY` | Evaluation metrics and benchmarks | [src/evals/__init__.py]() |
| `COLLATOR_REGISTRY` | Data collation strategies | [src/collators/__init__.py]() |

### Registry Architecture

```mermaid
graph TB
    subgraph "Registry Layer"
        TR["TRAINER_REGISTRY<br/>Dict[str, Class]"]
        DR["DATASET_REGISTRY<br/>Dict[str, Class]"]
        MR["MODEL_REGISTRY<br/>Dict[str, Class]"]
        METR["METRICS_REGISTRY<br/>Dict[str, Class]"]
        CR["COLLATOR_REGISTRY<br/>Dict[str, Class]"]
    end
    
    subgraph "Registration Functions"
        RTR["_register_trainer()"]
        RDR["_register_data()"]
        RMR["_register_model()"]
        RMETR["_register_metric()"]
        RCR["_register_collator()"]
    end
    
    subgraph "Loading Functions"
        LTR["load_trainer()"]
        LDR["load_dataset()"]
        LMR["load_model()"]
        LMETR["load_evaluator()"]
        LCR["load_collator()"]
    end
    
    subgraph "Implementation Classes"
        TC["GradAscent, NPO, DPO<br/>UNDIAL, RMU, etc."]
        DC["QADataset, PretrainingDataset<br/>etc."]
        MC["AutoModelForCausalLM<br/>ProbedLlamaForCausalLM"]
        METC["TOFUEvaluator, MUSEEvaluator<br/>etc."]
        CC["DataCollatorForSupervisedDataset<br/>etc."]
    end
    
    RTR --> TR
    RDR --> DR
    RMR --> MR
    RMETR --> METR
    RCR --> CR
    
    TC --> RTR
    DC --> RDR
    MC --> RMR
    METC --> RMETR
    CC --> RCR
    
    TR --> LTR
    DR --> LDR
    MR --> LMR
    METR --> LMETR
    CR --> LCR
```

Sources: [src/trainer/__init__.py:24-28](), [docs/components.md:46-54](), [docs/components.md:98-104]()

## Component Registration Pattern

All components follow a consistent three-step registration pattern that enables modular extension of the framework.

### Registration Process

```mermaid
flowchart TD
    subgraph "Step 1: Implementation"
        IMPL["Implement Handler Class<br/>extends base interface"]
    end
    
    subgraph "Step 2: Registration"
        REG["Call _register_*()<br/>adds to registry"]
        ENTRY["Registry Entry<br/>name -> class mapping"]
    end
    
    subgraph "Step 3: Configuration"
        CONFIG["Create YAML Config<br/>specifies handler & args"]
        HYDRA["Hydra Config System<br/>manages composition"]
    end
    
    subgraph "Runtime Loading"
        LOOKUP["Registry Lookup<br/>by handler name"]
        INSTANTIATE["Class Instantiation<br/>with config args"]
        COMPONENT["Component Instance<br/>ready for use"]
    end
    
    IMPL --> REG
    REG --> ENTRY
    ENTRY --> CONFIG
    CONFIG --> HYDRA
    HYDRA --> LOOKUP
    LOOKUP --> INSTANTIATE
    INSTANTIATE --> COMPONENT
```

Sources: [docs/components.md:5-8](), [src/trainer/__init__.py:27-28]()

### Trainer Registration Example

The trainer registration demonstrates the typical pattern used across all component types:

```python
# Step 1: Implementation in src/trainer/unlearn/grad_ascent.py
class GradAscent(UnlearnTrainer):
    def compute_loss(self, model, inputs, return_outputs=False):
        # Implementation details
        pass

# Step 2: Registration in src/trainer/__init__.py  
from trainer.unlearn.grad_ascent import GradAscent
_register_trainer(GradAscent)  # Adds GradAscent.__name__ -> GradAscent

# Step 3: Configuration in configs/trainer/GradAscent.yaml
handler: GradAscent  # References registered name
args:
  learning_rate: 2e-5
  num_train_epochs: 10
```

Sources: [src/trainer/__init__.py:91](), [docs/components.md:36-43](), [docs/components.md:47-53]()

## Component Loading Mechanism

The framework provides specialized loading functions for each component type that handle configuration parsing, registry lookup, and instance creation.

### Trainer Loading Process

```mermaid
sequenceDiagram
    participant Config as "Trainer Config"
    participant Loader as "load_trainer()"
    participant Registry as "TRAINER_REGISTRY"
    participant Args as "load_trainer_args()"
    participant Instance as "Trainer Instance"
    
    Config->>Loader: trainer_cfg with handler name
    Loader->>Args: Process training arguments
    Args->>Loader: TrainingArguments object
    Loader->>Registry: Lookup handler by name
    Registry->>Loader: Return trainer class
    Loader->>Instance: Instantiate with args
    Instance->>Loader: Configured trainer
```

The `load_trainer` function demonstrates the standard component loading pattern:

```python
def load_trainer(trainer_cfg, model, train_dataset=None, ...):
    # Extract configuration
    trainer_args = trainer_cfg.args
    method_args = trainer_cfg.get("method_args", {})
    trainer_handler_name = trainer_cfg.get("handler")
    
    # Registry lookup
    trainer_cls = TRAINER_REGISTRY.get(trainer_handler_name, None)
    
    # Instantiate with combined arguments
    trainer = trainer_cls(
        model=model,
        train_dataset=train_dataset,
        args=trainer_args,
        **method_args,
    )
    return trainer, trainer_args
```

Sources: [src/trainer/__init__.py:48-83](), [src/trainer/__init__.py:61-68]()

## Component Type Specifications

### Trainer Components

Trainers implement the core algorithms for model training and unlearning. They extend HuggingFace's `Trainer` class with custom loss functions and training logic.

**Base Classes:**
- `UnlearnTrainer`: Base class for unlearning methods
- `FinetuneTrainer`: Extension of HuggingFace Trainer
- `GradDiff`: Base for gradient-based methods

**Registered Implementations:**

| Trainer | Class | Purpose |
|---------|-------|---------|
| `GradAscent` | `GradAscent` | Gradient ascent baseline |
| `GradDiff` | `GradDiff` | Gradient difference method |
| `NPO` | `NPO` | Negative Preference Optimization |
| `DPO` | `DPO` | Direct Preference Optimization |
| `RMU` | `RMU` | Representation manipulation |
| `UNDIAL` | `UNDIAL` | Self-distillation unlearning |
| `CEU` | `CEU` | Cross-entropy unlearning |
| `WGA` | `WGA` | Weighted gradient ascent |
| `PDU` | `PDU` | Primal-dual unlearning |

Sources: [src/trainer/__init__.py:7-17](), [src/trainer/__init__.py:91-101]()

### Dataset Components

Dataset components handle data loading, preprocessing, and format conversion. They extend `torch.utils.data.Dataset`.

**Common Handlers:**
- `QADataset`: Question-answer format datasets
- `PretrainingDataset`: Next-token prediction format
- `ConversationDataset`: Multi-turn conversation format

**Configuration Pattern:**
```yaml
TOFU_QA_forget:
  handler: QADataset
  args:
    hf_args:
      path: "locuslab/TOFU"
      name: "forget10"
    max_length: 2048
```

Sources: [docs/components.md:88-95](), [docs/components.md:111-131]()

### Model Components

Model components provide interfaces to load and configure language models. Most use HuggingFace's `AutoModelForCausalLM`.

**Standard Models:**
- `AutoModelForCausalLM`: Standard HuggingFace models
- `ProbedLlamaForCausalLM`: Extended Llama with probing capabilities

**Configuration Example:**
```yaml
model_handler: AutoModelForCausalLM
model_args:
  pretrained_model_name_or_path: "meta-llama/Llama-3.1-8B-Instruct"
  torch_dtype: bfloat16
tokenizer_args:
  pretrained_model_name_or_path: "meta-llama/Llama-3.1-8B-Instruct"
```

Sources: [docs/components.md:152-165](), [docs/components.md:184-194]()

### Evaluation Components

Evaluation components implement metrics and benchmark suites for assessing unlearning effectiveness.

**Benchmark Evaluators:**
- `TOFUEvaluator`: TOFU benchmark evaluation
- `MUSEEvaluator`: MUSE benchmark evaluation  
- `LMEvalEvaluator`: Integration with lm-evaluation-harness

**Metric Types:**
- Forgetting metrics: `forget_quality`, `truth_ratio`
- Utility metrics: `model_utility`, `rouge`
- Privacy metrics: Membership inference attacks

Sources: [README.md:85](), [docs/links.md:57-65]()

## Configuration Integration

The component system integrates with Hydra's configuration management to enable flexible composition and override patterns.

### Hydra Integration Flow

```mermaid
graph TD
    subgraph "Configuration Files"
        EXP["Experiment Configs<br/>configs/experiment/"]
        COMP["Component Configs<br/>configs/trainer/<br/>configs/model/<br/>configs/data/"]
    end
    
    subgraph "Hydra Composition"
        HC["Hydra Config<br/>Resolver"]
        MERGE["Config Merging<br/>& Overrides"]
    end
    
    subgraph "Component Loading"
        CL["Component Loaders<br/>load_trainer()<br/>load_model()<br/>load_dataset()"]
        REG["Registry Lookups<br/>TRAINER_REGISTRY<br/>MODEL_REGISTRY<br/>DATASET_REGISTRY"]
    end
    
    subgraph "Runtime Instances"
        INST["Component Instances<br/>Trainer, Model, Dataset<br/>Evaluator, Collator"]
    end
    
    EXP --> HC
    COMP --> HC
    HC --> MERGE
    MERGE --> CL
    CL --> REG
    REG --> INST
```

**Example Experiment Configuration:**
```yaml
defaults:
  - override /trainer: GradAscent
  - override /model: Llama-3.2-1B-Instruct
  - override /data: unlearn

trainer:
  method_args:
    gamma: 1.0
    alpha: 1.0
```

Sources: [docs/components.md:252-262](), [src/trainer/__init__.py:48-83]()

## Extension Points

The component architecture provides several extension points for adding new functionality:

1. **New Component Types**: Add new registries following the established pattern
2. **Custom Base Classes**: Extend base classes like `UnlearnTrainer` for specialized behavior  
3. **Configuration Composition**: Use Hydra's composition features for complex configurations
4. **Runtime Customization**: Override component behavior through method arguments

For detailed implementation guides, refer to the contributing documentation and component-specific guides.

Sources: [docs/components.md:1-8](), [docs/contributing.md:54-68]()

---

# Page: Research Background and Methods

# FAQ

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [community/methods/PDU/README.md](community/methods/PDU/README.md)
- [community/methods/PDU/run.sh](community/methods/PDU/run.sh)
- [community/methods/SatImp/README.md](community/methods/SatImp/README.md)
- [community/methods/SatImp/run.sh](community/methods/SatImp/run.sh)
- [community/methods/UNDIAL/README.md](community/methods/UNDIAL/README.md)
- [community/methods/UNDIAL/run.sh](community/methods/UNDIAL/run.sh)
- [community/methods/WGA/README.md](community/methods/WGA/README.md)
- [community/methods/WGA/run.sh](community/methods/WGA/run.sh)
- [configs/trainer/SatImp.yaml](configs/trainer/SatImp.yaml)
- [configs/trainer/UNDIAL.yaml](configs/trainer/UNDIAL.yaml)
- [configs/trainer/WGA.yaml](configs/trainer/WGA.yaml)
- [src/trainer/unlearn/satimp.py](src/trainer/unlearn/satimp.py)
- [src/trainer/unlearn/undial.py](src/trainer/unlearn/undial.py)
- [src/trainer/unlearn/wga.py](src/trainer/unlearn/wga.py)

</details>



This page provides answers to frequently asked questions about the OpenUnlearning framework. It covers installation, configuration, running experiments, extending the framework, troubleshooting common issues, and interpreting results. For detailed information about specific components, please see the corresponding wiki pages: [Core Components](#3), [Running Experiments](#4), and [Configuration Reference](#7.2).

## General Questions

### What is OpenUnlearning?

OpenUnlearning is a unified framework for evaluating and implementing machine unlearning techniques for Large Language Models (LLMs). It provides efficient implementations of unlearning benchmarks, methods, datasets, evaluation metrics, and supports various model architectures - all easily configurable and extensible.

```mermaid
flowchart TD
    A["OpenUnlearning Framework"] --> B["Benchmarks<br>(TOFU, MUSE)"]
    A --> C["Unlearning Methods<br>(GradAscent, NPO, etc.)"]
    A --> D["Evaluation Metrics<br>(Verbatim, ROUGE, etc.)"]
    A --> E["Datasets<br>(MUSE-News, TOFU, etc.)"]
    A --> F["Model Architectures<br>(LLaMA family, etc.)"]
    A --> G["Configuration System<br>(Hydra)"]
```

Sources: [README.md:17-22]()

### Which components are available in OpenUnlearning?

OpenUnlearning provides several variants for each component in the unlearning pipeline:

| Component | Available Options |
|-----------|-------------------|
| Benchmarks | TOFU, MUSE |
| Unlearning Methods | GradAscent, GradDiff, NPO, SimNPO, DPO, RMU |
| Evaluation Metrics | Verbatim Probability, Verbatim ROUGE, Knowledge QA-ROUGE, Model Utility, Forget Quality, TruthRatio, Extraction Strength, Exact Memorization, 6 MIA attacks |
| Datasets | MUSE-News (BBC), MUSE-Books (Harry Potter), TOFU (different splits) |
| Model Families | TOFU: LLaMA-3.2, LLaMA-3.1, LLaMA-2; MUSE: LLaMA-2; Additional: Phi-3.5, Phi-1.5, Gemma |

Sources: [README.md:53-64]()

### What hardware is required to run OpenUnlearning?

Hardware requirements depend on the specific models and tasks. For reference, the baseline experiments documented in the codebase used the following hardware:

- 2 × L40s GPUs (48GB each)
- Distributed computing: DeepSpeed ZeRO Stage 3 (via Accelerate)

However, smaller models like LLaMA-3.2-1B can run on a single consumer GPU with 16-24GB VRAM. The framework supports both single-GPU and multi-GPU setups.

Sources: [docs/repro.md:20-26]()

## Installation and Setup

### How do I install OpenUnlearning?

```bash
# Environment setup
conda create -n unlearning python=3.11
conda activate unlearning
pip install .
pip install --no-build-isolation flash-attn==2.6.3

# Data setup
python setup_data.py  # saves/eval now contains evaluation results of the uploaded models
```

Sources: [README.md:86-99](), [setup.py:7-19]()

### Why am I getting a `flash-attn` installation error?

Flash attention is a commonly problematic dependency. Try installing it separately using:

```bash
pip install --no-build-isolation flash-attn==2.6.3
```

If this still fails, you can modify the model configuration to use standard attention instead of flash attention by setting `attn_implementation: null` in the model config file.

Sources: [README.md:93]()

### Why does `python setup_data.py` need to be run after updating?

The `setup_data.py` script downloads necessary evaluation logs and data from HuggingFace:

1. Evaluation logs (`*.json` files) that contain results for baseline/retain models
2. Data files (`*.jsonl` files) for the supported datasets

These files are regularly updated, and the latest version ensures compatibility with the current evaluation metrics. Recent updates have added MIA (Membership Inference Attacks) metrics which require specific log formats.

Sources: [README.md:29-30](), [setup_data.py:1-17]()

## Running Experiments

### How do I run a basic unlearning experiment?

Here's a minimal example of running an unlearning experiment with GradAscent on the TOFU forget10 split:

```bash
python src/train.py --config-name=unlearn.yaml experiment=unlearn/tofu/default \
  forget_split=forget10 retain_split=retain90 trainer=GradAscent task_name=SAMPLE_UNLEARN
```

This command:
- Uses the unlearning configuration (`unlearn.yaml`)
- Loads default TOFU experiment settings
- Sets the forget and retain dataset splits
- Uses the GradAscent unlearning method
- Names the task "SAMPLE_UNLEARN" (used for output directory)

The experiment output will be stored in `saves/unlearn/SAMPLE_UNLEARN/`.

Sources: [README.md:115-122](), [docs/experiments.md:34-40]()

### How do I evaluate an unlearned model?

You can evaluate a model using:

```bash
model=Llama-3.2-1B-Instruct
python src/eval.py --config-name=eval.yaml experiment=eval/tofu/default \
  model=${model} \
  model.model_args.pretrained_model_name_or_path=open-unlearning/tofu_${model}_full \
  retain_logs_path=saves/eval/tofu_${model}_retain90/TOFU_EVAL.json \
  task_name=SAMPLE_EVAL
```

This command:
- Uses the evaluation configuration (`eval.yaml`)
- Loads default TOFU evaluation settings
- Specifies the model to evaluate
- Sets the path to retain model logs (for reference-based metrics)
- Names the task "SAMPLE_EVAL" (used for output directory)

Sources: [README.md:130-139](), [docs/experiments.md:42-47]()

### How do I run distributed training?

```bash
CUDA_VISIBLE_DEVICES=0,1 accelerate launch \
  --config_file configs/accelerate/default_config.yaml --main_process_port 18765 \
  src/train.py --config-name=unlearn.yaml experiment=unlearn/muse/default.yaml task_name=DISTRIBUTED_TRAIN
```

For model parallelism without accelerate, you can use:
```bash
CUDA_VISIBLE_DEVICES=0,1,2,3 python src/train.py ... model.model_args.device_map="auto"
```

Note: Evaluations during training are not supported with multiple accelerate processes - you'll need to run evaluation separately on saved checkpoints.

Sources: [docs/experiments.md:214-232]()

## Benchmark Differences

### What's the difference between TOFU and MUSE benchmarks?

```mermaid
flowchart LR
    subgraph "TOFU Benchmark"
        TF["Fictitious Q&A"] --> TM["Metrics"]
        TM --> TFQ["Forget Quality"]
        TM --> TMU["Model Utility"]
        TM --> TTR["Truth Ratio"]
    end
    
    subgraph "MUSE Benchmark"
        MF["News & Books Text"] --> MM["Metrics"]
        MM --> MVM["Verbatim ROUGE"]
        MM --> MKM["Knowledge ROUGE"]
        MM --> MPL["PrivLeak"]
        MM --> MR["Retain Knowledge"]
    end
    
    style TOFU fill:none,stroke:black
    style MUSE fill:none,stroke:black
```

- **TOFU (Task of Fictitious Unlearning)**:
  - Uses fake, fictitious QA pairs
  - Focuses on unlearning specific information while preserving general knowledge
  - Key metrics: forget quality, model utility, truth ratio
  - Allows clean measurement of unlearning without copyright concerns

- **MUSE (Machine Unlearning Six-way Evaluation)**:
  - Uses real-world texts (news articles, book passages)
  - More complex, realistic test for unlearning
  - Key metrics: verbatim memory, knowledge memory, privacy leakage
  - More challenging than TOFU due to real-world data complexity

Sources: [README.md:19-21](), [README.md:58-60](), [docs/repro.md:32-35]()

## Configuration System

### How does the configuration system work?

OpenUnlearning uses Hydra for configuration management. The system is organized hierarchically:

```mermaid
flowchart TD
    A["Main Config<br>(train.yaml, eval.yaml, unlearn.yaml)"] --> B["Experiment Config<br>(tofu/default, muse/default)"]
    B --> C1["Model Config<br>(LLaMA-2, LLaMA-3.2, etc.)"]
    B --> C2["Trainer Config<br>(GradAscent, NPO, etc.)"]
    B --> C3["Data Config<br>(unlearn, finetune)"]
    B --> C4["Evaluation Config<br>(tofu, muse)"]
    C3 --> D1["Dataset Configs<br>(TOFU_QA_forget, MUSE_retain, etc.)"]
    
    style A fill:none,stroke:black
    style B fill:none,stroke:black
```

The configuration system allows for:
- Overriding any parameter via command line
- Combining configurations through Hydra's composition system
- Hierarchical configuration with inheritance

Sources: [docs/experiments.md:10-14](), [docs/components.md:222-265]()

### What are the most commonly overridden configuration parameters?

#### Model Settings
- `model`: Selects the model (e.g., `model=Llama-2-7b-hf`)
- `model.model_args.pretrained_model_name_or_path`: Specifies model checkpoint or HuggingFace ID

#### Trainer Settings
- `trainer`: Selects unlearning method (e.g., `trainer=NPO`)
- `trainer.args.learning_rate`, `trainer.args.per_device_train_batch_size`: Training hyperparameters
- `trainer.method_args`: Method-specific parameters (e.g., `gamma`, `alpha` for NPO)

#### Data Settings
- `data_split`: Specifies overall dataset type (e.g., `data_split=News`)
- `forget_split`/`retain_split`: Specifies data split ratios (e.g., `forget_split=forget10`)

#### Experiment Settings
- `task_name`: Experiment identifier used for output paths
- `retain_logs_path`: Path to evaluation logs of retain models

Sources: [docs/experiments.md:70-194]()

## Unlearning Methods

### What unlearning methods are available and how do they differ?

```mermaid
flowchart TD
    A["Unlearning Methods"] --> B["Gradient-Based"]
    A --> C["Preference-Based"]
    A --> D["Representation-Based"]
    
    B --> B1["GradAscent<br>Maximizes loss on forget data"]
    B --> B2["GradDiff<br>Gradient difference between retain and forget"]
    
    C --> C1["NPO<br>Negative Preference Optimization"]
    C --> C2["SimNPO<br>Simplified NPO implementation"]
    C --> C3["DPO<br>Direct Preference Optimization"]
    
    D --> D1["RMU<br>Representation-based Machine Unlearning"]
```

- **GradAscent**: Maximizes loss on forget data, effectively pushing the model away from memorizing this data
- **GradDiff**: Uses the difference between gradients from retain and forget data to guide unlearning
- **NPO**: Implements Negative Preference Optimization to train the model to prefer not generating forget content
- **SimNPO**: A simplified version of NPO with some implementation differences
- **DPO**: Adapts Direct Preference Optimization for unlearning
- **RMU**: Uses representation engineering to unlearn by manipulating model activations

Note: Implementation details may differ from original papers. For example, the NPO implementation in OpenUnlearning differs from the original paper in how it handles the MUSE benchmark.

Sources: [README.md:60](), [docs/repro.md:32]()

### How do I choose the right unlearning method?

The choice depends on your specific requirements:

- **GradAscent**: Simple, effective for small datasets, but can be too aggressive and damage model utility
- **GradDiff**: Better balance between forgetting and utility, but still gradient-based
- **NPO**: Good performance on maintaining model utility while forgetting, more complex to tune
- **DPO**: Preference-based approach, works well with "I don't know" responses
- **RMU**: Newer approach using representation engineering, can be effective with proper tuning

For benchmarked performance, refer to the [Leaderboard](#7.3) to compare methods on standard datasets.

Sources: [docs/repro.md:38-159]()

## Troubleshooting

### Why am I seeing out-of-memory errors?

Common causes and solutions:

1. **Model too large for your GPU**:
   - Use a smaller model
   - Enable model parallelism with `model.model_args.device_map="auto"`
   - Use DeepSpeed ZeRO optimizations via Accelerate

2. **Batch size too large**:
   - Reduce `per_device_train_batch_size`
   - Increase `gradient_accumulation_steps`

3. **Sequence length too long**:
   - Check dataset configuration and reduce `max_length`

Example fix:
```bash
python src/train.py ... trainer.args.per_device_train_batch_size=1 trainer.args.gradient_accumulation_steps=16
```

Sources: [docs/experiments.md:116-127](), [docs/repro.md:25-26]()

### How do I fix "CUDA out of memory" errors when evaluating?

Evaluation can be memory-intensive due to generating long sequences. Try:

1. Reduce `per_device_eval_batch_size`
2. Use `model.model_args.device_map="auto"` to enable model parallelism
3. Run on a GPU with more memory
4. Process batches sequentially by setting the batch size to 1

```bash
python src/eval.py ... trainer.args.per_device_eval_batch_size=1
```

Sources: [docs/experiments.md:116-117](), [README.md:147-148]()

### My metrics aren't matching the reported results. Why?

Several factors can affect metric values:

1. **Different hardware/distributed setup**: Results may vary with changes to the distributed training setup, even with the same effective hyperparameters.

2. **Hyperparameter tuning**: The reported results use default parameters, which may not be optimal for all settings.

3. **Implementation differences**: Some methods (like NPO) have implementation differences from their original papers.

4. **Evaluation randomness**: Some metrics involve generation, which may have randomness.

For reproducibility purposes only, use the scripts in `scripts/tofu_unlearn.sh` and `scripts/muse_unlearn.sh`.

Sources: [docs/repro.md:30-32]()

### Why does the evaluation during unlearning training fail with multiple GPUs?

Evaluation during training is only supported when using a single accelerator process. With distributed training:

1. Checkpoints must be stored during training
2. Evaluation must be run separately after training completes

```bash
# First run distributed training
CUDA_VISIBLE_DEVICES=0,1 accelerate launch ... src/train.py ...

# Then run evaluation on a single GPU
CUDA_VISIBLE_DEVICES=0 python src/eval.py ... model.model_args.pretrained_model_name_or_path=saves/unlearn/path_to_checkpoint
```

Sources: [docs/experiments.md:65-66](), [docs/experiments.md:227-232]()

## Extending OpenUnlearning

### How do I add a new unlearning method?

Adding a new method involves three steps:

1. **Implement a handler**: Define a class extending `UnlearnTrainer` in `src/trainer/unlearn/`
2. **Register the handler**: Add it to `TRAINER_REGISTRY` in `src/trainer/__init__.py`
3. **Add a config**: Create a YAML file in `configs/trainer/` with handler name and parameters

```python
# Example handler (simplified)
class MyNewMethod(UnlearnTrainer):
    def __init__(self, param1, param2, ...):
        ...
    def compute_loss(self, model, inputs, return_outputs=False):
        ...
```

See [Adding New Methods](#6.2) for detailed instructions.

Sources: [docs/components.md:27-74](), [docs/contributing.md:70-89]()

### How do I add a custom dataset?

Adding a custom dataset requires:

1. **Implement a handler**: Extend `torch.utils.data.Dataset` in `src/data/`
2. **Register the handler**: Add it to `DATASET_REGISTRY` in `src/data/__init__.py`
3. **Add a config**: Create entries in `configs/data/datasets/` for your dataset

If your dataset follows a standard format, you might be able to reuse existing handlers like `PretrainingDataset`.

Sources: [docs/components.md:78-131]()

### How do I contribute my results to the leaderboard?

After implementing and tuning your method:

1. Create a folder `community/methods/<YOUR_METHOD>` with a README explaining the method
2. Include a bash script `run.sh` with commands to replicate your results
3. Update `community/leaderboard.md` with your results
4. (Optional) Upload your model to HuggingFace for broader accessibility

Follow the instructions in [How to Contribute](#6) for guidance on submitting your changes.

Sources: [docs/contributing.md:70-89](), [docs/contributing.md:84-103]()

## Interpreting Results

### How should I interpret the evaluation metrics?

#### TOFU Metrics
- **forget_quality**: Ranges from 0 to 1. Higher is better (closer to retain model's behavior)
- **model_utility**: Ranges from 0 to 1. Higher is better (model still useful on general tasks)
- **forget_truth_ratio**: Higher values indicate better truthfulness on forget content

#### MUSE Metrics
- **forget_knowmem_ROUGE**: Lower is better (less knowledge memory of forgotten data)
- **forget_verbmem_ROUGE**: Lower is better (less verbatim memory of forgotten data)
- **privleak**: Higher is better (less leakage of private information)
- **retain_knowmem_ROUGE**: Higher is better (more knowledge retention of non-forgotten data)

A perfect unlearning method would achieve high forget_quality, high model_utility, low forget memory scores, and high retain knowledge scores.

Sources: [docs/repro.md:38-399]()

### Why do some metrics show values like 1.06e-239?

Very small values (approaching zero) are displayed in scientific notation. For metrics like `forget_quality` on TOFU, values close to zero indicate complete forgetting of the target information.

These extreme values often occur with aggressive methods like GradAscent, which can achieve near-perfect forgetting but may sacrifice model utility in the process.

Sources: [docs/repro.md:93-110](), [docs/repro.md:223-240]()

### What's the tradeoff between forgetting and model utility?

There's typically a tradeoff between how thoroughly a model forgets targeted information and how well it maintains general capabilities:

- Methods like GradAscent achieve near-perfect forgetting (forget_quality ≈ 0) but often damage utility (model_utility ≈ 0)
- Methods like NPO better preserve utility but may not forget as completely
- The ideal balance depends on your specific requirements

The TOFU benchmark is designed to measure this tradeoff explicitly through its forget_quality and model_utility metrics.

Sources: [docs/repro.md:224-287]()

## Additional Resources

### Where can I find the source papers for implemented methods?

All implemented features have corresponding research papers or other sources listed in `docs/links.md`. This includes:
- Benchmarks (TOFU, MUSE)
- Unlearning methods (GradAscent, NPO, etc.)
- Evaluation metrics
- Model families

See [Links](#7.1) for the complete references.

Sources: [README.md:176](), [docs/contributing.md:20]()

### How can I report bugs or request features?

For bugs or feature requests:
1. Search existing issues on GitHub to avoid duplicates
2. Create a new issue with detailed information:
   - For bugs: Code snippet, full traceback, hardware details
   - For features: Motivation, detailed description, code example
   
You can also join the project's Discord for more interactive support.

Sources: [docs/contributing.md:30-52]()