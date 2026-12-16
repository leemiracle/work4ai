<!-- source: DeepWiki mcp.deepwiki.com · repo Lightricks/LTX-2 · extra page Audio and Cross-Modal Modes · fetched 2026-11-19 -->

# Audio and Cross-Modal Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-trainer/docs/configuration-reference.md](packages/ltx-trainer/docs/configuration-reference.md)
- [packages/ltx-trainer/src/ltx_trainer/config.py](packages/ltx-trainer/src/ltx_trainer/config.py)
- [packages/ltx-trainer/src/ltx_trainer/quantization.py](packages/ltx-trainer/src/ltx_trainer/quantization.py)
- [packages/ltx-trainer/src/ltx_trainer/trainer.py](packages/ltx-trainer/src/ltx_trainer/trainer.py)

</details>



## Purpose and Scope

This page documents the audio and cross-modal training capabilities of LTX-2. It covers Text-to-Audio (T2A), Audio-to-Video (A2V), Video-to-Audio (V2A/Foley), and complex joint transformations like AV2AV. The system uses a unified "flexible training strategy" where modality-specific flags and condition types determine the training objective and information flow.

For standard video-only generation, see [Video Generation Modes](5.5.1). For details on the underlying conditioning framework, see [Flexible Training Strategy](5.8).

## Overview of Multi-Modal Modes

LTX-2 supports training across two primary streams: Video and Audio. The training behavior is governed by `is_generated` flags within the `TrainingStrategyConfig` [packages/ltx-trainer/src/ltx_trainer/training_strategies/base_strategy.py:53-66]().

*   **is_generated: true**: The modality contributes to the training loss. The model attempts to predict these latents using the flow-matching objective.
*   **is_generated: false**: The modality acts as a condition. It is provided to the transformer (often with noise) but does not contribute to the loss.

### Supported Training Modes

| Mode | Generated | Conditioned | Use Case |
| :--- | :--- | :--- | :--- |
| **T2A** | Audio | Text | Generate audio from text prompts. |
| **A2V** | Video | Audio, Text | Drive video generation using an audio track. |
| **V2A (Foley)** | Audio | Video, Text | Generate sound effects/sync for existing video. |
| **Audio Ext.** | Audio | Audio (Prefix) | Extend an audio clip forward in time. |
| **A2A IC-LoRA** | Audio | Audio (Ref) | Audio-to-audio style or content transfer. |
| **AV2AV** | Video, Audio | Video/Audio (Ref) | Full multimodal transformation. |

Sources: [packages/ltx-trainer/src/ltx_trainer/training_strategies/base_strategy.py:53-66](), [packages/ltx-trainer/src/ltx_trainer/training_strategies/base_strategy.py:103-118](), [packages/ltx-trainer/docs/configuration-reference.md:30-41]()

## Architecture and Data Flow

The `LtxvTrainer` prepares `ModelInputs` containing `Modality` objects for both video and audio [packages/ltx-trainer/src/ltx_trainer/training_strategies/base_strategy.py:53-66](). These objects encapsulate latents, position embeddings, and attention masks.

### Cross-Modal Entity Mapping

The following diagram bridges the high-level multimodal concepts to the specific code entities in `ltx-trainer` and `ltx-core`.

```mermaid
graph TD
    subgraph "Data Preparation"
        A["Audio Latents"] --> AP["AudioPatchifier.patchify()"]
        V["Video Latents"] --> VP["VideoLatentPatchifier.patchify()"]
    end

    subgraph "Training Strategy (Flexible)"
        AP --> TS["TrainingStrategy.prepare_training_inputs()"]
        VP --> TS
        TS --> MI["ModelInputs (dataclass)"]
    end

    subgraph "Transformer Logic"
        MI --> AM["Modality (Audio)"]
        MI --> VM["Modality (Video)"]
        AM --> LB["BasicAVTransformerBlock"]
        VM --> LB
    end

    subgraph "Loss Computation"
        LB --> APRED["audio_pred"]
        LB --> VPRED["video_pred"]
        APRED --> LC["TrainingStrategy.compute_loss()"]
        VPRED --> LC
        MI --> LC
    end
```

**Title:** Multimodal Data Flow to Code Entities

Sources: [packages/ltx-trainer/src/ltx_trainer/training_strategies/base_strategy.py:53-118](), [packages/ltx-trainer/src/ltx_trainer/training_strategies/base_strategy.py:80-81]()

## Audio Training Configuration

### Target Modules for LoRA

When training audio or cross-modal tasks, it is critical to target the correct attention blocks. The LTX-2 transformer uses separate modules for different streams.

*   **Audio Self-Attention**: `audio_attn1`.
*   **Audio Cross-Attention (Text)**: `audio_attn2`.
*   **Audio-Video Cross-Attention**: `av_attn` and `va_attn`.

For Foley (V2A) or A2V, you should include `av_attn` and `va_attn` in your `target_modules` in the `LoraConfig` [packages/ltx-trainer/docs/configuration-reference.md:136-141]() to allow the modalities to communicate effectively across streams.

### Quantization and Memory

Audio training supports the same quantization options as video training via `optimum-quanto` [packages/ltx-trainer/src/ltx_trainer/quantization.py:52-70]().
*   **Excluded Modules**: Audio-specific projection layers like `audio_patchify_proj`, `audio_proj_out`, and `audio_caption_projection` are explicitly excluded from quantization via `SKIP_ROOT_MODULES` [packages/ltx-trainer/src/ltx_trainer/quantization.py:43-49]() and `EXCLUDE_PATTERNS` [packages/ltx-trainer/src/ltx_trainer/quantization.py:22-38]() to maintain high-fidelity audio reconstruction.

Sources: [packages/ltx-trainer/src/ltx_trainer/training_strategies/base_strategy.py:53-66](), [packages/ltx-trainer/src/ltx_trainer/quantization.py:22-49]()

## Implementation Details

### Audio Position Embeddings

The `TrainingStrategy` generates audio position embeddings using `AudioPatchifier`. Unlike video which uses 3D coordinates (T, H, W) [packages/ltx-trainer/src/ltx_trainer/training_strategies/base_strategy.py:129-170](), audio uses a 1D temporal coordinate scaled by the number of mel bins (fixed at 16) [packages/ltx-trainer/src/ltx_trainer/training_strategies/base_strategy.py:172-195]().

```python
# packages/ltx-trainer/src/ltx_trainer/training_strategies/base_strategy.py:172-195
def _get_audio_positions(
    self,
    num_time_steps: int,
    batch_size: int,
    device: torch.device,
) -> Tensor:
    mel_bins = 16

    return self._audio_patchifier.get_patch_grid_bounds(
        output_shape=AudioLatentShape(
            frames=num_time_steps,
            mel_bins=mel_bins,
            batch=batch_size,
            channels=8,
        ),
        device=device,
    )
```

### Loss Computation

The loss is computed independently for each modality and then combined. The `ModelInputs` object contains `video_loss_mask` and `audio_loss_mask` which ensure the loss is only calculated for tokens that were "generated" (noisy) and not "conditioned" (clean/masked) [packages/ltx-trainer/src/ltx_trainer/training_strategies/base_strategy.py:63-65]().

```mermaid
graph LR
    Pred["Model Predictions"] --> Split["Split Video/Audio"]
    Split --> VLoss["Video MSE Loss"]
    Split --> ALoss["Audio MSE Loss"]
    VLoss --> VMask["Apply video_loss_mask"]
    ALoss --> AMask["Apply audio_loss_mask"]
    VMask --> Combine["Sum Losses"]
    AMask --> Combine
```

**Title:** Multimodal Loss Masking Logic

Sources: [packages/ltx-trainer/src/ltx_trainer/training_strategies/base_strategy.py:53-118](), [packages/ltx-trainer/src/ltx_trainer/training_strategies/base_strategy.py:172-205]()

### Validation and Conditioning

The trainer supports specialized validation conditions for audio and cross-modal modes via `ValidationCondition` configs [packages/ltx-trainer/src/ltx_trainer/config.py:147-159]():

*   **PrefixConditionConfig**: Used for audio extension by specifying an `audio` path and `duration` [packages/ltx-trainer/src/ltx_trainer/config.py:45-57]().
*   **VideoToAudioConditionConfig**: Specifically for Foley (V2A), where a frozen video is provided to influence audio generation [packages/ltx-trainer/src/ltx_trainer/config.py:129-136]().
*   **AudioToVideoConditionConfig**: Specifically for A2V, where a frozen audio track drives video generation [packages/ltx-trainer/src/ltx_trainer/config.py:138-145]().

Sources: [packages/ltx-trainer/src/ltx_trainer/config.py:45-159](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:109-118]()

---

