<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/DiffSynth-Studio · page 17 LTX-2 Audio-Video Generation · fetched 2026-11-19 -->

# LTX-2 Audio-Video Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diffsynth/models/ltx2_audio_vae.py](diffsynth/models/ltx2_audio_vae.py)
- [diffsynth/models/ltx2_common.py](diffsynth/models/ltx2_common.py)
- [diffsynth/models/ltx2_dit.py](diffsynth/models/ltx2_dit.py)
- [diffsynth/models/ltx2_text_encoder.py](diffsynth/models/ltx2_text_encoder.py)
- [diffsynth/models/ltx2_video_vae.py](diffsynth/models/ltx2_video_vae.py)
- [diffsynth/pipelines/ltx2_audio_video.py](diffsynth/pipelines/ltx2_audio_video.py)
- [diffsynth/utils/state_dict_converters/ltx2_video_vae.py](diffsynth/utils/state_dict_converters/ltx2_video_vae.py)
- [docs/en/Model_Details/LTX-2.md](docs/en/Model_Details/LTX-2.md)
- [docs/zh/Model_Details/LTX-2.md](docs/zh/Model_Details/LTX-2.md)
- [examples/ltx2/model_inference/JoyAI-Echo-T2AV.py](examples/ltx2/model_inference/JoyAI-Echo-T2AV.py)
- [examples/ltx2/model_inference/LTX-2-I2AV-OneStage.py](examples/ltx2/model_inference/LTX-2-I2AV-OneStage.py)
- [examples/ltx2/model_inference/LTX-2.3-I2AV-DistilledPipeline.py](examples/ltx2/model_inference/LTX-2.3-I2AV-DistilledPipeline.py)
- [examples/ltx2/model_inference_low_vram/JoyAI-Echo-T2AV.py](examples/ltx2/model_inference_low_vram/JoyAI-Echo-T2AV.py)
- [examples/ltx2/model_inference_low_vram/LTX-2-I2AV-OneStage.py](examples/ltx2/model_inference_low_vram/LTX-2-I2AV-OneStage.py)
- [examples/ltx2/model_inference_low_vram/LTX-2.3-I2AV-DistilledPipeline.py](examples/ltx2/model_inference_low_vram/LTX-2.3-I2AV-DistilledPipeline.py)
- [examples/ltx2/model_inference_low_vram/LTX-2.3-T2AV-DistilledPipeline.py](examples/ltx2/model_inference_low_vram/LTX-2.3-T2AV-DistilledPipeline.py)
- [examples/ltx2/model_training/full/JoyAI-Echo-T2AV-splited.sh](examples/ltx2/model_training/full/JoyAI-Echo-T2AV-splited.sh)
- [examples/ltx2/model_training/lora/JoyAI-Echo-T2AV-splited.sh](examples/ltx2/model_training/lora/JoyAI-Echo-T2AV-splited.sh)
- [examples/ltx2/model_training/validate_full/JoyAI-Echo-T2AV.py](examples/ltx2/model_training/validate_full/JoyAI-Echo-T2AV.py)
- [examples/ltx2/model_training/validate_lora/JoyAI-Echo-T2AV.py](examples/ltx2/model_training/validate_lora/JoyAI-Echo-T2AV.py)

</details>



This page provides an overview of the LTX-2 audio-video generation model series developed by Lightricks and its integration within DiffSynth-Studio. LTX-2 is a multimodal diffusion model that generates synchronized audio and video from various input modalities including text prompts, images, and audio signals.

For detailed information about specific aspects of the LTX-2 system, refer to:
- Pipeline implementation details: [LTX2AudioVideoPipeline Architecture](#17.1)
- Two-stage generation process: [Two-Stage Generation System](#17.2)
- Media processing utilities: [Audio-Video Processing](#17.3)
- Selective regeneration features: [Retake System](#17.4)
- Model component details: [LTX-2 Model Components](#17.5)
- Model training procedures: [LTX-2 Training](#17.6)

## Model Capabilities

LTX-2 supports multiple generation modes through a unified pipeline architecture [diffsynth/pipelines/ltx2_audio_video.py:28-68](). It is designed for high-resolution output with precise temporal control.

| Capability | Input Modalities | Pipeline Parameters | Description |
|------------|------------------|---------------------|-------------|
| Text-to-Audio-Video (T2AV) | Text prompt | `prompt`, `negative_prompt` | Generates synchronized audio and video from text [diffsynth/pipelines/ltx2_audio_video.py:168-213]() |
| Image-to-Audio-Video (I2AV) | Images + Text | `input_images`, `input_images_indexes` | Conditions on input images at specified frame positions [docs/en/Model_Details/LTX-2.md:63-65]() |
| Audio-to-Video (A2V) | Audio + Text | `retake_audio`, `audio_sample_rate` | Generates video synchronized to input audio [docs/en/Model_Details/LTX-2.md:69]() |
| Video Retake | Video + Text | `retake_video`, `retake_video_regions` | Regenerates specific temporal regions of video [docs/en/Model_Details/LTX-2.md:70]() |
| Audio Retake | Audio + Text | `retake_audio`, `retake_audio_regions` | Regenerates specific temporal regions of audio [docs/en/Model_Details/LTX-2.md:70]() |
| IC-LoRA Control | Reference videos | `in_context_videos`, `in_context_downsample_factor` | Uses in-context videos for style/motion control [docs/en/Model_Details/LTX-2.md:71-72]() |

Sources: [diffsynth/pipelines/ltx2_audio_video.py:168-213](), [docs/en/Model_Details/LTX-2.md:60-72]()

## System Architecture

The LTX-2 pipeline integrates multiple neural network components through a modular unit-based architecture. The `LTX2AudioVideoPipeline` coordinates these units to process multimodal inputs into a joint latent space.

### Pipeline Logic to Code Entity Mapping
This diagram bridges the conceptual generation steps to the specific `PipelineUnit` classes and model entities.

```mermaid
graph TB
    subgraph "Input Processing"
        TextInput["Text Prompt"]
        ImageInput["Input Images"]
        AudioInput["Input Audio"]
        VideoInput["Input Video"]
    end
    
    subgraph "LTX2AudioVideoPipeline Units"
        direction TB
        
        PipelineChecker["LTX2AudioVideoUnit_PipelineChecker"]
        ShapeChecker["LTX2AudioVideoUnit_ShapeChecker"]
        PromptEmbedder["LTX2AudioVideoUnit_PromptEmbedder"]
        NoiseInit["LTX2AudioVideoUnit_NoiseInitializer"]
        
        subgraph "Conditional Embedders"
            InputVideo["LTX2AudioVideoUnit_InputVideoEmbedder"]
            InputAudio["LTX2AudioVideoUnit_InputAudioEmbedder"]
            InputImages["LTX2AudioVideoUnit_InputImagesEmbedder"]
            VideoRetake["LTX2AudioVideoUnit_VideoRetakeEmbedder"]
            AudioRetake["LTX2AudioVideoUnit_AudioRetakeEmbedder"]
            InContext["LTX2AudioVideoUnit_InContextVideoEmbedder"]
        end
        
        DenoiseLoop["Denoising Loop<br/>FlowMatchScheduler"]
        
        subgraph "Stage 2 Logic"
            SwitchStage2["LTX2AudioVideoUnit_SwitchStage2"]
            UpsamplerUnit["LTX2AudioVideoUnit_LatentsUpsampler"]
            SetSchedule2["LTX2AudioVideoUnit_SetScheduleStage2"]
        end
    end
    
    subgraph "Code Entities (Models)"
        Gemma["LTX2TextEncoder (Gemma3)"]
        DIT["LTXModel (DiT)"]
        VVAE["LTX2VideoDecoder"]
        AVAE["LTX2AudioDecoder"]
        Voc["LTX2Vocoder"]
    end
    
    TextInput --> PromptEmbedder --> Gemma
    Gemma --> DIT
    NoiseInit --> DIT
    InputImages --> DIT
    InputAudio --> DIT
    
    DIT --> DenoiseLoop
    DenoiseLoop --> SwitchStage2
    SwitchStage2 --> UpsamplerUnit
    UpsamplerUnit --> DIT
    
    DenoiseLoop --> VVAE
    DenoiseLoop --> AVAE
    AVAE --> Voc
```

Sources: [diffsynth/pipelines/ltx2_audio_video.py:28-78](), [diffsynth/pipelines/ltx2_audio_video.py:56-77]()

## Model Components

The LTX-2 system consists of several specialized neural network modules, including the `LTXModel` DiT [diffsynth/models/ltx2_dit.py:19](), `LTX2VideoEncoder/Decoder` [diffsynth/models/ltx2_video_vae.py:20](), and `LTX2AudioEncoder/Decoder` [diffsynth/models/ltx2_audio_vae.py:21]().

### Component Interaction Diagram
This diagram shows how different code classes interact to process video and audio data.

```mermaid
graph LR
    subgraph "Text Encoding"
        Tokenizer["LTXVGemmaTokenizer"]
        TextEncoder["LTX2TextEncoder"]
        PostModules["LTX2TextEncoderPostModules"]
    end
    
    subgraph "Diffusion Core"
        DiT["LTXModel"]
        Scheduler["FlowMatchScheduler"]
    end
    
    subgraph "Video Processing"
        VideoEncoder["LTX2VideoEncoder"]
        VideoDecoder["LTX2VideoDecoder"]
        VideoPatch["VideoLatentPatchifier"]
    end
    
    subgraph "Audio Processing"
        AudioEncoder["LTX2AudioEncoder"]
        AudioDecoder["LTX2AudioDecoder"]
        Vocoder["LTX2Vocoder"]
        AudioPatch["AudioPatchifier"]
        AudioProc["AudioProcessor"]
    end
    
    subgraph "Upsampling"
        Upsampler["LTX2LatentUpsampler"]
    end
    
    Tokenizer --> TextEncoder --> PostModules --> DiT
    VideoEncoder --> VideoPatch --> DiT
    AudioProc --> AudioEncoder --> AudioPatch --> DiT
    DiT --> VideoDecoder
    DiT --> AudioDecoder --> Vocoder
    DiT <--> Scheduler
    DiT --> Upsampler --> DiT
```

Sources: [diffsynth/pipelines/ltx2_audio_video.py:30-54](), [diffsynth/models/ltx2_text_encoder.py:11-150](), [diffsynth/models/ltx2_dit.py:1-20](), [diffsynth/models/ltx2_video_vae.py:18-30](), [diffsynth/models/ltx2_audio_vae.py:12-100]()

## Pipeline Modes

LTX-2 supports three distinct pipeline modes, each optimized for different use cases [docs/en/Model_Details/LTX-2.md:62-68]():

| Mode | Parameters | Steps | CFG | Quality | Speed |
|------|-----------|-------|-----|---------|-------|
| One-Stage | `use_two_stage_pipeline=False` | 30-50 | 3.0 | Good | Slow |
| Two-Stage | `use_two_stage_pipeline=True` | 30-50 per stage | 3.0 stage 1, 1.0 stage 2 | Best | Very Slow |
| Distilled | `use_distilled_pipeline=True` | 4-8 per stage | 1.0 | Good | Fast |

For implementation details on these modes, see [Two-Stage Generation System](#17.2).

Sources: [diffsynth/pipelines/ltx2_audio_video.py:69-77](), [docs/en/Model_Details/LTX-2.md:62-68]()

## Model Variants

The LTX-2 family includes several model variants with different capabilities. The pipeline supports loading specific variants via `ModelConfig` [diffsynth/pipelines/ltx2_audio_video.py:111-119]().

**Model Registry Entries:**

- **LTX-2.3 Base**: `Lightricks/LTX-2.3` (pattern `ltx-2.3-22b-dev.safetensors`) [docs/en/Model_Details/LTX-2.md:41]()
- **Spatial Upsampler**: `Lightricks/LTX-2.3` (pattern `ltx-2.3-spatial-upscaler-x2-1.0.safetensors`) [docs/en/Model_Details/LTX-2.md:42]()
- **JoyAI-Echo**: `jd-opensource/JoyAI-Echo` (pattern `JoyAI-Echo-release.safetensors`) [examples/ltx2/model_inference/JoyAI-Echo-T2AV.py:21]()
- **IC-LoRA Variants**: `Lightricks/LTX-2.3-22b-IC-LoRA-Union-Control`, `Lightricks/LTX-2.3-22b-IC-LoRA-Motion-Track-Control` [docs/en/Model_Details/LTX-2.md:71-72]()

Sources: [docs/en/Model_Details/LTX-2.md:40-45](), [docs/en/Model_Details/LTX-2.md:70-72](), [examples/ltx2/model_inference/JoyAI-Echo-T2AV.py:21]()

## Media I/O and Preprocessing

LTX-2 includes specialized utilities for video preprocessing and audio-video output. The `ltx2_preprocess` function applies lossy compression simulation to input images to match the training distribution [diffsynth/pipelines/ltx2_audio_video.py:24]().

```python
# Usage in LTX-2 Pipeline
# write_video_audio_ltx2 handles the joint saving of generated media
write_video_audio_ltx2(
    video=video, 
    audio=audio, 
    output_path='video.mp4', 
    fps=24, 
    audio_sample_rate=pipe.audio_vocoder.output_sampling_rate
)
```

Sources: [docs/en/Model_Details/LTX-2.md:56](), [diffsynth/pipelines/ltx2_audio_video.py:24]()

## Integration with DiffSynth-Studio

LTX-2 integrates with core DiffSynth-Studio infrastructure:

| Feature | Implementation | Description |
|---------|----------------|-------------|
| VRAM Management | Inherits from `BasePipeline` | Supports low-VRAM execution (minimum 8GB) using the `vram_config` state machine [docs/en/Model_Details/LTX-2.md:19-35](). |
| Scheduler | Uses `FlowMatchScheduler` | Implements the "LTX-2" flow matching schedule template [diffsynth/pipelines/ltx2_audio_video.py:39](). |
| Unit System | Implements `PipelineUnit` pattern | Modular units like `LTX2AudioVideoUnit_NoiseInitializer` for processing multimodal inputs [diffsynth/pipelines/ltx2_audio_video.py:57-68](). |
| Training | Unified Training Script | Supports full parameter fine-tuning and LoRA training with split processing modes [examples/ltx2/model_training/lora/JoyAI-Echo-T2AV-splited.sh:4-22](). |

Sources: [diffsynth/pipelines/ltx2_audio_video.py:39](), [docs/en/Model_Details/LTX-2.md:19-35](), [diffsynth/pipelines/ltx2_audio_video.py:57-68](), [examples/ltx2/model_training/lora/JoyAI-Echo-T2AV-splited.sh:4-22]()

## Detailed Sub-Pages

For in-depth coverage of specific LTX-2 subsystems, see:

- **[LTX2AudioVideoPipeline Architecture](#17.1)** - Detailed pipeline implementation, unit system, and inference parameters.
- **[Two-Stage Generation System](#17.2)** - Detail on low-resolution base generation, spatial upsampling, and distilled LoRA modes.
- **[Audio-Video Processing](#17.3)** - VAE encoding/decoding, audio processing, and `ltx2_preprocess` implementation.
- **[Retake System](#17.4)** - Selective video and audio region regeneration using masking.
- **[LTX-2 Model Components](#17.5)** - Architecture of LTXModel DiT, VAEs, Gemma-based text encoder, and vocoder.
- **[LTX-2 Training](#17.6)** - SFT and distillation training, IC-LoRA training, and data processing.

Sources: [diffsynth/pipelines/ltx2_audio_video.py:56-78](), [docs/en/Model_Details/LTX-2.md:1-100]()

---

