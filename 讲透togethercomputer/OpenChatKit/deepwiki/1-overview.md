<!-- source: DeepWiki mcp.deepwiki.com · repo togethercomputer/OpenChatKit · page 1 Overview · fetched 2026-12-02 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/GPT-NeoXT-Chat-Base-20B.md](docs/GPT-NeoXT-Chat-Base-20B.md)
- [environment.yml](environment.yml)

</details>



## Purpose and Scope

OpenChatKit is an open-source toolkit designed to create specialized and general-purpose language models for various applications. This document provides an overview of the OpenChatKit system, its architecture, and how the different components interact with each other. For specific details about training, inference, or individual models, please refer to their respective wiki pages.

Sources: [README.md:1-34]()

## Core Components

OpenChatKit consists of several core components that work together to enable model training, fine-tuning, and deployment:

1. **Training System** - Handles distributed training of large language models
2. **Inference System** - Provides interfaces for interacting with trained models
3. **Data Management** - Manages datasets for training and inference
4. **Model Management** - Handles model lifecycle including conversion and checkpointing

These core components are supported by auxiliary systems for event reporting, checkpointing, and upload management.

Sources: [README.md:3-11](), [environment.yml:1-33]()

## System Architecture

The following diagram illustrates the high-level architecture of OpenChatKit:

```mermaid
graph TD
    subgraph "Core Components"
        Training["Training System"]
        Inference["Inference System"]
        DataMgmt["Data Management"]
        ModelMgmt["Model Management"]
    end
    
    subgraph "Supporting Systems"
        EventReport["Event Reporting"]
        UploadMgmt["Upload Management"]
        Checkpointing["Checkpointing"]
    end
    
    DataMgmt --> Training
    ModelMgmt --> Training
    ModelMgmt --> Inference
    Training --> Checkpointing
    Checkpointing --> ModelMgmt
    Checkpointing --> UploadMgmt
    Training --> EventReport
    
    ModelMgmt -.-> |"Converted models"| Inference
    DataMgmt -.-> |"Optional retrieval data"| Inference
```

OpenChatKit supports a complete workflow from model training to inference. The training system leverages both pipeline parallelism and data parallelism to efficiently train large models across multiple GPUs. Trained models can be converted to Hugging Face format for broader compatibility and easier deployment.

Sources: [README.md:111-144](), [README.md:165-226](), [README.md:279-297]()

## Training Pipeline

The training pipeline is a critical component that enables efficient fine-tuning of large language models. It supports different model architectures, primarily GPTNeoX and Llama variants.

```mermaid
flowchart LR
    subgraph "Data Pipeline"
        DataLoader["StreamDatasetList"]
        UL2RProcessor["UL2R Processor\n(Optional denoising)"]
    end
    
    subgraph "Model Architecture"
        GPTNeoX["GPTNeoX Modules"]
        Llama["Llama Modules"]
        ModelChoice{"Model Type"}
    end
    
    subgraph "Distributed Training"
        PP["Pipeline Parallelism\n(GPipe)"]
        DP["Data Parallelism\n(AllReduce)"]
        DistTrain["dist_clm_train.py"]
    end
    
    subgraph "Checkpointing"
        Save["save_checkpoint()"]
        Upload["UploadManager\n(S3 upload)"]
        Convert["convert_to_hf scripts"]
    end
    
    DataLoader --> |"Batched data"| DistTrain
    DataLoader --> |"Optional"| UL2RProcessor --> DistTrain
    
    DistTrain --> ModelChoice
    ModelChoice --> |"gptneox"| GPTNeoX
    ModelChoice --> |"llama"| Llama
    
    GPTNeoX & Llama --> PP
    PP --> DP
    DP --> DistTrain
    
    DistTrain --> |"Periodic checkpoints"| Save
    Save --> Upload
    Save --> Convert
```

The training system supports monitoring capabilities through both loguru and Weights & Biases, allowing users to track training progress and visualize metrics.

Sources: [README.md:261-276](), [docs/GPT-NeoXT-Chat-Base-20B.md:110-123]()

## Inference System

The inference system provides a way to interact with trained models through a command-line interface. It also supports optional retrieval augmentation for enhanced responses.

```mermaid
flowchart TD
    subgraph "User Interface"
        Shell["OpenChatKitShell\n(bot.py)"]
        Commands["Commands\n(/say, /reset, etc.)"]
    end
    
    subgraph "Model Management"
        ChatModel["ChatModel class"]
        DeviceAllocation["Device allocation\n(GPU/CPU/Disk)"]
        StopCriteria["StopWordsCriteria"]
    end
    
    subgraph "Optional Retrieval"
        WikiIndex["Wikipedia Index"]
        Search["Search functionality"]
    end
    
    User["User"] --> Shell
    Shell --> Commands
    Shell --> ChatModel
    ChatModel --> DeviceAllocation
    ChatModel --> StopCriteria
    
    Shell -.-> |"Optional"| WikiIndex
    WikiIndex --> Search
    Search --> Shell
    
    ChatModel --> |"Response"| Shell --> |"Output"| User
```

The inference system can load models either from local directories or directly from Hugging Face, providing flexibility in deployment options.

Sources: [README.md:79-110](), [README.md:279-312]()

## Supported Models

OpenChatKit provides and supports several pre-trained models:

| Model | Parameters | Base Model | Description |
|-------|------------|------------|-------------|
| GPT-NeoXT-Chat-Base-20B | 20B | GPT-NeoX-20B | A large chat model trained on the OIG dataset |
| Pythia-Chat-Base-7B | 7B | Pythia-6.9B-deduped | A medium-sized chat model for mainstream use |
| Llama-2-7B-32K | 7B | Llama-2 | A long-context model with 32K token capacity |
| RedPajama-INCITE-Chat-3B | 3B | RedPajama | A smaller chat model for resource-constrained environments |

All models are fine-tuned on conversation datasets like OIG and can be further customized for specific applications.

Sources: [README.md:5-10](), [docs/GPT-NeoXT-Chat-Base-20B.md:60-64]()

## Data Management

OpenChatKit supports various datasets for training and inference, primarily focusing on the OIG dataset built in collaboration with LAION, Together, and Ontocord.ai. For retrieval-augmented generation, it includes a Wikipedia index.

```mermaid
flowchart TD
    subgraph "Data Acquisition"
        PrepareData["prepare_data.py"]
        OIG["OIG Dataset"]
        OIGMod["OIG-moderation"]
        Wikipedia["Wikipedia Index"]
        Other["Other datasets"]
    end
    
    subgraph "Data Loading"
        StreamDataset["StreamDataset"]
        StreamDatasetList["StreamDatasetList"]
        TaskSampling["Task sampling\nwith weights"]
    end
    
    subgraph "Data Processing"
        UL2R["UL2R Denoising"]
        Tokenizer["Tokenization"]
        Batching["Batching"]
    end
    
    PrepareData --> OIG & OIGMod & Wikipedia & Other
    OIG & OIGMod & Other --> StreamDataset
    StreamDataset --> StreamDatasetList
    StreamDatasetList --> TaskSampling
    
    TaskSampling --> Tokenizer --> Batching
    TaskSampling -.-> |"Optional"| UL2R --> Batching
    
    Batching --> |"To training"| Training["Training System"]
    Wikipedia --> |"To retrieval"| Retrieval["Inference with Retrieval"]
```

The data management component includes utilities for preparing, loading, and processing datasets efficiently for model training and inference.

Sources: [README.md:66-76](), [README.md:166-183]()

## Key Features

OpenChatKit offers several key features that make it a powerful toolkit for working with large language models:

1. **Distributed Training** - Support for both pipeline parallelism and data parallelism for efficient training across multiple GPUs
2. **Model Flexibility** - Support for multiple model architectures, primarily GPTNeoX and Llama variants
3. **Retrieval Augmentation** - Optional integration with a retrieval system for enhanced responses
4. **Model Conversion** - Tools for converting checkpoints to Hugging Face format for broader compatibility
5. **Monitoring** - Support for tracking training progress through loguru and Weights & Biases

These features enable users to train, fine-tune, and deploy large language models effectively for various applications.

Sources: [README.md:3-11](), [README.md:261-276]()

## Getting Started

To get started with OpenChatKit, users need to set up the environment, download the necessary models and datasets, and then can proceed with either training or inference.

The environment setup involves installing dependencies like PyTorch, CUDA, and other libraries through the provided environment.yml file.

```
conda activate OpenChatKit
python inference/bot.py --model togethercomputer/Pythia-Chat-Base-7B
```

For those interested in fine-tuning models, the repository provides scripts for preparing data, downloading base models, and running the training loop.

For more detailed information about specific aspects of the system, please refer to the appropriate wiki pages in the table of contents.

Sources: [README.md:36-77](), [README.md:112-144]()

---

