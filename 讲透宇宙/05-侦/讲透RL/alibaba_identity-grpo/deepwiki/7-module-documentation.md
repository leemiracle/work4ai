<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/identity-grpo · page 7 Module Documentation · fetched 2026-12-07 -->

# Module Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flow_grpo/__init__.py](flow_grpo/__init__.py)

</details>



## Purpose and Scope

This section provides comprehensive documentation of the internal modules and packages that comprise the Identity-GRPO system. The documentation covers the structure, responsibilities, and relationships between the core modules that implement video generation, reward modeling, and GRPO training.

For specific API documentation of key classes and functions, see [API Reference](#6). For configuration files, see [Configuration Reference](#5). For practical usage guides, see [User Guides](#4).

## Module Organization

The Identity-GRPO codebase is organized into several primary modules:

| Module | Path | Purpose |
|--------|------|---------|
| Core GRPO Package | `flow_grpo/` | Main package containing data processing, reward models, and training utilities |
| Reward Inference | `vace_reward/` | Standalone reward model inference for identity consistency scoring |
| Diffusers Patches | `flow_grpo/diffusers_patch/` | Custom modifications to diffusers library for log probability tracking |
| Face Recognition | `flow_grpo/curricularface/` | CurricularFace models for identity verification |
| Configuration | `config/` | Training and system configuration files |
| Training Scripts | `train_wan2_1_vace.py`, `test_wan2_1_vace.py` | Top-level entrypoints for training and inference |

Sources: Architecture diagrams provided

## Package Structure

The following diagram illustrates the high-level package organization and how modules are grouped:

```mermaid
graph TB
    subgraph Root["Identity-GRPO Root"]
        TRAIN["train_wan2_1_vace.py"]
        TEST["test_wan2_1_vace.py"]
        
        subgraph CONFIG["config/"]
            BASE["base.py"]
            DGX["dgx.py"]
        end
        
        subgraph FLOW_GRPO["flow_grpo/"]
            DATA["data.py"]
            PROMPTS["prompts.py"]
            QWENVL["qwenvl.py"]
            REWARD_MODEL["Qwen2VLRewardModel.py"]
            EMA["ema.py"]
            
            subgraph DIFFUSERS["diffusers_patch/"]
                PIPELINE["wan_vace_pipeline_with_logprob.py"]
                EMBEDDING["wan_prompt_embedding.py"]
                DREAMBOOTH["train_dreambooth_lora_wan.py"]
            end
            
            subgraph CURRICULARFACE["curricularface/"]
                IR["model_irse.py"]
                RESNET["model_resnet.py"]
                COMMON["common.py"]
            end
        end
        
        subgraph VACE_REWARD["vace_reward/"]
            INFERENCE["inference.py"]
        end
    end
```

Sources: [flow_grpo/__init__.py:1](), Architecture Diagram 6

## Module Dependency Map

This diagram maps the dependencies between modules and shows how data and functionality flow through the system:

```mermaid
graph TB
    TRAIN_SCRIPT["train_wan2_1_vace.py<br/>(Main Training Entrypoint)"]
    TEST_SCRIPT["test_wan2_1_vace.py<br/>(Main Inference Entrypoint)"]
    
    CONFIG_BASE["config/base.py<br/>(TrainingConfig)"]
    CONFIG_DGX["config/dgx.py<br/>(System Paths)"]
    
    DATA_MODULE["flow_grpo/data.py<br/>(DataConfig, QWen2VLDataCollator)"]
    PROMPTS_MODULE["flow_grpo/prompts.py<br/>(Prompt Templates)"]
    
    QWENVL_MODULE["flow_grpo/qwenvl.py<br/>(QwenVLScorer)"]
    REWARD_MODEL_MODULE["flow_grpo/Qwen2VLRewardModel.py<br/>(Qwen2VLRewardModel)"]
    
    EMA_MODULE["flow_grpo/ema.py<br/>(EMA)"]
    
    PIPELINE_MODULE["flow_grpo/diffusers_patch/wan_vace_pipeline_with_logprob.py<br/>(WanVacePipelineWithLogProb)"]
    EMBEDDING_MODULE["flow_grpo/diffusers_patch/wan_prompt_embedding.py<br/>(encode_prompt)"]
    DREAMBOOTH_MODULE["flow_grpo/diffusers_patch/train_dreambooth_lora_wan.py<br/>(LoRA Training Utils)"]
    
    FACE_IR["flow_grpo/curricularface/model_irse.py<br/>(Backbone_IR, Backbone_IR_SE)"]
    FACE_RESNET["flow_grpo/curricularface/model_resnet.py<br/>(ResNet Variants)"]
    FACE_COMMON["flow_grpo/curricularface/common.py<br/>(Face Utilities)"]
    
    REWARD_INFERENCE["vace_reward/inference.py<br/>(VideoVLMRewardInference)"]
    
    TRAIN_SCRIPT --> CONFIG_BASE
    TRAIN_SCRIPT --> CONFIG_DGX
    TRAIN_SCRIPT --> DATA_MODULE
    TRAIN_SCRIPT --> PIPELINE_MODULE
    TRAIN_SCRIPT --> REWARD_INFERENCE
    TRAIN_SCRIPT --> EMA_MODULE
    
    TEST_SCRIPT --> CONFIG_BASE
    TEST_SCRIPT --> CONFIG_DGX
    TEST_SCRIPT --> DATA_MODULE
    TEST_SCRIPT --> PIPELINE_MODULE
    
    DATA_MODULE --> PROMPTS_MODULE
    
    PIPELINE_MODULE --> EMBEDDING_MODULE
    PIPELINE_MODULE --> DREAMBOOTH_MODULE
    
    REWARD_INFERENCE --> QWENVL_MODULE
    REWARD_INFERENCE --> REWARD_MODEL_MODULE
    
    QWENVL_MODULE --> REWARD_MODEL_MODULE
```

Sources: Architecture Diagram 6

## Core Modules

### flow_grpo Package

The `flow_grpo/` package is the main implementation package containing all core functionality for GRPO training and inference. It is organized into several functional areas:

**Data Processing**
- `data.py` - Contains `DataConfig` class for dataset configuration and `QWen2VLDataCollator` for batch preparation
- `prompts.py` - Implements prompt template generation and formatting for video generation tasks

**Reward Modeling**
- `qwenvl.py` - Implements `QwenVLScorer` class for vision-language based video evaluation
- `Qwen2VLRewardModel.py` - Defines `Qwen2VLRewardModel` class extending Qwen2VLForConditionalGeneration with reward head

**Training Utilities**
- `ema.py` - Provides `EMA` class for exponential moving average tracking of model weights

For detailed documentation of the flow_grpo package structure and components, see [flow_grpo Package Overview](#7.1).

Sources: Architecture Diagram 6

### Diffusers Patches

The `flow_grpo/diffusers_patch/` subpackage contains custom modifications to the diffusers library to support GRPO training requirements:

**Core Pipeline Components**
- `wan_vace_pipeline_with_logprob.py` - Modified `WanVacePipelineWithLogProb` class that extends the standard diffusion pipeline to track log probabilities during video generation, essential for policy gradient computation
- `wan_prompt_embedding.py` - Custom `encode_prompt()` function for text prompt encoding specific to WAN-VACE models
- `train_dreambooth_lora_wan.py` - LoRA training utilities adapted for the WAN-VACE architecture

These patches enable the diffusion model to provide the log probability signals required by GRPO for policy optimization.

For detailed documentation of the diffusers patches and their modifications, see [Diffusers Patches](#7.2).

Sources: Architecture Diagrams 1, 6

### Face Recognition Components

The `flow_grpo/curricularface/` subpackage implements CurricularFace-based identity verification models used for identity consistency evaluation:

**Model Architectures**
- `model_irse.py` - Implements `Backbone_IR` and `Backbone_IR_SE` classes (Improved ResNet with Squeeze-and-Excitation)
- `model_resnet.py` - Implements various ResNet backbone variants for face recognition
- `common.py` - Common utilities and helper functions for face recognition operations

These models provide facial feature extraction capabilities used by the reward system to evaluate identity preservation in generated videos.

For detailed documentation of the face recognition components and their usage, see [Face Recognition Components](#7.3).

Sources: Architecture Diagram 6

### Reward Inference Module

The `vace_reward/` package provides standalone reward model inference capabilities:

**Core Inference Class**
- `inference.py` - Contains `VideoVLMRewardInference` class that implements the complete reward scoring pipeline, combining vision-language understanding with identity verification

This module can be used independently of the GRPO training loop to evaluate video quality and identity consistency.

For API documentation of the reward inference classes, see [VideoVLMRewardInference](#6.1).

Sources: Architecture Diagrams 1, 6

### Configuration Modules

The `config/` directory contains configuration management:

**Configuration Files**
- `base.py` - Defines training hyperparameters, LoRA settings, sampling parameters, and GRPO algorithm configuration
- `dgx.py` - Specifies system paths for models, datasets, and output directories

Configuration objects are imported and used throughout the training and inference scripts.

For detailed documentation of configuration parameters, see [Configuration Reference](#5).

Sources: Architecture Diagrams 5, 6

### Training and Inference Scripts

The top-level scripts serve as entrypoints to the system:

**Main Scripts**
- `train_wan2_1_vace.py` - Main training script that orchestrates the GRPO training loop, integrating data loading, video generation, reward computation, and policy updates
- `test_wan2_1_vace.py` - Main inference script that loads trained LoRA weights and generates videos from test prompts

These scripts coordinate all module components and execute the complete workflows.

For usage guides of these scripts, see [Running Inference](#4.1) and [Training Your Own Model](#4.2).

Sources: Architecture Diagrams 1, 2, 6

## Module Interaction During Training

The following diagram illustrates how modules interact during a single GRPO training iteration:

```mermaid
sequenceDiagram
    participant TRAIN as train_wan2_1_vace.py
    participant CONFIG as config/base.py
    participant DATA as flow_grpo/data.py
    participant PIPELINE as diffusers_patch/wan_vace_pipeline_with_logprob.py
    participant REWARD as vace_reward/inference.py
    participant QWENVL as flow_grpo/qwenvl.py
    participant EMA as flow_grpo/ema.py
    
    TRAIN->>CONFIG: Load TrainingConfig
    TRAIN->>DATA: Initialize DataConfig
    TRAIN->>DATA: Create QWen2VLDataCollator
    
    loop Training Epoch
        TRAIN->>DATA: Load batch from dataset
        DATA->>PROMPTS: Format prompts
        PROMPTS-->>DATA: Formatted prompts
        
        TRAIN->>PIPELINE: Generate videos with log_probs
        PIPELINE-->>TRAIN: Generated videos + log probabilities
        
        TRAIN->>REWARD: Score videos for identity
        REWARD->>QWENVL: Process video frames
        QWENVL-->>REWARD: Vision features
        REWARD-->>TRAIN: Identity consistency scores
        
        TRAIN->>TRAIN: Compute PPO loss + KL divergence
        TRAIN->>TRAIN: Update policy (LoRA weights)
        TRAIN->>EMA: Update EMA weights
        
        TRAIN->>TRAIN: Save checkpoint if needed
    end
```

Sources: Architecture Diagrams 2, 4, 6

## Module Interaction During Inference

The following diagram shows the simplified module interaction during inference:

```mermaid
sequenceDiagram
    participant TEST as test_wan2_1_vace.py
    participant CONFIG as config/dgx.py
    participant DATA as flow_grpo/data.py
    participant PIPELINE as diffusers_patch/wan_vace_pipeline_with_logprob.py
    
    TEST->>CONFIG: Load paths and config
    TEST->>DATA: Initialize DataConfig for test set
    TEST->>PIPELINE: Load base model
    TEST->>PIPELINE: Load LoRA weights
    
    loop For each test prompt
        TEST->>DATA: Get prompt + reference images
        TEST->>PIPELINE: Generate video
        PIPELINE-->>TEST: Generated video
        TEST->>TEST: Save video to output directory
    end
```

Sources: Architecture Diagrams 2, 6

## Detailed Module Documentation

For comprehensive documentation of each module's components, classes, and functions:

- **[flow_grpo Package Overview](#7.1)** - Detailed overview of the main package structure and all modules within `flow_grpo/`
- **[Diffusers Patches](#7.2)** - Documentation of custom diffusers modifications including `WanVacePipelineWithLogProb` and log probability tracking
- **[Face Recognition Components](#7.3)** - Documentation of CurricularFace models including `Backbone_IR`, `Backbone_IR_SE`, and ResNet variants
- **[Utility Modules](#7.4)** - Documentation of utility modules including `EMA`, prompt templates, and helper functions

Sources: Table of contents structure

---

