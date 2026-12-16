<!-- source: DeepWiki mcp.deepwiki.com · repo Stability-AI/generative-models · page 3 Models · fetched 2026-11-19 -->

# Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [sgm/modules/spacetime_attention.py](sgm/modules/spacetime_attention.py)

</details>



This page documents the model families available in the Stability AI generative models repository, their specific capabilities, architectural features, and use cases. All models are implemented as configurations of the `DiffusionEngine` class defined in [sgm/models/diffusion.py](), with model-specific neural network architectures and conditioning systems. For details on the underlying core architecture, see page 2.

## Model Overview

The repository implements six model families progressing from static image generation to dynamic 4D novel-view video synthesis:

**Model Progression and Capabilities Diagram**
```mermaid
graph TB
    SDXL_Base["SDXL-base-1.0
    Text→Image 1024×1024
    UNet architecture"]
    
    SDXL_Refiner["SDXL-refiner-1.0
    Image→Image refinement
    UNet architecture"]
    
    SDXL_Turbo["SDXL-Turbo
    Text→Image 1-4 steps
    Adversarial distillation"]
    
    SVD["SVD/SVD-XT
    Image→Video 14-25 frames
    VideoUNet + Deflickering"]
    
    SV3D_u["SV3D_u
    Image→Multi-view 21 frames
    PostHocSpatialTransformerWithTimeMixing"]
    
    SV3D_p["SV3D_p
    Image→Multi-view + camera control
    Camera conditioning"]
    
    SV4D["SV4D
    Video→4D 5×8 frames
    PostHocSpatialTransformerWithTimeMixingAndMotion
    Requires SV3D"]
    
    SV4D2["SV4D 2.0
    Video→4D 12×4 frames
    Enhanced spatiotemporal consistency
    No SV3D dependency"]
    
    SDXL_Base --> SDXL_Refiner
    SDXL_Base --> SDXL_Turbo
    SVD --> SV3D_u
    SV3D_u --> SV3D_p
    SV3D_p --> SV4D
    SV4D --> SV4D2
```

Sources: [README.md:7-46](), [README.md:96-128]()

## Shared Architecture Components

All models instantiate the `DiffusionEngine` class from [sgm/models/diffusion.py]() with different configuration parameters. The architecture is modular, with each model selecting specific implementations for its neural network backbone, conditioning system, and sampling strategy.

**DiffusionEngine Component Mapping by Model**
```mermaid
graph TB
    subgraph "Image Generation Models"
        SDXL_Base[SDXL-base]
        SDXL_Refiner[SDXL-refiner]
        SDXL_Turbo[SDXL-Turbo]
    end
    
    subgraph "Video Generation Models"
        SVD[SVD/SVD-XT]
        SV3D[SV3D_u/SV3D_p]
        SV4D[SV4D]
        SV4D2[SV4D 2.0]
    end
    
    subgraph "Network Architectures"
        UNet["UNet
        sgm/modules/diffusionmodules/openaimodel.py"]
        
        VideoUNet["VideoUNet
        sgm/modules/diffusionmodules/video_model.py"]
    end
    
    subgraph "Attention Modules"
        SpatialTransformer["SpatialTransformer
        Basic spatial attention"]
        
        TimeMixing["PostHocSpatialTransformerWithTimeMixing
        sgm/modules/spacetime_attention.py:155-350"]
        
        TimeMixingMotion["PostHocSpatialTransformerWithTimeMixingAndMotion
        sgm/modules/spacetime_attention.py:352-625"]
    end
    
    SDXL_Base --> UNet
    SDXL_Refiner --> UNet
    SDXL_Turbo --> UNet
    
    SVD --> VideoUNet
    SV3D --> VideoUNet
    SV4D --> VideoUNet
    SV4D2 --> VideoUNet
    
    UNet --> SpatialTransformer
    VideoUNet --> SpatialTransformer
    
    SV3D --> TimeMixing
    SV4D --> TimeMixingMotion
    SV4D2 --> TimeMixingMotion
```

| Component | SDXL | SDXL-Turbo | SVD | SV3D | SV4D | SV4D 2.0 |
|-----------|------|------------|-----|------|------|----------|
| Network | `UNet` | `UNet` | `VideoUNet` | `VideoUNet` | `VideoUNet` | `VideoUNet` |
| Attention | `SpatialTransformer` | `SpatialTransformer` | `SpatialTransformer` | `PostHocSpatialTransformerWithTimeMixing` | `PostHocSpatialTransformerWithTimeMixingAndMotion` | `PostHocSpatialTransformerWithTimeMixingAndMotion` |
| Conditioner | `GeneralConditioner` | `GeneralConditioner` | `GeneralConditioner` | `GeneralConditioner` | `GeneralConditioner` | `GeneralConditioner` |
| First Stage | `AutoencodingEngine` | `AutoencodingEngine` | `AutoencodingEngine` | `AutoencodingEngine` | `AutoencodingEngine` | `AutoencodingEngine` |

Sources: [sgm/modules/spacetime_attention.py:155-350](), [sgm/modules/spacetime_attention.py:352-625](), [README.md:153-179]()

## SDXL Models (Text-to-Image)

### SDXL-base and SDXL-refiner

SDXL implements a two-stage text-to-image pipeline for generating 1024×1024 pixel images:

**SDXL Two-Stage Pipeline**
```mermaid
graph LR
    TextPrompt["Text Prompt"] --> BaseModel["SDXL-base-1.0
    network_config: UNet
    conditioner: FrozenOpenCLIPEmbedder2 + FrozenCLIPEmbedder"]
    
    BaseModel --> BaseImage["Base Image 1024×1024"]
    
    BaseImage --> RefinerModel["SDXL-refiner-1.0
    network_config: UNet
    conditioner: FrozenOpenCLIPEmbedder2 only"]
    
    RefinerModel --> RefinedImage["Refined Image 1024×1024"]
```

**Architecture Details:**
- **Base Model**: Uses dual text encoders - `FrozenCLIPEmbedder` (CLIP-ViT/L) and `FrozenOpenCLIPEmbedder2` (OpenCLIP-ViT/G) from [sgm/modules/encoders/modules.py]()
- **Refiner Model**: Uses only `FrozenOpenCLIPEmbedder2`, designed for image-to-image refinement rather than text-to-image generation
- **Network**: Standard `UNet` architecture from [sgm/modules/diffusionmodules/openaimodel.py]()
- **Resolution**: Trained on various aspect ratios at 1024² resolution

**Versions:**
| Version | Status | License | Checkpoint |
|---------|--------|---------|------------|
| SDXL-1.0 | Official release | CreativeML Open RAIL++-M | [stable-diffusion-xl-base-1.0](https://huggingface.co/stabilityai/stable-diffusion-xl-base-1.0) |
| SDXL-0.9 | Research preview | Research license | [stable-diffusion-xl-base-0.9](https://huggingface.co/stabilityai/stable-diffusion-xl-base-0.9) |

Sources: [README.md:120-151](), [README.md:258-273]()

### SDXL-Turbo

SDXL-Turbo is a distilled variant optimized for fast generation with 1-4 sampling steps:

**Key Features:**
- **Speed**: Generates images in 1-4 steps vs. 20-50 steps for standard SDXL
- **Method**: Adversarial Diffusion Distillation (ADD) - combines diffusion training with adversarial learning
- **Architecture**: Same `UNet` network as SDXL-base, but with modified sampling strategy
- **Use Case**: Real-time or interactive applications requiring sub-second generation

**Demo Interface:** `streamlit run scripts/demo/turbo.py` after installing `streamlit-keyup`

Sources: [README.md:96-104]()

## SVD (Stable Video Diffusion)

SVD extends image generation to the temporal domain, generating video sequences from a single static image input.

**SVD Architecture Pipeline**
```mermaid
graph LR
    InputImage["Input Image
    576×1024"] --> Encoder["AutoencodingEngine
    SD 2.1 VAE encoder"]
    
    Encoder --> LatentSpace["Latent Representation"]
    
    LatentSpace --> VideoUNet["VideoUNet
    with temporal layers"]
    
    VideoUNet --> LatentFrames["Latent Video Frames"]
    
    LatentFrames --> Decoder["Deflickering Decoder
    Temporally-aware VAE"]
    
    Decoder --> OutputVideo["Output Video"]
```

**Architecture Components:**

| Component | Implementation | Purpose |
|-----------|----------------|---------|
| Image Encoder | SD 2.1 standard VAE | Encodes input image to latent space |
| Network | `VideoUNet` from [sgm/modules/diffusionmodules/video_model.py]() | Temporal diffusion model |
| Conditioning | `fps_id`, `motion_bucket_id` via `ConcatTimestepEmbedderND` | Control frame rate and motion amount |
| Decoder | Deflickering decoder | Reduces temporal flickering artifacts |

**Model Variants:**

| Model | Frames | Resolution | Use Case |
|-------|--------|------------|----------|
| SVD | 14 | 576×1024 | Standard image-to-video |
| SVD-XT | 25 | 576×1024 | Extended duration video |

**Conditioning Parameters:**
- `fps_id`: Target frames per second (controls temporal speed)
- `motion_bucket_id`: Amount of motion in generated video (higher = more motion)

**Demo Scripts:**
- Streamlit: `streamlit run scripts/demo/video_sampling.py`
- CLI: `python scripts/sampling/simple_video_sample.py --version svd_xt`
- Gradio: `python -m scripts.demo.gradio_app`

Sources: [README.md:107-118]()

## SV3D (Multi-View Generation)

SV3D generates orbital multi-view videos from a single image, producing 21 frames showing an object from different viewing angles.

**SV3D Multi-View Generation Pipeline**
```mermaid
graph TB
    InputImage["Input Image
    576×576 white background"] --> VAE["AutoencodingEngine encoder"]
    
    InputImage --> ImageEmbed["FrozenOpenCLIPImageEmbedder
    Image conditioning"]
    
    VAE --> LatentSpace["Latent Representation"]
    ImageEmbed --> Conditioner["GeneralConditioner"]
    
    CameraParams["Camera Parameters
    azimuth, elevation"] --> CameraEmbed["Timestep embedders
    azimuth_deg, elevation_deg"]
    
    CameraEmbed --> Conditioner
    
    Conditioner --> Context["Conditioning context"]
    
    LatentSpace --> VideoUNet["VideoUNet with
    PostHocSpatialTransformerWithTimeMixing"]
    
    Context --> VideoUNet
    
    VideoUNet --> LatentFrames["21 latent frames"]
    
    LatentFrames --> Decoder["AutoencodingEngine decoder"]
    
    Decoder --> MultiViewVideo["21-frame orbital video
    576×576"]
```

**Architecture:**

The key architectural component is `PostHocSpatialTransformerWithTimeMixing` from [sgm/modules/spacetime_attention.py:155-350](), which implements:

1. **Spatial Attention** via standard `BasicTransformerBlock`: Processes each frame independently for spatial coherence
2. **Temporal Mixing** via `BasicTransformerTimeMixBlock`: Integrates information across frames for temporal consistency
3. **Alpha Blending**: Combines spatial and temporal features using learned or fixed merge factors

**Model Variants:**

| Model | Camera Control | Checkpoint | Usage |
|-------|----------------|------------|-------|
| SV3D_u | None (fixed orbital path) | `sv3d_u.safetensors` | `python scripts/sampling/simple_video_sample.py --input_path <image> --version sv3d_u` |
| SV3D_p | Elevation and azimuth arrays | `sv3d_p.safetensors` | `python scripts/sampling/simple_video_sample.py --input_path <image> --version sv3d_p --elevations_deg 10.0` |

**SV3D_p Camera Conditioning:**
- `elevations_deg`: Single value for static orbit (e.g., `10.0`) or array of 21 values for dynamic elevation
- `azimuths_deg`: Array of 21 azimuth values in degrees [0, 360] in sorted order
- Uses `TimestepEmbedder` from [sgm/modules/diffusionmodules/util.py]() to encode camera angles

**Configuration Files:**
- SV3D_u: [scripts/sampling/configs/sv3d_u.yaml]()
- SV3D_p: [scripts/sampling/configs/sv3d_p.yaml]()

Sources: [README.md:73-93](), [sgm/modules/spacetime_attention.py:155-350]()

## SV4D (4D Generation)

SV4D synthesizes novel-view videos from input videos, generating multiple camera perspectives of a dynamic scene. The repository includes two versions with different architectures and capabilities.

### SV4D (Original)

The original SV4D generates 40 frames (5 temporal frames × 8 camera views) at 576×576 resolution.

**SV4D Three-Stage Generation Process**
```mermaid
graph TB
    InputVideo["Input Video
    21 frames 576×576"] --> ExtractFrame["Extract frame 0"]
    
    ExtractFrame --> SV3D["SV3D Model
    sv3d_u.safetensors or sv3d_p.safetensors"]
    
    SV3D --> MultiView["21 multi-view frames
    Subsample to 9 views"]
    
    InputVideo --> PrepCond["Prepare Conditioning
    cond_motion: view 0 frames
    cond_view: time 0 views"]
    
    MultiView --> PrepCond
    
    PrepCond --> AnchorGen["Stage 1: Anchor Frame Generation
    SV4D generates sparse 5×8 grid
    frames 4,8,12,16,20 × 8 views"]
    
    AnchorGen --> ImgMatrix["img_matrix 21×9
    Sparse population"]
    
    ImgMatrix --> DenseSampling["Stage 2: Dense Sampling
    Sliding 5-frame windows
    Alternating forward/backward conditioning
    do_sample_per_step function"]
    
    DenseSampling --> LatentMatrix["Complete latent_matrix 21×9"]
    
    LatentMatrix --> Decode["decode_latents
    VAE decoder"]
    
    Decode --> Output["21 frames × 9 views
    Novel-view video"]
```

**Architecture:**

Uses `PostHocSpatialTransformerWithTimeMixingAndMotion` from [sgm/modules/spacetime_attention.py:352-625](), which extends SV3D's attention with motion handling:

1. **Spatial Attention** (from `BasicTransformerBlock`): Standard self-attention over spatial dimensions
2. **Camera Attention** (from `time_mix_blocks`): Attention across different camera views at same time
3. **Motion Attention** (from `motion_blocks`): Attention across temporal frames for same view

The `forward` method [sgm/modules/spacetime_attention.py:503-625]() processes features through:
- Rearranging tensors between `(b*t*v, h*w, c)` spatial layout and `(b*v, t, c)` temporal layout
- Applying camera embeddings via `time_mix_time_embed` 
- Applying motion embeddings via `time_mix_motion_embed`

**Key Parameters:**
- `encoding_t=8`: Number of frames to encode simultaneously (reduce for low VRAM)
- `decoding_t=4`: Number of frames to decode simultaneously (reduce for low VRAM)
- `num_steps=20`: Diffusion sampling steps (increase to 50 for better quality)

**Usage:**
```bash
# Requires both SV3D and SV4D checkpoints
python scripts/sampling/simple_video_sample_4d.py \
  --input_path assets/sv4d_videos/test_video1.mp4 \
  --sv3d_version sv3d_u \
  --num_steps 20
```

**Limitations:**
- Requires SV3D for multi-view generation of first frame
- Sensitive to SV3D quality issues
- Less robust to self-occlusions

Sources: [README.md:48-70](), [sgm/modules/spacetime_attention.py:352-625]()

### SV4D 2.0 (Enhanced)

Released May 2025, SV4D 2.0 is an enhanced video-to-4D model with improved quality and no SV3D dependency.

**Key Improvements:**
- **Higher Fidelity**: Sharper details during motion, better spatiotemporal consistency
- **No SV3D Dependency**: Does not require reference multi-views from SV3D
- **Better Generalization**: Works better on real-world videos with complex backgrounds
- **Robust to Self-Occlusions**: More stable when objects occlude themselves

**Model Variants:**

| Model | Output | Training Resolution | Checkpoint |
|-------|--------|---------------------|------------|
| SV4D 2.0 (4-view) | 12 frames × 4 views | 576×576 | `sv4d2.safetensors` |
| SV4D 2.0 (8-view) | 5 frames × 8 views | 576×576 | `sv4d2_8views.safetensors` |

**Architecture:**

Uses the same `PostHocSpatialTransformerWithTimeMixingAndMotion` attention architecture as original SV4D, but with:
- Modified conditioning that doesn't require SV3D reference views
- Direct processing of input video for both view and motion conditioning
- Autoregressive generation for videos longer than 12 frames

**Autoregressive Generation:**
For 21-frame videos, the model generates 12 frames at a time and uses the previous generation as conditioning views for remaining frames.

**Usage:**
```bash
# 4-view model (default)
python scripts/sampling/simple_video_sample_4d2.py \
  --input_path assets/sv4d_videos/camel.gif \
  --output_folder outputs

# 8-view model
python scripts/sampling/simple_video_sample_4d2.py \
  --model_path checkpoints/sv4d2_8views.safetensors \
  --input_path assets/sv4d_videos/chest.gif
```

**Optional Preprocessing:**
- `--remove_bg=True`: Use [rembg](https://github.com/danielgatis/rembg) for background removal
- Alternative: Use [Clipdrop](https://clipdrop.co/) or [SAM2](https://github.com/facebookresearch/segment-anything-2) for higher quality segmentation

**Memory Management:**
- `--encoding_t=1`: Encode 1 frame at a time (low VRAM)
- `--decoding_t=1`: Decode 1 frame at a time (low VRAM)
- `--img_size=512`: Lower resolution for constrained memory

Sources: [README.md:8-45]()

## Model Configuration System

All models instantiate the `DiffusionEngine` class from [sgm/models/diffusion.py]() via YAML configuration files using the `instantiate_from_config` function from [sgm/util.py]().

**Configuration Structure and Loading**
```mermaid
graph TB
    YAMLFile["YAML Config File
    scripts/sampling/configs/*.yaml"] --> LoadConfig["load_model_from_config
    scripts/util/util.py"]
    
    LoadConfig --> ParseYAML["OmegaConf.load
    Parse YAML structure"]
    
    ParseYAML --> ModelSection["model.params"]
    ParseYAML --> SamplerSection["sampler_config"]
    ParseYAML --> CondSection["conditioner_config"]
    
    ModelSection --> NetworkCfg["network_config
    __target__: sgm.modules.diffusionmodules.video_model.VideoUNet"]
    
    ModelSection --> FirstStageCfg["first_stage_config
    __target__: sgm.models.autoencoder.AutoencodingEngine"]
    
    ModelSection --> DenoiserCfg["denoiser_config
    __target__: sgm.modules.diffusionmodules.denoiser.Denoiser"]
    
    NetworkCfg --> InstantiateNet["instantiate_from_config"]
    FirstStageCfg --> InstantiateFS["instantiate_from_config"]
    DenoiserCfg --> InstantiateD["instantiate_from_config"]
    CondSection --> InstantiateCond["instantiate_from_config"]
    
    InstantiateNet --> DiffusionEngine["DiffusionEngine instance"]
    InstantiateFS --> DiffusionEngine
    InstantiateD --> DiffusionEngine
    InstantiateCond --> DiffusionEngine
    
    DiffusionEngine --> LoadWeights["load_state_dict
    Load .safetensors checkpoint"]
    
    LoadWeights --> ReadyModel["Ready for inference"]
```

**Example Configuration Structure (SV3D_u):**

```yaml
model:
  target: sgm.models.diffusion.DiffusionEngine
  params:
    network_config:
      target: sgm.modules.diffusionmodules.video_model.VideoUNet
      params:
        num_frames: 21
        adm_in_channels: 256
    
    conditioner_config:
      target: sgm.modules.GeneralConditioner
      params:
        emb_models:
          - input_key: cond_frames_without_noise
            target: sgm.modules.encoders.modules.FrozenOpenCLIPImageEmbedder
          
          - input_key: cond_aug
            target: sgm.modules.encoders.modules.ConcatTimestepEmbedderND
    
    first_stage_config:
      target: sgm.models.autoencoder.AutoencodingEngine
      params:
        encoder_config:
          target: sgm.modules.diffusionmodules.model.Encoder
        decoder_config:
          target: sgm.modules.diffusionmodules.model.Decoder
    
    sampler_config:
      target: sgm.modules.diffusionmodules.sampling.EulerEDMSampler
      params:
        num_steps: 20
        discretization_config:
          target: sgm.modules.diffusionmodules.discretizer.EDMDiscretization
        guider_config:
          target: sgm.modules.diffusionmodules.guiders.LinearPredictionGuider
```

**Configuration File Locations:**
- SDXL: [scripts/sampling/configs/sdxl.yaml]() (example inference config)
- SVD: [scripts/sampling/configs/svd.yaml](), [scripts/sampling/configs/svd_xt.yaml]()
- SV3D: [scripts/sampling/configs/sv3d_u.yaml](), [scripts/sampling/configs/sv3d_p.yaml]()
- SV4D: Defined in [scripts/sampling/simple_video_sample_4d.py]()
- SV4D 2.0: Defined in [scripts/sampling/simple_video_sample_4d2.py]()

**Key Configuration Parameters:**

| Parameter | Location | Purpose |
|-----------|----------|---------|
| `network_config.target` | `model.params` | Specifies UNet class (e.g., `VideoUNet`) |
| `conditioner_config.emb_models` | `model.params` | List of conditioning embedders |
| `first_stage_config` | `model.params` | VAE encoder/decoder configuration |
| `sampler_config` | Top level | Sampling algorithm and guidance |
| `num_frames` | `network_config.params` | Video length for video models |

Sources: [README.md:153-159](), [README.md:347-375]()

## Model Checkpoints

The models' weights are available through Hugging Face:

| Model | Checkpoint Link |
|-------|----------------|
| SDXL-base-1.0 | [stabilityai/stable-diffusion-xl-base-1.0](https://huggingface.co/stabilityai/stable-diffusion-xl-base-1.0) |
| SDXL-refiner-1.0 | [stabilityai/stable-diffusion-xl-refiner-1.0](https://huggingface.co/stabilityai/stable-diffusion-xl-refiner-1.0) |
| SD-Turbo | [stabilityai/sd-turbo](https://huggingface.co/stabilityai/sd-turbo) |
| SVD | [stabilityai/stable-video-diffusion-img2vid](https://huggingface.co/stabilityai/stable-video-diffusion-img2vid) |
| SVD-XT | [stabilityai/stable-video-diffusion-img2vid-xt](https://huggingface.co/stabilityai/stable-video-diffusion-img2vid-xt) |
| SV3D | [stabilityai/sv3d](https://huggingface.co/stabilityai/sv3d) |
| SV4D | [stabilityai/sv4d](https://huggingface.co/stabilityai/sv4d) |

Sources: [README.md:207-220](), [README.md:227-229](), [README.md:57-58](), [README.md:72-76](), [README.md:35](), [README.md:9]()

---

