<!-- source: DeepWiki mcp.deepwiki.com · repo togethercomputer/OpenChatKit · page 2 Training System · fetched 2026-12-02 -->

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

