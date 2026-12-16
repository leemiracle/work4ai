<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/vlash · page 1 Overview · fetched 2026-11-22 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a high-level overview of VLASH (Vision-Language-Action System with High-performance asynchronous inference), a framework for fine-tuning and deploying Vision-Language-Action (VLA) policies on real robot hardware with real-time performance. This page covers the system's purpose, architecture, core components, and integration points. For detailed information about specific capabilities, see [Key Features](#1.1) and [Architecture Overview](#1.2). For hands-on guides, see [Getting Started](#2).

## What is VLASH?

VLASH is a framework that enables efficient fine-tuning and deployment of VLA policies for robotic manipulation tasks. The system achieves **>30Hz inference frequency** for large VLA models (e.g., π₀.₅) on consumer GPUs through asynchronous inference with future-state awareness.

The framework provides two primary modes of operation:

| Mode | Command | Purpose | Key Features |
|------|---------|---------|--------------|
| Training | `vlash train` | Fine-tune VLA policies on task-specific datasets | LoRA fine-tuning, temporal delay augmentation, <12GB GPU memory |
| Inference | `vlash run` | Deploy policies on real robot hardware | Asynchronous inference, future-state awareness, action quantization |

VLASH integrates seamlessly with the LeRobot ecosystem for datasets, pretrained models, and robot interfaces, while adding specialized capabilities for real-time asynchronous policy execution.

**Sources:** [README.md:1-81]()

## Core Components

### Entry Points

VLASH exposes two command-line entry points defined in `pyproject.toml`:

```
[project.scripts]
vlash = "vlash.cli:main"
```

The CLI dispatches to two main execution modes:

1. **Training Mode** ([vlash/train.py]()): Implements parameter-efficient fine-tuning using LoRA adapters and temporal delay augmentation
2. **Inference Mode** ([vlash/run.py]()): Implements asynchronous policy execution with future-state conditioning

```mermaid
graph TB
    CLI["vlash CLI<br/>(vlash.cli.main)"]
    
    Train["vlash train<br/>(vlash.train)"]
    Run["vlash run<br/>(vlash.run)"]
    
    TrainConfig["Training Config<br/>examples/train/pi05/async_lora.yaml"]
    InferConfig["Inference Config<br/>examples/inference/async.yaml"]
    
    Dataset["VLASHDataset<br/>(vlash.datasets.compat)"]
    Manager["VLASHAsyncManager<br/>(vlash.run)"]
    
    LeRobotDS["LeRobotDataset<br/>(lerobot.common.datasets)"]
    LeRobotPolicy["LeRobot Policy<br/>(lerobot.common.policies)"]
    LeRobotRobot["LeRobot Robot<br/>(lerobot.common.robot_devices)"]
    
    PEFT["PEFT LoraConfig<br/>(peft)"]
    
    CLI -->|"train subcommand"| Train
    CLI -->|"run subcommand"| Run
    
    TrainConfig --> Train
    InferConfig --> Run
    
    Train --> Dataset
    Train --> PEFT
    Dataset --> LeRobotDS
    
    Run --> Manager
    Manager --> LeRobotPolicy
    Manager --> LeRobotRobot
    
    Train -.->|"saves checkpoint"| Model["Trained Model"]
    Model -.->|"loads for inference"| Run
```

**Diagram: VLASH Command-Line Architecture with Code Entities**

**Sources:** [README.md:42-66](), [vlash/train.py:1-500](), [vlash/run.py:1-600]()

### Training Pipeline

The training pipeline ([vlash/train.py]()) performs the following operations:

1. **Dataset Loading**: Instantiates `VLASHDataset` with temporal delay augmentation via `max_delay_steps` parameter
2. **Model Initialization**: Loads pretrained policy from LeRobot (e.g., `lerobot/pi0_base`, `lerobot/pi05_base`) and applies LoRA adapters via PEFT library
3. **Optimization**: Trains using AdamW optimizer with cosine learning rate schedule and gradient accumulation
4. **Checkpointing**: Saves two checkpoint types:
   - Merged model (base + LoRA weights) for inference
   - Separate LoRA adapters for training resumption

The `VLASHDataset` class ([vlash/datasets/compat.py]()) wraps LeRobot datasets and injects random temporal offsets during training. This temporal delay augmentation teaches policies to predict future states from stale observations—essential for asynchronous deployment.

**Key Training Parameters:**
- `max_delay_steps: 8` — Maximum temporal offset for augmentation (0 for synchronous training)
- `lora_config.r: 16` — LoRA rank
- `lora_config.lora_alpha: 16` — LoRA scaling factor
- `training.batch_size: 8` — Per-device batch size
- `training.gradient_accumulation_steps: 2` — Gradient accumulation for effective batch size

**Sources:** [vlash/train.py:1-500](), [vlash/datasets/compat.py:1-200](), [examples/train/pi05/async_lora.yaml]()

### Inference Pipeline

The inference pipeline ([vlash/run.py]()) executes policies on real robot hardware with the following flow:

1. **Initialization**: Loads trained policy and initializes `VLASHAsyncManager` with chunk parameters
2. **Observation Capture**: Collects camera frames and robot state via LeRobot robot interfaces
3. **Asynchronous Inference**: Manages overlapped execution and inference using `VLASHAsyncManager`
4. **Action Execution**: Sends actions to robot at 30+ Hz via LeRobot control interfaces

The `VLASHAsyncManager` class ([vlash/run.py:100-300]()) implements the core asynchronous inference logic:
- Maintains two action chunks: one executing (CPU) and one inferring (GPU)
- Triggers next inference at `n_action_steps - inference_overlap_steps`
- Conditions next inference on predicted future state (chunk[-1]) rather than current state
- Handles chunk transitions without execution gaps

**Key Inference Parameters:**
- `n_action_steps: 32` — Actions per chunk
- `inference_overlap_steps: 4` — Overlap window for async inference (0 for synchronous)
- `action_quant_ratio: 1` — Action decimation factor for faster execution
- `compile: true` — Enable torch.compile for GPU optimization

**Sources:** [vlash/run.py:1-600](), [examples/inference/async.yaml]()

## Core Innovations

VLASH introduces four key innovations that enable real-time VLA deployment:

### 1. Asynchronous Inference

Traditional VLA deployment executes actions sequentially: observe → infer → execute → repeat. This creates execution gaps while waiting for GPU inference. VLASH overlaps inference with execution by maintaining two action chunks simultaneously.

```mermaid
sequenceDiagram
    participant Robot
    participant Manager["VLASHAsyncManager"]
    participant GPU
    
    Note over Manager: "Bootstrap: infer chunk 0"
    GPU->>Manager: "chunk 0 [0:31]"
    
    loop "30 Hz execution loop"
        Manager->>Robot: "execute action[i]"
        
        alt "i == 28 (n_action_steps - overlap_steps)"
            Note over Manager,GPU: "Trigger async inference"
            Manager->>GPU: "infer chunk 1 (async)"
        end
        
        alt "i == 31 (chunk boundary)"
            GPU->>Manager: "chunk 1 [32:63] ready"
            Manager->>Manager: "switch chunks"
        end
    end
```

**Diagram: Asynchronous Inference Timeline**

For detailed explanation, see [Asynchronous Inference](#3.1).

**Sources:** [README.md:22-26](), [vlash/run.py:100-300]()

### 2. Future-State Awareness

When triggering inference for the next chunk, the observation is stale (captured while previous actions are still executing). VLASH conditions the next inference on the **predicted final state** of the current chunk (`current_chunk[-1]`) rather than the actual current robot state. This temporal lookahead compensates for the execution-inference delay.

For detailed explanation, see [Future-State Awareness](#3.2).

**Sources:** [README.md:25](), [vlash/run.py:200-250]()

### 3. Temporal Delay Augmentation

During training, `VLASHDataset` introduces random temporal offsets (`max_delay_steps: 8`) between observations and target actions. This trains policies to predict future states from stale observations, matching the deployment-time temporal mismatch.

For detailed explanation, see [Temporal Delay Augmentation](#3.3).

**Sources:** [vlash/datasets/compat.py:50-150]()

### 4. Parameter-Efficient Fine-Tuning

VLASH uses LoRA adapters (rank 16) for efficient fine-tuning on consumer GPUs (<12GB memory). Crucially, the observation encoder remains shared (frozen), while only task-specific heads and LoRA adapters are trained. This enables efficient adaptation while preserving pretrained visual representations.

For detailed explanation, see [LoRA Fine-Tuning](#4.4).

**Sources:** [README.md:27](), [vlash/train.py:150-250]()

## System Architecture

The following diagram shows how VLASH components interact with external systems:

```mermaid
graph TB
    subgraph "VLASH Core Components"
        CLI["vlash CLI"]
        TrainScript["vlash.train module"]
        RunScript["vlash.run module"]
        VLASHDataset["vlash.datasets.VLASHDataset"]
        AsyncManager["vlash.run.VLASHAsyncManager"]
        CompatLayer["vlash.datasets.compat"]
    end
    
    subgraph "Configuration Layer"
        TrainYAML["examples/train/*.yaml<br/>max_delay_steps, lora_config"]
        InferYAML["examples/inference/*.yaml<br/>inference_overlap_steps"]
    end
    
    subgraph "LeRobot Integration"
        LeRobotDS["lerobot.common.datasets"]
        LeRobotPolicy["lerobot.common.policies<br/>(pi0_base, pi05_base)"]
        LeRobotRobot["lerobot.common.robot_devices"]
    end
    
    subgraph "Hugging Face Stack"
        PEFT["peft.LoraConfig<br/>peft.get_peft_model"]
        Transformers["transformers<br/>(via fix/lerobot_openpi branch)"]
        HFHub["huggingface_hub<br/>(model loading)"]
    end
    
    subgraph "Monitoring"
        WandB["wandb<br/>(training logs)"]
        Rerun["rerun<br/>(inference visualization)"]
    end
    
    CLI --> TrainScript
    CLI --> RunScript
    
    TrainYAML --> TrainScript
    InferYAML --> RunScript
    
    TrainScript --> VLASHDataset
    TrainScript --> PEFT
    TrainScript --> WandB
    VLASHDataset --> CompatLayer
    CompatLayer --> LeRobotDS
    
    RunScript --> AsyncManager
    AsyncManager --> LeRobotPolicy
    AsyncManager --> LeRobotRobot
    RunScript --> Rerun
    
    PEFT --> Transformers
    LeRobotPolicy --> HFHub
    LeRobotPolicy --> Transformers
```

**Diagram: VLASH System Architecture with External Dependencies**

**Sources:** [README.md:29-34](), [vlash/train.py:1-100](), [vlash/run.py:1-100](), [vlash/datasets/compat.py:1-50]()

## Integration with External Systems

VLASH functions as a specialized layer that extends the LeRobot ecosystem:

### LeRobot Integration

VLASH leverages LeRobot for:
- **Datasets**: Supports both v2.1 (JSONL) and v3.0 (Parquet) formats via compatibility layer in [vlash/datasets/compat.py]()
- **Pretrained Models**: Loads `lerobot/pi0_base` and `lerobot/pi05_base` from Hugging Face Hub
- **Robot Interfaces**: Uses LeRobot's robot device abstractions for hardware communication

For detailed information, see [LeRobot Integration](#7.1).

**Sources:** [README.md:31](), [vlash/datasets/compat.py:1-200]()

### PEFT and LoRA Backend

VLASH uses the PEFT library for LoRA implementation:
- `peft.LoraConfig` defines adapter parameters (rank, alpha, target modules)
- `peft.get_peft_model` applies adapters to base models
- `peft.PeftModel.merge_and_unload()` produces inference-ready models

For detailed information, see [PEFT and LoRA Backend](#7.2).

**Sources:** [vlash/train.py:100-200]()

### Hugging Face Hub

Models are loaded from and optionally pushed to Hugging Face Hub:
- Training checkpoints saved to local directories
- Optional `push_to_hub` configuration for model sharing
- Pretrained policies loaded via `transformers` library (custom `fix/lerobot_openpi` branch)

For detailed information, see [Hugging Face Hub Integration](#7.3).

**Sources:** [vlash/train.py:50-100]()

## Configuration System

VLASH uses YAML files for declarative configuration of both training and inference:

### Training Configurations

Training configurations are organized by policy architecture and mode:

| Configuration Path | Policy | Mode | Key Parameters |
|-------------------|--------|------|----------------|
| `examples/train/pi0/sync.yaml` | π₀ | Synchronous | `max_delay_steps: 0` |
| `examples/train/pi0/async.yaml` | π₀ | Asynchronous | `max_delay_steps: 8` |
| `examples/train/pi0/async_lora.yaml` | π₀ | Async + LoRA | `max_delay_steps: 8`, LoRA config |
| `examples/train/pi05/sync.yaml` | π₀.₅ | Synchronous | `state_cond: true`, `max_delay_steps: 0` |
| `examples/train/pi05/async.yaml` | π₀.₅ | Asynchronous | `state_cond: true`, `max_delay_steps: 8` |
| `examples/train/pi05/async_lora.yaml` | π₀.₅ | Async + LoRA | `state_cond: true`, `max_delay_steps: 8`, LoRA config |

The π₀.₅ policy includes state conditioning (`state_cond: true`), while π₀ does not. All async configurations use `max_delay_steps: 8` for temporal delay augmentation.

For complete reference, see [Training Configuration Reference](#4.5).

**Sources:** [examples/train/pi05/async_lora.yaml](), [examples/train/pi05/async.yaml](), [examples/train/pi0/async_lora.yaml]()

### Inference Configurations

Inference configurations control deployment-time behavior:

| Configuration Path | Mode | Key Parameters |
|-------------------|------|----------------|
| `examples/inference/sync.yaml` | Synchronous | `inference_overlap_steps: 0` |
| `examples/inference/async.yaml` | Asynchronous | `inference_overlap_steps: 4`, `n_action_steps: 32` |

Policies trained with asynchronous mode (`max_delay_steps: 8`) should be deployed with asynchronous inference (`inference_overlap_steps > 0`). The overlap window must be sufficient for GPU inference to complete before the current chunk ends.

For complete reference, see [Inference Configuration Reference](#5.5).

**Sources:** [examples/inference/async.yaml](), [examples/inference/sync.yaml]()

## Performance Characteristics

VLASH achieves the following performance metrics:

| Metric | Value | Configuration |
|--------|-------|---------------|
| Inference Frequency | >30 Hz | π₀.₅ on RTX 5090, async mode |
| GPU Memory (Training) | <12 GB | LoRA fine-tuning with gradient accumulation |
| Action Execution Speedup | 2x | `action_quant_ratio: 2` |
| Temporal Delay Tolerance | 8 steps | `max_delay_steps: 8` training |

These performance characteristics enable real-time VLA deployment on consumer hardware without compromising policy quality.

**Sources:** [README.md:22-27]()

## Next Steps

- For installation and setup, see [Getting Started](#2)
- For detailed explanation of asynchronous inference, see [Core Concepts](#3)
- For training guides, see [Training Policies](#4)
- For deployment guides, see [Running Inference](#5)
- For CLI reference, see [Command-Line Interface](#9)

---

