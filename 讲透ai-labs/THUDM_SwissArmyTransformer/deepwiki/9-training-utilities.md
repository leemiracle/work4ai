<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/SwissArmyTransformer · page 9 Training Utilities · fetched 2026-11-19 -->

# Training Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cogview/scripts/large_scale_select.sh](examples/cogview/scripts/large_scale_select.sh)
- [examples/cogview/scripts/pretrain_multiple_nodes.sh](examples/cogview/scripts/pretrain_multiple_nodes.sh)
- [tutorials/inference.md](tutorials/inference.md)
- [tutorials/training.md](tutorials/training.md)

</details>



## Purpose and Overview

This page documents the training utilities provided by the SwissArmyTransformer (SAT) framework. These utilities are designed to streamline the process of training transformer models by providing flexible APIs for dataset loading, training loops, forward/backward passes, and model saving/loading. For information about the overall training system architecture, see [Training System](#3), and for specifics about the data loading pipeline, see [Data Loading Pipeline](#3.1).

The training utilities in SAT are built to:
- Support both pretraining and fine-tuning of various model architectures
- Integrate with DeepSpeed for efficient distributed training
- Provide customizable training loops through function injection
- Handle dataset processing, distribution, and caching
- Simplify hyperparameter management and checkpoint handling

Sources: [tutorials/training.md:1-17]()

## Training API Overview

The core of SAT's training utilities is the `training_main()` function, which provides a simple yet powerful API for training any PyTorch model. 

```mermaid
flowchart TD
    subgraph "SAT Training API"
        A["get_args()"] --> B["training_main()"]
        B --> C["model_cls"]
        B --> D["forward_step_function"]
        B --> E["create_dataset_function"]
        B --> F["handle_metrics_function"]
        B --> G["init_function"]
        
        C --> C1["BaseModel or PyTorch model"]
        D --> D1["Custom forward computation"]
        E --> E1["Dataset creation and processing"]
        F --> F1["Metrics handling during evaluation"]
        G --> G1["Model initialization hook"]
    end
```

The `training_main()` function requires the following parameters:
- `model_cls`: A PyTorch module class or instance to be trained
- `forward_step_function`: A function that handles a single forward step
- `create_dataset_function`: A function that creates and returns a PyTorch dataset
- `handle_metrics_function` (optional): For custom metrics processing during evaluation
- `init_function` (optional): A hook for model modifications just before training starts

Sources: [tutorials/training.md:3-27]()

## Dataset Handling

The training utilities provide flexible mechanisms for handling datasets during training.

```mermaid
flowchart LR
    subgraph "Dataset Handling Flow"
        A["create_dataset_function"] --> B{"Dataset Source"}
        B --> C["Custom Dataset"]
        B --> D["Hugging Face Dataset"]
        
        C --> E["torch.utils.data.Dataset"]
        D --> F["load_hf_dataset()"]
        F --> E
        
        E --> G["SAT Data Processing"]
        G --> H["Dataset Splitting"]
        G --> I["Worker Distribution"]
        G --> J["Shuffling"]
        G --> K["Duplication to match train_iters"]
    end
```

Key dataset handling features:
- The `create_dataset_function` takes `path` and `args` parameters
- Returns a standard PyTorch dataset object
- SAT automatically handles:
  - Splitting the dataset across workers
  - Random shuffling without storing large mapping lists
  - Dataset duplication to ensure enough data for the specified training iterations
- Dataset splitting with `--split` argument (e.g., `--split 95,5,5` splits into 95% train, 5% valid, 5% test)
- Hugging Face dataset integration via `load_hf_dataset()` with built-in caching

Sources: [tutorials/training.md:31-45]()

## Forward Step Customization

The forward step function is a crucial customization point that defines how the model processes data and computes losses during training.

```mermaid
flowchart TD
    subgraph "Forward Step Process"
        A["data_iterator.next()"] --> B["Raw Inputs"]
        B --> C["Input Processing"]
        C --> D["model(inputs)"]
        D --> E["Model Outputs"]
        E --> F["Loss Computation"]
        F --> G["Metrics Calculation"]
        
        H["forward_step_function"] --> B
        H --> C
        H --> D
        H --> F
        H --> G
        
        F --> I["return loss, metrics_dict"]
    end
```

A typical forward step function:
1. Retrieves the next batch from the data iterator
2. Processes inputs (e.g., converts to fp16 if needed)
3. Passes inputs to the model
4. Computes loss from model outputs
5. Calculates additional metrics
6. Returns the loss and a dictionary of metrics

The function signature is: `forward_step(data_iterator, model, args, timers)`

Sources: [tutorials/training.md:47-74]()

## Hyperparameter Management

SAT provides extensive hyperparameter management utilities for controlling various aspects of the training process.

| Category | Key Hyperparameters | Description |
|----------|---------------------|-------------|
| Training Loop | `--train-iters` | Total number of training iterations |
| | `--eval-interval` | Frequency of evaluation |
| | `--save-interval` | Frequency of checkpoint saving |
| Optimization | `--lr` | Learning rate |
| | `--warmup` | Warmup ratio for learning rate |
| | `--lr-decay-style` | Style of learning rate decay (e.g., cosine) |
| Batch Processing | `--batch-size` | Batch size per GPU |
| | `--gradient-accumulation-steps` | Number of steps for gradient accumulation |
| Resource Management | `--fp16` | Enable mixed precision training |
| | `--checkpoint-activations` | Enable activation checkpointing to save memory |
| | `--zero-stage` | DeepSpeed ZeRO optimization stage |
| Distributed Training | `--model-parallel-size` | Degree of model parallelism |
| | `--distributed-backend` | Backend for distributed communication (e.g., nccl) |

These hyperparameters can be specified via command-line arguments and are managed by the `get_args()` function.

Sources: [tutorials/training.md:77-81](), [examples/cogview/scripts/pretrain_multiple_nodes.sh:20-43]()

## Model Checkpoints

SAT provides utilities for saving and loading model checkpoints during training.

```mermaid
flowchart TD
    subgraph "Checkpoint Management"
        A["training_main()"] --> B["Training Loop"]
        B --> C{"args.save_interval iterations?"}
        C -->|Yes| D["Save Checkpoint"]
        D --> E["Model State Dict"]
        E --> F["Disk Storage at args.save path"]
        
        G["Model.from_pretrained()"] --> H["Load Checkpoint"]
        H --> I["Create Model Instance"]
        I --> J["Load State Dict"]
        J --> K["Ready for Inference/Fine-tuning"]
    end
```

Key checkpoint features:
- Controlled by `--save-interval` (iterations between saves) and `--save` (directory path)
- Checkpoints store model weights but not optimizer states (to save disk space)
- Loading pretrained models is done via `ModelClass.from_pretrained(name, args, url=None, home_path=None)`
- The framework supports both pretraining from scratch and fine-tuning from existing checkpoints

Sources: [tutorials/training.md:83-93]()

## DeepSpeed Integration

SAT seamlessly integrates with DeepSpeed for efficient distributed training across multiple GPUs and nodes.

```mermaid
flowchart LR
    subgraph "DeepSpeed Integration"
        A["training_main()"] --> B["DeepSpeed Engine"]
        B --> C["ZeRO Optimization"]
        B --> D["Mixed Precision Training"]
        B --> E["Gradient Accumulation"]
        B --> F["Model Parallelism"]
        B --> G["Distributed Training"]
        
        H["DeepSpeed Config JSON"] --> B
        I["Command Line Args"] --> B
    end
```

To enable DeepSpeed:
1. Add `--deepspeed` flag to command line arguments
2. Specify DeepSpeed configuration with `--deepspeed_config [config_file.json]`
3. Set relevant parameters like `--zero-stage`, `--fp16`, etc.

Key DeepSpeed features utilized by SAT:
- ZeRO optimizer for memory-efficient distributed training
- Mixed precision training with FP16
- Gradient accumulation across multiple steps
- Efficient communication through NCCL backend
- Activation checkpointing to save GPU memory

Sources: [examples/cogview/scripts/pretrain_multiple_nodes.sh:44-48](), [examples/cogview/scripts/pretrain_multiple_nodes.sh:1-17]()

## Training Script Examples

SAT provides example training scripts that demonstrate how to use the training utilities in practice. Here are some common patterns:

### Multi-Node Pretraining

```mermaid
flowchart TD
    subgraph "Multi-Node Training Process"
        A["Script Configuration"] --> B["Set Environment Variables"]
        B --> C["Define Model Parameters"]
        C --> D["Define Training Parameters"]
        D --> E["Create DeepSpeed Config"]
        E --> F["Launch with deepspeed Command"]
        F --> G["Execute training_main()"]
    end
```

Example script components:
- Environment configuration (`NCCL_DEBUG`, `NCCL_IB_DISABLE`, etc.)
- Node/GPU configuration (number of workers, GPUs per worker)
- Model configuration (layers, hidden size, attention heads)
- Training parameters (sequence length, learning rate, warmup, batch size)
- DeepSpeed configuration (ZeRO stage, optimization settings)
- Launch command using `deepspeed --num_nodes X --num_gpus Y --hostfile [path]`

Sources: [examples/cogview/scripts/pretrain_multiple_nodes.sh:1-56]()

### Inference Scripts

While focused on training, the utilities also support inference mode with appropriate configuration:

```mermaid
flowchart TD
    subgraph "Inference Process"
        A["Load Pretrained Model"] --> B["Set Inference Mode"]
        B --> C["Configure Sampling Parameters"]
        C --> D["Define Input Source"]
        D --> E["Execute Inference"]
        E --> F["Save Results"]
    end
```

Key inference parameters:
- `--mode inference` to set inference mode
- Model loading from checkpoint path
- Sampling parameters (temperature, top_k)
- Batch size configuration
- Input/output path specification

Sources: [examples/cogview/scripts/large_scale_select.sh:26-46]()

## Integration with the Overall Training System

The training utilities are a key component of SAT's overall training system, providing the interface between the high-level training logic and the low-level model operations.

```mermaid
flowchart TD
    subgraph "SAT Training System Integration"
        A["Command Line Arguments"] --> B["get_args()"]
        B --> C["training_main()"]
        
        C --> D["initialize_distributed()"]
        C --> E["get_model()"]
        C --> F["make_loaders()"]
        C --> G["Training Loop"]
        
        E --> E1["BaseModel"]
        E --> E2["Model Mixins"]
        E --> E3["Load Checkpoint"]
        
        F --> F1["create_dataset_function"]
        F --> F2["DataLoader Distribution"]
        
        G --> G1["forward_step()"]
        G --> G2["backward_step()"]
        G --> G3["optimization"]
        G --> G4["evaluation"]
        G --> G5["save_checkpoint()"]
        
        H["DeepSpeed"] --> C
        H --> G1
        H --> G2
        H --> G3
    end
```

The training utilities integrate with:
- The BaseModel system and model mixins ([Core Architecture](#2))
- The data loading pipeline ([Data Loading Pipeline](#3.1))
- The model parallelism system ([Model Parallelism](#2.1))
- DeepSpeed for distributed training optimization
- Resource management for model loading/saving ([Resource Management](#2.2))

Sources: [tutorials/training.md:1-93]()

This comprehensive set of training utilities makes SAT a powerful and flexible framework for training transformer models across diverse scenarios, from single-GPU fine-tuning to large-scale distributed pretraining.