<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/autoresearch · extra page Training Loop and Scheduling · fetched 2026-11-19 -->

# Training Loop and Scheduling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train.py](train.py)

</details>



This page documents the training loop implementation in `train.py`, focusing on the time-based training philosophy, gradient accumulation mechanics, and the three-phase learning rate scheduling system. The training loop is designed to execute experiments within a fixed time budget while maximizing token throughput and enabling fair comparison across different architectural configurations.

For details on the model architecture being trained, see [GPT Model Architecture](#3.1.1). For the optimizer implementation, see [MuonAdamW Optimizer](#3.1.2). For the evaluation metrics produced by the training loop, see [Validation Bits Per Byte (val_bpb)](#5.1).

---

## Time-Based Training Philosophy

The autoresearch system enforces a **fixed wall-clock time budget** rather than a fixed number of training steps. This design choice ensures fair comparison across experiments that modify model size, batch size, or other hyperparameters that affect training throughput.

The training loop runs for exactly `TIME_BUDGET` seconds (300s from [prepare.py:27]()) of actual training time, excluding compilation and warmup overhead. The time budget is enforced by tracking accumulated training time and terminating when the budget is exhausted [train.py:603-604]().

### Training Execution Flow

The following diagram illustrates the lifecycle of a training run, mapping logical stages to the `train.py` implementation.

```mermaid
graph TB
    START["Start Training"] --> WARMUP["Warmup Steps (0-10)<br/>Exclude from time budget"]
    WARMUP --> LOOP["Training Loop<br/>while True"]
    
    subgraph "Main Loop (train.py:538-604)"
        LOOP --> SYNC1["torch.cuda.synchronize()<br/>t0 = time.time()"]
        SYNC1 --> GRADACCUM["Gradient Accumulation<br/>for micro_step in range(grad_accum_steps)"]
        GRADACCUM --> PROGRESS["Calculate progress<br/>total_training_time / TIME_BUDGET"]
        PROGRESS --> SCHEDULE["Apply Schedules<br/>get_lr_multiplier(progress)"]
        SCHEDULE --> OPTIM["optimizer.step()"]
        OPTIM --> ZERO["model.zero_grad(set_to_none=True)"]
        ZERO --> FASTFAIL{"NaN or loss > 100?"}
        FASTFAIL -->|Yes| ABORT["exit(1)"]
        FASTFAIL -->|No| SYNC2["torch.cuda.synchronize()<br/>t1 = time.time()"]
        SYNC2 --> UPDATETIME["if step > 10:<br/>total_training_time += (t1 - t0)"]
        UPDATETIME --> LOG["Print metrics via sys.stdout.write"]
        LOG --> TIMECHECK{"total_training_time >= TIME_BUDGET<br/>and step > 10?"}
        TIMECHECK -->|No| LOOP
        TIMECHECK -->|Yes| EVAL["Final Evaluation<br/>evaluate_bpb()"]
    end
    
    EVAL --> OUTPUT["Output val_bpb, peak_vram_mb, etc."]
    OUTPUT --> END["Exit"]
```

**Sources**: [train.py:538-604](), [prepare.py:27]()

---

## Gradient Accumulation

Gradient accumulation enables training with large effective batch sizes (`TOTAL_BATCH_SIZE`) despite GPU memory constraints. The system splits each optimizer step into multiple microbatch forward-backward passes.

### Calculation

The number of gradient accumulation steps is computed as:

```
grad_accum_steps = TOTAL_BATCH_SIZE / (DEVICE_BATCH_SIZE * MAX_SEQ_LEN)
```

Where:
- `TOTAL_BATCH_SIZE = 2^19` (524,288 tokens) - effective batch size [train.py:438]()
- `DEVICE_BATCH_SIZE = 128` - per-device microbatch size [train.py:451]()
- `MAX_SEQ_LEN = 2048` - sequence length from [prepare.py:24]()

### Implementation

The gradient accumulation loop [train.py:546-552]() handles the microbatching:

```mermaid
graph LR
    START["Optimizer Step"] --> LOOP["for micro_step in range(grad_accum_steps)"]
    LOOP --> FWD["Forward: loss = model(x, y)"]
    FWD --> SCALE["Scale: loss = loss / grad_accum_steps"]
    SCALE --> BWD["Backward: loss.backward()"]
    BWD --> PREFETCH["Prefetch next batch<br/>x, y, epoch = next(train_loader)"]
    PREFETCH --> LOOP
    LOOP --> DONE["Gradients accumulated"]
```

Each microbatch computes gradients that are accumulated in parameter `.grad` buffers. The loss is scaled by `1 / grad_accum_steps` to maintain correct gradient magnitudes [train.py:548](). After all microbatches complete, `optimizer.step()` applies the accumulated gradients and `model.zero_grad(set_to_none=True)` resets the buffers [train.py:564-565]().

**Sources**: [train.py:438-451](), [train.py:495-497](), [train.py:546-552](), [train.py:564-565]()

---

## Three-Phase Learning Rate Schedule

The learning rate schedule has three phases controlled by `progress = total_training_time / TIME_BUDGET` [train.py:555]():

| Phase | Progress Range | Multiplier | Purpose |
|-------|---------------|------------|---------|
| **Warmup** | `[0, WARMUP_RATIO)` | `progress / WARMUP_RATIO` | Linear ramp-up from 0 to 1 |
| **Plateau** | `[WARMUP_RATIO, 1 - WARMDOWN_RATIO)` | `1.0` | Full learning rate |
| **Warmdown** | `[1 - WARMDOWN_RATIO, 1.0]` | Linear decay | `1.0 → FINAL_LR_FRAC` |

### Schedule Function

The `get_lr_multiplier(progress)` function [train.py:518-525]() implements this logic:

```python
def get_lr_multiplier(progress):
    if progress < WARMUP_RATIO:
        return progress / WARMUP_RATIO if WARMUP_RATIO > 0 else 1.0
    elif progress < 1.0 - WARMDOWN_RATIO:
        return 1.0
    else:
        cooldown = (1.0 - progress) / WARMDOWN_RATIO
        return cooldown * 1.0 + (1 - cooldown) * FINAL_LR_FRAC
```

### Default Hyperparameters

[train.py:445-447]():
- `WARMUP_RATIO = 0.0` - no warmup by default.
- `WARMDOWN_RATIO = 0.5` - second half of training is the decay phase.
- `FINAL_LR_FRAC = 0.0` - decay to zero.

### Application to Parameter Groups

The LR multiplier is applied to each parameter group's `initial_lr` [train.py:559-560]():

```python
for group in optimizer.param_groups:
    group["lr"] = group["initial_lr"] * lrm
```

The `initial_lr` for each group is captured during optimizer initialization in [train.py:264-265]().

**Sources**: [train.py:445-447](), [train.py:518-525](), [train.py:554-563]()

---

## Optimizer-Specific Schedules

In addition to the shared LR schedule, Muon parameter groups have their own schedules for momentum and weight decay.

### Muon Momentum Warmup

The `get_muon_momentum(step)` function [train.py:527-529]() implements a step-based momentum warmup:

```python
def get_muon_momentum(step):
    frac = min(step / 300, 1)
    return (1 - frac) * 0.85 + frac * 0.95
```

This linearly interpolates from `0.85` to `0.95` over the first 300 steps. Unlike the LR schedule, this is **step-based** rather than time-based [train.py:528]().

### Weight Decay Schedule

The `get_weight_decay(progress)` function [train.py:531-532]() decays weight decay to zero:

```python
def get_weight_decay(progress):
    return WEIGHT_DECAY * (1 - progress)
```

Starting from `WEIGHT_DECAY = 0.2` [train.py:443](), this linearly decays to `0.0` by the end of the time budget.

### Schedule Application Logic

The following diagram maps the scheduling functions to the `optimizer.param_groups` structure.

```mermaid
graph TB
    subgraph "Scheduling Logic (train.py:554-563)"
        CALC["Calculate Schedules"] --> LRM["lrm = get_lr_multiplier(progress)"]
        CALC --> MOM["muon_momentum = get_muon_momentum(step)"]
        CALC --> WD["muon_weight_decay = get_weight_decay(progress)"]
        
        LRM --> LOOP["for group in optimizer.param_groups"]
        MOM --> LOOP
        WD --> LOOP
        
        LOOP --> SETLR["group['lr'] = group['initial_lr'] * lrm"]
        SETLR --> CHECK{"group['kind'] == 'muon'?"}
        CHECK -->|Yes| SETMOM["group['momentum'] = muon_momentum"]
        SETMOM --> SETWD["group['weight_decay'] = muon_weight_decay"]
        CHECK -->|No| SKIP["Skip momentum/WD update"]
        SETWD --> NEXT["Next group"]
        SKIP --> NEXT
    end
```

**Sources**: [train.py:443](), [train.py:527-532](), [train.py:554-563]()

---

## Progress Tracking and Time Budget Enforcement

### Progress Calculation

The `progress` variable represents fractional completion of the time budget [train.py:555]():

```python
progress = min(total_training_time / TIME_BUDGET, 1.0)
```

### Warmup Exclusion

The first 10 steps are excluded from `total_training_time` to avoid counting PyTorch compilation and initialization overhead [train.py:578-579]():

```python
if step > 10:
    total_training_time += dt
```

### Time Budget Enforcement

Training terminates when both conditions are met [train.py:603-604]():

1. `step > 10` - past warmup.
2. `total_training_time >= TIME_BUDGET` - budget exhausted.

This ensures at least 11 steps execute before time-based termination, allowing throughput metrics to stabilize.

**Sources**: [train.py:540](), [train.py:555](), [train.py:574-579](), [train.py:603-604]()

---

## Fast-Fail Detection

To prevent wasting time on diverged runs, the training loop aborts immediately if the loss becomes NaN or explodes [train.py:569-572]():

```python
if math.isnan(train_loss_f) or train_loss_f > 100:
    print("FAIL")
    exit(1)
```

This fast-fail mechanism:
- **Detects NaN**: Catches numerical instability.
- **Detects Explosion**: A loss threshold of 100 indicates severe divergence.
- **Immediate Exit**: `exit(1)` terminates the process, allowing the agent to detect failure via exit codes.

**Sources**: [train.py:567-572]()

---

## Garbage Collection Management

Python's garbage collector can cause non-deterministic stalls. The loop manages GC explicitly to minimize interruptions [train.py:592-599]():

- **Step 0** [train.py:593-596](): `gc.collect()` cleans up initialization; `gc.freeze()` marks objects as permanent; `gc.disable()` turns off automatic collection.
- **Every 5000 steps** [train.py:597-598](): `gc.collect()` is called manually to prevent unbounded memory growth.

**Sources**: [train.py:592-599]()

---

## Final Evaluation and Metrics Output

After the training loop terminates, the model switches to `eval()` mode [train.py:611]() and outputs standardized metrics.

### Evaluation

The validation metric is computed using the fixed harness [train.py:613]():

```python
val_bpb = evaluate_bpb(model, tokenizer, DEVICE_BATCH_SIZE)
```

### Output Summary

The final summary is printed with labeled metrics for agent parsing [train.py:621-630]():

| Metric | Code Entity | Description |
|--------|-------------|-------------|
| `val_bpb` | `val_bpb` | Primary optimization target |
| `peak_vram_mb` | `torch.cuda.max_memory_allocated() / 1e6` | Soft constraint for hardware limits |
| `mfu_percent` | `mfu` | Training efficiency metric |
| `total_tokens_M` | `total_tokens / 1e6` | Throughput summary |
| `num_params_M` | `sum(p.numel() for p in model.parameters()) / 1e6` | Model scale |

**Sources**: [train.py:611-631](), [prepare.py:26]()

---

