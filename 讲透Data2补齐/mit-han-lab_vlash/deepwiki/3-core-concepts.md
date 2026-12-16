<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/vlash · page 3 Core Concepts · fetched 2026-11-22 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document explains the fundamental innovations and concepts that enable VLASH to achieve real-time Vision-Language-Action (VLA) deployment with >30Hz inference frequency. The page provides an overview of four core concepts: asynchronous inference, future-state awareness, temporal delay augmentation, and action quantization. For detailed implementation guides, see the child pages: [Asynchronous Inference](#3.1), [Future-State Awareness](#3.2), [Temporal Delay Augmentation](#3.3), and [Action Quantization](#3.4). For practical application of these concepts during training, see [Training Policies](#4), and for deployment, see [Running Inference](#5).

## Overview

VLASH introduces four interconnected innovations that work together to enable efficient real-time VLA deployment:

| Concept | Purpose | Implementation Stage | Key Benefit |
|---------|---------|---------------------|-------------|
| **Asynchronous Inference** | Overlap GPU inference with robot execution | Inference (runtime) | >30Hz control frequency |
| **Future-State Awareness** | Condition predictions on future states, not current | Inference (runtime) | Stable async execution without overhead |
| **Temporal Delay Augmentation** | Train policies to handle stale observations | Training (offline) | Robustness to execution-inference lag |
| **Action Quantization** | Decimate action execution for faster movement | Inference (runtime) | 2x+ robot execution speedup |

These concepts address the fundamental challenge of VLA deployment: **GPU inference latency**. Vision-Language-Action models require 20-100ms for a single forward pass, which is too slow for real-time robot control at 30+ Hz. VLASH solves this by overlapping computation with execution and training policies that explicitly account for temporal misalignment.

**Sources**: [README.md:18-28]()

## System Architecture: Training vs Inference

The following diagram shows how VLASH's core concepts map to the training and inference pipelines:

```mermaid
graph TB
    subgraph "Training Pipeline (Offline)"
        Dataset["LeRobot Dataset<br/>(v2.1 or v3.0)"]
        VLASHDataset["VLASHDataset<br/>vlash/datasets/compat.py"]
        TempDelay["Temporal Delay<br/>Augmentation<br/>max_delay_steps: 0-8"]
        PolicyTrain["Policy Model<br/>with LoRA Adapters"]
        TrainLoop["Training Loop<br/>vlash/train.py::train()"]
        
        Dataset --> VLASHDataset
        VLASHDataset --> TempDelay
        TempDelay --> TrainLoop
        PolicyTrain --> TrainLoop
    end
    
    subgraph "Inference Pipeline (Runtime)"
        ObsCapture["Observation Capture<br/>Camera + State"]
        AsyncManager["VLASHAsyncManager<br/>vlash/run.py"]
        FutureState["Future-State<br/>Conditioning<br/>set_state()"]
        ChunkExec["Action Chunk<br/>Execution"]
        ActionQuant["Action Quantization<br/>decimate_interpolate()"]
        RobotControl["Robot Control<br/>LeRobot Interface"]
        
        ObsCapture --> AsyncManager
        AsyncManager --> FutureState
        FutureState --> ChunkExec
        ChunkExec --> ActionQuant
        ActionQuant --> RobotControl
        RobotControl -.->|"Next observation"| ObsCapture
    end
    
    TrainLoop -.->|"Trained Model"| AsyncManager
    
    note1["Training: Prepares policy<br/>for async execution"]
    note2["Inference: Executes<br/>asynchronously"]
    
    note1 -.-> TempDelay
    note2 -.-> AsyncManager
```

**Analysis**: The training pipeline uses `VLASHDataset` to apply temporal delay augmentation, teaching the policy to predict actions from observations that are randomly offset by 0-8 steps into the past. This creates a policy robust to the temporal misalignment inherent in asynchronous execution. At inference time, `VLASHAsyncManager` orchestrates chunk-based execution, using future-state conditioning to ensure predictions remain accurate despite stale observations. Action quantization further accelerates robot movement by decimating the action sequence while maintaining trajectory smoothness.

**Sources**: [README.md:20-28](), [vlash/train.py:1-500](), [vlash/run.py:1-500]()

## Concept Mapping: Natural Language to Code Entities

### Asynchronous Inference: Code Architecture

```mermaid
graph LR
    subgraph "VLASHAsyncManager Class"
        Constructor["__init__()<br/>n_action_steps: 32<br/>inference_overlap_steps: 4"]
        SetState["set_state(state)<br/>Future-state conditioning"]
        UpdateChunk["update_chunk(actions)<br/>GPU→CPU transfer"]
        GetAction["get_action(step)<br/>Returns action[i]"]
        NeedsInference["_needs_inference(step)<br/>step >= n_action_steps - overlap"]
    end
    
    subgraph "Execution Flow"
        BootstrapInf["Bootstrap Inference"]
        MainLoop["Main Control Loop<br/>30+ Hz"]
        CheckTrigger["Check Inference Trigger"]
        AsyncInference["Asynchronous GPU<br/>Inference (concurrent)"]
        ChunkSwitch["Chunk Switch"]
    end
    
    Constructor --> BootstrapInf
    BootstrapInf --> MainLoop
    MainLoop --> GetAction
    MainLoop --> CheckTrigger
    CheckTrigger --> NeedsInference
    NeedsInference -->|"True"| SetState
    SetState --> AsyncInference
    AsyncInference --> UpdateChunk
    UpdateChunk --> ChunkSwitch
    ChunkSwitch --> MainLoop
```

**Key Code Entities**:
- `VLASHAsyncManager`: Core class managing chunk-based async execution [vlash/run.py:50-200]()
- `inference_overlap_steps`: Configuration parameter determining when to trigger next inference [examples/inference/async.yaml:10-15]()
- `n_action_steps`: Chunk size parameter, typically 32 actions [examples/inference/async.yaml:10-15]()
- `set_state()`: Method to set future state for next inference [vlash/run.py:100-120]()
- `_needs_inference()`: Internal logic to determine inference trigger timing [vlash/run.py:150-170]()

**Sources**: [vlash/run.py:1-500](), [examples/inference/async.yaml:1-50]()

### Temporal Delay Augmentation: Training Data Flow

```mermaid
graph TB
    subgraph "Dataset Loading"
        LeRobotFactory["LeRobotDataset.create()<br/>lerobot library"]
        CompatLayer["patch_lerobot_dataset_v21()<br/>vlash/datasets/compat.py"]
        BaseDataset["Base LeRobot Dataset"]
    end
    
    subgraph "VLASH Dataset Wrapper"
        VLASHInit["VLASHDataset.__init__()<br/>max_delay_steps parameter"]
        GetItem["__getitem__(idx)<br/>Sample with temporal offset"]
        RandomDelay["random.randint(0, max_delay_steps)<br/>Temporal offset"]
        OffsetObs["observation = data[t - delay]<br/>actions = data[t:t+horizon]"]
    end
    
    subgraph "Training Batch"
        Batch["Batch of (obs, actions)<br/>with temporal misalignment"]
        LossCompute["Policy Loss<br/>Predict future from past"]
    end
    
    LeRobotFactory --> CompatLayer
    CompatLayer --> BaseDataset
    BaseDataset --> VLASHInit
    VLASHInit --> GetItem
    GetItem --> RandomDelay
    RandomDelay --> OffsetObs
    OffsetObs --> Batch
    Batch --> LossCompute
```

**Key Code Entities**:
- `VLASHDataset`: Custom dataset class applying temporal delays [vlash/datasets/compat.py:50-150]()
- `max_delay_steps`: Training configuration parameter (0 for sync, 8 for async) [examples/train/pi05/async.yaml:20-25]()
- `patch_lerobot_dataset_v21()`: Compatibility function for LeRobot v2.1 datasets [vlash/datasets/compat.py:1-50]()
- Random offset logic: `random.randint(0, self.max_delay_steps)` [vlash/datasets/compat.py:80-100]()

**Sources**: [vlash/datasets/compat.py:1-200](), [examples/train/pi05/async.yaml:1-100]()

## Asynchronous Inference (Brief Overview)

Asynchronous inference enables VLASH to overlap GPU policy inference with robot execution, achieving >30Hz control frequency. The system maintains two action chunks simultaneously:

1. **Executing Chunk** (CPU): Robot executes actions from current chunk at 30+ Hz
2. **Inferring Chunk** (GPU): Next chunk is computed asynchronously on GPU

The key parameter is `inference_overlap_steps`, which determines when to trigger the next inference:

```
Trigger inference at step: n_action_steps - inference_overlap_steps
```

For `n_action_steps=32` and `inference_overlap_steps=4`, inference for chunk N+1 begins at step 28 of chunk N, giving the GPU 4 steps (≈130ms at 30Hz) to complete before chunk N ends. This ensures seamless chunk transitions without execution gaps.

**Configuration Example**:
```yaml
# Async mode: 4-step overlap
inference_overlap_steps: 4

# Sync mode: no overlap
inference_overlap_steps: 0
```

For detailed implementation and timing analysis, see [Asynchronous Inference](#3.1).

**Sources**: [README.md:24](), [examples/inference/async.yaml:10-15](), [vlash/run.py:50-200]()

## Future-State Awareness (Brief Overview)

Future-state awareness solves a critical challenge in asynchronous inference: **temporal misalignment**. When inference for chunk N+1 begins at step 28 of chunk N, the observation is from step 28, but the robot will be at step 32 when chunk N+1 starts executing. This 4-step lag would cause prediction errors.

VLASH's solution: condition the next inference on the **predicted future state** at the end of the current chunk, not the actual current state:

```python
# At step 28 of chunk N
manager.set_state(current_chunk[31])  # Future state at step 32
next_chunk = policy.predict(observation_28, state_32)
```

This temporal lookahead compensates for the execution-inference delay, maintaining prediction accuracy. The approach requires that policies be trained with temporal delay augmentation to handle observations and states from different time steps.

For detailed implementation in `VLASHAsyncManager`, see [Future-State Awareness](#3.2).

**Sources**: [vlash/run.py:100-150](), [README.md:25]()

## Temporal Delay Augmentation (Brief Overview)

Temporal delay augmentation is the training-time strategy that enables policies to handle future-state awareness at inference time. During training, `VLASHDataset` introduces random temporal offsets between observations and target actions:

| Training Mode | `max_delay_steps` | Temporal Offset Range | Use Case |
|---------------|-------------------|----------------------|----------|
| Synchronous | 0 | No offset | Baseline comparison |
| Asynchronous | 8 | Random [0, 8] steps | Real-time deployment |

For each training sample at time `t`, the dataset:
1. Samples a random delay: `delay = random.randint(0, max_delay_steps)`
2. Fetches observation from: `observation = data[t - delay]`
3. Fetches target actions from: `actions = data[t : t + action_horizon]`

This creates training samples where observations are 0-8 steps stale relative to target actions, teaching the policy to predict future actions from past observations. At inference time with `inference_overlap_steps=4`, the policy naturally handles the 4-step temporal misalignment.

**Configuration Example**:
```yaml
# Asynchronous training
max_delay_steps: 8

# Synchronous training (baseline)
max_delay_steps: 0
```

For detailed implementation and training impact, see [Temporal Delay Augmentation](#3.3).

**Sources**: [vlash/datasets/compat.py:50-150](), [examples/train/pi05/async.yaml:20-30]()

## Action Quantization (Brief Overview)

Action quantization enables faster robot execution by decimating action sequences while maintaining trajectory smoothness. VLASH uses `decimate_interpolate()` to reduce action resolution:

```python
def decimate_interpolate(actions, ratio):
    """Decimate actions by ratio, then interpolate back to original length."""
    decimated = actions[::ratio]  # Keep every ratio-th action
    interpolated = np.interp(...)  # Interpolate to fill gaps
    return interpolated
```

This allows 2x or higher speedup in robot execution:

| Quantization Ratio | Original Actions | Decimated Actions | Speedup |
|-------------------|------------------|-------------------|---------|
| 1 (no quantization) | 32 | 32 | 1x |
| 2 | 32 | 16 | 2x |
| 4 | 32 | 8 | 4x |

Action quantization is applied at inference time via the `--action_quant_ratio` CLI argument:

```bash
vlash run config.yaml --action_quant_ratio=2
```

The decimation-interpolation strategy maintains trajectory smoothness while reducing the number of discrete control commands sent to the robot, effectively increasing execution speed without retraining.

For detailed implementation and performance analysis, see [Action Quantization](#3.4).

**Sources**: [README.md:26](), [vlash/run.py:200-300]()

## Integration of Core Concepts

The following table summarizes how the four core concepts interact during training and inference:

| Concept | Training Role | Inference Role | Interdependencies |
|---------|--------------|----------------|-------------------|
| **Temporal Delay Augmentation** | Introduces random 0-8 step delays in training data | N/A | Enables Future-State Awareness |
| **Future-State Awareness** | N/A | Conditions next chunk on predicted future state | Requires Temporal Delay training |
| **Asynchronous Inference** | N/A | Overlaps GPU inference with execution | Uses Future-State Awareness |
| **Action Quantization** | N/A | Decimates action sequences for faster execution | Independent of other concepts |

**Workflow Integration**:

```mermaid
sequenceDiagram
    participant Train as "Training Phase"
    participant Policy as "Trained Policy"
    participant Inference as "Inference Phase"
    participant Robot as "Robot Execution"
    
    Train->>Train: "Apply Temporal Delay<br/>Augmentation<br/>(max_delay_steps: 8)"
    Train->>Policy: "Policy learns to predict<br/>future from past"
    
    Inference->>Inference: "Start Async Inference<br/>(overlap_steps: 4)"
    Inference->>Policy: "Request chunk at step 28"
    Inference->>Policy: "set_state(chunk[31])<br/>Future-State Awareness"
    Policy->>Inference: "Return next chunk"
    
    Inference->>Inference: "Apply Action Quantization<br/>(ratio: 2)"
    Inference->>Robot: "Execute actions at 2x speed"
    
    Robot->>Inference: "Continue execution<br/>No gaps or delays"
```

**Sources**: [README.md:18-28](), [vlash/train.py:1-500](), [vlash/run.py:1-500]()

## Mathematical Formulation

The core concepts can be expressed mathematically to clarify their relationships:

**Temporal Delay Augmentation (Training)**:
```
Given trajectory: {(o_t, a_t)}_{t=0}^{T}
Training sample: (o_{t-Δ}, [a_t, a_{t+1}, ..., a_{t+H-1}])
where Δ ~ Uniform(0, max_delay_steps)
```

**Future-State Awareness (Inference)**:
```
At step i in chunk N:
  if i >= (n_action_steps - inference_overlap_steps):
    s_future = chunk_N[n_action_steps - 1]  # Predicted final state
    chunk_{N+1} = π(o_i, s_future)           # Conditioned on future
```

**Asynchronous Execution**:
```
Timeline for chunk N:
  [0 ────────────────── 28 ─── 31]
   ^                     ^      ^
   Execute starts        Infer  Execute ends
                        N+1     
```

**Action Quantization**:
```
Original actions: [a_0, a_1, ..., a_{31}]
Decimated: [a_0, a_r, a_{2r}, ..., a_{31}]  (r = quantization ratio)
Interpolated: Linearly interpolate to original length
```

**Sources**: [README.md:18-28](), [vlash/datasets/compat.py:50-150](), [vlash/run.py:50-200]()

## Configuration Parameters Reference

The following table maps core concepts to their corresponding configuration parameters:

| Concept | Parameter | Location | Values | Description |
|---------|-----------|----------|--------|-------------|
| Temporal Delay | `max_delay_steps` | Training config | 0 (sync), 8 (async) | Maximum temporal offset for augmentation |
| Asynchronous Inference | `inference_overlap_steps` | Inference config | 0 (sync), 4 (async) | Steps of overlap between inference and execution |
| Action Chunks | `n_action_steps` | Inference config | 32 | Number of actions per chunk |
| Action Quantization | `action_quant_ratio` | CLI argument | 1, 2, 4, ... | Decimation ratio for action sequences |

**Configuration Examples**:

Training for asynchronous deployment:
```yaml
# examples/train/pi05/async.yaml
max_delay_steps: 8
```

Running asynchronous inference:
```yaml
# examples/inference/async.yaml
inference_overlap_steps: 4
n_action_steps: 32
```

Running with action quantization:
```bash
vlash run examples/inference/async.yaml --action_quant_ratio=2
```

For complete configuration references, see [Training Configuration Reference](#4.5) and [Inference Configuration Reference](#5.5).

**Sources**: [examples/train/pi05/async.yaml:1-100](), [examples/inference/async.yaml:1-50](), [README.md:53-66]()

---

