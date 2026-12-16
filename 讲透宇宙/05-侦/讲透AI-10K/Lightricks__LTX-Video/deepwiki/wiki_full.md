# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)

</details>



This document covers the installation requirements, dependencies, and setup procedures for the LTX-Video system. It provides the technical foundation needed to run the video generation pipeline on your system.

For immediate usage examples after installation, see [Quick Start Guide](#1.2). For detailed information about the codebase organization and module structure, see [Code Structure](#5.1).

## System Requirements

The LTX-Video system requires Python 3.10 or higher and has specific hardware requirements for optimal performance.

### Python Environment

| Requirement | Version |
|-------------|---------|
| Python | >=3.10 |
| Operating System | OS Independent |
| Build System | setuptools>=42, wheel |

### Hardware Considerations

The system is designed to work with GPU acceleration for video generation tasks. While CPU execution is possible, GPU hardware significantly improves performance for the `Transformer3DModel` and `CausalVideoAutoencoder` components.

Sources: [pyproject.toml:12-16]()

## Package Dependencies

The LTX-Video system has a carefully managed dependency structure with core requirements and optional components.

### Core Dependencies

```mermaid
graph TB
    subgraph "Core Dependencies"
        torch["torch>=2.1.0"]
        diffusers["diffusers>=0.28.2"]
        transformers["transformers>=4.47.2,<4.52.0"]
        sentencepiece["sentencepiece>=0.1.96"]
        huggingface_hub["huggingface-hub~=0.30"]
        einops["einops"]
        timm["timm"]
    end
    
    subgraph "System Components"
        ltx_pipeline["LTXVideoPipeline"]
        transformer3d["Transformer3DModel"]
        vae["CausalVideoAutoencoder"]
        scheduler["RectifiedFlowScheduler"]
        text_encoder["T5EncoderModel"]
    end
    
    torch --> transformer3d
    torch --> vae
    diffusers --> ltx_pipeline
    diffusers --> scheduler
    transformers --> text_encoder
    sentencepiece --> text_encoder
    huggingface_hub --> ltx_pipeline
    einops --> transformer3d
    timm --> vae
```

### Optional Dependencies

The system provides optional dependency groups for specific use cases:

| Group | Dependencies | Purpose |
|-------|-------------|---------|
| `inference` | `imageio[ffmpeg]`, `av`, `torchvision` | Video I/O and processing |
| `test` | `pytest` | Testing framework |

Sources: [pyproject.toml:18-36]()

## Installation Methods

### Standard Installation

For basic usage with core functionality:

```bash
pip install ltx-video
```

### Installation with Inference Support

For full video generation capabilities including video I/O:

```bash
pip install ltx-video[inference]
```

### Development Installation

For contributors and developers:

```bash
pip install ltx-video[test]
```

## Package Configuration

The LTX-Video package follows a structured configuration approach defined in the build system.

### Package Structure

```mermaid
graph TB
    subgraph "Package Structure"
        package_root["ltx-video"]
        ltx_video_module["ltx_video"]
        configs["ltx_video/configs"]
        yaml_files["*.yaml"]
    end
    
    subgraph "Build Configuration"
        pyproject["pyproject.toml"]
        setuptools["setuptools.build_meta"]
        package_finder["setuptools.packages.find"]
    end
    
    subgraph "Runtime Components"
        pipeline_configs["Pipeline Configurations"]
        model_configs["Model Configurations"]
        inference_configs["InferenceConfig"]
    end
    
    package_root --> ltx_video_module
    ltx_video_module --> configs
    configs --> yaml_files
    
    pyproject --> setuptools
    setuptools --> package_finder
    package_finder --> ltx_video_module
    
    yaml_files --> pipeline_configs
    pipeline_configs --> model_configs
    model_configs --> inference_configs
```

The package includes configuration files that are automatically installed with the package:

- Configuration files are located in the `ltx_video/configs/` directory
- YAML configuration files are included as package data
- These configurations define pipeline settings and model parameters

Sources: [pyproject.toml:38-42]()

## Dependency Version Management

The system maintains strict version controls for compatibility and stability.

### Critical Version Constraints

| Package | Constraint | Reason |
|---------|------------|---------|
| `transformers` | `>=4.47.2,<4.52.0` | T5 encoder compatibility |
| `diffusers` | `>=0.28.2` | Pipeline interface requirements |
| `torch` | `>=2.1.0` | Modern PyTorch features |
| `huggingface-hub` | `~=0.30` | Model loading compatibility |

### Version Compatibility Matrix

```mermaid
graph LR
    subgraph "Version Dependencies"
        torch_version["torch>=2.1.0"]
        diffusers_version["diffusers>=0.28.2"]
        transformers_version["transformers>=4.47.2,<4.52.0"]
        hf_hub_version["huggingface-hub~=0.30"]
    end
    
    subgraph "Compatibility Requirements"
        cuda_support["CUDA Support"]
        model_loading["Model Loading"]
        pipeline_interface["Pipeline Interface"]
        t5_encoder["T5 Encoder"]
    end
    
    torch_version --> cuda_support
    diffusers_version --> pipeline_interface
    transformers_version --> t5_encoder
    hf_hub_version --> model_loading
```

Sources: [pyproject.toml:19-25]()

## Post-Installation Verification

After installation, verify the system is properly configured by checking the package installation and core imports.

### Basic Import Test

```python
import ltx_video
from ltx_video.pipelines.pipeline_ltx_video import LTXVideoPipeline
from ltx_video.models.transformer3d import Transformer3DModel
from ltx_video.models.vae import CausalVideoAutoencoder
```

### Configuration Access

The installed package provides access to configuration files:

```python
import ltx_video
# Configuration files are accessible through the package
# Located in ltx_video/configs/*.yaml
```

Sources: [pyproject.toml:1-43]()

## Troubleshooting Common Issues

### Dependency Conflicts

If you encounter dependency conflicts, particularly with `transformers` or `diffusers`:

1. Check the specific version constraints in the error message
2. Verify your Python environment meets the `>=3.10` requirement
3. Consider using a fresh virtual environment
4. Ensure `torch>=2.1.0` is installed with appropriate CUDA support

### Missing Optional Dependencies

For inference functionality, ensure the optional dependencies are installed:

```bash
pip install ltx-video[inference]
```

This installs `imageio[ffmpeg]`, `av`, and `torchvision` required for video processing operations.

Sources: [pyproject.toml:28-36]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [inference.py](inference.py)

</details>



## Purpose and Scope

This guide provides immediate, practical instructions for getting started with LTX-Video inference. It covers the fastest paths to generate videos using the system, including online options, local installation, and basic usage patterns. For detailed architectural information, see [Architecture](#2). For comprehensive usage patterns and advanced features, see [Usage Guide](#3).

## Online Inference Options

The LTX-Video system is immediately accessible through several online platforms without requiring local installation:

| Platform | Model Variant | URL |
|----------|---------------|-----|
| LTX-Studio | 13B-mix | https://app.ltx.studio/motion-workspace?videoModel=ltxv-13b |
| LTX-Studio | 13B distilled | https://app.ltx.studio/motion-workspace?videoModel=ltxv |
| Fal.ai | 13B full | https://fal.ai/models/fal-ai/ltx-video-13b-dev/image-to-video |
| Fal.ai | 13B distilled | https://fal.ai/models/fal-ai/ltx-video-13b-distilled/image-to-video |
| Replicate | Image-to-video | https://replicate.com/lightricks/ltx-video |

### Online Platform Selection

```mermaid
flowchart TD
    A["User Requirements"] --> B{"Speed vs Quality"}
    B -->|"Maximum Quality"| C["LTX-Studio 13B-mix"]
    B -->|"Balanced"| D["LTX-Studio 13B distilled"]
    B -->|"API Integration"| E["Fal.ai or Replicate"]
    
    C --> F["ltxv-13b-0.9.7-dev + ltxv-13b-0.9.7-distilled"]
    D --> G["ltxv-13b-0.9.7-distilled"]
    E --> H["REST API endpoints"]
    
    F --> I["Multi-scale rendering workflow"]
    G --> J["Single-pass generation"]
    H --> K["Programmatic access"]
```

Sources: [README.md:152-158]()

## Local Installation

### System Requirements

The system requires Python 3.10.5 with CUDA 12.2 support. PyTorch >= 2.1.2 is required for CUDA, while macOS MPS requires PyTorch 2.3.0 or >= 2.6.

### Installation Process

```bash
git clone https://github.com/Lightricks/LTX-Video.git
cd LTX-Video
python -m venv env
source env/bin/activate
python -m pip install -e [inference]
```

### Optional FP8 Kernel Installation

For Ada architecture GPUs and later, FP8 kernels provide performance improvements. Install from the [LTXVideo-Q8-Kernels](https://github.com/Lightricks/LTXVideo-Q8-Kernels) repository following their instructions.

Sources: [README.md:162-178]()

## Basic Inference Usage

### Command Line Interface

The primary entry point is the `inference.py` script, which uses `HfArgumentParser` to parse `InferenceConfig` and calls the `infer()` function.

#### Core Inference Flow

```mermaid
flowchart TD
    A["inference.py"] --> B["HfArgumentParser"]
    B --> C["InferenceConfig"]
    C --> D["infer()"]
    
    D --> E["LTXVideoPipeline"]
    E --> F["Transformer3DModel"]
    E --> G["CausalVideoAutoencoder"]
    E --> H["RectifiedFlowScheduler"]
    
    F --> I["Video Generation"]
    G --> I
    H --> I
    
    I --> J["Output Video File"]
    
    style A fill:#f9f9f9
    style C fill:#e1f5fe
    style D fill:#e8f5e8
    style E fill:#f3e5f5
```

Sources: [inference.py:1-13]()

### Image-to-Video Generation

```bash
python inference.py \
    --prompt "PROMPT" \
    --conditioning_media_paths IMAGE_PATH \
    --conditioning_start_frames 0 \
    --height HEIGHT \
    --width WIDTH \
    --num_frames NUM_FRAMES \
    --seed SEED \
    --pipeline_config configs/ltxv-13b-0.9.7-distilled.yaml
```

### Video Extension

Input video segments must contain a multiple of 8 frames plus 1 (e.g., 9, 17, 25), with target frame numbers being multiples of 8.

```bash
python inference.py \
    --prompt "PROMPT" \
    --conditioning_media_paths VIDEO_PATH \
    --conditioning_start_frames START_FRAME \
    --height HEIGHT \
    --width WIDTH \
    --num_frames NUM_FRAMES \
    --seed SEED \
    --pipeline_config configs/ltxv-13b-0.9.7-distilled.yaml
```

### Multi-Condition Generation

```bash
python inference.py \
    --prompt "PROMPT" \
    --conditioning_media_paths IMAGE_OR_VIDEO_PATH_1 IMAGE_OR_VIDEO_PATH_2 \
    --conditioning_start_frames TARGET_FRAME_1 TARGET_FRAME_2 \
    --height HEIGHT \
    --width WIDTH \
    --num_frames NUM_FRAMES \
    --seed SEED \
    --pipeline_config configs/ltxv-13b-0.9.7-distilled.yaml
```

Sources: [README.md:186-208]()

## Library Usage

### Python API Integration

The system provides a programmatic interface through the `ltx_video.inference` module:

```python
from ltx_video.inference import infer, InferenceConfig

infer(
    InferenceConfig(
        pipeline_config="configs/ltxv-13b-0.9.7-distilled.yaml",
        prompt=PROMPT,
        height=HEIGHT,
        width=WIDTH,
        num_frames=NUM_FRAMES,
        output_path="output.mp4",
    )
)
```

### Library Architecture

```mermaid
flowchart TD
    A["ltx_video.inference"] --> B["infer()"]
    B --> C["InferenceConfig"]
    
    C --> D["pipeline_config"]
    C --> E["prompt"]
    C --> F["height/width/num_frames"]
    C --> G["output_path"]
    
    D --> H["YAML Configuration Files"]
    H --> I["ltxv-13b-0.9.7-distilled.yaml"]
    H --> J["ltxv-13b-0.9.7-dev.yaml"]
    H --> K["ltxv-2b-0.9.6-dev.yaml"]
    
    B --> L["LTXVideoPipeline"]
    L --> M["Generated Video Output"]
    
    style A fill:#f9f9f9
    style B fill:#e8f5e8
    style C fill:#e1f5fe
    style L fill:#f3e5f5
```

Sources: [README.md:212-225]()

## Model Variants and Configurations

### Available Model Configurations

| Model | Configuration File | Use Case |
|-------|-------------------|----------|
| ltxv-13b-0.9.7-dev | `configs/ltxv-13b-0.9.7-dev.yaml` | Highest quality, more VRAM |
| ltxv-13b-0.9.7-distilled | `configs/ltxv-13b-0.9.7-distilled.yaml` | Faster, less VRAM |
| ltxv-13b-0.9.7-dev-fp8 | `configs/ltxv-13b-0.9.7-dev-fp8.yaml` | Quantized version |
| ltxv-2b-0.9.6 | `configs/ltxv-2b-0.9.6-dev.yaml` | Lower VRAM requirement |

### Model Selection Flow

```mermaid
flowchart TD
    A["Resource Constraints"] --> B{"VRAM Available"}
    B -->|"High (>24GB)"| C["ltxv-13b-0.9.7-dev"]
    B -->|"Medium (16-24GB)"| D["ltxv-13b-0.9.7-distilled"]
    B -->|"Low (<16GB)"| E["ltxv-2b-0.9.6"]
    
    C --> F["configs/ltxv-13b-0.9.7-dev.yaml"]
    D --> G["configs/ltxv-13b-0.9.7-distilled.yaml"]
    E --> H["configs/ltxv-2b-0.9.6-dev.yaml"]
    
    F --> I["LTXVideoPipeline"]
    G --> I
    H --> I
    
    I --> J["Transformer3DModel"]
    I --> K["CausalVideoAutoencoder"]
    I --> L["RectifiedFlowScheduler"]
    
    style I fill:#f3e5f5
    style J fill:#e1f5fe
    style K fill:#e8f5e8
    style L fill:#fff3e0
```

Sources: [README.md:138-147]()

## Integration Options

### ComfyUI Integration

For workflow-based usage, the ComfyUI integration provides visual node-based interfaces:

- Repository: [ComfyUI-LTXVideo](https://github.com/Lightricks/ComfyUI-LTXVideo/)
- Recommended for best results and output fidelity
- Provides visual workflow management

### Diffusers Integration

For Hugging Face ecosystem compatibility:

- Official documentation: [Diffusers LTX-Video Pipeline](https://huggingface.co/docs/diffusers/main/en/api/pipelines/ltx_video)
- Supports 8-bit quantized models
- Standard Diffusers API patterns

### Integration Architecture

```mermaid
flowchart TD
    A["User Interfaces"] --> B["CLI inference.py"]
    A --> C["Python API infer()"]
    A --> D["ComfyUI Integration"]
    A --> E["Diffusers Integration"]
    
    B --> F["HfArgumentParser"]
    C --> G["InferenceConfig"]
    D --> H["ComfyUI Nodes"]
    E --> I["Diffusers Pipeline"]
    
    F --> J["ltx_video.inference"]
    G --> J
    H --> J
    I --> J
    
    J --> K["LTXVideoPipeline"]
    K --> L["Core Model Components"]
    
    L --> M["Transformer3DModel"]
    L --> N["CausalVideoAutoencoder"]
    L --> O["RectifiedFlowScheduler"]
    
    style J fill:#e8f5e8
    style K fill:#f3e5f5
    style A fill:#fff3e0
```

Sources: [README.md:227-233]()

## Quick Reference Parameters

### Essential Parameters

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `prompt` | str | Text description of desired video | "A cat walking in a garden" |
| `height` | int | Video height (divisible by 32) | 704 |
| `width` | int | Video width (divisible by 32) | 1216 |
| `num_frames` | int | Frame count (8n + 1) | 257 |
| `seed` | int | Random seed for reproducibility | 42 |
| `pipeline_config` | str | Path to YAML configuration | "configs/ltxv-13b-0.9.7-distilled.yaml" |

### Performance Guidelines

- **Resolution**: Works best under 720x1280, divisible by 32
- **Frame Count**: Must be 8n + 1 (e.g., 9, 17, 25, 257)
- **Guidance Scale**: 3-3.5 recommended
- **Inference Steps**: 40+ for quality, 20-30 for speed

Sources: [README.md:256-261]()

---

# Page: Architecture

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

# Page: Pipeline Overview

# Pipeline Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ltx_video/pipelines/pipeline_ltx_video.py](ltx_video/pipelines/pipeline_ltx_video.py)

</details>



This document explains the pipeline architecture of the LTX-Video system, covering the core `LTXVideoPipeline` class and the multi-scale `LTXMultiScalePipeline` extension. It focuses on the high-level data flow, component interactions, and the orchestration of model components during video generation.

For details about the individual model components (Transformer3D, VAE, etc.), see [Transformer3D Model](#2.2), [Video Autoencoder](#2.4), and [Rectified Flow Scheduler](#2.5). For configuration and usage patterns, see [Configuration Files](#3.2) and [Inference Script](#3.1).

## Core Pipeline Architecture

The LTX-Video system is built around two main pipeline classes that orchestrate the video generation process:

### LTXVideoPipeline Class Structure

```mermaid
graph TD
    DiffusionPipeline["DiffusionPipeline<br/>(Base Class)"]
    LTXVideoPipeline["LTXVideoPipeline<br/>__call__()"]
    LTXMultiScalePipeline["LTXMultiScalePipeline<br/>__call__()"]
    
    subgraph "Core Components"
        T5Tokenizer["T5Tokenizer<br/>tokenizer"]
        T5EncoderModel["T5EncoderModel<br/>text_encoder"]
        AutoencoderKL["AutoencoderKL<br/>vae"]
        Transformer3DModel["Transformer3DModel<br/>transformer"]
        DPMSolverMultistepScheduler["DPMSolverMultistepScheduler<br/>scheduler"]
        Patchifier["Patchifier<br/>patchifier"]
    end
    
    subgraph "Optional Components"
        PromptEnhancer["AutoModelForCausalLM<br/>prompt_enhancer_*"]
        VaeImageProcessor["VaeImageProcessor<br/>image_processor"]
    end
    
    DiffusionPipeline --> LTXVideoPipeline
    LTXVideoPipeline --> LTXMultiScalePipeline
    
    LTXVideoPipeline --> T5Tokenizer
    LTXVideoPipeline --> T5EncoderModel
    LTXVideoPipeline --> AutoencoderKL
    LTXVideoPipeline --> Transformer3DModel
    LTXVideoPipeline --> DPMSolverMultistepScheduler
    LTXVideoPipeline --> Patchifier
    
    LTXVideoPipeline --> PromptEnhancer
    LTXVideoPipeline --> VaeImageProcessor
```

**Sources:** [ltx_video/pipelines/pipeline_ltx_video.py:213-296]()

### Pipeline Initialization

The `LTXVideoPipeline` class inherits from `DiffusionPipeline` and initializes with the following core components:

| Component | Type | Purpose |
|-----------|------|---------|
| `tokenizer` | `T5Tokenizer` | Text tokenization |
| `text_encoder` | `T5EncoderModel` | Text embedding generation |
| `vae` | `AutoencoderKL` | Video/image encoding/decoding |
| `transformer` | `Transformer3DModel` | Noise prediction and denoising |
| `scheduler` | `DPMSolverMultistepScheduler` | Timestep scheduling |
| `patchifier` | `Patchifier` | Spatial patchification |

**Sources:** [ltx_video/pipelines/pipeline_ltx_video.py:262-296]()

## Main Pipeline Data Flow

The core video generation process follows this data flow through the `__call__` method:

### High-Level Generation Flow

```mermaid
flowchart TD
    Input["User Input<br/>prompt, dimensions, frames"]
    CheckInputs["check_inputs()"]
    
    subgraph "Text Processing"
        EnhancePrompt["enhance_prompt<br/>generate_cinematic_prompt()"]
        EncodePrompt["encode_prompt()<br/>T5 encoding"]
        TextEmbeds["prompt_embeds<br/>negative_prompt_embeds"]
    end
    
    subgraph "Latent Preparation"
        PrepareLatents["prepare_latents()<br/>media_items → latents"]
        PrepareConditioning["prepare_conditioning()<br/>ConditioningItem processing"]
        Patchify["patchifier.patchify()"]
    end
    
    subgraph "Denoising Loop"
        RetrieveTimesteps["retrieve_timesteps()"]
        DenoisingStep["Denoising Step<br/>transformer() prediction"]
        SchedulerStep["scheduler.step()"]
        Guidance["CFG + STG guidance"]
    end
    
    subgraph "Output Generation"
        Unpatchify["patchifier.unpatchify()"]
        VAEDecode["vae_decode()"]
        PostProcess["image_processor.postprocess()"]
        Output["Generated Video/Images"]
    end
    
    Input --> CheckInputs
    CheckInputs --> EnhancePrompt
    EnhancePrompt --> EncodePrompt
    EncodePrompt --> TextEmbeds
    
    TextEmbeds --> PrepareLatents
    PrepareLatents --> PrepareConditioning
    PrepareConditioning --> Patchify
    
    Patchify --> RetrieveTimesteps
    RetrieveTimesteps --> DenoisingStep
    DenoisingStep --> Guidance
    Guidance --> SchedulerStep
    SchedulerStep --> DenoisingStep
    
    SchedulerStep --> Unpatchify
    Unpatchify --> VAEDecode
    VAEDecode --> PostProcess
    PostProcess --> Output
```

**Sources:** [ltx_video/pipelines/pipeline_ltx_video.py:754-1342]()

### Core Pipeline Methods

The `LTXVideoPipeline` class implements several key methods that orchestrate the generation process:

| Method | Purpose | Key Operations |
|--------|---------|---------------|
| `__call__()` | Main generation entry point | Coordinates entire pipeline flow |
| `encode_prompt()` | Text processing | Tokenization, T5 encoding, CFG preparation |
| `prepare_latents()` | Initial latent setup | Noise generation, media encoding |
| `prepare_conditioning()` | Conditioning integration | `ConditioningItem` processing, spatial positioning |
| `denoising_step()` | Single denoising iteration | Scheduler step with conditioning mask |

**Sources:** [ltx_video/pipelines/pipeline_ltx_video.py:307-1342]()

## Conditioning System

The pipeline supports flexible conditioning through the `ConditioningItem` dataclass and sophisticated conditioning logic:

### ConditioningItem Structure

```mermaid
graph TB
    ConditioningItem["ConditioningItem"]
    
    subgraph "Required Fields"
        MediaItem["media_item: torch.Tensor<br/>(b, 3, f, h, w)"]
        FrameNumber["media_frame_number: int"]
        Strength["conditioning_strength: float"]
    end
    
    subgraph "Optional Fields"
        MediaX["media_x: Optional[int]"]
        MediaY["media_y: Optional[int]"]
    end
    
    ConditioningItem --> MediaItem
    ConditioningItem --> FrameNumber
    ConditioningItem --> Strength
    ConditioningItem --> MediaX
    ConditioningItem --> MediaY
```

**Sources:** [ltx_video/pipelines/pipeline_ltx_video.py:193-211]()

### Conditioning Processing Flow

The `prepare_conditioning()` method handles different conditioning scenarios:

```mermaid
flowchart TD
    ConditioningItems["List[ConditioningItem]"]
    
    subgraph "Frame Position Check"
        FirstFrame["media_frame_number == 0"]
        NonFirstFrame["media_frame_number > 0"]
    end
    
    subgraph "First Frame Processing"
        ResizeItem["_resize_conditioning_item()"]
        VAEEncode["vae_encode()"]
        SpatialPosition["_get_latent_spatial_position()"]
        UpdateInitLatents["torch.lerp() → init_latents"]
    end
    
    subgraph "Non-First Frame Processing"
        HandleSequence["_handle_non_first_conditioning_sequence()"]
        ExtraTokens["Add to extra_conditioning_latents"]
        PatchifyExtra["patchifier.patchify()"]
    end
    
    subgraph "Output"
        CombinedLatents["Combined latents"]
        PixelCoords["pixel_coords"]
        ConditioningMask["conditioning_mask"]
        NumCondLatents["num_cond_latents"]
    end
    
    ConditioningItems --> FirstFrame
    ConditioningItems --> NonFirstFrame
    
    FirstFrame --> ResizeItem
    ResizeItem --> VAEEncode
    VAEEncode --> SpatialPosition
    SpatialPosition --> UpdateInitLatents
    
    NonFirstFrame --> HandleSequence
    HandleSequence --> ExtraTokens
    ExtraTokens --> PatchifyExtra
    
    UpdateInitLatents --> CombinedLatents
    PatchifyExtra --> CombinedLatents
    CombinedLatents --> PixelCoords
    PixelCoords --> ConditioningMask
    ConditioningMask --> NumCondLatents
```

**Sources:** [ltx_video/pipelines/pipeline_ltx_video.py:1379-1583]()

## Multi-Scale Pipeline

The `LTXMultiScalePipeline` extends the base pipeline to support multi-resolution generation:

### Multi-Scale Architecture

```mermaid
graph TB
    LTXMultiScalePipeline["LTXMultiScalePipeline<br/>__call__()"]
    
    subgraph "Components"
        VideoPipeline["video_pipeline: LTXVideoPipeline"]
        LatentUpsampler["latent_upsampler: LatentUpsampler"]
        VAE["vae: AutoencoderKL"]
    end
    
    subgraph "First Pass"
        DownscaleInput["Downscale input dimensions"]
        FirstGeneration["video_pipeline() → latents"]
        UpsampleLatents["_upsample_latents()"]
        AdainFilter["adain_filter_latent()"]
    end
    
    subgraph "Second Pass"
        RestoreOriginalKwargs["Restore original kwargs"]
        SecondGeneration["video_pipeline() with upsampled latents"]
        FinalResize["F.interpolate() to target size"]
    end
    
    LTXMultiScalePipeline --> VideoPipeline
    LTXMultiScalePipeline --> LatentUpsampler
    LTXMultiScalePipeline --> VAE
    
    LTXMultiScalePipeline --> DownscaleInput
    DownscaleInput --> FirstGeneration
    FirstGeneration --> UpsampleLatents
    UpsampleLatents --> AdainFilter
    
    AdainFilter --> RestoreOriginalKwargs
    RestoreOriginalKwargs --> SecondGeneration
    SecondGeneration --> FinalResize
```

**Sources:** [ltx_video/pipelines/pipeline_ltx_video.py:1776-1851]()

### Multi-Scale Processing Steps

The `LTXMultiScalePipeline` implements a two-pass approach:

1. **First Pass**: Generate at reduced resolution with `downscale_factor`
2. **Latent Upsampling**: Use `LatentUpsampler` to increase resolution
3. **Style Transfer**: Apply `adain_filter_latent()` for consistency
4. **Second Pass**: Refine at higher resolution using upsampled latents as initialization

**Sources:** [ltx_video/pipelines/pipeline_ltx_video.py:1798-1851]()

## Guidance and Sampling

The pipeline supports multiple guidance mechanisms during the denoising loop:

### Guidance Types

| Guidance Type | Implementation | Purpose |
|---------------|----------------|---------|
| Classifier-Free Guidance (CFG) | `guidance_scale` parameter | Text-conditional generation |
| Spatiotemporal Guidance (STG) | `stg_scale` parameter | Spatial-temporal consistency |
| CFG Star Rescale | `cfg_star_rescale` flag | Improved unconditional scaling |

**Sources:** [ltx_video/pipelines/pipeline_ltx_video.py:1113-1260]()

### Denoising Loop Implementation

The main denoising loop handles dynamic guidance scaling and conditioning:

```mermaid
flowchart TD
    subgraph "Per-Timestep Processing"
        TimestepT["Current timestep t"]
        GuidanceCheck["Check guidance scales"]
        
        subgraph "Conditional Processing"
            NumConds["Calculate num_conds"]
            PrepareInput["Prepare latent_model_input"]
            TransformerCall["transformer() prediction"]
        end
        
        subgraph "Guidance Application"
            CFGGuidance["Apply CFG guidance"]
            STGGuidance["Apply STG guidance"]
            Rescaling["Apply rescaling"]
        end
        
        subgraph "Denoising"
            DenoisingStep["denoising_step()"]
            SchedulerStep["scheduler.step()"]
            ConditioningMask["Apply conditioning_mask"]
        end
    end
    
    TimestepT --> GuidanceCheck
    GuidanceCheck --> NumConds
    NumConds --> PrepareInput
    PrepareInput --> TransformerCall
    
    TransformerCall --> CFGGuidance
    CFGGuidance --> STGGuidance
    STGGuidance --> Rescaling
    
    Rescaling --> DenoisingStep
    DenoisingStep --> SchedulerStep
    SchedulerStep --> ConditioningMask
```

**Sources:** [ltx_video/pipelines/pipeline_ltx_video.py:1111-1287]()

---

# Page: Transformer3D Model

# Transformer3D Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ltx_video/models/transformers/transformer3d.py](ltx_video/models/transformers/transformer3d.py)

</details>



## Introduction

The Transformer3D Model is a core component of the LTX-Video system, responsible for processing spatiotemporal data to generate high-quality video outputs. It extends traditional transformer architectures to efficiently handle 3D data (frames × height × width) for video generation tasks. This document describes the architecture, components, and operation of the Transformer3D Model within the LTX-Video pipeline.

For information about the overall video generation pipeline, see [Pipeline Overview](#2.1). For specific details about the attention mechanisms used in this model, see [Attention Mechanisms](#2.3).

Sources: [ltx_video/models/transformers/transformer3d.py:48-507]()

## Architecture Overview

The Transformer3D Model is based on a sequence-to-sequence architecture that processes spatiotemporally-organized latent tokens. It uses a combination of self-attention and cross-attention mechanisms to incorporate conditional information (like text embeddings) and maintain temporal consistency.

```mermaid
classDiagram
    class Transformer3DModel {
        +inner_dim: int
        +transformer_blocks: ModuleList
        +patchify_proj: Linear
        +proj_out: Linear
        +norm_out: LayerNorm
        +adaln_single: AdaLayerNormSingle
        +caption_projection: Optional[PixArtAlphaTextProjection]
        +scale_shift_table: Parameter
        +forward(hidden_states, indices_grid, encoder_hidden_states, timestep)
        +precompute_freqs_cis(indices_grid)
        +create_skip_layer_mask(batch_size, num_conds, ptb_index, skip_block_list)
        +set_use_tpu_flash_attention()
        +get_fractional_positions(indices_grid)
        +from_pretrained(pretrained_model_path)
        +load_state_dict(state_dict)
    }
    
    class BasicTransformerBlock {
        +attn1: Attention
        +attn2: Attention
        +ff: FeedForward
        +norm1: LayerNorm/RMSNorm
        +norm2: LayerNorm/RMSNorm
        +forward(hidden_states, freqs_cis, encoder_hidden_states, timestep)
    }
    
    class Attention {
        +to_q: Linear
        +to_k: Linear
        +to_v: Linear
        +to_out: ModuleList
        +processor: AttnProcessor
        +forward(hidden_states, freqs_cis, encoder_hidden_states)
    }
    
    class FeedForward {
        +net: ModuleList
        +forward(hidden_states)
    }
    
    Transformer3DModel --* BasicTransformerBlock : contains
    BasicTransformerBlock --* Attention : contains
    BasicTransformerBlock --* FeedForward : contains
```

**Model Architecture Diagram: Transformer3D Model Composition**

Sources: [ltx_video/models/transformers/transformer3d.py:48-148](), [ltx_video/models/transformers/attention.py:38-322](), [ltx_video/models/transformers/attention.py:326-824](), [ltx_video/models/transformers/attention.py:1205-1265]()

## Core Components

### Transformer Model Structure

The Transformer3D Model consists of the following key components:

1. **Input Processing**:
   - Patchify projection: Converts input feature maps to the model's inner dimension
   - Positional embeddings: Encodes spatial and temporal positions of tokens

2. **Transformer Blocks**:
   - A sequence of `n` transformer blocks that process the latent tokens
   - Each block contains self-attention, cross-attention, and feed-forward layers

3. **Output Processing**:
   - Normalization and scale-shift modulation
   - Projection to desired output dimension

```mermaid
flowchart TD
    subgraph Transformer3DModel["Transformer3D Model"]
        Input["Input Latents\n(b, c, f, h, w)"] --> PatchifyProj["Patchify Projection"]
        PatchifyProj --> Indices["Position Indices\nComputation"]
        Indices --> PositionalEmb["Rotary Positional\nEmbeddings"]
        
        PatchifyProj --> AdaNorm["Adaptive Norm\n(Timestep Conditioning)"]
        
        subgraph TransformerBlocks["Transformer Blocks (1...n)"]
            direction LR
            Block1["Block 1"] --> Block2["Block 2"] --> BlockN["Block n"]
            
            subgraph Block["Each Block Contains"]
                direction TB
                Norm1["Normalization"] --> Attn1["Self-Attention"]
                Attn1 --> Attn2["Cross-Attention"]
                Attn2 --> Norm2["Normalization"]
                Norm2 --> FF["Feed-Forward Network"]
            end
        end
        
        AdaNorm --> TransformerBlocks
        PositionalEmb --> TransformerBlocks
        
        TransformerBlocks --> NormOut["Output Normalization"]
        NormOut --> ScaleShift["Scale-Shift\nModulation"]
        ScaleShift --> ProjOut["Output Projection"]
        ProjOut --> Output["Output Latents"]
    end
```

**Process Flow Diagram: Transformer3D Model Data Processing Pipeline**

Sources: [ltx_video/models/transformers/transformer3d.py:330-507]()

### Basic Transformer Block

Each transformer block in the model processes the sequence of tokens through:

1. **Self-Attention Layer**: Allows tokens to attend to other tokens in the same sequence
2. **Cross-Attention Layer** (optional): Enables conditioning on external information (e.g., text embeddings)
3. **Feed-Forward Network**: Processes each token independently through a multi-layer perceptron

The block applies normalization before each sub-layer, and incorporates adaptive normalization based on timestep embeddings.

```mermaid
flowchart TD
    subgraph BasicTransformerBlock["BasicTransformerBlock"]
        HiddenStates["Input Hidden States"] --> Norm1["Layer/RMS Norm"]
        Norm1 --> AdaNorm1["Adaptive Norm\n(timestep conditioning)"]
        AdaNorm1 --> SelfAttn["Self-Attention\n(attn1)"]
        SelfAttn --> Add1["+"]
        HiddenStates --> Add1
        
        Add1 --> CrossAttn{{"Cross-Attention?\n(attn2)"}}
        CrossAttn -->|"Yes"| Norm2["Layer/RMS Norm"]
        CrossAttn -->|"No"| SkipCross["Skip Cross-Attention"]
        
        Norm2 --> CrossAttnOp["Cross-Attention"]
        CrossAttnOp --> Add2["+"]
        Add1 --> Add2
        SkipCross --> Add2
        
        Add2 --> Norm3["Layer/RMS Norm"]
        Norm3 --> AdaNorm2["Adaptive Norm\n(timestep conditioning)"]
        AdaNorm2 --> FFN["Feed-Forward Network\n(ff)"]
        FFN --> Add3["+"]
        Add2 --> Add3
        
        Add3 --> Output["Output Hidden States"]
    end
```

**Component Diagram: Basic Transformer Block**

Sources: [ltx_video/models/transformers/attention.py:38-322]()

### Attention Mechanism

The attention mechanism is the core computational component of the transformer. The model implements a standard multi-head attention pattern with:

1. Query, Key, Value projections
2. Scaled dot-product attention
3. Output projection

The attention supports both self-attention (attending to the same sequence) and cross-attention (attending to a different sequence, like text embeddings).

```mermaid
flowchart TD
    subgraph Attention["Attention Mechanism"]
        Input["Input Hidden States"] --> Query["Query Projection\n(to_q)"]
        Input --> Context{{"Self or Cross\nAttention?"}}
        Context -->|"Self"| SelfKey["Key Projection\n(to_k from input)"]
        Context -->|"Self"| SelfValue["Value Projection\n(to_v from input)"]
        Context -->|"Cross"| CrossKey["Key Projection\n(to_k from encoder_hidden_states)"]
        Context -->|"Cross"| CrossValue["Value Projection\n(to_v from encoder_hidden_states)"]
        
        Query --> RotaryEmb{{"Apply Rotary\nEmbeddings?"}}
        RotaryEmb -->|"Yes"| RotaryQ["Apply RoPE to Query"]
        RotaryEmb -->|"No"| SkipRotaryQ["Skip RoPE"]
        RotaryQ --> HeadSplit["Split into\nAttention Heads"]
        SkipRotaryQ --> HeadSplit
        
        SelfKey --> KeyRotary{{"Apply Rotary\nEmbeddings?"}}
        KeyRotary -->|"Yes"| RotaryK["Apply RoPE to Key"]
        KeyRotary -->|"No"| SkipRotaryK["Skip RoPE"]
        RotaryK --> KeyHeadSplit["Split into\nAttention Heads"]
        SkipRotaryK --> KeyHeadSplit
        
        CrossKey --> KeyHeadSplit
        
        SelfValue --> ValueHeadSplit["Split into\nAttention Heads"]
        CrossValue --> ValueHeadSplit
        
        HeadSplit --> AttentionOp["Scaled Dot-Product\nAttention"]
        KeyHeadSplit --> AttentionOp
        ValueHeadSplit --> AttentionOp
        
        AttentionOp --> MergeHeads["Merge Attention\nHeads"]
        MergeHeads --> OutProj["Output Projection\n(to_out)"]
        OutProj --> Output["Output Hidden States"]
    end
```

**Component Diagram: Attention Mechanism**

Sources: [ltx_video/models/transformers/attention.py:326-824](), [ltx_video/models/transformers/attention.py:936-1115]()

## Key Features

### Rotary Position Embeddings (RoPE)

The Transformer3D Model uses Rotary Position Embeddings to encode spatial and temporal positions. This allows the model to capture relative positions of tokens across all three dimensions (time, height, width) without requiring explicit position indices during attention computation.

```python
def precompute_freqs_cis(self, indices_grid, spacing="exp"):
    # Compute fractional positions from indices grid
    fractional_positions = self.get_fractional_positions(indices_grid)
    
    # Generate frequency bands
    indices = theta ** (torch.linspace(...))
    
    # Compute frequency components
    freqs = (indices * fractional_positions.unsqueeze(-1)).transpose(-1, -2).flatten(2)
    
    # Convert to cos/sin 
    cos_freq = freqs.cos().repeat_interleave(2, dim=-1)
    sin_freq = freqs.sin().repeat_interleave(2, dim=-1)
    
    return cos_freq, sin_freq
```

This allows the model to maintain awareness of spatial and temporal relationships between tokens.

Sources: [ltx_video/models/transformers/transformer3d.py:194-257](), [ltx_video/models/transformers/attention.py:919-933]()

### Adaptive Normalization

The model implements an adaptive normalization technique based on timestep embeddings, allowing it to adjust its behavior at different points in the denoising process:

```mermaid
flowchart LR
    subgraph AdaptiveNorm["Adaptive Normalization"]
        Timestep["Timestep\nEmbeddings"] --> EmbProj["Embedding\nProjection"]
        EmbProj --> Split["Split to Scale/Shift\nParameters"]
        Split --> ScaleParams["Scale Parameters"]
        Split --> ShiftParams["Shift Parameters"]
        
        Input["Input\nHidden States"] --> Norm["Layer/RMS\nNormalization"]
        Norm --> Apply["Apply Scale/Shift\n(1 + scale) * norm + shift"]
        ScaleParams --> Apply
        ShiftParams --> Apply
        
        Apply --> Output["Modulated\nOutput"]
    end
```

**Feature Diagram: Adaptive Normalization Process**

Sources: [ltx_video/models/transformers/transformer3d.py:424-435](), [ltx_video/models/transformers/attention.py:227-244]()

### Skip Layer Strategies

The model supports various strategies for skipping or modifying certain layers during inference, which is crucial for techniques like spatiotemporal guidance:

```mermaid
classDiagram
    class SkipLayerStrategy {
        <<Enum>>
        AttentionSkip
        AttentionValues
        Residual
        TransformerBlock
    }

    class Transformer3DModel {
        +create_skip_layer_mask(batch_size, num_conds, ptb_index, skip_block_list)
    }
    
    class BasicTransformerBlock {
        +forward(hidden_states, ..., skip_layer_mask, skip_layer_strategy)
    }
    
    class Attention {
        +forward(hidden_states, ..., skip_layer_mask, skip_layer_strategy)
    }
    
    Transformer3DModel --> SkipLayerStrategy : uses
    BasicTransformerBlock --> SkipLayerStrategy : uses
    Attention --> SkipLayerStrategy : uses
```

**Feature Diagram: Skip Layer Strategy Usage**

Sources: [ltx_video/utils/skip_layer_strategy.py:1-9](), [ltx_video/models/transformers/transformer3d.py:173-188](), [ltx_video/models/transformers/attention.py:313-320](), [ltx_video/models/transformers/attention.py:1076-1085]()

## Model Operation

### Forward Pass Flow

The `forward` method of the Transformer3D Model processes inputs through the following steps:

1. Project input into the inner dimension space
2. Compute positional embeddings using the provided indices grid
3. Process timestep embeddings for adaptive normalization
4. Project caption embeddings if provided
5. Process through a series of transformer blocks
6. Apply output normalization, scale-shift, and projection

```mermaid
sequenceDiagram
    participant Input as Input Latents
    participant T3D as Transformer3D Model
    participant TB as Transformer Blocks
    participant A as Attention
    participant Output as Output Latents
    
    Input->>T3D: hidden_states, indices_grid, encoder_hidden_states, timestep
    T3D->>T3D: patchify_proj(hidden_states)
    T3D->>T3D: precompute_freqs_cis(indices_grid)
    T3D->>T3D: adaln_single(timestep)
    
    alt caption_projection not None
        T3D->>T3D: caption_projection(encoder_hidden_states)
    end
    
    loop for each transformer block
        T3D->>TB: block(hidden_states, freqs_cis, ...)
        TB->>TB: norm1(hidden_states)
        TB->>TB: Apply adaptive norm
        TB->>A: attn1(norm_hidden_states, ...)
        A->>TB: attention output
        TB->>TB: Add residual connection
        
        alt attn2 is not None
            TB->>A: attn2(hidden_states, encoder_hidden_states, ...)
            A->>TB: cross-attention output
            TB->>TB: Add residual connection
        end
        
        TB->>TB: norm2(hidden_states)
        TB->>TB: Apply adaptive norm
        TB->>TB: ff(norm_hidden_states)
        TB->>TB: Add residual connection
        TB->>T3D: transformed hidden_states
    end
    
    T3D->>T3D: norm_out(hidden_states)
    T3D->>T3D: Apply scale-shift modulation
    T3D->>T3D: proj_out(hidden_states)
    T3D->>Output: return Transformer3DModelOutput(sample=hidden_states)
```

**Sequence Diagram: Transformer3D Model Forward Pass**

Sources: [ltx_video/models/transformers/transformer3d.py:330-507]()

### Integration with LTX-Video Pipeline

The Transformer3D Model serves as the core generative component in the LTX-Video pipeline:

```mermaid
flowchart TD
    subgraph LTXVideoPipeline["LTXVideoPipeline"]
        TextEncoder["Text Encoder"] --> TextEmb["Text Embeddings"]
        
        TextEmb --> T3DModel["Transformer3DModel"]
        Timestep["Timestep (Denoising Step)"] --> T3DModel
        RandomLatents["Initial Random Latents"] --> T3DModel
        
        T3DModel --> UpdatedLatents["Updated Latents"]
        UpdatedLatents --> Scheduler["Rectified Flow\nScheduler"]
        Scheduler --> NextLatents["Next Step Latents"]
        
        NextLatents --> VAE["Video Autoencoder"]
        VAE --> GeneratedVideo["Generated Video"]
    end
    
    subgraph DenoiseLoop["Denoising Loop"]
        NextLatents -.-> T3DModel
    end
```

**Integration Diagram: Transformer3D Model in LTX-Video Pipeline**

Sources: [ltx_video/models/transformers/transformer3d.py:48-161]()

## Technical Specifications

### Model Configuration

The Transformer3D Model can be configured with various parameters:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `num_attention_heads` | Number of attention heads | 16 |
| `attention_head_dim` | Dimension of each attention head | 88 |
| `in_channels` | Input channels for `patchify_proj` | None |
| `out_channels` | Output channels for `proj_out` | None |
| `num_layers` | Number of transformer blocks | 1 |
| `dropout` | Dropout probability | 0.0 |
| `norm_num_groups` | Number of groups for normalization | 32 |
| `cross_attention_dim` | Dimension of cross-attention inputs | None |
| `attention_bias` | Whether to use bias in attention | False |
| `num_vector_embeds` | Number of vector embeddings | None |
| `activation_fn` | Activation function type | "geglu" |
| `num_embeds_ada_norm` | Number of embeddings for adaptive norm | None |
| `use_linear_projection` | Whether to use linear projection | False |
| `only_cross_attention` | Whether to use only cross-attention | False |
| `double_self_attention` | Whether to use double self-attention | False |
| `upcast_attention` | Whether to upcast attention | False |
| `adaptive_norm` | Type of adaptive normalization | "single_scale_shift" |
| `standardization_norm` | Type of standardization norm | "layer_norm" |
| `norm_elementwise_affine` | Whether norm has elementwise affine | True |
| `norm_eps` | Epsilon for normalization | 1e-5 |
| `attention_type` | Type of attention mechanism | "default" |
| `caption_channels` | Number of caption channels | None |
| `use_tpu_flash_attention` | Whether to use TPU flash attention | False |
| `qk_norm` | Type of query-key normalization | None |
| `positional_embedding_type` | Type of positional embedding | "rope" |
| `positional_embedding_theta` | Theta parameter for RoPE | None |
| `positional_embedding_max_pos` | Max position for embeddings | None |
| `timestep_scale_multiplier` | Scale factor for timestep | None |
| `causal_temporal_positioning` | Whether to use causal masking for time | False |

Sources: [ltx_video/models/transformers/transformer3d.py:52-83]()

### Model Loading

The model supports loading from pre-trained checkpoints:

```python
@classmethod
def from_pretrained(cls, pretrained_model_path, *args, **kwargs):
    # Load model from directory
    if pretrained_model_path.is_dir():
        config_path = pretrained_model_path / "transformer" / "config.json"
        # Load and validate config
        # Load state dict from safetensors files
        # Create model and load weights
    
    # Or load from single safetensors file
    elif pretrained_model_path.is_file() and str(pretrained_model_path).endswith(".safetensors"):
        # Extract config and state dict from file
        # Create model and load weights
    
    return transformer
```

Sources: [ltx_video/models/transformers/transformer3d.py:273-328]()

## Conclusion

The Transformer3D Model is a specialized transformer architecture designed for video generation tasks in the LTX-Video system. It extends traditional transformer concepts with 3D-aware positional embeddings, adaptive normalization, and support for spatiotemporal guidance through skip layer strategies. This enables it to generate temporally coherent videos while maintaining spatial details.

For information about how the attention mechanisms work in detail, see [Attention Mechanisms](#2.3). For information about how this model interacts with the video autoencoder, see [Video Autoencoder](#2.4).

---

# Page: Attention Mechanisms

# Attention Mechanisms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ltx_video/models/transformers/attention.py](ltx_video/models/transformers/attention.py)
- [ltx_video/utils/skip_layer_strategy.py](ltx_video/utils/skip_layer_strategy.py)

</details>



This document covers the attention mechanisms implemented in the LTX-Video system, including the transformer block architecture, attention layers, skip layer strategies for spatiotemporal guidance, and various optimization techniques. The attention system is central to the video generation process and handles both self-attention and cross-attention computations.

For information about the overall transformer architecture, see [Transformer3D Model](#2.2). For details on the complete pipeline integration, see [Pipeline Overview](#2.1).

## BasicTransformerBlock Architecture

The core attention mechanism is implemented in the `BasicTransformerBlock` class, which provides a complete transformer block with self-attention, cross-attention, and feed-forward layers.

### Block Structure

```mermaid
graph TB
    Input["Input Hidden States"] --> Norm1["norm1 (LayerNorm/RMSNorm)"]
    Norm1 --> AdaNorm1["Adaptive Normalization"]
    AdaNorm1 --> SelfAttn["attn1 (Self-Attention)"]
    SelfAttn --> Gate1["gate_msa (Optional)"]
    Gate1 --> Residual1["+ Residual Connection"]
    
    Residual1 --> CrossCheck{"Cross-Attention?"}
    CrossCheck -->|Yes| Norm2Cross["attn2_norm (Optional)"]
    CrossCheck -->|No| Norm2["norm2"]
    
    Norm2Cross --> CrossAttn["attn2 (Cross-Attention)"]
    CrossAttn --> Residual2["+ Residual Connection"]
    Residual2 --> Norm2
    
    Norm2 --> AdaNorm2["Adaptive Normalization"]
    AdaNorm2 --> FF["ff (Feed-Forward)"]
    FF --> Gate2["gate_mlp (Optional)"]
    Gate2 --> Residual3["+ Residual Connection"]
    
    Residual3 --> SkipCheck{"Skip Layer Strategy?"}
    SkipCheck -->|TransformerBlock| SkipMask["Apply Skip Layer Mask"]
    SkipCheck -->|None| Output["Output Hidden States"]
    SkipMask --> Output
    
    Input --> Residual1
    Input --> Residual2  
    Input --> Residual3
    Input --> SkipMask
```

**Sources:** [ltx_video/models/transformers/attention.py:38-321]()

### Adaptive Normalization

The `BasicTransformerBlock` supports three types of adaptive normalization controlled by the `adaptive_norm` parameter:

| Type | Description | Parameters |
|------|-------------|------------|
| `"single_scale_shift"` | Scale and shift normalization | 6 parameters: shift_msa, scale_msa, gate_msa, shift_mlp, scale_mlp, gate_mlp |
| `"single_scale"` | Scale-only normalization | 4 parameters: scale_msa, gate_msa, scale_mlp, gate_mlp |
| `"none"` | No adaptive normalization | Standard layer normalization |

**Sources:** [ltx_video/models/transformers/attention.py:174-178](), [ltx_video/models/transformers/attention.py:226-243]()

## Attention Layer Implementation

The `Attention` class provides the core attention computation with support for both self-attention and cross-attention.

### Attention Features

```mermaid
graph LR
    AttentionInput["Query, Key, Value"] --> QKNorm["Query/Key Normalization"]
    QKNorm --> RoPE["Rotary Positional Embedding"]
    RoPE --> AttentionComp["Attention Computation"]
    
    AttentionComp --> SDPA["Scaled Dot-Product Attention"]
    AttentionComp --> TPUFlash["TPU Flash Attention"]
    
    SDPA --> SkipStrategy["Skip Layer Strategy"]
    TPUFlash --> SkipStrategy
    
    SkipStrategy --> AttentionSkip["AttentionSkip"]
    SkipStrategy --> AttentionValues["AttentionValues"]
    SkipStrategy --> NoSkip["No Skip"]
    
    AttentionSkip --> Output["Output Projection"]
    AttentionValues --> Output
    NoSkip --> Output
```

**Sources:** [ltx_video/models/transformers/attention.py:325-933]()

### Key Components

- **Query/Key Normalization**: Optional RMSNorm or LayerNorm applied to queries and keys
- **Rotary Positional Embeddings**: Applied when `use_rope=True` for positional encoding
- **TPU Flash Attention**: Optimized attention kernel for TPU devices
- **Skip Layer Strategies**: Spatiotemporal guidance through selective layer skipping

**Sources:** [ltx_video/models/transformers/attention.py:431-441](), [ltx_video/models/transformers/attention.py:917-932](), [ltx_video/models/transformers/attention.py:1026-1055]()

## Skip Layer Strategies

The skip layer strategy system enables spatiotemporal guidance by selectively skipping attention computations in certain layers.

### Strategy Types

```mermaid
graph TD
    SkipMask["Skip Layer Mask"] --> Strategy{"Skip Layer Strategy"}
    
    Strategy --> AttentionSkip["AttentionSkip"]
    Strategy --> AttentionValues["AttentionValues"]
    Strategy --> Residual["Residual"]
    Strategy --> TransformerBlock["TransformerBlock"]
    
    AttentionSkip --> AttentionSkipLogic["output = attention_output * mask + input * (1 - mask)"]
    AttentionValues --> AttentionValuesLogic["output = attention_output * mask + values * (1 - mask)"]
    Residual --> ResidualLogic["output = output + residual * mask"]
    TransformerBlock --> TransformerBlockLogic["output = block_output * mask + input * (1 - mask)"]
```

**Sources:** [ltx_video/utils/skip_layer_strategy.py:1-8](), [ltx_video/models/transformers/attention.py:1071-1084]()

### Implementation Details

| Strategy | Application Point | Logic |
|----------|------------------|-------|
| `AttentionSkip` | After attention computation | Blend attention output with original input |
| `AttentionValues` | After attention computation | Blend attention output with raw values |
| `Residual` | After residual connection | Apply mask to residual connection |
| `TransformerBlock` | End of transformer block | Blend block output with original input |

**Sources:** [ltx_video/models/transformers/attention.py:1071-1084](), [ltx_video/models/transformers/attention.py:1104-1108](), [ltx_video/models/transformers/attention.py:312-319]()

## Attention Processors

The attention system uses processors to handle different attention computation strategies.

### Processor Architecture

```mermaid
graph TB
    subgraph "AttnProcessor2_0"
        Input2_0["Input"] --> Normalization2_0["Spatial/Group Normalization"]
        Normalization2_0 --> QKV2_0["Query/Key/Value Projection"]
        QKV2_0 --> RoPE2_0["RoPE (if enabled)"]
        RoPE2_0 --> Reshape2_0["Reshape for Multi-Head"]
        Reshape2_0 --> SDPA2_0["F.scaled_dot_product_attention"]
        SDPA2_0 --> SkipLogic2_0["Skip Layer Logic"]
        SkipLogic2_0 --> OutputProj2_0["Output Projection"]
    end
    
    subgraph "AttnProcessor"
        Input["Input"] --> Normalization["Spatial/Group Normalization"]
        Normalization --> QKV["Query/Key/Value Projection"]
        QKV --> HeadReshape["Head Reshape"]
        HeadReshape --> AttentionScores["Manual Attention Scores"]
        AttentionScores --> MatMul["Matrix Multiplication"]
        MatMul --> BatchReshape["Batch Reshape"]
        BatchReshape --> OutputProj["Output Projection"]
    end
    
    subgraph "TPU Flash Attention"
        TPUInput["Input"] --> TPUCheck["Sequence Length Check (128 divisible)"]
        TPUCheck --> FlashKernel["flash_attention() kernel"]
        FlashKernel --> TPUOutput["Output"]
    end
```

**Sources:** [ltx_video/models/transformers/attention.py:935-1114](), [ltx_video/models/transformers/attention.py:1117-1201](), [ltx_video/models/transformers/attention.py:1026-1055]()

### Processor Selection

The system automatically selects `AttnProcessor2_0` by default, which uses PyTorch's `scaled_dot_product_attention` for optimized performance. TPU flash attention is used when `use_tpu_flash_attention=True`.

**Sources:** [ltx_video/models/transformers/attention.py:518-524](), [ltx_video/models/transformers/attention.py:1026-1055]()

## Feed-Forward Network

The feed-forward component completes each transformer block with a two-layer MLP.

### Activation Functions

```mermaid
graph LR
    Input["Input"] --> ActFn{"Activation Function"}
    
    ActFn --> GELU["GELU"]
    ActFn --> GELUApprox["GELU Approximate"]
    ActFn --> GEGLU["GEGLU"]
    ActFn --> GEGLUApprox["GEGLU Approximate"]
    
    GELU --> Dropout["Dropout"]
    GELUApprox --> Dropout
    GEGLU --> Dropout
    GEGLUApprox --> Dropout
    
    Dropout --> LinearOut["Linear Output"]
    LinearOut --> FinalDropout["Final Dropout (Optional)"]
    FinalDropout --> Output["Output"]
```

**Sources:** [ltx_video/models/transformers/attention.py:1204-1264]()

### Configuration

- **Inner Dimension**: Configurable via `inner_dim` parameter or calculated as `dim * mult`
- **Activation Functions**: Supports GELU, GEGLU, and their approximate variants
- **Dropout**: Applied after activation and optionally after final projection
- **Chunked Processing**: Supports chunked feed-forward for memory efficiency

**Sources:** [ltx_video/models/transformers/attention.py:1218-1255](), [ltx_video/models/transformers/attention.py:298-304]()

## Optimization Techniques

### Memory Optimization

- **Chunked Feed-Forward**: Processes feed-forward in chunks to reduce memory usage
- **Gradient Checkpointing**: Supported via `@maybe_allow_in_graph` decorator
- **Attention Mask Preparation**: Efficient mask handling for different sequence lengths

### Performance Optimization

- **TPU Flash Attention**: Specialized kernel for TPU devices with sequence length constraints
- **Scaled Dot-Product Attention**: Uses PyTorch's optimized SDPA implementation
- **Query/Key Normalization**: Optional normalization for training stability

**Sources:** [ltx_video/models/transformers/attention.py:19](), [ltx_video/models/transformers/attention.py:1026-1055](), [ltx_video/models/transformers/attention.py:1057-1064]()

---

# Page: Video Autoencoder

# Video Autoencoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ltx_video/models/autoencoders/causal_conv3d.py](ltx_video/models/autoencoders/causal_conv3d.py)
- [ltx_video/models/autoencoders/causal_video_autoencoder.py](ltx_video/models/autoencoders/causal_video_autoencoder.py)
- [ltx_video/models/autoencoders/conv_nd_factory.py](ltx_video/models/autoencoders/conv_nd_factory.py)
- [ltx_video/models/autoencoders/dual_conv3d.py](ltx_video/models/autoencoders/dual_conv3d.py)
- [ltx_video/models/autoencoders/vae.py](ltx_video/models/autoencoders/vae.py)

</details>



## Purpose and Scope

The Video Autoencoder is a core component of the LTX-Video system that handles the encoding and decoding of videos to and from latent space representation. This document covers the `CausalVideoAutoencoder` implementation, its encoder-decoder architecture, specialized convolution operations, and integration with the video generation pipeline.

For information about the broader pipeline integration, see [Pipeline Overview](#2.1). For transformer model details that operate on the encoded latent representations, see [Transformer3D Model](#2.2).

## Architecture Overview

The video autoencoder follows a Variational Autoencoder (VAE) architecture with specialized components for video processing. The system consists of an encoder that compresses video data into a latent representation and a decoder that reconstructs the video from this latent space.

```mermaid
graph TB
    Input[Input Video] --> Patchify[Patchify Operation]
    Patchify --> Encoder[Encoder]
    Encoder --> ConvIn[conv_in]
    ConvIn --> DownBlocks[Down Blocks]
    DownBlocks --> ConvNormOut[conv_norm_out]
    ConvNormOut --> ConvOut[conv_out]
    ConvOut --> LatentMoments[Latent Moments]
    
    LatentMoments --> QuantConv[quant_conv]
    QuantConv --> DiagonalGaussian[DiagonalGaussianDistribution]
    DiagonalGaussian --> LatentSample[Latent Sample]
    
    LatentSample --> PostQuantConv[post_quant_conv]
    PostQuantConv --> Decoder[Decoder]
    Decoder --> ConvInDec[conv_in]
    ConvInDec --> UpBlocks[Up Blocks]
    UpBlocks --> ConvNormOutDec[conv_norm_out]
    ConvNormOutDec --> ConvOutDec[conv_out]
    ConvOutDec --> Unpatchify[Unpatchify Operation]
    Unpatchify --> OutputVideo[Output Video]
    
    style Encoder fill:#e8f5e8
    style Decoder fill:#f3e5f5
    style LatentSample fill:#fff3e0
```

**Sources:** [ltx_video/models/autoencoders/causal_video_autoencoder.py:33-177](), [ltx_video/models/autoencoders/vae.py:16-42]()

## Core Components

### CausalVideoAutoencoder

The `CausalVideoAutoencoder` class extends `AutoencoderKLWrapper` and serves as the main entry point for video encoding and decoding operations. It supports both 2D and 3D convolutions with configurable dimensions.

| Property | Description | Implementation |
|----------|-------------|----------------|
| `spatial_downscale_factor` | Spatial compression ratio | Based on compress blocks count × patch_size |
| `temporal_downscale_factor` | Temporal compression ratio | Based on temporal compression blocks |
| `is_video_supported` | Whether model supports video | True if dims != 2 |

```mermaid
graph LR
    CausalVideoAutoencoder[CausalVideoAutoencoder] --> AutoencoderKLWrapper[AutoencoderKLWrapper]
    CausalVideoAutoencoder --> EncoderComp[Encoder]
    CausalVideoAutoencoder --> DecoderComp[Decoder]
    
    AutoencoderKLWrapper --> ModelMixin[ModelMixin]
    AutoencoderKLWrapper --> ConfigMixin[ConfigMixin]
    
    EncoderComp --> ConvIn[conv_in]
    EncoderComp --> DownBlocks[down_blocks]
    EncoderComp --> ConvOut[conv_out]
    
    DecoderComp --> ConvInDec[conv_in]
    DecoderComp --> UpBlocks[up_blocks]
    DecoderComp --> ConvOutDec[conv_out]
    
    DownBlocks --> UNetMidBlock3D[UNetMidBlock3D]
    DownBlocks --> ResnetBlock3D[ResnetBlock3D]
    DownBlocks --> CompressBlocks[Compress Blocks]
    
    UpBlocks --> UNetMidBlock3DDec[UNetMidBlock3D]
    UpBlocks --> ResnetBlock3DDec[ResnetBlock3D]
    UpBlocks --> UpscaleBlocks[Upscale Blocks]
```

**Sources:** [ltx_video/models/autoencoders/causal_video_autoencoder.py:33-177](), [ltx_video/models/autoencoders/causal_video_autoencoder.py:208-241]()

### Encoder Architecture

The `Encoder` class compresses input video data into latent representations through a series of downsampling blocks. It supports various block types for different compression strategies.

| Block Type | Purpose | Stride Pattern |
|------------|---------|----------------|
| `res_x` | Residual processing | (1,1,1) |
| `compress_time` | Temporal compression | (2,1,1) |
| `compress_space` | Spatial compression | (1,2,2) |
| `compress_all` | Full compression | (2,2,2) |
| `compress_all_res` | Residual full compression | (2,2,2) |

```mermaid
graph TB
    InputVideo[Input Video] --> Patchify[patchify]
    Patchify --> ConvIn[conv_in]
    ConvIn --> DownBlock1[down_blocks[0]]
    DownBlock1 --> DownBlock2[down_blocks[1]]
    DownBlock2 --> DownBlockN[down_blocks[n]]
    DownBlockN --> ConvNormOut[conv_norm_out]
    ConvNormOut --> ConvAct[conv_act SiLU]
    ConvAct --> ConvOut[conv_out]
    ConvOut --> LatentLogVar[latent_log_var processing]
    LatentLogVar --> OutputMoments[Output Moments]
    
    subgraph "Block Types"
        ResX[res_x UNetMidBlock3D]
        CompressTime[compress_time]
        CompressSpace[compress_space]
        CompressAll[compress_all]
        CompressAllRes[compress_all_res SpaceToDepthDownsample]
    end
```

**Sources:** [ltx_video/models/autoencoders/causal_video_autoencoder.py:315-555](), [ltx_video/models/autoencoders/causal_video_autoencoder.py:376-472]()

### Decoder Architecture

The `Decoder` class reconstructs video data from latent representations through upsampling blocks. It supports causal decoding and optional timestep conditioning.

```mermaid
graph TB
    LatentInput[Latent Input] --> ConvIn[conv_in]
    ConvIn --> UpBlock1[up_blocks[0]]
    UpBlock1 --> UpBlock2[up_blocks[1]]
    UpBlock2 --> UpBlockN[up_blocks[n]]
    UpBlockN --> ConvNormOut[conv_norm_out]
    ConvNormOut --> TimestepConditioning{timestep_conditioning}
    TimestepConditioning -->|Yes| TimestepEmbed[timestep embeddings]
    TimestepConditioning -->|No| ConvAct[conv_act SiLU]
    TimestepEmbed --> ConvAct
    ConvAct --> ConvOut[conv_out]
    ConvOut --> Unpatchify[unpatchify]
    Unpatchify --> OutputVideo[Output Video]
    
    subgraph "Up Block Types"
        ResXUp[res_x UNetMidBlock3D]
        AttnResX[attn_res_x UNetMidBlock3D]
        ResXY[res_x_y ResnetBlock3D]
        DecompressTime[compress_time DepthToSpaceUpsample]
        DecompressSpace[compress_space DepthToSpaceUpsample]
        DecompressAll[compress_all DepthToSpaceUpsample]
    end
```

**Sources:** [ltx_video/models/autoencoders/causal_video_autoencoder.py:558-801](), [ltx_video/models/autoencoders/causal_video_autoencoder.py:627-696]()

## Convolution Implementations

The autoencoder uses specialized convolution operations optimized for video processing through a factory pattern.

### Convolution Factory

The `make_conv_nd` function creates appropriate convolution layers based on dimensionality and requirements:

| Dimension | Type | Implementation |
|-----------|------|----------------|
| 2 | Standard 2D | `torch.nn.Conv2d` |
| 3 | Standard 3D | `torch.nn.Conv3d` |
| 3 (causal) | Causal 3D | `CausalConv3d` |
| (2,1) | Dual 3D | `DualConv3d` |

**Sources:** [ltx_video/models/autoencoders/conv_nd_factory.py:9-73]()

### CausalConv3d

Implements causal convolutions for temporal processing, ensuring that each frame only depends on previous frames.

```mermaid
graph LR
    Input[Input] --> PadCheck{causal}
    PadCheck -->|True| CausalPad[first_frame_pad × time_kernel_size-1]
    PadCheck -->|False| NonCausalPad[first_frame_pad + last_frame_pad]
    CausalPad --> Conv3D[Conv3d]
    NonCausalPad --> Conv3D
    Conv3D --> Output[Output]
    
    subgraph "Causal Padding"
        FirstFrame[first_frame_pad]
        TimeKernel[time_kernel_size]
        Repeat[repeat operation]
    end
```

**Sources:** [ltx_video/models/autoencoders/causal_conv3d.py:7-64]()

### DualConv3d

Implements separable 3D convolutions by decomposing into spatial and temporal components for efficiency.

```mermaid
graph TB
    Input3D[Input] --> Conv2D[Spatial Conv2d]
    Conv2D --> SkipCheck{skip_time_conv}
    SkipCheck -->|True| Output[Output]
    SkipCheck -->|False| Conv1D[Temporal Conv1d]
    Conv1D --> Output
    
    subgraph "Weight Decomposition"
        Weight1[weight1: spatial kernel]
        Weight2[weight2: temporal kernel]
        IntermediateChannels[intermediate_channels]
    end
    
    subgraph "Processing Modes"
        Use3D[use_conv3d: F.conv3d]
        Use2D[use_conv3d=False: F.conv2d + F.conv1d]
    end
```

**Sources:** [ltx_video/models/autoencoders/dual_conv3d.py:10-188]()

## VAE Processing Pipeline

The autoencoder integrates with the broader VAE framework through the `AutoencoderKLWrapper` class, which provides encoding, decoding, and tiling functionality.

### Encoding Process

```mermaid
graph TB
    InputVideo[Input Video] --> TilingCheck{use_z_tiling or use_hw_tiling}
    TilingCheck -->|Yes| TiledEncode[_hw_tiled_encode]
    TilingCheck -->|No| DirectEncode[_encode]
    TiledEncode --> Encoder[encoder]
    DirectEncode --> Encoder
    Encoder --> QuantConv[quant_conv]
    QuantConv --> NormalizeLatent[_normalize_latent_channels]
    NormalizeLatent --> DiagonalGaussian[DiagonalGaussianDistribution]
    DiagonalGaussian --> AutoencoderKLOutput[AutoencoderKLOutput]
```

**Sources:** [ltx_video/models/autoencoders/vae.py:226-259](), [ltx_video/models/autoencoders/vae.py:286-290]()

### Decoding Process

```mermaid
graph TB
    LatentInput[Latent Input] --> TilingCheck{use_z_tiling or use_hw_tiling}
    TilingCheck -->|Yes| TiledDecode[_hw_tiled_decode]
    TilingCheck -->|No| DirectDecode[_decode]
    TiledDecode --> UnnormalizeLatent[_unnormalize_latent_channels]
    DirectDecode --> UnnormalizeLatent
    UnnormalizeLatent --> PostQuantConv[post_quant_conv]
    PostQuantConv --> Decoder[decoder]
    Decoder --> DecoderOutput[DecoderOutput]
    
    subgraph "Tiling Parameters"
        TileSampleMinSize[tile_sample_min_size]
        TileLatentMinSize[tile_latent_min_size]
        TileOverlapFactor[tile_overlap_factor]
    end
```

**Sources:** [ltx_video/models/autoencoders/vae.py:306-350](), [ltx_video/models/autoencoders/vae.py:292-304]()

## Configuration and Model Loading

The autoencoder supports multiple loading mechanisms and configurations:

### Model Loading Strategies

| Source | Path Pattern | Configuration |
|--------|-------------|---------------|
| Local checkpoint | `autoencoder.pth` | `config.json` |
| Diffusers format | `vae/diffusion_pytorch_model.safetensors` | `vae/config.json` |
| Safetensors file | `*.safetensors` | Metadata config |

**Sources:** [ltx_video/models/autoencoders/causal_video_autoencoder.py:34-120]()

### Configuration Parameters

```mermaid
graph LR
    Config[Configuration] --> Dims[dims: 2,3,(2,1)]
    Config --> Channels[in_channels, out_channels, latent_channels]
    Config --> Blocks[encoder_blocks, decoder_blocks]
    Config --> Normalization[norm_layer: group_norm, pixel_norm]
    Config --> PatchSize[patch_size]
    Config --> LatentLogVar[latent_log_var: per_channel, uniform, constant, none]
    Config --> QuantConv[use_quant_conv]
    Config --> Causal[causal_decoder]
    Config --> Timestep[timestep_conditioning]
```

**Sources:** [ltx_video/models/autoencoders/causal_video_autoencoder.py:123-177](), [ltx_video/models/autoencoders/causal_video_autoencoder.py:179-198]()

---

# Page: Rectified Flow Scheduler

# Rectified Flow Scheduler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ltx_video/schedulers/rf.py](ltx_video/schedulers/rf.py)

</details>



The Rectified Flow Scheduler is a critical component in the LTX-Video generation pipeline responsible for managing the diffusion process during video generation. It controls how the model progresses through timesteps during the denoising process, implementing an ODE-based (Ordinary Differential Equation) approach known as rectified flow.

This document covers the implementation, configuration, and usage of the Rectified Flow Scheduler within the LTX-Video system. For information about the overall video pipeline architecture, see [Pipeline Overview](#2.1), and for details about the transformer model that works with this scheduler, see [Transformer3D Model](#2.2).

## Scheduler Overview

The `RectifiedFlowScheduler` implements a deterministic ODE solver that progressively denoises latent representations during video generation. The scheduler transforms random noise into coherent video content by predicting velocity fields through the `step()` method, following the rectified flow framework.

**Core ODE Integration Formula**
```mermaid
flowchart LR
    subgraph "Rectified Flow Process"
        direction LR
        t1["t=1.0\n(Pure Noise)"] --> |"step() with velocity"|t075["t=0.75\nPartially Denoised"]
        t075 --> |"step() with velocity"|t05["t=0.5\nMore Denoised"]
        t05 --> |"step() with velocity"|t0["t≈0.0\nClean Sample"]
    end

    subgraph "RectifiedFlowScheduler Methods"
        direction TB
        set_timesteps["set_timesteps()"] --> get_initial_timesteps["get_initial_timesteps()"]
        get_initial_timesteps --> shift_timesteps["shift_timesteps()"]
        shift_timesteps --> step["step()"]
    end

    t1 <--> set_timesteps
    t075 <--> step
    t05 <--> step
```

Sources: [ltx_video/schedulers/rf.py:176-387]()

## Scheduler Architecture

The `RectifiedFlowScheduler` class inherits from three base classes to provide scheduling, configuration, and timestep shifting capabilities:

**Class Inheritance Structure**
```mermaid
classDiagram
    class SchedulerMixin {
        +order: int
        +step_index: int
        +Common diffusers scheduler interface
    }
    class ConfigMixin {
        +config: dict
        +register_to_config()
        +from_config()
    }
    class TimestepShifter {
        <<abstract>>
        +shift_timesteps(samples_shape, timesteps)*
    }
    class RectifiedFlowScheduler {
        +order: int = 1
        +init_noise_sigma: float = 1.0
        +__init__(num_train_timesteps, shifting, base_resolution, target_shift_terminal, sampler, shift)
        +get_initial_timesteps(num_timesteps, shift)
        +shift_timesteps(samples_shape, timesteps)
        +set_timesteps(num_inference_steps, samples_shape, timesteps, device)
        +step(model_output, timestep, sample, return_dict, stochastic_sampling)
        +add_noise(original_samples, noise, timesteps)
        +from_pretrained(pretrained_model_path)
        +scale_model_input(sample, timestep)
    }
    SchedulerMixin <|-- RectifiedFlowScheduler
    ConfigMixin <|-- RectifiedFlowScheduler
    TimestepShifter <|-- RectifiedFlowScheduler
```

Sources: [ltx_video/schedulers/rf.py:176-199](), [ltx_video/schedulers/rf.py:152-155]()

### Core Components

The scheduler has several key components that work together during the video generation process:

1. **Timestep Management**: Controls the progression from noise to clean samples
2. **Resolution-Dependent Shifting**: Adjusts timesteps based on image/video dimensions
3. **Denoising Logic**: Implements the actual ODE solver step

## Timestep Management

The scheduler generates a sequence of timesteps that gradually progress from 1 (pure noise) to a value approaching 0 (clean samples). These timesteps are used during the denoising loop to control how much noise is removed at each step.

### Timestep Generation Strategies

The `get_initial_timesteps()` method supports three different sampling strategies controlled by the `sampler` parameter:

| Strategy | Description | Implementation | Key Parameters |
|----------|-------------|----------------|----------------|
| `"Uniform"` | Linear spacing from 1 to 1/num_timesteps | `torch.linspace(1, 1/num_timesteps, num_timesteps)` | `num_timesteps` |
| `"LinearQuadratic"` | Linear schedule for first half, quadratic for second half | `linear_quadratic_schedule(num_timesteps)` | `threshold_noise=0.025`, `linear_steps=num_steps//2` |
| `"Constant"` | Time-shifted uniform schedule | `time_shift(shift, 1, torch.linspace(...))` | `shift` parameter required |

**Linear Quadratic Schedule Details**
```mermaid
graph LR
    subgraph "linear_quadratic_schedule Function"
        linear_steps["Linear Steps\n(first half)"] --> threshold["Threshold Noise\n(0.025)"]
        threshold --> quadratic_steps["Quadratic Steps\n(second half)"]
        quadratic_steps --> final_schedule["Final Schedule\n+ [1.0]"]
    end
    
    subgraph "Mathematical Components"
        quadratic_coef["quadratic_coef"] --> linear_coef["linear_coef"]
        linear_coef --> const["const"]
    end
```

Sources: [ltx_video/schedulers/rf.py:201-214](), [ltx_video/schedulers/rf.py:25-46]()

### Timestep Resolution-Dependent Shifting

The `shift_timesteps()` method adjusts timesteps based on the resolution of the generated content to maintain consistent quality across different output dimensions. This is controlled by the `shifting` parameter.

**Shifting Strategy Flow**
```mermaid
flowchart TD
    set_timesteps["set_timesteps()"] --> get_initial_timesteps["get_initial_timesteps()"]
    get_initial_timesteps --> |"Base timesteps"| shift_timesteps["shift_timesteps()"]
    shift_timesteps --> |"Resolution-adjusted\ntimesteps"| denoising_loop["Denoising Loop"]
    
    subgraph "Shifting Strategies"
        sd3_shift["SD3 Shifting\nsd3_resolution_dependent_timestep_shift()"]
        simple_shift["SimpleDiffusion Shifting\nsimple_diffusion_resolution_dependent_timestep_shift()"]
        no_shift["No Shifting\nReturn original timesteps"]
    end
    
    shift_timesteps --> sd3_shift
    shift_timesteps --> simple_shift
    shift_timesteps --> no_shift
```

**Shifting Algorithm Details**

| Shifting Type | Function | Resolution Calculation | Key Parameters |
|---------------|----------|----------------------|----------------|
| `"SD3"` | `sd3_resolution_dependent_timestep_shift()` | `m = math.prod(samples_shape[2:])` | `target_shift_terminal` |
| `"SimpleDiffusion"` | `simple_diffusion_resolution_dependent_timestep_shift()` | `m = math.prod(samples_shape[2:])` | `base_resolution=32*32` |
| `None` | No shifting applied | N/A | N/A |

**SD3 Shifting Implementation**
```mermaid
graph LR
    samples_shape["samples_shape"] --> m["m = math.prod(samples_shape[2:])"]
    m --> get_normal_shift["get_normal_shift(m)"]
    get_normal_shift --> time_shift["time_shift(shift, 1, timesteps)"]
    time_shift --> stretch["strech_shifts_to_terminal()\n(if target_shift_terminal)"]
```

Sources: [ltx_video/schedulers/rf.py:216-225](), [ltx_video/schedulers/rf.py:112-149](), [ltx_video/schedulers/rf.py:49-66](), [ltx_video/schedulers/rf.py:85-109]()

## Denoising Process

The denoising process is implemented in the `step()` method, which is called at each iteration of the generation loop. It takes the model's output (predicted velocity), the current timestep, and the current latent sample, then computes the next sample in the sequence.

```mermaid
sequenceDiagram
    participant Pipeline as "LTXVideoPipeline"
    participant Transformer as "Transformer3DModel"
    participant Scheduler as "RectifiedFlowScheduler"
    
    Pipeline->>Transformer: forward(hidden_states, timestep)
    Transformer-->>Pipeline: Return velocity prediction
    Pipeline->>Scheduler: step(model_output, timestep, sample)
    Note right of Scheduler: Computes dt between<br/>current and next timestep
    Scheduler->>Scheduler: Calculate previous sample<br/>prev_sample = sample - dt * model_output
    Scheduler-->>Pipeline: Return denoised sample
    Pipeline->>Transformer: Next iteration with new sample
```

Sources: [ltx_video/schedulers/rf.py:289-358]()

### Step Implementation

The `step()` method implements the core ODE solver with support for both global and per-token timesteps. The method computes the time differential and applies the rectified flow update rule.

**Timestep Differential Calculation**
```mermaid
flowchart TD
    timestep["Input timestep"] --> check_dim["Check timestep.ndim"]
    check_dim --> |"ndim == 0"| global_case["Global Timestep Case"]
    check_dim --> |"ndim == 2"| per_token_case["Per-Token Timestep Case"]
    
    global_case --> lower_mask_global["lower_mask = timesteps_padded < timestep - t_eps"]
    lower_mask_global --> lower_timestep_global["lower_timestep = timesteps_padded[lower_mask][0]"]
    lower_timestep_global --> dt_global["dt = timestep - lower_timestep"]
    
    per_token_case --> lower_mask_token["lower_mask = timesteps_padded[:, None, None] < timestep[None] - t_eps"]
    lower_mask_token --> lower_timestep_token["lower_timestep, _ = lower_timestep.max(dim=0)"]
    lower_timestep_token --> dt_token["dt = (timestep - lower_timestep)[..., None]"]
    
    dt_global --> apply_update["Apply ODE Update"]
    dt_token --> apply_update
```

**ODE Update Rules**

| Sampling Mode | Formula | Implementation |
|---------------|---------|----------------|
| Deterministic | `prev_sample = sample - dt * model_output` | Standard rectified flow integration |
| Stochastic | `x0 = sample - timestep * model_output`<br>`prev_sample = add_noise(x0, noise, next_timestep)` | Adds noise to predicted x0 |

**Stochastic Sampling Process**
```mermaid
graph LR
    sample["sample"] --> compute_x0["x0 = sample - timestep * model_output"]
    compute_x0 --> next_timestep["next_timestep = timestep - dt"]
    next_timestep --> add_noise["add_noise(x0, randn, next_timestep)"]
    add_noise --> prev_sample["prev_sample"]
```

Sources: [ltx_video/schedulers/rf.py:305-374](), [ltx_video/schedulers/rf.py:349-370]()

## Configuration Options

The `RectifiedFlowScheduler.__init__()` method accepts several parameters to control scheduling behavior:

| Parameter | Type | Description | Default | Required For |
|-----------|------|-------------|---------|-------------|
| `num_train_timesteps` | `int` | Number of timesteps used during training | `1000` | All samplers |
| `shifting` | `Optional[str]` | Resolution-dependent shifting type | `None` | Options: `"SD3"`, `"SimpleDiffusion"` |
| `base_resolution` | `int` | Reference resolution for SimpleDiffusion shifting | `32*32` | `shifting="SimpleDiffusion"` |
| `target_shift_terminal` | `Optional[float]` | Target terminal value for SD3 shifting | `None` | `shifting="SD3"` |
| `sampler` | `Optional[str]` | Timestep generation strategy | `"Uniform"` | Options: `"Uniform"`, `"LinearQuadratic"`, `"Constant"` |
| `shift` | `Optional[float]` | Fixed shift value for constant sampler | `None` | `sampler="Constant"` |

**Parameter Validation**
```mermaid
graph TD
    init["__init__()"] --> check_sampler["Check sampler type"]
    check_sampler --> |"Constant"| require_shift["Assert shift is not None"]
    check_sampler --> |"Uniform/LinearQuadratic"| proceed["Proceed with initialization"]
    require_shift --> set_attributes["Set instance attributes"]
    proceed --> set_attributes
    set_attributes --> get_initial_timesteps["self.timesteps = get_initial_timesteps()"]
```

Sources: [ltx_video/schedulers/rf.py:179-199](), [ltx_video/schedulers/rf.py:209-214]()

## Initialization and Usage

The scheduler can be initialized directly or loaded from a pretrained model:

### Direct Initialization

```python
scheduler = RectifiedFlowScheduler(
    num_train_timesteps=1000,
    shifting="SD3",
    sampler="Uniform"
)
```

### Loading from Pretrained Model

The `from_pretrained()` class method supports loading scheduler configurations from both single files and directory structures:

**Loading Process**
```mermaid
flowchart TD
    from_pretrained["RectifiedFlowScheduler.from_pretrained(path)"] --> check_path["Check path type"]
    check_path --> |"is_file()"| single_file["Single File Loading"]
    check_path --> |"is_dir()"| directory["Directory Loading"]
    
    single_file --> safe_open["safe_open() with safetensors"]
    safe_open --> metadata["Extract metadata['config']"]
    metadata --> scheduler_config["config = configs['scheduler']"]
    
    directory --> config_path["scheduler/scheduler_config.json"]
    config_path --> load_json["json.load()"]
    load_json --> mapping["diffusers_and_ours_config_mapping"]
    mapping --> scheduler_config
    
    scheduler_config --> from_config["RectifiedFlowScheduler.from_config(config)"]
```

**Usage Examples**
```python
# Load from single safetensors file
scheduler = RectifiedFlowScheduler.from_pretrained("model.safetensors")

# Load from directory structure
scheduler = RectifiedFlowScheduler.from_pretrained("model_directory/")
```

Sources: [ltx_video/schedulers/rf.py:264-286](), [ltx_video/utils/diffusers_config_mapping.py:19-23]()

## Integration with the Pipeline

Within the LTX-Video pipeline, the scheduler interacts with other components during the generation process:

```mermaid
flowchart TD
    Input["Input: Text Prompt / Image"] --> Pipeline["LTXVideoPipeline"]
    
    subgraph "Generation Loop"
        direction LR
        Pipeline --> |"Initial latents"| T["Transformer3DModel"]
        T --> |"Velocity prediction"| S["RectifiedFlowScheduler"]
        S --> |"Denoised latents"| T
    end
    
    S --> |"Final denoised latents"| V["VideoAutoencoder"]
    V --> Output["Output Video"]
```

Sources: [ltx_video/schedulers/rf.py:289-358]()

## Advanced Features

### Noise Addition

The `add_noise()` method implements the forward noising process used during stochastic sampling. It interpolates between clean samples and noise based on the timestep value.

**Noise Addition Formula**
```mermaid
graph LR
    original_samples["original_samples"] --> alphas["alphas = 1 - sigmas"]
    timesteps["timesteps"] --> sigmas["sigmas = timesteps"]
    sigmas --> append_dims["append_dims(sigmas, original_samples.ndim)"]
    append_dims --> alphas
    noise["noise"] --> noisy_samples["noisy_samples = alphas * original_samples + sigmas * noise"]
    alphas --> noisy_samples
```

**Mathematical Implementation**
- `sigmas = timesteps` (expanded to match tensor dimensions)
- `alphas = 1 - sigmas` 
- `noisy_samples = alphas * original_samples + sigmas * noise`

At timestep `t=0`: `alphas=1, sigmas=0` → returns `original_samples`
At timestep `t=1`: `alphas=0, sigmas=1` → returns `noise`

Sources: [ltx_video/schedulers/rf.py:376-387](), [ltx_video/utils/torch_utils.py:17]()

### Support for Per-Token Timesteps

The scheduler supports both global timesteps (same for entire batch) and per-token timesteps, allowing for fine-grained control over the denoising process:

```python
# Global timestep case
if timestep.ndim == 0:
    lower_mask = timesteps_padded < timestep - t_eps
    lower_timestep = timesteps_padded[lower_mask][0]
    dt = timestep - lower_timestep
# Per-token case
else:
    assert timestep.ndim == 2
    lower_mask = timesteps_padded[:, None, None] < timestep[None] - t_eps
    lower_timestep = lower_mask * timesteps_padded[:, None, None]
    lower_timestep, _ = lower_timestep.max(dim=0)
    dt = (timestep - lower_timestep)[..., None]
```

Sources: [ltx_video/schedulers/rf.py:333-346]()

## Conclusion

The Rectified Flow Scheduler is a crucial component in the LTX-Video system that manages the denoising process during video generation. It implements an ODE-based approach to transform random noise into coherent video content, with configurable strategies for timestep management and resolution-dependent adjustments.

Understanding the scheduler's configuration options and behavior is essential for achieving optimal results when generating videos with the LTX-Video system.

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [inference.py](inference.py)

</details>



This document provides a comprehensive overview of using the LTX-Video system for video generation. It covers the primary usage methods, core concepts, and configuration options. For detailed information on specific topics, refer to the subsections: [Inference Script](#3.1), [Configuration Files](#3.2), [Prompt Enhancement](#3.3), [Conditioning Types](#3.4), and [Integration Options](#3.5).

## Entry Points and Usage Methods

LTX-Video provides several entry points for video generation, each targeting different use cases and technical requirements:

#### Primary Entry Points in Code

```mermaid
flowchart TD
    subgraph "Entry Points"
        InferenceScript["inference.py\n(main CLI entry)"]
        InferFunction["ltx_video.inference.infer()\n(Python API)"]
        LTXPipeline["LTXVideoPipeline\n(Direct pipeline usage)"]
        MultiScalePipeline["LTXMultiScalePipeline\n(Multi-scale generation)"]
    end

    subgraph "Configuration"
        InferenceConfig["InferenceConfig\n(dataclass)"]
        HfArgumentParser["HfArgumentParser\n(CLI argument parsing)"]
        YAMLConfigs["YAML Configuration Files\n(pipeline configs)"]
    end

    subgraph "Integration Interfaces"
        ComfyUINodes["ComfyUI-LTXVideo\n(Node-based interface)"]
        DiffusersIntegration["diffusers.LTXVideoPipeline\n(HuggingFace integration)"]
    end

    InferenceScript --> HfArgumentParser
    HfArgumentParser --> InferenceConfig
    InferenceConfig --> InferFunction
    InferFunction --> LTXPipeline
    InferFunction --> MultiScalePipeline
    
    YAMLConfigs --> InferenceConfig
    ComfyUINodes --> LTXPipeline
    DiffusersIntegration --> LTXPipeline
```

Sources: [inference.py:1-13](). [ltx_video/inference.py](). [ltx_video/pipelines/pipeline_ltx_video.py](). [ltx_video/pipelines/pipeline_ltx_multi_scale.py]()

## Core Generation Modes

The system supports four primary generation modes, each implemented through different conditioning patterns:

| Mode | Description | Key Classes | Configuration |
|------|-------------|-------------|---------------|
| **Text-to-Video** | Generate from text prompts only | `LTXVideoPipeline` | No conditioning items |
| **Image-to-Video** | Generate from image + text | `ConditioningItem` | Single image at frame 0 |
| **Video Extension** | Extend existing videos | `ConditioningItem` | Video segment at target frame |
| **Multi-Conditioning** | Multiple keyframes/segments | `List[ConditioningItem]` | Multiple conditioning items |

Sources: [ltx_video/pipelines/pipeline_ltx_video.py](). [ltx_video/inference.py]()

## Command Line Interface Overview

The primary interface for LTX-Video is the `inference.py` script, which provides a command-line wrapper around the core generation system. The script uses `HfArgumentParser` to process arguments into an `InferenceConfig` dataclass.

#### Basic Usage Pattern

```bash
python inference.py --ckpt_path 'PATH_TO_CHECKPOINT' --prompt "Your detailed prompt here" [OPTIONS]
```

#### Key Command Line Arguments

```mermaid
graph TD
    subgraph "InferenceConfig Fields"
        ckpt_path["ckpt_path\n(model checkpoint)"]
        prompt["prompt\n(text description)"]
        conditioning_media_paths["conditioning_media_paths\n(image/video paths)"]
        conditioning_start_frames["conditioning_start_frames\n(frame positions)"]
        height["height (default: 704)"]
        width["width (default: 1216)"]
        num_frames["num_frames (default: 121)"]
        num_inference_steps["num_inference_steps (default: 40)"]
        guidance_scale["guidance_scale (default: 3.0)"]
        seed["seed (default: 171198)"]
    end

    subgraph "Processing Functions"
        HfArgumentParser --> InferenceConfig
        InferenceConfig --> infer_function["infer() function"]
        infer_function --> create_pipeline["create_ltx_video_pipeline()"]
        create_pipeline --> LTXVideoPipeline
    end

    ckpt_path --> create_pipeline
    prompt --> LTXVideoPipeline
    conditioning_media_paths --> prepare_conditioning["prepare_conditioning()"]
    conditioning_start_frames --> prepare_conditioning
    prepare_conditioning --> LTXVideoPipeline
```

For detailed command-line usage examples and parameter descriptions, see [Inference Script](#3.1).

Sources: [inference.py:1-13](). [ltx_video/inference.py]()

## Pipeline Execution Flow

The system follows a structured pipeline execution flow that transforms user input into generated video output:

#### High-Level Pipeline Flow

```mermaid
sequenceDiagram
    participant CLI as "inference.py"
    participant Config as "InferenceConfig"
    participant InferFunc as "infer()"
    participant Pipeline as "LTXVideoPipeline"
    participant Components as "Model Components"

    CLI->>Config: "HfArgumentParser.parse_args_into_dataclasses()"
    Config->>InferFunc: "infer(config)"
    InferFunc->>Pipeline: "create_ltx_video_pipeline()"
    Pipeline->>Components: "Load T5EncoderModel, Transformer3DModel, CausalVideoAutoencoder, RectifiedFlowScheduler"
    InferFunc->>Pipeline: "pipeline.__call__()"
    Pipeline->>InferFunc: "Generated video frames"
    InferFunc->>CLI: "Save output video"
```

#### Core Pipeline Components

```mermaid
graph TD
    subgraph "Pipeline Creation"
        create_ltx_video_pipeline["create_ltx_video_pipeline()"]
        LTXVideoPipeline["LTXVideoPipeline"]
        LTXMultiScalePipeline["LTXMultiScalePipeline"]
    end

    subgraph "Model Components"
        T5EncoderModel["T5EncoderModel\n(text encoding)"]
        Transformer3DModel["Transformer3DModel\n(video generation)"]
        CausalVideoAutoencoder["CausalVideoAutoencoder\n(VAE encode/decode)"]
        RectifiedFlowScheduler["RectifiedFlowScheduler\n(timestep scheduling)"]
    end

    subgraph "Processing Functions"
        prepare_conditioning["prepare_conditioning()\n(media preprocessing)"]
        ConditioningItem["ConditioningItem\n(conditioning data structure)"]
    end

    create_ltx_video_pipeline --> LTXVideoPipeline
    create_ltx_video_pipeline --> LTXMultiScalePipeline
    LTXVideoPipeline --> T5EncoderModel
    LTXVideoPipeline --> Transformer3DModel
    LTXVideoPipeline --> CausalVideoAutoencoder
    LTXVideoPipeline --> RectifiedFlowScheduler
    prepare_conditioning --> ConditioningItem
    ConditioningItem --> LTXVideoPipeline
```

The complete pipeline workflow is detailed in [Pipeline Overview](#2.1).

Sources: [inference.py:6-9](). [ltx_video/inference.py](). [ltx_video/pipelines/pipeline_ltx_video.py](). [ltx_video/pipelines/pipeline_ltx_multi_scale.py]()

## Configuration System

LTX-Video uses a comprehensive configuration system based on the `InferenceConfig` dataclass, which can be populated through command-line arguments, YAML files, or direct Python instantiation.

#### Configuration Architecture

```mermaid
graph TD
    subgraph "Configuration Sources"
        CLI["Command Line Args\n(inference.py)"]
        YAML["YAML Config Files\n(pipeline configurations)"]
        Python["Direct Python\n(InferenceConfig instantiation)"]
    end

    subgraph "Configuration Processing"
        HfArgumentParser["HfArgumentParser\n(transforms CLI args)"]
        InferenceConfig["InferenceConfig\n(dataclass)"]
        Validation["Configuration Validation\n(field validation)"]
    end

    subgraph "Configuration Categories"
        ModelConfig["Model Configuration\n(ckpt_path, precision)"]
        GenerationConfig["Generation Configuration\n(num_inference_steps, guidance_scale)"]
        MediaConfig["Media Configuration\n(height, width, num_frames)"]
        ConditioningConfig["Conditioning Configuration\n(conditioning_media_paths, conditioning_start_frames)"]
        PerformanceConfig["Performance Configuration\n(device, offload_to_cpu)"]
    end

    CLI --> HfArgumentParser
    YAML --> InferenceConfig
    Python --> InferenceConfig
    HfArgumentParser --> InferenceConfig
    InferenceConfig --> Validation
    
    Validation --> ModelConfig
    Validation --> GenerationConfig
    Validation --> MediaConfig
    Validation --> ConditioningConfig
    Validation --> PerformanceConfig
```

#### Key Configuration Categories

| Category | Key Fields | Purpose |
|----------|------------|---------|
| **Model** | `ckpt_path`, `precision`, `device` | Model loading and execution |
| **Generation** | `num_inference_steps`, `guidance_scale`, `seed` | Core generation parameters |
| **Media** | `height`, `width`, `num_frames`, `frame_rate` | Output video specifications |
| **Conditioning** | `conditioning_media_paths`, `conditioning_start_frames` | Input conditioning control |
| **Performance** | `offload_to_cpu`, `stochastic_sampling` | Performance optimization |

For detailed configuration options and examples, see [Configuration Files](#3.2).

Sources: [inference.py:1-13](). [ltx_video/inference.py]()

## Conditioning System Overview

The conditioning system provides precise control over video generation through the `ConditioningItem` class and `prepare_conditioning()` function:

#### Conditioning Data Flow

```mermaid
graph TD
    subgraph "Input Processing"
        conditioning_media_paths["conditioning_media_paths\n(List[str])"]
        conditioning_start_frames["conditioning_start_frames\n(List[int])"]
        conditioning_strengths["conditioning_strengths\n(List[float])"]
    end

    subgraph "Conditioning Processing"
        prepare_conditioning["prepare_conditioning()\n(media preprocessing)"]
        ConditioningItem["ConditioningItem\n(tensor, start_frame, strength)"]
        ConditioningList["List[ConditioningItem]"]
    end

    subgraph "Pipeline Integration"
        LTXVideoPipeline["LTXVideoPipeline.__call__()"]
        conditioning_items["conditioning_items parameter"]
    end

    conditioning_media_paths --> prepare_conditioning
    conditioning_start_frames --> prepare_conditioning
    conditioning_strengths --> prepare_conditioning
    prepare_conditioning --> ConditioningItem
    ConditioningItem --> ConditioningList
    ConditioningList --> conditioning_items
    conditioning_items --> LTXVideoPipeline
```

#### Conditioning Types

| Type | Implementation | Use Case |
|------|---------------|----------|
| **Image Conditioning** | Single `ConditioningItem` at frame 0 | Image-to-video generation |
| **Video Extension** | `ConditioningItem` with video tensor | Forward/backward video extension |
| **Multi-Conditioning** | Multiple `ConditioningItem` objects | Keyframe animation and complex control |

For detailed conditioning usage patterns and examples, see [Conditioning Types](#3.4).

Sources: [ltx_video/inference.py](). [ltx_video/pipelines/pipeline_ltx_video.py]()

## Prompt Enhancement Overview

The system includes an automatic prompt enhancement pipeline that uses image captioning and LLM models to expand brief prompts into detailed descriptions:

#### Prompt Enhancement Pipeline

```mermaid
flowchart TD
    subgraph "Enhancement Components"
        prompt_enhancer_image_caption_model["prompt_enhancer_image_caption_model\n(Florence-2-large-PromptGen)"]
        prompt_enhancer_llm_model["prompt_enhancer_llm_model\n(Llama-3.2-3B-Instruct)"]
        prompt_enhancement_words_threshold["prompt_enhancement_words_threshold\n(default: 50)"]
    end

    subgraph "Enhancement Process"
        InputPrompt["Input Prompt"]
        WordCountCheck["Word Count Check"]
        ImageCaptioning["Image Captioning\n(if conditioning image present)"]
        LLMEnhancement["LLM Enhancement"]
        EnhancedPrompt["Enhanced Prompt"]
    end

    InputPrompt --> WordCountCheck
    WordCountCheck -->|"< threshold"| ImageCaptioning
    WordCountCheck -->|">= threshold"| EnhancedPrompt
    ImageCaptioning --> LLMEnhancement
    LLMEnhancement --> EnhancedPrompt
    
    prompt_enhancer_image_caption_model --> ImageCaptioning
    prompt_enhancer_llm_model --> LLMEnhancement
    prompt_enhancement_words_threshold --> WordCountCheck
```

The enhancement system is controlled by configuration parameters and can be disabled by setting `prompt_enhancement_words_threshold` to 0.

For detailed prompt enhancement configuration and examples, see [Prompt Enhancement](#3.3).

Sources: [ltx_video/inference.py]()

## Model Variants and Performance

LTX-Video supports multiple model variants optimized for different use cases:

#### Model Variant Configuration

```mermaid
graph TD
    subgraph "Model Variants"
        StandardModel["Standard Model\n(full quality)"]
        DistilledModel["Distilled Model\n(15x faster)"]
        QuantizedModel["Quantized Models\n(FP8, INT8)"]
    end

    subgraph "Performance Parameters"
        num_inference_steps["num_inference_steps\n(40 standard, 8 distilled)"]
        stg_scale["stg_scale\n(1.0 standard, 0 distilled)"]
        stochastic_sampling["stochastic_sampling\n(False standard, True distilled)"]
        precision["precision\n(bfloat16, mixed_precision)"]
    end

    subgraph "Optimization Features"
        offload_to_cpu["offload_to_cpu\n(memory management)"]
        TeaCache["TeaCache\n(2x speedup)"]
        STG["Spatiotemporal Guidance\n(quality enhancement)"]
    end

    StandardModel --> num_inference_steps
    DistilledModel --> num_inference_steps
    DistilledModel --> stg_scale
    DistilledModel --> stochastic_sampling
    StandardModel --> STG
    StandardModel --> offload_to_cpu
    DistilledModel --> TeaCache
```

#### Performance Optimization

| Optimization | Configuration | Performance Impact |
|--------------|---------------|-------------------|
| **Distilled Model** | `num_inference_steps=8`, `stg_scale=0`, `stochastic_sampling=True` | 15x faster inference |
| **CPU Offloading** | `offload_to_cpu=True` | Reduces GPU memory usage |
| **Quantization** | `precision="mixed_precision"` | Faster inference on compatible hardware |
| **TeaCache** | External acceleration | Up to 2x speedup |

For detailed performance optimization strategies, see [Model Variants and Optimization](#4.2).

Sources: [ltx_video/inference.py]()

## Integration Interfaces

LTX-Video provides multiple integration options for different development environments and workflows:

#### Integration Architecture

```mermaid
graph TD
    subgraph "Core Pipeline"
        LTXVideoPipeline["LTXVideoPipeline\n(core implementation)"]
        LTXMultiScalePipeline["LTXMultiScalePipeline\n(multi-scale generation)"]
        infer_function["infer()\n(high-level API)"]
    end

    subgraph "Integration Interfaces"
        ComfyUINodes["ComfyUI-LTXVideo\n(node-based interface)"]
        DiffusersAPI["diffusers.LTXVideoPipeline\n(HuggingFace integration)"]
        PythonAPI["Direct Python API\n(pipeline classes)"]
        CLIInterface["inference.py\n(command-line interface)"]
    end

    subgraph "External Platforms"
        LTXStudio["LTX-Studio\n(online platform)"]
        Replicate["Replicate\n(cloud API)"]
        FalAI["fal.ai\n(serverless API)"]
    end

    LTXVideoPipeline --> ComfyUINodes
    LTXVideoPipeline --> DiffusersAPI
    LTXVideoPipeline --> PythonAPI
    infer_function --> CLIInterface
    
    ComfyUINodes --> LTXStudio
    DiffusersAPI --> Replicate
    PythonAPI --> FalAI
```

#### Integration Methods

| Interface | Target Users | Key Features |
|-----------|-------------|-------------|
| **ComfyUI Nodes** | Visual workflow designers | Node-based interface, advanced editing features |
| **Diffusers API** | HuggingFace ecosystem users | Standardized pipeline interface, model hub integration |
| **Direct Python** | Python developers | Full control, custom implementations |
| **Command Line** | Script users, automation | Batch processing, shell integration |

For detailed integration examples and setup instructions, see [Integration Options](#3.5).

Sources: [ltx_video/pipelines/pipeline_ltx_video.py](). [ltx_video/pipelines/pipeline_ltx_multi_scale.py](). [ltx_video/inference.py]()

## Advanced Performance Options

### Optimizing for Different Hardware

Different hardware configurations require specific settings for optimal performance:

| Hardware | Recommended Settings |
|----------|---------------------|
| High-end GPU (24GB+ VRAM) | Full model, 40 inference steps, higher resolution |
| Mid-range GPU (12-16GB VRAM) | Full model with `--offload_to_cpu`, or distilled model |
| Entry-level GPU (8GB VRAM) | Distilled model with 8 or fewer steps, lower resolution |
| Apple Silicon (MPS) | Requires PyTorch 2.3.0+, use distilled model |

Sources: [README.md:106-107](). [README.md:49-59]()

### 8-bit Model Option

For improved performance on NVIDIA ADA GPUs, you can use LTX-VideoQ8:
- Up to 3X speed-up with no accuracy loss
- Generate 720x480x121 videos in under a minute on RTX 4060 (8GB VRAM)
- Available through Diffusers integration

Sources: [README.md:221-232]()

### TeaCache Acceleration

TeaCache is a training-free caching approach that can accelerate LTX-Video inference:
- Speeds up inference by up to 2x
- Configurable trade-offs between speed and visual quality
- No retraining required

Sources: [README.md:234-243]()

## Troubleshooting

Here are solutions to common issues you might encounter:

1. **Out of memory errors**:
   - Reduce resolution or number of frames
   - Use `--offload_to_cpu` flag
   - Switch to the distilled model
   - Reduce number of inference steps

2. **Poor video quality**:
   - Use more detailed prompts
   - Increase guidance scale (3.0-3.5 recommended)
   - Increase number of inference steps
   - Enable prompt enhancement for brief prompts

3. **Video dimension errors**:
   - Ensure input videos have frame counts following the 8n+1 formula
   - The system will automatically pad dimensions to required values

4. **Slow generation**:
   - Use the distilled model
   - Reduce number of inference steps
   - Consider the 8-bit model (LTX-VideoQ8)
   - Try TeaCache for acceleration

Sources: [README.md:49-59](). [README.md:221-243](). [inference.py:541-545]()

---

# Page: Inference Script

# Inference Script

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [inference.py](inference.py)

</details>



## Purpose and Scope

This document covers the `inference.py` script, which provides the primary command-line interface for running video generation inference with LTX-Video models. The script serves as a thin wrapper around the core inference functionality, parsing command-line arguments into configuration objects and executing the inference pipeline.

For information about the underlying pipeline architecture, see [Pipeline Overview](#2.1). For details about configuration files and YAML-based pipeline setup, see [Configuration Files](#3.2). For programmatic usage via the Python API, see [Quick Start Guide](#1.2).

## Script Architecture

The `inference.py` script follows a simple but effective architecture that leverages the `transformers` library's argument parsing capabilities to provide a clean command-line interface.

### Command-Line Interface Flow

```mermaid
graph TD
    CLI[inference.py] --> HfArgumentParser["HfArgumentParser"]
    HfArgumentParser --> InferenceConfig["InferenceConfig"]
    InferenceConfig --> infer["infer()"]
    infer --> LTXVideoPipeline["LTXVideoPipeline"]
    infer --> LTXMultiScalePipeline["LTXMultiScalePipeline"]
    
    subgraph "Core Functions"
        main["main()"]
        parse_args["parse_args_into_dataclasses()"]
    end
    
    CLI --> main
    main --> parse_args
    parse_args --> InferenceConfig
    
    subgraph "Pipeline Selection"
        pipeline_config["pipeline_config parameter"]
        yaml_configs["YAML Configuration Files"]
    end
    
    InferenceConfig --> pipeline_config
    pipeline_config --> yaml_configs
    yaml_configs --> LTXVideoPipeline
    yaml_configs --> LTXMultiScalePipeline
```

Sources: [inference.py:1-13](), [README.md:184-208]()

### Core Components

The inference script consists of three main components:

| Component | Purpose | Code Reference |
|-----------|---------|----------------|
| `main()` | Entry point function that orchestrates argument parsing and inference execution | [inference.py:6-9]() |
| `HfArgumentParser` | Hugging Face transformers argument parser for structured configuration | [inference.py:7]() |
| `InferenceConfig` | Configuration dataclass that defines all inference parameters | [inference.py:3]() |

## Configuration System

The script uses a dataclass-based configuration system that maps command-line arguments to structured configuration objects.

### Configuration Flow

```mermaid
graph LR
    subgraph "Input Sources"
        CLI_Args["Command Line Arguments"]
        YAML_Config["YAML Pipeline Config"]
        Defaults["Default Values"]
    end
    
    subgraph "Processing"
        HfArgumentParser_proc["HfArgumentParser"]
        InferenceConfig_proc["InferenceConfig Dataclass"]
        parse_args_proc["parse_args_into_dataclasses()"]
    end
    
    subgraph "Output"
        config_obj["Configuration Object"]
        infer_func["infer() Function"]
    end
    
    CLI_Args --> HfArgumentParser_proc
    YAML_Config --> InferenceConfig_proc
    Defaults --> InferenceConfig_proc
    
    HfArgumentParser_proc --> parse_args_proc
    InferenceConfig_proc --> parse_args_proc
    parse_args_proc --> config_obj
    config_obj --> infer_func
```

Sources: [inference.py:7-8](), [README.md:216-224]()

## Command-Line Usage Patterns

The script supports several distinct usage patterns for different video generation scenarios:

### Image-to-Video Generation

```bash
python inference.py --prompt "PROMPT" --conditioning_media_paths IMAGE_PATH --conditioning_start_frames 0 --height HEIGHT --width WIDTH --num_frames NUM_FRAMES --seed SEED --pipeline_config configs/ltxv-13b-0.9.7-distilled.yaml
```

### Video Extension

```bash
python inference.py --prompt "PROMPT" --conditioning_media_paths VIDEO_PATH --conditioning_start_frames START_FRAME --height HEIGHT --width WIDTH --num_frames NUM_FRAMES --seed SEED --pipeline_config configs/ltxv-13b-0.9.7-distilled.yaml
```

### Multi-Condition Generation

```bash
python inference.py --prompt "PROMPT" --conditioning_media_paths IMAGE_OR_VIDEO_PATH_1 IMAGE_OR_VIDEO_PATH_2 --conditioning_start_frames TARGET_FRAME_1 TARGET_FRAME_2 --height HEIGHT --width WIDTH --num_frames NUM_FRAMES --seed SEED --pipeline_config configs/ltxv-13b-0.9.7-distilled.yaml
```

Sources: [README.md:186-208]()

## Parameter Categories

The inference script accepts parameters across several categories:

| Category | Key Parameters | Description |
|----------|----------------|-------------|
| **Generation** | `prompt`, `height`, `width`, `num_frames` | Core generation parameters |
| **Conditioning** | `conditioning_media_paths`, `conditioning_start_frames` | Input media conditioning |
| **Pipeline** | `pipeline_config` | YAML configuration file path |
| **Control** | `seed`, `guidance_scale`, `inference_steps` | Generation control parameters |
| **Output** | `output_path`, `output_format` | Output file configuration |

## Integration with Core System

The inference script acts as a bridge between the command-line interface and the core inference system:

### System Integration Flow

```mermaid
graph TB
    subgraph "Command Line Interface"
        inference_py["inference.py"]
        main_func["main()"]
        HfArgumentParser_sys["HfArgumentParser"]
    end
    
    subgraph "Configuration Layer"
        InferenceConfig_sys["InferenceConfig"]
        pipeline_config_sys["pipeline_config"]
        yaml_files["YAML Configuration Files"]
    end
    
    subgraph "Core Inference System"
        infer_func_sys["infer() function"]
        LTXVideoPipeline_sys["LTXVideoPipeline"]
        LTXMultiScalePipeline_sys["LTXMultiScalePipeline"]
    end
    
    subgraph "Model Components"
        Transformer3DModel_sys["Transformer3DModel"]
        CausalVideoAutoencoder_sys["CausalVideoAutoencoder"]
        RectifiedFlowScheduler_sys["RectifiedFlowScheduler"]
    end
    
    inference_py --> main_func
    main_func --> HfArgumentParser_sys
    HfArgumentParser_sys --> InferenceConfig_sys
    InferenceConfig_sys --> pipeline_config_sys
    pipeline_config_sys --> yaml_files
    InferenceConfig_sys --> infer_func_sys
    infer_func_sys --> LTXVideoPipeline_sys
    infer_func_sys --> LTXMultiScalePipeline_sys
    LTXVideoPipeline_sys --> Transformer3DModel_sys
    LTXVideoPipeline_sys --> CausalVideoAutoencoder_sys
    LTXVideoPipeline_sys --> RectifiedFlowScheduler_sys
```

Sources: [inference.py:1-13](), [README.md:212-225]()

## Model Selection

The script supports multiple model variants through the `pipeline_config` parameter:

| Model Variant | Config File | Use Case |
|---------------|-------------|----------|
| **ltxv-13b-0.9.7-dev** | `configs/ltxv-13b-0.9.7-dev.yaml` | Highest quality, requires more VRAM |
| **ltxv-13b-0.9.7-distilled** | `configs/ltxv-13b-0.9.7-distilled.yaml` | Faster inference, lower VRAM |
| **ltxv-13b-0.9.7-dev-fp8** | `configs/ltxv-13b-0.9.7-dev-fp8.yaml` | Quantized version for efficiency |
| **ltxv-2b-0.9.6-dev** | `configs/ltxv-2b-0.9.6-dev.yaml` | Lower VRAM requirements |

## Error Handling and Validation

The script relies on the `HfArgumentParser` for argument validation and the underlying `InferenceConfig` dataclass for parameter validation. Invalid configurations are caught during the argument parsing phase, providing clear error messages to users.

## Programmatic Alternative

For programmatic usage, the same functionality is available through direct imports:

```python
from ltx_video.inference import infer, InferenceConfig

infer(
    InferenceConfig(
        pipeline_config="configs/ltxv-13b-0.9.7-distilled.yaml",
        prompt=PROMPT,
        height=HEIGHT,
        width=WIDTH,
        num_frames=NUM_FRAMES,
        output_path="output.mp4",
    )
)
```

This approach bypasses the command-line interface while using the same underlying configuration and inference systems.

Sources: [inference.py:1-13](), [README.md:210-225]()

---

# Page: Configuration Files

# Configuration Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/ltxv-13b-0.9.7-dev-fp8.yaml](configs/ltxv-13b-0.9.7-dev-fp8.yaml)
- [configs/ltxv-13b-0.9.7-dev.yaml](configs/ltxv-13b-0.9.7-dev.yaml)
- [configs/ltxv-13b-0.9.7-distilled-fp8.yaml](configs/ltxv-13b-0.9.7-distilled-fp8.yaml)
- [configs/ltxv-13b-0.9.7-distilled.yaml](configs/ltxv-13b-0.9.7-distilled.yaml)
- [configs/ltxv-2b-0.9.1.yaml](configs/ltxv-2b-0.9.1.yaml)
- [configs/ltxv-2b-0.9.5.yaml](configs/ltxv-2b-0.9.5.yaml)
- [configs/ltxv-2b-0.9.6-distilled.yaml](configs/ltxv-2b-0.9.6-distilled.yaml)
- [ltx_video/inference.py](ltx_video/inference.py)

</details>



This document covers the YAML configuration system used by LTX-Video to define pipeline parameters, model settings, and inference options. Configuration files serve as the primary mechanism for selecting model variants and controlling generation behavior without modifying code.

For information about using these configurations in practice, see [Inference Script](#3.1). For details about pipeline architecture, see [Pipeline Overview](#2.1).

## Configuration System Overview

The LTX-Video system uses YAML configuration files to define all pipeline parameters and model settings. These configurations are loaded by the `load_pipeline_config` function and used throughout the inference process to control model behavior, guidance parameters, and processing options.

```mermaid
graph TD
    ConfigFiles["YAML Config Files<br/>configs/*.yaml"] --> LoadFunction["load_pipeline_config()<br/>inference.py:281"]
    LoadFunction --> ParsedConfig["Parsed Configuration<br/>Python Dict"]
    ParsedConfig --> InferFunction["infer()<br/>inference.py:369"]
    InferFunction --> PipelineCreation["create_ltx_video_pipeline()<br/>inference.py:185"]
    InferFunction --> PipelineExecution["Pipeline Execution<br/>LTXVideoPipeline or LTXMultiScalePipeline"]
    
    ParsedConfig --> ModelPath["checkpoint_path"]
    ParsedConfig --> GuidanceParams["guidance_scale, stg_scale, rescaling_scale"]
    ParsedConfig --> TextEncoder["text_encoder_model_name_or_path"]
    ParsedConfig --> PrecisionMode["precision"]
    ParsedConfig --> SamplerConfig["sampler"]
    
    ModelPath --> PipelineCreation
    GuidanceParams --> PipelineExecution
    TextEncoder --> PipelineCreation
    PrecisionMode --> PipelineCreation
    SamplerConfig --> PipelineCreation
```

**Sources:** [ltx_video/inference.py:281-294](), [ltx_video/inference.py:369-370]()

## Configuration File Structure

Configuration files are organized into several categories of parameters that control different aspects of the video generation pipeline:

### Core Pipeline Parameters

| Parameter | Type | Description | Values |
|-----------|------|-------------|--------|
| `pipeline_type` | string | Pipeline architecture type | `"base"`, `"multi-scale"` |
| `checkpoint_path` | string | Path to model checkpoint file | `"ltxv-13b-0.9.7-dev.safetensors"` |
| `precision` | string | Model precision mode | `"bfloat16"`, `"float8_e4m3fn"`, `"mixed_precision"` |
| `sampler` | string | Sampling method | `"from_checkpoint"`, `"uniform"`, `"linear-quadratic"` |

### Guidance and Generation Parameters

| Parameter | Type | Description | Default Range |
|-----------|------|-------------|---------------|
| `guidance_scale` | float/array | Classifier-free guidance strength | 1-8 |
| `stg_scale` | float/array | Spatiotemporal guidance scale | 0-4 |
| `rescaling_scale` | float/array | Rescaling factor for guidance | 0.5-1.0 |
| `num_inference_steps` | int | Number of denoising steps | 8-40 |
| `stg_mode` | string | Spatiotemporal guidance mode | `"attention_values"`, `"attention_skip"`, `"residual"`, `"transformer_block"` |

### Text Processing Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `text_encoder_model_name_or_path` | string | HuggingFace model path for text encoding |
| `prompt_enhancement_words_threshold` | int | Word count threshold for prompt enhancement |
| `prompt_enhancer_image_caption_model_name_or_path` | string | Model for image captioning |
| `prompt_enhancer_llm_model_name_or_path` | string | LLM model for prompt enhancement |

**Sources:** [configs/ltxv-13b-0.9.7-dev.yaml:1-15](), [configs/ltxv-2b-0.9.6-distilled.yaml:1-16]()

## Pipeline Types

The system supports two main pipeline types, each with distinct configuration requirements:

### Base Pipeline Configuration

Base pipelines use a single-pass generation approach with simpler parameter structures:

```yaml
pipeline_type: base
checkpoint_path: "ltxv-2b-0.9.6-distilled-04-25.safetensors"
guidance_scale: 1
stg_scale: 0
rescaling_scale: 1
num_inference_steps: 8
skip_block_list: [19]
```

### Multi-Scale Pipeline Configuration

Multi-scale pipelines perform two-pass generation with different parameters for each pass:

```yaml
pipeline_type: multi-scale
downscale_factor: 0.6666666
spatial_upscaler_model_path: "ltxv-spatial-upscaler-0.9.7.safetensors"

first_pass:
  guidance_scale: [1, 1, 6, 8, 6, 1, 1]
  stg_scale: [0, 0, 4, 4, 4, 2, 1]
  rescaling_scale: [1, 1, 0.5, 0.5, 1, 1, 1]
  guidance_timesteps: [1.0, 0.996, 0.9933, 0.9850, 0.9767, 0.9008, 0.6180]
  skip_block_list: [[], [11, 25, 35, 39], [22, 35, 39], [28], [28], [28], [28]]
  num_inference_steps: 30

second_pass:
  guidance_scale: [1]
  stg_scale: [1]
  rescaling_scale: [1]
  guidance_timesteps: [1.0]
  skip_block_list: [27]
  num_inference_steps: 30
```

**Sources:** [configs/ltxv-2b-0.9.6-distilled.yaml:1-16](), [configs/ltxv-13b-0.9.7-dev.yaml:1-34]()

## Model Variants and Configurations

The system provides several pre-configured model variants, each optimized for different use cases:

```mermaid
graph LR
    subgraph "2B Models"
        ltxv2b091["ltxv-2b-0.9.1.yaml<br/>40 steps, guidance_scale=3"]
        ltxv2b095["ltxv-2b-0.9.5.yaml<br/>40 steps, guidance_scale=3"]
        ltxv2b096["ltxv-2b-0.9.6-distilled.yaml<br/>8 steps, guidance_scale=1"]
    end
    
    subgraph "13B Models"
        ltxv13bdev["ltxv-13b-0.9.7-dev.yaml<br/>Multi-scale, 30 steps"]
        ltxv13bdist["ltxv-13b-0.9.7-distilled.yaml<br/>Multi-scale, timesteps array"]
        ltxv13bdevfp8["ltxv-13b-0.9.7-dev-fp8.yaml<br/>FP8 precision"]
        ltxv13bdistfp8["ltxv-13b-0.9.7-distilled-fp8.yaml<br/>FP8 precision"]
    end
    
    subgraph "Pipeline Types"
        BasePipeline["Base Pipeline<br/>Single-pass generation"]
        MultiScalePipeline["Multi-scale Pipeline<br/>Two-pass generation"]
    end
    
    ltxv2b091 --> BasePipeline
    ltxv2b095 --> BasePipeline
    ltxv2b096 --> BasePipeline
    
    ltxv13bdev --> MultiScalePipeline
    ltxv13bdist --> MultiScalePipeline
    ltxv13bdevfp8 --> MultiScalePipeline
    ltxv13bdistfp8 --> MultiScalePipeline
```

**Sources:** [configs/ltxv-2b-0.9.1.yaml:1-17](), [configs/ltxv-13b-0.9.7-dev.yaml:1-34](), [configs/ltxv-13b-0.9.7-distilled-fp8.yaml:1-29]()

## Configuration Loading and Usage

The configuration system integrates with the inference pipeline through several key functions:

### Loading Process

The `load_pipeline_config` function handles configuration file discovery and parsing:

```mermaid
graph TD
    ConfigPath["pipeline_config parameter"] --> CheckLocal["Check ltx_video/inference.py parent directory"]
    CheckLocal --> CheckAbsolute["Check absolute path"]
    CheckAbsolute --> LoadYAML["yaml.safe_load()"]
    LoadYAML --> ConfigDict["Configuration Dictionary"]
    
    ConfigDict --> ExtractCheckpoint["Extract checkpoint_path"]
    ConfigDict --> ExtractUpsampler["Extract spatial_upscaler_model_path"]
    ConfigDict --> ExtractParams["Extract pipeline parameters"]
    
    ExtractCheckpoint --> HFDownload["hf_hub_download() if needed"]
    ExtractUpsampler --> HFDownload
    
    HFDownload --> CreatePipeline["create_ltx_video_pipeline()"]
    ExtractParams --> CreatePipeline
```

**Sources:** [ltx_video/inference.py:281-294](), [ltx_video/inference.py:372-394]()

### Parameter Application

Configuration parameters are applied at different stages of the inference process:

1. **Model Loading**: `checkpoint_path`, `precision`, `text_encoder_model_name_or_path`
2. **Pipeline Creation**: `pipeline_type`, `spatial_upscaler_model_path` 
3. **Inference Execution**: `guidance_scale`, `stg_scale`, `num_inference_steps`, `skip_block_list`
4. **Guidance Strategy**: `stg_mode` determines `SkipLayerStrategy` enum value

**Sources:** [ltx_video/inference.py:480-499](), [ltx_video/inference.py:526-537](), [ltx_video/inference.py:549-569]()

## Advanced Configuration Features

### Timestep and Guidance Arrays

Multi-scale configurations support arrays for dynamic parameter control across inference steps:

| Parameter | Purpose | Example |
|-----------|---------|---------|
| `guidance_timesteps` | Specific timesteps for guidance application | `[1.0, 0.996, 0.9933, 0.9850, 0.9767, 0.9008, 0.6180]` |
| `guidance_scale` | Per-timestep guidance strength | `[1, 1, 6, 8, 6, 1, 1]` |
| `skip_block_list` | Transformer blocks to skip per timestep | `[[], [11, 25, 35, 39], [22, 35, 39], [28]]` |

### Precision Modes

The system supports multiple precision modes for memory and performance optimization:

- `"bfloat16"`: Standard mixed precision
- `"float8_e4m3fn"`: 8-bit floating point for memory efficiency
- `"mixed_precision"`: Dynamic precision switching

### Stochastic Sampling

The `stochastic_sampling` parameter controls deterministic vs. random sampling behavior during generation.

**Sources:** [configs/ltxv-13b-0.9.7-dev.yaml:16-24](), [configs/ltxv-13b-0.9.7-distilled-fp8.yaml:9-28]()

---

# Page: Prompt Enhancement

# Prompt Enhancement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/ltxv-13b-0.9.7-dev-fp8.yaml](configs/ltxv-13b-0.9.7-dev-fp8.yaml)
- [configs/ltxv-13b-0.9.7-distilled-fp8.yaml](configs/ltxv-13b-0.9.7-distilled-fp8.yaml)
- [ltx_video/inference.py](ltx_video/inference.py)

</details>



## Introduction

The Prompt Enhancement system in LTX-Video automatically transforms simple user-provided text prompts into detailed, cinematic descriptions that produce higher quality video generations. This feature helps bridge the gap between concise user inputs and the rich descriptive prompts that generative video models perform best with.

For information about different types of input conditioning (text, image, video), see [Conditioning Types](#3.4).

## Overview

Prompt Enhancement uses a combination of:
- Large Language Models (LLM) to expand text prompts
- Image captioning models to extract descriptive content from conditioning images
- Carefully crafted system prompts that guide the enhancement process

The system operates in two main modes:
1. **Text-to-Video (T2V) enhancement**: Expands a text-only prompt
2. **Image-to-Video (I2V) enhancement**: Combines image caption with user text to create an enhanced prompt

```mermaid
flowchart TD
    subgraph "User Input"
        UP["User Prompt"]
        CI["Optional Conditioning Image"]
    end

    subgraph "Prompt Enhancement System"
        direction TB
        
        PE["generate_cinematic_prompt()"]
        
        subgraph "Text-to-Video Path"
            T2V["_generate_t2v_prompt()"]
            T2V_SP["System Prompt:\nT2V_CINEMATIC_PROMPT"]
            LLM1["LLM Generation"]
        end
        
        subgraph "Image-to-Video Path"
            I2V["_generate_i2v_prompt()"]
            IC["_generate_image_captions()"]
            I2V_SP["System Prompt:\nI2V_CINEMATIC_PROMPT"]
            LLM2["LLM Generation"]
        end
    end

    EP["Enhanced Prompt"]
    
    UP --> PE
    CI --> PE
    
    PE --> |"No conditioning image"| T2V
    PE --> |"Has conditioning image"| I2V
    
    T2V --> T2V_SP
    T2V_SP --> LLM1
    
    I2V --> IC
    I2V --> I2V_SP
    IC --> I2V
    I2V_SP --> LLM2
    
    LLM1 --> EP
    LLM2 --> EP
    
    EP --> |"Used by"| VG["Video Generation Pipeline"]
```

*Diagram: Prompt Enhancement System Flow*

Sources: [ltx_video/inference.py:455-468](), [ltx_video/inference.py:480-488]()

## How Prompt Enhancement Works

### Activation Mechanism

The system uses a word count threshold to determine whether to enhance a prompt:

```mermaid
flowchart TD
    UP["User Prompt"] --> WC["Count Words in Prompt"]
    WC --> CMP{"Word Count < Threshold?"}
    CMP -->|"Yes"| PE["Enable Prompt Enhancement"]
    CMP -->|"No"| NP["Use Original Prompt"]
    
    PE --> FI{"Has Conditioning Image?"}
    FI -->|"Yes"| I2V["Image-to-Video Enhancement"]
    FI -->|"No"| T2V["Text-to-Video Enhancement"]
    
    I2V --> EP["Enhanced Prompt"]
    T2V --> EP
    NP --> VP["Video Pipeline"]
    EP --> VP
```

*Diagram: Prompt Enhancement Decision Flow*

Sources: [ltx_video/inference.py:455-468]()

### Enhancement Modes

#### Text-to-Video Enhancement

Transforms a simple text prompt into a detailed cinematic description using an LLM with a specialized system prompt:

```
You are an expert cinematic director with many award winning movies, When writing prompts...
```

The system prompt guides the LLM to focus on:
- Detailed, chronological descriptions of actions and scenes
- Specific movements, appearances, camera angles
- Environmental details in a flowing paragraph
- Precise, literal descriptions

#### Image-to-Video Enhancement

When an image is provided as conditioning input, the system:
1. Generates a detailed caption of the image using the image captioning model
2. Combines the image caption with the user's text prompt
3. Uses an LLM with a specialized system prompt to create an enhanced description that maintains fidelity to the image content

The I2V system prompt specifically instructs the model to prioritize the image content over user text when there are contradictions.

Sources: [ltx_video/inference.py:229-247](), [configs/ltxv-13b-0.9.7-distilled-fp8.yaml:11-13]()

## Component Architecture

```mermaid
classDiagram
    class LTXVideoPipeline {
        +prompt_enhancer_image_caption_model
        +prompt_enhancer_image_caption_processor
        +prompt_enhancer_llm_model
        +prompt_enhancer_llm_tokenizer
    }
    
    class create_ltx_video_pipeline {
        +enhance_prompt: bool
        +prompt_enhancer_image_caption_model_name_or_path
        +prompt_enhancer_llm_model_name_or_path
        +AutoModelForCausalLM
        +AutoProcessor
        +AutoTokenizer
    }
    
    class InferenceConfig {
        +prompt: str
        +pipeline_config: str
    }
    
    class infer {
        +config: InferenceConfig
        +pipeline_config: dict
        +enhance_prompt: bool
        +prompt_word_count: int
    }
    
    create_ltx_video_pipeline --> LTXVideoPipeline : creates
    infer --> create_ltx_video_pipeline : calls
    InferenceConfig --> infer : passed to
    
    class YAMLConfig {
        +prompt_enhancement_words_threshold: int
        +prompt_enhancer_image_caption_model_name_or_path: str
        +prompt_enhancer_llm_model_name_or_path: str
    }
    
    YAMLConfig --> infer : loaded by
```

*Diagram: Prompt Enhancement Component Relationships*

Sources: [ltx_video/inference.py:185-271](), [ltx_video/inference.py:455-468]()

## Configuration Options

The prompt enhancement system can be configured using the following command-line arguments:

| Configuration Parameter | Default | Description |
|------------------------|---------|-------------|
| `prompt_enhancement_words_threshold` | 120 | Enable prompt enhancement only if input prompt has fewer words than this threshold. Set to 0 to disable enhancement completely. |
| `prompt_enhancer_image_caption_model_name_or_path` | "MiaoshouAI/Florence-2-large-PromptGen-v2.0" | Path to the image caption model for generating descriptions from conditioning images |
| `prompt_enhancer_llm_model_name_or_path` | "unsloth/Llama-3.2-3B-Instruct" | Path to the LLM model for prompt enhancement |

Sources: [configs/ltxv-13b-0.9.7-distilled-fp8.yaml:11-13](), [configs/ltxv-13b-0.9.7-dev-fp8.yaml:11-13]()

### Model Requirements

- **Image Captioning Model**: Must be compatible with `AutoModelForCausalLM` and `AutoProcessor`
- **LLM Model**: Must be compatible with `AutoModelForCausalLM` and `AutoTokenizer`

Both models are loaded with `trust_remote_code=True` for the image captioning model and `torch_dtype="bfloat16"` for the LLM model.

Sources: [ltx_video/inference.py:229-242]()

## Implementation Details

### Prompt Enhancement Process

The prompt enhancement system follows this workflow:

1. **Threshold Check**: The system counts words in the user prompt and compares against `prompt_enhancement_words_threshold`
2. **Model Loading**: If enhancement is enabled, the system loads the Florence-2 image captioning model and Llama-3.2 LLM
3. **Enhancement Decision**: Based on the presence of conditioning images, the system determines the enhancement strategy
4. **Pipeline Integration**: The enhanced prompt is passed to the video generation pipeline

```mermaid
flowchart TD
    subgraph "infer function"
        PC["pipeline_config = load_pipeline_config()"]
        WC["prompt_word_count = len(prompt.split())"]
        TH["prompt_enhancement_words_threshold"]
        EP["enhance_prompt = word_count < threshold"]
    end
    
    subgraph "create_ltx_video_pipeline"
        ICM["prompt_enhancer_image_caption_model"]
        ICP["prompt_enhancer_image_caption_processor"]
        LLM["prompt_enhancer_llm_model"]
        LLT["prompt_enhancer_llm_tokenizer"]
    end
    
    subgraph "LTXVideoPipeline"
        SD["submodel_dict"]
        PL["pipeline(**submodel_dict)"]
    end
    
    PC --> WC
    WC --> EP
    EP --> ICM
    EP --> ICP
    EP --> LLM
    EP --> LLT
    
    ICM --> SD
    ICP --> SD
    LLM --> SD
    LLT --> SD
    
    SD --> PL
```

*Diagram: Prompt Enhancement Implementation Flow*

### Key Components

- **AutoModelForCausalLM**: Loads both the Florence-2 image captioning model and Llama-3.2 LLM
- **AutoProcessor**: Handles image preprocessing for the Florence-2 model
- **AutoTokenizer**: Manages tokenization for the Llama-3.2 model
- **Pipeline Configuration**: YAML files define model paths and thresholds

Sources: [ltx_video/inference.py:455-468](), [ltx_video/inference.py:229-247]()

## Example Prompts

| Original Prompt | Enhanced Prompt (approximate example) |
|-----------------|--------------------------------------|
| "A dog playing fetch" | "A spirited border collie bounds across a sunlit meadow, chasing after a bright red frisbee. The dog's sleek black and white coat glistens in the golden afternoon light as it leaps gracefully into the air, front paws extended to catch the toy. The camera follows in slow motion as the dog's determined eyes lock onto the target, capturing every muscle movement. In the background, tall grass sways gently in the breeze, while a distant tree line frames the scene. A low-angle shot emphasizes the dog's athletic build against a clear blue sky." |
| "City street at night" | "A rain-soaked metropolitan street gleams under the glow of neon signs and street lamps at midnight. Reflections ripple across the wet asphalt as occasional cars drive by, their headlights creating streaks of light. Pedestrians hurry along the sidewalk under umbrellas, their silhouettes dramatic against the illuminated storefronts. Steam rises from manholes, creating an ethereal mist that diffuses the colorful lights. The camera pans slowly from a high angle, revealing the urban canyon of skyscrapers with countless windows lit up against the dark night sky. The scene has a cinematic noir quality with deep shadows and high contrast lighting." |

Sources: [README.md:250-252]()

## Best Practices

1. **Keep original prompts concise** - The enhancement system works best when starting with shorter, more general prompts
2. **Include key subjects clearly** - Make sure your original prompt contains the main subject or action you want to see
3. **For image conditioning** - When using an image, keep your text prompt aligned with the image content
4. **For complex scenes** - If you have very specific requirements beyond the 50-word threshold, consider writing your own detailed prompt
5. **Customizing models** - If you need specialized enhancements, you can use different models by specifying alternative paths

---

# Page: Conditioning Types

# Conditioning Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ltx_video/pipelines/pipeline_ltx_video.py](ltx_video/pipelines/pipeline_ltx_video.py)

</details>



This document covers the various conditioning methods supported by the LTX-Video system, including image-to-video generation, video extension, and multi-condition generation. These conditioning types allow users to guide video generation using reference images or video segments at specific temporal positions.

For information about pipeline architecture and data flow, see [Pipeline Overview](#2.1). For details about the underlying VAE encoding processes, see [VAE Encoding and Patchification](#4.3).

## ConditioningItem Structure

The conditioning system is built around the `ConditioningItem` class, which encapsulates all information needed to condition the video generation process at specific temporal locations.

```mermaid
graph TB
    subgraph "ConditioningItem"
        MediaItem["media_item<br/>torch.Tensor<br/>(b, 3, f, h, w)"]
        FrameNumber["media_frame_number<br/>int<br/>Target frame position"]
        Strength["conditioning_strength<br/>float<br/>Influence level (0.0-1.0)"]
        MediaX["media_x<br/>Optional[int]<br/>Spatial X position"]
        MediaY["media_y<br/>Optional[int]<br/>Spatial Y position"]
    end
    
    subgraph "Pipeline Processing"
        PrepareConditioning["prepare_conditioning()"]
        VAEEncode["vae_encode()"]
        Patchify["patchifier.patchify()"]
        LatentCoords["latent_to_pixel_coords()"]
    end
    
    MediaItem --> PrepareConditioning
    FrameNumber --> PrepareConditioning
    Strength --> PrepareConditioning
    MediaX --> PrepareConditioning
    MediaY --> PrepareConditioning
    
    PrepareConditioning --> VAEEncode
    VAEEncode --> Patchify
    Patchify --> LatentCoords
```

**Sources:** [ltx_video/pipelines/pipeline_ltx_video.py:194-210](), [ltx_video/pipelines/pipeline_ltx_video.py:1379-1583]()

## Image-to-Video Conditioning

Image-to-video conditioning uses a single image or short image sequence as the starting point for video generation. This is achieved by setting `media_frame_number` to 0, which places the conditioning media at the beginning of the generated video.

### Basic Image-to-Video Flow

```mermaid
flowchart TD
    InputImage["Input Image<br/>torch.Tensor (b, 3, 1, h, w)"]
    CondItem["ConditioningItem<br/>media_frame_number=0<br/>conditioning_strength=1.0"]
    
    subgraph "Pipeline Processing"
        VAEEncode["vae_encode()<br/>Encode to latent space"]
        InitLatents["init_latents<br/>Pure noise tensor"]
        SpatialPos["_get_latent_spatial_position()<br/>Handle spatial positioning"]
        Lerp["torch.lerp()<br/>Blend with noise"]
        CondMask["conditioning_mask<br/>Mark conditioned regions"]
    end
    
    subgraph "Denoising Loop"
        Transformer["transformer()<br/>Denoising iterations"]
        CondApply["Apply conditioning mask<br/>Preserve conditioned tokens"]
        Output["Generated Video"]
    end
    
    InputImage --> CondItem
    CondItem --> VAEEncode
    VAEEncode --> SpatialPos
    SpatialPos --> Lerp
    InitLatents --> Lerp
    Lerp --> CondMask
    CondMask --> Transformer
    Transformer --> CondApply
    CondApply --> Output
```

**Sources:** [ltx_video/pipelines/pipeline_ltx_video.py:1462-1483](), [ltx_video/pipelines/pipeline_ltx_video.py:1601-1646]()

## Video Extension Conditioning

Video extension allows continuation of existing video content by providing a video segment that overlaps with or extends the target generation timeframe. The system handles both forward and backward extension through careful frame positioning.

### Video Extension Types

| Extension Type | `media_frame_number` | Description |
|----------------|---------------------|-------------|
| Forward Extension | > 0 | Extends video forward in time |
| Backward Extension | 0 | Extends video backward from given segment |
| Middle Insertion | > 0 | Inserts video content at specific temporal position |

### Video Extension Processing

```mermaid
flowchart TD
    subgraph "Input Processing"
        VideoSegment["Video Segment<br/>(b, 3, f, h, w)<br/>f % 8 == 1"]
        FrameNumber["media_frame_number<br/>Target position"]
        Validation["Validate:<br/>frame_number + f <= num_frames<br/>f % 8 == 1"]
    end
    
    subgraph "Conditioning Logic"
        CheckFirst{"media_frame_number == 0?"}
        FirstFrame["First Frame Path<br/>Update init_latents directly"]
        NonFirst["Non-First Frame Path<br/>_handle_non_first_conditioning_sequence()"]
    end
    
    subgraph "Non-First Sequence Handling"
        PrefixHandling["Handle prefix latents<br/>num_prefix_latent_frames=2"]
        SuffixInsertion["Insert suffix into init_latents<br/>f_l_start:f_l_end"]
        ExtraTokens["Create extra conditioning tokens<br/>For prefix frames"]
    end
    
    VideoSegment --> Validation
    FrameNumber --> CheckFirst
    CheckFirst -->|Yes| FirstFrame
    CheckFirst -->|No| NonFirst
    NonFirst --> PrefixHandling
    PrefixHandling --> SuffixInsertion
    SuffixInsertion --> ExtraTokens
```

**Sources:** [ltx_video/pipelines/pipeline_ltx_video.py:1484-1537](), [ltx_video/pipelines/pipeline_ltx_video.py:1648-1722]()

## Multi-Condition Conditioning

Multi-condition generation allows multiple conditioning items to be applied simultaneously, enabling complex video generation scenarios with multiple reference points.

### Multi-Condition Architecture

```mermaid
graph TB
    subgraph "Multiple Conditioning Items"
        Cond1["ConditioningItem 1<br/>frame_number=0<br/>strength=1.0"]
        Cond2["ConditioningItem 2<br/>frame_number=64<br/>strength=0.8"]
        Cond3["ConditioningItem 3<br/>frame_number=128<br/>strength=0.6"]
    end
    
    subgraph "Processing Pipeline"
        Loop["for conditioning_item in conditioning_items"]
        Resize["_resize_conditioning_item()"]
        Encode["vae_encode()"]
        Position["Handle spatial/temporal position"]
        Blend["torch.lerp() with strength"]
    end
    
    subgraph "Latent Space Integration"
        InitLatents["init_latents<br/>Base noise tensor"]
        ExtraLatents["extra_conditioning_latents<br/>Additional tokens"]
        CombinedLatents["Combined latent tensor"]
        CombinedMask["conditioning_mask<br/>Per-token influence"]
    end
    
    Cond1 --> Loop
    Cond2 --> Loop
    Cond3 --> Loop
    Loop --> Resize
    Resize --> Encode
    Encode --> Position
    Position --> Blend
    Blend --> InitLatents
    Blend --> ExtraLatents
    InitLatents --> CombinedLatents
    ExtraLatents --> CombinedLatents
    CombinedLatents --> CombinedMask
```

**Sources:** [ltx_video/pipelines/pipeline_ltx_video.py:1421-1583](), [README.md:201-208]()

## Conditioning Implementation Details

### Latent Space Conditioning

The conditioning system operates in the VAE latent space, where media items are encoded and integrated with noise tensors. The process involves several key steps:

```mermaid
flowchart TD
    subgraph "VAE Encoding"
        MediaInput["Media Item<br/>(b, 3, f, h, w)"]
        VAEEncode["vae_encode()<br/>→ latent space"]
        LatentItem["Latent Item<br/>(b, c, f_l, h_l, w_l)"]
    end
    
    subgraph "Spatial Positioning"
        SpatialLogic["_get_latent_spatial_position()"]
        BorderStrip["strip_latent_border=True<br/>Remove edge artifacts"]
        Coordinates["Calculate l_x, l_y<br/>Latent coordinates"]
    end
    
    subgraph "Noise Integration"
        NoiseGen["randn_tensor()<br/>Generate noise"]
        Interpolate["torch.lerp()<br/>noise → latent<br/>strength factor"]
        MaskUpdate["Update conditioning_mask<br/>Per-token strength"]
    end
    
    MediaInput --> VAEEncode
    VAEEncode --> LatentItem
    LatentItem --> SpatialLogic
    SpatialLogic --> BorderStrip
    BorderStrip --> Coordinates
    Coordinates --> NoiseGen
    NoiseGen --> Interpolate
    Interpolate --> MaskUpdate
```

**Sources:** [ltx_video/pipelines/pipeline_ltx_video.py:1454-1459](), [ltx_video/pipelines/pipeline_ltx_video.py:1601-1646]()

### Conditioning Mask System

The conditioning mask system tracks which latent tokens are conditioned and their influence strength during denoising:

| Mask Value | Meaning | Denoising Behavior |
|------------|---------|-------------------|
| 0.0 | No conditioning | Full denoising from noise |
| 0.0 - 1.0 | Partial conditioning | Weighted denoising |
| 1.0 | Full conditioning | No denoising (preserved) |

```mermaid
graph TD
    subgraph "Mask Creation"
        InitMask["torch.zeros()<br/>Initialize mask"]
        UpdateMask["conditioning_mask[region] = strength<br/>Set region strength"]
        PatchifyMask["patchifier.patchify()<br/>Convert to tokens"]
    end
    
    subgraph "Denoising Application"
        CurrentTime["current_timestep: t"]
        CondTime["conditioning_timestep: 1.0 - mask"]
        Compare["t < (1.0 - mask)?"]
        Denoise["Apply denoising"]
        Preserve["Preserve tokens"]
    end
    
    InitMask --> UpdateMask
    UpdateMask --> PatchifyMask
    PatchifyMask --> CurrentTime
    CurrentTime --> CondTime
    CondTime --> Compare
    Compare -->|Yes| Denoise
    Compare -->|No| Preserve
```

**Sources:** [ltx_video/pipelines/pipeline_ltx_video.py:1373-1377](), [ltx_video/pipelines/pipeline_ltx_video.py:1188-1193]()

## Spatial Positioning

Spatial positioning allows conditioning items to be placed at specific locations within the frame, enabling partial frame conditioning and composition effects.

### Spatial Coordinate System

```mermaid
graph TB
    subgraph "Pixel Space"
        PixelCoords["media_x, media_y<br/>Pixel coordinates"]
        FrameSize["height, width<br/>Target frame size"]
        Validation["Validate bounds<br/>x_end <= width<br/>y_end <= height"]
    end
    
    subgraph "Latent Space Conversion"
        ScaleFactor["vae_scale_factor<br/>Typically 8"]
        LatentCoords["l_x = x_start // scale<br/>l_y = y_start // scale"]
        BorderStrip["Strip border latents<br/>Avoid edge artifacts"]
    end
    
    subgraph "Latent Integration"
        TargetRegion["init_latents[:, :, :, l_y:l_y+h_l, l_x:l_x+w_l]"]
        BlendRegion["torch.lerp() with strength<br/>Spatial blending"]
        MaskRegion["conditioning_mask region update"]
    end
    
    PixelCoords --> Validation
    FrameSize --> Validation
    Validation --> ScaleFactor
    ScaleFactor --> LatentCoords
    LatentCoords --> BorderStrip
    BorderStrip --> TargetRegion
    TargetRegion --> BlendRegion
    BlendRegion --> MaskRegion
```

**Sources:** [ltx_video/pipelines/pipeline_ltx_video.py:1601-1646](), [ltx_video/pipelines/pipeline_ltx_video.py:1474-1483]()

## Conditioning Strength and Noise Dynamics

The conditioning strength parameter controls the balance between noise and conditioning content, with additional noise injection for motion continuity.

### Strength-Based Blending

```mermaid
flowchart TD
    subgraph "Strength Processing"
        InputStrength["conditioning_strength<br/>User-defined (0.0-1.0)"]
        NoiseGen["randn_tensor()<br/>Generate noise"]
        Interpolate["torch.lerp(noise, latent, strength)<br/>Blend with noise"]
    end
    
    subgraph "Motion Continuity"
        ImageNoise["image_cond_noise_scale<br/>Additional noise for motion"]
        TimestepNoise["noise_scale * noise * (t²)<br/>Timestep-dependent noise"]
        MotionUpdate["add_noise_to_image_conditioning_latents()"]
    end
    
    subgraph "Denoising Control"
        CondTimestep["conditioning_timestep = 1.0 - strength"]
        CurrentTime["current_timestep: t"]
        DenoiseLogic["Denoise if t < conditioning_timestep"]
    end
    
    InputStrength --> NoiseGen
    NoiseGen --> Interpolate
    InputStrength --> CondTimestep
    Interpolate --> ImageNoise
    ImageNoise --> TimestepNoise
    TimestepNoise --> MotionUpdate
    CondTimestep --> CurrentTime
    CurrentTime --> DenoiseLogic
```

**Sources:** [ltx_video/pipelines/pipeline_ltx_video.py:1510-1512](), [ltx_video/pipelines/pipeline_ltx_video.py:597-620](), [ltx_video/pipelines/pipeline_ltx_video.py:1148-1156]()

---

# Page: Integration Options

# Integration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a comprehensive guide to integrating LTX-Video into various workflows and systems. It covers different methods for incorporating the model into existing applications, frameworks, and platforms. For information about command line usage options, see [Command Line Options](#3.2), and for details about the input conditioning types, see [Conditioning Types](#3.4).

## Overview of Available Integration Methods

LTX-Video provides several integration methods to accommodate different use cases and technical requirements. Below is a diagram showing the available integration options:

Integration Architecture Overview

```mermaid
flowchart TD
    User["User/Developer"] 

    subgraph "Integration Options"
        CLI["inference.py\n(Command Line)"]
        ComfyUI["ComfyUI-LTXVideo\n(Node-based UI)"]
        Diffusers["Diffusers Library\n(Python API)"]
        HostedAPIs["Hosted Services\n(LTX-Studio, Fal.ai, Replicate)"]
        CustomPython["LTXVideoPipeline\n(Direct Python)"]
    end

    subgraph "Current Model Variants"
        DevModel["ltxv-13b-0.9.7-dev\n(Highest quality)"]
        DistilledModel["ltxv-13b-0.9.7-distilled\n(Faster inference)"]
        MixModel["ltxv-13b-0.9.7-mix\n(Multi-scale)"]
        FP8Model["ltxv-13b-0.9.7-dev-fp8\n(Quantized)"]
        LoRAModel["ltxv-13b-0.9.7-distilled-lora128\n(LoRA version)"]
        SmallModel["ltxv-2b-0.9.6\n(Lower VRAM)"]
    end

    subgraph "Control Models"
        DepthControl["LTX-Video-ICLoRA-depth-13b-0.9.7"]
        PoseControl["LTX-Video-ICLoRA-pose-13b-0.9.7"]
        CannyControl["LTX-Video-ICLoRA-canny-13b-0.9.7"]
    end

    User --> CLI
    User --> ComfyUI
    User --> Diffusers
    User --> HostedAPIs
    User --> CustomPython
    
    CLI --> DevModel
    CLI --> DistilledModel
    CLI --> FP8Model
    
    ComfyUI --> DevModel
    ComfyUI --> DistilledModel
    ComfyUI --> MixModel
    ComfyUI --> DepthControl
    ComfyUI --> PoseControl
    ComfyUI --> CannyControl
    
    Diffusers --> DevModel
    Diffusers --> DistilledModel
    
    CustomPython --> DevModel
    CustomPython --> DistilledModel
    CustomPython --> SmallModel
    CustomPython --> LoRAModel
```

Sources: [README.md:138-147, 62-66, 318-324]

## Command Line Integration

The simplest way to integrate LTX-Video is through the provided command-line interface via `inference.py`. This method is suitable for one-off video generations or for integration in shell scripts.

### Basic Usage

The `inference.py` script provides a command-line interface for all generation modes:

#### Image-to-Video Generation
```bash
python inference.py --prompt "PROMPT" --conditioning_media_paths IMAGE_PATH --conditioning_start_frames 0 --height HEIGHT --width WIDTH --num_frames NUM_FRAMES --seed SEED --pipeline_config configs/ltxv-13b-0.9.7-distilled.yaml
```

#### Video Extension
```bash
python inference.py --prompt "PROMPT" --conditioning_media_paths VIDEO_PATH --conditioning_start_frames START_FRAME --height HEIGHT --width WIDTH --num_frames NUM_FRAMES --seed SEED --pipeline_config configs/ltxv-13b-0.9.7-distilled.yaml
```

#### Multi-Condition Generation
```bash
python inference.py --prompt "PROMPT" --conditioning_media_paths IMAGE_OR_VIDEO_PATH_1 IMAGE_OR_VIDEO_PATH_2 --conditioning_start_frames TARGET_FRAME_1 TARGET_FRAME_2 --height HEIGHT --width WIDTH --num_frames NUM_FRAMES --seed SEED --pipeline_config configs/ltxv-13b-0.9.7-distilled.yaml
```

#### Python Library Usage
```python
from ltx_video.inference import infer, InferenceConfig

infer(
    InferenceConfig(
        pipeline_config="configs/ltxv-13b-0.9.7-distilled.yaml",
        prompt=PROMPT,
        height=HEIGHT,
        width=WIDTH,
        num_frames=NUM_FRAMES,
        output_path="output.mp4",
    )
)
```

Sources: [README.md:186-225]

## ComfyUI Integration

For users who prefer a visual node-based interface, LTX-Video can be integrated with ComfyUI, a popular node-based UI for diffusion models.

```mermaid
flowchart TD
    User["User"] --> ComfyUI["ComfyUI Interface"]
    
    subgraph "ComfyUI-LTXVideo Integration"
        ComfyUI --> CoreNodes["Core LTX-Video Nodes"]
        CoreNodes --> LTXPipeline["LTXVideoPipeline"]
        
        ComfyUI --> LTXTricks["ComfyUI-LTXTricks\n(Community Extension)"]
        LTXTricks --> AdvancedNodes["Advanced Processing Nodes"]
        AdvancedNodes --> RFInversion["RF-Inversion Node"]
        AdvancedNodes --> RFEdit["RF-Edit Node"]
        AdvancedNodes --> FlowEdit["FlowEdit Node"]
        AdvancedNodes --> IV2V["I+V2V Node"]
        AdvancedNodes --> STGuidance["STGuidance Node"]
        AdvancedNodes --> FrameControl["Frame Control Nodes"]
    end
    
    LTXPipeline --> Generation["Video Generation"]
    AdvancedNodes --> Generation
```

### Official ComfyUI-LTXVideo Integration

ComfyUI-LTXVideo Workflow Architecture

```mermaid
flowchart TD
    subgraph "ComfyUI Integration"
        ComfyUI["ComfyUI Interface"]
        
        subgraph "Official Nodes"
            LTXLoader["LTX Model Loader"]
            LTXSampler["LTX Sampler"]
            LTXPipeline["LTXVideoPipeline"]
            LTXMultiScale["LTXMultiScalePipeline"]
        end
        
        subgraph "Control Models"
            DepthLoRA["ICLoRA Depth Control"]
            PoseLoRA["ICLoRA Pose Control"]  
            CannyLoRA["ICLoRA Canny Control"]
        end
        
        subgraph "Workflows"
            BaseWorkflow["ltxv-13b-i2v-base.json"]
            MixedWorkflow["ltxv-13b-i2v-mixed-multiscale.json"]
            DistilledWorkflow["ltxv-13b-dist-i2v-base.json"]
            FP8Workflow["ltxv-13b-i2v-base-fp8.json"]
            ControlWorkflow["ic-lora.json"]
        end
    end
    
    ComfyUI --> LTXLoader
    ComfyUI --> LTXSampler
    LTXLoader --> LTXPipeline
    LTXLoader --> LTXMultiScale
    
    LTXSampler --> DepthLoRA
    LTXSampler --> PoseLoRA
    LTXSampler --> CannyLoRA
    
    BaseWorkflow --> LTXPipeline
    MixedWorkflow --> LTXMultiScale
    DistilledWorkflow --> LTXPipeline
    FP8Workflow --> LTXPipeline
    ControlWorkflow --> DepthLoRA
    ControlWorkflow --> PoseLoRA
    ControlWorkflow --> CannyLoRA
```

### Installation

Install the official ComfyUI-LTXVideo extension:

```bash
cd ComfyUI/custom_nodes
git clone https://github.com/Lightricks/ComfyUI-LTXVideo/
cd ComfyUI-LTXVideo
pip install -e .
```

### Available Workflows

| Workflow | Model | Use Case |
|----------|-------|----------|
| `ltxv-13b-i2v-base.json` | ltxv-13b-0.9.7-dev | Highest quality image-to-video |
| `ltxv-13b-i2v-mixed-multiscale.json` | ltxv-13b-0.9.7-mix | Balanced speed-quality multi-scale |
| `ltxv-13b-dist-i2v-base.json` | ltxv-13b-0.9.7-distilled | Fast inference |
| `ltxv-13b-i2v-base-fp8.json` | ltxv-13b-0.9.7-dev-fp8 | Quantized model |
| `ic-lora.json` | Control LoRAs | Depth/Pose/Canny control |

### Community Extension: ComfyUI-LTXTricks

The ComfyUI-LTXTricks extension provides advanced features:

- **RF-Inversion**: Advanced editing via RF-Inversion technique
- **RF-Edit**: Targeted video modifications using RF-Solver-Edit
- **FlowEdit**: Motion-aware editing with FlowEdit
- **I+V2V**: Combined image and video to video generation
- **STGuidance**: Enhanced temporal coherence via STGuidance
- **Frame Control**: Precise interpolation and keyframing

Sources: [README.md:227-228, 139-147, 265-276, 318-324]

## Diffusers Library Integration

For programmatic integration within Python applications, LTX-Video supports the Hugging Face Diffusers library, which provides a clean API for using the model.

```mermaid
classDiagram
    class LTXVideoPipeline {
        +__init__(model_id_or_path, device)
        +__call__(prompt, height, width, num_frames)
        +enable_model_cpu_offload()
        +to(device)
    }
    
    class DiffusersUsage {
        +import_and_setup()
        +run_generation()
        +customize_options()
    }
    
    DiffusersUsage --> LTXVideoPipeline: uses
```

### Diffusers Integration

Diffusers Pipeline Integration

```mermaid
flowchart TD
    subgraph "Diffusers Integration"
        DiffusersAPI["Diffusers API"]
        
        subgraph "Pipeline Classes"
            LTXVideoPipeline["LTXVideoPipeline"]
            LTXMultiScalePipeline["LTXMultiScalePipeline"]
        end
        
        subgraph "Model Loading"
            StandardLoad["from_pretrained(Lightricks/LTX-Video)"]
            Q8Load["from_pretrained(sayakpaul/q8-ltx-video)"]
            LocalLoad["from_pretrained(local_path)"]
        end
        
        subgraph "Generation Methods"
            TextToVideo["__call__(prompt, ...)"]
            ImageToVideo["__call__(prompt, image, ...)"]
            VideoExtension["__call__(prompt, video, ...)"]
        end
    end
    
    DiffusersAPI --> LTXVideoPipeline
    DiffusersAPI --> LTXMultiScalePipeline
    
    LTXVideoPipeline --> StandardLoad
    LTXVideoPipeline --> Q8Load
    LTXVideoPipeline --> LocalLoad
    
    LTXVideoPipeline --> TextToVideo
    LTXVideoPipeline --> ImageToVideo
    LTXVideoPipeline --> VideoExtension
```

### Basic Usage

```python
from diffusers import LTXVideoPipeline
import torch

# Load the standard model
pipeline = LTXVideoPipeline.from_pretrained(
    "Lightricks/LTX-Video", 
    torch_dtype=torch.float16
).to("cuda")

# Generate a video
video_frames = pipeline(
    prompt="A woman walks through a forest",
    height=704,
    width=1216,
    num_frames=25
).frames[0]
```

### 8-bit Model Integration

For improved performance on NVIDIA ADA GPUs:

```python
from diffusers import LTXVideoPipeline
import torch

# Load the 8-bit quantized model
pipeline = LTXVideoPipeline.from_pretrained(
    "sayakpaul/q8-ltx-video", 
    torch_dtype=torch.float16
).to("cuda")

# Generate with same API
video_frames = pipeline(
    prompt="Your prompt here",
    height=704,
    width=1216,
    num_frames=25
).frames[0]
```

Sources: [README.md:230-231, 279-289]

## Custom Python Integration

For the most flexibility, you can directly integrate the LTXVideoPipeline in your Python code. This allows for deeper customization and fine-grained control over the generation process.

```mermaid
flowchart TD
    subgraph "Direct Pipeline Integration"
        App["Your Application"]
        CustomCode["Custom Integration Code"]
        
        App --> CustomCode
        CustomCode --> Pipeline["LTXVideoPipeline"]
        
        Pipeline --> TextEnc["Text Encoder"]
        Pipeline --> Transformer["Transformer3D Model"]
        Pipeline --> VAE["Video Autoencoder"]
        Pipeline --> Scheduler["Rectified Flow Scheduler"]
        
        TextEnc & Transformer & VAE & Scheduler --> Generation["Video Generation"]
    end
```

### Direct Pipeline Integration

LTXVideoPipeline Component Architecture

```mermaid
flowchart TD
    subgraph "LTXVideoPipeline Components"
        Pipeline["LTXVideoPipeline"]
        
        subgraph "Core Components"
            TextEncoder["text_encoder\n(T5EncoderModel)"]
            Transformer["transformer\n(Transformer3DModel)"]
            VAE["vae\n(CausalVideoAutoencoder)"]
            Scheduler["scheduler\n(RectifiedFlowScheduler)"]
        end
        
        subgraph "Processing Components"
            Patchifier["patchifier\n(SymmetricPatchifier)"]
            Upsampler["upsampler\n(LatentUpsampler)"]
            PromptEnhancer["prompt_enhancer"]
        end
        
        subgraph "Configuration"
            InferenceConfig["InferenceConfig"]
            PipelineConfig["pipeline_config"]
        end
    end
    
    Pipeline --> TextEncoder
    Pipeline --> Transformer
    Pipeline --> VAE
    Pipeline --> Scheduler
    
    Pipeline --> Patchifier
    Pipeline --> Upsampler
    Pipeline --> PromptEnhancer
    
    InferenceConfig --> Pipeline
    PipelineConfig --> Pipeline
```

### Custom Integration Example

```python
from ltx_video.inference import infer, InferenceConfig
from ltx_video.pipeline import LTXVideoPipeline, LTXMultiScalePipeline

# Method 1: Using the inference function
def generate_with_inference_config():
    return infer(
        InferenceConfig(
            pipeline_config="configs/ltxv-13b-0.9.7-distilled.yaml",
            prompt="A woman walks through a forest",
            height=704,
            width=1216,
            num_frames=25,
            output_path="output.mp4",
        )
    )

# Method 2: Direct pipeline usage
def generate_with_pipeline():
    pipeline = LTXVideoPipeline.from_pretrained(
        "Lightricks/LTX-Video",
        torch_dtype=torch.float16
    ).to("cuda")
    
    # Enable prompt enhancement
    result = pipeline(
        prompt="A woman walks through a forest",
        height=704,
        width=1216,
        num_frames=25,
        enhance_prompt=True
    )
    
    return result

# Method 3: Multi-scale pipeline
def generate_with_multiscale():
    pipeline = LTXMultiScalePipeline.from_pretrained(
        "Lightricks/LTX-Video",
        torch_dtype=torch.float16
    ).to("cuda")
    
    return pipeline(
        prompt="A woman walks through a forest",
        height=704,
        width=1216,
        num_frames=25
    )
```

Sources: [README.md:212-225]

## Hosted API Services

Several online platforms provide API access to LTX-Video, which can be a convenient option for integration without managing infrastructure:

| Service | Model Variants | Features |
|---------|----------------|----------|
| [LTX-Studio (13B-mix)](https://app.ltx.studio/motion-workspace?videoModel=ltxv-13b) | ltxv-13b-0.9.7-mix | Multi-scale rendering, balanced speed-quality |
| [LTX-Studio (13B distilled)](https://app.ltx.studio/motion-workspace?videoModel=ltxv) | ltxv-13b-0.9.7-distilled | Fast inference, rapid iterations |
| [Fal.ai (13B full)](https://fal.ai/models/fal-ai/ltx-video-13b-dev/image-to-video) | ltxv-13b-0.9.7-dev | Highest quality, image-to-video |
| [Fal.ai (13B distilled)](https://fal.ai/models/fal-ai/ltx-video-13b-distilled/image-to-video) | ltxv-13b-0.9.7-distilled | Fast inference, image-to-video |
| [Replicate](https://replicate.com/lightricks/ltx-video) | Various | Text-to-video, image-to-video, programmable SDKs |

### Example Integration with Replicate

```python
import replicate

# Generate a video using Replicate's API
output = replicate.run(
    "lightricks/ltx-video:latest",
    input={
        "prompt": "A woman walks through a forest",
        "width": 1216,
        "height": 704,
        "num_frames": 25
    }
)

# 'output' contains the URL to the generated video
```

Sources: [README.md:152-158]

## Performance Optimization Options

Several performance optimization options are available for LTX-Video, allowing you to balance quality and speed based on your requirements.

```mermaid
flowchart TD
    subgraph "Performance Optimization"
        DistilledModel["Distilled Model\n(15x faster inference)"]
        Q8Model["8-bit Model\n(LTX-VideoQ8)\n(Up to 3x speedup)"]
        TeaCache["TeaCache\n(Up to 2x speedup)"]
        STG["Spatio-Temporal Guidance\n(Quality improvement)"]
        
        DistilledModel --> FasterInference["Faster Inference"]
        Q8Model --> FasterInference
        TeaCache --> FasterInference
        
        STG --> BetterQuality["Better Quality"]
    end
```

### Distilled Models

**13B Distilled Model** (`ltxv-13b-0.9.7-distilled`):
- Amazing for iterative work - generates HD videos in 10 seconds
- Low-res preview after just 3 seconds on H100
- No classifier-free guidance or spatio-temporal guidance required
- Supports 8 diffusion steps (recommended) or fewer
- LoRA version available (`ltxv-13b-0.9.7-distilled-lora128`) requiring only 1GB VRAM

**2B Distilled Model** (`ltxv-2b-0.9.6-distilled`):
- 15x faster inference than non-distilled model
- Does not require classifier-free guidance or spatio-temporal guidance
- Supports 8 diffusion steps (recommended) or fewer
- Real-time performance on H100 GPUs

### Quantized Models (FP8)

**FP8 Quantized Models**:
- `ltxv-13b-0.9.7-dev-fp8`: Quantized version of standard model
- `ltxv-13b-0.9.7-distilled-fp8`: Quantized distilled model for real-time generation
- Requires less VRAM while maintaining quality
- Optimized for H100 GPUs

### 8-bit Model (LTX-VideoQ8)

Community-developed 8-bit optimization:
- Up to 3x speed improvement with no accuracy loss
- Generate 720x480x121 videos in under a minute on RTX 4060 (8GB VRAM)
- Fine-tune 2B transformer models with precalculated latents
- Diffusers integration available

### TeaCache

Training-free caching acceleration:
- Leverages timestep differences across model outputs
- Up to 2x speedup without significant quality degradation
- Configurable speed/quality trade-offs
- Works with existing models without retraining

Sources: [README.md:69-77, 79-84, 91-99, 279-300]

## Training and Fine-tuning Integration

LTX-Video Training Framework

```mermaid
flowchart TD
    subgraph "LTX-Video Training"
        TrainerRepo["LTX-Video-Trainer\n(Official Repository)"]
        
        subgraph "Training Types"
            FullFinetune["Full Fine-tuning"]
            LoRAFinetune["LoRA Fine-tuning"]
        end
        
        subgraph "Model Variants"
            Train2B["2B Model Training"]
            Train13B["13B Model Training"]
        end
        
        subgraph "Specialized Training"
            ControlLoRA["Control LoRAs\n(Depth, Pose, Canny)"]
            EffectLoRA["Effect LoRAs\n(Custom Effects)"]
        end
        
        subgraph "Control Model Results"
            DepthModel["LTX-Video-ICLoRA-depth-13b-0.9.7"]
            PoseModel["LTX-Video-ICLoRA-pose-13b-0.9.7"]
            CannyModel["LTX-Video-ICLoRA-canny-13b-0.9.7"]
        end
    end
    
    TrainerRepo --> FullFinetune
    TrainerRepo --> LoRAFinetune
    
    FullFinetune --> Train2B
    FullFinetune --> Train13B
    
    LoRAFinetune --> Train2B
    LoRAFinetune --> Train13B
    
    LoRAFinetune --> ControlLoRA
    LoRAFinetune --> EffectLoRA
    
    ControlLoRA --> DepthModel
    ControlLoRA --> PoseModel
    ControlLoRA --> CannyModel
```

### Official Training Framework

The [LTX-Video-Trainer](https://github.com/Lightricks/LTX-Video-Trainer) repository provides:

**Full Fine-tuning**:
- Support for both 2B and 13B model variants
- Complete model parameter updates
- Suitable for domain-specific adaptations

**LoRA Fine-tuning**:
- Efficient training with Low-Rank Adaptation
- Reduced memory requirements
- Faster training iterations

**Control Model Training**:
- **Control LoRAs**: Train depth, pose, and canny control models
- **Effect LoRAs**: Create specialized effects and transformations
- Pre-built workflows for common control types

### Available Control Models

| Model | Purpose | HuggingFace Link |
|-------|---------|------------------|
| LTX-Video-ICLoRA-depth-13b-0.9.7 | Depth-based control | [Depth Control](https://huggingface.co/Lightricks/LTX-Video-ICLoRA-depth-13b-0.9.7) |
| LTX-Video-ICLoRA-pose-13b-0.9.7 | Pose-based control | [Pose Control](https://huggingface.co/Lightricks/LTX-Video-ICLoRA-pose-13b-0.9.7) |
| LTX-Video-ICLoRA-canny-13b-0.9.7 | Canny edge control | [Canny Control](https://huggingface.co/Lightricks/LTX-Video-ICLoRA-canny-13b-0.9.7) |

Sources: [README.md:307-316, 62-66, 318-324]

## Integration Compatibility Matrix

The following table summarizes the compatibility of different integration methods with model variants and features:

| Integration Method | Standard Model | Distilled Model | 8-bit Model | Keyframes | Video Extension | Prompt Enhancement |
|-------------------|----------------|-----------------|-------------|-----------|-----------------|-------------------|
| Command Line      | ✅             | ✅              | ⚠️ (manual) | ✅         | ✅               | ✅                |
| ComfyUI           | ✅             | ✅              | ⚠️ (via LTXTricks) | ✅    | ✅             | ⚠️ (manual)      |
| Diffusers         | ✅             | ✅              | ✅           | ✅         | ✅               | ⚠️ (manual)      |
| Hosted APIs       | ✅             | ⚠️ (varies)     | ❌           | ⚠️ (varies) | ⚠️ (varies)    | ⚠️ (varies)      |
| Custom Python     | ✅             | ✅              | ✅ (with setup) | ✅       | ✅              | ✅ (with setup)   |

Legend: ✅ = Fully supported, ⚠️ = Partially supported/requires additional setup, ❌ = Not supported

Sources: [README.md:49-60, 64-67, 172-231]

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ltx_video/models/transformers/attention.py](ltx_video/models/transformers/attention.py)
- [ltx_video/utils/skip_layer_strategy.py](ltx_video/utils/skip_layer_strategy.py)

</details>



This page covers advanced configurations, optimizations, and techniques for the LTX-Video system. It's intended for users who are already familiar with the basic usage and want to achieve better quality, performance, or customization. For basic setup and usage, see [Overview](#1) and [Usage Guide](#3).

## Spatiotemporal Guidance

Spatiotemporal Guidance (STG) is a technique that significantly improves temporal consistency and motion quality in generated videos. It works by controlling information flow through specific layers of the model to maintain coherence across frames.

```mermaid
flowchart TD
    subgraph "STG_Implementation"
        InputLatents["Input Latents"] --> Transformer3DModel["Transformer3DModel"]
        
        subgraph "BasicTransformerBlock"
            BasicTB["BasicTransformerBlock"] --> Attention["Attention"]
            Attention --> AttnProcessor2_0["AttnProcessor2_0"]
        end
        
        subgraph "SkipLayerStrategy_Enum"
            SkipLayerStrategy["SkipLayerStrategy"] --> AttentionSkip["AttentionSkip"]
            SkipLayerStrategy --> AttentionValues["AttentionValues"] 
            SkipLayerStrategy --> Residual["Residual"]
            SkipLayerStrategy --> TransformerBlock["TransformerBlock"]
        end
        
        Transformer3DModel --> BasicTB
        AttnProcessor2_0 --> |"skip_layer_strategy"| SkipLayerStrategy
        AttnProcessor2_0 --> |"skip_layer_mask"| OutputLatents["Output Latents"]
    end
```

### STG Implementation in Code

The STG system is implemented through the `SkipLayerStrategy` enum and applied in the attention mechanisms:

| Strategy | Code Location | Behavior |
|----------|---------------|----------|
| `AttentionSkip` | [ltx_video/models/transformers/attention.py:1074-1077]() | Blends attention output with input hidden states |
| `AttentionValues` | [ltx_video/models/transformers/attention.py:1080-1084]() | Blends attention output with raw attention values |
| `Residual` | [ltx_video/models/transformers/attention.py:1105-1109]() | Applied at residual connection level |
| `TransformerBlock` | [ltx_video/models/transformers/attention.py:314-319]() | Applied at the full transformer block level |

### STG Configuration Options

STG has several parameters that can be tuned for optimal results:

| Parameter | Description | Recommended Values |
|-----------|-------------|-------------------|
| `stg_scale` | Controls the strength of STG. Higher values enforce stronger temporal consistency | 1.0 for standard, 0-2.0 range |
| `stg_rescale` | Rescaling factor that fine-tunes the STG effect | 0.7 (default), 0.5-1.0 range |
| `stg_mode` | Strategy for applying STG | `attention_values` (default) |
| `stg_skip_layers` | Comma-separated list of transformer layers where STG is applied | "19" (default) |

### Implementing STG in Your Workflow

You can enable and configure STG through the inference script:

```bash
python inference.py --stg_scale 1.0 --stg_rescale 0.7 --stg_mode attention_values --stg_skip_layers 19
```

To disable STG completely, set `--stg_scale 0.0`.

Note that the distilled model (`ltxv-2b-0.9.6-distilled-04-25.safetensors`) does not require STG as it has internalized these optimizations through training.

Sources: [ltx_video/utils/skip_layer_strategy.py:1-9](), [ltx_video/models/transformers/attention.py:1072-1086](), [ltx_video/models/transformers/attention.py:314-319]()

## Performance Optimization

LTX-Video offers several methods to optimize performance based on your hardware capabilities.

```mermaid
flowchart LR
    subgraph "Performance_Optimization"
        direction TB
        User["User"] --> OptimizationChoice["Optimization Choice"]
        
        OptimizationChoice --> DistilledModel["Distilled Model"]
        OptimizationChoice --> Q8Quantization["8-bit Quantization\n(LTX-VideoQ8)"]
        OptimizationChoice --> PrecisionControl["Precision Control"]
        OptimizationChoice --> TeaCache["TeaCache"]
        OptimizationChoice --> CPUOffloading["CPU Offloading"]
        
        DistilledModel --> |"15x speedup"| Performance["Performance"]
        Q8Quantization --> |"3x speedup on ADA GPUs"| Performance
        PrecisionControl --> |"Memory efficiency"| Performance 
        TeaCache --> |"Up to 2x speedup"| Performance
        CPUOffloading --> |"Larger models on\nlimited VRAM"| Performance
    end
```

### Attention Optimization

The attention mechanism provides several optimization features:

```mermaid
flowchart TD
    subgraph "Attention_Optimization"
        Attention["Attention"] --> AttnProcessor2_0["AttnProcessor2_0"]
        
        subgraph "Flash_Attention"
            AttnProcessor2_0 --> use_tpu_flash_attention["use_tpu_flash_attention"]
            use_tpu_flash_attention --> flash_attention["flash_attention()"]
        end
        
        subgraph "Standard_Attention"
            AttnProcessor2_0 --> scaled_dot_product_attention["F.scaled_dot_product_attention"]
        end
        
        subgraph "Memory_Optimization"
            AttnProcessor2_0 --> chunked_feed_forward["_chunked_feed_forward"]
            chunked_feed_forward --> chunk_size["_chunk_size"]
        end
    end
```

### Distilled Model

The distilled model (`ltxv-2b-0.9.6-distilled-04-25.safetensors`) offers:
- 15x faster inference than the non-distilled model
- No requirement for classifier-free guidance or STG
- Support for as few as 1-8 diffusion steps (8 recommended)
- Real-time performance at 1216×704 pixels, 30 FPS on H100 GPUs

To use:
```bash
python inference.py --ckpt_path "path/to/ltxv-2b-0.9.6-distilled-04-25.safetensors" --num_inference_steps 8
```

### Precision Control

Control model precision to optimize for your hardware:

| Option | Description | When to Use |
|--------|-------------|------------|
| `bfloat16` | Default precision, good balance of speed and quality | Most use cases |
| `mixed_precision` | Uses lower precision where possible | When memory is limited |

```bash
python inference.py --precision mixed_precision
```

### CPU Offloading

For systems with limited GPU memory, inactive model components can be offloaded to CPU:

```bash
python inference.py --offload_to_cpu
```

This is automatically enabled when GPU memory is less than 30GB but can be explicitly controlled.

### Flash Attention Optimization

The system supports TPU Flash Attention for optimized performance:

| Method | Implementation | Requirements |
|--------|----------------|--------------|
| `use_tpu_flash_attention` | [ltx_video/models/transformers/attention.py:1026-1055]() | Query/key shapes divisible by 128 |
| `set_use_tpu_flash_attention()` | [ltx_video/models/transformers/attention.py:184-191]() | Propagates flag through attention layers |

### Feed-Forward Chunking

Memory usage can be optimized through chunked feed-forward processing:

```python
# Implemented in BasicTransformerBlock
self.set_chunk_feed_forward(chunk_size, dim)
```

This uses `_chunked_feed_forward` to process large sequences in smaller chunks, reducing memory requirements.

### 8-bit Model (LTX-VideoQ8)

The community-contributed LTX-VideoQ8 provides:
- Up to 3x speedup with no accuracy loss on NVIDIA ADA GPUs
- Generation of 720x480x121 videos in under a minute on RTX 4060 (8GB VRAM)
- Available via Diffusers integration

### TeaCache

TeaCache is a training-free caching approach that:
- Accelerates inference by up to 2x
- Works by leveraging timestep differences across model outputs
- Offers adjustable trade-offs between speed and quality

Sources: [ltx_video/models/transformers/attention.py:184-191](), [ltx_video/models/transformers/attention.py:1026-1055](), [ltx_video/models/transformers/attention.py:193-196]()

## Stochastic Sampling

Stochastic sampling can improve visual quality, particularly when using the distilled model. This introduces controlled randomness during the denoising process to produce more natural-looking results.

To enable:
```bash
python inference.py --stochastic_sampling
```

This can help avoid deterministic artifacts and improve detail variety in generated videos.

Sources: [inference.py:359-362](), [README.md:59]()

## VAE Noise Control

The Video Autoencoder (VAE) component has advanced controls for fine-tuning the decoding process:

```mermaid
flowchart LR
    subgraph "VAE Noise Control System"
        L["Latent Representation"] --> TD["Timestep Decoder"]
        TD --> NS["Noise Scale Application"]
        NS --> D["Decoder"]
        D --> V["Video Output"]
        
        subgraph "Configuration Parameters"
            DT["decode_timestep"] --> TD
            DNS["decode_noise_scale"] --> NS
        end
    end
```

| Parameter | Description | Default | Range |
|-----------|-------------|---------|-------|
| `decode_timestep` | Controls the timestep condition for the VAE decoder | 0.05 | 0.0-1.0 |
| `decode_noise_scale` | Amount of noise to add during decoding | 0.025 | 0.0-0.1 |

Higher values of both parameters can increase visual variety but may reduce coherence or quality.

```bash
python inference.py --decode_timestep 0.05 --decode_noise_scale 0.025
```

Sources: [inference.py:273-284](), [README.md:86-87]()

## Advanced Conditioning

LTX-Video supports sophisticated conditioning methods that allow for fine-grained control over the generation process.

```mermaid
flowchart TD
    subgraph "Conditioning System"
        P["Pipeline"]
        
        subgraph "Conditioning Items"
            direction LR
            CI1["ConditioningItem 1"] --> |"Strength, Start Frame"| M["Merged\nConditioning"]
            CI2["ConditioningItem 2"] --> |"Strength, Start Frame"| M
            CI3["ConditioningItem N"] --> |"Strength, Start Frame"| M
        end
        
        subgraph "Input Sources"
            direction TB
            I["Images"] --> CI1 & CI2
            V["Video Segments"] --> CI3
        end
        
        M --> P
        P --> O["Generated Video"]
    end
```

### Multiple Conditioning Types

You can combine different conditioning types in a single generation:

1. **Image-to-Video**: Condition on a single image at a specific frame
2. **Video Extension**: Condition on a video segment 
3. **Keyframe Animation**: Condition on multiple images at different frames
4. **Mixed Conditioning**: Combine images and video segments

### Conditioning Parameters

For each conditioning item, you can control:

| Parameter | Description |
|-----------|-------------|
| `conditioning_media_paths` | Paths to images or videos |
| `conditioning_start_frames` | Frame index where each item should be applied |
| `conditioning_strengths` | Influence strength (0.0-1.0) for each item |
| `image_cond_noise_scale` | Amount of noise to add to conditioned images (0.15 default) |

### Example: Multiple Keyframe Animation

```bash
python inference.py --prompt "A dog running in a park" \
  --conditioning_media_paths dog1.jpg dog2.jpg dog3.jpg \
  --conditioning_start_frames 0 40 80 \
  --conditioning_strengths 1.0 0.9 0.8
```

Notes:
- Input video segments must contain a multiple of 8 frames plus 1 (e.g., 9, 17, 25)
- Videos will be automatically trimmed if needed

Sources: [inference.py:688-758](), [README.md:156-166]()

## Prompt Enhancement

LTX-Video can automatically enhance brief prompts using a combination of LLM and image captioning models:

```mermaid
flowchart LR
    subgraph "Prompt Enhancement System"
        UP["User Prompt"] --> WC["Word Count Check"]
        
        WC --> |"Below threshold"| PE["Prompt Enhancement"]
        WC --> |"Above threshold"| P["Pipeline"]
        
        subgraph "Enhancement Process"
            direction TB
            IC["Image Captioning\n(For image-to-video)"] --> LM["LLM Processing"]
            UP2["User Prompt"] --> LM
            LM --> EP["Enhanced Prompt"]
        end
        
        PE --> P
        EP --> P
        
        P --> V["Generated Video"]
    end
```

### Configuration Options

| Parameter | Description | Default |
|-----------|-------------|---------|
| `prompt_enhancement_words_threshold` | Word count below which enhancement is triggered | 50 |
| `prompt_enhancer_image_caption_model_name_or_path` | Model for image captioning | "MiaoshouAI/Florence-2-large-PromptGen-v2.0" |
| `prompt_enhancer_llm_model_name_or_path` | LLM used for prompt enhancement | "unsloth/Llama-3.2-3B-Instruct" |

### How It Works

1. If your prompt is shorter than the threshold, enhancement is triggered
2. For image-to-video, the first frame is captioned using the image caption model
3. The LLM combines your prompt with the caption (if available) to generate a detailed description
4. The enhanced prompt is used for generation

To disable prompt enhancement completely, set `--prompt_enhancement_words_threshold 0`.

Sources: [inference.py:340-357](), [README.md:69](), [inference.py:413-431]()

## Custom Schedulers and Samplers

LTX-Video allows customization of the diffusion process through different schedulers and sampling strategies.

```mermaid
flowchart TD
    subgraph "LTXVideoPipeline_Scheduling"
        LTXVideoPipeline["LTXVideoPipeline"] --> RectifiedFlowScheduler["RectifiedFlowScheduler"]
        
        subgraph "RectifiedFlowScheduler_Options"
            RectifiedFlowScheduler --> Sampler["Sampler"]
            Sampler --> |"Options"| Uniform["Uniform"]
            Sampler --> |"Options"| LinearQuadratic["LinearQuadratic"]
        end
        
        RectifiedFlowScheduler --> |"Controls"| num_inference_steps["num_inference_steps"]
        RectifiedFlowScheduler --> |"Controls"| timesteps["timesteps"]
        
        subgraph "Inference_Steps_Control"
            num_inference_steps --> |"Full Model"| FullModel[">= 20 steps"]
            num_inference_steps --> |"Distilled Model"| DistilledModel["1-8 steps"]
        end
    end
```

### Scheduler Implementation

The scheduling system uses resolution-dependent shifting for optimal results:

```mermaid
flowchart LR
    subgraph "Scheduler_Architecture"
        RectifiedFlowScheduler["RectifiedFlowScheduler"] --> ResolutionShifting["Resolution-Dependent Shifting"]
        ResolutionShifting --> SD3Shifting["SD3 Shifting"]
        ResolutionShifting --> SimpleDiffusionShifting["SimpleDiffusion Shifting"]
    end
```

### Scheduler Options

The default scheduler is `RectifiedFlowScheduler`, which supports two sampling methods:

1. **Uniform**: Simple uniform noise sampling
2. **Linear-Quadratic**: More sophisticated sampling that typically yields better results

To specify a sampler:
```bash
python inference.py --sampler linear-quadratic
```

### Allowed Inference Steps

The distilled model supports specific numbers of inference steps:
- Recommended: 8 steps
- Also supported: 1, 2, 4 steps (faster but potentially lower quality)

The full model works best with 20-40 steps, with higher values generally producing better quality at the cost of longer generation time.

### Loading Custom Models

You can use custom checkpoints by specifying the path:
```bash
python inference.py --ckpt_path "/path/to/custom_model.safetensors"
```

The system will automatically load the correct configurations from the model's metadata.

Sources: [ltx_video/models/transformers/attention.py:935-1114](), [ltx_video/models/transformers/attention.py:1117-1201]()

## Integration with External Tools

### ComfyUI Integration

LTX-Video can be used with ComfyUI through the [ComfyUI-LTXVideo](https://github.com/Lightricks/ComfyUI-LTXVideo/) extension, providing a visual node-based interface for video generation workflows.

Additional functionality is available through community extensions:

#### ComfyUI-LTXTricks

This extension provides advanced techniques:
- RF-Inversion for more precise control
- RF-Edit for selective video editing
- FlowEdit for motion-aware editing
- Enhanced STG implementation
- Interpolation and precise frame controls

### Diffusers Integration

LTX-Video is integrated with Hugging Face's Diffusers library, providing a Python API for video generation:

```python
from diffusers import LTXVideoPipeline

pipeline = LTXVideoPipeline.from_pretrained("Lightricks/LTX-Video")
video = pipeline(prompt="A scenic mountain landscape").videos
```

This integration also supports the 8-bit version of the model for improved performance on compatible hardware.

Sources: [README.md:168-176](), [README.md:207-218]()

## Training and Fine-tuning

While LTX-Video comes with pre-trained models, advanced users may want to fine-tune for specific domains or styles.

### Fine-tuning Options

1. **Diffusers Integration**: The Diffusers library supports LoRA fine-tuning for LTX-Video

2. **Diffusion-Pipe**: A community-contributed training framework offering:
   - Pipeline parallelism for training across multiple GPUs
   - LoRA support for efficient fine-tuning
   - Pre-caching of latents and text embeddings
   - Training state checkpointing and resumption

These options allow for customization while requiring less computational resources than full model training.

Sources: [README.md:249-267]()

---

# Page: Spatiotemporal Guidance

# Spatiotemporal Guidance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ltx_video/models/transformers/attention.py](ltx_video/models/transformers/attention.py)
- [ltx_video/utils/skip_layer_strategy.py](ltx_video/utils/skip_layer_strategy.py)

</details>



Spatiotemporal Guidance (STG) is a mechanism in LTX-Video that enhances temporal consistency in generated videos. It works by controlling information flow through specific layers of the transformer model during the generation process, which helps maintain coherence between frames while allowing for proper motion and transition.

This document explains the technical implementation and configuration of the STG mechanism. For information about the overall pipeline architecture, see [Pipeline Overview](#2.1) or for attention mechanisms in general, see [Attention Mechanisms](#2.3).

## What is Spatiotemporal Guidance?

Spatiotemporal Guidance addresses a common challenge in diffusion-based video generation: maintaining consistent visual elements across frames while allowing for natural motion. Without proper guidance, video generation can suffer from flickering artifacts, temporal inconsistency, or static/frozen content.

STG works by selectively guiding specific transformer layers during the denoising process, giving the model different behaviors for different layers. This selective intervention helps the model balance spatial details (appearance) with temporal coherence (motion).

```mermaid
flowchart TD
    subgraph "Denoising Loop"
        A["Random Noise"] --> B["Apply Transformer 3D Model"]
        B --> C["Apply Classifier-Free Guidance"]
        C --> D["Apply Spatiotemporal Guidance"]
        D --> E["Scheduler Step"]
        E --> F{"Final Step?"}
        F -->|"No"| B
        F -->|"Yes"| G["Decode to Video"]
    end

    subgraph "STG Processing" 
        D --> D1["Identify Skip Layers"]
        D1 --> D2["Apply Selected Strategy to Skip Layers"]
        D2 --> D3["Blend Original & Modified Outputs"]
    end
```

Sources: [inference.py:207-232]()

## STG Implementation

Spatiotemporal guidance is implemented as a set of strategies that can be applied to specific layers in the transformer model. These strategies are defined in the `SkipLayerStrategy` enum:

```mermaid
classDiagram
    class SkipLayerStrategy {
        <<enum>>
        AttentionSkip
        AttentionValues 
        Residual
        TransformerBlock
    }

    class AttnProcessor2_0 {
        +__call__(attn, hidden_states, skip_layer_mask, skip_layer_strategy)
        +apply_attention_skip()
        +apply_attention_values()
        +apply_residual()
    }
    
    class BasicTransformerBlock {
        +forward(hidden_states, skip_layer_mask, skip_layer_strategy)
        +apply_transformer_block_skip()
    }

    class Attention {
        +processor: AttnProcessor2_0
        +forward(hidden_states, skip_layer_mask, skip_layer_strategy)
    }
    
    SkipLayerStrategy <-- AttnProcessor2_0 : uses
    SkipLayerStrategy <-- BasicTransformerBlock : uses
    AttnProcessor2_0 <-- Attention : contains
    Attention <-- BasicTransformerBlock : contains
```

Sources: [ltx_video/utils/skip_layer_strategy.py:4-8](), [ltx_video/models/transformers/attention.py:935-1114](), [ltx_video/models/transformers/attention.py:198-321]()

### STG Strategies

LTX-Video implements four distinct strategies for spatiotemporal guidance, each affecting the model's behavior differently:

| Strategy | Implementation Location | Behavior |
|----------|------------------------|----------|
| `AttentionValues` | `AttnProcessor2_0.__call__()` | Uses raw value tensor instead of attention-weighted output: `hidden_states_a * skip_layer_mask + value_for_stg * (1.0 - skip_layer_mask)` |
| `AttentionSkip` | `AttnProcessor2_0.__call__()` | Bypasses attention computation: `hidden_states_a * skip_layer_mask + hidden_states * (1.0 - skip_layer_mask)` |
| `Residual` | `AttnProcessor2_0.__call__()` | Applies skip at residual connection level after `to_out` projection |
| `TransformerBlock` | `BasicTransformerBlock.forward()` | Skips entire transformer block: `hidden_states * skip_layer_mask + original_hidden_states * (1.0 - skip_layer_mask)` |

**AttentionValues** (`SkipLayerStrategy.AttentionValues`) - The default strategy. Instead of using the attention outputs from a blocked layer, it uses the raw value tensor (`value_for_stg`). This maintains information flow while removing the attention-based weighting, which helps preserve motion.

**AttentionSkip** (`SkipLayerStrategy.AttentionSkip`) - Bypasses the attention computation entirely for selected layers and uses the input hidden states directly. This forces the model to rely on previous layers' information for those blocks.

**Residual** (`SkipLayerStrategy.Residual`) - Applies the skip connection at the residual level (after the `to_out` projection), blending the original and transformed representations.

**TransformerBlock** (`SkipLayerStrategy.TransformerBlock`) - Skips the entire transformer block for selected layers, maintaining the original input without any transformation.

Sources: [ltx_video/models/transformers/attention.py:1071-1085](), [ltx_video/models/transformers/attention.py:1097-1102](), [ltx_video/models/transformers/attention.py:312-320]()

### Technical Implementation

The STG mechanism is integrated into the transformer's attention processor and block forwarding logic. Here's how it works internally:

```mermaid
sequenceDiagram
    participant P as "LTXVideoPipeline"
    participant T as "Transformer3DModel"
    participant B as "BasicTransformerBlock"
    participant Attn as "Attention"
    participant Proc as "AttnProcessor2_0"
    
    P->>P: "Parse STG parameters (stg_scale, stg_mode, stg_skip_layers)"
    P->>T: "forward(skip_block_list, skip_layer_strategy)"
    T->>B: "forward(..., skip_layer_mask, skip_layer_strategy)"
    B->>B: "Store original_hidden_states"
    B->>Attn: "attn1(norm_hidden_states, skip_layer_mask, skip_layer_strategy)"
    Attn->>Proc: "__call__(attn, hidden_states, skip_layer_mask, skip_layer_strategy)"
    
    alt SkipLayerStrategy.AttentionValues
        Proc->>Proc: "hidden_states_a * skip_layer_mask + value_for_stg * (1.0 - skip_layer_mask)"
    else SkipLayerStrategy.AttentionSkip
        Proc->>Proc: "hidden_states_a * skip_layer_mask + hidden_states * (1.0 - skip_layer_mask)"
    else SkipLayerStrategy.Residual
        Proc->>Proc: "Apply skip_layer_mask to residual connection"
    else SkipLayerStrategy.TransformerBlock
        B->>B: "hidden_states * skip_layer_mask + original_hidden_states * (1.0 - skip_layer_mask)"
    end
    
    Proc-->>Attn: "modified hidden_states"
    Attn-->>B: "attention output"
    B-->>T: "transformer block output"
```

Sources: [ltx_video/models/transformers/attention.py:943-1114](), [ltx_video/models/transformers/attention.py:254-320](), [ltx_video/models/transformers/attention.py:660-718]()

## Configuring Spatiotemporal Guidance

STG can be configured through several parameters in the inference script:

| Parameter | Description | Default | 
|-----------|-------------|---------|
| `stg_scale` | Controls the strength of the guidance effect (0.0 to disable) | 1.0 |
| `stg_rescale` | Rescaling factor for the guidance (1.0 to disable rescaling) | 0.7 |
| `stg_mode` | The strategy to use (`attention_values`, `attention_skip`, `residual`, `transformer_block`) | `attention_values` |
| `stg_skip_layers` | Comma-separated list of layer indices to apply STG to | `19` |

### Command Line Usage

You can configure STG when running the inference script:

```bash
python inference.py --prompt "your prompt here" \
                   --stg_scale 1.5 \
                   --stg_rescale 0.8 \
                   --stg_mode attention_values \
                   --stg_skip_layers 18,19,20
```

Sources: [inference.py:207-232]()

### Implementation Details

When the LTXVideoPipeline is invoked, the STG parameters are processed and passed to the transformer model:

```mermaid
flowchart LR
    A["Command Line Arguments"] --> B["Parse STG Parameters"]
    B --> C["Convert stg_mode to SkipLayerStrategy"]
    C --> D["Parse stg_skip_layers to skip_block_list"]
    D --> E["Pass to LTXVideoPipeline"]
    E --> F["Apply during inference"]
    
    subgraph "Skip Layer Selection"
        G["Transform skip_block_list to skip_layer_mask"]
        H["Apply skip_layer_mask based on skip_layer_strategy"]
    end
    
    F --> G
    G --> H
```

Sources: [inference.py:584-599](), [ltx_video/models/transformers/attention.py:1073-1085]()

## Effects and Best Practices

Different STG configurations affect video generation quality in various ways:

### STG Scale

The `stg_scale` parameter controls the strength of the guidance:
- Higher values (1.0-3.0) increase temporal consistency but may reduce diversity
- Lower values (0.3-0.8) allow more variability but may introduce some flickering
- Setting to 0 disables STG completely

### Layer Selection

The choice of which layers to apply STG to is crucial:
- Later layers (e.g., 18, 19, 20) affect high-level semantic consistency
- Middle layers affect textural and object-level consistency
- Early layers affect low-level features and can impact overall quality

### Strategy Selection

Each strategy has different strengths:
- `attention_values` (default): Best general-purpose option for most videos
- `attention_skip`: Can help with character or object consistency
- `residual`: Useful for complex scenes with multiple moving elements
- `transformer_block`: Most aggressive option, best for static elements that should remain unchanged

## Technical Details

Internally, the STG mechanism is implemented through a masking approach where the `skip_layer_mask` tensor controls which transformer layers are affected. The mask is constructed from the `skip_block_list` parameter and is a binary tensor that is 1 for normal layers and 0 for layers that should be guided.

### Skip Layer Mask Processing

```mermaid
flowchart TD
    subgraph "Transformer3DModel Layers"
        A["Input Tensor"] --> B["BasicTransformerBlock[0]"]
        B --> C["..."]
        C --> D["BasicTransformerBlock[18]"]
        D --> E["BasicTransformerBlock[19]"]
        E --> F["BasicTransformerBlock[20]"]
        F --> G["..."]
        G --> H["Output Tensor"]
    end
    
    subgraph "skip_layer_mask Processing"
        M0["skip_layer_mask[0] = 1.0 (Normal)"]
        M1["..."]
        M2["skip_layer_mask[18] = 0.0 (Skip)"]
        M3["skip_layer_mask[19] = 0.0 (Skip)"]
        M4["skip_layer_mask[20] = 0.0 (Skip)"] 
        M5["..."]
    end
    
    subgraph "AttnProcessor2_0 Logic"
        P1["if skip_layer_mask[i] == 0.0:"]
        P2["Apply selected SkipLayerStrategy"]
        P3["else: Normal processing"]
    end
    
    M0 -.-> B
    M2 -.-> D
    M3 -.-> E
    M4 -.-> F
    
    D --> P1
    E --> P1
    F --> P1
    P1 --> P2
    P1 --> P3
```

### Implementation in AttnProcessor2_0

The core STG logic is implemented in `AttnProcessor2_0.__call__()` method:

```mermaid
flowchart TD
    A["hidden_states input"] --> B["Compute attention: hidden_states_a"]
    B --> C["Store value_for_stg = value"]
    C --> D{"skip_layer_mask is not None?"}
    D -->|No| E["Return hidden_states_a"]
    D -->|Yes| F{"skip_layer_strategy?"}
    
    F -->|AttentionSkip| G["hidden_states_a * skip_layer_mask +<br/>hidden_states * (1.0 - skip_layer_mask)"]
    F -->|AttentionValues| H["hidden_states_a * skip_layer_mask +<br/>value_for_stg * (1.0 - skip_layer_mask)"]
    F -->|Residual| I["Apply mask at residual connection"]
    F -->|TransformerBlock| J["Handled in BasicTransformerBlock"]
    
    G --> K["Apply to_out projection"]
    H --> K
    I --> K
    J --> K
    K --> L["Final hidden_states"]
```

Sources: [ltx_video/models/transformers/attention.py:978-1085](), [ltx_video/models/transformers/attention.py:312-320]()

## Conclusion

Spatiotemporal Guidance is a powerful mechanism in LTX-Video that helps control the balance between spatial detail and temporal consistency. By selectively guiding specific layers in the transformer model, it allows for fine-tuned control over video generation quality. The default settings (`stg_scale=1.0`, `stg_rescale=0.7`, `stg_mode=attention_values`, `stg_skip_layers=19`) work well for most cases, but adjusting these parameters can help achieve specific desired results for different types of video content.

---

# Page: Model Variants and Optimization

# Model Variants and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/ltxv-2b-0.9.6-dev.yaml](configs/ltxv-2b-0.9.6-dev.yaml)
- [ltx_video/models/autoencoders/latent_upsampler.py](ltx_video/models/autoencoders/latent_upsampler.py)
- [ltx_video/models/autoencoders/pixel_shuffle.py](ltx_video/models/autoencoders/pixel_shuffle.py)

</details>



This document provides comprehensive technical guidance on the different model variants available in LTX-Video and their optimization characteristics. It covers the full range of available models, distillation techniques, quantization methods, LoRA variants, and performance optimization strategies.

For information about quality improvements through spatiotemporal guidance, see [Spatiotemporal Guidance](#4.1).

## Model Variants Overview

LTX-Video provides multiple model variants optimized for different use cases and hardware configurations:

## LTX-Video Model Variants

```mermaid
flowchart TD
    A["LTX-Video Models"] --> B["13B Models"]
    A --> C["2B Models"]
    A --> D["Community Variants"]
    
    B --> B1["ltxv-13b-0.9.7-dev"]
    B --> B2["ltxv-13b-0.9.7-distilled"]
    B --> B3["ltxv-13b-0.9.7-dev-fp8"]
    B --> B4["ltxv-13b-0.9.7-distilled-fp8"]
    B --> B5["ltxv-13b-0.9.7-distilled-lora128"]
    
    C --> C1["ltxv-2b-0.9.6-dev"]
    C --> C2["ltxv-2b-0.9.6-distilled"]
    
    D --> D1["LTX-VideoQ8"]
    D --> D2["Control Models"]
    
    B1 --> B1a["Highest Quality"]
    B1 --> B1b["Requires CFG & STG"]
    B1 --> B1c["Higher VRAM Usage"]
    
    B2 --> B2a["10s HD Generation"]
    B2 --> B2b["No CFG/STG Required"]
    B2 --> B2c["8 Steps Recommended"]
    
    B3 --> B3a["Real-time on H100"]
    B3 --> B3b["Quantized FP8"]
    B3 --> B3c["Reduced VRAM"]
    
    B4 --> B4a["Fastest Inference"]
    B4 --> B4b["FP8 + Distilled"]
    B4 --> B4c["Minimal VRAM"]
    
    B5 --> B5a["1GB VRAM LoRA"]
    B5 --> B5b["Fast Inference"]
    B5 --> B5c["Use with 13B Base"]
```

### 13B Model Series

The 13B models represent the latest generation with improved quality and performance:

| Model | Configuration | Performance | VRAM | Use Case |
|-------|---------------|-------------|------|----------|
| `ltxv-13b-0.9.7-dev` | `ltxv-13b-0.9.7-dev.yaml` | Highest quality | High | Production quality |
| `ltxv-13b-0.9.7-distilled` | `ltxv-13b-0.9.7-distilled.yaml` | 10s HD generation | Medium | Iterative work |
| `ltxv-13b-0.9.7-dev-fp8` | `ltxv-13b-0.9.7-dev-fp8.yaml` | Real-time H100 | Reduced | Speed-focused |
| `ltxv-13b-0.9.7-distilled-fp8` | `ltxv-13b-0.9.7-distilled-fp8.yaml` | Fastest inference | Minimal | Resource-constrained |
| `ltxv-13b-0.9.7-distilled-lora128` | N/A | LoRA adaptation | 1GB | Memory-efficient |

Sources: [README.md:69-87](), [README.md:136-147]()

### 2B Model Series

The 2B models offer good quality with lower resource requirements:

| Model | Configuration | Performance | VRAM | Use Case |
|-------|---------------|-------------|------|----------|
| `ltxv-2b-0.9.6-dev` | `ltxv-2b-0.9.6-dev.yaml` | Good quality | Medium | Balanced |
| `ltxv-2b-0.9.6-distilled` | `ltxv-2b-0.9.6-distilled.yaml` | 15x faster | Low | Real-time capable |

Sources: [README.md:89-95](), [README.md:146-147]()

### Community Variants

#### LTX-VideoQ8 (8-bit Model)
The 8-bit optimized version provides:
- Up to 3x speed improvement with minimal quality loss
- Generation of 720x480x121 videos in under a minute on RTX 4060 (8GB VRAM)
- Integration with Diffusers library for simplified usage

Sources: [README.md:279-289]()

#### Control Models
Specialized control models for precise generation control:
- **Depth Control**: `LTX-Video-ICLoRA-depth-13b-0.9.7`
- **Pose Control**: `LTX-Video-ICLoRA-pose-13b-0.9.7`
- **Canny Control**: `LTX-Video-ICLoRA-canny-13b-0.9.7`

Sources: [README.md:63-67](), [README.md:318-324]()

## Distillation

Distillation is a key optimization technique in LTX-Video that creates faster models with reduced quality loss:

```mermaid
flowchart LR
    A["Standard Model"] --> B["Distillation Process"]
    B --> C["Distilled Model"]
    
    A --> A1["40+ Steps Required"]
    A --> A2["CFG + STG Required"]
    A --> A3["Higher Quality"]
    
    C --> C1["1-8 Steps Sufficient"]
    C --> C2["No CFG/STG Needed"]
    C --> C3["15x Faster"]
    C --> C4["Real-time Capable"]
```

### Distilled Model Characteristics

**13B Distilled Model** (`ltxv-13b-0.9.7-distilled`):
- Amazing for iterative work - generates HD videos in 10 seconds
- Low-res preview after just 3 seconds on H100
- Does not require classifier-free guidance and spatiotemporal guidance
- Supports sampling with 8 (recommended), or fewer diffusion steps

**2B Distilled Model** (`ltxv-2b-0.9.6-distilled`):
- 15x faster inference than non-distilled model
- Does not require classifier-free guidance and spatiotemporal guidance  
- Supports sampling with 8 (recommended), or fewer diffusion steps
- Real-time generation at 1216×704 resolution and 30 FPS on H100

Sources: [README.md:69-77](), [README.md:89-95]()

## Quantization (FP8)

FP8 quantization reduces memory usage and increases inference speed with minimal quality impact:

```mermaid
flowchart TD
    A["FP8 Quantization"] --> B["ltxv-13b-0.9.7-dev-fp8"]
    A --> C["ltxv-13b-0.9.7-distilled-fp8"]
    
    B --> B1["Quantized Standard Model"]
    B --> B2["Faster Inference"]
    B --> B3["Less VRAM Usage"]
    
    C --> C1["Quantized Distilled Model"]
    C --> C2["Real-time Generation"]
    C --> C3["Minimal VRAM"]
    
    A --> D["FP8 Kernels"]
    D --> D1["Ada Architecture+"]
    D --> D2["Performance Boost"]
    D --> D3["LTXVideo-Q8-Kernels"]
```

### FP8 Model Variants

**FP8 Standard Model** (`ltxv-13b-0.9.7-dev-fp8`):
- Quantized version of the 13B development model
- Faster inference with reduced VRAM requirements
- Maintains quality while improving performance

**FP8 Distilled Model** (`ltxv-13b-0.9.7-distilled-fp8`):
- Combines quantization with distillation benefits
- Real-time generation capability on H100
- Minimal VRAM usage for resource-constrained environments

### FP8 Kernels (Optional)

FP8 kernels provide additional performance benefits on supported hardware:
- Performance boost on Ada architecture GPUs and later
- Requires separate installation from `LTXVideo-Q8-Kernels` repository
- Optimized for specific graphics card architectures

Sources: [README.md:77-81](), [README.md:176-178]()

## LoRA Variants

LoRA (Low-Rank Adaptation) provides memory-efficient model adaptation:

```mermaid
flowchart LR
    A["LoRA Variants"] --> B["ltxv-13b-0.9.7-distilled-lora128"]
    A --> C["Control LoRAs"]
    
    B --> B1["1GB VRAM Only"]
    B --> B2["Fast Inference"]
    B --> B3["Use with 13B Base"]
    
    C --> C1["Depth Control LoRA"]
    C --> C2["Pose Control LoRA"]
    C --> C3["Canny Control LoRA"]
```

### Distilled LoRA

**ltxv-13b-0.9.7-distilled-lora128**:
- Requires only 1GB of VRAM
- Can be used with the full 13B model for fast inference
- Makes `ltxv-13b-dev` behave like the distilled model
- Provides memory-efficient access to distilled capabilities

### Control LoRAs

Control LoRAs enable specialized generation controls:
- **Depth Control**: Spatial depth-based video generation
- **Pose Control**: Human pose-guided video generation  
- **Canny Control**: Edge-based video generation control

Sources: [README.md:74-76](), [README.md:63-67](), [README.md:318-324]()

## Multi-Scale Processing

Multi-scale processing enables high-quality video generation through progressive upsampling:

```mermaid
flowchart TD
    A["Multi-Scale Pipeline"] --> B["LTXMultiScalePipeline"]
    B --> C["First Pass Generation"]
    C --> D["LatentUpsampler"]
    D --> E["Second Pass Generation"]
    E --> F["Final High-Quality Output"]
    
    C --> C1["Lower Resolution"]
    C --> C2["Fast Generation"]
    
    D --> D1["Spatial Upsampling"]
    D --> D2["Temporal Upsampling"]
    
    E --> E1["High Resolution"]
    E --> E2["Quality Refinement"]
```

### LatentUpsampler Components

The `LatentUpsampler` class provides the core upsampling functionality:

```python
class LatentUpsampler(ModelMixin, ConfigMixin):
    def __init__(
        self,
        in_channels: int = 128,
        mid_channels: int = 512,
        num_blocks_per_stage: int = 4,
        dims: int = 3,
        spatial_upsample: bool = True,
        temporal_upsample: bool = False,
    ):
```

### Upsampler Variants

**Spatial Upsampler** (`ltxv-spatial-upscaler-0.9.7`):
- Increases spatial resolution of generated videos
- Used in multi-scale workflows for high-resolution output

**Temporal Upsampler** (`ltxv-temporal-upscaler-0.9.7`):
- Increases temporal resolution (frame rate) of generated videos
- Enables smooth motion in extended video sequences

Sources: [README.md:82-86](), [ltx_video/models/autoencoders/latent_upsampler.py:42-108]()

## Performance Optimization Techniques

```mermaid
flowchart TD
    A["Performance Optimization"] --> B["Memory Optimization"]
    A --> C["Speed Optimization"]
    A --> D["Quality vs Speed Tradeoffs"]
    
    B --> B1["Precision Control"]
    B --> B2["GPU Memory Management"]
    B --> B3["Resolution Management"]
    B --> B4["Frame Count Adjustment"]
    
    C --> C1["Inference Steps"]
    C --> C2["Model Selection"]
    C --> C3["Stochastic Sampling"]
    C --> C4["Caching Techniques"]
    
    D --> D1["STG Configuration"]
    D --> D2["CFG Settings"]
    D --> D3["Step Reduction"]
    D --> D4["Resolution Scaling"]
```

### Memory Optimization

#### Precision Control
LTX-Video supports different precision options configured in YAML files:

```yaml
precision: "bfloat16"
```

Available precision options:
- `bfloat16`: Default precision with balanced memory usage
- `mixed_precision`: Optimized mixed precision for memory efficiency

The precision setting controls how model components are loaded and processed during inference.

Sources: [configs/ltxv-2b-0.9.6-dev.yaml:12]()

#### GPU Memory Management
The system automatically detects available GPU memory and adjusts accordingly. CPU offloading is enabled for GPUs with limited memory (< 30GB).

#### Resolution and Frame Count Optimization
Input dimensions are automatically adjusted to be optimal for the model architecture:

- **Resolutions**: Must be divisible by 32 for optimal performance
- **Frame counts**: Follow the pattern (8n+1) for compatibility with the model architecture
- **Optimal ranges**: Resolutions under 720×1280, frame counts below 257

Sources: [README.md:256]()

### Speed Optimization

#### Inference Steps Configuration
The number of inference steps directly impacts generation speed:

```yaml
num_inference_steps: 40  # Standard model
num_inference_steps: 8   # Distilled model
```

**Recommended settings**:
- Standard models: 20-40 steps for quality
- Distilled models: 8 steps (can use as few as 1 step)

Sources: [configs/ltxv-2b-0.9.6-dev.yaml:7]()

#### Stochastic Sampling
Enable stochastic sampling for improved quality with fewer steps:

```yaml
stochastic_sampling: false  # Default
stochastic_sampling: true   # Enable for quality improvement
```

This is particularly effective with distilled models when using reduced inference steps.

Sources: [configs/ltxv-2b-0.9.6-dev.yaml:17]()

#### Caching Techniques

**TeaCache for LTX-Video**:
- Training-free caching approach
- Up to 2x inference acceleration
- Leverages timestep differences across model outputs
- Configurable quality vs. speed tradeoffs
- No model retraining required

Sources: [README.md:292-301]()

### Quality vs Speed Tradeoffs

#### Guidance Configuration
Different models require different guidance settings:

```yaml
guidance_scale: 3          # CFG scale
stg_scale: 1              # Spatiotemporal guidance scale
stg_mode: "attention_values"  # STG mode
```

**Distilled models**:
- Do not require CFG or STG
- Can run with `guidance_scale: 1.0`
- Maintain quality with fewer steps

**Standard models**:
- Benefit from CFG (guidance_scale: 3-3.5)
- Require STG for optimal quality
- Need more inference steps for best results

Sources: [configs/ltxv-2b-0.9.6-dev.yaml:3-8]()

#### Skip Layer Strategy
Configure skip layers for performance optimization:

```yaml
skip_block_list: [19]  # Skip specific transformer blocks
```

This enables spatiotemporal guidance while reducing computational load.

Sources: [configs/ltxv-2b-0.9.6-dev.yaml:6]()

## Model Selection Strategy

```mermaid
flowchart TD
    A["Model Selection"] --> B["Quality Priority"]
    A --> C["Speed Priority"]
    A --> D["Memory Priority"]
    A --> E["Balanced Approach"]
    
    B --> B1["ltxv-13b-0.9.7-dev"]
    B --> B2["40+ Steps"]
    B --> B3["CFG + STG"]
    B --> B4["High VRAM"]
    
    C --> C1["ltxv-13b-0.9.7-distilled-fp8"]
    C --> C2["1-8 Steps"]
    C --> C3["No CFG/STG"]
    C --> C4["Real-time Generation"]
    
    D --> D1["ltxv-13b-0.9.7-distilled-lora128"]
    D --> D2["1GB VRAM"]
    D --> D3["Fast Inference"]
    D --> D4["LoRA Adaptation"]
    
    E --> E1["ltxv-2b-0.9.6-distilled"]
    E --> E2["Good Quality"]
    E --> E3["Moderate Speed"]
    E --> E4["Reasonable VRAM"]
```

### Quality-First Approach
For highest quality output, use:
- **Model**: `ltxv-13b-0.9.7-dev`
- **Steps**: 40+ inference steps
- **Guidance**: CFG scale 3-3.5, STG enabled
- **Hardware**: High VRAM GPU (24GB+)

### Speed-First Approach
For fastest generation, use:
- **Model**: `ltxv-13b-0.9.7-distilled-fp8`
- **Steps**: 1-8 inference steps
- **Guidance**: No CFG/STG required
- **Hardware**: H100 for real-time generation

### Memory-Constrained Approach
For limited VRAM environments, use:
- **Model**: `ltxv-13b-0.9.7-distilled-lora128`
- **Memory**: Only 1GB VRAM required
- **Performance**: Fast inference with base model
- **Quality**: Distilled model quality

### Balanced Approach
For balanced quality and performance, use:
- **Model**: `ltxv-2b-0.9.6-distilled`
- **Performance**: 15x faster than standard
- **Quality**: Good quality output
- **Memory**: Moderate VRAM requirements

Sources: [README.md:136-147]()

## Hardware Considerations and Benchmarks

### GPU Requirements

The model can run on different hardware with varying performance:

```mermaid
flowchart LR
    A["Hardware Options"] --> B["High-End\nH100 GPU"]
    A --> C["Mid-Range\nRTX 3090/4090"]
    A --> D["Entry-Level\nRTX 4060 8GB"]
    A --> E["macOS\nMPS Support"]
    
    B --> B1["Real-time at\n1216×704@30FPS"]
    B --> B2["Full Model or\nDistilled Model"]
    
    C --> C1["Near Real-time\nwith Distilled Model"]
    C --> C2["Reduced Resolution\nor Steps"]
    
    D --> D1["8-bit Model Only"]
    D --> D2["~1 min for\n720×480×121 video"]
    
    E --> E1["PyTorch 2.3.0+"]
    E --> E2["Reduced Performance"]
```

- Full resolution, real-time generation: NVIDIA H100 GPU
- Reduced resolution or non-real-time: RTX 3090/4090 or equivalent
- 8-bit model: Works on GPUs with 8GB VRAM (e.g., RTX 4060)
- MPS support on macOS with PyTorch 2.3.0+

Sources: [README.md:107-109](), [README.md:228]()

### Performance Benchmarks

| Model | Resolution | Frames | Steps | Hardware | Approx. Generation Time |
|-------|------------|--------|-------|----------|----------------|
| Distilled | 1216×704 | 121 | 8 | H100 | Real-time (~0.3 sec) |
| Standard | 1216×704 | 121 | 40 | H100 | ~5 seconds |
| 8-bit | 720×480 | 121 | 20 | RTX 4060 | ~60 seconds |

Sources: [README.md:56-58](), [README.md:228]()

## Optimization Workflow

```mermaid
flowchart TD
    Start["Optimization Process"] --> A["Hardware Assessment"]
    A --> B["Model Selection"]
    B --> C["Parameter Configuration"]
    C --> D["Performance Testing"]
    D --> E{"Performance\nAcceptable?"}
    E -->|"No"| F["Parameter Adjustment"]
    F --> C
    E -->|"Yes"| End["Optimized Setup"]
    
    C --> C1["Resolution & Frames"]
    C --> C2["Inference Steps"]
    C --> C3["Memory Options"]
    C --> C4["Speed Techniques"]
    
    C1 --> C1a["height, width, num_frames"]
    C2 --> C2a["num_inference_steps"]
    C3 --> C3a["precision, offload_to_cpu"]
    C4 --> C4a["stochastic_sampling, TeaCache"]
```

Follow this workflow to optimize LTX-Video for your specific hardware and requirements:

1. **Assess hardware capabilities** (GPU model, VRAM)
2. **Select appropriate model variant**:
   - Standard model for highest quality
   - Distilled model for speed (15x faster)
   - 8-bit model for limited VRAM (8GB)

3. **Configure parameters**:
   - **Resolution and frames**:
     ```
     --height 704 --width 1216 --num_frames 121
     ```
   - **Inference steps**:
     ```
     --num_inference_steps 8
     ```
   - **Memory options**:
     ```
     --precision bfloat16 --offload_to_cpu
     ```
   - **Speed techniques**:
     ```
     --stochastic_sampling
     ```

4. **Test and refine** until desired performance is achieved

Sources: [inference.py:173-366]()

By following these guidelines, you can configure LTX-Video to achieve the optimal balance of quality and performance for your specific hardware and use case.

---

# Page: VAE Encoding and Patchification

# VAE Encoding and Patchification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ltx_video/models/autoencoders/vae_encode.py](ltx_video/models/autoencoders/vae_encode.py)
- [ltx_video/models/transformers/symmetric_patchifier.py](ltx_video/models/transformers/symmetric_patchifier.py)

</details>



This document covers the VAE (Variational Autoencoder) encoding and patchification system in LTX-Video, which transforms raw video/image data into latent representations and organizes them into patches for efficient processing by the transformer model. 

For information about the overall Video Autoencoder architecture, see [Video Autoencoder](#2.4). For details about the Transformer3D model that processes these patches, see [Transformer3D Model](#2.2).

## VAE Encoding Process

The VAE encoding system converts raw media (images or videos) into compressed latent representations that can be efficiently processed by the transformer model. The main encoding function supports both image and video inputs with flexible batch processing capabilities.

### Core Encoding Function

The `vae_encode()` function in [ltx_video/models/autoencoders/vae_encode.py:22-91]() handles the conversion of media items to latent space:

```mermaid
graph TD
    MediaInput["media_items: Tensor"] --> ShapeCheck["Check tensor dimensions"]
    ShapeCheck --> VideoCheck{"Is video-shaped?<br/>(5D tensor)"}
    VideoCheck -->|Yes| VAETypeCheck{"VAE supports video?"}
    VideoCheck -->|No| DirectEncode["Direct VAE encoding"]
    
    VAETypeCheck -->|Yes| DirectEncode
    VAETypeCheck -->|No| Reshape["Reshape: b c n h w -> (b*n) c h w"]
    Reshape --> SplitCheck{"split_size > 1?"}
    
    DirectEncode --> SplitCheck
    SplitCheck -->|Yes| BatchSplit["Split into sub-batches"]
    SplitCheck -->|No| SingleEncode["vae.encode().latent_dist.sample()"]
    
    BatchSplit --> IterativeEncode["Encode each sub-batch"]
    IterativeEncode --> ConcatLatents["torch.cat(latents, dim=0)"]
    ConcatLatents --> Normalize["normalize_latents()"]
    SingleEncode --> Normalize
    
    Normalize --> FinalReshape{"Need reshape back?"}
    FinalReshape -->|Yes| RestoreShape["Reshape: (b*n) c h w -> b c n h w"]
    FinalReshape -->|No| OutputLatents["latents: Tensor"]
    RestoreShape --> OutputLatents
```

**Sources:** [ltx_video/models/autoencoders/vae_encode.py:22-91]()

### VAE Types and Compatibility

The system supports multiple VAE architectures with different capabilities:

| VAE Type | Video Support | Temporal Processing | Scaling Factor |
|----------|---------------|-------------------|----------------|
| `CausalVideoAutoencoder` | Yes | Native temporal encoding | `spatial_downscale_factor`, `temporal_downscale_factor` |
| `VideoAutoencoder` | Yes | 3D convolutions | `patch_size_t * 2^down_blocks` |
| `AutoencoderKL` | No | Frame-by-frame | `patch_size * 2^down_blocks` |

**Sources:** [ltx_video/models/autoencoders/vae_encode.py:64-66](), [ltx_video/models/autoencoders/vae_encode.py:168-187]()

### Latent Normalization

The encoding process includes normalization to ensure optimal training and inference performance:

```mermaid
graph LR
    RawLatents["Raw latents"] --> NormCheck{"vae_per_channel_normalize?"}
    NormCheck -->|Yes| PerChannel["(latents - mean) / std"]
    NormCheck -->|No| ScaleFactor["latents * scaling_factor"]
    
    PerChannel --> NormalizedLatents["Normalized latents"]
    ScaleFactor --> NormalizedLatents
    
    subgraph "Normalization Parameters"
        Mean["vae.mean_of_means"]
        Std["vae.std_of_means"]
        Scale["vae.config.scaling_factor"]
    end
    
    Mean --> PerChannel
    Std --> PerChannel
    Scale --> ScaleFactor
```

**Sources:** [ltx_video/models/autoencoders/vae_encode.py:228-247]()

## Patchification System

The patchification system divides latent representations into fixed-size patches that can be processed as tokens by the transformer model. This is implemented through the `SymmetricPatchifier` class.

### Patchifier Architecture

```mermaid
graph TD
    subgraph "Patchifier Class Hierarchy"
        Patchifier["Patchifier (ABC)"]
        SymmetricPatchifier["SymmetricPatchifier"]
        
        Patchifier --> SymmetricPatchifier
    end
    
    subgraph "Core Methods"
        PatchifyMethod["patchify()"]
        UnpatchifyMethod["unpatchify()"]
        GetCoordsMethod["get_latent_coords()"]
    end
    
    SymmetricPatchifier --> PatchifyMethod
    SymmetricPatchifier --> UnpatchifyMethod
    SymmetricPatchifier --> GetCoordsMethod
    
    subgraph "Configuration"
        PatchSize["patch_size: int"]
        PatchSize3D["_patch_size: (1, patch_size, patch_size)"]
    end
    
    PatchSize --> PatchSize3D
    PatchSize3D --> PatchifyMethod
```

**Sources:** [ltx_video/models/transformers/symmetric_patchifier.py:10-32]()

### Patchify Process

The `patchify()` method converts 5D latent tensors into patch sequences:

```mermaid
graph TD
    LatentInput["latents: [b, c, f, h, w]"] --> GetCoords["get_latent_coords(f, h, w, b, device)"]
    GetCoords --> CoordMesh["torch.meshgrid for patch coordinates"]
    CoordMesh --> CoordOutput["latent_coords: [b, 3, num_patches]"]
    
    LatentInput --> Rearrange["rearrange tensor"]
    Rearrange --> PatchFormat["b c (f p1) (h p2) (w p3) -> b (f h w) (c p1 p2 p3)"]
    PatchFormat --> PatchedLatents["latents: [b, num_patches, patch_dim]"]
    
    PatchedLatents --> Output["Return (latents, latent_coords)"]
    CoordOutput --> Output
    
    subgraph "Patch Parameters"
        P1["p1 = patch_size[0] = 1"]
        P2["p2 = patch_size[1] = patch_size"]
        P3["p3 = patch_size[2] = patch_size"]
    end
```

**Sources:** [ltx_video/models/transformers/symmetric_patchifier.py:54-65]()

### Unpatchify Process

The `unpatchify()` method reconstructs latent tensors from processed patches:

```mermaid
graph TD
    PatchInput["latents: [b, num_patches, patch_dim]"] --> CalcDims["Calculate output dimensions"]
    CalcDims --> HeightCalc["output_height // patch_size[1]"]
    CalcDims --> WidthCalc["output_width // patch_size[2]"]
    
    HeightCalc --> RearrangeBack["rearrange tensor"]
    WidthCalc --> RearrangeBack
    PatchInput --> RearrangeBack
    
    RearrangeBack --> FinalFormat["b (f h w) (c p q) -> b c f (h p) (w q)"]
    FinalFormat --> ReconstructedLatents["latents: [b, c, f, h, w]"]
```

**Sources:** [ltx_video/models/transformers/symmetric_patchifier.py:67-84]()

## VAE Decoding Process

The decoding process reverses the encoding pipeline to convert latents back to pixel space:

```mermaid
graph TD
    LatentInput["latents: Tensor"] --> ShapeCheck["Check tensor dimensions"]
    ShapeCheck --> VideoCheck{"Is video-shaped?"}
    VideoCheck -->|Yes| VAECheck{"VAE supports video?"}
    VideoCheck -->|No| DirectDecode["Direct decoding"]
    
    VAECheck -->|Yes| DirectDecode
    VAECheck -->|No| ReshapeLatents["Reshape for frame-by-frame"]
    
    ReshapeLatents --> SplitCheck{"split_size > 1?"}
    DirectDecode --> SplitCheck
    
    SplitCheck -->|Yes| BatchDecode["Process in sub-batches"]
    SplitCheck -->|No| SingleDecode["_run_decoder()"]
    
    BatchDecode --> ConcatResults["torch.cat(image_batch, dim=0)"]
    ConcatResults --> FinalReshape{"Need reshape back?"}
    SingleDecode --> FinalReshape
    
    FinalReshape -->|Yes| RestoreVideoShape["Restore video dimensions"]
    FinalReshape -->|No| OutputImages["images: Tensor"]
    RestoreVideoShape --> OutputImages
```

**Sources:** [ltx_video/models/autoencoders/vae_encode.py:94-131]()

### Decoder Implementation

The `_run_decoder()` function handles the actual decoding with VAE-specific optimizations:

```mermaid
graph TD
    DecoderInput["latents: Tensor"] --> VAETypeCheck{"VAE type?"}
    VAETypeCheck -->|VideoAutoencoder<br/>CausalVideoAutoencoder| VideoDecoding["Video-specific decoding"]
    VAETypeCheck -->|AutoencoderKL| StandardDecoding["Standard decoding"]
    
    VideoDecoding --> GetScaleFactors["get_vae_size_scale_factor()"]
    GetScaleFactors --> CalcTargetShape["Calculate target_shape"]
    CalcTargetShape --> UnNormalize1["un_normalize_latents()"]
    UnNormalize1 --> VAEDecode1["vae.decode(target_shape=...)"]
    
    StandardDecoding --> UnNormalize2["un_normalize_latents()"]
    UnNormalize2 --> VAEDecode2["vae.decode(return_dict=False)"]
    
    VAEDecode1 --> OutputImage["image: Tensor"]
    VAEDecode2 --> OutputImage
```

**Sources:** [ltx_video/models/autoencoders/vae_encode.py:134-165]()

## Coordinate System Integration

The system maintains coordinate mappings between latent and pixel spaces for spatial guidance:

### Coordinate Transformation

```mermaid
graph TD
    LatentCoords["latent_coords: [batch, 3, num_patches]"] --> GetScaleFactors["get_vae_size_scale_factor()"]
    GetScaleFactors --> ScaleFactors["(temporal_scale, spatial_scale, spatial_scale)"]
    
    ScaleFactors --> Transform["latent_coords * scale_factors"]
    Transform --> CausalCheck{"causal_fix enabled?"}
    
    CausalCheck -->|Yes| CausalFix["Fix first frame temporal scale"]
    CausalCheck -->|No| PixelCoords["pixel_coords: Tensor"]
    
    CausalFix --> ClampCoords["clamp(min=0)"]
    ClampCoords --> PixelCoords
    
    subgraph "Scale Factor Calculation"
        CVAEScale["CausalVideoAutoencoder:<br/>spatial_downscale_factor,<br/>temporal_downscale_factor"]
        VAEScale["VideoAutoencoder:<br/>patch_size_t * 2^down_blocks"]
        KLScale["AutoencoderKL:<br/>patch_size * 2^down_blocks"]
    end
```

**Sources:** [ltx_video/models/autoencoders/vae_encode.py:190-225]()

## Integration with Pipeline

The VAE encoding and patchification system integrates seamlessly with the transformer pipeline:

| Stage | Input | Process | Output |
|-------|-------|---------|---------|
| **Encoding** | Raw media `[b, c, f, h, w]` | `vae_encode()` | Latents `[b, c', f', h', w']` |
| **Patchification** | Latents `[b, c', f', h', w']` | `patchify()` | Patches `[b, num_patches, patch_dim]` |
| **Transformer** | Patches `[b, num_patches, patch_dim]` | `Transformer3DModel` | Processed patches |
| **Unpatchification** | Processed patches | `unpatchify()` | Latents `[b, c', f', h', w']` |
| **Decoding** | Latents `[b, c', f', h', w']` | `vae_decode()` | Output media `[b, c, f, h, w]` |

This system enables efficient processing of high-resolution videos by working in compressed latent space and organizing data into transformer-friendly patch sequences.

**Sources:** [ltx_video/models/autoencoders/vae_encode.py](), [ltx_video/models/transformers/symmetric_patchifier.py]()

---

# Page: Development and Extension

# Development and Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)

</details>



This document provides information for developers looking to extend or contribute to the LTX-Video system. It covers the codebase structure, extension mechanisms, testing procedures, and contribution guidelines. For usage information, please refer to the [Usage Guide](#3), and for a technical overview of the architecture, see [Architecture](#2).

## Package Structure and Organization

The LTX-Video system is organized as a Python package with clearly defined modules and entry points.

### Core Package Structure

```mermaid
graph TB
    subgraph "ltx-video Package"
        pyproject[pyproject.toml] --> ltx_video[ltx_video/]
        pyproject --> inference[inference.py]
        pyproject --> tests[tests/]
        
        ltx_video --> models[models/]
        ltx_video --> pipeline[pipeline.py]
        ltx_video --> common[common/]
        ltx_video --> configs[configs/]
        
        models --> transformer[transformer_3d.py]
        models --> autoencoders[autoencoders/]
        models --> transformers[transformers/]
        models --> attention[attention.py]
        models --> schedulers[schedulers/]
        
        autoencoders --> causal_vae[causal_video_autoencoder.py]
        transformers --> transformer3d[transformer_3d_model.py]
        schedulers --> rectified_flow[rectified_flow.py]
        
        common --> image_processor[image_processor.py]
        common --> patchifier[patchifier.py]
        
        configs --> yaml_configs[*.yaml]
    end
```

### Key Code Entities and Their Locations

| Component | Class/Function | File Path |
|-----------|---------------|-----------|
| Main Pipeline | `LTXVideoPipeline` | `ltx_video/pipeline.py` |
| Multi-Scale Pipeline | `LTXMultiScalePipeline` | `ltx_video/pipeline.py` |
| 3D Transformer | `Transformer3DModel` | `ltx_video/models/transformers/transformer_3d_model.py` |
| Video Autoencoder | `CausalVideoAutoencoder` | `ltx_video/models/autoencoders/causal_video_autoencoder.py` |
| Flow Scheduler | `RectifiedFlowScheduler` | `ltx_video/models/schedulers/rectified_flow.py` |
| Patchifier | `SymmetricPatchifier` | `ltx_video/common/patchifier.py` |
| Inference Entry | `infer()` | `inference.py` |

Sources: [pyproject.toml:5-6](), [pyproject.toml:38-42]()

## Extension Points and Development APIs

The LTX-Video system provides several extension points through its modular architecture and standardized interfaces.

### Core Extension Architecture

```mermaid
flowchart TB
    subgraph "Core Components"
        LTXVideoPipeline[LTXVideoPipeline]
        LTXMultiScalePipeline[LTXMultiScalePipeline]
        Transformer3DModel[Transformer3DModel]
        CausalVideoAutoencoder[CausalVideoAutoencoder]
        RectifiedFlowScheduler[RectifiedFlowScheduler]
    end
    
    subgraph "Extension Interfaces"
        CustomTransformer["Custom Transformer3DModel"]
        CustomVAE["Custom VAE"]
        CustomScheduler["Custom Scheduler"]
        CustomPipeline["Custom Pipeline"]
        PipelineExtensions["Pipeline Extensions"]
    end
    
    subgraph "Integration Points"
        diffusers_api["diffusers.DiffusionPipeline"]
        comfyui_nodes["ComfyUI Nodes"]
        huggingface_hub["huggingface_hub"]
        torch_compile["torch.compile"]
    end
    
    Transformer3DModel --> CustomTransformer
    CausalVideoAutoencoder --> CustomVAE
    RectifiedFlowScheduler --> CustomScheduler
    LTXVideoPipeline --> CustomPipeline
    LTXMultiScalePipeline --> PipelineExtensions
    
    CustomPipeline --> diffusers_api
    CustomPipeline --> comfyui_nodes
    LTXVideoPipeline --> huggingface_hub
    Transformer3DModel --> torch_compile
```

### Extensible Component Interfaces

| Component | Base Class | Extension Method | Key Methods |
|-----------|------------|------------------|-------------|
| Transformer Model | `Transformer3DModel` | Subclass and override | `forward()`, `_set_attention_slice()` |
| VAE | `CausalVideoAutoencoder` | Subclass and override | `encode()`, `decode()` |
| Scheduler | `RectifiedFlowScheduler` | Subclass and override | `step()`, `set_timesteps()` |
| Pipeline | `LTXVideoPipeline` | Subclass and override | `__call__()`, `_encode_prompt()` |
| Attention | `AttnProcessor2_0` | Custom processor | `__call__()` |

### Integration Options

LTX-Video can be integrated with other frameworks through standardized interfaces:

| Integration | Description | Features |
|-------------|-------------|----------|
| [ComfyUI Integration](https://github.com/Lightricks/ComfyUI-LTXVideo/) | Nodes for the ComfyUI workflow editor | Visual workflow creation, node-based interface |
| [ComfyUI-LTXTricks](https://github.com/logtd/ComfyUI-LTXTricks) | Additional advanced nodes | RF-Inversion, RF-Edit, FlowEdit, I+V2V workflows |
| [Diffusers Integration](https://huggingface.co/docs/diffusers/main/en/api/pipelines/ltx_video) | Pipeline for the Diffusers library | Standard API, 8-bit model support |

Sources: [README.md:169-175](), [README.md:207-219]()

### Training and Fine-tuning

The system supports various approaches for training and fine-tuning LTX-Video models:

1. **Diffusers LoRA Training**: Fine-tune the model using Low-Rank Adaptation
   - Implemented in the Diffusers library
   - Training script available in [finetrainers](https://github.com/a-r-r-o-w/finetrainers)

2. **Diffusion-Pipe**: An experimental framework with pipeline parallelism
   - Enables training across multiple GPUs
   - Supports checkpointing and resumption
   - Pre-caches latents and text embeddings for efficiency

Sources: [README.md:252-267]()

### Community Extensions

Several community-developed extensions enhance LTX-Video's capabilities:

1. **LTX-VideoQ8**: 8-bit optimized version for faster performance
   - Up to 3x speed-up with no accuracy loss
   - Lower VRAM requirements
   - Available through Diffusers integration

2. **TeaCache for LTX-Video**: Training-free caching approach
   - Accelerates inference by up to 2x
   - Adjustable trade-offs between speed and quality
   - Works with existing models without retraining

Sources: [README.md:221-243]()

## Development Environment Setup

Setting up a proper development environment is the first step for contributing to LTX-Video.

### Package Dependencies and Requirements

The package dependencies are defined in `pyproject.toml` with specific version constraints:

```mermaid
graph TB
    subgraph "Core Dependencies"
        torch["torch>=2.1.0"]
        diffusers["diffusers>=0.28.2"]
        transformers["transformers>=4.47.2,<4.52.0"]
        sentencepiece["sentencepiece>=0.1.96"]
        huggingface_hub["huggingface-hub~=0.30"]
        einops["einops"]
        timm["timm"]
    end
    
    subgraph "Optional Dependencies"
        inference_deps["inference dependencies"]
        test_deps["test dependencies"]
    end
    
    subgraph "Development Tools"
        pytest["pytest"]
        imageio["imageio[ffmpeg]"]
        av["av"]
        torchvision["torchvision"]
    end
    
    inference_deps --> imageio
    inference_deps --> av
    inference_deps --> torchvision
    test_deps --> pytest
```

### Installation Process

1. **Prerequisites**: Python >= 3.10 as specified in `pyproject.toml`

2. **Clone and setup**:
   ```bash
   git clone https://github.com/Lightricks/LTX-Video.git
   cd LTX-Video
   python -m venv env
   source env/bin/activate  # On Windows: env\Scripts\activate
   ```

3. **Install with development dependencies**:
   ```bash
   # Install package in editable mode with optional dependencies
   pip install -e .[inference,test]
   ```

4. **Verify installation**:
   ```python
   import ltx_video
   from ltx_video.pipeline import LTXVideoPipeline
   ```

### Package Configuration Details

The package is configured with the following metadata:

| Property | Value | Location |
|----------|-------|----------|
| Package name | `ltx-video` | [pyproject.toml:6]() |
| Version | `0.1.2` | [pyproject.toml:7]() |
| Python requirement | `>=3.10` | [pyproject.toml:12]() |
| Package data | `configs/*.yaml` | [pyproject.toml:42]() |
| Package discovery | `ltx_video*` | [pyproject.toml:39]() |

Sources: [pyproject.toml:5-26](), [pyproject.toml:28-36](), [pyproject.toml:38-42]()

## Testing Framework and Development Workflow

The LTX-Video testing framework uses `pytest` for comprehensive validation of system components.

### Test Structure and Organization

```mermaid
graph TB
    subgraph "Test Framework"
        pytest_config["pytest configuration"]
        conftest["conftest.py"]
        test_files["test_*.py files"]
    end
    
    subgraph "Test Categories"
        unit_tests["Unit Tests"]
        integration_tests["Integration Tests"]
        pipeline_tests["Pipeline Tests"]
        model_tests["Model Tests"]
    end
    
    subgraph "Test Targets"
        test_inference["test_inference.py"]
        test_pipeline["test_pipeline.py"]
        test_transformer["test_transformer.py"]
        test_vae["test_vae.py"]
        test_scheduler["test_scheduler.py"]
        test_configs["test_configs.py"]
    end
    
    pytest_config --> conftest
    conftest --> test_files
    test_files --> unit_tests
    test_files --> integration_tests
    
    unit_tests --> test_transformer
    unit_tests --> test_vae
    unit_tests --> test_scheduler
    
    integration_tests --> test_pipeline
    integration_tests --> test_inference
    integration_tests --> test_configs
```

### Test Dependency Management

The testing dependencies are managed through `pyproject.toml`:

```toml
[project.optional-dependencies]
test = [
    "pytest",
]
```

### Running Tests

Execute tests using pytest with various options:

```bash
# Install test dependencies
pip install -e .[test]

# Run all tests
pytest

# Run specific test categories
pytest tests/unit/
pytest tests/integration/

# Run with coverage and verbose output
pytest -v --cov=ltx_video

# Run specific test file
pytest tests/test_pipeline.py

# Run specific test function
pytest tests/test_pipeline.py::test_ltx_video_pipeline
```

### Test Development Guidelines

When contributing new features:

1. **Unit Tests**: Test individual classes like `Transformer3DModel`, `CausalVideoAutoencoder`
2. **Integration Tests**: Test component interactions within `LTXVideoPipeline`
3. **End-to-End Tests**: Test complete workflows through `inference.py`
4. **Configuration Tests**: Validate YAML configs and pipeline configurations

Sources: [pyproject.toml:34-36]()

## Contributing to LTX-Video

Contributions to LTX-Video are welcome from the community. This section outlines the development workflow and contribution standards.

### Development Workflow

```mermaid
flowchart LR
    subgraph "Development Process"
        fork["Fork Repository"]
        clone["Clone Locally"]
        branch["Create Feature Branch"]
        develop["Develop Changes"]
        test["Run Tests"]
        commit["Commit Changes"]
        push["Push Branch"]
        pr["Create Pull Request"]
    end
    
    subgraph "Quality Checks"
        lint["Code Linting"]
        format["Code Formatting"]
        type_check["Type Checking"]
        test_coverage["Test Coverage"]
    end
    
    fork --> clone
    clone --> branch
    branch --> develop
    develop --> test
    test --> commit
    commit --> push
    push --> pr
    
    develop --> lint
    develop --> format
    develop --> type_check
    test --> test_coverage
```

### Code Standards and Quality

The project maintains code quality through:

1. **Python Standards**: Follow PEP 8 naming conventions and structure
2. **Documentation**: Include comprehensive docstrings for all public APIs
3. **Type Hints**: Use type hints for function signatures and class attributes
4. **Testing**: Maintain test coverage for new features and bug fixes

### Contribution Areas

| Area | Description | Key Files |
|------|-------------|-----------|
| Core Models | Extend `Transformer3DModel`, `CausalVideoAutoencoder` | `ltx_video/models/` |
| Pipeline Logic | Enhance `LTXVideoPipeline`, `LTXMultiScalePipeline` | `ltx_video/pipeline.py` |
| Schedulers | Improve `RectifiedFlowScheduler` | `ltx_video/models/schedulers/` |
| Attention Mechanisms | Optimize attention processors | `ltx_video/models/attention.py` |
| Configuration | Add new pipeline configs | `ltx_video/configs/` |
| Testing | Expand test coverage | `tests/` |

### Pull Request Guidelines

When submitting a pull request:

1. **Clear Description**: Explain the problem being solved and the approach
2. **Test Coverage**: Include tests for new functionality
3. **Documentation**: Update relevant documentation and docstrings
4. **Backward Compatibility**: Ensure existing APIs continue to work
5. **Performance**: Consider performance implications of changes

Sources: [pyproject.toml:5-42]()

## Advanced Development Techniques

For developers looking to extend LTX-Video's capabilities, several advanced techniques and customization points are available.

### Custom Model Implementation

To create custom models that integrate with the LTX-Video pipeline:

```mermaid
graph TB
    subgraph "Custom Model Development"
        BaseModel["Base Model Classes"]
        CustomImpl["Custom Implementation"]
        Integration["Pipeline Integration"]
    end
    
    subgraph "Implementation Steps"
        inherit["Inherit Base Class"]
        override["Override Methods"]
        register["Register with Pipeline"]
        test["Test Integration"]
    end
    
    subgraph "Key Classes to Extend"
        Transformer3DModel["Transformer3DModel"]
        CausalVideoAutoencoder["CausalVideoAutoencoder"]
        RectifiedFlowScheduler["RectifiedFlowScheduler"]
        AttnProcessor2_0["AttnProcessor2_0"]
    end
    
    BaseModel --> inherit
    inherit --> override
    override --> register
    register --> test
    
    Transformer3DModel --> CustomImpl
    CausalVideoAutoencoder --> CustomImpl
    RectifiedFlowScheduler --> CustomImpl
    AttnProcessor2_0 --> CustomImpl
```

### Pipeline Customization Patterns

Common patterns for extending pipeline functionality:

| Pattern | Implementation | Use Case |
|---------|---------------|----------|
| **Custom Scheduler** | Extend `RectifiedFlowScheduler` | Alternative denoising strategies |
| **Custom VAE** | Extend `CausalVideoAutoencoder` | Different compression ratios |
| **Custom Transformer** | Extend `Transformer3DModel` | Novel attention mechanisms |
| **Custom Pipeline** | Extend `LTXVideoPipeline` | New conditioning methods |
| **Custom Attention** | Implement `AttnProcessor2_0` | Optimized attention patterns |

### Performance Optimization Strategies

Advanced techniques for optimizing LTX-Video performance:

1. **Model Quantization**: 8-bit and 16-bit precision optimization
2. **Attention Optimization**: Custom attention processors for specific hardware
3. **Memory Management**: Efficient VAE encoding/decoding strategies
4. **Compilation**: `torch.compile` integration for JIT optimization
5. **Caching**: Implement caching strategies for repeated operations

Sources: [pyproject.toml:18-26]()

## Conclusion

This document provides an overview of the development and extension capabilities of LTX-Video. By understanding the architecture, code structure, and extension points, developers can effectively contribute to or extend the functionality of LTX-Video.

For more detailed information about the system architecture, refer to the [Architecture](#2) wiki page, and for advanced usage scenarios, see the [Advanced Topics](#4) wiki page.

---

# Page: Code Structure

# Code Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [pyproject.toml](pyproject.toml)

</details>



This document provides an overview of the LTX-Video codebase organization, package structure, and key modules. It serves as a guide for developers who need to understand how the code is organized and where to find specific components.

For information about using the system, see [Quick Start Guide](#1.2) and [Usage Guide](#3). For testing and quality assurance details, see [Testing](#5.2) and [Code Quality and CI](#5.3).

## Package Structure Overview

The LTX-Video system is organized as a Python package with a clear hierarchical structure that separates core functionality, model components, and supporting utilities.

### Top-Level Package Organization

```mermaid
graph TB
    subgraph "ltx_video/"
        PipelineModule["pipelines/"]
        ModelsModule["models/"]
        SchedulersModule["schedulers/"]
        ConfigsModule["configs/"]
        UtilsModule["utils/"]
        InitFile["__init__.py"]
    end
    
    subgraph "Root Directory"
        ProjectConfig["pyproject.toml"]
        InferenceScript["inference.py"]
        TestsDir["tests/"]
        GitIgnore[".gitignore"]
    end
    
    subgraph "Pipeline Components"
        LTXVideoPipeline["ltx_video_pipeline.py"]
        LTXMultiScalePipeline["ltx_multiscale_pipeline.py"]
        PipelineConfigs["pipeline_configs.py"]
    end
    
    subgraph "Model Components"
        Transformer3D["transformer_3d.py"]
        VAEModel["vae.py"]
        AttentionLayers["attention.py"]
        Patchifier["patchifier.py"]
    end
    
    PipelineModule --> LTXVideoPipeline
    PipelineModule --> LTXMultiScalePipeline
    PipelineModule --> PipelineConfigs
    
    ModelsModule --> Transformer3D
    ModelsModule --> VAEModel
    ModelsModule --> AttentionLayers
    ModelsModule --> Patchifier
    
    ProjectConfig --> ltx_video
    InferenceScript --> ltx_video
    TestsDir --> ltx_video
```

**Sources:** [pyproject.toml:5-6](), [pyproject.toml:38-42]()

### Package Definition and Dependencies

The package is defined in `pyproject.toml` with the following key characteristics:

| Component | Value |
|-----------|--------|
| Package Name | `ltx-video` |
| Python Package | `ltx_video` |
| Version | `0.1.2` |
| Python Requirement | `>=3.10` |
| Core Dependencies | `torch`, `diffusers`, `transformers`, `huggingface-hub` |
| Optional Dependencies | `inference`, `test` |

**Sources:** [pyproject.toml:5-26](), [pyproject.toml:28-36]()

## Core Module Organization

The codebase is organized into distinct modules that correspond to the major system components identified in the architecture diagrams.

### Pipeline Module Structure

```mermaid
graph TB
    subgraph "ltx_video.pipelines"
        BasePipeline["base_pipeline.py"]
        LTXVideoPipeline["ltx_video_pipeline.py"]
        LTXMultiScalePipeline["ltx_multiscale_pipeline.py"]
        PipelineConfigs["pipeline_configs.py"]
        PipelineUtils["pipeline_utils.py"]
    end
    
    subgraph "Pipeline Classes"
        LTXVideoPipelineClass["LTXVideoPipeline"]
        LTXMultiScalePipelineClass["LTXMultiScalePipeline"]
        InferenceConfigClass["InferenceConfig"]
        PipelineConfigClass["PipelineConfig"]
    end
    
    subgraph "Configuration Integration"
        YAMLConfigs["*.yaml configs"]
        ConfigLoader["config_loader.py"]
    end
    
    LTXVideoPipeline --> LTXVideoPipelineClass
    LTXMultiScalePipeline --> LTXMultiScalePipelineClass
    PipelineConfigs --> InferenceConfigClass
    PipelineConfigs --> PipelineConfigClass
    
    YAMLConfigs --> ConfigLoader
    ConfigLoader --> PipelineConfigs
```

**Sources:** [pyproject.toml:42]()

### Model Components Structure

```mermaid
graph TB
    subgraph "ltx_video.models"
        TransformerModule["transformer_3d/"]
        VAEModule["vae/"]
        AttentionModule["attention/"]
        PatchifierModule["patchifier/"]
        ModelUtils["model_utils.py"]
    end
    
    subgraph "Transformer Components"
        Transformer3DModel["Transformer3DModel"]
        BasicTransformerBlock["BasicTransformerBlock"]
        TransformerUtils["transformer_utils.py"]
    end
    
    subgraph "VAE Components"
        CausalVideoAutoencoder["CausalVideoAutoencoder"]
        VAEEncoder["Encoder"]
        VAEDecoder["Decoder"]
        ResnetBlock3D["ResnetBlock3D"]
    end
    
    subgraph "Attention Components"
        AttnProcessor2_0["AttnProcessor2_0"]
        AttentionSkip["AttentionSkip"]
        AttentionValues["AttentionValues"]
        SkipLayerStrategy["SkipLayerStrategy"]
    end
    
    TransformerModule --> Transformer3DModel
    TransformerModule --> BasicTransformerBlock
    VAEModule --> CausalVideoAutoencoder
    VAEModule --> VAEEncoder
    VAEModule --> VAEDecoder
    AttentionModule --> AttnProcessor2_0
    AttentionModule --> AttentionSkip
    PatchifierModule --> SymmetricPatchifier
```

**Sources:** System architecture diagrams (inferred from component relationships)

## Key Components and Their Locations

The following table maps major system components to their expected locations in the codebase:

| Component | Module Path | Primary Classes |
|-----------|-------------|-----------------|
| Video Generation Pipeline | `ltx_video.pipelines.ltx_video_pipeline` | `LTXVideoPipeline` |
| Multi-Scale Pipeline | `ltx_video.pipelines.ltx_multiscale_pipeline` | `LTXMultiScalePipeline` |
| 3D Transformer | `ltx_video.models.transformer_3d` | `Transformer3DModel` |
| Video Autoencoder | `ltx_video.models.vae` | `CausalVideoAutoencoder` |
| Attention Mechanisms | `ltx_video.models.attention` | `AttnProcessor2_0`, `AttentionSkip` |
| Patchification | `ltx_video.models.patchifier` | `SymmetricPatchifier` |
| Schedulers | `ltx_video.schedulers` | `RectifiedFlowScheduler` |
| Configuration Management | `ltx_video.configs` | Configuration loading utilities |
| Utilities | `ltx_video.utils` | Helper functions and utilities |

### Entry Points and User Interfaces

```mermaid
graph LR
    subgraph "User Entry Points"
        CLIInterface["inference.py"]
        PythonAPI["ltx_video.infer()"]
        ComfyUINodes["comfyui_nodes/"]
        DiffusersIntegration["diffusers_integration/"]
    end
    
    subgraph "Core Pipeline Access"
        PipelineFactory["pipeline_factory.py"]
        ConfigLoader["config_loader.py"]
        ModelLoader["model_loader.py"]
    end
    
    subgraph "Pipeline Implementations"
        LTXVideoPipeline["LTXVideoPipeline"]
        LTXMultiScalePipeline["LTXMultiScalePipeline"]
    end
    
    CLIInterface --> PipelineFactory
    PythonAPI --> PipelineFactory
    ComfyUINodes --> PipelineFactory
    DiffusersIntegration --> PipelineFactory
    
    PipelineFactory --> ConfigLoader
    PipelineFactory --> ModelLoader
    ConfigLoader --> LTXVideoPipeline
    ModelLoader --> LTXVideoPipeline
    ConfigLoader --> LTXMultiScalePipeline
    ModelLoader --> LTXMultiScalePipeline
```

**Sources:** System architecture diagrams, [pyproject.toml:29-32]()

## Configuration and Resource Management

The system uses a structured approach to configuration and resource management that supports both development and production use cases.

### Configuration System Structure

```mermaid
graph TB
    subgraph "Configuration Sources"
        YAMLFiles["configs/*.yaml"]
        ProjectConfig["pyproject.toml"]
        EnvironmentVars["Environment Variables"]
    end
    
    subgraph "Configuration Classes"
        InferenceConfig["InferenceConfig"]
        PipelineConfig["PipelineConfig"]
        ModelConfig["ModelConfig"]
        SchedulerConfig["SchedulerConfig"]
    end
    
    subgraph "Configuration Loading"
        ConfigLoader["ConfigLoader"]
        ConfigValidator["ConfigValidator"]
        ConfigDefaults["default_configs.py"]
    end
    
    subgraph "Model Variants"
        DevModel["ltxv-13b-dev"]
        DistilledModel["ltxv-13b-distilled"]
        SmallModel["ltxv-2b"]
        QuantizedModel["fp8_quantized"]
    end
    
    YAMLFiles --> ConfigLoader
    ProjectConfig --> ConfigLoader
    EnvironmentVars --> ConfigLoader
    
    ConfigLoader --> ConfigValidator
    ConfigValidator --> InferenceConfig
    ConfigValidator --> PipelineConfig
    ConfigValidator --> ModelConfig
    
    InferenceConfig --> DevModel
    InferenceConfig --> DistilledModel
    InferenceConfig --> SmallModel
    InferenceConfig --> QuantizedModel
```

**Sources:** [pyproject.toml:42]()

### Resource Management

The system manages various types of resources with specific organizational patterns:

| Resource Type | Location | Management |
|---------------|----------|------------|
| YAML Configurations | `ltx_video/configs/` | Package data inclusion |
| Model Checkpoints | External (HuggingFace Hub) | Dynamic loading |
| Test Assets | `tests/` with Git LFS | Version controlled |
| Output Files | `outputs/` (ignored) | Runtime generation |
| Temporary Files | System temp | Automatic cleanup |

**Sources:** [pyproject.toml:41-42](), [.gitignore:165-168]()

## Development Infrastructure

The development infrastructure is designed to support collaborative development, testing, and continuous integration.

### Development Dependencies and Tools

```mermaid
graph TB
    subgraph "Core Dependencies"
        PyTorch["torch>=2.1.0"]
        Diffusers["diffusers>=0.28.2"]
        Transformers["transformers>=4.47.2"]
        HuggingFaceHub["huggingface-hub~=0.30"]
    end
    
    subgraph "Optional Dependencies"
        InferenceDeps["inference group"]
        TestDeps["test group"]
        ImageIO["imageio[ffmpeg]"]
        PyTest["pytest"]
    end
    
    subgraph "Development Tools"
        GitIgnore[".gitignore"]
        SetupTools["setuptools build system"]
        PackageData["YAML config inclusion"]
    end
    
    subgraph "Testing Framework"
        TestDirectory["tests/"]
        TestFixtures["conftest.py"]
        TestAssets["Git LFS assets"]
    end
    
    PyTorch --> ltx_video
    Diffusers --> ltx_video
    Transformers --> ltx_video
    HuggingFaceHub --> ltx_video
    
    InferenceDeps --> ImageIO
    TestDeps --> PyTest
    
    TestDirectory --> TestFixtures
    TestFixtures --> TestAssets
```

**Sources:** [pyproject.toml:18-36](), [.gitignore:164-168]()

### File Organization Standards

The codebase follows Python packaging best practices with the following organizational principles:

- **Module Separation**: Each major component has its own module directory
- **Configuration Management**: YAML files are included as package data
- **Test Organization**: Tests mirror the main package structure
- **Dependency Management**: Clear separation between core and optional dependencies
- **Build System**: Modern setuptools-based build configuration
- **Version Control**: Comprehensive gitignore with specific exclusions for outputs

**Sources:** [pyproject.toml:1-43](), [.gitignore:1-168]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/conftest.py](tests/conftest.py)
- [tests/test_configs.py](tests/test_configs.py)
- [tests/test_inference.py](tests/test_inference.py)
- [tests/test_scheduler.py](tests/test_scheduler.py)
- [tests/test_vae.py](tests/test_vae.py)

</details>



This document provides a comprehensive guide to the testing infrastructure in the LTX-Video codebase. It covers how to run existing tests, configure test parameters, and write new tests for the system. For information about contributing to the project, see [5.3](#5.3).

## Test Architecture Overview

The LTX-Video testing framework is built using pytest and provides comprehensive testing of video generation components. Tests verify that core components work correctly under various input conditions and configuration settings.

### Test Framework Structure

```mermaid
flowchart TD
    A["pytest Test Runner"] --> B["conftest.py\nFixtures & Configuration"]
    B --> C["Test Modules"]
    
    subgraph "Test Modules"
        D["test_inference.py\nPipeline & Integration Tests"]
        E["test_vae.py\nCausalVideoAutoencoder Tests"]
        F["test_scheduler.py\nRectifiedFlowScheduler Tests"]
        G["test_configs.py\nConfiguration Tests"]
    end
    
    subgraph "Test Fixtures"
        H["synthetic_ckpt_path"]
        I["video_autoencoder"]
        J["transformer_config"]
        K["num_latent_channels"]
    end
    
    subgraph "Test Resources"
        L["tests/utils/woman.jpeg"]
        M["tests/utils/woman.mp4"]
        N["Generated Synthetic Models"]
    end
    
    B --> H
    B --> I
    B --> J
    B --> K
    
    H --> N
    I --> N
    L --> D
    M --> D
    
    C --> O["LTX-Video Components"]
    
    subgraph "LTX-Video Components"
        P["ltx_video.inference"]
        Q["CausalVideoAutoencoder"]
        R["RectifiedFlowScheduler"]
        S["Transformer3DModel"]
    end
```

Sources: [tests/conftest.py:1-98](), [tests/test_inference.py:1-225](), [tests/test_vae.py:1-86](), [tests/test_scheduler.py:1-97](), [tests/test_configs.py:1-31]()

## Test Configuration

The testing framework uses pytest fixtures to provide test resources and configuration. The system creates synthetic models for testing to avoid dependencies on large model files.

### Core Test Fixtures

The testing framework provides several key fixtures for model components:

| Fixture | Description | Purpose |
|---------|-------------|---------|
| `num_latent_channels` | Number of latent channels (16) | Configures VAE and transformer dimensions |
| `video_autoencoder` | `CausalVideoAutoencoder` instance | Provides VAE for encoding/decoding tests |
| `transformer_config` | Transformer configuration dict | Defines `Transformer3DModel` parameters |
| `synthetic_ckpt_path` | Path to synthetic checkpoint | Creates complete model checkpoint for testing |

### Test Fixture Architecture

```mermaid
flowchart TD
    A["num_latent_channels"] --> B["video_autoencoder"]
    A --> C["transformer_config"]
    B --> D["synthetic_ckpt_path"]
    C --> D
    C --> E["Transformer3DModel"]
    
    subgraph "Synthetic Checkpoint Generation"
        D --> F["transformer state_dict"]
        D --> G["vae state_dict"]
        D --> H["per-channel statistics"]
        D --> I["config metadata"]
    end
    
    subgraph "Model Components"
        B --> J["CausalVideoAutoencoder"]
        E --> K["BasicTransformerBlock"]
        J --> L["Encoder/Decoder blocks"]
    end
    
    subgraph "Test Resources"
        M["input_image_path fixture"]
        N["input_video_path fixture"]
        M --> O["tests/utils/woman.jpeg"]
        N --> P["tests/utils/woman.mp4"]
    end
```

Sources: [tests/conftest.py:20-98]()

### Synthetic Model Generation

The `synthetic_ckpt_path` fixture creates a complete synthetic checkpoint by:

1. Creating a `CausalVideoAutoencoder` with demo configuration
2. Generating a `Transformer3DModel` from the transformer config
3. Combining state dictionaries with proper prefixes
4. Adding per-channel statistics for VAE normalization
5. Saving as a `.safetensors` file with metadata

This approach allows tests to run without requiring large model downloads while maintaining realistic model structure.

Sources: [tests/conftest.py:66-98]()

## Running Tests

### Basic Test Execution

To run all tests with default synthetic models:

```bash
pytest tests/
```

### Running Specific Test Modules

To run tests for specific components:

```bash
# Run inference tests
pytest tests/test_inference.py

# Run VAE tests
pytest tests/test_vae.py

# Run scheduler tests
pytest tests/test_scheduler.py

# Run configuration tests (marked as slow)
pytest tests/test_configs.py -m slow
```

### Running Specific Test Functions

To run individual test functions:

```bash
# Test specific conditioning modes
pytest tests/test_inference.py::test_condition_modes

# Test VAE encode/decode
pytest tests/test_vae.py::test_encode_decode_shape

# Test scheduler behavior
pytest tests/test_scheduler.py::test_scheduler_default_behavior
```

### Test Execution with Parameters

Tests support parameterization for different configurations:

```bash
# Run conditioning tests with specific mode
pytest tests/test_inference.py::test_condition_modes -k "first-frame"

# Run scheduler tests with specific sampler
pytest tests/test_scheduler.py::test_scheduler_default_behavior -k "LinearQuadratic"
```

Sources: [tests/test_inference.py:61-91](), [tests/test_vae.py:48-86](), [tests/test_scheduler.py:17-97](), [tests/test_configs.py:14-31]()

## Test Coverage

### Inference Testing

The `test_inference.py` module provides comprehensive testing of the inference pipeline with different conditioning modes and configurations:

#### Conditioning Mode Tests

```mermaid
flowchart TD
    A["test_condition_modes"] --> B{"Conditioning Mode"}
    B -->|"unconditional"| C["No conditioning media\nStandard text-to-video"]
    B -->|"first-frame"| D["Image conditioning\nat frame 0"]
    B -->|"first-sequence"| E["Video conditioning\nat frame 0"]
    B -->|"sequence-and-frame"| F["Video at frame 16\nImage at frame 43"]
    
    G["test_vid2vid"] --> H["Video-to-video\nwith input_media_path"]
    
    I["test_pipeline_on_batch"] --> J["Batch processing\nwith multiple prompts"]
    
    K["test_prompt_enhancement"] --> L["Enhancement enabled\nvs disabled"]
```

Sources: [tests/test_inference.py:61-91](), [tests/test_inference.py:93-104](), [tests/test_inference.py:106-159](), [tests/test_inference.py:161-225]()

#### Video-to-Video Processing

The `test_vid2vid` function tests video-to-video generation by:

1. Setting `input_media_path` to an existing video
2. Using `skip_initial_inference_steps` to partially denoise
3. Verifying the pipeline processes the input video correctly

Sources: [tests/test_inference.py:93-104]()

#### Batch Processing Verification

The `test_pipeline_on_batch` function ensures batch processing consistency:

1. Creates `LTXVideoPipeline` with synthetic checkpoint
2. Processes batches with identical and different prompts
3. Verifies identical prompts produce identical outputs
4. Uses deterministic seeding for reproducible results

Sources: [tests/test_inference.py:106-159]()

### VAE Component Testing

The `test_vae.py` module tests the `CausalVideoAutoencoder` functionality:

#### VAE Test Coverage

```mermaid
flowchart TD
    A["test_encode_decode_shape"] --> B["Verify latent dimensions\nMatch expected shape"]
    C["test_temporal_causality"] --> D["Single frame encoding\nmatches full sequence"]
    C --> E["Partial sequence encoding\nmatches full sequence"]
    F["test_downscale_factors"] --> G["Spatial downscaling"]
    F --> H["Temporal downscaling"]
    F --> I["Combined downscaling"]
    
    subgraph "Downscale Factor Tests"
        J["compress_space_res: 1x2"]
        K["compress_time_res: 2x1"]
        L["compress_all_res: 2x2"]
    end
    
    G --> J
    H --> K
    I --> L
```

Sources: [tests/test_vae.py:8-30](), [tests/test_vae.py:32-46](), [tests/test_vae.py:48-86]()

### Scheduler Testing

The `test_scheduler.py` module tests the `RectifiedFlowScheduler` with different sampling strategies:

#### Scheduler Test Matrix

| Test Function | Sampler Types | Test Scenario |
|---------------|---------------|---------------|
| `test_scheduler_default_behavior` | LinearQuadratic, Uniform | Single timestep per batch |
| `test_scheduler_per_token` | LinearQuadratic, Uniform | Per-token timesteps with zeros |
| `test_scheduler_t_not_in_list` | LinearQuadratic, Uniform | Custom timesteps not in schedule |

Each test verifies the denoising equation: `denoised = latents - dt * noise_pred`

Sources: [tests/test_scheduler.py:17-38](), [tests/test_scheduler.py:40-68](), [tests/test_scheduler.py:70-97]()

### Configuration Testing

The `test_configs.py` module tests all YAML configuration files:

1. Iterates through all `.yaml` files in `configs/` directory
2. Skips FP8 configurations (hardware-specific)
3. Runs inference with each configuration
4. Verifies successful execution with standard parameters

Sources: [tests/test_configs.py:14-31]()

## Writing New Tests

When writing new tests for LTX-Video, follow these guidelines:

### Test Structure

1. Use the `test_paths` fixture to access test resources
2. Keep inference steps minimal (1-2 steps) to reduce test execution time
3. Use parameterization for testing multiple configurations
4. Seed random generators for reproducible results

### Common Testing Patterns

#### Device Selection

Use the `get_device` function to select an appropriate device:

```python
def get_device():
    if torch.cuda.is_available():
        return "cuda"
    elif torch.backends.mps.is_available():
        return "mps"
    return "cpu"
```

#### Seeding for Reproducibility

Use the `seed_everething` function to ensure test reproducibility:

```python
def seed_everething(seed: int):
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed(seed)
    if torch.backends.mps.is_available():
        torch.mps.manual_seed(seed)
```

Sources: [tests/test_inference.py:76-90]()

### Testing Specific Components

#### Testing Conditional Generation

To test different conditioning modes, use the parameterization approach from `test_infer_runs_on_real_path`:

```python
@pytest.mark.parametrize(
    "conditioning_test_mode",
    ["unconditional", "first-frame", "first-sequence", "sequence-and-frame"],
    ids=lambda x: f"conditioning_test_mode={x}",
)
def test_your_function(test_paths, conditioning_test_mode):
    # Setup conditioning based on mode
    # Run test with chosen conditioning
```

Sources: [tests/test_inference.py:13-69]()

## Test Data

### Default Test Resources

The testing framework includes several default resources:

1. Sample image: `tests/utils/woman.jpeg`
2. Sample video: `tests/utils/woman.mp4`

### Adding New Test Data

To add new test data:

1. Place files in the `tests/utils/` directory
2. Update the command-line options in `conftest.py` if needed
3. Use the new resources in test functions through the `test_paths` fixture

When adding large media files, consider whether they should be included in the repository or downloaded during test setup.

Sources: [tests/conftest.py:64-74]()

## Integration with CI/CD

The test suite is designed to be run in continuous integration environments. When running in CI:

1. Use smaller models or quantized versions to reduce memory requirements
2. Configure appropriate timeout values for model loading and inference
3. Consider using a subset of tests for faster CI runs

For local development, all tests can be run with full-size models and resources.

---

# Page: Code Quality and CI

# Code Quality and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/workflows/pylint.yml](.github/workflows/pylint.yml)

</details>



This page documents the code quality tools, CI/CD processes, and contribution guidelines for the LTX-Video project. For information about the code organization and key modules, see [Code Structure](#5.1). For details on testing the codebase, see [Testing](#5.2).

## Code Quality Tools

The LTX-Video project maintains high code quality standards through automated tools and consistent style guidelines. The following tools are integrated into the development workflow:

### Code Formatting and Linting Tools

| Tool | Version | Purpose | Configuration |
|------|---------|---------|---------------|
| **Black** | 24.2.0 | Code formatting | Line length: 88 characters |
| **Ruff** | 0.2.2 | Linting and static analysis | Default rules |

#### Automated Code Quality Workflow

```mermaid
flowchart TD
    A["Developer Commits"] --> B["GitHub Actions Trigger"]
    B --> C["checkout@v4"]
    C --> D["setup-python@v5"]
    D --> E["Install Dependencies"]
    E --> F["pip install ruff==0.2.2 black==24.2.0"]
    F --> G["ruff $(git ls-files '*.py')"]
    G --> H["black --check $(git ls-files '*.py')"]
    H --> I{"All Checks Pass?"}
    I -->|Yes| J["Build Success"]
    I -->|No| K["Build Failure"]
    K --> L["Fix Issues Required"]
```

Sources: [.github/workflows/pylint.yml:1-28]()

### Local Development Setup

```bash
# Install code quality tools
pip install ruff==0.2.2 black==24.2.0

# Format code with Black
black $(git ls-files '*.py')

# Lint code with Ruff
ruff $(git ls-files '*.py')
```

## Continuous Integration Pipeline

The LTX-Video project uses GitHub Actions for automated code quality checks. The CI pipeline is defined in `.github/workflows/pylint.yml` and runs on every push to the repository.

### CI/CD Workflow Architecture

```mermaid
flowchart TD
    A["push Event"] --> B["GitHub Actions Runner"]
    B --> C["ubuntu-latest"]
    C --> D["Python 3.10 Matrix"]
    D --> E["actions/checkout@v4"]
    E --> F["actions/setup-python@v5"]
    F --> G["pip install --upgrade pip"]
    G --> H["pip install ruff==0.2.2 black==24.2.0"]
    H --> I["ruff $(git ls-files '*.py')"]
    I --> J["black --check $(git ls-files '*.py')"]
    J --> K{"All Steps Pass?"}
    K -->|Yes| L["✓ Build Success"]
    K -->|No| M["✗ Build Failure"]
```

### CI Configuration Details

The GitHub Actions workflow `pylint.yml` performs the following steps:

1. **Repository Checkout**: Uses `actions/checkout@v4` to fetch code
2. **Python Setup**: Configures Python 3.10 using `actions/setup-python@v5`
3. **Dependencies**: Installs `ruff==0.2.2` and `black==24.2.0`
4. **Linting**: Runs `ruff` on all Python files using `$(git ls-files '*.py')`
5. **Formatting Check**: Verifies Black formatting with `black --check`

Sources: [.github/workflows/pylint.yml:1-28]()

### Git LFS Integration

The project uses Git LFS for managing binary assets, configured in `.gitattributes`:

```mermaid
flowchart LR
    A["Binary Files"] --> B["Git LFS Filter"]
    B --> C["*.jpg"]
    B --> D["*.jpeg"]
    B --> E["*.png"]
    B --> F["*.gif"]
    B --> G["tests/utils/car.png"]
    C --> H["filter=lfs diff=lfs merge=lfs -text"]
    D --> H
    E --> H
    F --> H
    G --> H
```

Sources: [.gitattributes:1-6]()

## Code Quality Enforcement Workflow

The code quality enforcement follows a systematic approach that integrates with the CI/CD pipeline:

```mermaid
flowchart TD
    A["Developer Changes"] --> B["Local Quality Checks"]
    B --> C["black $(git ls-files '*.py')"]
    B --> D["ruff $(git ls-files '*.py')"]
    C --> E["git commit"]
    D --> E
    E --> F["git push"]
    F --> G["GitHub Actions Trigger"]
    G --> H["pylint.yml Workflow"]
    H --> I["ubuntu-latest Runner"]
    I --> J["Python 3.10 Matrix"]
    J --> K["Quality Check Jobs"]
    K --> L["ruff Analysis"]
    K --> M["black --check Verification"]
    L --> N{"Quality Gate"}
    M --> N
    N -->|Pass| O["✓ PR Approved"]
    N -->|Fail| P["✗ Fix Required"]
    P --> Q["Developer Fixes"]
    Q --> A
```

### Quality Gate Requirements

All contributions must pass the following automated checks:

| Check Type | Tool | Command | Failure Action |
|------------|------|---------|----------------|
| **Linting** | `ruff` | `ruff $(git ls-files '*.py')` | Build fails, fix required |
| **Formatting** | `black` | `black --check $(git ls-files '*.py')` | Build fails, reformat required |

### Pre-commit Quality Checks

Before submitting contributions, run these commands locally:

```bash
# Install quality tools
pip install ruff==0.2.2 black==24.2.0

# Format all Python files
black $(git ls-files '*.py')

# Lint all Python files
ruff $(git ls-files '*.py')

# Verify formatting (should produce no output)
black --check $(git ls-files '*.py')
```

Sources: [.github/workflows/pylint.yml:22-27]()

## Development Workflow Integration

The code quality system integrates with the broader development workflow to ensure consistent code standards across all contributions:

```mermaid
flowchart TD
    A["ltx_video/__init__.py"] --> B["Core Package"]
    B --> C["ltx_video/pipelines/"]
    B --> D["ltx_video/models/"]
    B --> E["ltx_video/schedulers/"]
    
    C --> F["LTXVideoPipeline"]
    C --> G["LTXMultiScalePipeline"]
    
    D --> H["transformer_3d.py"]
    D --> I["autoencoder.py"]
    
    E --> J["rectified_flow.py"]
    
    K["GitHub Actions"] --> L["pylint.yml"]
    L --> M["Quality Checks"]
    M --> N["black --check"]
    M --> O["ruff"]
    
    N --> P["All Python Files"]
    O --> P
    
    P --> Q["$(git ls-files '*.py')"]
    Q --> R["Code Quality Gate"]
    
    style F fill:#e1f5fe
    style H fill:#f3e5f5
    style L fill:#e8f5e8
```

### Quality Standards by File Type

Different file types have specific quality requirements:

| File Pattern | Quality Tools | Special Requirements |
|--------------|---------------|---------------------|
| `*.py` | `black`, `ruff` | All Python files must pass both checks |
| `tests/*.py` | `black`, `ruff` | Test files subject to same standards |
| `ltx_video/*.py` | `black`, `ruff` | Core package files have strict enforcement |

Sources: [.github/workflows/pylint.yml:24-27]()

## Reporting Issues

Before submitting a new issue:

1. Check the existing issues to avoid duplicates
2. Provide a clear, detailed description of the issue
3. Include steps to reproduce the issue
4. Include relevant system information (OS, Python version, GPU, etc.)
5. If possible, provide a minimal code example that demonstrates the issue

## Code Organization for Contributors

Understanding the codebase structure will help you make effective contributions. The following diagram shows the main components of the LTX-Video system and their relationships:

```mermaid
graph TD
    subgraph "User Interfaces"
        PythonScript["inference.py"]
        ComfyUI["ComfyUI Integration"]
        Diffusers["Diffusers Integration"]
    end
    
    subgraph "Core Pipeline"
        Pipeline["LTXVideoPipeline"]
        Pipeline --> TextEncoder["Text Encoder"]
        Pipeline --> PromptEnhancer["Prompt Enhancer"]
        Pipeline --> TransformerModel["Transformer3D Model"]
        Pipeline --> VAE["Video Autoencoder"]
        Pipeline --> Scheduler["Rectified Flow Scheduler"]
    end
    
    subgraph "Guidance Components"
        CFG["Classifier-Free Guidance"]
        STG["Spatiotemporal Guidance"]
    end
    
    Pipeline --> CFG
    Pipeline --> STG
    PythonScript --> Pipeline
    ComfyUI --> Pipeline
    Diffusers --> Pipeline
```

When contributing to the codebase, focus on the specific component you want to improve or extend.

Sources: [README.md:32-44]()

## License Considerations

LTX-Video is licensed under the Apache License 2.0. When contributing to the project, you should be aware that:

1. Your contributions will be licensed under the same license
2. You should have the right to contribute the code (own it or have permission)
3. You need to properly attribute any third-party code you incorporate

Key points from the license regarding contributions:

> "Any Contribution intentionally submitted for inclusion in the Work by You to the Licensor shall be under the terms and conditions of this License, without any additional terms or conditions."

Be sure to read the full license text to understand your rights and obligations as a contributor.

Sources: [LICENSE:1-201]()

## Community Engagement

Besides direct code contributions, you can contribute to LTX-Video in other ways:

1. **Documentation**: Improve or expand the wiki and readme files
2. **Examples**: Create and share examples of using LTX-Video
3. **Bug Reports**: Help identify and report issues
4. **Feature Requests**: Suggest new features or improvements
5. **Community Support**: Help answer questions from other users

## Integration Contribution Guide

When contributing integrations with other tools or frameworks, follow these guidelines:

```mermaid
flowchart LR
    subgraph "Integration Components"
        A["Create Wrapper\nClasses/Functions"]
        B["Document APIs\nand Examples"]
        C["Define Clear\nRequirements"]
        D["Provide\nTesting Strategy"]
    end
    
    A --> E["Submit\nPull Request"]
    B --> E
    C --> E
    D --> E
    E --> F["Review\nProcess"]
```

### Integration Best Practices

1. **Maintain Core Functionality**: Ensure your integration preserves all core LTX-Video capabilities
2. **Minimal Dependencies**: Add only necessary dependencies
3. **Thorough Documentation**: Provide clear examples and usage instructions
4. **Error Handling**: Implement proper error handling and user-friendly messages
5. **Performance Considerations**: Document any performance impacts and optimization options

Sources: [README.md:168-175]()

By following these guidelines, you can make valuable contributions to the LTX-Video project and help improve this advanced video generation system.