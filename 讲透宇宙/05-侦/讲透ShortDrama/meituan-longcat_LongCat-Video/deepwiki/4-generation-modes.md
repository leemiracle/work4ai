<!-- source: DeepWiki mcp.deepwiki.com · repo meituan-longcat/LongCat-Video · page 4 Generation Modes · fetched 2026-11-12 -->

# Generation Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- assets/LongCat-Video-Avatar-1.5-Tech-Report.pdf
- longcat_video/pipeline_longcat_video.py

</details>



This page provides an overview of the video generation modes supported by LongCat-Video. The system supports six distinct generation capabilities:

1.  **Text-to-Video (T2V)** - Generate video from text descriptions
2.  **Image-to-Video (I2V)** - Animate static images with text guidance
3.  **Video Continuation (VC)** - Extend existing videos temporally
4.  **Long Video Generation** - Create minutes-long videos through iterative continuation
5.  **Interactive Video Generation** - Sequential generation with multiple prompts
6.  **Super-Resolution Refinement** - Upscale videos to higher resolutions

Each mode uses the same underlying `LongCatVideoTransformer3DModel` but applies different conditioning strategies, timestep manipulation, and workflow patterns. Additionally, the **LongCat-Video-Avatar** extension provides audio-driven character animation capabilities (see [LongCat-Video-Avatar](#5)).

For implementation details of the core pipeline, see [LongCatVideoPipeline](#3.2). For details on each specific generation mode, see the individual sub-pages: [Text-to-Video (T2V)](#4.1), [Image-to-Video (I2V)](#4.2), [Video Continuation (VC)](#4.3), [Long Video Generation](#4.4), [Interactive Video Generation](#4.5), and [Super-Resolution Refinement](#4.6).

## Unified Architecture

LongCat-Video uses a unified 13.6B parameter dense architecture that handles all generation modes through a single `LongCatVideoTransformer3DModel` [longcat_video/pipeline_longcat_video.py:74-80](). Rather than training separate models for each task, the system varies the conditioning approach and timestep manipulation to achieve different generation behaviors [README.md:35-36]().

All modes share the following pipeline:
1.  Text encoding via `UMT5EncoderModel` [longcat_video/pipeline_longcat_video.py:71]()
2.  Latent space preparation via `AutoencoderKLWan` [longcat_video/pipeline_longcat_video.py:72]()
3.  Iterative denoising via `LongCatVideoTransformer3DModel` [longcat_video/pipeline_longcat_video.py:74]()
4.  Video decoding via `AutoencoderKLWan` [longcat_video/pipeline_longcat_video.py:76]()

The key differentiators between modes are:
*   **Conditioning strategy**: What information is fixed (text, image, video frames)
*   **Timestep manipulation**: How timesteps are assigned to different frames
*   **KV caching**: Whether attention caches are used for efficiency [longcat_video/pipeline_longcat_video.py:840]()
*   **Noise initialization**: Pure random noise vs. partial noising of existing content

Sources: [longcat_video/pipeline_longcat_video.py:59-86](), [README.md:31-40]()

## Core Pipeline Methods

The `LongCatVideoPipeline` class implements four fundamental generation methods:

| Method | Purpose | Key Parameters | Typical Use | Line Reference |
| :--- | :--- | :--- | :--- | :--- |
| `generate_t2v()` | Text-to-video generation | `prompt`, `num_frames`, `guidance_scale` | Initial video creation | [longcat_video/pipeline_longcat_video.py:402]() |
| `generate_i2v()` | Image-to-video generation | `image`, `prompt`, `resolution` | Animating static images | [longcat_video/pipeline_longcat_video.py:612]() |
| `generate_vc()` | Video continuation | `video`, `prompt`, `num_cond_frames`, `use_kv_cache` | Extending existing videos | [longcat_video/pipeline_longcat_video.py:836]() |
| `generate_refine()` | Super-resolution | `stage1_video`, `t_thresh`, `spatial_refine_only` | 480p→720p upscaling | [longcat_video/pipeline_longcat_video.py:1097]() |

**Higher-Level Workflows**: Long video generation and interactive generation are implemented as workflows that call these core methods iteratively. See the technical report for implementation patterns [README.md:49-51]().

All methods return numpy arrays of shape `(batch_size, num_frames, height, width, channels)` when `output_type="np"`, or latent tensors when `output_type="latent"` [longcat_video/pipeline_longcat_video.py:601-608]().

Sources: [longcat_video/pipeline_longcat_video.py:402-1337](), [README.md:31-40]()

## Generation Mode Relationships

The six generation modes form a hierarchy where higher-level modes build upon lower-level ones:

### Generation Hierarchy
```mermaid
graph TB
    subgraph "Single-Stage Modes"
        T2V["Text-to-Video<br/>generate_t2v()"]
        I2V["Image-to-Video<br/>generate_i2v()"]
    end
    
    subgraph "Extension Modes"
        VC["Video Continuation<br/>generate_vc()"]
    end
    
    subgraph "Enhancement"
        SR["Super-Resolution<br/>generate_refine()"]
    end
    
    subgraph "Multi-Stage Workflows"
        LONG["Long Video<br/>Iterative VC calls"]
        INTER["Interactive Video<br/>T2V + Multiple VC calls"]
    end
    
    T2V --> LONG
    T2V --> INTER
    I2V --> LONG
    VC --> LONG
    VC --> INTER
    
    T2V --> SR
    I2V --> SR
    VC --> SR
```

Sources: [longcat_video/pipeline_longcat_video.py:402-1337](), [README.md:31-40]()

## Pipeline Architecture

Each core generation method follows this unified architecture:

### Code Entity Space Bridge
```mermaid
graph TB
    subgraph "Input Processing"
        TEXT["Text Prompt<br/>prompt: str"]
        IMAGE["Image Input<br/>PipelineImageInput"]
        VIDEO["Video Frames<br/>List[Image.Image]"]
        LOWRES["Low-Res Video<br/>stage1_video"]
    end
    
    subgraph "LongCatVideoPipeline"
        T2V["generate_t2v()"]
        I2V["generate_i2v()"]
        VC["generate_vc()"]
        SR["generate_refine()"]
    end
    
    subgraph "Shared Components"
        ENCODE["encode_prompt()"]
        PREP["prepare_latents()"]
        TIMESTEP["get_timesteps_sigmas()"]
    end
    
    subgraph "Denoising"
        DIT["LongCatVideoTransformer3DModel<br/>self.dit"]
        SCHED["FlowMatchEulerDiscreteScheduler<br/>self.scheduler"]
    end
    
    subgraph "Output"
        VAE_DEC["AutoencoderKLWan.decode()"]
        OUTPUT["Video Output<br/>np.ndarray or latents"]
    end
    
    TEXT --> T2V
    TEXT --> I2V
    TEXT --> VC
    TEXT --> SR
    IMAGE --> I2V
    VIDEO --> VC
    LOWRES --> SR
    
    T2V --> ENCODE
    I2V --> ENCODE
    VC --> ENCODE
    SR --> ENCODE
    
    ENCODE --> PREP
    IMAGE --> PREP
    VIDEO --> PREP
    LOWRES --> PREP
    
    PREP --> TIMESTEP
    TIMESTEP --> DIT
    DIT --> SCHED
    SCHED --> DIT
    
    SCHED --> VAE_DEC
    VAE_DEC --> OUTPUT
```

Sources: [longcat_video/pipeline_longcat_video.py:59-1362]()

## Mode Comparison

Each generation mode uses distinct conditioning and denoising strategies:

### Text-to-Video (T2V)
**Conditioning**: Text prompt only [longcat_video/pipeline_longcat_video.py:402]()
**Latent Initialization**: Pure random noise via `torch.randn()` [longcat_video/pipeline_longcat_video.py:236]()
**Timestep Strategy**: Uniform timesteps across all frames [longcat_video/pipeline_longcat_video.py:566]()
**Use Case**: Creating new video content from text descriptions. See [Text-to-Video (T2V)](#4.1) for details.

### Image-to-Video (I2V)
**Conditioning**: First frame image + text prompt [longcat_video/pipeline_longcat_video.py:612]()
**Latent Initialization**: First frame from image encoding, remaining frames random noise [longcat_video/pipeline_longcat_video.py:734-738]()
**Timestep Strategy**: `timestep[:, :1] = 0` to fix first frame [longcat_video/pipeline_longcat_video.py:787-797]()
**Use Case**: Animating static images. See [Image-to-Video (I2V)](#4.2) for details.

### Video Continuation (VC)
**Conditioning**: Leading video frames + text prompt [longcat_video/pipeline_longcat_video.py:836]()
**Latent Initialization**: Leading frames from video encoding, remaining frames random noise [longcat_video/pipeline_longcat_video.py:962-970]()
**Timestep Strategy**: `timestep[:, :num_cond_latents] = 0` for conditioning frames [longcat_video/pipeline_longcat_video.py:1040-1044]()
**Use Case**: Extending existing video sequences. See [Video Continuation (VC)](#4.3) for details.

### Long Video Generation
**Workflow**: Iterative calls to `generate_vc()` [README.md:36]()
**Segment Strategy**: Overlapping segments (e.g., 13-frame overlap)
**Use Case**: Creating minutes-long videos without color drift. See [Long Video Generation](#4.4) for details.

### Interactive Video Generation
**Workflow**: Initial `generate_t2v()` followed by multiple `generate_vc()` calls [README.md:50]()
**Use Case**: Creating videos with evolving content based on multiple prompts. See [Interactive Video Generation](#4.5) for details.

### Super-Resolution Refinement
**Conditioning**: Text prompt + low-resolution video [longcat_video/pipeline_longcat_video.py:1097]()
**Latent Initialization**: Upsampled low-resolution video with partial noising [longcat_video/pipeline_longcat_video.py:1218-1223]()
**Timestep Strategy**: Partial denoising from `t_thresh` (default 0.5) [longcat_video/pipeline_longcat_video.py:1259]()
**Use Case**: Upscaling low-resolution generated videos. See [Super-Resolution Refinement](#4.6) for details.

## Timestep Manipulation Comparison

### Timestep Logic Flow
```mermaid
graph LR
    subgraph "Text-to-Video"
        T2V_T["All frames:<br/>timestep = t"]
    end
    
    subgraph "Image-to-Video"
        I2V_T0["Frame 0:<br/>timestep = 0"]
        I2V_T["Frames 1+:<br/>timestep = t"]
        I2V_T0 -.fixed.-> I2V_T
    end
    
    subgraph "Video-Continuation (no cache)"
        VC_T0["Frames 0..N:<br/>timestep = 0"]
        VC_T["Frames N+1..end:<br/>timestep = t"]
        VC_T0 -.fixed.-> VC_T
    end
    
    subgraph "Video-Continuation (KV cache)"
        VC_KV["Frames 0..N:<br/>KV cached"]
        VC_T2["Frames N+1..end:<br/>timestep = t"]
        VC_KV -.cached.-> VC_T2
    end
    
    subgraph "Super-Resolution"
        SR_T0["Cond frames:<br/>timestep = 0"]
        SR_TPART["Remaining frames:<br/>timestep from t_thresh"]
        SR_T0 -.fixed.-> SR_TPART
    end
```

Sources: [longcat_video/pipeline_longcat_video.py:566](), [longcat_video/pipeline_longcat_video.py:787-789](), [longcat_video/pipeline_longcat_video.py:1040-1044](), [longcat_video/pipeline_longcat_video.py:1302-1304]()

## Latent Space Operations

All generation modes operate in a compressed latent space provided by `AutoencoderKLWan` [longcat_video/pipeline_longcat_video.py:72]():

*   **Compression Factors**: Temporal 4x, Spatial 8x [longcat_video/pipeline_longcat_video.py:83-84]().
*   **Normalization**: Latents are normalized using per-channel statistics from VAE config [longcat_video/pipeline_longcat_video.py:379-388]().
*   **Decoding**: Output is decoded back to pixel space via VAE decoder [longcat_video/pipeline_longcat_video.py:601-608]().

Sources: [longcat_video/pipeline_longcat_video.py:83-85](), [longcat_video/pipeline_longcat_video.py:215-283](), [longcat_video/pipeline_longcat_video.py:379-399]()

## Classifier-Free Guidance

All modes except Super-Resolution support classifier-free guidance (CFG) when `guidance_scale > 1.0` [longcat_video/pipeline_longcat_video.py:168]():

**Optimized CFG Formula**:
```python
st_star = optimized_scale(noise_cond, noise_uncond)
noise_pred = noise_uncond * st_star + guidance_scale * (noise_cond - noise_uncond * st_star)
```
The `optimized_scale()` method calculates an adaptive scale based on the dot product between conditional and unconditional predictions [longcat_video/pipeline_longcat_video.py:368-377]().

Sources: [longcat_video/pipeline_longcat_video.py:286-291](), [longcat_video/pipeline_longcat_video.py:368-377](), [longcat_video/pipeline_longcat_video.py:575-587]()

---

