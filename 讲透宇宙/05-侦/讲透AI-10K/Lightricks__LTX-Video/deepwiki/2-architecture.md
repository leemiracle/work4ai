<!-- source: DeepWiki mcp.deepwiki.com · repo Lightricks/LTX-Video · page 2 Architecture · fetched 2026-11-19 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ltx_video/pipelines/pipeline_ltx_video.py](ltx_video/pipelines/pipeline_ltx_video.py)

</details>



This document provides a comprehensive overview of the LTX-Video system architecture, focusing on the core pipeline components, model interactions, and data flow patterns. The architecture centers around diffusion-based video generation with sophisticated conditioning mechanisms and multi-scale processing capabilities.

For information about specific usage patterns and configuration options, see [Usage Guide](#3). For details about individual model components, see [Transformer3D Model](#2.2), [Video Autoencoder](#2.4), and [Rectified Flow Scheduler](#2.5).

## Core Pipeline Architecture

The LTX-Video system is built around two primary pipeline classes that orchestrate the video generation process. The `LTXVideoPipeline` serves as the main inference engine, while `LTXMultiScalePipeline` provides enhanced resolution capabilities through multi-pass generation.

### LTXVideoPipeline Structure

```mermaid
graph TB
    subgraph "LTXVideoPipeline"
        init["__init__()"]
        call["__call__()"]
        encode["encode_prompt()"]
        prepare_latents["prepare_latents()"]
        prepare_cond["prepare_conditioning()"]
        denoise["denoising_step()"]
    end
    
    subgraph "Core Components"
        vae["CausalVideoAutoencoder"]
        transformer["Transformer3DModel"]
        scheduler["DPMSolverMultistepScheduler"]
        text_encoder["T5EncoderModel"]
        tokenizer["T5Tokenizer"]
        patchifier["Patchifier"]
    end
    
    subgraph "Prompt Enhancement"
        caption_model["prompt_enhancer_image_caption_model"]
        caption_proc["prompt_enhancer_image_caption_processor"]
        llm_model["prompt_enhancer_llm_model"]
        llm_tokenizer["prompt_enhancer_llm_tokenizer"]
    end
    
    init --> vae
    init --> transformer
    init --> scheduler
    init --> text_encoder
    init --> tokenizer
    init --> patchifier
    
    call --> encode
    call --> prepare_latents
    call --> prepare_cond
    call --> denoise
    
    encode --> text_encoder
    encode --> tokenizer
    
    prepare_latents --> vae
    prepare_cond --> vae
    prepare_cond --> patchifier
    
    denoise --> scheduler
    denoise --> transformer
```

**Sources:** [ltx_video/pipelines/pipeline_ltx_video.py:213-296](), [ltx_video/pipelines/pipeline_ltx_video.py:754-1342]()

The `LTXVideoPipeline` class extends `DiffusionPipeline` and manages the complete video generation workflow. Key architectural features include:

- **Component Registration**: All models are registered via `register_modules()` for proper device management and serialization
- **Scale Factor Calculation**: Automatic computation of `video_scale_factor` and `vae_scale_factor` from the VAE configuration
- **Device Management**: Sophisticated CPU/GPU offloading with `model_cpu_offload_seq` for memory optimization
- **Aspect Ratio Binning**: Support for various aspect ratios through `ASPECT_RATIO_1024_BIN` and `ASPECT_RATIO_512_BIN`

### Multi-Scale Pipeline Extension

```mermaid
graph TB
    subgraph "LTXMultiScalePipeline"
        multiscale_init["__init__(video_pipeline, latent_upsampler)"]
        multiscale_call["__call__(downscale_factor, first_pass, second_pass)"]
        upsample["_upsample_latents()"]
    end
    
    subgraph "First Pass"
        first_gen["LTXVideoPipeline.__call__()"]
        first_latents["Low Resolution Latents"]
    end
    
    subgraph "Upsampling"
        upsampler["LatentUpsampler"]
        adain["adain_filter_latent()"]
    end
    
    subgraph "Second Pass"
        second_gen["LTXVideoPipeline.__call__()"]
        final_output["High Resolution Output"]
    end
    
    multiscale_call --> first_gen
    first_gen --> first_latents
    first_latents --> upsample
    upsample --> upsampler
    upsampler --> adain
    adain --> second_gen
    second_gen --> final_output
```

**Sources:** [ltx_video/pipelines/pipeline_ltx_video.py:1776-1850](), [ltx_video/pipelines/pipeline_ltx_video.py:1745-1773]()

## Model Component Integration

The architecture integrates multiple specialized models through a carefully orchestrated pipeline. Each component serves a specific role in the video generation process.

### Component Interaction Flow

```mermaid
graph LR
    subgraph "Text Processing"
        prompt["User Prompt"]
        enhance["generate_cinematic_prompt()"]
        tokenize["T5Tokenizer.tokenize()"]
        encode_text["T5EncoderModel.forward()"]
        embeddings["Text Embeddings"]
    end
    
    subgraph "Latent Preparation"
        media["Media Items"]
        vae_encode["vae_encode()"]
        init_latents["Initial Latents"]
        conditioning["prepare_conditioning()"]
        patchify["patchifier.patchify()"]
        tokens["Latent Tokens"]
    end
    
    subgraph "Denoising Loop"
        noise_pred["transformer.forward()"]
        guidance["CFG + STG"]
        step["scheduler.step()"]
        denoise["denoising_step()"]
    end
    
    subgraph "Output Generation"
        unpatchify["patchifier.unpatchify()"]
        vae_decode["vae_decode()"]
        output["Final Video"]
    end
    
    prompt --> enhance
    enhance --> tokenize
    tokenize --> encode_text
    encode_text --> embeddings
    
    media --> vae_encode
    vae_encode --> init_latents
    init_latents --> conditioning
    conditioning --> patchify
    patchify --> tokens
    
    tokens --> noise_pred
    embeddings --> noise_pred
    noise_pred --> guidance
    guidance --> step
    step --> denoise
    denoise --> tokens
    
    tokens --> unpatchify
    unpatchify --> vae_decode
    vae_decode --> output
```

**Sources:** [ltx_video/pipelines/pipeline_ltx_video.py:1017-1037](), [ltx_video/pipelines/pipeline_ltx_video.py:1069-1093](), [ltx_video/pipelines/pipeline_ltx_video.py:1112-1287]()

### Key Integration Points

| Component | Integration Method | Key Methods |
|-----------|-------------------|-------------|
| `CausalVideoAutoencoder` | Direct instantiation | `vae_encode()`, `vae_decode()` |
| `Transformer3DModel` | Registered module | `forward()`, `create_skip_layer_mask()` |
| `T5EncoderModel` | Registered module | `forward()` with attention masks |
| `Patchifier` | Registered module | `patchify()`, `unpatchify()` |
| `DPMSolverMultistepScheduler` | Registered module | `step()`, `scale_model_input()` |

## Data Flow and Tensor Transformations

The pipeline processes data through several distinct transformation stages, each with specific tensor shapes and requirements.

### Tensor Shape Evolution

```mermaid
graph TB
    subgraph "Input Processing"
        input_video["Input Video<br/>(b, 3, f, h, w)"]
        vae_encode_op["VAE Encode"]
        latents["Latents<br/>(b, c, f_l, h_l, w_l)"]
    end
    
    subgraph "Conditioning Integration"
        cond_items["ConditioningItem[]"]
        prepare_cond_op["prepare_conditioning()"]
        cond_latents["Conditioned Latents<br/>(b, c, f_l, h_l, w_l)"]
        cond_mask["Conditioning Mask<br/>(b, f_l, h_l, w_l)"]
    end
    
    subgraph "Patchification"
        patchify_op["patchifier.patchify()"]
        tokens["Tokens<br/>(b, n, c)"]
        coords["Pixel Coordinates<br/>(b, 3, n)"]
    end
    
    subgraph "Denoising"
        noise_pred_op["transformer.forward()"]
        noise_pred["Noise Prediction<br/>(b, n, c)"]
        scheduler_op["scheduler.step()"]
        denoised["Denoised Tokens<br/>(b, n, c)"]
    end
    
    subgraph "Output Generation"
        unpatchify_op["patchifier.unpatchify()"]
        final_latents["Final Latents<br/>(b, c, f_l, h_l, w_l)"]
        vae_decode_op["VAE Decode"]
        output_video["Output Video<br/>(b, 3, f, h, w)"]
    end
    
    input_video --> vae_encode_op
    vae_encode_op --> latents
    
    cond_items --> prepare_cond_op
    latents --> prepare_cond_op
    prepare_cond_op --> cond_latents
    prepare_cond_op --> cond_mask
    
    cond_latents --> patchify_op
    patchify_op --> tokens
    patchify_op --> coords
    
    tokens --> noise_pred_op
    coords --> noise_pred_op
    noise_pred_op --> noise_pred
    noise_pred --> scheduler_op
    scheduler_op --> denoised
    
    denoised --> unpatchify_op
    unpatchify_op --> final_latents
    final_latents --> vae_decode_op
    vae_decode_op --> output_video
```

**Sources:** [ltx_video/pipelines/pipeline_ltx_video.py:673-701](), [ltx_video/pipelines/pipeline_ltx_video.py:1379-1583](), [ltx_video/pipelines/pipeline_ltx_video.py:1297-1342]()

### Critical Shape Calculations

The pipeline performs several important shape calculations to ensure tensor compatibility:

- **Latent Dimensions**: `latent_height = height // vae_scale_factor`, `latent_width = width // vae_scale_factor`
- **Temporal Scaling**: `latent_num_frames = num_frames // video_scale_factor + 1` (for causal VAE)
- **Patch Token Count**: Determined by `patchifier.patchify()` based on spatial and temporal patch sizes
- **Conditioning Tokens**: Additional tokens prepended based on `conditioning_items`

## Conditioning System Architecture

The conditioning system supports multiple types of video conditioning through a flexible `ConditioningItem` framework that handles spatial and temporal positioning.

### ConditioningItem Structure

```mermaid
graph TB
    subgraph "ConditioningItem"
        media_item["media_item: torch.Tensor<br/>(b, 3, f, h, w)"]
        frame_num["media_frame_number: int"]
        strength["conditioning_strength: float"]
        pos_x["media_x: Optional[int]"]
        pos_y["media_y: Optional[int]"]
    end
    
    subgraph "Conditioning Processing"
        resize["_resize_conditioning_item()"]
        spatial_pos["_get_latent_spatial_position()"]
        vae_encode_cond["vae_encode()"]
        non_first["_handle_non_first_conditioning_sequence()"]
    end
    
    subgraph "Integration Methods"
        first_frame["First Frame<br/>Direct latent replacement"]
        middle_frame["Middle Frame<br/>Extra token concatenation"]
        sequence["Sequence<br/>Mixed handling"]
    end
    
    media_item --> resize
    pos_x --> spatial_pos
    pos_y --> spatial_pos
    frame_num --> non_first
    strength --> first_frame
    strength --> middle_frame
    strength --> sequence
    
    resize --> vae_encode_cond
    spatial_pos --> first_frame
    vae_encode_cond --> non_first
    non_first --> middle_frame
    non_first --> sequence
```

**Sources:** [ltx_video/pipelines/pipeline_ltx_video.py:194-211](), [ltx_video/pipelines/pipeline_ltx_video.py:1379-1583](), [ltx_video/pipelines/pipeline_ltx_video.py:1649-1722]()

### Conditioning Strategy Implementation

The system implements different conditioning strategies based on frame position:

1. **First Frame Conditioning** (`media_frame_number == 0`):
   - Direct replacement of initial latents using `torch.lerp()`
   - Spatial positioning through `_get_latent_spatial_position()`
   - Latent border stripping for better alignment

2. **Middle Frame Conditioning** (`media_frame_number > 0`):
   - Sequence handling via `_handle_non_first_conditioning_sequence()`
   - Extra token concatenation for single frames
   - Prefix latent management with configurable strategies

3. **Conditioning Mask Generation**:
   - Per-token conditioning strength in `conditioning_mask`
   - Timestep-dependent denoising control
   - Integration with `denoising_step()` for selective processing

## Guidance and Sampling Control

The pipeline implements sophisticated guidance mechanisms including Classifier-Free Guidance (CFG) and Spatiotemporal Guidance (STG) with dynamic parameter scheduling.

### Guidance Architecture

```mermaid
graph TB
    subgraph "Guidance Parameters"
        guidance_scale["guidance_scale: List[float]"]
        stg_scale["stg_scale: List[float]"]
        rescaling_scale["rescaling_scale: List[float]"]
        guidance_timesteps["guidance_timesteps: List[int]"]
        skip_block_list["skip_block_list: List[List[int]]"]
    end
    
    subgraph "Parameter Mapping"
        mapping["guidance_mapping"]
        scale_expansion["Scale List Expansion"]
        timestep_alignment["Timestep Alignment"]
    end
    
    subgraph "Guidance Execution"
        cfg["Classifier-Free Guidance"]
        stg["Spatiotemporal Guidance"]
        rescale["Noise Rescaling"]
        cfg_star["CFG* Rescaling"]
    end
    
    subgraph "Conditioning Paths"
        uncond["Unconditional Path"]
        text["Text Conditional Path"]
        text_perturb["Text Perturbed Path"]
    end
    
    guidance_scale --> mapping
    stg_scale --> mapping
    rescaling_scale --> mapping
    guidance_timesteps --> mapping
    
    mapping --> scale_expansion
    scale_expansion --> timestep_alignment
    
    timestep_alignment --> cfg
    timestep_alignment --> stg
    timestep_alignment --> rescale
    
    cfg --> cfg_star
    
    uncond --> cfg
    text --> cfg
    text --> stg
    text_perturb --> stg
```

**Sources:** [ltx_video/pipelines/pipeline_ltx_video.py:955-997](), [ltx_video/pipelines/pipeline_ltx_video.py:1217-1259]()

### Guidance Implementation Details

The guidance system operates through conditional model evaluation:

- **Triple Evaluation**: For combined CFG+STG, the model evaluates `[uncond, text, text_perturb]` conditions
- **Skip Layer Integration**: STG uses `skip_layer_mask` from `transformer.create_skip_layer_mask()`
- **Dynamic Scheduling**: Parameters can vary per timestep through `guidance_mapping`
- **Noise Rescaling**: Maintains noise statistics through `rescaling_scale` application

The denoising loop [ltx_video/pipelines/pipeline_ltx_video.py:1112-1287]() orchestrates these components with careful batch management and memory optimization for different guidance configurations.

---

