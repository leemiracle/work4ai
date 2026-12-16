<!-- source: DeepWiki mcp.deepwiki.com · repo ghliu/pytorch-ddpg · page 6 Utilities and Helpers · fetched 2026-12-07 -->

# Utilities and Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [util.py](util.py)

</details>



This page documents the utility functions and helper modules that provide essential support functionality across the DDPG implementation. These utilities handle tensor operations, GPU management, network parameter updates, console output formatting, and experiment organization.

The utilities are primarily contained in [util.py]() and serve as foundational building blocks used by the core DDPG components. For information about the main DDPG algorithm implementation, see [DDPG Agent](#3.1). For details about training orchestration, see [Training Process](#5.1).

## CUDA and GPU Management

The codebase automatically detects and configures GPU usage through global variables that determine tensor types and device placement throughout the system.

| Variable | Purpose | Value |
|----------|---------|-------|
| `USE_CUDA` | GPU availability flag | `torch.cuda.is_available()` |
| `FLOAT` | Default tensor type | `torch.cuda.FloatTensor` or `torch.FloatTensor` |

These variables are used system-wide to ensure consistent device placement for all tensors and computations. The `FLOAT` variable particularly serves as the default dtype parameter in tensor conversion functions.

Sources: [util.py:6-7]()

## Tensor Conversion Utilities

The system provides bidirectional conversion functions between NumPy arrays and PyTorch tensors, with automatic GPU handling.

### NumPy to Tensor Conversion

The `to_tensor` function converts NumPy arrays to PyTorch Variables with configurable properties:

```python
to_tensor(ndarray, volatile=False, requires_grad=False, dtype=FLOAT)
```

**Parameters:**
- `ndarray`: Input NumPy array
- `volatile`: Deprecated PyTorch flag for inference mode  
- `requires_grad`: Enable gradient computation
- `dtype`: Target tensor type (defaults to `FLOAT`)

### Tensor to NumPy Conversion

The `to_numpy` function extracts NumPy arrays from PyTorch tensors with automatic CPU transfer:

```python
to_numpy(var)
```

The function handles GPU tensors by automatically transferring them to CPU before conversion.

Sources: [util.py:18-24]()

## Network Parameter Update Functions

Critical functions for implementing the DDPG target network update mechanism, which maintains slowly-changing target networks for stable learning.

### Soft Update Mechanism

The `soft_update` function implements polyak averaging for gradual target network updates:

```python
soft_update(target, source, tau)
```

**Implementation:**
```
target_param = target_param * (1.0 - tau) + source_param * tau
```

Where `tau` is the soft update coefficient, typically set to small values (e.g., 0.001) for gradual updates.

### Hard Update Mechanism

The `hard_update` function performs complete parameter copying:

```python
hard_update(target, source)
```

This directly copies all parameters from source to target network, typically used for initialization.

Sources: [util.py:26-34]()

## Target Network Update Integration

```mermaid
graph TD
    subgraph "DDPG Agent Network Updates"
        ACTOR["actor (source network)"]
        CRITIC["critic (source network)"]
        ACTOR_TARGET["actor_target"]
        CRITIC_TARGET["critic_target"]
    end
    
    subgraph "util.py Functions"
        SOFT_UPDATE["soft_update(target, source, tau)"]
        HARD_UPDATE["hard_update(target, source)"]
    end
    
    subgraph "Update Timing"
        INIT["Initialization"]
        TRAINING["Every Training Step"]
    end
    
    INIT --> HARD_UPDATE
    TRAINING --> SOFT_UPDATE
    
    HARD_UPDATE --> ACTOR_TARGET
    HARD_UPDATE --> CRITIC_TARGET
    
    SOFT_UPDATE --> ACTOR_TARGET  
    SOFT_UPDATE --> CRITIC_TARGET
    
    ACTOR --> SOFT_UPDATE
    CRITIC --> SOFT_UPDATE
    ACTOR --> HARD_UPDATE
    CRITIC --> HARD_UPDATE
```

Sources: [util.py:26-34]()

## Console Output Utilities

The system provides colored print functions for enhanced debugging and logging output during training and evaluation.

### Available Color Functions

| Function | Color | Use Case |
|----------|-------|----------|
| `prRed` | Red | Errors, critical issues |
| `prGreen` | Green | Success messages |
| `prYellow` | Yellow | Warnings |
| `prLightPurple` | Light Purple | Information |
| `prPurple` | Purple | Debug output |
| `prCyan` | Cyan | Highlights |
| `prLightGray` | Light Gray | Secondary info |
| `prBlack` | Black | Low priority |

Each function takes a string parameter and outputs it with ANSI color codes for terminal display.

Sources: [util.py:9-16]()

## Experiment Organization

The `get_output_folder` function provides automatic experiment directory management with run numbering for organized output storage.

### Directory Structure Logic

```mermaid
graph TD
    subgraph "Experiment Organization"
        PARENT["parent_dir/"]
        ENV1["Pendulum-v0-run0/"]
        ENV2["Pendulum-v0-run1/"]
        ENV3["MountainCarContinuous-v0-run0/"]
        
        PARENT --> ENV1
        PARENT --> ENV2  
        PARENT --> ENV3
    end
    
    subgraph "get_output_folder Function Flow"
        START["get_output_folder(parent_dir, env_name)"]
        CREATE_PARENT["os.makedirs(parent_dir, exist_ok=True)"]
        SCAN["Scan existing folders"]
        FIND_MAX["Find highest run number"]
        INCREMENT["experiment_id += 1"]
        BUILD_PATH["parent_dir/env_name-run{id}"]
        CREATE_DIR["Create output directory"]
        
        START --> CREATE_PARENT
        CREATE_PARENT --> SCAN
        SCAN --> FIND_MAX
        FIND_MAX --> INCREMENT
        INCREMENT --> BUILD_PATH
        BUILD_PATH --> CREATE_DIR
    end
```

**Function Signature:**
```python
get_output_folder(parent_dir, env_name)
```

**Algorithm:**
1. Creates parent directory if it doesn't exist
2. Scans existing subdirectories for run numbers
3. Identifies the highest existing run number
4. Creates new directory with incremented run number
5. Returns the full path to the new experiment directory

**Naming Convention:**
- Format: `{env_name}-run{experiment_id}`
- Example: `Pendulum-v0-run3`

Sources: [util.py:36-71]()

## Integration with Core Components

The utilities integrate extensively with the core DDPG system components, providing essential infrastructure services.

```mermaid
graph TB
    subgraph "util.py Functions"
        CUDA_MGMT["USE_CUDA, FLOAT<br/>GPU Management"]
        TENSOR_CONV["to_tensor, to_numpy<br/>Tensor Conversion"] 
        NET_UPDATE["soft_update, hard_update<br/>Network Updates"]
        OUTPUT_MGMT["get_output_folder<br/>Directory Management"]
        COLORS["prRed, prGreen, etc.<br/>Console Output"]
    end
    
    subgraph "Core DDPG Components"
        DDPG_AGENT["DDPG class<br/>(ddpg.py)"]
        NETWORKS["Actor, Critic<br/>(model.py)"]
        MEMORY["SequentialMemory<br/>(memory.py)"]
        EVALUATOR["Evaluator<br/>(evaluator.py)"]
        MAIN["main.py<br/>Orchestrator"]
    end
    
    CUDA_MGMT --> DDPG_AGENT
    CUDA_MGMT --> NETWORKS
    CUDA_MGMT --> MEMORY
    
    TENSOR_CONV --> DDPG_AGENT
    TENSOR_CONV --> MEMORY
    
    NET_UPDATE --> DDPG_AGENT
    
    OUTPUT_MGMT --> MAIN
    OUTPUT_MGMT --> EVALUATOR
    
    COLORS --> MAIN
    COLORS --> EVALUATOR
```

**Key Integration Points:**

1. **DDPG Agent**: Uses tensor conversion, network updates, and GPU management
2. **Neural Networks**: Leverage GPU management for device placement
3. **Memory System**: Utilizes tensor conversion for experience storage
4. **Training Loop**: Employs network updates and directory management
5. **Evaluation**: Uses output management and colored logging

Sources: [util.py:1-74]()

---

