<!-- source: DeepWiki mcp.deepwiki.com · repo fra31/auto-attack · page 6 State Management · fetched 2026-11-28 -->

# State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoattack/state.py](autoattack/state.py)

</details>



This document covers AutoAttack's state management system, which enables resumable adversarial evaluations by persisting attack progress and robustness results to disk. The system is built around the `EvaluationState` class that tracks which attacks have been executed, maintains robust flags for each sample, and provides automatic persistence with timeout-based saving.

For detailed information about the EvaluationState implementation specifics, see [EvaluationState System](#6.1).

## Overview

AutoAttack's state management system addresses the need for long-running adversarial evaluations to be resumable in case of interruption. Since comprehensive robustness evaluations can take hours or days to complete, the system automatically saves evaluation progress to disk and allows resumption from the last saved state.

The core component is the `EvaluationState` dataclass in [autoattack/state.py](), which maintains all necessary information to resume an evaluation including attack completion status, robust flags for each sample, and accuracy metrics.

**State Management Architecture**

```mermaid
graph TD
    INIT["EvaluationState.__init__()"] --> TRACK_ATTACKS["Set[str] _attacks_to_run"]
    INIT --> TRACK_RUN["Set[str] _run_attacks"]
    INIT --> ROBUST_FLAGS["torch.Tensor _robust_flags"]
    
    ATTACK1["Attack 1 Execution"] --> UPDATE_RUN["add_run_attack()"]
    UPDATE_RUN --> UPDATE_FLAGS["robust_flags.setter"]
    UPDATE_FLAGS --> AUTO_SAVE["to_disk() with timeout"]
    
    AUTO_SAVE --> JSON_FILE["state.json on disk"]
    JSON_FILE --> RESUME["from_disk() class method"]
    RESUME --> RESTORED_STATE["Restored EvaluationState"]
    
    ATTACK2["Attack 2 Execution"] --> UPDATE_RUN
    ATTACK3["Attack N Execution"] --> UPDATE_RUN
```

Sources: [autoattack/state.py:11-90]()

## EvaluationState Class Structure

The `EvaluationState` dataclass serves as the central state container with the following key attributes:

| Attribute | Type | Purpose |
|-----------|------|---------|
| `_attacks_to_run` | `Set[str]` | Names of attacks planned for execution |
| `_run_attacks` | `Set[str]` | Names of attacks already completed |
| `_robust_flags` | `torch.Tensor` | Boolean tensor tracking robust samples |
| `path` | `Optional[Path]` | File system path for state persistence |
| `_clean_accuracy` | `float` | Accuracy on clean (unperturbed) samples |

The class enforces immutability for `_attacks_to_run` after construction, preventing accidental modification of the planned attack sequence [autoattack/state.py:70-72]().

**EvaluationState Data Flow**

```mermaid
graph LR
    subgraph "Initialization"
        ATTACKS_PLAN["_attacks_to_run<br/>{'apgd-ce', 'apgd-t', 'fab-t', 'square'}"]
        EMPTY_RUN["_run_attacks<br/>set()"]
        NO_FLAGS["_robust_flags<br/>None"]
    end
    
    subgraph "During Execution"
        ATTACK_COMPLETE["Attack Completes"]
        ADD_RUN["add_run_attack('apgd-ce')"]
        UPDATE_FLAGS["robust_flags = updated_tensor"]
        SAVE_STATE["to_disk() triggered"]
    end
    
    subgraph "Progress Tracking"
        REMAINING["attacks_to_run - run_attacks"]
        ACCURACY["robust_accuracy property"]
        COMPLETENESS["All attacks finished?"]
    end
    
    ATTACKS_PLAN --> ATTACK_COMPLETE
    EMPTY_RUN --> ADD_RUN
    NO_FLAGS --> UPDATE_FLAGS
    
    ADD_RUN --> SAVE_STATE
    UPDATE_FLAGS --> SAVE_STATE
    
    SAVE_STATE --> REMAINING
    UPDATE_FLAGS --> ACCURACY
    REMAINING --> COMPLETENESS
```

Sources: [autoattack/state.py:13-19](), [autoattack/state.py:62-64](), [autoattack/state.py:54-56]()

## Persistence Mechanism

The state management system uses JSON serialization for persistence with automatic timeout-based saving to balance data safety with performance. The `to_disk()` method implements a 60-second timeout to prevent excessive disk I/O [autoattack/state.py:21-33]().

### Serialization Process

The persistence mechanism handles conversion between Python objects and JSON format:

- **Torch tensors**: Converted to CPU and serialized as lists [autoattack/state.py:29-30]()
- **Sets**: Converted to lists for JSON compatibility [autoattack/state.py:31]()
- **Path objects**: Serialized as strings using default JSON string conversion [autoattack/state.py:33]()
- **Datetime objects**: Converted using ISO format strings [autoattack/state.py:46]()

### Recovery and Validation

The `from_disk()` class method reconstructs the state object with type conversion and validation:

```python
# Tensor reconstruction with explicit boolean dtype
d["_robust_flags"] = torch.tensor(d["_robust_flags"], dtype=torch.bool)

# Path validation with warning for mismatches
if path != d["path"]:
    warnings.warn(UserWarning("The given path is different..."))
```

Sources: [autoattack/state.py:35-47]()

**Persistence Lifecycle**

```mermaid
stateDiagram-v2
    [*] --> InMemory: "EvaluationState created"
    
    InMemory --> CheckTimeout: "Property updated"
    CheckTimeout --> InMemory: "< 60 seconds since last save"
    CheckTimeout --> Serializing: "> 60 seconds OR force=True"
    
    Serializing --> ConvertTensor: "asdict(self)"
    ConvertTensor --> ConvertSets: "_robust_flags.cpu().tolist()"
    ConvertSets --> WriteJSON: "_run_attacks = list(...)"
    WriteJSON --> InMemory: "JSON written to disk"
    
    InMemory --> [*]: "Evaluation complete"
    
    note right of CheckTimeout
        _SAVE_TIMEOUT = 60 seconds
        Prevents excessive disk I/O
    end note
    
    note right of WriteJSON
        JSON format enables
        cross-language compatibility
    end note
```

Sources: [autoattack/state.py:21-33](), [autoattack/state.py:18]()

## Progress Tracking

The state management system tracks evaluation progress through set operations on attack names. The system maintains two sets that enable progress calculation and completion detection:

- **Planned attacks**: `_attacks_to_run` (immutable after construction)
- **Completed attacks**: `_run_attacks` (grows as attacks finish)

### Attack Completion Workflow

When an attack completes, the system updates both the attack registry and robust flags:

1. `add_run_attack(attack_name)` adds the attack to the completed set [autoattack/state.py:62-64]()
2. Setting `robust_flags` triggers immediate persistence [autoattack/state.py:54-56]()
3. Both operations call `to_disk()` with appropriate timing logic

The `robust_accuracy` property provides real-time robustness metrics but warns if accessed before all planned attacks complete [autoattack/state.py:84-90]().

## Accuracy Tracking

The state system maintains both clean and robust accuracy metrics:

### Clean Accuracy
- Set once during evaluation initialization
- Represents model performance on unperturbed samples
- Triggers immediate persistence when set [autoattack/state.py:78-81]()

### Robust Accuracy  
- Calculated dynamically from current `robust_flags` tensor
- Represents percentage of samples remaining robust after attacks
- Issues warnings if checked before evaluation completion [autoattack/state.py:87-89]()

**Accuracy Calculation Flow**

```mermaid
graph TD
    CLEAN_SAMPLES["Clean Input Samples"] --> CLEAN_PRED["Model Predictions"]
    CLEAN_PRED --> CLEAN_ACC["clean_accuracy = correct/total"]
    
    ROBUST_FLAGS["robust_flags tensor<br/>[True, False, True, ...]"] --> MEAN_CALC["robust_flags.float().mean()"]
    MEAN_CALC --> ROBUST_ACC["robust_accuracy percentage"]
    
    COMPLETION_CHECK{"All attacks<br/>completed?"} --> |No| WARNING["Issue completion warning"]
    COMPLETION_CHECK --> |Yes| FINAL_RESULT["Final robust accuracy"]
    
    CLEAN_ACC --> FORCE_SAVE["to_disk(force=True)"]
    ROBUST_ACC --> COMPLETION_CHECK
    
    WARNING --> ROBUST_ACC
    FINAL_RESULT --> ROBUST_ACC
```

Sources: [autoattack/state.py:75-81](), [autoattack/state.py:84-90]()

## Usage Patterns

The state management system operates transparently within AutoAttack evaluations. Users interact with it primarily through:

1. **Automatic state creation** during AutoAttack initialization
2. **Optional state file specification** for custom persistence locations  
3. **Automatic resumption** when restarting interrupted evaluations
4. **Progress monitoring** through accuracy properties and completion status

The system's timeout-based persistence ensures data safety without requiring explicit save operations, while the JSON format enables inspection and debugging of evaluation state outside the Python environment.

Sources: [autoattack/state.py:1-90]()

---

