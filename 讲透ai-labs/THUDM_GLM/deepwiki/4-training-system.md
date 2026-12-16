<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/GLM · page 4 Training System · fetched 2026-11-19 -->

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [model/__init__.py](model/__init__.py)
- [model/downstream.py](model/downstream.py)
- [pretrain_glm.py](pretrain_glm.py)
- [requirements.txt](requirements.txt)
- [scripts/ds_pretrain_nvidia.sh](scripts/ds_pretrain_nvidia.sh)
- [tasks/eval_utils.py](tasks/eval_utils.py)
- [train_utils.py](train_utils.py)
- [utils.py](utils.py)

</details>



## Purpose and Scope

This document describes the GLM training system which enables efficient pretraining and optimization of General Language Models. The system is designed for distributed training across multiple GPUs with support for model parallelism, data parallelism, and mixed precision training. 

For information about fine-tuning specific tasks, see [Fine-tuning System](#5).
For information about the data processing pipeline, see [Data Processing Pipeline](#3).

## Overview

The GLM training system provides a comprehensive framework for large-scale language model training with the following key features:

- Model parallel and data parallel distributed training
- Mixed precision (FP16) training
- Integration with DeepSpeed for optimization
- Gradient accumulation
- Learning rate scheduling
- Checkpointing and resumable training
- Evaluation during training

```mermaid
flowchart TD
    id1["Data Loading"] --> id2["Model Setup"]
    id2 --> id3["Optimizer Setup"]
    id3 --> id4["Training Loop"]
    id4 --> id5["Forward Pass"]
    id5 --> id6["Backward Pass"]
    id6 --> id7["Optimizer Step"]
    id7 --> id4
    id4 --> id8["Evaluation"]
    id4 --> id9["Checkpointing"]
    
    subgraph "Setup Phase"
        id1
        id2
        id3
    end
    
    subgraph "Training Phase"
        id4
        id5
        id6
        id7
        id8
        id9
    end
```

Sources: [train_utils.py:243-267](), [pretrain_glm.py:318-384]()

## Model Setup

The training system begins by setting up the model architecture based on the provided arguments. The `setup_model_and_optimizer` function serves as the main entry point for this process.

```mermaid
flowchart TD
    id1["setup_model_and_optimizer"] --> id2["get_model"]
    id2 --> id3["GLMModel constructor"]
    id2 --> id4["Task-specific wrappers"]
    id1 --> id5["get_optimizer_param_groups"]
    id5 --> id6["get_optimizer"]
    id6 --> id7["FP16_Optimizer wrapper"]
    id1 --> id8["get_learning_rate_scheduler"]
    
    id4 --> id4a["GLMForMultiTokenCloze"]
    id4 --> id4b["GLMForSingleTokenCloze"]
    id4 --> id4c["GLMForSequenceClassification"]
    
    id6 --> id6a["Adam"]
    id6 --> id6b["Adafactor"]
    id6 --> id6c["DeepSpeedCPUAdam"]
```

Sources: [train_utils.py:62-156](), [train_utils.py:243-267]()

The model setup process handles:

1. Constructing the base GLM model
2. Applying task-specific model wrappers for different objectives
3. Placing the model on GPU
4. Applying FP16 conversion if specified
5. Wrapping the model for distributed training

The model provides configuration options for:
- Number of layers
- Hidden size
- Number of attention heads
- Dropout probabilities
- Sequence length
- Checkpoint activations
- Parallel output
- Position encoding type

Sources: [train_utils.py:62-156]()

## Optimizer and Learning Rate Scheduler

The training system supports various optimizers and learning rate schedules to effectively train the model.

### Optimizer Setup

The optimizer is set up with the following steps:

1. Parameter groups are created with `get_optimizer_param_groups`
2. Based on arguments, one of several optimizers is selected:
   - Adam (default)
   - Adafactor
   - DeepSpeedCPUAdam (for CPU offloading)
3. For mixed precision training, the optimizer is wrapped with `FP16_Optimizer`

```python
# Optimizer options in the GLM training system
optimizers = {
    'adam': FusedAdam,  # NVIDIA Apex implementation
    'adafactor': Adafactor,  # From Transformers library
    'cpu_adam': DeepSpeedCPUAdam  # From DeepSpeed
}
```

Sources: [train_utils.py:159-216]()

### Learning Rate Scheduler

The learning rate scheduler supports:

1. Linear decay
2. Cosine decay
3. Warmup periods
4. Custom decay ratios

The `AnnealingLR` scheduler is used to control the learning rate throughout training.

Sources: [train_utils.py:219-240]()

## Training Loop

The core training loop is implemented in the `train` function in `pretrain_glm.py`. This function orchestrates the entire training process.

```mermaid
flowchart TD
    id1["train"] --> id2["model.train()"]
    id1 --> id3["Initialize tracking variables"]
    id1 --> id4["Start timer"]
    id1 --> id5["Main iteration loop"]
    
    id5 --> id6["train_step"]
    id6 --> id7["forward_step"]
    id7 --> id8["get_batch"]
    id7 --> id9["model(tokens, position_ids, attention_mask)"]
    id7 --> id10["Calculate loss"]
    
    id6 --> id11["backward_step"]
    id11 --> id12["model.backward(loss) or loss.backward()"]
    id11 --> id13["allreduce gradients (if needed)"]
    id11 --> id14["gradient clipping (if enabled)"]
    
    id6 --> id15["optimizer.step()"]
    id6 --> id16["lr_scheduler.step()"]
    
    id5 --> id17["Log metrics (every log_interval)"]
    id5 --> id18["save_checkpoint (every save_interval)"]
    id5 --> id19["evaluate (every eval_interval)"]
    
    id17 --> id20["report_iteration_metrics"]
    id19 --> id21["evaluate_and_print_results"]
```

Sources: [pretrain_glm.py:318-384](), [train_utils.py:324-387](), [pretrain_glm.py:270-286]()

### Training Step

The `train_step` function performs a single training step, which includes:

1. Calling the forward step function for loss calculation
2. Performing the backward pass to compute gradients
3. Applying optimizer updates
4. Handling gradient accumulation
5. Updating learning rate

Sources: [train_utils.py:324-387]()

### Forward and Backward Steps

The forward step:
1. Gets a batch of data
2. Passes it through the model
3. Calculates the loss

The backward step:
1. Computes gradients
2. All-reduces gradients across data parallel processes
3. Applies gradient clipping if configured
4. Updates optimizer parameters

Sources: [pretrain_glm.py:207-270](), [train_utils.py:270-307]()

## Distributed Training System

The GLM training system provides robust support for distributed training across multiple GPUs and nodes.

```mermaid
flowchart TD
    id1["initialize_distributed"] --> id2["torch.cuda.set_device"]
    id1 --> id3["deepspeed.init_distributed or torch.distributed.init_process_group"]
    id1 --> id4["mpu.initialize_model_parallel"]
    
    id4 --> id5["Model Parallel Group"]
    id4 --> id6["Data Parallel Group"]
    
    id7["setup_model_and_optimizer"] --> id8["get_model"] 
    id8 --> id9["Place model on GPU"]
    id8 --> id10["FP16_Module (if FP16)"]
    id8 --> id11["Distributed Wrapping"]
    
    id11 --> id11a["TorchDDP (PyTorch)"]
    id11 --> id11b["LocalDDP (Custom)"]
    id11 --> id11c["DeepSpeed (if enabled)"]
    
    id7 --> id12["get_optimizer"]
    id12 --> id13["FP16_Optimizer (if FP16)"]
    id12 --> id14["DeepSpeed Optimizer"]
```

Sources: [pretrain_glm.py:476-503](), [train_utils.py:147-155]()

### Parallelism Options

The system supports multiple parallelism strategies:

1. **Data Parallelism**: Each GPU has a complete copy of the model but processes different data batches
   - Implemented via PyTorch DistributedDataParallel or a custom implementation
   - Gradients are all-reduced across GPUs

2. **Model Parallelism**: The model is split across multiple GPUs
   - Implemented via a custom Model Parallel Utility (MPU)
   - Supports tensor parallelism for efficient distribution of model layers

3. **DeepSpeed Integration**: For advanced optimization
   - Zero Redundancy Optimizer (ZeRO) for memory efficiency
   - Gradient accumulation
   - Mixed precision training
   - Activation checkpointing

Sources: [train_utils.py:147-155](), [pretrain_glm.py:476-503]()

## Checkpointing and Resuming

The training system provides comprehensive checkpoint management to save and restore training progress.

```mermaid
flowchart TD
    id1["save_checkpoint"] --> id2["Create checkpoint directory"]
    id1 --> id3["Save model state"]
    id1 --> id4["Save optimizer state"]
    id1 --> id5["Save learning rate scheduler state"]
    id1 --> id6["Save RNG states"]
    id1 --> id7["Update checkpoint tracker"]
    
    id8["load_checkpoint"] --> id9["Read checkpoint tracker"]
    id9 --> id10["Load model state"]
    id10 --> id11["Load optimizer state"]
    id10 --> id12["Load learning rate scheduler state"]
    id10 --> id13["Restore RNG states"]
    
    id14["DeepSpeed checkpointing"] --> id15["save_ds_checkpoint"]
    id14 --> id16["model.save_checkpoint"]
    
    id17["DeepSpeed loading"] --> id18["model.load_checkpoint"]
```

Sources: [utils.py:194-411]()

### Checkpoint Contents

Each checkpoint contains:

1. Model weights
2. Optimizer state
3. Learning rate scheduler state
4. Iteration number
5. Random number generator states (for reproducibility)

The system maintains a checkpoint tracker file to identify the latest checkpoint.

Sources: [utils.py:224-267](), [utils.py:278-293]()

### Resuming Training

When resuming from a checkpoint:

1. The checkpoint iteration is loaded
2. Model weights are restored
3. Optimizer and learning rate states are restored (if not explicitly disabled)
4. RNG states are restored (if not explicitly disabled)
5. Data loaders are repositioned to the appropriate iteration (if requested)

Sources: [utils.py:327-411](), [pretrain_glm.py:608-622]()

## Evaluation During Training

The training system supports periodic evaluation to track model progress.

```mermaid
flowchart TD
    id1["evaluate_and_print_results"] --> id2["evaluate"]
    id2 --> id3["model.eval()"]
    id2 --> id4["Disable gradients"]
    id2 --> id5["Iterate for eval_iters"]
    id5 --> id6["forward_step_func"]
    id5 --> id7["Collect losses by mode"]
    id2 --> id8["model.train()"]
    id2 --> id9["All-reduce metrics"]
    id1 --> id10["Calculate perplexity"]
    id1 --> id11["report_evaluate_metrics"]
    id11 --> id12["Log to console"]
    id11 --> id13["Log to TensorBoard"]
```

Sources: [pretrain_glm.py:387-448]()

The evaluation process:

1. Switches the model to evaluation mode
2. Disables gradient computation
3. Processes a fixed number of evaluation batches
4. Collects and aggregates loss metrics
5. Reports results via console and TensorBoard
6. Switches the model back to training mode

Evaluation metrics include:
- Language modeling loss
- Perplexity
- Task-specific losses (GPT, BERT, sentence, multi-task)

Sources: [pretrain_glm.py:387-448](), [pretrain_glm.py:287-316]()

## Command Line Interface

The training system is typically invoked through shell scripts that set up the required environment and launch the training process.

Example script for distributed pretraining using DeepSpeed:

```bash
# Configure distributed training with N nodes and M GPUs each
NUM_WORKERS=32
NUM_GPUS_PER_WORKER=8
MP_SIZE=1  # Model parallel size
MASTER_PORT=$(shuf -n 1 -i 10000-65535)  # Random port

# Launch deepspeed with specified configuration
deepspeed --master_port ${MASTER_PORT} \
          --num_nodes ${NUM_WORKERS} \
          --num_gpus ${NUM_GPUS_PER_WORKER} \
          --hostfile ${HOST_FILE_PATH} \
          pretrain_glm.py ${gpt_options}
```

Sources: [scripts/ds_pretrain_nvidia.sh:1-21]()

## Dependencies and Requirements

The GLM training system has several key dependencies:

- PyTorch with CUDA support
- DeepSpeed for distributed training optimization
- NVIDIA Apex for mixed precision training
- TensorboardX for training metrics visualization
- Various data processing libraries

Sources: [requirements.txt:1-23]()

## Summary

The GLM training system provides a comprehensive framework for training large language models with support for:

1. Distributed training across multiple GPUs and nodes
2. Memory-efficient training with mixed precision and model/data parallelism
3. Flexible optimizer and learning rate scheduling
4. Checkpointing and resumable training
5. Periodic evaluation during training

Understanding this training system is essential for effectively training custom GLM models for various applications.

---

