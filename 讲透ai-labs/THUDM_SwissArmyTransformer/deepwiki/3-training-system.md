<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/SwissArmyTransformer · page 3 Training System · fetched 2026-11-19 -->

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cogview/scripts/large_scale_select.sh](examples/cogview/scripts/large_scale_select.sh)
- [examples/cogview/scripts/pretrain_multiple_nodes.sh](examples/cogview/scripts/pretrain_multiple_nodes.sh)
- [sat/arguments.py](sat/arguments.py)
- [sat/helpers.py](sat/helpers.py)
- [sat/model/base_model.py](sat/model/base_model.py)
- [sat/model/finetune/lora2.py](sat/model/finetune/lora2.py)
- [sat/model/transformer.py](sat/model/transformer.py)
- [sat/training/deepspeed_training.py](sat/training/deepspeed_training.py)
- [sat/training/model_io.py](sat/training/model_io.py)
- [sat/training/utils.py](sat/training/utils.py)
- [sat/transformer_defaults.py](sat/transformer_defaults.py)

</details>



This page documents the training system within the SwissArmyTransformer (SAT) framework. It covers the distributed training pipeline, integration with DeepSpeed, data loading and processing, optimizer configuration, and checkpoint management. For information about the core model architecture, see [Core Architecture](#2).

## Overview of the Training Pipeline

The training system in SAT is built around a centralized training pipeline that integrates with DeepSpeed for efficient distributed training. The system is designed to handle large language models and other transformer architectures with support for various optimization techniques.

```mermaid
flowchart TD
    subgraph "Training Pipeline Overview"
        A["training_main()"] --> B["Setup Environment"]
        B --> C["Data Setup"]
        C --> D["Model/Optimizer Setup"]
        D --> E["Training Loop"]
        E --> F["Checkpointing"]
        
        C --> |"make_loaders()"| C1["Training Data"]
        C --> |"make_loaders()"| C2["Validation Data"]
        C --> |"make_loaders()"| C3["Test Data"]
        
        E --> |"train()"| E1["Forward Step"]
        E --> |"train()"| E2["Backward Step"]
        E --> |"train()"| E3["Optimizer Step"]
        E --> |"train()"| E4["LR Scheduling"]
        
        E --> |"evaluate_and_print_results()"| G["Evaluation"]
    end
```

Sources: [sat/training/deepspeed_training.py:49-175](). [sat/data_utils/__init__.py]()

## Entry Point: `training_main`

The central entry point for the training system is the `training_main` function, which orchestrates the entire training process. It accepts various hooks that customize different aspects of training.

```mermaid
flowchart LR
    subgraph "training_main Function"
        A["training_main()"] --> B["Register hooks"]
        B --> C["Initialize timers"]
        C --> D["Setup experiment name"]
        D --> E["Create data loaders"]
        E --> F["Build model"]
        F --> G["Load checkpoint (if provided)"]
        G --> H["Initialize model hook"]
        
        H --> I["Setup model & optimizer"]
        I --> J["Initialize LR scheduler"]
        J --> K["Setup logging & wandb"]
        
        K --> L["Training loop"]
        L --> M["Final checkpoint save"]
        M --> N["Final testing"]
    end
```

Sources: [sat/training/deepspeed_training.py:49-175]()

The `training_main` function accepts several key hooks that allow for customization:

| Hook Name | Purpose |
|-----------|---------|
| `forward_step_function` | Customizes the forward pass logic |
| `create_dataset_function` | Creates dataset for training/evaluation |
| `handle_metrics_function` | Processes and formats metrics |
| `init_function` | Performs additional initialization |
| `forward_step_eval` | Customizes evaluation forward pass (optional) |

Sources: [sat/training/deepspeed_training.py:49-57]()

## Model and Optimizer Configuration

The training system sets up the model and optimizer with careful attention to distributed training requirements.

```mermaid
flowchart TD
    subgraph "Model & Optimizer Setup"
        A["setup_model_untrainable_params_and_optimizer()"] --> B["Mark trainable parameters"]
        B --> C["Create parameter groups"]
        C --> D["Sync parameters across ranks"]
        
        D --> E{"DeepSpeed enabled?"}
        E -->|"Yes"| F["Initialize DeepSpeed"]
        F --> G["DeepSpeed creates optimizer"]
        F --> H["DeepSpeed handles model parallelism"]
        
        E -->|"No"| I["Error: Only DeepSpeed supported"]
    end
```

Sources: [sat/training/deepspeed_training.py:178-241]()

### Parameter Groups and Weight Decay

SAT carefully manages parameter groups to apply weight decay selectively:

```mermaid
flowchart TD
    subgraph "Parameter Group Organization"
        A["get_optimizer_param_groups()"] --> B["get_params_for_weight_decay_optimization()"]
        
        B --> C["Create weight_decay_params dict"]
        B --> D["Create no_weight_decay_params dict"]
        
        C --> E["Group parameters by LR scale"]
        D --> F["Group parameters by LR scale"]
        
        E --> G["Add model_parallel attribute"]
        F --> G
    end
```

Sources: [sat/training/deepspeed_training.py:244-296]()

The system automatically excludes certain types of parameters from weight decay:
- LayerNorm weights and biases
- Bias parameters
- Parameters explicitly marked with `no_weight_decay`

Sources: [sat/transformer_defaults.py:334-336](), [sat/training/deepspeed_training.py:252-276]()

## Learning Rate Scheduling

SAT implements flexible learning rate scheduling using the `AnnealingLR` class:

```mermaid
flowchart TD
    subgraph "Learning Rate Scheduling"
        A["get_learning_rate_scheduler()"] --> B["Determine iterations"]
        B --> C["Setup auto-warmup"]
        C --> D["Create AnnealingLR scheduler"]
        
        D --> E["Supports multiple decay styles"]
        E --> E1["constant"]
        E --> E2["linear"]
        E --> E3["cosine"]
        E --> E4["exponential"]
    end
```

Sources: [sat/training/deepspeed_training.py:299-327](), [sat/training/learning_rates.py]()

## Training Loop

The main training loop is implemented in the `train` function, which iterates through batches and updates the model.

```mermaid
flowchart TD
    subgraph "Training Loop Process"
        A["train()"] --> B["Create data iterators"]
        B --> C["Set model to training mode"]
        C --> D["Initialize loss tracking"]
        D --> E["Start timers"]
        
        E --> F["Main iteration loop"]
        F --> |"Each iteration"| G["train_step()"]
        G --> G1["Forward step"]
        G1 --> G2["Backward step"]
        G2 --> G3["Optimizer step"]
        G3 --> G4["LR scheduler step"]
        
        F --> H["Log metrics"]
        F --> I["Checkpoint if needed"]
        F --> J["Evaluate if needed"]
    end
```

Sources: [sat/training/deepspeed_training.py:330-429]()

### Single Training Step

Each training step follows a careful sequence to ensure correct distributed operations:

```mermaid
flowchart TD
    subgraph "Single Training Step"
        A["train_step()"] --> B["Forward pass"]
        B --> |"Custom forward_step function"| C["Calculate loss"]
        C --> D["All-reduce loss & metrics"]
        D --> E["Check for NaN/Inf values"]
        
        E --> F["Backward pass"]
        F --> G["DeepSpeed backward"]
        
        G --> H["Update parameters"]
        H --> I{"Gradient accumulation boundary?"}
        I -->|"Yes"| J["DeepSpeed optimizer step"]
        J --> K["LR scheduler step"]
        I -->|"No"| L["Continue accumulating"]
    end
```

Sources: [sat/training/deepspeed_training.py:432-529]()

## Evaluation Process

The training system includes a robust evaluation process to track model performance:

```mermaid
flowchart TD
    subgraph "Evaluation Process"
        A["evaluate()"] --> B["Set model to eval mode"]
        B --> C["Initialize tracking variables"]
        
        C --> D["Iterate through eval_iters"]
        D --> E["Run forward_step_eval"]
        E --> F["Handle activation checkpointing"]
        F --> G["Gather metrics across ranks"]
        
        G --> H["Process & handle metrics"]
        H --> I["Return processed metrics"]
    end
```

Sources: [sat/training/deepspeed_training.py:548-622]()

The evaluation results are printed and optionally logged to TensorBoard and Weights & Biases (wandb):

```mermaid
flowchart LR
    subgraph "Metrics Reporting"
        A["report_evaluate_metrics()"] --> B["Format metrics string"]
        B --> C["Print formatted metrics"]
        
        C --> D{"TensorBoard available?"}
        D -->|"Yes"| E["Log metrics to TensorBoard"]
        
        C --> F{"wandb enabled?"}
        F -->|"Yes"| G["Log metrics to wandb"]
    end
```

Sources: [sat/training/deepspeed_training.py:624-687]()

## DeepSpeed Integration

SAT relies heavily on DeepSpeed for efficient distributed training. The integration provides several key benefits:

```mermaid
flowchart TD
    subgraph "DeepSpeed Integration"
        A["DeepSpeed Features"] --> B["Model Parallelism"]
        A --> C["Zero Redundancy Optimizer (ZeRO)"]
        A --> D["Mixed Precision Training"]
        A --> E["Gradient Accumulation"]
        A --> F["Activation Checkpointing"]
        
        C --> C1["Stage 1: Optimizer State Partitioning"]
        C --> C2["Stage 2: Gradient Partitioning"]
        C --> C3["Stage 3: Parameter Partitioning"]
        
        E --> E1["Effective batch size increase"]
        F --> F1["Memory savings for large models"]
    end
```

Sources: [sat/training/deepspeed_training.py:49-175](), [sat/arguments.py:405-457]()

### DeepSpeed Configuration

SAT provides default DeepSpeed configurations that can be overridden:

```mermaid
flowchart LR
    subgraph "DeepSpeed Configuration Process"
        A["Arguments Processing"] --> B["Check for custom config"]
        B -->|"Not specified"| C["Use default Zero-N config"]
        B -->|"Specified"| D["Use custom config"]
        
        C --> E["Override with args values"]
        D --> F["Override args with config values"]
        
        E --> G["Final DeepSpeed config"]
        F --> G
    end
```

Sources: [sat/arguments.py:399-457]()

The DeepSpeed configuration includes parameters for precision (FP16/BF16), batch size, gradient accumulation, optimizer settings, and ZeRO stage configuration.

## Checkpoint Management

SAT provides a robust checkpoint system for saving and loading model states:

```mermaid
flowchart TD
    subgraph "Checkpoint System"
        A["save_checkpoint()"] --> B{"DeepSpeed enabled?"}
        B -->|"Yes"| C["save_ds_checkpoint()"]
        B -->|"No (inference)"| D["Basic torch.save"]
        
        C --> E["Save model state"]
        C --> F["Save optimizer state"]
        C --> G["Save LR scheduler"]
        C --> H["Save RNG states"]
        
        A --> I["Update latest tracker"]
        A --> J["Save model_config.json"]
        
        K["load_checkpoint()"] --> L["Get checkpoint iteration"]
        L --> M["Load state dict"]
        M --> N["Load model weights"]
        N --> O["Check missing/unexpected keys"]
        O --> P["Handle RNG states"]
    end
```

Sources: [sat/training/model_io.py:159-355]()

For ZeRO Stage 3, special handling is required for saving and loading sharded parameters:

```mermaid
flowchart TD
    subgraph "ZeRO-3 Checkpoint Handling"
        A["save_ds_checkpoint_no_optim()"] --> B{"ZeRO stage 3?"}
        B -->|"Yes"| C["Use zero3_state_dict()"]
        B -->|"No"| D["Regular DeepSpeed save"]
        
        C --> E["Handle partitioned parameters"]
        E --> F["Save wrapped state dict"]
        
        G["load_checkpoint()"] --> H["Handle zero3 loading"]
        H --> I["Specialized parameter loading"]
    end
```

Sources: [sat/training/model_io.py:177-258](), [sat/training/model_io.py:357-617]()

## Command Line Arguments

The training system uses a comprehensive argument parser to configure training:

```mermaid
flowchart TD
    subgraph "Training Arguments System"
        A["get_args()"] --> B["Parse training arguments"]
        B --> C["Adjust vocab size"]
        C --> D["Setup DeepSpeed config"]
        D --> E{"Override config?"}
        E -->|"Yes"| F["Config overrides args"]
        E -->|"No"| G["Args override config"]
        
        G --> H["Initialize distributed"]
        H --> I["Set random seed"]
    end
```

Sources: [sat/arguments.py:101-465]()

Key training arguments include:

| Argument | Purpose |
|----------|---------|
| `--train-iters` | Total training iterations |
| `--batch-size` | Per-GPU batch size |
| `--lr` | Initial learning rate |
| `--mode` | Training mode (pretrain/finetune/inference) |
| `--gradient-accumulation-steps` | Steps before optimizer update |
| `--fp16`/`--bf16` | Enable mixed precision training |
| `--zero-stage` | DeepSpeed ZeRO optimization level |
| `--checkpoint-activations` | Enable activation checkpointing |
| `--warmup` | LR warmup percentage |
| `--weight-decay` | L2 regularization coefficient |
| `--lr-decay-style` | Learning rate schedule type |

Sources: [sat/arguments.py:101-457]()

## Data Loading Pipeline

The training system interfaces with SAT's data loading pipeline through the `make_loaders` function. For detailed information about the data loading system, see [Data Loading Pipeline](#3.1).

```mermaid
flowchart LR
    subgraph "Data Pipeline Integration"
        A["training_main()"] --> B["make_loaders()"]
        B --> C["Create train_data loader"]
        B --> D["Create val_data loader"]
        B --> E["Create test_data loader"]
        
        C --> F["Configure batch sampler"]
        F --> G["Support resumable training"]
        
        H["train()"] --> I["Get data from iterators"]
        I --> J["Process in forward_step"]
    end
```

Sources: [sat/training/deepspeed_training.py:73-79](), [sat/data_utils/__init__.py]()

## Fine-tuning Support

The training system supports efficient fine-tuning through parameter-efficient techniques:

```mermaid
flowchart TD
    subgraph "Fine-tuning Support"
        A["load_checkpoint()"] --> B["Check for missing keys"]
        B --> C{"Mode == finetune?"}
        C -->|"Yes"| D["Reset iteration to 0"]
        C -->|"No"| E["Continue from checkpoint iter"]
        
        F["Missing parameters check"] --> G{"Mixin parameters?"}
        G -->|"Yes"| H["Initialize mixins"]
        G -->|"No"| I["Verify parameters are supported"]
    end
```

Sources: [sat/training/model_io.py:260-348](), [sat/model/finetune/lora2.py:174-248]()

## Distributed Training Setup

SAT provides utilities for distributed training initialization:

```mermaid
flowchart TD
    subgraph "Distributed Training Setup"
        A["initialize_distributed()"] --> B{"torch.distributed initialized?"}
        B -->|"Yes"| C["Check model parallel consistency"]
        B -->|"No"| D["Set CUDA device"]
        
        D --> E["Setup process group"]
        E --> F["Initialize model parallel"]
        F --> G["Initialize DeepSpeed distributed"]
        G --> H["Configure activation checkpointing"]
    end
```

Sources: [sat/arguments.py:504-558]()

## Usage Example

A typical training script using SAT's training system looks like this:

```python
# Define custom forward_step_function
def forward_step(data_iterator, model, args, timers):
    """Forward step."""
    # Get the batch.
    inputs = get_batch(data_iterator, args, timers)
    # Forward model.
    output = model(**inputs)
    # Return loss and metrics
    return output['loss'], output['metrics']

# Define dataset creation function
def create_dataset_function(path, args):
    """Create dataset."""
    # Return your dataset implementation
    return MyDataset(path, args)

# Call the training system
import torch.distributed as dist
from sat.training.deepspeed_training import training_main
from sat.model.official import BertModel

if __name__ == "__main__":
    # Initialize distributed
    dist.init_process_group("nccl")
    
    # Train the model
    training_main(
        args=args,
        model_cls=BertModel,
        forward_step_function=forward_step,
        create_dataset_function=create_dataset_function
    )
```

Sources: [sat/training/deepspeed_training.py:49-175](), [examples/cogview/scripts/pretrain_multiple_nodes.sh:51-53]()

## Integration with Model System

The training system is designed to work with SAT's model architecture, particularly integrating with the base model and mixin system:

```mermaid
flowchart TD
    subgraph "Training and Model Integration"
        A["training_main()"] --> B["get_model()"]
        B --> C["BaseModel constructor"]
        C --> D["Initialize BaseTransformer"]
        D --> E["Setup hooks system"]
        
        F["Mixins & Custom Models"] --> G["Add custom forward steps"]
        G --> H["Override hooks in transformer"]
        
        F --> I["Customize training behavior"]
        I --> J["Parameter-efficient fine-tuning"]
    end
```

Sources: [sat/training/deepspeed_training.py:81-94](), [sat/model/base_model.py:79-175]()

## Conclusion

The training system in SwissArmyTransformer provides a complete solution for training transformer models with distributed computing support. It integrates tightly with DeepSpeed to enable training of large models efficiently across multiple GPUs and nodes. The system's flexibility allows for customization of various training aspects through hooks, while providing sensible defaults for common use cases.

---

