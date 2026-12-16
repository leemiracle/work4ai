<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/DiffSynth-Studio · page 19 MOVA Audio-Video Generation · fetched 2026-11-19 -->

# MOVA Audio-Video Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diffsynth/models/anima_dit.py](diffsynth/models/anima_dit.py)
- [diffsynth/models/flux2_dit.py](diffsynth/models/flux2_dit.py)
- [diffsynth/models/flux_dit.py](diffsynth/models/flux_dit.py)
- [diffsynth/pipelines/anima_image.py](diffsynth/pipelines/anima_image.py)
- [diffsynth/pipelines/flux2_image.py](diffsynth/pipelines/flux2_image.py)
- [diffsynth/pipelines/flux_image.py](diffsynth/pipelines/flux_image.py)
- [diffsynth/pipelines/mova_audio_video.py](diffsynth/pipelines/mova_audio_video.py)

</details>



MOVA is a joint audio-video generation model designed for high-quality image-to-audio-video tasks. It utilizes a dual-tower architecture that synchronizes video and audio generation through cross-modal conditioning. In DiffSynth-Studio, MOVA is implemented via the `MovaAudioVideoPipeline`, which integrates components from the WAN video family with specialized audio DiT and VAE models.

## Pipeline Architecture

The `MovaAudioVideoPipeline` coordinates the interaction between text, image, video, and audio components. It uses a dual-tower approach where a video DiT (based on `WanModel`) and an audio DiT (`MovaAudioDit`) are bridged by a `DualTowerConditionalBridge` [diffsynth/pipelines/mova_audio_video.py:25-40]().

The pipeline follows the `BasePipeline` pattern, utilizing `PipelineUnit` objects to handle discrete stages of the generation process, such as prompt embedding, noise initialization, and VAE encoding for both visual and auditory latents [diffsynth/pipelines/mova_audio_video.py:45-53]().

### Component Interaction Diagram

This diagram illustrates how the pipeline orchestrates different code entities to perform joint generation.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        PROMPT["prompt (str)"]
        IMAGE["input_image (PIL.Image)"]
    end

    subgraph "MovaAudioVideoPipeline [diffsynth/pipelines/mova_audio_video.py]"
        UNIT_PE["MovaAudioVideoUnit_PromptEmbedder"]
        UNIT_VE["MovaAudioVideoUnit_ImageEmbedderVAE"]
        UNIT_NI["MovaAudioVideoUnit_NoiseInitializer"]
        MODEL_FN["model_fn_mova_audio_video"]
    end

    subgraph "CodeEntitySpace"
        TEXT_ENC["WanTextEncoder [diffsynth/models/wan_video_text_encoder.py]"]
        VIDEO_VAE["WanVideoVAE [diffsynth/models/wan_video_vae.py]"]
        VIDEO_DIT["WanModel [diffsynth/models/wan_video_dit.py]"]
        AUDIO_DIT["MovaAudioDit [diffsynth/models/mova_audio_dit.py]"]
        BRIDGE["DualTowerConditionalBridge [diffsynth/models/mova_dual_tower_bridge.py]"]
        AUDIO_VAE["DacVAE [diffsynth/models/mova_audio_vae.py]"]
    end

    PROMPT --> UNIT_PE
    UNIT_PE --> TEXT_ENC
    IMAGE --> UNIT_VE
    UNIT_VE --> VIDEO_VAE
    UNIT_NI --> MODEL_FN
    
    MODEL_FN --> VIDEO_DIT
    MODEL_FN --> AUDIO_DIT
    MODEL_FN --> BRIDGE
    
    VIDEO_DIT --> VIDEO_VAE
    AUDIO_DIT --> AUDIO_VAE
```
**Sources:** [diffsynth/pipelines/mova_audio_video.py:25-56](), [diffsynth/pipelines/mova_audio_video.py:115-147]()

For details on the pipeline orchestration and unit flow, see [MovaAudioVideoPipeline Architecture](#19.1).

## MOVA Model Components

The MOVA architecture relies on several specialized components to maintain synchronization between the two modalities:

*   **Dual-Tower DiT**: The video tower typically uses two versions of `WanModel` (a high-noise model `video_dit` and a low-noise model `video_dit2`) [diffsynth/pipelines/mova_audio_video.py:35-36](). The audio tower uses `MovaAudioDit`, which processes audio latents [diffsynth/pipelines/mova_audio_video.py:19]().
*   **Cross-Modal Bridge**: The `DualTowerConditionalBridge` acts as the connective tissue, allowing the video features to condition the audio generation (and vice versa) through attention mechanisms [diffsynth/pipelines/mova_audio_video.py:21]().
*   **Audio VAE**: MOVA uses `DacVAE` for encoding and decoding audio waveforms into the latent space required by the DiT [diffsynth/pipelines/mova_audio_video.py:20]().

### Dual-Tower Logic Flow

The following diagram maps the execution flow within the iteration loop of the pipeline, showing how `model_fn_mova_audio_video` bridges the modalities.

```mermaid
graph LR
    subgraph "DenoisingLoop [diffsynth/pipelines/mova_audio_video.py]"
        M_FN["model_fn_mova_audio_video"]
    end

    subgraph "ModelExecution"
        DIT_F["WanModel.forward [diffsynth/models/wan_video_dit.py]"]
        ADIT_F["MovaAudioDit.forward [diffsynth/models/mova_audio_dit.py]"]
        BRIDGE_F["DualTowerConditionalBridge.forward [diffsynth/models/mova_dual_tower_bridge.py]"]
    end

    M_FN --> DIT_F
    M_FN --> ADIT_F
    M_FN --> BRIDGE_F

    DIT_F -- "Video Features" --> BRIDGE_F
    ADIT_F -- "Audio Features" --> BRIDGE_F
    BRIDGE_F -- "Cross-Conditioning" --> DIT_F
    BRIDGE_F -- "Cross-Conditioning" --> ADIT_F
```
**Sources:** [diffsynth/pipelines/mova_audio_video.py:42-44](), [diffsynth/pipelines/mova_audio_video.py:85-95](), [diffsynth/pipelines/mova_audio_video.py:172-180]()

For details on the internal attention mechanisms and embedding logic, see [MOVA Model Components](#19.2).

## Performance and Scalability

MOVA supports advanced performance optimizations within the DiffSynth-Studio framework:
*   **Unified Sequence Parallel (USP)**: The pipeline can distribute the DiT computation across multiple GPUs using the `enable_usp` method, which monkey-patches the attention layers of `video_dit`, `audio_dit`, and `video_dit2` with `usp_attn_forward` [diffsynth/pipelines/mova_audio_video.py:57-62]().
*   **VRAM Management**: Integrated with the `BasePipeline` VRAM management system, allowing it to run on hardware with limited memory by offloading models [diffsynth/pipelines/mova_audio_video.py:111]().
*   **Precision and Device Support**: The pipeline supports `torch.bfloat16` by default and utilizes `get_device_type()` to automatically select the optimal hardware backend (CUDA, NPU, etc.) [diffsynth/pipelines/mova_audio_video.py:27-31]().

**Sources:** [diffsynth/pipelines/mova_audio_video.py:11-12](), [diffsynth/pipelines/mova_audio_video.py:57-62](), [diffsynth/pipelines/mova_audio_video.py:111]()

---

