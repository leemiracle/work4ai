# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a comprehensive overview of the Few-NERD system, a few-shot Named Entity Recognition framework built for research and experimentation. The system implements state-of-the-art few-shot learning algorithms for named entity recognition tasks and provides three distinct benchmark configurations for evaluation.

For detailed setup instructions, see [Getting Started](#2). For information about the data processing pipeline, see [Data Management](#3). For model implementation details, see [Models](#5).

## Purpose and Scope

Few-NERD is a large-scale, fine-grained manually annotated named entity recognition dataset and accompanying framework designed for few-shot learning research. The system contains 8 coarse-grained types, 66 fine-grained types, 188,200 sentences, 491,711 entities, and 4,601,223 tokens. The framework provides implementations of three prominent few-shot learning algorithms: Prototypical Networks, Nearest Neighbor Shot (NNShot), and Structured Shot (StructShot).

The system supports three distinct benchmark tasks:
- **SUP (Supervised)**: Traditional NER with random data splits
- **INTER**: Few-shot learning across different fine-grained types within the same coarse-grained categories
- **INTRA**: Few-shot learning across different coarse-grained types

## System Architecture

### High-Level Component Overview

```mermaid
graph TB
    subgraph "Entry Points"
        TrainDemo["train_demo.py"]
        RunSupervised["run_supervised.py"]
        DownloadScript["data/download.sh"]
    end
    
    subgraph "Core Framework"
        Framework["FewShotNERFramework"]
        WordEncoder["BERTWordEncoder"]
        Sampler["FewshotSampler"]
        DataLoader["FewShotNERDataset"]
    end
    
    subgraph "Model Implementations"
        Proto["Proto"]
        NNShot["NNShot"]
        StructShot["StructShot"]
    end
    
    subgraph "Utilities"
        Viterbi["ViterbiDecoder"]
        Metrics["EntityMetrics"]
        SupervisedUtil["SupervisedUtil"]
    end
    
    TrainDemo --> Framework
    RunSupervised --> SupervisedUtil
    DownloadScript --> DataLoader
    
    Framework --> WordEncoder
    Framework --> Sampler
    Framework --> DataLoader
    Framework --> Proto
    Framework --> NNShot
    Framework --> StructShot
    
    StructShot --> Viterbi
    Framework --> Metrics
```

Sources: [README.md:115-129](), [util/framework.py](), [util/word_encoder.py](), [util/fewshotsampler.py](), [model/proto.py](), [model/nnshot.py]()

### Training Pipeline Architecture

```mermaid
flowchart TD
    subgraph "Data Acquisition"
        CloudStorage["cloud.tsinghua.edu.cn"]
        DownloadScript["data/download.sh"]
        LocalData["Local Data Files"]
    end
    
    subgraph "Data Processing"
        FewShotNERDataset["FewShotNERDataset"]
        FewshotSampler["FewshotSampler"]
        Episodes["N-way K-shot Episodes"]
        CollateFn["collate_fn"]
    end
    
    subgraph "Training Framework"
        FewShotNERFramework["FewShotNERFramework"]
        BERTWordEncoder["BERTWordEncoder"]
        ModelSelection["Model Selection"]
    end
    
    subgraph "Model Implementations"
        ProtoModel["Proto"]
        NNShotModel["NNShot"]
        StructShotModel["StructShot"]
        ViterbiDecoder["ViterbiDecoder"]
    end
    
    CloudStorage --> DownloadScript
    DownloadScript --> LocalData
    LocalData --> FewShotNERDataset
    FewShotNERDataset --> FewshotSampler
    FewshotSampler --> Episodes
    Episodes --> CollateFn
    CollateFn --> FewShotNERFramework
    
    FewShotNERFramework --> BERTWordEncoder
    FewShotNERFramework --> ModelSelection
    ModelSelection --> ProtoModel
    ModelSelection --> NNShotModel
    ModelSelection --> StructShotModel
    StructShotModel --> ViterbiDecoder
```

Sources: [README.md:74-85](), [util/data_loader.py](), [util/framework.py](), [util/word_encoder.py](), [util/fewshotsampler.py](), [util/viterbi.py]()

## Key Components

### Framework Core

The `FewShotNERFramework` class serves as the central orchestrator for training and evaluation across all model types. It handles episode generation, batch processing, model training loops, and evaluation metrics computation. The framework supports both few-shot and supervised learning paradigms.

### Word Encoding

The `BERTWordEncoder` provides contextualized word embeddings using BERT (`bert-base-uncased`). All models in the system rely on this shared encoder for consistent feature representation across different algorithms.

### Few-Shot Episode Sampling

The `FewshotSampler` implements the N-way K-shot episode generation mechanism, supporting both K~2K shot sampling (where support and query sets can have different shot counts) and traditional K-shot sampling. Episodes can be generated dynamically during training or loaded from pre-sampled episode data.

### Model Implementations

The system provides three distinct model implementations:

| Model | Description | Key Features |
|-------|-------------|--------------|
| `Proto` | Prototypical Networks | Class prototype computation, distance-based classification |
| `NNShot` | Nearest Neighbor Shot | Instance-based classification, similarity metrics |
| `StructShot` | Structured Shot | NNShot + Viterbi decoding for sequence structure |

## Benchmark Tasks

### SUP (Supervised)

Traditional supervised NER training using random data splits across all entity types. This benchmark serves as a baseline for comparison with few-shot approaches and uses standard cross-entropy loss with full label supervision.

### INTER (Inter-Type Few-Shot)

Few-shot learning across different fine-grained types within the same coarse-grained categories. For example, training on `Person-Actor` and `Person-Director` while testing on `Person-Musician`. This task evaluates the model's ability to generalize within semantic categories.

### INTRA (Intra-Type Few-Shot)

Few-shot learning across different coarse-grained types entirely. For example, training on `Person` and `Location` types while testing on `Organization` types. This represents the most challenging few-shot scenario, requiring cross-domain generalization.

## Data Schema

Few-NERD uses a hierarchical entity type schema with 8 coarse-grained types and 66 fine-grained types. The annotation follows context-dependent labeling principles where entities are labeled according to their contextual meaning rather than their most common interpretation.

### Entity Type Hierarchy

The schema includes coarse types such as `Person`, `Location`, `Organization`, `Miscellaneous`, etc., with each containing multiple fine-grained subtypes. For example, `Person` includes subtypes like `Person-Actor`, `Person-Director`, `Person-Musician`, etc.

### Data Format

Training data follows standard NER format with `token\tlabel` pairs, using BIO tagging scheme. Labels combine coarse and fine-grained types (e.g., `B-Person-Actor`, `I-Person-Actor`).

Sources: [README.md:44-55](), [README.md:87-111](), [data/labels.txt]()

## Training Modes

The system supports multiple training configurations through the main entry point `train_demo.py`:

- **Few-shot training**: Episodic training with N-way K-shot episodes
- **Supervised training**: Traditional supervised learning via `run_supervised.py`
- **Evaluation-only**: Testing pre-trained models using `--only_test` flag

Training parameters include episode configuration (N-way, K-shot, Q-query), batch size, learning rate, and model-specific hyperparameters such as the tau parameter for StructShot's transition probability renormalization.

Sources: [README.md:153-224](), [train_demo.py](), [run_supervised.py]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/download.sh](data/download.sh)
- [requirements.txt](requirements.txt)

</details>



This page provides the essential steps for setting up and running the Few-NERD system for few-shot Named Entity Recognition. It covers dependency installation, data acquisition, and basic usage patterns to get you started with training and evaluation.

For detailed information about specific model implementations, see [Models](#5). For comprehensive training configurations and evaluation metrics, see [Training and Evaluation](#6).

## System Requirements and Dependencies

The Few-NERD system requires specific versions of machine learning and natural language processing libraries. The complete dependency specification is defined in the requirements file.

### Core Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `torch` | 1.7.1 | Deep learning framework |
| `transformers` | 4.0.1 | BERT models and tokenizers |
| `nltk` | ≥3.6.4 | Text processing utilities |
| `numpy` | 1.22.0 | Numerical computations |
| `apex` | 0.9.10dev | Mixed precision training |
| `scikit_learn` | 0.24.1 | Machine learning utilities |
| `seqeval` | latest | Sequence evaluation metrics |

### Installation

Install all dependencies using the provided requirements file:

```bash
pip install -r requirements.txt
```

**Dependency Architecture Overview**

```mermaid
graph TB
    subgraph "ML Framework Stack"
        TORCH["torch==1.7.1<br/>Deep Learning Framework"]
        TRANS["transformers==4.0.1<br/>BERT Models & Tokenizers"]
        APEX["apex==0.9.10dev<br/>Mixed Precision Training"]
    end
    
    subgraph "Data Processing Stack"
        NLTK["nltk>=3.6.4<br/>Text Processing"]
        NUMPY["numpy==1.22.0<br/>Numerical Operations"]
        SKLEARN["scikit_learn==0.24.1<br/>ML Utilities"]
    end
    
    subgraph "Evaluation Stack"
        SEQEVAL["seqeval<br/>Sequence Evaluation"]
    end
    
    subgraph "Few-NERD Components"
        ENCODER["BERTWordEncoder<br/>util/word_encoder.py"]
        FRAMEWORK["FewShotNERFramework<br/>util/framework.py"]
        MODELS["Model Implementations<br/>model/*.py"]
        METRICS["Entity Metrics<br/>util/metric.py"]
    end
    
    TORCH --> FRAMEWORK
    TRANS --> ENCODER
    APEX --> FRAMEWORK
    NLTK --> ENCODER
    NUMPY --> FRAMEWORK
    SKLEARN --> METRICS
    SEQEVAL --> METRICS
    
    ENCODER --> MODELS
    FRAMEWORK --> MODELS
```

Sources: [requirements.txt:1-8]()

## Data Acquisition

The Few-NERD system uses four distinct datasets corresponding to different few-shot learning scenarios. All datasets are hosted on Tsinghua Cloud and can be downloaded using the provided shell script.

### Dataset Types

| Dataset | Purpose | Download Command |
|---------|---------|------------------|
| `supervised` | Traditional NER training | `bash data/download.sh supervised` |
| `inter` | Cross fine-grained types within coarse types | `bash data/download.sh inter` |
| `intra` | Cross coarse types | `bash data/download.sh intra` |
| `episode-data` | Pre-sampled few-shot episodes | `bash data/download.sh episode-data` |

### Download Process

The download script automatically handles the complete acquisition pipeline:

**Data Download Pipeline**

```mermaid
flowchart TD
    subgraph "Download Script Flow"
        START["bash data/download.sh"]
        CHECK_ARGS["Check Arguments"]
        ALL_MODE["No args: Download all datasets"]
        SINGLE_MODE["Single arg: Download specific dataset"]
    end
    
    subgraph "Download Operations"
        WGET["wget -O dataset.zip<br/>cloud.tsinghua.edu.cn"]
        UNZIP["unzip -o -d data/<br/>Extract to data directory"]
        CLEANUP["rm -rf dataset.zip<br/>Remove archive"]
    end
    
    subgraph "Dataset URLs"
        SUP_URL["supervised.zip<br/>c1f71c011d6b461786bc"]
        INTER_URL["inter.zip<br/>3d84d34dc5d845a2bed2"]
        INTRA_URL["intra.zip<br/>a176a4870f0a4f8ba0db"]
        EPISODE_URL["episode-data.zip<br/>56fb277d3fd2437a8ee3"]
    end
    
    START --> CHECK_ARGS
    CHECK_ARGS --> ALL_MODE
    CHECK_ARGS --> SINGLE_MODE
    
    ALL_MODE --> WGET
    SINGLE_MODE --> WGET
    
    WGET --> UNZIP
    UNZIP --> CLEANUP
    
    WGET --> SUP_URL
    WGET --> INTER_URL
    WGET --> INTRA_URL
    WGET --> EPISODE_URL
```

### Complete Data Download

To download all datasets at once:

```bash
bash data/download.sh
```

This executes the default behavior that downloads all four dataset types sequentially [data/download.sh:2-6]().

### Individual Dataset Download

To download a specific dataset:

```bash
# Download supervised learning data
bash data/download.sh supervised

# Download inter-type few-shot data  
bash data/download.sh inter

# Download intra-type few-shot data
bash data/download.sh intra

# Download pre-sampled episodes
bash data/download.sh episode-data
```

Each download operation follows the same pattern: `wget` retrieval, `unzip` extraction, and cleanup [data/download.sh:7-23]().

Sources: [data/download.sh:1-25]()

## Basic Usage Patterns

After installing dependencies and downloading data, you can begin training and evaluating few-shot NER models. The system provides multiple entry points for different training scenarios.

### Training Entry Points

**System Entry Point Architecture**

```mermaid
graph TB
    subgraph "Entry Points"
        MAIN["train_demo.py<br/>Main Training Script"]
        SUP["run_supervised.py<br/>Supervised Training"]
        SHELL["run_supervised.sh<br/>Shell Wrapper"]
    end
    
    subgraph "Core Components"
        FRAMEWORK["FewShotNERFramework<br/>util/framework.py"]
        LOADER["FewShotNERDataset<br/>util/data_loader.py"]
        SAMPLER["FewshotSampler<br/>util/fewshotsampler.py"]
    end
    
    subgraph "Model Selection"
        PROTO["Proto Model<br/>model/proto.py"]
        NNSHOT["NNShot Model<br/>model/nnshot.py"]
        STRUCTSHOT["StructShot Model<br/>model/structshot.py"]
    end
    
    subgraph "Data Sources"
        SUPERVISED["data/supervised/<br/>Traditional NER"]
        INTER["data/inter/<br/>Cross Fine-grained"]
        INTRA["data/intra/<br/>Cross Coarse"]
        EPISODES["data/episode-data/<br/>Pre-sampled Episodes"]
    end
    
    MAIN --> FRAMEWORK
    SUP --> FRAMEWORK
    SHELL --> SUP
    
    FRAMEWORK --> LOADER
    FRAMEWORK --> SAMPLER
    FRAMEWORK --> PROTO
    FRAMEWORK --> NNSHOT
    FRAMEWORK --> STRUCTSHOT
    
    LOADER --> SUPERVISED
    LOADER --> INTER
    LOADER --> INTRA
    LOADER --> EPISODES
```

### Basic Training Commands

The primary training script `train_demo.py` serves as the main entry point for few-shot learning experiments:

```bash
# Basic few-shot training
python train_demo.py --mode inter --model proto --N 5 --K 1

# Supervised training alternative
python run_supervised.py --mode supervised --model proto
```

### Quick Start Workflow

1. **Install dependencies**: `pip install -r requirements.txt`
2. **Download data**: `bash data/download.sh`
3. **Run basic training**: `python train_demo.py --mode inter --model proto --N 5 --K 1`
4. **Check results**: Training progress and evaluation metrics will be displayed

### Next Steps

Once you have completed the basic setup:

- For detailed data processing information, see [Data Management](#3)
- For model selection and configuration, see [Models](#5)  
- For comprehensive training options, see [Training and Evaluation](#6)
- For framework architecture details, see [Core Framework](#4)

Sources: [data/download.sh:1-25](), [requirements.txt:1-8]()

---

# Page: Dependencies and Installation

# Dependencies and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)

</details>



This document details the required Python packages and their specific versions needed to run the Few-NERD few-shot Named Entity Recognition system. It explains the machine learning and natural language processing stack that powers the framework components.

For information about data acquisition after installation, see [Data Acquisition](#2.2). For details about the training scripts that use these dependencies, see [Few-shot Training](#6.1).

## Installation

The system requires Python 3.7+ and can be installed using the provided requirements file:

```bash
pip install -r requirements.txt
```

All dependencies are specified with exact or minimum versions to ensure reproducible results across different environments.

## Core Dependencies

The Few-NERD system builds on several key libraries that form the foundation of its machine learning pipeline:

| Package | Version | Purpose |
|---------|---------|---------|
| `torch` | 1.7.1 | Deep learning framework for model implementations |
| `transformers` | 4.0.1 | BERT models and tokenizers via Hugging Face |
| `nltk` | ≥3.6.4 | Text processing utilities |
| `numpy` | 1.22.0 | Numerical computation foundation |
| `apex` | 0.9.10dev | Mixed precision training optimization |
| `scikit_learn` | 0.24.1 | Machine learning utilities and metrics |
| `seqeval` | latest | Sequence evaluation metrics |

Sources: [requirements.txt:1-8]()

## Dependency Architecture

The following diagram shows how the core dependencies map to specific framework components:

```mermaid
graph TB
    subgraph "Python Dependencies"
        TORCH["torch==1.7.1"]
        TRANSFORMERS["transformers==4.0.1"]
        NLTK["nltk>=3.6.4"]
        NUMPY["numpy==1.22.0"]
        APEX["apex==0.9.10dev"]
        SKLEARN["scikit_learn==0.24.1"]
        SEQEVAL["seqeval"]
    end
    
    subgraph "Framework Components"
        FRAMEWORK["FewShotNERFramework"]
        ENCODER["BERTWordEncoder"]
        PROTO["Proto"]
        NNSHOT["NNShot"]
        STRUCTSHOT["StructShot"]
        VITERBI["ViterbiDecoder"]
        METRICS["Entity Metrics"]
        SAMPLER["FewshotSampler"]
    end
    
    TORCH --> FRAMEWORK
    TORCH --> PROTO
    TORCH --> NNSHOT
    TORCH --> STRUCTSHOT
    
    TRANSFORMERS --> ENCODER
    
    NLTK --> ENCODER
    NLTK --> SAMPLER
    
    NUMPY --> FRAMEWORK
    NUMPY --> VITERBI
    NUMPY --> METRICS
    
    APEX --> FRAMEWORK
    
    SKLEARN --> METRICS
    
    SEQEVAL --> METRICS
```

Sources: [requirements.txt:1-8]()

## ML/NLP Stack Components

### Deep Learning Foundation
- **PyTorch 1.7.1**: Powers the `FewShotNERModel` base class and all model implementations including `Proto`, `NNShot`, and `StructShot`
- **Apex 0.9.10dev**: Enables mixed precision training in the `FewShotNERFramework` for memory efficiency during episode-based training

### Natural Language Processing
- **Transformers 4.0.1**: Provides the `BERTWordEncoder` with pretrained BERT models and tokenizers for contextual word embeddings
- **NLTK 3.6.4+**: Supports text preprocessing utilities used throughout the data loading pipeline

### Numerical Computing and Evaluation
- **NumPy 1.22.0**: Underlies tensor operations in the `ViterbiDecoder` and distance computations in prototype-based models
- **Scikit-learn 0.24.1**: Provides machine learning utilities for the evaluation framework
- **seqeval**: Implements sequence-level evaluation metrics for entity recognition tasks

Sources: [requirements.txt:1-8]()

## Installation Architecture Flow

```mermaid
flowchart TD
    subgraph "Installation Process"
        REQ["requirements.txt"]
        PIP["pip install -r requirements.txt"]
        VERIFY["Import Verification"]
    end
    
    subgraph "Dependency Resolution"
        TORCH_DEP["torch==1.7.1<br/>Core ML Framework"]
        TRANS_DEP["transformers==4.0.1<br/>BERT Integration"]
        APEX_DEP["apex==0.9.10dev<br/>Mixed Precision"]
        UTILS_DEP["nltk + numpy + sklearn<br/>Utilities"]
    end
    
    subgraph "Framework Ready"
        TRAIN["train_demo.py<br/>Ready to Execute"]
        MODELS["model/*.py<br/>Models Available"]
        UTILS["util/*.py<br/>Utils Available"]
    end
    
    REQ --> PIP
    PIP --> TORCH_DEP
    PIP --> TRANS_DEP
    PIP --> APEX_DEP
    PIP --> UTILS_DEP
    
    TORCH_DEP --> VERIFY
    TRANS_DEP --> VERIFY
    APEX_DEP --> VERIFY
    UTILS_DEP --> VERIFY
    
    VERIFY --> TRAIN
    VERIFY --> MODELS
    VERIFY --> UTILS
```

Sources: [requirements.txt:1-8]()

## Version Compatibility Notes

### Critical Version Constraints
- **PyTorch 1.7.1** is specifically required for compatibility with the Apex mixed precision training implementation
- **Transformers 4.0.1** ensures compatibility with the BERT model loading in `BERTWordEncoder`
- **Apex 0.9.10dev** is a development version that provides necessary mixed precision features

### Flexible Dependencies
- **NLTK 3.6.4+** allows for newer versions that maintain API compatibility
- **seqeval** uses the latest available version for up-to-date evaluation metrics

The exact version specifications ensure that the `FewShotNERFramework` training loops and model implementations behave consistently across different environments and hardware configurations.

Sources: [requirements.txt:1-8]()

---

# Page: Data Acquisition

# Data Acquisition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/download.sh](data/download.sh)
- [data/labels.txt](data/labels.txt)

</details>



The data acquisition system provides automated download and preparation of Few-NERD datasets required for few-shot Named Entity Recognition tasks. This page covers the download mechanisms, dataset types, and data organization structure. For information about data processing and loading after acquisition, see [Data Loading and Processing](#3.1).

## Dataset Types and Structure

The Few-NERD system supports four distinct dataset configurations, each serving different experimental scenarios:

| Dataset Type | Purpose | Training Mode | Entity Distribution |
|--------------|---------|---------------|-------------------|
| `supervised` | Traditional NER | Supervised learning | Random split across all entities |
| `inter` | Cross fine-grained types | Few-shot learning | Within same coarse-grained categories |
| `intra` | Cross coarse-grained types | Few-shot learning | Between different coarse-grained categories |
| `episode-data` | Pre-sampled episodes | Few-shot learning | N-way K-shot episode format |

The system defines 67 hierarchical entity types organized into 8 coarse-grained categories (`art`, `building`, `event`, `location`, `organization`, `other`, `person`, `product`), with each containing multiple fine-grained subtypes.

```mermaid
graph TB
    subgraph "Entity_Hierarchy"
        ART["art"]
        BUILDING["building"]
        EVENT["event"]
        LOCATION["location"]
        ORGANIZATION["organization"]
        OTHER["other"]
        PERSON["person"]
        PRODUCT["product"]
    end
    
    subgraph "Fine_Grained_Examples"
        ART_FILM["art-film"]
        ART_MUSIC["art-music"]
        BUILDING_AIRPORT["building-airport"]
        BUILDING_HOSPITAL["building-hospital"]
        PERSON_ACTOR["person-actor"]
        PERSON_ATHLETE["person-athlete"]
    end
    
    subgraph "Dataset_Splits"
        SUPERVISED["supervised"]
        INTER["inter"]
        INTRA["intra"]
        EPISODE["episode-data"]
    end
    
    ART --> ART_FILM
    ART --> ART_MUSIC
    BUILDING --> BUILDING_AIRPORT
    BUILDING --> BUILDING_HOSPITAL
    PERSON --> PERSON_ACTOR
    PERSON --> PERSON_ATHLETE
    
    ART_FILM --> SUPERVISED
    ART_FILM --> INTER
    ART_FILM --> INTRA
    ART_FILM --> EPISODE
```

**Sources:** [data/labels.txt:1-67]()

## Download Process

The download system is implemented through the `download.sh` script which handles automated retrieval of datasets from the remote storage server.

```mermaid
flowchart TD
    subgraph "Download_Script_Flow"
        START["bash download.sh"]
        CHECK_ARGS["Check arguments"]
        NO_ARGS["No arguments provided"]
        DOWNLOAD_ALL["Download all datasets"]
        SPECIFIC_ARG["Specific dataset argument"]
        DOWNLOAD_SPECIFIC["Download specific dataset"]
    end
    
    subgraph "Download_Operations"
        WGET["wget -O dataset.zip"]
        UNZIP["unzip -o -d data/"]
        CLEANUP["rm -rf dataset.zip"]
    end
    
    subgraph "Remote_Storage"
        CLOUD_SERVER["cloud.tsinghua.edu.cn"]
        SUPERVISED_ZIP["supervised.zip"]
        INTER_ZIP["inter.zip"]
        INTRA_ZIP["intra.zip"]
        EPISODE_ZIP["episode-data.zip"]
    end
    
    START --> CHECK_ARGS
    CHECK_ARGS --> NO_ARGS
    CHECK_ARGS --> SPECIFIC_ARG
    NO_ARGS --> DOWNLOAD_ALL
    SPECIFIC_ARG --> DOWNLOAD_SPECIFIC
    
    DOWNLOAD_ALL --> WGET
    DOWNLOAD_SPECIFIC --> WGET
    WGET --> UNZIP
    UNZIP --> CLEANUP
    
    CLOUD_SERVER --> SUPERVISED_ZIP
    CLOUD_SERVER --> INTER_ZIP
    CLOUD_SERVER --> INTRA_ZIP
    CLOUD_SERVER --> EPISODE_ZIP
    
    WGET --> CLOUD_SERVER
```

### Basic Usage

To download all datasets:
```bash
bash data/download.sh
```

To download a specific dataset:
```bash
bash data/download.sh supervised
bash data/download.sh inter
bash data/download.sh intra
bash data/download.sh episode-data
```

### Download URLs and File Mappings

The script maps each dataset type to specific download URLs:

| Dataset Type | Download URL | Local Directory |
|--------------|-------------|-----------------|
| `supervised` | `https://cloud.tsinghua.edu.cn/f/c1f71c011d6b461786bc/?dl=1` | `data/supervised/` |
| `inter` | `https://cloud.tsinghua.edu.cn/f/3d84d34dc5d845a2bed2/?dl=1` | `data/inter/` |
| `intra` | `https://cloud.tsinghua.edu.cn/f/a176a4870f0a4f8ba0db/?dl=1` | `data/intra/` |
| `episode-data` | `https://cloud.tsinghua.edu.cn/f/56fb277d3fd2437a8ee3/?dl=1` | `data/episode-data/` |

**Sources:** [data/download.sh:1-25]()

## Data Organization Structure

After successful download, the datasets are organized in the following directory structure:

```mermaid
graph TB
    subgraph "Data_Directory_Structure"
        DATA_ROOT["data/"]
        LABELS["labels.txt"]
        DOWNLOAD_SCRIPT["download.sh"]
        
        SUPERVISED_DIR["supervised/"]
        INTER_DIR["inter/"]
        INTRA_DIR["intra/"]
        EPISODE_DIR["episode-data/"]
        
        TRAIN_FILES["train.txt"]
        DEV_FILES["dev.txt"]
        TEST_FILES["test.txt"]
        
        EPISODE_FILES["train_5_1.jsonl<br/>train_5_5.jsonl<br/>train_10_1.jsonl<br/>train_10_5.jsonl"]
    end
    
    DATA_ROOT --> LABELS
    DATA_ROOT --> DOWNLOAD_SCRIPT
    DATA_ROOT --> SUPERVISED_DIR
    DATA_ROOT --> INTER_DIR
    DATA_ROOT --> INTRA_DIR
    DATA_ROOT --> EPISODE_DIR
    
    SUPERVISED_DIR --> TRAIN_FILES
    SUPERVISED_DIR --> DEV_FILES
    SUPERVISED_DIR --> TEST_FILES
    
    INTER_DIR --> TRAIN_FILES
    INTER_DIR --> DEV_FILES
    INTER_DIR --> TEST_FILES
    
    INTRA_DIR --> TRAIN_FILES
    INTRA_DIR --> DEV_FILES
    INTRA_DIR --> TEST_FILES
    
    EPISODE_DIR --> EPISODE_FILES
```

### File Formats

Each dataset directory contains standard NER format files:
- `train.txt`: Training data in BIO tagging format
- `dev.txt`: Development/validation data
- `test.txt`: Test data

The `episode-data` directory contains pre-sampled episodes in JSON Lines format:
- `train_N_K.jsonl`: N-way K-shot training episodes
- `dev_N_K.jsonl`: N-way K-shot development episodes
- `test_N_K.jsonl`: N-way K-shot test episodes

**Sources:** [data/download.sh:1-25]()

## Download Script Implementation

The download script uses a conditional branching approach to handle different dataset types:

```mermaid
flowchart TD
    subgraph "Script_Logic"
        ENTRY["download.sh execution"]
        ARG_CHECK["if [ $# == 0 ]"]
        RECURSIVE_CALLS["Recursive calls for all datasets"]
        ELIF_SUPERVISED["elif [ $1 == 'supervised' ]"]
        ELIF_INTER["elif [ $1 == 'inter' ]"]
        ELIF_INTRA["elif [ $1 == 'intra' ]"]
        ELIF_EPISODE["elif [ $1 == 'episode-data' ]"]
        
        WGET_SUPERVISED["wget supervised.zip"]
        WGET_INTER["wget inter.zip"]
        WGET_INTRA["wget intra.zip"]
        WGET_EPISODE["wget episode-data.zip"]
        
        UNZIP_CLEAN["unzip and cleanup"]
    end
    
    ENTRY --> ARG_CHECK
    ARG_CHECK --> RECURSIVE_CALLS
    ARG_CHECK --> ELIF_SUPERVISED
    ARG_CHECK --> ELIF_INTER
    ARG_CHECK --> ELIF_INTRA
    ARG_CHECK --> ELIF_EPISODE
    
    ELIF_SUPERVISED --> WGET_SUPERVISED
    ELIF_INTER --> WGET_INTER
    ELIF_INTRA --> WGET_INTRA
    ELIF_EPISODE --> WGET_EPISODE
    
    WGET_SUPERVISED --> UNZIP_CLEAN
    WGET_INTER --> UNZIP_CLEAN
    WGET_INTRA --> UNZIP_CLEAN
    WGET_EPISODE --> UNZIP_CLEAN
    
    RECURSIVE_CALLS --> ELIF_SUPERVISED
```

The script performs these operations for each dataset:
1. Downloads compressed file using `wget -O`
2. Extracts to data directory using `unzip -o -d`
3. Removes temporary zip file using `rm -rf`

**Sources:** [data/download.sh:2-23]()

## Requirements and Dependencies

The download script requires:
- `wget` command-line tool for HTTP downloads
- `unzip` utility for archive extraction
- Internet connectivity to access `cloud.tsinghua.edu.cn`
- Sufficient disk space (datasets are several hundred MB each)

The `labels.txt` file serves as the entity type reference for all datasets and is used by the data loading components to map entity strings to internal representations.

**Sources:** [data/download.sh:8-22](), [data/labels.txt:1-67]()

---

# Page: Data Management

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [util/data_loader.py](util/data_loader.py)
- [util/fewshotsampler.py](util/fewshotsampler.py)

</details>



This document covers the data processing pipeline in the Few-NERD system, from raw text files to model-ready batches for few-shot Named Entity Recognition training. The system handles both pre-sampled episodes (structured JSON files) and dynamic episode generation for N-way K-shot learning scenarios.

For detailed information about specific aspects of data management, see [Data Loading and Processing](#3.1) and [Few-shot Episode Sampling](#3.2).

## Overview

The data management system processes Named Entity Recognition data through a multi-stage pipeline that transforms raw text files into episode-based training batches. The system supports two primary modes:

1. **Pre-sampled Episodes**: Loading structured episodes from JSON files containing support and query sets
2. **Dynamic Sampling**: Real-time generation of N-way K-shot episodes from raw training data

The pipeline handles tokenization, label alignment, sequence truncation, and batch collation to prepare data for BERT-based models.

## Data Processing Pipeline

The following diagram illustrates the complete data processing flow from raw files to model-ready batches:

```mermaid
flowchart TD
    subgraph "Raw Data Sources"
        RAW_FILES["Raw Text Files<br/>word\ttag format"]
        JSON_FILES["Pre-sampled Episodes<br/>JSON format"]
    end
    
    subgraph "Data Parsing & Sample Creation"
        SAMPLE_CLASS["Sample Class<br/>word/tag parsing"]
        EPISODE_LOADER["Episode Loader<br/>JSON parsing"]
    end
    
    subgraph "Dataset Classes"
        RANDOM_DATASET["FewShotNERDatasetWithRandomSampling<br/>Dynamic episode generation"]
        PRESAMPLED_DATASET["FewShotNERDataset<br/>Pre-sampled episodes"]
    end
    
    subgraph "Episode Generation"
        FEWSHOT_SAMPLER["FewshotSampler<br/>N-way K-shot sampling"]
        TARGET_CLASSES["Target Classes<br/>Random selection"]
        SUPPORT_QUERY["Support/Query Sets<br/>Episode structure"]
    end
    
    subgraph "Tokenization & Processing"
        TOKENIZER["BERT Tokenizer<br/>Word piece tokenization"]
        LABEL_ALIGNMENT["Label Alignment<br/>Token-level labels"]
        SEQUENCE_CHUNKING["Sequence Chunking<br/>Max length handling"]
    end
    
    subgraph "Batch Preparation"
        COLLATE_FN["collate_fn<br/>Batch collation"]
        TENSOR_CONVERSION["Tensor Conversion<br/>PyTorch tensors"]
        FINAL_BATCH["Final Batch<br/>Support/Query structure"]
    end
    
    RAW_FILES --> SAMPLE_CLASS
    JSON_FILES --> EPISODE_LOADER
    
    SAMPLE_CLASS --> RANDOM_DATASET
    EPISODE_LOADER --> PRESAMPLED_DATASET
    
    RANDOM_DATASET --> FEWSHOT_SAMPLER
    FEWSHOT_SAMPLER --> TARGET_CLASSES
    TARGET_CLASSES --> SUPPORT_QUERY
    
    RANDOM_DATASET --> TOKENIZER
    PRESAMPLED_DATASET --> TOKENIZER
    SUPPORT_QUERY --> TOKENIZER
    
    TOKENIZER --> LABEL_ALIGNMENT
    LABEL_ALIGNMENT --> SEQUENCE_CHUNKING
    SEQUENCE_CHUNKING --> COLLATE_FN
    COLLATE_FN --> TENSOR_CONVERSION
    TENSOR_CONVERSION --> FINAL_BATCH
```

Sources: [util/data_loader.py:1-325](), [util/fewshotsampler.py:1-124]()

## Core Components

### Sample Representation

The `Sample` class serves as the fundamental unit for representing individual training instances:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `Sample` | Encapsulates word-tag pairs from raw text | [util/data_loader.py:15-61]() |
| `FewshotSampleBase` | Abstract base class for sample types | [util/fewshotsampler.py:2-16]() |

The `Sample` class provides key functionality:
- Parsing tab-separated word-tag pairs
- Normalizing tags by removing BIO prefixes
- Counting entity occurrences per class
- Validating samples against target class sets

### Dataset Classes

Two primary dataset classes handle different data loading scenarios:

```mermaid
classDiagram
    class FewShotNERDatasetWithRandomSampling {
        -samples: List[Sample]
        -classes: List[str]
        -sampler: FewshotSampler
        -tokenizer: BertTokenizer
        +__init__(filepath, tokenizer, N, K, Q, max_length)
        +__getitem__(index) support_set, query_set
        +__len__() 100000
    }
    
    class FewShotNERDataset {
        -samples: List[dict]
        -tokenizer: BertTokenizer
        +__init__(filepath, tokenizer, max_length)
        +__getitem__(index) support_set, query_set
        +__len__() len(samples)
    }
    
    class Sample {
        -words: List[str]
        -tags: List[str]
        -normalized_tags: List[str]
        -class_count: Dict[str, int]
        +get_class_count() Dict[str, int]
        +get_tag_class() List[str]
        +valid(target_classes) bool
    }
    
    class FewshotSampler {
        -N: int
        -K: int
        -Q: int
        -samples: List[Sample]
        -classes: List[str]
        +__next__() target_classes, support_idx, query_idx
    }
    
    FewShotNERDatasetWithRandomSampling --> Sample
    FewShotNERDatasetWithRandomSampling --> FewshotSampler
    FewshotSampler --> Sample
    FewShotNERDataset --> "JSON Episodes"
```

Sources: [util/data_loader.py:63-217](), [util/data_loader.py:218-291](), [util/fewshotsampler.py:18-124]()

### Episode Generation

The `FewshotSampler` implements the core N-way K-shot episode generation logic:

| Parameter | Description | Purpose |
|-----------|-------------|---------|
| `N` | Number of entity classes per episode | Controls episode diversity |
| `K` | Support examples per class | Defines few-shot constraint |
| `Q` | Query examples per class | Sets evaluation instances |

The sampling process follows these steps:
1. Random selection of N target classes from available classes
2. Greedy search for K support examples per class
3. Greedy search for Q query examples per class (disjoint from support)
4. Validation of sample compatibility with target classes

### Tokenization and Batch Processing

The system handles BERT tokenization with careful label alignment:

```mermaid
sequenceDiagram
    participant Sample as "Sample Instance"
    participant Tokenizer as "BERT Tokenizer"
    participant Aligner as "Label Aligner"
    participant Chunker as "Sequence Chunker"
    participant Collator as "Batch Collator"
    
    Sample->>Tokenizer: words = ["John", "works", "at", "Microsoft"]
    Tokenizer->>Aligner: tokens = ["John", "works", "at", "Micro", "##soft"]
    Aligner->>Aligner: Align labels to subword tokens
    Note over Aligner: First subword gets real label<br/>Subsequent subwords get ignore_label_id
    Aligner->>Chunker: tokens + aligned labels
    Chunker->>Chunker: Split sequences > max_length-2
    Chunker->>Collator: Add [CLS] and [SEP] tokens
    Collator->>Collator: Create attention masks
    Collator->>Collator: Convert to tensors
```

Sources: [util/data_loader.py:118-172](), [util/data_loader.py:242-252]()

## Data Loading Interface

The `get_loader` function provides a unified interface for creating PyTorch DataLoaders:

```python
def get_loader(filepath, tokenizer, N, K, Q, batch_size, max_length, 
               num_workers=8, collate_fn=collate_fn, ignore_index=-1, 
               use_sampled_data=True)
```

The function automatically selects the appropriate dataset class based on the `use_sampled_data` parameter:
- `True`: Uses `FewShotNERDataset` for pre-sampled episodes
- `False`: Uses `FewShotNERDatasetWithRandomSampling` for dynamic sampling

## Batch Structure

The final batch structure contains both support and query sets with the following components:

| Field | Type | Description |
|-------|------|-------------|
| `word` | `torch.Tensor` | Tokenized word indices |
| `mask` | `torch.Tensor` | BERT attention masks |
| `text_mask` | `torch.Tensor` | Masks for real text tokens |
| `label` | `List[torch.Tensor]` | NER labels per sequence |
| `sentence_num` | `List[int]` | Number of sentences per batch |
| `label2tag` | `List[Dict]` | Label-to-tag mapping (query only) |

Sources: [util/data_loader.py:294-311](), [util/data_loader.py:313-325]()

---

# Page: Data Loading and Processing

# Data Loading and Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [util/data_loader.py](util/data_loader.py)

</details>



This document covers the data loading and processing pipeline that transforms raw text files into model-ready batches for few-shot Named Entity Recognition training. The system handles both pre-sampled episodes and dynamic episode generation, with BERT-based tokenization and appropriate tensor formatting.

For information about episode sampling strategies, see [Few-shot Episode Sampling](#3.2). For details about the training framework that consumes these processed batches, see [Framework Architecture](#4.1).

## Data Flow Architecture

The data loading pipeline transforms raw text data through several processing stages before delivering batches to the training framework:

```mermaid
flowchart TD
    RawFiles["Raw Data Files<br/>(.txt or .jsonl)"] --> SampleClass["Sample Class<br/>words + tags parsing"]
    SampleClass --> DatasetChoice{"Dataset Type"}
    
    DatasetChoice -->|"Pre-sampled Episodes"| FewShotNERDataset["FewShotNERDataset<br/>JSON episodes"]
    DatasetChoice -->|"Dynamic Sampling"| FewShotNERDatasetWithRandomSampling["FewShotNERDatasetWithRandomSampling<br/>On-the-fly episodes"]
    
    FewShotNERDataset --> TokenizeProcess["__get_token_label_list__<br/>BERT tokenization"]
    FewShotNERDatasetWithRandomSampling --> TokenizeProcess
    
    TokenizeProcess --> RawProcess["__getraw__<br/>Add [CLS]/[SEP], padding"]
    RawProcess --> PopulateProcess["__populate__<br/>Convert to tensors"]
    PopulateProcess --> CollateFunction["collate_fn<br/>Batch creation"]
    CollateFunction --> DataLoader["PyTorch DataLoader<br/>Ready for training"]
```

**Sources:** [util/data_loader.py:1-325]()

## Data Formats and Loading

The system supports two primary data input formats:

### Raw Text Format
Used by `FewShotNERDatasetWithRandomSampling` for dynamic episode generation. Each line contains a word and its BIO tag separated by a tab, with empty lines separating sentences:

```
word1	B-PER
word2	I-PER
word3	O
word4	B-LOC

next_sentence_word1	B-ORG
```

### Pre-sampled Episode Format
Used by `FewShotNERDataset` for pre-generated episodes stored as JSON Lines. Each line contains a complete episode with support and query sets:

```json
{
  "types": ["PER", "LOC"],
  "support": {"word": [["John", "lives"]], "label": [["B-PER", "O"]]},
  "query": {"word": [["Mary", "works"]], "label": [["B-PER", "O"]]}
}
```

The `Sample` class handles parsing of individual sentences from raw text format, extracting normalized entity classes using the `get_class_name` function to strip BIO prefixes.

**Sources:** [util/data_loader.py:8-61](), [util/data_loader.py:88-116](), [util/data_loader.py:229-234]()

## Tokenization and Processing Pipeline

The tokenization process transforms raw words into BERT-compatible token sequences:

```mermaid
flowchart LR
    InputWords["Input Words<br/>['John', 'Smith']"] --> BERTTokenizer["BERT Tokenizer<br/>tokenize()"]
    BERTTokenizer --> SubwordTokens["Subword Tokens<br/>['John', 'Smith']"]
    
    InputTags["Input Tags<br/>['B-PER', 'I-PER']"] --> NormalizeLabels["get_class_name<br/>Strip B-/I-"]
    NormalizeLabels --> NormalizedTags["Normalized Tags<br/>['PER', 'PER']"]
    
    SubwordTokens --> AddSpecialTokens["Add Special Tokens<br/>['[CLS]', 'John', 'Smith', '[SEP]']"]
    NormalizedTags --> LabelAlignment["Label Alignment<br/>First token gets label, rest get ignore_label_id"]
    
    AddSpecialTokens --> TokenToIds["convert_tokens_to_ids<br/>Token IDs"]
    TokenToIds --> Padding["Padding to max_length"]
    LabelAlignment --> LabelTensors["Label Tensors"]
    
    Padding --> AttentionMask["Attention Mask<br/>1 for real tokens, 0 for padding"]
    Padding --> TextMask["Text Mask<br/>1 for text tokens, 0 for [CLS]/[SEP]/padding"]
    
    AttentionMask --> TensorOutput["PyTorch Tensors<br/>Ready for model"]
    TextMask --> TensorOutput
    LabelTensors --> TensorOutput
```

**Sources:** [util/data_loader.py:118-172](), [util/data_loader.py:242-252]()

## Dataset Classes

### FewShotNERDatasetWithRandomSampling

This class handles dynamic episode generation from raw text files. It builds a mapping from classes to sample indices and uses `FewshotSampler` to generate N-way K-shot episodes on-the-fly:

| Method | Purpose |
|--------|---------|
| `__load_data_from_file__` | Parse raw text into `Sample` objects |
| `__insert_sample__` | Build class-to-sample mapping |
| `__getitem__` | Generate episode using sampler |
| `__populate__` | Convert sample indices to tensors |

The class maintains a `class2sampleid` dictionary for efficient sampling and supports configurable episode parameters (N, K, Q).

### FewShotNERDataset

This class processes pre-sampled episodes from JSON Lines files. Each episode is already structured with support and query sets:

| Method | Purpose |
|--------|---------|
| `__load_data_from_file__` | Load JSON episodes |
| `__getitem__` | Process pre-sampled episode |
| `__populate__` | Convert episode data to tensors |

Both classes share the core processing logic through inherited methods like `__getraw__` and `__get_token_label_list__`.

**Sources:** [util/data_loader.py:63-217](), [util/data_loader.py:218-291]()

## Batch Creation and Collation

The `collate_fn` function combines multiple episodes into training batches:

```mermaid
flowchart TD
    Episodes["Individual Episodes<br/>(support_set, query_set)"] --> SeparateSets["Separate Support/Query"]
    
    SeparateSets --> SupportBatch["Support Batch<br/>{'word': [], 'mask': [], 'label': [], ...}"]
    SeparateSets --> QueryBatch["Query Batch<br/>{'word': [], 'mask': [], 'label': [], 'label2tag': [], ...}"]
    
    SupportBatch --> StackTensors["Stack Tensors<br/>torch.stack() for word/mask/text_mask"]
    QueryBatch --> StackTensors
    
    StackTensors --> LabelTensors["Convert Labels<br/>torch.tensor() for label lists"]
    LabelTensors --> FinalBatch["Final Batch<br/>(batch_support, batch_query)"]
```

The collation process:
1. Separates support and query sets from each episode
2. Concatenates data across episodes
3. Stacks tensor fields using `torch.stack`
4. Converts label lists to tensors
5. Preserves metadata like `sentence_num` and `label2tag`

**Sources:** [util/data_loader.py:294-311]()

## Data Loader Factory

The `get_loader` function provides a unified interface for creating PyTorch DataLoaders:

```python
def get_loader(filepath, tokenizer, N, K, Q, batch_size, max_length, 
        num_workers=8, collate_fn=collate_fn, ignore_index=-1, use_sampled_data=True)
```

| Parameter | Purpose |
|-----------|---------|
| `filepath` | Path to data file (.txt or .jsonl) |
| `tokenizer` | BERT tokenizer instance |
| `N`, `K`, `Q` | Episode configuration (N-way K-shot) |
| `batch_size` | Number of episodes per batch |
| `max_length` | Maximum sequence length for BERT |
| `use_sampled_data` | Choose between pre-sampled (True) or dynamic (False) episodes |

The factory automatically selects the appropriate dataset class based on the `use_sampled_data` parameter and configures the DataLoader with appropriate workers and collation function.

**Sources:** [util/data_loader.py:313-325]()

---

# Page: Few-shot Episode Sampling

# Few-shot Episode Sampling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [util/fewshotsampler.py](util/fewshotsampler.py)

</details>



This document covers the episode sampling mechanism used to generate N-way K-shot training and evaluation episodes for few-shot Named Entity Recognition. The episode sampling system creates structured batches of support and query examples that follow the few-shot learning paradigm.

For information about data loading and processing, see [Data Loading and Processing](#3.1). For details on the training framework that consumes these episodes, see [Framework Architecture](#4.1).

## Episode Sampling Concept

Few-shot episode sampling implements the N-way K-shot learning paradigm where:
- **N-way**: Number of entity classes in each episode
- **K-shot**: Number of support examples per class
- **Q-query**: Number of query examples per class

Each episode consists of a support set (used for adaptation) and a query set (used for evaluation). The sampling process ensures balanced representation across classes while maintaining separation between support and query examples.

### N-way K-shot Episode Structure

```mermaid
graph TD
    subgraph Episode["Episode Structure"]
        subgraph SupportSet["Support Set"]
            S1["Class 1: K examples"]
            S2["Class 2: K examples"]
            S3["Class N: K examples"]
        end
        
        subgraph QuerySet["Query Set"]
            Q1["Class 1: Q examples"]
            Q2["Class 2: Q examples"]
            Q3["Class N: Q examples"]
        end
        
        SupportSet --> QuerySet
    end
    
    subgraph Constraints["Sampling Constraints"]
        C1["No overlap between support and query"]
        C2["Balanced class distribution"]
        C3["Valid target classes only"]
    end
    
    Episode --> Constraints
```

Sources: [util/fewshotsampler.py:22-40]()

## FewshotSampler Implementation

The `FewshotSampler` class handles the core episode generation logic. It maintains sampling parameters and implements a greedy search algorithm to construct valid episodes.

### Class Architecture

```mermaid
graph TD
    subgraph Base["FewshotSampleBase"]
        BaseInit["__init__()"]
        BaseCount["get_class_count()"]
    end
    
    subgraph Sampler["FewshotSampler"]
        SamplerInit["__init__(N, K, Q, samples, classes, random_state)"]
        GetClasses["__get_all_classes__()"]
        Check["__check__()"]
        AddItem["__additem__(index, set_class)"]
        ValidSample["__valid_sample__(sample, set_class, target_classes)"]
        Finish["__finish__(set_class)"]
        GetCandidates["__get_candidates__(target_classes)"]
        Next["__next__()"]
    end
    
    Base --> Sampler
    
    subgraph Parameters["Sampling Parameters"]
        N["N: Number of classes"]
        K["K: Support examples per class"]
        Q["Q: Query examples per class"]
        Samples["samples: List of sample objects"]
        Classes["classes: Available class labels"]
        RandomState["random_state: Random seed"]
    end
    
    Parameters --> SamplerInit
```

Sources: [util/fewshotsampler.py:2-40]()

### Key Methods

| Method | Purpose | Key Logic |
|--------|---------|-----------|
| `__init__` | Initialize sampler with N-way K-shot parameters | Validates samples and extracts available classes |
| `__get_all_classes__` | Extract unique classes from all samples | Aggregates class labels from sample objects |
| `__check__` | Validate sample objects have required interface | Ensures samples implement `get_class_count` method |
| `__valid_sample__` | Check if sample can be added to current set | Validates class membership and count constraints |
| `__finish__` | Check if set construction is complete | Ensures all N classes have required K/Q examples |
| `__next__` | Generate one complete episode | Main sampling logic using greedy search |

Sources: [util/fewshotsampler.py:42-124]()

## Sampling Process

The episode generation follows a multi-step process that ensures valid episodes while maintaining randomness.

### Sampling Algorithm Flow

```mermaid
flowchart TD
    Start["Start Episode Generation"] --> SelectClasses["Select N random target classes"]
    SelectClasses --> GetCandidates["Get candidate samples for target classes"]
    GetCandidates --> CheckCandidates{"Valid candidates found?"}
    
    CheckCandidates -->|No| SelectClasses
    CheckCandidates -->|Yes| InitSets["Initialize support_class and query_class"]
    
    InitSets --> SupportLoop["Support Set Construction Loop"]
    SupportLoop --> SelectSupport["Select random candidate"]
    SelectSupport --> ValidSupport{"Valid for support set?"}
    ValidSupport -->|Yes| AddSupport["Add to support set"]
    ValidSupport -->|No| SupportLoop
    AddSupport --> SupportComplete{"Support set complete?"}
    SupportComplete -->|No| SupportLoop
    SupportComplete -->|Yes| QueryLoop["Query Set Construction Loop"]
    
    QueryLoop --> SelectQuery["Select random candidate"]
    SelectQuery --> ValidQuery{"Valid for query set?"}
    ValidQuery -->|Yes| AddQuery["Add to query set"]
    ValidQuery -->|No| QueryLoop
    AddQuery --> QueryComplete{"Query set complete?"}
    QueryComplete -->|No| QueryLoop
    QueryComplete -->|Yes| Return["Return (target_classes, support_idx, query_idx)"]
```

Sources: [util/fewshotsampler.py:88-120]()

### Validation Logic

The sampling process includes several validation steps to ensure episode quality:

1. **Class Validation**: Only samples containing target classes are considered [util/fewshotsampler.py:68-70]()
2. **Count Constraints**: Prevents over-sampling any class beyond 2K threshold [util/fewshotsampler.py:63-72]()
3. **Set Separation**: Ensures no overlap between support and query sets [util/fewshotsampler.py:116]()
4. **Completeness Check**: Verifies all classes have required number of examples [util/fewshotsampler.py:77-83]()

## Integration with Framework

The `FewshotSampler` integrates with the broader Few-NERD framework through the dataset classes and training pipeline.

### Framework Integration

```mermaid
graph LR
    subgraph DataLoader["Data Loading"]
        Samples["Sample Objects"]
        Classes["Class Labels"]
    end
    
    subgraph Sampler["FewshotSampler"]
        SamplerInstance["FewshotSampler(N, K, Q, samples)"]
        EpisodeGen["Episode Generation"]
    end
    
    subgraph Framework["Training Framework"]
        Episodes["Generated Episodes"]
        Training["Model Training"]
        Evaluation["Model Evaluation"]
    end
    
    Samples --> SamplerInstance
    Classes --> SamplerInstance
    SamplerInstance --> EpisodeGen
    EpisodeGen --> Episodes
    Episodes --> Training
    Episodes --> Evaluation
```

Sources: [util/fewshotsampler.py:18-40]()

### Sample Object Requirements

Sample objects used with `FewshotSampler` must implement the `FewshotSampleBase` interface:

- **Required Method**: `get_class_count()` returns a dictionary mapping class names to their occurrence counts
- **Optional Method**: `valid(target_classes)` checks if sample is valid for given target classes
- **Interface Validation**: Performed during sampler initialization [util/fewshotsampler.py:48-52]()

The sampler uses these methods to determine class distribution and filter valid samples during episode construction.

Sources: [util/fewshotsampler.py:2-16](), [util/fewshotsampler.py:85-86]()

---

# Page: Core Framework

# Core Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [util/framework.py](util/framework.py)
- [util/word_encoder.py](util/word_encoder.py)

</details>



## Purpose and Scope

The Core Framework provides the foundational architecture for few-shot Named Entity Recognition (NER) training and evaluation. It consists of two main components: the abstract `FewShotNERModel` base class that defines the interface for few-shot models, and the `FewShotNERFramework` orchestrator that manages the training and evaluation pipeline.

This framework handles episode-based training, entity-level evaluation metrics, and optional structured decoding through Viterbi algorithms. For specific model implementations that inherit from this framework, see [Models](#5). For data processing and episode sampling, see [Data Management](#3).

## Framework Architecture

The core framework follows a modular design with clear separation between model definition, training orchestration, and word encoding.

### Core Framework Class Hierarchy

```mermaid
classDiagram
    class FewShotNERModel {
        <<abstract>>
        +word_encoder: DataParallel
        +cost: CrossEntropyLoss
        +ignore_index: int
        +forward(support, query, N, K, Q)
        +loss(logits, label)
        +accuracy(pred, label)
        +metrics_by_entity(pred, label)
        +error_analysis(pred, label, query)
    }
    
    class FewShotNERFramework {
        +train_data_loader: DataLoader
        +val_data_loader: DataLoader
        +test_data_loader: DataLoader
        +viterbi: bool
        +viterbi_decoder: ViterbiDecoder
        +train(model, model_name, ...)
        +eval(model, eval_iter, ckpt)
        +viterbi_decode(logits, query_tags)
    }
    
    class BERTWordEncoder {
        +bert: BertModel
        +forward(words, masks)
    }
    
    class ProtoModel {
        +forward(support, query, N, K, Q)
    }
    
    class NNShotModel {
        +forward(support, query, N, K, Q)
    }
    
    class StructShotModel {
        +forward(support, query, N, K, Q)
    }
    
    FewShotNERModel <|-- ProtoModel
    FewShotNERModel <|-- NNShotModel
    FewShotNERModel <|-- StructShotModel
    FewShotNERModel --> BERTWordEncoder
    FewShotNERFramework --> FewShotNERModel
    FewShotNERFramework --> ViterbiDecoder
```

**Sources:** [util/framework.py:67-284](), [util/framework.py:286-568](), [util/word_encoder.py:10-23]()

### Abstract Model Interface

The `FewShotNERModel` class defines the standard interface that all few-shot NER models must implement:

| Method | Parameters | Purpose |
|--------|------------|---------|
| `forward` | `support, query, N, K, Q` | Main prediction logic for N-way K-shot episodes |
| `loss` | `logits, label` | Compute cross-entropy loss with ignore_index handling |
| `accuracy` | `pred, label` | Token-level accuracy computation |
| `metrics_by_entity` | `pred, label` | Entity-level precision/recall/F1 metrics |
| `error_analysis` | `pred, label, query` | Detailed error breakdown analysis |

The abstract base class handles common functionality like loss computation, accuracy calculation, and entity-level metrics while leaving the core `forward` method to be implemented by specific model architectures.

**Sources:** [util/framework.py:67-89](), [util/framework.py:91-98](), [util/framework.py:106-113]()

## Training and Evaluation Pipeline

The `FewShotNERFramework` orchestrates the complete training and evaluation process through a unified interface.

### Training Pipeline Flow

```mermaid
flowchart TD
    A["FewShotNERFramework.train()"] --> B["Initialize AdamW optimizer"]
    B --> C["Load checkpoint if specified"]
    C --> D["Enable FP16 with Apex if requested"]
    D --> E["Training loop: iterate episodes"]
    E --> F["Forward pass: model(support, query)"]
    F --> G["Compute loss and entity metrics"]
    G --> H["Backward pass with gradient scaling"]
    H --> I["Update parameters every grad_iter steps"]
    I --> J["Validation every val_step steps"]
    J --> K{"F1 > best_f1?"}
    K -->|Yes| L["Save checkpoint"]
    K -->|No| M["Continue training"]
    L --> M
    M --> N{"Training complete?"}
    N -->|No| E
    N -->|Yes| O["Training finished"]
    
    style A fill:#f9f,stroke:#333,stroke-width:2px
    style L fill:#9f9,stroke:#333,stroke-width:2px
    style O fill:#99f,stroke:#333,stroke-width:2px
```

**Sources:** [util/framework.py:324-452]()

### Training Configuration

The training process supports multiple configuration options:

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `learning_rate` | float | 1e-1 | Initial learning rate for optimizer |
| `train_iter` | int | 30000 | Total number of training iterations |
| `val_step` | int | 2000 | Validation frequency in steps |
| `warmup_step` | int | 300 | Linear warmup steps for learning rate |
| `grad_iter` | int | 1 | Gradient accumulation steps |
| `fp16` | bool | False | Enable mixed precision training |
| `use_sgd_for_bert` | bool | False | Use SGD instead of AdamW |

**Sources:** [util/framework.py:324-336]()

### Evaluation Pipeline

```mermaid
flowchart TD
    A["FewShotNERFramework.eval()"] --> B["Load checkpoint if specified"]
    B --> C["Set model to eval mode"]
    C --> D["Initialize metric counters"]
    D --> E["Iterate through eval episodes"]
    E --> F["Forward pass: model(support, query)"]
    F --> G{"Viterbi decoding enabled?"}
    G -->|Yes| H["viterbi_decode(logits, query_tags)"]
    G -->|No| I["Use model predictions directly"]
    H --> I
    I --> J["Compute entity metrics"]
    J --> K["Compute error analysis"]
    K --> L["Accumulate counters"]
    L --> M{"More episodes?"}
    M -->|Yes| E
    M -->|No| N["Calculate final metrics"]
    N --> O["Return precision, recall, F1, errors"]
    
    style A fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#9f9,stroke:#333,stroke-width:2px
    style O fill:#99f,stroke:#333,stroke-width:2px
```

**Sources:** [util/framework.py:481-568]()

## Word Encoding

The `BERTWordEncoder` provides contextualized word embeddings using pre-trained BERT models.

### BERT Encoding Architecture

```mermaid
flowchart LR
    A["Input tokens"] --> B["BertModel.from_pretrained()"]
    B --> C["Forward pass with attention_mask"]
    C --> D["Extract last 4 hidden layers"]
    D --> E["Sum layers: torch.sum(last_four_hidden_states, 0)"]
    E --> F["Output embeddings [num_sent, tokens, 768]"]
    
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#9f9,stroke:#333,stroke-width:2px
```

The encoder uses the sum of the last 4 BERT layers to create rich contextual representations, following the approach commonly used in few-shot learning scenarios.

**Sources:** [util/word_encoder.py:10-23]()

## Metrics and Analysis

The framework provides comprehensive evaluation metrics at both token and entity levels.

### Entity-Level Metrics

The `metrics_by_entity` method computes precision, recall, and F1 scores by identifying entity spans:

```mermaid
flowchart TD
    A["predictions and labels"] --> B["__get_class_span_dict()"]
    B --> C["Extract entity spans by class"]
    C --> D["Count predicted entities: __get_cnt()"]
    C --> E["Count true entities: __get_cnt()"]
    C --> F["Count correct entities: __get_intersect_by_entity()"]
    D --> G["Calculate precision = correct/predicted"]
    E --> H["Calculate recall = correct/true"]
    F --> G
    F --> H
    G --> I["F1 = 2 * precision * recall / (precision + recall)"]
    H --> I
```

**Sources:** [util/framework.py:253-267]()

### Error Analysis

The framework provides detailed error analysis through multiple metrics:

| Metric | Description | Computation |
|--------|-------------|-------------|
| False Positive Rate | Tokens incorrectly classified as entities | `fp_cnt / total_token_cnt` |
| False Negative Rate | Entity tokens classified as O | `fn_cnt / total_token_cnt` |
| Within-Type Error | Correct span, wrong fine-grained type | `within_cnt / total_span_cnt` |
| Outer-Type Error | Correct span, wrong coarse-grained type | `outer_cnt / total_span_cnt` |

**Sources:** [util/framework.py:269-283]()

### Viterbi Decoding Support

For structured prediction models, the framework supports Viterbi decoding through integration with the `ViterbiDecoder`:

```mermaid
flowchart TD
    A["Model logits"] --> B["__get_emmissions()"]
    B --> C["Split by sentence lengths"]
    C --> D["Apply softmax to get probabilities"]
    D --> E["ViterbiDecoder.forward()"]
    E --> F["ViterbiDecoder.viterbi()"]
    F --> G["Convert labels (subtract 1)"]
    G --> H["Return decoded predictions"]
    
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#9f9,stroke:#333,stroke-width:2px
```

The decoder uses abstract transition probabilities computed from the training data via `get_abstract_transitions()`.

**Sources:** [util/framework.py:19-59](), [util/framework.py:454-479]()

---

# Page: Framework Architecture

# Framework Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [util/framework.py](util/framework.py)

</details>



This document covers the core framework components that orchestrate training and evaluation across different few-shot NER models. The framework provides a unified interface for model training, evaluation, and inference through the `FewShotNERModel` base class and `FewShotNERFramework` orchestration class.

For model-specific implementations, see [Prototypical Networks](#5.1), [Nearest Neighbor Shot](#5.2), and [Structured Prediction](#5.3). For data processing details, see [Data Loading and Processing](#3.1).

## Architecture Overview

The framework follows a modular design with clear separation between model implementations and training orchestration:

```mermaid
graph TB
    subgraph "Framework Core"
        FewShotNERModel["FewShotNERModel<br/>Base Class"]
        FewShotNERFramework["FewShotNERFramework<br/>Training Orchestrator"]
    end
    
    subgraph "Model Implementations"
        ProtoModel["Proto Model"]
        NNShotModel["NNShot Model"] 
        StructShotModel["StructShot Model"]
    end
    
    subgraph "Training Components"
        TrainMethod["train() method"]
        EvalMethod["eval() method"]
        ViterbiDecoder["viterbi_decode()"]
    end
    
    subgraph "Data Processing"
        TrainLoader["train_data_loader"]
        ValLoader["val_data_loader"]
        TestLoader["test_data_loader"]
    end
    
    subgraph "Metrics & Analysis"
        MetricsByEntity["metrics_by_entity()"]
        ErrorAnalysis["error_analysis()"]
        AbstractTransitions["get_abstract_transitions()"]
    end
    
    FewShotNERModel --> ProtoModel
    FewShotNERModel --> NNShotModel
    FewShotNERModel --> StructShotModel
    
    FewShotNERFramework --> TrainMethod
    FewShotNERFramework --> EvalMethod
    FewShotNERFramework --> ViterbiDecoder
    
    FewShotNERFramework --> TrainLoader
    FewShotNERFramework --> ValLoader
    FewShotNERFramework --> TestLoader
    
    FewShotNERModel --> MetricsByEntity
    FewShotNERModel --> ErrorAnalysis
    FewShotNERFramework --> AbstractTransitions
```

Sources: [util/framework.py:67-284](), [util/framework.py:286-568]()

## FewShotNERModel Base Class

The `FewShotNERModel` class serves as the abstract base class for all few-shot NER model implementations. It provides common functionality for loss computation, metrics calculation, and error analysis.

### Core Interface

```mermaid
classDiagram
    class FewShotNERModel {
        +nn.Module word_encoder
        +int ignore_index
        +nn.CrossEntropyLoss cost
        +forward(support, query, N, K, Q)*
        +loss(logits, label) float
        +accuracy(pred, label) float
        +metrics_by_entity(pred, label) tuple
        +error_analysis(pred, label, query) tuple
    }
    
    class ProtoModel {
        +forward(support, query, N, K, Q)
    }
    
    class NNShotModel {
        +forward(support, query, N, K, Q)
    }
    
    class StructShotModel {
        +forward(support, query, N, K, Q)
    }
    
    FewShotNERModel <|-- ProtoModel
    FewShotNERModel <|-- NNShotModel
    FewShotNERModel <|-- StructShotModel
```

Sources: [util/framework.py:67-89](), [util/framework.py:91-113]()

### Entity-Level Metrics

The base class provides comprehensive entity-level evaluation through span-based metrics:

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `metrics_by_entity()` | Count predicted, true, and correct entities | `(pred_cnt, label_cnt, correct_cnt)` |
| `error_analysis()` | Token and entity-level error analysis | `(fp, fn, total_tokens, within_error, outer_error, total_spans)` |
| `accuracy()` | Token-level accuracy calculation | `float` |

The entity recognition uses span-based matching through the `__get_class_span_dict__()` method, which identifies entity boundaries and types for precise evaluation.

Sources: [util/framework.py:253-267](), [util/framework.py:269-283](), [util/framework.py:106-113]()

## FewShotNERFramework Orchestration

The `FewShotNERFramework` class manages the complete training and evaluation pipeline, coordinating data loading, model training, and performance assessment.

### Framework Initialization

```mermaid
graph LR
    subgraph "Data Loaders"
        TrainLoader["train_data_loader"]
        ValLoader["val_data_loader"] 
        TestLoader["test_data_loader"]
    end
    
    subgraph "Configuration"
        ViterbiFlag["viterbi: bool"]
        N_Classes["N: int"]
        TrainFile["train_fname: str"]
        Tau["tau: float"]
    end
    
    subgraph "Components"
        ViterbiDecoder["ViterbiDecoder"]
        AbstractTrans["abstract_transitions"]
    end
    
    TrainLoader --> FewShotNERFramework
    ValLoader --> FewShotNERFramework
    TestLoader --> FewShotNERFramework
    
    ViterbiFlag --> ViterbiDecoder
    N_Classes --> ViterbiDecoder
    TrainFile --> AbstractTrans
    AbstractTrans --> ViterbiDecoder
    Tau --> ViterbiDecoder
```

Sources: [util/framework.py:288-300](), [util/framework.py:19-59]()

## Training Pipeline

The training pipeline implements episode-based learning with support for mixed-precision training and learning rate scheduling.

### Training Flow

```mermaid
flowchart TD
    subgraph "Initialization"
        OptimizerSetup["AdamW Optimizer<br/>with Weight Decay"]
        SchedulerSetup["Linear Warmup<br/>Schedule"]
        ModelLoad["Load Checkpoint<br/>(Optional)"]
    end
    
    subgraph "Training Loop"
        EpisodeLoad["Load N-way K-shot<br/>Episode"]
        ForwardPass["model(support, query)"]
        LossCompute["model.loss(logits, label)"]
        BackwardPass["loss.backward()"]
        OptimStep["optimizer.step()"]
        MetricsUpdate["Update P/R/F1"]
    end
    
    subgraph "Validation"
        ValCheck["Validate Every<br/>val_step Steps"]
        BestModel["Save Best<br/>Checkpoint"]
    end
    
    OptimizerSetup --> EpisodeLoad
    SchedulerSetup --> EpisodeLoad
    ModelLoad --> EpisodeLoad
    
    EpisodeLoad --> ForwardPass
    ForwardPass --> LossCompute
    LossCompute --> BackwardPass
    BackwardPass --> OptimStep
    OptimStep --> MetricsUpdate
    MetricsUpdate --> ValCheck
    ValCheck --> BestModel
    BestModel --> EpisodeLoad
```

Sources: [util/framework.py:324-452]()

### Optimizer Configuration

The framework uses BERT-specific optimization with differentiated weight decay:

```mermaid
graph TB
    subgraph "Parameter Groups"
        WeightDecayParams["Parameters with<br/>Weight Decay (0.01)"]
        NoDecayParams["Parameters without<br/>Weight Decay (0.0)"]
    end
    
    subgraph "No Decay Patterns"
        Bias["'bias'"]
        LayerNormBias["'LayerNorm.bias'"]
        LayerNormWeight["'LayerNorm.weight'"]
    end
    
    subgraph "Optimizers"
        AdamW["AdamW Optimizer"]
        SGD["SGD Optimizer<br/>(Optional)"]
    end
    
    Bias --> NoDecayParams
    LayerNormBias --> NoDecayParams
    LayerNormWeight --> NoDecayParams
    
    WeightDecayParams --> AdamW
    NoDecayParams --> AdamW
    WeightDecayParams --> SGD
    NoDecayParams --> SGD
```

Sources: [util/framework.py:352-366]()

## Evaluation Pipeline

The evaluation pipeline supports both validation and test evaluation with comprehensive metrics reporting.

### Evaluation Flow

```mermaid
flowchart TD
    subgraph "Setup"
        ModelEval["model.eval()"]
        LoadCheckpoint["Load Checkpoint<br/>(Optional)"]
        SelectDataset["Select val/test<br/>Dataset"]
    end
    
    subgraph "Evaluation Loop"
        EpisodeEval["Process Episode"]
        ForwardEval["model(support, query)"]
        ViterbiDecode["viterbi_decode()<br/>(Optional)"]
        EntityMetrics["Entity-level<br/>Metrics"]
        ErrorAnalysis["Error Analysis"]
    end
    
    subgraph "Results"
        Precision["Precision"]
        Recall["Recall"] 
        F1Score["F1 Score"]
        ErrorRates["FP/FN/Within/Outer<br/>Error Rates"]
    end
    
    ModelEval --> EpisodeEval
    LoadCheckpoint --> EpisodeEval
    SelectDataset --> EpisodeEval
    
    EpisodeEval --> ForwardEval
    ForwardEval --> ViterbiDecode
    ViterbiDecode --> EntityMetrics
    EntityMetrics --> ErrorAnalysis
    ErrorAnalysis --> Precision
    ErrorAnalysis --> Recall
    ErrorAnalysis --> F1Score
    ErrorAnalysis --> ErrorRates
```

Sources: [util/framework.py:481-568]()

## Viterbi Decoding Integration

For structured prediction models, the framework integrates Viterbi decoding to enforce label sequence constraints.

### Abstract Transitions

The framework computes abstract transition probabilities from training data:

| Transition Type | Description | Probability Component |
|----------------|-------------|----------------------|
| `s_o` / `s_i` | Start with O/I tags | Initial state probabilities |
| `o_o` / `o_i` | O to O/I transitions | Outside continuation/transition |
| `i_o` / `i_i` / `x_y` | I to O/I/different-I | Inside transitions |

Sources: [util/framework.py:19-59]()

### Viterbi Decoding Process

```mermaid
graph LR
    subgraph "Input Processing"
        Logits["Model Logits<br/>[tokens, classes]"]
        QueryTags["Query Tags<br/>for Sentence Splitting"]
    end
    
    subgraph "Viterbi Components"
        Emissions["Emission<br/>Probabilities"]
        Transitions["Abstract<br/>Transitions"]
        ViterbiDecoder["ViterbiDecoder<br/>Forward-Backward"]
    end
    
    subgraph "Output"
        ViterbiLabels["Viterbi Labels<br/>with Constraints"]
        AdjustedPred["Adjusted<br/>Predictions"]
    end
    
    Logits --> Emissions
    QueryTags --> Emissions
    Emissions --> ViterbiDecoder
    Transitions --> ViterbiDecoder
    ViterbiDecoder --> ViterbiLabels
    ViterbiLabels --> AdjustedPred
```

Sources: [util/framework.py:464-479](), [util/framework.py:454-462]()

---

# Page: Word Encoding

# Word Encoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [util/word_encoder.py](util/word_encoder.py)

</details>



This document describes the word encoding component of the Few-NERD system, which provides contextualized word embeddings for all model implementations. The word encoder serves as the foundation layer that transforms raw text tokens into dense vector representations using BERT.

For information about how the word encoder integrates with the overall training framework, see [Framework Architecture](#4.1). For details on how specific models use these embeddings, see [Models](#5).

## Purpose and Architecture

The word encoder is a shared component that provides consistent token-level representations across all three model architectures (Prototypical Networks, Nearest Neighbor Shot, and Structured Shot). It implements a BERT-based encoding strategy that combines multiple transformer layers to create rich contextual embeddings.

The encoder operates as a preprocessing stage that converts tokenized input sequences into dense vector representations before they are processed by the downstream few-shot learning models.

## Implementation Overview

### BERTWordEncoder Class

The core implementation is contained in the `BERTWordEncoder` class, which inherits from PyTorch's `nn.Module`. This class encapsulates a pretrained BERT model and implements a multi-layer aggregation strategy for creating word embeddings.

```mermaid
graph TB
    subgraph "BERTWordEncoder Architecture"
        INPUT["Input Tokens<br/>(words, masks)"]
        BERT["BERT Model<br/>pretrained"]
        LAYERS["Last 4 Hidden States<br/>[-4, -3, -2, -1]"]
        SUM["Sum Aggregation<br/>Element-wise"]
        OUTPUT["Word Embeddings<br/>[batch, seq_len, 768]"]
    end
    
    INPUT --> BERT
    BERT --> LAYERS
    LAYERS --> SUM
    SUM --> OUTPUT
```

Sources: [util/word_encoder.py:10-24]()

### Initialization and Configuration

The encoder is initialized with a single parameter specifying the path to a pretrained BERT model [util/word_encoder.py:12-14](). The constructor loads the BERT model using the transformers library's `BertModel.from_pretrained()` method.

| Parameter | Type | Description |
|-----------|------|-------------|
| `pretrain_path` | `str` | Path to pretrained BERT model (typically 'bert-base-uncased') |

### Forward Pass Implementation

The forward pass takes two inputs: tokenized words and attention masks. The implementation follows this sequence:

1. **BERT Processing**: The input tokens and attention masks are passed to the BERT model with `output_hidden_states=True` to retrieve all transformer layer outputs [util/word_encoder.py:17]()
2. **Layer Selection**: The last four hidden states are extracted from the BERT outputs [util/word_encoder.py:20]()
3. **Aggregation**: The four layer representations are summed element-wise to create the final embeddings [util/word_encoder.py:22]()
4. **Memory Management**: The original BERT outputs are deleted to free memory [util/word_encoder.py:21]()

```mermaid
graph TB
    subgraph "Forward Pass Data Flow"
        INPUTS["words: [batch, seq_len]<br/>masks: [batch, seq_len]"]
        BERT_CALL["bert(words, attention_mask=masks,<br/>output_hidden_states=True,<br/>return_dict=True)"]
        HIDDEN_STATES["outputs['hidden_states']<br/>13 layers total"]
        LAST_FOUR["hidden_states[-4:]<br/>Extract last 4 layers"]
        CONCAT["torch.cat([...], 0)<br/>Concatenate along dim 0"]
        AGGREGATE["torch.sum(..., 0)<br/>Sum across layers"]
        EMBEDDINGS["word_embeddings<br/>[batch, seq_len, 768]"]
    end
    
    INPUTS --> BERT_CALL
    BERT_CALL --> HIDDEN_STATES
    HIDDEN_STATES --> LAST_FOUR
    LAST_FOUR --> CONCAT
    CONCAT --> AGGREGATE
    AGGREGATE --> EMBEDDINGS
```

Sources: [util/word_encoder.py:16-23]()

## Integration with Framework

The word encoder serves as the first processing stage in all model implementations. It is instantiated by the framework and shared across different model architectures to ensure consistent token representations.

### Usage Pattern

The encoder is typically used within the model's forward pass where tokenized input sequences need to be converted to dense representations:

```mermaid
graph LR
    subgraph "Model Integration Pattern"
        FRAMEWORK["FewShotNERFramework"]
        MODEL["Model Implementation<br/>(Proto/NNShot/StructShot)"]
        ENCODER["BERTWordEncoder"]
        TOKENS["Tokenized Input<br/>(support & query sets)"]
        EMBEDDINGS["Contextualized Embeddings<br/>768-dimensional vectors"]
    end
    
    FRAMEWORK --> MODEL
    MODEL --> ENCODER
    ENCODER --> TOKENS
    TOKENS --> EMBEDDINGS
    EMBEDDINGS --> MODEL
```

Sources: [util/word_encoder.py:1-24]()

## Technical Specifications

### Input Requirements

| Input | Shape | Type | Description |
|-------|-------|------|-------------|
| `words` | `[batch_size, seq_len]` | `torch.LongTensor` | Tokenized input sequences |
| `masks` | `[batch_size, seq_len]` | `torch.LongTensor` | Attention masks (1 for real tokens, 0 for padding) |

### Output Format

| Output | Shape | Type | Description |
|--------|-------|------|-------------|
| `word_embeddings` | `[batch_size, seq_len, 768]` | `torch.FloatTensor` | Contextualized word embeddings |

### Layer Aggregation Strategy

The encoder uses a sum aggregation of the last four BERT layers rather than using only the final layer output. This approach captures information from multiple levels of the transformer stack, providing richer representations that combine:

- **Layer -4**: Lower-level contextual features
- **Layer -3**: Mid-level syntactic patterns  
- **Layer -2**: Higher-level semantic relationships
- **Layer -1**: Final contextual representations

Sources: [util/word_encoder.py:20-22]()

## Dependencies

The word encoder relies on the following external libraries:

- **transformers**: For BERT model implementation and loading
- **torch**: For neural network base class and tensor operations
- **numpy**: For numerical computations

Sources: [util/word_encoder.py:1-8]()

---

# Page: Models

# Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/nnshot.py](model/nnshot.py)
- [model/proto.py](model/proto.py)
- [util/viterbi.py](util/viterbi.py)

</details>



This document covers the three model implementations in the Few-NERD system: Prototypical Networks, Nearest Neighbor Shot, and Structured Prediction. These models represent different approaches to few-shot Named Entity Recognition, each with distinct methodologies for classifying tokens based on limited training examples.

For information about the training framework that orchestrates these models, see [Core Framework](#4). For details about evaluation metrics and training procedures, see [Training and Evaluation](#6).

## Architecture Overview

The Few-NERD system implements three distinct model architectures that share a common base class and word encoder but differ in their classification strategies:

```mermaid
graph TB
    subgraph "Base Framework"
        BASE["FewShotNERModel<br/>(Abstract Base)"]
        ENCODER["BERTWordEncoder<br/>(Shared Component)"]
    end
    
    subgraph "Model Implementations"
        PROTO["Proto<br/>(Prototypical Networks)"]
        NNSHOT["NNShot<br/>(Nearest Neighbor)"]
        STRUCT["StructShot<br/>(Structured Prediction)"]
    end
    
    subgraph "Specialized Components"
        VITERBI["ViterbiDecoder<br/>(Sequential Structure)"]
        DISTANCE["Distance Metrics<br/>(Dot Product / L2)"]
    end
    
    BASE --> PROTO
    BASE --> NNSHOT
    BASE --> STRUCT
    
    ENCODER --> PROTO
    ENCODER --> NNSHOT
    ENCODER --> STRUCT
    
    PROTO --> DISTANCE
    NNSHOT --> DISTANCE
    STRUCT --> VITERBI
    STRUCT --> DISTANCE
```

**Model Architecture Hierarchy**

Sources: [model/proto.py:9-12](), [model/nnshot.py:9-12](), [util/viterbi.py:8-19]()

## Common Components

All model implementations share several key components and design patterns:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `FewShotNERModel` | Abstract base class | Defines common interface and ignore_index handling |
| `BERTWordEncoder` | Text encoding | Provides contextualized embeddings for all models |
| `__dist__` method | Distance calculation | Supports both dot product and L2 distance metrics |
| `__batch_dist__` method | Batch distance computation | Optimized distance calculation for query-support pairs |
| `nn.Dropout` | Regularization | Applied to embeddings in all models |

### Distance Metrics

Both `Proto` and `NNShot` models implement identical distance calculation methods:

```mermaid
graph LR
    subgraph "Distance Calculation"
        INPUT["Query/Support<br/>Embeddings"]
        CHOICE{"dot parameter"}
        DOT["Dot Product<br/>(x * y).sum(dim)"]
        L2["L2 Distance<br/>-(x - y)^2.sum(dim)"]
        OUTPUT["Distance Scores"]
    end
    
    INPUT --> CHOICE
    CHOICE -->|"dot=True"| DOT
    CHOICE -->|"dot=False"| L2
    DOT --> OUTPUT
    L2 --> OUTPUT
```

**Distance Metric Selection**

Sources: [model/proto.py:16-21](), [model/nnshot.py:16-21]()

## Model Classification Strategies

Each model implements a different approach to few-shot classification:

```mermaid
graph TB
    subgraph "Input Processing"
        SUPPORT["Support Set<br/>(N classes, K examples)"]
        QUERY["Query Set<br/>(Tokens to classify)"]
        EMBED["BERT Embeddings<br/>(Contextualized)"]
    end
    
    subgraph "Proto Strategy"
        PROTO_COMP["Compute Prototypes<br/>Mean of class embeddings"]
        PROTO_DIST["Distance to Prototypes<br/>Query vs Class Centers"]
    end
    
    subgraph "NNShot Strategy"
        NN_COMP["Find Nearest Examples<br/>Max distance per class"]
        NN_DIST["Distance to Instances<br/>Query vs Individual Examples"]
    end
    
    subgraph "StructShot Strategy"
        STRUCT_NN["NNShot Base<br/>Instance-based distances"]
        STRUCT_VITERBI["Viterbi Decoding<br/>Sequential constraints"]
    end
    
    SUPPORT --> EMBED
    QUERY --> EMBED
    
    EMBED --> PROTO_COMP
    EMBED --> NN_COMP
    EMBED --> STRUCT_NN
    
    PROTO_COMP --> PROTO_DIST
    NN_COMP --> NN_DIST
    STRUCT_NN --> STRUCT_VITERBI
```

**Classification Strategy Comparison**

Sources: [model/proto.py:28-36](), [model/nnshot.py:28-37](), [util/viterbi.py:77-105]()

## Forward Pass Implementation

All models follow a similar forward pass structure but with different classification logic:

```mermaid
graph TD
    subgraph "Common Forward Pass"
        START["forward(support, query)"]
        ENCODE["Encode with BERT<br/>support_emb, query_emb"]
        DROPOUT["Apply Dropout<br/>Regularization"]
        LOOP["For each episode<br/>sentence_num iterations"]
    end
    
    subgraph "Model-Specific Logic"
        PROTO_LOGIC["Proto: __get_proto__<br/>Compute class prototypes"]
        NN_LOGIC["NNShot: __get_nearest_dist__<br/>Find nearest examples"]
        STRUCT_LOGIC["StructShot: Viterbi<br/>Structured prediction"]
    end
    
    subgraph "Output Generation"
        LOGITS["Concatenate logits<br/>torch.cat(logits, 0)"]
        PRED["Generate predictions<br/>torch.max(logits, 1)"]
        RETURN["Return (logits, pred)"]
    end
    
    START --> ENCODE
    ENCODE --> DROPOUT
    DROPOUT --> LOOP
    
    LOOP --> PROTO_LOGIC
    LOOP --> NN_LOGIC
    LOOP --> STRUCT_LOGIC
    
    PROTO_LOGIC --> LOGITS
    NN_LOGIC --> LOGITS
    STRUCT_LOGIC --> LOGITS
    
    LOGITS --> PRED
    PRED --> RETURN
```

**Forward Pass Flow**

Sources: [model/proto.py:38-74](), [model/nnshot.py:39-70]()

## Batch Processing

The models handle variable-length sequences and multiple episodes through careful batch processing:

| Processing Step | Implementation | Purpose |
|----------------|----------------|---------|
| Sentence tracking | `sentence_num` indexing | Handle variable episode sizes |
| Mask application | `text_mask` filtering | Extract valid token embeddings |
| Label concatenation | `torch.cat(tag, 0)` | Flatten labels for processing |
| Embedding reshaping | `embedding[mask==1].view(-1, dim)` | Remove padding tokens |
| Logit concatenation | `torch.cat(logits, 0)` | Combine episode results |

### Episode Processing Loop

Both `Proto` and `NNShot` models implement identical episode processing logic:

```mermaid
graph LR
    subgraph "Episode Loop"
        INIT["current_support_num = 0<br/>current_query_num = 0"]
        ITER["For i, sent_support_num<br/>in enumerate(sentence_num)"]
        SLICE["Slice embeddings<br/>support[current:current+sent_num]"]
        PROCESS["Model-specific processing<br/>Proto: prototypes, NN: nearest"]
        UPDATE["Update counters<br/>current_num += sent_num"]
    end
    
    INIT --> ITER
    ITER --> SLICE
    SLICE --> PROCESS
    PROCESS --> UPDATE
    UPDATE --> ITER
```

**Episode Processing Pattern**

Sources: [model/proto.py:52-71](), [model/nnshot.py:52-67]()

## Structured Prediction Enhancement

The `ViterbiDecoder` provides sequence-level constraints for the `StructShot` model:

```mermaid
graph TB
    subgraph "Viterbi Components"
        TRANS["Transition Matrix<br/>Abstract transitions"]
        EMIT["Emission Scores<br/>From base model"]
        FEAT["Feature Matrix<br/>transitions + emissions"]
    end
    
    subgraph "Decoding Process"
        INIT["Initialize deltas<br/>delta_t = features[:, 0, START_ID, :]"]
        DP["Dynamic Programming<br/>Forward pass calculation"]
        BACK["Backward Tracking<br/>Optimal path recovery"]
        SEQ["Sequence Output<br/>Most probable tags"]
    end
    
    TRANS --> FEAT
    EMIT --> FEAT
    FEAT --> INIT
    INIT --> DP
    DP --> BACK
    BACK --> SEQ
```

**Viterbi Decoding Process**

Sources: [util/viterbi.py:54-75](), [util/viterbi.py:77-105]()

### Transition Matrix Design

The `ViterbiDecoder` uses abstract transition parameters to model sequence constraints:

| Transition Type | Parameter | Purpose |
|----------------|-----------|---------|
| `START_ID` to `O_ID` | `s_o` | Start to Outside |
| `START_ID` to `I_X` | `s_i` | Start to Inside tags |
| `O_ID` to `O_ID` | `o_o` | Outside to Outside |
| `O_ID` to `I_X` | `o_i` | Outside to Inside tags |
| `I_X` to `O_ID` | `i_o` | Inside to Outside |
| `I_X` to `I_X` | `i_i` | Inside to Inside (same) |
| `I_X` to `I_Y` | `x_y` | Inside to Inside (different) |

Sources: [util/viterbi.py:22-52]()

---

# Page: Prototypical Networks

# Prototypical Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/proto.py](model/proto.py)

</details>



This document describes the Prototypical Networks implementation for few-shot Named Entity Recognition (NER). The `Proto` model computes class prototypes from support examples and classifies query tokens based on their distance to these prototypes.

For information about the nearest neighbor approach, see [Nearest Neighbor Shot](#5.2). For sequence-aware predictions using Viterbi decoding, see [Structured Prediction](#5.3).

## Overview

The Prototypical Networks model implements a metric learning approach for few-shot NER. Given a support set with N classes and K examples per class, the model computes a prototype (representative embedding) for each class by averaging the embeddings of support tokens with that label. Query tokens are then classified by finding the closest prototype in the embedding space.

The implementation is located in [model/proto.py](model/proto.py) and extends the base `FewShotNERModel` class from the framework.

Sources: [model/proto.py:1-79]()

## Model Architecture

```mermaid
graph TB
    subgraph "Input Processing"
        SupportSet["Support Set<br/>N classes × K examples"]
        QuerySet["Query Set<br/>Q examples"]
        WordEncoder["BERTWordEncoder<br/>word_encoder"]
    end
    
    subgraph "Proto Model Components"
        ProtoClass["Proto Class<br/>model/proto.py"]
        DistanceFunc["__dist__<br/>Distance Computation"]
        BatchDistFunc["__batch_dist__<br/>Batch Distance"]
        ProtoFunc["__get_proto__<br/>Prototype Computation"]
        Dropout["nn.Dropout<br/>Regularization"]
    end
    
    subgraph "Computation Flow"
        SupportEmb["Support Embeddings<br/>[num_sent, tokens, 768]"]
        QueryEmb["Query Embeddings<br/>[num_sent, tokens, 768]"]
        Prototypes["Class Prototypes<br/>[N_classes, embed_dim]"]
        Distances["Distance Matrix<br/>[query_tokens, N_classes]"]
        Predictions["Predictions<br/>argmax(distances)"]
    end
    
    SupportSet --> WordEncoder
    QuerySet --> WordEncoder
    WordEncoder --> SupportEmb
    WordEncoder --> QueryEmb
    
    ProtoClass --> DistanceFunc
    ProtoClass --> BatchDistFunc
    ProtoClass --> ProtoFunc
    ProtoClass --> Dropout
    
    SupportEmb --> Dropout
    QueryEmb --> Dropout
    Dropout --> ProtoFunc
    ProtoFunc --> Prototypes
    
    Prototypes --> BatchDistFunc
    QueryEmb --> BatchDistFunc
    BatchDistFunc --> DistanceFunc
    DistanceFunc --> Distances
    Distances --> Predictions
```

Sources: [model/proto.py:9-14](), [model/proto.py:38-74]()

## Key Components

### Proto Class

The `Proto` class is the main implementation of Prototypical Networks:

```python
class Proto(util.framework.FewShotNERModel):
    def __init__(self, word_encoder, dot=False, ignore_index=-1):
        # Inherits from FewShotNERModel
        # dot: whether to use dot product (True) or L2 distance (False)
        # ignore_index: index to ignore during loss computation
```

The class inherits from `util.framework.FewShotNERModel` and adds prototypical network-specific functionality.

Sources: [model/proto.py:9-14]()

### Distance Computation

The model supports two distance metrics controlled by the `dot` parameter:

| Distance Type | Formula | Implementation |
|---------------|---------|----------------|
| Dot Product | `(x * y).sum(dim)` | Higher values indicate similarity |
| L2 Distance | `-(torch.pow(x - y, 2)).sum(dim)` | Higher values indicate similarity (negated distance) |

The distance computation is implemented in the `__dist__` method:

```python
def __dist__(self, x, y, dim):
    if self.dot:
        return (x * y).sum(dim)
    else:
        return -(torch.pow(x - y, 2)).sum(dim)
```

Sources: [model/proto.py:16-20]()

### Prototype Computation

The `__get_proto__` method computes class prototypes by averaging embeddings of tokens with the same label:

```mermaid
graph LR
    subgraph "Prototype Computation"
        Embeddings["Token Embeddings<br/>[all_tokens, embed_dim]"]
        Tags["Token Labels<br/>[all_tokens]"]
        
        subgraph "Per Class"
            Class0["Class 0 Tokens<br/>tag==0"]
            Class1["Class 1 Tokens<br/>tag==1"]
            ClassN["Class N Tokens<br/>tag==N"]
        end
        
        subgraph "Prototypes"
            Proto0["Prototype 0<br/>mean(class_0_embeddings)"]
            Proto1["Prototype 1<br/>mean(class_1_embeddings)"]
            ProtoN["Prototype N<br/>mean(class_N_embeddings)"]
        end
    end
    
    Embeddings --> Class0
    Embeddings --> Class1
    Embeddings --> ClassN
    Tags --> Class0
    Tags --> Class1
    Tags --> ClassN
    
    Class0 --> Proto0
    Class1 --> Proto1
    ClassN --> ProtoN
```

Sources: [model/proto.py:28-36]()

## Forward Pass Algorithm

The forward pass implements the complete prototypical network algorithm:

```mermaid
flowchart TD
    subgraph "Input Processing"
        A["Support & Query Sets<br/>with word, mask, label"]
        B["Word Encoder<br/>BERT embeddings"]
        C["Dropout<br/>Regularization"]
    end
    
    subgraph "Episode Processing"
        D["For Each Episode<br/>sentence_num iterations"]
        E["Extract Support Subset<br/>current_support_num:end"]
        F["Extract Query Subset<br/>current_query_num:end"]
    end
    
    subgraph "Prototype Computation"
        G["__get_proto__<br/>Compute class prototypes"]
        H["Average embeddings<br/>per class label"]
    end
    
    subgraph "Distance Computation"
        I["__batch_dist__<br/>Query vs Prototypes"]
        J["Distance Matrix<br/>[query_tokens, N_classes]"]
    end
    
    subgraph "Output"
        K["Concatenate Logits<br/>All episodes"]
        L["Predictions<br/>argmax(logits)"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    D --> F
    E --> G
    G --> H
    F --> I
    H --> I
    I --> J
    J --> K
    K --> L
    
    D --> D
```

The algorithm processes each episode (N-way K-shot task) separately and concatenates the results.

Sources: [model/proto.py:38-74]()

## Implementation Details

### Batch Distance Computation

The `__batch_dist__` method efficiently computes distances between all query tokens and all prototypes:

```python
def __batch_dist__(self, S, Q, q_mask):
    # S [class, embed_dim], Q [num_of_sent, num_of_tokens, embed_dim]
    Q = Q[q_mask==1].view(-1, Q.size(-1))  # Filter valid tokens
    return self.__dist__(S.unsqueeze(0), Q.unsqueeze(1), 2)
```

This creates a distance matrix where each row represents a query token and each column represents a class prototype.

Sources: [model/proto.py:22-26]()

### Mask Handling

The model uses multiple types of masks:

| Mask Type | Purpose | Shape |
|-----------|---------|-------|
| `mask` | Valid tokens in sentences | `[num_sent, tokens]` |
| `text_mask` | Valid text tokens (excludes padding) | `[num_sent, tokens]` |
| `q_mask` | Query token validity | `[num_sent, tokens]` |

Sources: [model/proto.py:24-25](), [model/proto.py:55-56]()

### Episode Processing

The model processes episodes in batches, where each episode contains:

- Support sentences with labeled tokens
- Query sentences to be classified
- Sentence counts for proper batching

The `sentence_num` field indicates how many sentences belong to each episode, enabling proper separation of support and query sets.

Sources: [model/proto.py:58-71]()

## Integration with Framework

The `Proto` model integrates with the broader Few-NERD framework through:

1. **Inheritance**: Extends `util.framework.FewShotNERModel`
2. **Word Encoder**: Uses shared `BERTWordEncoder` for embeddings
3. **Input Format**: Accepts standard support/query dictionaries
4. **Output Format**: Returns logits and predictions compatible with framework evaluation

The model is typically instantiated and used through the `FewShotNERFramework` class, which handles training loops, evaluation, and metric computation.

Sources: [model/proto.py:9-12]()

---

# Page: Nearest Neighbor Shot

# Nearest Neighbor Shot

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/nnshot.py](model/nnshot.py)

</details>



This page documents the `NNShot` model implementation, which provides instance-based classification for few-shot Named Entity Recognition. The NNShot model classifies query tokens by finding the nearest support examples for each class and selecting the class with the highest similarity score.

For information about the overall few-shot framework that coordinates this model, see [Framework Architecture](#4.1). For details about the other model implementations, see [Prototypical Networks](#5.1) and [Structured Prediction](#5.3).

## Model Architecture

The `NNShot` class implements a nearest neighbor approach to few-shot NER where classification decisions are made by comparing query token embeddings directly to support set embeddings. Unlike prototypical networks that create class prototypes, NNShot maintains individual support examples and finds the closest match for each query token.

### NNShot Architecture and Processing Flow

```mermaid
graph TB
    subgraph "Input Processing"
        SupportInput["Support Set"]
        QueryInput["Query Set"]
        WordEncoder["word_encoder"]
        Dropout["nn.Dropout()"]
    end
    
    subgraph "NNShot Model"
        SupportEmb["Support Embeddings"]
        QueryEmb["Query Embeddings"]
        DistanceCalc["__dist__() / __batch_dist__()"]
        NearestDist["__get_nearest_dist__()"]
        MaxSelection["torch.max(logits, 1)"]
    end
    
    subgraph "Output"
        Logits["Logits"]
        Predictions["Predictions"]
    end
    
    SupportInput --> WordEncoder
    QueryInput --> WordEncoder
    WordEncoder --> Dropout
    Dropout --> SupportEmb
    Dropout --> QueryEmb
    
    SupportEmb --> DistanceCalc
    QueryEmb --> DistanceCalc
    DistanceCalc --> NearestDist
    NearestDist --> MaxSelection
    MaxSelection --> Logits
    MaxSelection --> Predictions
```

Sources: [model/nnshot.py:9-71]()

## Distance Metrics

The NNShot model supports two distance metrics for comparing embeddings, controlled by the `dot` parameter during initialization.

### Distance Calculation Methods

| Method | Formula | Use Case |
|--------|---------|----------|
| **Dot Product** | `(x * y).sum(dim)` | Cosine-like similarity, higher values indicate greater similarity |
| **L2 Distance** | `-(torch.pow(x - y, 2)).sum(dim)` | Euclidean distance, negated so higher values indicate greater similarity |

The distance calculation is implemented in the `__dist__` method and batched efficiently using `__batch_dist__`:

```mermaid
graph LR
    subgraph "Distance Calculation Process"
        SupportTokens["Support Tokens S[class, embed_dim]"]
        QueryTokens["Query Tokens Q[num_sent, num_tokens, embed_dim]"]
        QueryMask["Query Mask q_mask"]
        
        MaskQuery["Q[q_mask==1]"]
        UnsqueezeOps["S.unsqueeze(0), Q.unsqueeze(1)"]
        DistanceMatrix["Distance Matrix [num_query_tokens, num_support_tokens]"]
    end
    
    QueryTokens --> MaskQuery
    QueryMask --> MaskQuery
    SupportTokens --> UnsqueezeOps
    MaskQuery --> UnsqueezeOps
    UnsqueezeOps --> DistanceMatrix
```

Sources: [model/nnshot.py:16-26]()

## Nearest Neighbor Classification

The core classification logic is implemented in `__get_nearest_dist__`, which finds the nearest support example for each class and returns the maximum similarity score.

### Nearest Neighbor Process

```mermaid
graph TB
    subgraph "Input Preparation"
        SupportEmb["Support Embeddings"]
        SupportMask["Support Mask"]
        SupportTags["Support Tags"]
        QueryEmb["Query Embeddings"]
        QueryMask["Query Mask"]
    end
    
    subgraph "Processing Steps"
        FilterSupport["S = embedding[mask==1]"]
        ConcatTags["tag = torch.cat(tag, 0)"]
        BatchDist["dist = __batch_dist__(S, query, q_mask)"]
        
        subgraph "Per-Class Maximum"
            ForEachLabel["for label in range(torch.max(tag)+1)"]
            MaxDist["torch.max(dist[:,tag==label], 1)[0]"]
            StackResults["torch.stack(nearest_dist, dim=1)"]
        end
    end
    
    subgraph "Output"
        NearestDistMatrix["Nearest Distance Matrix [num_query_tokens, class_num]"]
    end
    
    SupportEmb --> FilterSupport
    SupportMask --> FilterSupport
    SupportTags --> ConcatTags
    QueryEmb --> BatchDist
    QueryMask --> BatchDist
    FilterSupport --> BatchDist
    
    BatchDist --> ForEachLabel
    ConcatTags --> ForEachLabel
    ForEachLabel --> MaxDist
    MaxDist --> StackResults
    StackResults --> NearestDistMatrix
```

Sources: [model/nnshot.py:28-37]()

## Forward Pass Implementation

The `forward` method processes episodes by iterating through support and query sentences, computing nearest neighbor distances, and generating predictions.

### Episode Processing Logic

The forward pass handles variable-length episodes by processing each sentence pair individually:

| Step | Operation | Purpose |
|------|-----------|---------|
| 1. **Encoding** | `word_encoder(support/query)` | Convert tokens to contextualized embeddings |
| 2. **Dropout** | `self.drop(embeddings)` | Apply regularization |
| 3. **Batch Processing** | Iterate through `sentence_num` | Handle variable episode sizes |
| 4. **Distance Calculation** | `__get_nearest_dist__()` | Find nearest neighbors per class |
| 5. **Prediction** | `torch.max(logits, 1)` | Select highest similarity class |

### Key Implementation Details

The forward pass maintains separate indices for support and query sentences to handle the variable-length nature of episodes:

- `current_support_num` and `current_query_num` track position in batched tensors
- `sentence_num` arrays specify how many sentences belong to each episode
- `text_mask` filters out padding tokens during distance calculation

Sources: [model/nnshot.py:39-71]()

## Integration with Framework

The `NNShot` class extends `util.framework.FewShotNERModel` and integrates with the few-shot training framework:

### Framework Integration

```mermaid
graph TB
    subgraph "Framework Layer"
        FewShotNERModel["util.framework.FewShotNERModel"]
        FewShotNERFramework["util.framework.FewShotNERFramework"]
    end
    
    subgraph "NNShot Implementation"
        NNShotClass["NNShot"]
        WordEncoder["word_encoder"]
        DistanceMethods["__dist__, __batch_dist__"]
        NearestNeighbor["__get_nearest_dist__"]
        ForwardMethod["forward()"]
    end
    
    subgraph "Training Components"
        EpisodeSampler["Episode Sampler"]
        Optimizer["Optimizer"]
        LossFunction["Loss Function"]
    end
    
    FewShotNERModel --> NNShotClass
    FewShotNERFramework --> NNShotClass
    NNShotClass --> WordEncoder
    NNShotClass --> DistanceMethods
    NNShotClass --> NearestNeighbor
    NNShotClass --> ForwardMethod
    
    EpisodeSampler --> ForwardMethod
    ForwardMethod --> LossFunction
    LossFunction --> Optimizer
```

### Constructor Parameters

The `NNShot` constructor accepts the following parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `word_encoder` | `BERTWordEncoder` | Required | Provides contextualized token embeddings |
| `dot` | `bool` | `False` | If `True`, uses dot product distance; otherwise uses L2 distance |
| `ignore_index` | `int` | `-1` | Index to ignore during loss calculation |

Sources: [model/nnshot.py:11-14]()

The NNShot model provides a straightforward instance-based approach to few-shot NER that directly compares query tokens to support examples, making it interpretable and effective for scenarios where maintaining individual support examples is beneficial over creating class prototypes.

---

# Page: Structured Prediction

# Structured Prediction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [util/viterbi.py](util/viterbi.py)

</details>



This document explains the structured prediction capabilities in Few-NERD, specifically focusing on the Viterbi decoding implementation used by the StructShot model to incorporate sequential dependencies in few-shot named entity recognition. For information about the base NNShot model that StructShot extends, see [Nearest Neighbor Shot](#5.2). For details about the overall model architecture, see [Framework Architecture](#4.1).

## Overview

Structured prediction in Few-NERD enables sequence-aware entity recognition by modeling transition probabilities between entity tags. This approach addresses the limitation of independent token classification by considering the sequential nature of named entities through Conditional Random Field (CRF)-like decoding.

The implementation centers around the `ViterbiDecoder` class in [util/viterbi.py](), which provides generalized Viterbi decoding for few-shot NER tasks. The decoder works with a simplified BIO-like tag scheme where entities are represented as I-X tags, with special handling for START and O (outside) states.

## ViterbiDecoder Architecture

The following diagram illustrates the core components of the ViterbiDecoder system:

```mermaid
graph TB
    subgraph "ViterbiDecoder Class"
        INIT["__init__()"]
        PROJECT["project_target_transitions()"]
        FORWARD["forward()"]
        VITERBI["viterbi()"]
    end
    
    subgraph "State Definitions"
        START["START_ID = 0"]
        O["O_ID = 1"]
        I_TAGS["I-X tags (2 to n_tag-1)"]
    end
    
    subgraph "Transition Parameters"
        S_O["s_o: START → O"]
        S_I["s_i: START → I-X"]
        O_O["o_o: O → O"]
        O_I["o_i: O → I-X"]
        I_O["i_o: I-X → O"]
        I_I["i_i: I-X → I-X (same)"]
        X_Y["x_y: I-X → I-Y (different)"]
    end
    
    subgraph "Processing Pipeline"
        EMISSIONS["Emission Scores"]
        TRANSITIONS["Transition Matrix"]
        FEATURES["CRF Features"]
        DECODE["Viterbi Decoding"]
        SEQUENCE["Tag Sequence"]
    end
    
    INIT --> PROJECT
    PROJECT --> TRANSITIONS
    FORWARD --> FEATURES
    VITERBI --> DECODE
    
    START --> PROJECT
    O --> PROJECT
    I_TAGS --> PROJECT
    
    S_O --> PROJECT
    S_I --> PROJECT
    O_O --> PROJECT
    O_I --> PROJECT
    I_O --> PROJECT
    I_I --> PROJECT
    X_Y --> PROJECT
    
    EMISSIONS --> FORWARD
    TRANSITIONS --> FORWARD
    FEATURES --> VITERBI
    DECODE --> SEQUENCE
```

Sources: [util/viterbi.py:1-105]()

## Transition Model

The ViterbiDecoder implements a sophisticated transition model that balances few-shot learning constraints with sequence structure. The transition matrix is constructed using seven abstract transition parameters:

| Parameter | Description | Application |
|-----------|-------------|-------------|
| `s_o` | START to O transition | [util/viterbi.py:31]() |
| `s_i` | START to I-X transitions | [util/viterbi.py:33]() |
| `o_o` | O to O transition | [util/viterbi.py:35]() |
| `o_i` | O to I-X transitions | [util/viterbi.py:37]() |
| `i_o` | I-X to O transitions | [util/viterbi.py:39]() |
| `i_i` | I-X to I-X same-type transitions | [util/viterbi.py:25]() |
| `x_y` | I-X to I-Y different-type transitions | [util/viterbi.py:27-28]() |

The `project_target_transitions` method constructs the full transition matrix by combining these parameters with appropriate normalization and temperature scaling through parameter `tau`.

## Viterbi Decoding Process

The following diagram shows the dynamic programming approach used in Viterbi decoding:

```mermaid
graph TB
    subgraph "Input Processing"
        SCORES["Emission Scores<br/>(batch_size, sentence_len, ntags)"]
        TRANSITIONS["Transition Matrix<br/>(ntags, ntags)"]
    end
    
    subgraph "Feature Computation"
        EXPAND["Expand Transitions<br/>(batch_size, sentence_len, ntags, ntags)"]
        EMISSION_EXPAND["Expand Emissions<br/>(batch_size, sentence_len, ntags, ntags)"]
        FEATURES["CRF Features<br/>transitions + emissions"]
    end
    
    subgraph "Forward Pass"
        INIT_DELTA["Initialize δ₀<br/>features[:, 0, START_ID, :]"]
        DELTA_T["Calculate δₜ<br/>max(fₜ + δₜ₋₁)"]
        DELTAS["Store All δₜ"]
    end
    
    subgraph "Backward Pass"
        ARGMAX_FINAL["argmax(δₜ₋₁)"]
        BACKTRACK["Backtrack<br/>argmax(f_prev + δₜ)"]
        SEQUENCE["Final Tag Sequence"]
    end
    
    SCORES --> EXPAND
    TRANSITIONS --> EXPAND
    SCORES --> EMISSION_EXPAND
    EXPAND --> FEATURES
    EMISSION_EXPAND --> FEATURES
    
    FEATURES --> INIT_DELTA
    INIT_DELTA --> DELTA_T
    DELTA_T --> DELTAS
    DELTAS --> ARGMAX_FINAL
    ARGMAX_FINAL --> BACKTRACK
    BACKTRACK --> SEQUENCE
```

Sources: [util/viterbi.py:54-105]()

## Implementation Details

### Forward Method

The `forward` method [util/viterbi.py:54-74]() creates CRF features by combining transition and emission scores:

```python
def forward(self, scores: torch.Tensor) -> torch.Tensor:
    # Expand transitions: (batch_size, sentence_len, ntags, ntags)
    transitions = self.transitions.expand(batch_size, sentence_len, -1, -1)
    # Expand emissions to match transition dimensions
    emissions = scores.unsqueeze(2).expand_as(transitions)
    # Combine transition and emission scores
    return transitions + emissions
```

### Viterbi Decoding

The `viterbi` static method [util/viterbi.py:76-105]() implements the classic Viterbi algorithm:

1. **Initialization**: Set initial deltas from START state [util/viterbi.py:89]()
2. **Forward Pass**: Calculate delta values using dynamic programming [util/viterbi.py:93-96]()
3. **Backward Pass**: Trace back the most probable path [util/viterbi.py:99-104]()

### Transition Matrix Construction

The transition matrix construction in `project_target_transitions` [util/viterbi.py:22-52]() involves:

1. **Base Matrix**: Identity matrix scaled by `i_i` for same-type transitions
2. **Cross-Type Transitions**: Uniform distribution scaled by `x_y` for different entity types
3. **Special States**: Explicit handling of START and O state transitions
4. **Normalization**: Temperature scaling with `tau` parameter and probability normalization
5. **Log Space**: Convert to log probabilities for numerical stability

## Integration with StructShot

The ViterbiDecoder integrates with the StructShot model to provide structured prediction capabilities. The decoder operates on emission scores produced by the base NNShot model, applying sequence-level constraints to improve entity boundary detection and consistency.

The tau parameter controls the "sharpness" of the transition distributions, allowing the model to balance between strict sequence constraints and flexibility in few-shot scenarios where entity patterns may vary significantly from the support set.

Sources: [util/viterbi.py:1-105]()

---

# Page: Training and Evaluation

# Training and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [run_supervised.py](run_supervised.py)
- [train_demo.py](train_demo.py)
- [util/metric.py](util/metric.py)

</details>



This page documents the training and evaluation procedures for the Few-NERD system, covering both few-shot learning and supervised training approaches. The system provides two main training pathways: few-shot learning via episodic training for N-way K-shot scenarios, and traditional supervised learning for standard NER tasks.

For information about the specific model architectures used during training, see [Models](#5). For details about data preparation and episode sampling, see [Data Management](#3).

## Training Workflow Overview

The Few-NERD system supports two distinct training workflows that share common evaluation infrastructure but differ in their data handling and learning approaches.

### Training Pipeline Architecture

```mermaid
graph TB
    subgraph "Few-shot Training Path"
        TRAIN_DEMO["train_demo.py:main()"]
        FSNF["FewShotNERFramework"]
        EPISODE_LOADER["get_loader() with N-way K-shot"]
        FS_MODELS["Proto/NNShot/StructShot Models"]
    end
    
    subgraph "Supervised Training Path"
        RUN_SUP["run_supervised.py:main()"]
        BERT_MODEL["BertForTokenClassification"]
        STANDARD_LOADER["load_and_cache_examples()"]
        SUP_TRAIN["train() function"]
    end
    
    subgraph "Shared Evaluation"
        METRICS["Metrics class"]
        ENTITY_EVAL["metrics_by_entity()"]
        ERROR_ANALYSIS["Type error analysis"]
    end
    
    subgraph "Data Sources"
        RAW_DATA["Raw text files (train.txt, dev.txt, test.txt)"]
        EPISODE_DATA["Pre-sampled episodes (train_N_K.jsonl)"]
    end
    
    RAW_DATA --> EPISODE_LOADER
    EPISODE_DATA --> EPISODE_LOADER
    RAW_DATA --> STANDARD_LOADER
    
    TRAIN_DEMO --> FSNF
    EPISODE_LOADER --> FSNF
    FSNF --> FS_MODELS
    
    RUN_SUP --> SUP_TRAIN
    STANDARD_LOADER --> SUP_TRAIN
    SUP_TRAIN --> BERT_MODEL
    
    FS_MODELS --> METRICS
    BERT_MODEL --> METRICS
    METRICS --> ENTITY_EVAL
    METRICS --> ERROR_ANALYSIS
```

Sources: [train_demo.py:24-186](), [run_supervised.py:307-519](), [util/metric.py:1-146]()

## Few-shot Training

Few-shot training is orchestrated by the `train_demo.py` script, which implements episodic training for N-way K-shot scenarios. The training process uses the `FewShotNERFramework` to coordinate model training, validation, and testing.

### Command Line Configuration

The training script accepts extensive command-line arguments to configure the few-shot learning setup:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--mode` | `inter` | Training mode: `inter`, `intra`, or `supervised` |
| `--N` | `2` | N-way: number of entity classes per episode |
| `--K` | `2` | K-shot: number of support examples per class |
| `--Q` | `3` | Number of query examples per class |
| `--model` | `proto` | Model type: `proto`, `nnshot`, or `structshot` |
| `--batch_size` | `4` | Batch size for training |
| `--train_iter` | `600` | Number of training iterations |
| `--lr` | `1e-4` | Learning rate |

Sources: [train_demo.py:25-87]()

### Model Selection and Initialization

The training script supports three model architectures, each with specific initialization requirements:

```mermaid
graph TB
    subgraph "Model Selection Logic"
        MODEL_ARG["--model argument"]
        PROTO_CHECK["model == 'proto'"]
        NN_CHECK["model == 'nnshot'"]
        STRUCT_CHECK["model == 'structshot'"]
    end
    
    subgraph "Model Instantiation"
        PROTO_INIT["Proto(word_encoder, dot=opt.dot)"]
        NN_INIT["NNShot(word_encoder, dot=opt.dot)"]
        STRUCT_INIT["NNShot + viterbi=True"]
    end
    
    subgraph "Framework Configuration"
        STANDARD_FRAMEWORK["FewShotNERFramework(train_loader, val_loader, test_loader)"]
        VITERBI_FRAMEWORK["FewShotNERFramework(..., viterbi=True, tau=opt.tau)"]
    end
    
    MODEL_ARG --> PROTO_CHECK
    MODEL_ARG --> NN_CHECK
    MODEL_ARG --> STRUCT_CHECK
    
    PROTO_CHECK --> PROTO_INIT
    NN_CHECK --> NN_INIT
    STRUCT_CHECK --> STRUCT_INIT
    
    PROTO_INIT --> STANDARD_FRAMEWORK
    NN_INIT --> STANDARD_FRAMEWORK
    STRUCT_INIT --> VITERBI_FRAMEWORK
```

Sources: [train_demo.py:141-154]()

### Training Execution Flow

The training process follows a structured workflow managed by the `FewShotNERFramework`:

```mermaid
graph TB
    subgraph "Training Preparation"
        SEED_SET["set_seed(opt.seed)"]
        ENCODER_INIT["BERTWordEncoder(pretrain_ckpt)"]
        DATA_LOAD["get_loader() for train/val/test"]
        MODEL_INIT["Model initialization"]
    end
    
    subgraph "Training Loop"
        FRAMEWORK_TRAIN["framework.train()"]
        VAL_STEP["Validation every val_step"]
        CHECKPOINT_SAVE["Save checkpoint"]
        WARMUP["Warmup: 10% of train_iter"]
    end
    
    subgraph "Final Evaluation"
        FRAMEWORK_EVAL["framework.eval()"]
        METRICS_CALC["precision, recall, f1"]
        ERROR_ANALYSIS["fp, fn, within, outer"]
    end
    
    SEED_SET --> ENCODER_INIT
    ENCODER_INIT --> DATA_LOAD
    DATA_LOAD --> MODEL_INIT
    MODEL_INIT --> FRAMEWORK_TRAIN
    
    FRAMEWORK_TRAIN --> VAL_STEP
    VAL_STEP --> CHECKPOINT_SAVE
    CHECKPOINT_SAVE --> FRAMEWORK_EVAL
    
    FRAMEWORK_EVAL --> METRICS_CALC
    METRICS_CALC --> ERROR_ANALYSIS
```

Sources: [train_demo.py:102-183]()

## Supervised Training

Supervised training uses the `run_supervised.py` script, which implements traditional NER training with BERT-based models. This approach follows standard supervised learning practices rather than episodic training.

### Supervised Training Configuration

The supervised training script requires different parameters focused on traditional training settings:

| Parameter | Description |
|-----------|-------------|
| `--data_dir` | Directory containing train.txt, dev.txt, test.txt |
| `--model_type` | Model type (typically "bert") |
| `--model_name_or_path` | Pre-trained model path or name |
| `--output_dir` | Output directory for checkpoints |
| `--num_train_epochs` | Number of training epochs |
| `--per_gpu_train_batch_size` | Batch size per GPU |
| `--learning_rate` | Learning rate for AdamW optimizer |

Sources: [run_supervised.py:310-388]()

### Supervised Training Pipeline

```mermaid
graph TB
    subgraph "Data Processing"
        READ_EXAMPLES["read_examples_from_file()"]
        CONVERT_FEATURES["convert_examples_to_features()"]
        TENSOR_DATASET["TensorDataset creation"]
        CACHE_FEATURES["Cached features file"]
    end
    
    subgraph "Model Setup"
        BERT_CONFIG["BertConfig.from_pretrained()"]
        BERT_MODEL["BertForTokenClassification"]
        OPTIMIZER["AdamW optimizer"]
        SCHEDULER["Linear warmup scheduler"]
    end
    
    subgraph "Training Loop"
        TRAIN_FUNC["train() function"]
        FORWARD_PASS["model(**inputs)"]
        LOSS_CALC["CrossEntropyLoss"]
        BACKWARD_PASS["loss.backward()"]
        EVAL_DURING["evaluate() during training"]
    end
    
    READ_EXAMPLES --> CONVERT_FEATURES
    CONVERT_FEATURES --> TENSOR_DATASET
    TENSOR_DATASET --> CACHE_FEATURES
    
    BERT_CONFIG --> BERT_MODEL
    BERT_MODEL --> OPTIMIZER
    OPTIMIZER --> SCHEDULER
    
    SCHEDULER --> TRAIN_FUNC
    TRAIN_FUNC --> FORWARD_PASS
    FORWARD_PASS --> LOSS_CALC
    LOSS_CALC --> BACKWARD_PASS
    BACKWARD_PASS --> EVAL_DURING
```

Sources: [run_supervised.py:59-191](), [run_supervised.py:262-304]()

### Model Training and Checkpointing

The supervised training function implements standard PyTorch training patterns with checkpoint management:

```mermaid
graph TB
    subgraph "Training Configuration"
        BATCH_SIZE["args.train_batch_size"]
        TOTAL_STEPS["t_total calculation"]
        GRAD_ACCUM["gradient_accumulation_steps"]
        FP16_SETUP["Mixed precision with apex"]
    end
    
    subgraph "Training Execution"
        EPOCH_LOOP["for epoch in range(num_train_epochs)"]
        BATCH_LOOP["for batch in train_dataloader"]
        LOSS_BACKWARD["loss.backward()"]
        OPTIMIZER_STEP["optimizer.step()"]
        SCHEDULER_STEP["scheduler.step()"]
    end
    
    subgraph "Checkpoint Management"
        BEST_METRIC["Track best F1 score"]
        SAVE_BEST["Save checkpoint-best"]
        SAVE_STEPS["Save every save_steps"]
        EVAL_STEPS["Evaluate every logging_steps"]
    end
    
    BATCH_SIZE --> TOTAL_STEPS
    TOTAL_STEPS --> GRAD_ACCUM
    GRAD_ACCUM --> FP16_SETUP
    
    FP16_SETUP --> EPOCH_LOOP
    EPOCH_LOOP --> BATCH_LOOP
    BATCH_LOOP --> LOSS_BACKWARD
    LOSS_BACKWARD --> OPTIMIZER_STEP
    OPTIMIZER_STEP --> SCHEDULER_STEP
    
    SCHEDULER_STEP --> BEST_METRIC
    BEST_METRIC --> SAVE_BEST
    SAVE_BEST --> SAVE_STEPS
    SAVE_STEPS --> EVAL_STEPS
```

Sources: [run_supervised.py:112-190]()

## Evaluation Metrics

Both training approaches use entity-level evaluation metrics implemented in the `Metrics` class. The evaluation system provides comprehensive analysis including error categorization for fine-grained understanding of model performance.

### Entity-Level Metrics Computation

The `Metrics` class implements entity-level precision, recall, and F1 calculation:

```mermaid
graph TB
    subgraph "Span Detection"
        GET_SPANS["__get_class_span_dict__()"]
        CLASS_SPANS["Extract entity spans by class"]
        SPAN_POSITIONS["(start_pos, end_pos) tuples"]
    end
    
    subgraph "Count Calculation"
        PRED_CNT["__get_cnt__(pred_spans)"]
        LABEL_CNT["__get_cnt__(label_spans)"]
        CORRECT_CNT["__get_intersect_by_entity__()"]
    end
    
    subgraph "Metrics Calculation"
        PRECISION["correct_cnt / (pred_cnt + 1e-8)"]
        RECALL["correct_cnt / (label_cnt + 1e-8)"]
        F1["2 * precision * recall / (precision + recall)"]
    end
    
    GET_SPANS --> CLASS_SPANS
    CLASS_SPANS --> SPAN_POSITIONS
    
    SPAN_POSITIONS --> PRED_CNT
    SPAN_POSITIONS --> LABEL_CNT
    SPAN_POSITIONS --> CORRECT_CNT
    
    PRED_CNT --> PRECISION
    LABEL_CNT --> RECALL
    CORRECT_CNT --> PRECISION
    CORRECT_CNT --> RECALL
    
    PRECISION --> F1
    RECALL --> F1
```

Sources: [util/metric.py:10-49](), [util/metric.py:132-144]()

### Error Analysis Categories

The evaluation system provides detailed error analysis with four categories of prediction errors:

| Error Type | Description | Method |
|------------|-------------|---------|
| False Positive (fp) | Predicted entities that don't exist | Counted in overall metrics |
| False Negative (fn) | Missed entities that should be predicted | Counted in overall metrics |
| Within-type Error | Correct span and coarse type, wrong fine-grained type | `__get_wrong_within_span__()` |
| Outer-type Error | Correct span, wrong coarse type | `__get_wrong_outer_span__()` |

Sources: [util/metric.py:81-107]()

### Evaluation Integration

Both training systems integrate evaluation through different mechanisms but produce comparable metrics:

```mermaid
graph TB
    subgraph "Few-shot Evaluation"
        FS_EVAL["framework.eval()"]
        FS_ITER["test_iter iterations"]
        FS_METRICS["Return precision, recall, f1, fp, fn, within, outer"]
    end
    
    subgraph "Supervised Evaluation"
        SUP_EVAL["evaluate() function"]
        SUP_BATCH["Batch-wise evaluation"]
        SUP_METRICS["metrics_by_entity()"]
        SUP_SEQEVAL["seqeval compatibility"]
    end
    
    subgraph "Shared Metric Logic"
        ENTITY_SPANS["Entity span extraction"]
        COUNT_METRICS["Count correct/predicted/gold"]
        FINAL_SCORES["Precision/Recall/F1 calculation"]
    end
    
    FS_EVAL --> FS_ITER
    FS_ITER --> FS_METRICS
    
    SUP_EVAL --> SUP_BATCH
    SUP_BATCH --> SUP_METRICS
    SUP_METRICS --> SUP_SEQEVAL
    
    FS_METRICS --> ENTITY_SPANS
    SUP_SEQEVAL --> ENTITY_SPANS
    ENTITY_SPANS --> COUNT_METRICS
    COUNT_METRICS --> FINAL_SCORES
```

Sources: [train_demo.py:181-183](), [run_supervised.py:193-259](), [util/metric.py:132-144]()

---

# Page: Few-shot Training

# Few-shot Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train_demo.py](train_demo.py)

</details>



This page documents the few-shot training pipeline for the Few-NERD system, covering the main training script, command-line configuration, and training process orchestration. The few-shot training system supports N-way K-shot episodic learning across three benchmark modes (inter, intra, supervised) with multiple model architectures.

For supervised training workflows, see [Supervised Training](#6.2). For evaluation metrics and testing procedures, see [Evaluation Metrics](#6.3).

## Command-line Interface

The primary entry point for few-shot training is `train_demo.py`, which provides a comprehensive command-line interface for configuring training parameters, model selection, and data handling.

### Core Training Arguments

The training script accepts the following essential parameters:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--mode` | 'inter' | Training mode: 'inter', 'intra', or 'supervised' |
| `--trainN` | 2 | N-way for training episodes |
| `--N` | 2 | N-way for validation/test episodes |
| `--K` | 2 | K-shot (support examples per class) |
| `--Q` | 3 | Query examples per class |
| `--model` | 'proto' | Model architecture: 'proto', 'nnshot', or 'structshot' |
| `--batch_size` | 4 | Batch size for training |
| `--train_iter` | 600 | Number of training iterations |
| `--val_iter` | 100 | Number of validation iterations |
| `--test_iter` | 500 | Number of testing iterations |

### Training Configuration Flow

```mermaid
graph TB
    CLI["train_demo.py CLI Arguments"]
    
    subgraph "Mode Selection"
        MODE["--mode"]
        INTER["inter: Cross fine-grained types"]
        INTRA["intra: Cross coarse types"]
        SUPERVISED["supervised: Traditional NER"]
    end
    
    subgraph "Episode Configuration"
        N_WAY["--N (N-way)"]
        K_SHOT["--K (K-shot)"]
        Q_QUERY["--Q (Q-query)"]
        BATCH["--batch_size"]
    end
    
    subgraph "Model Selection"
        MODEL_ARG["--model"]
        PROTO["proto: Prototypical Networks"]
        NNSHOT["nnshot: Nearest Neighbor Shot"]
        STRUCTSHOT["structshot: StructShot with Viterbi"]
    end
    
    subgraph "Data Handling"
        SAMPLED["--use_sampled_data"]
        DYNAMIC["Dynamic Episode Generation"]
        PRESAMPLED["Pre-sampled Episodes"]
    end
    
    CLI --> MODE
    CLI --> N_WAY
    CLI --> K_SHOT
    CLI --> Q_QUERY
    CLI --> MODEL_ARG
    CLI --> SAMPLED
    
    MODE --> INTER
    MODE --> INTRA
    MODE --> SUPERVISED
    
    MODEL_ARG --> PROTO
    MODEL_ARG --> NNSHOT
    MODEL_ARG --> STRUCTSHOT
    
    SAMPLED --> DYNAMIC
    SAMPLED --> PRESAMPLED
```

Sources: [train_demo.py:25-87]()

## Training Modes

The system supports three distinct training modes, each targeting different few-shot learning scenarios:

### Inter Mode
Cross fine-grained entity types within the same coarse category. Example: training on PER-artist, PER-politician, then testing on PER-actor.

### Intra Mode  
Cross coarse entity types. Example: training on PERSON entities, then testing on LOCATION entities.

### Supervised Mode
Traditional NER training with random splits, used for comparison baselines.

The mode selection determines data paths and episode sampling strategies:

```mermaid
graph LR
    subgraph "Mode Configuration"
        MODE_SELECT["opt.mode"]
        DATA_PATH["Data Path Selection"]
        EPISODE_STRATEGY["Episode Strategy"]
    end
    
    subgraph "File Paths"
        INTER_PATH["data/inter/train.txt<br/>data/inter/dev.txt<br/>data/inter/test.txt"]
        INTRA_PATH["data/intra/train.txt<br/>data/intra/dev.txt<br/>data/intra/test.txt"]
        SUPERVISED_PATH["data/supervised/train.txt<br/>data/supervised/dev.txt<br/>data/supervised/test.txt"]
    end
    
    subgraph "Episode Data"
        EPISODE_PATH["data/episode-data/{mode}/<br/>train_{N}_{K}.jsonl<br/>dev_{N}_{K}.jsonl<br/>test_{N}_{K}.jsonl"]
    end
    
    MODE_SELECT --> DATA_PATH
    DATA_PATH --> INTER_PATH
    DATA_PATH --> INTRA_PATH
    DATA_PATH --> SUPERVISED_PATH
    
    MODE_SELECT --> EPISODE_STRATEGY
    EPISODE_STRATEGY --> EPISODE_PATH
```

Sources: [train_demo.py:111-126]()

## Model Initialization

The training script instantiates models based on the `--model` argument, with each model requiring specific configuration:

### Model Factory Pattern

```mermaid
graph TB
    MODEL_NAME["opt.model"]
    WORD_ENCODER["BERTWordEncoder"]
    
    subgraph "Model Instantiation"
        PROTO_INIT["Proto(word_encoder, dot=opt.dot, ignore_index=opt.ignore_index)"]
        NNSHOT_INIT["NNShot(word_encoder, dot=opt.dot, ignore_index=opt.ignore_index)"]
        STRUCTSHOT_INIT["NNShot(word_encoder, dot=opt.dot, ignore_index=opt.ignore_index)"]
    end
    
    subgraph "Framework Configuration"
        STANDARD_FRAMEWORK["FewShotNERFramework(train_data_loader, val_data_loader, test_data_loader, use_sampled_data=opt.use_sampled_data)"]
        VITERBI_FRAMEWORK["FewShotNERFramework(..., N=opt.N, tau=opt.tau, train_fname=opt.train, viterbi=True, ...)"]
    end
    
    MODEL_NAME --> PROTO_INIT
    MODEL_NAME --> NNSHOT_INIT
    MODEL_NAME --> STRUCTSHOT_INIT
    
    WORD_ENCODER --> PROTO_INIT
    WORD_ENCODER --> NNSHOT_INIT
    WORD_ENCODER --> STRUCTSHOT_INIT
    
    PROTO_INIT --> STANDARD_FRAMEWORK
    NNSHOT_INIT --> STANDARD_FRAMEWORK
    STRUCTSHOT_INIT --> VITERBI_FRAMEWORK
```

Sources: [train_demo.py:141-154]()

## Data Handling Options

The system provides two data handling modes:

### Dynamic Episode Generation
- Uses raw text files and generates episodes on-the-fly
- Controlled by `FewshotSampler` for random episode sampling
- Suitable for experimentation with different N-way K-shot configurations

### Pre-sampled Episodes
- Uses pre-generated episode files in JSONL format
- Activated with `--use_sampled_data` flag
- Ensures reproducible results across runs
- Files follow naming pattern: `{mode}/train_{N}_{K}.jsonl`

## Training Process Flow

The complete training workflow orchestrates multiple components:

```mermaid
graph TB
    START["main()"]
    
    subgraph "Initialization"
        SEED["set_seed(opt.seed)"]
        ENCODER_INIT["BERTWordEncoder(pretrain_ckpt)"]
        TOKENIZER_INIT["BertTokenizer.from_pretrained('bert-base-uncased')"]
    end
    
    subgraph "Data Loading"
        DATA_CHECK["Check data files existence"]
        DOWNLOAD["os.system('bash data/download.sh')"]
        LOADER_TRAIN["get_loader(opt.train, tokenizer, N=trainN, K=K, Q=Q, ...)"]
        LOADER_VAL["get_loader(opt.dev, tokenizer, N=N, K=K, Q=Q, ...)"]
        LOADER_TEST["get_loader(opt.test, tokenizer, N=N, K=K, Q=Q, ...)"]
    end
    
    subgraph "Model Setup"
        MODEL_INIT["Model instantiation (Proto/NNShot/StructShot)"]
        FRAMEWORK_INIT["FewShotNERFramework initialization"]
        CUDA_SETUP["model.cuda() if available"]
    end
    
    subgraph "Training"
        TRAINING["framework.train(model, prefix, load_ckpt, save_ckpt, ...)"]
        EVALUATION["framework.eval(model, opt.test_iter, ckpt=ckpt)"]
    end
    
    START --> SEED
    SEED --> ENCODER_INIT
    ENCODER_INIT --> TOKENIZER_INIT
    TOKENIZER_INIT --> DATA_CHECK
    DATA_CHECK --> DOWNLOAD
    DOWNLOAD --> LOADER_TRAIN
    LOADER_TRAIN --> LOADER_VAL
    LOADER_VAL --> LOADER_TEST
    LOADER_TEST --> MODEL_INIT
    MODEL_INIT --> FRAMEWORK_INIT
    FRAMEWORK_INIT --> CUDA_SETUP
    CUDA_SETUP --> TRAINING
    TRAINING --> EVALUATION
```

Sources: [train_demo.py:24-186]()

## Key Components Integration

The training script integrates several core components:

### BERTWordEncoder
- Provides contextualized word embeddings
- Initialized with `bert-base-uncased` or custom checkpoint
- Shared across all model architectures

### Data Loaders
- Handle tokenization and batch preparation
- Support both dynamic and pre-sampled episode generation
- Configure N-way K-shot Q-query parameters

### FewShotNERFramework
- Orchestrates training loops and evaluation
- Manages checkpointing and learning rate scheduling
- Supports mixed precision training with `--fp16`

### Model-specific Parameters

| Model | Special Parameters | Description |
|-------|-------------------|-------------|
| Proto | `--dot` | Use dot product instead of L2 distance |
| NNShot | `--dot` | Use dot product distance metric |
| StructShot | `--tau` | Re-normalization parameter for transition probabilities |

## Training Configuration Example

```bash
python train_demo.py \
    --mode inter \
    --trainN 5 --N 5 --K 1 --Q 1 \
    --model proto \
    --batch_size 4 \
    --train_iter 1000 \
    --val_iter 100 \
    --test_iter 500 \
    --lr 1e-4 \
    --fp16 \
    --seed 42
```

This configuration runs 5-way 1-shot training using Prototypical Networks on the inter-domain benchmark with mixed precision training enabled.

Sources: [train_demo.py:97-183]()

---

# Page: Supervised Training

# Supervised Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [run_supervised.py](run_supervised.py)
- [run_supervised.sh](run_supervised.sh)
- [util/supervised_util.py](util/supervised_util.py)

</details>



This document covers the supervised training pipeline for traditional Named Entity Recognition (NER) in the Few-NERD repository. The supervised training mode performs standard sequence labeling using BERT-based models, in contrast to the few-shot learning approaches covered in [Few-shot Training](#6.1).

The supervised training pipeline provides a baseline implementation for comparison with few-shot methods and enables traditional NER training on the Few-NERD dataset using the full training set rather than N-way K-shot episodes.

## Training Pipeline Architecture

The supervised training system consists of three main components that work together to provide a complete training and evaluation pipeline:

```mermaid
graph TD
    subgraph "Entry Points"
        SHELL["run_supervised.sh<br/>Shell Script"]
        PYTHON["run_supervised.py<br/>Main Script"]
    end
    
    subgraph "Data Processing"
        UTIL["supervised_util.py<br/>Data Utilities"]
        EXAMPLES["InputExample<br/>Raw Data"]
        FEATURES["InputFeatures<br/>BERT Features"]
    end
    
    subgraph "Model Components"
        BERT["BertForTokenClassification<br/>HuggingFace Model"]
        TOKENIZER["BertTokenizer<br/>Tokenization"]
        CONFIG["BertConfig<br/>Model Configuration"]
    end
    
    subgraph "Training Infrastructure"
        OPTIMIZER["AdamW<br/>Optimizer"]
        SCHEDULER["LinearSchedule<br/>Learning Rate"]
        METRICS["Entity Metrics<br/>P/R/F1"]
    end
    
    SHELL --> PYTHON
    PYTHON --> UTIL
    PYTHON --> BERT
    UTIL --> EXAMPLES
    EXAMPLES --> FEATURES
    FEATURES --> BERT
    BERT --> TOKENIZER
    BERT --> CONFIG
    PYTHON --> OPTIMIZER
    PYTHON --> SCHEDULER
    PYTHON --> METRICS
```

Sources: [run_supervised.py:1-520](), [run_supervised.sh:1-19](), [util/supervised_util.py:1-216]()

## Data Format and Processing

The supervised training pipeline processes CoNLL-style data files where each line contains a token and its corresponding label, separated by tabs. The data processing involves several transformation steps:

```mermaid
graph LR
    subgraph "Input Data"
        RAW["train.txt<br/>dev.txt<br/>test.txt"]
        LABELS["labels.txt<br/>Label Definitions"]
    end
    
    subgraph "Processing Pipeline"
        READ["read_examples_from_file()<br/>Parse CoNLL Format"]
        CONVERT["convert_examples_to_features()<br/>BERT Tokenization"]
        CACHE["Cached Features<br/>TensorDataset"]
    end
    
    subgraph "Data Structures"
        EXAMPLE["InputExample<br/>guid, words, labels"]
        FEATURE["InputFeatures<br/>input_ids, masks, segments"]
        DATASET["TensorDataset<br/>PyTorch Tensors"]
    end
    
    RAW --> READ
    LABELS --> READ
    READ --> EXAMPLE
    EXAMPLE --> CONVERT
    CONVERT --> FEATURE
    FEATURE --> CACHE
    CACHE --> DATASET
```

Sources: [util/supervised_util.py:54-83](), [util/supervised_util.py:86-203](), [run_supervised.py:262-304]()

### Data Structure Classes

The data processing pipeline uses two main classes to represent examples and features:

| Class | Purpose | Key Attributes |
|-------|---------|----------------|
| `InputExample` | Raw training example | `guid`, `words`, `labels` |
| `InputFeatures` | BERT-ready features | `input_ids`, `input_mask`, `segment_ids`, `label_ids` |

The `InputExample` class stores the original tokens and labels, while `InputFeatures` contains the processed data ready for BERT input, including tokenized input IDs, attention masks, and segment IDs.

Sources: [util/supervised_util.py:27-42](), [util/supervised_util.py:44-51]()

## Training Process

The training process follows a standard supervised learning approach with support for distributed training, mixed precision, and advanced optimization techniques:

```mermaid
graph TB
    subgraph "Training Setup"
        ARGS["Command Line Arguments<br/>Hyperparameters"]
        MODEL["BertForTokenClassification<br/>Load Pretrained"]
        DATA["TensorDataset<br/>Training Data"]
    end
    
    subgraph "Training Loop"
        EPOCH["Epoch Iterator<br/>Multiple Epochs"]
        BATCH["Batch Iterator<br/>DataLoader"]
        FORWARD["Forward Pass<br/>Model Outputs"]
        LOSS["CrossEntropyLoss<br/>Token Classification"]
        BACKWARD["Backward Pass<br/>Gradient Computation"]
        UPDATE["Parameter Update<br/>AdamW + Scheduler"]
    end
    
    subgraph "Evaluation"
        EVAL["evaluate()<br/>Validation Set"]
        METRICS_CALC["Entity Metrics<br/>P/R/F1 Calculation"]
        CHECKPOINT["Save Best Model<br/>checkpoint-best"]
    end
    
    ARGS --> MODEL
    MODEL --> DATA
    DATA --> EPOCH
    EPOCH --> BATCH
    BATCH --> FORWARD
    FORWARD --> LOSS
    LOSS --> BACKWARD
    BACKWARD --> UPDATE
    UPDATE --> EVAL
    EVAL --> METRICS_CALC
    METRICS_CALC --> CHECKPOINT
```

Sources: [run_supervised.py:59-190](), [run_supervised.py:193-259](), [run_supervised.py:447-466]()

### Training Function Parameters

The `train()` function manages the complete training process with the following key parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `args` | `argparse.Namespace` | Configuration arguments |
| `train_dataset` | `TensorDataset` | Training data |
| `model` | `BertForTokenClassification` | BERT model |
| `tokenizer` | `BertTokenizer` | Tokenizer instance |
| `labels` | `List[str]` | Entity labels |
| `pad_token_label_id` | `int` | Padding label ID |

Sources: [run_supervised.py:59-60]()

## Configuration and Parameters

The supervised training script accepts numerous command-line arguments for configuration. The shell script `run_supervised.sh` provides a working example configuration:

### Key Configuration Parameters

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `--data_dir` | `./data/supervised` | Directory containing train/dev/test files |
| `--model_name_or_path` | `bert-base-uncased` | Pretrained BERT model |
| `--max_seq_length` | `128` | Maximum sequence length |
| `--per_gpu_train_batch_size` | `16` | Training batch size per GPU |
| `--learning_rate` | `5e-5` | Initial learning rate |
| `--num_train_epochs` | `3.0` | Number of training epochs |
| `--max_steps` | `20000` | Maximum training steps |

Sources: [run_supervised.sh:1-19](), [run_supervised.py:308-388]()

### Model Classes Configuration

The script supports different model architectures through the `MODEL_CLASSES` dictionary:

```python
MODEL_CLASSES = {
    "bert": (BertConfig, BertForTokenClassification, BertTokenizer),
}
```

Sources: [run_supervised.py:46-48]()

## Evaluation and Prediction

The evaluation pipeline processes validation and test datasets to compute entity-level metrics using the same data processing pipeline as training:

```mermaid
graph LR
    subgraph "Evaluation Process"
        LOAD["load_and_cache_examples()<br/>Load Eval Data"]
        PREDICT["Model Inference<br/>Logits Generation"]
        DECODE["Argmax Decoding<br/>Label Prediction"]
    end
    
    subgraph "Metrics Calculation"
        CONVERT_LABELS["Convert to Labels<br/>ID to String"]
        ENTITY_METRICS["Entity Metrics<br/>P/R/F1 by Entity"]
        RESULTS["Results Dictionary<br/>Final Scores"]
    end
    
    subgraph "Output"
        SAVE_RESULTS["Save Results<br/>eval_results.txt"]
        SAVE_PREDICTIONS["Save Predictions<br/>test_predictions.txt"]
    end
    
    LOAD --> PREDICT
    PREDICT --> DECODE
    DECODE --> CONVERT_LABELS
    CONVERT_LABELS --> ENTITY_METRICS
    ENTITY_METRICS --> RESULTS
    RESULTS --> SAVE_RESULTS
    RESULTS --> SAVE_PREDICTIONS
```

Sources: [run_supervised.py:193-259](), [run_supervised.py:467-514]()

### Evaluation Metrics

The evaluation uses entity-level metrics calculated by the `Metrics` class from `util.metric`. The system computes:

- **Precision**: Percentage of predicted entities that are correct
- **Recall**: Percentage of actual entities that are predicted
- **F1 Score**: Harmonic mean of precision and recall

The `evaluate()` function returns both numerical results and prediction lists for further analysis.

Sources: [run_supervised.py:247-253](), [util/metric.py]()

## Usage Examples

### Basic Training

To run supervised training with default parameters:

```bash
bash run_supervised.sh
```

### Custom Training Configuration

To run training with custom parameters:

```bash
python3 run_supervised.py \
    --data_dir ./data/supervised \
    --model_type bert \
    --model_name_or_path bert-base-uncased \
    --output_dir ./output/supervised \
    --do_train \
    --do_eval \
    --do_predict
```

Sources: [run_supervised.sh:1-19](), [run_supervised.py:307-519]()

---

# Page: Evaluation Metrics

# Evaluation Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [util/metric.py](util/metric.py)

</details>



This document explains the entity-level evaluation metrics system used in the Few-NERD framework. The evaluation system provides precision, recall, and F1 scores for Named Entity Recognition tasks, along with detailed error analysis capabilities for understanding model performance across different entity types and spans.

For information about the training pipeline that produces predictions to be evaluated, see [Training and Evaluation](#6). For details about the models that generate these predictions, see [Models](#5).

## Entity-Level Evaluation Approach

The Few-NERD evaluation system uses entity-level metrics rather than token-level metrics. This approach evaluates complete entity spans, requiring both correct boundary detection and correct entity type classification for a prediction to be considered correct.

The core evaluation logic is implemented in the `Metrics` class in [util/metric.py:1-146](). The class provides methods for:

- Converting predictions to entity spans
- Calculating precision, recall, and F1 scores
- Performing detailed error analysis
- Handling both numeric and string label formats

```mermaid
graph TB
    subgraph "Input Processing"
        PRED["Predictions<br/>(Model Output)"]
        LABEL["Ground Truth<br/>(Gold Labels)"]
    end
    
    subgraph "Span Extraction"
        PRED_SPAN["__get_class_span_dict__<br/>(Predicted Entities)"]
        LABEL_SPAN["__get_class_span_dict__<br/>(True Entities)"]
    end
    
    subgraph "Metric Calculation"
        INTERSECT["__get_intersect_by_entity__<br/>(Correct Predictions)"]
        CNT_PRED["__get_cnt__<br/>(Total Predictions)"]
        CNT_LABEL["__get_cnt__<br/>(Total True Entities)"]
    end
    
    subgraph "Final Metrics"
        PRECISION["Precision = Correct / Predicted"]
        RECALL["Recall = Correct / True"]
        F1["F1 = 2 * P * R / (P + R)"]
    end
    
    PRED --> PRED_SPAN
    LABEL --> LABEL_SPAN
    
    PRED_SPAN --> INTERSECT
    LABEL_SPAN --> INTERSECT
    PRED_SPAN --> CNT_PRED
    LABEL_SPAN --> CNT_LABEL
    
    INTERSECT --> PRECISION
    INTERSECT --> RECALL
    CNT_PRED --> PRECISION
    CNT_LABEL --> RECALL
    PRECISION --> F1
    RECALL --> F1
```

**Sources:** [util/metric.py:1-146]()

## Span-Based Entity Recognition

The evaluation system converts sequential predictions into entity spans using the `__get_class_span_dict__` method. This method handles both numeric labels (for internal processing) and string labels (for human-readable output).

```mermaid
graph LR
    subgraph "Input Formats"
        NUMERIC["Numeric Labels<br/>[0, 1, 1, 2, 2, 0]"]
        STRING["String Labels<br/>['O', 'PER', 'PER', 'LOC', 'LOC', 'O']"]
    end
    
    subgraph "Span Detection Logic"
        SCAN["Sequential Scanning<br/>__get_class_span_dict__"]
        EXTRACT["Entity Extraction<br/>Continuous Same Labels"]
    end
    
    subgraph "Output Structure"
        SPANS["Class Span Dictionary<br/>{label: [(start, end), ...]}"]
        EXAMPLE["Example Output<br/>{1: [(1, 3)], 2: [(3, 5)]}"]
    end
    
    NUMERIC --> SCAN
    STRING --> SCAN
    SCAN --> EXTRACT
    EXTRACT --> SPANS
    SPANS --> EXAMPLE
```

The span extraction logic works by:
1. Scanning through the label sequence sequentially
2. Identifying the start of each entity (non-O or non-zero label)
3. Continuing until the label changes, marking the end position
4. Storing each entity as a (start, end) tuple grouped by label

**Sources:** [util/metric.py:10-49]()

## Precision, Recall, and F1 Calculation

The core metric calculation follows standard entity-level evaluation procedures. The `metrics_by_entity` method [util/metric.py:132-144]() computes metrics across multiple predictions by:

| Metric | Formula | Description |
|--------|---------|-------------|
| Precision | `correct_cnt / (pred_cnt + 1e-8)` | Fraction of predicted entities that are correct |
| Recall | `correct_cnt / (label_cnt + 1e-8)` | Fraction of true entities that are correctly predicted |
| F1 Score | `2 * precision * recall / (precision + recall)` | Harmonic mean of precision and recall |

The system uses a small epsilon value (`1e-8`) to prevent division by zero in edge cases.

### Entity Matching Logic

An entity is considered correct if and only if:
- The span boundaries exactly match (same start and end positions)
- The entity type/label exactly matches

This strict matching is implemented in `__get_intersect_by_entity__` [util/metric.py:51-58](), which computes the intersection of predicted and true entity spans for each class.

**Sources:** [util/metric.py:51-67](), [util/metric.py:132-144]()

## Error Analysis Capabilities

The evaluation system provides detailed error analysis through specialized methods that categorize different types of prediction errors:

```mermaid
graph TB
    subgraph "Error Categories"
        CORRECT["Correct Predictions<br/>Exact span + type match"]
        WITHIN["Wrong Within-Type<br/>Correct span + coarse type<br/>Wrong fine-grained type"]
        OUTER["Wrong Outer-Type<br/>Correct span<br/>Wrong coarse type"]
        SPAN_ERR["Span Errors<br/>Wrong boundaries"]
    end
    
    subgraph "Analysis Methods"
        CORRECT_SPAN["__get_correct_span__<br/>Count correct spans"]
        WITHIN_SPAN["__get_wrong_within_span__<br/>Fine-grained type errors"]
        OUTER_SPAN["__get_wrong_outer_span__<br/>Coarse type errors"]
        TYPE_ERR["__get_type_error__<br/>Comprehensive error analysis"]
    end
    
    CORRECT --> CORRECT_SPAN
    WITHIN --> WITHIN_SPAN
    OUTER --> OUTER_SPAN
    SPAN_ERR --> TYPE_ERR
    
    CORRECT_SPAN --> TYPE_ERR
    WITHIN_SPAN --> TYPE_ERR
    OUTER_SPAN --> TYPE_ERR
```

### Hierarchical Error Analysis

The system supports hierarchical entity type analysis by splitting labels on the `-` character to distinguish between coarse and fine-grained types:

- **Within-type errors**: Predictions with correct span and coarse type but wrong fine-grained type (e.g., `person-actor` vs `person-politician`)
- **Outer-type errors**: Predictions with correct span but wrong coarse type (e.g., `person-actor` vs `location-city`)

This analysis is particularly useful for understanding Few-NERD's hierarchical entity taxonomy.

**Sources:** [util/metric.py:69-119]()

## Implementation Details

### Label Format Handling

The `Metrics` class handles two input formats:

1. **Numeric format**: Integer labels where 0 represents non-entity and positive integers represent entity types
2. **String format**: String labels where 'O' represents non-entity and other strings represent entity types

The `is_string` parameter in `__get_class_span_dict__` [util/metric.py:18]() controls the parsing logic.

### Batch Processing

The `metrics_by_entity` method processes batches of predictions by iterating through individual examples and accumulating counts:

```python
for i in range(len(pred)):
    p_cnt, l_cnt, c_cnt = self.metrics_by_entity_(pred[i], label[i])
    pred_cnt += p_cnt
    label_cnt += l_cnt
    correct_cnt += c_cnt
```

This approach allows for efficient evaluation across entire datasets while maintaining entity-level granularity.

**Sources:** [util/metric.py:132-144]()

## Integration with Framework

The `Metrics` class is integrated into the Few-NERD framework through the training and evaluation pipelines. The evaluation system is designed to work with:

- Different model architectures (Proto, NNShot, StructShot)
- Various few-shot scenarios (N-way K-shot)
- Both supervised and few-shot training modes

The consistent evaluation interface ensures comparable results across different experimental configurations.

**Sources:** [util/metric.py:1-146]()

---

# Page: Reference

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [SECURITY.md](SECURITY.md)

</details>



This document provides reference materials for the Few-NERD system, including licensing information, security policies, and development setup guidance. This material is intended for developers contributing to or deploying the Few-NERD codebase.

For information about system architecture and core components, see [Overview](#1). For training and evaluation procedures, see [Training and Evaluation](#6).

## License and Security

### Apache 2.0 License

The Few-NERD system is distributed under the Apache License, Version 2.0. This license permits use, reproduction, and distribution of the work with proper attribution, while providing patent protection and disclaiming warranties.

Key license terms include:
- **Redistribution**: You may reproduce and distribute copies in any medium, with or without modifications
- **Attribution**: You must retain copyright, patent, trademark, and attribution notices
- **Patent Grant**: Contributors grant patent licenses for their contributions
- **Disclaimer**: The work is provided "AS IS" without warranties of any kind

The complete license text is available in [`LICENSE`](LICENSE:1-202)().

### Security Policy

The project maintains a security policy for handling vulnerability reports. Currently supported versions for security updates are:

| Version | Supported |
|---------|-----------|
| 5.1.x   | ✅ |
| 5.0.x   | ❌ |
| 4.0.x   | ✅ |
| < 4.0   | ❌ |

Security vulnerabilities should be reported through the established channels as outlined in the security policy. The policy provides guidance on where to report vulnerabilities, expected response times, and the process for handling accepted or declined reports.

**Sources:** [`SECURITY.md`](SECURITY.md:1-22)(), [`LICENSE`](LICENSE:1-202)()

## Development Setup

### Version Control Configuration

The project uses Git for version control with comprehensive ignore patterns to exclude development artifacts and sensitive files. The `.gitignore` configuration manages several categories of exclusions:

```mermaid
graph TD
    subgraph "Version Control Management"
        GITIGNORE[".gitignore"]
        CUSTOM["Custom Exclusions"]
        PYTHON["Python Standard"]
        TOOLS["Development Tools"]
        DATA["Data Files"]
    end
    
    subgraph "Custom Project Exclusions"
        LOGS["*.log files"]
        CHECKPOINTS["checkpoint/ directory"]
        APEX["apex directory"]
        SLURM["*.slurm files"]
        DEPRECATED["*deprecated.py files"]
        OUTPUT["output/ directory"]
        DATADIR["data/* (except labels.txt)"]
        IGNORE["*ignore.py files"]
    end
    
    subgraph "Python Environment"
        PYCACHE["__pycache__/ directories"]
        PYCOMPILED["*.py[cod] files"]
        VENV["Virtual environments"]
        EGGS["*.egg-info/ directories"]
        COVERAGE["Coverage reports"]
    end
    
    subgraph "Development Tools"
        VSCODE[".vscode directory"]
        JUPYTER[".ipynb_checkpoints"]
        MYPY[".mypy_cache/"]
        PYTEST[".pytest_cache/"]
    end
    
    GITIGNORE --> CUSTOM
    GITIGNORE --> PYTHON
    GITIGNORE --> TOOLS
    GITIGNORE --> DATA
    
    CUSTOM --> LOGS
    CUSTOM --> CHECKPOINTS
    CUSTOM --> APEX
    CUSTOM --> SLURM
    CUSTOM --> DEPRECATED
    CUSTOM --> OUTPUT
    CUSTOM --> DATADIR
    CUSTOM --> IGNORE
    
    PYTHON --> PYCACHE
    PYTHON --> PYCOMPILED
    PYTHON --> VENV
    PYTHON --> EGGS
    PYTHON --> COVERAGE
    
    TOOLS --> VSCODE
    TOOLS --> JUPYTER
    TOOLS --> MYPY
    TOOLS --> PYTEST
```

### Development Environment Exclusions

The `.gitignore` file contains both standard Python exclusions and project-specific patterns:

**Project-Specific Exclusions:**
- `checkpoint/` - Model checkpoints and training state
- `data/*` - Dataset files (except `data/labels.txt`)
- `output/` - Generated output files
- `*.log` - Log files from training runs
- `*.slurm` - SLURM job files
- `apex` - NVIDIA Apex installation directory
- `*deprecated.py` - Deprecated code files
- `*ignore.py` - Temporary or ignored Python files

**Standard Python Exclusions:**
- `__pycache__/` and `*.py[cod]` - Python bytecode
- Virtual environment directories (`venv/`, `env/`, etc.)
- Package build artifacts (`build/`, `dist/`, `*.egg-info/`)
- Testing and coverage reports (`htmlcov/`, `.coverage`, `.pytest_cache/`)
- Documentation builds (`docs/_build/`)

### Development Workflow Structure

```mermaid
graph LR
    subgraph "Development Files"
        SOURCE["Source Code"]
        TESTS["Tests"]
        DOCS["Documentation"]
        CONFIG["Configuration"]
    end
    
    subgraph "Generated Artifacts"
        CHECKPOINTS["Model Checkpoints"]
        LOGS["Training Logs"]
        OUTPUT["Generated Output"]
        CACHE["Cache Files"]
    end
    
    subgraph "Version Control"
        TRACKED["Tracked Files"]
        IGNORED["Ignored Files"]
    end
    
    subgraph "Environment"
        VENV["Virtual Environment"]
        PACKAGES["Installed Packages"]
        APEX_INSTALL["APEX Installation"]
    end
    
    SOURCE --> TRACKED
    TESTS --> TRACKED
    DOCS --> TRACKED
    CONFIG --> TRACKED
    
    CHECKPOINTS --> IGNORED
    LOGS --> IGNORED
    OUTPUT --> IGNORED
    CACHE --> IGNORED
    
    VENV --> IGNORED
    PACKAGES --> IGNORED
    APEX_INSTALL --> IGNORED
    
    TRACKED --> VERSION_CONTROL["Git Repository"]
    IGNORED --> LOCAL_ONLY["Local Development"]
```

### File Organization Guidelines

The ignore patterns reflect the project's file organization strategy:

1. **Source Code**: All Python source files are tracked except those marked as deprecated or explicitly ignored
2. **Data Management**: Dataset files are excluded from version control due to size, with only the label definitions (`data/labels.txt`) being tracked
3. **Model Artifacts**: Training checkpoints and output files are excluded as they are generated during execution
4. **Development Tools**: IDE configurations and development tool caches are excluded to prevent conflicts between different development environments
5. **Execution Artifacts**: Log files, SLURM job files, and other execution artifacts are excluded as they are environment-specific

**Sources:** [`.gitignore`](gitignore:1-154)()

---

# Page: License and Security

# License and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [SECURITY.md](SECURITY.md)

</details>



This document covers the licensing terms and security policies for the Few-NERD repository. It provides reference information about the Apache 2.0 license under which the software is distributed and outlines the security vulnerability reporting procedures.

For information about development setup and configuration, see [Development Setup](#7.2).

## License Information

The Few-NERD repository is licensed under the Apache License 2.0, as specified in the [LICENSE]() file. This license provides broad permissions for use, modification, and distribution of the software while maintaining appropriate attribution requirements.

### Apache 2.0 License Terms

The Apache License 2.0 grants users the following permissions:

| Permission | Description |
|------------|-------------|
| **Use** | Use the software for any purpose |
| **Modify** | Create derivative works and modifications |
| **Distribute** | Distribute original and modified versions |
| **Patent Grant** | Access to any relevant patent claims |
| **Private Use** | Use in private/internal projects |
| **Commercial Use** | Use in commercial applications |

### Key License Obligations

When using or redistributing the Few-NERD software, you must comply with these requirements:

| Requirement | Details |
|-------------|---------|
| **License Notice** | Include a copy of the Apache 2.0 license text [LICENSE:94-95]() |
| **Attribution** | Retain copyright, patent, trademark, and attribution notices [LICENSE:100-103]() |
| **Modification Notice** | Mark any modified files with prominent change notices [LICENSE:97-98]() |
| **No Warranty** | Software is provided "AS IS" without warranties [LICENSE:143-151]() |

### License Structure

```mermaid
graph TB
    ApacheLicense["Apache License 2.0"]
    Definitions["Definitions Section"]
    CopyrightGrant["Copyright License Grant"]
    PatentGrant["Patent License Grant"]
    Redistribution["Redistribution Terms"]
    Contributions["Contribution Terms"]
    Trademarks["Trademark Restrictions"]
    Warranty["Warranty Disclaimer"]
    Liability["Liability Limitation"]
    
    ApacheLicense --> Definitions
    ApacheLicense --> CopyrightGrant
    ApacheLicense --> PatentGrant
    ApacheLicense --> Redistribution
    ApacheLicense --> Contributions
    ApacheLicense --> Trademarks
    ApacheLicense --> Warranty
    ApacheLicense --> Liability
    
    Definitions --> |"Defines License, Licensor, You, Source, Object, Work, Derivative Works, Contribution, Contributor"| CopyrightGrant
    CopyrightGrant --> |"Perpetual, worldwide, non-exclusive, royalty-free"| PatentGrant
    Redistribution --> |"Must include license notice and attribution"| Contributions
```

**Sources:** [LICENSE:1-202]()

## Security Policy

The repository includes a security policy document that outlines procedures for reporting security vulnerabilities and information about supported versions.

### Supported Versions

The security policy template in [SECURITY.md]() provides a framework for version support information:

| Version | Supported |
|---------|-----------|
| 5.1.x   | ✅ |
| 5.0.x   | ❌ |
| 4.0.x   | ✅ |
| < 4.0   | ❌ |

**Note:** The version numbers in [SECURITY.md:8-13]() appear to be template placeholders and may not reflect the actual versioning scheme of the Few-NERD project.

### Vulnerability Reporting

The security policy provides guidelines for reporting security vulnerabilities:

1. **Reporting Channel**: The policy outlines where to report vulnerabilities [SECURITY.md:15-21]()
2. **Response Timeline**: Information about expected response times for vulnerability reports
3. **Disclosure Process**: Procedures for handling accepted or declined vulnerability reports

### Security Policy Structure

```mermaid
graph TB
    SecurityPolicy["SECURITY.md"]
    SupportedVersions["Supported Versions Section"]
    ReportingVuln["Reporting Vulnerabilities Section"]
    
    SecurityPolicy --> SupportedVersions
    SecurityPolicy --> ReportingVuln
    
    SupportedVersions --> |"Version support matrix"| VersionTable["Version Table"]
    ReportingVuln --> |"Reporting procedures"| ReportingGuidelines["Reporting Guidelines"]
    
    VersionTable --> |"5.1.x: Supported"| CurrentSupport["Current Support"]
    VersionTable --> |"5.0.x: Not supported"| LegacyVersions["Legacy Versions"]
    
    ReportingGuidelines --> |"Contact information"| ContactInfo["Contact Information"]
    ReportingGuidelines --> |"Response expectations"| ResponseTimes["Response Times"]
    ReportingGuidelines --> |"Disclosure process"| DisclosureProcess["Disclosure Process"]
```

**Sources:** [SECURITY.md:1-22]()

## License and Security Integration

The relationship between licensing and security policies affects how the Few-NERD codebase can be used and maintained:

```mermaid
graph TB
    FewNERDRepo["Few-NERD Repository"]
    LicenseFile["LICENSE"]
    SecurityFile["SECURITY.md"]
    
    CoreComponents["Core Components"]
    ModelImplementations["Model Implementations"]
    DataProcessing["Data Processing"]
    TrainingScripts["Training Scripts"]
    
    FewNERDRepo --> LicenseFile
    FewNERDRepo --> SecurityFile
    
    FewNERDRepo --> CoreComponents
    FewNERDRepo --> ModelImplementations
    FewNERDRepo --> DataProcessing
    FewNERDRepo --> TrainingScripts
    
    LicenseFile --> |"Apache 2.0 terms apply to"| CoreComponents
    LicenseFile --> |"Apache 2.0 terms apply to"| ModelImplementations
    LicenseFile --> |"Apache 2.0 terms apply to"| DataProcessing
    LicenseFile --> |"Apache 2.0 terms apply to"| TrainingScripts
    
    SecurityFile --> |"Security policy covers"| CoreComponents
    SecurityFile --> |"Security policy covers"| ModelImplementations
    SecurityFile --> |"Security policy covers"| DataProcessing
    SecurityFile --> |"Security policy covers"| TrainingScripts
    
    CoreComponents --> |"util/framework.py"| FrameworkCode["FewShotNERFramework"]
    ModelImplementations --> |"model/proto.py, model/nnshot.py"| ModelCode["Proto, NNShot Models"]
    DataProcessing --> |"util/data_loader.py"| DataCode["FewShotNERDataset"]
    TrainingScripts --> |"train_demo.py"| TrainingCode["Training Scripts"]
```

**Sources:** [LICENSE:1-202](), [SECURITY.md:1-22]()

## Compliance Considerations

When using the Few-NERD codebase, consider these compliance aspects:

### Attribution Requirements

The Apache 2.0 license requires that derivative works include:
- The original license text [LICENSE:94-95]()
- Copyright notices [LICENSE:100-103]()
- Attribution notices from any NOTICE file [LICENSE:106-121]()

### Patent Protection

The license includes patent grants [LICENSE:73-87]() that provide protection for users, but these grants terminate if patent litigation is initiated against the work.

### Warranty Disclaimer

The software is provided without warranties [LICENSE:143-151](), and users assume all risks associated with its use.

**Sources:** [LICENSE:1-202](), [SECURITY.md:1-22]()

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)

</details>



This document explains the development environment setup for the Few-NERD codebase, including version control configuration, directory structure, and files excluded from tracking. This covers the technical aspects of setting up a development workspace and understanding the project's file organization.

For information about installing dependencies and initial setup, see [Dependencies and Installation](#2.1). For data acquisition procedures, see [Data Acquisition](#2.2).

## Version Control Configuration

The Few-NERD project uses a comprehensive `.gitignore` configuration to exclude various categories of files from version control. This setup ensures that only essential source code and configuration files are tracked, while excluding generated files, dependencies, and environment-specific artifacts.

### Project-Specific Exclusions

The development environment excludes several categories of project-specific files:

| Category | Files | Purpose |
|----------|-------|---------|
| Build artifacts | `*.out`, `*.log`, `*.zip` | Compilation and execution outputs |
| Cache directories | `**/__pycache__`, `__pycache__/` | Python bytecode cache |
| IDE configuration | `.vscode` | Visual Studio Code settings |
| Training artifacts | `checkpoint/`, `output/` | Model checkpoints and training outputs |
| External dependencies | `apex` | NVIDIA Apex library installation |
| Cluster files | `*.slurm` | SLURM job submission scripts |
| Deprecated code | `*deprecated.py`, `*ignore.py` | Outdated implementation files |

### Data Directory Management

The data directory structure follows a selective inclusion pattern:

```mermaid
graph TB
    subgraph "data_directory" ["data/ Directory"]
        direction TB
        excluded["data/* (excluded)"]
        included["data/labels.txt (included)"]
        download["data/download.sh (included)"]
    end
    
    subgraph "version_control" ["Version Control"]
        direction TB
        tracked["Tracked Files"]
        ignored["Ignored Files"]
    end
    
    included --> tracked
    download --> tracked
    excluded --> ignored
    
    note1["Only essential configuration files are tracked"]
    note2["Downloaded datasets are excluded from repository"]
    
    tracked --> note1
    ignored --> note2
```

Sources: [.gitignore:10-11]()

## Development Environment Structure

The development workspace follows a structured layout that separates source code, generated files, and external dependencies:

```mermaid
graph TB
    subgraph "workspace" ["Development Workspace"]
        direction TB
        
        subgraph "tracked_files" ["Tracked Files"]
            direction TB
            source_code["Source Code<br/>*.py files"]
            config_files["Configuration<br/>labels.txt, download.sh"]
            docs["Documentation<br/>README.md, requirements.txt"]
        end
        
        subgraph "excluded_files" ["Excluded Files"]
            direction TB
            data_files["Data Files<br/>data/train.txt, data/test.txt"]
            checkpoints["Model Checkpoints<br/>checkpoint/*.pth"]
            outputs["Training Outputs<br/>output/*.json"]
            cache["Cache Files<br/>__pycache__/"]
            env_files["Environment<br/>venv/, .env"]
        end
        
        subgraph "external_deps" ["External Dependencies"]
            direction TB
            apex_lib["apex/"]
            vscode_config[".vscode/"]
            build_artifacts["*.out, *.log"]
        end
    end
    
    workspace --> tracked_files
    workspace --> excluded_files
    workspace --> external_deps
```

Sources: [.gitignore:1-15]()

## IDE and Tooling Configuration

### Visual Studio Code Setup

The development environment excludes Visual Studio Code configuration files to prevent conflicts between different developers' IDE settings:

- `.vscode/` directory is excluded via [.gitignore:4]()
- Developers can maintain local IDE configurations without affecting the repository
- Common extensions and settings should be documented separately rather than committed

### Python Environment Management

Multiple Python environment management approaches are supported:

```mermaid
graph LR
    subgraph "python_envs" ["Python Environments"]
        direction TB
        
        venv_dir["venv/"]
        env_dir["env/"]
        ENV_dir["ENV/"]
        dot_env[".env"]
        dot_venv[".venv"]
    end
    
    subgraph "exclusions" ["Gitignore Exclusions"]
        direction TB
        
        env_patterns["Environment Patterns<br/>Lines 123-130"]
        cache_patterns["Cache Patterns<br/>Lines 17-20"]
    end
    
    python_envs --> exclusions
    
    note["All common Python environment<br/>directory patterns are excluded"]
    exclusions --> note
```

Sources: [.gitignore:123-130](), [.gitignore:17-20]()

## Data and Output Directory Management

### Training Artifacts

The development setup excludes training-related files that are generated during model development:

| Directory | Contents | Exclusion Reason |
|-----------|----------|------------------|
| `checkpoint/` | Model weights and training states | Large files, environment-specific |
| `output/` | Evaluation results and logs | Generated content, varies by run |
| `*.log` | Training and evaluation logs | Temporary files, potentially large |

### Data File Organization

The data directory uses a selective inclusion approach:

```mermaid
graph TB
    subgraph "data_management" ["Data Management Strategy"]
        direction TB
        
        subgraph "included_data" ["Included in Repository"]
            direction TB
            labels_file["labels.txt<br/>Label definitions"]
            download_script["download.sh<br/>Data acquisition script"]
        end
        
        subgraph "excluded_data" ["Excluded from Repository"]
            direction TB
            datasets["Dataset Files<br/>train.txt, dev.txt, test.txt"]
            processed["Processed Data<br/>*.jsonl, *.pkl"]
            archives["Archive Files<br/>*.zip, *.tar.gz"]
        end
        
        subgraph "rationale" ["Design Rationale"]
            direction TB
            size_concern["Large file size management"]
            licensing["Dataset licensing considerations"]
            download_flexibility["Dynamic download capability"]
        end
    end
    
    included_data --> rationale
    excluded_data --> rationale
```

Sources: [.gitignore:10-12]()

## Build and Deployment Exclusions

### Python Package Management

The development environment excludes standard Python packaging artifacts:

- Distribution directories: `build/`, `dist/`, `*.egg-info/`
- Installation artifacts: `.installed.cfg`, `*.egg`
- Package wheels: `wheels/`, `share/python-wheels/`

### Testing and Coverage

Testing-related files are excluded to prevent repository clutter:

- Coverage reports: `htmlcov/`, `.coverage`, `coverage.xml`
- Test framework cache: `.pytest_cache/`, `.hypothesis/`
- Framework-specific files: `.tox/`, `.nox/`

Sources: [.gitignore:25-43](), [.gitignore:55-68]()

## Cluster Computing Integration

The development setup accommodates cluster computing environments commonly used in machine learning research:

```mermaid
graph TB
    subgraph "cluster_integration" ["Cluster Computing Integration"]
        direction TB
        
        subgraph "slurm_files" ["SLURM Integration"]
            direction TB
            slurm_scripts["*.slurm<br/>Job submission scripts"]
            log_files["*.log<br/>Job execution logs"]
            output_files["*.out<br/>Job output files"]
        end
        
        subgraph "apex_integration" ["NVIDIA Apex Integration"]
            direction TB
            apex_dir["apex/<br/>Mixed precision library"]
            apex_build["apex/build/<br/>Compilation artifacts"]
        end
        
        subgraph "exclusion_strategy" ["Exclusion Strategy"]
            direction TB
            environment_specific["Environment-specific files"]
            generated_content["Generated during execution"]
            large_binaries["Large binary files"]
        end
    end
    
    slurm_files --> exclusion_strategy
    apex_integration --> exclusion_strategy
```

Sources: [.gitignore:6-8]()

This development setup ensures a clean repository while supporting various development workflows, from local development to cluster-based training environments.