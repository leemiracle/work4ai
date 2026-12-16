<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/DiffSynth-Studio · page 18 WAN Video Generation · fetched 2026-11-19 -->

# WAN Video Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diffsynth/models/wan_video_dit.py](diffsynth/models/wan_video_dit.py)
- [diffsynth/pipelines/wan_video.py](diffsynth/pipelines/wan_video.py)
- [diffsynth/utils/xfuser/__init__.py](diffsynth/utils/xfuser/__init__.py)
- [diffsynth/utils/xfuser/xdit_context_parallel.py](diffsynth/utils/xfuser/xdit_context_parallel.py)
- [docs/en/Model_Details/Wan.md](docs/en/Model_Details/Wan.md)
- [docs/zh/Model_Details/Wan.md](docs/zh/Model_Details/Wan.md)
- [examples/wanvideo/README.md](examples/wanvideo/README.md)
- [examples/wanvideo/model_inference/Wan2.2-Dancer-14B-global.py](examples/wanvideo/model_inference/Wan2.2-Dancer-14B-global.py)
- [examples/wanvideo/model_inference/Wan2.2-Dancer-14B-local.py](examples/wanvideo/model_inference/Wan2.2-Dancer-14B-local.py)
- [examples/wanvideo/model_inference_low_vram/Wan2.2-Dancer-14B-global.py](examples/wanvideo/model_inference_low_vram/Wan2.2-Dancer-14B-global.py)
- [examples/wanvideo/model_inference_low_vram/Wan2.2-Dancer-14B-local.py](examples/wanvideo/model_inference_low_vram/Wan2.2-Dancer-14B-local.py)
- [examples/wanvideo/model_training/full/Wan2.2-Dancer-14B-global.sh](examples/wanvideo/model_training/full/Wan2.2-Dancer-14B-global.sh)
- [examples/wanvideo/model_training/full/Wan2.2-Dancer-14B-local.sh](examples/wanvideo/model_training/full/Wan2.2-Dancer-14B-local.sh)

</details>



This page provides an overview of the WAN (Wanxiang AI) video generation model family within DiffSynth-Studio. WAN is a comprehensive video generation system supporting text-to-video, image-to-video, speech-to-video, and various advanced conditioning mechanisms. This page covers the overall architecture, capabilities, and integration points.

For detailed documentation of specific subsystems:
- Pipeline architecture and unit system: see [WanVideoPipeline Architecture](#18.1)
- DiT model internals: see [WanModel DiT Architecture](#18.2)
- Conditioning mechanisms (motion, VACE, VAP, animate): see [WAN Video Conditioning Systems](#18.3)
- Speech-to-video functionality: see [Speech-to-Video (S2V)](#18.4)
- VAE encoder/decoder details: see [WAN VAE Models](#18.5)
- Text and image encoders: see [WAN Image and Text Encoders](#18.6)
- Training procedures: see [WAN Training](#18.7)

---

## Supported Capabilities

The WAN video generation system supports multiple generation modalities and conditioning mechanisms through a modular `PipelineUnit` architecture.

**Core Generation Modes:**

| Mode | Input | Output | Key Units |
|------|-------|--------|-----------|
| Text-to-Video | Text prompt | Video sequence | `WanVideoUnit_PromptEmbedder`, `WanVideoUnit_NoiseInitializer` |
| Image-to-Video | Input image + prompt | Animated video | `WanVideoUnit_ImageEmbedderVAE`, `WanVideoUnit_ImageEmbedderCLIP` |
| First-Last-Frame | Start + end images | Interpolated video | `WanVideoUnit_ImageEmbedderVAE` (with `end_image`) |
| Video-to-Video | Input video + prompt | Transformed video | `WanVideoUnit_InputVideoEmbedder` |
| Speech-to-Video | Audio + pose video | Talking portrait | `WanVideoUnit_S2V` |
| WanToDance | Music + Ref Image + Keyframes | Dance video | `WanVideoUnit_WanToDance_ProcessInputs` |

**Advanced Conditioning:**

| Mechanism | Purpose | Pipeline Unit |
|-----------|---------|---------------|
| VACE | Video-aligned contextual embedding | `WanVideoUnit_VACE` |
| VAP | Video-aligned prompt | `WanVideoUnit_VAP` |
| Motion Control | Camera movement control | `WanVideoUnit_FunCameraControl` |
| Animate Adapter | Pose-driven animation | `WanVideoUnit_Animate*` series |
| ControlNet | Edge/depth/etc. guidance | `WanVideoUnit_FunControl` |
| LongCat-Video | Long-context video generation | `WanVideoUnit_LongCatVideo` |

**Sources:** [diffsynth/pipelines/wan_video.py:55-81]()

---

## System Architecture

### Component Overview

The `WanVideoPipeline` orchestrates several specialized models. It inherits from `BasePipeline` and utilizes a `FlowMatchScheduler` configured for WAN.

```mermaid
graph TB
    subgraph "WanVideoPipeline"
        Pipeline["WanVideoPipeline<br/>━━━━━━━━━━━<br/>Main orchestrator"]
        Units["70+ PipelineUnits<br/>━━━━━━━━━━━<br/>Modular processing"]
        Scheduler["FlowMatchScheduler<br/>━━━━━━━━━━━<br/>Wan scheduler"]
    end
    
    subgraph "Text/Audio Processing"
        Tokenizer["HuggingfaceTokenizer<br/>━━━━━━━━━━━<br/>UMT5-XXL"]
        TextEnc["WanTextEncoder<br/>━━━━━━━━━━━<br/>Context encoding"]
        AudioProc["Wav2Vec2Processor<br/>━━━━━━━━━━━<br/>Audio processing"]
        AudioEnc["WanS2VAudioEncoder<br/>━━━━━━━━━━━<br/>Speech features"]
    end
    
    subgraph "Image Processing"
        ImgEnc["WanImageEncoder<br/>━━━━━━━━━━━<br/>XLMRobertaCLIP + ViT-H/14"]
    end
    
    subgraph "Diffusion Core"
        DiT1["WanModel dit<br/>━━━━━━━━━━━<br/>Primary DiT"]
        DiT2["WanModel dit2<br/>━━━━━━━━━━━<br/>Secondary DiT"]
        LongCat["LongCatVideoTransformer3DModel<br/>━━━━━━━━━━━<br/>Long-context variant"]
    end
    
    subgraph "Conditioning Models"
        Motion["WanMotionControllerModel<br/>━━━━━━━━━━━<br/>Motion bucket"]
        VACE["VaceWanModel vace/vace2<br/>━━━━━━━━━━━<br/>Video context"]
        VAP["MotWanModel vap<br/>━━━━━━━━━━━<br/>Video prompt"]
        Animate["WanAnimateAdapter<br/>━━━━━━━━━━━<br/>Pose animation"]
    end
    
    subgraph "VAE System"
        VAE["WanVideoVAE<br/>━━━━━━━━━━━<br/>Video encoder/decoder"]
    end
    
    Pipeline --> Units
    Pipeline --> Scheduler
    
    Units --> Tokenizer
    Tokenizer --> TextEnc
    Units --> AudioProc
    AudioProc --> AudioEnc
    Units --> ImgEnc
    
    Units --> VAE
    
    Pipeline --> DiT1
    Pipeline --> DiT2
    Pipeline --> LongCat
    
    Pipeline --> Motion
    Pipeline --> VACE
    Pipeline --> VAP
    Pipeline --> Animate
```

**Diagram: WAN Video System Components**

**Sources:** [diffsynth/pipelines/wan_video.py:32-54](), [diffsynth/pipelines/wan_video.py:111-174]()

---

### Model Loading and Configuration

The WAN pipeline uses `from_pretrained` to load models with automatic file redirection for common components to minimize redundant downloads.

```mermaid
graph LR
    subgraph "Model Configuration"
        Configs["model_configs: list[ModelConfig]"]
        TokenizerConfig["tokenizer_config<br/>UMT5-XXL"]
        AudioConfig["audio_processor_config<br/>Wav2Vec2"]
    end
    
    subgraph "File Redirection"
        Redirect["redirect_common_files=True"]
        T5["models_t5_umt5-xxl-enc-bf16.pth<br/>→ .safetensors"]
        CLIP["models_clip_...pth<br/>→ .safetensors"]
        VAE21["Wan2.1_VAE.pth<br/>→ .safetensors"]
        VAE22["Wan2.2_VAE.pth<br/>→ .safetensors"]
    end
    
    subgraph "Loaded Models"
        TextEncoder["WanTextEncoder"]
        DiTPair["dit + dit2 (optional)"]
        VAEModel["WanVideoVAE"]
        ImageEncoder["WanImageEncoder"]
        MotionCtrl["WanMotionControllerModel"]
        VACEPair["VaceWanModel vace + vace2"]
        VAPModel["MotWanModel vap"]
        AudioEncoder["WanS2VAudioEncoder"]
        AnimateModel["WanAnimateAdapter"]
    end
    
    Configs --> Redirect
    Redirect --> T5
    Redirect --> CLIP
    Redirect --> VAE21
    Redirect --> VAE22
    
    T5 --> TextEncoder
    CLIP --> ImageEncoder
    VAE21 --> VAEModel
    VAE22 --> VAEModel
    Configs --> DiTPair
    Configs --> MotionCtrl
    Configs --> VACEPair
    Configs --> VAPModel
    Configs --> AudioEncoder
    Configs --> AnimateModel
```

**Diagram: Model Loading and File Redirection**

The `from_pretrained` method supports:
- **File redirection**: Common files (T5, CLIP, VAE) are redirected to converted safetensors on `DiffSynth-Studio/Wan-Series-Converted-Safetensors` [diffsynth/pipelines/wan_video.py:123-136]().
- **Model pairs**: DiT and VACE can load two variants (`dit`/`dit2`, `vace`/`vace2`) for switching during inference [diffsynth/pipelines/wan_video.py:44-49]().
- **USP support**: `use_usp=True` enables Unified Sequence Parallel for distributed inference [diffsynth/pipelines/wan_video.py:138-144]().
- **VRAM management**: The `vram_limit` parameter and `ModelConfig` objects control memory offloading [diffsynth/pipelines/wan_video.py:120]().

**Sources:** [diffsynth/pipelines/wan_video.py:111-174]()

---

## Pipeline Unit System

The WAN pipeline uses modular `PipelineUnit` objects to process inputs. Units execute sequentially, each transforming the input dictionaries.

### Unit Processing Flow

```mermaid
graph TB
    Start["__call__ invoked<br/>inputs_shared, inputs_posi, inputs_nega"]
    
    subgraph "Pre-Processing Units (self.units)"
        U1["WanVideoUnit_ShapeChecker<br/>Validate dimensions"]
        U2["WanVideoUnit_NoiseInitializer<br/>Generate initial noise"]
        U3["WanVideoUnit_PromptEmbedder<br/>Encode text prompts"]
        U4["WanVideoUnit_S2V<br/>Process audio + pose"]
        U5["WanVideoUnit_InputVideoEmbedder<br/>Encode input video"]
        U6["WanVideoUnit_ImageEmbedder*<br/>VAE/CLIP/Fused embeddings"]
        U7["WanVideoUnit_Fun*<br/>Control/Reference/Camera"]
        U8["WanVideoUnit_SpeedControl<br/>Motion bucket ID"]
        U9["WanVideoUnit_VACE<br/>Video context embedding"]
        U10["WanVideoUnit_Animate*<br/>Pose/Face/Inpaint"]
        U11["WanVideoUnit_VAP<br/>Video-aligned prompt"]
        U12["WanVideoUnit_UnifiedSequenceParallel<br/>USP flag"]
        U13["WanVideoUnit_TeaCache<br/>Initialize cache"]
        U14["WanVideoUnit_CfgMerger<br/>Merge positive/negative"]
        U15["WanVideoUnit_LongCatVideo<br/>Long context latents"]
        U16["WanVideoUnit_WanToDance_*<br/>Dance specific processing"]
    end
    
    Denoise["Denoising Loop<br/>for timestep in scheduler.timesteps"]
    
    subgraph "Post-Processing Units (self.post_units)"
        P1["WanVideoPostUnit_S2V<br/>Concatenate motion latents"]
    end
    
    Decode["VAE Decode<br/>latents → video frames"]
    
    Start --> U1
    U1 --> U2
    U2 --> U3
    U3 --> U4
    U4 --> U5
    U5 --> U6
    U6 --> U7
    U7 --> U8
    U8 --> U9
    U9 --> U10
    U10 --> U11
    U11 --> U12
    U12 --> U13
    U13 --> U14
    U14 --> U15
    U15 --> U16
    U16 --> Denoise
    Denoise --> P1
    P1 --> Decode
```

**Diagram: Pipeline Unit Execution Flow**

Key units include:
- **Prompt Embedder**: Handles UMT5 encoding [diffsynth/pipelines/wan_video.py:58]().
- **Conditioning Units**: Units like `WanVideoUnit_VACE` and `WanVideoUnit_VAP` prepare complex conditioning latents [diffsynth/pipelines/wan_video.py:68, 73]().
- **TeaCache**: Optimization unit to skip redundant DiT computations [diffsynth/pipelines/wan_video.py:75]().
- **WanToDance Units**: Process music and keyframe inputs for the specialized dance models [diffsynth/pipelines/wan_video.py:78-80]().

**Sources:** [diffsynth/pipelines/wan_video.py:55-84](), [diffsynth/diffusion/base_pipeline.py:14-59]()

---

## WanModel DiT Architecture

The `WanModel` is a 3D transformer architecture that processes video as a sequence of spatio-temporal patches.

```mermaid
graph TB
    Input["Latents x<br/>━━━━━━━<br/>(B, C, F, H, W)"]
    
    subgraph "Embedding Layers"
        PatchEmb["patch_embedding<br/>Conv3d"]
        TextEmb["text_embedding<br/>Linear + GELU + Linear"]
        TimeEmb["time_embedding<br/>Sinusoidal + Linear + SiLU + Linear"]
        TimeProj["time_projection<br/>SiLU + Linear"]
    end
    
    subgraph "Transformer Blocks"
        Blocks["blocks: nn.ModuleList<br/>━━━━━━━━━━━<br/>WanVideoBlock × num_layers"]
    end
    
    subgraph "WanVideoBlock Internal"
        SelfAttn["SelfAttention<br/>RoPE 3D + Attention"]
        CrossAttn["CrossAttention<br/>Text/Image context"]
        FFN["FFN<br/>Linear + SiLU + Linear"]
        Modulation["Adaptive modulation<br/>shift/scale/gate from t_mod"]
    end
    
    Head["Head<br/>RMSNorm + Linear"]
    Output["Output<br/>(B, C_out, F, H, W)"]
    
    Input --> PatchEmb
    PatchEmb --> Blocks
    TimeEmb --> TimeProj
    TimeProj --> Modulation
    Blocks --> Head
    Head --> Output
```

**Diagram: WanModel DiT Architecture**

Key architectural features:
- **RoPE 3D**: Uses 3D rotary position embeddings for frame, height, and width dimensions [diffsynth/models/wan_video_dit.py:77-82]().
- **Attention Modules**: Supports Flash Attention (v2/v3) and SageAttention for optimized computation [diffsynth/models/wan_video_dit.py:30-63]().
- **Modulation**: Implements `modulate` for adaptive layer normalization based on time embeddings [diffsynth/models/wan_video_dit.py:66-67]().
- **WanToDance Integration**: Includes `WanToDanceRotaryEmbedding` and `WanToDanceMusicEncoderLayer` for music-conditioned generation [diffsynth/models/wan_video_dit.py:9]().

**Sources:** [diffsynth/models/wan_video_dit.py:1-200]()

---

## Advanced Performance Features

### Unified Sequence Parallel (USP)

WAN supports distributed inference across multiple devices using xFuser's USP to handle large sequence lengths by sharding along the sequence dimension.

- **Monkey Patching**: `enable_usp` replaces standard `forward` methods with parallel versions like `usp_dit_forward` and `usp_attn_forward` [diffsynth/pipelines/wan_video.py:89-109]().
- **Parallel Attention**: `usp_attn_forward` utilizes `xFuserLongContextAttention` for cross-rank attention [diffsynth/utils/xfuser/xdit_context_parallel.py:153-179]().
- **Context Parallel**: The `usp_dit_forward` shards the latent sequence and gathers results using process groups [diffsynth/utils/xfuser/xdit_context_parallel.py:64-117]().

**Sources:** [diffsynth/pipelines/wan_video.py:89-109](), [diffsynth/utils/xfuser/xdit_context_parallel.py:1-180]()

### Model Switching

The pipeline can switch between primary (`dit`) and secondary (`dit2`) models at a specific boundary during the denoising process to balance generation quality and speed.

**Sources:** [diffsynth/pipelines/wan_video.py:44-54](), [diffsynth/pipelines/wan_video.py:85-86]()

---

