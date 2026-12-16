# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Qwen-Image.md](Qwen-Image.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the Qwen-Image repository, a 20B parameter MMDiT (Masked Diffusion Transformer) image foundation model designed for high-quality image generation and editing. This page introduces the system's core capabilities, architecture, and position within the AI image generation ecosystem.

For detailed usage instructions, see [Core Usage](#2). For platform-specific deployment guides, see [Platform Integration](#5). For performance evaluation details, see [AI Arena Benchmarking](#6).

## What is Qwen-Image

Qwen-Image is a state-of-the-art image foundation model that excels in **complex text rendering** and **precise image editing**. The system demonstrates exceptional performance in generating images with accurate text integration, particularly for Chinese characters, and supports advanced image manipulation tasks including style transfer, object insertion/removal, and human pose manipulation.

### Core Capabilities

| Capability | Description | Specialty |
|------------|-------------|-----------|
| **Text Rendering** | High-fidelity text integration in generated images | Exceptional Chinese text support |
| **Image Generation** | Wide range of artistic styles and photorealistic scenes | Multi-aspect ratio support |
| **Image Editing** | Advanced operations including style transfer and object manipulation | Intuitive input with coherent output |
| **Image Understanding** | Object detection, semantic segmentation, depth estimation | Comprehensive visual comprehension |

The model supports multiple aspect ratios through predefined configurations: `1:1` (1328×1328), `16:9` (1664×928), `9:16` (928×1664), `4:3` (1472×1104), `3:4` (1104×1472), `3:2` (1584×1056), and `2:3` (1056×1584).

**Sources:** [README.md:14-115]()

## System Architecture

The Qwen-Image system follows a modular architecture centered around the `DiffusionPipeline` interface, with optional prompt enhancement and multi-GPU deployment capabilities.

### High-Level Architecture

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI["Command Line Interface"]
        WebUI["Gradio Web Interface"]
        API["Direct Python API"]
    end
    
    subgraph "Core Processing Pipeline"
        DiffusionPipeline["DiffusionPipeline.from_pretrained()"]
        MMDiTModel["Qwen-Image 20B MMDiT"]
        ImageGeneration["image generation process"]
    end
    
    subgraph "Enhancement Layer"
        PromptUtils["tools.prompt_utils.rewrite()"]
        QwenPlusAPI["Qwen-Plus API integration"]
        LanguageDetection["Language detection logic"]
    end
    
    subgraph "Deployment Infrastructure"
        MultiGPUManager["Multi-GPU management"]
        QueueSystem["Task queue system"]
        GradioServer["Gradio server process"]
    end
    
    CLI --> DiffusionPipeline
    WebUI --> MultiGPUManager
    API --> DiffusionPipeline
    
    DiffusionPipeline --> MMDiTModel
    MMDiTModel --> ImageGeneration
    
    PromptUtils --> QwenPlusAPI
    PromptUtils --> LanguageDetection
    DiffusionPipeline --> PromptUtils
    
    MultiGPUManager --> QueueSystem
    QueueSystem --> DiffusionPipeline
    GradioServer --> MultiGPUManager
```

**Sources:** [README.md:42-94](), [README.md:135-158]()

## Core Components

The system is built around several key components that work together to provide comprehensive image generation capabilities.

### Component Interaction Diagram

```mermaid
graph LR
    subgraph "Entry Points"
        diffusers_import["from diffusers import DiffusionPipeline"]
        prompt_enhance["tools.prompt_utils.rewrite"]
        demo_script["examples/demo.py"]
        generate_script["examples/generate_w_prompt_enhance.py"]
    end
    
    subgraph "Core Model Interface"
        from_pretrained["DiffusionPipeline.from_pretrained()"]
        model_name["Qwen/Qwen-Image"]
        torch_dtype["torch.bfloat16"]
        device_cuda["cuda device"]
    end
    
    subgraph "Generation Parameters"
        prompt_input["prompt parameter"]
        negative_prompt["negative_prompt parameter"]
        aspect_ratios["width/height parameters"]
        inference_steps["num_inference_steps=50"]
        cfg_scale["true_cfg_scale=4.0"]
        generator_seed["torch.Generator().manual_seed()"]
    end
    
    subgraph "Output Processing"
        images_output[".images[0]"]
        save_method[".save() method"]
    end
    
    diffusers_import --> from_pretrained
    from_pretrained --> model_name
    model_name --> torch_dtype
    torch_dtype --> device_cuda
    
    prompt_enhance --> prompt_input
    demo_script --> from_pretrained
    generate_script --> prompt_enhance
    
    prompt_input --> images_output
    negative_prompt --> images_output
    aspect_ratios --> images_output
    inference_steps --> images_output
    cfg_scale --> images_output
    generator_seed --> images_output
    
    images_output --> save_method
```

### Magic Prompt Integration

The system includes built-in prompt enhancement through "magic prompts" that append quality-enhancing terms:

```python
positive_magic = {
    "en": "Ultra HD, 4K, cinematic composition.",
    "zh": "超清，4K，电影级构图"
}
```

**Sources:** [README.md:59-62](), [README.md:83-91]()

## Platform Integration Ecosystem

Qwen-Image integrates across multiple AI platforms, each providing specialized capabilities and optimizations.

### Platform Support Matrix

| Platform | Integration Type | Key Features |
|----------|------------------|-------------|
| **Hugging Face** | Native diffusers support | LoRA, fine-tuning workflows |
| **ModelScope** | DiffSynth-Studio/Engine | FP8 quantization, FBCache acceleration |
| **WaveSpeedAI** | Production deployment | Day-0 deployment support |
| **LiblibAI** | Community platform | Native support, community discussions |
| **AI Arena** | Benchmarking platform | Elo rating system evaluation |

### Integration Architecture

```mermaid
graph TD
    subgraph "Model Distribution"
        HuggingFace["huggingface.co/Qwen/Qwen-Image"]
        ModelScope["modelscope.cn/models/Qwen/Qwen-Image"]
    end
    
    subgraph "Development Tools"
        DiffusersLib["diffusers library integration"]
        DiffSynthStudio["DiffSynth-Studio"]
        DiffSynthEngine["DiffSynth-Engine"]
        LoRASupport["LoRA training support"]
    end
    
    subgraph "Production Platforms"
        WaveSpeed["wavespeed.ai model deployment"]
        LiblibAI["liblib.art community"]
        QwenChat["chat.qwen.ai Image Generation"]
    end
    
    subgraph "Evaluation System"
        AIArena["aiarena.alibaba-inc.com"]
        EloRating["Elo rating system"]
        Leaderboard["public leaderboard"]
    end
    
    HuggingFace --> DiffusersLib
    ModelScope --> DiffSynthStudio
    ModelScope --> DiffSynthEngine
    DiffusersLib --> LoRASupport
    
    HuggingFace --> WaveSpeed
    HuggingFace --> LiblibAI
    HuggingFace --> QwenChat
    
    WaveSpeed --> AIArena
    LiblibAI --> AIArena
    AIArena --> EloRating
    EloRating --> Leaderboard
```

**Sources:** [README.md:175-193](), [README.md:161-171]()

## Deployment Options

The system supports multiple deployment patterns ranging from simple Python scripts to scalable multi-GPU server configurations.

### Deployment Configuration

| Deployment Type | Configuration | Use Case |
|-----------------|---------------|----------|
| **Single GPU** | Direct `DiffusionPipeline` usage | Development, testing |
| **Multi-GPU** | `NUM_GPUS_TO_USE` environment variable | Production, high concurrency |
| **Web Interface** | Gradio-based server with queue management | Interactive demos |
| **API Integration** | `DASHSCOPE_API_KEY` for prompt enhancement | Enhanced generation quality |

### Environment Variables

```bash
NUM_GPUS_TO_USE=4          # Number of GPUs for parallel processing
TASK_QUEUE_SIZE=100        # Queue capacity for concurrent requests
TASK_TIMEOUT=300           # Request timeout in seconds
DASHSCOPE_API_KEY=sk-xxx   # API key for prompt enhancement
```

**Sources:** [README.md:147-158]()

## License and Usage

Qwen-Image is released under the **Apache License 2.0**, providing broad permissions for commercial and non-commercial use. The model weights are distributed through Hugging Face and ModelScope platforms with full access to the research community.

For detailed license terms and usage rights, see [License and Usage Rights](#8.1).

**Sources:** [README.md:195-197]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a detailed technical overview of the Qwen-Image system architecture, focusing on the core components, interfaces, and deployment patterns. It covers the MMDiT model foundation, the DiffusionPipeline interface, prompt enhancement systems, and multi-GPU deployment infrastructure.

For basic usage patterns and configuration options, see [DiffusionPipeline Interface](#2.1). For advanced deployment scenarios, see [Multi-GPU Deployment](#4).

## Core Architecture Overview

The Qwen-Image system is built around a 20B parameter MMDiT (Multimodal Diffusion Transformer) foundation model that integrates with the Hugging Face Diffusers ecosystem through a standardized `DiffusionPipeline` interface. The architecture supports multiple deployment patterns from single-device inference to multi-GPU web servers.

### High-Level System Components

```mermaid
graph TB
    subgraph "Core Foundation"
        A["`Qwen/Qwen-Image`<br/>20B MMDiT Model"]
        B["`DiffusionPipeline.from_pretrained()`"]
    end
    
    subgraph "Enhancement Layer"
        C["`tools.prompt_utils.rewrite()`"]
        D["`DASHSCOPE_API_KEY`<br/>Qwen-Plus API"]
    end
    
    subgraph "Deployment Interfaces"
        E["`Direct Python API`"]
        F["`examples/demo.py`<br/>Multi-GPU Server"]
        G["`examples/generate_w_prompt_enhance.py`"]
    end
    
    subgraph "Device Management"
        H["`torch.cuda.is_available()`"]
        I["`torch.bfloat16`/`torch.float32`"]
        J["`NUM_GPUS_TO_USE`"]
    end
    
    A --> B
    B --> E
    B --> F
    C --> D
    C --> G
    E --> H
    F --> J
    H --> I
```

**Core Foundation Layer Components**

| Component | Purpose | Key Interface |
|-----------|---------|---------------|
| Qwen/Qwen-Image Model | 20B MMDiT foundation model | `DiffusionPipeline.from_pretrained("Qwen/Qwen-Image")` |
| DiffusionPipeline | Standardized inference interface | `pipe(prompt, width, height, num_inference_steps, true_cfg_scale)` |
| Device Management | CUDA/CPU detection and dtype selection | `torch.cuda.is_available()`, `torch.bfloat16` |

Sources: [README.md:42-94]()

## Model and Pipeline Layer

The core inference layer centers around the `DiffusionPipeline` class, which encapsulates the MMDiT model and provides a standardized interface for image generation. The pipeline handles device placement, memory management, and generation parameter validation.

### Pipeline Initialization and Configuration

```mermaid
graph TD
    subgraph "Model Loading"
        A["`DiffusionPipeline.from_pretrained()`"]
        B["`model_name = 'Qwen/Qwen-Image'`"]
        C["`torch_dtype = torch.bfloat16`"]
    end
    
    subgraph "Device Configuration"
        D["`torch.cuda.is_available()`"]
        E["`device = 'cuda'`"]
        F["`device = 'cpu'`"]
        G["`pipe = pipe.to(device)`"]
    end
    
    subgraph "Generation Parameters"
        H["`aspect_ratios`<br/>Dictionary"]
        I["`width, height = aspect_ratios['16:9']`"]
        J["`num_inference_steps=50`"]
        K["`true_cfg_scale=4.0`"]
        L["`torch.Generator(device='cuda').manual_seed(42)`"]
    end
    
    subgraph "Output Processing"
        M["`pipe().images[0]`"]
        N["`image.save('example.png')`"]
    end
    
    B --> A
    C --> A
    A --> D
    D --> E
    D --> F
    E --> G
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
    K --> L
    L --> M
    M --> N
```

**Aspect Ratio Configuration**

The system provides predefined aspect ratios through a dictionary structure:

| Aspect Ratio | Dimensions | Use Case |
|--------------|------------|----------|
| `"1:1"` | (1328, 1328) | Square format |
| `"16:9"` | (1664, 928) | Widescreen |
| `"9:16"` | (928, 1664) | Portrait/mobile |
| `"4:3"` | (1472, 1104) | Traditional photo |
| `"3:4"` | (1104, 1472) | Portrait photo |
| `"3:2"` | (1584, 1056) | Camera standard |
| `"2:3"` | (1056, 1584) | Portrait camera |

Sources: [README.md:46-94]()

## Prompt Enhancement System

The prompt enhancement system uses the `tools.prompt_utils.rewrite()` function to optimize input prompts through integration with the Qwen-Plus API via DashScope. This system provides language detection and culturally-aware prompt optimization.

### Prompt Processing Pipeline

```mermaid
flowchart TD
    subgraph "Input Processing"
        A["`User Input Prompt`"]
        B["`tools.prompt_utils.rewrite(prompt)`"]
    end
    
    subgraph "API Integration"
        C["`DASHSCOPE_API_KEY`<br/>Environment Variable"]
        D["`Qwen-Plus API Call`"]
    end
    
    subgraph "Language Enhancement"
        E["`positive_magic['en']`<br/>'Ultra HD, 4K, cinematic composition.'"]
        F["`positive_magic['zh']`<br/>'超清，4K，电影级构图'"]
    end
    
    subgraph "Pipeline Integration"
        G["`pipe(prompt + positive_magic['en'])`"]
        H["`Final Image Generation`"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    D --> F
    E --> G
    F --> G
    G --> H
```

**Magic Prompt Configuration**

The system includes predefined quality enhancement suffixes:

```python
positive_magic = {
    "en": "Ultra HD, 4K, cinematic composition.",
    "zh": "超清，4K，电影级构图"
}
```

Sources: [README.md:118-133](), [README.md:59-62]()

## Multi-GPU Deployment Architecture

The multi-GPU deployment system is implemented through `examples/demo.py` and provides a Gradio-based web interface with parallel processing capabilities. The system uses environment variables for configuration and implements queue management for high-concurrency scenarios.

### Multi-GPU Server Components

```mermaid
graph TB
    subgraph "Configuration Layer"
        A["`NUM_GPUS_TO_USE`<br/>Environment Variable"]
        B["`TASK_QUEUE_SIZE`<br/>Environment Variable"]
        C["`TASK_TIMEOUT`<br/>Environment Variable"]
        D["`DASHSCOPE_API_KEY`<br/>Environment Variable"]
    end
    
    subgraph "Server Implementation"
        E["`examples/demo.py`<br/>Main Server Script"]
        F["`Gradio Web Interface`"]
        G["`Queue Management System`"]
        H["`Multi-GPU Processing`"]
    end
    
    subgraph "Processing Pipeline"
        I["`Automatic Prompt Optimization`"]
        J["`Multiple Aspect Ratio Support`"]
        K["`Parallel Processing`"]
        L["`Result Aggregation`"]
    end
    
    A --> E
    B --> G
    C --> G
    D --> I
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
    K --> L
```

**Multi-GPU Configuration Parameters**

| Environment Variable | Purpose | Default Behavior |
|---------------------|---------|------------------|
| `NUM_GPUS_TO_USE` | Number of GPUs for parallel processing | System auto-detection |
| `TASK_QUEUE_SIZE` | Maximum concurrent tasks in queue | 100 |
| `TASK_TIMEOUT` | Task timeout in seconds | 300 |
| `DASHSCOPE_API_KEY` | API key for prompt enhancement | Required for enhancement features |

**Deployment Command Structure**

```bash
cd src
DASHSCOPE_API_KEY=sk-xxxxxxxxxxxxxxxxx python examples/demo.py
```

Sources: [README.md:137-158]()

## Platform Integration Layer

The system integrates with multiple AI platforms through standardized interfaces, supporting different optimization and deployment strategies. Each platform provides specialized capabilities while maintaining compatibility with the core `DiffusionPipeline` interface.

### Platform Integration Architecture

```mermaid
graph TD
    subgraph "Core Model Hub"
        A["`Qwen/Qwen-Image`<br/>Model Identifier"]
    end
    
    subgraph "Research Platforms"
        B["`Hugging Face Hub`<br/>diffusers Library"]
        C["`LoRA Support`<br/>In Development"]
        D["`Finetuning Workflows`<br/>In Development"]
    end
    
    subgraph "Production Platforms"
        E["`ModelScope AIGC Central`"]
        F["`DiffSynth-Studio`<br/>Low-Memory Inference"]
        G["`DiffSynth-Engine`<br/>Optimization Features"]
    end
    
    subgraph "Community Platforms"
        H["`WaveSpeed AI`<br/>Direct Deployment"]
        I["`LiblibAI Community`<br/>Native Support"]
    end
    
    subgraph "Optimization Features"
        J["`FP8 Quantization`"]
        K["`FBCache Acceleration`"]
        L["`CFG Parallel Processing`"]
        M["`4GB VRAM Support`"]
    end
    
    A --> B
    A --> E
    A --> H
    A --> I
    
    B --> C
    B --> D
    
    E --> F
    E --> G
    
    F --> J
    F --> M
    G --> K
    G --> L
```

**Platform-Specific Features**

| Platform | Key Features | Integration Method |
|----------|-------------|-------------------|
| Hugging Face | Diffusers integration, LoRA development | Standard `DiffusionPipeline.from_pretrained()` |
| ModelScope | DiffSynth-Studio, DiffSynth-Engine optimization | Extended pipeline with memory management |
| WaveSpeed AI | Production deployment | Direct model hosting |
| LiblibAI | Community features | Native platform integration |

Sources: [README.md:175-193]()

---

# Page: Model Variants

# Model Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Qwen-Image-Edit-2509.md](Qwen-Image-Edit-2509.md)
- [Qwen-Image-Edit.md](Qwen-Image-Edit.md)
- [Qwen-Image.md](Qwen-Image.md)
- [README.md](README.md)

</details>



This document describes the different model versions in the Qwen-Image family, their evolutionary relationship, technical characteristics, and use cases. Each variant is optimized for specific tasks within the text-to-image generation and image editing domains.

For information about the core architecture and pipeline abstractions, see [System Architecture](#1.1). For capability details, see [Key Capabilities](#1.3). For usage examples, see [Core Usage](#2).

---

## Model Family Overview

The Qwen-Image family evolved from a 20B MMDiT (Multimodal Diffusion Transformer) foundation model into specialized variants across two main tracks: **text-to-image generation** and **image editing**. Each variant represents iterative improvements in specific capability dimensions while maintaining the core architectural foundation.

### Evolution Timeline

```mermaid
graph TB
    subgraph "Foundation"
        BASE["Qwen-Image<br/>20B MMDiT Base<br/>August 2025"]
    end
    
    subgraph "Text-to-Image Track"
        T2I_2512["Qwen-Image-2512<br/>Enhanced Realism<br/>December 2025"]
    end
    
    subgraph "Image Editing Track"
        EDIT_BASE["Qwen-Image-Edit<br/>Single Image<br/>August 2025"]
        EDIT_2509["Qwen-Image-Edit-2509<br/>Multi-Image Support<br/>September 2025"]
        EDIT_2511["Qwen-Image-Edit-2511<br/>Consistency Enhancement<br/>December 2025"]
    end
    
    subgraph "Specialized Track"
        LAYERED["Qwen-Image-Layered<br/>December 2025"]
    end
    
    BASE -->|"realism upgrade"| T2I_2512
    BASE -->|"editing capability"| EDIT_BASE
    EDIT_BASE -->|"multi-image"| EDIT_2509
    EDIT_2509 -->|"consistency"| EDIT_2511
    BASE -->|"specialized"| LAYERED
```

**Sources:** [README.md:15-59]()

---

## Text-to-Image Variants

### Qwen-Image (Base Model)

**Model Identifier:** `Qwen/Qwen-Image`

**Release Date:** August 4, 2025

**Pipeline Class:** `DiffusionPipeline`

The original foundation model establishing the 20B MMDiT architecture. Primary strengths include high-fidelity text rendering (especially Chinese characters), support for multiple aspect ratios, and general-purpose image generation across diverse artistic styles.

**Key Characteristics:**
- 20 billion parameter MMDiT architecture
- Native text rendering capability for CJK and Latin scripts
- Support for 7 aspect ratios: 1:1, 16:9, 9:16, 4:3, 3:4, 3:2, 2:3
- Resolution range: 928×1664 to 1664×928 pixels

**Technical Parameters:**
- `torch_dtype`: `torch.bfloat16` (CUDA) or `torch.float32` (CPU)
- `num_inference_steps`: 50 (default)
- `true_cfg_scale`: 4.0 (default)

**Limitations:**
- Human facial details less refined compared to 2512
- Environmental context rendering less detailed
- Moderate texture quality in natural scenes

**Sources:** [README.md:161-216]()

---

### Qwen-Image-2512

**Model Identifier:** `Qwen/Qwen-Image-2512`

**Release Date:** December 31, 2025

**Pipeline Class:** `QwenImagePipeline`

December 2025 upgrade focused on photorealistic human depiction, natural texture fidelity, and enhanced text rendering. Ranks as the strongest open-source image model on AI Arena benchmarks (10,000+ blind evaluation rounds).

**Key Improvements Over Base:**
1. **Enhanced Human Realism**
   - Dramatically reduced "AI look" in facial features
   - Richer age-specific details (wrinkles, skin texture)
   - Individual hair strand rendering vs. blurred strands
   - Accurate body posture following semantic instructions

2. **Finer Natural Textures**
   - Superior water flow and wave dynamics
   - Enhanced foliage and vegetation detail
   - Fur and hair rendering with distinct strands
   - Better material surface properties (metal, fabric, stone)

3. **Improved Text Layout**
   - More accurate complex multi-line text composition
   - Better image-text integration in infographics
   - Enhanced Chinese character accuracy in mixed content

**Recommended Prompt Enhancement:** Use `prompt_utils_2512.py` for optimal results

**Technical Specifications:**
- Same resolution support as base (7 aspect ratios)
- Optimized for `num_inference_steps=50`
- `true_cfg_scale=4.0` recommended

**Use Cases:**
- Photorealistic portrait generation
- Educational posters with complex text
- Product photography with text overlays
- Landscape and nature scenes requiring fine detail

**Sources:** [README.md:22-31, 73-121, 359-472]()

---

## Image Editing Variants

### Qwen-Image-Edit

**Model Identifier:** `Qwen/Qwen-Image-Edit`

**Release Date:** August 18, 2025

**Pipeline Class:** `QwenImageEditPipeline`

First-generation editing model supporting single-image input. Enables both semantic editing (preserving identity while changing context) and appearance editing (precise element modification).

**Core Capabilities:**
- **Semantic Editing:** Style transfer, novel view synthesis (up to 180° rotation), scene transformation
- **Appearance Editing:** Object addition/removal, background replacement, clothing modification
- **Text Editing:** Font color changes, precise text content modification

**Input/Output Specifications:**
- **Input:** Single PIL Image + text prompt
- **Parameters:** `true_cfg_scale=4.0`, `num_inference_steps=50`, optional `negative_prompt`
- **Output:** Edited image maintaining specified consistency constraints

**Key Limitations:**
- Single image input only (multi-image requires 2509+)
- Person consistency less robust than 2509/2511
- Product identity preservation moderate
- Prompt rewriting strongly recommended for stability

**Technical Note:** Requires `diffusers` library at latest commit for optimal performance (observed instability with older versions).

**Sources:** [README.md:218-260](), [Qwen-Image-Edit.md:1-41]()

---

### Qwen-Image-Edit-2509

**Model Identifier:** `Qwen/Qwen-Image-Edit-2509`

**Release Date:** September 22, 2025

**Pipeline Class:** `QwenImageEditPlusPipeline`

September iteration adding multi-image editing support and enhanced single-image consistency. Architecture extends Edit base via image concatenation training.

**Major Enhancements:**

1. **Multi-Image Editing Support**
   - Optimal performance: 1-3 input images
   - Supported combinations: person+person, person+product, person+scene
   - Native ControlNet integration (depth maps, edge maps, keypoint maps)

2. **Improved Single-Image Consistency**
   - **Person Consistency:** Better facial identity preservation across portrait styles and pose transformations
   - **Product Consistency:** Enhanced product identity in poster generation
   - **Text Consistency:** Font type/color/material editing capability

**Input Format:**
```python
inputs = {
    "image": [image1, image2],  # List of PIL Images
    "prompt": prompt,
    "true_cfg_scale": 4.0,
    "num_inference_steps": 40,
    "guidance_scale": 1.0,
}
```

**Notable Applications:**
- MBTI emoji series generation
- Old photo restoration
- Product poster creation
- Meme generation with text rendering
- Multi-person group photo composition

**Sources:** [README.md:263-296](), [Qwen-Image-Edit-2509.md:1-88]()

---

### Qwen-Image-Edit-2511

**Model Identifier:** `Qwen/Qwen-Image-Edit-2511`

**Release Date:** December 23, 2025

**Pipeline Class:** `QwenImageEditPlusPipeline`

Latest editing model with significantly enhanced character consistency, built-in LoRA integration, and industrial design capabilities.

**Key Advancements:**

1. **Enhanced Character Consistency**
   - Improved facial identity preservation across imaginative edits
   - Multi-person group photo consistency (2+ separate person images → coherent group shot)
   - Better pose and style transformation while maintaining identity

2. **Built-In LoRA Support**
   - **Lighting LoRA:** Realistic lighting control without external tuning
   - **Viewpoint LoRA:** Novel view generation natively supported
   - Community LoRAs integrated directly into base weights

3. **Industrial Design Applications**
   - Batch product design iteration
   - Material replacement for components
   - Enhanced geometric reasoning (auxiliary construction lines)

4. **Technical Integration**
   - Day-0 acceleration support (LightX2V: 42.55× speedup, vLLM-Omni, SGLang-Diffusion)
   - Available on Qwen Chat platform

**Consistency Improvements Over 2509:**
- Multi-person editing: significant enhancement
- Single-person edits: incremental refinement
- Product identity: maintained from 2509
- Text editing: maintained from 2509

**Sources:** [README.md:35-38, 124-156, 474-524]()

---

## Specialized Variants

### Qwen-Image-Layered

**Model Identifier:** `Qwen/Qwen-Image-Layered`

**Release Date:** December 19, 2025

**Pipeline Class:** Not specified in documentation

Specialized variant with limited public documentation. Mentioned in ecosystem integrations (vLLM-Omni support) but specific capabilities not detailed in provided sources.

**Known Information:**
- Released December 19, 2025
- Supported by vLLM-Omni inference acceleration
- Available on HuggingFace and ModelScope

**Sources:** [README.md:42-43]()

---

## Model Selection Guide

### Decision Matrix

```mermaid
graph TD
    START{Task Type?}
    
    START -->|"Text-to-Image"| T2I_DECISION{Priority?}
    START -->|"Image Editing"| EDIT_DECISION{Input Count?}
    
    T2I_DECISION -->|"Photorealism<br/>Fine Texture"| REC_2512["Qwen-Image-2512<br/>QwenImagePipeline"]
    T2I_DECISION -->|"General Purpose<br/>Established Baseline"| REC_BASE["Qwen-Image Base<br/>DiffusionPipeline"]
    
    EDIT_DECISION -->|"Single Image"| EDIT_SINGLE{Consistency<br/>Priority?}
    EDIT_DECISION -->|"Multiple Images"| EDIT_MULTI{Release Date?}
    
    EDIT_SINGLE -->|"High"| REC_2511_S["Qwen-Image-Edit-2511<br/>Best Consistency"]
    EDIT_SINGLE -->|"Medium"| REC_2509_S["Qwen-Image-Edit-2509<br/>Balanced"]
    EDIT_SINGLE -->|"Basic"| REC_EDIT["Qwen-Image-Edit<br/>Original"]
    
    EDIT_MULTI -->|"Latest Features"| REC_2511_M["Qwen-Image-Edit-2511<br/>Multi-Person Groups"]
    EDIT_MULTI -->|"Established"| REC_2509_M["Qwen-Image-Edit-2509<br/>Multi-Image Base"]
```

**Sources:** Analysis of [README.md:22-59]()

---

### Capability Comparison Table

| Capability | Base | 2512 | Edit | Edit-2509 | Edit-2511 |
|-----------|------|------|------|-----------|-----------|
| **Text Rendering** | High | Higher | High | High | High |
| **Human Realism** | Medium | Very High | N/A | N/A | N/A |
| **Natural Texture** | Medium | High | N/A | N/A | N/A |
| **Single Image Edit** | ✗ | ✗ | ✓ | ✓ | ✓ |
| **Multi-Image Edit** | ✗ | ✗ | ✗ | ✓ | ✓ |
| **Person Consistency** | N/A | N/A | Medium | High | Very High |
| **Product Consistency** | N/A | N/A | Medium | High | High |
| **ControlNet Support** | ✗ | ✗ | ✗ | ✓ | ✓ |
| **Built-in LoRAs** | ✗ | ✗ | ✗ | ✗ | ✓ |
| **Novel View Synthesis** | ✗ | ✗ | ✓ | ✓ | ✓ (enhanced) |

**Sources:** [README.md:15-524](), [Qwen-Image-Edit.md:1-41](), [Qwen-Image-Edit-2509.md:1-88]()

---

## Pipeline Class Mapping

### Code Entity Relationships

```mermaid
graph TB
    subgraph "Model Weights"
        M_BASE["Qwen/Qwen-Image"]
        M_2512["Qwen/Qwen-Image-2512"]
        M_EDIT["Qwen/Qwen-Image-Edit"]
        M_2509["Qwen/Qwen-Image-Edit-2509"]
        M_2511["Qwen/Qwen-Image-Edit-2511"]
        M_LAYER["Qwen/Qwen-Image-Layered"]
    end
    
    subgraph "Pipeline Classes"
        P_DIFF["DiffusionPipeline<br/>from_pretrained()"]
        P_QWEN["QwenImagePipeline<br/>from_pretrained()"]
        P_EDIT["QwenImageEditPipeline<br/>from_pretrained()"]
        P_EDITP["QwenImageEditPlusPipeline<br/>from_pretrained()"]
    end
    
    subgraph "Enhancement Tools"
        E_GEN["prompt_utils.py<br/>rewrite()"]
        E_2512["prompt_utils_2512.py<br/>classify + enhance"]
        E_EDIT["prompt_utils.py<br/>polish_edit_prompt()"]
    end
    
    M_BASE -->|"torch_dtype<br/>device"| P_DIFF
    M_2512 -->|"torch_dtype<br/>device"| P_QWEN
    M_EDIT -->|"torch_dtype<br/>device"| P_EDIT
    M_2509 -->|"torch_dtype<br/>device"| P_EDITP
    M_2511 -->|"torch_dtype<br/>device"| P_EDITP
    
    P_DIFF -.->|"optional"| E_GEN
    P_QWEN -.->|"recommended"| E_2512
    P_EDIT -.->|"strongly recommended"| E_EDIT
    P_EDITP -.->|"optional"| E_EDIT
```

**Sources:** [README.md:166-296]()

---

## Technical Specifications

### Model Identifiers and Loading Patterns

**HuggingFace Hub Format:**
```python
# Text-to-Image
pipe = DiffusionPipeline.from_pretrained("Qwen/Qwen-Image", torch_dtype=torch.bfloat16)
pipe = QwenImagePipeline.from_pretrained("Qwen/Qwen-Image-2512", torch_dtype=torch.bfloat16)

# Image Editing
pipe = QwenImageEditPipeline.from_pretrained("Qwen/Qwen-Image-Edit")
pipe = QwenImageEditPlusPipeline.from_pretrained("Qwen/Qwen-Image-Edit-2509", torch_dtype=torch.bfloat16)
pipe = QwenImageEditPlusPipeline.from_pretrained("Qwen/Qwen-Image-Edit-2511", torch_dtype=torch.bfloat16)

# Specialized
pipe = from_pretrained("Qwen/Qwen-Image-Layered")  # Pipeline class TBD
```

**ModelScope Format:**
Replace `Qwen/` prefix with ModelScope organization identifiers. All models available on both platforms.

**Sources:** [README.md:88, 134, 169, 230, 273]()

---

### Inference Parameter Defaults

| Parameter | Base/2512 | Edit | Edit-2509/2511 |
|-----------|-----------|------|----------------|
| `num_inference_steps` | 50 | 50 | 40 |
| `true_cfg_scale` | 4.0 | 4.0 | 4.0 |
| `guidance_scale` | N/A | N/A | 1.0 |
| `negative_prompt` | " " | " " | " " |
| `torch_dtype` (CUDA) | bfloat16 | bfloat16 | bfloat16 |
| `torch_dtype` (CPU) | float32 | float32 | float32 |

**Note:** Empty string `" "` recommended for `negative_prompt` when not using a specific negative prompt.

**Sources:** [README.md:92-117, 144-155, 243-247, 284-290]()

---

### Aspect Ratio Support

All text-to-image models support 7 standard aspect ratios:

```python
aspect_ratios = {
    "1:1": (1328, 1328),    # Square
    "16:9": (1664, 928),    # Widescreen landscape
    "9:16": (928, 1664),    # Portrait/mobile
    "4:3": (1472, 1104),    # Classic landscape
    "3:4": (1104, 1472),    # Classic portrait
    "3:2": (1584, 1056),    # DSLR landscape
    "2:3": (1056, 1584),    # DSLR portrait
}
```

Image editing models adapt to input image dimensions automatically.

**Sources:** [README.md:97-105, 193-201]()

---

## Version Deprecation Status

### Active Models

- **Qwen-Image-2512:** Current text-to-image recommendation
- **Qwen-Image-Edit-2511:** Current editing recommendation
- **Qwen-Image-Layered:** Current specialized variant

### Maintained Legacy Models

- **Qwen-Image (Base):** Maintained for established workflows and baseline comparisons
- **Qwen-Image-Edit-2509:** Maintained for multi-image editing workflows without 2511 features
- **Qwen-Image-Edit:** Maintained for single-image basic editing; strongly recommend upgrading to 2509/2511

**Upgrade Path Recommendation:**
- `Qwen-Image-Edit` → `Qwen-Image-Edit-2511` (direct upgrade)
- `Qwen-Image-Edit-2509` → `Qwen-Image-Edit-2511` (consistency improvements)
- `Qwen-Image` → `Qwen-Image-2512` (realism/texture upgrade)

**Sources:** [README.md:158-297]()

---

# Page: Key Capabilities

# Key Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Qwen-Image-Edit-2509.md](Qwen-Image-Edit-2509.md)
- [Qwen-Image-Edit.md](Qwen-Image-Edit.md)
- [Qwen-Image.md](Qwen-Image.md)
- [README.md](README.md)

</details>



This page documents the core capabilities of the Qwen-Image model family across text-to-image generation and image editing tasks. These capabilities span high-fidelity text rendering, identity preservation, multi-image fusion, style transformation, and advanced semantic/appearance editing operations. 

For information about the specific model variants that implement these capabilities, see [Model Variants](#1.2). For usage instructions on how to invoke these capabilities, see [Core Usage](#2).

---

## Overview of Capability Categories

The Qwen-Image system provides six primary capability categories, each accessible through different pipeline abstractions:

```mermaid
graph TB
    subgraph "Capability Categories"
        TEXT_RENDER["High-Fidelity Text Rendering<br/>Chinese & English<br/>Layout & Typography"]
        CONSISTENCY["Character Consistency<br/>Face Identity<br/>Product Identity<br/>Text Identity"]
        MULTI_FUSION["Multi-Image Fusion<br/>Person+Person<br/>Person+Scene<br/>Person+Product"]
        STYLE_TRANS["Style Transfer<br/>Artistic Styles<br/>Photorealistic<br/>Anime/Cartoon"]
        VIEW_SYNTH["Novel View Synthesis<br/>90° Rotation<br/>180° Rotation<br/>Viewpoint Change"]
        EDIT_MODES["Editing Paradigms<br/>Semantic Editing<br/>Appearance Editing<br/>Iterative Refinement"]
    end
    
    subgraph "Pipeline Access Points"
        QI_PIPE["QwenImagePipeline<br/>from_pretrained"]
        QIE_PIPE["QwenImageEditPipeline<br/>from_pretrained"]
        QIEP_PIPE["QwenImageEditPlusPipeline<br/>from_pretrained"]
    end
    
    subgraph "Model Variants"
        BASE_2512["Qwen-Image-2512<br/>Enhanced Realism"]
        EDIT_BASE["Qwen-Image-Edit<br/>Single Image"]
        EDIT_2509["Qwen-Image-Edit-2509<br/>Multi-Image"]
        EDIT_2511["Qwen-Image-Edit-2511<br/>Improved Consistency"]
    end
    
    TEXT_RENDER --> QI_PIPE
    TEXT_RENDER --> QIEP_PIPE
    STYLE_TRANS --> QI_PIPE
    
    CONSISTENCY --> QIE_PIPE
    CONSISTENCY --> QIEP_PIPE
    MULTI_FUSION --> QIEP_PIPE
    VIEW_SYNTH --> QIE_PIPE
    VIEW_SYNTH --> QIEP_PIPE
    EDIT_MODES --> QIE_PIPE
    EDIT_MODES --> QIEP_PIPE
    
    QI_PIPE --> BASE_2512
    QIE_PIPE --> EDIT_BASE
    QIEP_PIPE --> EDIT_2509
    QIEP_PIPE --> EDIT_2511
```

**Sources:** [README.md:15-60](), [Qwen-Image.md:1-17](), [Qwen-Image-Edit.md:1-41](), [Qwen-Image-Edit-2509.md:1-88]()

---

## High-Fidelity Text Rendering

The Qwen-Image foundation model achieves exceptional text rendering quality for both logographic scripts (Chinese) and alphabetic languages (English). Text is not overlaid but semantically integrated into the visual composition with proper layout, typography, and contextual harmony.

### Rendering Characteristics

| Aspect | Capability | Applicable Models |
|--------|-----------|-------------------|
| **Chinese Text** | Complex character structure, stroke accuracy, multi-line layout | Qwen-Image, Qwen-Image-2512 |
| **English Text** | Typographic detail, font consistency, kerning | Qwen-Image, Qwen-Image-2512 |
| **Mixed Scripts** | Simultaneous Chinese+English+emoji rendering | Qwen-Image, Qwen-Image-2512 |
| **Text-Image Composition** | Contextual integration (signs, posters, products) | All variants |
| **Layout Accuracy** | Multi-element text positioning, alignment | Qwen-Image-2512 |

### Text Rendering in Generation vs Editing

```mermaid
graph LR
    subgraph "Text-to-Image Generation"
        T2I_PROMPT["Text Prompt<br/>with Text Content"]
        T2I_PIPE["QwenImagePipeline"]
        T2I_OUTPUT["Generated Image<br/>with Rendered Text"]
    end
    
    subgraph "Text Editing"
        EDIT_INPUT["Input Image<br/>with Existing Text"]
        EDIT_PROMPT["Edit Instruction<br/>Text Modification"]
        EDIT_PIPE["QwenImageEditPipeline<br/>or<br/>QwenImageEditPlusPipeline"]
        EDIT_OUTPUT["Edited Image<br/>with Modified Text"]
    end
    
    T2I_PROMPT --> T2I_PIPE
    T2I_PIPE --> T2I_OUTPUT
    
    EDIT_INPUT --> EDIT_PIPE
    EDIT_PROMPT --> EDIT_PIPE
    EDIT_PIPE --> EDIT_OUTPUT
```

**Example Use Cases:**
- **Signage generation**: Coffee shop signs with Chinese and English text simultaneously [README.md:187]()
- **Poster creation**: Product posters with headline text and fine print [Qwen-Image-Edit-2509.md:61-66]()
- **Calligraphy correction**: Step-by-step refinement of Chinese calligraphy characters [Qwen-Image-Edit.md:28-40]()
- **Infographic design**: Complex technical diagrams with multi-element text layout [README.md:457-462]()

### 2512 Text Rendering Enhancements

Qwen-Image-2512 introduces significant improvements in text rendering:

- **Complex layout handling**: PPT slides with timeline graphics and multi-line annotations [README.md:444-448]()
- **Better text-image integration**: Educational posters with 12-panel layouts containing text labels [README.md:465-469]()
- **Improved accuracy**: Technical infographics with precise icon-text pairing [README.md:460-462]()

**Sources:** [README.md:16-30](), [README.md:439-472](), [Qwen-Image-Edit.md:23-40](), [Qwen-Image-Edit-2509.md:67-74]()

---

## Character and Identity Consistency

Character consistency refers to the preservation of identity attributes (facial features, product appearance, text style) across editing operations. This capability is critical for IP content creation, product marketing, and iterative design workflows.

### Consistency Types

```mermaid
graph TB
    subgraph "Identity Consistency Categories"
        FACE_ID["Face Identity Consistency<br/>Facial features<br/>Age characteristics<br/>Expression preservation"]
        PROD_ID["Product Identity Consistency<br/>Brand elements<br/>Product shape<br/>Texture/material"]
        TEXT_ID["Text Identity Consistency<br/>Font family<br/>Font color<br/>Font material/effects"]
    end
    
    subgraph "Implementation in Pipelines"
        EDIT_SINGLE["QwenImageEditPipeline<br/>Single image input<br/>true_cfg_scale parameter"]
        EDIT_MULTI["QwenImageEditPlusPipeline<br/>Image list input<br/>guidance_scale parameter"]
    end
    
    subgraph "Model Evolution"
        EDIT_BASE_M["Qwen-Image-Edit<br/>Basic consistency"]
        EDIT_2509_M["Qwen-Image-Edit-2509<br/>Enhanced single-image<br/>Multi-image support"]
        EDIT_2511_M["Qwen-Image-Edit-2511<br/>Multi-person consistency<br/>Built-in LoRAs"]
    end
    
    FACE_ID --> EDIT_SINGLE
    FACE_ID --> EDIT_MULTI
    PROD_ID --> EDIT_SINGLE
    PROD_ID --> EDIT_MULTI
    TEXT_ID --> EDIT_SINGLE
    TEXT_ID --> EDIT_MULTI
    
    EDIT_SINGLE --> EDIT_BASE_M
    EDIT_MULTI --> EDIT_2509_M
    EDIT_MULTI --> EDIT_2511_M
```

### Face Identity Consistency

Face identity consistency enables preservation of a person's recognizable features while transforming pose, style, background, or other attributes.

**Capabilities:**
- **Portrait style transformation**: Converting real photos to Studio Ghibli, anime, or artistic styles while maintaining identity [Qwen-Image-Edit.md:11-12]()
- **Pose manipulation**: Changing body position, facial angle, or gesture while preserving facial features [Qwen-Image-Edit-2509.md:45-46]()
- **MBTI emoji generation**: Creating character-consistent emoji sets from a single mascot image [Qwen-Image-Edit.md:6-7]()
- **Old photo restoration**: Enhancing damaged photos while maintaining subject identity [Qwen-Image-Edit-2509.md:54-56]()

**2511 Enhancements:**
- **Multi-person consistency**: Improved preservation when editing group photos [README.md:483-486]()
- **Built-in LoRA integration**: Lighting and viewpoint LoRAs merged into base model for consistent results [README.md:488-501]()

**Code Reference:** [README.md:126-156]() demonstrates usage with `image` parameter and `true_cfg_scale` for consistency control.

### Product Identity Consistency

Product consistency maintains brand and visual characteristics when generating marketing materials or variations.

**Use Cases:**
- **Product poster generation**: Converting plain-background product photos to contextual posters [Qwen-Image-Edit-2509.md:61-62]()
- **Logo preservation**: Maintaining brand identity while changing product context [Qwen-Image-Edit-2509.md:64-65]()
- **Industrial design**: Batch product design with consistent identity across variations [README.md:503-516]()

### Text Identity Consistency

Text consistency allows modification of text content while preserving or controllably changing font attributes.

**Supported Modifications:**
- **Font type changes**: Sans-serif, serif, handwritten, artistic fonts [Qwen-Image-Edit-2509.md:68]()
- **Font color editing**: Changing specific letter colors or entire text color schemes [Qwen-Image-Edit-2509.md:69](), [Qwen-Image-Edit.md:18-19]()
- **Font material effects**: Applying metallic, glass, neon, or textured effects [Qwen-Image-Edit-2509.md:70]()
- **Precise text replacement**: Targeting specific words or characters for modification [Qwen-Image-Edit-2509.md:72-74]()

**Sources:** [Qwen-Image-Edit.md:3-7](), [Qwen-Image-Edit-2509.md:9-13](), [README.md:474-524]()

---

## Multi-Image Fusion

Multi-image fusion combines visual elements from multiple input images into a coherent output composition. This capability is exclusive to `QwenImageEditPlusPipeline` and was introduced in Qwen-Image-Edit-2509.

### Fusion Patterns

```mermaid
graph TB
    subgraph "Input Configurations"
        TWO_IMG["2-Image Input<br/>image list length 2"]
        THREE_IMG["3-Image Input<br/>image list length 3"]
    end
    
    subgraph "Fusion Categories"
        PP["Person + Person<br/>Group photo creation<br/>Character interaction"]
        PS["Person + Scene<br/>Background placement<br/>Context integration"]
        PO["Person + Object<br/>Product interaction<br/>Prop integration"]
        PC["Person + ControlNet<br/>Keypoint map<br/>Pose transfer"]
    end
    
    subgraph "Pipeline Processing"
        QIEP["QwenImageEditPlusPipeline"]
        IMG_LIST["image parameter<br/>Python list of PIL Images"]
        PROMPT["prompt parameter<br/>Fusion instruction"]
        OUTPUT["Fused output image"]
    end
    
    TWO_IMG --> PP
    TWO_IMG --> PS
    TWO_IMG --> PO
    TWO_IMG --> PC
    THREE_IMG --> PP
    THREE_IMG --> PS
    
    PP --> IMG_LIST
    PS --> IMG_LIST
    PO --> IMG_LIST
    PC --> IMG_LIST
    
    IMG_LIST --> QIEP
    PROMPT --> QIEP
    QIEP --> OUTPUT
```

### Two-Image Fusion

| Fusion Type | Description | Example Prompt Pattern |
|-------------|-------------|------------------------|
| **Person + Person** | Combine two subjects into single scene | "magician bear on left, alchemist bear on right" |
| **Person + Scene** | Place subject into background environment | "girl in front of mountain landscape" |
| **Person + Object** | Integrate subject with product/prop | "person holding the product from image 2" |
| **Person + ControlNet** | Apply pose/depth/edge map to subject | "change person's pose to match keypoint map" |

**Code Example:** [README.md:265-296]() demonstrates two-image fusion with `image: [image1, image2]` list parameter.

### Three-Image Fusion

Three-image fusion supports more complex compositions:
- **Three-person group scenes**: Creating coordinated multi-character compositions [Qwen-Image-Edit-2509.md:33-36]()
- **Person + Scene + Object**: Layered composition with subject, environment, and props
- **Multiple reference fusion**: Combining style, pose, and identity from different sources

**Optimal Performance:** Best results achieved with 1-3 input images [Qwen-Image-Edit-2509.md:7]()

**Sources:** [Qwen-Image-Edit-2509.md:6-8](), [Qwen-Image-Edit-2509.md:19-36](), [README.md:265-296]()

---

## Style Transfer and Artistic Rendering

Style transfer transforms the artistic rendering of image content while preserving semantic structure and composition. This capability operates in both generation and editing modes.

### Generation Mode Style Transfer

When using `QwenImagePipeline`, artistic style is specified directly in the text prompt:

**Supported Styles:**
- **Photorealistic**: High-fidelity realistic rendering
- **Impressionist**: Painterly brushstroke effects
- **Anime/Manga**: Japanese animation aesthetics
- **Studio Ghibli**: Specific anime studio style
- **Minimalist**: Simplified geometric design
- **Artistic paintings**: Various classical art styles

**Code Pattern:** Style keywords embedded in prompt parameter [README.md:91-92]()

### Editing Mode Style Transfer

When using `QwenImageEditPipeline` or `QwenImageEditPlusPipeline`, style is applied to existing image:

```mermaid
graph LR
    INPUT["Input Image<br/>Portrait photo"]
    STYLE_PROMPT["Style Instruction<br/>Transform to Studio Ghibli style"]
    PIPE["QwenImageEditPipeline"]
    OUTPUT["Styled Output<br/>Anime-style portrait"]
    
    INPUT --> PIPE
    STYLE_PROMPT --> PIPE
    PIPE --> OUTPUT
```

**Example Use Case:** Portrait to anime avatar conversion for virtual identity creation [Qwen-Image-Edit.md:11-12]()

### Style Consistency Considerations

When performing style transfer with identity preservation:
- Use higher `true_cfg_scale` values (3.5-5.0) for stronger style adherence
- Combine with character consistency for recognizable identity in new style
- Chain multiple edits for gradual style refinement

**Sources:** [Qwen-Image.md:5-7](), [Qwen-Image-Edit.md:11-12]()

---

## Novel View Synthesis

Novel view synthesis generates new viewpoints of objects or scenes from a single input image, enabling rotation, perspective change, and viewpoint transformation without 3D modeling.

### Rotation Capabilities

```mermaid
graph TB
    subgraph "Input"
        ORIG_VIEW["Original Viewpoint<br/>Single input image"]
    end
    
    subgraph "Rotation Operations"
        ROT_90["90° Rotation<br/>Side view generation"]
        ROT_180["180° Rotation<br/>Back view generation"]
        CUSTOM["Custom Angle<br/>Arbitrary viewpoint"]
    end
    
    subgraph "Pipeline Execution"
        EDIT_PIPE_NV["QwenImageEditPipeline<br/>or<br/>QwenImageEditPlusPipeline"]
        VIEW_PROMPT["Viewpoint instruction<br/>Rotate to back/side/angle"]
    end
    
    subgraph "Output"
        NEW_VIEW["Novel View Image<br/>Generated viewpoint"]
    end
    
    ORIG_VIEW --> EDIT_PIPE_NV
    ROT_90 --> VIEW_PROMPT
    ROT_180 --> VIEW_PROMPT
    CUSTOM --> VIEW_PROMPT
    VIEW_PROMPT --> EDIT_PIPE_NV
    EDIT_PIPE_NV --> NEW_VIEW
```

### Supported Transformations

| Transformation | Description | Prompt Example |
|----------------|-------------|----------------|
| **90° Rotation** | Quarter turn to side view | "Rotate the object 90 degrees to show the side" |
| **180° Rotation** | Full rotation to back view | "Show the back side of the object" |
| **Perspective Shift** | Change camera angle | "View from above" or "Low-angle view" |
| **Mirror View** | Horizontal flip with context | "Show the mirror reflection" |

**Technical Note:** 180° rotation capability is particularly notable as it requires the model to infer occluded geometry and textures [Qwen-Image-Edit.md:8-10]()

### 2511 Built-in Viewpoint LoRA

Qwen-Image-Edit-2511 integrates a viewpoint LoRA directly into the base model, improving novel view generation without additional tuning:

**Benefits:**
- Direct viewpoint generation without external LoRA loading
- Improved geometric consistency across view changes
- Better handling of complex object structure

**Example Usage:** [README.md:497-501]() demonstrates built-in viewpoint capability

**Sources:** [Qwen-Image-Edit.md:8-10](), [README.md:497-501]()

---

## Semantic vs Appearance Editing

Qwen-Image editing capabilities span two distinct paradigms with different preservation guarantees and use cases.

### Editing Paradigm Comparison

```mermaid
graph TB
    subgraph "Semantic Editing Paradigm"
        SEM_DEF["Definition:<br/>Modify content while<br/>preserving visual semantics"]
        SEM_OPS["Operations:<br/>Character consistency<br/>Novel view synthesis<br/>Style transfer<br/>IP creation"]
        SEM_PRESERVE["Preserves:<br/>Identity/character<br/>Semantic meaning<br/>Visual coherence"]
    end
    
    subgraph "Appearance Editing Paradigm"
        APP_DEF["Definition:<br/>Keep regions unchanged<br/>while modifying elements"]
        APP_OPS["Operations:<br/>Object addition/removal<br/>Background replacement<br/>Clothing change<br/>Inpainting"]
        APP_PRESERVE["Preserves:<br/>Pixel-level regions<br/>Spatial layout<br/>Unedited areas"]
    end
    
    subgraph "Implementation"
        BOTH_PIPE["Both paradigms use:<br/>QwenImageEditPipeline<br/>QwenImageEditPlusPipeline"]
        GUIDANCE["Control parameters:<br/>true_cfg_scale<br/>guidance_scale<br/>num_inference_steps"]
    end
    
    SEM_DEF --> SEM_OPS
    SEM_OPS --> SEM_PRESERVE
    APP_DEF --> APP_OPS
    APP_OPS --> APP_PRESERVE
    
    SEM_PRESERVE --> BOTH_PIPE
    APP_PRESERVE --> BOTH_PIPE
    BOTH_PIPE --> GUIDANCE
```

### Semantic Editing

**Definition:** Modify image content while preserving semantic identity and visual coherence, even if most pixels change.

**Key Characteristics:**
- High-level identity preservation (face, character, brand)
- Significant pixel-level changes acceptable
- Focus on semantic meaning over exact appearance

**Primary Use Cases:**

1. **IP Content Creation**: Generate variations of mascots, characters, or brand assets while maintaining recognizable identity [Qwen-Image-Edit.md:3-7]()

2. **MBTI Emoji Generation**: Create expression sets from single character input [Qwen-Image-Edit.md:6-7]()

3. **Novel View Synthesis**: Generate unseen viewpoints while preserving object identity [Qwen-Image-Edit.md:8-10]()

4. **Style Transformation**: Convert between artistic styles while maintaining subject [Qwen-Image-Edit.md:11-12]()

**Parameter Recommendations:**
- `true_cfg_scale`: 3.5-5.0 for stronger identity preservation
- `guidance_scale`: 1.0 (default for Edit-2509/2511)
- `num_inference_steps`: 40-50

### Appearance Editing

**Definition:** Modify specific image elements while keeping designated regions pixel-accurate and unchanged.

**Key Characteristics:**
- Precise spatial control over edited regions
- Unedited areas remain identical to input
- Focus on local modifications

**Primary Use Cases:**

1. **Object Addition**: Insert new elements with realistic integration (shadows, reflections) [Qwen-Image-Edit.md:13-15]()

2. **Object Removal**: Remove fine details like hair strands or small objects [Qwen-Image-Edit.md:16-17]()

3. **Text Color Modification**: Change specific letter colors precisely [Qwen-Image-Edit.md:18-19]()

4. **Background Replacement**: Swap environment while keeping subject unchanged [Qwen-Image-Edit.md:20-21]()

5. **Clothing Modification**: Change attire while preserving face and body [Qwen-Image-Edit.md:22]()

**Parameter Recommendations:**
- `true_cfg_scale`: 2.5-4.0 for balanced modification strength
- `guidance_scale`: 1.0-1.5 for spatial control
- `num_inference_steps`: 40-60 for detail preservation

### Hybrid Editing Operations

Many real-world editing tasks combine both paradigms:

**Text Editing in Posters:**
- Appearance editing: Precise replacement of text content
- Semantic editing: Maintaining overall poster aesthetic and layout
- Example: [Qwen-Image-Edit-2509.md:76-77]()

**Industrial Product Design:**
- Appearance editing: Material replacement on specific components
- Semantic editing: Maintaining product identity across variations
- Example: [README.md:503-516]()

**Sources:** [Qwen-Image-Edit.md:1-23](), [Qwen-Image-Edit-2509.md:76-77]()

---

## ControlNet Integration

Qwen-Image-Edit-2509 and later versions provide native support for ControlNet conditioning, enabling structure-guided image generation without external ControlNet adapters.

### Supported Control Types

| Control Type | Input Format | Use Case |
|--------------|-------------|----------|
| **Depth Map** | Grayscale depth image | Preserve 3D structure during editing |
| **Edge Map (Canny)** | Binary edge detection | Maintain object boundaries and contours |
| **Keypoint Map** | Skeleton keypoint annotations | Control human/animal pose |
| **Sketch** | Hand-drawn line art | Sketch-to-image generation |

### ControlNet Processing Flow

```mermaid
graph LR
    subgraph "Input Preparation"
        ORIG_IMG["Original Image"]
        CONTROL_GEN["ControlNet Preprocessor<br/>External tool"]
        CONTROL_MAP["Control Map<br/>Depth/Edge/Keypoint"]
    end
    
    subgraph "Pipeline Processing"
        IMG_LIST_CTL["image parameter<br/>List: original + control map"]
        EDIT_PROMPT_CTL["Editing instruction<br/>With ControlNet reference"]
        QIEP_CTL["QwenImageEditPlusPipeline"]
    end
    
    subgraph "Output"
        CONTROLLED_OUTPUT["Structure-controlled<br/>edited image"]
    end
    
    ORIG_IMG --> CONTROL_GEN
    CONTROL_GEN --> CONTROL_MAP
    ORIG_IMG --> IMG_LIST_CTL
    CONTROL_MAP --> IMG_LIST_CTL
    IMG_LIST_CTL --> QIEP_CTL
    EDIT_PROMPT_CTL --> QIEP_CTL
    QIEP_CTL --> CONTROLLED_OUTPUT
```

### Keypoint Pose Control

**Use Case:** Changing a person's pose while maintaining identity and appearance.

**Workflow:**
1. Extract keypoint map from target pose using pose estimation tool
2. Provide original portrait + keypoint map as image list to `QwenImageEditPlusPipeline`
3. Prompt describes desired pose: "Change the person's pose to match the keypoint map"
4. Model generates output with target pose while preserving identity

**Example:** [Qwen-Image-Edit-2509.md:30-31]() demonstrates pose transfer with keypoint control

### Edge and Sketch Control

**Use Case:** Sketch-to-image generation with structural guidance.

**Supported Scenarios:**
- Converting hand-drawn sketches to photorealistic images
- Maintaining line art structure during style application
- Preserving architectural/geometric constraints

**Examples:** [Qwen-Image-Edit-2509.md:81-84]() show sketch-based generation results

### Multi-Image ControlNet Fusion

ControlNet maps can be combined with multi-image fusion:

**Example Pattern:**
- Image 1: Source person portrait
- Image 2: Keypoint pose map
- Prompt: "Apply the pose from image 2 to the person in image 1"

This enables complex editing operations like pose transfer across subjects [Qwen-Image-Edit-2509.md:30-31]()

**Sources:** [Qwen-Image-Edit-2509.md:14](), [Qwen-Image-Edit-2509.md:30-31](), [Qwen-Image-Edit-2509.md:81-84]()

---

## Iterative Refinement and Chained Editing

Iterative refinement enables progressive correction and enhancement through multiple sequential editing passes. Each editing operation uses the previous output as input for the next step.

### Chained Editing Workflow

```mermaid
graph TB
    INITIAL["Initial Generation<br/>QwenImagePipeline<br/>or first edit"]
    
    EVAL1["Evaluate Output 1<br/>Identify issues"]
    EDIT1["Correction Pass 1<br/>QwenImageEditPipeline<br/>Fix major issues"]
    
    EVAL2["Evaluate Output 2<br/>Check refinement"]
    EDIT2["Correction Pass 2<br/>QwenImageEditPipeline<br/>Fix remaining details"]
    
    EVAL3["Evaluate Output 3<br/>Final check"]
    EDIT3["Correction Pass 3<br/>Fine-grained adjustments"]
    
    FINAL["Final Output<br/>Fully corrected image"]
    
    INITIAL --> EVAL1
    EVAL1 --> EDIT1
    EDIT1 --> EVAL2
    EVAL2 --> EDIT2
    EDIT2 --> EVAL3
    EVAL3 --> EDIT3
    EDIT3 --> FINAL
```

### Calligraphy Correction Example

The README demonstrates a multi-step calligraphy correction workflow [Qwen-Image-Edit.md:28-40]():

**Step 1: Initial Generation**
- Generate calligraphy artwork with text prompt
- Result contains character errors requiring correction

**Step 2: Region-Based Correction**
- Draw bounding boxes on incorrect characters
- Prompt: "Correct the character in the red box to '稽'"
- Model attempts correction but produces partial error

**Step 3: Fine-Grained Refinement**
- Target remaining incorrect component
- Prompt: "In the red box, replace '日' with '旨'"
- Model makes precise component-level correction

**Step 4-N: Iterative Fixes**
- Continue chaining edits until all errors resolved
- Each pass refines specific issues identified in previous output

### Refinement Strategies

| Strategy | Description | When to Use |
|----------|-------------|-------------|
| **Coarse-to-Fine** | Start with major changes, progressively refine details | Complex multi-issue corrections |
| **Component Isolation** | Target smallest possible regions in each pass | Precise text/element corrections |
| **Incremental Style** | Gradually apply style changes over multiple steps | Avoiding over-transformation |
| **Spatial Sectioning** | Correct different image regions in separate passes | Independent localized issues |

### Parameter Tuning for Iterations

**First Pass (Major Corrections):**
- Higher `true_cfg_scale` (4.0-5.0) for stronger changes
- Standard `num_inference_steps` (40-50)

**Later Passes (Fine Refinement):**
- Lower `true_cfg_scale` (2.5-3.5) for subtle adjustments
- Higher `num_inference_steps` (50-60) for detail preservation

**Seed Management:**
- Use same `generator` seed across passes for consistency
- Or vary seed if exploring alternative corrections

### Feedback Loop Pattern

**Code Pattern for Iterative Editing:**
```python
# Pseudo-code structure
current_image = initial_generation()
for iteration in range(max_iterations):
    issues = evaluate_image(current_image)
    if not issues:
        break
    edit_prompt = formulate_correction(issues)
    current_image = pipeline(
        image=current_image,
        prompt=edit_prompt,
        true_cfg_scale=adjust_cfg_for_iteration(iteration),
        num_inference_steps=50
    ).images[0]
final_result = current_image
```

This pattern is implicit in the user workflow but not explicitly coded in the repository examples.

**Sources:** [Qwen-Image-Edit.md:28-40]()

---

## Capability Matrix by Model Variant

The following table summarizes which capabilities are available in each model variant:

| Capability | Qwen-Image | Qwen-Image-2512 | Qwen-Image-Edit | Qwen-Image-Edit-2509 | Qwen-Image-Edit-2511 |
|------------|------------|-----------------|-----------------|----------------------|----------------------|
| **High-Fidelity Text Rendering** | ✓ | ✓ Enhanced | ✓ | ✓ | ✓ |
| **Face Consistency** | — | — | ✓ Basic | ✓ Enhanced | ✓ Multi-person |
| **Product Consistency** | — | — | ✓ | ✓ Enhanced | ✓ |
| **Text Consistency** | — | — | ✓ | ✓ Enhanced | ✓ |
| **Multi-Image Fusion (2 images)** | — | — | — | ✓ | ✓ |
| **Multi-Image Fusion (3 images)** | — | — | — | ✓ | ✓ |
| **Style Transfer (Generation)** | ✓ | ✓ | — | — | — |
| **Style Transfer (Editing)** | — | — | ✓ | ✓ | ✓ |
| **Novel View Synthesis** | — | — | ✓ | ✓ | ✓ Built-in LoRA |
| **Semantic Editing** | — | — | ✓ | ✓ | ✓ |
| **Appearance Editing** | — | — | ✓ | ✓ | ✓ |
| **ControlNet Support** | — | — | — | ✓ Native | ✓ Native |
| **Lighting Control** | — | — | — | — | ✓ Built-in LoRA |
| **Realistic Human Generation** | ✓ | ✓ Enhanced | — | — | — |
| **Fine Texture Detail** | ✓ | ✓ Enhanced | — | — | — |
| **Geometric Reasoning** | — | — | — | — | ✓ Enhanced |

**Pipeline Access:**
- Text-to-image capabilities accessed via `QwenImagePipeline` [README.md:78-120]()
- Single-image editing accessed via `QwenImageEditPipeline` [README.md:218-254]()
- Multi-image editing accessed via `QwenImageEditPlusPipeline` [README.md:126-156](), [README.md:265-296]()

**Sources:** [README.md:15-60](), [README.md:360-472](), [README.md:474-524]()

---

## Summary

The Qwen-Image model family provides a comprehensive capability set spanning generation and editing domains:

1. **Text Rendering**: Industry-leading Chinese and English text integration in images
2. **Consistency**: Face, product, and text identity preservation across transformations
3. **Multi-Image**: Fusion of multiple input images into coherent compositions
4. **Style Transfer**: Artistic rendering with identity preservation
5. **View Synthesis**: Novel viewpoint generation including 180° rotations
6. **Dual Paradigms**: Both semantic editing (identity preservation) and appearance editing (spatial precision)
7. **ControlNet**: Native structural guidance without external adapters
8. **Iterative Refinement**: Progressive correction through chained editing

These capabilities are distributed across model variants optimized for specific tasks, accessed through three primary pipeline classes (`QwenImagePipeline`, `QwenImageEditPipeline`, `QwenImageEditPlusPipeline`), and configurable via parameters like `true_cfg_scale`, `guidance_scale`, and `num_inference_steps`.

For detailed usage instructions and code examples, see [Core Usage](#2). For information about acceleration and optimization techniques, see [Acceleration Tools](#5.3).

**Sources:** [README.md:1-620](), [Qwen-Image.md:1-17](), [Qwen-Image-Edit.md:1-41](), [Qwen-Image-Edit-2509.md:1-88]()

---

# Page: Core Usage

# Core Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page covers the fundamental usage patterns for Qwen-Image pipelines, including both text-to-image generation and image editing operations. The system provides three primary pipeline classes from the `diffusers` library:

- **`QwenImagePipeline`**: Text-to-image generation (used by Qwen-Image-2512)
- **`QwenImageEditPipeline`**: Single-image editing (Qwen-Image-Edit)
- **`QwenImageEditPlusPipeline`**: Multi-image editing (Qwen-Image-Edit-2509, Qwen-Image-Edit-2511)

For detailed documentation of specific pipelines, see:
- [Text-to-Image Pipeline](#2.1) for `QwenImagePipeline` usage
- [Image Editing Pipelines](#2.2) for `QwenImageEditPipeline` and `QwenImageEditPlusPipeline`
- [Configuration and Parameters](#2.3) for comprehensive parameter reference

For prompt enhancement features, see [Prompt Enhancement](#3). For production deployment patterns, see [Multi-GPU Deployment](#4).

## Pipeline Architecture Overview

All Qwen-Image pipelines follow a standard diffusion workflow: initialize the pipeline with `from_pretrained()`, configure device and dtype, then invoke the pipeline with task-specific parameters.

### Pipeline Class Hierarchy

```mermaid
graph TB
    DiffusionPipeline["diffusers.DiffusionPipeline<br/>(Base Class)"]
    
    QwenImagePipeline["QwenImagePipeline<br/>Text-to-Image"]
    QwenImageEditPipeline["QwenImageEditPipeline<br/>Single Image Edit"]
    QwenImageEditPlusPipeline["QwenImageEditPlusPipeline<br/>Multi-Image Edit"]
    
    DiffusionPipeline --> QwenImagePipeline
    DiffusionPipeline --> QwenImageEditPipeline
    DiffusionPipeline --> QwenImageEditPlusPipeline
    
    T2I_2512["Qwen/Qwen-Image-2512"]
    T2I_BASE["Qwen/Qwen-Image"]
    EDIT_BASE["Qwen/Qwen-Image-Edit"]
    EDIT_2509["Qwen/Qwen-Image-Edit-2509"]
    EDIT_2511["Qwen/Qwen-Image-Edit-2511"]
    
    QwenImagePipeline --> T2I_2512
    QwenImagePipeline --> T2I_BASE
    QwenImageEditPipeline --> EDIT_BASE
    QwenImageEditPlusPipeline --> EDIT_2509
    QwenImageEditPlusPipeline --> EDIT_2511
```

Sources: [README.md:73-156]()

### Core Workflow Pattern

```mermaid
flowchart LR
    A["from_pretrained()"] --> B["Device Setup<br/>torch_dtype<br/>device"]
    B --> C["to(device)"]
    C --> D{"Task Type"}
    D -->|"Text-to-Image"| E["QwenImagePipeline.__call__()<br/>prompt<br/>width, height<br/>num_inference_steps<br/>true_cfg_scale"]
    D -->|"Image Editing"| F["QwenImageEditPlusPipeline.__call__()<br/>image<br/>prompt<br/>guidance_scale<br/>true_cfg_scale"]
    E --> G["images[0]"]
    F --> G
    G --> H["save()"]
```

Sources: [README.md:73-156]()
</thinking>

## Text-to-Image Pipeline (`QwenImagePipeline`)

The `QwenImagePipeline` class handles text-to-image generation for Qwen-Image-2512 and the base Qwen-Image model.

### Text-to-Image Initialization and Generation

```mermaid
flowchart TD
    A["QwenImagePipeline.from_pretrained()<br/>model_id: str<br/>torch_dtype: torch.dtype"] --> B["Device Detection<br/>torch.cuda.is_available()"]
    B --> C{"CUDA Available?"}
    C -->|"Yes"| D["torch_dtype = torch.bfloat16<br/>device = 'cuda'"]
    C -->|"No"| E["torch_dtype = torch.float32<br/>device = 'cpu'"]
    D --> F["pipe.to(device)"]
    E --> F
    F --> G["pipeline.__call__()<br/>prompt: str<br/>negative_prompt: str<br/>width: int<br/>height: int<br/>num_inference_steps: int<br/>true_cfg_scale: float<br/>generator: torch.Generator"]
    G --> H["output.images[0]<br/>PIL.Image"]
```

The basic pattern for text-to-image generation:

| Step | Code Entity | Parameters |
|------|-------------|------------|
| Load | `QwenImagePipeline.from_pretrained()` | `"Qwen/Qwen-Image-2512"`, `torch_dtype` |
| Configure | `pipe.to(device)` | `"cuda"` or `"cpu"` |
| Generate | `pipe(prompt, ...)` | `prompt`, `width`, `height`, `num_inference_steps`, `true_cfg_scale`, `generator` |
| Output | `.images[0]` | `PIL.Image` object |

Sources: [README.md:73-121]()
</thinking>

## Image Editing Pipelines

The image editing workflow uses either `QwenImageEditPipeline` (single image) or `QwenImageEditPlusPipeline` (multi-image support).

### Image Editing Pipeline Architecture

```mermaid
flowchart TB
    A["QwenImageEditPlusPipeline.from_pretrained()<br/>'Qwen/Qwen-Image-Edit-2511'<br/>torch_dtype=torch.bfloat16"] --> B["pipe.to('cuda')"]
    B --> C["pipeline.__call__()"]
    
    D["image: List[PIL.Image]<br/>or PIL.Image"] --> C
    E["prompt: str"] --> C
    F["generator: torch.Generator<br/>torch.manual_seed(seed)"] --> C
    G["true_cfg_scale: float<br/>default: 4.0"] --> C
    H["guidance_scale: float<br/>default: 1.0"] --> C
    I["num_inference_steps: int<br/>default: 40"] --> C
    J["negative_prompt: str"] --> C
    K["num_images_per_prompt: int"] --> C
    
    C --> L["output.images[0]<br/>PIL.Image"]
```

### Pipeline Comparison

| Pipeline Class | Input Type | Model Versions | Key Parameters |
|----------------|------------|----------------|----------------|
| `QwenImageEditPipeline` | Single `PIL.Image` | Qwen-Image-Edit | `image`, `prompt`, `true_cfg_scale`, `num_inference_steps` |
| `QwenImageEditPlusPipeline` | `List[PIL.Image]` | Qwen-Image-Edit-2509, Qwen-Image-Edit-2511 | `image` (list), `prompt`, `true_cfg_scale`, `guidance_scale`, `num_inference_steps` |

Sources: [README.md:124-156](), [README.md:218-296]()

## Common Configuration Pattern

All pipelines share a common initialization pattern for device and dtype configuration.

### Device and Dtype Configuration Flow

```mermaid
flowchart TD
    A["Pipeline Class"] --> B["from_pretrained(model_id, torch_dtype)"]
    B --> C["torch.cuda.is_available()"]
    
    C --> D{"GPU Available?"}
    D -->|"True"| E["torch_dtype = torch.bfloat16<br/>device = 'cuda'"]
    D -->|"False"| F["torch_dtype = torch.float32<br/>device = 'cpu'"]
    
    E --> G["pipe.to(device)"]
    F --> G
    
    G --> H["Configured Pipeline Instance"]
    
    I["Model IDs:<br/>Qwen/Qwen-Image-2512<br/>Qwen/Qwen-Image-Edit-2511<br/>Qwen/Qwen-Image-Edit-2509<br/>Qwen/Qwen-Image<br/>Qwen/Qwen-Image-Edit"] --> B
```

### Standard Configuration Table

| Configuration | Torch Dtype | Device | Memory Usage | Speed |
|---------------|-------------|--------|--------------|-------|
| GPU (Recommended) | `torch.bfloat16` | `"cuda"` | Lower VRAM | Fast |
| CPU (Fallback) | `torch.float32` | `"cpu"` | Higher RAM | Slow |

The configuration pattern is consistent across all pipeline classes:

```python
# Pattern used in README.md:81-88 for T2I
if torch.cuda.is_available():
    torch_dtype = torch.bfloat16
    device = "cuda"
else:
    torch_dtype = torch.float32
    device = "cpu"

pipe = PipelineClass.from_pretrained(model_id, torch_dtype=torch_dtype).to(device)
```

Sources: [README.md:81-88](), [README.md:134-138](), [README.md:230-234]()
</str>

<old_str>
## Image Generation Workflow

The generation process uses the configured pipeline with specific parameters for quality control and output formatting.

### Generation Parameter Flow

```mermaid
flowchart TB
    A["Base Prompt"] --> B["positive_magic Selection"]
    B --> C["Language Detection"]
    C --> D{"Language?"}
    D -->|"English"| E["positive_magic['en']<br/>'Ultra HD, 4K, cinematic composition.'"]
    D -->|"Chinese"| F["positive_magic['zh']<br/>'超清，4K，电影级构图'"]
    
    E --> G["Enhanced Prompt"]
    F --> G
    
    H["aspect_ratios dict"] --> I["Width/Height Selection"]
    I --> J["Generation Parameters"]
    
    G --> J
    K["negative_prompt = ' '"] --> J
    L["num_inference_steps = 50"] --> J
    M["true_cfg_scale = 4.0"] --> J
    N["torch.Generator(device).manual_seed(42)"] --> J
    
    J --> O["pipe() Call"]
    O --> P["Generated Image"]
    P --> Q["image.save()"]
```

### Standard Aspect Ratios

The system provides predefined aspect ratios for common use cases:

| Ratio | Dimensions | Use Case |
|-------|------------|----------|
| `"1:1"` | (1328, 1328) | Square format |
| `"16:9"` | (1664, 928) | Widescreen |
| `"9:16"` | (928, 1664) | Portrait/mobile |
| `"4:3"` | (1472, 1104) | Traditional format |
| `"3:4"` | (1104, 1472) | Portrait traditional |
| `"3:2"` | (1584, 1056) | Photography standard |
| `"2:3"` | (1056, 1584) | Portrait photography |

Sources: [README.md:59-94]()
</str>
<new_str>
## Parameter Configuration

Both text-to-image and editing pipelines accept specific parameter sets through their `__call__()` methods.

### Parameter Mapping by Pipeline

```mermaid
flowchart TD
    subgraph "QwenImagePipeline Parameters"
        T2I_PROMPT["prompt: str"]
        T2I_NEG["negative_prompt: str"]
        T2I_WIDTH["width: int"]
        T2I_HEIGHT["height: int"]
        T2I_STEPS["num_inference_steps: int<br/>default: 50"]
        T2I_CFG["true_cfg_scale: float<br/>default: 4.0"]
        T2I_GEN["generator: torch.Generator"]
    end
    
    subgraph "QwenImageEditPlusPipeline Parameters"
        EDIT_IMAGE["image: List[PIL.Image]<br/>or PIL.Image"]
        EDIT_PROMPT["prompt: str"]
        EDIT_NEG["negative_prompt: str"]
        EDIT_STEPS["num_inference_steps: int<br/>default: 40"]
        EDIT_TRUE_CFG["true_cfg_scale: float<br/>default: 4.0"]
        EDIT_GUIDE_CFG["guidance_scale: float<br/>default: 1.0"]
        EDIT_GEN["generator: torch.Generator"]
        EDIT_NUM["num_images_per_prompt: int"]
    end
    
    T2I_PROMPT --> A["pipeline.__call__()"]
    T2I_NEG --> A
    T2I_WIDTH --> A
    T2I_HEIGHT --> A
    T2I_STEPS --> A
    T2I_CFG --> A
    T2I_GEN --> A
    
    EDIT_IMAGE --> B["pipeline.__call__()"]
    EDIT_PROMPT --> B
    EDIT_NEG --> B
    EDIT_STEPS --> B
    EDIT_TRUE_CFG --> B
    EDIT_GUIDE_CFG --> B
    EDIT_GEN --> B
    EDIT_NUM --> B
    
    A --> C["output.images"]
    B --> C
```

### Standard Aspect Ratios for Text-to-Image

The aspect ratio dictionary defines supported width/height combinations:

| Ratio Key | Dimensions (width, height) | Use Case |
|-----------|---------------------------|----------|
| `"1:1"` | (1328, 1328) | Square format |
| `"16:9"` | (1664, 928) | Widescreen |
| `"9:16"` | (928, 1664) | Portrait/mobile |
| `"4:3"` | (1472, 1104) | Traditional format |
| `"3:4"` | (1104, 1472) | Portrait traditional |
| `"3:2"` | (1584, 1056) | Photography standard |
| `"2:3"` | (1056, 1584) | Portrait photography |

These dimensions are used in text-to-image generation via the `width` and `height` parameters:

```python
# Pattern from README.md:97-107
aspect_ratios = {
    "1:1": (1328, 1328),
    "16:9": (1664, 928),
    "9:16": (928, 1664),
    # ... more ratios
}

width, height = aspect_ratios["16:9"]
```

Sources: [README.md:97-107](), [README.md:193-201]()

## Image Generation Workflow

The generation process uses the configured pipeline with specific parameters for quality control and output formatting.

### Generation Parameter Flow

```mermaid
flowchart TB
    A["Base Prompt"] --> B["positive_magic Selection"]
    B --> C["Language Detection"]
    C --> D{"Language?"}
    D -->|"English"| E["positive_magic['en']<br/>'Ultra HD, 4K, cinematic composition.'"]
    D -->|"Chinese"| F["positive_magic['zh']<br/>'超清，4K，电影级构图'"]
    
    E --> G["Enhanced Prompt"]
    F --> G
    
    H["aspect_ratios dict"] --> I["Width/Height Selection"]
    I --> J["Generation Parameters"]
    
    G --> J
    K["negative_prompt = ' '"] --> J
    L["num_inference_steps = 50"] --> J
    M["true_cfg_scale = 4.0"] --> J
    N["torch.Generator(device).manual_seed(42)"] --> J
    
    J --> O["pipe() Call"]
    O --> P["Generated Image"]
    P --> Q["image.save()"]
```

### Standard Aspect Ratios

The system provides predefined aspect ratios for common use cases:

| Ratio | Dimensions | Use Case |
|-------|------------|----------|
| `"1:1"` | (1328, 1328) | Square format |
| `"16:9"` | (1664, 928) | Widescreen |
| `"9:16"` | (928, 1664) | Portrait/mobile |
| `"4:3"` | (1472, 1104) | Traditional format |
| `"3:4"` | (1104, 1472) | Portrait traditional |
| `"3:2"` | (1584, 1056) | Photography standard |
| `"2:3"` | (1056, 1584) | Portrait photography |

Sources: [README.md:59-94]()

## Device and Performance Considerations

### Memory and Device Management

The pipeline automatically handles device placement and memory optimization based on available hardware:

```mermaid
flowchart TD
    A["System Check"] --> B{"torch.cuda.is_available()"}
    B -->|"True"| C["CUDA Pipeline"]
    B -->|"False"| D["CPU Pipeline"]
    
    C --> E["torch_dtype = torch.bfloat16"]
    C --> F["device = 'cuda'"]
    C --> G["GPU Memory Optimization"]
    
    D --> H["torch_dtype = torch.float32"]
    D --> I["device = 'cpu'"]
    D --> J["CPU Memory Management"]
    
    E --> K["Pipeline Configuration"]
    F --> K
    G --> K
    H --> K
    I --> K
    J --> K
    
    K --> L["Optimized Generation"]
```

### Performance Characteristics

| Configuration | Memory Usage | Generation Speed | Quality |
|---------------|--------------|------------------|---------|
| CUDA + bfloat16 | Lower GPU memory | Faster | High |
| CPU + float32 | Higher system RAM | Slower | High |

The `torch.Generator` with manual seed ensures reproducible results across runs, essential for consistent output during development and testing.

Sources: [README.md:49-91]()

---

# Page: Text-to-Image Pipeline

# Text-to-Image Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/examples/generate_w_prompt_enhance.py](src/examples/generate_w_prompt_enhance.py)

</details>



## Overview

This document provides technical documentation for the `QwenImagePipeline` class, which implements the text-to-image generation interface for Qwen-Image models. The pipeline is built on the Hugging Face Diffusers library and provides a standardized API for loading models, configuring generation parameters, and producing images from text prompts.

The `QwenImagePipeline` is specifically designed for Qwen-Image-2512 and the original Qwen-Image model. For image editing capabilities, see page 2.2 (Image Editing Pipelines). For comprehensive parameter configuration details, see page 2.3 (Configuration and Parameters). For prompt optimization features, see page 3 (Prompt Enhancement).

Sources: [README.md:73-121](), [README.md:161-216]()

## QwenImagePipeline Architecture

The `QwenImagePipeline` class serves as the primary interface for text-to-image generation, orchestrating the interaction between user code and the underlying 20B MMDiT model. The pipeline inherits from the Diffusers library's base `DiffusionPipeline` class and implements Qwen-specific configuration and generation logic.

**QwenImagePipeline Component Architecture**

```mermaid
graph TB
    subgraph "QwenImagePipeline Class"
        A["from_pretrained()"] --> B["QwenImagePipeline Instance"]
        B --> C["to(device)"]
        B --> D["__call__()"]
        B --> E["enable_model_cpu_offload()"]
    end
    
    subgraph "Model Components"
        F["Qwen-Image-2512 MMDiT"]
        G["Text Encoder"]
        H["VAE Decoder"]
        I["Flow Matching Scheduler"]
    end
    
    subgraph "Generation Parameters"
        J["prompt"]
        K["negative_prompt"]
        L["width, height"]
        M["num_inference_steps"]
        N["true_cfg_scale"]
        O["generator"]
    end
    
    A --> F
    A --> G
    A --> H
    A --> I
    
    D --> J
    D --> K
    D --> L
    D --> M
    D --> N
    D --> O
    
    D --> P["PIL Image Output"]
```

Sources: [README.md:77-121](), [src/examples/generate_w_prompt_enhance.py:1-32]()

## Pipeline Initialization

### Loading the Model

The `QwenImagePipeline.from_pretrained()` class method loads the model weights and initializes all required components. The method accepts a model identifier (either a Hugging Face Hub repository path or local directory) and configuration parameters.

**Model Identifiers:**
- `Qwen/Qwen-Image-2512` - Latest model (December 2024) with enhanced human realism and texture quality
- `Qwen/Qwen-Image` - Original model (August 2024)

**Basic Initialization Pattern:**

```python
from diffusers import QwenImagePipeline
import torch

pipe = QwenImagePipeline.from_pretrained(
    "Qwen/Qwen-Image-2512",
    torch_dtype=torch.bfloat16
).to("cuda")
```

**Initialization Parameters:**

| Parameter | Type | Purpose | Recommended Value |
|-----------|------|---------|-------------------|
| `model_name` | `str` | Model repository or path | `"Qwen/Qwen-Image-2512"` |
| `torch_dtype` | `torch.dtype` | Precision configuration | `torch.bfloat16` (CUDA), `torch.float32` (CPU) |

Sources: [README.md:77-88](), [src/examples/generate_w_prompt_enhance.py:6-7](), [README.md:169-179]()

### Device Configuration

The pipeline follows standard PyTorch device configuration patterns. The `to(device)` method assigns the pipeline and all its components to the specified device.

**Recommended Device Configuration Logic:**

```mermaid
flowchart TD
    A["torch.cuda.is_available()"] --> B{"CUDA Available?"}
    B -->|Yes| C["torch_dtype = torch.bfloat16<br/>device = cuda"]
    B -->|No| D["torch_dtype = torch.float32<br/>device = cpu"]
    C --> E["QwenImagePipeline.from_pretrained(..., torch_dtype)"]
    D --> E
    E --> F["pipe.to(device)"]
    F --> G["Pipeline Ready for Inference"]
```

**Complete Initialization Example:**

```python
if torch.cuda.is_available():
    torch_dtype = torch.bfloat16
    device = "cuda"
else:
    torch_dtype = torch.float32
    device = "cpu"

pipe = QwenImagePipeline.from_pretrained(
    "Qwen/Qwen-Image-2512",
    torch_dtype=torch_dtype
).to(device)
```

Sources: [README.md:81-88](), [README.md:172-177]()

## Generation Parameters

The `QwenImagePipeline` is callable and accepts generation parameters through its `__call__()` method. The method returns a `DiffusionPipelineOutput` object containing the generated images.

### Core Parameters

**Parameter Reference Table:**

| Parameter | Type | Description | Default | Recommended |
|-----------|------|-------------|---------|-------------|
| `prompt` | `str` | Text description of desired image | Required | Enhanced with prompt_utils |
| `negative_prompt` | `str` | Text describing undesired attributes | `None` | `" "` (single space) |
| `width` | `int` | Image width in pixels | `1328` | From aspect_ratios dict |
| `height` | `int` | Image height in pixels | `1328` | From aspect_ratios dict |
| `num_inference_steps` | `int` | Number of denoising steps | `50` | `50` for quality |
| `true_cfg_scale` | `float` | Classifier-free guidance strength | `4.0` | `4.0` |
| `generator` | `torch.Generator` | Random number generator for reproducibility | `None` | Set seed for reproducibility |

### Parameter Details

**prompt**: The main text input describing the desired image. Should be detailed and specific. Can be in English or Chinese. For optimal results, use the prompt enhancement tools described in page 3.

**negative_prompt**: Describes attributes to avoid in generation. Recommended value is a single space `" "` rather than `None` for stable generation. For Qwen-Image-2512, example negative prompts include quality warnings like "低分辨率，低画质，肢体畸形" (low resolution, low quality, deformed limbs).

**width, height**: Dimensions must match supported aspect ratios. See Aspect Ratio Configuration below.

**num_inference_steps**: Controls generation quality vs speed tradeoff. Higher values (50) produce better quality. Lower values (20-30) generate faster with reduced quality.

**true_cfg_scale**: Controls adherence to prompt guidance. Values of 4.0-5.0 provide good balance. Higher values increase prompt adherence but may reduce diversity.

**generator**: PyTorch random number generator for reproducible outputs. Initialize with `torch.Generator(device="cuda").manual_seed(seed)`.

Sources: [README.md:109-117](), [README.md:205-213](), [src/examples/generate_w_prompt_enhance.py:23-30]()

### Generation Method Invocation

**Standard Generation Call:**

```python
image = pipe(
    prompt=prompt,
    negative_prompt=negative_prompt,
    width=width,
    height=height,
    num_inference_steps=50,
    true_cfg_scale=4.0,
    generator=torch.Generator(device="cuda").manual_seed(42)
).images[0]
```

The method returns a `DiffusionPipelineOutput` object. Access the generated image via the `.images[0]` attribute, which returns a PIL Image object.

Sources: [README.md:109-117](), [src/examples/generate_w_prompt_enhance.py:23-30]()

## Aspect Ratio Configuration

The `QwenImagePipeline` supports multiple predefined aspect ratios optimized for the Qwen-Image model architecture. The model is trained on specific resolution configurations, and using these predefined dimensions ensures optimal generation quality.

### Supported Aspect Ratios

**Aspect Ratio Dimension Mapping:**

| Aspect Ratio | Width | Height | Use Case |
|--------------|-------|--------|----------|
| 1:1 | 1328 | 1328 | Square images, portraits, product photos |
| 16:9 | 1664 | 928 | Widescreen, landscape scenes, cinematic |
| 9:16 | 928 | 1664 | Vertical, mobile-first, portrait orientation |
| 4:3 | 1472 | 1104 | Standard photo, moderate landscape |
| 3:4 | 1104 | 1472 | Portrait photos, vertical compositions |
| 3:2 | 1584 | 1056 | Classic photography ratio |
| 2:3 | 1056 | 1584 | Portrait, magazine layout |

**Implementation Pattern:**

```python
aspect_ratios = {
    "1:1": (1328, 1328),
    "16:9": (1664, 928),
    "9:16": (928, 1664),
    "4:3": (1472, 1104),
    "3:4": (1104, 1472),
    "3:2": (1584, 1056),
    "2:3": (1056, 1584),
}

# Select aspect ratio
width, height = aspect_ratios["16:9"]

# Use in generation
image = pipe(
    prompt=prompt,
    width=width,
    height=height,
    ...
).images[0]
```

Sources: [README.md:96-107](), [README.md:192-201](), [src/examples/generate_w_prompt_enhance.py:10-16]()

## Complete Generation Workflow

The text-to-image generation process follows a standard pattern: initialize pipeline, configure parameters, generate image, and save output.

### Basic Workflow

**End-to-End Generation Process:**

```mermaid
flowchart TD
    A["Import QwenImagePipeline"] --> B["from_pretrained()"]
    B --> C["Configure torch_dtype"]
    C --> D["Assign to device with to()"]
    D --> E["Define prompt"]
    E --> F["Select aspect_ratios"]
    F --> G["Configure generation parameters"]
    G --> H["Call pipe() with parameters"]
    H --> I["Extract .images[0]"]
    I --> J["Save with .save()"]
```

**Complete Code Example:**

```python
from diffusers import QwenImagePipeline
import torch

# Step 1: Initialize pipeline
pipe = QwenImagePipeline.from_pretrained(
    "Qwen/Qwen-Image-2512",
    torch_dtype=torch.bfloat16
).to("cuda")

# Step 2: Configure prompts
prompt = "A coffee shop entrance features a chalkboard sign..."
negative_prompt = "低分辨率，低画质，肢体畸形"

# Step 3: Select dimensions
aspect_ratios = {
    "1:1": (1328, 1328),
    "16:9": (1664, 928),
}
width, height = aspect_ratios["16:9"]

# Step 4: Generate image
image = pipe(
    prompt=prompt,
    negative_prompt=negative_prompt,
    width=width,
    height=height,
    num_inference_steps=50,
    true_cfg_scale=4.0,
    generator=torch.Generator(device="cuda").manual_seed(42)
).images[0]

# Step 5: Save output
image.save("example.png")
```

Sources: [README.md:77-121](), [src/examples/generate_w_prompt_enhance.py:1-32]()

### Internal Pipeline Flow

**Generation Data Flow:**

```mermaid
flowchart TD
    A["User Input:<br/>prompt, width, height, etc."] --> B["QwenImagePipeline.__call__()"]
    B --> C["Text Encoder<br/>Process prompt"]
    B --> D["Validate dimensions"]
    B --> E["Configure CFG<br/>true_cfg_scale"]
    
    C --> F["Text Embeddings"]
    D --> G["Latent Space<br/>Initialization"]
    E --> H["Guidance Setup"]
    
    F --> I["MMDiT Model<br/>20B Parameters"]
    G --> I
    H --> I
    
    I --> J["Flow Matching Scheduler<br/>num_inference_steps iterations"]
    J --> K["VAE Decoder<br/>Latent to pixel"]
    K --> L["PIL Image<br/>.images[0]"]
```

Sources: [README.md:109-117](), [src/examples/generate_w_prompt_enhance.py:23-30]()

## Integration Points

The `DiffusionPipeline` integrates with several system components through well-defined interfaces:

### Prompt Enhancement Integration

```python
from tools.prompt_utils import rewrite
prompt = rewrite(prompt)  # External prompt enhancement
image = pipe(prompt=prompt, ...)
```

### Aspect Ratio Configuration

The pipeline supports predefined aspect ratios through dimension parameters:

```python
aspect_ratios = {
    "1:1": (1328, 1328),
    "16:9": (1664, 928),
    "9:16": (928, 1664),
    "4:3": (1472, 1104),
    "3:4": (1104, 1472),
    "3:2": (1584, 1056),
    "2:3": (1056, 1584),
}
```

### Multi-GPU Deployment Interface

```mermaid
graph TB
    subgraph "Multi-GPU Architecture"
        A["Task Queue"] --> B["GPU Worker 1"]
        A --> C["GPU Worker 2"]
        A --> D["GPU Worker N"]
    end
    
    subgraph "Worker Process"
        B --> E["DiffusionPipeline.from_pretrained()"]
        E --> F["pipe.to(gpu_device)"]
        F --> G["pipe(generation_params)"]
    end
    
    G --> H["Result Aggregation"]
    C --> H
    D --> H
    
    style A fill:#f9f9f9
    style E fill:#e1f5fe
    style H fill:#e8f5e8
```

**Multi-GPU Pipeline Deployment**

Sources: [README.md:71-94](), [src/examples/generate_w_prompt_enhance.py:6-7](), [README.md:139-158]()

## Error Handling and Validation

The `DiffusionPipeline` implements standard PyTorch error handling patterns:

- **Device Compatibility**: Automatic fallback from CUDA to CPU when GPU unavailable
- **Memory Management**: Built-in memory optimization for large model inference  
- **Parameter Validation**: Input validation for dimensions, steps, and scale parameters
- **Generator Seeding**: Reproducible generation through manual seed control

Sources: [README.md:48-57](), [README.md:83-91]()

---

# Page: Image Editing Pipelines

# Image Editing Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Qwen-Image-Edit-2509.md](Qwen-Image-Edit-2509.md)
- [Qwen-Image-Edit.md](Qwen-Image-Edit.md)
- [README.md](README.md)
- [src/examples/edit_demo.py](src/examples/edit_demo.py)

</details>



This document covers the image editing pipeline classes used in Qwen-Image: `QwenImageEditPipeline` for single-image editing and `QwenImageEditPlusPipeline` for multi-image editing. These pipelines enable semantic and appearance editing of images through text instructions, including character consistency preservation, style transfer, novel view synthesis, and precise text editing.

For text-to-image generation workflows, see [Text-to-Image Pipeline](#2.1). For configuration details and parameter tuning, see [Configuration and Parameters](#2.3).

**Sources:** [README.md:124-296]()

---

## Pipeline Classes Overview

Qwen-Image provides two distinct pipeline classes for image editing tasks, each designed for different input scenarios:

| Pipeline Class | Model Versions | Input Support | Primary Use Cases |
|----------------|---------------|---------------|-------------------|
| `QwenImageEditPipeline` | Qwen-Image-Edit | Single image | Basic editing, style transfer, object modification |
| `QwenImageEditPlusPipeline` | Qwen-Image-Edit-2509, Qwen-Image-Edit-2511 | Single or multiple images | Multi-image fusion, enhanced consistency, ControlNet support |

Both classes inherit from the `diffusers` library's `DiffusionPipeline` base class and implement the Multimodal Diffusion Transformer (MMDiT) architecture specialized for instruction-following image editing.

**Key architectural differences:**
- `QwenImageEditPipeline` processes a single PIL Image input
- `QwenImageEditPlusPipeline` accepts either a single image or a list of images, enabling fusion scenarios like "person + person", "person + scene", or "person + product + background"

**Sources:** [README.md:218-296](), [edit_demo.py:7,15]()

---

## Pipeline Initialization and Model Loading

### QwenImageEditPipeline Initialization

The single-image editing pipeline is loaded using the standard `from_pretrained` pattern:

```python
from diffusers import QwenImageEditPipeline
import torch

pipeline = QwenImageEditPipeline.from_pretrained(
    "Qwen/Qwen-Image-Edit",
    torch_dtype=torch.bfloat16
)
pipeline.to('cuda')
```

**Model identifier:** `Qwen/Qwen-Image-Edit` (HuggingFace) or `Qwen/Qwen-Image-Edit` (ModelScope)

**Recommended precision:** `torch.bfloat16` for optimal memory usage and performance

**Sources:** [README.md:230-234](), [edit_demo.py:11-15]()

### QwenImageEditPlusPipeline Initialization

The multi-image editing pipeline supports two model versions with progressive improvements:

```python
from diffusers import QwenImageEditPlusPipeline
import torch

# For Qwen-Image-Edit-2509 (multi-image support)
pipeline = QwenImageEditPlusPipeline.from_pretrained(
    "Qwen/Qwen-Image-Edit-2509",
    torch_dtype=torch.bfloat16
)

# For Qwen-Image-Edit-2511 (enhanced consistency)
pipeline = QwenImageEditPlusPipeline.from_pretrained(
    "Qwen/Qwen-Image-Edit-2511",
    torch_dtype=torch.bfloat16
)

pipeline.to('cuda')
pipeline.set_progress_bar_config(disable=None)
```

**Model evolution:**
- **Qwen-Image-Edit-2509 (September 2024):** Initial multi-image support, improved single-image consistency, native ControlNet integration
- **Qwen-Image-Edit-2511 (December 2024):** Enhanced character consistency, built-in LoRA support (lighting, viewpoint), improved geometric reasoning

**Sources:** [README.md:134-138,273-277]()

---

## Input Handling Architecture

### Single Image Input (QwenImageEditPipeline)

```mermaid
graph LR
    PIL_IMG["PIL Image<br/>(RGB format)"]
    PIPELINE["QwenImageEditPipeline"]
    PREPROCESSOR["Image Preprocessor<br/>(Resize, Normalize)"]
    ENCODER["Image Encoder<br/>(MMDiT)"]
    
    PIL_IMG --> PIPELINE
    PIPELINE --> PREPROCESSOR
    PREPROCESSOR --> ENCODER
    
    PROMPT["Text Prompt<br/>(edit instruction)"]
    TEXT_ENCODER["Text Encoder<br/>(T5/CLIP)"]
    
    PROMPT --> PIPELINE
    PIPELINE --> TEXT_ENCODER
    
    ENCODER --> DENOISING["Denoising Process<br/>(num_inference_steps)"]
    TEXT_ENCODER --> DENOISING
    
    DENOISING --> OUTPUT["Output Image<br/>(PIL Image)"]
```

**Input format:** Single `PIL.Image` object in RGB mode

**Example from demo:**
```python
image = Image.open("./input.png").convert("RGB")
prompt = "Change the rabbit's color to purple, with a flash light background."

output = pipeline(
    image=image,
    prompt=prompt,
    # ... additional parameters
)
```

**Sources:** [README.md:236-253](), [edit_demo.py:53-61]()

### Multi-Image Input (QwenImageEditPlusPipeline)

```mermaid
graph TB
    subgraph "Input Layer"
        IMG1["Image 1<br/>(Person/Product)"]
        IMG2["Image 2<br/>(Scene/Object)"]
        IMG3["Image 3<br/>(Optional)"]
        IMGLIST["Image List<br/>[img1, img2, img3]"]
    end
    
    subgraph "Pipeline Processing"
        CONCAT["Image Concatenation<br/>(Architecture-specific)"]
        ENCODE["Multi-Image Encoder<br/>(MMDiT+)"]
        PROMPT_EMBED["Text Embedding<br/>(Fusion instruction)"]
    end
    
    subgraph "Denoising"
        DENOISE["Conditional Denoising<br/>(Preserves identities)"]
        CFG["Classifier-Free Guidance<br/>(true_cfg_scale + guidance_scale)"]
    end
    
    IMG1 --> IMGLIST
    IMG2 --> IMGLIST
    IMG3 --> IMGLIST
    
    IMGLIST --> CONCAT
    CONCAT --> ENCODE
    
    PROMPT_EMBED --> DENOISE
    ENCODE --> DENOISE
    
    DENOISE --> CFG
    CFG --> OUTPUT["Fused Output Image"]
```

**Input format:** Python list containing 1-3 `PIL.Image` objects

**Supported combinations:**
- Person + Person (group photos)
- Person + Scene (background replacement)
- Person + Product (product integration)
- Image + ControlNet condition (pose control, edge maps)

**Example usage:**
```python
image1 = Image.open(BytesIO(requests.get("url1").content))
image2 = Image.open(BytesIO(requests.get("url2").content))

prompt = "The magician bear is on the left, the alchemist bear is on the right."

output = pipeline(
    image=[image1, image2],  # List of images
    prompt=prompt,
    # ... additional parameters
)
```

**Sources:** [README.md:139-155,278-295](), [Qwen-Image-Edit-2509.md:7-14]()

---

## Core Parameters

### Essential Parameters Table

| Parameter | Type | Default | Pipeline Support | Description |
|-----------|------|---------|------------------|-------------|
| `image` | `PIL.Image` or `List[PIL.Image]` | Required | Both | Input image(s) to edit |
| `prompt` | `str` | Required | Both | Text instruction describing the edit |
| `negative_prompt` | `str` | `" "` | Both | Negative guidance prompt (recommended: single space) |
| `num_inference_steps` | `int` | 40-50 | Both | Number of denoising steps |
| `true_cfg_scale` | `float` | 4.0 | Both | True classifier-free guidance scale |
| `guidance_scale` | `float` | 1.0 | EditPlus only | Additional guidance scale for multi-image |
| `generator` | `torch.Generator` | None | Both | Random seed control for reproducibility |
| `num_images_per_prompt` | `int` | 1 | Both | Number of output images to generate |

**Sources:** [README.md:240-247,281-290](), [edit_demo.py:98-134]()

### Parameter Roles and Guidance

#### `true_cfg_scale` (True Classifier-Free Guidance)

Controls the strength of conditional guidance during denoising. Higher values increase adherence to the prompt but may reduce image quality.

**Recommended range:** 1.0 - 10.0
**Default value:** 4.0
**Tuning strategy:**
- Increase for stronger prompt following
- Decrease if output appears over-saturated or artificial

```python
# Strong prompt adherence (may lose naturalness)
true_cfg_scale=7.0

# Balanced (recommended)
true_cfg_scale=4.0

# Natural appearance (may deviate from prompt)
true_cfg_scale=2.0
```

**Sources:** [edit_demo.py:110-116](), [README.md:244,285]()

#### `guidance_scale` (Multi-Image Guidance)

**Available only in `QwenImageEditPlusPipeline`**

Provides additional guidance control specifically for multi-image fusion scenarios. Works in conjunction with `true_cfg_scale`.

**Recommended value:** 1.0 (default)
**Use cases:**
- Control relative influence of multiple input images
- Fine-tune identity preservation in person+person fusion

**Sources:** [README.md:148,288]()

#### `num_inference_steps` (Denoising Steps)

Number of iterative denoising steps. More steps generally improve quality but increase inference time.

**Recommended ranges:**
- Quick preview: 20-30 steps
- Production quality: 40-50 steps
- Maximum quality: 50+ steps

**Time complexity:** Linear with step count (~2-3 seconds per step on A100)

**Sources:** [edit_demo.py:118-124](), [README.md:246,287]()

#### `negative_prompt` (Negative Guidance)

**Recommended value:** Single space `" "` (not empty string)

Using an empty string can cause instability. The single-space convention is used throughout official examples.

**Sources:** [edit_demo.py:37](), [README.md:245,286]()

---

## Workflow Diagrams

### QwenImageEditPipeline Workflow (Single Image)

```mermaid
graph TB
    START["User Input<br/>(image + prompt)"]
    
    LOAD_IMG["Load PIL Image<br/>Image.open().convert('RGB')"]
    
    POLISH{"Prompt Enhancement?<br/>(optional)"}
    POLISH_YES["polish_edit_prompt()<br/>(Qwen-VL-Max)"]
    
    INIT_GEN["Initialize Generator<br/>torch.Generator().manual_seed()"]
    
    PIPELINE_CALL["pipeline()<br/>image=image<br/>prompt=prompt<br/>true_cfg_scale=4.0<br/>num_inference_steps=50"]
    
    DENOISE_LOOP["Denoising Loop<br/>(50 steps)"]
    
    OUTPUT["output.images[0]<br/>(PIL Image)"]
    
    SAVE["Save Output<br/>image.save()"]
    
    START --> LOAD_IMG
    LOAD_IMG --> POLISH
    POLISH -->|Yes| POLISH_YES
    POLISH_YES --> INIT_GEN
    POLISH -->|No| INIT_GEN
    INIT_GEN --> PIPELINE_CALL
    PIPELINE_CALL --> DENOISE_LOOP
    DENOISE_LOOP --> OUTPUT
    OUTPUT --> SAVE
```

**Code reference:**
```python
# Complete single-image editing workflow
pipeline = QwenImageEditPipeline.from_pretrained("Qwen/Qwen-Image-Edit")
pipeline.to(torch.bfloat16).to("cuda")

image = Image.open("./input.png").convert("RGB")
prompt = "Change the rabbit's color to purple"

# Optional: enhance prompt stability
from tools.prompt_utils import polish_edit_prompt
prompt = polish_edit_prompt(prompt, image)

output = pipeline(
    image=image,
    prompt=prompt,
    generator=torch.manual_seed(0),
    true_cfg_scale=4.0,
    num_inference_steps=50
)

output.images[0].save("output.png")
```

**Sources:** [README.md:224-254](), [edit_demo.py:22-63]()

### QwenImageEditPlusPipeline Workflow (Multi-Image)

```mermaid
graph TB
    START["User Inputs<br/>(image_list + fusion_prompt)"]
    
    LOAD_MULTI["Load Multiple Images<br/>image_list = [img1, img2, img3]"]
    
    VALIDATE{"Validate Input Count<br/>(1-3 images optimal)"}
    
    PROMPT_DESIGN["Design Fusion Prompt<br/>('Person A + Person B<br/>in Scene C')"]
    
    INIT_GEN["Initialize Generator<br/>torch.manual_seed()"]
    
    PIPELINE_CALL["pipeline()<br/>image=image_list<br/>prompt=fusion_prompt<br/>true_cfg_scale=4.0<br/>guidance_scale=1.0<br/>num_inference_steps=40"]
    
    CONCAT["Internal Image Concatenation<br/>(Architecture-specific)"]
    
    MULTI_ENCODE["Multi-Image Encoding<br/>(Preserves identities)"]
    
    DENOISE["Conditional Denoising<br/>(Fusion + Consistency)"]
    
    OUTPUT["Fused Output Image"]
    
    CHAIN{"Iterative Refinement?"}
    REFINE["Use output as input<br/>for next edit"]
    
    SAVE["Save Final Result"]
    
    START --> LOAD_MULTI
    LOAD_MULTI --> VALIDATE
    VALIDATE --> PROMPT_DESIGN
    PROMPT_DESIGN --> INIT_GEN
    INIT_GEN --> PIPELINE_CALL
    
    PIPELINE_CALL --> CONCAT
    CONCAT --> MULTI_ENCODE
    MULTI_ENCODE --> DENOISE
    DENOISE --> OUTPUT
    
    OUTPUT --> CHAIN
    CHAIN -->|Yes| REFINE
    REFINE --> PROMPT_DESIGN
    CHAIN -->|No| SAVE
```

**Code reference:**
```python
# Multi-image fusion workflow
pipeline = QwenImageEditPlusPipeline.from_pretrained("Qwen/Qwen-Image-Edit-2511")
pipeline.to(torch.bfloat16).to('cuda')

# Load multiple images
image1 = Image.open("person.jpg")
image2 = Image.open("scene.jpg")

# Fusion instruction
prompt = "Person from Image 1 standing in Scene from Image 2"

output = pipeline(
    image=[image1, image2],  # List of images
    prompt=prompt,
    generator=torch.manual_seed(0),
    true_cfg_scale=4.0,
    guidance_scale=1.0,
    num_inference_steps=40,
    num_images_per_prompt=1
)

output.images[0].save("fused_output.png")
```

**Sources:** [README.md:127-156,265-296](), [Qwen-Image-Edit-2509.md:1-36]()

---

## Pipeline Comparison: Single vs Multi-Image

### Functional Capabilities Matrix

| Capability | QwenImageEditPipeline | QwenImageEditPlusPipeline |
|------------|----------------------|--------------------------|
| Single-image editing | ✓ Full support | ✓ Full support |
| Multi-image fusion | ✗ Not supported | ✓ 1-3 images optimal |
| ControlNet conditions | ✗ Not supported | ✓ Depth, edge, keypoint |
| Person consistency | Basic | Enhanced (2509+) |
| Product consistency | Basic | Enhanced (2509+) |
| Text consistency | Basic | Enhanced with font/color editing |
| Novel view synthesis | ✓ 180° rotation | ✓ 180° rotation |
| Style transfer | ✓ Supported | ✓ Supported |
| Built-in LoRAs | ✗ None | ✓ Lighting, viewpoint (2511) |

**Sources:** [Qwen-Image-Edit-2509.md:6-14](), [README.md:48-50,474-523]()

### Parameter Differences

```mermaid
graph LR
    subgraph "QwenImageEditPipeline"
        EDIT_IMG["image: PIL.Image"]
        EDIT_CFG["true_cfg_scale only"]
        EDIT_STEPS["num_inference_steps: 50"]
    end
    
    subgraph "QwenImageEditPlusPipeline"
        PLUS_IMG["image: List[PIL.Image]<br/>or PIL.Image"]
        PLUS_CFG["true_cfg_scale +<br/>guidance_scale"]
        PLUS_STEPS["num_inference_steps: 40"]
        PLUS_CONTROL["ControlNet support"]
    end
    
    EDIT_IMG -.upgrade.-> PLUS_IMG
    EDIT_CFG -.additional.-> PLUS_CFG
    EDIT_STEPS -.optimized.-> PLUS_STEPS
```

**Key differences:**
1. **Input handling:** EditPlus accepts both single images and lists
2. **Guidance control:** EditPlus adds `guidance_scale` for multi-image scenarios
3. **Default steps:** EditPlus uses 40 steps (vs 50) due to improved architecture
4. **ControlNet:** Only EditPlus supports depth maps, edge maps, keypoint maps

**Sources:** [README.md:240-290](), [edit_demo.py:22-63]()

---

## Recommended Usage Patterns

### When to Use QwenImageEditPipeline

**Scenarios:**
- Single-image edits with basic consistency requirements
- Style transfer on individual images
- Object color/texture modifications
- Background changes for single subjects
- Legacy compatibility with Qwen-Image-Edit model

**Limitations:**
- Cannot fuse multiple images
- No ControlNet support
- Basic person/product identity preservation

**Sources:** [README.md:218-254]()

### When to Use QwenImageEditPlusPipeline

**Scenarios:**
- Multi-image fusion (person+scene, person+product, group photos)
- High-fidelity character consistency requirements
- Product poster generation from plain images
- Text editing with font/color/material control
- ControlNet-guided editing (pose, depth, edges)
- Industrial design applications

**Recommended model version:**
- **Qwen-Image-Edit-2509:** Multi-image support, improved consistency
- **Qwen-Image-Edit-2511:** All 2509 features + built-in LoRAs + geometric reasoning

**Sources:** [README.md:124-156,263-296](), [Qwen-Image-Edit-2509.md:1-88]()

---

## Advanced Editing Techniques

### Chained Editing for Progressive Refinement

Both pipelines support iterative editing by using output images as input for subsequent edits:

```mermaid
graph LR
    INPUT["Original Image"]
    EDIT1["Edit 1:<br/>Initial correction"]
    OUTPUT1["Intermediate Result 1"]
    EDIT2["Edit 2:<br/>Fine-tuning detail"]
    OUTPUT2["Intermediate Result 2"]
    EDIT3["Edit 3:<br/>Final polish"]
    FINAL["Final Result"]
    
    INPUT --> EDIT1
    EDIT1 --> OUTPUT1
    OUTPUT1 --> EDIT2
    EDIT2 --> OUTPUT2
    OUTPUT2 --> EDIT3
    EDIT3 --> FINAL
```

**Use case example:** Correcting Chinese calligraphy errors progressively
1. First edit: Correct major character errors
2. Second edit: Fix stroke details in specific regions
3. Third edit: Adjust overall composition

**Sources:** [Qwen-Image-Edit.md:28-40]()

### Prompt Enhancement Integration

For improved editing stability, integrate prompt enhancement before pipeline calls:

```python
from tools.prompt_utils import polish_edit_prompt

# Enhance editing prompt with Qwen-VL-Max
enhanced_prompt = polish_edit_prompt(prompt, input_image)

# Use enhanced prompt in pipeline
output = pipeline(
    image=input_image,
    prompt=enhanced_prompt,  # Enhanced version
    # ... other parameters
)
```

**Enhancement benefits:**
- Improved instruction following
- Better stability in complex edits
- Reduced need for manual prompt engineering

For details on prompt enhancement, see [Prompt Enhancement](#3).

**Sources:** [edit_demo.py:48-50](), [README.md:259,318-324]()

---

## Model Version Migration

### Upgrading from Edit to Edit-2509/2511

**Migration checklist:**

1. **Change pipeline class:**
   ```python
   # Old
   from diffusers import QwenImageEditPipeline
   
   # New
   from diffusers import QwenImageEditPlusPipeline
   ```

2. **Update model identifier:**
   ```python
   # Old
   pipeline = QwenImageEditPipeline.from_pretrained("Qwen/Qwen-Image-Edit")
   
   # New
   pipeline = QwenImageEditPlusPipeline.from_pretrained("Qwen/Qwen-Image-Edit-2511")
   ```

3. **Adjust inference steps:**
   ```python
   # Old default
   num_inference_steps=50
   
   # New default (optimized)
   num_inference_steps=40
   ```

4. **Optionally add guidance_scale:**
   ```python
   # New parameter for multi-image scenarios
   guidance_scale=1.0
   ```

**Backward compatibility:** Single-image editing code requires minimal changes. The `image` parameter accepts both formats.

**Sources:** [README.md:218-296]()

---

## Performance Considerations

### Memory Usage

| Configuration | VRAM Requirement | Throughput |
|--------------|------------------|------------|
| Single image, bfloat16 | ~8 GB | ~3-5 seconds/image (50 steps) |
| Multi-image (2), bfloat16 | ~10 GB | ~4-6 seconds/image (40 steps) |
| Multi-image (3), bfloat16 | ~12 GB | ~5-7 seconds/image (40 steps) |

**Optimization options:**
- Use `torch.bfloat16` instead of `float32` (50% memory reduction)
- Reduce `num_inference_steps` for faster inference
- Enable model offloading for low-VRAM scenarios (see [Community Platforms](#5.2) for DiffSynth-Studio 4GB support)

**Sources:** [README.md:11-16,546-551]()

### Inference Speed Optimization

For production deployment, consider acceleration frameworks documented in [Acceleration Tools](#5.3):
- **SGLang-Diffusion:** Day-0 support with optimized kernels
- **vLLM-Omni:** Long sequence parallelism and cache acceleration
- **LightX2V:** 42.55x speedup with diffusion distillation
- **DiffSynth-Engine:** FBCache and CFG parallelization

**Sources:** [README.md:37-40,552-558]()

---

**Sources for entire document:** [README.md:1-620](), [edit_demo.py:1-155](), [Qwen-Image-Edit-2509.md:1-88](), [Qwen-Image-Edit.md:1-41]()

---

# Page: Configuration and Parameters

# Configuration and Parameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/examples/edit_demo.py](src/examples/edit_demo.py)

</details>



This page provides a comprehensive reference for all configuration options and parameters used across the Qwen-Image pipeline family. This includes model initialization parameters, inference control parameters, and aspect ratio configurations.

For basic usage patterns of these parameters in specific pipelines, see [Text-to-Image Pipeline](#2.1) and [Image Editing Pipelines](#2.2). For deployment-specific configuration (multi-GPU settings, queue sizes), see [Server Architecture](#4.1).

## Model Initialization Parameters

### Pipeline Loading

All Qwen-Image pipelines are initialized using the `from_pretrained` class method from the `diffusers` library. The initialization phase configures the model's computational backend and precision.

```mermaid
graph TB
    subgraph "Initialization Flow"
        MODEL_ID["Model Identifier<br/>'Qwen/Qwen-Image-2512'"]
        FROM_PRETRAINED["from_pretrained()"]
        DTYPE_PARAM["torch_dtype Parameter"]
        DEVICE_PARAM["device Parameter"]
        PIPE_INSTANCE["Pipeline Instance"]
    end
    
    subgraph "dtype Options"
        BF16["torch.bfloat16<br/>Recommended for CUDA"]
        FP32["torch.float32<br/>CPU fallback"]
    end
    
    subgraph "device Options"
        CUDA["'cuda'<br/>GPU acceleration"]
        CPU["'cpu'<br/>CPU inference"]
    end
    
    MODEL_ID --> FROM_PRETRAINED
    DTYPE_PARAM --> FROM_PRETRAINED
    FROM_PRETRAINED --> PIPE_INSTANCE
    PIPE_INSTANCE --> DEVICE_PARAM
    
    BF16 -.-> DTYPE_PARAM
    FP32 -.-> DTYPE_PARAM
    CUDA -.-> DEVICE_PARAM
    CPU -.-> DEVICE_PARAM
```

**Sources:** [README.md:78-88](), [edit_demo.py:11-15]()

#### `torch_dtype`

**Type:** `torch.dtype`

**Description:** Specifies the floating-point precision for model weights and computation. This parameter directly impacts memory usage and computational performance.

**Common Values:**
- `torch.bfloat16`: Recommended for CUDA devices. Provides optimal balance between memory efficiency and numerical stability. Used in all production examples.
- `torch.float32`: Required for CPU inference or systems without bfloat16 support. Uses double the memory of bfloat16.

**Usage Pattern:**
```python
if torch.cuda.is_available():
    torch_dtype = torch.bfloat16
    device = "cuda"
else:
    torch_dtype = torch.float32
    device = "cpu"

pipe = QwenImagePipeline.from_pretrained(
    "Qwen/Qwen-Image-2512", 
    torch_dtype=torch_dtype
).to(device)
```

**Sources:** [README.md:81-86](), [edit_demo.py:11-12]()

#### `device`

**Type:** `str`

**Description:** Target device for model execution. Set via the `.to(device)` method after initialization.

**Common Values:**
- `"cuda"`: GPU execution. Required for practical inference speeds.
- `"cpu"`: CPU execution. Significantly slower but universally available.

**Device Selection Logic:** The standard pattern checks CUDA availability and falls back to CPU if GPU is unavailable.

**Sources:** [README.md:83-86](), [edit_demo.py:12-15]()

#### Model Identifiers

The `from_pretrained` method accepts HuggingFace model repository identifiers:

| Model Variant | Identifier | Purpose |
|--------------|------------|---------|
| Qwen-Image-2512 | `Qwen/Qwen-Image-2512` | Latest T2I generation with enhanced realism |
| Qwen-Image | `Qwen/Qwen-Image` | Original T2I base model |
| Qwen-Image-Edit-2511 | `Qwen/Qwen-Image-Edit-2511` | Latest editing with consistency improvements |
| Qwen-Image-Edit-2509 | `Qwen/Qwen-Image-Edit-2509` | Multi-image editing support |
| Qwen-Image-Edit | `Qwen/Qwen-Image-Edit` | Single-image editing only |

**Sources:** [README.md:88](), [README.md:134](), [README.md:230](), [README.md:273]()

## Inference Parameters

### Core Generation Controls

```mermaid
graph TB
    subgraph "Parameter Categories"
        PROMPT_PARAMS["Prompt Parameters<br/>prompt, negative_prompt"]
        SAMPLING_PARAMS["Sampling Parameters<br/>num_inference_steps, generator"]
        GUIDANCE_PARAMS["Guidance Parameters<br/>true_cfg_scale, guidance_scale"]
        OUTPUT_PARAMS["Output Parameters<br/>num_images_per_prompt"]
    end
    
    subgraph "Pipeline Call"
        PIPE_CALL["pipe() or pipeline()"]
        IMAGE_OUTPUT["images attribute<br/>List[PIL.Image]"]
    end
    
    PROMPT_PARAMS --> PIPE_CALL
    SAMPLING_PARAMS --> PIPE_CALL
    GUIDANCE_PARAMS --> PIPE_CALL
    OUTPUT_PARAMS --> PIPE_CALL
    PIPE_CALL --> IMAGE_OUTPUT
```

**Sources:** [README.md:109-117](), [README.md:141-150](), [edit_demo.py:53-61]()

#### `prompt`

**Type:** `str`

**Description:** Primary text description of the desired image content or editing instruction. Supports both English and Chinese. For T2I generation, longer and more detailed prompts generally produce better results. For editing, prompts should describe the desired change rather than the entire scene.

**Recommended Practices:**
- T2I: Use detailed, descriptive prompts. Consider using prompt enhancement (see [Prompt Enhancement](#3)).
- Editing: Use concise instructions focusing on the change. Example: "Change the rabbit's color to purple, with a flash light background."

**Sources:** [README.md:91](), [README.md:140](), [README.md:237](), [edit_demo.py:24]()

#### `negative_prompt`

**Type:** `str`

**Description:** Text describing undesired characteristics in the generated image. The model actively avoids features mentioned in the negative prompt.

**Recommended Value:** A single space `" "` is the official recommendation when no specific negative prompt is desired. This differs from an empty string and provides better baseline behavior.

**Example Values:**
- Chinese (from 2512): `"低分辨率，低画质，肢体畸形，手指畸形，画面过饱和，蜡像感，人脸无细节，过度光滑，画面具有AI感。构图混乱。文字模糊，扭曲。"` (low resolution, low quality, deformed limbs, deformed fingers, oversaturated, waxy, no facial detail, overly smooth, AI-generated look, messy composition, blurred text, distorted)
- Fallback: `" "` (single space)

**Sources:** [README.md:93](), [README.md:146](), [README.md:189](), [edit_demo.py:37]()

#### `num_inference_steps`

**Type:** `int`

**Description:** Number of denoising iterations. Higher values generally improve quality at the cost of inference time. The relationship between steps and quality is non-linear, with diminishing returns at higher values.

**Recommended Values:**
- Text-to-Image: `50` steps (standard quality)
- Image Editing: `40` steps (slightly faster for interactive workflows)

**Range:** Typical range is 1-50. Values below 20 may produce low-quality outputs. Values above 50 provide minimal quality improvement.

**Performance Impact:** Inference time scales approximately linearly with step count.

**Sources:** [README.md:114](), [README.md:147](), [README.md:246](), [edit_demo.py:28](), [edit_demo.py:118-124]()

#### `true_cfg_scale`

**Type:** `float`

**Description:** Classifier-free guidance scale that controls prompt adherence strength. Higher values make the model follow the prompt more strictly but can reduce image naturalness. This is the primary guidance parameter for all Qwen-Image models.

**Recommended Value:** `4.0` (used consistently across all official examples)

**Range:** Typically 1.0-10.0. Values below 1.0 or above 10.0 may produce unexpected results.

**Effect:**
- Lower values (1.0-3.0): More creative, less constrained by prompt
- Recommended value (4.0): Balanced prompt adherence and naturalness
- Higher values (5.0-10.0): Stricter prompt following, potentially less natural

**Sources:** [README.md:115](), [README.md:144](), [README.md:244](), [edit_demo.py:27](), [edit_demo.py:59](), [edit_demo.py:110-116]()

#### `guidance_scale`

**Type:** `float`

**Description:** Secondary guidance parameter specific to `QwenImageEditPlusPipeline` (Edit-2509 and Edit-2511). Works in conjunction with `true_cfg_scale` for editing tasks.

**Recommended Value:** `1.0` for editing pipelines

**Applicability:** Only used in `QwenImageEditPlusPipeline`. Not applicable to `QwenImagePipeline` or `QwenImageEditPipeline`.

**Sources:** [README.md:148](), [README.md:288]()

#### `generator`

**Type:** `torch.Generator`

**Description:** Random number generator for reproducible outputs. Controls the stochastic sampling process. Using a fixed seed produces deterministic results.

**Usage Pattern:**
```python
generator = torch.Generator(device="cuda").manual_seed(42)
```

**Device Matching:** The generator device must match the pipeline device ("cuda" or "cpu").

**Seed Management:**
- Fixed seed: Reproducible outputs for debugging or specific results
- Random seed: Variety across multiple generations
- In edit_demo.py, seed randomization is controlled by `randomize_seed` checkbox

**Sources:** [README.md:116](), [README.md:143](), [README.md:243](), [edit_demo.py:43]()

#### Seed Value and Randomization

```mermaid
graph LR
    subgraph "Seed Management Flow"
        USER_SEED["User Seed Input"]
        RANDOMIZE_FLAG["randomize_seed Boolean"]
        DECISION{"Randomize?"}
        RANDOM_GEN["random.randint()<br/>0 to MAX_SEED"]
        FIXED_SEED["Use User Seed"]
        GENERATOR["torch.Generator()<br/>manual_seed()"]
    end
    
    USER_SEED --> DECISION
    RANDOMIZE_FLAG --> DECISION
    DECISION -->|True| RANDOM_GEN
    DECISION -->|False| FIXED_SEED
    RANDOM_GEN --> GENERATOR
    FIXED_SEED --> GENERATOR
```

**MAX_SEED:** Defined as `np.iinfo(np.int32).max` (2,147,483,647)

**Sources:** [edit_demo.py:18](), [edit_demo.py:39-40](), [edit_demo.py:98-106]()

#### `num_images_per_prompt`

**Type:** `int`

**Description:** Number of images to generate from a single prompt in one pipeline call. Enables batch generation with identical parameters.

**Recommended Range:** 1-4

**Return Type:** Returns a list of PIL Images accessible via `.images` attribute, with length equal to this parameter.

**Memory Consideration:** Memory usage scales linearly with this value. Generating 4 images uses approximately 4x the memory of generating 1 image.

**Sources:** [README.md:149](), [README.md:289](), [edit_demo.py:30](), [edit_demo.py:126-132]()

## Dimension and Aspect Ratio Parameters

### Aspect Ratio Configuration Table

```mermaid
graph TB
    subgraph "Aspect Ratio System"
        RATIO_DICT["aspect_ratios Dictionary"]
        RATIO_1_1["'1:1': (1328, 1328)<br/>Square"]
        RATIO_16_9["'16:9': (1664, 928)<br/>Wide"]
        RATIO_9_16["'9:16': (928, 1664)<br/>Portrait"]
        RATIO_4_3["'4:3': (1472, 1104)<br/>Standard"]
        RATIO_3_4["'3:4': (1104, 1472)<br/>Vertical"]
        RATIO_3_2["'3:2': (1584, 1056)<br/>Photo"]
        RATIO_2_3["'2:3': (1056, 1584)<br/>Tall"]
        
        WIDTH_PARAM["width parameter"]
        HEIGHT_PARAM["height parameter"]
        PIPE_CALL["Pipeline Call"]
    end
    
    RATIO_DICT --> RATIO_1_1
    RATIO_DICT --> RATIO_16_9
    RATIO_DICT --> RATIO_9_16
    RATIO_DICT --> RATIO_4_3
    RATIO_DICT --> RATIO_3_4
    RATIO_DICT --> RATIO_3_2
    RATIO_DICT --> RATIO_2_3
    
    RATIO_16_9 -.example.-> WIDTH_PARAM
    RATIO_16_9 -.example.-> HEIGHT_PARAM
    WIDTH_PARAM --> PIPE_CALL
    HEIGHT_PARAM --> PIPE_CALL
```

**Sources:** [README.md:97-105](), [README.md:193-201]()

### Supported Aspect Ratios

| Ratio | Dimensions (W × H) | Pixel Count | Use Case |
|-------|-------------------|-------------|----------|
| 1:1 | 1328 × 1328 | 1,763,584 | Social media, avatars, general purpose |
| 16:9 | 1664 × 928 | 1,544,192 | Widescreen, cinematic, landscape |
| 9:16 | 928 × 1664 | 1,544,192 | Mobile, stories, vertical video |
| 4:3 | 1472 × 1104 | 1,625,088 | Traditional displays, presentations |
| 3:4 | 1104 × 1472 | 1,625,088 | Portrait orientation, prints |
| 3:2 | 1584 × 1056 | 1,672,704 | Photography standard, DSLR |
| 2:3 | 1056 × 1584 | 1,672,704 | Portrait photography, magazine |

**Design Rationale:** All aspect ratios maintain approximately 1.5-1.8 megapixels to ensure consistent computational cost and memory usage across different aspect ratios.

**Sources:** [README.md:97-105]()

#### `width` and `height`

**Type:** `int` (both parameters)

**Description:** Output image dimensions in pixels. Must be selected from the predefined aspect ratio configurations for optimal results. Custom dimensions may work but are not officially supported and may produce suboptimal quality.

**Usage Pattern:**
```python
aspect_ratios = {
    "1:1": (1328, 1328),
    "16:9": (1664, 928),
    # ... other ratios
}
width, height = aspect_ratios["16:9"]

image = pipe(
    prompt=prompt,
    width=width,
    height=height,
    # ... other parameters
)
```

**Constraints:** Only the predefined aspect ratio dimensions are tested and officially supported. Arbitrary dimensions may cause quality degradation or generation artifacts.

**Sources:** [README.md:107-113](), [README.md:203-213]()

## Image Editing Specific Parameters

### Image Input Configuration

For image editing pipelines, the `image` parameter accepts different input formats depending on the pipeline variant.

```mermaid
graph TB
    subgraph "Pipeline Types and Image Inputs"
        SINGLE_PIPE["QwenImageEditPipeline<br/>Single Image Only"]
        MULTI_PIPE["QwenImageEditPlusPipeline<br/>Multi-Image Support"]
        
        SINGLE_INPUT["image: PIL.Image"]
        MULTI_INPUT["image: List[PIL.Image]"]
        
        SINGLE_EDIT["Single-Image Editing<br/>Edit-Base"]
        MULTI_EDIT["Multi-Image Editing<br/>Edit-2509, Edit-2511"]
    end
    
    subgraph "Input Processing"
        PIL_IMAGE["PIL.Image.open()"]
        IMAGE_LIST["List Construction"]
        PIPE_CALL["Pipeline Call"]
    end
    
    SINGLE_PIPE --> SINGLE_INPUT
    MULTI_PIPE --> MULTI_INPUT
    
    SINGLE_INPUT --> SINGLE_EDIT
    MULTI_INPUT --> MULTI_EDIT
    
    PIL_IMAGE --> SINGLE_INPUT
    PIL_IMAGE --> IMAGE_LIST
    IMAGE_LIST --> MULTI_INPUT
    
    SINGLE_INPUT --> PIPE_CALL
    MULTI_INPUT --> PIPE_CALL
```

**Sources:** [README.md:236](), [README.md:142](), [README.md:278-279](), [edit_demo.py:23](), [edit_demo.py:54]()

#### `image` (Single Image)

**Type:** `PIL.Image.Image`

**Applicable To:** `QwenImageEditPipeline` only

**Description:** Single input image to be edited. Must be a PIL Image object, typically loaded with `Image.open().convert("RGB")`.

**Example:**
```python
from PIL import Image
image = Image.open("./input.png").convert("RGB")

output = pipeline(
    image=image,
    prompt="Change the rabbit's color to purple",
    # ... other parameters
)
```

**Sources:** [README.md:236-237](), [edit_demo.py:23](), [edit_demo.py:54]()

#### `image` (Multiple Images)

**Type:** `List[PIL.Image.Image]`

**Applicable To:** `QwenImageEditPlusPipeline` (Edit-2509, Edit-2511)

**Description:** List of input images for multi-image editing and fusion. Enables character consistency across multiple source images and complex composition tasks.

**Example:**
```python
from PIL import Image
from io import BytesIO
import requests

image1 = Image.open(BytesIO(requests.get(url1).content))
image2 = Image.open(BytesIO(requests.get(url2).content))

output = pipeline(
    image=[image1, image2],
    prompt="The magician bear is on the left, the alchemist bear is on the right",
    # ... other parameters
)
```

**Use Cases:**
- Character consistency: Maintain same person across different scenes
- Multi-subject fusion: Combine elements from multiple images
- Product placement: Insert products with consistent appearance

**Sources:** [README.md:142](), [README.md:278-282]()

## Parameter Interaction Patterns

### Text-to-Image Parameter Flow

```mermaid
graph LR
    subgraph "T2I Parameter Pipeline"
        PROMPT["prompt<br/>negative_prompt"]
        DIMENSIONS["width<br/>height"]
        SAMPLING["num_inference_steps<br/>generator"]
        GUIDANCE["true_cfg_scale"]
        OUTPUT_COUNT["num_images_per_prompt"]
        
        T2I_PIPE["QwenImagePipeline"]
        IMAGE_LIST["List[PIL.Image]"]
    end
    
    PROMPT --> T2I_PIPE
    DIMENSIONS --> T2I_PIPE
    SAMPLING --> T2I_PIPE
    GUIDANCE --> T2I_PIPE
    OUTPUT_COUNT --> T2I_PIPE
    T2I_PIPE --> IMAGE_LIST
```

**Typical Parameter Set:**
- `prompt`: Enhanced description
- `negative_prompt`: `" "` (single space)
- `width`, `height`: From aspect_ratios dictionary
- `num_inference_steps`: 50
- `true_cfg_scale`: 4.0
- `generator`: Fixed or random seed
- `num_images_per_prompt`: 1

**Sources:** [README.md:109-117](), [README.md:205-213]()

### Image Editing Parameter Flow

```mermaid
graph LR
    subgraph "Edit Parameter Pipeline"
        IMAGE_IN["image or<br/>List[image]"]
        EDIT_PROMPT["prompt<br/>negative_prompt"]
        EDIT_SAMPLING["num_inference_steps<br/>generator"]
        DUAL_GUIDANCE["true_cfg_scale<br/>guidance_scale"]
        OUTPUT_COUNT["num_images_per_prompt"]
        
        EDIT_PIPE["QwenImageEdit[Plus]Pipeline"]
        IMAGE_OUT["List[PIL.Image]"]
    end
    
    IMAGE_IN --> EDIT_PIPE
    EDIT_PROMPT --> EDIT_PIPE
    EDIT_SAMPLING --> EDIT_PIPE
    DUAL_GUIDANCE --> EDIT_PIPE
    OUTPUT_COUNT --> EDIT_PIPE
    EDIT_PIPE --> IMAGE_OUT
```

**Typical Parameter Set:**
- `image`: PIL.Image or List[PIL.Image]
- `prompt`: Edit instruction (often polished with Qwen-VL-Max)
- `negative_prompt`: `" "` (single space)
- `num_inference_steps`: 40
- `true_cfg_scale`: 4.0
- `guidance_scale`: 1.0 (QwenImageEditPlusPipeline only)
- `generator`: Fixed seed for reproducibility
- `num_images_per_prompt`: 1

**Sources:** [README.md:141-150](), [README.md:240-247](), [README.md:281-289](), [edit_demo.py:40-61]()

## Advanced Configuration

### Progress Bar Configuration

All pipelines support progress bar control via `set_progress_bar_config()`:

```python
pipeline.set_progress_bar_config(disable=None)
```

Setting `disable=None` enables the default tqdm progress bar during inference. This is useful for monitoring long-running generations.

**Sources:** [README.md:138](), [README.md:234](), [README.md:277]()

### Inference Mode Context

Official examples consistently use `torch.inference_mode()` context manager for optimal performance:

```python
with torch.inference_mode():
    output = pipeline(**inputs)
    output_image = output.images[0]
```

This disables gradient tracking and autograd functionality, reducing memory usage and improving inference speed.

**Sources:** [README.md:151-154](), [README.md:249-252](), [README.md:291-294]()

### Parameter Validation

```mermaid
graph TB
    subgraph "Parameter Validation Checkpoints"
        DTYPE_CHECK["torch_dtype compatibility<br/>with device"]
        ASPECT_CHECK["width/height from<br/>approved ratios"]
        STEPS_CHECK["num_inference_steps<br/>in range 1-50"]
        GUIDANCE_CHECK["true_cfg_scale<br/>in range 1.0-10.0"]
        IMAGE_CHECK["image type matches<br/>pipeline variant"]
    end
    
    subgraph "Validation Result"
        VALID["Valid Configuration"]
        WARNING["May produce<br/>suboptimal results"]
        ERROR["Runtime Error"]
    end
    
    DTYPE_CHECK -->|Pass| VALID
    DTYPE_CHECK -->|Fail| ERROR
    
    ASPECT_CHECK -->|Pass| VALID
    ASPECT_CHECK -->|Fail| WARNING
    
    STEPS_CHECK -->|Pass| VALID
    STEPS_CHECK -->|Fail| WARNING
    
    GUIDANCE_CHECK -->|Pass| VALID
    GUIDANCE_CHECK -->|Fail| WARNING
    
    IMAGE_CHECK -->|Pass| VALID
    IMAGE_CHECK -->|Fail| ERROR
```

**Common Validation Issues:**
- Using torch.bfloat16 on CPU (not supported on most CPUs)
- Custom dimensions not in aspect_ratios dictionary (quality may suffer)
- Very low num_inference_steps (<20) producing low-quality outputs
- Mismatched image parameter type (single image to EditPlusPipeline)

**Sources:** Inferred from [README.md:81-88](), [README.md:97-107](), [edit_demo.py:11-15]()

---

# Page: Prompt Enhancement

# Prompt Enhancement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/examples/tools/prompt_utils.py](src/examples/tools/prompt_utils.py)

</details>



This document covers the prompt enhancement system in Qwen-Image, which automatically optimizes user prompts for improved image generation quality. The system leverages the Qwen-Plus language model via DashScope API to rewrite and enhance prompts with better descriptions, context, and technical specifications.

For detailed information about language-specific processing, see [Language Detection and Processing](#3.1). For API configuration and error handling, see [API Integration](#3.2).

## Purpose and Architecture

The prompt enhancement system transforms basic user prompts into detailed, optimized descriptions that produce higher-quality images. The system operates through a multi-stage pipeline that detects input language, applies language-specific optimization strategies, and appends quality enhancement suffixes.

### System Architecture

```mermaid
graph TB
    subgraph "User Input Layer"
        A[input_prompt] --> B["rewrite()"]
    end
    
    subgraph "Language Detection"
        B --> C["get_caption_language()"]
        C --> D{Language Detection}
        D -->|"Chinese chars detected"| E["polish_prompt_zh()"]
        D -->|"No Chinese chars"| F["polish_prompt_en()"]
    end
    
    subgraph "API Processing Layer"
        E --> G["api() with qwen-plus model"]
        F --> G
        G --> H["DashScope API Call"]
        H --> I{API Success?}
        I -->|"Retry on failure"| H
        I -->|"Success"| J["Text Processing"]
    end
    
    subgraph "Enhancement Layer"
        J --> K["Add Magic Prompt"]
        K --> L["超清，4K，电影级构图"]
        K --> M["Ultra HD, 4K, cinematic composition"]
    end
    
    subgraph "Output"
        L --> N["Enhanced Chinese Prompt"]
        M --> O["Enhanced English Prompt"]
    end
    
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#bbf,stroke:#333,stroke-width:2px
    style K fill:#bfb,stroke:#333,stroke-width:2px
```

Sources: [src/examples/tools/prompt_utils.py:1-129](), [README.md:118-134]()

## Core Components

### Main Entry Point

The `rewrite()` function serves as the primary interface for prompt enhancement, orchestrating the entire optimization pipeline:

| Function | Purpose | Location |
|----------|---------|----------|
| `rewrite()` | Main entry point for prompt enhancement | [src/examples/tools/prompt_utils.py:122-129]() |
| `get_caption_language()` | Detects Chinese characters in input | [src/examples/tools/prompt_utils.py:30-39]() |
| `polish_prompt_zh()` | Chinese prompt optimization | [src/examples/tools/prompt_utils.py:74-119]() |
| `polish_prompt_en()` | English prompt optimization | [src/examples/tools/prompt_utils.py:41-72]() |
| `api()` | DashScope API integration | [src/examples/tools/prompt_utils.py:3-27]() |

### Language Detection Mechanism

The system uses Unicode range analysis to determine prompt language:

```mermaid
flowchart TD
    A["Input: prompt string"] --> B["get_caption_language()"]
    B --> C["Scan characters"]
    C --> D{"char in range \\u4e00-\\u9fff?"}
    D -->|"Yes"| E["return 'zh'"]
    D -->|"No"| F["Continue scanning"]
    F --> G{"More characters?"}
    G -->|"Yes"| C
    G -->|"No"| H["return 'en'"]
    
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#bfb,stroke:#333,stroke-width:2px
    style H fill:#bfb,stroke:#333,stroke-width:2px
```

Sources: [src/examples/tools/prompt_utils.py:30-39]()

## Prompt Optimization Strategies

### Chinese Prompt Enhancement

The Chinese optimization system (`polish_prompt_zh`) implements comprehensive prompt rewriting with specific focus on:

- **Content Preservation**: Maintains original meaning while adding descriptive details
- **Text Rendering**: Preserves exact text content in quotes with position specifications
- **Cultural Context**: Emphasizes Chinese traditional elements for appropriate content
- **Style Matching**: Applies culturally appropriate artistic styles

The system uses an extensive system prompt with detailed examples and constraints to ensure high-quality output.

### English Prompt Enhancement

The English optimization system (`polish_prompt_en`) focuses on:

- **Visual Completeness**: Expands brief inputs with inferred details
- **Technical Specifications**: Adds composition, lighting, and style details
- **Text Preservation**: Maintains quoted text content without translation
- **Style Precision**: Matches prompts to specific artistic styles

### Magic Prompt Suffixes

Both language paths append quality enhancement suffixes:

| Language | Magic Prompt | Purpose |
|----------|-------------|---------|
| Chinese | `"超清，4K，电影级构图"` | High definition, cinematic quality |
| English | `"Ultra HD, 4K, cinematic composition"` | Technical quality specifications |

Sources: [src/examples/tools/prompt_utils.py:62](), [src/examples/tools/prompt_utils.py:109]()

## API Integration and Error Handling

### DashScope Integration

```mermaid
sequenceDiagram
    participant User
    participant rewrite as "rewrite()"
    participant api as "api()"
    participant DashScope as "DashScope API"
    
    User->>rewrite: input_prompt
    rewrite->>api: enhanced_prompt_request
    
    loop "Retry on failure"
        api->>DashScope: POST request with messages
        DashScope-->>api: response
        alt "status_code == 200"
            api-->>rewrite: polished_prompt
        else "API failure"
            api->>api: retry
        end
    end
    
    rewrite->>rewrite: add_magic_prompt
    rewrite-->>User: final_enhanced_prompt
```

Sources: [src/examples/tools/prompt_utils.py:3-27](), [src/examples/tools/prompt_utils.py:64-72](), [src/examples/tools/prompt_utils.py:110-119]()

### Configuration Requirements

The system requires the `DASHSCOPE_API_KEY` environment variable for API authentication. The API integration supports multiple Qwen models:

- `qwen-plus`
- `qwen-max` 
- `qwen-plus-latest`
- `qwen-max-latest`

### Error Handling Strategy

The enhancement functions implement persistent retry logic with error logging, ensuring robustness against temporary API failures while maintaining the original prompt if enhancement fails.

Sources: [src/examples/tools/prompt_utils.py:5-8](), [src/examples/tools/prompt_utils.py:70-71](), [src/examples/tools/prompt_utils.py:117-118]()

## Usage Integration

The prompt enhancement system integrates into the Qwen-Image pipeline through multiple interfaces:

1. **Direct Import**: `from tools.prompt_utils import rewrite`
2. **Command Line**: Via example scripts with API key configuration
3. **Web Interface**: Integrated into the multi-GPU demo server

The system operates transparently, accepting raw user prompts and returning optimized versions ready for the DiffusionPipeline.

Sources: [README.md:122-132]()

---

# Page: Language Detection and Processing

# Language Detection and Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/examples/tools/prompt_utils.py](src/examples/tools/prompt_utils.py)
- [src/examples/tools/prompt_utils_2512.py](src/examples/tools/prompt_utils_2512.py)

</details>



The Qwen-Image prompt enhancement system implements automatic language detection to route prompts to language-specific processing pipelines. The system detects Chinese vs. English input and applies culturally-appropriate enhancement strategies through the `get_caption_language()` function located in both `prompt_utils.py` and `prompt_utils_2512.py`.

For API integration details, see page [3.2](). For model-specific enhancement differences, see page [3.3]().

## Language Detection Mechanism

### get_caption_language() Function

The language detection is implemented identically in both prompt utility modules and uses Unicode range checking to identify Chinese characters:

**Function Signature:**
```python
def get_caption_language(prompt: str) -> str
```

**Detection Logic:**

| Unicode Range | Constant Values | Character Set | Detection Result |
|---------------|-----------------|---------------|------------------|
| `\u4e00` - `\u9fff` | 19968 - 40959 | CJK Unified Ideographs | Returns `'zh'` |
| All other ranges | N/A | Default (English/Latin) | Returns `'en'` |

The function performs a linear scan through each character in the input prompt. If any character falls within the CJK Unified Ideographs range, the function immediately returns `'zh'`. If no CJK characters are found after scanning the entire string, it returns `'en'` as the default language.

**Commented-out ranges:** The implementation includes commented-out additional CJK extension ranges (`\u3400-\u4dbf`, `\u20000-\u2a6df`) which are not currently used in the detection logic.

Sources: [src/examples/tools/prompt_utils.py:80-89](), [src/examples/tools/prompt_utils_2512.py:31-40]()

### Code Entity Flow Diagram: Language Detection

```mermaid
flowchart TD
    A["prompt: str"] --> B["get_caption_language(prompt)"]
    B --> C{"for char in prompt"}
    C --> D{"\\u4e00 <= char <= \\u9fff?"}
    D -->|"True"| E["return 'zh'"]
    D -->|"False"| C
    C -->|"End of string"| F["return 'en'"]
    
    E --> G["polish_prompt_zh()"]
    F --> H["polish_prompt_en()"]
    
    G --> I["api(prompt, model='qwen-plus')"]
    H --> I
```

Sources: [src/examples/tools/prompt_utils.py:80-89](), [src/examples/tools/prompt_utils_2512.py:31-40]()

## Language-Specific Processing Functions

The system routes detected languages to specialized processing functions with language-appropriate system prompts and quality enhancements.

### polish_prompt_zh() Function

The Chinese processing function implements culturally-specific prompt enhancement:

**Function Location:** Both `prompt_utils.py` and `prompt_utils_2512.py` contain this function with different SYSTEM_PROMPT content.

**Processing Steps:**

1. **System Prompt Loading**: Loads multi-line Chinese SYSTEM_PROMPT with enhancement rules
2. **Prompt Construction**: Formats as `{SYSTEM_PROMPT}\n\n用户输入：{original_prompt}\n改写输出：`
3. **API Call**: Invokes `api(prompt, model='qwen-plus')` with retry loop
4. **Text Processing**: Strips whitespace and replaces newlines with spaces
5. **Magic Suffix**: Appends `"超清，4K，电影级构图"` (Ultra-clear, 4K, cinematic composition)

**Key SYSTEM_PROMPT Features (prompt_utils.py):**

| Feature | Line Reference | Description |
|---------|----------------|-------------|
| Task Requirements | 128-138 | 9 specific enhancement rules including text handling |
| Example Gallery | 139-153 | 7 detailed rewritten prompt examples |
| Instruction Handling | 155 | Directive to rewrite instructions rather than execute them |

Sources: [src/examples/tools/prompt_utils.py:124-169](), [src/examples/tools/prompt_utils_2512.py:170-262]()

### polish_prompt_en() Function

The English processing function implements Western artistic conventions:

**Function Location:** Both `prompt_utils.py` and `prompt_utils_2512.py` contain this function with different SYSTEM_PROMPT content.

**Processing Steps:**

1. **System Prompt Loading**: Loads multi-line English SYSTEM_PROMPT with enhancement rules
2. **Prompt Construction**: Formats as `{SYSTEM_PROMPT}\n\nUser Input: {original_prompt}\n\n Rewritten Prompt:`
3. **API Call**: Invokes `api(prompt, model='qwen-plus')` with retry loop
4. **Text Processing**: Strips whitespace and replaces newlines with spaces
5. **Magic Suffix**: Appends `"Ultra HD, 4K, cinematic composition"`

**Key SYSTEM_PROMPT Features (prompt_utils.py):**

| Feature | Line Reference | Description |
|---------|----------------|-------------|
| Task Requirements | 93-99 | 5 core enhancement requirements |
| Style Examples | 101-106 | 7 rewritten prompt examples with style specifications |
| Text Rendering | 97 | Specific rules for rendering text in images with quotation marks |

Sources: [src/examples/tools/prompt_utils.py:91-122](), [src/examples/tools/prompt_utils_2512.py:42-168]()

### Code Entity Relationships: Processing Pipeline

```mermaid
graph TB
    subgraph "prompt_utils.py / prompt_utils_2512.py"
        A["rewrite(input_prompt)"] --> B["get_caption_language(input_prompt)"]
        B --> C{"lang == 'zh'"}
        C -->|"True"| D["polish_prompt_zh(input_prompt)"]
        C -->|"False"| E["polish_prompt_en(input_prompt)"]
        
        D --> F["SYSTEM_PROMPT (Chinese)"]
        E --> G["SYSTEM_PROMPT (English)"]
        
        F --> H["api(prompt, model='qwen-plus')"]
        G --> H
        
        H --> I["dashscope.Generation.call()"]
        I --> J{"response.status_code == 200"}
        J -->|"True"| K["polished_prompt"]
        J -->|"False"| L["raise Exception"]
        
        K --> M["polished_prompt.strip()"]
        M --> N["polished_prompt.replace('\\n', ' ')"]
        
        N --> O{"lang == 'zh'"}
        O -->|"True"| P["+ '超清，4K，电影级构图'"]
        O -->|"False"| Q["+ 'Ultra HD, 4K, cinematic composition'"]
        
        P --> R["return enhanced_prompt"]
        Q --> R
    end
```

Sources: [src/examples/tools/prompt_utils.py:172-179](), [src/examples/tools/prompt_utils_2512.py:265-271]()

## SYSTEM_PROMPT Characteristics

Both `polish_prompt_zh()` and `polish_prompt_en()` functions use extensive multi-line SYSTEM_PROMPT strings to guide the language model. The content differs between `prompt_utils.py` and `prompt_utils_2512.py`.

### Chinese SYSTEM_PROMPT Structure (prompt_utils.py)

The Chinese system prompt is defined at [src/examples/tools/prompt_utils.py:125-156]():

| Section | Content | Line Range |
|---------|---------|------------|
| Role Definition | Prompt optimizer (`Prompt优化师`) | 125-126 |
| Task Requirements | 9 specific rules for enhancement | 128-138 |
| Example Gallery | 7 detailed rewrite examples with before/after | 139-153 |
| Final Instruction | Direct rewriting directive | 155 |

**Key Enhancement Rules:**
- Infer and supplement details for brief inputs while preserving core content
- Enhance subject characteristics, visual style, spatial relationships
- Enclose text content in quotation marks with position and style specifications
- Match precise niche styles or choose realistic photography as default
- Output length limit: less than 200 words

### English SYSTEM_PROMPT Structure (prompt_utils.py)

The English system prompt is defined at [src/examples/tools/prompt_utils.py:92-109]():

| Section | Content | Line Range |
|---------|---------|------------|
| Role Definition | Prompt optimizer for user inputs | 92-93 |
| Task Requirements | 5 core enhancement requirements | 94-99 |
| Example Gallery | 7 rewritten prompt examples | 101-106 |
| Final Instruction | Rewrite directive with instruction handling | 108 |

**Key Enhancement Rules:**
- Add details for brief inputs without altering core content
- Refine subject characteristics, visual style, spatial relationships, composition
- Enclose text in quotation marks and specify position
- Match precise niche style aligned with user intent
- Output length limit: less than 200 words

Sources: [src/examples/tools/prompt_utils.py:91-156]()

### Differences in prompt_utils_2512.py

The `prompt_utils_2512.py` module contains significantly expanded SYSTEM_PROMPT content designed for the Qwen-Image-2512 model variant:

**Chinese SYSTEM_PROMPT (prompt_utils_2512.py):**
- Extended to [src/examples/tools/prompt_utils_2512.py:171-249]() (79 lines vs. 32 lines)
- Includes three specialized subtasks: portrait images, text-containing images, general images
- More detailed anatomical and visual description requirements
- Structured flow recommendations for portrait descriptions
- No magic_prompt suffix appended (returns polished_prompt directly)

**English SYSTEM_PROMPT (prompt_utils_2512.py):**
- Extended to [src/examples/tools/prompt_utils_2512.py:43-155]() (113 lines vs. 18 lines)
- Three-category classification system: portrait, text-containing, general
- Extensive guidelines for each category with specific output examples
- Detailed portrait description requirements (identity, facial features, clothing, pose)
- Comprehensive text rendering rules for multi-language support
- No magic_prompt suffix appended (returns polished_prompt directly)

Sources: [src/examples/tools/prompt_utils_2512.py:42-262]()

## rewrite() Entry Point Function

The `rewrite()` function serves as the public API entry point for the language detection and processing system:

**Function Signature:**
```python
def rewrite(input_prompt: str) -> str
```

**Implementation:**
```python
def rewrite(input_prompt):
    lang = get_caption_language(input_prompt)
    if lang == 'zh':
        return polish_prompt_zh(input_prompt)
    elif lang == 'en':
        return polish_prompt_en(input_prompt)
```

**Call Chain:**

1. `rewrite(input_prompt)` - Entry point
2. `get_caption_language(input_prompt)` - Returns `'zh'` or `'en'`
3. Conditional routing to `polish_prompt_zh()` or `polish_prompt_en()`
4. Each polish function calls `api(prompt, model='qwen-plus')`
5. `api()` invokes `dashscope.Generation.call()` with API authentication

This function is used by demo applications to enhance user prompts before feeding them to the diffusion pipeline. See page [2.1]() for text-to-image pipeline usage.

Sources: [src/examples/tools/prompt_utils.py:172-179](), [src/examples/tools/prompt_utils_2512.py:265-271]()

### Complete Code Entity Interaction Map

```mermaid
sequenceDiagram
    participant User
    participant rewrite
    participant get_caption_language
    participant polish_prompt_zh
    participant polish_prompt_en
    participant api
    participant dashscope
    
    User->>rewrite: "input_prompt"
    rewrite->>get_caption_language: "input_prompt"
    
    alt Contains CJK characters
        get_caption_language-->>rewrite: "zh"
        rewrite->>polish_prompt_zh: "input_prompt"
        polish_prompt_zh->>polish_prompt_zh: "Load SYSTEM_PROMPT"
        polish_prompt_zh->>polish_prompt_zh: "Format prompt with instructions"
        loop Retry until success
            polish_prompt_zh->>api: "prompt, model='qwen-plus'"
            api->>dashscope: "dashscope.Generation.call()"
            dashscope-->>api: "response"
            alt status_code == 200
                api-->>polish_prompt_zh: "polished_prompt"
            else API Error
                api-->>polish_prompt_zh: "Exception"
            end
        end
        polish_prompt_zh->>polish_prompt_zh: "strip() + replace('\\n', ' ')"
        polish_prompt_zh->>polish_prompt_zh: "+ magic_prompt"
        polish_prompt_zh-->>rewrite: "enhanced_prompt"
    else No CJK characters
        get_caption_language-->>rewrite: "en"
        rewrite->>polish_prompt_en: "input_prompt"
        polish_prompt_en->>polish_prompt_en: "Similar processing"
        polish_prompt_en-->>rewrite: "enhanced_prompt"
    end
    
    rewrite-->>User: "enhanced_prompt"
```

Sources: [src/examples/tools/prompt_utils.py:172-179](), [src/examples/tools/prompt_utils.py:80-169]()

## Error Handling and Retry Mechanism

Both `polish_prompt_zh()` and `polish_prompt_en()` implement infinite retry loops with error logging:

**Retry Loop Structure:**

```python
success = False
while not success:
    try:
        polished_prompt = api(prompt, model='qwen-plus')
        polished_prompt = polished_prompt.strip()
        polished_prompt = polished_prompt.replace("\n", " ")
        success = True
    except Exception as e:
        print(f"Error during API call: {e}")
```

**Error Handling Characteristics:**

| Aspect | Implementation | Location |
|--------|----------------|----------|
| Loop Type | `while not success` infinite loop | Lines 160-168 (prompt_utils.py) |
| Success Flag | Boolean `success` initialized to `False` | Line 160 |
| Exception Capture | Bare `except Exception as e` catches all exceptions | Line 167 |
| Error Logging | `print(f"Error during API call: {e}")` to stdout | Line 168 |
| Retry Behavior | No delay or backoff, immediate retry | N/A |
| Exit Condition | Only exits when `api()` succeeds and text processing completes | Line 166 |

**API-Level Error Handling:**

The `api()` function at [src/examples/tools/prompt_utils.py:4-28]() performs status code checking:

```python
if response.status_code == 200:
    return response.output.choices[0].message.content
else:
    raise Exception(f'Failed to post: {response}')
```

This two-level error handling ensures the system continues retrying until successful prompt enhancement, making it resilient to temporary network failures, rate limiting, or API service disruptions.

Sources: [src/examples/tools/prompt_utils.py:113-121](), [src/examples/tools/prompt_utils.py:160-168](), [src/examples/tools/prompt_utils.py:4-28]()

## Magic Prompt Enhancement

Both processing pipelines append language-specific "magic prompts" to enhance generation quality:

| Language | Magic Prompt | Translation | Purpose |
|----------|--------------|-------------|---------|
| Chinese | `超清，4K，电影级构图` | Ultra-clear, 4K, cinematic composition | Quality enhancement |
| English | `Ultra HD, 4K, cinematic composition` | Ultra HD, 4K, cinematic composition | Quality enhancement |

These standardized suffixes ensure consistent high-quality output across different languages while maintaining cultural appropriateness.

Sources: [src/examples/tools/prompt_utils.py:62](), [src/examples/tools/prompt_utils.py:109]()

---

# Page: API Integration

# API Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/examples/tools/prompt_utils.py](src/examples/tools/prompt_utils.py)

</details>



This page documents the integration with external API services used for prompt enhancement in the Qwen-Image system. Specifically, it covers the DashScope API platform integration, authentication mechanisms, request/response handling, and error management for both text-only and multimodal prompt enhancement operations.

For information about how prompts are routed based on language detection, see [Language Detection and Processing](#3.1). For model-specific enhancement logic, see [Model-Specific Enhancement](#3.3).

## DashScope API Platform

The Qwen-Image prompt enhancement system relies on Alibaba Cloud's DashScope API platform to access two external language models:

| Model | Purpose | Function | Use Case |
|-------|---------|----------|----------|
| **Qwen-Plus** | Text-only LLM | `api()` | Rewriting and enhancing text prompts for T2I generation |
| **Qwen-VL-Max** | Vision-Language Model | `edit_api()` | Polishing multimodal edit prompts with image context |

The DashScope platform provides a unified interface for making API calls to these models, handling authentication, rate limiting, and response formatting.

**Sources:** [src/examples/tools/prompt_utils.py:4-28](), [src/examples/tools/prompt_utils.py:48-77]()

## System Architecture

```mermaid
graph TB
    subgraph "User Code"
        REWRITE["rewrite(input_prompt)"]
        POLISH_EDIT["polish_edit_prompt(prompt, img)"]
    end
    
    subgraph "API Layer - prompt_utils.py"
        API_FUNC["api(prompt, model, kwargs)"]
        EDIT_API_FUNC["edit_api(prompt, img_list, model, kwargs)"]
        ENCODE["encode_image(pil_image)"]
    end
    
    subgraph "External DashScope API"
        GENERATION["dashscope.Generation.call"]
        MULTIMODAL["dashscope.MultiModalConversation.call"]
    end
    
    subgraph "Language Models"
        QWEN_PLUS["qwen-plus / qwen-plus-latest"]
        QWEN_VL_MAX["qwen-vl-max-latest"]
    end
    
    subgraph "Configuration"
        API_KEY_1["DASHSCOPE_API_KEY"]
        API_KEY_2["DASH_API_KEY"]
    end
    
    REWRITE -->|text prompt| API_FUNC
    POLISH_EDIT -->|prompt + image| EDIT_API_FUNC
    
    EDIT_API_FUNC --> ENCODE
    ENCODE -->|base64 encoded| EDIT_API_FUNC
    
    API_FUNC -->|messages| GENERATION
    EDIT_API_FUNC -->|messages + images| MULTIMODAL
    
    GENERATION --> QWEN_PLUS
    MULTIMODAL --> QWEN_VL_MAX
    
    API_KEY_1 -.auth.-> API_FUNC
    API_KEY_2 -.auth.-> EDIT_API_FUNC
    
    QWEN_PLUS -.response.-> API_FUNC
    QWEN_VL_MAX -.response.-> EDIT_API_FUNC
```

**Sources:** [src/examples/tools/prompt_utils.py:4-28](), [src/examples/tools/prompt_utils.py:48-77](), [src/examples/tools/prompt_utils.py:172-178](), [src/examples/tools/prompt_utils.py:181-262]()

## Text Enhancement API

### Function: `api(prompt, model, kwargs)`

The `api()` function handles text-only prompt enhancement by calling the DashScope Generation API with Qwen-Plus models.

**Function Signature:**
```python
def api(prompt, model, kwargs={})
```

**Parameters:**
- `prompt` (str): The system prompt and user input to be sent to the model
- `model` (str): Model identifier, must be one of: `"qwen-plus"`, `"qwen-max"`, `"qwen-plus-latest"`, `"qwen-max-latest"`
- `kwargs` (dict): Optional parameters including `response_format` for structured output

**Message Structure:**

The function constructs a message payload with two roles:
- System message: `"You are a helpful assistant."`
- User message: Contains the prompt to be enhanced

[src/examples/tools/prompt_utils.py:10-13]()

**API Call:**

```python
response = dashscope.Generation.call(
    api_key=api_key,
    model=model,
    messages=messages,
    result_format='message',
    response_format=response_format,
)
```

[src/examples/tools/prompt_utils.py:17-23]()

**Return Value:**
- On success (status_code == 200): Returns the text content from `response.output.choices[0].message.content`
- On failure: Raises an `Exception` with the full response details

**Sources:** [src/examples/tools/prompt_utils.py:4-28]()

## Multimodal Enhancement API

### Function: `edit_api(prompt, img_list, model, kwargs)`

The `edit_api()` function handles image editing prompt enhancement by sending both text and images to Qwen-VL-Max through the DashScope MultiModalConversation API.

**Function Signature:**
```python
def edit_api(prompt, img_list, model="qwen-vl-max-latest", kwargs={})
```

**Parameters:**
- `prompt` (str): The editing instruction to be enhanced
- `img_list` (list): List of PIL Image objects to provide visual context
- `model` (str): Model identifier, currently only `"qwen-vl-max-latest"` is supported
- `kwargs` (dict): Optional parameters including `response_format`

**Image Encoding:**

Before sending images to the API, they are encoded using the `encode_image()` helper function:

```python
def encode_image(pil_image):
    import io
    import base64
    buffered = io.BytesIO()
    
    # Resize if dimensions exceed 2000px
    height, width = pil_image.size
    if height > 2000 or width > 2000:
        resize_ratio = 2000 / max(height, width)
        # ... resize logic ...
    
    pil_image.save(buffered, format="PNG")
    return base64.b64encode(buffered.getvalue()).decode("utf-8")
```

[src/examples/tools/prompt_utils.py:31-45]()

**Message Structure:**

The multimodal API requires a specific message format:
- System message with role: `"you are a helpful assistant, you should provide useful answers to users."`
- User message containing an array of content items:
  - Multiple image items with base64-encoded data URIs
  - Single text item with the prompt

[src/examples/tools/prompt_utils.py:54-61]()

**API Call:**

```python
response = dashscope.MultiModalConversation.call(
    api_key=api_key,
    model=model,
    messages=messages,
    result_format='message',
    response_format=response_format,
)
```

[src/examples/tools/prompt_utils.py:65-71]()

**Return Value:**
- On success: Returns the text from `response.output.choices[0].message.content[0]['text']`
- On failure: Raises an `Exception` with the full response details

**Sources:** [src/examples/tools/prompt_utils.py:31-77]()

## Authentication and Configuration

### Environment Variables

Two separate environment variables are used for API authentication:

| Variable | Used By | Required For | Line Reference |
|----------|---------|--------------|----------------|
| `DASHSCOPE_API_KEY` | `api()` | Text enhancement (T2I prompts) | [src/examples/tools/prompt_utils.py:6-8]() |
| `DASH_API_KEY` | `edit_api()` | Multimodal enhancement (edit prompts) | [src/examples/tools/prompt_utils.py:50-52]() |

**Note:** The code uses two different environment variable names (`DASHSCOPE_API_KEY` vs `DASH_API_KEY`), though both authenticate with the same DashScope platform. This appears to be a legacy naming convention.

### Configuration Flow

```mermaid
graph LR
    subgraph "Environment"
        ENV_VAR_1["DASHSCOPE_API_KEY<br/>environment variable"]
        ENV_VAR_2["DASH_API_KEY<br/>environment variable"]
    end
    
    subgraph "Runtime Check"
        GET_1["os.environ.get('DASHSCOPE_API_KEY')"]
        GET_2["os.environ.get('DASH_API_KEY')"]
        CHECK_1["if not api_key:<br/>raise EnvironmentError"]
        CHECK_2["if not api_key:<br/>raise EnvironmentError"]
    end
    
    subgraph "API Functions"
        API_CALL_1["api() function"]
        API_CALL_2["edit_api() function"]
    end
    
    ENV_VAR_1 --> GET_1
    ENV_VAR_2 --> GET_2
    
    GET_1 --> CHECK_1
    GET_2 --> CHECK_2
    
    CHECK_1 -->|valid| API_CALL_1
    CHECK_2 -->|valid| API_CALL_2
    
    CHECK_1 -.invalid.-> ERROR_1["EnvironmentError:<br/>DASHSCOPE_API_KEY is not set"]
    CHECK_2 -.invalid.-> ERROR_2["EnvironmentError:<br/>DASH_API_KEY is not set"]
```

**Sources:** [src/examples/tools/prompt_utils.py:6-8](), [src/examples/tools/prompt_utils.py:50-52]()

### Usage Example

```bash
# For text-to-image prompt enhancement
export DASHSCOPE_API_KEY=sk-xxxxxxxxxxxxxxxxxxxx
python examples/generate_w_prompt_enhance.py

# For image editing demos (requires same key)
export DASHSCOPE_API_KEY=sk-xxxxxxxxxxxxxxxxxxxx
python examples/demo.py
```

[README.md:314-315](), [README.md:347-349]()

**Sources:** [README.md:314-315](), [README.md:347-349]()

## Error Handling and Retry Mechanisms

### Retry Logic

Both `polish_prompt_en()` and `polish_prompt_zh()` implement a retry loop to handle transient API failures:

```python
success = False
while not success:
    try:
        polished_prompt = api(prompt, model='qwen-plus')
        polished_prompt = polished_prompt.strip()
        polished_prompt = polished_prompt.replace("\n", " ")
        success = True
    except Exception as e:
        print(f"Error during API call: {e}")
```

[src/examples/tools/prompt_utils.py:113-121]()

**Behavior:**
- Infinite retry loop until a successful response is received
- Each failure prints an error message but does not terminate
- No exponential backoff or maximum retry limit
- Newlines in responses are replaced with spaces for consistency

### Edit Prompt Retry Logic

The `polish_edit_prompt()` function has similar retry logic but with additional JSON parsing:

```python
success = False
while not success:
    try:
        result = edit_api(prompt, [img])
        if isinstance(result, str):
            result = result.replace('```json','')
            result = result.replace('```','')
            result = json.loads(result)
        else:
            result = json.loads(result)
        
        polished_prompt = result['Rewritten']
        polished_prompt = polished_prompt.strip()
        polished_prompt = polished_prompt.replace("\n", " ")
        success = True
    except Exception as e:
        print(f"[Warning] Error during API call: {e}")
```

[src/examples/tools/prompt_utils.py:243-261]()

**Additional Processing:**
- Strips markdown code fence markers (````json`, `````)
- Parses JSON response to extract the `"Rewritten"` field
- Handles both string and pre-parsed JSON responses

**Sources:** [src/examples/tools/prompt_utils.py:113-121](), [src/examples/tools/prompt_utils.py:160-169](), [src/examples/tools/prompt_utils.py:243-261]()

## Response Processing Pipeline

```mermaid
graph TB
    subgraph "API Response"
        RAW_RESP["dashscope API response<br/>status_code + output"]
    end
    
    subgraph "Status Check"
        CHECK["if response.status_code == 200"]
    end
    
    subgraph "Text API Path"
        EXTRACT_TEXT["response.output.choices[0]<br/>.message.content"]
        STRIP_TEXT["polished_prompt.strip()"]
        REPLACE_NL_TEXT["replace newlines with space"]
        APPEND_MAGIC["append magic_prompt"]
    end
    
    subgraph "Edit API Path"
        EXTRACT_EDIT["response.output.choices[0]<br/>.message.content[0]['text']"]
        CLEAN_MD["remove markdown code fences"]
        PARSE_JSON["json.loads(result)"]
        EXTRACT_FIELD["result['Rewritten']"]
        STRIP_EDIT["polished_prompt.strip()"]
        REPLACE_NL_EDIT["replace newlines with space"]
    end
    
    subgraph "Error Path"
        RAISE_EXC["raise Exception with response"]
        RETRY["retry loop catches exception"]
    end
    
    RAW_RESP --> CHECK
    CHECK -->|200| EXTRACT_TEXT
    CHECK -->|200| EXTRACT_EDIT
    CHECK -->|other| RAISE_EXC
    
    EXTRACT_TEXT --> STRIP_TEXT
    STRIP_TEXT --> REPLACE_NL_TEXT
    REPLACE_NL_TEXT --> APPEND_MAGIC
    APPEND_MAGIC --> RETURN_TEXT["return enhanced prompt"]
    
    EXTRACT_EDIT --> CLEAN_MD
    CLEAN_MD --> PARSE_JSON
    PARSE_JSON --> EXTRACT_FIELD
    EXTRACT_FIELD --> STRIP_EDIT
    STRIP_EDIT --> REPLACE_NL_EDIT
    REPLACE_NL_EDIT --> RETURN_EDIT["return enhanced prompt"]
    
    RAISE_EXC --> RETRY
    RETRY -.attempt again.-> RAW_RESP
```

**Sources:** [src/examples/tools/prompt_utils.py:25-28](), [src/examples/tools/prompt_utils.py:74-77](), [src/examples/tools/prompt_utils.py:116-121](), [src/examples/tools/prompt_utils.py:246-261]()

## Model Selection and Assertions

### Supported Models

The `api()` function validates the model parameter against a whitelist:

```python
assert model in ["qwen-plus", "qwen-max", "qwen-plus-latest", "qwen-max-latest"], 
    f"Not implemented model {model}"
```

[src/examples/tools/prompt_utils.py:9]()

The `edit_api()` function currently only supports:

```python
assert model in ["qwen-vl-max-latest"], f"Not implemented model {model}"
```

[src/examples/tools/prompt_utils.py:53]()

### Model Usage Patterns

| Function | Model Used | Reasoning |
|----------|-----------|-----------|
| `polish_prompt_en()` | `qwen-plus` | Text-only English prompt rewriting |
| `polish_prompt_zh()` | `qwen-plus` | Text-only Chinese prompt rewriting |
| `polish_edit_prompt()` | Default: `qwen-vl-max-latest` | Multimodal edit instruction analysis |

[src/examples/tools/prompt_utils.py:116](), [src/examples/tools/prompt_utils.py:163]()

**Sources:** [src/examples/tools/prompt_utils.py:9](), [src/examples/tools/prompt_utils.py:53](), [src/examples/tools/prompt_utils.py:116](), [src/examples/tools/prompt_utils.py:163]()

## Integration Points

### Usage in Text-to-Image Generation

The `rewrite()` function serves as the primary entry point, detecting language and routing to the appropriate API:

```python
def rewrite(input_prompt):
    lang = get_caption_language(input_prompt)
    if lang == 'zh':
        return polish_prompt_zh(input_prompt)
    elif lang == 'en':
        return polish_prompt_en(input_prompt)
```

[src/examples/tools/prompt_utils.py:172-178]()

Both `polish_prompt_en()` and `polish_prompt_zh()` append a "magic prompt" suffix to the enhanced output:
- English: `", Ultra HD, 4K, cinematic composition."`
- Chinese: `", 超清，4K，电影级构图."`

[src/examples/tools/prompt_utils.py:112](), [src/examples/tools/prompt_utils.py:159]()

### Usage in Image Editing

The `polish_edit_prompt()` function is used directly without language detection, as it leverages the multimodal Qwen-VL-Max model which can handle both languages:

```python
from tools.prompt_utils import polish_edit_prompt
prompt = polish_edit_prompt(prompt, pil_image)
```

[README.md:322-324]()

**Sources:** [src/examples/tools/prompt_utils.py:172-178](), [src/examples/tools/prompt_utils.py:112](), [src/examples/tools/prompt_utils.py:159](), [README.md:322-324]()

## API Response Format

### Text Enhancement Response

The DashScope Generation API returns responses in the following structure:

```
response.status_code           # HTTP status code (200 for success)
response.output.choices        # List of generated completions
  [0].message.content          # String containing the enhanced prompt
```

[src/examples/tools/prompt_utils.py:25-26]()

### Multimodal Enhancement Response

The MultiModalConversation API returns a slightly different structure:

```
response.status_code                    # HTTP status code (200 for success)
response.output.choices                 # List of generated completions
  [0].message.content                   # List of content items
    [0]['text']                         # String containing the JSON response
```

[src/examples/tools/prompt_utils.py:74-75]()

The response text is expected to be JSON with a `"Rewritten"` field containing the enhanced prompt. The code handles both raw JSON strings and pre-parsed JSON objects.

**Sources:** [src/examples/tools/prompt_utils.py:25-26](), [src/examples/tools/prompt_utils.py:74-75](), [src/examples/tools/prompt_utils.py:249-256]()

---

# Page: Model-Specific Enhancement

# Model-Specific Enhancement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/examples/tools/prompt_utils_2512.py](src/examples/tools/prompt_utils_2512.py)

</details>



This document describes the specialized prompt enhancement system implemented in `prompt_utils_2512.py` for the Qwen-Image-2512 model. This system provides advanced three-category classification and detailed rewriting instructions optimized for T2I generation.

For general prompt enhancement concepts and DashScope API integration, see [Prompt Enhancement](#3). For language detection mechanisms shared across all enhancement systems, see [Language Detection and Processing](#3.1). For basic API integration patterns, see [API Integration](#3.2).

**Scope**: This page covers the model-specific enhancement logic in [src/examples/tools/prompt_utils_2512.py](), including category classification, detailed system prompts, and differences from the general enhancement system in `prompt_utils.py`.

---

## System Architecture

The 2512-specific enhancement system extends the general prompt enhancement architecture with automatic classification and category-specific rewriting instructions. Unlike the general system which applies uniform enhancement, this system adapts its enhancement strategy based on the detected image type.

```mermaid
graph TB
    USER_INPUT["User Input Prompt"]
    REWRITE_FUNC["rewrite()<br/>(Line 265)"]
    LANG_DETECT["get_caption_language()<br/>(Lines 31-40)"]
    
    POLISH_EN["polish_prompt_en()<br/>(Lines 42-168)"]
    POLISH_ZH["polish_prompt_zh()<br/>(Lines 170-262)"]
    
    SYSTEM_PROMPT_EN["SYSTEM_PROMPT (English)<br/>Lines 43-155<br/>~7300 chars"]
    SYSTEM_PROMPT_ZH["SYSTEM_PROMPT (Chinese)<br/>Lines 172-248<br/>~6500 chars"]
    
    API_CALL["api() function<br/>(Lines 4-28)<br/>Model: qwen-plus"]
    
    CLASSIFICATION["Automatic Classification:<br/>1. Portrait<br/>2. Text-Containing<br/>3. General"]
    
    ENHANCED["Enhanced Prompt<br/>(Category-Optimized)"]
    
    USER_INPUT --> REWRITE_FUNC
    REWRITE_FUNC --> LANG_DETECT
    
    LANG_DETECT -->|"'zh'"| POLISH_ZH
    LANG_DETECT -->|"'en'"| POLISH_EN
    
    POLISH_EN --> SYSTEM_PROMPT_EN
    POLISH_ZH --> SYSTEM_PROMPT_ZH
    
    SYSTEM_PROMPT_EN --> CLASSIFICATION
    SYSTEM_PROMPT_ZH --> CLASSIFICATION
    
    CLASSIFICATION --> API_CALL
    API_CALL --> ENHANCED
    
    style CLASSIFICATION fill:#f9f,stroke:#333,stroke-width:2px
    style SYSTEM_PROMPT_EN fill:#ffe,stroke:#333,stroke-width:2px
    style SYSTEM_PROMPT_ZH fill:#ffe,stroke:#333,stroke-width:2px
```

**Sources**: [src/examples/tools/prompt_utils_2512.py:1-271]()

---

## Language Detection and Entry Point

The system uses the same CJK Unicode range detection mechanism as the general enhancement system but routes to specialized polishing functions.

### `get_caption_language()` Function

[src/examples/tools/prompt_utils_2512.py:31-40]() implements Unicode-based language detection:

```python
ranges = [
    ('\u4e00', '\u9fff'),  # CJK Unified Ideographs
]
```

The function checks if any character in the prompt falls within the CJK Unified Ideographs range (`U+4E00` to `U+9FFF`). If detected, it returns `'zh'`, otherwise `'en'`.

### `rewrite()` Function

[src/examples/tools/prompt_utils_2512.py:265-271]() serves as the entry point:

| Line | Operation |
|------|-----------|
| 266 | Calls `get_caption_language(input_prompt)` |
| 267-268 | Routes to `polish_prompt_zh()` if Chinese detected |
| 269-271 | Routes to `polish_prompt_en()` if English detected |

**Sources**: [src/examples/tools/prompt_utils_2512.py:31-40](), [src/examples/tools/prompt_utils_2512.py:265-271]()

---

## Three-Category Classification System

The core differentiator of the 2512-specific enhancement is automatic classification into three distinct categories, each with specialized rewriting guidelines.

```mermaid
graph LR
    INPUT["User Prompt"]
    CLASSIFIER["LLM Classifier<br/>(Embedded in System Prompt)"]
    
    PORTRAIT["Category 1: Portrait<br/>- Human-centered<br/>- Detailed appearance<br/>- Identity & expression"]
    TEXT_IMG["Category 2: Text-Containing<br/>- Visible text elements<br/>- Font & typography<br/>- Layout description"]
    GENERAL["Category 3: General<br/>- Landscapes<br/>- Still lifes<br/>- Abstract compositions"]
    
    PORTRAIT_RULES["Portrait Guidelines<br/>(Lines 64-96 EN, 190-202 ZH)"]
    TEXT_RULES["Text Guidelines<br/>(Lines 98-129 EN, 204-228 ZH)"]
    GENERAL_RULES["General Guidelines<br/>(Lines 132-153 EN, 230-246 ZH)"]
    
    OUTPUT["Category-Optimized Prompt"]
    
    INPUT --> CLASSIFIER
    CLASSIFIER --> PORTRAIT
    CLASSIFIER --> TEXT_IMG
    CLASSIFIER --> GENERAL
    
    PORTRAIT --> PORTRAIT_RULES
    TEXT_IMG --> TEXT_RULES
    GENERAL --> GENERAL_RULES
    
    PORTRAIT_RULES --> OUTPUT
    TEXT_RULES --> OUTPUT
    GENERAL_RULES --> OUTPUT
```

### Classification Criteria

| Category | Trigger Conditions | Key Characteristics |
|----------|-------------------|---------------------|
| **Portrait** | Human subject is central, or terms like 'portrait'/'headshot' appear | Ethnicity, age, facial features, clothing, pose, expression |
| **Text-Containing** | Visible text elements (signs, screens, posters, packaging) | Text transcription, font style, layout direction, positioning |
| **General** | No human subjects or text; landscapes, still lifes, abstract compositions | Visual elements, spatial layering, lighting, atmosphere |

**Sources**: [src/examples/tools/prompt_utils_2512.py:42-155](), [src/examples/tools/prompt_utils_2512.py:170-248]()

---

## Core Requirements (All Categories)

Before category-specific processing, the system enforces five universal requirements embedded in both `SYSTEM_PROMPT` variables.

### Universal Requirements Table

| Requirement | Lines (EN) | Lines (ZH) | Description |
|-------------|-----------|-----------|-------------|
| **Natural Language** | 49-50 | 176-177 | Single continuous response, no Markdown lists/bullets |
| **Visual Detail Enrichment** | 51-55 | 178-182 | Supplement logical details when lacking, preserve when sufficient |
| **Proper Noun Preservation** | 56 | 183 | Never modify names, brands, locations, IPs, URLs |
| **Text Content Representation** | 57-61 | 184-187 | Enclose all visible text in double quotes `" "` |
| **Artistic Style Specification** | 62 | 188 | Explicitly state overall style (realistic, anime, 3D, etc.) |

### Text Content Handling Rules

[src/examples/tools/prompt_utils_2512.py:57-61]() (English) and [src/examples/tools/prompt_utils_2512.py:184-187]() (Chinese) specify strict text handling:

1. **Quotation Marks**: All displayed text must be enclosed in English double quotation marks `" "`
2. **Complete Transcription**: Include content, position, layout direction (horizontal/vertical/wrapped), font style, color, size
3. **Explicit Statement**: If no text exists, must state: "The image contains no recognizable text."
4. **Avoid Vagueness**: Reject placeholders like "a list" or "a roster"; provide concrete examples

**Sources**: [src/examples/tools/prompt_utils_2512.py:48-62](), [src/examples/tools/prompt_utils_2512.py:175-188]()

---

## Category 1: Portrait Image Rewriting

### Detailed Requirements Structure

```mermaid
graph TB
    PORTRAIT_TASK["Subtask 1: Portrait Image<br/>(Lines 64-96 EN)"]
    
    REQ1["1. Subject Identity & Appearance<br/>(Lines 66-79)"]
    REQ2["2. Clothing, Hairstyle, Accessories<br/>(Lines 71-74)"]
    REQ3["3. Pose and Action<br/>(Lines 75-79)"]
    REQ4["4. Background & Environment<br/>(Line 80)"]
    REQ5["5. Other Object Details<br/>(Line 81)"]
    REQ6["6. Description Flow<br/>(Lines 82-84)"]
    REQ7["7. Conciseness<br/>(Line 85)"]
    
    PORTRAIT_TASK --> REQ1
    PORTRAIT_TASK --> REQ2
    PORTRAIT_TASK --> REQ3
    PORTRAIT_TASK --> REQ4
    PORTRAIT_TASK --> REQ5
    PORTRAIT_TASK --> REQ6
    PORTRAIT_TASK --> REQ7
    
    REQ1 --> IDENTITY["Identity: ethnicity, gender, specific age"]
    REQ1 --> FACIAL["Facial: face shape, eyes, nose, mouth, expression"]
    REQ1 --> SKIN["Skin: tone, texture, makeup details"]
    
    REQ2 --> CLOTHING["Garments: type, fabric, texture"]
    REQ2 --> HAIR["Hair: color, length, texture, style"]
    REQ2 --> ACCESS["Accessories: headwear, jewelry, glasses"]
    
    REQ3 --> POSTURE["Body posture & stance"]
    REQ3 --> GAZE["Gaze & head position"]
    REQ3 --> HANDS["Hand & arm gestures"]
```

### Key Portrait Specifications

[src/examples/tools/prompt_utils_2512.py:66-85]() defines seven detailed requirements:

**1. Subject Identity** (Lines 66-70):
- **Must specify**: Ethnicity (e.g., "East Asian", "West African", "Scandinavian")
- **Must specify**: Gender (male, female)
- **Must specify**: Specific age or narrow range (e.g., "25-year-old", "in her early 40s")
- **Avoid vague terms**: "young", "old"

**2. Facial Characteristics** (Lines 68-69):
- Face shape (oval, square, heart-shaped)
- Eye details (almond-shaped, deep-set; emerald green, deep brown)
- Nose (aquiline, button)
- Mouth (full lips, defined cupid's bow)
- Precise expression (faint knowing smile, serene contemplation)

**3. Skin and Makeup** (Line 70):
- Skin tone: porcelain, olive, tan, deep ebony
- Texture: smooth with dewy finish, matte, weathered
- Makeup elements: eyeshadow, eyeliner, eyelashes, eyebrow shape, lipstick, blush, highlight

**4. Recommended Flow** (Lines 82-84):
- Start: Overall identity (ethnicity, gender, age)
- Middle: Clothing, hairstyle, facial details
- End: Pose and environment

**5. Conciseness** (Line 85): Target ~200 words (English) or ~150 characters (Chinese, Line 198)

### Example Portrait Output

[src/examples/tools/prompt_utils_2512.py:87-96]() provides multiple detailed examples demonstrating the expected output quality. One example (Lines 87-88):

> "A young East Asian woman with fair skin and black hair styled in a high bun adorned with a floral crown of deep red and orange roses and chrysanthemums. She wears a white traditional-style garment with red trim, cloud-patterned collar, golden frog closures, and embroidered flowers. Her makeup includes fine eyebrows, defined eyeliner, voluminous lashes, and matte dusty rose lipstick; a small mole is visible on her left cheek..."

**Sources**: [src/examples/tools/prompt_utils_2512.py:64-96](), [src/examples/tools/prompt_utils_2512.py:190-202]()

---

## Category 2: Text-Containing Image Rewriting

### Text Enhancement Requirements

```mermaid
graph TB
    TEXT_TASK["Subtask 2: Text-Containing<br/>(Lines 98-129 EN)"]
    
    FAITHFULNESS["1. Faithful Text Reproduction<br/>(Lines 100-105)"]
    RELATIONSHIP["2. Text-Carrier Relationship<br/>(Lines 106-108)"]
    ENVIRONMENT["3. Environment & Atmosphere<br/>(Lines 109-112)"]
    INFOGRAPHIC["4. Infographic Scenarios<br/>(Lines 113-117)"]
    
    TEXT_TASK --> FAITHFULNESS
    TEXT_TASK --> RELATIONSHIP
    TEXT_TASK --> ENVIRONMENT
    TEXT_TASK --> INFOGRAPHIC
    
    FAITHFULNESS --> LOC["Location: sign, screen, clothing, packaging"]
    FAITHFULNESS --> TRANSCRIBE["Transcription: punctuation, capitalization, line breaks"]
    FAITHFULNESS --> STYLE["Font: handwritten, serif, calligraphy, pixel art"]
    FAITHFULNESS --> LANG["Language: retain original, specify language"]
    
    RELATIONSHIP --> PRESENT["Presentation: printed, LED, neon, embroidered"]
    RELATIONSHIP --> ROLE["Role: title, slogan, brand logo, decoration"]
    RELATIONSHIP --> SPATIAL["Spatial: held, posted, projected"]
    
    INFOGRAPHIC --> SUPPLEMENT["Add layout & specific example text"]
    INFOGRAPHIC --> CONCRETE["Provide exact words/numbers, not vague placeholders"]
    INFOGRAPHIC --> EXAMPLE["Example: 'Coordinates: X=150, Y=300'<br/>not 'object attributes'"]
```

### Text Handling Specifics

[src/examples/tools/prompt_utils_2512.py:100-117]() defines four key requirements:

**1. Faithful Reproduction** (Lines 100-105):
- **Location specification**: On a sign, screen, clothing, packaging, poster
- **Complete transcription**: All visible text with punctuation, capitalization, line breaks, layout direction
- **Font description**: Style (handwritten, serif, calligraphy), color, size, clarity, outlines/shadows
- **Non-English text**: Retain original and specify language

**2. Text-Carrier Relationship** (Lines 106-108):
- Presentation method (printed, LED screen, neon light, embroidered, graffiti)
- Compositional role (title, slogan, brand logo, decoration)
- Spatial relationship (held in hand, posted on wall, projected)

**3. Infographic Text Supplementation** (Lines 113-117):
Critical rule: When text is implied but incomplete, must provide **exact, specific text content**, not vague descriptions.

| Incorrect (Vague) | Correct (Specific) |
|-------------------|-------------------|
| "a list of names" | "Names: Alice Johnson, Bob Smith, Carol Davis" |
| "a chart" | "Chart titled 'Monthly Sales' showing January: $45,000, February: $52,000" |
| "with accompanying text" | "Text reads: 'Coordinates: X=150, Y=300', 'Rotation: 45°', 'Material: Carbon Fiber'" |

### Example Text-Containing Output

[src/examples/tools/prompt_utils_2512.py:119-130]() provides examples. One complex infographic example (Lines 122-123):

> "The image is titled '疾病传播模型：SIR模型与群体免疫' (Disease Transmission Model: SIR Model and Herd Immunity). It features three main sections.\n\nTop Section:\n- On the left, a group of five illustrated people labeled 'S：易感者' (S: Susceptible), with subtext '未感染人群，无免疫力' (Uninfected population, no immunity)..."

Note the explicit transcription of all labels, subtexts, and detailed layout descriptions.

**Sources**: [src/examples/tools/prompt_utils_2512.py:98-130](), [src/examples/tools/prompt_utils_2512.py:204-228]()

---

## Category 3: General Image Rewriting

### General Image Requirements

```mermaid
graph TB
    GENERAL_TASK["Subtask 3: General Image<br/>(Lines 132-153 EN)"]
    
    VISUAL["1. Core Visual Components<br/>(Lines 134-138)"]
    SCENE["2. Scene & Atmosphere<br/>(Lines 139-142)"]
    RELATIONSHIPS["3. Visual Relationships<br/>(Lines 143-146)"]
    
    GENERAL_TASK --> VISUAL
    GENERAL_TASK --> SCENE
    GENERAL_TASK --> RELATIONSHIPS
    
    VISUAL --> SUBJECT["Subject: type, quantity, form, color, material, state"]
    VISUAL --> SPATIAL["Spatial: foreground, midground, background layers"]
    VISUAL --> LIGHTING["Lighting: direction, contrast, hues, highlights/shadows"]
    VISUAL --> TEXTURE["Texture: smooth, rough, metallic, transparent"]
    
    SCENE --> SETTING["Setting: natural, urban, interior, staged"]
    SCENE --> TIME["Time/Weather: mist, sun, dampness, snow, golden hour"]
    SCENE --> EMOTION["Emotion: cozy, lonely, mysterious, high-tech"]
    
    RELATIONSHIPS --> FUNCTION["Functional: teapot & cup, utensils & food"]
    RELATIONSHIPS --> DYNAMIC["Dynamic: wind blowing curtains, water hitting rocks"]
    RELATIONSHIPS --> SCALE["Scale: towering skyscrapers, macro close-ups"]
```

### Component Breakdown

[src/examples/tools/prompt_utils_2512.py:134-146]() specifies three main elements:

**1. Core Visual Components** (Lines 134-138):
- **Subject properties**: Type, quantity, form, color, material, state (static/moving), distinctive details
- **Spatial layering**: Foreground, midground, background; relative positions and distances
- **Lighting and color**: Light source direction, contrast, dominant hues, highlights/reflections/shadows
- **Surface textures**: Smooth, rough, metallic, fabric-like, transparent, frosted

**2. Scene and Atmosphere** (Lines 139-142):
- **Setting type**: Natural landscape, urban architecture, interior space, staged still life
- **Time and weather**: Morning mist, midday sun, post-rain dampness, snowy night, golden hour
- **Emotional tone**: Cozy, lonely, mysterious, high-tech, vibrant

**3. Multi-Object Relationships** (Lines 143-146):
- **Functional connections**: Teapot and cup, utensils and food
- **Dynamic interactions**: Wind blowing curtains, water hitting rocks
- **Scale and proportion**: Towering skyscrapers, boulders vs. people, macro close-ups

### Example General Output

[src/examples/tools/prompt_utils_2512.py:148-153]() provides examples, including (Line 148):

> "A rugged mountain landscape under a clear blue sky with scattered white clouds. Snow-capped peaks dominate the background, with steep rocky slopes and visible glaciers. In the foreground, a rocky trail with scattered boulders and dry golden grass leads toward the mountains. Two red wooden trail markers stand on the right side of the path, one pointing left and the other pointing right; neither contains any visible text or inscriptions. No people, animals, or man-made structures beyond the trail markers are present..."

**Sources**: [src/examples/tools/prompt_utils_2512.py:132-153](), [src/examples/tools/prompt_utils_2512.py:230-246]()

---

## API Integration and Execution Flow

### `api()` Function Implementation

[src/examples/tools/prompt_utils_2512.py:4-28]() implements the DashScope API call:

```mermaid
graph TB
    API_FUNC["api(prompt, model, kwargs)"]
    ENV_CHECK["Check DASH_API_KEY<br/>(Lines 6-8)"]
    MODEL_ASSERT["Assert model in allowed list<br/>(Line 9)"]
    MSG_CONSTRUCT["Construct messages<br/>(Lines 10-13)"]
    
    API_CALL["dashscope.Generation.call()<br/>(Lines 17-23)"]
    
    SUCCESS_CHECK{"Status 200?<br/>(Line 25)"}
    RETURN_CONTENT["Return message content<br/>(Line 26)"]
    RAISE_ERROR["Raise Exception<br/>(Line 28)"]
    
    API_FUNC --> ENV_CHECK
    ENV_CHECK -->|"Key exists"| MODEL_ASSERT
    ENV_CHECK -->|"Key missing"| RAISE_ENV["Raise EnvironmentError"]
    
    MODEL_ASSERT -->|"Valid"| MSG_CONSTRUCT
    MODEL_ASSERT -->|"Invalid"| RAISE_ASSERT["Raise AssertionError"]
    
    MSG_CONSTRUCT --> API_CALL
    API_CALL --> SUCCESS_CHECK
    
    SUCCESS_CHECK -->|"Yes"| RETURN_CONTENT
    SUCCESS_CHECK -->|"No"| RAISE_ERROR
```

### Environment Variable

**Required**: `DASH_API_KEY` environment variable must be set (note: different from `DASHSCOPE_API_KEY` used in general `prompt_utils.py`).

[src/examples/tools/prompt_utils_2512.py:6-8]():
```python
api_key = os.environ.get('DASH_API_KEY')
if not api_key:
    raise EnvironmentError("DASH_API_KEY is not set")
```

### Supported Models

[src/examples/tools/prompt_utils_2512.py:9]() restricts to four Qwen models:
- `qwen-plus`
- `qwen-max`
- `qwen-plus-latest`
- `qwen-max-latest`

### Message Structure

[src/examples/tools/prompt_utils_2512.py:10-13]() constructs a simple two-message conversation:
```python
messages = [
    {'role': 'system', 'content': 'You are a helpful assistant.'},
    {'role': 'user', 'content': prompt}
]
```

**Sources**: [src/examples/tools/prompt_utils_2512.py:4-28]()

---

## Polish Functions and Retry Logic

### `polish_prompt_en()` Function

```mermaid
graph TB
    POLISH_EN["polish_prompt_en(original_prompt)<br/>(Lines 42-168)"]
    
    SYSTEM_DEF["Define SYSTEM_PROMPT<br/>(Lines 43-155)<br/>~7300 characters"]
    STRIP["Strip whitespace<br/>(Line 156)"]
    FORMAT["Format prompt string<br/>(Line 157)"]
    
    RETRY_LOOP["Retry loop<br/>(Lines 160-167)"]
    API_TRY["Try: api(prompt, 'qwen-plus')<br/>(Line 162)"]
    STRIP_RESULT["Strip & replace newlines<br/>(Lines 163-164)"]
    SUCCESS_FLAG["Set success=True<br/>(Line 165)"]
    
    CATCH["Catch Exception<br/>(Lines 166-167)"]
    PRINT_ERROR["Print error message"]
    RETRY["Loop continues"]
    
    RETURN["Return polished_prompt<br/>(Line 168)"]
    
    POLISH_EN --> SYSTEM_DEF
    SYSTEM_DEF --> STRIP
    STRIP --> FORMAT
    FORMAT --> RETRY_LOOP
    
    RETRY_LOOP --> API_TRY
    API_TRY --> STRIP_RESULT
    STRIP_RESULT --> SUCCESS_FLAG
    SUCCESS_FLAG --> RETURN
    
    API_TRY -->|"Exception"| CATCH
    CATCH --> PRINT_ERROR
    PRINT_ERROR --> RETRY
    RETRY --> API_TRY
```

### Retry Mechanism

Both `polish_prompt_en()` and `polish_prompt_zh()` implement infinite retry loops:

[src/examples/tools/prompt_utils_2512.py:159-167]():
```python
success=False
while not success:
    try:
        polished_prompt = api(prompt, model='qwen-plus')
        polished_prompt = polished_prompt.strip()
        polished_prompt = polished_prompt.replace("\n", " ")
        success = True
    except Exception as e:
        print(f"Error during API call: {e}")
```

### Prompt Formatting

[src/examples/tools/prompt_utils_2512.py:157]() (English):
```python
prompt = f"{SYSTEM_PROMPT}\n\nUser Input: {original_prompt}\n\n Rewritten Prompt:"
```

[src/examples/tools/prompt_utils_2512.py:251]() (Chinese):
```python
prompt = f'''{SYSTEM_PROMPT}\n\n用户输入：{original_prompt}\n改写输出：'''
```

Note: The system constructs a single prompt string containing both the extensive system instructions and the user input, then sends it to the API for processing.

**Sources**: [src/examples/tools/prompt_utils_2512.py:42-168](), [src/examples/tools/prompt_utils_2512.py:170-262]()

---

## Differences from General `prompt_utils.py`

### Feature Comparison

| Feature | `prompt_utils.py` (General) | `prompt_utils_2512.py` (Specific) |
|---------|----------------------------|----------------------------------|
| **API Key Variable** | `DASHSCOPE_API_KEY` | `DASH_API_KEY` |
| **Classification** | None (uniform enhancement) | Three-category automatic classification |
| **System Prompt Length** | Shorter, general guidelines | ~7300 chars (EN), ~6500 chars (ZH) |
| **Portrait Guidelines** | Basic | 7 detailed requirements with ~200-word target |
| **Text Guidelines** | Basic text transcription | Explicit infographic supplementation rules |
| **General Guidelines** | Basic scene description | Three-component breakdown (visual, scene, relationships) |
| **Example Count** | Fewer | 10+ detailed examples per category (EN) |
| **Output Format** | Basic enhancement | Category-optimized with specific flows |
| **Multimodal Support** | Yes (`edit_api()` for images) | No (text-only enhancement) |

### Architecture Differences

```mermaid
graph TB
    subgraph GENERAL["General prompt_utils.py"]
        G_INPUT["User Prompt"]
        G_LANG["Language Detection"]
        G_POLISH_EN["polish_prompt_en()<br/>Basic enhancement"]
        G_POLISH_ZH["polish_prompt_zh()<br/>Basic enhancement"]
        G_EDIT["polish_edit_prompt()<br/>Multimodal VLM"]
        G_OUTPUT["Enhanced Prompt"]
        
        G_INPUT --> G_LANG
        G_LANG --> G_POLISH_EN
        G_LANG --> G_POLISH_ZH
        G_INPUT --> G_EDIT
        G_POLISH_EN --> G_OUTPUT
        G_POLISH_ZH --> G_OUTPUT
        G_EDIT --> G_OUTPUT
    end
    
    subgraph SPECIFIC["Specific prompt_utils_2512.py"]
        S_INPUT["User Prompt"]
        S_LANG["Language Detection"]
        S_POLISH_EN["polish_prompt_en()<br/>Category-specific"]
        S_POLISH_ZH["polish_prompt_zh()<br/>Category-specific"]
        S_CLASSIFY["Auto-Classification:<br/>Portrait/Text/General"]
        S_OUTPUT["Category-Optimized Prompt"]
        
        S_INPUT --> S_LANG
        S_LANG --> S_POLISH_EN
        S_LANG --> S_POLISH_ZH
        S_POLISH_EN --> S_CLASSIFY
        S_POLISH_ZH --> S_CLASSIFY
        S_CLASSIFY --> S_OUTPUT
    end
```

### Key Architectural Differences

1. **Classification Layer**: The 2512-specific system embeds classification logic within the system prompt itself, allowing the LLM to automatically determine the category and apply appropriate guidelines.

2. **System Prompt Complexity**: 
   - General: ~1000-2000 characters with basic guidelines
   - 2512-specific: ~7300 characters (English) with detailed category-specific requirements

3. **Multimodal Absence**: The 2512-specific system does not include `edit_api()` or `polish_edit_prompt()` functions for vision-language enhancement, focusing solely on text-to-image prompt optimization.

4. **Environment Variables**: Different API key variable names prevent conflicts when both systems are used in the same deployment.

**Sources**: [src/examples/tools/prompt_utils_2512.py:1-271]()

---

## Usage Example Flow

### Complete Enhancement Pipeline

```mermaid
sequenceDiagram
    participant User
    participant rewrite
    participant get_caption_language
    participant polish_prompt_en
    participant SYSTEM_PROMPT
    participant api
    participant DashScope
    
    User->>rewrite: "A young woman with red hair"
    rewrite->>get_caption_language: Check language
    get_caption_language-->>rewrite: 'en' (no CJK)
    
    rewrite->>polish_prompt_en: Process
    polish_prompt_en->>SYSTEM_PROMPT: Construct prompt with guidelines
    SYSTEM_PROMPT-->>polish_prompt_en: Full prompt string
    
    polish_prompt_en->>api: prompt, model='qwen-plus'
    api->>DashScope: API call with DASH_API_KEY
    
    DashScope-->>api: "A young woman of Caucasian ethnicity..."
    api-->>polish_prompt_en: Enhanced response
    
    polish_prompt_en->>polish_prompt_en: Strip & replace newlines
    polish_prompt_en-->>rewrite: Category-optimized prompt
    rewrite-->>User: Detailed portrait description
```

### Code Usage Pattern

```python
from examples.tools.prompt_utils_2512 import rewrite

# Set environment variable
os.environ['DASH_API_KEY'] = 'your-dashscope-api-key'

# Simple enhancement
user_prompt = "一位年轻女性，穿着旗袍"
enhanced_prompt = rewrite(user_prompt)
# Returns detailed Chinese prompt with ethnicity, age, clothing details, 
# pose, environment, lighting, etc.

# The system automatically:
# 1. Detects language (Chinese via CJK check)
# 2. Routes to polish_prompt_zh()
# 3. Classifies as portrait category
# 4. Applies 7 portrait-specific requirements
# 5. Returns ~150-character enhanced description
```

**Sources**: [src/examples/tools/prompt_utils_2512.py:265-271]()

---

## Performance Considerations

### API Call Overhead

| Operation | Time Complexity | Notes |
|-----------|----------------|-------|
| `get_caption_language()` | O(n) where n = prompt length | Linear scan through characters |
| `api()` call to DashScope | Network latency + LLM inference | Typically 1-5 seconds |
| Retry loop | Unbounded | Infinite retries on failure |
| String processing | O(n) | Strip and replace operations |

### System Prompt Size Impact

The extensive system prompts (~7300 characters for English) increase:
- **Token count**: Higher input tokens consumed per API call
- **API cost**: Larger prompts = more tokens = higher cost
- **Latency**: Longer prompts may slightly increase inference time

### Retry Behavior

[src/examples/tools/prompt_utils_2512.py:159-167]() implements infinite retry without backoff:
- **Risk**: Can block indefinitely on persistent API failures
- **Mitigation**: Manual intervention required if API is down
- **Improvement opportunity**: Add exponential backoff or max retry limit

**Sources**: [src/examples/tools/prompt_utils_2512.py:31-40](), [src/examples/tools/prompt_utils_2512.py:159-167]()

---

## Summary

The `prompt_utils_2512.py` system provides model-specific enhancement for Qwen-Image-2512 through:

1. **Three-category classification**: Automatic routing to portrait, text-containing, or general image guidelines
2. **Detailed system prompts**: ~7300-character English and ~6500-character Chinese instruction sets
3. **Category-specific requirements**: 7 portrait requirements, 4 text-containing requirements, 3 general requirements
4. **Extensive examples**: 10+ reference examples demonstrating expected output quality
5. **DashScope integration**: Uses `qwen-plus` model with `DASH_API_KEY` authentication
6. **Infinite retry logic**: Automatic retry on API failures without backoff

This specialized system complements the general `prompt_utils.py` by providing deeper, more structured enhancement tailored to the Qwen-Image-2512 model's capabilities.

**Sources**: [src/examples/tools/prompt_utils_2512.py:1-271]()

---

# Page: Multi-GPU Deployment

# Multi-GPU Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/examples/demo.py](src/examples/demo.py)

</details>



## Purpose and Scope

This document describes the deployment infrastructure for production use of Qwen-Image models, focusing on the multi-GPU server architecture that enables concurrent request handling and resource optimization. The system provides two primary deployment modes:

1. **Multi-GPU API Server** - Production-ready server with queue-based task distribution across multiple GPUs
2. **Single-GPU Demo** - Lightweight Gradio demo for development and HuggingFace Spaces deployment

For detailed pipeline usage and model initialization, see [Core Usage](#2). For platform-specific deployment configurations, see [Platform Integration](#5).

**Sources:** [README.md:327-350](), [src/examples/demo.py:1-30]()

---

## Deployment Architecture Overview

The Qwen-Image repository supports two distinct deployment modes, each optimized for different use cases and resource constraints.

### Deployment Options Comparison

| Feature | Multi-GPU Server | Single-GPU Demo |
|---------|------------------|-----------------|
| **File** | `src/examples/demo.py` | `src/examples/edit_demo.py` |
| **Concurrency** | Queue-based, configurable | Single request at a time |
| **GPU Usage** | Multiple GPUs with load balancing | Single GPU |
| **Queue Management** | Task queue with timeout protection | No queue |
| **Configuration** | Environment variables | HuggingFace Spaces decorators |
| **Use Case** | Production API server | Development/HF Spaces |
| **Complexity** | Multiprocessing with IPC | Simple single-process |

**Deployment Architecture: System Components**

```mermaid
graph TB
    subgraph "Multi-GPU Deployment"
        MGR["MultiGPUManager<br/>(demo.py:138-286)"]
        TQ["task_queue<br/>Queue(TASK_QUEUE_SIZE)"]
        RQ["result_queue<br/>Queue()"]
        SE["stop_event<br/>Event()"]
        
        W1["GPUWorker Process 0<br/>(demo.py:32-131)"]
        W2["GPUWorker Process 1"]
        W3["GPUWorker Process N-1"]
        
        PIPE1["DiffusionPipeline<br/>cuda:0"]
        PIPE2["DiffusionPipeline<br/>cuda:1"]
        PIPE3["DiffusionPipeline<br/>cuda:N-1"]
    end
    
    subgraph "Single-GPU Deployment"
        SINGLE["edit_demo.py<br/>@spaces.GPU"]
        SINGLE_PIPE["QwenImageEditPipeline<br/>cuda:0"]
    end
    
    subgraph "Configuration"
        ENV1["NUM_GPUS_TO_USE"]
        ENV2["TASK_QUEUE_SIZE=100"]
        ENV3["TASK_TIMEOUT=300"]
    end
    
    MGR --> TQ
    MGR --> RQ
    MGR --> SE
    
    TQ --> W1
    TQ --> W2
    TQ --> W3
    
    W1 --> PIPE1
    W2 --> PIPE2
    W3 --> PIPE3
    
    RQ --> MGR
    
    ENV1 -.configures.-> MGR
    ENV2 -.configures.-> TQ
    ENV3 -.configures.-> MGR
    
    SINGLE --> SINGLE_PIPE
```

**Sources:** [src/examples/demo.py:25-28](), [src/examples/demo.py:138-168](), [README.md:339-343]()

---

## Multi-GPU Server Architecture

The multi-GPU server implements a producer-consumer pattern with the following core components:

### Core Components

**MultiGPUManager**
- Manages the overall task distribution lifecycle
- Maintains `task_queue` (multiprocessing.Queue) and `result_queue` 
- Spawns GPU worker processes using `multiprocessing.Process`
- Implements timeout protection via threading events
- Located at [src/examples/demo.py:138-286]()

**GPUWorker** 
- Independent process running on a dedicated GPU device
- Initializes `DiffusionPipeline.from_pretrained()` on assigned GPU
- Consumes tasks from `task_queue`, processes inference, publishes to `result_queue`
- Each worker runs the `gpu_worker_process()` function at [src/examples/demo.py:133-135]()
- Worker implementation at [src/examples/demo.py:32-131]()

**Task Flow**

```mermaid
sequenceDiagram
    participant G as "Gradio Interface<br/>(infer function)"
    participant M as "MultiGPUManager"
    participant TQ as "task_queue<br/>(Queue)"
    participant W as "GPUWorker Process"
    participant P as "DiffusionPipeline"
    participant RQ as "result_queue<br/>(Queue)"
    
    G->>G: "rewrite(prompt)"
    G->>M: "submit_task_with_progress()"
    M->>M: "Generate task_id"
    M->>TQ: "task_queue.put(task)"
    
    Note over W,P: "Worker loop on GPU device"
    W->>TQ: "task_queue.get(timeout=1)"
    W->>P: "pipe(prompt, ...)"
    P-->>W: "images[0]"
    W->>RQ: "result_queue.put(result)"
    
    Note over M: "Result processing thread"
    M->>RQ: "result_queue.get()"
    M->>M: "pending_tasks[task_id]['event'].set()"
    M-->>G: "Return result image"
```

**Sources:** [src/examples/demo.py:188-258](), [src/examples/demo.py:59-102](), [src/examples/demo.py:104-130]()

---

## Configuration

The multi-GPU deployment is controlled via environment variables read at startup:

### Environment Variables

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `NUM_GPUS_TO_USE` | int | `torch.cuda.device_count()` | Number of GPU workers to spawn |
| `TASK_QUEUE_SIZE` | int | 100 | Maximum tasks in queue before blocking |
| `TASK_TIMEOUT` | int | 300 | Task timeout in seconds |

Configuration is loaded at [src/examples/demo.py:25-28]():

```python
NUM_GPUS_TO_USE = int(os.environ.get("NUM_GPUS_TO_USE", torch.cuda.device_count()))  
TASK_QUEUE_SIZE = int(os.environ.get("TASK_QUEUE_SIZE", 100))  
TASK_TIMEOUT = int(os.environ.get("TASK_TIMEOUT", 300))
```

### Initialization Flow

The `MultiGPUManager` is lazily initialized when the first request arrives via the `initialize_gpu_manager()` function at [src/examples/demo.py:291-309](). This approach:

- Avoids CUDA initialization in the main process
- Ensures proper multiprocessing context (`spawn` mode set at line 15)
- Enables each worker to independently initialize CUDA on its assigned device

**MultiGPUManager Initialization**

```mermaid
graph LR
    START["First Request"]
    CHECK{"gpu_manager<br/>== None?"}
    INIT["initialize_gpu_manager()"]
    CREATE["MultiGPUManager()"]
    SPAWN["start_workers()"]
    
    WORKERS["Spawn N processes:<br/>gpu_worker_process(gpu_id, ...)"]
    LOAD["Each worker:<br/>torch.cuda.set_device(gpu_id)<br/>pipe.from_pretrained()"]
    THREAD["Start result_thread:<br/>_process_results()"]
    READY["Ready for inference"]
    
    START --> CHECK
    CHECK -->|Yes| INIT
    CHECK -->|No| READY
    INIT --> CREATE
    CREATE --> SPAWN
    SPAWN --> WORKERS
    SPAWN --> THREAD
    WORKERS --> LOAD
    LOAD --> READY
```

**Sources:** [src/examples/demo.py:291-309](), [src/examples/demo.py:152-168](), [src/examples/demo.py:42-54]()

---

## Queue Management and Timeout Protection

The system implements robust queue management to handle high concurrency scenarios:

### Task Queue Mechanics

1. **Task Submission** - When `submit_task_with_progress()` is called at [src/examples/demo.py:194-258]():
   - Creates unique `task_id` with timestamp
   - Attempts `task_queue.put(task, timeout=10)` 
   - Returns error if queue is full (queue.Full exception)

2. **Worker Processing** - Each `GPUWorker` at [src/examples/demo.py:104-130]():
   - Polls `task_queue.get(timeout=1)` in loop
   - Processes task via `process_task()` method
   - Publishes result to `result_queue`

3. **Result Collection** - Background thread `_process_results()` at [src/examples/demo.py:170-186]():
   - Continuously polls `result_queue.get(timeout=1)`
   - Matches `task_id` to `pending_tasks` dictionary
   - Sets threading.Event to wake waiting client

### Timeout Protection

The system implements a **300-second default timeout** for tasks. The timeout mechanism at [src/examples/demo.py:228-242]() works as follows:

```python
# Wait for result, with progress update
start_time = time.time()
while not result_event.is_set():
    if result_event.wait(timeout=2):  # Check every 2 seconds
        break
        
    if time.time() - start_time > timeout:
        # Timeout
        del self.pending_tasks[task_id]
        return {'success': False, 'error': 'Task timeout'}
```

This prevents resource leaks from stalled tasks and provides clear error messages to clients.

**Sources:** [src/examples/demo.py:194-258](), [src/examples/demo.py:104-130](), [src/examples/demo.py:170-186]()

---

## Gradio Web Interface Integration

The multi-GPU backend integrates with Gradio to provide a web UI with progress tracking. The main inference function at [src/examples/demo.py:331-396]() coordinates between the UI and GPU workers:

### Key Integration Points

1. **Lazy Initialization** - GPU manager is initialized on first request to avoid blocking server startup
2. **Progress Callbacks** - The `progress` parameter (gr.Progress) is passed through to workers via `progress_callback` in tasks
3. **Prompt Enhancement** - Automatic prompt rewriting via `rewrite(prompt)` at line 364 before GPU submission
4. **Concurrency Limiting** - Gradio's `concurrency_limit=NUM_GPUS_TO_USE` at line 509 prevents queue overflow

### Web Interface Components

The Gradio interface is defined at [src/examples/demo.py:433-511]() with:

- Text input for prompts
- Aspect ratio selector (1:1, 16:9, 9:16, 4:3, 3:4)
- Advanced settings accordion:
  - Seed control with randomization
  - Guidance scale (0.0-7.5, default 4.0)
  - Inference steps (1-50, default 50)
- Example prompts for quick testing

**Sources:** [src/examples/demo.py:331-396](), [src/examples/demo.py:433-511](), [src/examples/demo.py:316-328]()

---

## Starting the Multi-GPU Server

### Prerequisites

1. Install dependencies:
```bash
pip install git+https://github.com/huggingface/diffusers
```

2. Set DashScope API key for prompt enhancement:
```bash
export DASHSCOPE_API_KEY=sk-xxxxxxxxxxxxxxxxxxxx
```

### Launch Command

Navigate to the `src` directory and run:

```bash
cd src
export NUM_GPUS_TO_USE=4
export TASK_QUEUE_SIZE=100
export TASK_TIMEOUT=300
python examples/demo.py
```

The server will:
1. Print configuration summary at [src/examples/demo.py:29]()
2. Start Gradio server on `0.0.0.0:7860` (line 531)
3. Spawn GPU workers on first request
4. Accept concurrent requests up to queue capacity

### Resource Cleanup

The demo implements cleanup handlers at [src/examples/demo.py:514-537]() to ensure proper shutdown:

- `atexit.register(cleanup)` for normal termination
- Signal handlers for SIGINT and SIGTERM
- `gpu_manager.stop()` sends poison pills to workers and joins processes

**Sources:** [README.md:346-350](), [src/examples/demo.py:514-538](), [src/examples/demo.py:268-286]()

---

## System Monitoring

The `get_queue_status()` method at [src/examples/demo.py:259-266]() provides runtime metrics:

```python
{
    'task_queue_size': self.task_queue.qsize(),
    'result_queue_size': self.result_queue.qsize(),
    'pending_tasks': len(self.pending_tasks),
    'active_workers': len(self.worker_processes)
}
```

These metrics can be exposed via the `get_system_status()` function at [src/examples/demo.py:399-412]() for operational monitoring.

**Sources:** [src/examples/demo.py:259-266](), [src/examples/demo.py:399-412]()

---

# Page: Server Architecture

# Server Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/examples/demo.py](src/examples/demo.py)

</details>



This document describes the multi-GPU server architecture used for production deployment of Qwen-Image text-to-image generation. The system implements a queue-based task distribution architecture that enables parallel inference across multiple GPUs with automatic load balancing and timeout management.

For information about the Gradio web interface that sits on top of this architecture, see [Web Interface](#4.2). For single-GPU deployment options, see [Single-GPU Demo](#4.3).

**Sources:** [README.md:329-350](), [src/examples/demo.py:1-538]()

---

## Overview

The multi-GPU server is implemented in [src/examples/demo.py]() and provides a production-ready inference service with the following characteristics:

- **Multi-process architecture**: Separate worker processes per GPU to avoid CUDA context conflicts
- **Queue-based task distribution**: FIFO queue with configurable capacity for request management
- **Timeout protection**: Configurable timeout to prevent resource exhaustion from hanging tasks
- **Progress tracking**: Real-time progress callbacks during task execution
- **Graceful shutdown**: Proper cleanup of GPU resources and worker processes

The architecture is configured via three environment variables:
- `NUM_GPUS_TO_USE`: Number of GPUs to utilize (default: all available)
- `TASK_QUEUE_SIZE`: Maximum pending tasks (default: 100)
- `TASK_TIMEOUT`: Maximum task execution time in seconds (default: 300)

**Sources:** [src/examples/demo.py:25-30]()

---

## Architecture Components

### High-Level System Architecture

```mermaid
graph TB
    subgraph MainProcess["Main Process (Gradio Server)"]
        GradioUI["Gradio UI"]
        GPUMgr["MultiGPUManager"]
        ResultThread["Result Processing Thread"]
    end
    
    subgraph Queues["Multiprocessing Queues"]
        TaskQueue["task_queue<br/>(Queue maxsize=TASK_QUEUE_SIZE)"]
        ResultQueue["result_queue<br/>(Queue)"]
    end
    
    subgraph Worker1["GPU Process 0"]
        Worker1Inst["GPUWorker(gpu_id=0)"]
        Pipeline1["DiffusionPipeline<br/>(cuda:0)"]
    end
    
    subgraph Worker2["GPU Process 1"]
        Worker2Inst["GPUWorker(gpu_id=1)"]
        Pipeline2["DiffusionPipeline<br/>(cuda:1)"]
    end
    
    subgraph WorkerN["GPU Process N-1"]
        WorkerNInst["GPUWorker(gpu_id=N-1)"]
        PipelineN["DiffusionPipeline<br/>(cuda:N-1)"]
    end
    
    GradioUI -->|"infer()"| GPUMgr
    GPUMgr -->|"submit_task_with_progress()"| TaskQueue
    
    TaskQueue -->|"get()"| Worker1Inst
    TaskQueue -->|"get()"| Worker2Inst
    TaskQueue -->|"get()"| WorkerN
    
    Worker1Inst -->|"process_task()"| Pipeline1
    Worker2Inst -->|"process_task()"| Pipeline2
    WorkerNInst -->|"process_task()"| PipelineN
    
    Pipeline1 -->|"result"| ResultQueue
    Pipeline2 -->|"result"| ResultQueue
    PipelineN -->|"result"| ResultQueue
    
    ResultQueue -->|"get()"| ResultThread
    ResultThread -->|"notify"| GPUMgr
    GPUMgr -->|"return image"| GradioUI
```

**Description:** The system uses a producer-consumer pattern where the main Gradio process submits tasks to a shared queue, and independent GPU worker processes consume tasks and produce results. The `MultiGPUManager` coordinates task submission and result collection, while a background thread (`_process_results`) continuously monitors the result queue to match completed tasks with waiting requests.

**Sources:** [src/examples/demo.py:32-136](), [src/examples/demo.py:138-286]()

---

## Core Classes

### MultiGPUManager

The `MultiGPUManager` class [src/examples/demo.py:138-286]() orchestrates the entire multi-GPU inference system.

**Initialization Parameters:**
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model_repo_id` | str | Required | HuggingFace model identifier |
| `num_gpus` | int | `torch.cuda.device_count()` | Number of GPU workers to spawn |
| `task_queue_size` | int | 100 | Maximum task queue capacity |

**Key Attributes:**
- `task_queue`: `multiprocessing.Queue` for task submission [demo.py:142]()
- `result_queue`: `multiprocessing.Queue` for result collection [demo.py:143]()
- `stop_event`: `multiprocessing.Event` for coordinated shutdown [demo.py:144]()
- `worker_processes`: List of `Process` objects for GPU workers [demo.py:146]()
- `pending_tasks`: Dictionary mapping task IDs to result events and metadata [demo.py:148]()

**Primary Methods:**

```python
start_workers()  # Spawns worker processes and result processing thread
submit_task_with_progress(...)  # Submits task and waits for result with progress callbacks
get_queue_status()  # Returns current queue sizes and worker count
stop()  # Graceful shutdown of all workers
```

**Sources:** [src/examples/demo.py:138-286]()

### GPUWorker

The `GPUWorker` class [src/examples/demo.py:32-130]() represents a single GPU inference worker running in its own process.

**Initialization Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `gpu_id` | int | CUDA device ID (e.g., 0, 1, 2...) |
| `model_repo_id` | str | Model to load |
| `task_queue` | Queue | Shared task queue |
| `result_queue` | Queue | Shared result queue |
| `stop_event` | Event | Shutdown coordination signal |

**Lifecycle:**
1. **Initialization** [demo.py:42-57](): Calls `torch.cuda.set_device(gpu_id)` and loads `DiffusionPipeline` onto specific GPU
2. **Main Loop** [demo.py:104-130](): Continuously polls `task_queue` with 1-second timeout, processes tasks, and puts results into `result_queue`
3. **Shutdown** [demo.py:115-116](): Exits when receiving `None` (poison pill) or when `stop_event` is set

**Sources:** [src/examples/demo.py:32-136]()

---

## Task Flow and Lifecycle

### Task Submission and Processing Flow

```mermaid
sequenceDiagram
    participant User
    participant GradioUI
    participant MultiGPUManager
    participant TaskQueue
    participant GPUWorker
    participant Pipeline
    participant ResultQueue
    participant ResultThread
    
    User->>GradioUI: Submit prompt
    GradioUI->>GradioUI: rewrite(prompt)
    GradioUI->>MultiGPUManager: submit_task_with_progress(...)
    MultiGPUManager->>MultiGPUManager: Generate task_id
    MultiGPUManager->>MultiGPUManager: Create threading.Event
    MultiGPUManager->>TaskQueue: put(task)
    MultiGPUManager->>User: Progress: 0.2 "Task submitted"
    
    loop Worker polling
        GPUWorker->>TaskQueue: get(timeout=1)
        TaskQueue-->>GPUWorker: task
    end
    
    GPUWorker->>Pipeline: pipe(prompt, ..., callback_on_step_end)
    
    loop Inference steps
        Pipeline->>GPUWorker: step_callback(i, t, ...)
        GPUWorker->>User: Progress: 0.2 + (i/steps * 0.8)
    end
    
    Pipeline-->>GPUWorker: image
    GPUWorker->>ResultQueue: put(result)
    
    ResultThread->>ResultQueue: get(timeout=1)
    ResultQueue-->>ResultThread: result
    ResultThread->>MultiGPUManager: Set event for task_id
    
    MultiGPUManager->>User: Progress: 0.9 "Complete"
    MultiGPUManager-->>GradioUI: return image
    GradioUI-->>User: Display image
```

**Description:** This sequence diagram shows the complete lifecycle of a single inference request, from user submission through prompt enhancement, task queuing, GPU processing with progress updates, result collection, and final delivery back to the user.

**Sources:** [src/examples/demo.py:188-257](), [src/examples/demo.py:331-396]()

---

## Process and Thread Architecture

### Multiprocessing Configuration

The system uses `spawn` start method [demo.py:15]() to avoid CUDA context inheritance issues:

```python
mp.set_start_method('spawn', force=True)
```

This ensures each worker process has an independent CUDA context, preventing conflicts when multiple processes access different GPUs simultaneously.

**Worker Process Creation:**

Each GPU worker is spawned as a separate process using the global function `gpu_worker_process()` [demo.py:133-135]():

```python
process = Process(target=gpu_worker_process, 
                  args=(gpu_id, model_repo_id, task_queue, 
                        result_queue, stop_event))
```

The global function pattern is required because `spawn` mode pickles the target function, and instance methods cannot be properly pickled with their class context.

**Sources:** [src/examples/demo.py:15](), [src/examples/demo.py:133-135](), [src/examples/demo.py:152-161]()

### Thread Usage

The main process runs two types of threads:

1. **Gradio Event Loop** (implicit): Handles HTTP requests and UI interactions
2. **Result Processing Thread** [demo.py:164-186](): Background daemon thread that continuously monitors `result_queue` and notifies waiting tasks

```python
self.result_thread = threading.Thread(target=self._process_results)
self.result_thread.daemon = True
self.result_thread.start()
```

The result thread runs independently to avoid blocking the main thread while waiting for GPU results. It matches completed tasks to their pending events using the task ID lookup table.

**Sources:** [src/examples/demo.py:164-186]()

---

## Queue Management

### Task Queue Mechanics

The `task_queue` is a bounded multiprocessing Queue with configurable capacity [demo.py:142]():

```python
self.task_queue = Queue(maxsize=task_queue_size)  # Default: 100
```

**Task Structure:**

Each task is a dictionary containing [demo.py:200-210]():

```python
{
    'task_id': str,  # Unique identifier: "task_{counter}_{timestamp}"
    'prompt': str,
    'negative_prompt': str,
    'seed': int,
    'width': int,
    'height': int,
    'guidance_scale': float,
    'num_inference_steps': int,
    'progress_callback': callable  # For progress updates
}
```

**Timeout Handling:**

When submitting a task, the manager waits up to 10 seconds for queue space [demo.py:222]():

```python
self.task_queue.put(task, timeout=10)
```

If the queue is full, a `queue.Full` exception is caught and returned as an error [demo.py:251-253]().

**Sources:** [src/examples/demo.py:142](), [src/examples/demo.py:200-223](), [src/examples/demo.py:251-253]()

### Result Queue Mechanics

The `result_queue` is an unbounded Queue [demo.py:143]() that collects completed inference results.

**Result Structure:**

```python
{
    'task_id': str,
    'success': bool,
    'image': PIL.Image (if success=True),
    'error': str (if success=False),
    'gpu_id': int  # Which GPU processed the task
}
```

The result processing thread continuously polls this queue and updates the `pending_tasks` dictionary [demo.py:173-180]():

```python
result = self.result_queue.get(timeout=1)
task_id = result['task_id']
if task_id in self.pending_tasks:
    self.pending_tasks[task_id]['result'] = result
    self.pending_tasks[task_id]['event'].set()
```

**Sources:** [src/examples/demo.py:143](), [src/examples/demo.py:170-186](), [src/examples/demo.py:90-102]()

---

## Timeout and Error Handling

### Task Timeout Mechanism

Each submitted task has a configurable timeout (default: 300 seconds) [demo.py:189](), [demo.py:379](). The submitting thread waits for the result event with periodic checks [demo.py:228-242]():

```python
start_time = time.time()
while not result_event.is_set():
    if result_event.wait(timeout=2):  # Check every 2 seconds
        break
    if time.time() - start_time > timeout:
        del self.pending_tasks[task_id]
        return {'success': False, 'error': 'Task timeout'}
```

This ensures that slow or hanging tasks don't block the system indefinitely. Timed-out tasks are removed from the pending tasks dictionary, allowing the system to continue processing other requests.

**Sources:** [src/examples/demo.py:188-242]()

### Worker Error Handling

Each worker wraps task processing in a try-except block [demo.py:61-102]():

```python
try:
    # ... inference code ...
    return {
        'task_id': task_id,
        'image': image,
        'success': True,
        'gpu_id': self.gpu_id
    }
except Exception as e:
    return {
        'task_id': task_id,
        'success': False,
        'error': str(e),
        'gpu_id': self.gpu_id
    }
```

Failed tasks return error information instead of crashing the worker process, allowing the worker to continue processing subsequent tasks.

**Sources:** [src/examples/demo.py:59-102](), [src/examples/demo.py:111-128]()

---

## Initialization and Shutdown

### Lazy Initialization

The global `gpu_manager` instance uses lazy initialization [demo.py:289-313]() to avoid CUDA initialization in the main process before forking:

```python
gpu_manager = None  # Global variable

def initialize_gpu_manager():
    global gpu_manager
    if gpu_manager is None:
        gpu_manager = MultiGPUManager(
            model_repo_id, 
            num_gpus=NUM_GPUS_TO_USE,
            task_queue_size=TASK_QUEUE_SIZE
        )
        gpu_manager.start_workers()
```

The manager is initialized on the first inference request [demo.py:344-354]():

```python
if gpu_manager is None:
    progress(0.1, desc="Initializing GPU manager...")
    initialize_gpu_manager()
```

This pattern prevents CUDA context creation in the main process, which would be inherited by child processes and cause conflicts.

**Sources:** [src/examples/demo.py:289-313](), [src/examples/demo.py:344-354]()

### Graceful Shutdown

The system implements coordinated shutdown through multiple mechanisms:

**1. Poison Pills** [demo.py:273-278]():
```python
for _ in range(self.num_gpus):
    try:
        self.task_queue.put(None, timeout=1)  # None signals workers to exit
    except queue.Full:
        pass
```

**2. Stop Event** [demo.py:271]():
```python
self.stop_event.set()  # Signals all workers to stop polling
```

**3. Process Termination** [demo.py:280-285]():
```python
for process in self.worker_processes:
    process.join(timeout=5)
    if process.is_alive():
        process.terminate()  # Force kill if not responding
```

**4. Cleanup Hooks** [demo.py:514-528]():
```python
atexit.register(cleanup)
signal.signal(signal.SIGINT, signal_handler)
signal.signal(signal.SIGTERM, signal_handler)
```

**Sources:** [src/examples/demo.py:268-286](), [src/examples/demo.py:514-538]()

---

## Configuration and Deployment

### Environment Variables

The server is configured entirely through environment variables, allowing flexible deployment without code modification:

```bash
export NUM_GPUS_TO_USE=4          # Use 4 GPUs
export TASK_QUEUE_SIZE=100        # Queue capacity
export TASK_TIMEOUT=300           # 5-minute timeout per task
```

These are read at module import time [demo.py:25-29]():

```python
NUM_GPUS_TO_USE = int(os.environ.get("NUM_GPUS_TO_USE", torch.cuda.device_count()))
TASK_QUEUE_SIZE = int(os.environ.get("TASK_QUEUE_SIZE", 100))
TASK_TIMEOUT = int(os.environ.get("TASK_TIMEOUT", 300))
```

**Sources:** [src/examples/demo.py:25-29](), [README.md:339-344]()

### Starting the Server

To start the multi-GPU server [README.md:346-350]():

```bash
cd src
DASHSCOPE_API_KEY=sk-xxxxxxxxxxxxxxxxx python examples/demo.py
```

The server launches on `0.0.0.0:7860` by default [demo.py:531](), making it accessible from external hosts. The `DASHSCOPE_API_KEY` is required for prompt enhancement functionality (see [Prompt Enhancement](#3) for details).

**Sources:** [README.md:346-350](), [src/examples/demo.py:531]()

### Monitoring Queue Status

The system provides a `get_queue_status()` method [demo.py:259-266]() for monitoring:

```python
{
    'task_queue_size': int,      # Current pending tasks
    'result_queue_size': int,    # Completed but not retrieved
    'pending_tasks': int,        # Tasks waiting for results
    'active_workers': int        # Number of worker processes
}
```

This can be used to implement health checks or autoscaling logic.

**Sources:** [src/examples/demo.py:259-266](), [src/examples/demo.py:399-412]()

---

## Concurrency Control

### Gradio Concurrency Limit

The Gradio interface sets a concurrency limit matching the number of GPUs [demo.py:509]():

```python
gr.on(
    triggers=[run_button.click, prompt.submit],
    fn=infer,
    ...
    concurrency_limit=NUM_GPUS_TO_USE
)
```

This prevents overwhelming the system with more simultaneous HTTP requests than there are GPU workers to process them. Combined with the task queue, this provides two-level throttling:
1. **HTTP level**: Gradio queues incoming requests beyond `concurrency_limit`
2. **Task level**: `MultiGPUManager` queues tasks beyond worker capacity

**Sources:** [src/examples/demo.py:496-510]()

---

## Integration with Pipeline

### Pipeline Loading

Each worker loads a `DiffusionPipeline` instance on its assigned GPU [demo.py:42-57]():

```python
def initialize_model(self):
    torch.cuda.set_device(self.gpu_id)
    if torch.cuda.is_available():
        torch_dtype = torch.bfloat16
    else:
        torch_dtype = torch.float32
    
    self.pipe = DiffusionPipeline.from_pretrained(
        self.model_repo_id, 
        torch_dtype=torch_dtype
    )
    self.pipe = self.pipe.to(self.device)
```

The pipeline is loaded once during worker initialization and reused for all subsequent tasks, avoiding expensive reload overhead.

**Sources:** [src/examples/demo.py:42-57]()

### Inference Execution

Task processing delegates to the pipeline with progress callbacks [demo.py:76-88]():

```python
generator = torch.Generator(device=self.device).manual_seed(seed)

with torch.cuda.device(self.gpu_id):
    image = self.pipe(
        prompt=prompt,
        negative_prompt=negative_prompt,
        true_cfg_scale=guidance_scale,
        num_inference_steps=num_inference_steps,
        width=width,
        height=height,
        generator=generator,
        callback_on_step_end=step_callback
    ).images[0]
```

The `callback_on_step_end` parameter enables per-step progress updates that are forwarded to the UI via the progress callback.

**Sources:** [src/examples/demo.py:72-88]()

---

# Page: Web Interface

# Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/examples/demo.py](src/examples/demo.py)
- [src/examples/edit_demo.py](src/examples/edit_demo.py)

</details>



The Web Interface provides a user-friendly Gradio-based frontend for the Qwen-Image multi-GPU deployment system. This interface enables users to generate images through a web browser with real-time progress tracking, queue management, and automatic prompt enhancement. For information about the underlying multi-GPU server architecture, see [Server Architecture](#4.1). For basic programmatic usage without the web interface, see [DiffusionPipeline Interface](#2.1).

## Architecture Overview

The web interface follows a layered architecture that separates the frontend presentation from backend GPU processing through a sophisticated queue management system.

### Web Interface Architecture

```mermaid
graph TB
    subgraph "Gradio Frontend Layer"
        GradioBlocks["gr.Blocks"]
        UserInput["User Input Components"]
        ResultDisplay["Result Display"]
        ProgressTracker["Progress Tracking"]
    end
    
    subgraph "Interface Logic Layer"
        InferFunction["infer()"]
        StatusFunction["get_system_status()"]
        ImageSizeFunction["get_image_size()"]
    end
    
    subgraph "Backend Integration"
        MultiGPUManager["MultiGPUManager"]
        PromptRewrite["rewrite()"]
        TaskQueue["Task Queue"]
    end
    
    subgraph "Configuration"
        EnvVars["Environment Variables"]
        NUMGPUS["NUM_GPUS_TO_USE"]
        QUEUESIZE["TASK_QUEUE_SIZE"]
        TIMEOUT["TASK_TIMEOUT"]
    end
    
    UserInput --> InferFunction
    InferFunction --> PromptRewrite
    InferFunction --> MultiGPUManager
    MultiGPUManager --> TaskQueue
    ProgressTracker --> InferFunction
    StatusFunction --> MultiGPUManager
    
    EnvVars --> NUMGPUS
    EnvVars --> QUEUESIZE
    EnvVars --> TIMEOUT
    
    NUMGPUS --> MultiGPUManager
    QUEUESIZE --> MultiGPUManager
    TIMEOUT --> InferFunction
```

Sources: [src/examples/demo.py:1-538]()

### Component Integration Flow

```mermaid
sequenceDiagram
    participant User
    participant GradioInterface as "Gradio Interface"
    participant InferFunction as "infer()"
    participant PromptUtils as "rewrite()"
    participant MultiGPUManager as "MultiGPUManager"
    participant GPUWorker as "GPUWorker"
    
    User->>GradioInterface: "Submit prompt + parameters"
    GradioInterface->>InferFunction: "Call infer() with inputs"
    InferFunction->>PromptUtils: "rewrite(prompt)"
    PromptUtils-->>InferFunction: "Enhanced prompt"
    InferFunction->>MultiGPUManager: "submit_task_with_progress()"
    MultiGPUManager->>GPUWorker: "Process task via Queue"
    GPUWorker-->>MultiGPUManager: "Return generated image"
    MultiGPUManager-->>InferFunction: "Task result"
    InferFunction-->>GradioInterface: "Image + seed"
    GradioInterface-->>User: "Display result"
```

Sources: [src/examples/demo.py:331-396](), [src/examples/demo.py:188-258]()

## User Interface Components

The web interface is built using Gradio and provides a comprehensive set of controls for image generation.

### Primary Interface Elements

| Component | Type | Purpose | Code Reference |
|-----------|------|---------|----------------|
| `prompt` | `gr.Text` | Main text input for image generation prompts | [demo.py:442-447]() |
| `run_button` | `gr.Button` | Triggers image generation | [demo.py:448]() |
| `result` | `gr.Image` | Displays generated images | [demo.py:450]() |
| `negative_prompt` | `gr.Text` | Optional negative prompt input | [demo.py:453-458]() |
| `seed` | `gr.Slider` | Random seed control | [demo.py:460-466]() |
| `aspect_ratio` | `gr.Radio` | Aspect ratio selection | [demo.py:471-475]() |
| `guidance_scale` | `gr.Slider` | CFG guidance scale control | [demo.py:478-484]() |
| `num_inference_steps` | `gr.Slider` | Inference steps control | [demo.py:486-492]() |

### Supported Aspect Ratios

The interface supports multiple aspect ratios through the `get_image_size()` function:

| Ratio | Dimensions | Use Case |
|-------|------------|----------|
| 1:1 | 1328×1328 | Square images |
| 16:9 | 1664×928 | Widescreen/landscape |
| 9:16 | 928×1664 | Portrait/mobile |
| 4:3 | 1472×1140 | Traditional display |
| 3:4 | 1140×1472 | Portrait display |

Sources: [src/examples/demo.py:316-328](), [src/examples/demo.py:441-493]()

## Multi-GPU Integration

The web interface seamlessly integrates with the multi-GPU backend through lazy initialization and queue management.

### GPU Manager Integration

```mermaid
graph LR
    subgraph "Web Interface Process"
        GradioApp["Gradio Application"]
        InferFunction["infer()"]
        LazyInit["initialize_gpu_manager()"]
    end
    
    subgraph "Multi-GPU Backend"
        GlobalManager["gpu_manager (global)"]
        MultiGPUManager["MultiGPUManager"]
        WorkerProcesses["GPU Worker Processes"]
    end
    
    subgraph "Queue System"
        TaskQueue["task_queue"]
        ResultQueue["result_queue"]
        PendingTasks["pending_tasks"]
    end
    
    GradioApp --> InferFunction
    InferFunction --> LazyInit
    LazyInit --> GlobalManager
    GlobalManager --> MultiGPUManager
    MultiGPUManager --> TaskQueue
    MultiGPUManager --> ResultQueue
    MultiGPUManager --> WorkerProcesses
    TaskQueue --> WorkerProcesses
    WorkerProcesses --> ResultQueue
```

The interface uses a global `gpu_manager` instance that is lazily initialized when the first request arrives:

```python
# Global instance management
gpu_manager = None

def initialize_gpu_manager():
    global gpu_manager
    if gpu_manager is None:
        gpu_manager = MultiGPUManager(
            model_repo_id, 
            num_gpus=NUM_GPUS_TO_USE,
            task_queue_size=TASK_QUEUE_SIZE
        )
```

Sources: [src/examples/demo.py:289-312](), [src/examples/demo.py:342-354]()

## Configuration and Deployment

The web interface is configured through environment variables that control multi-GPU behavior and resource allocation.

### Environment Configuration

| Variable | Default | Purpose |
|----------|---------|---------|
| `NUM_GPUS_TO_USE` | `torch.cuda.device_count()` | Number of GPUs for parallel processing |
| `TASK_QUEUE_SIZE` | 100 | Maximum queued tasks |
| `TASK_TIMEOUT` | 300 | Task timeout in seconds |
| `DASHSCOPE_API_KEY` | Required | API key for prompt enhancement |

### Deployment Commands

```bash
# Basic deployment
cd src
DASHSCOPE_API_KEY=sk-xxxxxxxxxxxxxxxxx python examples/demo.py

# Custom configuration
export NUM_GPUS_TO_USE=4
export TASK_QUEUE_SIZE=100  
export TASK_TIMEOUT=300
cd src
DASHSCOPE_API_KEY=sk-xxxxxxxxxxxxxxxxx python examples/demo.py
```

The interface launches on all network interfaces (`0.0.0.0`) to support remote access and supports graceful shutdown with proper resource cleanup.

Sources: [src/examples/demo.py:25-29](), [src/examples/demo.py:531](), [README.md:147-158]()

## Progress Tracking and Status Monitoring

The interface provides real-time progress updates and system status monitoring for enhanced user experience.

### Progress Tracking Pipeline

```mermaid
graph TD
    UserSubmit["User Submits Request"]
    ProgressInit["progress(0.1, 'Initializing...')"]
    PromptEnhance["progress(0.1, 'Optimizing prompt...')"]
    TaskSubmit["progress(0.3, 'Submitting task...')"]
    GPUProcessing["Dynamic GPU Progress Updates"]
    TaskComplete["progress(0.9, 'Saving result...')"]
    Done["progress(1.0, 'Done!')"]
    
    UserSubmit --> ProgressInit
    ProgressInit --> PromptEnhance
    PromptEnhance --> TaskSubmit
    TaskSubmit --> GPUProcessing
    GPUProcessing --> TaskComplete
    TaskComplete --> Done
```

### System Status Interface

The `get_system_status()` function provides real-time monitoring:

```python
def get_system_status():
    if gpu_manager:
        status = gpu_manager.get_queue_status()
        return f"""
        ## System Status
        - Active Workers: {status['active_workers']}
        - Task Queue Size: {status['task_queue_size']}
        - Result Queue Size: {status['result_queue_size']}
        - Pending Tasks: {status['pending_tasks']}
        - Total GPUs: {gpu_manager.num_gpus}
        """
```

### Progress Callback Integration

The interface integrates progress callbacks throughout the processing pipeline:

1. **Initialization Phase**: GPU manager setup and model loading
2. **Prompt Enhancement**: Qwen-Plus API processing  
3. **Queue Submission**: Task placement in processing queue
4. **GPU Processing**: Real-time inference progress from workers
5. **Result Processing**: Image generation completion

Sources: [src/examples/demo.py:339-396](), [src/examples/demo.py:399-412](), [src/examples/demo.py:194-249]()

---

# Page: Single-GPU Demo

# Single-GPU Demo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/examples/edit_demo.py](src/examples/edit_demo.py)

</details>



This document covers the single-GPU Gradio demo for image editing (`edit_demo.py`), which provides a lightweight web interface for the Qwen-Image-Edit model. This demo is designed for deployment on platforms with limited GPU resources, such as HuggingFace Spaces. For multi-GPU production deployment with queue management, see [Server Architecture](#4.1). For basic text-to-image generation scripts, see [Basic Image Generation](#7.1).

---

## Overview

The single-GPU demo implements a Gradio-based web interface for the `QwenImageEditPipeline`, enabling users to perform image editing tasks through a browser. The demo uses the `@spaces.GPU` decorator for HuggingFace Spaces deployment and includes optional prompt enhancement via the DashScope API.

```mermaid
graph LR
    USER["User"] --> UI["Gradio Interface"]
    UI --> INFER["infer()<br/>@spaces.GPU(duration=300)"]
    INFER --> POLISH{"rewrite_prompt<br/>checkbox?"}
    POLISH -->|True| ENHANCE["polish_edit_prompt()"]
    POLISH -->|False| PIPE["QwenImageEditPipeline"]
    ENHANCE --> PIPE
    PIPE --> RESULT["Generated Images"]
    RESULT --> UI
    
    subgraph "edit_demo.py"
        INFER
        POLISH
        ENHANCE
    end
    
    subgraph "Model Layer"
        PIPE
    end
```

**Sources:** [src/examples/edit_demo.py:1-155]()

---

## Pipeline Initialization

The demo initializes the `QwenImageEditPipeline` at module load time with specific configurations for memory efficiency and compute precision.

### Model Loading Configuration

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `model_id` | `"Qwen/Qwen-Image-Edit"` | HuggingFace model identifier |
| `torch_dtype` | `torch.bfloat16` | 16-bit brain floating point for memory efficiency |
| `device` | `"cuda"` or `"cpu"` | Automatic device detection |

The initialization occurs at [src/examples/edit_demo.py:11-15]():

```python
dtype = torch.bfloat16
device = "cuda" if torch.cuda.is_available() else "cpu"
pipe = QwenImageEditPipeline.from_pretrained("Qwen/Qwen-Image-Edit", torch_dtype=dtype).to(device)
```

This loads the model once at startup, keeping it resident in GPU memory for the duration of the session. The `from_pretrained` method downloads model weights from HuggingFace Hub if not already cached.

**Sources:** [src/examples/edit_demo.py:11-15]()

---

## HuggingFace Spaces Integration

The demo uses the `@spaces.GPU` decorator to request GPU allocation on HuggingFace Spaces infrastructure.

### GPU Allocation Decorator

The `@spaces.GPU` decorator at [src/examples/edit_demo.py:21]() configures GPU time allocation:

```mermaid
graph TD
    TRIGGER["User clicks 'Edit!' button"]
    DECORATOR["@spaces.GPU(duration=300)"]
    ALLOCATE["HF Spaces allocates GPU"]
    EXECUTE["infer() executes"]
    RELEASE["GPU released after completion"]
    
    TRIGGER --> DECORATOR
    DECORATOR --> ALLOCATE
    ALLOCATE --> EXECUTE
    EXECUTE --> RELEASE
    
    TIMEOUT["300 second timeout"]
    EXECUTE -.maximum duration.-> TIMEOUT
```

**Decorator Parameters:**
- `duration=300`: Maximum GPU allocation time in seconds (5 minutes)
- Triggers GPU allocation only when the decorated function is called
- Automatically releases GPU after completion or timeout

This allocation strategy differs from the always-on GPU usage in multi-GPU deployments (see [Server Architecture](#4.1)), providing cost-effective resource utilization for platforms where GPU time is metered.

**Sources:** [src/examples/edit_demo.py:21]()

---

## Inference Function

The `infer()` function orchestrates the complete image editing pipeline, from parameter processing to image generation.

### Function Signature and Parameters

```mermaid
graph TB
    INFER["infer()"]
    
    subgraph "Required Inputs"
        IMG["image: PIL.Image"]
        PROMPT["prompt: str"]
    end
    
    subgraph "Optional Parameters"
        SEED["seed: int = 42"]
        RAND["randomize_seed: bool = False"]
        GUIDANCE["true_guidance_scale: float = 1.0"]
        STEPS["num_inference_steps: int = 50"]
        REWRITE["rewrite_prompt: bool = True"]
        NUM_IMG["num_images_per_prompt: int = 1"]
    end
    
    subgraph "Outputs"
        IMAGES["images: List[PIL.Image]"]
        SEED_OUT["seed: int"]
    end
    
    IMG --> INFER
    PROMPT --> INFER
    SEED --> INFER
    RAND --> INFER
    GUIDANCE --> INFER
    STEPS --> INFER
    REWRITE --> INFER
    NUM_IMG --> INFER
    
    INFER --> IMAGES
    INFER --> SEED_OUT
```

**Sources:** [src/examples/edit_demo.py:22-63]()

### Parameter Details

| Parameter | Type | Default | Range | Description |
|-----------|------|---------|-------|-------------|
| `image` | `PIL.Image` | Required | N/A | Input image to edit |
| `prompt` | `str` | Required | N/A | Editing instruction |
| `seed` | `int` | `42` | `0` to `2147483647` | Random seed for reproducibility |
| `randomize_seed` | `bool` | `False` | N/A | Generate random seed if `True` |
| `true_guidance_scale` | `float` | `1.0` | `1.0` to `10.0` | CFG scale parameter (see [Configuration and Parameters](#2.3)) |
| `num_inference_steps` | `int` | `50` | `1` to `50` | Number of diffusion steps |
| `rewrite_prompt` | `bool` | `True` | N/A | Enable prompt enhancement |
| `num_images_per_prompt` | `int` | `1` | `1` to `4` | Number of outputs to generate |

**Sources:** [src/examples/edit_demo.py:22-32]()

---

## Prompt Enhancement Integration

The demo integrates the `polish_edit_prompt()` function from the prompt enhancement system (see [Prompt Enhancement](#3)) when the `rewrite_prompt` parameter is enabled.

### Enhancement Flow

```mermaid
sequenceDiagram
    participant User
    participant infer as infer()
    participant polish as polish_edit_prompt()
    participant api as DashScope API
    participant pipe as QwenImageEditPipeline
    
    User->>infer: image, prompt, rewrite_prompt=True
    infer->>infer: Check rewrite_prompt flag
    
    alt rewrite_prompt == True
        infer->>polish: polish_edit_prompt(prompt, image)
        polish->>api: Call Qwen-VL-Max
        api-->>polish: Enhanced prompt
        polish-->>infer: Enhanced prompt
        infer->>infer: Log rewritten prompt
    else rewrite_prompt == False
        infer->>infer: Use original prompt
    end
    
    infer->>pipe: Generate with final prompt
    pipe-->>infer: Generated images
    infer-->>User: Return images
```

The enhancement occurs at [src/examples/edit_demo.py:48-50]():

```python
if rewrite_prompt:
    prompt = polish_edit_prompt(prompt, image)
    print(f"Rewritten Prompt: {prompt}")
```

The `polish_edit_prompt()` function uses the Qwen-VL-Max multimodal model to analyze both the input image and user prompt, generating an enhanced editing instruction that typically produces better results. This requires the `DASHSCOPE_API_KEY` environment variable to be set (see [API Integration](#3.2)).

**Sources:** [src/examples/edit_demo.py:48-50](), [src/examples/edit_demo.py:8]()

---

## Gradio User Interface

The demo implements a comprehensive Gradio interface with input controls, result display, and advanced settings.

### UI Component Structure

```mermaid
graph TB
    BLOCKS["gr.Blocks()"]
    
    subgraph "Main Layout"
        LOGO["Logo Image"]
        INFO["Learn More Links"]
        
        subgraph "Input/Output Row"
            INPUT["gr.Image<br/>Input Image"]
            GALLERY["gr.Gallery<br/>Result Gallery"]
        end
        
        subgraph "Prompt Row"
            PROMPT["gr.Text<br/>Editing Instruction"]
            BUTTON["gr.Button<br/>'Edit!'"]
        end
        
        subgraph "Advanced Settings (Accordion)"
            SEED_SLIDER["gr.Slider<br/>Seed"]
            RAND_CHECK["gr.Checkbox<br/>Randomize Seed"]
            GUIDANCE_SLIDER["gr.Slider<br/>True Guidance Scale"]
            STEPS_SLIDER["gr.Slider<br/>Inference Steps"]
            NUM_IMAGES["gr.Slider<br/>Images per Prompt"]
            REWRITE_CHECK["gr.Checkbox<br/>Rewrite Prompt"]
        end
    end
    
    BLOCKS --> LOGO
    BLOCKS --> INFO
    BLOCKS --> INPUT
    BLOCKS --> GALLERY
    BLOCKS --> PROMPT
    BLOCKS --> BUTTON
    BLOCKS --> SEED_SLIDER
    BLOCKS --> RAND_CHECK
    BLOCKS --> GUIDANCE_SLIDER
    BLOCKS --> STEPS_SLIDER
    BLOCKS --> NUM_IMAGES
    BLOCKS --> REWRITE_CHECK
```

**Sources:** [src/examples/edit_demo.py:76-152]()

### UI Components Reference

#### Primary Controls

| Component | Type | Location | Configuration |
|-----------|------|----------|---------------|
| Input Image | `gr.Image` | [src/examples/edit_demo.py:82]() | `type="pil"`, no label |
| Result Gallery | `gr.Gallery` | [src/examples/edit_demo.py:85]() | `type="pil"`, no label |
| Prompt | `gr.Text` | [src/examples/edit_demo.py:87-92]() | Placeholder: "describe the edit instruction" |
| Edit Button | `gr.Button` | [src/examples/edit_demo.py:93]() | `variant="primary"` |

#### Advanced Settings (Accordion)

Located within `gr.Accordion("Advanced Settings", open=False)` at [src/examples/edit_demo.py:95-135]():

| Setting | Type | Default | Range | Purpose |
|---------|------|---------|-------|---------|
| Seed | `gr.Slider` | `0` | `0` to `MAX_SEED` | Manual seed control |
| Randomize seed | `gr.Checkbox` | `True` | N/A | Auto-generate seed |
| True guidance scale | `gr.Slider` | `4.0` | `1.0` to `10.0` | CFG strength |
| Inference steps | `gr.Slider` | `50` | `1` to `50` | Quality vs speed tradeoff |
| Images per prompt | `gr.Slider` | `1` | `1` to `4` | Batch generation |
| Rewrite prompt | `gr.Checkbox` | `True` | N/A | Enable enhancement |

The `MAX_SEED` constant is defined as `np.iinfo(np.int32).max` (2,147,483,647) at [src/examples/edit_demo.py:18]().

**Sources:** [src/examples/edit_demo.py:98-134]()

---

## Event Handling

The demo uses Gradio's `gr.on()` function to bind user interactions to the inference pipeline.

### Event Trigger Configuration

```mermaid
graph LR
    CLICK["run_button.click"]
    SUBMIT["prompt.submit"]
    GRON["gr.on()"]
    INFER["infer()"]
    RESULT["Update result gallery"]
    SEED_OUT["Update seed display"]
    
    CLICK --> GRON
    SUBMIT --> GRON
    GRON --> INFER
    INFER --> RESULT
    INFER --> SEED_OUT
```

The event binding at [src/examples/edit_demo.py:138-152]() connects two triggers:
- **Click trigger**: User clicks the "Edit!" button
- **Submit trigger**: User presses Enter in the prompt text box

Both triggers invoke the same `infer()` function with identical input parameters:

```python
gr.on(
    triggers=[run_button.click, prompt.submit],
    fn=infer,
    inputs=[
        input_image, prompt, seed, randomize_seed,
        true_guidance_scale, num_inference_steps,
        rewrite_prompt, num_images_per_prompt
    ],
    outputs=[result, seed]
)
```

The `progress=gr.Progress(track_tqdm=True)` parameter in the `infer()` signature at [src/examples/edit_demo.py:31]() enables automatic progress bar tracking for the diffusion pipeline's tqdm progress indicators.

**Sources:** [src/examples/edit_demo.py:138-152](), [src/examples/edit_demo.py:31]()

---

## Pipeline Execution Flow

The complete execution flow from user input to generated image follows this sequence:

```mermaid
graph TD
    START["User Input"]
    CHECK_SEED{"randomize_seed?"}
    GEN_SEED["Generate random seed"]
    USE_SEED["Use provided seed"]
    CREATE_GEN["Create torch.Generator"]
    CHECK_REWRITE{"rewrite_prompt?"}
    POLISH["polish_edit_prompt()"]
    PIPE_CALL["pipe()<br/>QwenImageEditPipeline"]
    RETURN["Return images, seed"]
    
    START --> CHECK_SEED
    CHECK_SEED -->|True| GEN_SEED
    CHECK_SEED -->|False| USE_SEED
    GEN_SEED --> CREATE_GEN
    USE_SEED --> CREATE_GEN
    CREATE_GEN --> CHECK_REWRITE
    CHECK_REWRITE -->|True| POLISH
    CHECK_REWRITE -->|False| PIPE_CALL
    POLISH --> PIPE_CALL
    PIPE_CALL --> RETURN
    
    subgraph "Generator Setup"
        CHECK_SEED
        GEN_SEED
        USE_SEED
        CREATE_GEN
    end
    
    subgraph "Prompt Processing"
        CHECK_REWRITE
        POLISH
    end
    
    subgraph "Image Generation"
        PIPE_CALL
    end
```

**Sources:** [src/examples/edit_demo.py:39-63]()

### Generator and Seed Management

The random seed handling at [src/examples/edit_demo.py:39-43]():

```python
if randomize_seed:
    seed = random.randint(0, MAX_SEED)
generator = torch.Generator(device=device).manual_seed(seed)
```

The `torch.Generator` object ensures reproducible results when the same seed is used, and the seed value is returned to the user so they can reproduce specific outputs.

### Pipeline Call Parameters

The pipeline invocation at [src/examples/edit_demo.py:53-61]() passes all parameters to the `QwenImageEditPipeline`:

| Parameter | Source | Description |
|-----------|--------|-------------|
| `image` | Direct input | Input PIL image |
| `prompt` | Possibly enhanced | Editing instruction (enhanced if `rewrite_prompt=True`) |
| `negative_prompt` | Hardcoded `" "` | Single space (standard for this model) |
| `num_inference_steps` | UI slider | Diffusion steps |
| `generator` | Created from seed | Reproducibility control |
| `true_cfg_scale` | UI slider | Classifier-free guidance scale |
| `num_images_per_prompt` | UI slider | Batch size |

The `negative_prompt` is hardcoded to a single space at [src/examples/edit_demo.py:37](), which is the recommended default for the Qwen-Image-Edit model.

**Sources:** [src/examples/edit_demo.py:37](), [src/examples/edit_demo.py:53-61]()

---

## Deployment

The demo can be deployed locally or on HuggingFace Spaces with minimal configuration.

### Local Deployment

To run the demo locally:

```bash
cd src/examples
python edit_demo.py
```

The Gradio interface launches at [src/examples/edit_demo.py:155]() with default settings:
- Automatically opens in default browser
- Accessible at `http://localhost:7860` by default
- Supports custom port via Gradio launch options

### HuggingFace Spaces Deployment

The demo is optimized for HuggingFace Spaces with the following considerations:

1. **GPU Allocation**: The `@spaces.GPU(duration=300)` decorator handles automatic GPU provisioning
2. **Model Caching**: Model weights are cached in the Spaces persistent storage after first download
3. **API Keys**: Set the `DASHSCOPE_API_KEY` environment variable in Spaces secrets to enable prompt enhancement
4. **Memory Requirements**: The model requires approximately 10GB of GPU memory when loaded with `bfloat16` precision

### Environment Variables

| Variable | Required | Purpose |
|----------|----------|---------|
| `DASHSCOPE_API_KEY` | Optional | Enables prompt enhancement via `polish_edit_prompt()` |

If `DASHSCOPE_API_KEY` is not set and `rewrite_prompt=True`, the prompt enhancement will fail, and the original prompt will be used instead.

**Sources:** [src/examples/edit_demo.py:21](), [src/examples/edit_demo.py:154-155]()

---

## Styling and Customization

The demo includes custom CSS styling for layout optimization.

### CSS Configuration

The CSS rules at [src/examples/edit_demo.py:68-74]():

```css
#col-container {
    margin: 0 auto;
    max-width: 1024px;
}
#edit_text{margin-top: -62px !important}
```

- **Container width**: Limits maximum width to 1024px for readability
- **Text positioning**: Adjusts margin for the text input element

### Visual Elements

The demo header at [src/examples/edit_demo.py:78-79]() includes:
- Qwen-Image-Edit logo image (400px width, centered)
- Links to GitHub repository, Qwen Chat platform, and HuggingFace model page

These provide users with quick access to additional resources and model information.

**Sources:** [src/examples/edit_demo.py:68-79]()

---

## Comparison with Multi-GPU Demo

The single-GPU demo differs from the multi-GPU server (see [Server Architecture](#4.1)) in several key aspects:

| Aspect | Single-GPU Demo | Multi-GPU Server |
|--------|----------------|------------------|
| **File** | `edit_demo.py` | `demo.py` |
| **GPU Management** | `@spaces.GPU` decorator | `MultiGPUManager` class |
| **Concurrency** | Sequential (one request at a time) | Parallel (queue-based) |
| **Queue** | No explicit queue | `TASK_QUEUE_SIZE=100` |
| **Timeout** | 300s (decorator parameter) | `TASK_TIMEOUT=300s` (configurable) |
| **Pipeline** | Single `QwenImageEditPipeline` | Multiple workers with load balancing |
| **Use Case** | HuggingFace Spaces, demos | Production deployments |
| **Resource Efficiency** | GPU allocated on-demand | GPUs always allocated |

The single-GPU demo is ideal for development, testing, and low-traffic deployments, while the multi-GPU server is designed for production environments with high request volumes.

**Sources:** [src/examples/edit_demo.py:1-155]()

---

# Page: Platform Integration

# Platform Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides an overview of how Qwen-Image integrates with external platforms and services. The integration strategy operates across three primary dimensions:

1. **Model Distribution Platforms** (Section 5.1): HuggingFace Hub and ModelScope for weight storage and pipeline loading
2. **Community Deployment Platforms** (Section 5.2): Production services (WaveSpeedAI, LiblibAI), development tools (DiffSynth-Studio, ComfyUI), and evaluation platforms (AI Arena)
3. **Acceleration Frameworks** (Section 5.3): Third-party optimization libraries (SGLang-Diffusion, vLLM-Omni, cache-dit, LeMiCa, LightX2V)

All integrations maintain compatibility through the `diffusers.DiffusionPipeline` interface, enabling consistent model loading and inference patterns across platforms.

## Integration Architecture Overview

The integration architecture consists of three layers: the core pipeline interface, platform-specific distribution mechanisms, and external service integrations.

### Three-Layer Integration Architecture

```mermaid
graph TB
    subgraph "Layer 1: Core Pipeline Interface"
        PIPE["DiffusionPipeline.from_pretrained()"]
        QI_PIPE["QwenImagePipeline"]
        QIE_PIPE["QwenImageEditPlusPipeline"]
        DTYPE["torch_dtype=torch.bfloat16"]
    end
    
    subgraph "Layer 2: Distribution Platforms"
        HF["HuggingFace Hub<br/>Qwen/Qwen-Image-2512<br/>Qwen/Qwen-Image-Edit-2511"]
        MS["ModelScope<br/>Qwen/Qwen-Image-2512<br/>Qwen/Qwen-Image-Edit-2511"]
    end
    
    subgraph "Layer 3A: Community Platforms"
        WAVE["WaveSpeedAI API"]
        LIBLIB["LiblibAI Community"]
        ARENA["AI Arena Benchmarking"]
        QWEN_CHAT["Qwen Chat Integration"]
    end
    
    subgraph "Layer 3B: Development Tools"
        DIFFSYNC_S["DiffSynth-Studio<br/>4GB VRAM, FP8, LoRA"]
        DIFFSYNC_E["DiffSynth-Engine<br/>FBCache, CFG parallel"]
        COMFY["ComfyUI Native Support"]
        AIGC["ModelScope AIGC Central"]
    end
    
    subgraph "Layer 3C: Acceleration Frameworks"
        SGLANG["SGLang-Diffusion"]
        VLLM["vLLM-Omni"]
        CACHE["cache-dit<br/>DBCache, TaylorSeer"]
        LEMICA["LeMiCa<br/>3x speedup"]
        LIGHTX2V["LightX2V<br/>42.55x speedup"]
    end
    
    PIPE --> QI_PIPE
    PIPE --> QIE_PIPE
    
    QI_PIPE --> HF
    QIE_PIPE --> HF
    QI_PIPE --> MS
    QIE_PIPE --> MS
    
    HF --> WAVE
    HF --> LIBLIB
    HF --> ARENA
    HF --> QWEN_CHAT
    
    MS --> DIFFSYNC_S
    MS --> DIFFSYNC_E
    HF --> COMFY
    MS --> AIGC
    
    HF --> SGLANG
    HF --> VLLM
    HF --> CACHE
    HF --> LEMICA
    HF --> LIGHTX2V
```

Sources: [README.md:5-8](), [README.md:22-38](), [README.md:40-43](), [README.md:46](), [README.md:52-56](), [README.md:539-574]()

## Pipeline Loading Patterns

All platform integrations use the standard `diffusers` pipeline loading pattern with platform-specific model identifiers.

### Standard Loading Pattern with Platform-Specific Identifiers

```mermaid
graph TD
    subgraph "Code Pattern"
        IMPORT["from diffusers import QwenImagePipeline<br/>from diffusers import QwenImageEditPlusPipeline"]
        DTYPE_CHECK["if torch.cuda.is_available():<br/>  torch_dtype = torch.bfloat16<br/>else:<br/>  torch_dtype = torch.float32"]
        LOAD["pipe = Pipeline.from_pretrained(model_id, torch_dtype=dtype)"]
        DEVICE["pipe.to(device)"]
    end
    
    subgraph "HuggingFace Model IDs"
        HF_T2I["Qwen/Qwen-Image-2512"]
        HF_EDIT["Qwen/Qwen-Image-Edit-2511"]
        HF_LAYERED["Qwen/Qwen-Image-Layered"]
    end
    
    subgraph "ModelScope Model IDs"
        MS_T2I["Qwen/Qwen-Image-2512"]
        MS_EDIT["Qwen/Qwen-Image-Edit-2511"]
        MS_LAYERED["Qwen/Qwen-Image-Layered"]
    end
    
    subgraph "Requirements"
        REQ1["transformers >= 4.51.3"]
        REQ2["pip install git+https://github.com/huggingface/diffusers"]
    end
    
    IMPORT --> DTYPE_CHECK
    DTYPE_CHECK --> LOAD
    LOAD --> DEVICE
    
    LOAD --> HF_T2I
    LOAD --> HF_EDIT
    LOAD --> HF_LAYERED
    LOAD --> MS_T2I
    LOAD --> MS_EDIT
    LOAD --> MS_LAYERED
    
    REQ1 --> IMPORT
    REQ2 --> IMPORT
```

Sources: [README.md:64-71](), [README.md:78-88](), [README.md:134-137]()

### Model Identifier Mapping

| Model Variant | HuggingFace ID | ModelScope ID | Release Date |
|---------------|----------------|---------------|--------------|
| Qwen-Image-2512 (T2I) | `Qwen/Qwen-Image-2512` | `Qwen/Qwen-Image-2512` | Dec 31, 2024 |
| Qwen-Image-Edit-2511 | `Qwen/Qwen-Image-Edit-2511` | `Qwen/Qwen-Image-Edit-2511` | Dec 23, 2024 |
| Qwen-Image-Layered | `Qwen/Qwen-Image-Layered` | `Qwen/Qwen-Image-Layered` | Dec 19, 2024 |
| Qwen-Image-Edit-2509 | `Qwen/Qwen-Image-Edit-2509` | `Qwen/Qwen-Image-Edit-2509` | Sep 22, 2024 |
| Qwen-Image (base T2I) | `Qwen/Qwen-Image` | `Qwen/Qwen-Image` | Aug 4, 2024 |
| Qwen-Image-Edit (base) | `Qwen/Qwen-Image-Edit` | `Qwen/Qwen-Image-Edit` | Aug 18, 2024 |

Sources: [README.md:22-23](), [README.md:35-36](), [README.md:42-43](), [README.md:48](), [README.md:58-59]()

## Platform Categories and Integration Points

The platform ecosystem is organized into three functional categories, each serving distinct use cases.

### Platform Category Breakdown

| Category | Platform | Integration Point | Primary Use Case | Key Features |
|----------|----------|-------------------|------------------|--------------|
| **Distribution** | HuggingFace | `from_pretrained("Qwen/...")` | Research, development | `diffusers` library, LoRA support |
| **Distribution** | ModelScope | `from_pretrained("Qwen/...")` | China region, production | DiffSynth tools, AIGC Central |
| **Community** | WaveSpeedAI | REST API endpoint | Production API deployment | Day-0 deployment, scalable inference |
| **Community** | LiblibAI | Web platform | Community sharing | Native model support, discussions |
| **Community** | Qwen Chat | Web interface | End-user experience | Image generation + editing features |
| **Community** | AI Arena | Evaluation platform | Model benchmarking | Elo rating system, blind evaluation |
| **Tools** | DiffSynth-Studio | Python library | Low-memory training | 4GB VRAM, FP8, LoRA/full training |
| **Tools** | DiffSynth-Engine | Python library | Inference optimization | FBCache, CFG parallel |
| **Tools** | ComfyUI | Node-based UI | Workflow composition | Native node support |
| **Tools** | AIGC Central | Web platform | Training workflows | Image generation, LoRA training UI |
| **Acceleration** | SGLang-Diffusion | `sglang generate` CLI | Fast inference | Day-0 support, command-line interface |
| **Acceleration** | vLLM-Omni | Python API | High-performance inference | Long sequence parallelism, cache acceleration |
| **Acceleration** | cache-dit | Python library | Cache-based acceleration | DBCache, TaylorSeer, Cache CFG |
| **Acceleration** | LeMiCa | Python library | Lossless acceleration | 3x speedup, global denoising optimization |
| **Acceleration** | LightX2V | Python library | Extreme acceleration | 42.55x speedup, diffusion distillation |

Sources: [README.md:5-8](), [README.md:33-38](), [README.md:40](), [README.md:46](), [README.md:52-56](), [README.md:539-574]()

## Acceleration Framework Integration

Third-party acceleration frameworks provide significant performance improvements through various optimization techniques.

### Acceleration Techniques and Performance Gains

```mermaid
graph TB
    subgraph "Model Loading"
        LOAD["pipe = Pipeline.from_pretrained('Qwen/Qwen-Image-...')"]
    end
    
    subgraph "SGLang-Diffusion"
        SG_CLI["sglang generate<br/>--model-path Qwen/Qwen-Image-Edit-2511<br/>--prompt '...'<br/>--image-path '...'"]
        SG_FEAT["Day-0 support"]
    end
    
    subgraph "vLLM-Omni"
        VL_FEAT["Long sequence parallelism<br/>Cache acceleration<br/>Fast kernels"]
        VL_SUPPORT["Qwen-Image-2512<br/>Qwen-Image-Edit-2511<br/>Qwen-Image-Layered"]
    end
    
    subgraph "cache-dit"
        CD_FEAT["DBCache<br/>TaylorSeer<br/>Cache CFG"]
        CD_EXAMPLE["examples/pipeline/run_qwen_image.py"]
    end
    
    subgraph "LeMiCa"
        LM_FEAT["Cache-based techniques<br/>Global denoising path optimization"]
        LM_PERF["~3x lossless acceleration"]
    end
    
    subgraph "LightX2V"
        LX_FEAT["Diffusion distillation<br/>Inference optimizations<br/>Multi-hardware support"]
        LX_PERF["25x DiT NFE reduction<br/>42.55x overall speedup"]
        LX_HW["NVIDIA, Hygon, Metax<br/>Ascend, Cambricon"]
    end
    
    LOAD --> SG_CLI
    LOAD --> VL_FEAT
    LOAD --> CD_FEAT
    LOAD --> LM_FEAT
    LOAD --> LX_FEAT
    
    SG_CLI --> SG_FEAT
    VL_FEAT --> VL_SUPPORT
    CD_FEAT --> CD_EXAMPLE
    LM_FEAT --> LM_PERF
    LX_FEAT --> LX_PERF
    LX_FEAT --> LX_HW
```

Sources: [README.md:33-38](), [README.md:40](), [README.md:46](), [README.md:553-562](), [README.md:571-573]()

### Performance Comparison

| Framework | Optimization Technique | Performance Gain | Hardware Support | Day-0 Support |
|-----------|------------------------|------------------|------------------|---------------|
| LightX2V | Diffusion distillation + inference optimization | 42.55x overall speedup | NVIDIA, Hygon, Metax, Ascend, Cambricon | Yes (2512, Edit-2511) |
| LeMiCa | Cache-based + global denoising path | ~3x lossless acceleration | General CUDA | Yes |
| vLLM-Omni | Long sequence parallelism + cache | Fast kernel speedup | NVIDIA CUDA | Yes (2512, Edit-2511, Layered) |
| SGLang-Diffusion | Command-line inference | Fast inference | General CUDA | Yes (Edit-2511) |
| cache-dit | DBCache, TaylorSeer, Cache CFG | Cache acceleration | General CUDA | Yes |

Sources: [README.md:33-38](), [README.md:46](), [README.md:553-558](), [README.md:571-573]()

## Community and Production Deployment Patterns

### Deployment Architecture Overview

```mermaid
graph TB
    subgraph "Research & Development"
        A["Hugging Face Hub"]
        B["Model experimentation"]
        C["LoRA development"]
    end
    
    subgraph "Production Optimization"
        D["ModelScope AIGC Central"]
        E["DiffSynth optimizations"]
        F["Enterprise workflows"]
    end
    
    subgraph "Community Platforms"
        G["WaveSpeedAI"]
        H["LiblibAI"]
        I["User-facing services"]
    end
    
    subgraph "Evaluation & Benchmarking"
        J["AI Arena platform"]
        K["Elo rating system"]
        L["aiarena.alibaba-inc.com"]
    end
    
    A --> D
    B --> E
    C --> F
    
    D --> G
    E --> H
    F --> I
    
    G --> J
    H --> K
    I --> L
```

Sources: [README.md:163-171](), [README.md:186-192]()

## Platform Access Patterns

Each platform provides different access methods and capabilities:

### API Access Matrix

| Platform | Access Method | Primary Use Case | Technical Features |
|----------|---------------|------------------|-------------------|
| Hugging Face | `DiffusionPipeline.from_pretrained()` | Research, development | Diffusers integration, LoRA support |
| ModelScope AIGC | Web interface + API | Production workflows | Image Generation, LoRA Training |
| WaveSpeedAI | REST API endpoint | Scalable deployment | `wavespeed.ai/models/wavespeed-ai/qwen-image` |
| LiblibAI | Community platform | User sharing, discussions | Native model support, community features |
| AI Arena | Evaluation interface | Model benchmarking | Elo rating, pairwise comparison |

Sources: [README.md:182-184](), [README.md:188](), [README.md:192](), [README.md:169]()

The platform integration architecture ensures that Qwen-Image maintains consistent functionality across diverse deployment environments while leveraging platform-specific optimizations and features. The `DiffusionPipeline` interface serves as the common abstraction layer that enables seamless model operation regardless of the underlying platform infrastructure.

---

# Page: Hugging Face and ModelScope

# Hugging Face and ModelScope

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document covers the integration of Qwen-Image with major AI platforms, specifically Hugging Face and ModelScope. It details model hosting, the `DiffusionPipeline` interface, optimization features, and platform-specific tooling for fine-tuning and deployment.

For information about community platforms like WaveSpeedAI and LiblibAI, see [Community Platforms](#5.2). For general usage patterns without platform-specific features, see [DiffusionPipeline Interface](#2.1).

## Hugging Face Integration

Qwen-Image is hosted on Hugging Face Hub as `Qwen/Qwen-Image` and integrates with the Diffusers library through the `DiffusionPipeline` interface. The integration provides standardized model loading, inference, and upcoming LoRA support.

### Model Loading and Dependencies

The Hugging Face integration requires specific dependency versions and follows the standard Diffusers pattern:

```python
from diffusers import DiffusionPipeline
import torch

model_name = "Qwen/Qwen-Image"
pipe = DiffusionPipeline.from_pretrained(model_name, torch_dtype=torch_dtype)
```

| Component | Requirement | Purpose |
|-----------|-------------|---------|
| `transformers` | >=4.51.3 | Qwen2.5-VL support |
| `diffusers` | Latest git version | Qwen-Image pipeline support |
| `torch` | CUDA-compatible | GPU acceleration |

### LoRA and Fine-tuning Workflows

Hugging Face integration includes upcoming support for Low-Rank Adaptation (LoRA) and fine-tuning workflows, currently in development within the Diffusers ecosystem.

**Hugging Face Platform Integration Architecture**

```mermaid
graph TB
    subgraph "Hugging Face Hub"
        A["Qwen/Qwen-Image"] 
        B["Model Repository"]
        C["Model Card & Documentation"]
    end
    
    subgraph "Diffusers Library"
        D["DiffusionPipeline.from_pretrained()"]
        E["Pipeline Loading"]
        F["LoRA Integration (Development)"]
        G["Fine-tuning Workflows (Development)"]
    end
    
    subgraph "Local Environment"
        H["User Code"]
        I["torch.bfloat16/float32"]
        J["CUDA Device Management"]
    end
    
    A --> D
    B --> E
    C --> H
    D --> E
    E --> F
    E --> G
    E --> I
    I --> J
    
    H --> D
```

Sources: [README.md:175-177]()

## ModelScope Integration

ModelScope provides comprehensive support through multiple specialized tools and platforms, offering advanced optimization features and deployment capabilities beyond the standard pipeline interface.

### DiffSynth-Studio Integration

`DiffSynth-Studio` provides enhanced memory management and training capabilities:

| Feature | Implementation | Benefit |
|---------|----------------|---------|
| Layer-by-layer offload | Low-GPU memory inference | 4GB VRAM compatibility |
| FP8 quantization | Reduced precision inference | Memory and speed optimization |
| LoRA training | Adapter-based fine-tuning | Efficient customization |
| Full training | Complete model fine-tuning | Maximum customization |

### DiffSynth-Engine Optimizations

`DiffSynth-Engine` delivers production-grade inference optimizations:

- **FBCache acceleration**: Cached computation optimization
- **CFG parallel**: Classifier-free guidance parallelization
- **Advanced deployment features**: Production-ready inference pipeline

### ModelScope AIGC Central Platform

The AIGC Central platform provides web-based interfaces for:

1. **Image Generation**: Direct model inference through web UI
2. **LoRA Training**: Guided fine-tuning workflow for concept personalization

**ModelScope Platform Architecture**

```mermaid
graph TB
    subgraph "ModelScope Platform"
        A["modelscope.cn/models/Qwen/Qwen-Image"]
        B["Model Hosting"]
        C["AIGC Central Interface"]
    end
    
    subgraph "DiffSynth-Studio"
        D["Low-GPU Memory Offload"]
        E["FP8Quantization"]
        F["LoRATraining"]
        G["FullTraining"]
    end
    
    subgraph "DiffSynth-Engine"
        H["FBCacheAcceleration"]
        I["CFGParallel"]
        J["DeploymentOptimizations"]
    end
    
    subgraph "AIGC Central Features"
        K["ImageGeneration"]
        L["LoRATraining"]
        M["WebInterface"]
    end
    
    A --> B
    B --> D
    B --> H
    C --> K
    C --> L
    
    D --> E
    E --> F
    F --> G
    
    H --> I
    I --> J
    
    K --> M
    L --> M
```

Sources: [README.md:179-184]()

## Platform-Specific Model Access Patterns

Both platforms provide access to the same underlying Qwen-Image model but through different interfaces and optimization stacks.

### Hugging Face Access Pattern

```python
# Standard Diffusers integration
pipe = DiffusionPipeline.from_pretrained("Qwen/Qwen-Image", torch_dtype=torch.bfloat16)
pipe = pipe.to("cuda")

# Direct inference with standard parameters
image = pipe(
    prompt=prompt,
    width=1664, 
    height=928,
    num_inference_steps=50,
    true_cfg_scale=4.0
).images[0]
```

### ModelScope Access Pattern

ModelScope integration occurs through specialized toolkits rather than direct pipeline loading, focusing on optimization and deployment features.

**Platform Access and Optimization Flow**

```mermaid
graph LR
    subgraph "Input"
        A["User Request"]
        B["Model Selection"]
    end
    
    subgraph "Hugging Face Path"
        C["DiffusionPipeline.from_pretrained()"]
        D["Standard Inference"]
        E["LoRA Integration (Future)"]
    end
    
    subgraph "ModelScope Path"
        F["DiffSynth-Studio"]
        G["Memory Optimization"]
        H["FP8 Quantization"]
        I["DiffSynth-Engine"]
        J["FBCache + CFG Parallel"]
    end
    
    subgraph "Output"
        K["Generated Images"]
        L["Optimized Performance"]
    end
    
    A --> B
    B --> C
    B --> F
    
    C --> D
    D --> E
    E --> K
    
    F --> G
    G --> H
    H --> I
    I --> J
    J --> L
    L --> K
```

Sources: [README.md:42-94](), [README.md:179-184]()

## Integration Comparison

| Aspect | Hugging Face | ModelScope |
|--------|--------------|------------|
| **Primary Focus** | Standard ML workflow integration | Optimization and deployment |
| **Model Loading** | `DiffusionPipeline.from_pretrained()` | Platform-specific toolkits |
| **Memory Requirements** | Standard GPU memory | 4GB VRAM support |
| **Quantization** | Standard precision | FP8 quantization available |
| **Training Support** | LoRA (in development) | LoRA + full training |
| **Inference Optimization** | Standard diffusers | FBCache, CFG parallel |
| **Target Users** | Researchers, standard ML practitioners | Production deployment, resource-constrained environments |

Both platforms host the same `Qwen/Qwen-Image` model but serve different use cases within the broader AI development ecosystem. Hugging Face emphasizes standardization and research workflows, while ModelScope focuses on production optimization and deployment efficiency.

Sources: [README.md:175-192]()

---

# Page: Community Platforms

# Community Platforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document covers Qwen-Image's integration with community-driven platforms including WaveSpeedAI, LiblibAI, community chat platforms, and Qwen Chat. These platforms provide alternative deployment options and community engagement channels for users. For integration with major AI development platforms like Hugging Face and ModelScope, see [Hugging Face and ModelScope](#5.1). For the AI Arena benchmarking system, see [AI Arena Benchmarking](#6).

## Platform Overview

Community platforms provide user-friendly interfaces and deployment options that complement the core Qwen-Image system. These integrations enable broader accessibility and community engagement without requiring local setup or technical expertise.

### Qwen-Image Community Platform Integration Architecture

```mermaid
graph TB
    subgraph "Core Qwen-Image System"
        A[QwenImage20BMMDiT] --> B["DiffusionPipeline.from_pretrained()"]
        B --> C["pipe.to(device)"]
    end
    
    subgraph "Community Deployment Platforms"
        D["WaveSpeedAI Platform"]
        E["LiblibAI Community"]
        F["Qwen Chat Interface"]
    end
    
    subgraph "Community Chat Channels"
        G["Discord Server"]
        H["WeChat Groups"] 
        I["GitHub Issues/PRs"]
    end
    
    subgraph "Model Distribution"
        J["Qwen/Qwen-Image Model"]
        K["model_name = 'Qwen/Qwen-Image'"]
    end
    
    J --> D
    J --> E
    J --> F
    
    A --> J
    K --> B
    
    D --> L["Web Interface"]
    E --> M["Community Gallery"]
    F --> N["Chat Integration"]
    
    G --> O["Technical Support"]
    H --> P["Community Discussion"]
    I --> Q["Development Feedback"]
    
    style A fill:#f9f9f9
    style D fill:#f9f9f9
    style E fill:#f9f9f9
    style F fill:#f9f9f9
```

Sources: [README.md:186-192](), [README.md:4-7](), [README.md:21](), [README.md:219-221]()

## WaveSpeedAI Integration

WaveSpeedAI provides production-ready deployment of Qwen-Image through their cloud platform, offering immediate access without local setup requirements.

### WaveSpeedAI Deployment Architecture

```mermaid
graph LR
    subgraph "WaveSpeedAI Platform"
        A["wavespeed.ai/models"] --> B["wavespeed-ai/qwen-image"]
        B --> C["text-to-image endpoint"]
    end
    
    subgraph "Core Integration"
        D["Qwen/Qwen-Image model"] --> E["WaveSpeed Deployment"]
        E --> F["API Endpoints"]
        F --> G["Web Interface"]
    end
    
    subgraph "User Access Patterns"
        H["Direct Web Access"]
        I["API Integration"]
        J["Community Gallery"]
    end
    
    C --> H
    F --> I
    G --> J
    
    style B fill:#f9f9f9
    style E fill:#f9f9f9
```

The WaveSpeedAI platform deployment provides:
- **Day 0 Support**: Available from Qwen-Image launch
- **Production API**: RESTful endpoints for integration
- **Web Interface**: Browser-based image generation
- **Model Page**: Documentation and examples at their platform

Sources: [README.md:186-188]()

## LiblibAI Community Platform

LiblibAI offers a community-driven platform focused on model sharing, discussions, and collaborative development around Qwen-Image.

### LiblibAI Community Structure

```mermaid
graph TB
    subgraph "LiblibAI Platform Structure"
        A["liblib.art/modelinfo"] --> B["c62a103bd98a4246a2334e2d952f7b21"]
        B --> C["Version: 75e0be0c93b34dd8baeec9c968013e0c"]
    end
    
    subgraph "Community Features"
        D["Native Qwen-Image Support"]
        E["Community Discussions"]
        F["Model Sharing"]
        G["Version Management"]
    end
    
    subgraph "Access Methods"
        H["from=sd Parameter"]
        I["versionUuid Parameter"]
        J["Community Gallery"]
    end
    
    A --> D
    B --> E
    C --> F
    D --> G
    
    H --> A
    I --> C
    E --> J
    
    style A fill:#f9f9f9
    style D fill:#f9f9f9
```

Key LiblibAI features:
- **Native Support**: Built-in Qwen-Image integration from launch
- **Community Hub**: Discussions and model sharing
- **Version Control**: Specific model version tracking
- **Gallery System**: Community-generated content showcase

Sources: [README.md:190-192]()

## Community Chat Platforms

Community chat platforms provide real-time support and collaboration channels for Qwen-Image users and developers.

### Community Communication Architecture

```mermaid
graph LR
    subgraph "Real-time Communication"
        A["Discord Server"] --> B["z3GAxXZ9Ce invite"]
        C["WeChat Groups"] --> D["QR Code Access"]
    end
    
    subgraph "Development Communication"
        E["GitHub Issues"] --> F["Bug Reports"]
        F --> G["Feature Requests"]
        E --> H["Pull Requests"]
        H --> I["Code Contributions"]
    end
    
    subgraph "Support Channels"
        J["Technical Discussion"]
        K["Research Collaboration"]  
        L["Community Feedback"]
    end
    
    A --> J
    C --> K
    E --> L
    
    B --> M["Discord Community"]
    D --> N["WeChat Community"]
    G --> O["GitHub Development"]
    
    style A fill:#f9f9f9
    style C fill:#f9f9f9
    style E fill:#f9f9f9
```

Communication channels serve different purposes:

| Platform | Purpose | Access Method |
|----------|---------|---------------|
| Discord | Technical support and real-time discussion | Invite code: `z3GAxXZ9Ce` |
| WeChat | Community discussion and collaboration | QR code scanning |
| GitHub | Development feedback and contributions | Issues and pull requests |

Sources: [README.md:7](), [README.md:219-221]()

## Qwen Chat Integration

Qwen Chat provides an official web interface for Qwen-Image through the broader Qwen ecosystem.

### Qwen Chat Access Pattern

```mermaid
graph TB
    subgraph "Qwen Chat Platform"
        A["chat.qwen.ai"] --> B["Image Generation Mode"]
        B --> C["Qwen-Image Backend"]
    end
    
    subgraph "Integration Architecture"
        D["Official Qwen Ecosystem"] --> E["Qwen Chat Interface"]
        E --> F["Mode Selection"]
        F --> G["Qwen-Image Processing"]
    end
    
    subgraph "User Workflow"
        H["Visit chat.qwen.ai"] --> I["Choose Image Generation"]
        I --> J["Input Prompt"]
        J --> K["Generate Image"]
    end
    
    A --> D
    C --> G
    G --> K
    
    style A fill:#f9f9f9
    style C fill:#f9f9f9
```

The Qwen Chat integration provides:
- **Official Access**: Direct integration with Qwen ecosystem
- **Mode Selection**: Choose "Image Generation" from available options
- **Seamless Experience**: No setup required for end users
- **Production Ready**: Available since August 5, 2025

Sources: [README.md:4](), [README.md:21]()

## Platform Integration Patterns

Community platforms integrate with Qwen-Image through standardized model deployment patterns that ensure consistency across different environments.

### Common Integration Framework

```mermaid
graph TB
    subgraph "Model Source"
        A["Qwen/Qwen-Image"] --> B["model_name = 'Qwen/Qwen-Image'"]
    end
    
    subgraph "Platform Deployment Patterns"
        C["DiffusionPipeline.from_pretrained(model_name)"]
        D["torch_dtype configuration"]
        E["device allocation"]
        F["aspect_ratios configuration"]
    end
    
    subgraph "Platform-Specific Adaptations"
        G["WaveSpeedAI API Wrapper"]
        H["LiblibAI Community Interface"]
        I["Qwen Chat Integration"]
        J["Discord Bot Integration"]
    end
    
    B --> C
    C --> D
    D --> E
    E --> F
    
    F --> G
    F --> H  
    F --> I
    F --> J
    
    style A fill:#f9f9f9
    style C fill:#f9f9f9
```

All community platforms utilize the standard deployment pattern:

```python
# Standard integration pattern used across platforms
from diffusers import DiffusionPipeline
import torch

model_name = "Qwen/Qwen-Image"
pipe = DiffusionPipeline.from_pretrained(model_name, torch_dtype=torch.bfloat16)
```

This ensures consistent behavior and capabilities across all community platform deployments.

Sources: [README.md:42-94](), [README.md:186-192]()

## Platform Comparison

| Platform | Type | Access Method | Target Audience | Key Features |
|----------|------|---------------|-----------------|--------------|
| WaveSpeedAI | Cloud Service | Web + API | Developers, Production | Day 0 support, API endpoints |
| LiblibAI | Community Hub | Web Interface | Community, Creators | Native support, discussions |
| Qwen Chat | Official Service | Web Interface | General Users | Official integration, no setup |
| Discord | Chat Platform | Invite Link | Technical Users | Real-time support |
| WeChat | Chat Platform | QR Code | Regional Community | Discussion, collaboration |

Sources: [README.md:173-192](), [README.md:219-221]()

---

# Page: Acceleration Tools

# Acceleration Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document describes the third-party acceleration frameworks and optimization tools that provide faster inference for Qwen-Image models. These tools achieve speedups ranging from 3x to over 40x through various techniques including long sequence parallelism, cache-based acceleration, distillation, and hardware-specific optimizations.

For general deployment configuration, see [Multi-GPU Deployment](#4). For community tools focused on low-memory inference and training, see [Community Platforms](#5.2).

## Overview

Acceleration tools for Qwen-Image address the computational demands of the 20B MMDiT architecture by optimizing inference at different levels: runtime execution, memory management, and model distillation. All major acceleration frameworks provide "day-0" support, meaning they are compatible with new Qwen-Image releases immediately upon launch.

The primary acceleration techniques include:
- **Runtime optimization**: Parallel execution, efficient kernels, and scheduling
- **Cache-based methods**: Reusing computations across diffusion steps
- **Model distillation**: Reducing the number of inference steps required
- **Hardware specialization**: Optimizations for specific AI accelerators

**Acceleration Framework Ecosystem**

```mermaid
graph TB
    subgraph "Qwen-Image Models"
        T2I["Qwen-Image-2512<br/>Text-to-Image"]
        EDIT["Qwen-Image-Edit-2511<br/>Image Editing"]
        LAYERED["Qwen-Image-Layered<br/>Layer Generation"]
    end
    
    subgraph "Runtime Optimization"
        VLLM["vLLM-Omni<br/>Long Sequence Parallelism<br/>Cache Acceleration<br/>Fast Kernels"]
        SGLANG["SGLang-Diffusion<br/>Day-0 Support<br/>Command-line Interface"]
    end
    
    subgraph "Cache-Based Acceleration"
        CACHEDIT["cache-dit<br/>DBCache<br/>TaylorSeer<br/>Cache CFG"]
        LEMICA["LeMiCa<br/>3x Speedup<br/>Global Denoising Optimization"]
    end
    
    subgraph "Distillation-Based"
        LIGHTX2V["LightX2V<br/>42.55x Speedup<br/>25x DiT NFE Reduction<br/>Multi-Hardware Support"]
        LIGHTNING["Qwen-Image-Lightning<br/>Distilled Weights<br/>Integrated with LightX2V"]
    end
    
    T2I --> VLLM
    T2I --> SGLANG
    T2I --> CACHEDIT
    T2I --> LEMICA
    
    EDIT --> VLLM
    EDIT --> SGLANG
    EDIT --> LIGHTX2V
    
    LAYERED --> VLLM
    
    T2I --> LIGHTNING
    LIGHTNING --> LIGHTX2V
    
    VLLM -.examples/offline_inference.-> INFERENCE_OUT["Accelerated Inference"]
    SGLANG -.sglang generate.-> INFERENCE_OUT
    CACHEDIT -.examples/pipeline.-> INFERENCE_OUT
    LEMICA -.optimized path.-> INFERENCE_OUT
    LIGHTX2V -.realtime editing.-> INFERENCE_OUT
```

Sources: [README.md:33-40](), [README.md:46](), [README.md:571-573]()

## Runtime Optimization Frameworks

Runtime optimization frameworks accelerate inference by improving execution efficiency without modifying the model weights. These frameworks focus on parallel computation, memory management, and kernel optimization.

### vLLM-Omni

**vLLM-Omni** provides high-performance inference for all Qwen-Image variants from day-0. It achieves acceleration through three primary mechanisms:

| Feature | Description | Benefit |
|---------|-------------|---------|
| Long Sequence Parallelism | Distributes long token sequences across multiple devices | Enables processing of high-resolution images |
| Cache Acceleration | Caches intermediate computations across inference steps | Reduces redundant calculations |
| Fast Kernels | Optimized CUDA kernels for transformer operations | Improves raw execution speed |

**Supported Models**: Qwen-Image-2512, Qwen-Image-Edit-2511, Qwen-Image-Layered

**Usage Location**: External repository at `vllm-project/vllm-omni`
- Text-to-image examples: `examples/offline_inference/text_to_image`
- Image-to-image examples: `examples/offline_inference/image_to_image`

Sources: [README.md:34](), [README.md:38]()

### SGLang-Diffusion

**SGLang-Diffusion** provides a command-line interface for Qwen-Image inference with day-0 support for new model releases. It offers a simplified execution model for quick experimentation and deployment.

**Command Structure**:
```bash
sglang generate \
  --model-path Qwen/Qwen-Image-Edit-2511 \
  --prompt "make the girl in Figure 1 dance with the capybara in Figure 2." \
  --image-path "image1.jpg" "image2.jpg"
```

**Key Features**:
- Direct command-line execution without custom Python scripts
- Automatic model loading from HuggingFace or ModelScope
- Multi-image input support through repeated `--image-path` arguments

**Supported Models**: All Qwen-Image variants including Edit-2511

Sources: [README.md:40](), [README.md:554-558]()

## Cache-Based Acceleration

Cache-based acceleration methods exploit the iterative nature of diffusion models by reusing computations across denoising steps. These techniques maintain output quality while significantly reducing inference time.

**Cache Acceleration Pipeline**

```mermaid
graph LR
    INPUT["Input Prompt/Image"]
    
    subgraph "Diffusion Steps with Caching"
        STEP1["Step 1<br/>Full Computation"]
        STEP2["Step 2<br/>Cache Hit"]
        STEP3["Step 3<br/>Cache Hit"]
        STEPN["Step N<br/>Partial Recompute"]
        
        CACHE["Computation Cache<br/>DBCache/TaylorSeer<br/>CFG Cache"]
    end
    
    OUTPUT["Generated Image"]
    
    INPUT --> STEP1
    STEP1 --> CACHE
    CACHE --> STEP2
    STEP2 --> CACHE
    CACHE --> STEP3
    STEP3 --> CACHE
    CACHE --> STEPN
    STEPN --> OUTPUT
```

Sources: [README.md:46](), [README.md:571-573]()

### cache-dit

**cache-dit** implements multiple caching strategies for DiT (Diffusion Transformer) models:

| Cache Method | Purpose | Optimization Target |
|--------------|---------|---------------------|
| DBCache | Caches DiT block outputs | Reduces transformer forward passes |
| TaylorSeer | Predicts cache validity using Taylor expansion | Minimizes cache misses |
| Cache CFG | Caches classifier-free guidance computations | Eliminates duplicate CFG calculations |

**Integration Example**: The repository provides `examples/pipeline/run_qwen_image.py` demonstrating cache-dit integration with `QwenImagePipeline`.

**Repository**: `vipshop/cache-dit`

Sources: [README.md:571-573]()

### LeMiCa

**LeMiCa** (developed by China Unicom Data Science and Artificial Intelligence Research Institute) achieves nearly **3x lossless acceleration** through:

- **Cache-based techniques**: Intelligent reuse of intermediate activations
- **Global denoising path optimization**: Optimizes the entire denoising trajectory rather than individual steps
- **Quality preservation**: Maintains visual consistency and output quality

**Performance**: 3x speedup with no observable quality degradation

**Homepage**: `https://unicomai.github.io/LeMiCa/`

Sources: [README.md:46]()

## Distillation-Based Acceleration

Distillation-based approaches train smaller or faster models that approximate the behavior of the full Qwen-Image models with significantly fewer inference steps.

### LightX2V

**LightX2V** represents the most aggressive acceleration strategy, achieving an **order-of-magnitude 42.55x overall speedup** through the combination of:

1. **Diffusion Distillation**: 25x reduction in DiT NFEs (Number of Function Evaluations)
2. **Inference Optimizations**: Cutting-edge runtime optimizations
3. **Multi-Hardware Support**: Native support across diverse AI accelerators

**Hardware Compatibility**:
- NVIDIA GPUs
- Hygon DCUs
- Metax accelerators
- Ascend NPUs
- Cambricon MLUs

**Distillation Pipeline**

```mermaid
graph TB
    TEACHER["Qwen-Image-Edit-2511<br/>Full Model<br/>40+ inference steps"]
    
    DISTILL["Diffusion Distillation Process<br/>25x NFE Reduction"]
    
    STUDENT["Qwen-Image-Lightning<br/>Distilled Weights<br/>~2 inference steps"]
    
    subgraph "LightX2V Framework"
        RUNTIME["Runtime Optimizations"]
        KERNELS["Hardware-Specific Kernels"]
        SCHEDULER["Optimized Scheduler"]
    end
    
    OUTPUT["Real-time Editing<br/>42.55x Faster"]
    
    TEACHER --> DISTILL
    DISTILL --> STUDENT
    STUDENT --> RUNTIME
    RUNTIME --> KERNELS
    KERNELS --> SCHEDULER
    SCHEDULER --> OUTPUT
```

Sources: [README.md:37-38]()

### Qwen-Image-Lightning

**Qwen-Image-Lightning** provides day-0 distilled weights for new Qwen-Image releases. These weights are designed to work seamlessly with the LightX2V framework.

**Available Weights**:
- `lightx2v/Qwen-Image-2512-Lightning` (HuggingFace)

**Integration**: Qwen-Image-Lightning is developed by the same team as LightX2V and serves as the model component in the LightX2V acceleration stack.

**Repository**: `ModelTC/Qwen-Image-Lightning`
**Framework**: `ModelTC/LightX2V`

Sources: [README.md:33](), [README.md:37]()

## Performance Characteristics

The table below summarizes the performance characteristics and trade-offs of different acceleration tools:

| Tool | Speedup | NFE Reduction | Quality Impact | Hardware Requirements | Day-0 Support |
|------|---------|---------------|----------------|----------------------|---------------|
| vLLM-Omni | Moderate | None | None | Multi-GPU recommended | ✓ |
| SGLang-Diffusion | Moderate | None | None | Single GPU | ✓ |
| cache-dit | 2-3x | ~30-50% | Minimal | Single GPU | ✓ |
| LeMiCa | 3x | ~30% | None (lossless) | Single GPU | ✓ |
| LightX2V | 42.55x | 25x (96%+) | Minimal | Multi-hardware | ✓ |

**Selection Criteria**:
- **Quality-critical applications**: Use cache-dit or LeMiCa for lossless acceleration
- **Real-time requirements**: Use LightX2V for maximum speedup
- **Multi-GPU clusters**: Use vLLM-Omni for distributed inference
- **Quick prototyping**: Use SGLang-Diffusion for command-line simplicity

Sources: [README.md:33-46](), [README.md:554-573]()

## Integration Patterns

### Pattern 1: Drop-in Pipeline Replacement

Most acceleration tools integrate through pipeline replacement, where the standard `QwenImagePipeline` or `QwenImageEditPlusPipeline` is replaced with an accelerated variant:

```python
# Standard pipeline (from diffusers import examples)
from diffusers import QwenImagePipeline
pipe = QwenImagePipeline.from_pretrained("Qwen/Qwen-Image-2512")

# Accelerated with cache-dit
# See: vipshop/cache-dit/examples/pipeline/run_qwen_image.py
```

### Pattern 2: Command-Line Execution

SGLang-Diffusion provides a command-line interface that bypasses Python pipeline code entirely:

```bash
sglang generate \
  --model-path Qwen/Qwen-Image-Edit-2511 \
  --prompt "editing instruction" \
  --image-path "input.jpg"
```

This pattern is suitable for batch processing and integration with shell scripts.

Sources: [README.md:554-558](), [README.md:571-573]()

### Pattern 3: Distilled Model Loading

LightX2V uses distilled weights loaded through standard pipelines:

```python
# Load distilled weights
from diffusers import QwenImagePipeline
pipe = QwenImagePipeline.from_pretrained("lightx2v/Qwen-Image-2512-Lightning")

# Significantly fewer inference steps required
image = pipe(
    prompt=prompt,
    num_inference_steps=2  # vs. 50 for base model
).images[0]
```

Sources: [README.md:33]()

## Hardware-Specific Optimizations

LightX2V provides the most comprehensive hardware support among acceleration tools, with native optimizations for:

**Hardware Support Matrix**

```mermaid
graph TB
    LIGHTX2V["LightX2V Framework"]
    
    subgraph "NVIDIA Ecosystem"
        CUDA["CUDA GPUs<br/>Native Support"]
    end
    
    subgraph "Chinese Accelerators"
        HYGON["Hygon DCU<br/>Native Support"]
        METAX["Metax<br/>Native Support"]
        ASCEND["Ascend NPU<br/>Native Support"]
        CAMBRICON["Cambricon MLU<br/>Native Support"]
    end
    
    LIGHTX2V --> CUDA
    LIGHTX2V --> HYGON
    LIGHTX2V --> METAX
    LIGHTX2V --> ASCEND
    LIGHTX2V --> CAMBRICON
    
    CUDA --> APPS["Real-time Applications"]
    HYGON --> APPS
    METAX --> APPS
    ASCEND --> APPS
    CAMBRICON --> APPS
```

This multi-hardware support enables deployment in diverse infrastructure environments without requiring custom porting work.

Sources: [README.md:37]()

## External Resources

All acceleration tools are maintained in separate repositories:

| Tool | Repository | Documentation |
|------|------------|---------------|
| vLLM-Omni | `vllm-project/vllm-omni` | `examples/offline_inference/text_to_image` |
| SGLang-Diffusion | Part of SGLang project | Command-line help via `sglang generate --help` |
| cache-dit | `vipshop/cache-dit` | `examples/pipeline/run_qwen_image.py` |
| LeMiCa | China Unicom DSAI Institute | `https://unicomai.github.io/LeMiCa/` |
| LightX2V | `ModelTC/LightX2V` | GitHub README |
| Qwen-Image-Lightning | `ModelTC/Qwen-Image-Lightning` | HuggingFace model cards |

For basic pipeline usage without acceleration, see [Text-to-Image Pipeline](#2.1) and [Image Editing Pipelines](#2.2).

Sources: [README.md:33-46](), [README.md:554-573]()

---

# Page: AI Arena Benchmarking

# AI Arena Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document covers the AI Arena benchmarking system, an external platform used for objective evaluation and comparison of image generation models including Qwen-Image. AI Arena provides standardized benchmarking through Elo rating-based pairwise comparisons.

For information about Qwen-Image's core generation capabilities, see [Core Usage](#2). For platform integration details, see [Platform Integration](#5).

## Overview

AI Arena is an open benchmarking platform that evaluates image generation models using the Elo rating system. The platform enables objective comparison of Qwen-Image against state-of-the-art closed-source APIs through anonymous pairwise image comparisons and crowd-sourced evaluation.

The system operates as a web-based platform where users compare images generated from identical prompts by different models, with results feeding into both personal and global leaderboards via Elo algorithm updates.

**AI Arena System Architecture**

```mermaid
graph TB
    subgraph "External Models"
        A[Qwen-Image]
        B[DALL-E]
        C[Midjourney]
        D[Stable Diffusion]
        E[Other Models]
    end
    
    subgraph "AI Arena Platform"
        F[Model Registry]
        G[Prompt Database]
        H[Image Generation Queue]
        I[Comparison Interface]
        J[Elo Rating Engine]
        K[Leaderboard System]
    end
    
    subgraph "User Interaction"
        L[Web Interface]
        M[Pairwise Voting]
        N[Personal Dashboard]
        O[Global Rankings]
    end
    
    A --> F
    B --> F
    C --> F
    D --> F
    E --> F
    
    F --> H
    G --> H
    H --> I
    I --> L
    L --> M
    M --> J
    J --> K
    K --> O
    K --> N
```

Sources: [README.md:161-172]()

## Evaluation Methodology

### Elo Rating System

AI Arena implements the Elo rating system for dynamic model evaluation. Each model maintains a rating that adjusts based on comparison outcomes against other models. The system provides robust, data-driven performance assessment through statistical analysis of user preferences.

**Evaluation Process Flow**

```mermaid
flowchart TD
    A[User Request] --> B[Random Model Selection]
    B --> C[Prompt Selection]
    C --> D[Parallel Image Generation]
    
    subgraph "Generation Phase"
        D --> E[Model 1 Generation]
        D --> F[Model 2 Generation]
    end
    
    subgraph "Comparison Phase"
        E --> G[Anonymous Presentation]
        F --> G
        G --> H[User Voting]
    end
    
    subgraph "Rating Update"
        H --> I[Elo Calculation]
        I --> J[Personal Leaderboard Update]
        I --> K[Global Leaderboard Update]
    end
    
    K --> L[Public Rankings]
    J --> M[User Dashboard]
```

Sources: [README.md:163-166]()

### Pairwise Comparison Protocol

The platform implements anonymous pairwise comparisons where:

- Two images from randomly selected models using identical prompts are presented
- Users vote for the preferred image without knowing the generating model
- Results feed into both personal and global leaderboards
- The Elo algorithm processes voting outcomes to update model ratings

## Qwen-Image Integration

### Model Deployment

Qwen-Image participates in AI Arena as a registered model for benchmarking against other image generation systems. The integration enables objective performance assessment in the competitive landscape of image generation models.

**Qwen-Image AI Arena Integration**

```mermaid
graph TB
    subgraph "Qwen-Image System"
        A[DiffusionPipeline]
        B[Model Weights]
        C[Generation Parameters]
    end
    
    subgraph "AI Arena Interface"
        D[Model Endpoint]
        E[Prompt Processor]
        F[Result Handler]
    end
    
    subgraph "Arena Evaluation"
        G[Prompt Database]
        H[Generation Queue]
        I[Comparison Engine]
        J[Rating Calculator]
    end
    
    A --> D
    B --> D
    C --> D
    
    D --> E
    E --> F
    
    G --> H
    H --> E
    F --> I
    I --> J
```

Sources: [README.md:161-172]()

## Platform Access and Participation

### Public Access

The AI Arena platform provides public access through:

- **Leaderboard**: Available at the AI Arena website for viewing current model rankings
- **Evaluation Participation**: Open to public users for contributing to model assessments
- **Transparent Metrics**: Real-time Elo ratings and performance statistics

### Model Registration

For model developers seeking to deploy models on AI Arena:

- Contact: `weiyue.wy@alibaba-inc.com`
- Requirements: Model deployment capabilities and API integration
- Process: Registration, integration testing, and public evaluation launch

## Technical Architecture

### Platform Components

The AI Arena system consists of several key technical components:

| Component | Function | Technology |
|-----------|----------|------------|
| Model Registry | Manages registered models and endpoints | Web API |
| Prompt Database | Stores evaluation prompts and metadata | Database System |
| Generation Queue | Orchestrates parallel model execution | Queue Management |
| Comparison Interface | Presents anonymous pairwise comparisons | Web Interface |
| Elo Engine | Calculates rating updates from voting results | Algorithm Implementation |
| Leaderboard System | Maintains personal and global rankings | Real-time Updates |

### Evaluation Metrics

The platform tracks multiple evaluation dimensions:

- **Elo Ratings**: Primary ranking metric based on pairwise comparisons
- **Personal Leaderboards**: Individual user voting patterns and preferences
- **Global Rankings**: Aggregate performance across all evaluators
- **Statistical Confidence**: Rating reliability based on evaluation volume

Sources: [README.md:161-172]()

## Current Status

AI Arena is publicly available and actively evaluating Qwen-Image alongside other state-of-the-art image generation models. The platform provides ongoing benchmarking results through its web interface, enabling the research community and developers to track comparative model performance in real-time.

The system supports the broader goal of transparent, objective model evaluation in the rapidly evolving field of AI image generation, providing standardized metrics for model comparison and improvement guidance.

Sources: [README.md:161-172]()

---

# Page: Examples and Tutorials

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides practical code examples and step-by-step tutorials for using Qwen-Image in various scenarios. The examples demonstrate both basic usage patterns and advanced deployment configurations, from simple script-based generation to scalable multi-GPU web services.

For detailed information about the core DiffusionPipeline interface and parameters, see [Core Usage](#2). For advanced prompt optimization techniques, see [Prompt Enhancement](#3). For production deployment considerations, see [Multi-GPU Deployment](#4).

## Available Examples

The Qwen-Image repository includes two primary example implementations that demonstrate different usage patterns and deployment scenarios:

| Example | File Path | Purpose | Complexity |
|---------|-----------|---------|------------|
| Basic Generation | `src/examples/generate_w_prompt_enhance.py` | Simple image generation with prompt enhancement | Beginner |
| Multi-GPU Web Demo | `src/examples/demo.py` | Production-ready web interface with queue management | Advanced |

## Basic Usage Pattern

The fundamental usage pattern for Qwen-Image follows a straightforward pipeline initialization and generation flow. The basic example in [src/examples/generate_w_prompt_enhance.py:1-32]() demonstrates this core workflow:

```mermaid
flowchart TD
    A["User Input"] --> B["rewrite()"]
    B --> C["DiffusionPipeline.from_pretrained()"]
    C --> D["pipe.to('cuda')"]
    D --> E["pipe()"]
    E --> F["image.save()"]
    
    G["aspect_ratios dict"] --> E
    H["torch.Generator"] --> E
    I["Configuration Parameters"] --> E
    
    subgraph "Core Components"
        C
        E
    end
    
    subgraph "Enhancement Pipeline"
        B
    end
    
    subgraph "Output Processing"
        F
    end
```

**Basic Generation Flow**
Sources: src/examples/generate_w_prompt_enhance.py:1-32

The basic example demonstrates several key concepts:

- **Pipeline Initialization**: Uses `DiffusionPipeline.from_pretrained("Qwen/Qwen-Image", torch_dtype=torch.bfloat16)` as defined in [src/examples/generate_w_prompt_enhance.py:6]()
- **Prompt Enhancement**: Applies `rewrite()` function from `tools.prompt_utils` as shown in [src/examples/generate_w_prompt_enhance.py:19]()
- **Aspect Ratio Configuration**: Defines standard aspect ratios in dictionary format [src/examples/generate_w_prompt_enhance.py:10-16]()
- **Generation Parameters**: Configures `num_inference_steps`, `true_cfg_scale`, and deterministic seeding [src/examples/generate_w_prompt_enhance.py:23-30]()

## Advanced Multi-GPU Architecture

The web demo example implements a sophisticated multi-GPU processing system designed for production environments. The architecture separates concerns between web interface, task management, and GPU processing:

```mermaid
graph TB
    subgraph "Web Interface Layer"
        A["gr.Blocks"] --> B["infer()"]
        B --> C["gpu_manager.submit_task_with_progress()"]
    end
    
    subgraph "Task Management Layer"
        D["MultiGPUManager"] --> E["Queue"]
        E --> F["task_queue"]
        E --> G["result_queue"]
        D --> H["pending_tasks dict"]
    end
    
    subgraph "GPU Worker Processes"
        I["GPUWorker (GPU 0)"] --> J["DiffusionPipeline"]
        K["GPUWorker (GPU 1)"] --> L["DiffusionPipeline"]
        M["GPUWorker (GPU N)"] --> N["DiffusionPipeline"]
    end
    
    subgraph "Configuration"
        O["NUM_GPUS_TO_USE"]
        P["TASK_QUEUE_SIZE"]
        Q["TASK_TIMEOUT"]
    end
    
    C --> F
    F --> I
    F --> K
    F --> M
    
    J --> G
    L --> G
    N --> G
    
    G --> H
    H --> B
    
    O --> D
    P --> D
    Q --> D
```

**Multi-GPU Demo Architecture**
Sources: src/examples/demo.py:32-286, src/examples/demo.py:138-286

## Core Components and Classes

The multi-GPU demo implements several key classes that handle different aspects of the system:

### GPUWorker Class

The `GPUWorker` class defined in [src/examples/demo.py:32-131]() manages individual GPU processes:

- **Initialization**: Sets up device-specific pipeline with `torch.cuda.set_device(self.gpu_id)` [src/examples/demo.py:45]()
- **Model Loading**: Creates `DiffusionPipeline.from_pretrained()` instance per GPU [src/examples/demo.py:51]()
- **Task Processing**: Handles individual generation requests with progress callbacks [src/examples/demo.py:59-102]()
- **Error Handling**: Provides robust exception handling and result packaging [src/examples/demo.py:96-102]()

### MultiGPUManager Class

The `MultiGPUManager` class in [src/examples/demo.py:138-286]() orchestrates the entire system:

- **Process Management**: Spawns worker processes using `Process(target=gpu_worker_process)` [src/examples/demo.py:156]()
- **Queue Management**: Implements task and result queues with configurable sizes [src/examples/demo.py:142-143]()
- **Task Coordination**: Manages task submission and result collection [src/examples/demo.py:188-257]()
- **Resource Cleanup**: Provides graceful shutdown and resource management [src/examples/demo.py:268-286]()

## Configuration and Environment Variables

Both examples support extensive configuration through environment variables and parameters:

```mermaid
flowchart LR
    subgraph "Environment Configuration"
        A["NUM_GPUS_TO_USE"] --> B["torch.cuda.device_count()"]
        C["TASK_QUEUE_SIZE"] --> D["100 (default)"]
        E["TASK_TIMEOUT"] --> F["300 seconds"]
        G["DASHSCOPE_API_KEY"] --> H["prompt enhancement"]
    end
    
    subgraph "Runtime Parameters"
        I["aspect_ratio"] --> J["get_image_size()"]
        K["guidance_scale"] --> L["true_cfg_scale"]
        M["num_inference_steps"] --> N["diffusion steps"]
        O["seed"] --> P["torch.Generator"]
    end
    
    subgraph "Hardware Configuration"
        B --> Q["MultiGPUManager"]
        Q --> R["GPUWorker instances"]
    end
    
    J --> S["width, height"]
    L --> T["DiffusionPipeline"]
    N --> T
    P --> T
    S --> T
```

**Configuration Flow**
Sources: src/examples/demo.py:25-27, src/examples/demo.py:316-329

## Web Interface Implementation

The Gradio interface provides a production-ready web application with comprehensive controls:

### Interface Components

The web interface defined in [src/examples/demo.py:433-511]() includes:

- **Prompt Input**: Text input with support for both Chinese and English [src/examples/demo.py:442-447]()
- **Advanced Settings**: Collapsible accordion with generation parameters [src/examples/demo.py:452-492]()
- **Aspect Ratio Selection**: Radio buttons for common aspect ratios [src/examples/demo.py:471-475]()
- **Example Gallery**: Pre-defined examples with multilingual support [src/examples/demo.py:414-424]()

### Progress Tracking

The system implements sophisticated progress tracking through callback mechanisms:

- **Task Submission**: Initial progress update during queue submission [src/examples/demo.py:368]()
- **GPU Processing**: Step-by-step progress during diffusion [src/examples/demo.py:72-74]()
- **Result Processing**: Final progress updates during image saving [src/examples/demo.py:384-389]()

Sources: src/examples/demo.py:331-396, src/examples/demo.py:433-511

## Error Handling and Resource Management

Both examples implement comprehensive error handling and resource management:

### Graceful Degradation

The multi-GPU demo provides multiple fallback mechanisms:

- **GPU Manager Initialization**: Falls back to error image if initialization fails [src/examples/demo.py:349-354]()
- **Task Timeout**: Implements configurable timeout with cleanup [src/examples/demo.py:239-242]()
- **Queue Management**: Handles full queues and worker failures [src/examples/demo.py:251-253]()

### Resource Cleanup

The demo implements proper cleanup procedures:

- **Signal Handling**: Registers handlers for SIGINT and SIGTERM [src/examples/demo.py:527-528]()
- **Process Management**: Ensures worker processes are properly terminated [src/examples/demo.py:281-285]()
- **Memory Management**: Implements device-specific memory management [src/examples/demo.py:78]()

Sources: src/examples/demo.py:514-538, src/examples/demo.py:268-286

## Running the Examples

### Basic Example Execution

The basic example can be run directly with minimal setup:

1. Install dependencies (diffusers, torch)
2. Ensure CUDA availability
3. Set DASHSCOPE_API_KEY environment variable for prompt enhancement
4. Execute script: `python src/examples/generate_w_prompt_enhance.py`

### Multi-GPU Demo Deployment

The web demo requires additional configuration:

1. Set environment variables: `NUM_GPUS_TO_USE`, `TASK_QUEUE_SIZE`, `TASK_TIMEOUT`
2. Ensure sufficient GPU memory for multiple pipeline instances
3. Configure network access for web interface
4. Launch with: `python src/examples/demo.py`

The demo automatically binds to `0.0.0.0` as configured in [src/examples/demo.py:531](), making it accessible across the network.

Sources: src/examples/generate_w_prompt_enhance.py:1-32, src/examples/demo.py:513-537

---

# Page: Basic Image Generation

# Basic Image Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/examples/generate_w_prompt_enhance.py](src/examples/generate_w_prompt_enhance.py)

</details>



This page documents the `generate_w_prompt_enhance.py` example script, which demonstrates text-to-image generation using the original Qwen-Image model with prompt enhancement. This script illustrates the basic workflow: loading the pipeline, applying prompt rewriting, configuring aspect ratios, setting generation parameters, and saving output images.

The example uses `DiffusionPipeline.from_pretrained()` with the `Qwen/Qwen-Image` model identifier. For the newer Qwen-Image-2512 model (released December 2024), use `QwenImagePipeline` instead, as shown in the README lines 77-119.

For pipeline parameters and configuration details, see page 2.3. For prompt enhancement implementation, see pages 3.1-3.3. For multi-GPU deployment, see pages 4.1-4.3.

Sources: [src/examples/generate_w_prompt_enhance.py:1-32](), [README.md:161-216]()

## Execution Flow

The `generate_w_prompt_enhance.py` script executes the following sequence:

```mermaid
flowchart LR
    A["DiffusionPipeline.from_pretrained('Qwen/Qwen-Image')"] --> B["pipe.to('cuda')"]
    B --> C["rewrite(prompt)"]
    C --> D["pipe(prompt=..., width=..., height=..., num_inference_steps=50, true_cfg_scale=4.0)"]
    D --> E[".images[0]"]
    E --> F["image.save('example.png')"]
```

**generate_w_prompt_enhance.py Execution Sequence**

The script performs: (1) model loading with bfloat16 precision, (2) CUDA device placement, (3) prompt enhancement via DashScope API, (4) diffusion inference, (5) image extraction, and (6) file output.

Sources: [src/examples/generate_w_prompt_enhance.py:6-32]()

## Import Dependencies and Code Entities

The script imports the following modules and functions:

```mermaid
graph TB
    script["generate_w_prompt_enhance.py"]
    
    subgraph "Imports"
        dp["diffusers.DiffusionPipeline"]
        ru["tools.prompt_utils.rewrite"]
        torch["torch"]
    end
    
    subgraph "Models"
        model["Qwen/Qwen-Image<br/>from HuggingFace Hub"]
    end
    
    subgraph "Configuration"
        ar["aspect_ratios dict<br/>lines 10-16"]
        dtype["torch.bfloat16"]
        device["cuda"]
    end
    
    script --> dp
    script --> ru
    script --> torch
    dp --> model
    script --> ar
    script --> dtype
    script --> device
```

**Import Structure and Model Loading Path**

The script uses `DiffusionPipeline` from the `diffusers` library (line 1), `rewrite` from local `tools.prompt_utils` module (line 2), and `torch` for tensor operations and device management (line 3). The model is loaded from the HuggingFace Hub using the identifier `Qwen/Qwen-Image` (line 6).

Sources: [src/examples/generate_w_prompt_enhance.py:1-7]()

## Step-by-Step Implementation

### Step 1: Pipeline Initialization

[src/examples/generate_w_prompt_enhance.py:6-7]()

The `DiffusionPipeline.from_pretrained()` method loads the Qwen-Image model weights from HuggingFace Hub with `torch_dtype=torch.bfloat16` for 16-bit brain floating point precision. The `.to("cuda")` call moves the model to GPU device 0.

### Step 2: Aspect Ratio Configuration

[src/examples/generate_w_prompt_enhance.py:10-16]()

The script defines an `aspect_ratios` dictionary mapping ratio labels to (width, height) tuples:

| Ratio | Dimensions (W×H) | Total Pixels |
|-------|------------------|--------------|
| 1:1 | 1328 × 1328 | 1,763,584 |
| 16:9 | 1664 × 928 | 1,544,192 |
| 9:16 | 928 × 1664 | 1,544,192 |
| 4:3 | 1472 × 1140 | 1,678,080 |
| 3:4 | 1140 × 1472 | 1,678,080 |

The example uses `aspect_ratios["16:9"]` to extract width=1664 and height=928 (line 21).

### Step 3: Prompt Enhancement

[src/examples/generate_w_prompt_enhance.py:18-19]()

The `rewrite()` function from `tools.prompt_utils` sends the input prompt to the DashScope API (Qwen-Plus model) for enhancement. The Chinese prompt "一只可爱的小猫坐在花园里" is processed through `polish_prompt_zh()` based on CJK Unicode range detection. This function appends quality descriptors like ", 超清，4K，电影级构图." to improve generation stability.

See page 3.1 for language detection implementation and page 3.2 for DashScope API integration details.

### Step 4: Image Generation

[src/examples/generate_w_prompt_enhance.py:23-30]()

The `pipe()` call executes diffusion inference with the following parameters:

| Parameter | Value | Type | Purpose |
|-----------|-------|------|---------|
| `prompt` | Enhanced string | str | Text conditioning for diffusion process |
| `width` | 1664 | int | Output image width in pixels |
| `height` | 928 | int | Output image height in pixels |
| `num_inference_steps` | 50 | int | Denoising steps (higher = better quality, slower) |
| `true_cfg_scale` | 4.0 | float | Classifier-free guidance scale (controls prompt adherence) |
| `generator` | `torch.Generator(device="cuda").manual_seed(42)` | Generator | Seeded RNG for deterministic output |

The call returns a `DiffusionPipeline.Output` object with an `.images` attribute containing a list of PIL Image objects.

### Step 5: Output Saving

[src/examples/generate_w_prompt_enhance.py:30-32]()

The first image from the output list (`.images[0]`) is extracted as a PIL Image object and saved to `example.png` using PIL's `.save()` method. The file format is automatically determined from the extension.

## Key Configuration Options

### Model Loading Options

The `DiffusionPipeline.from_pretrained()` method supports several configuration options:

- **torch_dtype**: Controls precision (`torch.bfloat16` recommended for efficiency)
- **device_map**: Automatic device placement for multi-GPU setups
- **variant**: Model variant selection (e.g., `fp16` for reduced memory)

### Generation Parameters

Critical parameters that affect output quality and performance:

- **num_inference_steps**: Higher values improve quality but increase generation time
- **true_cfg_scale**: Controls adherence to prompt (typical range: 2.0-8.0)
- **generator**: Enables reproducible outputs with fixed seeds

### Prompt Enhancement Integration

The `rewrite` function from `tools.prompt_utils` provides automatic prompt optimization:

- Detects input language (Chinese/English)
- Applies language-specific enhancement templates
- Integrates with Qwen-Plus API for intelligent prompt refinement
- Adds quality descriptors like "超清，4K，电影级构图" for Chinese prompts

Sources: [src/examples/generate_w_prompt_enhance.py:1-32]()

## Error Handling Considerations

While the basic example demonstrates the happy path, production usage should consider:

- GPU memory management for large batch sizes
- API timeout handling for prompt enhancement
- Input validation for custom prompts and parameters
- Graceful degradation when prompt enhancement services are unavailable

This basic example provides the foundation for more advanced usage patterns covered in subsequent sections, including multi-GPU deployment and custom fine-tuning scenarios.

---

# Page: Image Editing Demo

# Image Editing Demo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Qwen-Image-Edit.md](Qwen-Image-Edit.md)
- [src/examples/edit_demo.py](src/examples/edit_demo.py)

</details>



This document provides a tutorial for using the `edit_demo.py` single-GPU Gradio demo for image editing. It covers the initialization process, the Gradio interface components, parameter configuration, and practical editing workflows including the chained editing approach for iterative refinement.

For basic text-to-image generation, see [Basic Image Generation](#7.1). For multi-GPU production deployment, see [Setting Up the Demo Server](#7.3). For detailed pipeline API reference, see [Image Editing Pipelines](#2.2).

---

## Setup and Initialization

The `edit_demo.py` script provides a single-GPU Gradio interface for the `QwenImageEditPipeline`. It is designed for deployment on platforms like HuggingFace Spaces and uses the `@spaces.GPU` decorator for GPU resource management.

### Model Loading

The pipeline is initialized at module load time with the following configuration:

[src/examples/edit_demo.py:10-15]()

```python
dtype = torch.bfloat16
device = "cuda" if torch.cuda.is_available() else "cpu"

pipe = QwenImageEditPipeline.from_pretrained("Qwen/Qwen-Image-Edit", torch_dtype=dtype).to(device)
```

**Key initialization parameters:**
- **Model identifier**: `"Qwen/Qwen-Image-Edit"` - loads the base editing model (single-image support)
- **Data type**: `torch.bfloat16` - balances precision and memory efficiency
- **Device**: Auto-detects CUDA availability, falls back to CPU

The pipeline is loaded once at startup and reused for all inference requests, avoiding repeated model loading overhead.

**Sources:** [src/examples/edit_demo.py:10-15]()

---

## Architecture Overview

The following diagram illustrates the component architecture of the editing demo:

```mermaid
graph TB
    subgraph "Gradio Interface"
        UI_INPUT["gr.Image<br/>input_image"]
        UI_PROMPT["gr.Text<br/>prompt"]
        UI_BUTTON["gr.Button<br/>run_button"]
        UI_RESULT["gr.Gallery<br/>result"]
        
        ADV_SEED["gr.Slider<br/>seed (0-MAX_SEED)"]
        ADV_RAND["gr.Checkbox<br/>randomize_seed"]
        ADV_GUIDE["gr.Slider<br/>true_guidance_scale (1.0-10.0)"]
        ADV_STEPS["gr.Slider<br/>num_inference_steps (1-50)"]
        ADV_REWRITE["gr.Checkbox<br/>rewrite_prompt"]
        ADV_NUM["gr.Slider<br/>num_images_per_prompt (1-4)"]
    end
    
    subgraph "Processing Pipeline"
        INFER["infer()<br/>@spaces.GPU(duration=300)"]
        POLISH["polish_edit_prompt()<br/>from prompt_utils"]
        GENERATOR["torch.Generator<br/>manual_seed()"]
        PIPE["QwenImageEditPipeline<br/>from_pretrained()"]
    end
    
    subgraph "External Services"
        DASHSCOPE["DashScope API<br/>Qwen-VL-Max"]
    end
    
    UI_INPUT --> INFER
    UI_PROMPT --> INFER
    UI_BUTTON --> INFER
    ADV_SEED --> INFER
    ADV_RAND --> INFER
    ADV_GUIDE --> INFER
    ADV_STEPS --> INFER
    ADV_REWRITE --> INFER
    ADV_NUM --> INFER
    
    INFER --> POLISH
    POLISH --> DASHSCOPE
    DASHSCOPE --> PIPE
    
    INFER --> GENERATOR
    GENERATOR --> PIPE
    
    PIPE --> UI_RESULT
    INFER --> UI_RESULT
```

**Sources:** [src/examples/edit_demo.py:1-155]()

---

## The Gradio Interface

The interface is organized into three main sections: input area, result display, and advanced settings accordion.

### UI Components Layout

| Component | Type | Purpose | Default |
|-----------|------|---------|---------|
| `input_image` | `gr.Image` | Upload image to edit | None |
| `prompt` | `gr.Text` | Edit instruction description | Empty |
| `run_button` | `gr.Button` | Trigger editing operation | N/A |
| `result` | `gr.Gallery` | Display generated images | Empty |
| `seed` | `gr.Slider` | Random seed (0 to 2^31-1) | 0 |
| `randomize_seed` | `gr.Checkbox` | Auto-generate random seed | True |
| `true_guidance_scale` | `gr.Slider` | Editing strength (1.0-10.0) | 4.0 |
| `num_inference_steps` | `gr.Slider` | Denoising steps (1-50) | 50 |
| `num_images_per_prompt` | `gr.Slider` | Batch size (1-4) | 1 |
| `rewrite_prompt` | `gr.Checkbox` | Enable prompt enhancement | True |

[src/examples/edit_demo.py:80-134]()

### Trigger Configuration

The interface uses `gr.on()` to bind multiple triggers to the same inference function:

[src/examples/edit_demo.py:138-152]()

Both clicking the "Edit!" button and pressing Enter in the prompt field trigger the `infer()` function with all configured parameters.

**Sources:** [src/examples/edit_demo.py:76-152]()

---

## Core Editing Workflow

The editing process flows through the `infer()` function, which is decorated with `@spaces.GPU(duration=300)` to allocate GPU resources for up to 300 seconds on HuggingFace Spaces.

### Workflow Sequence

```mermaid
sequenceDiagram
    participant User
    participant GradioUI as "Gradio UI"
    participant InferFunc as "infer()"
    participant PromptUtils as "polish_edit_prompt()"
    participant DashScope as "DashScope API"
    participant Pipeline as "QwenImageEditPipeline"
    
    User->>GradioUI: Upload image + Enter prompt
    User->>GradioUI: Click "Edit!" button
    GradioUI->>InferFunc: Call with parameters
    
    alt randomize_seed == True
        InferFunc->>InferFunc: Generate random seed
    end
    
    InferFunc->>InferFunc: Create torch.Generator(seed)
    
    alt rewrite_prompt == True
        InferFunc->>PromptUtils: polish_edit_prompt(prompt, image)
        PromptUtils->>DashScope: Send image + prompt
        DashScope-->>PromptUtils: Enhanced prompt
        PromptUtils-->>InferFunc: Return polished prompt
    end
    
    InferFunc->>Pipeline: Call pipe(image, prompt, params)
    Pipeline-->>InferFunc: Return edited images
    InferFunc-->>GradioUI: Return (images, seed)
    GradioUI-->>User: Display results
```

**Sources:** [src/examples/edit_demo.py:21-63]()

### The infer() Function

The core inference logic follows this structure:

[src/examples/edit_demo.py:22-63]()

**Key steps:**

1. **Negative prompt hardcoding**: Always uses `negative_prompt = " "` (single space) [src/examples/edit_demo.py:37]()
2. **Seed randomization**: If `randomize_seed=True`, generates random seed in range `[0, MAX_SEED]` where `MAX_SEED = np.iinfo(np.int32).max` [src/examples/edit_demo.py:18, 39-40]()
3. **Generator initialization**: Creates `torch.Generator` with the seed for reproducible results [src/examples/edit_demo.py:43]()
4. **Prompt enhancement**: If `rewrite_prompt=True`, calls `polish_edit_prompt(prompt, image)` which uses Qwen-VL-Max via DashScope API [src/examples/edit_demo.py:48-50]()
5. **Pipeline execution**: Calls the pipeline with all parameters [src/examples/edit_demo.py:53-61]()

**Sources:** [src/examples/edit_demo.py:21-63](), [tools/prompt_utils.py]()

---

## Parameter Configuration Guide

Understanding parameter effects is crucial for achieving desired editing results.

### Guidance Scale (`true_guidance_scale`)

Controls the strength of the edit instruction relative to preserving the original image.

**Range:** 1.0 to 10.0  
**Default:** 4.0  
[src/examples/edit_demo.py:110-116]()

| Value | Effect | Use Case |
|-------|--------|----------|
| 1.0-2.0 | Subtle edits, high preservation | Minor adjustments, color tweaks |
| 3.0-5.0 | Balanced editing | Most semantic edits, style transfer |
| 6.0-10.0 | Strong edits, less preservation | Major transformations, adding objects |

### Inference Steps (`num_inference_steps`)

Controls the number of denoising iterations in the diffusion process.

**Range:** 1 to 50  
**Default:** 50  
[src/examples/edit_demo.py:118-124]()

| Steps | Quality | Speed | Recommendation |
|-------|---------|-------|----------------|
| 20-30 | Good | Fast | Quick previews |
| 40-50 | Excellent | Slower | Final outputs |
| 50 | Best | Slowest | High-quality production |

### Seed Management

**Random seed checkbox** (`randomize_seed`):
- **Enabled (default)**: Generates different results each time [src/examples/edit_demo.py:106]()
- **Disabled**: Uses fixed seed value for reproducibility

**Manual seed slider** (`seed`):
- **Range:** 0 to 2,147,483,647 (2^31-1) [src/examples/edit_demo.py:98-104]()
- **Purpose:** Reproduce specific results or explore variations

### Batch Generation (`num_images_per_prompt`)

**Range:** 1 to 4  
**Default:** 1  
[src/examples/edit_demo.py:126-132]()

Generates multiple variations simultaneously. Useful for exploring different interpretations of the same edit instruction.

### Prompt Rewriting (`rewrite_prompt`)

**Default:** True (enabled)  
[src/examples/edit_demo.py:134]()

When enabled, automatically enhances the prompt using `polish_edit_prompt()`, which analyzes both the image and text via Qwen-VL-Max. This typically improves edit quality and alignment with user intent.

**Note:** Requires `DASHSCOPE_API_KEY` environment variable. See [API Integration](#3.2) for setup details.

**Sources:** [src/examples/edit_demo.py:95-134]()

---

## Practical Editing Workflows

### Single-Shot Editing

For straightforward edits, the basic workflow is:

1. **Upload input image** to the image input area
2. **Enter edit instruction** (e.g., "Change the sky to sunset")
3. **Enable prompt rewriting** (recommended for best results)
4. **Adjust guidance scale** if needed (start with default 4.0)
5. **Click "Edit!"** to generate

The demo uses `QwenImageEditPipeline` which supports:
- **Semantic editing**: Style transfer, novel view synthesis, character consistency
- **Appearance editing**: Adding/removing objects, background changes, clothing modifications
- **Text editing**: Modifying English and Chinese text in images

**Sources:** [Qwen-Image-Edit.md:1-41]()

### Chained Editing Approach

For complex edits requiring multiple corrections, use an iterative refinement workflow. This is particularly effective for precise text corrections or gradual transformations.

**Example workflow** (from calligraphy correction case):

```mermaid
graph LR
    ORIGINAL["Original Image<br/>Contains errors"]
    EDIT1["First Edit<br/>Correct major errors"]
    EDIT2["Second Edit<br/>Fix missed details"]
    EDIT3["Third Edit<br/>Final refinement"]
    FINAL["Final Result<br/>All corrections applied"]
    
    ORIGINAL --> EDIT1
    EDIT1 --> EDIT2
    EDIT2 --> EDIT3
    EDIT3 --> FINAL
```

**Process:**

1. **Initial edit**: Upload original image, describe first correction
2. **Download result**: Save the output from the result gallery
3. **Subsequent edit**: Upload the previous result as new input, describe next correction
4. **Repeat**: Continue until desired result is achieved

**Example case** (Chinese calligraphy correction):
- **Edit 1**: "Correct the character '稽' in the red box and '亭' in the blue region" [Qwen-Image-Edit.md:28-31]()
- **Edit 2**: "Change the '日' component to '旨' in the lower-right of '稽'" [Qwen-Image-Edit.md:32-33]()
- **Edit 3+**: Continue refining remaining errors [Qwen-Image-Edit.md:34-40]()

This approach allows progressive refinement where each step builds on the previous result, particularly useful when the model cannot achieve perfect results in a single pass.

**Sources:** [Qwen-Image-Edit.md:28-40]()

---

## HuggingFace Spaces Deployment

The `@spaces.GPU` decorator enables seamless deployment to HuggingFace Spaces:

[src/examples/edit_demo.py:21]()

```python
@spaces.GPU(duration=300)
def infer(...):
    # inference logic
```

**Key configuration:**
- **Duration**: 300 seconds maximum GPU allocation per inference
- **Resource management**: GPU is automatically allocated when function is called, released when complete
- **Queuing**: HuggingFace Spaces handles queuing if multiple users access simultaneously

**Deployment steps:**
1. Push repository to HuggingFace Spaces
2. Ensure `DASHSCOPE_API_KEY` is set in Spaces secrets (if using prompt rewriting)
3. Configure Space to use GPU runtime
4. Launch with `demo.launch()` [src/examples/edit_demo.py:155]()

**Sources:** [src/examples/edit_demo.py:21, 154-155]()

---

## Parameter Flow Diagram

The following diagram shows how parameters flow through the system:

```mermaid
graph TB
    subgraph "User Configuration"
        P_IMAGE["image (PIL)"]
        P_PROMPT["prompt (str)"]
        P_SEED["seed (int)"]
        P_RAND["randomize_seed (bool)"]
        P_GUIDE["true_guidance_scale (float)"]
        P_STEPS["num_inference_steps (int)"]
        P_REWRITE["rewrite_prompt (bool)"]
        P_BATCH["num_images_per_prompt (int)"]
    end
    
    subgraph "Preprocessing"
        SEED_GEN["Random Seed<br/>Generation"]
        GEN_INIT["torch.Generator<br/>manual_seed()"]
        POLISH["polish_edit_prompt()<br/>Multimodal VLM"]
        NEG_HARDCODE["negative_prompt = ' '"]
    end
    
    subgraph "Pipeline Parameters"
        PIPE_IMAGE["image"]
        PIPE_PROMPT["prompt"]
        PIPE_NEG["negative_prompt"]
        PIPE_STEPS["num_inference_steps"]
        PIPE_GEN["generator"]
        PIPE_CFG["true_cfg_scale"]
        PIPE_BATCH["num_images_per_prompt"]
    end
    
    subgraph "Output"
        OUT_IMAGES["images (list)"]
        OUT_SEED["seed (int)"]
    end
    
    P_IMAGE --> PIPE_IMAGE
    P_IMAGE --> POLISH
    P_PROMPT --> POLISH
    P_REWRITE -->|True| POLISH
    POLISH --> PIPE_PROMPT
    P_PROMPT -->|rewrite=False| PIPE_PROMPT
    
    P_SEED --> GEN_INIT
    P_RAND -->|True| SEED_GEN
    SEED_GEN --> GEN_INIT
    GEN_INIT --> PIPE_GEN
    
    P_GUIDE --> PIPE_CFG
    P_STEPS --> PIPE_STEPS
    P_BATCH --> PIPE_BATCH
    NEG_HARDCODE --> PIPE_NEG
    
    PIPE_IMAGE --> OUT_IMAGES
    PIPE_PROMPT --> OUT_IMAGES
    PIPE_NEG --> OUT_IMAGES
    PIPE_STEPS --> OUT_IMAGES
    PIPE_GEN --> OUT_IMAGES
    PIPE_CFG --> OUT_IMAGES
    PIPE_BATCH --> OUT_IMAGES
    
    OUT_IMAGES --> OUT_SEED
    GEN_INIT --> OUT_SEED
```

**Sources:** [src/examples/edit_demo.py:22-63]()

---

## Use Case Examples

Based on the capabilities documented in `Qwen-Image-Edit.md`, the demo supports various editing scenarios:

| Use Case | Prompt Example | Recommended Settings |
|----------|---------------|---------------------|
| Style transfer | "Convert to Studio Ghibli style" | guidance=4.0, steps=50 |
| Novel view synthesis | "Rotate object 180 degrees to show back" | guidance=5.0, steps=50 |
| Character consistency | "Change background to forest, keep character" | guidance=3.5, steps=50 |
| Add objects | "Add a signboard with text 'Open'" | guidance=4.5, steps=50 |
| Remove objects | "Remove the fine hair strands" | guidance=4.0, steps=50 |
| Modify colors | "Change the letter 'n' to blue" | guidance=4.0, steps=50 |
| Text editing (English) | "Replace 'Hello' with 'Welcome'" | guidance=4.5, steps=50, rewrite=True |
| Text editing (Chinese) | "修改标题为'欢迎'" | guidance=4.5, steps=50, rewrite=True |
| Background change | "Replace background with beach scene" | guidance=4.0, steps=50 |
| Clothing modification | "Change shirt to red color" | guidance=4.0, steps=50 |

**Sources:** [Qwen-Image-Edit.md:1-41]()

---

## Limitations and Best Practices

### Current Limitations

1. **Single image input only**: The `edit_demo.py` uses `QwenImageEditPipeline`, which supports only one input image. For multi-image editing (e.g., person + scene fusion), use the multi-GPU demo with `QwenImageEditPlusPipeline` [src/examples/edit_demo.py:7]()
   
2. **No ControlNet support**: The demo does not expose ControlNet conditioning inputs

3. **Fixed negative prompt**: Hardcoded to single space `" "`, cannot be customized [src/examples/edit_demo.py:37]()

### Best Practices

1. **Enable prompt rewriting**: Keep `rewrite_prompt=True` for better alignment between instruction and result [src/examples/edit_demo.py:48-50]()

2. **Start with defaults**: Begin with `true_guidance_scale=4.0` and `num_inference_steps=50`, then adjust based on results

3. **Use chained editing**: For complex corrections, break into multiple sequential edits rather than attempting one large edit

4. **Batch exploration**: Use `num_images_per_prompt=4` to explore variations, then select best result for further refinement

5. **Seed management**: Save seed values from successful edits to reproduce similar styles

**Sources:** [src/examples/edit_demo.py:1-155](), [Qwen-Image-Edit.md:28-40]()

---

# Page: Setting Up the Demo Server

# Setting Up the Demo Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/examples/demo.py](src/examples/demo.py)

</details>



This document provides a comprehensive guide for deploying and configuring the Qwen-Image multi-GPU demo server. The demo server implements a scalable web interface using Gradio with parallel GPU processing capabilities for high-throughput image generation.

The demo server is designed for production-like deployments where multiple users need concurrent access to image generation capabilities. For basic single-user image generation, see [Basic Image Generation](#7.1). For information about the underlying DiffusionPipeline interface, see [DiffusionPipeline Interface](#2.1).

## System Architecture

The demo server implements a multi-process architecture where separate GPU worker processes handle image generation tasks while a main process manages the web interface and task distribution.

### Multi-GPU Deployment Architecture

```mermaid
graph TB
    subgraph "Main Process"
        A["demo.py main thread"]
        B["Gradio Web Interface"]
        C["MultiGPUManager"]
        D["result_thread"]
    end
    
    subgraph "Task Management"
        E["task_queue (Queue)"]
        F["result_queue (Queue)"]
        G["pending_tasks (dict)"]
    end
    
    subgraph "GPU Worker Processes"
        H["GPUWorker Process 0"]
        I["GPUWorker Process 1"]
        J["GPUWorker Process N"]
    end
    
    subgraph "External Dependencies"
        K["DiffusionPipeline"]
        L["prompt_utils.rewrite"]
        M["DASHSCOPE_API_KEY"]
    end
    
    A --> B
    B --> C
    C --> E
    C --> D
    D --> F
    E --> H
    E --> I
    E --> J
    H --> F
    I --> F
    J --> F
    H --> K
    I --> K
    J --> K
    B --> L
    L --> M
```

**Sources:** [src/examples/demo.py:1-538]()

### Core Components

| Component | Class/Function | Purpose |
|-----------|----------------|---------|
| Web Interface | `gr.Blocks` | Gradio-based user interface for prompt input and image display |
| Task Manager | `MultiGPUManager` | Orchestrates task distribution across GPU workers |
| GPU Workers | `GPUWorker` | Individual processes that load models and generate images |
| Prompt Enhancement | `rewrite()` | Enhances user prompts using Qwen-Plus API |
| Queue System | `Queue` objects | Inter-process communication for tasks and results |

**Sources:** [src/examples/demo.py:138-287](), [src/examples/demo.py:32-131]()

## Configuration Options

The demo server supports extensive configuration through environment variables and runtime parameters.

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `NUM_GPUS_TO_USE` | `torch.cuda.device_count()` | Number of GPU workers to spawn |
| `TASK_QUEUE_SIZE` | `100` | Maximum queued tasks before blocking |
| `TASK_TIMEOUT` | `300` | Task timeout in seconds |
| `DASHSCOPE_API_KEY` | Required | API key for prompt enhancement |

**Sources:** [src/examples/demo.py:25-27](), [src/examples/demo.py:131](), [src/examples/demo.py:156-157]()

### Model Configuration

The system uses predefined aspect ratios and generation parameters:

```python
# Available aspect ratios from get_image_size()
aspect_ratios = {
    "1:1": (1328, 1328),
    "16:9": (1664, 928), 
    "9:16": (928, 1664),
    "4:3": (1472, 1140),
    "3:4": (1140, 1472)
}
```

**Sources:** [src/examples/demo.py:316-328]()

## Setup Instructions

### Prerequisites

1. Install required dependencies as specified in [Core Usage](#2)
2. Ensure CUDA-capable GPUs are available
3. Obtain a DashScope API key for prompt enhancement

### Deployment Steps

1. **Configure Environment Variables:**
```bash
export NUM_GPUS_TO_USE=4
export TASK_QUEUE_SIZE=100  
export TASK_TIMEOUT=300
export DASHSCOPE_API_KEY=sk-xxxxxxxxxxxxxxxxxxxx
```

2. **Start the Demo Server:**
```bash
cd src
python examples/demo.py
```

The server will automatically:
- Detect available GPUs via `torch.cuda.device_count()`
- Initialize `MultiGPUManager` with specified configuration
- Spawn GPU worker processes using `gpu_worker_process()`
- Launch Gradio interface on `0.0.0.0:7860`

**Sources:** [src/examples/demo.py:513-537](), [src/examples/demo.py:291-309]()

### Worker Initialization Process

Each GPU worker follows this initialization sequence:

```mermaid
sequenceDiagram
    participant M as "MultiGPUManager"
    participant P as "Worker Process"
    participant G as "GPUWorker"
    participant D as "DiffusionPipeline"
    
    M->>P: "spawn gpu_worker_process()"
    P->>G: "create GPUWorker instance"
    G->>D: "DiffusionPipeline.from_pretrained()"
    D->>G: "model loaded on cuda:{gpu_id}"
    G->>P: "start task processing loop"
    P->>M: "worker ready"
```

**Sources:** [src/examples/demo.py:152-168](), [src/examples/demo.py:133-135](), [src/examples/demo.py:42-57]()

## Request Processing Flow

### Task Submission and Execution

The system processes user requests through a multi-stage pipeline:

```mermaid
flowchart TD
    A["User submits prompt via Gradio"] --> B["infer() function called"]
    B --> C["initialize_gpu_manager() if needed"]
    C --> D["rewrite() prompt enhancement"]
    D --> E["get_image_size() for aspect ratio"]
    E --> F["submit_task_with_progress()"]
    F --> G["task added to task_queue"]
    G --> H["GPUWorker.process_task()"]
    H --> I["DiffusionPipeline generation"]
    I --> J["result added to result_queue"]
    J --> K["_process_results() thread"]
    K --> L["result returned to user"]
    
    subgraph "Progress Tracking"
        M["progress_callback()"]
        F --> M
        H --> M
        M --> B
    end
```

**Sources:** [src/examples/demo.py:331-396](), [src/examples/demo.py:194-257](), [src/examples/demo.py:59-102]()

### Concurrent Task Management

The `MultiGPUManager` handles concurrent task execution through:

1. **Task Queue Management:** Uses `Queue(maxsize=TASK_QUEUE_SIZE)` for bounded queuing
2. **Result Processing:** Dedicated `_process_results()` thread monitors result queue
3. **Timeout Handling:** Tasks timeout after `TASK_TIMEOUT` seconds
4. **Progress Tracking:** Real-time progress updates via callback mechanism

**Sources:** [src/examples/demo.py:170-186](), [src/examples/demo.py:194-257]()

### Error Handling and Recovery

The system implements comprehensive error handling:

- **Initialization Failures:** Graceful degradation if GPU workers fail to start
- **Task Timeouts:** Automatic cleanup of expired tasks
- **Queue Overflow:** Backpressure when task queue is full
- **Worker Crashes:** Isolated worker failures don't affect other processes

**Sources:** [src/examples/demo.py:349-355](), [src/examples/demo.py:239-242](), [src/examples/demo.py:251-253]()

## Monitoring and Management

### System Status Monitoring

The `get_queue_status()` method provides real-time system metrics:

```python
status = {
    'task_queue_size': self.task_queue.qsize(),
    'result_queue_size': self.result_queue.qsize(), 
    'pending_tasks': len(self.pending_tasks),
    'active_workers': len(self.worker_processes)
}
```

**Sources:** [src/examples/demo.py:259-266](), [src/examples/demo.py:399-412]()

### Graceful Shutdown

The system implements proper cleanup through:

1. **Signal Handlers:** `SIGINT` and `SIGTERM` trigger graceful shutdown
2. **Worker Termination:** `stop()` method sends poison pills to workers
3. **Resource Cleanup:** `atexit` handlers ensure cleanup on unexpected termination

**Sources:** [src/examples/demo.py:514-537](), [src/examples/demo.py:268-286]()

### Performance Considerations

- **Memory Management:** Each worker loads a separate model instance on its designated GPU
- **Concurrency Control:** Gradio concurrency limited to `NUM_GPUS_TO_USE` 
- **Process Isolation:** Worker crashes don't affect the main web interface
- **Queue Tuning:** `TASK_QUEUE_SIZE` balances memory usage vs throughput

**Sources:** [src/examples/demo.py:78-88](), [src/examples/demo.py:509](), [src/examples/demo.py:25-27]()

---

# Page: Development and Legal

# Development and Legal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This section covers the legal framework governing the Qwen-Image project and guidelines for developers working with or contributing to the codebase. It provides essential information about licensing terms, usage rights, contribution requirements, and project resources. For technical implementation details, see [Core Usage](#2). For platform-specific deployment considerations, see [Platform Integration](#5).

## Legal Framework

The Qwen-Image project operates under the Apache License 2.0, providing a permissive open-source framework that enables both commercial and non-commercial use while establishing clear terms for distribution and contribution.

### License Structure

```mermaid
graph TB
    subgraph "Apache License 2.0 Framework"
        A["Copyright Owner: Alibaba Cloud"]
        B["License Grant"]
        C["Patent Protection"]
        D["Redistribution Terms"]
    end
    
    subgraph "Granted Rights"
        E["reproduce"]
        F["prepare Derivative Works"]
        G["publicly display"]
        H["publicly perform"]
        I["sublicense"]
        J["distribute"]
    end
    
    subgraph "Obligations"
        K["include License copy"]
        L["mark modified files"]
        M["retain attribution notices"]
        N["include NOTICE file content"]
    end
    
    subgraph "Protections"
        O["Patent License Grant"]
        P["Trademark Restrictions"]
        Q["Warranty Disclaimer"]
        R["Liability Limitation"]
    end
    
    A --> B
    B --> E
    B --> F
    B --> G
    B --> H
    B --> I
    B --> J
    
    D --> K
    D --> L
    D --> M
    D --> N
    
    C --> O
    B --> P
    B --> Q
    B --> R
```

**Sources:** [LICENSE:1-202]()

### Key License Terms

The Apache License 2.0 provides the following framework for the Qwen-Image project:

| License Component | Scope | Requirements |
|------------------|--------|--------------|
| Copyright Grant | Perpetual, worldwide, royalty-free | Include license copy with distributions |
| Patent Grant | Protection from patent litigation | Automatic termination if patent litigation initiated |
| Redistribution | Source and binary forms permitted | Mark modifications, retain attribution |
| Derivative Works | Modifications and extensions allowed | Must comply with original license terms |
| Commercial Use | Permitted without restrictions | Follow redistribution requirements |

**Sources:** [LICENSE:67-177]()

## Development Guidelines

### Contribution Framework

The license establishes a clear framework for contributions to the Qwen-Image project:

```mermaid
flowchart TD
    A["Developer Contribution"] --> B{"Explicit Statement?"}
    B -->|No| C["Default: Apache License 2.0"]
    B -->|Yes| D["Custom Terms Apply"]
    
    C --> E["Contribution Submission"]
    D --> F["Separate License Agreement"]
    
    E --> G["Licensor Review"]
    F --> G
    
    G --> H["Incorporation Decision"]
    
    H --> I["Work Integration"]
    I --> J["Copyright Assignment"]
    J --> K["Alibaba Cloud Copyright"]
    
    subgraph "Contribution Types"
        L["original version"]
        M["modifications"]
        N["additions"]
        O["Derivative Works"]
    end
    
    E --> L
    E --> M
    E --> N
    E --> O
```

**Sources:** [LICENSE:131-137]()

### Attribution Requirements

When distributing the Work or Derivative Works, developers must comply with specific attribution requirements:

#### Required Elements

1. **License Copy**: Include complete Apache License 2.0 text
2. **Modification Notices**: Mark changed files with prominent notices
3. **Attribution Retention**: Preserve copyright, patent, trademark notices
4. **NOTICE File**: Include attribution notices if present in original distribution

#### File Modification Protocol

```mermaid
graph LR
    A["Source File"] --> B["Modification Process"]
    B --> C["Add Change Notice"]
    C --> D["Update File Header"]
    D --> E["Retain Original Attribution"]
    E --> F["Modified File"]
    
    subgraph "Required Notice Elements"
        G["Modification Date"]
        H["Modifier Identity"]
        I["Change Description"]
        J["Original Copyright"]
    end
    
    C --> G
    C --> H
    C --> I
    D --> J
```

**Sources:** [LICENSE:95-122]()

## Intellectual Property Framework

### Patent License Structure

The Apache License 2.0 includes specific patent protections that affect development and deployment:

```mermaid
graph TB
    subgraph "Patent License Grant"
        A["Each Contributor"]
        B["Patent Claims"]
        C["Contribution Coverage"]
    end
    
    subgraph "License Terms"
        D["perpetual"]
        E["worldwide"]
        F["non-exclusive"]
        G["no-charge"]
        H["royalty-free"]
        I["irrevocable"]
    end
    
    subgraph "Termination Conditions"
        J["Patent Litigation"]
        K["Direct Infringement Claims"]
        L["Contributory Infringement Claims"]
        M["Cross-claims/Counterclaims"]
    end
    
    subgraph "Scope Limitations"
        N["Contribution-specific Claims"]
        O["Necessarily Infringed"]
        P["Combination Requirements"]
    end
    
    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
    A --> I
    
    J --> K
    J --> L
    J --> M
    
    B --> N
    B --> O
    B --> P
```

**Sources:** [LICENSE:74-88]()

### Trademark Restrictions

The license explicitly limits trademark usage:

| Permitted Use | Restricted Use |
|---------------|----------------|
| Describing origin of Work | Trade names as product identifiers |
| Reproducing NOTICE file content | Service marks for derived products |
| Reasonable and customary attribution | Product names without authorization |

**Sources:** [LICENSE:139-142]()

## Risk Management and Liability

### Warranty Disclaimer Framework

The Apache License 2.0 establishes an "AS IS" distribution model with comprehensive warranty disclaimers:

```mermaid
flowchart TD
    A["Work Distribution"] --> B["AS IS BASIS"]
    B --> C["No Warranties"]
    
    subgraph "Disclaimed Warranties"
        D["TITLE"]
        E["NON-INFRINGEMENT"]  
        F["MERCHANTABILITY"]
        G["FITNESS FOR PARTICULAR PURPOSE"]
    end
    
    subgraph "Liability Limitations"
        H["Direct Damages"]
        I["Indirect Damages"]
        J["Special Damages"]
        K["Incidental Damages"]
        L["Consequential Damages"]
    end
    
    subgraph "Excluded Damages"
        M["Loss of Goodwill"]
        N["Work Stoppage"]
        O["Computer Failure"]
        P["Commercial Losses"]
    end
    
    C --> D
    C --> E
    C --> F
    C --> G
    
    B --> H
    B --> I
    B --> J
    B --> K
    B --> L
    
    L --> M
    L --> N
    L --> O
    L --> P
```

**Sources:** [LICENSE:144-165]()

### Developer Responsibility Matrix

| Responsibility Area | Developer Obligation | License Protection |
|-------------------|---------------------|-------------------|
| Appropriateness Assessment | Determine suitability for use case | No fitness warranty |
| Risk Assumption | Accept all usage risks | Liability limitation |
| Redistribution Compliance | Follow license terms | Copyright protection |
| Modification Tracking | Document changes made | Attribution requirements |
| Patent Compliance | Respect patent terms | Patent license grant |

**Sources:** [LICENSE:144-175]()

## Project Governance

### Copyright Structure

The Qwen-Image project maintains a clear copyright hierarchy:

```mermaid
graph TD
    A["Copyright 2024 Alibaba Cloud"] --> B["Primary Rights Holder"]
    B --> C["License Grant Authority"]
    C --> D["Apache License 2.0"]
    
    subgraph "Contributor Rights"
        E["Contribution Submission"]
        F["Copyright Assignment"]
        G["Inclusion Authorization"]
    end
    
    subgraph "Distribution Chain"
        H["Original Work"]
        I["Derivative Works"]
        J["Modified Versions"]
        K["Redistributed Copies"]
    end
    
    D --> E
    E --> F
    F --> G
    
    B --> H
    H --> I
    I --> J
    J --> K
```

**Sources:** [LICENSE:190-191]()

### Additional Liability Framework

Developers may optionally provide additional services while redistributing the Work:

| Optional Service | Responsibility | Indemnification Requirement |
|-----------------|----------------|----------------------------|
| Support Services | Individual basis only | Must indemnify Contributors |
| Warranty Provision | Personal responsibility | Hold Contributors harmless |
| Indemnity Services | Sole developer liability | Defend against claims |
| Additional Obligations | Cannot bind other Contributors | Accept all related liability |

**Sources:** [LICENSE:166-175]()

This legal framework provides a robust foundation for collaborative development while protecting both contributors and users of the Qwen-Image system. Developers should ensure compliance with all license terms when working with or distributing the codebase.

---

# Page: License and Usage Rights

# License and Usage Rights

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This document provides a comprehensive explanation of the licensing terms, permissions, and obligations that govern the use, modification, and distribution of the Qwen-Image project. It covers the Apache License 2.0 terms as they apply to all components of the system, including the core model interface, deployment scripts, and documentation.

For information about project resources and documentation assets, see [Project Resources](#8.2).

## License Overview

The Qwen-Image project is released under the **Apache License 2.0**, with copyright held by Alibaba Cloud (2024). This license provides broad permissions for both commercial and non-commercial use while establishing clear obligations for users and contributors.

### Copyright and License Declaration

The project is governed by the standard Apache License 2.0 terms as specified in [LICENSE:190-201](). The copyright notice explicitly states:

```
Copyright 2024 Alibaba Cloud
Licensed under the Apache License, Version 2.0
```

**License Scope Across System Components**

```mermaid
graph TB
    subgraph "Apache License 2.0 Coverage"
        A["LICENSE file"] --> B["All Source Code"]
        A --> C["Documentation"]
        A --> D["Configuration Files"]
        A --> E["Examples and Tutorials"]
    end
    
    subgraph "Core Components"
        F["DiffusionPipeline Interface"]
        G["Multi-GPU Server Scripts"]
        H["Prompt Enhancement Tools"]
        I["Web Interface Components"]
    end
    
    subgraph "Supporting Materials"
        J["README.md Documentation"]
        K["Requirements Files"]
        L["Demo Scripts"]
        M["API Integration Code"]
    end
    
    B --> F
    B --> G
    B --> H
    B --> I
    
    C --> J
    D --> K
    E --> L
    E --> M
    
    style A fill:#f9f9f9
    style B fill:#e8f4f8
    style C fill:#f0f8e8
    style D fill:#f8f0e8
```

Sources: [LICENSE:1-202]()

## Key Permissions and Rights

The Apache License 2.0 grants users extensive rights as defined in [LICENSE:67-72]() and [LICENSE:74-88]().

### Copyright License Grants

Users receive a **perpetual, worldwide, non-exclusive, no-charge, royalty-free, irrevocable** license to:

| Permission | Description | Code Application |
|------------|-------------|------------------|
| **Reproduce** | Copy the software and documentation | Clone repository, copy files |
| **Prepare Derivative Works** | Create modified versions | Extend `DiffusionPipeline`, customize web interface |
| **Publicly Display** | Show the work publicly | Deploy web demos, showcase results |
| **Publicly Perform** | Execute the software publicly | Run image generation services |
| **Sublicense** | Grant rights to others | Include in larger projects |
| **Distribute** | Share original or modified versions | Package with applications |

### Patent License Grants

The license includes patent protection as specified in [LICENSE:74-88](), granting rights to:
- Make, use, and sell implementations
- Import and transfer the work
- Protection against patent litigation (with termination clauses)

**Usage Rights and Obligations Flow**

```mermaid
flowchart LR
    subgraph "User Actions"
        A["download_qwen_image"]
        B["import_diffusion_pipeline"]
        C["modify_source_code"]
        D["deploy_commercial_service"]
    end
    
    subgraph "License Requirements"
        E["include_license_copy"]
        F["retain_copyright_notices"]
        G["document_modifications"]
        H["include_notice_file"]
    end
    
    subgraph "Permitted Outcomes"
        I["commercial_usage"]
        J["derivative_works"]
        K["public_deployment"]
        L["redistribution"]
    end
    
    A --> E
    B --> F
    C --> G
    D --> H
    
    E --> I
    F --> J
    G --> K
    H --> L
    
    style A fill:#e8f4f8
    style E fill:#f8e8e8
    style I fill:#e8f8e8
```

Sources: [LICENSE:67-72](), [LICENSE:74-88]()

## Obligations and Restrictions

### Redistribution Requirements

When redistributing the work or derivative works, users must comply with the conditions outlined in [LICENSE:90-129]():

#### Required Actions

1. **License Inclusion**: Provide a copy of the Apache License 2.0 to all recipients [LICENSE:95-96]()
2. **Modification Notices**: Mark modified files with prominent change notices [LICENSE:98-99]()
3. **Attribution Preservation**: Retain all copyright, patent, trademark, and attribution notices [LICENSE:101-105]()
4. **NOTICE File Handling**: Include attribution notices from any NOTICE file in derivative works [LICENSE:107-122]()

#### File Modification Example

When modifying files like the multi-GPU server or prompt enhancement tools, you must:

```
# Add prominent notice to modified files
# Modified by [Your Name/Organization] on [Date]
# Changes: [Description of modifications]
```

### Trademark Restrictions

The license explicitly **does not grant permission** to use Alibaba Cloud's trade names, trademarks, service marks, or product names, except for:
- Reasonable and customary use in describing the work's origin [LICENSE:139-142]()
- Reproducing NOTICE file content [LICENSE:141-142]()

### Contribution Terms

Any contributions submitted to the project are automatically licensed under the same Apache License 2.0 terms [LICENSE:131-137](), unless explicitly stated otherwise.

Sources: [LICENSE:90-142]()

## Warranty and Liability Disclaimers

### "AS IS" Basis

The software is provided **"AS IS"** without warranties of any kind [LICENSE:144-152]():

- No warranties of title, non-infringement, merchantability, or fitness for purpose
- Users assume all risks associated with usage
- Responsibility for determining appropriateness of use lies with the user

### Limitation of Liability

Contributors have limited liability as specified in [LICENSE:154-164](). They are not liable for:
- Direct, indirect, special, incidental, or consequential damages
- Loss of goodwill, work stoppage, computer failure, or commercial losses
- Any damages arising from use or inability to use the work

### Accepting Additional Liability

Users may offer additional support, warranty, or liability obligations when redistributing, but must:
- Act on their own behalf and responsibility [LICENSE:170-171]()
- Indemnify and hold harmless all contributors [LICENSE:172-175]()

Sources: [LICENSE:144-175]()

## Practical Implications for Common Use Cases

### Commercial Deployment Scenarios

The Apache License 2.0 enables various commercial applications:

**Commercial Use Case Compliance Matrix**

| Use Case | Required Actions | Code Components Affected |
|----------|------------------|--------------------------|
| **SaaS Deployment** | Include license notice in service | Multi-GPU server, web interface |
| **API Integration** | Retain copyright notices in source | `DiffusionPipeline`, prompt enhancement |
| **Custom Modifications** | Document changes, include license | Any modified Python files |
| **Redistribution** | Provide license copy to recipients | Entire codebase |
| **Embedding in Products** | Include attribution in documentation | All integrated components |

### Open Source Project Integration

When incorporating Qwen-Image into other open source projects:

1. **License Compatibility**: Apache 2.0 is compatible with most other open source licenses
2. **Attribution Requirements**: Maintain copyright notices and license references
3. **Contribution Flow**: Contributions flow back under Apache 2.0 terms

### Enterprise Usage Considerations

For enterprise deployments:

- **Legal Review**: Standard Apache 2.0 terms are well-understood by enterprise legal teams
- **Patent Protection**: Built-in patent license provides additional protection
- **Commercial Flexibility**: No restrictions on commercial use or revenue generation
- **Modification Rights**: Full freedom to customize for enterprise requirements

**Enterprise Integration License Flow**

```mermaid
graph TB
    subgraph "Enterprise Environment"
        A["internal_ai_platform"]
        B["commercial_service"]
        C["customer_deployments"]
    end
    
    subgraph "Qwen-Image Components"
        D["qwen_diffusion_pipeline"]
        E["multi_gpu_server_py"]
        F["prompt_enhancement_tools"]
        G["gradio_web_interface"]
    end
    
    subgraph "License Compliance"
        H["include_apache_license"]
        I["retain_copyright_notices"]
        J["document_modifications"]
        K["provide_attribution"]
    end
    
    A --> D
    A --> E
    B --> F
    C --> G
    
    D --> H
    E --> I
    F --> J
    G --> K
    
    style A fill:#f0f8e8
    style D fill:#e8f4f8
    style H fill:#f8e8e8
```

Sources: [LICENSE:67-72](), [LICENSE:90-129]()

## Summary

The Apache License 2.0 provides a robust legal framework that enables:

- **Unrestricted commercial and non-commercial use** of all Qwen-Image components
- **Freedom to modify and distribute** derivative works
- **Patent protection** for users and contributors
- **Clear obligations** that are industry-standard and well-understood
- **Enterprise-friendly terms** with minimal compliance burden

Users must ensure compliance with attribution requirements, license inclusion, and modification documentation when redistributing or creating derivative works.

Sources: [LICENSE:1-202]()

---

# Page: Project Resources

# Project Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document covers the visual assets, logos, and documentation resources available in the Qwen-Image project. These resources include brand elements, documentation images, and other visual materials used throughout the project ecosystem.

For information about software licenses and legal framework, see [License and Usage Rights](#8.1). For examples and tutorials, see [Examples and Tutorials](#7).

## Asset Categories

The Qwen-Image project maintains several categories of visual resources organized within the `assets/` directory structure.

### Logo Assets

#### Primary Logo
The main project logo is available as a scalable vector graphic in [assets/logo.svg:1-1]().

**Specifications:**
- **Format**: SVG (Scalable Vector Graphics)
- **Dimensions**: 4323 × 1132 pixels
- **File Size**: ~836KB (with embedded image data)
- **Color Depth**: Full color with embedded PNG data
- **Usage**: Primary brand identity, documentation headers, presentations

The logo contains embedded image data in base64 format and is optimized for both digital and print applications.

```mermaid
graph TB
    subgraph "Logo Assets"
        LogoSVG["assets/logo.svg"]
        LogoSpecs["4323×1132 SVG"]
        EmbeddedData["Base64 Embedded PNG"]
    end
    
    subgraph "Usage Contexts"
        Documentation["Documentation Headers"]
        Presentations["Presentations"]
        WebInterface["Web Interfaces"]
        Print["Print Materials"]
    end
    
    LogoSVG --> LogoSpecs
    LogoSVG --> EmbeddedData
    LogoSVG --> Documentation
    LogoSVG --> Presentations
    LogoSVG --> WebInterface
    LogoSVG --> Print
```

**Sources:** [assets/logo.svg:1-1]()

### Documentation Images

#### Chinese README Banner
A specialized image asset for Chinese language documentation is available in [assets/readme_cn.png:1-1]().

**Specifications:**
- **Format**: PNG (Portable Network Graphics)
- **Purpose**: Chinese language README and documentation
- **Usage Context**: Localized documentation, Chinese platform integrations

This asset supports the project's multi-language documentation strategy, particularly for Chinese-speaking users and platforms.

**Sources:** [assets/readme_cn.png:1-1]()

## Asset Organization Structure

The project follows a systematic approach to organizing visual resources:

```mermaid
graph TD
    AssetRoot["assets/"]
    
    subgraph "Brand Identity"
        Logo["logo.svg"]
        LogoVariants["Logo Variations"]
    end
    
    subgraph "Documentation"
        ReadmeCN["readme_cn.png"]
        DocImages["Documentation Images"]
    end
    
    subgraph "Platform Specific"
        ChineseAssets["Chinese Localization"]
        IntlAssets["International Assets"]
    end
    
    AssetRoot --> Logo
    AssetRoot --> ReadmeCN
    Logo --> LogoVariants
    ReadmeCN --> DocImages
    Logo --> IntlAssets
    ReadmeCN --> ChineseAssets
```

**Sources:** [assets/logo.svg:1-1](), [assets/readme_cn.png:1-1]()

## File Format Specifications

### Vector Graphics
- **Primary Format**: SVG for scalability across different output sizes
- **Embedded Content**: Base64-encoded raster data for complex imagery
- **Compatibility**: Standard web browsers, design software, documentation systems

### Raster Graphics
- **Format**: PNG for documentation images requiring transparency or photographic content
- **Optimization**: Balanced between file size and visual quality
- **Color Profile**: RGB color space for digital applications

```mermaid
graph LR
    subgraph "File Formats"
        SVG["SVG Files"]
        PNG["PNG Files"]
    end
    
    subgraph "Characteristics"
        Scalable["Scalable Vector"]
        Embedded["Embedded Data"]
        Transparent["Transparency Support"]
        Compressed["Lossless Compression"]
    end
    
    subgraph "Use Cases"
        Branding["Brand Identity"]
        Documentation["Documentation"]
        WebDisplay["Web Display"]
        PrintOutput["Print Output"]
    end
    
    SVG --> Scalable
    SVG --> Embedded
    PNG --> Transparent
    PNG --> Compressed
    
    Scalable --> Branding
    Scalable --> PrintOutput
    Transparent --> Documentation
    Compressed --> WebDisplay
```

**Sources:** [assets/logo.svg:1-1](), [assets/readme_cn.png:1-1]()

## Integration with Project Ecosystem

### Platform Usage
The visual assets support the project's presence across multiple platforms:

- **Hugging Face**: Logo display in model cards and repository headers
- **ModelScope**: Chinese documentation images for localized content
- **GitHub**: Repository branding and README enhancement
- **Community Platforms**: Consistent brand identity across WaveSpeedAI, LiblibAI

### Documentation System Integration
Assets are referenced throughout the documentation ecosystem:

```mermaid
graph TB
    subgraph "Asset Sources"
        AssetDir["assets/ Directory"]
        LogoFile["logo.svg"]
        ReadmeImg["readme_cn.png"]
    end
    
    subgraph "Documentation Targets"
        GitHubREADME["GitHub README"]
        HuggingFace["Hugging Face Cards"]
        ModelScope["ModelScope Pages"]
        WikiPages["Wiki Documentation"]
    end
    
    subgraph "Platform Integration"
        ChinesePlatforms["Chinese Platforms"]
        InternationalPlatforms["International Platforms"]
        DeveloperDocs["Developer Documentation"]
    end
    
    LogoFile --> GitHubREADME
    LogoFile --> HuggingFace
    LogoFile --> InternationalPlatforms
    LogoFile --> DeveloperDocs
    
    ReadmeImg --> ModelScope
    ReadmeImg --> ChinesePlatforms
    ReadmeImg --> WikiPages
    
    AssetDir --> LogoFile
    AssetDir --> ReadmeImg
```

**Sources:** [assets/logo.svg:1-1](), [assets/readme_cn.png:1-1]()

## Technical Implementation

### File Access Patterns
Visual assets are typically accessed through:
- Direct file path references in documentation
- Relative imports in web interfaces  
- Absolute URLs in external platform integrations

### Optimization Considerations
- **SVG files**: Optimized for web delivery while maintaining scalability
- **PNG files**: Compressed for efficient loading in documentation contexts
- **Base64 embedding**: Used within SVG for complex image components

The asset organization supports both local development workflows and deployment to various hosting platforms while maintaining consistent brand presentation across all project touchpoints.

**Sources:** [assets/logo.svg:1-1](), [assets/readme_cn.png:1-1]()