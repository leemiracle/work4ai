<!-- source: DeepWiki mcp.deepwiki.com · repo DLLXW/baby-llama2-chinese · page 1 Overview · fetched 2026-11-26 -->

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

