<!-- source: DeepWiki mcp.deepwiki.com · repo Lightricks/LTX-2 · extra page Validation Configuration · fetched 2026-11-19 -->

# Validation Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-trainer/src/ltx_trainer/validation_runner.py](packages/ltx-trainer/src/ltx_trainer/validation_runner.py)

</details>



This document describes the validation configuration system in the LTX-2 trainer. Validation configuration controls how the trainer generates sample videos and audio during training to monitor model quality and progress. This includes specifying validation prompts, inference parameters, and quality monitoring settings.

For information about the overall configuration system structure, see [Configuration System](#5.3). For details on the training loop that executes validation, see [Training Loop Architecture](#5.4.1). For the validation sampling implementation, see [Validation Sampling](#5.4.4).

## Purpose and Scope

The `ValidationConfig` class defines parameters for periodic video generation during training. Validation runs execute at configurable intervals, generating videos from fixed prompts to provide visual feedback on training progress. The configuration controls all aspects of the generation process including text conditioning, guidance mechanisms (CFG and STG), video dimensions, and audio generation.

**Sources:** [packages/ltx-trainer/src/ltx_trainer/config.py:248-289](), [packages/ltx-trainer/src/ltx_trainer/validation_runner.py:1-6]()

## Configuration Structure

The validation configuration is structured as a Pydantic model containing four logical groups of parameters:

1. **Input Configuration**: Prompts, images, and reference videos for conditioning.
2. **Generation Parameters**: Video dimensions, frame rate, inference steps, and seeds.
3. **Guidance Configuration**: CFG, STG, and audio generation settings.
4. **Scheduling and Output**: Intervals and logging options.

```mermaid
graph TB
    subgraph "ValidationConfig"
        subgraph "Input_Configuration"
            Prompts["prompts: List[str]<br/>Text prompts for generation"]
            NegPrompt["negative_prompt: str<br/>Negative guidance text"]
            Images["images: Optional[List[str]]<br/>Image paths for I2V"]
            RefVideos["reference_videos: Optional[List[str]]<br/>Reference video paths for IC-LoRA"]
        end
        
        subgraph "Generation_Parameters"
            VideoDims["video_dims: List[int]<br/>[width, height, frames]"]
            FrameRate["frame_rate: float<br/>FPS for output videos"]
            Seed["seed: int<br/>Random seed"]
            InferenceSteps["inference_steps: int<br/>Number of denoising steps"]
            VideosPerPrompt["videos_per_prompt: int<br/>Videos generated per prompt"]
            TiledDecoding["tiled_decoding: TiledDecodingConfig<br/>Memory-efficient decoding settings"]
        end
        
        subgraph "Guidance_Configuration"
            GuidanceScale["guidance_scale: float<br/>CFG strength (typically 4.0)"]
            StgScale["stg_scale: float<br/>STG strength (0.0 to disable)"]
            StgBlocks["stg_blocks: List[int]<br/>Transformer blocks for STG"]
            StgMode["stg_mode: str<br/>'stg_av' or 'stg_v'"]
            GenerateAudio["generate_audio: bool<br/>Enable audio generation"]
        end
        
        subgraph "Scheduling_Parameters"
            Interval["interval: Optional[int]<br/>Steps between validations"]
            SkipInitial["skip_initial_validation: bool<br/>Skip validation at step 0"]
            IncludeRef["include_reference_in_output: bool<br/>Concatenate reference video"]
        end
    end
    
    ValidationConfig --> Input_Configuration
    ValidationConfig --> Generation_Parameters
    ValidationConfig --> Guidance_Configuration
    ValidationConfig --> Scheduling_Parameters
```

**Diagram: ValidationConfig Structure and Parameter Groups**

**Sources:** [packages/ltx-trainer/src/ltx_trainer/config.py:248-273]()

## Validation Prompts and Conditioning

### Text Prompts

The `prompts` field specifies a list of text prompts used for validation video generation. Each prompt generates one or more videos (controlled by `videos_per_prompt`). The `negative_prompt` is used for Classifier-Free Guidance (CFG) to steer generation away from undesirable attributes.

**Sources:** [packages/ltx-trainer/src/ltx_trainer/config.py:254-257]()

### Image and Reference Video Conditioning

For image-to-video or IC-LoRA training, validation uses the `images` and `reference_videos` fields. The `ValidationRunner` handles encoding these media into latents before the validation loop starts to minimize per-step overhead.

*   **Images**: Provides the first frame for I2V generation [packages/ltx-trainer/src/ltx_trainer/config.py:258]().
*   **Reference Videos**: Used for IC-LoRA (video-to-video) conditioning [packages/ltx-trainer/src/ltx_trainer/config.py:259]().
*   **Include Reference**: The `include_reference_in_output` flag concatenates the reference video horizontally with the generated output for side-by-side comparison [packages/ltx-trainer/src/ltx_trainer/config.py:289]().

**Sources:** [packages/ltx-trainer/src/ltx_trainer/validation_runner.py:118-132](), [packages/ltx-trainer/src/ltx_trainer/config.py:258-259]()

## Video Generation Parameters

### Video Dimensions and Snap Logic

The `video_dims` parameter specifies output dimensions as `[width, height, frames]`. During initialization, `ValidationRunner` snaps these dimensions to the nearest valid VAE multiples using `_validate_sample_geometry` [packages/ltx-trainer/src/ltx_trainer/validation_runner.py:171]().

| Dimension | Snapping Multiple | Source Factor |
|-----------|-------------------|---------------|
| Width | 32 | `video_scale_factors.width` |
| Height | 32 | `video_scale_factors.height` |
| Frames | 8 (n*8 + 1) | `video_scale_factors.frames` |

**Sources:** [packages/ltx-trainer/src/ltx_trainer/validation_runner.py:168-171](), [packages/ltx-trainer/src/ltx_trainer/config.py:260,282]()

### Tiled Decoding Configuration

To handle high-resolution validation samples without OOM errors, the `TiledDecodingConfig` allows splitting the latent space into overlapping tiles. The `ValidationRunner` uses `recommended_decode_tiling_config` for diffusion-based decoders or a default spatial/temporal overlap for convolutional decoders.

**Default Overlaps:**
*   **Spatial**: 384px tile with 192px overlap [packages/ltx-trainer/src/ltx_trainer/validation_runner.py:84-86]().
*   **Temporal**: 48 frames tile with 24 frames overlap [packages/ltx-trainer/src/ltx_trainer/validation_runner.py:87]().

**Sources:** [packages/ltx-trainer/src/ltx_trainer/validation_runner.py:81-88](), [packages/ltx-trainer/src/ltx_trainer/config.py:271-273]()

## Guidance and Audio Configuration

### Spatio-Temporal Guidance (STG)

STG is implemented via the `MultiModalGuider` [packages/ltx-trainer/src/ltx_trainer/validation_runner.py:22](). It applies perturbations to specific transformer blocks to improve motion quality.

*   **stg_scale**: Controls the strength of the perturbation [packages/ltx-trainer/src/ltx_trainer/config.py:267]().
*   **stg_blocks**: Indices of `BasicAVTransformerBlock` to apply STG to (typically late blocks like 29) [packages/ltx-trainer/src/ltx_trainer/config.py:268]().
*   **stg_mode**: `stg_av` applies to both modalities, while `stg_v` targets only the video stream [packages/ltx-trainer/src/ltx_trainer/config.py:269]().

### Audio Generation

If `generate_audio` is true, the `ValidationRunner` resolves the audio VAE path and loads the `AudioDecoder` and `Vocoder` [packages/ltx-trainer/src/ltx_trainer/validation_runner.py:162-164](). The audio is generated from the same multi-modal latent space as the video.

**Sources:** [packages/ltx-trainer/src/ltx_trainer/config.py:266-270](), [packages/ltx-trainer/src/ltx_trainer/validation_runner.py:159-164]()

## Implementation: ValidationRunner

The `ValidationRunner` encapsulates the entire validation lifecycle. It is designed to be self-contained so the trainer only needs to call `run()` with the current model state.

```mermaid
graph TD
    subgraph "ValidationRunner_Lifecycle"
        Init["__init__"]
        CacheMedia["_cache_condition_media()"]
        CachePrompts["_cache_prompt_embeddings()"]
        Run["run(transformer)"]
    end

    subgraph "Data_Entities"
        CPE["CachedPromptEmbeddings"]
        CCM["CachedConditionMedia"]
        CSM["CachedSampleMedia"]
    end

    subgraph "Inference_Flow"
        Noiser["GaussianNoiser"]
        Scheduler["LTX2Scheduler"]
        Guider["MultiModalGuider"]
        Step["EulerDiffusionStep"]
    end

    Init --> CachePrompts
    Init --> CacheMedia
    CachePrompts --> CPE
    CacheMedia --> CCM
    Run --> Noiser
    Run --> Scheduler
    Run --> Guider
    Run --> Step
```

**Diagram: ValidationRunner Implementation Flow**

**Key Methods:**
*   `_cache_prompt_embeddings`: Loads the text encoder, computes positive/negative embeddings for all validation prompts, and then unloads the encoder to save VRAM [packages/ltx-trainer/src/ltx_trainer/validation_runner.py:233-277]().
*   `_cache_condition_media`: Encodes input images and reference videos into latents using the VAE encoder [packages/ltx-trainer/src/ltx_trainer/validation_runner.py:279-338]().
*   `run`: The main entry point called by the trainer. It sets up the `LTX2Scheduler`, `MultiModalGuider`, and `EulerDiffusionStep` to perform the denoising loop [packages/ltx-trainer/src/ltx_trainer/validation_runner.py:463-596]().

**Sources:** [packages/ltx-trainer/src/ltx_trainer/validation_runner.py:140-148](), [packages/ltx-trainer/src/ltx_trainer/validation_runner.py:108-132](), [packages/ltx-trainer/src/ltx_trainer/validation_runner.py:233-338]()

---

