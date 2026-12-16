# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a comprehensive introduction to the Baby-Llama2-Chinese project, a repository dedicated to creating and fine-tuning a small-parameter Chinese language model based on the Llama2 architecture. For detailed information about data processing techniques, refer to [Data Processing](#3), and for specifics on model training procedures, see [Model Training](#4).

## Project Purpose and Scope

Baby-Llama2-Chinese aims to build a complete ecosystem for training and fine-tuning smaller Chinese language models (500M-1B parameters). The project includes the entire pipeline from data preparation through pre-training and supervised fine-tuning (SFT), with future plans to implement reward modeling and reinforcement learning components.

The repository is specifically designed to help beginners understand and experiment with Large Language Models (LLMs), providing comprehensive learning resources and accessible code examples.

Sources: [README.md:3-10]()

## Project Goals and Features

### Core Objectives

Baby-Llama2-Chinese has three primary goals:

1. Collect and process Chinese corpora to train a 500M-1B parameter Llama2-Chinese pre-trained model that performs well in targeted vertical domains
2. Build a complete LLM codebase covering pre-training, SFT, reward modeling, and reinforcement learning with distributed training technologies
3. Share knowledge by providing a comprehensive set of LLM learning resources for newcomers

### Key Features

- Complete pre-training pipeline supporting multiple Chinese data sources
- Supervised fine-tuning workflow for both general and domain-specific (medical) applications
- Training code that supports multi-GPU setups
- Data cleaning and processing utilities for building high-quality training datasets
- Evaluation tools for both pre-trained and fine-tuned models

Sources: [README.md:12-15](), [README.md:41-44]()

## System Architecture Overview

### High-Level Architecture

```mermaid
graph TD
    subgraph "Data Preparation"
        RawData["Raw Data Sources"] --> DataCleaning["data_clean/clear.py"]
        DataCleaning --> DataProcessing["data_process.py"]
        DataProcessing --> PretrainData["pretrain_data.bin"]
        DataCleaning --> SFTProcessing["sft_data_process.py"]
        SFTProcessing --> SFTData["sft_data.csv"]
    end
    
    subgraph "Model Training"
        PretrainData --> Pretrain["pretrain.py"]
        Pretrain --> PretrainedModels["Pretrained Models"]
        PretrainedModels --> SFT["sft.py"]
        SFTData --> SFT
        SFT --> FineTunedModels["Fine-tuned Models"]
    end
    
    subgraph "Evaluation"
        PretrainedModels --> PretrainEval["eval_pretrain.py"]
        FineTunedModels --> SFTEval["eval.py"]
    end
```

The system follows a standard LLM development architecture with three main stages:

1. **Data Preparation**: Raw data is cleaned using filtering and deduplication techniques, then processed into formats suitable for pre-training and fine-tuning.
2. **Model Training**: Involves two phases - pre-training on general Chinese text and supervised fine-tuning on instruction datasets.
3. **Evaluation**: Models are evaluated on both text continuation (pre-trained) and instruction-following capabilities (fine-tuned).

Sources: [README.md:67-78](), [README.md:92-97](), [README.md:98-106](), [README.md:108-116]()

### Training Pipeline Workflow

```mermaid
flowchart LR
    DataCollection["Data Collection"] --> DataCleaning["data_clean/clear.py"]
    DataCleaning --> DataProcessing["data_process.py"]
    
    DataProcessing --> PretrainPipeline["Pretrain Pipeline"]
    PretrainPipeline --> TokenizerP["ChatGLM2 Tokenizer"]
    TokenizerP --> BinaryFormat["pretrain_data.bin"]
    BinaryFormat --> Pretrain["pretrain.py"]
    Pretrain --> TransformerModel["model.py (Transformer)"]
    
    DataCleaning --> SFTProcessing["sft_data_process.py"]
    SFTProcessing --> SFTPipeline["SFT Pipeline"]
    SFTPipeline --> TokenizerS["ChatGLM2 Tokenizer"]
    TokenizerS --> CSVFormat["sft_data.csv"]
    CSVFormat --> SFT["sft.py"]
    
    TransformerModel --> SFT
    SFT --> FineTunedModel["Fine-tuned Model"]
    
    TransformerModel --> PretrainEval["eval_pretrain.py"]
    FineTunedModel --> SFTEval["eval.py"]
```

This diagram illustrates the data flow from collection to model evaluation. Key points:

- Data processing follows two distinct paths: pre-training and SFT (supervised fine-tuning)
- Both paths use the ChatGLM2-6B tokenizer, which has a vocabulary of 64,793 tokens 
- Pre-training data is stored in binary format for efficiency, while SFT data uses CSV format
- The same transformer model architecture is used for both pre-training and fine-tuning

Sources: [README.md:17-39](), [README.md:50-51](), [README.md:92-97](), [README.md:144-153]()

## Core Components

### Component Relationships

```mermaid
graph TD
    subgraph "Data Processing"
        DataCleaning["data_clean/clear.py"] --> DataProcessing["data_process.py"]
        DataCleaning --> SFTProcessing["sft_data_process.py"]
    end
    
    subgraph "Training"
        Pretrain["pretrain.py"] --> SFT["sft.py"]
    end
    
    subgraph "Evaluation"
        PretrainEval["eval_pretrain.py"]
        SFTEval["eval.py"]
    end
    
    subgraph "Data Files"
        PretrainData["pretrain_data.bin"]
        SFTData["sft_data.csv"]
    end
    
    subgraph "Model Components"
        Model["model.py"]
        Dataset["dataset.py"]
        SFTDataset["dataset_sft.py"]
        Tokenizer["ChatGLM2 Tokenizer"]
    end
    
    DataProcessing --> PretrainData
    SFTProcessing --> SFTData
    PretrainData --> Pretrain
    SFTData --> SFT
    Model --> Pretrain
    Model --> SFT
    Model --> PretrainEval
    Model --> SFTEval
    Dataset --> Pretrain
    SFTDataset --> SFT
    Tokenizer --> DataProcessing
    Tokenizer --> SFTProcessing
    Tokenizer --> Pretrain
    Tokenizer --> SFT
    Tokenizer --> PretrainEval
    Tokenizer --> SFTEval
```

The codebase is organized into several key components:

- **Data Processing Components**:
  - `data_clean/clear.py`: Handles data cleaning, including short text filtering and deduplication (both Minhash and Simhash)
  - `data_process.py`: Processes cleaned data for pre-training, tokenizing and converting to binary format
  - `sft_data_process.py`: Processes instruction data for supervised fine-tuning

- **Training Components**:
  - `pretrain.py`: Implements pre-training logic with distributed training capabilities
  - `sft.py`: Implements supervised fine-tuning with loss masking for instruction following

- **Evaluation Components**:
  - `eval_pretrain.py`: Tests pre-trained models on text continuation tasks
  - `eval.py`: Tests fine-tuned models on instruction following

- **Model Components**:
  - `model.py`: Defines the Transformer architecture (based on Llama2)
  - `dataset.py`: Implements dataset loading for pre-training
  - `dataset_sft.py`: Implements dataset loading for SFT with specific attention to instruction formatting

- **Tokenizer**:
  - The project uses ChatGLM2-6B's tokenizer (vocab size: 64,793) instead of the original Llama2 tokenizer to better handle Chinese text

Sources: [README.md:74-77](), [README.md:92-97](), [README.md:98-106](), [README.md:144-153](), [README.md:154-162]()

## Available Models

### Pre-trained Models

The project provides several pre-trained models with different parameter sizes trained on varying amounts of data:

| Model Name | Parameters | Training Data | Description |
|------------|------------|---------------|-------------|
| Llama2-Chinese-92M-v1 | 92M | 82.78B tokens | Wiki + BaiduBaiKe + Medical |
| Llama2-Chinese-92M-v2 | 92M | 140B tokens | Wiki + BaiduBaiKe + Medical + C4_zh |
| Llama2-Chinese-92M-v1-smallvocab | 92M | 82.78B tokens | Same as v1 but with smaller vocab (21131) |
| Llama2-Chinese-218M-v1 | 218M | 82.78B tokens | Wiki + BaiduBaiKe + Medical |
| Llama2-Chinese-218M-v2 | 218M | 140B tokens | Wiki + BaiduBaiKe + Medical + C4_zh |
| Llama2-Chinese-218M-v3 | 218M | 634B tokens | Wiki + BaiduBaiKe + Medical + C4_zh + WuDaoCorpora |

The model architecture parameters are adjustable:
- 92M models: `max_seq_len=512, dim=512, n_layers=8, n_heads=8`
- 218M models: `max_seq_len=1024, dim=1024, n_layers=12, n_heads=8`

### Fine-tuned Models

The project offers fine-tuned models for both general conversation and domain-specific applications:

| Model Name | Base Model | SFT Data | Domain |
|------------|------------|----------|--------|
| Llama2-Chinese-92M-v1-NormalChat | Llama2-Chinese-92M-v1 | alpaca-zh + bell | General conversation |
| Llama2-Chinese-92M-v1-MedicalChat | Llama2-Chinese-92M-v1 | Medical datasets | Medical domain |
| Llama2-Chinese-92M-v2-NormalChat | Llama2-Chinese-92M-v2 | alpaca-zh + bell | General conversation |
| Llama2-Chinese-218M-v2-NormalChat | Llama2-Chinese-218M-v2 | alpaca-zh + bell | General conversation |
| Llama2-Chinese-218M-v3-MedicalChat | Llama2-Chinese-218M-v3 | Medical datasets | Medical domain |

The medical domain models are fine-tuned using specialized datasets:
- shibing624/medical
- HuatuoGPT-sft-data-v1
- DISC-Med-SFT
- ChatMed_Consult-v0.3

Sources: [README.md:166-174](), [README.md:212-225](), [README.md:126-140]()

## Training Data

### Pre-training Corpora

The project utilizes several Chinese text corpora for pre-training:

| Data Source | Description |
|-------------|-------------|
| Wikipedia Chinese | Chinese Wikipedia data |
| BaiduBaiKe | Chinese BaiduBaiKe encyclopedia data |
| C4_zh | Chinese portion of the C4 dataset |
| WuDaoCorpora | 200GB Chinese text data from BAAI |
| shibing624/medical | Medical domain pre-training data |

In total, the available pre-processed data amounts to 634 billion tokens.

### SFT Datasets

For supervised fine-tuning, the project uses:

**General Domain:**
- alpaca-zh: ~50k instruction-following examples based on GPT-4 self-instruct
- bell: ~1M Chinese instruction data from the BELLE project

**Medical Domain:**
- shibing624/medical SFT data
- HuatuoGPT-sft-data-v1
- DISC-Med-SFT
- ChatMed_Consult-v0.3: ~549k medical consultation questions with GPT-3.5 responses

Sources: [README.md:52-62](), [README.md:126-140]()

## Quick Start Guide

The project provides a straightforward workflow for users to get started:

1. Download pre-processed training data from the provided Baidu drive links
2. Place downloaded data in the `./data/` directory
3. Modify `data_process.py` to match downloaded data paths and run it to generate `pretrain_data.bin`
4. Adjust model architecture parameters in `pretrain.py` based on your hardware capabilities
5. Run pre-training using: `torchrun --standalone --nproc_per_node=4 pretrain.py` (for 4 GPUs)
6. Process SFT data by running `sft_data_process.py`
7. Run fine-tuning using: `python sft.py`
8. Evaluate models with `eval_pretrain.py` or `eval.py`

For more detailed instructions, refer to the [Usage Guide](#6).

Sources: [README.md:17-39]()

---

# Page: Project Goals and Features

# Project Goals and Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document outlines the primary objectives and key features of the Baby-Llama2-Chinese project. The project aims to create a small-parameter Chinese language model based on the Llama2 architecture, providing a complete workflow from pre-training to supervised fine-tuning, with future plans for reward modeling and reinforcement learning. For information about the available pre-trained and fine-tuned models, see [Available Models](#1.2).

## Project Vision

Baby-Llama2-Chinese has three main goals:

1. **Chinese Pre-trained Model Development**: Collect and compile Chinese pre-training corpora to train a 500M-1B parameter Llama2-Chinese pre-trained model that performs well in specific vertical domains, particularly in the medical field.

2. **Complete LLM Workflow**: Build a comprehensive LLM codebase encompassing the entire lifecycle from pre-training to fine-tuning, with plans to incorporate distributed training technologies like DeepSpeed and Megatron.

3. **Knowledge Sharing**: Organize and share a complete set of LLM learning materials to help beginners in the field.

Sources: [README.md:12-15]()

## Key Features

### Tokenization Approach

The project uses the ChatGLM2-6B tokenizer, which has a vocabulary size of 64,793 tokens. This choice is strategic for two reasons:

1. It provides much better coverage of Chinese characters compared to the original Llama2 tokenizer (which only had around 700 Chinese tokens)
2. The vocabulary size fits within the range of uint16 (0-65535), allowing each token to be represented with just 2 bytes, saving storage space when processing large corpora.

A smaller vocabulary variant with 21,131 tokens is also available for experimental purposes.

Sources: [README.md:47-50]()

### Pre-training Pipeline

#### Data Collection and Cleaning

The system processes multiple Chinese data sources:

| Data Source | Description |
|-------------|-------------|
| Wiki中文百科 | Chinese Wikipedia data |
| BaiduBaiKe | Chinese Baidu Encyclopedia data |
| C4_zh | Chinese portion of the C4 dataset |
| WuDaoCorpora | 200GB dataset from BAAI |
| Medical datasets | Domain-specific medical corpora |

Data cleaning functionality includes:

- Short text filtering
- Minhash and Simhash deduplication
- Data storage format conversion

The project benchmarks different deduplication approaches for efficiency and effectiveness:

| Function | Purpose | Deduplication Effect | Processing Time |
|----------|---------|---------------------|----------------|
| Short text filtering | Remove low-value content | 5,634,898 to 3,605,212 | 552 seconds |
| Minhash deduplication | High-quality deduplication | 3,605,212 to 2,736,033 | 4 hours |
| Simhash deduplication | Faster alternative | 3,605,212 to 3,548,779 | 23 minutes |

Sources: [README.md:52-61](), [README.md:66-90]()

#### Data Processing

The pre-training data processing workflow:

1. Text tokenization using the ChatGLM2-6B tokenizer
2. Adding `<eos>` tokens between samples
3. Converting to binary format for efficient storage and loading

Sources: [README.md:92-97]()

### Pre-training Process

The repository supports training configurable model sizes:

| Model Size | Parameters | Architecture Configuration |
|------------|------------|----------------------------|
| Small | 92M | max_seq_len=512, dim=512, n_layers=8, n_heads=8 |
| Medium | 218M | max_seq_len=1024, dim=1024, n_layers=12, n_heads=8 |

The pre-training process uses distributed training across multiple GPUs through PyTorch's DistributedDataParallel.

Sources: [README.md:98-106](), [README.md:165-175]()

### Supervised Fine-Tuning Pipeline

#### SFT Data Processing

The project supports two categories of instruction datasets:

**General conversation:**
- alpaca-zh: ~50,000 instructions generated following the Alpaca approach using GPT-4
- bell: ~1 million Chinese instructions from the BELLE project

**Medical domain:**
- shibing624/medical
- HuatuoGPT-sft-data-v1
- DISC-Med-SFT
- ChatMed_Consult-v0.3

Sources: [README.md:126-140]()

#### Fine-tuning Process

The SFT process implements full fine-tuning with special handling:

- Prompt and answer separation using `<bos>` token
- Answer termination with `<eos>` token
- Loss masking to only compute loss on answer portions
- Continuation from pre-trained checkpoints

Sources: [README.md:142-150](), [README.md:154-162]()

### Evaluation Capabilities

The project includes tools for evaluating models:

- `eval_pretrain.py`: Evaluates pre-trained models on text continuation tasks
- `eval.py`: Evaluates fine-tuned models on instruction-following tasks

Both general and domain-specific (medical) evaluations are supported.

Sources: [README.md:176-210](), [README.md:226-268]()

## System Architecture

### End-to-End Pipeline

Title: Baby-Llama2-Chinese End-to-End Pipeline

```mermaid
flowchart TD
    subgraph "DataSources"
        A1["Wiki中文百科"]
        A2["BaiduBaiKe"]
        A3["C4_zh"]
        A4["WuDaoCorpora"]
        A5["Medical Datasets"]
        F1["alpaca-zh"]
        F2["bell dataset"]
        F3["Medical SFT datasets"]
    end
    
    subgraph "DataProcessing"
        B["clean_data/clear.py"]
        C["data_process.py"]
        G["sft_data_process.py"]
    end
    
    subgraph "StorageFormats"
        D["pretrain_data.bin"]
        H["sft_data.csv"]
    end
    
    subgraph "Training"
        E["pretrain.py"]
        I["sft.py"]
    end
    
    subgraph "Models"
        J["Pre-trained Model"]
        L["Fine-tuned Model"]
    end
    
    subgraph "Evaluation"
        K["eval_pretrain.py"]
        M["eval.py"]
    end
    
    A1 & A2 & A3 & A4 & A5 --> B
    B --> C
    C --> D
    D --> E
    
    F1 & F2 & F3 --> G
    G --> H
    H --> I
    
    E --> J
    J --> I
    J --> K
    I --> L
    L --> M
```

Sources: [README.md:18-39]()

### Model and Tokenization Architecture

Title: Model Components and Tokenizer Integration

```mermaid
graph TD
    subgraph "ChatGLMTokenizer"
        T["ChatGLM2-6B Tokenizer (vocab_size=64793)"]
    end
    
    subgraph "ModelComponents"
        M["model.py: Transformer"]
        M1["Attention Mechanism"]
        M2["Feed Forward Networks"]
        M3["Rotary Positional Embeddings"]
        M4["RMSNorm"]
    end
    
    subgraph "DatasetHandlers"
        D1["dataset.py: PretrainDataset"]
        D2["dataset_sft.py: SFTDataset"]
    end
    
    subgraph "TrainingFiles"
        P["pretrain.py"]
        S["sft.py"]
    end
    
    subgraph "EvaluationFiles"
        E1["eval_pretrain.py"]
        E2["eval.py"]
    end
    
    M --> M1 & M2 & M3 & M4
    
    T --> D1
    T --> D2
    T --> P
    T --> S
    
    D1 --> P
    D2 --> S
    
    M --> P
    M --> S
    
    P --> PM["Pre-trained Models (92M/218M)"]
    PM --> S
    PM --> E1
    
    S --> FM["Fine-tuned Models (NormalChat/MedicalChat)"]
    FM --> E2
```

Sources: [README.md:98-106](), [README.md:142-162](), [README.md:47-50]()

## Training Data Scale

The project has evolved through multiple versions of training data:

| Version | Tokens | Data Sources |
|---------|--------|--------------|
| v1 | 82.78 billion | Wiki中文百科 + BaiduBaiKe + shibing624/medical |
| v2 | 140 billion | v1 sources + C4_zh |
| v3 | 634 billion | v2 sources + WuDaoCorpora |

The largest model (218M parameters) trained on 634 billion tokens represents the project's current state-of-the-art for small Chinese language models.

Sources: [README.md:176-190]()

## Domain Specialization

An important feature of the project is its focus on domain specialization, particularly in the medical field. This is achieved through:

1. Including medical corpora in pre-training data
2. Fine-tuning on medical instruction datasets
3. Developing evaluation methods for domain-specific tasks

Experimental results show that domain-specialized models (MedicalChat variants) perform significantly better on medical questions while general-purpose models (NormalChat variants) maintain broader capabilities.

Sources: [README.md:214-267]()

---

# Page: Available Models

# Available Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides a comprehensive overview of all models available in the Baby-Llama2-Chinese repository. It covers pre-trained and fine-tuned models, their specifications, capabilities, and usage patterns. For information on how to train your own models using this framework, see [Training a Model](#6.2).

## Model Overview

The Baby-Llama2-Chinese project offers two main types of models:

1. **Pre-trained models**: Base models trained on large Chinese text corpora
2. **Fine-tuned models**: Specialized models derived from the pre-trained models for specific applications

### Model Family Structure

Model Hierarchy Diagram:
```mermaid
graph TD
    subgraph "Pre-trained_Models"
        P1["92M_Parameter_Models"]
        P2["218M_Parameter_Models"]
        
        P1 --> V1_92["Llama2-Chinese-92M-v1"]
        P1 --> V2_92["Llama2-Chinese-92M-v2"]
        P1 --> SV["Llama2-Chinese-92M-v1-smallvocab"]
        
        P2 --> V1_218["Llama2-Chinese-218M-v1"]
        P2 --> V2_218["Llama2-Chinese-218M-v2"]
        P2 --> V3_218["Llama2-Chinese-218M-v3"]
    end
    
    subgraph "Fine-tuned_Models"
        V1_92 --> |"Fine-tuning"| NC1["NormalChat"]
        V1_92 --> |"Fine-tuning"| MC1["MedicalChat"]
        
        V2_92 --> |"Fine-tuning"| NC2["NormalChat"]
        V2_92 -.-> |"In Training"| MC2["MedicalChat"]
        
        V1_218 -.-> |"In Training"| NC3["NormalChat"]
        V1_218 -.-> |"In Training"| MC3["MedicalChat"]
        
        V2_218 --> |"Fine-tuning"| NC4["NormalChat"]
        V2_218 -.-> |"In Training"| MC4["MedicalChat"]
        
        V3_218 -.-> |"In Training"| NC5["NormalChat"]
        V3_218 --> |"Fine-tuning"| MC5["MedicalChat"]
    end
```

Sources: [README.md:166-226]()

## Pre-trained Models

The pre-trained models employ a Transformer architecture based on Llama2 but adapted specifically for the Chinese language. All models use the tokenizer from ChatGLM2-6B, which contains 64,793 tokens to provide better representation of Chinese characters.

### Model Architecture

The pre-trained models come in two main size configurations:

Architecture Comparison:
```mermaid
graph TD
    subgraph "Model_Architecture_Comparison"
        M1["92M_Parameter_Models"] --> |"Architecture"| A1["max_seq_len=512\ndim=512\nn_layers=8\nn_heads=8"]
        
        M2["218M_Parameter_Models"] --> |"Architecture"| A2["max_seq_len=1024\ndim=1024\nn_layers=12\nn_heads=8"]
        
        SV["Vocabulary_Size"] --> |"Standard"| V1["ChatGLM2_Tokenizer (64,793 tokens)"]
        SV --> |"Small Vocabulary"| V2["SmallVocab_Tokenizer (21,131 tokens)"]
    end
```

Sources: [README.md:166-174](), [pretrain.py]()

### Training Data

The models are trained on increasing volumes of pre-training tokens across different versions:

Training Data Evolution:
```mermaid
graph LR
    subgraph "Training_Data_Evolution"
        V1["v1_Models (82.78B tokens)"] --> |"Base Data"| D1["Wiki_zh + Baidu_Baike + Medical_data"]
        
        V2["v2_Models (140B tokens)"] --> |"Base Data"| D1
        V2 --> |"Additional Data"| D2["C4_zh_Dataset"]
        
        V3["v3_Models (634B tokens)"] --> |"Base Data"| D1
        V3 --> |"Additional Data"| D2
        V3 --> |"Additional Data"| D3["WuDaoCorpora (200G)"]
    end
```

Sources: [README.md:52-62](), [data_process.py]()

### Available Pre-trained Models

The following pre-trained models are available:

| Model Name | Parameters | Training Data | Model Architecture | Download Link |
|------------|------------|---------------|-------------------|--------------|
| Llama2-Chinese-92M-v1 | ~92M | 82.78B tokens (Wiki + BaiduBaike + medical) | seq_len=512, dim=512, layers=8, heads=8 | Baidu Pan (Code: da7h) |
| Llama2-Chinese-92M-v2 | ~92M | 140B tokens (v1 data + C4_zh) | seq_len=512, dim=512, layers=8, heads=8 | Baidu Pan (Code: bjal) |
| Llama2-Chinese-92M-v1-smallvocab | ~92M | 82.78B tokens (same as v1) | seq_len=512, dim=512, layers=8, heads=8, vocab=21131 | Baidu Pan (Code: ttst) |
| Llama2-Chinese-218M-v1 | ~218M | 82.78B tokens (same as v1) | seq_len=1024, dim=1024, layers=12, heads=8 | Baidu Pan (Code: c10m) |
| Llama2-Chinese-218M-v2 | ~218M | 140B tokens (same as v2) | seq_len=1024, dim=1024, layers=12, heads=8 | Baidu Pan (Code: dkne) |
| Llama2-Chinese-218M-v3 | ~218M | 634B tokens (v2 data + WuDaoCorpora) | seq_len=1024, dim=1024, layers=12, heads=8 | Baidu Pan (Code: tpyy) |

Sources: [README.md:166-174]()

### Pre-training Process

The models are trained using the `pretrain.py` script with distributed training capability:

Pre-training Pipeline:
```mermaid
graph TD
    subgraph "Pretrain_Engine_Components"
        DataProcessor["data_process.py"] --> |"Generates"| PretrainData["pretrain_data.bin"]
        PretrainData --> |"Input to"| Trainer["pretrain.py"]
        
        ModelDef["model.py"] --> |"Defines"| TransformerModel["Transformer_Model"]
        TransformerModel --> |"Used by"| Trainer
        
        Trainer --> |"Produces"| CheckpointFiles["out/pretrain/*.pt"]
        
        EvalScript["eval_pretrain.py"] --> |"Evaluates"| CheckpointFiles
    end
```

Sources: [README.md:98-106](), [pretrain.py](), [data_process.py](), [model.py](), [eval_pretrain.py]()

### Pre-trained Model Performance

The pre-trained models have been evaluated on text continuation tasks using `eval_pretrain.py`. Performance generally improves with:

1. Larger model size (218M vs 92M)
2. More training data (v3 > v2 > v1)
3. Standard vocabulary (vs smallvocab)

Example of text continuation for the prompt "床前明月光，疑是地上霜。举头望明月，":

```
Llama2-Chinese-218M-v3 response：'低头思故乡。人生如风，风雨来时裹住风，风雨后时披着雨。世事茫茫难料，
世间万物皆随波逐流。人生如梦，醒与醉随人自个儿。人生如风，风起时能吹动树枝摇摆不定;人生如梦，梦醒时却依然
在梦乡挣扎。人生如风，风狂时能翻滚浪涛，风雨中仍能'
```

Sources: [README.md:196-211](), [eval_pretrain.py]()

## Fine-tuned Models

The pre-trained models are further fine-tuned to create specialized models for different applications using `sft.py`.

### Fine-tuning Process

SFT Pipeline Components:
```mermaid
graph TD
    subgraph "SFT_Pipeline_Components"
        SFTProcessor["sft_data_process.py"] --> |"Generates"| SFTData["sft_data.csv"]
        SFTData --> |"Input to"| SFTTrainer["sft.py"]
        
        PretrainedModel["Pretrained_Model"] --> |"Base for"| SFTTrainer
        
        SFTDataset["dataset_sft.py"] --> |"Defines"| DataLoader["SFT_DataLoader"]
        DataLoader --> |"Used by"| SFTTrainer
        
        ModelDef["model.py"] --> |"Defines"| ModelArchitecture["Model_Architecture"]
        ModelArchitecture --> |"Used by"| SFTTrainer
        
        SFTTrainer --> |"Produces"| FineTunedModel["out/sft/*.pt"]
        
        EvalScript["eval.py"] --> |"Evaluates"| FineTunedModel
    end
```

Sources: [README.md:149-162](), [sft.py](), [sft_data_process.py](), [dataset_sft.py](), [model.py](), [eval.py]()

### Fine-tuning Categories

Two main categories of fine-tuned models are available:

1. **NormalChat Models**: Fine-tuned for general conversation capabilities using the alpaca-zh and bell datasets
2. **MedicalChat Models**: Specialized for medical domain conversations using multiple medical datasets

SFT Data Categories:
```mermaid
graph TD
    subgraph "SFT_Data_Categories"
        PM["Pre-trained_Model"] --> |"General SFT"| NC["NormalChat_Model"]
        PM --> |"Medical SFT"| MC["MedicalChat_Model"]
        
        GDATA["General_SFT_Data"] --> |"Training Data"| NC
        GDATA --> |"Contains"| D1["alpaca-zh_Dataset"]
        GDATA --> |"Contains"| D2["bell_Dataset"]
        
        MDATA["Medical_SFT_Data"] --> |"Training Data"| MC
        MDATA --> |"Contains"| M1["shibing624/medical"]
        MDATA --> |"Contains"| M2["HuatuoGPT-sft-data-v1"]
        MDATA --> |"Contains"| M3["DISC-Med-SFT"]
        MDATA --> |"Contains"| M4["ChatMed_Consult-v0.3"]
    end
```

Sources: [README.md:126-140](), [sft_data_process.py]()

### Available Fine-tuned Models

The following fine-tuned models are available:

| Model Name | Base Model | Fine-tuning Data | Use Case | Download Link |
|------------|------------|------------------|----------|--------------|
| Llama2-Chinese-92M-v1-NormalChat | Llama2-Chinese-92M-v1 | alpaca-zh + bell | General conversation | Baidu Pan (Code: da7h) |
| Llama2-Chinese-92M-v1-MedicalChat | Llama2-Chinese-92M-v1 | Medical datasets | Medical domain | Baidu Pan (Code: da7h) |
| Llama2-Chinese-92M-v2-NormalChat | Llama2-Chinese-92M-v2 | alpaca-zh + bell | General conversation | Baidu Pan (Code: bjal) |
| Llama2-Chinese-92M-v2-MedicalChat | Llama2-Chinese-92M-v2 | Medical datasets | Medical domain | In training |
| Llama2-Chinese-218M-v1-NormalChat | Llama2-Chinese-218M-v1 | alpaca-zh + bell | General conversation | In training |
| Llama2-Chinese-218M-v1-MedicalChat | Llama2-Chinese-218M-v1 | Medical datasets | Medical domain | In training |
| Llama2-Chinese-218M-v2-NormalChat | Llama2-Chinese-218M-v2 | alpaca-zh + bell | General conversation | Baidu Pan (Code: dkne) |
| Llama2-Chinese-218M-v2-MedicalChat | Llama2-Chinese-218M-v2 | Medical datasets | Medical domain | In training |
| Llama2-Chinese-218M-v3-NormalChat | Llama2-Chinese-218M-v3 | alpaca-zh + bell | General conversation | In training |
| Llama2-Chinese-218M-v3-MedicalChat | Llama2-Chinese-218M-v3 | Medical datasets | Medical domain | Baidu Pan (Code: tpyy) |

Sources: [README.md:214-225]()

### Fine-tuned Model Performance

The performance of fine-tuned models varies based on their specialization and can be evaluated using `eval.py`:

1. **MedicalChat Models** perform better on medical domain questions but may show degraded performance on general knowledge questions due to catastrophic forgetting
2. **NormalChat Models** maintain general conversational ability across a broader range of topics

Example responses for medical queries:

**Question**: 最近我在办公室坐久了会感到头晕，请问这是什么原因?有什么缓解办法吗？

**Llama2-Chinese-218M-v3-MedicalChat response**:
```
长时间保持同一姿势会导致血液循环不畅，影响血使用的食用，从而导致头晕。您可以尝试以下方法缓解：
1. 调整坐姿或站立的姿势，让身体的休息时间；
2. 经常活动身体，如走动、做一些简单的伸展运动；
3. 保持良好的睡眠质量，避免在睡前过度使用电子设备；
4. 饮食要均衡，避免吃太过于油腻或刺激性的食物。
```

**Question**: 前列腺囊肿的症状是什么？

**Llama2-Chinese-218M-v3-MedicalChat response**:
```
尿频；脓性分泌物；血尿；尿急；前列腺痛；脓肿；尿痛；尿后滴沥；排尿困难及尿潴留
```

Sources: [README.md:232-268](), [eval.py]()

## Model Usage

To use these models, you need to download them from the provided links and follow the usage instructions in the [Usage Guide](#6).

For evaluation and testing of these models, you can use:

1. For pre-trained models: `eval_pretrain.py`
2. For fine-tuned models: `eval.py`

Example usage:

```bash
# Test pre-trained model
python eval_pretrain.py

# Test fine-tuned model
python eval.py
```

Sources: [README.md:194-195](), [README.md:227-228](), [eval_pretrain.py](), [eval.py]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pretrain.py](pretrain.py)
- [sft.py](sft.py)

</details>



This document provides a technical overview of the Baby-Llama2-Chinese system architecture, explaining the major components and their interactions. The architecture outlines how data flows through the system, from raw corpus collection to model training and evaluation. For detailed usage instructions, see [Usage Guide](#6).

## High-Level Architecture Overview

The Baby-Llama2-Chinese system follows a typical language model development pipeline, but optimized for creating small-parameter Chinese language models based on the Llama2 architecture.

```mermaid
flowchart TD
    subgraph "Data Processing System"
        A["Raw Data Collection"] --> B["Data Cleaning (clear.py)"]
        B --> C["Pre-train Data Processing (data_process.py)"]
        B --> D["SFT Data Processing (sft_data_process.py)"]
        C --> E["Pre-train Data (.bin format)"]
        D --> F["SFT Data (.csv format)"]
    end

    subgraph "Training System"
        E --> G["Pre-training Loop (pretrain.py)"]
        G --> H["Pre-trained Model"]
        H --> I["SFT Loop (sft.py)"]
        F --> I
        I --> J["Fine-tuned Model"]
    end

    subgraph "Evaluation System"
        H --> K["Pre-train Evaluation (eval_pretrain.py)"]
        J --> L["SFT Evaluation (eval.py)"]
    end

    subgraph "Core Components"
        M["Transformer Model (model.py)"]
        N["ChatGLM Tokenizer"]
        O["Dataset Loaders (dataset.py, dataset_sft.py)"]
    end

    M <--> G
    M <--> I
    N <--> C
    N <--> D
    N <--> G
    N <--> I
    O <--> G
    O <--> I
```

Sources: [README.md:1-280](), [pretrain.py:1-40](), [sft.py:1-40]()

The system is divided into three main subsystems:
1. **Data Processing System**: Handles cleaning, preprocessing, and formatting data for both pre-training and supervised fine-tuning
2. **Training System**: Manages the model pre-training and fine-tuning processes
3. **Evaluation System**: Provides tools to evaluate model performance at different stages

At the core of the system are the Transformer model implementation, the ChatGLM tokenizer, and specialized dataset loaders for different training regimes.

## Data Flow Architecture

The following diagram details the data flow through the system:

```mermaid
flowchart LR
    subgraph "Input Data Sources"
        A1["Chinese Wikipedia"]
        A2["Baidu Baike"]
        A3["C4_zh"]
        A4["WuDaoCorpora"]
        A5["Medical Datasets"]
        B1["Alpaca-zh"]
        B2["Bell Dataset"]
        B3["Medical SFT Data"]
    end

    subgraph "Data Cleaning"
        C["clear.py - Data Filtering & Deduplication"]
    end

    subgraph "Pre-Training Data Pipeline"
        D["data_process.py"]
        E["ChatGLM Tokenization"]
        F["Binary Format Conversion"]
        G["pretrain_data.bin"]
    end

    subgraph "SFT Data Pipeline"
        H["sft_data_process.py"]
        I["Prompt-Response Formatting"]
        J["CSV Format Conversion"]
        K["sft_data.csv"]
    end

    subgraph "Training & Validation Data"
        L["PretrainDataset Class"]
        M["SFTDataset Class"]
    end

    A1 & A2 & A3 & A4 & A5 --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> L

    B1 & B2 & B3 --> H
    H --> I
    I --> J
    J --> K
    K --> M
```

Sources: [README.md:45-167](), [pretrain.py:273-300](), [sft.py:256-281]()

The data flow architecture illustrates how different data sources are processed through separate pipelines:

1. **Pre-training data**: Corpus data from sources like Wikipedia, Baidu Baike, and WuDaoCorpora are cleaned, tokenized, and converted to binary format for efficient training.

2. **SFT data**: Instruction-response pairs from sources like Alpaca-zh and Bell Dataset are formatted into prompt-response pairs and saved as CSV for fine-tuning.

Both pipelines feed into their respective dataset classes which handle batch preparation during training.

## Model Architecture

The Baby-Llama2-Chinese system uses a transformer-based architecture similar to Llama2 but scaled down to create smaller parameter models:

```mermaid
flowchart TD
    subgraph "Transformer Model Architecture"
        A["Transformer (model.py)"]
        B["Embedding Layer (nn.Embedding)"]
        C["Transformer Blocks"]
        D["Output Layer (nn.Linear)"]
        
        A --> B
        B --> C
        C --> D
        
        subgraph "Transformer Block Components"
            E["RMSNorm (Pre-normalization)"]
            F["Self-Attention"]
            G["Feed-Forward Network"]
            H["Residual Connections"]
            
            F --> |"Attention Components"| F1["Query/Key/Value Projections"]
            F --> |"Attention Components"| F2["Rotary Position Embeddings"]
            F --> |"Attention Components"| F3["Multi-Head Attention Mechanism"]
            
            G --> |"FFN Components"| G1["Linear Layer 1"]
            G --> |"FFN Components"| G2["SiLU Activation"]
            G --> |"FFN Components"| G3["Linear Layer 2"]
        end
        
        C --> E
        E --> F
        F --> H
        H --> E
        E --> G
        G --> H
    end
```

Sources: [README.md:180-201](), [pretrain.py:130-170](), [sft.py:122-162]()

The model architecture implements key features of Llama2:
1. **RMSNorm**: Used for pre-normalization instead of LayerNorm
2. **Rotary Position Embeddings**: For better handling of positional information
3. **Multi-head attention**: With configurable number of heads
4. **Feed-Forward Network**: Using SiLU activation function

The system supports different model configurations:
- Small models: 92M parameters (dim=512, layers=8, heads=8)
- Medium models: 218M parameters (dim=1024, layers=12, heads=8)

## Training System Architecture

The training system is designed to support both pre-training and supervised fine-tuning with efficient resource utilization:

```mermaid
flowchart TD
    subgraph "Pre-training System (pretrain.py)"
        A["Data Loading (PretrainDataset)"]
        B["Model Initialization"]
        C["Distributed Training Setup (DDP)"]
        D["Training Loop"]
        E["Checkpointing"]
        
        A --> D
        B --> D
        C --> D
        D --> E
        
        subgraph "Training Loop Components"
            D1["Learning Rate Scheduling"]
            D2["Forward Pass"]
            D3["Loss Calculation"]
            D4["Gradient Scaling (fp16)"]
            D5["Gradient Clipping"]
            D6["Optimizer Step"]
            
            D --> D1
            D1 --> D2
            D2 --> D3
            D3 --> D4
            D4 --> D5
            D5 --> D6
        end
    end
    
    subgraph "SFT System (sft.py)"
        F["Data Loading (SFTDataset)"]
        G["Pre-trained Model Loading"]
        H["SFT Training Loop"]
        I["Model Saving"]
        
        F --> H
        G --> H
        H --> I
        
        subgraph "SFT Loop Components"
            H1["Loss Masking"]
            H2["Forward Pass"]
            H3["Cross-Entropy Loss"]
            H4["Gradient Calculation"]
            H5["Model Update"]
            
            H --> H1
            H1 --> H2
            H2 --> H3
            H3 --> H4
            H4 --> H5
        end
    end
```

Sources: [pretrain.py:49-105](), [pretrain.py:302-333](), [sft.py:49-98](), [sft.py:292-325]()

Key aspects of the training system:

1. **Pre-training**:
   - Uses binary format data for efficient loading
   - Supports distributed training across multiple GPUs
   - Implements learning rate scheduling with warmup and decay
   - Provides gradient accumulation for effective batch size scaling
   - Uses mixed precision training with fp16 for memory efficiency

2. **Supervised Fine-Tuning (SFT)**:
   - Loads pre-trained models as starting points
   - Implements loss masking to only train on response portions
   - Uses a lower learning rate appropriate for fine-tuning
   - Processes instruction-response pairs from CSV format

## Distributed Training Architecture

The system supports distributed training using PyTorch's DistributedDataParallel (DDP) for multi-GPU training:

```mermaid
flowchart TD
    subgraph "Distributed Training System"
        A["Process Group Initialization"]
        B["Model Placement on GPUs"]
        C["Data Parallelism (DDP Wrapper)"]
        D["Gradient Synchronization"]
        E["Parameter Updates"]
        
        A --> B
        B --> C
        C --> D
        D --> E
        
        subgraph "Process Configuration"
            A1["NCCL Backend (Linux)"]
            A2["GLOO Backend (Windows)"]
            A3["World Size & Rank Setup"]
            
            A --> A1
            A --> A2
            A --> A3
        end
        
        subgraph "Data Handling"
            C1["DistributedSampler"]
            C2["Per-GPU Batch Processing"]
            C3["Gradient Aggregation"]
            
            C --> C1
            C --> C2
            C2 --> C3
        end
    end
```

Sources: [pretrain.py:224-254](), [pretrain.py:307-321](), [sft.py:216-234](), [sft.py:307-313]()

The distributed training architecture:
1. Automatically detects the environment and sets up the appropriate backend (NCCL for Linux, GLOO for Windows)
2. Assigns each GPU a rank and distributes model replicas
3. Uses a distributed sampler to ensure each GPU processes different data
4. Synchronizes gradients across devices
5. Updates model parameters consistently across all devices

This approach allows the system to scale training across multiple GPUs, significantly reducing training time for larger models and datasets.

## Optimization and Performance Features

The system incorporates several optimization techniques to improve training efficiency:

```mermaid
flowchart LR
    subgraph "Training Optimizations"
        A["Mixed Precision Training"]
        B["Learning Rate Scheduling"]
        C["Gradient Accumulation"]
        D["Gradient Clipping"]
        E["PyTorch JIT Compilation"]
        F["Checkpointing"]
    end
    
    subgraph "Memory Optimizations"
        G["FP16 Data Type"]
        H["Efficient Tokenizer"]
        I["Binary Data Format"]
        J["Memory Mapping"]
    end
    
    subgraph "Performance Features"
        K["TF32 Matmul Acceleration"]
        L["CUDA Autocast"]
        M["Automated Scaler for FP16"]
        N["Multi-worker Data Loading"]
    end
    
    A --- G
    B --- K
    C --- L
    D --- M
    I --- J
    E --- N
```

Sources: [pretrain.py:180-210](), [pretrain.py:255-268](), [sft.py:180-205](), [sft.py:242-252]()

Key optimization features:
1. **Mixed precision training**: Uses float16 to reduce memory usage and improve throughput
2. **Learning rate scheduling**: Implements warmup and cosine decay for better convergence
3. **Gradient accumulation**: Allows training with effectively larger batch sizes
4. **Memory mapping**: Supports efficient loading of large datasets
5. **TF32 acceleration**: Enables faster matrix multiplications on CUDA devices
6. **JIT compilation**: Optional PyTorch 2.0 compilation for faster model execution

These optimizations enable the training of models on consumer-grade hardware (like 4×3090 GPUs) with datasets containing hundreds of billions of tokens.

## System Integration

The following diagram shows how the components integrate together in the full pipeline:

```mermaid
flowchart TB
    subgraph "Data Processing Layer"
        A["Data Cleaning (clear.py)"]
        B["Pre-training Processing (data_process.py)"]
        C["SFT Processing (sft_data_process.py)"]
        D["Binary Data (pretrain_data.bin)"]
        E["CSV Data (sft_data.csv)"]
    end
    
    subgraph "Model Layer"
        F["Transformer Model (model.py)"]
        G["ChatGLM Tokenizer"]
        H["Dataset Implementations"]
        I["PretrainDataset"]
        J["SFTDataset"]
    end
    
    subgraph "Training Layer"
        K["Pre-training System (pretrain.py)"]
        L["SFT System (sft.py)"]
        M["Optimization Components"]
        N["Distributed Training"]
    end
    
    subgraph "Evaluation Layer"
        O["Pre-train Evaluation (eval_pretrain.py)"]
        P["SFT Evaluation (eval.py)"]
    end
    
    A --> B
    A --> C
    B --> D
    C --> E
    D --> I
    E --> J
    I --> K
    J --> L
    G --> B
    G --> C
    G --> K
    G --> L
    F --> K
    F --> L
    F --> O
    F --> P
    H --> I
    H --> J
    K --> N
    L --> N
    K --> M
    L --> M
    K --> O
    L --> P
```

Sources: [README.md:17-39](), [pretrain.py:1-40](), [sft.py:1-40]()

The integration diagram shows:
1. How data flows from processing to training
2. The shared components across pre-training and fine-tuning
3. How the model connects to both training and evaluation
4. The role of the tokenizer throughout the pipeline

This architecture allows for flexibility in training different model sizes and configurations while maintaining a consistent workflow.

## Configuration System

The following table summarizes the main configuration parameters used across the system:

| Configuration Type | Pre-training Parameters | SFT Parameters | Description |
|--------------------|-------------------------|----------------|-------------|
| Model Architecture | max_seq_len=512/1024<br>dim=512/1024<br>n_layers=8/12<br>n_heads=8 | Same as pre-training | Defines model size and capabilities |
| Training | learning_rate=3e-4<br>batch_size=32<br>weight_decay=1e-1<br>grad_clip=1.0 | learning_rate=2e-5<br>batch_size=32<br>weight_decay=1e-4<br>grad_clip=1.0 | Controls training process |
| Optimization | warmup_iters=1000<br>lr_decay_iters=80000<br>min_lr=1e-5 | warmup_iters=1000<br>lr_decay_iters=50000<br>min_lr=1e-6 | Learning rate scheduling |
| System | dtype='float16'<br>gradient_accumulation_steps=1 | Same as pre-training | Memory and performance settings |

Sources: [pretrain.py:173-200](), [sft.py:165-200]()

These configuration parameters provide flexibility to adapt the system to different hardware constraints and training objectives. The repository includes several pre-defined configurations for models ranging from 92M to 218M parameters, trained on datasets from 82.78B to 634B tokens.

## Conclusion

The Baby-Llama2-Chinese system architecture provides a comprehensive pipeline for creating small-parameter Chinese language models. Its modular design allows for flexibility in data processing, model configuration, and training approaches. The system leverages modern optimization techniques to enable efficient training on consumer-grade hardware while maintaining compatibility with the core architectural innovations of the Llama2 model family.

For more detailed information on specific components, please refer to:
- [Data Processing](#3) for details on data preparation
- [Model Training](#4) for in-depth training procedures
- [Transformer Model Architecture](#2.2) for model-specific details

---

# Page: Pipeline Overview

# Pipeline Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [model.py](model.py)

</details>



This document explains the end-to-end pipeline of the Baby-Llama2-Chinese system, covering the flow from raw data through processing, training, and evaluation stages. For details about the specific model architecture, see [Transformer Model Architecture](#2.2).

## High-Level Pipeline Architecture

The Baby-Llama2-Chinese system implements a complete pipeline for training small, efficient Chinese language models based on the Llama2 architecture. The pipeline consists of three major phases: data preparation, model training, and evaluation.

```mermaid
flowchart TD
    subgraph "Data Preparation"
        A["Raw Data Sources"] --> B["Data Cleaning (clear.py)"]
        B --> C1["Pre-train Data Processing (data_process.py)"]
        B --> C2["SFT Data Processing (sft_data_process.py)"]
        C1 --> D1["Pre-training Data (pretrain_data.bin)"]
        C2 --> D2["Fine-tuning Data (sft_data.csv)"]
    end
    
    subgraph "Model Training"
        D1 --> E["Pre-training (pretrain.py)"]
        E --> F["Pre-trained Model"]
        F --> G["Supervised Fine-Tuning (sft.py)"]
        D2 --> G
        G --> H["Fine-tuned Model"]
    end
    
    subgraph "Evaluation"
        F --> I["Pre-train Evaluation (eval_pretrain.py)"]
        H --> J["SFT Evaluation (eval.py)"]
    end
```

**Pipeline Flow Diagram**

Sources: [README.md:17-39]()

## Data Processing Pipeline

The data processing component handles two separate paths: one for pre-training and another for supervised fine-tuning (SFT).

```mermaid
flowchart LR
    subgraph "Raw Data Sources"
        A1["Chinese Wikipedia"]
        A2["Baidu Baike"]
        A3["C4_zh"]
        A4["WuDaoCorpora"]
        A5["Medical Datasets"]
    end
    
    subgraph "Data Cleaning (clear.py)"
        B1["Short Text Filtering"]
        B2["Minhash Deduplication"]
        B3["Simhash Deduplication"]
        B4["Format Conversion"]
    end
    
    subgraph "Pre-train Data Processing"
        C1["Tokenization (ChatGLM2)"]
        C2["Binary Format Conversion"]
    end
    
    subgraph "SFT Data Processing"
        D1["Alpaca-zh Processing"]
        D2["Bell Dataset Processing"]
        D3["Medical SFT Processing"]
    end
    
    A1 & A2 & A3 & A4 & A5 --> B1 & B2 & B3 & B4
    B1 & B2 & B3 & B4 --> C1 --> C2 --> E1["pretrain_data.bin"]
    B1 & B2 & B3 & B4 --> D1 & D2 & D3 --> E2["sft_data.csv"]
```

**Data Processing Flow Diagram**

Sources: [README.md:52-62](), [README.md:66-91](), [README.md:122-141]()

### Pre-training Data Process

For pre-training data, the following steps are implemented:

1. **Data Cleaning**: Raw text undergoes filtering to remove short texts and deduplication using Minhash or Simhash algorithms.
2. **Tokenization**: The cleaned data is tokenized using the ChatGLM2 tokenizer, which has a vocabulary size of 64,793 tokens.
3. **Binary Conversion**: Tokenized data is converted to a binary format (pretrain_data.bin) where:
   - Each token is represented as a uint16 integer (saving space compared to int32)
   - End-of-sample marker (`<eos>`) is added after each text sample
   - All samples are concatenated into a single array

This process creates a compact, efficient format for training the model on large amounts of text data.

Sources: [README.md:44-62](), [README.md:66-91]()

### SFT Data Process

For supervised fine-tuning data, the process is different:

1. **Data Collection**: SFT data comes from sources like alpaca-zh, bell datasets, and medical datasets.
2. **Structure Formation**: Each sample is structured with:
   - A prompt section
   - A beginning-of-sequence token (`<bos>`)
   - An answer section
   - An end-of-sequence token (`<eos>`)
3. **CSV Format**: The processed data is stored as a CSV file (sft_data.csv)

During training, the loss function is configured to mask the prompt portion, ensuring the model learns to predict only the answer portion.

Sources: [README.md:122-147]()

## Training Pipeline

The training pipeline consists of two primary stages: pre-training and supervised fine-tuning.

```mermaid
flowchart TD
    subgraph "Model Architecture"
        A1["Transformer (model.py)"]
        A2["Attention"]
        A3["Feed Forward"]
        A4["RoPE Embeddings"]
        A5["RMSNorm"]
        
        A1 --- A2 & A3 & A4 & A5
    end
    
    subgraph "Pre-training Phase"
        B1["Data Loading"]
        B2["Distributed Training"]
        B3["Gradient Accumulation"]
        B4["Checkpoint Saving"]
    end
    
    subgraph "SFT Phase"
        C1["Load Pre-trained Model"]
        C2["SFT Dataset Loading"]
        C3["Loss Masking"]
        C4["Fine-tuning Loop"]
    end
    
    D1["pretrain_data.bin"] --> B1
    B1 --> B2 --> B3 --> B4
    B4 --> D2["Pre-trained Model"]
    D2 --> C1
    D3["sft_data.csv"] --> C2
    C1 & C2 --> C3 --> C4
    C4 --> D4["Fine-tuned Model"]
```

**Training Pipeline Diagram**

Sources: [model.py:92-161](), [model.py:164-175](), [model.py:178-198](), [model.py:201-263](), [README.md:98-105](), [README.md:155-162]()

### Pre-training Stage

The pre-training stage trains the model to predict the next token in a sequence, allowing it to learn general language patterns and knowledge:

1. **Data Loading**: The binary pre-training data is loaded.
2. **Model Configuration**: Parameters like dimension size, number of layers, and number of attention heads are configured.
3. **Distributed Training**: For efficiency, training can be distributed across multiple GPUs using `torchrun`.
4. **Training Loop**: The model is trained to predict the next token in the sequence.
5. **Checkpointing**: Model weights are saved at regular intervals.

The pre-training process uses a standard causal language modeling objective where the model learns to predict the next token given previous tokens.

Sources: [README.md:98-105]()

### Supervised Fine-Tuning Stage

The supervised fine-tuning (SFT) stage adapts the pre-trained model to specific tasks:

1. **Pre-trained Model Loading**: The weights from the pre-trained model are loaded.
2. **SFT Dataset Loading**: The CSV file containing prompt-answer pairs is loaded.
3. **Loss Masking**: The loss function is configured to ignore tokens in the prompt section.
4. **Fine-tuning Loop**: The model is trained to generate appropriate answers given prompts.

This process teaches the model to follow instructions and generate helpful responses rather than just predict the next token.

Sources: [README.md:155-162]()

## Evaluation Pipeline

The evaluation process differs between pre-trained and fine-tuned models, reflecting their different purposes.

```mermaid
flowchart LR
    subgraph "Pre-trained Model Evaluation"
        A1["Model Loading"] --> A2["Text Continuation Task"]
        A2 --> A3["Quality Assessment"]
    end
    
    subgraph "Fine-tuned Model Evaluation"
        B1["Model Loading"] --> B2["Instruction Following Task"]
        B2 --> B3["Response Quality Assessment"]
    end
    
    C1["Pre-trained Model"] --> A1
    C2["Fine-tuned Model"] --> B1
```

**Evaluation Pipeline Diagram**

Sources: [README.md:191-211](), [README.md:226-267]()

### Pre-trained Model Evaluation

Pre-trained models are evaluated on their text continuation capabilities:

1. A prompt text is provided (e.g., "床前明月光，疑是地上霜。举头望明月，")
2. The model generates a continuation
3. The quality of continuation is assessed based on coherence and relevance

This evaluation tests the model's understanding of language patterns and general knowledge.

Sources: [README.md:191-211]()

### Fine-tuned Model Evaluation

Fine-tuned models are evaluated on their ability to follow instructions and generate appropriate responses:

1. A question or instruction is provided (e.g., medical questions)
2. The model generates a response
3. The response is assessed for accuracy, helpfulness, and relevance

This evaluation tests whether the model has successfully adapted to the specific tasks it was fine-tuned for.

Sources: [README.md:226-267]()

## Core Components and Data Flow

This diagram shows the relationships between core components and how data flows through the system:

```mermaid
flowchart TD
    subgraph "Data Components"
        A1["clear.py"]
        A2["data_process.py"]
        A3["sft_data_process.py"]
        A4["dataset.py"]
        A5["dataset_sft.py"]
    end
    
    subgraph "Model Components"
        B1["model.py"]
        B2["Transformer"]
        B3["Attention"]
        B4["FeedForward"]
        B5["chatglm_tokenizer"]
    end
    
    subgraph "Training Components"
        C1["pretrain.py"]
        C2["sft.py"]
    end
    
    subgraph "Evaluation Components"
        D1["eval_pretrain.py"]
        D2["eval.py"]
    end
    
    subgraph "Data Files"
        E1["pretrain_data.bin"]
        E2["sft_data.csv"]
        E3["Pre-trained Model Checkpoints"]
        E4["Fine-tuned Model Checkpoints"]
    end
    
    A1 --> A2 & A3
    A2 --> E1
    A3 --> E2
    E1 --> A4 --> C1
    E2 --> A5 --> C2
    
    B1 --> B2 --> B3 & B4
    B5 --> A2 & A3
    
    A4 & B1 --> C1 --> E3
    A5 & B1 & E3 --> C2 --> E4
    
    E3 --> D1
    E4 --> D2
```

**Core Components and Data Flow Diagram**

Sources: [model.py:92-161](), [model.py:164-175](), [model.py:178-198](), [model.py:201-263](), [README.md:22-24]()

### Key Component Descriptions

| Component | Description | Function |
|-----------|-------------|----------|
| `clear.py` | Data cleaning utility | Filters short texts and performs deduplication |
| `data_process.py` | Pre-training data processor | Tokenizes and converts text to binary format |
| `sft_data_process.py` | SFT data processor | Prepares prompt-answer pairs |
| `dataset.py` | Pre-training dataset handler | Loads binary data for training |
| `dataset_sft.py` | SFT dataset handler | Loads and processes CSV data for fine-tuning |
| `model.py` | Model definition | Implements the Transformer architecture |
| `pretrain.py` | Pre-training script | Handles pre-training workflow |
| `sft.py` | Fine-tuning script | Handles SFT workflow |
| `eval_pretrain.py` | Pre-train evaluation | Tests text continuation capabilities |
| `eval.py` | SFT evaluation | Tests instruction-following capabilities |

Sources: [README.md:17-39]()

## Workflow Usage Example

The practical workflow of the pipeline consists of the following steps:

1. **Data Preparation**:
   ```bash
   # Clean data (if needed)
   cd data_clean
   python clear.py
   
   # Process pre-training data
   python data_process.py
   
   # Process SFT data
   python sft_data_process.py
   ```

2. **Pre-training**:
   ```bash
   # For distributed training on 4 GPUs
   torchrun --standalone --nproc_per_node=4 pretrain.py
   ```

3. **Fine-tuning**:
   ```bash
   python sft.py
   ```

4. **Evaluation**:
   ```bash
   # Evaluate pre-trained model
   python eval_pretrain.py
   
   # Evaluate fine-tuned model
   python eval.py
   ```

This workflow allows users to train and evaluate models using their own data or the provided datasets.

Sources: [README.md:17-39]()

---

# Page: Transformer Model Architecture

# Transformer Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [model.py](model.py)

</details>



This document provides a technical explanation of the transformer model architecture used in the Baby-Llama2-Chinese project. The architecture is based on the Llama2 design and implements an auto-regressive language model optimized for Chinese language understanding and generation. For information about the training process, see [Pre-training Process](#4.1) and [Supervised Fine-Tuning](#4.2).

## Model Overview

The Baby-Llama2-Chinese project implements a decoder-only transformer architecture with several key components:

- Rotary Positional Embeddings (RoPE)
- Root Mean Square Layer Normalization (RMSNorm)
- Multi-head attention with optional grouped-query attention
- SwiGLU-like feed-forward networks

```mermaid
graph TD
    subgraph "Transformer Architecture"
        A["Input Tokens"] --> B["Token Embeddings"]
        B --> C["Dropout"]
        C --> D["Transformer Blocks × N"]
        D --> E["Final RMSNorm"]
        E --> F["Output Projection"] 
        F --> G["Output Logits"]
    end
```

Sources: [model.py:201-264]()

## Model Configuration

The model is configured through the `ModelArgs` dataclass which defines all hyperparameters:

```python
@dataclass
class ModelArgs:
    dim: int = 4096
    n_layers: int = 32
    n_heads: int = 32
    n_kv_heads: Optional[int] = None
    vocab_size: int = -1  # defined by tokenizer
    multiple_of: int = 256
    norm_eps: float = 1e-5
    max_seq_len: int = 2048
    dropout: float = 0.0
```

The project implements several model variants with different parameter sizes:

| Model Name | Parameters | Dimension | Layers | Heads | Max Seq Len |
|------------|------------|-----------|--------|-------|-------------|
| Llama2-Chinese-92M | ~92M | 512 | 8 | 8 | 512 |
| Llama2-Chinese-218M | ~218M | 1024 | 12 | 8 | 1024 |

Sources: [model.py:12-22](), [README.md:167-174]()

## Key Components

### RMSNorm

```mermaid
graph LR
    A["Input x"] --> B["Square x"]
    B --> C["Mean along dimension"]
    C --> D["Add epsilon"]
    D --> E["Square root"]
    E --> F["Reciprocal"]
    F --> G["Multiply with x"]
    G --> H["Multiply with weight parameter"]
    H --> I["Output"]
```

RMSNorm is a simplified version of Layer Normalization that normalizes by the root mean square of the inputs. It's implemented in the `RMSNorm` class.

Sources: [model.py:25-36]()

### Rotary Positional Embeddings (RoPE)

Instead of absolute positional embeddings added to the input, RoPE applies a rotation to the query and key vectors in the attention mechanism:

```mermaid
flowchart LR
    A["Pre-compute frequencies"] --> B["Apply rotation to query vectors"]
    A --> C["Apply rotation to key vectors"]
    B --> D["Transformed Query"]
    C --> E["Transformed Key"]
```

This encodes relative positions and improves the model's ability to understand positional relationships in text.

Sources: [model.py:39-79](), [model.py:132]()

### Attention Mechanism

The attention mechanism implements multi-head attention with support for grouped-query attention:

```mermaid
graph TD
    A["Input"] --> B["Project to Queries, Keys, Values"]
    B --> C["Apply RoPE to Q and K"]
    C --> D["Repeat K/V for grouped attention"]
    D --> E["Compute Attention Scores"]
    E --> F["Apply Causal Mask"]
    F --> G["Softmax"]
    G --> H["Dropout"]
    H --> I["MatMul with Values"]
    I --> J["Project to Output Dimension"]
    J --> K["Residual Dropout"]
    K --> L["Output"]
```

The model can use Flash Attention when available for better performance.

Sources: [model.py:92-161]()

### Feed-Forward Network

The feed-forward network uses a SwiGLU-like activation function:

```mermaid
flowchart LR
    A["Input"] --> B["Linear w1"]
    A --> C["Linear w3"]
    B --> D["SiLU Activation"]
    D --> E["Multiply"]
    C --> E
    E --> F["Linear w2"]
    F --> G["Dropout"]
    G --> H["Output"]
```

Sources: [model.py:164-176]()

## TransformerBlock Architecture

Each transformer block combines attention and feed-forward networks with residual connections:

```mermaid
flowchart TD
    A["Input"] --> B["RMSNorm"]
    B --> C["Attention"]
    C --> D["Residual Addition"]
    A --> D
    D --> E["RMSNorm"]
    E --> F["Feed Forward"]
    F --> G["Residual Addition"]
    D --> G
    G --> H["Output"]
```

Sources: [model.py:178-198]()

## Code to Architecture Mapping

This diagram shows how the code entities map to architectural components:

```mermaid
classDiagram
    class Transformer {
        +tok_embeddings: nn.Embedding
        +dropout: nn.Dropout
        +layers: nn.ModuleList
        +norm: RMSNorm
        +output: nn.Linear
        +forward(tokens, targets)
        +generate(idx, eos, max_new_tokens)
    }
    
    class TransformerBlock {
        +attention: Attention
        +feed_forward: FeedForward
        +attention_norm: RMSNorm
        +ffn_norm: RMSNorm
        +forward(x, freqs_cos, freqs_sin)
    }
    
    class Attention {
        +wq: nn.Linear
        +wk: nn.Linear
        +wv: nn.Linear
        +wo: nn.Linear
        +attn_dropout: nn.Dropout
        +resid_dropout: nn.Dropout
        +forward(x, freqs_cos, freqs_sin)
    }
    
    class FeedForward {
        +w1: nn.Linear
        +w2: nn.Linear
        +w3: nn.Linear
        +dropout: nn.Dropout
        +forward(x)
    }
    
    class RMSNorm {
        +weight: nn.Parameter
        +eps: float
        +forward(x)
    }
    
    Transformer "1" --o "n_layers" TransformerBlock : contains
    TransformerBlock "1" --o "1" Attention : has
    TransformerBlock "1" --o "1" FeedForward : has
    TransformerBlock "1" --o "2" RMSNorm : has
    Transformer "1" --o "1" RMSNorm : has
```

Sources: [model.py]()

## Forward Pass

The forward pass through the transformer model follows these steps:

1. Convert input tokens to embeddings: `h = self.tok_embeddings(tokens)`
2. Apply dropout: `h = self.dropout(h)`
3. Get pre-computed rotary positional embeddings for the sequence length
4. Process through each transformer block: `for layer in self.layers: h = layer(h, freqs_cos, freqs_sin)`
5. Apply final normalization: `h = self.norm(h)`
6. Project to vocabulary size to get logits: `logits = self.output(h)`
7. Calculate loss if targets are provided using cross-entropy loss

During inference, the model only computes the output for the last position to save computation.

Sources: [model.py:244-264]()

## Text Generation

The model implements autoregressive text generation through the `generate` method:

```mermaid
flowchart TD
    A["Input Context"] --> B["Forward Pass"]
    B --> C["Get Logits for Last Position"]
    C --> D["Apply Temperature"]
    D --> E["Optional Top-K Filtering"]
    E --> F["Sample Next Token"]
    F --> G["Append to Context"]
    G --> H{"EOS or Max Tokens?"}
    H -- "No" --> B
    H -- "Yes" --> I["Return Generated Sequence"]
```

The generation supports temperature sampling and top-K filtering to control output quality and diversity.

Sources: [model.py:308-341]()

## Model Initialization and Weight Tying

The model:
- Uses normal initialization for all weights (mean=0.0, std=0.02)
- Applies special scaled initialization to residual projections
- Implements weight tying between input embeddings and output projection
- Pre-computes rotary positional embedding frequencies during initialization

Sources: [model.py:217-242]()

## Performance Optimization

Several performance optimizations are implemented:

1. Optional Flash Attention for faster computation
2. Fused AdamW optimizer when available
3. Model Flops Utilization (MFU) estimation for measuring efficiency
4. Support for efficient weight export to binary format for C/C++ inference

Sources: [model.py:110-115](), [model.py:266-290](), [model.py:292-342]()

## Usage in the Project

The Transformer model is the core component of the Baby-Llama2-Chinese system, used for both pre-training on Chinese corpora and supervised fine-tuning (SFT) for instruction following. The architecture is adaptable to different model sizes (92M and 218M parameters) by adjusting the dimension, number of layers, and other hyperparameters.

For information about how the model is trained, see the [Pre-training Process](#4.1) and [Supervised Fine-Tuning](#4.2) wiki pages.

Sources: [README.md:46-98](), [README.md:108-162]()

---

# Page: Data Processing

# Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data_clean/clear.py](data_clean/clear.py)
- [data_clean/functions.py](data_clean/functions.py)
- [data_clean/logger.py](data_clean/logger.py)
- [data_process.py](data_process.py)

</details>



## Overview

This document describes the data processing pipeline for the Baby-Llama2-Chinese project. Data processing is a crucial component that transforms raw text corpora into formats suitable for model training. The pipeline handles both pre-training data and Supervised Fine-Tuning (SFT) data, applying different processing techniques for each purpose.

For information about the data cleaning process, see [Data Cleaning](#3.1).

Sources: [README.md:62-116]()

## Data Processing Pipeline

The data processing pipeline consists of several key stages, from raw data collection to preparing tokenized datasets ready for model training.

```mermaid
flowchart TD
    subgraph "Raw Data Sources"
        A["Chinese Wikipedia"] --> E
        B["Baidu Baike"] --> E
        C["C4_zh"] --> E
        D["WuDaoCorpora"] --> E
        MedData["Medical Datasets"] --> E
    end

    subgraph "Data Cleaning"
        E["Raw Text"] --> F["Short Text Filtering"]
        F --> G["Minhash/Simhash Deduplication"]
        G --> H["Format Conversion"]
    end

    subgraph "Pre-training Data Processing"
        H --> I["Tokenization with ChatGLM"]
        I --> J["Add <eos> Token"]
        J --> K["Convert to Binary Format (.bin)"]
        K --> L["Concatenate Data Files"]
        L --> M["pretrain_data.bin"]
    end

    subgraph "SFT Data Processing"
        N["Instruction Datasets"] --> O["Formatting Q&A Pairs"]
        O --> P["CSV Format Conversion"]
        P --> Q["sft_data.csv"]
    end

    M --> R["Pre-training"]
    Q --> S["Supervised Fine-Tuning"]
```

Sources: [README.md:66-116](), [data_process.py:1-278]()

## Data Sources

The project utilizes diverse Chinese language sources to ensure broad knowledge coverage and linguistic capabilities:

| Data Source | Description | Size |
|-------------|-------------|------|
| Wikipedia (中文) | Chinese Wikipedia articles | Part of pre-training corpus |
| Baidu Baike | Chinese encyclopedia similar to Baidu Baike | Part of pre-training corpus |
| C4_zh | Chinese subset of the Common Crawl Corpus | Part of pre-training corpus |
| WuDaoCorpora | Large-scale Chinese corpus from BAAI | 200G of text data |
| Medical datasets | Domain-specific medical text | For both pre-training and SFT |

Combined, these sources provide approximately 634 billion tokens after processing, serving as the foundation for model training.

Sources: [README.md:52-61]()

## Data Cleaning Process

Data cleaning is a critical first step that improves the quality of training data by removing low-quality or redundant content.

```mermaid
flowchart LR
    A["Raw Text Data"] --> B["Short Text Filtering"]
    B --> C["Duplicate Detection"]
    C --> D1["MinHash Deduplication"]
    C --> D2["SimHash Deduplication"]
    D1 --> E["Cleaned Data"]
    D2 --> E
    E --> F["Format Conversion to Parquet"]
```

### Short Text Filtering

Short texts with limited information value are removed from the dataset. The implementation sets a minimum character threshold (typically 15 characters) to filter out these texts.

### Deduplication Methods

The system implements two deduplication approaches:

1. **MinHash Deduplication**: Uses MinHash algorithm with Locality-Sensitive Hashing (LSH) to identify similar documents. More effective but computationally intensive.
   
2. **SimHash Deduplication**: A faster alternative that uses SimHash algorithm to detect near-duplicates based on the Hamming distance between hash values.

Experimental results on the Baidu Baike dataset show the following performance:

| Function | Purpose | Effect | Processing Time |
|----------|---------|--------|----------------|
| `process_baike()` | Short text filtering + format conversion | 5,634,898 → 3,605,212 texts | 552.046s |
| `remove_dataset_duplicate_rows()` | MinHash deduplication | 3,605,212 → 2,736,033 texts | 4 hours |
| `remove_dataset_duplicate_rows_simhash()` | SimHash deduplication | 3,605,212 → 3,548,779 texts | 23 minutes |

MinHash provides better deduplication but requires significantly more processing time compared to SimHash.

Sources: [data_clean/clear.py:28-477](), [data_clean/functions.py:60-155](), [README.md:66-90]()

## Pre-training Data Processing

Pre-training data processing transforms cleaned text into a tokenized format suitable for training a language model.

```mermaid
flowchart TD
    A["Cleaned Text Data"] --> B["ChatGLM Tokenizer"]
    B --> C["Tokenized Text"]
    C --> D["Add <eos> Token"]
    D --> E["Convert to Binary Format"]
    
    subgraph "Data Processing Functions"
        F["process_wiki_clean()"] --> J
        G["process_medical()"] --> J
        H["process_baidu()"] --> J
        I["process_c4()"] --> J
        W["process_wudao()"] --> J
        J["Processed Binary Files"]
    end
    
    J --> K["Concatenate Files"]
    K --> L["pretrain_data.bin"]
    
    L --> M["Pre-training Process"]
```

### Tokenization Approach

The project uses ChatGLM2-6B's tokenizer with a vocabulary size of 64,793 tokens. This tokenizer is chosen for its comprehensive Chinese vocabulary and efficient storage capabilities (each token requires only 2 bytes as uint16).

### Processing Functions

The `data_process.py` file contains several functions to process different data sources:

1. **`process_wiki_clean()`**: Processes Wikipedia data
2. **`process_medical()`**: Processes medical text data
3. **`process_baidu()`**: Processes Baidu Baike data
4. **`process_c4()`**: Processes C4_zh data
5. **`process_wudao()`**: Processes WuDaoCorpora data

Each function:
- Reads the raw text
- Tokenizes it using the ChatGLM tokenizer
- Appends an `<eos>` token to mark the end of each sample
- Converts the tokenized data to binary format
- Saves as .bin files

### Final Data Assembly

The final step concatenates all processed binary files into a single `pretrain_data.bin` file used for pre-training:

```python
data_lst = []
for data_path in tqdm(data_path_list):
    with open(data_path, 'rb') as f:
        data = np.fromfile(f, dtype=np.uint16)
        data_lst.append(data)
arr = np.concatenate(data_lst)
with open('./data/pretrain_data.bin', 'wb') as f:
    f.write(arr.tobytes())
```

This approach ensures efficient data loading during training.

Sources: [data_process.py:8-188](), [data_process.py:221-278](), [README.md:91-106]()

## SFT Data Processing

SFT (Supervised Fine-Tuning) data processing differs from pre-training data processing in that it requires maintaining the instruction-response structure.

### SFT Data Sources

The project uses two main categories of SFT data:

1. **General instruction following datasets**:
   - alpaca-zh (~50K instruction-response pairs)
   - bell dataset (~1M instruction-response pairs)

2. **Medical domain datasets**:
   - shibing624/medical
   - HuatuoGPT-sft-data-v1
   - DISC-Med-SFT
   - ChatMed_Consult-v0.3

### SFT Sample Construction

Unlike pre-training data, SFT data is not pre-tokenized. Instead, tokenization happens during dataloader construction. The sample structure follows this pattern:

- The prompt and answer are separated by a `<bos>` token
- The answer ends with an `<eos>` token
- When calculating loss, the prompt portion is masked, and only the answer portion contributes to the loss

The processing creates a CSV file containing the formatted instruction-response pairs ready for training.

```mermaid
flowchart TD
    A["Raw SFT Datasets"] --> B["Extract Q&A Pairs"]
    B --> C["Format with Special Tokens"]
    C --> D["Save as CSV"]
    D --> E["sft_data.csv"]
    
    E --> F["SFT DataLoader"]
    F --> G["Dynamic Tokenization"]
    G --> H["Create Attention Masks"]
    H --> I["SFT Training"]
    
    subgraph "Special Token Handling"
        J["Add <bos> between Q&A"]
        K["Add <eos> after answer"]
        L["Mask prompt tokens for loss"]
    end
    
    C --> J
    J --> K
    K --> D
    F --> L
```

The final SFT data structure allows the model to learn to generate appropriate responses following human instructions.

Sources: [README.md:108-153](), [README.md:122-153]()

## Data Processing Implementation

### Main Processing Functions

The core data processing logic is implemented in `data_process.py`, which contains functions for each data source:

| Function | Purpose |
|----------|---------|
| `process_wiki_clean()` | Process Wikipedia data |
| `process_medical()` | Process medical datasets |
| `process_baidu()` | Process Baidu Baike encyclopedia |
| `process_c4()` | Process C4_zh webtext |
| `process_wudao()` | Process WuDaoCorpora data |
| `sft_to_pretrain()` | Convert SFT data to pre-training format |

Each function follows a similar pattern:
1. Read the raw data
2. Tokenize text
3. Add an `<eos>` token
4. Filter out samples that are too short (< 5 tokens)
5. Convert to binary format and save

### Data Cleaning Implementation

The data cleaning logic is in `data_clean/clear.py` and includes:

1. **Short text filtering**: Removes texts shorter than a threshold
2. **Deduplication**: 
   - `remove_dataset_duplicate_rows()`: MinHash-based deduplication
   - `remove_dataset_duplicate_rows_simhash()`: SimHash-based deduplication

3. **Format conversion**:
   - Converts to Parquet format for efficient storage

The implementation includes additional helper functions in `data_clean/functions.py`:

| Class/Function | Purpose |
|----------------|---------|
| `DropDatasetDuplicate` | Implements MinHash-based deduplication |
| `DropDatasetDuplicate_SimHash` | Implements SimHash-based deduplication |
| `remove_duplicate_punctuation()` | Cleans redundant punctuation |
| `write_single_parquet_file()` | Saves data in Parquet format |

Sources: [data_process.py:8-188](), [data_clean/clear.py:28-477](), [data_clean/functions.py:60-155]()

## Data Processing Execution

To process the data for pre-training, the following steps are executed:

1. **Data Cleaning**:
```bash
cd data_clean
python clear.py
```

2. **Tokenization and Binary Conversion**:
```bash
python data_process.py
```

3. **SFT Data Processing**:
```bash
python sft_data_process.py
```

The output files include:
- `pretrain_data.bin`: Used for pre-training
- `sft_data.csv`: Used for supervised fine-tuning

Sources: [README.md:17-39](), [README.md:73-78](), [README.md:149-153]()

## Conclusion

The data processing pipeline is a critical component of the Baby-Llama2-Chinese project, preparing high-quality data for both pre-training and fine-tuning stages. The system implements robust cleaning, deduplication, and formatting techniques to optimize the training process and improve model quality.

By employing a combination of data sources and processing methods, the pipeline provides a comprehensive foundation for training Chinese language models capable of understanding and generating text across various domains.

---

# Page: Data Cleaning

# Data Cleaning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data_clean/clear.py](data_clean/clear.py)
- [data_clean/functions.py](data_clean/functions.py)
- [data_clean/logger.py](data_clean/logger.py)

</details>



This document details the data cleaning processes used in the Baby-Llama2-Chinese project. High-quality training data is essential for developing effective language models, and data cleaning serves as the critical first step in the data processing pipeline. This page covers the techniques used for filtering low-quality text, removing duplicates, and converting data formats to prepare text corpora for model pre-training.

For information about subsequent data processing steps, see [Pre-training Data Processing](#3.2) and [SFT Data Processing](#3.3).

## Overview of Data Cleaning Process

The data cleaning process in Baby-Llama2-Chinese consists of three main components:

1. **Text Filtering**: Removing short texts and normalizing punctuation
2. **Deduplication**: Eliminating duplicate or highly similar content using MinHash or SimHash algorithms
3. **Data Format Conversion**: Converting raw text data to efficient storage formats (primarily parquet)

```mermaid
flowchart TB
    subgraph "Data Cleaning Process"
        A["Raw Data Sources"] --> B["Text Filtering"]
        B --> C["Deduplication"]
        C --> D["Format Conversion"]
        D --> E["Cleaned Data"]
    end

    subgraph "Text Filtering Components"
        B --> F["Short Text Removal"]
        B --> G["Punctuation Normalization"]
    end

    subgraph "Deduplication Methods"
        C --> H["MinHash"]
        C --> I["SimHash"]
    end

    subgraph "Storage Formats"
        D --> J["Parquet Format"]
    end

    E --> K["Pre-training Processing"]
    E --> L["SFT Data Processing"]
```

Sources: [data_clean/clear.py:419-445](), [README.md:66-90]()

## Text Filtering

Text filtering is implemented through several functions that normalize and filter input text based on quality criteria.

### Short Text Filtering

Very short texts typically don't contain useful information for language model training. The system filters out texts below a configurable minimum length (default is 15 characters). This is implemented in the `process_baike` and `process_wiki` functions.

```mermaid
flowchart LR
    A["Input Text"] --> B{"Length >= min_length?"}
    B -->|Yes| C["Keep Text"]
    B -->|No| D["Discard Text"]
```

Sources: [data_clean/clear.py:345-350](), [data_clean/clear.py:435-439]()

### Punctuation Normalization

The system normalizes punctuation to improve text quality by:
1. Converting English punctuation to Chinese equivalents
2. Removing duplicate punctuation marks
3. Standardizing whitespace

These operations ensure consistent formatting across the corpus and reduce noise.

```mermaid
flowchart TB
    A["Raw Text"] --> B["Convert English to Chinese Punctuation"]
    B --> C["Remove Duplicate Punctuation"]
    C --> D["Standardize Whitespace"]
    D --> E["Normalized Text"]
```

Sources: [data_clean/clear.py:43-69]()

## Deduplication Techniques

Duplicate content can significantly impact model training by creating bias toward repeated information. The system implements two deduplication algorithms:

### MinHash Deduplication

MinHash is an efficient technique for estimating the Jaccard similarity between document sets. The system uses a MinHash LSH (Locality Sensitive Hashing) implementation to identify and remove duplicate or highly similar content.

```mermaid
flowchart TB
    A["Document Set"] --> B["Generate MinHash for Each Document"]
    B --> C["Store in LSH Data Structure"]
    C --> D["Query LSH for Similar Documents"]
    D --> E["Create Clusters of Similar Documents"]
    E --> F["Keep One Document from Each Cluster"]
```

Sources: [data_clean/functions.py:60-110](), [data_clean/clear.py:145-195]()

### SimHash Deduplication

SimHash is another algorithm for finding near-duplicate items quickly. It works by creating fingerprints of documents and comparing them using Hamming distance.

```mermaid
flowchart TB
    A["Document Set"] --> B["Generate SimHash Fingerprints"]
    B --> C["Compare Documents by Hamming Distance"]
    C --> D["Group Documents with Distance < Threshold"]
    D --> E["Keep One Document from Each Group"]
```

Sources: [data_clean/functions.py:113-155](), [data_clean/clear.py:198-242]()

## Data Format Conversion

### Parquet Format

The system converts processed data to the Parquet format, which offers several advantages:
- Columnar storage for better compression
- Reduced disk space requirements
- Faster read/write operations
- Support for efficient filtering and querying

```mermaid
flowchart LR
    A["Processed Text Data"] --> B["Convert to DataFrame"]
    B --> C["Write to Parquet Format"]
    C --> D["Compressed Storage"]
```

Sources: [data_clean/clear.py:85-94](), [README.md:89-90]()

## Performance Comparison

The performance of different data cleaning methods was evaluated on the Baidu Baike dataset (initially containing 5,634,898 rows):

| Function Name | Function Purpose | Effect | Processing Time |
|---------------|------------------|--------|----------------|
| `process_baike()` | Short text filtering + format conversion | 5,634,898 → 3,605,212 rows | 552.046 seconds |
| `remove_dataset_duplicate_rows()` | MinHash deduplication | 3,605,212 → 2,736,033 rows | 4 hours |
| `remove_dataset_duplicate_rows_simhash()` | SimHash deduplication | 3,605,212 → 3,548,779 rows | 23 minutes |

This comparison shows that:
1. Short text filtering removed approximately 36% of rows
2. MinHash deduplication removed approximately 24% of remaining rows after filtering
3. SimHash deduplication removed only about 1.6% of remaining rows after filtering
4. MinHash is more effective but significantly slower than SimHash

Sources: [README.md:79-91]()

## Implementation Details

### Key Functions and Classes

The data cleaning functionality is primarily implemented in three files:

1. `clear.py`: Contains the main data cleaning functions
2. `functions.py`: Contains helper functions and deduplication classes
3. `logger.py`: Contains logging functionality

Here's a detailed look at the key components:

```mermaid
classDiagram
    class "clear.py" {
        +remove_duplicate_punctuation()
        +convert_en_punctuation_to_zh_punct()
        +write_single_parquet_file()
        +process_baike()
        +process_wiki()
        +remove_dataset_duplicate_rows()
        +remove_dataset_duplicate_rows_simhash()
        +merge_dataset_as_single_file()
    }
    
    class "functions.py" {
        +DropDatasetDuplicate
        +DropDatasetDuplicate_SimHash
        +get_path_of_suffix_files()
    }
    
    class "logger.py" {
        +Logger
    }
    
    class "DropDatasetDuplicate" {
        +__init__(threshold, num_perm)
        +add_doc(index, doc)
        +get_duplicate_indexs()
    }
    
    class "DropDatasetDuplicate_SimHash" {
        +__init__(threshold, f)
        +get_features(s)
        +add_doc(index, doc)
    }
    
    class "Logger" {
        +__init__(logger_name, level, std_out, save2file, file_name)
        +info()
        +debug()
        +warning()
        +error()
    }
    
    "clear.py" --> "functions.py" : uses
    "clear.py" --> "logger.py" : uses
    "functions.py" --> "DropDatasetDuplicate"
    "functions.py" --> "DropDatasetDuplicate_SimHash"
    "logger.py" --> "Logger"
```

Sources: [data_clean/clear.py](), [data_clean/functions.py](), [data_clean/logger.py]()

### Text Processing Flow

The text processing flow varies slightly depending on the data source. Here's the flow for processing Baidu Baike data:

```mermaid
flowchart TD
    A["Raw Baidu Baike Data (.json)"] --> B["process_baike()"]
    B --> C["Parse JSON"]
    C --> D["Extract title and content"]
    D --> E["Remove duplicate punctuation"]
    E --> F{"Length >= min_length?"}
    F -->|Yes| G["Convert to DataFrame"]
    F -->|No| H["Discard"]
    G --> I["Write to Parquet"]
    I --> J["Filtered Data (.parquet)"]
    J --> K["remove_dataset_duplicate_rows()"]
    K --> L["Deduplicated Data"]
```

Sources: [data_clean/clear.py:419-448](), [data_clean/clear.py:145-195]()

## Usage Guide

To use the data cleaning functionality:

1. **Setup**: First ensure that all dependencies are installed and that the data paths are correctly configured in the functions.

2. **Running the cleaning process**:
   ```bash
   cd data_clean
   python clear.py
   ```

3. **Customizing the process**:
   - To process different datasets, modify the file paths in `process_baike()` or `process_wiki()`
   - To adjust filtering criteria, modify the `response_less_word` parameter (default: 15)
   - To adjust deduplication parameters:
     - For MinHash: modify `threshold` (default: 0.85) and `num_perm` (default: 256)
     - For SimHash: modify `threshold` (default: 3) and `f` (default: 128)

### Recommended Best Practices

Based on the performance comparison:

1. **Use Parquet format** for efficient storage - this can significantly reduce disk space requirements
2. **Use MinHash deduplication** when effectiveness is more important than processing time
3. **Use SimHash deduplication** when processing time is a more critical constraint
4. **Consider both methods in sequence** for large datasets - first use SimHash for fast initial deduplication, then apply MinHash for more thorough deduplication

Sources: [README.md:89-90](), [data_clean/clear.py:453-477]()

## Integration with Data Pipeline

The data cleaning stage integrates into the larger data processing pipeline as follows:

```mermaid
flowchart LR
    subgraph "Data Cleaning"
        A["Raw Data Sources"] --> B["Short Text Filtering"]
        B --> C["Punctuation Normalization"]
        C --> D["Deduplication (MinHash/SimHash)"]
        D --> E["Parquet Conversion"]
    end
    
    subgraph "Data Processing"
        E --> F["Pre-training Data Processing"]
        F --> G["Tokenization"]
        G --> H["Binary Format Conversion"]
    end
    
    subgraph "SFT Data Processing"
        E --> I["SFT Data Processing"]
        I --> J["Instruction Formatting"]
    end
    
    H --> K["Pre-training"]
    J --> L["Fine-tuning"]
```

Sources: [README.md:17-39](), [README.md:66-96]()

## Conclusion

Data cleaning is a critical first step in the language model training pipeline. The Baby-Llama2-Chinese project implements a comprehensive data cleaning process that includes short text filtering, punctuation normalization, and deduplication using MinHash and SimHash algorithms. This process significantly improves the quality of the training data by removing low-value and duplicate content, ultimately enhancing the model's performance.

The choice between MinHash and SimHash deduplication involves a trade-off between effectiveness and processing time, with MinHash being more thorough but slower, and SimHash being faster but less effective. The project recommends using Parquet format for efficient storage and provides flexibility to customize the cleaning process based on specific requirements.

---

# Page: Pre-training Data Processing

# Pre-training Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [chatglm_tokenizer/tokenization_chatglm.py](chatglm_tokenizer/tokenization_chatglm.py)
- [data_process.py](data_process.py)

</details>



This document explains how raw text data is processed for pre-training in the Baby-Llama2-Chinese project. The pre-processing pipeline converts various Chinese text corpora into a tokenized binary format that can be efficiently loaded during model pre-training. For information about data cleaning procedures that happen before this stage, see [Data Cleaning](#3.1). For SFT data processing, see [SFT Data Processing](#3.3).

## 1. Data Processing Pipeline Overview

The pre-training data processing pipeline consists of several key steps that transform raw text data into a format suitable for training the language model:

```mermaid
flowchart LR
    A["Raw Text Data"] --> B["Tokenization"]
    B --> C["Add EOS Token"]
    C --> D["Filter Short Texts"]
    D --> E["Concatenate Documents"]
    E --> F["Convert to uint16 Array"]
    F --> G["Save as Binary File"]
    
    style A stroke-width:2px
    style G stroke-width:2px
```

This pipeline is applied to each data source individually, and then the resulting binary files are combined into a single pre-training dataset.

Sources: [data_process.py:1-279]()

## 2. Data Sources

The Baby-Llama2-Chinese project uses multiple Chinese text corpora for pre-training, totaling approximately 634 billion tokens:

| Data Source | Description | Processing Function |
|-------------|-------------|---------------------|
| Wikipedia Chinese | Chinese Wikipedia data | `process_wiki_clean()` |
| Baidu Baike | Chinese Baidu Encyclopedia | `process_baidu()` |
| C4_zh | Chinese portion of the C4 dataset | `process_c4()` |
| WuDaoCorpora | 200GB dataset from BAAI | `process_wudao()` |
| Medical corpus | Medical domain texts | `process_medical()` |

Each data source is processed separately and then combined into a single binary file.

```mermaid
flowchart TD
    A["Wikipedia CN"] --> F["Tokenization & Binary Conversion"]
    B["Baidu Baike"] --> F
    C["C4_zh"] --> F
    D["WuDaoCorpora"] --> F
    E["Medical Texts"] --> F
    
    F --> G["Individual Binary Files"]
    G --> H["Concatenation"]
    H --> I["pretrain_data.bin"]
    
    style I stroke-width:2px
```

Sources: [data_process.py:8-221](), [README.md:52-62]()

## 3. Tokenization Process

### 3.1 Tokenizer

The project uses the ChatGLM2-6B tokenizer, which has a vocabulary size of 64,793. This vocabulary size is significant as it falls within the range of a uint16 (0-65535), allowing for efficient 2-byte token representation instead of the typical 4-byte integers.

```mermaid
flowchart LR
    A["Chinese Text"] --> B["ChatGLMTokenizer"]
    B --> C["Token IDs"]
    
    subgraph "ChatGLMTokenizer"
    D["SentencePieceProcessor"] --> E["Encode Text"]
    E --> F["Handle Special Tokens"]
    end
```

The tokenizer is initialized with:

```python
tokenizer = ChatGLMTokenizer(vocab_file='./chatglm_tokenizer/tokenizer.model')
```

Sources: [data_process.py:222](), [chatglm_tokenizer/tokenization_chatglm.py:63-257](), [README.md:48-50]()

### 3.2 Document Processing

For each document in the data sources, the processing follows these steps:

```mermaid
flowchart LR
    A["Text Document"] --> B["Tokenize with ChatGLM"]
    B --> C["Add <eos> Token"]
    C --> D["Filter if Length < 5"]
    D --> E["Add to Document IDs List"]
```

The code pattern used for processing each document follows this structure:

```python
text_id = tokenizer.encode(text, add_special_tokens=False)
text_id.append(tokenizer.special_tokens['<eos>'])
if len(text_id) > 5:
    doc_ids += text_id
```

This ensures each document is properly tokenized, terminated with an end-of-sequence token, and filtered for minimum quality.

Sources: [data_process.py:13-17](), [data_process.py:25-34](), [data_process.py:138-148]()

## 4. Binary Format Conversion

### 4.1 Conversion to uint16 Array

After tokenization, the token IDs are converted to a numpy uint16 array for efficient storage:

```mermaid
flowchart LR
    A["List of Token IDs"] --> B["Convert to numpy.uint16 Array"]
    B --> C["Write to Binary File"]
```

The code for this conversion is:

```python
arr = np.array(doc_ids, dtype=np.uint16)
with open(output_path, 'wb') as f:
    f.write(arr.tobytes())
```

Using uint16 (2 bytes per token) instead of int32 (4 bytes per token) reduces the storage requirements by 50%, which is significant given the large volume of data.

Sources: [data_process.py:18-20](), [data_process.py:35-37](), [README.md:92-93]()

### 4.2 Batch Processing for Large Datasets

For large datasets like Baidu Baike, the data is processed in batches to avoid memory issues:

```mermaid
flowchart TD
    A["Large Dataset"] --> B["Process in Batches"]
    B --> C["Batch 1"]
    B --> D["Batch 2"]
    B --> E["..."]
    B --> F["Batch N"]
    
    C & D & E & F --> G["Individual Binary Files"]
```

The `process_baidu()` function demonstrates this batch processing approach:

```python
if cnt % BATCH_SIZE == 0:
    batch_cnt += 1
    arr = np.array(doc_ids, dtype=np.uint16)
    doc_ids = []
    with open(output_path, 'wb') as f:
        f.write(arr.tobytes())
    del arr
```

Sources: [data_process.py:123-165]()

## 5. Combining Multiple Data Sources

### 5.1 Final Dataset Assembly

The final pre-training dataset is created by combining all the individual binary files:

```mermaid
flowchart TD
    A["List of Binary Files"] --> B["Load Individual Files"]
    B --> C["Concatenate Arrays"]
    C --> D["Save as pretrain_data.bin"]
```

This process is handled by the following code:

```python
data_lst = []
for data_path in data_path_list:
    with open(data_path, 'rb') as f:
        data = np.fromfile(f, dtype=np.uint16)
        data_lst.append(data)
arr = np.concatenate(data_lst)
with open('./data/pretrain_data.bin', 'wb') as f:
    f.write(arr.tobytes())
```

Sources: [data_process.py:234-278]()

### 5.2 Data Path Configuration

The binary files to be combined are specified in the `data_path_list`:

```python
data_path_list = [
    './data/baidubaike_563w_1.bin',
    './data/baidubaike_563w_2.bin',
    # ... other files
    './data/wudaocorpus_zh_16.bin',
]
```

This list can be modified to include or exclude specific data sources as needed.

Sources: [data_process.py:234-269]()

## 6. Usage Instructions

To process pre-training data, follow these steps:

1. Download raw data sources or processed binary files from the provided links
2. Place the data in the `./data/` directory
3. Update the `data_path_list` in `data_process.py` to match your downloaded files
4. Run the data processing script:

```bash
python data_process.py
```

The script will generate `pretrain_data.bin` in the `./data/` directory, which can then be used for pre-training the model.

Sources: [README.md:17-24](), [data_process.py:221-278]()

## 7. Memory and Storage Considerations

Processing large corpora requires significant memory and storage. The project employs several techniques to manage these resources:

1. **Batch processing**: Large datasets are processed in chunks to avoid memory overflow
2. **uint16 format**: Uses 2 bytes per token instead of 4 bytes
3. **Filtering short documents**: Removes low-quality content that would waste training resources

When working with the full 634 billion tokens corpus, expect the final binary file to be substantial in size (approximately 1.2TB in raw token form, optimized to around 118GB in compressed binary format).

Sources: [README.md:62-64](), [data_process.py:124-164]()

---

# Page: SFT Data Processing

# SFT Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [dataset_sft.py](dataset_sft.py)

</details>



This document details the Supervised Fine-Tuning (SFT) data processing workflow in the Baby-Llama2-Chinese project. It covers how instruction-response datasets are processed and formatted for fine-tuning the pre-trained language model. For information about pre-training data processing, see [Pre-training Data Processing](#3.2).

## Overview

The SFT data processing pipeline transforms raw instruction-response pairs from various datasets into a standardized format suitable for supervised fine-tuning. This process is critical for teaching the pre-trained model to follow instructions and generate helpful responses.

```mermaid
flowchart TD
    subgraph "SFT Data Sources"
        A["General Domain Data"]
        B["Medical Domain Data"]
    end
    
    subgraph "Data Processing"
        C["Data Loading"]
        D["Format Standardization"]
        E["Data Filtering"]
    end
    
    subgraph "Output"
        F["sft_data.csv"]
    end
    
    subgraph "Dataset Construction"
        G["SFTDataset Class"]
        H["Tokenization"]
        I["Loss Mask Creation"]
    end
    
    A --> C
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
```

Sources: [README.md:8-11](), [README.md:30-32]()

## SFT Data Sources

The project utilizes multiple SFT datasets, categorized into two main types:

### General Domain Data

These datasets contain general instruction-following examples:

| Dataset | Description |
|---------|-------------|
| alpaca-zh | ~50,000 Chinese instruction samples generated through GPT-4 self-instruct method |
| bell | ~1 million Chinese instruction samples from the BELLE project |

### Medical Domain Data

Specialized datasets for medical domain fine-tuning:

| Dataset | Description |
|---------|-------------|
| shibing624/medical | Medical instruction-response pairs |
| HuatuoGPT-sft-data-v1 | Medical conversation data from HuatuoGPT |
| DISC-Med-SFT | Medical instruction subset from DISC-Med |
| ChatMed_Consult-v0.3 | 549,326 real-world medical consultation samples with GPT-3.5 responses |

Sources: [README.md:126-140]()

## Data Processing Workflow

The SFT data processing pipeline converts raw instruction datasets into a standardized format for fine-tuning.

```mermaid
flowchart LR
    A["Raw Dataset Files"] --> B["sft_data_process.py"]
    B --> C["Data Loading"]
    C --> D["Format Normalization"]
    D --> E["Standard CSV Format"]
    E --> F["sft_data.csv"]
```

### Process Steps:

1. **Data Loading**: Load raw datasets from various sources
2. **Format Standardization**: Convert different dataset formats into a consistent prompt-answer structure
3. **CSV Generation**: Output a standardized CSV file containing all processed SFT samples

The processed data is saved to `sft_data.csv` in the `./sft_data` directory, which serves as the input for the fine-tuning process.

Sources: [README.md:30-32]()

## SFT Sample Structure

Each training example in the SFT dataset consists of a prompt-answer pair with specific formatting requirements.

```mermaid
graph TD
    subgraph "SFT Sample Structure"
        A["Prompt"] --> B["<bos> token"]
        B --> C["Answer"]
        C --> D["<eos> token"]
    end
    
    subgraph "Loss Masking"
        E["Prompt tokens: masked (loss=0)"]
        F["Answer tokens: unmasked (loss=1)"]
    end
    
    A --- E
    C --- F
```

### Key Components:

- **Prompt**: The instruction or question text
- **Answer**: The desired model response
- **Special Tokens**:
  - `<bos>`: Marks the boundary between prompt and answer
  - `<eos>`: Marks the end of the sample

### Loss Masking

During training, loss is calculated only on the answer portion of each sample:
- Prompt tokens are masked (loss weight = 0)
- Answer tokens are unmasked (loss weight = 1)

This approach trains the model to generate appropriate answers given prompts, without trying to learn to predict the prompts themselves.

Sources: [README.md:145-147](), [dataset_sft.py:37-45]()

## SFT Dataset Implementation

The `SFTDataset` class handles the runtime processing of SFT data during model training.

```mermaid
classDiagram
    class SFTDataset {
        +DataFrame df
        +Tokenizer tokenizer
        +int max_length
        +int prompt_max_len
        +int answer_max_len
        +__init__(df, tokenizer, max_length, prompt_max_len, answer_max_len)
        +__len__()
        +__getitem__(index)
    }
    
    class DataLoader {
        +Dataset dataset
        +int batch_size
        +bool shuffle
    }
    
    SFTDataset --> DataLoader
```

### Implementation Details:

1. **Initialization**: Takes a dataframe of prompt-answer pairs, tokenizer, and length parameters
2. **Item Processing**:
   - Tokenizes prompt and answer texts
   - Applies length truncation if needed
   - Combines tokens with special markers: `prompt + <bos> + answer + <eos>`
   - Creates loss mask based on context length
   - Prepares input IDs and target IDs for training
   - Returns input tensor, target tensor, and loss mask tensor

### Sample Construction Process:

```
1. Read prompt-answer pair from CSV
2. Tokenize prompt and answer separately
3. Truncate if exceeding maximum lengths
4. Concatenate: prompt + <bos> + answer + <eos>
5. Create loss mask (0s for prompt, 1s for answer)
6. Prepare input and target sequences for next-token prediction
```

Sources: [dataset_sft.py:8-52]()

## Running SFT Data Processing

To process SFT data in the Baby-Llama2-Chinese project:

1. The script processes alpaca-zh and bell datasets for general domain fine-tuning, or medical datasets for medical domain fine-tuning
2. Run the processing script:
   ```
   python sft_data_process.py
   ```
3. The processed data is saved to `./sft_data/sft_data.csv`
4. This file is then used as input for the SFT fine-tuning process

The resulting dataset CSV file contains standardized prompt-answer pairs that can be directly fed into the fine-tuning pipeline through the `SFTDataset` class implementation.

Sources: [README.md:30-32](), [README.md:150-152]()

## Technical Considerations

1. **Memory Usage**: The dataset implements length truncation to handle varied-length texts within fixed context windows
2. **Tokenization**: Uses ChatGLM2-6B tokenizer for consistent tokenization across the pipeline
3. **Loss Calculation**: Implements selective loss masking to focus training only on predicting answers rather than prompts
4. **Padding**: Handles variable-length sequences with padding for batch processing

These technical considerations ensure efficient and effective processing of SFT data for training the language model to respond to instructions.

Sources: [dataset_sft.py:31-45](), [README.md:48-50]()

---

# Page: Model Training

# Model Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pretrain.py](pretrain.py)
- [sft.py](sft.py)

</details>



This page provides a detailed overview of the model training process in the Baby-Llama2-Chinese project. It covers both pre-training and supervised fine-tuning workflows, explaining the implementations, configurations, and optimizations used to train Chinese language models. For information about data preparation before training, see [Data Processing](#3).

## Introduction to Training Workflow

Baby-Llama2-Chinese implements a two-stage training approach:

1. **Pre-training**: Training the model from scratch on a large corpus of Chinese text data to learn general language patterns and knowledge
2. **Supervised Fine-tuning (SFT)**: Adapting the pre-trained model to follow instructions and generate helpful responses using curated instruction-response pairs

The system supports training on both single and multiple GPUs through PyTorch's Distributed Data Parallel (DDP) framework.

```mermaid
flowchart TD
    subgraph "Pre-training"
        A["Pre-training Data (bin format)"] --> B["PretrainDataset"]
        B --> C["DataLoader"]
        C --> D["Transformer Model"]
        D --> E["Next Token Prediction Loss"]
        E --> F["Optimizer Update"]
        F --> G["Save Checkpoints"]
    end
    
    subgraph "Supervised Fine-tuning"
        H["SFT Data (CSV format)"] --> I["SFTDataset"]
        I --> J["DataLoader"]
        G --> K["Load Pre-trained Model"]
        J --> K
        K --> L["Masked Loss (only on responses)"]
        L --> M["Optimizer Update"]
        M --> N["Fine-tuned Model"]
    end
```

Sources: [pretrain.py:299-301](), [sft.py:293]()

## Pre-training Process

The pre-training process trains a transformer model from scratch using next-token prediction on a large corpus of Chinese text data. This enables the model to learn language patterns, grammar, and factual knowledge embedded in the training data.

### Pre-training Configuration

The pre-training configuration includes:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| max_seq_len | Maximum sequence length | 512 or 1024 |
| dim | Model dimension size | 512 or 1024 |
| n_layers | Number of transformer layers | 8 or 12 |
| n_heads | Number of attention heads | 8 |
| batch_size | Batch size per GPU | 32 |
| learning_rate | Maximum learning rate | 3e-4 |
| weight_decay | AdamW weight decay | 1e-1 |
| grad_clip | Gradient clipping threshold | 1.0 |
| max_epoch | Maximum training epochs | 1 |

Sources: [pretrain.py:174-191]()

### Pre-training Data Pipeline

```mermaid
flowchart LR
    A["Binary Data Files"] --> B["PretrainDataset"]
    B --> C["Distributed Sampler (if DDP)"]
    C --> D["DataLoader"]
    D --> E["Transformer Model"]
    E --> F["Next Token Prediction Loss"]
```

The pre-training data pipeline loads tokenized data from binary files into memory-mapped arrays for efficient processing. This approach allows the system to handle large datasets without loading everything into memory at once.

Sources: [pretrain.py:273-291]()

### Training Loop Implementation

The training loop in pre-training follows these steps:

1. **Batch Preparation**: Load data batches from the DataLoader
2. **Forward Pass**: Process input sequences through the transformer model
3. **Loss Calculation**: Calculate the next token prediction loss
4. **Backward Pass**: Compute gradients with respect to the loss
5. **Optimization**: Update model parameters using the AdamW optimizer
6. **Checkpointing**: Save model checkpoints at regular intervals

```mermaid
flowchart TD
    A["Start Training"] --> B["For each epoch"]
    B --> C["For each batch"]
    C --> D["Move data to GPU"]
    D --> E["Calculate learning rate"]
    E --> F["Forward pass"]
    F --> G["Calculate loss"]
    G --> H["Backward pass"]
    H --> I["Gradient accumulation check"]
    I -->|Yes| J["Clip gradients"]
    J --> K["Optimizer step"]
    K --> L["Zero gradients"]
    I -->|No| C
    C --> M["Save checkpoint"]
    M --> B
    B --> N["End Training"]
```

Sources: [pretrain.py:49-106]()

### Learning Rate Scheduling

The pre-training process uses a learning rate schedule consisting of:

1. Linear warmup for the first `warmup_iters` iterations
2. Cosine decay from the peak learning rate to the minimum learning rate

```mermaid
flowchart LR
    A["Current Iteration"] --> B{"< warmup_iters?"}
    B -->|Yes| C["Linear Warmup"]
    B -->|No| D{"> lr_decay_iters?"}
    D -->|Yes| E["Return min_lr"]
    D -->|No| F["Cosine Decay"]
    C --> G["Calculate LR"]
    F --> G
    E --> G
```

Sources: [pretrain.py:36-47]()

### Distributed Training

The codebase supports distributed training across multiple GPUs using PyTorch's DistributedDataParallel (DDP). This allows efficient scaling of training to multiple GPUs and machines.

```mermaid
flowchart TD
    A["Initialize Process Group"] --> B["Set up DDP Environment"]
    B --> C["Create Model"]
    C --> D["Move Model to GPU"]
    D --> E["Wrap Model in DDP"]
    E --> F["Initialize Distributed Sampler"]
    F --> G["Training Loop"]
    G --> H["Synchronize Gradients"]
    H --> I["Update Model Parameters"]
```

Key DDP features implemented:
- Process group initialization with NCCL backend for NVIDIA GPUs
- Distributed samplers to ensure each GPU processes different data
- Gradient synchronization across devices

Sources: [pretrain.py:225-246](), [pretrain.py:313-319]()

## Supervised Fine-tuning Process

Supervised fine-tuning adapts the pre-trained model to follow instructions and generate helpful responses using instruction-response pairs.

### SFT Configuration

The SFT configuration includes:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| max_seq_len | Maximum sequence length | 512 |
| learning_rate | Maximum learning rate | 2e-5 |
| weight_decay | AdamW weight decay | 1e-4 |
| max_epoch | Maximum training epochs | 2 |
| batch_size | Batch size per GPU | 32 |

Sources: [sft.py:166-185]()

### SFT Data Structure

The SFT data is structured as instruction-response pairs in CSV format. The model is trained to predict the response given the instruction.

```mermaid
flowchart TD
    A["CSV Data (prompt, answer)"] --> B["SFTDataset"]
    B --> C["Tokenization"]
    C --> D["Format Data as:
    [prompt tokens]<bos>[answer tokens]<eos>"]
    D --> E["Create Loss Mask
    0 for prompt, 1 for answer"]
    E --> F["Return Input Tokens, Target Tokens, and Loss Mask"]
```

Sources: [sft.py:257-273]()

### Loss Masking

A key difference in SFT is the use of loss masking, where the loss is only calculated on the response tokens, not the instruction tokens. This focuses the training on generating good responses rather than predicting the instructions.

```mermaid
flowchart LR
    A["Model Output Logits"] --> B["Cross Entropy Loss"]
    C["Loss Mask"] --> D["Apply Mask to Loss"]
    B --> D
    D --> E["Calculate Final Loss"]
```

Sources: [sft.py:68-70]()

### Loading Pre-trained Weights

The SFT process starts by loading weights from a pre-trained model checkpoint before fine-tuning.

```mermaid
flowchart TD
    A["Initialize Model Architecture"] --> B["Load Pre-trained Weights"]
    B --> C["Move Model to GPU"]
    C --> D["Configure Optimizer"]
    D --> E["Begin Fine-tuning"]
```

Sources: [sft.py:293]()

## Optimization Techniques

Both pre-training and SFT employ several optimization techniques to improve training efficiency and model performance:

### Mixed Precision Training

The system uses mixed precision training with float16 to reduce memory usage and increase training speed. A GradScaler is used to prevent underflow issues.

```mermaid
flowchart TD
    A["Model Forward Pass (fp16)"] --> B["Calculate Loss"]
    B --> C["Scale Loss"]
    C --> D["Backward Pass"]
    D --> E["Unscale Gradients"]
    E --> F["Clip Gradients"]
    F --> G["Optimizer Step"]
    G --> H["Update Scaler"]
```

Sources: [pretrain.py:305](), [sft.py:296]()

### Gradient Accumulation

Gradient accumulation is implemented to simulate larger batch sizes on limited GPU memory by accumulating gradients over multiple forward and backward passes before updating the model.

```mermaid
flowchart TD
    A["Process Batch"] --> B["Forward Pass"]
    B --> C["Calculate Loss"]
    C --> D["Scale Loss by 1/accumulation_steps"]
    D --> E["Backward Pass"]
    E --> F{"Accumulated enough steps?"}
    F -->|No| A
    F -->|Yes| G["Optimizer Step"]
    G --> H["Zero Gradients"]
    H --> A
```

Sources: [pretrain.py:73-82]()

### Gradient Clipping

Gradient clipping is used to prevent exploding gradients, especially important during the early stages of pre-training.

Sources: [pretrain.py:75-77](), [sft.py:78-80]()

## Model Checkpointing

Both pre-training and SFT save model checkpoints at regular intervals and at the end of each epoch.

```mermaid
flowchart TD
    A["Training Loop"] --> B{"Regular Checkpoint?"}
    B -->|Yes| C["Save Model State"]
    B -->|No| D{"End of Epoch?"}
    D -->|Yes| E["Save Epoch Checkpoint"]
    D -->|No| A
    C --> A
    E --> A
```

Pre-training saves checkpoints both at regular intervals (controlled by the `save_interval` parameter) and at the end of each epoch. SFT primarily saves checkpoints at the end of each epoch.

Sources: [pretrain.py:96-105](), [pretrain.py:327-331](), [sft.py:319-323]()

## Summary

The Baby-Llama2-Chinese training system implements a comprehensive two-stage approach:

1. **Pre-training** builds a foundation model with general Chinese language understanding
2. **Supervised Fine-tuning** adapts the model to follow instructions and generate helpful responses

The system incorporates modern training optimizations including:
- Distributed training with DDP
- Mixed precision training
- Learning rate scheduling with warmup and decay
- Gradient accumulation and clipping

This approach allows for training effective Chinese language models even with limited computational resources.

---

# Page: Pre-training Process

# Pre-training Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dataset.py](dataset.py)
- [pretrain.py](pretrain.py)

</details>



This document describes the pre-training process for the Baby-Llama2-Chinese model. It covers the data loading, model initialization, training loop, optimization strategies, learning rate scheduling, and distributed training setup used for pre-training the transformer model. For information about supervised fine-tuning, see [Supervised Fine-Tuning](#4.2).

## Overview

The pre-training process trains a transformer model to predict the next token in a sequence using a large corpus of Chinese text. The process is implemented in the `pretrain.py` script, which handles model initialization, data loading, optimization, and training loop management.

```mermaid
flowchart TD
    subgraph "Pre-training Process Flow"
        A["Data Loading<br>(PretrainDataset)"] --> B["Model Initialization<br>(Transformer)"]
        B --> C["Training Loop<br>(train_epoch)"]
        C --> D["Forward Pass"]
        D --> E["Loss Computation"]
        E --> F["Backward Pass"]
        F --> G["Optimization Step<br>(AdamW)"]
        G --> |"Next Batch"| D
        C --> H["Checkpoint Saving"]
        C --> I["Learning Rate Scheduling<br>(get_lr)"]
        I --> D
    end
```

Sources: [pretrain.py:49-105](), [pretrain.py:36-47]()

## Data Loading

Pre-training data is loaded using the `PretrainDataset` class which processes binary token files into training samples for next token prediction.

```mermaid
flowchart LR
    subgraph "Data Loading Pipeline"
        A["Binary Data Files<br>(pretrain_data.bin)"] --> B["PretrainDataset"]
        B --> C["Memory Mapping<br>(np.memmap)"]
        C --> D["Data Shaping<br>(reshape to max_length)"]
        D --> E["Batch Generation"]
        E --> F["X: tokens[:-1]<br>Y: tokens[1:]"]
    end
```

Key features of the data loading process:

- **Binary Data**: The model trains on pre-tokenized data stored in binary format
- **Memory Mapping**: For efficient handling of large datasets using `numpy.memmap`
- **Auto-shaping**: Data is automatically shaped into sequences of fixed length (`max_length`)
- **Next Token Prediction**: For each sequence, input X is tokens[:-1] and target Y is tokens[1:]

Sources: [dataset.py:9-40](), [pretrain.py:273-291]()

## Model Initialization

The model can be initialized in two ways:

1. **From scratch**: Creating a new model with randomly initialized weights
2. **Resume training**: Loading a previously saved checkpoint

```mermaid
flowchart TD
    subgraph "Model Initialization"
        A["init_model()"] --> B{"init_from?"}
        B -->|"scratch"| C["Create new Transformer<br>with ModelArgs"]
        B -->|"resume"| D["Load checkpoint<br>from ckpt.pt"]
        D --> E["Extract model_args<br>from checkpoint"]
        E --> F["Create Transformer<br>with saved args"]
        F --> G["Load state_dict"]
    end
```

The model configuration includes parameters such as:
- `dim`: Model dimension (512)
- `n_layers`: Number of transformer layers (8)
- `n_heads`: Number of attention heads (8)
- `vocab_size`: Size of vocabulary (64793)
- `max_seq_len`: Maximum sequence length (512)
- `dropout`: Dropout rate (0.0 for pre-training)

Sources: [pretrain.py:129-170](), [pretrain.py:182-191]()

## Training Loop

The training loop is implemented in the `train_epoch` function. For each epoch, it:

1. Iterates through batches of data
2. Updates learning rate according to schedule
3. Performs forward pass with optional mixed precision
4. Calculates loss and performs backward pass
5. Handles gradient accumulation and updates model parameters
6. Logs progress and saves checkpoints periodically

The core logic of the training loop includes handling gradient accumulation, where multiple forward and backward passes are performed before updating the model parameters.

Sources: [pretrain.py:49-105]()

## Learning Rate Scheduling

The pre-training process uses a learning rate schedule that combines:
- Linear warmup at the beginning
- Cosine decay after warmup
- Minimum learning rate floor

```mermaid
flowchart LR
    subgraph "Learning Rate Schedule"
        A["Current Iteration"] --> B{"it < warmup_iters?"}
        B -->|"Yes"| C["Linear Warmup:<br>lr * it / warmup_iters"]
        B -->|"No"| D{"it > lr_decay_iters?"}
        D -->|"Yes"| E["Minimum Learning Rate:<br>min_lr"]
        D -->|"No"| F["Cosine Decay:<br>min_lr + coeff * (lr - min_lr)"]
    end
```

Learning rate parameters:
- `learning_rate`: 3e-4 (maximum learning rate)
- `warmup_iters`: 1000 (iterations for warmup)
- `lr_decay_iters`: 80000 (iterations for decay)
- `min_lr`: 1e-5 (minimum learning rate)

Sources: [pretrain.py:36-47](), [pretrain.py:193-203]()

## Optimization

The optimization process uses:

- **AdamW Optimizer**: With weight decay of 0.1, β₁ = 0.9, β₂ = 0.95
- **Gradient Clipping**: Set to 1.0 to prevent exploding gradients
- **Mixed Precision Training**: Using GradScaler for float16 precision
- **Gradient Accumulation**: To simulate larger batch sizes

```mermaid
flowchart TD
    subgraph "Optimization Process"
        A["Forward Pass<br>(model)"] --> B["Loss Calculation<br>(raw_model.last_loss)"]
        B --> C["Scale Loss<br>(scaler.scale)"]
        C --> D["Backward Pass<br>(.backward())"]
        D --> E{"Accumulation<br>Complete?"}
        E -->|"No"| A
        E -->|"Yes"| F{"grad_clip != 0?"}
        F -->|"Yes"| G["Gradient Clipping<br>(clip_grad_norm_)"]
        F -->|"No"| H["Optimizer Step<br>(scaler.step)"]
        G --> H
        H --> I["Scaler Update<br>(scaler.update)"]
        I --> J["Zero Gradients<br>(optimizer.zero_grad)"]
    end
```

Sources: [pretrain.py:71-82](), [pretrain.py:194-198]()

## Distributed Training

The pre-training process supports distributed training across multiple GPUs using PyTorch's DistributedDataParallel (DDP):

```mermaid
flowchart TD
    subgraph "Distributed Training Setup"
        A["Check DDP<br>Environment"] --> B{"ddp?"}
        B -->|"Yes"| C["Initialize Process Group<br>(init_process_group)"]
        C --> D["Set Device Mapping<br>(cuda:{local_rank})"]
        D --> E["Create Model"]
        E --> F["Wrap Model in DDP<br>(DDP wrapper)"]
        F --> G["Configure DDP Ignores<br>(freqs_cis buffer)"]
        G --> H["Create DistributedSampler"]
        H --> I["Training Loop"]
        I --> J["Synchronize Gradients<br>(require_backward_grad_sync)"]
        B -->|"No"| K["Single GPU Training"]
        K --> I
    end
```

Key DDP features:
- Uses different backends based on OS: 'gloo' for Windows, 'nccl' for Linux
- Sets device mapping based on local rank
- Configures gradient synchronization for efficiency
- Handles checkpoint saving from master process only
- Automatically scales effective batch size by world size

Sources: [pretrain.py:225-246](), [pretrain.py:313-321](), [pretrain.py:58-64]()

## Checkpointing

The pre-training process saves checkpoints at:
- Regular intervals during training (based on `save_interval`)
- The end of each epoch

In distributed training, only the master process (rank 0) saves checkpoints to avoid conflicts.

Sources: [pretrain.py:96-105](), [pretrain.py:327-331]()

## Implementation Details

### Training Configuration

The pre-training configuration includes:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `max_epoch` | 1 | Number of training epochs |
| `batch_size` | 32 | Batch size per GPU |
| `gradient_accumulation_steps` | 1 | Steps for gradient accumulation |
| `max_seq_len` | 512 | Maximum sequence length |
| `dim` | 512 | Model dimension |
| `n_layers` | 8 | Number of transformer layers |
| `n_heads` | 8 | Number of attention heads |
| `learning_rate` | 3e-4 | Maximum learning rate |
| `weight_decay` | 1e-1 | Weight decay for AdamW |
| `grad_clip` | 1.0 | Gradient clipping value |
| `dtype` | 'float16' | Data type for training |

The effective batch size is calculated as:
```
effective_batch_size = batch_size * gradient_accumulation_steps * world_size
```

Where `world_size` is the number of GPUs used in distributed training.

Sources: [pretrain.py:172-209]()

### Data and Model Paths

Pre-training data is loaded from binary files, with paths specified in a list:
```python
data_path_list = [
    './data/pretrain_data.bin'
    # Other data paths can be added here
]
```

Model checkpoints are saved in the `out/pretrain` directory.

Sources: [pretrain.py:273-280](), [pretrain.py:220-222]()

## Performance Considerations

The pre-training process includes several optimizations for performance:
- **Memory Mapping**: Enables efficient loading of large datasets
- **Mixed Precision**: Uses float16 precision with gradient scaling
- **Gradient Accumulation**: Simulates larger batch sizes
- **Distributed Training**: Scales across multiple GPUs
- **Efficient Checkpointing**: Saves at intervals rather than every step

Sources: [dataset.py:13-17](), [pretrain.py:264-268]()

---

# Page: Supervised Fine-Tuning

# Supervised Fine-Tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [dataset_sft.py](dataset_sft.py)
- [sft.py](sft.py)

</details>



This document covers the supervised fine-tuning (SFT) process in the Baby-Llama2-Chinese project. SFT is a critical stage that transforms a pre-trained language model into an instruction-following assistant capable of generating helpful responses. For information about the pre-training process, see [Pre-training Process](#4.1).

## Overview of Supervised Fine-Tuning

Supervised Fine-Tuning is the process of teaching a pre-trained language model to follow instructions and generate appropriate responses. While pre-training helps the model learn language patterns and knowledge, SFT focuses on aligning the model's outputs with human expectations by training on instruction-response pairs.

```mermaid
flowchart LR
    subgraph "Pre-training"
        A["Pre-trained Model"] --> B["General Language Knowledge"]
    end
    
    subgraph "Supervised Fine-Tuning"
        A --> C["SFT Process"]
        D["Instruction-Response Pairs"] --> C
        C --> E["Instruction-Following Model"]
    end
    
    style A stroke-width:2px
    style C stroke-width:2px
    style E stroke-width:2px
```

Sources: [README.md:106-117](), [sft.py:101-315]()

## SFT Data Processing

The Baby-Llama2-Chinese project uses two main categories of SFT data:

1. **General-purpose conversation data**:
   - alpaca-zh: ~50,000 instruction-following samples based on the Alpaca methodology
   - bell: ~1 million Chinese instruction data from the BELLE project

2. **Medical domain-specific data**:
   - shibing624/medical
   - HuatuoGPT-sft-data-v1
   - DISC-Med-SFT
   - ChatMed_Consult-v0.3

The data processing script `sft_data_process.py` converts these datasets into a standardized CSV format with prompt and answer columns, which is then used for fine-tuning.

```mermaid
flowchart TD
    subgraph "Data Sources"
        A["alpaca-zh Dataset"]
        B["bell Dataset"]
        C["Medical Datasets"]
    end
    
    subgraph "Processing"
        D["sft_data_process.py"]
    end
    
    subgraph "Output"
        E["sft_data.csv"]
    end
    
    A --> D
    B --> D
    C --> D
    D --> E
    E --> F["SFTDataset"]
    F --> G["DataLoader"]
    G --> H["SFT Training Loop"]
```

Sources: [README.md:108-140]()

## SFT Dataset Construction

The `SFTDataset` class in `dataset_sft.py` handles the creation of training samples from the processed data file.

### Input Format and Loss Masking

A crucial aspect of SFT is that the model should learn to generate only the answer part, not replicate the input prompt. This is achieved through loss masking:

```mermaid
flowchart LR
    subgraph "SFT Sample Format"
        A["Prompt Tokens"]
        B["<bos> Token"]
        C["Answer Tokens"]
        D["<eos> Token"]
        A --> B --> C --> D
    end
    
    subgraph "Loss Mask"
        E["0 0 0 ... 0"] 
        F["1 1 1 ... 1"]
        G["0"]
        E --> F --> G
    end
    
    A -.-> E
    B -.-> |"Transition"| F
    C -.-> F
    D -.-> G
    
    H["Only answer tokens\ncontribute to loss"] -.-> F
```

Each training sample consists of:
1. Tokenized prompt (context)
2. A beginning-of-response token `<bos>`
3. Tokenized answer
4. An end-of-sequence token `<eos>`

During training, a loss mask is created where:
- Prompt tokens (including the context) have mask value 0
- Answer tokens have mask value 1
- Padding tokens have mask value 0

This ensures the model only learns to predict the answer part correctly.

Sources: [dataset_sft.py:9-52]()

### Sample Construction Process

The following diagram shows how each training sample is constructed:

```mermaid
flowchart TD
    A["DataFrame with\nprompt and answer columns"] --> B["Tokenize prompt and answer"]
    B --> C["Truncate if exceeding max length"]
    C --> D["Combine: prompt + <bos> + answer + <eos>"]
    D --> E["Create input sequence X\n(all tokens except last)"]
    D --> F["Create target sequence Y\n(all tokens except first)"]
    D --> G["Create loss_mask\n(0 for prompt, 1 for answer)"]
    E & F & G --> H["Return X, Y, loss_mask"]
```

Sources: [dataset_sft.py:27-52]()

## Fine-Tuning Process

### Model Initialization and Training Loop

The SFT process begins by initializing the model architecture, either from scratch or by loading pre-trained weights:

```mermaid
flowchart TD
    A["init_model()"] --> B{"init_from?"}
    B -->|"scratch"| C["Initialize new model"]
    B -->|"resume"| D["Load checkpoint"]
    C & D --> E["Load pre-trained weights\nfrom pre-training step"]
    E --> F["Move model to device (GPU)"]
    F --> G["Configure optimizer"]
    G --> H["Training loop"]
    
    subgraph "Training Loop (train_epoch)"
        I["Get batch (X, Y, loss_mask)"] --> J["Forward pass"]
        J --> K["Calculate masked loss"]
        K --> L["Backward pass with scaling"]
        L --> M["Gradient clipping"]
        M --> N["Optimizer step"]
        N --> O["Log progress"]
    end
    
    H --> I
```

Sources: [sft.py:121-162](), [sft.py:49-97]()

### Key Hyperparameters

The SFT process uses specific hyperparameters optimized for fine-tuning:

| Parameter | Value | Description |
|-----------|-------|-------------|
| Learning rate | 2e-5 | Maximum learning rate |
| Weight decay | 1e-4 | L2 regularization strength |
| Batch size | 32 | Training batch size |
| Max sequence length | 512 | Maximum token sequence length |
| Model dimensions | 512 | Embedding dimension size |
| Layers | 8 | Number of transformer layers |
| Heads | 8 | Number of attention heads |
| Dropout | 0.0 | Dropout rate (comments suggest 0.1+ for fine-tuning) |
| Gradient clipping | 1.0 | Maximum gradient norm |
| Max epochs | 2 | Number of training epochs |

Sources: [sft.py:164-200]()

### Training Optimizations

The SFT process includes several optimizations:

1. **Learning Rate Scheduling**: The learning rate follows a warmup and decay schedule:
   ```python
   def get_lr(it):
       # 1) linear warmup for warmup_iters steps
       if it < warmup_iters:
           return learning_rate * it / warmup_iters
       # 2) if it > lr_decay_iters, return min learning rate
       if it > lr_decay_iters:
           return min_lr
       # 3) in between, use cosine decay down to min learning rate
       decay_ratio = (it - warmup_iters) / (lr_decay_iters - warmup_iters)
       coeff = 0.5 * (1.0 + math.cos(math.pi * decay_ratio))
       return min_lr + coeff * (learning_rate - min_lr)
   ```

2. **Mixed Precision Training**: The code supports FP16 training with automatic gradient scaling.

3. **Gradient Clipping**: Gradients are clipped to prevent exploding gradients during training.

4. **Distributed Training**: The code includes support for Distributed Data Parallel (DDP) training across multiple GPUs.

Sources: [sft.py:36-47](), [sft.py:216-235](), [sft.py:246-252]()

## Loss Calculation with Masking

The key element that distinguishes SFT from standard language model training is the loss masking approach:

```mermaid
flowchart TD
    A["Model output logits"] --> B["Calculate cross entropy loss"]
    C["Loss mask\n(0 for prompt, 1 for answer)"] --> D["Apply mask to loss"]
    B --> D
    D --> E["Normalize by sum of mask values"]
    E --> F["Final loss value"]
```

The loss calculation in SFT only considers answer tokens, which is implemented in the training loop:

```python
logits = model(X, Y)
loss = F.cross_entropy(logits.view(-1, logits.size(-1)), Y.view(-1), ignore_index=0, reduce=False)
loss_mask = loss_mask.view(-1)
loss = torch.sum(loss*loss_mask)/loss_mask.sum()
```

This approach ensures that the model is only penalized for incorrect predictions in the answer part, not in the prompt part.

Sources: [sft.py:67-70](), [dataset_sft.py:35-45]()

## Evaluation and Results

After fine-tuning, the model can be evaluated using the `eval.py` script. The README provides example outputs comparing different fine-tuned models, particularly highlighting how domain-specific fine-tuning (e.g., for medical questions) significantly improves model performance in those domains.

For example, when asked medical questions, models fine-tuned on medical data provide more accurate and relevant responses compared to general-purpose models.

The project has produced several fine-tuned models:
- General-purpose chat models (NormalChat)
- Medical domain-specific models (MedicalChat)

Each model is fine-tuned from a specific pre-trained checkpoint, with variations in model size and training data.

Sources: [README.md:212-267]()

## Practical Considerations

1. **Data Quality**: The quality of SFT data directly impacts the model's performance. Using high-quality instruction-response pairs is crucial.

2. **Domain Balance**: When fine-tuning for multiple domains, maintaining a balance prevents the model from excelling in one domain at the expense of others.

3. **Catastrophic Forgetting**: Using a lower learning rate than in pre-training helps prevent the model from forgetting general knowledge while adapting to instruction following.

4. **GPU Requirements**: The SFT process is less computationally intensive than pre-training and can typically be performed on a single GPU for the model sizes in this project.

Sources: [README.md:108-162](), [sft.py:1-2]()

---

# Page: Distributed Training

# Distributed Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pretrain.py](pretrain.py)
- [sft.py](sft.py)

</details>



This document describes the distributed training capabilities of the Baby-Llama2-Chinese project, focusing on how the system supports training across multiple GPUs to accelerate model training. For information about the general training process, see [Pre-training Process](#4.1) and [Supervised Fine-Tuning](#4.2).

## Overview of Distributed Training

Distributed training in Baby-Llama2-Chinese utilizes PyTorch's Distributed Data Parallel (DDP) framework to parallelize the training process across multiple GPUs. This approach significantly reduces training time while maintaining model quality by synchronizing gradients across all participating devices.

```mermaid
flowchart TD
    subgraph "Distributed Training Architecture"
        INIT["Process Group Initialization"] --> DIST["Data Distribution"]
        DIST --> WRAP["Model Wrapping"]
        WRAP --> TRAIN["Parallel Training"]
        TRAIN --> SYNC["Gradient Synchronization"]
        SYNC --> UPDATE["Model Update"]
        UPDATE --> CKPT["Checkpointing (Master Only)"]
    end
```

Sources: [pretrain.py:10-11](), [sft.py:10-11]()

## Process Group Initialization

Before distributed training can begin, the system initializes a process group to establish communication between all participating GPUs.

```mermaid
flowchart TD
    START["Start Training"] --> CHECK["Check for DDP Environment"]
    CHECK -- "DDP Detected" --> OS_CHECK["Check Operating System"]
    OS_CHECK -- "Windows" --> GLOO["Initialize with GLOO Backend"]
    OS_CHECK -- "Linux" --> NCCL["Initialize with NCCL Backend"]
    GLOO & NCCL --> ENV["Set Environment Variables:
    - RANK (global rank)
    - LOCAL_RANK (GPU index)
    - WORLD_SIZE (total processes)"]
    ENV --> DEVICE["Set Device: cuda:local_rank"]
    DEVICE --> MASTER["Identify Master Process (rank=0)"]
    
    CHECK -- "Single GPU" --> SINGLE["Run in Non-distributed Mode"]
```

The process group initialization reads environment variables to determine the process rank, local rank, and world size, then selects the appropriate backend based on the operating system.

Sources: [pretrain.py:225-250](), [sft.py:216-239]()

## Data Distribution

For efficient distributed training, each GPU works on a different subset of the training data:

```mermaid
flowchart LR
    DATA["Dataset"] --> SAMPLER["DistributedSampler"]
    SAMPLER --> LOADER["DataLoader"]
    LOADER --> GPU0["GPU 0 Data"]
    LOADER --> GPU1["GPU 1 Data"]
    LOADER --> GPUn["GPU n Data"]
```

The system uses `DistributedSampler` to automatically partition the dataset, ensuring each GPU receives a unique subset of training examples and no examples are processed redundantly.

Sources: [pretrain.py:281-291]()

## Model Replication and DDP Wrapping

Each GPU maintains its own copy of the model wrapped in a DDP container that handles gradient synchronization:

```mermaid
flowchart TD
    MODEL["Transformer Model"] --> IGNORE["Ignore Special Buffers (freqs_cis)"]
    IGNORE --> WRAP["Wrap Model in DDP"]
    WRAP --> GPU0["Model Copy on GPU 0"]
    WRAP --> GPU1["Model Copy on GPU 1"] 
    WRAP --> GPUn["Model Copy on GPU n"]
    GPU0 & GPU1 & GPUn --> ALLREDUCE["AllReduce Gradient Synchronization"]
    ALLREDUCE --> UPDATE["Synchronized Model Update"]
```

The model is wrapped with DDP, with special handling for parameters that should not be synchronized across processes, such as the `freqs_cis` buffer which uses a data type not supported by NCCL.

Sources: [pretrain.py:307-321](), [sft.py:307-314]()

## Training Process in Distributed Mode

During distributed training, each process executes the forward and backward passes independently, with gradient synchronization occurring automatically:

```mermaid
sequenceDiagram
    participant GPU0 as "GPU 0 (Master)"
    participant GPU1 as "GPU 1"
    participant GPUn as "GPU n"
    
    GPU0->>GPU0: Forward Pass
    GPU1->>GPU1: Forward Pass
    GPUn->>GPUn: Forward Pass
    
    GPU0->>GPU0: Backward Pass
    GPU1->>GPU1: Backward Pass
    GPUn->>GPUn: Backward Pass
    
    GPU0->>GPU1: Synchronize Gradients
    GPU0->>GPUn: Synchronize Gradients
    GPU1->>GPU0: Synchronize Gradients
    GPU1->>GPUn: Synchronize Gradients
    GPUn->>GPU0: Synchronize Gradients
    GPUn->>GPU1: Synchronize Gradients
    
    GPU0->>GPU0: Update Parameters
    GPU1->>GPU1: Update Parameters
    GPUn->>GPUn: Update Parameters
```

The system includes an optimization for gradient accumulation steps, which allows controlling when gradient synchronization occurs:

```python
model.require_backward_grad_sync = 0 == gradient_accumulation_steps - 1
```

This ensures gradients are only synchronized at the final accumulation step, improving efficiency.

Sources: [pretrain.py:59-65](), [sft.py:60-65]()

## Checkpoint Management

In distributed training, model checkpoints are saved in a rank-aware manner to prevent file conflicts:

```mermaid
flowchart TD
    TRAIN["Training Loop"] --> RANK["Check Process Rank"]
    RANK -- "Rank = 0 (Master)" --> SAVE["Save Checkpoint"]
    RANK -- "Rank > 0 (Worker)" --> SKIP["Skip Saving"]
```

Only the master process (rank 0) saves model checkpoints, ensuring consistency and avoiding race conditions when writing to disk.

Sources: [pretrain.py:96-105](), [pretrain.py:327-331](), [sft.py:319-323]()

## Performance Metrics

The system calculates the total tokens processed per iteration based on distributed training parameters:

```
tokens_per_iter = gradient_accumulation_steps * ddp_world_size * batch_size * max_seq_len
```

This metric helps track training throughput and scales linearly with the number of GPUs, allowing for efficient training resource utilization.

Sources: [pretrain.py:251-254](), [sft.py:235-238]()

## Running Distributed Training

The Baby-Llama2-Chinese system supports launching distributed training using PyTorch's distributed launch utilities:

```mermaid
flowchart TD
    subgraph "Launch Methods"
        TORCHRUN["torchrun --standalone --nproc_per_node=N pretrain.py"]
        LAUNCH["python -m torch.distributed.launch --nproc_per_node=N pretrain.py"]
    end
    
    subgraph "Environment Setup"
        TORCHRUN & LAUNCH --> ENV["Sets RANK, LOCAL_RANK, WORLD_SIZE"]
        ENV --> PROCESSES["Spawns N Processes"]
        PROCESSES --> INIT["Each Process Initializes DDP"]
    end
```

Two primary methods for launching distributed training:

1. Using `torchrun`:
   ```bash
   torchrun --standalone --nproc_per_node=4 pretrain.py
   ```

2. Using `torch.distributed.launch`:
   ```bash
   python -m torch.distributed.launch --nproc_per_node=4 pretrain.py
   ```

Where `nproc_per_node` defines the number of GPUs to use on the current machine.

Sources: [pretrain.py:16-17]()

## Cleanup

At the end of training, the distributed process group is properly terminated:

```python
if ddp:
    destroy_process_group()
```

This ensures all resources are released and communication channels are closed properly.

Sources: [pretrain.py:332-333](), [sft.py:324-325]()

## Summary 

The distributed training implementation in Baby-Llama2-Chinese enables efficient parallel training across multiple GPUs, with key features including:

- Automatic data partitioning via `DistributedSampler`
- Synchronized gradient updates across all devices
- Optimized synchronization for gradient accumulation
- Rank-aware checkpoint saving
- Adaptive backend selection based on operating system

This approach scales well with additional hardware resources, significantly reducing training time for both pre-training and fine-tuning without sacrificing model quality.

---

# Page: Model Evaluation

# Model Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [eval.py](eval.py)
- [eval_pretrain.py](eval_pretrain.py)

</details>



## Introduction

This document explains the model evaluation processes used in the Baby-Llama2-Chinese project. The evaluation procedures covered here are designed to assess both pre-trained models and fine-tuned models, measuring their text generation capabilities and task-specific performance. For information about training these models, see [Model Training](#4).

## Evaluation Overview

The Baby-Llama2-Chinese project employs two distinct evaluation approaches:

1. **Pre-trained Model Evaluation**: Assesses a model's foundational knowledge and text continuation abilities
2. **Fine-tuned Model Evaluation**: Tests a model's instruction-following capabilities and domain-specific knowledge

```mermaid
flowchart TD
    subgraph "Evaluation Pipeline"
        A["Model Checkpoints"] --> B["Pre-trained Models"]
        A --> C["Fine-tuned Models"]
        
        B --> D["Pre-trained Evaluation"]
        C --> E["Fine-tuned Evaluation"]
        
        D --> F["Text Continuation Assessment"]
        E --> G["Instruction Following Assessment"]
        E --> H["Domain-specific Performance"]
        
        F --> I["Qualitative Assessment"]
        G --> J["Qualitative Assessment"]
        H --> K["Qualitative Assessment"]
    end
    
    classDef models fill:#ddd,stroke:#333,stroke-width:1px;
    classDef eval fill:#ddd,stroke:#333,stroke-width:1px;
    classDef assess fill:#ddd,stroke:#333,stroke-width:1px;
    
    class B,C models;
    class D,E eval;
    class F,G,H,I,J,K assess;
```

Sources: [eval_pretrain.py](), [eval.py]()

## Pre-trained Model Evaluation

Pre-trained model evaluation focuses on assessing a model's ability to continue text based on a given prompt, demonstrating its language understanding and generation capabilities.

### Evaluation Process

The evaluation of pre-trained models is handled by the `eval_pretrain.py` script, which:

1. Loads a pre-trained model from a checkpoint
2. Initializes model parameters based on model size
3. Uses a tokenizer to prepare inputs
4. Generates responses for test prompts
5. Displays and analyzes the results

```mermaid
graph TD
    subgraph "Pre-trained Model Evaluation Flow"
        A["Load Model Configuration"] --> B["Initialize Transformer Model"]
        B --> C["Load Model Weights"]
        C --> D["Load ChatGLM Tokenizer"]
        D --> E["Prepare Test Prompts"]
        E --> F["Generate Text"]
        F --> G["Display Results"]
    end
    
    A --> |"ModelArgs"| H["dim, n_layers, n_heads, vocab_size, etc."]
    E --> |"Example"| I["床前明月光，疑是地上霜。举头望明月，"]
    F --> |"generate() method"| J["Model.generate(x, 2, max_new_tokens, temperature, top_k)"]
```

Sources: [eval_pretrain.py:38-71](), [eval_pretrain.py:87-109]()

### Evaluation Configuration

The evaluation script uses the following key parameters:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `max_new_tokens` | 100 | Maximum number of new tokens to generate |
| `temperature` | 1.0 | Controls randomness (1.0 = standard, <1.0 = less random) |
| `top_k` | 30 | Limits token selection to top K most probable tokens |
| `seed` | 1337 | Random seed for reproducibility |

Sources: [eval_pretrain.py:22-26]()

### Example Test Prompts

The pre-trained model evaluation uses prompts such as:

1. Classical poetry continuation: `"床前明月光，疑是地上霜。举头望明月，"`
2. Story generation: `"请你讲一个童话故事："`
3. Book description continuation: `"《小王子》是一本畅销童话书，它讲述了："`

These prompts test different aspects of the model's text generation capabilities, from structured poetry to open-ended storytelling.

Sources: [eval_pretrain.py:87-91](), [README.md:197-210]()

### Evaluation Results

The output from different pre-trained model versions is compared qualitatively to assess improvements across model iterations. The README includes examples of different model outputs for the same prompts, showing how model size and training corpus affect performance.

Sources: [README.md:176-210]()

## Fine-tuned Model Evaluation

Fine-tuned model evaluation focuses on the model's ability to follow instructions and provide accurate responses, particularly in domain-specific contexts.

### Evaluation Process

The evaluation of fine-tuned models is handled by the `eval.py` script, which follows a similar flow to pre-trained evaluation but with some key differences:

```mermaid
graph TD
    subgraph "Fine-tuned Model Evaluation Flow"
        A["Load Model Configuration"] --> B["Initialize Transformer Model"]
        B --> C["Load SFT Model Weights"]
        C --> D["Load ChatGLM Tokenizer"]
        D --> E["Prepare Test Questions"]
        E --> F["Generate Responses"]
        F --> G["Display Results"]
    end
    
    E --> |"Example Types"| H["General Questions\nMedical Questions"]
    F --> |"Token Format"| I["Question + <bos> + Generated Answer"]
    G --> |"Output"| J["Question and Response Display"]
```

Sources: [eval.py:33-77](), [eval.py:89-113]()

### Key Differences from Pre-trained Evaluation

1. **Input Format**: Fine-tuned evaluation adds a beginning-of-sequence token (`<bos>`) after the input prompt
2. **Test Prompts**: Uses instruction-based prompts rather than text continuation prompts
3. **Domain Focus**: Includes domain-specific questions (e.g., medical) to evaluate specialized knowledge
4. **Top-k Parameter**: Uses a higher top-k value (100 vs 30) for more diverse responses

Sources: [eval.py:24-25](), [eval.py:89-93](), [eval.py:100]()

### Example Test Questions

The fine-tuned model evaluation uses questions such as:

1. Medical questions: `"最近我在办公室坐久了会感到头晕，请问这是什么原因?有什么缓解办法吗？"`
2. Medical questions: `"前列腺囊肿的症状是什么？"`
3. General knowledge: `"请问，世界上最大的动物是什么？"`

These questions test the model's ability to understand instructions and provide helpful responses in different domains.

Sources: [eval.py:89-93](), [README.md:232-267]()

### Evaluation Results

The README contains examples of responses from different fine-tuned models to the same questions, demonstrating how specialized training affects performance on domain-specific tasks. For instance, models fine-tuned on medical data performed better on medical questions but showed some degradation on general knowledge questions.

Sources: [README.md:232-272]()

## Metrics and Analysis

### Current Metrics

The primary evaluation method in the current codebase is qualitative assessment of model outputs. While there is code for computing BLEU scores, it's commented out in both evaluation scripts.

```python
# Commented out BLEU calculation in both evaluation scripts
# import jieba
# target_lst=[jieba.lcut(result.lower()) for result in target_lst]
# preds_lst=[jieba.lcut(result.lower()) for result in ans_lst]
# scores = compute_bleu(preds_lst, target_lst)
# print(scores)
```

Sources: [eval_pretrain.py:111-115](), [eval.py:115-119]()

### Model Comparison Framework

The evaluation system is designed to enable comparison between:

1. Models of different sizes (92M vs 218M parameters)
2. Models trained on different data volumes (82B vs 140B vs 634B tokens)
3. Models with different vocabulary sizes
4. Pre-trained vs fine-tuned models
5. Models fine-tuned for different domains (general vs medical)

This structured comparison allows for analysis of how different factors affect model performance.

Sources: [README.md:176-190](), [README.md:213-225]()

## Evaluation System Architecture

The following diagram shows how the evaluation components interact with the rest of the system:

```mermaid
graph TD
    subgraph "Model Components"
        A["model.py\nTransformer"] --> B["Model Checkpoints"]
    end
    
    subgraph "Tokenization"
        C["ChatGLM Tokenizer"] --> D["tokenize inputs"]
        C --> E["decode outputs"]
    end
    
    subgraph "Evaluation Scripts"
        F["eval_pretrain.py"] --> G["load_pretrained_model"]
        H["eval.py"] --> I["load_finetuned_model"]
        
        G --> J["generate_text"]
        I --> J
        
        J --> K["display_results"]
    end
    
    B --> G
    B --> I
    D --> J
    J --> E
    E --> K
```

Sources: [eval_pretrain.py:63-80](), [eval.py:63-80]()

## Conclusion

The evaluation system in Baby-Llama2-Chinese provides a way to assess both pre-trained and fine-tuned models through text generation tasks. The qualitative assessment approach allows for direct comparison of model outputs, showing how model size, training data volume, and fine-tuning affect performance.

Future improvements to the evaluation system could include:
- Implementation of the commented-out BLEU score calculation
- Addition of other automated metrics (ROUGE, BERTScore, etc.)
- Standardized benchmark datasets for more systematic evaluation
- Structured human evaluation protocols

---

# Page: Pre-trained Model Evaluation

# Pre-trained Model Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [eval_pretrain.py](eval_pretrain.py)

</details>



This page documents the evaluation process for pre-trained models in the Baby-Llama2-Chinese project. The primary focus is on assessing text continuation capabilities, which demonstrates a model's fundamental language understanding and generation abilities. For information about evaluating fine-tuned models on instruction-following capabilities, see [Fine-tuned Model Evaluation](#5.2).

## Evaluation Overview

The pre-trained model evaluation system measures how well a model can continue text from a given prompt. This qualitative assessment helps developers understand if the model has learned meaningful representations during pre-training before proceeding to supervised fine-tuning.

```mermaid
flowchart LR
    A["Input Prompt"] --> B["Tokenizer"]
    B --> C["Pre-trained Model"]
    C --> D["Token Generation"]
    D --> E["Detokenizer"]
    E --> F["Generated Text"]
    F --> G["Analysis"]
```

Sources: [eval_pretrain.py:95-109](), [README.md:46-48]()

## Evaluation Configuration

The evaluation process is controlled by several key parameters that determine how text is generated:

| Parameter | Description | Default Value |
|-----------|-------------|--------------|
| `max_new_tokens` | Maximum number of tokens to generate | 100 |
| `temperature` | Controls randomness (lower = more deterministic) | 1.0 |
| `top_k` | Number of highest probability tokens to consider | 30 |
| `num_samples` | Number of samples to generate per prompt | 1 |

These parameters can be adjusted in the `eval_pretrain.py` script to achieve different generation characteristics.

Sources: [eval_pretrain.py:21-26]()

## Implementation Architecture

The evaluation system loads a model checkpoint and uses it to generate continuations for provided prompts:

```mermaid
flowchart TD
    subgraph "Model Setup"
        A["Load Checkpoint"] --> B["Initialize Model Configuration"]
        B --> C["Create Transformer Model"]
        C --> D["Load State Dict"]
        D --> E["Set Model to Evaluation Mode"]
    end
    
    subgraph "Generation Process"
        F["Encode Prompt"] --> G["Pass to Model"]
        G --> H["Generate Tokens"]
        H --> I["Decode Tokens"]
        I --> J["Extract Generated Text"]
    end
    
    E --> F
```

Sources: [eval_pretrain.py:63-74](), [eval_pretrain.py:95-109]()

## Running an Evaluation

To evaluate a pre-trained model:

1. Configure model architecture parameters (match the pretrained model):
   ```python
   max_seq_len = 1024
   dim = 1024
   n_layers = 12
   n_heads = 8
   ```

2. Set the checkpoint path to load model weights:
   ```python
   ckpt_path = 'out/Llama2-Chinese-218M-v1/epoch_0.pth'
   ```

3. Define test prompts in the `data` list:
   ```python
   data = [
       {"question": "床前明月光，疑是地上霜。举头望明月，"},
       {"question": "请你讲一个童话故事："},
       {"question": "《小王子》是一本畅销童话书，它讲述了："},
   ]
   ```

4. Run the evaluation script:
   ```bash
   python eval_pretrain.py
   ```

Sources: [eval_pretrain.py:38-42](), [eval_pretrain.py:63](), [eval_pretrain.py:87-91](), [README.md:192-195]()

## Test Prompt Categories

The evaluation uses several types of prompts to test different aspects of model capability:

```mermaid
flowchart TD
    subgraph "Evaluation Prompt Types"
        A["Poetry Continuation"] --> A1["Classical Literature Understanding"]
        B["Story Generation"] --> B1["Narrative Creation"]
        C["Factual Completion"] --> C1["Knowledge Application"]
    end
```

Standard test prompts include:
- Poetry continuation: Testing understanding of classical Chinese poetry
- Story generation: Testing narrative creation abilities
- Book description: Testing factual knowledge and coherent exposition

Sources: [eval_pretrain.py:87-91](), [README.md:197-210]()

## Result Analysis

When analyzing generated text, several quality dimensions are considered:

| Dimension | Description |
|-----------|-------------|
| Coherence | Text logically continues from the prompt |
| Fluency | Text is grammatically correct and natural |
| Factual accuracy | Content is accurate when continuing factual prompts |
| Creativity | Appropriate variation and interestingness for creative tasks |

The README provides extensive examples comparing different model versions on the same prompts, illustrating how model size and training data affect generation quality.

Sources: [README.md:196-210]()

## Example Comparison Workflow

```mermaid
sequenceDiagram
    participant U as User
    participant E as eval_pretrain.py
    participant M as Model
    participant T as Tokenizer
    
    U->>E: Set test prompt
    E->>T: Encode prompt
    T->>E: Return token IDs
    E->>M: Send tokens to model
    M->>M: Generate continuation
    M->>E: Return generated tokens
    E->>T: Decode tokens
    T->>E: Return decoded text
    E->>U: Display result for analysis
```

Sources: [eval_pretrain.py:95-109]()

## Performance Factors

Several factors influence pre-trained model evaluation results:

1. **Model Architecture**
   - Model size (larger models typically perform better)
   - Number of layers and attention heads
   - Parameter count (92M vs 218M shows significant differences)

2. **Training Data**
   - Data quantity (more tokens generally improve performance)
   - Data diversity (multiple sources improve generalization)
   - The v3 models trained on 634 billion tokens show improved coherence

3. **Tokenization**
   - The project uses ChatGLM2-6B tokenizer with 64,793 tokens
   - Vocabulary size impacts Chinese text representation quality

4. **Generation Parameters**
   - Temperature affects output randomness
   - Top-k sampling restricts token selection

Sources: [README.md:171-190](), [README.md:48-50]()

## Benchmark Examples

The project includes example outputs from different model versions for comparison:

```
Input: '床前明月光，疑是地上霜。举头望明月，'

Llama2-Chinese-92M-v1: '倚阑干照斜阳。● 早春何处无天，谁将归家归。谁愿去依花向，谁来教谁回。● 玉泉何处无玉泉，碧水如莲开处。何处何许何许人，何许何何何许地。● 青山里，春色深，月色寒。月影轻，春草凉。月来斜阳，雨声稀'

Llama2-Chinese-218M-v3: '低头思故乡。人生如风，风雨来时裹住风，风雨后时披着雨。世事茫茫难料，世间万物皆随波逐流。人生如梦，醒与醉随人自个儿。人生如风，风起时能吹动树枝摇摆不定;人生如梦，梦醒时却依然在梦乡挣扎。人生如风，风狂时能翻滚浪涛，风雨中仍能'
```

These examples demonstrate how larger models and more training data lead to more coherent continuations that better capture the intended context.

Sources: [README.md:197-203]()

## Future Evaluation Methods

The `eval_pretrain.py` file contains commented-out code for BLEU score calculation, suggesting that more quantitative evaluation metrics were considered but not implemented. Future versions may incorporate more formal evaluation metrics.

```python
# def compute_bleu(labels, preds, weights=None):
#     from nltk.translate.bleu_score import sentence_bleu, SmoothingFunction
#     weights = weights or (0.25, 0.25, 0.25, 0.25)
#     return np.mean([sentence_bleu(references=[label],
#                                   hypothesis=pred,
#                                   smoothing_function=SmoothingFunction().method1,
#                                   weights=weights) for label, pred in zip(labels, preds)])
```

Sources: [eval_pretrain.py:12-18]()

## Conclusion

Pre-trained model evaluation is a crucial step before proceeding to fine-tuning, providing insights into a model's fundamental language capabilities. The project's approach focuses on qualitative assessment of text continuation, with examples demonstrating clear improvements as model size and training data increase.

---

# Page: Fine-tuned Model Evaluation

# Fine-tuned Model Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [eval.py](eval.py)

</details>



This page documents the process of evaluating fine-tuned language models in the Baby-Llama2-Chinese project. It focuses specifically on assessing how well models perform on instruction-following tasks after supervised fine-tuning (SFT). For information about evaluating pre-trained models on text continuation capabilities, see [Pre-trained Model Evaluation](#5.1).

## Overview of Evaluation Approach

The Baby-Llama2-Chinese evaluation process assesses models on their ability to respond to different types of prompts based on their fine-tuning domain. The system primarily uses qualitative assessment of response quality, with infrastructure supporting quantitative metrics like BLEU scoring (currently commented out in the codebase).

```mermaid
flowchart TD
    A["Fine-tuned Model"] --> B["Evaluation Process"]
    B --> C1["General Domain Evaluation"]
    B --> C2["Medical Domain Evaluation"]
    C1 --> D1["General Knowledge Responses"]
    C2 --> D2["Medical Knowledge Responses"]
    D1 & D2 --> E["Qualitative Assessment"]
    E --> F["Optional: Metric Calculation"]
```

Sources: [eval.py:1-120]()

## Evaluation System Architecture

The evaluation system loads a fine-tuned model, processes test prompts through the model, and produces responses for assessment. The system can be configured to generate multiple samples with different parameters.

```mermaid
graph TD
    subgraph "Evaluation Components"
        A["eval.py"] --> B["Transformer Model"]
        A --> C["ChatGLM Tokenizer"]
        A --> D["Test Prompts"]
        B --> E["Model Generation"]
        C --> F["Token Processing"]
        D & E & F --> G["Response Output"]
        G --> H["Optional: BLEU Score"]
    end
    
    subgraph "Model Configuration"
        I["ModelArgs"] --> B
        J["Generation Parameters"] --> E
    end
    
    classDef component stroke:#333,stroke-width:1px;
    class A,B,C,D,E,F,G,H component
```

Sources: [eval.py:8-12](), [eval.py:20-31](), [eval.py:44-53]()

## Evaluation Process

### 1. Model Loading

The evaluation process begins by loading a fine-tuned model checkpoint. The system supports multiple model configurations with different parameter sizes.

```python
# Example model configurations:
# Configuration 1: 92M parameters
max_seq_len = 512
dim = 512
n_layers = 8
n_heads = 8

# Configuration 2: 218M parameters
# max_seq_len = 1024
# dim = 1024
# n_layers = 12
# n_heads = 8
```

The model is loaded from a checkpoint and placed on the appropriate device (CPU/GPU):

```python
ckpt_path = 'out/sft_Llama2-Chinese-92M-v2/epoch_4.pth'
state_dict = torch.load(ckpt_path, map_location=device)
model = Transformer(ModelArgs(**model_args))
model.load_state_dict(state_dict, strict=False)
model.eval()
model.to(device)
```

Sources: [eval.py:33-77]()

### 2. Test Data Preparation

Test prompts are prepared for model evaluation. The system provides a flexible way to define test questions with optional target responses for metric calculation.

```python
data = [
    {"question": "最近我在办公室坐久了会感到头晕，请问这是什么原因?有什么缓解办法吗？", "target": ""},
    {"question": "前列腺囊肿的症状是什么？", "target": ""},
    {"question": "请问，世界上最大的动物是什么？", "target": ""},
]
```

Sources: [eval.py:87-93]()

### 3. Tokenization and Generation

Each prompt is tokenized using the ChatGLM tokenizer, and the model generates responses based on configured parameters:

```mermaid
flowchart LR
    A["Input Prompt"] --> B["Tokenizer.encode()"]
    B --> C["Add BOS Token"]
    C --> D["Create Tensor"]
    D --> E["model.generate()"]
    E --> F["Tokenizer.decode()"]
    F --> G["Post-process Response"]
```

Key generation parameters include:
- `max_new_tokens`: Maximum number of tokens to generate (default: 100)
- `temperature`: Controls randomness in generation (default: 1.0)
- `top_k`: Number of highest probability tokens to consider (default: 100)

Sources: [eval.py:95-113]()

### 4. Optional Metric Calculation

The system includes infrastructure for calculating BLEU scores to quantitatively assess response quality (currently commented out in the codebase):

```python
# import jieba
# target_lst=[jieba.lcut(result.lower()) for result in target_lst]
# preds_lst=[jieba.lcut(result.lower()) for result in ans_lst]
# scores = compute_bleu(preds_lst, target_lst)
# print(scores)
```

Sources: [eval.py:12-18](), [eval.py:115-119]()

## Evaluation Examples

The project evaluates fine-tuned models on different question categories to assess domain-specific performance. Here are the two main evaluation categories:

### 1. Medical Domain Evaluation

Medical-focused models (e.g., Llama2-Chinese-XXM-vX-MedicalChat) are evaluated on medical questions such as:
- Symptoms of health conditions
- Causes of medical issues
- Treatment recommendations
- Medical knowledge questions

### 2. General Domain Evaluation

General-purpose models (e.g., Llama2-Chinese-XXM-vX-NormalChat) are evaluated on general knowledge questions such as:
- Factual questions
- General information queries
- Common knowledge topics

Example comparisons show that models fine-tuned on medical data perform better on medical questions, while general models perform better on everyday topics.

Sources: [README.md:226-268]()

## Running Model Evaluation

To evaluate a fine-tuned model:

1. Configure the model parameters and checkpoint path in `eval.py`
2. Define test questions in the `data` list
3. Run the evaluation script:

```bash
python eval.py
```

The system will output the model's responses to each prompt, allowing for qualitative assessment.

To enable quantitative evaluation with BLEU scores:
1. Add target responses to the `target` field for each question
2. Uncomment the BLEU calculation code at the end of `eval.py`

Sources: [README.md:36-39](), [eval.py:87-119]()

## Model Performance Analysis

The README provides qualitative examples showing how different fine-tuned models perform on various prompts. This analysis reveals important patterns:

1. Model size effects: Larger models (218M vs 92M parameters) generally produce more coherent responses
2. Training data effects: Models fine-tuned on domain-specific data (e.g., medical) perform better on those domains
3. Catastrophic forgetting: Domain-specific models may perform poorly on general knowledge after fine-tuning

These observations highlight the importance of:
- Matching model selection to the intended use case
- Balancing domain-specific fine-tuning with general knowledge preservation

Sources: [README.md:232-272]()

## Future Evaluation Improvements

The evaluation system currently provides a foundation for qualitative assessment, with basic infrastructure for quantitative metrics. Potential improvements could include:

1. Implementing automated evaluation with standard NLP metrics (ROUGE, BLEU, etc.)
2. Developing domain-specific evaluation benchmarks for Chinese medical responses
3. Comparative evaluation against other Chinese language models
4. Human evaluation protocols for fine-grained quality assessment

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This guide provides practical instructions for using the Baby-Llama2-Chinese system. It covers the complete workflow from environment setup and data preparation to model training, evaluation, and generation using trained models. This document is intended for technical users who want to train and use small-parameter Chinese language models based on the Llama2 architecture.

For conceptual information about the project goals, see [Project Goals and Features](#1.1). For details about the system architecture, see [System Architecture](#2).

## Installation and Setup

### Requirements

- Python 3.8+
- PyTorch 1.10+
- CUDA-compatible GPU(s)
- Minimum 24GB VRAM for training small models (e.g., NVIDIA 3090)
- For distributed training: Multiple GPUs (examples use 4x NVIDIA 3090)
- Approximately 120GB disk space for the full pre-training dataset (634 billion tokens)

### Environment Setup

1. Clone the repository:
   ```bash
   git clone https://github.com/DLLXW/baby-llama2-chinese.git
   cd baby-llama2-chinese
   ```

2. Install required packages:
   ```bash
   pip install torch torchvision torchaudio
   pip install transformers datasets
   pip install pandas numpy tqdm
   ```

### Data Preparation

#### Pre-training Data

The system uses the ChatGLM2-6B tokenizer with a vocabulary size of 64,793:

1. Download pre-processed pre-training data from Baidu Cloud:
   - Link and extraction code are provided in the README
   
2. Place the downloaded data in the `./data/` directory

3. Update the data paths in `data_process.py`:
   ```python
   data_path_list = [
       "./data/wiki_zh",          # Chinese Wikipedia
       "./data/baike",            # Baidu Baike
       "./data/c4_zh",            # C4_zh dataset
       "./data/wudao",            # WuDaoCorpora
       "./data/medical"           # Medical datasets
   ]
   ```

4. Generate the binary training file:
   ```bash
   python data_process.py
   ```

#### Supervised Fine-Tuning (SFT) Data

Process the SFT data:
```bash
python sft_data_process.py
```

This generates `sft_data.csv` in the `./sft_data/` directory containing processed instruction data from alpaca-zh, bell, and medical datasets.

#### Data Cleaning (Optional)

For cleaning your own data:
```bash
cd data_clean
python clear.py
```

This provides functions for text filtering, deduplication, and format conversion.

##### Data Preparation Workflow

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Install Dependencies"]
    B --> C["Download Pre-processed Data"]
    
    subgraph "Pre-training Data Flow"
        C --> D["Place in ./data/ Directory"]
        D --> E["Update data_path_list in data_process.py"]
        E --> F["Run data_process.py"]
        F --> G["pretrain_data.bin Generated"]
    end
    
    subgraph "SFT Data Flow"
        C --> H["Run sft_data_process.py"]
        H --> I["sft_data.csv Generated"]
    end
    
    subgraph "Optional Data Cleaning"
        J["Run clear.py in data_clean/"]
        J --> K["Short Text Filtering"]
        K --> L["Deduplication (Minhash/Simhash)"]
        L --> M["Format Conversion"]
    end
    
    D --> J
```

Sources: [README.md:17-24](), [README.md:30-32](), [README.md:66-90]()

## Training a Model

### Pre-training

1. Adjust model parameters in `pretrain.py` based on your hardware capabilities:

   | Model Size | Parameters | Configuration |
   |------------|------------|--------------|
   | Small | ~92M | `max_seq_len=512, dim=512, n_layers=8, n_heads=8` |
   | Medium | ~218M | `max_seq_len=1024, dim=1024, n_layers=12, n_heads=8` |

2. Start pre-training using distributed training:

   ```bash
   # For running in the background
   screen -S pretraining
   
   # Start distributed training on 4 GPUs
   torchrun --standalone --nproc_per_node=4 pretrain.py
   ```

3. Pre-trained models will be saved in the `out/pretrain/` directory

### Supervised Fine-Tuning (SFT)

1. Ensure you have processed the SFT data as described above

2. Start fine-tuning:
   ```bash
   python sft.py
   ```

3. Fine-tuned models will be saved in the `out/sft/` directory

The system supports two categories of fine-tuning:
- **General-purpose chat models**: Using alpaca-zh and bell datasets
- **Domain-specific models**: Using medical datasets for healthcare applications

##### Training Workflow

```mermaid
flowchart TD
    A["pretrain_data.bin"] --> B["Configure Model Parameters in pretrain.py"]
    
    B --> C["Run Distributed Pre-training
    torchrun --nproc_per_node=4 pretrain.py"]
    
    C --> D["Pre-trained Model
    saved in out/pretrain/"]
    
    E["sft_data.csv"] --> F["Run Fine-tuning
    python sft.py"]
    
    D -->|"Base Model"| F
    
    F --> G["Fine-tuned Model
    saved in out/sft/"]
    
    subgraph "Model Configuration in pretrain.py"
        H["Small (92M):
        max_seq_len=512
        dim=512
        n_layers=8
        n_heads=8"]
        
        I["Medium (218M):
        max_seq_len=1024
        dim=1024
        n_layers=12
        n_heads=8"]
    end
    
    B --- H
    B --- I
```

Sources: [README.md:25-29](), [README.md:33-35](), [README.md:97-106](), [README.md:154-162]()

## Evaluating and Using Models

### Evaluating Pre-trained Models

Pre-trained models are evaluated on their text continuation capabilities:

1. Run the evaluation script:
   ```bash
   python eval_pretrain.py
   ```

2. Example prompts for testing:
   - Classical Chinese poetry: `床前明月光，疑是地上霜。举头望明月，`
   - Story continuation: `《小王子》是一本畅销童话书，它讲述了：`

3. Analyze the quality and coherence of generated continuations

### Evaluating Fine-tuned Models

Fine-tuned models are evaluated on their instruction-following capabilities:

1. Run the evaluation script:
   ```bash
   python eval.py
   ```

2. Example questions for testing:
   - Medical questions: `最近我在办公室坐久了会感到头晕，请问这是什么原因?有什么缓解办法吗？`
   - Domain-specific inquiries: `前列腺囊肿的症状是什么？`
   - General knowledge questions: `请问，世界上最大的动物是什么？`

3. Assess response quality, accuracy, and helpfulness

### Using Models for Text Generation

To integrate models into your applications:

1. Load the model:
   ```python
   from model import Transformer
   import torch
   
   # Define model configuration
   model_args = {
       'dim': 1024,
       'n_layers': 12,
       'n_heads': 8,
       'vocab_size': 64793,  # ChatGLM2 tokenizer vocabulary size
       'max_seq_len': 1024,
   }
   
   # Initialize model
   model = Transformer(**model_args)
   
   # Load weights
   checkpoint_path = 'out/sft/model.pth'  # or 'out/pretrain/model.pth'
   checkpoint = torch.load(checkpoint_path, map_location='cpu')
   model.load_state_dict(checkpoint)
   
   # Set to evaluation mode
   model.eval()
   ```

2. Generate text:
   ```python
   from tokenizer import tokenizer
   import torch
   
   def generate(prompt, max_new_tokens=100, temperature=0.8, top_k=40):
       # Tokenize prompt
       tokens = tokenizer.encode(prompt)
       x = torch.tensor([tokens], dtype=torch.long)
       
       # Generate tokens
       y = model.generate(
           x, 
           max_new_tokens=max_new_tokens,
           temperature=temperature,
           top_k=top_k
       )[0]
       
       # Decode and return
       return tokenizer.decode(y.tolist())
   
   # Example usage
   response = generate("请问，世界上最大的动物是什么？")
   print(response)
   ```

##### Evaluation and Inference Flow

```mermaid
flowchart TD
    subgraph "Model Artifacts"
        A["Pre-trained Model
        out/pretrain/model.pth"] 
        B["Fine-tuned Model
        out/sft/model.pth"]
    end
    
    subgraph "Evaluation Scripts"
        C["eval_pretrain.py
        Text Continuation Testing"]
        D["eval.py
        Instruction Following Testing"]
    end
    
    subgraph "Application Integration"
        E["Load Model (Transformer)"] --> F["Initialize Tokenizer"]
        F --> G["Text Generation"]
        G --> H["Response Processing"]
    end
    
    A --> C
    B --> D
    A --> E
    B --> E
```

##### Model Integration Components

```mermaid
flowchart LR
    A["User Input (prompt)"] --> B["Tokenization
    tokenizer.encode()"]
    
    B --> C["Input Tensor Creation
    torch.tensor()"]
    
    C --> D["Model.generate()
    - max_new_tokens
    - temperature
    - top_k"]
    
    D --> E["Token Decoding
    tokenizer.decode()"]
    
    E --> F["Final Response"]
    
    subgraph "Model Components"
        G["Transformer
        - dim
        - n_layers
        - n_heads
        - vocab_size
        - max_seq_len"]
    end
    
    D --- G
```

Sources: [README.md:36-38](), [README.md:191-210](), [README.md:226-267]()

## Common Workflows

This section outlines the common end-to-end workflows for using the Baby-Llama2-Chinese system.

### Pre-training Workflow

1. Download and prepare pre-training data
2. Configure model parameters in `pretrain.py`
3. Run distributed pre-training with `torchrun`
4. Evaluate the pre-trained model with `eval_pretrain.py`
5. Use the pre-trained model as a base for fine-tuning or for text continuation tasks

### Fine-tuning Workflow

1. Process SFT data with `sft_data_process.py`
2. Use a pre-trained model as the starting point
3. Run fine-tuning with `sft.py`
4. Evaluate the fine-tuned model with `eval.py`
5. Use the fine-tuned model for instruction-following tasks

### Quick-Start Example

For users who want to get started quickly:

```bash
# 1. Download pre-processed pre-training data and place in ./data/
# 2. Process the data
python data_process.py
# 3. Start pre-training (adjust parameters in pretrain.py first)
torchrun --standalone --nproc_per_node=4 pretrain.py
# 4. Process SFT data
python sft_data_process.py
# 5. Fine-tune the model
python sft.py
# 6. Evaluate the fine-tuned model
python eval.py
```

Sources: [README.md:17-39]()

## Troubleshooting

Common issues and their solutions:

1. **Out of memory errors during training**:
   - Reduce batch size in training scripts
   - Decrease model size (dim, n_layers, n_heads)
   - Use gradient accumulation with smaller per-device batch sizes

2. **Slow training speed**:
   - Check GPU utilization to ensure all GPUs are being used effectively
   - Optimize data loading pipeline by using mmap for large datasets
   - Consider using FP16 mixed precision training

3. **Poor model performance**:
   - Ensure data is properly tokenized and formatted
   - Increase training duration
   - Try different learning rates and optimization strategies
   - Check for data quality issues in pre-training or SFT datasets

4. **Generation issues**:
   - Adjust temperature and top_k parameters for better text quality
   - Increase max_new_tokens for longer outputs
   - Improve prompt design to guide the model better

Sources: Experience with similar systems and code review

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)

</details>



This page provides comprehensive instructions for setting up the Baby-Llama2-Chinese environment, downloading necessary data, and preparing the system for model training. For information about actually training models, see [Training a Model](#6.2).

## System Requirements

### Hardware Requirements

```mermaid
graph TD
    subgraph "Recommended Hardware"
        A["GPU Requirements"] --> B["4 x NVIDIA RTX 3090"]
        A --> C["Sufficient RAM (32GB+)"]
        A --> D["Storage (200GB+)"]
    end
    
    subgraph "Minimum Hardware"
        E["At least 1 NVIDIA GPU"]
        F["16GB RAM"]
        G["100GB Storage"]
    end
```

The system requirements vary based on your specific use case:

- **Pre-training**: 4 NVIDIA RTX 3090 GPUs or equivalent (as used in the original development)
- **Fine-tuning**: Can be performed on a single GPU with sufficient VRAM (10GB+)
- **Inference/Evaluation**: Can run on a single GPU with at least 8GB VRAM

Note that you can adjust model size parameters to accommodate your available hardware.

Sources: [README.md:25-26]()

### Software Requirements

```mermaid
graph TD
    A["Python 3.8+"] --> B["PyTorch (1.10+)"]
    B --> C["torchrun for distributed training"]
    A --> D["Tokenizer dependencies"]
    D --> E["transformers library"]
    A --> F["Data processing libraries"]
    F --> G["pandas"]
    F --> H["numpy"]
```

Required software:
- Python 3.8 or higher
- PyTorch 1.10 or higher
- HuggingFace Transformers for tokenizer
- torchrun for distributed training
- Standard data processing libraries (pandas, numpy)

Sources: [README.md:26-28]()

## Installation Workflow

```mermaid
flowchart TD
    A["1. Clone Repository"] --> B["2. Install Dependencies"]
    B --> C["3. Download Pre-processed Data"]
    C --> D["4. Configure Data Paths"]
    D --> E["5. Process Data"]
    E --> F["6. Configure Model"]
    F --> G["7. System Ready for Training"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style B fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C fill:#f9f9f9,stroke:#333,stroke-width:1px
    style D fill:#f9f9f9,stroke:#333,stroke-width:1px
    style E fill:#f9f9f9,stroke:#333,stroke-width:1px
    style F fill:#f9f9f9,stroke:#333,stroke-width:1px
    style G fill:#f9f9f9,stroke:#333,stroke-width:1px
```

This diagram shows the complete installation workflow from repository cloning to having a system ready for training.

Sources: [README.md:17-35]()

## Step-by-Step Setup Guide

### 1. Clone the Repository

First, clone the repository and navigate to its directory:

```bash
git clone https://github.com/DLLXW/baby-llama2-chinese.git
cd baby-llama2-chinese
```

### 2. Install Dependencies

While the repository doesn't include a `requirements.txt` file, you'll need to install the following dependencies:

```bash
pip install torch numpy pandas transformers
```

### 3. Download Pre-processed Data

The system uses pre-processed training data stored on Baidu network disk.

For pre-training data:
1. Download the pre-processed corpus from the Baidu network disk link: [Baby-llama2-chinese Corpus](https://pan.baidu.com/s/18o4gF-G68qfgOGWQXgAg3g) (extraction code: 6unr)
2. Place the downloaded data in the `./data/` directory

For SFT (Supervised Fine-Tuning) data:
- The SFT data processing script will download the necessary data automatically

Sources: [README.md:19-21]()

### 4. Configure Data Processing

You'll need to configure the data paths in the data processing scripts before running them:

1. Open `data_process.py` and modify the `data_path_list` according to which pre-processed data files you downloaded
2. If you're processing SFT data, you may need to configure data sources in `sft_data_process.py`

Sources: [README.md:22-23]()

## Data Processing Flow

```mermaid
flowchart LR
    subgraph "Pre-training Data Processing"
        A["Download from Baidu Disk"] --> B["Place in ./data/"]
        B --> C["Configure data_process.py"]
        C --> D["Run data_process.py"]
        D --> E["Generate pretrain_data.bin"]
    end
    
    subgraph "SFT Data Processing"
        F["Run sft_data_process.py"] --> G["Process alpaca-zh and bell datasets"]
        G --> H["Generate ./sft_data/sft_data.csv"]
    end
    
    E --> I["System Ready for Pre-training"]
    H --> J["System Ready for Fine-tuning"]
```

This diagram illustrates how data flows through the system during the setup process, leading to files ready for both pre-training and fine-tuning.

Sources: [README.md:19-33]()

### 5. Generate Pre-training Data

Run the data processing script to create the pre-training data file:

```bash
python data_process.py
```

This command processes the downloaded data and generates a `pretrain_data.bin` file in the `./data/` directory.

Sources: [README.md:22-24]()

### 6. Process SFT Data (Optional)

If you plan to do supervised fine-tuning, process the SFT data:

```bash
python sft_data_process.py
```

This script processes alpaca-zh and bell datasets and creates `sft_data.csv` in the `./sft_data` directory.

Sources: [README.md:30-32]()

## Model Configuration

### Configuring Model Parameters

Before training, you need to adjust model parameters according to your available computational resources:

```mermaid
flowchart TD
    A["Model Parameters in pretrain.py"] --> B["max_seq_len"]
    A --> C["dim (embedding dimension)"]
    A --> D["n_layers"]
    A --> E["n_heads"]
    A --> F["batch_size"]
    
    subgraph "Example Configurations"
        G["Small Model (92M params)
           max_seq_len=512
           dim=512
           n_layers=8
           n_heads=8"]
        
        H["Medium Model (218M params)
           max_seq_len=1024
           dim=1024
           n_layers=12
           n_heads=8"]
    end
```

You'll need to modify the `pretrain.py` file to adjust model size parameters:
- `max_seq_len`: Maximum sequence length
- `dim`: Embedding dimension size
- `n_layers`: Number of transformer layers
- `n_heads`: Number of attention heads
- `batch_size`: Training batch size

If you experience out-of-memory errors, try reducing the batch size or model dimensions.

Sources: [README.md:24-25](), [README.md:167-174]()

## Setting Up Distributed Training

If you're using multiple GPUs for pre-training, you'll use `torchrun` for distributed training:

```bash
# Create a persistent terminal session (optional but recommended)
screen -S training_session

# Launch distributed training with 4 GPUs
torchrun --standalone --nproc_per_node=4 pretrain.py
```

For a single GPU setup, you can run:

```bash
python pretrain.py
```

Sources: [README.md:26-28]()

## Troubleshooting Common Issues

### Out of Memory Errors

If you encounter CUDA out of memory errors:
1. Reduce `batch_size` in the training script
2. Decrease model size parameters (`dim`, `n_layers`, `n_heads`)
3. Reduce `max_seq_len`
4. Use gradient accumulation by increasing the `gradient_accumulation_steps` parameter

### Data Processing Issues

If data processing fails:
1. Ensure you've properly configured `data_path_list` in `data_process.py`
2. Verify that the downloaded data is correctly placed in the `./data/` directory
3. Make sure you have sufficient disk space for the processed data

### Running Screen in Background

To detach from a screen session without terminating it:
- Press `Ctrl+A` followed by `D`

To reattach to an existing screen session:
- Run `screen -r training_session`

## Verification of Installation

To verify that your installation is correct, you can run a simple evaluation on a pre-trained model:

```bash
python eval_pretrain.py
```

If everything is set up correctly, this should load a pre-trained model and generate sample text.

Sources: [README.md:37-38]()

## Data Sources and Configuration

The system uses the following data sources for training:

| Purpose | Data Source | Description |
|---------|-------------|-------------|
| Pre-training | Wikipedia Chinese | Chinese Wikipedia data |
| Pre-training | Baidu Baike | Chinese encyclopedia data |
| Pre-training | C4_zh | Chinese portion of C4 dataset |
| Pre-training | WuDaoCorpora | 200GB dataset from BAAI |
| Pre-training | Medical data | Medical domain text data |
| SFT | alpaca-zh | ~50k Chinese instruction data |
| SFT | bell | ~1M Chinese instruction data |
| SFT | Medical SFT data | Various medical domain instruction datasets |

You can configure which data sources to use by modifying the data processing scripts.

Sources: [README.md:52-61](), [README.md:126-139]()

## Next Steps

After completing the installation and setup:

1. Proceed to [Training a Model](#6.2) to learn how to train and fine-tune your model
2. Or go to [Evaluating and Using Models](#6.3) if you've downloaded pre-trained models and want to use them directly

---

# Page: Training a Model

# Training a Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pretrain.py](pretrain.py)
- [sft.py](sft.py)

</details>



This document provides a step-by-step guide for training the Baby-Llama2-Chinese models, covering both pre-training from scratch and supervised fine-tuning (SFT) for instruction following. This page focuses on the practical aspects of training execution, not on data preparation. For information about data processing, see [Data Processing](#3).

## Training Pipeline Overview

The training pipeline in Baby-Llama2-Chinese consists of two main stages: pre-training and supervised fine-tuning. Pre-training builds the foundation of language understanding from large corpora, while SFT makes the model more useful for specific tasks or domains.

```mermaid
flowchart TD
    subgraph "Pre-training Process"
        A["Processed Binary Data"]
        B["Initialize Transformer Model"]
        C["Load PretrainDataset"]
        D["Training Loop"]
        E["Checkpointing"]
        F["Trained Base Model"]
        
        A --> C
        B --> D
        C --> D
        D --> E
        E --> F
    end
    
    subgraph "Supervised Fine-Tuning Process"
        G["SFT Dataset (CSV)"]
        H["Load Pre-trained Model"]
        I["SFTDataset with Prompt/Response"]
        J["SFT Training Loop"]
        K["Loss Masking"]
        L["Fine-tuned Model"]
        
        G --> I
        H --> J
        I --> J
        J --> K
        K --> J
        J --> L
    end
    
    F --> H
```

Sources: [pretrain.py](), [sft.py]()

## Pre-training Configuration

Before starting pre-training, you need to configure both the model architecture and training parameters. The model architecture defines the size and capabilities of the model, while training parameters control the optimization process.

### Model Architecture Configuration

Baby-Llama2-Chinese lets you configure various model architecture parameters to balance between model capability and computational requirements:

| Parameter | Description | Default Values | Location |
|-----------|-------------|----------------|----------|
| `max_seq_len` | Maximum sequence length | 512-1024 | [pretrain.py:186]() |
| `dim` | Embedding dimension | 512-1024 | [pretrain.py:187]() |
| `n_layers` | Number of transformer layers | 8-12 | [pretrain.py:188]() |
| `n_heads` | Number of attention heads | 8 | [pretrain.py:189]() |
| `multiple_of` | Ensures dimensions are multiples of this value | 32 | [pretrain.py:190]() |
| `dropout` | Dropout probability (0 for pre-training) | 0.0 | [pretrain.py:191]() |

### Training Parameters Configuration

The following parameters control the optimization process:

| Parameter | Description | Pre-training Value | SFT Value |
|-----------|-------------|-------------------|-----------|
| `learning_rate` | Peak learning rate | 3e-4 | 2e-5 |
| `weight_decay` | L2 regularization | 1e-1 | 1e-4 |
| `batch_size` | Batch size per GPU | 32 | 32 |
| `grad_clip` | Gradient clipping value | 1.0 | 1.0 |
| `warmup_iters` | Learning rate warmup steps | 1000 | 1000 |
| `lr_decay_iters` | Learning rate decay steps | 80000 | 50000 |
| `min_lr` | Minimum learning rate | 1e-5 | 1e-6 |

Sources: [pretrain.py:172-203](), [sft.py:166-194]()

## Pre-training Execution

### Data Preparation

Before starting pre-training, ensure your data is properly processed and in the correct format:

1. Download pre-processed tokenized data or process your own using [data_process.py]()
2. Place the binary data file(s) in the `./data/` directory
3. Update the `data_path_list` in [pretrain.py:273-279]() to include your data paths

### Starting Pre-training

To start pre-training on a single GPU:

```bash
python pretrain.py
```

For multi-GPU training using PyTorch's Distributed Data Parallel:

```bash
torchrun --standalone --nproc_per_node=N pretrain.py
```

Where `N` is the number of GPUs to use.

```mermaid
sequenceDiagram
    participant User
    participant Pretrain as "pretrain.py"
    participant Model as "Transformer Model"
    participant Dataset as "PretrainDataset"
    participant Optimizer as "AdamW Optimizer"
    
    User->>Pretrain: Run script
    Pretrain->>Pretrain: Initialize logger
    Pretrain->>Pretrain: Setup DDP (if enabled)
    Pretrain->>Dataset: Initialize with data_path_list
    Pretrain->>Model: Configure model architecture
    Pretrain->>Model: Initialize parameters
    Pretrain->>Optimizer: Initialize with model parameters
    
    loop For each epoch
        loop For each batch
            Dataset->>Pretrain: Provide X, Y batch
            Pretrain->>Model: Forward pass
            Model->>Pretrain: Return logits and loss
            Pretrain->>Optimizer: Backward pass and update
            
            alt Every log_interval steps
                Pretrain->>User: Log training progress
            end
            
            alt Every save_interval steps
                Pretrain->>Pretrain: Save checkpoint
            end
        end
        Pretrain->>Pretrain: Save epoch checkpoint
    end
```

Sources: [pretrain.py:49-105](), [pretrain.py:324-331]()

### Key Components

#### 1. Learning Rate Scheduling

The pre-training process uses a cosine decay learning rate schedule with warmup:

```mermaid
graph LR
    A["Initial LR (0)"] -->|"Linear increase over warmup_iters"| B["Peak LR (learning_rate)"]
    B -->|"Cosine decay over lr_decay_iters"| C["Min LR (min_lr)"]
```

This is implemented in the `get_lr` function in [pretrain.py:36-47]()

#### 2. Mixed Precision Training

The training process uses PyTorch's Automatic Mixed Precision (AMP) to accelerate training while maintaining accuracy:

```mermaid
flowchart TD
    A["Model Forward Pass (float16)"]
    B["Loss Calculation (float16)"]
    C["GradScaler Scales Loss"]
    D["Backward Pass"]
    E["GradScaler Unscales Gradients"]
    F["Gradient Clipping"]
    G["Optimizer Update"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
```

Sources: [pretrain.py:65-82](), [pretrain.py:304-305]()

## Supervised Fine-Tuning (SFT)

After pre-training, you can fine-tune the model on instruction datasets to make it respond to user queries in a helpful way.

### Data Preparation for SFT

1. Ensure your SFT data is processed and available in `./sft_data/sft_data.csv`
2. The CSV file should contain prompt-answer pairs

### Starting Fine-Tuning

To fine-tune a pre-trained model:

```bash
python sft.py
```

The SFT script will:
1. Load the SFT dataset from CSV
2. Initialize a model with the same architecture as your pre-trained model
3. Load the pre-trained weights
4. Fine-tune the model with a lower learning rate

```mermaid
sequenceDiagram
    participant User
    participant SFT as "sft.py"
    participant Model as "Transformer Model"
    participant Dataset as "SFTDataset"
    participant Tokenizer as "ChatGLMTokenizer"
    
    User->>SFT: Run script
    SFT->>Dataset: Load SFT data from CSV
    SFT->>Tokenizer: Initialize for tokenization
    SFT->>Dataset: Create with tokenizer and data
    SFT->>Model: Initialize with architecture
    SFT->>Model: Load pre-trained weights
    SFT->>SFT: Setup optimizer with lower learning rate
    
    loop For each epoch
        loop For each batch
            Dataset->>SFT: Provide X, Y, loss_mask batch
            SFT->>Model: Forward pass
            Model->>SFT: Return logits
            SFT->>SFT: Calculate masked loss
            SFT->>SFT: Update model weights
            
            alt Every log_interval steps
                SFT->>User: Log training progress
            end
        end
        SFT->>SFT: Save epoch checkpoint
    end
```

Sources: [sft.py:49-97](), [sft.py:316-323]()

### Key Differences from Pre-training

#### 1. Loss Masking

In SFT, loss is only calculated on the response tokens, not on the prompt tokens. This is implemented using a loss mask:

```mermaid
flowchart LR
    A["Input Sequence"] --> B["Split into Prompt and Response"]
    B --> C["Create Loss Mask (0 for Prompt, 1 for Response)"]
    C --> D["Calculate Loss Only on Response Tokens"]
```

Sources: [sft.py:66-70]()

#### 2. Learning Rate

SFT uses a much lower learning rate (2e-5) compared to pre-training (3e-4) to avoid catastrophic forgetting.

#### 3. Pre-trained Model Loading

The SFT script loads a pre-trained model before starting fine-tuning:

```python
model.load_state_dict(torch.load('./out/baike_pretrain/epoch_0.pth'))
```

Sources: [sft.py:293]()

## Practical Considerations and Tips

### Hardware Requirements

The default configuration works with 4 NVIDIA 3090 GPUs:

```
torchrun --standalone --nproc_per_node=4 pretrain.py
```

For smaller GPUs, you may need to:
1. Reduce the batch size
2. Reduce the model size (smaller `dim`, fewer `n_layers`)
3. Use gradient accumulation to simulate larger batches

### Monitoring Training

The training script creates logs in the output directory:
- Pre-training logs: `out/pretrain/log.log`
- SFT logs: `out/sft/log.log`

These logs contain information about loss values, learning rates, and time estimates.

### Checkpoints and Resuming Training

Checkpoints are saved:
- Every `save_interval` steps (default: 10000 for pre-training)
- At the end of each epoch

To resume training from a checkpoint, set `init_from = 'resume'` in the configuration.

### Available Model Configurations

The repository provides several pre-configured model sizes:

| Model Size | Parameters | Configuration |
|------------|------------|---------------|
| Small | ~92M | `max_seq_len=512`, `dim=512`, `n_layers=8`, `n_heads=8` |
| Medium | ~218M | `max_seq_len=1024`, `dim=1024`, `n_layers=12`, `n_heads=8` |

Sources: [README.md:167-174]()

## Evaluating Trained Models

After training is complete, you can evaluate your models:
- For pre-trained models: Use `eval_pretrain.py` to test text continuation capabilities
- For fine-tuned models: Use `eval.py` to test instruction following

For more information on evaluation, see [Evaluating and Using Models](#6.3).

Sources: [README.md:194-196](), [README.md:227-230]()

---

# Page: Evaluating and Using Models

# Evaluating and Using Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [eval.py](eval.py)
- [eval_pretrain.py](eval_pretrain.py)

</details>



This document provides comprehensive instructions on how to evaluate pre-trained and fine-tuned models in the Baby-Llama2-Chinese repository, as well as how to use these models to generate text. The focus is on practical usage of the evaluation scripts, configuring generation parameters, and understanding the outputs from different model variants.

For information about training models, see [Training a Model](#6.2).

## Model Evaluation Overview

The Baby-Llama2-Chinese repository provides two main scripts for model evaluation:

1. `eval_pretrain.py` - For evaluating pre-trained models on text continuation tasks
2. `eval.py` - For evaluating fine-tuned models on instruction-following tasks

```mermaid
flowchart TD
    subgraph "Model Evaluation Process"
        A["Select Model Type"] --> B{"Pre-trained or Fine-tuned?"}
        B -->|"Pre-trained"| C["Use eval_pretrain.py"]
        B -->|"Fine-tuned"| D["Use eval.py"]
        
        C --> E["Configure Parameters"]
        D --> E
        
        E --> F["Prepare Input Prompts"]
        F --> G["Run Evaluation Script"]
        G --> H["Review Generated Text"]
    end
```

Sources: [eval_pretrain.py:1-116](), [eval.py:1-120]()

## Evaluating Pre-trained Models

Pre-trained models are evaluated on their ability to continue text from a given prompt. This evaluates the model's language modeling capabilities before any instruction fine-tuning.

### Using eval_pretrain.py

The `eval_pretrain.py` script loads a pre-trained model and generates continuations for a set of input prompts.

#### Configuration

Before running the script, you should configure the following parameters in the script:

```mermaid
flowchart LR
    subgraph "eval_pretrain.py Configuration"
        A["Model Parameters"] --> B["max_seq_len, dim, n_layers, n_heads"]
        C["Generation Parameters"] --> D["max_new_tokens, temperature, top_k"]
        E["Model Checkpoint"] --> F["ckpt_path = 'out/Llama2-Chinese-218M-v1/epoch_0.pth'"]
        G["Input Prompts"] --> H["data list with 'question' entries"]
    end
```

Sources: [eval_pretrain.py:20-31](), [eval_pretrain.py:38-42](), [eval_pretrain.py:63-64](), [eval_pretrain.py:87-91]()

Key parameters to configure:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `max_new_tokens` | Number of tokens to generate | 100 |
| `temperature` | Controls randomness in generation | 1.0 |
| `top_k` | Limits token selection to top k most probable tokens | 30 |
| `ckpt_path` | Path to the model checkpoint | 'out/Llama2-Chinese-218M-v1/epoch_0.pth' |

Sources: [eval_pretrain.py:24-26](), [eval_pretrain.py:63]()

#### Example Usage

1. Modify the `ckpt_path` variable to point to your pre-trained model checkpoint
2. Customize the input prompts in the `data` list
3. Run the script:

```bash
python eval_pretrain.py
```

The script will output the generated text for each prompt:

```
[prompt]: 床前明月光，疑是地上霜。举头望明月，
[answer]: 低头思故乡。人生如风，风雨来时裹住风，风雨后时披着雨。世事茫茫难料，世间万物皆随波逐流。
---------------
```

Sources: [eval_pretrain.py:95-109](), [README.md:195-196]()

## Evaluating Fine-tuned Models

Fine-tuned models are evaluated on their ability to follow instructions and provide coherent responses to questions.

### Using eval.py

The `eval.py` script loads a fine-tuned model and generates responses to a set of input questions.

#### Configuration

Configuration parameters are similar to `eval_pretrain.py` with some important differences:

```mermaid
flowchart LR
    subgraph "eval.py Configuration"
        A["Model Parameters"] --> B["max_seq_len, dim, n_layers, n_heads"]
        C["Generation Parameters"] --> D["max_new_tokens, temperature, top_k"]
        E["Model Checkpoint"] --> F["ckpt_path = 'out/sft_Llama2-Chinese-92M-v2/epoch_4.pth'"]
        G["Input Questions"] --> H["data list with 'question' and 'target' entries"]
    end
```

Sources: [eval.py:20-31](), [eval.py:33-37](), [eval.py:63-64](), [eval.py:89-93]()

Key differences from `eval_pretrain.py`:
- Different model checkpoint path (points to an SFT model)
- Higher `top_k` value (100 instead of 30)
- Input format includes special `<bos>` token
- Different prompt types (typically questions rather than text continuation)

Sources: [eval.py:25](), [eval.py:63](), [eval.py:100]()

#### Example Usage

1. Modify the `ckpt_path` variable to point to your fine-tuned model checkpoint
2. Customize the input questions in the `data` list
3. Run the script:

```bash
python eval.py
```

The script will output the response for each question:

```
[prompt]: 最近我在办公室坐久了会感到头晕，请问这是什么原因?有什么缓解办法吗？
[answer]: 长时间保持同一姿势会导致血液循环不畅，影响血使用的食用，从而导致头晕。您可以尝试以下方法缓解：1. 调整坐姿或站立的姿势，让身体的休息时间；2. 经常活动身体，如走动、做一些简单的伸展运动；3. 保持良好的睡眠质量，避免在睡前过度使用电子设备；4. 饮食要均衡，避免吃太过于油腻或刺激性的食物。
---------------
```

Sources: [eval.py:97-113](), [README.md:38-39]()

## Model Generation Parameters

Understanding and adjusting generation parameters is crucial for getting good results from the models.

```mermaid
flowchart TD
    subgraph "Text Generation Parameters"
        A["temperature"] --> B["Controls randomness in generation"]
        C["top_k"] --> D["Limits vocabulary selection"]
        E["max_new_tokens"] --> F["Controls response length"]
        
        subgraph "Parameter Effects"
            G["Higher temperature"] --> H["More diverse but potentially less coherent"]
            I["Lower temperature"] --> J["More deterministic but potentially repetitive"]
            K["Higher top_k"] --> L["More vocabulary choices"]
            M["Lower top_k"] --> N["More focused responses"]
        end
    end
```

Sources: [eval_pretrain.py:24-26](), [eval.py:24-26]()

### Key Generation Parameters

| Parameter | Description | Effect when increased | Effect when decreased |
|-----------|-------------|----------------------|----------------------|
| `temperature` | Controls randomness in token selection | More diverse, creative outputs | More deterministic, focused outputs |
| `top_k` | Limits token selection to top k most probable tokens | More vocabulary variety | More focused on highly probable tokens |
| `max_new_tokens` | Maximum number of tokens to generate | Longer responses | Shorter responses |

Sources: [eval_pretrain.py:24-26](), [eval.py:24-26]()

## Comparing Model Variants

The Baby-Llama2-Chinese repository provides several pre-trained and fine-tuned models with different parameter sizes and training data.

```mermaid
flowchart TD
    subgraph "Model Variants"
        A["Pre-trained Models"] --> B["Llama2-Chinese-92M"]
        A --> C["Llama2-Chinese-218M"]
        
        B --> D["v1 (82.78B tokens)"]
        B --> E["v2 (140B tokens)"]
        C --> F["v1 (82.78B tokens)"]
        C --> G["v2 (140B tokens)"]
        C --> H["v3 (634B tokens)"]
        
        I["Fine-tuned Models"] --> J["NormalChat Models"]
        I --> K["MedicalChat Models"]
        
        J --> L["Based on different pre-trained models"]
        K --> M["Based on different pre-trained models"]
    end
```

Sources: [README.md:167-175](), [README.md:213-225]()

### Pre-trained Model Comparison

Pre-trained models differ in size and amount of training data:

| Model Name | Parameters | Tokens | Architecture |
|------------|------------|--------|--------------|
| Llama2-Chinese-92M-v1 | 92M | 82.78B | max_seq_len=512, dim=512, n_layers=8, n_heads=8 |
| Llama2-Chinese-92M-v2 | 92M | 140B | max_seq_len=512, dim=512, n_layers=8, n_heads=8 |
| Llama2-Chinese-218M-v1 | 218M | 82.78B | max_seq_len=1024, dim=1024, n_layers=12, n_heads=8 |
| Llama2-Chinese-218M-v2 | 218M | 140B | max_seq_len=1024, dim=1024, n_layers=12, n_heads=8 |
| Llama2-Chinese-218M-v3 | 218M | 634B | max_seq_len=1024, dim=1024, n_layers=12, n_heads=8 |

Sources: [README.md:167-175]()

### Fine-tuned Model Comparison

Fine-tuned models are specialized for different use cases:

| Model Name | Base Model | Fine-tuning Data | Specialization |
|------------|------------|------------------|---------------|
| Llama2-Chinese-*-NormalChat | Various pre-trained models | alpaca-zh + bell | General conversation |
| Llama2-Chinese-*-MedicalChat | Various pre-trained models | Medical datasets | Medical domain questions |

Sources: [README.md:213-225]()

## Example Usage Scenarios

### Text Continuation (Pre-trained Models)

Pre-trained models excel at continuing text from a prompt:

```
[prompt]: 床前明月光，疑是地上霜。举头望明月，
[answer]: 低头思故乡。人生如风，风雨来时裹住风，风雨后时披着雨。世事茫茫难料，世间万物皆随波逐流。
```

Sources: [README.md:198-203]()

### Question Answering (Fine-tuned Models)

Fine-tuned models can answer specific questions:

```
[prompt]: 请问，世界上最大的动物是什么？
[answer]: 世界上最大的动物是蓝鲸。它们的体重可以达到4000至5000公斤，体重可达到7000至9000公斤。
```

Sources: [README.md:257-262]()

### Domain-specific Questions (Medical Fine-tuned Models)

Models fine-tuned on medical data perform better on medical questions:

```
[prompt]: 前列腺囊肿的症状是什么？
[answer]: 尿频；脓性分泌物；血尿；尿急；前列腺痛；脓肿；尿痛；尿后滴沥；排尿困难及尿潴留
```

Sources: [README.md:244-255]()

## Practical Tips for Model Evaluation

1. **Checkpoint Selection**: Choose the appropriate model checkpoint based on your needs:
   - Larger models (218M) generally perform better than smaller ones (92M)
   - Models trained on more tokens (v2, v3) typically have better language understanding
   - Domain-specific models perform better on domain questions but may be worse at general tasks

2. **Generation Parameters**:
   - For creative tasks: Use higher temperature (0.8-1.2)
   - For factual responses: Use lower temperature (0.3-0.7)
   - Adjust `top_k` based on vocabulary diversity needed
   - Increase `max_new_tokens` for longer responses

3. **Prompt Engineering**:
   - Be clear and specific in your prompts
   - For fine-tuned models, phrase inputs as questions or instructions
   - For pre-trained models, provide sufficient context for text continuation

Sources: [README.md:167-225](), [eval_pretrain.py:24-26](), [eval.py:24-26]()

## Performance Evaluation

While the repository doesn't include formal evaluation metrics, you can implement BLEU score calculation by uncommenting the code in both evaluation scripts:

```python
import jieba
target_lst=[jieba.lcut(result.lower()) for result in target_lst]
preds_lst=[jieba.lcut(result.lower()) for result in ans_lst]
scores = compute_bleu(preds_lst, target_lst)
print(scores)
```

This calculates BLEU scores between generated outputs and reference texts, providing a quantitative measure of generation quality.

Sources: [eval_pretrain.py:111-115](), [eval.py:115-119]()