<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/nanoGPT · page 3 Training System · fetched 2026-11-26 -->

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train.py](train.py)

</details>



## Purpose and Scope

This document describes the training system implemented in [train.py](). The training system orchestrates model initialization, data loading, optimization, evaluation, and checkpointing. It supports single-GPU, multi-GPU (DDP), and multi-node distributed training.

Related documentation: [Model Architecture](#2) covers the `GPT` class and transformer components. [Data Preparation](#4) describes how binary training files are generated. [Configuration System](#5) explains how training parameters are controlled.

## System Architecture

The training script [train.py]() implements a standard deep learning training pipeline with approximately 300 lines of code. It handles model initialization (from scratch, checkpoint, or pretrained GPT-2), data loading via memory-mapped files, optimization with AdamW, and distributed training via PyTorch DDP.

### Title: Training System Component Flow

```mermaid
flowchart TB
    Config["configurator.py\nCommand-line overrides"] --> Init["Model Initialization\ninit_from: scratch/resume/gpt2*"]
    
    DataFiles["Binary data files\ntrain.bin, val.bin"] --> GetBatch["get_batch(split)\nMemory-mapped loading"]
    
    Init --> Model["GPT model instance"]
    Model --> Optimizer["optimizer\nAdamW via configure_optimizers()"]
    
    GetBatch --> Loop["Training loop\niter_num: 0 to max_iters"]
    Model --> Loop
    Optimizer --> Loop
    
    Loop --> Forward["Forward pass\nmodel(X, Y) → logits, loss"]
    Forward --> Backward["Backward pass\nscaler.scale(loss).backward()"]
    Backward --> GradClip["Gradient clipping\ntorch.nn.utils.clip_grad_norm_()"]
    GradClip --> OptStep["Optimizer step\nscaler.step(optimizer)"]
    
    OptStep --> Eval{"iter_num % eval_interval?"}
    Eval -->|"Yes"| EstLoss["estimate_loss()\nEvaluate train/val"]
    EstLoss --> Checkpoint["Save checkpoint\nckpt.pt in out_dir"]
    
    Eval -->|"No"| Loop
    Checkpoint --> Loop
```

Sources: [train.py:1-337]()

## Configuration and Initialization

The training script defines default configuration variables in the global namespace [train.py:32-75](). These defaults target GPT-2 (124M) training on OpenWebText. The [configurator.py]() script can override any configuration variable via command-line arguments or config files (see [Configuration System](#5)).

### Key Configuration Variables

| Variable | Default | Purpose |
|----------|---------|---------|
| `out_dir` | `'out'` | Checkpoint save directory |
| `dataset` | `'openwebtext'` | Dataset name (maps to `data/{dataset}/`) |
| `batch_size` | `12` | Micro-batch size per GPU |
| `block_size` | `1024` | Maximum sequence length |
| `gradient_accumulation_steps` | `40` | Number of micro-batches before optimizer step |
| `n_layer` | `12` | Number of transformer blocks |
| `n_head` | `12` | Number of attention heads |
| `n_embd` | `768` | Embedding dimension |
| `learning_rate` | `6e-4` | Maximum learning rate |
| `max_iters` | `600000` | Total training iterations |
| `weight_decay` | `1e-1` | AdamW weight decay |
| `beta1`, `beta2` | `0.9`, `0.95` | AdamW beta parameters |
| `grad_clip` | `1.0` | Gradient clipping threshold |
| `warmup_iters` | `2000` | Learning rate warmup iterations |
| `lr_decay_iters` | `600000` | Learning rate decay schedule length |
| `dtype` | `'bfloat16'` or `'float16'` | Training precision |
| `compile` | `True` | Use `torch.compile()` |

Sources: [train.py:32-74]()

### Model Initialization Modes

The `init_from` variable [train.py:41]() controls model initialization. Three modes are supported:

**Title: Model Initialization Flow**

```mermaid
flowchart TD
    InitFrom["init_from variable"]
    
    InitFrom --> Scratch{"init_from == 'scratch'"}
    InitFrom --> Resume{"init_from == 'resume'"}
    InitFrom --> GPT2{"init_from.startswith('gpt2')"}
    
    Scratch -->|"Yes"| S1["Create model_args dict\nfrom config variables"]
    S1 --> S2["Set vocab_size\nfrom meta.pkl or 50304"]
    S2 --> S3["gptconf = GPTConfig(**model_args)"]
    S3 --> S4["model = GPT(gptconf)"]
    
    Resume -->|"Yes"| R1["Load checkpoint from\nout_dir/ckpt.pt"]
    R1 --> R2["Extract checkpoint['model_args']"]
    R2 --> R3["gptconf = GPTConfig(**model_args)"]
    R3 --> R4["model = GPT(gptconf)"]
    R4 --> R5["model.load_state_dict(checkpoint['model'])"]
    R5 --> R6["iter_num = checkpoint['iter_num']"]
    
    GPT2 -->|"Yes"| G1["model = GPT.from_pretrained(init_from)"]
    G1 --> G2["Extract model.config attributes\ninto model_args"]
    
    S4 --> ModelReady["model.to(device)"]
    R6 --> ModelReady
    G2 --> ModelReady
```

Sources: [train.py:146-193]()

**From Scratch** [train.py:149-157](): Creates a new `GPT` instance with random weights. The `vocab_size` is determined from `meta.pkl` (if present in `data/{dataset}/`) or defaults to 50304 (GPT-2 vocabulary rounded up for efficiency).

**Resume** [train.py:158-180](): Loads a checkpoint from `{out_dir}/ckpt.pt`. Restores model weights, optimizer state, `iter_num`, and `best_val_loss`. Architecture parameters (`n_layer`, `n_head`, etc.) are taken from the checkpoint to ensure compatibility.

**From Pretrained** [train.py:181-188](): Loads GPT-2 weights from OpenAI/HuggingFace using `GPT.from_pretrained()` (see [Model Initialization and Loading](#2.3)). Valid options: `'gpt2'` (124M), `'gpt2-medium'` (350M), `'gpt2-large'` (774M), `'gpt2-xl'` (1.5B).

## Data Loading System

The `get_batch(split)` function [train.py:116-131]() loads training batches from binary files prepared by data preparation scripts (see [Data Preparation](#4)). Data files are located at `data/{dataset}/train.bin` and `data/{dataset}/val.bin`.

### Memory-Mapped Data Access

**Title: get_batch() Data Loading Flow**

```mermaid
flowchart LR
    Split["split: 'train' or 'val'"] --> Memmap["np.memmap()\ndata/{dataset}/{split}.bin\ndtype=np.uint16, mode='r'"]
    
    Memmap --> RandIdx["torch.randint()\nix: random indices\nshape: (batch_size,)"]
    
    RandIdx --> Stack["Stack sequences\nx = data[i:i+block_size]\ny = data[i+1:i+1+block_size]"]
    
    Stack --> Pin{"device_type == 'cuda'?"}
    Pin -->|"Yes"| PinMem["x.pin_memory()\ny.pin_memory()"]
    PinMem --> AsyncXfer["to(device, non_blocking=True)"]
    Pin -->|"No"| SyncXfer["to(device)"]
    
    AsyncXfer --> Return["return x, y"]
    SyncXfer --> Return
```

Sources: [train.py:116-131]()

### Implementation Details

1. **Memory Mapping** [train.py:120-122](): `np.memmap()` creates a memory-mapped array that reads from disk on-demand. The memmap object is recreated on each call to avoid a memory leak (see comment in [train.py:117-118]()).

2. **Random Sampling** [train.py:123](): Selects `batch_size` random starting positions using `torch.randint(len(data) - block_size, (batch_size,))`.

3. **Sequence Extraction** [train.py:124-125](): For each starting position `i`, extracts:
   - Input `x`: tokens `[i : i+block_size]`
   - Target `y`: tokens `[i+1 : i+1+block_size]` (next-token prediction)

4. **GPU Transfer** [train.py:126-130](): On CUDA devices, uses pinned memory and asynchronous transfer (`non_blocking=True`) for faster host-to-device copy.

**Data Format**: Binary files contain uint16 token IDs stored as numpy arrays. Typical sizes: Shakespeare character-level ~1M tokens, OpenWebText ~9B tokens. See [Data Preparation](#4) for generation details.

Sources: [train.py:114-131]()

## Training Loop

The main training loop [train.py:249-333]() iterates until `iter_num > max_iters`. Each iteration performs gradient accumulation, optimizer step, and periodic evaluation.

### Title: Main Training Loop Control Flow

```mermaid
flowchart TD
    Start["Training loop starts\niter_num = 0\nX, Y = get_batch('train')"] --> SetLR["lr = get_lr(iter_num)\nSet optimizer.param_groups[*]['lr']"]
    
    SetLR --> EvalCheck{"iter_num % eval_interval == 0\n&& master_process?"}
    EvalCheck -->|"Yes"| Eval["losses = estimate_loss()\nEvaluate on train/val"]
    Eval --> WandB["Optional: wandb.log()"]
    WandB --> SaveCheck{"losses['val'] < best_val_loss\n|| always_save_checkpoint?"}
    SaveCheck -->|"Yes"| Save["Save checkpoint dict:\n- model state_dict\n- optimizer state\n- model_args, iter_num\n- best_val_loss, config"]
    SaveCheck -->|"No"| GradAccum
    Save --> GradAccum
    
    EvalCheck -->|"No"| GradAccum["Gradient accumulation loop\nfor micro_step in range(gradient_accumulation_steps)"]
    
    GradAccum --> DDPSync{"ddp && micro_step == last?"}
    DDPSync -->|"Yes"| SyncTrue["model.require_backward_grad_sync = True"]
    DDPSync -->|"No"| SyncFalse["model.require_backward_grad_sync = False"]
    
    SyncTrue --> Forward
    SyncFalse --> Forward["Forward pass\nwith ctx (autocast):\n  logits, loss = model(X, Y)\n  loss /= gradient_accumulation_steps"]
    
    Forward --> Prefetch["X, Y = get_batch('train')\n(async prefetch next batch)"]
    Prefetch --> Backward["scaler.scale(loss).backward()"]
    Backward --> MicroDone{"All micro_steps done?"}
    MicroDone -->|"No"| GradAccum
    
    MicroDone -->|"Yes"| Clip{"grad_clip != 0.0?"}
    Clip -->|"Yes"| ClipGrad["scaler.unscale_(optimizer)\nclip_grad_norm_(model.parameters(), grad_clip)"]
    Clip -->|"No"| Step
    ClipGrad --> Step["scaler.step(optimizer)\nscaler.update()"]
    
    Step --> Zero["optimizer.zero_grad(set_to_none=True)"]
    Zero --> Log["Timing and logging\nMFU estimation"]
    Log --> IterInc["iter_num += 1\nlocal_iter_num += 1"]
    IterInc --> TermCheck{"iter_num > max_iters?"}
    TermCheck -->|"No"| SetLR
    TermCheck -->|"Yes"| End["destroy_process_group() if ddp"]
```

Sources: [train.py:249-336]()

### Gradient Accumulation

Gradient accumulation [train.py:292-314]() simulates larger effective batch sizes without increasing memory consumption. The loop runs `gradient_accumulation_steps` micro-batches before calling `optimizer.step()`.

**Implementation**:
1. Scale loss by `1/gradient_accumulation_steps` [train.py:301]() to normalize gradients across micro-batches
2. Accumulate gradients via multiple `backward()` calls [train.py:305]()
3. In DDP mode, only sync gradients on the final micro-step [train.py:293-298]() by controlling `model.require_backward_grad_sync`

**Effective Batch Size Calculation** [train.py:101]():
```
tokens_per_iter = gradient_accumulation_steps * ddp_world_size * batch_size * block_size
```

For default config: `40 * 8 * 12 * 1024 = 3,932,160` tokens per iteration across 8 GPUs.

**DDP Adjustment** [train.py:94-95](): In distributed training, `gradient_accumulation_steps` is divided by `ddp_world_size` because each process runs independently. With 8 GPUs and `gradient_accumulation_steps=40`, each GPU performs 5 micro-batches (40/8).

Sources: [train.py:290-314](), [train.py:92-95](), [train.py:101]()

### Mixed Precision Training

The `dtype` configuration variable [train.py:73]() controls training precision. Default: `'bfloat16'` if supported by GPU, otherwise `'float16'`.

**Autocast Context** [train.py:111-112]():
```python
ptdtype = {'float32': torch.float32, 'bfloat16': torch.bfloat16, 'float16': torch.float16}[dtype]
ctx = torch.amp.autocast(device_type=device_type, dtype=ptdtype)
```

The `ctx` context manager [train.py:112]() is applied during forward pass [train.py:299-301]() to automatically cast operations to lower precision.

**Gradient Scaling** [train.py:196](): When `dtype == 'float16'`, a `GradScaler` is enabled to prevent gradient underflow:
```python
scaler = torch.cuda.amp.GradScaler(enabled=(dtype == 'float16'))
```

The scaler [train.py:305, 308-309, 311-312]():
1. Scales loss before `backward()`: `scaler.scale(loss).backward()`
2. Unscales gradients before clipping: `scaler.unscale_(optimizer)` 
3. Steps optimizer and updates scale factor: `scaler.step(optimizer); scaler.update()`

**bfloat16** does not require gradient scaling due to its larger exponent range, making it more stable than float16.

Sources: [train.py:73](), [train.py:111-112](), [train.py:196](), [train.py:299-312]()

## Learning Rate Scheduling

The `get_lr(it)` function [train.py:231-242]() implements a learning rate schedule with linear warmup followed by cosine decay.

**Title: Learning Rate Schedule Phases**

```mermaid
flowchart TD
    Input["get_lr(it)\nit: current iteration"] --> Phase1{"it < warmup_iters?"}
    
    Phase1 -->|"Yes"| Warmup["Linear warmup\nlr = learning_rate * (it + 1) / (warmup_iters + 1)"]
    
    Phase1 -->|"No"| Phase2{"it > lr_decay_iters?"}
    Phase2 -->|"Yes"| MinLR["Return min_lr"]
    
    Phase2 -->|"No"| Cosine["Cosine decay\ndecay_ratio = (it - warmup_iters) / (lr_decay_iters - warmup_iters)\ncoeff = 0.5 * (1.0 + cos(pi * decay_ratio))\nlr = min_lr + coeff * (learning_rate - min_lr)"]
    
    Warmup --> Apply["Apply to optimizer\nfor param_group in optimizer.param_groups:\n  param_group['lr'] = lr"]
    MinLR --> Apply
    Cosine --> Apply
```

Sources: [train.py:231-242](), [train.py:258-260]()

**Phase 1: Linear Warmup** [train.py:233-234]()
- Duration: First `warmup_iters` iterations (default: 2000)
- Learning rate increases linearly from near-zero to `learning_rate`
- Formula: `lr = learning_rate * (it + 1) / (warmup_iters + 1)`

**Phase 2: Cosine Decay** [train.py:239-242]()
- Duration: From `warmup_iters` to `lr_decay_iters` (default: 600000)
- Learning rate decays smoothly following a cosine curve
- Formula: `lr = min_lr + 0.5 * (1 + cos(π * decay_ratio)) * (learning_rate - min_lr)`
- Decay ratio ranges from 0 to 1 over the decay period

**Phase 3: Minimum Rate** [train.py:236-237]()
- Duration: After `lr_decay_iters`
- Learning rate remains constant at `min_lr` (default: 6e-5, or ~10% of max learning rate)

**Application** [train.py:258-260](): The schedule is applied each iteration by updating `optimizer.param_groups`.

Sources: [train.py:230-242](), [train.py:257-260]()

## Distributed Training with DDP

Distributed Data Parallel (DDP) training is enabled when the `RANK` environment variable is set [train.py:82](). PyTorch's `torchrun` utility automatically sets this when launching distributed jobs.

### DDP Initialization

**Title: DDP Setup and Configuration**

```mermaid
flowchart TD
    EnvCheck["Check os.environ.get('RANK', -1)"] --> DDPEnabled{"RANK != -1?"}
    
    DDPEnabled -->|"Yes"| InitGroup["init_process_group(backend=backend)\nbackend: 'nccl' (default)"]
    InitGroup --> GetRank["ddp_rank = int(os.environ['RANK'])\nddp_local_rank = int(os.environ['LOCAL_RANK'])\nddp_world_size = int(os.environ['WORLD_SIZE'])"]
    GetRank --> SetDevice["device = f'cuda:{ddp_local_rank}'\ntorch.cuda.set_device(device)"]
    SetDevice --> MasterCheck["master_process = (ddp_rank == 0)\nseed_offset = ddp_rank"]
    MasterCheck --> AdjustGrad["gradient_accumulation_steps //= ddp_world_size\n(Divide by world_size)"]
    
    DDPEnabled -->|"No"| SingleGPU["master_process = True\nseed_offset = 0\nddp_world_size = 1"]
    
    AdjustGrad --> WrapModel["After model initialization and compile:\nmodel = DDP(model, device_ids=[ddp_local_rank])"]
    SingleGPU --> NoWrap["No DDP wrapper"]
    
    WrapModel --> Training["Training loop"]
    NoWrap --> Training
    
    Training --> Cleanup{"ddp enabled?"}
    Cleanup -->|"Yes"| Destroy["destroy_process_group()"]
    Cleanup -->|"No"| Exit["Exit"]
```

Sources: [train.py:82-100](), [train.py:210-212](), [train.py:335-336]()

### Environment Variables

`torchrun` sets these environment variables for each process:

| Variable | Description |
|----------|-------------|
| `RANK` | Global rank of the process (0 to world_size-1) |
| `LOCAL_RANK` | Local rank on the current node (0 to GPUs_per_node-1) |
| `WORLD_SIZE` | Total number of processes across all nodes |
| `MASTER_ADDR` | IP address of rank 0 node |
| `MASTER_PORT` | Port for process group communication |

Sources: [train.py:85-87](), [train.py:1-16]()

### DDP-Specific Behavior

**Process Group** [train.py:84](): Initializes communication backend. Default `backend='nccl'` uses NVIDIA NCCL for GPU communication. Alternative: `'gloo'` for CPU or when NCCL unavailable.

**Device Assignment** [train.py:88-89](): Each process is assigned to GPU based on `LOCAL_RANK`. On a node with 8 GPUs, processes 0-7 use `cuda:0` through `cuda:7`.

**Master Process** [train.py:90](): Only rank 0 performs logging, checkpointing, and directory creation to avoid race conditions.

**Gradient Synchronization** [train.py:293-298](): Gradients are only synchronized on the final micro-step of gradient accumulation. This is controlled by setting `model.require_backward_grad_sync`:
```python
model.require_backward_grad_sync = (micro_step == gradient_accumulation_steps - 1)
```

**Model Wrapper** [train.py:211-212](): The `DDP` class wraps the model and handles automatic gradient averaging across processes during backward pass.

Sources: [train.py:82-100](), [train.py:210-212](), [train.py:293-298]()

### Launch Commands

**Single Node, Multiple GPUs**:
```bash
torchrun --standalone --nproc_per_node=8 train.py
```

**Multiple Nodes** [train.py:11-15]():
```bash
# Master node (rank 0):
torchrun --nproc_per_node=8 --nnodes=2 --node_rank=0 \
  --master_addr=123.456.123.456 --master_port=1234 train.py

# Worker node (rank 1):
torchrun --nproc_per_node=8 --nnodes=2 --node_rank=1 \
  --master_addr=123.456.123.456 --master_port=1234 train.py
```

**Note** [train.py:16](): If cluster lacks InfiniBand, prepend `NCCL_IB_DISABLE=1` to disable InfiniBand transport.

Sources: [train.py:1-17]()

## Evaluation and Checkpointing

### Evaluation with estimate_loss()

The `estimate_loss()` function [train.py:215-228]() computes an accurate loss estimate by averaging over multiple batches.

**Title: estimate_loss() Evaluation Flow**

```mermaid
flowchart TD
    Start["estimate_loss()\nDecorator: @torch.no_grad()"] --> EvalMode["model.eval()"]
    
    EvalMode --> InitDict["out = {}\nlosses = torch.zeros(eval_iters)"]
    
    InitDict --> SplitLoop["For split in ['train', 'val']"]
    SplitLoop --> BatchLoop["For k in range(eval_iters)"]
    
    BatchLoop --> GetBatch["X, Y = get_batch(split)"]
    GetBatch --> Forward["with ctx:\n  logits, loss = model(X, Y)"]
    Forward --> Store["losses[k] = loss.item()"]
    
    Store --> NextBatch{"k < eval_iters - 1?"}
    NextBatch -->|"Yes"| BatchLoop
    NextBatch -->|"No"| Mean["out[split] = losses.mean()"]
    
    Mean --> NextSplit{"All splits done?"}
    NextSplit -->|"No"| SplitLoop
    NextSplit -->|"Yes"| TrainMode["model.train()"]
    
    TrainMode --> Return["return out\ne.g. {'train': 3.24, 'val': 3.45}"]
```

Sources: [train.py:215-228]()

**Implementation Details**:
- Decorated with `@torch.no_grad()` [train.py:215]() to disable gradient computation
- Runs `eval_iters` batches (default: 200) per split [train.py:221]()
- Uses autocast context `ctx` for consistency with training [train.py:223]()
- Returns dictionary with mean losses for 'train' and 'val' splits [train.py:226]()

**Invocation** [train.py:263-265](): Called every `eval_interval` iterations (default: 2000) by the master process only.

Sources: [train.py:214-228]()

### Checkpoint Saving

Checkpoints are saved to `{out_dir}/ckpt.pt` when validation loss improves or when `always_save_checkpoint=True` [train.py:274-286]().

**Checkpoint Dictionary Structure**:

| Key | Type | Description |
|-----|------|-------------|
| `'model'` | `dict` | `raw_model.state_dict()` - model weights |
| `'optimizer'` | `dict` | `optimizer.state_dict()` - optimizer state (momentum, etc.) |
| `'model_args'` | `dict` | Architecture config (`n_layer`, `n_head`, `n_embd`, etc.) |
| `'iter_num'` | `int` | Current training iteration |
| `'best_val_loss'` | `float` | Best validation loss seen so far |
| `'config'` | `dict` | Full training configuration |

Sources: [train.py:277-284]()

**Note on raw_model** [train.py:253](): The checkpoint uses `raw_model.state_dict()` instead of `model.state_dict()` to extract weights without DDP wrapper prefix. `raw_model` is assigned as:
```python
raw_model = model.module if ddp else model
```

**Checkpoint Loading**: When `init_from='resume'`, the checkpoint is loaded [train.py:159-180](), restoring model weights, optimizer state, `iter_num`, and `best_val_loss`.

Sources: [train.py:274-286](), [train.py:253](), [train.py:158-180]()

## Performance Optimizations

### torch.compile()

When `compile=True` [train.py:74](), the model is compiled with PyTorch 2.0's compilation system [train.py:204-208]():

```python
if compile:
    print("compiling the model... (takes a ~minute)")
    unoptimized_model = model
    model = torch.compile(model)  # requires PyTorch 2.0
```

**Effect**: Applies graph optimization, operator fusion, and kernel compilation. Typical speedup: 20-30% on modern GPUs. First iteration is slower due to compilation overhead.

Sources: [train.py:204-208]()

### Memory Efficiency Techniques

**1. Pinned Memory and Async Transfer** [train.py:126-128]():
```python
x, y = x.pin_memory().to(device, non_blocking=True), y.pin_memory().to(device, non_blocking=True)
```
Pins memory on host and uses asynchronous copy to GPU, allowing CPU to continue preparing next batch while transfer occurs.

**2. Data Prefetching** [train.py:303](): The next batch is fetched immediately after forward pass starts:
```python
# Forward pass happens
logits, loss = model(X, Y)
# Immediately fetch next batch while GPU is busy
X, Y = get_batch('train')
```
Overlaps data loading with GPU computation.

**3. Efficient Gradient Zeroing** [train.py:314]():
```python
optimizer.zero_grad(set_to_none=True)
```
Sets gradients to `None` instead of zero tensors, reducing memory writes.

**4. Memory-Mapped Files** [train.py:120-122](): Data files are memory-mapped, avoiding loading entire dataset into RAM. OS pages in data on-demand.

Sources: [train.py:126-128](), [train.py:303](), [train.py:314](), [train.py:120-122]()

### Model FLOPS Utilization (MFU)

MFU estimation [train.py:324-326]() measures GPU efficiency as a percentage of theoretical peak FLOPS:

```python
if local_iter_num >= 5:  # let the training loop settle
    mfu = raw_model.estimate_mfu(batch_size * gradient_accumulation_steps, dt)
    running_mfu = mfu if running_mfu == -1.0 else 0.9*running_mfu + 0.1*mfu
```

**Calculation**: `raw_model.estimate_mfu()` (defined in [model.py]()) computes:
1. Theoretical FLOPs per forward+backward pass (6ND approximation, see [Model Sizing](#7.2))
2. Achieved FLOPs = theoretical_flops / measured_time
3. MFU = achieved_flops / gpu_peak_flops

**Typical Values**: ~30-40% on A100 GPUs with optimized configurations. Printed as percentage: `mfu {running_mfu*100:.2f}%` [train.py:327]().

**Running Average** [train.py:326](): Exponential moving average with α=0.1 smooths instantaneous measurements after first 5 iterations.

Sources: [train.py:320-327](), [model.py]()

### TF32 Tensor Cores

**Tensor Core Acceleration** [train.py:107-108]():
```python
torch.backends.cuda.matmul.allow_tf32 = True
torch.backends.cudnn.allow_tf32 = True
```

Enables TF32 (TensorFloat-32) format on Ampere+ GPUs (A100, RTX 30xx, etc.). Provides ~2x speedup for matmul operations with negligible accuracy loss.

Sources: [train.py:107-108]()

## Practical Usage Examples

The training system can be used for various scenarios:

### Single GPU Training

```bash
python train.py --batch_size=32 --compile=False
```

### Multi-GPU Training (DDP)

```bash
torchrun --standalone --nproc_per_node=4 train.py
```

### Multi-Node Training

```bash
# On master node
torchrun --nproc_per_node=8 --nnodes=2 --node_rank=0 --master_addr=123.456.123.456 --master_port=1234 train.py

# On worker node
torchrun --nproc_per_node=8 --nnodes=2 --node_rank=1 --master_addr=123.456.123.456 --master_port=1234 train.py
```

Sources: [train.py:1-17](), [README.md:108-114]()

---

