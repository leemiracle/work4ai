<!-- source: DeepWiki mcp.deepwiki.com · repo eric-mitchell/mend · page 1 Overview · fetched 2026-11-28 -->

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

