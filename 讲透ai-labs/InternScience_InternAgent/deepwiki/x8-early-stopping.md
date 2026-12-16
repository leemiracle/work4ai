<!-- source: DeepWiki mcp.deepwiki.com · repo InternScience/InternAgent · extra page Early Stopping · fetched 2026-11-19 -->

# Early Stopping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tasks/AutoTSF/utils/tools.py](tasks/AutoTSF/utils/tools.py)

</details>



## Purpose and Scope

This document explains the `EarlyStopping` class implementation used in AutoTSF to prevent overfitting during model training. Early stopping monitors validation loss and halts training when performance stops improving, automatically saving the best model checkpoint.

For information about the training loop that uses early stopping, see [Training Loop (Exp_Main)](#5.4.2). For other training utilities, see [Learning Rate Adjustment](#5.5.1) and [Data Standardization](#5.5.3).

---

## Overview

The `EarlyStopping` class implements a patience-based early stopping mechanism. It tracks validation loss across epochs and stops training when the loss fails to improve for a specified number of consecutive epochs (the "patience" parameter). This prevents the model from overfitting to the training data by identifying when further training degrades generalization performance.

**Sources:** [tasks/AutoTSF/utils/tools.py:33-63]()

---

## Class Definition

### EarlyStopping Class

The `EarlyStopping` class is defined in [tasks/AutoTSF/utils/tools.py:33-63]() and serves as a callable object that monitors training progress.

#### Constructor Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `patience` | `int` | `7` | Number of epochs with no improvement after which training will be stopped |
| `verbose` | `bool` | `False` | Whether to print messages when validation loss improves |
| `delta` | `float` | `0` | Minimum change in validation loss to qualify as an improvement |
| `pred_len` | `int` | `96` | Prediction horizon length, used in checkpoint filename |

#### Instance Attributes

| Attribute | Type | Initial Value | Description |
|-----------|------|---------------|-------------|
| `counter` | `int` | `0` | Counter for epochs without improvement |
| `best_score` | `float` or `None` | `None` | Best validation score (negative loss) observed |
| `early_stop` | `bool` | `False` | Flag indicating whether training should stop |
| `val_loss_min` | `float` | `np.Inf` | Minimum validation loss observed |

**Sources:** [tasks/AutoTSF/utils/tools.py:34-42]()

---

## Early Stopping State Machine

```mermaid
stateDiagram-v2
    [*] --> Initialized: "EarlyStopping(patience, verbose, delta, pred_len)"
    
    Initialized --> FirstEpoch: "First __call__(val_loss, model, path)"
    FirstEpoch --> BestScoreSet: "best_score = -val_loss"
    BestScoreSet --> SaveCheckpoint1: "save_checkpoint()"
    SaveCheckpoint1 --> Monitoring
    
    Monitoring --> CheckImprovement: "Each epoch: __call__(val_loss, model, path)"
    
    CheckImprovement --> Improved: "score >= best_score + delta"
    CheckImprovement --> NoImprovement: "score < best_score + delta"
    
    Improved --> UpdateBestScore: "best_score = score"
    UpdateBestScore --> SaveCheckpoint2: "save_checkpoint()"
    SaveCheckpoint2 --> ResetCounter: "counter = 0"
    ResetCounter --> Monitoring
    
    NoImprovement --> IncrementCounter: "counter += 1"
    IncrementCounter --> CheckPatience: "counter >= patience?"
    
    CheckPatience --> SetEarlyStop: "Yes: early_stop = True"
    CheckPatience --> Monitoring: "No: continue"
    
    SetEarlyStop --> [*]: "Training stopped"
```

**Diagram: Early Stopping State Transitions**

The state machine shows how `EarlyStopping` transitions between states based on validation loss improvements. The `score` is computed as negative validation loss, so higher scores indicate better performance.

**Sources:** [tasks/AutoTSF/utils/tools.py:44-57]()

---

## Core Methods

### The `__call__` Method

The `__call__` method [tasks/AutoTSF/utils/tools.py:44-57]() is invoked during training after each validation step. It evaluates whether training should continue.

```mermaid
flowchart TD
    Start["__call__(val_loss, model, path)"] --> ComputeScore["score = -val_loss"]
    
    ComputeScore --> CheckFirst{"best_score is None?"}
    
    CheckFirst -->|Yes| InitBest["best_score = score"]
    InitBest --> SaveInit["save_checkpoint(val_loss, model, path)"]
    SaveInit --> End["Return"]
    
    CheckFirst -->|No| CheckImprovement{"score < best_score + delta?"}
    
    CheckImprovement -->|Yes - No Improvement| IncrCounter["counter += 1"]
    IncrCounter --> PrintCounter["Print: EarlyStopping counter: X out of Y"]
    PrintCounter --> CheckPatience{"counter >= patience?"}
    
    CheckPatience -->|Yes| SetStop["early_stop = True"]
    SetStop --> End
    
    CheckPatience -->|No| End
    
    CheckImprovement -->|No - Improved| UpdateBest["best_score = score"]
    UpdateBest --> SaveModel["save_checkpoint(val_loss, model, path)"]
    SaveModel --> ResetCount["counter = 0"]
    ResetCount --> End
```

**Diagram: Early Stopping Decision Flow**

The method converts validation loss to a score (negative loss) and compares against the best score plus delta. The delta parameter allows for small fluctuations in validation loss without triggering the patience counter.

**Sources:** [tasks/AutoTSF/utils/tools.py:44-57]()

### The `save_checkpoint` Method

The `save_checkpoint` method [tasks/AutoTSF/utils/tools.py:59-63]() persists the model state when validation performance improves.

**Method Signature:**
```python
def save_checkpoint(self, val_loss, model, path)
```

**Behavior:**
1. If `verbose=True`, prints a message showing the validation loss decrease
2. Saves the model's state dictionary to `{path}/best_{pred_len}.pth`
3. Updates `val_loss_min` to the new best validation loss

**Checkpoint Filename Pattern:** The checkpoint is saved as `best_{pred_len}.pth`, where `{pred_len}` is the prediction horizon. For example, with `pred_len=96`, the file would be `best_96.pth`. This allows multiple prediction horizons to maintain separate best models in the same checkpoint directory.

**Sources:** [tasks/AutoTSF/utils/tools.py:59-63]()

---

## Integration with Training Loop

```mermaid
sequenceDiagram
    participant TL as "Training Loop<br/>(exp_main.py)"
    participant ES as "EarlyStopping<br/>Instance"
    participant M as "Model"
    participant FS as "File System"
    
    TL->>ES: "Initialize: EarlyStopping(patience=7)"
    Note over ES: "counter=0, best_score=None<br/>early_stop=False"
    
    loop "For each epoch"
        TL->>TL: "Train on training set"
        TL->>TL: "Validate on validation set"
        TL->>TL: "val_loss = compute_validation_loss()"
        
        TL->>ES: "__call__(val_loss, model, path)"
        
        alt "First epoch or improved"
            ES->>ES: "Update best_score"
            ES->>M: "model.state_dict()"
            M-->>ES: "Model parameters"
            ES->>FS: "torch.save(state_dict, path/best_{pred_len}.pth)"
            ES-->>TL: "counter=0, early_stop=False"
        else "No improvement"
            ES->>ES: "counter += 1"
            ES->>ES: "Check counter >= patience"
            
            alt "Patience exceeded"
                ES->>ES: "early_stop = True"
                ES-->>TL: "early_stop=True"
                TL->>TL: "Break training loop"
            else "Patience not exceeded"
                ES-->>TL: "early_stop=False"
            end
        end
        
        TL->>TL: "Check early_stopping.early_stop"
        
        alt "early_stop == True"
            TL->>TL: "Exit training loop"
        else "early_stop == False"
            TL->>TL: "Continue to next epoch"
        end
    end
```

**Diagram: Early Stopping Integration Sequence**

The training loop creates an `EarlyStopping` instance at the beginning of training and invokes it after each validation phase. The loop checks the `early_stop` flag to determine whether to continue training.

**Sources:** [tasks/AutoTSF/utils/tools.py:33-63]()

---

## Usage Example

While the actual usage occurs in the `Exp_Main` class (see [Training Loop (Exp_Main)](#5.4.2)), the typical usage pattern is:

```python
# Initialization
early_stopping = EarlyStopping(patience=7, verbose=True, delta=0, pred_len=96)

# During training loop
for epoch in range(num_epochs):
    # ... training code ...
    
    vali_loss = validate(model, validation_loader)
    
    # Check early stopping
    early_stopping(vali_loss, model, checkpoint_path)
    
    if early_stopping.early_stop:
        print("Early stopping triggered")
        break
```

**Sources:** [tasks/AutoTSF/utils/tools.py:33-63]()

---

## Key Design Decisions

### Score vs. Loss Convention

The class internally works with scores (negative loss) rather than raw loss values [tasks/AutoTSF/utils/tools.py:45](). This convention means:
- Higher scores are better
- The comparison `score < best_score + delta` checks for lack of improvement
- The saved metric `val_loss_min` remains in loss units for interpretability

### Delta Parameter

The `delta` parameter [tasks/AutoTSF/utils/tools.py:41]() provides a threshold for what constitutes "improvement". A positive delta (e.g., `delta=0.001`) requires the validation loss to decrease by at least that amount to be considered an improvement. This prevents early stopping from being triggered by minor fluctuations.

### Prediction Length in Checkpoint Name

Including `pred_len` in the checkpoint filename [tasks/AutoTSF/utils/tools.py:62]() allows AutoTSF's multi-horizon evaluation (see [Experiment Runner](#5.4.1)) to maintain separate best models for different prediction horizons (e.g., `best_96.pth`, `best_192.pth`, `best_336.pth`).

**Sources:** [tasks/AutoTSF/utils/tools.py:33-63]()

---

## Configuration and Hyperparameters

| Hyperparameter | Typical Value | Impact |
|----------------|---------------|--------|
| `patience=3` | Low patience | Stops quickly, may underfit |
| `patience=7` | Default | Balanced between training time and overfitting prevention |
| `patience=15` | High patience | Allows more training, higher risk of overfitting |
| `delta=0` | No threshold | Any improvement counts |
| `delta=0.001` | Small threshold | Requires meaningful improvement |
| `verbose=True` | Logging enabled | Prints checkpoint save messages for monitoring |

The default `patience=7` [tasks/AutoTSF/utils/tools.py:34]() means training stops if validation loss doesn't improve for 7 consecutive epochs. This balances computational efficiency with allowing the model sufficient opportunity to find better solutions.

**Sources:** [tasks/AutoTSF/utils/tools.py:34-42]()

---

## Relationship to Other Training Utilities

```mermaid
graph TB
    TrainingLoop["Training Loop<br/>(Exp_Main class)"]
    
    EarlyStopping["EarlyStopping<br/>(tools.py:33-63)"]
    LRAdj["adjust_learning_rate<br/>(tools.py:9-31)"]
    Scaler["StandardScaler<br/>(tools.py:73-82)"]
    
    TrainingLoop -->|"Monitor validation loss"| EarlyStopping
    TrainingLoop -->|"Adjust LR each epoch"| LRAdj
    TrainingLoop -->|"Scale/unscale data"| Scaler
    
    EarlyStopping -->|"Saves"| Checkpoint["best_{pred_len}.pth"]
    EarlyStopping -->|"Sets flag"| StopFlag["early_stop = True"]
    
    StopFlag -->|"Breaks"| TrainingLoop
```

**Diagram: Early Stopping in the Training Utilities Ecosystem**

The `EarlyStopping` class is one of three core training utilities in `tools.py`. While learning rate adjustment optimizes the training process and the scaler normalizes data, early stopping determines when to halt training based on validation performance.

**Sources:** [tasks/AutoTSF/utils/tools.py:1-110]()

---

