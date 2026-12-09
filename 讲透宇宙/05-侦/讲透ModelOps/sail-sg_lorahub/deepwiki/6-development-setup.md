<!-- source: DeepWiki mcp.deepwiki.com · repo sail-sg/lorahub · page 6 Development Setup · fetched 2026-11-28 -->

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lorahub/__init__.py](lorahub/__init__.py)
- [lorahub/constant.py](lorahub/constant.py)
- [setup.py](setup.py)

</details>



This document covers the development environment configuration, package structure, and installation requirements for LoRAHub. It provides guidance on setting up a local development environment and understanding the codebase organization.

For detailed information about specific configuration options and LoRA module constants, see [Configuration and Constants](#6.2). For repository-specific setup including licensing and development practices, see [Repository Setup](#6.3). For understanding the overall package structure and module organization, see [Package Structure](#6.1).

## Package Overview

LoRAHub is distributed as a Python package that provides dynamic LoRA module composition capabilities. The package follows standard Python packaging conventions with a clear separation between core functionality and external dependencies.

### Package Structure Diagram

```mermaid
graph TD
    subgraph "lorahub Package"
        INIT["lorahub/__init__.py<br/>\"Package Initialization\""]
        CONST["lorahub/constant.py<br/>\"LORA_MODULE_NAMES\""]
        ALG["lorahub/algorithm.py<br/>\"Core Learning Functions\""]
    end
    
    subgraph "Root Directory"
        SETUP["setup.py<br/>\"Package Configuration\""]
        README["README.md<br/>\"Documentation\""]
    end
    
    subgraph "Scripts & Examples"
        EXAMPLE["example.py<br/>\"Usage Demonstration\""]
        TRAIN["train_model.py<br/>\"LoRA Training\""]
        PREDICT["predict.py<br/>\"Cog Interface\""]
        REPRO["reproduce_bbh.py<br/>\"Benchmark Evaluation\""]
    end
    
    SETUP --> INIT
    CONST --> ALG
    ALG --> EXAMPLE
    ALG --> TRAIN
    ALG --> PREDICT
    ALG --> REPRO
```

Sources: [lorahub/__init__.py:1](), [lorahub/constant.py:1-198](), [setup.py:1-34]()

## Dependencies and Requirements

The LoRAHub package requires several key dependencies for machine learning, optimization, and data processing functionality. These are specified in the package configuration and must be available in the development environment.

### Core Dependencies

| Package | Purpose | Usage in LoRAHub |
|---------|---------|------------------|
| `transformers` | Hugging Face model library | Base model loading, tokenization |
| `peft` | Parameter-Efficient Fine-Tuning | LoRA module management |
| `nevergrad` | Gradient-free optimization | Weight optimization in learning phase |
| `torch` | PyTorch deep learning framework | Model computation, tensor operations |
| `tqdm` | Progress bars | Training and processing progress |
| `pandas` | Data manipulation | Dataset processing |
| `numpy` | Numerical computing | Array operations |
| `datasets` | Hugging Face datasets library | Data loading and preprocessing |

### Dependency Installation Diagram

```mermaid
graph LR
    subgraph "setup.py Configuration"
        SETUP_PY["setup.py<br/>install_requires"]
    end
    
    subgraph "Core ML Dependencies"
        TRANSFORMERS["transformers<br/>\"Model Loading\""]
        PEFT["peft<br/>\"LoRA Management\""]
        TORCH["torch<br/>\"Deep Learning\""]
    end
    
    subgraph "Optimization & Utils"
        NEVERGRAD["nevergrad<br/>\"Gradient-Free Optimization\""]
        TQDM["tqdm<br/>\"Progress Tracking\""]
        PANDAS["pandas<br/>\"Data Processing\""]
        NUMPY["numpy<br/>\"Numerical Operations\""]
        DATASETS["datasets<br/>\"Data Loading\""]
    end
    
    SETUP_PY --> TRANSFORMERS
    SETUP_PY --> PEFT
    SETUP_PY --> TORCH
    SETUP_PY --> NEVERGRAD
    SETUP_PY --> TQDM
    SETUP_PY --> PANDAS
    SETUP_PY --> NUMPY
    SETUP_PY --> DATASETS
```

Sources: [setup.py:24-33]()

## Installation Process

### Package Metadata

The package is configured with the following metadata in `setup.py`:

- **Name**: `lorahub`
- **Version**: `0.1`
- **Author**: `lorahub team`
- **License**: `MIT License`
- **Python Version**: `Python 3`
- **Repository**: `https://github.com/sail-sg/lorahub`

### Installation Commands

```bash
# Development installation from source
pip install -e .

# Standard installation
pip install .

# Installation with all dependencies
pip install -r requirements.txt  # if available
```

### Package Discovery

The package uses `setuptools.find_packages()` for automatic package discovery, which will include the `lorahub` package and any subpackages that contain `__init__.py` files.

Sources: [setup.py:9-23]()

## Development Environment Setup

### Python Environment Requirements

- **Python Version**: Python 3.6 or higher (specified as `"Programming Language :: Python :: 3"`)
- **Operating System**: OS Independent
- **License Compatibility**: MIT License compliant

### Environment Configuration

1. **Virtual Environment Creation**:
   ```bash
   python -m venv lorahub-env
   source lorahub-env/bin/activate  # On Windows: lorahub-env\Scripts\activate
   ```

2. **Package Installation**:
   ```bash
   pip install -e .  # Editable installation for development
   ```

3. **Verification**:
   ```bash
   python -c "import lorahub; print('LoRAHub package imported successfully')"
   ```

### Development Workflow

```mermaid
graph TD
    subgraph "Development Setup"
        CLONE["git clone repository<br/>\"Local Copy\""]
        VENV["python -m venv<br/>\"Virtual Environment\""]
        INSTALL["pip install -e .<br/>\"Editable Installation\""]
    end
    
    subgraph "Core Development"
        CONST_EDIT["Edit lorahub/constant.py<br/>\"Module Configuration\""]
        ALG_EDIT["Edit lorahub/algorithm.py<br/>\"Core Functionality\""]
        TEST_RUN["python example.py<br/>\"Test Functionality\""]
    end
    
    subgraph "Validation"
        REPRODUCE["python reproduce_bbh.py<br/>\"Benchmark Testing\""]
        TRAIN_TEST["python train_model.py<br/>\"Training Verification\""]
    end
    
    CLONE --> VENV
    VENV --> INSTALL
    INSTALL --> CONST_EDIT
    INSTALL --> ALG_EDIT
    CONST_EDIT --> TEST_RUN
    ALG_EDIT --> TEST_RUN
    TEST_RUN --> REPRODUCE
    TEST_RUN --> TRAIN_TEST
```

Sources: [setup.py:1-34](), [lorahub/__init__.py:1]()

## Module Configuration

The `lorahub/constant.py` file contains the central configuration for available LoRA modules. This file defines `LORA_MODULE_NAMES` as a list of 197 different LoRA module identifiers, each following the naming pattern `lorahub/flan_t5_large-{task_name}`.

### Module Naming Convention

- **Prefix**: `lorahub/flan_t5_large-`
- **Task Identifier**: Descriptive name of the training task
- **Examples**: 
  - `lorahub/flan_t5_large-qasc_qa_with_separated_facts_3`
  - `lorahub/flan_t5_large-ag_news_subset`
  - `lorahub/flan_t5_large-web_questions_whats_the_answer`

This configuration is essential for the dynamic module composition process and must be maintained when adding new LoRA modules to the system.

Sources: [lorahub/constant.py:1-198]()

---

