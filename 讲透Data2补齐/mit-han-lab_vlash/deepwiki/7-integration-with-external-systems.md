<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/vlash · page 7 Integration with External Systems · fetched 2026-11-22 -->

# Integration with External Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This document describes VLASH's integration with external libraries and frameworks. VLASH is designed as a specialized layer that extends and leverages existing ecosystems rather than reimplementing foundational capabilities. This page provides an overview of all external dependencies, their roles, version requirements, and integration architecture.

For detailed information about specific integrations:
- LeRobot datasets, models, and robot interfaces: see [LeRobot Integration](#7.1)
- PEFT library and LoRA implementation details: see [PEFT and LoRA Backend](#7.2)
- Model loading and Hub operations: see [Hugging Face Hub Integration](#7.3)

**Sources**: [README.md:1-81](), [pyproject.toml:1-37]()

---

## Overview of External Dependencies

VLASH integrates with seven major external systems, each serving a distinct role in the training or inference pipeline:

| External System | Primary Role | Used During | Version Requirement |
|----------------|--------------|-------------|---------------------|
| **LeRobot** | Dataset formats, pretrained models, robot interfaces | Training & Inference | 0.4.1 |
| **PEFT** | LoRA adapter implementation | Training | 0.18.0 |
| **Transformers** | Base model architectures, OpenPI implementation | Training & Inference | Custom branch: `fix/lerobot_openpi` |
| **BitsAndBytes** | Model quantization and optimization | Training & Inference | 0.48.2 |
| **Weights & Biases** | Experiment tracking and logging | Training | *(optional)* |
| **Rerun** | Real-time visualization of camera feeds and actions | Inference | *(optional)* |
| **Accelerate** | Distributed training and mixed precision | Training | Via LeRobot dependency |

**Sources**: [pyproject.toml:19-26](), [README.md:31-35](), [README.md:74-76]()

---

## Integration Architecture

The following diagram illustrates VLASH's position within the external ecosystem and the directional dependencies between systems:

```mermaid
graph TB
    subgraph "VLASH Core Components"
        CLI["vlash CLI<br/>(vlash/cli.py)"]
        TrainPy["vlash.train<br/>(vlash/train.py)"]
        RunPy["vlash.run<br/>(vlash/run.py)"]
        CompatPy["Dataset Compatibility<br/>(vlash/datasets/compat.py)"]
        VLASHDataset["VLASHDataset<br/>(vlash/datasets/dataset.py)"]
    end
    
    subgraph "LeRobot Ecosystem"
        LeRobotDatasets["lerobot.common.datasets<br/>v2.1: JSONL<br/>v3.0: Parquet"]
        LeRobotPolicies["lerobot.common.policies<br/>OpenPiPolicy"]
        LeRobotRobots["lerobot.common.robot_devices<br/>Robot interfaces"]
    end
    
    subgraph "Hugging Face Stack"
        TransformersLib["transformers.models<br/>Qwen2VLModel"]
        PEFTLib["peft.LoraConfig<br/>peft.get_peft_model"]
        BnBLib["bitsandbytes<br/>Optimization backend"]
        HFHub["huggingface_hub<br/>Model repository"]
    end
    
    subgraph "Monitoring Tools"
        WandB["wandb<br/>Experiment tracking"]
        Rerun["rerun<br/>Visualization"]
    end
    
    CLI --> TrainPy
    CLI --> RunPy
    
    TrainPy --> LeRobotDatasets
    TrainPy --> LeRobotPolicies
    TrainPy --> PEFTLib
    TrainPy --> WandB
    TrainPy --> VLASHDataset
    
    RunPy --> LeRobotPolicies
    RunPy --> LeRobotRobots
    RunPy --> Rerun
    
    VLASHDataset --> CompatPy
    CompatPy --> LeRobotDatasets
    
    LeRobotPolicies --> TransformersLib
    LeRobotPolicies --> HFHub
    
    PEFTLib --> TransformersLib
    BnBLib --> TransformersLib
    
    TrainPy -.->"|push_to_hub=true|" HFHub
    RunPy -.->"|Load from Hub|" HFHub
```

**Integration Pattern**: VLASH follows a **delegation architecture** where it implements only its novel contributions (asynchronous inference, temporal delay augmentation, future-state awareness) while delegating established capabilities to external libraries. This design minimizes maintenance burden and ensures compatibility with the broader machine learning ecosystem.

**Sources**: [pyproject.toml:19-26](), [README.md:31-35](), Diagram 5 from context

---

## Dependency Management and Installation

### Core Dependencies

VLASH's dependencies are specified in `pyproject.toml` with precise version constraints to ensure reproducibility:

```toml
dependencies = [
    "lerobot[feetech,smolvla]==0.4.1",
    "transformers @ git+https://github.com/huggingface/transformers.git@fix/lerobot_openpi",
    "peft==0.18.0", 
    "bitsandbytes==0.48.2", 
    "flask>=3.1.2", 
    "reachy2_sdk",
]
```

**Critical Version Constraints**:

1. **LeRobot 0.4.1**: Pinned version ensures compatibility with dataset formats and policy interfaces. Includes optional extras:
   - `[feetech]`: Support for Feetech servo motors
   - `[smolvla]`: Dependencies for small vision-language-action models

2. **Transformers (custom branch)**: The `fix/lerobot_openpi` branch contains patches necessary for OpenPI model architecture. Using the standard Transformers release will cause compatibility issues.

3. **PEFT 0.18.0**: Specific version required for LoRA implementation compatibility with VLASH's adapter configuration.

4. **BitsAndBytes 0.48.2**: Pinned for stable quantization behavior during inference optimization.

**Sources**: [pyproject.toml:19-26]()

---

## Key Integration Points in Code

The following diagram maps VLASH source files to the external systems they integrate with, showing the specific import patterns and usage:

```mermaid
graph LR
    subgraph "Training Pipeline"
        TrainMain["vlash/train.py<br/>train_main()"]
        DatasetInit["vlash/datasets/dataset.py<br/>VLASHDataset"]
        CompatLayer["vlash/datasets/compat.py<br/>ensure_lerobot_compat()"]
    end
    
    subgraph "Inference Pipeline"
        RunMain["vlash/run.py<br/>run_main()"]
        AsyncMgr["vlash/run.py<br/>VLASHAsyncManager"]
    end
    
    subgraph "External Imports"
        direction TB
        LR_DS["from lerobot.common.datasets<br/>import LeRobotDataset"]
        LR_Policy["from lerobot.common.policies<br/>import OpenPiPolicy"]
        LR_Robot["from lerobot.common.robot_devices"]
        PEFT_Config["from peft import LoraConfig"]
        PEFT_GetModel["from peft import get_peft_model"]
        HF_Load["from transformers import AutoModel"]
        BnB_Opt["import bitsandbytes"]
    end
    
    TrainMain --> LR_DS
    TrainMain --> LR_Policy
    TrainMain --> PEFT_Config
    TrainMain --> PEFT_GetModel
    
    DatasetInit --> LR_DS
    CompatLayer --> LR_DS
    
    RunMain --> LR_Policy
    RunMain --> LR_Robot
    AsyncMgr --> LR_Policy
    
    LR_Policy --> HF_Load
    LR_Policy --> BnB_Opt
```

### Import Patterns by File

**`vlash/train.py`** imports from external systems for:
- Dataset loading: `lerobot.common.datasets.lerobot_dataset.LeRobotDataset`
- Policy initialization: `lerobot.common.policies.openpi.OpenPiPolicy`
- LoRA configuration: `peft.LoraConfig`, `peft.get_peft_model`, `peft.PeftModel`
- Optimization: `torch.optim.AdamW` (standard PyTorch)

**`vlash/run.py`** imports from external systems for:
- Policy loading: `lerobot.common.policies.openpi.OpenPiPolicy`
- Robot control: `lerobot.common.robot_devices` (various robot implementations)
- Visualization: `rerun` (optional, for camera feed visualization)

**`vlash/datasets/compat.py`** patches LeRobot's dataset classes to support v2.1 format (JSONL) alongside v3.0 (Parquet).

**Sources**: [pyproject.toml:19-26](), integration patterns inferred from architecture

---

## Version Compatibility and Constraints

### LeRobot Version Compatibility

VLASH requires **LeRobot 0.4.1** and maintains compatibility with two dataset format versions:

- **v2.1 datasets**: Legacy JSONL-based format, requiring compatibility patching via `vlash/datasets/compat.py`
- **v3.0 datasets**: Modern Parquet-based format, natively supported by LeRobot 0.4.1

The compatibility layer in `vlash/datasets/compat.py` automatically detects dataset format and applies necessary patches to the LeRobot `LeRobotDataset` class.

### Transformers Branch Requirement

VLASH depends on a **custom Transformers branch** (`fix/lerobot_openpi`) that includes:
- Fixes for OpenPI model architecture compatibility
- QKV fusion optimizations for vision-language models
- Compatibility with LeRobot's policy loading mechanism

**Installation**: This is automatically handled by pip when installing from `pyproject.toml`, which specifies:
```
transformers @ git+https://github.com/huggingface/transformers.git@fix/lerobot_openpi
```

### PEFT Version Constraint

**PEFT 0.18.0** is required for:
- Stable LoRA adapter implementation
- Compatibility with VLASH's hybrid trainable parameters strategy (LoRA on attention/MLP, full training on task-specific modules)
- Checkpoint merge functionality (`PeftModel.merge_and_unload()`)

### Python Version Requirements

VLASH supports **Python 3.10, 3.11, and 3.12**. Python 3.10 is recommended for maximum ecosystem compatibility.

**Sources**: [pyproject.toml:10-26](), [README.md:43-46]()

---

## Runtime Dependencies: Optional Components

### Weights & Biases Integration

W&B integration is **optional** and controlled by the `wandb_project` configuration parameter. When enabled:
- Training metrics logged to W&B project `"vlash"` (default)
- Hyperparameters and configuration logged automatically
- Model checkpoints can be linked to W&B runs

**Activation**: Set `wandb_project: "vlash"` in training YAML configuration.

### Rerun Visualization

Rerun integration is **optional** and controlled by the `--visualize` flag during inference:
```bash
vlash run examples/inference/async.yaml --visualize
```

When enabled, Rerun displays:
- Real-time camera feeds from robot-mounted cameras
- Action trajectories and execution status
- Chunk boundaries and async inference timing

**Sources**: [README.md:31-35](), integration patterns from context

---

## Ecosystem Position: VLASH as an Extension Layer

VLASH's architectural philosophy is to **extend rather than replace** existing frameworks:

```mermaid
graph TB
    subgraph "VLASH Innovations"
        AsyncInf["Asynchronous Inference<br/>VLASHAsyncManager"]
        FutureState["Future-State Awareness<br/>State buffering logic"]
        TempDelay["Temporal Delay Aug<br/>VLASHDataset"]
        LoRAShared["Shared Obs Encoding<br/>+ LoRA fine-tuning"]
    end
    
    subgraph "Delegated to LeRobot"
        DatasetFormats["Dataset I/O<br/>Parquet/JSONL loading"]
        ModelArch["Model Architecture<br/>OpenPiPolicy, Qwen2VL"]
        RobotControl["Robot Control<br/>Device interfaces"]
    end
    
    subgraph "Delegated to PEFT"
        LoRAImpl["LoRA Implementation<br/>Adapter injection"]
        LoRAMerge["Checkpoint Merging<br/>merge_and_unload()"]
    end
    
    subgraph "Delegated to Transformers"
        BaseModels["Transformer Blocks<br/>Attention, MLP"]
        TokenEmbed["Vision Tokenization<br/>Image encoders"]
    end
    
    AsyncInf --> ModelArch
    FutureState --> ModelArch
    TempDelay --> DatasetFormats
    LoRAShared --> LoRAImpl
    
    ModelArch --> BaseModels
    ModelArch --> TokenEmbed
    LoRAImpl --> BaseModels
```

This separation allows VLASH to:
1. **Focus on research contributions**: Async inference and temporal delay strategies
2. **Leverage battle-tested components**: Dataset I/O, model architectures, optimization
3. **Maintain compatibility**: Automatic benefits from upstream improvements in LeRobot/PEFT/Transformers

**Sources**: [README.md:20-35](), [README.md:74-76](), Diagram 5 from context

---

## Installation and Environment Setup

VLASH's installation process automatically resolves all external dependencies:

```bash
# Create isolated environment
conda create -n "vlash" python=3.10
conda activate vlash

# Install ffmpeg (required by LeRobot for video processing)
conda install ffmpeg=7.1.1 -c conda-forge

# Install VLASH and all dependencies
pip install -e .
```

The `pip install -e .` command:
1. Installs LeRobot 0.4.1 with Feetech and SmolVLA extras
2. Clones and installs Transformers from the `fix/lerobot_openpi` branch
3. Installs PEFT 0.18.0 and BitsAndBytes 0.48.2
4. Registers the `vlash` CLI command

**Sources**: [README.md:42-47](), [pyproject.toml:19-37]()

---

