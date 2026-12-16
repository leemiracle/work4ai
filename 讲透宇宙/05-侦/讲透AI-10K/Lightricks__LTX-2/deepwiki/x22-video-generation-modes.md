<!-- source: DeepWiki mcp.deepwiki.com · repo Lightricks/LTX-2 · extra page Video Generation Modes · fetched 2026-11-19 -->

# Video Generation Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-trainer/docs/configuration-reference.md](packages/ltx-trainer/docs/configuration-reference.md)
- [packages/ltx-trainer/src/ltx_trainer/config.py](packages/ltx-trainer/src/ltx_trainer/config.py)
- [packages/ltx-trainer/src/ltx_trainer/quantization.py](packages/ltx-trainer/src/ltx_trainer/quantization.py)
- [packages/ltx-trainer/src/ltx_trainer/trainer.py](packages/ltx-trainer/src/ltx_trainer/trainer.py)

</details>



## Purpose and Scope

This page documents the various video generation and transformation modes supported by the LTX-2 training system. These modes are implemented through a unified **Flexible Training Strategy** framework that handles Text-to-Video (T2V), Image-to-Video (I2V), Video Extension, Inpainting, Outpainting, and Video-to-Video (V2V) IC-LoRA.

The core logic resides in `TrainingStrategy` subclasses which prepare multimodal inputs, apply noise according to flow matching principles, and manage conditioning masks to determine which parts of the sequence are generated and which act as context. [packages/ltx-trainer/src/ltx_trainer/training_strategies/base_strategy.py:53-72]()

## Flexible Strategy Conditions

LTX-2 replaces legacy fixed strategies with a `FlexibleStrategy` that uses a list of `IntrinsicConditionBase` objects. These define the relationship between input latents and the diffusion process via configuration rather than code changes. [packages/ltx-trainer/src/ltx_trainer/training_strategies/flexible.py:10-30]()

| Condition Type | Configuration Class | Role in Generation |
| :--- | :--- | :--- |
| `first_frame` | `FirstFrameConditionConfig` | Provides a starting frame for I2V. Targets `latent_idx=0`. [packages/ltx-trainer/src/ltx_trainer/config.py:36-43]() |
| `prefix` | `PrefixConditionConfig` | Conditioning on the beginning (temporal extension). [packages/ltx-trainer/src/ltx_trainer/config.py:45-64]() |
| `suffix` | `SuffixConditionConfig` | Conditioning on the end (backward extension). [packages/ltx-trainer/src/ltx_trainer/config.py:66-85]() |
| `mask` | `MaskConditionConfig` | Binary spatial/temporal mask for Inpainting. [packages/ltx-trainer/src/ltx_trainer/config.py:97-110]() |
| `spatial_crop` | `SpatialCropConditionConfig` | Spatial conditioning for Outpainting/Resizing. [packages/ltx-trainer/src/ltx_trainer/config.py:87-95]() |
| `reference` | `ReferenceConditionConfig` | IC-LoRA style concatenation of reference latents. [packages/ltx-trainer/src/ltx_trainer/config.py:112-127]() |

Sources: [packages/ltx-trainer/src/ltx_trainer/config.py:36-127](), [packages/ltx-trainer/src/ltx_trainer/training_strategies/flexible.py:76-115]()

## Training Mode Architectures

### 1. Text-to-Video (T2V) & Image-to-Video (I2V)

The `TextToVideoStrategy` handles standard generation. In T2V mode, the entire video is noised. In I2V mode, the `first_frame_conditioning_p` (default 0.1) determines how often the first frame is kept clean to serve as a condition. [packages/ltx-trainer/src/ltx_trainer/training_strategies/text_to_video.py:26-36]()

**Data Flow for I2V:**
1. **Patchification**: Video latents `[B, C, F, H, W]` are converted to sequence tokens `[B, seq, C]` using `_video_patchifier.patchify`. [packages/ltx-trainer/src/ltx_trainer/training_strategies/text_to_video.py:94-95]()
2. **Masking**: A `video_conditioning_mask` is created where the first frame's tokens are set to `True` based on `first_frame_conditioning_p`. [packages/ltx-trainer/src/ltx_trainer/training_strategies/text_to_video.py:116-123]()
3. **Noising**: Noise is sampled. For tokens where the mask is `True`, the clean latents are preserved via `torch.where`. [packages/ltx-trainer/src/ltx_trainer/training_strategies/text_to_video.py:133-135]()
4. **Targeting**: Velocity targets are computed as `noise - target_latents`, and loss is only computed on the non-conditioning (noisy) tokens using `video_loss_mask`. [packages/ltx-trainer/src/ltx_trainer/training_strategies/text_to_video.py:138-165]()

### 2. Video-to-Video (IC-LoRA)

The `VideoToVideoStrategy` (and `FlexibleStrategy` with `reference` type) implements IC-LoRA, where a reference video provides structural guidance. The reference is concatenated to the target sequence in the latent space. [packages/ltx-trainer/src/ltx_trainer/training_strategies/video_to_video.py:73-100]()

**IC-LoRA Input Preparation:**

```mermaid
graph TD
    subgraph "Input_Data_Space"
        Target["Target Latents [B, C, F, H, W]"]
        Ref["Reference Latents [B, C, F, H, W]"]
    end

    subgraph "LTX_Trainer_Logic"
        Patchify["VideoLatentPatchifier.patchify"]
        Noise["Sample Noise & Sigmas"]
        ApplyNoise["Noisy Target = (1-sigma)*Target + sigma*Noise"]
        Concat["torch.cat([Ref_Latents, Noisy_Target])"]
    end

    subgraph "Position_Encoding"
        PosRef["_get_video_positions(Ref)"]
        PosTarget["_get_video_positions(Target)"]
        ConcatPos["torch.cat([PosRef, PosTarget])"]
    end

    Target --> Patchify
    Ref --> Patchify
    Patchify --> ApplyNoise
    Noise --> ApplyNoise
    Patchify --> Concat
    ApplyNoise --> Concat
    PosRef --> ConcatPos
    PosTarget --> ConcatPos
    
    Concat --> Transformer["BasicAVTransformerBlock"]
    ConcatPos --> Transformer
```

**Key Implementation Details:**
- **Downscale Factor**: The strategy infers the resolution ratio between reference and target latents via `_infer_reference_downscale_factor`. [packages/ltx-trainer/src/ltx_trainer/training_strategies/video_to_video.py:96-101]()
- **Timesteps**: Reference tokens are assigned `sigma=0` (clean) via `_create_per_token_timesteps`, while target tokens receive sampled sigmas. [packages/ltx-trainer/src/ltx_trainer/training_strategies/video_to_video.py:139-173]()

Sources: [packages/ltx-trainer/src/ltx_trainer/training_strategies/video_to_video.py:73-189](), [packages/ltx-trainer/src/ltx_trainer/training_strategies/base_strategy.py:53-66]()

## Configuration and Implementation Mapping

Training modes are activated by YAML configuration files that specify the `training_strategy`.

| Mode | Example Config | Strategy Class | Key Config Field |
| :--- | :--- | :--- | :--- |
| **T2V / I2V** | `t2v_lora.yaml` | `TextToVideoStrategy` | `first_frame_conditioning_p` |
| **V2V (IC-LoRA)** | `v2v_ic_lora.yaml` | `VideoToVideoStrategy` | `reference_latents_dir` |
| **Extension** | `video_extend_lora.yaml`| `FlexibleStrategy` | `conditions: [{type: 'prefix'}]` |
| **Inpainting** | `video_inpainting.yaml` | `FlexibleStrategy` | `conditions: [{type: 'mask'}]` |
| **Outpainting** | `video_outpainting.yaml`| `FlexibleStrategy` | `conditions: [{type: 'spatial_crop'}]` |

Sources: [packages/ltx-trainer/docs/configuration-reference.md:27-42](), [packages/ltx-trainer/src/ltx_trainer/config.py:147-159]()

### Modality Representation in Code

The system uses a `Modality` dataclass to encapsulate the state of video and audio streams. This bridges the gap between raw latents and the attention mechanism.

```mermaid
classDiagram
    class Modality {
        +bool enabled
        +Tensor latent
        +Tensor sigma
        +Tensor timesteps
        +Tensor positions
        +Tensor context
        +Tensor context_mask
    }
    class ModelInputs {
        +Modality video
        +Modality audio
        +Tensor video_targets
        +Tensor audio_targets
        +Tensor video_loss_mask
        +Tensor audio_loss_mask
    }
    class TrainingStrategy {
        <<abstract>>
        +prepare_training_inputs() ModelInputs
        +compute_loss() Tensor
    }
    class FlexibleStrategy {
        +conditions List[IntrinsicConditionBase]
        +prepare_training_inputs() ModelInputs
    }
    TrainingStrategy <|-- TextToVideoStrategy
    TrainingStrategy <|-- VideoToVideoStrategy
    TrainingStrategy <|-- FlexibleStrategy
    ModelInputs *-- Modality
```

Sources: [packages/ltx-trainer/src/ltx_trainer/training_strategies/base_strategy.py:53-68](), [packages/ltx-trainer/src/ltx_trainer/training_strategies/flexible.py:33-50]()

## Position Embedding Logic

Correct temporal and spatial positioning is critical for modes like Video Extension or IC-LoRA. The `TrainingStrategy` uses `_get_video_positions` to generate coordinates.

1. **Patch Grid**: Uses `VideoLatentPatchifier.get_patch_grid_bounds` to get raw indices. [packages/ltx-trainer/src/ltx_trainer/training_strategies/base_strategy.py:149-158]()
2. **Pixel Mapping**: Converts latent coordinates to pixel space using `get_pixel_coords` with `causal_fix=True`. [packages/ltx-trainer/src/ltx_trainer/training_strategies/base_strategy.py:161-165]()
3. **Temporal Scaling**: The temporal dimension is scaled by `1/fps` to ensure the model understands the physical time elapsed between frames. [packages/ltx-trainer/src/ltx_trainer/training_strategies/base_strategy.py:168]()

Sources: [packages/ltx-trainer/src/ltx_trainer/training_strategies/base_strategy.py:129-170](), [packages/ltx-trainer/src/ltx_trainer/training_strategies/flexible.py:160-185]()

---

