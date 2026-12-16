<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/vision_transformer · page 5 Training System · fetched 2026-11-24 -->

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vit_jax/train.py](vit_jax/train.py)
- [vit_jax/train_test.py](vit_jax/train_test.py)
- [vit_jax/utils.py](vit_jax/utils.py)

</details>



The Training System in the Vision Transformer (ViT) repository provides a complete framework for training and evaluating ViT, MLP-Mixer, and LiT models. This document explains the architecture of the training system, its components, and the training workflow.

For model architecture details, see [Model Architectures](#2). For data pipeline information, see [Data Pipeline](#4).

## Training System Overview

The training system in ViT JAX enables efficient, distributed training of vision transformer models with optimizations for large-scale training. It manages the complete training process from model initialization through distributed parameter updates to evaluation and checkpointing.

The system is designed to support:
- Data-parallel distributed training across multiple devices
- Multiple model architectures (ViT, MLP-Mixer, LiT)
- Gradient accumulation for memory efficiency
- Pre-trained model loading
- Various learning rate schedules
- Regular evaluation and checkpointing

### Training System Architecture

```mermaid
flowchart TD
    subgraph "Training Pipeline"
        train_and_evaluate["train_and_evaluate()"]
        make_update_fn["make_update_fn()"]
        update_fn["update_fn"]
        infer_fn["infer_fn"]
        
        train_and_evaluate -->|creates| update_fn
        make_update_fn -->|returns| update_fn
        train_and_evaluate -->|creates| infer_fn
    end
    
    subgraph "Model System"
        model_init["model.init()"]
        model_apply["model.apply()"]
    end
    
    subgraph "Learning Rate & Optimization"
        create_lr_schedule["create_learning_rate_schedule()"]
        optax_chain["optax.chain()"]
    end
    
    subgraph "Gradient Processing"
        accumulate_gradient["accumulate_gradient()"]
        clip_by_norm["clip_by_global_norm()"]
    end
    
    subgraph "Checkpointing"
        restore_checkpoint["flax_checkpoints.restore_checkpoint()"]
        save_checkpoint["flax_checkpoints.save_checkpoint()"]
        load_pretrained["checkpoint.load_pretrained()"]
    end
    
    data_pipeline["Data Pipeline"]
    
    train_and_evaluate -->|initializes| model_init
    train_and_evaluate -->|uses| load_pretrained
    train_and_evaluate -->|configures| create_lr_schedule
    train_and_evaluate -->|sets up| optax_chain
    
    update_fn -->|applies| model_apply
    update_fn -->|uses| accumulate_gradient
    
    train_and_evaluate -->|loads| restore_checkpoint
    train_and_evaluate -->|periodically calls| save_checkpoint
    
    data_pipeline -->|provides data to| train_and_evaluate
```

Sources: [vit_jax/train.py:37-70](), [vit_jax/train.py:73-250](), [vit_jax/utils.py:57-96]()

## Training and Evaluation Workflow

The main training function `train_and_evaluate` orchestrates the entire training and evaluation process.

```mermaid
sequenceDiagram
    participant User
    participant train_and_evaluate as "train_and_evaluate()"
    participant DataPipeline as "Data Pipeline"
    participant Model as "ViT/MLP-Mixer/LiT Model"
    participant Update as "update_fn_repl"
    participant Eval as "infer_fn_repl"
    participant Checkpoint as "Checkpointing"
    
    User->>train_and_evaluate: Call with config, workdir
    train_and_evaluate->>DataPipeline: get_datasets(config)
    DataPipeline-->>train_and_evaluate: ds_train, ds_test
    
    train_and_evaluate->>Model: Initialize model
    
    alt If model_or_filename specified
        train_and_evaluate->>Checkpoint: load_pretrained()
        Checkpoint-->>train_and_evaluate: Pretrained parameters
    end
    
    train_and_evaluate->>train_and_evaluate: Create learning rate schedule
    train_and_evaluate->>train_and_evaluate: Setup optimizer
    train_and_evaluate->>Update: Create replicated update function
    train_and_evaluate->>Eval: Create replicated inference function
    
    train_and_evaluate->>Checkpoint: Restore checkpoint if exists
    Checkpoint-->>train_and_evaluate: Restored state
    
    loop For each training step
        train_and_evaluate->>DataPipeline: Get next batch
        DataPipeline-->>train_and_evaluate: images, labels batch
        train_and_evaluate->>Update: Process batch
        Update-->>train_and_evaluate: Updated parameters, loss
        
        alt Every progress_every steps
            train_and_evaluate->>train_and_evaluate: Report training metrics
        end
        
        alt Every eval_every steps
            train_and_evaluate->>Eval: Evaluate on test dataset
            Eval-->>train_and_evaluate: Accuracy
            train_and_evaluate->>train_and_evaluate: Report test metrics
        end
        
        alt Every checkpoint_every steps
            train_and_evaluate->>Checkpoint: Save checkpoint
        end
    end
    
    train_and_evaluate-->>User: Return final parameters
```

Sources: [vit_jax/train.py:73-250]()

## Core Components

### Update Function

The `make_update_fn` function creates the update function for data parallel training. This function:

1. Computes cross-entropy loss
2. Computes gradients with respect to model parameters
3. Accumulates gradients (if using gradient accumulation)
4. Updates parameters using the optimizer

```mermaid
flowchart TD
    subgraph "make_update_fn"
        update_fn["update_fn(params, opt_state, batch, rng)"]
        
        subgraph "Loss Computation"
            cross_entropy["cross_entropy_loss()"]
            loss_fn["loss_fn(params, images, labels)"]
            apply_fn["apply_fn(params, rngs, inputs, train=True)"]
            
            loss_fn -->|calls| apply_fn
            loss_fn -->|calls| cross_entropy
        end
        
        subgraph "Gradient Computation"
            val_grad["jax.value_and_grad(loss_fn)"]
            accum_grad["accumulate_gradient()"]
            
            val_grad -->|passed to| accum_grad
        end
        
        update_fn -->|computes| loss_fn
        update_fn -->|uses| val_grad
        update_fn -->|calls| accum_grad
        
        pmean["jax.lax.pmean()"]
        tx_update["tx.update()"]
        apply_updates["optax.apply_updates()"]
        
        accum_grad -->|produces| pmean
        pmean -->|produces| tx_update
        tx_update -->|produces| apply_updates
        
        apply_updates -->|return| updated_params["Updated params, opt_state, loss"]
    end
    
    make_update_fn -->|"returns jax.pmap(update_fn)"| update_fn_repl["Replicated update_fn"]
```

Sources: [vit_jax/train.py:37-70](), [vit_jax/utils.py:99-119]()

### Learning Rate Scheduling

The `create_learning_rate_schedule` function generates a schedule function that computes the learning rate at each training step. It supports different decay types and warmup periods.

```mermaid
flowchart TD
    subgraph "create_learning_rate_schedule"
        step_fn["step_fn(step)"]
        
        subgraph "Progress Calculation"
            progress["progress = (step - warmup_steps) / (total_steps - warmup_steps)"]
            clip["jnp.clip(progress, 0.0, 1.0)"]
            
            progress --> clip
        end
        
        subgraph "Decay Types"
            decay_choice{"decay_type"}
            linear["lr = linear_end + (lr - linear_end) * (1.0 - progress)"]
            cosine["lr = lr * 0.5 * (1. + jnp.cos(jnp.pi * progress))"]
            
            decay_choice -->|"linear"| linear
            decay_choice -->|"cosine"| cosine
        end
        
        subgraph "Warmup"
            warmup_check{"warmup_steps > 0?"}
            apply_warmup["lr = lr * jnp.minimum(1., step / warmup_steps)"]
            
            warmup_check -->|"yes"| apply_warmup
        end
        
        step_fn -->|computes| progress
        clip -->|feeds into| decay_choice
        linear -->|applies| warmup_check
        cosine -->|applies| warmup_check
        
        apply_warmup -->|return| final_lr["Final learning rate"]
    end
```

Sources: [vit_jax/utils.py:57-96]()

### Gradient Accumulation

The `accumulate_gradient` function enables gradient accumulation over multiple steps, which helps to save memory when training with large batch sizes.

```mermaid
flowchart TD
    subgraph "accumulate_gradient"
        accum_check{"accum_steps > 1?"}
        
        subgraph "Single Step"
            direct_compute["return loss_and_grad_fn(params, images, labels)"]
        end
        
        subgraph "Accumulation"
            step_size["step_size = images.shape[0] // accum_steps"]
            first_step["l, g = loss_and_grad_fn(params, images[:step_size], labels[:step_size])"]
            
            acc_grad_and_loss["acc_grad_and_loss(i, l_and_g)"]
            
            subgraph "acc_grad_and_loss function"
                slice_data["Slice images and labels for step i"]
                compute_loss["li, gi = loss_and_grad_fn(params, imgs, lbls)"]
                add_gradients["Add new gradients to accumulated ones"]
            end
            
            fori_loop["jax.lax.fori_loop(1, accum_steps, acc_grad_and_loss, (l, g))"]
            normalize["Normalize by accum_steps"]
            
            step_size --> first_step
            first_step --> fori_loop
            
            slice_data --> compute_loss
            compute_loss --> add_gradients
            
            fori_loop --> normalize
        end
        
        accum_check -->|"no"| direct_compute
        accum_check -->|"yes"| step_size
        
        normalize -->|return| final_result["Final loss and gradient"]
        direct_compute -->|return| final_result
    end
```

Sources: [vit_jax/utils.py:99-119]()

### Checkpoint Management

The training system uses Flax's checkpoint utilities to save and restore model states. It also provides functionality to load pre-trained model weights.

Key checkpointing operations:
- `flax_checkpoints.restore_checkpoint()`: Loads existing checkpoints to resume training
- `flax_checkpoints.save_checkpoint()`: Periodically saves model state during training
- `checkpoint.load_pretrained()`: Loads pre-trained model weights for fine-tuning

Sources: [vit_jax/train.py:152-155](), [vit_jax/train.py:244-248](), [vit_jax/train.py:128-131]()

## Configuration Options

The training system is configured using a `ml_collections.ConfigDict` object. Here's an overview of key configuration parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `batch` | Batch size for training | Varies |
| `batch_eval` | Batch size for evaluation | Varies |
| `accum_steps` | Number of gradient accumulation steps | 1 |
| `total_steps` | Total number of training steps | Required |
| `progress_every` | Report training metrics every N steps | None |
| `eval_every` | Evaluate model every N steps | None |
| `checkpoint_every` | Save checkpoint every N steps | None |
| `prefetch` | Number of batches to prefetch | Required |
| `base_lr` | Base learning rate | Required |
| `decay_type` | Learning rate decay type ('linear' or 'cosine') | Required |
| `warmup_steps` | Number of warmup steps for learning rate | 0 |
| `grad_norm_clip` | Gradient norm clipping value | Required |
| `pretrained_dir` | Directory containing pre-trained models | None |
| `model_or_filename` | Pre-trained model name or filename | None |

Sources: [vit_jax/train.py:73-250](), [vit_jax/train_test.py:43-49]()

## Training Workflow

The training and evaluation process follows these steps:

1. **Setup Input Pipeline**:
   - Load datasets for training and testing
   - Configure batch sizes and prefetching

2. **Initialize Model**:
   - Create model instance based on configuration
   - Initialize model parameters

3. **Load Pre-trained Weights** (if specified):
   - Locate pre-trained checkpoint
   - Load and adapt weights to model architecture

4. **Configure Training**:
   - Create learning rate schedule
   - Set up optimizer (SGD with momentum)
   - Create update and inference functions
   - Restore checkpoint if resuming training

5. **Training Loop**:
   - For each step:
     - Process batch and update parameters
     - Report training metrics periodically
     - Evaluate model periodically
     - Save checkpoint periodically

6. **Return Final Parameters**:
   - Return the final trained model parameters

Sources: [vit_jax/train.py:73-250]()

## Optimization Techniques

The training system employs several optimization techniques to improve training efficiency:

1. **Gradient Accumulation**: Allows using larger effective batch sizes without increasing memory usage by accumulating gradients over multiple steps.

2. **Learning Rate Scheduling**: Supports different learning rate decay strategies (linear, cosine) with optional warmup periods.

3. **Data Parallelism**: Uses JAX's `pmap` to parallelize training across multiple devices.

4. **Gradient Clipping**: Prevents exploding gradients by clipping gradient norms.

5. **Prefetching**: Overlaps data loading with computation to improve throughput.

6. **BFloat16 Precision**: Uses bfloat16 precision for optimizer accumulators to reduce memory usage.

Sources: [vit_jax/train.py:142-145](), [vit_jax/utils.py:99-119](), [vit_jax/utils.py:57-96](), [vit_jax/train.py:70]()

## Metrics and Monitoring

The training system reports several metrics during training:

1. **Training Metrics**:
   - Training loss
   - Images per second per core
   - Learning rate

2. **Evaluation Metrics**:
   - Test accuracy
   - Images per second per core during evaluation

These metrics are logged to the console and written to disk using the `metric_writers` module.

```mermaid
flowchart TD
    subgraph "Metrics Flow"
        train_step["Training Step"]
        eval_step["Evaluation Step"]
        
        writer["metric_writers.create_default_writer()"]
        
        progress_check{"step % progress_every == 0?"}
        eval_check{"step % eval_every == 0?"}
        
        train_metrics["Compute Training Metrics:
        - Loss
        - img_sec_core_train"]
        
        eval_metrics["Compute Evaluation Metrics:
        - Accuracy
        - img_sec_core_test
        - Current learning rate"]
        
        log_train["Log training metrics to console"]
        log_eval["Log evaluation metrics to console"]
        
        write_train["writer.write_scalars() for training"]
        write_eval["writer.write_scalars() for evaluation"]
        
        train_step --> progress_check
        progress_check -->|"yes"| train_metrics
        train_metrics --> log_train
        train_metrics --> write_train
        
        train_step --> eval_check
        eval_check -->|"yes"| eval_step
        eval_step --> eval_metrics
        eval_metrics --> log_eval
        eval_metrics --> write_eval
    end
```

Sources: [vit_jax/train.py:195-208](), [vit_jax/train.py:214-239]()

---

