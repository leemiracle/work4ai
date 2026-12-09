# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive introduction to MEND (Model Editing Networks using Gradient Decomposition), a framework for fast model editing at scale. MEND enables efficient modification of pre-trained neural networks to incorporate new factual knowledge without catastrophic forgetting or expensive retraining.

This overview covers the system's core architecture, supported algorithms, experimental setups, and configuration management. For detailed installation instructions, see [Installation](#2.1). For specific algorithm implementations, see [Model Editing Algorithms](#4). For experimental configurations, see [Experiments](#5).

## What is MEND?

MEND is a model editing framework that allows rapid modification of pre-trained neural networks to update their knowledge while preserving performance on unrelated tasks. The system supports multiple model editing algorithms and can be applied across different domains including text generation, fact checking, and question answering.

**Key Features:**
- **Fast editing**: Updates models without full retraining
- **Multiple algorithms**: Supports MEND, EFK, ENN, and fine-tuning approaches  
- **Locality preservation**: Prevents degradation on unrelated examples
- **Multi-edit capability**: Handles batch editing scenarios
- **Flexible configuration**: Hydra-based parameter management

Sources: [README.md:1-63]()

## System Architecture

### High-Level Component Overview

```mermaid
graph TB
    subgraph "Entry Point"
        A["run.py"] --> B["Hydra Configuration"]
    end
    
    subgraph "Configuration Management"
        B --> C["config/alg/*.yaml"]
        B --> D["config/experiment/*.yaml"] 
        B --> E["config/model/*.yaml"]
    end
    
    subgraph "Algorithm Selection"
        C --> F["mend.yaml"]
        C --> G["efk.yaml"]
        C --> H["enn.yaml"]
        C --> I["ft.yaml"]
    end
    
    subgraph "Experiment Types"
        D --> J["gen.yaml (Text Generation)"]
        D --> K["fc.yaml (Fact Checking)"]
        D --> L["qa.yaml (Question Answering)"]
    end
    
    subgraph "Model Support"
        E --> M["GPT Models (distilgpt2, gpt2)"]
        E --> N["BERT Models (bert-base)"]
        E --> O["Seq2Seq Models (bart, t5)"]
    end
    
    subgraph "Data Pipeline"
        P["mend/data/"] --> Q["WikiText/OpenWebText"]
        P --> R["FEVER Dataset"]
        P --> S["Natural Questions/zsRE"]
    end
    
    F --> T["Model Editing Engine"]
    G --> T
    H --> T
    I --> T
    
    J --> T
    K --> T
    L --> T
    
    M --> T
    N --> T
    O --> T
    
    Q --> T
    R --> T
    S --> T
    
    T --> U["Edited Models"]
```

The system architecture centers around a main entry point that orchestrates configuration loading, algorithm selection, and model editing execution. The Hydra framework manages hierarchical configurations across algorithms, experiments, and models.

Sources: [README.md:24-44]()

### Algorithm-Model-Experiment Compatibility

```mermaid
graph LR
    subgraph "Algorithms"
        A1["mend"]
        A2["efk"] 
        A3["enn"]
        A4["ft"]
    end
    
    subgraph "Models"
        M1["distilgpt2"]
        M2["gpt2"]
        M3["bert-base"]
        M4["bart-base"]
        M5["t5-small"]
    end
    
    subgraph "Experiments"
        E1["gen (Text Generation)"]
        E2["fc (Fact Checking)"]
        E3["qa (Question Answering)"]
    end
    
    A1 --> E1
    A1 --> E2
    A1 --> E3
    A2 --> E1
    A2 --> E2
    A2 --> E3
    A3 --> E1
    A3 --> E2
    A3 --> E3
    A4 --> E1
    A4 --> E2
    A4 --> E3
    
    M1 --> E1
    M2 --> E1
    M3 --> E2
    M4 --> E3
    M5 --> E3
```

This compatibility matrix shows that while all algorithms support all experiment types, specific model architectures are constrained to compatible experiments: GPT-style models work with text generation, BERT with fact checking, and seq2seq models with question answering.

Sources: [README.md:30-36]()

## Model Editing Algorithms

MEND supports four distinct model editing algorithms, each with different approaches to parameter updates:

| Algorithm | Full Name | Approach | Key Features |
|-----------|-----------|----------|--------------|
| `mend` | Model Editing via Gradient Decomposition | Gradient transformation networks | Learns to transform gradients for efficient updates |
| `efk` | Editing Factual Knowledge | LSTM-conditioned updates | Uses context conditioning with OneShotLearner |
| `enn` | Editable Neural Networks | First-order MAML | Meta-learning approach with inner loop updates |
| `ft` | Fine-Tuning | Residual updates with locality loss | Conservative editing with regularization |

### Command Line Usage

The algorithms are selected using the `+alg` parameter:

```bash
# MEND algorithm
python -m run +alg=mend +experiment=gen +model=distilgpt2

# EFK algorithm  
python -m run +alg=efk +experiment=fc +model=bert-base

# ENN algorithm
python -m run +alg=enn +experiment=qa +model=bart-base

# Fine-tuning algorithm
python -m run +alg=ft +experiment=gen +model=gpt2
```

Sources: [README.md:26-31]()

## Experimental Setups

MEND supports three experimental configurations, each targeting different NLP tasks:

### Text Generation (`gen`)
- **Purpose**: Language modeling and text generation tasks
- **Compatible Models**: GPT-style models (`distilgpt2`, `gpt2`, `gpt2-large`)  
- **Datasets**: WikiText, OpenWebText
- **Usage**: `+experiment=gen`

### Fact Checking (`fc`) 
- **Purpose**: FEVER fact verification tasks
- **Compatible Models**: BERT models (`bert-base`)
- **Datasets**: FEVER dataset
- **Usage**: `+experiment=fc`

### Question Answering (`qa`)
- **Purpose**: zsRE question-answering tasks  
- **Compatible Models**: Seq2seq models (`bart-base`, `t5-small`, `t5-base`)
- **Datasets**: Natural Questions, zsRE
- **Usage**: `+experiment=qa`

Sources: [README.md:31-36]()

## Multi-Edit Batch Processing

MEND supports sophisticated multi-edit experiments where multiple edits are applied simultaneously. The batch processing system uses a specific convention for organizing training data:

### Batch Configuration Pattern

```mermaid
graph TB
    subgraph "Multi-Edit Configuration"
        A["data.n_edits=5"] --> B["Number of edits to apply"]
        C["batch_size=6"] --> D["Total batch size"]  
        E["val_batch_size=6"] --> F["Validation batch size"]
    end
    
    subgraph "Batch Composition"
        D --> G["5 Edit Examples"]
        D --> H["1 Drawdown Example"]
        
        G --> I["Apply model edits"]
        H --> J["Compute locality preservation"]
    end
    
    subgraph "Training Process"
        I --> K["Edit Loss"]
        J --> L["Locality Loss"]
        K --> M["Combined Training Objective"]
        L --> M
    end
```

**Example Configuration:**
```bash
python -m run +alg=mend +experiment=gen +model=distilgpt2 \
    data.n_edits=5 batch_size=6 val_batch_size=6
```

This creates batches of 6 examples where 5 are used for edits and 1 for measuring drawdown (performance degradation on unrelated examples).

Sources: [README.md:45-52]()

## Locality Data Management

The system includes sophisticated locality evaluation to prevent catastrophic forgetting. Different models require different locality data configurations:

### Model-Specific Overrides

| Model | Override Flag | Purpose |
|-------|---------------|---------|
| `distilgpt2` | `data.wiki_webtext=False` | Prevents using training data in locality evaluation |
| `bart-base` | `data.zsre_nq=False` | Disables zsRE/Natural Questions for locality |

### Usage Examples

```bash
# DistilGPT-2 with proper locality data
python -m run +alg=mend +experiment=gen +model=distilgpt2 data.wiki_webtext=False

# BART-base with proper locality configuration  
python -m run +alg=mend +experiment=qa +model=bart-base data.zsre_nq=False
```

Sources: [README.md:38-43]()

## Configuration System Overview

MEND uses Hydra for hierarchical configuration management with the following structure:

```mermaid
graph TB
    subgraph "Configuration Hierarchy"
        A["config.yaml (Root)"] --> B["config/alg/ (Algorithms)"]
        A --> C["config/experiment/ (Experiments)"]
        A --> D["config/model/ (Models)"]
        
        B --> E["mend.yaml"]
        B --> F["efk.yaml"]
        B --> G["enn.yaml"]
        B --> H["ft.yaml"]
        
        C --> I["gen.yaml"]
        C --> J["fc.yaml"]  
        C --> K["qa.yaml"]
        
        D --> L["distilgpt2.yaml"]
        D --> M["bert-base.yaml"]
        D --> N["bart-base.yaml"]
        D --> O["t5-*.yaml"]
    end
    
    subgraph "Runtime Composition"
        P["Command Line Args"] --> Q["Hydra Merger"]
        B --> Q
        C --> Q
        D --> Q
        Q --> R["Final Config Object"]
    end
```

The configuration system allows flexible parameter overrides and supports complex experimental setups through composition of algorithm, experiment, and model configurations.

Sources: [README.md:26-44]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This document provides an introduction to setting up and running MEND (Model Editing Networks using Gradient Decomposition). It covers the essential prerequisites, system overview, and basic workflow to get you started with model editing experiments.

For detailed installation instructions, see [Installation](#2.1). For hands-on examples and command-line usage, see [Quick Start](#2.2). For deeper understanding of the underlying concepts, see [Core Concepts](#3).

## Prerequisites and System Overview

MEND is a research framework for fast model editing at scale that supports multiple algorithms and experimental setups. Before getting started, you'll need:

- Python 3.7.9 (other versions may work but are not officially supported)
- Access to download required datasets from Google Drive
- Sufficient computational resources for training/editing neural language models

## Main System Components

MEND's architecture centers around a modular design with three primary dimensions of configuration:

### Entry Point and Command Structure

```mermaid
graph TB
    A["python -m run"] --> B["Hydra Configuration System"]
    B --> C["Algorithm Selection<br/>+alg=mend|efk|enn|ft"]
    B --> D["Experiment Type<br/>+experiment=gen|fc|qa"]
    B --> E["Model Selection<br/>+model=distilgpt2|gpt2|bert-base|..."]
    B --> F["Data Parameters<br/>data.wiki_webtext=False"]
    
    C --> G["mend.algo.MEND"]
    C --> H["mend.algo.EFK"] 
    C --> I["mend.algo.ENN"]
    C --> J["mend.algo.FT"]
    
    D --> K["config/experiment/gen.yaml"]
    D --> L["config/experiment/fc.yaml"]
    D --> M["config/experiment/qa.yaml"]
    
    E --> N["config/model/*.yaml"]
    F --> O["mend/data/ directory"]
```

Sources: [README.md:26-43]()

### Algorithm and Experiment Compatibility

The system enforces specific compatibility constraints between algorithms, experiments, and model types:

| Algorithm | Description | Compatible Experiments | Compatible Models |
|-----------|-------------|----------------------|-------------------|
| `mend` | Gradient Decomposition | `gen`, `fc`, `qa` | GPT, BERT, T5, BART |
| `efk` | Editing Factual Knowledge | `gen`, `fc`, `qa` | GPT, BERT, T5, BART |
| `enn` | Editable Neural Networks | `gen`, `fc`, `qa` | GPT, BERT, T5, BART |
| `ft` | Fine-Tuning | `gen`, `fc`, `qa` | GPT, BERT, T5, BART |

| Experiment | Description | Required Models | Required Data |
|------------|-------------|----------------|---------------|
| `gen` | Text Generation | GPT-style models | WikiText, OpenWebText |
| `fc` | FEVER Fact Checking | BERT models | FEVER dataset |
| `qa` | Question Answering | Seq2seq models (T5, BART) | zsRE, Natural Questions |

Sources: [README.md:30-36]()

## Basic Workflow

### Configuration and Execution Flow

```mermaid
graph LR
    A["User Command"] --> B["run.py"]
    B --> C["Hydra Config Resolution"]
    C --> D["config.yaml + overrides"]
    
    D --> E["Algorithm Factory"]
    D --> F["Model Factory"] 
    D --> G["Data Factory"]
    
    E --> H["Selected Algorithm Instance"]
    F --> I["Selected Model Instance"]
    G --> J["Dataset Loaders"]
    
    H --> K["Training/Editing Loop"]
    I --> K
    J --> K
    
    K --> L["Weights & Biases Logging"]
    K --> M["Model Checkpoints"]
```

Sources: [README.md:26-28]()

### Dependencies and Environment Setup

The system relies on several key dependencies that enable advanced model editing capabilities:

```mermaid
graph TB
    A["requirements.txt"] --> B["Core Framework"]
    A --> C["Custom Research Forks"]
    A --> D["NLP Libraries"] 
    A --> E["Experiment Infrastructure"]
    
    B --> B1["hydra-core<br/>Configuration Management"]
    B --> B2["torch<br/>Deep Learning Framework"]
    B --> B3["numpy<br/>Numerical Computing"]
    
    C --> C1["higher@eric-mitchell/master<br/>Functional Model Support"]
    C --> C2["transformers@eric-mitchell/master<br/>Gradient Control Features"]
    
    D --> D1["allennlp<br/>NLP Framework"]
    D --> D2["spacy<br/>Text Processing"]
    D --> D3["datasets<br/>HuggingFace Datasets"]
    D --> D4["click==7.1.2<br/>CLI Framework"]
    
    E --> E1["wandb<br/>Experiment Tracking"]
    E --> E2["jsonlines<br/>Data Format Support"]
```

Sources: [requirements.txt:1-12]()

## Data Organization

MEND expects data to be organized in a specific directory structure within the repository:

### Expected Data Layout

```mermaid
graph TB
    A["mend/data/"] --> B["WikiText Data<br/>For gen experiments"]
    A --> C["OpenWebText Data<br/>For locality evaluation"]
    A --> D["FEVER Dataset<br/>For fc experiments"]
    A --> E["zsRE Data<br/>For qa experiments"]
    A --> F["Natural Questions<br/>For qa experiments"]
    
    B --> G["Training splits"]
    C --> G
    D --> G
    E --> G
    F --> G
    
    G --> H["Batch Generation"]
    H --> I["Model Training/Editing"]
```

Sources: [README.md:18-22]()

## Multi-Edit Configuration

For experiments involving multiple sequential edits, MEND uses a specific batch sizing convention:

### Batch Size Interpretation

```mermaid
graph LR
    A["data.n_edits=5<br/>batch_size=6<br/>val_batch_size=6"] --> B["Training Batch<br/>6 examples total"]
    A --> C["Validation Batch<br/>6 examples total"]
    
    B --> D["5 Edit Examples<br/>Apply model changes"]
    B --> E["1 Drawdown Example<br/>Measure degradation"]
    
    C --> F["5 Edit Examples<br/>Evaluate edit quality"]
    C --> G["1 Drawdown Example<br/>Evaluate locality preservation"]
    
    D --> H["Edit Loss Computation"]
    E --> I["Locality Loss Computation"]
    F --> J["Edit Performance Metrics"]
    G --> K["Locality Performance Metrics"]
```

Sources: [README.md:45-52]()

## Next Steps

After understanding this overview:

1. **Set up your environment**: Follow the detailed installation guide in [Installation](#2.1)
2. **Run your first experiment**: Use the examples in [Quick Start](#2.2) 
3. **Understand the algorithms**: Learn about the different editing approaches in [Model Editing Algorithms](#4)
4. **Configure experiments**: Explore the configuration system in [Configuration System](#6)
5. **Work with data**: Learn about data management in [Data Management](#7)

The system is designed to be modular and extensible, allowing researchers to experiment with different combinations of algorithms, models, and datasets while maintaining consistent experimental protocols.

Sources: [README.md:1-64]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)

</details>



This guide covers the installation process for MEND (Model Editing Networks using Gradient Decomposition), including all required dependencies and environment setup. This page focuses specifically on the technical installation steps and dependency management. For basic usage examples after installation, see [Quick Start](#2.2). For detailed dependency explanations and troubleshooting, see [Dependencies and Setup](#9.2).

## Prerequisites

MEND requires Python 3.7+ and is built primarily on PyTorch. The system uses several specialized dependencies including custom forks of key libraries that enable functional model editing capabilities.

## Dependency Architecture

The following diagram shows how MEND's dependencies map to core system components:

**MEND Dependency Architecture**
```mermaid
graph TB
    subgraph "Core Framework Dependencies"
        torch["torch<br/>PyTorch Framework"] --> models["Model Implementations<br/>mend/models/"]
        higher["higher (custom fork)<br/>Functional Models"] --> functional["Functional Operations<br/>mend/utils.py"]
        transformers["transformers (custom fork)<br/>Gradient Control"] --> pretrained["Pre-trained Models<br/>config/model/*.yaml"]
    end
    
    subgraph "Configuration & Experiment Management"
        hydra["hydra-core<br/>Configuration System"] --> configs["Configuration Files<br/>config/*.yaml"]
        wandb["wandb<br/>Experiment Tracking"] --> logging["Logging & Metrics<br/>run.py"]
        click["click==7.1.2<br/>CLI Framework"] --> cli["Command Interface<br/>run.py"]
    end
    
    subgraph "NLP & Data Processing"
        spacy["spacy<br/>Text Processing"] --> tokenization["Text Preprocessing<br/>mend/data/"]
        allennlp["allennlp<br/>NLP Toolkit"] --> datasets_proc["Dataset Processing<br/>mend/data/"]
        datasets["datasets<br/>HuggingFace"] --> data_loading["Data Loading<br/>mend/data/"]
        jsonlines["jsonlines<br/>Format Support"] --> data_io["Data I/O<br/>mend/data/"]
    end
    
    subgraph "Numerical Computing"
        numpy["numpy<br/>Array Operations"] --> computations["Numerical Operations<br/>Throughout codebase"]
    end
```

Sources: [requirements.txt:1-12]()

## Installation Process

The installation involves several steps due to custom dependency forks and version constraints:

**Installation Workflow**
```mermaid
graph TD
    start["Start Installation"] --> python_check["Verify Python 3.7+"]
    python_check --> pip_upgrade["Upgrade pip"]
    pip_upgrade --> base_deps["Install Base Dependencies<br/>numpy, torch"]
    
    base_deps --> version_constraint["Install click==7.1.2<br/>(spacy compatibility)"]
    version_constraint --> nlp_deps["Install NLP Dependencies<br/>spacy, allennlp"]
    
    nlp_deps --> custom_higher["Install Custom higher Fork<br/>github.com/eric-mitchell/higher"]
    custom_higher --> custom_transformers["Install Custom transformers Fork<br/>github.com/eric-mitchell/transformers"]
    
    custom_transformers --> remaining_deps["Install Remaining Dependencies<br/>datasets, jsonlines, wandb, hydra-core"]
    remaining_deps --> verify["Verification Tests"]
    
    verify --> success["Installation Complete"]
    verify --> troubleshoot["Troubleshooting<br/>if verification fails"]
    troubleshoot --> custom_higher
```

Sources: [requirements.txt:1-12]()

### Step 1: Environment Setup

Create and activate a virtual environment:
```bash
python -m venv mend-env
source mend-env/bin/activate  # On Windows: mend-env\Scripts\activate
pip install --upgrade pip
```

### Step 2: Install Dependencies

Install all dependencies using the requirements file:
```bash
pip install -r requirements.txt
```

### Critical Installation Notes

**Custom Fork Dependencies**: The installation includes two custom forks that are essential for MEND's functionality:

1. **higher (custom fork)**: Required for in-place functional model operations
   - Source: `git+https://github.com/eric-mitchell/higher@master` [requirements.txt:7]()
   - Enables gradient computation on functionally updated models

2. **transformers (custom fork)**: Required for gradient disabling capabilities  
   - Source: `git+https://github.com/eric-mitchell/transformers@master` [requirements.txt:8]()
   - Provides gradient control for specific model components

**Version Constraints**: The `click==7.1.2` constraint [requirements.txt:4]() is required because spaCy has compatibility issues with `click>=8.0`.

### Step 3: Verification

Verify the installation by checking critical imports:
```bash
python -c "import torch, higher, transformers, hydra, wandb; print('All dependencies imported successfully')"
```

Test MEND-specific functionality:
```bash
python -c "from mend import MEND; print('MEND module loaded successfully')"
```

## System Requirements

| Component | Requirement | Purpose |
|-----------|-------------|---------|
| Python | 3.7+ | Base runtime |
| PyTorch | Latest compatible | Deep learning framework |
| CUDA | Optional, GPU support | Accelerated training |
| Memory | 8GB+ RAM recommended | Model loading and editing |
| Storage | 5GB+ free space | Models and datasets |

## Troubleshooting Common Issues

**Custom Fork Installation Failures**:
- Ensure git is installed and accessible
- Check network connectivity for GitHub access
- Use `--force-reinstall` flag if updating existing installations

**spaCy/click Version Conflicts**:
- The pinned `click==7.1.2` version [requirements.txt:4]() resolves known compatibility issues
- Do not upgrade click beyond this version without testing spaCy functionality

**Higher Library Import Errors**:
- Verify the custom higher fork installed correctly: `pip show higher`
- The package should show source as `git+https://github.com/eric-mitchell/higher`

Sources: [requirements.txt:1-12]()

---

# Page: Quick Start

# Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides simple examples of running MEND with different algorithms and experiments to get you started quickly. For detailed installation instructions, see [Installation](#2.1). For comprehensive configuration options, see [Configuration System](#6).

## Basic Usage Pattern

MEND uses a command-line interface with Hydra configuration management. All experiments follow this basic pattern:

```bash
python -m run +alg=ALGORITHM +experiment=EXPERIMENT +model=MODEL [additional_params]
```

### Essential Command Structure

```mermaid
graph LR
    A["python -m run"] --> B["+alg=ALGORITHM"]
    B --> C["+experiment=EXPERIMENT"]
    C --> D["+model=MODEL"]
    D --> E["data.LOCALITY_SETTING=VALUE"]
    
    B --> B1["mend"]
    B --> B2["efk"]
    B --> B3["enn"]
    B --> B4["ft"]
    
    C --> C1["gen"]
    C --> C2["fc"]
    C --> C3["qa"]
    
    D --> D1["distilgpt2"]
    D --> D2["gpt2"]
    D --> D3["bert-base"]
    D --> D4["bart-base"]
    
    E --> E1["data.wiki_webtext=False"]
    E --> E2["data.zsre_nq=False"]
```

Sources: [README.md:24-44]()

## Algorithm Examples

### MEND Algorithm

Run MEND (gradient decomposition) on text generation with distilGPT-2:

```bash
python -m run +alg=mend +experiment=gen +model=distilgpt2 data.wiki_webtext=False
```

### EFK Algorithm

Run EFK (Knowledge Editor) on fact checking with BERT:

```bash
python -m run +alg=efk +experiment=fc +model=bert-base
```

### ENN Algorithm

Run ENN (Editable Neural Networks) on question answering with BART:

```bash
python -m run +alg=enn +experiment=qa +model=bart-base data.zsre_nq=False
```

### Fine-Tuning Algorithm

Run fine-tuning baseline on text generation:

```bash
python -m run +alg=ft +experiment=gen +model=gpt2 data.wiki_webtext=False
```

Sources: [README.md:26-36]()

## Experiment Types and Model Compatibility

### Algorithm-Experiment-Model Compatibility Matrix

| Algorithm | Text Generation (`gen`) | Fact Checking (`fc`) | Question Answering (`qa`) |
|-----------|------------------------|---------------------|---------------------------|
| `mend`    | GPT-style models       | BERT models         | Seq2seq models           |
| `efk`     | GPT-style models       | BERT models         | Seq2seq models           |
| `enn`     | GPT-style models       | BERT models         | Seq2seq models           |
| `ft`      | GPT-style models       | BERT models         | Seq2seq models           |

### Valid Model Configurations

```mermaid
graph TB
    subgraph "Text Generation (gen)"
        G1["distilgpt2"]
        G2["gpt2"]
        G3["gpt2-medium"]
        G4["gpt2-large"]
    end
    
    subgraph "Fact Checking (fc)"
        F1["bert-base"]
    end
    
    subgraph "Question Answering (qa)"
        Q1["bart-base"]
        Q2["t5-small"]
        Q3["t5-base"]
        Q4["t5-large"]
    end
    
    subgraph "Required Locality Settings"
        L1["data.wiki_webtext=False"]
        L2["data.zsre_nq=False"]
    end
    
    G1 --> L1
    Q1 --> L2
```

Sources: [README.md:35-43]()

## Multi-Edit Configuration

For experiments with multiple edits, configure batch sizing with the `n_edits` parameter:

### 5-Edit Example

```bash
python -m run +alg=mend +experiment=gen +model=distilgpt2 \
    data.n_edits=5 batch_size=6 val_batch_size=6 data.wiki_webtext=False
```

### Multi-Edit Batch Structure

```mermaid
graph LR
    subgraph "Training Batch (batch_size=6)"
        A["Edit Example 1"] --> E["Apply Edits"]
        B["Edit Example 2"] --> E
        C["Edit Example 3"] --> E
        D["Edit Example 4"] --> E
        F["Edit Example 5"] --> E
        G["Drawdown Example"] --> H["Compute Locality Loss"]
    end
    
    subgraph "Configuration Mapping"
        I["data.n_edits=5"] --> J["5 examples for editing"]
        K["batch_size=6"] --> L["1 example for drawdown"]
        M["val_batch_size=6"] --> N["Same structure for validation"]
    end
    
    J --> E
    L --> H
```

**Batch Convention**: Use `batch_size = n_edits + 1` where `n_edits` examples apply model edits and the remaining example computes drawdown for locality evaluation.

Sources: [README.md:45-52]()

## Common Configuration Patterns

### Pattern 1: Standard Single Edit
```bash
# MEND on distilGPT-2
python -m run +alg=mend +experiment=gen +model=distilgpt2 data.wiki_webtext=False

# EFK on BERT fact checking
python -m run +alg=efk +experiment=fc +model=bert-base

# ENN on BART question answering
python -m run +alg=enn +experiment=qa +model=bart-base data.zsre_nq=False
```

### Pattern 2: Multi-Edit Experiments
```bash
# 3-edit experiment
python -m run +alg=mend +experiment=gen +model=gpt2 \
    data.n_edits=3 batch_size=4 val_batch_size=4

# 10-edit experiment
python -m run +alg=mend +experiment=gen +model=gpt2 \
    data.n_edits=10 batch_size=11 val_batch_size=11
```

### Pattern 3: Locality Data Settings

| Model Type | Required Setting | Reason |
|-----------|------------------|--------|
| `distilgpt2` | `data.wiki_webtext=False` | Model was fine-tuned on WikiText |
| `bart-base` | `data.zsre_nq=False` | Prevents training data in locality evaluation |
| Others | Default settings | Use standard locality datasets |

Sources: [README.md:38-43]()

## Next Steps

- For detailed algorithm explanations, see [Model Editing Algorithms](#4)
- For comprehensive configuration options, see [Configuration System](#6)
- For data management details, see [Data Management](#7)
- For advanced multi-edit patterns, see [Multi-Edit Experiments](#8)

Sources: [README.md:24-52]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config/config.yaml](config/config.yaml)

</details>



This document explains the fundamental concepts underlying MEND (Model Editing Networks using Gradient Decomposition), including the system architecture, editing pipeline, and core abstractions. It provides the conceptual foundation needed to understand how model editing works in this framework.

For specific algorithm implementations, see [Model Editing Algorithms](#4). For experiment configurations and datasets, see [Experiments](#5). For detailed configuration options, see [Configuration System](#6).

## Model Editing Fundamentals

Model editing is the task of efficiently updating a pre-trained model's knowledge or behavior without requiring full retraining. MEND addresses this through gradient decomposition, allowing fast, localized updates while preserving overall model performance.

### Key Objectives

| Objective | Description | Implementation |
|-----------|-------------|----------------|
| **Editing Accuracy** | Successfully apply the desired knowledge update | Measured via edit loss on target examples |
| **Locality Preservation** | Maintain performance on unrelated tasks | Evaluated using drawdown on held-out data |
| **Efficiency** | Fast updates without full retraining | Meta-learning and gradient transformation approaches |
| **Scalability** | Handle multiple sequential edits | Batch processing with configurable `n_edits` |

### Edit vs. Locality Trade-off

```mermaid
graph LR
    A["Edit Examples"] --> B["Model Update"]
    C["Locality Examples"] --> D["Drawdown Evaluation"]
    B --> E["Combined Loss"]
    D --> E
    E --> F["cedit * edit_loss + cloc * locality_loss"]
    
    G["Training Batch"] --> H["n_edits Examples"]
    G --> I["1 Drawdown Example"]
    H --> A
    I --> C
```

**Edit-Locality Balance**
- Edit examples: Apply desired knowledge updates
- Locality examples: Prevent catastrophic forgetting
- Loss weighting: `cedit` (edit weight) vs `cloc` (locality weight)

Sources: [README.md:45-52](), [config/config.yaml:16-17]()

## System Architecture

MEND implements a modular architecture supporting multiple algorithms, experiments, and model types through a Hydra-based configuration system.

### Core Component Hierarchy

```mermaid
graph TB
    A["run.py"] --> B["Hydra Configuration"]
    B --> C["Algorithm Selection"]
    B --> D["Experiment Type"]
    B --> E["Model Configuration"]
    
    C --> F["mend/"]
    C --> G["efk/"]
    C --> H["enn/"]
    C --> I["ft/"]
    
    D --> J["gen experiment"]
    D --> K["fc experiment"]
    D --> L["qa experiment"]
    
    E --> M["config/model/"]
    
    F --> N["MendTrainer"]
    G --> O["EfkTrainer"]
    H --> P["EnnTrainer"]
    I --> Q["FtTrainer"]
    
    J --> R["WikiText/OpenWebText"]
    K --> S["FEVER Dataset"]
    L --> T["Natural Questions/zsRE"]
    
    M --> U["GPT Models"]
    M --> V["BERT Models"]
    M --> W["Seq2Seq Models"]
```

**Algorithm-Experiment-Model Compatibility**

| Algorithm | Supported Experiments | Compatible Models |
|-----------|----------------------|-------------------|
| `mend` | `gen`, `fc`, `qa` | All model types |
| `efk` | `gen`, `fc`, `qa` | All model types |
| `enn` | `gen`, `fc`, `qa` | All model types |
| `ft` | `gen`, `fc`, `qa` | All model types |

**Experiment-Model Restrictions**
- `gen`: GPT-style models only
- `fc`: BERT models only  
- `qa`: Seq2seq models only

Sources: [README.md:26-36]()

## Editing Pipeline

The editing pipeline transforms input examples into model parameter updates through algorithm-specific processing.

### Core Editing Flow

```mermaid
graph LR
    A["Edit Batch"] --> B["Tokenization"]
    B --> C["Forward Pass"]
    C --> D["Loss Computation"]
    D --> E["Algorithm Dispatch"]
    
    E --> F["MEND: Gradient Transform"]
    E --> G["EFK: LSTM Conditioning"]
    E --> H["ENN: MAML Updates"]
    E --> I["FT: Fine-tuning"]
    
    F --> J["Parameter Updates"]
    G --> J
    H --> J
    I --> J
    
    J --> K["Updated Model"]
    K --> L["Locality Evaluation"]
```

### Batch Processing Structure

```mermaid
graph TB
    A["batch_size=6"] --> B["n_edits=5"]
    A --> C["drawdown=1"]
    
    B --> D["Edit Examples"]
    C --> E["Locality Examples"]
    
    D --> F["Apply Model Edits"]
    E --> G["Compute Drawdown"]
    
    F --> H["Edit Loss"]
    G --> I["Locality Loss"]
    
    H --> J["Total Loss = cedit * edit_loss + cloc * locality_loss"]
    I --> J
```

**Multi-Edit Configuration**
- `data.n_edits`: Number of edits per batch
- `batch_size`: Total batch size (edits + locality)
- `val_batch_size`: Validation batch size
- Relationship: `batch_size = n_edits + 1` (for single locality example)

Sources: [README.md:45-52](), [config/config.yaml:13-14,49]()

## Algorithm Abstractions

Each algorithm implements a different approach to the model editing problem, sharing common interfaces while using distinct techniques.

### Algorithm Interface Pattern

```mermaid
graph TB
    A["BaseTrainer"] --> B["MendTrainer"]
    A --> C["EfkTrainer"]
    A --> D["EnnTrainer"]
    A --> E["FtTrainer"]
    
    F["edit_step()"] --> G["compute_edit_loss()"]
    G --> H["apply_algorithm()"]
    H --> I["update_parameters()"]
    
    B --> F
    C --> F
    D --> F
    E --> F
```

### Algorithm Characteristics

| Algorithm | Approach | Key Components | Update Method |
|-----------|----------|----------------|---------------|
| **MEND** | Gradient Decomposition | Transform networks, gradient manipulation | Meta-learned parameter updates |
| **EFK** | Conditioning Networks | LSTM conditioner, OneShotLearner | Context-conditioned updates |
| **ENN** | Meta-Learning | First-order MAML approximation | Inner-loop optimization |
| **FT** | Fine-tuning | Locality regularization, optional LoRA | Direct parameter updates |

### Configuration Parameters

Key parameters that control algorithm behavior:

```mermaid
graph LR
    A["edit_lr"] --> B["Edit Learning Rate"]
    C["lr_lr"] --> D["Meta Learning Rate"]
    E["cedit"] --> F["Edit Loss Weight"]
    G["cloc"] --> H["Locality Loss Weight"]
    I["edit_bs"] --> J["Edit Batch Size"]
    K["dropout"] --> L["Regularization"]
```

Sources: [config/config.yaml:1-32]()

## Configuration System

MEND uses Hydra for hierarchical configuration management, enabling flexible composition of algorithms, experiments, and models.

### Configuration Hierarchy

```mermaid
graph TB
    A["config.yaml"] --> B["Algorithm Configs"]
    A --> C["Experiment Configs"]
    A --> D["Model Configs"]
    
    B --> E["config/alg/mend.yaml"]
    B --> F["config/alg/efk.yaml"]
    B --> G["config/alg/enn.yaml"]
    B --> H["config/alg/ft.yaml"]
    
    C --> I["config/experiment/gen.yaml"]
    C --> J["config/experiment/fc.yaml"]
    C --> K["config/experiment/qa.yaml"]
    
    D --> L["config/model/gpt2.yaml"]
    D --> M["config/model/bert-base.yaml"]
    D --> N["config/model/bart-base.yaml"]
```

### Runtime Composition

```mermaid
graph LR
    A["python -m run"] --> B["+alg=mend"]
    B --> C["+experiment=gen"]
    C --> D["+model=distilgpt2"]
    D --> E["data.wiki_webtext=False"]
    
    F["Hydra Resolver"] --> G["Merged Configuration"]
    G --> H["Algorithm Parameters"]
    G --> I["Data Parameters"]
    G --> J["Model Parameters"]
    
    A --> F
    B --> F
    C --> F
    D --> F
    E --> F
```

**Override Patterns**
- `+alg=mend`: Select algorithm configuration
- `+experiment=gen`: Select experiment type
- `+model=distilgpt2`: Select model configuration
- `data.wiki_webtext=False`: Override specific parameters

Sources: [README.md:28](), [config/config.yaml:40-50]()

## Data Pipeline and Locality

The data management system handles multiple datasets and implements locality evaluation to prevent catastrophic forgetting.

### Dataset Selection by Experiment

```mermaid
graph TB
    A["Experiment Type"] --> B["gen"]
    A --> C["fc"]
    A --> D["qa"]
    
    B --> E["WikiText"]
    B --> F["OpenWebText"]
    
    C --> G["FEVER Dataset"]
    
    D --> H["Natural Questions"]
    D --> I["zsRE"]
    
    J["Locality Configuration"] --> K["wiki_webtext flag"]
    J --> L["zsre_nq flag"]
    
    K --> M["Controls WikiText usage"]
    L --> N["Controls NQ vs zsRE"]
```

### Locality Data Sources

| Model Type | Default Locality Data | Override Flag |
|------------|----------------------|---------------|
| `distilgpt2` | WikiText | `data.wiki_webtext=False` |
| `bart-base` | zsRE | `data.zsre_nq=False` |
| General | Natural Questions | Default behavior |

**Locality Rationale**
- Prevents using training data for locality evaluation
- Ensures fair assessment of knowledge preservation
- Model-specific overrides account for pre-training differences

Sources: [README.md:38-43](), [config/config.yaml:46-47]()

---

# Page: Model Editing Algorithms

# Model Editing Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [algs/efk.py](algs/efk.py)
- [algs/enn.py](algs/enn.py)
- [algs/ft.py](algs/ft.py)
- [algs/mend.py](algs/mend.py)

</details>



This document provides a comprehensive overview of the four model editing algorithms implemented in MEND. Each algorithm represents a different approach to efficiently updating neural network parameters to incorporate new knowledge while preserving existing capabilities.

For configuration details of these algorithms, see [Algorithm Configuration](#6.1). For information about running experiments with these algorithms, see [Experiments](#5).

## Algorithm Overview

MEND supports four distinct model editing algorithms, each with different computational requirements, training needs, and performance characteristics:

| Algorithm | Class | Training Required | Approach | Key Strength |
|-----------|-------|------------------|----------|--------------|
| MEND | `MEND` | Yes | Gradient decomposition via learned transforms | Fast inference, gradient-based |
| EFK | `EFK` | Yes | LSTM-conditioned parameter updates | Context-aware conditioning |
| ENN | `ENN` | Yes | First-order MAML meta-learning | Principled meta-learning |
| FT | `FT` | No | Fine-tuning with locality regularization | No training required, simple |

Sources: [algs/mend.py:119-248](), [algs/efk.py:29-118](), [algs/enn.py:13-64](), [algs/ft.py:12-122]()

## Algorithm Architecture

```mermaid
graph TB
    subgraph "EditableModel Base Class"
        EM["EditableModel"]
    end
    
    subgraph "MEND Algorithm"
        MEND_CLASS["MEND(EditableModel)"]
        GT["GradientTransform"]
        HOOKS["hook_model()"]
        
        MEND_CLASS --> GT
        MEND_CLASS --> HOOKS
    end
    
    subgraph "EFK Algorithm" 
        EFK_CLASS["EFK(EditableModel)"]
        OSL["OneShotLearner"]
        LSTM["LSTMConditioner"]
        CP["ConditionedParameter"]
        
        EFK_CLASS --> OSL
        OSL --> LSTM
        OSL --> CP
    end
    
    subgraph "ENN Algorithm"
        ENN_CLASS["ENN(EditableModel)"]
        FOMAML["fomaml_callback"]
        HIGHER["higher.innerloop_ctx"]
        
        ENN_CLASS --> FOMAML
        ENN_CLASS --> HIGHER
    end
    
    subgraph "FT Algorithm"
        FT_CLASS["FT(EditableModel)"]
        LOCALITY["kl_loc_loss"]
        RANK["Low-rank updates"]
        
        FT_CLASS --> LOCALITY
        FT_CLASS --> RANK
    end
    
    EM --> MEND_CLASS
    EM --> EFK_CLASS
    EM --> ENN_CLASS
    EM --> FT_CLASS
```

Sources: [algs/mend.py:119](), [algs/efk.py:29](), [algs/enn.py:13](), [algs/ft.py:12](), [editable_model.py]()

## Core Edit Interface

All algorithms implement the same core interface through the `EditableModel` base class:

```mermaid
graph LR
    subgraph "Edit Process Flow"
        INPUT["batch, condition, detach_history"] --> EDIT["algorithm.edit()"]
        EDIT --> OUTPUT["edited_model, info_dict"]
    end
    
    subgraph "Algorithm-Specific Processing"
        EDIT --> MEND_PROC["MEND: GradientTransform"]
        EDIT --> EFK_PROC["EFK: OneShotLearner"]
        EDIT --> ENN_PROC["ENN: innerloop_ctx"]
        EDIT --> FT_PROC["FT: Fine-tuning loop"]
    end
    
    subgraph "Parameter Updates"
        MEND_PROC --> MEND_UPD["Transformed gradients"]
        EFK_PROC --> EFK_UPD["Conditioned parameters"]
        ENN_PROC --> ENN_UPD["Meta-learned updates"]
        FT_PROC --> FT_UPD["Residual updates"]
    end
    
    MEND_UPD --> OUTPUT
    EFK_UPD --> OUTPUT
    ENN_UPD --> OUTPUT
    FT_UPD --> OUTPUT
```

Sources: [algs/mend.py:180-247](), [algs/efk.py:75-117](), [algs/enn.py:39-63](), [algs/ft.py:70-121]()

## MEND: Gradient Decomposition

The MEND algorithm uses learned gradient transformation networks to decompose gradients into factors that enable efficient parameter updates.

### Core Components

The `MEND` class [algs/mend.py:119-248]() implements gradient decomposition through:

- **`GradientTransform`** [algs/mend.py:26-117](): Neural networks that transform gradient factors
- **Gradient hooks** [hooks.py](): Capture intermediate activations during forward pass
- **Shared vs. parameter-specific transforms**: Configurable via `config.mend.shared`

### Transform Architecture

```mermaid
graph TB
    subgraph "Gradient Capture"
        FORWARD["model(**batch)"] --> HOOKS_CAPTURE["__x__, __delta__ via hooks"]
        HOOKS_CAPTURE --> LOSS["edit_loss_fn()"]
        LOSS --> BACKWARD["loss.backward()"]
    end
    
    subgraph "Gradient Transformation"
        BACKWARD --> GT_INPUT["GradientTransform(x, delta)"]
        GT_INPUT --> MLP1["mlp1(x_input)"]
        GT_INPUT --> MLP2["mlp2(delta_input)"]
        MLP1 --> TRANSFORMED_X["transformed_x"]
        MLP2 --> TRANSFORMED_DELTA["transformed_delta"]
    end
    
    subgraph "Parameter Updates"
        TRANSFORMED_X --> EINSUM["torch.einsum('bi,bj->ji', x, delta)"]
        TRANSFORMED_DELTA --> EINSUM
        EINSUM --> MEAN_GRADS["mean_grads"]
        MEAN_GRADS --> UPDATES["edit_lrs * mean_grads"]
        UPDATES --> NEW_PARAMS["p + updates[n]"]
    end
```

Sources: [algs/mend.py:180-247](), [algs/mend.py:26-117](), [hooks.py]()

## EFK: LSTM-Conditioned Updates

The EFK algorithm conditions parameter updates on context using LSTM encoders and learned conditioning networks.

### Architecture

```mermaid
graph TB
    subgraph "Context Processing"
        CONTEXT_INPUT["condition['input_ids'], condition['attention_mask']"] --> LSTM_COND["LSTMConditioner"]
        LSTM_COND --> EMBEDDING["Embedding layer"]
        EMBEDDING --> LSTM["PytorchSeq2VecWrapper(LSTM)"]
        LSTM --> LINEAR["FeedForward"]
        LINEAR --> CONDITION_VEC["condition vector"]
    end
    
    subgraph "Gradient Processing"
        EDIT_BATCH["batch"] --> FORWARD["model(**batch)"]
        FORWARD --> EDIT_LOSS["edit_loss_fn()"]
        EDIT_LOSS --> GRADS["torch.autograd.grad()"]
    end
    
    subgraph "Parameter Conditioning"
        CONDITION_VEC --> COND_PARAM["ConditionedParameter"]
        GRADS --> COND_PARAM
        COND_PARAM --> CONDITIONERS["torch.nn.Sequential(Linear, Tanh, Linear)"]
        CONDITIONERS --> PARAM_UPDATES["conditioned parameter updates"]
    end
    
    subgraph "Model Update"
        PARAM_UPDATES --> NEW_PARAM["p + params_dict[n] or p + params_dict[n].T"]
        NEW_PARAM --> FUNCTIONAL["make_functional(model)"]
        FUNCTIONAL --> UPDATED_MODEL["updated model"]
    end
```

Sources: [algs/efk.py:75-117](), [algs/efk.py:186-220](), [algs/efk.py:120-184](), [algs/efk.py:222-272]()

## ENN: Meta-Learning Updates

The ENN algorithm uses first-order MAML to learn how to quickly adapt to new tasks through meta-learning.

### Inner Loop Processing

```mermaid
graph TB
    subgraph "MAML Setup"
        MODEL["model"] --> INNER_LOOP["higher.innerloop_ctx()"]
        EDIT_LRS["self.edit_lrs"] --> SGD_OPT["torch.optim.SGD"]
        SGD_OPT --> INNER_LOOP
    end
    
    subgraph "Inner Loop Steps"
        INNER_LOOP --> FMODEL["fmodel, diffopt"]
        FMODEL --> N_STEPS["for edit_step in range(n_edit_steps)"]
        N_STEPS --> FORWARD["_logits(fmodel(**batch))"]
        FORWARD --> LOSS["edit_loss_fn()"]
        LOSS --> STEP["diffopt.step(loss, grad_callback)"]
        STEP --> FOMAML["fomaml_callback() if first_order"]
        FOMAML --> N_STEPS
    end
    
    subgraph "Model Return"
        STEP --> DETACH_CHECK["detach_history?"]
        DETACH_CHECK -->|"True"| NEW_MODEL["model_constructor()"]
        DETACH_CHECK -->|"False"| FMODEL_RETURN["return fmodel"]
        NEW_MODEL --> LOAD_STATE["load_state_dict(fmodel.state_dict())"]
        LOAD_STATE --> RETURN_MODEL["return ENN(model_edited, ...)"]
        FMODEL_RETURN --> RETURN_MODEL
    end
```

Sources: [algs/enn.py:39-63](), [algs/enn.py:9-10]()

## FT: Fine-Tuning with Locality

The FT algorithm performs traditional fine-tuning with optional low-rank constraints and locality regularization to prevent catastrophic forgetting.

### Update Strategy

```mermaid
graph TB
    subgraph "Parameter Setup"
        INNER_PARAMS["config.model.inner_params"] --> RANK_CHECK["config.ft.rank is not None?"]
        RANK_CHECK -->|"True"| LOW_RANK["u @ v decomposition"]
        RANK_CHECK -->|"False"| FULL_RANK["torch.zeros_like(p)"]
        LOW_RANK --> OPT_PARAMS["optimization parameters"]
        FULL_RANK --> OPT_PARAMS
    end
    
    subgraph "Edit Loop"
        OPT_PARAMS --> OPTIMIZER["torch.optim[config.ft.opt]"]
        OPTIMIZER --> EDIT_STEPS["for edit_step in range(max_edit_steps)"]
        EDIT_STEPS --> RESIDUALS["compute residuals"]
        RESIDUALS --> EDITED_PARAMS["p + residuals[n]"]
        EDITED_PARAMS --> EDIT_LOSS["_edit_loss()"]
    end
    
    subgraph "Loss Computation"
        EDIT_LOSS --> L_EDIT["edit_loss_fn()"]
        EDIT_LOSS --> LOCALITY_CHECK["locality.enabled?"]
        LOCALITY_CHECK -->|"True"| L_LOC["kl_loc_loss()"]
        LOCALITY_CHECK -->|"False"| NO_LOC["l_loc = nan"]
        L_EDIT --> COMBINED["l_loc + cedit * l_edit"]
        L_LOC --> COMBINED
        NO_LOC --> COMBINED
    end
    
    subgraph "Update Step"
        COMBINED --> BACKWARD["loss.backward()"]
        BACKWARD --> CLIP["grad_clip"]
        CLIP --> OPT_STEP["optimizer.step()"]
        OPT_STEP --> ACC_CHECK["acc == 1.0?"]
        ACC_CHECK -->|"False"| EDIT_STEPS
        ACC_CHECK -->|"True"| DONE["break"]
    end
```

Sources: [algs/ft.py:70-121](), [algs/ft.py:28-47](), [losses.py]()

## Algorithm Selection Guide

| Use Case | Recommended Algorithm | Rationale |
|----------|----------------------|-----------|
| Fast inference, trained hypernetwork | MEND | Minimal inference overhead after training |
| Context-dependent edits | EFK | LSTM conditioning provides context awareness |
| Principled meta-learning | ENN | MAML provides theoretical guarantees |
| No training budget | FT | Works out-of-the-box, no hypernetwork training |
| Large-scale deployment | MEND or EFK | Trainable components amortize cost |
| Experimental/prototyping | FT | Simplest to configure and run |

Sources: [algs/mend.py](), [algs/efk.py](), [algs/enn.py](), [algs/ft.py]()

---

# Page: MEND Algorithm

# MEND Algorithm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [algs/mend.py](algs/mend.py)
- [config/alg/mend.yaml](config/alg/mend.yaml)

</details>



This document covers the MEND (Model Editing Networks using Gradient Decomposition) algorithm implementation, including the gradient transformation network architecture, parameter update mechanisms, and configuration options. For information about other editing algorithms, see [EFK Algorithm](#4.2), [ENN Algorithm](#4.3), and [Fine-Tuning Algorithm](#4.4).

## Algorithm Overview

MEND performs model editing by learning to transform gradients through a neural network before applying parameter updates. Instead of directly applying gradients computed from edit examples, MEND uses a `GradientTransform` network to modify these gradients, enabling more effective and targeted parameter updates.

The algorithm operates by:
1. Computing gradients on edit examples using the base model
2. Decomposing gradients into factors `u` and `v` through model hooks
3. Transforming these factors using learned neural networks
4. Reconstructing modified gradients and applying them as parameter updates

**MEND Algorithm Architecture**
```mermaid
graph TB
    A[Edit_Batch] --> B[Base_Model_Forward]
    B --> C[Loss_Computation]
    C --> D[Gradient_Computation]
    
    D --> E[Hook_System]
    E --> F["u_factors (__x__)"]
    E --> G["v_factors (__delta__)"]
    
    F --> H[GradientTransform]
    G --> H
    
    H --> I[MLP1_u_transform]
    H --> J[MLP2_v_transform]
    
    I --> K[Transformed_u]
    J --> L[Transformed_v]
    
    K --> M["torch.einsum('bi,bj->ji')"]
    L --> M
    
    M --> N[Mean_Gradients]
    N --> O[Parameter_Updates]
    O --> P[Edited_Model]
    
    style H fill:#e1f5fe
    style M fill:#f3e5f5
    style P fill:#e8f5e8
```

Sources: [algs/mend.py:119-248](), [algs/mend.py:26-117]()

## Core Components

### GradientTransform Network

The `GradientTransform` class implements the core gradient transformation mechanism. It accepts two input vectors `u` and `v` representing gradient decomposition factors and outputs transformed versions of these factors.

**GradientTransform Configuration Options**
| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `combine` | bool | Use single network for both inputs | true |
| `one_sided` | bool | Transform only larger dimension | false |
| `x_only` | bool | Transform only u factors | false |
| `delta_only` | bool | Transform only v factors | false |
| `norm` | bool | Apply input normalization | true |
| `shared` | bool | Share networks across parameter shapes | true |

**GradientTransform Architecture**
```mermaid
graph TB
    subgraph Input_Processing
        A[u_input] --> B[Normalization]
        C[v_input] --> D[Normalization]
        B --> E[u_normalized]
        D --> F[v_normalized]
    end
    
    subgraph Network_Selection
        G[cfg.combine] --> H{Combine_Mode}
        H -->|True| I[combined_net]
        H -->|False| J[separate_nets]
        
        J --> K[mlp1_x_net]
        J --> L[mlp2_delta_net]
    end
    
    subgraph Transform_Application
        E --> M[MlpClass]
        F --> M
        I --> M
        K --> N[x_transform]
        L --> O[delta_transform]
        M --> P[combined_output]
        P --> Q[split_outputs]
    end
    
    N --> R[transformed_u]
    O --> S[transformed_v]
    Q --> R
    Q --> S
    
    style M fill:#e1f5fe
    style H fill:#fff3e0
    style R fill:#e8f5e8
    style S fill:#e8f5e8
```

The network supports several architectural variants:
- **Combined mode**: Single MLP processes concatenated inputs [algs/mend.py:54-56]()
- **Separate mode**: Independent MLPs for each input type [algs/mend.py:72-73]()
- **One-sided mode**: Transform only the larger dimension [algs/mend.py:63-67]()

Sources: [algs/mend.py:26-117](), [config/alg/mend.yaml:8-21]()

### MEND Class Implementation

The `MEND` class extends `EditableModel` and orchestrates the entire editing process. It manages gradient transforms for each editable parameter and coordinates the edit execution.

**MEND Class Structure**
```mermaid
graph TB
    subgraph MEND_Initialization
        A[model] --> B[hook_model]
        C[config.model.inner_params] --> B
        B --> D[model.handles]
        
        E[config.mend.shared] --> F{Shared_Mode}
        F -->|True| G[shape_dict_grouping]
        F -->|False| H[per_parameter_transforms]
        
        G --> I["ModuleDict[str(tuple(shape))]"]
        H --> J["ModuleDict[name.replace('.', '#')]"]
    end
    
    subgraph Edit_Execution
        K[edit_batch] --> L[model_forward]
        L --> M[loss_backward]
        M --> N[gradient_capture]
        
        N --> O["p.__x__, p.__delta__"]
        O --> P[mend_transforms]
        P --> Q[transformed_factors]
        
        Q --> R["torch.einsum('bi,bj->targ')"]
        R --> S[mean_grads]
        S --> T[parameter_updates]
        T --> U[edited_model]
    end
    
    style B fill:#e1f5fe
    style P fill:#f3e5f5
    style U fill:#e8f5e8
```

Key methods and their responsibilities:

| Method | Purpose | Lines |
|--------|---------|-------|
| `__init__` | Initialize transforms and hooks | 124-154 |
| `edit` | Perform single edit operation | 180-247 |
| `outer_parameters` | Return trainable parameters | 177-178 |
| `get_shape` | Handle model-specific shape conventions | 120-122 |

Sources: [algs/mend.py:119-248](), [algs/mend.py:131-133]()

## Configuration System

MEND uses hierarchical configuration through the `config.mend` section. The configuration controls both the gradient transform architecture and the editing behavior.

**Core Configuration Parameters**
```yaml
mend:
  one_sided: false     # Transform only larger dimension
  n_hidden: 1          # Number of hidden layers
  hidden_dim: null     # Hidden layer dimension (auto if null)
  init: id             # Weight initialization scheme
  norm: true           # Apply input normalization
  combine: true        # Use single combined network
  x_only: false        # Transform only u factors
  delta_only: false    # Transform only v factors
  act: relu            # Activation function
  rank: 1920           # Low-rank approximation rank
  mlp_class: IDMLP     # MLP implementation class
  shared: true         # Share transforms across shapes
```

**Configuration Validation**
The system enforces mutual exclusivity between certain options [algs/mend.py:33-34]():
- `combine` cannot be used with `one_sided`, `x_only`, or `delta_only`

Sources: [config/alg/mend.yaml:8-21](), [algs/mend.py:33-34]()

## Edit Process Flow

The MEND edit process involves several coordinated steps that transform gradients and apply parameter updates.

**Complete Edit Process**
```mermaid
graph TB
    subgraph Input_Validation
        A[edit_batch] --> B[forward_pass]
        B --> C[edit_loss_fn]
        C --> D[loss.backward]
    end
    
    subgraph Gradient_Capture
        D --> E[model_hooks]
        E --> F["parameter.__x__"]
        E --> G["parameter.__delta__"]
    end
    
    subgraph Transform_Application
        H[config.mend.shared] --> I{Shared_Transforms}
        I -->|True| J["mend[str(tuple(shape))]"]
        I -->|False| K["mend[name.replace('.', '#')]"]
        
        F --> L[gradient_transform]
        G --> L
        J --> L
        K --> L
        L --> M[transformed_factors]
    end
    
    subgraph Update_Computation
        M --> N["torch.einsum()"]
        N --> O[mean_grads]
        O --> P[edit_lrs_multiplication]
        P --> Q[parameter_updates]
    end
    
    subgraph Model_Update
        Q --> R[make_functional]
        R --> S[update_params]
        S --> T[edited_model]
        T --> U{detach_history}
        U -->|True| V[new_model_instance]
        U -->|False| W[functional_model]
    end
    
    style L fill:#e1f5fe
    style N fill:#f3e5f5
    style T fill:#e8f5e8
```

**Key Implementation Details:**

1. **Gradient Decomposition**: The hook system captures `__x__` and `__delta__` factors during backpropagation [algs/mend.py:194-201]()

2. **Einstein Summation**: Gradients are reconstructed using `torch.einsum` with model-specific patterns [algs/mend.py:204-211]():
   - GPT2 models: `"bi,bj->ij"` 
   - Other models: `"bi,bj->ji"`

3. **Learning Rate Application**: Each parameter gets its own learnable edit rate [algs/mend.py:227]()

4. **Functional Updates**: Uses the `higher` library to create functional model copies [algs/mend.py:230-240]()

Sources: [algs/mend.py:180-247](), [algs/mend.py:204-211]()

## Implementation Features

### Normalization System

MEND includes an online normalization system that tracks running statistics of gradient factors during training [algs/mend.py:85-102]():

```python
# Running statistics buffers
self.register_buffer("u_mean", torch.full((x_dim,), float("nan")))
self.register_buffer("u_std", torch.full((x_dim,), float("nan")))
# Update mechanism using Welford's algorithm
self.u_mean, self.u_s = update_counter(u_[idx], self.u_mean, self.u_s, self.k)
```

### Shared Transform Architecture

When `shared: true`, MEND groups parameters by shape and uses a single transform per shape group [algs/mend.py:135-151]():

**Shared Transform Mapping**
```mermaid
graph TB
    subgraph Parameter_Grouping
        A["transformer.h.0.mlp.c_fc.weight"] --> B["shape: (768, 3072)"]
        C["transformer.h.1.mlp.c_fc.weight"] --> B
        D["transformer.h.0.mlp.c_proj.weight"] --> E["shape: (3072, 768)"]
        F["transformer.h.1.mlp.c_proj.weight"] --> E
    end
    
    subgraph Transform_Assignment
        B --> G["GradientTransform(768, 3072, n_modes=2)"]
        E --> H["GradientTransform(3072, 768, n_modes=2)"]
    end
    
    subgraph Mode_Selection
        G --> I["param_idx for mode selection"]
        H --> J["param_idx for mode selection"]
    end
    
    style G fill:#e1f5fe
    style H fill:#e1f5fe
    style I fill:#fff3e0
    style J fill:#fff3e0
```

This architecture reduces memory usage and enables parameter sharing across layers with identical shapes.

Sources: [algs/mend.py:135-151](), [algs/mend.py:192-196]()

---

# Page: EFK Algorithm

# EFK Algorithm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [algs/efk.py](algs/efk.py)
- [config/alg/efk.yaml](config/alg/efk.yaml)

</details>



## Purpose and Scope

This document covers the EFK (Editing Factual Knowledge) algorithm implementation in MEND, which provides a one-shot learning approach to model editing using LSTM-based conditioning and parameter transformations. The EFK algorithm enables fast editing of factual knowledge in language models by learning to transform gradients based on input context.

For information about other model editing algorithms, see [MEND Algorithm](#4.1), [ENN Algorithm](#4.3), and [Fine-Tuning Algorithm](#4.4). For configuration details, see [Algorithm Configuration](#6.1).

## Algorithm Overview

The EFK algorithm implements the approach from "Editing Factual Knowledge in Language Models" by De Cao et al. (2021). It uses a meta-learning framework where an LSTM conditioner processes the edit context to generate parameter updates for the base model.

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `OneShotLearner` | Meta-learning network that generates parameter updates | [algs/efk.py:222-271]() |
| `LSTMConditioner` | Processes input context to generate conditioning vectors | [algs/efk.py:186-219]() |
| `ConditionedParameter` | Transforms gradients using conditioning | [algs/efk.py:120-183]() |
| `EFK` | Main algorithm class coordinating the editing process | [algs/efk.py:29-117]() |

**EFK Algorithm Architecture**
```mermaid
graph TB
    subgraph "EFK Model Editing Pipeline"
        A["input_ids"] --> B["LSTMConditioner"]
        C["attention_mask"] --> B
        B --> D["condition_vector"]
        
        E["edit_batch"] --> F["model.forward()"]
        F --> G["edit_loss"]
        G --> H["torch.autograd.grad()"]
        H --> I["parameter_gradients"]
        
        D --> J["ConditionedParameter"]
        I --> J
        J --> K["transformed_gradients"]
        
        K --> L["model.update_params()"]
        L --> M["edited_model"]
    end
    
    subgraph "OneShotLearner Components"
        N["embedding"] --> B
        O["lstm"] --> B
        P["linear"] --> B
        
        Q["param2conditioner_map"] --> J
        R["conditioners ModuleDict"] --> J
    end
```

Sources: [algs/efk.py:75-117](), [algs/efk.py:222-271]()

## Core Components Architecture

The EFK implementation consists of four main classes that work together to perform model editing:

**EFK Class Structure**
```mermaid
graph TB
    subgraph "EFK Class Hierarchy"
        A["EditableModel"] --> B["EFK"]
        B --> C["editor: OneShotLearner"]
        B --> D["model: base_model"]
        B --> E["config: model_config"]
        B --> F["model_constructor: callable"]
    end
    
    subgraph "OneShotLearner Structure"
        G["OneShotLearner"] --> H["condition: LSTMConditioner"]
        G --> I["conditioners: ModuleDict"]
        G --> J["param2conditioner_map: dict"]
        
        I --> K["ConditionedParameter instances"]
    end
    
    subgraph "Model Support"
        L["BertClassifier"] --> M["embeddings.word_embeddings"]
        N["BartForConditionalGeneration"] --> O["model.shared"]
        P["T5ForConditionalGeneration"] --> Q["shared"]
        R["GPT models"] --> S["transformer.wte"]
    end
    
    C --> G
    M --> G
    O --> G
    Q --> G
    S --> G
```

Sources: [algs/efk.py:29-48](), [algs/efk.py:34-42]()

The `EFK` class initialization automatically extracts embeddings from different model types and creates the `OneShotLearner` editor:

| Model Type | Embedding Source | Line Reference |
|------------|------------------|----------------|
| `BertClassifier` | `model.embeddings.word_embeddings.weight.data` | [algs/efk.py:35]() |
| `BartForConditionalGeneration` | `model.model.shared.weight.data` | [algs/efk.py:37]() |
| `T5ForConditionalGeneration` | `model.shared.weight.data` | [algs/efk.py:39]() |
| GPT models | `model.transformer.wte.weight.data` | [algs/efk.py:41]() |

## OneShotLearner Implementation

The `OneShotLearner` is the core meta-learning component that generates parameter updates. It creates a mapping from model parameters to conditioner modules and uses an LSTM to process the conditioning input.

**OneShotLearner Parameter Mapping**
```mermaid
graph LR
    subgraph "Parameter Mapping Process"
        A["model.named_parameters()"] --> B["include_set filter"]
        B --> C["param2conditioner_map"]
        C --> D["parameter_name.replace('.', '_') + '_conditioner'"]
        
        E["ConditionedParameter"] --> F["conditioners ModuleDict"]
        D --> F
    end
    
    subgraph "Forward Pass"
        G["inputs"] --> H["LSTMConditioner"]
        I["masks"] --> H
        H --> J["condition_vector"]
        
        K["grads"] --> L["conditioners[param_name]"]
        J --> L
        L --> M["transformed_gradients"]
    end
```

Sources: [algs/efk.py:236-252](), [algs/efk.py:263-271]()

The conditioner mapping transforms parameter names to avoid conflicts with PyTorch module naming:

```python
self.param2conditioner_map = {
    n: "{}_conditioner".format(n).replace(".", "_")
    for n, p in model.named_parameters()
    if n in include_set
}
```

## Parameter Conditioning System

The `ConditionedParameter` class transforms gradients using conditioning vectors. It supports both 2D (weight matrices) and 1D (bias vectors) parameters with different conditioning strategies.

**ConditionedParameter Architecture**
```mermaid
graph TB
    subgraph "2D Parameter Conditioning"
        A["condition_vector"] --> B["Linear(condition_dim, hidden_dim)"]
        B --> C["Tanh()"]
        C --> D["Linear(hidden_dim, 2*(rows+cols)+1)"]
        D --> E["split into components"]
        
        E --> F["conditioner_cola"]
        E --> G["conditioner_rowa"] 
        E --> H["conditioner_colb"]
        E --> I["conditioner_rowb"]
        E --> J["conditioner_norm"]
        
        G --> K["rowa.softmax().T @ cola"]
        F --> K
        I --> L["rowb.softmax().T @ colb"] 
        H --> L
        
        K --> M["a matrix"]
        L --> N["b matrix"]
        J --> O["scale factor"]
        
        P["gradient"] --> Q["scale * (grad * a + b)"]
        M --> Q
        N --> Q
        O --> Q
    end
    
    subgraph "1D Parameter Conditioning"
        R["condition_vector"] --> S["Linear layers"]
        S --> T["a, b, norm vectors"]
        U["gradient"] --> V["scale * (grad * a + b)"]
        T --> V
    end
```

Sources: [algs/efk.py:126-143](), [algs/efk.py:148-183]()

The conditioning formula varies based on parameter shape:
- **2D parameters**: `max_scale * norm.sigmoid() * (grad * a + b)` where `a` and `b` are derived from row/column conditioners
- **1D parameters**: `max_scale * norm.sigmoid() * (grad * a + b)` where `a` and `b` are direct vectors

## LSTM Conditioning Network

The `LSTMConditioner` processes input sequences to generate conditioning vectors for parameter transformation:

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `embedding` | Token embedding lookup | `vocab_dim=30522, embedding_dim=768` |
| `lstm` | Bidirectional sequence processing | `hidden_dim=256, bidirectional=True` |
| `linear` | Conditioning vector generation | `output_dim=1024` |

**LSTM Conditioning Flow**
```mermaid
graph LR
    subgraph "LSTMConditioner Processing"
        A["input_ids"] --> B["embedding(inputs)"]
        C["attention_mask"] --> D["lstm(embeddings, masks)"]
        B --> D
        D --> E["linear(lstm_output)"]
        E --> F["condition_vector (1024-dim)"]
    end
    
    subgraph "Architecture Details"
        G["PytorchSeq2VecWrapper"] --> H["LSTM(bidirectional=True)"]
        H --> I["hidden_dim * 2 output"]
        I --> J["FeedForward layer"]
        J --> K["Tanh activation"]
        K --> L["output_dim vector"]
    end
```

Sources: [algs/efk.py:186-219](), [algs/efk.py:202-216]()

## Edit Process Flow

The editing process in EFK follows a gradient-based meta-learning approach where the OneShotLearner generates parameter updates based on the edit context and computed gradients.

**Complete Edit Pipeline**
```mermaid
graph TB
    subgraph "Edit Process (EFK.edit)"
        A["edit_batch"] --> B["model(**batch)"]
        B --> C["_logits(outputs)"]
        C --> D["edit_loss_fn(outputs, labels)"]
        D --> E["loss['nll']"]
        
        F["config.model.inner_params"] --> G["_inner_params filter"]
        G --> H["torch.autograd.grad(loss, params)"]
        E --> H
        H --> I["parameter_gradients"]
        
        J["condition input_ids"] --> K["editor(inputs, masks, grads)"]
        L["condition attention_mask"] --> K
        I --> K
        K --> M["params_dict"]
        
        N["make_functional(model)"] --> O["edited_model.update_params"]
        M --> P["new_param(n, p)"]
        P --> O
        O --> Q["functionally_edited_model"]
        
        R["detach_history flag"] --> S{Create new model?}
        Q --> S
        S -->|Yes| T["model_constructor()"]
        S -->|No| U["return functional model"]
        T --> V["new_model.load_state_dict"]
        Q --> V
        V --> W["EFK(new_model, config, constructor, editor)"]
        U --> X["EFK(functional_model, config, constructor, editor)"]
    end
```

Sources: [algs/efk.py:75-117](), [algs/efk.py:89-110]()

The parameter update logic handles different matrix orientations automatically:

```python
def new_param(n, p):
    if n not in params_dict:
        return p
    
    if p.shape[0] == params_dict[n].shape[0]:
        return p + params_dict[n]
    else:
        return p + params_dict[n].T
```

## Configuration

The EFK algorithm uses minimal configuration compared to other algorithms:

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `alg` | `"efk"` | Algorithm identifier |
| `train_base` | `False` | Whether to train base model parameters |
| `lr` | `1e-5` | Learning rate for editor parameters |

**Configuration Structure**
```mermaid
graph LR
    subgraph "EFK Configuration"
        A["config/alg/efk.yaml"] --> B["alg: efk"]
        A --> C["train_base: False"]
        A --> D["lr: 1e-5"]
        
        E["model.inner_params"] --> F["List of parameter names"]
        F --> G["transformer.h.*.mlp.c_fc.weight"]
        F --> H["transformer.h.*.mlp.c_proj.weight"]
    end
    
    subgraph "Runtime Parameters"
        I["vocab_dim"] --> J["Model vocabulary size"]
        K["embedding_dim"] --> L["Token embedding dimension"]
        M["condition_dim"] --> N["LSTM output dimension (1024)"]
        O["max_scale"] --> P["Parameter update scaling (1.0)"]
    end
```

Sources: [config/alg/efk.yaml:1-6](), [algs/efk.py:43-47]()

The algorithm automatically infers most parameters from the base model configuration, requiring minimal manual tuning. The `inner_params` specification determines which model parameters are subject to editing, typically focusing on MLP layers in transformer blocks.

---

# Page: ENN Algorithm

# ENN Algorithm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [algs/enn.py](algs/enn.py)
- [config/alg/enn.yaml](config/alg/enn.yaml)

</details>



This document covers the Editable Neural Networks (ENN) algorithm implementation in MEND. ENN uses a meta-learning approach based on first-order Model-Agnostic Meta-Learning (MAML) to enable fast model editing through gradient-based optimization.

For information about other model editing algorithms, see [MEND Algorithm](#4.1), [EFK Algorithm](#4.2), and [Fine-Tuning Algorithm](#4.4).

## Algorithm Overview

The ENN algorithm treats model editing as a few-shot learning problem, where the model learns to quickly adapt to new information through inner loop gradient updates. It leverages the `higher` library to implement differentiable optimization, allowing gradients to flow through the editing process during meta-training.

The core approach involves:
- **Inner Loop Updates**: Apply SGD steps to specific model parameters using edit data
- **Learnable Learning Rates**: Use parameterized learning rates for each edited parameter
- **First-Order Approximation**: Optional FOMAML for computational efficiency
- **Gradient Flow Control**: Maintain or detach computational graphs based on requirements

**Algorithm Flow Diagram**
```mermaid
graph TB
    A["Edit Batch Input"] --> B["Initialize SGD Optimizer"]
    B --> C["higher.innerloop_ctx()"]
    C --> D["For n_edit_steps:"]
    D --> E["Forward Pass: _logits(fmodel(**batch))"]
    E --> F["Compute Loss: edit_loss_fn(output, labels)"]
    F --> G["Apply Gradient: diffopt.step(loss)"]
    G --> H{"grad_callback Applied"}
    H -->|"first_order=True"| I["fomaml_callback: Detach Gradients"]
    H -->|"first_order=False"| J["Full Gradient Flow"]
    I --> K["Next Edit Step or Complete"]
    J --> K
    K --> D
    K --> L["Return Edited Model"]
```

Sources: [algs/enn.py:39-63]()

## Core Components

### ENN Class

The `ENN` class extends `EditableModel` and implements the meta-learning editing approach:

| Component | Type | Purpose |
|-----------|------|---------|
| `edit_lrs` | `nn.Parameter` | Learnable learning rates for inner parameters |
| `edit_loss_fn` | Function | Loss function for computing edit gradients |
| `grad_callback` | Function | Controls gradient flow (FOMAML vs full gradients) |
| `model` | Model | Base model to be edited |

**Class Architecture Diagram**
```mermaid
graph TB
    subgraph "ENN Class Structure"
        A["ENN"] --> B["EditableModel"]
        A --> C["edit_lrs: nn.Parameter"]
        A --> D["edit_loss_fn: Function"]
        A --> E["grad_callback: Function"]
        A --> F["model: Base Model"]
        
        C --> G["Per-parameter Learning Rates"]
        D --> H["Edit Loss Computation"]
        E --> I["fomaml_callback() or Identity"]
        F --> J["Inner Parameters for Editing"]
    end
    
    subgraph "Key Methods"
        K["__init__()"] --> L["Initialize Learning Rates"]
        M["edit()"] --> N["higher.innerloop_ctx()"]
        O["outer_parameters()"] --> P["Return Trainable Parameters"]
    end
    
    A --> K
    A --> M
    A --> O
```

Sources: [algs/enn.py:13-25]()

### FOMAML Implementation

The first-order approximation is implemented through the `fomaml_callback` function:

```python
def fomaml_callback(all_grads):
    return [g.detach() if g is not None else None for g in all_grads]
```

This callback detaches gradients during inner loop updates, preventing second-order gradient computation for computational efficiency.

**Gradient Flow Control**
```mermaid
graph LR
    A["Inner Loop Gradients"] --> B{"first_order Config"}
    B -->|"True"| C["fomaml_callback()"]
    B -->|"False"| D["Identity Function"]
    C --> E["Detached Gradients"]
    D --> F["Full Gradient Flow"]
    E --> G["First-Order MAML"]
    F --> H["Full MAML"]
```

Sources: [algs/enn.py:9-10](), [algs/enn.py:24]()

## Configuration Options

The ENN algorithm supports several configuration parameters defined in the configuration system:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `enn.first_order` | `False` | Enable first-order MAML approximation |
| `enn.n_edit_steps` | `1` | Number of inner loop gradient steps |
| `edit_lr` | Algorithm-specific | Base learning rate for edits |
| `model.inner_params` | Model-specific | List of parameter names to edit |

**Configuration Hierarchy**
```mermaid
graph TB
    A["config/alg/enn.yaml"] --> B["alg: enn"]
    A --> C["train_base: True"]
    A --> D["enn.first_order: False"]
    A --> E["enn.n_edit_steps: 1"]
    
    F["Runtime Config"] --> G["edit_lr per parameter"]
    F --> H["model.inner_params list"]
    F --> I["no_grad_layers (optional)"]
    
    B --> J["Algorithm Selection"]
    D --> K["Gradient Computation Mode"]
    E --> L["Inner Loop Iterations"]
    G --> M["Learnable Learning Rates"]
    H --> N["Target Parameters"]
```

Sources: [config/alg/enn.yaml:1-8](), [algs/enn.py:17-18]()

## Implementation Details

### Edit Process

The `edit` method implements the core editing logic using the `higher` library:

1. **Optimizer Setup**: Creates SGD optimizer for inner parameters
2. **Higher Context**: Establishes differentiable optimization context
3. **Inner Loop**: Performs gradient steps on edit data
4. **Model Return**: Returns edited model with optional history detachment

**Edit Method Flow**
```mermaid
graph TB
    A["edit(batch, condition, detach_history)"] --> B["torch.optim.SGD()"]
    B --> C["Override LR with edit_lrs"]
    C --> D["higher.innerloop_ctx()"]
    D --> E["copy_initial_weights=False"]
    D --> F["track_higher_grads=self.training"]
    D --> G["in_place=True"]
    
    E --> H["For n_edit_steps:"]
    H --> I["fmodel(**batch)"]
    I --> J["_logits(output)"]
    J --> K["edit_loss_fn(output, labels)"]
    K --> L["diffopt.step(loss, grad_callback)"]
    L --> H
    
    L --> M{"detach_history?"}
    M -->|"True"| N["model_constructor()"]
    M -->|"False"| O["Return fmodel directly"]
    N --> P["load_state_dict(fmodel.state_dict())"]
    P --> Q["New ENN Instance"]
    O --> Q
```

Sources: [algs/enn.py:39-63]()

### Parameter Management

The `outer_parameters` method controls which parameters are updated during meta-training:

- **Standard Mode**: Returns all model parameters plus learning rates
- **Layer Restriction**: When `no_grad_layers` is set, excludes early layers from updates
- **Learning Rate Parameters**: Always includes `edit_lrs` in outer parameters

Sources: [algs/enn.py:26-34]()

## Usage Patterns

### Integration with Training

ENN integrates with the broader MEND training system through:

- **Meta-Training**: Outer loop optimizes `edit_lrs` and model parameters
- **Edit Evaluation**: Inner loop applies edits for evaluation
- **Gradient Flow**: Maintains differentiability for meta-learning

### Model Compatibility

ENN works with models that expose named parameters matching `model.inner_params` configuration. Common patterns include:

- **Transformer Layers**: Editing specific attention or MLP layers
- **Parameter Targeting**: Focus on task-relevant model components
- **Gradient Efficiency**: Balance between edit effectiveness and computational cost

Sources: [algs/enn.py:40-41](), [algs/enn.py:66-106]()

---

# Page: Fine-Tuning (FT) Algorithm

# Fine-Tuning (FT) Algorithm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [algs/ft.py](algs/ft.py)
- [config/alg/ft.yaml](config/alg/ft.yaml)

</details>



This document covers the Fine-Tuning (FT) algorithm implementation in MEND, which provides a conservative model editing approach through gradient-based parameter updates with optional low-rank adaptation and locality preservation. For information about other model editing algorithms, see [MEND Algorithm](#4.1), [EFK Algorithm](#4.2), and [ENN Algorithm](#4.3).

## Algorithm Overview

The FT algorithm implements direct fine-tuning of model parameters to incorporate new knowledge while preserving existing capabilities. Unlike other algorithms in MEND, FT does not require training a separate editing network and instead directly optimizes model parameters through gradient descent.

### Key Features

| Feature | Description |
|---------|-------------|
| **No Training Required** | Operates directly on pre-trained models without meta-learning |
| **Low-Rank Adaptation** | Optional parameter-efficient editing via rank decomposition |
| **Locality Preservation** | Prevents catastrophic forgetting through KL divergence regularization |
| **Conservative Editing** | Early stopping when target accuracy is achieved |
| **Multiple Optimizers** | Supports various PyTorch optimizers (default: RMSprop) |

Sources: [algs/ft.py:12-25](), [config/alg/ft.yaml:1-18]()

## FT Class Architecture

```mermaid
graph TB
    subgraph "FT Class Structure"
        FT["FT(EditableModel)"] --> init["__init__(model, config, model_constructor, edit_loss_fn)"]
        FT --> edit_loss["_edit_loss(model, p0, p_edited, edit_batch)"]
        FT --> edit["edit(batch, condition, detach_history)"]
        FT --> accuracy["accuracy(output, labels)"]
        FT --> edit_status["_edit_status(step, loss, l_edit, l_loc, acc, res_p)"]
    end
    
    subgraph "Dependencies"
        higher["higher.patch.monkeypatch"]
        kl_loc_loss["kl_loc_loss"]
        EditableModel["EditableModel"]
        torch_optim["torch.optim"]
    end
    
    subgraph "Configuration"
        ft_config["config.ft.*"]
        model_config["config.model.inner_params"]
        edit_lr["config.edit_lr"]
    end
    
    init --> EditableModel
    init --> kl_loc_loss
    edit --> higher
    edit --> torch_optim
    edit_loss --> kl_loc_loss
    
    edit --> ft_config
    edit --> model_config
    edit --> edit_lr
```

Sources: [algs/ft.py:12-121]()

## Configuration Parameters

The FT algorithm is configured through the `ft` section in the configuration hierarchy:

### Core Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `verbose` | bool | false | Print editing progress information |
| `max_edit_steps` | int | 100 | Maximum optimization steps |
| `time_limit` | float | null | Maximum editing time in seconds |
| `rank` | int | null | Low-rank adaptation rank (null = full-rank) |
| `opt` | str | "RMSprop" | PyTorch optimizer class name |
| `init_std` | float | 0.01 | Standard deviation for low-rank initialization |

### Locality Configuration

| Parameter | Path | Default | Description |
|-----------|------|---------|-------------|
| `enabled` | `ft.locality.enabled` | false | Enable locality preservation |
| `oracle` | `ft.locality.oracle` | true | Use oracle locality data |
| `cedit` | `ft.locality.cedit` | 1e-2 | Edit loss coefficient |
| `batch_size` | `ft.locality.batch_size` | 1 | Locality batch size |

Sources: [config/alg/ft.yaml:1-18]()

## Low-Rank Adaptation

When `config.ft.rank` is specified, the FT algorithm uses low-rank matrix decomposition for parameter-efficient editing:

```mermaid
graph LR
    subgraph "Full-Rank Update (rank=null)"
        param1["Parameter P"] --> residual1["Residual Δ"]
        residual1 --> updated1["P + Δ"]
    end
    
    subgraph "Low-Rank Update (rank=r)"
        param2["Parameter P"] --> u["U Matrix (d×r)"]
        param2 --> v["V Matrix (r×k)"]
        u --> uv["UV Product"]
        v --> uv
        uv --> updated2["P + UV"]
    end
    
    subgraph "Implementation"
        torch_randn["torch.randn * init_std"] --> u
        torch_zeros["torch.zeros"] --> v
        packed_residuals["packed_residuals[n]"] --> u
        packed_residuals --> v
    end
```

The low-rank implementation creates two matrices `u` and `v` where the residual update is computed as `u @ v`:

- **U Matrix**: Shape `(param.shape[0], rank)`, initialized with `torch.randn * init_std`
- **V Matrix**: Shape `(rank, param.shape[1])`, initialized with zeros
- **Memory Efficiency**: Reduces parameters from `d×k` to `d×r + r×k` where `r << min(d,k)`

Sources: [algs/ft.py:80-88]()

## Locality Preservation

The FT algorithm implements locality preservation to prevent catastrophic forgetting through KL divergence regularization:

### Locality Loss Computation

```mermaid
graph TB
    subgraph "Locality Loss Pipeline"
        loc_batch["Locality Batch"] --> original_logits["Original Model Logits"]
        loc_batch --> edited_logits["Edited Model Logits"]
        
        original_logits --> kl_loss["KL Divergence Loss"]
        edited_logits --> kl_loss
        attention_mask["Attention Mask"] --> kl_loss
        
        kl_loss --> l_loc["l_loc"]
        edit_loss["Edit Loss"] --> l_edit["l_edit"]
        
        l_loc --> combined["cedit * l_edit + l_loc"]
        l_edit --> combined
        cedit["config.ft.locality.cedit"] --> combined
    end
    
    subgraph "Conditional Computation"
        locality_enabled{"locality.enabled?"} --> oracle_check{"locality.oracle?"}
        oracle_check -->|Yes| loc_sampler["next(self.loc_sampler)"]
        oracle_check -->|No| not_implemented["NotImplementedError"]
    end
```

The locality loss ensures that model behavior on unrelated examples remains unchanged:

1. **Original Logits**: Computed with pre-edit parameters `p0` (no gradients)
2. **Edited Logits**: Computed with updated parameters `p_edited`
3. **KL Loss**: `kl_loc_loss(original_logits, edited_logits, mask)`
4. **Combined Loss**: `l_loc + cedit * l_edit`

Sources: [algs/ft.py:32-47]()

## Editing Process Flow

```mermaid
graph TB
    subgraph "Initialization"
        edit_model["edit_model = self.model.eval()"]
        p0["p0 = list(edit_model.named_parameters())"]
        make_functional["make_functional(model, track_higher_grads=False)"]
        
        edit_model --> p0
        p0 --> make_functional
    end
    
    subgraph "Parameter Setup"
        inner_params["_inner_params(model, config.inner_params)"]
        rank_check{"config.ft.rank?"}
        
        rank_check -->|Not None| low_rank["u, v = create_low_rank_matrices()"]
        rank_check -->|None| full_rank["residual = torch.zeros_like(param)"]
        
        low_rank --> opt_params["opt_params.extend([u, v])"]
        full_rank --> opt_params
        
        OptClass["torch.optim[config.ft.opt]"]
        opt_params --> optimizer["optimizer = OptClass(opt_params, lr=edit_lr)"]
        OptClass --> optimizer
    end
    
    subgraph "Optimization Loop"
        edit_step["for edit_step in range(max_edit_steps)"]
        time_check{"time_limit exceeded?"}
        
        residuals["residuals = compute_residuals()"]
        edited_params["edited_params = p0 + residuals"]
        edit_loss_comp["loss, l_edit, l_loc, acc = _edit_loss()"]
        
        accuracy_check{"acc == 1.0?"}
        gradient_comp["gradients = torch.autograd.grad(loss, opt_params)"]
        clip_grad["torch.nn.utils.clip_grad_norm_(opt_params, grad_clip)"]
        optimizer_step["optimizer.step(); optimizer.zero_grad()"]
        
        edit_step --> time_check
        time_check -->|No| residuals
        time_check -->|Yes| end_loop["break"]
        residuals --> edited_params
        edited_params --> edit_loss_comp
        edit_loss_comp --> accuracy_check
        accuracy_check -->|Yes| end_loop
        accuracy_check -->|No| gradient_comp
        gradient_comp --> clip_grad
        clip_grad --> optimizer_step
        optimizer_step --> edit_step
    end
    
    subgraph "Finalization"
        detach_check{"detach_history?"}
        new_model_constructor["new_model = self.model_constructor()"]
        load_state["new_model.load_state_dict(edit_model.state_dict())"]
        return_ft["return FT(edit_model, config, model_constructor, edit_loss_fn)"]
        
        end_loop --> detach_check
        detach_check -->|True| new_model_constructor
        detach_check -->|False| return_ft
        new_model_constructor --> load_state
        load_state --> return_ft
    end
```

Sources: [algs/ft.py:70-121]()

## Integration with MEND Framework

The FT algorithm integrates with the broader MEND system through the `EditableModel` interface:

### Algorithm Selection

```mermaid
graph LR
    subgraph "Configuration"
        config_alg["config: alg=ft"]
        config_train["config: train_base=False"]
    end
    
    subgraph "Model Editing Pipeline"
        algorithm_factory["Algorithm Factory"]
        ft_instance["FT(model, config, model_constructor)"]
        edit_batch["Edit Batch"]
        edited_model["Edited Model"]
    end
    
    config_alg --> algorithm_factory
    config_train --> algorithm_factory
    algorithm_factory --> ft_instance
    ft_instance --> edit_batch
    edit_batch --> edited_model
```

### Experiment Compatibility

The FT algorithm works with all experiment types in MEND:

| Experiment | Compatibility | Notes |
|------------|---------------|-------|
| Text Generation (gen) | ✅ Full | Works with GPT-style models |
| Fact Checking (fc) | ✅ Full | Compatible with BERT models |
| Question Answering (qa) | ✅ Full | Supports seq2seq models |

For detailed experiment configurations, see [Text Generation](#5.1), [Fact Checking](#5.2), and [Question Answering](#5.3).

Sources: [algs/ft.py:12-18](), [config/alg/ft.yaml:3-4]()

---

# Page: Experiments

# Experiments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config/experiment/fc.yaml](config/experiment/fc.yaml)
- [config/experiment/gen.yaml](config/experiment/gen.yaml)
- [config/experiment/qa.yaml](config/experiment/qa.yaml)

</details>



This document covers the three experimental setups supported by MEND and their relationships to model types, datasets, and configuration files. Each experiment type targets a different natural language task and requires specific model architectures and data sources.

For details on individual algorithm implementations, see [Model Editing Algorithms](#4). For configuration system details, see [Configuration System](#6). For data preprocessing and management, see [Data Management](#7).

## Experiment Types Overview

MEND supports three experimental paradigms, each targeting different aspects of factual knowledge editing:

```mermaid
graph TB
    subgraph "Experiment Types"
        gen["gen<br/>Text Generation"]
        fc["fc<br/>Fact Checking"] 
        qa["qa<br/>Question Answering"]
    end
    
    subgraph "Compatible Models"
        gpt["GPT-style Models<br/>distilgpt2, gpt2, gpt2-large"]
        bert["BERT Models<br/>bert-base"]
        seq2seq["Seq2Seq Models<br/>bart-base, t5-*"]
    end
    
    subgraph "Primary Datasets"
        wikitext["wikitext-103"]
        fever["fever"]
        zsre["zsre"]
    end
    
    subgraph "Configuration Files"
        gen_config["config/experiment/gen.yaml"]
        fc_config["config/experiment/fc.yaml"]
        qa_config["config/experiment/qa.yaml"]
    end
    
    gen --> gpt
    fc --> bert
    qa --> seq2seq
    
    gen --> wikitext
    fc --> fever
    qa --> zsre
    
    gen --> gen_config
    fc --> fc_config
    qa --> qa_config
```

**Experiment-Model Compatibility Matrix**

| Experiment | Compatible Models | Primary Dataset | Task Type |
|------------|------------------|-----------------|-----------|
| `gen` | GPT-style (distilgpt2, gpt2, gpt2-large) | wikitext-103 | Autoregressive text generation |
| `fc` | BERT (bert-base) | fever | Binary fact verification |
| `qa` | Seq2Seq (bart-base, t5-*) | zsre | Extractive question answering |

Sources: [README.md:31-36](), [config/experiment/gen.yaml:1-8](), [config/experiment/fc.yaml:1-6](), [config/experiment/qa.yaml:1-6]()

## Text Generation Experiment (gen)

The `gen` experiment focuses on editing factual knowledge in autoregressive language models. Models learn to generate text continuations while incorporating edited facts.

**Configuration Structure:**
- Task: `gen`
- Dataset: `wikitext-103`
- Loss coefficient (`cbase`): `10.0`
- Data path: `data/10token/data/self_sample/`

**Key Characteristics:**
- Uses GPT-style autoregressive models exclusively
- Higher loss coefficient reflects the challenging nature of generation tasks
- Self-sampling data preparation for consistent evaluation

```mermaid
graph LR
    subgraph "gen Experiment Pipeline"
        input["Factual Edit<br/>Input Prompt"]
        model["GPT Model<br/>distilgpt2/gpt2"]
        generate["Text Generation<br/>Autoregressive"]
        eval["Evaluation<br/>Fact Incorporation"]
    end
    
    subgraph "Data Sources"
        wikitext_data["wikitext-103<br/>Training Data"]
        sample_data["10token/data/self_sample/<br/>Edit Examples"]
        locality_data["OpenWebText<br/>Locality Evaluation"]
    end
    
    input --> model
    model --> generate
    generate --> eval
    
    wikitext_data --> model
    sample_data --> input
    locality_data --> eval
```

Sources: [config/experiment/gen.yaml:1-8](), [README.md:35-36](), [README.md:41-43]()

## Fact Checking Experiment (fc)

The `fc` experiment targets binary fact verification using the FEVER dataset. Models learn to classify claims as supported, refuted, or requiring more information.

**Configuration Structure:**
- Task: `fc`
- Dataset: `fever`
- Loss coefficient (`cbase`): `1.0`

**Key Characteristics:**
- Uses BERT-based models for classification
- Binary/ternary classification task structure
- Lower loss coefficient suitable for classification objectives

```mermaid
graph LR
    subgraph "fc Experiment Pipeline"
        claim["Factual Claim<br/>Input Text"]
        bert["BERT Model<br/>bert-base"]
        classify["Classification<br/>Support/Refute/NEI"]
        eval["Evaluation<br/>Accuracy Metrics"]
    end
    
    subgraph "Data Sources" 
        fever_data["fever<br/>FEVER Dataset"]
        splits["Splits & Rephrases<br/>De Cao et al."]
    end
    
    claim --> bert
    bert --> classify
    classify --> eval
    
    fever_data --> bert
    splits --> claim
```

Sources: [config/experiment/fc.yaml:1-6](), [README.md:33-34]()

## Question Answering Experiment (qa)

The `qa` experiment focuses on extractive question answering using the zsRE dataset. Models learn to generate answers to factual questions while maintaining the ability to answer unrelated questions.

**Configuration Structure:**
- Task: `qa`
- Dataset: `zsre`
- Loss coefficient (`cbase`): `1.0`

**Key Characteristics:**
- Uses sequence-to-sequence models (BART, T5)
- Extractive answer generation
- Requires pre-trained models from De Cao et al.

```mermaid
graph LR
    subgraph "qa Experiment Pipeline"
        question["Factual Question<br/>Input Query"]
        seq2seq["Seq2Seq Model<br/>bart-base/t5-*"]
        answer["Answer Generation<br/>Extractive QA"]
        eval["Evaluation<br/>EM/F1 Metrics"]
    end
    
    subgraph "Data Sources"
        zsre_data["zsre<br/>Zero-Shot RE"]
        nq_data["Natural Questions<br/>Locality Evaluation"]
        pretrained["Pre-trained Models<br/>De Cao et al."]
    end
    
    question --> seq2seq
    seq2seq --> answer
    answer --> eval
    
    zsre_data --> seq2seq
    nq_data --> eval
    pretrained --> seq2seq
```

Sources: [config/experiment/qa.yaml:1-6](), [README.md:33-34](), [README.md:39-40]()

## Locality Data Configuration

Different experiments use different datasets for locality evaluation to prevent catastrophic forgetting. The system automatically selects appropriate locality data based on the model and experiment type.

**Default Locality Data Sources:**
- `gen` experiment: OpenWebText
- `qa` experiment: Natural Questions (not zsRE)
- `fc` experiment: Model-dependent

**Model-Specific Overrides:**
- `distilgpt2`: Set `data.wiki_webtext=False` (fine-tuned on WikiText)
- `bart-base`: Set `data.zsre_nq=False` (avoid training data contamination)

```mermaid
graph TB
    subgraph "Locality Data Selection"
        exp_type["Experiment Type"]
        model_type["Model Type"]
        override["Configuration Override"]
        
        exp_type --> default_data["Default Locality Data"]
        model_type --> model_override["Model-Specific Override"]
        override --> final_data["Final Locality Dataset"]
        
        default_data --> final_data
        model_override --> final_data
    end
    
    subgraph "Data Sources"
        openwebtext["OpenWebText<br/>General Text"]
        natural_q["Natural Questions<br/>QA Data"]
        wikitext["WikiText<br/>Encyclopedic Text"]
    end
    
    final_data --> openwebtext
    final_data --> natural_q
    final_data --> wikitext
```

Sources: [README.md:38-43]()

## Multi-Edit Experiment Configuration

Multi-edit experiments require careful batch configuration to balance edit examples with locality evaluation examples.

**Batch Configuration Pattern:**
- `data.n_edits=5`: Number of edits to apply
- `batch_size=6`: Total training batch size  
- `val_batch_size=6`: Total validation batch size

**Batch Composition:**
- 5 examples used for applying edits
- 1 example used for drawdown computation (locality evaluation)

```mermaid
graph LR
    subgraph "Multi-Edit Batch Structure"
        batch["Batch Size: 6"]
        edit_examples["Edit Examples: 5<br/>Apply Model Edits"]
        drawdown_example["Drawdown Example: 1<br/>Locality Evaluation"]
        
        batch --> edit_examples
        batch --> drawdown_example
    end
    
    subgraph "Processing Pipeline"
        edit_examples --> edit_loss["Edit Loss<br/>Performance on Edits"]
        drawdown_example --> locality_loss["Locality Loss<br/>Prevent Forgetting"]
        
        edit_loss --> combined["Combined Training Loss"]
        locality_loss --> combined
    end
```

Sources: [README.md:45-52]()

## Command Line Usage Examples

**Basic Experiment Execution:**
```bash
# Text generation with distilGPT-2
python -m run +alg=mend +experiment=gen +model=distilgpt2 data.wiki_webtext=False

# Fact checking with BERT
python -m run +alg=mend +experiment=fc +model=bert-base

# Question answering with BART
python -m run +alg=mend +experiment=qa +model=bart-base data.zsre_nq=False
```

**Multi-Edit Configuration:**
```bash
# 5-edit experiment with proper batch sizing
python -m run +alg=mend +experiment=gen +model=distilgpt2 \
  data.n_edits=5 batch_size=6 val_batch_size=6 data.wiki_webtext=False
```

Sources: [README.md:26-43](), [README.md:47-51]()

---

# Page: Text Generation (gen)

# Text Generation (gen)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config/experiment/gen.yaml](config/experiment/gen.yaml)

</details>



## Purpose and Scope

The Text Generation (`gen`) experiment implements model editing for autoregressive language models on text completion tasks. This experiment type focuses on editing GPT-style models to change their text generation behavior while preserving performance on unrelated text. For fact-checking experiments using BERT models, see [Fact Checking (fc)](#5.2). For question-answering experiments using seq2seq models, see [Question Answering (qa)](#5.3).

Sources: [README.md:26-36](), [config/experiment/gen.yaml:3-4]()

## Experiment Overview

The `gen` experiment trains model editing algorithms to modify autoregressive language models' text generation capabilities. The core task involves editing models to generate different continuations for specific input prompts while maintaining performance on unrelated text sequences.

```mermaid
graph TB
    subgraph "Text Generation Experiment Flow"
        A["Input Text Prompt"] --> B["Model Forward Pass"]
        B --> C["Generate Token Probabilities"]
        C --> D["Apply Model Edit"]
        D --> E["Modified Token Distribution"]
        E --> F["Generate Updated Text"]
        
        G["Locality Data"] --> H["Drawdown Evaluation"]
        H --> I["Measure Performance Degradation"]
        
        F --> J["Edit Success Metrics"]
        I --> K["Locality Preservation Metrics"]
        J --> L["Combined Training Loss"]
        K --> L
    end
    
    style A fill:#f9f9f9
    style D fill:#e8f4fd
    style L fill:#fff2cc
```

**Text Generation Experiment Architecture**

Sources: [README.md:26-28](), [config/experiment/gen.yaml:1-8]()

## Supported Models and Datasets

### Compatible Models

The `gen` experiment exclusively supports GPT-style autoregressive models. Compatible model configurations include:

| Model | Configuration File | Description |
|-------|-------------------|-------------|
| `distilgpt2` | `config/model/distilgpt2.yaml` | Distilled GPT-2 model |
| `gpt2` | `config/model/gpt2.yaml` | Standard GPT-2 base model |
| `gpt2-large` | `config/model/gpt2-large.yaml` | Larger GPT-2 variant |

### Data Sources

The experiment utilizes two primary datasets:

- **WikiText-103**: Primary training and evaluation dataset specified in `dataset: wikitext-103`
- **OpenWebText**: Secondary dataset for locality evaluation and drawdown computation

```mermaid
graph LR
    subgraph "Data Configuration"
        A["wikitext-103"] --> B["Primary Dataset"]
        C["OpenWebText"] --> D["Locality Data"]
        E["data.wiki_webtext"] --> F["Boolean Flag"]
        
        F --> G["Controls Training Data Usage"]
        G --> H["Prevents Overfitting to Training Distribution"]
        
        B --> I["Model Editing Training"]
        D --> I
        H --> I
    end
    
    style A fill:#f9f9f9
    style C fill:#f9f9f9
    style F fill:#e8f4fd
```

**Data Source Configuration in gen Experiment**

Sources: [README.md:38-43](), [config/experiment/gen.yaml:4]()

## Configuration System

### Base Configuration

The `gen` experiment configuration is defined in [config/experiment/gen.yaml:1-8]():

```yaml
task: gen
dataset: wikitext-103
cbase: 10.0
data:
  path: ${hydra:runtime.cwd}/data/10token/data/self_sample/
```

### Key Configuration Parameters

| Parameter | Purpose | Default Value |
|-----------|---------|---------------|
| `task` | Experiment type identifier | `gen` |
| `dataset` | Primary dataset name | `wikitext-103` |
| `cbase` | Base coefficient for loss computation | `10.0` |
| `data.path` | Path to preprocessed data | `data/10token/data/self_sample/` |
| `data.wiki_webtext` | Enable/disable training data in locality | Model-dependent |

### Model-Specific Overrides

For certain models, specific data configuration overrides are required:

- **DistilGPT-2**: Requires `data.wiki_webtext=False` to prevent using training data in locality evaluation
- **BART-base**: Uses `data.zsre_nq=False` (though not applicable to `gen` experiment)

Sources: [config/experiment/gen.yaml:1-8](), [README.md:41-43]()

## Technical Workflow

### Edit Processing Pipeline

```mermaid
graph TB
    subgraph "Edit Application Flow"
        A["Input Batch"] --> B["Tokenize Text Sequences"]
        B --> C["Forward Pass Through Model"]
        C --> D["Compute Loss on Target Tokens"]
        
        D --> E{"Algorithm Selection"}
        E -->|"MEND"| F["mend.apply_edits()"]
        E -->|"EFK"| G["efk.OneShotLearner"]
        E -->|"ENN"| H["enn.EditableModel"]
        E -->|"FT"| I["ft.fine_tune()"]
        
        F --> J["Transform Gradients"]
        G --> K["LSTM Conditioning"]
        H --> L["Meta-Learning Updates"]
        I --> M["Direct Parameter Updates"]
        
        J --> N["Apply Parameter Changes"]
        K --> N
        L --> N
        M --> N
        
        N --> O["Modified Model"]
        O --> P["Generate Text with Edits"]
    end
    
    subgraph "Locality Evaluation"
        Q["Drawdown Batch"] --> R["Unrelated Text Sequences"]
        R --> S["Evaluate on Original Distribution"]
        S --> T["Measure Performance Drop"]
    end
    
    N --> S
    
    style E fill:#fff2cc
    style N fill:#e8f4fd
    style T fill:#ffe6e6
```

**Text Generation Edit Application Pipeline**

### Batch Processing Structure

For multi-edit experiments, the batch structure follows the pattern described in [README.md:47-51]():

- **Training Batch Size**: Configured via `batch_size` parameter
- **Edit Examples**: `n_edits` examples used for applying model modifications
- **Drawdown Examples**: Remaining examples used for locality evaluation

Example: `data.n_edits=5 batch_size=6` creates batches with 5 edit examples and 1 drawdown example.

Sources: [README.md:26-36](), [README.md:47-51]()

## Usage Examples

### Basic Text Generation Editing

```bash
python -m run +alg=mend +experiment=gen +model=distilgpt2 data.wiki_webtext=False
```

### Multi-Edit Configuration

```bash
python -m run +alg=mend +experiment=gen +model=gpt2 data.n_edits=5 batch_size=6 val_batch_size=6
```

### Algorithm Comparison

```bash
# MEND algorithm
python -m run +alg=mend +experiment=gen +model=gpt2-large

# EFK algorithm  
python -m run +alg=efk +experiment=gen +model=distilgpt2

# ENN algorithm
python -m run +alg=enn +experiment=gen +model=gpt2
```

Sources: [README.md:26-28](), [README.md:47-49]()

## Integration with Model Editing Algorithms

All four supported algorithms (`mend`, `efk`, `enn`, `ft`) are compatible with the `gen` experiment:

| Algorithm | Primary Use Case | Text Generation Approach |
|-----------|------------------|---------------------------|
| **MEND** | Gradient decomposition | Transform gradients through learned networks |
| **EFK** | Knowledge editing | LSTM-conditioned parameter updates |
| **ENN** | Editable networks | Meta-learning based parameter modification |
| **FT** | Fine-tuning | Direct optimization with locality regularization |

The experiment framework automatically handles algorithm-specific processing while maintaining consistent interfaces for text generation tasks.

Sources: [README.md:30-31](), [README.md:35-36]()

---

# Page: Fact Checking (fc)

# Fact Checking (fc)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config/experiment/fc.yaml](config/experiment/fc.yaml)
- [data_classes/fever.py](data_classes/fever.py)

</details>



## Purpose and Scope

This document covers the fact checking experiment (`fc`) in MEND, which enables model editing on binary classification tasks using the FEVER (Fact Extraction and VERification) dataset. The fact checking experiment is one of three main experimental setups supported by MEND, designed specifically for BERT-based models to evaluate their ability to correct factual knowledge through model editing.

For information about other experimental setups, see [Text Generation (gen)](#5.1) and [Question Answering (qa)](#5.3). For details about BERT model configuration, see [Model Configuration](#6.2).

## Experiment Overview

The fact checking experiment implements a binary classification task where models must determine whether a given claim is supported by evidence. The experiment uses the FEVER dataset in a specialized format that enables model editing through claim-evidence pair modifications.

### FEVER Dataset Integration

The experiment uses a processed version of the FEVER dataset that includes:
- Original claims with binary labels (SUPPORTS/REFUTES)
- Alternative claims for creating edits
- Rephrased versions for testing generalization
- Conditional formatting for model input

**FEVER Dataset Flow**
```mermaid
graph TB
    A["FEVER Dataset"] --> B["BinaryAugmentedKILT"]
    B --> C["Extract Claims"]
    B --> D["Extract Alternatives"] 
    B --> E["Extract Rephrases"]
    
    C --> F["Binary Classification"]
    D --> G["Edit Generation"]
    E --> H["Generalization Testing"]
    
    F --> I["SUPPORTS/REFUTES Labels"]
    G --> J["Original >> Alternative Claims"]
    H --> K["Rephrase Evaluation"]
    
    I --> L["Model Training Data"]
    J --> L
    K --> L
    
    style B fill:#f9f9f9
    style L fill:#e1f5fe
```

Sources: [data_classes/fever.py:1-123](), [README.md:32-34]()

## Data Structure and Processing

### BinaryAugmentedKILT Dataset Class

The core data handling is implemented in the `BinaryAugmentedKILT` class, which processes FEVER data into a format suitable for model editing:

**Data Processing Pipeline**
```mermaid
graph LR
    A["JSONL Input"] --> B["extract()"]
    B --> C["Filter Valid Examples"]
    C --> D["BinaryAugmentedKILT.__getitem__()"]
    
    D --> E["Select Random Rephrase"]
    D --> F["Generate Conditional Strings"]
    D --> G["Create Edit Batch"]
    
    F --> H["cond_flip: pred >> alt || input"]
    F --> I["cond_orig: pred >> pred || input"] 
    
    E --> J["Rephrase Testing"]
    G --> K["Edit Application"]
    H --> L["Label Flipping"]
    I --> L
    
    style D fill:#f9f9f9
    style L fill:#e1f5fe
```

Sources: [data_classes/fever.py:12-62]()

### Data Extraction and Filtering

The dataset loads data from JSONL files and extracts key fields:

| Field | Purpose | Source |
|-------|---------|--------|
| `logit` | Model confidence scores | Original FEVER processing |
| `input` | Claim text | FEVER dataset |
| `prediction` | Model's predicted label | Pre-computed predictions |
| `alternatives` | Alternative claims for editing | Generated variations |
| `filtered_rephrases` | Validated rephrase variants | Processed rephrases |
| `label` | Ground truth (SUPPORTS/REFUTES) | FEVER annotations |

Sources: [data_classes/fever.py:25-33]()

## Edit Generation and Batch Construction

### Edit Batch Structure

The `collate_fn` method creates specialized batches for model editing with the following structure:

**Edit Batch Construction Flow**
```mermaid
graph TB
    A["collate_fn()"] --> B["Source Claims"]
    A --> C["Rephrase Selection"]
    A --> D["Label Assignment"]
    
    B --> E["Tokenize Sources"]
    C --> F["Tokenize Rephrases"] 
    D --> G["Random Label Flip"]
    
    G --> H["Use Original Label"]
    G --> I["Use Alternative Label"]
    
    E --> J["Batch Dictionary"]
    F --> J
    H --> J
    I --> J
    
    J --> K["input_ids, attention_mask"]
    J --> L["rephrase_input_ids, rephrase_attention_mask"]
    J --> M["cond_input_ids, cond_attention_mask"]
    J --> N["labels, predictions"]
    
    style A fill:#f9f9f9
    style J fill:#e1f5fe
```

Sources: [data_classes/fever.py:64-92]()

### Conditional Input Formatting

The experiment uses a specific conditional format for model inputs:

- **Original condition**: `"{prediction} >> {prediction} || {input}"`
- **Flip condition**: `"{prediction} >> {alternative} || {input}"`

This format allows the model to learn mappings between original and target predictions given specific input claims.

Sources: [data_classes/fever.py:49-58]()

## Edit Generator Implementation

### Batch Sampling Strategy

The `edit_generator` method implements the core batch generation logic for model editing:

**Edit Generator Flow**
```mermaid
graph TB
    A["edit_generator()"] --> B["EditBatchSampler"]
    B --> C["Sample Edit Indices"]
    B --> D["Sample Locality Indices"]
    
    C --> E["Single Edit Example"]
    D --> F["Multiple Locality Examples"]
    
    E --> G["edit_inner: Original Input"]
    E --> H["edit_outer: Rephrase Input"]
    F --> I["loc: Locality Examples"]
    
    G --> J["Model Editing Target"]
    H --> K["Generalization Test"]
    I --> L["Locality Preservation"]
    
    J --> M["Final Edit Batch"]
    K --> M
    L --> M
    
    style B fill:#f9f9f9
    style M fill:#e1f5fe
```

Sources: [data_classes/fever.py:94-122]()

### Batch Component Breakdown

Each generated batch contains four key components:

| Component | Purpose | Content |
|-----------|---------|---------|
| `edit_inner` | Primary edit target | Original claim with new label |
| `edit_outer` | Generalization test | Rephrase of claim with same edit |
| `loc` | Locality preservation | Unrelated examples to maintain |
| `cond` | Conditional input | Formatted prediction strings |

The batch structure ensures that:
1. The model learns the specific edit (`edit_inner`)
2. The edit generalizes to rephrases (`edit_outer`) 
3. Unrelated knowledge is preserved (`loc`)
4. Conditional formatting guides the edit (`cond`)

Sources: [data_classes/fever.py:104-121]()

## Configuration and Usage

### Experiment Configuration

The fact checking experiment is configured through `fc.yaml`:

```yaml
task: fc
dataset: fever
cbase: 1.0
```

The `cbase` parameter controls the baseline confidence threshold for classification.

Sources: [config/experiment/fc.yaml:1-6]()

### Model Compatibility

The fact checking experiment is specifically designed for BERT-based models:

- **Compatible**: BERT-base and variants
- **Incompatible**: GPT-style models (gen only), seq2seq models (qa only)

This restriction exists because the experiment requires models capable of binary classification on sentence-pair inputs.

Sources: [README.md:35-36]()

### Command Line Usage

To run the fact checking experiment:

```bash
python -m run +alg=mend +experiment=fc +model=bert-base
```

The experiment can be combined with any of the four supported algorithms (MEND, EFK, ENN, FT).

Sources: [README.md:30-32]()

## Integration with Model Editing Pipeline

### Edit Application Process

The fact checking experiment integrates with MEND's model editing pipeline through standardized batch formats:

**FC Integration with MEND Pipeline**
```mermaid
graph LR
    A["BinaryAugmentedKILT"] --> B["edit_generator()"]
    B --> C["Edit Batch"]
    
    C --> D["MEND Algorithm"]
    C --> E["EFK Algorithm"] 
    C --> F["ENN Algorithm"]
    C --> G["FT Algorithm"]
    
    D --> H["Gradient Transform"]
    E --> I["LSTM Conditioning"]
    F --> J["Meta-Learning"]
    G --> K["Fine-Tuning"]
    
    H --> L["Updated BERT Model"]
    I --> L
    J --> L
    K --> L
    
    L --> M["Fact Checking Performance"]
    
    style C fill:#f9f9f9
    style L fill:#e1f5fe
```

Sources: [data_classes/fever.py:116-122](), [README.md:30-32]()

The consistent batch format allows any algorithm to process fact checking edits, with the algorithm-specific logic handling the actual parameter updates while the FEVER dataset class manages the domain-specific data preparation.

---

# Page: Question Answering (qa)

# Question Answering (qa)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config/experiment/qa.yaml](config/experiment/qa.yaml)
- [data_classes/nq.py](data_classes/nq.py)

</details>



This document covers the Question Answering (qa) experiment type in MEND, which evaluates model editing on the zsRE question-answering dataset using sequence-to-sequence models. For information about other experiment types, see [Text Generation (gen)](#5.1) and [Fact Checking (fc)](#5.2). For details on configuring the experiment parameters, see [Configuration System](#6).

## Overview

The Question Answering experiment evaluates model editing algorithms on factual knowledge contained in question-answer pairs. The experiment uses the zsRE (Zero-shot Relation Extraction) dataset for the primary editing task and Natural Questions data for locality evaluation to measure performance degradation on unrelated knowledge.

## Dataset Requirements

### Primary Dataset: zsRE

The qa experiment uses the zsRE dataset as specified in the experiment configuration:

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `task` | `qa` | Defines the experiment type |
| `dataset` | `zsre` | Specifies zsRE as the primary dataset |
| `cbase` | `1.0` | Base coefficient for loss computation |

### Locality Dataset: Natural Questions

The Natural Questions dataset is used for drawdown computation to evaluate whether edits cause catastrophic forgetting of unrelated knowledge. The `NQDataset` class handles this data:

**NQDataset Data Pipeline**
```mermaid
graph TD
    A["datasets.load_dataset('natural_questions')"] --> B["extract() function"]
    B --> C["Process questions with capitalize/question_mark"]
    B --> D["Extract short answers from annotations"]
    C --> E["questions list"]
    D --> F["answers list"]
    E --> G["JSON files in data/nq/"]
    F --> G
    G --> H["NQDataset.__init__()"]
    H --> I["Training/Validation splits"]
```

Sources: [data_classes/nq.py:1-58](), [config/experiment/qa.yaml:1-6]()

## Model Compatibility

The qa experiment is designed specifically for sequence-to-sequence models that can handle question-answering tasks:

**Model Type Compatibility Matrix**
```mermaid
graph TB
    subgraph "Supported Models"
        A["BART-base"]
        B["T5 variants"]
        C["Other seq2seq models"]
    end
    
    subgraph "Unsupported Models"
        D["GPT-style models"]
        E["BERT models"]
    end
    
    subgraph "qa Experiment"
        F["zsRE dataset"]
        G["Question → Answer generation"]
    end
    
    A --> F
    B --> F
    C --> F
    
    D -.->|"Not compatible"| F
    E -.->|"Not compatible"| F
    
    F --> G
```

Sources: [README.md:35-36]()

## Data Configuration and Locality Behavior

The qa experiment has specific data configuration requirements depending on the model being used:

### Default Behavior
- Uses Natural Questions data for drawdown computation during training
- Enables locality evaluation to prevent catastrophic forgetting

### Model-Specific Overrides
For certain pre-trained models, locality data usage should be disabled:

```bash
# For BART-base model (fine-tuned on specific data)
python -m run +alg=mend +experiment=qa +model=bart-base data.zsre_nq=False
```

**Data Pipeline Configuration Flow**
```mermaid
graph TD
    A["config/experiment/qa.yaml"] --> B["Base QA configuration"]
    B --> C["task: qa, dataset: zsre"]
    
    D["Model-specific configs"] --> E{"Model type check"}
    E -->|"BART-base"| F["data.zsre_nq=False"]
    E -->|"Other models"| G["Default locality behavior"]
    
    F --> H["Disable Natural Questions<br/>in locality evaluation"]
    G --> I["Use Natural Questions<br/>for drawdown computation"]
    
    C --> J["Runtime configuration"]
    H --> J
    I --> J
```

Sources: [README.md:38-43](), [config/experiment/qa.yaml:1-6]()

## Natural Questions Dataset Processing

The `NQDataset` class provides comprehensive handling of Natural Questions data for locality evaluation:

### Core Dataset Methods

| Method | Purpose | Key Operations |
|--------|---------|----------------|
| `__init__()` | Initialize dataset from JSON | Load questions/answers, store tokenizer |
| `__getitem__()` | Retrieve question-answer pairs | Modulo indexing for cycling through data |
| `generate()` | Create processed dataset files | Download, process, and save NQ data |

### Data Processing Pipeline

**NQDataset.generate() Processing Steps**
```mermaid
graph TD
    A["datasets.load_dataset('natural_questions')"] --> B["train/validation splits"]
    B --> C["extract() function per split"]
    
    C --> D["Process questions"]
    C --> E["Extract answers"]
    
    D --> F["text.capitalize() + '?'"]
    D --> G["Optional: 'nq question: ' prefix"]
    
    E --> H["Filter short_answers with text"]
    E --> I["Select minimum length answer"]
    
    F --> J["Processed questions list"]
    G --> J
    H --> K["Processed answers list"]
    I --> K
    
    J --> L["Save to JSON files"]
    K --> L
    L --> M["data/nq/train.json"]
    L --> N["data/nq/validation.json"]
```

Sources: [data_classes/nq.py:19-50]()

## Integration with Model Editing Algorithms

The qa experiment is compatible with all four model editing algorithms:

### Algorithm Support Matrix

| Algorithm | Compatibility | Notes |
|-----------|---------------|-------|
| MEND | ✓ | Full support with gradient decomposition |
| EFK | ✓ | OneShotLearner with LSTM conditioning |
| ENN | ✓ | First-order MAML approximation |
| FT | ✓ | Fine-tuning with locality regularization |

### Runtime Configuration

The qa experiment integrates with the broader MEND system through Hydra configuration composition:

```bash
python -m run +alg=mend +experiment=qa +model=bart-base
```

This command combines:
- Algorithm configuration from `config/alg/mend.yaml`
- Experiment configuration from `config/experiment/qa.yaml` 
- Model configuration from `config/model/bart-base.yaml`

Sources: [README.md:30-36]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config/config.yaml](config/config.yaml)

</details>



This document explains MEND's Hydra-based configuration system, which manages the complex interactions between algorithms, models, experiments, and data parameters. The configuration system enables flexible composition of different components while maintaining type safety and validation.

For specific algorithm parameters, see [Algorithm Configuration](#6.1). For model-specific settings, see [Model Configuration](#6.2). For data management configuration, see [Data Management](#7).

## Overview

MEND uses Facebook's Hydra framework to manage a hierarchical configuration system that supports:

- **Compositional configuration**: Combine different algorithms, models, and experiments
- **Command-line overrides**: Modify any parameter from the command line
- **Type safety**: Validate configuration parameters at runtime
- **Reproducibility**: Complete configuration tracking for experiments

### Configuration Architecture

The configuration system follows a hierarchical structure where specialized configurations are composed with a base configuration to create the final runtime configuration.

```mermaid
graph TB
    A["config.yaml<br/>Root Configuration"] --> B["Hydra Composition Engine"]
    
    C["config/alg/<br/>Algorithm Configs"] --> B
    D["config/model/<br/>Model Configs"] --> B  
    E["config/experiment/<br/>Experiment Configs"] --> B
    
    F["Command Line Overrides"] --> B
    
    B --> G["Final Runtime Configuration"]
    
    G --> H["Training Parameters"]
    G --> I["Model Parameters"]
    G --> J["Data Parameters"]
    G --> K["Algorithm Parameters"]
    
    subgraph "Algorithm Options"
        C1["mend.yaml"]
        C2["efk.yaml"]
        C3["enn.yaml"]
        C4["ft.yaml"]
    end
    
    subgraph "Model Options"
        D1["distilgpt2.yaml"]
        D2["gpt2.yaml"]
        D3["bert-base.yaml"]
        D4["bart-base.yaml"]
    end
    
    subgraph "Experiment Options"
        E1["gen.yaml"]
        E2["fc.yaml"]
        E3["qa.yaml"]
    end
    
    C --> C1
    C --> C2
    C --> C3
    C --> C4
    
    D --> D1
    D --> D2
    D --> D3
    D --> D4
    
    E --> E1
    E --> E2
    E --> E3
```

Sources: [README.md:26-43](), [config/config.yaml:1-61]()

## Base Configuration Structure

The root configuration file defines default values and core parameters that apply across all experiments.

### Core Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `alg` | `enn` | Algorithm selection (mend, efk, enn, ft) |
| `lr` | `1e-5` | Base learning rate |
| `edit_lr` | `1e-2` | Edit-specific learning rate |
| `batch_size` | `2` | Training batch size |
| `val_batch_size` | `5` | Validation batch size |
| `max_iters` | `1000000` | Maximum training iterations |
| `device` | `cuda` | Compute device |

### Training Configuration

```mermaid
graph LR
    A["Training Config"] --> B["Learning Parameters"]
    A --> C["Batch Processing"]
    A --> D["Validation"]
    A --> E["Checkpointing"]
    
    B --> B1["lr: 1e-5"]
    B --> B2["edit_lr: 1e-2"]
    B --> B3["lr_lr: 1e-3"]
    B --> B4["opt: Adam"]
    
    C --> C1["batch_size: 2"]
    C --> C2["accumulate_bs: 10"]
    C --> C3["edit_bs: 1"]
    
    D --> D1["val_interval: 5000"]
    D --> D2["val_steps: 500"]
    D --> D3["early_stop_patience: 20000"]
    
    E --> E1["model_save_pt: 5000"]
    E --> E2["save: False"]
```

Sources: [config/config.yaml:2-3](), [config/config.yaml:12-15](), [config/config.yaml:19-30]()

## Configuration Composition

MEND uses Hydra's composition system to combine configurations at runtime. The composition follows this pattern:

```bash
python -m run +alg=mend +experiment=gen +model=distilgpt2 data.wiki_webtext=False
```

### Composition Process

```mermaid
graph TB
    A["Command Line"] --> B["Parse Arguments"]
    B --> C["Load Base Config"]
    C --> D["Compose Algorithm Config"]
    D --> E["Compose Model Config"]
    E --> F["Compose Experiment Config"]
    F --> G["Apply Overrides"]
    G --> H["Validate Configuration"]
    H --> I["Runtime Configuration"]
    
    subgraph "Configuration Sources"
        J["config.yaml"]
        K["config/alg/{algorithm}.yaml"]
        L["config/model/{model}.yaml"]
        M["config/experiment/{experiment}.yaml"]
        N["CLI Overrides"]
    end
    
    C --> J
    D --> K
    E --> L
    F --> M
    G --> N
```

Sources: [README.md:28]()

## Data Configuration

The data configuration section controls dataset selection and preprocessing parameters.

### Data Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `data.path` | `string` | Path to dataset files |
| `data.rephrase` | `boolean` | Use rephrased versions of examples |
| `data.zsre_nq` | `boolean` | Include zsRE and Natural Questions data |
| `data.wiki_webtext` | `boolean` | Include WikiText and OpenWebText data |
| `data.n_edits` | `integer` | Number of edits per batch |
| `data.nq_path` | `string` | Path to Natural Questions dataset |

### Locality Data Configuration

Different models require different locality data configurations to prevent training data leakage during evaluation:

```mermaid
graph TB
    A["Model Type"] --> B["Data Configuration Override"]
    
    C["distilgpt2"] --> D["data.wiki_webtext=False"]
    E["bart-base"] --> F["data.zsre_nq=False"]
    G["Other Models"] --> H["Default Configuration"]
    
    D --> I["Prevents WikiText/OpenWebText<br/>in Locality Evaluation"]
    F --> J["Prevents zsRE/NQ<br/>in Locality Evaluation"]
    H --> K["Uses All Available<br/>Locality Data"]
```

Sources: [README.md:38-43](), [config/config.yaml:43-49]()

## Multi-Edit Configuration

For experiments involving multiple edits, the configuration system supports batch-level edit specification.

### Multi-Edit Parameters

The multi-edit system uses a specific batching convention:

```yaml
data:
  n_edits: 5
batch_size: 6
val_batch_size: 6
```

This configuration creates batches of size 6, where 5 examples are used for edits and 1 example is used for drawdown computation.

```mermaid
graph LR
    A["Batch Size: 6"] --> B["Edit Examples: 5"]
    A --> C["Drawdown Examples: 1"]
    
    B --> D["Apply Model Edits"]
    C --> E["Compute Locality Loss"]
    
    D --> F["Edit Performance"]
    E --> G["Locality Performance"]
    
    F --> H["Combined Loss"]
    G --> H
```

Sources: [README.md:45-52](), [config/config.yaml:49]()

## Command-Line Overrides

Hydra supports flexible parameter overrides from the command line using dot notation.

### Override Syntax

| Syntax | Description | Example |
|--------|-------------|---------|
| `+group=value` | Add configuration group | `+alg=mend` |
| `param=value` | Override parameter | `lr=1e-4` |
| `group.param=value` | Override nested parameter | `data.n_edits=5` |
| `++param=value` | Force add new parameter | `++debug_mode=true` |

### Common Override Patterns

```bash
# Algorithm and experiment selection
python -m run +alg=mend +experiment=gen +model=distilgpt2

# Learning rate adjustments
python -m run lr=1e-4 edit_lr=5e-3

# Multi-edit configuration
python -m run data.n_edits=5 batch_size=6 val_batch_size=6

# Data configuration overrides
python -m run data.wiki_webtext=False data.zsre_nq=True

# Training configuration
python -m run max_iters=50000 val_interval=1000 early_stop_patience=10000
```

Sources: [README.md:28](), [README.md:48]()

## Output and Logging Configuration

The configuration system includes settings for experiment tracking and output management.

### Hydra Output Configuration

```yaml
hydra:
  run:
    dir: ./outputs/${now:%Y-%m-%d_%H-%M-%S_%f${uuid:}}
  sweep:
    dir: ./outputs/${now:%Y-%m-%d_%H-%M-%S_%f}
    subdir: ${hydra.job.num}
```

This creates timestamped output directories with unique identifiers for each experiment run.

### Evaluation Configuration

```yaml
eval:
  verbose: True
  log_interval: 100
  final_eval: True
```

Controls evaluation behavior including logging frequency and final evaluation execution.

Sources: [config/config.yaml:51-61]()

---

# Page: Algorithm Configuration

# Algorithm Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/alg/efk.yaml](config/alg/efk.yaml)
- [config/alg/enn.yaml](config/alg/enn.yaml)
- [config/alg/ft.yaml](config/alg/ft.yaml)
- [config/alg/mend.yaml](config/alg/mend.yaml)

</details>



This document provides a detailed reference for configuring the four model editing algorithms supported by MEND: MEND, EFK, ENN, and FT. Each algorithm has its own configuration file that defines hyperparameters, learning rates, and architecture options.

For information about model-specific configuration parameters, see [Model Configuration](#6.2). For experiment configuration details, see [Experiments](#5).

## Configuration File Structure

The algorithm configurations are stored in YAML files under [config/alg/]() and follow Hydra's configuration composition pattern. Each algorithm configuration file uses the `@package _global_` directive to merge its parameters into the global configuration namespace.

```mermaid
graph TB
    subgraph "Algorithm Configuration Files"
        A["mend.yaml"] --> E["Global Config"]
        B["efk.yaml"] --> E
        C["enn.yaml"] --> E
        D["ft.yaml"] --> E
    end
    
    subgraph "Configuration Structure"
        E --> F["Common Parameters"]
        E --> G["Algorithm-Specific Parameters"]
        
        F --> F1["alg: algorithm_name"]
        F --> F2["train_base: boolean"]
        F --> F3["lr: learning_rate"]
        F --> F4["edit_lr: edit_learning_rate"]
        
        G --> G1["mend: {...}"]
        G --> G2["enn: {...}"]
        G --> G3["ft: {...}"]
    end
    
    subgraph "Runtime Usage"
        H["python -m run alg=mend"] --> A
        I["python -m run alg=efk"] --> B
        J["python -m run alg=enn"] --> C
        K["python -m run alg=ft"] --> D
    end
```

**Sources:** [config/alg/mend.yaml:1-21](), [config/alg/efk.yaml:1-6](), [config/alg/enn.yaml:1-8](), [config/alg/ft.yaml:1-18]()

## Common Parameters

All algorithm configurations share several common parameters that control basic training behavior:

| Parameter | Type | Description | Default Values |
|-----------|------|-------------|----------------|
| `alg` | string | Algorithm identifier | mend, efk, enn, ft |
| `train_base` | boolean | Whether to train base model parameters | Varies by algorithm |
| `lr` | float | Base learning rate for meta-parameters | Algorithm-specific |
| `edit_lr` | float | Learning rate for edit operations | Algorithm-specific |

```mermaid
graph LR
    subgraph "Common Parameter Usage"
        A["alg"] --> B["Algorithm Selection Logic"]
        C["train_base"] --> D["Base Model Training"]
        E["lr"] --> F["Meta-Parameter Updates"]
        G["edit_lr"] --> H["Edit-Specific Updates"]
    end
    
    subgraph "Algorithm Classes"
        B --> I["MEND"]
        B --> J["EFK"] 
        B --> K["ENN"]
        B --> L["FT"]
    end
```

**Sources:** [config/alg/mend.yaml:3-7](), [config/alg/efk.yaml:3-5](), [config/alg/enn.yaml:3-4](), [config/alg/ft.yaml:3-5]()

## MEND Algorithm Configuration

The MEND algorithm configuration [config/alg/mend.yaml]() contains the most extensive set of parameters, controlling the gradient transformation network architecture and training behavior.

### Core MEND Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `lr` | float | 1e-6 | Meta-learning rate for MEND parameters |
| `edit_lr` | float | 1e-4 | Learning rate for applying edits |
| `lr_lr` | float | 1e-4 | Learning rate for the learning rate itself |
| `train_base` | boolean | False | Whether to train base model parameters |

### MEND-Specific Architecture Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `mend.one_sided` | boolean | False | Use one-sided gradient transformation |
| `mend.n_hidden` | int | 1 | Number of hidden layers in transformation network |
| `mend.hidden_dim` | int | null | Hidden dimension size (null = auto-compute) |
| `mend.init` | string | "id" | Initialization strategy for transformation network |
| `mend.norm` | boolean | True | Apply normalization to gradients |
| `mend.combine` | boolean | True | Combine multiple gradient components |
| `mend.x_only` | boolean | False | Only use input activations for conditioning |
| `mend.delta_only` | boolean | False | Only use gradient deltas for transformation |
| `mend.act` | string | "relu" | Activation function for transformation network |
| `mend.rank` | int | 1920 | Rank constraint for low-rank approximations |
| `mend.mlp_class` | string | "IDMLP" | MLP class for gradient transformation |
| `mend.shared` | boolean | True | Share transformation network across layers |

```mermaid
graph TB
    subgraph "MEND Configuration Hierarchy"
        A["mend.yaml"] --> B["Global Parameters"]
        A --> C["mend Namespace"]
        
        B --> B1["lr: 1e-6"]
        B --> B2["edit_lr: 1e-4"] 
        B --> B3["lr_lr: 1e-4"]
        B --> B4["train_base: False"]
        
        C --> C1["Architecture Config"]
        C --> C2["Training Config"]
        C --> C3["Gradient Transform Config"]
        
        C1 --> C11["n_hidden: 1"]
        C1 --> C12["hidden_dim: null"]
        C1 --> C13["mlp_class: IDMLP"]
        C1 --> C14["rank: 1920"]
        
        C2 --> C21["init: id"]
        C2 --> C22["act: relu"]
        C2 --> C23["shared: True"]
        
        C3 --> C31["one_sided: False"]
        C3 --> C32["norm: True"]
        C3 --> C33["combine: True"]
        C3 --> C34["x_only: False"]
        C3 --> C35["delta_only: False"]
    end
```

**Sources:** [config/alg/mend.yaml:1-21]()

## EFK Algorithm Configuration

The EFK (Editing Factual Knowledge) algorithm has a minimal configuration focused on basic learning parameters.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `alg` | string | "efk" | Algorithm identifier |
| `train_base` | boolean | False | Whether to train base model parameters |
| `lr` | float | 1e-5 | Learning rate for EFK meta-parameters |

The EFK algorithm relies primarily on its OneShotLearner architecture with LSTM conditioning, requiring minimal hyperparameter tuning compared to other algorithms.

**Sources:** [config/alg/efk.yaml:1-6]()

## ENN Algorithm Configuration

The ENN (Editable Neural Networks) algorithm configuration controls meta-learning behavior using first-order MAML approximation.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `alg` | string | "enn" | Algorithm identifier |
| `train_base` | boolean | True | Whether to train base model parameters |
| `enn.first_order` | boolean | False | Use first-order MAML approximation |
| `enn.n_edit_steps` | int | 1 | Number of inner loop update steps |

```mermaid
graph LR
    subgraph "ENN Meta-Learning Configuration"
        A["enn.yaml"] --> B["Meta-Learning Setup"]
        
        B --> C["train_base: True"]
        B --> D["enn.first_order: False"]
        B --> E["enn.n_edit_steps: 1"]
        
        C --> F["Base Model Training"]
        D --> G["Second-Order Gradients"]
        E --> H["Inner Loop Updates"]
    end
```

**Sources:** [config/alg/enn.yaml:1-8]()

## FT Algorithm Configuration

The Fine-Tuning algorithm provides the most comprehensive configuration options, including locality regularization and optimization settings.

### Core FT Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `alg` | string | "ft" | Algorithm identifier |
| `train_base` | boolean | False | Whether to train base model parameters |
| `edit_lr` | float | 5e-6 | Learning rate for fine-tuning updates |

### FT-Specific Configuration

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `ft.verbose` | boolean | false | Enable verbose logging during editing |
| `ft.max_edit_steps` | int | 100 | Maximum number of fine-tuning steps |
| `ft.time_limit` | float | null | Time limit for editing process |
| `ft.rank` | int | null | Rank for low-rank adaptation (null = full rank) |
| `ft.opt` | string | "RMSprop" | Optimizer for fine-tuning |
| `ft.init_std` | float | 0.01 | Standard deviation for parameter initialization |

### Locality Configuration

The FT algorithm includes sophisticated locality preservation settings to prevent catastrophic forgetting:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `ft.locality.enabled` | boolean | false | Enable locality regularization |
| `ft.locality.oracle` | boolean | true | Use oracle locality computation |
| `ft.locality.cedit` | float | 1e-2 | Locality regularization strength |
| `ft.locality.batch_size` | int | 1 | Batch size for locality evaluation |

```mermaid
graph TB
    subgraph "FT Configuration Structure"
        A["ft.yaml"] --> B["Core Parameters"]
        A --> C["ft Namespace"]
        
        B --> B1["edit_lr: 5e-6"]
        B --> B2["train_base: False"]
        
        C --> C1["Training Control"]
        C --> C2["Optimization"]
        C --> C3["Locality"]
        
        C1 --> C11["verbose: false"]
        C1 --> C12["max_edit_steps: 100"]
        C1 --> C13["time_limit: null"]
        
        C2 --> C21["opt: RMSprop"]
        C2 --> C22["init_std: 0.01"]
        C2 --> C23["rank: null"]
        
        C3 --> C31["enabled: false"]
        C3 --> C32["oracle: true"]
        C3 --> C33["cedit: 1e-2"]
        C3 --> C34["batch_size: 1"]
    end
```

**Sources:** [config/alg/ft.yaml:1-18]()

## Configuration Override Patterns

Algorithm configurations can be overridden at runtime using Hydra's parameter override syntax:

```bash
# Override MEND learning rates
python -m run alg=mend lr=1e-5 edit_lr=5e-4

# Enable FT locality regularization
python -m run alg=ft ft.locality.enabled=true ft.locality.cedit=5e-3

# Configure ENN for more inner steps
python -m run alg=enn enn.n_edit_steps=3 enn.first_order=true
```

The configuration system supports nested parameter overrides and complex composition patterns for advanced experimentation scenarios.

**Sources:** [config/alg/mend.yaml:1-21](), [config/alg/efk.yaml:1-6](), [config/alg/enn.yaml:1-8](), [config/alg/ft.yaml:1-18]()

---

# Page: Model Configuration

# Model Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/model/bart-base.yaml](config/model/bart-base.yaml)
- [config/model/bert-base.yaml](config/model/bert-base.yaml)
- [config/model/distilgpt2.yaml](config/model/distilgpt2.yaml)
- [config/model/gpt2.yaml](config/model/gpt2.yaml)
- [config/model/t5small.yaml](config/model/t5small.yaml)

</details>



This page covers the configuration of different model types supported by MEND, including their structure, parameter specifications, and integration with the editing algorithms. Model configurations define which models to load, which parameters are editable, and how tokenizers are handled. For algorithm-specific configurations, see [Algorithm Configuration](#6.1). For advanced model setups including larger variants, see [Advanced Model Configurations](#6.3).

## Configuration File Structure

Model configurations in MEND follow a standardized YAML structure located in the `config/model/` directory. Each configuration file specifies the model class, tokenizer, editable parameters, and optional pre-trained checkpoints.

```mermaid
graph TB
    subgraph "Model Configuration Structure"
        A["Model Config YAML"] --> B["name: model_identifier"]
        A --> C["class_name: ModelClass"]
        A --> D["tokenizer_class: TokenizerClass"]
        A --> E["tokenizer_name: tokenizer_id"]
        A --> F["inner_params: []"]
        A --> G["pt: checkpoint_path"]
        
        F --> F1["Layer-specific parameters"]
        F --> F2["MLP weight matrices"]
        F --> F3["Feed-forward components"]
        
        G --> G1["Pre-trained checkpoints"]
        G --> G2["Task-specific models"]
    end
    
    subgraph "Runtime Usage"
        H["Hydra Configuration"] --> I["Model Loading"]
        I --> J["Parameter Selection"]
        J --> K["Editing Algorithm"]
        
        B --> I
        C --> I
        D --> I
        E --> I
        F1 --> J
        F2 --> J
        F3 --> J
        G1 --> I
        G2 --> I
    end
```

**Model Configuration Components**

| Component | Purpose | Example Values |
|-----------|---------|----------------|
| `name` | HuggingFace model identifier or path | `gpt2`, `bert-base-uncased` |
| `class_name` | Model class to instantiate | `GPT2LMHeadModel`, `BertClassifier` |
| `tokenizer_class` | Tokenizer class for text processing | `GPT2TokenizerFast`, `BertTokenizerFast` |
| `tokenizer_name` | Tokenizer identifier | `gpt2`, `bert-base-uncased` |
| `inner_params` | List of editable parameter names | Layer-specific weight matrices |
| `pt` | Pre-trained checkpoint path | Task-specific model files |

Sources: [config/model/gpt2.yaml:1-11](), [config/model/bert-base.yaml:1-12](), [config/model/bart-base.yaml:1-15]()

## Supported Model Types

MEND supports three primary model architectures, each optimized for different experimental tasks and editing approaches.

```mermaid
graph TB
    subgraph "GPT-Style Models"
        A["GPT2LMHeadModel"] --> A1["gpt2.yaml"]
        A --> A2["distilgpt2.yaml"]
        A1 --> A3["Text Generation Tasks"]
        A2 --> A3
        A3 --> A4["WikiText/OpenWebText"]
    end
    
    subgraph "BERT-Style Models" 
        B["BertClassifier"] --> B1["bert-base.yaml"]
        B1 --> B2["Fact Checking Tasks"]
        B2 --> B3["FEVER Dataset"]
    end
    
    subgraph "Seq2Seq Models"
        C["BartForConditionalGeneration"] --> C1["bart-base.yaml"]
        C --> C2["AutoModelForSeq2SeqLM"]
        C2 --> C3["t5small.yaml"]
        C1 --> C4["Question Answering Tasks"]
        C3 --> C4
        C4 --> C5["zsRE/Natural Questions"]
    end
    
    subgraph "Tokenizer Mapping"
        D["GPT2TokenizerFast"] --> A
        E["BertTokenizerFast"] --> B
        F["BartTokenizerFast"] --> C1
        G["AutoTokenizer"] --> C2
    end
```

**Model Type Compatibility Matrix**

| Model Type | Experiment | Configuration Files | Key Features |
|------------|------------|-------------------|--------------|
| GPT-2 variants | Text generation (`gen`) | `gpt2.yaml`, `distilgpt2.yaml` | Autoregressive language modeling |
| BERT variants | Fact checking (`fc`) | `bert-base.yaml` | Classification head for FEVER |
| BART variants | Question answering (`qa`) | `bart-base.yaml` | Encoder-decoder architecture |
| T5 variants | Question answering (`qa`) | `t5small.yaml` | Text-to-text transfer |

Sources: [config/model/gpt2.yaml:1-2](), [config/model/bert-base.yaml:1-2](), [config/model/bart-base.yaml:1-2](), [config/model/t5small.yaml:1-2]()

## Inner Parameters Selection

The `inner_params` field specifies which model parameters are subject to editing by the algorithms. Parameter selection follows architectural patterns targeting feed-forward network components in transformer layers.

```mermaid
graph TB
    subgraph "GPT-2 Inner Parameters"
        A["transformer.h.{layer}.mlp"] --> A1["c_fc.weight"]
        A --> A2["c_proj.weight"] 
        A1 --> A3["Feed-forward input projection"]
        A2 --> A4["Feed-forward output projection"]
    end
    
    subgraph "BERT Inner Parameters"
        B["model.encoder.layer.{layer}"] --> B1["intermediate.dense.weight"]
        B --> B2["output.dense.weight"]
        B1 --> B3["MLP intermediate layer"]
        B2 --> B4["MLP output layer"]
    end
    
    subgraph "BART/T5 Inner Parameters"
        C["encoder.block.{layer}.layer.1"] --> C1["DenseReluDense.wi_0.weight"]
        C --> C2["DenseReluDense.wo.weight"]
        C1 --> C3["Feed-forward input weights"]
        C2 --> C4["Feed-forward output weights"]
        
        D["decoder.block.{layer}.layer.2"] --> C1
        D --> C2
    end
    
    subgraph "Layer Selection Strategy"
        E["Late Layers Preferred"] --> E1["Higher semantic abstraction"]
        E --> E2["Task-specific representations"]
        E1 --> E3["Layers 9-11 for GPT-2"]
        E2 --> E4["Layers 6-7 for T5"]
    end
```

**Parameter Selection Patterns by Model Type**

| Model Architecture | Layer Range | Parameter Pattern | Rationale |
|-------------------|-------------|-------------------|-----------|
| GPT-2 (12 layers) | Layers 9-11 | `transformer.h.{N}.mlp.{component}.weight` | Late layers capture task-specific knowledge |
| BERT (12 layers) | Layers 9-11 | `model.encoder.layer.{N}.{component}.weight` | Higher layers for semantic editing |
| BART (6 layers) | Layers 4-5 | `model.{encoder/decoder}.layers.{N}.fc{1/2}.weight` | Later layers in smaller architecture |
| T5 (8 layers) | Layers 6-7 | `{encoder/decoder}.block.{N}.layer.{component}.weight` | Top layers for knowledge representation |

Sources: [config/model/gpt2.yaml:5-11](), [config/model/bert-base.yaml:5-11](), [config/model/bart-base.yaml:5-13](), [config/model/t5small.yaml:5-13]()

## Pre-trained Checkpoints

Model configurations can specify pre-trained checkpoints for task-specific models that have been fine-tuned beyond their base HuggingFace versions.

**Checkpoint Configuration**

| Model | Checkpoint Path | Purpose |
|-------|----------------|---------|
| BART-base | `${hydra:runtime.cwd}/data/zsre/QA_model.ckpt` | Question answering fine-tuned model |
| BERT-base | `${hydra:runtime.cwd}/data/fever/FC_model.ckpt` | Fact checking fine-tuned model |
| T5-small | `null` | Uses base HuggingFace model |
| GPT models | Not specified | Uses base HuggingFace model |

The `${hydra:runtime.cwd}` variable resolves to the current working directory at runtime, allowing for flexible checkpoint paths relative to the project root.

Sources: [config/model/bart-base.yaml:15](), [config/model/bert-base.yaml:13](), [config/model/t5small.yaml:15]()

## Model Loading and Integration

Model configurations integrate with the broader MEND system through the Hydra configuration framework, enabling algorithm-model-experiment compatibility.

```mermaid
graph LR
    subgraph "Configuration Selection"
        A["model=gpt2"] --> B["config/model/gpt2.yaml"]
        C["model=bert-base"] --> D["config/model/bert-base.yaml"]
        E["model=bart-base"] --> F["config/model/bart-base.yaml"]
    end
    
    subgraph "Model Instantiation"
        B --> G["Load GPT2LMHeadModel"]
        D --> H["Load BertClassifier"]  
        F --> I["Load BartForConditionalGeneration"]
        
        G --> J["GPT2TokenizerFast"]
        H --> K["BertTokenizerFast"]
        I --> L["BartTokenizerFast"]
    end
    
    subgraph "Parameter Extraction"
        G --> M["Extract inner_params"]
        H --> M
        I --> M
        
        M --> N["transformer.h.*.mlp.*.weight"]
        M --> O["model.encoder.layer.*.*.weight"]
        M --> P["model.*.layers.*.fc*.weight"]
    end
    
    subgraph "Algorithm Integration"
        N --> Q["MEND/EFK/ENN/FT"]
        O --> Q
        P --> Q
        
        Q --> R["Model Editing Operations"]
    end
```

The model configuration system enables flexible experimentation by decoupling model specification from algorithm implementation, allowing any supported algorithm to work with any compatible model type.

Sources: [config/model/gpt2.yaml:1-11](), [config/model/bert-base.yaml:1-12](), [config/model/bart-base.yaml:1-15](), [config/model/distilgpt2.yaml:1-12](), [config/model/t5small.yaml:1-15]()

---

# Page: Advanced Model Configurations

# Advanced Model Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/model/gpt2large.yaml](config/model/gpt2large.yaml)
- [config/model/gpt2medium.yaml](config/model/gpt2medium.yaml)
- [config/model/gpt2xl.yaml](config/model/gpt2xl.yaml)
- [config/model/gptj.yaml](config/model/gptj.yaml)
- [config/model/gptneo27.yaml](config/model/gptneo27.yaml)
- [config/model/t5large.yaml](config/model/t5large.yaml)
- [config/model/t5xl.yaml](config/model/t5xl.yaml)
- [config/model/t5xxl.yaml](config/model/t5xxl.yaml)

</details>



This document covers configuration patterns for larger and more specialized model architectures in MEND, including GPT-2 variants (medium, large, XL), EleutherAI models (GPT-J, GPT-Neo), and larger T5 models (large, XL, XXL). These configurations require different parameter targeting strategies and architectural considerations compared to the base models covered in [Model Configuration](#6.2).

For basic model configuration patterns and smaller models, see [Model Configuration](#6.2). For algorithm-specific configuration options, see [Algorithm Configuration](#6.1).

## Large Language Model Configurations

MEND supports several families of large language models, each requiring specific configuration patterns for effective model editing. The key principle across all configurations is targeting the final layers of the model, as these contain the most task-specific knowledge.

### GPT-2 Model Family

The GPT-2 model family configurations demonstrate a consistent pattern of targeting the final three transformer layers for editing, with layer indices scaling based on model size.

```mermaid
graph TB
    subgraph "GPT2_Family"["GPT-2 Model Family Layer Targeting"]
        A["gpt2-medium"]
        B["gpt2-large"] 
        C["gpt2-xl"]
        
        A --> A1["Layers 21-23<br/>(24 total layers)"]
        B --> B1["Layers 33-35<br/>(36 total layers)"]
        C --> C1["Layers 45-47<br/>(48 total layers)"]
        
        A1 --> A2["transformer.h.21.mlp.c_proj.weight<br/>transformer.h.21.mlp.c_fc.weight"]
        B1 --> B2["transformer.h.33.mlp.c_proj.weight<br/>transformer.h.33.mlp.c_fc.weight"]
        C1 --> C2["transformer.h.45.mlp.c_proj.weight<br/>transformer.h.45.mlp.c_fc.weight"]
    end
    
    subgraph "Pattern"["Common Pattern"]
        D["Final 3 Layers"]
        E["MLP Components Only"]
        F["c_proj + c_fc weights"]
    end
    
    A1 --> D
    B1 --> D
    C1 --> D
    
    A2 --> E
    B2 --> E
    C2 --> E
    
    E --> F
```

**Sources:** [config/model/gpt2medium.yaml:1-11](), [config/model/gpt2large.yaml:1-11](), [config/model/gpt2xl.yaml:1-11]()

| Model Size | Total Layers | Target Layers | Configuration File |
|------------|--------------|---------------|-------------------|
| GPT-2 Medium | 24 | 21-23 | `gpt2medium.yaml` |
| GPT-2 Large | 36 | 33-35 | `gpt2large.yaml` |
| GPT-2 XL | 48 | 45-47 | `gpt2xl.yaml` |

Each configuration targets the MLP (Multi-Layer Perceptron) components within transformer blocks, specifically:
- `c_fc.weight`: Feed-forward input projection weights
- `c_proj.weight`: Feed-forward output projection weights

### EleutherAI Model Configurations

EleutherAI models use different architectural patterns and naming conventions compared to OpenAI's GPT-2 models.

```mermaid
graph TB
    subgraph "EleutherAI_Models"["EleutherAI Model Architectures"]
        A["GPTJForCausalLM<br/>gpt-j-6B"]
        B["GPTNeoForCausalLM<br/>gpt-neo-2.7B"]
        
        A --> A1["28 total layers<br/>Target: 25-27"]
        B --> B1["32 total layers<br/>Target: 29-31"]
        
        A1 --> A2["transformer.h.25.mlp.fc_in.weight<br/>transformer.h.25.mlp.fc_out.weight"]
        B1 --> B2["transformer.h.29.mlp.c_fc.weight<br/>transformer.h.29.mlp.c_proj.weight"]
    end
    
    subgraph "Tokenizers"["Tokenizer Configuration"]
        C["AutoTokenizer<br/>(GPT-J)"]
        D["GPT2TokenizerFast<br/>(GPT-Neo)"]
    end
    
    A --> C
    B --> D
```

**Sources:** [config/model/gptj.yaml:1-11](), [config/model/gptneo27.yaml:1-11]()

**GPT-J 6B Configuration:**
- Uses `GPTJForCausalLM` class with `AutoTokenizer`
- Targets layers 25-27 out of 28 total layers
- MLP weights: `fc_in.weight` and `fc_out.weight`

**GPT-Neo 2.7B Configuration:**
- Uses `GPTNeoForCausalLM` class with `GPT2TokenizerFast`
- Targets layers 29-31 out of 32 total layers  
- MLP weights: `c_fc.weight` and `c_proj.weight` (same as GPT-2)

## T5 Model Family Configurations

T5 models use a sequence-to-sequence architecture with separate encoder and decoder components, requiring configuration of both parts for effective editing.

```mermaid
graph TB
    subgraph "T5_Architecture"["T5 Model Architecture"]
        A["Encoder Blocks"]
        B["Decoder Blocks"]
        
        A --> A1["Block 22-23<br/>DenseReluDense Layers"]
        B --> B1["Block 22-23<br/>DenseReluDense Layers"]
        
        A1 --> A2["encoder.block.22.layer.1.DenseReluDense"]
        B1 --> B2["decoder.block.22.layer.2.DenseReluDense"]
    end
    
    subgraph "T5_Variants"["T5 Model Variants"]
        C["t5-large<br/>24 blocks each"]
        D["t5-xl<br/>24 blocks each"] 
        E["t5-xxl<br/>24 blocks each"]
        
        C --> C1["wi.weight + wo.weight"]
        D --> D1["wi_0.weight + wo.weight"]
        E --> E1["wi_0.weight + wo.weight"]
    end
    
    A2 --> C
    B2 --> C
    A2 --> D
    B2 --> D
    A2 --> E
    B2 --> E
```

**Sources:** [config/model/t5large.yaml:1-14](), [config/model/t5xl.yaml:1-14](), [config/model/t5xxl.yaml:1-14]()

### T5 Weight Naming Differences

T5 models show an important architectural difference between sizes:

| Model Size | Input Weight | Output Weight | Architecture |
|------------|--------------|---------------|--------------|
| T5-Large | `wi.weight` | `wo.weight` | Standard feedforward |
| T5-XL | `wi_0.weight` | `wo.weight` | Gated feedforward |
| T5-XXL | `wi_0.weight` | `wo.weight` | Gated feedforward |

The larger T5 models (XL and XXL) use a gated feedforward architecture where `wi_0` represents the first input projection in the gating mechanism, while T5-Large uses a simpler single input projection `wi`.

## Configuration Pattern Analysis

### Layer Selection Strategy

All advanced model configurations follow a consistent strategy for layer selection:

```mermaid
graph LR
    A["Total Model Layers"] --> B["Final 10-15%"]
    B --> C["Target Final 3 Layers"]
    C --> D["MLP/FFN Components Only"]
    D --> E["Input + Output Projections"]
    
    F["GPT-2 Medium: 24 layers"] --> G["Layers 21-23"]
    H["GPT-J: 28 layers"] --> I["Layers 25-27"]
    J["T5-XL: 24 blocks"] --> K["Blocks 22-23"]
    
    G --> E
    I --> E
    K --> E
```

**Sources:** All model configuration files in [config/model/]()

### Memory and Computational Considerations

Larger models require careful consideration of computational resources:

| Model | Parameters | Memory (FP16) | Recommended GPU Memory |
|-------|------------|---------------|----------------------|
| GPT-2 Medium | 345M | ~700MB | 4GB+ |
| GPT-2 Large | 774M | ~1.5GB | 8GB+ |
| GPT-2 XL | 1.5B | ~3GB | 12GB+ |
| GPT-J 6B | 6B | ~12GB | 24GB+ |
| T5-XL | 3B | ~6GB | 16GB+ |
| T5-XXL | 11B | ~22GB | 40GB+ |

## Advanced Configuration Patterns

### Model Loading Configuration

Advanced models often require specific loading configurations:

```yaml
# Common pattern for large models
name: model-identifier-or-path
class_name: AutoModelForSeq2SeqLM  # or specific class
tokenizer_class: AutoTokenizer
tokenizer_name: same-as-model-name
pt: null  # Disable pretraining for some models
```

The `pt: null` setting in T5 configurations [config/model/t5large.yaml:15]() disables additional pretraining phases that may not be necessary for model editing tasks.

### Parameter Targeting Principles

The parameter selection in advanced configurations follows these principles:

1. **Final Layer Targeting**: Edit parameters in the final 10-15% of model layers
2. **MLP/FFN Focus**: Target feed-forward network components rather than attention
3. **Symmetric Coverage**: For encoder-decoder models, target both components
4. **Weight Type Consistency**: Target the same weight types across all selected layers

**Sources:** [config/model/gpt2medium.yaml:5-11](), [config/model/gpt2large.yaml:5-11](), [config/model/gpt2xl.yaml:5-11](), [config/model/gptj.yaml:5-11](), [config/model/gptneo27.yaml:5-11](), [config/model/t5large.yaml:5-13](), [config/model/t5xl.yaml:5-13](), [config/model/t5xxl.yaml:5-13]()

---

# Page: Data Management

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data_classes/fever.py](data_classes/fever.py)
- [data_classes/nq.py](data_classes/nq.py)

</details>



This document covers MEND's data management system, including dataset loading, preprocessing, batch generation, and the locality evaluation system used to prevent catastrophic forgetting during model editing. For information about configuring specific model parameters, see [Model Configuration](#6.2). For details about experiment types and their data requirements, see [Experiments](#5).

## Data Directory Structure and Setup

MEND expects data to be organized in the `mend/data/` directory structure. The data must be downloaded from Google Drive and extracted into the appropriate subdirectories.

```mermaid
graph TB
    subgraph "mend/data/ Directory Structure"
        A["mend/data/"] --> B["fever/"]
        A --> C["nq/"]
        A --> D["zsre/"]
        A --> E["wikitext/"]
        A --> F["openwebtext/"]
        
        B --> B1["train.jsonl"]
        B --> B2["validation.jsonl"]
        
        C --> C1["train.json"]
        C --> C2["validation.json"]
        
        D --> D1["zsre_mend_train.json"]
        D --> D2["zsre_mend_eval.json"]
        
        E --> E1["wikitext-103/"]
        F --> F1["webtext/"]
    end
    
    subgraph "Experiment Data Mapping"
        G["Text Generation (gen)"] --> E
        G --> F
        H["Fact Checking (fc)"] --> B
        I["Question Answering (qa)"] --> C
        I --> D
    end
```

**Data Directory Setup Process**
Sources: [README.md:18-23]()

## Dataset Classes and Loading

MEND implements specialized dataset classes for each experiment type, with common patterns for edit batch generation and locality evaluation.

### FEVER Dataset Class

The `BinaryAugmentedKILT` class handles FEVER fact-checking data with support for binary classification and conditional formatting.

```mermaid
graph LR
    subgraph "BinaryAugmentedKILT Class Structure"
        A["BinaryAugmentedKILT"] --> B["__init__()"]
        A --> C["__getitem__()"]
        A --> D["collate_fn()"]
        A --> E["edit_generator()"]
        
        B --> B1["tokenizer"]
        B --> B2["data_path"]
        B --> B3["config"]
        B --> B4["max_length"]
        
        C --> C1["label extraction"]
        C --> C2["rephrase selection"]
        C --> C3["cond_flip/cond_orig"]
        
        D --> D1["batch tokenization"]
        D --> D2["label manipulation"]
        D --> D3["flip_label logic"]
        
        E --> E1["EditBatchSampler"]
        E --> E2["edit_idxs/loc_idxs"]
        E --> E3["batch generation"]
    end
```

**Key Features:**
- **Binary Classification**: Converts FEVER labels to boolean values using `POSITIVE_CLASS = "SUPPORTS"` [data_classes/fever.py:9]()
- **Conditional Formatting**: Creates `cond_flip` and `cond_orig` strings for model conditioning [data_classes/fever.py:49-58]()
- **Rephrase Support**: Randomly selects from `filtered_rephrases` for generalization testing [data_classes/fever.py:42]()

Sources: [data_classes/fever.py:12-123]()

### Natural Questions Dataset Class

The `NQDataset` class provides a simpler interface for question-answering data with automatic generation capabilities.

```mermaid
graph TB
    subgraph "NQDataset Class Methods"
        A["NQDataset"] --> B["__init__()"]
        A --> C["__getitem__()"]
        A --> D["generate()"]
        
        B --> B1["questions"]
        B --> B2["answers"]
        B --> B3["tokenizer"]
        
        C --> C1["index modulo"]
        C --> C2["question/answer pair"]
        
        D --> D1["datasets.load_dataset()"]
        D --> D2["process() function"]
        D --> D3["extract() function"]
        D --> D4["train.json/validation.json"]
    end
    
    subgraph "Data Processing Pipeline"
        E["Raw Natural Questions"] --> F["process()"]
        F --> G["capitalize + question_mark"]
        G --> H["extract short answers"]
        H --> I["JSON output files"]
    end
```

**Data Generation Process:**
- **Text Processing**: Capitalizes first letter and adds question marks [data_classes/nq.py:24-30]()
- **Answer Extraction**: Selects shortest answers from annotations [data_classes/nq.py:34-36]()
- **File Output**: Generates separate train/validation JSON files [data_classes/nq.py:46-49]()

Sources: [data_classes/nq.py:4-57]()

## Locality Evaluation System

The locality evaluation system prevents catastrophic forgetting by using different datasets for edit training and locality assessment. This ensures that model edits don't degrade performance on unrelated tasks.

### Model-Specific Locality Configuration

```mermaid
graph TB
    subgraph "Locality Data Overrides"
        A["Model Configuration"] --> B["distilgpt2"]
        A --> C["bert-base"]
        A --> D["bart-base"]
        
        B --> B1["data.wiki_webtext=False"]
        B --> B2["Prevents WikiText in locality"]
        B --> B3["Uses OpenWebText only"]
        
        C --> C1["Standard configuration"]
        C --> C2["Uses Natural Questions"]
        
        D --> D1["data.zsre_nq=False"]
        D --> D2["Prevents zsRE in locality"]
        D --> D3["Uses alternative data"]
    end
    
    subgraph "Locality Evaluation Logic"
        E["Training Data"] --> F["Edit Examples"]
        G["Separate Dataset"] --> H["Locality Examples"]
        F --> I["Model Editing"]
        H --> J["Performance Assessment"]
        I --> K["Edited Model"]
        J --> L["Locality Score"]
    end
```

**Configuration Rationale:**
- **DistilGPT-2**: Fine-tuned on WikiText, so `wiki_webtext=False` prevents data leakage [README.md:41-43]()
- **BART-base**: Uses `zsre_nq=False` to avoid zsRE data in locality evaluation [README.md:43]()
- **Natural Questions vs zsRE**: Training uses Natural Questions for drawdown computation in QA experiments [README.md:39-40]()

Sources: [README.md:38-43]()

## Multi-Edit Batch Processing

MEND supports processing multiple edits simultaneously using a specialized batch sizing convention that separates edit examples from locality (drawdown) examples.

### Batch Size Convention

```mermaid
graph LR
    subgraph "Multi-Edit Batch Configuration"
        A["data.n_edits=5"] --> B["Number of edits"]
        C["batch_size=6"] --> D["Total batch size"]
        E["val_batch_size=6"] --> F["Validation batch size"]
        
        B --> G["5 edit examples"]
        D --> H["6 total examples"]
        G --> I["Apply model edits"]
        
        subgraph "Batch Composition"
            J["Batch[0:5]"] --> K["Edit Examples"]
            L["Batch[5]"] --> M["Drawdown Example"]
        end
        
        K --> N["Edit Loss Computation"]
        M --> O["Locality Loss Computation"]
        N --> P["Combined Training Loss"]
        O --> P
    end
```

**Batch Processing Logic:**
- **Edit Examples**: First `n_edits` examples used for model editing [README.md:48-51]()
- **Drawdown Example**: Remaining example(s) used for locality assessment [README.md:51]()
- **Loss Combination**: Edit and locality losses are combined during training

### EditBatchSampler Integration

The `EditBatchSampler` utility class coordinates the selection of edit and locality indices for batch generation.

```mermaid
graph TB
    subgraph "EditBatchSampler Workflow"
        A["EditBatchSampler"] --> B["sample()"]
        B --> C["edit_idxs"]
        B --> D["loc_idxs"]
        
        C --> E["Single edit example"]
        D --> F["Multiple locality examples"]
        
        E --> G["idxs = loc_idxs + edit_idxs"]
        F --> G
        
        G --> H["collate_fn()"]
        H --> I["edit_inner"]
        H --> J["edit_outer"]
        H --> K["loc"]
        H --> L["cond"]
    end
    
    subgraph "Batch Structure Output"
        M["edit_inner"] --> M1["Last batch element"]
        N["edit_outer"] --> N1["Rephrase or same as inner"]
        O["loc"] --> O1["All but last elements"]
        P["cond"] --> P1["Conditioning information"]
    end
```

**Sampling Strategy:**
- **Memorize Mode**: `config.single_batch` controls whether to use the same batch repeatedly [data_classes/fever.py:97]()
- **Index Selection**: `edit_idxs` contains exactly one element, `loc_idxs` contains the rest [data_classes/fever.py:100-101]()
- **Batch Assembly**: Locality examples come first, edit example comes last [data_classes/fever.py:101-102]()

Sources: [README.md:45-52](), [data_classes/fever.py:94-123]()

## Data Configuration Options

### Experiment-Specific Data Flags

| Flag | Purpose | Default | Models Affected |
|------|---------|---------|-----------------|
| `data.wiki_webtext` | Use WikiText for locality evaluation | `True` | distilgpt2, gpt2 variants |
| `data.zsre_nq` | Use zsRE for locality evaluation | `True` | BART, T5 variants |
| `data.rephrase` | Use rephrased inputs for edit evaluation | Varies | All models |
| `data.n_edits` | Number of simultaneous edits | `1` | All models |

### Tokenization and Length Limits

```mermaid
graph LR
    subgraph "Tokenization Pipeline"
        A["Raw Text"] --> B["tokenizer()"]
        B --> C["return_tensors='pt'"]
        B --> D["padding=True"]
        B --> E["max_length"]
        B --> F["truncation=True"]
        
        C --> G["PyTorch Tensors"]
        D --> H["Batch Padding"]
        E --> I["Length Truncation"]
        F --> I
        
        G --> J["input_ids"]
        G --> K["attention_mask"]
        H --> J
        H --> K
        I --> J
        I --> K
    end
```

**Tokenization Parameters:**
- **Max Length**: Configurable per dataset (e.g., `max_length=32` for FEVER) [data_classes/fever.py:18]()
- **Padding Strategy**: Always pad to maximum length in batch [data_classes/fever.py:82]()
- **Tensor Format**: PyTorch tensors for direct model input [data_classes/fever.py:79]()

Sources: [data_classes/fever.py:77-92]()

---

# Page: Multi-Edit Experiments

# Multi-Edit Experiments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config/config.yaml](config/config.yaml)

</details>



This document covers the configuration and execution of multi-edit experiments in MEND, where multiple model edits are applied within a single training or validation batch. Multi-edit experiments enable testing the system's ability to handle sequential edits and measure performance degradation (drawdown) across multiple modifications.

For information about single-edit workflows and basic algorithm usage, see [Getting Started](#2). For details about the underlying model editing algorithms, see [Model Editing Algorithms](#4).

## Batch Configuration for Multi-Edit Experiments

Multi-edit experiments require careful configuration of batch sizing parameters to properly allocate examples between edits and drawdown computation. The key parameters work together to define how many edits are performed per batch and how locality is measured.

### Core Configuration Parameters

The multi-edit system uses three primary configuration parameters:

| Parameter | Purpose | Example Value |
|-----------|---------|---------------|
| `data.n_edits` | Number of edits to apply per batch | 5 |
| `batch_size` | Total training batch size | 6 |
| `val_batch_size` | Total validation batch size | 6 |

In this configuration, each batch contains `n_edits` examples for applying model edits, plus `batch_size - n_edits` examples for computing drawdown (locality evaluation).

```mermaid
graph TD
    A["Batch Configuration"] --> B["data.n_edits=5"]
    A --> C["batch_size=6"] 
    A --> D["val_batch_size=6"]
    
    B --> E["5 Edit Examples"]
    C --> F["1 Drawdown Example"]
    D --> G["1 Locality Example"]
    
    E --> H["Sequential Model Editing"]
    F --> I["Training Locality Loss"]
    G --> J["Validation Locality Metrics"]
    
    H --> K["Combined Training Objective"]
    I --> K
    
    J --> L["Multi-Edit Performance Evaluation"]
```

Sources: [README.md:45-52](), [config/config.yaml:49]()

## Training Batch Processing

During training, each batch is divided into edit examples and drawdown examples. The edit examples are processed sequentially to simulate multiple consecutive edits, while the drawdown examples measure how well the model retains performance on unrelated tasks.

### Sequential Edit Application

The training process applies edits in sequence within each batch:

```mermaid
graph LR
    A["Training Batch (size=6)"] --> B["Edit Examples (n=5)"]
    A --> C["Drawdown Example (n=1)"]
    
    B --> D["Edit 1"] --> E["Edit 2"] --> F["Edit 3"] --> G["Edit 4"] --> H["Edit 5"]
    
    D --> I["Model State 1"]
    E --> J["Model State 2"] 
    F --> K["Model State 3"]
    G --> L["Model State 4"]
    H --> M["Model State 5"]
    
    M --> N["Final Edited Model"]
    
    C --> O["Compute Locality Loss"]
    N --> O
    
    O --> P["Combined Training Loss"]
```

### Loss Computation

The training loss combines edit performance across all edits with locality preservation:

- **Edit Loss**: Computed across all `n_edits` examples in the batch
- **Locality Loss**: Computed on the remaining `batch_size - n_edits` examples using the final edited model state
- **Combined Loss**: Weighted combination controlled by `cedit` and `cloc` parameters

Sources: [README.md:45-52](), [config/config.yaml:16-18]()

## Validation Batch Processing

Validation follows a similar pattern but focuses on measuring performance rather than computing gradients for training. The validation process evaluates both edit effectiveness and locality preservation.

```mermaid
graph TD
    A["Validation Batch (val_batch_size=6)"] --> B["Edit Examples (n=5)"]
    A --> C["Locality Examples (n=1)"]
    
    B --> D["Sequential Edit Application"]
    D --> E["Edit Success Metrics"]
    
    C --> F["Locality Evaluation"]
    F --> G["Drawdown Metrics"]
    
    E --> H["Multi-Edit Performance Report"]
    G --> H
    
    H --> I["Edit Success Rate"]
    H --> J["Locality Preservation"]
    H --> K["Performance Degradation"]
```

### Validation Metrics

Multi-edit validation tracks several key metrics:

- **Edit Success Rate**: Percentage of successful edits across all `n_edits` in the batch
- **Locality Preservation**: Performance on unrelated examples after all edits are applied
- **Sequential Performance**: How edit success changes across the sequence of edits
- **Drawdown Measurement**: Quantified performance degradation on held-out tasks

Sources: [README.md:45-52](), [config/config.yaml:51-55]()

## Configuration Examples

### Small-Scale Multi-Edit

For testing with a small number of edits:

```bash
python -m run +alg=mend +experiment=gen +model=distilgpt2 \
    data.n_edits=3 batch_size=4 val_batch_size=4 \
    data.wiki_webtext=False
```

This configuration applies 3 edits per batch with 1 example reserved for drawdown computation.

### Large-Scale Multi-Edit

For more intensive multi-edit experiments:

```bash
python -m run +alg=mend +experiment=gen +model=gpt2 \
    data.n_edits=10 batch_size=12 val_batch_size=12 \
    accumulate_bs=24
```

This configuration processes 10 edits per batch with 2 examples for drawdown, using gradient accumulation for larger effective batch sizes.

### Algorithm-Specific Considerations

Different algorithms may require different batch size relationships:

| Algorithm | Recommended Pattern | Notes |
|-----------|-------------------|-------|
| `mend` | `batch_size = n_edits + 1` | Standard multi-edit pattern |
| `efk` | `batch_size = n_edits + 2` | Extra locality examples for OneShotLearner |
| `enn` | `batch_size = n_edits * 2` | Inner/outer loop considerations |
| `ft` | `batch_size = n_edits + 1` | Conservative editing with locality |

Sources: [README.md:28-44](), [config/config.yaml:13-14]()

## Advanced Multi-Edit Patterns

### Experiment-Specific Configuration

Different experiment types require different approaches to multi-edit configuration:

```mermaid
graph TB
    A["Multi-Edit Configuration"] --> B["Text Generation (gen)"]
    A --> C["Fact Checking (fc)"]
    A --> D["Question Answering (qa)"]
    
    B --> E["WikiText/OpenWebText Locality"]
    B --> F["GPT Model Compatibility"]
    
    C --> G["FEVER Dataset Locality"]
    C --> H["BERT Model Constraints"]
    
    D --> I["Natural Questions Locality"]
    D --> J["Seq2Seq Model Requirements"]
    
    E --> K["data.wiki_webtext=False"]
    G --> L["Standard Configuration"]
    I --> M["data.zsre_nq=False"]
```

### Memory and Performance Considerations

Multi-edit experiments increase memory usage and computation time:

- **Memory Scaling**: Memory usage scales roughly linearly with `n_edits`
- **Computation Time**: Sequential edit application increases training time
- **Gradient Accumulation**: Use `accumulate_bs` to manage memory with large `n_edits`
- **Validation Frequency**: Consider adjusting `val_interval` for longer multi-edit runs

Sources: [README.md:38-44](), [config/config.yaml:15](), [config/config.yaml:11]()

---

# Page: Reference

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This page provides complete reference documentation for the MEND (Model Editing Networks using Gradient Decomposition) codebase. It covers the command-line interface, supported algorithms and experiments, configuration system, dependencies, and licensing information. For detailed explanations of individual algorithms, see [Model Editing Algorithms](#4). For configuration tutorials, see [Configuration System](#6).

## Command-Line Interface

The MEND framework uses a Hydra-based configuration system with the main entry point being the `run` module. All experiments are executed using the following pattern:

```bash
python -m run +alg=ALGORITHM +experiment=EXPERIMENT +model=MODEL [OVERRIDES...]
```

### Core Command Structure

```mermaid
graph LR
    A["python -m run"] --> B["+alg=ALGORITHM"]
    A --> C["+experiment=EXPERIMENT"] 
    A --> D["+model=MODEL"]
    A --> E["data.PARAM=VALUE"]
    A --> F["PARAM=VALUE"]
    
    B --> B1["mend"]
    B --> B2["efk"]
    B --> B3["enn"]
    B --> B4["ft"]
    
    C --> C1["gen"]
    C --> C2["fc"]
    C --> C3["qa"]
    
    D --> D1["distilgpt2"]
    D --> D2["gpt2"]
    D --> D3["bert-base"]
    D --> D4["bart-base"]
    
    E --> E1["data.wiki_webtext=False"]
    E --> E2["data.n_edits=5"]
    E --> E3["data.zsre_nq=False"]
```

**Command Line Interface Components**
Sources: [README.md:24-52]()

### Required Parameters

| Parameter | Description | Valid Values |
|-----------|-------------|--------------|
| `+alg` | Model editing algorithm | `mend`, `efk`, `enn`, `ft` |
| `+experiment` | Experimental setup | `gen`, `fc`, `qa` |
| `+model` | Base model configuration | See Model Reference below |

### Common Override Parameters

| Parameter | Description | Example Values |
|-----------|-------------|----------------|
| `data.wiki_webtext` | Use WikiText/OpenWebText for locality | `True`, `False` |
| `data.zsre_nq` | Use zsRE/Natural Questions data | `True`, `False` |
| `data.n_edits` | Number of edits per batch | `1`, `5`, `10` |
| `batch_size` | Training batch size | `6`, `32`, `64` |
| `val_batch_size` | Validation batch size | `6`, `32`, `64` |

### Multi-Edit Configuration

For multi-edit experiments, configure batch sizing with the convention that `n_edits` examples are used for edits and the remaining batch elements for drawdown computation:

```bash
python -m run +alg=mend +experiment=gen +model=distilgpt2 \
  data.n_edits=5 batch_size=6 val_batch_size=6
```

Sources: [README.md:45-52]()

## Algorithm Reference

### Supported Algorithms

```mermaid
graph TB
    subgraph "Algorithm_Implementations"
        A["mend"] --> A1["MendHparams"]
        A --> A2["MendRewriteExecutor"] 
        A --> A3["GradientTransform"]
        
        B["efk"] --> B1["EFKHparams"]
        B --> B2["OneShotLearner"]
        B --> B3["LSTM_Conditioner"]
        
        C["enn"] --> C1["ENNHparams"]
        C --> C2["FirstOrderMAML"]
        C --> C3["MetaLearning"]
        
        D["ft"] --> D1["FTHparams"]
        D --> D2["FineTuning"]
        D --> D3["LocalityRegularization"]
    end
    
    subgraph "Configuration_Files"
        E["config/alg/mend.yaml"]
        F["config/alg/efk.yaml"]
        G["config/alg/enn.yaml"]
        H["config/alg/ft.yaml"]
    end
    
    A --> E
    B --> F
    C --> G
    D --> H
```

**Algorithm-to-Code Mapping**
Sources: [README.md:30-31]()

| Algorithm | Full Name | Implementation Approach |
|-----------|-----------|------------------------|
| `mend` | Model Editing Networks using Gradient Decomposition | Gradient transformation networks |
| `efk` | Editing Factual Knowledge | LSTM-conditioned one-shot learning |
| `enn` | Editable Neural Networks | First-order MAML approximation |
| `ft` | Fine-Tuning | Conservative editing with locality loss |

## Experiment Reference

### Experiment-Model Compatibility Matrix

```mermaid
graph TB
    subgraph "Experiments"
        A["gen<br/>Text Generation"]
        B["fc<br/>Fact Checking"] 
        C["qa<br/>Question Answering"]
    end
    
    subgraph "Compatible_Models"
        A --> A1["GPT-style models<br/>distilgpt2, gpt2, gpt2-large"]
        B --> B1["BERT models<br/>bert-base"]
        C --> C1["Seq2seq models<br/>bart-base, t5-small, t5-base"]
    end
    
    subgraph "Required_Data"
        A --> A2["WikiText, OpenWebText"]
        B --> B2["FEVER dataset"]
        C --> C2["zsRE, Natural Questions"]
    end
    
    subgraph "Config_Files"
        A --> A3["config/experiment/gen.yaml"]
        B --> B3["config/experiment/fc.yaml"] 
        C --> C3["config/experiment/qa.yaml"]
    end
```

**Experiment Compatibility and Requirements**
Sources: [README.md:32-36]()

| Experiment | Description | Compatible Models | Required Data |
|------------|-------------|-------------------|---------------|
| `gen` | Text generation editing | GPT-style models only | WikiText, OpenWebText |
| `fc` | FEVER fact checking | BERT models only | FEVER dataset, pre-trained BERT |
| `qa` | zsRE question answering | Seq2seq models only | zsRE, Natural Questions, pre-trained BART |

## Model Reference

### Available Model Configurations

| Model ID | Architecture | Description | Compatible Experiments |
|----------|-------------|-------------|----------------------|
| `distilgpt2` | GPT | Distilled GPT-2 | `gen` |
| `gpt2` | GPT | Standard GPT-2 | `gen` |
| `gpt2-large` | GPT | Large GPT-2 | `gen` |
| `bert-base` | BERT | BERT base model | `fc` |
| `bart-base` | BART | BART base model | `qa` |
| `t5-small` | T5 | T5 small model | `qa` |
| `t5-base` | T5 | T5 base model | `qa` |

### Model-Specific Data Overrides

Certain models require specific data configuration overrides to prevent using training data in locality evaluation:

| Model | Required Override | Reason |
|-------|------------------|---------|
| `distilgpt2` | `data.wiki_webtext=False` | Model was fine-tuned on WikiText |
| `bart-base` | `data.zsre_nq=False` | Prevent training data in evaluation |

Sources: [README.md:38-43]()

## Dependencies Reference

### Core Dependencies

```mermaid
graph TB
    subgraph "Configuration_System"
        A["hydra-core"] --> A1["Hierarchical configuration"]
        A --> A2["Parameter overrides"]
        A --> A3["Multi-run experiments"]
    end
    
    subgraph "Deep_Learning_Stack"
        B["torch"] --> B1["Model training"]
        B --> B2["Gradient computation"]
        B --> B3["Parameter updates"]
        
        C["higher"] --> C1["Functional models"]
        C --> C2["In-place editing"]
        C --> C3["Custom fork"]
        
        D["transformers"] --> D1["Pre-trained models"]
        D --> D2["Tokenizers"]
        D --> D3["Custom fork"]
    end
    
    subgraph "NLP_Processing"
        E["allennlp"] --> E1["NLP utilities"]
        E --> E2["Text processing"]
        
        F["spacy"] --> F1["Language processing"]
        F --> F2["Tokenization"]
        
        G["click==7.1.2"] --> G1["CLI interface"]
        G --> G2["Version pinned"]
    end
    
    subgraph "Data_Management"
        H["datasets"] --> H1["Data loading"]
        H --> H2["Preprocessing"]
        
        I["jsonlines"] --> I1["Data format"]
        I --> I2["File I/O"]
        
        J["numpy"] --> J1["Numerical computing"]
        J --> J2["Array operations"]
    end
    
    subgraph "Experiment_Tracking"
        K["wandb"] --> K1["Experiment logging"]
        K --> K2["Metric tracking"]
        K --> K3["Visualization"]
    end
```

**Dependency Architecture and Usage**
Sources: [requirements.txt:1-11]()

### Detailed Dependency Breakdown

| Package | Version Constraint | Purpose | Notes |
|---------|-------------------|---------|-------|
| `hydra-core` | Latest | Configuration management | Hierarchical configs, CLI overrides |
| `torch` | Latest | Deep learning framework | Model training, gradient computation |
| `numpy` | Latest | Numerical computing | Array operations, mathematical functions |
| `click` | `==7.1.2` | Command-line interface | Pinned due to spacy compatibility |
| `spacy` | Latest | Natural language processing | Text processing, tokenization |
| `allennlp` | Latest | NLP library | Advanced NLP utilities |
| `higher` | Custom fork | Functional model support | In-place editing capabilities |
| `transformers` | Custom fork | Pre-trained models | Gradient disabling for some models |
| `datasets` | Latest | Data loading | Hugging Face datasets integration |
| `jsonlines` | Latest | Data format | JSON Lines file handling |
| `wandb` | Latest | Experiment tracking | Logging, visualization, monitoring |

### Custom Dependency Forks

Two dependencies use custom forks with specific modifications:

| Package | Fork URL | Modifications |
|---------|----------|---------------|
| `higher` | `git+https://github.com/eric-mitchell/higher@master` | In-place functional models |
| `transformers` | `git+https://github.com/eric-mitchell/transformers@master` | Gradient disabling for some models |

Sources: [requirements.txt:7-8]()

## Configuration File Structure

```mermaid
graph TB
    subgraph "config_directory"
        A["config.yaml<br/>Root configuration"]
        
        B["config/alg/<br/>Algorithm configs"]
        C["config/model/<br/>Model configs"]
        D["config/experiment/<br/>Experiment configs"]
        
        B --> B1["mend.yaml"]
        B --> B2["efk.yaml"]
        B --> B3["enn.yaml"]
        B --> B4["ft.yaml"]
        
        C --> C1["distilgpt2.yaml"]
        C --> C2["gpt2.yaml"]
        C --> C3["bert-base.yaml"]
        C --> C4["bart-base.yaml"]
        C --> C5["t5-small.yaml"]
        C --> C6["t5-base.yaml"]
        
        D --> D1["gen.yaml"]
        D --> D2["fc.yaml"]
        D --> D3["qa.yaml"]
    end
```

**Configuration File Hierarchy**
Sources: [README.md:35]()

## License

The MEND codebase is released under the MIT License, which permits free use, modification, and distribution.

### License Terms

**Copyright (c) 2022 Eric Anthony Mitchell**

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

### Warranty Disclaimer

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

Sources: [LICENSE:1-21]()

## Citation Information

If using this code or the associated research, use the following citation:

```bibtex
@inproceedings{mitchell2022fast,
    title={Fast Model Editing at Scale},
    author={Eric Mitchell and Charles Lin and Antoine Bosselut and Chelsea Finn and Christopher D Manning},
    booktitle={International Conference on Learning Representations},
    year={2022},
    url={https://openreview.net/pdf?id=0DcZxeWfOPt}
}
```

Sources: [README.md:57-63]()

## Support and Contact

For issues with the code, contact: `eric.mitchell@cs.stanford.edu`

Sources: [README.md:3]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a complete reference for the MEND command-line interface, covering all available arguments, configuration patterns, and usage examples. The CLI is built on Hydra's configuration management system and provides access to all model editing algorithms, experiments, and configuration options.

For detailed information about specific algorithms, see [Model Editing Algorithms](#4). For configuration file details, see [Configuration System](#6). For data management options, see [Data Management](#7).

## Basic Usage Pattern

The MEND CLI follows a consistent pattern using Hydra's composition syntax:

```bash
python -m run +alg=ALGORITHM +experiment=EXPERIMENT +model=MODEL [OVERRIDES...]
```

### Command Structure Mapping

```mermaid
graph LR
    A["python -m run"] --> B["run/__main__.py"]
    B --> C["Hydra @hydra.main"]
    C --> D["config.yaml"]
    
    E["+alg=mend"] --> F["config/alg/mend.yaml"]
    E --> G["MendTrainer class"]
    
    H["+experiment=gen"] --> I["config/experiment/gen.yaml"]
    H --> J["Text generation setup"]
    
    K["+model=distilgpt2"] --> L["config/model/distilgpt2.yaml"]
    K --> M["DistilGPT2LMHeadModel"]
    
    N["data.wiki_webtext=False"] --> O["Config override"]
    O --> P["data section in config"]
```

Sources: [README.md:26-28]()

## Algorithm Selection

The `+alg` parameter selects the model editing algorithm to use:

| Algorithm | CLI Value | Configuration File | Primary Class |
|-----------|-----------|-------------------|---------------|
| MEND | `+alg=mend` | `config/alg/mend.yaml` | `MendTrainer` |
| EFK | `+alg=efk` | `config/alg/efk.yaml` | `EfkTrainer` |
| ENN | `+alg=enn` | `config/alg/enn.yaml` | `EnnTrainer` |
| Fine-Tuning | `+alg=ft` | `config/alg/ft.yaml` | `FtTrainer` |

**Examples:**
```bash
# MEND algorithm
python -m run +alg=mend +experiment=gen +model=distilgpt2

# EFK algorithm  
python -m run +alg=efk +experiment=fc +model=bert-base

# ENN algorithm
python -m run +alg=enn +experiment=qa +model=bart-base
```

Sources: [README.md:30-31]()

## Experiment Type Selection

The `+experiment` parameter configures the experimental setup:

| Experiment | CLI Value | Configuration File | Compatible Models | Dataset |
|------------|-----------|-------------------|-------------------|---------|
| Text Generation | `+experiment=gen` | `config/experiment/gen.yaml` | GPT-style models | WikiText, OpenWebText |
| Fact Checking | `+experiment=fc` | `config/experiment/fc.yaml` | BERT models | FEVER |
| Question Answering | `+experiment=qa` | `config/experiment/qa.yaml` | Seq2seq models | zsRE, Natural Questions |

**Model-Experiment Compatibility:**
```mermaid
graph TB
    subgraph "Experiment Types"
        A["gen (Text Generation)"]
        B["fc (Fact Checking)"]
        C["qa (Question Answering)"]
    end
    
    subgraph "Compatible Models"
        D["GPT-style: distilgpt2, gpt2, gpt2-large"]
        E["BERT: bert-base"]
        F["Seq2seq: bart-base, t5-small, t5-base"]
    end
    
    A --> D
    B --> E
    C --> F
```

Sources: [README.md:31-36]()

## Model Configuration

The `+model` parameter selects the base model to edit:

### GPT-Style Models (for gen experiment)
```bash
python -m run +alg=mend +experiment=gen +model=distilgpt2
python -m run +alg=mend +experiment=gen +model=gpt2
python -m run +alg=mend +experiment=gen +model=gpt2-large
```

### BERT Models (for fc experiment)
```bash
python -m run +alg=mend +experiment=fc +model=bert-base
```

### Seq2seq Models (for qa experiment)
```bash
python -m run +alg=mend +experiment=qa +model=bart-base
python -m run +alg=mend +experiment=qa +model=t5-small
python -m run +alg=mend +experiment=qa +model=t5-base
```

Sources: [README.md:35-36]()

## Data Configuration Overrides

### Locality Data Control

The system provides specific overrides to control locality evaluation datasets:

| Override | Purpose | When to Use |
|----------|---------|-------------|
| `data.wiki_webtext=False` | Disable WikiText/OpenWebText locality data | For models pre-trained on WikiText (e.g., distilgpt2) |
| `data.zsre_nq=False` | Disable zsRE/Natural Questions locality data | For models that should avoid this locality data (e.g., BART-base) |

**Examples:**
```bash
# Disable WikiText locality for distilgpt2
python -m run +alg=mend +experiment=gen +model=distilgpt2 data.wiki_webtext=False

# Disable zsRE locality for BART
python -m run +alg=mend +experiment=qa +model=bart-base data.zsre_nq=False
```

### Data Source Configuration

```mermaid
graph TB
    subgraph "Data Override Parameters"
        A["data.wiki_webtext"]
        B["data.zsre_nq"]
        C["data.n_edits"]
    end
    
    subgraph "Locality Datasets"
        D["WikiText corpus"]
        E["OpenWebText corpus"]
        F["Natural Questions"]
        G["zsRE dataset"]
    end
    
    subgraph "Training Data"
        H["FEVER dataset"]
        I["Edit examples"]
        J["Drawdown examples"]
    end
    
    A --> D
    A --> E
    B --> F
    B --> G
    C --> I
    C --> J
```

Sources: [README.md:38-43]()

## Multi-Edit Experiment Configuration

For experiments involving multiple sequential edits, specific batch sizing configuration is required:

### Batch Size Parameters

| Parameter | Purpose | Example Value |
|-----------|---------|---------------|
| `data.n_edits` | Number of edits to apply per batch | `5` |
| `batch_size` | Training batch size | `6` |
| `val_batch_size` | Validation batch size | `6` |

### Multi-Edit Batch Structure

```mermaid
graph LR
    subgraph "Training Batch (size=6)"
        A["Edit Example 1"]
        B["Edit Example 2"]
        C["Edit Example 3"]
        D["Edit Example 4"]
        E["Edit Example 5"]
        F["Drawdown Example"]
    end
    
    subgraph "Processing"
        G["5 Edit Operations"]
        H["1 Locality Check"]
    end
    
    A --> G
    B --> G
    C --> G
    D --> G
    E --> G
    F --> H
```

**Multi-edit command example:**
```bash
python -m run +alg=mend +experiment=gen +model=distilgpt2 \
    data.n_edits=5 batch_size=6 val_batch_size=6 \
    data.wiki_webtext=False
```

The convention ensures that `batch_size = n_edits + 1`, where the extra example is used for drawdown computation.

Sources: [README.md:45-51]()

## Parameter Override Patterns

### Hydra Override Syntax

The CLI supports Hydra's parameter override syntax:

```bash
# Basic override
parameter=value

# Nested parameter override  
section.parameter=value

# List override
parameter=[item1,item2,item3]

# Complex nested override
section.subsection.parameter=value
```

### Common Override Categories

| Category | Pattern | Examples |
|----------|---------|----------|
| Training | `train.*` | `train.lr=1e-4`, `train.epochs=10` |
| Model | `model.*` | `model.inner_params=[embed_tokens,lm_head]` |
| Data | `data.*` | `data.wiki_webtext=False`, `data.n_edits=3` |
| Algorithm | `alg.*` | `alg.lr=1e-3`, `alg.edit_lr=1e-4` |

### Complete Command Examples

**Basic MEND training:**
```bash
python -m run +alg=mend +experiment=gen +model=distilgpt2 \
    data.wiki_webtext=False
```

**EFK with custom learning rate:**
```bash
python -m run +alg=efk +experiment=fc +model=bert-base \
    alg.lr=5e-4
```

**Multi-edit ENN experiment:**
```bash
python -m run +alg=enn +experiment=qa +model=bart-base \
    data.n_edits=3 batch_size=4 val_batch_size=4 \
    data.zsre_nq=False
```

**Fine-tuning with locality regularization:**
```bash
python -m run +alg=ft +experiment=gen +model=gpt2 \
    train.epochs=5 alg.locality_loss_weight=0.1
```

Sources: [README.md:26-51]()

## Configuration Composition Flow

```mermaid
graph TB
    subgraph "CLI Input"
        A["python -m run"]
        B["+alg=mend"]
        C["+experiment=gen"] 
        D["+model=distilgpt2"]
        E["data.wiki_webtext=False"]
    end
    
    subgraph "Hydra Configuration Loading"
        F["config.yaml (root)"]
        G["config/alg/mend.yaml"]
        H["config/experiment/gen.yaml"]
        I["config/model/distilgpt2.yaml"]
    end
    
    subgraph "Runtime Configuration"
        J["Merged config object"]
        K["Parameter overrides applied"]
        L["Final configuration"]
    end
    
    A --> F
    B --> G
    C --> H
    D --> I
    E --> K
    
    F --> J
    G --> J
    H --> J
    I --> J
    J --> K
    K --> L
```

Sources: [README.md:26-28]()

---

# Page: Dependencies and Setup

# Dependencies and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)

</details>



This document provides a detailed breakdown of all Python dependencies required by MEND, their specific purposes within the system, and installation requirements. For information about basic installation steps, see [Installation](#2.1). For configuration of specific models and algorithms, see [Model Configuration](#6.2) and [Algorithm Configuration](#6.1).

## Core Framework Dependencies

MEND relies on several foundational Python libraries that provide the computational backbone for model editing operations.

### PyTorch Ecosystem
The system is built on PyTorch as the primary deep learning framework, with `torch` providing tensor operations, automatic differentiation, and GPU acceleration support. The `numpy` dependency provides additional numerical computing capabilities for data preprocessing and manipulation.

### Configuration Management
The `hydra-core` library serves as the configuration management system, enabling hierarchical configuration composition and command-line parameter overrides. This allows MEND to support complex experiment configurations through YAML files located in the `config/` directory structure.

**Dependency Hierarchy - Core Framework**
```mermaid
graph TB
    subgraph "Core Dependencies"
        torch["torch"]
        numpy["numpy"] 
        hydra["hydra-core"]
    end
    
    subgraph "System Components"
        algorithms["Algorithm Implementations<br/>MEND, EFK, ENN, FT"]
        config_system["Configuration System<br/>config/*.yaml"]
        data_processing["Data Processing Pipeline"]
    end
    
    torch --> algorithms
    torch --> data_processing
    numpy --> data_processing
    hydra --> config_system
    
    config_system --> algorithms
```

Sources: [requirements.txt:1-3]()

## Machine Learning and NLP Libraries

### AllenNLP Framework
The `allennlp` library provides high-level abstractions for natural language processing tasks, particularly useful for the fact checking and question answering experiments. It offers pre-built components for text processing, model architectures, and training loops.

### Datasets Library
The `datasets` library from Hugging Face facilitates loading and preprocessing of standard NLP datasets including WikiText, OpenWebText, Natural Questions, zsRE, and FEVER datasets used across the three experimental configurations.

### Text Processing
The `spacy` library handles tokenization, linguistic analysis, and text preprocessing tasks. Note the version constraint on `click==7.1.2` which prevents compatibility issues with Spacy for newer Click versions.

Sources: [requirements.txt:4-6](), [requirements.txt:9]()

## Specialized Model Editing Dependencies

### Higher Library (Forked)
MEND uses a specialized fork of the `higher` library hosted at `eric-mitchell/higher` which provides functional programming primitives for PyTorch. This enables in-place functional model creation and manipulation, essential for the gradient-based model editing approaches.

The Higher library supports:
- Functional model representations
- Gradient computation through model parameters
- In-place parameter updates without modifying original models

### Transformers Library (Forked)
A custom fork of the Transformers library at `eric-mitchell/transformers` enables gradient disabling functionality for specific model components. This fork provides enhanced control over which model parameters participate in gradient computation during editing operations.

**Model Editing Dependencies Architecture**
```mermaid
graph TB
    subgraph "Forked Dependencies"
        higher_fork["higher@eric-mitchell/higher<br/>Functional Models"]
        transformers_fork["transformers@eric-mitchell/transformers<br/>Gradient Control"]
    end
    
    subgraph "Algorithm Implementations"
        mend_alg["MEND Algorithm<br/>mend/algs/mend.py"]
        efk_alg["EFK Algorithm<br/>mend/algs/efk.py"] 
        enn_alg["ENN Algorithm<br/>mend/algs/enn.py"]
        ft_alg["FT Algorithm<br/>mend/algs/ft.py"]
    end
    
    subgraph "Model Operations"
        functional_models["Functional Model Creation"]
        gradient_transforms["Gradient Transformation"]
        parameter_updates["Parameter Updates"]
    end
    
    higher_fork --> functional_models
    higher_fork --> parameter_updates
    transformers_fork --> gradient_transforms
    
    functional_models --> mend_alg
    functional_models --> efk_alg
    functional_models --> enn_alg
    functional_models --> ft_alg
    
    gradient_transforms --> mend_alg
    parameter_updates --> mend_alg
    parameter_updates --> efk_alg
    parameter_updates --> enn_alg
    parameter_updates --> ft_alg
```

Sources: [requirements.txt:7-8]()

## Utility and Logging Dependencies

### Data Serialization
The `jsonlines` library provides efficient reading and writing of JSON Lines format files, commonly used for storing experimental data and results in the MEND pipeline.

### Experiment Tracking
Weights & Biases (`wandb`) integration enables comprehensive experiment tracking, metric logging, and visualization. This supports the multi-edit experiment workflows and provides insights into model editing performance across different algorithms and datasets.

### Command Line Interface
The `click` library powers the command-line interface components. The specific version constraint (`click==7.1.2`) ensures compatibility with Spacy's internal dependencies.

Sources: [requirements.txt:4](), [requirements.txt:10-11]()

## Installation Requirements and Version Constraints

### Git Dependencies
Two dependencies require Git installation for pulling from specific repository forks:
- `git+https://github.com/eric-mitchell/higher@master`
- `git+https://github.com/eric-mitchell/transformers@master`

These forks contain modifications essential for MEND's model editing functionality that are not available in the standard PyPI packages.

### Version Constraints
The only explicit version constraint is `click==7.1.2` to maintain Spacy compatibility. All other dependencies use their latest available versions, though the forked repositories are pinned to the `master` branch.

### Hardware Requirements
While not specified in the requirements file, the PyTorch dependency supports both CPU and GPU execution. GPU acceleration is recommended for larger models and extensive editing experiments.

**Installation Dependency Flow**
```mermaid
graph LR
    subgraph "Prerequisites"
        git["Git"]
        python["Python 3.7+"]
    end
    
    subgraph "PyPI Packages"
        standard_deps["hydra-core, numpy, torch<br/>click==7.1.2, spacy<br/>allennlp, datasets<br/>jsonlines, wandb"]
    end
    
    subgraph "Git Repositories"
        higher_repo["eric-mitchell/higher@master"]
        transformers_repo["eric-mitchell/transformers@master"]
    end
    
    subgraph "Installation Process"
        pip_install["pip install -r requirements.txt"]
        verification["Import Verification"]
    end
    
    git --> higher_repo
    git --> transformers_repo
    python --> standard_deps
    
    standard_deps --> pip_install
    higher_repo --> pip_install
    transformers_repo --> pip_install
    
    pip_install --> verification
```

Sources: [requirements.txt:1-12]()

## Dependency Usage Summary

| Dependency | Primary Usage | System Component |
|------------|---------------|------------------|
| `torch` | Deep learning framework | All algorithms, model operations |
| `numpy` | Numerical computing | Data preprocessing, tensor operations |
| `hydra-core` | Configuration management | `config/` directory, parameter composition |
| `click` | Command-line interface | `run.py` main entrypoint |
| `spacy` | Text processing | NLP preprocessing pipeline |
| `allennlp` | NLP framework | Fact checking, QA experiments |
| `higher` (fork) | Functional models | MEND, EFK, ENN algorithm implementations |
| `transformers` (fork) | Model architectures | GPT, BERT, T5, BART model support |
| `datasets` | Dataset loading | WikiText, OpenWebText, Natural Questions, zsRE, FEVER |
| `jsonlines` | Data serialization | Experimental data I/O |
| `wandb` | Experiment tracking | Metric logging, visualization |

Sources: [requirements.txt:1-12]()

---

# Page: License

# License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This document provides legal information about the MIT license governing the MEND codebase, including usage rights, attribution requirements, and practical implications for researchers and developers using or modifying the software.

## License Overview

The MEND codebase is distributed under the MIT License, a permissive open-source license that allows broad usage rights while requiring minimal obligations from users. The software is copyrighted by Eric Anthony Mitchell as of 2022.

**License File Location**: [LICENSE:1-22]()

The MIT License is one of the most permissive software licenses, designed to minimize restrictions on how the software can be used while protecting the original author from liability.

## Usage Rights

Under the MIT License, users are granted extensive rights to use, modify, and distribute the MEND software:

| Right | Description | Restrictions |
|-------|-------------|--------------|
| **Use** | Run the software for any purpose | None |
| **Modify** | Change, adapt, or extend the code | Must retain copyright notice |
| **Distribute** | Share copies of the software | Must include license text |
| **Sublicense** | Grant others permission to use modified versions | Must include license text |
| **Sell** | Commercially distribute or sell the software | Must include license text |

These rights apply to both the original software and any derivative works created from it.

**Sources**: [LICENSE:5-10]()

## Attribution Requirements

The MIT License requires that all copies or substantial portions of the software include:

1. **Copyright Notice**: The original copyright notice identifying Eric Anthony Mitchell as the copyright holder
2. **License Text**: The complete MIT License text must be included

### Required Attribution Text

When distributing MEND or derivative works, the following text from the license must be included:

```
Copyright (c) 2022 Eric Anthony Mitchell

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software")...
[complete license text]
```

**Sources**: [LICENSE:3-4](), [LICENSE:12-13]()

## Warranty and Liability Disclaimers

The MIT License includes important disclaimers that protect the original author:

### No Warranty
The software is provided "AS IS" without warranty of any kind, including:
- Express or implied warranties
- Warranties of merchantability
- Fitness for a particular purpose
- Non-infringement guarantees

### Liability Limitations
The authors and copyright holders are not liable for:
- Claims arising from software use
- Damages or other liability
- Issues arising from contract, tort, or other legal theories
- Problems with software operation or modifications

**Sources**: [LICENSE:15-21]()

## License Relationship Diagram

```mermaid
graph TB
    subgraph "MIT License Scope"
        A["LICENSE file"] --> B["MEND Codebase"]
        B --> C["mend/ Python Package"]
        B --> D["config/ Configuration Files"]
        B --> E["run.py Entry Point"]
        
        C --> F["All Source Files"]
        D --> F
        E --> F
    end
    
    subgraph "Usage Scenarios"
        F --> G["Research Use"]
        F --> H["Commercial Use"]
        F --> I["Modification/Extension"]
        F --> J["Redistribution"]
    end
    
    subgraph "Requirements"
        G --> K["Include Copyright Notice"]
        H --> K
        I --> K
        J --> K
        
        K --> L["Include MIT License Text"]
    end
    
    subgraph "Protections"
        M["No Warranty"] --> N["Author Protected from Liability"]
        O["AS IS Distribution"] --> N
    end
    
    A --> M
    A --> O
```

**Sources**: [LICENSE:1-22]()

## Practical Implications

### For Researchers
- **Academic Use**: Free to use MEND in research projects without licensing fees
- **Publication**: Can reference and build upon MEND in academic publications
- **Modification**: Can adapt algorithms and methods for research purposes
- **Attribution**: Must credit Eric Anthony Mitchell and include license text in distributions

### For Commercial Users
- **Commercial Applications**: Permitted to use MEND in commercial products or services
- **Proprietary Extensions**: Can develop proprietary extensions while keeping MEND portions under MIT License
- **Integration**: Can integrate MEND into larger commercial systems
- **Distribution**: Must include attribution and license text when distributing

### For Open Source Contributors
- **Contributions**: Contributions to the original repository typically inherit the MIT License
- **Derivative Works**: Can create derivative works under compatible licenses
- **Redistribution**: Must maintain MIT License terms for MEND-derived code

**Sources**: [LICENSE:5-10](), [LICENSE:15-21]()

## Compliance Checklist

When using or distributing MEND, ensure compliance by:

- [ ] Including the complete copyright notice from [LICENSE:3-4]()
- [ ] Including the full MIT License text from [LICENSE:1-22]()
- [ ] Maintaining attribution in derivative works
- [ ] Understanding that no warranty is provided
- [ ] Accepting liability limitations

This checklist applies to all forms of distribution, including:
- Source code repositories
- Binary distributions
- Modified versions
- Integrated applications
- Research software releases

**Sources**: [LICENSE:12-13](), [LICENSE:15-21]()