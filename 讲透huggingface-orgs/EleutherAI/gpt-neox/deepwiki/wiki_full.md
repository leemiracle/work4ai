# Page: Overview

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

# Page: Installation and Requirements

# Installation and Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/.cpu_ci_on_pr.yml](.github/workflows/.cpu_ci_on_pr.yml)
- [.github/workflows/coverity_scan.yml](.github/workflows/coverity_scan.yml)
- [.github/workflows/cpu_ci.yml](.github/workflows/cpu_ci.yml)
- [.github/workflows/cpu_ci_dispatch.yml](.github/workflows/cpu_ci_dispatch.yml)
- [.github/workflows/pull_request.yml](.github/workflows/pull_request.yml)
- [requirements/requirements-dev.txt](requirements/requirements-dev.txt)
- [requirements/requirements.txt](requirements/requirements.txt)
- [tests/cpu_tests/docker-compose.yml](tests/cpu_tests/docker-compose.yml)

</details>



This document provides instructions for setting up GPT-NeoX, including system requirements, dependency installation, and environment preparation. For information about configuring and running training, see [Configuration System](#2) and [Training System](#4).

## System Requirements

GPT-NeoX is designed to train large language models across multiple GPUs. Hardware requirements vary based on model scale and training configuration.

### Minimum Requirements

- CUDA-capable NVIDIA GPU(s)
- CUDA Toolkit and compatible NVIDIA drivers
- Linux-based operating system
- Python 3.8+ (Python 3.10 recommended)
- 32GB+ system RAM (scales with model size)

### Recommended Setup for Large-Scale Training

- Multiple NVIDIA GPUs with sufficient VRAM
- High-speed interconnect for multi-node training
- NVMe storage for datasets and checkpoints

## Installation Methods

GPT-NeoX can be installed via Docker (recommended) or manual installation.

```mermaid
flowchart TD
    subgraph "Installation Methods"
        A["Installation Options"] --> B["Docker Installation"]
        A --> C["Manual Installation"]
        
        B --> D["Build Docker Image"]
        B --> E["Use Docker Compose"]
        
        C --> F["Install Dependencies"]
        C --> G["Clone Repository"]
        C --> H["Setup Python Environment"]
    end
```

Sources: [.github/workflows/cpu_ci.yml](), [tests/cpu_tests/docker-compose.yml]()

### Docker Installation (Recommended)

Using Docker ensures a consistent environment with all dependencies properly configured.

1. **Install Docker and NVIDIA Container Toolkit**
2. **Clone the repository**
   ```bash
   git clone https://github.com/EleutherAI/gpt-neox.git
   cd gpt-neox
   ```
3. **Build the Docker image**
   ```bash
   docker build -t gpt-neox .
   ```
4. **Run container with GPU access**
   ```bash
   docker run --gpus all -it --rm gpt-neox
   ```

Alternatively, use Docker Compose to manage containers, volumes, and environment variables:

```bash
# Set environment variables for data and checkpoint paths
export NEOX_DATA_PATH=/path/to/data
export NEOX_CHECKPOINT_PATH=/path/to/checkpoints
docker-compose up
```

Sources: [tests/cpu_tests/docker-compose.yml]()

### Manual Installation

For custom setups or development purposes, you can install GPT-NeoX manually:

1. **Install system dependencies**
   ```bash
   # For Ubuntu
   sudo apt-get install libopenmpi-dev
   ```

2. **Clone the repository**
   ```bash
   git clone https://github.com/EleutherAI/gpt-neox.git
   cd gpt-neox
   ```

3. **Set up Python environment**
   ```bash
   python -m venv neox-env
   source neox-env/bin/activate
   pip install --upgrade pip
   ```

4. **Install Python dependencies**
   ```bash
   pip install -r requirements/requirements.txt
   ```

5. **Install development dependencies (optional)**
   ```bash
   pip install -r requirements/requirements-dev.txt
   ```

Sources: [.github/workflows/cpu_ci.yml:22-28]()

## Core Dependencies

GPT-NeoX relies on several key libraries and frameworks:

```mermaid
graph TD
    subgraph "GPT-NeoX Dependencies"
        NeoX["GPT-NeoX"] --> DS["DeepSpeed Fork"]
        NeoX --> PT["PyTorch"]
        NeoX --> HF["Transformers"]
        NeoX --> MPI["MPI"]
        NeoX --> DataFormat["LM DataFormat"]
        
        DS --> CUDA["CUDA Kernels"]
        
        subgraph "Text Processing"
            NeoX --> TOK["Tokenization"]
            TOK --> Tokenizers["tokenizers"]
            TOK --> SPiece["sentencepiece"]
            TOK --> TikToken["tiktoken"]
        end
        
        subgraph "Evaluation"
            NeoX --> LMEVAL["lm_eval"]
        end
    end
```

Sources: [requirements/requirements.txt]()

### Primary Dependencies

The following dependencies are required for the core functionality:

| Dependency | Purpose | Source |
|------------|---------|--------|
| `deepspeed` | Distributed training optimization | Custom fork at EleutherAI/DeeperSpeed |
| `torch` | Neural network framework | Compatible with the DeepSpeed version |
| `transformers` | Transformer model implementations | Version 4.38.0 |
| `mpi4py` | MPI for distributed training | Version ≥3.0.3 |
| `lm_dataformat` | Data processing | Custom fork at EleutherAI/lm_dataformat |
| `tokenizers` | Tokenization | Version ≥0.12.1 |
| `sentencepiece` | Tokenization | Latest version |
| `tiktoken` | OpenAI tokenizer | Version ≥0.1.2 |
| `lm_eval` | Model evaluation | Versions 0.4.0-0.4.1 |

Sources: [requirements/requirements.txt]()

### Development Dependencies

For development and testing, additional packages are required:

```
autopep8, clang-format, pre-commit, pytest, pytest-cov, pytest-forked, pytest-html, pytest-xdist
```

Sources: [requirements/requirements-dev.txt]()

## Environment Setup

The following diagram shows the relationship between the environment components and GPT-NeoX modules:

```mermaid
flowchart LR
    subgraph "Environment Components"
        Python["Python Runtime"]
        CUDA["CUDA Environment"]
        MPI["MPI Environment"]
        PyTorch["PyTorch"]
        DS["DeepSpeed"]
    end
    
    subgraph "GPT-NeoX Core Systems"
        Config["Configuration System\n(NeoXArgs)"]
        Model["Model Architecture"]
        Training["Training Loop"]
        Parallel["Parallelism System"]
        Data["Data Processing"]
    end
    
    Python --> Config
    Python --> Model
    Python --> Training
    Python --> Data
    
    CUDA --> PyTorch
    CUDA --> DS
    MPI --> DS
    MPI --> Parallel
    
    PyTorch --> Model
    PyTorch --> Training
    
    DS --> Parallel
    DS --> Training
```

Sources: [.github/workflows/cpu_ci.yml](), [requirements/requirements.txt]()

### Setting Up the Environment

1. **CUDA Setup**
   - Ensure NVIDIA drivers are installed
   - Install CUDA Toolkit compatible with PyTorch

2. **MPI Setup**
   - Install OpenMPI for distributed training
   ```bash
   sudo apt-get install libopenmpi-dev
   ```

3. **Data Preparation**
   - Prepare your datasets using the data processing script:
   ```bash
   python prepare_data.py
   ```

### Verifying the Installation

After installing all dependencies, run the unit tests to ensure everything is working correctly:

```bash
# Run all tests
pytest tests

# Run CPU-only tests
pytest tests -m cpu
```

Sources: [.github/workflows/cpu_ci.yml:34](), [.github/workflows/pull_request.yml:58-60]()

## Environment Variables

The following environment variables may need to be set for proper operation:

| Variable | Purpose | Example |
|----------|---------|---------|
| `CUDA_VISIBLE_DEVICES` | Control which GPUs are used | `0,1,2,3` |
| `MASTER_ADDR` | Master node address for distributed training | `localhost` |
| `MASTER_PORT` | Port for distributed training | `6000` |
| `WORLD_SIZE` | Total number of processes for distributed training | `8` |
| `RANK` | Rank of current process | `0` |
| `LOCAL_RANK` | Local rank for node | `0` |
| `NEOX_DATA_PATH` | Path to dataset (Docker) | `/path/to/data` |
| `NEOX_CHECKPOINT_PATH` | Path to checkpoints (Docker) | `/path/to/checkpoints` |

Sources: [tests/cpu_tests/docker-compose.yml:19-20]()

## Troubleshooting

Common installation issues include:

1. **CUDA version mismatch**: Ensure PyTorch and CUDA versions are compatible
2. **MPI installation problems**: Verify that `mpi4py` is properly installed with OpenMPI
3. **DeepSpeed installation failures**: The custom fork might require specific CUDA versions

If you encounter issues with the DeepSpeed installation, try installing it separately:

```bash
pip install git+https://github.com/EleutherAI/DeeperSpeed.git@91d1c55ba037b5ada99ae14884dff87a4dc5b9ea
```

Sources: [requirements/requirements.txt:1]()

---

# Page: Key Components

# Key Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/neox_arguments.md](configs/neox_arguments.md)
- [megatron/model/__init__.py](megatron/model/__init__.py)
- [megatron/model/gpt2_model.py](megatron/model/gpt2_model.py)
- [megatron/model/transformer.py](megatron/model/transformer.py)
- [megatron/model/utils.py](megatron/model/utils.py)
- [megatron/mpu/__init__.py](megatron/mpu/__init__.py)
- [megatron/mpu/layers.py](megatron/mpu/layers.py)
- [megatron/neox_arguments/arguments.py](megatron/neox_arguments/arguments.py)
- [megatron/neox_arguments/neox_args.py](megatron/neox_arguments/neox_args.py)
- [megatron/training.py](megatron/training.py)
- [train.py](train.py)

</details>



This page provides a high-level overview of the main components and systems within the GPT-NeoX framework. It serves as a guide to understanding the architecture and how different parts of the system interact with each other. For detailed information about specific components, refer to their respective dedicated wiki pages.

## System Overview

GPT-NeoX is a framework for training large-scale language models using distributed computing across multiple GPUs. The framework is built on NVIDIA's Megatron-LM with enhancements from DeepSpeed and includes novel optimizations for efficient training of models with billions of parameters.

```mermaid
flowchart TD
    subgraph "Core Components"
        NeoXArgs["NeoXArgs\nConfiguration System"] --> ModelArch["Model Architecture"]
        NeoXArgs --> Parallel["Parallelism System"]
        NeoXArgs --> Training["Training Loop"]
        
        ModelArch --> Transformer["Transformer Layers"]
        Parallel --> DistTypes["Distribution Types\n(Model, Pipeline, Data)"]
        Training --> TrainLoop["Training Process"]
    end
    
    subgraph "Supporting Components"
        DataLoad["Data Loading"] --> Training
        TextGen["Text Generation"] --> ModelArch
        Eval["Evaluation"] --> ModelArch
    end
    
    Tokenizer["Tokenizer"] --> DataLoad
    Tokenizer --> TextGen
```

Sources: [README.md:10-19](), [megatron/neox_arguments/neox_args.py:54-98](), [megatron/training.py:219-353]()

## Configuration System (NeoXArgs)

The configuration system, implemented through the `NeoXArgs` class, is the central component that manages all aspects of the GPT-NeoX framework. It provides a unified interface for configuring model architecture, training process, and parallelism strategy.

```mermaid
flowchart LR
    subgraph "Configuration Flow"
        YAMLFiles["YAML Config Files"] --> |loaded by| NeoXArgs["NeoXArgs"]
        CLIArgs["Command Line Args"] --> |parsed by| NeoXArgs
        
        NeoXArgs --> ModelConfig["Model Configuration"]
        NeoXArgs --> TrainConfig["Training Configuration"]
        NeoXArgs --> ParallelConfig["Parallelism Configuration"]
        NeoXArgs --> TokenizerConfig["Tokenizer Configuration"]
        NeoXArgs --> OtherConfig["Other Configurations"]
    end
    
    subgraph "Configuration Classes"
        NeoXArgsModel["NeoXArgsModel"]
        NeoXArgsTraining["NeoXArgsTraining"]
        NeoXArgsParallelism["NeoXArgsParallelism"]
        NeoXArgsTokenizer["NeoXArgsTokenizer"]
        NeoXArgsOther["Other NeoXArgs Classes"]
    end
    
    ModelConfig --> NeoXArgsModel
    TrainConfig --> NeoXArgsTraining
    ParallelConfig --> NeoXArgsParallelism
    TokenizerConfig --> NeoXArgsTokenizer
    OtherConfig --> NeoXArgsOther
```

The `NeoXArgs` system consists of multiple specialized classes that handle different aspects of configuration:

| Configuration Class | Purpose |
|---------------------|---------|
| `NeoXArgsModel` | Model architecture parameters (hidden size, layers, attention, etc.) |
| `NeoXArgsTraining` | Training parameters (batch size, iterations, optimization, etc.) |
| `NeoXArgsParallelism` | Parallelism strategy (model, pipeline, data parallelism) |
| `NeoXArgsTokenizer` | Tokenizer configuration |
| `NeoXArgsOptimizer` | Optimizer settings (type, learning rate, etc.) |
| `NeoXArgsLRScheduler` | Learning rate scheduling parameters |
| `NeoXArgsLogging` | Logging and monitoring configuration |
| `NeoXArgsTextgen` | Text generation parameters |

Configuration parameters are loaded from YAML files and can be overridden via command-line arguments. The `NeoXArgs` system validates parameters, calculates derived values, and ensures type consistency.

Sources: [megatron/neox_arguments/arguments.py:123-161](), [megatron/neox_arguments/neox_args.py:54-583](), [train.py:23-31]()

## Model Architecture

GPT-NeoX implements a transformer-based architecture with support for various enhancements and optimizations.

```mermaid
flowchart TD
    subgraph "GPT2ModelPipe"
        Input["Input Tokens"] --> Embed["Embedding Layer"]
        Embed --> TransformerLayers["Transformer Layers"]
        TransformerLayers --> LMHead["Language Model Head"]
        LMHead --> Output["Output Logits"]
    end
    
    subgraph "Transformer Layer"
        LayerInput["Layer Input"] --> |if gpt_j_residual=False| LN1["LayerNorm 1"]
        LayerInput --> |if gpt_j_residual=True| LNShared["Shared LayerNorm"]
        
        LN1 --> SelfAttention["ParallelSelfAttention"]
        SelfAttention --> AttentionOut["Attention Output"]
        AttentionOut --> |+| Residual1["Residual Connection"]
        LayerInput --> Residual1
        
        Residual1 --> |if gpt_j_residual=False| LN2["LayerNorm 2"]
        LNShared --> |if gpt_j_residual=True| SelfAttention
        LNShared --> |if gpt_j_residual=True| MLP["ParallelMLP"]
        
        LN2 --> MLP
        MLP --> MLPOut["MLP Output"]
        MLPOut --> |+| Residual2["Residual Connection"]
        Residual1 --> Residual2
    end
    
    subgraph "ParallelSelfAttention"
        QKVProj["Query-Key-Value Projection"]
        QKVProj --> |split| Q["Query"]
        QKVProj --> |split| K["Key"]
        QKVProj --> |split| V["Value"]
        
        Q --> |+Positional Embedding| PosQ["Positioned Query"]
        K --> |+Positional Embedding| PosK["Positioned Key"]
        
        PosQ --> Attention["Attention Calculation"]
        PosK --> Attention
        V --> Attention
        
        Attention --> AttentionDropout["Attention Dropout"]
        AttentionDropout --> OutputProj["Output Projection"]
    end
```

The main model components include:

1. **GPT2ModelPipe**: The top-level model class that integrates all components and supports pipeline parallelism.
   - Defined in [megatron/model/gpt2_model.py:96-382]()
   - Manages the sequence of layers including embedding, transformer, and output layers

2. **Transformer Layer**: The core building block of the model, which includes:
   - **ParallelTransformerLayer**: Handles the main transformer operations
   - **ParallelSelfAttention**: Implements parallelized self-attention mechanism
   - **ParallelMLP**: Implements parallelized feed-forward networks

3. **Attention Mechanisms**: Support for various attention types:
   - Global attention (standard transformer attention)
   - Flash attention (optimized attention implementation)
   - Sparse attention (various sparse attention patterns)
   - Sliding window attention

4. **Positional Embeddings**: Support for multiple positional embedding schemes:
   - Learned positional embeddings
   - Rotary positional embeddings (RoPE)
   - ALiBi (Attention with Linear Biases)
   - Relative positional embeddings
   - Sinusoidal positional embeddings

5. **Activation Functions**: Support for various activation functions:
   - GELU, SwiGLU, ReLU, SiLU, etc.

6. **Normalization Layers**: Support for different normalization approaches:
   - LayerNorm, RMSNorm, ScaleNorm

Sources: [megatron/model/transformer.py:90-188](), [megatron/model/transformer.py:322-633](), [megatron/model/gpt2_model.py:96-382]()

## Parallelism System

GPT-NeoX implements a sophisticated distributed training system with multiple forms of parallelism to efficiently scale training across GPUs and nodes.

```mermaid
flowchart TD
    subgraph "Parallelism Types"
        MP["Model Parallelism"] --> TP["Tensor Parallelism"]
        MP --> PP["Pipeline Parallelism"]
        DP["Data Parallelism"]
        ZeRO["ZeRO Optimizer"]
        SP["Sequence Parallelism"]
    end
    
    subgraph "Tensor Parallelism Implementation"
        Hidden["Hidden Dimension"] --> |split across devices| CPL["ColumnParallelLinear"]
        CPL --> |all-gather| AllGather["All-Gather Communication"]
        
        InputDim["Input Dimension"] --> |split across devices| RPL["RowParallelLinear"]
        RPL --> |reduce| Reduce["Reduce Communication"]
    end
    
    subgraph "Pipeline Parallelism Implementation"
        PPS["Pipeline Parallel Stages"]
        PPS --> Stage1["Stage 1\n(e.g., Embedding)"]
        PPS --> Stage2["Stage 2\n(e.g., Transformer Layers 1-n)"]
        PPS --> Stage3["Stage 3\n(e.g., Transformer Layers n+1-m)"]
        PPS --> Stage4["Stage 4\n(e.g., Output Layer)"]
        
        Stage1 --> |forward pass| Stage2
        Stage2 --> |forward pass| Stage3
        Stage3 --> |forward pass| Stage4
        Stage4 --> |backward pass| Stage3
        Stage3 --> |backward pass| Stage2
        Stage2 --> |backward pass| Stage1
    end
```

The parallelism system includes:

1. **Model Parallelism**: Splits model parameters across multiple devices.
   - **Tensor Parallelism**: Splits individual layers across devices.
     - `ColumnParallelLinear`: Splits along the output dimension.
     - `RowParallelLinear`: Splits along the input dimension.
   - **Pipeline Parallelism**: Splits model layers across devices.
     - Implemented using DeepSpeed's pipeline parallelism.
     - Supports different partitioning methods: parameters-based, uniform, or type-based.

2. **Data Parallelism**: Replicates the model across devices and distributes the data.
   - Works in conjunction with model parallelism.
   - Implemented with DeepSpeed's data parallelism capabilities.

3. **Sequence Parallelism**: Shards activation tensors across the model parallel group.
   - Reduces memory requirements for long sequences.

4. **ZeRO Optimizer**: Partitions optimizer states across data parallel ranks.
   - Supports different stages (0, 1, 2, 3) with increasing memory efficiency.

The parallelism implementation is primarily in the `megatron/mpu/` directory, which provides:

- Functions for initialization and coordination of parallel processes
- Communication primitives for tensor distribution and collection
- Specialized layers for parallelized operations

Sources: [megatron/mpu/layers.py:44-96](), [megatron/mpu/layers.py:98-212](), [megatron/mpu/__init__.py:15-60](), [megatron/neox_arguments/neox_args.py:54-98]()

## Training System

The training system in GPT-NeoX orchestrates the end-to-end training process, from data loading to model optimization.

```mermaid
flowchart TD
    subgraph "Training Flow"
        Init["Initialize Megatron"] --> DataLoad["Build Data Loaders"]
        DataLoad --> ModelSetup["Setup Model & Optimizer"]
        ModelSetup --> TrainIter["Training Iterations"]
        TrainIter --> Eval["Evaluation"]
        TrainIter --> Save["Save Checkpoint"]
    end
    
    subgraph "Forward & Backward Pass"
        GetBatch["Get Batch"] --> Forward["Forward Pass"]
        Forward --> Loss["Calculate Loss"]
        Loss --> Backward["Backward Pass"]
        Backward --> GradClip["Gradient Clipping"]
        GradClip --> OptStep["Optimizer Step"]
        OptStep --> LRSchedule["LR Scheduler Step"]
    end
    
    subgraph "Data Flow"
        DataIterator["Data Iterator"] --> |provides| InputIds["Input IDs"]
        DataIterator --> |provides| Labels["Labels"]
        DataIterator --> |provides| AttentionMask["Attention Mask"]
        
        InputIds --> GetBatch
        Labels --> GetBatch
        AttentionMask --> GetBatch
    end
```

Key components of the training system include:

1. **Training Loop**: The main training function (`pretrain`) coordinates the entire training process.
   - Initializes Megatron for distributed training
   - Builds data loaders and iterators
   - Sets up the model and optimizer
   - Manages training iterations, evaluation, and checkpointing

2. **Forward Step**: Handles the forward pass during training.
   - Retrieves batches from data iterators
   - Passes inputs through the model
   - Calculates loss (typically cross-entropy for language modeling)

3. **Backward Pass and Optimization**: Manages gradient computation and parameter updates.
   - Computes gradients through backpropagation
   - Applies gradient clipping
   - Updates parameters using the optimizer
   - Adjusts learning rate using the scheduler

4. **Checkpointing**: Saves and loads model states.
   - Periodically saves model parameters, optimizer states, and training progress
   - Supports resuming training from checkpoints

5. **Learning Rate Scheduling**: Manages learning rate adjustments.
   - Supports various scheduling strategies (constant, linear, cosine, exponential)
   - Implements warmup periods for stable training

6. **Logging and Monitoring**: Tracks training progress.
   - Reports metrics such as loss, learning rate, and throughput
   - Supports integration with monitoring tools like Weights & Biases, TensorBoard, and Comet

Sources: [megatron/training.py:219-353](), [train.py:23-31](), [megatron/training.py:597-1080]()

## Data Processing System

The data processing system in GPT-NeoX handles the preparation, loading, and batching of training data.

```mermaid
flowchart TD
    subgraph "Data Processing Pipeline"
        RawData["Raw Text"] --> Tokenizer["Tokenizer"]
        Tokenizer --> IndexedDataset["Indexed Dataset"]
        IndexedDataset --> GPT2Dataset["GPT2Dataset"]
        GPT2Dataset --> DataLoader["Data Loader"]
        DataLoader --> BatchIterator["Batch Iterator"]
        BatchIterator --> TrainingLoop["Training Loop"]
    end
    
    subgraph "Data Loader Creation"
        BuildData["build_train_valid_test_data_loaders"] --> TrainLoader["Train Data Loader"]
        BuildData --> ValidLoader["Validation Data Loader"]
        BuildData --> TestLoader["Test Data Loader"]
    end
    
    subgraph "Batch Processing"
        GetBatch["get_batch"] --> |creates| Tokens["Input Tokens"]
        GetBatch --> |creates| Labels["Labels"]
        GetBatch --> |creates| LossMask["Loss Mask"]
        GetBatch --> |creates| AttentionMask["Attention Mask"]
        GetBatch --> |creates| PositionIds["Position IDs"]
    end
```

The data processing system consists of:

1. **Tokenizer**: Converts raw text into token IDs.
   - Supports various tokenizers (GPT2BPETokenizer, HFTokenizer, etc.)
   - Manages vocabulary and special tokens

2. **Indexed Dataset**: Efficiently stores preprocessed tokenized data.
   - Provides fast random access to sequences
   - Supports different implementations (mmap, cached, lazy)

3. **GPT2Dataset**: Handles data loading and preprocessing for the GPT-2 model.
   - Creates token sequences of appropriate length
   - Manages document boundaries
   - Supports curriculum learning (gradually increasing sequence length)

4. **Data Loaders**: Manages batching and distribution of data.
   - Creates train/validation/test data loaders
   - Supports weighted sampling from multiple datasets
   - Distributes data across data parallel ranks

5. **Batch Processing**: Prepares data for model input.
   - Creates attention masks and position IDs
   - Handles loss masks for proper loss calculation
   - Supports sequence and pipeline parallelism

The data processing system supports various features like blending multiple datasets with specified weights, curriculum learning, and efficient distributed data loading.

Sources: [megatron/training.py:245-270](), [megatron/training.py:385-452](), [megatron/neox_arguments/neox_args.py:1468-1819]()

## Generation and Evaluation

GPT-NeoX provides capabilities for text generation and model evaluation after training.

```mermaid
flowchart TD
    subgraph "Text Generation"
        Input["Input Prompt"] --> Tokenize["Tokenize Input"]
        Tokenize --> ModelForward["Model Forward Pass"]
        ModelForward --> |logits| Sampling["Sampling Strategy"]
        Sampling --> |token ID| TokenAppend["Append to Generated Sequence"]
        TokenAppend --> |update KV cache| ModelForward
        TokenAppend --> |reached max tokens?| Detokenize["Detokenize Output"]
        Detokenize --> GeneratedText["Generated Text"]
    end
    
    subgraph "Sampling Strategies"
        Temperature["Temperature Scaling"]
        TopK["Top-K Sampling"]
        TopP["Top-P (Nucleus) Sampling"]
    end
    
    subgraph "Evaluation"
        EvalTasks["Evaluation Tasks"] --> EvalDatasets["Task Datasets"]
        EvalDatasets --> ModelEval["Model Evaluation"]
        ModelEval --> Metrics["Performance Metrics"]
    end
    
    Sampling --> Temperature
    Sampling --> TopK
    Sampling --> TopP
```

Key aspects of generation and evaluation include:

1. **Text Generation**: Support for generating text from trained models.
   - Various sampling strategies (temperature, top-k, top-p)
   - Efficient generation with KV caching
   - Support for batch generation
   - Interactive generation mode

2. **Evaluation**: Integration with the Language Model Evaluation Harness.
   - Evaluates models on standard NLP benchmarks
   - Reports metrics like perplexity, accuracy, and F1 score
   - Supports zero-shot, few-shot, and fine-tuned evaluation

3. **Inference Optimizations**:
   - KV caching for efficient autoregressive generation
   - Flash attention for faster inference
   - Optimized sampling implementations

The generation and evaluation systems provide interfaces for using trained models for practical applications and benchmarking their performance against established metrics.

Sources: [megatron/neox_arguments/neox_args.py:1189-1436]()

## Conclusion

GPT-NeoX is a comprehensive framework built around several key components that work together to enable efficient training of large language models. The configuration system (NeoXArgs) sits at the center, connecting all other components and providing a unified interface for configuring the training process. The model architecture implements transformer-based language models with various enhancements. The parallelism system enables efficient scaling across multiple GPUs and nodes. The training and data processing systems handle the end-to-end training process. Finally, the generation and evaluation capabilities allow for practical use of trained models.

Understanding these components and their interactions is essential for effectively using and extending the GPT-NeoX framework.

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/eleutherai_cluster.yml](configs/eleutherai_cluster.yml)
- [configs/local_setup.yml](configs/local_setup.yml)
- [configs/local_setup_wandb.yml](configs/local_setup_wandb.yml)
- [configs/neox_arguments.md](configs/neox_arguments.md)
- [megatron/neox_arguments/__init__.py](megatron/neox_arguments/__init__.py)
- [megatron/neox_arguments/arguments.py](megatron/neox_arguments/arguments.py)
- [megatron/neox_arguments/neox_args.py](megatron/neox_arguments/neox_args.py)
- [megatron/training.py](megatron/training.py)
- [tests/neox_args/test_neoxargs_commandline.py](tests/neox_args/test_neoxargs_commandline.py)
- [tests/neox_args/test_neoxargs_load.py](tests/neox_args/test_neoxargs_load.py)
- [tests/neox_args/test_neoxargs_usage.py](tests/neox_args/test_neoxargs_usage.py)

</details>



The Configuration System in GPT-NeoX provides a centralized mechanism for managing all configuration parameters across the framework. It serves as the backbone for configuration management, handling everything from model architecture specifications to training parameters and distributed execution settings. For more specific configuration options, see [Configuration Parameters](#2.1).

## Overview

The GPT-NeoX configuration system is built around the `NeoXArgs` class, which uses Python dataclasses to create a type-safe and organized configuration structure. This system enables:

- Consistent configuration across distributed training nodes
- Type-checking and validation of parameters
- Loading configurations from YAML files 
- Overriding settings via command line
- Computing derived values automatically
- Integration with DeepSpeed for distributed training

```mermaid
classDiagram
    class NeoXArgs {
        +from_ymls(paths_to_yml_files)
        +from_dict(args_dict)
        +consume_deepy_args()
        +consume_neox_args()
        +validate_keys()
        +validate_types()
        +validate_values()
        +calculate_derived()
        +update_value(key, value)
    }
    NeoXArgs --|> NeoXArgsDeepspeedRunner
    NeoXArgs --|> NeoXArgsDeepspeedConfig
    NeoXArgs --|> NeoXArgsModel
    NeoXArgs --|> NeoXArgsLRScheduler
    NeoXArgs --|> NeoXArgsOptimizer
    NeoXArgs --|> NeoXArgsTokenizer
    NeoXArgs --|> NeoXArgsTraining
    NeoXArgs --|> NeoXArgsParallelism
    NeoXArgs --|> NeoXArgsLogging
    NeoXArgs --|> NeoXArgsTextgen
    NeoXArgs --|> NeoXArgsOther

    class NeoXArgsModel{
        +int num_layers
        +int hidden_size
        +int num_attention_heads
        +str precision
        +str pos_emb
        +str activation
    }
    class NeoXArgsTraining{
        +str data_path
        +list train_data_paths
        +int train_iters
        +int train_epochs
    }
    class NeoXArgsParallelism{
        +int pipe_parallel_size
        +int model_parallel_size
        +bool sequence_parallel
    }
```

Sources: [megatron/neox_arguments/neox_args.py](megatron/neox_arguments/neox_args.py), [megatron/neox_arguments/__init__.py](megatron/neox_arguments/__init__.py)

## Configuration Organization

The `NeoXArgs` class inherits from multiple specialized subclasses, each focusing on a specific aspect of configuration:

| Configuration Class | Purpose |
| --- | --- |
| `NeoXArgsModel` | Model architecture parameters (hidden size, layers, attention) |
| `NeoXArgsTraining` | Training settings (data paths, iterations, batch sizes) |
| `NeoXArgsParallelism` | Distributed training parameters (model/pipeline parallelism) |
| `NeoXArgsDeepspeedConfig` | DeepSpeed integration parameters |
| `NeoXArgsLogging` | Logging and monitoring settings (WandB, TensorBoard) |
| `NeoXArgsTokenizer` | Tokenizer configurations |
| `NeoXArgsOptimizer` | Optimizer settings |
| `NeoXArgsLRScheduler` | Learning rate scheduler parameters |
| `NeoXArgsTextgen` | Text generation settings |
| `NeoXArgsOther` | Miscellaneous parameters |

This modular approach keeps the configuration organized while allowing for comprehensive validation and management.

Sources: [megatron/neox_arguments/neox_args.py](megatron/neox_arguments/neox_args.py:55-600)

## Configuration Loading Flow

The configuration system offers several methods to load and initialize configurations:

```mermaid
flowchart TD
    subgraph "Entry Points"
        YAML["YAML Files"] --> NeoXArgsFromYAML["NeoXArgs.from_ymls()"]
        DICT["Python Dict"] --> NeoXArgsFromDict["NeoXArgs.from_dict()"]
        CLI["Command Line"] --> DeepyArgs["NeoXArgs.consume_deepy_args()"]
    end
    
    subgraph "Processing"
        NeoXArgsFromYAML --> PostInit["__post_init__()"]
        NeoXArgsFromDict --> PostInit
        DeepyArgs --> PrepareDS["Prepare DeepSpeed args"]
        PrepareDS --> DS["DeepSpeed Launcher"]
        DS --> NeoxArgs["NeoXArgs.consume_neox_args()"]
        NeoxArgs --> PostInit
    end
    
    subgraph "Validation & Initialization"
        PostInit --> ValidateKeys["validate_keys()"]
        PostInit --> EnableLogging["enable_logging()"]
        PostInit --> CalculateDerived["calculate_derived()"]
        PostInit --> ValidateTypes["validate_types()"]
        PostInit --> ValidateValues["validate_values()"]
    end
```

### YAML Configuration

The most common way to configure GPT-NeoX is through YAML files. These files can be categorized as:

1. **Model Configuration**: Defines model architecture (hidden size, layers, etc.)
2. **Environment Configuration**: Specifies data paths, checkpoint locations, etc.
3. **Training Configuration**: Sets batch sizes, optimizer parameters, etc.
4. **Parallelism Configuration**: Configures distributed training settings

Example configuration from local_setup.yml:
```yaml
{
  "data_path": "data/enwik8/enwik8_text_document",
  "vocab_file": "data/gpt2-vocab.json",
  "merge_file": "data/gpt2-merges.txt",
  "save": "checkpoints",
  "load": "checkpoints",
  "tensorboard_dir": "tensorboard",
  "log_dir": "logs",
}
```

Sources: [configs/local_setup.yml](configs/local_setup.yml), [configs/eleutherai_cluster.yml](configs/eleutherai_cluster.yml)

### Command Line Integration

The configuration system integrates with the command line through `deepy.py`, which processes arguments and forwards them to DeepSpeed:

```mermaid
sequenceDiagram
    participant User
    participant deepy.py
    participant NeoXArgs
    participant DeepSpeed
    participant train.py
    
    User->>deepy.py: ./deepy.py train.py config1.yml config2.yml
    deepy.py->>NeoXArgs: consume_deepy_args()
    NeoXArgs->>NeoXArgs: from_ymls(config_files)
    NeoXArgs->>NeoXArgs: validate and calculate derived values
    NeoXArgs->>deepy.py: Return NeoXArgs instance
    deepy.py->>NeoXArgs: get_deepspeed_main_args()
    NeoXArgs->>deepy.py: Return command line args for DeepSpeed
    deepy.py->>DeepSpeed: Launch with command line args
    DeepSpeed->>train.py: Execute with serialized NeoXArgs
    train.py->>NeoXArgs: consume_neox_args()
    NeoXArgs->>train.py: Return NeoXArgs instance
```

This integration supports:
- Specifying multiple configuration files
- Overriding specific parameters via command line flags
- Configuring distributed training environments

Sources: [megatron/neox_arguments/arguments.py](megatron/neox_arguments/arguments.py:295-455)

## Validation Process

Every configuration instance undergoes validation during initialization through the `__post_init__()` method:

1. **Validate Keys**: Ensures all keys in the configuration exist in the `NeoXArgs` class
2. **Enable Logging**: Sets up logging based on configuration
3. **Calculate Derived Values**: Computes values that depend on other parameters
4. **Validate Types**: Ensures all parameters have the correct types
5. **Validate Values**: Ensures parameter values are within valid ranges

This validation process catches configuration errors early and ensures consistency across distributed training environments.

Sources: [megatron/neox_arguments/arguments.py](megatron/neox_arguments/arguments.py:134-154)

## Usage in Training Pipeline

The configuration system is central to the entire GPT-NeoX training pipeline:

```mermaid
flowchart TD
    CLI["Command Line Interface\n./deepy.py train.py config.yml"] --> |parse| NeoXArgs["NeoXArgs Instance"]
    
    NeoXArgs --> |configure| Training["Training Loop\n(megatron/training.py)"]
    NeoXArgs --> |configure| DataLoading["Data Loading\n(build_train_valid_test_data_loaders)"]
    NeoXArgs --> |configure| ModelInit["Model Creation\n(GPT2ModelPipe)"]
    NeoXArgs --> |configure| Parallelism["Parallelism Settings\n(initialize_megatron)"]
    NeoXArgs --> |configure| Optimizer["Optimizer Setup\n(setup_model_and_optimizer)"]
    NeoXArgs --> |configure| Logging["Logging\n(init_wandb, tensorboard)"]
    
    Training --> TrainLoop["Training Loop\n(iteration, train_iters)"]
    Training --> Eval["Evaluation\n(evaluate_and_print_results)"]
    Training --> Save["Checkpointing\n(save_checkpoint)"]
```

Example from the `pretrain` function:

```python
def pretrain(neox_args):
    # setup logging and timers
    init_wandb(neox_args=neox_args)
    
    # Initialize Megatron
    initialize_megatron(neox_args=neox_args)
    
    # Create data loaders
    data_loaders = build_train_valid_test_data_loaders(neox_args=neox_args)
    update_iterations(neox_args=neox_args, data_loaders=data_loaders)
    
    # Model, optimizer, and learning rate
    model, optimizer, lr_scheduler = setup_model_and_optimizer(
        neox_args=neox_args, use_cache=False
    )
    
    # Training loop
    if neox_args.do_train and neox_args.train_iters > 0:
        iteration = train(
            neox_args=neox_args,
            timers=timers,
            model=model,
            optimizer=optimizer,
            lr_scheduler=lr_scheduler,
            train_data_iterator=train_data_iterator,
            valid_data_iterator=valid_data_iterator,
        )
```

Sources: [megatron/training.py](megatron/training.py:219-352)

## Best Practices

When working with the GPT-NeoX configuration system:

1. **Organize Configuration Files**: Separate configurations into logical units (model, environment, training, etc.)
2. **Use Validation**: Let the system validate your configuration to catch errors early
3. **Override Carefully**: When overriding parameters, be aware of dependencies between parameters
4. **Use Properties**: Access computed properties instead of recalculating values
5. **Update Values Safely**: Use `update_value()` to ensure you're not setting undefined attributes

Sources: [megatron/neox_arguments/__init__.py](megatron/neox_arguments/__init__.py:3-33), [tests/neox_args/test_neoxargs_usage.py](tests/neox_args/test_neoxargs_usage.py)

## Extending the Configuration System

The modular nature of the configuration system makes it straightforward to extend with new parameters:

1. Add new parameters to the appropriate subclass (e.g., `NeoXArgsModel` for model parameters)
2. Include appropriate type hints and default values
3. Add docstrings to explain the parameter's purpose
4. Update `calculate_derived()` if the new parameter affects derived values
5. Run validation tests to ensure the new parameter is properly handled

This approach maintains the type safety and validation capabilities of the system while allowing for extension.

Sources: [megatron/neox_arguments/neox_args.py](megatron/neox_arguments/neox_args.py), [tests/neox_args/test_neoxargs_usage.py](tests/neox_args/test_neoxargs_usage.py)

---

# Page: Configuration Parameters

# Configuration Parameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/13B.yml](configs/13B.yml)
- [configs/175B.yml](configs/175B.yml)
- [configs/2-7B.yml](configs/2-7B.yml)
- [configs/6-7B.yml](configs/6-7B.yml)
- [configs/neox_arguments.md](configs/neox_arguments.md)
- [configs/rwkv/170M.yml](configs/rwkv/170M.yml)
- [megatron/model/rwkv/__init__.py](megatron/model/rwkv/__init__.py)
- [megatron/model/rwkv/v6/__init__.py](megatron/model/rwkv/v6/__init__.py)
- [megatron/model/rwkv/v6/cuda/wkv6_cuda.cu](megatron/model/rwkv/v6/cuda/wkv6_cuda.cu)
- [megatron/model/rwkv/v6/cuda/wkv6_op.cpp](megatron/model/rwkv/v6/cuda/wkv6_op.cpp)
- [megatron/neox_arguments/arguments.py](megatron/neox_arguments/arguments.py)
- [megatron/neox_arguments/deepspeed_args.py](megatron/neox_arguments/deepspeed_args.py)
- [megatron/neox_arguments/neox_args.py](megatron/neox_arguments/neox_args.py)
- [megatron/training.py](megatron/training.py)

</details>



This page documents the comprehensive set of configuration parameters available in the GPT-NeoX framework. These parameters control every aspect of model creation, training, and inference, from model architecture to distributed training setup.

For information about using YAML files to configure training runs, see [YAML Configuration Files](#2.2).

## Configuration System Overview

The configuration system in GPT-NeoX is centered around the `NeoXArgs` class, which aggregates parameters from multiple specialized configuration classes. This modular design allows for a well-organized parameter space while handling the complex interdependencies between different system components.

```mermaid
graph TD
    subgraph "Configuration System"
        NeoXArgs["NeoXArgs Class"]
        
        NeoXArgs --> ModelArgs["NeoXArgsModel<br/>(Architecture)"]
        NeoXArgs --> ParallelismArgs["NeoXArgsParallelism<br/>(Distribution)"]
        NeoXArgs --> OptimizerArgs["NeoXArgsOptimizer<br/>(Optimization)"]
        NeoXArgs --> LRSchedulerArgs["NeoXArgsLRScheduler<br/>(Learning Rate)"]
        NeoXArgs --> TrainingArgs["NeoXArgsTraining<br/>(Training Process)"]
        NeoXArgs --> TokenizerArgs["NeoXArgsTokenizer<br/>(Tokenization)"]
        NeoXArgs --> LoggingArgs["NeoXArgsLogging<br/>(Monitoring)"]
        NeoXArgs --> TextgenArgs["NeoXArgsTextgen<br/>(Generation)"]
        NeoXArgs --> DeepSpeedConfig["NeoXArgsDeepspeedConfig<br/>(DeepSpeed Integration)"]
        NeoXArgs --> DeepSpeedRunner["NeoXArgsDeepspeedRunner<br/>(Distributed Launching)"]
        NeoXArgs --> OtherArgs["NeoXArgsOther<br/>(Miscellaneous)"]
    end
    
    YAML["YAML Config Files"] -->|loaded into| NeoXArgs
    CLI["Command Line Args"] -->|can override| NeoXArgs
    
    NeoXArgs -->|configures| Training["Training System"]
    NeoXArgs -->|configures| ModelConstruction["Model Construction"]
    NeoXArgs -->|configures| Parallelism["Parallelism Strategy"]
    NeoXArgs -->|configures| Evaluation["Evaluation"]
    NeoXArgs -->|configures| Generation["Text Generation"]
```

Sources: [megatron/neox_arguments/arguments.py:123-131](). [megatron/neox_arguments/neox_args.py:54-599]()

## Configuration Loading Process

The configuration system loads parameters from YAML files and integrates them with command-line arguments. This process includes validation, type checking, and calculation of derived parameters.

```mermaid
sequenceDiagram
    participant User
    participant Launcher as deepy.py Launcher
    participant NeoXArgs as NeoXArgs Class
    participant YAML as YAML Configuration Files
    participant Validator as Parameter Validator
    
    User->>Launcher: Run with config files
    Launcher->>NeoXArgs: consume_deepy_args()
    NeoXArgs->>YAML: from_ymls()
    YAML-->>NeoXArgs: Raw configuration dict
    
    NeoXArgs->>NeoXArgs: __post_init__()
    NeoXArgs->>Validator: validate_keys()
    Validator-->>NeoXArgs: Keys validated
    
    NeoXArgs->>NeoXArgs: enable_logging()
    NeoXArgs->>NeoXArgs: calculate_derived()
    NeoXArgs->>Validator: validate_types()
    Validator-->>NeoXArgs: Types validated
    
    NeoXArgs->>Validator: validate_values()
    Validator-->>NeoXArgs: Values validated
    
    NeoXArgs->>NeoXArgs: build_tokenizer()
    NeoXArgs-->>Launcher: Configured NeoXArgs
    Launcher->>User: Execute requested script
```

Sources: [megatron/neox_arguments/arguments.py:134-154](). [megatron/neox_arguments/arguments.py:221-283]()

## Model Architecture Parameters

Model architecture parameters define the structure and size of the transformer model.

| Parameter | Description | Default |
|-----------|-------------|---------|
| `num_layers` | Number of transformer layers | None (Required) |
| `hidden_size` | Transformer hidden size | None (Required) |
| `num_attention_heads` | Number of attention heads | None (Required) |
| `num_kv_heads` | Number of key/value heads for grouped-query attention (GQA) | None (Uses `num_attention_heads` if not specified) |
| `seq_length` | Maximum sequence length to process | None (Required) |
| `max_position_embeddings` | Maximum number of position embeddings | None (Required) |
| `norm` | Normalization layer type | "layernorm" |
| `pos_emb` | Positional embedding type | "learned" |
| `activation` | Activation function | "gelu" |
| `attention_config` | Attention type configuration | None (Default: global attention) |
| `sparsity_config` | Configuration for sparse attention | None |

Additional model parameters control specifics like initialization methods, precision modes, and optional optimizations.

Sources: [megatron/neox_arguments/neox_args.py:102-599](). [configs/neox_arguments.md:304-813]()

### Positional Embedding Types

GPT-NeoX supports various positional embedding approaches to encode position information:

```mermaid
graph TD
    subgraph "Positional Embedding Types"
        PosEmb["pos_emb parameter"]
        
        PosEmb -->|"pos_emb: learned"| Learned["Learned<br/>Traditional learned position embeddings"]
        PosEmb -->|"pos_emb: rotary"| Rotary["Rotary (RoPE)<br/>Rotation-based relative positions"]
        PosEmb -->|"pos_emb: sinusoidal"| Sinusoidal["Sinusoidal<br/>Fixed sinusoidal patterns"]
        PosEmb -->|"pos_emb: alibi"| ALiBi["ALiBi<br/>Attention with Linear Biases"]
        PosEmb -->|"pos_emb: rpe"| RPE["Relative Position Encoding<br/>T5-style relative positions"]
        PosEmb -->|"pos_emb: none"| None["None<br/>No positional information"]
    end
    
    Rotary --> RotaryParams["Additional parameters:<br/>rotary_pct<br/>rotary_emb_base<br/>rotary_save_freqs_buffer"]
    
    RPE --> RPEParams["Additional parameters:<br/>rpe_num_buckets<br/>rpe_max_distance"]
```

Sources: [megatron/neox_arguments/neox_args.py:212-232](). [configs/neox_arguments.md:461-482]()

## Parallelism and Distribution Parameters

Parallelism parameters control how the model and training process are distributed across GPUs and nodes.

| Parameter | Description | Default |
|-----------|-------------|---------|
| `pipe_parallel_size` | Number of pipeline parallel stages | 0 (Disabled) |
| `model_parallel_size` | Size of tensor model parallelism | 1 |
| `pipe_partition_method` | Method to distribute layers across pipeline stages | "type:transformer\|mlp" |
| `sequence_parallel` | Enable sequence parallelism | False |
| `world_size` | Total number of GPUs in the cluster | Set automatically |
| `expert_interval` | Frequency of MoE layers when using mixture-of-experts | 2 |
| `distributed_backend` | Communication backend | "nccl" |

Sources: [megatron/neox_arguments/neox_args.py:54-98](). [configs/neox_arguments.md:1115-1170]()

```mermaid
graph TD
    subgraph "Parallelism Configuration"
        start["Model"]
        start --> PP{{"pipe_parallel_size > 0?"}}
        
        PP -->|"Yes"| UsePP["Pipeline Parallelism<br/>Model split across GPUs sequentially"]
        PP -->|"No"| NoP["No Pipeline Parallelism"]
        
        UsePP --> PPMethod["pipe_partition_method<br/>controls layer distribution"]
        
        NoP --> TP{{"model_parallel_size > 1?"}}
        UsePP --> TP
        
        TP -->|"Yes"| UseTP["Tensor Parallelism<br/>Individual layers split across GPUs"]
        TP -->|"No"| NoTP["No Tensor Parallelism"]
        
        UseTP --> SP{{"sequence_parallel = True?"}}
        
        SP -->|"Yes"| UseSP["Sequence Parallelism<br/>Activations sharded across model parallel group"]
        SP -->|"No"| NoSP["Standard Tensor Parallelism"]
        
        subgraph "MoE Parallelism"
            MOE["moe_num_experts > 1?"]
            MOE -->|"Yes"| UseMOE["Mixture-of-Experts<br/>expert_interval controls layer frequency"]
            MOE -->|"No"| NoMOE["Standard Dense Model"]
            
            UseMOE --> MOEP{{"moe_expert_parallel_size > 1?"}}
            MOEP -->|"Yes"| UseMOEP["Expert Parallelism<br/>Experts distributed across GPUs"]
            MOEP -->|"No"| NoMOEP["No Expert Parallelism"]
        end
        
        UseTP --> MOE
        NoTP --> MOE
    end
```

Sources: [megatron/neox_arguments/neox_args.py:54-98](). [README.md:401-471]()

## Optimizer and Learning Rate Parameters

Optimizer parameters control how model weights are updated during training.

### Optimizer Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `optimizer_type` | Type of optimizer | "adam" |
| `lr` | Learning rate | None (Required) |
| `min_lr` | Minimum learning rate | 0.0 |
| `weight_decay` | Weight decay coefficient | 0.1 |
| `zero_stage` | ZeRO optimizer stage | None |
| `zero_reduce_scatter` | Use reduce scatter for ZeRO | None |
| `zero_contiguous_gradients` | Maintain contiguous gradients in ZeRO | None |

Sources: [megatron/neox_arguments/neox_args.py:603-656](). [configs/neox_arguments.md:871-936]()

### Learning Rate Scheduler Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `lr_decay_style` | Learning rate decay function | "linear" |
| `lr_decay_iters` | Number of iterations for LR decay | None |
| `lr_decay_fraction` | Fraction of training to decay LR | None |
| `warmup` | Percentage of training iterations for warmup | 0.01 |
| `override_lr_scheduler` | Reset scheduler values from input args | False |
| `use_checkpoint_lr_scheduler` | Load scheduler values from checkpoint | False |

Sources: [megatron/neox_arguments/neox_args.py:660-722](). [configs/neox_arguments.md:5-60]()

```mermaid
graph TD
    subgraph "Training Optimization"
        LR["Learning Rate"]
        
        LR --> Decay["lr_decay_style"]
        Decay -->|"constant"| Constant["No Decay<br/>Maintain same LR"]
        Decay -->|"linear"| Linear["Linear Decay<br/>Linear reduction"]
        Decay -->|"cosine"| Cosine["Cosine Decay<br/>Smooth cosine reduction"]
        Decay -->|"exponential"| Exp["Exponential Decay<br/>Faster reduction over time"]
        
        Warmup["warmup parameter<br/>% of iterations for warmup"]
        MinLR["min_lr parameter<br/>Lower bound for LR"]
        
        LR --> Warmup
        LR --> MinLR
        
        Opt["optimizer_type"]
        Opt -->|"adam"| Adam["Adam"]
        Opt -->|"onebitadam"| OneBitAdam["OneBitAdam<br/>Compressed communication"]
        Opt -->|"cpu_adam"| CPUAdam["CPU Adam<br/>Optimizer states on CPU"]
        Opt -->|"sm3"| SM3["SM3<br/>Memory-efficient adaptive optimizer"]
        Opt -->|"madgrad_wd"| Madgrad["MadGrad<br/>Momentum-based adaptive optimizer"]
        Opt -->|"lion"| Lion["Lion<br/>Evolved SGD variant"]
        Opt -->|"sgd"| SGD["SGD<br/>Simple gradient descent"]
    end
```

Sources: [megatron/neox_arguments/neox_args.py:660-722](). [configs/neox_arguments.md:5-60]()

## Training Process Parameters

Training parameters control how the model is trained, including data handling, batch sizes, and checkpointing.

| Parameter | Description | Default |
|-----------|-------------|---------|
| `train_batch_size` | Total effective batch size | None (Calculated automatically) |
| `train_micro_batch_size_per_gpu` | Batch size per GPU | None (Required) |
| `gradient_accumulation_steps` | Number of steps for gradient accumulation | 1 |
| `checkpoint_activations` | Enable activation checkpointing | False |
| `checkpoint_num_layers` | Layers per checkpoint | 1 |
| `train_iters` | Total number of training iterations | None |
| `train_epochs` | Number of training epochs | None |
| `data_path` | Path to training data | None |
| `gradient_clipping` | Gradient clipping value | 1.0 |

Additional parameters control validation, testing, data loading, and distributed training.

Sources: [megatron/neox_arguments/deepspeed_args.py:29-241](). [configs/neox_arguments.md:1463-1812]()

## Logging and Monitoring Parameters

Logging parameters configure how training progress is tracked and recorded.

| Parameter | Description | Default |
|-----------|-------------|---------|
| `use_wandb` | Enable Weights & Biases logging | None |
| `wandb_project` | W&B project name | "neox" |
| `wandb_group` | W&B group name | None |
| `wandb_team` | W&B team name | None |
| `use_comet` | Enable Comet ML logging | None |
| `tensorboard_dir` | Directory for TensorBoard logs | None |
| `log_interval` | Interval between logging steps | 100 |
| `log_param_norm` | Log parameter norms | False |
| `log_grad_norm` | Log gradient norms | False |
| `log_optimizer_states` | Log optimizer state norms | False |

Sources: [megatron/neox_arguments/neox_args.py:726-866](). [configs/neox_arguments.md:63-301]()

## Mixture of Experts Parameters

When using Mixture of Experts (MoE) models, these parameters control the expert behavior.

| Parameter | Description | Default |
|-----------|-------------|---------|
| `moe_type` | MoE implementation type ("megablocks" or "deepspeed") | "megablocks" |
| `moe_num_experts` | Number of experts | 1 (Disables MoE) |
| `moe_top_k` | Number of experts to activate per token | 1 |
| `moe_loss_coeff` | Coefficient for MoE loss | 0.1 |
| `moe_token_dropping` | Whether to drop tokens when exceeding capacity | False |
| `moe_expert_parallel_size` | Number of parallel experts | 1 |
| `enable_expert_tensor_parallelism` | Enable expert tensor parallelism | False |
| `expert_interval` | Have one MoE layer every N layers | 2 |

```mermaid
graph TD
    subgraph "Mixture of Experts Configuration"
        MOEConfig["MoE Configuration"]
        
        MOEConfig --> MOEType["moe_type parameter"]
        MOEType -->|"megablocks"| MB["MegaBlocks Implementation<br/>Optimized for dropout-free routing"]
        MOEType -->|"deepspeed"| DS["DeepSpeed Implementation<br/>Original implementation"]
        
        MOEConfig --> NumExp["moe_num_experts parameter<br/>Total number of experts"]
        MOEConfig --> TopK["moe_top_k parameter<br/>Experts activated per token"]
        MOEConfig --> Interval["expert_interval parameter<br/>Frequency of MoE layers"]
        
        MOEConfig --> Parallel["Parallelism Options"]
        Parallel --> ExpPar["moe_expert_parallel_size<br/>Expert parallelism degree"]
        Parallel --> TensorPar["enable_expert_tensor_parallelism<br/>Allow tensor-expert-data parallelism"]
        
        Interval --> LayerPlacement["Layer Placement Example:<br/>For 12 layers and interval=2:<br/>MoE at layers 0,2,4,6,8,10"]
    end
```

Sources: [README.md:401-471]()

## DeepSpeed Integration Parameters

DeepSpeed integration parameters control optimization techniques for distributed training.

| Parameter | Description | Default |
|-----------|-------------|---------|
| `deepspeed` | Enable DeepSpeed | True |
| `fp16` | FP16 precision settings | None |
| `bf16` | BFloat16 precision settings | None |
| `zero_optimization` | ZeRO optimizer settings | None |
| `activation_checkpointing` | Configuration for activation checkpointing | None |
| `wall_clock_breakdown` | Enable timing of training phases | False |
| `steps_per_print` | Frequency of training statistics | 10 |
| `autotuning` | DeepSpeed autotuning configuration | None |

Sources: [megatron/neox_arguments/deepspeed_args.py:29-241]()

## Text Generation Parameters

Text generation parameters control how text is sampled from a trained model.

| Parameter | Description | Default |
|-----------|-------------|---------|
| `text_gen_type` | Generation mode | None |
| `temperature` | Sampling temperature | 0.0 |
| `top_p` | Nucleus sampling probability threshold | 0.0 |
| `top_k` | Top-k sampling filter | 0 |
| `maximum_tokens` | Maximum tokens to generate | 64 |
| `prompt_end` | Token marking the end of a prompt | "" |
| `sample_input_file` | File with prompts | None |
| `sample_output_file` | File for generated text | "samples.txt" |
| `num_samples` | Number of samples to generate | 1 |
| `recompute` | Recompute attention instead of using KV cache | False |

Sources: [megatron/neox_arguments/neox_args.py:1188-1443](). [configs/neox_arguments.md:1188-1326]()

## Tokenizer Parameters

Tokenizer parameters control text tokenization for both training and inference.

| Parameter | Description | Default |
|-----------|-------------|---------|
| `tokenizer_type` | Type of tokenizer | "GPT2BPETokenizer" |
| `padded_vocab_size` | Total padded vocabulary size | None (Calculated based on parallelism) |

Supported tokenizer types include `GPT2BPETokenizer`, `HFTokenizer`, `HFGPT2Tokenizer`, `SPMTokenizer`, `CharLevelTokenizer`, and `TiktokenTokenizer`.

Sources: [megatron/neox_arguments/neox_args.py:1440-1462](). [configs/neox_arguments.md:1440-1462]()

## Configuration Example

Below is an example configuration file for a 2.7B parameter model:

```yaml
# Model architecture parameters
num_layers: 32
hidden_size: 2560
num_attention_heads: 32
seq_length: 2048
max_position_embeddings: 2048
norm: layernorm
pos_emb: rotary
no_weight_tying: true

# Parallelism settings
pipe_parallel_size: 1
model_parallel_size: 1

# Initialization methods
init_method: small_init
output_layer_init_method: wang_init

# Optimizer settings
optimizer:
  type: Adam
  params:
    lr: 0.00016
    betas: [0.9, 0.95]
    eps: 1.0e-8
min_lr: 0.000016

# Precision settings
fp16:
  fp16: true
  enabled: true
  loss_scale: 0
  loss_scale_window: 1000
  hysteresis: 2
  min_loss_scale: 1

# Training settings
train_micro_batch_size_per_gpu: 4
train_iters: 320000
lr_decay_iters: 320000
lr_decay_style: cosine
warmup: 0.01
```

Sources: [configs/2-7B.yml:1-94]()

## Configuration Validation Process

The configuration system includes a comprehensive validation process that checks parameter types, values, and relations:

1. **Key Validation**: Ensures all keys are recognized and supported
2. **Type Validation**: Checks that parameter values match expected types
3. **Value Validation**: Verifies parameter values are within acceptable ranges
4. **Derived Parameter Calculation**: Computes dependent parameters automatically

This validation occurs during the `__post_init__` method when creating a `NeoXArgs` instance.

Sources: [megatron/neox_arguments/arguments.py:134-154]()

---

# Page: YAML Configuration Files

# YAML Configuration Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/13B.yml](configs/13B.yml)
- [configs/175B.yml](configs/175B.yml)
- [configs/2-7B.yml](configs/2-7B.yml)
- [configs/6-7B.yml](configs/6-7B.yml)
- [configs/eleutherai_cluster.yml](configs/eleutherai_cluster.yml)
- [configs/local_setup.yml](configs/local_setup.yml)
- [configs/local_setup_wandb.yml](configs/local_setup_wandb.yml)
- [megatron/neox_arguments/__init__.py](megatron/neox_arguments/__init__.py)

</details>



This document explains how to use YAML configuration files to define and customize training runs in GPT-NeoX. These files provide a flexible way to configure all aspects of model architecture, training parameters, data paths, and distributed training settings. For information about specific configuration parameters, see [Configuration Parameters](#2.1).

## Introduction to Configuration Files

In GPT-NeoX, YAML configuration files are the primary method for defining training parameters. The framework uses these files to initialize the `NeoXArgs` class, which manages all configuration settings. These files allow users to define complex configurations without modifying code.

```mermaid
flowchart LR
    subgraph "Configuration System"
        YAML["YAML Config Files"] --> |loaded by| NeoXArgs["NeoXArgs Class"]
        CLI["Command Line Args"] --> |can override| NeoXArgs
        NeoXArgs --> |configures| Training["Training System"]
        NeoXArgs --> |configures| Model["Model Architecture"]
        NeoXArgs --> |configures| Parallelism["Parallelism Strategy"]
    end
```

Sources: [megatron/neox_arguments/__init__.py:1-36]()

## Configuration File Format

GPT-NeoX configuration files use a JSON-in-YAML format. While they have a `.yml` extension, they actually contain JSON objects enclosed in curly braces. This allows for a structured, hierarchical configuration with support for nested parameters.

```
# Example comment explaining the configuration
{
  "parameter1": value1,
  "parameter2": value2,
  "nested_parameter": {
    "sub_parameter1": value3,
    "sub_parameter2": value4
  }
}
```

Sources: [configs/6-7B.yml:1-93](), [configs/local_setup.yml:1-27]()

## Types of Configuration Files

GPT-NeoX uses two main types of configuration files that are typically combined to create a complete configuration:

1. **Environment/Setup Configurations**: Define data paths, checkpoint locations, and other environment-specific settings
2. **Model Configurations**: Define model architecture, training hyperparameters, and parallelism strategies

```mermaid
graph TD
    subgraph "Configuration File Types"
        EnvConfig["Environment Config Files\n(local_setup.yml, eleutherai_cluster.yml)"] --> |combined with| ModelConfig["Model Config Files\n(2-7B.yml, 6-7B.yml, 13B.yml, 175B.yml)"]
        ModelConfig --> |creates| FinalConfig["Complete Configuration"]
        FinalConfig --> |loads into| NeoXArgs["NeoXArgs"]
    end
```

Sources: [configs/local_setup.yml:1-27](), [configs/eleutherai_cluster.yml:1-30](), [configs/6-7B.yml:1-93]()

## Environment Configuration Files

Environment configuration files specify paths for datasets, checkpoints, vocabulary files, and logging directories. These are environment-specific and typically need modification for your specific setup.

### Example: Local Setup Configuration

```yaml
# Suggested data paths when using GPT-NeoX locally
{
  "data_path": "data/enwik8/enwik8_text_document",
  "vocab_file": "data/gpt2-vocab.json",
  "merge_file": "data/gpt2-merges.txt",
  "save": "checkpoints",
  "load": "checkpoints",
  "tensorboard_dir": "tensorboard",
  "log_dir": "logs"
}
```

### Dataset Configuration Options

Environment configurations support various dataset options:

| Configuration Option | Description |
|----------------------|-------------|
| `data_path` | Path to a single dataset |
| `train_data_paths`, `valid_data_paths`, `test_data_paths` | Lists of paths for multiple datasets |
| `train_data_weights`, `valid_data_weights`, `test_data_weights` | Relative sampling weights for multiple datasets |
| `weight_by_num_documents` | Whether to weight datasets by document count |
| `weighted_sampler_alpha` | Controls smoothing for weighted sampling |

Sources: [configs/local_setup.yml:1-27](), [configs/eleutherai_cluster.yml:1-30](), [configs/local_setup_wandb.yml:1-30]()

## Model Configuration Files

Model configuration files define the model architecture, training parameters, and optimization settings. GPT-NeoX provides example configurations for models of different sizes (2.7B, 6.7B, 13B, 175B parameters).

### Key Configuration Categories

```mermaid
graph TD
    subgraph "Model Configuration Components"
        ModelConfig["Model Configuration File"] --> ModelArch["Model Architecture\n(hidden_size, num_layers, etc.)"]
        ModelConfig --> Parallelism["Parallelism Settings\n(pipe_parallel_size, model_parallel_size)"]
        ModelConfig --> Optim["Optimizer Settings\n(lr, weight_decay, etc.)"]
        ModelConfig --> Training["Training Settings\n(train_iters, batch_size, etc.)"]
        ModelConfig --> Precision["Precision Settings\n(fp16 parameters)"]
        ModelConfig --> Logging["Logging Settings\n(log_interval, eval_interval, etc.)"]
    end
```

### Example: Model Architecture Configuration

```yaml
# Model settings section from 6-7B.yml
{
  "num_layers": 32,
  "hidden_size": 4096,
  "num_attention_heads": 32,
  "seq_length": 2048,
  "max_position_embeddings": 2048,
  "norm": "layernorm",
  "pos_emb": "rotary",
  "no_weight_tying": true
}
```

Sources: [configs/2-7B.yml:1-94](), [configs/6-7B.yml:1-93](), [configs/13B.yml:1-95](), [configs/175B.yml:1-93]()

## Key Configuration Parameters by Category

### Model Architecture Parameters

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `num_layers` | Number of transformer layers | 32 |
| `hidden_size` | Dimension of hidden layers | 4096 |
| `num_attention_heads` | Number of attention heads | 32 |
| `seq_length` | Maximum sequence length | 2048 |
| `pos_emb` | Positional embedding type | "rotary" |
| `norm` | Normalization type | "layernorm" |

### Parallelism Parameters

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `pipe_parallel_size` | Number of pipeline stages | 1 |
| `model_parallel_size` | Tensor model parallelism size | 1 |
| `output_layer_parallelism` | Parallelism type for output layer | "column" |

### Optimization Parameters

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `optimizer.type` | Optimizer type | "Adam" |
| `optimizer.params.lr` | Learning rate | 0.00012 |
| `optimizer.params.betas` | Adam beta parameters | [0.9, 0.95] |
| `min_lr` | Minimum learning rate for scheduling | 0.000012 |
| `weight_decay` | Weight decay coefficient | 0.1 |
| `gradient_clipping` | Gradient clipping threshold | 1.0 |

Sources: [configs/6-7B.yml:3-67](), [configs/13B.yml:3-68]()

## Combining Configuration Files

Multiple configuration files can be combined to create a complete configuration. When combining files, later files override values from earlier files. This allows for a modular approach to configuration:

```mermaid
flowchart LR
    subgraph "Configuration Loading Process"
        BaseFile["Base Config\n(local_setup.yml)"] --> |load first| NeoXArgs
        ModelFile["Model Config\n(6-7B.yml)"] --> |load second, overrides base| NeoXArgs
        CustomFile["Custom Overrides\n(custom.yml)"] --> |load last, overrides previous| NeoXArgs
        NeoXArgs --> |instantiates| TrainingSystem["Training System"]
    end
```

### Example Command to Combine Configurations

When running GPT-NeoX, you specify configuration files through the command line:

```bash
python deepy.py train.py configs/local_setup.yml configs/6-7B.yml
```

This command first loads `local_setup.yml` for environment settings, then `6-7B.yml` for model settings, with the latter overriding any duplicate parameters.

Sources: [megatron/neox_arguments/__init__.py:17-19]()

## Special Configuration Options

### Zero Optimization Settings

The `zero_optimization` parameter configures DeepSpeed's ZeRO (Zero Redundancy Optimizer) settings:

```yaml
"zero_optimization": {
  "stage": 1,
  "allgather_partitions": true,
  "allgather_bucket_size": 500000000,
  "overlap_comm": true,
  "reduce_scatter": true,
  "reduce_bucket_size": 500000000,
  "contiguous_gradients": true
}
```

### Data Loading Configuration

```yaml
"train_micro_batch_size_per_gpu": 4,
"data_impl": "mmap"
```

### Activation Checkpointing

```yaml
"checkpoint_activations": true,
"checkpoint_num_layers": 1,
"partition_activations": true,
"synchronize_each_layer": true
```

Sources: [configs/6-7B.yml:40-60](), [configs/2-7B.yml:42-60]()

## Configuration Validation

When configuration files are loaded, the `NeoXArgs` class validates the parameters to ensure they have the correct types and values. It also calculates derived parameters based on the provided configuration.

For example, when you set `hidden_size` and `num_attention_heads`, the system automatically calculates the size per attention head.

Sources: [megatron/neox_arguments/__init__.py:10-11]()

## Configuration for Different Cluster Environments

GPT-NeoX provides example configuration files for different computing environments:

1. **Local Setup** (`local_setup.yml`): For local development and testing
2. **EleutherAI Cluster** (`eleutherai_cluster.yml`): For the EleutherAI research cluster
3. **WandB Integration** (`local_setup_wandb.yml`): Adds Weights & Biases monitoring

### Example: EleutherAI Cluster Configuration

```yaml
{
  "train_data_paths": ["/mnt/ssd-1/data/enwik8/enwik8_text_document"],
  "valid_data_paths": ["/mnt/ssd-1/data/enwik8/enwik8_val_text_document"],
  "test_data_paths": ["/mnt/ssd-1/data/enwik8/enwik8_test_text_document"],
  "vocab_file": "/mnt/ssd-1/data/gpt2-vocab.json",
  "merge_file": "/mnt/ssd-1/data/gpt2-merges.txt",
  "save": "/mnt/ssd-1/checkpoints",
  "load": "/mnt/ssd-1/checkpoints",
  "tensorboard_dir": "/mnt/ssd-1/tensorboard",
  "log_dir": "/mnt/ssd-1/logs",
  "wandb_team": "eleutherai",
  "wandb_project": "neox",
  "wandb_group": "example"
}
```

Sources: [configs/eleutherai_cluster.yml:1-30](), [configs/local_setup_wandb.yml:1-30]()

## Best Practices for Configuration Files

1. **Start with provided templates**: Use the example configurations as starting points
2. **Separate environment and model configurations**: Keep environment-specific settings separate from model architecture settings
3. **Create modular configurations**: Split configurations into logical components that can be combined
4. **Document your configurations**: Add comments to explain non-obvious settings
5. **Version control your configurations**: Track configuration changes alongside code changes

By following these guidelines and understanding the configuration system, you can efficiently train different model architectures in various computing environments using GPT-NeoX.

---

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/llama/13B.yml](configs/llama/13B.yml)
- [configs/llama/30B.yml](configs/llama/30B.yml)
- [configs/llama/65B.yml](configs/llama/65B.yml)
- [configs/llama/7B.yml](configs/llama/7B.yml)
- [configs/llama/train_config.yml](configs/llama/train_config.yml)
- [configs/llama2/13B.yml](configs/llama2/13B.yml)
- [configs/llama2/70B.yml](configs/llama2/70B.yml)
- [configs/llama2/7B.yml](configs/llama2/7B.yml)
- [megatron/model/__init__.py](megatron/model/__init__.py)
- [megatron/model/activations.py](megatron/model/activations.py)
- [megatron/model/gmlp.py](megatron/model/gmlp.py)
- [megatron/model/gpt2_model.py](megatron/model/gpt2_model.py)
- [megatron/model/transformer.py](megatron/model/transformer.py)
- [megatron/model/utils.py](megatron/model/utils.py)
- [megatron/mpu/__init__.py](megatron/mpu/__init__.py)
- [megatron/mpu/layers.py](megatron/mpu/layers.py)

</details>



This document provides a detailed overview of the model architecture used in GPT-NeoX. It covers the core transformer design, component implementations, and architectural variations supported by the framework. For information about configuring the model, see [Configuration System](#2), and for details on parallelism strategies, see [Parallelism and Distributed Training](#5).

## High-Level Architecture Overview

GPT-NeoX implements a transformer-based language model architecture inspired by the GPT family of models. The architecture is designed to be flexible, supporting various model sizes, attention mechanisms, and architectural variants while being optimized for distributed training across multiple GPUs.

```mermaid
graph TD
    subgraph "GPT-NeoX Model Architecture"
        Input["Input Tokens"] --> Embed["Embedding Layer"]
        Embed --> TransStack["Transformer Layer Stack"]
        TransStack --> FinalNorm["Final LayerNorm"]
        FinalNorm --> Output["Output Layer"]
        Output --> Logits["Output Logits"]
        
        subgraph "Transformer Layer Stack Details"
            Layer1["Transformer Layer 1"]
            Layer2["Transformer Layer 2"]
            LayerN["Transformer Layer N"]
            
            Layer1 --> Layer2
            Layer2 --> |"..."| LayerN
        end
    end
```

Sources:
- [megatron/model/gpt2_model.py:96-414]()
- [megatron/model/transformer.py:962-984]()

## Main Model Class

The main model class is `GPT2ModelPipe`, which inherits from DeepSpeed's `PipelineModule` to support pipeline parallelism. This class constructs the model as a sequence of layers and manages the flow of data through the model during training and inference.

```mermaid
flowchart TD
    subgraph "GPT2ModelPipe Construction"
        Init["__init__()"] --> InitSpecs["init_specs()"]
        InitSpecs --> CreateEmbed["Create Embedding Layer"]
        CreateEmbed --> CreateTransformers["Create Transformer Layers"]
        CreateTransformers --> CreateNorm["Create Final Norm"]
        CreateNorm --> CreateOutput["Create Output Layer"]
    end

    subgraph "Layer Types"
        TransformerLayer["ParallelTransformerLayerPipe"]
        GMLPBlock["GMLPBlock"]
        RWKVLayer["RWKVResidualLayerPipe"]
        MambaLayer["ParallelMambaResidualLayerPipe"]
    end
    
    CreateTransformers --> TransformerLayer
    CreateTransformers --> GMLPBlock
    CreateTransformers --> RWKVLayer
    CreateTransformers --> MambaLayer
```

The `GPT2ModelPipe` class:
- Creates layer specifications for the model components
- Supports multiple layer types (transformer, GMLP, RWKV, Mamba)
- Manages weight tying between embedding and output layers
- Provides methods for switching between training and inference modes

Sources:
- [megatron/model/gpt2_model.py:96-183]()
- [megatron/model/gpt2_model.py:183-344]()
- [megatron/model/gpt2_model.py:345-380]()

## Transformer Layer Implementation

The core building block of the model is the `ParallelTransformerLayer` class, which implements a single transformer layer with support for model parallelism.

```mermaid
graph TD
    subgraph "ParallelTransformerLayer"
        Input["Layer Input"] --> InputNorm["Input LayerNorm"]
        InputNorm --> Attention["Self-Attention"]
        Attention --> |"output, bias"| BiasDropout1["Bias Dropout Add"]
        Input --> |"residual connection"| BiasDropout1
        BiasDropout1 --> MLPNorm["MLP LayerNorm"]
        MLPNorm --> MLP["MLP Block"]
        MLP --> |"output, bias"| BiasDropout2["Bias Dropout Add"]
        BiasDropout1 --> |"residual connection"| BiasDropout2
        BiasDropout2 --> Output["Layer Output"]
    end
```

Key components of the transformer layer:
- Input layer normalization (RMSNorm, LayerNorm)
- Self-attention mechanism with bias dropout
- MLP (feed-forward network) with bias dropout
- Residual connections around both attention and MLP blocks

The layer supports various features:
- Activation checkpointing for memory efficiency
- Different normalization types (LayerNorm, RMSNorm)
- Optional bias in different components
- Pre-layer normalization architecture
- Support for caching key/value states during inference

Sources:
- [megatron/model/transformer.py:962-1096]()
- [megatron/model/norms.py]() (not shown in file list but referenced)

## Self-Attention Implementation

The self-attention mechanism is implemented in the `ParallelSelfAttention` class, which supports various attention types and optimizations.

```mermaid
flowchart TD
    subgraph "ParallelSelfAttention Forward Flow"
        Input["Hidden States"] --> QKV["Query Key Value Projection"]
        QKV --> |"split"| Q["Query Layer"]
        QKV --> |"split"| K["Key Layer"]
        QKV --> |"split"| V["Value Layer"]

        Q --> |"optional"| QKNorm["QK LayerNorm"]
        K --> |"optional"| QKNorm
        
        Q --> |"optional"| RoPE["Rotary Positional Encoding"]
        K --> |"optional"| RoPE
        
        subgraph "Attention Computation"
            direction TB
            Q2["Query"] --> |"matrix multiply"| AS["Attention Scores"]
            K2["Key"] --> |"matrix multiply"| AS
            AS --> |"+ optional alibi"| AM["Apply Attention Mask"]
            AM --> |"softmax"| AW["Attention Weights"]
            AW --> |"dropout"| AWD["Attention Weights with Dropout"]
            AWD --> |"matrix multiply"| C["Context Layer"]
            V2["Value"] --> C
        end
        
        C --> OutputProj["Output Projection"]
        OutputProj --> Output["Output, Bias"]
    end
```

The self-attention implementation includes:
- Support for various attention types:
  - Standard attention with optimized kernels
  - Flash Attention for performance
  - Sparse attention patterns (fixed, variable, local, BigBird, BSLongformer)
- Support for different positional embedding schemes:
  - Rotary Position Embeddings (RoPE)
  - ALiBi (Attention with Linear Biases)
  - Relative positional encoding
- Grouped-Query Attention (GQA) implementation for efficient inference
- Key-value caching for faster generation
- Optimized implementations with fused kernels

Sources:
- [megatron/model/transformer.py:322-959]()
- [megatron/model/positional_embeddings.py]() (not shown in file list but referenced)
- [megatron/model/utils.py:261-361]()

## MLP Implementation

The feed-forward network is implemented in the `ParallelMLP` class, which supports various activation functions and model parallel training.

```mermaid
graph TD
    subgraph "ParallelMLP"
        Input["Hidden States"] --> Linear1["ColumnParallelLinear"]
        Linear1 --> |"output, bias"| Activation["Activation Function"]
        Activation --> Linear2["RowParallelLinear"]
        Linear2 --> Output["Output, Bias"]
    end
```

Key components of the MLP:
- First linear layer (expands dimension)
- Activation function
- Second linear layer (contracts dimension)
- Support for various activation functions:
  - GELU (with optional bias fusion)
  - SwiGLU
  - Gated variants (GeGLU, ReGLU)
- Support for model parallelism through specialized parallel linear layers

The MLP size is typically 4x the hidden size, though this can be configured through `intermediate_size` or `expansion_factor` parameters.

Sources:
- [megatron/model/transformer.py:90-187]()
- [megatron/model/activations.py:27-67]()

## Parallel Linear Layers

GPT-NeoX uses specialized parallel linear layers to distribute model parameters across multiple GPUs. These are fundamental to enabling model parallelism.

```mermaid
graph LR
    subgraph "Parallel Linear Layers"
        CPL["ColumnParallelLinear"]
        RPL["RowParallelLinear"]
    end
    
    subgraph "ColumnParallelLinear"
        CInput["Input [s, b, h]"] --> CSplit["Split Output Dimension"]
        CSplit --> CCompute["Compute on Each GPU"]
        CCompute --> COut["Output [s, b, h/p]"]
    end
    
    subgraph "RowParallelLinear"
        RInput["Input [s, b, h/p]"] --> RCompute["Compute on Each GPU"]
        RCompute --> RAll["All-Reduce across GPUs"]
        RAll --> ROut["Output [s, b, h]"]
    end
```

These specialized layers enable tensor parallelism:
- `ColumnParallelLinear`: Splits the output dimension across GPUs
- `RowParallelLinear`: Splits the input dimension across GPUs
- Each performs a portion of the computation and handles the necessary communication

Sources:
- [megatron/mpu/layers.py:383-589]() (ColumnParallelLinear)
- [megatron/mpu/layers.py:591-879]() (RowParallelLinear)
- [megatron/model/utils.py:415-429]()

## Positional Embedding Schemes

GPT-NeoX supports multiple positional embedding schemes to provide the model with position information.

```mermaid
graph TD
    subgraph "Positional Embedding Options"
        RoPE["Rotary Position Embedding (RoPE)"]
        ALiBi["Attention with Linear Biases (ALiBi)"]
        RPE["Relative Position Encoding (RPE)"]
    end
    
    RoPE --> |"applies to"| QueryKey["Query and Key Vectors"]
    ALiBi --> |"adds bias to"| AttScores["Attention Scores Matrix"]
    RPE --> |"adds bias to"| AttScores
```

### Rotary Position Embeddings (RoPE)
- Rotates query and key vectors based on their positions
- Enables the model to have relative positional awareness
- Can be applied to all or a fraction of the hidden dimensions (controlled by `rotary_pct`)
- Base frequency can be controlled via `rotary_emb_base`

### ALiBi
- Adds a learned bias to attention scores based on the distance between tokens
- Bias decreases linearly with distance
- Enables better extrapolation to longer sequences than seen during training

### Relative Position Encoding (RPE)
- Uses a learned bias for each relative position
- Applied to attention scores

Sources:
- [megatron/model/transformer.py:428-457]() (RoPE configuration)
- [megatron/model/transformer.py:580-586]() (ALiBi application)
- [megatron/model/positional_embeddings.py]() (not shown in file list but referenced)
- [megatron/mpu/layers.py:215-321]() (ParallelRelativePositionBias)

## Alternative Architecture Blocks

GPT-NeoX supports alternative architecture blocks that can replace the standard transformer layers in certain positions.

```mermaid
graph TD
    subgraph "Alternative Architecture Blocks"
        GMLP["GMLP Block"]
        RWKV["RWKV Residual Layer"]
        Mamba["Mamba Residual Layer"]
    end
    
    subgraph "GMLP Architecture"
        GInput["Input"] --> GNorm["LayerNorm"]
        GNorm --> GLinear["Linear Projection"]
        GLinear --> GActivation["Activation"]
        GActivation --> GSGU["Spatial Gating Unit"]
        GSGU --> GOutput["Output"]
    end
```

### GMLP Block
- Gated MLP architecture that replaces attention with a gating mechanism
- Uses a Spatial Gating Unit (SGU) for token interaction
- Can optionally include a small attention component (aMLP variant)

### RWKV Block
- Receptance Weighted Key Value architecture
- Linear attention alternative with recurrent formulation
- Enables efficient training and inference

### Mamba Block
- State space model architecture
- Selective state space model with fast inference
- Alternative to attention that scales linearly with sequence length

These blocks can be specified in the `attention_config` parameter to replace standard transformer layers at specific positions.

Sources:
- [megatron/model/gpt2_model.py:243-287]() (Alternative layer specifications)
- [megatron/model/gmlp.py:28-141]() (GMLP implementation)

## Model Configuration Examples

GPT-NeoX includes configuration files for various model sizes and architectures. Here are examples of key configurations:

### LLaMA Architecture

The LLaMA architecture uses:
- RMSNorm instead of LayerNorm
- SwiGLU activation functions
- Rotary position embeddings
- No bias terms in attention and norm layers

```
# LLaMA 7B Configuration Example
{
  "num_layers": 32,
  "hidden_size": 4096,
  "intermediate_size": 32768,
  "num_attention_heads": 32,
  "pos_emb": "rotary",
  "rotary_pct": 1,
  "norm": "rmsnorm",
  "activation": "swiglu",
  "use_bias_in_norms": false,
  "use_bias_in_attn_linear": false
}
```

### LLaMA 2 Architecture

LLaMA 2 builds on LLaMA with:
- Grouped-Query Attention (GQA) for efficiency
- Longer context lengths (up to 4096 tokens)
- Flash Attention for performance

```
# LLaMA 2 70B Configuration Example
{
  "num_layers": 80,
  "hidden_size": 8192,
  "intermediate_size": 86016,
  "num_attention_heads": 64,
  "num_kv_heads": 8,
  "seq_length": 4096,
  "pos_emb": "rotary",
  "attention_config": [[["flash"], 80]]
}
```

Sources:
- [configs/llama/7B.yml:1-28]()
- [configs/llama2/70B.yml:1-31]()

## Model Initialization and Forward Pass

The model initialization process involves:
1. Creating the embedding layer
2. Building the transformer layers based on the configuration
3. Creating the final layernorm and output layer
4. Setting up pipeline stages for distributed training

During the forward pass:
1. Input tokens are processed by the embedding layer
2. Each transformer layer processes the tokens sequentially
3. The final layernorm is applied
4. The output layer projects to vocabulary logits

```mermaid
sequenceDiagram
    participant input as "Input Tokens"
    participant embed as "Embedding Layer"
    participant trans as "Transformer Layers"
    participant norm as "Final LayerNorm"
    participant output as "Output Layer"
    participant loss as "Loss Function"
    
    input->>embed: token_ids
    embed->>trans: hidden_states
    trans->>norm: hidden_states
    norm->>output: normalized_states
    output->>loss: logits
    
    note over trans: Cache key/values during inference
```

The model supports different modes:
- **Training mode**: Disables KV caching, enables parallel output for efficient loss computation
- **Inference mode**: Enables KV caching for faster generation, disables parallel output to gather logits

Sources:
- [megatron/model/gpt2_model.py:183-344]() (Layer initialization)
- [megatron/model/gpt2_model.py:351-373]() (Inference/training mode)

## Memory Optimizations

GPT-NeoX implements several memory optimizations to enable training of large models:

1. **Activation Checkpointing**: Saves memory by recomputing activations during the backward pass
2. **Mixed Precision Training**: Uses lower precision (FP16/BF16) for computation while maintaining FP32 for certain operations
3. **Model Parallelism**: Splits the model across multiple GPUs
4. **Bias Dropout Fusion**: Fuses bias addition and dropout operations for efficiency
5. **Fused Kernel Optimizations**: Uses optimized CUDA kernels for common operations

```mermaid
graph TD
    subgraph "Memory Optimization Techniques"
        AC["Activation Checkpointing"]
        MP["Model Parallelism"]
        FK["Fused Kernels"]
        BF["Bias Fusion"]
    end
    
    AC --> |"controls via"| CInterval["checkpoint_num_layers"]
    MP --> TD["Tensor Distribution"]
    FK --> FA["Flash Attention"]
    FK --> |"includes"| FRoPE["Fused RoPE"]
    FK --> |"includes"| FBD["Fused Bias Dropout"]
```

Sources:
- [megatron/model/transformer.py:45-49]() (Fused operations)
- [megatron/model/transformer.py:1047-1096]() (Bias dropout fusion)
- [megatron/model/fused_rope.py]() (not shown in file list but referenced)

---

# Page: Transformer Layer

# Transformer Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [megatron/fused_kernels/__init__.py](megatron/fused_kernels/__init__.py)
- [megatron/model/__init__.py](megatron/model/__init__.py)
- [megatron/model/gpt2_model.py](megatron/model/gpt2_model.py)
- [megatron/model/transformer.py](megatron/model/transformer.py)
- [megatron/model/utils.py](megatron/model/utils.py)
- [megatron/mpu/__init__.py](megatron/mpu/__init__.py)
- [megatron/mpu/layers.py](megatron/mpu/layers.py)
- [tests/model/test_fused_kernels.py](tests/model/test_fused_kernels.py)

</details>



This page documents the implementation of the transformer layer in GPT-NeoX, which is the core building block of the model architecture. The transformer layer processes sequences of tokens through self-attention and feed-forward neural networks to generate contextual representations.

For information about positional embeddings used in the transformer, see [Positional Embeddings](#3.2). For details on the overall model architecture, see [Model Architecture](#3).

## Overview

The `ParallelTransformerLayer` class implements a single transformer layer with model parallelism support. It follows the standard transformer architecture with self-attention and feed-forward networks, but is optimized for distributed training across multiple GPUs.

```mermaid
flowchart TD
    subgraph "ParallelTransformerLayer"
        Input["Input [s, b, h]"] --> InputLN["Input LayerNorm"]
        InputLN --> Attention["ParallelSelfAttention"]
        Attention --> DropAdd1["Dropout + Residual"]
        DropAdd1 --> PostLN["Post-Attention LayerNorm"]
        PostLN --> MLP["ParallelMLP"]
        MLP --> DropAdd2["Dropout + Residual"]
        DropAdd2 --> Output["Output [s, b, h]"]
    end
```

Sources: [megatron/model/transformer.py:962-1080](). [megatron/model/gpt2_model.py:275-287]()

## Implementation Details

The transformer layer in GPT-NeoX is implemented through two main classes:

1. `ParallelTransformerLayer`: The main transformer layer class
2. `ParallelSelfAttention`: The self-attention mechanism
3. `ParallelMLP`: The feed-forward network

### ParallelTransformerLayer

The `ParallelTransformerLayer` class takes input with shape `[sequence_length, batch_size, hidden_size]` and returns output of the same shape. It implements the standard transformer architecture with pre-layer normalization.

```mermaid
classDiagram
    class ParallelTransformerLayer {
        +input_layernorm
        +attention
        +post_attention_layernorm
        +mlp
        +hidden_dropout
        +bias_dropout_fusion
        +forward(hidden_states, attention_mask, layer_past)
    }
    
    ParallelTransformerLayer --> ParallelSelfAttention: contains
    ParallelTransformerLayer --> ParallelMLP: contains
    ParallelTransformerLayer --> LayerNorm: contains
```

Sources: [megatron/model/transformer.py:962-1080]()

Key components of the `ParallelTransformerLayer`:

1. **Input LayerNorm**: Normalizes the input before passing it to the attention layer
2. **Self-Attention**: Processes the normalized input through the attention mechanism
3. **Post-Attention LayerNorm**: Normalizes the output of the attention layer before passing it to the MLP
4. **MLP**: Processes the normalized attention output through a feed-forward network
5. **Residual Connections**: Adds the input to the output of each sub-layer (attention and MLP)
6. **Dropout**: Applied to the outputs of both the attention and MLP layers

The forward pass of the transformer layer follows this sequence:

```mermaid
sequenceDiagram
    participant Input
    participant LayerNorm1 as "Input LayerNorm"
    participant Attention as "Self-Attention"
    participant Residual1 as "Residual Connection 1"
    participant LayerNorm2 as "Post-Attention LayerNorm"
    participant MLP
    participant Residual2 as "Residual Connection 2"
    participant Output
    
    Input->>LayerNorm1: hidden_states
    LayerNorm1->>Attention: normalized_input
    Attention->>Residual1: attention_output
    Input->>Residual1: hidden_states (residual)
    Residual1->>LayerNorm2: attention_output + hidden_states
    LayerNorm2->>MLP: normalized_attention_output
    MLP->>Residual2: mlp_output
    Residual1->>Residual2: attention_output + hidden_states (residual)
    Residual2->>Output: final_output
```

Sources: [megatron/model/transformer.py:1082-1146]()

### ParallelSelfAttention

The `ParallelSelfAttention` class implements the multi-head self-attention mechanism with model parallelism support. It splits the attention heads across multiple GPUs to enable training larger models.

```mermaid
classDiagram
    class ParallelSelfAttention {
        +query_key_value: ColumnParallelLinear
        +dense: RowParallelLinear
        +attention_dropout: Dropout
        +rotary_emb: RotaryEmbedding
        +alibi_embed: AliBi
        +forward(hidden_states, attention_mask, layer_past)
    }
    
    ParallelSelfAttention --> ColumnParallelLinear: contains
    ParallelSelfAttention --> RowParallelLinear: contains
    ParallelSelfAttention --> RotaryEmbedding: optional
    ParallelSelfAttention --> AliBi: optional
```

Sources: [megatron/model/transformer.py:322-959]()

The attention mechanism supports several variants:

1. **Standard Attention**: The default attention mechanism
2. **Flash Attention**: A more memory-efficient attention implementation
3. **Sparse Attention**: Various sparse attention patterns (fixed, variable, local, bigbird, bslongformer)
4. **Grouped Query Attention (GQA)**: Allows for different numbers of key/value heads vs. query heads

The attention computation follows these steps:

```mermaid
flowchart TD
    Input["Input [s, b, h]"] --> QKV["Query-Key-Value Projection"]
    QKV --> |"Query"| Q["Query [s, b, np, hn]"]
    QKV --> |"Key"| K["Key [s, b, np, hn]"]
    QKV --> |"Value"| V["Value [s, b, np, hn]"]
    
    subgraph "Positional Encoding (Optional)"
        Q --> |"If rotary"| RotQ["Apply Rotary Embeddings"]
        K --> |"If rotary"| RotK["Apply Rotary Embeddings"]
    end
    
    RotQ --> QK["QK^T / sqrt(d_k)"]
    RotK --> QK
    
    QK --> |"If alibi"| Alibi["Add AliBi Bias"]
    Alibi --> Mask["Apply Attention Mask"]
    QK --> |"If not alibi"| Mask
    
    Mask --> Softmax["Softmax"]
    Softmax --> Dropout["Attention Dropout"]
    Dropout --> AV["Attention * Value"]
    V --> AV
    
    AV --> Proj["Output Projection"]
    Proj --> Output["Output [s, b, h]"]
```

Sources: [megatron/model/transformer.py:527-625](), [megatron/model/transformer.py:627-744](), [megatron/model/transformer.py:746-766]()

### ParallelMLP

The `ParallelMLP` class implements the feed-forward network in the transformer layer with model parallelism support. It projects the input to a higher dimension, applies a non-linear activation function, and projects back to the original dimension.

```mermaid
classDiagram
    class ParallelMLP {
        +linear1: ColumnParallelLinear
        +activation_func: Function
        +linear2: RowParallelLinear
        +forward(hidden_states)
    }
    
    ParallelMLP --> ColumnParallelLinear: contains
    ParallelMLP --> RowParallelLinear: contains
```

Sources: [megatron/model/transformer.py:90-187]()

The MLP computation follows these steps:

```mermaid
flowchart LR
    Input["Input [s, b, h]"] --> Linear1["Linear1 [s, b, 4h]"]
    Linear1 --> Activation["Activation Function"]
    Activation --> Linear2["Linear2 [s, b, h]"]
    Linear2 --> Output["Output [s, b, h]"]
```

Sources: [megatron/model/transformer.py:173-187]()

## Model Parallelism

GPT-NeoX implements model parallelism to distribute the transformer layer across multiple GPUs. This is achieved through specialized parallel linear layers:

1. `ColumnParallelLinear`: Splits the output dimension across GPUs
2. `RowParallelLinear`: Splits the input dimension across GPUs

```mermaid
flowchart TD
    subgraph "Model Parallelism"
        subgraph "GPU 0"
            QKV0["QKV Projection (Part 0)"]
            MLP0["MLP Projection (Part 0)"]
        end
        
        subgraph "GPU 1"
            QKV1["QKV Projection (Part 1)"]
            MLP1["MLP Projection (Part 1)"]
        end
        
        subgraph "GPU 2"
            QKV2["QKV Projection (Part 2)"]
            MLP2["MLP Projection (Part 2)"]
        end
        
        Input --> QKV0
        Input --> QKV1
        Input --> QKV2
        
        QKV0 --> AllGather
        QKV1 --> AllGather
        QKV2 --> AllGather
        
        AllGather --> MLP0
        AllGather --> MLP1
        AllGather --> MLP2
        
        MLP0 --> ReduceScatter
        MLP1 --> ReduceScatter
        MLP2 --> ReduceScatter
        
        ReduceScatter --> Output
    end
```

Sources: [megatron/mpu/layers.py:383-588](), [megatron/mpu/layers.py:591-1000]()

## Optimizations

GPT-NeoX implements several optimizations to improve the performance and memory efficiency of the transformer layer:

### Fused Operations

1. **Bias + Dropout + Add**: Combines bias addition, dropout, and residual connection into a single operation
2. **Fused Softmax**: Optimized softmax implementation for attention
3. **Fused Rotary Embeddings**: Optimized implementation of rotary positional embeddings

```mermaid
flowchart LR
    subgraph "Standard Implementation"
        A1["Add Bias"] --> D1["Apply Dropout"] --> R1["Add Residual"]
    end
    
    subgraph "Fused Implementation"
        F["Fused Bias+Dropout+Add"]
    end
```

Sources: [megatron/model/fused_bias_dropout.py](), [megatron/model/fused_softmax.py](), [megatron/model/fused_rope.py]()

### Flash Attention

Flash Attention is a memory-efficient attention implementation that reduces the memory footprint by computing attention in tiles and avoiding materializing the full attention matrix.

```mermaid
flowchart TD
    subgraph "Standard Attention"
        QK1["Compute QK^T"] --> SM1["Softmax"] --> AV1["Compute Attention*V"]
    end
    
    subgraph "Flash Attention"
        Tiling["Compute in Tiles"] --> Fused["Fused QK^T+Softmax+AV"]
    end
```

Sources: [megatron/model/transformer.py:627-744]()

### Sequence Parallelism

Sequence parallelism splits the sequence dimension across GPUs, allowing for processing longer sequences and reducing the memory requirements per GPU.

```mermaid
flowchart TD
    subgraph "Sequence Parallelism"
        subgraph "GPU 0"
            Seq0["Sequence Chunk 0"]
        end
        
        subgraph "GPU 1"
            Seq1["Sequence Chunk 1"]
        end
        
        subgraph "GPU 2"
            Seq2["Sequence Chunk 2"]
        end
        
        Input --> Seq0
        Input --> Seq1
        Input --> Seq2
        
        Seq0 --> AllGather
        Seq1 --> AllGather
        Seq2 --> AllGather
        
        AllGather --> Process
        
        Process --> ReduceScatter
        
        ReduceScatter --> Output
    end
```

Sources: [megatron/model/utils.py:397-412]()

## Integration with GPT2ModelPipe

The `ParallelTransformerLayer` is integrated into the `GPT2ModelPipe` class, which implements the full GPT-2 model with pipeline parallelism. The `GPT2ModelPipe` class creates multiple transformer layers and connects them in sequence.

```mermaid
flowchart TD
    subgraph "GPT2ModelPipe"
        Embed["Embedding Layer"] --> PreTrans["Pre-Transformer Block"]
        PreTrans --> TL0["Transformer Layer 0"]
        TL0 --> TL1["Transformer Layer 1"]
        TL1 --> "..." --> TLN["Transformer Layer N"]
        TLN --> PostTrans["Post-Transformer Block"]
        PostTrans --> Norm["Final LayerNorm"]
        Norm --> LMHead["Language Model Head"]
    end
```

Sources: [megatron/model/gpt2_model.py:96-343]()

## Configuration Options

The transformer layer in GPT-NeoX supports various configuration options:

| Option | Description |
|--------|-------------|
| `attention_config` | Specifies the attention type for each layer (global, flash, sparse) |
| `pos_emb` | Positional embedding type (none, rotary, alibi, rpe) |
| `num_attention_heads` | Number of attention heads |
| `num_kv_heads` | Number of key/value heads (for GQA) |
| `hidden_size` | Size of the hidden dimension |
| `use_bias_in_attn_linear` | Whether to use bias in attention linear projections |
| `use_bias_in_mlp` | Whether to use bias in MLP linear projections |
| `use_qk_layernorm` | Whether to apply layer normalization to query and key |
| `attention_dropout` | Dropout probability for attention weights |
| `hidden_dropout` | Dropout probability for hidden states |
| `activation` | Activation function for the MLP (gelu, relu, swiglu) |
| `sparsity_config` | Configuration for sparse attention |
| `sliding_window_width` | Width of the sliding window for local attention |

Sources: [megatron/model/transformer.py:962-1080]()

## Attention Types

GPT-NeoX supports multiple attention types that can be configured for each layer:

1. **Global Attention**: Standard full attention where each token attends to all other tokens
2. **Flash Attention**: Memory-efficient attention implementation
3. **Sparse Attention**: Various sparse attention patterns
   - Fixed: Fixed sparse attention pattern
   - Variable: Variable sparse attention pattern
   - Local: Local sliding window attention
   - BigBird: BigBird sparse attention pattern
   - BSLongformer: Longformer sparse attention pattern

```mermaid
flowchart TD
    subgraph "Attention Types"
        Global["Global Attention"] --> |"Full O(n²) attention"| Full["Full Attention Matrix"]
        Flash["Flash Attention"] --> |"Memory-efficient"| Full
        Sparse["Sparse Attention"] --> |"Reduced complexity"| Patterns["Sparse Patterns"]
        
        Patterns --> Fixed["Fixed Pattern"]
        Patterns --> Variable["Variable Pattern"]
        Patterns --> Local["Local Window"]
        Patterns --> BigBird["BigBird"]
        Patterns --> BSLongformer["BSLongformer"]
    end
```

Sources: [megatron/model/utils.py:261-361]()

## Positional Embeddings

The transformer layer supports various positional embedding schemes:

1. **Rotary Positional Embeddings (RoPE)**: Applies rotation to the query and key vectors
2. **AliBi**: Adds a bias to the attention scores based on relative positions
3. **Relative Position Bias (RPE)**: Adds a learned bias based on relative positions

```mermaid
flowchart TD
    subgraph "Positional Embeddings"
        RoPE["Rotary Positional Embeddings"] --> |"Rotate Q,K"| QK["Query-Key Computation"]
        AliBi["AliBi"] --> |"Add bias"| Scores["Attention Scores"]
        RPE["Relative Position Bias"] --> |"Add bias"| Scores
    end
```

Sources: [megatron/model/positional_embeddings.py](), [megatron/model/transformer.py:427-457]()

## Conclusion

The transformer layer is the core building block of the GPT-NeoX architecture. It implements the standard transformer architecture with self-attention and feed-forward networks, but with optimizations for distributed training across multiple GPUs. The implementation supports various attention types, positional embedding schemes, and optimization techniques to improve performance and memory efficiency.

---

# Page: Positional Embeddings

# Positional Embeddings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [configs/1-3B-transformer-engine.yml](configs/1-3B-transformer-engine.yml)
- [megatron/model/__init__.py](megatron/model/__init__.py)
- [megatron/model/fused_layer_norm.py](megatron/model/fused_layer_norm.py)
- [megatron/model/gpt2_model.py](megatron/model/gpt2_model.py)
- [megatron/model/norms.py](megatron/model/norms.py)
- [megatron/model/positional_embeddings.py](megatron/model/positional_embeddings.py)
- [megatron/model/transformer.py](megatron/model/transformer.py)
- [megatron/model/transformer_engine.py](megatron/model/transformer_engine.py)
- [megatron/model/utils.py](megatron/model/utils.py)
- [megatron/mpu/__init__.py](megatron/mpu/__init__.py)
- [megatron/mpu/layers.py](megatron/mpu/layers.py)
- [requirements/requirements-transformerengine.txt](requirements/requirements-transformerengine.txt)
- [tests/README.md](tests/README.md)

</details>



This document details the various positional embedding techniques supported in the GPT-NeoX codebase. Positional embeddings are critical components in transformer architectures that inject information about the sequence position of tokens, enabling the model to understand the order of tokens despite the permutation-invariant nature of attention mechanisms.

## Overview of Positional Embeddings in GPT-NeoX

GPT-NeoX supports multiple positional embedding strategies with different computational properties and inductive biases:

```mermaid
graph TD
    subgraph "Positional Embeddings in GPT-NeoX"
        pos["Positional Embeddings"] --> sinusoidal["Sinusoidal Embeddings"]
        pos --> rotary["Rotary Position Embeddings (RoPE)"]
        pos --> alibi["Attention with Linear Biases (ALiBi)"]
        pos --> rpe["T5 Relative Position Bias (RPE)"]
    end
```

Sources: [megatron/model/positional_embeddings.py:1-258](), [megatron/mpu/layers.py:215-380]()

The choice of positional embedding significantly impacts the model's ability to extrapolate to sequence lengths longer than those seen during training, which is crucial for inference time efficiency.

## Embedding Types and Implementation

### Sinusoidal Positional Embeddings

Sinusoidal positional embeddings use sine and cosine functions of different frequencies to encode positions. This implementation is based on the original Transformer paper.

```mermaid
flowchart LR
    subgraph "SinusoidalPositionalEmbedding"
        A["Input Sequence Length"] --> B["Generate Position Indices"]
        B --> C["Compute sin/cos Values with\nDifferent Frequencies"]
        C --> D["Concatenate sin and cos"]
        D --> E["Return Positional Embeddings"]
    end
```

Sources: [megatron/model/positional_embeddings.py:19-36]()

Implementation details:
- Defined in `SinusoidalPositionalEmbedding` class
- Uses a base of 10000 for frequency calculation
- Supports different precision types (half, float, bfloat16)
- Embeds position information along a specified sequence dimension

### Rotary Position Embeddings (RoPE)

Rotary Position Embeddings apply rotation transformations to the query and key vectors in self-attention, encoding relative positions directly within the attention mechanism.

```mermaid
flowchart TD
    subgraph "RotaryEmbedding Flow"
        A["Initialize with dim, max_seq_len, base"] --> B["Precompute cos/sin Cached Values"]
        B --> C["In forward(): Return Cached Values For Current Seq Len"]
        
        D["Apply to Attention"] --> E["Split Query/Key Into\nRotated and Pass-through Parts"]
        E --> F["Apply Rotation to Parts\nUsing cos/sin Values"]
        F --> G["Concatenate Back Together"]
    end
```

Sources: [megatron/model/positional_embeddings.py:38-126](), [megatron/model/transformer.py:876-914]()

Implementation details:
- Defined in `RotaryEmbedding` class
- Supports partial rotary embeddings through the `rotary_pct` parameter
- Caches computed values for efficiency
- Two application functions: `apply_rotary_pos_emb` (JIT-compiled) and `apply_rotary_pos_emb_torch` (for bfloat16)
- Integrates with FlashAttention for optimized performance through `fused_apply_rotary_pos_emb_cached`

### Attention with Linear Biases (ALiBi)

ALiBi adds a bias to attention scores that increases linearly with the distance between tokens, penalizing attention to distant tokens.

```mermaid
flowchart TD
    subgraph "ALiBi Mechanism"
        A["Initialize with num_heads, mp_size"] --> B["Compute Slopes per Head"]
        B --> C["Create Bias Matrix Based on\nRelative Positions"]
        
        D["In forward()"] --> E["Create or Retrieve Cached Matrix"]
        E --> F["Apply Head-specific Slopes"]
        F --> G["Add Bias to Attention Scores"]
    end
```

Sources: [megatron/model/positional_embeddings.py:129-257](), [megatron/model/transformer.py:429-435](), [megatron/model/transformer.py:584-587]()

Implementation details:
- Defined in `AliBi` class
- Supports model parallelism by distributing slopes across heads
- Dynamically grows the cached matrix during inference for handling progressively longer sequences
- Special handling for inference with cached key/value states
- The slopes are calculated based on powers of 2 to optimize for different numbers of heads

### T5 Relative Position Bias (RPE)

T5 Relative Position Bias uses learned relative position embeddings that are applied to attention scores.

```mermaid
flowchart TD
    subgraph "ParallelRelativePositionBias"
        A["Initialize with dim, scale, causal flag"] --> B["Calculate Relative Position Buckets"]
        B --> C["Look Up Embeddings for Buckets"]
        C --> D["Apply Scale and Return Bias"]
    end
```

Sources: [megatron/mpu/layers.py:215-380](), [megatron/model/gpt2_model.py:228-240]()

Implementation details:
- Defined in `ParallelRelativePositionBias` class in `megatron/mpu/layers.py`
- Supports model parallelism by dividing the heads dimension
- Uses a bucketing strategy to limit the number of relative positions
- Handles both causal (unidirectional) and non-causal (bidirectional) attention
- Caches computed values for efficiency
- Applied as a scale to attention scores

## Integration with Transformer Architecture

Positional embeddings are integrated at different points in the transformer architecture depending on their type:

```mermaid
flowchart TD
    subgraph "Integration Points in Self-Attention"
        Input["Input Hidden States"] --> QKV["Query-Key-Value Projection"]
        QKV --> RoPE["Apply RoPE\n(if used)"]
        RoPE --> Attn["Compute Attention Scores"]
        Attn --> ALiBi["Apply ALiBi/RPE\n(if used)"]
        ALiBi --> Softmax["Softmax"]
        Softmax --> AttnOut["Compute Attention Output"]
    end
```

Sources: [megatron/model/transformer.py:527-625](), [megatron/model/transformer.py:877-914]()

The specific integration points are:
- **RoPE**: Applied directly to query and key tensors before computing attention scores
- **ALiBi**: Applied to the attention scores before softmax
- **RPE**: Applied as an additive bias to attention scores before softmax

## Configuration and Selection

Positional embedding selection is controlled through the `pos_emb` configuration parameter:

```mermaid
flowchart LR
    subgraph "Positional Embedding Configuration"
        Config["neox_args.pos_emb"] --> |"rotary"| UseRoPE["Use Rotary Position Embeddings"]
        Config --> |"alibi"| UseALiBi["Use Attention with Linear Biases"]
        Config --> |"rpe"| UseRPE["Use T5 Relative Position Bias"]
        Config --> |"learned"| UseLearned["Use Learned Positional Embeddings\n(Standard Approach)"]
    end
```

Sources: [megatron/model/transformer.py:363-457](), [megatron/model/gpt2_model.py:228-240](), [megatron/model/gpt2_model.py:275-287]()

Relevant configuration parameters include:
- `pos_emb`: Selects the positional embedding type
- `rotary_pct`: For RoPE, sets the percentage of dimensions to apply rotation to
- `rotary_emb_base`: For RoPE, sets the base frequency parameter
- `rpe_num_buckets` and `rpe_max_distance`: For RPE, control the bucketing strategy

## Performance Considerations

Different positional embedding methods have distinct performance characteristics:

| Embedding Type | Memory Usage | Computation | Extrapolation to Longer Sequences | Parallelism Support |
|----------------|--------------|-------------|-----------------------------------|---------------------|
| Sinusoidal     | Low          | Low         | Good                              | Full                |
| RoPE           | Low          | Medium      | Very Good                         | Full                |
| ALiBi          | Medium       | Medium      | Excellent                         | Model Parallel      |
| RPE            | Medium-High  | Medium      | Limited                           | Model Parallel      |

Sources: [megatron/model/positional_embeddings.py:38-126](), [megatron/model/positional_embeddings.py:129-257](), [megatron/mpu/layers.py:215-380]()

## Flash Attention Integration

GPT-NeoX supports optimized implementations of positional embeddings that work with Flash Attention:

```mermaid
flowchart TD
    subgraph "Flash Attention Integration"
        FA["Flash Attention"] --> |"Compatible with"| RoPE["Rotary Embeddings"]
        FA --> |"Compatible with"| ALiBi["ALiBi\n(via extra_kwargs)"]
        FA --> |"Not directly compatible"| RPE["RPE\n(requires separate implementation)"]
    end
```

Sources: [megatron/model/transformer.py:627-744](), [megatron/model/transformer.py:887-914]()

Implementation details:
- ALiBi is integrated with Flash Attention by passing slopes through `extra_kwargs`
- RoPE can be fused with Flash Attention for better performance when `rope_fusion` is enabled
- Both support caching for efficient autoregressive generation

## Example Configurations

Here's how to configure different positional embeddings in your configuration file:

For RoPE:
```
"pos_emb": "rotary",
"rotary_pct": 1.0,  # Use full rotary embeddings
"rotary_emb_base": 10000  # Base for frequency computation
```

For ALiBi:
```
"pos_emb": "alibi"
```

For RPE:
```
"pos_emb": "rpe",
"rpe_num_buckets": 32,
"rpe_max_distance": 128
```

Sources: [megatron/model/gpt2_model.py:228-240](), [megatron/model/gpt2_model.py:275-287]()

## Extending with Custom Embeddings

To add a new positional embedding method to GPT-NeoX, you would need to:

1. Implement the embedding class in `megatron/model/positional_embeddings.py`
2. Add integration points in `ParallelSelfAttention` in `megatron/model/transformer.py`
3. Update the embedding selection logic in `GPT2ModelPipe.init_specs` in `megatron/model/gpt2_model.py`

Sources: [megatron/model/positional_embeddings.py:1-258](), [megatron/model/transformer.py:322-959](), [megatron/model/gpt2_model.py:184-287]()

## Related Systems

For information about the broader transformer architecture, see [Transformer Layer](#3.1).

---

# Page: Alternative Architectures

# Alternative Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/llama/13B.yml](configs/llama/13B.yml)
- [configs/llama/30B.yml](configs/llama/30B.yml)
- [configs/llama/65B.yml](configs/llama/65B.yml)
- [configs/llama/7B.yml](configs/llama/7B.yml)
- [configs/llama/train_config.yml](configs/llama/train_config.yml)
- [configs/llama2/13B.yml](configs/llama2/13B.yml)
- [configs/llama2/70B.yml](configs/llama2/70B.yml)
- [configs/llama2/7B.yml](configs/llama2/7B.yml)
- [configs/mamba/mamba-1.4B.yml](configs/mamba/mamba-1.4B.yml)
- [configs/mamba/mamba-130M.yml](configs/mamba/mamba-130M.yml)
- [configs/mamba/mamba-2.8B.yml](configs/mamba/mamba-2.8B.yml)
- [configs/mamba/mamba-370M.yml](configs/mamba/mamba-370M.yml)
- [configs/mamba/mamba-790M.yml](configs/mamba/mamba-790M.yml)
- [configs/rwkv/170M.yml](configs/rwkv/170M.yml)
- [megatron/data/helpers.cpp](megatron/data/helpers.cpp)
- [megatron/model/activations.py](megatron/model/activations.py)
- [megatron/model/gmlp.py](megatron/model/gmlp.py)
- [megatron/model/mamba/__init__.py](megatron/model/mamba/__init__.py)
- [megatron/model/mamba/mamba.py](megatron/model/mamba/mamba.py)
- [megatron/model/rwkv/__init__.py](megatron/model/rwkv/__init__.py)
- [megatron/model/rwkv/v6/__init__.py](megatron/model/rwkv/v6/__init__.py)
- [megatron/model/rwkv/v6/cuda/wkv6_cuda.cu](megatron/model/rwkv/v6/cuda/wkv6_cuda.cu)
- [megatron/model/rwkv/v6/cuda/wkv6_op.cpp](megatron/model/rwkv/v6/cuda/wkv6_op.cpp)
- [megatron/model/rwkv/v6/rwkv.py](megatron/model/rwkv/v6/rwkv.py)
- [megatron/neox_arguments/deepspeed_args.py](megatron/neox_arguments/deepspeed_args.py)
- [tools/ckpts/convert_neox_to_mamba_ssm.py](tools/ckpts/convert_neox_to_mamba_ssm.py)

</details>



## Introduction

This page documents the alternative model architectures available in GPT-NeoX beyond the standard transformer architecture. GPT-NeoX provides support for implementing several state-of-the-art architectures including Mamba (State Space Model), RWKV, and gMLP. These architectures offer different approaches to sequence modeling with various tradeoffs in terms of computational efficiency, memory usage, and modeling capabilities.

For information about the standard transformer implementation, see [Transformer Layer](#3.1). For details on positional embeddings used across architectures, see [Positional Embeddings](#3.2).

## Supported Architectures

GPT-NeoX currently supports the following alternative architectures:

| Architecture | Type | Key Features | Primary Use Case |
|--------------|------|--------------|------------------|
| Mamba | State Space Model | Linear scaling with sequence length, selective state space | Long sequence modeling |
| RWKV | Linear Attention | Combines RNN-like efficiency with transformer-like expressiveness | Efficient training and inference |
| gMLP | MLP-based | Spatial Gating Unit instead of attention | Computation efficiency |

## Architecture Selection

Architecture selection in GPT-NeoX is controlled through the `attention_config` parameter in your configuration file. This parameter specifies which architecture to use for each layer in the model.

For example, to use Mamba for all 24 layers of a model:

```yaml
"attention_config": [[["mamba"], 24]]
```

To use RWKV:

```yaml
"attention_config": [[["rwkv"], 12]]
```

You can also mix architectures within a single model by specifying different architectures for different layer ranges.

Sources: [configs/mamba/mamba-130M.yml:15-15](), [configs/rwkv/170M.yml:17-17]()

## Mamba Architecture

Mamba is a state space model (SSM) architecture that achieves linear scaling with sequence length while maintaining the expressiveness of transformers. It uses a selective state space mechanism that enables it to process very long sequences efficiently.

### Mamba Implementation

The core of the Mamba implementation in GPT-NeoX consists of two main classes:

1. `ParallelMambaBlock` - The main computational block implementing the Mamba selective scan mechanism
2. `ParallelMambaResidualLayer` - Combines the Mamba block with normalization and residual connections

```mermaid
graph TD
    subgraph "Mamba Block Structure"
        Input["Input Sequence"] --> Norm["Normalization"]
        Norm --> MambaBlock["ParallelMambaBlock"]
        MambaBlock --> Residual["Residual Connection"]
        Input --> Residual
        Residual --> Output["Output Sequence"]
        
        subgraph "ParallelMambaBlock"
            In["Tensor Input"] --> InProj["ColumnParallelLinear \n in_proj"]
            InProj --> Split["Split into x and z"]
            Split --> Conv["Causal Convolution \n conv1d"]
            Conv --> Activ["SiLU Activation"]
            Activ --> XProj["RowParallelLinear \n x_proj"]
            XProj --> SplitBCD["Split into dt, B, C"]
            SplitBCD --> DTProj["dt_proj"]
            SplitBCD --> SelectiveScan["selective_scan"]
            DTProj --> SelectiveScan
            SelectiveScan --> OutProj["RowParallelLinear \n out_proj"]
            OutProj --> BlockOut["Block Output"]
        end
    end
```

Sources: [megatron/model/mamba/mamba.py:26-363](), [configs/mamba/mamba-130M.yml:1-89]()

### Mamba Components

The Mamba implementation in GPT-NeoX includes several key components:

1. **Linear Projections**:
   - `in_proj`: Projects input to a higher-dimensional space and splits it into `x` and `z`
   - `x_proj`: Projects convolved features to compute B, C, and dt parameters
   - `out_proj`: Projects processed features back to model dimension

2. **Selective Scan**:
   - Core computation primitive implementing the state space model
   - Can use either `selective_scan_ref` (reference implementation) or `selective_scan_fn` (optimized CUDA implementation)

3. **Parameter Initialization**:
   - Special initialization for state space parameters A and D
   - Uses S4D real initialization for optimal stability

### Mamba Configuration

Mamba models can be configured with different sizes. Here are examples from the provided configurations:

| Model Size | Layers | Hidden Size | Parameters (approx.) |
|------------|--------|-------------|---------------------|
| 130M | 24 | 768 | 130 million |
| 370M | 48 | 1024 | 370 million |
| 790M | 48 | 1536 | 790 million |
| 1.4B | 48 | 2048 | 1.4 billion |
| 2.8B | 64 | 2560 | 2.8 billion |

Mamba-specific configuration parameters include:

- `mamba_selective_scan_fusion`: Enables optimized selective scan
- `mamba_causal_conv_fusion`: Enables optimized causal convolution
- `mamba_inner_func_fusion`: Enables fusion of entire Mamba inner function

Sources: [configs/mamba/mamba-130M.yml:1-89](), [configs/mamba/mamba-370M.yml:1-89](), [configs/mamba/mamba-790M.yml:1-89](), [configs/mamba/mamba-1.4B.yml:1-89](), [configs/mamba/mamba-2.8B.yml:1-89]()

## RWKV Architecture

RWKV (Receptance Weighted Key Value) is a linear attention architecture that combines the efficient training of transformers with RNN-like inference efficiency. It uses a unique time-mixing operation that replaces traditional attention.

### RWKV Implementation

The RWKV implementation in GPT-NeoX consists of three main components:

1. `RWKV_TimeMix` - The attention replacement mechanism
2. `RWKV_ChannelMix` - The feed-forward network component
3. `RWKVResidualLayer` - Combines both components with normalization and residual connections

```mermaid
graph TD
    subgraph "RWKV Layer Structure"
        Input["Input Sequence"] --> LN1["LayerNorm 1"]
        LN1 --> TimeMix["RWKV_TimeMix"]
        TimeMix --> ResA["Residual Connection"]
        Input --> ResA
        ResA --> LN2["LayerNorm 2"]
        LN2 --> ChannelMix["RWKV_ChannelMix"]
        ChannelMix --> ResB["Residual Connection"]
        ResA --> ResB
        ResB --> Output["Output Sequence"]
        
        subgraph "TimeMix Component"
            TMInput["Layer Input"] --> TimeShift["Time Shift Operation"]
            TMInput --> Mix["Time Mixing"]
            TimeShift --> Mix
            Mix --> |x_k| Key["Key Projection"]
            Mix --> |x_v| Value["Value Projection"]
            Mix --> |x_r| Receptance["Receptance Projection"]
            Mix --> |x_g| Gate["Gate Projection"]
            Key --> WKV["WKV CUDA Operation"]
            Value --> WKV
            Receptance --> WKV
            WKV --> Gating["Gate Multiplication"]
            Gate --> Gating
            Gating --> TMOutput["TimeMix Output"]
        end
        
        subgraph "ChannelMix Component"
            CMInput["Layer Input"] --> CMTimeShift["Time Shift Operation"]
            CMInput --> CMMix["Channel Mixing"]
            CMTimeShift --> CMMix
            CMMix --> |x_k| CMKey["Key Projection"]
            CMMix --> |x_r| CMReceptance["Receptance Projection"]
            CMKey --> ReLU2["ReLU²"]
            ReLU2 --> CMValue["Value Projection"]
            CMValue --> CMGating["Sigmoid * Value"]
            CMReceptance --> CMGating
            CMGating --> CMOutput["ChannelMix Output"]
        end
    end
```

Sources: [megatron/model/rwkv/v6/rwkv.py:99-367](), [configs/rwkv/170M.yml:1-103]()

### RWKV Components

1. **Time Mixing**:
   - Replaces traditional attention with a more efficient mechanism
   - Uses a custom CUDA kernel for the WKV operation
   - Incorporates fancy time decay and time mixing parameters

2. **Channel Mixing**:
   - Analogous to the FFN in a standard transformer
   - Uses ReLU^2 activation and sigmoid gating

3. **CUDA Kernel**:
   - Optimized implementation of the WKV operation
   - Compiled at runtime for the specific model configuration

### RWKV Configuration

RWKV in GPT-NeoX requires bfloat16 precision and uses a CUDA kernel for efficiency. The configuration includes:

- `dim_att`: Attention dimension (defaults to hidden_size)
- `ffn_dim`: Feed-forward dimension (defaults to 3.5x hidden_size)
- `head_size`: Fixed at 64 for all RWKV models

Sources: [megatron/model/rwkv/v6/rwkv.py:267-297](), [configs/rwkv/170M.yml:1-103]()

## gMLP Architecture

gMLP (gated Multi-Layer Perceptron) is an architecture that replaces the self-attention mechanism with a spatial gating unit. It can be more computationally efficient than transformer-based models for certain tasks.

### gMLP Implementation

The gMLP implementation in GPT-NeoX consists of:

1. `GMLPBlock` - The main gMLP block
2. `SpatialGatingUnit` - Core component that replaces attention
3. `TinyAttention` - Optional small attention component for hybrid models

```mermaid
graph TD
    subgraph "gMLP Block Structure"
        Input["Input"] --> Norm["Layer Normalization"]
        Norm --> InputLinear["ColumnParallelLinear \n input_linear"]
        InputLinear --> Activation["Activation Function"]
        Activation --> SGU["SpatialGatingUnit"]
        SGU --> OutputLinear["RowParallelLinear \n output_linear"]
        OutputLinear --> Residual["Residual Connection"]
        Input --> Residual
        Residual --> Output["Output"]
        
        subgraph "SpatialGatingUnit"
            SGUInput["Input"] --> Split["Split in Half"]
            Split --> Res["Residual Path"]
            Split --> GatePath["Gate Path"]
            GatePath --> SGUNorm["Group Normalization"]
            SGUNorm --> Proj["Linear Projection"]
            Proj --> Gate["Gate Value"]
            Gate --> TinyAtt["Optional TinyAttention"]
            TinyAtt --> Multiply["Multiply"]
            Res --> Multiply
            Multiply --> SGUOutput["SGU Output"]
        end
    end
```

Sources: [megatron/model/gmlp.py:28-141]()

### gMLP Components

1. **Spatial Gating Unit**:
   - Splits the input into two parts
   - Applies gating along the spatial (sequence length) dimension
   - Can incorporate a tiny attention mechanism for hybrid models

2. **TinyAttention**:
   - Lightweight attention module that can be incorporated into the SGU
   - Smaller parameter count than standard attention

3. **Layer Structure**:
   - Uses the same pre-normalization and residual structure as transformer layers

### gMLP Configuration

gMLP can be configured with the following parameters:

- `gmlp_attn_dim`: Dimension of the tiny attention when used with hybrid models
- `attention_config`: Layer configuration setting, use "amlp" for attention-augmented gMLP

gMLP can be specified in the attention configuration as:

```yaml
"attention_config": [[["gmlp"], 24]]  # For pure gMLP
"attention_config": [[["amlp"], 24]]  # For attention-augmented gMLP
```

Sources: [megatron/model/gmlp.py:117-120]()

## Alternative Components and Activation Functions

Beyond full alternative architectures, GPT-NeoX also supports various activation functions that can be used across architectures:

### Activation Functions

The following activation functions are available in GPT-NeoX:

| Activation | Description | Gated? |
|------------|-------------|--------|
| gelu | Gaussian Error Linear Unit | No |
| relu | Rectified Linear Unit | No |
| swiglu | SwiGLU (SwiSH Gated Linear Unit) | Yes |
| geglu | GELU Gated Linear Unit | Yes |
| reglu | ReLU Gated Linear Unit | Yes |
| swish | Swish activation | No |
| silu | Sigmoid Linear Unit | No |
| mish | Mish activation | No |
| softsign | SoftSign activation | No |
| bilinear | Bilinear activation | Yes |
| glu | Gated Linear Unit (sigmoid gate) | Yes |

Activation functions are specified in the configuration using the `activation` parameter:

```yaml
"activation": "swiglu"  # For LLaMA-style models
"activation": "silu"    # For Mamba models
```

Sources: [megatron/model/activations.py:27-66](), [configs/llama/7B.yml:26-26](), [configs/mamba/mamba-130M.yml:20-20]()

## Usage Guidelines

### Choosing an Architecture

When deciding which architecture to use:

1. **For long sequences**: Mamba offers linear scaling with sequence length and is particularly well-suited for very long context tasks.

2. **For efficient inference**: RWKV provides RNN-like inference efficiency while maintaining transformer-like quality.

3. **For computation constraints**: gMLP can be more efficient than transformers for certain tasks.

### Configuration Examples

Here are sample configurations for each architecture:

**Mamba Configuration**:
```yaml
"num_layers": 24,
"hidden_size": 768,
"attention_config": [[["mamba"], 24]],
"mamba_selective_scan_fusion": true,
"mamba_causal_conv_fusion": true,
"mamba_inner_func_fusion": true,
"activation": "silu"
```

**RWKV Configuration**:
```yaml
"num_layers": 12,
"hidden_size": 768,
"num_attention_heads": 12, # head_size = dim_att / num_attention_heads
"attention_config": [[["rwkv"], 12]],
"activation": "silu"
```

**gMLP Configuration**:
```yaml
"num_layers": 24,
"hidden_size": 768,
"attention_config": [[["gmlp"], 24]],
"gmlp_attn_dim": 64,  # Only needed for attention-augmented gMLP
"activation": "gelu"
```

## Limitations and Considerations

1. **Mamba**:
   - Training is supported but inference requires additional work
   - Does not yet support pipeline parallelism (`pipe_parallel_size` should be 0)

2. **RWKV**:
   - Requires bfloat16 precision for optimal performance
   - Uses a custom CUDA kernel that is compiled at runtime

3. **gMLP**:
   - May not perform as well as transformers on tasks requiring long-range dependencies unless augmented with attention

Sources: [megatron/model/mamba/mamba.py:252-253](), [megatron/model/rwkv/v6/rwkv.py:296-298](), [configs/mamba/mamba-130M.yml:2-4]()

---

# Page: Training System

# Training System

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
- [train.py](train.py)

</details>



The Training System in GPT-NeoX is responsible for the actual training process of language models, orchestrating the interaction between model components, optimizers, data loaders, and distributed training infrastructure. This page explains the design and operation of the training system, including the main workflows, components, and their interactions.

For configuration details, see [Configuration System](#2). For information about the model architecture, see [Model Architecture](#3).

## Overview of the Training System

The GPT-NeoX Training System provides a comprehensive framework for training large language models across multiple GPUs and nodes. It handles everything from initializing the training environment to managing the training loop, validation, checkpointing, and logging metrics.

The training system is designed with distributed training in mind, supporting various forms of parallelism (tensor, pipeline, and data) to enable efficient training of large models on multiple GPUs.

```mermaid
graph TD
    subgraph "Training Execution Flow"
        train_py["train.py"] --> |calls| pretrain["pretrain()"]
        deepy_py["deepy.py"] --> |launches| train_py
        
        pretrain --> initialize["Initialize Megatron"]
        pretrain --> build_dataloaders["Build Data Loaders"]
        pretrain --> setup_model["Setup Model & Optimizer"]
        pretrain --> train_loop["Training Loop"]
        
        train_loop --> forward["Forward Pass"]
        train_loop --> backward["Backward Pass"]
        train_loop --> optimize["Optimizer Step"]
        train_loop --> checkpoint["Checkpoint (periodic)"]
        train_loop --> validate["Validation (periodic)"]
        
        validate --> eval["evaluate_and_print_results()"]
    end
```

Sources: [megatron/training.py:219-352](megatron/training.py:219-352), [train.py:18-35](train.py:18-35), [deepy.py:1-42](deepy.py:1-42)

## Training System Architecture

The Training System is built around a few central components that work together to enable efficient distributed training of large language models:

```mermaid
graph TD
    subgraph "Training System Components"
        pretrain_func["pretrain() Function"] --> train_func["train() Function"]
        train_func --> forward_step["forward_step() Function"]
        train_func --> backward_step["backward_step() Function"]
        
        pretrain_func --> setup_model["setup_model_and_optimizer()"]
        pretrain_func --> data_loaders["build_train_valid_test_data_loaders()"]
        
        forward_step --> get_batch["get_batch()"]
        
        train_func --> lr_scheduler["Learning Rate Scheduler"]
        train_func --> logging["Training Logging"]
        train_func --> checkpointing["Save Checkpoint"]
        
        logging --> wandb["WandB Integration"]
        logging --> tensorboard["TensorBoard Integration"]
        logging --> comet["Comet Integration"]
    end
```

Sources: [megatron/training.py:219-352](megatron/training.py:219-352), [megatron/training.py:597-713](megatron/training.py:597-713), [megatron/logging.py:240-589](megatron/logging.py:240-589)

## Training Pipeline

The training pipeline in GPT-NeoX consists of several stages that are executed in sequence. The entire process is orchestrated by the `pretrain()` function in the `megatron/training.py` file.

### Initialization and Setup

The training process begins with initializing the Megatron framework, building data loaders, and setting up the model and optimizer:

1. **Configuration Loading**: The `NeoXArgs` class parses configuration files and command-line arguments
2. **Megatron Initialization**: Initializes distributed training environment and sets up communication
3. **Data Loader Creation**: Builds data loaders for training, validation, and testing
4. **Model and Optimizer Setup**: Creates the model, optimizer, and learning rate scheduler

```mermaid
sequenceDiagram
    participant train_py as "train.py"
    participant neox_args as "NeoXArgs"
    participant pretrain as "pretrain() Function"
    participant megatron as "Megatron Initialization"
    participant data as "Data Loaders"
    participant model as "Model & Optimizer"
    
    train_py->>neox_args: Parse arguments
    train_py->>neox_args: Configure distributed args
    train_py->>neox_args: Build tokenizer
    train_py->>neox_args: Initialize tensorboard/comet
    train_py->>pretrain: Call pretrain(neox_args)
    
    pretrain->>neox_args: Initialize wandb
    pretrain->>megatron: Initialize Megatron framework
    pretrain->>data: Build data loaders
    pretrain->>model: Setup model & optimizer
    pretrain->>pretrain: Update iterations count
    pretrain->>pretrain: Start training loop
```

Sources: [train.py:18-35](train.py:18-35), [megatron/training.py:219-254](megatron/training.py:219-254)

### Training Loop

The core of the training system is the `train()` function, which implements the training loop:

1. **Iteration Loop**: Loops through the specified number of training iterations
2. **Forward Pass**: Processes a batch of data through the model
3. **Backward Pass**: Computes gradients for the model parameters
4. **Optimizer Step**: Updates model parameters using the computed gradients
5. **Logging**: Records and reports various metrics during training
6. **Checkpointing**: Periodically saves model state to disk
7. **Validation**: Periodically evaluates the model on validation data

```mermaid
graph TD
    subgraph "Training Loop Workflow"
        start["Start Training Loop"] --> |"for each iteration"| forward["Forward Pass"]
        forward --> backward["Backward Pass"]
        backward --> optimize["Optimizer Step"]
        optimize --> skipped{"Iteration Skipped?"}
        
        skipped -->|"Yes"| adjust["Adjust LR Schedule"]
        skipped -->|"No"| update["Update LR Schedule"]
        
        adjust --> next_iter["Next Iteration"]
        update --> should_log{"Log Interval?"}
        
        should_log -->|"Yes"| log["Log Metrics"]
        should_log -->|"No"| should_checkpoint{"Checkpoint Interval?"}
        log --> should_checkpoint
        
        should_checkpoint -->|"Yes"| save["Save Checkpoint"]
        should_checkpoint -->|"No"| should_validate{"Validation Interval?"}
        save --> should_validate
        
        should_validate -->|"Yes"| validate["Run Validation"]
        should_validate -->|"No"| next_iter
        validate --> next_iter
        
        next_iter --> |"check if done"| done{"Training Complete?"}
        done -->|"Yes"| end["End Training"]
        done -->|"No"| forward
    end
```

Sources: [megatron/training.py:714-1030](megatron/training.py:714-1030)

## Data Processing for Training

The training system includes specialized functions for processing data batches during training. The key components include:

1. **Batch Generation**: Functions like `get_batch()` and `get_batch_pipe()` prepare batches of data for training
2. **Attention Mask Generation**: Creates masks to ensure autoregressive behavior during training
3. **Position ID Generation**: Generates position embeddings for transformer models

```mermaid
graph TB
    subgraph "Data Flow in Training"
        data_iterator["Data Iterator"] --> get_batch["get_batch()"]
        
        get_batch --> tokens["Tokens (Input)"]
        get_batch --> labels["Labels (Target)"]
        get_batch --> loss_mask["Loss Mask"]
        get_batch --> attention_mask["Attention Mask"]
        get_batch --> position_ids["Position IDs"]
        
        tokens --> forward_step["forward_step()"]
        labels --> forward_step
        loss_mask --> forward_step
        attention_mask --> forward_step
        position_ids --> forward_step
        
        forward_step --> loss["Loss Calculation"]
    end
```

Sources: [megatron/training.py:355-530](megatron/training.py:355-530), [megatron/utils.py:83-110](megatron/utils.py:83-110)

## Optimization Process

The training system includes an optimization process that handles learning rate scheduling, gradient computation, and parameter updates:

1. **Learning Rate Scheduling**: Manages learning rate decay and warmup
2. **Gradient Computation**: Calculates gradients during the backward pass
3. **Optimizer State Management**: Maintains optimizer states for efficient updates
4. **Distributed Optimization**: Handles gradient synchronization across distributed processes

```mermaid
graph TD
    subgraph "Optimization Process"
        loss["Loss Calculation"] --> backward["Backward Pass"]
        backward --> gradients["Gradients"]
        
        gradients --> grad_norm["Gradient Normalization"]
        grad_norm --> update["Parameter Update"]
        
        lr_scheduler["Learning Rate Scheduler"] --> |"provides LR"| update
        
        iteration["Iteration Counter"] --> lr_scheduler
        update --> next_iter["Next Iteration"]
        next_iter --> iteration
    end
```

Sources: [megatron/training.py:714-817](megatron/training.py:714-817), [megatron/neox_arguments/neox_args.py:660-689](megatron/neox_arguments/neox_args.py:660-689)

## Distributed Training Features

GPT-NeoX implements several distributed training strategies to efficiently train large models across multiple GPUs and nodes:

1. **Tensor Parallelism**: Splits model layers across GPUs to enable larger models
2. **Pipeline Parallelism**: Distributes model layers across multiple nodes
3. **Data Parallelism**: Processes different batches of data on different GPUs
4. **Mixed Precision Training**: Supports FP16 and BF16 for more efficient computation

The training system handles the complexities of these parallelism strategies automatically based on the configuration.

```mermaid
graph TD
    subgraph "Distributed Training Components"
        train_func["train() Function"] --> |uses| mpu["Model Parallel Utility"]
        train_func --> |uses| dist["Distributed Communication"]
        
        forward_step["forward_step()"] --> |"with"| tensor_parallel["Tensor Parallelism"]
        forward_step --> |"or"| pipeline_parallel["Pipeline Parallelism"]
        
        backward_step["backward_step()"] --> |"with"| allreduce["Gradient AllReduce"]
        
        mpu --> tensor_parallel
        mpu --> pipeline_parallel
        dist --> allreduce
    end
```

Sources: [megatron/training.py:919-1030](megatron/training.py:919-1030), [megatron/neox_arguments/neox_args.py:54-98](megatron/neox_arguments/neox_args.py:54-98)

## Checkpointing and Logging

The training system includes comprehensive checkpointing and logging features to monitor training progress and resume from saved states:

1. **Checkpoint Saving**: Periodically saves model, optimizer, and training state
2. **Metric Logging**: Records various metrics during training
3. **External Integration**: Supports WandB, TensorBoard, and Comet for visualization
4. **Performance Monitoring**: Tracks iteration time, throughput, loss, and other metrics

```mermaid
graph TD
    subgraph "Checkpointing and Logging"
        train_func["train() Function"] --> |calls| save_checkpoint["save_checkpoint()"]
        train_func --> |calls| training_log["training_log()"]
        
        training_log --> wandb_log["WandB Logging"]
        training_log --> tb_log["TensorBoard Logging"]
        training_log --> comet_log["Comet Logging"]
        training_log --> console_log["Console Logging"]
        
        metrics["Training Metrics"] --> training_log
        
        subgraph "Metrics Tracked"
            loss["Loss Values"]
            lr["Learning Rate"]
            iter_time["Iteration Time"]
            samples_sec["Samples/Second"]
            flops["FLOPS/GPU"]
            memory["Memory Usage"]
        end
        
        loss --> metrics
        lr --> metrics
        iter_time --> metrics
        samples_sec --> metrics
        flops --> metrics
        memory --> metrics
    end
```

Sources: [megatron/training.py:240-254](megatron/training.py:240-254), [megatron/logging.py:240-589](megatron/logging.py:240-589)

## Training Configuration Options

The training system is highly configurable through the `NeoXArgs` configuration system. Here are the key training-related configuration options:

| Category | Parameter | Description |
|----------|-----------|-------------|
| **Training** | `train_iters` | Number of training iterations |
| | `train_batch_size` | Global batch size for training |
| | `train_micro_batch_size_per_gpu` | Batch size per GPU |
| | `gradient_accumulation_steps` | Steps for gradient accumulation |
| | `checkpoint_activations` | Whether to use gradient checkpointing |
| **Learning Rate** | `lr` | Base learning rate |
| | `lr_decay_style` | Learning rate schedule (constant, linear, cosine) |
| | `lr_decay_iters` | Number of iterations to decay LR over |
| | `warmup` | Percentage of training for LR warmup |
| | `min_lr` | Minimum learning rate |
| **Optimizer** | `optimizer_type` | Type of optimizer (adam, onebitadam, etc.) |
| | `zero_stage` | ZeRO optimizer stage for memory efficiency |
| | `zero_contiguous_gradients` | Contiguous memory for gradients |
| **Checkpointing** | `save` | Whether to save checkpoints |
| | `save_interval` | Iterations between checkpoints |
| | `no_save_optim` | Don't save optimizer state |
| **Logging** | `log_interval` | Iterations between logging |
| | `tensorboard_dir` | Directory for TensorBoard logs |
| | `use_wandb` | Whether to use Weights & Biases |

Sources: [megatron/neox_arguments/neox_args.py:660-689](megatron/neox_arguments/neox_args.py:660-689), [megatron/neox_arguments/neox_args.py:1462-1732](megatron/neox_arguments/neox_args.py:1462-1732)

## Training System Implementation

The core implementation of the Training System is spread across several key files:

1. **Entry Points**:
   - `train.py`: Main script for launching training
   - `deepy.py`: Wrapper around DeepSpeed launcher for distributed training

2. **Core Training Logic**:
   - `megatron/training.py`: Contains the primary training functions including `pretrain()` and `train()`
   - `megatron/utils.py`: Utility functions for training

3. **Configuration**:
   - `megatron/neox_arguments/neox_args.py`: Defines training configuration parameters
   - `megatron/neox_arguments/arguments.py`: Handles argument parsing and configuration loading

4. **Metrics and Logging**:
   - `megatron/logging.py`: Functions for logging metrics and training progress

The `pretrain()` function in `megatron/training.py` is the main entry point that orchestrates the entire training process, while the `train()` function implements the actual training loop.

```mermaid
graph TD
    subgraph "Training System Code Organization"
        train_py["train.py"] --> |main entry point| megatron_training["megatron/training.py"]
        deepy_py["deepy.py"] --> |launcher| train_py
        
        megatron_training --> |defines| pretrain["pretrain()"]
        megatron_training --> |defines| train_func["train()"]
        megatron_training --> |defines| forward_step["forward_step()"]
        
        megatron_arguments["megatron/neox_arguments/"] --> |provides config to| megatron_training
        megatron_utils["megatron/utils.py"] --> |utility functions| megatron_training
        megatron_logging["megatron/logging.py"] --> |logging utilities| megatron_training
    end
```

Sources: [train.py:18-35](train.py:18-35), [deepy.py:1-42](deepy.py:1-42), [megatron/training.py:219-352](megatron/training.py:219-352)

## Performance Monitoring and Optimization

The Training System includes features for monitoring performance and optimizing training efficiency:

1. **Timers**: Track time spent in different parts of the training loop
2. **FLOPS Calculation**: Estimates computational efficiency
3. **Memory Usage Tracking**: Monitors GPU memory usage
4. **Overflow Detection**: Detects and handles numerical instabilities
5. **Gradient Norm Tracking**: Monitors gradient magnitudes during training

```mermaid
graph TD
    subgraph "Performance Monitoring"
        train_func["train()"] --> |initializes| timers["Timers"]
        
        timers --> forward_time["Forward Pass Time"]
        timers --> backward_time["Backward Pass Time"]
        timers --> optimizer_time["Optimizer Time"]
        timers --> batch_time["Batch Loading Time"]
        
        train_func --> |calculates| throughput["Throughput (samples/sec)"]
        train_func --> |calculates| flops["FLOPS per GPU"]
        train_func --> |monitors| memory["Memory Usage"]
        train_func --> |detects| overflow["Overflow Monitor"]
        
        logging["training_log()"] --> |reports| console["Console Output"]
        logging --> |logs to| wandb["WandB Dashboard"]
        logging --> |logs to| tensorboard["TensorBoard"]
        
        forward_time --> logging
        backward_time --> logging
        optimizer_time --> logging
        batch_time --> logging
        throughput --> logging
        flops --> logging
        memory --> logging
    end
```

Sources: [megatron/utils.py:230-323](megatron/utils.py:230-323), [megatron/logging.py:240-589](megatron/logging.py:240-589)

## Example Training Workflow

Here's a typical workflow of using the GPT-NeoX Training System:

1. Create or modify configuration YAML files with desired settings
2. Launch training using the `deepy.py` wrapper:
   ```bash
   ./deepy.py train.py ./configs/my_model.yml ./configs/my_cluster.yml
   ```
3. Monitor training progress through logs and metrics dashboards
4. After training completes, use the saved checkpoints for inference or fine-tuning

The Training System handles all the complexities of distributed training, optimization, and model management, allowing users to focus on the configurations and hyperparameters.

Sources: [README.md:374-393](README.md:374-393)

---

# Page: Training Loop

# Training Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-MUP.md](README-MUP.md)
- [README.md](README.md)
- [configs/neox_arguments.md](configs/neox_arguments.md)
- [megatron/learning_rates.py](megatron/learning_rates.py)
- [megatron/model/init_functions.py](megatron/model/init_functions.py)
- [megatron/mup_substitute.py](megatron/mup_substitute.py)
- [megatron/neox_arguments/arguments.py](megatron/neox_arguments/arguments.py)
- [megatron/neox_arguments/neox_args.py](megatron/neox_arguments/neox_args.py)
- [megatron/training.py](megatron/training.py)
- [train.py](train.py)

</details>



The GPT-NeoX Training Loop is the core system that manages the iterative process of training large language models. This document explains how the training loop is structured, how it interacts with other components, and its key functionalities.

For information about the optimization techniques used during training, see [Optimization](#4.2), and for details about checkpoint saving and loading, see [Checkpointing](#4.3).

## Overview

The training loop in GPT-NeoX orchestrates the entire training process, from data loading to model updates, evaluation, and checkpointing. It provides a scalable framework for training large language models across multiple GPUs and nodes using a combination of data, pipeline, and tensor parallelism.

```mermaid
flowchart TD
    subgraph "Training Initialization"
        deepy.py --> train.py
        train.py --> pretrain["pretrain()"]
    end

    subgraph "Training Setup"
        pretrain --> initMegatron["initialize_megatron()"]
        pretrain --> buildDataLoaders["build_train_valid_test_data_loaders()"]
        pretrain --> setupModel["setup_model_and_optimizer()"]
        pretrain --> wrapDataLoaders["shift_and_wrap_data_loaders()"]
    end

    subgraph "Training Loop"
        pretrain --> trainLoop["train()"]
        trainLoop --> trainStep["train_step()"]
        trainStep --> forwardStep["forward_step()"]
        trainStep --> backwardStep["backward_step()"]
        trainStep --> optimizerStep["optimizer.step()"]
        trainStep --> lrSchedulerStep["lr_scheduler.step()"]
    end

    subgraph "Evaluation & Checkpointing"
        trainLoop --> evalValidation["evaluate_and_print_results() (validation)"]
        trainLoop --> saveCheckpoint["save_checkpoint()"]
        pretrain --> evalTest["evaluate_and_print_results() (test)"]
    end
```

Sources: [train.py:1-36](), [megatron/training.py:219-352]()

## Components and Flow

The GPT-NeoX training loop consists of several interconnected components that work together to enable efficient training of large language models. Here's a detailed explanation of each component and how they interact:

```mermaid
classDiagram
    direction TB
    
    class NeoXArgs {
        +consume_neox_args()
        +configure_distributed_args()
        +build_tokenizer()
        +initialize_tensorboard_writer()
        +initialize_comet()
    }
    
    class Pretrain {
        +initialize_megatron()
        +build_train_valid_test_data_loaders()
        +setup_model_and_optimizer()
        +train()
        +evaluate_and_print_results()
        +save_checkpoint()
    }
    
    class Train {
        +forward_step()
        +train_step()
        +backward_step()
        +evaluate_and_print_results()
    }
    
    class ForwardStep {
        +get_batch()
        +model_forward_pass()
        +cross_entropy()
    }
    
    class TrainStep {
        +forward_step()
        +backward_step()
        +clip_grad_norm()
        +optimize_parameters()
    }
    
    class AnnealingLR {
        +linear_decay()
        +cosine_decay()
        +exponential_decay()
        +step()
    }
    
    NeoXArgs --> Pretrain
    Pretrain --> Train
    Train --> TrainStep
    TrainStep --> ForwardStep
    Train --> AnnealingLR
```

Sources: [train.py:1-36](), [megatron/training.py:219-352](), [megatron/learning_rates.py:1-148]()

### 1. Initialization Flow

The training process begins when a user runs `deepy.py train.py [config files]`. This initializes the training environment and prepares all necessary components.

```mermaid
sequenceDiagram
    participant User
    participant deepy.py
    participant train.py
    participant NeoXArgs
    participant pretrain
    
    User->>deepy.py: Run with config files
    deepy.py->>train.py: Execute with parsed args
    train.py->>NeoXArgs: consume_neox_args()
    NeoXArgs-->>train.py: Return configured args
    train.py->>NeoXArgs: configure_distributed_args()
    train.py->>NeoXArgs: build_tokenizer()
    train.py->>NeoXArgs: initialize_tensorboard_writer()
    train.py->>NeoXArgs: initialize_comet()
    train.py->>pretrain: Call with neox_args
```

Sources: [train.py:18-36](), [megatron/neox_arguments/arguments.py:458-668]()

### 2. Pretrain Function

The `pretrain` function serves as the coordinator for the entire training process. It sets up all necessary components and orchestrates their interaction.

```mermaid
flowchart TD
    subgraph "pretrain()"
        init["Setup logging and timers"]
        initMegatron["initialize_megatron()
        Configure distributed environment"]
        buildData["build_train_valid_test_data_loaders()
        Create train/valid/test datasets"]
        setupModel["setup_model_and_optimizer()
        Create model, optimizer, LR scheduler"]
        configureIterators["shift_and_wrap_data_loaders()
        Configure data iterators"]
        train["train()
        Run training loop"]
        evaluate["evaluate_and_print_results()
        Evaluate on validation/test data"]
        saveCheckpoint["save_checkpoint()
        Save final model state"]
        
        init --> initMegatron
        initMegatron --> buildData
        buildData --> setupModel
        setupModel --> configureIterators
        configureIterators --> train
        train --> evaluate
        evaluate --> saveCheckpoint
    end
```

Sources: [megatron/training.py:219-352]()

### 3. Training Loop

The `train` function implements the core training loop, which iterates for a specified number of steps to train the model.

```mermaid
flowchart TD
    subgraph "train()"
        iterInit["Initialize iteration counter"]
        iterLoop["Loop for specified iterations"]
        skippedIters["Track skipped iterations"]
        forward["train_step()
        Forward and backward passes"]
        updateMetrics["Update loss metrics"]
        checkOverflow["Check for numerical overflow"]
        logMetrics["Log training metrics"]
        checkValidation["Periodically evaluate on validation set"]
        saveModel["Periodically save checkpoints"]
        
        iterInit --> iterLoop
        iterLoop --> forward
        forward --> updateMetrics
        updateMetrics --> checkOverflow
        checkOverflow --> logMetrics
        logMetrics --> checkValidation
        checkValidation --> saveModel
        saveModel --> iterLoop
        iterLoop --> skippedIters
    end
```

Sources: [megatron/training.py:304-313](), [megatron/training.py:750-898]()

### 4. Training Step

The `train_step` function performs a single training step, including forward pass, backward pass, and parameter update.

```mermaid
flowchart TD
    subgraph "train_step()"
        timerStart["Start timers"]
        zeroGrad["Zero gradients"]
        forward["forward_step()
        Compute loss"]
        backward["backward_step()
        Compute gradients"]
        reduceGrads["Reduce gradients across GPUs"]
        updateParams["Optimizer step
        Update parameters"]
        schedulerStep["LR scheduler step"]
        timerStop["Stop timers"]
        
        timerStart --> zeroGrad
        zeroGrad --> forward
        forward --> backward
        backward --> reduceGrads
        reduceGrads --> updateParams
        updateParams --> schedulerStep
        schedulerStep --> timerStop
    end
```

Sources: [megatron/training.py:901-1005]()

### 5. Forward Step

The `forward_step` function handles data loading and performs the forward pass through the model to compute the loss.

```mermaid
flowchart TD
    subgraph "forward_step()"
        getBatch["get_batch()
        Load data batch"]
        modelForward["model()
        Run forward pass"]
        computeLoss["Compute loss
        (cross_entropy, etc.)"]
        
        getBatch --> modelForward
        modelForward --> computeLoss
    end
```

Sources: [megatron/training.py:597-740]()

## Training Configuration and Parameters

The training loop's behavior is controlled by various configuration parameters defined in the NeoXArgs system. Key parameters that affect the training loop include:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `train_iters` | Total number of training iterations | Calculated from epochs |
| `train_epochs` | Number of training epochs | None |
| `gradient_accumulation_steps` | Number of steps to accumulate gradients before update | 1 |
| `lr` | Learning rate | None |
| `lr_decay_style` | Learning rate decay function | "linear" |
| `lr_decay_iters` | Number of iterations to decay learning rate over | None |
| `warmup` | Percentage of training iterations for LR warmup | 0.01 |
| `min_lr` | Minimum learning rate | 0.0 |
| `log_interval` | Frequency of logging training metrics | 100 |
| `save_interval` | Frequency of saving checkpoints | None |
| `eval_interval` | Frequency of evaluation on validation data | None |

Sources: [configs/neox_arguments.md:4-214](), [megatron/neox_arguments/neox_args.py:664-707]()

## Learning Rate Scheduling

The GPT-NeoX training loop includes a flexible learning rate scheduler that supports various decay patterns to optimize the training process.

```mermaid
flowchart TD
    subgraph "Learning Rate Scheduling"
        init["Initialize AnnealingLR"]
        getLR["get_lr()
        Calculate current LR"]
        step["step()
        Update LR for all param groups"]
        
        subgraph "Decay Types"
            linearDecay["Linear Decay
            lr = start_lr * (end_iter - current_iter) / end_iter"]
            cosineDecay["Cosine Decay
            lr = min_lr + 0.5 * (start_lr - min_lr) * (cos(π * current_iter / end_iter) + 1)"]
            expDecay["Exponential Decay
            lr = start_lr * exp(-0.693 * current_iter / end_iter)"]
            constLR["Constant
            lr = start_lr"]
        end
        
        warmup["Warmup Phase
        lr = start_lr * current_iter / warmup_iter"]
        
        init --> getLR
        getLR --> warmup
        warmup --> Decay["Decay Phase"]
        Decay --> linearDecay
        Decay --> cosineDecay
        Decay --> expDecay
        Decay --> constLR
        linearDecay --> step
        cosineDecay --> step
        expDecay --> step
        constLR --> step
    end
```

Sources: [megatron/learning_rates.py:25-148]()

## Batch Processing and Data Flow

The training loop processes data in batches, with a data pipeline that loads, tokenizes, and formats the data for model training.

```mermaid
flowchart TD
    subgraph "Data Flow in Training Loop"
        dataLoader["build_train_valid_test_data_loaders()
        Creates DataLoaders"]
        dataIterator["Data Iterator
        Provides batches of data"]
        getBatch["get_batch()
        Processes raw data"]
        
        subgraph "Batch Processing"
            tokens["Tokenized Input"]
            labels["Target Labels"]
            lossMask["Loss Mask"]
            attentionMask["Attention Mask"]
            positionIds["Position IDs"]
        end
        
        forwardStep["forward_step()
        Processes batch through model"]
        loss["Loss Computation"]
        
        dataLoader --> dataIterator
        dataIterator --> getBatch
        getBatch --> tokens
        getBatch --> labels
        getBatch --> lossMask
        getBatch --> attentionMask
        getBatch --> positionIds
        tokens --> forwardStep
        labels --> forwardStep
        lossMask --> forwardStep
        attentionMask --> forwardStep
        positionIds --> forwardStep
        forwardStep --> loss
    end
```

Sources: [megatron/training.py:246-248](), [megatron/training.py:355-386](), [megatron/training.py:389-420]()

## Multi-GPU and Distributed Training

GPT-NeoX's training loop is designed for distributed training across multiple GPUs and nodes, supporting various parallelism strategies.

```mermaid
flowchart TD
    subgraph "Distributed Training"
        dp["Data Parallelism
        Same model, different data on each GPU"]
        tp["Tensor Parallelism
        Split model tensors across GPUs"]
        pp["Pipeline Parallelism
        Split model layers across GPUs"]
        
        mpu["Megatron Parallel Utilities
        Manages tensor parallelism"]
        deepspeed["DeepSpeed Integration
        Manages distributed training"]
        
        gradReduce["average_losses_across_data_parallel_group()
        Synchronizes gradients"]
        
        dp --> gradReduce
        tp --> mpu
        pp --> deepspeed
        mpu --> trainLoop["Training Loop"]
        deepspeed --> trainLoop
        gradReduce --> trainLoop
    end
```

Sources: [megatron/training.py:533-541](), [megatron/neox_arguments/neox_args.py:55-99]()

## Error Handling and Monitoring

The training loop includes mechanisms to monitor the training process, detect issues, and handle errors gracefully.

```mermaid
flowchart TD
    subgraph "Training Monitoring"
        overflow["OverflowMonitor
        Detects numerical instability"]
        gradNorm["log_grad_norm
        Tracks gradient magnitudes"]
        paramNorm["log_param_norm
        Tracks parameter magnitudes"]
        lossTrack["Tracks loss metrics"]
        
        timers["Timers
        Measures performance of operations"]
        
        overflow --> checkSkip["Skip iteration on overflow"]
        gradNorm --> tb["TensorBoard Logging"]
        paramNorm --> tb
        lossTrack --> tb
        
        tb --> wandb["Weights & Biases"]
        tb --> comet["Comet ML"]
        
        timers --> performanceLog["Performance Metrics"]
    end
```

Sources: [megatron/training.py:233-239](), [megatron/training.py:750-898]()

## Integration with Other Systems

The training loop interfaces with several other systems in the GPT-NeoX framework:

1. **Configuration System**: Uses NeoXArgs to configure all aspects of training
2. **Model Architecture**: Creates and updates the model
3. **Parallelism System**: Distributes training across GPUs
4. **Data Loading**: Fetches and processes training data
5. **Checkpointing**: Saves and loads model state
6. **Logging**: Records metrics and progress

```mermaid
flowchart TD
    subgraph "System Integration"
        config["NeoXArgs Configuration System"]
        model["Model Architecture"]
        parallel["Parallelism System"]
        data["Data Loading System"]
        checkpoint["Checkpointing System"]
        logging["Logging System"]
        
        config --> trainLoop["Training Loop"]
        trainLoop --> model
        trainLoop --> data
        parallel --> trainLoop
        trainLoop --> checkpoint
        trainLoop --> logging
    end
```

Sources: [megatron/training.py:219-352](), [train.py:18-36]()

## Advanced Features

The GPT-NeoX training loop includes several advanced features to enhance training:

### Curriculum Learning

Supports curriculum learning, where sequence length gradually increases during training.

```python
if is_train and neox_args.curriculum_learning and neox_args.curriculum_seqlen < neox_args.seq_length:
    loss_mask = loss_mask[:, : neox_args.curriculum_seqlen].contiguous()
    labels = labels[:, : neox_args.curriculum_seqlen].contiguous()
```

Sources: [megatron/training.py:660-666]()

### Mixture of Experts Support

The training loop handles Mixture of Experts (MoE) models with appropriate loss functions and routing.

```python
if neox_args.moe_num_experts > 1:
    if neox_args.moe_type == "deepspeed":
        moe_loss = neox_args.moe_loss_coeff * sum(m.item() for m in moe_losses)
    elif neox_args.moe_type == "megablocks":
        moe_loss = mb_moe_loss_func(neox_args, loss_mask, outputs)[0]
    else:
        raise ValueError(f"Unsupported moe_type: {neox_args.moe_type}")
else:
    moe_loss = 0.0
```

Sources: [megatron/training.py:671-677]()

### Custom Loss Functions

Supports various training implementations, including Direct Preference Optimization (DPO), Reward Modeling (RM), and KTO.

```python
if neox_args.train_impl == "normal":
    # Standard language modeling loss
    # ...
elif neox_args.train_impl == "kto":
    # KTO loss calculation
    # ...
elif neox_args.train_impl == "reinforce":
    # REINFORCE algorithm
    # ...
elif neox_args.train_impl in ["dpo", "rm"]:
    # Direct Preference Optimization or Reward Modeling
    # ...
```

Sources: [megatron/training.py:652-688]()

## Conclusion

The GPT-NeoX Training Loop provides a comprehensive and flexible framework for training large language models efficiently across multiple GPUs and nodes. It seamlessly integrates with other systems in the GPT-NeoX framework, supports various advanced training features, and includes robust monitoring and error handling capabilities. The training loop is designed to be configurable through the NeoXArgs system, allowing users to easily adapt it to their specific requirements and hardware constraints.

The training loop forms the heart of the GPT-NeoX framework, orchestrating the complex process of training large language models while abstracting away many of the complexities of distributed training.

---

# Page: Optimization

# Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-MUP.md](README-MUP.md)
- [configs/rwkv/170M.yml](configs/rwkv/170M.yml)
- [megatron/learning_rates.py](megatron/learning_rates.py)
- [megatron/model/init_functions.py](megatron/model/init_functions.py)
- [megatron/model/rwkv/__init__.py](megatron/model/rwkv/__init__.py)
- [megatron/model/rwkv/v6/__init__.py](megatron/model/rwkv/v6/__init__.py)
- [megatron/model/rwkv/v6/cuda/wkv6_cuda.cu](megatron/model/rwkv/v6/cuda/wkv6_cuda.cu)
- [megatron/model/rwkv/v6/cuda/wkv6_op.cpp](megatron/model/rwkv/v6/cuda/wkv6_op.cpp)
- [megatron/mup_substitute.py](megatron/mup_substitute.py)
- [megatron/neox_arguments/deepspeed_args.py](megatron/neox_arguments/deepspeed_args.py)

</details>



This document explains the optimization techniques and strategies available in GPT-NeoX for training large language models efficiently. It covers optimizers, learning rate scheduling, weight initialization methods, and advanced optimization features like ZeRO optimization and μP (mu-Parameterization). For information about the overall training loop, see [Training Loop](#4.1).

## Overview of Optimization in GPT-NeoX

GPT-NeoX provides a comprehensive set of optimization tools designed to enable efficient training of large language models across multiple GPUs. The optimization system integrates deeply with DeepSpeed and includes various features to improve training stability, speed, and memory efficiency.

```mermaid
flowchart TD
    subgraph "Optimization System"
        Optimizers["Optimizers\n(Adam, AdamW, etc.)"] --> LRSchedulers["Learning Rate Schedulers\n(linear, cosine, etc.)"]
        Optimizers --> GradClip["Gradient Clipping"]
        
        InitMethods["Weight Initialization\nMethods"] --> ModelParams["Model Parameters"]
        
        ZeRO["ZeRO Optimization"] --> MemoryOpt["Memory Optimization"]
        
        MixedPrecision["Mixed Precision Training\n(FP16, BF16)"] --> ComputeOpt["Compute Optimization"]
        
        MuP["μP (mu-Parameterization)"] --> ScaleOpt["Scale Optimization"]
    end
    
    subgraph "Configuration"
        DeepSpeedConfig["DeepSpeed Configuration"] --> Optimizers
        DeepSpeedConfig --> ZeRO
        DeepSpeedConfig --> MixedPrecision
        
        NeoXArgs["NeoX Arguments"] --> InitMethods
        NeoXArgs --> LRSchedulers
        NeoXArgs --> MuP
    end
    
    subgraph "Interfaces"
        GetOptimizer["get_optimizer()"] --> Optimizers
        GetLRScheduler["get_learning_rate_scheduler()"] --> LRSchedulers
        GetInitMethods["get_init_methods()"] --> InitMethods
    end
```

Diagram: Optimization System Components and Their Relationships

Sources: [megatron/neox_arguments/deepspeed_args.py:28-282](megatron/neox_arguments/deepspeed_args.py:28-282), [megatron/learning_rates.py:25-148](megatron/learning_rates.py:25-148), [megatron/model/init_functions.py:25-227](megatron/model/init_functions.py:25-227)

## Optimizers

GPT-NeoX supports multiple optimizers through DeepSpeed. The optimizer configuration is specified through the DeepSpeed configuration system.

### Available Optimizers

The primary optimizers supported in GPT-NeoX include:

- **Adam** - The standard Adam optimizer
- **AdamW** - Adam with weight decay correction
- **OneBitAdam** - A communication-efficient variant of Adam
- **Lamb** - Layer-wise Adaptive Moments for Batch optimization
- **OneBitLamb** - Communication-efficient variant of Lamb

Additionally, any optimizer available in PyTorch can be imported and used.

### Optimizer Configuration

Optimizer configuration is specified as part of the DeepSpeed configuration using the `optimizer` parameter, which accepts a dictionary with `type` and `params` keys:

```
optimizer = {
    "type": "Adam",
    "params": {
        "lr": 0.0008,
        "betas": [0.9, 0.95],
        "eps": 1.0e-8,
    }
}
```

This example shows the optimizer configuration from the RWKV model configuration, which uses Adam with specific hyperparameters.

Sources: [megatron/neox_arguments/deepspeed_args.py:54-61](megatron/neox_arguments/deepspeed_args.py:54-61), [configs/rwkv/170M.yml:40-47](configs/rwkv/170M.yml:40-47)

## Learning Rate Scheduling

GPT-NeoX implements learning rate scheduling through the `AnnealingLR` class, which provides various decay strategies to gradually reduce the learning rate during training.

### Learning Rate Decay Strategies

The following decay strategies are available:

1. **Linear Decay** - Linearly decreases the learning rate from the initial value to the minimum LR
2. **Cosine Decay** - Follows a cosine curve from the initial LR to the minimum LR
3. **Exponential Decay** - Exponentially decreases the learning rate
4. **Constant** - Maintains a constant learning rate with no decay

All decay strategies also support an initial warmup period where the learning rate linearly increases from 0 to the initial value.

```mermaid
graph TD
    subgraph "AnnealingLR"
        Init["Initialize\nwith optimizer,\nstart_lr, decay_style"] --> Warmup["Warmup Phase\nLR increases linearly"]
        Warmup --> DecayPhase["Decay Phase"]
        
        DecayPhase --> |"decay_style='linear'"| Linear["Linear Decay\nLR = start_lr * (end_iter - current_iter) / end_iter"]
        DecayPhase --> |"decay_style='cosine'"| Cosine["Cosine Decay\nLR = min_lr + (start_lr - min_lr) * 0.5 * (cos(π * iter / total) + 1)"]
        DecayPhase --> |"decay_style='exponential'"| Exp["Exponential Decay\nLR = start_lr * exp(-0.693 * iter / total)"]
        DecayPhase --> |"decay_style='constant'"| Constant["Constant\nLR = start_lr"]
        
        Linear --> FinalLR["Final LR = max(calculated_lr, min_lr)"]
        Cosine --> FinalLR
        Exp --> FinalLR
        Constant --> FinalLR
    end
```

Diagram: Learning Rate Scheduling Process in AnnealingLR

Sources: [megatron/learning_rates.py:25-148](megatron/learning_rates.py:25-148)

### Learning Rate Scheduler Configuration

Learning rate scheduling is configured as part of the DeepSpeed configuration through the `scheduler` parameter:

```python
scheduler = {
    "type": "WarmupLR",  # or other scheduler types supported by DeepSpeed
    "params": {
        "warmup_min_lr": 0.0,
        "warmup_max_lr": 0.0008,
        "warmup_num_steps": 1000
    }
}
```

GPT-NeoX also provides its own learning rate scheduling through the `lr_decay_style` parameter, which can be set to `"linear"`, `"cosine"`, `"exponential"`, or `"constant"`.

Sources: [megatron/neox_arguments/deepspeed_args.py:63-70](megatron/neox_arguments/deepspeed_args.py:63-70), [megatron/learning_rates.py:63-89](megatron/learning_rates.py:63-89)

## Weight Initialization Methods

GPT-NeoX supports a variety of weight initialization methods that can significantly impact training stability and convergence. These methods are implemented in the `init_functions.py` file.

### Available Initialization Methods

The table below summarizes the available initialization methods:

| Method Name | Description | Implementation | Reference |
|-------------|-------------|----------------|-----------|
| `normal` | Standard normal initialization with configurable standard deviation | `init_method_normal` | - |
| `scaled_normal` | Normal initialization with standard deviation scaled by layer depth | `scaled_init_method_normal` | - |
| `orthogonal` | Fills the tensor with a (semi) orthogonal matrix | `orthogonal_init_method` | Saxe et al. (2013) |
| `scaled_orthogonal` | Orthogonal initialization scaled by layer depth | `orthogonal_init_method` | Nestler et al. (2021) |
| `xavier_uniform` | Uniform Xavier/Glorot initialization | `xavier_uniform_init_method` | Glorot & Bengio (2010) |
| `xavier_normal` | Normal Xavier/Glorot initialization | `xavier_normal_init_method` | Glorot & Bengio (2010) |
| `wang_init` | Specific normal initialization scaled by depth and dimension | `wang_init_method` | - |
| `small_init` | Small normal initialization for self-attention transformers | `small_init_init_method` | Nguyen & Salazar (2019) |
| `single_residual_scaled_normal` | Scaled normal but with a single residual per layer (for Mamba) | `scaled_init_method_normal` | - |

Sources: [megatron/model/init_functions.py:25-227](megatron/model/init_functions.py:25-227)

### Weight Initialization Process

The `get_init_methods` function is responsible for returning the appropriate initialization functions based on the configuration:

```mermaid
flowchart TD
    NeoXArgs["NeoXArgs Configuration"] --> |"init_method, output_layer_init_method"| GetInitMethods["get_init_methods()"]
    
    GetInitMethods --> |"returns tuple of functions"| InitFunctions["(init_method_fn, output_layer_init_method_fn)"]
    
    InitFunctions --> |"used in"| ModelInit["Model Parameter Initialization"]
    
    subgraph "Available Initialization Methods"
        Normal["normal"]
        ScaledNormal["scaled_normal"]
        Orthogonal["orthogonal"]
        ScaledOrthogonal["scaled_orthogonal"]
        XavierUniform["xavier_uniform"]
        XavierNormal["xavier_normal"]
        WangInit["wang_init"]
        SmallInit["small_init"]
        SingleResidualScaled["single_residual_scaled_normal"]
    end
    
    GetInitMethods --> |"selects based on name"| Normal
    GetInitMethods --> |"selects based on name"| ScaledNormal
    GetInitMethods --> |"selects based on name"| Orthogonal
    GetInitMethods --> |"selects based on name"| ScaledOrthogonal
    GetInitMethods --> |"selects based on name"| XavierUniform
    GetInitMethods --> |"selects based on name"| XavierNormal
    GetInitMethods --> |"selects based on name"| WangInit
    GetInitMethods --> |"selects based on name"| SmallInit
    GetInitMethods --> |"selects based on name"| SingleResidualScaled
    
    MuP["μP (mu-Parameterization)"] --> |"modifies"| InitFunctions
```

Diagram: Weight Initialization Process

Sources: [megatron/model/init_functions.py:178-227](megatron/model/init_functions.py:178-227)

## Advanced Optimization Techniques

GPT-NeoX includes several advanced optimization techniques to improve training efficiency and enable training of larger models.

### Gradient Clipping

Gradient clipping prevents exploding gradients by limiting their magnitude. It can be enabled through the `gradient_clipping` parameter in the DeepSpeed configuration:

```python
gradient_clipping = 1.0  # Clip gradients with norm > 1.0
```

Sources: [megatron/neox_arguments/deepspeed_args.py:117-120](megatron/neox_arguments/deepspeed_args.py:117-120), [configs/rwkv/170M.yml:72](configs/rwkv/170M.yml:72)

### Mixed Precision Training

GPT-NeoX supports mixed precision training through DeepSpeed, allowing models to be trained using 16-bit floating point (FP16) or brain floating point (BF16) arithmetic. This reduces memory usage and can speed up training on compatible hardware.

Three options are available:

1. **FP16 Training** - Using the `fp16` parameter
2. **BF16 Training** - Using the `bf16` parameter (requires hardware support like NVIDIA A100)
3. **Automatic Mixed Precision (AMP)** - Using the `amp` parameter

Example BF16 configuration:

```python
bf16 = {
    "bf16": true,
    "enabled": true,
    "loss_scale": 0,
    "loss_scale_window": 1000,
    "initial_scale_power": 12,
    "hysteresis": 2,
    "min_loss_scale": 1
}
```

Sources: [megatron/neox_arguments/deepspeed_args.py:92-115](megatron/neox_arguments/deepspeed_args.py:92-115), [configs/rwkv/170M.yml:78-86](configs/rwkv/170M.yml:78-86)

### ZeRO Optimization

ZeRO (Zero Redundancy Optimizer) is a memory optimization technique that partitions optimizer states, gradients, and model parameters across data parallel processes to reduce memory usage. GPT-NeoX supports ZeRO through DeepSpeed:

```mermaid
flowchart TD
    subgraph "ZeRO Optimization"
        ZeRO["ZeRO Configuration"] --> Stage["Stage (0-3)"]
        ZeRO --> AllGather["Allgather Parameters"]
        ZeRO --> ReduceScatter["Reduce Scatter"]
        ZeRO --> ContiguousGradients["Contiguous Gradients"]
        
        Stage --> Stage1["Stage 1\nPartition Optimizer States"]
        Stage --> Stage2["Stage 2\nPartition Gradients"]
        Stage --> Stage3["Stage 3\nPartition Parameters"]
        
        Stage1 --> MemReduction1["Memory Reduction: ~2x"]
        Stage2 --> MemReduction2["Memory Reduction: ~4x"]
        Stage3 --> MemReduction3["Memory Reduction: N×"]
    end
```

Diagram: ZeRO Optimization Stages and Features

Example ZeRO configuration:

```python
zero_optimization = {
    "stage": 1,
    "allgather_partitions": True,
    "allgather_bucket_size": 500000000,
    "overlap_comm": True,
    "reduce_scatter": True,
    "reduce_bucket_size": 500000000,
    "contiguous_gradients": True
}
```

Sources: [megatron/neox_arguments/deepspeed_args.py:124-129](megatron/neox_arguments/deepspeed_args.py:124-129), [configs/rwkv/170M.yml:51-59](configs/rwkv/170M.yml:51-59)

## μP (mu-Parameterization)

GPT-NeoX includes support for μP (mu-Parameterization), which is a technique for parameterizing neural networks to make them more robust to changes in width (model size). This is particularly useful for transfer learning between models of different sizes.

### μP Configuration

To use μP in GPT-NeoX, the following parameters can be configured:

```python
use_mup = True  # Enable μP
save_base_shapes = False  # Generate base shapes file
base_shapes_file = "base-shapes"  # Path to base shapes file
coord_check = False  # Generate coordinate check plots
mup_init_scale = 1.0  # Initialization scale for μP
mup_attn_temp = 1.0  # Attention temperature for μP
mup_output_temp = 1.0  # Output temperature for μP
mup_embedding_mult = 1.0  # Embedding multiplier for μP
mup_rp_embedding_mult = 1.0  # RP embedding multiplier for μP
```

### Using μP for Training

The process of using μP in GPT-NeoX involves:

1. **Generating base shapes** - Run once with `save_base_shapes=True` to generate reference model shapes
2. **Coordinate check** (optional) - Verify μP implementation with `coord_check=True`
3. **Hyperparameter tuning** - Tune μP-specific hyperparameters on a smaller model
4. **Transfer to larger model** - Apply the tuned hyperparameters to the full-sized model

```mermaid
flowchart TD
    subgraph "μP Training Process"
        ConfigMuP["Configure μP\nuse_mup=true"] --> GenBaseShapes["Generate Base Shapes\nsave_base_shapes=true"]
        GenBaseShapes --> |"creates"| BaseShapesFile["Base Shapes File"]
        
        BaseShapesFile --> OptionalCoordCheck["Optional: Coordinate Check\ncoord_check=true"]
        OptionalCoordCheck --> |"generates"| CoordPlots["Coordinate Check Plots"]
        
        BaseShapesFile --> TuneHyperparams["Tune Hyperparameters\non Small Model"]
        TuneHyperparams --> |"optimizes"| MuPHyperparams["μP Hyperparameters\n- mup_init_scale\n- mup_attn_temp\n- mup_output_temp\n- etc."]
        
        MuPHyperparams --> TransferToLarge["Transfer to\nLarge Model"]
        TransferToLarge --> Train["Train Large Model\nwith μP"]
    end
```

Diagram: μP Configuration and Training Process

Sources: [README-MUP.md:1-50](README-MUP.md:1-50), [megatron/model/init_functions.py:25-61](megatron/model/init_functions.py:25-61), [megatron/learning_rates.py:39-40](megatron/learning_rates.py:39-40), [megatron/learning_rates.py:98-101](megatron/learning_rates.py:98-101), [megatron/mup_substitute.py:1-212](megatron/mup_substitute.py:1-212)

### Effect of μP on Initialization and Learning Rate

When μP is enabled:

1. **Weight Initialization** - Initialization methods are modified to use the μP-specific initializers, which scale weights differently based on layer width.
2. **Learning Rate Scaling** - Learning rates are scaled by the width multiplier for each parameter group.

This helps maintain stable gradient statistics across models of different sizes, enabling better scaling properties.

Sources: [megatron/model/init_functions.py:28-61](megatron/model/init_functions.py:28-61), [megatron/learning_rates.py:98-101](megatron/learning_rates.py:98-101)

## Integration with DeepSpeed

GPT-NeoX's optimization system is deeply integrated with DeepSpeed, which provides many of the advanced optimization features.

```mermaid
flowchart TD
    subgraph "GPT-NeoX"
        NeoXArgs["NeoXArgs Configuration"] --> DSConfig["DeepSpeed Configuration"]
        InitMethods["Initialization Methods"] --> ModelInit["Model Initialization"]
        AnnealingLR["AnnealingLR Scheduler"] --> LRScheduling["Learning Rate Scheduling"]
    end
    
    subgraph "DeepSpeed"
        DSEngine["DeepSpeed Engine"] --> Optimizer["Optimizer"]
        DSEngine --> LRScheduler["LR Scheduler"]
        DSEngine --> ZeROOpt["ZeRO Optimizer"]
        DSEngine --> MixedPrec["Mixed Precision"]
        DSEngine --> GradClipping["Gradient Clipping"]
    end
    
    DSConfig --> DSEngine
    ModelInit --> DSEngine
    LRScheduling --> DSEngine
```

Diagram: Integration of GPT-NeoX Optimization with DeepSpeed

The DeepSpeed configuration in GPT-NeoX is handled by the `NeoXArgsDeepspeedConfig` class, which provides a comprehensive set of parameters for configuring the optimization process.

Sources: [megatron/neox_arguments/deepspeed_args.py:28-282](megatron/neox_arguments/deepspeed_args.py:28-282)

## Conclusion

GPT-NeoX provides a comprehensive optimization system that leverages DeepSpeed to enable efficient training of large language models. The system includes various optimizers, learning rate schedulers, initialization methods, and advanced techniques like ZeRO optimization and μP (mu-Parameterization). By carefully configuring these components, users can achieve optimal training performance and stability for models of different sizes.

---

# Page: Checkpointing

# Checkpointing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/README.md](configs/README.md)
- [megatron/checkpointing.py](megatron/checkpointing.py)
- [megatron/data/blendable_dataset.py](megatron/data/blendable_dataset.py)
- [megatron/data/data_utils.py](megatron/data/data_utils.py)
- [megatron/data/gpt2_dataset.py](megatron/data/gpt2_dataset.py)
- [megatron/data/samplers.py](megatron/data/samplers.py)
- [megatron/model/word_embeddings.py](megatron/model/word_embeddings.py)
- [tests/common.py](tests/common.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/model/test_model_checkpoint.py](tests/model/test_model_checkpoint.py)
- [tests/model/test_model_generation.py](tests/model/test_model_generation.py)
- [tests/model/test_model_instantiation.py](tests/model/test_model_instantiation.py)
- [tests/model/test_model_train.py](tests/model/test_model_train.py)
- [tests/test_configs/test_train_base.yml](tests/test_configs/test_train_base.yml)
- [tests/unit/test_arguments.py](tests/unit/test_arguments.py)
- [tests/unit/test_launcher_scripts.py](tests/unit/test_launcher_scripts.py)
- [tools/datasets/preprocess_data_with_chat_template.py](tools/datasets/preprocess_data_with_chat_template.py)

</details>



The checkpointing system in GPT-NeoX is responsible for saving and loading model states during training. It provides mechanisms for resuming interrupted training, evaluating model performance, enabling model deployment, and facilitating model fine-tuning. This page documents the checkpoint system architecture, saving and loading processes, validation mechanisms, and configuration options.

## Overview

The checkpointing system primarily uses DeepSpeed for saving and loading model states, with additional functionality for checkpoint validation, management, and cloud storage integration.

```mermaid
graph TD
    subgraph "Checkpoint System Architecture"
        SaveCheckpoint["save_checkpoint()"] --> SaveDS["save_ds_checkpoint()"]
        SaveDS --> DeepSave["model.save_checkpoint()"]
        SaveCheckpoint --> |"if configured"| S3Upload["upload_checkpoint()"]
        SaveCheckpoint --> |"if configured"| DeleteOld["delete_old_checkpoints()"]
        
        LoadCheckpoint["load_checkpoint()"] --> LoadDS["model.load_checkpoint()"]
        LoadCheckpoint --> |"validates"| CheckArgs["check_checkpoint_args()"]
        LoadCheckpoint --> |"optional"| CheckForward["check_forward_pass()"]
        LoadCheckpoint --> |"if not finetune"| RestoreRNG["restore RNG states"]
    end
```

Sources: [megatron/checkpointing.py:354-370](), [megatron/checkpointing.py:376-483]()

## Checkpoint Saving Process

The checkpoint saving process in GPT-NeoX follows this workflow:

```mermaid
sequenceDiagram
    participant Training as "Training Loop"
    participant SaveFn as "save_checkpoint()"
    participant DSSave as "save_ds_checkpoint()"
    participant Model as "DeepSpeed Model"
    participant Storage as "File System"
    participant S3 as "S3 Storage (Optional)"
    
    Training->>SaveFn: Call with iteration, model, etc.
    SaveFn->>DSSave: Pass model and arguments
    DSSave->>DSSave: Create state dict with:<br/>- iteration<br/>- args (model config)<br/>- RNG states
    
    opt If checkpoint validation enabled
        DSSave->>DSSave: Run forward pass
        DSSave->>DSSave: Store validation logits
    end
    
    DSSave->>Model: model.save_checkpoint()
    Model->>Storage: Write checkpoint files
    
    opt If rank 0 and config files exist
        DSSave->>Storage: Save config files
    end
    
    opt If S3 path configured
        SaveFn->>S3: upload_checkpoint()
    end
    
    opt If keep_last_n_checkpoints set
        SaveFn->>Storage: delete_old_checkpoints()
    end
    
    SaveFn-->>Training: Return
```

The `save_checkpoint` function is the main entry point for saving model states. It:

1. Uses DeepSpeed to save the model, optimizer, and learning rate scheduler states
2. Optionally performs a validation forward pass to store expected outputs
3. Saves configuration files alongside the checkpoint
4. Optionally uploads the checkpoint to S3
5. Manages checkpoint history by deleting old checkpoints

Sources: [megatron/checkpointing.py:354-370](), [megatron/checkpointing.py:182-224]()

### Checkpoint Structure

Checkpoints are organized by iteration number, with a directory structure that supports model parallelism:

```
save_dir/
└── global_step{iteration}/
    ├── mp_rank_{00}/
    │   └── model_optim_rng.pt
    ├── mp_rank_{01}/
    │   └── model_optim_rng.pt
    └── configs/
        └── config files
```

Each checkpoint contains:
- Model weights
- Optimizer states
- Random number generator states
- Training metadata (iteration, arguments)
- Optional validation data

Sources: [megatron/checkpointing.py:138-151](), [megatron/checkpointing.py:154-155]()

## Checkpoint Loading Process

The checkpoint loading process follows this workflow:

```mermaid
sequenceDiagram
    participant Client as "Client (Train/Inference)"
    participant LoadFn as "load_checkpoint()"
    participant Model as "DeepSpeed Model"
    participant Storage as "File System"
    
    Client->>LoadFn: Call with model, optimizer, etc.
    
    opt If specific iteration requested
        LoadFn->>Model: Load with specific tag
    end
    
    LoadFn->>Model: model.load_checkpoint()
    Model->>Storage: Read checkpoint files
    Storage-->>Model: Return checkpoint data
    Model-->>LoadFn: Return checkpoint name & state dict
    
    alt If checkpoint not found
        LoadFn-->>Client: Return iteration 0
    end
    
    opt If finetune mode
        LoadFn->>LoadFn: Set iteration to 0
    else
        LoadFn->>LoadFn: Get iteration from state dict
    end
    
    opt If args exist in state dict
        LoadFn->>LoadFn: check_checkpoint_args()
    end
    
    opt If validation enabled
        LoadFn->>LoadFn: check_forward_pass()
    end
    
    opt If not finetune and RNG loading enabled
        LoadFn->>LoadFn: Restore RNG states
    end
    
    LoadFn-->>Client: Return iteration
```

The `load_checkpoint` function is the main entry point for loading model states. It:

1. Loads the checkpoint using DeepSpeed
2. Determines the iteration number from the checkpoint
3. Validates the loaded checkpoint against expected arguments
4. Optionally validates with a forward pass
5. Restores random number generator states
6. Returns the iteration number

Sources: [megatron/checkpointing.py:376-483]()

## Cloud Storage Integration

GPT-NeoX supports uploading checkpoints to S3 for cloud storage:

```mermaid
flowchart TD
    subgraph "S3 Upload Process"
        UploadCheckpoint["upload_checkpoint()"] --> |"for each file"| Upload["_upload()"]
        Upload --> |"1. Create multipart upload"| S3Init["S3 InitiateMultipartUpload"]
        Upload --> |"2. Generate presigned URLs"| S3URLs["S3 PresignedURLs"]
        Upload --> |"3. Upload parts in parallel"| HFTransfer["hf_transfer.multipart_upload()"]
        Upload --> |"4. Complete multipart upload"| S3Complete["S3 CompleteMultipartUpload"]
    end
```

The upload process:
1. Uses boto3 for S3 API interactions
2. Leverages hf_transfer for efficient multipart uploads
3. Uploads all files in the checkpoint directory
4. Handles parallel uploads for better performance

Sources: [megatron/checkpointing.py:245-312](), [megatron/checkpointing.py:315-351]()

## Validation Mechanisms

GPT-NeoX provides two validation mechanisms for checkpoints:

1. **Argument Validation**: Ensures that the loaded checkpoint is compatible with the current configuration
   - Compares fixed arguments like model size, vocabulary size, and parallel configuration
   - Raises an error if there's a mismatch

2. **Forward Pass Validation**: Ensures that the loaded model produces expected outputs
   - Performs a forward pass with a fixed input
   - Compares output logits with those saved during checkpoint creation
   - Verifies the model behaves consistently after loading

Sources: [megatron/checkpointing.py:53-63](), [megatron/checkpointing.py:66-110](), [megatron/checkpointing.py:113-129]()

## Configuration Parameters

Key configuration parameters related to checkpointing:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `save` | Directory where checkpoints are saved | `"checkpoints"` |
| `load` | Directory from which to load checkpoints | `"checkpoints"` |
| `checkpoint_factor` | Save a checkpoint every N iterations | `10000` |
| `keep_last_n_checkpoints` | Number of checkpoints to keep | `4` |
| `checkpoint_validation_with_forward_pass` | Validate checkpoints with a forward pass | `False` |
| `s3_path` | S3 path for uploading checkpoints | `None` |
| `s3_chunk_size` | Chunk size for S3 multipart uploads | `104857600` (100MB) |
| `no_save_rng` | Do not save random number generator states | `False` |
| `no_load_rng` | Do not load random number generator states | `False` |
| `no_load_optim` | Do not load optimizer states | `False` |
| `finetune` | Load model weights but initialize iteration count from 0 | `False` |

Sources: [configs/README.md:86-96](), [megatron/checkpointing.py:182-207](), [megatron/checkpointing.py:380-397]()

## Checkpoint Management

GPT-NeoX provides functionality to manage checkpoint history with `delete_old_checkpoints`:

```python
delete_old_checkpoints(save_dir, n_to_keep)
```

This function:
1. Lists all checkpoint directories in `save_dir`
2. Sorts them by iteration number
3. Deletes the oldest checkpoints, keeping only the most recent `n_to_keep`

This helps manage disk space, especially during long-running training jobs.

Sources: [megatron/checkpointing.py:158-178]()

## Integration with Training Pipeline

Checkpoints are integrated into the training pipeline through:

1. **Saving**: Checkpoints are saved periodically during training based on the `checkpoint_factor` parameter
2. **Loading**: When resuming training, checkpoints are loaded to restore the model and optimization state
3. **Validation**: During loading, checkpoints can be validated to ensure training resumes correctly

Sources: [megatron/checkpointing.py:354-370](), [megatron/checkpointing.py:376-483]()

## Common Use Cases

### Resuming Training

To resume training from the latest checkpoint:

```python
iteration = load_checkpoint(neox_args, model, optimizer, lr_scheduler)
```

### Fine-tuning

To fine-tune a pre-trained model:

```python
# Set neox_args.finetune = True
iteration = load_checkpoint(neox_args, model, optimizer, lr_scheduler)
# Training will start from iteration 0 but with loaded weights
```

### Loading for Inference

To load a model for inference:

```python
iteration = load_checkpoint(neox_args, model, optimizer, lr_scheduler, inference=True)
```

### Loading a Specific Checkpoint

To load a specific iteration checkpoint:

```python
iteration = load_checkpoint(neox_args, model, optimizer, lr_scheduler, iteration=42)
```

Sources: [megatron/checkpointing.py:376-397](), [tests/model/test_model_checkpoint.py:106-111]()

## Additional Notes

- Checkpoints can take significant disk space, especially for large models. Configure `keep_last_n_checkpoints` appropriately.
- When using distributed training, checkpoints contain states for all model parallel ranks.
- The S3 upload functionality requires the boto3 and hf_transfer libraries to be installed.
- Forward pass validation adds overhead to checkpoint saving and loading but provides additional safety.

Sources: [megatron/checkpointing.py:158-178](), [megatron/checkpointing.py:30-41]()

---

# Page: Parallelism and Distributed Training

# Parallelism and Distributed Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [megatron/model/__init__.py](megatron/model/__init__.py)
- [megatron/model/gpt2_model.py](megatron/model/gpt2_model.py)
- [megatron/model/transformer.py](megatron/model/transformer.py)
- [megatron/model/utils.py](megatron/model/utils.py)
- [megatron/mpu/__init__.py](megatron/mpu/__init__.py)
- [megatron/mpu/initialize.py](megatron/mpu/initialize.py)
- [megatron/mpu/layers.py](megatron/mpu/layers.py)

</details>



This page provides a comprehensive overview of the distributed training systems in GPT-NeoX. It covers the different parallelism strategies implemented, how they work together, and their code implementations. For details on specific parallelism techniques, see the child pages: [Model Parallelism](#5.1), [Pipeline Parallelism](#5.2), and [DeepSpeed Integration](#5.3).

## Overview

GPT-NeoX implements multiple parallelism strategies to efficiently train large language models across GPU clusters. These strategies work in tandem to overcome the memory and computational limitations of individual GPUs while maintaining training efficiency.

```mermaid
flowchart TD
    subgraph "GPT-NeoX Parallelism System"
        direction LR
        
        subgraph "Model Parallelism"
            TP["Tensor Parallelism"] --> |"splits individual layers"| CPL["ColumnParallelLinear"]
            TP --> |"splits individual layers"| RPL["RowParallelLinear"]
        end
        
        subgraph "Pipeline Parallelism"
            PP["Pipeline Parallelism"] --> |"splits model into stages"| DS_PIPE["DeepSpeed PipelineModule"]
            PP --> |"handles microbatches"| MB["Microbatch Processing"]
        end
        
        subgraph "Data Parallelism"
            DP["Data Parallelism"] --> |"replicates model"| GS["Gradient Synchronization"]
            DP --> |"with ZeRO"| OPT["Memory Optimizations"]
        end
        
        subgraph "Sequence Parallelism"
            SP["Sequence Parallelism"] --> |"splits activations"| ACT["Activation Partitioning"]
        end
        
        MPU["Model Parallel Utility\n(MPU)"] --> |"initializes"| TP
        MPU --> |"initializes"| PP
        MPU --> |"initializes"| DP
        MPU --> |"initializes"| SP
        
        DeepSpeed --> |"implements"| PP
        DeepSpeed --> |"optimizes"| DP
        DeepSpeed --> |"provides"| ZeRO["ZeRO Optimizer"]
        DeepSpeed --> |"provides"| AC["Activation Checkpointing"]
    end
```

Sources:
- [megatron/mpu/initialize.py:53-166]()
- [megatron/model/transformer.py:382-589]()
- [megatron/model/gpt2_model.py:96-181]()

## Parallelism Strategies

GPT-NeoX implements four main forms of parallelism:

1. **Tensor Parallelism (Model Parallelism)**: Divides individual model layers across GPUs
2. **Pipeline Parallelism**: Splits the model vertically into stages, with each stage on different GPUs
3. **Data Parallelism**: Replicates the model across GPUs, each processing different data samples
4. **Sequence Parallelism**: Partitions the sequence dimension of tensors across GPUs

The table below summarizes these parallelism strategies:

| Parallelism Type | What's Distributed | Communication Pattern | Memory Savings | Primary Classes |
|------------------|-------------------|----------------------|----------------|----------------|
| Tensor Parallelism | Layer parameters | All-gather, Reduce-scatter | Parameters | `ColumnParallelLinear`, `RowParallelLinear` |
| Pipeline Parallelism | Model layers | Forward/backward passes | Parameters, Activations | `GPT2ModelPipe`, `PipelineModule` |
| Data Parallelism | Data samples | Gradient all-reduce | Activations* | DeepSpeed data parallel |
| Sequence Parallelism | Activations | All-gather, Reduce-scatter | Activations | `_pre_transformer_block`, `_post_transformer_block` |

*With ZeRO optimization, data parallelism can also reduce parameter memory.

Sources:
- [megatron/mpu/layers.py:383-794]()
- [megatron/model/gpt2_model.py:96-143]()
- [megatron/model/utils.py:414-429]()

## Process Group Management (MPU)

The Model Parallel Utility (MPU) system initializes and manages process groups for different parallelism strategies. These process groups define which GPUs communicate with each other during training.

```mermaid
flowchart TD
    subgraph "Process Group Initialization"
        init["initialize_model_parallel()"] --> model_group["Model Parallel Group\n(Tensor Parallel)"]
        init --> data_group["Data Parallel Group"]
        init --> pipe_group["Pipeline Parallel Group"]
        init --> io_group["I/O Parallel Group"]
        
        world_size["World Size\n(Total GPUs)"] --> |"divided by"| model_size["Model Parallel Size"]
        world_size --> |"divided by"| topo["3D Topology"]
        
        model_group --> MP_func["get_model_parallel_group()"]
        data_group --> DP_func["get_data_parallel_group()"]
        pipe_group --> PP_func["get_pipe_parallel_group()"]
        
        MP_func --> MP_comms["Model Parallel Communications"]
        DP_func --> DP_comms["Data Parallel Communications"]
        PP_func --> PP_comms["Pipeline Parallel Communications"]
    end
```

Sources:
- [megatron/mpu/initialize.py:53-166]()
- [megatron/mpu/initialize.py:169-212]()
- [megatron/mpu/__init__.py:15-60]()

## Tensor Parallelism

Tensor Parallelism (also called Model Parallelism in the codebase) divides individual layers of the model across multiple GPUs. This is implemented through two key classes:

1. `ColumnParallelLinear`: Splits the output dimension of linear layers
2. `RowParallelLinear`: Splits the input dimension of linear layers

### Parallel Linear Layers

```mermaid
graph TD
    subgraph "Tensor Parallelism Implementation"
        input["Input Tensor"] --> CPL["ColumnParallelLinear"]
        CPL --> |"output_parallel"| AG["All-Gather\n(if gather_output=True)"]
        AG --> output["Output Tensor"]
        
        input2["Input Tensor"] --> |"if input_is_parallel=False"| Scatter["Scatter"]
        Scatter --> RPL["RowParallelLinear"]
        RPL --> |"output_parallel"| RS["Reduce\n(if parallel_output=False)"]
        RS --> output2["Output Tensor"]
    end
```

The communication patterns used by these layers are:

- **All-Gather**: Collects outputs from all GPUs in a model parallel group (used in `ColumnParallelLinear`)
- **Reduce**: Sums outputs from all GPUs in a model parallel group (used in `RowParallelLinear`)
- **Scatter**: Distributes inputs across GPUs in a model parallel group (used in `RowParallelLinear`)

Sources:
- [megatron/mpu/layers.py:383-567]()
- [megatron/mpu/layers.py:591-794]()
- [megatron/model/utils.py:414-429]()

### Transformer Implementation

The transformer architecture makes extensive use of tensor parallelism through parallel attention and MLP layers:

```mermaid
graph TD
    subgraph "Parallel Transformer Layer"
        input["Input [s, b, h]"] --> LN1["Input LayerNorm"]
        LN1 --> SA["ParallelSelfAttention"]
        SA --> |"+ residual"| R1["Residual Connection"]
        R1 --> LN2["Post-Attention LayerNorm"]
        LN2 --> PMLP["ParallelMLP"]
        PMLP --> |"+ residual"| R2["Residual Connection"]
        R2 --> output["Output [s, b, h]"]
        
        SA --> |"contains"| QKV["Query-Key-Value\n(ColumnParallelLinear)"]
        SA --> |"contains"| PO["Projection Output\n(RowParallelLinear)"]
        
        PMLP --> |"contains"| FC1["First Projection\n(ColumnParallelLinear)"]
        PMLP --> |"contains"| FC2["Second Projection\n(RowParallelLinear)"]
    end
```

Sources:
- [megatron/model/transformer.py:322-959]()
- [megatron/model/transformer.py:90-187]()
- [megatron/model/transformer.py:962-1245]()

## Pipeline Parallelism

Pipeline parallelism divides the model vertically into stages, with each stage assigned to a different GPU. GPT-NeoX uses DeepSpeed's implementation of pipeline parallelism.

```mermaid
graph TD
    subgraph "Pipeline Parallel Implementation"
        GPT2ModelPipe["GPT2ModelPipe\n(PipelineModule)"] --> |"contains"| specs["Layer Specs"]
        
        subgraph "Layer Specifications"
            embed["Embedding Layer"]
            transf["Transformer Layers"]
            norm["Final LayerNorm"]
            lm_head["LM Head"]
        end
        
        specs --> |"builds"| embed
        specs --> |"builds"| transf
        specs --> |"builds"| norm
        specs --> |"builds"| lm_head
        
        microbatch["Microbatch Processing"] --> |"forward"| F1["Stage 1 Forward"]
        F1 --> |"forward"| F2["Stage 2 Forward"]
        F2 --> |"forward"| F3["Stage 3 Forward"]
        F3 --> |"backward"| B3["Stage 3 Backward"]
        B3 --> |"backward"| B2["Stage 2 Backward"]
        B2 --> |"backward"| B1["Stage 1 Backward"]
    end
```

The pipeline is initialized in `GPT2ModelPipe`, which inherits from DeepSpeed's `PipelineModule`. The model is divided into stages including:
1. Embedding layer
2. Transformer layers
3. Final LayerNorm
4. Language modeling head

Sources:
- [megatron/model/gpt2_model.py:96-143]()
- [megatron/model/gpt2_model.py:183-343]()

## Sequence Parallelism

Sequence Parallelism is a form of tensor parallelism that partitions the sequence dimension across GPUs to reduce memory usage of activations. It's implemented through special communication patterns in the forward and backward passes.

```mermaid
graph TD
    subgraph "Sequence Parallelism"
        input["Input Tensor [s, b, h]"] --> |"partition across sequence dimension"| part["Partitioned Input\n[s/n, b, h]"]
        part --> |"process locally"| comp["Local Computation"]
        comp --> |"gather across sequence dimension"| gather["All-Gather\n(in forward pass)"]
        gather --> |"process"| linear["Linear Layer"]
        linear --> |"partition again"| rs["Reduce-Scatter\n(in backward pass)"]
        rs --> output["Output Tensor"]
    end
```

Key components of sequence parallelism:
- Uses sequence dimension instead of batch dimension for partitioning
- Integrates with existing tensor parallel layers
- Reduces memory usage for activations, which can be a bottleneck in large models

Sources:
- [megatron/model/utils.py:374-412]()
- [megatron/mpu/layers.py:566-584]()
- [megatron/mpu/layers.py:777-794]()

## Data Parallelism and DeepSpeed Integration

GPT-NeoX uses DeepSpeed for data parallelism and various optimizations like ZeRO (Zero Redundancy Optimizer) and activation checkpointing.

```mermaid
graph TD
    subgraph "DeepSpeed Integration"
        DP["Data Parallelism"] --> |"uses"| ZeRO["ZeRO Optimizer"]
        ZeRO --> |"implements"| Sharding["Parameter Sharding"]
        ZeRO --> |"implements"| OffloadCPU["CPU Offloading"]
        ZeRO --> |"implements"| OffloadNVMe["NVMe Offloading"]
        
        Training["Training Loop"] --> |"uses"| ActCheck["Activation Checkpointing"]
        ActCheck --> |"reduces"| MemUsage["Memory Usage"]
        
        Training --> |"uses"| MixedPrec["Mixed Precision Training"]
        MixedPrec --> |"reduces"| CompTime["Computation Time"]
        
        Training --> |"uses"| GradAcc["Gradient Accumulation"]
        GradAcc --> |"increases"| EffBatch["Effective Batch Size"]
    end
```

DeepSpeed's integration provides several benefits:
- ZeRO optimizer for parameter sharding and reduced memory usage
- Activation checkpointing for trading computation for memory
- Efficient communication primitives for large-scale training
- Mixed-precision training for faster computation

Sources:
- [megatron/model/gpt2_model.py:131-143]()
- [megatron/model/transformer.py:1022-1049]()

## Coordination Between Parallelism Strategies

GPT-NeoX coordinates the different parallelism strategies to work together efficiently:

```mermaid
graph TD
    subgraph "Parallelism Coordination"
        world["World Size\n(Total GPUs)"] --> |"divided into"| TP["Tensor Parallel Size"]
        world --> |"divided into"| PP["Pipeline Parallel Size"] 
        world --> |"divided into"| DP["Data Parallel Size"]
        
        constraint["TP * PP * DP = World Size"]
        
        TP --> MPU["MPU Initialization"]
        PP --> MPU
        DP --> MPU
        
        MPU --> |"creates"| model_group["Model Parallel Group"]
        MPU --> |"creates"| pipe_group["Pipeline Parallel Group"]
        MPU --> |"creates"| data_group["Data Parallel Group"]
        
        model_group --> TL["Transformer Layers"]
        pipe_group --> GPT2["GPT2ModelPipe"]
        data_group --> DS["DeepSpeed Optimizer"]
    end
```

The initialization process ensures all parallel strategies are properly coordinated:
- Tensor parallelism splits individual layers
- Pipeline parallelism divides the model vertically
- Data parallelism replicates the model across workers
- Communication groups ensure proper gradient synchronization

Sources:
- [megatron/mpu/initialize.py:53-166]()
- [megatron/model/gpt2_model.py:131-143]()
- [megatron/model/transformer.py:356-367]()

## Communication Patterns

The different parallelism strategies use specific communication patterns to exchange data between GPUs:

| Parallelism Type | Forward Pass | Backward Pass |
|------------------|--------------|--------------|
| Tensor Parallelism (Column) | Local computation, All-gather (optional) | Local grad computation, All-reduce |
| Tensor Parallelism (Row) | Scatter, Local computation, Reduce | Local backward, All-gather gradients |
| Pipeline Parallelism | Send activations to next stage | Send gradients to previous stage |
| Data Parallelism | Local computation | All-reduce gradients |
| Sequence Parallelism | Gather, Local computation | Reduce-scatter gradients |

These communication patterns are implemented in:
- [megatron/mpu/mappings.py]() (not shown in snippets but referenced)
- [megatron/mpu/layers.py:383-794]()

## Configuration and Practical Considerations

When configuring GPT-NeoX for distributed training, there are several important considerations:

1. **Balancing Parallelism Strategies**: 
   - Tensor parallelism reduces parameter memory but increases communication
   - Pipeline parallelism reduces communication but may lead to GPU underutilization
   - Data parallelism is efficient but doesn't help with model size

2. **Memory Hierarchy Optimization**:
   - Use tensor parallelism for memory-bound layers (e.g., attention)
   - Use pipeline parallelism for compute-bound sections
   - ZeRO optimizer can further reduce memory usage

3. **Communication Overhead**:
   - Network topology between GPUs affects performance
   - NVLink connections between GPUs in the same node reduce communication bottlenecks
   - Balance parallel strategies based on your hardware configuration

Sources:
- [megatron/model/utils.py:414-429]()
- [megatron/model/gpt2_model.py:351-380]()

## Summary

GPT-NeoX's distributed training system combines multiple parallelism strategies to efficiently scale language model training to massive model sizes. The key components are:

1. **Model Parallel Utility (MPU)**: Initializes and manages process groups for communication
2. **Tensor Parallelism**: Splits layers across GPUs through `ColumnParallelLinear` and `RowParallelLinear`
3. **Pipeline Parallelism**: Divides the model into stages using DeepSpeed's `PipelineModule`
4. **Data Parallelism**: Replicates models and distributes data using DeepSpeed optimizations
5. **Sequence Parallelism**: Partitions the sequence dimension to reduce activation memory

This integrated approach allows GPT-NeoX to train models with tens or hundreds of billions of parameters on clusters of GPUs.

Sources:
- [megatron/mpu/initialize.py:53-166]()
- [megatron/mpu/layers.py:383-794]()
- [megatron/model/gpt2_model.py:96-181]()
- [megatron/model/transformer.py:322-959]()

---

# Page: Model Parallelism

# Model Parallelism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [megatron/model/__init__.py](megatron/model/__init__.py)
- [megatron/model/gpt2_model.py](megatron/model/gpt2_model.py)
- [megatron/model/transformer.py](megatron/model/transformer.py)
- [megatron/model/utils.py](megatron/model/utils.py)
- [megatron/mpu/__init__.py](megatron/mpu/__init__.py)
- [megatron/mpu/initialize.py](megatron/mpu/initialize.py)
- [megatron/mpu/layers.py](megatron/mpu/layers.py)

</details>



Model Parallelism in GPT-NeoX is a technique that splits model parameters across multiple GPUs to enable training of large language models that would not fit in the memory of a single GPU. This page explains how model parallelism is implemented in GPT-NeoX, focusing on tensor parallelism which partitions individual layers across GPUs.

For information about pipeline parallelism, which splits the model across different layers rather than within layers, see [Pipeline Parallelism](#5.2). For information about DeepSpeed integration with model parallelism, see [DeepSpeed Integration](#5.3).

## Model Parallelism Overview

In model parallelism (also called tensor parallelism), specific layers of the neural network are split across multiple GPUs. This differs from data parallelism, where each GPU has a complete copy of the model but processes different data samples.

### Concept Diagram

```mermaid
graph TD
    subgraph "Model Parallelism (Tensor Parallelism)"
        input["Input Tensor"]
        output["Output Tensor"]
        
        subgraph "GPU 0"
            W0["Weight Matrix\nPart 0"]
        end
        
        subgraph "GPU 1"
            W1["Weight Matrix\nPart 1"]
        end
        
        input --> W0
        input --> W1
        W0 --> comm["Communication\n(All-Gather/Reduce)"]
        W1 --> comm
        comm --> output
    end
```

Sources: [megatron/mpu/layers.py:383-794](), [megatron/model/transformer.py:90-187]()

## Key Components of Model Parallelism

### Process Group Initialization

Model parallelism begins with initializing process groups that determine how GPUs are organized and communicate with each other.

```mermaid
flowchart TD
    initialize["initialize_model_parallel()"] --> worldSize["Get World Size"]
    worldSize --> createGroups["Create Process Groups"]
    createGroups --> MP["Model Parallel Group\n(split model across these)"]
    createGroups --> DP["Data Parallel Group\n(replicate model on these)"]
    
    subgraph "Example: 8 GPUs, model_parallel_size=2"
        MPGroups["Model Parallel Groups:\n[0,1], [2,3], [4,5], [6,7]"]
        DPGroups["Data Parallel Groups:\n[0,2,4,6], [1,3,5,7]"]
    end
```

Sources: [megatron/mpu/initialize.py:53-166]()

### Parallel Linear Layers

The core of model parallelism in GPT-NeoX consists of two specialized linear layer implementations that distribute computation across GPUs:

#### 1. Column Parallel Linear

`ColumnParallelLinear` splits the weight matrix along the output dimension (columns):

```mermaid
graph LR
    input["Input [s, b, h]"] --> copy["copy_to_model_parallel_region()"]
    
    subgraph "GPU 0"
        W0["Weights Part 0\n[h/p, h]"]
        out0["Output Part 0\n[s, b, h/p]"]
    end
    
    subgraph "GPU 1"
        W1["Weights Part 1\n[h/p, h]"]
        out1["Output Part 1\n[s, b, h/p]"]
    end
    
    copy --> |"Same input to all GPUs"| W0
    copy --> |"Same input to all GPUs"| W1
    W0 --> out0
    W1 --> out1
    
    out0 --> |"gather_from_model_parallel_region()"| fullOutput["Full Output [s, b, h]"]
    out1 --> |"gather_from_model_parallel_region()"| fullOutput
```

Sources: [megatron/mpu/layers.py:383-588]()

#### 2. Row Parallel Linear

`RowParallelLinear` splits the weight matrix along the input dimension (rows):

```mermaid
graph LR
    input["Input [s, b, h]"] --> split["scatter_to_model_parallel_region()"]
    
    subgraph "GPU 0"
        in0["Input Part 0\n[s, b, h/p]"]
        W0["Weights Part 0\n[h, h/p]"]
        out0["Output Part 0\n[s, b, h]"]
    end
    
    subgraph "GPU 1"
        in1["Input Part 1\n[s, b, h/p]"]
        W1["Weights Part 1\n[h, h/p]"]
        out1["Output Part 1\n[s, b, h]"]
    end
    
    split --> in0
    split --> in1
    
    in0 --> W0
    in1 --> W1
    
    W0 --> out0
    W1 --> out1
    
    out0 --> |"reduce_from_model_parallel_region()"| fullOutput["Full Output [s, b, h]"]
    out1 --> |"reduce_from_model_parallel_region()"| fullOutput
```

Sources: [megatron/mpu/layers.py:591-794]()

## Parallelized Transformer Components

### Parallel MLP

The MLP block in transformer layers is parallelized using both parallel linear types:

```mermaid
graph TD
    input["Hidden States [s, b, h]"] --> linear1["ColumnParallelLinear\ninput_size=h, output_size=4h"]
    linear1 --> activation["Activation Function\n(GELU, SwiGLU, etc)"]
    activation --> linear2["RowParallelLinear\ninput_size=4h, output_size=h"]
    linear2 --> output["Output [s, b, h]"]
```

Sources: [megatron/model/transformer.py:90-187]()

### Parallel Self-Attention

Self-attention is parallelized by splitting both the query-key-value projection and the output projection:

```mermaid
graph TD
    input["Hidden States [s, b, h]"] --> qkv["ColumnParallelLinear\nQuery-Key-Value Projection"]
    
    qkv --> |"split"| query["Query [s, b, n/p, h_n]"]
    qkv --> |"split"| key["Key [s, b, n/p, h_n]"]
    qkv --> |"split"| value["Value [s, b, n/p, h_n]"]
    
    query --> attention["Attention Computation\n(local on each GPU)"]
    key --> attention
    value --> attention
    
    attention --> output_proj["RowParallelLinear\nOutput Projection"]
    output_proj --> output["Output [s, b, h]"]
    
    classDef note fill:#f9f,stroke:#333,stroke-width:1px;
    class attention note
```

Sources: [megatron/model/transformer.py:322-959]()

## Weight Initialization for Model Parallelism

Model parallel weights need special initialization to maintain correct variance:

```mermaid
flowchart TD
    init["_initialize_affine_weight_gpu/cpu"] --> partition["Partition weights\nacross model parallel ranks"]
    partition --> world["Determine world size\nand rank"]
    world --> slice["Slice master weights\nfor this GPU"]
    
    subgraph "CPU Initialization"
        masterWeight["Create full master weight\non CPU"]
        initMethod["Apply init method\n(e.g., xavier_normal_)"]
        splitWeight["Split weight along\npartition dimension"]
        copyWeight["Copy partition to\ncurrent GPU"]
        
        masterWeight --> initMethod
        initMethod --> splitWeight
        splitWeight --> copyWeight
    end
    
    subgraph "GPU Initialization"
        localWeight["Create partition-sized\nweight directly on GPU"]
        rngTracker["Use CUDA RNG tracker\nto ensure reproducibility"]
        applyInit["Apply init method\nto local weight"]
        
        localWeight --> rngTracker
        rngTracker --> applyInit
    end
```

Sources: [megatron/mpu/layers.py:44-95]()

## Communication Primitives

Model parallelism relies on several communication primitives for tensor exchange:

| Primitive | Purpose | Implementation |
|-----------|---------|----------------|
| `copy_to_model_parallel_region` | Duplicate tensor to all GPUs in group | Broadcast operation |
| `scatter_to_model_parallel_region` | Split tensor across model parallel GPUs | Split + distributed send |
| `gather_from_model_parallel_region` | Collect tensor fragments from all GPUs | All-gather operation |
| `reduce_from_model_parallel_region` | Sum tensor across all GPUs | All-reduce operation |
| `reduce_scatter_to_sequence_parallel_region` | Reduce different sequence partitions | Reduce-scatter operation |
| `gather_from_sequence_parallel_region` | Gather sequence fragments | All-gather operation |

Sources: [megatron/mpu/__init__.py:46-52]()

## Sequence Parallelism

GPT-NeoX implements sequence parallelism as an optimization to reduce communication overhead:

```mermaid
graph TD
    subgraph "Standard Model Parallelism"
        input1["Input [s, b, h]"] --> allGather["All-Gather Input\n(Communication)"]
        allGather --> compute1["Compute on Full Sequence"]
        compute1 --> reduceScatter["Reduce-Scatter Output\n(Communication)"]
    end
    
    subgraph "Sequence Parallelism"
        input2["Input [s, b, h]"] --> split["Split Input by Sequence"]
        split --> localCompute["Compute on Sequence Chunk\n(Less Communication)"]
        localCompute --> gatherOnly["All-Gather only when needed\n(e.g., for attention)"]
    end
```

Sequence parallelism optimizes communication by:
1. Operating on partitions of the sequence length
2. Only synchronizing when necessary (e.g., for attention operations)
3. Using reduce-scatter and all-gather operations strategically

Sources: [megatron/model/utils.py:397-412](), [megatron/mpu/layers.py:569-583]()

## Model Parallel Implementation in Transformer

The complete implementation of model parallelism in a transformer layer:

```mermaid
graph TD
    input["Input [s, b, h]"] --> ln1["LayerNorm (not parallelized)"]
    
    subgraph "Parallel Self-Attention"
        ln1 --> qkvProj["ColumnParallelLinear\nQuery-Key-Value"]
        qkvProj --> attnCompute["Attention Computation"]
        attnCompute --> attnProj["RowParallelLinear\nOutput Projection"]
    end
    
    attnProj --> |"+ input"| residual1["Residual Connection"]
    residual1 --> ln2["LayerNorm (not parallelized)"]
    
    subgraph "Parallel MLP"
        ln2 --> fc1["ColumnParallelLinear\nFC1"]
        fc1 --> actFunc["Activation Function"]
        actFunc --> fc2["RowParallelLinear\nFC2"]
    end
    
    fc2 --> |"+ residual1"| output["Layer Output [s, b, h]"]
```

Sources: [megatron/model/transformer.py:962-1101]()

## Usage and Configuration

Model parallelism in GPT-NeoX is controlled through configuration parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `model_parallel_size` | Number of GPUs for model parallelism | 1 |
| `sequence_parallel` | Enable sequence parallelism optimization | False |
| `use_cpu_initialization` | Initialize weights on CPU then move to GPU | True |
| `params_dtype` | Data type for model parameters | float32/float16/bfloat16 |

Model parallel size must be a factor of the total available GPUs, and all other forms of parallelism (pipeline, data) will use the remaining GPUs.

Sources: [megatron/mpu/initialize.py:53-166](), [megatron/model/utils.py:415-429]()

## Implementation Details

The model parallelism implementation in GPT-NeoX uses the following code structure:

1. **MPU Module**: Core parallel utilities in `megatron/mpu/`
   - `initialize.py`: Process group setup
   - `layers.py`: Parallel linear implementations
   - `mappings.py`: Communication primitives

2. **Model Components**:
   - `ParallelMLP`: MLP block with parallelized linear layers
   - `ParallelSelfAttention`: Attention with parallelized projections
   - `ParallelTransformerLayer`: Combines parallel components

3. **Helper Functions**:
   - `get_model_parallel_world_size()`: Returns number of GPUs in model parallel group
   - `get_model_parallel_rank()`: Returns rank within model parallel group  
   - `get_parallel_linear()`: Returns appropriate parallel implementation based on configuration

Sources: [megatron/mpu/__init__.py:15-60](), [megatron/model/utils.py:415-429]()

---

# Page: Pipeline Parallelism

# Pipeline Parallelism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [megatron/model/__init__.py](megatron/model/__init__.py)
- [megatron/model/gpt2_model.py](megatron/model/gpt2_model.py)
- [megatron/model/transformer.py](megatron/model/transformer.py)
- [megatron/model/utils.py](megatron/model/utils.py)
- [megatron/mpu/__init__.py](megatron/mpu/__init__.py)
- [megatron/mpu/initialize.py](megatron/mpu/initialize.py)
- [megatron/mpu/layers.py](megatron/mpu/layers.py)

</details>



Pipeline parallelism is a distributed training strategy in GPT-NeoX that partitions model layers across multiple GPUs, enabling the training of models that are too large to fit on a single device. This page explains how pipeline parallelism is implemented in GPT-NeoX, its architecture, and how it integrates with other parallelism strategies.

For information about model/tensor parallelism (which splits individual layers across devices), see [Model Parallelism](#5.1). For details on integration with DeepSpeed's optimizations, see [DeepSpeed Integration](#5.3).

## Concept and Benefits

Pipeline parallelism divides a neural network into sequential stages, with each stage assigned to a different GPU. Input data is split into smaller "microbatches" that flow through these stages in a pipelined fashion, allowing multiple GPUs to work simultaneously on different parts of the model.

### Pipeline Parallelism Concept

```mermaid
flowchart TD
    subgraph "Pipeline Parallelism"
        Input["Input Batch"] --> Split["Split into microbatches"]
        Split --> |"Microbatch 1"| GPU1["GPU 1:\nEmbedding + First N Layers"]
        Split --> |"Microbatch 2"| GPU1
        GPU1 --> |"Forward Pass"| GPU2["GPU 2:\nMiddle N Layers"]
        GPU2 --> |"Forward Pass"| GPU3["GPU 3:\nFinal N Layers + Output"]
        GPU3 --> |"Loss Computation"| BP["Backward Pass"]
        BP --> |"Gradient Propagation"| OPT["Parameter Update"]
    end
```

Benefits of pipeline parallelism:
- **Memory Efficiency**: Each GPU only needs to store a portion of the model
- **Balanced Computation**: Workload can be distributed evenly across devices
- **Reduced Communication**: Communication occurs only at stage boundaries
- **Complementary** to other parallelism techniques like tensor and data parallelism

Sources: [megatron/model/gpt2_model.py:96-146](), [megatron/mpu/initialize.py:104-112]()

## Implementation in GPT-NeoX

In GPT-NeoX, pipeline parallelism is implemented through DeepSpeed's `PipelineModule` class, which `GPT2ModelPipe` extends. This infrastructure handles the complex scheduling of microbatches and communication between pipeline stages.

### Pipeline Module Architecture

```mermaid
classDiagram
    class PipelineModule {
        +layers: List
        +loss_fn: Function
        +topology: Topology
        +activation_checkpoint_interval: int
        +partition_method: str
        +forward()
    }
    
    class GPT2ModelPipe {
        +neox_args: NeoXArgs
        +use_cache: bool
        +parallel_output: bool
        +specs: List
        +init_specs()
        +insert_layers(layers, idx)
        +inference_mode()
        +train_mode()
        +clear_cache()
    }
    
    class LayerSpec {
        +build()
    }
    
    class TiedLayerSpec {
        +key: str
        +forward_fn: Function
        +tied_weight_attr: str
        +build()
    }
    
    PipelineModule <|-- GPT2ModelPipe
    GPT2ModelPipe *-- "many" LayerSpec
    GPT2ModelPipe *-- "many" TiedLayerSpec
```

Sources: [megatron/model/gpt2_model.py:96-146](), [megatron/model/gpt2_model.py:184-343]()

## Pipeline Stages and Data Flow

GPT-NeoX divides the model into several pipeline stages typically following this sequence:

1. Embedding layer
2. Transformer layers (distributed across pipeline stages)
3. Final normalization layer
4. Output layer (parallel linear projection)

### Pipeline Stage Construction

```mermaid
flowchart TB
    subgraph "GPT2ModelPipe Construction"
        Init["__init__() creates PipelineModule"] --> Specs["init_specs() defines layers"]
        Specs --> EmbedLayer["Add embedding layer\n(TiedLayerSpec)"]
        EmbedLayer --> TransformOp["Add _pre_transformer_block\n(data format transformation)"]
        TransformOp --> TransformerLayers["Add transformer layers\n(LayerSpec)"]
        TransformerLayers --> PostBlock["Add _post_transformer_block\n(data format transformation)"]
        PostBlock --> NormLayer["Add final normalization\n(LayerSpec)"]
        NormLayer --> OutLayer["Add output layer\n(LayerSpec or TiedLayerSpec)"]
    end
```

The data flow between pipeline stages requires special handling due to format requirements:

1. `_pre_transformer_block`: Transforms data from `[b, s, h]` to `[s, b, h]` format
2. `_post_transformer_block`: Transforms back from `[s, b, h]` to `[b, s, h]` format

Sources: [megatron/model/gpt2_model.py:184-343](), [megatron/model/gpt2_model.py:81-93]()

## Communication Groups

Pipeline parallelism requires dedicated communication groups to coordinate data transfer between stages. These groups are initialized during model parallel initialization:

```mermaid
graph TD
    subgraph "Communication Groups"
        MPInit["initialize_model_parallel()"] --> PPGRP["Create Pipeline Parallel Groups"]
        PPGRP --> PP1["Pipeline Group 1"]
        PPGRP --> PP2["Pipeline Group 2"]
        PPGRP --> PP3["..."]
        MPInit --> DPGRP["Create Data Parallel Groups"]
        MPInit --> MPGRP["Create Model Parallel Groups"]
        MPInit --> IOGRP["Create IO Groups"]
    end
```

Sources: [megatron/mpu/initialize.py:104-126](), [megatron/mpu/initialize.py:246-266]()

## Execution Flow

The following diagram illustrates how data flows through the pipeline during training:

```mermaid
sequenceDiagram
    participant Input as "Input Data"
    participant Stage1 as "Pipeline Stage 1 (GPU 1)"
    participant Stage2 as "Pipeline Stage 2 (GPU 2)"
    participant Stage3 as "Pipeline Stage 3 (GPU 3)"
    participant Output as "Loss Computation"
    
    Note over Input,Output: Forward Pass
    Input->>Stage1: Microbatch 1
    Stage1->>Stage2: M1 results
    Input->>Stage1: Microbatch 2
    Stage2->>Stage3: M1 results
    Stage1->>Stage2: M2 results
    Stage3->>Output: M1 complete
    Stage2->>Stage3: M2 results
    Stage3->>Output: M2 complete
    
    Note over Input,Output: Backward Pass
    Output->>Stage3: M1 gradients
    Stage3->>Stage2: M1 gradients
    Output->>Stage3: M2 gradients
    Stage2->>Stage1: M1 gradients
    Stage3->>Stage2: M2 gradients
    Stage1->>Input: M1 parameter update
    Stage2->>Stage1: M2 gradients
    Stage1->>Input: M2 parameter update
```

This execution pattern, known as a "schedule," allows for multiple microbatches to be processed simultaneously, maximizing GPU utilization.

Sources: [megatron/model/gpt2_model.py:146-182]()

## Modes of Operation

The `GPT2ModelPipe` class provides specialized methods for different operating modes:

### Training Mode vs Inference Mode

```mermaid
flowchart LR
    subgraph "Operating Modes"
        TrainMode["train_mode()"] --> |"Disables KV caching"| TC["use_cache = False"]
        TrainMode --> |"Enables parallel output"| PO["parallel_output = True"]
        InferMode["inference_mode()"] --> |"Optional KV caching"| IC["use_cache = True/False"]
        InferMode --> |"Disables parallel output"| DPO["parallel_output = False"]
    end
```

Sources: [megatron/model/gpt2_model.py:351-373]()

## Implementation Details

### Layer Specifications

The pipeline module is constructed using layer specifications:

- **LayerSpec**: Defines a standard layer in the pipeline
- **TiedLayerSpec**: Defines a layer with weights tied to another layer (used for embedding/output layers)

```python
# Example of layer specifications from init_specs()
self.specs.append(
    TiedLayerSpec(
        "embed",
        EmbeddingPipe,
        self.neox_args,
        self.hidden_size,
        self.neox_args.padded_vocab_size,
        # ... more parameters ...
        tied_weight_attr="word_embeddings_weight",
    )
)

# Example of transformer layer specification
self.specs.append(
    LayerSpec(
        ParallelTransformerLayerPipe,
        neox_args=self.neox_args,
        attention_mask_func=gpt2_attention_mask_func,
        init_method=self.init_method,
        output_layer_init_method=self.output_layer_init_method,
        layer_number=i,
        # ... more parameters ...
    )
)
```

Sources: [megatron/model/gpt2_model.py:184-287]()

### Weight Tying

GPT-NeoX supports weight tying between the embedding and output layers across pipeline stages, which is crucial for parameter efficiency in language models:

```mermaid
graph TD
    subgraph "Weight Tying Across Pipeline Stages"
        EmbedStage["Embedding Stage\n(First Pipeline Stage)"] --> |"Shared Weights"| EmbedWeight["word_embeddings_weight"]
        EmbedWeight --> OutputStage["Output Layer\n(Last Pipeline Stage)"]
    end
```

This is implemented using the `TiedLayerSpec` which allows weights to be shared across pipeline boundaries.

Sources: [megatron/model/gpt2_model.py:191-218](), [megatron/model/gpt2_model.py:318-333]()

## Integration with Other Parallelism Techniques

GPT-NeoX combines pipeline parallelism with other parallelization strategies:

```mermaid
graph TD
    subgraph "3D Parallelism in GPT-NeoX"
        DP["Data Parallelism\n(Multiple data batches)"] --> TP["Tensor Parallelism\n(Split layers across GPUs)"]
        TP --> PP["Pipeline Parallelism\n(Split model into stages)"]
        PP --> Combined["Complete Distributed Training"]
    end
```

This 3D parallelism approach allows GPT-NeoX to efficiently scale to very large models across many GPUs.

Sources: [megatron/mpu/initialize.py:53-159](), [megatron/model/utils.py:90-223]()

## Configuration Parameters

To enable and configure pipeline parallelism in GPT-NeoX, several parameters in the configuration need to be set:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `pipe_parallel_size` | Number of pipeline stages | 1 |
| `pipe_partition_method` | Method for assigning layers to pipeline stages ("parameters", "uniform") | "parameters" |
| `checkpoint_num_layers` | Number of layers between activation checkpoints | 1 |
| `checkpoint_activations` | Whether to use activation checkpointing | False |

Sources: [megatron/model/gpt2_model.py:133-138]()

## Practical Considerations

When using pipeline parallelism in GPT-NeoX, consider these practical tips:

1. **Balance Pipeline Stages**: The efficiency of pipeline parallelism depends on balanced computation across stages
2. **Combine with Tensor Parallelism**: For large models, combining pipeline and tensor parallelism is often optimal
3. **Optimize Microbatch Size**: Smaller microbatches increase pipeline parallelism but may reduce computational efficiency
4. **Communication Costs**: Place consecutive pipeline stages on GPUs with fast interconnects when possible

## Conversion to Sequential Model

For certain use cases (like inference), GPT-NeoX provides a method to convert the pipelined model to a sequential model:

```mermaid
flowchart LR
    PP["PipelineModule"] --> |"to_sequential()"| Seq["SequentialWrapper"]
    Seq --> |"Preserves model structure"| Layers["nn.Sequential-like behavior"]
    Seq --> |"Maintains activation checkpointing"| Checkpoints["Activation Checkpoints"]
```

Sources: [megatron/model/gpt2_model.py:381-413](), [megatron/model/utils.py:90-223]()

## Conclusion

Pipeline parallelism is a crucial technique in GPT-NeoX for enabling the training of large language models that wouldn't fit on a single GPU. By dividing the model across multiple devices and processing data in a pipelined fashion, it achieves good computational efficiency while reducing memory requirements per device.

When combined with other parallelism strategies, it forms a comprehensive approach to distributed training that can scale to models with billions or even trillions of parameters.

---

# Page: DeepSpeed Integration

# DeepSpeed Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/rwkv/170M.yml](configs/rwkv/170M.yml)
- [megatron/model/rwkv/__init__.py](megatron/model/rwkv/__init__.py)
- [megatron/model/rwkv/v6/__init__.py](megatron/model/rwkv/v6/__init__.py)
- [megatron/model/rwkv/v6/cuda/wkv6_cuda.cu](megatron/model/rwkv/v6/cuda/wkv6_cuda.cu)
- [megatron/model/rwkv/v6/cuda/wkv6_op.cpp](megatron/model/rwkv/v6/cuda/wkv6_op.cpp)
- [megatron/neox_arguments/deepspeed_args.py](megatron/neox_arguments/deepspeed_args.py)

</details>



## Purpose and Scope

This document explains how GPT-NeoX integrates with DeepSpeed, Microsoft's deep learning optimization library, to enable efficient training of large language models. It covers the configuration system, available optimization techniques, and how DeepSpeed interacts with other components of GPT-NeoX. For information about model parallelism strategies, see [Model Parallelism](#5.1) and [Pipeline Parallelism](#5.2).

## Overview

DeepSpeed provides optimization techniques that reduce memory usage, increase training efficiency, and enable training of larger models than would otherwise be possible on given hardware. GPT-NeoX leverages DeepSpeed through a comprehensive configuration system that exposes DeepSpeed's capabilities while maintaining integration with the rest of the GPT-NeoX framework.

### Integration Architecture

```mermaid
flowchart TD
    subgraph "GPT-NeoX Configuration"
        NeoXArgs["NeoXArgs"] --> DSConfig["NeoXArgsDeepspeedConfig"]
        NeoXArgs --> DSRunner["NeoXArgsDeepspeedRunner"]
    end
    
    subgraph "Training Initialization"
        pretrain["pretrain() function"] --> init_megatron["initialize_megatron()"]
        init_megatron --> init_ds["DeepSpeed Initialization"]
    end
    
    DSConfig --> ds_json["DeepSpeed JSON Config"]
    DSRunner --> launch_cmd["DeepSpeed Launch Command"]
    
    ds_json --> init_ds
    launch_cmd --> DeepSpeedLauncher["DeepSpeed Launcher (pdsh/slurm/etc)"]
    
    DeepSpeedLauncher --> DistributedTraining["Distributed Training Process"]
    init_ds --> DeepSpeedEngine["DeepSpeed Engine"]
    
    DeepSpeedEngine --> Optimizations["Optimizations:
    - ZeRO
    - Mixed Precision
    - Activation Checkpointing
    - Gradient Accumulation"]
    
    DeepSpeedEngine --> DistributedTraining
```

Sources: [megatron/neox_arguments/deepspeed_args.py:28-282](). The diagram shows how DeepSpeed is integrated into GPT-NeoX through configuration classes and how it connects to the training process.

## Configuration System

GPT-NeoX uses two main classes to configure DeepSpeed:

1. **NeoXArgsDeepspeedConfig**: Contains parameters that configure DeepSpeed behavior (optimization strategies, precision, etc.)
2. **NeoXArgsDeepspeedRunner**: Contains parameters for launching distributed training (hostfile, parallelism options, etc.)

### DeepSpeed Configuration Parameters

The `NeoXArgsDeepspeedConfig` class defines all parameters that become part of the DeepSpeed JSON configuration. Key parameter categories include:

| Category | Description | Key Parameters |
|----------|-------------|----------------|
| Basic Parameters | Core configuration | `deepspeed`, `train_batch_size`, `train_micro_batch_size_per_gpu`, `gradient_accumulation_steps` |
| Optimizer Settings | Optimizer configuration | `optimizer`, `scheduler`, `gradient_clipping` |
| Precision Settings | Mixed precision training | `fp16`, `bf16`, `amp` |
| ZeRO Optimization | Memory optimization levels | `zero_optimization` |
| Activation Checkpointing | Memory savings | `activation_checkpointing` |
| Logging and Monitoring | Training metrics | `tensorboard`, `wandb`, `csv_monitor`, `steps_per_print` |

Sources: [megatron/neox_arguments/deepspeed_args.py:28-282]()

### DeepSpeed Runner Parameters

The `NeoXArgsDeepspeedRunner` class defines parameters used when launching distributed training:

| Parameter | Description |
|-----------|-------------|
| `hostfile` | File containing worker hostnames and GPU slots |
| `include/exclude` | Specify hardware resources to use/not use |
| `num_nodes` | Total number of worker nodes |
| `num_gpus` | Max number of GPUs per node |
| `master_port` | Port used by PyTorch distributed |
| `launcher` | Backend launcher (pdsh, openmpi, mvapich, slurm) |

Sources: [megatron/neox_arguments/deepspeed_args.py:284-364]()

## Key DeepSpeed Features in GPT-NeoX

### ZeRO Optimization

ZeRO (Zero Redundancy Optimizer) reduces memory usage by partitioning optimizer states, gradients, and model parameters across GPUs.

```mermaid
flowchart TD
    subgraph "ZeRO Stages"
        ZeRO0["Stage 0: 
        Optimizer State Partitioning"]
        ZeRO1["Stage 1: 
        + Gradient Partitioning"]
        ZeRO2["Stage 2: 
        + Parameter Partitioning"]
        ZeRO3["Stage 3: 
        + Offloading to CPU/NVMe"]
    end
    
    ZeRO0 --> ZeRO1
    ZeRO1 --> ZeRO2
    ZeRO2 --> ZeRO3
    
    subgraph "Memory Savings"
        ZeRO1 -.-> memory1["~4x less memory than Adam"]
        ZeRO2 -.-> memory2["~8x less memory than Adam"]
        ZeRO3 -.-> memory3["Limited by CPU/NVMe capacity"]
    end
```

To configure ZeRO in GPT-NeoX:

```python
"zero_optimization": {
    "stage": 1,  # ZeRO optimization stage (0, 1, 2, 3)
    "allgather_partitions": True,  # Gather parameters for the forward pass
    "allgather_bucket_size": 500000000,  # Communication buffer size
    "overlap_comm": True,  # Overlap communication with computation
    "reduce_scatter": True,  # Use reduce/scatter for gradient averaging
    "contiguous_gradients": True  # Reduce memory fragmentation
}
```

Sources: [megatron/neox_arguments/deepspeed_args.py:124-129](), [configs/rwkv/170M.yml:51-59]()

### Mixed Precision Training

GPT-NeoX supports both FP16 and BF16 training through DeepSpeed:

```mermaid
flowchart TD
    subgraph "Mixed Precision Options"
        FP16["FP16 Training"]
        BF16["BF16 Training"]
        AMP["Automatic Mixed Precision"]
    end
    
    FP16 --> loss_scaling["Dynamic Loss Scaling"]
    BF16 --> numerical_stability["Better Numerical Stability"]
    AMP --> auto_casting["Automatic FP32 to FP16 Casting"]
    
    loss_scaling --> memory_benefits["Memory Benefits:
    - 2x smaller model states
    - 2x smaller gradients
    - Faster computation"]
```

Configuration example for BF16 training:

```python
"bf16": {
    "bf16": true,  # Enable BF16 training
    "enabled": true,  # Enable BF16 operations
    "loss_scale": 0,  # 0 = dynamic loss scaling
    "initial_scale_power": 12,  # Initial scale = 2^12
    "hysteresis": 2,  # Delay scale reduction after scaler increase
    "min_loss_scale": 1  # Minimum loss scale
}
```

Sources: [megatron/neox_arguments/deepspeed_args.py:94-115](), [configs/rwkv/170M.yml:78-86]()

### Activation Checkpointing

Activation checkpointing reduces memory usage by recomputing activations during the backward pass instead of storing them during the forward pass.

```python
"activation_checkpointing": {
    "partition_activations": true,  # Distribute activations across GPUs
    "cpu_checkpointing": false,  # Store checkpoints on CPU
    "contiguous_memory_optimization": false,  # Contiguous memory optimization
    "number_checkpoints": 1,  # Number of checkpoints to create
    "synchronize_checkpoint_boundary": false,  # Synchronize at checkpoint boundaries
    "profile": false  # Profile activation checkpointing
}
```

Sources: [megatron/neox_arguments/deepspeed_args.py:182-187](), [configs/rwkv/170M.yml:66-69]()

## Integration Flow

The following diagram illustrates how configuration flows from GPT-NeoX arguments to DeepSpeed:

```mermaid
sequenceDiagram
    participant User
    participant YAML as YAML Config File
    participant NeoXArgs as NeoXArgs
    participant DS as DeepSpeed Config
    participant Train as Training Process
    participant Engine as DeepSpeed Engine
    
    User->>YAML: Write configuration
    YAML->>NeoXArgs: Load configuration
    NeoXArgs->>DS: Generate DeepSpeed config
    Note over DS: Converts NeoXArgs to<br/>DeepSpeed JSON format
    
    NeoXArgs->>Train: Configure training
    Train->>Engine: Initialize DeepSpeed
    Engine->>Train: Return optimized model/optimizer
    
    Engine->>Engine: Apply optimizations<br/>(ZeRO, mixed precision, etc.)
```

Sources: [megatron/neox_arguments/deepspeed_args.py:28-282]()

## Common DeepSpeed Configurations

### Small Model Configuration

For models that fit on a single GPU but benefit from data parallelism:

```python
"zero_optimization": {
    "stage": 0,  # Optimizer state partitioning only
},
"fp16": {
    "enabled": true
},
"gradient_accumulation_steps": 4
```

### Medium Model Configuration

For models that require memory optimization:

```python
"zero_optimization": {
    "stage": 1,  # Optimizer state and gradient partitioning
    "allgather_partitions": true,
    "reduce_scatter": true,
    "overlap_comm": true
},
"fp16": {
    "enabled": true
},
"activation_checkpointing": {
    "partition_activations": true
}
```

### Large Model Configuration

For very large models requiring aggressive optimization:

```python
"zero_optimization": {
    "stage": 3,  # Full ZeRO with offloading
    "offload_optimizer": {
        "device": "cpu"
    },
    "offload_param": {
        "device": "cpu"
    }
},
"bf16": {
    "enabled": true
},
"activation_checkpointing": {
    "partition_activations": true,
    "cpu_checkpointing": true
}
```

Sources: [megatron/neox_arguments/deepspeed_args.py:124-129](), [configs/rwkv/170M.yml:51-59](), [configs/rwkv/170M.yml:78-86]()

## Putting It All Together

```mermaid
flowchart LR
    subgraph "Configuration Process"
        YAML["YAML Config File"] --> CLI["Command Line Args"]
        CLI --> NeoXArgs["NeoXArgs"]
        NeoXArgs --> |extracts deepspeed config| DSConfig["DeepSpeed Config JSON"]
        NeoXArgs --> |extracts runner args| DSLaunch["DeepSpeed Launch Command"]
    end
    
    subgraph "Distributed Execution"
        DSLaunch --> ProcessGroup["Process Group Creation"]
        ProcessGroup --> DataParallel["Data Parallel Groups"]
        ProcessGroup --> ModelParallel["Model Parallel Groups"]
        ProcessGroup --> PipeParallel["Pipeline Parallel Groups"]
    end
    
    subgraph "Model Training"
        DSConfig --> DSEngine["DeepSpeed Engine"]
        DSEngine --> ForwardPass["Forward Pass"]
        ForwardPass --> BackwardPass["Backward Pass"]
        BackwardPass --> OptimStep["Optimizer Step"]
        DSEngine --> Checkpointing["Model Checkpointing"]
    end
    
    DataParallel --> DSEngine
    ModelParallel --> DSEngine
    PipeParallel --> DSEngine
```

Sources: [megatron/neox_arguments/deepspeed_args.py:28-282](), [megatron/neox_arguments/deepspeed_args.py:284-364]()

## Conclusion

DeepSpeed integration in GPT-NeoX provides a powerful set of optimization techniques that enable efficient training of large language models. By configuring DeepSpeed appropriately, users can train models that would otherwise be impossible to fit on their hardware, with minimal changes to the model code itself. The configuration system in GPT-NeoX makes these optimizations accessible through YAML configuration files, allowing users to experiment with different settings without modifying code.

---

# Page: Data Processing

# Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/README.md](configs/README.md)
- [megatron/checkpointing.py](megatron/checkpointing.py)
- [megatron/data/blendable_dataset.py](megatron/data/blendable_dataset.py)
- [megatron/data/data_utils.py](megatron/data/data_utils.py)
- [megatron/data/gpt2_dataset.py](megatron/data/gpt2_dataset.py)
- [megatron/data/indexed_dataset.py](megatron/data/indexed_dataset.py)
- [megatron/data/samplers.py](megatron/data/samplers.py)
- [megatron/model/word_embeddings.py](megatron/model/word_embeddings.py)
- [prepare_data.py](prepare_data.py)
- [tools/datasets/preprocess_data_with_chat_template.py](tools/datasets/preprocess_data_with_chat_template.py)

</details>



This page documents the data processing pipeline in GPT-NeoX, covering how text data is prepared, processed, and loaded for training large language models. It describes the journey from raw text files to efficiently batched training samples that feed into the model training loop.

For information about the training system itself, see [Training System](#4), and for information about tokenization specifically, see [Tokenization](#6.3).

## Overview of the Data Processing Pipeline

GPT-NeoX implements a sophisticated data processing pipeline that efficiently handles large text corpora. The pipeline consists of several stages, from raw text processing to creating memory-mapped indexed datasets and finally loading batched data during training.

```mermaid
flowchart TD
    subgraph "Raw Data Processing"
        RawText["Raw Text Files"] --> Tokenizer["Tokenization"]
        Tokenizer --> BinaryConversion["Binary Conversion"]
    end

    subgraph "Indexed Dataset Creation"
        BinaryConversion --> IndexedDataset["IndexedDataset/MMapIndexedDataset"]
        IndexedDataset --> |"stores"| DocumentIndex["Document Index"]
        IndexedDataset --> |"stores"| Sizes["Token Sizes"]
        IndexedDataset --> |"stores"| BinaryData["Binary Token Data"]
    end

    subgraph "Dataset Construction"
        IndexedDataset --> GPT2Dataset["GPT2Dataset"]
        MultipleDatasets["Multiple Datasets"] --> BlendableDataset["BlendableDataset"]
        GPT2Dataset --> |"can be combined in"| BlendableDataset
    end

    subgraph "Data Loading"
        BlendableDataset --> DataLoader["torch.utils.data.DataLoader"]
        GPT2Dataset --> DataLoader
        DataLoader --> |"uses"| DistributedBatchSampler["DistributedBatchSampler"]
        DistributedBatchSampler --> |"feeds"| TrainingLoop["Training Loop"]
    end
```

Sources: [megatron/data/indexed_dataset.py:1-596](), [megatron/data/gpt2_dataset.py:1-482](), [megatron/data/data_utils.py:1-816](), [megatron/data/blendable_dataset.py:1-82]()

## Data Preparation

Before training, raw text data must be converted into an optimized format for efficient loading. GPT-NeoX provides utilities to prepare datasets from various sources.

### Dataset Preparation Process

```mermaid
flowchart LR
    subgraph "Preprocessing Tools"
        prepareData["prepare_data.py"]
        preprocessScript["tools/datasets/preprocess_data_with_chat_template.py"]
    end

    subgraph "Preprocessing Steps"
        rawText["Raw Text"] --> Tokenization["Tokenize Text"]
        Tokenization --> BinaryConversion["Convert to Binary"]
        BinaryConversion --> IndexCreation["Create Index Files"]
    end

    prepareData --> |"calls"| Tokenization
    preprocessScript --> |"specialized for chat data"| Tokenization
    
    IndexCreation --> |"produces"| BinaryFile[".bin file\n(token data)"]
    IndexCreation --> |"produces"| IndexFile[".idx file\n(metadata)"]
```

Sources: [prepare_data.py:1-77](), [tools/datasets/preprocess_data_with_chat_template.py:1-416]()

The data preparation process converts raw text into memory-mapped indexed binary files that can be efficiently loaded during training. GPT-NeoX supports several data implementations:

- **mmap**: Memory-mapped implementation (most efficient for large datasets)
- **lazy**: Loads data lazily 
- **cached**: Caches data in memory

### Data Format Configuration

In the configuration file, you can specify the data format and paths:

```yaml
# Data settings
"data_impl": "mmap",           # Data implementation (mmap, lazy, cached)
"split": "949,50,1",           # Data split ratio (train/valid/test)
"data_path": "data/my_dataset" # Path to preprocessed dataset
```

Alternatively, for more complex setups with multiple datasets:

```yaml
"train_data_paths": ["data/dataset1", "data/dataset2"],
"valid_data_paths": ["data/valid1", "data/valid2"],
"test_data_paths": ["data/test1", "data/test2"]
```

Sources: [configs/README.md:194-199](), [configs/README.md:240-263]()

## Indexed Dataset System

GPT-NeoX uses an indexed dataset system based on memory-mapped files for efficient data access.

### Indexed Dataset Structure

```mermaid
classDiagram
    class IndexedDataset {
        +path
        +data_file
        +dim_offsets
        +data_offsets
        +sizes
        +doc_idx
        +read_index()
        +get_item(idx)
    }
    
    class MMapIndexedDataset {
        +_bin_buffer_mmap
        +_index
        +get_item(idx)
        +get(idx, offset, length)
    }
    
    class MMapIndexedDataset.Index {
        +_dtype
        +_sizes
        +_pointers
        +_doc_idx
        +get_item(i)
    }
    
    IndexedDataset <|-- MMapIndexedDataset
    MMapIndexedDataset *-- MMapIndexedDataset.Index
```

Sources: [megatron/data/indexed_dataset.py:131-170](), [megatron/data/indexed_dataset.py:340-558]()

The indexed dataset system consists of two main files:
- **.bin file**: Contains the actual token data in a binary format
- **.idx file**: Contains metadata including document indices, sizes, and offsets

This implementation allows for efficient random access to arbitrary slices of the dataset without loading the entire dataset into memory.

### Dataset Builders

To create indexed datasets, GPT-NeoX provides dataset builder classes:

```mermaid
classDiagram
    class IndexedDatasetBuilder {
        +out_file
        +dtype
        +data_offsets
        +dim_offsets
        +sizes
        +doc_idx
        +add_item(np_array)
        +end_document()
        +finalize(index_file)
    }
    
    class MMapIndexedDatasetBuilder {
        +_data_file
        +_dtype
        +_sizes
        +_doc_idx
        +add_item(np_array)
        +end_document()
        +finalize(index_file)
    }
    
    IndexedDatasetBuilder ..> IndexedDataset : builds
    MMapIndexedDatasetBuilder ..> MMapIndexedDataset : builds
```

Sources: [megatron/data/indexed_dataset.py:268-332](), [megatron/data/indexed_dataset.py:560-595]()

## GPT2Dataset

The `GPT2Dataset` class is the core dataset implementation used in GPT-NeoX. It handles the loading and processing of indexed datasets for training language models.

### GPT2Dataset Structure and Operation

```mermaid
flowchart TD
    subgraph "GPT2Dataset Components"
        IndexedData["Indexed Dataset (.bin/.idx)"] --> GPT2Dataset["GPT2Dataset"]
        DocumentIndices["Document Indices"] --> GPT2Dataset
        GPT2Dataset --> |"builds"| DocIdx["doc_idx\n(document indices)"]
        GPT2Dataset --> |"builds"| SampleIdx["sample_idx\n(sample indices/offsets)"]
        GPT2Dataset --> |"builds"| ShuffleIdx["shuffle_idx\n(randomized indices)"]
    end

    subgraph "Sample Retrieval"
        SampleRequest["__getitem__(idx)"] --> GetShuffleIdx["Get shuffled index"]
        GetShuffleIdx --> GetSampleIndices["Get sample indices"]
        GetSampleIndices --> FetchTokens["Fetch tokens from dataset"]
        FetchTokens --> CreateBatch["Create batch dictionary"]
    end
    
    GPT2Dataset --> SampleRequest
```

Sources: [megatron/data/gpt2_dataset.py:29-199]()

The `GPT2Dataset` class provides different packing implementations:
- **packed**: Default implementation that packs tokens together efficiently
- **pack_until_overflow**: Packs documents until a sequence length overflow occurs
- **unpacked**: One sample per document, useful for certain fine-tuning tasks

Each implementation has different strategies for creating samples from documents, optimizing for different training scenarios.

### Sample and Document Indexing

GPT2Dataset builds three important index arrays:

1. **doc_idx**: Maps from an index to the actual document ID
2. **sample_idx**: Contains start document index and offset for each training sample
3. **shuffle_idx**: Provides a randomized mapping for traversing samples

```python
# Simplified representation of index structure
doc_idx = [3, 7, 0, 2, 5, ...]  # Shuffled document indices
sample_idx = [                  # Each row contains [doc_index, offset]
    [0, 0],                     # First sample starts at doc 0, offset 0
    [1, 512],                   # Second sample starts at doc 1, offset 512
    # ...
]
shuffle_idx = [5, 2, 0, 3, ...]  # Randomized order to access samples
```

Sources: [megatron/data/gpt2_dataset.py:200-393]()

## Blendable Dataset

The `BlendableDataset` allows multiple datasets to be combined with specified weights.

### Blending Multiple Datasets

```mermaid
flowchart LR
    Dataset1["Dataset 1"] --> |"weight: 0.6"| BlendableDataset
    Dataset2["Dataset 2"] --> |"weight: 0.3"| BlendableDataset
    Dataset3["Dataset 3"] --> |"weight: 0.1"| BlendableDataset
    
    subgraph "BlendableDataset Internals"
        BlendableDataset --> DatasetIndex["dataset_index\n(which dataset to use)"]
        BlendableDataset --> SampleIndex["dataset_sample_index\n(which sample in dataset)"]
    end
    
    BlendableDataset --> |"__getitem__(idx)"| GetSample["Get sample from\nappropriate dataset"]
```

Sources: [megatron/data/blendable_dataset.py:29-82]()

The blending process works by:
1. Normalizing the weights across all datasets
2. Building indices that map from a global index to the specific dataset and sample index
3. During retrieval, using these mappings to fetch the appropriate sample from the right dataset

This enables training on a mixture of datasets with control over their relative importance in the training process.

## Batch Sampling and Data Loading

GPT-NeoX implements a custom distributed batch sampler to efficiently distribute data across multiple GPUs.

### Distributed Batch Sampling

```mermaid
flowchart TD
    subgraph "Data Loader Components"
        Dataset["GPT2Dataset/BlendableDataset"] --> Sampler["torch.utils.data.SequentialSampler"]
        Sampler --> BatchSampler["DistributedBatchSampler"]
        BatchSampler --> DataLoader["torch.utils.data.DataLoader"]
    end
    
    subgraph "Batch Distribution"
        DataLoader --> |"GPU 0"| Batch1["Batch 1"]
        DataLoader --> |"GPU 1"| Batch2["Batch 2"]
        DataLoader --> |"GPU N"| BatchN["Batch N"]
    end
```

Sources: [megatron/data/samplers.py:88-169](), [megatron/data/data_utils.py:31-53]()

The `DistributedBatchSampler` handles:
- Creating batches from the underlying dataset
- Distributing these batches across GPUs in a data-parallel setup
- Supporting different distribution strategies (interleaved or contiguous chunks)

### Data Loader Pipeline

```mermaid
flowchart TD
    subgraph "build_train_valid_test_data_loaders"
        Config["NeoX Args"] --> |"configure"| BuildDatasets["Build datasets"]
        BuildDatasets --> TrainDataset["Train Dataset"]
        BuildDatasets --> ValidDataset["Validation Dataset"]
        BuildDatasets --> TestDataset["Test Dataset"]
        
        TrainDataset --> |"create"| TrainLoader["Train DataLoader"]
        ValidDataset --> |"create"| ValidLoader["Validation DataLoader"]
        TestDataset --> |"create"| TestLoader["Test DataLoader"]
    end
    
    subgraph "Data Iteration"
        DataLoaders["Data Loaders"] --> |"shift_and_wrap_data_loaders()"| Iterators["Data Iterators"]
        Iterators --> TrainingLoop["Training Loop"]
    end
```

Sources: [megatron/data/data_utils.py:516-737](), [megatron/data/data_utils.py:740-801]()

The data loading pipeline in GPT-NeoX:
1. Builds train, validation, and test datasets based on configuration
2. Creates appropriate data loaders with distributed batch samplers
3. Shifts the starting point based on the current iteration (for resuming training)
4. Wraps the data loaders in iterators for efficient looping

## Advanced Data Processing Features

### Weighted Dataset Sampling

GPT-NeoX supports weighted sampling for datasets with unequal importance:

```python
# Sample weighting by number of documents
weights = weights_by_num_docs(doc_counts, alpha=0.3)
```

The `alpha` parameter controls how much to boost the probability of training on low-resource datasets. A lower alpha gives more weight to smaller datasets.

Sources: [megatron/data/data_utils.py:446-480]()

### Support for Special Training Methods

GPT-NeoX supports several specialized data formats for different training methods:

1. **Regular Language Modeling**: Standard autoregressive training
2. **Masked Language Modeling**: Training with masked tokens (labels dataset)
3. **Reward Modeling**: Training with reward signals (reward dataset)
4. **Pairwise Training (DPO)**: Training with positive and negative examples

```mermaid
flowchart LR
    subgraph "Dataset Types"
        Standard["Standard Dataset\n(text tokens)"]
        Labeled["Labeled Dataset\n(text + labels)"]
        Reward["Reward Dataset\n(text + rewards)"]
        Pairwise["Pairwise Dataset\n(positive + negative samples)"]
    end
    
    subgraph "Training Methods"
        Standard --> LM["Language Modeling"]
        Labeled --> SFT["Supervised Fine-Tuning"]
        Reward --> RM["Reward Modeling"]
        Pairwise --> DPO["Direct Preference Optimization"]
    end
```

Sources: [megatron/data/data_utils.py:56-174](), [tools/datasets/preprocess_data_with_chat_template.py:18-51]()

## Configuration Parameters

Key configuration parameters for data processing in GPT-NeoX:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `data_impl` | Data implementation type | `"mmap"` |
| `data_path` | Path to dataset | `"data/my_dataset"` |
| `train_data_paths` | List of training dataset paths | `["data/dataset1", "data/dataset2"]` |
| `train_data_weights` | Weights for training datasets | `[0.6, 0.4]` |
| `split` | Train/valid/test split ratio | `"949,50,1"` |
| `seq_length` | Sequence length for training | `2048` |
| `pack_impl` | Packing implementation | `"packed"` |
| `allow_chopped` | Allow chopping sequences | `true` |
| `weight_by_num_documents` | Weight datasets by document counts | `false` |
| `batch_size` | Global batch size | `512` |
| `train_micro_batch_size_per_gpu` | Batch size per GPU | `4` |

Sources: [configs/README.md:194-228](), [megatron/data/data_utils.py:516-737]()

## References to Other Components

The data processing system interfaces with several other components of GPT-NeoX:

1. **Tokenization**: Converts text to tokens for the indexed dataset
2. **Training Loop**: Consumes data from the data loaders
3. **Checkpointing**: Saves and loads training state, including dataset position
4. **Configuration System**: Provides parameters for data processing

For more details on these components, refer to their respective documentation pages.

Sources: [checkpointing.py:1-484]()

---

# Page: Dataset Preparation

# Dataset Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [megatron/data/indexed_dataset.py](megatron/data/indexed_dataset.py)
- [prepare_data.py](prepare_data.py)
- [tools/datasets/dataset_token_count.py](tools/datasets/dataset_token_count.py)

</details>



This document explains how to prepare datasets for use with GPT-NeoX. Proper dataset preparation is a crucial step before training language models, as it affects both training efficiency and model performance. For information about loading datasets during training, see [Data Loading](#6.2).

## Overview of Dataset Preparation

GPT-NeoX uses a binary indexed dataset format for efficient data loading during training. The dataset preparation process consists of three main steps:

1. Acquiring text data
2. Tokenizing the text
3. Converting tokenized data to the indexed format

```mermaid
flowchart LR
    subgraph "Dataset Preparation Process"
        A["Raw Text"] --> B["Tokenization"]
        B --> C["Indexed Dataset"]
        C --> D["Training Ready Data"]
    end
    
    subgraph "File Format"
        E[".bin File\n(Tokenized Data)"]
        F[".idx File\n(Index Information)"]
    end
    
    C --> E
    C --> F
```

Sources: [prepare_data.py](), [megatron/data/indexed_dataset.py]()

## Using the prepare_data.py Script

The simplest way to prepare a dataset is using the `prepare_data.py` script, which automates the entire preparation process. This script downloads specified datasets (if needed), tokenizes them, and converts them to the indexed format.

```mermaid
flowchart TD
    A["prepare_data.py"] --> B["Download Dataset"]
    B --> C["Tokenize Text"]
    C --> D["Convert to Indexed Format"]
    
    subgraph "Command Options"
        E["dataset (Name of dataset)"]
        F["tokenizer (Type of tokenizer)"]
        G["data-dir (Output directory)"]
        H["vocab-file (Tokenizer vocab)"]
        I["merge-file (Tokenizer merges)"]
    end
    
    A --- E
    A --- F
    A --- G
    A --- H
    A --- I
```

### Basic Usage Example:

```
python prepare_data.py enwik8 --tokenizer GPT2BPETokenizer
```

### Command Options:

| Option | Flag | Description | Default |
|--------|------|-------------|---------|
| Dataset | (positional) | Dataset to download and prepare | enwik8 |
| Tokenizer | `-t`, `--tokenizer` | Type of tokenizer to use | GPT2BPETokenizer |
| Data Directory | `-d`, `--data-dir` | Directory to download/store data | ./data |
| Vocab File | `-v`, `--vocab-file` | Tokenizer vocabulary file path | None |
| Merge File | `-m`, `--merge-file` | Tokenizer merge file path | None |
| Force Redownload | `-f`, `--force-redownload` | Force redownload even if files exist | False |

Sources: [prepare_data.py:28-65]()

## Supported Tokenizers

GPT-NeoX supports multiple tokenization options to accommodate different use cases:

| Tokenizer | Description |
|-----------|-------------|
| HFGPT2Tokenizer | HuggingFace's GPT-2 tokenizer |
| HFTokenizer | Generic HuggingFace tokenizer |
| GPT2BPETokenizer | GPT-2 BPE tokenizer implementation |
| CharLevelTokenizer | Character-level tokenization |
| TiktokenTokenizer | OpenAI's tiktoken tokenizer |
| SPMTokenizer | SentencePiece tokenizer |

The tokenizer choice significantly impacts model quality and performance. For most language modeling tasks, subword tokenizers like GPT2BPETokenizer are recommended as they provide a good balance between vocabulary size and semantic meaning.

Sources: [prepare_data.py:18-25]()

## Built-in Datasets

GPT-NeoX includes several built-in datasets accessible through the `prepare_data.py` script:

```mermaid
graph TD
    subgraph "DATA_DOWNLOADERS"
        A["enwik8"] --> B["8M Wikipedia English Dataset"]
        C["owt2"] --> D["OpenWebText2 Dataset"]
        E["pile"] --> F["The Pile Dataset"]
        G["custom_dataset"] --> H["User Provided Dataset"]
    end
```

Each dataset in `DATA_DOWNLOADERS` has an associated downloader function that handles downloading, extracting, and initial preprocessing. The available datasets can be listed by examining the `DATASET_CHOICES` variable in the `prepare_data.py` script.

Sources: [prepare_data.py:26]()

## Indexed Dataset Format

GPT-NeoX uses a binary indexed dataset format derived from Facebook's Fairseq implementation. This format consists of two files:

1. `.bin` file: Contains the actual tokenized data
2. `.idx` file: Contains indexing information for efficient random access

```mermaid
flowchart TD
    A["Indexed Dataset"] --> B[".bin File"]
    A --> C[".idx File"]
    
    subgraph ".idx File Structure"
        D["Header & Magic Number"]
        E["Element Size & Data Type"]
        F["Size & Dimension Information"]
        G["Document Index"]
    end
    
    subgraph ".bin File Structure"
        H["Token IDs in Binary Format"]
    end
    
    C --> D
    C --> E
    C --> F
    C --> G
    
    B --> H
```

The indexed format provides several advantages:
- Efficient random access to any part of the dataset
- Memory-mapped file access (with the "mmap" implementation)
- Document-level indexing for document-boundary-aware sampling

Sources: [megatron/data/indexed_dataset.py:10-214]()

## Dataset Builder Classes

The indexed dataset format is created using one of two builder classes:

1. **IndexedDatasetBuilder**: Standard implementation that creates indexed datasets
2. **MMapIndexedDatasetBuilder**: Creates memory-mapped implementations for more efficient access

The builders handle adding data items, maintaining document structure, and finalizing the dataset to create the `.bin` and `.idx` files.

```mermaid
classDiagram
    class IndexedDatasetBuilder {
        +__init__(out_file, dtype)
        +add_item(np_array)
        +end_document()
        +merge_file_(another_file)
        +finalize(index_file)
    }
    
    class MMapIndexedDatasetBuilder {
        +__init__(out_file, dtype)
        +add_item(np_array)
        +end_document()
        +merge_file_(another_file)
        +finalize(index_file)
    }
```

When preparing large datasets, the memory-mapped implementation (`MMapIndexedDatasetBuilder`) is recommended for better performance and lower memory usage during training.

Sources: [megatron/data/indexed_dataset.py:268-331](), [megatron/data/indexed_dataset.py:560-596]()

## Checking Dataset Statistics

After preparing a dataset, it's important to verify its size and token count for training parameter calculations. GPT-NeoX provides a utility script, `dataset_token_count.py`, for this purpose:

```
python tools/datasets/dataset_token_count.py /path/to/your/dataset
```

This script counts the total number of tokens in the dataset, which is necessary for calculating important training parameters such as:
- Batch size
- Training iterations
- Learning rate schedule

Sources: [tools/datasets/dataset_token_count.py]()

## Preparing Custom Datasets

To prepare a custom dataset not included in the built-in options:

1. Create a text file with your dataset (one document per line, or with document separators)
2. Use `prepare_data.py` with your custom file path:
   ```
   python prepare_data.py custom_dataset --tokenizer GPT2BPETokenizer --data-dir /path/to/data
   ```

For more complex dataset preparation, you may need to create a custom dataset processor that:
1. Preprocesses your text data
2. Applies appropriate tokenization
3. Creates the indexed dataset using one of the builder classes

### Dataset Output Structure

When dataset preparation is complete, expect the following files in your specified data directory:

```
/data_dir/
├── dataset_name_text_document.bin
├── dataset_name_text_document.idx
└── tokenizer/
    ├── vocab.json       (for BPE tokenizers)
    └── merges.txt       (for BPE tokenizers)
```

These files are automatically recognized by GPT-NeoX's data loading system during model training.

Sources: [megatron/data/indexed_dataset.py](), [.gitignore:135-137]()

## Memory-Mapped vs. Cached Implementation

GPT-NeoX supports two implementations of the indexed dataset format:

| Implementation | Class | Benefits | Use Case |
|----------------|-------|----------|----------|
| Memory-Mapped | `MMapIndexedDataset` | Lower memory usage, faster loading | Large datasets, production |
| Cached | `IndexedCachedDataset` | Potentially faster for repeated access | Small datasets, development |

The memory-mapped implementation is generally recommended for large-scale training as it provides more efficient memory usage and better performance with large datasets.

```mermaid
flowchart LR
    A["make_dataset()"] --> B{"Implementation Type?"}
    B -->|"mmap"| C["MMapIndexedDataset"]
    B -->|"cached"| D["IndexedCachedDataset"]
    
    C --> E["Memory-mapped File Access"]
    D --> F["In-memory Cache"]
```

Sources: [megatron/data/indexed_dataset.py:340-558](), [megatron/data/indexed_dataset.py:216-266]()

## Common Issues and Best Practices

When preparing datasets for GPT-NeoX, consider these best practices:

1. **Folder Structure**: Keep related datasets in a single parent directory for easier management

2. **Tokenizer Consistency**: Use the same tokenizer for all training, validation, and testing datasets

3. **Dataset Size**: Ensure your dataset is sufficiently large for your model size; typically at least 10-20x the number of parameters

4. **Checking Outputs**: Always verify that your dataset was processed correctly:
   ```
   python tools/datasets/dataset_token_count.py /path/to/your/dataset
   ```

5. **Common Issues**:
   - Missing tokenizer vocabulary files
   - Insufficient disk space for large datasets
   - Memory errors during processing of very large files (solution: process in chunks)

Sources: [megatron/data/indexed_dataset.py](), [tools/datasets/dataset_token_count.py]()

---

# Page: Data Loading

# Data Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/README.md](configs/README.md)
- [megatron/checkpointing.py](megatron/checkpointing.py)
- [megatron/data/blendable_dataset.py](megatron/data/blendable_dataset.py)
- [megatron/data/data_utils.py](megatron/data/data_utils.py)
- [megatron/data/gpt2_dataset.py](megatron/data/gpt2_dataset.py)
- [megatron/data/indexed_dataset.py](megatron/data/indexed_dataset.py)
- [megatron/data/samplers.py](megatron/data/samplers.py)
- [megatron/model/word_embeddings.py](megatron/model/word_embeddings.py)
- [prepare_data.py](prepare_data.py)
- [tools/datasets/preprocess_data_with_chat_template.py](tools/datasets/preprocess_data_with_chat_template.py)

</details>



The Data Loading system in GPT-NeoX is responsible for efficiently loading, processing, and feeding data to the model during training and evaluation. This system handles tokenized text data, creates batches, manages dataset combinations, and distributes data across multiple GPUs for parallel training.

For information about dataset preparation before loading, see [Dataset Preparation](#6.1). For information about tokenization process, see [Tokenization](#6.3).

## Data Loading Architecture

The data loading system transforms tokenized text data into batches suitable for model training through several interconnected components:

```mermaid
flowchart TD
    IndexedDataset["Indexed Dataset"] --> |"stores data"| GPT2Dataset["GPT2Dataset"]
    IndexedDataset --> |"stores data"| BlendableDataset["BlendableDataset"]
    GPT2Dataset --> |"sources from"| DataLoader["Data Loader"]
    BlendableDataset --> |"sources from"| DataLoader
    DistributedBatchSampler["DistributedBatchSampler"] --> |"controls batching"| DataLoader
    DataLoader --> |"feeds data to"| TrainingLoop["Training Loop"]
```

Sources:
- [megatron/data/data_utils.py:31-53]()
- [megatron/data/gpt2_dataset.py:29-40]()
- [megatron/data/blendable_dataset.py:29-33]()

## Indexed Dataset Format

The foundation of the data loading system is the indexed dataset format, which consists of two files:

1. A binary file (`.bin`) containing the token data
2. An index file (`.idx`) containing metadata like offsets, sizes, and document boundaries

This format enables random access to samples without loading the entire dataset into memory - critical for training on large datasets.

```mermaid
graph TD
    subgraph "Indexed Dataset Structure"
        BinFile["Data File (.bin)"] --> |"contains"| TokenData["Token IDs"]
        IdxFile["Index File (.idx)"] --> |"contains"| Metadata["Magic Header & Version"]
        IdxFile --> |"contains"| DimOffsets["Dimension Offsets"]
        IdxFile --> |"contains"| DataOffsets["Data Offsets"]
        IdxFile --> |"contains"| Sizes["Token Sequence Sizes"]
        IdxFile --> |"contains"| DocIdx["Document Boundaries"]
    end
    
    subgraph "Dataset Implementations"
        IndexedDataset["IndexedDataset"] --> |"loads"| OnDemand["Load Data On-Demand"]
        IndexedCachedDataset["IndexedCachedDataset"] --> |"uses"| Cache["Prefetch & Cache"]
        MMapIndexedDataset["MMapIndexedDataset"] --> |"uses"| MemoryMap["Memory-Mapped Access"]
    end
    
    BinFile --> |"accessed by"| IndexedDataset
    IdxFile --> |"accessed by"| IndexedDataset
    BinFile --> |"accessed by"| MMapIndexedDataset
    IdxFile --> |"accessed by"| MMapIndexedDataset
```

Sources:
- [megatron/data/indexed_dataset.py:130-214]()
- [megatron/data/indexed_dataset.py:268-332]()
- [megatron/data/indexed_dataset.py:340-558]()

GPT-NeoX provides multiple implementations of indexed datasets:

1. **IndexedDataset**: Loads data from disk as needed
2. **IndexedCachedDataset**: Caches data in memory for faster access
3. **MMapIndexedDataset**: Uses memory mapping for efficient access to large datasets

The implementation is selected via the `data_impl` configuration parameter, with "mmap" being the most commonly used option.

## GPT2Dataset

The `GPT2Dataset` class is the primary dataset implementation for GPT models. It processes data stored in indexed datasets and manages three key index arrays:

```mermaid
graph TD
    subgraph "GPT2Dataset Indices"
        DocIdx["doc_idx"] --> |"maps to"| Documents["Documents in IndexedDataset"]
        SampleIdx["sample_idx"] --> |"defines"| Boundaries["Sample Boundaries"]
        ShuffleIdx["shuffle_idx"] --> |"randomizes"| Access["Access Order"]
    end
    
    subgraph "Initialization Process"
        BuildIndex["_build_index_mappings()"] --> DocIdx
        BuildIndex --> SampleIdx
        BuildIndex --> ShuffleIdx
        
        BuildDocIdx["_build_doc_idx()"] --> DocIdx
        BuildSampleIdx["_build_sample_idx()"] --> SampleIdx
        BuildShuffleIdx["_build_shuffle_idx()"] --> ShuffleIdx
    end
    
    subgraph "Sample Retrieval"
        ShuffleIdx --> |"used in"| GetItem["__getitem__()"]
        SampleIdx --> |"used in"| GetItem
        Documents --> |"source for"| GetItem
        GetItem --> |"returns"| Sample["Text, Labels, Rewards"]
    end
```

Sources:
- [megatron/data/gpt2_dataset.py:29-198]()
- [megatron/data/gpt2_dataset.py:201-393]()

The `GPT2Dataset` initializes with several important parameters:

- **name**: Dataset identifier
- **data_prefix**: Path prefix for dataset files
- **documents**: Array of document indices to use
- **indexed_dataset**: The underlying indexed dataset object 
- **num_samples**: Number of samples to generate
- **seq_length**: Maximum sequence length
- **seed**: Random seed for shuffling
- **pack_impl**: Packing implementation ("packed", "pack_until_overflow", or "unpacked")

When initialized, it builds index mappings that define how to access and sample data from the underlying indexed dataset.

## Blendable Dataset

The `BlendableDataset` allows combining multiple datasets with different weights, useful for training on mixed data sources:

```mermaid
graph TD
    subgraph "BlendableDataset Structure"
        Dataset1["Dataset 1"] --> |"combined in"| BlendableDataset["BlendableDataset"]
        Dataset2["Dataset 2"] --> |"combined in"| BlendableDataset
        DatasetN["Dataset N"] --> |"combined in"| BlendableDataset
        
        Weights["Dataset Weights"] --> |"normalized to"| NormalizedWeights["Normalized Weights"]
        
        NormalizedWeights --> |"used to build"| DatasetIndex["dataset_index Array"]
        NormalizedWeights --> |"used to build"| SampleIndex["dataset_sample_index Array"]
        
        DatasetIndex --> |"determines dataset"| GetItem["__getitem__()"]
        SampleIndex --> |"determines sample"| GetItem
    end
```

Sources:
- [megatron/data/blendable_dataset.py:29-82]()
- [megatron/data/data_utils.py:289-442]()

During initialization, `BlendableDataset`:
1. Normalizes weights across all datasets
2. Builds indices mapping sample indices to specific datasets and samples within those datasets
3. Uses these indices in `__getitem__` to retrieve samples from the appropriate dataset

The blending of datasets can be configured with:
- **weights**: Explicitly specified weights for each dataset
- **weight_by_num_documents**: Option to weight datasets by their document count
- **weighted_sampler_alpha**: Parameter to control upsampling from underrepresented datasets

## Distributed Batch Sampling

The `DistributedBatchSampler` is crucial for efficient distributed training, handling the distribution of batches across GPUs:

```mermaid
graph TD
    subgraph "DistributedBatchSampler Operation"
        Sampler["Sequential/Random Sampler"] --> |"produces"| Indices["Sample Indices"]
        Indices --> |"grouped into"| Batches["Batches"]
        
        Batches --> |"distributed via"| DistributionMode["Distribution Mode"]
        
        DistributionMode --> |"interleave=true"| InterleavedDist["Interleaved Distribution"]
        DistributionMode --> |"interleave=false"| SequentialDist["Sequential Distribution"]
        
        InterleavedDist --> |"example"| IntExample["For batch [0,1,2,3,4,5,6,7] and 2 GPUs:
        GPU0: [0,2,4,6]
        GPU1: [1,3,5,7]"]
        
        SequentialDist --> |"example"| SeqExample["For batch [0,1,2,3,4,5,6,7] and 2 GPUs:
        GPU0: [0,1,2,3]
        GPU1: [4,5,6,7]"]
    end
```

Sources:
- [megatron/data/samplers.py:88-169]()
- [megatron/data/data_utils.py:42-53]()

The `DistributedBatchSampler` is configured with:
- **sampler**: Base sampler (e.g., `torch.utils.data.SequentialSampler`)
- **batch_size**: Global batch size
- **drop_last**: Whether to drop the last incomplete batch
- **rank**: Current process rank
- **world_size**: Total number of processes
- **interleave**: Distribution mode (interleaved or sequential)

This sampler ensures each GPU receives the appropriate portion of each batch, enabling efficient parallel training.

## Data Loading Process

The complete data loading process involves several steps, from configuration to feeding data to the model:

```mermaid
sequenceDiagram
    participant Config as Configuration System
    participant Builder as Dataset Builder
    participant Dataset as Dataset Objects
    participant Loader as Data Loaders
    participant Training as Training Loop
    
    Config->>Builder: Provide configuration parameters
    Note over Builder: build_train_valid_test_data_loaders()
    
    Builder->>Dataset: Build datasets (train/valid/test)
    Note over Dataset: GPT2Dataset or BlendableDataset
    
    Dataset->>Loader: Create data loaders with samplers
    Note over Loader: make_data_loader() with DistributedBatchSampler
    
    Loader->>Training: Provide data iterators
    Note over Training: shift_and_wrap_data_loaders()
    
    loop Training Iteration
        Training->>Loader: Request batch
        Loader->>Dataset: Get samples based on indices
        Dataset->>Loader: Return processed samples
        Loader->>Training: Deliver batch
        Training->>Training: Process batch, compute loss
    end
```

Sources:
- [megatron/data/data_utils.py:516-737]()
- [megatron/data/data_utils.py:740-801]()

The process is orchestrated by two main functions:

1. **build_train_valid_test_data_loaders()**: Builds datasets and data loaders for training, validation, and testing
2. **shift_and_wrap_data_loaders()**: Prepares data loaders for use in training, including setting the starting iteration and creating iterators

## Configuration Options

The data loading system is highly configurable through the YAML configuration file:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| data_impl | Data implementation format | "mmap" |
| dataset_impl | Dataset implementation type | "gpt2" |
| data_path | Path to the main dataset | "data/my_dataset" |
| split | Train/valid/test split ratio | "949,50,1" |
| train_micro_batch_size_per_gpu | Batch size per GPU | 4 |
| gradient_accumulation_steps | Steps to accumulate gradients | 1 |
| train_data_paths | List of training data paths | ["/path/to/dataset1", "/path/to/dataset2"] |
| valid_data_paths | List of validation data paths | ["/path/to/val_dataset"] |
| train_data_weights | Weights for blending training datasets | [0.7, 0.3] |
| weight_by_num_documents | Whether to weight by document count | true |
| pack_impl | Packing implementation | "packed" |
| allow_chopped | Allow sequence-length-chopped sequences in data | true |

Sources:
- [configs/README.md:194-203]()
- [configs/README.md:219-265]()

## Special Dataset Types

GPT-NeoX supports specialized dataset formats for different training objectives:

### Standard Training
Uses a single text document dataset:
```
data_path: "data/enwik8/enwik8_text_document"
```

### Knowledge Tracing with Outcomes (KTO)
Requires additional label and reward data:
```yaml
train_data_path: "data/enwik8/enwik8_text_document"
train_label_data_path: "data/enwik8/enwik8_text_label_document"
train_reward_data_path: "data/enwik8/enwik8_text_reward_document"
```

### Direct Preference Optimization (DPO)
Uses positive and negative document pairs:
```yaml
dataset_impl: "pairwise"
train_impl: "dpo"
pos_train_data_path: "data/enwik8/enwik8_text_pos_document"
neg_train_data_path: "data/enwik8/enwik8_text_neg_document"
```

Sources:
- [configs/README.md:239-254]()
- [configs/README.md:266-290]()
- [megatron/data/data_utils.py:289-442]()

## Data Flow from Loading to Training

To fully understand how data flows through the system from loading to model training:

```mermaid
flowchart TD
    subgraph "Data Storage"
        IndexedDataset["Indexed Dataset (.bin/.idx)"] --> |"accessed by"| GPT2Dataset["GPT2Dataset"]
    end
    
    subgraph "Data Preparation"
        GPT2Dataset --> |"provides samples to"| DataLoader["DataLoader"]
        DistributedBatchSampler["DistributedBatchSampler"] --> |"controls batching in"| DataLoader
    end
    
    subgraph "Training Flow"
        DataLoader --> |"yields"| DataIterator["Data Iterator"]
        DataIterator --> |"provides batches to"| Forward["Forward Pass"]
        Forward --> |"computes"| Loss["Loss"]
        Loss --> |"triggers"| Backward["Backward Pass"]
        Backward --> |"updates"| Model["Model Weights"]
        Model --> |"used in next"| Forward
    end
```

Sources:
- [megatron/data/data_utils.py:31-53]()
- [megatron/data/gpt2_dataset.py:92-198]()
- [megatron/checkpointing.py:66-110]()

In summary, the Data Loading system in GPT-NeoX efficiently prepares and delivers tokenized data to the model during training through a carefully designed pipeline of indexed datasets, specialized dataset classes, custom samplers, and distributed data loaders.

---

# Page: Tokenization

# Tokenization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/README.md](configs/README.md)
- [megatron/__init__.py](megatron/__init__.py)
- [megatron/checkpointing.py](megatron/checkpointing.py)
- [megatron/data/blendable_dataset.py](megatron/data/blendable_dataset.py)
- [megatron/data/data_utils.py](megatron/data/data_utils.py)
- [megatron/data/gpt2_dataset.py](megatron/data/gpt2_dataset.py)
- [megatron/data/samplers.py](megatron/data/samplers.py)
- [megatron/model/word_embeddings.py](megatron/model/word_embeddings.py)
- [megatron/tokenizer/tokenizer.py](megatron/tokenizer/tokenizer.py)
- [tools/datasets/preprocess_data_with_chat_template.py](tools/datasets/preprocess_data_with_chat_template.py)

</details>



This page provides a comprehensive guide to the tokenization system in GPT-NeoX. Tokenization is the process of converting raw text into numerical token IDs that can be processed by neural language models. This document covers the available tokenizer implementations, how to configure them, and how they integrate with the rest of the GPT-NeoX system. For information about how tokenized data is loaded during training, see [Data Loading](#6.2).

## Tokenizer Architecture

GPT-NeoX supports multiple tokenizer implementations through an extensible architecture based on an abstract base class. This allows for flexibility in choosing different tokenization methods depending on the specific requirements of your project.

```mermaid
classDiagram
    class AbstractTokenizer {
        +name: str
        +vocab_size(): int
        +vocab(): dict
        +inv_vocab(): dict
        +tokenize(text): List[int]
        +detokenize(token_ids): str
        +eod(): int
    }
    AbstractTokenizer <|-- _GPT2BPETokenizer
    AbstractTokenizer <|-- SentencePieceTokenizer
    AbstractTokenizer <|-- HFTokenizer
    AbstractTokenizer <|-- HFGPT2Tokenizer
    AbstractTokenizer <|-- CharLevelTokenizer
    AbstractTokenizer <|-- TiktokenTokenizer
    
    class _GPT2BPETokenizer {
        +tokenizer: GPT2Tokenizer
        +eod_id: int
    }
    
    class SentencePieceTokenizer {
        +tokenizer: SentencePieceProcessor
        +eod_id: int
    }
    
    class HFTokenizer {
        +tokenizer: Tokenizer
        +eod_id: int
        +pad_id: int
    }
    
    class HFGPT2Tokenizer {
        +tokenizer: GPT2TokenizerFast
        +eod_id: int
        +pad_id: int
    }
    
    class CharLevelTokenizer {
        +eod_id: int
        +pad_id: int
    }
    
    class TiktokenTokenizer {
        +tokenizer: TiktokenEncoder
        +eod_id: int
    }
```

**Diagram: Tokenizer Class Hierarchy in GPT-NeoX**

Sources: [megatron/tokenizer/tokenizer.py:89-404]()

## Available Tokenizers

GPT-NeoX includes the following tokenizer implementations:

| Tokenizer Type | Description | Required Files | Special Features |
|----------------|-------------|----------------|------------------|
| `GPT2BPETokenizer` | Original GPT-2 BPE tokenizer | vocab_file, merge_file | Standard BPE tokenization |
| `SPMTokenizer` | SentencePiece tokenizer | vocab_file (model file) | Supports various subword segmentation algorithms |
| `HFTokenizer` | HuggingFace's Tokenizer library | vocab_file | Fast implementation with various backends |
| `HFGPT2Tokenizer` | HF's GPT2 tokenizer implementation | None (can use pretrained) | Available in standard or fast versions |
| `CharLevelTokenizer` | Simple character-level tokenizer | None | Maps characters directly to byte values |
| `TiktokenTokenizer` | OpenAI's tiktoken | vocab_file (encoding name) | Used in OpenAI models like GPT-3.5/4 |

Sources: [megatron/tokenizer/tokenizer.py:30-68](), [megatron/tokenizer/tokenizer.py:153-404]()

## Tokenization Process Flow

The tokenization process in GPT-NeoX follows a clear flow from raw text to model inputs:

```mermaid
flowchart LR
    subgraph "Data Preprocessing"
        RawText["Raw Text"] --> Tokenizer["Tokenizer"]
        Tokenizer --> TokenIDs["Token IDs"]
        TokenIDs --> BinaryStorage["Binary Indexed Dataset"]
    end
    
    subgraph "Training Pipeline"
        BinaryStorage --> DataLoading["Data Loading"]
        DataLoading --> GPT2Dataset["GPT2Dataset"]
        GPT2Dataset --> BatchSampler["Batch Sampler"]
        BatchSampler --> ModelInput["Model Input"]
    end
    
    subgraph "Model Processing"
        ModelInput --> Embedding["Word Embeddings"]
        Embedding --> TransformerModel["Transformer Model"]
    end
```

**Diagram: Tokenization Process Flow in GPT-NeoX**

Sources: [megatron/tokenizer/tokenizer.py:30-68](), [megatron/data/gpt2_dataset.py:29-192](), [megatron/data/data_utils.py:31-53]()

## Initializing and Configuring a Tokenizer

Tokenizers are built using the `build_tokenizer` function, which takes a `NeoXArgs` object containing the tokenizer configuration. The configuration specifies the tokenizer type and any necessary files.

```mermaid
flowchart TD
    YAMLConfig["YAML Config File"] -->|Loads| NeoXArgs["NeoXArgs"]
    NeoXArgs -->|Passed to| BuildTokenizer["build_tokenizer()"]
    
    subgraph BuildTokenizer
        CheckType["Check tokenizer_type"] -->|Select implementation| CreateTokenizer["Create tokenizer instance"]
        CreateTokenizer --> PadVocabSize["Pad vocabulary size"]
    end
    
    BuildTokenizer -->|Returns| TokenizerInstance["Tokenizer Instance"]
    TokenizerInstance -->|Used by| Model["Model"]
    TokenizerInstance -->|Used by| DataPreprocessing["Data Preprocessing"]
```

**Diagram: Tokenizer Initialization and Configuration**

Sources: [megatron/tokenizer/tokenizer.py:30-86]()

### Example Configuration

Here's how you would configure different tokenizers in the YAML configuration file:

```yaml
# For GPT2 BPE tokenizer
"tokenizer_type": "GPT2BPETokenizer",
"vocab_file": "data/gpt2-vocab.json",
"merge_file": "data/gpt2-merges.txt",

# For SentencePiece tokenizer
# "tokenizer_type": "SPMTokenizer",
# "vocab_file": "data/spm.model",

# For HuggingFace GPT2 tokenizer
# "tokenizer_type": "HFGPT2Tokenizer",
# "vocab_file": "gpt2",  # Can use pretrained models directly

# For character-level tokenizer
# "tokenizer_type": "CharLevelTokenizer",
# "vocab_size": 512,
```

Sources: [configs/README.md:219-238]()

## Vocabulary Size Padding

An important aspect of tokenization in GPT-NeoX is the padding of vocabulary size to ensure it's divisible by the model parallel size. This is handled by the `_vocab_size_with_padding` function:

```mermaid
flowchart LR
    OrigVocabSize["Original Vocabulary Size"] --> PaddingFunction["_vocab_size_with_padding()"]
    ModelParallelSize["Model Parallel Size"] --> PaddingFunction
    MakeVocabSizeDivisibleBy["make_vocab_size_divisible_by"] --> PaddingFunction
    PaddingFunction --> PaddedVocabSize["Padded Vocabulary Size"]
    PaddedVocabSize --> EmbeddingLayer["Embedding Layer"]
    PaddedVocabSize --> OutputLayer["Output Layer"]
```

**Diagram: Vocabulary Size Padding Process**

Sources: [megatron/tokenizer/tokenizer.py:72-86]()

## Chat Template Processing

GPT-NeoX includes functionality for processing datasets with chat templates, which is particularly useful for instruction tuning and fine-tuning on conversational data:

```mermaid
flowchart TD
    subgraph "Chat Template Processing"
        RawData["JSON Chat Data"] --> ParseConversation["Parse Conversation"]
        ParseConversation --> BuildChat["build_chat()"]
        ChatTemplate["Chat Template"] --> BuildChat
        BuildChat --> TokenizedChat["Tokenized Chat"]
        BuildChat --> LossMask["Loss Mask"]
        TokenizedChat --> BinaryFormat["Binary Format"]
        LossMask --> BinaryFormat
    end
    
    BinaryFormat --> TrainingData["Training Data"]
    TrainingData --> GPT2Dataset["GPT2Dataset"]
```

**Diagram: Chat Template Processing Pipeline**

Sources: [tools/datasets/preprocess_data_with_chat_template.py:78-134](), [tools/datasets/preprocess_data_with_chat_template.py:288-413]()

## Integration with Embedding Layer

The tokenized data ultimately gets passed to the embedding layer, which converts token IDs to vector representations:

```mermaid
flowchart LR
    TokenIDs["Token IDs"] --> EmbeddingLayer["Embedding Layer"]
    VocabFile["Vocabulary File"] --> VocabParallelEmbedding["VocabParallelEmbedding"]
    
    subgraph "Embedding Layer"
        VocabParallelEmbedding --> WordEmbeddings["Word Embeddings"]
        PositionIDs["Position IDs"] --> PositionalEmbeddings["Positional Embeddings"]
        WordEmbeddings --> CombinedEmbeddings["Combined Embeddings"]
        PositionalEmbeddings --> CombinedEmbeddings
    end
    
    EmbeddingLayer --> TransformerLayers["Transformer Layers"]
```

**Diagram: Token ID to Embedding Integration**

Sources: [megatron/model/word_embeddings.py:24-167]()

## Special Token Handling

Tokenizers in GPT-NeoX handle several special tokens, most notably the end-of-document (EOD) token. These special tokens serve important functions during training and inference:

| Special Token | Purpose | Implementation |
|---------------|---------|----------------|
| EOD (End-of-Document) | Marks the end of a document | Available as the `eod` property in all tokenizers |
| PAD | Used for padding sequences | Available in some tokenizers (HFTokenizer, HFGPT2Tokenizer, CharLevelTokenizer) |

Sources: [megatron/tokenizer/tokenizer.py:122-150](), [megatron/tokenizer/tokenizer.py:183-185](), [megatron/tokenizer/tokenizer.py:235-236]()

## Dataset Integration

The tokenized data is integrated with the GPT-NeoX dataset implementation, primarily through the `GPT2Dataset` class:

```mermaid
flowchart LR
    subgraph "Dataset System"
        IndexedDataset["Indexed Dataset"] --> GPT2Dataset["GPT2Dataset"]
        Documents["Document Indices"] --> GPT2Dataset
        GPT2Dataset --> DocIdx["Document Index"]
        GPT2Dataset --> SampleIdx["Sample Index"]
        GPT2Dataset --> ShuffleIdx["Shuffle Index"]
        
        DocIdx --> GetItem["__getitem__()"]
        SampleIdx --> GetItem
        ShuffleIdx --> GetItem
        
        GetItem --> TokenizedSample["Tokenized Sample"]
    end
    
    TokenizedSample --> DataLoader["DataLoader"]
    DataLoader --> TrainingLoop["Training Loop"]
```

**Diagram: Tokenized Dataset Integration**

Sources: [megatron/data/gpt2_dataset.py:29-198](), [megatron/data/data_utils.py:31-53](), [megatron/data/data_utils.py:516-737]()

## Conclusion

Tokenization in GPT-NeoX is flexible and supports multiple tokenization methods. The system is designed to efficiently process text into token IDs, pad vocabulary sizes for model parallelism, and integrate smoothly with the data loading and model training pipeline. By selecting the appropriate tokenizer and configuring it correctly, you can optimize the performance of GPT-NeoX for your specific use case.

---

# Page: Text Generation

# Text Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [megatron/initialize.py](megatron/initialize.py)
- [megatron/text_generation_utils.py](megatron/text_generation_utils.py)

</details>



This document provides an in-depth explanation of the text generation capabilities in GPT-NeoX. It covers the architecture, APIs, and internal mechanisms for generating text with trained language models. For information on sampling strategies specifically, see [Sampling Strategies](#7.1).

## Overview

GPT-NeoX provides multiple APIs for text generation, allowing users to generate completions from context prompts using trained models. The text generation system supports various sampling strategies and configuration options to control the generation process.

```mermaid
flowchart TD
    subgraph "Text Generation System"
        direction TB
        UserInput["User Input\n(Text Prompt)"] --> Tokenizer["Tokenizer\n(Context Tokens)"]
        Tokenizer --> ModelInference["Model Inference\n(stream_tokens)"]
        ModelInference --> Sampling["Token Sampling\n(filter_logits)"]
        Sampling --> TokenSelection["Token Selection"]
        TokenSelection --> |"Append to\ncontext"| ModelInference
        TokenSelection --> |"Terminal condition\nreached"| OutputText["Output Text"]
    end
```

Sources: [megatron/text_generation_utils.py:18-19](), [megatron/text_generation_utils.py:198-404]()

## Generation APIs

GPT-NeoX provides several APIs for text generation, each serving different use cases:

| Function Name | Purpose | Input Source | Output Destination |
|---------------|---------|--------------|-------------------|
| `generate_samples_from_prompt` | Generate completions from text prompts | Text string or list of strings | Returns dictionary of results |
| `generate_samples_input_from_file` | Generate completions from prompts in a file | Input file | Output JSONL file |
| `generate_samples_unconditional` | Generate text without a prompt | None (unconditional) | Returns dictionary or writes to file |
| `generate_samples_interactive` | Interactive text generation interface | Command line input | Command line output |

Sources: [megatron/text_generation_utils.py:407-556](), [megatron/text_generation_utils.py:559-644](), [megatron/text_generation_utils.py:647-710](), [megatron/text_generation_utils.py:713-822]()

## Generation Parameters

The text generation system supports various parameters to control the generation process:

```mermaid
classDiagram
    class "GenerationParameters" {
        temperature: float
        top_k: int
        top_p: float
        maximum_tokens: int
        recompute: bool
        eos_token_id: int
        stop_tokens: List[List[int]]
    }
    note for "GenerationParameters" "temperature(0.0): greedy decoding\ntop_k(0)/top_p(0.0): no filtering\nrecompute: whether to use KV cache"
```

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `temperature` | float | 0.0 | Controls randomness. Higher = more random. 0 = greedy. |
| `top_k` | int | 0 | Limits sampling to top k tokens. 0 = no limit. |
| `top_p` | float | 0.0 | Nucleus sampling threshold. 0 = no filtering. |
| `maximum_tokens` | int | Model dependent | Maximum tokens to generate. |
| `recompute` | bool | False | Whether to recompute all tokens or use KV cache. |
| `eos_token_id` | int | tokenizer.eod | Token that signals end of text. |
| `stop_tokens` | List | None | Additional tokens that stop generation. |

Sources: [megatron/text_generation_utils.py:88-124](), [megatron/text_generation_utils.py:407-435]()

## Generation Process

The core text generation process in GPT-NeoX is implemented in the `stream_tokens` function, which iteratively produces text completions token by token.

```mermaid
flowchart TD
    Start["Start"] --> Preprocess["Preprocess Input\n(pad_batch, get_batch)"]
    Preprocess --> Loop["Start Token Generation Loop"]
    
    Loop --> ModelInference["Model Inference\n(forward_model)"]
    ModelInference --> TokenSelection["Sample Next Token\n(filter_logits)"]
    TokenSelection --> UpdateContext["Update Context Tokens"]
    UpdateContext --> CheckTermination{"Check for\nTermination"}
    
    CheckTermination -->|"Continue"| Loop
    CheckTermination -->|"Done"| Yield["Yield Results"]
    
    subgraph "Termination Conditions"
        MaxTokens["Maximum tokens reached"]
        EOSToken["EOS token generated"]
        StopTokens["Stop tokens encountered"]
    end
    
    CheckTermination -.-> MaxTokens
    CheckTermination -.-> EOSToken
    CheckTermination -.-> StopTokens
```

The generation process works as follows:

1. **Context Preparation**: The input prompt is tokenized and padded to create the initial context.
2. **Iterative Generation**: For each step:
   - The model processes the current context to produce logits for the next token
   - The logits are filtered according to sampling parameters
   - A token is selected and appended to the context
   - Termination conditions are checked
3. **Result Yield**: The generated text is returned once generation is complete

Sources: [megatron/text_generation_utils.py:198-404]()

## Token Sampling Implementation

When generating text, three main sampling strategies are supported, implemented in the `filter_logits` function:

```mermaid
flowchart TD
    Logits["Model Output Logits"] --> IsGreedy{"Greedy?\n(temp=0, top_k=0, top_p=0)"}
    
    IsGreedy -->|"Yes"| ArgMax["Select Highest Probability Token\n(torch.argmax)"]
    
    IsGreedy -->|"No"| ApplyTemp{"Apply Temperature?\n(temp > 0)"}
    ApplyTemp -->|"Yes"| DivideTemp["Divide Logits by Temperature"]
    ApplyTemp -->|"No"| CheckTopK["Check top_k"]
    DivideTemp --> CheckTopK
    
    CheckTopK -->|"top_k > 0"| ApplyTopK["Filter to Top-k Tokens"]
    CheckTopK -->|"top_k = 0"| CheckTopP["Check top_p"]
    ApplyTopK --> CheckTopP
    
    CheckTopP -->|"top_p > 0"| ApplyTopP["Apply Nucleus (Top-p) Sampling"]
    CheckTopP -->|"top_p = 0"| Normalize["Normalize Probabilities\n(softmax)"]
    ApplyTopP --> Normalize
    
    Normalize --> Sample["Random Sampling\n(multinomial)"]
    
    ArgMax --> ReturnToken["Return Selected Token"]
    Sample --> ReturnToken
```

Sources: [megatron/text_generation_utils.py:88-124](), [megatron/text_generation_utils.py:336-350]()

### Top-K Sampling

In top-K sampling, only the K most likely next tokens are considered, and the probability mass is redistributed among just those K tokens:

```python
if top_k > 0:
    # Remove all tokens with probability less than the last token of top-k
    indices_to_remove = logits < torch.topk(logits, top_k)[0][..., -1, None]
    logits[indices_to_remove] = filter_value  # -inf
```

Sources: [megatron/text_generation_utils.py:103-107]()

### Top-P (Nucleus) Sampling

In top-P sampling, the smallest set of tokens whose cumulative probability exceeds probability P is selected:

```python
if top_p > 0.0:
    # Convert to 1D
    sorted_logits, sorted_indices = torch.sort(logits, descending=True, dim=-1)
    cumulative_probs = torch.cumsum(F.softmax(sorted_logits, dim=-1), dim=-1)

    # Remove tokens with cumulative probability above threshold
    sorted_indices_to_remove = cumulative_probs > top_p
    # Shift indices to keep first token above threshold
    sorted_indices_to_remove[..., 1:] = sorted_indices_to_remove[..., :-1].clone()
    sorted_indices_to_remove[..., 0] = 0
```

Sources: [megatron/text_generation_utils.py:109-122]()

## System Architecture

The following diagram shows how the text generation system integrates with the rest of GPT-NeoX:

```mermaid
flowchart TD
    subgraph "GPT-NeoX System"
        direction TB
        ModelTraining["Model Training"]
        ConfigSystem["NeoXArgs\nConfiguration System"]
        ModelArch["GPT-NeoX\nModel Architecture"]
        Tokenizer["Tokenizer\n(TokenizerClass)"]
        
        ConfigSystem --> |"configures"| TextGeneration
        ModelArch --> |"provides inference"| TextGeneration
        Tokenizer --> |"tokenizes/detokenizes"| TextGeneration
    end
    
    subgraph "TextGeneration"
        direction TB
        GenerationAPIs["Generation APIs\n- generate_samples_from_prompt\n- generate_samples_input_from_file\n- generate_samples_interactive\n- generate_samples_unconditional"]
        StreamTokens["stream_tokens\n(Core Generation Loop)"]
        Sampling["Sampling Methods\n(filter_logits)"]
        
        GenerationAPIs --> StreamTokens
        StreamTokens --> Sampling
        Sampling --> StreamTokens
    end
    
    User --> |"prompts"| GenerationAPIs
    GenerationAPIs --> |"completions"| User
```

Sources: [megatron/text_generation_utils.py:18-1001]()

## Usage Examples

Here are examples of how to use the different text generation APIs:

### Generate from Prompt

```python
# Generate text from a prompt
generated_text = generate_samples_from_prompt(
    neox_args=args,
    model=model,
    text="Once upon a time",
    maximum_tokens=100,
    temperature=0.7,
    top_k=50,
    top_p=0.9
)
```

### Interactive Generation

```python
# Start interactive generation session
generate_samples_interactive(
    neox_args=args,
    model=model,
    maximum_tokens=100,
    temperature=0.7
)
```

### File-Based Generation

```python
# Generate completions for prompts in a file
generate_samples_input_from_file(
    neox_args=args,
    model=model,
    input_file="prompts.txt",
    output_file="completions.jsonl",
    maximum_tokens=100
)
```

Sources: [megatron/text_generation_utils.py:407-556](), [megatron/text_generation_utils.py:559-644](), [megatron/text_generation_utils.py:713-822]()

## Initialization and Integration

The text generation system works with the broader initialization framework of GPT-NeoX, particularly through the initialization of distributed training components:

```mermaid
flowchart TD
    InitGPTNeoX["initialize_megatron"] --> InitDistributed["_initialize_distributed"]
    InitDistributed --> SetupDeepSpeed["setup_deepspeed_random_and_activation_checkpointing"]
    SetupDeepSpeed --> RandomSeed["_set_random_seed"]
    
    RandomSeed --> ModelLoad["Load Model"]
    ModelLoad --> TextGeneration["Text Generation APIs"]
    
    TextGeneration --> StreamTokens["stream_tokens"]
    StreamTokens --> ForwardModel["forward_model"]
    ForwardModel --> Inference["Model Inference"]
    Inference --> Sampling["Token Sampling"]
```

Sources: [megatron/initialize.py:34-87](), [megatron/text_generation_utils.py:135-170]()

## Implementation Details

### Model Forward Pass

The text generation system handles differences between standard models and pipeline-parallel models through the `forward_model` function:

```python
def forward_model(model, model_inputs, is_pipe_parallel=False) -> torch.Tensor:
    """
    Runs model.forward(model_inputs)
    We need to create a wrapper for this function because deepspeed pipe parallel 
    modules operate differently to normal models.
    """
    if not is_pipe_parallel:
        return model.module(model_inputs)
    else:
        # Handle pipeline parallel case...
```

Sources: [megatron/text_generation_utils.py:135-170]()

### Handling Stop Tokens

The system can stop generation when specific tokens or sequences are encountered:

```python
def stop_tokens_in_completion(stop_tokens, context_tokens, batch_index, current_index):
    if stop_tokens is None:
        return False
    res = []
    for token_group in stop_tokens:
        context = context_tokens[batch_index, :current_index + 1]
        context = context[-len(token_group):]
        if context.shape[0] == token_group.shape[0]:
            res.append(all(token_group == context))
        else:
            res.append(False)
    return any(res)
```

Sources: [megatron/text_generation_utils.py:184-195]()

## Performance Considerations

When generating text, several options can impact performance:

1. **KV-Cache Usage**: The `recompute` parameter controls whether previous tokens are recomputed at each step (slower but memory-efficient) or cached (faster but more memory-intensive).

2. **Batch Processing**: Generation can be performed in batches to increase throughput when generating multiple completions.

3. **Pipeline Parallelism**: For pipe-parallel models, token generation involves coordination across multiple GPU stages, which affects performance.

4. **Sampling Strategy**: Greedy decoding (temperature=0) is faster than sampling-based approaches that require additional computation.

Sources: [megatron/text_generation_utils.py:198-404](), [megatron/text_generation_utils.py:336-350]()

---

# Page: Sampling Strategies

# Sampling Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [megatron/initialize.py](megatron/initialize.py)
- [megatron/text_generation_utils.py](megatron/text_generation_utils.py)

</details>



This page documents the text generation sampling strategies implemented in GPT-NeoX. Sampling strategies determine how a language model selects the next token during text generation, affecting the creativity, diversity, and quality of the generated output. For information about how to use the text generation system interactively, see [Interactive Generation](#7.2).

## Overview of Sampling Methods

GPT-NeoX implements several sampling strategies for text generation, allowing users to control the trade-off between deterministic outputs and creative diversity in generated text.

The sampling process works within the overall generation workflow:

```mermaid
flowchart TD
    subgraph "Text Generation Process"
        A["Input Context"] --> B["Forward Pass Through Model"]
        B --> C["Get Logits for Next Token"]
        C --> D["Apply Sampling Strategy"]
        D --> E["Select Next Token"]
        E --> F["Append Token to Output"]
        F --> G{{"Generation\nComplete?"}}
        G -->|"No"| B
        G -->|"Yes"| H["Return Generated Text"]
    end
```

Sources: [megatron/text_generation_utils.py:197-404]()

## Core Sampling Methods

GPT-NeoX provides four main sampling strategies that can be used individually or in combination:

### 1. Greedy Sampling

The simplest sampling strategy where the token with the highest probability is always selected. This produces deterministic outputs but can lead to repetitive text.

```mermaid
flowchart LR
    A["Logits"] --> B["argmax()"]
    B --> C["Next Token"]
```

Sources: [megatron/text_generation_utils.py:336-339]()

### 2. Temperature Sampling

Adjusts the probability distribution by scaling the logits before sampling. Higher temperatures (> 1.0) produce more random outputs, while lower temperatures (< 1.0) make the distribution more peaked and deterministic.

```mermaid
flowchart LR
    A["Logits"] --> B["Scale by 1/temperature"]
    B --> C["Softmax"]
    C --> D["Sample from Distribution"]
    D --> E["Next Token"]
```

Sources: [megatron/text_generation_utils.py:341-343]()

### 3. Top-K Sampling

Restricts sampling to the top K most likely tokens, setting the probability of all other tokens to zero. This prevents the model from selecting highly improbable tokens.

```mermaid
flowchart LR
    A["Logits"] --> B["Keep Only Top-K Values"]
    B --> C["Zeros for Other Values"]
    C --> D["Softmax"]
    D --> E["Sample from Distribution"]
    E --> F["Next Token"]
```

Sources: [megatron/text_generation_utils.py:103-107]()

### 4. Top-p (Nucleus) Sampling

Restricts sampling to the smallest set of tokens whose cumulative probability exceeds a threshold p. This dynamically adjusts the candidate pool based on the probability distribution.

```mermaid
flowchart LR
    A["Logits"] --> B["Sort by Probability"]
    B --> C["Calculate Cumulative Probability"]
    C --> D["Keep Tokens Until Cumulative Prob > p"]
    D --> E["Zeros for Other Values"]
    E --> F["Softmax"]
    F --> G["Sample from Distribution"]
    G --> H["Next Token"]
```

Sources: [megatron/text_generation_utils.py:109-122]()

## Implementation Details

The sampling strategies are primarily implemented in the `filter_logits` function in `megatron/text_generation_utils.py`:

```mermaid
flowchart TD
    subgraph "filter_logits Function"
        A["Input: logits, top_k, top_p"] --> B{"top_k > 0?"}
        B -->|"Yes"| C["Apply Top-K Filtering"]
        B -->|"No"| D{"top_p > 0?"}
        C --> D
        D -->|"Yes"| E["Apply Top-P Filtering"]
        D -->|"No"| F["Return Filtered Logits"]
        E --> F
    end
```

Sources: [megatron/text_generation_utils.py:88-124]()

The sampling process in the generation loop occurs in the `stream_tokens` function:

```mermaid
flowchart TD
    subgraph "Sampling in stream_tokens"
        A["Get Logits from Model"] --> B{"temperature == 0 AND\ntop_k == 0 AND\ntop_p == 0?"}
        B -->|"Yes"| C["Greedy Decoding\n(torch.argmax)"]
        B -->|"No"| D["Apply Temperature\n(if > 0)"]
        D --> E["Filter Logits\n(top_k, top_p)"]
        E --> F["Softmax to Get Probabilities"]
        F --> G["Sample from Distribution\n(torch.multinomial)"]
        C --> H["Return Generated Token"]
        G --> H
    end
```

Sources: [megatron/text_generation_utils.py:334-350]()

## Sampling Parameters

The following parameters control the sampling behavior:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| temperature | float | 0.0 | Controls randomness. Higher values increase diversity, lower values make outputs more deterministic. 0.0 means greedy decoding. |
| top_k | int | 0 | Limits sampling to top k most likely tokens. 0 disables top-k sampling. |
| top_p | float | 0.0 | Limits sampling to minimum set of tokens whose cumulative probability exceeds p. 0.0 disables top-p sampling. |
| maximum_tokens | int | None | Maximum number of tokens to generate. |
| eos_token_id | int | None | Token ID at which generation stops. |
| recompute | bool | False | Whether to recompute all tokens at every step (True) or use KV cache (False). |

Sources: [megatron/text_generation_utils.py:198-226]()

## Combination of Sampling Methods

GPT-NeoX allows combining sampling methods. When multiple methods are specified, they are applied in the following order:

1. Temperature scaling
2. Top-K filtering
3. Top-p filtering

This ordering is important because each stage transforms the probability distribution for the next step:

```mermaid
flowchart LR
    A["Raw Logits"] --> B["Temperature Scaling"]
    B --> C["Top-K Filtering"]
    C --> D["Top-P Filtering"]
    D --> E["Final Distribution"]
    E --> F["Random Sampling"]
```

Sources: [megatron/text_generation_utils.py:341-350]()

## Usage in Text Generation Functions

GPT-NeoX provides several functions for text generation, all of which accept the sampling parameters:

| Function | Purpose |
|----------|---------|
| `stream_tokens` | Low-level function that streams tokens as they're generated |
| `generate_samples_from_prompt` | Generates completions from text prompts |
| `generate_samples_input_from_file` | Generates completions from prompts in a file |
| `generate_samples_unconditional` | Generates unconditional text samples |
| `generate_samples_interactive` | Interactive text generation |

Example usage within the codebase:

```mermaid
flowchart TD
    A["User Interface"] --> B["generate_samples_from_prompt()"]
    B --> C["stream_tokens()"]
    C --> D["filter_logits()"]
    D --> E["Token Selection"]
```

Sources: [megatron/text_generation_utils.py:407-556](), [megatron/text_generation_utils.py:648-710](), [megatron/text_generation_utils.py:713-822]()

## Implementation of Filtering Logic

The core implementation of token filtering is in the `filter_logits` function, which modifies the logits distribution by setting filtered-out tokens to negative infinity:

```mermaid
flowchart TD
    subgraph "filter_logits Implementation"
        A["Input: logits tensor"] --> B{"Apply top-k?"}
        B -->|"Yes"| C["Find threshold value\n(kth largest value)"]
        C --> D["Mask logits below threshold\nwith negative infinity"]
        B -->|"No"| E{"Apply top-p?"}
        D --> E
        E -->|"Yes"| F["Sort logits in descending order"]
        F --> G["Compute cumulative probabilities"]
        G --> H["Create mask for tokens\nabove probability threshold"]
        H --> I["Set masked token logits\nto negative infinity"]
        E -->|"No"| J["Return unmodified logits"]
        I --> J
    end
```

Sources: [megatron/text_generation_utils.py:88-124]()

## Early Stopping Mechanisms

In addition to sampling strategies, GPT-NeoX implements several mechanisms to stop generation early:

1. End-of-sequence token detection - stops when a specified EOS token is generated
2. Maximum token limit - stops after generating a specified number of tokens
3. Stop token sequences - stops when any sequence in a provided list is generated

Sources: [megatron/text_generation_utils.py:384-394]()

## Practical Recommendations

| Sampling Strategy | Typical Values | Best For |
|-------------------|----------------|----------|
| Greedy (temperature=0) | N/A | Deterministic tasks requiring accuracy (e.g., fact completion) |
| Temperature only | 0.7-0.9 | Balancing randomness and coherence |
| Top-K | 40-100 | Controlling diversity while maintaining quality |
| Top-p | 0.9-0.95 | Dynamic candidate selection that adapts to context |
| Combined (e.g., temperature + top-p) | temp=0.7, top_p=0.9 | Most creative and diverse outputs while maintaining coherence |

Sources: [megatron/text_generation_utils.py:198-226](), [megatron/text_generation_utils.py:334-350]()

---

# Page: Interactive Generation

# Interactive Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [megatron/initialize.py](megatron/initialize.py)
- [megatron/text_generation_utils.py](megatron/text_generation_utils.py)

</details>



This document explains how to use GPT-NeoX's interactive text generation capabilities, which allow users to interact with trained models in real-time through a command-line interface. For information about different sampling strategies used during text generation, see [Sampling Strategies](#7.1).

## Overview

The interactive generation system in GPT-NeoX enables users to provide prompts to a trained model and receive completions in a conversational manner. This feature is particularly useful for testing and exploring model capabilities without having to write additional code or scripts.

```mermaid
flowchart TD
    subgraph "Interactive Generation Flow"
        Start["Start Interactive Mode"] --> InputPrompt["User Inputs Prompt"]
        InputPrompt --> TokenizePrompt["Tokenize Prompt"]
        TokenizePrompt --> GenerateTokens["Generate Tokens"]
        GenerateTokens --> DisplayOutput["Display Generated Text"]
        DisplayOutput --> Continue["Continue?"]
        Continue -->|"Yes"| InputPrompt
        Continue -->|"No"| End["End Session"]
    end
```

Sources: [megatron/text_generation_utils.py:713-822]()

## Core Components

The interactive generation system consists of several key components that work together to provide a seamless user experience:

```mermaid
flowchart LR
    subgraph "Interactive Generation Components"
        CLI["Command Line Interface"] --> GenerateFunc["generate_samples_interactive()"]
        GenerateFunc --> StreamTokens["stream_tokens()"]
        StreamTokens --> ForwardModel["forward_model()"]
        ForwardModel --> ModelInference["Model Inference"]
        StreamTokens --> TokenSampling["Token Sampling"]
        TokenSampling --> FilterLogits["filter_logits()"]
    end
```

Sources: [megatron/text_generation_utils.py:713-822](), [megatron/text_generation_utils.py:198-404](), [megatron/text_generation_utils.py:135-170](), [megatron/text_generation_utils.py:88-124]()

## Using Interactive Generation

### Function Signature

The main entry point for interactive generation is the `generate_samples_interactive()` function:

```python
generate_samples_interactive(
    neox_args,
    model,
    maximum_tokens=64,
    prompt_end="\n",
    eos_token_id=None,
    recompute=False,
    temperature=0.0,
    top_k=0,
    top_p=0.0
)
```

This function takes several parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| neox_args | NeoXArgs | Configuration object containing model settings |
| model | Module | The loaded GPT-NeoX model |
| maximum_tokens | int | Maximum number of tokens to generate (default: 64) |
| prompt_end | str | Character marking the end of user input (default: "\n") |
| eos_token_id | int | Token ID that signals end of generation |
| recompute | bool | Whether to recompute all tokens or use KV cache (default: False) |
| temperature | float | Controls randomness in generation (default: 0.0) |
| top_k | int | Limits sampling to top k most likely tokens (default: 0) |
| top_p | float | Nucleus sampling probability threshold (default: 0.0) |

Sources: [megatron/text_generation_utils.py:713-748]()

### Interactive Loop

The interactive generation process follows these steps:

1. Clear the model's KV cache
2. Wait for user input prompt
3. Tokenize the input prompt
4. Generate tokens using the `stream_tokens()` function
5. Display the generated text
6. Wait for user to continue or exit
7. Repeat the process

```mermaid
sequenceDiagram
    participant User
    participant CLI as "Command Line"
    participant Generator as "generate_samples_interactive()"
    participant Tokenizer as "Tokenizer"
    participant Model as "GPT-NeoX Model"
    
    User->>CLI: Start interactive mode
    loop Interactive Session
        Generator->>Model: Clear KV cache
        CLI->>User: "Context prompt >>>"
        User->>CLI: Enter prompt text
        CLI->>Generator: Raw text input
        Generator->>Tokenizer: Tokenize input
        Tokenizer->>Generator: Context tokens
        Generator->>Model: Forward pass with context
        Model->>Generator: Logits
        Generator->>Generator: Sample next token
        Generator->>CLI: Display generated text
        CLI->>User: Show completion
        CLI->>User: "press enter to continue"
        User->>CLI: Continue or exit
    end
```

Sources: [megatron/text_generation_utils.py:750-822]()

## Token Generation Process

### Stream Tokens Function

The core of the interactive generation is the `stream_tokens()` function, which handles the token-by-token generation process:

```mermaid
flowchart TD
    subgraph "stream_tokens() Function"
        Start["Start Generation"] --> PrepareInputs["Prepare Input Tensors"]
        PrepareInputs --> InitializeState["Initialize Generation State"]
        InitializeState --> GenerationLoop["Enter Generation Loop"]
        
        GenerationLoop --> ForwardPass["Forward Pass Through Model"]
        ForwardPass --> SampleToken["Sample Next Token"]
        SampleToken --> UpdateContext["Update Context Tokens"]
        UpdateContext --> CheckDone["Check if Generation Complete"]
        CheckDone -->|"Not Done"| ForwardPass
        CheckDone -->|"Done"| YieldResult["Yield Result"]
    end
```

Sources: [megatron/text_generation_utils.py:198-404]()

### Token Sampling

The system supports various sampling strategies:

1. **Greedy Decoding**: When temperature=0.0, top_k=0, and top_p=0.0, the model selects the most probable token at each step.
2. **Temperature Sampling**: Adjusts the probability distribution by dividing logits by the temperature value.
3. **Top-K Sampling**: Restricts sampling to the top K most likely tokens.
4. **Top-P (Nucleus) Sampling**: Samples from the smallest set of tokens whose cumulative probability exceeds threshold P.

```mermaid
flowchart LR
    subgraph "Token Sampling Process"
        Logits["Model Logits"] --> ApplyTemp["Apply Temperature"]
        ApplyTemp --> ApplyTopK["Apply Top-K Filtering"]
        ApplyTopK --> ApplyTopP["Apply Top-P Filtering"]
        ApplyTopP --> Softmax["Softmax"]
        Softmax --> Sample["Sample Token"]
    end
```

Sources: [megatron/text_generation_utils.py:88-124](), [megatron/text_generation_utils.py:334-350]()

## Implementation Details

### Model Forward Pass

The `forward_model()` function handles the model inference, with special handling for pipeline-parallel models:

```mermaid
flowchart TD
    subgraph "forward_model() Function"
        Start["forward_model()"] --> CheckPipe["Check if Pipeline Parallel"]
        CheckPipe -->|"Not Pipe Parallel"| StandardForward["model.module(model_inputs)"]
        CheckPipe -->|"Pipe Parallel"| PrepareInput["Format Inputs for Pipeline"]
        PrepareInput --> SetMicroBatches["Set micro_batches=1"]
        SetMicroBatches --> SetFlags["Set first_output_send=True"]
        SetFlags --> EvalBatch["model.eval_batch()"]
    end
```

Sources: [megatron/text_generation_utils.py:135-170]()

### Distributed Execution

The interactive generation system works in a distributed setting, with special handling for model parallel ranks:

```mermaid
flowchart TD
    subgraph "Distributed Execution"
        Start["Start Generation"] --> CheckRank["Check Distributed Rank"]
        CheckRank -->|"Rank 0"| GetInput["Get User Input"]
        CheckRank -->|"Other Ranks"| DummyInput["Create Dummy Input"]
        GetInput --> BroadcastTokens["Broadcast Tokens to All Ranks"]
        DummyInput --> BroadcastTokens
        BroadcastTokens --> GenerateTokens["Generate Tokens"]
        GenerateTokens --> CheckModelRank["Check Model Parallel Rank"]
        CheckModelRank -->|"Rank 0"| DisplayOutput["Display Output"]
    end
```

Sources: [megatron/text_generation_utils.py:750-822](), [megatron/text_generation_utils.py:173-181](), [megatron/initialize.py:121-194]()

## Example Usage

To use the interactive generation feature, you would typically:

1. Load a trained GPT-NeoX model
2. Initialize the model with appropriate configuration
3. Call the `generate_samples_interactive()` function

The function will then start an interactive loop where you can enter prompts and receive completions from the model.

### Stopping Criteria

The generation process can be stopped based on several criteria:

1. Reaching the maximum number of tokens specified
2. Generating an end-of-sequence token
3. Generating any token from a user-provided list of stop tokens

Sources: [megatron/text_generation_utils.py:383-394]()

## Related Functions

In addition to interactive generation, GPT-NeoX provides other text generation utilities:

1. `generate_samples_from_prompt()`: Generates completions from a list of prompts
2. `generate_samples_input_from_file()`: Generates completions from prompts in a file
3. `generate_samples_unconditional()`: Generates text without any prompt

These functions share the same underlying token generation mechanism but differ in how they handle input and output.

Sources: [megatron/text_generation_utils.py:407-556](), [megatron/text_generation_utils.py:559-644](), [megatron/text_generation_utils.py:647-710]()

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/.cpu_ci_on_pr.yml](.github/workflows/.cpu_ci_on_pr.yml)
- [.github/workflows/coverity_scan.yml](.github/workflows/coverity_scan.yml)
- [.github/workflows/cpu_ci.yml](.github/workflows/cpu_ci.yml)
- [.github/workflows/cpu_ci_dispatch.yml](.github/workflows/cpu_ci_dispatch.yml)
- [.github/workflows/pull_request.yml](.github/workflows/pull_request.yml)
- [tests/common.py](tests/common.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/cpu_tests/docker-compose.yml](tests/cpu_tests/docker-compose.yml)
- [tests/model/test_model_checkpoint.py](tests/model/test_model_checkpoint.py)
- [tests/model/test_model_generation.py](tests/model/test_model_generation.py)
- [tests/model/test_model_instantiation.py](tests/model/test_model_instantiation.py)
- [tests/model/test_model_train.py](tests/model/test_model_train.py)
- [tests/test_configs/test_train_base.yml](tests/test_configs/test_train_base.yml)
- [tests/unit/test_arguments.py](tests/unit/test_arguments.py)
- [tests/unit/test_launcher_scripts.py](tests/unit/test_launcher_scripts.py)

</details>



This page provides information for developers working on GPT-NeoX, covering the testing framework, development workflows, and evaluation procedures. For information about evaluating trained models, see [Evaluation](#8.2).

## Overview of Testing Framework

GPT-NeoX includes a comprehensive testing framework designed to ensure code quality and functionality across different configurations and environments. The testing system is built on pytest and includes specialized fixtures and utilities for distributed testing.

```mermaid
flowchart TD
    subgraph "Testing Framework"
        PyTest["pytest"] --> |extends| DistTest["DistributedTest Class"]
        PyTest --> |extends| DistFixture["DistributedFixture Class"]
        DistTest --> ModelTests["Model Tests"]
        DistTest --> UnitTests["Unit Tests"]
        DistFixture --> SharedFixtures["Shared Test Fixtures"]
    end
    
    subgraph "Test Categories"
        ModelTests --> InstantiationTests["Instantiation Tests"]
        ModelTests --> CheckpointTests["Checkpoint Tests"]
        ModelTests --> TrainingTests["Training Tests"]
        ModelTests --> GenerationTests["Generation Tests"]
        UnitTests --> ArgumentTests["Arguments Tests"]
        UnitTests --> LauncherTests["Launcher Script Tests"]
    end
    
    subgraph "CI Integration"
        GithubActions["GitHub Actions"] --> PRWorkflow["Pull Request Workflow"]
        GithubActions --> CPUTests["CPU Tests Workflow"]
        GithubActions --> CoverityScan["Coverity Scan"]
    end
    
    PRWorkflow --> |runs| PyTest
    CPUTests --> |runs| PyTest
```

Sources: [tests/common.py:182-469](), [.github/workflows/pull_request.yml:1-61](), [.github/workflows/cpu_ci.yml:1-35](), [.github/workflows/coverity_scan.yml:1-62]()

## Distributed Testing Framework

GPT-NeoX implements a specialized distributed testing framework to test code that runs across multiple GPUs and nodes. This is essential for validating the distributed training and inference capabilities of the codebase.

### Core Testing Classes

The testing framework provides two main classes:

1. **DistributedTest**: Base class for tests that need to run in a distributed environment
2. **DistributedFixture**: Base class for pytest fixtures that need to run in a distributed environment

```mermaid
classDiagram
    class DistributedExec {
        +world_size
        +backend
        +init_distributed
        +set_dist_env
        +requires_cuda_env
        +reuse_dist_env
        +_pool_cache
        +exec_timeout
        +run() abstract
        +_launch_procs()
        +_dist_run()
        +_dist_destroy()
        +_close_pool()
    }
    
    class DistributedTest {
        +is_dist_test
        +class_tmpdir
        +run()
        +_get_current_test_func()
    }
    
    class DistributedFixture {
        +is_dist_fixture
        +_pytestfixturefunction
        +__name__
    }
    
    DistributedExec <|-- DistributedTest
    DistributedExec <|-- DistributedFixture
```

Sources: [tests/common.py:182-469](), [tests/conftest.py:66-84]()

### Key Features of the Distributed Testing Framework

- **Multi-process Testing**: Automatically spawns multiple processes to simulate distributed environments
- **Configurable World Size**: Tests can specify the number of processes to launch
- **Backend Selection**: Supports different communication backends (NCCL, MPI, Gloo)
- **Fixture Support**: Works with pytest fixtures and parametrization
- **Skip Propagation**: Allows tests to call `pytest.skip()` inside distributed environments
- **Shared Temporary Directory**: Provides a shared directory for tests to exchange data

Sources: [tests/common.py:182-469](), [tests/conftest.py:66-84]()

## Model Testing

The testing framework includes several test suites specifically designed to test different aspects of model functionality.

### Model Instantiation Tests

These tests verify that models can be instantiated with different configurations.

```mermaid
flowchart TD
    subgraph "Model Instantiation Testing"
        TestParams["Test Parameters"] --> |parametrize| InstantiationTest["test_instantiate()"]
        InstantiationTest --> ModelSetup["model_setup()"]
        ModelSetup --> |creates| Model["DeepSpeedEngine/PipelineEngine"]
        ModelSetup --> |creates| Optimizer["Optimizer"]
        ModelSetup --> |creates| LRScheduler["LR Scheduler"]
        
        OptParams["Optimizer Parameters"] --> |parametrize| OptimizerTest["test_instantiate_optimizers()"]
        OptimizerTest --> ModelSetup
    end
```

The instantiation tests verify:
- Model creation with different parallelism strategies
- Support for various attention mechanisms
- Mixed precision training options
- Different optimizer configurations

Sources: [tests/model/test_model_instantiation.py:1-129]()

### Checkpoint Tests

These tests verify that model checkpoints can be saved and loaded correctly.

```mermaid
flowchart TD
    subgraph "Checkpoint Testing"
        ModelSetup["model_setup()"] --> |creates| Model["Model"]
        ModelSetup --> |creates| Optimizer["Optimizer"]
        ModelSetup --> |creates| LRScheduler["LR Scheduler"]
        
        Model --> |save_checkpoint| Checkpoint["Checkpoint Files"]
        Checkpoint --> |load_checkpoint| ReloadedModel["Reloaded Model"]
        
        ReloadedModel --> |compare parameters| ValidationCheck["Parameter Validation"]
        ValidationCheck --> |assert equal| TestResult["Test Result"]
    end
```

The checkpoint tests verify:
- Checkpoint saving functionality
- Checkpoint loading functionality
- Parameter consistency between saved and loaded models
- Forward pass consistency with loaded models

Sources: [tests/model/test_model_checkpoint.py:1-137]()

### Training Tests

These tests verify that models can be trained and that the loss decreases over time.

```mermaid
flowchart TD
    subgraph "Training Testing"
        TestParams["Test Parameters"] --> |parametrize| TrainingTest["test_model_training_options()"]
        TrainingTest --> RunTrainTest["run_train_test()"]
        RunTrainTest --> |patch| CollectLoss["collect_loss_for_unit_test()"]
        RunTrainTest --> |calls| Train["train.main()"]
        
        Train --> |executes| TrainingLoop["Training Loop"]
        TrainingLoop --> |updates| LossValues["Loss Values"]
        
        LossValues --> |assert decreasing| TestResult["Test Result"]
    end
```

The training tests verify:
- Model training with different configurations
- Loss reduction during training
- Gradient flow through the model
- Optimizer functionality

Sources: [tests/model/test_model_train.py:1-94]()

### Generation Tests

These tests verify that models can generate text correctly.

```mermaid
flowchart TD
    subgraph "Generation Testing"
        TestParams["Test Parameters"] --> |parametrize| GenerationTest["test_train()"]
        GenerationTest --> RunGenerateTest["run_generate_test()"]
        RunGenerateTest --> |calls| GenerateSamples["generate_samples_from_prompt()"]
        
        GenerateSamples --> |produces| Output["Generated Text"]
        Output --> |validate| TestResult["Test Result"]
    end
```

The generation tests verify:
- Text generation with different sampling strategies
- Prompt handling
- Output consistency
- Generation across distributed setups

Sources: [tests/model/test_model_generation.py:1-114]()

## Unit Testing

In addition to model tests, GPT-NeoX includes unit tests for various components of the codebase.

### Arguments Tests

These tests verify that the configuration system works correctly.

```mermaid
flowchart TD
    subgraph "Arguments Testing"
        TestMainConstructor["test_main_constructor()"] --> |calls| ConsumeDeepyArgs["NeoXArgs.consume_deepy_args()"]
        ConsumeDeepyArgs --> |produces| NeoXArgs["NeoXArgs"]
        NeoXArgs --> |calls| GetDeepSpeedMainArgs["get_deepspeed_main_args()"]
        
        TestFromYmls["test_constructor_from_ymls()"] --> |calls| FromYmls["NeoXArgs.from_ymls()"]
        TestFromDict["test_constructor_from_dict()"] --> |calls| FromDict["NeoXArgs.from_dict()"]
    end
```

The arguments tests verify:
- Configuration loading from YAML files
- Configuration loading from dictionaries
- Command-line argument parsing
- Configuration validation

Sources: [tests/unit/test_arguments.py:1-50]()

### Launcher Script Tests

These tests verify that the main launcher scripts work correctly.

```mermaid
flowchart TD
    subgraph "Launcher Script Testing"
        TestPreprocessData["test_preprocess_data()"] --> |calls| PreprocessData["preprocess_data.main()"]
        TestGenerate["test_generate()"] --> |calls| Generate["generate.main()"]
        TestEvaluate["test_evaluate()"] --> |calls| Evaluate["eval.main()"]
        TestFinetune["test_finetuning()"] --> |calls| Train["train.main()"]
        TestTrainLauncher["test_train_launcher()"] --> |calls| Train
    end
```

The launcher script tests verify:
- Data preprocessing functionality
- Text generation functionality
- Model evaluation functionality
- Model fine-tuning functionality
- Training launcher functionality

Sources: [tests/unit/test_launcher_scripts.py:1-121]()

## Running Tests

### Local Test Execution

To run the tests locally, you can use the pytest command:

```bash
# Run all tests
pytest tests

# Run specific test file
pytest tests/model/test_model_instantiation.py

# Run tests with specific marker
pytest tests -m cpu
```

### Test Configuration

The test configuration is defined in `tests/conftest.py`, which sets up the pytest environment and provides hooks for distributed testing.

Key configuration aspects include:
- Environment validation (PyTorch and CUDA versions)
- Distributed test hooks
- Fixture setup

Sources: [tests/conftest.py:1-84]()

## Continuous Integration

GPT-NeoX uses GitHub Actions for continuous integration, with several workflows defined for different testing scenarios.

### Pull Request Workflow

The pull request workflow runs when a pull request is opened or updated. It performs:
- Pre-commit checks (code formatting, linting)
- Documentation updates
- Test execution

```yaml
# Key components of the pull request workflow
- name: pre-commit
  runs: pre-commit/action@v2.0.3
  
- name: update-documentation
  runs: python configs/gen_docs.py
  
- name: run-tests
  runs: pytest --forked tests
```

Sources: [.github/workflows/pull_request.yml:1-61]()

### CPU Tests Workflow

The CPU tests workflow runs tests that don't require GPU acceleration:

```yaml
# Key components of the CPU tests workflow
- name: Install Dependencies
  run: |
    sudo apt-get install libopenmpi-dev -y
    pip install torch==1.8.2 torchvision==0.9.2 torchaudio==0.8.2 --extra-index-url https://download.pytorch.org/whl/lts/1.8/cpu
    pip install -r requirements/requirements.txt
    pip install -r requirements/requirements-dev.txt
    pip install -r requirements/requirements-wandb.txt

- name: Run CPU Tests
  run: PROTOCOL_BUFFERS_PYTHON_IMPLEMENTATION=python pytest tests -m cpu
```

Sources: [.github/workflows/cpu_ci.yml:1-35](), [.github/workflows/cpu_ci_dispatch.yml:1-21](), [.github/workflows/.cpu_ci_on_pr.yml:1-20]()

### Coverity Scan

The Coverity Scan workflow performs static code analysis to identify potential issues:

```yaml
# Key components of the Coverity Scan workflow
- name: Coverity Scan and Upload
  run: |
    $GITHUB_WORKSPACE/coverity/bin/cov-build --dir $GITHUB_WORKSPACE/cov-int --no-command --fs-capture-search ./
    tar caf build-results.bz2 cov-int
    curl --form token=$COVERITY_TOKEN \
      --form email=$COV_USER \
      --form file=@build-results.bz2 \
      --form version="${{ inputs.build_version }}" \
      --form description="${{ inputs.build_description }}" \
      https://scan.coverity.com/builds?project=$COVERITY_PROJECT
```

Sources: [.github/workflows/coverity_scan.yml:1-62]()

## Test Utilities

The testing framework provides several utilities to simplify test development.

### Model Setup

The `model_setup` function creates a model, optimizer, and learning rate scheduler for testing:

```python
def model_setup(yaml_list=None, param_dict=None, clear_data=True):
    # Initialize model, optimizer, and learning rate scheduler
    # Return model, optimizer, lr_scheduler, args_loaded
```

Sources: [tests/common.py:476-515]()

### Parameter Generation

The `parametrize` function generates test parameters for parametrized tests:

```python
def parametrize(params_to_test: dict, max_tests: int = 50, seed: int = None, with_names=True):
    # Generate test parameters from dictionary
    # Return list of parameter dictionaries
```

Sources: [tests/common.py:574-619]()

## Development Best Practices

When developing for GPT-NeoX, consider the following best practices:

1. **Write Tests**: Add tests for new functionality to ensure it works correctly
2. **Run Tests Locally**: Run tests locally before submitting a pull request
3. **Use Distributed Testing**: Use the distributed testing framework for code that runs in a distributed environment
4. **Parametrize Tests**: Use parametrization to test multiple configurations
5. **Check CI Results**: Review CI results for your pull requests

## Test Configuration

The base test configuration is defined in `tests/test_configs/test_train_base.yml`, which provides a minimal configuration for testing:

| Parameter | Value | Description |
|-----------|-------|-------------|
| pipe_parallel_size | 0 | Pipeline parallelism size |
| model_parallel_size | 1 | Model parallelism size |
| num_layers | 2 | Number of transformer layers |
| hidden_size | 192 | Hidden size |
| num_attention_heads | 6 | Number of attention heads |
| seq_length | 1024 | Sequence length |
| train_micro_batch_size_per_gpu | 4 | Batch size per GPU |
| checkpoint_activations | true | Whether to checkpoint activations |
| fp16.enabled | true | Whether to use FP16 |

Sources: [tests/test_configs/test_train_base.yml:1-119]()

## Docker-based Testing

GPT-NeoX provides Docker-based testing capabilities, which can be useful for ensuring consistent test environments:

```yaml
# Docker Compose configuration for CPU tests
version: '3'
services:
  gpt-neox:
    image: gpt-neox
    build:
      context: .
      dockerfile: Dockerfile
    volumes:
      - ${NEOX_DATA_PATH}:/home/mchorse/data
      - ${NEOX_CHECKPOINT_PATH}:/home/mchorse/chk
      - .:/home/mchorse/gpt-neox
```

Sources: [tests/cpu_tests/docker-compose.yml:1-22]()

## Summary

The GPT-NeoX testing framework provides comprehensive tools for validating the functionality of the codebase. By using distributed testing, parametrization, and continuous integration, it ensures that the code works correctly across different configurations and environments.

When developing for GPT-NeoX, make use of these testing tools to ensure your contributions maintain the quality and reliability of the codebase.

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/common.py](tests/common.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/model/__init__.py](tests/model/__init__.py)
- [tests/model/test_model_checkpoint.py](tests/model/test_model_checkpoint.py)
- [tests/model/test_model_generation.py](tests/model/test_model_generation.py)
- [tests/model/test_model_instantiation.py](tests/model/test_model_instantiation.py)
- [tests/model/test_model_train.py](tests/model/test_model_train.py)
- [tests/neox_args/test_neoxargs_commandline.py](tests/neox_args/test_neoxargs_commandline.py)
- [tests/neox_args/test_neoxargs_load.py](tests/neox_args/test_neoxargs_load.py)
- [tests/neox_args/test_neoxargs_usage.py](tests/neox_args/test_neoxargs_usage.py)
- [tests/test_configs/test_train_base.yml](tests/test_configs/test_train_base.yml)
- [tests/unit/test_arguments.py](tests/unit/test_arguments.py)
- [tests/unit/test_launcher_scripts.py](tests/unit/test_launcher_scripts.py)

</details>



This document describes the testing framework used in the GPT-NeoX codebase. The framework is designed to test various components of the system, including model instantiation, training, checkpointing, and configuration validation.

## Overview

The GPT-NeoX testing framework uses pytest as its foundation and provides specialized test classes for distributed testing scenarios. The framework includes utilities for setting up test environments, simulating distributed training, and validating model behavior across different configurations.

```mermaid
flowchart TD
    subgraph "Testing Framework Components"
        TestBase["Test Base Classes"] --> DistributedTest["DistributedTest"]
        TestBase --> DistributedFixture["DistributedFixture"]
        TestBase --> DistributedExec["DistributedExec"]
        
        TestUtils["Test Utilities"] --> ModelSetup["model_setup()"]
        TestUtils --> SimulateEnv["simulate_deepy_env()"]
        TestUtils --> Parametrize["parametrize()"]
        
        TestCategories["Test Categories"] --> ModelTests["Model Tests"]
        TestCategories --> ConfigTests["Configuration Tests"]
        TestCategories --> LauncherTests["Launcher Tests"]
        
        ModelTests --> Instantiation["Instantiation Tests"]
        ModelTests --> Checkpoint["Checkpoint Tests"]
        ModelTests --> Training["Training Tests"]
        ModelTests --> Generation["Generation Tests"]
        
        ConfigTests --> LoadTests["Config Loading Tests"]
        ConfigTests --> UsageTests["Config Usage Tests"]
        ConfigTests --> CommandlineTests["Commandline Tests"]
    end
```

Sources: [tests/common.py:182-469](), [tests/model/test_model_instantiation.py:15-127](), [tests/model/test_model_checkpoint.py:15-136](), [tests/model/test_model_train.py:15-93](), [tests/model/test_model_generation.py:15-114](), [tests/neox_args/test_neoxargs_load.py:15-164](), [tests/neox_args/test_neoxargs_usage.py:15-85](), [tests/neox_args/test_neoxargs_commandline.py:15-166]()

## Test Base Classes

The testing framework provides specialized base classes for distributed testing scenarios, which are essential for testing a distributed training framework like GPT-NeoX.

```mermaid
classDiagram
    class DistributedExec {
        +world_size
        +backend
        +init_distributed
        +set_dist_env
        +requires_cuda_env
        +reuse_dist_env
        +exec_timeout
        +run() abstract
        +_launch_procs(num_procs)
        +_dist_run(local_rank, num_procs, master_port)
        +_dist_destroy()
        +_close_pool(pool, num_procs, force)
    }
    
    class DistributedTest {
        +is_dist_test
        +class_tmpdir
        +run()
        +_get_current_test_func(request)
    }
    
    class DistributedFixture {
        +is_dist_fixture
        +_pytestfixturefunction
        +__name__
    }
    
    DistributedExec <|-- DistributedTest
    DistributedExec <|-- DistributedFixture
```

### DistributedExec

The `DistributedExec` class is the base class for distributed execution of tests. It handles:

- Setting up the distributed environment
- Launching processes for distributed testing
- Managing process pools
- Handling test timeouts
- Cleaning up distributed resources

### DistributedTest

The `DistributedTest` class extends `DistributedExec` and is designed for running pytest tests in a distributed environment. Key features include:

- Support for pytest fixtures, parametrization, and markers
- Ability to contain multiple test methods
- Support for class-level fixtures
- Configurable world size for individual tests

### DistributedFixture

The `DistributedFixture` class extends `DistributedExec` and is designed to create pytest fixtures that run in a distributed environment. This is useful when a test requires executing code with different world sizes.

Sources: [tests/common.py:182-469]()

## Test Utilities

The testing framework provides several utility functions to simplify test setup and execution.

### model_setup

The `model_setup` function creates a model, optimizer, and learning rate scheduler for testing purposes. It can be configured using YAML files or parameter dictionaries.

```python
def model_setup(yaml_list=None, param_dict=None, clear_data=True):
    # Destroys any existing model parallel state
    # Clears test directories if needed
    # Loads configuration from YAML or dict
    # Initializes Megatron
    # Sets up model and optimizer
    # Returns model, optimizer, lr_scheduler, args_loaded
```

### simulate_deepy_env

The `simulate_deepy_env` function simulates the environment created by the `deepy.py` entry point, which is used to launch training jobs.

```python
def simulate_deepy_env(monkeypatch, input_args):
    # Sets environment variables for distributed training
    # Processes arguments as if they were passed to deepy.py
    # Returns arguments for deepspeed.main
```

### parametrize

The `parametrize` function generates test parameters for parametrized tests. It creates combinations of parameter values for thorough testing.

```python
def parametrize(params_to_test, max_tests=50, seed=None, with_names=True):
    # Generates combinations of parameter values
    # Limits the number of combinations to max_tests
    # Returns parameter dictionaries and optional names for test identification
```

Sources: [tests/common.py:476-576]()

## Model Tests

The testing framework includes several test modules for validating model functionality.

```mermaid
flowchart TD
    subgraph "Model Test Flow"
        Config["Configuration Setup"] --> ModelInstantiation["Model Instantiation"]
        ModelInstantiation --> ModelValidation["Model Validation"]
        
        ModelValidation --> CheckpointSave["Save Checkpoint"]
        CheckpointSave --> CheckpointLoad["Load Checkpoint"]
        CheckpointLoad --> CheckpointValidation["Validate Checkpoint"]
        
        ModelValidation --> TrainingStep["Training Step"]
        TrainingStep --> LossValidation["Validate Loss Improvement"]
        
        ModelValidation --> TextGeneration["Text Generation"]
        TextGeneration --> OutputValidation["Validate Generated Text"]
    end
```

### Model Instantiation Tests

The model instantiation tests verify that models can be created with various configurations. These tests check:

- Different parallelism strategies (model, pipeline, data)
- Various model architecture options
- Different precision settings (fp16, bf16, fp32)
- Different optimizer configurations

The tests ensure that models can be instantiated without errors and that the correct DeepSpeed engine type is used based on the configuration.

Sources: [tests/model/test_model_instantiation.py:15-127]()

### Model Checkpoint Tests

The checkpoint tests verify that models can be saved and loaded correctly. These tests:

1. Create and initialize a model
2. Save the model checkpoint
3. Load the model from the checkpoint
4. Compare the loaded parameters to the original parameters
5. Optionally validate the model with a forward pass

The tests ensure that all model parameters are correctly preserved when saving and loading checkpoints.

Sources: [tests/model/test_model_checkpoint.py:15-136]()

### Model Training Tests

The training tests verify that models can be trained and that the loss decreases over time. These tests:

1. Create and initialize a model
2. Run the training loop for a specified number of iterations
3. Track the loss at each step
4. Verify that the loss decreases during training

The tests are parametrized to cover different model configurations, including positional embedding types, attention mechanisms, and precision settings.

Sources: [tests/model/test_model_train.py:15-93]()

### Model Generation Tests

The generation tests verify that models can generate text. These tests:

1. Create and initialize a model
2. Generate text samples from prompts
3. Verify that the generated text is non-empty and includes the prompt

The tests cover different sampling strategies (temperature, top-k, top-p) and model configurations.

Sources: [tests/model/test_model_generation.py:15-114]()

## Configuration Tests

The testing framework includes several test modules for validating the configuration system.

```mermaid
flowchart TD
    subgraph "Configuration Test Flow"
        YAMLFiles["YAML Configuration Files"] --> ConfigLoading["Configuration Loading"]
        ConfigLoading --> ValidationChecks["Validation Checks"]
        
        CommandLine["Command Line Arguments"] --> ArgParsing["Argument Parsing"]
        ArgParsing --> ConfigMerging["Configuration Merging"]
        
        ConfigMerging --> ConfigUsage["Configuration Usage"]
        ConfigUsage --> CodeConsistency["Code Consistency Checks"]
    end
```

### Configuration Loading Tests

The configuration loading tests verify that configuration files can be loaded correctly. These tests:

1. Load configuration files from the `configs` directory
2. Verify that required parameters are present
3. Check that parameter values are valid
4. Ensure that configurations can be combined correctly

The tests cover various model sizes and configurations, including 125M, 350M, 760M, 1.3B, 2.7B, 6.7B, 13B, and 175B models.

Sources: [tests/neox_args/test_neoxargs_load.py:15-164]()

### Configuration Usage Tests

The configuration usage tests verify that configuration parameters are used correctly in the codebase. These tests:

1. Scan the codebase for references to configuration parameters
2. Verify that all referenced parameters are defined in the `NeoXArgs` class
3. Check for potential typos or inconsistencies in parameter usage

The tests help ensure that the configuration system is consistent and that all parameters are properly documented.

Sources: [tests/neox_args/test_neoxargs_usage.py:15-85]()

### Command Line Argument Tests

The command line argument tests verify that command line arguments are processed correctly. These tests:

1. Simulate command line input to `deepy.py`
2. Verify that arguments are parsed correctly
3. Check that configuration files are loaded and merged properly
4. Ensure that command line overrides take precedence over configuration files

The tests cover various command line scenarios, including specifying configuration directories, file paths, and parameter overrides.

Sources: [tests/neox_args/test_neoxargs_commandline.py:15-166]()

## Test Configuration

The testing framework uses pytest configuration to control test execution. The configuration is defined in `conftest.py` and includes:

- Environment validation (checking PyTorch and CUDA versions)
- Custom hooks for distributed tests
- Fixture setup for distributed fixtures
- Test teardown for cleaning up distributed environments

```python
# Key pytest hooks
def pytest_configure(config):
    # Configure pytest options
    
def pytest_addoption(parser):
    # Add custom command line options
    
def pytest_runtest_call(item):
    # Custom handling for distributed tests
    
def pytest_runtest_teardown(item, nextitem):
    # Clean up distributed environments
    
def pytest_fixture_setup(fixturedef, request):
    # Custom handling for distributed fixtures
```

Sources: [tests/conftest.py:6-92]()

## Running Tests

Tests can be run using the pytest command. The testing framework supports various pytest features, including:

- Test selection by name, module, or marker
- Parallel test execution with pytest-xdist
- Test parametrization for covering multiple configurations
- Fixtures for setting up test environments

### Example Test Commands

```bash
# Run all tests
pytest tests/

# Run specific test module
pytest tests/model/test_model_instantiation.py

# Run tests with specific marker
pytest -m cpu

# Run tests in parallel
pytest -n auto tests/
```

## Test Parameters

The testing framework uses parameter dictionaries to configure tests. These parameters control various aspects of model configuration, training, and evaluation.

| Parameter Category | Example Parameters |
|-------------------|-------------------|
| Model Architecture | `num_layers`, `hidden_size`, `num_attention_heads`, `pos_emb` |
| Parallelism | `pipe_parallel_size`, `model_parallel_size`, `world_size` |
| Precision | `fp16`, `fp32_allreduce`, `bf16` |
| Optimization | `optimizer`, `weight_decay`, `learning_rate` |
| Training | `train_iters`, `train_micro_batch_size_per_gpu`, `gradient_clipping` |
| Generation | `top_p`, `top_k`, `temperature`, `prompt` |

Sources: [tests/model/test_model_instantiation.py:31-71](), [tests/model/test_model_train.py:29-47](), [tests/model/test_model_checkpoint.py:35-61](), [tests/model/test_model_generation.py:27-60]()

## Test Data and Checkpoints

The testing framework uses temporary directories for test data and checkpoints. These directories are created and cleaned up automatically during test execution.

```python
# Test directory constants
TEST_CHECKPOINT_DIR = "test_checkpoint"
TEST_LOG_DIR = "test_logs"
TEST_TENSORBOARD_DIR = "test_tensorboard"

# Function to clear test directories
def clear_test_dirs():
    # Remove checkpoint directory
    # Remove log directory
    # Remove tensorboard directory
```

The framework also includes sample data files for testing, such as tokenizer files and small text samples.

Sources: [tests/common.py:43-179]()

## Integration with DeepSpeed

The testing framework integrates with DeepSpeed for distributed training tests. It sets up the DeepSpeed environment, initializes distributed communication, and manages process groups.

```mermaid
flowchart TD
    subgraph "Distributed Test Flow"
        TestClass["DistributedTest Class"] --> LaunchProcs["Launch Processes"]
        LaunchProcs --> SetupEnv["Setup Environment"]
        SetupEnv --> InitDistributed["Initialize Distributed"]
        InitDistributed --> RunTest["Run Test"]
        RunTest --> Barrier["Synchronize with Barrier"]
        Barrier --> CleanupDist["Cleanup Distributed"]
    end
```

The framework supports various distributed configurations, including:

- Different numbers of processes (world size)
- Different parallelism strategies (model, pipeline, data)
- Different communication backends (NCCL, Gloo)

Sources: [tests/common.py:182-469]()

## Conclusion

The GPT-NeoX testing framework provides a comprehensive set of tools for testing the various components of the system. It supports distributed testing, parameter exploration, and validation of model behavior across different configurations. The framework helps ensure the reliability and correctness of the GPT-NeoX codebase.

For information about evaluating trained models, see [Evaluation](#8.2).

---

# Page: Evaluation

# Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval_tasks/__init__.py](eval_tasks/__init__.py)
- [megatron/initialize.py](megatron/initialize.py)
- [megatron/text_generation_utils.py](megatron/text_generation_utils.py)

</details>



This page documents the evaluation capabilities in GPT-NeoX, focusing on how to evaluate trained models using the built-in evaluation harness. For information about the testing framework, see [Testing Framework](#8.1).

The evaluation system in GPT-NeoX provides mechanisms to assess model performance on various benchmarks and tasks. It allows users to evaluate their trained models on standard NLP benchmarks to measure capabilities like language understanding, reasoning, and knowledge retrieval.

## Overview of Evaluation System

GPT-NeoX includes an evaluation harness adapter that interfaces with the [Language Model Evaluation Harness](https://github.com/EleutherAI/lm-evaluation-harness), a standardized framework for evaluating language models on a wide range of tasks.

```mermaid
flowchart TD
    subgraph "Evaluation System"
        EvalHarness["EvalHarnessAdapter"]
        RunEval["run_eval_harness()"]
        TextGen["Text Generation Utils"]
        
        RunEval --> EvalHarness
        EvalHarness --> TextGen
    end
    
    subgraph "Model"
        TrainedModel["Trained GPT-NeoX Model"]
    end
    
    subgraph "Tasks"
        Benchmarks["Standard Benchmarks"]
        CustomTasks["Custom Evaluation Tasks"]
    end
    
    TrainedModel --> EvalHarness
    Benchmarks --> RunEval
    CustomTasks --> RunEval
    
    EvalHarness --> Results["Evaluation Results"]
```

Sources: [eval_tasks/__init__.py:15-15]()

## Evaluation Harness Adapter

The evaluation harness adapter (`EvalHarnessAdapter`) serves as a bridge between GPT-NeoX models and the evaluation harness. It handles the necessary conversions and configurations to run evaluations on trained models.

```mermaid
classDiagram
    class EvalHarnessAdapter {
        +model
        +neox_args
        +forward()
        +generate()
    }
    
    class run_eval_harness {
        +model
        +neox_args
        +eval_tasks
        +num_fewshot
        +bootstrap_iters
    }
    
    EvalHarnessAdapter --> "1" Model: wraps
    run_eval_harness --> "1" EvalHarnessAdapter: creates
    run_eval_harness --> "n" Tasks: evaluates on
```

Sources: [eval_tasks/__init__.py:15-15]()

## Text Generation for Evaluation

The evaluation system relies heavily on the text generation utilities provided by GPT-NeoX. These utilities handle token generation, sampling strategies, and other aspects necessary for model evaluation.

```mermaid
flowchart TD
    subgraph "Text Generation Process"
        GetBatch["get_batch()"]
        StreamTokens["stream_tokens()"]
        FilterLogits["filter_logits()"]
        ForwardModel["forward_model()"]
        
        GetBatch --> StreamTokens
        StreamTokens --> ForwardModel
        ForwardModel --> FilterLogits
        FilterLogits --> StreamTokens
    end
    
    subgraph "Sampling Strategies"
        Greedy["Greedy Decoding"]
        TopK["Top-K Sampling"]
        TopP["Top-P (Nucleus) Sampling"]
        Temp["Temperature Sampling"]
        
        Greedy --> FilterLogits
        TopK --> FilterLogits
        TopP --> FilterLogits
        Temp --> FilterLogits
    end
    
    subgraph "Evaluation"
        EvalAdapter["EvalHarnessAdapter"]
        EvalAdapter --> StreamTokens
    end
```

Sources: [megatron/text_generation_utils.py:38-56](), [megatron/text_generation_utils.py:88-124](), [megatron/text_generation_utils.py:135-170](), [megatron/text_generation_utils.py:198-404]()

## Running Evaluations

To evaluate a trained model, GPT-NeoX provides the `run_eval_harness` function, which configures and executes evaluations on specified tasks.

### Evaluation Process Flow

```mermaid
sequenceDiagram
    participant User
    participant EvalHarness as "run_eval_harness()"
    participant Adapter as "EvalHarnessAdapter"
    participant Model as "GPT-NeoX Model"
    participant Tasks as "Evaluation Tasks"
    
    User->>EvalHarness: Call with model, tasks, parameters
    EvalHarness->>Adapter: Create adapter for model
    EvalHarness->>Tasks: Configure tasks
    loop For each task
        EvalHarness->>Tasks: Setup task
        Tasks->>Adapter: Request completions
        Adapter->>Model: Generate text
        Model-->>Adapter: Return generated text
        Adapter-->>Tasks: Return completions
        Tasks->>Tasks: Evaluate completions
    end
    Tasks-->>EvalHarness: Return results
    EvalHarness-->>User: Return evaluation metrics
```

Sources: [eval_tasks/__init__.py:15-15]()

## Supported Evaluation Tasks

The evaluation harness supports a wide range of standard NLP benchmarks and tasks, including:

1. **Language Understanding**:
   - GLUE benchmarks (SST-2, MNLI, etc.)
   - SuperGLUE benchmarks

2. **Knowledge and Reasoning**:
   - TruthfulQA
   - HellaSwag
   - PIQA
   - ARC (Easy and Challenge)
   - OpenBookQA

3. **Mathematical Reasoning**:
   - GSM8K
   - MATH

4. **Coding**:
   - HumanEval
   - MBPP

5. **Miscellaneous**:
   - LAMBADA
   - WinoGrande

## Text Generation Utilities

The evaluation system relies on text generation utilities that provide various methods for generating text from models. These utilities are essential for evaluation tasks that require model completions.

### Key Text Generation Functions

| Function | Description |
|----------|-------------|
| `stream_tokens()` | Iteratively generates tokens from a model given a context |
| `generate_samples_from_prompt()` | Generates completions from raw text prompts |
| `filter_logits()` | Applies sampling strategies (top-k, top-p, temperature) |
| `forward_model()` | Handles model forward pass, accounting for pipeline parallelism |
| `get_batch()` | Prepares input tensors for model inference |

Sources: [megatron/text_generation_utils.py:198-404](), [megatron/text_generation_utils.py:407-556](), [megatron/text_generation_utils.py:88-124](), [megatron/text_generation_utils.py:135-170](), [megatron/text_generation_utils.py:38-56]()

### Sampling Parameters

When evaluating models, you can configure various sampling parameters to control text generation:

```mermaid
flowchart TD
    subgraph "Sampling Parameters"
        Temperature["temperature: Controls randomness"]
        TopK["top_k: Limits to top k tokens"]
        TopP["top_p: Nucleus sampling threshold"]
        MaxTokens["maximum_tokens: Length limit"]
        EOS["eos_token_id: End token"]
    end
    
    subgraph "Generation Functions"
        GenSamples["generate_samples_from_prompt()"]
        StreamTokens["stream_tokens()"]
    end
    
    Temperature --> GenSamples
    TopK --> GenSamples
    TopP --> GenSamples
    MaxTokens --> GenSamples
    EOS --> GenSamples
    
    GenSamples --> StreamTokens
    Temperature --> StreamTokens
    TopK --> StreamTokens
    TopP --> StreamTokens
    MaxTokens --> StreamTokens
    EOS --> StreamTokens
```

Sources: [megatron/text_generation_utils.py:407-556](), [megatron/text_generation_utils.py:198-404]()

## Evaluation Output Format

The evaluation results are typically returned as a dictionary containing metrics for each evaluated task. The specific metrics depend on the task but commonly include:

- Accuracy
- F1 score
- Exact match
- Perplexity
- Task-specific metrics

For multi-task evaluations, results are aggregated and can include confidence intervals when bootstrap sampling is enabled.

## Example Evaluation Workflow

1. **Load a trained model**
2. **Configure evaluation parameters**
3. **Select evaluation tasks**
4. **Run the evaluation harness**
5. **Analyze results**

## Distributed Evaluation

GPT-NeoX supports distributed evaluation across multiple GPUs and nodes, leveraging the same parallelism strategies used during training.

```mermaid
flowchart TD
    subgraph "Distributed Evaluation"
        MP["Model Parallelism"]
        PP["Pipeline Parallelism"]
        DP["Data Parallelism"]
        
        MP --> Comm["Communication Primitives"]
        PP --> Comm
        DP --> Comm
    end
    
    subgraph "Evaluation Process"
        Init["initialize_megatron()"]
        EvalHarness["run_eval_harness()"]
        TextGen["Text Generation"]
        
        Init --> EvalHarness
        EvalHarness --> TextGen
    end
    
    Comm --> TextGen
```

Sources: [megatron/initialize.py:34-86](), [megatron/text_generation_utils.py:173-181](), [megatron/text_generation_utils.py:357-369]()

### Initialization for Evaluation

Before running evaluations in a distributed setting, the distributed environment must be properly initialized using `initialize_megatron()`.

```mermaid
sequenceDiagram
    participant User
    participant Init as "initialize_megatron()"
    participant MPU as "mpu (Model Parallel Utils)"
    participant DS as "DeepSpeed"
    
    User->>Init: Call with neox_args
    Init->>DS: Initialize distributed environment
    DS-->>Init: Return distributed info
    Init->>MPU: Set up model parallelism
    Init->>MPU: Configure random seeds
    Init-->>User: Return finalization function
```

Sources: [megatron/initialize.py:34-86](), [megatron/initialize.py:121-194]()

## Precomputing Logits for Evaluation

For certain evaluation scenarios, GPT-NeoX provides functionality to precompute logits from datasets, which can speed up subsequent evaluations.

```mermaid
flowchart TD
    subgraph "Precompute Logits Process"
        PrecomputeLogits["precompute_logits()"]
        GetDataset["make_dataset()"]
        ForwardPass["forward_model()"]
        SaveLogits["make_builder()"]
        
        PrecomputeLogits --> GetDataset
        GetDataset --> ForwardPass
        ForwardPass --> SaveLogits
    end
    
    subgraph "Data Flow"
        Dataset["Dataset Files"]
        Model["GPT-NeoX Model"]
        OutputFiles["Precomputed Logits Files"]
        
        Dataset --> GetDataset
        Model --> ForwardPass
        SaveLogits --> OutputFiles
    end
```

Sources: [megatron/text_generation_utils.py:831-1000]()

## Best Practices for Evaluation

1. **Use appropriate sampling parameters** for the task at hand
2. **Evaluate on multiple tasks** to get a comprehensive view of model capabilities
3. **Use few-shot examples** when appropriate to improve performance on complex tasks
4. **Run multiple bootstrap iterations** for more reliable confidence intervals
5. **Compare against baseline models** to contextualize results

## Conclusion

The evaluation system in GPT-NeoX provides a comprehensive framework for assessing model performance across a wide range of tasks. By leveraging the text generation utilities and evaluation harness adapter, users can easily evaluate their trained models and compare them against established benchmarks.

For more information about testing the codebase itself, see [Testing Framework](#8.1), and for details on text generation capabilities, see [Text Generation](#7).