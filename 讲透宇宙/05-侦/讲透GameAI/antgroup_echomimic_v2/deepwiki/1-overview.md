<!-- source: DeepWiki mcp.deepwiki.com · repo antgroup/echomimic_v2 · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- configs/prompts/infer_acc.yaml

</details>



This document provides an introduction to EchoMimicV2, an audio-driven animation system for generating semi-body human animations. This overview explains the system's purpose, key components, and high-level functionality to help users understand what EchoMimicV2 does and how it works.

For detailed installation instructions, see [Installation and Setup](#2). For usage guides, see [Usage Guide](#4).

## What is EchoMimicV2?

EchoMimicV2 is an advanced AI system developed by Ant Group that generates realistic semi-body (upper body) human animations synchronized with audio input. It builds upon EchoMimicV1, which focused on portrait animations, by extending capabilities to include semi-body animations with improved motion quality and expressiveness.

The system takes three main inputs:
- A reference image (the person to animate)
- An audio file (speech that drives the animation)
- Pose data (guiding the movement patterns)

From these inputs, EchoMimicV2 produces a video where the person from the reference image appears to be speaking the audio with natural body movements.

## System Architecture

### High-Level Architecture

```mermaid
graph TD
    subgraph "Input"
        A["Reference Image"] --> D
        B["Audio File"] --> E
        C["Pose Data/Video"] --> F
    end
    
    subgraph "Processing"
        D["Image Processing"]
        E["Audio Processing"]
        F["Pose Extraction"]
        G["EchoMimicV2Pipeline"]
        
        D --> G
        E --> G
        F --> G
    end
    
    subgraph "Models"
        H["VAE"]
        I["Reference UNet"]
        J["Denoising UNet"]
        K["Motion Module"]
        L["Pose Encoder"]
        M["Audio Processor (Whisper)"]
        
        H --> G
        I --> G
        J --> G
        K --> J
        L --> G
        M --> G
    end
    
    subgraph "Output"
        G --> N["Generated Animation"]
    end
```

Sources: [README.md:11-41]()

### Core Components

```mermaid
graph TD
    A["EchoMimicV2Pipeline"] --> B["VAE"]
    A --> C["Reference UNet"]
    A --> D["Denoising UNet"]
    A --> E["Pose Encoder"]
    A --> F["Audio Processor"]
    
    subgraph "UNet Architecture"
        C --> G["UNet2DConditionModel"]
        D --> G
        
        G --> H["Down Blocks"]
        G --> I["Mid Block"]
        G --> J["Up Blocks"]
        
        H --> K["CrossAttnDownBlock2D"]
        H --> L["DownBlock2D"]
        
        I --> M["UNetMidBlock2DCrossAttn"]
        
        J --> N["CrossAttnUpBlock2D"]
        J --> O["UpBlock2D"]
    end
    
    D --> P["Motion Module"]
```

Sources: [configs/prompts/infer_acc.yaml:5-9]()

## Inference Pipeline

The following sequence diagram illustrates how EchoMimicV2 processes inputs to generate animations:

```mermaid
sequenceDiagram
    participant User
    participant Script as infer_acc.py
    participant Pipeline as EchoMimicV2Pipeline
    participant VAE
    participant RefUNet as Reference UNet
    participant Audio as Audio Processor
    participant Pose as Pose Encoder
    participant DenoiseUNet as Denoising UNet
    
    User->>Script: Run with config
    Script->>Script: Load models
    Script->>Script: Prepare test case
    
    Script->>Pipeline: Call with ref_image, audio, pose
    
    Pipeline->>VAE: Encode reference image
    VAE-->>Pipeline: Latent representation
    
    Pipeline->>RefUNet: Process with reference image (t=0)
    RefUNet-->>Pipeline: Store attention weights
    
    Pipeline->>Audio: Extract audio features
    Audio-->>Pipeline: Audio conditioning features
    
    Pipeline->>Pose: Encode pose data
    Pose-->>Pipeline: Pose features
    
    Pipeline->>Pipeline: Initialize noise
    
    loop For each timestep
        Pipeline->>Pipeline: Select context frames
        Pipeline->>DenoiseUNet: Predict noise with conditions
        DenoiseUNet-->>Pipeline: Noise prediction
        Pipeline->>Pipeline: Update latents with scheduler
    end
    
    Pipeline->>VAE: Decode final latents
    VAE-->>Pipeline: Output frames
    
    Pipeline-->>Script: Return video frames
    Script->>Script: Save video with audio
    Script-->>User: Final animation
```

Sources: [README.md:219-223]()

## Key Features

1. **Audio-driven animation**: Generates realistic movements synchronized with speech
2. **Reference image preservation**: Maintains the identity and appearance of the person in the reference image
3. **Pose-guided synthesis**: Uses pose data to guide natural movements
4. **Multi-language support**: Works with both English and Mandarin Chinese audio inputs
5. **Accelerated inference**: Offers standard and accelerated inference options (up to 9x speedup)

## Usage Options

EchoMimicV2 provides three main entry points:

| Entry Point | File | Description | Usage |
|-------------|------|-------------|-------|
| Gradio UI | `app.py` | Web interface for interactive use | `python app.py` |
| Standard Inference | `infer.py` | Command-line inference | `python infer.py --config='./configs/prompts/infer.yaml'` |
| Accelerated Inference | `infer_acc.py` | Faster inference (9x speedup) | `python infer_acc.py --config='./configs/prompts/infer_acc.yaml'` |

Sources: [README.md:214-226]()

## Required Models

EchoMimicV2 uses several pretrained models:

```
./pretrained_weights/
├── denoising_unet.pth        # Main diffusion model
├── reference_unet.pth        # Reference image processing
├── motion_module.pth         # Motion enhancement
├── pose_encoder.pth          # Pose encoding
├── sd-vae-ft-mse             # VAE for image encoding/decoding
│   └── ...
└── audio_processor
    └── tiny.pt               # Whisper model for audio processing
```

Sources: [README.md:196-212]()

## System Requirements

- CUDA >= 11.7
- Python 3.8/3.10/3.11
- Compatible GPUs: A100 (80G) / RTX4090D (24G) / V100 (16G)
- Various Python dependencies (PyTorch, xformers, etc.)

Sources: [README.md:162-164]()

## Further Reading

- For pipeline component details, see [Pipeline Components](#3.1)
- For UNet model architecture, see [UNet Models](#3.2)
- For pose detection and processing, see [Pose Detection and Processing](#3.3)
- For audio processing details, see [Audio Processing](#3.5)
- For information about the EMTD dataset used for training, see [EMTD Dataset](#6)

---

