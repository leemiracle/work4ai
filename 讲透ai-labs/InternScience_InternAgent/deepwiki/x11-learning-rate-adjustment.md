<!-- source: DeepWiki mcp.deepwiki.com · repo InternScience/InternAgent · extra page Learning Rate Adjustment · fetched 2026-11-19 -->

# Learning Rate Adjustment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tasks/AutoTSF/utils/tools.py](tasks/AutoTSF/utils/tools.py)

</details>



## Purpose and Scope

This document describes the `adjust_learning_rate` function in the AutoTSF training pipeline, which implements multiple learning rate scheduling strategies to optimize model convergence. The function dynamically modifies the optimizer's learning rate based on the current training epoch and selected strategy.

For information about other training utilities, see [Early Stopping](#5.5.2) and [Data Standardization](#5.5.3). For details on how this function integrates into the training loop, see [Training Loop (Exp_Main)](#5.4.2).

**Sources:** [tasks/AutoTSF/utils/tools.py:9-31]()

---

## Overview

The `adjust_learning_rate` function provides six distinct learning rate scheduling strategies that control how the learning rate decreases during training. This function is called once per epoch during training to update the optimizer's learning rate and log the adjustment to TensorBoard.

Learning rate adjustment is critical for time series forecasting models because:
- **Early training**: Higher learning rates enable faster convergence
- **Later training**: Lower learning rates allow fine-tuning and prevent oscillation
- **Different datasets**: Different decay schedules may be optimal for different time series characteristics

**Sources:** [tasks/AutoTSF/utils/tools.py:9-31]()

---

## Function Signature and Parameters

```python
def adjust_learning_rate(optimizer, epoch, args, writer)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `optimizer` | `torch.optim.Optimizer` | The PyTorch optimizer instance whose learning rate will be adjusted |
| `epoch` | `int` | Current training epoch (1-indexed) |
| `args` | Object with `lradj` and `learning_rate` attributes | Configuration object containing the strategy type (`args.lradj`) and initial learning rate (`args.learning_rate`) |
| `writer` | `torch.utils.tensorboard.SummaryWriter` | TensorBoard writer for logging learning rate changes |

**Sources:** [tasks/AutoTSF/utils/tools.py:9-31]()

---

## Learning Rate Strategies

The function supports six different strategies, selected via the `args.lradj` parameter:

### Strategy Comparison Table

| Strategy | Type | Behavior | Use Case |
|----------|------|----------|----------|
| `type1` | Exponential decay | lr × 0.5^((epoch-1)) | Aggressive decay every epoch |
| `type2` | Fixed schedule | Predefined lr at specific epochs | Fine-grained control |
| `3` | Single step | Full lr until epoch 10, then lr × 0.1 | Short training runs |
| `4` | Single step | Full lr until epoch 15, then lr × 0.1 | Medium training runs |
| `5` | Single step | Full lr until epoch 25, then lr × 0.1 | Long training runs |
| `6` | Single step | Full lr until epoch 5, then lr × 0.1 | Very short training runs |

### Strategy: type1 (Exponential Decay)

**Implementation:** [tasks/AutoTSF/utils/tools.py:11-12]()

```
lr_adjust = {epoch: args.learning_rate * (0.5 ** ((epoch - 1) // 1))}
```

Halves the learning rate at every epoch. This aggressive decay schedule is suitable when early stopping is used and rapid convergence is desired.

**Example progression** (assuming `learning_rate=0.01`):
- Epoch 1: 0.01
- Epoch 2: 0.005
- Epoch 3: 0.0025
- Epoch 4: 0.00125

### Strategy: type2 (Fixed Schedule)

**Implementation:** [tasks/AutoTSF/utils/tools.py:13-17]()

```
lr_adjust = {
    2: 5e-5, 4: 1e-5, 6: 5e-6, 8: 1e-6,
    10: 5e-7, 15: 1e-7, 20: 5e-8
}
```

Uses predefined learning rates at specific epochs. This schedule is independent of the initial `args.learning_rate` and provides manual control over the learning trajectory. The learning rate remains constant between specified epochs.

**Characteristics:**
- Epoch 1: Uses initial `args.learning_rate`
- Epoch 2-3: 5e-5
- Epoch 4-5: 1e-5
- Continues according to schedule
- Unlisted epochs retain previous value

### Strategy: 3, 4, 5, 6 (Single Step Decay)

**Implementation:** [tasks/AutoTSF/utils/tools.py:18-25]()

These four strategies implement a single step decay pattern where the learning rate remains at `args.learning_rate` until a threshold epoch, then drops to 10% of the original value.

| Strategy | Threshold Epoch | Purpose |
|----------|----------------|---------|
| `6` | 5 | Rapid initial learning, early fine-tuning |
| `3` | 10 | Balanced short-term training |
| `4` | 15 | Standard medium-term training |
| `5` | 25 | Extended training with late fine-tuning |

**Sources:** [tasks/AutoTSF/utils/tools.py:11-25]()

---

## Learning Rate Adjustment Decision Flow

```mermaid
flowchart TD
    Start["adjust_learning_rate(optimizer, epoch, args, writer)"] --> CheckStrategy{"args.lradj"}
    
    CheckStrategy -->|"type1"| Type1["Exponential Decay<br/>lr = args.learning_rate × 0.5^(epoch-1)"]
    CheckStrategy -->|"type2"| Type2["Fixed Schedule<br/>epoch 2→5e-5, 4→1e-5, 6→5e-6, etc."]
    CheckStrategy -->|"3"| Type3["Single Step<br/>epoch < 10 ? full lr : lr × 0.1"]
    CheckStrategy -->|"4"| Type4["Single Step<br/>epoch < 15 ? full lr : lr × 0.1"]
    CheckStrategy -->|"5"| Type5["Single Step<br/>epoch < 25 ? full lr : lr × 0.1"]
    CheckStrategy -->|"6"| Type6["Single Step<br/>epoch < 5 ? full lr : lr × 0.1"]
    
    Type1 --> BuildDict["Build lr_adjust dict<br/>{epoch: new_lr}"]
    Type2 --> BuildDict
    Type3 --> BuildDict
    Type4 --> BuildDict
    Type5 --> BuildDict
    Type6 --> BuildDict
    
    BuildDict --> CheckEpoch{"epoch in<br/>lr_adjust.keys()?"}
    
    CheckEpoch -->|Yes| UpdateLR["Update optimizer param_groups<br/>for param_group in optimizer.param_groups:<br/>    param_group['lr'] = lr"]
    CheckEpoch -->|No| LogOnly["Log current lr to TensorBoard"]
    
    UpdateLR --> Print["print('Updating learning rate to {lr}')"]
    Print --> Log["writer.add_scalar('Learning Rate', lr, epoch)"]
    LogOnly --> Log
    
    Log --> End["Return (void)"]
```

**Sources:** [tasks/AutoTSF/utils/tools.py:9-31]()

---

## Optimizer Update Mechanism

The function updates the learning rate by directly modifying the `lr` attribute of each parameter group in the optimizer:

**Implementation:** [tasks/AutoTSF/utils/tools.py:26-30]()

```python
if epoch in lr_adjust.keys():
    lr = lr_adjust[epoch]
    for param_group in optimizer.param_groups:
        param_group['lr'] = lr
    print('Updating learning rate to {}'.format(lr))
```

### Parameter Groups

Most AutoTSF experiments use a single parameter group containing all model parameters. However, the implementation supports multiple parameter groups, which allows for:
- Different learning rates for different layers
- Separate schedules for bias vs. weight parameters
- Frozen parameters with lr=0

Each parameter group is a dictionary with at least the following keys:
- `params`: List of `torch.Tensor` parameters
- `lr`: Learning rate for this group
- Other optimizer-specific settings (momentum, weight_decay, etc.)

**Sources:** [tasks/AutoTSF/utils/tools.py:26-30]()

---

## TensorBoard Logging

Every epoch, the function logs the current learning rate to TensorBoard:

**Implementation:** [tasks/AutoTSF/utils/tools.py:31]()

```python
writer.add_scalar("Learning Rate", lr_adjust[epoch], epoch)
```

This creates a scalar plot in TensorBoard under the tag `"Learning Rate"` showing how the learning rate evolves throughout training. This visualization helps diagnose:
- Whether the learning rate schedule is being applied correctly
- If early stopping occurs before scheduled learning rate changes
- Correlation between learning rate changes and validation loss improvements

**Sources:** [tasks/AutoTSF/utils/tools.py:31]()

---

## Integration with Training Loop

The `adjust_learning_rate` function is called from the `Exp_Main.train` method at the beginning of each training epoch:

```mermaid
sequenceDiagram
    participant TrainLoop as "Exp_Main.train()"
    participant AdjustLR as "adjust_learning_rate()"
    participant Optimizer as "torch.optim.Adam"
    participant Writer as "SummaryWriter"
    
    TrainLoop->>TrainLoop: "for epoch in range(args.train_epochs):"
    TrainLoop->>AdjustLR: "adjust_learning_rate(optimizer, epoch, args, writer)"
    
    AdjustLR->>AdjustLR: "Calculate new_lr based on args.lradj"
    
    alt "epoch triggers lr change"
        AdjustLR->>Optimizer: "for pg in optimizer.param_groups:<br/>    pg['lr'] = new_lr"
        Optimizer-->>AdjustLR: "Learning rate updated"
        AdjustLR->>TrainLoop: "print('Updating learning rate to {new_lr}')"
    end
    
    AdjustLR->>Writer: "writer.add_scalar('Learning Rate', lr, epoch)"
    Writer-->>AdjustLR: "Logged"
    
    AdjustLR-->>TrainLoop: "Return"
    
    TrainLoop->>TrainLoop: "for batch in train_loader:<br/>    # Forward pass<br/>    # Backward pass<br/>    optimizer.step()"
```

**Key points:**
1. Learning rate adjustment occurs **before** any training batches are processed in the epoch
2. The new learning rate applies to **all** optimizer steps within that epoch
3. TensorBoard logging happens regardless of whether the learning rate changed
4. The function modifies the optimizer in-place and returns nothing

**Sources:** [tasks/AutoTSF/utils/tools.py:9-31]()

---

## Usage Example

Here's how learning rate adjustment is configured and used in a typical AutoTSF experiment:

### Configuration

Command-line argument in `launcher.sh` or direct invocation:
```bash
python experiment.py \
    --lradj type1 \
    --learning_rate 0.01 \
    --train_epochs 10
```

### Runtime Behavior

For `lradj=type1` with `learning_rate=0.01`:

| Epoch | Learning Rate | Optimizer State Updated | Console Output |
|-------|---------------|------------------------|----------------|
| 1 | 0.01 | Yes | "Updating learning rate to 0.01" |
| 2 | 0.005 | Yes | "Updating learning rate to 0.005" |
| 3 | 0.0025 | Yes | "Updating learning rate to 0.0025" |
| 4 | 0.00125 | Yes | "Updating learning rate to 0.00125" |

For `lradj=4` with `learning_rate=0.001`:

| Epoch | Learning Rate | Optimizer State Updated | Console Output |
|-------|---------------|------------------------|----------------|
| 1-14 | 0.001 | Yes (epoch 1 only) | "Updating learning rate to 0.001" (epoch 1 only) |
| 15 | 0.0001 | Yes | "Updating learning rate to 0.0001" |
| 16+ | 0.0001 | No | (no output) |

**Sources:** [tasks/AutoTSF/utils/tools.py:9-31]()

---

## Code Entity Reference

```mermaid
classDiagram
    class adjust_learning_rate {
        +adjust_learning_rate(optimizer, epoch, args, writer) void
    }
    
    class Optimizer {
        +param_groups: List~dict~
        +step()
        +zero_grad()
    }
    
    class SummaryWriter {
        +add_scalar(tag: str, value: float, step: int)
        +close()
    }
    
    class Args {
        +lradj: str
        +learning_rate: float
        +train_epochs: int
    }
    
    class ParamGroup {
        +params: List~Tensor~
        +lr: float
        +weight_decay: float
    }
    
    adjust_learning_rate --> Optimizer: "modifies param_groups"
    adjust_learning_rate --> SummaryWriter: "logs with add_scalar()"
    adjust_learning_rate --> Args: "reads lradj, learning_rate"
    Optimizer *-- ParamGroup: "contains"
```

### Key Code Entities

| Entity | Type | Location | Purpose |
|--------|------|----------|---------|
| `adjust_learning_rate` | Function | [tasks/AutoTSF/utils/tools.py:9-31]() | Main learning rate scheduling function |
| `optimizer.param_groups` | List[dict] | PyTorch | List of parameter groups, each with `lr` attribute |
| `args.lradj` | String | Command-line arg | Selects scheduling strategy |
| `args.learning_rate` | Float | Command-line arg | Initial learning rate |
| `writer.add_scalar` | Method | TensorBoard | Logs learning rate for visualization |

**Sources:** [tasks/AutoTSF/utils/tools.py:9-31]()

---

## Strategy Selection Guidelines

Choose a learning rate strategy based on your experimental requirements:

### Quick Reference

```mermaid
flowchart LR
    Start["Select Learning Rate Strategy"]
    
    Start --> Q1{"Expected training<br/>duration?"}
    
    Q1 -->|"Very short<br/>(< 10 epochs)"| Q2{"Need fine control?"}
    Q1 -->|"Short<br/>(10-20 epochs)"| Type3_4["Use strategy '3' or '4'"]
    Q1 -->|"Long<br/>(> 20 epochs)"| Type5["Use strategy '5'"]
    
    Q2 -->|"Yes"| Type2["Use 'type2'<br/>Manual schedule"]
    Q2 -->|"No"| Type6["Use '6'<br/>Step at epoch 5"]
    
    Type3_4 --> End["Configure args.lradj"]
    Type5 --> End
    Type2 --> End
    Type6 --> End
    
    Start --> Q3{"Need aggressive decay?"}
    Q3 -->|"Yes"| Type1["Use 'type1'<br/>Exponential decay"]
    Type1 --> End
```

### Recommendations

**Use `type1` when:**
- Training with strong early stopping (patience < 5)
- Dataset is small and model converges quickly
- You want to explore many learning rate values in one run

**Use `type2` when:**
- You have prior knowledge of optimal learning rates at specific epochs
- Fine-tuning a pre-trained model with specific requirements
- Reproducing results from a paper with fixed schedules

**Use strategies 3-6 when:**
- Training duration is predictable
- You want simple, interpretable behavior
- Standard step decay is sufficient for your task

**Sources:** [tasks/AutoTSF/utils/tools.py:9-31]()

---

