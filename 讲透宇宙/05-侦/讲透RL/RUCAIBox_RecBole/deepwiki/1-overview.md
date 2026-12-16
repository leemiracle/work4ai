<!-- source: DeepWiki mcp.deepwiki.com · repo RUCAIBox/RecBole · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [asset/framework.png](asset/framework.png)
- [conda/conda_release.sh](conda/conda_release.sh)
- [conda/meta.yaml](conda/meta.yaml)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/user_guide/model_intro.rst](docs/source/user_guide/model_intro.rst)
- [recbole/__init__.py](recbole/__init__.py)
- [recbole/model/general_recommender/asymknn.py](recbole/model/general_recommender/asymknn.py)
- [recbole/quick_start/quick_start.py](recbole/quick_start/quick_start.py)
- [recbole/trainer/hyper_tuning.py](recbole/trainer/hyper_tuning.py)
- [recbole/utils/__init__.py](recbole/utils/__init__.py)
- [recbole/utils/logger.py](recbole/utils/logger.py)
- [recbole/utils/utils.py](recbole/utils/utils.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



RecBole is a unified, comprehensive, and efficient recommendation system framework built on PyTorch. It serves as a platform for researchers and practitioners to develop, test, and compare recommendation algorithms. The framework includes 94 recommendation models across four major categories, with support for 44 benchmark datasets, all accessible through a standardized interface.

For installation instructions, see [Installation and Setup](#1.1). For a detailed architecture explanation, see [System Architecture](#1.2).

## Framework Architecture

RecBole follows a modular design pattern with several interconnected components:

```mermaid
graph TD
    A["RecBole Framework"] --> B["Configuration System"]
    A --> C["Data Module"]
    A --> D["Model Module"]
    A --> E["Trainer Module"]
    A --> F["Evaluator Module"]
    A --> G["Quick Start Module"]
    A --> H["Hyperparameter Tuning"]
    
    B --> C
    B --> D
    B --> E
    B --> F
    
    C --> E
    D --> E
    
    E --> F
    
    G --> B
    G --> C
    G --> D
    G --> E
    G --> F
    
    H --> G

    subgraph "Data Flow"
        C --> C1["Dataset"]
        C1 --> C2["DataLoader"]
        C2 --> E
    end
    
    subgraph "Model Types"
        D --> D1["General Recommenders"]
        D --> D2["Sequential Recommenders"]
        D --> D3["Context-aware Recommenders"]
        D --> D4["Knowledge-based Recommenders"]
    end
```

Sources: [README.md:25-36](). [recbole/quick_start/quick_start.py:11-37]().

## Core Components

### Configuration System
The configuration system centralizes all parameter management through the `Config` class. It handles loading parameters from default settings, configuration files, and command-line arguments, ensuring consistent configuration across all components.

### Data Module
The data module handles loading, processing, and transforming recommendation datasets:

```mermaid
flowchart TD
    A["Raw Data Files"] --> B["Config"]
    B --> C["Dataset Creation"]
    C --> D["Data Loading"]
    D --> E["Data Preprocessing"]
    E --> F["Filtering"]
    F --> G["Dataset Splitting"]
    
    G --> H1["Train Dataset"]
    G --> H2["Validation Dataset"]
    G --> H3["Test Dataset"]
    
    H1 --> I1["Train Dataloader"]
    H2 --> I2["Validation Dataloader"]
    H3 --> I3["Test Dataloader"]
    
    I1 --> J["Negative Sampling"]
    I1 --> K["Batching"]
    
    I2 --> L["Full-Sort Evaluation"]
    I3 --> M["Full-Sort Evaluation"]
```

Sources: [recbole/data/__init__.py](), [recbole/quick_start/quick_start.py:128-133]().

### Model Module
The model module implements various recommendation algorithms organized in a hierarchical structure:

```mermaid
classDiagram
    AbstractRecommender <|-- GeneralRecommender
    AbstractRecommender <|-- SequentialRecommender
    AbstractRecommender <|-- KnowledgeRecommender
    AbstractRecommender <|-- ContextRecommender
    
    GeneralRecommender <|-- BPR
    GeneralRecommender <|-- EASE
    GeneralRecommender <|-- LightGCN
    GeneralRecommender <|-- ItemKNN
    GeneralRecommender <|-- SLIM
    
    SequentialRecommender <|-- BERT4Rec
    SequentialRecommender <|-- SASRec
    SequentialRecommender <|-- GRU4Rec
    
    ContextRecommender <|-- FM
    ContextRecommender <|-- DeepFM
    ContextRecommender <|-- FFM
    
    KnowledgeRecommender <|-- KGAT
    KnowledgeRecommender <|-- KGNNLS
    KnowledgeRecommender <|-- RippleNet
```

Sources: [docs/source/user_guide/model_intro.rst:1-142](), [recbole/model/general_recommender/asymknn.py:134-252]().

### Training Module
The training module manages model training, optimization, and checkpoint handling through the `Trainer` class.

### Evaluation Module
The evaluation module provides metrics and protocols for assessing recommendation performance through the `Evaluator` class.

### Quick Start Module
The quick start module provides a streamlined interface to the entire RecBole pipeline through the `run_recbole` function, which handles the complete process from configuration to evaluation.

```mermaid
sequenceDiagram
    participant Config
    participant Dataset
    participant DataLoader
    participant Model
    participant Trainer
    participant Evaluator
    
    Config->>Dataset: Configure dataset parameters
    Dataset->>DataLoader: Create dataloaders
    Config->>Model: Initialize model with parameters
    Config->>Trainer: Configure training process
    
    Trainer->>Model: Train model
    loop For each epoch
        Trainer->>DataLoader: Get batch
        DataLoader->>Trainer: Return batch data
        Trainer->>Model: Forward pass
        Model->>Trainer: Return predictions
        Trainer->>Model: Calculate loss
        Model->>Trainer: Return loss
        Trainer->>Model: Backward pass & update
        
        alt Evaluation Step
            Trainer->>Evaluator: Evaluate on validation set
            Evaluator->>Trainer: Return metrics
            Trainer->>Trainer: Early stopping check
        end
    end
    
    Trainer->>Evaluator: Final evaluation on test set
    Evaluator->>Trainer: Return final metrics
```

Sources: [recbole/quick_start/quick_start.py:94-179]().

### Hyperparameter Tuning
The hyperparameter tuning component optimizes model parameters through various search strategies including exhaustive search, random search, and Bayesian optimization via the `HyperTuning` class.

Sources: [recbole/trainer/hyper_tuning.py:158-422]().

## Model Categories

RecBole organizes recommendation models into four main categories:

| Category | Description | Example Models |
|----------|-------------|----------------|
| General Recommendation | Models for general recommendation tasks, typically based on collaborative filtering | BPR, LightGCN, EASE, ItemKNN, SLIM, NeuMF, DiffRec |
| Sequential Recommendation | Models that leverage sequential user behavior | BERT4Rec, SASRec, GRU4Rec, NextItNet, GCSAN, LightSANs |
| Context-aware Recommendation | Models that incorporate contextual information | FM, DeepFM, xDeepFM, AutoInt, DCN, FFM |
| Knowledge-based Recommendation | Models that utilize external knowledge graphs | KGAT, KGNNLS, RippleNet, KGCN |

Sources: [README.md:25-36](), [docs/source/user_guide/model_intro.rst:1-142]().

## Basic Usage

The simplest way to use RecBole is through the `run_recbole` function:

```python
from recbole.quick_start import run_recbole

# Run with default configurations
result = run_recbole(model='BPR', dataset='ml-100k')

# With custom configurations
config_dict = {
    'learning_rate': 0.01,
    'embedding_size': 64,
    'train_batch_size': 2048
}
result = run_recbole(model='BPR', dataset='ml-100k', config_dict=config_dict)
```

This function handles the complete process from configuration to evaluation, returning a dictionary with performance metrics on both validation and test sets.

Sources: [README.md:147-155](), [recbole/quick_start/quick_start.py:94-179]().

## System Requirements

RecBole supports the following operating systems:
- Linux
- Windows 10
- macOS X

Technical requirements:
- Python 3.7 or later
- PyTorch 1.10.0 or later
- CUDA 9.2 or later (for GPU acceleration)

For hyperparameter tuning, additional packages like `hyperopt` are required.

Sources: [README.md:116-126](), [requirements.txt:1-17](), [setup.py:9-26]().

## Development History

RecBole has evolved through several major releases:

| Version | Release Date | Major Features |
|---------|--------------|----------------|
| v0.1.1  | 11/03/2020   | Initial release |
| v0.2.0  | 01/15/2021   | Extended model collection |
| v1.0.0  | 09/17/2021   | Standardized interfaces |
| v1.1.1  | 10/05/2022   | Performance optimizations |
| v1.2.0  | 11/01/2023   | Enhanced user-friendliness |
| v1.2.1  | 02/23/2025   | Latest release with additional improvements |

Sources: [README.md:251-259]().

RecBole provides a comprehensive platform for recommendation system research and development, with a focus on reproducibility, extensibility, and efficiency.

---

