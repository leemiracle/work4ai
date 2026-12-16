<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/vlash · page 9 Command-Line Interface · fetched 2026-11-22 -->

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This page documents VLASH's command-line interface (CLI), which provides the primary mechanism for interacting with the system. The CLI exposes two main commands: `vlash train` for training policies and `vlash run` for deploying them on robots. This page covers the overall CLI architecture, configuration file integration, and common usage patterns.

For detailed documentation of individual commands and their arguments, see:
- [vlash train command](#9.1) - Training policies with temporal delay augmentation and LoRA fine-tuning
- [vlash run command](#9.2) - Running asynchronous inference on robot hardware

For configuration file structure and parameters, see:
- [Training Configuration Reference](#4.5) - Complete training configuration options
- [Inference Configuration Reference](#5.5) - Complete inference configuration options

---

## CLI Architecture

The VLASH CLI is implemented as a Python entry point that routes to specialized command handlers for training and inference workflows.

```mermaid
graph TD
    User["User Terminal"]
    EntryPoint["vlash.cli:main<br/>(pyproject.toml:33)"]
    TrainCmd["vlash train<br/>vlash/train.py"]
    RunCmd["vlash run<br/>vlash/run.py"]
    
    TrainConfigs["Training Config Files<br/>examples/train/pi0/*.yaml<br/>examples/train/pi05/*.yaml"]
    InferenceConfigs["Inference Config Files<br/>examples/inference/*.yaml"]
    
    TrainPipeline["Training Pipeline<br/>• Dataset loading<br/>• LoRA application<br/>• Optimization loop"]
    InferencePipeline["Inference Pipeline<br/>• VLASHAsyncManager<br/>• Robot control<br/>• Observation capture"]
    
    User -->|"vlash train config.yaml"| EntryPoint
    User -->|"vlash run config.yaml"| EntryPoint
    
    EntryPoint -->|"Route to training"| TrainCmd
    EntryPoint -->|"Route to inference"| RunCmd
    
    TrainCmd -->|"Parse YAML"| TrainConfigs
    RunCmd -->|"Parse YAML"| InferenceConfigs
    
    TrainConfigs --> TrainPipeline
    InferenceConfigs --> InferencePipeline
```

**CLI Entry Point Structure**

The CLI is registered as a console script in [pyproject.toml:32-33]():
```
[project.scripts]
vlash = "vlash.cli:main"
```

This creates the `vlash` command that dispatches to subcommands based on the first argument.

**Sources:** [pyproject.toml:32-33](), [README.md:52-66]()

---

## Command Overview

VLASH provides two primary commands that correspond to the two operational modes of the system:

| Command | Purpose | Input | Output | Typical Duration |
|---------|---------|-------|--------|------------------|
| `vlash train` | Train policies with temporal delay augmentation and LoRA fine-tuning | Training YAML config | Model checkpoints, logs | Hours to days |
| `vlash run` | Deploy policies on robot hardware with asynchronous inference | Inference YAML config | Robot actions, visualizations | Continuous (until stopped) |

Both commands follow a **configuration-first design pattern**: all parameters are specified in YAML configuration files, with optional command-line overrides for specific parameters.

**Sources:** [README.md:51-66]()

---

## Configuration File Integration

The CLI integrates deeply with YAML configuration files that define all aspects of training and inference behavior. This declarative approach separates experiment configuration from code execution.

```mermaid
graph LR
    subgraph "Configuration Layer"
        TrainYAML["Training Configs<br/>examples/train/"]
        InferenceYAML["Inference Configs<br/>examples/inference/"]
    end
    
    subgraph "Policy Types"
        PI0["π₀ Policy<br/>pi0/sync.yaml<br/>pi0/async.yaml<br/>pi0/async_lora.yaml"]
        PI05["π₀.₅ Policy<br/>pi05/sync.yaml<br/>pi05/async.yaml<br/>pi05/async_lora.yaml"]
    end
    
    subgraph "Inference Modes"
        AsyncInf["async.yaml<br/>overlap_steps: 4"]
        SyncInf["sync.yaml<br/>overlap_steps: 0"]
    end
    
    TrainYAML --> PI0
    TrainYAML --> PI05
    InferenceYAML --> AsyncInf
    InferenceYAML --> SyncInf
    
    PI0 -.->|"Trained model"| AsyncInf
    PI05 -.->|"Trained model"| SyncInf
```

**Configuration Directory Structure**

```
examples/
├── train/
│   ├── pi0/
│   │   ├── sync.yaml          # Synchronous training (max_delay_steps: 0)
│   │   ├── async.yaml         # Async training (max_delay_steps: 8)
│   │   └── async_lora.yaml    # Async + LoRA fine-tuning
│   └── pi05/
│       ├── sync.yaml          # State-conditioned synchronous
│       ├── async.yaml         # State-conditioned async
│       └── async_lora.yaml    # State-conditioned async + LoRA
└── inference/
    ├── async.yaml             # Asynchronous inference (overlap_steps: 4)
    └── sync.yaml              # Synchronous inference (overlap_steps: 0)
```

**Sources:** [README.md:51-66]()

---

## Basic Usage Patterns

### Training a Policy

The most common training workflow uses the asynchronous LoRA configuration for parameter-efficient fine-tuning:

```bash
vlash train examples/train/pi05/async.yaml
```

This command:
1. Loads the specified YAML configuration
2. Initializes the pretrained policy from Hugging Face Hub
3. Applies LoRA adapters to attention and MLP layers
4. Creates a VLASHDataset with temporal delay augmentation
5. Runs the training loop with gradient accumulation
6. Saves checkpoints and logs to Weights & Biases

**Sources:** [README.md:52-55]()

### Running Inference on a Robot

The basic inference workflow deploys an async-trained policy on robot hardware:

```bash
vlash run examples/inference/async.yaml
```

This command:
1. Loads the inference configuration and trained model
2. Initializes the robot interface and cameras
3. Creates a VLASHAsyncManager for chunk management
4. Begins the observation-action loop at 30+ Hz
5. Streams visualizations to Rerun (if enabled)

**Sources:** [README.md:58-61]()

### Inference with Action Quantization

Action quantization enables faster robot execution by decimating action chunks:

```bash
vlash run examples/inference/sync.yaml --action_quant_ratio=2
```

The `--action_quant_ratio=2` parameter reduces the number of actions executed by a factor of 2, effectively doubling the robot's execution speed. This requires careful tuning to balance speed and smoothness.

**Sources:** [README.md:64-66]()

---

## Command-Line Argument Override System

While configurations are primarily defined in YAML files, the CLI supports command-line overrides for rapid experimentation:

```mermaid
graph TD
    YAML["YAML Config File<br/>Base parameters"]
    CLI["Command-Line Args<br/>--param=value"]
    Merge["Configuration Merger"]
    Final["Final Configuration<br/>Used by train/run"]
    
    YAML -->|"Load base config"| Merge
    CLI -->|"Override specific params"| Merge
    Merge -->|"CLI args take precedence"| Final
```

**Common Override Patterns**

| Parameter Type | Example | Use Case |
|----------------|---------|----------|
| Action quantization | `--action_quant_ratio=2` | Test different execution speeds |
| Model path | `--model_path=/path/to/checkpoint` | Use different trained models |
| Visualization | `--use_rerun=false` | Disable visualization overhead |
| Device | `--device=cuda:1` | Select specific GPU |
| Batch size | `--batch_size=16` | Adjust for GPU memory |

**Override Syntax**

Command-line overrides follow the pattern `--parameter_name=value`, where `parameter_name` must match the YAML configuration key. Nested parameters can be overridden using dot notation (implementation-dependent).

**Sources:** [README.md:64-66]()

---

## Configuration-Code Mapping

The CLI serves as the bridge between declarative YAML configurations and the underlying Python implementation:

```mermaid
graph TB
    subgraph "CLI Layer"
        CLIParser["CLI Argument Parser<br/>vlash.cli:main"]
    end
    
    subgraph "Configuration Layer"
        YAMLLoader["YAML Configuration Loader"]
        ConfigMerger["Config + CLI Args Merger"]
    end
    
    subgraph "Execution Layer"
        TrainModule["vlash.train module<br/>train() function"]
        RunModule["vlash.run module<br/>VLASHAsyncManager"]
    end
    
    subgraph "Core Components"
        Dataset["VLASHDataset<br/>vlash/datasets/"]
        Policy["LeRobot Policy Models<br/>lerobot==0.4.1"]
        LoRA["PEFT LoRA Adapters<br/>peft==0.18.0"]
        Robot["Robot Interfaces<br/>lerobot robots"]
    end
    
    CLIParser -->|"Load config"| YAMLLoader
    CLIParser -->|"Parse args"| ConfigMerger
    YAMLLoader --> ConfigMerger
    
    ConfigMerger -->|"Train config"| TrainModule
    ConfigMerger -->|"Inference config"| RunModule
    
    TrainModule --> Dataset
    TrainModule --> Policy
    TrainModule --> LoRA
    
    RunModule --> Policy
    RunModule --> Robot
```

**Key Mappings**

| YAML Section | Code Component | Module/Class |
|--------------|----------------|--------------|
| `dataset` | Dataset loading | `vlash.datasets.VLASHDataset` |
| `policy` | Policy architecture | `lerobot` models (π₀, π₀.₅) |
| `lora_config` | LoRA adapters | `peft.LoraConfig`, `peft.get_peft_model` |
| `training` | Optimization loop | `vlash.train` module |
| `robot` | Hardware interface | `lerobot` robot classes |
| `inference_config` | Async manager | `vlash.run.VLASHAsyncManager` |

**Sources:** [pyproject.toml:19-26](), [README.md:31-34]()

---

## Dependency Requirements

The CLI and underlying modules require specific versions of key dependencies, as defined in [pyproject.toml:19-26]():

| Dependency | Version | Purpose |
|------------|---------|---------|
| `lerobot[feetech,smolvla]` | 0.4.1 | Dataset loading, policy models, robot interfaces |
| `transformers` | Custom branch `fix/lerobot_openpi` | Base model architecture for OpenPI policies |
| `peft` | 0.18.0 | LoRA implementation for parameter-efficient fine-tuning |
| `bitsandbytes` | 0.48.2 | Quantization and optimization utilities |
| `flask` | ≥3.1.2 | (Optional) Web server for remote control |
| `reachy2_sdk` | Latest | (Optional) Reachy robot integration |

**Python Version Requirement:** Python ≥3.10 is required for all CLI operations.

**Sources:** [pyproject.toml:10-26]()

---

## Installation and Setup

The CLI is installed as part of the VLASH package using `pip`:

```bash
# Create conda environment
conda create -n vlash python=3.10
conda activate vlash

# Install ffmpeg (required for video processing)
conda install ffmpeg=7.1.1 -c conda-forge

# Install VLASH (includes CLI)
pip install -e .
```

After installation, the `vlash` command becomes available in the terminal. Verify installation:

```bash
vlash --help
```

**Sources:** [README.md:42-47]()

---

## Error Handling and Validation

The CLI performs validation at multiple stages:

```mermaid
graph TD
    Input["User Input<br/>vlash train config.yaml"]
    
    ValidateFile["Validate Config File<br/>• File exists<br/>• Valid YAML syntax"]
    ValidateSchema["Validate Schema<br/>• Required fields present<br/>• Type checking"]
    ValidateParams["Validate Parameters<br/>• Model paths valid<br/>• Dataset accessible<br/>• Hardware available"]
    
    Execute["Execute Command<br/>train() or run()"]
    Error["Error Message + Exit"]
    
    Input --> ValidateFile
    ValidateFile -->|"Invalid"| Error
    ValidateFile -->|"Valid"| ValidateSchema
    ValidateSchema -->|"Invalid"| Error
    ValidateSchema -->|"Valid"| ValidateParams
    ValidateParams -->|"Invalid"| Error
    ValidateParams -->|"Valid"| Execute
```

**Common CLI Errors**

| Error Type | Typical Cause | Resolution |
|------------|---------------|------------|
| `FileNotFoundError` | Config file path incorrect | Verify file path relative to working directory |
| `YAML parse error` | Invalid YAML syntax | Check YAML formatting (indentation, colons) |
| `Missing required field` | Incomplete config | Add required fields to YAML |
| `Model not found` | Invalid `pretrained_name` | Check model name on Hugging Face Hub |
| `CUDA out of memory` | Insufficient GPU memory | Reduce batch size or enable gradient checkpointing |

For detailed troubleshooting, see:
- [Training Issues](#10.1) - Training-specific errors
- [Inference Issues](#10.2) - Inference-specific errors

**Sources:** [README.md:42-66]()

---

## Integration with Logging Systems

The CLI automatically integrates with external logging and monitoring systems:

```mermaid
graph LR
    CLI["vlash CLI"]
    Train["Training Process"]
    Run["Inference Process"]
    
    WandB["Weights & Biases<br/>project: vlash"]
    Rerun["Rerun Visualizer<br/>3D visualization"]
    Console["Console Logging<br/>Progress bars, metrics"]
    
    CLI --> Train
    CLI --> Run
    
    Train --> WandB
    Train --> Console
    
    Run --> Rerun
    Run --> Console
```

**Training Logging**

The `vlash train` command logs to:
- **Weights & Biases**: Experiment tracking, metrics, hyperparameters
- **Console**: Progress bars (via `tqdm`), loss curves, validation metrics
- **Checkpoints**: Model states saved to disk

**Inference Logging**

The `vlash run` command logs to:
- **Rerun**: Real-time 3D visualization of camera feeds and actions
- **Console**: Inference latency, action statistics, robot status

Logging can be disabled via configuration parameters or command-line overrides.

**Sources:** [README.md:31-34]()

---

## Summary

The VLASH CLI provides a streamlined interface for training and deploying VLA policies:

1. **Entry Point**: Single `vlash` command registered in [pyproject.toml:33]()
2. **Two Commands**: `train` for policy training, `run` for robot deployment
3. **Configuration-First**: All parameters defined in YAML files with CLI overrides
4. **Integration**: Seamless connection to LeRobot, PEFT, and Hugging Face ecosystem
5. **Validation**: Multi-stage error checking and informative error messages

For command-specific documentation, proceed to:
- [vlash train](#9.1) - Complete training command reference
- [vlash run](#9.2) - Complete inference command reference

**Sources:** [pyproject.toml:32-36](), [README.md:40-66]()

---

