# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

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
- [requirements.txt](requirements.txt)
- [run_hyper.py](run_hyper.py)
- [setup.py](setup.py)

</details>



This document provides comprehensive instructions for installing and setting up RecBole, a unified recommendation system framework built on PyTorch. This guide covers system requirements, installation methods, dependency management, and verification steps to ensure a successful setup. For information about running models after installation, see [Quick Start Guide](#6).

## System Requirements

RecBole is compatible with the following operating systems and environments:

| Operating System | Python Version | PyTorch Version | CUDA Requirements (for GPU) |
|------------------|----------------|-----------------|------------------------------|
| Linux            | ≥ 3.7          | ≥ 1.10.0        | ≥ 9.2 (Driver ≥ 396.26)     |
| Windows 10       | ≥ 3.7          | ≥ 1.10.0        | ≥ 9.2 (Driver ≥ 397.44)     |
| macOS X          | ≥ 3.7          | ≥ 1.10.0        | N/A (no CUDA support)       |

Sources: [README.md:117-127]()

## Required Dependencies

RecBole depends on the following key packages:

```
torch>=1.10.0
numpy>=1.17.2
scipy>=1.6.0
pandas>=1.3.0
tqdm>=4.48.2
scikit_learn>=0.23.2
pyyaml>=5.1.0
colorlog>=4.7.2
colorama>=0.4.4
tensorboard>=2.5.0
ray>=1.13.0, <=2.6.3
```

For hyperparameter tuning:
```
hyperopt==0.2.5
```

Sources: [requirements.txt:1-17](), [setup.py:9-30]()

## Installation Methods

RecBole can be installed using one of three methods: pip, conda, or from source.

### Method 1: Install Using pip

The simplest method to install RecBole is via pip:

```bash
pip install recbole
```

This automatically installs RecBole and its required dependencies.

Sources: [README.md:136-139]()

### Method 2: Install Using conda

RecBole is also available through the conda package manager:

```bash
conda install -c aibox recbole
```

Sources: [README.md:131-133](), [conda/meta.yaml:1-53]()

### Method 3: Install from Source

For the latest development version or to contribute to RecBole, you can install directly from the source code:

```bash
git clone https://github.com/RUCAIBox/RecBole.git && cd RecBole
pip install -e . --verbose
```

The `-e` flag installs the package in development mode, allowing you to modify the source code without reinstalling.

Sources: [README.md:142-145]()

## Installation Architecture

The following diagram illustrates the installation process and component relationships in RecBole:

```mermaid
flowchart TD
    subgraph "System Requirements"
        OS["Operating System\n(Linux/Windows/macOS)"]
        PY["Python ≥ 3.7"]
        TORCH["PyTorch ≥ 1.10.0"]
        CUDA["CUDA ≥ 9.2\n(optional for GPU)"]
    end

    subgraph "Installation Methods"
        PIP["pip install recbole"]
        CONDA["conda install -c aibox recbole"]
        SRC["Install from source"]
    end

    subgraph "Core Dependencies"
        NUM["numpy ≥ 1.17.2"]
        SCI["scipy ≥ 1.6.0"]
        PD["pandas ≥ 1.3.0"]
        SK["scikit-learn ≥ 0.23.2"]
        TB["tensorboard ≥ 2.5.0"]
        RAY["ray ≥ 1.13.0"]
        YAML["pyyaml ≥ 5.1.0"]
        OTHER["Other dependencies"]
    end

    OS --> PIP
    OS --> CONDA
    OS --> SRC
    
    PY --> PIP
    PY --> CONDA
    PY --> SRC
    
    PIP --> RECBOLE["RecBole v1.2.1"]
    CONDA --> RECBOLE
    SRC --> RECBOLE
    
    RECBOLE --> TORCH
    RECBOLE --> NUM
    RECBOLE --> SCI
    RECBOLE --> PD
    RECBOLE --> SK
    RECBOLE --> TB
    RECBOLE --> RAY
    RECBOLE --> YAML
    RECBOLE --> OTHER
    
    TORCH --> CUDA
```

Sources: [README.md:117-145](), [setup.py:9-30]()

## Verifying Installation

To verify that RecBole has been installed correctly, run the following Python commands:

```python
import recbole
print(recbole.__version__)  # Should print the installed version, e.g., "1.2.1"
```

You can also check the installed version by examining the RecBole `__init__.py` file:

Sources: [recbole/__init__.py:1-6]()

## Running Your First RecBole Example

After installation, you can quickly test RecBole using the provided example script:

```bash
python run_recbole.py
```

This command will run the BPR (Bayesian Personalized Ranking) model on the ml-100k dataset. The script will automatically:

1. Download the ml-100k dataset if not already present
2. Preprocess the data
3. Train the BPR model
4. Evaluate the model performance

The process typically takes less than a minute and produces detailed logging output about dataset statistics, model structure, training progress, and evaluation metrics.

Sources: [README.md:147-192]()

## Custom Configuration

You can customize RecBole's behavior by passing additional command-line arguments:

```bash
python run_recbole.py --learning_rate=0.0001 --embedding_size=128
```

To run a different recommendation model:

```bash
python run_recbole.py --model=SASRec
```

RecBole's configuration system follows this priority order:

```mermaid
flowchart TD
    subgraph "Configuration Priority"
        direction TB
        CMD["Command-line Arguments"]
        CONFIG["Configuration Files"]
        DEFAULT["Default Settings"]
    end
    
    subgraph "Configuration Components"
        direction TB
        MODEL["Model Settings"]
        DATA["Data Settings"]
        TRAIN["Training Settings"]
        EVAL["Evaluation Settings"]
    end
    
    CMD -->|"Highest Priority"| FINAL["Final Configuration"]
    CONFIG -->|"Medium Priority"| FINAL
    DEFAULT -->|"Lowest Priority"| FINAL
    
    FINAL --> MODEL
    FINAL --> DATA
    FINAL --> TRAIN
    FINAL --> EVAL
```

Sources: [README.md:194-205]()

## Hyperparameter Tuning

RecBole provides tools for automated hyperparameter tuning. To use this feature:

1. Create a parameter tuning file (e.g., `hyper.test`)
2. Define parameters to search with their ranges or choices
3. Run the hyperparameter tuning script

Example parameter file content:
```
learning_rate loguniform -8, 0
embedding_size choice [64, 96, 128]
train_batch_size choice [512, 1024, 2048]
mlp_hidden_size choice ['[64, 64, 64]','[128, 128]']
```

Run hyperparameter tuning with:
```bash
python run_hyper.py --model=BPR --dataset=ml-100k --params_file=hyper.test
```

RecBole supports two hyperparameter optimization tools:
1. Hyperopt (default)
2. Ray Tune (for distributed tuning)

This feature is especially useful for finding optimal model configurations for your specific datasets.

Sources: [README.md:207-226](), [run_hyper.py:1-128]()

## Environment Management

When working with RecBole, it's recommended to use a dedicated virtual environment (venv, conda, etc.) to avoid dependency conflicts. This is particularly important when working with specific PyTorch and CUDA versions.

Example using conda:
```bash
conda create -n recbole_env python=3.9
conda activate recbole_env
conda install -c aibox recbole
```

Example using venv:
```bash
python -m venv recbole_env
source recbole_env/bin/activate  # On Windows: recbole_env\Scripts\activate
pip install recbole
```

Sources: [README.md:117-139]()

## Troubleshooting Installation Issues

### CUDA and GPU Issues

If encountering GPU-related errors:
- Verify NVIDIA driver version matches requirements
- Check PyTorch is installed with CUDA support using `torch.cuda.is_available()`
- Ensure CUDA toolkit version is compatible with the installed PyTorch version

### Dependency Conflicts

If encountering dependency conflicts:
- Try installing in a clean virtual environment
- Check for incompatible package versions
- Install RecBole with `pip install --no-dependencies recbole` and manually install compatible dependencies

### Installation Verification

If in doubt about the installation:
1. Create a new virtual environment
2. Install RecBole
3. Run the example script to verify functionality

For persistent issues, refer to the [RecBole GitHub repository](https://github.com/RUCAIBox/RecBole) for issue tracking and community support.

Sources: [README.md:285-291]()

---

# Page: System Architecture

# System Architecture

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
- [recbole/config/configurator.py](recbole/config/configurator.py)
- [recbole/data/dataloader/abstract_dataloader.py](recbole/data/dataloader/abstract_dataloader.py)
- [recbole/data/dataloader/general_dataloader.py](recbole/data/dataloader/general_dataloader.py)
- [recbole/data/dataloader/knowledge_dataloader.py](recbole/data/dataloader/knowledge_dataloader.py)
- [recbole/data/dataloader/user_dataloader.py](recbole/data/dataloader/user_dataloader.py)
- [recbole/data/dataset/dataset.py](recbole/data/dataset/dataset.py)
- [recbole/data/dataset/kg_dataset.py](recbole/data/dataset/kg_dataset.py)
- [recbole/data/dataset/sequential_dataset.py](recbole/data/dataset/sequential_dataset.py)
- [recbole/data/interaction.py](recbole/data/interaction.py)
- [recbole/data/utils.py](recbole/data/utils.py)
- [recbole/model/general_recommender/asymknn.py](recbole/model/general_recommender/asymknn.py)
- [recbole/properties/overall.yaml](recbole/properties/overall.yaml)
- [recbole/quick_start/quick_start.py](recbole/quick_start/quick_start.py)
- [recbole/sampler/sampler.py](recbole/sampler/sampler.py)
- [recbole/trainer/hyper_tuning.py](recbole/trainer/hyper_tuning.py)
- [recbole/trainer/trainer.py](recbole/trainer/trainer.py)
- [recbole/utils/__init__.py](recbole/utils/__init__.py)
- [recbole/utils/logger.py](recbole/utils/logger.py)
- [recbole/utils/utils.py](recbole/utils/utils.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document provides a comprehensive overview of RecBole's architectural design, components, and their interactions. RecBole is a unified, comprehensive, and efficient recommendation system framework built on PyTorch that provides a standardized pipeline for recommendation tasks.

## Overview

RecBole follows a modular architecture that separates concerns into distinct components, allowing for flexibility, extensibility, and ease of use. The framework supports various recommendation paradigms including general recommendation, sequential recommendation, context-aware recommendation, and knowledge-based recommendation.

```mermaid
flowchart TD
    subgraph "RecBole Framework"
        A["Config System"] --> B["Data Module"]
        A --> C["Model Module"]
        A --> D["Trainer Module"]
        A --> E["Evaluator Module"]
        
        B --> D
        C --> D
        D --> E
        
        F["Quick Start Module"] --> A
        F --> B
        F --> C
        F --> D
        F --> E
        
        G["Hyperparameter Tuning"] --> F
    end
    
    B --> H["Dataset"]
    H --> I["DataLoader"]
    I --> D
    
    C --> J["Models"]
    J1["General Recommendation"] --> J
    J2["Sequential Recommendation"] --> J
    J3["Context-aware Recommendation"] --> J
    J4["Knowledge-based Recommendation"] --> J
```

Sources: [recbole/trainer/trainer.py:50-162](). [recbole/quick_start/quick_start.py:39-179](). [README.md:24-64]()

## Configuration System

The configuration system is the foundation of RecBole, responsible for initializing and managing all parameters required by different components. It follows a hierarchical approach to parameter loading, with well-defined precedence levels.

```mermaid
flowchart TD
    A["Configuration Sources"] --> B["Command Line Args"]
    A --> C["Config Dict"]
    A --> D["Config Files"]
    A --> E["Default Config"]
    
    B --> F["Config Object"]
    C --> F
    D --> F
    E --> F
    
    F --> G1["General Configs"]
    F --> G2["Dataset Configs"]
    F --> G3["Model Configs"]
    F --> G4["Training Configs"]
    F --> G5["Evaluation Configs"]
    
    F --> H["Internal Config Dict"]
    F --> I["External Config Dict"]
    H --> J["Final Config Dict"]
    I --> J
```

The configuration system handles:
- Loading configurations from multiple sources with established precedence
- Merging and validating configurations
- Setting up environment variables and device settings
- Initializing data processing and model-specific parameters

Sources: [recbole/config/configurator.py:37-100](). [recbole/config/configurator.py:195-243](). [recbole/properties/overall.yaml:1-52]()

## Data Module

The data module is responsible for loading, processing, and preparing datasets for recommendation models. It provides a unified interface for various dataset formats and recommendation tasks.

```mermaid
flowchart LR
    A["Raw Data Files"] --> B["Dataset Creation"]
    B --> C1["Dataset Base Class"]
    
    C1 --> D1["General Dataset"]
    C1 --> D2["Sequential Dataset"]
    C1 --> D3["Knowledge-Based Dataset"]
    
    D1 --> E1["General DataLoader"]
    D2 --> E2["Sequential DataLoader"]
    D3 --> E3["Knowledge DataLoader"]
    
    E1 --> F1["Training Data"]
    E1 --> F2["Validation Data"]
    E1 --> F3["Test Data"]
    
    E1 --> G["Batch Data"]
    E2 --> G
    E3 --> G
    
    subgraph "Data Processing"
        H1["Filtering"]
        H2["ID Mapping"]
        H3["Missing Value Imputation"]
        H4["Normalization"]
        H5["Transformation"]
        H6["Negative Sampling"]
    end
    
    C1 --> H1
    H1 --> H2
    H2 --> H3
    H3 --> H4
    H4 --> H5
    E1 --> H6
```

### Dataset Classes

The `Dataset` class serves as the base class for all dataset types. It provides functionality for:
- Loading and parsing data from various file formats
- Data preprocessing and cleaning
- Feature engineering and transformation
- Dataset splitting

Specialized dataset classes extend the base functionality:
- `SequentialDataset`: For sequential recommendation tasks, handling temporal aspects
- `KnowledgeBasedDataset`: For knowledge graph-enhanced recommendation, integrating KG data

Sources: [recbole/data/dataset/dataset.py:44-104](). [recbole/data/dataset/sequential_dataset.py:23-34](). [recbole/data/dataset/kg_dataset.py:28-66]()

### DataLoader Classes

DataLoaders act as interfaces between the dataset and the training/evaluation process:
- `AbstractDataLoader`: The base class defining common functionality
- `NegSampleDataLoader`: For sampling negative examples during training
- `FullSortEvalDataLoader`: For full-sort evaluation scenarios
- `KnowledgeBasedDataLoader`: For handling knowledge graph data

Each DataLoader is responsible for batching, preprocessing, and providing data in the format required by the corresponding model.

Sources: [recbole/data/dataloader/abstract_dataloader.py:28-46](). [recbole/data/dataloader/general_dataloader.py:26-62](). [recbole/data/dataloader/general_dataloader.py:184-288]()

## Model Module

The model module contains implementations of various recommendation algorithms organized by recommendation paradigms.

```mermaid
classDiagram
    class AbstractRecommender {
        +calculate_loss()
        +predict()
        +full_sort_predict()
    }
    
    class GeneralRecommender {
        +forward()
    }
    
    class SequentialRecommender {
        +forward()
        +gather_indexes()
    }
    
    class KnowledgeRecommender {
        +forward()
        +calculate_kg_loss()
    }
    
    class ContextRecommender {
        +forward()
        +embed_float_fields()
    }
    
    AbstractRecommender <|-- GeneralRecommender
    AbstractRecommender <|-- SequentialRecommender
    AbstractRecommender <|-- KnowledgeRecommender
    AbstractRecommender <|-- ContextRecommender
    
    GeneralRecommender <|-- BPR
    GeneralRecommender <|-- ItemKNN
    GeneralRecommender <|-- LightGCN
    
    SequentialRecommender <|-- GRU4Rec
    SequentialRecommender <|-- SASRec
    SequentialRecommender <|-- BERT4Rec
    
    KnowledgeRecommender <|-- KGAT
    KnowledgeRecommender <|-- RippleNet
    
    ContextRecommender <|-- FM
    ContextRecommender <|-- DeepFM
```

Each model class follows a standard interface:
- `__init__`: Initialize model parameters
- `forward`: Implement the forward pass of the model
- `calculate_loss`: Calculate the loss for training
- `predict`: Make predictions for individual instances
- `full_sort_predict`: Make predictions for all items (for evaluation)

Sources: [docs/source/user_guide/model_intro.rst:1-142](). [recbole/utils/utils.py:55-85]()

## Trainer Module

The trainer module manages the training and evaluation processes for recommendation models.

```mermaid
sequenceDiagram
    participant Config
    participant Dataset
    participant DataLoader
    participant Model
    participant Trainer
    participant Evaluator
    
    Config->>Dataset: Configure and create
    Dataset->>DataLoader: Create dataloaders
    Config->>Model: Initialize
    
    Trainer->>DataLoader: Get batch
    DataLoader->>Trainer: Return batch
    Trainer->>Model: Forward pass
    Model->>Trainer: Return predictions
    Trainer->>Model: Calculate loss
    Model->>Trainer: Return loss
    Trainer->>Model: Backward pass & update
    
    loop For each epoch
        Trainer->>DataLoader: Get batch
        DataLoader->>Trainer: Return batch
        Trainer->>Model: Forward pass
        Model->>Trainer: Return predictions
        Trainer->>Model: Calculate loss
        Model->>Trainer: Return loss
        Trainer->>Model: Backward pass & update
        
        alt Evaluation step
            Trainer->>Evaluator: Evaluate on validation set
            Evaluator->>Trainer: Return metrics
            Trainer->>Trainer: Early stopping check
        end
    end
    
    Trainer->>Evaluator: Final evaluation on test set
    Evaluator->>Trainer: Return final metrics
```

### Trainer Classes

RecBole provides several trainer classes for different recommendation paradigms:
- `AbstractTrainer`: The base class defining the training interface
- `Trainer`: The standard trainer for most recommendation models
- `KGTrainer`: Specialized trainer for knowledge graph-based models
- `S3RecTrainer`: For self-supervised sequential recommendation models
- `PretrainTrainer`: For models requiring pretraining

The trainers handle:
- Training loop management
- Loss calculation and backpropagation
- Checkpoint saving and loading
- Early stopping and model selection
- Evaluation coordination

Sources: [recbole/trainer/trainer.py:51-95](). [recbole/trainer/trainer.py:96-672](). [recbole/trainer/trainer.py:675-753]()

## Evaluator Module

The evaluator module handles model evaluation using various metrics and evaluation protocols.

```mermaid
flowchart TD
    A["Evaluator"] --> B["Collector"]
    A --> C["Metrics"]
    
    B --> D["Interaction Data"]
    B --> E["Model Predictions"]
    
    C --> F1["TopK Metrics"]
    C --> F2["Value Metrics"]
    
    F1 --> G1["Recall"]
    F1 --> G2["Precision"]
    F1 --> G3["NDCG"]
    F1 --> G4["MRR"]
    F1 --> G5["Hit Rate"]
    
    F2 --> H1["RMSE"]
    F2 --> H2["MAE"]
    F2 --> H3["LogLoss"]
    
    A --> I["Evaluation Results"]
```

The evaluator supports different evaluation protocols:
- Full ranking: Rank all items for each user
- Negative sampling: Rank a randomly sampled subset of negative items
- Leave-one-out: Evaluate on the last item for each user

Common evaluation metrics include:
- Ranking metrics: Recall, Precision, NDCG, MRR, Hit Rate
- Rating metrics: RMSE, MAE, LogLoss, AUC

Sources: [recbole/trainer/trainer.py:561-630](). [recbole/utils/utils.py:157-171]()

## Quick Start Module

The Quick Start module provides simplified interfaces for running recommendation models with minimal configuration.

```mermaid
flowchart TD
    A["run_recbole()"] --> B["Config Initialization"]
    B --> C["Dataset Creation"]
    C --> D["Data Preparation"]
    D --> E["Model Initialization"]
    E --> F["Trainer Initialization"]
    F --> G["Model Training"]
    G --> H["Model Evaluation"]
    H --> I["Result Reporting"]
    
    J["objective_function()"] --> B
    J --> K["Hyperparameter Tuning"]
    
    L["load_data_and_model()"] --> M["Load Checkpoint"]
    M --> N["Resume Training/Evaluation"]
```

The Quick Start module is designed for:
- Simple experiment execution
- Automated model training and evaluation
- Hyperparameter tuning integration
- Result analysis and reporting

Sources: [recbole/quick_start/quick_start.py:95-179](). [recbole/quick_start/quick_start.py:196-230]()

## Hyperparameter Tuning

RecBole provides built-in support for hyperparameter optimization.

```mermaid
flowchart TD
    A["HyperTuning"] --> B["Define Search Space"]
    B --> C["Initialize Config"]
    C --> D["Train/Evaluate Model"]
    D --> E["Record Results"]
    
    subgraph "Search Strategy"
        F1["Grid Search"]
        F2["Random Search"]
        F3["Bayesian Optimization"]
    end
    
    A --> F1
    A --> F2
    A --> F3
    
    E --> G["Select Best Parameters"]
    G --> H["Final Training"]
```

The hyperparameter tuning module supports:
- Multiple search strategies (grid, random, Bayesian)
- Parallelized search execution
- Automatic parameter selection
- Result visualization and analysis

Sources: [recbole/trainer/hyper_tuning.py:24-54](). [recbole/quick_start/quick_start.py:196-230]()

## Component Interaction Patterns

The components of RecBole interact through well-defined interfaces that allow for modular development and extension.

```mermaid
flowchart TD
    subgraph "Configuration Phase"
        A["Config"] --> B["Model Config"]
        A --> C["Data Config"]
        A --> D["Training Config"]
        A --> E["Evaluation Config"]
    end
    
    subgraph "Data Phase"
        C --> F["Dataset"]
        F --> G["DataLoader"]
    end
    
    subgraph "Model Phase"
        B --> H["Recommender Model"]
    end
    
    subgraph "Training Phase"
        D --> I["Trainer"]
        G --> I
        H --> I
    end
    
    subgraph "Evaluation Phase"
        E --> J["Evaluator"]
        I --> J
    end
    
    K["Quick Start"] --> A
    K --> F
    K --> H
    K --> I
    K --> J
```

Key interaction patterns include:
1. **Configuration-based initialization**: All components are initialized based on a shared configuration object
2. **Pipeline processing**: Data flows through well-defined stages from raw data to model-ready batches
3. **Interface standardization**: Components interact through standardized interfaces
4. **Extension through inheritance**: New functionality can be added by extending base classes

Sources: [recbole/quick_start/quick_start.py:95-143](). [recbole/trainer/trainer.py:404-519]()

## Extension Points

RecBole is designed to be extensible, allowing researchers to implement custom components while reusing the existing infrastructure.

Common extension points include:
1. **Custom models**: Create new model classes by extending the base recommender classes
2. **Custom datasets**: Implement specialized dataset loading and processing
3. **Custom trainers**: Create trainers with specialized training loops
4. **Custom evaluators**: Implement new evaluation protocols and metrics
5. **Custom samplers**: Develop advanced negative sampling strategies

To extend RecBole, developers typically:
1. Identify the appropriate base class
2. Implement required methods following the interface contract
3. Register the new component in the framework (if necessary)
4. Configure the system to use the new component

Sources: [recbole/utils/utils.py:55-110](). [recbole/data/utils.py:28-76]()

## Conclusion

RecBole's modular architecture enables researchers to focus on developing specific components (e.g., new recommendation models) while leveraging the standardized infrastructure for data processing, training, and evaluation. The framework's design promotes reusability, extensibility, and reproducibility in recommendation system research and development.

---

# Page: Data Module

# Data Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recbole/config/configurator.py](recbole/config/configurator.py)
- [recbole/data/dataloader/abstract_dataloader.py](recbole/data/dataloader/abstract_dataloader.py)
- [recbole/data/dataloader/general_dataloader.py](recbole/data/dataloader/general_dataloader.py)
- [recbole/data/dataloader/knowledge_dataloader.py](recbole/data/dataloader/knowledge_dataloader.py)
- [recbole/data/dataloader/user_dataloader.py](recbole/data/dataloader/user_dataloader.py)
- [recbole/data/dataset/dataset.py](recbole/data/dataset/dataset.py)
- [recbole/data/dataset/kg_dataset.py](recbole/data/dataset/kg_dataset.py)
- [recbole/data/dataset/sequential_dataset.py](recbole/data/dataset/sequential_dataset.py)
- [recbole/data/interaction.py](recbole/data/interaction.py)
- [recbole/data/utils.py](recbole/data/utils.py)
- [recbole/properties/overall.yaml](recbole/properties/overall.yaml)
- [recbole/sampler/sampler.py](recbole/sampler/sampler.py)
- [recbole/trainer/trainer.py](recbole/trainer/trainer.py)
- [run_test.sh](run_test.sh)
- [tests/config/test_command_line.py](tests/config/test_command_line.py)
- [tests/config/test_config.py](tests/config/test_config.py)
- [tests/config/test_config_example.yaml](tests/config/test_config_example.yaml)
- [tests/config/test_overall.py](tests/config/test_overall.py)
- [tests/data/test_dataloader.py](tests/data/test_dataloader.py)
- [tests/data/test_dataset.py](tests/data/test_dataset.py)
- [tests/data/ui_feat_preparation_and_fill_nan/ui_feat_preparation_and_fill_nan.user](tests/data/ui_feat_preparation_and_fill_nan/ui_feat_preparation_and_fill_nan.user)
- [tests/evaluation_setting/test_evaluation_setting.py](tests/evaluation_setting/test_evaluation_setting.py)
- [tests/hyper_tuning/test_hyper_tuning.py](tests/hyper_tuning/test_hyper_tuning.py)
- [tests/hyper_tuning/test_hyper_tuning_config.yaml](tests/hyper_tuning/test_hyper_tuning_config.yaml)
- [tests/hyper_tuning/test_hyper_tuning_params.yaml](tests/hyper_tuning/test_hyper_tuning_params.yaml)
- [tests/metrics/test_rank_metrics.py](tests/metrics/test_rank_metrics.py)

</details>



The Data Module is a core component in RecBole that handles all aspects of data loading, processing, and preparation for recommendation systems. This module provides flexible and efficient mechanisms to handle various data formats, perform data preprocessing, and create appropriate data structures for model training and evaluation.

For information about how models use this data, see [Model Module](#3).

## Overview of Data Flow

The Data Module orchestrates several critical steps that transform raw data into model-ready batches.

```mermaid
flowchart TD
    subgraph "Data Loading & Processing"
    A["Raw Data Files"] --> B["Configuration"]
    B --> C["Dataset Creation"]
    C --> D["Data Loading"]
    D --> E["Data Preprocessing"]
    E --> F["Filtering"]
    F --> G["Dataset Splitting"]
    end
    
    subgraph "DataLoader Preparation"
    G --> H1["Train Dataset"]
    G --> H2["Validation Dataset"]
    G --> H3["Test Dataset"]
    
    H1 --> I1["Train Dataloader"]
    H2 --> I2["Validation Dataloader"]
    H3 --> I3["Test Dataloader"]
    end
    
    subgraph "Data Feeding"
    I1 --> J["Negative Sampling"]
    I1 --> K["Batching"]
    
    I2 --> L["Evaluation Mode\n(Full-Sort/Negative Sampling)"]
    I3 --> M["Evaluation Mode\n(Full-Sort/Negative Sampling)"]
    end
```

Sources: [recbole/data/utils.py:144-217](), [recbole/data/dataset/dataset.py:147-171](), [recbole/data/dataloader/general_dataloader.py:26-71]()

## Dataset Creation Process

Dataset creation is the entry point to the Data Module. The `create_dataset` function starts the process, followed by several data processing steps:

```mermaid
flowchart LR
    A["Config Object"] --> B["create_dataset()"]
    B --> C["Dataset Class Selection"]
    C --> |"General Models"| D1["Dataset"]
    C --> |"Sequential Models"| D2["SequentialDataset"]
    C --> |"Knowledge-based Models"| D3["KnowledgeBasedDataset"]
    C --> |"Context-aware Models"| D4["Dataset"]
    
    subgraph "Dataset Processing"
    D1 --> E["_load_data()"]
    D2 --> E
    D3 --> E
    D4 --> E
    E --> F["_data_filtering()"]
    F --> G["_remap_ID_all()"]
    G --> H["_fill_nan()"]
    H --> I["_normalize()"]
    end
```

Sources: [recbole/data/utils.py:28-75](), [recbole/data/dataset/dataset.py:151-170]()

## Core Dataset Classes

RecBole uses specialized dataset classes for different recommendation tasks:

```mermaid
classDiagram
    class Dataset {
        +__init__(config)
        +_from_scratch()
        +_get_preset()
        +_get_field_from_config()
        +_load_data(token, dataset_path)
        +_data_filtering()
        +_data_processing()
        +build()
    }
    Dataset <|-- SequentialDataset
    Dataset <|-- KnowledgeBasedDataset
    
    class SequentialDataset {
        +data_augmentation()
        +_benchmark_presets()
        +build()
    }
    
    class KnowledgeBasedDataset {
        +_load_kg(token, dataset_path)
        +_load_link(token, dataset_path)
        +_filter_kg_by_triple_num()
    }
```

The `Dataset` class handles general recommendation scenarios, while `SequentialDataset` adds support for sequence modeling and `KnowledgeBasedDataset` integrates knowledge graph information.

Sources: [recbole/data/dataset/dataset.py:44-166](), [recbole/data/dataset/sequential_dataset.py:23-45](), [recbole/data/dataset/kg_dataset.py:28-60]()

## Data Preparation and DataLoader Creation

After dataset creation, the `data_preparation` function orchestrates the creation of training, validation, and test dataloaders:

```mermaid
flowchart TD
    A["Config"] --> B["Dataset"]
    B --> C["dataset.build()"]
    C --> D1["train_dataset"]
    C --> D2["valid_dataset"]
    C --> D3["test_dataset"]
    
    A --> E["create_samplers()"]
    D1 --> E
    D2 --> E
    D3 --> E
    E --> F1["train_sampler"]
    E --> F2["valid_sampler"]
    E --> F3["test_sampler"]
    
    A --> G["get_dataloader()"]
    D1 --> G
    F1 --> G
    G --> H1["TrainDataLoader"]
    
    A --> I["get_dataloader()"]
    D2 --> I
    F2 --> I
    I --> H2["Evaluation DataLoader"]
    
    A --> J["get_dataloader()"]
    D3 --> J
    F3 --> J
    J --> H3["Evaluation DataLoader"]
```

Sources: [recbole/data/utils.py:144-217](), [recbole/data/utils.py:220-299]()

## DataLoader Hierarchy

RecBole implements different dataloader classes for different training and evaluation scenarios:

```mermaid
classDiagram
    class AbstractDataLoader {
        +__init__(config, dataset, sampler, shuffle)
        +_init_batch_size_and_step()
        +collate_fn()
        +__iter__()
    }
    
    AbstractDataLoader <|-- NegSampleDataLoader
    AbstractDataLoader <|-- FullSortEvalDataLoader
    AbstractDataLoader <|-- UserDataLoader
    
    class NegSampleDataLoader {
        +_set_neg_sample_args()
        +_neg_sampling()
    }
    
    NegSampleDataLoader <|-- TrainDataLoader
    NegSampleDataLoader <|-- NegSampleEvalDataLoader
    
    class TrainDataLoader {
        +collate_fn()
    }
    
    class NegSampleEvalDataLoader {
        +collate_fn()
    }
    
    class FullSortEvalDataLoader {
        +collate_fn()
    }
    
    class UserDataLoader {
        +collate_fn()
    }
```

Each dataloader type serves a specific purpose:
- `TrainDataLoader`: Used during training, generates negative samples
- `NegSampleEvalDataLoader`: Used for evaluation with negative sampling
- `FullSortEvalDataLoader`: Used for full-sort evaluation (ranks all items for each user)
- `UserDataLoader`: Special dataloader for user-based models (like autoencoders)

Sources: [recbole/data/dataloader/abstract_dataloader.py:28-114](), [recbole/data/dataloader/general_dataloader.py:26-189](), [recbole/data/dataloader/user_dataloader.py:21-53]()

## Interaction Class

The `Interaction` class is a fundamental data structure in RecBole that stores batch data as a dictionary of tensors.

```mermaid
classDiagram
    class Interaction {
        +interaction: dict
        +__init__(interaction)
        +__iter__()
        +__getattr__(item)
        +__getitem__(index)
        +__setitem__(key, value)
        +to(device, selected_field)
        +cpu()
        +numpy()
        +repeat(sizes)
        +repeat_interleave(sizes)
        +update(interaction)
        +add_prefix(prefix)
    }
```

This class provides convenient methods for manipulating batch data, including transferring data between devices, updating with new data, and applying transformations.

Sources: [recbole/data/interaction.py:43-268]()

## Negative Sampling

Negative sampling is a crucial part of training recommendation models. RecBole provides several sampler classes for this purpose:

```mermaid
classDiagram
    class AbstractSampler {
        +set_distribution(distribution)
        +_uni_sampling(sample_num)
        +_pop_sampling(sample_num)
        +sampling(sample_num)
        +get_used_ids()
        +sample_by_key_ids(key_ids, num)
    }
    
    AbstractSampler <|-- Sampler
    AbstractSampler <|-- KGSampler
    AbstractSampler <|-- RepeatableSampler
    
    class Sampler {
        +set_phase(phase)
        +sample_by_user_ids(user_ids, item_ids, num)
    }
    
    class KGSampler {
        +sample_by_entity_ids(head_entity_ids, num)
    }
    
    class RepeatableSampler {
        +sample_by_user_ids(user_ids, item_ids, num)
    }
```

- `Sampler`: Used for general recommendation tasks
- `KGSampler`: Used for knowledge-based recommendation tasks
- `RepeatableSampler`: Ensures consistent negative samples across epochs

Sources: [recbole/sampler/sampler.py:24-369]()

## Data Filtering and Preprocessing

The `Dataset` class includes several data filtering and preprocessing methods:

### Filtering Methods
- `_filter_nan_user_or_item`: Removes NaN user or item IDs
- `_remove_duplication`: Removes duplicate user-item interactions
- `_filter_by_field_value`: Filters by specific field values
- `_filter_inter_by_user_or_item`: Filters interactions based on user/item info
- `_filter_by_inter_num`: K-core filtering (removes users/items with too few interactions)

### Preprocessing Methods
- `_fill_nan`: Handles missing values
- `_normalize`: Normalizes numerical features
- `_discretization`: Converts continuous values to discrete buckets
- `_set_label_by_threshold`: Binarizes ratings based on threshold

Sources: [recbole/data/dataset/dataset.py:172-233](), [recbole/data/dataset/dataset.py:632-675]()

## Configuration Parameters

The Data Module's behavior is controlled through various configuration parameters:

| Category | Parameters | Description |
|----------|------------|-------------|
| Dataset Basics | `dataset`, `data_path` | Dataset name and path |
| File Format | `field_separator`, `seq_separator` | Delimiters in data files |
| Key Fields | `USER_ID_FIELD`, `ITEM_ID_FIELD`, `TIME_FIELD` | Identifies key columns |
| Data Filtering | `user_inter_num_interval`, `item_inter_num_interval` | K-core filtering thresholds |
| Negative Sampling | `train_neg_sample_args` | Negative sampling configuration |
| Evaluation | `eval_args` | Evaluation settings (split, mode) |
| Batch Size | `train_batch_size`, `eval_batch_size` | Batch sizes for training/evaluation |

Example configuration for negative sampling:
```yaml
train_neg_sample_args:
  distribution: uniform  # Sampling distribution (uniform/popularity)
  sample_num: 1          # Number of negative samples per positive
  alpha: 1.0             # Power for popularity distribution
  dynamic: False         # Whether to use dynamic negative sampling
```

Sources: [recbole/properties/overall.yaml:1-52](), [recbole/config/configurator.py:417-542]()

## Using the Data Module

A typical workflow for using the Data Module involves:

```python
from recbole.config import Config
from recbole.data import create_dataset, data_preparation

# Create config with desired parameters
config = Config(model='BPR', dataset='ml-100k')

# Create and process dataset
dataset = create_dataset(config)

# Prepare data for training/evaluation
train_data, valid_data, test_data = data_preparation(config, dataset)

# Use the dataloaders
for batch_data in train_data:
    # Training process
    # ...
```

Sources: [recbole/data/utils.py:28-75](), [recbole/data/utils.py:144-217]()

## Data File Format

RecBole expects data files to follow specific formats:

1. **User-Item Interactions (`dataset.inter`)**: Contains user-item interaction records
2. **User Features (`dataset.user`)**: Optional user attribute information
3. **Item Features (`dataset.item`)**: Optional item attribute information
4. **Knowledge Graph (`dataset.kg`)**: Optional knowledge graph triples (for knowledge-based models)
5. **Entity-Item Links (`dataset.link`)**: Optional links between KG entities and items

Each file starts with a header line specifying field names and types (e.g., `user_id:token    item_id:token    rating:float`).

Sources: [recbole/data/dataset/dataset.py:257-365](), [recbole/data/dataset/kg_dataset.py:238-276]()

## Key Interfaces

The Data Module provides these key interfaces:

1. **Dataset Creation**: `create_dataset(config)`
2. **Data Preparation**: `data_preparation(config, dataset)`
3. **Dataset Building**: `dataset.build()`
4. **Interaction Access**: `interaction[field_name]`
5. **DataLoader Iteration**: `for batch_data in train_data: ...`

Sources: [recbole/data/utils.py:28-75](), [recbole/data/utils.py:144-217](), [recbole/data/interaction.py:133-142]()

## Common Patterns and Best Practices

1. **Saving and Loading Datasets**: Use `config['save_dataset'] = True` to save processed datasets for faster loading in subsequent runs.
2. **Customizing Data Filtering**: Adjust filtering parameters like `user_inter_num_interval` to control data density.
3. **Configuring Negative Sampling**: Use `train_neg_sample_args` to customize negative sampling behavior.
4. **Choosing Evaluation Modes**: Set `eval_args.mode` to `full` for full-sort evaluation or `uni100` for evaluation with 100 sampled negatives.

Sources: [recbole/data/utils.py:59-70](), [recbole/config/configurator.py:417-567]()

The Data Module is a flexible system designed to handle diverse recommendation scenarios, support different data formats, and efficiently process data for various recommendation tasks.

---

# Page: Dataset Classes

# Dataset Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/user_guide/config/data_settings.rst](docs/source/user_guide/config/data_settings.rst)
- [docs/source/user_guide/config_settings.rst](docs/source/user_guide/config_settings.rst)
- [recbole/config/configurator.py](recbole/config/configurator.py)
- [recbole/data/dataloader/abstract_dataloader.py](recbole/data/dataloader/abstract_dataloader.py)
- [recbole/data/dataloader/general_dataloader.py](recbole/data/dataloader/general_dataloader.py)
- [recbole/data/dataloader/knowledge_dataloader.py](recbole/data/dataloader/knowledge_dataloader.py)
- [recbole/data/dataloader/user_dataloader.py](recbole/data/dataloader/user_dataloader.py)
- [recbole/data/dataset/dataset.py](recbole/data/dataset/dataset.py)
- [recbole/data/dataset/kg_dataset.py](recbole/data/dataset/kg_dataset.py)
- [recbole/data/dataset/sequential_dataset.py](recbole/data/dataset/sequential_dataset.py)
- [recbole/data/interaction.py](recbole/data/interaction.py)
- [recbole/data/utils.py](recbole/data/utils.py)
- [recbole/properties/dataset/ml-100k.yaml](recbole/properties/dataset/ml-100k.yaml)
- [recbole/properties/dataset/sample.yaml](recbole/properties/dataset/sample.yaml)
- [recbole/properties/overall.yaml](recbole/properties/overall.yaml)
- [recbole/sampler/sampler.py](recbole/sampler/sampler.py)
- [recbole/trainer/trainer.py](recbole/trainer/trainer.py)
- [recbole/utils/argument_list.py](recbole/utils/argument_list.py)
- [run_test.sh](run_test.sh)
- [tests/config/test_command_line.py](tests/config/test_command_line.py)
- [tests/config/test_config.py](tests/config/test_config.py)
- [tests/config/test_config_example.yaml](tests/config/test_config_example.yaml)
- [tests/config/test_overall.py](tests/config/test_overall.py)
- [tests/data/test_dataloader.py](tests/data/test_dataloader.py)
- [tests/data/test_dataset.py](tests/data/test_dataset.py)
- [tests/data/ui_feat_preparation_and_fill_nan/ui_feat_preparation_and_fill_nan.user](tests/data/ui_feat_preparation_and_fill_nan/ui_feat_preparation_and_fill_nan.user)
- [tests/evaluation_setting/test_evaluation_setting.py](tests/evaluation_setting/test_evaluation_setting.py)
- [tests/hyper_tuning/test_hyper_tuning.py](tests/hyper_tuning/test_hyper_tuning.py)
- [tests/hyper_tuning/test_hyper_tuning_config.yaml](tests/hyper_tuning/test_hyper_tuning_config.yaml)
- [tests/hyper_tuning/test_hyper_tuning_params.yaml](tests/hyper_tuning/test_hyper_tuning_params.yaml)
- [tests/metrics/test_rank_metrics.py](tests/metrics/test_rank_metrics.py)
- [tests/model/test_model.yaml](tests/model/test_model.yaml)

</details>



This page details the dataset classes in RecBole, which are responsible for loading, processing, and managing data for recommendation models. The dataset classes provide the foundation for data handling in RecBole by transforming raw data files into structured formats suitable for model training and evaluation.

For information about DataLoaders that work with these dataset classes, see [DataLoaders](#2.2).

## Overview of Dataset Classes

RecBole provides several dataset classes to handle different types of recommendation tasks:

```mermaid
classDiagram
    class "torch.utils.data.Dataset" {
        + __getitem__()
        + __len__()
    }
    class "Dataset" {
        + dataset_name
        + uid_field
        + iid_field
        + time_field
        + inter_feat
        + user_feat
        + item_feat
        + _load_data()
        + _data_filtering()
        + _remap_ID_all()
        + build()
    }
    class "SequentialDataset" {
        + max_item_list_len
        + item_list_length_field
        + data_augmentation()
    }
    class "KnowledgeBasedDataset" {
        + head_entity_field
        + tail_entity_field
        + relation_field
        + entity_field
        + kg_feat
        + item2entity
        + entity2item
        + _load_kg()
        + _load_link()
    }
    "torch.utils.data.Dataset" <|-- "Dataset"
    "Dataset" <|-- "SequentialDataset"
    "Dataset" <|-- "KnowledgeBasedDataset"
```

Sources: [recbole/data/dataset/dataset.py:44-1086](recbole/data/dataset/dataset.py:44-1086), [recbole/data/dataset/sequential_dataset.py:23-226](recbole/data/dataset/sequential_dataset.py:23-226), [recbole/data/dataset/kg_dataset.py:28-381](recbole/data/dataset/kg_dataset.py:28-381)

## Base Dataset Class

The `Dataset` class is the foundation of data handling in RecBole, providing core functionality for data loading, processing, and manipulation.

### Initialization and Data Loading Flow

```mermaid
flowchart TD
    A["Dataset.__init__"] --> B["_from_scratch"]
    B --> C["_get_preset"]
    B --> D["_get_field_from_config"]
    B --> E["_load_data"]
    B --> F["_init_alias"]
    B --> G["_data_processing"]
    
    E --> E1["_load_inter_feat"]
    E --> E2["_load_user_or_item_feat"]
    E --> E3["_load_additional_feat"]
    
    G --> G1["_build_feat_name_list"]
    G --> G2["_data_filtering"]
    G --> G3["_remap_ID_all"]
    G --> G4["_user_item_feat_preparation"]
    G --> G5["_fill_nan"]
    G --> G6["_set_label_by_threshold"]
    G --> G7["_normalize"]
    G --> G8["_discretization"]
    G --> G9["_preload_weight_matrix"]
    
    G2 --> G2_1["_filter_nan_user_or_item"]
    G2 --> G2_2["_remove_duplication"]
    G2 --> G2_3["_filter_by_field_value"]
    G2 --> G2_4["_filter_inter_by_user_or_item"]
    G2 --> G2_5["_filter_by_inter_num"]
    G2 --> G2_6["_reset_index"]
```

Sources: [recbole/data/dataset/dataset.py:103-190](recbole/data/dataset/dataset.py:103-190)

### Key Attributes

The `Dataset` class contains numerous attributes that manage the structure and content of the loaded dataset:

| Attribute | Type | Description |
|-----------|------|-------------|
| `dataset_name` | str | Name of the dataset |
| `dataset_path` | str | Local file path of this dataset |
| `field2type` | dict | Maps feature name to its type (FeatureType) |
| `field2source` | dict | Maps feature name to its source (FeatureSource) |
| `field2id_token` | dict | Maps feature name to original tokens array |
| `field2token_id` | dict | Maps feature name to token remap table |
| `field2seqlen` | dict | Maps feature name to sequence length |
| `uid_field` | str | Field name of user ID |
| `iid_field` | str | Field name of item ID |
| `label_field` | str | Field name of label |
| `time_field` | str | Field name of timestamp |
| `inter_feat` | Interaction | Data structure for interaction features |
| `user_feat` | Interaction | Data structure for user features (if exists) |
| `item_feat` | Interaction | Data structure for item features (if exists) |

Sources: [recbole/data/dataset/dataset.py:49-101](recbole/data/dataset/dataset.py:49-101)

### Data Loading Process

The data loading process involves several steps:

1. **Initialization**: Setting up basic attributes and loading configuration parameters
2. **Data Loading**: Loading data from atomic files (.inter, .user, .item, etc.)
3. **Data Processing**: Filtering, remapping IDs, and preparing data for model use

```mermaid
flowchart TD
    A["_load_data"] --> B["_load_inter_feat"]
    A --> C["_load_user_or_item_feat (for user)"]
    A --> D["_load_user_or_item_feat (for item)"]
    A --> E["_load_additional_feat"]
    
    B --> B1["Load from .inter file"]
    C --> C1["Load from .user file (if exists)"]
    D --> D1["Load from .item file (if exists)"]
    E --> E1["Load additional features (if specified)"]
    
    B1 --> F["Parse field types"]
    C1 --> F
    D1 --> F
    E1 --> F
    
    F --> G["Convert to DataFrame"]
    G --> H["Process sequence features"]
```

Sources: [recbole/data/dataset/dataset.py:256-523](recbole/data/dataset/dataset.py:256-523)

### Data Filtering

The `Dataset` class provides comprehensive data filtering functionality:

1. **Filter missing user/item IDs**: Remove interactions with missing user or item IDs
2. **Remove duplications**: Remove duplicate user-item interactions
3. **Filter by field value**: Filter data based on specific field values
4. **Filter by user/item**: Remove interactions by specific users or items
5. **K-core filtering**: Remove users and items with too few interactions

Sources: [recbole/data/dataset/dataset.py:172-190](recbole/data/dataset/dataset.py:172-190)

### Data Preprocessing

After loading and filtering, the dataset undergoes several preprocessing steps:

1. **ID Remapping**: Remap IDs for users, items, and other entities to consecutive integers
2. **Missing Value Imputation**: Fill in missing values with defaults or computed values
3. **Normalization**: Normalize numerical features if specified
4. **Discretization**: Discretize continuous features if needed

Sources: [recbole/data/dataset/dataset.py:632-740](recbole/data/dataset/dataset.py:632-740)

## SequentialDataset Class

The `SequentialDataset` class extends the base `Dataset` class to handle sequential recommendation tasks. It processes user interaction sequences to enable sequence-based models.

### Key Features

- Inherits all functionality from the base `Dataset` class
- Adds support for sequence data processing and augmentation
- Converts user interaction histories into sequence format

### Data Augmentation

The key feature of `SequentialDataset` is its data augmentation method, which creates training examples from user interaction sequences:

```mermaid
flowchart TD
    A["User Interaction Sequence\nu1: <i1, i2, i3, i4>"] --> B["Generate Training Examples"]
    B --> C1["u1, <i1> | i2"]
    B --> C2["u1, <i1, i2> | i3"]
    B --> C3["u1, <i1, i2, i3> | i4"]
    
    D["Original Features"] --> E["Augmented Features"]
    E --> E1["item_id_list: sequence of previous items"]
    E --> E2["item_length: length of sequence"]
    E --> E3["target_item_id: next item to predict"]
```

This process transforms the original data into a format suitable for sequential recommendation models, where each example contains a user's past interaction sequence and the next item to predict.

Sources: [recbole/data/dataset/sequential_dataset.py:77-153](recbole/data/dataset/sequential_dataset.py:77-153)

### Configuration Parameters

The `SequentialDataset` requires specific configuration parameters:

| Parameter | Description |
|-----------|-------------|
| `MAX_ITEM_LIST_LENGTH` | Maximum length of each item sequence |
| `ITEM_LIST_LENGTH_FIELD` | Field name for item list length |
| `LIST_SUFFIX` | Suffix for sequence feature field names |
| `POSITION_FIELD` | Field name for position IDs |

Sources: [recbole/properties/dataset/sample.yaml:41-45](recbole/properties/dataset/sample.yaml:41-45)

## KnowledgeBasedDataset Class

The `KnowledgeBasedDataset` class extends the base `Dataset` class to support knowledge-based recommendation models. It loads and processes knowledge graph data in addition to user-item interactions.

### Key Features

- Inherits all functionality from the base `Dataset` class
- Adds support for knowledge graph data
- Manages entity-item mappings

### Data Components

The `KnowledgeBasedDataset` works with three types of data:

1. **Interaction Data**: User-item interactions (same as base `Dataset`)
2. **Knowledge Graph Data**: Entity-relation-entity triplets
3. **Link Data**: Mappings between items and entities

```mermaid
flowchart TD
    A["KnowledgeBasedDataset"] --> B["Interaction Data\n(.inter files)"]
    A --> C["Knowledge Graph Data\n(.kg files)"]
    A --> D["Link Data\n(.link files)"]
    
    B --> B1["user_id, item_id, rating, ..."]
    C --> C1["head_id, relation_id, tail_id"]
    D --> D1["item_id, entity_id"]
    
    B1 --> E["Recommendation\nComponent"]
    C1 --> F["Knowledge Graph\nComponent"]
    D1 --> G["Bridge between\nComponents"]
```

Sources: [recbole/data/dataset/kg_dataset.py:49-65](recbole/data/dataset/kg_dataset.py:49-65)

### Entity Management

The `KnowledgeBasedDataset` handles entities in a special way:

1. All entities are remapped into three consecutive ID sections:
   - Virtual entities that only exist in interaction data
   - Entities that exist in both interaction data and KG triplets
   - Entities that only exist in KG triplets

2. It maintains mappings between items and entities through:
   - `item2entity`: Dict mapping item_id to entity_id
   - `entity2item`: Dict mapping entity_id to item_id

Sources: [recbole/data/dataset/kg_dataset.py:29-65](recbole/data/dataset/kg_dataset.py:29-65)

### Configuration Parameters

The `KnowledgeBasedDataset` requires specific configuration parameters:

| Parameter | Description |
|-----------|-------------|
| `HEAD_ENTITY_ID_FIELD` | Field name for head entity ID |
| `TAIL_ENTITY_ID_FIELD` | Field name for tail entity ID |
| `RELATION_ID_FIELD` | Field name for relation ID |
| `ENTITY_ID_FIELD` | Field name for entity ID |
| `kg_reverse_r` | Whether to reverse relations for bidirectional edges |
| `entity_kg_num_interval` | Entity filtering interval |
| `relation_kg_num_interval` | Relation filtering interval |

Sources: [recbole/properties/dataset/sample.yaml:47-54](recbole/properties/dataset/sample.yaml:47-54)

## Data Interaction with Configuration

The dataset classes interact closely with the configuration system in RecBole. The `Config` class provides parameters that control the behavior of datasets.

```mermaid
flowchart TD
    A["Config"] --> B["Dataset Parameters"]
    B --> C1["Basic Fields\n(USER_ID_FIELD, ITEM_ID_FIELD, etc.)"]
    B --> C2["File Format\n(field_separator, seq_separator)"]
    B --> C3["Filtering Settings\n(rm_dup_inter, filter_inter_by_user_or_item)"]
    B --> C4["Preprocessing Settings\n(normalize_field, normalize_all)"]
    
    A --> D["create_dataset()"]
    D --> E["Dataset Instance"]
    E --> F["data_preparation()"]
    F --> G["DataLoader Objects"]
```

Sources: [recbole/config/configurator.py:37-636](recbole/config/configurator.py:37-636), [recbole/data/utils.py:28-75](recbole/data/utils.py:28-75)

## Using Dataset Classes

The datasets are typically not used directly but instead are constructed through the `create_dataset` utility function, which creates the appropriate dataset class based on the model type:

```python
# Dataset creation based on model type
if hasattr(dataset_module, config["model"] + "Dataset"):
    dataset_class = getattr(dataset_module, config["model"] + "Dataset")
else:
    model_type = config["MODEL_TYPE"]
    type2class = {
        ModelType.GENERAL: "Dataset",
        ModelType.SEQUENTIAL: "SequentialDataset",
        ModelType.CONTEXT: "Dataset",
        ModelType.KNOWLEDGE: "KnowledgeBasedDataset",
        ModelType.TRADITIONAL: "Dataset",
        ModelType.DECISIONTREE: "Dataset",
    }
    dataset_class = getattr(dataset_module, type2class[model_type])
```

The `data_preparation` function then processes the created dataset to build training, validation, and test dataloaders:

```python
def data_preparation(config, dataset):
    """Split the dataset and create dataloaders."""
    dataloaders = load_split_dataloaders(config)
    if dataloaders is not None:
        train_data, valid_data, test_data = dataloaders
        dataset._change_feat_format()
    else:
        model_type = config["MODEL_TYPE"]
        built_datasets = dataset.build()

        train_dataset, valid_data, test_data = built_datasets
        # Create appropriate samplers and dataloaders
        ...
    return train_data, valid_data, test_data
```

Sources: [recbole/data/utils.py:28-217](recbole/data/utils.py:28-217)

## Relationship with Dataloaders

After a dataset is created and built, it is used to create dataloaders that will feed data to models during training and evaluation. The relationship between datasets and dataloaders is shown below:

```mermaid
flowchart TD
    A["Dataset Classes"] --> B["Dataset.build()"]
    B --> C["Built Datasets\n(train, valid, test)"]
    C --> D["DataLoader Classes"]
    
    D --> D1["TrainDataLoader"]
    D --> D2["NegSampleEvalDataLoader"]
    D --> D3["FullSortEvalDataLoader"]
    
    A --> A1["Dataset"]
    A --> A2["SequentialDataset"]
    A --> A3["KnowledgeBasedDataset"]
    
    A1 -.-> D1
    A1 -.-> D2
    A1 -.-> D3
    
    A2 -.-> D1
    A2 -.-> D3
    
    A3 -.-> D1
    A3 -.-> D2
    A3 -.-> D3
```

Sources: [recbole/data/dataloader/general_dataloader.py:26-289](recbole/data/dataloader/general_dataloader.py:26-289), [recbole/data/dataloader/abstract_dataloader.py:28-233](recbole/data/dataloader/abstract_dataloader.py:28-233)

## Configuration Options for Datasets

The behavior of dataset classes can be customized through configuration parameters. Here are some key configuration options:

### Data File Format

```yaml
# Atomic File Format
field_separator: "\t"  # Separator of different columns in atomic files
seq_separator: " "     # Separator inside sequence features
```

### Basic Fields

```yaml
# Basic Information
USER_ID_FIELD: user_id          # Field name of user ID feature
ITEM_ID_FIELD: item_id          # Field name of item ID feature
RATING_FIELD: rating            # Field name of rating feature
TIME_FIELD: timestamp           # Field name of timestamp feature
```

### Data Filtering Options

```yaml
# Filtering
rm_dup_inter: ~                 # Whether to remove duplicated user-item interactions
val_interval: ~                 # Filter interactions by value ranges
filter_inter_by_user_or_item: True    # Whether to filter interactions by user or item
user_inter_num_interval: "[0,inf)"    # User interaction count filtering interval
item_inter_num_interval: "[0,inf)"    # Item interaction count filtering interval
```

### Preprocessing Options

```yaml
# Preprocessing
alias_of_user_id: ~             # Fields to remap to same index system as USER_ID_FIELD
alias_of_item_id: ~             # Fields to remap to same index system as ITEM_ID_FIELD
normalize_field: ~              # Fields to normalize
normalize_all: ~                # Whether to normalize all float-like fields
```

Sources: [recbole/properties/dataset/sample.yaml:1-56](recbole/properties/dataset/sample.yaml:1-56), [recbole/properties/dataset/ml-100k.yaml:1-51](recbole/properties/dataset/ml-100k.yaml:1-51)

## Data Format Requirements

RecBole datasets require data files to follow a specific format:

1. **Atomic File Format**: Tab-separated columns with headers in the format `field_name:field_type`
2. **Supported Field Types**:
   - `token`: Categorical features
   - `token_seq`: Sequence of categorical features
   - `float`: Numerical features
   - `float_seq`: Sequence of numerical features

### Example Data Format

```
user_id:token    item_id:token    rating:float    timestamp:float
1    2    4.0    1546300800
1    6    5.0    1546301000
2    3    3.0    1546300800
...
```

Sources: [recbole/data/dataset/dataset.py:427-523](recbole/data/dataset/dataset.py:427-523)

## Summary

Dataset classes in RecBole provide the foundation for data handling in the recommendation framework. They handle data loading, preprocessing, and transformation, making the data suitable for training recommendation models. The three main dataset classes (Dataset, SequentialDataset, and KnowledgeBasedDataset) are designed to support different types of recommendation tasks, each with specific features and processing methods tailored to their requirements.

---

# Page: DataLoaders

# DataLoaders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recbole/config/configurator.py](recbole/config/configurator.py)
- [recbole/data/dataloader/abstract_dataloader.py](recbole/data/dataloader/abstract_dataloader.py)
- [recbole/data/dataloader/general_dataloader.py](recbole/data/dataloader/general_dataloader.py)
- [recbole/data/dataloader/knowledge_dataloader.py](recbole/data/dataloader/knowledge_dataloader.py)
- [recbole/data/dataloader/user_dataloader.py](recbole/data/dataloader/user_dataloader.py)
- [recbole/data/dataset/dataset.py](recbole/data/dataset/dataset.py)
- [recbole/data/dataset/kg_dataset.py](recbole/data/dataset/kg_dataset.py)
- [recbole/data/dataset/sequential_dataset.py](recbole/data/dataset/sequential_dataset.py)
- [recbole/data/interaction.py](recbole/data/interaction.py)
- [recbole/data/utils.py](recbole/data/utils.py)
- [recbole/properties/overall.yaml](recbole/properties/overall.yaml)
- [recbole/sampler/sampler.py](recbole/sampler/sampler.py)
- [recbole/trainer/trainer.py](recbole/trainer/trainer.py)
- [run_test.sh](run_test.sh)
- [tests/config/test_command_line.py](tests/config/test_command_line.py)
- [tests/config/test_config.py](tests/config/test_config.py)
- [tests/config/test_config_example.yaml](tests/config/test_config_example.yaml)
- [tests/config/test_overall.py](tests/config/test_overall.py)
- [tests/data/test_dataloader.py](tests/data/test_dataloader.py)
- [tests/data/test_dataset.py](tests/data/test_dataset.py)
- [tests/data/ui_feat_preparation_and_fill_nan/ui_feat_preparation_and_fill_nan.user](tests/data/ui_feat_preparation_and_fill_nan/ui_feat_preparation_and_fill_nan.user)
- [tests/evaluation_setting/test_evaluation_setting.py](tests/evaluation_setting/test_evaluation_setting.py)
- [tests/hyper_tuning/test_hyper_tuning.py](tests/hyper_tuning/test_hyper_tuning.py)
- [tests/hyper_tuning/test_hyper_tuning_config.yaml](tests/hyper_tuning/test_hyper_tuning_config.yaml)
- [tests/hyper_tuning/test_hyper_tuning_params.yaml](tests/hyper_tuning/test_hyper_tuning_params.yaml)
- [tests/metrics/test_rank_metrics.py](tests/metrics/test_rank_metrics.py)

</details>



DataLoaders in RecBole are responsible for loading and preparing data for both model training and evaluation. They facilitate the efficient batching, sampling, and transformation of data before feeding it to recommendation models. This document explains how DataLoaders work, their types, and how they interact with other components in the RecBole framework.

For information about the dataset classes that provide the data to DataLoaders, see [Dataset Classes](#2.1).

## DataLoader Architecture

DataLoaders in RecBole follow a hierarchical structure, with an abstract base class that defines the common interface and specialized implementations for different scenarios.

```mermaid
classDiagram
    class "AbstractDataLoader" {
        +__init__(config, dataset, sampler, shuffle)
        +_init_batch_size_and_step()
        +update_config(config)
        +set_batch_size(batch_size)
        +collate_fn()
    }
    
    class "NegSampleDataLoader" {
        +_set_neg_sample_args(config, dataset, dl_format, neg_sample_args)
        +_neg_sampling(inter_feat)
        +_neg_sample_by_point_wise_sampling(inter_feat, neg_item_ids)
        +_neg_sample_by_pair_wise_sampling(inter_feat, neg_item_ids)
    }
    
    class "TrainDataLoader" {
        +__init__(config, dataset, sampler, shuffle)
        +_init_batch_size_and_step()
        +update_config(config)
        +collate_fn(index)
    }
    
    class "NegSampleEvalDataLoader" {
        +__init__(config, dataset, sampler, shuffle)
        +_init_batch_size_and_step()
        +update_config(config)
        +collate_fn(index)
    }
    
    class "FullSortEvalDataLoader" {
        +__init__(config, dataset, sampler, shuffle)
        +_init_batch_size_and_step()
        +update_config(config)
        +collate_fn(index)
    }
    
    class "KGDataLoader" {
        +__init__(config, dataset, sampler, shuffle)
        +_init_batch_size_and_step()
        +collate_fn(index)
    }
    
    class "KnowledgeBasedDataLoader" {
        +__init__(config, dataset, sampler, kg_sampler, shuffle)
        +set_mode(state)
        +_next_batch_data()
    }
    
    class "UserDataLoader" {
        +__init__(config, dataset, sampler, shuffle)
        +_init_batch_size_and_step()
        +collate_fn(index)
    }
    
    AbstractDataLoader <|-- NegSampleDataLoader
    NegSampleDataLoader <|-- TrainDataLoader
    NegSampleDataLoader <|-- NegSampleEvalDataLoader
    AbstractDataLoader <|-- FullSortEvalDataLoader
    AbstractDataLoader <|-- KGDataLoader
    AbstractDataLoader <|-- UserDataLoader
```

Sources: [recbole/data/dataloader/abstract_dataloader.py:28-114](). [recbole/data/dataloader/abstract_dataloader.py:116-233](). [recbole/data/dataloader/general_dataloader.py:26-72](). [recbole/data/dataloader/general_dataloader.py:74-182](). [recbole/data/dataloader/general_dataloader.py:184-288](). [recbole/data/dataloader/knowledge_dataloader.py:22-67](). [recbole/data/dataloader/knowledge_dataloader.py:70-162](). [recbole/data/dataloader/user_dataloader.py:21-53]().

### Core Concepts

1. **AbstractDataLoader**: The base class for all DataLoaders, inheriting from PyTorch's DataLoader. It defines the basic structure and methods that all DataLoaders must implement.

2. **NegSampleDataLoader**: An abstract class that extends AbstractDataLoader and provides negative sampling capabilities, which is essential for training and evaluating recommendation models.

3. **Specialized DataLoaders**: Various implementations for different scenarios, including training, evaluation with negative sampling, full-sort evaluation, and knowledge-based recommendation.

## DataLoader Types

RecBole provides several specialized DataLoader types to handle different tasks and model requirements:

### Training DataLoaders

- **TrainDataLoader**: The primary DataLoader for training general recommendation models. It provides both positive interactions and (optionally) negative samples.

### Evaluation DataLoaders

- **NegSampleEvalDataLoader**: Used for evaluation when negative sampling is required. It generates a specified number of negative items for each positive user-item interaction.

- **FullSortEvalDataLoader**: Used for full-sort evaluation, where the model predicts rankings for all items for each user.

### Specialized DataLoaders

- **UserDataLoader**: A DataLoader that only returns user IDs. It's used by specific recommendation models like AutoEncoder-based models.

- **KGDataLoader**: Specifically designed for loading knowledge graph triplets.

- **KnowledgeBasedDataLoader**: A wrapper around both TrainDataLoader and KGDataLoader to support knowledge-based recommendation models.

## DataLoader Workflow

```mermaid
flowchart TD
    A["Config"] --> B["Dataset"]
    B --> C["create_samplers()"]
    C --> D1["train_sampler"]
    C --> D2["valid_sampler"]
    C --> D3["test_sampler"]
    B --> E["data_preparation()"]
    D1 --> E
    D2 --> E
    D3 --> E
    E --> F1["TrainDataLoader"]
    E --> F2["Evaluation DataLoader"]
    F1 --> G["Trainer.fit()"]
    F2 --> H["Trainer.evaluate()"]
    
    subgraph "Training Loop"
        G --> I["_train_epoch()"]
        I --> J["DataLoader iteration"]
        J --> K["Batch processing"]
        K --> L["Negative sampling"]
        L --> M["Model.calculate_loss()"]
    end
    
    subgraph "Evaluation Loop"
        H --> N["DataLoader iteration"]
        N --> O["_full_sort_batch_eval() or _neg_sample_batch_eval()"]
        O --> P["Model.predict()"]
        P --> Q["Evaluator.evaluate()"]
    end
```

Sources: [recbole/data/utils.py:144-217](). [recbole/trainer/trainer.py:203-266](). [recbole/trainer/trainer.py:521-627]().

### Data Preparation

The `data_preparation` function in `recbole/data/utils.py` is responsible for creating the appropriate DataLoaders based on the configuration:

1. First, it tries to load split DataLoaders from a saved file if available.
2. If not, it creates new DataLoaders by:
   - Building datasets from the original dataset
   - Creating samplers for training, validation, and testing
   - Creating appropriate DataLoaders based on model type and evaluation settings

### Negative Sampling

Negative sampling is a crucial part of training and evaluating recommendation models. RecBole offers several options:

- **Uniform sampling**: Randomly selecting negative items from all items.
- **Popularity-based sampling**: Sampling negative items based on their popularity.
- **Dynamic sampling**: Using the model to select hard negative samples during training.

### Batch Processing

DataLoaders handle batch processing in different ways:

- **TrainDataLoader**: Produces batches with positive and (optionally) negative samples.
- **FullSortEvalDataLoader**: Prepares batches where each user is evaluated against all items.
- **NegSampleEvalDataLoader**: Creates evaluation batches with a specified number of negative samples per positive interaction.

## DataLoader Configuration and Usage

The behavior of DataLoaders is controlled through various configuration parameters, which can be set in configuration files or passed as arguments.

### Key Configuration Parameters

| Parameter | Description | Default Value | Used By |
|-----------|-------------|---------------|---------|
| `train_batch_size` | Batch size during training | 2048 | TrainDataLoader |
| `eval_batch_size` | Batch size during evaluation | 4096 | Evaluation DataLoaders |
| `train_neg_sample_args` | Negative sampling settings for training | `{"distribution": "uniform", "sample_num": 1, "alpha": 1.0, "dynamic": False, "candidate_num": 0}` | TrainDataLoader |
| `eval_args.mode` | Evaluation mode (`full`, `labeled`, or `uni/pop{N}`) | `{"valid": "full", "test": "full"}` | Evaluation DataLoaders |
| `shuffle` | Whether to shuffle data | `True` | All DataLoaders |
| `worker` | Number of worker processes | 0 | All DataLoaders |

Sources: [recbole/properties/overall.yaml:20-38](). [recbole/properties/overall.yaml:40-52]().

### Configuring DataLoaders

DataLoaders are typically created through the `data_preparation` function, which takes a Config object and a Dataset object:

```python
train_data, valid_data, test_data = data_preparation(config, dataset)
```

The correct DataLoader type is automatically determined based on the model type and evaluation settings:

```mermaid
flowchart TD
    A["get_dataloader()"] --> B{"Model in AE models?"}
    B -->|Yes| C["_get_AE_dataloader()"]
    B -->|No| D{"Phase == 'train'?"}
    
    D -->|Yes| E{"ModelType == KNOWLEDGE?"}
    E -->|Yes| F["Return KnowledgeBasedDataLoader"]
    E -->|No| G["Return TrainDataLoader"]
    
    D -->|No| H{"eval_mode == 'full'?"}
    H -->|Yes| I["Return FullSortEvalDataLoader"]
    H -->|No| J["Return NegSampleEvalDataLoader"]
    
    C --> K{"Phase == 'train'?"}
    K -->|Yes| L["Return UserDataLoader"]
    K -->|No| M{"eval_mode == 'full'?"}
    M -->|Yes| N["Return FullSortEvalDataLoader"]
    M -->|No| O["Return NegSampleEvalDataLoader"]
```

Sources: [recbole/data/utils.py:220-268](). [recbole/data/utils.py:270-299]().

## DataLoader Internals

### AbstractDataLoader

The `AbstractDataLoader` class extends PyTorch's DataLoader and provides the foundation for all RecBole DataLoaders. Key methods include:

- `_init_batch_size_and_step()`: Initializes batch size and step size for iteration.
- `update_config(config)`: Updates the configuration of the DataLoader.
- `set_batch_size(batch_size)`: Sets the batch size.
- `collate_fn()`: Collects sampled indices and applies data processing.

Sources: [recbole/data/dataloader/abstract_dataloader.py:28-114]().

### NegSampleDataLoader

The `NegSampleDataLoader` class extends `AbstractDataLoader` and adds negative sampling capabilities:

- `_set_neg_sample_args()`: Sets up negative sampling parameters.
- `_neg_sampling()`: Performs negative sampling.
- `_neg_sample_by_pair_wise_sampling()`: Implements pair-wise negative sampling.
- `_neg_sample_by_point_wise_sampling()`: Implements point-wise negative sampling.

Sources: [recbole/data/dataloader/abstract_dataloader.py:116-233]().

### TrainDataLoader

The `TrainDataLoader` class is used for training and handles batch creation and negative sampling:

- `_init_batch_size_and_step()`: Adjusts batch size based on negative sampling settings.
- `collate_fn(index)`: Creates training batches with appropriate negative samples.

Sources: [recbole/data/dataloader/general_dataloader.py:26-72]().

### FullSortEvalDataLoader

The `FullSortEvalDataLoader` class is used for full-sort evaluation:

- `_init_batch_size_and_step()`: Sets batch size for efficient full-sort evaluation.
- `collate_fn(index)`: Creates evaluation batches where each user is evaluated against all items.

Sources: [recbole/data/dataloader/general_dataloader.py:184-288]().

## Integration with Training Process

DataLoaders are integral to the training and evaluation process, working closely with the Trainer:

1. During training (`_train_epoch`), the Trainer iterates through batches from the TrainDataLoader, processes each batch, and updates the model.

2. During evaluation (`evaluate`), the Trainer uses either `_full_sort_batch_eval` or `_neg_sample_batch_eval` depending on the type of evaluation DataLoader, processes each batch, and collects predictions for metric calculation.

Sources: [recbole/trainer/trainer.py:203-266](). [recbole/trainer/trainer.py:521-627]().

## Special Case: Dynamic Negative Sampling

RecBole supports dynamic negative sampling, where the model is used to select hard negative examples during training. This requires:

1. Setting `dynamic` to `True` in `train_neg_sample_args`.
2. Setting an appropriate `candidate_num`.
3. Providing the model to the DataLoader via `get_model` before training.

The DataLoader will then use the model to select the most difficult negative samples from a candidate pool.

Sources: [recbole/data/dataloader/abstract_dataloader.py:180-202]().

## Conclusion

RecBole's DataLoader system is a flexible and powerful component that handles the complex data preparation tasks needed for recommendation model training and evaluation. By understanding how DataLoaders work and how to configure them, users can customize their recommendation model training process to their specific needs.

---

# Page: Data Transformations

# Data Transformations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recbole/config/configurator.py](recbole/config/configurator.py)
- [recbole/data/dataloader/abstract_dataloader.py](recbole/data/dataloader/abstract_dataloader.py)
- [recbole/data/dataloader/general_dataloader.py](recbole/data/dataloader/general_dataloader.py)
- [recbole/data/dataloader/knowledge_dataloader.py](recbole/data/dataloader/knowledge_dataloader.py)
- [recbole/data/dataloader/user_dataloader.py](recbole/data/dataloader/user_dataloader.py)
- [recbole/data/dataset/dataset.py](recbole/data/dataset/dataset.py)
- [recbole/data/dataset/kg_dataset.py](recbole/data/dataset/kg_dataset.py)
- [recbole/data/dataset/sequential_dataset.py](recbole/data/dataset/sequential_dataset.py)
- [recbole/data/interaction.py](recbole/data/interaction.py)
- [recbole/data/transform.py](recbole/data/transform.py)
- [recbole/data/utils.py](recbole/data/utils.py)
- [recbole/model/sequential_recommender/bert4rec.py](recbole/model/sequential_recommender/bert4rec.py)
- [recbole/model/sequential_recommender/caser.py](recbole/model/sequential_recommender/caser.py)
- [recbole/model/sequential_recommender/fdsa.py](recbole/model/sequential_recommender/fdsa.py)
- [recbole/model/sequential_recommender/gcsan.py](recbole/model/sequential_recommender/gcsan.py)
- [recbole/model/sequential_recommender/gru4recf.py](recbole/model/sequential_recommender/gru4recf.py)
- [recbole/model/sequential_recommender/nextitnet.py](recbole/model/sequential_recommender/nextitnet.py)
- [recbole/model/sequential_recommender/s3rec.py](recbole/model/sequential_recommender/s3rec.py)
- [recbole/model/sequential_recommender/sasrec.py](recbole/model/sequential_recommender/sasrec.py)
- [recbole/model/sequential_recommender/sasrecf.py](recbole/model/sequential_recommender/sasrecf.py)
- [recbole/properties/model/BERT4Rec.yaml](recbole/properties/model/BERT4Rec.yaml)
- [recbole/properties/overall.yaml](recbole/properties/overall.yaml)
- [recbole/sampler/sampler.py](recbole/sampler/sampler.py)
- [recbole/trainer/trainer.py](recbole/trainer/trainer.py)
- [tests/data/reorder_dataset/reorder_dataset.inter](tests/data/reorder_dataset/reorder_dataset.inter)
- [tests/data/test_transform.py](tests/data/test_transform.py)

</details>



## Overview

Data transformations in RecBole are preprocessing operations applied to item sequences, primarily for sequential recommendation models. These transformations modify item sequences in various ways to enable specific learning objectives, enhance model performance, or perform data augmentation.

Sequential recommendation models often benefit from or require special data preprocessing techniques, like masking item sequences for masked language modeling in BERT4Rec or inverting sequences for better handling of temporal dependencies.

This document explains the available transformations in RecBole, how they're configured, and how they integrate with the overall recommendation pipeline.

## Architecture

Data transformations in RecBole occur between the data loading stage and model training stage. The transformation process is integrated into the dataloader's `collate_fn` method, which transforms each batch of data before passing it to the model.

```mermaid
flowchart TD
    A["Raw Dataset"] --> B["DataLoader"]
    B --> C["collate_fn"]
    C --> D["Transform Object"]
    D --> E["Transformed Data"]
    E --> F["Model Training"]
    
    subgraph "Data Transformation"
        C
        D
        E
    end
```

Sources: [recbole/data/dataloader/abstract_dataloader.py:41-46](recbole/data/dataloader/abstract_dataloader.py:41-46), [recbole/data/dataloader/general_dataloader.py:66-71](recbole/data/dataloader/general_dataloader.py:66-71)

## Transformation Types

RecBole provides several built-in transformation types, each designed for different purposes in sequential recommendation.

### 1. MaskItemSequence

Masks items in a sequence by replacing them with a special mask token. This is primarily used for masked language modeling in models like BERT4Rec, where the model learns to predict the masked items based on context.

```mermaid
flowchart LR
    A["Original Sequence:
    [1, 2, 3, 4, 5]"] --> B["Masked Sequence:
    [1, M, 3, M, 5]"]
    
    C["M = Mask Token"]
```

When this transformation is applied:
1. It randomly selects items in the sequence with probability `mask_ratio`
2. Replaces selected items with a mask token (represented by `n_items` in the code)
3. Records original items as positive examples and randomly sampled items as negative examples
4. Tracks the positions of masked items

The transformed batch includes:
- `MASK_ITEM_SEQ`: The sequence with masks
- `POS_ITEMS`: The original items at masked positions
- `NEG_ITEMS`: Randomly sampled negative items
- `MASK_INDEX`: The indices of masked positions

Sources: [recbole/data/transform.py:44-192](recbole/data/transform.py:44-192), [recbole/model/sequential_recommender/bert4rec.py:49-54](recbole/model/sequential_recommender/bert4rec.py:49-54)

### 2. InverseItemSequence

Inverts the order of items in a sequence. This helps models better understand temporal dependencies or provides a different view of the sequence for data augmentation.

```mermaid
flowchart LR
    A["Original Sequence:
    [1, 2, 3, 0, 0, 0]"] --> B["Inverted Sequence:
    [0, 0, 0, 1, 2, 3]"]
```

In this transformation:
1. The sequence is reversed with padding elements (zeros) maintained at the correct end
2. The transformed batch includes a new field `INVERSE_ITEM_SEQ` containing the inverted sequence

Sources: [recbole/data/transform.py:195-212](recbole/data/transform.py:195-212), [tests/data/test_transform.py:86-130](tests/data/test_transform.py:86-130)

### 3. CropItemSequence

Crops a sequence to retain only a subset of the original items. The cropping ratio is controlled by a parameter `eta`.

```mermaid
flowchart TD
    A["Original Sequence:
    [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]"] 
    A --> B["First Mode:
    [1, 2, 3, 4, 5, 6]"]
    A --> C["Last Mode:
    [5, 6, 7, 8, 9, 10]"]
    A --> D["Random Mode:
    [3, 4, 5, 6, 7, 8]"]
```

With this transformation:
1. A cropping ratio `eta` determines the length of the cropped sequence
2. The cropping mode (first, last, or random) is randomly selected
3. The transformed batch includes new sequences of reduced length

Sources: [recbole/data/transform.py:215-267](recbole/data/transform.py:215-267), [tests/data/test_transform.py:132-178](tests/data/test_transform.py:132-178)

### 4. ReorderItemSequence

Reorders items in a sequence to create variations for data augmentation. This helps models learn more robust representations.

```mermaid
flowchart LR
    A["Original Sequence:
    [1, 2, 3, 4, 5]"] --> B["Reordered Sequence:
    [1, 3, 2, 5, 4]"]
```

Sources: [recbole/data/transform.py:270-310](recbole/data/transform.py:270-310), [tests/data/test_transform.py:180-218](tests/data/test_transform.py:180-218)

### 5. UserDefinedTransform

A placeholder for custom transformations. Users can implement their own transformation logic.

## Integration with Models

Different sequential models use different transformations:

```mermaid
graph TD
    A["RecBole Sequential Models"] --> B["Models with Transformations"]
    B --> C["BERT4Rec <br> Uses MaskItemSequence"]
    B --> D["S3Rec <br> Uses MaskItemSequence"]
    B --> E["FDSA <br> May use other transformations"]
    B --> F["SASRec <br> May use other transformations"]
    B --> G["Other Models"]
```

### BERT4Rec Model Example

BERT4Rec is a prime example of a model that relies on data transformations. It uses `MaskItemSequence` for its masked language modeling objective:

1. The configuration specifies `transform: mask_itemseq` and `mask_ratio: 0.2`
2. During data loading, some items in sequences are masked with probability 0.2
3. The model receives sequences with masked items and learns to predict the original items at those positions

Sources: [recbole/model/sequential_recommender/bert4rec.py:34-242](recbole/model/sequential_recommender/bert4rec.py:34-242), [recbole/properties/model/BERT4Rec.yaml:1-14](recbole/properties/model/BERT4Rec.yaml:1-14)

## Configuration

Data transformations are configured in the model configuration through the `transform` parameter and additional transformation-specific parameters:

```
# For MaskItemSequence
transform: mask_itemseq
mask_ratio: 0.2

# For CropItemSequence
transform: crop_itemseq
eta: 0.6

# For InverseItemSequence
transform: inverse_itemseq

# For ReorderItemSequence
transform: reorder_itemseq
```

The transformation is created by the `construct_transform` function based on this configuration:

```python
def construct_transform(config):
    """
    Transformation for batch data.
    """
    if config["transform"] is None:
        return Equal(config)
    else:
        str2transform = {
            "mask_itemseq": MaskItemSequence,
            "inverse_itemseq": InverseItemSequence,
            "crop_itemseq": CropItemSequence,
            "reorder_itemseq": ReorderItemSequence,
            "user_defined": UserDefinedTransform,
        }
        if config["transform"] not in str2transform:
            raise NotImplementedError(
                f"There is no transform named '{config['transform']}'"
            )

        return str2transform[config["transform"]](config)
```

Sources: [recbole/data/transform.py:14-33](recbole/data/transform.py:14-33)

## Implementation Details

### Transformation Process

```mermaid
sequenceDiagram
    participant DataLoader
    participant TransformObject
    participant Interaction
    participant Model
    
    DataLoader->>DataLoader: collate_fn(index)
    DataLoader->>TransformObject: transform(dataset, interaction)
    TransformObject->>Interaction: Apply transformation
    Interaction->>TransformObject: Return updated interaction
    TransformObject->>DataLoader: Return transformed data
    DataLoader->>Model: Feed transformed batch
```

Each transformation class implements a `__call__` method that:
1. Takes a dataset and an interaction as input
2. Performs the specific transformation on the interaction data
3. Returns the transformed interaction

For example, in the `TrainDataLoader`:

```python
def collate_fn(self, index):
    index = np.array(index)
    data = self._dataset[index]
    transformed_data = self.transform(self._dataset, data)
    return self._neg_sampling(transformed_data)
```

Sources: [recbole/data/dataloader/general_dataloader.py:67-71](recbole/data/dataloader/general_dataloader.py:67-71), [recbole/data/dataloader/abstract_dataloader.py:98-100](recbole/data/dataloader/abstract_dataloader.py:98-100)

### Data Flow

The transformation process is part of a larger data flow in RecBole:

```mermaid
flowchart TD
    A["Config"] --> B["Dataset Creation"]
    B --> C["DataLoader Creation"]
    C --> D["Apply Transform"]
    D --> E["Negative Sampling"]
    E --> F["Batch to Model"]
    F --> G["Model Training"]
    
    subgraph "Data Processing Pipeline"
        B
        C
        D
        E
    end
```

Sources: [recbole/data/utils.py:144-196](recbole/data/utils.py:144-196), [recbole/data/dataloader/general_dataloader.py:26-71](recbole/data/dataloader/general_dataloader.py:26-71)

## Creating Custom Transformations

To create a custom transformation:

1. Create a class that implements the `__call__` method
2. Register it in the `construct_transform` function
3. Use it in your configuration

Example skeleton:

```python
class MyCustomTransform:
    def __init__(self, config):
        # Initialize your transform with config parameters
        self.ITEM_SEQ = config["ITEM_ID_FIELD"] + config["LIST_SUFFIX"]
        self.MY_TRANSFORM_SEQ = "My_" + self.ITEM_SEQ
        
    def __call__(self, dataset, interaction):
        # Transform the interaction
        item_seq = interaction[self.ITEM_SEQ]
        # Apply your custom logic
        transformed_seq = custom_logic(item_seq)
        
        # Create new fields
        new_dict = {
            self.MY_TRANSFORM_SEQ: transformed_seq
        }
        # Update the interaction
        interaction.update(Interaction(new_dict))
        return interaction
```

Then register it:

```python
def construct_transform(config):
    # ...
    str2transform = {
        # ...
        "my_custom": MyCustomTransform,
    }
    # ...
```

And use it in configuration:

```yaml
transform: my_custom
```

## Conclusion

Data transformations in RecBole provide a flexible mechanism for preprocessing sequential data before model training. They enable various learning objectives like masked language modeling and support data augmentation techniques. The modular design allows for easy extension with custom transformations.

Different models can leverage different transformations to achieve their specific goals. Understanding and properly configuring these transformations is essential for getting the best performance from sequential recommendation models in RecBole.

---

# Page: Dataset Configuration

# Dataset Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/user_guide/config/data_settings.rst](docs/source/user_guide/config/data_settings.rst)
- [docs/source/user_guide/config_settings.rst](docs/source/user_guide/config_settings.rst)
- [recbole/properties/dataset/ml-100k.yaml](recbole/properties/dataset/ml-100k.yaml)
- [recbole/properties/dataset/sample.yaml](recbole/properties/dataset/sample.yaml)
- [recbole/properties/dataset/url.yaml](recbole/properties/dataset/url.yaml)
- [recbole/utils/argument_list.py](recbole/utils/argument_list.py)
- [recbole/utils/url.py](recbole/utils/url.py)
- [run_example/session_based_rec_example.py](run_example/session_based_rec_example.py)
- [tests/model/test_model.yaml](tests/model/test_model.yaml)

</details>



## Introduction

The Dataset Configuration in RecBole defines how recommendation data is loaded, processed, and structured before being used by recommendation models. This page documents all available configuration parameters that control the dataset preprocessing pipeline. For information about dataset classes themselves, see [Dataset Classes](#2.1); for details on how data is loaded during training, see [DataLoaders](#2.2).

Dataset configuration is a critical part of the RecBole framework, as it determines how raw data is interpreted, filtered, preprocessed, and organized for model training and evaluation.

## Configuration Methods

RecBole offers three methods to configure datasets:

1. **YAML Configuration Files**: Define settings in YAML files loaded by the `Config` class
2. **Parameter Dictionaries**: Pass parameters directly as Python dictionaries
3. **Command Line Arguments**: Specify parameters when running experiments

Configuration priority order: Command Line > Parameter Dict > Config Files > Default Values

```mermaid
graph TD
    A["Configuration Sources"] --> B["Command Line Arguments"]
    A --> C["Parameter Dictionary"]
    A --> D["YAML Config Files"]
    A --> E["Default Values"]
    
    B --> F["Config Object"]
    C --> F
    D --> F
    E --> F
    
    F --> G["Dataset Creation"]
    G --> H["Data Processing Pipeline"]
```

Sources: [recbole/properties/dataset/sample.yaml](), [recbole/properties/dataset/ml-100k.yaml](), [docs/source/user_guide/config_settings.rst]()

## Dataset Configuration Parameters

### Atomic File Format

Parameters that define how data files are parsed:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `field_separator` | str | "\t" | Separator between columns in data files |
| `seq_separator` | str | " " | Separator for elements inside sequence features |

Sources: [recbole/properties/dataset/sample.yaml:1-3](), [recbole/properties/dataset/ml-100k.yaml:1-3]()

### Basic Information

Parameters that define basic field names and features:

#### Common Fields

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `USER_ID_FIELD` | str | "user_id" | Field name for user identifiers |
| `ITEM_ID_FIELD` | str | "item_id" | Field name for item identifiers |
| `RATING_FIELD` | str | "rating" | Field name for ratings |
| `TIME_FIELD` | str | "timestamp" | Field name for timestamps |
| `seq_len` | dict | None | Maximum length limits for sequence features |

#### Labels and Negative Sampling

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `LABEL_FIELD` | str | "label" | Field name for generated labels |
| `threshold` | dict | None | Thresholds for generating binary labels |
| `NEG_PREFIX` | str | "neg_" | Prefix for fields in negative samples |

#### Numerical Features

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `numerical_features` | list | [] | Float feature fields to be embedded |

Sources: [recbole/properties/dataset/sample.yaml:5-14](), [recbole/properties/dataset/ml-100k.yaml:5-13](), [recbole/utils/argument_list.py:40-46]()

```mermaid
graph TD
    A["Dataset Fields"] --> B["Identity Fields"]
    A --> C["Feature Fields"]
    A --> D["Generated Fields"]
    
    B --> B1["USER_ID_FIELD (user_id)"]
    B --> B2["ITEM_ID_FIELD (item_id)"]
    
    C --> C1["RATING_FIELD (rating)"]
    C --> C2["TIME_FIELD (timestamp)"]
    C --> C3["numerical_features"]
    
    D --> D1["LABEL_FIELD (label)"]
    D --> D2["NEG_PREFIX + fields"]
```

Sources: [recbole/properties/dataset/sample.yaml](), [recbole/utils/argument_list.py]()

### Selectively Loading

Parameters for controlling which data to load:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `load_col` | dict | {inter: [user_id, item_id]} | Specifies columns to load from each file type |
| `unload_col` | dict | None | Columns NOT to load |
| `unused_col` | dict | None | Columns loaded but unused by models |
| `additional_feat_suffix` | list | None | Additional atomic files to load |

Example `load_col` configuration:
```yaml
load_col:
  inter: [user_id, item_id, rating, timestamp]
  user: [user_id, age, gender]
  item: [item_id, category, title]
```

Sources: [recbole/properties/dataset/sample.yaml:16-22](), [recbole/properties/dataset/ml-100k.yaml:30-34]()

### Filtering

Parameters for filtering data:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `rm_dup_inter` | str | None | How to handle duplicated interactions ("first" or "last") |
| `val_interval` | dict | None | Filter interactions by value ranges |
| `filter_inter_by_user_or_item` | bool | True | Remove interactions with missing users/items |
| `user_inter_num_interval` | str | "[0,inf)" | Filter users by interaction count range |
| `item_inter_num_interval` | str | "[0,inf)" | Filter items by interaction count range |

Sources: [recbole/properties/dataset/sample.yaml:24-29](), [recbole/properties/dataset/ml-100k.yaml:36-41]()

```mermaid
flowchart TD
    A["Raw Dataset"] --> B["Filtering Pipeline"]
    
    B --> C["Duplicate Removal"]
    C --> |"rm_dup_inter"| C1["Keep First/Last"]
    
    B --> D["Value Filtering"]
    D --> |"val_interval"| D1["Filter by Field Values"]
    
    B --> E["Interaction Count Filtering"]
    E --> |"user_inter_num_interval"| E1["Filter Users"]
    E --> |"item_inter_num_interval"| E2["Filter Items"]
    
    B --> F["Missing Data Filtering"]
    F --> |"filter_inter_by_user_or_item"| F1["Remove Invalid Interactions"]
    
    C1 --> G["Filtered Dataset"]
    D1 --> G
    E1 --> G
    E2 --> G
    F1 --> G
```

Sources: [recbole/properties/dataset/sample.yaml](), [recbole/properties/dataset/ml-100k.yaml](), [docs/source/user_guide/config/data_settings.rst:68-90]()

### Preprocessing

Parameters for data preprocessing:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `alias_of_user_id` | list | None | Fields to map to user ID index system |
| `alias_of_item_id` | list | None | Fields to map to item ID index system |
| `alias_of_entity_id` | list | None | Fields to map to entity ID index system |
| `alias_of_relation_id` | list | None | Fields to map to relation ID index system |
| `preload_weight` | dict | None | Preloaded weights for embeddings |
| `normalize_field` | list | None | Specific fields to normalize |
| `normalize_all` | bool | True | Whether to normalize all float fields |
| `discretization` | dict | None | Settings for discretizing float features |

Sources: [recbole/properties/dataset/sample.yaml:31-39](), [recbole/properties/dataset/ml-100k.yaml:43-50]()

### Model-Specific Parameters

#### Sequential Models

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `ITEM_LIST_LENGTH_FIELD` | str | "item_length" | Field name for sequence length |
| `LIST_SUFFIX` | str | "_list" | Suffix for sequence field names |
| `MAX_ITEM_LIST_LENGTH` | int | 50 | Maximum length of sequences |
| `POSITION_FIELD` | str | "position_id" | Field name for position identifiers |

Sources: [recbole/properties/dataset/sample.yaml:41-45](), [recbole/properties/dataset/ml-100k.yaml:15-19]()

#### Knowledge-based Models

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `HEAD_ENTITY_ID_FIELD` | str | "head_id" | Field name for head entity IDs |
| `TAIL_ENTITY_ID_FIELD` | str | "tail_id" | Field name for tail entity IDs |
| `RELATION_ID_FIELD` | str | "relation_id" | Field name for relation IDs |
| `ENTITY_ID_FIELD` | str | "entity_id" | Field name for entity IDs |
| `kg_reverse_r` | bool | False | Whether to reverse relations for bidirectional edges |
| `entity_kg_num_interval` | str | "[0,inf)" | Entity filtering by triple count |
| `relation_kg_num_interval` | str | "[0,inf)" | Relation filtering by triple count |

Sources: [recbole/properties/dataset/sample.yaml:47-54](), [recbole/properties/dataset/ml-100k.yaml:21-28]()

### Benchmark Files

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `benchmark_filename` | list | None | List of pre-split interaction files |

Source: [recbole/properties/dataset/sample.yaml:56]()

## Data Processing Pipeline

The dataset configuration parameters control the entire data processing pipeline from loading raw files to preparing data for model training:

```mermaid
flowchart TD
    A["Raw Data Files"] --> |"field_separator, seq_separator"| B["Parsing"]
    B --> |"load_col, unload_col"| C["Selective Loading"]
    C --> |"USER_ID_FIELD, ITEM_ID_FIELD..."| D["Field Mapping"]
    D --> |"alias_of_user_id, alias_of_item_id"| E["ID Remapping"]
    E --> |"normalize_field, normalize_all"| F["Normalization"]
    F --> |"filter_inter_by_user_or_item"| G["Entity Filtering"]
    G --> |"user_inter_num_interval, item_inter_num_interval"| H["Interaction Filtering"]
    H --> |"rm_dup_inter"| I["Duplicate Removal"]
    I --> |"benchmark_filename"| J1["Train Dataset"]
    I --> |"benchmark_filename"| J2["Validation Dataset"]
    I --> |"benchmark_filename"| J3["Test Dataset"]
```

Sources: [recbole/properties/dataset/sample.yaml](), [recbole/properties/dataset/ml-100k.yaml](), [docs/source/user_guide/config/data_settings.rst]()

## Configuration Examples

### General Recommendation (MovieLens-100K)

```yaml
# Atomic File Format
field_separator: "\t"
seq_separator: " "

# Basic Information
USER_ID_FIELD: user_id
ITEM_ID_FIELD: item_id
RATING_FIELD: rating
TIME_FIELD: timestamp

# Selectively Loading
load_col:
  inter: [user_id, item_id, rating, timestamp]

# Filtering
filter_inter_by_user_or_item: True
user_inter_num_interval: "[5,inf)"
item_inter_num_interval: "[5,inf)"

# Preprocessing
normalize_all: True
```

### Session-based Recommendation

```yaml
# Basic Information
USER_ID_FIELD: session_id
ITEM_ID_FIELD: item_id

# Configuration for sequence handling
LIST_SUFFIX: _list
alias_of_item_id: [item_id_list]
MAX_ITEM_LIST_LENGTH: 50

# Disable negative sampling for session-based recommendation
neg_sampling: None

# Use benchmark files for train/test split
benchmark_filename: [train, test]
```

Source: [run_example/session_based_rec_example.py:57-67]()

## Integration with RecBole Framework

The dataset configuration parameters are used by the `Dataset` class to instantiate and process datasets, which are then passed to `DataLoader` classes for batch creation during model training and evaluation:

```mermaid
graph TD
    A["Config Module"] --> |"Configures"| B["Dataset Creation"]
    
    B --> |"Creates"| C["AtomicFileDataset"]
    C --> |"Processes"| D["Dataset"]
    
    D --> |"Builds"| E1["Train Dataset"]
    D --> |"Builds"| E2["Validation Dataset"]
    D --> |"Builds"| E3["Test Dataset"]
    
    E1 --> |"Creates"| F1["Train DataLoader"]
    E2 --> |"Creates"| F2["Valid DataLoader"]
    E3 --> |"Creates"| F3["Test DataLoader"]
    
    F1 --> |"Feeds"| G["Model Training"]
    F2 --> |"Feeds"| H["Model Validation"]
    F3 --> |"Feeds"| I["Model Testing"]
    
    A --> |"Controls"| J["Preprocessing"]
    A --> |"Controls"| K["Filtering"]
    A --> |"Controls"| L["Splitting"]
    
    J --> D
    K --> D
    L --> D
```

Sources: [recbole/properties/dataset/sample.yaml](), [docs/source/user_guide/config/data_settings.rst]()

## Built-in Datasets

RecBole provides a number of pre-processed datasets that can be downloaded automatically using the URL configurations. These datasets are pre-configured with appropriate parameters for their specific formats.

Sample datasets include:
- MovieLens (100K, 1M, 10M, 20M)
- Amazon product reviews (multiple categories)
- Yelp business reviews
- Last.FM music listening data
- And many others

The full list is available in the URL configuration file [recbole/properties/dataset/url.yaml]().

## Conclusion

Proper dataset configuration is essential for effective recommendation model training in RecBole. The configuration parameters control how data is loaded, preprocessed, filtered, and split into training and testing sets. Understanding these parameters allows you to customize the data pipeline to suit specific recommendation tasks.

For more information on related topics, see:
- [Data Module](#2) for an overview of data handling in RecBole
- [Dataset Classes](#2.1) for details on dataset implementation
- [DataLoaders](#2.2) for information on batch generation during training

Sources: [recbole/properties/dataset/sample.yaml](), [recbole/properties/dataset/ml-100k.yaml](), [docs/source/user_guide/config/data_settings.rst](), [recbole/utils/argument_list.py:40-54]()

---

# Page: Model Module

# Model Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/recbole/recbole.model.general_recommender.asymknn.rst](docs/source/recbole/recbole.model.general_recommender.asymknn.rst)
- [docs/source/recbole/recbole.model.general_recommender.rst](docs/source/recbole/recbole.model.general_recommender.rst)
- [docs/source/user_guide/model/general/asymknn.rst](docs/source/user_guide/model/general/asymknn.rst)
- [recbole/data/dataset/customized_dataset.py](recbole/data/dataset/customized_dataset.py)
- [recbole/data/dataset/kg_seq_dataset.py](recbole/data/dataset/kg_seq_dataset.py)
- [recbole/model/abstract_recommender.py](recbole/model/abstract_recommender.py)
- [recbole/model/context_aware_recommender/autoint.py](recbole/model/context_aware_recommender/autoint.py)
- [recbole/model/context_aware_recommender/dcn.py](recbole/model/context_aware_recommender/dcn.py)
- [recbole/model/context_aware_recommender/xdeepfm.py](recbole/model/context_aware_recommender/xdeepfm.py)
- [recbole/model/general_recommender/__init__.py](recbole/model/general_recommender/__init__.py)
- [recbole/model/general_recommender/diffrec.py](recbole/model/general_recommender/diffrec.py)
- [recbole/model/general_recommender/enmf.py](recbole/model/general_recommender/enmf.py)
- [recbole/model/general_recommender/ldiffrec.py](recbole/model/general_recommender/ldiffrec.py)
- [recbole/model/layers.py](recbole/model/layers.py)
- [recbole/model/sequential_recommender/dien.py](recbole/model/sequential_recommender/dien.py)
- [recbole/model/sequential_recommender/din.py](recbole/model/sequential_recommender/din.py)
- [recbole/properties/model/AsymKNN.yaml](recbole/properties/model/AsymKNN.yaml)
- [recbole/properties/model/DIEN.yaml](recbole/properties/model/DIEN.yaml)
- [recbole/properties/model/ENMF.yaml](recbole/properties/model/ENMF.yaml)

</details>



The Model Module is the core component of RecBole that implements various recommendation algorithms. It provides a foundation for developing, training, and evaluating recommendation models through a unified, extensible interface.

## Overview

The Model Module abstracts recommendation algorithms into a hierarchical class structure, allowing for easy extension and comparison. It includes four main categories of recommendation models: General, Sequential, Context-aware, and Knowledge-based recommenders, each designed for specific recommendation scenarios.

```mermaid
classDiagram
    class AbstractRecommender {
        +calculate_loss(interaction)
        +predict(interaction)
        +full_sort_predict(interaction)
    }
    
    AbstractRecommender <|-- GeneralRecommender
    AbstractRecommender <|-- SequentialRecommender
    AbstractRecommender <|-- KnowledgeRecommender
    AbstractRecommender <|-- ContextRecommender
    
    class GeneralRecommender {
        +type: ModelType.GENERAL
        +USER_ID: str
        +ITEM_ID: str
        +n_users: int
        +n_items: int
    }
    
    class SequentialRecommender {
        +type: ModelType.SEQUENTIAL
        +ITEM_SEQ: str
        +ITEM_SEQ_LEN: str
        +gather_indexes(output, gather_index)
        +get_attention_mask(item_seq, bidirectional)
    }
    
    class KnowledgeRecommender {
        +type: ModelType.KNOWLEDGE
        +ENTITY_ID: str
        +RELATION_ID: str
        +n_entities: int
        +n_relations: int
    }
    
    class ContextRecommender {
        +type: ModelType.CONTEXT
        +input_type: InputType.POINTWISE
        +embed_float_fields(float_fields)
        +embed_token_fields(token_fields)
        +embed_token_seq_fields(token_seq_fields)
    }
```

Sources: [recbole/model/abstract_recommender.py:25-88](), [recbole/model/abstract_recommender.py:91-110](), [recbole/model/abstract_recommender.py:146-184](), [recbole/model/abstract_recommender.py:187-212](), [recbole/model/abstract_recommender.py:215-614]()

## Abstract Recommender Classes

The foundation of the Model Module is a set of abstract base classes that define common interfaces and functionality for all recommendation models.

### AbstractRecommender

`AbstractRecommender` is the base class for all recommendation models in RecBole. It provides the fundamental interface that all models must implement:

- `calculate_loss(interaction)`: Calculates the training loss for a batch of data
- `predict(interaction)`: Predicts scores for given user-item pairs
- `full_sort_predict(interaction)`: Predicts scores between users and all candidate items

These methods establish a standardized way to train models and generate recommendations, regardless of the specific algorithm implementation.

Sources: [recbole/model/abstract_recommender.py:25-88]()

### Specialized Abstract Recommenders

Four specialized abstract classes extend `AbstractRecommender`, each tailored for a specific type of recommendation approach:

1. **GeneralRecommender**: For models that focus on general user-item interactions without considering sequence or context.
   
2. **SequentialRecommender**: For models that capture user behavior sequences and temporal patterns.
   
3. **KnowledgeRecommender**: For models that incorporate knowledge graphs and external information.
   
4. **ContextRecommender**: For models that utilize contextual features beyond simple user-item interactions.

Each abstract class provides specific functionality and data handling relevant to its recommendation paradigm.

Sources: [recbole/model/abstract_recommender.py:91-110](), [recbole/model/abstract_recommender.py:146-184](), [recbole/model/abstract_recommender.py:187-212](), [recbole/model/abstract_recommender.py:215-614]()

## Model Types

### General Recommenders

General recommenders focus on modeling user-item interactions without sequential or contextual information. They include classic collaborative filtering methods, matrix factorization approaches, and neural network-based models.

Examples include:
- BPR (Bayesian Personalized Ranking)
- EASE (Embarrassingly Shallow Autoencoders)
- LightGCN (Light Graph Convolutional Network)
- NeuMF (Neural Matrix Factorization)
- DiffRec (Diffusion Recommender Model)

```mermaid
flowchart TD
    GenRec["GeneralRecommender"] --> BPR["BPR"]
    GenRec --> EASE["EASE"]
    GenRec --> LightGCN["LightGCN"]
    GenRec --> NeuMF["NeuMF"]
    GenRec --> DiffRec["DiffRec"]
    GenRec --> LDiffRec["LDiffRec"]
    GenRec --> NGCF["NGCF"]
    GenRec --> ItemKNN["ItemKNN"]
    GenRec --> RecVAE["RecVAE"]
    
    DiffRec --> LDiffRec["LDiffRec"]
    
    subgraph AutoEncoder["AutoEncoder Models"]
        RecVAE
    end
    
    subgraph Graph["Graph-based Models"]
        LightGCN
        NGCF
    end
    
    subgraph Diffusion["Diffusion Models"]
        DiffRec
        LDiffRec
    end
    
    subgraph KNN["KNN Models"]
        ItemKNN
    end
```

Sources: [recbole/model/general_recommender/__init__.py:1-34](), [recbole/model/general_recommender/diffrec.py:83-146](), [recbole/model/general_recommender/ldiffrec.py:200-345]()

### Sequential Recommenders

Sequential recommenders model temporal dynamics and sequential patterns in user behavior. They typically use recurrent neural networks, attention mechanisms, or transformer architectures.

Examples include:
- BERT4Rec (BERT for Sequential Recommendation)
- SASRec (Self-Attention based Sequential Recommendation)
- GRU4Rec (GRU for Sequential Recommendation)
- DIN (Deep Interest Network)
- DIEN (Deep Interest Evolution Network)

Sequential recommenders often employ advanced neural architectures to capture temporal dependencies and evolution of user interests over time.

Sources: [recbole/model/sequential_recommender/din.py:32-172](), [recbole/model/sequential_recommender/dien.py:39-504]()

### Context-aware Recommenders

Context-aware recommenders leverage additional contextual features beyond simple user-item interactions. They often employ feature interaction techniques to model complex relationships between various features.

Examples include:
- FM (Factorization Machines)
- DeepFM (Deep Factorization Machines)
- xDeepFM (eXtreme Deep Factorization Machines)
- AutoInt (Automatic Feature Interaction)
- DCN (Deep & Cross Network)

```mermaid
flowchart TD
    Context["ContextRecommender"] --> FM["FM"]
    Context --> DeepFM["DeepFM"]
    Context --> xDeepFM["xDeepFM"]
    Context --> AutoInt["AutoInt"]
    Context --> DCN["DCN"]
    
    subgraph FeatureInteraction["Feature Interaction Models"]
        FM
        DeepFM
        xDeepFM
        DCN
        AutoInt
    end
```

Sources: [recbole/model/context_aware_recommender/xdeepfm.py:31-205](), [recbole/model/context_aware_recommender/dcn.py:30-136](), [recbole/model/context_aware_recommender/autoint.py:24-120]()

### Knowledge-based Recommenders

Knowledge-based recommenders incorporate knowledge graphs and external information into the recommendation process. They leverage entity and relation embeddings to enhance recommendation quality.

Examples include:
- KGAT (Knowledge Graph Attention Network)
- KGNNLS (Knowledge Graph Neural Network)
- RippleNet (Propagating User Preferences on Knowledge Graph)
- KGCN (Knowledge Graph Convolutional Network)

Sources: [recbole/model/abstract_recommender.py:187-212]()

## Neural Network Layers

The Model Module includes a rich collection of neural network layers specifically designed for recommendation tasks. These layers serve as building blocks for constructing complex recommendation models.

```mermaid
graph TD
    Layers["Neural Network Layers"] --> Basic["Basic Layers"]
    Layers --> Attention["Attention Mechanisms"]
    Layers --> Interaction["Feature Interaction Layers"]
    Layers --> Transformer["Transformer Components"]
    
    Basic --> MLPLayers["MLPLayers"]
    Basic --> FMEmbedding["FMEmbedding"]
    Basic --> FLEmbedding["FLEmbedding"]
    Basic --> BaseFactorizationMachine["BaseFactorizationMachine"]
    
    Attention --> MultiHeadAttention["MultiHeadAttention"]
    Attention --> SequenceAttLayer["SequenceAttLayer"]
    Attention --> VanillaAttention["VanillaAttention"]
    
    Interaction --> BiGNNLayer["BiGNNLayer"]
    Interaction --> AttLayer["AttLayer"]
    
    Transformer --> TransformerLayer["TransformerLayer"]
    Transformer --> TransformerEncoder["TransformerEncoder"]
    Transformer --> FeedForward["FeedForward"]
    Transformer --> LightTransformerLayer["LightTransformerLayer"]
    Transformer --> LightTransformerEncoder["LightTransformerEncoder"]
```

### Basic Layers

- **MLPLayers**: Multi-layer perceptron with configurable activation functions, dropout, and batch normalization.
- **FMEmbedding**: Embedding for token fields in factorization machines.
- **FLEmbedding**: Embedding for float fields in factorization machines.
- **BaseFactorizationMachine**: Calculates factorization machine results over embeddings.

Sources: [recbole/model/layers.py:30-96](), [recbole/model/layers.py:134-157](), [recbole/model/layers.py:160-185](), [recbole/model/layers.py:188-212]()

### Attention Mechanisms

- **MultiHeadAttention**: Multi-head self-attention mechanism for transformer architectures.
- **SequenceAttLayer**: Attention layer specifically designed for sequence data.
- **VanillaAttention**: Simple attention mechanism using linear projections.

Sources: [recbole/model/layers.py:392-476](), [recbole/model/layers.py:294-361](), [recbole/model/layers.py:364-389]()

### Feature Interaction Layers

- **BiGNNLayer**: Bi-interaction graph neural network layer for modeling feature interactions.
- **InterestExtractorNetwork**: Extracts interest states from sequential user behaviors (used in DIEN).
- **InterestEvolvingLayer**: Models the evolution of user interests over time (used in DIEN).

Sources: [recbole/model/layers.py:215-240](), [recbole/model/sequential_recommender/dien.py:197-273](), [recbole/model/sequential_recommender/dien.py:276-390]()

### Transformer Components

- **TransformerLayer**: Transformer encoder layer combining multi-head attention and feed-forward networks.
- **TransformerEncoder**: Stack of transformer layers for sequence modeling.
- **LightTransformerLayer**: Lightweight version of transformer layer with optimizations.
- **LightTransformerEncoder**: Stack of lightweight transformer layers.

Sources: [recbole/model/layers.py:537-576](), [recbole/model/layers.py:579-637](), [recbole/model/layers.py:758-803](), [recbole/model/layers.py:806-866]()

## Implementation Example: DiffRec

To illustrate how models are implemented in RecBole, let's examine the DiffRec model, which uses diffusion processes for recommendation.

```mermaid
flowchart TD
    DiffRec["DiffRec"] --> GenRec["GeneralRecommender"]
    DiffRec --> AutoEncoder["AutoEncoderMixin"]
    
    DiffRec --> MLP["DNN (MLP)"]
    DiffRec --> Diffusion["Diffusion Process"]
    
    Diffusion --> Forward["Forward Diffusion"]
    Diffusion --> Reverse["Reverse Diffusion"]
    
    Forward --> q_sample["q_sample()"]
    Reverse --> p_sample["p_sample()"]
    Reverse --> p_mean_variance["p_mean_variance()"]
    
    subgraph Components
        MLP
        Diffusion
    end
    
    subgraph LDiffRec["LDiffRec (Extension)"]
        DiffRec --> LDiffRec
        LDiffRec --> VAE["Variational Autoencoder"]
        VAE --> Encoder["Encoder"]
        VAE --> Decoder["Decoder"]
    end
```

The DiffRec model:
1. Extends `GeneralRecommender` and `AutoEncoderMixin`
2. Implements diffusion processes (forward and reverse) for recommendation
3. Uses neural networks to model the diffusion process
4. Provides loss calculation and prediction methods

The LDiffRec model extends DiffRec by incorporating latent representations through a variational autoencoder architecture.

Sources: [recbole/model/general_recommender/diffrec.py:83-637](), [recbole/model/general_recommender/ldiffrec.py:200-345]()

## Integration with Other Modules

The Model Module integrates closely with other RecBole modules:

```mermaid
flowchart TD
    ModelModule["Model Module"] --> AbstractRecommender
    
    DataModule["Data Module"] --> ModelModule
    ModelModule --> TrainerModule["Trainer Module"]
    TrainerModule --> EvaluatorModule["Evaluator Module"]
    
    DataModule --> Dataset
    Dataset --> DataLoader
    DataLoader --> Interaction
    
    AbstractRecommender --> calculate_loss
    calculate_loss --> TrainerModule
    
    AbstractRecommender --> predict
    AbstractRecommender --> full_sort_predict
    predict --> EvaluatorModule
    full_sort_predict --> EvaluatorModule
```

- **Data Module**: Provides data (interactions, features) to models through standardized interfaces
- **Trainer Module**: Uses model's `calculate_loss()` method to perform training
- **Evaluator Module**: Uses model's prediction methods to evaluate performance

Sources: [recbole/model/abstract_recommender.py:25-88]()

## Model Extension

To create a new recommendation model in RecBole, you need to:

1. Inherit from the appropriate base class (GeneralRecommender, SequentialRecommender, etc.)
2. Implement required methods (`calculate_loss()`, `predict()`, `full_sort_predict()`)
3. Register your model by importing it in the appropriate `__init__.py` file

The modular design of the Model Module makes it easy to implement new recommendation algorithms while leveraging the existing infrastructure for data handling, training, and evaluation.

Sources: [recbole/model/abstract_recommender.py:25-88]()

---

# Page: General Recommenders

# General Recommenders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/recbole/recbole.model.general_recommender.asymknn.rst](docs/source/recbole/recbole.model.general_recommender.asymknn.rst)
- [docs/source/recbole/recbole.model.general_recommender.rst](docs/source/recbole/recbole.model.general_recommender.rst)
- [docs/source/user_guide/model/general/asymknn.rst](docs/source/user_guide/model/general/asymknn.rst)
- [hyper.test](hyper.test)
- [recbole/model/general_recommender/__init__.py](recbole/model/general_recommender/__init__.py)
- [recbole/model/general_recommender/bpr.py](recbole/model/general_recommender/bpr.py)
- [recbole/model/general_recommender/cdae.py](recbole/model/general_recommender/cdae.py)
- [recbole/model/general_recommender/convncf.py](recbole/model/general_recommender/convncf.py)
- [recbole/model/general_recommender/dgcf.py](recbole/model/general_recommender/dgcf.py)
- [recbole/model/general_recommender/dmf.py](recbole/model/general_recommender/dmf.py)
- [recbole/model/general_recommender/ease.py](recbole/model/general_recommender/ease.py)
- [recbole/model/general_recommender/enmf.py](recbole/model/general_recommender/enmf.py)
- [recbole/model/general_recommender/gcmc.py](recbole/model/general_recommender/gcmc.py)
- [recbole/model/general_recommender/itemknn.py](recbole/model/general_recommender/itemknn.py)
- [recbole/model/general_recommender/lightgcn.py](recbole/model/general_recommender/lightgcn.py)
- [recbole/model/general_recommender/line.py](recbole/model/general_recommender/line.py)
- [recbole/model/general_recommender/macridvae.py](recbole/model/general_recommender/macridvae.py)
- [recbole/model/general_recommender/multidae.py](recbole/model/general_recommender/multidae.py)
- [recbole/model/general_recommender/multivae.py](recbole/model/general_recommender/multivae.py)
- [recbole/model/general_recommender/ngcf.py](recbole/model/general_recommender/ngcf.py)
- [recbole/model/general_recommender/pop.py](recbole/model/general_recommender/pop.py)
- [recbole/model/general_recommender/ract.py](recbole/model/general_recommender/ract.py)
- [recbole/model/general_recommender/recvae.py](recbole/model/general_recommender/recvae.py)
- [recbole/model/general_recommender/spectralcf.py](recbole/model/general_recommender/spectralcf.py)
- [recbole/model/knowledge_aware_recommender/cfkg.py](recbole/model/knowledge_aware_recommender/cfkg.py)
- [recbole/model/knowledge_aware_recommender/cke.py](recbole/model/knowledge_aware_recommender/cke.py)
- [recbole/model/knowledge_aware_recommender/kgat.py](recbole/model/knowledge_aware_recommender/kgat.py)
- [recbole/model/knowledge_aware_recommender/kgcn.py](recbole/model/knowledge_aware_recommender/kgcn.py)
- [recbole/model/knowledge_aware_recommender/kgnnls.py](recbole/model/knowledge_aware_recommender/kgnnls.py)
- [recbole/model/knowledge_aware_recommender/ktup.py](recbole/model/knowledge_aware_recommender/ktup.py)
- [recbole/model/knowledge_aware_recommender/mkr.py](recbole/model/knowledge_aware_recommender/mkr.py)
- [recbole/model/knowledge_aware_recommender/ripplenet.py](recbole/model/knowledge_aware_recommender/ripplenet.py)
- [recbole/model/loss.py](recbole/model/loss.py)
- [recbole/properties/model/AsymKNN.yaml](recbole/properties/model/AsymKNN.yaml)
- [recbole/properties/model/CDAE.yaml](recbole/properties/model/CDAE.yaml)
- [recbole/properties/model/ConvNCF.yaml](recbole/properties/model/ConvNCF.yaml)
- [recbole/properties/model/EASE.yaml](recbole/properties/model/EASE.yaml)
- [recbole/properties/model/ENMF.yaml](recbole/properties/model/ENMF.yaml)
- [recbole/properties/model/ItemKNN.yaml](recbole/properties/model/ItemKNN.yaml)
- [recbole/properties/model/KGCN.yaml](recbole/properties/model/KGCN.yaml)
- [recbole/properties/model/KGNNLS.yaml](recbole/properties/model/KGNNLS.yaml)
- [recbole/properties/model/MacridVAE.yaml](recbole/properties/model/MacridVAE.yaml)
- [recbole/properties/model/MultiDAE.yaml](recbole/properties/model/MultiDAE.yaml)
- [recbole/properties/model/MultiVAE.yaml](recbole/properties/model/MultiVAE.yaml)
- [recbole/properties/model/RaCT.yaml](recbole/properties/model/RaCT.yaml)
- [recbole/properties/model/RecVAE.yaml](recbole/properties/model/RecVAE.yaml)

</details>



## Introduction

General Recommenders are recommendation models that work purely with user-item interaction data, without requiring additional side information such as item content, user profiles, or knowledge graphs. These models form the foundation of modern recommendation systems and rely solely on the collaborative filtering principle - inferring user preferences by analyzing patterns in historical user-item interactions.

This page documents the General Recommenders module in RecBole, which provides a comprehensive collection of classic and state-of-the-art general recommendation algorithms. For context-aware recommenders that utilize contextual information, see [Context-aware Recommenders](#3.3), for sequential recommenders that model temporal dependencies, see [Sequential Recommenders](#3.2), and for knowledge-based recommenders that incorporate external knowledge graphs, see [Knowledge-based Recommenders](#3.4).

Sources: [recbole/model/general_recommender/__init__.py:1-34]()

## Architecture Overview

### Inheritance Structure

General recommenders in RecBole inherit from the `GeneralRecommender` abstract class, which itself extends the `AbstractRecommender` class. This inheritance hierarchy provides a standardized interface for all general recommenders and allows them to share common functionality.

```mermaid
classDiagram
    AbstractRecommender <|-- GeneralRecommender
    GeneralRecommender <|-- MatrixFactorizationModels
    GeneralRecommender <|-- NeuralModels
    GeneralRecommender <|-- GraphBasedModels
    GeneralRecommender <|-- AutoEncoderModels
    GeneralRecommender <|-- NeighborhoodModels
    GeneralRecommender <|-- OtherModels
    
    class AbstractRecommender {
        +calculate_loss()
        +predict()
        +full_sort_predict()
    }
    
    class GeneralRecommender {
        +n_users
        +n_items
        +USER_ID
        +ITEM_ID
    }
    
    class MatrixFactorizationModels {
        BPR
        NeuMF
    }
    
    class NeuralModels {
        DMF
        ConvNCF
        ENMF
    }
    
    class GraphBasedModels {
        LightGCN
        NGCF
        DGCF
        GCMC
        SpectralCF
        NCL
        SGL
    }
    
    class AutoEncoderModels {
        RecVAE
        MultiVAE
        MultiDAE
        MacridVAE
        CDAE
        RaCT
    }
    
    class NeighborhoodModels {
        ItemKNN
        EASE
        AsymKNN
        SLIM
        ADMMSlim
    }
    
    class OtherModels {
        Pop
        Random
        LINE
        DiffRec
        LDiffRec
    }
```

Sources: [recbole/model/general_recommender/__init__.py:1-34]()

### Integration with RecBole Framework

The general recommenders are tightly integrated with other components of the RecBole framework, such as the data module, trainer module, and evaluation module.

```mermaid
flowchart TD
    subgraph "RecBole Framework"
        Config["Configuration System"]
        Data["Data Module"]
        Model["Model Module"]
        Trainer["Trainer Module"]
        Evaluator["Evaluator Module"]
    end
    
    subgraph "General Recommenders"
        GenRec["GeneralRecommender"]
        MF["Matrix Factorization Models"]
        NN["Neural Network Models"]
        Graph["Graph-based Models"]
        AE["Autoencoder Models"]
        KNN["Neighborhood-based Models"]
    end
    
    Config --> Data
    Config --> Model
    Config --> Trainer
    Config --> Evaluator
    
    Data --> Trainer
    Model --> Trainer
    Trainer --> Evaluator
    
    Model --> GenRec
    GenRec --> MF
    GenRec --> NN
    GenRec --> Graph
    GenRec --> AE
    GenRec --> KNN
```

Sources: [recbole/model/general_recommender/__init__.py:1-34]()

## Common Characteristics

General recommenders share several common characteristics in their implementation:

1. **Input Type**: They support different training modes (pointwise or pairwise) depending on the specific model requirements.
   
2. **Core Components**:
   - User and item embeddings
   - Loss functions (e.g., BPR loss, BCE loss)
   - Regularization techniques
   
3. **Key Methods**:
   - `forward()`: Defines the forward pass of the model
   - `calculate_loss()`: Computes the training loss
   - `predict()`: Makes predictions for individual user-item pairs
   - `full_sort_predict()`: Efficiently ranks all items for evaluation

4. **Optimization**: Many models include specific optimizations for handling large-scale recommendation tasks.

Sources: [recbole/model/general_recommender/bpr.py:27-45](), [recbole/model/general_recommender/ease.py:16-67](), [recbole/model/general_recommender/lightgcn.py:32-81]()

## Categories of General Recommenders

The general recommenders in RecBole can be categorized into the following groups:

### Matrix Factorization-based Models

These models factorize the user-item interaction matrix into lower-dimensional user and item embeddings.

- **BPR (Bayesian Personalized Ranking)**: A classic matrix factorization model trained with pairwise ranking loss.
- **NeuMF (Neural Matrix Factorization)**: Combines MF with neural networks for better expressiveness.

Sources: [recbole/model/general_recommender/bpr.py:27-66]()

### Neighborhood-based Models

These models make recommendations based on item or user similarities.

- **ItemKNN**: Recommends items based on their similarity to the user's historical interactions.
- **EASE (Embarrassingly Shallow Autoencoders)**: A linear model that combines the strengths of autoencoders and neighborhood approaches.
- **AsymKNN**: Uses asymmetric cosine similarity for better recommendations.
- **SLIM**: A sparse linear method for item-item recommendations.

Sources: [recbole/model/general_recommender/itemknn.py:167-226](), [recbole/model/general_recommender/ease.py:16-89]()

### Neural Network-based Models

These models leverage neural networks to model complex user-item interactions.

- **DMF (Deep Matrix Factorization)**: Uses deep neural networks to process user and item features.
- **ConvNCF**: Applies convolutional neural networks to model user-item interactions.
- **ENMF (Efficient Neural Matrix Factorization)**: A non-sampling neural model for efficient training.

Sources: [recbole/model/general_recommender/dmf.py:28-237](), [recbole/model/general_recommender/convncf.py:52-150](), [recbole/model/general_recommender/enmf.py:23-140]()

### Graph-based Models

These models represent users and items as nodes in a graph and leverage graph neural networks for recommendations.

- **LightGCN**: A simplified graph convolutional network for recommendation.
- **NGCF (Neural Graph Collaborative Filtering)**: Uses graph neural networks to capture collaborative signals.
- **DGCF (Disentangled Graph Collaborative Filtering)**: Disentangles user intentions in recommendations.
- **GCMC (Graph Convolutional Matrix Completion)**: Applies graph convolutions for matrix completion.

Sources: [recbole/model/general_recommender/lightgcn.py:32-210](), [recbole/model/general_recommender/ngcf.py:35-219](), [recbole/model/general_recommender/dgcf.py:56-397](), [recbole/model/general_recommender/gcmc.py:34-523]()

### Autoencoder-based Models

These models use autoencoders to learn compressed representations of user preferences.

- **RecVAE**: A variational autoencoder for collaborative filtering with regularized encoder.
- **MultiVAE/MultiDAE**: Variational and denoising autoencoders for collaborative filtering.
- **CDAE (Collaborative Denoising Auto-Encoder)**: Incorporates user embeddings into autoencoders.
- **MacridVAE**: Learns disentangled representations for recommendations.
- **RaCT**: Incorporates ranking-critical training in autoencoder frameworks.

Sources: [recbole/model/general_recommender/recvae.py:107-198](), [recbole/model/general_recommender/multivae.py:23-126](), [recbole/model/general_recommender/multidae.py:24-96](), [recbole/model/general_recommender/cdae.py:24-118](), [recbole/model/general_recommender/macridvae.py:31-187](), [recbole/model/general_recommender/ract.py:24-240]()

### Other Models

- **Pop**: A simple baseline that recommends the most popular items.
- **Random**: A baseline that makes random recommendations.
- **LINE (Large-scale Information Network Embedding)**: Embeds a large information network for recommendations.
- **DiffRec/LDiffRec**: Diffusion-based recommendation models.

Sources: [recbole/model/general_recommender/pop.py:26-62](), [recbole/model/general_recommender/line.py:35-194]()

## Detailed Model Descriptions

### Matrix Factorization-based Models

#### BPR (Bayesian Personalized Ranking)

BPR is a classic matrix factorization model that optimizes for ranking by using a pairwise loss function. It learns user and item embeddings such that positive user-item interactions have higher scores than negative ones.

```mermaid
flowchart LR
    User["User Embedding"] --> Dot["Dot Product"]
    Item["Item Embedding"] --> Dot
    Dot --> Score["Prediction Score"]
    
    PosItem["Positive Item"] --> PosScore["Positive Score"]
    NegItem["Negative Item"] --> NegScore["Negative Score"]
    User --> PosScore
    User --> NegScore
    
    PosScore --> BPRLoss["BPR Loss"]
    NegScore --> BPRLoss
```

Key components:
- User embeddings
- Item embeddings 
- BPR loss function

Sources: [recbole/model/general_recommender/bpr.py:27-66](), [recbole/model/loss.py:21-47]()

### Graph-based Models

#### LightGCN

LightGCN is a simplified graph convolutional network model that removes feature transformations and nonlinear activations from traditional GCNs. It performs neighborhood aggregation through a light-weight message passing mechanism.

```mermaid
flowchart TD
    UserEmb["User Embeddings"] --> EgoEmb["Ego Embeddings"]
    ItemEmb["Item Embeddings"] --> EgoEmb
    
    EgoEmb --> L1["Layer 1: Message Passing"]
    L1 --> L2["Layer 2: Message Passing"]
    L2 --> L3["Layer 3: Message Passing"]
    
    L1 --> Combine["Layer Combination"]
    L2 --> Combine
    L3 --> Combine
    EgoEmb --> Combine
    
    Combine --> UserFinal["Final User Embeddings"]
    Combine --> ItemFinal["Final Item Embeddings"]
    
    UserFinal --> Prediction["Prediction Score"]
    ItemFinal --> Prediction
```

Key features:
- Linear propagation without feature transformation
- Layer combination for final embeddings
- Neighborhood-based aggregation

Sources: [recbole/model/general_recommender/lightgcn.py:32-210]()

#### NGCF (Neural Graph Collaborative Filtering)

NGCF incorporates graph neural networks to model higher-order connectivity in user-item interactions. It explicitly encodes collaborative filtering signals by performing message passing on the user-item graph.

Key components:
- User and item embedding initialization
- Bipartite graph construction
- Message-passing layers with nonlinear transformations
- Layer aggregation

Sources: [recbole/model/general_recommender/ngcf.py:35-219]()

### Autoencoder-based Models

#### RecVAE

RecVAE is a variational autoencoder-based model for collaborative filtering. It introduces composite prior distribution and regularized encoder to improve the standard VAE for recommendation.

```mermaid
flowchart TD
    Input["User Interaction Vector"] --> Encoder["Encoder Network"]
    Encoder --> MuLogvar["μ, logσ²"]
    MuLogvar --> Sample["Sample Latent Vector z"]
    Sample --> Decoder["Decoder Network"]
    Decoder --> Output["Reconstructed Vector"]
    
    MuLogvar --> KLLoss["KL Divergence Loss"]
    Output --> RecLoss["Reconstruction Loss"]
    
    KLLoss --> TotalLoss["Total Loss"]
    RecLoss --> TotalLoss
```

Key characteristics:
- Composite prior distribution
- Regularized encoder
- Weighted KL divergence

Sources: [recbole/model/general_recommender/recvae.py:107-198](), [recbole/properties/model/RecVAE.yaml:1-9]()

#### MultiVAE/MultiDAE

MultiVAE and MultiDAE are variational and denoising autoencoder models for collaborative filtering. They learn latent representations of user preferences from implicit feedback data.

- **MultiVAE**: Adds variational inference to learn distributions over user preferences
- **MultiDAE**: Uses a simpler denoising autoencoder architecture

Sources: [recbole/model/general_recommender/multivae.py:23-126](), [recbole/model/general_recommender/multidae.py:24-96](), [recbole/properties/model/MultiVAE.yaml:1-6]()

### Neighborhood-based Models

#### EASE (Embarrassingly Shallow Autoencoders)

EASE is a linear model that provides a closed-form solution for item-based collaborative filtering. Despite its simplicity, it achieves competitive performance.

Key features:
- Closed-form solution (no iterative training)
- Item-item similarity matrix computation
- L2 regularization for generalization

Sources: [recbole/model/general_recommender/ease.py:16-89](), [recbole/properties/model/EASE.yaml:1]()

#### ItemKNN

ItemKNN is a classic neighborhood-based model that recommends items similar to those a user has interacted with in the past.

```mermaid
flowchart TD
    InteractionMatrix["Interaction Matrix"] --> ItemSimilarity["Item Similarity Computation"]
    ItemSimilarity --> NormalizeSimilarity["Normalize Similarity Matrix"]
    
    UserHistory["User Interaction History"] --> ScoreComputation["Score Computation"]
    NormalizeSimilarity --> ScoreComputation
    
    ScoreComputation --> Recommendation["Top-N Recommendations"]
```

Key components:
- Item similarity computation
- Neighbor selection (top-K)
- Score aggregation

Sources: [recbole/model/general_recommender/itemknn.py:167-226](), [recbole/properties/model/ItemKNN.yaml:1-3]()

### Neural Network-based Models

#### ConvNCF

ConvNCF combines matrix factorization with convolutional neural networks. It models user-item interactions using an outer product operation and applies CNNs to capture complex patterns.

Key features:
- User and item embedding layers
- Outer product for interaction map generation
- CNN layers for pattern extraction

Sources: [recbole/model/general_recommender/convncf.py:52-150](), [recbole/properties/model/ConvNCF.yaml:1-8]()

#### ENMF (Efficient Neural Matrix Factorization)

ENMF is a non-sampling neural recommendation model designed for efficient training. It avoids the need for negative sampling by optimizing a full-data objective.

Key components:
- User and item embeddings
- Non-sampling optimization
- Efficient matrix operations

Sources: [recbole/model/general_recommender/enmf.py:23-140](), [recbole/properties/model/ENMF.yaml:1-4]()

## Implementation Details

### Input Types

General recommenders in RecBole support different input types:

- **POINTWISE**: Models that work with individual user-item interactions (e.g., EASE, Pop)
- **PAIRWISE**: Models that compare positive and negative user-item pairs (e.g., BPR, LightGCN)

```python
class ItemKNN(GeneralRecommender):
    input_type = InputType.POINTWISE
    # ...

class BPR(GeneralRecommender):
    input_type = InputType.PAIRWISE
    # ...
```

Sources: [recbole/model/general_recommender/itemknn.py:172](), [recbole/model/general_recommender/bpr.py:30]()

### Model Type Classification

Some models are further classified by their algorithmic nature:

- **TRADITIONAL**: Models that don't use neural networks (e.g., ItemKNN, EASE, Pop)
- **NEURAL**: Models based on neural networks (most other models)

```python
class EASE(GeneralRecommender):
    input_type = InputType.POINTWISE
    type = ModelType.TRADITIONAL
    # ...
```

Sources: [recbole/model/general_recommender/ease.py:22-23](), [recbole/model/general_recommender/itemknn.py:172-173]()

### Common Loss Functions

RecBole provides several loss functions commonly used by general recommenders:

- **BPRLoss**: For pairwise ranking optimization
- **BCEWithLogitsLoss**: For binary classification tasks
- **MSELoss**: For regression tasks
- **EmbLoss**: For embedding regularization

```python
class BPRLoss(nn.Module):
    def __init__(self, gamma=1e-10):
        super(BPRLoss, self).__init__()
        self.gamma = gamma

    def forward(self, pos_score, neg_score):
        loss = -torch.log(self.gamma + torch.sigmoid(pos_score - neg_score)).mean()
        return loss
```

Sources: [recbole/model/loss.py:21-47](), [recbole/model/loss.py:66-88]()

## Conclusion

General Recommenders in RecBole provide a diverse range of recommendation algorithms that rely solely on user-item interaction data. From classic neighborhood-based methods to advanced graph neural networks and autoencoders, these models cover the spectrum of collaborative filtering approaches.

By implementing these models within a unified framework, RecBole enables easy experimentation, comparison, and extension of recommendation algorithms. Researchers and practitioners can leverage this comprehensive collection to develop and evaluate recommendation systems for various application domains.

Sources: [recbole/model/general_recommender/__init__.py:1-34](), [docs/source/recbole/recbole.model.general_recommender.rst:1-40]()

---

# Page: Sequential Recommenders

# Sequential Recommenders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [asset/time_test_result/Context-aware_recommendation.md](asset/time_test_result/Context-aware_recommendation.md)
- [asset/time_test_result/General_recommendation.md](asset/time_test_result/General_recommendation.md)
- [asset/time_test_result/Knowledge-based_recommendation.md](asset/time_test_result/Knowledge-based_recommendation.md)
- [asset/time_test_result/Sequential_recommendation.md](asset/time_test_result/Sequential_recommendation.md)
- [docs/source/asset/lightsans.png](docs/source/asset/lightsans.png)
- [docs/source/user_guide/model/sequential/lightsans.rst](docs/source/user_guide/model/sequential/lightsans.rst)
- [recbole/data/transform.py](recbole/data/transform.py)
- [recbole/model/sequential_recommender/bert4rec.py](recbole/model/sequential_recommender/bert4rec.py)
- [recbole/model/sequential_recommender/caser.py](recbole/model/sequential_recommender/caser.py)
- [recbole/model/sequential_recommender/fdsa.py](recbole/model/sequential_recommender/fdsa.py)
- [recbole/model/sequential_recommender/gcsan.py](recbole/model/sequential_recommender/gcsan.py)
- [recbole/model/sequential_recommender/gru4recf.py](recbole/model/sequential_recommender/gru4recf.py)
- [recbole/model/sequential_recommender/lightsans.py](recbole/model/sequential_recommender/lightsans.py)
- [recbole/model/sequential_recommender/nextitnet.py](recbole/model/sequential_recommender/nextitnet.py)
- [recbole/model/sequential_recommender/s3rec.py](recbole/model/sequential_recommender/s3rec.py)
- [recbole/model/sequential_recommender/sasrec.py](recbole/model/sequential_recommender/sasrec.py)
- [recbole/model/sequential_recommender/sasrecf.py](recbole/model/sequential_recommender/sasrecf.py)
- [recbole/properties/model/BERT4Rec.yaml](recbole/properties/model/BERT4Rec.yaml)
- [recbole/properties/model/LightSANs.yaml](recbole/properties/model/LightSANs.yaml)
- [tests/data/reorder_dataset/reorder_dataset.inter](tests/data/reorder_dataset/reorder_dataset.inter)
- [tests/data/test_transform.py](tests/data/test_transform.py)

</details>



## Purpose and Scope

This document provides detailed information about the Sequential Recommender models available in RecBole. Sequential recommenders capture temporal dynamics and patterns in user-item interactions by modeling the sequence of user behaviors. Unlike traditional recommender systems that treat interactions as independent instances, sequential recommenders consider the order of interactions, making them particularly effective for next-item prediction tasks.

For information on non-sequential recommendation approaches, see [General Recommenders](#3.1), [Context-aware Recommenders](#3.3), or [Knowledge-based Recommenders](#3.4).

## Overview of Sequential Recommendation

Sequential recommendation focuses on modeling user behavior sequences to predict the next item a user might be interested in. These models leverage the temporal dependencies between user interactions with items.

```mermaid
flowchart TD
    A["User Item Sequence"] --> B["Sequential Model"]
    B --> C["Next Item Prediction"]
    
    subgraph "Core Components"
        D["Sequence Embedding"] --> E["Sequence Encoder"]
        E --> F["Prediction Layer"]
    end
    
    B --- D
```

Sources: `recbole/model/sequential_recommender/bert4rec.py`, `recbole/model/sequential_recommender/sasrec.py`

## Architecture

Sequential recommender models in RecBole follow a common architecture but differ in how they encode item sequences.

```mermaid
classDiagram
    class SequentialRecommender {
        +ITEM_SEQ
        +ITEM_SEQ_LEN
        +POS_ITEM_ID
        +NEG_ITEM_ID
        +forward()
        +calculate_loss()
        +predict()
        +full_sort_predict()
    }
    
    class BERT4Rec {
        +Transformer Encoder
        +Masked Item Prediction
    }
    
    class SASRec {
        +Self-Attention
        +Position Embedding
    }
    
    class GRU4Rec {
        +GRU Layer
        +Last Hidden State
    }
    
    class GCSAN {
        +Graph Neural Network
        +Self-Attention
    }
    
    class NextItNet {
        +Dilated Convolution
        +Residual Blocks
    }
    
    SequentialRecommender <|-- BERT4Rec
    SequentialRecommender <|-- SASRec
    SequentialRecommender <|-- GRU4Rec
    SequentialRecommender <|-- GCSAN
    SequentialRecommender <|-- NextItNet
```

Sources: `recbole/model/sequential_recommender/bert4rec.py`, `recbole/model/sequential_recommender/sasrec.py`, `recbole/model/sequential_recommender/gcsan.py`, `recbole/model/sequential_recommender/nextitnet.py`

### Common Components

All sequential recommenders in RecBole share the following key components:

1. **Item Embedding Layer**: Converts item IDs into dense vector representations
2. **Sequence Encoder**: Processes the sequence of item embeddings (varies by model)
3. **Prediction Layer**: Generates next-item predictions from the encoded sequence

The key differences between models lie in their sequence encoding mechanisms and training objectives.

### Data Flow

```mermaid
sequenceDiagram
    participant Input as "Item Sequence"
    participant Embedding as "Item Embedding Layer"
    participant Encoder as "Sequence Encoder"
    participant Output as "Prediction Layer"
    
    Input ->> Embedding: Item IDs
    Embedding ->> Encoder: Item Embeddings
    Encoder ->> Output: Encoded Sequence
    Output ->> Output: Calculate Scores
    
    Note over Encoder: Varies by model<br>(Transformer, GRU, CNN, etc.)
```

Sources: `recbole/model/sequential_recommender/bert4rec.py`, `recbole/model/sequential_recommender/sasrec.py`

## Model Categories

### Transformer-based Models

Transformer-based models leverage self-attention mechanisms to capture dependencies between items in the sequence regardless of their distance.

#### BERT4Rec

BERT4Rec adapts the BERT architecture for sequential recommendation by training with a masked item prediction objective. It uses a bidirectional Transformer encoder to learn representations from item sequences.

```python
# Key components of BERT4Rec
- Bidirectional Transformer Encoder
- Masked Item Prediction
- Item and Position Embeddings
```

During training, BERT4Rec randomly masks items in the sequence and learns to predict the masked items based on the surrounding context. During inference, it places a mask token at the end of the sequence to predict the next item.

Sources: `recbole/model/sequential_recommender/bert4rec.py`

#### SASRec

SASRec (Self-Attentive Sequential Recommendation) uses a unidirectional Transformer encoder to model item sequences, focusing on learning from previous items to predict the next one.

```python
# Key components of SASRec
- Unidirectional Self-Attention
- Position Embeddings
- Layer Normalization
```

Unlike BERT4Rec, SASRec only allows items to attend to previous positions in the sequence, which aligns with the sequential nature of the recommendation task.

Sources: `recbole/model/sequential_recommender/sasrec.py`

#### LightSANs

LightSANs improves upon standard self-attention networks by using low-rank decomposition to reduce computational complexity and improve performance. It projects user's historical items into a small constant number of latent interests.

```python
# Key components of LightSANs
- Low-Rank Decomposed Self-Attention
- Item-to-Interest Aggregation
- Decoupled Position Encoding
```

The model scales linearly with sequence length (instead of quadratically as in standard self-attention), making it more efficient for longer sequences.

Sources: `recbole/model/sequential_recommender/lightsans.py`, `docs/source/user_guide/model/sequential/lightsans.rst`

### RNN-based Models

RNN-based models use recurrent neural networks to capture sequential patterns in user behavior.

#### GRU4Rec

GRU4Rec uses Gated Recurrent Units (GRU) to model user behavior sequences. It processes the sequence step by step, updating its hidden state at each time step.

```python
# Key components of GRU4Rec
- GRU Layer
- Last Hidden State for Prediction
```

#### GRU4RecF

GRU4RecF extends GRU4Rec by incorporating item features. It uses two parallel GRU networks to encode items and their features separately, then combines the outputs.

```python
# Key components of GRU4RecF
- Parallel GRU Networks (items and features)
- Feature Embedding Layer
- Concatenation of Item and Feature Outputs
```

This architecture improves recommendation by leveraging additional item metadata.

Sources: `recbole/model/sequential_recommender/gru4recf.py`

### CNN-based Models

CNN-based models use convolutional neural networks to extract local patterns from item sequences.

#### NextItNet

NextItNet uses dilated causal convolutions to model sequential data. The dilated convolutions allow the model to capture dependencies between items at various distances.

```python
# Key components of NextItNet
- Dilated Causal Convolutions
- Residual Blocks
- Skip Connections
```

The residual block structure helps with training deeper networks, and the dilated convolutions efficiently increase the receptive field.

Sources: `recbole/model/sequential_recommender/nextitnet.py`

#### Caser

Caser (Convolutional Sequence Embedding Recommendation) uses horizontal and vertical convolutional filters to capture sequential patterns at different scales.

```python
# Key components of Caser
- Horizontal Convolutional Filters
- Vertical Convolutional Filters
- Max Pooling
```

Horizontal convolutions capture the union-level sequential patterns, while vertical convolutions capture the point-level sequential patterns.

Sources: `recbole/model/sequential_recommender/caser.py`

### Graph-based Models

Graph-based models represent item sequences as graphs and use graph neural networks to learn representations.

#### GCSAN

GCSAN (Graph Contextualized Self-Attention Network) combines graph neural networks and self-attention mechanisms to model item sequences. It first constructs a graph from the session sequence and then applies graph neural networks followed by self-attention.

```python
# Key components of GCSAN
- Session Graph Construction
- Gated Graph Neural Network
- Self-Attention Mechanism
- Weighted Combination
```

This approach captures both the graph structure of item transitions and the contextual relationships between items.

Sources: `recbole/model/sequential_recommender/gcsan.py`

### Self-supervised Models

Self-supervised models use auxiliary tasks to learn better representations without requiring additional labels.

#### S3Rec

S3Rec (Self-Supervised Learning for Sequential Recommendation) incorporates four self-supervised learning tasks to improve the quality of item representations:

```python
# Key components and self-supervised tasks in S3Rec
- Masked Item Prediction (MIP)
- Masked Attribute Prediction (MAP)
- Segment Prediction (SP)
- Associated Attribute Prediction (AAP)
```

It first pre-trains the model using these self-supervised tasks and then fine-tunes it for the recommendation task.

Sources: `recbole/model/sequential_recommender/s3rec.py`

## Data Transformations

RecBole provides several data transformation methods specifically designed for sequential recommendation:

### MaskItemSequence

This transformation is used by models like BERT4Rec that employ masked language modeling techniques. It randomly masks items in the sequence during training, replacing them with a special mask token.

```python
# Main functions of MaskItemSequence
- Random masking of items in the sequence
- Generation of positive and negative samples
- Tracking of mask positions for loss calculation
```

Sources: `recbole/data/transform.py:44-192`

### InverseItemSequence

This transformation inverts the order of items in a sequence, converting:
```
[1,2,3,0,0,0,0] --> [0,0,0,0,1,2,3]
```

It's useful for models that want to focus more on recent items while still maintaining the sequential information.

Sources: `recbole/data/transform.py:195-222`

### CropItemSequence

This transformation randomly crops a continuous portion of the sequence for data augmentation:

```python
# Main functionality of CropItemSequence
- Randomly select a continuous subset of the sequence
- Maintain sequence length information
```

Sources: `recbole/data/transform.py:225-264`

### ReorderItemSequence

This transformation randomly shuffles a portion of the sequence to create more diverse training samples:

```python
# Main functionality of ReorderItemSequence
- Randomly select a portion of the sequence
- Shuffle the selected portion
```

Sources: `recbole/data/transform.py:267-301`

## Model Performance Comparison

Below is a comparison of training time and GPU memory usage for various sequential recommendation models on the ML-1M dataset:

| Model       | Training Time (sec/epoch) | Evaluation Time (sec/epoch) | Training GPU Memory (GB) |
|-------------|---------------------------|----------------------------|-----------------------|
| BERT4Rec    | 77.75                     | 1.35                       | 4.81                  |
| SASRec      | 69.37                     | 0.57                       | 4.01                  |
| GRU4Rec     | 18.43                     | 0.42                       | 1.31                  |
| GCSAN       | 693.87                    | 5.72                       | 4.66                  |
| NextItNet   | 819.55                    | 3.43                       | 3.41                  |
| Caser       | 569.90                    | 0.46                       | 0.34                  |
| LightSANs   | 76.18                     | 0.57                       | 3.73                  |
| S3Rec       | 27.98                     | 0.33                       | 4.01                  |

There's a clear trade-off between model complexity and efficiency. RNN-based models like GRU4Rec are generally faster but may not achieve the same performance as more complex models like Transformer-based ones. Graph-based models (GCSAN) and CNN-based models (NextItNet, Caser) tend to be computationally more expensive.

Sources: `asset/time_test_result/Sequential_recommendation.md`

## Feature-Enhanced Sequential Models

RecBole also provides feature-enhanced variants of sequential models that can incorporate item features alongside sequence information:

### SASRecF

SASRecF extends SASRec to incorporate item features. It concatenates item representations and item attribute representations as the input to the model.

```python
# Key components of SASRecF
- Item Embedding
- Feature Embedding
- Concatenation Layer
- Transformer Encoder
```

Sources: `recbole/model/sequential_recommender/sasrecf.py`

### FDSA

FDSA (Feature-level Deeper Self-Attention Network) uses two different Transformer encoders to encode items and features respectively and concatenates the outputs.

```python
# Key components of FDSA
- Item Transformer Encoder
- Feature Transformer Encoder
- Feature Attention Layer
- Output Concatenation
```

This dual-Transformer architecture allows the model to learn separate representations for items and features.

Sources: `recbole/model/sequential_recommender/fdsa.py`

## Integration with RecBole Framework

Sequential recommenders integrate with the broader RecBole framework through the `SequentialRecommender` abstract class. This class provides common functionality for handling sequential data and defines the interface that all sequential models must implement.

```mermaid
flowchart TD
    A["RecBole Framework"] --> B["Data Module"]
    A --> C["Model Module"]
    A --> D["Trainer Module"]
    A --> E["Evaluator Module"]
    
    B --> F["Dataset"]
    F --> G["DataLoader"]
    
    C --> H["AbstractRecommender"]
    H --> I["SequentialRecommender"]
    I --> J["BERT4Rec, SASRec, GRU4Rec, etc."]
    
    G --> D
    J --> D
    D --> E
```

Sources: All sequential model files, system architecture diagram

## Conclusion

RecBole provides a rich collection of sequential recommender models, ranging from RNN-based and CNN-based approaches to advanced Transformer-based and graph-based methods. The framework supports various data transformation techniques specific to sequential recommendation and allows for incorporating item features to enhance model performance.

When choosing a sequential recommender, consider the trade-offs between model complexity, computational efficiency, and performance requirements for your specific use case.

---

# Page: Context-aware Recommenders

# Context-aware Recommenders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recbole/model/context_aware_recommender/afm.py](recbole/model/context_aware_recommender/afm.py)
- [recbole/model/context_aware_recommender/deepfm.py](recbole/model/context_aware_recommender/deepfm.py)
- [recbole/model/context_aware_recommender/dssm.py](recbole/model/context_aware_recommender/dssm.py)
- [recbole/model/context_aware_recommender/ffm.py](recbole/model/context_aware_recommender/ffm.py)
- [recbole/model/context_aware_recommender/fm.py](recbole/model/context_aware_recommender/fm.py)
- [recbole/model/context_aware_recommender/fnn.py](recbole/model/context_aware_recommender/fnn.py)
- [recbole/model/context_aware_recommender/fwfm.py](recbole/model/context_aware_recommender/fwfm.py)
- [recbole/model/context_aware_recommender/lr.py](recbole/model/context_aware_recommender/lr.py)
- [recbole/model/context_aware_recommender/nfm.py](recbole/model/context_aware_recommender/nfm.py)
- [recbole/model/context_aware_recommender/pnn.py](recbole/model/context_aware_recommender/pnn.py)
- [recbole/model/context_aware_recommender/widedeep.py](recbole/model/context_aware_recommender/widedeep.py)

</details>



## Purpose and Scope

This page documents the context-aware recommender models implemented in RecBole. Context-aware recommenders utilize contextual information beyond just user-item interactions (such as user demographics, item attributes, session information, and environmental factors) to improve recommendation quality. Unlike traditional collaborative filtering or content-based recommenders, these models can leverage rich feature interactions to predict user preferences more accurately.

For information on other recommender types in RecBole, see [General Recommenders](#3.1), [Sequential Recommenders](#3.2), and [Knowledge-based Recommenders](#3.4).

## Architecture Overview

Context-aware recommenders in RecBole share a common architecture pattern through inheriting from the `ContextRecommender` abstract class. These models process various types of feature fields and model the interactions between them.

```mermaid
classDiagram
    AbstractRecommender <|-- ContextRecommender
    ContextRecommender <|-- FM
    ContextRecommender <|-- DeepFM
    ContextRecommender <|-- NFM
    ContextRecommender <|-- FFM
    ContextRecommender <|-- FwFM
    ContextRecommender <|-- AFM
    ContextRecommender <|-- PNN
    ContextRecommender <|-- FNN
    ContextRecommender <|-- DSSM
    ContextRecommender <|-- WideDeep
    ContextRecommender <|-- LR

    class ContextRecommender {
        +concat_embed_input_fields()
        +double_tower_embed_input_fields()
        +first_order_linear()
        +calculate_loss()
        +predict()
    }

    class FM {
        +forward()
        +BaseFactorizationMachine
    }

    class DeepFM {
        +forward()
        +BaseFactorizationMachine
        +MLPLayers
    }

    class FFM {
        +forward()
        +FieldAwareFactorizationMachine
    }

    class FwFM {
        +forward()
        +fwfm_layer()
    }
```

Sources: [recbole/model/context_aware_recommender/fm.py](), [recbole/model/context_aware_recommender/deepfm.py](), [recbole/model/context_aware_recommender/ffm.py](), [recbole/model/context_aware_recommender/fwfm.py]()

## Data Processing in Context-aware Models

Context-aware recommenders process multiple types of feature fields:
- Token fields: Categorical features represented as IDs
- Float fields: Numerical features
- Token sequence fields: Sequential categorical features
- Float sequence fields: Sequential numerical features

The model embeds these features and processes them differently based on their types:

```mermaid
flowchart TD
    A["Input Features"] --> B["Feature Embedding"]
    B --> C1["Token Field Embeddings"]
    B --> C2["Float Field Embeddings"]
    B --> C3["Token Sequence Embeddings"]
    B --> C4["Float Sequence Embeddings"]
    C1 --> D["Feature Interaction Layer"]
    C2 --> D
    C3 --> D
    C4 --> D
    D --> E["Model-specific Processing"]
    E --> F["Prediction Layer"]
    F --> G["Final Score"]
```

Sources: [recbole/model/context_aware_recommender/ffm.py:111-143](), [recbole/model/context_aware_recommender/fwfm.py:77-97]()

## Core Models

### Factorization Machines (FM)

FM is a fundamental context-aware model that captures pairwise feature interactions using factorized parameters.

**Key Characteristics:**
- First-order linear terms and second-order factorized interaction terms
- Captures pairwise feature interactions efficiently
- Uses a factorization machine layer to model feature interactions

**Implementation Details:**
```
y = w_0 + ∑w_i x_i + ∑∑<v_i, v_j> x_i x_j
```
where `v_i` and `v_j` are factorized parameters for features `i` and `j`.

Sources: [recbole/model/context_aware_recommender/fm.py:26-58]()

### Field-aware Factorization Machines (FFM)

FFM extends FM by using field-aware factorization, where each feature has multiple embedding vectors depending on the field it interacts with.

**Key Characteristics:**
- Each feature has different embedding vectors for each field it interacts with
- Models field-aware feature interactions
- More expressive but requires more parameters than FM

**Mathematical Formulation:**
```
y = w_0 + ∑w_i x_i + ∑∑<v_(i,F(j)), v_(j,F(i))> x_i x_j
```
where `v_(i,F(j))` is the embedding of feature `i` when interacting with field `F(j)`.

Sources: [recbole/model/context_aware_recommender/ffm.py:30-161](), [recbole/model/context_aware_recommender/ffm.py:164-424]()

### Deep Factorization Machines (DeepFM)

DeepFM combines FM and deep neural networks to capture both low and high-order feature interactions.

**Architecture:**
```mermaid
flowchart TD
    A["Input Features"] --> B["Embedding Layer"]
    B --> C["FM Component"]
    B --> D["Deep Component"]
    C --> E["FM Output"]
    D --> F["MLP Layers"]
    F --> G["Deep Output"]
    E --> H["Output Layer"]
    G --> H
    H --> I["Prediction"]
```

**Key Characteristics:**
- Combines wide (FM) and deep (neural network) components
- Shares feature embeddings between components
- Captures both low and high-order feature interactions

Sources: [recbole/model/context_aware_recommender/deepfm.py:26-81]()

### Field-weighted Factorization Machines (FwFM)

FwFM enhances FM by introducing a field pair weight matrix to model different interaction strengths between different field pairs.

**Key Characteristics:**
- Maintains a field pair weight matrix to model different interaction strengths
- More memory-efficient than FFM while still capturing field-aware interactions
- Mathematical formulation:
  ```
  y = w_0 + ∑w_i x_i + ∑∑<v_i, v_j>r_(F(i),F(j)) x_i x_j
  ```
  where `r_(F(i),F(j))` is a learnable weight for the interaction between fields `F(i)` and `F(j)`.

Sources: [recbole/model/context_aware_recommender/fwfm.py:22-144]()

### Neural Factorization Machines (NFM)

NFM extends FM by replacing the inner product with a neural network to model high-order feature interactions.

**Key Characteristics:**
- Combines FM's linear part with neural networks
- Uses a Bi-Interaction Layer to pool feature embeddings
- Applies batch normalization to improve training stability
- Processes feature interactions through MLP layers

Sources: [recbole/model/context_aware_recommender/nfm.py:21-71]()

## Advanced Models

### Attentional Factorization Machines (AFM)

AFM extends FM by introducing an attention mechanism to learn the importance of different feature interactions.

**Key Characteristics:**
- Uses attention networks to learn weights of feature interactions
- Can distinguish the importance of different feature combinations
- Includes L2 regularization to prevent overfitting

Sources: [recbole/model/context_aware_recommender/afm.py:23-119]()

### Product-based Neural Networks (PNN)

PNN introduces product layers to capture feature interactions before feeding them into deep neural networks.

**Key Characteristics:**
- Supports both inner product and outer product operations
- Combines linear signals with product-based interaction signals
- Processes the combined features through MLP layers
- Uses inner or outer product to model pairwise feature interactions

Sources: [recbole/model/context_aware_recommender/pnn.py:27-217]()

### Wide & Deep Learning (WideDeep)

WideDeep combines wide linear models with deep neural networks to capture both memorization and generalization.

**Key Characteristics:**
- Wide component: Linear model for memorization
- Deep component: Neural network for generalization
- Jointly trained end-to-end
- Combines the benefits of linear models and deep learning

Sources: [recbole/model/context_aware_recommender/widedeep.py:21-77]()

### Factorization-machine supported Neural Networks (FNN)

FNN is a feed-forward neural network that uses FM as the bottom layer for initialization.

**Key Characteristics:**
- Uses factorization machines for pre-training feature embeddings
- Applies MLP layers on top of the concatenated embeddings
- Designed for categorical feature learning
- Uses dropout for regularization

Sources: [recbole/model/context_aware_recommender/fnn.py:21-82]()

### Deep Structured Semantic Model (DSSM)

DSSM uses dual networks to project users and items into a shared semantic space where similarity can be computed.

**Key Characteristics:**
- Two-tower architecture with separate networks for users and items
- Uses cosine similarity to compute the relevance between user and item
- Projects user and item features into a common low-dimensional space
- Optimized for matching semantically related entities

```mermaid
flowchart TD
    A1["User Features"] --> B1["User Embedding"]
    A2["Item Features"] --> B2["Item Embedding"]
    B1 --> C1["User MLP"]
    B2 --> C2["Item MLP"]
    C1 --> D1["User Vector"]
    C2 --> D2["Item Vector"]
    D1 --> E["Cosine Similarity"]
    D2 --> E
    E --> F["Score"]
```

Sources: [recbole/model/context_aware_recommender/dssm.py:22-111]()

## Simple Models

### Logistic Regression (LR)

LR is a simple but effective baseline model that uses a linear combination of features.

**Key Characteristics:**
- Linear model with sigmoid activation
- Only captures first-order feature effects
- Serves as a baseline for comparing more complex models
- Mathematical formulation: `y = sigmoid(w^T x + b)`

Sources: [recbole/model/context_aware_recommender/lr.py:20-55]()

## Implementation Details

### Feature Field Processing

Context-aware recommenders in RecBole handle different types of feature fields and have special mechanisms to process them:

1. **Token fields**: Categorical features represented as IDs
2. **Float fields**: Numerical features 
3. **Token sequence fields**: Sequential categorical features
4. **Float sequence fields**: Sequential numerical features

For FFM, which requires field-aware feature interactions, the implementation maintains field mappings:

```python
# Map features to fields
feature2field = {}
for field_id, feature_list in fields.items():
    for feature in feature_list:
        feature2field[feature2id[feature]] = field_id
```

Sources: [recbole/model/context_aware_recommender/ffm.py:89-109](), [recbole/model/context_aware_recommender/fwfm.py:77-97]()

### Feature Interaction Mechanisms

Different models implement various interaction mechanisms:

1. **Inner Product (FM)**: Pairwise inner product between feature embeddings
2. **Field-aware Embeddings (FFM)**: Different embeddings for different field interactions
3. **Field Weights (FwFM)**: Learnable weights for different field interactions
4. **Neural Networks (DeepFM, NFM)**: Deep neural networks for high-order interactions
5. **Attention Mechanism (AFM)**: Attention networks to weigh feature interactions
6. **Product Layers (PNN)**: Inner or outer product operations for feature interactions

Sources: [recbole/model/context_aware_recommender/ffm.py:164-424](), [recbole/model/context_aware_recommender/fwfm.py:99-124](), [recbole/model/context_aware_recommender/afm.py:53-99](), [recbole/model/context_aware_recommender/pnn.py:125-217]()

## Usage Example

Here's a general flow of using context-aware recommenders in RecBole:

```mermaid
sequenceDiagram
    participant User
    participant Config
    participant Dataset
    participant Model
    participant Trainer
    participant Evaluator
    
    User->>Config: Define configuration
    Config->>Dataset: Configure dataset loading
    Dataset->>Dataset: Load and process data
    Dataset->>Model: Provide feature information
    User->>Model: Initialize model (e.g., DeepFM)
    Model->>Model: Set up parameters and layers
    User->>Trainer: Create trainer with model
    Trainer->>Model: Train model with dataset
    Trainer->>Evaluator: Evaluate model performance
    Evaluator->>User: Return evaluation metrics
```

## Common Implementation Patterns

Most context-aware recommenders in RecBole share these common implementation patterns:

1. **Initialization**: Set up layers, embeddings, and loss functions
2. **Forward Pass**: Process input features, compute interactions, and predict scores
3. **Loss Calculation**: Compute loss (typically BCEWithLogitsLoss for binary classification)
4. **Prediction**: Apply sigmoid to the output for final prediction

Most models implement these core methods:
- `forward()`: Performs the forward computation
- `calculate_loss()`: Calculates loss for training
- `predict()`: Generates final predictions for evaluation/inference

## Conclusion

Context-aware recommenders in RecBole provide a comprehensive suite of models for leveraging contextual features in recommendation systems. From simple models like LR to complex architectures like DeepFM and FFM, the framework offers various approaches to model feature interactions for more accurate recommendations.

These models are particularly useful for scenarios where rich side information is available beyond just user-item interactions, such as e-commerce, online advertising, and content recommendation systems where user demographics, item attributes, and environmental contexts can significantly influence user preferences.

---

# Page: Knowledge-based Recommenders

# Knowledge-based Recommenders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recbole/model/general_recommender/convncf.py](recbole/model/general_recommender/convncf.py)
- [recbole/model/general_recommender/dgcf.py](recbole/model/general_recommender/dgcf.py)
- [recbole/model/general_recommender/line.py](recbole/model/general_recommender/line.py)
- [recbole/model/knowledge_aware_recommender/cfkg.py](recbole/model/knowledge_aware_recommender/cfkg.py)
- [recbole/model/knowledge_aware_recommender/cke.py](recbole/model/knowledge_aware_recommender/cke.py)
- [recbole/model/knowledge_aware_recommender/kgat.py](recbole/model/knowledge_aware_recommender/kgat.py)
- [recbole/model/knowledge_aware_recommender/kgcn.py](recbole/model/knowledge_aware_recommender/kgcn.py)
- [recbole/model/knowledge_aware_recommender/kgnnls.py](recbole/model/knowledge_aware_recommender/kgnnls.py)
- [recbole/model/knowledge_aware_recommender/ktup.py](recbole/model/knowledge_aware_recommender/ktup.py)
- [recbole/model/knowledge_aware_recommender/mkr.py](recbole/model/knowledge_aware_recommender/mkr.py)
- [recbole/model/knowledge_aware_recommender/ripplenet.py](recbole/model/knowledge_aware_recommender/ripplenet.py)
- [recbole/properties/model/ConvNCF.yaml](recbole/properties/model/ConvNCF.yaml)
- [recbole/properties/model/KGCN.yaml](recbole/properties/model/KGCN.yaml)
- [recbole/properties/model/KGNNLS.yaml](recbole/properties/model/KGNNLS.yaml)

</details>



## Purpose and Scope

This document provides a comprehensive overview of knowledge-based recommender systems implemented in RecBole. Knowledge-based recommenders leverage knowledge graphs (KGs) to enhance recommendation performance by incorporating structured information about items and their relationships. Unlike traditional collaborative filtering methods that only rely on user-item interactions, these models can alleviate data sparsity, address cold-start problems, and provide more interpretable recommendations.

For information about other types of recommender systems, see [General Recommenders](#3.1), [Sequential Recommenders](#3.2), and [Context-aware Recommenders](#3.3).

## Architecture and Integration with RecBole

Knowledge-based recommenders in RecBole are integrated through the `KnowledgeRecommender` abstract class, which inherits from `AbstractRecommender`. This design allows knowledge-based models to leverage RecBole's unified data handling, training, and evaluation pipeline while providing specialized functionality for knowledge graph processing.

### Class Hierarchy

```mermaid
classDiagram
    AbstractRecommender <|-- KnowledgeRecommender
    KnowledgeRecommender <|-- KGAT
    KnowledgeRecommender <|-- KGNNLS
    KnowledgeRecommender <|-- KGCN
    KnowledgeRecommender <|-- RippleNet
    KnowledgeRecommender <|-- MKR
    KnowledgeRecommender <|-- KTUP
    KnowledgeRecommender <|-- CKE
    KnowledgeRecommender <|-- CFKG

    class AbstractRecommender {
        +USER_ID
        +ITEM_ID
        +forward()
        +calculate_loss()
        +predict()
    }
    
    class KnowledgeRecommender {
        +HEAD_ENTITY_ID
        +RELATION_ID
        +TAIL_ENTITY_ID
        +NEG_TAIL_ENTITY_ID
        +n_entities
        +n_relations
        +calculate_kg_loss()
    }
    
    class KGAT {
        +ckg_graph
        +update_attentive_A()
    }
    
    class KGNNLS {
        +construct_adj()
        +label_smoothness_predict()
    }
    
    class KGCN {
        +mix_neighbor_vectors()
        +aggregate()
    }
    
    class RippleNet {
        +_build_ripple_set()
        +_key_addressing()
    }
```

Sources: [recbole/model/knowledge_aware_recommender/kgat.py](), [recbole/model/knowledge_aware_recommender/kgnnls.py](), [recbole/model/knowledge_aware_recommender/kgcn.py](), [recbole/model/knowledge_aware_recommender/ripplenet.py]()

### System Integration Flow

```mermaid
flowchart TD
    Data["Data Module"] -->|"Knowledge Graph\n& User-Item Data"| KGRec
    Config["Configuration System"] -->|Parameters| KGRec
    KGRec["Knowledge-based Recommenders"] -->|Training Parameters| Trainer
    Trainer["Trainer Module"] -->|Trained Model| Evaluator
    Evaluator["Evaluator Module"] -->|Metrics| Output
    
    subgraph KG_Processing["Knowledge Graph Processing"]
        KG_Load["Load KG Data"]
        KG_Process["Process KG Triples"]
        KG_Sample["Sample KG Triples"]
        KG_Loss["KG-specific Loss Functions"]
    end
    
    Data --> KG_Load
    KG_Load --> KG_Process
    KG_Process --> KG_Sample
    KG_Sample --> KGRec
    KGRec --> KG_Loss
```

Sources: [recbole/model/knowledge_aware_recommender/kgat.py](), [recbole/model/knowledge_aware_recommender/kgnnls.py](), [recbole/model/knowledge_aware_recommender/kgcn.py](), [recbole/model/knowledge_aware_recommender/ripplenet.py]()

## Common Components

Despite their different architectures, knowledge-based recommenders in RecBole share several common components:

### Knowledge Graph Representation

Knowledge graphs are typically represented in three ways:

1. **Triple form**: (head entity, relation, tail entity) tuples
2. **Adjacency matrix**: Sparse matrix representation of the graph structure
3. **Neighborhood sampling**: For each entity, a fixed number of neighboring entities and relations are sampled

### Embedding Layers

Most knowledge-based recommenders define multiple embedding layers:

```python
self.user_embedding = nn.Embedding(self.n_users, self.embedding_size)
self.entity_embedding = nn.Embedding(self.n_entities, self.embedding_size)
self.relation_embedding = nn.Embedding(self.n_relations, self.embedding_size)
```

### Multi-task Learning

Many knowledge-based recommenders employ multi-task learning, optimizing both:

1. **Recommendation task**: Predicting user-item interactions
2. **Knowledge graph task**: Learning entity and relation embeddings through the knowledge graph structure

## Available Knowledge-based Recommender Models

### KGAT (Knowledge Graph Attention Network)

KGAT combines the knowledge graph and user-item interaction graph into a collaborative knowledge graph (CKG). It uses graph attention networks to learn entity and user representations based on this unified graph.

#### Architecture

```mermaid
flowchart TD
    User["User Embeddings"] --> CKG["Collaborative Knowledge Graph"]
    Item["Item Embeddings"] --> CKG
    KG["Knowledge Graph\nEntities & Relations"] --> CKG
    CKG --> GNN["Graph Neural Network\nwith Attention"]
    GNN --> AggEmbedding["Aggregated Embeddings"]
    AggEmbedding --> Prediction["Score Prediction"]
```

#### Key Features
- Constructs a collaborative knowledge graph that unifies user-item interactions and knowledge graph
- Uses attentional graph neural networks to learn better representations
- Dynamically updates attention weights based on learned embeddings

#### Implementation Details
- The `Aggregator` class implements different GNN aggregation methods: 'gcn', 'graphsage', and 'bi'
- The attention matrix is initialized based on the CKG structure and updated during training
- The model supports both recommendation task and knowledge graph completion task

Sources: [recbole/model/knowledge_aware_recommender/kgat.py]()

### KGNNLS (Knowledge Graph Neural Networks with Label Smoothness)

KGNNLS transforms the knowledge graph into a user-specific weighted graph and applies a graph neural network to compute personalized item embeddings. It uses label smoothness for regularization over edge weights.

#### Architecture

```mermaid
flowchart TD
    KG["Knowledge Graph"] --> UserGraph["User-specific\nWeighted Graph"]
    UserGraph --> GNN["Graph Neural Network"]
    GNN --> ItemEmb["Personalized\nItem Embeddings"]
    ItemEmb --> Prediction["Score Prediction"]
    UserGraph --> LS["Label Smoothness\nRegularization"]
    LS --> Loss["Training Loss"]
```

#### Key Features
- Builds user-specific weighted graphs from the knowledge graph
- Applies label smoothness regularization, which assumes adjacent items in the knowledge graph should have similar user relevance
- Uses GNN to compute personalized item embeddings

#### Implementation Details
- The `construct_adj` method builds a sampled neighborhood for each entity
- The `aggregate` method computes entity representations by aggregating neighborhood information
- The `label_smoothness_predict` method implements label propagation on the graph for regularization

Sources: [recbole/model/knowledge_aware_recommender/kgnnls.py]()

### KGCN (Knowledge Graph Convolutional Network)

KGCN captures inter-item relatedness by mining associated attributes on the KG. It treats KG as an undirected graph and samples from neighbors for entities.

#### Architecture

```mermaid
flowchart TD
    KG["Knowledge Graph"] --> Sample["Neighbor Sampling"]
    UserEmb["User Embeddings"] --> Attention["User-specific\nAttention"]
    Sample --> Attention
    Attention --> Aggregation["Neighborhood\nAggregation"]
    Aggregation --> ItemEmb["Item Embeddings"]
    ItemEmb --> Prediction["Score Prediction"]
```

#### Key Features
- Treats the knowledge graph as an undirected graph
- Samples a fixed number of neighbors for each entity as their receptive field
- Uses user-specific attention to weight the importance of different relations and neighbors

#### Implementation Details
- The `construct_adj` method builds the sampled neighborhood for each entity
- The `mix_neighbor_vectors` method computes user-specific weights for neighbors
- The `aggregate` method iteratively updates entity representations by aggregating from neighbors

Sources: [recbole/model/knowledge_aware_recommender/kgcn.py]()

### RippleNet

RippleNet propagates user preferences on the knowledge graph by exploring multi-hop neighbors of interacted items. It uses "ripples" of entity information for each user, expanding outward from items they have interacted with.

#### Architecture

```mermaid
flowchart TD
    UserHist["User History"] --> Ripple1["1-hop Ripple Set"]
    Ripple1 --> Ripple2["2-hop Ripple Set"]
    Ripple2 --> Ripple3["3-hop Ripple Set"]
    UserEmb["User Preference\nEmbedding"] --> KeyAddr["Key Addressing"]
    Ripple1 --> KeyAddr
    Ripple2 --> KeyAddr
    Ripple3 --> KeyAddr
    KeyAddr --> ItemEmb["Item Embedding"]
    ItemEmb --> Prediction["Score Prediction"]
```

#### Key Features
- Explores multi-hop neighbors of interacted items as "ripples" of information
- Uses memory-based design to store and propagate user preferences
- Employs attention mechanism for user-specific weighting of entity importance

#### Implementation Details
- The `_build_ripple_set` method constructs hop-wise ripple sets for each user
- The `_key_addressing` method performs preference propagation and reasoning
- Supports both training and inference with full-sort prediction

Sources: [recbole/model/knowledge_aware_recommender/ripplenet.py]()

### MKR (Multi-task Knowledge Recommender)

MKR is a multi-task learning approach that utilizes knowledge graph embedding to assist recommendation. The model's key innovation is the cross&compress unit that automatically shares latent features between the recommendation and knowledge graph tasks.

#### Key Features
- Multi-task framework for joint learning of recommendation and KG embedding
- Cross&compress units to share latent features between tasks
- High-order feature interactions between items and entities

#### Implementation Details
- The `CrossCompressUnit` class models feature interactions between items and entities
- Separate forward passes for recommendation task and KG embedding task
- Multiple MLP layers for feature transformation

Sources: [recbole/model/knowledge_aware_recommender/mkr.py]()

## Model Comparison

Below is a comparison of the knowledge-based recommender models implemented in RecBole:

| Model | Main Technique | KG Integration Method | Multi-task Learning | Attention Mechanism | 
|-------|---------------|----------------------|-------------------|-------------------|
| KGAT | Graph Neural Networks | Collaborative Knowledge Graph | Yes | Graph Attention | 
| KGNNLS | Graph Neural Networks | User-specific Graphs | Yes | User-item Attention | 
| KGCN | Graph Convolution | Undirected Graph Sampling | No | User-specific Attention | 
| RippleNet | Memory Networks | Preference Propagation | Yes | Key-value Attention | 
| MKR | Cross&Compress Units | Feature Sharing | Yes | No | 
| KTUP | TransH-based | Preference Transfer | Yes | No | 
| CKE | TransR-like | Embedding Enhancement | Yes | No | 
| CFKG | Translation-based | Unified Graph | Yes | No | 

Sources: [recbole/model/knowledge_aware_recommender/kgat.py](), [recbole/model/knowledge_aware_recommender/kgnnls.py](), [recbole/model/knowledge_aware_recommender/kgcn.py](), [recbole/model/knowledge_aware_recommender/ripplenet.py](), [recbole/model/knowledge_aware_recommender/mkr.py](), [recbole/model/knowledge_aware_recommender/ktup.py](), [recbole/model/knowledge_aware_recommender/cke.py](), [recbole/model/knowledge_aware_recommender/cfkg.py]()

## Configuration and Usage

Using knowledge-based recommenders in RecBole requires both user-item interaction data and knowledge graph data. Below are examples of model-specific configurations:

### KGNNLS Configuration
```yaml
embedding_size: 64              # Embedding size of users, relations and entities
n_iter: 1                       # Number of iterations when computing entity representation
aggregator: 'sum'               # GNN aggregator type ('sum', 'neighbor', 'concat')
reg_weight: 1e-7                # L2 regularization weight
neighbor_sample_size: 4         # Number of neighbors to be sampled
ls_weight: 0.5                  # Label smoothness regularization weight
```

Source: [recbole/properties/model/KGNNLS.yaml]()

### KGCN Configuration
```yaml
embedding_size: 64              # Embedding size of users, items and entities
n_iter: 1                       # Number of iterations when computing entity representation
aggregator: 'sum'               # GNN aggregator type ('sum', 'neighbor', 'concat')
reg_weight: 1e-7                # L2 regularization weight
neighbor_sample_size: 4         # Number of neighbors to be sampled
```

Source: [recbole/properties/model/KGCN.yaml]()

### Data Format Requirements

Knowledge graph data should be provided in triple format (head entity, relation, tail entity). RecBole supports various input formats, including:

- Atomic files: Separate files for user-item interactions and KG triples
- Link format: Items in interaction data are linked to entities in KG data

## Training and Inference Process

The training and inference process for knowledge-based recommenders typically involves:

1. **Graph Construction**: Building the knowledge graph structure and possibly integrating it with user-item interactions
2. **Embedding Initialization**: Initializing user, item, entity, and relation embeddings
3. **Forward Pass**: Computing embeddings and scores through the model architecture
4. **Multi-task Learning**: Jointly optimizing recommendation and knowledge graph objectives
5. **Inference**: Using the learned embeddings to make recommendations

Many models implement both `calculate_loss()` for recommendation loss and `calculate_kg_loss()` for knowledge graph embedding loss.

Sources: [recbole/model/knowledge_aware_recommender/kgat.py:205-226](), [recbole/model/knowledge_aware_recommender/kgat.py:227-253]()

## Conclusion

Knowledge-based recommenders in RecBole provide powerful mechanisms for incorporating external knowledge into recommendation systems. By leveraging knowledge graphs, these models capture complex item relationships, alleviate data sparsity, and provide more interpretable recommendations. The variety of implemented models allows researchers and practitioners to choose the most suitable approach for their specific recommendation task and knowledge graph structure.

---

# Page: Neural Architecture Components

# Neural Architecture Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recbole/data/dataset/customized_dataset.py](recbole/data/dataset/customized_dataset.py)
- [recbole/data/dataset/kg_seq_dataset.py](recbole/data/dataset/kg_seq_dataset.py)
- [recbole/model/abstract_recommender.py](recbole/model/abstract_recommender.py)
- [recbole/model/context_aware_recommender/autoint.py](recbole/model/context_aware_recommender/autoint.py)
- [recbole/model/context_aware_recommender/dcn.py](recbole/model/context_aware_recommender/dcn.py)
- [recbole/model/context_aware_recommender/xdeepfm.py](recbole/model/context_aware_recommender/xdeepfm.py)
- [recbole/model/general_recommender/diffrec.py](recbole/model/general_recommender/diffrec.py)
- [recbole/model/general_recommender/ldiffrec.py](recbole/model/general_recommender/ldiffrec.py)
- [recbole/model/layers.py](recbole/model/layers.py)
- [recbole/model/sequential_recommender/dien.py](recbole/model/sequential_recommender/dien.py)
- [recbole/model/sequential_recommender/din.py](recbole/model/sequential_recommender/din.py)
- [recbole/properties/model/DIEN.yaml](recbole/properties/model/DIEN.yaml)

</details>



This document details the neural network components available in RecBole that serve as building blocks for developing recommendation models. These components range from basic MLPs to attention mechanisms, transformer architectures, and specialized layers for feature interaction. Understanding these components is essential for model development, customization, and implementation of new recommendation algorithms in RecBole.

For information about how these components are used in specific model types, see [General Recommenders](#3.1), [Sequential Recommenders](#3.2), [Context-aware Recommenders](#3.3), and [Knowledge-based Recommenders](#3.4).

## Component Organization and Relationships

The following diagram shows the main neural architecture components in RecBole and their relationships.

```mermaid
classDiagram
    class "Neural Architecture Components" {
        Basic Building Blocks
        Attention Mechanisms
        Feature Interaction Layers
        Sequential Processing
        Transformer Components
        Embedding Components
    }
    
    "Neural Architecture Components" --> "MLPLayers"
    "Neural Architecture Components" --> "Activation Functions"
    "Neural Architecture Components" --> "Attention Mechanisms"
    "Neural Architecture Components" --> "Transformer Components"
    "Neural Architecture Components" --> "Feature Interaction Layers"
    "Neural Architecture Components" --> "Embedding Layers"
    "Neural Architecture Components" --> "Sequential Layers"
    
    class "Attention Mechanisms" {
        SequenceAttLayer
        VanillaAttention
        MultiHeadAttention
        AttLayer
    }
    
    class "Transformer Components" {
        TransformerLayer
        TransformerEncoder
        LightTransformerLayer
        LightTransformerEncoder
    }
    
    class "Feature Interaction Layers" {
        BaseFactorizationMachine
        BiGNNLayer
        ItemToInterestAggregation
    }
    
    class "Embedding Layers" {
        FMEmbedding
        FLEmbedding
        ContextSeqEmbLayer
    }
    
    class "Sequential Layers" {
        DynamicRNN
        AGRUCell
        AUGRUCell
    }
```

Sources: [recbole/model/layers.py](), [recbole/model/abstract_recommender.py]()

## Basic Building Blocks

### MLPLayers

The `MLPLayers` class is a flexible implementation of multi-layer perceptron networks that serves as a fundamental building block for many recommendation models.

```mermaid
graph TD
    A["Input: [batch_size, input_dim]"] --> B["Dropout Layer"]
    B --> C["Linear Layer"]
    C --> D["Optional BatchNorm"]
    D --> E["Activation Function"]
    E --> F["Repeat for each layer"]
    F --> G["Output: [batch_size, output_dim]"]
```

Key features:
- Configurable number and size of layers via a list parameter
- Customizable activation functions (relu, sigmoid, tanh, leakyrelu, dice)
- Optional dropout for regularization
- Optional batch normalization
- Flexible weight initialization methods

Example usage:
```python
mlp = MLPLayers([64, 32, 16], dropout=0.2, activation='relu')
output = mlp(input_tensor)  # [batch_size, 16]
```

Sources: [recbole/model/layers.py:30-96]()

### Activation Functions

RecBole provides a helper function `activation_layer` that constructs various activation functions:

| Function | Description |
|----------|-------------|
| Sigmoid | Standard sigmoid activation |
| Tanh | Hyperbolic tangent activation |
| ReLU | Rectified Linear Unit |
| LeakyReLU | Leaky version of ReLU |
| Dice | Custom activation for CTR prediction |

The `Dice` activation is specialized for CTR prediction tasks and adaptively adjusts its behavior based on input distribution statistics.

Sources: [recbole/model/layers.py:99-131](), [recbole/model/layers.py:271-291]()

## Attention Mechanisms

### SequenceAttLayer

Implements an attention mechanism for sequential data, commonly used in models like DIN and DIEN to weigh the importance of historical items based on the target item.

```mermaid
graph TD
    A["Inputs: queries (target items), keys (history), keys_length (mask)"] --> B["Attention computation"]
    B --> C["Create concatenation: queries, keys, queries-keys, queries*keys"]
    C --> D["Pass through MLP"]
    D --> E["Apply mask based on sequence length"]
    E --> F["Scale and apply softmax"]
    F --> G["Weight keys with attention scores"]
    G --> H["Return weighted representation or attention weights"]
```

Sources: [recbole/model/layers.py:294-361]()

### VanillaAttention

A simple attention layer implemented with linear transformations:

```mermaid
graph LR
    A["Input tensor [B, Len, num, H]"] --> B["projection: Sequential(Linear, ReLU, Linear)"]
    B --> C["Apply softmax to get weights"]
    C --> D["Weighted sum of input tensor"]
    D --> E["Return weighted representation and weights"]
```

Sources: [recbole/model/layers.py:364-389]()

### MultiHeadAttention

Standard multi-head attention mechanism used in transformer architectures:

```mermaid
graph TD
    A["Input tensor"] --> B["Project to query, key, value matrices"]
    B --> C["Split into multiple heads"]
    C --> D["Compute scaled dot-product attention"]
    D --> E["Apply attention mask"]
    E --> F["Apply softmax and dropout"]
    F --> G["Aggregate and concatenate heads"]
    G --> H["Final projection and normalization"]
```

Sources: [recbole/model/layers.py:392-476]()

### LightMultiHeadAttention

An optimized version of multi-head attention that uses interest aggregation to reduce computational complexity:

```mermaid
graph TD
    A["Input and positional embedding"] --> B["Standard projections"]
    B --> C["Interest aggregation on keys/values"]
    C --> D["Item-based attention computation"]
    A --> E["Position-based attention computation"]
    D --> F["Combine item and position attention"]
    E --> F
    F --> G["Final projection and normalization"]
```

Sources: [recbole/model/layers.py:654-755]()

## Feature Interaction Layers

### BaseFactorizationMachine

Implements the core operation of factorization machines, modeling pairwise feature interactions:

```mermaid
graph LR
    A["Input embeddings [B, field_size, embed_dim]"] --> B["Calculate square_of_sum"]
    A --> C["Calculate sum_of_square"]
    B --> D["Compute difference: square_of_sum - sum_of_square"]
    C --> D
    D --> E["Multiply by 0.5"]
    E --> F["Optional sum over embedding dimension"]
```

Sources: [recbole/model/layers.py:188-212]()

### BiGNNLayer

A bi-interaction graph neural network layer that propagates information through a graph structure:

```mermaid
graph TD
    A["Inputs: lap_matrix, eye_matrix, features"] --> B["Graph convolution: lap_matrix × features"]
    B --> C["Linear transformation of features+x"]
    B --> D["Element-wise multiplication: x × features"]
    D --> E["Interaction transformation"]
    C --> F["Combine linear and interaction parts"]
    E --> F
```

Sources: [recbole/model/layers.py:215-240]()

### ItemToInterestAggregation

Converts item representations to interest representations using a learned projection:

```mermaid
graph LR
    A["Input tensor [B, L, d]"] --> B["Project: D_matrix = input × theta"]
    B --> C["Apply softmax over D_matrix"]
    C --> D["Compute weighted representation"]
    D --> E["Output tensor [B, k, d]"]
```

Sources: [recbole/model/layers.py:640-651]()

## Transformer Components

### TransformerLayer and TransformerEncoder

The `TransformerLayer` combines multi-head self-attention with a feed-forward network, while `TransformerEncoder` stacks multiple transformer layers:

```mermaid
graph TD
    subgraph "TransformerLayer"
        A1["Input: hidden_states, attention_mask"] --> B1["MultiHeadAttention"]
        B1 --> C1["FeedForward"]
        C1 --> D1["Output"]
    end
    
    subgraph "TransformerEncoder"
        A2["Input tensors"] --> B2["TransformerLayer 1"]
        B2 --> C2["TransformerLayer 2"]
        C2 --> D2["..."]
        D2 --> E2["TransformerLayer n"]
        E2 --> F2["Output all layers or just the last"]
    end
```

Sources: [recbole/model/layers.py:537-637]()

### LightTransformer Components

Optimized versions of transformer components that use interest aggregation to reduce computational complexity:

```mermaid
graph TD
    subgraph "LightTransformerLayer"
        A1["Input: hidden_states, pos_emb"] --> B1["LightMultiHeadAttention"]
        B1 --> C1["FeedForward"]
        C1 --> D1["Output"]
    end
    
    subgraph "LightTransformerEncoder"
        A2["Input tensors"] --> B2["LightTransformerLayer 1"]
        B2 --> C2["LightTransformerLayer 2"]
        C2 --> D2["..."]
        D2 --> E2["LightTransformerLayer n"]
        E2 --> F2["Output layers"]
    end
```

Sources: [recbole/model/layers.py:758-866]()

## Embedding Components

### Embedding Layers for Different Field Types

RecBole provides specialized embedding layers for different types of fields:

| Layer | Field Type | Description |
|-------|------------|-------------|
| FMEmbedding | Token (categorical) | Standard embedding for token fields |
| FLEmbedding | Float (numerical) | Specialized embedding for float fields |
| Token sequence embedding | Token sequences | Embedding for variable-length token sequences |
| Float sequence embedding | Float sequences | Embedding for variable-length float sequences |

```mermaid
graph TD
    A["Input Fields"] --> B["Field Type Classification"]
    B --> C1["Token Fields"]
    B --> C2["Float Fields"]
    B --> C3["Token Sequence Fields"]
    B --> C4["Float Sequence Fields"]
    
    C1 --> D1["FMEmbedding"]
    C2 --> D2["FLEmbedding"]
    C3 --> D3["Token Seq Embedding"]
    C4 --> D4["Float Seq Embedding"]
    
    D1 --> E["Combine Embeddings"]
    D2 --> E
    D3 --> E
    D4 --> E
```

Sources: [recbole/model/layers.py:134-185](), [recbole/model/abstract_recommender.py:336-476]()

### ContextSeqEmbLayer

A comprehensive layer for handling feature-rich sequential recommendation models, processing different field types together:

```mermaid
graph TD
    A["Initialize field types and embeddings"] --> B["Get fields name and dimensions"]
    B --> C["Create embedding tables for each field type"]
    C --> D["Process token fields"]
    C --> E["Process float fields"]
    C --> F["Process token sequence fields"]
    C --> G["Process float sequence fields"]
    D --> H["Combine embeddings by type"]
    E --> H
    F --> H
    G --> H
```

Sources: [recbole/model/layers.py:869-964]()

## Integration with Different Model Types

RecBole's neural architecture components are used differently across model types:

```mermaid
graph TD
    A["RecBole Model Categories"] --> B["General Recommenders"]
    A --> C["Sequential Recommenders"]
    A --> D["Context-aware Recommenders"]
    A --> E["Knowledge-based Recommenders"]
    
    B --> F1["Components: MLPLayers, BaseFactorizationMachine"]
    C --> F2["Components: TransformerEncoder, GRU variants, Attention"]
    D --> F3["Components: Feature interaction layers, MLPs"]
    E --> F4["Components: BiGNNLayer, Graph attention"]
    
    F1 --> G1["Models: BPR, NeuMF, DiffRec"]
    F2 --> G2["Models: BERT4Rec, SASRec, DIN, DIEN"]
    F3 --> G3["Models: DCN, xDeepFM, AutoInt"]
    F4 --> G4["Models: KGAT, KGNNLS, RippleNet"]
```

### Examples of Component Usage

#### DIN Model

The Deep Interest Network (DIN) model uses:
- `SequenceAttLayer` to adaptively learn user interests from history
- `MLPLayers` with `Dice` activation for deep prediction network
- `ContextSeqEmbLayer` for embedding feature-rich inputs

Sources: [recbole/model/sequential_recommender/din.py:32-172]()

#### xDeepFM Model

The eXtreme Deep Factorization Machine uses:
- A compressed interaction network (CIN) for explicit feature interactions
- `MLPLayers` for implicit high-order interactions
- `activation_layer` function for applying non-linearity

Sources: [recbole/model/context_aware_recommender/xdeepfm.py:31-205]()

#### DiffRec Model

The Diffusion Recommendation model employs:
- `MLPLayers` for the denoising network
- `DNN` module with specialized timestep embedding
- Customized layer interactions for the diffusion process

Sources: [recbole/model/general_recommender/diffrec.py:35-73](), [recbole/model/general_recommender/diffrec.py:83-138]()

## Implementation Patterns

### Component Initialization Pattern

Most components follow a consistent initialization pattern:

```python
# Initialize with configuration parameters
def __init__(self, config_params):
    super().__init__()
    self.param1 = config_param1
    # ... more parameter assignments
    
    # Define submodules
    self.submodule1 = SomeLayer(...)
    self.submodule2 = OtherLayer(...)
    
    # Optional weight initialization
    self.apply(self._init_weights)
```

### Forward Computation Pattern

The forward computation typically follows this pattern:

```python
def forward(self, input_tensor, other_params=None):
    # Step 1: Input transformation
    transformed = some_transformation(input_tensor)
    
    # Step 2: Core computation
    intermediate = self.submodule1(transformed)
    
    # Step 3: Further processing
    output = self.submodule2(intermediate)
    
    # Step 4: Return results (sometimes with additional info)
    return output
```

This consistent pattern makes it easier to understand and extend the components for custom recommendation models.

Sources: [recbole/model/layers.py]()

---

# Page: Training Module

# Training Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recbole/config/configurator.py](recbole/config/configurator.py)
- [recbole/data/dataloader/abstract_dataloader.py](recbole/data/dataloader/abstract_dataloader.py)
- [recbole/data/dataloader/general_dataloader.py](recbole/data/dataloader/general_dataloader.py)
- [recbole/data/dataloader/knowledge_dataloader.py](recbole/data/dataloader/knowledge_dataloader.py)
- [recbole/data/dataloader/user_dataloader.py](recbole/data/dataloader/user_dataloader.py)
- [recbole/data/dataset/dataset.py](recbole/data/dataset/dataset.py)
- [recbole/data/dataset/kg_dataset.py](recbole/data/dataset/kg_dataset.py)
- [recbole/data/dataset/sequential_dataset.py](recbole/data/dataset/sequential_dataset.py)
- [recbole/data/interaction.py](recbole/data/interaction.py)
- [recbole/data/utils.py](recbole/data/utils.py)
- [recbole/properties/overall.yaml](recbole/properties/overall.yaml)
- [recbole/quick_start/quick_start.py](recbole/quick_start/quick_start.py)
- [recbole/sampler/sampler.py](recbole/sampler/sampler.py)
- [recbole/trainer/hyper_tuning.py](recbole/trainer/hyper_tuning.py)
- [recbole/trainer/trainer.py](recbole/trainer/trainer.py)
- [recbole/utils/__init__.py](recbole/utils/__init__.py)
- [recbole/utils/logger.py](recbole/utils/logger.py)
- [recbole/utils/utils.py](recbole/utils/utils.py)

</details>



This document explains RecBole's Training Module, which is responsible for defining and managing the training process of recommendation models. It covers trainer class hierarchy, training workflow, configuration options, and evaluation during training. For information about specific model implementations, see [Model Module](#3), and for evaluation details, see [Evaluation Module](#5).

## Overview

The Training Module orchestrates the training process for recommendation models. It interfaces with the Data Module to obtain batches of training data, updates model parameters through optimization, performs validation at specified intervals, and handles early stopping and model checkpointing.

```mermaid
flowchart TD
    subgraph "Training Module Core Components"
        A["AbstractTrainer"] --> B["Trainer"]
        B --> C1["KGTrainer"]
        B --> C2["KGATTrainer"]
        B --> C3["PretrainTrainer"]
        B --> C4["TraditionalTrainer"]
        C3 --> D["S3RecTrainer"]
    end

    subgraph "External Components"
        E["Config"] --> B
        F["Dataset/DataLoader"] --> B
        G["Model"] --> B
        B --> H["Evaluator"]
        B --> I["Checkpoint Files"]
    end
```

Sources: [recbole/trainer/trainer.py:50-95](). [recbole/trainer/trainer.py:96-673](). [recbole/trainer/trainer.py:674-742](). [recbole/trainer/trainer.py:743-805](). [recbole/trainer/trainer.py:806-836](). [recbole/trainer/trainer.py:871-879]().

## Trainer Classes Hierarchy

The trainer classes follow a clear hierarchy, with each specialized trainer extending the base functionality for specific recommendation model types:

- **AbstractTrainer**: The base abstract class defining the core interface methods `fit()` and `evaluate()`.
- **Trainer**: The main implementation for general recommendation models.
- **Specialized Trainers**:
  - **KGTrainer**: For knowledge graph-based recommendation models.
  - **KGATTrainer**: Specifically for the KGAT (Knowledge Graph Attention Network) model.
  - **PretrainTrainer**: For models requiring pre-training and fine-tuning.
  - **S3RecTrainer**: For S3Rec (Self-Supervised Learning for Sequential Recommendation).
  - **TraditionalTrainer**: For traditional models like Pop, ItemKNN.
  - **DecisionTreeTrainer**: For decision tree models.

Sources: [recbole/trainer/trainer.py:51-93](). [recbole/trainer/trainer.py:96-673](). [recbole/trainer/trainer.py:674-742](). [recbole/trainer/trainer.py:743-805](). [recbole/trainer/trainer.py:806-835](). [recbole/trainer/trainer.py:871-879](). [recbole/trainer/trainer.py:880-918]().

## Training Process

The training process in RecBole follows a standard workflow which includes initialization, epoch-level training, validation, and early stopping:

```mermaid
sequenceDiagram
    participant User
    participant QuickStart
    participant Config
    participant Trainer
    participant Model
    participant DataLoader
    participant Evaluator
    
    User->>QuickStart: run()
    QuickStart->>Config: initialize
    QuickStart->>DataLoader: load train_data, valid_data
    QuickStart->>Model: initialize
    QuickStart->>Trainer: get_trainer(model_type, model)(config, model)
    QuickStart->>Trainer: fit(train_data, valid_data)
    
    loop For each epoch until early stopping
        Trainer->>DataLoader: Get batch
        DataLoader->>Trainer: batch data
        Trainer->>Model: calculate_loss(batch)
        Model->>Trainer: loss
        Trainer->>Model: Update parameters
        
        alt Evaluation step (every eval_step epochs)
            Trainer->>Evaluator: evaluate on validation data
            Evaluator->>Trainer: validation metrics
            Trainer->>Trainer: early_stopping check
        end
    end
    
    Trainer->>QuickStart: best_valid_score, best_valid_result
    QuickStart->>Trainer: evaluate(test_data)
    Trainer->>Evaluator: evaluate test data
    Evaluator->>Trainer: test metrics
    Trainer->>QuickStart: test_result
    QuickStart->>User: final results
```

Sources: [recbole/trainer/trainer.py:203-270](). [recbole/trainer/trainer.py:404-519](). [recbole/quick_start/quick_start.py:145-171]().

### Initialization

When a trainer is initialized, it sets up the following components:

1. Configuration parameters (learning rate, optimizer, batch size, etc.)
2. TensorBoard and WandB loggers for tracking experiments
3. Device configuration (CPU/GPU)
4. Evaluation metrics and collectors
5. Optimization setup (optimizer, learning rate, weight decay)

```python
def __init__(self, config, model):
    # Initialize config and model
    # Set up loggers, optimizers, and evaluation components
    # Configure training parameters
```

Sources: [recbole/trainer/trainer.py:111-146]().

### Training Loop

The `fit()` method is the main entry point for training. It:

1. Iterates through the specified number of epochs
2. Calls `_train_epoch()` to train the model for one epoch
3. Periodically evaluates on the validation set using `_valid_epoch()`
4. Applies early stopping based on validation metrics
5. Saves checkpoints of the best model

```python
def fit(self, train_data, valid_data, verbose=True, saved=True, show_progress=False):
    # Training loop over epochs
    # Periodic validation and early stopping
    # Model checkpointing
```

Sources: [recbole/trainer/trainer.py:404-519]().

### Epoch Training

The `_train_epoch()` method handles the training process for a single epoch:

1. Sets the model to training mode
2. Iterates through batches from the dataloader
3. Performs forward pass to calculate loss
4. Applies backward pass to compute gradients
5. Updates model parameters via optimizer
6. Optional gradient clipping

```python
def _train_epoch(self, train_data, epoch_idx, loss_func=None, show_progress=False):
    # Set model to training mode
    # Iterate through batches
    # Calculate loss, backpropagate, and update parameters
```

Sources: [recbole/trainer/trainer.py:203-270]().

### Evaluation During Training

At specified intervals (`eval_step`), the model is evaluated on the validation set:

1. `_valid_epoch()` is called to evaluate on validation data
2. Metrics are calculated and logged
3. Early stopping is checked based on the validation metric
4. If performance improves, the best model is saved

Sources: [recbole/trainer/trainer.py:272-287](). [recbole/trainer/trainer.py:462-516]().

## Configuration Options

The Training Module is highly configurable with the following key parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `learner` | Optimizer type (adam, sgd, etc.) | adam |
| `learning_rate` | Learning rate for optimization | 0.001 |
| `epochs` | Maximum number of training epochs | 300 |
| `train_batch_size` | Batch size for training | 2048 |
| `eval_step` | Number of epochs between evaluations | 1 |
| `stopping_step` | Patience for early stopping | 10 |
| `clip_grad_norm` | Settings for gradient clipping | None |
| `weight_decay` | L2 regularization weight | 0.0 |
| `valid_metric` | Metric used for validation | MRR@10 |
| `enable_amp` | Enable automatic mixed precision | False |
| `checkpoint_dir` | Directory to save model checkpoints | saved/ |

Sources: [recbole/properties/overall.yaml:19-38](). [recbole/trainer/trainer.py:111-146]().

## Optimization

The Training Module supports various optimizers through the `_build_optimizer()` method:

- **Adam**: Standard adaptive optimizer
- **AdamW**: Adam with correct weight decay
- **SGD**: Stochastic Gradient Descent
- **Adagrad**: Adaptive gradient optimizer
- **RMSprop**: Root Mean Square Propagation
- **SparseAdam**: Adam variant for sparse gradients

```python
def _build_optimizer(self, **kwargs):
    # Build optimizer based on configuration
    # Handle different optimizer types
```

Sources: [recbole/trainer/trainer.py:148-201]().

## Evaluation

The `evaluate()` method is used to evaluate the model on test data after training:

1. Loads the best model checkpoint if specified
2. Sets the model to evaluation mode
3. Handles both full-sort evaluation and negative sampling evaluation
4. Collects metrics through the evaluator
5. Returns a dictionary of evaluation results

```python
def evaluate(self, eval_data, load_best_model=True, model_file=None, show_progress=False):
    # Load best model if specified
    # Evaluate model on provided data
    # Return evaluation metrics
```

Sources: [recbole/trainer/trainer.py:561-629]().

## Specialized Trainers

RecBole provides specialized trainers for different types of recommendation models:

### KGTrainer

Designed for knowledge-aware recommendation methods, which need to train both recommendation and knowledge graph tasks.

```python
def _train_epoch(self, train_data, epoch_idx, loss_func=None, show_progress=False):
    # Alternates between recommendation and knowledge graph training
```

Sources: [recbole/trainer/trainer.py:674-710]().

### PretrainTrainer

For models requiring pre-training followed by fine-tuning (like S3Rec).

```python
def pretrain(self, train_data, verbose=True, show_progress=False):
    # Pre-training process
    # Save pre-trained checkpoints
```

Sources: [recbole/trainer/trainer.py:773-805]().

### TraditionalTrainer

For traditional models like popularity-based and item-KNN methods, which may not require iterative training.

```python
def __init__(self, config, model):
    # Set epochs to 1 for memory-based models
```

Sources: [recbole/trainer/trainer.py:872-877]().

## Training Output and Visualization

RecBole supports various methods for tracking training progress:

1. **Console Logging**: Detailed logs of training loss and evaluation metrics
2. **TensorBoard**: Integration for visualizing training curves
3. **Weights & Biases**: Optional integration for experiment tracking
4. **Checkpoint Files**: Saved model states for later use

```python
def _add_train_loss_to_tensorboard(self, epoch_idx, losses, tag="Loss/Train"):
    # Log training losses to TensorBoard
```

Sources: [recbole/trainer/trainer.py:366-371](). [recbole/trainer/trainer.py:348-364](). [recbole/trainer/trainer.py:400-402]().

## Checkpoint Management

The Training Module provides functions for saving and loading model checkpoints:

```python
def _save_checkpoint(self, epoch, verbose=True, **kwargs):
    # Save model state, optimizer state, and training progress
```

```python
def resume_checkpoint(self, resume_file):
    # Load model from checkpoint and resume training
```

Sources: [recbole/trainer/trainer.py:289-313](). [recbole/trainer/trainer.py:314-342]().

## Early Stopping

Early stopping is implemented to prevent overfitting:

```mermaid
flowchart TD
    A["Evaluate model on validation data"] --> B["Calculate validation metric"]
    B --> C{"Is metric better than best?"}
    C -->|Yes| D["Update best metric"]
    C -->|No| E["Increment patience counter"]
    D --> F["Reset patience counter"]
    D --> G["Save best model"]
    E --> H{"Patience > stopping_step?"}
    H -->|Yes| I["Stop training"]
    H -->|No| J["Continue training"]
    F --> J
    G --> J
```

The early stopping mechanism is implemented in the `early_stopping()` function, which tracks:
- Current validation score
- Best validation score
- Number of epochs without improvement
- Whether to stop training based on patience

Sources: [recbole/utils/utils.py:113-154](). [recbole/trainer/trainer.py:462-516]().

## Integration with Hyperparameter Tuning

The Training Module integrates with hyperparameter tuning through the `HyperTuning` class:

```python
def objective_function(config_dict=None, config_file_list=None, saved=True):
    # Initialize config, dataset, model, trainer
    # Train and evaluate model
    # Return metrics for optimization
```

Sources: [recbole/trainer/hyper_tuning.py:158-230](). [recbole/quick_start/quick_start.py:196-230]().

## Usage Example

The Training Module is typically used through the `run_recbole()` function in the Quick Start module:

```python
def run_recbole(model=None, dataset=None, config_file_list=None, config_dict=None, saved=True):
    # Initialize config, dataset, model
    # Get appropriate trainer for model type
    # Train and evaluate model
    # Return results
```

Sources: [recbole/quick_start/quick_start.py:95-179]().

## Integration with Other Modules

The Training Module is a central component in RecBole that connects with several other modules:

```mermaid
flowchart LR
    subgraph "Data Module"
        A1["Dataset"]
        A2["DataLoader"]
    end
    
    subgraph "Configuration Module"
        B["Config"]
    end
    
    subgraph "Model Module"
        C["Recommendation Models"]
    end
    
    subgraph "Training Module"
        D1["AbstractTrainer"]
        D2["Trainer"]
        D3["Specialized Trainers"]
    end
    
    subgraph "Evaluation Module"
        E1["Evaluator"]
        E2["Metrics"]
    end
    
    A1 --> A2
    A2 --> D2
    B --> D2
    C --> D2
    D2 --> E1
    D1 --> D2
    D2 --> D3
```

Sources: [recbole/quick_start/quick_start.py:95-179](). [recbole/utils/utils.py:88-111]().

### Data Module Integration

The Training Module receives data through DataLoader instances:

- `TrainDataLoader`: Provides batches for training with negative sampling
- `FullSortEvalDataLoader` or `NegSampleEvalDataLoader`: For evaluation

Sources: [recbole/data/dataloader/general_dataloader.py:26-71](). [recbole/data/dataloader/general_dataloader.py:184-289]().

### Model Module Integration

The Training Module works with models through a common interface:
- Calls `calculate_loss()` for forward pass during training
- Calls `predict()` or `full_sort_predict()` during evaluation

Sources: [recbole/trainer/trainer.py:203-270](). [recbole/trainer/trainer.py:521-540]().

### Evaluation Module Integration

The Training Module uses the Evaluation Module to compute metrics:
- Uses `Evaluator` to compute evaluation metrics
- Uses `Collector` to gather necessary data for evaluation

Sources: [recbole/trainer/trainer.py:143-146](). [recbole/trainer/trainer.py:561-629]().

## Summary

The Training Module is a critical component in RecBole that provides:

1. A flexible framework for training various recommendation models
2. Support for different optimization algorithms and techniques
3. Periodic evaluation and early stopping mechanism
4. Checkpointing for saving and resuming training
5. Integration with logging and visualization tools
6. Specialized trainers for different types of recommendation models

By understanding this module, you can effectively train and tune recommendation models in RecBole.

Sources: [recbole/trainer/trainer.py:96-673](). [recbole/quick_start/quick_start.py:95-179]().

---

# Page: Trainer Classes

# Trainer Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/asset/hyper_tuning.png](docs/source/asset/hyper_tuning.png)
- [docs/source/developer_guide/customize_dataloaders.rst](docs/source/developer_guide/customize_dataloaders.rst)
- [docs/source/developer_guide/customize_samplers.rst](docs/source/developer_guide/customize_samplers.rst)
- [docs/source/developer_guide/customize_trainers.rst](docs/source/developer_guide/customize_trainers.rst)
- [docs/source/get_started/quick_start.rst](docs/source/get_started/quick_start.rst)
- [docs/source/user_guide/config/environment_settings.rst](docs/source/user_guide/config/environment_settings.rst)
- [docs/source/user_guide/config/training_settings.rst](docs/source/user_guide/config/training_settings.rst)
- [docs/source/user_guide/data/dataset_download.rst](docs/source/user_guide/data/dataset_download.rst)
- [docs/source/user_guide/data/interaction.rst](docs/source/user_guide/data/interaction.rst)
- [docs/source/user_guide/data/label_of_data.rst](docs/source/user_guide/data/label_of_data.rst)
- [docs/source/user_guide/data_intro.rst](docs/source/user_guide/data_intro.rst)
- [docs/source/user_guide/usage/parameter_tuning.rst](docs/source/user_guide/usage/parameter_tuning.rst)
- [recbole/config/configurator.py](recbole/config/configurator.py)
- [recbole/data/dataloader/abstract_dataloader.py](recbole/data/dataloader/abstract_dataloader.py)
- [recbole/data/dataloader/general_dataloader.py](recbole/data/dataloader/general_dataloader.py)
- [recbole/data/dataloader/knowledge_dataloader.py](recbole/data/dataloader/knowledge_dataloader.py)
- [recbole/data/dataloader/user_dataloader.py](recbole/data/dataloader/user_dataloader.py)
- [recbole/data/dataset/dataset.py](recbole/data/dataset/dataset.py)
- [recbole/data/dataset/kg_dataset.py](recbole/data/dataset/kg_dataset.py)
- [recbole/data/dataset/sequential_dataset.py](recbole/data/dataset/sequential_dataset.py)
- [recbole/data/interaction.py](recbole/data/interaction.py)
- [recbole/data/utils.py](recbole/data/utils.py)
- [recbole/properties/overall.yaml](recbole/properties/overall.yaml)
- [recbole/sampler/sampler.py](recbole/sampler/sampler.py)
- [recbole/trainer/trainer.py](recbole/trainer/trainer.py)

</details>



The Trainer Classes module in RecBole is responsible for managing the training and evaluation processes of recommendation system models. This document explains the different trainer classes available in RecBole, their relationships, purpose, and functionality. For information about hyperparameter tuning, see [Parameter Tuning](#4.3).

## Overview of Trainer Classes

Trainers in RecBole handle the entire lifecycle of model training, including optimization, evaluation, early stopping, and model saving. They provide a consistent interface for training and evaluating different types of recommendation models while accommodating the specific requirements of each model type.

```mermaid
classDiagram
    class AbstractTrainer {
        +__init__(config, model)
        +fit(train_data)
        +evaluate(eval_data)
        +set_reduce_hook()
        +sync_grad_loss()
    }
    
    class Trainer {
        +__init__(config, model)
        +_build_optimizer()
        +_train_epoch()
        +_valid_epoch()
        +_save_checkpoint()
        +resume_checkpoint()
        +fit()
        +evaluate()
    }
    
    class KGTrainer {
        +__init__(config, model)
        +_train_epoch()
    }
    
    class KGATTrainer {
        +__init__(config, model)
        +_train_epoch()
    }
    
    class PretrainTrainer {
        +__init__(config, model)
        +save_pretrained_model()
        +pretrain()
    }
    
    class S3RecTrainer {
        +__init__(config, model)
        +fit()
    }
    
    class MKRTrainer {
        +__init__(config, model)
        +_train_epoch()
    }
    
    class TraditionalTrainer {
        +__init__(config, model)
    }
    
    class DecisionTreeTrainer {
        +__init__(config, model)
    }
    
    AbstractTrainer <|-- Trainer
    AbstractTrainer <|-- DecisionTreeTrainer
    Trainer <|-- KGTrainer
    Trainer <|-- KGATTrainer
    Trainer <|-- PretrainTrainer
    Trainer <|-- MKRTrainer
    Trainer <|-- TraditionalTrainer
    PretrainTrainer <|-- S3RecTrainer
```

Sources: [recbole/trainer/trainer.py:51-874](recbole/trainer/trainer.py:51-874)

## Trainer Class Hierarchy

RecBole's trainer classes follow a hierarchical structure, with `AbstractTrainer` as the base class defining the core interface, and specialized trainers for different model types.

### AbstractTrainer

`AbstractTrainer` is the abstract base class for all trainers. It defines the essential methods that all trainers must implement.

```python
class AbstractTrainer(object):
    def __init__(self, config, model):
        # Initialize with configuration and model
        
    def fit(self, train_data):
        # Train the model based on the train data
        raise NotImplementedError
        
    def evaluate(self, eval_data):
        # Evaluate the model based on the eval data
        raise NotImplementedError
```

Sources: [recbole/trainer/trainer.py:51-93](recbole/trainer/trainer.py:51-93)

### Trainer

`Trainer` is the main trainer class suitable for most recommendation models. It implements the full training process including epoch-based training, evaluation, checkpoint saving, and early stopping.

```python
class Trainer(AbstractTrainer):
    def __init__(self, config, model):
        # Initialize with configuration, model, and setup training parameters
        
    def _build_optimizer(self, **kwargs):
        # Initialize the optimizer based on configuration
        
    def _train_epoch(self, train_data, epoch_idx, loss_func=None, show_progress=False):
        # Train the model for one epoch
        
    def _valid_epoch(self, valid_data, show_progress=False):
        # Evaluate the model on validation data
        
    def fit(self, train_data, valid_data=None, verbose=True, saved=True, show_progress=False, callback_fn=None):
        # Train the model based on the train data and the valid data
        
    def evaluate(self, eval_data, load_best_model=True, model_file=None, show_progress=False):
        # Evaluate the model based on the eval data
```

Sources: [recbole/trainer/trainer.py:96-672](recbole/trainer/trainer.py:96-672)

## Training Process

The training process in RecBole is primarily handled by the `fit()` method in the `Trainer` class. Let's visualize the general training process:

```mermaid
flowchart TD
    A["fit(train_data, valid_data)"] --> B["Initialize metrics & counters"]
    B --> C["Loop through epochs"]
    C --> D["_train_epoch(train_data, epoch_idx)"]
    D --> E["Calculate & log training loss"]
    E --> F{"eval_step <= 0 or\nno valid_data?"}
    F -->|Yes| G["Save checkpoint\nif needed"]
    G --> H{"More epochs?"}
    F -->|No| I["_valid_epoch(valid_data)"]
    I --> J["Apply early stopping criteria"]
    J --> K{"Stop\ncondition\nmet?"}
    K -->|Yes| L["End training"]
    K -->|No| H
    H -->|Yes| C
    H -->|No| M["Return best_valid_score\nand best_valid_result"]
```

The training process involves these key steps:

1. **Initialization**: Set up initial parameters, metrics, and counters
2. **Epoch Loop**: For each epoch:
   - Train the model using `_train_epoch()`
   - Log training loss and metrics
   - Evaluate on validation data if specified using `_valid_epoch()`
   - Apply early stopping criteria
   - Save checkpoint if model improves
3. **Completion**: Return the best validation results

Sources: [recbole/trainer/trainer.py:404-519](recbole/trainer/trainer.py:404-519), [recbole/trainer/trainer.py:203-270](recbole/trainer/trainer.py:203-270)

### Optimization Loop

Within each training epoch, the model is trained using batches of data from the dataloader. The `_train_epoch()` method handles this process:

```mermaid
flowchart TD
    A["_train_epoch(train_data, epoch_idx)"] --> B["Set model to training mode"]
    B --> C["Initialize loss tracker"]
    C --> D["Iterate through batches"]
    D --> E["Move batch to device"]
    E --> F["Zero gradients"]
    F --> G["Calculate loss"]
    G --> H["Check for NaN loss"]
    H --> I["Backward pass"]
    I --> J["Apply gradient clipping if configured"]
    J --> K["Optimizer step"]
    K --> L["Track total loss"]
    L --> M{"More\nbatches?"}
    M -->|Yes| D
    M -->|No| N["Return total loss"]
```

The trainer uses a gradient scaler for mixed precision training when enabled, which helps reduce memory usage and increase training speed on compatible hardware.

Sources: [recbole/trainer/trainer.py:203-270](recbole/trainer/trainer.py:203-270)

## Evaluation Process

The evaluation process is handled by the `evaluate()` method in the `Trainer` class. It evaluates the model on evaluation data and returns metrics like recall, precision, NDCG, etc.

```mermaid
flowchart TD
    A["evaluate(eval_data)"] --> B{"Load best model\nif specified"}
    B --> C["Set model to evaluation mode"]
    C --> D{"FullSortEvalDataLoader?"}
    D -->|Yes| E["Use _full_sort_batch_eval()"]
    D -->|No| F["Use _neg_sample_batch_eval()"]
    E --> G["Process evaluation batches"]
    F --> G
    G --> H["Collect evaluation metrics"]
    H --> I["Return evaluation results"]
```

The evaluation process supports two main modes:
1. **Full sort evaluation**: Ranks all items for each user
2. **Negative sampling evaluation**: Evaluates the model on a subset of negative items

Sources: [recbole/trainer/trainer.py:561-630](recbole/trainer/trainer.py:561-630)

## Specialized Trainers

RecBole provides specialized trainers for different types of recommendation models:

### Knowledge-based Trainers

Knowledge-based trainers handle models that incorporate knowledge graphs:

#### KGTrainer

`KGTrainer` is designed for knowledge-aware recommendation methods. It alternates between training the recommendation task and the knowledge graph task.

```python
class KGTrainer(Trainer):
    def __init__(self, config, model):
        # Initialize with configuration and model
        self.train_rec_step = config["train_rec_step"]
        self.train_kg_step = config["train_kg_step"]
        
    def _train_epoch(self, train_data, epoch_idx, loss_func=None, show_progress=False):
        # Alternate between recommendation task and knowledge graph task
```

Sources: [recbole/trainer/trainer.py:675-710](recbole/trainer/trainer.py:675-710)

#### KGATTrainer

`KGATTrainer` is specifically designed for the KGAT (Knowledge Graph Attention Network) model.

```python
class KGATTrainer(Trainer):
    def __init__(self, config, model):
        # Initialize with configuration and model
        
    def _train_epoch(self, train_data, epoch_idx, loss_func=None, show_progress=False):
        # Train recommendation system part
        # Train knowledge graph part
        # Update attention matrix
```

Sources: [recbole/trainer/trainer.py:713-742](recbole/trainer/trainer.py:713-742)

#### MKRTrainer

`MKRTrainer` is designed for MKR (Multi-task feature learning for Knowledge graph enhanced Recommendation).

```python
class MKRTrainer(Trainer):
    def __init__(self, config, model):
        # Initialize with configuration and model
        self.kge_interval = config["kge_interval"]
        
    def _train_epoch(self, train_data, epoch_idx, loss_func=None, show_progress=False):
        # Train recommendation system part
        # Train knowledge graph part periodically
```

Sources: [recbole/trainer/trainer.py:838-869](recbole/trainer/trainer.py:838-869)

### Pretraining Trainers

Pretraining trainers support models that require a pretraining phase:

#### PretrainTrainer

`PretrainTrainer` provides a generic implementation for pretraining models.

```python
class PretrainTrainer(Trainer):
    def __init__(self, config, model):
        # Initialize with configuration and model
        self.pretrain_epochs = self.config["pretrain_epochs"]
        self.save_step = self.config["save_step"]
        
    def save_pretrained_model(self, epoch, saved_model_file):
        # Save pretrained model
        
    def pretrain(self, train_data, verbose=True, show_progress=False):
        # Pretrain the model
```

Sources: [recbole/trainer/trainer.py:745-805](recbole/trainer/trainer.py:745-805)

#### S3RecTrainer

`S3RecTrainer` is designed for S3Rec (Self-Supervised Learning for Sequential Recommendation).

```python
class S3RecTrainer(PretrainTrainer):
    def __init__(self, config, model):
        # Initialize with configuration and model
        
    def fit(self, train_data, valid_data=None, verbose=True, saved=True, show_progress=False, callback_fn=None):
        # Pretrain or finetune based on the model's train_stage
```

Sources: [recbole/trainer/trainer.py:808-836](recbole/trainer/trainer.py:808-836)

### Other Specialized Trainers

#### TraditionalTrainer

`TraditionalTrainer` is designed for traditional recommendation models like ItemKNN and PopRec, which often require only one epoch of training.

```python
class TraditionalTrainer(Trainer):
    def __init__(self, config, model):
        # Initialize with configuration and model
        self.epochs = 1  # Set the epoch to 1 for memory-based models
```

Sources: [recbole/trainer/trainer.py:872-878](recbole/trainer/trainer.py:872-878)

#### DecisionTreeTrainer

`DecisionTreeTrainer` is designed for decision tree-based recommendation models.

```python
class DecisionTreeTrainer(AbstractTrainer):
    def __init__(self, config, model):
        # Initialize with configuration and model
        # Different setup from regular Trainer
```

Sources: [recbole/trainer/trainer.py:880-921](recbole/trainer/trainer.py:880-921)

## Trainer Interaction with Data Module

Trainers interact with RecBole's data module through various dataloader classes. Here's an illustration of the interaction:

```mermaid
sequenceDiagram
    participant Trainer
    participant DataLoader
    participant Dataset
    participant Model
    
    Trainer->>Dataset: create_dataset(config)
    Dataset->>Dataset: _from_scratch()
    Dataset->>Dataset: build()
    Trainer->>DataLoader: data_preparation(config, dataset)
    Note over DataLoader: Creates train, valid, test dataloaders
    
    loop For each epoch
        Trainer->>DataLoader: Get batch
        DataLoader->>Trainer: Return data batch
        Trainer->>Model: Forward pass & calculate loss
        Model->>Trainer: Return loss
        Trainer->>Model: Backward pass & parameter update
    end
    
    Trainer->>DataLoader: Get validation data
    DataLoader->>Trainer: Return validation batches
    Trainer->>Model: Evaluate model
    Model->>Trainer: Return predictions
    Trainer->>Trainer: Calculate metrics
```

Sources: [recbole/data/utils.py:28-378](recbole/data/utils.py:28-378), [recbole/data/dataloader/general_dataloader.py:26-289](recbole/data/dataloader/general_dataloader.py:26-289)

## Configuration Options for Training

RecBole's trainers are highly configurable through a variety of parameters. Here's a summary of key training configuration options:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `epochs` | Number of training epochs | 300 |
| `train_batch_size` | Training batch size | 2048 |
| `learner` | Optimizer ('adam', 'sgd', 'adagrad', etc.) | 'adam' |
| `learning_rate` | Learning rate | 0.001 |
| `train_neg_sample_args` | Negative sampling configuration | See below |
| `eval_step` | Number of epochs before evaluation | 1 |
| `stopping_step` | Early stopping threshold | 10 |
| `clip_grad_norm` | Gradient clipping configuration | None |
| `weight_decay` | L2 regularization weight | 0.0 |
| `enable_amp` | Enable mixed precision training | False |
| `enable_scaler` | Use gradient scaler for mixed precision | False |

The `train_neg_sample_args` parameter has several sub-options:
- `distribution`: Distribution of negative samples ('uniform' or 'popularity')
- `sample_num`: Number of negative samples
- `dynamic`: Whether to use dynamic negative sampling
- `candidate_num`: Number of candidate negative items for dynamic sampling

Sources: [recbole/properties/overall.yaml:20-38](recbole/properties/overall.yaml:20-38), [recbole/config/configurator.py:517-526](recbole/config/configurator.py:517-526)

## Model Training Workflow

Let's visualize the overall workflow of model training in RecBole:

```mermaid
flowchart TD
    A["Configuration\n(Config object)"] --> B["Dataset Creation\n(create_dataset)"]
    B --> C["Data Preparation\n(data_preparation)"]
    C --> D["Model Initialization"]
    D --> E["Trainer Initialization"]
    E --> F["Model Training\n(trainer.fit)"]
    F --> G["Model Evaluation\n(trainer.evaluate)"]
    
    subgraph Training Process
        F1["For each epoch"]
        F2["Process batches"]
        F3["Compute loss"]
        F4["Update parameters"]
        F5["Evaluate if needed"]
        F6["Save checkpoint"]
        
        F1 --> F2 --> F3 --> F4 --> F5 --> F6 --> F1
    end
    
    F --> Training Process
```

Sources: [recbole/trainer/trainer.py:404-519](recbole/trainer/trainer.py:404-519), [docs/source/get_started/quick_start.rst:1-23](docs/source/get_started/quick_start.rst:1-23)

## Summary

RecBole provides a comprehensive set of trainer classes to handle the training and evaluation of various types of recommendation models. The `AbstractTrainer` defines the core interface, while the `Trainer` class implements the standard training loop. Specialized trainers extend this functionality for specific model types like knowledge-based models, pretraining models, and traditional models.

The training process involves iterating through epochs, processing batches of data, computing losses, updating parameters, evaluating the model, and applying early stopping when necessary. The trainers interact with the data module through dataloaders and with models through a consistent interface.

By understanding the trainer classes in RecBole, developers can effectively train and evaluate recommendation models, and extend the framework with new training methods as needed.

---

# Page: Training Configuration

# Training Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/asset/hyper_tuning.png](docs/source/asset/hyper_tuning.png)
- [docs/source/developer_guide/customize_dataloaders.rst](docs/source/developer_guide/customize_dataloaders.rst)
- [docs/source/developer_guide/customize_samplers.rst](docs/source/developer_guide/customize_samplers.rst)
- [docs/source/developer_guide/customize_trainers.rst](docs/source/developer_guide/customize_trainers.rst)
- [docs/source/get_started/quick_start.rst](docs/source/get_started/quick_start.rst)
- [docs/source/user_guide/config/data_settings.rst](docs/source/user_guide/config/data_settings.rst)
- [docs/source/user_guide/config/environment_settings.rst](docs/source/user_guide/config/environment_settings.rst)
- [docs/source/user_guide/config/training_settings.rst](docs/source/user_guide/config/training_settings.rst)
- [docs/source/user_guide/config_settings.rst](docs/source/user_guide/config_settings.rst)
- [docs/source/user_guide/data/dataset_download.rst](docs/source/user_guide/data/dataset_download.rst)
- [docs/source/user_guide/data/interaction.rst](docs/source/user_guide/data/interaction.rst)
- [docs/source/user_guide/data/label_of_data.rst](docs/source/user_guide/data/label_of_data.rst)
- [docs/source/user_guide/data_intro.rst](docs/source/user_guide/data_intro.rst)
- [docs/source/user_guide/usage/parameter_tuning.rst](docs/source/user_guide/usage/parameter_tuning.rst)
- [recbole/properties/dataset/ml-100k.yaml](recbole/properties/dataset/ml-100k.yaml)
- [recbole/properties/dataset/sample.yaml](recbole/properties/dataset/sample.yaml)
- [recbole/utils/argument_list.py](recbole/utils/argument_list.py)
- [tests/model/test_model.yaml](tests/model/test_model.yaml)

</details>



This page documents the training configuration parameters in RecBole and explains how they affect the model training process. Training configuration consists of parameters that control aspects like training epochs, batch size, optimization methods, learning rates, and evaluation strategies.

For information about dataset configuration, see [Dataset Configuration](#2.4). For information about model configuration, see [Model Module](#3).

## Training Configuration Parameters

Training configuration parameters in RecBole can be categorized into several groups: basic training parameters, optimizer parameters, evaluation parameters, and negative sampling parameters.

### Basic Training Parameters

- **epochs**: The number of training epochs. Default is 300.
- **train_batch_size**: The training batch size. Default is 2048.
- **loss_decimal_place**: The decimal place of training loss. Default is 4.

### Optimizer Parameters

- **learner**: The name of the optimizer. Default is 'adam'. Options include ['adam', 'sgd', 'adagrad', 'rmsprop', 'sparse_adam'].
- **learning_rate**: The learning rate for optimization. Default is 0.001.
- **weight_decay**: The weight decay (L2 penalty). Default is 0.0.
- **clip_grad_norm**: Configuration for gradient clipping. Default is None.
- **require_pow**: Whether to perform power operation in EmbLoss. Default is False.
- **enable_amp**: Whether to use mixed precision training. Default is False.
- **enable_scaler**: Whether to use GradScaler with mixed precision training. Default is False.

### Evaluation Parameters

- **eval_step**: Number of training epochs before evaluation on validation set. A value less than 1 skips validation. Default is 1.
- **stopping_step**: Threshold for validation-based early stopping. Default is 10.

### Negative Sampling Parameters

Negative sampling is configured via the `train_neg_sample_args` parameter, which is a dictionary with the following keys:

- **distribution**: Distribution of negative items in sampling pools. Options are 'uniform' (default) or 'popularity'.
- **sample_num**: Number of negative samples per positive sample. Default is 1.
- **dynamic**: Whether to use dynamic negative sampling. Default is False.
- **candidate_num**: Number of candidate negative items for dynamic sampling. Default is 0.

Sources: 
- [recbole/utils/argument_list.py:23-31]()
- [docs/source/user_guide/config/training_settings.rst:1-32]()

## Training Configuration in System Architecture

Title: Training Configuration in RecBole System Architecture

```mermaid
graph TD
    A["Configuration System"] --> B["Training Configuration"]
    B --> C["Trainer Module"]
    B --> D["Model Module"]
    C --> E["Training Process"]
    C --> F["Evaluation Process"]
    G["Data Module"] --> C
    D --> C
    
    subgraph "Training Configuration Parameters"
        B1["Basic Parameters"]
        B2["Optimizer Parameters"]
        B3["Evaluation Parameters"]
        B4["Negative Sampling Parameters"]
    end
    
    B --> B1
    B --> B2
    B --> B3
    B --> B4
```

Sources: 
- [recbole/utils/argument_list.py:23-31]()
- [docs/source/user_guide/config/training_settings.rst:1-32]()
- [docs/source/user_guide/config_settings.rst:1-32]()

## Training Configuration Flow

Title: Training Configuration Flow in RecBole

```mermaid
sequenceDiagram
    participant User
    participant Config
    participant Trainer
    participant Model
    participant DataLoader
    
    User->>Config: Set training parameters
    Config->>Trainer: Initialize with parameters
    Trainer->>Model: Pass learning parameters
    Trainer->>DataLoader: Set batch size and negative sampling
    
    loop Training Loop
        Trainer->>DataLoader: Get batch with negative samples
        DataLoader->>Trainer: Return batch
        Trainer->>Model: Forward pass
        Model->>Trainer: Return predictions
        Trainer->>Model: Calculate loss
        Model->>Trainer: Return loss
        Trainer->>Model: Update parameters
        
        alt Evaluation Step
            Trainer->>Trainer: Evaluate every eval_step epochs
            Trainer->>Trainer: Check early stopping
        end
    end
```

Sources:
- [docs/source/developer_guide/customize_trainers.rst:1-203]()
- [docs/source/user_guide/config/training_settings.rst:1-32]()

## Setting Training Configuration

Training configuration can be set through:

1. **YAML Configuration Files**: Create a `.yaml` file with training configuration parameters.
2. **Command Line Arguments**: Pass training arguments directly via the command line.
3. **Configuration API**: Set configuration programmatically through the `Config` class.

### Example YAML Configuration

```yaml
# Basic training parameters
epochs: 500
train_batch_size: 1024
loss_decimal_place: 4

# Optimizer parameters
learner: adam
learning_rate: 0.0005
weight_decay: 0.0001

# Evaluation parameters
eval_step: 1
stopping_step: 10

# Negative sampling parameters
train_neg_sample_args:
  distribution: popularity
  sample_num: 5
  dynamic: True
  candidate_num: 100
```

### Command Line Arguments

```bash
python run_recbole.py --model=BPR --dataset=ml-100k --epochs=500 --learning_rate=0.0005 --train_batch_size=1024
```

Sources:
- [docs/source/user_guide/config_settings.rst:1-32]()
- [recbole/properties/dataset/sample.yaml:1-57]()
- [tests/model/test_model.yaml:1-48]()

## Negative Sampling Configuration

Negative sampling is a critical aspect of training recommendation models on implicit feedback data. In RecBole, negative sampling is configured through the `train_neg_sample_args` parameter.

Title: Negative Sampling Configuration Flow

```mermaid
graph TD
    A["train_neg_sample_args"] --> B["Distribution"]
    A --> C["Sample Number"]
    A --> D["Dynamic Sampling"]
    A --> E["Candidate Number"]
    
    B --> B1["uniform"] 
    B --> B2["popularity"]
    
    D --> D1["True: Dynamic sampling"]
    D --> D2["False: Static sampling"]
    
    subgraph "Sampling Process"
        F["DataLoader"] --> G["Sample Negative Items"]
        G --> H["Create Training Batch"]
        H --> I["Feed to Model"]
    end
    
    A -->|"Configures"| G
```

Sources:
- [docs/source/user_guide/config/training_settings.rst:11-19]()
- [docs/source/user_guide/data/label_of_data.rst:71-87]()
- [docs/source/developer_guide/customize_samplers.rst:1-175]()

## Advanced Training Configurations

### Hyperparameter Tuning

RecBole supports automatic hyperparameter tuning for training configuration using either Hyperopt or Ray. This allows for efficient optimization of training parameters like learning rate, batch size, and negative sampling configuration.

Example hyperparameter tuning configuration file (`model.hyper`):

```
learning_rate loguniform -8,0
train_batch_size choice [64,128,256,512,1024]
train_neg_sample_args.sample_num choice [1,3,5]
```

Running hyperparameter tuning:

```bash
python run_hyper.py --config_files=[config_files] --params_file=model.hyper --output_file=tuning_results.result
```

The hyperparameter tuning process will test different combinations of parameters to find the optimal configuration for your model and dataset.

### Mixed Precision Training

Mixed precision training can significantly speed up training by performing operations in half-precision format while maintaining model accuracy. To enable mixed precision training in RecBole:

```yaml
enable_amp: True
enable_scaler: True
```

Note: Mixed precision training is not compatible with all models, particularly those with very large loss values or those that use sparse matrix operations. As mentioned in the documentation, models like Caser, CDAE, and DIEN may experience overflow issues, and models that use `torch.sparse.mm` (including NGCF, DMF, GCMC, LightGCN, NCL, SGL, SpectralCF, and KGAT) cannot be trained with mixed precision.

Sources:
- [docs/source/user_guide/usage/parameter_tuning.rst:1-267]()
- [docs/source/developer_guide/customize_trainers.rst:107-177]()

---

# Page: Hyperparameter Tuning

# Hyperparameter Tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/asset/hyper_tuning.png](docs/source/asset/hyper_tuning.png)
- [docs/source/developer_guide/customize_dataloaders.rst](docs/source/developer_guide/customize_dataloaders.rst)
- [docs/source/developer_guide/customize_samplers.rst](docs/source/developer_guide/customize_samplers.rst)
- [docs/source/developer_guide/customize_trainers.rst](docs/source/developer_guide/customize_trainers.rst)
- [docs/source/get_started/quick_start.rst](docs/source/get_started/quick_start.rst)
- [docs/source/user_guide/config/environment_settings.rst](docs/source/user_guide/config/environment_settings.rst)
- [docs/source/user_guide/config/training_settings.rst](docs/source/user_guide/config/training_settings.rst)
- [docs/source/user_guide/data/dataset_download.rst](docs/source/user_guide/data/dataset_download.rst)
- [docs/source/user_guide/data/interaction.rst](docs/source/user_guide/data/interaction.rst)
- [docs/source/user_guide/data/label_of_data.rst](docs/source/user_guide/data/label_of_data.rst)
- [docs/source/user_guide/data_intro.rst](docs/source/user_guide/data_intro.rst)
- [docs/source/user_guide/usage/parameter_tuning.rst](docs/source/user_guide/usage/parameter_tuning.rst)
- [run_hyper.py](run_hyper.py)

</details>



Hyperparameter tuning is a critical component in RecBole that enables automatic optimization of model hyperparameters. This page documents how to define, configure, and execute hyperparameter tuning within the RecBole framework. For information about training configuration in general, see [Training Configuration](#4.2).

## Core Components and Architecture

The hyperparameter tuning system integrates with the rest of RecBole as illustrated in the following diagram:

```mermaid
graph TD
    A["HyperTuning Class"] --> B["objective_function"]
    B --> C["Config"]
    C --> D["Dataset"]
    C --> E["Model"]
    C --> F["Trainer"]
    F --> G["Evaluator"]
    
    H["Parameters File"] --> A
    I["Fixed Config Files"] --> B
    
    A --> J["Best Parameters"]
    A --> K["Export Results"]
    
    subgraph "Parameter Search"
        A --> L["Exhaustive Search"]
        A --> M["Random Search"]
        A --> N["Bayesian Optimization"]
        A --> O["Custom Algorithm"]
    end
```

Sources: [run_hyper.py:15-16](), [docs/source/user_guide/usage/parameter_tuning.rst:10-11]()

## Hyperparameter Tuning Tools

RecBole provides two primary tools for hyperparameter tuning:

| Tool | Description | Search Algorithms | Features |
|------|-------------|------------------|----------|
| **Hyperopt** | Python library for hyperparameter optimization | Exhaustive (grid), Random, Bayesian | Early stopping, Result export, Visualization |
| **Ray** | Distributed computing framework with tuning capabilities | Various schedulers (ASHA, etc.) | Distributed execution, GPU utilization, Advanced scheduling |

Sources: [docs/source/user_guide/usage/parameter_tuning.rst:4-5](), [run_hyper.py:23-42](), [run_hyper.py:45-105]()

## Parameter Space Specification

Parameter spaces are defined in a text file with a specific format:

```
parameter_name parameter_type parameter_range
```

RecBole supports four types of parameter ranges:

```mermaid
graph TD
    A["Parameter Types"] --> B["choice"]
    A --> C["uniform"]
    A --> D["loguniform"]
    A --> E["quniform"]
    
    B --> F["Select from options"]
    C --> G["Uniform distribution"]
    D --> H["Log-uniform distribution"]
    E --> I["Quantized uniform distribution"]
    
    F --> J["embedding_size choice [64,96,128]"]
    G --> K["learning_rate uniform 0.001,0.01"]
    D --> L["learning_rate loguniform -8,0"]
    E --> M["hidden_size quniform 64,256,64"]
```

The parameter type determines how values are sampled:

| Type | Format | Description |
|------|--------|-------------|
| choice | `parameter choice [value1,value2,...]` | Select from discrete options |
| uniform | `parameter uniform low,high` | Sample from uniform distribution between low and high |
| loguniform | `parameter loguniform low,high` | Sample from exp(uniform(low,high)) |
| quniform | `parameter quniform low,high,q` | Sample from round(uniform(low,high)/q)*q |

Example parameter file (`model.hyper`):
```
learning_rate loguniform -8,0
embedding_size choice [64,96,128]
mlp_hidden_size choice ['[64,64,64]','[128,128]']
```

**Note:** For list parameters using the choice type, the inner lists must be quoted (e.g., `'[64,64,64]'`).

Sources: [docs/source/user_guide/usage/parameter_tuning.rst:70-95]()

## Using Hyperopt

To use Hyperopt for parameter tuning, follow these steps:

1. Create a `HyperTuning` instance with your configuration:

```python
from recbole.trainer import HyperTuning
from recbole.quick_start import objective_function

hp = HyperTuning(
    objective_function=objective_function,
    algo='exhaustive',  # or 'random', 'bayes'
    early_stop=10,
    max_evals=100,
    params_file='model.hyper',
    fixed_config_file_list=['example.yaml']
)
```

2. Run the hyperparameter tuning process:

```python
hp.run()
hp.export_result(output_file='hyper_example.result')
print('best params: ', hp.best_params)
print('best result: ')
print(hp.params2result[hp.params2str(hp.best_params)])
```

Or use the command-line interface:

```bash
python run_hyper.py --config_files=example.yaml --params_file=model.hyper --output_file=hyper_example.result --tool=Hyperopt
```

Sources: [docs/source/user_guide/usage/parameter_tuning.rst:9-47](), [docs/source/user_guide/usage/parameter_tuning.rst:105-124](), [run_hyper.py:23-42]()

## Using Ray

Ray provides more advanced tuning capabilities with distributed execution:

1. Initialize Ray and define parameter spaces:

```python
import ray
from ray import tune
from ray.tune.schedulers import ASHAScheduler

ray.init()
config = {
    'embedding_size': tune.choice([64, 96, 128]),
    'learning_rate': tune.loguniform(math.exp(-8), math.exp(0))
}
```

2. Define a scheduler and run the tuning process:

```python
scheduler = ASHAScheduler(
    metric="recall@10",
    mode="max",
    max_t=10,
    grace_period=1,
    reduction_factor=2
)

result = tune.run(
    tune.with_parameters(objective_function, config_file_list=config_file_list),
    config=config,
    num_samples=5,
    log_to_file=output_file,
    scheduler=scheduler,
    local_dir=local_dir,
    resources_per_trial={"gpu": 1}
)

best_trial = result.get_best_trial("recall@10", "max", "last")
print("best params: ", best_trial.config)
print("best result: ", best_trial.last_result)
```

Or use the command-line interface:

```bash
python run_hyper.py --config_files=example.yaml --params_file=model.hyper --output_file=hyper_example.result --tool=Ray
```

**Important:** When using Ray, you must set the absolute path of the dataset in the config file because Ray changes the working directory.

Sources: [docs/source/user_guide/usage/parameter_tuning.rst:167-211](), [run_hyper.py:45-105]()

## Tuning Workflow

The hyperparameter tuning process in RecBole follows this general workflow:

```mermaid
sequenceDiagram
    participant HP as HyperTuning
    participant ObjFn as objective_function
    participant Config as Config
    participant Model as Model
    participant Trainer as Trainer
    participant Eval as Evaluator
    
    HP->>HP: Initialize with params_file
    
    loop For each parameter combination
        HP->>ObjFn: Run with current parameters
        ObjFn->>Config: Create config
        Config->>Model: Initialize model
        Config->>Trainer: Initialize trainer
        Trainer->>Model: Train model
        Trainer->>Eval: Evaluate model
        Eval->>Trainer: Return metrics
        Trainer->>ObjFn: Return results
        ObjFn->>HP: Return evaluation score
        HP->>HP: Log results
    end
    
    HP->>HP: Select best parameters
    HP->>HP: Export results
```

Sources: [docs/source/user_guide/usage/parameter_tuning.rst:22-48](), [run_hyper.py:29-42]()

## Example Output

The hyperparameter tuning process produces detailed logs of each parameter combination and its performance:

```
running_parameters:
{'embedding_size': 128, 'learning_rate': 0.005}
current best valid score: 0.3795
current best valid result:
{'recall@10': 0.2008, 'mrr@10': 0.3795, 'ndcg@10': 0.2151, 'hit@10': 0.7306, 'precision@10': 0.1466}
current test result:
{'recall@10': 0.2186, 'mrr@10': 0.4388, 'ndcg@10': 0.2591, 'hit@10': 0.7381, 'precision@10': 0.1784}

...

best params:  {'embedding_size': 64, 'learning_rate': 0.001}
best result: {
    'best_valid_result': {'recall@10': 0.2169, 'mrr@10': 0.4005, 'ndcg@10': 0.235, 'hit@10': 0.7582, 'precision@10': 0.1598}
    'test_result': {'recall@10': 0.2368, 'mrr@10': 0.4519, 'ndcg@10': 0.2768, 'hit@10': 0.7614, 'precision@10': 0.1901}
}
```

RecBole also generates an HTML visualization file showing the progression of hyperparameter search.

Sources: [docs/source/user_guide/usage/parameter_tuning.rst:145-159](), [docs/source/user_guide/usage/parameter_tuning.rst:161-163]()

## Commonly Tuned Parameters

Some important parameters that are frequently tuned:

| Parameter | Type | Description |
|-----------|------|-------------|
| learning_rate | float | Controls step size in optimization |
| embedding_size | int | Dimensionality of embedding vectors |
| hidden_size | int/list | Size of hidden layers in neural networks |
| dropout_prob | float | Probability of dropping neurons during training |
| weight_decay | float | L2 regularization strength |
| n_layers | int | Number of layers in network architectures |

Sources: [docs/source/user_guide/config/training_settings.rst:4-32]()

## Tips for Effective Tuning

1. **Start with important parameters**: Begin by tuning learning rate and embedding size before moving to more specialized parameters.

2. **Use appropriate ranges**: For learning rates, logarithmic scales (loguniform) are often more effective than linear scales.

3. **Consider computational resources**: Exhaustive search can be expensive; use random or Bayesian search for large parameter spaces.

4. **Leverage early stopping**: Set a reasonable `early_stop` value to avoid wasting computation on unpromising parameter combinations.

5. **For distributed tuning with Ray**: Set the absolute path to your dataset as Ray changes the working directory.

Sources: [docs/source/user_guide/usage/parameter_tuning.rst:228-231]()

---

# Page: Evaluation Module

# Evaluation Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recbole/config/configurator.py](recbole/config/configurator.py)
- [recbole/data/dataloader/abstract_dataloader.py](recbole/data/dataloader/abstract_dataloader.py)
- [recbole/data/dataloader/general_dataloader.py](recbole/data/dataloader/general_dataloader.py)
- [recbole/data/dataloader/knowledge_dataloader.py](recbole/data/dataloader/knowledge_dataloader.py)
- [recbole/data/dataloader/user_dataloader.py](recbole/data/dataloader/user_dataloader.py)
- [recbole/data/dataset/dataset.py](recbole/data/dataset/dataset.py)
- [recbole/data/dataset/kg_dataset.py](recbole/data/dataset/kg_dataset.py)
- [recbole/data/dataset/sequential_dataset.py](recbole/data/dataset/sequential_dataset.py)
- [recbole/data/interaction.py](recbole/data/interaction.py)
- [recbole/data/utils.py](recbole/data/utils.py)
- [recbole/evaluator/__init__.py](recbole/evaluator/__init__.py)
- [recbole/evaluator/base_metric.py](recbole/evaluator/base_metric.py)
- [recbole/evaluator/collector.py](recbole/evaluator/collector.py)
- [recbole/evaluator/evaluator.py](recbole/evaluator/evaluator.py)
- [recbole/evaluator/metrics.py](recbole/evaluator/metrics.py)
- [recbole/evaluator/register.py](recbole/evaluator/register.py)
- [recbole/evaluator/utils.py](recbole/evaluator/utils.py)
- [recbole/properties/overall.yaml](recbole/properties/overall.yaml)
- [recbole/sampler/sampler.py](recbole/sampler/sampler.py)
- [recbole/trainer/trainer.py](recbole/trainer/trainer.py)
- [recbole/utils/case_study.py](recbole/utils/case_study.py)
- [tests/metrics/test_loss_metrics.py](tests/metrics/test_loss_metrics.py)
- [tests/metrics/test_topk_metrics.py](tests/metrics/test_topk_metrics.py)

</details>



The Evaluation Module in RecBole is responsible for assessing the performance of recommendation models. It provides a comprehensive set of evaluation metrics, a flexible data collection system, and an extensible architecture to support various recommendation scenarios. This page explains the components, workflow, and configuration options of the evaluation module.

## Overview of the Evaluation Architecture

The evaluation module in RecBole consists of several interconnected components that work together to perform model evaluation:

```mermaid
graph TD
    subgraph "Evaluation Module"
        A["Evaluator"] --> B["Metrics"]
        A --> C["Collector"]
        C --> D["DataStruct"]
        E["Register"] --> C
        B --> F["TopkMetric"]
        B --> G["LossMetric"]
        F --> F1["Hit, NDCG, Recall, etc."]
        G --> G1["RMSE, MAE, AUC, etc."]
    end
    
    T["Trainer"] --> A
    M["Model"] --> C
    DL["DataLoader"] --> C
```

The architecture consists of:

1. **Evaluator**: Orchestrates the evaluation process
2. **Collector**: Gathers necessary data from model and dataloader
3. **Register**: Determines what data needs to be collected based on metrics
4. **DataStruct**: Stores collected data for metric calculation
5. **Metrics**: Implements different evaluation metrics

Sources: [recbole/evaluator/evaluator.py:16-41](), [recbole/evaluator/collector.py:61-242](), [recbole/evaluator/register.py:68-94](), [recbole/evaluator/base_metric.py:19-42]()

## Evaluation Workflow

The following diagram illustrates the workflow of the evaluation process in RecBole:

```mermaid
sequenceDiagram
    participant Trainer
    participant Evaluator
    participant Collector
    participant Model
    participant Dataloader
    
    Trainer->>Collector: eval_collector.data_collect(train_data)
    Note over Collector: Collect general dataset info
    
    Trainer->>+Evaluator: evaluate(eval_data)
    Evaluator->>+Model: Set to eval mode
    Model-->>-Evaluator: Ready for evaluation
    
    loop For each batch in eval_data
        Evaluator->>+Dataloader: Get batch
        Dataloader-->>-Evaluator: Return batch data
        Evaluator->>+Model: Predict
        Model-->>-Evaluator: Return scores
        Evaluator->>Collector: eval_batch_collect(scores, interaction)
        Note over Collector: Collect batch evaluation data
    end
    
    Evaluator->>Collector: model_collect(model)
    Collector->>Evaluator: Return data_struct
    Evaluator->>Evaluator: Calculate metrics
    Evaluator-->>-Trainer: Return evaluation results
```

During evaluation:

1. The `Trainer` calls the `evaluate` method
2. The `Evaluator` collects predictions from the model for each batch
3. The `Collector` gathers necessary data for metric calculation
4. The `Evaluator` calculates metrics using the collected data
5. Results are returned to the `Trainer`

Sources: [recbole/trainer/trainer.py:562-630](), [recbole/evaluator/evaluator.py:27-41](), [recbole/evaluator/collector.py:79-242]()

## Key Components

### Evaluator

The `Evaluator` class is the central component that orchestrates the evaluation process. It takes a configuration object specifying which metrics to calculate and calculates these metrics using the data collected by the `Collector`.

```python
# Creating an evaluator
evaluator = Evaluator(config)

# Evaluating model performance
results = evaluator.evaluate(data_object)
```

The `evaluate` method returns an ordered dictionary of metric values, such as `{'hit@10': 0.3153, 'ndcg@10': 0.1561}`.

Sources: [recbole/evaluator/evaluator.py:16-41]()

### Collector

The `Collector` is responsible for collecting data needed for evaluation metrics. It interfaces with the model, dataset, and dataloader to gather necessary information, which is stored in a `DataStruct` object.

```mermaid
graph TD
    subgraph "Collector"
        A1["data_collect()"] --> D1
        A2["eval_batch_collect()"] --> D1
        A3["model_collect()"] --> D1
        A4["get_data_struct()"] --> D1
    end
    
    D1["DataStruct"] --> |"Contains"| D2["rec.items"]
    D1 --> |"Contains"| D3["rec.topk"]
    D1 --> |"Contains"| D4["rec.meanrank"]
    D1 --> |"Contains"| D5["rec.score"]
    D1 --> |"Contains"| D6["data.label"]
    
    R["Register"] --> |"Determines what to collect"| A1
    R --> |"Determines what to collect"| A2
    R --> |"Determines what to collect"| A3
```

The `Collector`:
- Collects dataset information through `data_collect`
- Collects batch evaluation data through `eval_batch_collect`
- Collects model-related data through `model_collect`
- Provides the collected data through `get_data_struct`

Sources: [recbole/evaluator/collector.py:61-242]()

### Register

The `Register` class determines what data needs to be collected based on the metrics being used. It tracks "metric needs" - required data for each metric - and informs the `Collector` what to collect.

```python
# Example of metric needs
metrics_dict = {
    'hit': ['rec.topk'],
    'ndcg': ['rec.topk', 'rec.meanrank'],
    'auc': ['rec.score', 'data.label']
}
```

Sources: [recbole/evaluator/register.py:68-94]()

### Metrics

RecBole's evaluation module implements various metrics for evaluating recommendation models, categorized into:

1. **TopK Metrics**: Evaluate ranking performance
2. **Loss Metrics**: Evaluate prediction accuracy

#### TopK Metrics

TopK metrics evaluate the quality of the top-K recommendations:

| Metric | Description | Formula |
|--------|-------------|---------|
| Hit | Whether at least one relevant item appears in the top-K list | $\mathrm{HR@K} = \frac{1}{\|U\|}\sum_{u \in U} \delta(\hat{R}(u) \cap R(u) \neq \emptyset)$ |
| NDCG | Normalized Discounted Cumulative Gain | $\mathrm{NDCG@K} = \frac{1}{\|U\|}\sum_{u \in U} \frac{\sum_{i=1}^{K} \delta(i \in R(u)) / \log_2(i+1)}{\sum_{i=1}^{\min(|R(u)|, K)} 1 / \log_2(i+1)}$ |
| MRR | Mean Reciprocal Rank | $\mathrm{MRR@K} = \frac{1}{\|U\|}\sum_{u \in U} \frac{1}{\min\{rank_u, K\}}$ |
| Precision | Proportion of relevant items among the top-K items | $\mathrm{Precision@K} = \frac{1}{\|U\|}\sum_{u \in U} \frac{\|\hat{R}(u) \cap R(u)\|}{K}$ |
| Recall | Proportion of relevant items that are recommended | $\mathrm{Recall@K} = \frac{1}{\|U\|}\sum_{u \in U} \frac{\|\hat{R}(u) \cap R(u)\|}{|R(u)|}$ |
| MAP | Mean Average Precision | $\mathrm{MAP@K} = \frac{1}{\|U\|}\sum_{u \in U} \frac{\sum_{j=1}^{K} P(j) \times rel(j)}{\min(|R(u)|, K)}$ |

#### Loss Metrics

Loss metrics evaluate the accuracy of predicted scores:

| Metric | Description | Formula |
|--------|-------------|---------|
| RMSE | Root Mean Square Error | $\mathrm{RMSE} = \sqrt{\frac{1}{|S|} \sum_{(u, i) \in S}(\hat{r}_{ui}-r_{ui})^{2}}$ |
| MAE | Mean Absolute Error | $\mathrm{MAE} = \frac{1}{|S|} \sum_{(u, i) \in S}|\hat{r}_{ui}-r_{ui}|$ |
| AUC | Area Under the ROC Curve | Area under the curve of TPR vs. FPR |
| LogLoss | Logarithmic Loss | $\mathrm{LogLoss} = -\frac{1}{|S|} \sum_{(u, i) \in S} (r_{ui} \log(\hat{r}_{ui}) + (1 - r_{ui}) \log(1 - \hat{r}_{ui}))$ |

Sources: [recbole/evaluator/metrics.py:39-428](), [recbole/evaluator/base_metric.py:44-117]()

## Evaluation Data Processing

The evaluation module processes two types of evaluation data:

1. **Full-sort evaluation**: Ranks all items for each user
2. **Negative sampling evaluation**: Evaluates only on a subset of negative items

```mermaid
graph TD
    subgraph "Evaluation Dataloader"
        A["FullSortEvalDataLoader"] --> B["Evaluates all items"]
        C["NegSampleEvalDataLoader"] --> D["Evaluates sampled negatives"]
    end
    
    E["Trainer._full_sort_batch_eval()"] --> A
    F["Trainer._neg_sample_batch_eval()"] --> C
    
    A --> G["Collector.eval_batch_collect()"]
    C --> G
    
    G --> H["DataStruct"]
    H --> I["Evaluator.evaluate()"]
```

The process for full-sort evaluation:
1. For each user, compute scores for all items
2. Mask items that the user has interacted with
3. Rank items based on scores
4. Calculate metrics based on the ranks

The process for negative sampling evaluation:
1. For each positive interaction, sample negative items
2. Compute scores for both positive and negative items
3. Rank items based on scores
4. Calculate metrics based on the ranks

Sources: [recbole/data/dataloader/general_dataloader.py:184-288](), [recbole/trainer/trainer.py:521-560]()

## Evaluation Configuration

The evaluation module can be configured through the RecBole config system. Key configuration parameters include:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `metrics` | List of metrics to compute | `["Recall", "MRR", "NDCG", "Hit", "Precision"]` |
| `topk` | List of K values for TopK metrics | `[10]` |
| `valid_metric` | Metric used for early stopping | `MRR@10` |
| `eval_args` | Evaluation settings (split, mode, etc.) | See below |
| `metric_decimal_place` | Decimal precision for metrics | `4` |

Example configuration:

```yaml
# Metrics
metrics: ["Recall", "NDCG", "Hit"]
topk: [5, 10, 20]
valid_metric: NDCG@10

# Evaluation args
eval_args:
  split: {'RS': [0.8, 0.1, 0.1]}  # Random Split 80%, 10%, 10%
  order: RO  # Random Order
  group_by: user
  mode: {'valid': 'full', 'test': 'full'}  # Full-sort evaluation
```

The `eval_args.mode` parameter determines the evaluation mode:
- `full`: Full-sort evaluation (rank all items)
- `uni100`: Uniform negative sampling with 100 negative samples
- `pop100`: Popularity-based negative sampling with 100 negative samples

Sources: [recbole/properties/overall.yaml:40-52](), [recbole/config/configurator.py:440-567]()

## Integration with Training

The evaluation module is integrated with the training process in the `Trainer` class. During training, the model is periodically evaluated on the validation set, and early stopping is applied based on the validation metric.

```python
# Simplified evaluation flow in Trainer
def _valid_epoch(self, valid_data):
    valid_result = self.evaluate(valid_data, load_best_model=False)
    valid_score = calculate_valid_score(valid_result, self.valid_metric)
    return valid_score, valid_result

def fit(self, train_data, valid_data=None):
    for epoch_idx in range(self.epochs):
        # Training
        train_loss = self._train_epoch(train_data)
        
        # Evaluation
        if (epoch_idx + 1) % self.eval_step == 0:
            valid_score, valid_result = self._valid_epoch(valid_data)
            
            # Early stopping
            self.best_valid_score, self.cur_step, stop_flag, update_flag = early_stopping(
                valid_score, self.best_valid_score, self.cur_step,
                max_step=self.stopping_step, bigger=self.valid_metric_bigger
            )
            
            # Save best model
            if update_flag:
                self._save_checkpoint(epoch_idx)
                self.best_valid_result = valid_result
            
            # Stop training if early stopping criterion is met
            if stop_flag:
                break
```

Sources: [recbole/trainer/trainer.py:272-288](), [recbole/trainer/trainer.py:404-519]()

## Example Usage

Here's a simple example of using the evaluation module to evaluate a model:

```python
# Initialize config, dataset, model
config = Config('BPR', 'ml-100k')
dataset = create_dataset(config)
train_data, valid_data, test_data = data_preparation(config, dataset)
model = BPR(config, train_data.dataset).to(config['device'])

# Train model
trainer = Trainer(config, model)
trainer.fit(train_data, valid_data)

# Evaluate on test set
test_result = trainer.evaluate(test_data)
print(test_result)
# Output: {'recall@10': 0.2513, 'mrr@10': 0.1234, 'ndcg@10': 0.1342, 'hit@10': 0.6532, 'precision@10': 0.0513}
```

## Advanced Features

### Significance Testing

RecBole supports statistical significance testing to compare different models using the `recbole.evaluator.significance_testing` module. This can be used to determine if the performance difference between two models is statistically significant.

### Custom Metrics

RecBole allows you to implement custom evaluation metrics by extending the `AbstractMetric`, `TopkMetric`, or `LossMetric` classes. A custom metric must implement the `calculate_metric` method and specify its `metric_need` and `metric_type` attributes.

Example of a custom metric:

```python
from recbole.evaluator.base_metric import TopkMetric
from recbole.utils import EvaluatorType

class CustomMetric(TopkMetric):
    metric_type = EvaluatorType.RANKING
    metric_need = ["rec.topk"]
    
    def __init__(self, config):
        super().__init__(config)
    
    def calculate_metric(self, dataobject):
        pos_index, _ = self.used_info(dataobject)
        result = self.metric_info(pos_index)
        metric_dict = self.topk_result("custom", result)
        return metric_dict
    
    def metric_info(self, pos_index):
        # Custom metric calculation
        result = pos_index.sum(axis=1) / pos_index.shape[1]
        return result
```

## Conclusion

The Evaluation Module in RecBole provides a comprehensive and flexible framework for evaluating recommendation models. It supports various metrics, evaluation protocols, and can be easily configured to suit different recommendation scenarios. The modular design allows for easy extension with custom metrics and evaluation protocols.

---

# Page: Evaluation Metrics

# Evaluation Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-package.yml](.github/workflows/python-package.yml)
- [docs/source/developer_guide/customize_metrics.rst](docs/source/developer_guide/customize_metrics.rst)
- [docs/source/user_guide/usage/case_study.rst](docs/source/user_guide/usage/case_study.rst)
- [docs/source/user_guide/usage/save_and_load_data_and_model.rst](docs/source/user_guide/usage/save_and_load_data_and_model.rst)
- [recbole/evaluator/__init__.py](recbole/evaluator/__init__.py)
- [recbole/evaluator/base_metric.py](recbole/evaluator/base_metric.py)
- [recbole/evaluator/collector.py](recbole/evaluator/collector.py)
- [recbole/evaluator/evaluator.py](recbole/evaluator/evaluator.py)
- [recbole/evaluator/metrics.py](recbole/evaluator/metrics.py)
- [recbole/evaluator/register.py](recbole/evaluator/register.py)
- [recbole/evaluator/utils.py](recbole/evaluator/utils.py)
- [recbole/utils/case_study.py](recbole/utils/case_study.py)
- [tests/config/run.sh](tests/config/run.sh)
- [tests/metrics/test_loss_metrics.py](tests/metrics/test_loss_metrics.py)
- [tests/metrics/test_topk_metrics.py](tests/metrics/test_topk_metrics.py)

</details>



This document details the evaluation metrics available in RecBole, explaining their mathematical definitions, implementation details, and usage. These metrics are essential for comparing the performance of different recommendation algorithms. For information about the evaluation process itself, see [Evaluation Process](#5.2).

## Metric System Architecture

RecBole's evaluation metric system consists of base metric classes, concrete metric implementations, and supporting components for data collection and metric registration.

### Class Hierarchy

The evaluation metrics in RecBole follow a well-defined class hierarchy:

```mermaid
classDiagram
    AbstractMetric <|-- TopkMetric
    AbstractMetric <|-- LossMetric
    AbstractMetric <|-- GAUC
    TopkMetric <|-- Hit
    TopkMetric <|-- MRR
    TopkMetric <|-- MAP
    TopkMetric <|-- Recall
    TopkMetric <|-- NDCG
    TopkMetric <|-- Precision
    LossMetric <|-- MAE
    LossMetric <|-- RMSE
    LossMetric <|-- LogLoss
    LossMetric <|-- AUC

    class AbstractMetric {
        +smaller: bool
        +decimal_place: int
        +calculate_metric(dataobject)
    }
    class TopkMetric {
        +metric_type: EvaluatorType.RANKING
        +metric_need: ["rec.topk"]
        +topk: list
        +used_info(dataobject)
        +topk_result(metric, value)
        +metric_info(pos_index, pos_len)
    }
    class LossMetric {
        +metric_type: EvaluatorType.VALUE
        +metric_need: ["rec.score", "data.label"]
        +used_info(dataobject)
        +output_metric(metric, dataobject)
        +metric_info(preds, trues)
    }
```

Sources: [recbole/evaluator/base_metric.py:19-138](), [recbole/evaluator/metrics.py:39-454]()

### Metric Registration and Data Collection

The evaluation system uses a registration mechanism to identify what data is needed for each metric:

```mermaid
graph TD
    A["Register"] -- "creates" --> B["Collector"]
    B -- "collects" --> C["DataStruct"]
    D["Evaluator"] -- "uses" --> A
    D -- "computes metrics using" --> C
    D -- "instantiates" --> E["Metric Classes"]
    E -- "calculate_metric()" --> F["Metric Results"]

    subgraph "Data Requirements"
        G["rec.items"] --> C
        H["rec.topk"] --> C
        I["rec.meanrank"] --> C
        J["rec.score"] --> C
        K["data.label"] --> C
        L["data.num_items"] --> C
        M["data.count_items"] --> C
    end
```

Sources: [recbole/evaluator/register.py:18-94](), [recbole/evaluator/collector.py:20-232](), [recbole/evaluator/evaluator.py:16-41]()

## Top-K Ranking Metrics

These metrics evaluate recommendation performance based on the top-k items recommended to each user.

### Hit@K

Hit@K (also known as Hit Ratio) measures whether at least one relevant item appears in the top-k recommendations.

**Mathematical Definition**:
$$\mathrm{HR@K} = \frac{1}{|U|}\sum_{u \in U} \delta(\hat{R}(u) \cap R(u) \neq \emptyset)$$

Where:
- $U$ is the set of users
- $\hat{R}(u)$ is the set of top-k items recommended to user $u$
- $R(u)$ is the set of relevant items for user $u$
- $\delta(·)$ is an indicator function, returning 1 if the condition is true and 0 otherwise

**Implementation**:
The implementation computes a cumulative sum of positive items in the recommendation list and checks if there's at least one hit.

Sources: [recbole/evaluator/metrics.py:39-64]()

### Mean Reciprocal Rank (MRR@K)

MRR computes the reciprocal rank of the first relevant item found in the top-k recommendations.

**Mathematical Definition**:
$$\mathrm{MRR@K} = \frac{1}{|U|}\sum_{u \in U} \frac{1}{\operatorname{rank}_{u}^{*}}$$

Where $\operatorname{rank}_{u}^{*}$ is the rank position of the first relevant item for user $u$.

**Implementation**:
The implementation finds the position of the first hit and computes the reciprocal of its rank (position + 1).

Sources: [recbole/evaluator/metrics.py:67-96]()

### Mean Average Precision (MAP@K)

MAP calculates the average precision for the relevant items in the top-k recommendations.

**Mathematical Definition**:
$$\mathrm{MAP@K} = \frac{1}{|U|}\sum_{u \in U} \left(\frac{1}{\min(|\hat{R}(u)|, K)} \sum_{j=1}^{|\hat{R}(u)|} I\left(\hat{R}_{j}(u) \in R(u)\right) \cdot \text{Precision@j}\right)$$

Where $\hat{R}_{j}(u)$ is the j-th item in the recommendation list for user $u$.

**Implementation**:
The implementation computes precision at each position and averages it for the relevant items, normalizing by the minimum of the recommendation list length and k.

Sources: [recbole/evaluator/metrics.py:99-136]()

### Recall@K

Recall measures the fraction of relevant items that are successfully recommended in the top-k list.

**Mathematical Definition**:
$$\mathrm{Recall@K} = \frac{1}{|U|}\sum_{u \in U} \frac{|\hat{R}(u) \cap R(u)|}{|R(u)|}$$

**Implementation**:
The implementation divides the cumulative sum of positive items by the total number of positive items for each user.

Sources: [recbole/evaluator/metrics.py:139-160]()

### Normalized Discounted Cumulative Gain (NDCG@K)

NDCG measures ranking quality by assigning higher weights to items at top positions. It accounts for the position of the hit by applying logarithmic discount.

**Mathematical Definition**:
$$\mathrm{NDCG@K} = \frac{1}{|U|}\sum_{u \in U} \left(\frac{1}{\sum_{i=1}^{\min(|R(u)|, K)} \frac{1}{\log_{2}(i+1)}} \sum_{i=1}^{K} \delta(i \in R(u)) \frac{1}{\log_{2}(i+1)}\right)$$

**Implementation**:
The implementation calculates DCG (Discounted Cumulative Gain) and IDCG (Ideal DCG), then computes their ratio.

Sources: [recbole/evaluator/metrics.py:163-202]()

### Precision@K

Precision measures the fraction of recommended items that are relevant.

**Mathematical Definition**:
$$\mathrm{Precision@K} = \frac{1}{|U|}\sum_{u \in U} \frac{|\hat{R}(u) \cap R(u)|}{|\hat{R}(u)|}$$

**Implementation**:
The implementation divides the cumulative sum of positive items by the position (1 to k).

Sources: [recbole/evaluator/metrics.py:205-227]()

## Loss-based Metrics

These metrics evaluate model performance using predicted scores and true labels, typically for rating prediction or click-through rate prediction tasks.

### Area Under Curve (AUC)

AUC measures the area under the Receiver Operating Characteristic (ROC) curve, which plots the true positive rate against the false positive rate at various thresholds.

**Mathematical Definition**:
$$\mathrm{AUC} = \frac{M \times (N+1) - \frac{M \times (M+1)}{2} - \sum_{i=1}^{M} \text{rank}_{i}}{M \times (N - M)}$$

Where:
- $M$ is the number of positive items
- $N$ is the total number of user-item interactions
- $\text{rank}_i$ is the descending rank of the i-th positive item

**Implementation**:
The implementation uses scikit-learn's AUC calculation after constructing the false positive and true positive rates.

Sources: [recbole/evaluator/metrics.py:320-380]()

### Grouped Area Under Curve (GAUC)

GAUC calculates the AUC for each user separately and then computes a weighted average, where the weight is the number of positive samples for each user.

**Mathematical Definition**:
$$\mathrm{AUC}(u) = \frac{|R(u)| \times (n+1) - \frac{|R(u)| \times (|R(u)|+1)}{2} - \sum_{i=1}^{|R(u)|} \text{rank}_{i}}{|R(u)| \times (n - |R(u)|)}$$
$$\mathrm{GAUC} = \frac{1}{\sum_{u \in U} |R(u)|}\sum_{u \in U} |R(u)| \cdot \mathrm{AUC}(u)$$

Where $n$ is the number of items for user $u$.

**Implementation**:
The implementation calculates the AUC for each user and then computes a weighted average based on the number of positive samples.

Sources: [recbole/evaluator/metrics.py:233-317]()

### Mean Absolute Error (MAE)

MAE measures the average absolute difference between predicted ratings and true ratings.

**Mathematical Definition**:
$$\mathrm{MAE} = \frac{1}{|S|} \sum_{(u,i) \in S} |\hat{r}_{ui} - r_{ui}|$$

Where:
- $S$ is the set of user-item pairs
- $\hat{r}_{ui}$ is the predicted rating for user $u$ and item $i$
- $r_{ui}$ is the true rating

**Implementation**:
The implementation uses scikit-learn's mean_absolute_error function.

Sources: [recbole/evaluator/metrics.py:386-407]()

### Root Mean Squared Error (RMSE)

RMSE measures the square root of the average squared difference between predicted ratings and true ratings.

**Mathematical Definition**:
$$\mathrm{RMSE} = \sqrt{\frac{1}{|S|} \sum_{(u,i) \in S} (\hat{r}_{ui} - r_{ui})^2}$$

**Implementation**:
The implementation uses scikit-learn's mean_squared_error function and takes the square root.

Sources: [recbole/evaluator/metrics.py:410-428]()

### Log Loss

Log Loss (also known as logistic loss or cross-entropy loss) evaluates the probabilistic output of a binary classifier.

**Mathematical Definition**:
$$\mathrm{LogLoss} = \frac{1}{|S|} \sum_{(u,i) \in S} -((r_{ui} \log{\hat{r}_{ui}}) + {(1 - r_{ui})} \log{(1 - \hat{r}_{ui})})$$

**Implementation**:
The implementation clips prediction values to avoid numerical issues and then computes the average log loss.

Sources: [recbole/evaluator/metrics.py:431-454]()

## Diversity and Beyond-Accuracy Metrics

These metrics evaluate recommendation quality beyond accuracy, focusing on diversity, coverage, and other aspects.

### Item Coverage

Item Coverage measures the percentage of all items that appear in the recommendations across all users.

**Mathematical Definition**:
$$\mathrm{Coverage@K} = \frac{\left| \bigcup_{u \in U} \hat{R}(u) \right|}{|I|}$$

Where $I$ is the set of all items.

**Implementation**:
The implementation counts the number of unique items in the recommendations and divides by the total number of items.

Sources: [recbole/evaluator/metrics.py:457-503]()

### Average Popularity

Average Popularity measures the average popularity of recommended items, where popularity is defined as the number of interactions in the training data.

**Mathematical Definition**:
$$\mathrm{AveragePopularity@K} = \frac{1}{|U|} \sum_{u \in U} \frac{\sum_{i \in \hat{R}(u)} \phi(i)}{|\hat{R}(u)|}$$

Where $\phi(i)$ is the number of interactions with item $i$ in the training data.

**Implementation**:
The implementation computes the average popularity of recommended items for each user.

Sources: [recbole/evaluator/metrics.py:506-573]()

### Shannon Entropy

Shannon Entropy measures the diversity of recommendations by calculating the entropy of the distribution of recommended items.

**Mathematical Definition**:
$$\mathrm{ShannonEntropy@K} = -\sum_{i=1}^{|I|} p(i) \log p(i)$$

Where $p(i)$ is the probability of recommending item $i$, calculated as the count of item $i$ in all recommendation lists divided by the total number of recommendations.

**Implementation**:
The implementation counts the frequency of each item in the recommendations and computes the entropy of this distribution.

Sources: [recbole/evaluator/metrics.py:576-630]()

### Gini Index

Gini Index measures the inequality of the distribution of recommended items, with higher values indicating greater inequality.

**Mathematical Definition**:
$$\mathrm{GiniIndex@K} = \left(\frac{\sum_{i=1}^{|I|}(2i - |I| - 1)P{(i)}}{|I|\sum_{i=1}^{|I|}P{(i)}}\right)$$

Where $P{(i)}$ represents the number of occurrences of items in recommendations, sorted in non-decreasing order.

**Implementation**:
The implementation sorts items by their frequency in recommendations and computes the Gini Index.

Sources: [recbole/evaluator/metrics.py:633-689]()

### Tail Percentage

Tail Percentage measures the proportion of long-tail items (items with few interactions) in the recommendations.

**Mathematical Definition**:
$$\mathrm{TailPercentage@K} = \frac{1}{|U|} \sum_{u \in U} \frac{\sum_{i \in \hat{R}(u)} \delta(i \in T)}{|\hat{R}(u)|}$$

Where $T$ is the set of long-tail items, defined as items with few interactions in the training data.

**Implementation**:
The implementation identifies long-tail items based on a threshold (tail_ratio) and computes the percentage of these items in recommendations.

Sources: [recbole/evaluator/metrics.py:692-775]()

## Custom Metric Implementation

RecBole allows users to implement custom evaluation metrics by extending the base metric classes. Here's how to create a custom metric:

1. **Create a new metric class** by inheriting from `AbstractMetric`, `TopkMetric`, or `LossMetric` depending on the type of metric.

2. **Define metric properties**:
   - `metric_type`: Either `EvaluatorType.RANKING` or `EvaluatorType.VALUE`
   - `metric_need`: List of required data fields (e.g., `["rec.items", "data.num_items"]`)
   - `smaller`: Boolean indicating if smaller values are better

3. **Implement the calculation method**:
   - For TopK metrics: Implement `metric_info(pos_index, pos_len)` 
   - For Loss metrics: Implement `metric_info(preds, trues)`
   - For custom metrics: Implement `calculate_metric(dataobject)`

Example framework for a custom TopK metric:

```python
from recbole.evaluator.base_metric import TopkMetric
from recbole.utils import EvaluatorType

class CustomMetric(TopkMetric):
    metric_type = EvaluatorType.RANKING
    metric_need = ["rec.topk"]
    
    def __init__(self, config):
        super().__init__(config)
    
    def metric_info(self, pos_index, pos_len):
        # Implement your metric calculation here
        result = ...
        return result
```

Sources: [docs/source/developer_guide/customize_metrics.rst:1-95]()

---

This documentation covers all the evaluation metrics provided by RecBole, their mathematical definitions, implementations, and usage. These metrics serve as the foundation for evaluating and comparing recommendation algorithms.

---

# Page: Evaluation Process

# Evaluation Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recbole/config/configurator.py](recbole/config/configurator.py)
- [recbole/data/dataloader/abstract_dataloader.py](recbole/data/dataloader/abstract_dataloader.py)
- [recbole/data/dataloader/general_dataloader.py](recbole/data/dataloader/general_dataloader.py)
- [recbole/data/dataloader/knowledge_dataloader.py](recbole/data/dataloader/knowledge_dataloader.py)
- [recbole/data/dataloader/user_dataloader.py](recbole/data/dataloader/user_dataloader.py)
- [recbole/data/dataset/dataset.py](recbole/data/dataset/dataset.py)
- [recbole/data/dataset/kg_dataset.py](recbole/data/dataset/kg_dataset.py)
- [recbole/data/dataset/sequential_dataset.py](recbole/data/dataset/sequential_dataset.py)
- [recbole/data/interaction.py](recbole/data/interaction.py)
- [recbole/data/utils.py](recbole/data/utils.py)
- [recbole/evaluator/__init__.py](recbole/evaluator/__init__.py)
- [recbole/evaluator/base_metric.py](recbole/evaluator/base_metric.py)
- [recbole/evaluator/collector.py](recbole/evaluator/collector.py)
- [recbole/evaluator/evaluator.py](recbole/evaluator/evaluator.py)
- [recbole/evaluator/metrics.py](recbole/evaluator/metrics.py)
- [recbole/evaluator/register.py](recbole/evaluator/register.py)
- [recbole/evaluator/utils.py](recbole/evaluator/utils.py)
- [recbole/properties/overall.yaml](recbole/properties/overall.yaml)
- [recbole/sampler/sampler.py](recbole/sampler/sampler.py)
- [recbole/trainer/trainer.py](recbole/trainer/trainer.py)
- [recbole/utils/case_study.py](recbole/utils/case_study.py)
- [tests/metrics/test_loss_metrics.py](tests/metrics/test_loss_metrics.py)
- [tests/metrics/test_topk_metrics.py](tests/metrics/test_topk_metrics.py)

</details>



The Evaluation Process in RecBole is responsible for measuring the performance of recommendation models during training and after model fitting. This page explains how evaluation is conducted, when it happens, and how the evaluation components interact with each other. For information about specific evaluation metrics, see [Evaluation Metrics](#5.1).

## Overview of Evaluation in RecBole

RecBole performs evaluation in two main scenarios:
1. **During Training**: For validation and early stopping
2. **After Training**: For final model assessment

The evaluation process leverages several key components:
- **Evaluator**: Orchestrates the evaluation process and calculates metrics
- **Collector**: Gathers necessary data for evaluation
- **DataLoaders**: Provide data in appropriate formats for evaluation
- **Metrics**: Calculate specific performance indicators

### Evaluation Timing Diagram

```mermaid
flowchart TD
    subgraph "Training Loop"
        T["Train Epoch"] --> C{"Eval Step?"}
        C -->|Yes| V["Validation Evaluation"]
        C -->|No| T
        V --> E{"Early Stopping?"}
        E -->|Yes| End
        E -->|No| T
    end
    
    End --> FE["Final Evaluation on Test Set"]
```

Sources: [recbole/trainer/trainer.py:404-519](recbole/trainer/trainer.py:404-519)

## Evaluation Components and Workflow

### Key Components

The evaluation process involves four main components:

1. **Trainer**: Controls when evaluations happen and manages the evaluation workflow
2. **Evaluator**: Calculates metrics based on collected data
3. **Collector**: Gathers necessary data from model predictions and ground truth
4. **DataLoaders**: Load and process data for evaluation

```mermaid
flowchart TD
    T["Trainer"] -->|"calls"| E["Evaluator"]
    T -->|"uses"| D["DataLoaders"]
    T -->|"initializes"| C["Collector"]
    E -->|"uses"| C
    D -->|"provides data to"| C
    C -->|"provides data to"| E
    E -->|"uses"| M["Metrics"]
    M -->|"calculate"| R["Evaluation Results"]
```

Sources: [recbole/trainer/trainer.py:562-630](recbole/trainer/trainer.py:562-630), [recbole/evaluator/evaluator.py:16-41](recbole/evaluator/evaluator.py:16-41), [recbole/evaluator/collector.py:61-118](recbole/evaluator/collector.py:61-118)

### Evaluation DataLoaders

RecBole uses two types of DataLoaders for evaluation:

1. **FullSortEvalDataLoader**: Ranks all items for each user (for full-sort evaluation)
2. **NegSampleEvalDataLoader**: Uses negative sampling to evaluate against a subset of items

The choice between these two loaders depends on the `eval_args.mode` in the configuration.

```mermaid
flowchart TD
    subgraph "DataLoader Factory"
        getDataloader["get_dataloader()"]
        getDataloader -->|"eval_mode = 'full'"| F["FullSortEvalDataLoader"]
        getDataloader -->|"eval_mode = 'uni/pop'"| N["NegSampleEvalDataLoader"]
    end
    
    F -->|"provides data"| E["Evaluator"]
    N -->|"provides data"| E
```

Sources: [recbole/data/utils.py:219-268](recbole/data/utils.py:219-268), [recbole/data/dataloader/general_dataloader.py:184-288](recbole/data/dataloader/general_dataloader.py:184-288), [recbole/data/dataloader/general_dataloader.py:74-182](recbole/data/dataloader/general_dataloader.py:74-182)

## Evaluation During Training

During the training process, evaluation happens at regular intervals defined by the `eval_step` parameter in the configuration. The evaluation results on the validation set are used for model selection and early stopping.

### Evaluation Process During Training

```mermaid
sequenceDiagram
    participant Trainer
    participant DataLoader as ValidDataLoader
    participant Evaluator
    participant Collector
    participant Metrics
    
    Trainer->>Trainer: _train_epoch()
    Note over Trainer: After every eval_step epochs
    Trainer->>Trainer: _valid_epoch()
    Trainer->>DataLoader: Iterate over validation data
    DataLoader->>Trainer: Return batches
    Trainer->>Evaluator: evaluate()
    Evaluator->>Collector: Get collected data
    Collector->>Evaluator: Return data struct
    Evaluator->>Metrics: Calculate metrics
    Metrics->>Evaluator: Return metric results
    Evaluator->>Trainer: Return evaluation results
    Trainer->>Trainer: early_stopping()
    Note over Trainer: Save best model based on valid_metric
```

Sources: [recbole/trainer/trainer.py:457-467](recbole/trainer/trainer.py:457-467), [recbole/trainer/trainer.py:272-287](recbole/trainer/trainer.py:272-287), [recbole/trainer/trainer.py:473-516](recbole/trainer/trainer.py:473-516)

### Early Stopping

RecBole uses early stopping to prevent overfitting during training. The implementation is based on:

1. **Tracking the validation metric**: The performance on validation data is tracked over time
2. **Stopping criterion**: Training stops if no improvement occurs for `stopping_step` consecutive evaluations
3. **Best model selection**: The model with the best validation performance is saved

Sources: [recbole/trainer/trainer.py:473-482](recbole/trainer/trainer.py:473-482)

## Evaluation After Training

After training completes, the best model (based on validation performance) is loaded and evaluated on the test set.

### Final Evaluation Process

```mermaid
flowchart TD
    F["fit() completed"] --> L["Load best model"]
    L --> E["evaluate() on test data"]
    E --> FS["FullSortEvalDataLoader or NegSampleEvalDataLoader"]
    FS --> B["Process batches"]
    B --> C["Collect predictions and ground truth"]
    C --> M["Calculate metrics"]
    M --> R["Final evaluation results"]
```

Sources: [recbole/trainer/trainer.py:562-630](recbole/trainer/trainer.py:562-630), [recbole/trainer/trainer.py:581-589](recbole/trainer/trainer.py:581-589)

## The Evaluation Workflow in Detail

### Step 1: DataLoader Preparation

RecBole prepares appropriate DataLoaders for evaluation based on the configuration:

```python
# Determining the evaluation type
eval_mode = config["eval_args"]["mode"][phase]  # phase can be "valid" or "test"
if eval_mode == "full":
    # Use FullSortEvalDataLoader for ranking all items
    return FullSortEvalDataLoader
else:
    # Use NegSampleEvalDataLoader for sampled evaluation
    return NegSampleEvalDataLoader
```

Sources: [recbole/data/utils.py:219-268](recbole/data/utils.py:219-268)

### Step 2: Data Collection

The `Collector` class gathers the necessary data for evaluation. It collects:

1. **Model predictions**: The scores predicted by the model
2. **Ground truth**: The actual interactions from users
3. **Other information**: User/item metadata needed for certain metrics

```mermaid
flowchart LR
    subgraph "Collector"
        DC["data_collect()"] -->|"collects dataset statistics"| DS["DataStruct"]
        EBC["eval_batch_collect()"] -->|"collects batch predictions"| DS
        MC["model_collect()"] -->|"collects model info"| DS
    end
    
    subgraph "Data Sources"
        D["Dataset"] --> DC
        B["Batch Results"] --> EBC
        M["Model"] --> MC
    end
    
    DS -->|"provides to"| E["Evaluator"]
```

Sources: [recbole/evaluator/collector.py:61-203](recbole/evaluator/collector.py:61-203), [recbole/trainer/trainer.py:621-626](recbole/trainer/trainer.py:621-626)

### Step 3: Metric Calculation

The `Evaluator` uses the collected data to calculate the specified metrics:

```mermaid
flowchart TD
    E["Evaluator.evaluate()"] --> D["DataStruct"]
    D -->|"provides data to"| M["Metrics"]
    
    subgraph "Metrics"
        M --> T["TopkMetric"]
        M --> L["LossMetric"]
        
        T --> T1["Hit"]
        T --> T2["NDCG"]
        T --> T3["Recall"]
        T --> T4["Precision"]
        T --> T5["MRR"]
        
        L --> L1["AUC"]
        L --> L2["RMSE"]
        L --> L3["MAE"]
    end
    
    T1 --> R["Result Dictionary"]
    T2 --> R
    T3 --> R
    T4 --> R
    T5 --> R
    L1 --> R
    L2 --> R
    L3 --> R
```

Sources: [recbole/evaluator/evaluator.py:27-41](recbole/evaluator/evaluator.py:27-41), [recbole/evaluator/metrics.py:39-430](recbole/evaluator/metrics.py:39-430), [recbole/evaluator/base_metric.py:44-78](recbole/evaluator/base_metric.py:44-78)

### Step 4: Result Processing

The evaluation results are returned as an ordered dictionary, which is used for:

1. **Model selection**: Determining the best model during training
2. **Early stopping**: Deciding when to stop training
3. **Final reporting**: Reporting the final performance of the model

Sources: [recbole/trainer/trainer.py:626-629](recbole/trainer/trainer.py:626-629), [recbole/trainer/trainer.py:473-516](recbole/trainer/trainer.py:473-516)

## Evaluation Modes

RecBole supports different evaluation modes, specified in `eval_args.mode`:

| Mode | Description | DataLoader | 
|------|-------------|------------|
| `full` | Ranks all items for each user | FullSortEvalDataLoader |
| `uniXXX` | Uniformly samples XXX negative items | NegSampleEvalDataLoader |
| `popXXX` | Samples XXX negative items based on popularity | NegSampleEvalDataLoader |
| `labeled` | Uses only labeled items (no sampling) | NegSampleEvalDataLoader |

Sources: [recbole/config/configurator.py:549-567](recbole/config/configurator.py:549-567), [recbole/properties/overall.yaml:40-46](recbole/properties/overall.yaml:40-46)

## Evaluation Implementation Details

### Evaluator Implementation

The `Evaluator` class is responsible for calculating metrics based on the collected data:

```python
# Initialized with configured metrics
def __init__(self, config):
    self.metrics = [metric.lower() for metric in config["metrics"]]
    self.metric_class = {}
    for metric in self.metrics:
        self.metric_class[metric] = metrics_dict[metric](config)

# Calculate all metrics on the collected data
def evaluate(self, dataobject: DataStruct):
    result_dict = OrderedDict()
    for metric in self.metrics:
        metric_val = self.metric_class[metric].calculate_metric(dataobject)
        result_dict.update(metric_val)
    return result_dict
```

Sources: [recbole/evaluator/evaluator.py:16-41](recbole/evaluator/evaluator.py:16-41)

### Collector Implementation

The `Collector` class gathers the necessary data for evaluation:

```mermaid
flowchart TD
    C["Collector"] --> R["Register"]
    C --> D["DataStruct"]
    
    R -->|"determines which data to collect"| C
    
    C --> DC["data_collect()"]
    C --> EBC["eval_batch_collect()"]
    C --> MC["model_collect()"]
    
    DC -->|"stores in"| D
    EBC -->|"stores in"| D
    MC -->|"stores in"| D
    
    D -->|"provides to"| E["Evaluator"]
```

Sources: [recbole/evaluator/collector.py:61-203](recbole/evaluator/collector.py:61-203), [recbole/evaluator/register.py:18-94](recbole/evaluator/register.py:18-94)

### Evaluation in Trainer

The `evaluate` method in `Trainer` handles the evaluation process:

1. **Load the best model** (if evaluating after training)
2. **Set the model to evaluation mode**
3. **Choose the appropriate evaluation function** based on the DataLoader type
4. **Iterate through the evaluation data**, collecting predictions
5. **Calculate metrics** using the Evaluator
6. **Return the evaluation results**

Sources: [recbole/trainer/trainer.py:562-630](recbole/trainer/trainer.py:562-630)

## Customizing Evaluation

RecBole provides flexibility for customizing the evaluation process:

1. **Configure metrics**: Specify which metrics to use in the configuration
2. **Set evaluation arguments**: Configure how evaluation is performed
3. **Implement custom metrics**: Create new metrics by inheriting from base metric classes

### Configuration Example

```yaml
# Evaluation settings in configuration
metrics: ["Recall", "MRR", "NDCG", "Hit", "Precision"]  # Metrics to use
topk: [10, 20, 50]  # K values for top-k metrics
valid_metric: MRR@10  # Metric for validation/early stopping
eval_args:  # Evaluation arguments
  split: {'RS': [0.8, 0.1, 0.1]}  # Dataset splitting
  group_by: user  # Group interactions by user
  order: RO  # Random ordering
  mode: full  # Full-sort evaluation
```

Sources: [recbole/properties/overall.yaml:40-52](recbole/properties/overall.yaml:40-52)

## Summary

The evaluation process in RecBole is a sophisticated system that:

1. Evaluates models during training for validation and early stopping
2. Provides comprehensive evaluation after training
3. Supports various evaluation metrics and modes
4. Offers flexibility for customization

Understanding this process helps in properly configuring RecBole for different recommendation tasks and interpreting the evaluation results accurately.

---

# Page: Significance Testing

# Significance Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/user_guide/usage.rst](docs/source/user_guide/usage.rst)
- [docs/source/user_guide/usage/run_recbole_group.rst](docs/source/user_guide/usage/run_recbole_group.rst)
- [docs/source/user_guide/usage/significance_test.rst](docs/source/user_guide/usage/significance_test.rst)
- [docs/source/user_guide/usage/use_weights_and_biases.rst](docs/source/user_guide/usage/use_weights_and_biases.rst)
- [recbole/quick_start/__init__.py](recbole/quick_start/__init__.py)
- [run_recbole.py](run_recbole.py)
- [run_recbole_group.py](run_recbole_group.py)
- [significance_test.py](significance_test.py)

</details>



## Purpose and Overview

Statistical significance testing is a critical step in the evaluation of recommendation systems, providing a way to determine whether observed differences in model performance are due to real improvements or simply random variations. This page explains how to perform significance testing in RecBole to compare the results of different recommendation models.

For information about evaluation metrics and the general evaluation process, see [Evaluation Metrics](#5.1) and [Evaluation Process](#5.2).

## Understanding Significance Testing in RecBole

RecBole provides a dedicated script `significance_test.py` that implements paired t-tests to compare the performance of two models across multiple runs. The script runs both models multiple times with different random seeds and applies statistical tests to determine if one model significantly outperforms the other.

```mermaid
flowchart TD
    A["significance_test.py"] --> B["Run Model 1
    (with multiple seeds)"]
    A --> C["Run Model 2
    (with multiple seeds)"]
    B --> D["Collect Results"]
    C --> D
    D --> E["Apply Paired t-test"]
    E --> F["Output Results
    (statistic, p-value)"]
```

Sources: [significance_test.py:1-139]()

### Key Components

The significance testing implementation in RecBole includes the following key components:

1. **Model Running Function**: Executes models with multiple random seeds to collect statistically meaningful results
2. **Random Seed Generation**: Creates a set of random seeds for consistent comparison
3. **Paired T-Test**: Uses SciPy's implementation of the paired t-test to compare model results
4. **Results Output**: Displays and saves test statistics and p-values

```mermaid
classDiagram
    class run_test{
        +model
        +dataset
        +config_files
        +seeds
        +nproc
        +world_size
        +ip
        +port
        +group_offset
        +Execute model multiple times
        +Collect results
    }
    
    class main_function{
        +Parse arguments
        +Generate random seeds
        +Run models
        +Perform t-test
        +Output results
    }
    
    class stats_ttest_rel{
        +Perform paired t-test
        +Calculate statistic
        +Calculate p-value
    }
    
    main_function --> run_test: uses
    main_function --> stats_ttest_rel: uses
```

Sources: [significance_test.py:19-45](), [significance_test.py:48-139]()

## How to Perform Significance Testing

### Step 1: Create Configuration Files

For significance testing, you need to create separate configuration files for your model and the baseline model. Each file should contain the specific parameters for the respective model.

Example structure:
- `ours.yaml`: Configuration for your model
- `baseline.yaml`: Configuration for the baseline model

Sources: [docs/source/user_guide/usage/significance_test.rst:8-12]()

### Step 2: Run the Significance Test Script

Use the following command to run the significance test:

```bash
python significance_test.py --model_ours [your_model] --model_baseline [baseline_model] --run_times [num_runs] --config_files "ours.yaml baseline.yaml"
```

#### Command Line Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--model_ours` | Name of your model | "BPR" |
| `--model_baseline` | Name of the baseline model | "NeuMF" |
| `--dataset` | Name of the dataset | "ml-100k" |
| `--config_files` | Configuration files for both models | None |
| `--st_seed` | Seed for generating random seeds | 2023 |
| `--run_times` | Number of runs for each model | 10 |
| `--nproc` | Number of processes in this group | 1 |
| `--ip` | IP of master node | "localhost" |
| `--port` | Port of master node | "5678" |
| `--world_size` | Total number of jobs | -1 |
| `--group_offset` | Global rank offset of this group | 0 |

Sources: [significance_test.py:48-89](), [docs/source/user_guide/usage/significance_test.rst:14-19]()

### Step 3: Interpret the Results

After running the test, results are displayed in the terminal and saved to `significant_test.txt`. The output includes:

1. **Test Statistic**: A measure of how different your model is from the baseline
2. **P-value**: The probability of observing the difference by chance

Example output:
```
recall@10: statistic=-21.593406593406602, pvalue=0.014730543885695793
mrr@10: statistic=-20.321888412017177, pvalue=0.01565077667413463
ndcg@10: statistic=-26.763440860215045, pvalue=0.011887928803273138
hit@10: statistic=-26.316239316239344, pvalue=0.012089752150296406
precision@10: statistic=-186.79999999999984, pvalue=0.0017039981023832399
```

Interpretation:
- A p-value less than 0.05 typically indicates statistical significance
- The negative statistic value indicates that your model performs better than the baseline (using the "less" alternative hypothesis)

Sources: [docs/source/user_guide/usage/significance_test.rst:21-33](), [significance_test.py:127-138]()

## Implementation Details

### Internal Process Flow

The following diagram illustrates the internal process of significance testing in RecBole:

```mermaid
sequenceDiagram
    participant User
    participant Script as "significance_test.py"
    participant RunTest as "run_test function"
    participant RecBole as "RecBole run function"
    participant Stats as "SciPy stats module"
    
    User->>Script: Execute with parameters
    Script->>Script: Parse arguments
    Script->>Script: Generate random seeds
    
    Script->>RunTest: Call run_test for model_ours
    loop For each seed
        RunTest->>RecBole: run(model, dataset, config, seed)
        RecBole-->>RunTest: Return test results
        RunTest->>RunTest: Collect results
    end
    RunTest-->>Script: Return results_ours
    
    Script->>RunTest: Call run_test for model_baseline
    loop For each seed
        RunTest->>RecBole: run(model, dataset, config, seed)
        RecBole-->>RunTest: Return test results
        RunTest->>RunTest: Collect results
    end
    RunTest-->>Script: Return results_baseline
    
    Script->>Stats: stats.ttest_rel(ours, baseline, alternative="less")
    Stats-->>Script: Return test statistics and p-values
    
    Script->>User: Display results
    Script->>File: Write results to significant_test.txt
```

Sources: [significance_test.py:19-45](), [significance_test.py:99-138]()

### Key Function: run_test

The `run_test` function executes a model multiple times with different random seeds and collects the results:

```python
def run_test(model, dataset, config_files, seeds, nproc, world_size, ip, port, group_offset):
    results = defaultdict(list)
    for seed in seeds:
        res = run(model, dataset, config_files, config_dict={"seed": seed},
                 nproc=nproc, world_size=world_size, ip=ip, port=port, group_offset=group_offset)
        for _key, _value in res["test_result"].items():
            results[_key].append(_value)
    return results
```

This function:
1. Creates a defaultdict to store results for each metric
2. Iterates through the provided random seeds
3. Calls RecBole's `run` function with the current seed
4. Collects the test results for each metric
5. Returns the collected results

Sources: [significance_test.py:19-45]()

## Best Practices

When performing significance testing in RecBole, consider the following best practices:

1. **Number of Runs**: Use a sufficiently large number of runs (typically 20-30) to ensure reliable statistics
2. **Seed Management**: Use the same set of random seeds for both models to ensure a fair comparison
3. **Configuration Consistency**: Keep as many configuration parameters as possible consistent between the two models, changing only those related to the model architecture
4. **Multiple Metrics**: Analyze significance across multiple evaluation metrics to get a comprehensive understanding of performance differences
5. **Alternative Hypothesis**: The default setting uses the "less" alternative, which tests if "ours" is better than "baseline". Adjust if needed

## Integration with Other RecBole Components

Significance testing in RecBole integrates with the broader evaluation framework as shown below:

```mermaid
graph TD
    A["Configuration System"] --> B["Data Module"]
    A --> C["Model Module"]
    A --> D["Trainer Module"]
    A --> E["Evaluator Module"]
    
    B --> F["significance_test.py"]
    C --> F
    D --> F
    E --> F
    
    F --> G["Statistical Analysis"]
    G --> H["Experimental Conclusions"]
    
    subgraph "Significance Testing Process"
        F
        G
        H
    end
```

Sources: [significance_test.py:1-139](), [recbole/quick_start/__init__.py:1-7]()

## Conclusion

Significance testing is an essential tool for validating the performance improvements of recommendation models. RecBole's implementation provides a straightforward way to perform paired t-tests between models, helping researchers and practitioners determine with confidence whether their model outperforms baselines in a statistically significant manner.

---

# Page: Quick Start Guide

# Quick Start Guide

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



This guide provides a step-by-step introduction to using RecBole, a unified, comprehensive, and efficient recommendation system framework built on PyTorch. You'll learn how to install RecBole, run recommendation models, customize configurations, and tune hyperparameters. For detailed information about specific models, please refer to the [Model Module](#3) section, and for dataset configuration details, see the [Dataset Configuration](#2.4) section.

## Installation

RecBole works with Linux, Windows 10, and macOS X, and requires Python 3.7 or later and PyTorch 1.7.0 or later. For GPU support, CUDA or cudatoolkit version 9.2 or later is required.

There are three ways to install RecBole:

```bash
# From conda
conda install -c aibox recbole

# From pip
pip install recbole

# From source
git clone https://github.com/RUCAIBox/RecBole.git && cd RecBole
pip install -e . --verbose
```

Sources: [README.md:117-145](), [requirements.txt:1-17]()

## RecBole Architecture and Quick Start Module

The following diagram shows how the Quick Start module fits within the RecBole architecture:

```mermaid
graph TD
    A["Quick Start Module\nrun_recbole()"] --> B["Config Module\nConfig()"]
    A --> C["Data Module\ncreate_dataset(),\ndata_preparation()"]
    A --> D["Model Module\nget_model()"]
    A --> E["Trainer Module\nget_trainer()"]
    A --> F["Evaluator Module\ntrainer.evaluate()"]
    
    B --> C
    B --> D
    B --> E
    B --> F
    
    C --> E
    D --> E
    E --> F
    
    subgraph "Data Flow"
        C --> C1["Dataset Creation"]
        C1 --> C2["DataLoader Generation"]
        C2 --> E
    end
    
    subgraph "Model Types"
        D --> D1["General Recommenders"]
        D --> D2["Sequential Recommenders"]
        D --> D3["Context-aware Recommenders"]
        D --> D4["Knowledge-based Recommenders"]
    end
```

Sources: [recbole/quick_start/quick_start.py:95-179](), [recbole/utils/utils.py:55-85]()

## Basic Usage

The simplest way to start with RecBole is to use the provided script:

```bash
python run_recbole.py
```

This script runs the BPR model on the ml-100k dataset with default configurations. The typical output looks like:

```
INFO ml-100k
The number of users: 944
Average actions of users: 106.04453870625663
The number of items: 1683
Average actions of items: 59.45303210463734
The number of inters: 100000
The sparsity of the dataset: 93.70575143257098%

INFO Evaluation Settings:
Group by user_id
Ordering: {'strategy': 'shuffle'}
Splitting: {'strategy': 'by_ratio', 'ratios': [0.8, 0.1, 0.1]}
Negative Sampling: {'strategy': 'full', 'distribution': 'uniform'}

INFO BPRMF(
    (user_embedding): Embedding(944, 64)
    (item_embedding): Embedding(1683, 64)
    (loss): BPRLoss()
)
Trainable parameters: 168128

INFO epoch 0 training [time: 0.27s, train loss: 27.7231]
INFO epoch 0 evaluating [time: 0.12s, valid_score: 0.021900]
INFO valid result:
recall@10: 0.0073  mrr@10: 0.0219  ndcg@10: 0.0093  hit@10: 0.0795  precision@10: 0.0088

...

INFO best valid result:
recall@10: 0.2169  mrr@10: 0.4005  ndcg@10: 0.235  hit@10: 0.7582  precision@10: 0.1598
INFO test result:
recall@10: 0.2368  mrr@10: 0.4519  ndcg@10: 0.2768  hit@10: 0.7614  precision@10: 0.1901
```

Sources: [README.md:147-192]()

## Quick Start Execution Flow

The following sequence diagram illustrates the detailed execution flow of the `run_recbole` function:

```mermaid
sequenceDiagram
    participant User
    participant QS as "run_recbole()"
    participant Config
    participant Logger as "init_logger()"
    participant Dataset as "create_dataset()"
    participant DataPrep as "data_preparation()"
    participant Model as "get_model()"
    participant Trainer as "get_trainer()"
    participant Transform as "construct_transform()"
    
    User->>QS: model, dataset, config_files, config_dict
    QS->>Config: Initialize(model, dataset, config_files, config_dict)
    QS->>Logger: Initialize logging
    QS->>Dataset: create_dataset(config)
    Dataset-->>QS: Return dataset
    QS->>DataPrep: data_preparation(config, dataset)
    DataPrep-->>QS: train_data, valid_data, test_data
    QS->>Model: get_model(), initialize
    Model-->>QS: Return model
    QS->>Transform: construct_transform(config)
    QS->>Trainer: get_trainer(), initialize
    Trainer-->>QS: Return trainer
    QS->>Trainer: fit(train_data, valid_data)
    Trainer-->>QS: best_valid_score, best_valid_result
    QS->>Trainer: evaluate(test_data)
    Trainer-->>QS: test_result
    QS-->>User: Return results
```

Sources: [recbole/quick_start/quick_start.py:95-179]()

## Customizing Model Execution

### Changing Parameters

To modify model parameters, add them as command line arguments:

```bash
python run_recbole.py --learning_rate=0.0001 --embedding_size=128
```

### Changing the Model

To use a different recommendation model, specify it with the `--model` parameter:

```bash
python run_recbole.py --model=NeuMF
```

RecBole implements 94 recommendation models across four categories:
- **General Recommendation**: BPR, EASE, LightGCN, NeuMF, etc.
- **Sequential Recommendation**: BERT4Rec, SASRec, GRU4Rec, etc.
- **Context-aware Recommendation**: FM, DeepFM, xDeepFM, DCN, etc.
- **Knowledge-based Recommendation**: KGAT, KGNNLS, RippleNet, etc.

### Using Different Datasets

To use a different dataset, specify it with the `--dataset` parameter:

```bash
python run_recbole.py --dataset=amazon-books
```

RecBole supports 44 benchmark recommendation datasets that are automatically downloaded when first used.

Sources: [README.md:193-205](), [docs/source/model_intro.rst:1-141]()

## Hyperparameter Tuning

RecBole provides integrated hyperparameter tuning functionality. The following diagram illustrates the hyperparameter tuning workflow and components:

```mermaid
flowchart TD
    A["HyperTuning Class"] --> B["objective_function()"]
    A --> C["run() Method"]
    C --> D["trial() Method"]
    D --> B
    D --> L["Objective Tracking"]
    
    E["hyper.test File"] --> F["_build_space_from_file()"]
    F --> A
    
    G["params_dict"] --> H["_build_space_from_dict()"]
    H --> A
    
    A --> I["hyperopt.fmin()"]
    I --> J["Search Algorithm\n(exhaustive, random, bayes)"]
    I --> K["early_stop_fn"]
    
    B --> N["run_recbole()"]
    N --> O["Config"]
    N --> P["Dataset"]
    N --> Q["Model"]
    N --> R["Trainer"]
    R --> S["Evaluation"]
    
    L --> T["export_result()"]
    L --> U["plot_hyper()"]
```

Sources: [recbole/trainer/hyper_tuning.py:158-421](), [recbole/quick_start/quick_start.py:196-230]()

### Creating a Hyperparameter Search Space

Create a file (e.g., `hyper.test`) with the following format:

```
learning_rate loguniform -8, 0
embedding_size choice [64, 96, 128]
train_batch_size choice [512, 1024, 2048]
mlp_hidden_size choice ['[64, 64, 64]','[128, 128]']
```

The supported search space types include:
- `loguniform`: Parameters follow a uniform distribution, randomly taking values from e^{low} to e^{high}
- `choice`: Parameters take discrete values from the specified list
- `uniform`: Parameters follow a uniform distribution between low and high
- `quniform`: Parameters follow a uniform distribution between low and high, rounded to multiples of q

Sources: [README.md:207-211](), [recbole/trainer/hyper_tuning.py:223-254]()

### Running Hyperparameter Tuning

Execute hyperparameter tuning with:

```bash
python run_hyper.py --model=BPR --dataset=ml-100k --config_files=test.yaml --params_file=hyper.test
```

The output will look like:

```
running parameters:                                                                                                                    
{'embedding_size': 64, 'learning_rate': 0.005947474154838498, 'mlp_hidden_size': '[64,64,64]', 'train_batch_size': 512}                
  0%|                                                                                           | 0/18 [00:00<?, ?trial/s, best loss=?]
```

Sources: [README.md:220-211](), [recbole/trainer/hyper_tuning.py:409-421]()

## Loading Saved Models

To load a previously trained model for evaluation or inference, use the `load_data_and_model` function:

```python
from recbole.quick_start import load_data_and_model

config, model, dataset, train_data, valid_data, test_data = load_data_and_model('saved/BPR-ml-100k-100.pth')
```

This function returns:
- `config`: The configuration object with parameter information
- `model`: The loaded model
- `dataset`: The filtered dataset
- `train_data`, `valid_data`, `test_data`: DataLoaders for training, validation, and testing

Sources: [recbole/quick_start/quick_start.py:233-266]()

## API Reference

### run

```python
def run(model, dataset, config_file_list=None, config_dict=None, saved=True, nproc=1, 
        world_size=-1, ip="localhost", port="5678", group_offset=0):
    """
    High-level function to run a model on a dataset. Supports both single-process 
    and multi-process execution.
    """
```

### run_recbole

```python
def run_recbole(model=None, dataset=None, config_file_list=None, config_dict=None, saved=True, queue=None):
    """
    A fast running API that includes the complete process of training and testing a model 
    on a specified dataset.
    
    Args:
        model (str): Model name
        dataset (str): Dataset name
        config_file_list (list): Config files used to modify experiment parameters
        config_dict (dict): Parameters dictionary used to modify experiment parameters
        saved (bool): Whether to save the model
        queue: Queue for multi-processing results
        
    Returns:
        dict: Results including best_valid_score, best_valid_result, test_result
    """
```

### load_data_and_model

```python
def load_data_and_model(model_file):
    """
    Load filtered dataset, split dataloaders and saved model.
    
    Args:
        model_file (str): The path of saved model file.
        
    Returns:
        tuple: (config, model, dataset, train_data, valid_data, test_data)
    """
```

Sources: [recbole/quick_start/quick_start.py:39-92](), [recbole/quick_start/quick_start.py:95-179](), [recbole/quick_start/quick_start.py:233-266]()

## Conclusion

This Quick Start Guide provides the essential information to begin using RecBole for recommendation tasks. By following this guide, you can:

1. Install RecBole and its dependencies
2. Run pre-implemented recommendation models on datasets
3. Customize the training process by modifying models and parameters
4. Perform hyperparameter tuning to optimize model performance
5. Load saved models for evaluation or inference

For more detailed information about specific components of RecBole, refer to the corresponding sections in the documentation.

Sources: [README.md:25-43]()

---

# Page: Running Models

# Running Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/user_guide/usage.rst](docs/source/user_guide/usage.rst)
- [docs/source/user_guide/usage/run_recbole_group.rst](docs/source/user_guide/usage/run_recbole_group.rst)
- [docs/source/user_guide/usage/significance_test.rst](docs/source/user_guide/usage/significance_test.rst)
- [docs/source/user_guide/usage/use_weights_and_biases.rst](docs/source/user_guide/usage/use_weights_and_biases.rst)
- [recbole/quick_start/__init__.py](recbole/quick_start/__init__.py)
- [recbole/quick_start/quick_start.py](recbole/quick_start/quick_start.py)
- [recbole/trainer/hyper_tuning.py](recbole/trainer/hyper_tuning.py)
- [recbole/utils/__init__.py](recbole/utils/__init__.py)
- [recbole/utils/logger.py](recbole/utils/logger.py)
- [recbole/utils/utils.py](recbole/utils/utils.py)
- [run_recbole.py](run_recbole.py)
- [run_recbole_group.py](run_recbole_group.py)
- [significance_test.py](significance_test.py)

</details>



This page provides a comprehensive guide on how to execute recommendation models in the RecBole framework. It covers different approaches to running models, from basic command-line execution to programmatic API usage, as well as advanced features such as hyperparameter tuning and distributed training. For information about configuration settings, see [Dataset Configuration](#2.4), and for details on available models, see [Model Module](#3).

## Basic Usage

RecBole provides multiple ways to run recommendation models. The most common methods are:

1. Using command-line scripts
2. Using the Python API directly
3. Using hyperparameter tuning

### Command-Line Execution

The simplest way to run a model is using the `run_recbole.py` script:

```bash
python run_recbole.py --model=[model_name] --dataset=[dataset_name] --config_files=[config_files]
```

For example, to run the BPR model on the ml-100k dataset:

```bash
python run_recbole.py --model=BPR --dataset=ml-100k
```

Sources: [run_recbole.py:14-55]()

### Python API Usage

You can also run models programmatically using the Python API:

```python
from recbole.quick_start import run_recbole

result = run_recbole(model='BPR', dataset='ml-100k')
```

Sources: [recbole/quick_start/quick_start.py:95-179]()

## Running Process Flow

The following diagram illustrates the typical flow when running a model in RecBole:

```mermaid
flowchart TD
    A["run() or run_recbole()"] --> B["Config Initialization"]
    B --> C["Dataset Creation"]
    C --> D["Data Preparation"]
    D --> E["Model Initialization"]
    E --> F["Trainer Initialization"]
    F --> G["Model Training"]
    G --> H["Model Evaluation"]
    H --> I["Return Results"]
    
    subgraph Configuration
        B --> B1["Load model config"]
        B --> B2["Load dataset config"]
        B --> B3["Merge with user config"]
    end
    
    subgraph Data Flow
        C --> C1["Dataset loading"]
        D --> D1["Train data"]
        D --> D2["Valid data"]
        D --> D3["Test data"]
    end
    
    subgraph Training
        G --> G1["Fit model"]
        G --> G2["Save checkpoint"]
    end
    
    subgraph Evaluation
        H --> H1["Evaluate on test data"]
        H --> H2["Collect metrics"]
    end
```

Sources: [recbole/quick_start/quick_start.py:95-179](), [recbole/quick_start/quick_start.py:39-92]()

## Core Functions Explained

The main functions for running models are:

1. `run()`: The top-level function that handles either single-process or multi-process execution
2. `run_recbole()`: The core function that executes the complete training pipeline

### The `run()` Function

This function serves as the main entry point for both command-line and programmatic use:

```mermaid
classDiagram
    class run {
        +model: str
        +dataset: str
        +config_file_list: list
        +config_dict: dict
        +saved: bool
        +nproc: int
        +world_size: int
        +ip: str
        +port: str
        +group_offset: int
        +return result: dict
    }
    
    run --> run_recbole: "Single process"
    run --> run_recboles: "Multi process"
```

The function determines whether to run in single-process mode or multi-process mode based on the `nproc` and `world_size` parameters.

Sources: [recbole/quick_start/quick_start.py:39-92]()

### The `run_recbole()` Function

This function implements the complete model training and evaluation process:

```mermaid
sequenceDiagram
    participant C as Config
    participant D as Dataset
    participant M as Model
    participant T as Trainer
    
    Note over C: Initialize configuration
    C->>D: create_dataset(config)
    D->>D: data_preparation(config, dataset)
    Note over D: Split into train/valid/test
    C->>M: get_model(config["model"])
    Note over M: Initialize model
    C->>T: get_trainer(MODEL_TYPE, model)
    Note over T: Initialize trainer
    T->>M: fit(train_data, valid_data)
    Note over T: Train model
    T->>M: evaluate(test_data)
    Note over T: Evaluate model
    T->>T: Return results
```

Sources: [recbole/quick_start/quick_start.py:95-179]()

## Configuration Options

When running models, you can specify configurations through:

1. Command-line arguments
2. Configuration files
3. Configuration dictionaries passed to the API

The most common parameters include:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| model | Model name | BPR |
| dataset | Dataset name | ml-100k |
| seed | Random seed | 2020 |
| nproc | Number of processes | 1 |
| world_size | Total number of jobs | -1 |
| learning_rate | Learning rate | 0.001 |
| epochs | Number of training epochs | 300 |
| train_batch_size | Batch size during training | 2048 |
| eval_batch_size | Batch size during evaluation | 4096 |
| valid_metric | Metric for validation | Recall@10 |

Sources: [recbole/quick_start/quick_start.py:39-92](), [recbole/quick_start/quick_start.py:95-179]()

## Hyperparameter Tuning

RecBole provides integrated hyperparameter tuning through the `HyperTuning` class. You can define a parameter space and optimize over it:

```python
from recbole.quick_start import objective_function
from recbole.trainer import HyperTuning

# Define parameter space
params_dict = {
    'learning_rate': [0.01, 0.005, 0.001],
    'dropout_prob': [0.0, 0.1, 0.2, 0.3]
}

# Initialize HyperTuning
tuner = HyperTuning(
    objective_function,
    params_dict=params_dict,
    fixed_config_file_list=['config.yaml'],
    algo='exhaustive'
)

# Run hyperparameter tuning
tuner.run()

# Get best parameters
best_params = tuner.best_params
print(best_params)
```

The hyperparameter tuning process can be visualized as follows:

```mermaid
flowchart TD
    A["HyperTuning.run()"] --> B["Define Parameter Space"]
    B --> C["Choose Algorithm"]
    C --> D["Exhaustive Search"]
    C --> E["Random Search"]
    C --> F["Bayesian Optimization"]
    D --> G["For each parameter combination"]
    E --> G
    F --> G
    G --> H["Run objective_function()"]
    H --> I["Collect Results"]
    I --> J["Update Best Parameters"]
    J --> K["Return Best Configuration"]
```

Supported algorithms:
- `exhaustive`: Try all possible combinations
- `random`: Random search
- `bayes`: Bayesian optimization with TPE

Sources: [recbole/trainer/hyper_tuning.py:158-422](), [recbole/quick_start/quick_start.py:196-230]()

## Running Multiple Models

To compare multiple models on the same dataset, you can use the `run_recbole_group.py` script:

```bash
python run_recbole_group.py --model_list=BPR,LightGCN,NGCF --dataset=ml-100k
```

This will run each model sequentially and generate LaTeX-formatted tables of results for easy comparison:

```mermaid
flowchart TD
    A["run_recbole_group.py"] --> B["Parse Command Line Args"]
    B --> C["Split model_list into Array"]
    C --> D["For Each Model"]
    D --> E["Run Model on Dataset"]
    E --> F["Collect Results"]
    F --> G["Generate LaTeX Tables"]
    G --> H["Valid Results Table"]
    G --> I["Test Results Table"]
```

Sources: [run_recbole_group.py:11-97]()

## Distributed Training

RecBole supports distributed training using PyTorch's distributed data parallel (DDP):

```bash
python run_recbole.py --model=BPR --dataset=ml-100k --nproc=4 --world_size=4
```

Parameters for distributed training:
- `nproc`: Number of processes in the current group
- `world_size`: Total number of processes
- `ip`: Master node IP address (default: "localhost")
- `port`: Master node port (default: "5678")
- `group_offset`: Global rank offset of the current group

```mermaid
flowchart TD
    A["run(nproc > 1)"] --> B["Initialize Multiprocessing"]
    B --> C["Spawn Processes"]
    C --> D["Process 0"]
    C --> E["Process 1"]
    C --> F["Process ..."]
    C --> G["Process N"]
    D --> H["Initialize Process Group"]
    E --> H
    F --> H
    G --> H
    H --> I["Distributed Training"]
    I --> J["Collect Results"]
    J --> K["Return Results to Main Process"]
```

Sources: [recbole/quick_start/quick_start.py:39-92](), [run_recbole.py:14-55]()

## Significance Testing

To verify the statistical significance of differences between models, RecBole provides a significance testing script:

```bash
python significance_test.py --model_ours=BPR --model_baseline=ItemKNN --dataset=ml-100k --run_times=10
```

This script:
1. Runs the two specified models multiple times with different random seeds
2. Collects evaluation metrics from each run
3. Performs paired t-tests to determine statistical significance

```mermaid
flowchart TD
    A["significance_test.py"] --> B["Generate Random Seeds"]
    B --> C["Run Model 1 Multiple Times"]
    B --> D["Run Model 2 Multiple Times"]
    C --> E["Collect Results Model 1"]
    D --> F["Collect Results Model 2"]
    E --> G["Perform Paired T-tests"]
    F --> G
    G --> H["Generate Significance Report"]
```

Sources: [significance_test.py:19-139]()

## Loading Pre-trained Models

You can load a previously trained model to continue training or perform inference:

```python
from recbole.quick_start import load_data_and_model

config, model, dataset, train_data, valid_data, test_data = load_data_and_model(
    model_file='saved/BPR-May-17-2023_12-34-56.pth'
)

# Use the loaded model for prediction or further training
```

This function loads:
1. The model configuration
2. The trained model weights
3. The dataset used for training
4. Data loaders for train, validation, and test sets

Sources: [recbole/quick_start/quick_start.py:233-266]()

## Common Patterns and Best Practices

Here are some common patterns and best practices for running models in RecBole:

1. **Use configuration files** for complex settings to keep command lines clean:
   ```bash
   python run_recbole.py --model=BPR --dataset=ml-100k --config_files=config.yaml
   ```

2. **Save and log results** by enabling appropriate logging configurations:
   ```yaml
   # In config.yaml
   state: INFO  # Logging level
   show_progress: True  # Show training progress bar
   ```

3. **For reproducibility**, set a fixed random seed:
   ```yaml
   seed: 2020
   reproducibility: True
   ```

4. **For performance metrics**, enable FLOPs calculation and GPU monitoring:
   ```python
   from recbole.utils import get_flops, get_gpu_usage
   ```

Sources: [recbole/utils/logger.py:60-118](), [recbole/utils/utils.py:188-206](), [recbole/utils/utils.py:417-449]()

## Integration with Visualization Tools

RecBole supports integration with visualization tools like Tensorboard and Weights & Biases:

```bash
python run_recbole.py --model=BPR --dataset=ml-100k --log_wandb=True
```

This allows you to:
1. Track experiment metrics in real-time
2. Compare different runs and configurations
3. Visualize learning curves and model performance

Sources: [docs/source/user_guide/usage/use_weights_and_biases.rst:1-57]()

## Running Process Architecture

The following diagram shows the high-level architecture involved in running models in RecBole:

```mermaid
graph TD
    A["User Interface"] --> B["Command Line Scripts"]
    A --> C["Python API"]
    B --> D["run()"]
    C --> D
    D --> E["run_recbole()"]
    E --> F["Configuration System"]
    F --> G["Data Module"]
    F --> H["Model Module"]
    F --> I["Trainer Module"]
    G --> J["Dataset"]
    G --> K["DataLoader"]
    H --> L["Model Instance"]
    I --> M["Training Loop"]
    M --> N["Evaluation"]
    N --> O["Results"]
    
    subgraph "User Input"
        A
    end
    
    subgraph "Core Functions"
        D
        E
    end
    
    subgraph "Framework Components"
        F
        G
        H
        I
    end
    
    subgraph "Execution"
        J
        K
        L
        M
        N
        O
    end
```

Sources: [recbole/quick_start/quick_start.py:39-179](), [recbole/utils/utils.py:55-85](), [recbole/utils/utils.py:88-110]()

## Summary

This page has covered the essential aspects of running recommendation models in RecBole, including:

1. Basic usage through command-line and API
2. The model running process and its components
3. Configuration options and customization
4. Advanced features such as hyperparameter tuning and distributed training
5. Tools for model evaluation and significance testing
6. Loading pre-trained models for inference
7. Integration with visualization tools

By understanding these components, you can effectively run and evaluate recommendation models for your specific needs.

---

# Page: Benchmark Results

# Benchmark Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [asset/time_test_result/Context-aware_recommendation.md](asset/time_test_result/Context-aware_recommendation.md)
- [asset/time_test_result/General_recommendation.md](asset/time_test_result/General_recommendation.md)
- [asset/time_test_result/Knowledge-based_recommendation.md](asset/time_test_result/Knowledge-based_recommendation.md)
- [asset/time_test_result/Sequential_recommendation.md](asset/time_test_result/Sequential_recommendation.md)
- [docs/source/asset/lightsans.png](docs/source/asset/lightsans.png)
- [docs/source/user_guide/model/sequential/lightsans.rst](docs/source/user_guide/model/sequential/lightsans.rst)
- [recbole/model/sequential_recommender/lightsans.py](recbole/model/sequential_recommender/lightsans.py)
- [recbole/properties/model/LightSANs.yaml](recbole/properties/model/LightSANs.yaml)

</details>



This page presents comprehensive performance benchmarks for various recommendation models implemented in RecBole. These empirical results measure training time, evaluation time, and memory consumption across different model categories and datasets, providing researchers and practitioners with practical insights for model selection, resource planning, and implementation decisions.

For information about running models with RecBole, see [Running Models](#6.1).

## Testing Environment

All benchmarks were conducted in the following environment to ensure fair comparisons:

```
OS:                   Linux
Python Version:       3.8.10
PyTorch Version:      1.8.1
cudatoolkit Version:  10.1
GPU:                  TITAN V（12GB）
Machine Specs:        14 CPU machine, 256GB RAM
```

## Model Categories and Performance Characteristics

RecBole implements four major categories of recommendation models, each with different computational profiles:

```mermaid
graph TD
    A["RecBole Models"] --> B["General Recommenders"]
    A --> C["Sequential Recommenders"]
    A --> D["Context-aware Recommenders"]
    A --> E["Knowledge-based Recommenders"]
    
    B --> B1["Matrix Factorization<br>(BPR, EASE)"]
    B --> B2["Neural Models<br>(NeuMF, CDAE)"]
    B --> B3["Graph-based<br>(LightGCN, NGCF)"]
    
    C --> C1["RNN-based<br>(GRU4Rec, NARM)"]
    C --> C2["CNN-based<br>(Caser, NextItNet)"]
    C --> C3["Attention-based<br>(SASRec, BERT4Rec, LightSANs)"]
    
    D --> D1["Feature Interaction<br>(FM, FFM)"]
    D --> D2["Deep Models<br>(DeepFM, xDeepFM)"]
    D --> D3["Attention Models<br>(AutoInt, DIN)"]
    
    E --> E1["Path-based<br>(RippleNet)"]
    E --> E2["GNN-based<br>(KGAT, KGCN)"]
```

Sources: [recbole/model/sequential_recommender/lightsans.py:11-23]()

## General Recommendation Models

### Datasets Information

| Dataset             |  #User |  #Item | #Interaction | Sparsity |
| ------------------- | -----: | -----: | -----------: | -------: |
| MovieLens-1m        |  6,034 |  3,124 |      834,449 | 95.5733% |
| Amazon-Books (2018) | 40,550 | 31,094 |    1,181,294 | 99.9063% |
| Yelp2022            | 72,488 | 43,749 |    2,043,402 | 99.9356% |

Sources: [asset/time_test_result/General_recommendation.md:5-9]()

### Performance on MovieLens-1m Dataset

| Method      | Training Time (sec/epoch) | Evaluation Time (sec/epoch) | Training GPU Memory (GB) | Evaluation GPU Memory (GB) |
| ----------- | ------------------------- | --------------------------- | ------------------------ | -------------------------- |
| ADMMSLIM    | 3.81                      | 6.16                        | 0                        | 0                          |
| BPR         | 1.73                      | 0.27                        | 0.31                     | 0.31                       |
| CDAE        | 0.03                      | 0.19                        | 1.16                     | 1.16                       |
| DMF         | 3.86                      | 0.99                        | 0.97                     | 0.97                       |
| EASE        | 1.65                      | 3.19                        | 0                        | 0                          |
| GCMC        | 5.84                      | 0.24                        | 0.67                     | 0.67                       |
| ItemKNN     | 1.56                      | 7.24                        | 0                        | 0.3                        |
| LightGCN    | 4.10                      | 0.22                        | 0.44                     | 0.44                       |
| NeuMF       | 3.30                      | 1.49                        | 0.15                     | 0.15                       |
| NGCF        | 5.76                      | 0.28                        | 0.47                     | 0.47                       |
| Pop         | 1.51                      | 0.22                        | 0                        | 0.38                       |
| RecVAE      | 0.20                      | 0.23                        | 1.11                     | 1.11                       |

Sources: [asset/time_test_result/General_recommendation.md:26-55]()

*Note: Partial table shown for readability. See source file for complete results.*

### Highlights for General Recommenders
- **Fastest Training**: CDAE (0.03s/epoch), RecVAE (0.20s/epoch)
- **Most Memory-Efficient**: Pop, EASE, ADMMSLIM, ItemKNN (0 GB training memory)
- **Most Computationally Intensive**: DGCF (99.88s/epoch, 4.14 GB)
- **Memory-Intensive Models**: NAIS (9.13 GB), ENMF (6.26 GB)

## Sequential Recommendation Models

### Datasets Information

| Dataset       | #User   | #Item   | #Interaction | Sparsity |
| ------------- | ------: | ------: | -----------: | -------: |
| ml-1m         | 6,034   | 3,124   | 834,449      | 0.9557   |
| Amazon-Books  | 40,550  | 31,094  | 1,181,294    | 0.9991   |
| Yelp2022      | 72,488  | 43,749  | 2,043,402    | 0.9994   |

Sources: [asset/time_test_result/Sequential_recommendation.md:5-9]()

### Performance on ml-1m Dataset

| Method    | Training Time (sec/epoch) | Evaluation Time (sec/epoch) | Training GPU Memory (GB) | Evaluation GPU Memory (GB) |
| --------- | ------------------------- | --------------------------- | ------------------------ | -------------------------- |
| BERT4Rec  | 77.75                     | 1.35                        | 4.81                     | 5.10                       |
| GRU4Rec   | 18.43                     | 0.42                        | 1.31                     | 1.31                       |
| LightSANs | 76.18                     | 0.57                        | 3.73                     | 4.89                       |
| NARM      | 22.73                     | 0.43                        | 1.38                     | 1.38                       |
| NextItNet | 819.55                    | 3.43                        | 3.41                     | 4.10                       |
| SASRec    | 69.37                     | 0.57                        | 4.01                     | 5.16                       |
| SRGNN     | 655.62                    | 5.73                        | 0.99                     | 1.93                       |

Sources: [asset/time_test_result/Sequential_recommendation.md:26-51]()

*Note: Partial table shown for readability. See source file for complete results.*

### LightSANs Model Performance

LightSANs is highlighted as one of the more efficient attention-based sequential recommenders. LightSANs uses a low-rank decomposed self-attention mechanism that projects user's historical items into latent interests, which improves efficiency while maintaining effectiveness.

Configuration parameters for LightSANs:
- `k_interests`: 5 (recommended to be 0.1 * MAX_ITEM_LIST_LENGTH)
- `n_layers`: 2
- `n_heads`: 2
- `hidden_size`: 64
- `inner_size`: 256

Sources: [recbole/properties/model/LightSANs.yaml:1-13](), [docs/source/user_guide/model/sequential/lightsans.rst:39-46]()

### Highlights for Sequential Recommenders
- **Fastest Training**: NPE (4.79s/epoch), FPMC (6.08s/epoch), FOSSIL (6.31s/epoch)
- **Slowest Training**: RepeatNet (848.43s/epoch), NextItNet (819.55s/epoch)
- **Memory-Efficient**: FPMC (0.04 GB), NPE, HRM (< 0.2 GB)
- **Memory-Intensive**: FDSA (7.47 GB), RepeatNet (5.98 GB)

## Context-aware Recommendation Models

### Datasets Information

| Dataset | #Interaction | #Feature Field | #Feature  |
| ------- | -----------: | -------------: | --------: |
| ml-1m   | 739,012      | 5              | 134       |
| Criteo  | 1,000,000    | 39             | 2,572,192 |
| Avazu   | 4,218,938    | 21             | 1,326,631 |

Sources: [asset/time_test_result/Context-aware_recommendation.md:5-9]()

### Performance on ml-1m Dataset

| Method           | Training Time (sec/epoch) | Evaluation Time (sec/epoch) | Training GPU Memory (GB) | Evaluation GPU Memory (GB) |
| ---------------- | ------------------------- | --------------------------- | ------------------------ | -------------------------- |
| DeepFM           | 2.12                      | 0.44                        | 0.05                     | 0.34                       |
| DIEN             | 191.24                    | 16.96                       | 3.48                     | 3.48                       |
| DIN              | 31.47                     | 9.62                        | 1.47                     | 1.47                       |
| FM               | 1.75                      | 0.35                        | 0.03                     | 0.17                       |
| LR               | 1.10                      | 0.32                        | 0.01                     | 0.03                       |
| xDeepFM          | 7.58                      | 0.49                        | 0.54                     | 4.72                       |

Sources: [asset/time_test_result/Context-aware_recommendation.md:26-46]()

*Note: Partial table shown for readability. See source file for complete results.*

### Highlights for Context-aware Recommenders
- **Fastest Training**: LR (1.10s/epoch), FM (1.75s/epoch), FNN (1.74s/epoch)
- **Slowest Training**: DIEN (191.24s/epoch), DIN (31.47s/epoch)
- **Memory-Efficient**: LR (0.01 GB), FM (0.03 GB)
- **Memory-Intensive**: DIEN (3.48 GB), xDeepFM during evaluation (4.72 GB)

## Knowledge-based Recommendation Models

### Datasets Information

| Dataset             | #User   | #Item  | #Interaction | Sparsity  | #Entity | #Relation | #Triple  |
| ------------------- | ------: | -----: | -----------: | --------: | ------: | --------: | -------: |
| MovieLens-1m        | 6,034   | 3,096  | 832,104      | 95.5458%  | 10,234  | 54        | 206,844  |
| Amazon-Books (2018) | 160,383 | 4,000  | 344,601      | 99.9463%  | 10,302  | 22        | 152,882  |
| Lastfm-track        | 45,987  | 38,439 | 3,118,764    | 99.8236%  | 94,104  | 12        | 774,508  |

Sources: [asset/time_test_result/Knowledge-based_recommendation.md:5-9]()

### Performance on MovieLens-1m Dataset

| Method    | Training Time (sec/epoch) | Evaluation Time (sec/epoch) | Training GPU Memory (GB) | Evaluation GPU Memory (GB) |
| --------- | ------------------------- | --------------------------- | ------------------------ | -------------------------- |
| CFKG      | 3.03                      | 0.30                        | 0.05                     | 18.15                      |
| KGAT      | 9.39                      | 0.18                        | 0.46                     | 1.74                       |
| KGCN      | 5.61                      | 2.07                        | 0.07                     | 0.19                       |
| KGIN      | 53.89                     | 0.48                        | 0.35                     | 0.42                       |
| MCCLK     | 667.11                    | 2.87                        | 3.55                     | 3.55                       |
| RippleNet | 81.82                     | 0.69                        | 6.67                     | 34.12                      |

Sources: [asset/time_test_result/Knowledge-based_recommendation.md:26-37]()

*Note: Partial table shown for readability. See source file for complete results.*

### Highlights for Knowledge-based Recommenders
- **Fastest Training**: CFKG (3.03s/epoch), KGCN (5.61s/epoch)
- **Slowest Training**: MCCLK (667.11s/epoch)
- **Memory-Efficient**: CFKG (0.05 GB training), KGCN (0.07 GB training)
- **Memory-Intensive**: RippleNet (34.12 GB evaluation), MCCLK (3.55 GB)

## Performance Analysis and Trade-offs

The following diagram visualizes the efficiency-effectiveness trade-off among different recommendation models:

```mermaid
quadrantChart
    title "Performance Trade-offs of Recommendation Models"
    x-axis "Training Time (sec/epoch)" 0 --> 850
    y-axis "GPU Memory Usage (GB)" 0 --> 10
    quadrant-1 "Fast but Memory-Intensive"
    quadrant-2 "Slow and Memory-Intensive"
    quadrant-3 "Fast and Memory-Efficient"
    quadrant-4 "Slow but Memory-Efficient"
    "LR": [1.10, 0.01]
    "FM": [1.75, 0.03]
    "CDAE": [0.03, 1.16]
    "RecVAE": [0.20, 1.11]
    "NeuMF": [3.30, 0.15]
    "LightGCN": [4.10, 0.44]
    "NGCF": [5.76, 0.47]
    "FPMC": [6.08, 0.04]
    "GRU4Rec": [18.43, 1.31]
    "SASRec": [69.37, 4.01]
    "LightSANs": [76.18, 3.73]
    "BERT4Rec": [77.75, 4.81]
    "DGCF": [99.88, 4.14]
    "DIEN": [191.24, 3.48]
    "RepeatNet": [848.43, 5.98]
    "RippleNet": [81.82, 6.67]
    "NAIS": [50.41, 9.13]
```

Sources: All benchmark result files

## Comparative Analysis by Model Type

The following diagram shows how the different model types compare in terms of computational efficiency:

```mermaid
graph TD
    A["Computational Efficiency<br>by Model Type"] --> B["General Recommenders"]
    A --> C["Sequential Recommenders"]
    A --> D["Context-aware Recommenders"]
    A --> E["Knowledge-based Recommenders"]
    
    B --> B1["Matrix Factorization<br>Fast (1-2s), Low Memory (0.3-0.5GB)"]
    B --> B2["Neural Models<br>Variable (0.03-5s), Medium Memory (0.9-1.2GB)"]
    B --> B3["Graph-based<br>Moderate (4-10s), Medium Memory (0.4-0.7GB)"]
    
    C --> C1["RNN-based<br>Moderate (15-40s), Medium Memory (1-2.5GB)"]
    C --> C2["CNN-based<br>Very Slow (500-800s), High Memory (3-4GB)"]
    C --> C3["Attention-based<br>Slow (60-80s), High Memory (4-5GB)"]
    
    D --> D1["Linear/Feature Interaction<br>Fast (1-4s), Very Low Memory (0.01-0.1GB)"]
    D --> D2["Deep Models<br>Moderate (2-8s), Medium Memory (0.05-0.5GB)"]
    D --> D3["Attention Models<br>Slow (30-190s), High Memory (1.5-3.5GB)"]
    
    E --> E1["Path-based<br>Slow (80s), Very High Memory (6-35GB)"]
    E --> E2["GNN-based<br>Variable (5-60s), Variable Memory (0.1-3.5GB)"]
```

Sources: All benchmark result files

## Configuration Details

All benchmarks used these common settings:

```yaml
# General configuration
epochs: 500
train_batch_size: 4096
eval_batch_size: 40960000
valid_metric: NDCG@10
embedding_size: 64

# Data filtering
user_inter_num_interval: "[10,inf)"
item_inter_num_interval: "[10,inf)"
```

Sources: [asset/time_test_result/General_recommendation.md:60-92](), [asset/time_test_result/Sequential_recommendation.md:56-95](), [asset/time_test_result/Context-aware_recommendation.md:49-81](), [asset/time_test_result/Knowledge-based_recommendation.md:43-85]()

## Key Insights and Recommendations

Based on the benchmark results, we can draw the following conclusions:

1. **Resource-constrained environments**: 
   - Consider using matrix factorization models like BPR or simple context-aware models like FM and LR
   - These models require minimal memory (<0.5GB) and have fast training times (<2s per epoch)

2. **Balancing performance and efficiency**:
   - LightGCN, NGCF, and GRU4Rec offer good performance with moderate computational demands
   - LightSANs provides a more efficient alternative to transformer-based models with similar effectiveness

3. **When performance is critical**:
   - Attention-based models (BERT4Rec, SASRec) deliver state-of-the-art results but require substantial resources
   - Knowledge-enhanced models can improve recommendation quality but have the highest memory demands

4. **Scaling considerations**:
   - Sequential models tend to scale worse than general recommenders as sequence length increases
   - Knowledge-based models' memory consumption grows significantly with knowledge graph size
   - Context-aware models' complexity increases with the number of feature fields

Sources: All benchmark result files, [recbole/model/sequential_recommender/lightsans.py:11-23]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-package.yml](.github/workflows/python-package.yml)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [asset/framework.png](asset/framework.png)
- [conda/conda_release.sh](conda/conda_release.sh)
- [conda/meta.yaml](conda/meta.yaml)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/developer_guide/customize_metrics.rst](docs/source/developer_guide/customize_metrics.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/user_guide/model_intro.rst](docs/source/user_guide/model_intro.rst)
- [docs/source/user_guide/usage/case_study.rst](docs/source/user_guide/usage/case_study.rst)
- [docs/source/user_guide/usage/save_and_load_data_and_model.rst](docs/source/user_guide/usage/save_and_load_data_and_model.rst)
- [recbole/__init__.py](recbole/__init__.py)
- [recbole/model/general_recommender/asymknn.py](recbole/model/general_recommender/asymknn.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [tests/config/run.sh](tests/config/run.sh)

</details>



This guide is intended for developers who want to contribute to the RecBole framework. It provides information on the development environment setup, code structure, testing process, and guidelines for creating custom components. For specific information on the testing framework, see [Testing Framework](#7.1), and for detailed instructions on creating custom components, see [Creating Custom Components](#7.2).

## Setting Up the Development Environment

### Prerequisites

RecBole requires:
- Python 3.7 or later
- PyTorch 1.7.0 or later
- For GPU support: CUDA or cudatoolkit 9.2 or later (NVIDIA driver ≥ 396.26 for Linux or ≥ 397.44 for Windows 10)

### Installation for Development

```bash
git clone https://github.com/RUCAIBox/RecBole.git && cd RecBole
pip install -e . --verbose
```

This installs RecBole in development mode, allowing you to modify the code without reinstalling.

### Dependencies

The main dependencies are defined in the requirements file:

```
torch>=1.10.0
numpy>=1.17.2
scipy>=1.6.0
hyperopt==0.2.5
pandas>=1.3.0
tqdm>=4.48.2
scikit_learn>=0.23.2
pyyaml>=5.1.0
colorlog>=4.7.2
colorama>=0.4.4
tensorboard>=2.5.0
thop>=0.1.1.post2207130030
ray>=1.13.0, <=2.6.3
tabulate>=0.8.10
plotly>=4.0.0
texttable>=0.9.0
psutil>=5.9.0
```

Sources: [requirements.txt:1-17](), [setup.py:9-26]()

Some models require additional dependencies like `dgl`, `torch-scatter`, `xgboost`, `lightgbm`, and `faiss-cpu` as shown in the CI workflow.

Sources: [.github/workflows/python-package.yml:33-52]()

## Project Structure and Architecture

### Core Components Architecture

RecBole is organized into several interconnected components:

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

Sources: [README.md:39-43]()

### Directory Structure

```
RecBole/
├── recbole/
│   ├── config/         # Configuration system
│   ├── data/           # Data loading and processing
│   ├── evaluator/      # Evaluation metrics and protocols
│   ├── model/          # Recommendation models
│   │   ├── general_recommender/
│   │   ├── sequential_recommender/
│   │   ├── context_aware_recommender/
│   │   └── knowledge_recommender/
│   ├── sampler/        # Sampling strategies
│   ├── trainer/        # Training utilities
│   └── utils/          # Utility functions
├── tests/              # Test cases
├── docs/               # Documentation
└── asset/              # Assets and resources
```

## Data Processing Pipeline

The following diagram illustrates how data flows through the system:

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

## Code Style and Conventions

RecBole uses the `black` formatter to enforce consistent code style. Before submitting a pull request, ensure your code passes the formatting check:

```bash
pip install black
black .
```

The CI pipeline includes a linting step with black, as seen in the GitHub workflow file.

Sources: [.github/workflows/python-package.yml:76-94]()

### Naming Conventions

- Class names: CamelCase (e.g., `BPR`, `LightGCN`)
- Function and method names: snake_case (e.g., `calculate_loss`, `forward`)
- Variable names: snake_case (e.g., `user_id`, `item_embedding`)
- Constants: UPPER_CASE (e.g., `USER_ID`, `ITEM_ID`)

## Contributing Process

### Pull Request Workflow

1. Fork the repository on GitHub
2. Clone your fork to your local machine
3. Create a new branch for your changes
4. Make your changes and ensure all tests pass
5. Commit your changes with a clear message
6. Push your changes to your fork
7. Submit a pull request to the main repository

RecBole expects all contributions to be discussed in the issue tracker and submitted through pull requests.

Sources: [README.md:285-291]()

### Issue Reporting

If you encounter a bug or have a suggestion, file an issue on the [GitHub issue tracker](https://github.com/RUCAIBox/RecBole/issues). Provide detailed information to help maintainers understand and address the issue.

## Creating Custom Components

RecBole is designed to be extensible. Here's how you can create custom components:

### Creating Custom Models

Extend one of the base recommender classes:
- `GeneralRecommender` for general recommendation models
- `SequentialRecommender` for sequential recommendation models
- `ContextRecommender` for context-aware recommendation models
- `KnowledgeRecommender` for knowledge-based recommendation models

Example implementation (simplified from AsymKNN):

```python
from recbole.model.abstract_recommender import GeneralRecommender
from recbole.utils import InputType, ModelType

class CustomModel(GeneralRecommender):
    input_type = InputType.POINTWISE
    type = ModelType.TRADITIONAL

    def __init__(self, config, dataset):
        super(CustomModel, self).__init__(config, dataset)
        # Initialize model parameters
        self.interaction_matrix = dataset.inter_matrix(form="csr").astype(np.float32)
        # Additional initialization code

    def forward(self, user, item):
        # Implement forward pass
        pass

    def calculate_loss(self, interaction):
        # Calculate and return loss
        return torch.nn.Parameter(torch.zeros(1))

    def predict(self, interaction):
        # Implement prediction logic for specific user-item pairs
        pass

    def full_sort_predict(self, interaction):
        # Implement prediction logic for all items for a user
        pass
```

Sources: [recbole/model/general_recommender/asymknn.py:134-251]()

### Creating Custom Metrics

RecBole allows you to define custom evaluation metrics by extending the `AbstractMetric` class:

```python
from recbole.evaluator.base_metric import AbstractMetric
from recbole.utils import EvaluatorType

class MyMetric(AbstractMetric):
    metric_type = EvaluatorType.RANKING
    metric_need = ['rec.items', 'data.num_items']
    smaller = True  # True if smaller values are better

    def __init__(self, config):
        super(MyMetric, self).__init__(config)

    def calculate_metric(self, dataobject):
        rec_items = dataobject.get('rec.items')
        # Add metric calculation logic
        return {'mymetric@10': result_value}
```

RecBole supports nine inputs for metrics:
- `rec.items`: K recommended items for each user
- `rec.topk`: Boolean matrix indicating the existence of recommended items in the test set
- `rec.meanrank`: Mean ranking of positive items for each user
- `rec.score`: Pure output score
- `data.num_items`: Number of items in dataset
- `data.num_users`: Number of users in dataset
- `data.count_items`: Interaction number of each item in training data
- `data.count_users`: Interaction number of each user in training data
- `data.label`: Pure label field of input data

Sources: [docs/source/developer_guide/customize_metrics.rst:1-94]()

## Hyperparameter Tuning

RecBole provides built-in support for hyperparameter tuning through the `HyperTuning` class.

1. Create a `hyper.test` file with the parameters to tune:
```
learning_rate loguniform -8, 0
embedding_size choice [64, 96, 128]
train_batch_size choice [512, 1024, 2048]
mlp_hidden_size choice ['[64, 64, 64]','[128, 128]']
```

2. Run the hyperparameter tuning script:
```bash
python run_hyper.py --model=BPR --dataset=ml-100k --config_files=test.yaml --params_file=hyper.test
```

Sources: [README.md:207-224]()

## Saving and Loading Models

RecBole provides functions to save and load trained models:

```python
# Save model during training (automatic with run_recbole)
from recbole.quick_start import run_recbole
run_recbole(model='BPR', dataset='ml-100k', save_dataset=True, save_dataloaders=True)

# Load saved model
from recbole.quick_start import load_data_and_model
config, model, dataset, train_data, valid_data, test_data = load_data_and_model(
    model_file='saved/BPR-Aug-21-2021_13-06-00.pth',
    dataset_file='saved/ml-100k-dataset.pth',
    dataloader_file='saved/ml-100k-for-BPR-dataloader.pth'
)
```

Sources: [docs/source/user_guide/usage/save_and_load_data_and_model.rst:1-67]()

## Case Study Tools

RecBole provides functions for case studies to analyze recommendations for specific users:

```python
from recbole.quick_start import load_data_and_model
from recbole.utils.case_study import full_sort_scores, full_sort_topk

# Load model
config, model, dataset, train_data, valid_data, test_data = load_data_and_model(
    model_file='saved/BPR-Aug-21-2021_13-06-00.pth',
)

# Convert external user IDs to internal IDs
uid_series = dataset.token2id(dataset.uid_field, ['196', '186'])

# Get scores for all items
scores = full_sort_scores(uid_series, model, test_data, device=config['device'])

# Get top-k items
topk_score, topk_iid_list = full_sort_topk(uid_series, model, test_data, k=10, device=config['device'])

# Convert internal item IDs to external IDs
external_item_list = dataset.id2token(dataset.iid_field, topk_iid_list.cpu())
```

Sources: [docs/source/user_guide/usage/case_study.rst:1-82]()

## Training and Evaluation Process

The following sequence diagram illustrates the training and evaluation process:

```mermaid
sequenceDiagram
    participant Config
    participant Dataset
    participant DataLoader
    participant Model
    participant Trainer
    participant Evaluator
    participant HyperTuning
    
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
    
    alt Hyperparameter Tuning
        HyperTuning->>Config: Update hyperparameters
        HyperTuning->>Trainer: Run training with new config
        Trainer->>HyperTuning: Return validation metrics
        HyperTuning->>HyperTuning: Select best parameters
    end
```

## Versioning and Release Process

RecBole follows semantic versioning, with the version specified in multiple places:

```python
# In recbole/__init__.py
__version__ = "1.2.1"
```

```python
# In setup.py
setup(
    name="recbole",
    version="1.2.1",  # please remember to edit recbole/__init__.py in response, once updating the version
    # ...
)
```

Sources: [recbole/__init__.py:5](), [setup.py:54]()

When updating the version number, make sure to update it in both files as noted in the comment.

The release process involves:
1. Updates to code and documentation
2. Version number updates
3. PyPI package release via `setup.py`
4. Conda package release via `conda/meta.yaml` and `conda/conda_release.sh`

Sources: [conda/meta.yaml:1-4](), [conda/conda_release.sh:1-11]()

## Summary

This development guide provides an overview of how to contribute to RecBole. By following these guidelines, you can ensure that your contributions align with the project's standards and goals. For more detailed information on specific aspects of development, refer to the Testing Framework and Creating Custom Components pages.

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-package.yml](.github/workflows/python-package.yml)
- [docs/source/developer_guide/customize_metrics.rst](docs/source/developer_guide/customize_metrics.rst)
- [docs/source/user_guide/model/general/random.rst](docs/source/user_guide/model/general/random.rst)
- [docs/source/user_guide/usage/case_study.rst](docs/source/user_guide/usage/case_study.rst)
- [docs/source/user_guide/usage/save_and_load_data_and_model.rst](docs/source/user_guide/usage/save_and_load_data_and_model.rst)
- [recbole/model/general_recommender/admmslim.py](recbole/model/general_recommender/admmslim.py)
- [recbole/model/general_recommender/random.py](recbole/model/general_recommender/random.py)
- [recbole/model/general_recommender/slimelastic.py](recbole/model/general_recommender/slimelastic.py)
- [recbole/properties/model/SLIMElastic.yaml](recbole/properties/model/SLIMElastic.yaml)
- [tests/config/run.sh](tests/config/run.sh)
- [tests/model/test_model_auto.py](tests/model/test_model_auto.py)
- [tests/model/test_model_manual.py](tests/model/test_model_manual.py)

</details>



## Purpose and Scope

This document describes RecBole's testing framework design, implementation, and usage. It covers the automated test suite structure, CI/CD integration, and how to create new tests for the framework. This page focuses on technical aspects of testing RecBole components, not how to use RecBole for recommendation tasks. For information about running models with RecBole, see [Quick Start Guide](#6).

## Overview of Testing Architecture

RecBole implements a comprehensive testing architecture to ensure the reliability and correctness of its recommendation algorithms and supporting components. The testing framework is built on Python's unittest library and is designed to verify all major subsystems of the RecBole framework.

```mermaid
flowchart TD
    A["RecBole Testing Framework"] --> B["Unit Tests"]
    A --> C["Integration Tests"]
    A --> D["CI/CD Pipeline"]
    
    B --> B1["Model Tests"]
    B --> B2["Data Tests"]
    B --> B3["Metrics Tests"]
    B --> B4["Config Tests"]
    B --> B5["Evaluation Setting Tests"]
    B --> B6["Hyper Tuning Tests"]
    
    B1 --> B1A["General Recommenders"]
    B1 --> B1B["Sequential Recommenders"]
    B1 --> B1C["Context-aware Recommenders"]
    B1 --> B1D["Knowledge-based Recommenders"]
    
    C --> C1["Full Pipeline Tests"]
    
    D --> D1["GitHub Actions Workflow"]
    D1 --> D2["Automated Testing on PR"]
    D1 --> D3["Code Formatting Checks"]
```

Sources: [.github/workflows/python-package.yml:13-76](), [tests/model/test_model_auto.py:1-935]()

## Test Categories and Structure

RecBole's test suite is organized by the main system components that need to be tested:

| Test Category | Purpose | Key Test Files |
|---------------|---------|----------------|
| Model Tests | Verify the correctness of recommendation algorithms | test_model_auto.py, test_model_manual.py |
| Data Tests | Ensure proper data loading and processing | tests in tests/data/* |
| Metrics Tests | Validate evaluation metrics implementation | tests in tests/metrics/* |
| Config Tests | Test configuration system functionality | test_config.py, test_command_line.py |
| Evaluation Setting Tests | Check evaluation procedures | tests in tests/evaluation_setting/* |
| Hyper Tuning Tests | Verify hyperparameter tuning | test_hyper_tuning.py |

Sources: [.github/workflows/python-package.yml:53-75]()

## Model Testing Framework

The model testing framework is a central component of RecBole's testing infrastructure, responsible for verifying the correctness of all recommendation algorithms.

### Automated Model Testing

RecBole implements an automated testing approach for models through the `test_model_auto.py` file, which utilizes Python's unittest framework.

```mermaid
sequenceDiagram
    participant TestRunner as "Test Runner"
    participant TestCase as "TestModelClass"
    participant QuickTest as "quick_test()"
    participant ObjectiveFunction as "objective_function()"
    participant Model as "Recommendation Model"
    participant Config as "Configuration System"
    participant Dataset as "Dataset"
    
    TestRunner->>TestCase: Run test_* method
    TestCase->>QuickTest: Call with model config_dict
    QuickTest->>ObjectiveFunction: Pass config_dict and config_file_list
    ObjectiveFunction->>Config: Create configuration
    ObjectiveFunction->>Dataset: Load dataset
    ObjectiveFunction->>Model: Initialize model
    ObjectiveFunction->>Model: Train model
    Model-->>ObjectiveFunction: Return trained model
    ObjectiveFunction->>Model: Evaluate model
    Model-->>ObjectiveFunction: Return evaluation results
    ObjectiveFunction-->>QuickTest: Return results
    QuickTest-->>TestCase: Return success/failure
```

Sources: [tests/model/test_model_auto.py:20-24](), [tests/model/test_model_auto.py:26-31]()

### Model Test Case Structure

The model tests are organized into classes corresponding to the four main types of recommenders in RecBole:

1. **TestGeneralRecommender** - Tests for general recommendation algorithms like BPR, LightGCN, etc.
2. **TestContextRecommender** - Tests for context-aware algorithms like FM, DeepFM, etc.
3. **TestSequentialRecommender** - Tests for sequential models like SASRec, GRU4Rec, etc.
4. **TestKnowledgeRecommender** - Tests for knowledge-based models like KGAT, RippleNet, etc.

Each test case:
1. Creates a configuration dictionary with model-specific parameters
2. Calls the `quick_test` function with this configuration
3. The test passes if the model runs without errors

Sources: [tests/model/test_model_auto.py:26-931]()

### The `quick_test` Function

The `quick_test` function serves as a utility to streamline model testing:

```mermaid
flowchart LR
    A["quick_test()"] --> B["objective_function()"]
    B --> C["Load config"]
    C --> D["Create dataset"]
    D --> E["Build model"]
    E --> F["Train model"]
    F --> G["Evaluate model"]
```

The function:
1. Takes a `config_dict` with model-specific configuration
2. Uses a common test configuration file: `test_model.yaml`
3. Runs the model with minimal epochs for a quick verification
4. Does not save the model results (`saved=False`)

Sources: [tests/model/test_model_auto.py:20-24]()

## Special Test Cases

Some models require special testing procedures that cannot be fully automated:

### Manual Testing

The `test_model_manual.py` file contains tests that need special handling:

1. **Multi-stage training models** - Models like S3Rec that have pretrain and finetune stages
2. **Models with special requirements** - Those requiring specific data or preprocessing steps

These tests follow a similar structure to the automated tests but with custom logic for the specific needs of these models.

Sources: [tests/model/test_model_manual.py:29-44]()

## CI/CD Integration

RecBole integrates its testing framework with GitHub Actions for continuous integration and deployment.

### GitHub Actions Workflow

The GitHub Actions workflow automatically runs tests on:
- Push events to the repository
- Pull requests
- Manual triggers (workflow_dispatch)

```mermaid
flowchart TD
    A["GitHub Action Trigger"] --> B["Setup Environment"]
    B --> C["Install Dependencies"]
    C --> D["Run Test Suite"]
    
    D --> D1["Test Overall Functionality"]
    D --> D2["Test Metrics"]
    D --> D3["Test Data Module"]
    D --> D4["Test Evaluation Setting"]
    D --> D5["Test Models"]
    D --> D6["Test Configuration"]
    D --> D7["Test Hyperparameter Tuning"]
    
    E["Code Linting"] --> F["Check Code Format with Black"]
    F --> G["Auto-format Code if Needed"]
```

The workflow runs on Ubuntu with Python 3.8 and includes both testing and code formatting checks.

Sources: [.github/workflows/python-package.yml:1-95]()

## Writing New Tests

To add new tests to RecBole, follow these guidelines:

### For Model Tests

1. Identify the appropriate test class based on the model type
2. Create a new test method with a name starting with `test_`
3. Define a configuration dictionary with required parameters
4. Call the `quick_test` function with the configuration

Example pattern for adding a new model test:

```python
def test_new_model(self):
    config_dict = {
        "model": "NewModel",
        # Add model-specific parameters here
    }
    quick_test(config_dict)
```

### For Other Components

For other components like metrics, data processing, etc.:

1. Create test files in the appropriate test directory
2. Use Python's unittest framework
3. Implement test methods that verify component functionality
4. Incorporate the tests into the GitHub Actions workflow if needed

## Running Tests Locally

To run the tests locally:

1. **Run all tests**:
   ```bash
   python -m unittest
   ```

2. **Run specific test categories**:
   ```bash
   python -m pytest -v tests/model/test_model_auto.py
   python -m pytest -v tests/metrics
   python -m pytest -v tests/data
   ```

3. **Run command-line configuration tests**:
   ```bash
   python tests/config/test_command_line.py --use_gpu=False --valid_metric=Recall@10 --split_ratio=[0.7,0.2,0.1] --metrics='["Recall"]' --topk=[10] --epochs=200 --eval_setting='LO_RS' --learning_rate=0.3
   ```

Sources: [tests/config/run.sh:1-8]()

## Best Practices for Testing in RecBole

When extending RecBole or contributing to its development:

1. **Ensure test coverage** - All new models and components should have corresponding tests
2. **Follow existing patterns** - Adhere to the established testing structure
3. **Keep tests fast** - Minimize epochs and data size for quick verification
4. **Check CI results** - Monitor GitHub Actions results after submitting PRs
5. **Test edge cases** - Include tests for unusual configurations and input data

Following these practices ensures the continued stability and reliability of the RecBole framework.

---

# Page: Creating Custom Components

# Creating Custom Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-package.yml](.github/workflows/python-package.yml)
- [docs/source/developer_guide/customize_metrics.rst](docs/source/developer_guide/customize_metrics.rst)
- [docs/source/user_guide/usage/case_study.rst](docs/source/user_guide/usage/case_study.rst)
- [docs/source/user_guide/usage/save_and_load_data_and_model.rst](docs/source/user_guide/usage/save_and_load_data_and_model.rst)
- [recbole/data/dataset/customized_dataset.py](recbole/data/dataset/customized_dataset.py)
- [recbole/data/dataset/kg_seq_dataset.py](recbole/data/dataset/kg_seq_dataset.py)
- [recbole/model/abstract_recommender.py](recbole/model/abstract_recommender.py)
- [recbole/model/context_aware_recommender/autoint.py](recbole/model/context_aware_recommender/autoint.py)
- [recbole/model/context_aware_recommender/dcn.py](recbole/model/context_aware_recommender/dcn.py)
- [recbole/model/context_aware_recommender/xdeepfm.py](recbole/model/context_aware_recommender/xdeepfm.py)
- [recbole/model/general_recommender/diffrec.py](recbole/model/general_recommender/diffrec.py)
- [recbole/model/general_recommender/ldiffrec.py](recbole/model/general_recommender/ldiffrec.py)
- [recbole/model/layers.py](recbole/model/layers.py)
- [recbole/model/sequential_recommender/dien.py](recbole/model/sequential_recommender/dien.py)
- [recbole/model/sequential_recommender/din.py](recbole/model/sequential_recommender/din.py)
- [recbole/properties/model/DIEN.yaml](recbole/properties/model/DIEN.yaml)
- [tests/config/run.sh](tests/config/run.sh)

</details>



RecBole is designed with extensibility in mind, allowing researchers and developers to implement and evaluate new recommendation algorithms by creating custom components. This page provides a comprehensive guide on how to extend RecBole by creating your own models, datasets, metrics, and neural network layers.

## Overview of Extensible Components

RecBole's modular architecture allows for customization at various levels:

```mermaid
graph TD
    subgraph "RecBole Framework"
        A["Abstract Recommenders"] --> A1["General Recommenders"]
        A --> A2["Sequential Recommenders"]
        A --> A3["Knowledge-based Recommenders"]
        A --> A4["Context-aware Recommenders"]
        
        B["Dataset Classes"] --> B1["Dataset"]
        B1 --> B2["SequentialDataset"]
        B1 --> B3["KnowledgeBasedDataset"]
        B2 --> B4["KGSeqDataset"]
        B3 --> B4
        
        C["Evaluation System"] --> C1["Metrics"]
        
        D["Neural Network Layers"]
    end
```

Sources: [recbole/model/abstract_recommender.py:25-88](), [recbole/data/dataset/customized_dataset.py:17-27]()

## Custom Recommendation Models

To create your own recommendation model, you first need to understand the hierarchy of recommender classes in RecBole.

```mermaid
classDiagram
    AbstractRecommender <|-- GeneralRecommender
    AbstractRecommender <|-- SequentialRecommender
    AbstractRecommender <|-- KnowledgeRecommender
    AbstractRecommender <|-- ContextRecommender
    
    class AbstractRecommender {
        +calculate_loss(interaction)
        +predict(interaction)
        +full_sort_predict(interaction)
    }
    
    class GeneralRecommender {
        +USER_ID
        +ITEM_ID
        +n_users
        +n_items
    }
    
    class SequentialRecommender {
        +USER_ID
        +ITEM_ID
        +ITEM_SEQ
        +ITEM_SEQ_LEN
        +max_seq_length
    }
    
    class KnowledgeRecommender {
        +USER_ID
        +ITEM_ID
        +ENTITY_ID
        +RELATION_ID
        +n_entities
        +n_relations
    }
    
    class ContextRecommender {
        +field_names
        +embed_input_fields()
        +concat_embed_input_fields()
    }
```

Sources: [recbole/model/abstract_recommender.py:25-615]()

### Creating a General Recommender

To create a general recommender (e.g., matrix factorization or neural collaborative filtering):

1. Import the necessary modules:
   ```python
   from recbole.model.abstract_recommender import GeneralRecommender
   ```

2. Create your model class:
   ```python
   class MyRecommender(GeneralRecommender):
       def __init__(self, config, dataset):
           super(MyRecommender, self).__init__(config, dataset)
           # Initialize model parameters and layers
           
       def calculate_loss(self, interaction):
           # Implement loss calculation
           
       def predict(self, interaction):
           # Implement prediction logic for single user-item pair
           
       def full_sort_predict(self, interaction):
           # Implement logic for predicting scores for all items
   ```

Example: DiffRec, a diffusion-based recommender model (see [recbole/model/general_recommender/diffrec.py:83-143]())

### Creating a Sequential Recommender

For recommenders that model sequential behavior patterns:

1. Import the necessary modules:
   ```python
   from recbole.model.abstract_recommender import SequentialRecommender
   ```

2. Create your model class:
   ```python
   class MySequentialRecommender(SequentialRecommender):
       def __init__(self, config, dataset):
           super(MySequentialRecommender, self).__init__(config, dataset)
           # Initialize model parameters and layers
           
       def forward(self, item_seq, item_seq_len):
           # Implement forward pass
           
       def calculate_loss(self, interaction):
           # Implement loss calculation
           
       def predict(self, interaction):
           # Implement prediction logic
   ```

Example: DIN (Deep Interest Network), which uses attention mechanism to model user interests (see [recbole/model/sequential_recommender/din.py:32-172]())

### Creating a Knowledge-based Recommender

For recommenders that leverage knowledge graphs:

1. Import the necessary modules:
   ```python
   from recbole.model.abstract_recommender import KnowledgeRecommender
   ```

2. Create your model class:
   ```python
   class MyKnowledgeRecommender(KnowledgeRecommender):
       def __init__(self, config, dataset):
           super(MyKnowledgeRecommender, self).__init__(config, dataset)
           # Initialize model parameters and layers
           
       def calculate_loss(self, interaction):
           # Implement loss calculation
           
       def predict(self, interaction):
           # Implement prediction logic
   ```

### Creating a Context-aware Recommender

For recommenders that utilize contextual information:

1. Import the necessary modules:
   ```python
   from recbole.model.abstract_recommender import ContextRecommender
   ```

2. Create your model class:
   ```python
   class MyContextRecommender(ContextRecommender):
       def __init__(self, config, dataset):
           super(MyContextRecommender, self).__init__(config, dataset)
           # Initialize model parameters and layers
           
       def forward(self, interaction):
           # Implement forward pass
           
       def calculate_loss(self, interaction):
           # Implement loss calculation
           
       def predict(self, interaction):
           # Implement prediction logic
   ```

Example: xDeepFM, which combines a CIN with a DNN (see [recbole/model/context_aware_recommender/xdeepfm.py:31-205]())

## Custom Datasets

RecBole allows you to create custom dataset classes to handle specific data processing requirements.

```mermaid
graph TD
    Dataset --> SequentialDataset
    Dataset --> KnowledgeBasedDataset
    SequentialDataset --> KGSeqDataset
    KnowledgeBasedDataset --> KGSeqDataset
    
    CustomDataset["Your Custom Dataset"] -.-> Dataset
    DIENDataset -.-> SequentialDataset
```

Sources: [recbole/data/dataset/customized_dataset.py:28-154](), [recbole/data/dataset/kg_seq_dataset.py:13-21]()

### Creating a Custom Dataset

1. Import the necessary base dataset class:
   ```python
   from recbole.data.dataset import Dataset
   # Or
   from recbole.data.dataset import SequentialDataset
   # Or
   from recbole.data.dataset import KnowledgeBasedDataset
   ```

2. Create your dataset class:
   ```python
   class MyDataset(Dataset):  # or SequentialDataset, etc.
       def __init__(self, config):
           super(MyDataset, self).__init__(config)
           # Custom initialization
           
       def data_preparation(self):
           # Customize data preparation process
           super().data_preparation()
           # Additional processing
   ```

Example: DIENDataset, which adds negative item sequences for the DIEN model (see [recbole/data/dataset/customized_dataset.py:38-154]())

### Naming Convention for Automatic Loading

For RecBole to automatically use your custom dataset with a specific model, name it as `[ModelName]Dataset`. For example, if you create a model named `MyModel`, name your dataset `MyModelDataset`.

## Custom Evaluation Metrics

RecBole's evaluation system is extensible, allowing you to create custom metrics to evaluate models.

```mermaid
classDiagram
    AbstractMetric <|-- TopkMetric
    AbstractMetric <|-- LossMetric
    AbstractMetric <|-- MyCustomMetric
    
    class AbstractMetric {
        +metric_type
        +metric_need
        +smaller
        +calculate_metric(dataobject)
    }
    
    class TopkMetric {
        +calculate_metric(dataobject)
    }
    
    class LossMetric {
        +calculate_metric(dataobject)
    }
    
    class MyCustomMetric {
        +calculate_metric(dataobject)
    }
```

Sources: [docs/source/developer_guide/customize_metrics.rst:1-94]()

### Creating a Custom Metric

1. Import the necessary modules:
   ```python
   from recbole.evaluator.base_metric import AbstractMetric
   from recbole.utils import EvaluatorType
   ```

2. Create your metric class:
   ```python
   class MyMetric(AbstractMetric):
       metric_type = EvaluatorType.RANKING  # or EvaluatorType.VALUE
       metric_need = ['rec.items', 'data.num_items']  # Required data
       smaller = False  # Whether smaller values are better
       
       def __init__(self, config):
           super(MyMetric, self).__init__(config)
           
       def calculate_metric(self, dataobject):
           # Get required data
           rec_items = dataobject.get('rec.items')
           # Calculate metric
           # ...
           return {'mymetric@10': score}
   ```

### Available Input Data for Metrics

RecBole provides various inputs that can be used by metrics:

| Input | Description |
|-------|-------------|
| rec.items | K recommended items for each user |
| rec.topk | Boolean matrix indicating recommended items in test set |
| rec.meanrank | Mean ranking of positive items for each user |
| rec.score | Raw model output scores |
| data.num_items | Total number of items in dataset |
| data.num_users | Total number of users in dataset |
| data.count_items | Number of interactions per item in training data |
| data.count_users | Number of interactions per user in training data |
| data.label | True labels of input data |

## Custom Neural Network Layers

RecBole provides many neural network layers that you can use to build your models, but you can also create custom layers.

```mermaid
graph TD
    nn.Module --> MLPLayers["MLPLayers"]
    nn.Module --> AttLayer["AttLayer"]
    nn.Module --> TransformerEncoder["TransformerEncoder"]
    nn.Module --> FeedForward["FeedForward"] 
    nn.Module --> CustomLayer["Your Custom Layer"]
```

Sources: [recbole/model/layers.py:30-867]()

### Creating a Custom Layer

1. Import PyTorch's neural network module:
   ```python
   import torch.nn as nn
   ```

2. Create your layer class:
   ```python
   class MyLayer(nn.Module):
       def __init__(self, input_size, hidden_size, output_size):
           super(MyLayer, self).__init__()
           # Initialize network parameters
           self.linear1 = nn.Linear(input_size, hidden_size)
           self.activation = nn.ReLU()
           self.linear2 = nn.Linear(hidden_size, output_size)
           
       def forward(self, x):
           # Implement the forward pass
           hidden = self.activation(self.linear1(x))
           output = self.linear2(hidden)
           return output
   ```

Example: MLPLayers, a common building block in recommendation models (see [recbole/model/layers.py:30-96]())

### Using Custom Layers in Your Models

Once you've created your custom layer, you can use it in your model's `__init__` method:

```python
class MyRecommender(GeneralRecommender):
    def __init__(self, config, dataset):
        super(MyRecommender, self).__init__(config, dataset)
        # Use your custom layer
        self.my_layer = MyLayer(
            input_size=self.embedding_size,
            hidden_size=config['hidden_size'],
            output_size=1
        )
```

## Putting it All Together

The following diagram shows how different custom components interact in the RecBole framework:

```mermaid
graph TD
    subgraph "RecBole Pipeline"
        A["Custom Dataset"] --> B["DataLoader"]
        B --> C["Custom Recommender Model"]
        C --> D["Training Process"]
        D --> E["Evaluation with Custom Metrics"]
        F["Custom Neural Network Layers"] --> C
    end
```

Sources: [.github/workflows/python-package.yml:53-67]()

## Best Practices

1. **Follow the Template**: Implement all required methods from the base class
2. **Configuration**: Use RecBole's configuration system to make your component configurable
3. **Documentation**: Document your component with docstrings explaining parameters and behavior
4. **Testing**: Test your component thoroughly with different datasets and settings
5. **Code Style**: Follow RecBole's coding style for consistency

By following this guide, you can create custom components that integrate seamlessly with the RecBole framework, extending its capabilities for your specific research or application needs.