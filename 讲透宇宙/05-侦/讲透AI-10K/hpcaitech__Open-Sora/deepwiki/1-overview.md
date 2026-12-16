<!-- source: DeepWiki mcp.deepwiki.com · repo hpcaitech/Open-Sora · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/report_03.md](docs/report_03.md)
- [gradio/app.py](gradio/app.py)

</details>



Open-Sora is an open-source video generation system designed to democratize efficient high-quality video production. This document provides a comprehensive technical overview of the Open-Sora architecture, its core components, and how they function together to generate videos.

For installation and setup instructions, see [Installation and Setup](#3). For usage information, see [Using Open-Sora](#4).

## Project Goals

Open-Sora aims to:

1. Efficiently produce high-quality videos from text descriptions, images, or existing videos
2. Provide accessible, open-source tools for video generation
3. Support flexible conditioning methods (text-to-video, image-to-video, video-to-video)
4. Handle various resolutions, aspect ratios, and frame lengths

Sources: [README.md:18-24]()

## Core Architecture

Open-Sora is built around a diffusion-based video generation pipeline. The system consists of three main components that work together:

1. **T5 Text Encoder**: Converts text prompts into conditioning vectors
2. **ST-DiT (Spatio-Temporal Diffusion Transformer)**: The core generative model operating in latent space
3. **Video Compression Network (VAE)**: Handles compression and decompression between pixel space and latent space

These components are orchestrated through an inference pipeline that handles user inputs, conditions the generation process, and produces the final video output.

```mermaid
flowchart TD
    User["User Input (Text/Image)"] --> |"Gradio UI or CLI"| Input["Input Processing"]
    
    subgraph "Generation Pipeline"
        Input --> TextProc["Text Processing"]
        TextProc --> T5["T5 Text Encoder"]
        T5 --> |"Text Embeddings"| STDiT
        
        Input --> |"Optional"| ImgProc["Image Processing"]
        ImgProc --> |"Reference Image"| VAEEnc["VAE Encoder"]
        VAEEnc --> |"Image Latents"| STDiT
        
        STDiT["ST-DiT \n(Spatio-Temporal Diffusion Transformer)"] --> |"Generated Latents"| VAEDec["VAE Decoder"]
        VAEDec --> Output["Generated Video"]
    end
    
    subgraph "Conditioning"
        ResAspect["Resolution & Aspect Ratio"]
        VideoLen["Video Length & FPS"]
        MotionStr["Motion Strength"]
        AesScore["Aesthetic Score"]
        CamMotion["Camera Motion"]
    end
    
    ResAspect & VideoLen & MotionStr & AesScore & CamMotion --> STDiT
```

Sources: [README.md:18-54](), [gradio/app.py:219-489]()

## Generation Capabilities

Open-Sora supports multiple generation modes:

| Generation Mode | Input | Output | Description |
| --- | --- | --- | --- |
| Text-to-Video | Text prompt | Video | Generates videos from textual descriptions |
| Image-to-Video | Image + text | Video | Extends still images into videos |
| Video-to-Video | Video + text | Modified video | Modifies existing videos based on text prompts |
| Text-to-Image | Text prompt | Image | Generates still images (special case with 1 frame) |

The system handles various resolutions (from 144p to 720p), aspect ratios, and video lengths (from single frame images to 16-second videos) as shown in this capability matrix:

| Resolution | Image | 2s | 4s | 8s | 16s |
| --- | --- | --- | --- | --- | --- |
| 240p | ✅ | ✅ | ✅ | ✅ | ✅ |
| 360p | ✅ | ✅ | ✅ | ✅ | ✅ |
| 480p | ✅ | ✅ | ✅ | ✅ | 🆗 |
| 720p | ✅ | ✅ | ✅ | 🆗 | 🆗 |

(✅ = fully supported, 🆗 = inference possible but may require multiple GPUs)

Sources: [docs/report_03.md:10-19]()

## Core Components

### 1. Video Compression Network (VAE)

The Video Compression Network is a hierarchical Variational Autoencoder that compresses videos in both spatial and temporal dimensions:

```mermaid
flowchart LR
    Video["Input Video"] --> SpatialVAE["2D VAE \n(8x8 Spatial Compression)"]
    SpatialVAE --> TemporalVAE["3D VAE \n(4x Temporal Compression)"]
    TemporalVAE --> Latent["Latent Representation"]
    
    Latent --> STDiT["ST-DiT Model"]
    STDiT --> OutLatent["Output Latents"]
    
    OutLatent --> TempDec["3D VAE Decoder"]
    TempDec --> SpatialDec["2D VAE Decoder"]
    SpatialDec --> OutVideo["Output Video"]
```

This component:
- First compresses in spatial dimensions by 8x8 using a 2D VAE (~83M parameters)
- Then compresses in temporal dimension by 4x using a 3D VAE (~300M parameters)
- Total parameters: ~384M
- Allows efficient processing of longer videos by reducing memory requirements

Sources: [docs/report_03.md:31-47]()

### 2. Spatio-Temporal Diffusion Transformer (ST-DiT)

The Spatio-Temporal Diffusion Transformer is the core generative component of Open-Sora:

```mermaid
flowchart TD
    Input["Input Latent"] --> STDiT["ST-DiT Model"]
    
    subgraph "ST-DiT Architecture"
        SpatialAtt["Spatial Attention Blocks"]
        TemporalAtt["Temporal Attention Blocks"]
        FFN["Feed-Forward Networks"]
        QKNorm["QK-normalization with RMSNorm"]
        AdaIN["AdaIN + LayerNorm"]
    end
    
    subgraph "Conditioning Methods"
        TextCond["Text Conditioning"]
        ImageCond["Image Conditioning"]
        VideoCond["Video Conditioning"]
        MaskStrategy["Masking Strategies"]
        ResAspect["Resolution & Aspect"]
        FpsCond["FPS Conditioning"]
        MotionScore["Motion Score"]
        AestheticScore["Aesthetic Score"]
    end
    
    STDiT --> Output["Output Latent"]
    
    TextCond & ImageCond & VideoCond & MaskStrategy & ResAspect & FpsCond & MotionScore & AestheticScore --> STDiT
```

Key features:
- Alternating spatial and temporal attention blocks
- Classifier-free guidance for text conditioning
- Support for conditional generation (image-to-video, video-to-video)
- QK-normalization for training stability
- Masking strategies for conditioning on specific frames

Sources: [docs/report_03.md:56-83]()

### 3. T5 Text Encoder

The T5 Text Encoder processes text prompts into embeddings that condition the ST-DiT model:

- Converts natural language descriptions into vector representations
- Supports extended token length (200 tokens)
- Text preprocessing to handle special characters and formatting
- Integrated with classifier-free guidance mechanism

Sources: [gradio/app.py:107-108](), [gradio/app.py:382-383]()

## Inference Pipeline

The Open-Sora inference pipeline consists of the following steps:

```mermaid
sequenceDiagram
    participant User
    participant Preprocessing as "Input Preprocessing"
    participant T5 as "T5 Text Encoder"
    participant STDiT as "ST-DiT Model"
    participant VAE as "Video Compression Network"
    participant Postprocessing as "Output Processing"
    
    User->>Preprocessing: Text Prompt or Image
    Preprocessing->>Preprocessing: Parse Resolution, Aspect Ratio, Length
    Preprocessing->>Preprocessing: Prepare Mask Strategy
    Preprocessing->>T5: Process Text
    T5->>STDiT: Text Embeddings
    
    alt Image-to-Video
        Preprocessing->>VAE: Encode Reference Image
        VAE->>STDiT: Image Latents
    end
    
    Preprocessing->>STDiT: Resolution & Video Info
    Preprocessing->>STDiT: Optional: Motion/Aesthetic Score
    
    STDiT->>STDiT: Initialize Latents
    STDiT->>STDiT: Diffusion Sampling
    STDiT->>VAE: Generated Latents
    VAE->>Postprocessing: Decoded Video
    Postprocessing->>Postprocessing: Add Watermark
    Postprocessing->>User: Final Video
```

The inference process includes:

1. **Input Processing**: Parsing user inputs, preparing conditioning signals
2. **Text Processing**: Preprocessing text with optional refinement via OpenAI GPT
3. **Model Preparation**: Loading ST-DiT model, VAE, and T5 encoder
4. **Latent Initialization**: Creating initial noise tensor with appropriate dimensions
5. **Optional Conditioning**: Processing reference images/videos if provided
6. **Diffusion Sampling**: Iterative denoising through the ST-DiT model
7. **Decoding**: Converting latent representations to pixel space via VAE
8. **Output Formatting**: Saving the final video with optional watermark

Sources: [gradio/app.py:219-496]()

## User Interfaces

Open-Sora provides two main interfaces for users:

1. **Gradio Web Interface**: A user-friendly UI for interactive video generation
   - Text prompt input with optional OpenAI GPT refinement
   - Resolution, aspect ratio, and length controls
   - Advanced settings for motion strength, aesthetic score, etc.
   - Support for reference image uploads
   - Real-time video preview

2. **Command-Line Interface**: For batch processing and advanced usage
   - Support for configuration files
   - CSV input for batch generation
   - Fine-grained control over generation parameters

For more details on using these interfaces, see [Gradio Web Interface](#4.1) and [Command-Line Inference](#4.2).

Sources: [gradio/app.py:594-754]()

## Development Timeline

Open-Sora has evolved through multiple versions, each adding new capabilities:

| Version | Release Date | Key Features |
| --- | --- | --- |
| 1.0 | 2024.03.18 | Initial release, 2s 512x512 video generation |
| 1.1 | 2024.04.25 | Multi-resolution (144p to 720p), variable aspect ratios, 2-15s videos |
| 1.2 | 2024.06.17 | 3D-VAE, rectified flow, score conditioning |
| 1.3 | 2025.02.20 | Upgraded VAE and Transformer architecture |
| 2.0 | 2025.03.12 | 11B model with improved performance |

Sources: [README.md:41-54]()

## System Requirements

The computational requirements for Open-Sora vary based on the resolution and length of videos being generated:

| Resolution | 1x GPU | 2x GPUs | 4x GPUs | 8x GPUs |
| --- | --- | --- | --- | --- |
| 256x256 | 60s / 52.5GB | 40s / 44.3GB | 34s / 44.3GB | - |
| 768x768 | 1656s / 60.3GB | 863s / 48.3GB | 466s / 44.3GB | 276s / 44.3GB |

Generation time (in seconds) / peak GPU memory (in GB) for 50 sampling steps.

For higher resolutions and longer videos, sequence parallelism is employed to distribute the computation across multiple GPUs.

Sources: [README.md:276-282]()

---

