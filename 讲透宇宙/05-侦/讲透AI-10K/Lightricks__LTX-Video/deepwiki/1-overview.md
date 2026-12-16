<!-- source: DeepWiki mcp.deepwiki.com · repo Lightricks/LTX-Video · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



LTX-Video is a DiT-based video generation system capable of producing high-quality videos in real-time. The system generates 30 FPS videos at 1216×704 resolution faster than it takes to watch them, making it the first DiT-based video generation model optimized for real-time performance. This document provides an introduction to the system's architecture, capabilities, and model variants. For installation instructions, see [Installation and Setup](#1.1), and for basic usage examples, see [Quick Start Guide](#1.2).

## System Capabilities

LTX-Video supports multiple generation modes through the `LTXVideoPipeline` and `LTXMultiScalePipeline` classes:

- **Text-to-video**: Generate videos directly from text prompts
- **Image-to-video**: Transform still images into dynamic videos using conditioning frames
- **Video extension**: Extend existing videos both forward and backward
- **Keyframe-based animation**: Create videos with multiple conditioning keyframes
- **Video-to-video transformations**: Transform existing video content
- **Multi-condition generation**: Combine multiple conditioning inputs for complex generation tasks

The system is built on a transformer-based architecture with a causal video autoencoder (`CausalVideoAutoencoder`) and rectified flow scheduler (`RectifiedFlowScheduler`).

Sources: [README.md:37-42]()

## System Architecture Overview

LTX-Video follows a modular architecture that integrates several specialized components to transform inputs into high-quality video outputs.

## System Architecture

### High-Level Pipeline Architecture

```mermaid
graph TD
    User[User] --> |"Text Prompts,\nImages,\nVideos"| Interfaces
    
    subgraph "User Interfaces"
        InferenceScript["inference.py\n(main script)"]
        ComfyUIIntegration["ComfyUI-LTXVideo\n(nodes)"]
        DiffusersAPI["Diffusers API\n(HuggingFace)"]
        OnlinePlatforms["LTX-Studio\nFal.ai\nReplicate"]
    end
    
    Interfaces --> InferenceConfig["InferenceConfig\n(dataclass)"]
    InferenceConfig --> PipelineChoice{"Pipeline Type"}
    
    PipelineChoice --> |"Standard"| LTXVideoPipeline["LTXVideoPipeline\n(main pipeline)"]
    PipelineChoice --> |"Multi-scale"| LTXMultiScalePipeline["LTXMultiScalePipeline\n(upscaling)"]
    
    subgraph "Core Components"
        LTXVideoPipeline --> T5TextEncoder["T5EncoderModel\n(text encoding)"]
        LTXVideoPipeline --> PromptEnhancer["PromptEnhancer\n(Florence-2 + Llama)"]
        LTXVideoPipeline --> Transformer3DModel["Transformer3DModel\n(main model)"]
        LTXVideoPipeline --> CausalVideoAutoencoder["CausalVideoAutoencoder\n(VAE)"]
        LTXVideoPipeline --> RectifiedFlowScheduler["RectifiedFlowScheduler\n(timestep scheduling)"]
        
        Transformer3DModel --> SymmetricPatchifier["SymmetricPatchifier\n(patch processing)"]
        Transformer3DModel --> BasicTransformerBlock["BasicTransformerBlock\n(attention layers)"]
        
        LTXMultiScalePipeline --> LatentUpsampler["LatentUpsampler\n(spatial/temporal)"]
    end
    
    CoreComponents --> OutputVideo["Generated Video\n(.mp4)"]
    OutputVideo --> User
```

Sources: [README.md:136-147]()

## Core Capabilities

### Core Pipeline Data Flow

```mermaid
flowchart TD
    A["InferenceConfig\n(user input)"] --> B["prompt_enhance\n(if enabled)"]
    B --> C["T5EncoderModel\n(__call__)"]
    C --> D["Text Embeddings\n(tensor)"]
    
    subgraph "Latent Space Processing"
        E["CausalVideoAutoencoder\n(encode)"] --> F["Latent Tensor\n(B, C, T, H, W)"]
        F --> G["SymmetricPatchifier\n(patchify)"]
        G --> H["Patch Tokens\n(B, N, D)"]
    end
    
    subgraph "Diffusion Loop"
        H --> I["RectifiedFlowScheduler\n(timesteps)"]
        I --> J["Transformer3DModel\n(forward)"]
        J --> K["BasicTransformerBlock\n(self/cross attention)"]
        K --> L["Skip Layer Strategy\n(attention optimization)"]
        L --> M["RectifiedFlowScheduler\n(step)"]
        M --> N{"timestep == 0?"}
        N -->|"No"| J
        N -->|"Yes"| O["Denoised Latents"]
    end
    
    O --> P["SymmetricPatchifier\n(unpatchify)"]
    P --> Q["CausalVideoAutoencoder\n(decode)"]
    Q --> R["Output Video\n(torch.Tensor)"]
    
    A --> E
    D --> K
```

Sources: [README.md:186-209]()

### Generation Modes

LTX-Video supports multiple generation modes, each designed for specific use cases:

| Mode | Description | Input Requirements | Command Example |
|------|-------------|-------------------|-----------------|
| Text-to-Video | Creates videos directly from text prompts | Text prompt | `python inference.py --ckpt_path 'PATH' --prompt "PROMPT"` |
| Image-to-Video | Animates a still image | Text prompt, Image file | `python inference.py --ckpt_path 'PATH' --prompt "PROMPT" --conditioning_media_paths IMAGE_PATH --conditioning_start_frames 0` |
| Video Extension | Extends an existing video segment | Text prompt, Video file | `python inference.py --ckpt_path 'PATH' --prompt "PROMPT" --conditioning_media_paths VIDEO_PATH --conditioning_start_frames START_FRAME` |
| Multi-Conditioned | Creates video based on multiple keyframes | Text prompt, multiple images or video segments | `python inference.py --ckpt_path 'PATH' --prompt "PROMPT" --conditioning_media_paths IMAGE_OR_VIDEO_PATH_1 IMAGE_OR_VIDEO_PATH_2 --conditioning_start_frames TARGET_FRAME_1 TARGET_FRAME_2` |

Sources: [README.md:136-166]()

## System Components

## Model Variants

LTX-Video is available in multiple model variants optimized for different use cases:

| Model Variant | Configuration File | Model File | Description | Use Case |
|---------------|-------------------|------------|-------------|----------|
| `ltxv-13b-0.9.7-dev` | `ltxv-13b-0.9.7-dev.yaml` | `ltxv-13b-0.9.7-dev.safetensors` | Highest quality 13B model | Maximum quality generation |
| `ltxv-13b-0.9.7-distilled` | `ltxv-13b-0.9.7-distilled.yaml` | `ltxv-13b-0.9.7-distilled.safetensors` | Fast 13B distilled model | Rapid iterations, 10-second HD generation |
| `ltxv-13b-0.9.7-dev-fp8` | `ltxv-13b-0.9.7-dev-fp8.yaml` | `ltxv-13b-0.9.7-dev-fp8.safetensors` | FP8 quantized 13B model | Reduced VRAM usage |
| `ltxv-13b-0.9.7-distilled-fp8` | `ltxv-13b-0.9.7-distilled-fp8.yaml` | `ltxv-13b-0.9.7-distilled-fp8.safetensors` | FP8 quantized distilled model | Real-time generation on H100 |
| `ltxv-2b-0.9.6-dev` | `ltxv-2b-0.9.6-dev.yaml` | `ltxv-2b-0.9.6-dev.safetensors` | 2B parameter model | Lower VRAM requirements |
| `ltxv-2b-0.9.6-distilled` | `ltxv-2b-0.9.6-distilled.yaml` | `ltxv-2b-0.9.6-distilled.safetensors` | 2B distilled model | 15x faster inference |

### LoRA Variants

| LoRA Model | Base Model | Description |
|------------|------------|-------------|
| `ltxv-13b-0.9.7-distilled-lora128` | `ltxv-13b-0.9.7-dev` | 1GB VRAM LoRA for fast inference |

Sources: [README.md:69-147]()

### User Interface Options

```mermaid
graph TD
    User[User] --> |"Choose Interface"| IOptions["Interface Options"]
    
    subgraph "IOptions"
        CMDLine["Command Line\n(inference.py)"]
        ComfyUI["ComfyUI Integration\n(ComfyUI-LTXVideo)"]
        DiffusersAPI["Diffusers API\n(LTXVideoPipeline)"]
        WebApps["Web Applications\n(LTX-Studio, Fal.ai, Replicate)"]
    end
    
    CMDLine --> |"Configure Parameters"| GenModes["Generation Modes"]
    ComfyUI --> |"Configure Nodes"| GenModes
    DiffusersAPI --> |"Configure Pipeline"| GenModes
    WebApps --> |"Configure UI Settings"| GenModes
    
    subgraph "GenModes"
        T2V["Text-to-Video"]
        I2V["Image-to-Video"]
        VE["Video Extension"]
        KA["Keyframe Animation"]
    end
    
    GenModes --> |"Uses"| Pipeline["LTXVideoPipeline"]
    Pipeline --> |"Produces"| Output["Generated Video"]
```

Sources: [README.md:95-176]()

## Technical Specifications

LTX-Video offers configuration options to balance quality against performance:

## Technical Specifications

| Feature | Specification | Notes |
|---------|---------------|-------|
| Default Resolution | 1216 × 704 pixels | Divisible by 32 for optimal performance |
| Default Frame Rate | 30 FPS | Real-time generation capability |
| Frame Requirements | Multiple of 8 + 1 (e.g., 9, 17, 25) | For video conditioning inputs |
| Target Frame Count | Multiple of 8 | Maximum 257 frames supported |
| Model Sizes | 2B, 13B parameters | 13B models are current flagship |
| Guidance Scale | 3-3.5 (recommended) | Controls prompt adherence |
| Inference Steps | 8-40 (configurable) | Distilled models: 8 steps, Dev models: 20-40 steps |
| Supported Resolutions | Up to 720 × 1280 | Must be divisible by 32 |
| Quantization | FP8 support | Available for both 13B variants |
| VRAM Requirements | 1GB (LoRA) - 24GB+ (full 13B) | Varies by model variant |

Sources: [README.md:177-204]()

## Integration Options

### Primary Integration Methods

```mermaid
graph TD
    subgraph "Direct Usage"
        A["inference.py\n(CLI script)"] --> B["InferenceConfig\n(configuration)"]
        B --> C["infer function\n(main entry point)"]
        C --> D["LTXVideoPipeline\n(pipeline instance)"]
    end
    
    subgraph "Python API"
        E["from ltx_video.inference import infer"] --> F["InferenceConfig\n(programmatic)"]
        F --> C
    end
    
    subgraph "ComfyUI Integration"
        G["ComfyUI-LTXVideo\n(node package)"] --> H["LTXVideoNode\n(ComfyUI node)"]
        H --> I["LTXVideoPipeline\n(shared pipeline)"]
    end
    
    subgraph "Diffusers Integration"
        J["diffusers library"] --> K["LTXVideoPipeline\n(HuggingFace)"]
        K --> L["HuggingFace Hub\n(model loading)"]
    end
    
    subgraph "Online Platforms"
        M["LTX-Studio\n(app.ltx.studio)"] --> N["13B-mix workflow"]
        O["Fal.ai\n(API service)"] --> P["13B dev/distilled"]
        Q["Replicate\n(cloud inference)"] --> R["Model replicas"]
    end
    
    D --> S["Generated Video"]
    I --> S
    K --> S
    N --> S
    P --> S
    R --> S
```

### Community Extensions

| Extension | Repository | Features |
|-----------|------------|----------|
| **ComfyUI-LTXTricks** | `ComfyUI-LTXTricks` | RF-Inversion, RF-Edit, FlowEdit, I+V2V, STG enhancement |
| **LTX-VideoQ8** | `LTX-VideoQ8` | 8-bit optimization, 3x speedup on NVIDIA ADA GPUs |
| **TeaCache** | `TeaCache4LTX-Video` | Training-free caching, 2x inference acceleration |

Sources: [README.md:152-232](), [README.md:265-301]()

## Advanced Features

### Prompt Engineering and Enhancement

LTX-Video includes an automatic prompt enhancement system that expands short prompts using a language model. This is activated when:
- Using `inference.py` with prompts below the word threshold
- Using `LTXVideoPipeline` directly with `enhance_prompt=True`

For optimal results, prompts should focus on detailed, chronological descriptions of actions and scenes.

Sources: [README.md:177-194]()

### Spatiotemporal Guidance

LTX-Video implements advanced guidance techniques:
- **Classifier-Free Guidance**: Enhances adherence to text prompts
- **Spatiotemporal Guidance (STG)**: Improves video coherence and temporal consistency

The distilled model optimizes these techniques to achieve real-time performance without requiring explicit configuration of these parameters.

Sources: [README.md:49-60](), [README.md:71-72]()

---

