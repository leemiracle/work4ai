<!-- source: DeepWiki mcp.deepwiki.com · repo ysharma3501/LuxTTS · page 5 Training · fetched 2026-11-12 -->

# Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- requirements.txt
- zipvoice/bin/train_zipvoice.py

</details>



## Purpose and Scope

This page provides a complete guide to training ZipVoice models using prepared datasets. It covers the training script usage, core components, and the training workflow from initialization to checkpoint saving. For detailed information on training configuration parameters, see [Training Configuration](#5.1). For in-depth explanation of the training loop mechanics and loss function, see [Training Process](#5.2). For checkpoint management strategies, see [Checkpoint Management](#5.3).

Training in LuxTTS uses flow matching loss to train neural speech synthesis models. The system supports distributed data parallel (DDP) training across multiple GPUs, mixed precision (FP16) training, and comprehensive monitoring via TensorBoard.

**Prerequisites**: Before training, you must complete the data preparation pipeline:
1. Manifest generation (see [Dataset Format and Manifest Generation](#4.1))
2. Tokenization (see [Tokenization](#4.2))
3. Feature extraction (see [Feature Extraction](#4.3))

---

## Training Script Overview

The main training script is located at [zipvoice/bin/train_zipvoice.py](). It orchestrates model initialization, data loading, distributed training setup, and the training loop.

### Basic Usage

```bash
python3 -m zipvoice.bin.train_zipvoice \
    --world-size 8 \
    --use-fp16 1 \
    --num-epochs 11 \
    --max-duration 500 \
    --lr-hours 30000 \
    --model-config conf/zipvoice_base.json \
    --tokenizer emilia \
    --token-file "data/tokens_emilia.txt" \
    --dataset emilia \
    --manifest-dir data/fbank \
    --exp-dir exp/zipvoice
```

**Sources**: [zipvoice/bin/train_zipvoice.py:19-36]()

---

## Training Architecture

The following diagram shows the core components and their relationships in the training system:

```mermaid
graph TB
    subgraph "Entry Point"
        MAIN["main()<br/>train_zipvoice.py:1113"]
        RUN["run(rank, world_size, args)<br/>train_zipvoice.py:860"]
    end
    
    subgraph "Initialization"
        PARAMS["get_params()<br/>AttributeDict"]
        MODEL_INIT["ZipVoice model<br/>train_zipvoice.py:920"]
        OPT["ScaledAdam optimizer<br/>train_zipvoice.py:945"]
        SCHED["Eden/FixedLRScheduler<br/>train_zipvoice.py:958-962"]
        SCALER["GradScaler<br/>train_zipvoice.py:964"]
    end
    
    subgraph "Data Loading"
        DATAMOD["TtsDataModule<br/>train_zipvoice.py:999"]
        TRAIN_CUTS["train_cuts<br/>CutSet"]
        DEV_CUTS["dev_cuts<br/>CutSet"]
        TRAIN_DL["train_dl<br/>DataLoader"]
        VALID_DL["valid_dl<br/>DataLoader"]
    end
    
    subgraph "Training Loop"
        TRAIN_EPOCH["train_one_epoch()<br/>train_zipvoice.py:488"]
        COMPUTE_LOSS["compute_fbank_loss()<br/>train_zipvoice.py:425"]
        VALID["compute_validation_loss()<br/>train_zipvoice.py:724"]
        UPDATE_AVG["update_averaged_model()<br/>train_zipvoice.py:639"]
    end
    
    subgraph "Outputs"
        CKPT["Checkpoints<br/>epoch-N.pt"]
        TB["TensorBoard logs<br/>exp_dir/tensorboard"]
    end
    
    MAIN --> RUN
    RUN --> PARAMS
    RUN --> MODEL_INIT
    RUN --> OPT
    RUN --> SCHED
    RUN --> SCALER
    RUN --> DATAMOD
    
    DATAMOD --> TRAIN_CUTS
    DATAMOD --> DEV_CUTS
    TRAIN_CUTS --> TRAIN_DL
    DEV_CUTS --> VALID_DL
    
    RUN --> TRAIN_EPOCH
    TRAIN_EPOCH --> COMPUTE_LOSS
    TRAIN_EPOCH --> VALID
    TRAIN_EPOCH --> UPDATE_AVG
    
    TRAIN_EPOCH --> CKPT
    TRAIN_EPOCH --> TB
    
    OPT -.optimizes.-> MODEL_INIT
    SCHED -.schedules LR for.-> OPT
    SCALER -.scales gradients for.-> OPT
```

**Sources**: [zipvoice/bin/train_zipvoice.py:860-1130]()

---

## Key Training Parameters

The training script accepts numerous command-line arguments. The most important parameters are:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--world-size` | int | 1 | Number of GPUs for DDP training |
| `--num-epochs` | int | 11 | Number of training epochs |
| `--num-iters` | int | 0 | Train for N iterations (overrides epochs if > 0) |
| `--start-epoch` | int | 1 | Resume from this epoch |
| `--exp-dir` | str | exp/zipvoice | Experiment directory for outputs |
| `--base-lr` | float | 0.02 | Base learning rate |
| `--lr-hours` | float | 0 | Learning rate schedule based on training hours |
| `--lr-epochs` | float | 10 | Learning rate schedule based on epochs |
| `--use-fp16` | bool | True | Enable mixed precision (FP16) training |
| `--max-duration` | float | - | Maximum batch duration (from TtsDataModule) |
| `--save-every-n` | int | 5000 | Save checkpoint every N batches |
| `--keep-last-k` | int | 30 | Keep only last K checkpoints |
| `--average-period` | int | 200 | Update averaged model every N batches |

**Sources**: [zipvoice/bin/train_zipvoice.py:98-372]()

### Dataset and Model Configuration

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--dataset` | str | emilia | Dataset name: emilia, libritts, or custom |
| `--train-manifest` | str | - | Path to training manifest (for custom dataset) |
| `--dev-manifest` | str | - | Path to validation manifest (for custom dataset) |
| `--min-len` | float | 1.0 | Minimum audio length (seconds) |
| `--max-len` | float | 30.0 | Maximum audio length (seconds) |
| `--model-config` | str | conf/zipvoice_base.json | Model configuration JSON file |
| `--tokenizer` | str | emilia | Tokenizer type: emilia, libritts, espeak, simple |
| `--token-file` | str | data/tokens_emilia.txt | Token-to-ID mapping file |
| `--feat-scale` | float | 0.1 | Feature scaling factor |
| `--condition-drop-ratio` | float | 0.2 | Text condition dropout rate during training |

**Sources**: [zipvoice/bin/train_zipvoice.py:293-370]()

---

## Training Workflow

The following diagram illustrates the complete training workflow from script invocation to final checkpoint:

```mermaid
flowchart TD
    START["Script Invoked<br/>train_zipvoice.py"]
    PARSE["Parse Arguments<br/>get_parser()"]
    SETUP_PARAMS["Initialize Parameters<br/>get_params()"]
    
    subgraph "Distributed Setup"
        CHECK_WS{"world_size > 1?"}
        SPAWN["mp.spawn()<br/>Launch processes"]
        SETUP_DIST["setup_dist()<br/>Initialize DDP"]
    end
    
    subgraph "Model & Optimizer Setup"
        LOAD_CONFIG["Load model_config JSON<br/>train_zipvoice.py:878-881"]
        INIT_TOK["Initialize Tokenizer<br/>train_zipvoice.py:903-911"]
        CREATE_MODEL["Create ZipVoice model<br/>train_zipvoice.py:920-923"]
        LOAD_CKPT{"checkpoint provided?"}
        RESUME{"start_epoch > 1?"}
        CREATE_OPT["Create ScaledAdam<br/>train_zipvoice.py:945-953"]
        CREATE_SCHED["Create LR Scheduler<br/>train_zipvoice.py:957-962"]
    end
    
    subgraph "Data Loading"
        INIT_DATAMOD["TtsDataModule(args)<br/>train_zipvoice.py:999"]
        LOAD_CUTS["Load train/dev CutSets<br/>train_zipvoice.py:1000-1022"]
        FILTER["Filter by duration<br/>train_zipvoice.py:1006"]
        TOKENIZE["Tokenize on-the-fly<br/>train_zipvoice.py:1032-1034"]
        CREATE_DL["Create DataLoaders<br/>train_zipvoice.py:1036-1038"]
    end
    
    subgraph "Training Loop"
        EPOCH_LOOP["for epoch in range()"]
        TRAIN_ONE["train_one_epoch()<br/>train_zipvoice.py:1063-1075"]
        BATCH_LOOP["for batch in train_dl"]
        FORWARD["compute_fbank_loss()<br/>train_zipvoice.py:601-608"]
        BACKWARD["scaler.scale(loss).backward()<br/>train_zipvoice.py:612"]
        STEP_OPT["optimizer.step()<br/>train_zipvoice.py:623"]
        VALIDATE{"validation time?"}
        RUN_VALID["compute_validation_loss()<br/>train_zipvoice.py:567-585"]
        SAVE_CKPT{"save checkpoint?"}
        SAVE["save_checkpoint()<br/>train_zipvoice.py:1085-1095"]
    end
    
    END["Training Complete"]
    
    START --> PARSE
    PARSE --> SETUP_PARAMS
    SETUP_PARAMS --> CHECK_WS
    CHECK_WS -->|Yes| SPAWN
    CHECK_WS -->|No| LOAD_CONFIG
    SPAWN --> SETUP_DIST
    SETUP_DIST --> LOAD_CONFIG
    
    LOAD_CONFIG --> INIT_TOK
    INIT_TOK --> CREATE_MODEL
    CREATE_MODEL --> LOAD_CKPT
    LOAD_CKPT -->|Yes| RESUME
    LOAD_CKPT -->|No| RESUME
    RESUME -->|Yes| CREATE_OPT
    RESUME -->|No| CREATE_OPT
    CREATE_OPT --> CREATE_SCHED
    
    CREATE_SCHED --> INIT_DATAMOD
    INIT_DATAMOD --> LOAD_CUTS
    LOAD_CUTS --> FILTER
    FILTER --> TOKENIZE
    TOKENIZE --> CREATE_DL
    
    CREATE_DL --> EPOCH_LOOP
    EPOCH_LOOP --> TRAIN_ONE
    TRAIN_ONE --> BATCH_LOOP
    BATCH_LOOP --> FORWARD
    FORWARD --> BACKWARD
    BACKWARD --> STEP_OPT
    STEP_OPT --> VALIDATE
    VALIDATE -->|Yes| RUN_VALID
    VALIDATE -->|No| SAVE_CKPT
    RUN_VALID --> SAVE_CKPT
    SAVE_CKPT -->|Yes| SAVE
    SAVE_CKPT -->|No| BATCH_LOOP
    SAVE --> BATCH_LOOP
    BATCH_LOOP -->|Next epoch| EPOCH_LOOP
    BATCH_LOOP -->|Done| END
```

**Sources**: [zipvoice/bin/train_zipvoice.py:860-1130]()

---

## Core Training Components

### Model Initialization

The training script creates a `ZipVoice` model instance using configuration from a JSON file:

```python
# Load configuration
with open(params.model_config, "r") as f:
    model_config = json.load(f)

# Create model
model = ZipVoice(
    **model_config["model"],
    **tokenizer_config,
)
```

The model is then moved to the appropriate device and wrapped with DDP if using multi-GPU training:

```python
model = model.to(params.device)
if world_size > 1:
    model = DDP(model, device_ids=[rank], find_unused_parameters=True)
```

**Sources**: [zipvoice/bin/train_zipvoice.py:878-881](), [zipvoice/bin/train_zipvoice.py:920-943]()

### Optimizer: ScaledAdam

The training uses `ScaledAdam`, a custom optimizer variant that provides better training stability:

```python
optimizer = ScaledAdam(
    get_parameter_groups_with_lrs(
        model,
        lr=params.base_lr,
        include_names=True,
    ),
    lr=params.base_lr,
    clipping_scale=2.0,
)
```

**Sources**: [zipvoice/bin/train_zipvoice.py:945-953](), [zipvoice/utils/optim.py]()

### Learning Rate Scheduler

Two scheduler types are supported:

1. **Eden Scheduler** (default): Adaptive learning rate decay based on training progress
2. **FixedLRScheduler**: For fine-tuning with constant learning rate

The scheduler can be configured to decay based on either epochs or training hours:

```python
if params.finetune:
    scheduler = FixedLRScheduler(optimizer)
elif params.lr_hours > 0:
    scheduler = Eden(optimizer, params.lr_batches, params.lr_hours)
else:
    scheduler = Eden(optimizer, params.lr_batches, params.lr_epochs)
```

**Sources**: [zipvoice/bin/train_zipvoice.py:957-962](), [zipvoice/utils/lr_scheduler.py]()

### Gradient Scaler

For mixed precision training, a `GradScaler` manages gradient scaling:

```python
scaler = create_grad_scaler(enabled=params.use_fp16)
```

The scaler automatically adjusts its scale factor during training to prevent underflow/overflow in FP16 computations.

**Sources**: [zipvoice/bin/train_zipvoice.py:964](), [zipvoice/utils/common.py]()

---

## Data Loading Pipeline

The training script uses `TtsDataModule` to load and prepare data:

```mermaid
graph LR
    subgraph "Data Selection"
        DATASET{"dataset type?"}
        EMILIA["Emilia<br/>EN + ZH mix"]
        LIBRITTS["LibriTTS"]
        CUSTOM["Custom manifest"]
    end
    
    subgraph "Processing"
        FILTER["Filter by duration<br/>remove_short_and_long_utt()"]
        TOKENIZE["Tokenize text<br/>tokenize_text()"]
    end
    
    subgraph "Output"
        CUTSET["CutSet with tokens"]
        DATALOADER["DataLoader<br/>Dynamic batching"]
    end
    
    DATASET -->|emilia| EMILIA
    DATASET -->|libritts| LIBRITTS
    DATASET -->|custom| CUSTOM
    
    EMILIA --> FILTER
    LIBRITTS --> FILTER
    CUSTOM --> FILTER
    
    FILTER --> TOKENIZE
    TOKENIZE --> CUTSET
    CUTSET --> DATALOADER
```

### Dataset Selection

The script supports three dataset modes:

**Emilia Dataset** (default): Mixes English and Chinese subsets with specified weights:
```python
train_cuts = CutSet.mux(
    datamodule.train_emilia_EN_cuts(),
    datamodule.train_emilia_ZH_cuts(),
    weights=[46000, 49000],
)
```

**LibriTTS Dataset**: Uses English-only LibriTTS data:
```python
train_cuts = datamodule.train_libritts_cuts()
```

**Custom Dataset**: Loads from user-specified manifest paths:
```python
train_cuts = datamodule.train_custom_cuts(params.train_manifest)
dev_cuts = datamodule.dev_custom_cuts(params.dev_manifest)
```

**Sources**: [zipvoice/bin/train_zipvoice.py:1000-1022]()

### Duration Filtering

Utterances are filtered to remove those outside the specified duration range:

```python
def remove_short_and_long_utt(c: Cut, min_len: float, max_len: float):
    if c.duration < min_len or c.duration > max_len:
        return False
    return True

train_cuts = train_cuts.filter(_remove_short_and_long_utt)
```

**Sources**: [zipvoice/bin/train_zipvoice.py:990-997](), [zipvoice/bin/train_zipvoice.py:1006]()

### Tokenization

Text is tokenized on-the-fly if not pre-computed:

```python
def tokenize_text(c: Cut, tokenizer):
    if hasattr(c.supervisions[0], "tokens"):
        tokens = tokenizer.tokens_to_token_ids([c.supervisions[0].tokens])
    else:
        tokens = tokenizer.texts_to_token_ids([c.supervisions[0].text])
    c.supervisions[0].tokens = tokens[0]
    return c

train_cuts = train_cuts.map(_tokenize_text)
```

**Sources**: [zipvoice/bin/train_zipvoice.py:851-857](), [zipvoice/bin/train_zipvoice.py:1033]()

---

## Loss Computation: Flow Matching

The core of training is the flow matching loss, computed in `compute_fbank_loss()`:

```mermaid
graph TB
    INPUT["Input Batch<br/>features, features_lens, tokens"]
    NOISE["Generate Noise<br/>torch.randn_like(features)"]
    SAMPLE_T["Sample time t<br/>uniform [0,1] or linspace"]
    
    subgraph "Forward Pass"
        MODEL_CALL["model(tokens, features,<br/>features_lens, noise, t,<br/>condition_drop_ratio)"]
        FLOW_MATCH["Flow Matching Loss<br/>Computed inside model"]
    end
    
    LOSS["Loss (scalar)<br/>Mean over batch"]
    METRICS["MetricsTracker<br/>frames, loss"]
    
    INPUT --> NOISE
    INPUT --> SAMPLE_T
    NOISE --> MODEL_CALL
    SAMPLE_T --> MODEL_CALL
    INPUT --> MODEL_CALL
    MODEL_CALL --> FLOW_MATCH
    FLOW_MATCH --> LOSS
    LOSS --> METRICS
```

### Training vs Validation Time Sampling

The function behaves differently for training and validation:

**Training**: Time `t` is sampled randomly from uniform distribution
```python
if is_training:
    t = torch.rand(batch_size, 1, 1, device=device)
```

**Validation**: Time `t` uses a fixed linspace for consistent evaluation
```python
else:
    t = (
        (torch.arange(batch_size, device=device) / batch_size)
        .unsqueeze(1)
        .unsqueeze(2)
    )
```

**Sources**: [zipvoice/bin/train_zipvoice.py:425-485](), [zipvoice/bin/train_zipvoice.py:459-467]()

### Condition Dropout

During training, text conditions are randomly dropped with probability `condition_drop_ratio` (default 0.2). This improves model robustness and enables unconditional generation capabilities.

**Sources**: [zipvoice/bin/train_zipvoice.py:301-305](), [zipvoice/bin/train_zipvoice.py:476]()

---

## Training Loop Details

The main training loop in `train_one_epoch()` processes batches and handles validation, checkpointing, and logging:

### Batch Processing

For each batch, the training performs:

1. **Prepare inputs**: Convert batch data to tensors on correct device
   ```python
   tokens, features, features_lens = prepare_input(
       params=params,
       batch=batch,
       device=device,
       return_tokens=True,
       return_feature=True,
   )
   ```

2. **Forward pass with autocast**: Compute loss with optional FP16
   ```python
   with torch_autocast(dtype=torch.float16, enabled=params.use_fp16):
       loss, loss_info = compute_fbank_loss(...)
   ```

3. **Backward pass**: Scale and backpropagate gradients
   ```python
   scaler.scale(loss).backward()
   ```

4. **Optimizer step**: Update parameters with scaled gradients
   ```python
   scheduler.step_batch(params.batch_idx_train)
   scaler.step(optimizer)
   scaler.update()
   optimizer.zero_grad()
   ```

**Sources**: [zipvoice/bin/train_zipvoice.py:591-625]()

### Validation

Validation runs either:
- At the start of each epoch (if `--valid-by-epoch` is True)
- Every `save_every_n` batches (if `--valid-by-epoch` is False)

The validation process:
```python
def compute_validation_loss(
    params: AttributeDict,
    model: Union[nn.Module, DDP],
    valid_dl: torch.utils.data.DataLoader,
    world_size: int = 1,
) -> MetricsTracker:
    model.eval()
    tot_loss = MetricsTracker()
    
    for batch_idx, batch in enumerate(valid_dl):
        # Compute loss without gradients
        loss, loss_info = compute_fbank_loss(
            ..., is_training=False
        )
        tot_loss = tot_loss + loss_info
    
    if world_size > 1:
        tot_loss.reduce(loss.device)  # Synchronize across GPUs
    
    return tot_loss
```

**Sources**: [zipvoice/bin/train_zipvoice.py:724-766]()

### Checkpoint Saving

Checkpoints are saved in two scenarios:

1. **Periodic**: Every `save_every_n` batches
   ```python
   if params.batch_idx_train % params.save_every_n == 0:
       save_checkpoint_with_global_batch_idx(...)
       remove_checkpoints(out_dir=params.exp_dir, topk=params.keep_last_k, ...)
   ```

2. **End of epoch**: After each epoch completes
   ```python
   filename = params.exp_dir / f"epoch-{params.cur_epoch}.pt"
   save_checkpoint(filename=filename, ...)
   ```

Each checkpoint contains:
- Model state dict
- Optimizer state dict
- Scheduler state dict
- Gradient scaler state dict
- Training parameters
- Current epoch and batch index

**Sources**: [zipvoice/bin/train_zipvoice.py:645-665](), [zipvoice/bin/train_zipvoice.py:1084-1104]()

### Model Averaging

An exponential moving average (EMA) model is maintained and updated every `average_period` batches:

```python
if params.batch_idx_train % params.average_period == 0:
    update_averaged_model(
        params=params,
        model_cur=model,
        model_avg=model_avg,
    )
```

The averaging formula is:
```
model_avg = model * (average_period / batch_idx_train) + 
            model_avg * ((batch_idx_train - average_period) / batch_idx_train)
```

The averaged model typically has better generalization and is used for inference.

**Sources**: [zipvoice/bin/train_zipvoice.py:634-643](), [zipvoice/bin/train_zipvoice.py:274-283]()

---

## TensorBoard Monitoring

When `--tensorboard` is enabled, training metrics are logged to TensorBoard:

### Logged Metrics

| Metric | Scope | Description |
|--------|-------|-------------|
| `train/learning_rate` | Per batch | Current learning rate |
| `train/current_loss` | Per batch | Loss for current batch |
| `train/current_frames` | Per batch | Number of frames in current batch |
| `train/tot_loss` | Per batch | Rolling average loss |
| `train/tot_frames` | Per batch | Rolling average frames |
| `train/grad_scale` | Per batch | Gradient scaler value (if FP16) |
| `train/valid_loss` | Per validation | Validation loss |
| `train/valid_frames` | Per validation | Validation frames |
| `train/epoch` | Per epoch | Current epoch number |

### Accessing Logs

TensorBoard logs are saved to `{exp_dir}/tensorboard/`. View them with:
```bash
tensorboard --logdir exp/zipvoice/tensorboard
```

**Sources**: [zipvoice/bin/train_zipvoice.py:702-715](), [zipvoice/bin/train_zipvoice.py:892-895]()

---

## Distributed Training Setup

For multi-GPU training, the script uses PyTorch's Distributed Data Parallel (DDP):

### Launch Process

```python
if world_size > 1:
    mp.spawn(run, args=(world_size, args), nprocs=world_size, join=True)
else:
    run(rank=0, world_size=1, args=args)
```

Each process initializes its distributed environment:
```python
if world_size > 1:
    setup_dist(rank, world_size, params.master_port)
```

And wraps the model with DDP:
```python
if world_size > 1:
    model = DDP(model, device_ids=[rank], find_unused_parameters=True)
```

**Sources**: [zipvoice/bin/train_zipvoice.py:1119-1124](), [zipvoice/bin/train_zipvoice.py:884-885](), [zipvoice/bin/train_zipvoice.py:941-943]()

### Synchronization

- **Gradient synchronization**: Automatic via DDP
- **Validation metrics**: Manually synchronized with `tot_loss.reduce(device)`
- **Checkpointing**: Only rank 0 saves best-model checkpoints
- **Cleanup**: `cleanup_dist()` called at end of training

**Sources**: [zipvoice/bin/train_zipvoice.py:758-759](), [zipvoice/bin/train_zipvoice.py:1097-1104](), [zipvoice/bin/train_zipvoice.py:1108-1110]()

---

## Training Output Files

Training produces the following outputs in the experiment directory:

### File Structure

```
exp/zipvoice/
├── model.json                    # Copy of model configuration
├── tokens.txt                    # Copy of token file
├── log/
│   └── log-train-*              # Training logs
├── tensorboard/                  # TensorBoard event files
├── epoch-1.pt                    # Epoch checkpoints
├── epoch-2.pt
├── ...
├── checkpoint-5000.pt           # Periodic checkpoints
├── checkpoint-10000.pt
├── ...
├── best-train-loss.pt           # Best training loss checkpoint
└── best-valid-loss.pt           # Best validation loss checkpoint
```

### Checkpoint Contents

Each `.pt` file contains:
- `model`: Model state dict
- `model_avg`: Averaged model state dict (if rank 0)
- `optimizer`: Optimizer state dict
- `scheduler`: LR scheduler state dict
- `sampler`: Data sampler state dict (for resuming)
- `grad_scaler`: Gradient scaler state dict
- All training parameters from `params`

**Sources**: [zipvoice/bin/train_zipvoice.py:887-889](), [zipvoice/utils/checkpoint.py]()

---

## Resuming Training

To resume training from a checkpoint, use `--start-epoch`:

```bash
python3 -m zipvoice.bin.train_zipvoice \
    --start-epoch 5 \
    --exp-dir exp/zipvoice \
    [other parameters...]
```

The script automatically loads `epoch-{start_epoch-1}.pt` and restores:
- Model weights
- Optimizer state
- LR scheduler state
- Gradient scaler state
- Training progress counters

**Sources**: [zipvoice/bin/train_zipvoice.py:137-146](), [zipvoice/bin/train_zipvoice.py:936-938](), [zipvoice/bin/train_zipvoice.py:966-979]()

---

## Advanced Features

### OOM Detection

Scan for out-of-memory errors before training with `--scan-oom`:
```bash
python3 -m zipvoice.bin.train_zipvoice --scan-oom 1 [other parameters...]
```

This tests pessimistic batches (largest based on various criteria) to identify memory issues early.

**Sources**: [zipvoice/bin/train_zipvoice.py:227-231](), [zipvoice/bin/train_zipvoice.py:798-848]()

### Diagnostic Mode

Print model activation statistics with `--print-diagnostics`:
```bash
python3 -m zipvoice.bin.train_zipvoice --print-diagnostics 1 [other parameters...]
```

Runs 5 batches, collects statistics, prints diagnostics, and exits.

**Sources**: [zipvoice/bin/train_zipvoice.py:220-224](), [zipvoice/bin/train_zipvoice.py:981-985]()

### Infinite Value Checking

Enable hooks to detect infinite gradients/outputs with `--inf-check`:
```bash
python3 -m zipvoice.bin.train_zipvoice --inf-check 1 [other parameters...]
```

Useful for debugging numerical instabilities during training.

**Sources**: [zipvoice/bin/train_zipvoice.py:234-238](), [zipvoice/bin/train_zipvoice.py:987-988]()

---

## Dependencies

The training system requires the following key dependencies from [requirements.txt]():

| Dependency | Purpose |
|------------|---------|
| `torch` | PyTorch framework for model training |
| `torchaudio` | Audio processing utilities |
| `lhotse` | Speech data management and batching |
| `tensorboard` | Training visualization and logging |
| `numpy` | Numerical operations |

**Sources**: [requirements.txt:3-9]()

---

