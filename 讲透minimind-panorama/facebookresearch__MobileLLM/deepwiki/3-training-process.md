<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/MobileLLM · page 3 Training Process · fetched 2026-11-26 -->

# Training Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document explains the training pipeline for MobileLLM models, covering data preparation, distributed training execution, and resource requirements. For information about model architecture, see [System Architecture](#2), and for evaluation details, see [Evaluation System](#4).

## Overview

MobileLLM uses a distributed training approach optimized for training sub-billion parameter language models on large text corpora. The training process follows a three-step workflow: setting up requirements, preprocessing data, and executing the distributed training script. The system scales from small 125M parameter models to larger 1.5B parameter models, with training duration and resource requirements scaling proportionally with model size.

```mermaid
flowchart LR
    A["Raw Text Data"] --> B["Tokenization"]
    B --> C["JSONL Format Conversion"]
    C --> D["Node Distribution"]
    
    subgraph "Training Execution"
        direction TB
        E["pretrain.sh"] --> F["torchrun"]
        F --> G["Distributed Training"]
        G --> H["Model Checkpoints"]
    end
    
    D --> E
```

Sources: [README.md:31-48]()</file>

## Requirements and Prerequisites

Before beginning the training process, ensure the following requirements are met:

- Python 3.9 or higher
- PyTorch 2.0 or higher
- Dependencies installed via `pip install -r requirement.txt`

The training infrastructure is designed to work with multi-node setups, with each node consisting of 8 GPUs (typically NVIDIA A100s). For optimal performance, high-speed interconnects between nodes are recommended.

Sources: [README.md:27-29]()</file>

## Data Preparation

Data preparation is a critical step that significantly impacts training quality and efficiency. The MobileLLM training pipeline expects data in a specific format and organization.

### Data Format

Training data must be organized in a structured directory format that facilitates distributed loading across multiple nodes:

```
- basepath/
  - 1/
    - xxx.jsonl
  - 2/
    - xxx.jsonl
  - ...
  - #nodes/
    - xxx.jsonl
```

Each JSONL file contains lines with token sequences formatted as key-value pairs:

```json
{"token_ids": [1, 2, 3, 4, ...]}
```

### Data Processing

The MobileLLM training system is compatible with the data processing pipeline from the amber-data-prep repository. The workflow involves:

1. Tokenizing raw text using the model's tokenizer
2. Converting tokenized sequences into JSONL format
3. Distributing these files across all training nodes

```mermaid
graph TD
    A["Raw Text Corpus"] --> B["Tokenization"]
    B --> C["Sequence Creation"]
    C --> D["JSONL Conversion"]
    
    subgraph "Node Distribution"
        direction TB
        E["Node 1 Data"] 
        F["Node 2 Data"]
        G["..."]
        H["Node N Data"]
    end
    
    D --> E & F & G & H
```

Sources: [README.md:31-44]()</file>

## Distributed Training Architecture

MobileLLM uses a distributed data-parallel training approach to scale training across multiple nodes and GPUs. This architecture enables efficient training of models on large datasets.

### Training Components

```mermaid
flowchart TD
    subgraph "Node 1"
        A1["GPU 1"] --- A2["GPU 2"] --- A3["..."] --- A4["GPU 8"]
    end
    
    subgraph "Node 2"
        B1["GPU 1"] --- B2["GPU 2"] --- B3["..."] --- B4["GPU 8"]
    end
    
    subgraph "Node N"
        C1["GPU 1"] --- C2["GPU 2"] --- C3["..."] --- C4["GPU 8"]
    end
    
    D["Parameter Server / All-Reduce"] --- Node1 & Node2 & NodeN
    
    E["pretrain.sh Script"] --> F["torchrun Launcher"]
    F --> A1 & B1 & C1
    
    A4 & B4 & C4 --> G["Model Checkpoints"]
```

The distributed training architecture relies on:

1. **pretrain.sh**: The primary entry point that initializes the distributed training
2. **torchrun**: PyTorch's launcher for distributed training
3. **Data parallelism**: Each GPU processes a unique subset of data while maintaining synchronized model parameters
4. **Gradient synchronization**: After each batch, gradients are synchronized across all GPUs

Sources: [README.md:47-52]()</file>

## Training Execution

### Configuration

The training process is launched via the `pretrain.sh` script, which configures the distributed training parameters and initializes the training run. Key configuration parameters include:

- `--nnodes`: Number of nodes to use for training
- `--train_data_local_path`: Path to the preprocessed training data
- `--input_model_filename`: Path to the model configuration (e.g., `./configs/{model_size}/`)
- Learning rate: Scales linearly with batch size and number of nodes

### Running Training

To execute training:

1. Edit the `pretrain.sh` script to specify the data path and model configuration
2. Run the script: `bash pretrain.sh`

The script uses `torchrun` to launch the distributed training process across all specified nodes and GPUs.

```mermaid
graph TD
    A["pretrain.sh"] --> B["Configure Distributed Parameters"]
    B --> C["Set Data Paths and Model Config"]
    C --> D["torchrun Launch"]
    
    D --> E["Initialize Distributed Process Groups"]
    E --> F["Load Model Configuration"]
    F --> G["Initialize Model Parameters"]
    G --> H["Load Data Shards"]
    
    subgraph "Training Loop"
        I["Forward Pass"] --> J["Calculate Loss"]
        J --> K["Backward Pass"]
        K --> L["Synchronize Gradients"]
        L --> M["Update Parameters"]
        M --> I
    end
    
    H --> I
    M --> N["Save Checkpoints"]
```

### Learning Rate Scaling

The learning rate scales linearly with the total batch size and number of nodes. When increasing the number of nodes or batch size, you should proportionally increase the learning rate to maintain effective training dynamics.

Sources: [README.md:47-52]()</file>

## Resource Requirements and Training Costs

Training MobileLLM models requires substantial computational resources. The training duration increases with model size, as shown in the following table for training on 1 trillion tokens using 32 NVIDIA A100 80G GPUs:

| Model Size | Training Duration |
|------------|-------------------|
| 125M       | ~3 days           |
| 350M       | ~6 days           |
| 600M       | ~8 days           |
| 1B         | ~12 days          |
| 1.5B       | ~18 days          |

```mermaid
graph LR
    subgraph "Model Size vs. Training Time (32 A100s)"
        A["125M: 3 days"] --> B["350M: 6 days"]
        B --> C["600M: 8 days"]
        C --> D["1B: 12 days"]
        D --> E["1.5B: 18 days"]
    end
```

### Hardware Recommendations

For optimal training efficiency:
- NVIDIA A100 GPUs (80GB preferred for larger models)
- High-bandwidth inter-node connection (InfiniBand preferred)
- Sufficient system memory to support data loading and caching

Smaller models can be trained with less resources, but training time will increase proportionally.

Sources: [README.md:58-62]()</file>

## Model Configurations

Each model size has specific configurations stored in the `configs/{model_size}/` directory. These configurations define the model architecture, including:

- Number of layers
- Hidden dimension size
- Number of attention heads
- Activation functions (SwiGLU)
- Tokenizer configuration

During training, these configurations are loaded from the path specified in the `--input_model_filename` parameter.

Sources: [README.md:51-52]()</file>

## Best Practices and Recommendations

1. **Data Quality**: Ensure training data is high quality and diverse for better generalization
2. **Node Distribution**: Verify even distribution of data across all nodes
3. **Checkpoint Frequency**: Save checkpoints regularly to resume training if interrupted
4. **Batch Size**: Adjust batch size based on available GPU memory
5. **Learning Rate Scaling**: Scale learning rate proportionally with batch size and number of nodes

---

