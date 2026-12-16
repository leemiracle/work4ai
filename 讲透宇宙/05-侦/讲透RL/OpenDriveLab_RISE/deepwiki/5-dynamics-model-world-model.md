<!-- source: DeepWiki mcp.deepwiki.com · repo OpenDriveLab/RISE · page 5 Dynamics Model (World Model) · fetched 2026-11-13 -->

# Dynamics Model (World Model)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dynamics/dynamics_model/configs/ltx_model/box_1.yaml](dynamics/dynamics_model/configs/ltx_model/box_1.yaml)
- [dynamics/dynamics_model/configs/ltx_model/finetune.yaml](dynamics/dynamics_model/configs/ltx_model/finetune.yaml)
- [dynamics/dynamics_model/configs/ltx_model/infer.yaml](dynamics/dynamics_model/configs/ltx_model/infer.yaml)
- [dynamics/dynamics_model/configs/ltx_model/pretrain.yaml](dynamics/dynamics_model/configs/ltx_model/pretrain.yaml)
- [dynamics/dynamics_model/infer.py](dynamics/dynamics_model/infer.py)
- [dynamics/dynamics_model/main.py](dynamics/dynamics_model/main.py)
- [dynamics/dynamics_model/main_task.py](dynamics/dynamics_model/main_task.py)
- [policy_and_value/policy_online/rlinf/models/embodiment/modules/dynamics_model.py](policy_and_value/policy_online/rlinf/models/embodiment/modules/dynamics_model.py)

</details>



The Dynamics Model in RISE serves as a **World Model**, enabling the system to predict future visual states and robot actions based on current observations and proposed action sequences. Built upon the **LTX-Video** architecture, it leverages a 3D transformer backbone and Flow Matching to perform video-to-video rollouts. These rollouts are critical for online reinforcement learning, allowing the agent to "imagine" outcomes and compute rewards without constant real-world interaction.

### System Overview

The world model is centered around the `LTXVideoTransformer3DModel`, which processes spatio-temporal latents. It takes a history of frames (typically 4 frames) and an action chunk to predict a sequence of future frames (typically 25-50 frames) [dynamics/dynamics_model/configs/ltx_model/finetune.yaml:135-137]().

The following diagram illustrates the high-level data flow from raw observations to predicted world states:

**World Model Data Flow**
```mermaid
graph TD
    subgraph "Input Space"
        OBS["observation.images (v, c, t, h, w)"]
        ACT["Action Tokens (ActionChunk)"]
        TXT["T5 Text Prompt"]
    end

    subgraph "Latent Encoding"
        VAE_ENC["AutoencoderKLLTXVideo (Encoder)"]
        T5_ENC["T5EncoderModel"]
    end

    subgraph "Dynamics Core"
        TRANS["LTXVideoTransformer3DModel"]
        FLOW["FlowMatchEulerDiscreteScheduler"]
    end

    subgraph "Output Space"
        VAE_DEC["AutoencoderKLLTXVideo (Decoder)"]
        PRED_VID["Predicted Video Frames"]
    end

    OBS --> VAE_ENC
    ACT --> TRANS
    TXT --> T5_ENC
    VAE_ENC --> TRANS
    T5_ENC --> TRANS
    TRANS --> FLOW
    FLOW --> VAE_DEC
    VAE_DEC --> PRED_VID
```
**Sources:** [dynamics/dynamics_model/configs/ltx_model/pretrain.yaml:21-32](), [dynamics/dynamics_model/infer.py:55-120]()

---

### Component Relationships

The world model is not a single model but a pipeline of integrated components managed by the `CustomPipeline` class [dynamics/dynamics_model/infer.py:116-118]().

| Component | Code Entity | Role |
| :--- | :--- | :--- |
| **Backbone** | `LTXVideoTransformer3DModel` | 3D Transformer that predicts noise/velocity for flow matching [dynamics/dynamics_model/configs/ltx_model/pretrain.yaml:27](). |
| **Encoder/Decoder** | `AutoencoderKLLTXVideo` | Compresses video into spatio-temporal latents and decodes them back to pixels [dynamics/dynamics_model/configs/ltx_model/pretrain.yaml:25](). |
| **Action Expert** | `action_expert` config | An optional specialized branch within the transformer to process robot joint states or actions [dynamics/dynamics_model/configs/ltx_model/pretrain.yaml:121-124](). |
| **Scheduler** | `FlowMatchEulerDiscreteScheduler` | Manages the ODE solver for Flow Matching during inference [dynamics/dynamics_model/configs/ltx_model/pretrain.yaml:29](). |
| **Conditioning** | `T5EncoderModel` | Provides text-based semantic conditioning for the video generation [dynamics/dynamics_model/configs/ltx_model/pretrain.yaml:23](). |

---

### Core Subsystems

#### [Dynamics Model Architecture](#5.1)
The architecture utilizes spatio-temporal patching and Rotary Positional Embeddings (RoPE). It is designed to handle multi-view camera inputs (e.g., `head_rgb`, `left_wrist_rgb`, `right_wrist_rgb`) by stacking them into a single tensor for the transformer [dynamics/dynamics_model/configs/ltx_model/pretrain.yaml:135](). For details, see [Dynamics Model Architecture](#5.1).

#### [Dynamics Model Training](#5.2)
Training is split into pre-training on large-scale robotic datasets and fine-tuning on task-specific data. The process uses the `Trainer` class found in `runner/` scripts, utilizing **DeepSpeed Stage 2** and **BFloat16** precision for efficiency [dynamics/dynamics_model/configs/ltx_model/finetune.yaml:170-180](). The objective is a Flow Matching loss on the video latents. For details, see [Dynamics Model Training](#5.2).

#### [Dynamics Model Inference and Integration](#5.3)
In production, the `DynamicsModel` class wraps the complex `CustomPipeline` to provide a simplified `infer()` interface for the RL actor [policy_and_value/policy_online/rlinf/models/embodiment/modules/dynamics_model.py:24-29](). It normalizes actions using pre-computed statistics (`NORM_SET`) before passing them to the diffusion core [dynamics/dynamics_model/infer.py:174-190](). For details, see [Dynamics Model Inference and Integration](#5.3).

**Code Entity Mapping**
```mermaid
graph LR
    subgraph "Code Entrypoints"
        M["main.py / main_task.py"]
        INF["infer.py"]
    end

    subgraph "Core Classes"
        TR["Trainer (runner/finetune_trainer.py)"]
        DM["DynamicsModel (modules/dynamics_model.py)"]
        CP["CustomPipeline (models/pipeline/custom_pipeline.py)"]
    end

    subgraph "Configuration"
        CFG["finetune.yaml / pretrain.yaml"]
    end

    M --> TR
    INF --> CP
    DM --> CP
    CFG -.-> TR
    CFG -.-> CP
```
**Sources:** [dynamics/dynamics_model/main.py:27-38](), [policy_and_value/policy_online/rlinf/models/embodiment/modules/dynamics_model.py:129-135]()

---
**Sources:**
- [dynamics/dynamics_model/configs/ltx_model/pretrain.yaml:1-182]()
- [dynamics/dynamics_model/configs/ltx_model/finetune.yaml:1-181]()
- [dynamics/dynamics_model/infer.py:1-200]()
- [policy_and_value/policy_online/rlinf/models/embodiment/modules/dynamics_model.py:1-186]()
- [dynamics/dynamics_model/main.py:1-45]()

---

