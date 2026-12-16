<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/DiffSynth-Studio · page 12 JoyAI-Image Generation · fetched 2026-11-19 -->

# JoyAI-Image Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diffsynth/diffusion/parsers.py](diffsynth/diffusion/parsers.py)
- [examples/ace_step/model_training/train.py](examples/ace_step/model_training/train.py)
- [examples/anima/model_training/train.py](examples/anima/model_training/train.py)
- [examples/ernie_image/model_training/train.py](examples/ernie_image/model_training/train.py)
- [examples/flux2/model_training/train.py](examples/flux2/model_training/train.py)
- [examples/hidream_o1_image/model_training/train.py](examples/hidream_o1_image/model_training/train.py)
- [examples/joyai_image/model_training/train.py](examples/joyai_image/model_training/train.py)
- [examples/ltx2/model_training/train.py](examples/ltx2/model_training/train.py)
- [examples/mova/model_training/train.py](examples/mova/model_training/train.py)

</details>



JoyAI-Image is a unified multi-modal foundation model open-sourced by JD.com, supporting image understanding, text-to-image generation, and instruction-guided image editing. Within DiffSynth-Studio, the JoyAI-Image implementation leverages a Diffusion Transformer (DiT) architecture combined with a specialized text encoder and VAE backend to achieve high-fidelity synthesis and precise editing capabilities.

### System Overview

The JoyAI-Image system in DiffSynth-Studio is composed of several key entities that bridge the gap between natural language instructions and pixel-space generation.

| Component | Code Entity | Description |
|---|---|---|
| **Pipeline** | `JoyAIImagePipeline` | Orchestrates the denoising process and model management [examples/joyai_image/model_training/train.py:30-31](). |
| **Training Module** | `JoyAIImageTrainingModule` | Handles training logic, loss calculation, and model state management [examples/joyai_image/model_training/train.py:9-25](). |
| **Text Encoder** | `JoyAIImageTextEncoder` | A Qwen3-based encoder for multi-modal prompt processing [examples/joyai_image/model_training/train.py:29-30](). |
| **VAE** | `WanVideoVAE` | Used for encoding images to latents and decoding them back to pixel space [examples/joyai_image/model_training/train.py:108-109](). |
| **Loss Function** | `FlowMatchSFTLoss` | Implements supervised fine-tuning loss using flow-matching [examples/joyai_image/model_training/train.py:50-51](). |

### Architectural Mapping

The following diagram illustrates how the natural language space (prompts and instructions) interacts with the code entities during the generation and training process.

**JoyAI-Image Entity Flow**
```mermaid
graph TD
    subgraph "Natural Language & Input Space"
        Prompt["User Prompt/Instruction"]
        InputImg["Input Image (Editing/SFT)"]
    end

    subgraph "Code Entity Space (DiffSynth-Studio)"
        TrainingModule["JoyAIImageTrainingModule"]
        Pipeline["JoyAIImagePipeline"]
        Dataset["UnifiedDataset"]
        UnitRunner["PipelineUnitRunner"]
        Loss["FlowMatchSFTLoss"]
    end

    Prompt --> Dataset
    InputImg --> Dataset
    Dataset --> TrainingModule
    TrainingModule --> Pipeline
    Pipeline --> UnitRunner
    UnitRunner --> Loss
    Loss --> FinalGradient["Gradient Update"]
```
Sources: [examples/joyai_image/model_training/train.py:9-147](), [diffsynth/diffusion/parsers.py:84-87]()

### JoyAIImagePipeline Architecture

The `JoyAIImagePipeline` manages the lifecycle of a generation task. It utilizes a `PipelineUnit` system to modularize preprocessing steps such as prompt embedding and noise initialization. The pipeline is initialized via `from_pretrained`, which configures the `WanVideoVAE` backend and the `JoyAIImageTextEncoder` [examples/joyai_image/model_training/train.py:30-31]().

For memory efficiency, the pipeline integrates with DiffSynth-Studio's VRAM management system. During training, it supports `use_gradient_checkpointing` and `use_gradient_checkpointing_offload` to reduce memory overhead when processing high-resolution images [examples/joyai_image/model_training/train.py:67-68]().

For details, see [JoyAIImagePipeline Architecture](#12.1).

### JoyAI-Image Training

The framework supports both full parameter training and LoRA (Low-Rank Adaptation) for JoyAI-Image models through the `JoyAIImageTrainingModule`. The training process is supervised by the `FlowMatchSFTLoss` which operates on shared, positive, and negative inputs [examples/joyai_image/model_training/train.py:50-51]().

**Training Component Interaction**
```mermaid
graph LR
    subgraph "Data Handling"
        UD["UnifiedDataset"]
        OP["default_image_operator"]
    end

    subgraph "Training Logic"
        TM["JoyAIImageTrainingModule"]
        ACC["accelerate.Accelerator"]
    end

    subgraph "Optimization"
        FML["FlowMatchSFTLoss"]
        LOG["ModelLogger"]
    end

    UD --> OP
    OP --> TM
    TM --> FML
    FML --> ACC
    ACC --> LOG
```
Sources: [examples/joyai_image/model_training/train.py:98-111](), [examples/joyai_image/model_training/train.py:133-141](), [examples/joyai_image/model_training/train.py:147-147]()

Key training features include:
* **Task Management**: Supports `sft` (Supervised Fine-Tuning) and `data_process` tasks [examples/joyai_image/model_training/train.py:142-146]().
* **LoRA Integration**: Configurable rank, target modules (e.g., attention layers), and alpha through `add_lora_config` [diffsynth/diffusion/parsers.py:50-57]().
* **Dynamic Resolution**: The `UnifiedDataset` handles image resizing and cropping with specific division factors (16 for JoyAI-Image) to ensure compatibility with the DiT's patch size [examples/joyai_image/model_training/train.py:103-110]().

For details, see [JoyAI-Image Training](#12.2).

### Summary of Training and Inference Parameters

The system utilizes several configuration parameters to balance performance and quality:
* `cfg_scale`: Used during inference to control prompt adherence (defaulted to 1 during training forward passes) [examples/joyai_image/model_training/train.py:65-65]().
* `max_pixels`: Limits the resolution for dynamic resolution training (default 1024*1024) [diffsynth/diffusion/parsers.py:15-15]().
* `gradient_accumulation_steps`: Helps simulate larger batch sizes on limited hardware [examples/joyai_image/model_training/train.py:95-95]().
* `fp8_models`: Optional precision reduction for models to save VRAM [examples/joyai_image/model_training/train.py:20-20]().

Sources: [examples/joyai_image/model_training/train.py:54-71](), [diffsynth/diffusion/parsers.py:12-32]()

---

