<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/fastcomposer · page 4 Training · fetched 2026-11-22 -->

# Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [fastcomposer/train.py](fastcomposer/train.py)
- [scripts/run_training.sh](scripts/run_training.sh)

</details>



## Purpose and Scope

This page provides an overview of the FastComposer training system, including its distributed architecture, training objectives, and key components. The training system enables fine-tuning the FastComposer model on subject-centric datasets to learn personalized multi-subject image generation without requiring test-time fine-tuning.

For detailed information about:
- The training loop implementation and forward pass mechanics, see [Training Pipeline](#4.1)
- Preparing and formatting training datasets, see [Data Preparation](#4.2)
- Executing training scripts and distributed commands, see [Running Training](#4.3)
- Complete parameter descriptions and hyperparameter tuning, see [Training Configuration](#4.4)

Sources: [README.md:52-66](), [scripts/run_training.sh:1-56](), [fastcomposer/train.py:1-452]()

---

## Training System Architecture

The FastComposer training system consists of several interconnected components that work together to enable efficient distributed training:

```mermaid
graph TB
    subgraph "Entry Point"
        SHELL["run_training.sh<br/>Environment configuration"]
        ACCEL["accelerate launch<br/>Multi-GPU orchestration"]
    end
    
    subgraph "Training Script Core"
        TRAIN["train.py::train()<br/>Main training function"]
        ARGS["parse_args()<br/>Configuration parsing"]
        ACCEL_OBJ["Accelerator<br/>Distributed coordinator"]
    end
    
    subgraph "Model Initialization"
        MODEL_LOAD["FastComposerModel.from_pretrained()"]
        FREEZE["Selective freezing<br/>requires_grad control"]
        TRAINABLE["Configure trainable:<br/>unet, postfuse_module,<br/>text_encoder, image_encoder"]
    end
    
    subgraph "Data Pipeline"
        TRANSFORMS["get_train_transforms_with_segmap()"]
        OBJ_TRANS["get_object_transforms()"]
        OBJ_PROC["get_object_processor()"]
        DATASET["FastComposerDataset"]
        LOADER["get_data_loader()"]
    end
    
    subgraph "Training Components"
        OPTIMIZER["AdamW optimizer<br/>Separate LR for UNet"]
        SCHEDULER["get_scheduler()<br/>LR warmup + decay"]
        NOISE_SCHED["DDPMScheduler<br/>Noise injection"]
        EMA["EMAModel<br/>Weight averaging"]
    end
    
    subgraph "Training Loop"
        FORWARD["model(batch, noise_scheduler)"]
        LOSSES["Loss computation:<br/>denoise_loss + localization_loss"]
        BACKWARD["accelerator.backward(loss)"]
        STEP["optimizer.step()"]
        EMA_UPDATE["ema_param.step()"]
    end
    
    subgraph "Checkpointing"
        SAVE["accelerator.save_state()"]
        PIPELINE["model.to_pipeline()"]
        CLEANUP["Checkpoint cleanup<br/>keep_only_last_checkpoint"]
    end
    
    SHELL --> ACCEL
    ACCEL --> TRAIN
    TRAIN --> ARGS
    TRAIN --> ACCEL_OBJ
    
    TRAIN --> MODEL_LOAD
    MODEL_LOAD --> FREEZE
    FREEZE --> TRAINABLE
    
    TRAIN --> TRANSFORMS
    TRAIN --> OBJ_TRANS
    TRAIN --> OBJ_PROC
    TRANSFORMS --> DATASET
    OBJ_TRANS --> DATASET
    OBJ_PROC --> DATASET
    DATASET --> LOADER
    
    TRAIN --> OPTIMIZER
    TRAIN --> SCHEDULER
    TRAIN --> NOISE_SCHED
    TRAIN --> EMA
    
    LOADER --> FORWARD
    NOISE_SCHED --> FORWARD
    FORWARD --> LOSSES
    LOSSES --> BACKWARD
    BACKWARD --> STEP
    SCHEDULER --> STEP
    STEP --> EMA_UPDATE
    
    FORWARD --> SAVE
    SAVE --> PIPELINE
    SAVE --> CLEANUP
```

**Training System Flow**

The training system begins with [scripts/run_training.sh:1-56]() which sets environment variables and invokes `accelerate launch` with distributed configuration. The [fastcomposer/train.py:50-98]() function initializes the `Accelerator` object, which coordinates multi-GPU training, mixed precision, and logging.

Sources: [scripts/run_training.sh:1-56](), [fastcomposer/train.py:50-98]()

---

## Distributed Training Setup

FastComposer uses HuggingFace Accelerate for distributed training across multiple GPUs with automatic gradient synchronization and mixed precision support.

### Accelerate Configuration

The training script configures distributed execution through [fastcomposer/train.py:53-58]():

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `gradient_accumulation_steps` | Configurable | Accumulate gradients over multiple batches |
| `mixed_precision` | `bf16` or `fp16` | Reduce memory and accelerate training |
| `log_with` | `wandb` | Experiment tracking integration |
| `num_processes` | 8 | Number of GPUs to use |
| `multi_gpu` | True | Enable multi-GPU training |

### Multi-GPU Execution

The [scripts/run_training.sh:12-18]() command demonstrates the distributed setup:

```bash
accelerate launch \
    --mixed_precision=bf16 \
    --machine_rank 0 \
    --num_machines 1 \
    --main_process_port 11135 \
    --num_processes 8 \
    --multi_gpu
```

The `Accelerator` automatically handles:
- **Model Distribution**: Wraps the model for distributed data parallelism at [fastcomposer/train.py:258-260]()
- **Gradient Synchronization**: Manages gradient accumulation and all-reduce operations
- **Device Placement**: Moves tensors to appropriate GPU devices
- **Mixed Precision**: Automatic casting to bfloat16/float16 for efficiency

### Gradient Accumulation

Training uses gradient accumulation to simulate larger batch sizes. The effective batch size is:

```
total_batch_size = train_batch_size × num_processes × gradient_accumulation_steps
```

This is computed at [fastcomposer/train.py:285-289]() and logged for verification.

Sources: [fastcomposer/train.py:53-58](), [scripts/run_training.sh:12-18](), [fastcomposer/train.py:258-260](), [fastcomposer/train.py:285-289]()

---

## Model Component Trainability

FastComposer employs selective training where different model components can be independently configured as trainable or frozen:

```mermaid
graph LR
    subgraph "Model Components"
        UNET["UNet2DConditionModel<br/>ALWAYS trainable"]
        POST["postfuse_module<br/>Trainable if not frozen"]
        TXT["text_encoder<br/>Optional: train_text_encoder"]
        IMG["image_encoder<br/>Optional: train_image_encoder"]
    end
    
    subgraph "Freezing Process"
        INIT["Initialize from pretrained"]
        FREEZE_ALL["Freeze all parameters<br/>requires_grad = False"]
        CAST["Cast to weight_dtype"]
    end
    
    subgraph "Selective Training"
        UNET_TRAIN["unet.requires_grad_(True)<br/>unet.to(float32)"]
        POST_TRAIN["postfuse_module conditional"]
        TXT_TRAIN["text_encoder conditional"]
        IMG_TRAIN["image_encoder layers conditional"]
    end
    
    INIT --> FREEZE_ALL
    FREEZE_ALL --> CAST
    CAST --> UNET_TRAIN
    CAST --> POST_TRAIN
    CAST --> TXT_TRAIN
    CAST --> IMG_TRAIN
    
    UNET_TRAIN --> UNET
    POST_TRAIN --> POST
    TXT_TRAIN --> TXT
    IMG_TRAIN --> IMG
```

**Component Training Strategy**

The training script at [fastcomposer/train.py:118-151]() implements a three-phase approach:

1. **Global Freezing** ([fastcomposer/train.py:119-121]()): All parameters are initially frozen and cast to `weight_dtype` (fp16/bf16) to save memory
2. **Selective Unfreezing** ([fastcomposer/train.py:128-150]()): Specific components are unfrozen and cast to float32 for training stability
3. **Optimizer Configuration** ([fastcomposer/train.py:195-209]()): Separate learning rates for UNet and other components

### Trainable Components

| Component | Control Flag | Lines | Behavior |
|-----------|--------------|-------|----------|
| UNet | Always trained | [train.py:128-129]() | Full backpropagation |
| PostFuse Module | `--freeze_postfuse_module` | [train.py:131-133]() | Trains by default unless frozen |
| Text Encoder | `--train_text_encoder` | [train.py:135-137]() | Optional full training |
| Image Encoder | `--train_image_encoder` | [train.py:139-150]() | Optional layered training |

### Image Encoder Layered Training

When `--train_image_encoder` is enabled, the `--image_encoder_trainable_layers` parameter controls how many final layers are trained at [fastcomposer/train.py:140-150]():

```python
if args.image_encoder_trainable_layers > 0:
    for idx in range(args.image_encoder_trainable_layers):
        model.image_encoder.vision_model.encoder.layers[-1 - idx].requires_grad_(True)
        model.image_encoder.vision_model.encoder.layers[-1 - idx].to(torch.float32)
```

This enables fine-tuning only the final transformer layers of CLIP while keeping earlier layers frozen.

Sources: [fastcomposer/train.py:118-151](), [fastcomposer/train.py:195-209]()

---

## Training Objectives

FastComposer optimizes a composite loss function that combines standard diffusion denoising with object localization supervision:

```mermaid
graph TB
    subgraph "Forward Pass"
        BATCH["Training batch:<br/>images, captions,<br/>object_images, segmaps"]
        MODEL["model(batch, noise_scheduler)"]
        RETURN["return_dict:<br/>loss, denoise_loss,<br/>localization_loss"]
    end
    
    subgraph "Loss Components"
        DENOISE["denoise_loss<br/>MSE between predicted<br/>and actual noise"]
        LOCAL["localization_loss<br/>BalancedL1Loss on<br/>cross-attention maps"]
        WEIGHT["object_localization_weight<br/>default: 1e-3"]
    end
    
    subgraph "Total Loss"
        TOTAL["loss = denoise_loss +<br/>weight × localization_loss"]
    end
    
    BATCH --> MODEL
    MODEL --> RETURN
    RETURN --> DENOISE
    RETURN --> LOCAL
    DENOISE --> TOTAL
    LOCAL --> WEIGHT
    WEIGHT --> TOTAL
```

**Loss Computation Flow**

### Denoising Loss

The primary training objective is standard diffusion model denoising. During each training step at [fastcomposer/train.py:352-353]():

```python
return_dict = model(batch, noise_scheduler)
loss = return_dict["loss"]
```

The model's forward pass adds noise to the latent image, predicts the noise, and computes MSE loss between predicted and actual noise. This follows the standard DDPM training objective.

### Localization Loss

When `--object_localization` is enabled in [scripts/run_training.sh:51-53](), the training adds supervision on cross-attention maps:

```bash
--object_localization \
--object_localization_weight 1e-3 \
--object_localization_loss balanced_l1
```

The localization loss uses segmentation maps from the training data to supervise where the model should attend when generating specific subjects. The `BalancedL1Loss` ensures balanced supervision between object and background regions.

### Loss Tracking

During training, both components are tracked separately at [fastcomposer/train.py:359-372]():

- `denoise_loss`: Standard diffusion objective
- `localization_loss`: Attention map supervision (when enabled)

These are logged to Weights & Biases at [fastcomposer/train.py:389-396]() for monitoring training progress.

Sources: [fastcomposer/train.py:352-353](), [scripts/run_training.sh:51-53](), [fastcomposer/train.py:359-372](), [fastcomposer/train.py:389-396]()

---

## Training Enhancements

Several advanced techniques stabilize training and improve final model quality:

### Exponential Moving Average (EMA)

EMA maintains a smoothed copy of model weights that often generalizes better than the final training weights. When `--use_ema` is enabled, the training script at [fastcomposer/train.py:152-166]() initializes an EMA model:

```python
if args.use_ema:
    ema_unet = UNet2DConditionModel.from_pretrained(...)
    model.load_ema(ema_unet)
```

During training at [fastcomposer/train.py:385-386](), EMA weights are updated after each gradient step:

```python
if args.use_ema:
    model.module.ema_param.step(model.module.unet.parameters())
```

At the end of training at [fastcomposer/train.py:441-442](), EMA weights replace the final model weights:

```python
if args.use_ema:
    model.ema_param.copy_to(model.unet.parameters())
```

### Gradient Checkpointing

When `--gradient_checkpointing` is enabled at [fastcomposer/train.py:176-178](), the text encoder uses activation checkpointing to trade compute for memory:

```python
if args.gradient_checkpointing:
    if args.train_text_encoder:
        model.text_encoder.gradient_checkpointing_enable()
```

This allows training with larger batch sizes by recomputing activations during backpropagation instead of storing them.

### XFormers Memory Efficient Attention

When `--enable_xformers_memory_efficient_attention` is enabled at [fastcomposer/train.py:168-174](), the UNet uses optimized attention implementations:

```python
if args.enable_xformers_memory_efficient_attention:
    if is_xformers_available():
        model.unet.enable_xformers_memory_efficient_attention()
```

This significantly reduces memory usage during attention operations.

### TensorFloat32 Acceleration

On Ampere GPUs, TF32 can be enabled for faster matrix multiplications at [fastcomposer/train.py:182-183]():

```python
if args.allow_tf32:
    torch.backends.cuda.matmul.allow_tf32 = True
```

### Flash Attention Control

The training loop at [fastcomposer/train.py:349-351]() can disable flash attention during forward passes:

```python
with accelerator.accumulate(model), torch.backends.cuda.sdp_kernel(
    enable_flash=not args.disable_flashattention
):
```

This is controlled by the `--disable_flashattention` flag in [scripts/run_training.sh:45]().

Sources: [fastcomposer/train.py:152-166](), [fastcomposer/train.py:385-386](), [fastcomposer/train.py:441-442](), [fastcomposer/train.py:176-178](), [fastcomposer/train.py:168-174](), [fastcomposer/train.py:182-183](), [fastcomposer/train.py:349-351](), [scripts/run_training.sh:45]()

---

## Optimizer Configuration

The training script uses AdamW optimizer with separate learning rates for UNet and other components:

```mermaid
graph TB
    subgraph "Parameter Groups"
        UNET_P["unet.parameters()<br/>where requires_grad=True"]
        OTHER_P["other parameters<br/>postfuse, encoders"]
    end
    
    subgraph "Learning Rates"
        BASE["learning_rate<br/>base rate for non-UNet"]
        SCALE["unet_lr_scale<br/>multiplier for UNet"]
        UNET_LR["UNet LR = base × scale"]
    end
    
    subgraph "Optimizer"
        ADAMW["AdamW optimizer<br/>weight_decay, betas, eps"]
        PARAM_GROUPS["Parameter groups:<br/>1. UNet with scaled LR<br/>2. Others with base LR"]
    end
    
    subgraph "Scheduler"
        SCHED["get_scheduler()<br/>warmup + decay"]
        WARMUP["lr_warmup_steps"]
    end
    
    UNET_P --> PARAM_GROUPS
    OTHER_P --> PARAM_GROUPS
    BASE --> UNET_LR
    SCALE --> UNET_LR
    BASE --> PARAM_GROUPS
    UNET_LR --> PARAM_GROUPS
    PARAM_GROUPS --> ADAMW
    ADAMW --> SCHED
    WARMUP --> SCHED
```

**Optimizer Setup**

The optimizer is configured at [fastcomposer/train.py:195-209]() with two parameter groups:

```python
optimizer = optimizer_cls(
    [
        {"params": unet_params, "lr": args.learning_rate * args.unet_lr_scale},
        {"params": other_params, "lr": args.learning_rate},
    ],
    betas=(args.adam_beta1, args.adam_beta2),
    weight_decay=args.adam_weight_decay,
    eps=args.adam_epsilon,
)
```

### Parameter Groups

1. **UNet Parameters**: Receives `learning_rate × unet_lr_scale` (default scale = 1.0 in [scripts/run_training.sh:28]())
2. **Other Parameters**: PostFuse module, text encoder, image encoder receive base `learning_rate`

### Learning Rate Scheduling

A learning rate scheduler is created at [fastcomposer/train.py:250-255]() with warmup and decay:

```python
lr_scheduler = get_scheduler(
    args.lr_scheduler,
    optimizer=optimizer,
    num_warmup_steps=args.lr_warmup_steps * args.gradient_accumulation_steps,
    num_training_steps=args.max_train_steps * args.gradient_accumulation_steps,
)
```

The scheduler steps after each optimizer update at [fastcomposer/train.py:380]().

Sources: [fastcomposer/train.py:195-209](), [scripts/run_training.sh:28](), [fastcomposer/train.py:250-255](), [fastcomposer/train.py:380]()

---

## Checkpoint Management

The training system implements sophisticated checkpoint management with periodic saving and optional cleanup:

### Checkpoint Saving

Checkpoints are saved every `checkpointing_steps` (default: 200 in [scripts/run_training.sh:29]()) at [fastcomposer/train.py:401-409]():

```python
if global_step % args.checkpointing_steps == 0 and accelerator.is_local_main_process:
    save_path = os.path.join(args.output_dir, f"checkpoint-{global_step}")
    accelerator.save_state(save_path)
    logger.info(f"Saved state to {save_path}")
```

Each checkpoint directory contains:
- Model weights for all trainable components
- Optimizer state
- Learning rate scheduler state
- Random number generator states
- EMA weights (if enabled) via [fastcomposer/train.py:263-264]()

### Checkpoint Cleanup

To manage storage, the `--keep_only_last_checkpoint` flag enables automatic cleanup at [fastcomposer/train.py:410-422]():

```python
if args.keep_only_last_checkpoint:
    for file in os.listdir(args.output_dir):
        if file.startswith("checkpoint") and file != os.path.basename(save_path):
            ckpt_num = int(file.split("-")[1])
            if args.keep_interval is None or ckpt_num % args.keep_interval != 0:
                logger.info(f"Removing {file}")
                shutil.rmtree(os.path.join(args.output_dir, file))
```

The `--keep_interval` parameter (default: 10000 in [scripts/run_training.sh:33]()) preserves checkpoints at regular intervals (e.g., every 10000 steps) even when cleanup is enabled.

### Resume Training

Training can resume from a previous checkpoint using `--resume_from_checkpoint` at [fastcomposer/train.py:304-333]():

```python
if args.resume_from_checkpoint:
    if args.resume_from_checkpoint != "latest":
        path = os.path.basename(args.resume_from_checkpoint)
    else:
        # Get the most recent checkpoint
        dirs = os.listdir(args.output_dir)
        dirs = [d for d in dirs if d.startswith("checkpoint")]
        dirs = sorted(dirs, key=lambda x: int(x.split("-")[1]))
        path = dirs[-1] if len(dirs) > 0 else None
```

The script automatically finds the latest checkpoint when `--resume_from_checkpoint latest` is specified (as in [scripts/run_training.sh:54]()).

### Final Pipeline Export

After training completes, the model is exported as a Diffusers pipeline at [fastcomposer/train.py:437-445]():

```python
accelerator.wait_for_everyone()
if accelerator.is_main_process:
    model = accelerator.unwrap_model(model)
    if args.use_ema:
        model.ema_param.copy_to(model.unet.parameters())
    
    pipeline = model.to_pipeline()
    pipeline.save_pretrained(args.output_dir)
```

This creates a `pytorch_model.bin` file that can be loaded for inference without needing the training code.

Sources: [scripts/run_training.sh:29](), [fastcomposer/train.py:401-409](), [fastcomposer/train.py:263-264](), [fastcomposer/train.py:410-422](), [scripts/run_training.sh:33](), [fastcomposer/train.py:304-333](), [scripts/run_training.sh:54](), [fastcomposer/train.py:437-445]()

---

## Training Data Flow

The following diagram shows how training data flows through the system from dataset initialization to model input:

```mermaid
graph TB
    subgraph "Dataset Loading"
        FFHQ["FFHQ dataset path<br/>data/ffhq_wild_files"]
        TYPES["object_types filter<br/>e.g., 'person'"]
    end
    
    subgraph "Transform Pipeline"
        TRAIN_TRANS["get_train_transforms_with_segmap()<br/>Image + segmap transforms"]
        OBJ_TRANS["get_object_transforms()<br/>Object-specific transforms"]
        OBJ_PROC["get_object_processor()<br/>Background handling"]
    end
    
    subgraph "Dataset Construction"
        FC_DATASET["FastComposerDataset<br/>__init__ + __getitem__"]
        PARAMS["max_num_objects=4<br/>object_appear_prob=0.9<br/>uncondition_prob=0.1<br/>text_only_prob"]
    end
    
    subgraph "DataLoader"
        LOADER["get_data_loader()<br/>train_batch_size=16"]
        DIST["Distributed sampling<br/>across 8 GPUs"]
    end
    
    subgraph "Training Batch"
        BATCH["Batch dict:<br/>pixel_values<br/>input_ids<br/>object_pixel_values<br/>image_token_mask<br/>segmentation_mask"]
    end
    
    FFHQ --> FC_DATASET
    TYPES --> FC_DATASET
    TRAIN_TRANS --> FC_DATASET
    OBJ_TRANS --> FC_DATASET
    OBJ_PROC --> FC_DATASET
    PARAMS --> FC_DATASET
    FC_DATASET --> LOADER
    LOADER --> DIST
    DIST --> BATCH
```

**Data Pipeline Configuration**

The data pipeline is initialized at [fastcomposer/train.py:211-239]():

1. **Transform Creation** ([train.py:211-213]()): Separate transforms for full images with segmaps, object crops, and object background processing
2. **Dataset Instantiation** ([train.py:221-237]()): `FastComposerDataset` with probabilistic conditioning parameters
3. **DataLoader Creation** ([train.py:239]()): Wraps dataset with distributed sampling

The dataset applies several probabilistic strategies during training:
- `object_appear_prob=0.9`: Objects appear in 90% of samples
- `uncondition_prob=0.1`: 10% of samples are fully unconditioned (for classifier-free guidance)
- `text_only_prob`: Probability of text-only conditioning without object images
- `mask_loss_prob=0.5`: 50% of batches include mask supervision

These probabilities enable the model to learn classifier-free guidance and handle various conditioning scenarios during inference.

Sources: [fastcomposer/train.py:211-239](), [scripts/run_training.sh:38-50]()

---

## Experiment Tracking

Training progress is tracked using Weights & Biases integration:

### Tracker Initialization

The tracker is initialized at [fastcomposer/train.py:277-278]() on the main process:

```python
if accelerator.is_main_process:
    accelerator.init_trackers("FastComposer", config=vars(args))
```

### Logged Metrics

Three primary metrics are logged at [fastcomposer/train.py:389-396]():

```python
accelerator.log(
    {
        "train_loss": train_loss,
        "denoise_loss": denoise_loss,
        "localization_loss": localization_loss,
    },
    step=global_step,
)
```

The progress bar also displays real-time metrics at [fastcomposer/train.py:424-432]():
- `l_noise`: Instantaneous denoising loss
- `l_loc`: Instantaneous localization loss (when enabled)
- `lr`: Current learning rate

### Environment Configuration

The experiment name is set via environment variable in [scripts/run_training.sh:1-2]():

```bash
export WANDB_NAME=postfuse-localize-ffhq-1_5-1e-5
export WANDB_DISABLE_SERVICE=true
```

Sources: [fastcomposer/train.py:277-278](), [fastcomposer/train.py:389-396](), [fastcomposer/train.py:424-432](), [scripts/run_training.sh:1-2]()

---

