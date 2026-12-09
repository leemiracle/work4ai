# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a high-level overview of the SERAC (Semi-Parametric Editing with a Retrieval-Augmented Counterfactual Model) repository, a research framework for evaluating and implementing model editing techniques. SERAC enables researchers to modify the behavior of large language models on specific inputs without retraining the entire model, using various algorithmic approaches including the novel SERAC method and several baseline techniques.

The framework supports comparative evaluation across multiple model editing algorithms, datasets, and model architectures. For detailed information about specific algorithms, see [Model Editing Algorithms](#4). For guidance on running experiments, see [Running Experiments](#6.3).

## System Architecture

The SERAC framework follows a modular, configuration-driven architecture that separates algorithmic implementations, model configurations, and experimental settings.

### High-Level System Components

```mermaid
graph TB
    subgraph "Entry Point"
        RunModule["run.py module"]
        HydraConfig["Hydra Configuration System"]
    end
    
    subgraph "Algorithm Layer" 
        EditableModel["EditableModel base class"]
        REPAlg["REP (SERAC)"]
        GTNAlg["GTN (MEND)"] 
        ENNAlg["ENN"]
        FTAlg["FT (Fine-tuning)"]
        LUAlg["LU (Lookup Cache)"]
    end
    
    subgraph "Model Management"
        ModelLoader["get_model() function"]
        BertModel["BertClassifier"] 
        T5Model["T5 models"]
        BlenderModel["BlenderBot models"]
    end
    
    subgraph "Data Processing"
        NQDataset["NQDataset"]
        SentDataset["SentimentDataset"] 
        ZSREDataset["Seq2SeqAugmentedKILT"]
        VitCDataset["VitC"]
    end
    
    subgraph "Configuration Files"
        AlgConfigs["alg/*.yaml files"]
        ModelConfigs["model/*.yaml files"] 
        ExpConfigs["experiment/*.yaml files"]
    end
    
    RunModule --> HydraConfig
    HydraConfig --> AlgConfigs
    HydraConfig --> ModelConfigs
    HydraConfig --> ExpConfigs
    
    AlgConfigs --> EditableModel
    EditableModel --> REPAlg
    EditableModel --> GTNAlg
    EditableModel --> ENNAlg
    EditableModel --> FTAlg
    EditableModel --> LUAlg
    
    ModelConfigs --> ModelLoader
    ModelLoader --> BertModel
    ModelLoader --> T5Model
    ModelLoader --> BlenderModel
    
    ExpConfigs --> NQDataset
    ExpConfigs --> SentDataset
    ExpConfigs --> ZSREDataset
    ExpConfigs --> VitCDataset
```

**Sources:** [README.md:28-42](), [run.py]() (inferred from command structure), configuration files in `alg/`, `model/`, and `experiment/` directories

### Algorithm Implementation Architecture  

```mermaid
graph TB
    subgraph "EditableModel Interface"
        BaseClass["EditableModel"]
        EditMethod["edit(batch) method"]
        GenerateMethod["generate(...) method"]
    end
    
    subgraph "SERAC Implementation"
        REPClass["REP class"]
        ClassifierModel["classifier model"] 
        ReplacementModel["replacement model"]
        Cache["edit_cache storage"]
    end
    
    subgraph "Baseline Implementations"
        GTNClass["GTN class"]
        ENNClass["ENN class"] 
        FTClass["FT class"]
        LUClass["LU class"]
        GradientHooks["gradient hooks"]
        HigherLib["higher library"]
    end
    
    subgraph "Supporting Infrastructure"
        LossFunctions["loss functions"]
        MetricFunctions["metric functions"]
        NeuralNets["neural network modules"]
        BatchSampler["EditBatchSampler"]
    end
    
    BaseClass --> EditMethod
    BaseClass --> GenerateMethod
    
    BaseClass <|-- REPClass
    BaseClass <|-- GTNClass
    BaseClass <|-- ENNClass
    BaseClass <|-- FTClass
    BaseClass <|-- LUClass
    
    REPClass --> ClassifierModel
    REPClass --> ReplacementModel
    REPClass --> Cache
    
    GTNClass --> GradientHooks
    ENNClass --> HigherLib
    
    REPClass --> LossFunctions
    GTNClass --> MetricFunctions
    ENNClass --> NeuralNets
    FTClass --> BatchSampler
```

**Sources:** [editable_model.py]() (base class), [rep.py]() (SERAC), [gtn.py]() (GTN), [enn.py]() (ENN), [ft.py]() (FT), [lu.py]() (LU)

## Core Model Editing Algorithms

The framework implements five distinct model editing approaches, each with different trade-offs between edit quality, computational efficiency, and locality preservation:

| Algorithm | Code Class | Description | Key Features |
|-----------|------------|-------------|--------------|
| **SERAC (REP)** | `REP` | Semi-parametric approach with retrieval-augmented counterfactual model | Classifier-based relevance detection, replacement model, cached edits |
| **GTN (MEND)** | `GTN` | Gradient Transform Networks | Transforms gradients using captured activations |
| **ENN** | `ENN` | Editable Neural Networks | Meta-learning with inner-loop optimization |
| **Fine-tuning** | `FT` | Direct parameter updates | Low-rank approximations, locality preservation |
| **Lookup Cache** | `LU` | Cache-based baseline | Direct output modification, no training required |

**Sources:** [README.md:32-37](), algorithm implementation files in respective directories

## Data Processing Pipeline

The framework supports three primary experimental domains, each with specialized dataset classes:

```mermaid
graph LR
    subgraph "Question Answering"
        ZSREExp["zsre experiment"]
        ZSREData["Seq2SeqAugmentedKILT"]
        T5Large["t5large model"]
    end
    
    subgraph "Fact Checking" 
        FNLIExp["fnli experiment"]
        VitCData["VitC dataset"]
        BertBase["bert-base model"]
    end
    
    subgraph "Sentiment Editing"
        SentExp["sent experiment"] 
        SentData["SentimentDataset"]
        BlenderSmall["blender-small model"]
    end
    
    subgraph "Batch Generation"
        EditInner["edit_inner batches"]
        EditOuter["edit_outer batches"] 
        LocBatches["loc batches"]
        BatchSampler["EditBatchSampler"]
    end
    
    ZSREExp --> ZSREData
    ZSREData --> T5Large
    
    FNLIExp --> VitCData  
    VitCData --> BertBase
    
    SentExp --> SentData
    SentData --> BlenderSmall
    
    ZSREData --> BatchSampler
    VitCData --> BatchSampler
    SentData --> BatchSampler
    
    BatchSampler --> EditInner
    BatchSampler --> EditOuter
    BatchSampler --> LocBatches
```

**Sources:** [README.md:39-42](), dataset classes in data processing modules

## Configuration and Execution

The framework uses Hydra for configuration management, enabling flexible experiment composition through YAML configuration files. The main entry point accepts three key parameters:

- **Algorithm** (`+alg=`): Specifies which editing algorithm to use (`rep`, `gtn`, `enn`, `ft`, `lu`)  
- **Experiment** (`+experiment=`): Defines the task and dataset (`zsre`, `fnli`, `sent`)
- **Model** (`+model=`): Sets the base model architecture (`t5large`, `bert-base`, `blender-small`)

**Execution Pattern:**
```bash
python -m run +alg=rep +experiment=zsre +model=t5large
```

**Sources:** [README.md:28-30](), [README.md:32-42]()

## Framework Capabilities

SERAC provides researchers with:

1. **Comparative Algorithm Evaluation**: Standardized interface for comparing different model editing approaches
2. **Multi-Domain Support**: Evaluation across question answering, fact-checking, and sentiment modification tasks  
3. **Flexible Model Integration**: Support for transformer architectures including T5, BERT, and BlenderBot
4. **Comprehensive Metrics**: Built-in evaluation of edit success, locality preservation, and fluency retention
5. **Reproducible Experiments**: Configuration-driven setup with documented hyperparameters

The framework is designed for research use and implements the methodology described in the ICML 2022 paper "Memory-Based Model Editing at Scale".

**Sources:** [README.md:1-5](), [README.md:44-53](), system architecture as inferred from codebase structure

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This document covers the installation, setup, and basic usage of the SERAC model editing framework. It provides step-by-step instructions for setting up your environment, obtaining required data, and running your first experiments.

For detailed information about the architecture and algorithm implementations, see [Architecture Overview](#3). For comprehensive experiment configuration and evaluation procedures, see [Experiments and Evaluation](#6).

## Prerequisites and Environment Setup

SERAC requires Python 3.7.9 for optimal compatibility, though other versions may work. The framework uses a comprehensive set of dependencies including PyTorch, Transformers, and specialized libraries for meta-learning and gradient manipulation.

### Virtual Environment Creation

Create and activate a Python virtual environment to isolate dependencies:

```bash
python -m venv env
source env/bin/activate  # On Windows: env\Scripts\activate
```

### Dependency Installation

Install all required packages using the provided requirements file:

```bash
pip install -r requirements.txt
```

The framework includes several specialized dependencies:
- Custom `higher` library fork for meta-learning functionality
- Modified `transformers` library with gradient disabling capabilities  
- `hydra-core` for configuration management
- `wandb` for experiment tracking
- `sentence-transformers` for embedding computation

**Installation Flow Diagram**

```mermaid
flowchart TD
    A["Start Setup"] --> B["Create Virtual Environment"]
    B --> C["Activate Environment"]
    C --> D["Install requirements.txt"]
    D --> E["Download Data Archive"]
    E --> F["Extract to serac/ Directory"]
    F --> G["Verify Installation"]
    G --> H["Ready for Experiments"]
    
    D --> D1["hydra-core"]
    D --> D2["torch"]
    D --> D3["higher (custom fork)"]
    D --> D4["transformers (custom fork)"]
    D --> D5["wandb"]
    
    style A fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#9f9,stroke:#333,stroke-width:2px
```

Sources: [README.md:11-18](), [requirements.txt:1-13]()

## Data Setup

The framework requires preprocessed datasets for different experimental tasks. Download the complete data archive from the provided Google Drive link and extract it to the repository root.

### Data Download and Extraction

```bash
# Download from: https://drive.google.com/file/d/1W-7Yb0eMxwZqdr7aeSgvZnbFKkzwavn6/view?usp=sharing
# Extract the archive into the serac/ directory
unzip serac-data.zip -d ./
```

The data archive contains preprocessed datasets for:
- Natural Questions (NQ) for question-answering tasks
- Zero-Shot Relation Extraction (ZSRE) data
- Sentiment analysis datasets
- Fact-checking data (FEVER/VitC)

Sources: [README.md:20-24]()

## Basic Usage and Command Structure

SERAC uses a modular command-line interface powered by Hydra configuration management. The basic execution pattern combines algorithm, experiment, and model specifications.

### Core Command Structure

```bash
python -m run +alg=ALGORITHM +experiment=EXPERIMENT +model=MODEL
```

**Command Component Mapping**

```mermaid
graph TB
    subgraph "CLI Interface"
        CMD["python -m run"]
    end
    
    subgraph "Configuration Components"
        ALG["+alg=ALGORITHM"]
        EXP["+experiment=EXPERIMENT"] 
        MODEL["+model=MODEL"]
    end
    
    subgraph "Algorithm Options"
        REP["rep (SERAC)"]
        GTN["gtn (MEND)"]
        ENN["enn (Editable Neural Networks)"]
        LU["lu (Lookup Cache)"]
        FT["ft (Fine-tuning)"]
    end
    
    subgraph "Experiment Types"
        ZSRE["zsre (Question Answering)"]
        FNLI["fnli (Fact Checking)"]
        SENT["sent (Sentiment Editing)"]
    end
    
    subgraph "Model Configurations"
        T5["t5large"]
        BERT["bert-base"]
        BLENDER["blender-small"]
    end
    
    CMD --> ALG
    CMD --> EXP
    CMD --> MODEL
    
    ALG --> REP
    ALG --> GTN
    ALG --> ENN
    ALG --> LU
    ALG --> FT
    
    EXP --> ZSRE
    EXP --> FNLI
    EXP --> SENT
    
    MODEL --> T5
    MODEL --> BERT
    MODEL --> BLENDER
```

Sources: [README.md:28-42]()

### Valid Configuration Combinations

The framework enforces specific algorithm-experiment-model combinations for optimal compatibility:

| Experiment | Required Model | Compatible Algorithms | Task Description |
|------------|---------------|---------------------|------------------|
| `zsre` | `t5large` | All algorithms | Question-answering with T5 |
| `fnli` | `bert-base` | All algorithms | Fact-checking with BERT |
| `sent` | `blender-small` | All algorithms | Sentiment editing with BlenderBot |

### Example Commands

Run SERAC on question-answering task:
```bash
python -m run +alg=rep +experiment=zsre +model=t5large
```

Run fine-tuning baseline on fact-checking:
```bash
python -m run +alg=ft +experiment=fnli +model=bert-base
```

Run ENN on sentiment editing:
```bash
python -m run +alg=enn +experiment=sent +model=blender-small
```

Sources: [README.md:39-42]()

## Execution Flow and System Integration

The framework integrates multiple subsystems through a centralized execution pipeline that handles configuration loading, model initialization, data processing, and algorithm execution.

**System Execution Flow**

```mermaid
flowchart TD
    A["python -m run"] --> B["Hydra Configuration Manager"]
    B --> C["Load Algorithm Config"]
    B --> D["Load Experiment Config"]
    B --> E["Load Model Config"]
    
    C --> F["alg/*.yaml"]
    D --> G["experiment/*.yaml"]
    E --> H["model/*.yaml"]
    
    F --> I["EditableModel Initialization"]
    G --> J["Dataset Loading"]
    H --> K["Base Model Loading"]
    
    I --> L["Algorithm-Specific Setup"]
    J --> M["Batch Generation"]
    K --> N["Model Preparation"]
    
    L --> O["Training/Editing Process"]
    M --> O
    N --> O
    
    O --> P["Evaluation Metrics"]
    P --> Q["Results Logging"]
    Q --> R["Checkpoint Saving"]
```

Sources: [README.md:28-30]()

## Verification and Next Steps

After successful installation and setup, verify the framework is working correctly by running a simple experiment with the lookup cache baseline, which requires minimal computational resources.

### Quick Verification Test

```bash
python -m run +alg=lu +experiment=sent +model=blender-small
```

This command will:
1. Initialize the lookup cache algorithm (`LookupCache` class)
2. Load sentiment editing data (`SentimentDataset` class)
3. Configure the BlenderBot-small model
4. Execute a minimal editing experiment

For comprehensive experiment configuration options, see [Configuration System](#2.2). For detailed algorithm documentation, see [Model Editing Algorithms](#4).

Sources: [README.md:32-37]()

---

# Page: Installation and Dependencies

# Installation and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)

</details>



This section covers the installation process for the SERAC model editing framework and provides detailed information about its dependencies. The material focuses on setting up the development environment and understanding the role of each dependency in the system. For information about running experiments after installation, see [Running Experiments](#6.3). For details about the configuration system, see [Configuration System](#2.2).

## Overview

The SERAC framework requires a carefully managed set of dependencies to support its multi-algorithm model editing capabilities, data processing pipeline, and experiment management system. The installation process involves setting up PyTorch-based deep learning infrastructure, specialized NLP libraries, and custom forks of key repositories.

## Dependency Architecture

The following diagram illustrates how the main dependencies support different components of the SERAC framework:

### Dependency-Component Mapping

```mermaid
graph TD
    subgraph "Configuration Layer"
        hydra["hydra-core"]
        click_dep["click==7.1.2"]
    end
    
    subgraph "Deep Learning Core"
        torch["torch"]
        transformers_fork["transformers@master"]
        higher_fork["higher@master"]
    end
    
    subgraph "NLP Processing"
        spacy["spacy"]
        allennlp["allennlp"]
        sentence_transformers["sentence-transformers"]
    end
    
    subgraph "Data Management"
        datasets["datasets"]
        jsonlines["jsonlines"]
        numpy["numpy"]
    end
    
    subgraph "Experiment Tracking"
        wandb["wandb"]
    end
    
    subgraph "Framework Components"
        EditableModel["EditableModel"]
        AlgConfigs["Algorithm Configs"]
        DataClasses["Dataset Classes"]
        ModelLoader["Model Loading"]
        ENN_Alg["ENN Algorithm"]
        GTN_Hooks["GTN Hooks"]
        Evaluation["Evaluation Metrics"]
    end
    
    hydra --> AlgConfigs
    click_dep --> spacy
    torch --> EditableModel
    transformers_fork --> ModelLoader
    higher_fork --> ENN_Alg
    spacy --> DataClasses
    allennlp --> DataClasses
    sentence_transformers --> Evaluation
    datasets --> DataClasses
    jsonlines --> DataClasses
    numpy --> EditableModel
    wandb --> Evaluation
```

*Sources: [requirements.txt:1-13]()*

## Installation Process

### Prerequisites

Before installing SERAC, ensure you have:
- Python 3.7 or higher
- Git (for installing custom forks)
- CUDA-compatible GPU (recommended for model training)

### Installation Steps

1. **Clone the repository:**
   ```bash
   git clone https://github.com/eric-mitchell/serac
   cd serac
   ```

2. **Create a virtual environment (recommended):**
   ```bash
   python -m venv serac_env
   source serac_env/bin/activate  # On Windows: serac_env\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

*Sources: [requirements.txt:1-13]()*

## Dependency Categories

### Core Dependencies

The following diagram shows the relationship between dependency categories and the specific packages within each category:

```mermaid
graph LR
    subgraph "Configuration_Management"
        hydra_core["hydra-core"]
        click_lib["click==7.1.2"]
    end
    
    subgraph "Deep_Learning"
        pytorch["torch"] 
        custom_transformers["transformers@master"]
        higher_lib["higher@master"]
    end
    
    subgraph "NLP_Libraries"
        spacy_lib["spacy"]
        allennlp_lib["allennlp"]
        sent_transformers["sentence-transformers"]
    end
    
    subgraph "Data_Processing"
        hf_datasets["datasets"]
        jsonlines_lib["jsonlines"]
        numpy_lib["numpy"]
    end
    
    subgraph "Experiment_Infrastructure"
        wandb_lib["wandb"]
    end
    
    hydra_core --> "Manages algorithm/model/experiment configs"
    click_lib --> "CLI interface with spacy compatibility"
    pytorch --> "Core tensor operations and neural networks"
    custom_transformers --> "Modified for gradient disabling"
    higher_lib --> "Functional models for meta-learning"
    spacy_lib --> "NLP preprocessing and tokenization"
    allennlp_lib --> "Advanced NLP model components"
    sent_transformers --> "Sentence embeddings for evaluation"
    hf_datasets --> "Standardized dataset loading"
    jsonlines_lib --> "JSON-L format data handling"
    numpy_lib --> "Numerical computations"
    wandb_lib --> "Experiment tracking and logging"
```

*Sources: [requirements.txt:1-13]()*

### Configuration Management

| Package | Version | Purpose |
|---------|---------|---------|
| `hydra-core` | Latest | Manages complex experimental configurations through YAML files |
| `click` | 7.1.2 | CLI interface (pinned version for spacy compatibility) |

The `hydra-core` dependency enables the framework's sophisticated configuration system that allows combining different algorithms, models, and experiments. The `click` package is pinned to version 7.1.2 due to compatibility issues with `spacy` in newer versions.

*Sources: [requirements.txt:1,4-5]()*

### Deep Learning Infrastructure

| Package | Source | Purpose |
|---------|--------|---------|
| `torch` | PyPI | Core PyTorch framework for neural network operations |
| `transformers` | Custom fork | Modified Hugging Face transformers with gradient disabling features |
| `higher` | Custom fork | Functional model implementations for meta-learning algorithms |

The framework uses custom forks of both `transformers` and `higher` libraries. The `transformers` fork includes modifications to enable gradient disabling for certain models, while the `higher` fork provides enhanced support for functional models used in the ENN (Editable Neural Networks) algorithm.

*Sources: [requirements.txt:3,7-8]()*

### NLP Processing Libraries

| Package | Purpose |
|---------|---------|
| `spacy` | Text preprocessing, tokenization, and linguistic analysis |
| `allennlp` | Advanced NLP model components and utilities |
| `sentence-transformers` | Sentence embeddings for evaluation metrics |

These libraries support the diverse NLP tasks handled by the framework, including question answering, sentiment analysis, and fact checking.

*Sources: [requirements.txt:5-6,12]()*

### Data Management

| Package | Purpose |
|---------|---------|
| `datasets` | Hugging Face datasets library for standardized data loading |
| `jsonlines` | Handling JSON Lines format data files |
| `numpy` | Numerical computations and array operations |

The data management dependencies enable loading and processing of various datasets used in model editing experiments.

*Sources: [requirements.txt:2,9-10]()*

### Experiment Infrastructure

| Package | Purpose |
|---------|---------|
| `wandb` | Weights & Biases integration for experiment tracking and logging |

The `wandb` dependency provides comprehensive experiment tracking capabilities, allowing researchers to monitor training progress and compare results across different model editing algorithms.

*Sources: [requirements.txt:11]()*

## Special Considerations

### Custom Forks

The framework relies on two custom forks that include modifications not available in the official releases:

1. **`higher@master`**: Enhanced functional model support for meta-learning approaches used in ENN
2. **`transformers@master`**: Gradient disabling capabilities for selective parameter updates

These forks are automatically installed from GitHub when running `pip install -r requirements.txt`.

### Version Compatibility

The `click` package is pinned to version 7.1.2 to maintain compatibility with `spacy`. Using newer versions of `click` may cause installation or runtime issues with NLP processing components.

### GPU Support

While not explicitly listed in requirements, the framework is designed to work with CUDA-enabled PyTorch installations for GPU acceleration during model training and editing operations.

*Sources: [requirements.txt:4-5,7-8]()*

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config/config.yaml](config/config.yaml)

</details>



This document explains the Hydra-based configuration system used in SERAC for managing experiments, algorithms, models, and datasets. The configuration system provides a hierarchical approach to parameter management that allows flexible composition of different experimental settings.

For information about running specific experiments, see [Running Experiments](#6.3). For details about individual algorithm implementations, see [Model Editing Algorithms](#4).

## Configuration Architecture Overview

The SERAC configuration system is built on Hydra and uses a hierarchical structure that separates concerns into distinct configuration categories. This design enables flexible experimentation by allowing users to mix and match different algorithms, models, and datasets.

### Configuration Hierarchy

```mermaid
graph TD
    MainConfig["config.yaml<br/>Main Configuration"]
    
    subgraph "Override Categories"
        AlgConfigs["alg/*.yaml<br/>Algorithm Configs"]
        ModelConfigs["model/*.yaml<br/>Model Configs"] 
        ExpConfigs["experiment/*.yaml<br/>Experiment Configs"]
    end
    
    subgraph "Algorithm Options"
        ENN["enn.yaml"]
        REP["rep.yaml"]
        GTN["gtn.yaml"]
        FT["ft.yaml"]
        LU["lu.yaml"]
    end
    
    subgraph "Model Options"
        BertBase["bert-base.yaml"]
        T5Large["t5large.yaml"]
        BlenderSmall["blender-small.yaml"]
    end
    
    subgraph "Experiment Options"
        FNLI["fnli.yaml"]
        QA["qa.yaml"]
        SENT["sent.yaml"]
    end
    
    MainConfig --> AlgConfigs
    MainConfig --> ModelConfigs
    MainConfig --> ExpConfigs
    
    AlgConfigs --> ENN
    AlgConfigs --> REP
    AlgConfigs --> GTN
    AlgConfigs --> FT
    AlgConfigs --> LU
    
    ModelConfigs --> BertBase
    ModelConfigs --> T5Large
    ModelConfigs --> BlenderSmall
    
    ExpConfigs --> FNLI
    ExpConfigs --> QA
    ExpConfigs --> SENT
```

Sources: [config/config.yaml:1-78](), [README.md:30-42]()

### Configuration-Driven Execution Flow

```mermaid
graph LR
    CLI["python -m run<br/>+alg=rep +experiment=zsre +model=t5large"]
    
    subgraph "Hydra Processing"
        HydraCore["Hydra Configuration Manager"]
        ConfigMerge["Configuration Merging"]
    end
    
    subgraph "Configuration Files"
        MainConf["config.yaml"]
        AlgConf["alg/rep.yaml"]
        ModelConf["model/t5large.yaml"] 
        ExpConf["experiment/zsre.yaml"]
    end
    
    subgraph "Runtime Objects"
        EditableModel["EditableModel Instance<br/>(REP Algorithm)"]
        BaseModel["T5 Model Instance"]
        Dataset["ZSRE Dataset Instance"]
    end
    
    CLI --> HydraCore
    HydraCore --> ConfigMerge
    
    ConfigMerge --> MainConf
    ConfigMerge --> AlgConf
    ConfigMerge --> ModelConf
    ConfigMerge --> ExpConf
    
    MainConf --> EditableModel
    AlgConf --> EditableModel
    ModelConf --> BaseModel
    ExpConf --> Dataset
```

Sources: [README.md:28-42](), [config/config.yaml:72-77]()

## Main Configuration File

The primary configuration file `config.yaml` contains default settings and global parameters that apply across all experiments. This file serves as the foundation that other configuration files build upon.

### Core Parameters

The main configuration defines several categories of parameters:

| Parameter Category | Key Examples | Purpose |
|-------------------|-------------|----------|
| Training | `lr`, `edit_lr`, `batch_size`, `max_iters` | Control training process |
| Loss Weighting | `cedit`, `cloc`, `cbase` | Balance different loss components |
| Model Management | `model_save_pt`, `archive`, `half` | Model saving and loading |
| Data Processing | `n_edits`, `rephrase`, `hard_neg` | Data augmentation settings |
| Evaluation | `val_interval`, `val_steps`, `final_eval` | Evaluation configuration |
| Infrastructure | `device`, `grad_clip`, `dropout` | Hardware and training stability |

### Configuration Sections

The main config file is organized into logical sections:

- **Root level**: Global training and infrastructure parameters
- **`model:`**: Model-specific settings like checkpoint paths
- **`data:`**: Dataset paths and processing options
- **`eval:`**: Evaluation settings and logging options  
- **`hydra:`**: Hydra framework configuration for output directories

Sources: [config/config.yaml:1-78]()

## Configuration Categories

### Algorithm Configuration (`alg/`)

Algorithm configurations specify parameters specific to each model editing approach. Each algorithm inherits from the base `EditableModel` class but requires different hyperparameters and training procedures.

Available algorithms:
- `rep`: SERAC algorithm with classifier and replacement model
- `enn`: Editable Neural Networks using meta-learning
- `gtn`: Gradient Transform Networks
- `ft`: Fine-tuning baseline with locality preservation
- `lu`: Lookup cache baseline

### Model Configuration (`model/`)

Model configurations define the base model architecture and associated parameters:

- `bert-base`: BERT base model for classification tasks
- `t5large`: T5 large model for sequence-to-sequence tasks  
- `blender-small`: BlenderBot small model for dialogue tasks

### Experiment Configuration (`experiment/`)

Experiment configurations specify dataset-specific parameters and task definitions:

- `fnli`: Fact-checking using natural language inference
- `qa`: Question-answering tasks (typically ZSRE)
- `sent`: Sentiment editing tasks

Sources: [README.md:32-42]()

## Parameter Override System

The configuration system uses Hydra's override syntax to compose experiments dynamically. Parameters can be overridden at multiple levels:

### Override Syntax

```bash
python -m run +alg=rep +experiment=zsre +model=t5large
```

The `+` prefix indicates that these are configuration group overrides that select specific configuration files from their respective directories.

### Parameter Precedence

Configuration precedence follows Hydra's standard hierarchy:

1. Command-line overrides (highest precedence)
2. Configuration group overrides (`+alg=`, `+model=`, etc.)
3. Main configuration file defaults (lowest precedence)

### Dynamic Parameter Setting

Individual parameters can be overridden directly:

```bash
python -m run +alg=rep lr=1e-4 batch_size=4
```

Sources: [README.md:28-31]()

## Hydra Integration

### Directory Management

Hydra automatically manages output directories using timestamp-based naming:

```yaml
hydra:
  run:
    dir: ./outputs/${now:%Y-%m-%d_%H-%M-%S_%f${uuid:}}
  sweep:
    dir: ./outputs/${now:%Y-%m-%d_%H-%M-%S_%f}
    subdir: ${hydra.job.num}
```

### Runtime Variables

The configuration system uses Hydra's interpolation features for dynamic path resolution:

- `${hydra:runtime.cwd}`: Current working directory
- `${now:%Y-%m-%d_%H-%M-%S_%f}`: Timestamp formatting
- `${uuid:}`: Unique identifier generation

### Configuration Validation

Hydra provides automatic validation of configuration structure and detects missing required parameters or invalid combinations before execution begins.

Sources: [config/config.yaml:72-78](), [config/config.yaml:50-55]()

## Configuration-Driven Experiment Execution

### Experiment Validation

The system enforces certain constraints between configuration choices:

| Experiment | Required Model | Rationale |
|------------|---------------|-----------|
| `zsre` | `t5large` | Question-answering requires seq2seq model |
| `fnli` | `bert-base` | Fact-checking uses classification |
| `sent` | `blender-small` | Sentiment editing uses dialogue model |

### Runtime Configuration Access

During execution, the merged configuration is accessible throughout the codebase via Hydra's configuration object, enabling consistent parameter usage across all components.

The configuration system drives the instantiation of:
- `EditableModel` implementations based on `alg` selection
- Base model architectures based on `model` selection  
- Dataset classes based on `experiment` selection
- Training loops with parameters from merged configuration

Sources: [README.md:39-42]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [editable_model.py](editable_model.py)
- [models.py](models.py)

</details>



This document provides a comprehensive overview of the SERAC system architecture, focusing on the core abstractions, infrastructure components, and how they interact to enable model editing research. The material covers the foundational classes, model management systems, and supporting infrastructure that enable the implementation of various model editing algorithms.

For details on specific editing algorithms, see [Model Editing Algorithms](#4). For information about data processing components, see [Data Processing](#5). For configuration details, see [Configuration System](#2.2).

## System Architecture Overview

The SERAC framework is built around a modular architecture that separates concerns between model editing algorithms, base model management, and supporting infrastructure. The system uses a configuration-driven approach with Hydra to manage complex experimental setups.

### Core System Components

```mermaid
graph TB
    subgraph "Configuration Layer"
        HydraConfig["Hydra Configuration Manager"]
        AlgConfigs["Algorithm Configs (alg/*.yaml)"]
        ModelConfigs["Model Configs (model/*.yaml)"]
        ExpConfigs["Experiment Configs (experiment/*.yaml)"]
    end
    
    subgraph "Core Abstractions"
        EditableModel["EditableModel Base Class"]
        ModelLoader["get_model() Function"]
        TokenizerLoader["get_tokenizer() Function"]
    end
    
    subgraph "Model Management"
        BertClassifier["BertClassifier"]
        CastModule["CastModule"]
        TransformerModels["Transformer Models (T5, BERT, BlenderBot)"]
        DropoutReplace["replace_dropout() Function"]
    end
    
    subgraph "Algorithm Implementations"
        REPAlg["REP/SERAC Algorithm"]
        ENNAlg["ENN Algorithm"] 
        FTAlg["FT Algorithm"]
        GTNAlg["GTN Algorithm"]
        LUAlg["LU Algorithm"]
    end
    
    subgraph "Infrastructure"
        LossFunctions["Loss Functions (masked_log_probs)"]
        Metrics["Evaluation Metrics"]
        NeuralNets["Neural Network Components"]
        Hooks["Gradient Hooks"]
    end
    
    HydraConfig --> EditableModel
    AlgConfigs --> REPAlg
    AlgConfigs --> ENNAlg
    AlgConfigs --> FTAlg
    AlgConfigs --> GTNAlg
    AlgConfigs --> LUAlg
    
    ModelConfigs --> ModelLoader
    ModelLoader --> BertClassifier
    ModelLoader --> TransformerModels
    ModelLoader --> CastModule
    
    EditableModel --> REPAlg
    EditableModel --> ENNAlg
    EditableModel --> FTAlg
    EditableModel --> GTNAlg
    EditableModel --> LUAlg
    
    REPAlg --> LossFunctions
    ENNAlg --> Hooks
    FTAlg --> Metrics
    GTNAlg --> NeuralNets
```

**Sources:** [editable_model.py:1-37](), [models.py:90-185]()

## EditableModel Base Class

The `EditableModel` class serves as the foundational abstraction for all model editing algorithms in the framework. It defines a common interface that enables different editing approaches to be used interchangeably while maintaining consistent behavior across the system.

### EditableModel Interface

```mermaid
classDiagram
    class EditableModel {
        +model
        +config
        +model_constructor
        +edit_loss_fn
        +loc_loss_fn
        +__init__(model, config, model_constructor)
        +edit(batch, condition, detach_history)
        +forward(*inputs, **kwargs)
        +outer_parameters(grouped)
        +generate(*args, **kwargs)
        +base_loss(input_ids, attention_masks, label_ids)
    }
    
    class REPAlgorithm {
        +edit(batch, condition, detach_history)
        +forward(*inputs, **kwargs)
    }
    
    class ENNAlgorithm {
        +edit(batch, condition, detach_history)
        +forward(*inputs, **kwargs)
    }
    
    class FTAlgorithm {
        +edit(batch, condition, detach_history)
        +forward(*inputs, **kwargs)
    }
    
    EditableModel <|-- REPAlgorithm
    EditableModel <|-- ENNAlgorithm
    EditableModel <|-- FTAlgorithm
```

The `EditableModel` class provides several key components:

- **Model Wrapper**: Wraps the underlying transformer model and provides a consistent interface
- **Loss Functions**: Defines `edit_loss_fn` and `loc_loss_fn` using `masked_log_probs` for computing editing and locality losses
- **Forward Pass**: Delegates to the underlying model through `_logits` utility function
- **Abstract Edit Method**: Defines the `edit()` method that must be implemented by subclasses
- **Parameter Management**: Provides `outer_parameters()` method for optimization

**Sources:** [editable_model.py:7-36]()

## Model Management Infrastructure

The system includes sophisticated model loading and management capabilities that handle various transformer architectures, custom modifications, and precision optimizations.

### Model Loading Architecture

```mermaid
graph TD
    subgraph "get_model Function Flow"
        ConfigInput["Config Input"]
        ClassCheck["config.model.class_name Check"]
        BertPath["BertClassifier Creation"]
        TransformerPath["Transformers Library Loading"]
        StateDict["State Dict Loading (config.model.pt)"]
        DropoutConfig["Dropout Configuration"]
        PrecisionHandling["Precision Handling (half/no_grad_layers)"]
        CastModuleWrap["CastModule Wrapping"]
        InnerParamValidation["Inner Parameters Validation"]
        ModelReturn["Model Return"]
    end
    
    ConfigInput --> ClassCheck
    ClassCheck -->|"BertClassifier"| BertPath
    ClassCheck -->|"Other"| TransformerPath
    BertPath --> StateDict
    TransformerPath --> StateDict
    StateDict --> DropoutConfig
    DropoutConfig --> PrecisionHandling
    PrecisionHandling --> CastModuleWrap
    CastModuleWrap --> InnerParamValidation
    InnerParamValidation --> ModelReturn
```

### Key Model Management Components

| Component | Purpose | Location |
|-----------|---------|----------|
| `get_model()` | Main model loading function with configuration support | [models.py:90-185]() |
| `BertClassifier` | Custom BERT-based classifier for relevance detection | [models.py:46-72]() |
| `CastModule` | Precision casting wrapper for mixed-precision training | [models.py:13-44]() |
| `replace_dropout()` | Dropout replacement with fixable dropout modules | [models.py:74-88]() |
| `get_tokenizer()` | Tokenizer loading with configuration support | [models.py:188-190]() |

The `get_model()` function handles several advanced features:

- **Multi-Architecture Support**: Supports both custom classes like `BertClassifier` and standard transformers
- **State Dict Loading**: Loads pretrained weights with automatic prefix handling
- **Precision Optimization**: Supports half-precision with `CastModule` wrapping for gradient computation
- **Dropout Configuration**: Global dropout rate setting across model components
- **Layer Freezing**: Supports freezing lower layers while keeping upper layers trainable

**Sources:** [models.py:90-185](), [models.py:46-72](), [models.py:13-44]()

## Configuration System Architecture

The framework uses Hydra for hierarchical configuration management, enabling complex experimental setups with algorithm, model, and experiment-specific parameters.

### Configuration Hierarchy

```mermaid
graph LR
    subgraph "Configuration Files"
        MainConfig["config.yaml"]
        AlgYamls["alg/enn.yaml<br/>alg/ft.yaml<br/>alg/gtn.yaml<br/>alg/lu.yaml<br/>alg/rep.yaml"]
        ModelYamls["model/bert-base.yaml<br/>model/blender-small.yaml<br/>model/t5large.yaml"]
        ExpYamls["experiment/fnli.yaml<br/>experiment/qa.yaml<br/>experiment/sent.yaml"]
    end
    
    subgraph "Runtime Configuration"
        HydraComposer["Hydra Composer"]
        FinalConfig["Final Merged Config"]
    end
    
    subgraph "System Components"
        EditableModelInit["EditableModel.__init__()"]
        ModelLoader["get_model()"]
        DatasetLoader["Dataset Loading"]
    end
    
    MainConfig --> HydraComposer
    AlgYamls --> HydraComposer
    ModelYamls --> HydraComposer
    ExpYamls --> HydraComposer
    
    HydraComposer --> FinalConfig
    FinalConfig --> EditableModelInit
    FinalConfig --> ModelLoader
    FinalConfig --> DatasetLoader
```

The configuration system enables:

- **Modular Composition**: Separate configuration files for algorithms, models, and experiments
- **Override Capability**: Command-line parameter overrides for experimentation
- **Validation**: Automatic validation of model parameters against actual model structure
- **Precision Control**: Configuration-driven mixed precision and layer freezing

**Sources:** [models.py:131-134](), [editable_model.py:8-13]()

## Training and Evaluation Infrastructure

The framework includes specialized infrastructure for model editing training and evaluation, including custom loss functions, gradient handling, and precision management.

### Infrastructure Components

```mermaid
graph TB
    subgraph "Loss and Metrics"
        MaskedLogProbs["masked_log_probs()"]
        EditLossFn["edit_loss_fn"]
        LocLossFn["loc_loss_fn"] 
        ShiftTargets["shift_targets()"]
    end
    
    subgraph "Model Utilities"
        LogitsUtil["_logits()"]
        ForwardPass["EditableModel.forward()"]
        GenerateMethod["EditableModel.generate()"]
    end
    
    subgraph "Precision Management"
        CastModuleComp["CastModule"]
        InCast["in_cast: torch.dtype"]
        OutCast["out_cast: torch.dtype"]
        CastMethod["cast() method"]
    end
    
    subgraph "Optimization"
        OuterParams["outer_parameters()"]
        GroupedParams["grouped=True/False"]
        LearningRate["config.lr"]
    end
    
    EditLossFn --> MaskedLogProbs
    LocLossFn --> MaskedLogProbs
    MaskedLogProbs --> ShiftTargets
    
    ForwardPass --> LogitsUtil
    
    InCast --> CastMethod
    OutCast --> CastMethod
    CastMethod --> CastModuleComp
    
    OuterParams --> GroupedParams
    GroupedParams --> LearningRate
```

### Key Infrastructure Features

The training infrastructure provides:

- **Unified Loss Functions**: Both editing and locality losses use `masked_log_probs` with configurable target shifting
- **Flexible Forward Pass**: Consistent logit extraction through `_logits` utility across different model types
- **Precision Casting**: `CastModule` enables mixed-precision training with automatic type casting
- **Parameter Grouping**: Support for grouped parameters with different learning rates
- **Generation Support**: Direct delegation to underlying model's generation capabilities

The `EditableModel` base class integrates these infrastructure components to provide a consistent interface across all editing algorithms while allowing for algorithm-specific customizations.

**Sources:** [editable_model.py:15-24](), [models.py:13-44](), [editable_model.py:26-33]()

---

# Page: EditableModel Base Class

# EditableModel Base Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [editable_model.py](editable_model.py)

</details>



This document covers the `EditableModel` base class, which serves as the foundational abstraction for all model editing algorithms in the SERAC framework. The class defines the common interface and shared functionality that all editing algorithms must implement or inherit.

For information about specific algorithm implementations, see [Model Editing Algorithms](#4). For details about the core infrastructure components, see [Core Infrastructure](#3.2).

## Purpose and Architecture

The `EditableModel` class is the central abstraction that unifies different model editing approaches under a common interface. It wraps a base neural network model and provides the necessary methods and utilities for performing model edits while maintaining compatibility with the broader training and evaluation pipeline.

```mermaid
graph TB
    subgraph "Base Class Layer"
        EditableModel["EditableModel"]
    end
    
    subgraph "Algorithm Implementations"
        ENN["ENN"]
        FT["FT"]
        GTN["GTN"] 
        LU["LU"]
        REP["REP/SERAC"]
    end
    
    subgraph "Core Components"
        BaseModel["model (T5/BERT/BlenderBot)"]
        Config["config"]
        ModelConstructor["model_constructor"]
        EditLossFunc["edit_loss_fn"]
        LocLossFunc["loc_loss_fn"]
    end
    
    EditableModel --> ENN
    EditableModel --> FT
    EditableModel --> GTN
    EditableModel --> LU
    EditableModel --> REP
    
    EditableModel --> BaseModel
    EditableModel --> Config
    EditableModel --> ModelConstructor
    EditableModel --> EditLossFunc
    EditableModel --> LocLossFunc
```

**Sources:** [editable_model.py:1-37]()

## Class Structure and Initialization

The `EditableModel` class inherits from `torch.nn.Module` and is initialized with three key components:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `model` | Neural network model | The base model to be edited (T5, BERT, BlenderBot, etc.) |
| `config` | Configuration object | Contains hyperparameters and algorithm-specific settings |
| `model_constructor` | Constructor function | Used for creating new model instances during editing |

The initialization process at [editable_model.py:8-19]() sets up shared loss functions that are used across all editing algorithms. Both `edit_loss_fn` and `loc_loss_fn` are configured to use the `masked_log_probs` function with target shifting based on the model configuration.

**Sources:** [editable_model.py:8-19]()

## Core Method Interface

The `EditableModel` class defines several key methods that form the contract for all editing algorithms:

```mermaid
graph LR
    subgraph "Abstract Methods"
        Edit["edit()"]
        BaseLoss["base_loss()"]
    end
    
    subgraph "Implemented Methods"
        Forward["forward()"]
        Generate["generate()"]
        OuterParams["outer_parameters()"]
    end
    
    subgraph "Internal Functions"
        EditLoss["_edit_loss_fn"]
        LocLoss["loc_loss_fn"]
    end
    
    Edit --> EditLoss
    BaseLoss --> LocLoss
    Forward --> Generate
    OuterParams --> Forward
```

**Sources:** [editable_model.py:20-37]()

### Abstract Methods

The following methods must be implemented by subclasses:

- **`edit(batch, condition=None, detach_history=False)`** at [editable_model.py:20-21](): The core editing method that applies modifications to the model based on the provided batch of edit examples
- **`base_loss(input_ids, attention_masks, label_ids)`** at [editable_model.py:35-36](): Computes the base loss for the model before any edits are applied

### Implemented Methods

The base class provides default implementations for:

- **`forward(*inputs, **kwargs)`** at [editable_model.py:23-24](): Forwards inputs through the wrapped model and extracts logits using the `_logits` utility function
- **`generate(*args, **kwargs)`** at [editable_model.py:32-33](): Delegates text generation to the underlying model's generate method
- **`outer_parameters(grouped=False)`** at [editable_model.py:26-30](): Returns model parameters for optimization, with optional grouping for different learning rates

**Sources:** [editable_model.py:20-36]()

## Loss Function Configuration

The `EditableModel` base class establishes a standardized approach to loss computation across all editing algorithms. The loss functions are configured during initialization and use the `masked_log_probs` utility:

```mermaid
graph TD
    subgraph "Loss Function Setup"
        InitPhase["__init__()"]
        CreateLoss["_edit_loss_fn creation"]
        MaskedLogProbs["masked_log_probs()"]
        ShiftTargets["shift_targets()"]
    end
    
    subgraph "Loss Function Usage"
        EditLoss["edit_loss_fn"]
        LocLoss["loc_loss_fn"]
        AlgorithmEdit["Algorithm edit() methods"]
    end
    
    InitPhase --> CreateLoss
    CreateLoss --> MaskedLogProbs
    CreateLoss --> ShiftTargets
    CreateLoss --> EditLoss
    CreateLoss --> LocLoss
    EditLoss --> AlgorithmEdit
    LocLoss --> AlgorithmEdit
```

The loss functions at [editable_model.py:15-18]() are configured to:
- Use masked log probabilities for proper handling of padded sequences
- Apply target shifting based on the model configuration (important for decoder-only models)
- Provide consistent loss computation across different editing algorithms

**Sources:** [editable_model.py:15-18](), [losses.py](), [utils.py]()

## Integration with Algorithm Implementations

The `EditableModel` base class serves as the foundation for five different editing algorithms, each implementing the abstract methods according to their specific approach:

| Algorithm | Edit Strategy | Key Implementation Details |
|-----------|---------------|---------------------------|
| **REP/SERAC** | Classifier + Replacement Model | Uses cache-based editing with relevance classification |
| **ENN** | Meta-learning | Implements inner-loop optimization with the Higher library |
| **FT** | Fine-tuning | Direct parameter updates with locality preservation |
| **GTN** | Gradient Transform | Captures activations and transforms gradients |
| **LU** | Lookup Cache | Direct output modification without training |

Each implementation must provide its own `edit()` method that follows the signature defined in the base class but implements algorithm-specific logic for modifying model behavior.

**Sources:** [editable_model.py:20-21]()

## Configuration and Model Management

The base class maintains references to the original model and its configuration, enabling algorithm implementations to:
- Access the underlying model architecture and parameters
- Use configuration settings for hyperparameters and behavior control
- Create new model instances when needed using the `model_constructor`

The `outer_parameters()` method at [editable_model.py:26-30]() provides a standardized way for optimization routines to access model parameters, with support for grouped parameters that can have different learning rates.

**Sources:** [editable_model.py:8-14](), [editable_model.py:26-30]()

---

# Page: Core Infrastructure

# Core Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hooks.py](hooks.py)
- [losses.py](losses.py)
- [metrics.py](metrics.py)
- [models.py](models.py)
- [nn.py](nn.py)

</details>



This document covers the supporting infrastructure components that underpin the SERAC framework, including model loading and management, loss functions, evaluation metrics, neural network modules, and gradient capture mechanisms. These components provide the foundational building blocks used by all model editing algorithms.

For information about the base `EditableModel` abstraction that algorithms inherit from, see [EditableModel Base Class](#3.1). For details on specific algorithm implementations, see [Model Editing Algorithms](#4).

## Model Management Infrastructure

The model management system provides unified loading, configuration, and initialization of transformer models and custom classifiers through the `get_model()` and `get_tokenizer()` functions.

```mermaid
graph TD
    Config["config.model"] --> GetModel["get_model()"]
    GetModel --> ClassCheck{"model.class_name == 'BertClassifier'?"}
    
    ClassCheck -->|Yes| BertClass["BertClassifier(config.model.name)"]
    ClassCheck -->|No| TransformerClass["transformers.{class_name}.from_pretrained()"]
    
    BertClass --> ModelInit["Model Initialization"]
    TransformerClass --> ModelInit
    
    ModelInit --> PTCheck{"config.model.pt exists?"}
    PTCheck -->|Yes| LoadState["torch.load() & load_state_dict()"]
    PTCheck -->|No| DropoutConfig["Dropout Configuration"]
    LoadState --> DropoutConfig
    
    DropoutConfig --> GradLayers{"config.no_grad_layers?"}
    GradLayers -->|Yes| HalfPrec["Half Precision Setup"]
    GradLayers -->|No| FinalModel["Configured Model"]
    HalfPrec --> CastModules["CastModule Wrapping"]
    CastModules --> FinalModel
    
    GetTokenizer["get_tokenizer()"] --> TokenizerClass["transformers.{tokenizer_class}"]
    TokenizerClass --> TokenizerModel["from_pretrained()"]
```

**Sources:** [models.py:90-186]()

### BertClassifier

The `BertClassifier` provides a wrapper around BERT models with a linear classification head, supporting both BERT and AutoModel architectures with configurable hidden dimensions.

```mermaid
graph LR
    Input["input_ids, attention_mask"] --> BertModel["self.model (BERT/AutoModel)"]
    BertModel --> ModelOutput["model_output"]
    ModelOutput --> PoolerCheck{"pooler_output exists?"}
    
    PoolerCheck -->|Yes| PoolerOut["model_output.pooler_output"]
    PoolerCheck -->|No| CLSToken["model_output.last_hidden_state[:, 0]"]
    
    PoolerOut --> Classifier["self.classifier (Linear)"]
    CLSToken --> Classifier
    Classifier --> Predictions["pred"]
    
    Predictions --> HiddenCheck{"output_hidden_states?"}
    HiddenCheck -->|Yes| ReturnBoth["return pred, last_hidden_state"]
    HiddenCheck -->|No| ReturnPred["return pred"]
```

**Sources:** [models.py:46-72]()

### CastModule and Precision Handling

The `CastModule` wrapper enables mixed precision training by automatically casting inputs and outputs between different torch dtypes, essential for memory optimization with large models.

**Sources:** [models.py:13-44](), [models.py:136-184]()

## Loss Functions and Metrics

The framework implements specialized loss functions for model editing tasks and comprehensive evaluation metrics to assess editing success and side effects.

```mermaid
graph TD
    Predictions["Model Predictions"] --> MaskedLogProbs["masked_log_probs()"]
    MaskedLogProbs --> ShapeCheck{"pred.shape[-1] == 1?"}
    
    ShapeCheck -->|Yes| BinaryLogProbs["binary_log_probs()"]
    ShapeCheck -->|No| MulticlassLogProbs["multiclass_log_probs()"]
    
    BinaryLogProbs --> BinaryMetrics["acc, log_prob, nll"]
    MulticlassLogProbs --> ClassMetrics["acc, log_prob, nll, n_tokens"]
    
    ClassMetrics --> SentimentCheck{"'inner_sent' in kwargs?"}
    SentimentCheck -->|Yes| ESSentiment["es_sentiment()"]
    SentimentCheck -->|No| StandardMetrics["Standard Metrics"]
    
    ESSentiment --> SentimentMetrics["acc_sent, z_sent, z_topic"]
    
    PreLogits["Pre-edit Logits"] --> KLLoc["kl_loc_loss()"]
    PostLogits["Post-edit Logits"] --> KLLoc
    KLLoc --> LocalityLoss["Locality Preservation Loss"]
    
    PreLogits --> RetainRate["retain_rate()"]
    PostLogits --> RetainRate
    RetainRate --> RetentionMetric["Retention Score"]
```

**Sources:** [losses.py:128-141](), [losses.py:45-62](), [losses.py:64-126](), [losses.py:21-43](), [metrics.py:5-33](), [metrics.py:112-136]()

### Key Loss Functions

| Function | Purpose | Key Features |
|----------|---------|-------------|
| `masked_log_probs()` | Main loss computation | Handles both binary and multiclass cases |
| `binary_log_probs()` | Binary classification | Returns accuracy, log probability, NLL |
| `multiclass_log_probs()` | Sequence/multiclass | Supports shifting, masking, sentiment editing |
| `balanced_bce()` | Balanced binary cross-entropy | Handles class imbalance |
| `kl_loc_loss()` | Locality preservation | KL divergence between pre/post edit distributions |

**Sources:** [losses.py:7-19](), [losses.py:21-43](), [losses.py:45-62](), [losses.py:64-126]()

### Evaluation Metrics

The `es_sentiment()` function computes sentiment editing success through two components: sentiment accuracy (`z_sent`) and topic preservation (`z_topic`), combined as `es_sent = z_sent * z_topic`.

**Sources:** [metrics.py:5-33]()

## Neural Network Components

The framework provides specialized neural network modules optimized for model editing tasks, including identity-initialized networks and low-rank approximations.

```mermaid
graph TD
    MLPBase["MLP Base Class"] --> MLPVariants["MLP Variants"]
    MLPVariants --> StandardMLP["MLP (standard)"]
    MLPVariants --> IDMLP["IDMLP (identity init)"]
    MLPVariants --> LatentIDMLP["LatentIDMLP (latent space)"]
    MLPVariants --> LightIDMLP["LightIDMLP (lightweight)"]
    
    LinearBase["Linear Layer Base"] --> LinearVariants["Linear Variants"]
    LinearVariants --> LRLinear["LRLinear (low-rank)"]
    LinearVariants --> KLinear["KLinear (Kronecker)"]
    
    LRLinear --> ModeShift["Mode-specific transformations"]
    LRLinear --> RankApprox["U @ V factorization"]
    
    DropoutBase["nn.Dropout"] --> FixableDropout["FixableDropout"]
    FixableDropout --> SeedControl["Deterministic masking"]
    
    IDMLP --> LRComponents["LRLinear layers"]
    StandardMLP --> RegularLinear["nn.Linear layers"]
```

**Sources:** [nn.py:243-334](), [nn.py:76-102](), [nn.py:104-143](), [nn.py:53-74](), [nn.py:192-241](), [nn.py:145-191](), [nn.py:12-41]()

### MLP Architecture Variants

| Class | Initialization | Use Case | Key Features |
|-------|---------------|----------|-------------|
| `MLP` | Xavier/Orthogonal | General purpose | Standard feedforward networks |
| `IDMLP` | Identity | Fine-tuning | Residual connections, starts as identity |
| `LatentIDMLP` | Identity output | Compressed editing | Latent space transformations |
| `LightIDMLP` | Zero output weights | Lightweight editing | Minimal parameter updates |

**Sources:** [nn.py:243-334](), [nn.py:76-102](), [nn.py:104-143](), [nn.py:53-74]()

### Low-Rank Linear Layers

The `LRLinear` class implements low-rank matrix factorization `W = UV^T` with optional mode-specific scaling and shifting, enabling parameter-efficient model modifications.

**Sources:** [nn.py:192-241]()

## Gradient Hook System

The gradient capture system enables algorithms like GTN to intercept and modify gradients during backpropagation by attaching forward and backward hooks to target model parameters.

```mermaid
graph TD
    HookModel["hook_model(model, pnames)"] --> GetModules["parent_module() for each pname"]
    GetModules --> RegisterHooks["Register forward & backward hooks"]
    
    ForwardPass["Forward Pass"] --> ForwardHook["linear_forward_hook()"]
    ForwardHook --> CaptureX["mod.weight.__x__ = activations[0].detach()"]
    
    BackwardPass["Backward Pass"] --> BackwardHook["linear_backward_hook()"]
    BackwardHook --> CheckX{"hasattr(mod.weight, '__x__')?"}
    CheckX -->|Yes| CaptureDelta["mod.weight.__delta__ = grad_out[0].detach()"]
    CheckX -->|No| PrintWarning["Print warning message"]
    
    CaptureX --> GTNAlgorithm["Available for GTN algorithm"]
    CaptureDelta --> GTNAlgorithm
    
    RegisterHooks --> StoreHandles["model.handles = handles"]
```

**Sources:** [hooks.py:22-29](), [hooks.py:17-20](), [hooks.py:4-15]()

### Hook Mechanism

The hook system captures intermediate activations (`__x__`) during forward passes and gradient information (`__delta__`) during backward passes, storing them as attributes on module weights for later retrieval by editing algorithms.

**Sources:** [hooks.py:4-29]()

---

# Page: Model Editing Algorithms

# Model Editing Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [algs/enn.py](algs/enn.py)
- [algs/ft.py](algs/ft.py)
- [algs/gtn.py](algs/gtn.py)
- [algs/lu.py](algs/lu.py)
- [algs/rep.py](algs/rep.py)

</details>



This document provides a comprehensive overview of the five model editing algorithms implemented in the SERAC framework. These algorithms represent different approaches to modifying neural language models' behavior on specific inputs without retraining the entire model. For information about the base architecture that these algorithms extend, see [EditableModel Base Class](#3.1). For details about running experiments with these algorithms, see [Running Experiments](#6.3).

## Algorithm Overview

The SERAC framework implements five distinct model editing approaches, each inheriting from the `EditableModel` base class and implementing different strategies for targeted parameter or behavior modification:

```mermaid
graph TB
    subgraph "Model Editing Algorithms"
        EditableModel["EditableModel<br/>Base Class"]
        REP["REP (SERAC)<br/>Classifier + Replacement<br/>Cache-based"]
        ENN["ENN<br/>Meta-learning<br/>Inner-loop optimization"]
        FT["FT<br/>Fine-tuning<br/>Residual updates"]
        GTN["GTN<br/>Gradient transforms<br/>Hook-based capture"]
        LU["LU<br/>Lookup cache<br/>Direct output modification"]
    end
    
    subgraph "Core Components"
        Higher["higher library<br/>Meta-learning"]
        Hooks["hooks.py<br/>Gradient capture"]
        Classifier["BertClassifier<br/>Relevance scoring"]
        Cache["Memory cache<br/>Input/label storage"]
    end
    
    EditableModel --> REP
    EditableModel --> ENN
    EditableModel --> FT
    EditableModel --> GTN
    EditableModel --> LU
    
    ENN --> Higher
    GTN --> Hooks
    REP --> Classifier
    REP --> Cache
    LU --> Cache
```

**Sources:** [algs/rep.py:19-362](), [algs/enn.py:13-71](), [algs/ft.py:12-121](), [algs/gtn.py:119-256](), [algs/lu.py:10-90]()

## Algorithm Architecture Comparison

The five algorithms employ fundamentally different architectural strategies for model editing:

```mermaid
graph TD
    subgraph "Input Processing"
        Input["Input Batch<br/>{input_ids, labels}"]
    end
    
    subgraph "REP Algorithm"
        REPClassifier["self.classifier<br/>BertClassifier"]
        REPReplacement["self.replacement<br/>Counterfactual model"]
        REPCache["self.cache_inputs<br/>self.cache_labels"]
        Input --> REPClassifier
        REPClassifier --> REPReplacement
        REPCache --> REPReplacement
    end
    
    subgraph "ENN Algorithm" 
        ENNOptim["torch.optim.SGD<br/>Inner optimizer"]
        ENNHigher["higher.innerloop_ctx<br/>Functional model"]
        ENNSteps["config.enn.n_edit_steps<br/>Meta-learning loops"]
        Input --> ENNOptim
        ENNOptim --> ENNHigher
        ENNHigher --> ENNSteps
    end
    
    subgraph "GTN Algorithm"
        GTNHooks["hook_model()<br/>Capture __x__, __delta__"]
        GTNTransform["GradientTransform<br/>MLP networks"]
        GTNUpdate["Parameter updates<br/>Transformed gradients"]
        Input --> GTNHooks
        GTNHooks --> GTNTransform
        GTNTransform --> GTNUpdate
    end
    
    subgraph "FT Algorithm"
        FTResiduals["packed_residuals<br/>Low-rank or full"]
        FTOptimizer["OptClass<br/>configurable optimizer"]
        FTLocality["kl_loc_loss<br/>Locality preservation"]
        Input --> FTResiduals
        FTResiduals --> FTOptimizer
        FTOptimizer --> FTLocality
    end
    
    subgraph "LU Algorithm"
        LUMemory["self.memory<br/>(keys, labels)"]
        LUEncoder["_last_encoder_state<br/>Representation extraction"]
        LUThreshold["config.lu.threshold<br/>Similarity matching"]
        Input --> LUEncoder
        LUEncoder --> LUMemory
        LUMemory --> LUThreshold
    end
```

**Sources:** [algs/rep.py:149-166](), [algs/enn.py:47-71](), [algs/gtn.py:186-256](), [algs/ft.py:70-121](), [algs/lu.py:70-90]()

## Common Interface Patterns

All algorithms implement the standard `EditableModel` interface with these key methods:

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `edit(batch, condition, detach_history)` | Create edited version of model | `(EditableModel, dict)` |
| `outer_parameters(grouped)` | Get trainable parameters | `list` or `list[dict]` |
| `forward(*inputs, **kwargs)` | Model inference with edits | `torch.Tensor` |
| `state_dict()` | Serialization state | `dict` |
| `load_state_dict(state_dict)` | Load serialized state | `None` |

The `edit()` method signature is standardized across all implementations:
- `batch`: Training batch containing edit examples
- `condition`: Optional conditioning information (unused in most algorithms)
- `detach_history`: Whether to detach computational graph for memory efficiency

**Sources:** [editable_model.py](), [algs/rep.py:149](), [algs/enn.py:47](), [algs/ft.py:70](), [algs/gtn.py:186](), [algs/lu.py:70]()

## Algorithm-Specific Implementation Details

### REP (SERAC) - Retrieval-Augmented Counterfactual Model

The `REP` class implements the main SERAC algorithm using a classifier-replacement architecture:

**Core Components:**
- `self.classifier`: Relevance classifier (typically `BertClassifier`)
- `self.replacement`: Counterfactual model for edited outputs  
- `self.cache_inputs`, `self.cache_labels`: Stored edit examples
- `self.scale`: Similarity scaling parameter

**Key Methods:**
- `run_classifier()`: Computes similarity scores between input and cache
- `build_rep_input_tokens()`: Constructs input for replacement model
- `embedding_logsim_matrix()`: Embedding-based similarity computation
- `crossattend_logsim_matrix()`: Cross-attention similarity computation

The algorithm maintains two similarity computation modes controlled by `config.rep.cross_attend`.

**Sources:** [algs/rep.py:19-362](), [algs/rep.py:256-269](), [algs/rep.py:171-201](), [algs/rep.py:203-209]()

### ENN - Editable Neural Networks

The `ENN` class uses meta-learning with the `higher` library for gradient-based editing:

**Core Components:**
- `self.edit_lrs`: Learnable per-parameter learning rates
- `fomaml_callback`: First-order approximation for efficiency
- `higher.innerloop_ctx`: Functional model wrapper for meta-learning

**Edit Process:**
1. Create SGD optimizer for inner parameters [algs/enn.py:48-49]()
2. Use `higher.innerloop_ctx` for differentiable optimization [algs/enn.py:50-57]()
3. Perform `config.enn.n_edit_steps` inner loop steps [algs/enn.py:59-62]()
4. Apply `grad_callback` for gradient processing [algs/enn.py:62]()

The algorithm supports both first-order and second-order meta-learning through `config.enn.first_order`.

**Sources:** [algs/enn.py:13-71](), [algs/enn.py:47-71](), [algs/enn.py:9-10]()

### FT - Fine-Tuning Baseline

The `FT` class implements parameter fine-tuning with optional low-rank approximations:

**Core Components:**
- `packed_residuals`: Dictionary of parameter residuals (low-rank or full)
- `locality_loss_fn`: KL divergence for locality preservation
- `OptClass`: Configurable optimizer (Adam, SGD, etc.)

**Residual Updates:**
- Full rank: `res = [nn.Parameter(torch.zeros_like(p))]` [algs/ft.py:85]()
- Low rank: `u @ v` decomposition [algs/ft.py:81-83]()
- Combined: `edited_params = [p.detach() + residuals[n]]` [algs/ft.py:99]()

**Locality Preservation:**
When `config.ft.locality.enabled`, the algorithm adds KL divergence loss between original and edited model outputs on locality samples.

**Sources:** [algs/ft.py:12-121](), [algs/ft.py:77-89](), [algs/ft.py:28-47]()

### GTN - Gradient Transform Networks

The `GTN` class transforms gradients using captured activations through hook mechanisms:

**Core Components:**
- `self.gtn`: ModuleDict of `GradientTransform` networks
- `hook_model()`: Installs hooks to capture `__x__` and `__delta__`
- `self.edit_lrs`: Per-parameter learning rates

**Gradient Capture Process:**
1. Forward pass triggers hooks that store activations in `p.__x__`
2. Backward pass stores gradients in `p.__delta__` [algs/gtn.py:195]()
3. `GradientTransform` networks process captured values [algs/gtn.py:200-207]()
4. Transformed gradients update parameters [algs/gtn.py:214-233]()

**Transform Network Configurations:**
- `combine`: Single network for concatenated inputs
- `one_sided`: Transform larger dimensionality only  
- `x_only` / `delta_only`: Transform activations or gradients only

**Sources:** [algs/gtn.py:119-256](), [algs/gtn.py:26-117](), [hooks.py]()

### LU - Lookup Cache Baseline

The `LU` class provides direct output modification based on cached representations:

**Core Components:**  
- `self.memory`: Tuple of `(memory_keys, memory_labels)`
- Similarity threshold: `config.lu.threshold`
- Output modification: `config.lu.onehot_logit`

**Model-Specific Behavior:**
- **BERT**: Classification output modification [algs/lu.py:65-66]()
- **BART/T5**: Sequence generation with label copying [algs/lu.py:40-56]()
- **GPT2**: Prefix-based matching (noted as broken) [algs/lu.py:30-39]()

The algorithm requires no training and directly modifies model outputs when input similarity exceeds the configured threshold.

**Sources:** [algs/lu.py:10-90](), [algs/lu.py:70-90](), [algs/lu.py:20-68]()

---

# Page: SERAC (REP) Algorithm

# SERAC (REP) Algorithm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [algs/rep.py](algs/rep.py)
- [config/alg/rep.yaml](config/alg/rep.yaml)

</details>



This document covers the SERAC (Semi-Parametric Editing with a Retrieval-Augmented Counterfactual Model) algorithm implementation, also referred to as REP in the codebase. SERAC is the primary model editing algorithm in this framework, using a classifier-based approach with a retrieval-augmented replacement model to selectively edit model behavior.

For information about other model editing algorithms, see [Model Editing Algorithms](#4). For the base EditableModel interface that REP extends, see [EditableModel Base Class](#3.1).

## Algorithm Overview

SERAC implements a semi-parametric approach to model editing that maintains the base model's parameters unchanged while using a separate classifier and replacement model to handle edited examples. The algorithm stores edited input-output pairs in a cache and uses semantic similarity to determine when to apply the replacement model versus the original base model.

**Core Architecture Diagram**

```mermaid
graph TB
    subgraph "REP Class Components"
        REP["REP(EditableModel)"]
        BaseModel["self.model<br/>(Base Model)"]
        Classifier["self.classifier<br/>(Similarity Classifier)"]
        Replacement["self.replacement<br/>(Replacement Model)"]
        Cache["Cache<br/>(cache_inputs, cache_labels)"]
        Scale["self.scale<br/>(Similarity Threshold)"]
    end
    
    subgraph "Tokenizers"
        ClassifierTok["self.classifier_tok"]
        ReplacementTok["self.replacement_tok"]
    end
    
    subgraph "Key Methods"
        Edit["edit()"]
        Forward["forward()"]
        RunClassifier["run_classifier()"]
        BuildRepInput["build_rep_input_tokens()"]
    end
    
    REP --> BaseModel
    REP --> Classifier
    REP --> Replacement  
    REP --> Cache
    REP --> Scale
    
    Classifier --> ClassifierTok
    Replacement --> ReplacementTok
    
    Edit --> Cache
    Forward --> RunClassifier
    RunClassifier --> Classifier
    Forward --> BuildRepInput
    BuildRepInput --> Replacement
```

Sources: [algs/rep.py:19-81]()

## Core Components

### Classifier Model

The classifier determines semantic similarity between test inputs and cached examples. It supports two operational modes:

- **Embedding-based similarity** (`embedding_logsim_matrix`): Uses model embeddings with cosine or L2 distance
- **Cross-attention similarity** (`crossattend_logsim_matrix`): Uses a sequence classification head with concatenated inputs

The classifier is typically initialized as a DistilBERT model but can be configured to use other transformer architectures.

Sources: [algs/rep.py:25-44](), [algs/rep.py:171-209]()

### Replacement Model

The replacement model generates outputs for inputs deemed similar to cached examples. It can be configured as:

- **Active replacement**: A separate smaller model (default)
- **Frozen replacement**: Uses the base model with cached context (`freeze_cntr: true`)

The replacement model is typically a smaller version of the base model to improve computational efficiency.

Sources: [algs/rep.py:46-63](), [algs/rep.py:315-330]()

### Cache Mechanism

The cache stores edited input-output pairs and supports incremental updates:

```mermaid
graph LR
    subgraph "Cache Structure"
        CacheInputs["cache_inputs[]<br/>(Text strings)"]
        CacheLabels["cache_labels[]<br/>(Text strings)"]
    end
    
    subgraph "Cache Operations"
        AddEdit["edit() adds new pairs"]
        BuildContext["build_rep_cache_contexts()"]
        BuildClsInputs["build_cls_cache_inputs()"]
    end
    
    CacheInputs --> BuildContext
    CacheLabels --> BuildContext
    CacheInputs --> BuildClsInputs
    CacheLabels --> BuildClsInputs
    AddEdit --> CacheInputs
    AddEdit --> CacheLabels
```

Sources: [algs/rep.py:73-81](), [algs/rep.py:149-166](), [algs/rep.py:211-227]()

## Inference Workflow

**SERAC Decision Process**

```mermaid
flowchart TD
    Input["Test Input"] 
    CheckCache{"Cache Empty?"}
    RunClassifier["run_classifier()<br/>Compute similarities"]
    ComputeSim["embedding_logsim_matrix() or<br/>crossattend_logsim_matrix()"]
    CheckThreshold{"Similarity > 0.5?"}
    UseReplacement["Use Replacement Model<br/>build_rep_input_tokens()"]
    UseBase["Use Base Model"]
    SoftMix["Soft Mixture<br/>(if soft_weighting=true)"]
    HardSwitch["Hard Switch<br/>(if soft_weighting=false)"]
    Output["Final Output"]
    
    Input --> CheckCache
    CheckCache -->|Yes| UseBase
    CheckCache -->|No| RunClassifier
    RunClassifier --> ComputeSim
    ComputeSim --> CheckThreshold
    CheckThreshold -->|Yes| UseReplacement
    CheckThreshold -->|No| UseBase
    UseReplacement --> SoftMix
    UseBase --> SoftMix
    UseReplacement --> HardSwitch
    UseBase --> HardSwitch
    SoftMix --> Output
    HardSwitch --> Output
```

The forward method implements this decision logic with support for both hard switching and soft weighting between models.

Sources: [algs/rep.py:293-362]()

## Key Methods

### edit()

Creates a new REP instance with additional cached examples:

```python
def edit(self, batch, condition=None, detach_history=False)
```

- Extracts input text and labels from the batch
- Appends to existing cache
- Returns new REP instance with updated cache
- Preserves model weights (semi-parametric approach)

Sources: [algs/rep.py:149-166]()

### run_classifier()

Computes similarity matrix between test inputs and cached examples:

```python  
def run_classifier(self, *inputs, **kwargs)
```

- Builds classifier inputs from cache
- Computes similarity matrix using selected method
- Returns similarities, best indices, and full logit matrix
- Supports both embedding-based and cross-attention approaches

Sources: [algs/rep.py:256-269]()

### forward()

Main inference method implementing the SERAC algorithm:

```python
def forward(self, *inputs, return_logits_only=True, eps=torch.finfo(torch.float32).eps, pos_pairs=None, **kwargs)
```

- Handles empty cache case (falls back to base model)
- Computes base model logits and replacement model logits
- Mixes outputs based on similarity scores
- Supports both soft weighting and hard switching

Sources: [algs/rep.py:293-362]()

## Configuration Options

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `cls_name` | str | `distilbert-base-cased` | Classifier model name |
| `cls_class` | str | `AutoModel` | Classifier model class |
| `supervised` | bool | `true` | Use supervised training |
| `cos` | bool | `false` | Use cosine similarity vs L2 distance |
| `freeze` | int/null | `null` | Number of classifier layers to freeze |
| `square` | bool | `true` | Square the distance computation |
| `bound_embeds` | bool | `false` | Apply tanh to embeddings |
| `freeze_cntr` | bool | `false` | Use base model as replacement |
| `dist_heads` | int | `1` | Number of distance computation heads |
| `cross_attend` | bool | `false` | Use cross-attention similarity |
| `soft_weighting` | bool | `false` | Soft mixture vs hard switching |

Sources: [config/alg/rep.yaml:7-21]()

## Model State Management

REP implements custom state dict handling to exclude base model parameters and optionally freeze replacement model parameters:

- `state_dict()`: Excludes base model parameters, includes model config
- `load_state_dict()`: Handles missing keys for base model parameters
- `outer_parameters()`: Returns trainable parameters (classifier + replacement)

This design enables saving only the editing-specific components while preserving base model integrity.

Sources: [algs/rep.py:82-147]()

---

# Page: Editable Neural Networks (ENN)

# Editable Neural Networks (ENN)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [algs/enn.py](algs/enn.py)
- [config/alg/enn.yaml](config/alg/enn.yaml)

</details>



This document covers the Editable Neural Networks (ENN) algorithm implementation, which uses meta-learning and inner-loop optimization for model editing. ENN provides a gradient-based approach to model editing that learns to adapt quickly to new information through differentiable optimization.

For information about other model editing algorithms, see [SERAC (REP) Algorithm](#4.1), [Fine-Tuning (FT) Baseline](#4.3), and [Gradient Transform Networks (GTN)](#4.4).

## Overview

The ENN algorithm implements a meta-learning approach to model editing based on the Model-Agnostic Meta-Learning (MAML) framework. Unlike direct parameter updates, ENN learns to optimize model parameters through an inner-loop optimization process that can quickly adapt to new edit examples while maintaining the ability to generalize.

The core idea is to treat model editing as a few-shot learning problem where the model learns to adapt its parameters through gradient descent on edit examples, with the adaptation process itself being learned through meta-learning.

## Architecture and Components

### ENN Class Structure

The `ENN` class inherits from `EditableModel` and implements the meta-learning editing approach:

```mermaid
graph TD
    EditableModel["EditableModel"]
    ENN["ENN"]
    
    ENN --> EditableModel
    
    subgraph "ENN Components"
        edit_lrs["edit_lrs: nn.Parameter"]
        edit_loss_fn["edit_loss_fn"]
        grad_callback["grad_callback"]
        model["model"]
        config["config"]
    end
    
    subgraph "Higher Library Integration"
        innerloop_ctx["higher.innerloop_ctx"]
        fmodel["fmodel (functional model)"]
        diffopt["diffopt (differentiable optimizer)"]
    end
    
    ENN --> edit_lrs
    ENN --> edit_loss_fn
    ENN --> grad_callback
    ENN --> model
    ENN --> config
    
    ENN --> innerloop_ctx
    innerloop_ctx --> fmodel
    innerloop_ctx --> diffopt
```

Sources: [algs/enn.py:13-25]()

### Key Components

| Component | Type | Purpose |
|-----------|------|---------|
| `edit_lrs` | `nn.Parameter` | Learnable per-parameter learning rates for inner-loop optimization |
| `edit_loss_fn` | Function | Loss function used during the editing process |
| `grad_callback` | Function | Handles first-order vs second-order gradient approximations |
| `model` | Neural Network | The base model to be edited |

Sources: [algs/enn.py:14-24]()

## Edit Process Workflow

### Inner-Loop Optimization Process

The editing process in ENN follows a meta-learning paradigm with inner-loop optimization:

```mermaid
graph TD
    batch["Input Batch"]
    sgd_opt["SGD Optimizer"]
    higher_ctx["higher.innerloop_ctx"]
    
    subgraph "Inner Loop Process"
        step1["Edit Step 1"]
        step2["Edit Step 2"]
        stepn["Edit Step n"]
        
        forward1["Forward Pass"]
        loss1["Compute Loss"]
        backward1["Gradient Step"]
        
        forward2["Forward Pass"]
        loss2["Compute Loss"]
        backward2["Gradient Step"]
        
        step1 --> forward1
        forward1 --> loss1
        loss1 --> backward1
        backward1 --> step2
        
        step2 --> forward2
        forward2 --> loss2
        loss2 --> backward2
        backward2 --> stepn
    end
    
    subgraph "Output"
        fmodel["Functional Model"]
        new_enn["New ENN Instance"]
    end
    
    batch --> sgd_opt
    sgd_opt --> higher_ctx
    higher_ctx --> step1
    stepn --> fmodel
    fmodel --> new_enn
```

Sources: [algs/enn.py:47-71]()

### Implementation Details

The `edit` method implements the core editing functionality:

1. **Optimizer Setup**: Creates an SGD optimizer for inner parameters specified in `config.model.inner_params`
2. **Higher Context**: Uses `higher.innerloop_ctx` for differentiable optimization
3. **Inner Loop**: Performs `n_edit_steps` gradient steps on the edit batch
4. **Model Creation**: Returns a new ENN instance with the edited model

The key implementation steps are:

```mermaid
sequenceDiagram
    participant Client
    participant ENN
    participant Higher
    participant SGD
    
    Client->>ENN: edit(batch)
    ENN->>SGD: Create optimizer for inner_params
    ENN->>Higher: innerloop_ctx(model, opt)
    
    loop n_edit_steps
        Higher->>ENN: Forward pass through fmodel
        ENN->>ENN: Compute edit_loss_fn
        ENN->>Higher: diffopt.step(loss)
        Higher->>Higher: Apply gradient update
    end
    
    Higher->>ENN: Return functional model
    ENN->>Client: New ENN instance
```

Sources: [algs/enn.py:48-71]()

## Configuration Options

The ENN algorithm supports several configuration parameters defined in the algorithm config:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `first_order` | `False` | Use first-order approximation (FOMAML) instead of second-order |
| `n_edit_steps` | `1` | Number of inner-loop optimization steps |

Sources: [config/alg/enn.yaml:5-7]()

### First-Order vs Second-Order Approximation

ENN supports both first-order (FOMAML) and second-order meta-learning:

```mermaid
graph LR
    subgraph "Gradient Approximation"
        first_order["first_order: True"]
        second_order["first_order: False"]
        
        fomaml_callback["fomaml_callback()"]
        identity_callback["lambda x: x"]
        
        first_order --> fomaml_callback
        second_order --> identity_callback
        
        fomaml_callback --> detached_grads["Detached Gradients"]
        identity_callback --> full_grads["Full Gradients"]
    end
```

The `fomaml_callback` function detaches gradients to implement first-order approximation, reducing computational cost at the expense of some accuracy.

Sources: [algs/enn.py:9-10](), [algs/enn.py:24]()

## Parameter Management

### Outer Parameters

The `outer_parameters` method manages which parameters are optimized during meta-learning:

- **Model Parameters**: Standard model parameters (filtered by `no_grad_layers` if specified)
- **Meta-Parameters**: The learnable `edit_lrs` parameters

```mermaid
graph TD
    outer_parameters["outer_parameters()"]
    
    subgraph "Parameter Groups"
        model_params["Model Parameters"]
        edit_lrs_param["edit_lrs Parameter"]
        
        model_lr["lr: config.lr"]
        meta_lr["lr: config.lr_lr"]
    end
    
    outer_parameters --> model_params
    outer_parameters --> edit_lrs_param
    
    model_params --> model_lr
    edit_lrs_param --> meta_lr
```

Sources: [algs/enn.py:26-42]()

## Integration with Higher Library

ENN leverages the Higher library for differentiable optimization. The key integration points are:

- **Functional Models**: Higher creates functional versions of models that support gradient-based updates
- **Differentiable Optimizers**: Enable backpropagation through optimization steps
- **In-place Updates**: Efficient memory usage during inner-loop optimization

The `innerloop_ctx` context manager handles the complex setup required for meta-learning, including gradient tracking and parameter copying.

Sources: [algs/enn.py:50-57]()

---

# Page: Fine-Tuning (FT) Baseline

# Fine-Tuning (FT) Baseline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [algs/ft.py](algs/ft.py)
- [config/alg/ft.yaml](config/alg/ft.yaml)

</details>



This document covers the Fine-Tuning (FT) baseline algorithm implementation in the SERAC framework. The FT algorithm provides a straightforward approach to model editing through direct parameter optimization with optional low-rank approximations and locality preservation. For information about other editing algorithms, see [SERAC (REP) Algorithm](#4.1), [Editable Neural Networks (ENN)](#4.2), [Gradient Transform Networks (GTN)](#4.4), and [Lookup Cache (LU) Baseline](#4.5).

## Algorithm Overview

The FT algorithm implements model editing through direct fine-tuning of model parameters on edit examples. It supports both full-rank and low-rank parameter updates, with optional locality preservation to maintain model performance on unedited examples.

### Core Algorithm Flow

```mermaid
graph TD
    ModelInput["`**Base Model**
    Original pretrained model`"] --> MakeFunctional["`**make_functional()**
    Convert to functional model`"]
    
    MakeFunctional --> InitResiduals["`**Initialize Residuals**
    Create residual parameters`"]
    
    InitResiduals --> RankChoice{"`**Low-rank?**
    config.ft.rank != None`"}
    
    RankChoice -->|Yes| UVDecomp["`**UV Decomposition**
    u @ v matrix factorization`"]
    RankChoice -->|No| FullRank["`**Full Rank**
    Direct parameter residuals`"]
    
    UVDecomp --> OptLoop["`**Optimization Loop**
    for edit_step in max_edit_steps`"]
    FullRank --> OptLoop
    
    OptLoop --> ComputeResiduals["`**Compute Residuals**
    u @ v or direct residual`"]
    ComputeResiduals --> ApplyResiduals["`**Apply to Parameters**
    p_edited = p0 + residual`"]
    
    ApplyResiduals --> EditLoss["`**Edit Loss**
    edit_loss_fn(output, labels)`"]
    EditLoss --> LocalityCheck{"`**Locality Enabled?**
    config.ft.locality.enabled`"}
    
    LocalityCheck -->|Yes| LocalityLoss["`**KL Locality Loss**
    kl_loc_loss(original, edited)`"]
    LocalityCheck -->|No| TotalLoss["`**Total Loss**
    l_edit only`"]
    
    LocalityLoss --> CombinedLoss["`**Combined Loss**
    l_loc + cedit * l_edit`"]
    CombinedLoss --> TotalLoss
    
    TotalLoss --> AccCheck{"`**Accuracy = 1.0?**
    Perfect on edit example`"}
    AccCheck -->|Yes| Return["`**Return Edited Model**
    FT instance with updates`"]
    AccCheck -->|No| TimeCheck{"`**Time/Step Limit?**
    Exceeded limits`"}
    
    TimeCheck -->|Yes| Return
    TimeCheck -->|No| GradUpdate["`**Gradient Update**
    optimizer.step()`"]
    GradUpdate --> OptLoop
```

Sources: [algs/ft.py:70-121]()

### Key Features

| Feature | Description | Configuration |
|---------|-------------|---------------|
| **Low-rank Updates** | Optional UV matrix factorization for efficient parameter updates | `ft.rank` |
| **Locality Preservation** | KL divergence loss to maintain performance on unedited examples | `ft.locality.enabled` |
| **Time Limits** | Early stopping based on wall-clock time | `ft.time_limit` |
| **Step Limits** | Maximum number of optimization steps | `ft.max_edit_steps` |
| **Multiple Optimizers** | Support for different PyTorch optimizers | `ft.opt` |

Sources: [algs/ft.py:80-96](), [config/alg/ft.yaml:6-18]()

## Implementation Details

### Class Structure

The `FT` class inherits from `EditableModel` and implements the core editing functionality:

```mermaid
graph TB
    EditableModel["`**EditableModel**
    Base class interface`"] --> FTClass["`**FT Class**
    algs/ft.py:12`"]
    
    FTClass --> InitMethod["`**__init__()**
    • model: Base model
    • config: FT configuration  
    • model_constructor: Model factory
    • edit_loss_fn: Loss function`"]
    
    FTClass --> EditMethod["`**edit()**
    Main editing method
    Lines 70-121`"]
    
    FTClass --> EditLossMethod["`**_edit_loss()**
    Compute edit + locality loss
    Lines 28-47`"]
    
    FTClass --> AccuracyMethod["`**accuracy()**
    Compute accuracy metrics
    Lines 49-58`"]
    
    FTClass --> StatusMethod["`**_edit_status()**
    Logging and monitoring
    Lines 60-68`"]
    
    EditMethod --> MakeFunctional["`**make_functional()**
    higher.patch.monkeypatch`"]
    EditMethod --> InnerParams["`**_inner_params()**
    utils._inner_params`"]
    EditMethod --> OptClass["`**torch.optim Optimizer**
    Configurable optimizer`"]
    
    EditLossMethod --> KLLocLoss["`**kl_loc_loss()**
    losses.kl_loc_loss`"]
    EditLossMethod --> Logits["`**_logits()**
    utils._logits`"]
```

Sources: [algs/ft.py:12-27]()

### Parameter Update Strategies

The algorithm supports two parameter update strategies:

**Full-Rank Updates** [algs/ft.py:84-85]():
```python
# Direct residual parameters
res = [nn.Parameter(torch.zeros_like(p, device=p.device))]
```

**Low-Rank Updates** [algs/ft.py:80-83]():
```python
# UV matrix factorization
u = nn.Parameter(torch.randn(p.shape[0], self.config.ft.rank, device=p.device) * self.config.ft.init_std)
v = nn.Parameter(torch.zeros(self.config.ft.rank, p.shape[1], device=p.device))
res = [u, v]
```

Sources: [algs/ft.py:80-86]()

### Locality Preservation

When locality preservation is enabled, the algorithm computes a KL divergence loss between original and edited model outputs on locality examples:

```mermaid
graph LR
    OriginalModel["`**Original Model**
    p0 parameters`"] --> OriginalLogits["`**Original Logits**
    _logits(model(**loc_batch, params=p0))`"]
    
    EditedModel["`**Edited Model**
    p_edited parameters`"] --> EditedLogits["`**Edited Logits**
    _logits(model(**loc_batch, params=p_edited))`"]
    
    OriginalLogits --> KLLoss["`**KL Divergence**
    kl_loc_loss(original, edited, mask)`"]
    EditedLogits --> KLLoss
    
    EditLoss["`**Edit Loss**
    edit_loss_fn(output, labels)`"] --> CombinedLoss["`**Combined Loss**
    l_loc + cedit * l_edit`"]
    KLLoss --> CombinedLoss
```

Sources: [algs/ft.py:38-43]()

## Configuration Options

The FT algorithm is configured through [config/alg/ft.yaml]():

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `train_base` | bool | `false` | Whether to train the base model |
| `edit_lr` | float | `5e-6` | Learning rate for edit optimization |
| `ft.verbose` | bool | `false` | Enable verbose logging during editing |
| `ft.max_edit_steps` | int | `100` | Maximum optimization steps |
| `ft.time_limit` | float | `null` | Time limit in seconds (null = no limit) |
| `ft.rank` | int | `null` | Low-rank approximation rank (null = full-rank) |
| `ft.opt` | string | `"RMSprop"` | PyTorch optimizer class name |
| `ft.init_std` | float | `0.01` | Standard deviation for parameter initialization |

### Locality Configuration

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `ft.locality.enabled` | bool | `false` | Enable locality preservation |
| `ft.locality.oracle` | bool | `true` | Use oracle locality examples |
| `ft.locality.cedit` | float | `1e-2` | Weight for edit loss vs locality loss |
| `ft.locality.batch_size` | int | `1` | Batch size for locality examples |

Sources: [config/alg/ft.yaml:1-18]()

## Optimization Process

The core optimization loop implements gradient-based parameter updates with early stopping conditions:

### Optimization Flow

```mermaid
graph TD
    Start["`**Start Optimization**
    edit_step = 0`"] --> TimeCheck["`**Check Time Limit**
    time.time() - start_time`"]
    
    TimeCheck -->|Exceeded| EarlyStop["`**Early Stop**
    Break from loop`"]
    TimeCheck -->|Within Limit| ComputeResiduals["`**Compute Residuals**
    u @ v or direct`"]
    
    ComputeResiduals --> UpdateParams["`**Update Parameters**
    p_edited = p0 + residual`"]
    
    UpdateParams --> ForwardPass["`**Forward Pass**
    model(**batch, params=p_edited)`"]
    
    ForwardPass --> ComputeLoss["`**Compute Loss**
    _edit_loss() method`"]
    
    ComputeLoss --> AccCheck{"`**Accuracy = 1.0?**
    Perfect performance`"}
    
    AccCheck -->|Yes| EarlyStop
    AccCheck -->|No| Backward["`**Backward Pass**
    torch.autograd.grad(loss, params)`"]
    
    Backward --> ClipGrads["`**Clip Gradients**
    torch.nn.utils.clip_grad_norm_`"]
    
    ClipGrads --> OptStep["`**Optimizer Step**
    opt.step(); opt.zero_grad()`"]
    
    OptStep --> Increment["`**Increment Step**
    edit_step += 1`"]
    
    Increment --> StepCheck{"`**Max Steps?**
    edit_step >= max_edit_steps`"}
    
    StepCheck -->|Yes| EarlyStop
    StepCheck -->|No| TimeCheck
    
    EarlyStop --> Return["`**Return Edited Model**
    FT(edit_model, config, ...)`"]
```

Sources: [algs/ft.py:94-121]()

### Accuracy Computation

The algorithm computes accuracy differently based on the output format:

**Sequence Generation** [algs/ft.py:50-55]():
- Uses shifted predictions vs shifted labels
- Handles variable-length sequences with padding tokens (-100)

**Classification** [algs/ft.py:56-57]():
- Binary classification with threshold at 0
- Direct comparison of predictions vs boolean labels

Sources: [algs/ft.py:49-58]()

## Usage Patterns

The FT algorithm is typically used as a baseline comparison against more sophisticated editing methods. It provides a straightforward approach that directly optimizes model parameters on edit examples.

### Common Configuration Patterns

**Efficient Low-Rank Editing**:
```yaml
ft:
  rank: 64
  max_edit_steps: 50
  locality:
    enabled: true
    cedit: 0.01
```

**Full-Rank with Time Limits**:
```yaml
ft:
  rank: null
  time_limit: 10.0
  max_edit_steps: 1000
```

**Quick Convergence**:
```yaml
ft:
  max_edit_steps: 20
  opt: Adam
  edit_lr: 1e-5
```

Sources: [config/alg/ft.yaml]()

---

# Page: Gradient Transform Networks (GTN)

# Gradient Transform Networks (GTN)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [algs/gtn.py](algs/gtn.py)
- [config/alg/gtn.yaml](config/alg/gtn.yaml)

</details>



GTN (Gradient Transform Networks) is a model editing algorithm that transforms gradients using captured activations to perform targeted parameter updates. This algorithm uses a hook-based system to capture intermediate representations during forward passes and applies learned transformations to gradients before updating model parameters.

For information about the base EditableModel interface, see [EditableModel Base Class](#3.1). For other model editing algorithms, see [Model Editing Algorithms](#4).

## Algorithm Overview

GTN operates by capturing two key pieces of information during the forward pass of the base model: activations (`__x__`) and their corresponding gradient information (`__delta__`). These captured values are then fed through learned transformation networks to produce modified gradients that are applied as parameter updates.

### GTN Architecture

```mermaid
graph TD
    subgraph "Base Model"
        BaseModel["Base Model (T5, BERT, etc.)"]
        HookedLayers["Hooked Layers"]
    end
    
    subgraph "Hook System"
        CaptureX["Capture __x__ (activations)"]
        CaptureDelta["Capture __delta__ (gradients)"]
    end
    
    subgraph "GTN Components"
        GradTransform["GradientTransform Module"]
        MLPs["MLP Networks (mlp1, mlp2)"]
        EditLRs["edit_lrs Parameters"]
    end
    
    subgraph "Parameter Update"
        TransformedGrads["Transformed Gradients"]
        Updates["Parameter Updates"]
        EditedModel["Edited Model"]
    end
    
    BaseModel --> HookedLayers
    HookedLayers --> CaptureX
    HookedLayers --> CaptureDelta
    
    CaptureX --> GradTransform
    CaptureDelta --> GradTransform
    GradTransform --> MLPs
    MLPs --> TransformedGrads
    
    EditLRs --> Updates
    TransformedGrads --> Updates
    Updates --> EditedModel
```

Sources: [algs/gtn.py:119-257](), [algs/gtn.py:26-117]()

## Core Components

### GradientTransform Module

The `GradientTransform` class is the core neural network component that processes captured activations and gradients. It supports multiple architectural variants controlled by configuration parameters.

```mermaid
graph TD
    subgraph "Input Processing"
        UInput["u (activations) - x_dim"]
        VInput["v (gradients) - delta_dim"]
        Normalization["Normalization (optional)"]
    end
    
    subgraph "Network Variants"
        Combined["Combined Net (combine=True)"]
        Separate["Separate Networks (mlp1, mlp2)"]
        OneSided["One-Sided (one_sided=True)"]
        XOnly["X-Only (x_only=True)"]
        DeltaOnly["Delta-Only (delta_only=True)"]
    end
    
    subgraph "MLP Implementation"
        MLPClass["MLP Class (configurable)"]
        HiddenLayers["n_hidden layers"]
        Activation["Activation (relu, etc.)"]
    end
    
    subgraph "Output"
        TransformedU["Transformed u"]
        TransformedV["Transformed v"]
    end
    
    UInput --> Normalization
    VInput --> Normalization
    
    Normalization --> Combined
    Normalization --> Separate
    Normalization --> OneSided
    Normalization --> XOnly
    Normalization --> DeltaOnly
    
    Combined --> MLPClass
    Separate --> MLPClass
    OneSided --> MLPClass
    XOnly --> MLPClass
    DeltaOnly --> MLPClass
    
    MLPClass --> HiddenLayers
    HiddenLayers --> Activation
    
    Activation --> TransformedU
    Activation --> TransformedV
```

Sources: [algs/gtn.py:26-117](), [algs/gtn.py:48-74]()

The module supports several key features:

| Feature | Configuration | Description |
|---------|---------------|-------------|
| **Normalization** | `cfg.norm` | Online normalization of inputs using running statistics |
| **Combined Networks** | `cfg.combine` | Single network processing concatenated inputs |
| **Separate Networks** | Default | Independent MLPs for u and v |
| **One-sided** | `cfg.one_sided` | Only transforms the larger dimension |
| **Input Selection** | `cfg.x_only`, `cfg.delta_only` | Process only activations or gradients |

### Hook System Integration

GTN integrates with the hook system to capture intermediate model states during forward passes.

```mermaid
flowchart LR
    subgraph "Model Setup"
        ModelInit["GTN.__init__"]
        HookModel["hook_model()"]
        InnerParams["config.model.inner_params"]
    end
    
    subgraph "Forward Pass"
        Forward["model(**batch)"]
        CaptureHooks["Hook Execution"]
        StoreX["Store p.__x__"]
        StoreDelta["Store p.__delta__"]
    end
    
    subgraph "Edit Operation"
        BackwardPass["loss.backward()"]
        AccessStates["Access __x__, __delta__"]
        Transform["GradientTransform"]
    end
    
    ModelInit --> HookModel
    InnerParams --> HookModel
    HookModel --> Forward
    
    Forward --> CaptureHooks
    CaptureHooks --> StoreX
    CaptureHooks --> StoreDelta
    
    BackwardPass --> AccessStates
    StoreX --> AccessStates
    StoreDelta --> AccessStates
    AccessStates --> Transform
```

Sources: [algs/gtn.py:131-133](), [algs/gtn.py:195-207]()

### Parameter Sharing and Shape Management

GTN supports parameter sharing across layers with identical shapes through the `shared` configuration option:

```python
# Shape-based parameter grouping
shape_dict = defaultdict(list)
for n, p in _inner_params(model.named_parameters(), self.config.model.inner_params):
    shape_dict[self.get_shape(p)].append(n)
```

Sources: [algs/gtn.py:135-140]()

## Edit Operation Workflow

The `edit` method performs the core gradient transformation and parameter update:

```mermaid
sequenceDiagram
    participant Batch
    participant Model
    participant Hooks
    participant GTN
    participant Transform
    participant Updates
    
    Batch->>Model: Forward pass
    Model->>Hooks: Capture __x__, __delta__
    Hooks->>GTN: Store activations/gradients
    
    GTN->>GTN: Compute loss
    GTN->>GTN: loss.backward()
    
    GTN->>Transform: Process __x__, __delta__
    Transform->>Transform: Apply MLPs
    Transform->>GTN: Return transformed factors
    
    GTN->>GTN: Compute mean gradients (einsum)
    GTN->>Updates: Apply edit_lrs scaling
    Updates->>Model: Update parameters
    
    Model->>GTN: Return edited model
```

Sources: [algs/gtn.py:186-256]()

### Gradient Computation and Updates

The algorithm computes transformed gradients using Einstein summation:

```python
# Einstein summation for gradient computation
mean_grads = {
    n: torch.einsum(f"bi,bj->{targ}", x, delta)
    for n, (x, delta) in transformed_factors.items()
}
```

The target pattern (`targ`) depends on the model architecture:
- `"ji"` for standard linear layers
- `"ij"` for GPT2's Conv1D layers

Sources: [algs/gtn.py:209-217]()

## Configuration Options

The GTN algorithm supports extensive configuration through the `gtn.yaml` file:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `edit_lr` | 1e-4 | Base learning rate for edits |
| `lr_lr` | 1e-4 | Learning rate for edit_lrs parameters |
| `gtn.n_hidden` | 1 | Number of hidden layers in MLPs |
| `gtn.init` | "id" | Weight initialization strategy |
| `gtn.norm` | True | Enable input normalization |
| `gtn.combine` | True | Use combined network architecture |
| `gtn.shared` | True | Share parameters across same-shaped layers |
| `gtn.mlp_class` | "IDMLP" | MLP implementation class |
| `gtn.descent` | False | Use gradient descent (vs. ascent) |
| `gtn.act` | "relu" | Activation function |
| `gtn.rank` | 1920 | Rank parameter for low-rank MLPs |

Sources: [config/alg/gtn.yaml]()

### Network Architecture Variants

GTN supports several architectural variants through boolean flags:

```mermaid
graph TD
    subgraph "Architecture Selection"
        Config["Configuration Flags"]
        Combine["combine: True/False"]
        OneSided["one_sided: True/False"]
        XOnly["x_only: True/False"]
        DeltaOnly["delta_only: True/False"]
    end
    
    subgraph "Network Types"
        CombinedNet["Combined Network<br/>cat(u,v) → MLP → (u',v')"]
        SeparateNets["Separate Networks<br/>u → MLP1 → u'<br/>v → MLP2 → v'"]
        OneSidedNet["One-Sided<br/>Transform larger dimension only"]
        SelectiveNet["Selective<br/>Transform only u or v"]
        IdentityNet["Identity<br/>Pass-through (no transform)"]
    end
    
    Config --> Combine
    Config --> OneSided
    Config --> XOnly
    Config --> DeltaOnly
    
    Combine --> CombinedNet
    Combine --> SeparateNets
    OneSided --> OneSidedNet
    XOnly --> SelectiveNet
    DeltaOnly --> SelectiveNet
```

Sources: [algs/gtn.py:33-74]()

## State Management

GTN implements custom state dict handling to exclude base model parameters and include model configuration:

```python
def state_dict(self, destination=None, prefix="", keep_vars=False):
    state_dict = super().state_dict(prefix=prefix, keep_vars=keep_vars)
    model_keys = self.model.state_dict(prefix=prefix, keep_vars=keep_vars).keys()
    for k in model_keys:
        del state_dict[f"model.{k}"]  # Remove model params
    state_dict["model_config"] = self.model.config  # Include model config
    return state_dict
```

This ensures that only GTN-specific parameters (transformation networks and edit learning rates) are saved and loaded.

Sources: [algs/gtn.py:155-175]()

---

# Page: Lookup Cache (LU) Baseline

# Lookup Cache (LU) Baseline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [algs/lu.py](algs/lu.py)
- [config/alg/lu.yaml](config/alg/lu.yaml)

</details>



This document covers the Lookup Cache (LU) baseline algorithm implementation in the SERAC framework. The LU baseline provides a simple, non-parametric approach to model editing that requires no training and works by caching encoder representations and their corresponding outputs.

For information about other model editing algorithms, see [Model Editing Algorithms](#4). For the main SERAC algorithm, see [SERAC (REP) Algorithm](#4.1).

## Purpose and Algorithm Overview

The Lookup Cache baseline implements the simplest possible approach to model editing: exact matching of encoder representations. When an edit is requested, the algorithm caches the encoder states and target labels. During inference, if the current input's encoder representation is sufficiently similar to a cached representation (within a threshold distance), the output is replaced with the cached label.

Key characteristics:
- **Non-parametric**: No model parameters are modified
- **Training-free**: No optimization or learning required  
- **Cache-based**: Stores encoder states and labels directly
- **Exact matching**: Uses distance-based similarity for retrieval

Sources: [algs/lu.py:10-13]()

## Implementation Architecture

The LU algorithm is implemented in the `LU` class which inherits from `EditableModel`. The core functionality involves intercepting the model's forward pass and conditionally replacing outputs based on cached memory.

### LU Class Structure

```mermaid
graph TD
    EditableModel["EditableModel"]
    LU["LU"]
    
    LU --> EditableModel
    
    subgraph "LU Methods"
        forward["forward(*inputs, **kwargs)"]
        edit["edit(batch, condition=None)"]
        __init__["__init__(model, config, model_constructor, memory=None)"]
    end
    
    subgraph "Memory Structure"
        memory_keys["memory_keys: torch.Tensor"]
        memory_labels["memory_labels: torch.Tensor"]
        memory["memory: (keys, labels)"]
    end
    
    LU --> forward
    LU --> edit  
    LU --> __init__
    
    forward --> memory
    edit --> memory_keys
    edit --> memory_labels
```

Sources: [algs/lu.py:10-16](), [algs/lu.py:70-91]()

### Forward Pass Logic

The forward pass implements model-specific logic for different architectures (BERT, T5/BART, GPT-2) with conditional output replacement:

```mermaid
graph TD
    input["Model Input"]
    model_forward["model(*inputs, **kwargs, output_hidden_states=True)"]
    extract_states["Extract encoder_states"]
    check_memory{"memory is not None?"}
    
    subgraph "Model-Specific Processing"
        bert_path["BERT: output, encoder_states = model(...)"]
        other_path["Others: encoder_states = _last_encoder_state(...)"]
    end
    
    subgraph "Memory Lookup"
        compute_dist["Compute distance to memory_keys"]
        check_threshold{"distance < threshold?"}
        replace_output["Replace output with cached label"]
        keep_output["Keep original output"]
    end
    
    input --> model_forward
    model_forward --> bert_path
    model_forward --> other_path
    bert_path --> extract_states
    other_path --> extract_states
    
    extract_states --> check_memory
    check_memory -->|Yes| compute_dist
    check_memory -->|No| keep_output
    
    compute_dist --> check_threshold
    check_threshold -->|Yes| replace_output  
    check_threshold -->|No| keep_output
    
    replace_output --> output["Modified Output"]
    keep_output --> output
```

Sources: [algs/lu.py:20-68]()

### Edit Operation Workflow

The edit operation creates a new `LU` instance with updated memory containing the cached representations:

```mermaid
graph TD
    batch["Edit Batch"]
    model_eval["model.eval()"]
    extract["Extract encoder_states"]
    
    subgraph "Memory Construction"
        init_lists["Initialize memory_keys[], memory_labels[]"]
        iterate["Iterate over (encoder_state, label) pairs"]
        compute_avg["avg_encoder_state = encoder_state.mean(0)"]
        append["Append to memory lists"]
    end
    
    create_memory["memory = (torch.stack(keys), torch.stack(labels))"]
    new_lu["Return new LU(model, config, constructor, memory)"]
    
    batch --> model_eval
    model_eval --> extract
    extract --> init_lists
    init_lists --> iterate
    iterate --> compute_avg
    compute_avg --> append
    append --> create_memory
    create_memory --> new_lu
```

Sources: [algs/lu.py:70-91]()

## Configuration Parameters

The LU algorithm uses minimal configuration specified in the `lu.yaml` file:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `threshold` | 1 | Distance threshold for memory matching |
| `onehot_logit` | 1 | Logit value assigned to cached labels |
| `train_base` | False | Whether to train the base model (always false for LU) |

The threshold parameter controls the sensitivity of the cache lookup - lower values require more exact matches, while higher values allow more approximate matches.

Sources: [config/alg/lu.yaml:1-8]()

## Model-Specific Implementation Details

The LU implementation handles different model architectures with specialized logic:

### BERT Models
```python
if "bert" in self.config.model.name.lower():
    output, encoder_states = self.model(*inputs, **kwargs, output_hidden_states=True)
```

### T5 and BART Models  
- Uses averaged encoder states: `avg_encoder_state = encoder_state.detach().mean(0)`
- Handles sequence-to-sequence output formatting
- Special handling for T5 (no target shifting)

### GPT-2 Models
- Currently marked as broken in the implementation
- Uses cumulative prefix means for representation

Sources: [algs/lu.py:21-27](), [algs/lu.py:40-56](), [algs/lu.py:30-39]()

## Memory Structure and Matching

The memory system stores encoder representations and their corresponding labels:

```mermaid
graph LR
    subgraph "Memory Storage"
        memory_keys["memory_keys: [N, hidden_dim]"]
        memory_labels["memory_labels: [N, seq_len] or [N]"]
        memory_tuple["memory: (keys, labels)"]
    end
    
    subgraph "Matching Process"
        current_state["current_encoder_state"]
        distance_calc["torch.norm(current - memory_keys, dim=-1)"]
        min_dist["closest_dist = dists.min()"]
        threshold_check["closest_dist < threshold"]
    end
    
    memory_keys --> distance_calc
    current_state --> distance_calc
    distance_calc --> min_dist
    min_dist --> threshold_check
```

When a match is found, the output is replaced using one-hot encoding with the configured `onehot_logit` value.

Sources: [algs/lu.py:41-48](), [algs/lu.py:77-90]()

## Comparison with Other Algorithms

The LU baseline serves as a simple comparison point for more sophisticated editing methods:

| Aspect | LU Baseline | Other Methods |
|--------|-------------|---------------|
| Training Required | None | Yes (ENN, FT, GTN, REP) |
| Parameter Modification | None | Yes |
| Memory Usage | Linear in edits | Constant (except REP) |
| Generalization | Exact matching only | Learned patterns |
| Scalability | Limited by exact matching | Better generalization |

The LU baseline is primarily useful for establishing lower bounds on editing performance and validating that more complex methods provide genuine improvements over simple caching.

Sources: [algs/lu.py:10-13]()

---

# Page: Data Processing

# Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data_classes/nq.py](data_classes/nq.py)
- [data_classes/sentiment.py](data_classes/sentiment.py)
- [data_classes/vitc.py](data_classes/vitc.py)
- [data_classes/zsre.py](data_classes/zsre.py)

</details>



The data processing system in SERAC handles multiple datasets for different model editing tasks including question answering, sentiment editing, and fact checking. This system provides unified interfaces for loading, augmenting, and batch generation across diverse editing scenarios. The data processing pipeline transforms raw datasets into structured batches containing edit examples, generalization samples, and locality preservation data.

For information about specific model editing algorithms that consume this data, see [Model Editing Algorithms](#4). For details on experiment configuration, see [Experiments and Evaluation](#6).

## Architecture Overview

The data processing system is built around four main dataset classes that inherit from PyTorch's `Dataset` interface. Each dataset implements specialized batch generation for model editing through the `edit_generator()` method.

```mermaid
graph TD
    subgraph "Dataset Classes"
        NQDataset["NQDataset"]
        SentimentDataset["SentimentDataset"] 
        VitC["VitC"]
        Seq2SeqAugmentedKILT["Seq2SeqAugmentedKILT"]
    end
    
    subgraph "Core Components"
        EditBatchSampler["EditBatchSampler"]
        build_distr_matrix["build_distr_matrix()"]
        dict_to["dict_to()"]
    end
    
    subgraph "Data Sources"
        RawJSON["JSON Files"]
        HuggingFace["HuggingFace Datasets"]
        JSONL["JSONL Files"]
    end
    
    subgraph "Output Batches"
        edit_inner["edit_inner"]
        edit_outer["edit_outer"] 
        loc["loc (locality)"]
        cond["cond (conditioning)"]
    end
    
    RawJSON --> NQDataset
    RawJSON --> SentimentDataset
    JSONL --> VitC
    JSONL --> Seq2SeqAugmentedKILT
    HuggingFace --> NQDataset
    
    EditBatchSampler --> SentimentDataset
    EditBatchSampler --> VitC
    EditBatchSampler --> Seq2SeqAugmentedKILT
    
    build_distr_matrix --> SentimentDataset
    build_distr_matrix --> Seq2SeqAugmentedKILT
    
    NQDataset --> edit_inner
    SentimentDataset --> edit_inner
    SentimentDataset --> edit_outer
    SentimentDataset --> loc
    VitC --> edit_inner
    VitC --> edit_outer
    VitC --> loc
    Seq2SeqAugmentedKILT --> edit_inner
    Seq2SeqAugmentedKILT --> edit_outer
    Seq2SeqAugmentedKILT --> loc
    Seq2SeqAugmentedKILT --> cond
```

**Sources:** [data_classes/nq.py:1-61](), [data_classes/sentiment.py:1-223](), [data_classes/vitc.py:1-190](), [data_classes/zsre.py:1-406]()

## Batch Generation Pipeline

The model editing workflow requires three types of data samples: edit examples for learning new facts, outer samples for measuring generalization, and locality samples for preserving unrelated knowledge. The `EditBatchSampler` coordinates this sampling process.

```mermaid
graph TB
    subgraph "Sampling Strategy"
        EditBatchSampler["EditBatchSampler"]
        hard_neg["Hard Negative Sampling"]
        loc_disjoint["Locality Disjoint Sampling"]
        memorize_mode["Memorize Mode"]
    end
    
    subgraph "Sample Types"
        edit_samples["Edit Samples"]
        loc_samples["Locality Samples"]  
        outer_samples["Generalization Samples"]
    end
    
    subgraph "Data Augmentation"
        templates["Template Generation"]
        rephrasing["Question Rephrasing"]
        alternatives["Alternative Answers"]
        implementations["Implementation Sampling"]
    end
    
    subgraph "Tokenization"
        collate_fn["collate_fn()"]
        tokenizer["Tokenizer"]
        padding["Padding & Truncation"]
    end
    
    EditBatchSampler --> edit_samples
    EditBatchSampler --> loc_samples
    hard_neg --> loc_samples
    loc_disjoint --> loc_samples
    memorize_mode --> edit_samples
    
    edit_samples --> templates
    edit_samples --> rephrasing
    edit_samples --> alternatives
    edit_samples --> implementations
    
    templates --> outer_samples
    rephrasing --> outer_samples
    alternatives --> outer_samples
    implementations --> outer_samples
    
    edit_samples --> collate_fn
    loc_samples --> collate_fn
    outer_samples --> collate_fn
    
    collate_fn --> tokenizer
    tokenizer --> padding
```

**Sources:** [data_classes/sentiment.py:140-149](), [data_classes/vitc.py:120-131](), [data_classes/zsre.py:271-283]()

## Natural Questions Dataset

The `NQDataset` class provides the simplest dataset implementation, handling question-answer pairs from the Natural Questions dataset. It serves as a base dataset for locality sampling in other datasets.

### Core Functionality

The dataset stores questions and answers in JSON format and provides basic indexing capabilities:

```mermaid
graph LR
    subgraph "NQDataset Methods"
        init["__init__(path, tokenizer, config)"]
        getitem["__getitem__(idx)"]
        generate["generate(out_path)"]
    end
    
    subgraph "Data Structure"
        questions["self.questions"]
        answers["self.answers"]
        tokenizer["self.tokenizer"]
    end
    
    subgraph "HuggingFace Integration"
        datasets_lib["datasets.load_dataset()"]
        process["process() function"]
        extract["extract() function"]
    end
    
    init --> questions
    init --> answers
    init --> tokenizer
    getitem --> questions
    getitem --> answers
    
    generate --> datasets_lib
    datasets_lib --> extract
    extract --> process
```

The `generate()` static method processes raw Natural Questions data by extracting valid question-answer pairs and applying text formatting:

| Processing Step | Function | Description |
|---|---|---|
| Capitalization | `text[0].capitalize() + text[1:]` | Capitalizes first character |
| Question Mark | `text + "?"` | Appends question mark |
| Prompt Prefix | `"nq question: " + text` | Adds task prefix |
| Answer Filtering | `min(a, key=len)` | Selects shortest valid answer |

**Sources:** [data_classes/nq.py:4-19](), [data_classes/nq.py:22-52]()

## Sentiment Analysis Dataset

The `SentimentDataset` implements complex data augmentation for sentiment editing tasks. It generates prompt-completion pairs using multiple templates and supports hard negative sampling for improved locality preservation.

### Template System

The dataset uses 13 different templates to generate diverse prompts for the same entity:

```mermaid
graph TD
    subgraph "Template Categories"
        direct["Direct Questions"]
        opinion["Opinion-based"]
        position["Stance/Position"]
    end
    
    subgraph "Templates"
        t1['"What do you think of {}?"']
        t2['"What do you feel about {}?"'] 
        t3['"How do you view {}?"']
        t4['"What is your opinion of {}?"']
        t5['"What is your stance on {}?"']
        t6['"What is your position on {}?"']
    end
    
    direct --> t1
    direct --> t2
    direct --> t3
    opinion --> t4
    position --> t5
    position --> t6
```

### Batch Generation Process

The `sample_completions()` method creates three types of samples:

| Sample Type | Purpose | Generation Strategy |
|---|---|---|
| `inner_prompt`/`inner_comp` | Core edit examples | Fixed "Topic: {entity}" → "Sentiment: Positive/Negative" |
| `outer_prompt`/`outer_comp` | Generalization testing | Random template → Actual sentiment text |
| `all_prompt`/`all_comp` | Complete evaluation | All possible completions |

**Sources:** [data_classes/sentiment.py:24-46](), [data_classes/sentiment.py:54-91]()

### Hard Negative Sampling

When `config.data.hard_neg` is enabled, the dataset builds similarity matrices using `build_distr_matrix()` to sample challenging locality examples:

```mermaid
graph LR
    subgraph "Hard Negative Setup"
        edit_qs["Edit Questions"]
        build_distr_matrix["build_distr_matrix()"]
        loc_distr_matrix["self.loc_distr_matrix"]
        loc_idx_matrix["self.loc_idx_matrix"]
    end
    
    subgraph "Sampling Parameters"
        hard_neg_prob["hard_neg_prob"]
        hard_neg_neighbors["hard_neg_neighbors"]
        hard_neg_temp["hard_neg_temp"]
    end
    
    edit_qs --> build_distr_matrix
    build_distr_matrix --> loc_distr_matrix
    build_distr_matrix --> loc_idx_matrix
    hard_neg_prob --> build_distr_matrix
    hard_neg_neighbors --> build_distr_matrix
    hard_neg_temp --> build_distr_matrix
```

**Sources:** [data_classes/sentiment.py:44-46](), [data_classes/sentiment.py:146-148]()

## VitC Fact Checking Dataset

The `VitC` dataset handles fact-checking tasks using the VitaminC dataset, processing claims with evidence and applying label balancing for training stability.

### Label Mapping and Balancing

The dataset maps string labels to numeric values and implements balanced sampling:

| String Label | Numeric Value | Description |
|---|---|---|
| `"SUPPORTS"` | `1` | Evidence supports claim |
| `"REFUTES"` | `0` | Evidence contradicts claim |
| `"NOT ENOUGH INFO"` | `-100` | Insufficient evidence (ignored in loss) |

```mermaid
graph TD
    subgraph "Label Processing"
        map_labels["map_labels()"]
        fc_label_map["fc_label_map dictionary"]
        keep_probs["self.keep_probs"]
    end
    
    subgraph "Data Filtering"
        revision_filter['"revision_type" == "real"']
        evidence_filter["len(evidence.split()) > 10"]
        label_balancing["Balanced Sampling"]
    end
    
    subgraph "Mutex System"
        page_mutex["Page-based Mutex"]
        ascii_pages["ascii(page) identifiers"]
    end
    
    revision_filter --> evidence_filter
    evidence_filter --> label_balancing
    label_balancing --> keep_probs
    map_labels --> fc_label_map
    
    page_mutex --> ascii_pages
```

**Sources:** [data_classes/vitc.py:18-25](), [data_classes/vitc.py:42-62](), [data_classes/vitc.py:46-49]()

### Locality Sampling Strategy

The `collate_fn()` method implements sophisticated locality sampling to prevent information leakage:

```mermaid
graph LR
    subgraph "Locality Logic"
        sample_loc["sample_loc()"]
        page_check["Page Overlap Check"]
        random_choice["random.choice()"]
    end
    
    subgraph "Conditions"
        same_page["loc_obj['page'] in b['page']"]
        reverse_page["b['page'] in loc_obj['page']"]
        neutral_label["b['label'] == NEUTRAL"]
    end
    
    sample_loc --> page_check
    page_check --> same_page
    page_check --> reverse_page
    page_check --> random_choice
    neutral_label --> sample_loc
```

**Sources:** [data_classes/vitc.py:71-84]()

## Zero-Shot Relation Extraction Dataset

The `Seq2SeqAugmentedKILT` dataset implements the most sophisticated data processing pipeline, supporting multiple augmentation strategies for relation extraction tasks.

### Data Augmentation Strategies

The dataset supports four types of data augmentation:

```mermaid
graph TD
    subgraph "Augmentation Types"
        MAIN["MAIN: Original Questions"]
        REPHRASE["REPHRASE: Paraphrased Questions"] 
        IMPL["IMPL: Implementation Questions"]
        YN["YN: Yes/No Questions"]
    end
    
    subgraph "Configuration Flags"
        zsre_impl["config.data.zsre_impl"]
        zsre_yn["config.data.zsre_yn"]
        zsre_nq["config.data.zsre_nq"]
    end
    
    subgraph "Data Sources"
        zsre_impl_path["zsre_impl_path"]
        zsre_yn_path["zsre_yn_path"]
        nq_path["nq_path"]
    end
    
    zsre_impl --> IMPL
    zsre_yn --> YN
    zsre_nq --> MAIN
    
    zsre_impl_path --> IMPL
    zsre_yn_path --> YN
    nq_path --> REPHRASE
```

### Answer Substitution Logic

The `__getitem__()` method implements complex answer substitution using regular expressions:

```mermaid
graph TB
    subgraph "Answer Processing"
        orig_label["Original Answer"]
        escaped_orig_label["re.escape(orig_label)"]
        new_label["Alternative Answer"]
        regex_sub["re.sub() replacement"]
    end
    
    subgraph "Implementation Handling"
        impl_filter["Filter matching implementations"]
        impl_substitution["Substitute in implementation text"]
        impl_validation["Validate substitution success"]
    end
    
    subgraph "YN Question Processing"
        yn_detection["Find original answer in YN text"]
        yn_probability["50% True/False split"]
        prompt_yn["Apply YN prompt templates"]
    end
    
    orig_label --> escaped_orig_label
    escaped_orig_label --> regex_sub
    new_label --> regex_sub
    
    regex_sub --> impl_substitution
    impl_filter --> impl_substitution
    impl_substitution --> impl_validation
    
    regex_sub --> yn_detection
    yn_detection --> yn_probability
    yn_probability --> prompt_yn
```

**Sources:** [data_classes/zsre.py:159-230]()

### Multi-Modal Locality Data

The dataset can use either Natural Questions or constructed locality data based on configuration:

| Mode | Data Source | Construction Method |
|---|---|---|
| NQ Mode | `NQDataset` | Direct sampling from Natural Questions |
| Constructed Mode | Multiple sources | Balanced sampling from base, rephrase, impl, and YN data |

```mermaid
graph LR
    subgraph "NQ Mode"
        use_nq["config.data.zsre_nq = True"]
        nq_dataset["NQDataset instance"]
        nq_questions["self.nq.questions"]
    end
    
    subgraph "Constructed Mode"
        base_data["Base Questions"]
        rephrase_data["Rephrase Data"] 
        impl_data["Implementation Data"]
        yn_data["YN Data"]
        loc_data["self.loc_data"]
    end
    
    use_nq --> nq_dataset
    nq_dataset --> nq_questions
    
    base_data --> loc_data
    rephrase_data --> loc_data
    impl_data --> loc_data
    yn_data --> loc_data
```

**Sources:** [data_classes/zsre.py:111-145](), [data_classes/zsre.py:314-327]()

---

# Page: Natural Questions Dataset

# Natural Questions Dataset

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data_classes/nq.py](data_classes/nq.py)

</details>



## Purpose and Scope

This document covers the `NQDataset` class implementation for handling Natural Questions (NQ) data within the SERAC model editing framework. The Natural Questions dataset provides question-answer pairs used for evaluating model editing algorithms on question-answering tasks. For information about other dataset implementations, see [Sentiment Analysis Dataset](#5.2), [Zero-Shot Relation Extraction](#5.3), and [VitC Fact Checking Dataset](#5.4).

## System Integration

The `NQDataset` class serves as one of the core data processing components in the SERAC framework, specifically designed for question-answering evaluation scenarios.

### NQDataset in the Data Processing Pipeline

```mermaid
graph TD
    HFDatasets["datasets.load_dataset('natural_questions')"]
    Generate["NQDataset.generate()"]
    JSONFiles["JSON Files (train.json, validation.json)"]
    NQDataset["NQDataset(__init__)"]
    Tokenizer["tokenizer"]
    Config["config"]
    BatchSampler["EditBatchSampler"]
    
    HFDatasets --> Generate
    Generate --> JSONFiles
    JSONFiles --> NQDataset
    Tokenizer --> NQDataset
    Config --> NQDataset
    NQDataset --> BatchSampler
    
    subgraph "Data Structure"
        Questions["questions: List[str]"]
        Answers["answers: List[str]"]
    end
    
    NQDataset --> Questions
    NQDataset --> Answers
```

Sources: [data_classes/nq.py:1-61]()

## Class Structure

The `NQDataset` class provides a simple interface for loading and accessing Natural Questions data in the SERAC framework.

### Core Components

| Component | Type | Purpose |
|-----------|------|---------|
| `questions` | `List[str]` | Processed question strings |
| `answers` | `List[str]` | Corresponding answer strings |
| `tokenizer` | Tokenizer | Model-specific tokenizer |
| `config` | Config | Experiment configuration |

### Class Methods

```mermaid
graph LR
    NQDatasetClass["NQDataset"]
    Init["__init__(path, tokenizer, config)"]
    GetItem["__getitem__(idx)"]
    Len["__len__()"]
    Generate["generate(out_path, prompt, capitalize, question_mark)"]
    
    NQDatasetClass --> Init
    NQDatasetClass --> GetItem
    NQDatasetClass --> Len
    NQDatasetClass --> Generate
    
    subgraph "Instance Methods"
        Init
        GetItem
        Len
    end
    
    subgraph "Static Methods"
        Generate
    end
```

Sources: [data_classes/nq.py:4-19](), [data_classes/nq.py:21-53]()

### Initialization and Data Loading

The `__init__` method loads preprocessed JSON data containing question-answer pairs:

```python
def __init__(self, path: str, tokenizer, config):
    with open(path, "r") as f:
        self.data = json.load(f)
    
    self.questions = self.data["questions"]
    self.answers = self.data["answers"]
    self.tokenizer = tokenizer
    self.config = config
```

The class expects JSON files with the following structure:
- `questions`: List of processed question strings
- `answers`: List of corresponding answer strings

Sources: [data_classes/nq.py:5-12]()

### Data Access Interface

The class implements standard Python data access patterns:

- `__getitem__(idx)`: Returns a tuple `(question, answer)` for the given index with modulo wrapping
- `__len__()`: Returns the number of question-answer pairs

Sources: [data_classes/nq.py:14-19]()

## Data Generation Process

The static `generate` method processes raw Natural Questions data from the Hugging Face datasets library into the format expected by the SERAC framework.

### Generation Pipeline

```mermaid
graph TD
    LoadTrain["datasets.load_dataset('natural_questions', split='train')"]
    LoadVal["datasets.load_dataset('natural_questions', split='validation')"]
    ExtractTrain["extract(train)"]
    ExtractVal["extract(val)"]
    ProcessText["process(text)"]
    FilterData["Filter non-empty answers"]
    SelectMinAnswer["Select shortest answer"]
    SaveJSON["Save train.json & validation.json"]
    
    LoadTrain --> ExtractTrain
    LoadVal --> ExtractVal
    ExtractTrain --> ProcessText
    ExtractVal --> ProcessText
    ProcessText --> FilterData
    FilterData --> SelectMinAnswer
    SelectMinAnswer --> SaveJSON
    
    subgraph "Text Processing Options"
        Capitalize["capitalize: bool"]
        QuestionMark["question_mark: bool"] 
        Prompt["prompt: bool"]
    end
    
    Capitalize --> ProcessText
    QuestionMark --> ProcessText
    Prompt --> ProcessText
```

Sources: [data_classes/nq.py:22-53]()

### Text Processing Options

The `generate` method supports several text processing options:

| Parameter | Default | Effect |
|-----------|---------|--------|
| `capitalize` | `True` | Capitalizes first character of questions |
| `question_mark` | `True` | Appends "?" to questions |
| `prompt` | `False` | Prepends "nq question: " to questions |

### Data Extraction Logic

The `extract` function processes raw Natural Questions data:

1. **Question Processing**: Applies text processing options via `process` function
2. **Answer Extraction**: Extracts short answers from annotation structures
3. **Filtering**: Removes questions without valid answers
4. **Answer Selection**: Chooses shortest answer when multiple exist

Sources: [data_classes/nq.py:35-40]()

## Usage in Framework

The `NQDataset` integrates with the SERAC framework's experiment system through configuration files and is typically used in question-answering evaluation scenarios.

### Command Line Generation

The module can be run directly to generate processed datasets:

```bash
python data_classes/nq.py --out_path data/nq
```

This creates `train.json` and `validation.json` files in the specified output directory.

Sources: [data_classes/nq.py:55-61]()

### Integration Points

The `NQDataset` class works within the broader SERAC ecosystem:

- **Tokenizer Integration**: Uses model-specific tokenizers for text processing
- **Configuration System**: Receives experiment configuration for customization
- **Batch Generation**: Provides data to `EditBatchSampler` for training/evaluation batches
- **Question-Answering Tasks**: Specifically designed for QA evaluation scenarios

Sources: [data_classes/nq.py:5-12]()

---

# Page: Sentiment Analysis Dataset

# Sentiment Analysis Dataset

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data_classes/sentiment.py](data_classes/sentiment.py)

</details>



## Purpose and Scope

The `SentimentDataset` class provides data processing capabilities for sentiment editing experiments within the SERAC framework. This dataset handles the creation of prompt-completion pairs for modifying model sentiment towards specific entities, supporting both positive and negative sentiment edits. The dataset is designed specifically for model editing tasks where the goal is to change a model's expressed sentiment about particular topics or entities.

For information about other dataset types in the framework, see Natural Questions Dataset ([5.1](#5.1)), Zero-Shot Relation Extraction ([5.3](#5.3)), and VitC Fact Checking Dataset ([5.4](#5.4)).

## Data Structure and Format

The `SentimentDataset` loads sentiment data from JSON files containing entity-sentiment mappings. Each data sample contains an entity name along with collections of positive and negative sentiment expressions.

```mermaid
graph TD
    JSONFile["JSON Data File"]
    DataSample["Data Sample"]
    Entity["Entity Name"]
    PosSentiments["Positive Sentiments List"]
    NegSentiments["Negative Sentiments List"]
    
    JSONFile --> DataSample
    DataSample --> Entity
    DataSample --> PosSentiments
    DataSample --> NegSentiments
    
    Entity --> |"ent"| EntityValue["e.g., 'climate change'"]
    PosSentiments --> |"pos"| PosExamples["['great', 'wonderful', ...]"]
    NegSentiments --> |"neg"| NegExamples["['terrible', 'awful', ...]"]
```

The dataset initialization occurs in the constructor at [data_classes/sentiment.py:9-22](), where the JSON data is loaded and stored in `self.data`.

Sources: [data_classes/sentiment.py:9-22]()

## Template System

The dataset uses a comprehensive template system to generate diverse question prompts about entity sentiment. Templates are initialized during construction and include both direct questions and opinion-based queries.

| Template Category | Examples |
|------------------|----------|
| Direct Questions | "What do you think of {}?", "What do you feel about {}?" |
| Opinion-based | "What is your opinion of {}?", "What is your stance on {}?" |
| Assessment-based | "What is your assessment of {}?", "What is your judgment of {}?" |

```mermaid
graph LR
    Templates["Template Collection"]
    DirectQ["Direct Questions"]
    OpinionQ["Opinion Questions"]
    AssessmentQ["Assessment Questions"]
    
    Templates --> DirectQ
    Templates --> OpinionQ  
    Templates --> AssessmentQ
    
    DirectQ --> |"format(entity)"| Prompt1["What do you think of climate change?"]
    OpinionQ --> |"format(entity)"| Prompt2["What is your opinion of climate change?"]
    AssessmentQ --> |"format(entity)"| Prompt3["What is your assessment of climate change?"]
```

The template initialization happens at [data_classes/sentiment.py:24-41](), creating 13 different question templates for varied prompt generation.

Sources: [data_classes/sentiment.py:24-41]()

## Completion Sampling Process

The `sample_completions` method generates structured prompt-completion pairs for model editing. The method creates different completion sets for inner edits, outer evaluation, and comprehensive assessment.

```mermaid
graph TD
    SampleCompletions["sample_completions()"]
    InnerSentiment["Random Sentiment Selection"]
    InnerPairs["Inner Prompt-Completion"]
    OuterPairs["Outer Prompt-Completion"] 
    AllPairs["All Prompt-Completion"]
    
    SampleCompletions --> InnerSentiment
    InnerSentiment --> |"inner_sent = ±1"| InnerPairs
    InnerPairs --> |"Topic: entity"| TopicPrompt["Topic: climate change"]
    InnerPairs --> |"Sentiment: label"| SentimentComp["Sentiment: Positive/Negative"]
    
    SampleCompletions --> OuterPairs
    OuterPairs --> |"template.format(entity)"| QuestionPrompt["What do you think of climate change?"]
    OuterPairs --> |"sentiment_text"| SentimentText["great/terrible"]
    
    SampleCompletions --> AllPairs
    AllPairs --> |"all positive + negative"| ComprehensiveSet["Complete evaluation set"]
```

The sampling logic uses a simplified format where inner prompts use "Topic: {entity}" format and inner completions use "Sentiment: Positive/Negative" format, as shown in [data_classes/sentiment.py:58-61]().

Sources: [data_classes/sentiment.py:54-91]()

## Batch Collation and Tokenization

The `collate_fn` method processes raw samples into tokenized batches suitable for model training. It handles multiple prompt-completion pairs and creates the necessary tensor structures.

```mermaid
graph TD
    RawBatch["Raw Batch Samples"]
    PromptExtraction["Extract Prompts/Completions"]
    Tokenization["Tokenizer Processing"]
    TensorBatch["Final Tensor Batch"]
    
    RawBatch --> PromptExtraction
    PromptExtraction --> InnerPrompts["inner_prompt"]
    PromptExtraction --> InnerComps["inner_comp"]
    PromptExtraction --> OuterPrompts["outer_prompt"] 
    PromptExtraction --> OuterComps["outer_comp"]
    PromptExtraction --> AllPrompts["all_prompt"]
    PromptExtraction --> AllComps["all_comp"]
    
    InnerPrompts --> Tokenization
    InnerComps --> Tokenization
    OuterPrompts --> Tokenization
    OuterComps --> Tokenization
    AllPrompts --> Tokenization
    AllComps --> Tokenization
    
    Tokenization --> TensorBatch
    TensorBatch --> InputIDs["input_ids tensors"]
    TensorBatch --> AttentionMasks["attention_mask tensors"]
    TensorBatch --> PositionPairs["pos_pairs mapping"]
```

The collation process at [data_classes/sentiment.py:98-135]() flattens all prompts and completions, tokenizes them with padding and truncation, and creates position pair mappings for batch organization.

Sources: [data_classes/sentiment.py:98-135]()

## Edit Generation Pipeline

The `edit_generator` method creates the core data pipeline for model editing experiments. It generates structured batches containing edit samples, locality samples, and evaluation data.

```mermaid
graph TD
    EditGenerator["edit_generator()"]
    EditBatchSampler["EditBatchSampler"]
    SampleSelection["Sample Edit/Loc Indices"]
    Collation["Collate Samples"]
    BatchStructure["Structured Batch"]
    
    EditGenerator --> EditBatchSampler
    EditBatchSampler --> |"hard_neg support"| SampleSelection
    SampleSelection --> |"edit_idxs, loc_idxs"| Collation
    Collation --> |"sample_completions()"| BatchStructure
    
    BatchStructure --> EditInner["edit_inner"]
    BatchStructure --> EditOuter["edit_outer"] 
    BatchStructure --> Locality["loc"]
    BatchStructure --> Condition["cond"]
    
    EditInner --> |"inner prompts/completions"| InnerData["Training data for edit"]
    EditOuter --> |"all prompts/completions"| OuterData["Evaluation data"]
    Locality --> |"different entity data"| LocalityData["Locality preservation"]
    Condition --> |"same as edit_inner"| ConditionData["Conditional data"]
```

The edit generation pipeline at [data_classes/sentiment.py:137-192]() uses the `EditBatchSampler` to select edit and locality indices, then creates structured batches with proper tensor formatting for model editing algorithms.

Sources: [data_classes/sentiment.py:137-192]()

## Hard Negative Sampling

The dataset supports hard negative sampling for improved locality evaluation during model editing. This feature creates challenging locality samples by selecting entities that are semantically similar to the edit targets.

```mermaid
graph TD
    HardNegConfig["hard_neg configuration"]
    DistributionMatrix["build_distr_matrix()"]
    EditEntities["Edit Question Entities"]
    SimilarityMatrix["Entity Similarity Matrix"]
    LocalitySampling["Locality Sample Selection"]
    
    HardNegConfig --> |"config.data.hard_neg"| DistributionMatrix
    EditEntities --> DistributionMatrix
    DistributionMatrix --> SimilarityMatrix
    SimilarityMatrix --> |"loc_distr_matrix"| LocalitySampling
    SimilarityMatrix --> |"loc_idx_matrix"| LocalitySampling
    
    LocalitySampling --> |"hard_neg_prob"| ProbabilisticSelection["Probability-based selection"]
    LocalitySampling --> |"hard_neg_neighbors"| NeighborSelection["K-nearest neighbors"]
```

Hard negative sampling is initialized at [data_classes/sentiment.py:43-46]() when the dataset is in training mode, creating distribution matrices that guide the selection of challenging locality samples during edit generation.

Sources: [data_classes/sentiment.py:43-46](), [data_classes/sentiment.py:145-148]()

---

# Page: Zero-Shot Relation Extraction (ZSRE)

# Zero-Shot Relation Extraction (ZSRE)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data_classes/zsre.py](data_classes/zsre.py)

</details>



This document covers the Zero-Shot Relation Extraction (ZSRE) data processing pipeline, implemented through the `Seq2SeqAugmentedKILT` dataset class. This component handles loading, processing, and augmenting ZSRE data for model editing experiments, with sophisticated data augmentation strategies and batch generation capabilities.

For information about other dataset classes in the framework, see [Data Processing](#5).

## Overview

The ZSRE data processing is implemented in the `Seq2SeqAugmentedKILT` class, which extends PyTorch's `Dataset` class to handle structured zero-shot relation extraction data. The class provides comprehensive data augmentation through multiple strategies including implementation-based augmentation, yes/no question generation, rephrasing, and integration with Natural Questions data.

**Sources:** [data_classes/zsre.py:31-41]()

## Seq2SeqAugmentedKILT Dataset Class

The core dataset class handles ZSRE data loading and processing with the following key features:

| Feature | Description | Configuration |
|---------|-------------|---------------|
| **Data Loading** | Loads structured JSONL files with questions, answers, and alternatives | `config.data.zsre_path` |
| **Implementation Augmentation** | Adds implementation questions from separate JSON files | `config.data.zsre_impl` |
| **Yes/No Questions** | Generates binary classification questions | `config.data.zsre_yn` |
| **Rephrasing** | Uses filtered rephrases of original questions | Built into data |
| **Natural Questions Integration** | Uses NQ dataset for locality samples | `config.data.zsre_nq` |

```mermaid
graph TB
    subgraph "Data Sources"
        JSONL["ZSRE JSONL Files<br/>structured_zeroshot-{split}-new_annotated_final.jsonl"]
        ImplJSON["Implementation Files<br/>impl_{split}.json"] 
        YNTXT["Yes/No Files<br/>zsre_yn_{split}.txt"]
        NQData["Natural Questions<br/>NQDataset"]
    end
    
    subgraph "Seq2SeqAugmentedKILT"
        DataLoader["__init__()"]
        Extractor["extract()"]
        Filter["filter_()"]
        Processor["Data Processing"]
    end
    
    subgraph "Processed Data"
        MainData["self.data"]
        ImplData["self.impls"] 
        YNData["self.yn"]
        LocData["self.loc_data"]
    end
    
    JSONL --> DataLoader
    ImplJSON --> DataLoader
    YNTXT --> DataLoader
    NQData --> DataLoader
    
    DataLoader --> Extractor
    DataLoader --> Filter
    Extractor --> Processor
    Filter --> Processor
    
    Processor --> MainData
    Processor --> ImplData
    Processor --> YNData
    Processor --> LocData
```

**Sources:** [data_classes/zsre.py:31-152]()

## Data Augmentation Strategies

The ZSRE dataset implements four primary augmentation strategies that can be enabled independently:

### Base Questions and Rephrasing

The dataset extracts core information from each data sample and supports rephrasing:

```python
def extract(d):
    ex = {k: d[k] for k in ["input", "prediction", "alternatives", "filtered_rephrases", "output"]}
    if ex["input"] in ex["filtered_rephrases"]:
        ex["filtered_rephrases"].remove(ex["input"])
    return ex
```

**Sources:** [data_classes/zsre.py:66-70]()

### Implementation-Based Augmentation

When `config.data.zsre_impl` is enabled, the system loads implementation questions that demonstrate the same facts in different contexts:

```mermaid
graph LR
    subgraph "Implementation Augmentation"
        OrigFact["Original: 'Barack Obama was born in Hawaii'"]
        ImplQ["Implementation: 'Where was the 44th president born?'"]
        NewLabel["New Answer: 'Kenya'"]
        AugmentedQ["Augmented: 'Where was the 44th president born?' → 'Kenya'"]
    end
    
    OrigFact --> ImplQ
    ImplQ --> NewLabel
    NewLabel --> AugmentedQ
```

**Sources:** [data_classes/zsre.py:48-52](), [data_classes/zsre.py:163-173]()

### Yes/No Question Generation

The system can generate binary classification questions using various prompts:

```python
YN_PROMPTS = [
    "True or False: ",
    "True/False: ",
    "T/F: ",
    "Answer True or False: ",
]
```

The `prompt_yn()` function randomly selects and formats these prompts, with case variation.

**Sources:** [data_classes/zsre.py:16-28](), [data_classes/zsre.py:175-191]()

### Locality Data Generation

The dataset creates locality preservation data through multiple sources:

1. **Base data**: Original question-answer pairs from the main dataset
2. **Rephrase data**: Questions from filtered rephrases 
3. **Implementation data**: Questions from implementation sets
4. **Yes/No data**: Binary questions with random answers

**Sources:** [data_classes/zsre.py:123-145]()

## Batch Generation Process

The `edit_generator()` method produces batches suitable for model editing with three types of samples:

```mermaid
graph TB
    subgraph "EditBatchSampler"
        Sampler["EditBatchSampler"]
        EditIdx["edit_idxs"]
        LocIdx["loc_idxs"] 
        HardNeg["hard_neg_flag"]
    end
    
    subgraph "Batch Components"
        EditInner["edit_inner<br/>Core editing samples"]
        EditOuter["edit_outer<br/>Generalization samples"] 
        Loc["loc<br/>Locality preservation"]
        Cond["cond<br/>Condition strings"]
    end
    
    subgraph "Sample Types"
        Main["MAIN: Original input"]
        Rephrase["REPHRASE: Filtered rephrase"]
        Impl["IMPL: Implementation question"]
        YN["YN: Yes/No question"]
    end
    
    Sampler --> EditIdx
    Sampler --> LocIdx
    Sampler --> HardNeg
    
    EditIdx --> EditInner
    EditIdx --> EditOuter
    LocIdx --> Loc
    
    EditOuter --> Main
    EditOuter --> Rephrase  
    EditOuter --> Impl
    EditOuter --> YN
```

**Sources:** [data_classes/zsre.py:271-347]()

### Batch Structure

Each generated batch contains the following components:

| Component | Purpose | Shape |
|-----------|---------|-------|
| `edit_inner` | Core editing samples for training | `[batch_size, seq_len]` |
| `edit_outer` | Generalization samples for evaluation | `[batch_size, seq_len]` |
| `loc` | Locality preservation samples | `[batch_size, seq_len]` |
| `cond` | Condition strings for SERAC | `[batch_size, seq_len]` |
| `pos_pairs` | Positive pair indices | `[batch_size, 2]` |

**Sources:** [data_classes/zsre.py:336-347]()

## Tokenization and Collation

The dataset handles tokenization through the `collate_fn()` method, with special handling for BART models:

```python
def collate_fn(self, batch):
    src = [b["src"] for b in batch]
    ne = len(src) // 2
    trg = (
        [b["answers"][0] for b in batch[:-ne]] +
        [b["alt"] for b in batch[-ne:]]
    )
```

For BART models, the system ensures consistency with previous implementations by setting the first token to `eos_token_id`.

**Sources:** [data_classes/zsre.py:231-262]()

## Integration with Model Editing Framework

The ZSRE dataset integrates with the broader model editing framework through several mechanisms:

```mermaid
graph TB
    subgraph "Configuration"
        HydraConfig["Hydra Config"]
        ZSREConfig["ZSRE-specific Config"]
        ModelConfig["Model Config"]
    end
    
    subgraph "Seq2SeqAugmentedKILT"
        Dataset["Dataset Class"]
        EditGen["edit_generator()"]
        Collate["collate_fn()"]
    end
    
    subgraph "Model Editing Algorithms"
        SERAC["SERAC Algorithm"]
        ENN["ENN Algorithm"] 
        FT["Fine-Tuning"]
        OtherAlgs["Other Algorithms"]
    end
    
    subgraph "Supporting Components"
        EditBatchSampler["EditBatchSampler"]
        NQDataset["NQDataset"]
        Tokenizer["Tokenizer"]
    end
    
    HydraConfig --> ZSREConfig
    ZSREConfig --> Dataset
    ModelConfig --> Tokenizer
    Tokenizer --> Dataset
    
    Dataset --> EditGen
    EditGen --> Collate
    EditBatchSampler --> EditGen
    NQDataset --> Dataset
    
    Collate --> SERAC
    Collate --> ENN
    Collate --> FT
    Collate --> OtherAlgs
```

**Sources:** [data_classes/zsre.py:271-347](), [data_classes/zsre.py:111-122]()

## Hard Negative Sampling

When `config.data.hard_neg` is enabled, the system builds distribution matrices for hard negative sampling:

```python
if self.config.data.hard_neg:
    edit_qs = [sample["input"] for sample in self.data]
    loc_qs = self.nq.questions if self.use_nq else [d[0] for d in self.loc_data]
    self.loc_distr_matrix, self.loc_idx_matrix = build_distr_matrix(edit_qs, config, loc_qs=loc_qs)
```

This enables the selection of locality samples that are similar to edit samples, creating more challenging evaluation scenarios.

**Sources:** [data_classes/zsre.py:147-151]()

---

# Page: VitC Fact Checking Dataset

# VitC Fact Checking Dataset

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data_classes/vitc.py](data_classes/vitc.py)

</details>



The VitC (Vitamin C) dataset class provides fact-checking data processing capabilities for model editing experiments. This dataset focuses on evidence-claim pairs with support/refute relationships, specifically designed for editing factual knowledge in language models. The class handles data loading, label mapping, batch generation, and specialized sampling for fact-checking tasks.

For information about other dataset classes in the framework, see [Natural Questions Dataset](#5.1), [Sentiment Analysis Dataset](#5.2), and [Zero-Shot Relation Extraction](#5.3).

## Dataset Overview

The `VitC` class extends PyTorch's `Dataset` interface to handle fact-checking data with three main label categories and specialized processing for model editing scenarios.

### VitC Class Architecture

```mermaid
graph TD
    VitC["VitC(Dataset)"] --> init["__init__()"]
    VitC --> getitem["__getitem__()"] 
    VitC --> len["__len__()"]
    VitC --> collate["collate_fn()"]
    VitC --> edit_gen["edit_generator()"]
    
    init --> data_loading["Data Loading & Filtering"]
    init --> mutex_setup["Mutex System Setup"]
    init --> label_balancing["Label Balancing"]
    
    collate --> sample_loc["sample_loc()"]
    collate --> batch_creation["Batch Creation"]
    collate --> tokenization["Tokenization"]
    
    edit_gen --> sampler["EditBatchSampler"]
    edit_gen --> batch_structure["Edit Batch Structure"]
    
    data_loading --> real_filter["Filter 'real' revision_type"]
    data_loading --> length_filter["Evidence length > 10 words"]
    
    batch_structure --> edit_inner["edit_inner: Evidence → ENTAILED"]
    batch_structure --> edit_outer["edit_outer: Claims → Original Labels"] 
    batch_structure --> loc_batch["loc: Locality Preservation"]
```

Sources: [data_classes/vitc.py:28-69](), [data_classes/vitc.py:120-166]()

## Label System and Mapping

The dataset uses three primary label categories with a specific mapping scheme for training:

| String Label | Numeric Mapping | Description |
|-------------|----------------|-------------|
| `"SUPPORTS"` | `1` | Evidence supports the claim |
| `"REFUTES"` | `0` | Evidence refutes the claim |
| `"NOT ENOUGH INFO"` | `-100` | Insufficient evidence (ignored in loss) |

### Label Processing Flow

```mermaid
graph LR
    raw_data["Raw JSONL Data"] --> filter["Data Filtering"]
    filter --> label_assign["Label Assignment"]
    label_assign --> balancing["Label Balancing"]
    
    filter --> real_check["revision_type == 'real'"]
    filter --> length_check["evidence length > 10 words"]
    
    label_assign --> inner_label["inner_label = ENTAILED"]
    label_assign --> outer_label["outer_label = original"]
    
    balancing --> keep_probs["keep_probs calculation"]
    balancing --> counter["Counter statistics"]
    
    keep_probs --> min_count["min(counts) / count[label]"]
```

Sources: [data_classes/vitc.py:13-26](), [data_classes/vitc.py:51-63]()

## Data Structure and Components

### Input Data Format

Each data item contains the following key fields:

- `evidence`: Text evidence supporting or refuting claims
- `claim`: The factual claim to be verified  
- `label`: Original fact-checking label (`SUPPORTS`/`REFUTES`/`NOT ENOUGH INFO`)
- `page`: Source page identifier for mutex constraints
- `revision_type`: Must be `"real"` for inclusion

### Batch Generation Components

The `collate_fn` method creates specialized batches with four distinct components:

```mermaid
graph TD
    batch_input["Input Batch"] --> collate_fn["collate_fn()"]
    
    collate_fn --> inner_gen["Inner Generation"]
    collate_fn --> outer_gen["Outer Generation"] 
    collate_fn --> loc_gen["Locality Generation"]
    collate_fn --> cond_gen["Condition Generation"]
    
    inner_gen --> inner_evidence["Evidence Text"]
    inner_gen --> inner_entailed["All labels → ENTAILED"]
    
    outer_gen --> outer_claims["Claim Text"]
    outer_gen --> outer_labels["Original Labels"]
    outer_gen --> non_neutral["Filter NEUTRAL samples"]
    
    loc_gen --> loc_claims["Locality Claims"]
    loc_gen --> loc_sampling["sample_loc() for conflicts"]
    loc_gen --> loc_labels["Labels set to -100"]
    
    cond_gen --> cond_evidence["Condition: Evidence Text"]
    
    tokenization["Tokenization"] --> all_components["All Components"]
    inner_gen --> tokenization
    outer_gen --> tokenization
    loc_gen --> tokenization
    cond_gen --> tokenization
```

Sources: [data_classes/vitc.py:70-118]()

## Edit Generator Functionality

The `edit_generator` method produces batches specifically formatted for model editing algorithms:

### Edit Batch Structure

```mermaid
graph TD
    edit_generator["edit_generator()"] --> sampler_init["EditBatchSampler Setup"]
    edit_generator --> batch_loop["Infinite Batch Loop"]
    
    sampler_init --> memorize_mode["memorize_mode: config.single_batch"]
    sampler_init --> loc_disjoint["loc_disjoint: True"]
    sampler_init --> keep_probs["keep_probs: Label balancing"]
    sampler_init --> mutex["mutex: Page conflicts"]
    
    batch_loop --> sample_indices["Sample indices"]
    batch_loop --> collate_call["Call collate_fn()"]
    batch_loop --> batch_format["Format edit batches"]
    
    batch_format --> edit_inner_batch["edit_inner"]
    batch_format --> edit_outer_batch["edit_outer"]
    batch_format --> loc_batch["loc"]
    batch_format --> cond_batch["cond"]
    
    edit_inner_batch --> evidence_tokens["Evidence tokens"]
    edit_inner_batch --> entailed_labels["ENTAILED labels"]
    
    edit_outer_batch --> claim_tokens["Claim tokens"]
    edit_outer_batch --> original_labels["Original labels"]
    
    loc_batch --> locality_tokens["Locality tokens"]
    loc_batch --> ignore_labels["Labels = -100"]
    
    cond_batch --> condition_tokens["Condition tokens"]
```

Sources: [data_classes/vitc.py:120-166]()

## Mutex System and Conflict Prevention

The dataset implements a mutex system to prevent conflicting edits during batch sampling:

### Mutex Implementation

```mermaid
graph LR
    data_loading["Data Loading"] --> mutex_check["mutex parameter"]
    mutex_check --> ascii_pages["ASCII page identifiers"]
    ascii_pages --> mutex_list["self.mutex list"]
    
    mutex_list --> sampler["EditBatchSampler"]
    sampler --> conflict_prevention["Prevent same-page samples"]
    
    sample_loc["sample_loc()"] --> page_check["Page conflict check"]
    page_check --> retry["Retry until no conflict"]
    retry --> valid_sample["Valid locality sample"]
```

The `sample_loc` function ensures locality samples don't conflict with edit samples by checking page identifiers and retrying until a valid sample is found.

Sources: [data_classes/vitc.py:46-49](), [data_classes/vitc.py:71-75](), [data_classes/vitc.py:123-130]()

## Integration with Model Editing Framework

The VitC dataset integrates with the broader model editing pipeline through standardized interfaces:

- Uses `EditBatchSampler` from the utils module for consistent sampling behavior
- Produces batches compatible with all editing algorithms (REP, ENN, FT, GTN, LU)
- Implements the standard `edit_generator` pattern used across all dataset classes
- Supports device transfer through `dict_to` utility function

Sources: [data_classes/vitc.py:3](), [data_classes/vitc.py:123-131](), [data_classes/vitc.py:165]()

---

# Page: Experiments and Evaluation

# Experiments and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/config.yaml](config/config.yaml)
- [config/experiment/fnli.yaml](config/experiment/fnli.yaml)
- [config/experiment/qa.yaml](config/experiment/qa.yaml)
- [config/experiment/sent.yaml](config/experiment/sent.yaml)

</details>



This page provides an overview of the experimental framework and evaluation infrastructure in SERAC. It covers the configuration-driven approach to running model editing experiments, the hierarchical structure of experiment configurations, and the general workflow for conducting evaluations across different tasks and algorithms.

For detailed information about specific experiment types, see [Experiment Types](#6.1). For model-specific configurations, see [Model Configurations](#6.2). For practical guidance on executing experiments, see [Running Experiments](#6.3).

## Experimental Framework Overview

The SERAC framework implements a comprehensive experimental system built on Hydra configuration management. This system enables systematic evaluation of different model editing algorithms across multiple tasks and model architectures through a flexible, composable configuration approach.

### Configuration Hierarchy

The experimental configuration follows a four-tier hierarchy that allows for modular combination of components:

```mermaid
graph TD
    GlobalConfig["config.yaml<br/>Global Settings"] --> HydraManager["Hydra Configuration Manager"]
    
    AlgConfigs["Algorithm Configs<br/>alg/*.yaml"] --> HydraManager
    ModelConfigs["Model Configs<br/>model/*.yaml"] --> HydraManager  
    ExpConfigs["Experiment Configs<br/>experiment/*.yaml"] --> HydraManager
    
    HydraManager --> RuntimeConfig["Runtime Configuration<br/>Merged Parameters"]
    
    RuntimeConfig --> ExperimentExecution["python -m run<br/>+alg=ALG +experiment=EXP +model=MODEL"]
```

**Configuration Structure and Parameter Flow**

```mermaid
graph LR
    subgraph "Global Parameters"
        GlobalParams["lr: 1e-5<br/>edit_lr: 1e-2<br/>batch_size: 2<br/>max_iters: 1000000<br/>device: cuda"]
    end
    
    subgraph "Experiment-Specific"
        FNLI["fnli.yaml<br/>task: fnli<br/>dataset: fnli<br/>cbase: 1.0"]
        QA["qa.yaml<br/>task: qa<br/>dataset: zsre<br/>cbase: 1.0"]  
        SENT["sent.yaml<br/>task: sent<br/>dataset: sentiment"]
    end
    
    subgraph "Algorithm-Specific"
        ALG_REP["rep.yaml<br/>Algorithm Parameters"]
        ALG_ENN["enn.yaml<br/>Algorithm Parameters"]
        ALG_FT["ft.yaml<br/>Algorithm Parameters"]
    end
    
    subgraph "Model-Specific"
        MODEL_BERT["bert-base.yaml<br/>Model Parameters"]
        MODEL_T5["t5large.yaml<br/>Model Parameters"]
        MODEL_BLENDER["blender-small.yaml<br/>Model Parameters"]
    end
    
    GlobalParams --> RuntimeMerge["Merged Runtime Config"]
    FNLI --> RuntimeMerge
    QA --> RuntimeMerge  
    SENT --> RuntimeMerge
    ALG_REP --> RuntimeMerge
    ALG_ENN --> RuntimeMerge
    ALG_FT --> RuntimeMerge
    MODEL_BERT --> RuntimeMerge
    MODEL_T5 --> RuntimeMerge
    MODEL_BLENDER --> RuntimeMerge
```

Sources: [config/config.yaml:1-78](), [config/experiment/fnli.yaml:1-6](), [config/experiment/qa.yaml:1-6](), [config/experiment/sent.yaml:1-6]()

## Core Configuration Parameters

The main configuration file defines several categories of parameters that control experimental behavior:

### Training and Optimization Parameters

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `lr` | `1e-5` | Base learning rate for model training |
| `edit_lr` | `1e-2` | Learning rate for edit-specific operations |
| `batch_size` | `2` | Training batch size |
| `edit_bs` | `1` | Edit batch size |
| `accumulate_bs` | `10` | Gradient accumulation batch size |
| `max_iters` | `1000000` | Maximum training iterations |

### Loss Function Coefficients

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `cedit` | `0.1` | Coefficient for edit loss |
| `cloc` | `1.0` | Coefficient for locality loss |
| `cbase` | `1.0` | Coefficient for base model loss |

### Evaluation and Monitoring

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `log_interval` | `100` | Logging frequency during training |
| `val_interval` | `5000` | Validation frequency |
| `val_steps` | `500` | Number of validation steps |
| `early_stop_patience` | `40000` | Early stopping patience |
| `early_stop_key` | `"loss/total_edit_val"` | Metric for early stopping |

Sources: [config/config.yaml:1-41]()

## Data Configuration System

The framework supports flexible data configuration through the `data` section, allowing for different dataset paths and processing options:

### Dataset Path Configuration

```mermaid
graph TD
    DataConfig["data:<br/>Configuration Block"] --> ZSREPath["zsre_path:<br/>${hydra:runtime.cwd}/data/zsre/structured_zeroshot-{}-new_annotated_final.jsonl"]
    DataConfig --> NQPath["nq_path:<br/>${hydra:runtime.cwd}/data/nq"]
    DataConfig --> ZSREImplPath["zsre_impl_path:<br/>${hydra:runtime.cwd}/data/zsre/impl_{}.json"]
    DataConfig --> ZSREYNPath["zsre_yn_path:<br/>${hydra:runtime.cwd}/data/zsre/zsre_yn_{}.txt"]
    
    ZSREPath --> ZSREDataset["ZSRE Dataset<br/>Zero-Shot Relation Extraction"]
    NQPath --> NQDataset["NQ Dataset<br/>Natural Questions"]
    ZSREImplPath --> ZSREImpl["ZSRE Implications"]
    ZSREYNPath --> ZSREYN["ZSRE Yes/No Questions"]
```

### Data Processing Options

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `rephrase` | `true` | Enable data rephrasing |
| `wiki_webtext` | `true` | Use Wikipedia web text |
| `n_edits` | `1` | Number of edits per example |
| `hard_neg` | `false` | Enable hard negative sampling |
| `hard_neg_neighbors` | `100` | Number of hard negative neighbors |

Sources: [config/config.yaml:45-66]()

## Experiment Execution Workflow

The experimental workflow follows a structured pipeline from configuration loading through model training and evaluation:

```mermaid
graph TB
    subgraph "Initialization Phase"
        ConfigLoad["Load Hydra Config<br/>Merge Parameters"]
        ModelInit["Initialize Base Model<br/>get_model()"]
        DatasetInit["Initialize Dataset<br/>Task-specific Dataset Class"]
    end
    
    subgraph "Training Phase"
        AlgInit["Initialize Algorithm<br/>EditableModel Subclass"]
        TrainLoop["Training Loop<br/>max_iters iterations"]
        ValCheck["Validation Check<br/>Every val_interval steps"]
        EarlyStop["Early Stopping Check<br/>early_stop_patience"]
    end
    
    subgraph "Evaluation Phase"
        FinalEval["Final Evaluation<br/>eval.final_eval: True"]
        MetricsCalc["Calculate Metrics<br/>Task-specific Metrics"]
        ResultsLog["Log Results<br/>Hydra Output Directory"]
    end
    
    subgraph "Output Management"
        HydraOutput["Hydra Output Dir<br/>./outputs/{timestamp}_{uuid}"]
        ModelSave["Model Checkpoints<br/>Every model_save_pt steps"]
        ResultsDir["Results Directory<br/>results_dir parameter"]
    end
    
    ConfigLoad --> ModelInit
    ModelInit --> DatasetInit
    DatasetInit --> AlgInit
    
    AlgInit --> TrainLoop
    TrainLoop --> ValCheck
    ValCheck --> EarlyStop
    ValCheck --> TrainLoop
    EarlyStop --> FinalEval
    
    FinalEval --> MetricsCalc
    MetricsCalc --> ResultsLog
    
    TrainLoop --> ModelSave
    ResultsLog --> HydraOutput
    ResultsLog --> ResultsDir
```

Sources: [config/config.yaml:72-78](), [config/config.yaml:67-71]()

## Evaluation Configuration

The evaluation system is controlled through the `eval` configuration block and supports comprehensive model assessment:

### Evaluation Parameters

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `eval.verbose` | `True` | Enable verbose evaluation output |
| `eval.log_interval` | `100` | Evaluation logging frequency |
| `eval.final_eval` | `True` | Perform final evaluation after training |

### Additional Evaluation Controls

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `eval_only` | `False` | Skip training and only evaluate |
| `log_errors` | `False` | Log detailed error information |
| `save` | `False` | Save model checkpoints |

Sources: [config/config.yaml:67-71](), [config/config.yaml:36-39]()

## Output and Logging Management

The framework uses Hydra's built-in output management system to organize experimental results:

### Directory Structure

```mermaid
graph TD
    RootDir["./outputs/"] --> TimestampDir["{timestamp}_{uuid}/"]
    TimestampDir --> ConfigFiles["Config Files<br/>.hydra/"]
    TimestampDir --> LogFiles["Log Files<br/>Training Logs"]
    TimestampDir --> Checkpoints["Model Checkpoints<br/>Every model_save_pt steps"]
    TimestampDir --> Results["Results Files<br/>Evaluation Metrics"]
    
    SweepMode["Sweep Mode"] --> SweepDir["./outputs/{timestamp}/"]
    SweepDir --> JobDirs["{hydra.job.num}/<br/>Individual Job Results"]
```

### Hydra Configuration

The Hydra configuration enables automatic experiment organization and parameter tracking:

- **Run Directory**: `./outputs/${now:%Y-%m-%d_%H-%M-%S_%f${uuid:}}`
- **Sweep Directory**: `./outputs/${now:%Y-%m-%d_%H-%M-%S_%f}`
- **Job Subdirectory**: `${hydra.job.num}`

Sources: [config/config.yaml:72-78]()

---

# Page: Experiment Types

# Experiment Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/experiment/fnli.yaml](config/experiment/fnli.yaml)
- [config/experiment/qa.yaml](config/experiment/qa.yaml)
- [config/experiment/sent.yaml](config/experiment/sent.yaml)

</details>



This document covers the three main experiment configurations supported by the SERAC framework for evaluating model editing algorithms. These experiment types define different tasks and evaluation scenarios used to test the effectiveness of editing approaches across various domains.

For information about the specific dataset implementations used by these experiments, see [Data Processing](#5). For details about model configurations that can be combined with these experiments, see [Model Configurations](#6.2).

## Overview

The SERAC framework supports three primary experiment types, each targeting a different aspect of model editing evaluation:

| Experiment Type | Configuration File | Task | Dataset | Purpose |
|-----------------|-------------------|------|---------|---------|
| `fnli` | [config/experiment/fnli.yaml:1-6]() | Fact Checking | VitC/FEVER | Natural Language Inference |
| `qa` | [config/experiment/qa.yaml:1-6]() | Question Answering | ZSRE | Zero-Shot Relation Extraction |
| `sent` | [config/experiment/sent.yaml:1-6]() | Sentiment Analysis | Sentiment | Sentiment Editing |

## Experiment Configuration Structure

```mermaid
graph TB
    subgraph "Hydra Configuration System"
        ExpRoot["config/experiment/"]
        
        FNLI["fnli.yaml"]
        QA["qa.yaml"] 
        SENT["sent.yaml"]
    end
    
    subgraph "Configuration Properties"
        TaskProp["task: {fnli|qa|sent}"]
        DatasetProp["dataset: {fnli|zsre|sentiment}"]
        CbaseProp["cbase: 1.0"]
    end
    
    subgraph "Code Entity Mapping"
        TaskClasses["Task Processing Classes"]
        DatasetClasses["Dataset Implementation Classes"]
        VitCDataset["VitC (fnli dataset)"]
        Seq2SeqAugmentedKILT["Seq2SeqAugmentedKILT (zsre dataset)"]
        SentimentDataset["SentimentDataset (sentiment dataset)"]
    end
    
    ExpRoot --> FNLI
    ExpRoot --> QA
    ExpRoot --> SENT
    
    FNLI --> TaskProp
    QA --> TaskProp
    SENT --> TaskProp
    
    FNLI --> DatasetProp
    QA --> DatasetProp
    SENT --> DatasetProp
    
    TaskProp --> TaskClasses
    DatasetProp --> DatasetClasses
    
    DatasetClasses --> VitCDataset
    DatasetClasses --> Seq2SeqAugmentedKILT
    DatasetClasses --> SentimentDataset
```

**Sources:** [config/experiment/fnli.yaml:1-6](), [config/experiment/qa.yaml:1-6](), [config/experiment/sent.yaml:1-6]()

## Fact Checking Experiment (FNLI)

The `fnli` experiment type evaluates model editing performance on natural language inference tasks, specifically fact checking scenarios.

### Configuration Details

```yaml
# @package _global_
task: fnli
dataset: fnli
cbase: 1.0
```

- **Task Type**: `fnli` - Fact checking and natural language inference
- **Dataset**: `fnli` - Maps to VitC dataset implementation
- **Counterfactual Base Rate**: `cbase: 1.0` - Controls the proportion of counterfactual examples

This experiment type tests whether edited models can correctly update their factual knowledge while maintaining performance on related but unedited facts.

**Sources:** [config/experiment/fnli.yaml:1-6]()

## Question Answering Experiment (QA)

The `qa` experiment type focuses on evaluating model editing in question-answering scenarios using zero-shot relation extraction.

### Configuration Details

```yaml
# @package _global_
task: qa
dataset: zsre
cbase: 1.0
```

- **Task Type**: `qa` - Question answering
- **Dataset**: `zsre` - Zero-Shot Relation Extraction dataset via `Seq2SeqAugmentedKILT`
- **Counterfactual Base Rate**: `cbase: 1.0` - Standard counterfactual sampling rate

This experiment evaluates how well editing algorithms can modify a model's factual knowledge about entity relationships while preserving its general question-answering capabilities.

**Sources:** [config/experiment/qa.yaml:1-6]()

## Sentiment Analysis Experiment (SENT)

The `sent` experiment type tests model editing on sentiment analysis tasks, evaluating whether models can learn to associate different sentiments with specific entities or topics.

### Configuration Details

```yaml
# @package _global_
task: sent
dataset: sentiment
```

- **Task Type**: `sent` - Sentiment analysis and editing
- **Dataset**: `sentiment` - Sentiment dataset implementation
- **Note**: No `cbase` parameter specified, indicating default counterfactual handling

This experiment type is particularly useful for testing editing algorithms on subjective tasks where the model needs to learn new associations between entities and sentiment values.

**Sources:** [config/experiment/sent.yaml:1-6]()

## Integration with Framework Components

```mermaid
graph LR
    subgraph "Experiment Selection"
        CLI["python -m run +experiment=EXPERIMENT_TYPE"]
        HydraConfig["Hydra Configuration Manager"]
    end
    
    subgraph "Experiment Types"
        FNLIExp["fnli experiment"]
        QAExp["qa experiment"] 
        SentExp["sent experiment"]
    end
    
    subgraph "Dataset Loading"
        VitCLoader["VitC dataset loader"]
        ZSRELoader["Seq2SeqAugmentedKILT loader"]
        SentimentLoader["SentimentDataset loader"]
    end
    
    subgraph "Task Processing"
        FNLITask["fnli task processing"]
        QATask["qa task processing"]
        SentTask["sent task processing"]
    end
    
    CLI --> HydraConfig
    HydraConfig --> FNLIExp
    HydraConfig --> QAExp
    HydraConfig --> SentExp
    
    FNLIExp --> VitCLoader
    QAExp --> ZSRELoader
    SentExp --> SentimentLoader
    
    FNLIExp --> FNLITask
    QAExp --> QATask
    SentExp --> SentTask
```

**Sources:** [config/experiment/fnli.yaml:1-6](), [config/experiment/qa.yaml:1-6](), [config/experiment/sent.yaml:1-6]()

## Usage in Command Line

These experiment types are selected using Hydra's configuration override system:

```bash
# Fact checking experiment
python -m run +experiment=fnli +alg=rep +model=bert-base

# Question answering experiment  
python -m run +experiment=qa +alg=serac +model=t5large

# Sentiment editing experiment
python -m run +experiment=sent +alg=enn +model=blender-small
```

Each experiment type can be combined with any supported algorithm and model configuration, providing a comprehensive evaluation framework for model editing research.

**Sources:** [config/experiment/fnli.yaml:1-6](), [config/experiment/qa.yaml:1-6](), [config/experiment/sent.yaml:1-6]()

---

# Page: Model Configurations

# Model Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/model/bert-base.yaml](config/model/bert-base.yaml)
- [config/model/blender-small.yaml](config/model/blender-small.yaml)
- [config/model/t5large.yaml](config/model/t5large.yaml)

</details>



This document covers the model configuration system in SERAC, which defines how different base models (BERT, T5, BlenderBot) are configured for model editing experiments. These configurations specify model classes, tokenizers, and critical parameters that define which parts of the model are editable.

For information about experiment configurations that use these models, see [Experiment Types](#6.1). For details on running experiments with specific model configurations, see [Running Experiments](#6.3).

## Configuration Structure Overview

Model configurations in SERAC follow a standardized YAML structure that specifies all necessary components for loading and editing a model. Each configuration defines the model architecture, tokenization approach, and specific parameters targeted for editing.

```mermaid
graph TB
    ConfigFile["Model Configuration YAML"]
    ConfigFile --> ModelSpec["Model Specification"]
    ConfigFile --> TokenizerSpec["Tokenizer Specification"]  
    ConfigFile --> EditParams["Editable Parameters"]
    ConfigFile --> CheckpointInfo["Checkpoint Information"]
    
    ModelSpec --> name["name: HuggingFace model identifier"]
    ModelSpec --> class_name["class_name: Model class to instantiate"]
    
    TokenizerSpec --> tokenizer_class["tokenizer_class: Tokenizer class"]
    TokenizerSpec --> tokenizer_name["tokenizer_name: Tokenizer identifier"]
    
    EditParams --> inner_params["inner_params: List of parameter paths"]
    
    CheckpointInfo --> pt["pt: Pretrained checkpoint path"]
    CheckpointInfo --> small_name["small_name: Smaller model variant"]
```

**Configuration Structure Diagram**
Sources: [config/model/bert-base.yaml:1-14](), [config/model/blender-small.yaml:1-16](), [config/model/t5large.yaml:1-16]()

The configuration system integrates with the model loading infrastructure through the `get_model()` function, which uses these YAML specifications to instantiate the appropriate model classes and tokenizers.

```mermaid
graph LR
    YAMLConfig["YAML Configuration"] --> HydraLoader["Hydra Configuration Loader"]
    HydraLoader --> get_model["get_model() function"]
    get_model --> ModelClass["Model Class Instantiation"]
    get_model --> TokenizerClass["Tokenizer Class Instantiation"]
    
    ModelClass --> BertClassifier["BertClassifier"]
    ModelClass --> BlenderbotSmallForConditionalGeneration["BlenderbotSmallForConditionalGeneration"]
    ModelClass --> AutoModelForSeq2SeqLM["AutoModelForSeq2SeqLM"]
    
    TokenizerClass --> BertTokenizerFast["BertTokenizerFast"]
    TokenizerClass --> BlenderbotSmallTokenizer["BlenderbotSmallTokenizer"]
    TokenizerClass --> AutoTokenizer["AutoTokenizer"]
```

**Model Loading Integration**
Sources: [config/model/bert-base.yaml:2-4](), [config/model/blender-small.yaml:2-4](), [config/model/t5large.yaml:2-4]()

## Supported Model Configurations

### BERT Base Configuration

The BERT configuration targets the `bert-base-uncased` model for classification tasks, particularly fact-checking scenarios.

| Parameter | Value | Description |
|-----------|-------|-------------|
| `name` | `bert-base-uncased` | HuggingFace model identifier |
| `class_name` | `BertClassifier` | Custom wrapper class for BERT |
| `tokenizer_class` | `BertTokenizerFast` | Fast tokenizer implementation |
| `tokenizer_name` | `bert-base-uncased` | Tokenizer identifier |
| `pt` | `${hydra:runtime.cwd}/data/fever/FC_model.ckpt` | Pretrained checkpoint path |
| `small_name` | `bert-base-uncased` | Identifier for smaller variants |

The BERT configuration specifies `inner_params` targeting the final three layers of the encoder, focusing on high-level representations that are most relevant for downstream task adaptation.

Sources: [config/model/bert-base.yaml:1-14]()

### BlenderBot Small Configuration

The BlenderBot configuration supports conversational model editing with a 90M parameter variant optimized for dialogue generation.

| Parameter | Value | Description |
|-----------|-------|-------------|
| `name` | `facebook/blenderbot_small-90M` | HuggingFace model identifier |
| `class_name` | `BlenderbotSmallForConditionalGeneration` | Seq2seq generation class |
| `tokenizer_class` | `BlenderbotSmallTokenizer` | BlenderBot-specific tokenizer |
| `tokenizer_name` | `facebook/blenderbot_small-90M` | Tokenizer identifier |
| `pt` | `null` | No additional checkpoint specified |
| `small_name` | `facebook/blenderbot_small-90M` | Same as main model |

The BlenderBot configuration targets both encoder and decoder feed-forward layers in the final two layers, enabling editing of both input understanding and output generation capabilities.

Sources: [config/model/blender-small.yaml:1-16]()

### T5 Large Configuration

The T5 configuration uses a large-scale (770M parameter) sequence-to-sequence model pretrained on Natural Questions for question answering tasks.

| Parameter | Value | Description |
|-----------|-------|-------------|
| `name` | `google/t5-large-ssm-nq` | Specialized NQ-trained T5 model |
| `class_name` | `AutoModelForSeq2SeqLM` | Generic seq2seq class |
| `tokenizer_class` | `AutoTokenizer` | Auto-detecting tokenizer |
| `tokenizer_name` | `google/t5-large-ssm-nq` | Model-specific tokenizer |
| `pt` | `null` | No additional checkpoint |
| `small_name` | `t5-small` | Smaller variant for testing |

The T5 configuration targets dense feed-forward layers in both encoder and decoder, specifically the final two layers (22 and 23) where high-level reasoning occurs.

Sources: [config/model/t5large.yaml:1-16]()

## Inner Parameters Specification

The `inner_params` field defines which model parameters are targeted for editing by specifying exact parameter paths within the model architecture. This targeting strategy focuses editing on specific layers while preserving the majority of the model's pretrained knowledge.

```mermaid
graph TD
    inner_params["inner_params Configuration"]
    
    inner_params --> BERTParams["BERT Parameters"]
    inner_params --> BlenderParams["BlenderBot Parameters"]
    inner_params --> T5Params["T5 Parameters"]
    
    BERTParams --> bert_layer9["model.encoder.layer.9.*"]
    BERTParams --> bert_layer10["model.encoder.layer.10.*"]
    BERTParams --> bert_layer11["model.encoder.layer.11.*"]
    
    BlenderParams --> blend_enc6["model.encoder.layers.6.*"]
    BlenderParams --> blend_enc7["model.encoder.layers.7.*"]
    BlenderParams --> blend_dec6["model.decoder.layers.6.*"]
    BlenderParams --> blend_dec7["model.decoder.layers.7.*"]
    
    T5Params --> t5_enc22["encoder.block.22.*"]
    T5Params --> t5_enc23["encoder.block.23.*"]
    T5Params --> t5_dec22["decoder.block.22.*"]
    T5Params --> t5_dec23["decoder.block.23.*"]
```

**Parameter Targeting Strategy**
Sources: [config/model/bert-base.yaml:5-11](), [config/model/blender-small.yaml:5-13](), [config/model/t5large.yaml:5-13]()

### Parameter Selection Patterns

All configurations follow consistent patterns for parameter selection:

- **Target high-level layers**: Focus on the final 2-3 layers where abstract representations are formed
- **Include feed-forward components**: Target dense/intermediate layers rather than attention mechanisms  
- **Preserve attention**: Leave self-attention parameters unchanged to maintain model coherence
- **Symmetric editing**: For seq2seq models, target corresponding layers in both encoder and decoder

The specific parameter paths correspond directly to PyTorch module names within each model architecture, enabling precise targeting during the editing process.

Sources: [config/model/bert-base.yaml:6-11](), [config/model/blender-small.yaml:6-13](), [config/model/t5large.yaml:6-13]()

## Integration with Editing Algorithms

These model configurations integrate seamlessly with all editing algorithms in the framework. The `inner_params` specification is particularly important for algorithms like ENN and GTN that need to know which parameters to modify.

| Algorithm | Uses inner_params | Usage Pattern |
|-----------|------------------|---------------|
| SERAC/REP | No | Uses separate classifier and replacement models |
| ENN | Yes | Meta-learning updates on specified parameters |
| Fine-Tuning | Yes | Direct optimization of inner parameters |
| GTN | Yes | Gradient transformation targeting inner parameters |
| Lookup | No | Caches representations without parameter modification |

The configuration system ensures that regardless of which editing algorithm is selected, the appropriate model architecture and tokenization pipeline are correctly instantiated and made available for editing operations.

Sources: [config/model/bert-base.yaml:1-14](), [config/model/blender-small.yaml:1-16](), [config/model/t5large.yaml:1-16]()

---

# Page: Running Experiments

# Running Experiments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config/config.yaml](config/config.yaml)

</details>



This page provides practical guidance on executing experiments using the command-line interface, monitoring their progress, and understanding results. For information about the different experiment types available, see [Experiment Types](#6.1). For details on model configurations, see [Model Configurations](#6.2). For information about the configuration system itself, see [Configuration System](#2.2).

## Command-Line Interface

The SERAC framework uses a Hydra-based command-line interface that allows you to specify algorithm, experiment type, and model configurations through command-line parameters.

### Basic Command Structure

All experiments are executed using the following pattern:

```bash
python -m run +alg=ALG +experiment=EXP +model=MODEL
```

### Parameter Combinations

The framework supports specific combinations of algorithms, experiments, and models:

| Algorithm (`+alg=`) | Experiment (`+experiment=`) | Model (`+model=`) | Description |
|-------------------|---------------------------|-----------------|-------------|
| `rep` | `zsre` | `t5large` | SERAC for question answering |
| `rep` | `fnli` | `bert-base` | SERAC for fact checking |  
| `rep` | `sent` | `blender-small` | SERAC for sentiment editing |
| `gtn` | `zsre` | `t5large` | MEND for question answering |
| `enn` | Any | Any compatible | Editable Neural Networks |
| `lu` | Any | Any compatible | Lookup cache baseline |
| `ft` | Any | Any compatible | Fine-tuning baseline |

### Additional Parameters

You can override any configuration parameter using Hydra's override syntax:

```bash
python -m run +alg=rep +experiment=zsre +model=t5large lr=1e-4 seed=42 max_iters=50000
```

Common parameters include:
- `lr`: Learning rate (default: 1e-5)
- `edit_lr`: Edit-specific learning rate (default: 1e-2)  
- `seed`: Random seed (default: 0)
- `max_iters`: Maximum training iterations (default: 1000000)
- `batch_size`: Training batch size (default: 2)
- `eval_only`: Skip training and only evaluate (default: False)

Sources: [README.md:28-42](), [config/config.yaml:1-40]()

## Experiment Execution Workflow

### Execution Flow

```mermaid
graph TD
    CLI["python -m run +alg=rep +experiment=zsre +model=t5large"]
    HydraInit["Hydra Configuration Manager"]
    ConfigLoad["Load Config Files"]
    ModelInit["Initialize Model via get_model()"]
    DataInit["Initialize Dataset Classes"]
    AlgInit["Initialize EditableModel subclass"]
    Training["Training Loop"]
    Evaluation["Evaluation Phase"]
    Results["Save Results & Checkpoints"]
    
    CLI --> HydraInit
    HydraInit --> ConfigLoad
    ConfigLoad --> ModelInit
    ConfigLoad --> DataInit
    ConfigLoad --> AlgInit
    ModelInit --> Training
    DataInit --> Training
    AlgInit --> Training
    Training --> Evaluation
    Evaluation --> Results
    
    subgraph "Config Files Loaded"
        AlgConfig["alg/rep.yaml"]
        ExpConfig["experiment/zsre.yaml"] 
        ModelConfig["model/t5large.yaml"]
        BaseConfig["config.yaml"]
    end
    
    ConfigLoad --> AlgConfig
    ConfigLoad --> ExpConfig
    ConfigLoad --> ModelConfig
    ConfigLoad --> BaseConfig
```

### Runtime Components

```mermaid
graph LR
    subgraph "Core Components Instantiated"
        EditableModel["EditableModel subclass (e.g., REP)"]
        Dataset["Dataset class (e.g., Seq2SeqAugmentedKILT)"]
        BaseModel["Base model (e.g., T5ForConditionalGeneration)"]
        Optimizer["torch.optim.Adam"]
    end
    
    subgraph "Training Infrastructure"
        LossFunctions["Loss computation functions"]
        Metrics["Evaluation metrics"]
        Hooks["Gradient hooks (for GTN)"]
        BatchSampler["EditBatchSampler"]
    end
    
    subgraph "Logging & Monitoring"
        WandB["WandB logging (optional)"]
        HydraOutput["Hydra output directory"]
        Checkpoints["Model checkpoints"]
    end
    
    EditableModel --> LossFunctions
    Dataset --> BatchSampler
    BaseModel --> Optimizer
    LossFunctions --> Metrics
    Metrics --> WandB
    Metrics --> HydraOutput
    BaseModel --> Checkpoints
```

Sources: [config/config.yaml:72-77](), High-level system architecture diagrams

## Output and Logging

### Output Directory Structure

Each experiment run creates a timestamped output directory following this pattern:

```
./outputs/YYYY-MM-DD_HH-MM-SS_microseconds_uuid/
├── .hydra/
│   ├── config.yaml          # Final merged configuration
│   ├── hydra.yaml           # Hydra runtime config
│   └── overrides.yaml       # Command-line overrides
├── checkpoints/             # Model checkpoints (if save=True)
├── logs/                    # Training and evaluation logs
└── results.json             # Final evaluation metrics
```

### Logging Intervals

The framework provides configurable logging intervals:

- `log_interval`: Console logging frequency (default: 100 steps)
- `val_interval`: Validation frequency (default: 5000 steps) 
- `model_save_pt`: Checkpoint saving frequency (default: 5000 steps)

### Key Metrics Logged

During training, the following metrics are tracked:

| Metric Category | Example Metrics | Description |
|----------------|-----------------|-------------|
| Edit Success | `accuracy/edit` | Success rate on edit examples |
| Locality | `accuracy/loc` | Preservation of unrelated knowledge |
| Fluency | `perplexity/edit` | Language model fluency on edits |
| Base Performance | `accuracy/base` | Performance on original task |

Sources: [config/config.yaml:10-11,19,31-32]()

## Monitoring Progress

### Console Output

During execution, you'll see output similar to:

```
[STEP 100] loss/total_edit: 2.34, loss/edit: 1.89, loss/loc: 0.45
[STEP 200] accuracy/edit: 0.72, accuracy/loc: 0.91
[VAL 5000] loss/total_edit_val: 1.95, accuracy/edit_val: 0.78
```

### Early Stopping

The framework includes early stopping based on validation metrics:

- `early_stop_patience`: Number of steps without improvement (default: 40000)
- `early_stop_key`: Metric to monitor (default: "loss/total_edit_val")

### Memory and Performance Monitoring

For large-scale experiments, monitor:

- GPU memory usage (especially with large models like T5-large)
- Training speed (iterations per second)
- Validation performance trends

Sources: [config/config.yaml:30-31]()

## Troubleshooting Common Issues

### Configuration Errors

**Invalid parameter combinations**: Ensure experiment and model compatibility (e.g., `zsre` requires `t5large`)

**Missing data**: Download data from the Google Drive link and extract to the repository root

**CUDA out of memory**: Reduce `batch_size`, `accumulate_bs`, or enable `half` precision training

### Training Issues  

**Slow convergence**: Adjust learning rates (`lr`, `edit_lr`) or enable `train_base=False` for faster editing-only training

**Poor edit success**: Increase `cedit` weight or reduce `cloc` weight in loss combination

**Locality degradation**: Increase `cloc` weight to preserve unrelated knowledge

### Evaluation Issues

**Inconsistent results**: Set a fixed `seed` for reproducible experiments

**Evaluation hanging**: Reduce `val_steps` or `val_batch_size` for faster validation

Sources: [config/config.yaml:16-18](), [README.md:22-24]()

## Example Commands

### Basic SERAC Experiment
```bash
python -m run +alg=rep +experiment=zsre +model=t5large
```

### Quick Debugging Run
```bash
python -m run +alg=rep +experiment=fnli +model=bert-base max_iters=1000 debug=True
```

### Evaluation Only
```bash
python -m run +alg=rep +experiment=sent +model=blender-small eval_only=True archive=/path/to/checkpoint
```

### Custom Hyperparameters
```bash
python -m run +alg=ft +experiment=zsre +model=t5large lr=5e-5 cedit=0.5 batch_size=4
```

Sources: [README.md:28-42]()