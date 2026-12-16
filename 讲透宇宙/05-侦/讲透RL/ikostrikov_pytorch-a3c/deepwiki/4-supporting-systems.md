<!-- source: DeepWiki mcp.deepwiki.com · repo ikostrikov/pytorch-a3c · page 4 Supporting Systems · fetched 2026-12-07 -->

# Supporting Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envs.py](envs.py)
- [my_optim.py](my_optim.py)

</details>



This document covers the auxiliary components that enable the core A3C functionality in the pytorch-a3c implementation. These supporting systems handle environment preprocessing, shared memory optimization, and other infrastructure concerns that are essential for the distributed training process.

The supporting systems are designed to work seamlessly with the core training and evaluation components. For information about the main training logic, see [Core Components](#3). For details about the multiprocess architecture that these systems support, see [System Architecture](#2).

## Overview

The pytorch-a3c implementation relies on two critical supporting systems that handle specialized concerns outside the main reinforcement learning algorithm:

| System | Purpose | Key Components |
|--------|---------|----------------|
| Environment Processing | Standardizes Atari game inputs for neural network consumption | `create_atari_env`, `AtariRescale42x42`, `NormalizedEnv` |
| SharedAdam Optimizer | Enables distributed parameter updates across multiple processes | `SharedAdam` class with shared memory state |

These systems work together to create a robust foundation for asynchronous training, handling the complex details of frame preprocessing and distributed optimization that allow the A3C algorithm to focus on learning optimal policies.

## Environment Processing Pipeline

The environment processing system transforms raw Atari game frames into standardized observations suitable for neural network training. This preprocessing is critical for consistent performance across different Atari games.

### Processing Architecture

```mermaid
graph TB
    subgraph "Environment Creation"
        gym_make["gym.make(env_id)"]
        create_atari_env["create_atari_env()"]
    end
    
    subgraph "Processing Pipeline"
        raw_frame["Raw Atari Frame<br/>210x160x3 RGB"]
        rescale_wrapper["AtariRescale42x42"]
        process_frame["_process_frame42()"]
        normalized_wrapper["NormalizedEnv"]
        final_obs["Final Observation<br/>1x42x42 Normalized"]
    end
    
    subgraph "Frame Processing Steps"
        crop["Crop to 160x160"]
        resize1["Resize to 80x80"]
        resize2["Resize to 42x42"]
        grayscale["Convert to Grayscale"]
        normalize_pixels["Normalize to [0,1]"]
        move_axis["Move axis for PyTorch"]
    end
    
    subgraph "Observation Normalization"
        running_mean["Running Mean (α=0.9999)"]
        running_std["Running Std (α=0.9999)"]
        bias_correction["Bias Correction"]
        standardize["Standardize Output"]
    end
    
    gym_make --> create_atari_env
    create_atari_env --> rescale_wrapper
    create_atari_env --> normalized_wrapper
    
    raw_frame --> rescale_wrapper
    rescale_wrapper --> process_frame
    process_frame --> crop
    crop --> resize1
    resize1 --> resize2
    resize2 --> grayscale
    grayscale --> normalize_pixels
    normalize_pixels --> move_axis
    move_axis --> normalized_wrapper
    
    normalized_wrapper --> running_mean
    normalized_wrapper --> running_std
    running_mean --> bias_correction
    running_std --> bias_correction
    bias_correction --> standardize
    standardize --> final_obs
```

The environment processing pipeline implements a two-stage transformation that prepares Atari frames for neural network consumption. The `create_atari_env` function [envs.py:8-12]() orchestrates this pipeline by applying both rescaling and normalization wrappers to the base Gym environment.

Sources: [envs.py:8-12](), [envs.py:29-36](), [envs.py:38-56]()

### Frame Rescaling Implementation

The `AtariRescale42x42` wrapper implements a sophisticated frame preprocessing strategy that preserves important visual information while reducing computational requirements:

```mermaid
graph LR
    subgraph "Frame Transformation"
        input["210x160x3<br/>RGB Frame"]
        crop["160x160<br/>Cropped"]
        mipmap1["80x80<br/>First Resize"]
        mipmap2["42x42<br/>Final Resize"]
        grayscale["42x42x1<br/>Grayscale"]
        normalized["42x42x1<br/>Float32 [0,1]"]
        pytorch_format["1x42x42<br/>PyTorch Format"]
    end
    
    input --> crop
    crop --> mipmap1
    mipmap1 --> mipmap2
    mipmap2 --> grayscale
    grayscale --> normalized
    normalized --> pytorch_format
```

The `_process_frame42` function [envs.py:15-26]() implements a mipmapping approach where frames are resized in stages (210x160 → 80x80 → 42x42) rather than directly to 42x42. This preserves pixel information that would otherwise be lost in direct resizing.

Key processing steps:
- **Cropping**: Removes score area by cropping to `frame[34:34 + 160, :160]` [envs.py:16]()
- **Mipmapping**: Two-stage resize prevents pixel loss [envs.py:20-21]()
- **Grayscale conversion**: `frame.mean(2, keepdims=True)` averages RGB channels [envs.py:22]()
- **Normalization**: Converts to float32 and scales by `1.0/255.0` [envs.py:23-24]()
- **Axis transformation**: `np.moveaxis(frame, -1, 0)` for PyTorch channel-first format [envs.py:25]()

Sources: [envs.py:15-26](), [envs.py:29-35]()

### Observation Normalization

The `NormalizedEnv` wrapper implements running normalization that adapts to the distribution of observations over time:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `alpha` | 0.9999 | Exponential moving average decay factor |
| `state_mean` | Running mean | Tracks observation center |
| `state_std` | Running std | Tracks observation spread |
| `num_steps` | Step counter | Enables bias correction |

The normalization process [envs.py:46-56]() uses exponential moving averages with bias correction:

```python
# Exponential moving average update
self.state_mean = self.state_mean * self.alpha + observation.mean() * (1 - self.alpha)
self.state_std = self.state_std * self.alpha + observation.std() * (1 - self.alpha)

# Bias correction for initial steps
unbiased_mean = self.state_mean / (1 - pow(self.alpha, self.num_steps))
unbiased_std = self.state_std / (1 - pow(self.alpha, self.num_steps))

# Final normalization
return (observation - unbiased_mean) / (unbiased_std + 1e-8)
```

Sources: [envs.py:38-56]()

## SharedAdam Optimizer

The `SharedAdam` optimizer enables distributed parameter updates across multiple training processes by maintaining optimizer state in shared memory. This is essential for the asynchronous nature of A3C training.

### Shared Memory Architecture

```mermaid
graph TB
    subgraph "Process 1"
        model1["Local ActorCritic"]
        gradients1["Computed Gradients"]
        shared_adam1["SharedAdam Instance"]
    end
    
    subgraph "Process 2"
        model2["Local ActorCritic"]
        gradients2["Computed Gradients"]
        shared_adam2["SharedAdam Instance"]
    end
    
    subgraph "Process N"
        modelN["Local ActorCritic"]
        gradientsN["Computed Gradients"]
        shared_adamN["SharedAdam Instance"]
    end
    
    subgraph "Shared Memory Space"
        shared_params["Shared Model Parameters"]
        shared_state["Shared Optimizer State"]
        
        subgraph "State Components"
            step_counters["state['step']<br/>Step Counters"]
            exp_avg["state['exp_avg']<br/>First Moment"]
            exp_avg_sq["state['exp_avg_sq']<br/>Second Moment"]
        end
    end
    
    shared_adam1 -.->|"share_memory()"| shared_state
    shared_adam2 -.->|"share_memory()"| shared_state
    shared_adamN -.->|"share_memory()"| shared_state
    
    shared_state --> step_counters
    shared_state --> exp_avg
    shared_state --> exp_avg_sq
    
    gradients1 --> shared_adam1
    gradients2 --> shared_adam2
    gradientsN --> shared_adamN
    
    shared_adam1 -.->|"step()"| shared_params
    shared_adam2 -.->|"step()"| shared_params
    shared_adamN -.->|"step()"| shared_params
```

The `SharedAdam` class [my_optim.py:7-72]() extends PyTorch's standard Adam optimizer to work with shared memory tensors. Each process maintains its own optimizer instance, but all instances share the same underlying state tensors.

Sources: [my_optim.py:7-33]()

### Shared Memory Initialization

The optimizer initialization process [my_optim.py:11-25]() creates shared memory tensors for all optimizer state components:

```mermaid
graph LR
    subgraph "Initialization Process"
        constructor["SharedAdam.__init__()"]
        param_groups["Parameter Groups"]
        state_creation["State Creation"]
        memory_sharing["share_memory()"]
    end
    
    subgraph "State Tensors"
        step_tensor["state['step']<br/>torch.zeros(1)"]
        exp_avg_tensor["state['exp_avg']<br/>zeros_like(param)"]
        exp_avg_sq_tensor["state['exp_avg_sq']<br/>zeros_like(param)"]
    end
    
    constructor --> param_groups
    param_groups --> state_creation
    state_creation --> step_tensor
    state_creation --> exp_avg_tensor
    state_creation --> exp_avg_sq_tensor
    state_creation --> memory_sharing
    
    memory_sharing -.->|"share_memory_()"| step_tensor
    memory_sharing -.->|"share_memory_()"| exp_avg_tensor
    memory_sharing -.->|"share_memory_()"| exp_avg_sq_tensor
```

The `share_memory` method [my_optim.py:26-32]() is called after initialization to move all state tensors to shared memory:

| State Component | Purpose | Shared Memory Call |
|-----------------|---------|-------------------|
| `state['step']` | Step counter for bias correction | `state['step'].share_memory_()` |
| `state['exp_avg']` | First moment estimate (momentum) | `state['exp_avg'].share_memory_()` |
| `state['exp_avg_sq']` | Second moment estimate (RMSprop) | `state['exp_avg_sq'].share_memory_()` |

Sources: [my_optim.py:19-32]()

### Distributed Optimization Step

The `step` method [my_optim.py:34-72]() implements the Adam optimization algorithm while working with shared memory state:

```mermaid
graph TB
    subgraph "Optimization Step Process"
        start["step() called"]
        grad_check["Check gradients exist"]
        state_access["Access shared state"]
        adam_update["Adam algorithm update"]
        param_update["Update shared parameters"]
    end
    
    subgraph "Adam Algorithm Implementation"
        moment_decay["Exponential moment decay"]
        bias_correction["Bias correction"]
        step_size_calc["Step size calculation"]
        parameter_update["Parameter update"]
    end
    
    subgraph "Shared State Updates"
        step_increment["state['step'] += 1"]
        exp_avg_update["exp_avg momentum update"]
        exp_avg_sq_update["exp_avg_sq RMSprop update"]
        param_final_update["p.data.addcdiv_(-step_size, exp_avg, denom)"]
    end
    
    start --> grad_check
    grad_check --> state_access
    state_access --> adam_update
    
    adam_update --> moment_decay
    moment_decay --> bias_correction
    bias_correction --> step_size_calc
    step_size_calc --> parameter_update
    
    parameter_update --> step_increment
    step_increment --> exp_avg_update
    exp_avg_update --> exp_avg_sq_update
    exp_avg_sq_update --> param_final_update
    param_final_update --> param_update
```

The implementation maintains the standard Adam algorithm while ensuring all state updates occur in shared memory. Key components include:

- **Gradient checking**: Skips parameters without gradients [my_optim.py:46-47]()
- **Moment updates**: Updates exponential moving averages [my_optim.py:60-61]()
- **Bias correction**: Corrects for initialization bias [my_optim.py:65-68]()
- **Parameter updates**: Applies computed step to shared parameters [my_optim.py:70]()

Sources: [my_optim.py:34-72]()

## Integration with Core Systems

The supporting systems integrate seamlessly with the core A3C components through well-defined interfaces:

| Integration Point | Supporting System | Core System | Interface |
|-------------------|-------------------|-------------|-----------|
| Environment Creation | `create_atari_env` | Training/Evaluation | Returns wrapped Gym environment |
| Observation Processing | `AtariRescale42x42`, `NormalizedEnv` | ActorCritic model | Standardized 1x42x42 tensors |
| Parameter Updates | `SharedAdam` | Training processes | Standard PyTorch optimizer interface |
| Memory Sharing | `share_memory()` | Process orchestration | Called during multiprocess setup |

The design ensures that core systems can focus on the A3C algorithm while supporting systems handle the specialized concerns of environment preprocessing and distributed optimization.

Sources: [envs.py:8-12](), [my_optim.py:26-32]()

---

