<!-- source: DeepWiki mcp.deepwiki.com · repo AUTOMATIC1111/stable-diffusion-webui · page 4 Image Generation Pipeline · fetched 2026-11-19 -->

# Image Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/img2img.py](modules/img2img.py)
- [modules/processing.py](modules/processing.py)
- [modules/sd_samplers.py](modules/sd_samplers.py)
- [modules/shared.py](modules/shared.py)
- [modules/txt2img.py](modules/txt2img.py)
- [modules/ui.py](modules/ui.py)

</details>



This document explains the core pipeline that transforms prompts or input images into generated images in the Stable Diffusion Web UI. It covers the processing workflow, key components, and how they interact to create images from text prompts (txt2img) or modify existing images (img2img).

For information about model management, see [Model Management](#5). For extension integration with the pipeline, see [Extension System](#6). For UI controls related to image generation, see [Image Generation Controls](#3.2).

## 1. Pipeline Overview

The image generation pipeline in Stable Diffusion Web UI orchestrates the process of converting user inputs (prompts and parameters) into generated images. The pipeline handles both text-to-image and image-to-image workflows through a unified architecture with specialized components.

```mermaid
flowchart TD
    User(User Input) --> UI[Web UI / API]
    UI --> Processing(Processing Setup)
    
    subgraph "Pipeline Core"
        Processing -->|creates| StableDiffusionProcessing[StableDiffusionProcessing]
        StableDiffusionProcessing -.->|variants| SDPTxt2Img[StableDiffusionProcessingTxt2Img]
        StableDiffusionProcessing -.->|variants| SDPImg2Img[StableDiffusionProcessingImg2Img]
        
        SDPTxt2Img --> process_images
        SDPImg2Img --> process_images
        
        process_images --> process_images_inner
        process_images_inner --> sample
        
        sample --> Sampler[Sampler Object]
        Sampler --> CFGDenoiser[CFGDenoiser]
    end
    
    subgraph "Model Components"
        StableDiffusionModel[SD Model] --> CLIP[Text Encoder/CLIP]
        StableDiffusionModel --> UNet[UNet]
        StableDiffusionModel --> VAE[VAE]
        
        CFGDenoiser --> UNet
        CLIP -.-> StableDiffusionProcessing
        process_images_inner --> VAE
    end
    
    subgraph "Script Integration"
        Scripts[Scripts System] -.-> process_images
        Scripts -.-> StableDiffusionProcessing
    end
    
    process_images_inner --> Results[Generated Images]
    Results --> UI
```

The pipeline follows these key steps:
1. User submits a generation request through the UI or API
2. A processing object is created with appropriate parameters
3. The `process_images()` function handles model setup and processing
4. The sampler progressively denoises the latent representation
5. The VAE decoder transforms the latent representation into an image
6. Results are returned to the user interface

Sources: [modules/processing.py:819-863](), [modules/txt2img.py:102-120](), [modules/img2img.py:152-253]()

## 2. Processing Classes

The pipeline uses a hierarchy of processing classes to handle different generation tasks:

```mermaid
classDiagram
    class StableDiffusionProcessing {
        +prompt: str
        +negative_prompt: str
        +width: int
        +height: int
        +steps: int
        +cfg_scale: float
        +sampler_name: str
        +seed: int
        +batch_size: int
        +n_iter: int
        +setup_prompts()
        +sample()
        +get_conds()
        +close()
    }
    
    class StableDiffusionProcessingTxt2Img {
        +enable_hr: bool
        +denoising_strength: float
        +hr_scale: float
        +hr_upscaler: str
        +hr_second_pass_steps: int
        +calculate_target_resolution()
    }
    
    class StableDiffusionProcessingImg2Img {
        +init_images: list
        +resize_mode: int
        +denoising_strength: float
        +mask: Image
        +inpainting_fill: int
        +inpaint_full_res: bool
        +inpaint_full_res_padding: int
    }
    
    StableDiffusionProcessing <|-- StableDiffusionProcessingTxt2Img
    StableDiffusionProcessing <|-- StableDiffusionProcessingImg2Img
    
    class Processed {
        +images: list
        +prompt: str
        +seed: int
        +info: str
        +width: int
        +height: int
        +infotext(p, index)
        +js()
    }
```

### 2.1. StableDiffusionProcessing

The base processing class contains shared functionality and parameters for all generation types:

- **Purpose**: Encapsulates generation parameters and provides methods for the generation process
- **Key fields**: 
  - Generation parameters (width, height, cfg_scale, steps, etc.)
  - Prompt and negative prompt
  - Model references and cache
- **Key methods**:
  - `setup_prompts()`: Prepares all prompts for batch processing
  - `get_conds()`: Gets conditioning tensors for positive and negative prompts
  - `sample()`: Abstract method implemented by subclasses to perform sampling
  - `close()`: Cleanup method to free resources

Sources: [modules/processing.py:137-240](), [modules/processing.py:398-416]()

### 2.2. Specialized Processing Classes

#### StableDiffusionProcessingTxt2Img
Handles text-to-image generation with additional support for high-resolution fix:

- **Specific fields**:
  - `enable_hr`: Enables high-resolution refinement pass
  - `hr_scale`: Scale factor for high-resolution
  - `hr_upscaler`: Upscaler to use for high-resolution
  - `hr_second_pass_steps`: Steps for the high-resolution refinement pass

#### StableDiffusionProcessingImg2Img
Handles image-to-image transformation:

- **Specific fields**:
  - `init_images`: List of input images to process
  - `denoising_strength`: Controls how much to preserve of the original image
  - `mask`: Optional mask for inpainting
  - `inpainting_fill`: Method to fill masked areas before processing
  - `resize_mode`: How to handle resizing of input images

Sources: [modules/processing.py:136-240]()

## 3. Core Pipeline Execution

The central function in the pipeline is `process_images()`, which orchestrates the entire generation process:

```mermaid
sequenceDiagram
    participant UI as UI/API
    participant process_images
    participant scripts as Script System
    participant process_inner as process_images_inner
    participant model as SD Model
    participant sampler as Sampler
    
    UI->>+process_images: Call with processing object
    process_images->>scripts: before_process(p)
    
    process_images->>model: Apply token merging
    process_images->>+process_inner: Call inner processing
    
    process_inner->>model: Load model if needed
    process_inner->>process_inner: Setup seeds & prompts
    process_inner->>scripts: process(p)
    
    process_inner->>process_inner: Create latent tensors
    
    loop For each batch
        process_inner->>+sampler: Sample
        sampler->>-process_inner: Return latents
        process_inner->>model: Decode latents to images
        process_inner->>process_inner: Post-process images
    end
    
    process_inner->>-process_images: Return Processed object
    
    process_images->>model: Clean up token merging
    process_images->>-UI: Return results
```

### 3.1. Process Images Function

The `process_images()` function is the entry point for all image generation:

1. It handles script callbacks before processing starts
2. Applies override settings and token merging
3. Calls the inner processing loop
4. Cleans up and restores any override settings

Sources: [modules/processing.py:819-863]()

### 3.2. Process Images Inner

The `process_images_inner()` function contains the main generation loop:

1. Sets up seeds and prompts for batch processing
2. Initializes the processing object and runs script callbacks
3. Creates random latent tensors as starting points
4. Loops through batches, calling the sampler for each batch
5. Decodes the latent representations to images
6. Applies post-processing like face restoration
7. Returns a `Processed` object with results

Sources: [modules/processing.py:863-918](), [modules/processing.py:919-1045]()

## 4. Sampling Process

The sampling process is where the actual image generation occurs, progressively denoising random latents into coherent images.

```mermaid
flowchart TD
    sample[p.sample] --> create_random[Create random tensors]
    create_random --> setup_conds[Setup prompt conditioning]
    
    setup_conds --> get_sampler[Get sampler for model]
    get_sampler --> CFGDenoiser[Create CFG denoiser]
    
    CFGDenoiser --> sample_loop[Sampling loop]
    sample_loop --> result_latents[Resulting latents]
    
    result_latents --> decode[Decode via VAE]
    decode --> post_process[Post-process images]
    
    subgraph "Sampling Loop"
        CFGDenoiser --> |per step| UNet[UNet predictions]
        UNet --> |noise prediction| NextLatent[Update latent]
        NextLatent --> |until done| FinalLatent[Final denoised latent]
    end
```

### 4.1. Samplers

The Web UI supports various sampling algorithms, each with different characteristics:

- **K-Diffusion samplers**: DPM++ 2M, Euler a, DPM++ SDE, etc.
- **DDIM-based samplers**: DDIM, PLMS
- **LCM samplers**: Fast specialized samplers

Samplers are selected via the UI, and the appropriate sampler object is constructed by the `create_sampler()` function. Each sampler implements a different algorithm for the denoising process.

Sources: [modules/sd_samplers.py:11-16](), [modules/sd_samplers.py:33-44]()

### 4.2. Conditioning

The conditioning process is what guides the generation based on prompts:

1. Text prompts (positive and negative) are processed by the CLIP text encoder
2. For img2img, additional image conditioning is created from input images
3. Classifier-Free Guidance (CFG) is applied using both positive and negative conditioning
4. The `CFGDenoiser` class combines conditioning results during the sampling process

Sources: [modules/processing.py:492-506](), [modules/processing.py:375-396]()

## 5. Text-to-Image vs. Image-to-Image

The pipeline supports two primary generation modes:

### 5.1. Text-to-Image (txt2img)

Text-to-image generation starts from random noise and is fully guided by the text prompt:

1. Random latent tensors are created as the starting point
2. Text prompts are processed into conditioning
3. The sampler denoises from pure noise to image
4. Optional high-resolution refinement pass can be applied

```mermaid
flowchart LR
    prompt[Text Prompt] --> conditioning[CLIP Conditioning]
    random[Random Noise] --> sampling[Sampling Process]
    conditioning --> sampling
    sampling --> latent[Denoised Latent]
    latent --> VAE[VAE Decoder]
    VAE --> image[Final Image]
    
    subgraph "Optional High-Res Fix"
        image --> upscale[Upscale]
        upscale --> refine[Second Sampling Pass]
        refine --> hires[High-Res Image]
    end
```

Sources: [modules/txt2img.py:14-55](), [modules/txt2img.py:102-120]()

### 5.2. Image-to-Image (img2img)

Image-to-image starts with an existing image and modifies it according to the prompt:

1. Initial image is encoded into the latent space
2. Noise is added proportional to the denoising strength
3. The sampler denoises from this partially-noised state
4. Special handling for masks when inpainting

```mermaid
flowchart LR
    image[Input Image] --> encode[VAE Encoder]
    encode --> initial_latent[Initial Latent]
    initial_latent --> add_noise[Add Noise]
    
    prompt[Text Prompt] --> conditioning[CLIP Conditioning]
    
    add_noise --> |denoising_strength| noisy_latent[Noisy Latent]
    noisy_latent --> sampling[Sampling Process]
    conditioning --> sampling
    
    sampling --> denoised[Denoised Latent]
    denoised --> VAE[VAE Decoder]
    VAE --> result[Result Image]
    
    subgraph "Inpainting Mode"
        mask[Mask] -.-> |optional| masked_encode[Masked Encoding]
        masked_encode -.-> initial_latent
    end
```

Sources: [modules/img2img.py:152-253](), [modules/processing.py:375-396]()

## 6. High-Resolution Fix

The high-resolution fix is a two-stage process used in txt2img to generate higher resolution images:

1. First, an image is generated at the base resolution
2. Then, this image is upscaled using the specified upscaler
3. Finally, a second pass of Stable Diffusion refines the upscaled image

```mermaid
sequenceDiagram
    participant p as Processing Object
    participant model as SD Model
    participant sampler as Sampler
    participant vae as VAE
    
    p->>p: Calculate target resolution
    p->>+model: First pass at base resolution
    model->>+sampler: Sampling at base res
    sampler->>-model: Return base latents
    model->>vae: Decode to image
    vae->>-p: Return base image
    
    p->>p: Upscale image with selected upscaler
    p->>+model: Second pass with hr params
    model->>+sampler: Sampling with denoising_strength
    sampler->>-model: Return refined latents
    model->>vae: Decode to final image
    vae->>-p: Return high-res image
```

The high-resolution parameters in `StableDiffusionProcessingTxt2Img` control this process:

- `enable_hr`: Enables the high-resolution pass
- `hr_scale`: Factor to scale by (e.g., 2.0 doubles both dimensions)
- `hr_upscaler`: Method to use for initial upscaling
- `denoising_strength`: How much to modify the upscaled image
- `hr_second_pass_steps`: Steps for the refinement pass
- `hr_resize_x/y`: Target dimensions for resizing

Sources: [modules/processing.py:97-100](), [modules/txt2img.py:32-44]()

## 7. Inpainting and Masking

Inpainting allows for targeted image modification using masks:

1. A mask defines which areas of the image should be modified
2. The masked areas are filled according to the inpainting method
3. Special conditioning is created that combines the original image and mask
4. The sampler preserves unmasked areas while generating content for masked regions

The Web UI supports several inpainting modes:
- Regular inpainting with a mask
- Inpaint sketch mode
- Inpaint upload mode (separate image and mask)

Sources: [modules/processing.py:337-371](), [modules/img2img.py:163-176]()

## 8. Pipeline Results

The result of the pipeline is a `Processed` object containing:

- `images`: List of generated images
- `seed`, `subseed`: Seeds used for generation
- `prompt`, `negative_prompt`: The prompts used
- `info`: Generation parameters formatted as text
- Various metadata about the generation process

This information is passed back to the UI for display and can be saved with the images as metadata.

Sources: [modules/processing.py:516-608](), [modules/processing.py:705-817]()

## 9. Extension Points

The pipeline provides several integration points for extensions:

1. **Script system**: Called at various points during processing
   - `before_process`: Before processing starts
   - `process`: During the main processing setup
   - `postprocess`: After images are generated

2. **Callback system**: Allows extensions to modify behavior at specific points
   - Token counting
   - Model loading
   - Image saving

3. **Custom samplers**: Extensions can register additional sampling methods

Sources: [modules/processing.py:820-822](), [modules/processing.py:864-916]()

## 10. Performance Considerations

The pipeline includes several optimizations:

1. **Batching**: Processing multiple images at once for efficiency
2. **Caching**: Caching conditioning results to avoid redundant computation
3. **Token merging**: Optional optimization to reduce memory usage
4. **Prompt attention**: Parse prompts with weighting to emphasize important concepts

Sources: [modules/processing.py:440-490](), [modules/processing.py:841-850]()

---

The image generation pipeline is the heart of Stable Diffusion Web UI, orchestrating the complex process of transforming text or images into new AI-generated artwork. Understanding the components and flow of this pipeline is key to effectively using and potentially extending the Web UI.

---

