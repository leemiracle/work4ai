<!-- source: DeepWiki mcp.deepwiki.com · repo ZFTurbo/Music-Source-Separation-Training · page 12 Distributed Training · fetched 2026-12-09 -->

# Distributed Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train.py](train.py)
- [train_accelerate.py](train_accelerate.py)
- [train_ddp.py](train_ddp.py)
- [utils/settings.py](utils/settings.py)
- [valid.py](valid.py)

</details>



## Purpose and Scope

This document describes the distributed training capabilities in the Music Source Separation Training system, enabling efficient multi-GPU training to accelerate model convergence. The system provides two distinct approaches for distributed training:

1. **PyTorch DDP (Distributed Data Parallel)** - Native PyTorch distributed training using `torch.distributed` and `torch.multiprocessing.spawn`
2. **Hugging Face Accelerate** - Higher-level abstraction for distributed training with automatic mixed precision

For specific implementation details of each approach, see:
- DDP implementation details: [DDP Training](#12.1)
- Accelerate implementation details: [Accelerate Training](#12.2)
- Single-GPU training: [Core Training System](#4)
- Multi-GPU validation strategies: [Validation System](#5)

**Sources:** [train.py:1-480](), [train_ddp.py:1-41](), [train_accelerate.py:1-381]()

---

## Distributed Training Modes Comparison

The system supports two distributed training modes with different trade-offs:

| Feature | PyTorch DDP (`train_ddp.py`) | Hugging Face Accelerate (`train_accelerate.py`) |
|---------|------------------------------|--------------------------------------------------|
| **Entry Point** | `train_ddp.py` | `train_accelerate.py` |
| **Backend** | Native PyTorch `torch.distributed` | `accelerate` library wrapper |
| **Process Management** | `torch.multiprocessing.spawn()` | Managed by `Accelerator` |
| **Gradient Sync** | Manual `dist.all_reduce()` | Automatic via `accelerator.backward()` |
| **Device Placement** | Manual `model.to(device)` + `DistributedDataParallel` | Automatic via `accelerator.prepare()` |
| **Mixed Precision** | Manual `torch.cuda.amp.autocast()` | Automatic via Accelerator config |
| **Checkpointing** | Rank 0 manual checks | `accelerator.save()` with rank handling |
| **Complexity** | Lower-level, more control | Higher-level, simpler API |
| **Use Case** | Maximum performance, full control | Rapid prototyping, ease of use |

**Sources:** [train_ddp.py:1-41](), [train_accelerate.py:1-381]()

---

## System Architecture for Distributed Training

```mermaid
graph TB
    subgraph "Entry Points"
        TrainDDP["train_ddp.py<br/>DDP Entry Point"]
        TrainAccel["train_accelerate.py<br/>Accelerate Entry Point"]
        TrainSingle["train.py<br/>Unified Training Logic"]
    end
    
    subgraph "Process Spawning"
        MPSpawn["torch.multiprocessing.spawn()<br/>Creates N processes"]
        AccelInit["Accelerator()<br/>Auto-detects GPUs"]
    end
    
    subgraph "Initialization"
        InitDDP["initialize_environment_ddp()<br/>rank, world_size, seed"]
        SetupDDP["setup_ddp()<br/>NCCL/Gloo backend"]
        InitEnv["initialize_environment()<br/>Single GPU setup"]
    end
    
    subgraph "Training Core"
        TrainModel["train_model()<br/>args, rank, world_size"]
        TrainEpoch["train_one_epoch()<br/>DDP-aware training loop"]
        ForwardStep["forward_step()<br/>Model forward + loss"]
    end
    
    subgraph "Synchronization Points"
        LossReduce["dist.all_reduce()<br/>Loss aggregation"]
        EMAUpdate["Update EMA weights<br/>Only on model.module"]
        GradClip["Gradient clipping<br/>Before optimizer step"]
    end
    
    subgraph "Validation"
        ValidMultiGPU["valid_multi_gpu()<br/>DDP or multiprocessing"]
        BlockBounds["block_bounds()<br/>Split dataset by rank"]
        AllGather["dist.all_gather()<br/>Collect metrics"]
    end
    
    subgraph "Output Management"
        CheckRank0{"dist.get_rank() == 0?"}
        SaveWeights["save_weights()<br/>Only rank 0"]
        WandBLog["wandb.log()<br/>Only rank 0"]
    end
    
    TrainDDP --> MPSpawn
    MPSpawn --> TrainModel
    TrainModel --> InitDDP
    InitDDP --> SetupDDP
    
    TrainAccel --> AccelInit
    AccelInit --> TrainModel
    TrainModel --> InitEnv
    
    TrainSingle --> TrainModel
    
    TrainModel --> TrainEpoch
    TrainEpoch --> ForwardStep
    ForwardStep --> LossReduce
    TrainEpoch --> GradClip
    TrainEpoch --> EMAUpdate
    
    TrainModel --> ValidMultiGPU
    ValidMultiGPU --> BlockBounds
    ValidMultiGPU --> AllGather
    
    TrainEpoch --> CheckRank0
    CheckRank0 -->|Yes| SaveWeights
    CheckRank0 -->|Yes| WandBLog
    
    style TrainModel fill:#f9f9f9
    style InitDDP fill:#f9f9f9
    style LossReduce fill:#f9f9f9
    style ValidMultiGPU fill:#f9f9f9
```

**Distributed Training System Architecture**

This diagram shows how the three entry points (`train_ddp.py`, `train_accelerate.py`, `train.py`) converge on the unified `train_model()` function, which adapts its behavior based on whether DDP is active. The system uses rank-based conditional execution for operations that should only occur once (saving, logging).

**Sources:** [train_ddp.py:14-28](), [train.py:272-476](), [train_accelerate.py:91-377]()

---

## DDP Mode Detection and Initialization

The system uses a unified training function that detects and adapts to DDP mode through the `rank` and `world_size` parameters:

```mermaid
graph TB
    TrainModel["train_model(args, rank=None, world_size=None)"]
    CheckDDP{"world_size is not None?"}
    DDPInit["DDP Mode:<br/>initialize_environment_ddp(rank, world_size, seed)"]
    SingleInit["Single GPU Mode:<br/>initialize_environment(seed)"]
    
    SetupDist["setup_ddp(rank, world_size, seed)<br/>- Set MASTER_ADDR, MASTER_PORT<br/>- Init NCCL/Gloo backend<br/>- torch.cuda.set_device(rank)"]
    
    ModelWrap["Wrap model in DistributedDataParallel:<br/>torch.nn.parallel.DistributedDataParallel(model,<br/>device_ids=[rank],<br/>find_unused_parameters=True)"]
    
    DataParallel["DataParallel or single device<br/>based on device_ids"]
    
    TrainModel --> CheckDDP
    CheckDDP -->|Yes| DDPInit
    CheckDDP -->|No| SingleInit
    
    DDPInit --> SetupDist
    SetupDist --> ModelWrap
    SingleInit --> DataParallel
```

**DDP Mode Detection Flow**

The code path determines DDP mode by checking if `world_size` parameter is provided:

```python
# train.py lines 294-298
ddp = True if world_size else False
if ddp:
    initialize_environment_ddp(rank, world_size, args.seed, args.results_path)
else:
    initialize_environment(args.seed, args.results_path)
```

**Sources:** [train.py:272-340](), [utils/settings.py:500-529](), [utils/settings.py:595-623]()

---

## Process Spawning and Backend Selection

### DDP Process Spawning

The `train_ddp.py` script spawns one process per GPU using PyTorch's multiprocessing:

```mermaid
graph LR
    Main["Main Process<br/>train_ddp.py::train_model_ddp()"]
    GetCount["torch.cuda.device_count()<br/>Detects N GPUs"]
    Spawn["mp.spawn(train_model_single,<br/>args=(world_size, args),<br/>nprocs=world_size)"]
    
    subgraph "Spawned Processes"
        P0["Process 0<br/>Rank 0<br/>GPU 0"]
        P1["Process 1<br/>Rank 1<br/>GPU 1"]
        PN["Process N-1<br/>Rank N-1<br/>GPU N-1"]
    end
    
    Cleanup["cleanup_ddp()<br/>dist.destroy_process_group()"]
    
    Main --> GetCount
    GetCount --> Spawn
    Spawn --> P0
    Spawn --> P1
    Spawn --> PN
    
    P0 --> Cleanup
    P1 --> Cleanup
    PN --> Cleanup
```

**Process Spawning Architecture**

Each spawned process runs `train_model_single()`, which calls the main `train_model()` function with its assigned rank.

### Backend Selection

The `setup_ddp()` function attempts to initialize the NCCL backend (optimized for GPUs) and falls back to Gloo if unavailable:

| Backend | Use Case | Initialization |
|---------|----------|----------------|
| **NCCL** | NVIDIA GPUs, optimal performance | `dist.init_process_group("nccl", rank=rank, world_size=world_size)` |
| **Gloo** | CPU or fallback for GPU | `dist.init_process_group("gloo", rank=rank, world_size=world_size)` |

**Sources:** [train_ddp.py:30-36](), [utils/settings.py:595-623]()

---

## Batch Size and Effective Batch Size Calculation

In DDP mode, the effective batch size differs from single-GPU training:

```mermaid
graph TB
    ConfigBS["config.training.batch_size<br/>(per-GPU batch size)"]
    
    subgraph "Single GPU Mode"
        S1["batch_size = config.batch_size × len(device_ids)"]
        S2["effective_batch_size = batch_size × grad_accum_steps"]
    end
    
    subgraph "DDP Mode"
        D1["batch_size = config.batch_size<br/>(per-GPU, not multiplied)"]
        D2["effective_batch_size = batch_size × grad_accum_steps × world_size"]
    end
    
    ConfigBS --> S1
    ConfigBS --> D1
```

**Batch Size Calculation**

The code adjusts batch size based on mode:

```python
# train.py lines 304-307
if ddp:
    batch_size = config.training.batch_size
else:
    batch_size = config.training.batch_size * len(device_ids)
```

And reports the effective batch size:

```python
# train.py lines 404-412
if world_size:
    batch_size = config.training.batch_size
    ef_batch_size = batch_size * gradient_accumulation_steps * world_size
    num_gpu = world_size
else:
    device_ids = args.device_ids
    batch_size = config.training.batch_size * len(device_ids)
    ef_batch_size = batch_size * gradient_accumulation_steps
    num_gpu = len(device_ids)
```

**Sources:** [train.py:304-412]()

---

## Training Loop Modifications for DDP

### Conditional Printing and Logging

All print statements and WandB logging are guarded to execute only on rank 0:

```python
# train.py lines 72, 199, 309
should_print = not dist.is_initialized() or dist.get_rank() == 0

if should_print:
    print(f'Train epoch: {epoch} Learning rate: {optimizer.param_groups[0]["lr"]}')
    wandb.log({'loss': 100 * li, 'avg_loss': 100 * loss_val / (i + 1)})
```

### Progress Bar Handling

The tqdm progress bar is only created on rank 0 to avoid duplicate output:

```python
# train.py lines 93-97
if ddp:
    pbar = tqdm(train_loader, dynamic_ncols=True) if dist.get_rank() == 0 else train_loader
else:
    pbar = tqdm(train_loader)
```

### DataLoader Sampler Epoch Setting

In DDP mode, the `DistributedSampler` requires epoch updates for proper shuffling:

```python
# train.py lines 431-432
if ddp:
    train_loader.sampler.set_epoch(epoch)
```

**Sources:** [train.py:72-97](), [train.py:431-432]()

---

## Gradient Synchronization and Loss Reduction

### Loss Aggregation Across Ranks

In DDP mode, the training loss is averaged across all ranks using `dist.all_reduce()`:

```mermaid
graph TB
    subgraph "Each GPU"
        Loss0["GPU 0: loss = 0.234"]
        Loss1["GPU 1: loss = 0.241"]
        Loss2["GPU 2: loss = 0.238"]
    end
    
    AllReduce["dist.all_reduce(loss_copy, op=dist.ReduceOp.SUM)<br/>Sums losses across all GPUs"]
    
    Divide["loss_copy /= dist.get_world_size()<br/>Divides by number of GPUs"]
    
    Result["Average loss = 0.238"]
    
    Loss0 --> AllReduce
    Loss1 --> AllReduce
    Loss2 --> AllReduce
    
    AllReduce --> Divide
    Divide --> Result
```

**Loss Reduction Flow**

The loss synchronization code:

```python
# train.py lines 144-156
if ddp:
    with torch.no_grad():
        loss_copy = loss.detach().clone()
        dist.all_reduce(loss_copy, op=dist.ReduceOp.SUM)
        loss_copy /= dist.get_world_size()
    if dist.get_rank() == 0:
        li = loss_copy.item() * gradient_accumulation_steps
        all_losses[f'epoch_{epoch}'].append(li)
        loss_val += li
        total += 1
        pbar.set_postfix({'loss': 100 * li, 'avg_loss': 100 * loss_val / (i + 1)})
        wandb.log({'loss': 100 * li, 'avg_loss': 100 * loss_val / (i + 1), 'i': i})
```

### Automatic Gradient Synchronization

PyTorch's `DistributedDataParallel` wrapper automatically synchronizes gradients during `backward()`. The wrapper is created as:

```python
# train.py lines 332-336
if ddp:
    device = torch.device(f'cuda:{rank}')
    model.to(device)
    model = torch.nn.parallel.DistributedDataParallel(
        model, device_ids=[rank], find_unused_parameters=True)
```

The `find_unused_parameters=True` flag allows models with conditional execution paths.

**Sources:** [train.py:144-164](), [train.py:332-336]()

---

## EMA Weight Updates in DDP Mode

When using Exponential Moving Average (EMA), the system updates the EMA model using the underlying module:

```mermaid
graph TB
    CheckEMA{"ema_model is not None?"}
    CheckDDP{"DDP mode?"}
    UpdateModule["ema_model.update_parameters(model.module)<br/>Use unwrapped model"]
    UpdateDirect["ema_model.update_parameters(model)<br/>Use model directly"]
    
    CheckEMA -->|Yes| CheckDDP
    CheckDDP -->|Yes| UpdateModule
    CheckDDP -->|No| UpdateDirect
```

**EMA Update Logic**

The code distinguishes between wrapped and unwrapped models:

```python
# train.py lines 135-139
if ema_model is not None:
    if ddp:
        ema_model.update_parameters(model.module)
    else:
        ema_model.update_parameters(model)
```

**Sources:** [train.py:135-139](), [train.py:342-347]()

---

## Validation in Distributed Mode

The validation system supports three execution modes depending on the context:

### Validation Mode Selection

```mermaid
graph TB
    ValidEntry["valid_multi_gpu(model, args, config, device_ids)"]
    CheckInit{"dist.is_initialized()?"}
    
    DDPMode["DDP Mode<br/>Use dist.all_gather()"]
    CheckDevices{"len(device_ids) > 1?"}
    
    MPMode["Multiprocessing Mode<br/>Queue-based workers"]
    SingleMode["Single Device Mode<br/>Sequential processing"]
    
    ValidEntry --> CheckInit
    CheckInit -->|Yes| DDPMode
    CheckInit -->|No| CheckDevices
    CheckDevices -->|Yes| MPMode
    CheckDevices -->|No| SingleMode
```

**Validation Mode Selection Logic**

### DDP Validation: Block-Based Dataset Splitting

In DDP mode, the validation dataset is split into contiguous blocks using the `block_bounds()` function:

```python
# valid.py lines 654-691
def block_bounds(num_tracks: int, world_size: int, rank: int) -> Tuple[int, int]:
    """Split dataset into equal contiguous blocks."""
    if num_tracks % world_size != 0:
        raise ValueError(f"n ({num_tracks}) must be divisible by world_size ({world_size})")
    
    chunk = num_tracks // world_size
    start = rank * chunk
    end = start + chunk
    return start, end
```

The DDP validation flow:

1. **Pad dataset** to be divisible by `world_size`
2. **Split using block_bounds** to get `[start, end)` for each rank
3. **Process local subset** on each GPU
4. **Gather results** using `dist.all_gather()`
5. **Aggregate metrics** on rank 0

```python
# valid.py lines 748-799
if ddp_mode:
    rank = dist.get_rank()
    world_size = dist.get_world_size()
    
    # Pad if needed
    pad_needed = (-num_tracks) % world_size
    if pad_needed and num_tracks > 0:
        all_mixtures_path += all_mixtures_path[:pad_needed]
    
    # Split dataset
    start, end = block_bounds(len(all_mixtures_path), world_size, rank)
    per_rank_data = all_mixtures_path[start:end]
    
    # Process local data
    single_metrics = process_audio_files(per_rank_data, model, args, config, device)
    
    # Gather across ranks
    gathered_list = [torch.zeros_like(local_tensor) for _ in range(world_size)]
    dist.all_gather(gathered_list, local_tensor)
```

### Multiprocessing Validation: Queue-Based Distribution

For non-DDP multi-GPU scenarios, validation uses a queue-based approach:

```python
# valid.py lines 590-651
def run_parallel_validation(verbose, all_mixtures_path, config, model, device_ids, args, return_dict):
    queue = torch.multiprocessing.Queue()
    processes = []
    
    # Spawn worker per GPU
    for i, device in enumerate(device_ids):
        p = torch.multiprocessing.Process(
            target=validate_in_subprocess,
            args=(i, queue, all_mixtures_path, model, args, config, device, return_dict)
        )
        p.start()
        processes.append(p)
    
    # Feed queue
    for i, path in enumerate(all_mixtures_path):
        queue.put((i, path))
    
    # Signal completion
    for _ in range(len(device_ids)):
        queue.put((None, None))
    
    # Wait for workers
    for p in processes:
        p.join()
```

**Sources:** [valid.py:654-831](), [valid.py:522-651]()

---

## Checkpoint and Logging Management

### Rank 0 Exclusive Operations

Only rank 0 performs file I/O operations to avoid race conditions and duplicate writes:

| Operation | Conditional Check | Code Location |
|-----------|-------------------|---------------|
| **Checkpoint Saving** | `should_print` | [train.py:227-240]() |
| **WandB Initialization** | `not dist.is_initialized() or dist.get_rank() == 0` | [train.py:309-310]() |
| **WandB Logging** | Inside `should_print` block | [train.py:156, 168]() |
| **Metric Printing** | `should_print` | [train.py:166-168]() |
| **Last Weights Saving** | `should_print` | [train.py:440-441]() |

### Checkpoint Saving Flow

```mermaid
graph TB
    ComputeMetrics["compute_epoch_metrics()"]
    CheckBest{"metric_avg > best_metric?"}
    CheckRank{"should_print?<br/>(rank 0 or non-DDP)"}
    
    SaveBest["save_weights()<br/>Best checkpoint with metrics"]
    SkipSave["Skip checkpoint save<br/>(non-rank-0 process)"]
    
    ComputeMetrics --> CheckBest
    CheckBest -->|Yes| CheckRank
    CheckRank -->|Yes| SaveBest
    CheckRank -->|No| SkipSave
```

**Checkpoint Saving Decision Flow**

The `should_print` variable is used consistently throughout:

```python
# train.py lines 72, 199, 401
should_print = not dist.is_initialized() or dist.get_rank() == 0

# train.py lines 227-240
if should_print:
    print(f'Store weights: {store_path}')
    save_weights(
        store_path=store_path,
        model=model,
        device_ids=device_ids,
        optimizer=optimizer,
        epoch=epoch,
        all_time_all_metrics=all_time_all_metrics,
        all_losses=all_losses,
        best_metric=best_metric,
        args=args,
        scheduler=scheduler
    )
```

**Sources:** [train.py:196-269](), [train.py:440-441]()

---

## Communication Patterns Summary

The system uses several PyTorch distributed communication primitives:

| Operation | Purpose | Code Pattern | Location |
|-----------|---------|--------------|----------|
| **all_reduce** | Aggregate training loss | `dist.all_reduce(loss_copy, op=dist.ReduceOp.SUM)` | [train.py:147]() |
| **all_gather** | Collect validation metrics | `dist.all_gather(gathered_list, local_tensor)` | [valid.py:796]() |
| **broadcast** | (Not used explicitly) | N/A | N/A |
| **barrier** | (Implicit in DistributedDataParallel) | N/A | N/A |

**Sources:** [train.py:144-148](), [valid.py:795-796]()

---

## Environment Variables and Configuration

### DDP Environment Setup

The `setup_ddp()` function sets critical environment variables:

```python
# utils/settings.py lines 611-614
os.environ['MASTER_ADDR'] = 'localhost'
os.environ['MASTER_PORT'] = str(seed)  # Uses seed as port
os.environ["USE_LIBUV"] = "0"
```

| Variable | Value | Purpose |
|----------|-------|---------|
| `MASTER_ADDR` | `'localhost'` | Address of rank 0 process (single-node training) |
| `MASTER_PORT` | `str(seed)` | Port for inter-process communication |
| `USE_LIBUV` | `"0"` | Disables libuv backend to avoid issues |

### Device Assignment

Each process is assigned to a specific CUDA device:

```python
# utils/settings.py line 622
torch.cuda.set_device(rank)

# train.py lines 332-333
device = torch.device(f'cuda:{rank}')
model.to(device)
```

**Sources:** [utils/settings.py:595-623](), [train.py:332-336]()

---

## Complete DDP Training Flow

```mermaid
graph TB
    Start["Start: train_ddp.py"]
    GetGPUs["world_size = torch.cuda.device_count()"]
    Spawn["mp.spawn(train_model_single,<br/>args=(world_size, args),<br/>nprocs=world_size)"]
    
    subgraph "Per-Process Execution"
        InitDDP["initialize_environment_ddp(rank, world_size, seed)"]
        SetupDist["setup_ddp(rank, world_size, seed)<br/>- NCCL/Gloo init<br/>- Set CUDA device"]
        LoadModel["get_model_from_config()"]
        WrapDDP["DistributedDataParallel(model,<br/>device_ids=[rank])"]
        PrepData["prepare_data()<br/>DistributedSampler"]
        
        subgraph "Training Loop"
            SetEpoch["sampler.set_epoch(epoch)"]
            TrainEpoch["train_one_epoch()"]
            ForwardBack["Forward + Backward<br/>(auto gradient sync)"]
            ReduceLoss["dist.all_reduce(loss)<br/>Aggregate loss"]
            ValidateEpoch["valid_multi_gpu()<br/>Block-based split"]
            GatherMetrics["dist.all_gather(metrics)"]
        end
        
        CheckRank0{"rank == 0?"}
        SaveCkpt["save_weights()<br/>save_last_weights()"]
        WandBLog["wandb.log()"]
    end
    
    Cleanup["cleanup_ddp()<br/>dist.destroy_process_group()"]
    
    Start --> GetGPUs
    GetGPUs --> Spawn
    Spawn --> InitDDP
    InitDDP --> SetupDist
    SetupDist --> LoadModel
    LoadModel --> WrapDDP
    WrapDDP --> PrepData
    
    PrepData --> SetEpoch
    SetEpoch --> TrainEpoch
    TrainEpoch --> ForwardBack
    ForwardBack --> ReduceLoss
    ReduceLoss --> ValidateEpoch
    ValidateEpoch --> GatherMetrics
    
    GatherMetrics --> CheckRank0
    CheckRank0 -->|Yes| SaveCkpt
    CheckRank0 -->|Yes| WandBLog
    CheckRank0 -->|No| SetEpoch
    SaveCkpt --> SetEpoch
    WandBLog --> SetEpoch
    
    TrainEpoch -->|After all epochs| Cleanup
```

**Complete DDP Training Flow**

This diagram shows the end-to-end execution flow for DDP training, from process spawning through training loops to cleanup.

**Sources:** [train_ddp.py:30-36](), [train.py:272-476](), [utils/settings.py:500-636]()

---

## Error Handling and Cleanup

The DDP training script includes proper error handling to ensure cleanup:

```python
# train_ddp.py lines 30-36
def train_model_ddp(args=None):
    world_size = torch.cuda.device_count()
    try:
        mp.spawn(train_model_single, args=(world_size, args), nprocs=world_size, join=True)
    except Exception as e:
        cleanup_ddp()
        raise e
```

The `cleanup_ddp()` function ensures the process group is properly destroyed:

```python
# utils/settings.py lines 625-635
def cleanup_ddp() -> None:
    """Finalize and clean up a DDP process group."""
    dist.destroy_process_group()
```

**Sources:** [train_ddp.py:30-36](), [utils/settings.py:625-636]()

---

## Key Differences: DDP vs Single-GPU Training

| Aspect | Single GPU Mode | DDP Mode |
|--------|----------------|----------|
| **Model Wrapping** | `DataParallel` or unwrapped | `DistributedDataParallel` |
| **Batch Size** | `config.batch_size × len(device_ids)` | `config.batch_size` per GPU |
| **Data Sampler** | `RandomSampler` | `DistributedSampler` |
| **Loss Aggregation** | Local only | `dist.all_reduce()` across ranks |
| **Validation** | Multiprocessing or single device | Block-based with `all_gather()` |
| **Checkpointing** | Always saved | Only rank 0 saves |
| **Logging** | Always logged | Only rank 0 logs |
| **Progress Bar** | Always shown | Only rank 0 shows |
| **Epoch Sampling** | N/A | `sampler.set_epoch(epoch)` required |

**Sources:** [train.py:42-476]()

---

