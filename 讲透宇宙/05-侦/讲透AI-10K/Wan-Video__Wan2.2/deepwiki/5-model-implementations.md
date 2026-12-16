<!-- source: DeepWiki mcp.deepwiki.com · repo Wan-Video/Wan2.2 · page 5 Model Implementations · fetched 2026-11-19 -->

# Model Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides detailed technical documentation of the five model implementation classes in the Wan2.2 video generation system. Each implementation encapsulates a specialized architecture for its task: **WanT2V** and **WanI2V** use Mixture-of-Experts (MoE) with 27B total parameters and 14B active parameters, **WanTI2V** uses a 5B dense model optimized for consumer GPUs, **WanS2V** integrates audio conditioning for speech-driven generation, and **WanAnimate** combines CLIP and face encoding for character animation. This page provides an overview of these implementations and their internal architectures. For detailed coverage of each implementation, see the subsections: [WanI2V (5.1)](#5.1), [WanS2V (5.2)](#5.2), [WanT2V and WanTI2V (5.3)](#5.3), and [WanAnimate (5.4)](#5.4).

## Model Implementation Overview

The Wan2.2 system provides five specialized model implementations, each designed for a specific video generation task. These implementations are exposed as pipeline classes in the `wan` package and share common infrastructure while maintaining task-specific architectures.

### Model Implementation Mapping

```mermaid
graph TB
    subgraph "Task Identifiers"
        T2VTask["'t2v-A14B'<br/>Text-to-Video"]
        I2VTask["'i2v-A14B'<br/>Image-to-Video"]
        TI2VTask["'ti2v-5B'<br/>Text+Image-to-Video"]
        S2VTask["'s2v-14B'<br/>Speech-to-Video"]
        AnimTask["'animate-14B'<br/>Character Animation"]
    end
    
    subgraph "Implementation Classes"
        T2VClass["wan.WanT2V<br/>wan/text2video.py"]
        I2VClass["wan.WanI2V<br/>wan/image2video.py"]
        TI2VClass["wan.WanTI2V<br/>wan/textimage2video.py"]
        S2VClass["wan.WanS2V<br/>wan/speech2video.py"]
        AnimClass["wan.WanAnimate<br/>wan/animate.py"]
    end
    
    subgraph "Model Architectures"
        MoEArch["MoE DiT<br/>27B Total, 14B Active<br/>High/Low Noise Experts"]
        DenseArch["Dense DiT<br/>5B Parameters<br/>Single Expert"]
        AudioArch["Audio-Conditioned DiT<br/>14B Parameters<br/>wav2vec2 Integration"]
        AnimArch["CLIP-Conditioned DiT<br/>14B Parameters<br/>Face + Pose Encoding"]
    end
    
    T2VTask --> T2VClass
    I2VTask --> I2VClass
    TI2VTask --> TI2VClass
    S2VTask --> S2VClass
    AnimTask --> AnimClass
    
    T2VClass --> MoEArch
    I2VClass --> MoEArch
    TI2VClass --> DenseArch
    S2VClass --> AudioArch
    AnimClass --> AnimArch
```

**Sources:** [README.md:108-112](), [README.md:448-454]()

### Model Implementation Comparison

| Implementation | Class | Parameters | Architecture | VAE Compression | Resolutions |
|----------------|-------|------------|--------------|-----------------|-------------|
| **WanT2V** | `wan.WanT2V` | 27B total, 14B active | MoE with high/low noise experts | Wan2.1-VAE (8×8×4) | 480P, 720P |
| **WanI2V** | `wan.WanI2V` | 27B total, 14B active | MoE with high/low noise experts | Wan2.1-VAE (8×8×4) | 480P, 720P |
| **WanTI2V** | `wan.WanTI2V` | 5B dense | Single dense model | Wan2.2-VAE (16×16×4) | 720P (1280×704) |
| **WanS2V** | `wan.WanS2V` | 14B dense | Audio-conditioned model | Wan2.1-VAE (8×8×4) | 480P, 720P |
| **WanAnimate** | `wan.WanAnimate` | 14B dense | CLIP + face encoding | Wan2.1-VAE (8×8×4) | 720P |

**Sources:** [README.md:108-112](), [README.md:463-469]()

## Shared Architecture Components

All model implementations share a common set of core neural network components while implementing task-specific conditioning and generation logic.

### Common Component Architecture

```mermaid
graph TB
    subgraph "Shared Components"
        T5Encoder["T5EncoderModel<br/>umt5-xxl<br/>Text Encoding"]
        VAEEncoder["VAE Encoder<br/>Frame → Latent"]
        VAEDecoder["VAE Decoder<br/>Latent → Frame"]
        Scheduler["Noise Scheduler<br/>UniPC or DPM-Solver++"]
    end
    
    subgraph "Task-Specific Components"
        MoEDiT["MoE DiT Transformer<br/>High-Noise + Low-Noise Experts<br/>Used by: WanT2V, WanI2V"]
        DenseDiT["Dense DiT Transformer<br/>Single Expert Model<br/>Used by: WanTI2V"]
        AudioDiT["Audio-Conditioned DiT<br/>wav2vec2 Features<br/>Used by: WanS2V"]
        AnimDiT["CLIP-Conditioned DiT<br/>Face + Pose Encoding<br/>Used by: WanAnimate"]
    end
    
    subgraph "VAE Variants"
        VAE21["Wan2.1-VAE<br/>8×8×4 compression<br/>Used by: T2V, I2V, S2V, Animate"]
        VAE22["Wan2.2-VAE<br/>16×16×4 compression<br/>Used by: TI2V"]
    end
    
    T5Encoder -.-> MoEDiT
    T5Encoder -.-> DenseDiT
    T5Encoder -.-> AudioDiT
    T5Encoder -.-> AnimDiT
    
    VAEEncoder --> VAE21
    VAEEncoder --> VAE22
    VAEDecoder --> VAE21
    VAEDecoder --> VAE22
    
    Scheduler -.-> MoEDiT
    Scheduler -.-> DenseDiT
    Scheduler -.-> AudioDiT
    Scheduler -.-> AnimDiT
```

**Sources:** [README.md:463-469]()

## MoE Architecture in WanT2V and WanI2V

The MoE (Mixture-of-Experts) architecture is the defining feature of the WanT2V and WanI2V implementations. It introduces specialized expert models for different stages of the diffusion denoising process, enabling 27B total parameters while maintaining 14B active parameters during inference.

### MoE Expert Routing Strategy

```mermaid
graph TB
    subgraph "Diffusion Process Timeline"
        HighNoiseRegion["High-Noise Region<br/>t >= t_moe<br/>SNR at minimum<br/>Layout generation phase"]
        LowNoiseRegion["Low-Noise Region<br/>t < t_moe<br/>SNR increasing<br/>Detail refinement phase"]
        Boundary["SNR Boundary<br/>t_moe = SNR_min / 2"]
    end
    
    subgraph "Expert Models"
        HighExpert["High-Noise Expert<br/>~14B parameters<br/>Specializes in composition<br/>and overall layout"]
        LowExpert["Low-Noise Expert<br/>~14B parameters<br/>Specializes in fine details<br/>and texture"]
    end
    
    subgraph "Active Parameters"
        Active14B["14B Active Parameters<br/>Only one expert active<br/>per timestep"]
    end
    
    HighNoiseRegion --> Boundary
    Boundary --> LowNoiseRegion
    
    HighNoiseRegion --> HighExpert
    LowNoiseRegion --> LowExpert
    
    HighExpert --> Active14B
    LowExpert --> Active14B
```

**Sources:** [README.md:448-461]()

The routing mechanism operates based on Signal-to-Noise Ratio (SNR):
- **High-Noise Expert**: Activated when `t >= t_moe`, corresponding to the early denoising stages where SNR is at its minimum. This expert focuses on establishing the overall video layout and composition.
- **Low-Noise Expert**: Activated when `t < t_moe`, corresponding to later denoising stages where SNR increases. This expert refines details, textures, and fine-grained features.
- **Transition Point**: `t_moe` is defined as the timestep where SNR equals `SNR_min / 2`, creating a smooth transition between experts.

This temporal specialization allows the model to allocate 27B total capacity while keeping computational cost equivalent to a 14B dense model, as only one expert is active at any given timestep.

**Sources:** [README.md:448-461]()

## TI2V-5B Dense Architecture and Advanced VAE

The WanTI2V implementation uses a 5B dense architecture optimized for consumer GPUs. Unlike the MoE models, it employs a single expert throughout the entire diffusion process, paired with the advanced Wan2.2-VAE for superior compression.

### TI2V Compression Strategy

```mermaid
graph TB
    subgraph "VAE Compression Comparison"
        Input["Input Video Frame<br/>H × W × 3"]
        
        VAE21Comp["Wan2.1-VAE<br/>Spatial: 8×8<br/>Temporal: 4×<br/>Total: 256× compression"]
        VAE22Comp["Wan2.2-VAE<br/>Spatial: 16×16<br/>Temporal: 4×<br/>Total: 1024× compression"]
        
        Patch21["Patch Embedding<br/>Factor: 2×2<br/>Total: 1024× compression"]
        Patch22["Patch Embedding<br/>Factor: 2×2<br/>Total: 4096× compression"]
    end
    
    subgraph "Latent Space"
        Latent21["T2V/I2V/S2V/Animate<br/>Latent Dimensions<br/>Lower compression"]
        Latent22["TI2V-5B<br/>Latent Dimensions<br/>Higher compression"]
    end
    
    Input --> VAE21Comp
    Input --> VAE22Comp
    
    VAE21Comp --> Patch21
    VAE22Comp --> Patch22
    
    Patch21 --> Latent21
    Patch22 --> Latent22
```

**Sources:** [README.md:463-469]()

The Wan2.2-VAE achieves:
- **16×16×4 compression ratio**: 16× spatial compression in both height and width dimensions, 4× temporal compression
- **Total 4096× compression**: After patch embedding (2×2), the total compression factor reaches 4096×, compared to 1024× in Wan2.1-VAE
- **720P @ 24fps capability**: Enables generation of 1280×704 or 704×1280 videos at 24 frames per second on consumer GPUs like RTX 4090
- **Maintained quality**: High reconstruction quality despite aggressive compression

This architecture makes WanTI2V the fastest 720P@24fps model in the Wan2.2 family, suitable for both research and production deployments.

**Sources:** [README.md:463-469](), [README.md:226-233]()

## Audio-Conditioned Architecture in WanS2V

The WanS2V implementation integrates audio features directly into the diffusion process, enabling synchronized speech-to-video generation. It uses a 14B dense DiT model with specialized audio conditioning mechanisms.

### S2V Audio Integration Pipeline

```mermaid
graph TB
    subgraph "Audio Processing"
        AudioInput["Audio Input<br/>WAV file or TTS synthesis"]
        Wav2Vec2["wav2vec2-large-xlsr-53<br/>Audio Feature Extraction"]
        AudioBucket["Frame-Aligned Bucketing<br/>Match video FPS"]
        AudioLatent["Audio Latent Features<br/>Temporal alignment"]
    end
    
    subgraph "Video Conditioning"
        RefImage["Reference Image<br/>Identity/Appearance"]
        PoseVideo["Pose Video (Optional)<br/>Motion guidance"]
        TextPrompt["Text Prompt (Optional)<br/>Scene description"]
    end
    
    subgraph "S2V DiT Model"
        AudioDiT["Audio-Conditioned DiT<br/>14B parameters<br/>Cross-attention to audio"]
        T5Cond["T5 Text Conditioning"]
        ImageCond["Image Latent Conditioning"]
    end
    
    subgraph "Multi-Clip Generation"
        Clip1["Video Clip 1<br/>80 frames"]
        Clip2["Video Clip 2<br/>80 frames"]
        ClipN["Video Clip N<br/>80 frames"]
        Concatenate["Concatenate Clips<br/>Match audio duration"]
    end
    
    AudioInput --> Wav2Vec2
    Wav2Vec2 --> AudioBucket
    AudioBucket --> AudioLatent
    
    RefImage --> ImageCond
    PoseVideo -.-> AudioDiT
    TextPrompt --> T5Cond
    
    AudioLatent --> AudioDiT
    T5Cond --> AudioDiT
    ImageCond --> AudioDiT
    
    AudioDiT --> Clip1
    AudioDiT --> Clip2
    AudioDiT --> ClipN
    
    Clip1 --> Concatenate
    Clip2 --> Concatenate
    ClipN --> Concatenate
```

**Sources:** [README.md:256-290]()

Key features of the S2V architecture:
- **wav2vec2 Audio Encoding**: Uses `wav2vec2-large-xlsr-53` model to extract audio features that are temporally aligned with video frames
- **Frame-Aligned Bucketing**: Audio features are bucketed to match the video frame rate, ensuring lip-sync accuracy
- **Multi-Clip Generation**: Automatically generates multiple 80-frame clips and concatenates them to match the input audio duration
- **Pose-Driven Generation**: Optional pose video input enables precise control over character movement while maintaining audio synchronization
- **CosyVoice TTS Integration**: Built-in text-to-speech synthesis allows generation from text input with voice cloning

**Sources:** [README.md:256-290](), [README.md:264-265]()

## CLIP and Face Encoding in WanAnimate

The WanAnimate implementation specializes in character animation and replacement, using CLIP visual encoding and face processing to maintain character identity while replicating motion from driving videos.

### Animate Dual-Mode Architecture

```mermaid
graph TB
    subgraph "Animation Mode"
        AnimRef["Reference Image<br/>Character identity"]
        AnimPose["Driving Video<br/>Pose sequence"]
        AnimFace["Driving Video<br/>Face expressions"]
        AnimProc["Preprocessing Pipeline<br/>SAM2 segmentation<br/>Pose extraction"]
    end
    
    subgraph "Replacement Mode"
        ReplRef["Reference Image<br/>New character"]
        ReplBG["Source Video<br/>Background preservation"]
        ReplMask["Video Mask<br/>Segmentation"]
        ReplProc["Preprocessing Pipeline<br/>SAM2 tracking<br/>Face alignment"]
    end
    
    subgraph "WanAnimate DiT Model"
        CLIPEnc["CLIP Visual Encoder<br/>Reference features"]
        FaceEnc["Face Encoder<br/>Identity preservation"]
        PoseEnc["Pose Encoder<br/>Motion guidance"]
        AnimDiT["Animate DiT<br/>14B parameters<br/>refert_num temporal guidance"]
        RelightLoRA["Relighting LoRA<br/>Optional lighting adjustment"]
    end
    
    subgraph "Output Modes"
        AnimOut["Animation Output<br/>Character performs actions"]
        ReplOut["Replacement Output<br/>Character replaces person"]
    end
    
    AnimRef --> AnimProc
    AnimPose --> AnimProc
    AnimFace --> AnimProc
    
    ReplRef --> ReplProc
    ReplBG --> ReplProc
    ReplMask --> ReplProc
    
    AnimProc --> CLIPEnc
    AnimProc --> FaceEnc
    AnimProc --> PoseEnc
    
    ReplProc --> CLIPEnc
    ReplProc --> FaceEnc
    ReplProc --> PoseEnc
    
    CLIPEnc --> AnimDiT
    FaceEnc --> AnimDiT
    PoseEnc --> AnimDiT
    RelightLoRA -.-> AnimDiT
    
    AnimDiT -->|"replace_flag=False"| AnimOut
    AnimDiT -->|"replace_flag=True"| ReplOut
```

**Sources:** [README.md:294-421]()

Key architectural features:
- **CLIP Visual Encoding**: Extracts high-level visual features from the reference character image to maintain identity across frames
- **Face Encoder**: Specialized encoding for facial features to preserve character likeness and expression mapping
- **SAM2 Preprocessing**: Uses `SAM2VideoPredictor` for accurate video segmentation and object tracking during preprocessing
- **Temporal Guidance (`refert_num`)**: Controls how many previous frames influence the current frame generation, balancing consistency and motion fluidity
- **Dual Operation Modes**:
  - **Animation Mode** (`--retarget_flag`): Animates a static character image to perform actions from a driving video
  - **Replacement Mode** (`--replace_flag`): Replaces a person in a video with the reference character while preserving background and lighting
- **Relighting LoRA**: Optional LoRA module (`--use_relighting_lora`) for adaptive lighting adjustment in replacement mode

The preprocessing stage extracts pose sequences, face features, and segmentation masks, which are then consumed by the WanAnimate DiT model during generation.

**Sources:** [README.md:294-421](), [README.md:306-327]()

## Implementation Initialization Patterns

All five model implementations follow a consistent initialization pattern, accepting standardized parameters for model loading, device placement, and distributed computing configuration.

### Common Initialization Parameters

| Parameter | Type | Purpose | Used By |
|-----------|------|---------|---------|
| `config` | `ModelConfig` | Task-specific configuration from `WAN_CONFIGS` | All models |
| `checkpoint_dir` | `str` | Path to model checkpoint directory | All models |
| `device_id` | `int` | CUDA device index for placement | All models |
| `rank` | `int` | Process rank in distributed setup | All models |
| `t5_fsdp` | `bool` | Enable FSDP sharding for T5 encoder | All models |
| `dit_fsdp` | `bool` | Enable FSDP sharding for DiT model | All models |
| `use_sp` | `bool` | Enable Ulysses sequence parallelism | T2V, I2V, TI2V, S2V |
| `t5_cpu` | `bool` | Place T5 encoder on CPU to save VRAM | All models |
| `convert_model_dtype` | `bool` | Convert model to config.param_dtype | All models |
| `offload_model` | `bool` | Enable model offloading between forward passes | MoE models |
| `init_on_cpu` | `bool` | Initialize models on CPU before moving to GPU | All models |

**Sources:** [README.md:432-437]()

### Model-Specific Parameters

Each implementation also accepts task-specific parameters:

| Model | Additional Parameters | Purpose |
|-------|----------------------|---------|
| **WanT2V** | None | Pure text-to-video generation |
| **WanI2V** | None | Inherits T2V architecture with image conditioning |
| **WanTI2V** | None | Uses Wan2.2-VAE automatically for 5B model |
| **WanS2V** | `infer_frames`, `motion_frames` | Controls clip length and motion buffer |
| **WanAnimate** | `refert_num`, `clip_len`, `replace_flag`, `use_relighting_lora` | Temporal guidance and mode selection |

**Sources:** [README.md:256-421]()

## Generation Interface Signatures

Each implementation exposes a `generate()` method with a task-specific signature. All methods return a tensor of shape `[T, C, H, W]` representing the generated video frames.

### Generate Method Parameters by Implementation

```mermaid
graph TB
    subgraph "Common Parameters (All Models)"
        Prompt["prompt: str<br/>Text description"]
        MaxArea["max_area: int<br/>Pixel area constraint"]
        FrameNum["frame_num: int<br/>Number of frames"]
        SampleSteps["sample_steps: int<br/>Diffusion iterations"]
        SampleShift["sample_shift: float<br/>Noise schedule shift"]
        GuideScale["sample_guide_scale: float<br/>CFG scale"]
        Seed["seed: int<br/>Random seed"]
        OffloadModel["offload_model: bool<br/>Memory optimization"]
    end
    
    subgraph "Task-Specific Parameters"
        I2VParams["WanI2V.generate()<br/>+ image: PIL.Image<br/>+ size: str"]
        TI2VParams["WanTI2V.generate()<br/>+ image: Optional[PIL.Image]<br/>+ size: str"]
        S2VParams["WanS2V.generate()<br/>+ image: PIL.Image<br/>+ audio: str (path)<br/>+ pose_video: Optional[str]<br/>+ num_clip: Optional[int]"]
        AnimParams["WanAnimate.generate()<br/>+ src_root_path: str<br/>+ replace_flag: bool<br/>+ use_relighting_lora: bool<br/>+ refert_num: int"]
    end
    
    Prompt -.-> I2VParams
    Prompt -.-> TI2VParams
    Prompt -.-> S2VParams
    MaxArea -.-> I2VParams
    MaxArea -.-> TI2VParams
    FrameNum -.-> I2VParams
    FrameNum -.-> TI2VParams
    
    I2VParams --> Output["Returns: Tensor<br/>[T, C, H, W]"]
    TI2VParams --> Output
    S2VParams --> Output
    AnimParams --> Output
```

**Sources:** [README.md:132-421]()

### Parameter Semantics by Task

| Parameter | T2V | I2V | TI2V | S2V | Animate | Semantics |
|-----------|-----|-----|------|-----|---------|-----------|
| `prompt` | ✓ | ✓ | ✓ | ✓ | ✗ | Text description for generation |
| `image` | ✗ | ✓ | Optional | ✓ | ✗ | Reference image for conditioning |
| `audio` | ✗ | ✗ | ✗ | ✓ | ✗ | Path to audio file for speech sync |
| `pose_video` | ✗ | ✗ | ✗ | Optional | ✗ | Optional pose guidance video |
| `src_root_path` | ✗ | ✗ | ✗ | ✗ | ✓ | Path to preprocessed animation data |
| `size` | ✓ | ✓ | ✓ | ✓ | ✗ | Resolution string (e.g., `"1280*720"`) |
| `max_area` | ✓ | ✓ | ✓ | ✓ | ✗ | Maximum pixel count for aspect ratio preservation |
| `frame_num` | ✓ | ✓ | ✓ | ✗ | ✓ | Number of frames to generate |
| `num_clip` | ✗ | ✗ | ✗ | Optional | ✗ | Number of 80-frame clips (auto-calculated if omitted) |
| `sample_steps` | ✓ | ✓ | ✓ | ✓ | ✓ | Diffusion sampling iterations (default: 20-40) |
| `sample_shift` | ✓ | ✓ | ✓ | ✓ | ✓ | Noise schedule shift parameter (default: 5.0) |
| `sample_guide_scale` | ✓ | ✓ | ✓ | ✓ | ✓ | Classifier-free guidance scale (default: 1.0-5.0) |
| `seed` | ✓ | ✓ | ✓ | ✓ | ✓ | Random seed for reproducibility |
| `offload_model` | ✓ | ✓ | ✓ | ✓ | ✓ | Enable CPU offloading for memory efficiency |

**Sources:** [README.md:132-421]()

## Pipeline Generation Interface

All pipeline classes expose a `generate()` method with task-specific signatures. The general pattern includes:

| Parameter | T2V | I2V | TI2V | S2V | Animate |
|-----------|-----|-----|------|-----|---------|
| Text Prompt | ✓ | ✓ | ✓ | ✓ | ✗ |
| Image Input | ✗ | ✓ | Optional | ✓ | ✗ |
| Audio Input | ✗ | ✗ | ✗ | ✓ | ✗ |
| Source Path | ✗ | ✗ | ✗ | ✗ | ✓ |
| Size/Max Area | ✓ | ✓ | ✓ | ✓ | Implicit |
| Frame Number | ✓ | ✓ | ✓ | Clips | ✓ |
| Sampling Params | ✓ | ✓ | ✓ | ✓ | ✓ |
| Seed | ✓ | ✓ | ✓ | ✓ | ✓ |
| Offload Model | ✓ | ✓ | ✓ | ✓ | ✓ |

The return value is a tensor of shape `[T, C, H, W]` representing the generated video frames, which is then passed to `save_video()` for MP4 encoding.

**Sources:** [generate.py:418-540]()

---

This overview establishes the foundational architecture of the Wan2.2 core components. The following subsections provide detailed implementation analysis of each major component category.

---

