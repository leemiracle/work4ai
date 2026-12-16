<!-- source: DeepWiki mcp.deepwiki.com · repo EleutherAI/gpt-neox · page 1 Overview · fetched 2026-11-18 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/neox_arguments.md](configs/neox_arguments.md)
- [deepy.py](deepy.py)
- [megatron/logging.py](megatron/logging.py)
- [megatron/neox_arguments/arguments.py](megatron/neox_arguments/arguments.py)
- [megatron/neox_arguments/neox_args.py](megatron/neox_arguments/neox_args.py)
- [megatron/training.py](megatron/training.py)
- [megatron/utils.py](megatron/utils.py)

</details>



GPT-NeoX is an open-source framework developed by EleutherAI for training large-scale autoregressive language models on GPUs. It builds upon NVIDIA's Megatron Language Model with optimizations from DeepSpeed to enable efficient distributed training across multiple GPUs and nodes. The framework focuses on scalability, performance, and ease of use for researchers training large language models (LLMs) ranging from billions to trillions of parameters.

This overview provides a technical introduction to the architecture and key components of GPT-NeoX. For specific implementation details, refer to other sections such as [Configuration System](#2), [Model Architecture](#3), [Training System](#4), or [Parallelism and Distributed Training](#5).

## Core Architecture

```mermaid
graph TD
    subgraph "Core Systems"
        Config["NeoXArgs Configuration System"] --> ModelArch["Model Architecture"]
        Config --> Parallel["Parallelism System"]
        Config --> Training["Training Loop"]
        
        ModelArch --> Attention["Attention Mechanisms"]
        ModelArch --> Embeddings["Positional Embeddings"]
        ModelArch --> Activations["Activation Functions"]
        
        Parallel --> ModelParallel["Model Parallelism"]
        Parallel --> PipeParallel["Pipeline Parallelism"]
        Parallel --> DataParallel["Data Parallelism"]
        
        Training --> Optim["Optimizers"]
        Training --> Ckpt["Checkpointing"]
        Training --> Logging["Logging System"]
    end
    
    subgraph "Supporting Systems"
        DataLoad["Data Loading"] --> Training
        TextGen["Text Generation"] --> ModelArch
        Utils["Utilities"] --> Training
        Utils --> Ckpt
        FusedKernels["Fused CUDA Kernels"] --> ModelArch
    end
    
    Tokenizer["Tokenizer"] --> DataLoad
    Tokenizer --> TextGen
```

Sources:
- [README.md:6-18]()
- [megatron/neox_arguments/neox_args.py:55-598]()
- [megatron/training.py:219-232]()

## Entry Points and Execution Flow

GPT-NeoX is launched using `deepy.py`, a wrapper around DeepSpeed's launcher that coordinates distributed training. The execution flow follows these main steps:

```mermaid
flowchart LR
    subgraph "Entry Point"
        deepy["deepy.py"] --> |"parses arguments"| train["train.py"]
        deepy --> |"or executes"| eval["eval.py"]
        deepy --> |"or executes"| generate["generate.py"]
    end
    
    subgraph "Configuration"
        YAML["YAML Configs"] --> |"loaded by"| NeoXArgs["NeoXArgs"]
        CLI["Command Line Args"] --> |"parsed by"| NeoXArgs
    end
    
    NeoXArgs --> |"configures"| pretrain["pretrain()"]
    
    subgraph "Training Loop"
        pretrain --> initialize["initialize_megatron()"]
        pretrain --> build_data["build_data_loaders()"]
        pretrain --> get_model["setup_model_and_optimizer()"]
        pretrain --> train_loop["train()"]
        train_loop --> forward_backward["forward_backward_step()"]
        train_loop --> save["save_checkpoint()"]
    end
```

Sources:
- [deepy.py:1-41]()
- [megatron/training.py:219-352]()
- [README.md:373-393]()

## Configuration System

The core of GPT-NeoX is its configuration system, implemented through the `NeoXArgs` class. This system allows users to control all aspects of model training through YAML configuration files and command-line arguments.

```mermaid
classDiagram
    class NeoXArgs {
        +from_ymls(paths_to_yml_files)
        +consume_deepy_args(input_args)
        +consume_neox_args(overwrite_values, input_args)
        +build_tokenizer()
    }
    
    NeoXArgs --|> NeoXArgsModel
    NeoXArgs --|> NeoXArgsTokenizer
    NeoXArgs --|> NeoXArgsTraining
    NeoXArgs --|> NeoXArgsParallelism
    NeoXArgs --|> NeoXArgsLogging
    NeoXArgs --|> NeoXArgsTextgen
    NeoXArgs --|> NeoXArgsOptimizer
    NeoXArgs --|> NeoXArgsLRScheduler
    NeoXArgs --|> NeoXArgsDeepspeedConfig
    NeoXArgs --|> NeoXArgsDeepspeedRunner
    
    class NeoXArgsModel {
        +precision
        +num_layers
        +hidden_size
        +num_attention_heads
        +seq_length
        +attention_config
    }
    
    class NeoXArgsParallelism {
        +pipe_parallel_size
        +model_parallel_size
        +world_size
    }
    
    class NeoXArgsTraining {
        +train_iters
        +train_batch_size
        +gradient_accumulation_steps
    }
```

Sources:
- [megatron/neox_arguments/neox_args.py:54-599]()
- [megatron/neox_arguments/arguments.py:123-184]()
- [megatron/neox_arguments/arguments.py:222-265]()

## Training Process

The training process in GPT-NeoX is implemented in the `pretrain()` function in `megatron/training.py`, which orchestrates the entire training workflow.

```mermaid
sequenceDiagram
    participant deepy as deepy.py
    participant args as NeoXArgs
    participant megatron as initialize_megatron
    participant dataloader as DataLoaders
    participant model as ModelAndOptimizer
    participant train as Training Loop
    
    deepy->>args: consume_deepy_args()
    args->>megatron: initialize_megatron(neox_args)
    megatron->>dataloader: build_train_valid_test_data_loaders(neox_args)
    megatron->>model: setup_model_and_optimizer(neox_args)
    model->>train: train(model, optimizer, lr_scheduler, train_data_iterator)
    loop Each iteration
        train->>train: get_batch()
        train->>train: forward_step()
        train->>train: backward_step()
        train->>train: optimizer.step()
        train->>train: training_log(iteration)
    end
    train->>train: save_checkpoint()
    train->>train: evaluate_and_print_results()
```

Sources:
- [megatron/training.py:219-352]()
- [megatron/training.py:389-420]()
- [megatron/training.py:597-700]()

## Distributed Training and Parallelism

GPT-NeoX employs three main parallelism techniques to scale training to large models across multiple GPUs and nodes:

```mermaid
graph TD
    subgraph "Distributed Training Architecture"
        DS["DeepSpeed"] --> ZeRO["ZeRO Optimizer"]
        DS --> DP["Data Parallelism"]
        DS --> AC["Activation Checkpointing"]
        
        MPU["Megatron Parallel Utils"] --> MP["Model Parallelism"]
        MPU --> PP["Pipeline Parallelism"]
        MPU --> TP["Tensor Parallelism"]
        
        subgraph "Tensor Parallelism Implementation"
            TP --> CPL["ColumnParallelLinear"]
            TP --> RPL["RowParallelLinear"]
            
            CPL --> |"splits"| OutputDim["Output Dimension across GPUs"]
            RPL --> |"splits"| InputDim["Input Dimension across GPUs"]
            
            CPL --> |"all-gather"| AGOutput["All-Gather for Output"]
            RPL --> |"reduce-scatter"| RSInput["Reduce-Scatter for Input"]
        end
    end
```

Sources:
- [megatron/neox_arguments/neox_args.py:55-98]()
- [README.md:13-14]()
- [README.md:152-195]()

## Data Pipeline

The data pipeline in GPT-NeoX is responsible for loading, tokenizing, and batching data for training:

```mermaid
flowchart TD
    subgraph "Data Processing Pipeline"
        RawData["Raw Text Data"] --> |"processes"| Tokenizer
        Tokenizer --> |"creates"| IndexedDataset["Binary Indexed Dataset"]
        IndexedDataset --> |"loaded by"| GPT2Dataset
        
        subgraph "Dataset Creation"
            build["build_train_valid_test_data_loaders()"] --> |"creates"| TrainDataset
            build --> |"creates"| ValidDataset
            build --> |"creates"| TestDataset
        end
        
        GPT2Dataset --> build
        BlendableDataset --> build
        
        TrainDataset --> |"feeds"| DataLoader
        DataLoader --> |"feeds"| BatchSampler
        BatchSampler --> |"distributes"| DistributedSampler
    end
    
    subgraph "Data in Training Loop"
        DistributedSampler --> |"provides"| Batches
        Batches --> |"processed by"| get_batch["get_batch()"]
        get_batch --> |"used in"| forward_step["forward_step()"]
        forward_step --> |"computes"| Loss
    end
```

Sources:
- [megatron/training.py:245-270]()
- [megatron/training.py:389-420]()
- [megatron/training.py:597-700]()
- [README.md:477-565]()

## Model Architecture

GPT-NeoX implements a Transformer-based architecture with various configurable components:

```mermaid
graph TD
    subgraph "GPT-NeoX Model Architecture"
        Input["Input Tokens"] --> Embed["Embedding Layer"]
        Embed --> |"sequence"| Layers["Transformer Layers"]
        Layers --> LMHead["Language Model Head"]
        LMHead --> Output["Output Logits"]
        
        subgraph "Single Transformer Layer"
            In["Layer Input"] --> LN1["LayerNorm"]
            LN1 --> |"input to"| Attn["Self-Attention"]
            Attn --> |"output"| AttnOut["Attention Output"]
            AttnOut --> |"+"| Residual1["Residual Connection"]
            In --> Residual1
            Residual1 --> LN2["LayerNorm"]
            LN2 --> |"input to"| MLP["MLP Block"]
            MLP --> |"output"| MLPOut["MLP Output"]
            MLPOut --> |"+"| Residual2["Residual Connection"]
            Residual1 --> Residual2
        end
    end
```

Sources:
- [megatron/neox_arguments/neox_args.py:102-598]()
- [README.md:395-405]()

## Monitoring and Logging

GPT-NeoX provides comprehensive logging and monitoring capabilities through various backends:

| Logging Backend | Purpose | Configuration |
|----------------|---------|---------------|
| TensorBoard | Metrics visualization | Configure with `tensorboard_dir` |
| Weights & Biases | Experiment tracking | Configure with `use_wandb`, `wandb_project`, `wandb_group` |
| Comet ML | Experiment tracking | Configure with `use_comet`, `comet_project` |
| Console | Basic logging | Always enabled |

In addition to these backends, GPT-NeoX logs a variety of metrics:
- Loss values
- Learning rates
- Timing information
- Memory usage
- Gradient norms
- Optimizer states
- Training throughput (samples/sec, tokens/sec)
- Hardware utilization (FLOPS)

Sources:
- [megatron/logging.py:28-589]()
- [megatron/utils.py:157-187]()
- [README.md:81-84]()

## Checkpointing System

GPT-NeoX implements a robust checkpointing system that saves and loads model states, optimizer states, and training progress:

```mermaid
flowchart LR
    subgraph "Checkpointing System"
        save["save_checkpoint()"] --> |"saves"| ModelState["Model State"]
        save --> |"saves"| OptimizerState["Optimizer State"]
        save --> |"saves"| LRSchedulerState["LR Scheduler State"]
        save --> |"saves"| RandomState["Random State"]
        
        load["load_checkpoint()"] --> |"loads"| ModelState
        load --> |"loads"| OptimizerState
        load --> |"loads"| LRSchedulerState
        load --> |"loads"| RandomState
        
        ModelState --> |"stored in"| CheckpointDir["Checkpoint Directory"]
        OptimizerState --> |"stored in"| CheckpointDir
        LRSchedulerState --> |"stored in"| CheckpointDir
        RandomState --> |"stored in"| CheckpointDir
    end
```

Sources:
- [megatron/training.py:290-303]()
- [megatron/training.py:330-336]()
- [README.md:32-36]()

## Summary

GPT-NeoX is a comprehensive framework for training large language models with a focus on scalability and performance. Its key strengths include:

1. **Modular Configuration System**: The `NeoXArgs` class provides a flexible way to configure all aspects of training.

2. **Distributed Training**: Support for various parallelism strategies (data, model, pipeline) enables training very large models.

3. **Performance Optimizations**: Integration with DeepSpeed, fused kernels, and various optimization techniques maximize training efficiency.

4. **Robust Monitoring**: Comprehensive logging and monitoring capabilities help track training progress and debug issues.

5. **Extensibility**: The framework supports various model architectures, attention mechanisms, and positional embeddings.

For more detailed information on specific components, refer to the corresponding sections in this documentation.

Sources:
- [README.md:11-18]()
- [README.md:32-46]()

---

