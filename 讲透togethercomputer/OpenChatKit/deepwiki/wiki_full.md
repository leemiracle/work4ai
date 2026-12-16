# Page: Overview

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

# Page: Training System

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [retrieval/README.md](retrieval/README.md)
- [training/README.md](training/README.md)
- [training/dist_clm_train.py](training/dist_clm_train.py)

</details>



## Purpose and Scope

The Training System is a core component of OpenChatKit responsible for training and fine-tuning large language models (LLMs) in a distributed, efficient manner. This system supports training models such as GPT-NeoX and Llama variants using both pipeline and data parallelism to scale across multiple GPUs and nodes.

This page explains the architecture and key components of the training system, how it handles distributed training, data loading, model checkpointing, and event reporting. For information about making inference with trained models, see [Inference System](#3).

Sources: [training/dist_clm_train.py:1-478]()

## Training System Architecture

The training system is built around a distributed pipeline that enables efficient training of large language models across multiple GPUs or nodes. It integrates with other OpenChatKit components to form a complete training solution.

```mermaid
flowchart TD
    subgraph "Training System"
        training["dist_clm_train.py"]
        train_loop["train_loop()"]
        test_loop["test_loop()"]
        calculate_steps["calculate_training_steps()"]
    end

    subgraph "Data Management" 
        data_loader["get_train_data_loader()"]
        eval_loader["get_eval_data_loader()"]
        tokenizer["build_tokenizer()"]
    end

    subgraph "Model Management"
        pp_module["get_pp_module()"]
        config["AutoConfig"]
    end

    subgraph "Distributed Communication"
        init_comm["init_communicators()"]
        dp_comm["Data Parallel Comm"]
        pp_comm["Pipeline Parallel Comm"]
    end

    subgraph "Checkpointing"
        save_cp["save_checkpoint()"]
        load_cp["load_checkpoint()"]
        upload_mgr["UploadManager"]
    end

    subgraph "Event Reporting"
        event_reporter["EventReporter"]
    end

    training --> init_comm
    training --> tokenizer
    training --> data_loader
    training --> eval_loader
    training --> calculate_steps
    training --> pp_module
    training --> config
    training --> train_loop
    training --> test_loop
    training --> load_cp

    train_loop --> event_reporter
    train_loop --> test_loop
    train_loop --> save_cp
    save_cp --> upload_mgr

    dp_comm <--> train_loop
    pp_comm <--> train_loop
```

The training system orchestrates the training process by:
1. Initializing distributed communications
2. Loading and configuring the model
3. Setting up data loaders for training and evaluation
4. Executing the training loop with gradient steps
5. Periodically evaluating model performance
6. Saving and optionally uploading checkpoints

Sources: [training/dist_clm_train.py:75-260](), [training/dist_clm_train.py:324-475]()

## Distributed Training Pipeline

OpenChatKit's training system uses a combination of pipeline parallelism and data parallelism to efficiently distribute model training across multiple GPUs. This approach allows for training models that would be too large to fit on a single GPU.

```mermaid
flowchart LR
    subgraph "Pipeline Parallelism"
        direction TB
        GPU1["GPU 1\nLayers 1-N/P"]
        GPU2["GPU 2\nLayers N/P+1-2N/P"]
        GPUP["GPU P\nLayers (P-1)N/P-N"]
        GPU1 --> GPU2 --> GPUP
        GPUP --"Backward Pass"--> GPU2 --"Backward Pass"--> GPU1
    end

    subgraph "Data Parallelism"
        direction TB
        Pipeline1["Pipeline 1\n(P GPUs)"]
        Pipeline2["Pipeline 2\n(P GPUs)"]
        PipelineD["Pipeline D\n(P GPUs)"]
        AllReduce["AllReduce\nGradient Sync"]
        Pipeline1 <--> AllReduce
        Pipeline2 <--> AllReduce
        PipelineD <--> AllReduce
    end

    subgraph "Training Coordinator"
        dist_train["dist_clm_train.py"]
        pp_utils["pipeline_parallel/dist_pp_utils.py"]
    end

    dist_train --> Pipeline1 & Pipeline2 & PipelineD
    pp_utils --> Pipeline1 & Pipeline2 & PipelineD
```

### Pipeline Parallelism

Pipeline parallelism divides the model layers across multiple GPUs. Each GPU holds a portion of the model's layers and processes a micro-batch of data. The output from one GPU is passed as input to the next GPU in the pipeline.

Key implementation details:
- Uses GPipe implementation for efficient pipeline scheduling
- Each GPU processes a portion of the model's layers
- Micro-batches flow through the pipeline to maximize GPU utilization
- The pipeline parallel group size is configured with `--pipeline-group-size`

### Data Parallelism

Data parallelism runs multiple copies of the model (pipelines) across different sets of GPUs, with each pipeline processing different batches of data. Gradients are synchronized across all data-parallel workers using AllReduce operations.

Key implementation details:
- Multiple pipeline replicas process different data batches
- Gradient synchronization happens via AllReduce after each backward pass
- The data parallel group size is configured with `--data-group-size`
- The total world size is `pipeline-group-size × data-group-size`

Sources: [training/dist_clm_train.py:83-105](), [training/README.md:15-26]()

## Data Loading and Processing

The training system includes a flexible data loading mechanism that can sample from multiple datasets with different weights.

```mermaid
flowchart TD
    subgraph "Data Configuration"
        task_args["--task-name\n(with sampling weights)"]
        seq_length["--seq-length"]
        batch_size["--batch-size"]
    end

    subgraph "Data Pipeline"
        get_loader["get_train_data_loader()"]
        stream_dataset["StreamDataset"]
        stream_list["StreamDatasetList"]
        tokenize["Tokenization"]
        batch["Batching"]
    end

    task_args --> get_loader
    seq_length --> get_loader
    batch_size --> get_loader
    
    get_loader --> stream_dataset
    stream_dataset --> stream_list
    stream_list --> tokenize
    tokenize --> batch
    
    batch --> train_loop["train_loop()"]
```

Data loading features:
- Supports multi-task training with configurable sampling weights
- Handles various formats including local `.jsonl` files and predefined tasks
- Calculates token count for training steps calculations
- Configurable sequence length and batch size
- Optional UL2R (Universal Language model with Denoising) processing

Key implementation:
1. The `get_train_data_loader()` function creates data loaders for the specified tasks
2. The `StreamDatasetList` class manages multiple datasets and samples according to weights
3. Data is tokenized and batched before being fed to the model
4. The training loop retrieves batches and distributes them to data-parallel workers

Sources: [training/dist_clm_train.py:7-7](), [training/dist_clm_train.py:427-432](), [training/README.md:32-45]()

## Model Architectures

OpenChatKit's training system supports different model architectures, with specialized modules for each.

```mermaid
flowchart TD
    subgraph "Model Configuration"
        model_name["--model-name"]
        model_type["--model-type"]
        num_layers["--num-layers"]
        embedding_dim["--embedding-dim"]
    end

    subgraph "Model Initialization"
        config["AutoConfig"]
        get_pp_module["get_pp_module()"]
    end

    subgraph "Supported Architectures"
        gptneox["GPTNeoX"]
        llama["Llama"]
    end

    model_name --> config
    model_type --> get_pp_module
    num_layers --> get_pp_module
    embedding_dim --> get_pp_module
    
    config --> get_pp_module
    get_pp_module --> gptneox
    get_pp_module --> llama
```

Key model architecture features:
- Support for GPT-NeoX and Llama model variants
- Automatic configuration loading from Hugging Face model names or local paths
- Model layers are distributed across GPUs in pipeline-parallel mode
- Optional integration of optimizations like FlashAttention when available
- Flexible loading of pre-trained models or continuing from checkpoints

The model architecture is determined by:
1. Loading the configuration from the specified model name
2. Creating the appropriate model type based on the `--model-type` argument
3. Distributing model layers across pipeline stages
4. Initializing the optimizer and learning rate scheduler

Sources: [training/dist_clm_train.py:408-425](), [training/dist_clm_train.py:443-443](), [training/README.md:17-20]()

## Checkpointing and Model Conversion

The training system includes robust checkpoint management to save, load, and optionally upload model checkpoints during training.

```mermaid
flowchart TD
    subgraph "Checkpoint Configuration"
        path["--checkpoint-path"]
        steps["--checkpoint-steps"]
        upload_prefix["--checkpoint-upload-prefix"]
    end

    subgraph "Checkpoint Management"
        save_cp["save_checkpoint()"]
        load_cp["load_checkpoint()"]
        upload_mgr["UploadManager"]
        convert["convert_to_hf_*.py"]
    end

    subgraph "Storage Options"
        local_storage["Local Storage"]
        s3["AWS S3"]
    end

    path --> save_cp
    steps --> |"Periodic checkpoints"| save_cp
    upload_prefix --> upload_mgr
    
    save_cp --> local_storage
    save_cp --> convert
    load_cp --> |"Resume training"| pipe["Pipeline Model"]
    
    upload_mgr --> s3
    save_cp --> upload_mgr
```

Checkpoint features:
- Periodic saving of model checkpoints at specified intervals
- Ability to resume training from saved checkpoints
- Optional uploading of checkpoints to S3-compatible storage
- Conversion of checkpoints to Hugging Face format for broader compatibility
- Synchronized checkpointing in distributed training environments

Key implementation:
1. The `save_checkpoint()` function saves model parameters and training state
2. The `load_checkpoint()` function restores model parameters to resume training
3. The `UploadManager` handles asynchronous uploading of checkpoints to cloud storage
4. Separate conversion scripts transform checkpoints to Hugging Face format for inference

Sources: [training/dist_clm_train.py:16-16](), [training/dist_clm_train.py:446-446](), [training/dist_clm_train.py:176-183](), [training/README.md:36-38]()

## Event Reporting

The training system includes an event reporting mechanism to track training progress and report significant events.

```mermaid
flowchart LR
    subgraph "Event Configuration"
        event_host["--event-host"]
        event_token["--event-auth-token"]
        job_id["--job-id"]
    end

    subgraph "Event Reporter"
        reporter["EventReporter"]
        train_start["TRAINING_START"]
        epoch_complete["EPOCH_COMPLETE"]
    end

    subgraph "Training Progress"
        global_step["pipe.global_step"]
        metrics["Loss/Perplexity"]
    end

    event_host --> reporter
    event_token --> reporter
    job_id --> reporter
    
    global_step --> reporter
    metrics --> reporter
    
    reporter --> train_start
    reporter --> epoch_complete
```

Event reporting features:
- Tracks and reports training start events
- Reports epoch completion events
- Captures model and dataset information (parameter count, token count)
- Optional integration with external event reporting systems
- Used to monitor long-running training jobs

Sources: [training/dist_clm_train.py:18-18](), [training/dist_clm_train.py:80-80](), [training/dist_clm_train.py:122-133](), [training/dist_clm_train.py:163-167]()

## Training Configuration Options

The training system provides a wide range of configuration options to customize the training process.

| Category | Key Parameters | Description |
|----------|----------------|-------------|
| **Model** | `--model-name`, `--model-type`, `--tokenizer-name` | Specifies the model architecture and tokenizer |
| **Distribution** | `--world-size`, `--pipeline-group-size`, `--data-group-size` | Controls distributed training parallelism |
| **Optimization** | `--optimizer`, `--lr`, `--fp16` | Sets optimization algorithm and parameters |
| **Data** | `--task-name`, `--seq-length`, `--batch-size` | Configures training data and batch sizes |
| **Training** | `--total-steps`, `--nepochs`, `--gradient-accumulate-step` | Determines training duration and gradient accumulation |
| **Checkpointing** | `--checkpoint-path`, `--checkpoint-steps` | Controls checkpoint saving frequency and location |
| **Evaluation** | `--evaluation-steps`, `--evaluation-data` | Configures periodic evaluation during training |

Example usage from the configuration files:
- Set model parameters: `--model-name gpt2 --model-type gpt2`
- Configure parallelism: `--pipeline-group-size 4 --data-group-size 2`
- Set training schedule: `--total-steps 10000 --checkpoint-steps 1000 --evaluation-steps 500`
- Specify mixed precision: `--fp16`

Sources: [training/dist_clm_train.py:325-383](), [training/README.md:15-52]()

---

# Page: Distributed Training Pipeline

# Distributed Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [training/dist_clm_train.py](training/dist_clm_train.py)
- [training/pipeline_parallel/dist_gpipe_pipeline_async.py](training/pipeline_parallel/dist_gpipe_pipeline_async.py)

</details>



This document provides a detailed technical explanation of the distributed training pipeline in OpenChatKit. The pipeline enables efficient training of large language models across multiple GPUs and nodes by combining pipeline parallelism and data parallelism techniques. For information about data loading specifically, see [Data Loading and Processing](#2.2).

## Overview

The distributed training pipeline in OpenChatKit is designed to handle the computational challenges of training large language models efficiently. It implements the GPipe approach for pipeline parallelism, combined with standard data parallelism, to maximize hardware utilization and training throughput.

```mermaid
flowchart TD
    subgraph "Distributed Training Pipeline"
        DP["Data Parallelism\n(AllReduce)"]
        PP["Pipeline Parallelism\n(GPipe)"]
        GA["Gradient Accumulation"]
        MB["Micro-batching"]
        
        PP --- MB
        PP --- GA
        DP --- PP
    end
    
    subgraph "Input/Output"
        DL["StreamDatasetList"]
        CP["Checkpointing"]
        
        DL --> PP
        PP --> CP
    end
    
    subgraph "Model Architecture Components"
        NeoX["GPTNeoX Modules"]
        Llama["Llama Modules"]
        
        NeoX --> PP
        Llama --> PP
    end
    
    subgraph "Optimization"
        FP16["Mixed Precision (FP16)"]
        Optim["Optimizers (Adam)"]
        
        FP16 --> PP
        PP --> Optim
    end
```

Sources: [training/dist_clm_train.py:1-476](), [training/pipeline_parallel/dist_gpipe_pipeline_async.py:1-752]()

## Parallelism Strategies

OpenChatKit employs two main parallelism strategies that work together to efficiently distribute model training:

### Pipeline Parallelism (PP)

Pipeline parallelism divides the model's layers into stages, with each stage assigned to a different GPU. This allows training models that are too large to fit on a single GPU.

- **Implementation**: Uses an asynchronous GPipe implementation (`GpipeAsync` class)
- **Stage Types**: Models are divided into first, middle, and last stages
- **Key Optimization**: Overlaps computation and communication to maximize GPU utilization

### Data Parallelism (DP)

Data parallelism replicates the model across multiple devices, with each replica processing different batches of data. Gradients are synchronized across replicas.

- **Implementation**: Standard AllReduce-based data parallelism
- **Combination with PP**: Each pipeline can be replicated across data parallel groups
- **Gradient Synchronization**: Performed before the optimizer step in each iteration

```mermaid
graph TD
    subgraph "Combined Parallelism"
        subgraph "Data Parallel Group 1"
            PP1S1["Stage 1\nGPU 0"] --> PP1S2["Stage 2\nGPU 1"] --> PP1S3["Stage 3\nGPU 2"]
        end
        
        subgraph "Data Parallel Group 2"
            PP2S1["Stage 1\nGPU 3"] --> PP2S2["Stage 2\nGPU 4"] --> PP2S3["Stage 3\nGPU 5"]
        end
        
        AR1["AllReduce\nStage 1"] 
        AR2["AllReduce\nStage 2"]
        AR3["AllReduce\nStage 3"]
        
        PP1S1 <--> AR1 <--> PP2S1
        PP1S2 <--> AR2 <--> PP2S2
        PP1S3 <--> AR3 <--> PP2S3
    end
```

Sources: [training/dist_clm_train.py:84-106](), [training/dist_clm_train.py:397-406]()

## Micro-batching and Pipeline Execution

A key technique in the pipeline is micro-batching, which splits a large batch into smaller chunks to improve pipeline efficiency.

### Micro-batch Processing

1. Each input batch is divided into multiple micro-batches
2. Micro-batches flow through the pipeline stages in sequence
3. This allows different pipeline stages to process different micro-batches simultaneously

```mermaid
sequenceDiagram
    participant S1 as "Stage 1 (GPU 0)"
    participant S2 as "Stage 2 (GPU 1)" 
    participant S3 as "Stage 3 (GPU 2)"
    
    Note over S1, S3: Forward Pass
    
    S1->>S1: Process μBatch 1
    S1->>S2: Send μBatch 1 output
    S1->>S1: Process μBatch 2
    
    S2->>S2: Process μBatch 1
    S1->>S2: Send μBatch 2 output
    S2->>S3: Send μBatch 1 output
    S1->>S1: Process μBatch 3
    
    S3->>S3: Process μBatch 1
    S2->>S2: Process μBatch 2
    S1->>S2: Send μBatch 3 output
    S2->>S3: Send μBatch 2 output
    
    Note over S1, S3: Backward Pass
    
    S3->>S3: Backward μBatch 3
    S3->>S2: Send μBatch 3 gradients
    
    S2->>S2: Backward μBatch 3
    S3->>S3: Backward μBatch 2
    S2->>S1: Send μBatch 3 gradients
    S3->>S2: Send μBatch 2 gradients
    
    S1->>S1: Backward μBatch 3
    S2->>S2: Backward μBatch 2
    S3->>S3: Backward μBatch 1
    S2->>S1: Send μBatch 2 gradients
    S3->>S2: Send μBatch 1 gradients
```

Sources: [training/pipeline_parallel/dist_gpipe_pipeline_async.py:109-111](), [training/pipeline_parallel/dist_gpipe_pipeline_async.py:285-386]()

## Training Loop Implementation

The training loop coordinates all aspects of distributed training, from data loading to gradient updates.

### High-level Flow

```mermaid
flowchart TD
    Init["Initialize (dist_clm_train.py:main)"] --> CreatePipe["Create Pipeline (get_pp_module)"]
    CreatePipe --> DataLoad["Load Data (StreamDatasetList)"]
    DataLoad --> CalcSteps["Calculate Training Steps"]
    CalcSteps --> StartLoop["Enter Training Loop"]
    
    StartLoop --> |"Micro-batch loop"| Forward["Forward Pass (pipe.sgd_iter)"]
    Forward --> Backward["Backward Pass (inside sgd_iter)"]
    Backward --> AccumCheck{"Gradient\nAccumulation\nComplete?"}
    
    AccumCheck -->|"No"| Forward
    AccumCheck -->|"Yes"| DPSync["Synchronize Gradients (DP)\n(dp_optim.allreduce_parameters)"]
    DPSync --> OptStep["Optimizer Step"]
    
    OptStep --> EvalCheck{"Evaluation\nStep?"}
    EvalCheck -->|"Yes"| Evaluate["Run Evaluation\n(test_loop)"]
    EvalCheck -->|"No"| CheckpointCheck
    Evaluate --> CheckpointCheck{"Checkpoint\nStep?"}
    
    CheckpointCheck -->|"Yes"| SaveCP["Save Checkpoint\n(save_checkpoint)"]
    CheckpointCheck -->|"No"| CompleteCheck
    SaveCP --> UploadCP["Upload Checkpoint\n(Optional)"]
    UploadCP --> CompleteCheck{"Training\nComplete?"}
    
    CompleteCheck -->|"No"| Forward
    CompleteCheck -->|"Yes"| End["End Training"]
```

Sources: [training/dist_clm_train.py:76-242](), [training/dist_clm_train.py:325-475]()

### Key Components

1. **Main Training Function** (`train_loop`): Coordinates the entire training process
   - Manages the distribution of data across ranks
   - Handles the pipeline execution flow
   - Coordinates checkpointing and evaluation

2. **Pipeline Iteration** (`sgd_iter`): Performs a single training iteration
   - Executes forward and backward passes with micro-batching
   - Overlaps computation and communication
   - Accumulates gradients over multiple micro-batches

3. **Evaluation Function** (`test_loop`): Runs evaluation on validation data
   - Uses the same pipeline infrastructure but with inference mode
   - Computes metrics like perplexity and loss

Sources: [training/dist_clm_train.py:24-73](), [training/dist_clm_train.py:76-242](), [training/pipeline_parallel/dist_gpipe_pipeline_async.py:591-653]()

## Core Pipeline Module (GpipeAsync)

The `GpipeAsync` class in `dist_gpipe_pipeline_async.py` implements the asynchronous pipeline parallelism algorithm:

### Components

1. **Stream Management**: 
   - Separate CUDA streams for computation and communication
   - Events to synchronize between streams
   - Profiling events for performance analysis

2. **Model Stage Creation**:
   - First stage (`GPTStageFirst`)
   - Middle stages (`GPTStageMiddle`)
   - Last stage (`GPTStageLast`)
   - Single stage for no parallelism (`GPTStageFull`)

3. **Execution Methods**:
   - `forward_stage()`: Manages the forward pass through the pipeline
   - `backward_stage()`: Manages the backward (gradient) pass
   - `optimizer_step()`: Applies gradient updates

Sources: [training/pipeline_parallel/dist_gpipe_pipeline_async.py:67-224](), [training/pipeline_parallel/dist_gpipe_pipeline_async.py:285-386](), [training/pipeline_parallel/dist_gpipe_pipeline_async.py:417-548]()

## Communication Patterns

The distributed training pipeline uses MPI-style communication between pipeline stages and AllReduce for data parallelism.

### Pipeline Communication

- **Forward Pass**: Each stage sends activations to the next stage
- **Backward Pass**: Each stage sends gradients to the previous stage
- **Asynchronous Execution**: Communication operations run on dedicated CUDA streams

### Data Parallel Communication

- **AllReduce**: Synchronizes gradients across data-parallel replicas
- **Timing**: Performed after gradient accumulation but before optimizer steps
- **Optimization**: Can be configured to use different backend implementations

Sources: [training/pipeline_parallel/dist_gpipe_pipeline_async.py:324-326](), [training/pipeline_parallel/dist_gpipe_pipeline_async.py:371-373](), [training/pipeline_parallel/dist_gpipe_pipeline_async.py:450-453](), [training/pipeline_parallel/dist_gpipe_pipeline_async.py:494-496]()

## Optimization Techniques

Several optimization techniques are employed to maximize training efficiency:

### Mixed Precision Training (FP16)

- **Implementation**: Optional FP16 support with dynamic loss scaling
- **Activation Type**: Activations between pipeline stages use FP16 when enabled
- **Gradient Sync**: When using data parallelism, gradients are synchronized in FP16

### Gradient Accumulation

- **Purpose**: Enables effective training with larger batch sizes
- **Implementation**: Multiple forward/backward passes before optimizer step
- **Configuration**: Controlled via `gradient_accumulate_step` parameter

### Checkpointing and Recovery

The pipeline includes robust checkpointing functionality:

- Regular checkpoints at configurable intervals
- Optional S3 upload for persistent storage
- Support for checkpointing with both PP and DP

Sources: [training/dist_clm_train.py:84-91](), [training/pipeline_parallel/dist_gpipe_pipeline_async.py:66-90](), [training/pipeline_parallel/dist_gpipe_pipeline_async.py:595-613](), [training/dist_clm_train.py:173-183]()

## Integration with Data and Model Components

The distributed training pipeline integrates with other components of the OpenChatKit system:

1. **Data Loading**: Uses `StreamDatasetList` for efficient data loading and processing
2. **Model Architectures**: Supports multiple model architectures (GPTNeoX, Llama)
3. **Tokenization**: Integrates with the tokenizer for input processing
4. **Event Reporting**: Reports progress and metrics during training

Sources: [training/dist_clm_train.py:7](), [training/dist_clm_train.py:427-432](), [training/dist_clm_train.py:80-120]()

## Performance Considerations

The distributed training pipeline includes various features for performance optimization:

1. **Profiling**: Optional detailed profiling of each component of the pipeline
2. **Memory Optimization**: Careful memory management to avoid OOM errors
3. **Communication Optimization**: Overlap of computation and communication
4. **Batch Size Calculation**: Automatic batch size calculation based on available resources

Sources: [training/pipeline_parallel/dist_gpipe_pipeline_async.py:118-159](), [training/pipeline_parallel/dist_gpipe_pipeline_async.py:582-590](), [training/dist_clm_train.py:262-323]()

## Command-line Interface

The distributed training pipeline is primarily controlled through command-line arguments that define:

1. Model architecture and configuration
2. Parallelism strategy (PP size, DP size)
3. Training hyperparameters (learning rate, batch size, etc.)
4. Checkpointing behavior
5. Input and output paths

These arguments are processed in the `main()` function of `dist_clm_train.py` and used to configure the entire pipeline.

Sources: [training/dist_clm_train.py:325-382]()

---

# Page: Data Loading and Processing

# Data Loading and Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/prepare_data.py](data/prepare_data.py)
- [training/tasks/data_loaders/data_utils.py](training/tasks/data_loaders/data_utils.py)
- [training/utils/event_report.py](training/utils/event_report.py)

</details>



This page documents the data loading and processing components in OpenChatKit, focusing on how data is acquired, loaded, preprocessed, and fed into the training pipeline. For information about the distributed training pipeline itself, see [Distributed Training Pipeline](#2.1), and for details on checkpointing, see [Checkpointing and Model Conversion](#2.4).

## Overview

The OpenChatKit data loading system is designed to handle multiple datasets simultaneously, with support for weighted sampling, streaming to reduce memory footprint, and optional denoising techniques. The system follows a pipeline from data acquisition to delivery to the training process.

```mermaid
flowchart LR
    subgraph "Data Sources"
        Local["Local Files"]
        GitHub["GitHub Repositories"]
        HF["Hugging Face Datasets"]
        S3["S3 Storage"]
        URLs["HTTP URLs"]
    end
    
    subgraph "Data Preparation"
        PrepareData["prepare_data.py"]
    end
    
    subgraph "Data Loading"
        StreamDataset["StreamDataset"]
        StreamDatasetList["StreamDatasetList"]
        Sampling["Task sampling\nwith weights"]
        Loader["DataLoader"]
    end
    
    subgraph "Data Processing"
        UL2R["UL2R Processor\n(Optional denoising)"]
        Tokenizer["Tokenization"]
    end
    
    Training["Training System"]
    
    Local & GitHub & HF & S3 & URLs --> PrepareData
    PrepareData --> StreamDataset
    StreamDataset --> StreamDatasetList
    StreamDatasetList --> Sampling
    Sampling --> Tokenizer
    Sampling -.-> |"Optional"| UL2R
    UL2R --> Tokenizer
    Tokenizer --> Loader
    Loader --> Training
```

Sources: [data/prepare_data.py:218-252](), [training/tasks/data_loaders/data_utils.py:175-217](), [training/tasks/data_loaders/data_utils.py:220-267]()

## Data Acquisition and Preparation

Data can be acquired from various sources including local files, GitHub repositories, Hugging Face datasets, S3-compatible storage, and HTTP URLs. The `prepare_data.py` script handles downloading and preparing datasets from these different sources.

### Data Sources

The system supports the following data sources:

| Source Type | Format | Description |
|-------------|--------|-------------|
| Local files | `.jsonl` | Local JSON Lines files containing text data |
| GitHub repos | Git repository | Repositories containing datasets |
| Hugging Face | HF dataset | Datasets from the Hugging Face Hub |
| S3 storage | Files in S3 | Data stored in S3-compatible storage |
| HTTP URLs | Downloadable files | Files accessible via HTTP/HTTPS |

### Data Preparation Process

The `prepare_data` function handles different data sources through the following steps:

```mermaid
flowchart TD
    Start["prepare_data()"] --> CheckDest["Check destination directory"]
    CheckDest --> SourceType{"Source type?"}
    
    SourceType --> |"Local file"| CopyFile["Copy file to destination"]
    SourceType --> |"GitHub/HuggingFace"| CloneRepo["Clone git repository"]
    SourceType --> |"S3 URL"| DownloadS3["Download from S3"]
    SourceType --> |"HTTP URL"| DownloadHTTP["Download via HTTP"]
    
    CopyFile & CloneRepo & DownloadS3 & DownloadHTTP --> Extract["Extract gzipped files\nif present"]
    Extract --> End["End"]
```

Sources: [data/prepare_data.py:218-252]()

## Data Loading with StreamDataset

The `StreamDataset` class is a PyTorch `IterableDataset` implementation that enables efficient streaming of large datasets without loading them entirely into memory.

### StreamDataset Architecture

```mermaid
classDiagram
    class IterableDataset {
        <<PyTorch>>
        __iter__()
    }
    
    class StreamDataset {
        +data
        +tokenizer
        +seq_length
        +doc_separator
        +cycling
        +buffer_tokens
        +it
        +iter_count
        +state_dict()
        +load_state_dict()
        +get_sequence()
        +get_stream()
        +__iter__()
    }
    
    IterableDataset <|-- StreamDataset
```

Sources: [training/tasks/data_loaders/data_utils.py:175-217]()

### StreamDataset Data Flow

The `StreamDataset` processes data through a buffer mechanism:

```mermaid
flowchart LR
    subgraph "StreamDataset"
        GetSequence["get_sequence()"]
        Buffer["buffer_tokens"]
        GetStream["get_stream()"]
    end
    
    Data["Raw Data"] --> GetSequence
    GetSequence --> |"Add tokens"| Buffer
    Buffer --> |"Extract seq_length tokens"| Yield["Yield input_ids"]
    Buffer --> |"Update remaining tokens"| Buffer
    Yield --> GetStream
    GetStream --> |"Optional cycling"| Iterator["__iter__()"]
```

Sources: [training/tasks/data_loaders/data_utils.py:193-217]()

Key features of `StreamDataset`:
- Streams data to reduce memory usage
- Handles document separation
- Supports optional cycling for continuous data provision
- Tokenizes text on-the-fly
- Yields fixed-length sequences for training

## Multi-Dataset Management with StreamDatasetList

The `StreamDatasetList` class extends the functionality of `StreamDataset` to handle multiple datasets simultaneously with weighted sampling.

### StreamDatasetList Architecture

```mermaid
classDiagram
    class IterableDataset {
        <<PyTorch>>
        __iter__()
    }
    
    class StreamDatasetList {
        +task_names
        +datasets
        +sample_probs
        +tokenizer
        +seq_length
        +print_sample_every_n
        +post_processor
        +token_count
        +it
        +state_dict()
        +load_state_dict()
        +get_sequence()
        +get_stream()
        +__iter__()
        +tokenize_function()
        +get_dataset_token_count()
        +get_dataset_example_count()
    }
    
    IterableDataset <|-- StreamDatasetList
```

Sources: [training/tasks/data_loaders/data_utils.py:220-326]()

### Task Sampling Mechanism

The key feature of `StreamDatasetList` is its ability to sample from multiple datasets according to specified probabilities:

```mermaid
flowchart TD
    Start["get_sequence()"] --> CreateIterators["Create iterators from datasets"]
    CreateIterators --> CalcProbs["Calculate probability thresholds"]
    CalcProbs --> Loop["Infinite loop"]
    
    Loop --> Random["Generate random probability"]
    Random --> TaskSelect{"Select task based on probability"}
    
    TaskSelect --> |"Task 1"| GetTask1["Get next item from Task 1"]
    TaskSelect --> |"Task 2"| GetTask2["Get next item from Task 2"]
    TaskSelect --> |"Task N"| GetTaskN["Get next item from Task N"]
    
    GetTask1 & GetTask2 & GetTaskN --> Process["Optional post-processing"]
    Process --> Yield["Yield inputs"]
    Yield --> Debug{"Show sample data?"}
    Debug --> |"Yes (every N samples)"| Print["Print sample"]
    Debug --> |"No"| Loop
    Print --> Loop
```

Sources: [training/tasks/data_loaders/data_utils.py:240-267]()

## Data Processing with UL2R

OpenChatKit includes support for UL2R (Unified Language Representation with Renoising), an optional data denoising technique that can be applied during data loading.

### UL2R Processor Architecture

```mermaid
classDiagram
    class UL2RProcessor {
        +tokenizer
        +seq_length
        +s2s_prefix
        +nlg_prefix
        +nlu_prefix
        +extra_ids
        +preprocess_tokens_s2s()
        +preprocess_tokens_nlg()
        +preprocess_tokens_nlu()
        +preprocess_ul2r()
        +preprocess_random()
        +__call__()
    }
```

Sources: [training/tasks/data_loaders/data_utils.py:42-172]()

### UL2R Processing Modes

The UL2R processor supports three different denoising modes that are selected randomly:

1. **S2S (Sequence to Sequence)**: Used with 50% probability
   - Adds the `[S2S]` prefix to tokens
   - Random split between prefix and continuation

2. **NLG (Natural Language Generation)**: Used with 25% probability
   - Adds the `[NLG]` prefix
   - Masks a random span with special tokens

3. **NLU (Natural Language Understanding)**: Used with 25% probability
   - Adds the `[NLU]` prefix 
   - Randomly corrupts 15% of text chunks

```mermaid
flowchart TD
    Call["__call__()"] --> IsEnabled{"UL2R_DENOISE_ENABLED?"}
    
    IsEnabled --> |"Yes"| UL2R["preprocess_ul2r()"]
    IsEnabled --> |"No"| Random["preprocess_random()"]
    
    UL2R --> ProbSelect{"Random probability"}
    ProbSelect --> |"p > 0.5"| S2S["preprocess_tokens_s2s()"]
    ProbSelect --> |"p > 0.25"| NLG["preprocess_tokens_nlg()"]
    ProbSelect --> |"else"| NLU["preprocess_tokens_nlu()"]
    
    S2S & NLG & NLU --> Return["Return processed inputs"]
    Random --> Return
```

Sources: [training/tasks/data_loaders/data_utils.py:136-172]()

## Integration with Training System

The data loading and processing components are integrated with the training system through dedicated data loader functions.

```mermaid
flowchart LR
    subgraph "Data Loader Functions"
        GetTrainLoader["get_train_data_loader()"]
        GetEvalLoader["get_eval_data_loader()"]
        GetUL2RLoader["get_ul2r_train_data_loader()"]
    end
    
    subgraph "Data Components"
        StreamDatasetInst["StreamDataset instances"]
        StreamDatasetListInst["StreamDatasetList instance"]
        UL2RProcessorInst["UL2RProcessor instance"]
    end
    
    subgraph "PyTorch Integration"
        DataLoader["torch.utils.data.DataLoader"]
    end
    
    Args["Training arguments"] --> GetTrainLoader & GetEvalLoader & GetUL2RLoader
    Tokenizer["Tokenizer"] --> GetTrainLoader & GetEvalLoader & GetUL2RLoader
    
    GetTrainLoader --> |"Creates multiple"| StreamDatasetInst
    StreamDatasetInst --> StreamDatasetListInst
    StreamDatasetListInst --> DataLoader
    
    GetUL2RLoader --> |"Creates multiple"| StreamDatasetInst
    StreamDatasetInst --> |"Used with"| UL2RProcessorInst
    UL2RProcessorInst --> StreamDatasetListInst
    
    GetEvalLoader --> |"Creates single"| StreamDatasetInst
    StreamDatasetInst --> |"Directly used"| DataLoader
    
    DataLoader --> Training["Training System"]
```

Sources: [training/tasks/data_loaders/data_utils.py:352-472]()

### Data Loader Configuration

The data loader functions support various configuration options:

| Function | Purpose | Key Features |
|----------|---------|--------------|
| `get_train_data_loader` | Creates data loader for training | - Supports multiple datasets with weighted sampling<br>- Parses task list with weights<br>- Configures batch size and parallelism |
| `get_eval_data_loader` | Creates data loader for evaluation | - Non-cycling dataset for evaluation<br>- Fixed batch size |
| `get_ul2r_train_data_loader` | Creates data loader with UL2R processing | - Includes UL2R processor<br>- Otherwise similar to standard training loader |

Sources: [training/tasks/data_loaders/data_utils.py:352-472]()

### Integration with Event Reporting

The data loading system can be integrated with the event reporting system to track dataset statistics and progress:

```mermaid
flowchart LR
    subgraph "Data Loading"
        GetTokenCount["get_dataset_token_count()"]
        GetExampleCount["get_dataset_example_count()"]
    end
    
    subgraph "Event Reporting"
        Reporter["EventReporter"]
        Report["report()"]
    end
    
    GetTokenCount --> Report
    GetExampleCount --> Report
    Report --> Events["Training Events"]
```

Sources: [training/tasks/data_loaders/data_utils.py:284-326](), [training/utils/event_report.py:28-187]()

## Conclusion

The data loading and processing system in OpenChatKit provides a flexible and efficient way to handle multiple datasets, with support for streaming, weighted sampling, and optional denoising techniques. The system is designed to integrate seamlessly with the training pipeline while minimizing memory usage through streaming data loading.

---

# Page: Model Architectures

# Model Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/OIG-chip2/prepare.sh](data/OIG-chip2/prepare.sh)
- [training/finetune_RedPajama-INCITE-Chat-3B-v1.sh](training/finetune_RedPajama-INCITE-Chat-3B-v1.sh)
- [training/modules/dist_gpt_pp_module.py](training/modules/dist_gpt_pp_module.py)
- [training/modules/hf_gptneox_modules.py](training/modules/hf_gptneox_modules.py)
- [training/modules/llama_modules.py](training/modules/llama_modules.py)

</details>



This page details the different model architectures supported in OpenChatKit and how they are implemented. We focus on explaining the key components of each architecture, their structure, and the optimizations available. For information about training these models, see [Distributed Training Pipeline](#2.1).

## Supported Model Architectures

OpenChatKit supports several model architectures for training and inference:

```mermaid
flowchart LR
    subgraph "Model Architectures"
        gptneox["GPT-NeoX"]
        llama["Llama"]
        gpt2["GPT2"]
        gptj["GPTJ"]
    end
    
    subgraph "Factory Pattern"
        factory["GPTStageBase\ndist_gpt_pp_module.py"]
    end
    
    factory --> gptneox
    factory --> llama
    factory --> gpt2
    factory --> gptj
    
    gptneox --> neox_modules["hf_gptneox_modules.py\nGPTEmbeddings\nGPTBlock\nGPTLMHead"]
    llama --> llama_modules["llama_modules.py\nGPTEmbeddings\nGPTBlock\nGPTLMHead"]
    
    subgraph "Example Models"
        red_pajama["RedPajama-INCITE-Chat-3B"]
        pythia["Pythia-Chat-Base-7B"]
        llama2["Llama-2-7B-32K"]
    end
    
    gptneox --> red_pajama
    gptneox --> pythia
    llama --> llama2
```

Sources: [training/modules/dist_gpt_pp_module.py:27-39](), [training/finetune_RedPajama-INCITE-Chat-3B-v1.sh:21-22]()

## Common Architecture Components

All model architectures in OpenChatKit share similar high-level components, though implementations may differ:

| Component | Purpose | Common Variations |
|-----------|---------|-------------------|
| Embeddings | Convert token IDs to vector representations | Standard embedding layer |
| Attention Mechanism | Process token relationships | Standard, Flash Attention, Rotary embeddings |
| Feed-forward Network | Apply non-linear transformations | Different activation functions and sizes |
| Normalization | Stabilize activations | LayerNorm (GPT-NeoX), RMSNorm (Llama) |
| LM Head | Project to vocabulary logits | Linear projection |

## Architecture Selection

Models are dynamically selected through a factory pattern in the `dist_gpt_pp_module.py` file:

```mermaid
flowchart TD
    start["args.model_type"] --> choice{"Model Type"}
    choice -->|"gptneox"| neox["from .hf_gptneox_modules import\nGPTEmbeddings, GPTBlock, GPTLMHead"]
    choice -->|"llama"| llama["from .llama_modules import\nGPTEmbeddings, GPTBlock, GPTLMHead"]
    choice -->|"gpt2"| gpt2["from .hf_gpt2_modules import\nGPTEmbeddings, GPTBlock, GPTLMHead"]
    choice -->|"gptj"| gptj["from .hf_gptj_modules import\nGPTEmbeddings, GPTBlock, GPTLMHead"]
    
    neox & llama & gpt2 & gptj --> stage["Create appropriate model stage\n(Full, First, Middle, or Last)"]
```

Sources: [training/modules/dist_gpt_pp_module.py:27-39]()

## GPT-NeoX Architecture

The GPT-NeoX architecture is one of the main architectures used in OpenChatKit, powering models like RedPajama-INCITE-Chat-3B.

### Core Components

```mermaid
flowchart TD
    subgraph "GPT-NeoX Architecture"
        direction TB
        input["Input Token IDs"] --> embed["GPTEmbeddings"]
        embed --> blocks["N × GPTBlock Layers"]
        blocks --> lmhead["GPTLMHead"]
        lmhead --> output["Output Logits"]
        
        subgraph "GPTBlock Components"
            direction TB
            ln1["Input LayerNorm"] --> attn["GPTNeoXAttention"]
            attn --> residual1["Residual Connection"]
            residual1 --> ln2["Post Attention LayerNorm"]
            ln2 --> mlp["GPTNeoXMLP"]
            mlp --> residual2["Residual Connection"]
        end
    end
```

Sources: [training/modules/hf_gptneox_modules.py:98-278](), [training/modules/hf_gptneox_modules.py:316-420]()

### GPT-NeoX Attention Mechanism

The attention mechanism in GPT-NeoX includes rotary position embeddings (RoPE) and supports various optimizations:

```mermaid
flowchart TD
    subgraph "GPTNeoXAttention"
        direction TB
        input["Hidden States"] --> qkv["Query-Key-Value Projection"]
        qkv --> split["Split into Q, K, V"]
        split --> rope["Apply Rotary Position Embeddings"]
        
        rope --> attn_choice{"Available Optimizations"}
        
        attn_choice -->|"FlashAttention V2"| flash2["flash_attn_v2_qkvpacked_func"]
        attn_choice -->|"FlashAttention V1"| flash1["FlashAttention"]
        attn_choice -->|"Standard"| std["_attn() with Causal Mask"]
        
        flash2 & flash1 & std --> merge["Project & Merge Attention Outputs"]
        merge --> output["Output"]
    end
```

Sources: [training/modules/hf_gptneox_modules.py:98-225]()

### Key Implementation Details

1. **Rotary Position Embeddings**: GPT-NeoX uses rotary embeddings to encode positional information.
2. **FlashAttention Support**: The implementation supports FlashAttention V1 and V2 for faster and more memory-efficient attention.
3. **Activation Checkpointing**: The `GPTBlock` supports gradient checkpointing to reduce memory usage during training.
4. **Parallel Residual Connection**: Optionally supports parallel residual connections depending on the configuration.

Sources: [training/modules/hf_gptneox_modules.py:316-350]()

## Llama Architecture

The Llama architecture is used for models like Llama-2-7B-32K in OpenChatKit.

### Core Components

```mermaid
flowchart TD
    subgraph "Llama Architecture"
        direction TB
        input["Input Token IDs"] --> embed["GPTEmbeddings"]
        embed --> blocks["N × GPTBlock / LlamaDecoderLayer"]
        blocks --> norm["RMSNorm"]
        norm --> lmhead["LM Head"]
        lmhead --> output["Output Logits"]
        
        subgraph "LlamaDecoderLayer Components"
            direction TB
            rms1["RMSNorm"] --> attn["LlamaAttention"]
            attn --> res1["Residual Connection"]
            res1 --> rms2["RMSNorm"]
            rms2 --> mlp["LlamaMLP"]
            mlp --> res2["Residual Connection"]
        end
    end
```

Sources: [training/modules/llama_modules.py:559-629](), [training/modules/llama_modules.py:676-750]()

### Llama Attention Mechanism

Llama uses a modified attention mechanism with rotary position embeddings and specific optimizations:

```mermaid
flowchart TD
    subgraph "LlamaAttention"
        direction TB
        input["Hidden States"] --> projections["Separate Q, K, V Projections"]
        projections --> stack["Stack into QKV"]
        stack --> rot["Apply Rotary Embeddings\n(RotaryEmbedding)"]
        
        rot --> attn_choice{"Available Optimizations"}
        
        attn_choice -->|"FlashAttention V2"| flash2["FlashAttentionV2"]
        attn_choice -->|"XFormers"| xformers["xops.memory_efficient_attention"]
        attn_choice -->|"Error"| err["Exception: Flash Attention not found"]
        
        flash2 & xformers --> proj["Output Projection"]
        proj --> output["Output"]
    end
```

Sources: [training/modules/llama_modules.py:438-556]()

### Key Implementation Details

1. **RMSNorm**: Unlike GPT-NeoX which uses LayerNorm, Llama uses RMSNorm for normalization.
2. **SwiGLU Activation**: The Llama MLP uses the SwiGLU activation function, with gate and up projections.
3. **Rotary Embeddings**: Specialized RotaryEmbedding implementation with support for XPos scaling.
4. **Optimization Requirements**: Requires either FlashAttention V2 or XFormers to run efficiently.
5. **Activation Checkpointing**: Supports gradient checkpointing for memory-efficient training.

Sources: [training/modules/llama_modules.py:404-418](), [training/modules/llama_modules.py:421-435]()

## Pipeline Parallelism for Model Distribution

OpenChatKit supports pipeline parallelism to distribute models across multiple GPUs. The implementation divides models into stages:

```mermaid
flowchart LR
    subgraph "Pipeline Parallelism Classes"
        base["GPTStageBase\n(Base class)"]
        
        base --> full["GPTStageFull\n(Entire model on one device)"]
        base --> first["GPTStageFirst\n(Embeddings + Initial Layers)"]
        base --> middle["GPTStageMiddle\n(Intermediate Layers)"]
        base --> last["GPTStageLast\n(Final Layers + LM Head)"]
    end
    
    subgraph "Data Flow"
        gpu1["GPU 1\nFirst Stage"] -->|"Forward Pass"| gpu2["GPU 2\nMiddle Stage"]
        gpu2 -->|"Forward Pass"| gpu3["GPU 3\nLast Stage"]
        
        gpu3 -->|"Backward Pass"| gpu2
        gpu2 -->|"Backward Pass"| gpu1
    end
```

Sources: [training/modules/dist_gpt_pp_module.py:8-177]()

## Optimization Techniques

Both architectures implement various optimization techniques to improve training and inference efficiency:

| Optimization | GPT-NeoX | Llama | Purpose |
|--------------|----------|-------|---------|
| FlashAttention V1 | ✅ | ✅ | Faster, memory-efficient attention |
| FlashAttention V2 | ✅ | ✅ | Improved version of FlashAttention |
| XFormers | ❌ | ✅ | Memory-efficient attention |
| Gradient Checkpointing | ✅ | ✅ | Reduced memory usage during training |
| Pipeline Parallelism | ✅ | ✅ | Distribute model across multiple GPUs |
| Data Parallelism | ✅ | ✅ | Process multiple batches in parallel |

Sources: [training/modules/hf_gptneox_modules.py:19-30](), [training/modules/llama_modules.py:231-293]()

## Practical Use in OpenChatKit

In practice, these architectures are invoked through configuration options in training scripts. For example, RedPajama-3B is trained using the GPT-NeoX architecture:

```
--model-name ${BASE_MODEL} \
--tokenizer-name ${BASE_MODEL} \
--project-name together \
--model-type gptneox \
```

Sources: [training/finetune_RedPajama-INCITE-Chat-3B-v1.sh:18-22]()

The model architectures provide the foundation for all training and inference capabilities in OpenChatKit, enabling the system to support a variety of state-of-the-art language models.

---

# Page: Checkpointing and Model Conversion

# Checkpointing and Model Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pretrained/Llama-2-7B-32K-beta/prepare.py](pretrained/Llama-2-7B-32K-beta/prepare.py)
- [tools/convert_to_hf_gptneox.py](tools/convert_to_hf_gptneox.py)
- [tools/convert_to_hf_llama.py](tools/convert_to_hf_llama.py)
- [training/utils/dist_checkpoint_utils.py](training/utils/dist_checkpoint_utils.py)
- [training/utils/upload_manager.py](training/utils/upload_manager.py)

</details>



This document describes the checkpointing and model conversion systems in OpenChatKit. It covers how model checkpoints are saved during training, how they can be loaded to resume training, and how they can be converted to formats like Hugging Face for broader compatibility and inference. For information about training processes that use these checkpoints, see [Training System](#2).

## Overview

The checkpointing and model conversion system in OpenChatKit serves two primary purposes:

1. **Save and restore model state** during distributed training to enable recovery from failures and to resume training
2. **Convert trained models** from OpenChatKit's distributed format to standard formats like Hugging Face for easier usage and sharing

```mermaid
flowchart TD
    subgraph "Training Flow"
        direction LR
        Train["Training Process"]
        Save["save_checkpoint()"]
        Load["load_checkpoint()"]
    end

    subgraph "Conversion Flow"
        ConvertGPTNeoX["convert_to_hf_gptneox"]
        ConvertLlama["convert_to_hf_llama"]
        HFModel["Hugging Face Model"]
    end

    subgraph "Upload Management"
        Upload["UploadManager"]
        S3["S3 Storage"]
    end

    Train --> Save
    Save --> |"Checkpoint Directory"| CheckpointDir["Checkpoint Files"]
    CheckpointDir --> Load --> Train
    
    CheckpointDir --> ConvertGPTNeoX & ConvertLlama
    ConvertGPTNeoX & ConvertLlama --> HFModel
    
    CheckpointDir --> Upload --> S3
```

Sources: 
- [training/utils/dist_checkpoint_utils.py:64-104]()
- [training/utils/dist_checkpoint_utils.py:11-61]()
- [tools/convert_to_hf_gptneox.py:33-86]()
- [tools/convert_to_hf_llama.py:34-107]()
- [training/utils/upload_manager.py:11-182]()

## Distributed Checkpoint Management

OpenChatKit uses a distributed training system with pipeline parallelism across multiple GPUs. The checkpointing system saves model state across all pipeline stages.

```mermaid
flowchart LR
    subgraph "Pipeline Stage 0"
        Model0["Model Part 0"]
        Optimizer0["Optimizer State 0"]
        Scheduler0["Scheduler State 0"]
    end

    subgraph "Pipeline Stage 1"
        Model1["Model Part 1"]
        Optimizer1["Optimizer State 1"]
        Scheduler1["Scheduler State 1"]
    end

    subgraph "Pipeline Stage N"
        ModelN["Model Part N"]
        OptimizerN["Optimizer State N"]
        SchedulerN["Scheduler State N"]
    end

    subgraph "Checkpoint Directory Structure"
        direction TB
        LatestFile["latest file\n(contains step number)"]
        MetaFile["meta.json\n(training metadata)"]
        
        subgraph "Stage 0 Files"
            ModelFile0["prank_0_checkpoint.pt"]
            OptFile0["prank_0_optimizer.pt"]
            SchFile0["prank_0_scheduler.pt"]
        end
        
        subgraph "Stage 1 Files"
            ModelFile1["prank_1_checkpoint.pt"]
            OptFile1["prank_1_optimizer.pt"]
            SchFile1["prank_1_scheduler.pt"]
        end
        
        subgraph "Stage N Files"
            ModelFileN["prank_N_checkpoint.pt"]
            OptFileN["prank_N_optimizer.pt"]
            SchFileN["prank_N_scheduler.pt"]
        end
    end

    Model0 --> ModelFile0
    Optimizer0 --> OptFile0
    Scheduler0 --> SchFile0
    
    Model1 --> ModelFile1
    Optimizer1 --> OptFile1
    Scheduler1 --> SchFile1
    
    ModelN --> ModelFileN
    OptimizerN --> OptFileN
    SchedulerN --> SchFileN
```

Sources:
- [training/utils/dist_checkpoint_utils.py:64-104]()
- [training/utils/dist_checkpoint_utils.py:11-61]()

### Saving Checkpoints

The checkpoint saving process is managed by the `save_checkpoint` function in `dist_checkpoint_utils.py`. When a checkpoint is saved:

1. A directory is created for the checkpoint step (`checkpoint_{step}`)
2. Each pipeline stage saves its model parameters, optimizer state, and scheduler state to separate files
3. A metadata file (`meta.json`) is created with the current step
4. The `latest` file is updated to point to the current step

```python
# Example checkpoint directory structure
checkpoint_path/
├── latest                    # Contains the latest step number
└── checkpoint_1000/
    ├── meta.json             # Contains metadata about the checkpoint
    ├── prank_0_checkpoint.pt # Model parameters for pipeline rank 0
    ├── prank_0_optimizer.pt  # Optimizer state for pipeline rank 0
    ├── prank_0_scheduler.pt  # Scheduler state for pipeline rank 0
    ├── prank_1_checkpoint.pt # Model parameters for pipeline rank 1
    └── ...
```

Sources:
- [training/utils/dist_checkpoint_utils.py:64-104]()

### Loading Checkpoints

Checkpoints are loaded using the `load_checkpoint` function in `dist_checkpoint_utils.py`. The process:

1. Reads the `latest` file to determine the most recent checkpoint
2. Loads the metadata from `meta.json`
3. Updates the global step to resume from the correct point
4. Each pipeline stage loads its model parameters, optimizer state, and scheduler state

Sources:
- [training/utils/dist_checkpoint_utils.py:11-61]()

### Dataset State Checkpointing

For continuous training with streaming datasets, OpenChatKit also provides functions to save and restore dataset state:

- `save_stream_dataloader_state_dict`: Saves the dataset state along with the model checkpoint
- `load_stream_dataloader_state_dict`: Restores the dataset state to continue from the same point in the data

Sources:
- [training/utils/dist_checkpoint_utils.py:107-137]()

## Model Conversion

Once a model is trained and checkpointed, it can be converted to standard formats like Hugging Face for easier use in inference pipelines or sharing.

```mermaid
flowchart LR
    subgraph "Distributed Checkpoint"
        Checkpoint0["prank_0_checkpoint.pt"]
        Checkpoint1["prank_1_checkpoint.pt"]
        CheckpointN["prank_N_checkpoint.pt"]
    end

    subgraph "Conversion Process"
        direction TB
        EmptyModel["Create Empty Model"]
        
        subgraph "Process Pipeline Stages"
            LoadStage0["Load Stage 0 Weights"]
            LoadStage1["Load Stage 1 Weights"]
            LoadStageN["Load Stage N Weights"]
        end
        
        AssembleModel["Assemble Complete Model"]
    end

    subgraph "HuggingFace Format"
        ModelBin["pytorch_model.bin"]
        ConfigJson["config.json"]
        TokenizerFiles["tokenizer files"]
    end

    Checkpoint0 --> LoadStage0
    Checkpoint1 --> LoadStage1
    CheckpointN --> LoadStageN
    
    EmptyModel --> LoadStage0
    LoadStage0 --> LoadStage1
    LoadStage1 --> "..."
    "..." --> LoadStageN
    LoadStageN --> AssembleModel
    
    AssembleModel --> ModelBin
    AssembleModel --> ConfigJson
    AssembleModel --> TokenizerFiles
```

Sources:
- [tools/convert_to_hf_gptneox.py:33-86]()
- [tools/convert_to_hf_llama.py:34-107]()

### GPTNeoX Conversion

The conversion for GPTNeoX models is handled by `convert_to_hf_gptneox.py`. The key steps are:

1. Create an empty GPTNeoX model with the target configuration
2. Load weights from each pipeline stage checkpoint file 
3. Assemble these weights into the correct positions in the full model
4. Save the model in Hugging Face format with its configuration and tokenizer

Sources:
- [tools/convert_to_hf_gptneox.py:14-31]()
- [tools/convert_to_hf_gptneox.py:33-86]()
- [tools/convert_to_hf_gptneox.py:111-131]()

### Llama Conversion

Similarly, Llama model conversion is handled by `convert_to_hf_llama.py` with a similar approach:

1. Create an empty Llama model with the target configuration
2. Load weights from each pipeline stage checkpoint file
3. Assemble these weights into the correct positions in the full model
4. Save the model in Hugging Face format with its configuration and tokenizer

Sources:
- [tools/convert_to_hf_llama.py:15-32]()
- [tools/convert_to_hf_llama.py:34-107]()
- [tools/convert_to_hf_llama.py:134-155]()

## Checkpoint Upload Management

OpenChatKit includes an `UploadManager` for transferring checkpoints to cloud storage (like AWS S3).

```mermaid
flowchart TD
    subgraph "Checkpoint Creation"
        SaveCP["save_checkpoint()"]
        CheckpointDir["Checkpoint Directory"]
    end

    subgraph "Upload Process"
        UploadMgr["UploadManager"]
        subgraph "Processing Steps"
            direction TB
            WaitFor["Wait for all files\nto be written"]
            Compress["Compress with tar+zstd"]
            Upload["Upload to S3"]
            Report["Report event completion"]
        end
    end

    subgraph "AWS Resources"
        S3Bucket["S3 Bucket"]
        EventSystem["Event Reporting System"]
    end

    SaveCP --> CheckpointDir
    CheckpointDir --> UploadMgr
    
    UploadMgr --> WaitFor
    WaitFor --> Compress
    Compress --> Upload
    Upload --> Report
    
    Upload --> S3Bucket
    Report --> EventSystem
```

Sources:
- [training/utils/upload_manager.py:11-182]()

### Key Upload Process Features

The `UploadManager` provides several important features:

1. **Waiting for checkpoint completion**: Ensures all pipeline stage files are written before proceeding
2. **Compression**: Uses tar and zstd to reduce checkpoint size before transfer
3. **Upload with retries**: Handles S3 upload with automatic retries on failure
4. **Event reporting**: Reports completion and failures to an event tracking system
5. **Asynchronous operation**: Uploads happen in background threads to avoid blocking training

| Configuration | Description |
|---------------|-------------|
| `aws_endpoint_url` | S3-compatible endpoint URL |
| `aws_access_key_id` | AWS access credentials |
| `aws_secret_access_key` | AWS secret credentials |
| `aws_session_token` | Optional AWS session token |
| `aws_region` | AWS region for uploads |
| `n_stages` | Number of pipeline stages to wait for |
| `max_wait_sec` | Maximum time to wait for all files |
| `dry_run` | Test mode without actual uploads |

Sources:
- [training/utils/upload_manager.py:11-44]()
- [training/utils/upload_manager.py:43-182]()

## Usage Examples

### Saving a Checkpoint During Training

Checkpoints are typically saved at regular intervals during training:

```python
# Inside training loop
if global_step % save_interval == 0:
    checkpoint_path = save_checkpoint(pipe, args)
    
    # Optionally upload the checkpoint
    if args.upload_checkpoint:
        upload_manager.add_task(directory=checkpoint_path, 
                                checkpoint_upload_prefix=args.checkpoint_upload_prefix,
                                step=global_step)
```

### Converting a Checkpoint for Inference

After training, convert the checkpoint to Hugging Face format:

```bash
# For GPTNeoX models
python tools/convert_to_hf_gptneox.py \
    --config-name EleutherAI/gpt-neox-20b \
    --ckpt-path /path/to/checkpoint_dir \
    --save-path /path/to/output_dir \
    --n-stages 8 \
    --n-layer-per-stage 6

# For Llama models
python tools/convert_to_hf_llama.py \
    --config-name togethercomputer/Llama-2-7B-32K-beta \
    --ckpt-path /path/to/checkpoint_dir \
    --save-path /path/to/output_dir \
    --n-stages 8 \
    --n-layer-per-stage 4
```

## Common Issues and Troubleshooting

- **Missing checkpoint files**: Ensure all pipeline stages completed saving their state
- **Conversion errors**: Check that the model architecture and configuration match
- **Upload failures**: Verify AWS credentials and connectivity to S3 endpoint
- **Memory issues during conversion**: Consider using the `--fp16` flag to reduce memory usage

Sources:
- [tools/convert_to_hf_gptneox.py:89-132]()
- [tools/convert_to_hf_llama.py:111-156]()
- [training/utils/upload_manager.py:146-174]()

---

# Page: Inference System

# Inference System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [inference/README.md](inference/README.md)
- [inference/bot.py](inference/bot.py)

</details>



The Inference System in OpenChatKit provides the runtime environment for using trained language models in a conversational context. This system handles model loading, memory management across various hardware configurations, text generation, and optional retrieval-augmented generation capabilities.

For information about the Training System, see [Training System](#2).

## System Architecture

The OpenChatKit Inference System consists of three primary components that work together to enable conversational AI interactions:

```mermaid
flowchart TD
    subgraph "User Interface Layer"
        shell["OpenChatKitShell"]
        commands["Shell Commands"]
    end
    
    subgraph "Model Execution Layer"
        chatModel["ChatModel"]
        stopCriteria["StopWordsCriteria"]
        tokenizer["Tokenizer"]
    end
    
    subgraph "Memory Management Layer"
        deviceMap["Device Mapping"]
        gpuAlloc["GPU Allocation"]
        cpuAlloc["CPU Offloading"]
        diskAlloc["Disk Offloading"]
    end
    
    subgraph "Optional Components"
        retrieval["Wikipedia Retrieval"]
    end
    
    user["User"] --> shell
    shell --> commands
    shell --> chatModel
    shell -.-> retrieval
    
    chatModel --> stopCriteria
    chatModel --> tokenizer
    chatModel --> deviceMap
    
    deviceMap --> gpuAlloc
    deviceMap --> cpuAlloc
    deviceMap --> diskAlloc
    
    chatModel --> shell
    shell --> user
```

Sources: [inference/bot.py:109-192](), [inference/bot.py:47-106]()

## Natural Language to Code Entity Mapping

This diagram illustrates how user interactions map to specific code entities:

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        userPrompt["User Message"]
        modelResponse["Generated Response"]
        conversationContext["Conversation History"]
    end
    
    subgraph "Code Entity Space"
        shellCmd["OpenChatKitShell.do_say()"]
        convoObj["convo.Conversation"]
        inferenceFunc["ChatModel.do_inference()"]
        stopFunc["StopWordsCriteria.__call__()"]
    end
    
    userPrompt --> shellCmd
    shellCmd --> convoObj
    convoObj --"get_raw_prompt()"--> inferenceFunc
    inferenceFunc --> stopFunc
    stopFunc --"stream_callback"--> modelResponse
    inferenceFunc --"return value"--> convoObj
    convoObj --"get_last_turn()"--> modelResponse
    convoObj --> conversationContext
```

Sources: [inference/bot.py:142-161](), [inference/bot.py:87-106]()

## Key Components

### ChatModel

The `ChatModel` class handles model loading and inference operations.

```mermaid
classDiagram
    class ChatModel {
        +human_id: str
        +bot_id: str
        -_model: AutoModelForCausalLM
        -_tokenizer: AutoTokenizer
        +__init__(model_name, gpu_id, max_memory)
        +do_inference(prompt, max_new_tokens, do_sample, temperature, top_k, stream_callback)
    }
```

The ChatModel:
- Loads models using Hugging Face's transformers library
- Handles device allocation based on available resources
- Performs text generation with configurable parameters
- Supports streaming generation through callbacks

Sources: [inference/bot.py:47-106]()

### StopWordsCriteria

The `StopWordsCriteria` class controls text generation flow and streaming.

```mermaid
classDiagram
    class StopWordsCriteria {
        -_tokenizer: AutoTokenizer
        -_stop_words: list
        -_partial_result: str
        -_stream_buffer: str
        -_stream_callback: function
        +__init__(tokenizer, stop_words, stream_callback)
        +__call__(input_ids, scores, **kwargs): bool
    }
```

This class:
- Monitors generated tokens for stop words (like the human tag)
- Buffers tokens to prevent premature stopping
- Streams tokens to the UI when appropriate
- Handles graceful termination of generation

Sources: [inference/bot.py:18-44]()

### OpenChatKitShell

The `OpenChatKitShell` class provides the command-line interface for user interaction.

```mermaid
classDiagram
    class OpenChatKitShell {
        -_model: ChatModel
        -_convo: Conversation
        -_index: WikipediaIndex
        +__init__(gpu_id, model_name_or_path, max_tokens, sample, temperature, top_k, retrieval, max_memory, do_stream)
        +preloop()
        +precmd(line): str
        +do_say(arg)
        +do_raw_say(arg)
        +do_raw_prompt(arg)
        +do_reset(arg)
        +do_hyperparameters(arg)
        +do_quit(arg): bool
    }
```

The shell:
- Processes user commands and inputs
- Manages conversation state
- Interfaces with the retrieval system (when enabled)
- Handles model response presentation

Sources: [inference/bot.py:109-192]()

## Memory Management System

The inference system implements sophisticated memory management to handle large language models across different hardware configurations:

```mermaid
flowchart TD
    subgraph "Configuration Parameters"
        gpuId["--gpu-id"]
        gpuVram["--gpu-vram"]
        cpuRam["--cpu-ram"]
    end
    
    subgraph "Memory Management"
        config["max_memory Dictionary"]
        deviceMap["infer_auto_device_map()"]
    end
    
    subgraph "Model Loading Strategy"
        singleGpu["Single GPU Loading"]
        multiGpu["Multi-GPU Distribution"]
        cpuOffload["CPU Offloading"]
        diskOffload["Disk Offloading"]
    end
    
    gpuId & gpuVram & cpuRam --> config
    config --> deviceMap
    
    deviceMap --> |"max_memory is None"| singleGpu
    deviceMap --> |"Multiple GPUs in max_memory"| multiGpu
    deviceMap --> |"CPU in max_memory"| cpuOffload
    deviceMap --> |"Insufficient GPU+CPU memory"| diskOffload
```

The system supports four loading strategies:

| Strategy | Conditions | Implementation | Performance |
|----------|------------|----------------|------------|
| Single GPU | Entire model fits on one GPU | Direct loading to specified GPU | Fastest inference |
| Multi-GPU | Model distributed across multiple GPUs | Device map with GPU allocations | Fast inference |
| CPU Offloading | Model partially stored in CPU RAM | CPU entries in device map | Moderate speed |
| Disk Offloading | Model partially stored on disk | offload_folder parameter | Slowest inference |

Sources: [inference/bot.py:51-83](), [inference/README.md:15-72]()

## Command Interface

The inference system provides a command-line interface with several commands:

| Command | Description | Implementation |
|---------|-------------|----------------|
| `/say <text>` | Send a message to the model (default) | [inference/bot.py:142-161]() |
| `/raw_say <text>` | Send raw text without conversation history | [inference/bot.py:163-172]() |
| `/raw_prompt` | Display current raw prompt | [inference/bot.py:174-175]() |
| `/reset` | Reset the conversation history | [inference/bot.py:177-179]() |
| `/hyperparameters` | Display generation parameters | [inference/bot.py:181-188]() |
| `/quit` | Exit the shell | [inference/bot.py:190-191]() |

Any input without a leading `/` is automatically processed as a `/say` command.

Sources: [inference/bot.py:136-191]()

## Retrieval-Augmented Generation

When enabled with the `--retrieval` flag, the system enhances generation with relevant information from Wikipedia:

```mermaid
flowchart LR
    userInput["User Input"] --> search["_index.search()"]
    search --> results["Search Results"]
    results --> contextTurn["_convo.push_context_turn()"]
    userInput --> humanTurn["_convo.push_human_turn()"]
    contextTurn & humanTurn --> rawPrompt["_convo.get_raw_prompt()"]
    rawPrompt --> inference["_model.do_inference()"]
    inference --> modelResponse["Model Response"]
```

The retrieval process:
1. Searches the Wikipedia index for relevant information
2. Adds the top result as context to the conversation
3. Includes this context in the prompt sent to the model
4. Results in a response that can incorporate factual information

Sources: [inference/bot.py:142-146]()

## Configuration Options

The inference system supports various command-line parameters:

| Parameter | Description | Default | Reference |
|-----------|-------------|---------|-----------|
| `--gpu-id` | Primary GPU device ID | 0 | [inference/bot.py:198-203]() |
| `--model` | Model path or name | Pythia-Chat-Base-7B | [inference/bot.py:204-208]() |
| `--max-tokens` | Maximum tokens to generate | 128 | [inference/bot.py:209-214]() |
| `--sample` | Enable sampling | True | [inference/bot.py:215-219]() |
| `--no-stream` | Disable token streaming | False | [inference/bot.py:220-224]() |
| `--temperature` | Temperature for sampling | 0.6 | [inference/bot.py:225-230]() |
| `--top-k` | Top-k for sampling | 40 | [inference/bot.py:231-236]() |
| `--retrieval` | Enable retrieval augmentation | False | [inference/bot.py:237-242]() |
| `--gpu-vram` | GPU VRAM allocation | None | [inference/bot.py:243-251]() |
| `--cpu-ram` | CPU RAM allocation | None | [inference/bot.py:252-259]() |

Sources: [inference/bot.py:194-260](), [inference/README.md:4-14]()

## Hardware Requirements

For optimal performance, the inference system has specific hardware requirements:

| Configuration | Requirements |
|---------------|--------------|
| Recommended | 80GB+ VRAM total |
| Minimum | 48GB+ VRAM for fast responses |
| Consumer hardware | Supports GPU + CPU + disk offloading |

For large models like GPT-NeoXT-Chat-Base-20B (41GB+ VRAM required), the system provides options to run on less powerful hardware with reduced performance.

Sources: [inference/README.md:15-72]()

---

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [inference/README.md](inference/README.md)
- [inference/bot.py](inference/bot.py)

</details>



This document describes the command-line interface (CLI) for OpenChatKit, which allows users to interact with trained language models through a terminal-based shell. The CLI provides commands for sending prompts to models, managing conversations, and configuring inference parameters. For information about retrieval-augmented generation with external knowledge, see [Retrieval-Augmented Generation](#3.2).

## Overview

The OpenChatKit CLI is implemented as a shell that enables interactive conversations with language models. It supports features such as:

- Text generation with configurable parameters
- Conversation history management
- Model distribution across multiple GPUs
- Optional retrieval augmentation
- Token streaming capabilities

```mermaid
flowchart TD
    subgraph "OpenChatKit CLI Architecture"
        User["User Input"]
        Shell["OpenChatKitShell"]
        Model["ChatModel"]
        Conversation["Conversation Manager"]
        Args["Command Line Arguments"]
        Retrieval["Optional Retrieval"]
        
        User --> |"Commands or text"| Shell
        Args --> |"Configuration"| Shell
        Shell --> |"Manages history"| Conversation
        Shell --> |"Inference requests"| Model
        Shell -.-> |"Optional context"| Retrieval
        Model --> |"Responses"| Shell
        Shell --> |"Output"| User
    end
```

Sources: [inference/bot.py:109-191](), [inference/bot.py:47-106]()

## Installation and Setup

To use the OpenChatKit CLI, you need to have the repository cloned and dependencies installed. The interface is launched through the `bot.py` script in the inference directory.

### Hardware Requirements

The model inference has specific hardware requirements depending on the model size:

- For GPT-NeoXT-Chat-Base-20B: at least 41GB of free VRAM, with 48GB recommended for fast responses
- For other models: requirements vary based on model size 

Sources: [inference/README.md:15-27]()

## Basic Usage

To start the CLI, run the `bot.py` script with desired arguments:

```bash
python inference/bot.py --model path/to/model
```

Once started, you can interact with the model by typing messages directly. The CLI also supports special commands that begin with a forward slash (/).

### Command Reference

| Command | Description |
|---------|-------------|
| `/say <message>` | Send a message to the model (default when typing without slash) |
| `/raw_say <prompt>` | Send a raw prompt without conversation formatting |
| `/raw_prompt` | Display the current raw prompt being sent to the model |
| `/reset` | Reset the conversation history |
| `/hyperparameters` | Display current generation hyperparameters |
| `/quit` | Exit the CLI |

Sources: [inference/bot.py:109-191]()

## Command-Line Arguments

The CLI accepts various command-line arguments to configure model loading and inference:

```mermaid
flowchart LR
    subgraph "Command Line Arguments"
        GPU["--gpu-id"]
        Model["--model"]
        MaxTokens["--max-tokens"]
        Sample["--sample"]
        NoStream["--no-stream"]
        Temp["--temperature"]
        TopK["--top-k"]
        Retrieval["--retrieval"]
        GPUVRAM["--gpu-vram"]
        CPURAM["--cpu-ram"]
    end
    
    GPU --> Shell["OpenChatKitShell"]
    Model --> Shell
    MaxTokens --> Shell
    Sample --> Shell
    NoStream --> Shell
    Temp --> Shell
    TopK --> Shell
    Retrieval --> Shell
    GPUVRAM --> Memory["Memory Management"]
    CPURAM --> Memory
    Memory --> Shell
```

### Argument Reference

| Argument | Default | Description |
|----------|---------|-------------|
| `--gpu-id` | 0 | Primary GPU device ID for inference |
| `--model` | `../huggingface_models/Pythia-Chat-Base-7B` | Path to the model |
| `--max-tokens` | 128 | Maximum number of tokens to generate |
| `--sample` | True | Enable sampling for generation |
| `--no-stream` | False | Disable token streaming |
| `--temperature` | 0.6 | Temperature for text generation |
| `--top-k` | 40 | Top-k parameter for text generation |
| `--retrieval` | False | Enable retrieval augmentation |
| `--gpu-vram` (`-g`) | None | GPU ID and VRAM allocation in format `ID:RAM` |
| `--cpu-ram` (`-r`) | None | Maximum CPU RAM allocation in GiB |

Sources: [inference/bot.py:194-260](), [inference/README.md:4-13]()

## Core Components

The CLI is built around three main components:

### OpenChatKitShell

The `OpenChatKitShell` class extends Python's `cmd.Cmd` to create an interactive shell. It processes user input, manages the conversation state, and coordinates between the user and the language model.

Key methods:
- `do_say`: Processes a user message and gets model response
- `do_reset`: Resets the conversation
- `do_raw_prompt`: Shows the raw prompt constructed from conversation
- `precmd`: Pre-processes input to interpret lines without slashes as `/say` commands

Sources: [inference/bot.py:109-191]()

### ChatModel

The `ChatModel` class handles model loading and inference:

- Loads models based on available hardware resources
- Manages tokenization of inputs and detokenization of outputs
- Configures model generation parameters
- Handles model placement across devices

Sources: [inference/bot.py:47-106]()

### StopWordsCriteria

The `StopWordsCriteria` class implements a stopping criteria for text generation, specifically to:

- Detect and stop generation when specific stop words are encountered
- Support token streaming for incremental output display
- Buffer partial tokens to prevent premature stopping

Sources: [inference/bot.py:18-44]()

## Hardware Configuration

OpenChatKit supports different hardware configurations to accommodate various GPU setups.

### Multi-GPU Configuration

The system can distribute model weights across multiple GPUs to handle large models:

```mermaid
flowchart TD
    subgraph "Multi-GPU Configuration"
        Input["User Input"]
        CLI["OpenChatKitShell"]
        
        subgraph "Model Distribution"
            GPU0["GPU 0 (Primary)"]
            GPU1["GPU 1"]
            GPU2["GPU 2"]
            RAM["System RAM"]
            Disk["Disk Storage (offload)"]
        end
        
        Input --> CLI
        CLI --> GPU0
        GPU0 <--> GPU1
        GPU0 <--> GPU2
        GPU0 <--> RAM
        RAM <--> Disk
        
        GPU0 --> |"Response"| CLI
        CLI --> |"Output"| Input
    end
```

To distribute a model across multiple GPUs:

```bash
python inference/bot.py -g 0:10 1:12 2:12 3:12
```

This allocates 10GiB on GPU 0 and 12GiB each on GPUs 1, 2, and 3.

Sources: [inference/README.md:28-44]()

### Specific GPU Selection

You can select specific GPUs to use:

```bash
python inference/bot.py --gpu-id 5 -g 2:25 5:25
```

This uses GPUs 2 and 5, with GPU 5 as the primary device.

Sources: [inference/README.md:45-53]()

### Consumer Hardware Setup

For systems with limited VRAM, you can offload parts of the model to system RAM and disk:

```bash
python inference/bot.py -g 0:12 -r 20
```

This configuration:
- Loads up to 12GiB of the model into GPU 0
- Loads up to 20GiB into system RAM
- Offloads remaining weights to disk (in a folder named "offload")

Note: Offloading to RAM and disk significantly reduces inference speed.

Sources: [inference/README.md:55-72]()

## Implementation Details

### Memory Management

The system uses the HuggingFace Accelerate library for device mapping:

```mermaid
flowchart TD
    subgraph "Memory Management System"
        Args["CLI Arguments"]
        DeviceMap["Device Map Generation"]
        ModelLoading["Model Loading Strategy"]
        
        Args --> |"GPU/RAM allocations"| DeviceMap
        DeviceMap --> |"infer_auto_device_map()"| ModelLoading
        ModelLoading --> |"Single GPU"| SingleGPU["Load to single device"]
        ModelLoading --> |"Multi-GPU/RAM/Disk"| MultiDevice["Distributed loading with offload"]
    end
```

The system uses one of two approaches based on the `max_memory` configuration:
1. Single GPU loading when sufficient VRAM is available
2. Distributed loading using `infer_auto_device_map()` with offloading when needed

Sources: [inference/bot.py:47-83]()

### Conversation Flow

The conversation flow in the CLI follows this pattern:

1. User inputs text or a command
2. If not a command (no leading `/`), the input is treated as a message
3. For messages, the system:
   - Optionally retrieves context if retrieval is enabled
   - Formats the conversation history into a prompt
   - Sends the prompt to the model for inference
   - Captures and displays the model's response
   - Updates the conversation history

Sources: [inference/bot.py:142-161]()

## Examples

### Basic Conversation

1. Start the CLI with default parameters:
   ```bash
   python inference/bot.py
   ```

2. Chat with the model by typing messages:
   ```
   >>> Hello, who are you?
   I am an AI assistant created by Together. How can I help you today?
   
   >>> What can you do?
   I can help answer questions, provide information, assist with tasks, engage in conversation, and more. Is there something specific you'd like help with?
   ```

3. Reset the conversation:
   ```
   >>> /reset
   ```

### Advanced Configuration

To run with a specific model on multiple GPUs with retrieval:

```bash
python inference/bot.py --model huggingface_models/GPT-NeoXT-Chat-Base-20B --retrieval -g 0:20 1:20
```

This loads the 20B parameter model distributed across two GPUs with 20GB each and enables retrieval augmentation.

Sources: [inference/bot.py:288-289](), [inference/README.md:28-44]()

---

# Page: Retrieval-Augmented Generation

# Retrieval-Augmented Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/GPT-NeoXT-Chat-Base-20B.md](docs/GPT-NeoXT-Chat-Base-20B.md)
- [inference/README.md](inference/README.md)
- [inference/bot.py](inference/bot.py)

</details>



This page documents the retrieval-augmented generation (RAG) functionality in OpenChatKit, which enhances the language model's capabilities by providing external knowledge from a retrieval system. The RAG feature allows OpenChatKit to access information from a Wikipedia index to augment responses with factual content that may not be present in the model's parameters.

## Overview

Retrieval-Augmented Generation combines the generative capabilities of large language models with information retrieval systems. When enabled, user queries are first used to search a knowledge base (currently a Wikipedia index), and relevant search results are inserted into the prompt as additional context before being passed to the language model.

This approach has several advantages:
- Provides access to factual information not contained in the model's parameters
- Reduces hallucination by grounding responses in retrieved facts
- Enables the model to answer questions about specific topics with greater accuracy

Sources: [README.md:280-312]()

## System Architecture

The RAG system in OpenChatKit integrates with the existing inference pipeline, adding a retrieval step before generating responses.

### RAG Architecture in OpenChatKit

```mermaid
flowchart TD
    subgraph "User Interface"
        Shell["OpenChatKitShell\n(bot.py)"]
    end

    subgraph "Retrieval System"
        WikiIndex["WikipediaIndex\n(retrieval.wikipedia)"]
        Search["search() method"]
    end

    subgraph "Conversation Management"
        Conversation["Conversation class"]
        PromptBuilder["get_raw_prompt()"]
        ContextTurn["push_context_turn()"]
    end

    subgraph "Language Model"
        ChatModel["ChatModel class"]
        Inference["do_inference()"]
    end

    User["User"] --> |"Query"| Shell
    Shell --> |"Optional: retrieval=True"| WikiIndex
    WikiIndex --> |"Results"| Search
    Search --> |"Top result"| ContextTurn
    ContextTurn --> Conversation
    Shell --> |"Query"| Conversation
    Conversation --> |"Context + Query"| PromptBuilder
    PromptBuilder --> |"Augmented prompt"| Inference
    Inference --> |"Response"| Shell
    Shell --> |"Output"| User
```

In this architecture, when the `--retrieval` flag is enabled, the user's query is first passed to the Wikipedia index to retrieve relevant information. The first (most relevant) result is then injected into the conversation as context before the query is processed by the language model.

Sources: [inference/bot.py:113-162](), [README.md:280-312]()

## Implementation Details

### Retrieval Component

The retrieval functionality is implemented in the `retrieval.wikipedia` module, which provides a `WikipediaIndex` class. This index is used to search Wikipedia for information relevant to the user's query.

```mermaid
flowchart LR
    subgraph "Retrieval System Components"
        Index["WikipediaIndex class"]
        Search["search() method"]
        DataLoader["Wikipedia data loader"]
    end

    subgraph "Index Preparation"
        PrepareScript["wikipedia-3sentence-level-retrieval-index/prepare.py"]
        DownloadWiki["Download Wikipedia index"]
    end

    subgraph "Integration in Bot"
        RAGFlag["--retrieval flag"]
        IndexLoader["Load retrieval index"]
        ResultProcessor["Process search results"]
    end

    PrepareScript --> DownloadWiki
    DownloadWiki --> Index
    RAGFlag --> IndexLoader
    IndexLoader --> Index
    Index --> Search
    Search --> ResultProcessor
    ResultProcessor --> |"Inject into conversation"| Conversation["Conversation context"]
```

When retrieval is enabled, the bot creates an instance of `WikipediaIndex` during initialization. For each user query, the bot calls the `search()` method to find relevant information, then adds the first result as context to the conversation using the `push_context_turn()` method.

Sources: [inference/bot.py:128-146](), [README.md:284-286]()

### Integration with Conversation Flow

The conversation flow with retrieval enabled follows these steps:

1. User enters a query in the OpenChatKit shell
2. The shell searches the Wikipedia index for information relevant to the query
3. If results are found, the most relevant result is added to the conversation as context
4. The user's query is added to the conversation
5. The full prompt (including the retrieval context) is generated and passed to the language model
6. The model generates a response based on the augmented prompt
7. The response is presented to the user

Key code snippets from the implementation:

```python
# When retrieval is enabled and user enters a query:
if self._retrieval:
    results = self._index.search(arg)
    if len(results) > 0:
        self._convo.push_context_turn(results[0])

self._convo.push_human_turn(arg)

output = self._model.do_inference(
    self._convo.get_raw_prompt(),
    self._max_tokens,
    self._sample,
    self._temperature,
    self._top_k,
    lambda x : print(x, end='', flush=True) if self._do_stream else None,
)
```

The context from retrieval is transparently incorporated into the conversation before the language model processes the user's query, allowing the model to leverage external knowledge when generating responses.

Sources: [inference/bot.py:142-161]()

## Usage Guide

### Setting Up Retrieval

To use the retrieval-augmented generation feature in OpenChatKit:

1. Download the Wikipedia index:

```bash
python data/wikipedia-3sentence-level-retrieval-index/prepare.py
```

2. Run the bot with the `--retrieval` flag:

```bash
python inference/bot.py --retrieval
```

After starting, the bot will load both the chat model and the retrieval index (which may take some time). Once loaded, all queries will be automatically augmented with relevant context from the Wikipedia index.

Sources: [README.md:284-312](), [inference/bot.py:234-240]()

### Example Interaction

Here's how a typical interaction with retrieval-augmented generation looks:

```
$ python inference/bot.py --retrieval
Loading /OpenChatKit/inference/../huggingface_models/GPT-NeoXT-Chat-Base-20B to cuda:0...
Loading retrieval index...
Welcome to OpenChatKit shell.   Type /help or /? to list commands.

>>> Where is Zurich?
Where is Zurich?
Zurich is located in Switzerland.

>>>
```

When you enter a query, the system:
1. Searches the Wikipedia index for information about Zurich
2. Adds relevant information as context to the conversation
3. Generates a response that incorporates this factual knowledge

Sources: [README.md:229-240]()

## Command-Line Options

The OpenChatKit shell supports several command-line options related to retrieval:

| Option | Description | Default |
|--------|-------------|---------|
| `--retrieval` | Enables retrieval-augmented generation | `False` |
| `--model` | Specifies the model to use | `../huggingface_models/Pythia-Chat-Base-7B` |
| `--gpu-id` | ID of GPU for inference | `0` |
| `--max-tokens` | Maximum tokens to generate | `128` |
| `--temperature` | Temperature for sampling | `0.6` |
| `--top-k` | Top-k for sampling | `40` |

For more details on command-line options, see the [Command-Line Interface](3.1) documentation.

Sources: [inference/bot.py:195-260](), [inference/README.md:4-14]()

## Technical Limitations and Future Work

The retrieval-augmented generation feature in OpenChatKit is marked as experimental and has several limitations:

1. Currently limited to a Wikipedia index as the knowledge source
2. Uses a simple retrieval mechanism without advanced techniques like re-ranking
3. Adds only the top result to the conversation context
4. May increase latency due to the additional retrieval step

Potential future enhancements could include:
- Support for additional knowledge bases beyond Wikipedia
- More sophisticated retrieval algorithms with re-ranking
- User control over retrieval parameters
- Integration of multiple retrieved passages with different weights

Sources: [README.md:280-282](), [docs/GPT-NeoXT-Chat-Base-20B.md:209-211]()

## Relationship to Other Systems

The retrieval system is an optional component that enhances the inference system. For information about the core inference system without retrieval, see the [Inference System](3) documentation.

```mermaid
flowchart TD
    subgraph "OpenChatKit Components"
        Training["Training System"]
        Inference["Inference System"]
        ModelMgmt["Model Management"]
        RAG["Retrieval-Augmented Generation"]
    end
    
    subgraph "Data Sources"
        Wikipedia["Wikipedia Index"]
        OtherKBs["Other Knowledge Bases (Future)"]
    end
    
    Inference --> |"Optional enhancement"| RAG
    RAG --> |"Uses"| Wikipedia
    RAG -.-> |"Future expansion"| OtherKBs
    ModelMgmt --> Inference
    Training --> ModelMgmt
```

The Retrieval-Augmented Generation component enhances the base inference capabilities of OpenChatKit by connecting language models to external knowledge sources.

Sources: [README.md:1-13](), [inference/bot.py:109-161]()

---

# Page: Models

# Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/GPT-NeoXT-Chat-Base-20B.md](docs/GPT-NeoXT-Chat-Base-20B.md)

</details>



This document provides a technical overview of the language models supported in OpenChatKit. It details the specifications, architectures, and integration points of these models within the system. For information about training these models, see [Training System](#2), and for using these models for inference, see [Inference System](#3).

## Models Overview

OpenChatKit supports several different language models, ranging from 3B to 20B parameters, based on different architectures:

| Model | Parameters | Base Model | Architecture | Context Length | Training Data | License |
|-------|------------|------------|--------------|----------------|---------------|---------|
| GPT-NeoXT-Chat-Base-20B | 20B | GPT-NeoX-20B | GPT-NeoX | 2048 tokens | OIG | Apache 2.0 |
| Pythia-Chat-Base-7B | 7B | Pythia-6.9B-deduped | GPT-NeoX | 2048 tokens | OIG | Apache 2.0 |
| Llama-2-7B-32K | 7B | Llama-2-7B | Llama | 32K tokens | Multi-doc QA, BookSum | Modified Apache 2.0 |
| RedPajama-INCITE-Chat-3B | 3B | RedPajama-INCITE-3B | - | 2048 tokens | OIG | Apache 2.0 |

Sources: [README.md:3-11]()

## Model Details

### GPT-NeoXT-Chat-Base-20B

GPT-NeoXT-Chat-Base-20B is a 20B-parameter chat model fine-tuned from GPT-NeoX-20B. This model was trained on the OIG-43M dataset, which was created through collaboration between Together, LAION, and Ontocord.ai.

**Key Characteristics:**
- 20 billion parameters
- Based on GPT-NeoX architecture
- Instruction-tuned for chat applications
- Available on HuggingFace as `togethercomputer/GPT-NeoXT-Chat-Base-20B`

**Usage:**
```bash
python inference/bot.py --model togethercomputer/GPT-NeoXT-Chat-Base-20B
```

Sources: [README.md:6](), [docs/GPT-NeoXT-Chat-Base-20B.md:3](), [docs/GPT-NeoXT-Chat-Base-20B.md:61-64]()

### Pythia-Chat-Base-7B

Pythia-Chat-Base-7B is a 7B-parameter fine-tuned variant of EleutherAI's Pythia-6.9B-deduped model. Like the 20B model, it was also trained on the OIG dataset.

**Key Characteristics:**
- 7 billion parameters
- Based on GPT-NeoX architecture (Pythia variant)
- Instruction-tuned for chat applications
- Available on HuggingFace as `togethercomputer/Pythia-Chat-Base-7B`

**Usage:**
```bash
python inference/bot.py --model togethercomputer/Pythia-Chat-Base-7B
```

Sources: [README.md:8](), [README.md:38-42]()

### Llama-2-7B-32K

Llama-2-7B-32K is a 7B-parameter long-context model based on Llama-2-7B. Unlike the other models, it's specifically designed to handle longer contexts up to 32K tokens.

**Key Characteristics:**
- 7 billion parameters
- Based on Llama architecture
- Extended context length of 32K tokens
- Can be fine-tuned on multi-document QA and BookSum datasets

**Fine-tuning Examples:**
```bash
# For multi-document natural questions dataset
bash training/finetune_llama-2-7b-32k-mqa.sh

# For BookSum dataset
bash training/finetune_llama-2-7b-32k-booksum.sh
```

Sources: [README.md:7](), [README.md:112-140]()

### RedPajama-INCITE-Chat-3B

RedPajama-INCITE-Chat-3B is a 3B-parameter chat model based on RedPajama-INCITE-3B. It is the smallest model in the OpenChatKit suite.

**Key Characteristics:**
- 3 billion parameters
- Instruction-tuned for chat applications
- Smaller and faster than other models in the suite
- Apache 2.0 license

Sources: [README.md:4]()

## Model Architectures

OpenChatKit supports two primary model architectures: GPT-NeoX and Llama. Each has distinct characteristics and implementation details.

### Architecture Comparison Diagram

```mermaid
graph TD
    subgraph "Model Architectures in OpenChatKit"
        subgraph "GPT-NeoX Architecture"
            GNInput["Input Tokens"] --> GNEmbed["Token Embeddings"]
            GNEmbed --> GNTrans["Transformer Layers"]
            GNTrans --> GNLM["Language Model Head"]
            GNLM --> GNOutput["Output Tokens"]
            
            subgraph "GPT-NeoX Layer"
                GNLayerNorm1["LayerNorm"] --> GNAttn["Parallel Attention"]
                GNLayerNorm1 --> GNMLP["Parallel MLP"]
                GNAttn --> GNAdd1["Add"]
                GNMLP --> GNAdd1
                GNAdd1 --> GNLayerNorm2["LayerNorm"]
            end
        end
        
        subgraph "Llama Architecture"
            LInput["Input Tokens"] --> LEmbed["Token Embeddings"]
            LEmbed --> LTrans["Transformer Layers"]
            LTrans --> LLM["Language Model Head"]
            LLM --> LOutput["Output Tokens"]
            
            subgraph "Llama Layer"
                LRMSNorm1["RMSNorm"] --> LAttn["Self Attention"]
                LAttn --> LAdd1["Add"]
                LAdd1 --> LRMSNorm2["RMSNorm"]
                LRMSNorm2 --> LFFN["Feed Forward Network"]
                LFFN --> LAdd2["Add"]
            end
        end
    end

    ModelMapping["Models:
    - GPT-NeoX: GPT-NeoXT-Chat-Base-20B, Pythia-Chat-Base-7B
    - Llama: Llama-2-7B-32K"]
```

Sources: Model architecture based on standard implementations and repository structure

## Model Implementation and Integration

This diagram illustrates how models are implemented and integrated within the OpenChatKit codebase:

```mermaid
flowchart TD
    subgraph "Code Organization"
        ModuleFiles["Module Files:
        - hf_gptneox_modules.py
        - llama_modules.py"]
        
        BaseClasses["Base Classes:
        - GPTNeoXForCausalLM
        - LlamaForCausalLM"]
        
        ModelIntegration["Model Integration:
        - dist_clm_train.py (Training)
        - chat_model.py (Inference)"]
    end
    
    subgraph "Model Lifecycle"
        PretrainedDownload["Download Pretrained:
        - pretrained/*/prepare.py"]
        
        Finetuning["Fine-tuning:
        - finetune_*.sh scripts"]
        
        Checkpoint["Checkpointing:
        - save_checkpoint()
        - load_checkpoint()"]
        
        Conversion["Conversion:
        - convert_to_hf_gptneox.py
        - convert_to_hf_llama.py"]
        
        Inference["Inference:
        - ChatModel class
        - bot.py"]
    end
    
    ModuleFiles --> BaseClasses
    BaseClasses --> ModelIntegration
    
    PretrainedDownload --> Finetuning
    Finetuning --> Checkpoint
    Checkpoint --> Conversion
    Conversion --> Inference
```

Sources: [README.md:5-11](), [README.md:151-162]()

## Model Format Conversion

During training, OpenChatKit uses its own checkpoint format optimized for distributed training. For inference, these checkpoints must be converted to HuggingFace format.

### Converting GPT-NeoX Models

For GPT-NeoX-based models (GPT-NeoXT-Chat-Base-20B, Pythia-Chat-Base-7B):

```bash
python tools/convert_to_hf_gptneox.py \
    --config-name EleutherAI/pythia-6.9b-deduped \
    --ckpt-path model_ckpts/Pythia-Chat-Base-7B/checkpoint_100 \
    --save-path huggingface_models/Pythia-Chat-Base-7B \
    --n-stages 4 \
    --n-layer-per-stage 8 \
    --fp16
```

### Converting Llama Models

For Llama-based models (Llama-2-7B-32K):

```bash
python tools/convert_to_hf_llama.py \
    --config-name togethercomputer/Llama-2-7B-32K-beta \
    --ckpt-path model_ckpts/llama-2-7b-32k-mqa/checkpoint_10 \
    --save-path huggingface_models/llama-2-7b-32k-mqa \
    --n-stages 4 \
    --n-layer-per-stage 8 \
    --fp16
```

Sources: [README.md:151-162](), [docs/GPT-NeoXT-Chat-Base-20B.md:129-152]()

## Model Loading and Usage

The primary interface for using models in OpenChatKit is through the inference system. The `ChatModel` class handles model loading, device allocation, and generation.

### Simplified Model Loading Flow

```mermaid
flowchart LR
    subgraph "ChatModel Initialization"
        ModelPath["Model Path"] --> LoadModel["load_model()"]
        LoadModel --> DeviceAllocation["allocate_to_devices()"]
        DeviceAllocation --> PrepGeneration["prepare_for_generation()"]
    end
    
    subgraph "Model Usage"
        Query["User Query"] --> TokenizeInput["Tokenize Input"]
        TokenizeInput --> Generate["model.generate()"]
        Generate --> TokenizeOutput["Decode Tokens"]
        TokenizeOutput --> Response["Model Response"]
    end
    
    PrepGeneration --> Query
```

Sources: [README.md:80-103](), [README.md:227-240]()

## Using Models for Inference

Once a model has been converted to HuggingFace format, it can be used for inference through the OpenChatKit shell interface:

```bash
# Using a local model
python inference/bot.py --model huggingface_models/Pythia-Chat-Base-7B

# Using a model from HuggingFace
python inference/bot.py --model togethercomputer/GPT-NeoXT-Chat-Base-20B

# Using a model with retrieval augmentation
python inference/bot.py --model togethercomputer/GPT-NeoXT-Chat-Base-20B --retrieval
```

For more details on inference options and capabilities, see the [Inference System](#3) page.

Sources: [README.md:80-103](), [README.md:227-240](), [README.md:279-312]()

---

# Page: Pythia-Chat-Base-7B

# Pythia-Chat-Base-7B

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/GPT-NeoXT-Chat-Base-20B.md](docs/GPT-NeoXT-Chat-Base-20B.md)

</details>



## Overview

Pythia-Chat-Base-7B is a 7 billion parameter instruction-tuned language model that serves as a more lightweight alternative to the 20B parameter model in OpenChatKit. It is fine-tuned from EleutherAI's Pythia-6.9B-deduped model using the OIG dataset. This document covers the model's specifications, how to use the pre-trained model for inference, and the process for reproducing the model through fine-tuning.

For information about the larger 20B parameter model, see [GPT-NeoXT-Chat-Base-20B](#4.1).

## Model Specifications

| Property | Value |
|----------|-------|
| Base Model | Pythia-6.9B-deduped from EleutherAI |
| Parameters | 7 billion |
| Training Data | OIG dataset |
| Context Length | 2048 tokens |
| License | Apache 2.0 |
| Hugging Face Repository | togethercomputer/Pythia-Chat-Base-7B |

Sources: [README.md:39-42]()

## Model Architecture

Pythia-Chat-Base-7B is built on the GPTNeoX architecture, using the Pythia-6.9B-deduped model as its foundation. The model was fine-tuned on the OIG dataset, which contains instruction-following and conversational data compiled by LAION, Together, and Ontocord.ai.

### Training Pipeline

```mermaid
flowchart TD
    subgraph "Base Model"
        Pythia["EleutherAI/pythia-6.9b-deduped"]
    end
    
    subgraph "Training Data"
        OIG["laion/OIG dataset"]
        DataLoader["StreamDatasetList"]
        OIG --> DataLoader
    end
    
    subgraph "Training Pipeline"
        FineTune["dist_clm_train.py"]
        GPTNeoXModules["hf_gptneox_modules.py"]
        TrainingLoop["Pipeline & Data Parallelism"]
        Checkpoint["save_checkpoint()"]
        
        DataLoader --> FineTune
        Pythia --> GPTNeoXModules
        GPTNeoXModules --> TrainingLoop
        TrainingLoop --> FineTune
        FineTune --> Checkpoint
    end
    
    subgraph "Model Conversion"
        ConvertHF["convert_to_hf_gptneox.py"]
        PythiaChat["Pythia-Chat-Base-7B"]
        
        Checkpoint --> ConvertHF
        ConvertHF --> PythiaChat
    end
```

Sources: [README.md:166-225](), [training/finetune_Pythia-Chat-Base-7B.sh]()

## Using the Pre-trained Model

### Setup and Inference

The simplest way to use Pythia-Chat-Base-7B is through the provided command-line interface in `bot.py`. This shell allows you to chat with the model interactively.

```mermaid
flowchart TD
    subgraph "User Interface"
        User["User"]
        Shell["OpenChatKitShell\n(bot.py)"]
        Commands["Commands\n(/help, /reset, etc.)"]
    end
    
    subgraph "Model Management"
        ChatModel["ChatModel class"]
        PythiaChat["Pythia-Chat-Base-7B"]
        StopCriteria["StopWordsCriteria"]
    end
    
    subgraph "Optional Retrieval"
        WikiIndex["Wikipedia Index"]
        Search["Faiss search"]
    end
    
    User -->|"Query"| Shell
    Shell --> Commands
    Shell --> ChatModel
    ChatModel --> PythiaChat
    ChatModel --> StopCriteria
    ChatModel --> |"Response"| Shell
    Shell -->|"Output"| User
    
    Shell -.-> |"Optional with --retrieval flag"| WikiIndex
    WikiIndex --> Search
    Search --> Shell
```

Sources: [README.md:79-88](), [inference/bot.py]()

To start using the model:

```shell
python inference/bot.py --model togethercomputer/Pythia-Chat-Base-7B
```

Once loaded, you can enter text at the prompt and the model will reply. The interface maintains conversation history to provide context for the model.

### Shell Commands

The OpenChatKit shell provides several commands to control the interaction:

| Command | Description |
|---------|-------------|
| `/help` or `/?` | Show help message with available commands |
| `/reset` | Reset the conversation history |
| `/prompt` | Show the current prompt being used |
| `/save <filename>` | Save the conversation history to a file |
| `/load <filename>` | Load a conversation history from a file |
| `/config` | Show the current configuration |
| `/quit` | Exit the shell |

Sources: [README.md:105-108]()

### Optional Retrieval Augmentation

Pythia-Chat-Base-7B can be augmented with a retrieval system that provides additional context from a Wikipedia index. This is an experimental feature that can be enabled with the `--retrieval` flag:

```shell
python inference/bot.py --model togethercomputer/Pythia-Chat-Base-7B --retrieval
```

Before using this feature, you need to download the Wikipedia index:

```shell
python data/wikipedia-3sentence-level-retrieval-index/prepare.py
```

Sources: [README.md:279-312]()

## Reproducing Pythia-Chat-Base-7B

### Step 1: Download Training Data

The OIG dataset contains instruction-following and conversational data used to fine-tune the model:

```shell
python data/OIG/prepare.py
```

Sources: [README.md:171-178]()

### Step 2: Download the Base Model

The base model, Pythia-6.9B-deduped from EleutherAI, needs to be downloaded and prepared:

```shell
python pretrained/Pythia-6.9B-deduped/prepare.py
```

Sources: [README.md:180-187]()

### Step 3: Fine-tune the Model

The training script configures and runs the fine-tuning process:

```shell
bash training/finetune_Pythia-Chat-Base-7B.sh
```

This script uses distributed training with pipeline parallelism to efficiently fine-tune the model. Checkpoints are saved to the `model_ckpts` directory.

Sources: [README.md:198-207]()

### Step 4: Convert to Hugging Face Format

Before the model can be used for inference, it must be converted to the Hugging Face format:

```shell
mkdir huggingface_models
python tools/convert_to_hf_gptneox.py \
       --config-name EleutherAI/pythia-6.9b-deduped \
       --ckpt-path model_ckpts/Pythia-Chat-Base-7B/checkpoint_100 \
       --save-path huggingface_models/Pythia-Chat-Base-7B \
       --n-stages 4 \
       --n-layer-per-stage 8 \
       --fp16
```

Replace `checkpoint_100` with the latest checkpoint in your `model_ckpts/Pythia-Chat-Base-7B` directory.

Sources: [README.md:210-225]()

### Step 5: Test the Fine-tuned Model

Test your newly fine-tuned model using the OpenChatKit shell:

```shell
python inference/bot.py
```

By default, this will load the model from `huggingface_models/Pythia-Chat-Base-7B`.

Sources: [README.md:227-238]()

## Monitoring Tools

### Loguru Logging

Add the `--train-log-backend loguru` flag to your training script to log metrics to files in the `./logs` directory.

Sources: [README.md:267]()

### Weights & Biases Integration

For more comprehensive monitoring:

1. Login to Weights & Biases:
   ```shell
   wandb login
   ```

2. Add the `--train-log-backend wandb` flag to your training script.

Sources: [README.md:269-277]()

## Technical Considerations

- The model requires at least 14GB of GPU memory for inference.
- Training requires significantly more memory and benefits from multiple GPUs using pipeline parallelism.
- For memory-constrained environments, the 8bit-adam optimizer can be used by installing the `bitsandbytes` package.

Sources: [README.md:189-195]()

---

# Page: Llama-2-7B-32K

# Llama-2-7B-32K

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/GPT-NeoXT-Chat-Base-20B.md](docs/GPT-NeoXT-Chat-Base-20B.md)

</details>



## Purpose and Scope

This document describes the Llama-2-7B-32K model, a long context adaptation of the Llama-2-7B model that supports context lengths of up to 32,000 tokens. As part of the OpenChatKit framework, this model enables processing and generating text with significantly longer contexts than standard language models, making it particularly useful for tasks involving extensive documents or detailed conversation histories.

Sources: [README.md:7](), [README.md:112-116]()

## Model in OpenChatKit System

Llama-2-7B-32K Integration in OpenChatKit
```mermaid
flowchart TD
    subgraph "OpenChatKit System"
        TrainingSystem["Training System"]
        InferenceSystem["Inference System"]
        DataManagement["Data Management"]
    end
    
    subgraph "Models"
        Llama2_7B_32K["Llama-2-7B-32K"]
        GPT_NeoXT["GPT-NeoXT-Chat-Base-20B"]
        Pythia_Chat["Pythia-Chat-Base-7B"]
        RedPajama_Chat["RedPajama-INCITE-Chat-3B"]
    end
    
    DataManagement -->|"Fine-tuning Data"| TrainingSystem
    TrainingSystem -->|"Fine-tunes"| Llama2_7B_32K
    Llama2_7B_32K -->|"Powers"| InferenceSystem
```

Sources: [README.md:5-10]()

## Model Preparation

To use Llama-2-7B-32K, you first need to download and prepare the base model. The OpenChatKit repository provides a script to automate this process:

```shell
python pretrained/Llama-2-7B-32K-beta/prepare.py
```

This script downloads the model and prepares it for fine-tuning. The model weights will be stored in the `pretrained/Llama-2-7B-32K-beta/togethercomputer_Llama-2-7B-32K-beta` directory.

Sources: [README.md:117-124]()

## Fine-tuning Process

Llama-2-7B-32K Fine-tuning Pipeline
```mermaid
flowchart LR
    BaseModel["Base Model: togethercomputer/Llama-2-7B-32K-beta"]
    
    subgraph "Fine-tuning"
        MQA_Dataset["Multi-document Natural Questions Dataset"]
        BookSum_Dataset["BookSum Dataset"]
        FinetuneScript["dist_clm_train.py"]
        FineTuneShellScripts["finetune_llama-2-7b-32k-mqa.sh\nfinetune_llama-2-7b-32k-booksum.sh"]
    end
    
    subgraph "Checkpointing and Conversion"
        ModelCheckpoints["Checkpoints: model_ckpts/llama-2-7b-32k-*/checkpoint_N"]
        ConversionScript["tools/convert_to_hf_llama.py"]
        HF_Model["HF Model: huggingface_models/llama-2-7b-32k-*"]
    end
    
    BaseModel --> FineTuneShellScripts
    MQA_Dataset --> FineTuneShellScripts
    BookSum_Dataset --> FineTuneShellScripts
    FineTuneShellScripts --> FinetuneScript
    FinetuneScript --> ModelCheckpoints
    ModelCheckpoints --> ConversionScript
    ConversionScript --> HF_Model
    HF_Model --> BotScript["inference/bot.py"]
```

The model can be fine-tuned on various datasets. The OpenChatKit repository provides shell scripts for fine-tuning on two specific datasets:

### Multi-document Natural Questions Dataset

To fine-tune on the multi-document natural questions dataset:

```shell
bash training/finetune_llama-2-7b-32k-mqa.sh
```

### BookSum Dataset

To fine-tune on the BookSum dataset:

```shell
bash training/finetune_llama-2-7b-32k-booksum.sh
```

During training, checkpoints are automatically saved to the `model_ckpts` directory at the root of the repository.

Sources: [README.md:127-141]()

## Converting to Hugging Face Format

Before using the fine-tuned model for inference, you need to convert it to the Hugging Face format:

```shell
mkdir huggingface_models \
  && python tools/convert_to_hf_llama.py \
       --config-name togethercomputer/Llama-2-7B-32K-beta \
       --ckpt-path model_ckpts/llama-2-7b-32k-mqa/checkpoint_10 \
       --save-path huggingface_models/llama-2-7b-32k-mqa \
       --n-stages 4 \
       --n-layer-per-stage 8 \
       --fp16
```

Replace `model_ckpts/llama-2-7b-32k-mqa/checkpoint_10` with the path to your latest checkpoint. The `--fp16` flag will load and store models in fp16 precision format.

Sources: [README.md:145-159]()

## Using the Model for Inference

After conversion, you can use the model for inference using the OpenChatKit shell:

```shell
python inference/bot.py --model huggingface_models/llama-2-7b-32k-mqa
```

This will launch an interactive shell where you can chat with the model and test its capabilities.

Sources: [README.md:80-108]()

## Use Cases

Llama-2-7B-32K is particularly well-suited for applications that require handling long contexts:

- Summarizing lengthy documents or articles
- Answering questions about detailed texts or books
- Maintaining coherent conversations with extensive history
- Processing and analyzing complex multi-document information

The model demonstrates its capability in these areas through its fine-tuning on specific datasets like multi-document natural questions and BookSum, which involve processing and understanding long-form content.

Sources: [README.md:112-114]()

## Technical Specifications

The Llama-2-7B-32K model has the following specifications:

| Property | Value |
|----------|-------|
| Parameter Count | 7 billion |
| Context Length | 32,000 tokens |
| Architecture | Llama-2 |
| Training Configuration | 4 stages, 8 layers per stage |
| Model Format | Hugging Face (after conversion) |
| Precision | FP16 (with `--fp16` flag) |

Sources: [README.md:7](), [README.md:145-159]()

---

# Page: Fine-tuning Guides

# Fine-tuning Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/GPT-NeoXT-Chat-Base-20B.md](docs/GPT-NeoXT-Chat-Base-20B.md)

</details>



This document provides comprehensive guidance on fine-tuning language models using the OpenChatKit framework. It covers the standard fine-tuning process, parameter-efficient fine-tuning with LoRA, and model-specific considerations for different architectures. This page focuses on the technical aspects of fine-tuning, including preparation steps, execution, and post-training conversion.

For information about the specific models available in OpenChatKit, see [Models](#4). For details about data preparation for fine-tuning, see [Data Preparation](#6.2).

## Fine-tuning Overview

OpenChatKit supports fine-tuning several base models, including GPT-NeoX variants (20B, 7B) and Llama variants. The framework provides a distributed training pipeline with support for both pipeline parallelism and data parallelism to efficiently handle large models across multiple GPUs.

The fine-tuning process consists of four main steps:
1. Preparing the base model
2. Preparing training data
3. Executing the fine-tuning script
4. Converting trained weights to Hugging Face format

### Fine-tuning Process Flow

```mermaid
flowchart TD
    subgraph "Preparation"
        A["Base Model Preparation"]
        B["Training Data Preparation"]
    end
    
    subgraph "Fine-tuning"
        C["Fine-tuning Script Configuration"]
        D["Distributed Training Execution"]
        E["Checkpoint Saving"]
    end
    
    subgraph "Post-processing"
        F["Checkpoint to HF Format Conversion"]
        G["Inference Testing"]
    end
    
    A --> C
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
```

Sources: [README.md:112-164](), [README.md:165-258](), [docs/GPT-NeoXT-Chat-Base-20B.md:99-124]()

### Supported Model Architectures

```mermaid
graph TD
    subgraph "OpenChatKit Fine-tuning"
        subgraph "GPT-NeoX Architecture"
            NeoX20B["GPT-NeoXT-Chat-Base-20B\n(20B parameters)"]
            Pythia["Pythia-Chat-Base-7B\n(7B parameters)"]
        end
        
        subgraph "Llama Architecture"
            Llama["Llama-2-7B-32K-beta\n(7B parameters, 32K context)"]
        end
    end
    
    Data["Training Data\n(OIG dataset, MultiQA, BookSum, etc.)"] --> NeoX20B
    Data --> Pythia
    Data --> Llama
```

Sources: [README.md:5-11]()

## Standard Fine-tuning

Standard fine-tuning involves updating all parameters of the model. This approach provides the best performance but requires significant computational resources, especially for larger models.

### Preparation Steps

Before starting the fine-tuning process, you need to:

1. Download and prepare the base model
2. Download the training data
3. Configure your training environment

Let's look at the preparation for each supported model:

#### GPT-NeoX Model Preparation

```bash
# For GPT-NeoX-20B
python pretrained/GPT-NeoX-20B/prepare.py

# For a specific Pythia model variant
python pretrained/GPT-NeoX-20B/prepare.py --model-name EleutherAI/pythia-6.9b-deduped
```

#### Llama Model Preparation

```bash
# For Llama-2-7B-32K-beta
python pretrained/Llama-2-7B-32K-beta/prepare.py
```

### Training Data Preparation

For most fine-tuning scenarios, you'll use the OIG dataset:

```bash
python data/OIG/prepare.py
```

For task-specific fine-tuning of the Llama-2-7B-32K model, specialized datasets can be used:
- Multi-document natural questions dataset
- BookSum dataset

### Distributed Training Configuration

OpenChatKit uses a combination of pipeline parallelism and data parallelism to efficiently distribute training across multiple GPUs:

```mermaid
flowchart LR
    subgraph "Distributed Training Architecture"
        subgraph "Pipeline Parallelism"
            PP1["GPU 1\n(Layers 1-6)"]
            PP2["GPU 2\n(Layers 7-12)"]
            PP3["GPU 3\n(Layers 13-18)"]
            PP4["GPU 4\n(Layers 19-24)"]
        end
        
        subgraph "Data Parallelism"
            DP1["Pipeline Replica 1\n(GPUs 1-4)"]
            DP2["Pipeline Replica 2\n(GPUs 5-8)"]
        end
    end
    
    Input["Input Batches"] --> DP1
    Input --> DP2
    DP1 --> |"AllReduce\nGradients"| DP2
    
    PP1 --> PP2 --> PP3 --> PP4
```

Sources: [README.md:133-139](), [docs/GPT-NeoXT-Chat-Base-20B.md:109-123]()

### Running Fine-tuning

OpenChatKit provides shell scripts for fine-tuning each supported model:

1. For GPT-NeoXT-Chat-Base-20B:
```bash
bash training/finetune_GPT-NeoXT-Chat-Base-20B.sh
```

2. For Pythia-Chat-Base-7B:
```bash
bash training/finetune_Pythia-Chat-Base-7B.sh
```

3. For Llama-2-7B-32K on multi-document natural questions:
```bash
bash training/finetune_llama-2-7b-32k-mqa.sh
```

4. For Llama-2-7B-32K on BookSum dataset:
```bash
bash training/finetune_llama-2-7b-32k-booksum.sh
```

During training, checkpoints are periodically saved to the `model_ckpts` directory at the specified intervals.

Sources: [README.md:133-139](), [README.md:201-205](), [docs/GPT-NeoXT-Chat-Base-20B.md:109-117]()

### 8-bit Adam Optimization (Optional)

To reduce memory usage during training, you can optionally use 8-bit Adam by installing the `bitsandbytes` package:

```bash
pip install bitsandbytes
```

The training scripts will automatically detect and use 8-bit Adam if available.

Sources: [README.md:193-195](), [docs/GPT-NeoXT-Chat-Base-20B.md:101-107]()

### Converting Trained Weights

After fine-tuning, the trained weights need to be converted to Hugging Face format for inference:

For GPT-NeoX based models:
```bash
python tools/convert_to_hf_gptneox.py \
    --config-name EleutherAI/pythia-6.9b-deduped \
    --ckpt-path model_ckpts/Pythia-Chat-Base-7B/checkpoint_100 \
    --save-path huggingface_models/Pythia-Chat-Base-7B \
    --n-stages 4 \
    --n-layer-per-stage 8 \
    --fp16
```

For Llama-based models:
```bash
python tools/convert_to_hf_llama.py \
    --config-name togethercomputer/Llama-2-7B-32K-beta \
    --ckpt-path model_ckpts/llama-2-7b-32k-mqa/checkpoint_10 \
    --save-path huggingface_models/llama-2-7b-32k-mqa \
    --n-stages 4 \
    --n-layer-per-stage 8 \
    --fp16
```

Sources: [README.md:151-162](), [README.md:212-225](), [docs/GPT-NeoXT-Chat-Base-20B.md:129-152]()

## Low-Rank Adaptation (LoRA)

While the repository doesn't explicitly mention LoRA in the provided files, this section can serve as a placeholder for parameter-efficient fine-tuning approaches that might be added in the future.

Low-Rank Adaptation (LoRA) is a parameter-efficient fine-tuning technique that significantly reduces the number of trainable parameters by adding small, trainable rank decomposition matrices to existing weights in the network.

## Model-Specific Configurations

### GPT-NeoXT-Chat-Base-20B Configuration

For fine-tuning the 20B parameter model, the default configuration uses:
- Pipeline-parallel degree: 8
- Data-parallel degree: 1
- Total GPUs required: 8
- 6 layers per GPU in the pipeline

Sources: [docs/GPT-NeoXT-Chat-Base-20B.md:117-119]()

### Pythia-Chat-Base-7B Configuration

For fine-tuning the 7B parameter model, the default configuration uses:
- Pipeline-parallel degree: 4
- Data-parallel degree: 2
- Total GPUs required: 8
- 8 layers per GPU in the pipeline

Sources: [docs/GPT-NeoXT-Chat-Base-20B.md:123-124]()

### Llama-2-7B-32K Configuration

The Llama model can be fine-tuned on different datasets for specific tasks:
- Multi-document natural questions dataset (MQA)
- BookSum dataset (for summarization tasks)

Each dataset requires specific prompt formatting that is handled by the respective fine-tuning scripts.

Sources: [README.md:112-139]()

## Monitoring and Logging

OpenChatKit provides multiple options for monitoring training progress:

1. Default: Simple loss printing to console
2. Loguru: File-based logging with `--train-log-backend loguru`
3. Weights & Biases: Web-based experiment tracking with `--train-log-backend wandb`

To use Weights & Biases:
```bash
wandb login
# Add --train-log-backend wandb to your training script
```

Sources: [README.md:261-277](), [docs/GPT-NeoXT-Chat-Base-20B.md:189-206]()

## Fine-tuning Code Architecture

```mermaid
flowchart TD
    subgraph "Fine-tuning Components"
        TrainingScript["dist_clm_train.py\n(Main training script)"]
        
        subgraph "Model Components"
            GPTNeoXModules["hf_gptneox_modules.py\n(GPT-NeoX architecture)"]
            LlamaModules["llama_modules.py\n(Llama architecture)"]
        end
        
        subgraph "Data Components"
            StreamDataset["StreamDataset\n(Single dataset loading)"]
            StreamDatasetList["StreamDatasetList\n(Multiple dataset loading)"]
        end
        
        subgraph "Training Utilities"
            Checkpointing["save_checkpoint()/load_checkpoint()"]
            EventReporting["EventReporter\n(Training metrics)"]
            UploadManager["UploadManager\n(S3 upload)"]
        end
    end
    
    TrainingScript --> GPTNeoXModules
    TrainingScript --> LlamaModules
    TrainingScript --> StreamDatasetList
    StreamDatasetList --> StreamDataset
    TrainingScript --> Checkpointing
    TrainingScript --> EventReporting
    Checkpointing --> UploadManager
```

Sources: [README.md:133-139](), [README.md:201-205](), [docs/GPT-NeoXT-Chat-Base-20B.md:109-117]()

## Testing After Fine-tuning

After converting the model, you can test it using the provided command-line interface:

```bash
python inference/bot.py --model ./huggingface_models/your-model-name
```

This interactive shell allows you to interact with your fine-tuned model and evaluate its performance.

Sources: [README.md:235-242](), [docs/GPT-NeoXT-Chat-Base-20B.md:159-185]()

---

# Page: Utilities

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/README.md](tools/README.md)
- [tools/benchmark_input.json](tools/benchmark_input.json)
- [tools/model_load_benchmark.py](tools/model_load_benchmark.py)
- [training/utils/dist_checkpoint_utils.py](training/utils/dist_checkpoint_utils.py)
- [training/utils/upload_manager.py](training/utils/upload_manager.py)

</details>



## Purpose and Scope

This page documents the supporting utilities and tools in OpenChatKit that facilitate the training, checkpointing, and benchmark processes. These utilities provide essential functionality for managing model checkpoints, uploading trained models to cloud storage, and evaluating model performance. For information about the training system itself, see [Training System](#2), and for information about data preparation, see [Data Preparation](#6.2).

## Checkpoint Management Utilities

OpenChatKit includes utilities for managing model checkpoints in distributed training environments and handling the upload of these checkpoints to cloud storage.

### Distributed Checkpoint Utilities

The distributed checkpoint utilities provide functions for saving and loading model checkpoints in a distributed training environment. These utilities handle the serialization of model parameters, optimizer states, and scheduler states across multiple nodes.

```mermaid
flowchart TD
    subgraph "Distributed Training Pipeline"
        DistTrain["dist_clm_train.py"]
    end

    subgraph "Checkpoint Utilities"
        SaveCP["save_checkpoint()"]
        LoadCP["load_checkpoint()"]
        SaveDL["save_stream_dataloader_state_dict()"]
        LoadDL["load_stream_dataloader_state_dict()"]
    end

    subgraph "Checkpoint Files"
        ModelState["Model State Dict\n(prank_{rank}_checkpoint.pt)"]
        OptState["Optimizer State Dict\n(prank_{rank}_optimizer.pt)"]
        SchState["Scheduler State Dict\n(prank_{rank}_scheduler.pt)"]
        DLState["Dataloader State Dict\n(dataset_state_dict.pt)"]
        Meta["Metadata\n(meta.json)"]
        Latest["Latest Step\n(latest)"]
    end

    DistTrain --> SaveCP
    DistTrain --> LoadCP
    DistTrain --> SaveDL
    DistTrain --> LoadDL

    SaveCP --> ModelState
    SaveCP --> OptState
    SaveCP --> SchState
    SaveCP --> Meta
    SaveCP --> Latest

    LoadCP --> DistTrain
    ModelState --> LoadCP
    OptState --> LoadCP
    SchState --> LoadCP
    Meta --> LoadCP
    Latest --> LoadCP

    SaveDL --> DLState
    DLState --> LoadDL
    LoadDL --> DistTrain
```

The `save_checkpoint()` function ([training/utils/dist_checkpoint_utils.py:64-104]()) saves the model state, optimizer state, and scheduler state to separate files in a directory named by the current training step. It also saves a metadata file and updates a 'latest' file to point to the most recent checkpoint.

The `load_checkpoint()` function ([training/utils/dist_checkpoint_utils.py:11-62]()) loads the most recent checkpoint by reading the 'latest' file and loading the corresponding model, optimizer, and scheduler states.

Additional functions are provided for saving and loading the state of the data loader, which is especially important for resuming training from a checkpoint.

Sources: [training/utils/dist_checkpoint_utils.py]()

### Upload Manager

The Upload Manager is a utility for uploading model checkpoints to an S3-compatible storage service. It provides a thread-based approach to upload checkpoints in the background while training continues.

```mermaid
flowchart TD
    subgraph "Upload Manager System"
        UM["UploadManager Class"]
        EventReporter["EventReporter"]
        ThreadExec["ThreadPoolExecutor"]
    end

    subgraph "AWS S3 Client"
        S3Client["boto3 S3 Client"]
        S3Upload["upload_file()"]
    end

    subgraph "Checkpoint Directory"
        CheckpointDir["Local Checkpoint Files"]
        TarArchive["Compressed .tar.zst Archive"]
    end

    subgraph "S3 Storage"
        S3Bucket["S3 Bucket"]
        S3Prefix["Key Prefix"]
    end

    UM --> ThreadExec
    UM --> EventReporter
    UM --> |"add_task()"| CheckpointDir
    CheckpointDir --> |"tar + zstd compression"| TarArchive
    TarArchive --> S3Upload
    S3Client --> S3Upload
    S3Upload --> S3Bucket
    S3Bucket --> S3Prefix
    EventReporter --> |"Report upload completion"| EventReporting["Event Reporting System"]
```

The `UploadManager` class ([training/utils/upload_manager.py:11-183]()) is initialized with AWS credentials and configuration. It provides methods to:

- `add_task()` ([training/utils/upload_manager.py:43-56]()): Schedule a checkpoint directory to be uploaded to S3
- `wait()` ([training/utils/upload_manager.py:58-61]()): Wait for all upload tasks to complete
- `_execute_task()` ([training/utils/upload_manager.py:81-182]()): Internal method that compresses the checkpoint directory and uploads it to S3

The Upload Manager also integrates with the Event Reporting system to report upload completion events.

Helper functions `add_aws_arguments()` ([training/utils/upload_manager.py:184-189]()) and `aws_process_args()` ([training/utils/upload_manager.py:191-206]()) are provided to simplify command-line argument handling for AWS credentials.

Sources: [training/utils/upload_manager.py]()

## Model Benchmarking Tools

OpenChatKit includes a model load benchmark tool for evaluating the performance characteristics of loading and running inference with different models.

### Model Load Benchmark Tool

The Model Load Benchmark Tool measures various performance metrics related to model loading and inference. It provides valuable information for understanding the resource requirements and performance characteristics of different models.

```mermaid
flowchart TD
    subgraph "Input"
        InputJSON["Model Paths JSON"]
    end

    subgraph "Model Load Benchmark"
        Benchmark["benchmark() Function"]
        TimeMeasurement["Time Measurement"]
        MemoryMeasurement["Memory Measurement"]
    end

    subgraph "Benchmark Stages"
        TokenizerDownload["Tokenizer Download"]
        TokenizerLoad["Tokenizer Load"]
        ModelDownload["Model Download"]
        ModelLoadRAM["Model Load to RAM"]
        ModelLoadGPU["Model Transfer to GPU"]
        ColdInference["Cold Inference"]
        WarmInference["Warm Inference"]
    end

    subgraph "Output"
        ResultsJSON["Benchmark Results JSON"]
        Metrics["Performance Metrics"]
    end

    InputJSON --> Benchmark
    Benchmark --> TimeMeasurement
    Benchmark --> MemoryMeasurement
    
    TimeMeasurement --> TokenizerDownload
    TimeMeasurement --> TokenizerLoad
    TimeMeasurement --> ModelDownload
    TimeMeasurement --> ModelLoadRAM
    TimeMeasurement --> ModelLoadGPU
    TimeMeasurement --> ColdInference
    TimeMeasurement --> WarmInference
    
    MemoryMeasurement --> |"RAM Usage"| ModelLoadRAM
    MemoryMeasurement --> |"GPU Memory"| ModelLoadGPU
    
    TokenizerDownload --> Metrics
    TokenizerLoad --> Metrics
    ModelDownload --> Metrics
    ModelLoadRAM --> Metrics
    ModelLoadGPU --> Metrics
    ColdInference --> Metrics
    WarmInference --> Metrics
    
    Metrics --> ResultsJSON
```

The benchmark tool ([tools/model_load_benchmark.py]()) measures:

1. Tokenizer download and load time
2. Model download and load time
3. Memory usage in RAM and GPU
4. Cold-start inference time
5. Warm-start inference time (average of multiple runs)

The tool takes a JSON input file ([tools/benchmark_input.json]()) specifying the models to benchmark and produces a JSON output file with detailed performance metrics.

Example usage:
```
python3 model_load_benchmark.py -i benchmark_input.json -o benchmark_results.json -d cuda:0
```

Key performance metrics captured:
- `tokenizer_download_sec`: Time to download tokenizer data
- `tokenizer_load_sec`: Time to load tokenizer
- `model_download_sec`: Time to download model
- `model_load_to_ram_sec`: Time to load model into RAM
- `model_main_memory_MB`: RAM memory usage
- `model_transfer_to_gpu_sec`: Time to transfer model to GPU
- `model_gpu_memory_MB`: GPU memory usage
- `inference_sec`: Cold-start inference time
- `inference_warm_sec`: Warm-start inference time
- `total_sec`: Total time for all operations

Sources: [tools/model_load_benchmark.py](), [tools/benchmark_input.json](), [tools/README.md]()

## Integration with Training and Inference Systems

The utility systems are integral to the overall operation of OpenChatKit, supporting both the training and inference workflows.

```mermaid
flowchart LR
    subgraph "Training System"
        Training["dist_clm_train.py"]
        DataPipeline["Data Pipeline"]
    end

    subgraph "Utilities"
        CheckpointUtils["Checkpoint Utilities"]
        UploadUtils["Upload Manager"]
        BenchmarkUtils["Model Benchmark"]
    end

    subgraph "Inference System"
        Inference["Inference System"]
        ModelLoading["Model Loading"]
    end

    subgraph "Storage"
        LocalFS["Local File System"]
        S3Storage["S3 Storage"]
    end

    Training --> |"Save checkpoints"| CheckpointUtils
    CheckpointUtils --> |"Store locally"| LocalFS
    CheckpointUtils --> |"Upload to S3"| UploadUtils
    UploadUtils --> S3Storage
    
    S3Storage --> |"Download models"| ModelLoading
    LocalFS --> |"Load checkpoints"| Training
    
    BenchmarkUtils --> |"Evaluate performance"| ModelLoading
    ModelLoading --> Inference
```

The utilities provide the following key integrations:

1. Checkpoint utilities integrate with the training system to save and load model states
2. Upload Manager integrates with cloud storage to store trained models
3. Benchmark tools help evaluate model loading and inference performance

Sources: [training/utils/dist_checkpoint_utils.py](), [training/utils/upload_manager.py](), [tools/model_load_benchmark.py]()

---

# Page: Event Reporting

# Event Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [training/tasks/data_loaders/data_utils.py](training/tasks/data_loaders/data_utils.py)
- [training/utils/event_report.py](training/utils/event_report.py)

</details>



## Purpose and Scope

The Event Reporting system in OpenChatKit provides a mechanism for tracking, logging, and reporting various events that occur during model training and fine-tuning processes. This system enables monitoring of training progress, recording checkpoints, tracking errors, and capturing important metrics for analysis.

This document covers the event reporting infrastructure, including the `EventReporter` class, supported event types, event data structure, and integration with the training pipeline. For information about the training system itself, see [Training System](#2).

Sources: [training/utils/event_report.py:1-5]()

## Architecture Overview

The Event Reporting system is designed as a supporting component that integrates with the core training pipeline. It provides a REST-based mechanism to report events to an external service for monitoring and tracking purposes.

```mermaid
flowchart TB
    subgraph "OpenChatKit Training System"
        Training["Training Pipeline"]
        Checkpointing["Checkpointing System"]
        DataLoader["Data Loading System"]
    end
    
    subgraph "Event Reporting"
        EventReporter["EventReporter Class"]
        CLITool["Command-Line Tool"]
    end
    
    subgraph "External Systems"
        RESTService["Event Logging REST Service"]
    end
    
    Training -->|"Emits events"| EventReporter
    Checkpointing -->|"Reports checkpoints"| EventReporter
    DataLoader -->|"Reports data metrics"| EventReporter
    CLITool -->|"Manual event reporting"| EventReporter
    EventReporter -->|"POST /v1/privlieged/{object_type}/{job_id}/event"| RESTService
```

**Diagram: Event Reporting System Integration**

Sources: [training/utils/event_report.py:28-187]()

## The EventReporter Class

The core of the Event Reporting system is the `EventReporter` class, which handles the creation and submission of event data to an external REST service.

```mermaid
classDiagram
    class EventReporter {
        +String host
        +String auth_token
        +String job_id
        +EVENT_TYPE_JOB_START
        +EVENT_TYPE_MODEL_DOWNLOAD_COMPLETE
        +EVENT_TYPE_TRAINING_DATA_DOWNLOAD_COMPLETE
        +EVENT_TYPE_TRAINING_START
        +EVENT_TYPE_CHECKPOINT_SAVE
        +EVENT_TYPE_EPOCH_COMPLETE
        +EVENT_TYPE_TRAINING_COMPLETE
        +EVENT_TYPE_JOB_COMPLETE
        +EVENT_TYPE_JOB_ERROR
        +LEVEL_INFO
        +LEVEL_WARNING
        +LEVEL_ERROR
        +OBJECT_FINE_TUNE
        +is_enabled()
        +report(object, message, event_type, level, checkpoint_path, model_path, param_count, token_count, requires_is_enabled)
    }
```

**Diagram: EventReporter Class Structure**

Sources: [training/utils/event_report.py:28-187]()

### Initialization

The `EventReporter` is initialized with the following parameters:

- `host`: The URL of the event logging REST service
- `auth_token`: Bearer authorization token for authentication
- `job_id`: Identifier for the current job

```python
event_reporter = EventReporter(
    host="https://api.example.com",
    auth_token="your_auth_token",
    job_id="ft_job_123456"
)
```

Sources: [training/utils/event_report.py:75-78]()

### Checking if Reporting is Enabled

The `is_enabled()` method determines whether event reporting is active based on the presence of required configuration:

```python
if event_reporter.is_enabled():
    # Reporting is enabled
else:
    # Reporting is disabled
```

Sources: [training/utils/event_report.py:80-93]()

## Event Types and Levels

The Event Reporting system supports various event types and levels to categorize different occurrences during training.

### Event Types

| Event Type | Description |
|------------|-------------|
| `JOB_START` | Indicates the start of a fine-tuning job |
| `MODEL_DOWNLOAD_COMPLETE` | Base model has been successfully downloaded |
| `TRAINING_DATA_DOWNLOAD_COMPLETE` | Training data has been successfully downloaded |
| `TRAINING_START` | Training process has started |
| `CHECKPOINT_SAVE` | A model checkpoint has been saved |
| `EPOCH_COMPLETE` | An epoch of training has completed |
| `TRAINING_COMPLETE` | Training process has completed |
| `JOB_COMPLETE` | Fine-tuning job has completed successfully |
| `JOB_ERROR` | An error occurred during the fine-tuning job |

Sources: [training/utils/event_report.py:31-50]()

### Event Levels

| Level | Description |
|-------|-------------|
| `Info` | Informational events (default) |
| `Warning` | Warning events that may require attention |
| `Error` | Error events that indicate failures |

Sources: [training/utils/event_report.py:54-62]()

## Event Data Structure

Events reported to the REST service have a specific JSON format with the following fields:

```mermaid
erDiagram
    EVENT {
        string object
        int created_at
        string level
        string message
        string type
        int param_count
        int token_count
        string checkpoint_path
        string model_path
    }
```

**Diagram: Event Data Structure**

Sources: [training/utils/event_report.py:160-174]()

### Required Fields

- `object`: The object type (currently only "fine-tune" is supported)
- `created_at`: Timestamp when the event was created
- `level`: Event level (Info, Warning, or Error)
- `message`: Description of the event
- `type`: Event type (from the supported event types)

### Optional Fields

- `param_count`: Number of model parameters
- `token_count`: Number of tokens in the training data
- `checkpoint_path`: Path to a saved checkpoint
- `model_path`: Path to a saved model

Sources: [training/utils/event_report.py:160-175]()

## Reporting Events

The `report` method is used to send event data to the REST service. The method performs validation on the input parameters and formats the event data as JSON before sending it via HTTP POST.

```mermaid
sequenceDiagram
    participant Training as "Training Process"
    participant EventReporter
    participant RESTService as "REST Service"
    
    Training->>EventReporter: report(object, message, event_type, ...)
    EventReporter->>EventReporter: Validate parameters
    EventReporter->>EventReporter: Format event as JSON
    EventReporter->>RESTService: POST /v1/privlieged/{object_type}/{job_id}/event
    RESTService-->>EventReporter: Response (200 OK or error)
    EventReporter-->>Training: Success or error
```

**Diagram: Event Reporting Process**

Sources: [training/utils/event_report.py:114-186]()

### Example Usage

```python
# Report training start
event_reporter.report(
    object=EventReporter.OBJECT_FINE_TUNE,
    message="Training started with batch size 32",
    event_type=EventReporter.EVENT_TYPE_TRAINING_START,
    level=EventReporter.LEVEL_INFO,
    param_count=1300000000,  # 1.3B parameters
    token_count=10000000     # 10M tokens
)

# Report checkpoint save
event_reporter.report(
    object=EventReporter.OBJECT_FINE_TUNE,
    message="Checkpoint saved at step 1000",
    event_type=EventReporter.EVENT_TYPE_CHECKPOINT_SAVE,
    checkpoint_path="s3://bucket/checkpoints/step_1000/"
)
```

Sources: [training/utils/event_report.py:114-186]()

## Command-Line Interface

The Event Reporting system also includes a command-line interface for manual event reporting, which can be useful for testing or integrating with shell scripts.

```bash
python event_report.py \
    --event-host https://api.example.com \
    --auth-token your_auth_token \
    --job-id ft_job_123456 \
    --object fine-tune \
    --message "Training complete" \
    --event-type TRAINING_COMPLETE \
    --param-count 1300000000 \
    --token-count 10000000
```

Sources: [training/utils/event_report.py:195-270]()

## Integration with the Training Pipeline

The Event Reporting system is designed to be integrated with the OpenChatKit training pipeline to report progress and metrics during training. In particular, it can report:

1. Job start and completion events
2. Training data statistics (token counts)
3. Model details (parameter counts)
4. Checkpoint saving events
5. Training progress (epoch completion)
6. Errors during training

```mermaid
flowchart TD
    subgraph "Training Pipeline"
        start["Training Start"]
        dataLoad["Load Training Data"]
        modelLoad["Load Model"]
        training["Training Loop"]
        saveCheckpoint["Save Checkpoint"]
        endTraining["Training Complete"]
    end
    
    subgraph "EventReporter"
        reporter["EventReporter Instance"]
    end
    
    start -->|"JOB_START"| reporter
    dataLoad -->|"TRAINING_DATA_DOWNLOAD_COMPLETE\n(token_count)"| reporter
    modelLoad -->|"MODEL_DOWNLOAD_COMPLETE\n(param_count)"| reporter
    training -->|"TRAINING_START"| reporter
    saveCheckpoint -->|"CHECKPOINT_SAVE\n(checkpoint_path)"| reporter
    training -->|"EPOCH_COMPLETE"| reporter
    endTraining -->|"TRAINING_COMPLETE\n(model_path)"| reporter
    endTraining -->|"JOB_COMPLETE"| reporter
```

**Diagram: Integration with Training Pipeline**

Sources: [training/utils/event_report.py:31-39](), [training/tasks/data_loaders/data_utils.py:283-326]()

### Data Metrics Reporting

The training system can use the `EventReporter` to report data-related metrics, such as token counts from the dataset. The `StreamDatasetList` class in `data_utils.py` provides methods like `get_dataset_token_count()` and `get_dataset_example_count()` that can be used to gather this information.

```python
# Example of reporting token count
token_count = stream_dataset.get_dataset_token_count()
event_reporter.report(
    object=EventReporter.OBJECT_FINE_TUNE,
    message=f"Loaded dataset with {token_count} tokens",
    event_type=EventReporter.EVENT_TYPE_TRAINING_DATA_DOWNLOAD_COMPLETE,
    token_count=token_count
)
```

Sources: [training/tasks/data_loaders/data_utils.py:283-326]()

## Adding Event Reporter Arguments to Scripts

The `add_entry_reporter_arguments()` function provides a convenient way to add event reporting parameters to argument parsers in training scripts:

```python
import argparse
from training.utils.event_report import add_entry_reporter_arguments, EventReporter

parser = argparse.ArgumentParser()
add_entry_reporter_arguments(parser)
# Add other arguments...
args = parser.parse_args()

event_reporter = EventReporter(
    host=args.event_host,
    auth_token=args.event_auth_token,
    job_id="job_123"
)
```

Sources: [training/utils/event_report.py:188-193]()

## Summary

The Event Reporting system in OpenChatKit provides a flexible and extensible way to track and report events during model training and fine-tuning. By integrating with the training pipeline, it enables monitoring of progress, recording of important metrics, and tracking of errors. The system can be used both programmatically and via a command-line interface, making it versatile for various use cases.

---

# Page: Data Preparation

# Data Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/OIG/prepare.py](data/OIG/prepare.py)
- [data/prepare_data.py](data/prepare_data.py)

</details>



This document covers the utilities and workflows for preparing and managing datasets in OpenChatKit for fine-tuning language models. The preparation utilities help users obtain datasets from various sources, including GitHub repositories, Hugging Face datasets, S3 storage, and HTTP URLs.

## Overview

The data preparation system in OpenChatKit is designed to simplify the process of obtaining and preparing datasets for training and fine-tuning language models. The central component is the `prepare_data` utility, which provides a unified interface for downloading and processing data from different sources.

```mermaid
flowchart TD
    subgraph "Data Sources"
        GitRepo["GitHub Repository"]
        HFDataset["Hugging Face Dataset"]
        S3Data["S3/R2 Storage"]
        HTTPUrl["HTTP/HTTPS URL"]
        LocalFile["Local File"]
    end

    subgraph "prepare_data Utility"
        PrepareFunc["prepare_data()"]
    end

    subgraph "Destination"
        DestDir["Destination Directory"]
        ExtractGZ["Extract .gz files"]
        TrainReady["Training-Ready Data"]
    end

    GitRepo --> PrepareFunc
    HFDataset --> PrepareFunc
    S3Data --> PrepareFunc
    HTTPUrl --> PrepareFunc
    LocalFile --> PrepareFunc
    
    PrepareFunc --> DestDir
    DestDir --> ExtractGZ
    ExtractGZ --> TrainReady
```

Sources: [data/prepare_data.py:218-251]()

## The prepare_data Utility

The `prepare_data` function is the core utility for data preparation in OpenChatKit. It handles downloading and processing data from various sources and placing it in a specified destination directory.

### Function Signature

```python
prepare_data(data_source, destination_dir, access_key_id=None, secret_access_key=None, debug=False)
```

The function takes the following parameters:
- `data_source`: The source of the data (URL, file path, etc.)
- `destination_dir`: The directory where the data should be stored
- `access_key_id`: AWS access key ID for S3 access (optional)
- `secret_access_key`: AWS secret access key for S3 access (optional)
- `debug`: Flag to enable debug mode (optional)

### Decision Flow

The utility analyzes the `data_source` parameter and decides the appropriate method to obtain the data:

```mermaid
flowchart TD
    Start["prepare_data()"] --> CreateDir["Create destination directory"]
    CreateDir --> CheckSource{"Check data_source type"}
    
    CheckSource -- "is_file()" --> CopyLocal["Copy local file\ncopyfile()"]
    CheckSource -- "is_github_repo_url() or\nis_huggingface_git_url()" --> CloneGit["Clone git repository\nclone_git_repo()"]
    CheckSource -- "is_s3_url()" --> DownloadS3["Download from S3/R2\ndownload_from_s3()"]
    CheckSource -- "startswith('http')" --> DownloadHTTP["Download from HTTP\ndownload_from_url()"]
    CheckSource -- "else" --> Error["Invalid data source error"]
    
    CopyLocal & CloneGit & DownloadS3 & DownloadHTTP --> ExtractGZ["Extract .gz files if present"]
    Error --> Exit["Exit with error"]
    ExtractGZ --> Done["Data prepared"]
```

Sources: [data/prepare_data.py:218-251]()

## Supported Data Sources

The `prepare_data` utility supports multiple types of data sources, each handled by specialized functions within the utility.

### GitHub and Hugging Face Repositories

The utility can clone data from GitHub repositories and Hugging Face dataset repositories using Git LFS for large files.

```mermaid
flowchart TD
    PrepareData["prepare_data()"] --> GitCheck{"is_github_repo_url() or\nis_huggingface_git_url()"}
    GitCheck -- "Yes" --> CheckGitLFS{"Check if git-lfs\nis installed"}
    CheckGitLFS -- "No" --> InstallLFS["Install git-lfs"]
    CheckGitLFS -- "Yes" --> CloneRepo["Clone repository with\ngit lfs support"]
    InstallLFS --> CloneRepo
    CloneRepo --> ExtractGZ["Extract .gz files if present"]
    
    GitCheck -- "No" --> OtherSources["Check other sources"]
```

Sources: [data/prepare_data.py:16-106]()

### S3 and R2 Storage

The utility can download data from S3 or Cloudflare R2 storage services.

```mermaid
flowchart TD
    PrepareData["prepare_data()"] --> S3Check{"is_s3_url()"}
    S3Check -- "Yes" --> ParseURL["Parse S3 URL components"]
    ParseURL --> CreateS3Client["Create S3 client with\nAWS credentials"]
    CreateS3Client --> CheckIfDirectory{"URL ends with '/'?"}
    
    CheckIfDirectory -- "Yes" --> DownloadDir["Download all files in prefix"]
    CheckIfDirectory -- "No" --> DownloadFile["Download single file"]
    
    DownloadDir & DownloadFile --> ExtractGZ["Extract .gz files if present"]
    
    S3Check -- "No" --> OtherSources["Check other sources"]
```

Sources: [data/prepare_data.py:110-183]()

### HTTP/HTTPS URLs

The utility can download data from HTTP or HTTPS URLs.

```mermaid
flowchart TD
    PrepareData["prepare_data()"] --> URLCheck{"URL starts with\nhttp:// or https://"}
    URLCheck -- "Yes" --> ParseURL["Parse URL for filename"]
    ParseURL --> DownloadFile["Download file using requests"]
    DownloadFile --> ExtractGZ["Extract .gz files if present"]
    
    URLCheck -- "No" --> OtherSources["Check other sources"]
```

Sources: [data/prepare_data.py:185-214]()

### Local Files

The utility can copy data from local files to the destination directory.

```mermaid
flowchart TD
    PrepareData["prepare_data()"] --> FileCheck{"os.path.isfile(data_source)"}
    FileCheck -- "Yes" --> CopyFile["Copy file to destination"]
    CopyFile --> ExtractGZ["Extract .gz files if present"]
    
    FileCheck -- "No" --> OtherSources["Check other sources"]
```

Sources: [data/prepare_data.py:228-231]()

## Example Usage

### Command Line Interface

The utility can be used directly from the command line:

```bash
python data/prepare_data.py --data-source <source> --dest <destination_directory>
```

Optional arguments:
- `--access-key-id`: AWS access key ID
- `--secret-access-key`: AWS secret access key
- `--debug`: Enable debug mode

Sources: [data/prepare_data.py:253-266]()

### Programmatic Usage

The utility can also be imported and used programmatically:

```python
from prepare_data import prepare_data

prepare_data("https://huggingface.co/datasets/laion/OIG", "./data/OIG/files")
```

### Preparing the OIG Dataset

OpenChatKit includes a specific script for preparing the OIG dataset:

```mermaid
flowchart LR
    OIGPrepare["data/OIG/prepare.py"] --> ImportPrepare["Import prepare_data()"]
    ImportPrepare --> SetDestDir["Set destination directory"]
    SetDestDir --> PrepareOIG["prepare_data('https://huggingface.co/datasets/laion/OIG', dest_dir)"]
    PrepareOIG --> DataReady["OIG Dataset Ready"]
```

Sources: [data/OIG/prepare.py:1-12]()

## Best Practices

1. **Git LFS Support**: Ensure Git LFS is installed when working with GitHub or Hugging Face repositories, as many datasets use LFS for large files.

2. **S3 Credentials**: When downloading from S3 or R2, you can either pass credentials directly to the function or set the appropriate environment variables (`AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_SESSION_TOKEN`).

3. **Handling Compression**: The utility automatically extracts gzipped files in the destination directory after downloading.

4. **Error Handling**: The utility provides detailed error messages for common issues, such as missing credentials or connection problems.

## Summary

The data preparation system in OpenChatKit provides a unified interface for obtaining datasets from various sources. By using the `prepare_data` utility, users can easily prepare datasets for training and fine-tuning language models, with support for GitHub repositories, Hugging Face datasets, S3 storage, HTTP URLs, and local files.

Sources: [data/prepare_data.py:1-267](), [data/OIG/prepare.py:1-12]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [LICENSE](LICENSE)

</details>



This document provides guidelines for contributing to the OpenChatKit project. It covers the process of submitting bug reports, feature requests, code contributions, and the overall development workflow. For information about specific technical components of the system, please refer to the corresponding sections of this wiki, such as the [Training System](#2) or [Inference System](#3).

## Code of Conduct

All contributors to OpenChatKit are expected to be respectful, inclusive, and considerate when interacting with other community members. Our goal is to maintain a welcoming environment for everyone, regardless of background or experience level.

## Licensing Information

OpenChatKit uses a dual licensing structure:

- **Main Repository**: Licensed under the Apache License 2.0
- **Training Code**: Licensed under the MIT License

By contributing to OpenChatKit, you agree that your contributions will be licensed under the same license as the files you are modifying.

Sources: [LICENSE:1-201](), [LICENSE:203-223]()

## How to Contribute

There are several ways to contribute to OpenChatKit:

### Reporting Bugs

If you encounter a bug or issue while using OpenChatKit, please submit a bug report through GitHub's issue tracker. When filing a bug report, be sure to include:

- A clear description of the issue
- Steps to reproduce the problem
- Expected vs. actual behavior
- System information (OS, hardware, etc.)
- Any relevant logs or error messages

Sources: [.github/ISSUE_TEMPLATE/bug_report.md:10-38]()

### Suggesting Features

If you have ideas for new features or improvements to existing functionality, you can submit a feature request. When suggesting a feature, include:

- A clear description of the proposed feature
- The problem it aims to solve
- Any alternative solutions you've considered
- Any additional context or examples that might help

Sources: [.github/ISSUE_TEMPLATE/feature_request.md:10-20]()

### Code Contributions

Direct code contributions are welcome through pull requests. The following diagram illustrates the contribution workflow:

```mermaid
flowchart TD
    subgraph "Preparation"
        A["Fork Repository"] --> B["Clone Locally"]
        B --> C["Set Up Environment"]
    end

    subgraph "Development"
        C --> D["Create Branch"]
        D --> E["Make Changes"]
        E --> F["Write Tests"]
        F --> G["Run Tests"]
        G -->|"Tests Pass"| H["Commit Changes"]
        G -->|"Tests Fail"| E
        H --> I["Push to Fork"]
    end

    subgraph "Submission"
        I --> J["Create Pull Request"]
        J --> K["Code Review"]
        K -->|"Changes Requested"| E
        K -->|"Approved"| L["Merge to Main"]
    end
```

## Development Workflow

### Setting Up the Development Environment

The diagram below shows the relationship between the main components you'll be working with when developing for OpenChatKit:

```mermaid
graph TD
    subgraph "OpenChatKit Components"
        Training["Training System"]
        Inference["Inference System"]
        Models["Model Management"]
        Data["Data Management"]
        Utils["Utilities"]
    end
    
    subgraph "Development Tools"
        IDE["Code Editor/IDE"]
        Git["Git Version Control"]
        CI["GitHub Actions CI"]
        PyEnv["Python Environment"]
    end
    
    subgraph "Contribution Process"
        Issue["GitHub Issues"]
        PR["Pull Requests"]
        Review["Code Reviews"]
        Merge["Merge to Main Branch"]
    end
    
    Developer["Developer"] --> IDE
    IDE --> Git
    Git --> PR
    PR --> CI
    CI --> Review
    Review --> Merge
    Issue --> Developer
    
    Developer -.-> Training & Inference & Models & Data & Utils
```

To set up your development environment:

1. Fork the OpenChatKit repository on GitHub
2. Clone your fork to your local machine
3. Install the required dependencies
4. Set up the upstream remote to keep your fork in sync with the main repository

### Making Changes

1. Create a new branch for your changes:
   ```
   git checkout -b feature/your-feature-name
   ```

2. Make your changes, following the project's coding style and conventions

3. Add comprehensive tests for your changes

4. Run the existing test suite to ensure you haven't broken anything

### Pull Request Process

When you're ready to submit your changes:

1. Push your changes to your fork
2. Create a pull request against the main OpenChatKit repository
3. Fill in the pull request template with all relevant information
4. Wait for code review and address any feedback

The diagram below illustrates how contributions fit into the broader OpenChatKit system architecture:

```mermaid
flowchart TD
    subgraph "Core Components"
        Training["dist_clm_train.py"]
        Inference["bot.py"]
        DataUtils["data_utils.py"]
        ModelModules["hf_gptneox_modules.py / llama_modules.py"]
    end
    
    subgraph "Contribution Areas"
        TrainingContrib["Training System Enhancements"]
        InferenceContrib["Inference System Improvements"]
        ModelContrib["New Model Architectures"]
        DataContrib["Data Processing Improvements"]
        DocContrib["Documentation"]
        TestContrib["Test Coverage"]
    end
    
    TrainingContrib --> Training
    InferenceContrib --> Inference
    ModelContrib --> ModelModules
    DataContrib --> DataUtils
    DocContrib --> All[("All Components")]
    TestContrib --> All
    
    subgraph "Process Flow"
        Issue["GitHub Issue"] --> Implementation["Code Implementation"]
        Implementation --> Tests["Test Code"]
        Tests --> PR["Pull Request"]
        PR --> Review["Code Review"]
        Review --> Merge["Merge to Main"]
    end
```

## Documentation Standards

Good documentation is essential for OpenChatKit. When contributing:

1. Use clear, concise language
2. Document all public functions, classes, and methods
3. Update relevant documentation when changing code
4. Add examples where appropriate

## Testing Guidelines

OpenChatKit values thorough testing:

1. Write tests for all new features and bug fixes
2. Ensure existing tests pass with your changes
3. Include both unit tests and integration tests where appropriate

## Best Practices for Contributions

| Type of Contribution | Best Practices |
|----------------------|----------------|
| Bug Fixes | Clearly identify the root cause and include a test case that would have caught the bug |
| New Features | Discuss significant features in an issue before implementation |
| Documentation | Follow the existing style and ensure accuracy |
| Performance Improvements | Include benchmarks that demonstrate the improvement |
| Model Contributions | Include evaluation metrics and training details |

## Getting Help

If you have questions or need assistance with your contribution:

1. Check existing documentation
2. Search through open and closed GitHub issues
3. Reach out through the project's communication channels

Remember that OpenChatKit is a complex system with multiple components. The diagrams below should help you understand where your contributions might fit in the broader architecture:

```mermaid
graph TD
    subgraph "Contribution Entry Points"
        A["Bug Report"] --> Issues["GitHub Issues"]
        B["Feature Request"] --> Issues
        C["Documentation"] --> PR["Pull Request"]
        D["Code Change"] --> PR
    end
    
    subgraph "Code Organization"
        E["Training/"] -.-> |"Training System"| E1["dist_clm_train.py"]
        E["Training/"] -.-> E2["data_utils.py"]
        E["Training/"] -.-> E3["tokenizer.py"]
        
        F["Inference/"] -.-> |"Inference System"| F1["bot.py"]
        F["Inference/"] -.-> F2["chatmodel.py"]
        
        G["Models/"] -.-> |"Model Definitions"| G1["hf_gptneox_modules.py"]
        G["Models/"] -.-> G2["llama_modules.py"]
    end
    
    Issues --> PR
    PR --> Review["Code Review"]
    Review --> Merge["Merge to Main"]
```

By following these guidelines, you'll help maintain the quality and sustainability of the OpenChatKit project.