<!-- source: DeepWiki mcp.deepwiki.com · repo Lightricks/LTX-2 · extra page Training Strategy Configuration · fetched 2026-11-19 -->

# Training Strategy Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-trainer/docs/configuration-reference.md](packages/ltx-trainer/docs/configuration-reference.md)
- [packages/ltx-trainer/src/ltx_trainer/config.py](packages/ltx-trainer/src/ltx_trainer/config.py)
- [packages/ltx-trainer/src/ltx_trainer/quantization.py](packages/ltx-trainer/src/ltx_trainer/quantization.py)
- [packages/ltx-trainer/src/ltx_trainer/trainer.py](packages/ltx-trainer/src/ltx_trainer/trainer.py)

</details>



This document describes the `TrainingStrategyConfig` configuration section, which determines the training approach and data modalities used during model training. Training strategies define how input data is processed, what conditioning signals are applied, and how modalities like audio and video are mapped to training objectives.

## Overview

The training strategy configuration controls the fundamental training paradigm through the `TrainingStrategy` abstract base class and its concrete implementations. LTX-2 includes a **Flexible Training Strategy** framework that allows for nearly any combination of generative and conditioning modes (T2V, I2V, IC-LoRA, Inpainting, A2V, etc.) to be expressed through configuration rather than hardcoded logic.

The strategy determines which data directories are required, how the `ModelInputs` container is populated, how loss is computed, and how metadata is exported to checkpoints.

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:100-107](), [packages/ltx-trainer/docs/configuration-reference.md:13-13]()

## Training Strategy Architecture

The training system uses a Strategy Pattern where the `LtxvTrainer` interacts with a `TrainingStrategy` instance to prepare data for the transformer model. This architecture bridges high-level configuration to the specific data tensors required by the `BasicAVTransformerBlock`.

### Strategy Implementation Flow

Title: Training Strategy Code Architecture
```mermaid
graph TB
    subgraph "Configuration Entities"
        TextToVideoConfig["TextToVideoConfig"]
        VideoToVideoConfig["VideoToVideoConfig"]
        FlexibleConfig["FlexibleStrategyConfig"]
    end
    
    subgraph "Code Entities: Strategy Implementation"
        Base["TrainingStrategy (ABC)"]
        T2V["TextToVideoStrategy"]
        V2V["VideoToVideoStrategy"]
        Flex["FlexibleStrategy"]
        Inputs["ModelInputs (Data Container)"]
    end
    
    subgraph "Modality Mapping (ltx_core)"
        VideoModality["Modality (video)"]
        AudioModality["Modality (audio)"]
    end

    TextToVideoConfig -.-> T2V
    VideoToVideoConfig -.-> V2V
    FlexibleConfig -.-> Flex
    
    T2V --|> Base
    V2V --|> Base
    Flex --|> Base
    
    Flex -- "prepare_training_inputs()" --> Inputs
    Inputs -- "populates" --> VideoModality
    Inputs -- "populates" --> AudioModality
```

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:100-100](), [packages/ltx-trainer/src/ltx_trainer/config.py:7-10]()

## Flexible Training Strategy

The `FlexibleStrategy` is the unified conditioning framework that replaces legacy specific strategies. It uses a `ModalityConfig` for both video and audio to define which parts of the data are generated (contribute to loss) and which act as conditions.

### Modality Configuration (`ModalityConfig`)

Each modality (video/audio) is configured with flags that determine its role in the training loop:

| Flag | Description |
| :--- | :--- |
| `is_generated` | If `True`, this modality contributes to the loss calculation. |
| `is_conditioned` | If `True`, this modality is provided as conditioning to the model. |

### Intrinsic Conditions

Intrinsic conditions allow for complex spatial and temporal manipulation of the training data. These are defined via configuration classes in `ltx_trainer.config`:

*   **`first_frame`**: `FirstFrameConditionConfig`. Conditions the model on the first frame of the sequence (standard I2V). [packages/ltx-trainer/src/ltx_trainer/config.py:36-43]()
*   **`prefix` / `suffix`**: `PrefixConditionConfig` / `SuffixConditionConfig`. Conditions on a temporal segment at the start or end (Video/Audio Extension). [packages/ltx-trainer/src/ltx_trainer/config.py:45-84]()
*   **`spatial_crop`**: `SpatialCropConditionConfig`. Conditions on a spatial sub-region (Outpainting). [packages/ltx-trainer/src/ltx_trainer/config.py:87-94]()
*   **`mask`**: `MaskConditionConfig`. Conditions using a binary mask (Inpainting). [packages/ltx-trainer/src/ltx_trainer/config.py:97-109]()
*   **`reference`**: `ReferenceConditionConfig`. Uses a separate reference latent directory (IC-LoRA). [packages/ltx-trainer/src/ltx_trainer/config.py:112-127]()

**Sources:** [packages/ltx-trainer/src/ltx_trainer/config.py:36-159](), [packages/ltx-trainer/docs/configuration-reference.md:27-42]()

## Text-to-Video Strategy (Legacy)

The `TextToVideoStrategy` implements standard generative training. While being superseded by `FlexibleStrategy`, it is still used for basic T2V and I2V tasks.

### Configuration Parameters (`TextToVideoConfig`)

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `name` | `Literal` | `"text_to_video"` | Unique identifier for the strategy. |
| `first_frame_conditioning_p` | `float` | `0.1` | Probability of conditioning on the first frame (I2V). |
| `with_audio` | `bool` | `false` | Enables joint audio-video training. |

**Sources:** [packages/ltx-trainer/src/ltx_trainer/config.py:9-9](), [packages/ltx-trainer/docs/configuration-reference.md:27-27]()

## Video-to-Video Strategy (IC-LoRA)

The `VideoToVideoStrategy` implements training for Image-Conditioned LoRA (IC-LoRA). This mode concatenates a reference video (e.g., a pose sequence) with the target video in the sequence dimension.

### IC-LoRA Implementation Logic

Title: IC-LoRA Sequence Construction
```mermaid
graph LR
    subgraph "Sequence Construction (VideoToVideoStrategy)"
        RefLatents["Ref Latents (Clean)"]
        TargetLatents["Target Latents (Noised)"]
        Concat["Concatenated Sequence"]
    end
    
    subgraph "Conditioning Logic"
        RefMask["Ref Mask: Timestep 0"]
        TargetMask["Target Mask: Timestep Sigma"]
    end
    
    RefLatents --> Concat
    TargetLatents --> Concat
    RefMask --> Concat
    TargetMask --> Concat
    Concat --> Transformer["LTXModel.forward()"]
```

Key implementation details:
*   **Reference Downscaling**: `ReferenceConditionConfig` allows specifying `downscale_factor` and `temporal_scale_factor`. [packages/ltx-trainer/src/ltx_trainer/config.py:118-119]()
*   **Timesteps**: Reference tokens are typically assigned `timestep = 0`, while target tokens receive sampled `sigmas`.
*   **Loss Masking**: Loss is computed only on the target portion of the sequence, controlled by `is_generated` flags in the flexible framework.

**Sources:** [packages/ltx-trainer/src/ltx_trainer/config.py:112-127](), [packages/ltx-trainer/docs/configuration-reference.md:29-29]()

## Common Logic and Metadata

### Checkpoint Metadata
Strategies export specific metadata into the safetensors file. This ensures that inference pipelines can correctly reconstruct the training environment.
*   **IC-LoRA**: Exports `reference_downscale_factor`, which is critical for the inference pipeline to correctly patchify reference inputs. [packages/ltx-trainer/src/ltx_trainer/config.py:118-118]()
*   **Flexible**: The trainer saves the training configuration as YAML in the output directory to ensure downstream compatibility. [packages/ltx-trainer/src/ltx_trainer/trainer.py:179-179]()

### Quantization and Training
The training strategy interacts with model quantization. The `quantize_model` function in `ltx_trainer.quantization` allows for memory-efficient training by quantizing the transformer block-by-block.

Title: Quantization Data Flow
```mermaid
graph LR
    subgraph "ltx_trainer.quantization"
        QM["quantize_model()"]
        QBW["_quantize_blockwise()"]
        EX["EXCLUDE_PATTERNS"]
    end
    
    subgraph "PyTorch Model"
        TB["transformer_blocks"]
        OTH["other_modules"]
    end

    QM --> QBW
    QBW -- "moves to GPU, quantizes, freezes" --> TB
    QBW -- "skips" --> EX
    QBW -- "handles remaining" --> OTH
```

**Sources:** [packages/ltx-trainer/src/ltx_trainer/quantization.py:52-107](), [packages/ltx-trainer/src/ltx_trainer/quantization.py:22-38]()

## Strategy Parameter Comparison

| Feature | Flexible Strategy | T2V Strategy | V2V (IC-LoRA) |
| :--- | :--- | :--- | :--- |
| **Data Sources** | Dynamic (Config-driven) | `latents`, `audio_latents` | `latents`, `ref_latents` |
| **Conditioning** | Multi-type (Mask/Crop/Ref) | First Frame only | Reference Sequence |
| **Loss Masking** | Token-level mask | All generated | Target tokens only |
| **Primary Use** | All specialized modes | Base T2V / I2V | Video-to-Video |

**Sources:** [packages/ltx-trainer/src/ltx_trainer/config.py:147-159](), [packages/ltx-trainer/docs/configuration-reference.md:25-42]()

---

