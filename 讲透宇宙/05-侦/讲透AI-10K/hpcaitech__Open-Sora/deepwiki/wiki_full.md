# Page: Overview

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

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/report_01.md](docs/report_01.md)
- [docs/report_02.md](docs/report_02.md)
- [docs/report_03.md](docs/report_03.md)
- [docs/zh_CN/report_v1.md](docs/zh_CN/report_v1.md)
- [gradio/app.py](gradio/app.py)

</details>



This page documents the overall system architecture of Open-Sora, an open-source video generation framework. It explains the core components, their relationships, and the data flow during both training and inference. For information about installation and usage, see [Installation and Setup](#3). For details about each specific component, see their respective pages: [Video Compression Network (VAE)](#2.1), [Spatio-Temporal Diffusion Transformer (ST-DiT)](#2.2), and [Text Encoder](#2.3).

## System Overview

Open-Sora follows a hierarchical architecture design for efficient video generation, consisting of three primary components:

1. **Text Encoder**: Transforms input text prompts into contextual embeddings that guide the generation process
2. **Spatio-Temporal Diffusion Transformer (ST-DiT)**: Core generative model that handles the diffusion process in a compressed latent space
3. **Video Compression Network (VAE)**: Hierarchical compression system that reduces dimensionality in both spatial and temporal domains

These components work together in a pipeline that enables the generation of videos from text descriptions, reference images, or partial videos.

```mermaid
flowchart TD
    subgraph "User Interface"
        Prompt["Text Prompt"]
        RefImage["Reference Image (optional)"]
        VideoParams["Video Parameters (resolution, FPS, etc.)"]
    end

    subgraph "Core Generation Pipeline"
        TextEnc["Text Encoder (T5)"]
        STDIT["ST-DiT (Spatio-Temporal Diffusion Transformer)"]
        VAE["Video Compression Network (VAE)"]
        
        Prompt --> TextEnc
        TextEnc --> STDIT
        RefImage --> |Optional Conditioning| STDIT
        VideoParams --> STDIT
        STDIT --> VAE
    end

    VAE --> Output["Generated Video"]
```

Sources: [README.md:1-346](), [gradio/app.py:83-208]()

## Hierarchical Compression with VAE

Open-Sora uses a hierarchical compression approach with a Video Compression Network (VAE) to make video generation computationally feasible.

```mermaid
flowchart LR
    subgraph "Video Compression Network"
        direction TB
        Input["Raw Video Input"] --> SpatialVAE["2D VAE (Spatial Compression)"]
        SpatialVAE --> TemporalVAE["3D VAE (Temporal Compression)"]
        TemporalVAE --> LatentSpace["Compressed Latent Space"]
        
        LatentSpace --> STDiT["ST-DiT Operates Here"]
        
        LatentSpace --> TempDec["3D VAE Decoder"]
        TempDec --> SpatialDec["2D VAE Decoder"]
        SpatialDec --> Output["Reconstructed Video"]
    end
```

The VAE consists of two main components:
- **2D VAE**: Compresses frames in the spatial dimension (8×8 downsampling)
- **3D VAE**: Further compresses in the temporal dimension (4× downsampling)

This hierarchical compression reduces the computational requirements significantly while preserving video quality. For example, a 16-frame 512×512 video is compressed to a much smaller latent representation where the diffusion process operates.

Sources: [docs/report_03.md:32-55]()

## Spatio-Temporal Diffusion Transformer (ST-DiT)

The core generative component of Open-Sora is the ST-DiT, a specialized diffusion transformer for video generation. It processes compressed latent representations and progressively denoises them to produce the final video content.

```mermaid
flowchart TD
    subgraph "ST-DiT Architecture"
        Input["Latent Input"] --> SplitSeq["Split into Spatial Frames"]
        
        subgraph "ST-DiT Block"
            direction TB
            SpatialAtt["Spatial Self-Attention"] --> TemporalAtt["Temporal Self-Attention"]
            TemporalAtt --> FFN["Feed-Forward Network"]
        end
        
        SplitSeq --> STDiTBlocks["Multiple ST-DiT Blocks"]
        STDiTBlocks --> Output["Processed Latent"]
        
        Cond["Conditioning Information"] --> STDiTBlocks
    end
    
    subgraph "Conditioning Types"
        TextCond["Text Embeddings (T5)"]
        ImgCond["Image Reference"]
        VidInfo["Video Information (resolution, aspect ratio, FPS)"]
    end
    
    TextCond & ImgCond & VidInfo --> Cond
```

Key features of ST-DiT:
- **Sequential architecture**: Alternating spatial and temporal attention blocks
- **RoPE positional embedding**: For better temporal sequence modeling
- **QK-normalization with RMSNorm**: For improved training stability
- **Dynamic input size support**: Handles variable video resolutions and lengths
- **Extended token capacity**: Supports up to 200 tokens from the T5 encoder

Sources: [docs/report_02.md:18-26]()

## Multi-Resolution Training Strategy

Open-Sora employs a multi-resolution, multi-aspect-ratio training approach to support flexibility in video generation.

```mermaid
flowchart TD
    subgraph "Multi-Resolution Training Pipeline"
        VideoData["Raw Video Data"] --> Buckets["Resolution/Aspect Ratio Buckets"]
        
        subgraph "Bucket-Based Processing"
            Res144p["144p Bucket"]
            Res240p["240p Bucket"]
            Res360p["360p Bucket"]
            Res480p["480p Bucket"]
            Res720p["720p Bucket"]
            
            KeepProb["Keep Probability by Resolution"]
        end
        
        Buckets --> Res144p & Res240p & Res360p & Res480p & Res720p
        Res144p & Res240p & Res360p & Res480p & Res720p --> KeepProb
        
        KeepProb --> ProgresTrain["Progressive Training"]
        
        subgraph "Training Stages"
            Stage1["Stage 1: Low Resolution (144p)"]
            Stage2["Stage 2: Medium Resolution (240p/480p)"]
            Stage3["Stage 3: High Resolution (480p/720p)"]
        end
        
        ProgresTrain --> Stage1 --> Stage2 --> Stage3
    end
```

The bucketing system organizes videos by:
- Resolution (144p to 720p)
- Aspect ratio (16:9, 9:16, 1:1, etc.)
- Number of frames (2s to 16s)

Each bucket has configurable properties:
- `keep_prob`: Probability of keeping the original resolution (vs. downsampling)
- `batch_size`: Batch size specific to this bucket configuration

This approach enables efficient multi-stage training while handling diverse video formats.

Sources: [docs/report_02.md:28-53]()

## Inference Pipeline

The Open-Sora inference pipeline processes user inputs through several stages to produce the final video.

```mermaid
flowchart TD
    UserInput["User Input (Text/Image)"] --> InputProc["Input Processing"]
    
    subgraph "Input Processing"
        TextPrep["Text Preprocessing"]
        RefImgPrep["Reference Image Processing (optional)"]
        ParamPrep["Parameter Preparation (resolution, aspect ratio, FPS)"]
    end
    
    InputProc --> ModelPrep["Model Preparation"]
    
    subgraph "Model Preparation"
        LoadVAE["Load VAE"]
        LoadT5["Load Text Encoder (T5)"]
        LoadSTDiT["Load ST-DiT"]
        LoadSched["Load Diffusion Scheduler"]
    end
    
    ModelPrep --> GenProc["Generation Process"]
    
    subgraph "Generation Process"
        NoiseInit["Initialize Latent Noise"]
        MaskStrat["Apply Mask Strategy (for I2V/V2V)"]
        DiffStep["Diffusion Sampling Steps"]
        LatentDec["Latent Decoding (VAE)"]
        PostProc["Post-Processing (watermark, etc.)"]
    end
    
    GenProc --> VideoOut["Output Video"]
```

The inference process includes several key stages:
1. **Input processing**: Parsing and preprocessing text prompts, reference images, and video parameters
2. **Model loading**: Initializing the VAE, Text Encoder, ST-DiT, and diffusion scheduler
3. **Generation**: 
   - Initializing latent noise
   - Applying masking strategies for conditioning (if using image/video references)
   - Performing diffusion sampling
   - Decoding latents to video frames
4. **Post-processing**: Adding watermarks, format conversion, etc.

Sources: [gradio/app.py:219-496]()

## Conditioning Methods

Open-Sora supports multiple conditioning approaches for versatile video generation:

| Conditioning Type | Description | Implementation |
|-------------------|-------------|----------------|
| Text-to-Video (T2V) | Generate videos from text descriptions | Primary text embedding via T5 encoder |
| Image-to-Video (I2V) | Extend images into videos | First frame masking strategy |
| Video-to-Video (V2V) | Modify existing videos | Multiple frame masking strategy |

The masking strategy is a key technique that enables image and video conditioning:

```mermaid
flowchart LR
    subgraph "Masking Strategies"
        direction TB
        UnCond["Text-to-Video (No Mask)"]
        ImgCond["Image-to-Video (First Frame Mask)"]
        VidCond["Video-to-Video (Multiple Frame Mask)"]
        
        Cond["Conditioning Type"] --> UnCond & ImgCond & VidCond
        
        subgraph "Mask Application"
            ZeroT["Set timestep=0 for masked frames"]
            NormalT["Normal timestep for unmasked frames"]
        end
        
        ImgCond & VidCond --> ZeroT
        UnCond --> NormalT
        
        ZeroT & NormalT --> DiffModel["ST-DiT Model"]
    end
```

During training, random masking strategies are applied to teach the model to handle partial conditioning, enabling image-to-video and video-to-video generation capabilities.

Sources: [docs/report_02.md:57-72](), [gradio/app.py:284-300]()

## Model Architecture Evolution

Open-Sora has evolved through multiple versions, each introducing architectural improvements:

| Version | Key Architectural Improvements |
|---------|--------------------------------|
| 1.0 | Basic ST-DiT with spatial-temporal alternating attention blocks |
| 1.1 | RoPE embedding, QK-normalization, dynamic input size support, extended text tokens |
| 1.2 | 3D VAE for temporal compression, rectified flow, score conditioning |
| 1.3 | Shift-window attention, unified spatial-temporal VAE |
| 2.0 | 11B parameter model with further architectural optimizations |

The architectural changes have progressively improved generation quality while maintaining computational efficiency, with a focus on supporting variable resolutions, aspect ratios, and video lengths.

Sources: [README.md:136-138]()

## Technical Implementation Details

The Open-Sora codebase organizes its architecture into several key modules:

```mermaid
flowchart TD
    subgraph "Code Organization"
        Models["Models Directory"] --> |"Contains"| VAE["VAE Implementation"] & STDIT["ST-DiT Implementation"] & TextEnc["Text Encoder"]
        
        Datasets["Datasets Directory"] --> |"Contains"| DataLoad["Data Loading"] & Bucket["Bucketing Logic"] & Preproc["Preprocessing"]
        
        Utils["Utils Directory"] --> |"Contains"| Infer["Inference Utils"] & Train["Training Utils"] & Common["Common Utils"]
        
        Scripts["Scripts Directory"] --> |"Contains"| TrainScript["Training Scripts"] & InferScript["Inference Scripts"] & EvalScript["Evaluation Scripts"]
    end
```

Key implementation components:
- **Registry system**: For building and registering models, schedulers, and datasets
- **Bucketing system**: For handling multi-resolution/aspect ratio training
- **Masking utilities**: For implementing different conditioning strategies
- **Sequence parallelism**: For efficient processing of long video sequences

The implementation supports both training workflows with distributed computation via ColossalAI and inference workflows through command-line and web interfaces.

Sources: [README.md:138-139](), [gradio/app.py:1-758]()

## System Integration

The different components are integrated through a modular architecture that allows for flexible configuration and deployment:

```mermaid
flowchart TD
    subgraph "System Integration"
        Config["Configuration System"] --> Models["Model Building"]
        Config --> Training["Training Pipeline"]
        Config --> Inference["Inference Pipeline"]
        
        subgraph "External Interfaces"
            CLI["Command Line Interface"]
            Gradio["Gradio Web Interface"]
            API["Programmatic API"]
        end
        
        CLI & Gradio & API --> Config
        
        Models --> |"Used by"| Training & Inference
        Training --> |"Produces"| Checkpoints["Model Checkpoints"]
        Checkpoints --> |"Loaded by"| Inference
        Inference --> |"Produces"| Output["Generated Videos"]
    end
```

The integration architecture enables:
- **Configurable components**: Models, schedulers, and sampling parameters can be customized
- **Multiple interfaces**: Command-line, web UI, and programmatic access
- **Checkpoint compatibility**: Models trained with different configurations can be used interchangeably
- **Progressive workflows**: Image generation → video generation → video extension

Sources: [gradio/app.py:80-141](), [README.md:140-234]()

---

# Page: Video Compression Network (VAE)

# Video Compression Network (VAE)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opensora/models/__init__.py](opensora/models/__init__.py)
- [opensora/models/vae/discriminator.py](opensora/models/vae/discriminator.py)
- [opensora/models/vae/losses.py](opensora/models/vae/losses.py)
- [opensora/models/vae/utils.py](opensora/models/vae/utils.py)

</details>



## Overview and Purpose

The Video Compression Network, implemented as a Variational Autoencoder (VAE), is a critical component in the Open-Sora video generation pipeline. It serves as an efficient bidirectional mapping between pixel space and latent space, enabling the diffusion model to operate in a compressed latent representation rather than directly on high-dimensional pixel data.

This page documents the hierarchical VAE architecture used in Open-Sora, which combines both 2D (spatial) and 3D (temporal) compression. For information about the diffusion model that operates on these latent representations, see [Spatio-Temporal Diffusion Transformer (ST-DiT)](#2.2).

Sources: [opensora/models/vae/utils.py:112-151]()

## Hierarchical VAE Architecture

Open-Sora employs a hierarchical VAE design with separate components for spatial and temporal compression:

```mermaid
flowchart LR
    subgraph "Encoding Path"
        direction LR
        VideoIn["Input Video\n(B,C,T,H,W)"] --> Spatial2D["2D VAE Encoder\n(Spatial Compression)"]
        Spatial2D --> Temporal3D["3D VAE Encoder\n(Temporal Compression)"]
        Temporal3D --> LatentRep["Latent Representation\n(Compressed)"]
    end
    
    subgraph "Diffusion Process"
        direction LR
        LatentRep --> STDiTModel["ST-DiT Model\nOperates in latent space"]
        STDiTModel --> GeneratedLatent["Generated Latent"]
    end
    
    subgraph "Decoding Path"
        direction LR
        GeneratedLatent --> Temporal3DDec["3D VAE Decoder\n(Temporal Decompression)"]
        Temporal3DDec --> Spatial2DDec["2D VAE Decoder\n(Spatial Decompression)"]
        Spatial2DDec --> VideoOut["Output Video\n(B,C,T,H,W)"]
    end
```

This two-stage compression approach provides several advantages:
1. **Efficiency**: Significantly reduces the computational requirements for the diffusion model
2. **Semantic Structure**: Preserves important visual and temporal features while discarding noise
3. **Flexible Resolution**: Handles varying input and output resolutions effectively

Sources: [opensora/models/vae/utils.py:112-151]()

## Probabilistic Modeling with Diagonal Gaussian Distribution

The VAE encodes videos into a probabilistic latent representation using a diagonal Gaussian distribution:

```mermaid
flowchart LR
    Parameters["VAE Output Parameters\n(mean, logvar)"] --> Distribution["DiagonalGaussianDistribution"]
    Distribution --> Mean["Mean Vector"]
    Distribution --> Std["Standard Deviation\n(exp(0.5 * logvar))"]
    Distribution --> Var["Variance\n(exp(logvar))"]
    
    subgraph "Sampling Operations"
        Mean --> Sample["Sample = mean + std * noise"]
        Std --> Sample
        Mean --> Mode["Mode = mean"]
    end
    
    subgraph "KL Divergence Calculation"
        Mean --> KL["KL(q||p) = 0.5 * sum(mean² + var - 1 - logvar)"]
        Var --> KL
        logvar["logvar"] --> KL
    end
```

The `DiagonalGaussianDistribution` class implements:
- Parameterization of the latent distribution with mean and log-variance
- Sampling operations with reparameterization trick
- KL divergence calculation for regularization
- Option for deterministic mode (useful for inference)

Sources: [opensora/models/vae/utils.py:112-151]()

## Loss Functions

The VAE is trained using a combination of multiple loss terms:

### VAE Loss Components

```mermaid
flowchart TD
    VideoInput["Input Video"] --> ReconVid["Reconstructed Video"]
    VideoInput & ReconVid --> ReconLoss["Reconstruction Loss (L1)"]
    VideoInput & ReconVid --> PercepLoss["Perceptual Loss (LPIPS)"]
    Posterior["Posterior Distribution"] --> KLLoss["KL Divergence Loss"]
    
    ReconLoss --> WeightedRLoss["Weighted Reconstruction Loss"]
    PercepLoss --> WeightedPLoss["Weighted Perceptual Loss"]
    KLLoss --> WeightedKLLoss["Weighted KL Loss"]
    
    WeightedRLoss & WeightedPLoss --> NLLLoss["Negative Log-Likelihood Loss"]
    NLLLoss & WeightedKLLoss --> TotalLoss["Total VAE Loss"]
```

The `VAELoss` class integrates:
1. **Reconstruction Loss**: L1 loss between input and reconstructed videos
2. **Perceptual Loss**: LPIPS perceptual similarity metric
3. **KL Divergence Loss**: Regularization term for the latent distribution
4. **Adaptive Weighting**: Balances different loss components for stable training

Sources: [opensora/models/vae/losses.py:86-153]()

### Adversarial Training Components

The VAE training also incorporates adversarial losses from a discriminator:

```mermaid
flowchart LR
    Video["Input Video"] --> VAE["VAE"]
    VAE --> Recon["Reconstructed Video"]
    
    Video --> Discriminator["3D PatchGAN Discriminator"]
    Recon --> Discriminator
    
    Discriminator --> RealLogits["Real Logits"]
    Discriminator --> FakeLogits["Fake Logits"]
    
    RealLogits & FakeLogits --> DiscLoss["Discriminator Loss\n(hinge/vanilla/wgan-gp)"]
    FakeLogits --> GenLoss["Generator Loss"]
    
    GenLoss & NLLLoss["NLL Loss"] --> AdaptiveWeight["Adaptive Weighting"]
    AdaptiveWeight --> FinalGenLoss["Final Generator Loss"]
```

The discriminator losses include:
- **Hinge Loss**: Default discriminator loss type
- **Vanilla Loss**: Standard GAN loss formulation
- **WGAN-GP Loss**: Wasserstein GAN with gradient penalty

Sources: [opensora/models/vae/losses.py:156-223](), [opensora/models/vae/discriminator.py:9-109]()

## 3D PatchGAN Discriminator

The VAE uses a 3D PatchGAN discriminator for adversarial training:

```mermaid
flowchart TD
    Input["Input Video (C,T,H,W)"] --> Conv1["Conv3D + LeakyReLU"]
    
    subgraph "Intermediate Layers (×N)"
        Conv1 --> ConvN["Conv3D + BatchNorm + LeakyReLU + Dropout"]
        ConvN --> ConvN1["..."]
    end
    
    ConvN1 --> ConvFinal["Conv3D + BatchNorm + LeakyReLU + Dropout"]
    ConvFinal --> OutConv["Conv3D (output)"]
    OutConv --> Output["Patch Predictions"]
```

Key features:
- Multi-layer architecture with increasing filter counts
- Different stride patterns for temporal vs. spatial dimensions
- BatchNorm and Dropout for regularization
- Final layer produces patch-wise realness predictions

Sources: [opensora/models/vae/discriminator.py:29-97]()

## Memory Optimization Techniques

The VAE implements several memory optimization strategies to handle large video inputs:

### Chunked Operations

```mermaid
flowchart TD
    Input["Large Video Tensor"] --> SizeCheck["Check Tensor Size Against Limit"]
    
    SizeCheck -->|"Under Limit"| DirectOp["Direct Operation"]
    SizeCheck -->|"Over Limit"| ChunkTensor["Chunk Tensor Along Channel Dimension"]
    
    ChunkTensor --> ProcessChunks["Process Each Chunk Individually"]
    ProcessChunks --> ConcatResults["Concatenate Results"]
    
    DirectOp & ConcatResults --> Output["Operation Output"]
```

The implementation includes:
- `ChannelChunkConv3d`: Memory-efficient 3D convolution
- `chunked_avg_pool1d`: Chunked average pooling
- `chunked_interpolate`: Chunked interpolation
- Custom padding implementations for various kernel sizes

Memory limit threshold: 2^30 elements (~1GB at FP32)

Sources: [opensora/models/vae/utils.py:8-258]()

## Advanced Padding Strategies

The VAE uses specialized padding approaches to handle temporal dimensions:

```mermaid
flowchart LR
    Input["Input Tensor"] --> SpatialPad["Spatial Padding\n(constant zeros)"]
    SpatialPad --> TemporalPad["Temporal Padding\n(replicate)"]
    TemporalPad --> PaddedTensor["Padded Tensor"]
    PaddedTensor --> Conv3D["Conv3D Operation"]
```

Key aspects:
- `PadConv3D`: Combines padding and convolution operations
- Different padding strategies for spatial dimensions (constant) vs. temporal dimensions (replicate)
- Specialized implementations for common kernel sizes (3×3×3)
- Memory-efficient implementations via chunking

Sources: [opensora/models/vae/utils.py:193-258]()

## Integration with Overall Pipeline

The VAE serves as both the first and last component in the video generation process:

```mermaid
flowchart LR
    subgraph "Training"
        VideoIn["Training Video"] --> VAEEnc["VAE Encoder"]
        VAEEnc --> LatentIn["Latent Representation"]
        LatentIn --> DiffModel["ST-DiT Diffusion Model"]
        DiffModel --> LatentOut["Generated Latent"]
        LatentOut --> VAEDec["VAE Decoder"]
        VAEDec --> VideoOut["Reconstructed Video"]
    end
    
    subgraph "Inference"
        TextPrompt["Text Prompt"] --> T5["T5 Encoder"]
        T5 --> TextEmb["Text Embeddings"]
        LatentNoise["Latent Noise"] --> DiffInfer["ST-DiT Diffusion Sampling"]
        TextEmb --> DiffInfer
        DiffInfer --> LatentGen["Generated Latent"]
        LatentGen --> VAEDecInf["VAE Decoder"]
        VAEDecInf --> FinalVideo["Final Generated Video"]
    end
```

During training, the VAE processes real videos to create latent representations for training the diffusion model. During inference, the VAE only uses its decoder to transform the diffusion model's output into the final pixel-space video.

Sources: [opensora/models/vae/utils.py:112-151]()

---

# Page: Spatio-Temporal Diffusion Transformer (ST-DiT)

# Spatio-Temporal Diffusion Transformer (ST-DiT)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/report_01.md](docs/report_01.md)
- [docs/report_02.md](docs/report_02.md)
- [docs/report_03.md](docs/report_03.md)
- [docs/zh_CN/report_v1.md](docs/zh_CN/report_v1.md)
- [gradio/app.py](gradio/app.py)
- [opensora/datasets/video_transforms.py](opensora/datasets/video_transforms.py)

</details>



The Spatio-Temporal Diffusion Transformer (ST-DiT) is the core generative component of the Open-Sora video generation system. It extends the Diffusion Transformer (DiT) architecture to efficiently process both spatial information within frames and temporal information across frames, enabling high-quality video generation from text, image, or video inputs.

For information about how ST-DiT integrates with the complete system, see [Architecture](#2). For details on the Video Compression Network (VAE) that works alongside ST-DiT, see [Video Compression Network (VAE)](#2.1).

## Core Architecture

ST-DiT is built on the foundation of the Diffusion Transformer (DiT) architecture but extends it by introducing temporal attention mechanisms to capture relationships between frames, which is essential for coherent video generation.

### ST-DiT Component Structure

```mermaid
flowchart TD
    subgraph "ST-DiT Architecture"
        Input["Input Latent"] --> StDiTBlock1
        
        subgraph "ST-DiT Block 1"
            StDiTBlock1["ST-DiT Block 1"]
            SpatialAtt1["Spatial Attention"] --> TemporalAtt1["Temporal Attention"] --> FFN1["Feed-Forward Network"]
        end
        
        StDiTBlock1 --> StDiTBlock2
        
        subgraph "ST-DiT Block 2"
            StDiTBlock2["ST-DiT Block 2"]
            SpatialAtt2["Spatial Attention"] --> TemporalAtt2["Temporal Attention"] --> FFN2["Feed-Forward Network"]
        end
        
        StDiTBlock2 --> StDiTBlockN["..."]
        StDiTBlockN --> Output["Output Latent"]
    end
```

Sources: [docs/report_01.md:10-17](). [docs/report_02.md:20-27]()

The ST-DiT architecture has a sequential arrangement of spatial and temporal attention blocks, allowing the model to capture both spatial relationships within frames and temporal relationships across frames. This design was chosen after comparing several architectures in terms of performance and efficiency.

```mermaid
flowchart LR
    subgraph "Architectures Compared"
        DiT["DiT (Full Attention)"]
        STDiTSeq["STDiT (Sequential)"]
        STDiTPar["STDiT (Parallel)"]
        Latte["Latte"]
    end
    
    DiT --- Performance["Performance: DiT > STDiT-Seq > STDiT-Par ≈ Latte"]
    
    STDiTSeq -..-> Selected["Selected for Open-Sora"]
    
    style Selected stroke-dasharray: 5 5
```

Sources: [docs/report_01.md:10-14]()

### Key Components of ST-DiT

1. **Spatial Attention Blocks**: Process relationships between different spatial locations within each frame
2. **Temporal Attention Blocks**: Process relationships between frames over time
3. **Feed-Forward Networks**: Process point-wise information for each token
4. **Conditioning Mechanisms**: Allow the model to be guided by text, image, or video inputs

## Evolution of ST-DiT

The ST-DiT architecture has evolved through multiple versions in Open-Sora, with significant improvements in each release.

### ST-DiT-2 Improvements

ST-DiT-2, introduced in Open-Sora 1.1, included several architectural enhancements over the original implementation:

1. **RoPE Embedding for Temporal Attention**: Following Large Language Model (LLM) best practices, the sinusoidal positional encoding was replaced with Rotary Positional Embedding (RoPE) for temporal attention, better handling the sequential nature of video frames.

2. **AdaIN and LayerNorm for Temporal Attention**: Temporal attention blocks were wrapped with AdaIN and LayerNorm (similar to spatial attention) to stabilize training.

3. **QK-normalization with RMSNorm**: Following Stable Diffusion 3's approach, QK-normalization was applied to all attention operations for better training stability in half-precision.

4. **Dynamic Input Size Support**: Enhanced to accept any input size and automatically scale positional embeddings, enabling multi-resolution, aspect ratio, and frames-per-second training.

5. **Extended T5 Token Support**: Token support was extended from 120 to 200 tokens to accommodate longer text prompts.

```mermaid
flowchart TD
    subgraph "ST-DiT Evolution"
        direction TB
        
        STDiT1["ST-DiT-1 (Open-Sora 1.0)"]
        STDiT2["ST-DiT-2 (Open-Sora 1.1)"]
        STDiT3["ST-DiT-3 (Open-Sora 1.2+)"]
        
        STDiT1 --> STDiT2
        STDiT2 --> STDiT3
        
        subgraph "ST-DiT-1 Features"
            InitPixart["Initialized from PixArt-α"]
            ZeroInitTemp["Zero-initialized temporal projection"]
            SimplePosEmb["Sinusoidal positional embeddings"]
        end
        
        subgraph "ST-DiT-2 Additions"
            RoPE["RoPE embeddings for temporal attention"]
            AdaINLayer["AdaIN + LayerNorm for temporal attention"]
            QKNorm["QK-normalization with RMSNorm"]
            DynamicSize["Dynamic input size support"]
            ExtendedT5["Extended T5 token length (200)"]
        end
        
        subgraph "ST-DiT-3 Additions"
            RectFlow["Rectified flow training"]
            MotScores["Motion score conditioning"]
            QKNormEnhanced["Enhanced QK-normalization"]
        end
    end
```

Sources: [docs/report_02.md:18-27](), [docs/report_03.md:62-75]()

### Initial Implementation (Open-Sora 1.0)

The initial ST-DiT implementation used in Open-Sora 1.0 was derived from the PixArt-α model, with temporal attention blocks inserted after each spatial attention block. The temporal attention projection layers were initialized to zero to preserve the model's initial image generation capabilities while allowing it to gradually learn temporal relationships.

### Recent Enhancements (Open-Sora 1.2+)

In Open-Sora 1.2 and beyond, ST-DiT was further enhanced with:

1. **Rectified Flow Training**: Replacing discrete-time DDPM with continuous-time rectified flow for more efficient training and inference
2. **Resolution and Video Length Aware Timestep Sampling**: Adapting noise levels based on resolution and video length
3. **Motion Score Conditioning**: Adding motion score information to better control the amount of motion in generated videos

Sources: [docs/report_03.md:56-76]()

## Implementation Details

### Attention Mechanisms

The ST-DiT model uses alternating spatial and temporal attention mechanisms:

1. **Spatial Attention**: Processes relationships within each frame independently
2. **Temporal Attention**: Processes relationships between tokens at the same spatial location across different frames

```mermaid
flowchart LR
    subgraph "Attention Flow in ST-DiT"
        Input["Input Latent (BxTxCxHxW)"] --> SpatialAtt
        
        subgraph "Spatial Attention (Per Frame)"
            SpatialAtt["Spatial Self-Attention"]
            SpatialQ["Q Projection"] & SpatialK["K Projection"] & SpatialV["V Projection"]
            SpatialQKV["QKV Attention"]
            SpatialProj["Output Projection"]
            
            SpatialAtt --> SpatialQ & SpatialK & SpatialV
            SpatialQ & SpatialK & SpatialV --> SpatialQKV
            SpatialQKV --> SpatialProj
        end
        
        SpatialAtt --> TemporalAtt
        
        subgraph "Temporal Attention (Across Frames)"
            TemporalAtt["Temporal Self-Attention"]
            TemporalQ["Q Projection"] & TemporalK["K Projection"] & TemporalV["V Projection"]
            TemporalQKV["QKV Attention"]
            TemporalProj["Output Projection"]
            
            TemporalAtt --> TemporalQ & TemporalK & TemporalV
            TemporalQ & TemporalK & TemporalV --> TemporalQKV
            TemporalQKV --> TemporalProj
        end
        
        TemporalAtt --> Output["Output Latent"]
    end
```

Sources: [docs/report_01.md:10-17](), [docs/report_02.md:18-27]()

### Positional Embeddings

ST-DiT uses different positional embedding approaches for spatial and temporal dimensions:

1. **Spatial Positions**: Utilize standard sinusoidal positional embeddings that can be scaled to support different resolutions
2. **Temporal Positions**: In ST-DiT-2 and later, use RoPE (Rotary Positional Embedding) for better handling of the sequential nature of video frames

### Conditioning Mechanism

```mermaid
flowchart TD
    subgraph "ST-DiT Conditioning"
        Input["Input Noise/Latent"] --> STDiT["ST-DiT Model"]
        
        subgraph "Text Conditioning"
            Text["Text Prompt"] --> T5["T5 Text Encoder"]
            T5 --> TextEmbed["Text Embeddings"]
            TextEmbed --> CrossAtt["Cross-Attention"]
        end
        
        subgraph "Additional Conditioning"
            VideoInfo["Video Metadata (resolution, FPS, etc.)"] --> InfoEmbed["Info Embeddings"]
            TimeStep["Diffusion Timestep"] --> TimeEmbed["Time Embeddings"]
            
            subgraph "Optional Conditioning"
                RefImage["Reference Image"] --> ImageEmbed["Image Embeddings"]
                RefVideo["Reference Video"] --> VideoEmbed["Video Embeddings"]
                MotionS["Motion Strength"] --> MotionEmbed["Motion Embeddings"]
            end
        end
        
        CrossAtt --> STDiT
        InfoEmbed --> STDiT
        TimeEmbed --> STDiT
        ImageEmbed -.-> STDiT
        VideoEmbed -.-> STDiT
        MotionEmbed -.-> STDiT
        
        STDiT --> Output["Output Latent"]
    end
```

Sources: [docs/report_02.md:20-27](), [docs/report_03.md:117-129]()

ST-DiT receives several types of conditioning information:

1. **Text Prompts**: Encoded through the T5 text encoder and integrated via cross-attention
2. **Resolution, Aspect Ratio, FPS, etc.**: Provided as metadata embeddings
3. **Diffusion Timestep**: Embedded and added to each token
4. **Reference Images/Videos**: When used in image-to-video or video-to-video mode
5. **Aesthetic and Motion Scores**: Added to control the visual quality and amount of motion

### Masking Strategies for Conditioning

For image-to-video and video-to-video generation, ST-DiT employs various masking strategies to condition on existing visual content:

```mermaid
flowchart LR
    subgraph "Mask Strategies for Conditioning"
        direction LR
        
        subgraph "Image-to-Video"
            ImgToVid["Mask All Except First Frame"]
            FirstFrame["First Frame Known"] --> RemainingFrames["Remaining Frames Generated"]
        end
        
        subgraph "Video Extension"
            VidExt["Mask All Except First K Frames"]
            KnownFrames["First K Frames Known"] --> NewFrames["New Frames Generated"]
        end
        
        subgraph "Video Editing"
            VidEdit["Mask Selected Frames"]
            FramesKeep["Some Frames Kept"] --> FramesGen["Other Frames Regenerated"]
        end
    end
```

Sources: [docs/report_02.md:56-70]()

During training, random mask strategies are applied with a certain probability (e.g., 25% in Open-Sora 1.1) to teach the model to handle partially masked inputs. This enables the model to:

1. Generate videos from a single reference image (image-to-video)
2. Extend existing videos with new frames (video extension)
3. Edit portions of videos while maintaining consistency (video editing)

## System Integration

### ST-DiT's Role in the Video Generation Pipeline

```mermaid
flowchart LR
    subgraph "Open-Sora Pipeline"
        User["User Input"] --> Preprocessing["Input Processing"]
        
        subgraph "Preprocessing"
            TextPrep["Text Preprocessing"]
            ResAspect["Resolution/Aspect Selection"]
            RefProc["Reference Processing (if any)"]
        end
        
        Preprocessing --> ModelExecution["Model Execution"]
        
        subgraph "ModelExecution"
            T5["T5 Text Encoder"] --> Embeddings["Text Embeddings"]
            Embeddings --> STDiT["ST-DiT Model"]
            
            NoiseGen["Noise Generation"] --> STDiT
            
            STDiT --> LatentSample["Latent Sample"]
            LatentSample --> VAE["Video Decoder (VAE)"]
            VAE --> FinalVideo["Generated Video"]
        end
        
        ModelExecution --> Postprocessing["Post-processing"]
        
        subgraph "Postprocessing"
            FinalVideo --> SaveOut["Save Output"]
            Watermark["Add Watermark"] -.-> SaveOut
        end
    end
```

Sources: [gradio/app.py:220-496]()

ST-DiT operates as the core generative component in the Open-Sora pipeline:

1. It receives encoded text embeddings from the T5 text encoder
2. Works in the latent space created by the Video Compression Network (VAE)
3. Performs the actual diffusion process to generate a latent representation
4. The output latent is then decoded by the VAE to produce the final video

### Inference Process

During inference, the process typically follows these steps:

1. Generate random noise in the latent space
2. Apply mask strategy if using image or video conditioning
3. Run the diffusion sampling process with ST-DiT:
   - Iteratively denoise the latent representation
   - Apply classifier-free guidance using the text embeddings
   - Incorporate any reference images/videos through the mask strategy
4. Decode the final latent using the VAE

This process is controlled by various parameters like sampling steps, CFG scale, motion strength, and aesthetic scores, which can be adjusted to influence the generated video.

Sources: [gradio/app.py:390-462]()

## Implementation Optimizations

Several optimizations have been implemented to make ST-DiT more efficient:

### Memory Optimization

1. **Sequence Parallelism**: Divides the sequence dimension across multiple GPUs for training and inference of long videos
2. **Gradient Checkpointing**: Reduces memory usage during training by recomputing intermediate activations during the backward pass

### Speed Optimization

1. **QK-normalization**: Improves numerical stability and allows for more aggressive optimizer settings
2. **Rectified Flow**: Reduces the number of sampling steps needed from 100 to around 30, greatly speeding up inference

### Multi-Resolution Training

ST-DiT supports training and generation at multiple resolutions through:

1. **Bucket-based Training**: Organizing training samples into buckets of similar resolution, aspect ratio, and frame count
2. **Dynamic Input Size Support**: Automatically handling different input dimensions without retraining
3. **Resolution-specific Keep Probabilities**: Controlling the frequency of high-resolution samples during training

Sources: [docs/report_02.md:28-54](), [docs/report_03.md:133-162]()

## Summary

The Spatio-Temporal Diffusion Transformer (ST-DiT) is the heart of the Open-Sora video generation system, responsible for transforming random noise into coherent video content guided by text, images, or videos. By combining spatial and temporal attention mechanisms in an efficient architecture, ST-DiT can generate videos of varying lengths, resolutions, and aspect ratios while maintaining temporal consistency.

Through several iterations of improvement, the current ST-DiT implementation represents a significant advancement in open-source video generation capability, supporting diverse use cases from text-to-video and image-to-video generation to video extension and editing.

---

# Page: Text Encoder

# Text Encoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/report_03.md](docs/report_03.md)
- [gradio/app.py](gradio/app.py)
- [opensora/datasets/pin_memory_cache.py](opensora/datasets/pin_memory_cache.py)
- [opensora/utils/misc.py](opensora/utils/misc.py)

</details>



The Text Encoder is a critical component of the Open-Sora system that transforms natural language text prompts into numerical embeddings that can be processed by the diffusion model. It serves as the bridge between human-readable descriptions and the mathematical representation needed for video generation.

## Purpose and Role

The Text Encoder in Open-Sora is responsible for:

1. Processing text prompts from users
2. Converting text into feature embeddings
3. Providing semantic guidance to the diffusion model (ST-DiT)
4. Supporting advanced conditioning through text modifications

This component enables the text-to-video generation capability by translating descriptive text into a form that can guide the video generation process.

## Architecture Overview

Open-Sora uses the T5 (Text-to-Text Transfer Transformer) model as its text encoder. T5 is a transformer-based language model created by Google that treats all NLP problems as text-to-text tasks.

```mermaid
flowchart LR
    subgraph "Open-Sora Text Encoding Pipeline"
        Input["Text Prompt"] --> Preprocessing["Text Preprocessing"]
        Preprocessing --> T5Encoder["T5 Encoder Model"]
        T5Encoder --> Embeddings["Text Embeddings"]
        Embeddings --> STDiT["ST-DiT Model Input"]
    end

    subgraph "Conditioning Options"
        AestheticScore["Aesthetic Score"]
        MotionStrength["Motion Strength"]
        CameraMotion["Camera Motion"]
    end

    AestheticScore & MotionStrength & CameraMotion --> Preprocessing
```

Sources: [README.md:323-326](), [gradio/app.py:107-108]()

### T5 Model Implementation

The T5 model in Open-Sora serves as a pretrained encoder that converts text into dense vector representations. These representations capture the semantic meaning of the text prompts.

```mermaid
flowchart TD
    subgraph "T5Encoder"
        Input["Text Input"] --> Tokenizer["T5 Tokenizer"]
        Tokenizer --> TokenIDs["Token IDs"]
        TokenIDs --> TransformerEncoderStack["Transformer Encoder Stack"]
        TransformerEncoderStack --> Embeddings["Hidden State Embeddings"]
        
        subgraph "Transformer Layer Details"
            SelfAttention["Multi-Head Self-Attention"]
            FeedForward["Feed-Forward Network"]
            LayerNorm1["Layer Normalization"]
            LayerNorm2["Layer Normalization"]
            
            SelfAttention --> LayerNorm1
            LayerNorm1 --> FeedForward
            FeedForward --> LayerNorm2
        end
        
        TransformerEncoderStack -.- Transformer["Contains Multiple Transformer Layers"]
        Transformer -.- SelfAttention
    end
    
    Embeddings --> YEmbedder["Y Embedder for Classifier-Free Guidance"]
    YEmbedder --> STDiT["To ST-DiT Model"]
```

Sources: [gradio/app.py:132-133]()

## Text Processing Pipeline

The text processing in Open-Sora involves several steps before it reaches the actual T5 encoder model.

### 1. Prompt Preparation

```mermaid
flowchart TD
    Input["Raw Prompt"] --> SplitPrompt["1. Split Prompt"]
    SplitPrompt --> RefinePrompt["2. Refine Prompt (Optional)"]
    RefinePrompt --> AppendScore["3. Append Scores"]
    AppendScore --> T5Preprocessing["4. T5 Preprocessing"]
    T5Preprocessing --> MergePrompt["5. Merge Prompt"]
    MergePrompt --> FinalPrompt["Final Processed Prompt"]
    
    subgraph "Conditioning Scores"
        AestheticScore["Aesthetic Score (1-7)"]
        MotionStrength["Motion Strength (Low-High)"]
        CameraMotion["Camera Motion (pan, tilt, zoom, etc.)"]
    end
    
    AestheticScore & MotionStrength & CameraMotion --> AppendScore
```

Sources: [gradio/app.py:350-388]()

### 2. Text Preprocessing

Text preprocessing transforms the raw text into a format that can be efficiently processed by the T5 model. The `text_preprocessing` function from the T5 module handles text normalization and preparation.

Sources: [gradio/app.py:190](), [gradio/app.py:383-384]()

### 3. Encoding with T5

The preprocessed text is then passed through the T5 model to generate embeddings. These embeddings capture the semantic meaning of the text and are used to guide the diffusion process.

Sources: [gradio/app.py:107-108](), [gradio/app.py:132-133](), [gradio/app.py:136-137]()

## Conditioning Features

The text encoder supports several conditioning features that allow for more precise control over the generated videos:

| Feature Type | Description | Implementation |
|--------------|-------------|----------------|
| Aesthetic Score | Indicates desired visual quality level | Appended to prompt ("aesthetic score: excellent") |
| Motion Strength | Controls amount of movement in video | Appended to prompt ("motion score: 10") |
| Camera Motion | Specifies camera movement type | Appended to prompt ("camera motion: pan left") |
| GPT-4o Prompt Refinement | Enhances prompts for better results | Optional preprocessing step |

Sources: [gradio/app.py:373-379](), [docs/report_03.md:117-126]()

## Integration with Other Components

The text encoder is tightly integrated with other components of the Open-Sora system, particularly the ST-DiT model and the diffusion scheduler.

```mermaid
flowchart TD
    subgraph "Input Processing"
        TextPrompt["Text Prompt"] --> TextPreprocessing["Text Preprocessing"]
        TextPreprocessing --> T5Encoder["T5 Text Encoder"]
        T5Encoder --> TextEmbeddings["Text Embeddings"]
    end
    
    subgraph "Diffusion Process"
        InitialNoise["Initial Noise"] --> STDiT["ST-DiT Model"]
        TextEmbeddings --> STDiT
        STDiT --> RefinedLatents["Refined Latents"]
        RefinedLatents --> VAEDecoder["VAE Decoder"]
        VAEDecoder --> GeneratedVideo["Generated Video"]
    end
    
    subgraph "Scheduler Control"
        Scheduler["Diffusion Scheduler"]
        CFGScale["Classifier-Free Guidance Scale"]
        SamplingSteps["Sampling Steps"]
    end
    
    Scheduler --> STDiT
    CFGScale & SamplingSteps --> Scheduler
```

Sources: [gradio/app.py:417-435]()

### Y-Embedder for Classifier-Free Guidance

An important aspect of the text encoder's integration is the Y-Embedder, which is used for classifier-free guidance:

```python
# hack for classifier-free guidance
text_encoder.y_embedder = stdit.y_embedder
```

This connection ensures that the text embeddings can properly guide the diffusion process through classifier-free guidance, which enhances the alignment between the text prompt and the generated video.

Sources: [gradio/app.py:132-133]()

## Precision Requirements

It's worth noting that the T5 model has specific precision requirements:

```python
text_encoder = build_module(config.text_encoder, MODELS)  # T5 must be fp32
text_encoder.t5.model = text_encoder.t5.model.cuda()
```

```python
vae = vae.to(torch.bfloat16).eval()
text_encoder.t5.model = text_encoder.t5.model.eval()  # t5 must be in fp32
stdit = stdit.to(torch.bfloat16).eval()
```

While other components like the VAE and ST-DiT model can use lower precision formats like BFloat16, the T5 model must remain in FP32 precision to maintain accuracy and stability.

Sources: [gradio/app.py:107-108](), [gradio/app.py:135-137]()

## Prompt Enhancement Techniques

Open-Sora implements several techniques to enhance the effectiveness of text prompts:

### 1. Score Conditioning

By appending scores to prompts, the system can achieve more precise control over the generated content:

```
[Original Caption] aesthetic score: 5.5, motion score: 10, camera motion: pan left.
```

This technique allows the model to be aware of desired aesthetic quality, motion intensity, and camera movements.

Sources: [docs/report_03.md:117-126]()

### 2. GPT-4o Prompt Refinement

When enabled, this feature uses OpenAI's GPT-4o to enhance user prompts for better results:

```python
if refine_prompt:
    # check if openai key is provided
    if not has_openai_key():
        gr.Warning("OpenAI API key is not provided, the prompt will not be enhanced.")
    else:
        for idx, prompt_segment_list in enumerate(batched_prompt_segment_list):
            batched_prompt_segment_list[idx] = refine_prompts_by_openai(prompt_segment_list)
```

This can dramatically improve the quality and specificity of generated videos by expanding brief prompts into more detailed descriptions.

Sources: [gradio/app.py:359-366](), [README.md:258-263]()

## Extended Token Length

Open-Sora has extended the T5 token length support to 200 tokens, allowing for more detailed text descriptions:

```mermaid
flowchart LR
    subgraph "ST-DiT-2 Improvements"
        RoPE["RoPE Positional Embedding"]
        AdaIN["AdaIN + LayerNorm"]
        QKNorm["QK-normalization with RMSNorm"]
        DynamicSize["Dynamic Input Size Support"]
        ExtendedTokens["Extended T5 Token Length (200)"]
    end
    
    ExtendedTokens --> TextEncoder["Improved Text Encoding Capability"]
    TextEncoder --> DetailedPrompts["Support for More Detailed Prompts"]
```

This extended token length allows for richer, more detailed text prompts that can better guide the video generation process.

Sources: [README.md:49-51]()

## Conclusion

The Text Encoder is a fundamental component of the Open-Sora video generation pipeline, translating human language into mathematical representations that guide the diffusion process. Based on the T5 model, it incorporates several enhancements to improve control and quality, including score conditioning, prompt refinement, and extended token support. The integration with the ST-DiT model through the Y-Embedder ensures effective classifier-free guidance for high-quality video generation.

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/report_03.md](docs/report_03.md)
- [gradio/app.py](gradio/app.py)
- [opensora/__init__.py](opensora/__init__.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document provides comprehensive instructions for installing and setting up the Open-Sora video generation system. It covers environment preparation, package installation, optional optimizations, and verification steps to ensure the system is correctly configured. For information about using Open-Sora once installed, see [Using Open-Sora](#4).

## System Requirements

Before installation, ensure your system meets the following requirements:

| Component | Minimum Requirement | Recommended |
|-----------|---------------------|-------------|
| Python    | 3.10                | 3.10        |
| CUDA      | 11.8                | 12.1        |
| GPU       | NVIDIA GPU with 24GB VRAM | NVIDIA GPU with 80GB VRAM (A100/H100) |
| Storage   | 10GB for code and models | 50GB+ for models and generated content |

For high-resolution video generation (720p or higher), multiple GPUs or high-memory GPUs are recommended.

## Basic Installation

### 1. Setting up Python Environment

It's recommended to use a dedicated virtual environment for Open-Sora:

```bash
# Create a virtual environment with conda
conda create -n opensora python=3.10
conda activate opensora

# Alternatively, use venv
python3.10 -m venv opensora
source opensora/bin/activate  # Linux/macOS
```

### 2. Installing Open-Sora

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Install Package"]
    B --> C["Install Core Dependencies"]
    C --> D["Install Optional Dependencies"]
    
    subgraph "Core Installation"
        A
        B
        C
    end
    
    subgraph "Optional Performance Optimizations"
        D --> E["Flash Attention"]
        D --> F["xformers"]
    end
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style B fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C fill:#f9f9f9,stroke:#333,stroke-width:1px
    style D fill:#f9f9f9,stroke:#333,stroke-width:1px
    style E fill:#f9f9f9,stroke:#333,stroke-width:1px
    style F fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Clone the repository and install the package:

```bash
# Clone the repository
git clone https://github.com/hpcaitech/Open-Sora
cd Open-Sora

# Install the package
pip install -v .  # For normal installation
# or
pip install -v -e .  # For development mode

# Install xformers (adjust CUDA version as needed)
pip install xformers==0.0.27.post2 --index-url https://download.pytorch.org/whl/cu121

# Install flash-attn
pip install flash-attn --no-build-isolation
```

Sources: [README.md:144-157]()

### 3. Core Dependencies

The main dependencies are specified in `requirements.txt` and are automatically installed when running `pip install -v .`. Key dependencies include:

| Dependency | Version | Purpose |
|------------|---------|---------|
| torch      | 2.4.0   | PyTorch deep learning framework |
| torchvision | 0.19.0 | Computer vision utilities for PyTorch |
| colossalai | ≥0.4.4  | Distributed training and optimization |
| mmengine   | ≥0.10.3 | Training pipeline and configuration |
| ftfy       | ≥6.2.0  | Text preprocessing for T5 encoder |
| av         | 13.1.0  | Video loading and processing |
| openai     | ≥1.52.2 | Optional for prompt refinement |

Sources: [requirements.txt:1-16]()

## Optional Performance Optimizations

For improved performance, especially for high-resolution video generation, additional optimizations can be installed:

### 1. Flash Attention 3

Flash Attention provides significant speedups for attention computation:

```bash
git clone https://github.com/Dao-AILab/flash-attention
cd flash-attention/hopper
python setup.py install
```

Sources: [README.md:159-165]()

### 2. Automatic Mixed Precision

Open-Sora supports torch bfloat16 for training and inference. This is enabled by default in the configuration files.

## Model Weights Download

```mermaid
flowchart LR
    A["Download Model Weights"] --> B["HuggingFace"]
    A --> C["ModelScope"]
    
    B --> D["huggingface-cli download"]
    C --> E["modelscope download"]
    
    D --> F["./ckpts"]
    E --> F
    
    F --> G["T5 Text Encoder"]
    F --> H["STDiT Diffusion Model"]
    F --> I["VAE Compression Network"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style B fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C fill:#f9f9f9,stroke:#333,stroke-width:1px
    style D fill:#f9f9f9,stroke:#333,stroke-width:1px
    style E fill:#f9f9f9,stroke:#333,stroke-width:1px
    style F fill:#f9f9f9,stroke:#333,stroke-width:1px
    style G fill:#f9f9f9,stroke:#333,stroke-width:1px
    style H fill:#f9f9f9,stroke:#333,stroke-width:1px
    style I fill:#f9f9f9,stroke:#333,stroke-width:1px
```

To download the pre-trained models, use one of the following methods:

### From HuggingFace:

```bash
pip install "huggingface_hub[cli]"
huggingface-cli download hpcai-tech/Open-Sora-v2 --local-dir ./ckpts
```

### From ModelScope:

```bash
pip install modelscope
modelscope download hpcai-tech/Open-Sora-v2 --local_dir ./ckpts
```

Sources: [README.md:169-183]()

## Verification

After installation, verify that Open-Sora is correctly installed by running a simple text-to-video generation:

```bash
# Verify with a small resolution test
torchrun --nproc_per_node 1 --standalone scripts/diffusion/inference.py configs/diffusion/inference/t2i2v_256px.py --save-dir samples --prompt "raining, sea" --sampling_option.seed 42
```

If the installation is successful, this will generate a video in the `samples` directory.

Sources: [README.md:189-191]()

## Running the Gradio Web Interface

```mermaid
flowchart TD
    A["Launch Gradio App"] --> B["app.py"]
    
    B --> C["Model Initialization"]
    C --> D["Text Encoder"]
    C --> E["ST-DiT Model"]
    C --> F["VAE Model"]
    
    B --> G["Web Interface"]
    G --> H["Text Input"]
    G --> I["Resolution/Aspect Settings"]
    G --> J["Generation Parameters"]
    G --> K["Reference Image (optional)"]
    
    G --> L["Generate Video"]
    L --> M["Output Video"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style B fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C fill:#f9f9f9,stroke:#333,stroke-width:1px
    style D fill:#f9f9f9,stroke:#333,stroke-width:1px
    style E fill:#f9f9f9,stroke:#333,stroke-width:1px
    style F fill:#f9f9f9,stroke:#333,stroke-width:1px
    style G fill:#f9f9f9,stroke:#333,stroke-width:1px
    style H fill:#f9f9f9,stroke:#333,stroke-width:1px
    style I fill:#f9f9f9,stroke:#333,stroke-width:1px
    style J fill:#f9f9f9,stroke:#333,stroke-width:1px
    style K fill:#f9f9f9,stroke:#333,stroke-width:1px
    style L fill:#f9f9f9,stroke:#333,stroke-width:1px
    style M fill:#f9f9f9,stroke:#333,stroke-width:1px
```

For a user-friendly interface, Open-Sora provides a Gradio web application:

```bash
python gradio/app.py
```

The Gradio interface provides options for:
- Text-to-Video generation
- Image-to-Video generation
- Controlling resolution and aspect ratio
- Adjusting generation parameters
- Using reference images

Available command-line arguments:

| Argument | Description | Default |
|----------|-------------|---------|
| `--model-type` | Model version | `v1.3` |
| `--output` | Output directory | `./outputs` |
| `--port` | Server port | Auto-selected |
| `--host` | Server host | `0.0.0.0` |
| `--share` | Create public URL | `False` |
| `--enable-optimization` | Enable performance optimizations | `False` |

Sources: [gradio/app.py:144-161](), [gradio/app.py:593-754]()

## Multi-GPU Setup

For high-resolution video generation, you can use multiple GPUs with ColossalAI's sequence parallelism:

```bash
# Running with multiple GPUs
torchrun --nproc_per_node 8 --standalone scripts/diffusion/inference.py configs/diffusion/inference/768px.py --prompt "raining, sea"
```

The system will automatically distribute the workload across the available GPUs.

Sources: [README.md:203-208]()

## Common Issues and Solutions

### 1. CUDA Out of Memory

If you encounter CUDA out of memory errors:

- Enable memory offloading: `--offload True`
- Use multiple GPUs with sequence parallelism
- Reduce resolution or video length
- Reduce batch size

Example with offloading:
```bash
torchrun --nproc_per_node 1 --standalone scripts/diffusion/inference.py configs/diffusion/inference/t2i2v_256px.py --save-dir samples --prompt "raining, sea" --offload True
```

### 2. Missing Dependencies

If you encounter missing dependency errors, ensure all required packages are installed:

```bash
pip install -v -e .  # Reinstall package with dependencies
```

### 3. Model Loading Failures

If the model fails to load, check that you've downloaded the correct model weights and that the path in the configuration is correct.

## Environment Variables

Some features of Open-Sora require setting environment variables:

| Variable | Purpose | Example |
|----------|---------|---------|
| `OPENAI_API_KEY` | Required for prompt refinement and dynamic motion score | `export OPENAI_API_KEY=sk-xxxx` |

If you're using prompt refinement:

```bash
export OPENAI_API_KEY=sk-xxxx
torchrun --nproc_per_node 1 --standalone scripts/diffusion/inference.py configs/diffusion/inference/t2i2v_256px.py --save-dir samples --prompt "raining, sea" --refine-prompt True
```

Sources: [README.md:260-263]()

## System Architecture Overview

The following diagram shows how the installation and setup components fit into the overall Open-Sora architecture:

```mermaid
flowchart TD
    subgraph "Installation Components"
        EnvironmentSetup["Python Environment Setup"]
        Dependencies["Core Dependencies"]
        ModelWeights["Model Weights Download"]
        OptionalModules["Performance Optimizations"]
    end
    
    subgraph "Core Generation Pipeline"
        TextEncoder["T5 Text Encoder"]
        STDiT["ST-DiT Diffusion Model"]
        VAE["Video Compression Network"]
    end
    
    subgraph "Interface Options"
        GradioUI["Gradio Web Interface"]
        CommandLine["Command Line Interface"]
    end
    
    EnvironmentSetup --> Dependencies
    Dependencies --> OptionalModules
    Dependencies --> ModelWeights
    
    ModelWeights --> TextEncoder
    ModelWeights --> STDiT
    ModelWeights --> VAE
    
    TextEncoder --> GradioUI
    STDiT --> GradioUI
    VAE --> GradioUI
    
    TextEncoder --> CommandLine
    STDiT --> CommandLine
    VAE --> CommandLine
    
    style EnvironmentSetup fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Dependencies fill:#f9f9f9,stroke:#333,stroke-width:1px
    style ModelWeights fill:#f9f9f9,stroke:#333,stroke-width:1px
    style OptionalModules fill:#f9f9f9,stroke:#333,stroke-width:1px
    style TextEncoder fill:#f9f9f9,stroke:#333,stroke-width:1px
    style STDiT fill:#f9f9f9,stroke:#333,stroke-width:1px
    style VAE fill:#f9f9f9,stroke:#333,stroke-width:1px
    style GradioUI fill:#f9f9f9,stroke:#333,stroke-width:1px
    style CommandLine fill:#f9f9f9,stroke:#333,stroke-width:1px
```

This completes the installation and setup process for Open-Sora. After following these steps, you should have a fully functional system ready for video generation. For information on using Open-Sora, refer to the [Using Open-Sora](#4) guide.

---

# Page: Using Open-Sora

# Using Open-Sora

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/report_03.md](docs/report_03.md)
- [gradio/app.py](gradio/app.py)
- [opensora/datasets/aspect.py](opensora/datasets/aspect.py)

</details>



This guide provides a comprehensive overview of how to use Open-Sora for video generation. Open-Sora is an open-source project designed to efficiently produce high-quality videos from text prompts, reference images, or a combination of both. This document focuses on practical usage, covering different generation modes, configuration options, and typical workflows.

For installation and setup instructions, see [Installation and Setup](#3). For details about the architecture and individual components, see [Architecture](#2).

## Generation Modes Overview

Open-Sora supports several generation modes to accommodate different creative needs:

```mermaid
flowchart LR
    subgraph "Input Methods"
        TextPrompt["Text Prompt"]
        ImageRef["Reference Image"]
    end
    
    subgraph "Generation Modes"
        T2V["Text-to-Video"]
        I2V["Image-to-Video"]
        T2I["Text-to-Image"]
    end
    
    subgraph "Output"
        VideoOut["Generated Video"]
        ImageOut["Generated Image"]
    end
    
    TextPrompt --> T2V
    TextPrompt --> T2I
    ImageRef --> I2V
    TextPrompt & ImageRef --> I2V
    
    T2V --> VideoOut
    I2V --> VideoOut
    T2I --> ImageOut
```

Sources: [README.md:95-243](), [gradio/app.py:218-247]()

### Text-to-Video Generation

Text-to-video is the core mode that transforms text descriptions into video sequences. The model interprets your prompt and generates corresponding visual content with temporal coherence.

### Image-to-Video Generation

Image-to-video animates a still image based on your text prompt, creating motion while preserving the key visual elements of the reference image.

### Text-to-Image Generation

While primarily a video generation model, Open-Sora can also create static images from text prompts, functioning similarly to text-to-image models.

## User Interface Options

Open-Sora provides two main interfaces for generating videos:

1. **Gradio Web Interface**: A user-friendly graphical interface for configuring and generating videos. For detailed usage, see [Gradio Web Interface](#4.1).

2. **Command-Line Interface**: For programmatic or batch generation of videos. For detailed usage, see [Command-Line Inference](#4.2).

## Basic Generation Workflow

The typical workflow for generating videos with Open-Sora follows these steps:

```mermaid
flowchart TD
    Start["Start"] --> InputType{"Choose Input Type"}
    
    InputType -->|"Text Only"| TextPrompt["Enter Text Prompt"]
    InputType -->|"Image + Text"| ImgPrompt["Provide Image & Text"]
    
    TextPrompt --> Config["Configure Generation Parameters"]
    ImgPrompt --> Config
    
    Config --> GenType{"Choose Generation Type"}
    
    GenType -->|"Text-to-Video"| T2V["Run T2V Pipeline"]
    GenType -->|"Image-to-Video"| I2V["Run I2V Pipeline"]
    GenType -->|"Text-to-Image"| T2I["Run T2I Pipeline"]
    
    T2V --> Process["Processing:
    1. Text Encoding
    2. Diffusion Sampling
    3. Latent Decoding"]
    I2V --> Process
    T2I --> Process
    
    Process --> Result["Generated Video/Image"]
    Result --> Save["Save Output"]
    Save --> End["End"]
```

Sources: [gradio/app.py:220-496]()

## Core Generation Parameters

When using Open-Sora, several key parameters control the generation process:

| Parameter Category | Description | Options |
|-------------------|-------------|---------|
| Resolution | Video pixel dimensions | 360p, 720p |
| Aspect Ratio | Video width-to-height ratio | 9:16, 16:9, 3:4, 4:3, 1:1 |
| Length | Video duration in frames | 1 (image), 49, 65, 81, 97, 113 |
| Sampling Steps | Diffusion sampling iterations | 1-200 (default: 30) |
| CFG Scale | Classifier-free guidance strength | 0.0-10.0 (default: 7.0) |
| Motion Strength | Control of movement intensity | very low, low, fair, high, very high, extremely high |
| Aesthetic Score | Visual quality emphasis | terrible, very poor, poor, fair, good, very good, excellent |
| Camera Motion | Specific camera movement | none, pan right, pan left, tilt up, tilt down, zoom in, zoom out, static |
| FPS | Frames per second | 1-60 (default: 24) |
| Seed | Random seed for reproducibility | 1-2048 |

Sources: [gradio/app.py:621-693](), [opensora/datasets/aspect.py:4-14]()

### Resolution and Aspect Ratio

Open-Sora supports various resolutions and aspect ratios. The resolution parameter determines the overall quality, while the aspect ratio controls the shape of the output.

```mermaid
flowchart LR
    subgraph "Resolution Options"
        R360["360p"]
        R720["720p"]
    end
    
    subgraph "Aspect Ratio Options"
        AR1["9:16 - Portrait"]
        AR2["16:9 - Landscape"]
        AR3["3:4 - Portrait"]
        AR4["4:3 - Landscape"]
        AR5["1:1 - Square"]
    end
    
    subgraph "Resulting Dimensions"
        D1["(h×w) Pixel Dimensions
        Calculated Based on 
        Resolution & Aspect Ratio"]
    end
    
    R360 & AR1 --> D1
    R720 & AR2 --> D1
```

Sources: [opensora/datasets/aspect.py:1-151]()

The actual height and width in pixels are determined by combining the resolution setting with the aspect ratio. For example, 720p with a 16:9 aspect ratio results in a video of approximately 720×1280 pixels.

## Advanced Configuration Options

### Motion and Aesthetic Control

Open-Sora provides fine-grained control over the motion dynamics and aesthetic quality:

```mermaid
flowchart TD
    subgraph "Input Parameters"
        P1["Motion Strength Setting"]
        P2["Aesthetic Score Setting"]
        P3["Camera Motion Selection"]
    end
    
    subgraph "Prompt Processing"
        PP["Append to Original Prompt:
        'motion score: X, 
        aesthetic score: Y,
        camera motion: Z'"]
    end
    
    subgraph "Generation Impact"
        G1["Video Movement Intensity"]
        G2["Visual Quality Priority"]
        G3["Camera Behavior Pattern"]
    end
    
    P1 --> PP
    P2 --> PP
    P3 --> PP
    
    PP --> G1
    PP --> G2
    PP --> G3
```

Sources: [gradio/app.py:359-379](), [README.md:238-266]()

The motion score, aesthetic score, and camera motion are appended to the text prompt, effectively conditioning the model to generate videos with specific characteristics.

### Prompt Refinement

Open-Sora can leverage OpenAI's GPT models to refine your input prompts, enhancing the generation results:

```mermaid
flowchart LR
    subgraph "Prompt Enhancement"
        OP["Original 
        User Prompt"]
        GPT["OpenAI GPT
        Processing"]
        EP["Enhanced
        Detailed Prompt"]
    end
    
    subgraph "Generation Pipeline"
        EP --> TextEnc["Text
        Encoder"]
        TextEnc --> STDiT["ST-DiT
        Model"]
        STDiT --> VAEDec["VAE
        Decoder"]
        VAEDec --> Out["Output
        Video"]
    end
    
    OP --> GPT
    GPT --> EP
```

Sources: [README.md:256-263](), [gradio/app.py:359-367]()

When prompt refinement is enabled and an OpenAI API key is available, the system will expand your brief prompt into a more detailed description that generally yields better generation results.

## Command-Line Generation Examples

Here are some basic examples of using Open-Sora from the command line:

### Text-to-Video Generation

To generate a video from a text prompt:

```bash
torchrun --nproc_per_node 1 --standalone scripts/diffusion/inference.py configs/diffusion/inference/t2i2v_256px.py --save-dir samples --prompt "raining, sea"
```

### Image-to-Video Generation

To generate a video based on a reference image and a text prompt:

```bash
torchrun --nproc_per_node 1 --standalone scripts/diffusion/inference.py configs/diffusion/inference/256px.py --cond_type i2v_head --prompt "A plump pig wallows in a muddy pond on a rustic farm" --ref assets/texts/i2v.png
```

Sources: [README.md:186-234]()

## Memory Management for Large Generations

When generating high-resolution or long videos, memory management becomes important:

```mermaid
flowchart TD
    subgraph "Memory Optimization Strategies"
        S1["GPU Offloading"]
        S2["Multi-GPU Tensor Parallelism"]
        S3["Multi-GPU Sequence Parallelism"]
    end
    
    subgraph "Use Cases"
        UC1["256px: Single GPU with Offloading"]
        UC2["768px: Multi-GPU with Sequence Parallelism"]
        UC3["Long Videos: Multi-GPU Distribution"]
    end
    
    S1 --> UC1
    S2 & S3 --> UC2
    S3 --> UC3
```

Sources: [README.md:276-282](), [docs/report_03.md:149-161]()

For high-resolution generation (768px and above), using multiple GPUs with sequence parallelism can significantly reduce memory requirements and improve generation speed.

## Tips for Optimal Results

1. **Detailed Prompts**: More detailed and descriptive prompts generally yield better results. Use specific adjectives and describe the scene, lighting, and camera movements.

2. **Motion Control**: Adjust the motion strength based on the desired video - use lower settings for subtle movements and higher settings for dynamic scenes.

3. **Seed Consistency**: Set a specific seed value to make results reproducible or to iterate on specific generation aspects while keeping others constant.

4. **Resolution Selection**: Higher resolutions produce better quality but require more GPU memory. Select based on your hardware capabilities.

5. **Aspect Ratio Choice**: Select an aspect ratio that best suits your content type (landscape for scenery, portrait for character focus, etc.).

Sources: [README.md:235-274]()

## Generation Process Visualization

The following diagram shows the detailed generation process flow with Open-Sora:

```mermaid
flowchart TD
    subgraph "User Inputs"
        TP["Text Prompt"]
        RI["Reference Image (optional)"]
        PM["Generation Parameters"]
    end
    
    subgraph "Preprocessing"
        RF["Refine Prompt (optional)"]
        TS["Text Splitting & Processing"]
        AS["Append Scores & Conditions"]
        IP["Image Processing (if provided)"]
    end
    
    subgraph "Core Generation"
        T5["T5 Text Encoder"]
        LI["Latent Initialization"]
        MS["Apply Mask Strategy"]
        DS["Diffusion Sampling"]
        LD["Latent Decoding"]
    end
    
    subgraph "Post-processing"
        WM["Add Watermark"]
        SV["Save Video"]
    end
    
    TP --> RF
    RF --> TS
    TS --> AS
    RI --> IP
    IP & AS --> T5
    T5 & PM --> LI
    LI --> MS
    MS --> DS
    DS --> LD
    LD --> WM
    WM --> SV
```

Sources: [gradio/app.py:244-496]()

This diagram illustrates the complete flow from user inputs through preprocessing, core generation, and post-processing steps in the Open-Sora generation pipeline.

## Conclusion

Open-Sora provides a flexible and powerful system for generating videos from text and images. By understanding the different generation modes and configuration parameters, users can create a wide variety of high-quality video content for various applications.

For more advanced usage, including custom training and model fine-tuning, refer to the [Training Pipeline](#5) documentation.

---

# Page: Gradio Web Interface

# Gradio Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/report_03.md](docs/report_03.md)
- [gradio/app.py](gradio/app.py)

</details>



The Gradio Web Interface provides a user-friendly front-end for interacting with the Open-Sora video generation system. This document describes how to use the interface, its key components, and technical implementation details. For information about command-line inference, see [Command-Line Inference](#4.2).

## Overview

The Gradio interface allows users to generate videos from text prompts or reference images without writing code. It provides controls for various generation parameters including resolution, aspect ratio, motion strength, and aesthetic quality.

```mermaid
flowchart TD
    User["User"] --> GradioUI["Gradio Web Interface"]
    GradioUI --> Pipeline["Open-Sora Pipeline"]
    
    subgraph "Gradio Interface Components"
        TextInput["Text Prompt Input"]
        ImageUpload["Reference Image Upload"]
        ResolutionSettings["Resolution/Aspect Settings"]
        MotionSettings["Motion/Aesthetic Settings"]
        VideoOutput["Generated Video Display"]
    end
    
    subgraph "Core Generation Pipeline"
        TextEncoder["T5 Text Encoder"]
        STDiT["ST-DiT Diffusion Model"]
        VAE["Video Compression Network"]
    end
    
    GradioUI --> TextInput
    GradioUI --> ImageUpload
    GradioUI --> ResolutionSettings
    GradioUI --> MotionSettings
    GradioUI --> VideoOutput
    
    Pipeline --> TextEncoder
    Pipeline --> STDiT
    Pipeline --> VAE
    
    TextInput --> TextEncoder
    ImageUpload --> STDiT
    ResolutionSettings --> Pipeline
    MotionSettings --> Pipeline
    VAE --> VideoOutput
```

Sources: [gradio/app.py:593-754]()

## Installation and Setup

The Gradio interface is part of the Open-Sora repository and is automatically set up when installing the project. The interface dynamically checks for and installs required dependencies like Flash Attention and xFormers if they are not present.

```python
# Install dependencies with:
pip install -v .  # or use -e for development mode
pip install xformers==0.0.27.post2 --index-url https://download.pytorch.org/whl/cu121
pip install flash-attn --no-build-isolation
```

To launch the Gradio interface:

```bash
# Basic launch
python gradio/app.py

# With optimization enabled
python gradio/app.py --enable-optimization

# Sharing the interface publicly
python gradio/app.py --share
```

Sources: [gradio/app.py:37-77](), [README.md:144-157]()

## Interface Architecture

The Gradio interface connects user inputs to the Open-Sora generation pipeline through several key components:

```mermaid
flowchart TD
    User["User Interaction"] --> WebUI["Gradio Web UI"]
    WebUI --> GenButtons["Generation Buttons"]
    
    GenButtons --> RunInference["run_inference()"]
    
    subgraph "Model Loading"
        InitModels["initialize_models()"]
        BuildModels["build_models()"]
        ReadConfig["read_config()"]
    end
    
    subgraph "Inference Pipeline"
        PrepArgs["Prepare Arguments"]
        ProcessPrompt["Process Prompts"]
        RefinePrompt["Refine with GPT (optional)"]
        DiffusionSampling["Diffusion Sampling"]
        PostProcess["Post-Processing"]
    end
    
    RunInference --> InitModels
    InitModels --> BuildModels
    BuildModels --> ReadConfig
    
    RunInference --> PrepArgs
    PrepArgs --> ProcessPrompt
    ProcessPrompt --> RefinePrompt
    RefinePrompt --> DiffusionSampling
    DiffusionSampling --> PostProcess
    
    PostProcess --> VideoOutput["Generated Video"]
    VideoOutput --> WebUI
```

Sources: [gradio/app.py:79-142](), [gradio/app.py:220-496]()

## User Interface Elements

The Gradio interface consists of the following key components:

### Input Controls

1. **Text Prompt** - Text box for describing the desired video
2. **Resolution** - Radio buttons for video resolution (360p, 720p)
3. **Aspect Ratio** - Options for different aspect ratios (9:16, 16:9, etc.)
4. **Video Length** - Number of frames to generate
5. **Seed** - Random seed for reproducibility
6. **Sampling Steps** - Number of diffusion steps
7. **CFG Scale** - Classifier-free guidance scale
8. **Motion Strength** - Controls the amount of movement in the video
9. **Aesthetic Score** - Controls the visual quality
10. **Camera Motion** - Specifies camera movement type
11. **Reference Image** - Optional image upload for image-to-video generation

### Action Buttons

1. **Generate Image** - Creates a single image
2. **Generate Video** - Creates a video based on inputs
3. **Random Prompt** - Generates a random prompt using GPT-4o (requires OpenAI API key)

### Output Display

- Video player showing the generated result
- Reference image display for image-to-video generation

Sources: [gradio/app.py:595-750]()

## Generation Workflows

The interface supports multiple generation modes:

### Text-to-Image Generation

```mermaid
sequenceDiagram
    participant User
    participant GradioUI as "Gradio Interface"
    participant TextEncoder as "T5 Text Encoder"
    participant STDiT as "ST-DiT Model"
    participant VAE as "VAE Decoder"
    
    User->>GradioUI: Enter Text Prompt
    User->>GradioUI: Set Parameters
    User->>GradioUI: Click "Generate Image"
    GradioUI->>TextEncoder: Process Text
    TextEncoder->>STDiT: Text Embeddings
    STDiT->>STDiT: Diffusion Sampling
    STDiT->>VAE: Latent Representation
    VAE->>GradioUI: Decoded Image
    GradioUI->>User: Display Image
```

### Text-to-Video Generation

Similar to text-to-image, but generates multiple frames with temporal coherence.

### Image-to-Video Generation

```mermaid
sequenceDiagram
    participant User
    participant GradioUI as "Gradio Interface"
    participant VAEEnc as "VAE Encoder"
    participant TextEncoder as "T5 Text Encoder"
    participant STDiT as "ST-DiT Model"
    participant VAEDec as "VAE Decoder"
    
    User->>GradioUI: Upload Reference Image
    User->>GradioUI: Enter Text Prompt
    User->>GradioUI: Click "Generate Video"
    
    GradioUI->>VAEEnc: Encode Reference Image
    GradioUI->>TextEncoder: Process Text
    
    VAEEnc->>STDiT: Image Latent
    TextEncoder->>STDiT: Text Embeddings
    
    STDiT->>STDiT: Apply Mask Strategy
    Note over STDiT: Mask first frame with reference
    
    STDiT->>STDiT: Diffusion Sampling
    STDiT->>VAEDec: Video Latent Representation
    VAEDec->>GradioUI: Decoded Video
    GradioUI->>User: Display Video
```

Sources: [gradio/app.py:220-496](), [gradio/app.py:500-581]()

## Technical Implementation

### Model Initialization

The interface dynamically loads models based on the selected generation mode and resolution:

| Mode | Resolution | Model Loaded |
|------|------------|--------------|
| Text-to-Video | 360p | `hpcaitech/OpenSora-STDiT-v4-360p` |
| Text-to-Video | 720p | `hpcaitech/OpenSora-STDiT-v4` |
| Image-to-Video | Any | `hpcaitech/OpenSora-STDiT-v4-i2v` |

The models are initialized in the following order:
1. Video Compression Network (VAE)
2. T5 Text Encoder
3. Spatio-Temporal Diffusion Transformer (ST-DiT)
4. Diffusion Scheduler

Sources: [gradio/app.py:92-141]()

### Inference Process

The core inference process in `run_inference()` includes:

1. **Input Preparation**
   - Process text prompt
   - Set up resolution and aspect ratio
   - Prepare reference images if provided
   - Configure mask strategy based on generation mode

2. **Prompt Enhancement**
   - Optional refinement using OpenAI API
   - Addition of motion and aesthetic scores to the prompt
   - Preprocessing with T5 tokenizer

3. **Generation**
   - Initialization of latent noise
   - Application of mask strategy for image-to-video
   - Diffusion sampling process
   - Decoding latents to pixel space using VAE

4. **Post-processing**
   - Saving the generated video
   - Adding watermark for videos

Sources: [gradio/app.py:220-496]()

### Queue Management

The interface implements a queue system to handle multiple requests, with a maximum queue size of 5 and a default concurrency limit of 1:

```python
demo.queue(max_size=5, default_concurrency_limit=1)
```

This ensures that the system processes one generation request at a time, which is important for managing GPU memory.

Sources: [gradio/app.py:753]()

## Key Features

### Prompt Refinement

When enabled and with a valid OpenAI API key, the interface can refine user prompts using GPT-4o to improve generation quality. This is implemented in `refine_prompts_by_openai()`.

### Motion and Aesthetic Control

The interface provides controls for motion strength and aesthetic quality that are injected into the prompt:

```
[Original Prompt] aesthetic score: 5.5, motion score: 10, camera motion: pan left.
```

These parameters influence the diffusion process and resulting video quality.

### Random Prompt Generation

Users can generate random creative prompts using GPT-4o with the "Random Prompt" button, making it easier to explore the capabilities of the model.

Sources: [gradio/app.py:357-379]()

## Limitations and Considerations

- High-resolution and long videos may require significant GPU memory
- Some combinations of resolution, length, and aspect ratio may not work well
- The interface requires an internet connection to download model weights
- OpenAI API key is required for prompt refinement and random prompt generation

## Conclusion

The Gradio Web Interface provides an accessible way to use Open-Sora's video generation capabilities without requiring technical expertise. It abstracts the complexity of the underlying models while providing fine-grained control over the generation process.

---

# Page: Command-Line Inference

# Command-Line Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opensora/datasets/aspect.py](opensora/datasets/aspect.py)

</details>



This document explains how to use Open-Sora's command-line interface for generating videos. While the [Gradio Web Interface](#4.1) provides a user-friendly GUI experience, the command-line approach offers more flexibility, automation capabilities, and is better suited for batch processing or integration into other workflows.

## Overview of Command-Line Inference

The command-line inference pipeline enables users to generate videos by directly calling the Open-Sora generation scripts with specific parameters instead of using the web interface.

```mermaid
flowchart TD
    Start["Command Line Input"] --> Setup["Setup Environment"]
    Setup --> LoadModels["Load Models"]
    LoadModels --> ProcessInput["Process Input Parameters"]
    ProcessInput --> RunInference["Run Inference Pipeline"]
    RunInference --> SaveOutput["Save Generated Video"]
    
    subgraph "Model Loading"
        LoadVAE["Load Video Compression Network (VAE)"]
        LoadT5["Load T5 Text Encoder"]
        LoadSTDiT["Load ST-DiT Model"]
        LoadScheduler["Load Diffusion Scheduler"]
    end
    
    subgraph "Parameter Processing"
        TextPrompt["Process Text Prompt"]
        AspectRatio["Determine Resolution & Aspect Ratio"]
        FrameSettings["Configure Frame Count & FPS"]
        MotionSettings["Set Motion Strength"]
        InferenceSettings["Configure Sampling Parameters"]
    end
    
    LoadModels --> LoadVAE & LoadT5 & LoadSTDiT & LoadScheduler
    ProcessInput --> TextPrompt & AspectRatio & FrameSettings & MotionSettings & InferenceSettings
```

Sources: System Integration and Inference diagram

## Basic Command-Line Usage

### Prerequisites

Before running inference, ensure:
- Open-Sora is properly installed following the instructions in [Installation and Setup](#3)
- Required model checkpoints are downloaded and accessible
- Sufficient GPU memory is available for your selected resolution and frame count

### Running a Basic Inference

The basic command structure follows this pattern:

```bash
python -m opensora.inference --prompt "your text prompt" --resolution 256px_ar16:9 --output output_video.mp4
```

This command will generate a video based on your text prompt at the specified resolution and aspect ratio, saving it to the output file path.

## Input Parameters

### Text Prompts

The text prompt describes the video content you want to generate:

```bash
--prompt "A serene mountain landscape with flowing rivers and clouds moving across the sky"
```

### Resolution and Aspect Ratio

Open-Sora supports multiple resolutions and aspect ratios, specified using the `--resolution` parameter:

```bash
--resolution 256px_ar16:9
```

The resolution parameter follows the format `{size}_{setting}` where:
- `size` can be in pixels (e.g., `256px`) or vertical resolution (e.g., `360p`)
- `setting` is optional and can be:
  - `ar{ratio}` to specify an aspect ratio (e.g., `ar16:9`, `ar1:1`)
  - `max` to use the maximum resolution for the given pixel budget

Available aspect ratios include:
- "2.39:1" (cinemascope)
- "16:9" (widescreen)
- "9:16" (vertical video)
- "4:3" (classic)
- "1:1" (square)
- And several others

Sources: [opensora/datasets/aspect.py:4-14]()

```mermaid
flowchart LR
    ResolutionParam["--resolution Parameter"] --> Parser["Resolution Parser"]
    Parser --> GetPexels["Calculate Total Pixels"]
    GetPexels --> GetAspectRatio["Determine Aspect Ratio"]
    GetAspectRatio --> CalcDimensions["Calculate Final Dimensions"]
    
    subgraph "Resolution Processing Functions"
        GetResPexels["get_num_pexels_from_name()"]
        GetResAR["get_resolution_with_aspect_ratio()"]
        GetARDict["get_aspect_ratios_dict()"]
        GetImgSize["get_image_size()"]
    end
    
    GetPexels --- GetResPexels
    Parser --- GetResAR
    GetAspectRatio --- GetARDict
    CalcDimensions --- GetImgSize
```

Sources: [opensora/datasets/aspect.py:80-139]()

### Frame Settings

Control the number of frames and FPS of the generated video:

```bash
--num_frames 16 --fps 24
```

### Motion and Quality Control

Fine-tune the generated video characteristics:

```bash
--motion_bucket_id 127 --aesthetic_score 6.0
```

The `motion_bucket_id` parameter controls the amount of motion in the video (higher values create more dynamic videos), while `aesthetic_score` influences the visual quality.

## Advanced Parameters

### Model Configuration

Specify which model checkpoints to use:

```bash
--vae_model_path "/path/to/vae_checkpoint.pt" --text_model_path "/path/to/t5_model" --sdit_model_path "/path/to/sdit_model.pt"
```

### Conditioning Options

Control how the model is conditioned:

```bash
--image_path "/path/to/reference.jpg" --image_strength 0.5
```

For image-to-video generation, provide a reference image and set the strength of its influence.

### Sampling Parameters

Control the diffusion sampling process:

```bash
--steps 50 --cfg_scale 7.5 --seed 42
```

These parameters affect:
- `steps`: Number of denoising steps (higher values generally yield better quality but take longer)
- `cfg_scale`: Classifier-free guidance scale (controls how closely the generation follows the prompt)
- `seed`: Random seed for reproducible results

## Example Command-Line Usage

### Basic Text-to-Video

```bash
python -m opensora.inference --prompt "A coastal cityscape with waves crashing against the shore" --resolution 256px_ar16:9 --num_frames 16 --fps 24 --steps 50 --output cityscape.mp4
```

### Image-to-Video (Animation)

```bash
python -m opensora.inference --prompt "A painting of a mountain landscape" --image_path "mountain_painting.jpg" --image_strength 0.8 --resolution 240p_ar4:3 --num_frames 24 --fps 8 --output animated_painting.mp4
```

### High-Quality Generation

```bash
python -m opensora.inference --prompt "Drone footage of a tropical beach" --resolution 480p_ar16:9 --num_frames 32 --fps 30 --steps 100 --cfg_scale 10.0 --aesthetic_score 9.0 --output tropical_beach_hq.mp4
```

## Performance Considerations

When running inference via command line, consider the following:

| Resolution | Frames | Memory Required | Generation Time | Recommended GPU |
|------------|--------|----------------|-----------------|-----------------|
| 256px      | 16     | ~8GB           | 1-2 minutes     | RTX 3060 or better |
| 360p       | 24     | ~12GB          | 3-5 minutes     | RTX 3080 or better |
| 480p       | 32     | ~20GB          | 7-12 minutes    | RTX 4090 or better |

Note: Actual performance may vary based on specific hardware, driver versions, and other runtime conditions.

## Troubleshooting

Common issues and their solutions:

- **Out of Memory Errors**: Reduce resolution, frame count, or use the `--chunk_size` parameter to process the video in smaller chunks
- **Poor Video Quality**: Increase the number of sampling steps, adjust the CFG scale, or try a higher aesthetic score
- **Slow Generation**: Use a smaller resolution or fewer frames; consider using a more powerful GPU

For working with specific resolutions and aspect ratios in your projects, see [Working with Different Resolutions and Aspect Ratios](#4.3) for more detailed information.

## Advanced: Scripting and Batch Processing

The command-line interface facilitates automation through shell scripts or Python:

```python
import subprocess

prompts = [
    "A flowing river in a forest",
    "Cityscape at sunset with traffic",
    "Ocean waves crashing on rocky shore"
]

for i, prompt in enumerate(prompts):
    subprocess.run([
        "python", "-m", "opensora.inference",
        "--prompt", prompt,
        "--resolution", "256px_ar16:9",
        "--output", f"video_{i}.mp4"
    ])
```

This approach enables batch generation of multiple videos with different prompts or settings.

---

# Page: Working with Different Resolutions and Aspect Ratios

# Working with Different Resolutions and Aspect Ratios

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opensora/datasets/aspect.py](opensora/datasets/aspect.py)

</details>



## Purpose and Scope

This document explains how to specify and work with different video resolutions and aspect ratios when using Open-Sora. It covers the supported aspect ratios, resolution formats, internal handling of resolutions, and best practices. For information about the multi-resolution training strategy used during model training, see [Multi-Resolution Training Strategy](#5.2).

## Supported Aspect Ratios

Open-Sora supports a variety of standard aspect ratios for video generation. The system is designed to handle both landscape and portrait orientations.

```mermaid
graph TD
    subgraph "Landscape Orientations"
        LA1["2.39:1 (Cinemascope)"]
        LA2["2:1"]
        LA3["16:9 (HD)"]
        LA4["1.85:1 (American Widescreen)"]
        LA5["3:2"]
        LA6["4:3 (Classic)"]
    end
    
    subgraph "Portrait Orientations"
        PA1["9:16 (Mobile)"]
        PA2["5:8"]
    end
    
    subgraph "Square"
        SQ["1:1"]
    end
    
    AR["Resolution Specification"] --> LA1 & LA2 & LA3 & LA4 & LA5 & LA6 & PA1 & PA2 & SQ
```

Sources: [opensora/datasets/aspect.py:4-14]()

## Resolution Specification Format

Open-Sora uses a flexible format for specifying resolutions. You can specify the resolution in two main formats:

1. **Pixel-based format**: e.g., `256px`
2. **Video height format**: e.g., `360p`

Additionally, you can specify a specific aspect ratio by appending it to the resolution:

```
{resolution}_{setting}
```

Where:
- `{resolution}` is the base resolution (e.g., `256px`, `720p`)
- `{setting}` can be:
  - `ar{aspect_ratio}` to specify a particular aspect ratio (e.g., `ar16:9`)
  - `max` to use the maximum resolution possible with that pixel count

```mermaid
flowchart LR
    subgraph "Resolution Specification"
        RS["Raw Input\n(e.g., '256px_ar16:9')"]
        RF["Resolution Format\n(e.g., '256px')"]
        RST["Setting\n(e.g., 'ar16:9')"]
        RS --> RF
        RS --> RST
    end
    
    subgraph "Internal Processing"
        PN["get_num_pexels_from_name()"]
        GR["get_resolution_with_aspect_ratio()"]
        GAR["get_aspect_ratios_dict()"]
        RS --> GR
        RF --> PN
        PN --> GAR
        GAR --> GR
    end
    
    subgraph "Output"
        AR["Aspect Ratio\n(e.g., '16:9')"]
        DIM["Dimensions\n(height, width)"]
        GR --> AR
        AR --> DIM
    end
```

Sources: [opensora/datasets/aspect.py:80-122](), [opensora/datasets/aspect.py:67-77]()

## Resolution Processing Pipeline

When you specify a resolution, Open-Sora processes it through several stages to determine the actual dimensions used for video generation:

### 1. Resolution Parsing

The system first determines the total number of pixels from your input:
- For `256px` format: This means 256×256 pixels = 65,536 pixels total
- For `360p` format: This means 360 pixel height with 16:9 aspect ratio
  (approximately 640×360 = 230,400 pixels total)

### 2. Aspect Ratio Mapping

Once the target pixel count is determined, Open-Sora calculates specific dimensions for each supported aspect ratio that:
- Maintains the proper aspect ratio
- Gets as close as possible to the target pixel count
- Ensures dimensions are divisible by the spatial compression factor (default is 16)

```mermaid
flowchart TD
    subgraph "Resolution Calculation Process"
        Input["User Input\ne.g., '720p_ar16:9'"]
        ParseRes["Parse Resolution\n(720p → ~921,600 pixels)"]
        ParseAR["Parse Aspect Ratio\n(16:9)"]
        
        Input --> ParseRes
        Input --> ParseAR
        
        ParseRes --> PixelCount["Total Pixel Count"]
        ParseAR --> ARTarget["Target Aspect Ratio"]
        
        PixelCount & ARTarget --> Calc["Calculate Dimensions"]
        
        Calc --> AdjustComp["Adjust for Compression Factor\n(Multiple of 16)"]
        
        AdjustComp --> FinalDim["Final Dimensions\n(e.g., 1280×720)"]
    end
```

Sources: [opensora/datasets/aspect.py:22-55]()

### 3. Dimension Adjustment

The system ensures all dimensions are multiples of the spatial compression factor (set via the `AE_SPATIAL_COMPRESSION` environment variable). During training, it may slightly adjust dimensions to get closer to the target pixel count while maintaining divisibility by the compression factor.

| Resolution Name | Aspect Ratio | Dimensions (h×w) | Total Pixels |
|-----------------|--------------|------------------|--------------|
| 256px           | 16:9         | 192×336          | 64,512       |
| 256px           | 4:3          | 224×304          | 68,096       |
| 256px           | 1:1          | 256×256          | 65,536       |
| 360p            | 16:9         | 368×640          | 235,520      |
| 720p            | 16:9         | 720×1280         | 921,600      |

Sources: [opensora/datasets/aspect.py:30-45]()

## Using Resolutions in Open-Sora

### In the Gradio Web Interface

The Gradio interface provides dropdown menus for selecting resolution and aspect ratio:

```mermaid
flowchart TD
    subgraph "Gradio UI Resolution Selection"
        ResDropdown["Resolution Dropdown\n256px, 360p, 720p, etc."]
        ARDropdown["Aspect Ratio Dropdown\n16:9, 4:3, 1:1, etc."]
        
        ResDropdown & ARDropdown --> UserSelect["User Selection"]
        
        UserSelect --> Format["Format as '{resolution}_ar{aspect}'"]
        
        Format --> Pipeline["Video Generation Pipeline"]
    end
```

Sources: [opensora/datasets/aspect.py:133-139]()

### In Command-Line Inference

When using command-line inference, you can specify the resolution and aspect ratio as parameters:

```
python -m opensora.inference --resolution 720p --aspect_ratio 16:9
```

Or use the combined format:

```
python -m opensora.inference --resolution 720p_ar16:9
```

### Internal Resolution Handling

When Open-Sora processes your resolution specification:

1. It parses the resolution format using `get_num_pexels_from_name()` to determine total pixel count
2. It uses `get_resolution_with_aspect_ratio()` to process the full specification
3. For a specific aspect ratio, it looks up or calculates the corresponding dimensions
4. For training purposes, it may generate dimensions for all supported aspect ratios

```mermaid
flowchart LR
    subgraph "Resolution Handling Components"
        GNPFN["get_num_pexels_from_name()"]
        GRWAR["get_resolution_with_aspect_ratio()"]
        GARD["get_aspect_ratios_dict()"]
        GIS["get_image_size()"]
        GCR["get_closest_ratio()"]
        
        GNPFN --> GRWAR
        GRWAR --> GARD
        GARD --> GIS
        GARD --> GCR
    end
    
    subgraph "Consumer Components"
        Inference["Inference Pipeline"]
        Training["Training Pipeline"]
        Bucketing["Resolution Bucketing"]
        
        GIS --> Inference
        GRWAR --> Inference
        GARD --> Training
        GARD --> Bucketing
    end
```

Sources: [opensora/datasets/aspect.py:80-122](), [opensora/datasets/aspect.py:22-55](), [opensora/datasets/aspect.py:133-139](), [opensora/datasets/aspect.py:125-130]()

## Best Practices

### Choosing Resolutions

1. **Standard video heights**: Use common video heights like 360p, 720p, or 1080p for typical video content
2. **Pixel-based format**: Use pixel-based format (e.g., 256px) when working with the system at a lower level
3. **Aspect ratios**: Choose aspect ratios based on your content and target platform:
   - 16:9 for standard widescreen content
   - 9:16 for mobile-oriented content
   - 1:1 for social media content
   - 4:3 for classic video format

### Performance Considerations

Higher resolutions require significantly more memory and processing time. Consider these guidelines:

| Resolution | Use Case | Memory Requirements | Generation Time |
|------------|----------|---------------------|----------------|
| 256px      | Testing, rapid iteration | Low | Fastest |
| 360p       | Medium quality content | Medium | Moderate |
| 720p       | High quality content | High | Slow |
| 1080p      | Production quality | Very High | Very Slow |

### Default Resolution Bucket Configuration

During training, Open-Sora uses a bucketing approach to handle multiple resolutions and aspect ratios. The buckets are defined based on resolution and number of frames. For inference, only a single resolution and aspect ratio is used.

The `bucket_to_shapes` function converts the bucket configuration into specific shape tuples that define the batch size, channels, number of frames, height, and width for each supported combination.

Sources: [opensora/datasets/aspect.py:142-151]()

## Technical Reference

### Key Functions

| Function | Purpose | File Location |
|----------|---------|---------------|
| `get_aspect_ratios_dict()` | Generates mappings from aspect ratio names to (height, width) dimensions | [opensora/datasets/aspect.py:22-55]() |
| `get_num_pexels_from_name()` | Calculates total pixels from resolution name | [opensora/datasets/aspect.py:67-77]() |
| `get_resolution_with_aspect_ratio()` | Processes combined resolution and aspect ratio specification | [opensora/datasets/aspect.py:80-122]() |
| `get_image_size()` | Gets dimensions for specific resolution and aspect ratio | [opensora/datasets/aspect.py:133-139]() |
| `get_closest_ratio()` | Finds closest predefined aspect ratio | [opensora/datasets/aspect.py:125-130]() |

### Environment Variables

- `AE_SPATIAL_COMPRESSION`: Defines the spatial compression factor for ensuring dimensions are divisible (default: 16)

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/report_01.md](docs/report_01.md)
- [docs/report_02.md](docs/report_02.md)
- [docs/zh_CN/report_v1.md](docs/zh_CN/report_v1.md)
- [opensora/datasets/pin_memory_cache.py](opensora/datasets/pin_memory_cache.py)
- [opensora/utils/misc.py](opensora/utils/misc.py)

</details>



The Training Pipeline in Open-Sora defines the end-to-end process of training the video generation models. This document explains the data preparation, multi-resolution training strategy, progressive training stages, and optimization techniques employed to efficiently train the ST-DiT (Spatio-Temporal Diffusion Transformer) and VAE (Variational Autoencoder) components of the system. For information about the model architectures themselves, see [Architecture](#2), [Video Compression Network (VAE)](#2.1), and [Spatio-Temporal Diffusion Transformer (ST-DiT)](#2.2).

## Data Processing Pipeline

The data processing pipeline is responsible for preparing high-quality video data for training. It includes several stages from raw video acquisition to training-ready data.

```mermaid
flowchart LR
    RawVideo["Raw Video Data"] --> SceneCutting["Scene Cutting"]
    SceneCutting --> Captioning["Captioning with LLaVA/T5"]
    Captioning --> Scoring["Quality Scoring & Filtering"]
    Scoring --> DatasetCreation["Dataset Creation"]
    
    DatasetCreation --> Metadata["Metadata Storage in Parquet"]
    
    subgraph "Data Quality Filters"
        AestheticFilter["Aesthetic Quality Filter"]
        ContentFilter["Content Appropriateness Filter"]
        DurationFilter["Duration Filter"]
        ResolutionFilter["Resolution Filter"]
    end
    
    Scoring --> AestheticFilter & ContentFilter & DurationFilter & ResolutionFilter
```

Sources: [docs/report_02.md:73-76]()

The Open-Sora team has developed an automatic pipeline for data processing that follows similar principles to the SVD (Stable Video Diffusion) approach. The pipeline consists of:

1. **Scene Cutting**: Videos are segmented into coherent scenes
2. **Captioning**: Using models like LLaVA to generate descriptive captions for each video segment
3. **Quality Scoring & Filtering**: Multiple filtering mechanisms to ensure high-quality data
4. **Dataset Management**: Organizing and storing the processed data efficiently

For Open-Sora 1.1, the training used a dataset with 9.7M videos and 2.6M images for pre-training, and 560K videos and 1.6M images for fine-tuning.

Sources: [docs/report_02.md:77-78]()

## Multi-Resolution Bucketing System

The bucketing system is a core component of the training pipeline that enables efficient training across different video resolutions, aspect ratios, and frame lengths.

```mermaid
flowchart TD
    VideoSample["Input Video Sample"] --> ResolutionCheck["Check Resolution, Frame Count, Aspect Ratio"]
    
    ResolutionCheck --> BucketAllocation["Allocate to Appropriate Bucket"]
    
    subgraph "Bucket System"
        Bucket1["Bucket: 144p, 16 frames, 16:9"]
        Bucket2["Bucket: 240p, 16 frames, 16:9"]
        Bucket3["Bucket: 144p, 32 frames, 16:9"] 
        Bucket4["Bucket: 240p, 32 frames, 16:9"]
        Bucket5["Bucket: 480p, 16 frames, 16:9"]
        Bucket6["Bucket: 480p, 16 frames, 4:3"]
        Bucket7["Bucket: 720p, 8 frames, 16:9"]
        OtherBuckets["...Other Resolution/Frame/Aspect Combinations"]
    end
    
    BucketAllocation --> Bucket1 & Bucket2 & Bucket3 & Bucket4 & Bucket5 & Bucket6 & Bucket7 & OtherBuckets
    
    subgraph "Downsampling Logic"
        KeepProbCheck["Apply Resolution Keep Probability"]
        KeepProbCheck --> KeepOriginal["Keep Original Resolution"] & Downsample["Downsample to Lower Resolution"]
    end
    
    BucketAllocation --> KeepProbCheck
    
    BatchFormation["Form Batches Based on Bucket Configuration"]
    Bucket1 & Bucket2 & Bucket3 & Bucket4 & Bucket5 & Bucket6 & Bucket7 & OtherBuckets --> BatchFormation
    
    BatchFormation --> TrainingLoop["Training Loop"]
```

Sources: [docs/report_02.md:30-46]()

### Bucket Configuration

A bucket is defined as a triplet of `(resolution, num_frame, aspect_ratio)`. The system provides pre-defined aspect ratios for different resolutions that cover most common video aspect ratios.

Each bucket has additional attributes:
- **keep_prob**: The probability of keeping a video at its original resolution (with probability `1-keep_prob` it will be downsampled)
- **batch_size**: The specific batch size for that bucket (allows different batch sizes for different resolution/frame combinations)

This configuration allows:
1. Controlled computational cost through selective downsampling
2. Balanced GPU load through bucket-specific batch sizes
3. Support for multi-stage training by adjusting parameters per stage

Sources: [docs/report_02.md:47-54]()

## Progressive Training Strategy

Open-Sora employs a progressive training strategy where the model is trained in multiple stages, starting with lower resolutions and gradually moving to higher resolutions.

```mermaid
flowchart LR
    subgraph "Progressive Training Stages"
        direction TB
        
        subgraph "Stage 1: Low Resolution"
            Stage1A["Step 1: Image Fine-tuning\n6K steps from PixArt-alpha"]
            Stage1B["Step 2: 144p Video Pretraining\n24K steps with gradient checkpointing"]
            Stage1C["Step 3: 144p Continued Training\n40K steps with smaller batch size"]
            Stage1D["Step 4: 144p Stability Improvement\n17K steps with QK-normalization"]
            
            Stage1A --> Stage1B --> Stage1C --> Stage1D
        end
        
        subgraph "Stage 2: Medium Resolution"
            Stage2["240p and 480p Resolution\n22K steps on all pretraining data"]
        end
        
        subgraph "Stage 3: High Resolution"
            Stage3["480p and 720p Resolution\n4K steps on high-quality data"]
        end
        
        Stage1D --> Stage2 --> Stage3
    end
```

Sources: [docs/report_02.md:92-103]()

### Training Stages Detail

The Open-Sora 1.1 training followed this progressive approach:

1. **Preparation**: Fine-tuning with images of different resolutions from PixArt-alpha-1024 checkpoints (6K steps)
2. **Stage 1**: Low-resolution training in multiple steps
   - Step 1: Pretraining with gradient-checkpointing for 24K steps (4 days on 64 H800 GPUs), mostly 240p resolution
   - Step 2: Continued training with smaller batch size without gradient-checkpointing for 40K steps (2 days), mostly 144p resolution
   - Step 3: Stability improvement with QK-normalization for 17K steps (14 hours), mostly 144p resolution
3. **Stage 2**: Medium-resolution training for 22K steps (1 day), mostly 240p and 480p resolution
4. **Stage 3**: High-resolution training for 4K steps (1 day), mostly 480p and 720p resolution on high-quality data

The entire training process required approximately 9 days on 64 H800 GPUs.

Sources: [docs/report_02.md:94-103]()

## Training Loop Implementation

The training loop includes several key components for handling different resolutions, frame counts, and optimizing performance.

```mermaid
flowchart TD
    Start["Training Loop Start"] --> DataLoading["Data Loading from Bucketed Dataset"]
    DataLoading --> VideoProcessing["Video Processing"]
    VideoProcessing --> TextTokenization["Text Tokenization with T5"]
    
    TextTokenization --> BatchFormation["Batch Formation with Same Resolution"]
    
    BatchFormation --> DiffusionSampling["Diffusion Timestep Sampling"]
    DiffusionSampling --> MaskStrategy["Apply Random Mask Strategy (for I2V/V2V)"]
    
    MaskStrategy --> ForwardPass["Model Forward Pass"]
    ForwardPass --> LossComputation["Loss Computation"]
    LossComputation --> Optimization["Optimization Step"]
    
    Optimization --> Logging["Metrics Logging"]
    Logging --> CheckpointSaving["Checkpoint Saving"]
    
    CheckpointSaving --> EpochEnd{{"Epoch End?"}}
    EpochEnd -- "Yes" --> ResampleBuckets["Resample and Reassign Buckets"]
    EpochEnd -- "No" --> DataLoading
    
    ResampleBuckets --> StageEnd{{"Stage End?"}}
    StageEnd -- "Yes" --> IncreaseResolution["Increase Target Resolution"]
    StageEnd -- "No" --> DataLoading
    
    IncreaseResolution --> DataLoading
```

Sources: [docs/report_01.md:18-21](), [docs/report_02.md:92-103]()

### Memory Management

To handle large video tensors efficiently, the training pipeline includes several memory optimization techniques:

1. **Gradient Checkpointing**: Used in early stages to reduce memory usage at the cost of recomputation
2. **Pin Memory Caching**: Optimizes data transfer between CPU and GPU

```python
class PinMemoryCache:
    # Efficiently manages pinned memory allocation for tensor transfer
    # Reduces overhead of repeatedly allocating and freeing pinned memory
```

Sources: [opensora/datasets/pin_memory_cache.py:7-17]()

### Profiling and Monitoring

The training pipeline includes comprehensive profiling and monitoring tools:

```python
# Timer utilities for performance monitoring
class Timer:
    # Tracks elapsed time with CUDA synchronization

class Timers:
    # Manages multiple timers for different training phases

# Memory tracking functions
def log_cuda_memory(stage):
    # Logs current CUDA memory usage

def log_cuda_max_memory(stage):
    # Logs maximum CUDA memory usage
```

Sources: [opensora/utils/misc.py:259-288](), [opensora/utils/misc.py:43-67]()

## Masked Training for Conditional Generation

In addition to text-to-video generation, Open-Sora supports image-to-video and video-to-video generation through a masking strategy implemented during training.

```mermaid
flowchart TD
    Input["Input Video Frames"] --> MaskStrategy["Apply Random Mask Strategy"]
    
    subgraph "Mask Strategies"
        MaskFirst["Unmask First Frame\n(Image-to-Video)"]
        MaskFirstK["Unmask First K Frames\n(Short Video-to-Video)"]
        MaskLast["Unmask Last Frame\n(Reverse Generation)"]
        MaskRandom["Unmask Random Frames\n(Frame Completion)"]
        MaskFirstLast["Unmask First and Last K Frames\n(Middle Generation)"]
    end
    
    MaskStrategy --> MaskFirst & MaskFirstK & MaskLast & MaskRandom & MaskFirstLast
    
    MaskFirst & MaskFirstK & MaskLast & MaskRandom & MaskFirstLast --> ForwardPass["Model Forward Pass"]
    
    ForwardPass --> Loss["Compute Loss"]
    
    subgraph "Implementation"
        SetTimestepZero["Set Timestep to 0 for Unmasked Frames"]
        KeepTimestepT["Keep Timestep T for Masked Frames"]
    end
    
    MaskStrategy --> SetTimestepZero & KeepTimestepT
```

Sources: [docs/report_02.md:57-67]()

During training, different mask strategies are randomly applied with a certain probability (25% in the final stage of Open-Sora 1.1 training). This teaches the model to handle various conditioning scenarios, enabling:

1. **Image-to-video generation**: By conditioning on the first frame
2. **Video extension**: By conditioning on the first K frames
3. **Frame interpolation**: By conditioning on specific frames
4. **Video-to-video editing**: By conditioning on selected frames

Sources: [docs/report_02.md:60-64]()

## Training Configuration

The training configurations for different stages are stored in separate Python files. These files define the bucket configurations, learning rates, optimization parameters, and other training settings.

| Training Stage | Primary Resolution | Duration (steps) | Batch Size | Key Features |
|----------------|-------------------|------------------|------------|--------------|
| Stage 1 | 144p | 81K total | Varies by bucket | QK-normalization, mask ratio 25% |
| Stage 2 | 240p/480p | 22K | Varies by bucket | Higher resolution, all pretraining data |
| Stage 3 | 480p/720p | 4K | Varies by bucket | Highest resolution, high-quality data only |

Sources: [docs/report_02.md:97-101]()

## Challenges and Limitations

The Open-Sora team identified several limitations in their current training pipeline that inform future improvements:

1. **Generation Failures**: For complex content or long token sequences
2. **Noisy Generation**: Especially for longer videos, potentially due to the lack of a temporal VAE
3. **Time Consistency Issues**: Limited temporal coherence due to insufficient training
4. **Human Generation Quality**: Poor quality for human videos due to limited human data
5. **Aesthetic Quality**: Lower aesthetic scores due to incomplete data filtering
6. **Quality Degradation**: For longer video generation

These limitations are being addressed in ongoing development work.

Sources: [docs/report_02.md:106-114]()

---

# Page: Dataset Preparation

# Dataset Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [docs/report_01.md](docs/report_01.md)
- [docs/report_02.md](docs/report_02.md)
- [docs/zh_CN/report_v1.md](docs/zh_CN/report_v1.md)
- [opensora/datasets/__init__.py](opensora/datasets/__init__.py)
- [opensora/datasets/dataloader.py](opensora/datasets/dataloader.py)
- [opensora/datasets/datasets.py](opensora/datasets/datasets.py)
- [opensora/datasets/read_video.py](opensora/datasets/read_video.py)
- [opensora/datasets/sampler.py](opensora/datasets/sampler.py)
- [opensora/datasets/utils.py](opensora/datasets/utils.py)

</details>



## Purpose and Scope

This document details the dataset preparation process for training Open-Sora models. It covers data formats, preprocessing steps, dataset configurations, and optimization techniques used to efficiently handle large-scale video datasets with varying resolutions, frame rates, and aspect ratios. For information about the multi-resolution training strategy using these datasets, see [Multi-Resolution Training Strategy](#5.2).

## Dataset Formats and Requirements

Open-Sora supports various data formats for training, with different configurations depending on the training stage and requirements.

### Supported Data Formats

- **Video formats**: MP4, AVI, MOV, MKV
- **Image formats**: Standard image formats (PNG, JPG, etc.)
- **Dataset indexing**: CSV and Parquet files

### Dataset Metadata Requirements

Each dataset entry should have the following metadata:

| Field | Description | Required |
| ----- | ----------- | -------- |
| path | Path to video or image file | Yes |
| text | Caption or description | Yes |
| num_frames | Number of frames in video | For videos only |
| height | Height of video/image | Yes |
| width | Width of video/image | Yes |
| fps | Frames per second | For videos only |
| aspect_ratio | Width/height ratio | Yes |
| resolution | Resolution category | Yes |

Sources: [opensora/datasets/datasets.py:1-316](), [opensora/datasets/utils.py:1-420]()

## Data Processing Pipeline

The data processing pipeline consists of several stages that transform raw video data into training-ready datasets.

```mermaid
flowchart TD
    subgraph "Data Processing Pipeline"
        A["Raw Video Data"] --> B["Scene Cutting"]
        B --> C["Captioning"]
        C --> D["Quality Scoring"]
        D --> E["Filtering"]
        E --> F["Dataset Management"]
        F --> G["Parquet/CSV Generation"]
    end

    subgraph "Quality Scoring Components"
        D1["VMAF Motion Score"] --> D
        D2["Aesthetic Score"] --> D
        D3["Content Quality Score"] --> D
    end

    subgraph "Caption Sources"
        C1["LLaVA Model"] --> C
        C2["T5 Model"] --> C
        C3["Existing Captions"] --> C
    end
```

Sources: [docs/report_02.md:72-78]()

### Scene Cutting

Videos are split into individual scenes to ensure temporal coherence. Scene changes are detected based on frame-to-frame differences or using dedicated scene detection algorithms.

### Captioning

Open-Sora uses automated captioning systems to generate high-quality descriptions:

1. **LLaVA-based captioning**: Multi-frame captioning using vision-language models
2. **T5-based refinement**: Enhancing and standardizing caption quality
3. **Existing captions**: For datasets with pre-existing high-quality captions

### Scoring and Filtering

Several metrics are used to filter and prioritize data:

1. **VMAF motion scores**: Quantifies the amount of motion in videos
2. **Aesthetic scoring**: Rates the visual quality of content
3. **Content quality**: Filters inappropriate or low-quality content

The scoring helps maintain a balanced and high-quality dataset, especially for fine-tuning stages.

Sources: [docs/report_02.md:72-78](), [opensora/datasets/datasets.py:143-146]()

## Dataset Configuration

Open-Sora implements several dataset classes to handle different data types and training scenarios.

```mermaid
classDiagram
    class "TextDataset" {
        +data_path: str
        +tokenize_fn: callable
        +fps_max: int
        +to_efficient()
        +getitem(index)
    }
    
    class "VideoTextDataset" {
        +transform_name: str
        +bucket_class: str
        +rand_sample_interval: int
        +get_image(index, height, width)
        +get_video(index, num_frames, height, width, sampling_interval)
    }
    
    class "CachedVideoTextDataset" {
        +cached_video: bool
        +cached_text: bool
        +return_latents_path: bool
        +get_latents(path)
        +get_conditioning_latents(index)
    }
    
    TextDataset <|-- VideoTextDataset
    VideoTextDataset <|-- CachedVideoTextDataset
```

Sources: [opensora/datasets/datasets.py:99-315]()

### Text Dataset

The `TextDataset` class provides basic functionality for text-conditioned generation:

- Loads text captions and associated metadata
- Supports tokenization for text encoder
- Handles FPS capping and sampling interval calculation
- Memory-efficient loading via EfficientParquet

### Video-Text Dataset

The `VideoTextDataset` extends `TextDataset` to include video loading:

- Supports both image and video inputs
- Applies transformations (center crop, resizing, etc.)
- Handles temporal sampling based on target frame count
- Returns properly formatted tensors for model conditioning

### Cached Dataset

The `CachedVideoTextDataset` adds caching capabilities:

- Pre-computes and loads latent representations
- Caches tokenized text to reduce CPU overhead
- Optimizes memory usage during training

Sources: [opensora/datasets/datasets.py:99-315]()

## Multi-Resolution Training Support

Open-Sora implements a bucket-based system for handling different video resolutions, aspect ratios, and frame counts.

```mermaid
flowchart TD
    subgraph "Bucket-based Data Management"
        A["Dataset Entries"] --> B["Group by Resolution/Frame Count/Aspect Ratio"]
        B --> C["Apply KeepProbability"]
        C --> D1["144p Buckets"]
        C --> D2["240p Buckets"]
        C --> D3["480p Buckets"]
        C --> D4["720p Buckets"]
        
        D1 --> E["Assign Batch Size"]
        D2 --> E
        D3 --> E
        D4 --> E
        
        E --> F["Create Batch Samples"]
    end
    
    subgraph "Resolution Handling"
        G["High-Resolution Video"] -- "Keep (keep_prob)" --> H["Original Resolution"]
        G -- "Downsample (1-keep_prob)" --> I["Lower Resolution"]
    end
```

Sources: [opensora/datasets/sampler.py:65-342](), [docs/report_02.md:28-54]()

### Bucket-based Sampling

The bucket system groups videos with similar properties to optimize batch processing:

1. **Bucket definition**: Each bucket represents a combination of (resolution, frame count, aspect ratio)
2. **Sample allocation**: Each dataset sample is assigned to the appropriate bucket
3. **Batch formation**: Samples from the same bucket are batched together for efficient processing
4. **Access ordering**: Buckets are accessed in a randomized order to balance training

### Resolution Keep Probability

To manage computational resources, high-resolution videos can be downsampled based on a configurable probability:

- Each resolution bucket has a `keep_prob` parameter
- With probability `keep_prob`, a video keeps its original resolution
- With probability `1-keep_prob`, a video is downsampled to a lower resolution

This mechanism enables progressive training, where the model first learns temporal relationships at lower resolutions before handling higher resolutions.

### Batch Size Configuration

Different resolution buckets can have different batch sizes to balance memory usage:

- Lower resolution buckets use larger batch sizes
- Higher resolution buckets use smaller batch sizes

This approach ensures efficient GPU utilization across varying content sizes.

Sources: [opensora/datasets/sampler.py:65-342](), [docs/report_02.md:28-54]()

## Video Transformation Pipeline

Open-Sora includes various transformation operations to prepare video data for training.

```mermaid
flowchart LR
    subgraph "Video Transformation Pipeline"
        A["Raw Video"] --> B["Temporal Sampling"]
        B --> C["Spatial Transformation"]
        C --> D["Normalization"]
        D --> E["Tensor Formatting"]
    end
    
    subgraph "Temporal Sampling Options"
        B1["Random Crop"] --> B
        B2["Uniform Sampling"] --> B
        B3["Frame Interval Selection"] --> B
    end
    
    subgraph "Spatial Transformation Options"
        C1["Center Crop"] --> C
        C2["Resize Crop"] --> C
        C3["Random Sized Crop"] --> C
    end
```

Sources: [opensora/datasets/utils.py:85-170](), [opensora/datasets/datasets.py:188-244]()

### Temporal Sampling

Videos are sampled in the temporal dimension to match the target frame count:

1. **Random temporal crop**: Selects a continuous segment of frames
2. **Frame interval**: Controls sampling density (e.g., every 2nd or 3rd frame)
3. **FPS capping**: Limits maximum frame rate for consistent temporal information

### Spatial Transformations

Several spatial transformations are available:

1. **Center crop**: Crops from the center, then scales to target size
2. **Resize crop**: Resizes while maintaining aspect ratio, then crops
3. **Random sized crop**: Randomly crops different regions for data augmentation

All transformations ensure that the output shape matches the model's expected input dimensions.

Sources: [opensora/datasets/utils.py:85-170](), [opensora/datasets/datasets.py:188-244]()

## Dataloading and Optimization

Open-Sora implements custom data loading optimizations to handle large video datasets efficiently.

```mermaid
flowchart TD
    subgraph "Dataloader Architecture"
        A["Dataset"] --> B["Sampler"]
        B --> C["Worker Processes"]
        C --> D["Pin Memory Thread"]
        D --> E["GPU Training"]
    end
    
    subgraph "Memory Optimization"
        F["EfficientParquet"] --> A
        G["Sharded Storage"] --> F
        H["Pin Memory Cache"] --> D
    end
    
    subgraph "Distributed Training"
        I["DistributedSampler"] --> B
        J["Global Batch Coordination"] --> I
    end
```

Sources: [opensora/datasets/dataloader.py:36-207](), [opensora/datasets/datasets.py:81-97]()

### Memory Efficiency Techniques

Several techniques reduce memory usage during training:

1. **EfficientParquet**: Loads metadata in memory while keeping large text fields on disk
2. **Sharded storage**: Distributes dataset across multiple files for parallel access
3. **Lazy loading**: Reads video data only when needed
4. **Tensor chunking**: Processes large videos in manageable chunks

### Pin Memory Optimization

Custom pin memory handling improves GPU transfer performance:

1. **Targeted pinning**: Only pins the video tensors, not the entire batch
2. **Cache reuse**: Maintains a pool of pinned memory buffers
3. **Custom thread coordination**: Optimizes the pinning process for video data

### Distributed Training Support

The dataloader includes support for distributed training:

1. **Distributed sampler**: Divides data among different processes
2. **Bucket synchronization**: Ensures consistent bucket allocation across nodes
3. **State tracking**: Maintains training state for resumption

These optimizations allow efficient training on large video datasets with varying resolutions and frame counts.

Sources: [opensora/datasets/dataloader.py:36-207](), [opensora/datasets/sampler.py:33-64]()

## Example Dataset Preparation Workflow

Below is an end-to-end example of preparing a dataset for Open-Sora training:

1. **Collect raw videos** from sources like Pexels, HD-VG-130M, or custom collections
2. **Process videos** through scene cutting to obtain coherent clips
3. **Generate captions** using LLaVA or other vision-language models
4. **Score and filter** content based on quality metrics
5. **Create dataset index** in CSV or Parquet format with all required metadata
6. **Configure bucket settings** for multi-resolution training
7. **Set up dataloader** with appropriate workers and memory settings

This workflow ensures high-quality, diverse data for training Open-Sora models across various resolutions and temporal scales.

Sources: [docs/report_02.md:72-90]()

---

# Page: Multi-Resolution Training Strategy

# Multi-Resolution Training Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/report_01.md](docs/report_01.md)
- [docs/report_02.md](docs/report_02.md)
- [docs/zh_CN/report_v1.md](docs/zh_CN/report_v1.md)
- [opensora/datasets/bucket.py](opensora/datasets/bucket.py)

</details>



## Purpose and Scope

This document explains the multi-resolution training strategy implemented in Open-Sora, which allows the model to handle videos of varying durations, resolutions, and aspect ratios. This approach is critical for creating a versatile video generation model capable of producing high-quality outputs across different video formats.

This page covers the bucketing system, progressive training stages, and implementation details of the multi-resolution training pipeline. For information about dataset preparation and processing, see [Dataset Preparation](#5.1), and for specifics on VAE training, refer to [VAE Training](#5.3).

## Multi-Resolution Training Overview

Open-Sora implements a multi-resolution training strategy to enable the model to handle videos of different resolutions, aspect ratios, frame counts, and frame rates. This approach follows a bucketing methodology, where videos are grouped into predefined "buckets" based on their characteristics.

The multi-resolution approach provides several key benefits:
- Improved framing and composition in generated videos
- Enhanced sampling flexibility across different video formats
- Better generalization to various video configurations
- More efficient training by processing similar-sized videos together

```mermaid
flowchart TD
    subgraph "Multi-Resolution Training System"
        direction TB
        RawVideo["Raw Video"]
        VideoBuckets["Video Buckets"]
        Training["Training Process"]
        
        RawVideo -->|"Resolution, Frame Count, Aspect Ratio"| BucketSelector["Bucket Selector"]
        BucketSelector -->|"Dynamically Assigned"| VideoBuckets
        VideoBuckets -->|"Resolution-Specific Batches"| Training
        
        subgraph "Bucket Selection Logic"
            direction TB
            ResCheck["Resolution Check"]
            FrameCheck["Frame Count Check"]
            AspectCheck["Aspect Ratio Check"]
            KeepProbCheck["Keep Probability Check"]
            
            ResCheck --> FrameCheck
            FrameCheck --> AspectCheck
            AspectCheck --> KeepProbCheck
        end
        
        BucketSelector --- Bucket["Bucket Class"]
        Bucket --- BucketSelection["Bucket Selection Logic"]
    end
```

Sources: [docs/report_02.md:28-44](opensora/datasets/bucket.py), [opensora/datasets/bucket.py:1-139]()

## Bucketing System

The bucketing system is a key component that sorts videos into predefined groups ("buckets") with similar properties. Each bucket is a triplet of `(resolution, num_frame, aspect_ratio)` that dictates how videos are processed during training.

### Bucket Configuration Structure

The bucketing system is implemented through a hierarchical configuration structure:

```mermaid
classDiagram
    class BucketConfig {
        +dict resolution_configs
    }
    
    class ResolutionConfig {
        +string resolution_name
        +dict frame_configs
    }
    
    class FrameConfig {
        +int frame_count
        +tuple(float, int) keep_prob_and_batch_size
        +dict aspect_ratios
    }
    
    BucketConfig "1" -- "*" ResolutionConfig: contains
    ResolutionConfig "1" -- "*" FrameConfig: contains
```

Sources: [opensora/datasets/bucket.py:11-69]()

### Bucket Selection Process

When processing a video for training, the system:

1. Analyzes the video's dimensions (H×W), frame count (T), and frame rate (fps)
2. Finds the most appropriate bucket based on resolution hierarchy
3. Applies downsampling based on bucket's keep_probability
4. Assigns the video to a batch according to the bucket's batch size

```mermaid
flowchart TD
    Video["Input Video (T, H, W, FPS)"] --> ResolutionCheck["Check if resolution\n≥ bucket resolution * 0.8"]
    ResolutionCheck -->|"No"| NextBucket["Try next smaller\nresolution bucket"]
    ResolutionCheck -->|"Yes"| FrameCheck["Check if frame count\n≥ bucket frame count"]
    
    FrameCheck -->|"No"| NextFrameBucket["Try next smaller\nframe count bucket"]
    FrameCheck -->|"Yes"| RandCheck["Apply keep_prob\nrandom check"]
    
    RandCheck -->|"Failed (Downsample)"| Downsample["Downsample to\nlower resolution"]
    RandCheck -->|"Passed"| AspectCheck["Find closest\naspect ratio"]
    
    AspectCheck --> AssignBucket["Assign to\n(resolution, frames, aspect)\nbucket"]
    
    Downsample --> TryAgain["Retry bucket\nassignment"]
```

Sources: [opensora/datasets/bucket.py:72-124](), [docs/report_02.md:48-52]()

## Keep Probability and Dynamic Downsampling

The `keep_prob` parameter is crucial for managing computational resources while training with multi-resolution data. For each resolution and frame count combination:

- `keep_prob` determines the likelihood that a video will be kept at its original resolution
- With probability `1-keep_prob`, a video will be downsampled to a lower resolution
- This allows for training on high-resolution content while managing computational load

Example of the downsampling mechanism:

```
For a 720p video with keep_prob=0.3 for 720p bucket:
- 30% chance: Keep at 720p resolution
- 70% chance: Downsample to lower resolution (e.g., 480p)
```

Sources: [docs/report_02.md:52-54](), [opensora/datasets/bucket.py:106-122]()

## Progressive Training Strategy

Open-Sora employs a progressive training strategy with multiple stages, gradually increasing resolution and complexity:

| Stage | Primary Resolutions | Focus | Purpose |
|-------|---------------------|-------|---------|
| 1     | 144p                | Temporal knowledge | Learn basic motion and temporal relationships |
| 2     | 240p, 480p          | Visual details     | Enhance visual quality with moderate resolution |
| 3     | 480p, 720p          | High fidelity      | Refine details at higher resolutions |

Each stage builds upon knowledge from the previous stage, with training configurations tailored to each resolution level.

```mermaid
flowchart LR
    Stage1["Stage 1:\n144p\nTemporal Learning"] --> Stage2["Stage 2:\n240p/480p\nVisual Enhancement"] --> Stage3["Stage 3:\n480p/720p\nHigh Fidelity"]
    
    subgraph "Configuration Changes"
        direction TB
        KeepProb["keep_prob increases\nfor higher resolutions"]
        BatchSize["batch_size decreases\nfor higher resolutions"]
        OptState["Optimizer state\ntransferred between stages"]
    end
```

Sources: [docs/report_02.md:96-102]()

## Implementation Details

### Bucket Class

The `Bucket` class in [opensora/datasets/bucket.py]() is the core implementation of the bucketing system:

- Initializes with a bucket configuration dictionary
- Provides methods to determine the appropriate bucket for a video
- Calculates tensor dimensions (T, H, W) for videos in each bucket
- Manages batch sizes and keep probabilities for different resolutions

Key method `get_bucket_id` determines which bucket a video belongs to based on its dimensions, frame count, and other attributes.

Sources: [opensora/datasets/bucket.py:11-139]()

### Bucket Configuration Example

A typical bucket configuration structure follows hierarchical organization:

```python
bucket_config = {
    "resolution_name": {  # e.g., "720p"
        frame_count: (keep_prob, batch_size),  # e.g., 16: (0.3, 4)
        # More frame count entries...
    },
    # More resolution entries...
}
```

For progressive training, `keep_prob` values typically:
- Start low for high resolutions in early stages (e.g., 0.1 for 720p)
- Increase in later stages (e.g., 0.5 for 720p)
- Are higher for lower resolutions (e.g., 0.9 for 144p)

Sources: [docs/report_02.md:96-102](), [opensora/datasets/bucket.py:11-35]()

## Training Workflow with Multi-Resolution Strategy

The complete training workflow with multi-resolution strategy involves:

```mermaid
flowchart TD
    DataLoad["Data Loading"] --> BucketAssign["Bucket Assignment"]
    BucketAssign --> ShuffleBuckets["Shuffle Within Buckets"]
    ShuffleBuckets --> BatchFormation["Batch Formation\n(Resolution-Specific)"]
    BatchFormation --> DownsampleCheck["Apply keep_prob\nDownsampling"]
    DownsampleCheck --> TrainingLoop["Training Loop"]
    
    subgraph "Stage Progression"
        Stage1Config["Stage 1 Config:\n- High keep_prob for low res\n- Low keep_prob for high res"]
        Stage2Config["Stage 2 Config:\n- Increased keep_prob\nfor medium res"]
        Stage3Config["Stage 3 Config:\n- Increased keep_prob\nfor high res"]
        
        Stage1Config --> Stage2Config
        Stage2Config --> Stage3Config
    end
    
    Stage1Config -.-> BucketAssign
    Stage2Config -.-> BucketAssign
    Stage3Config -.-> BucketAssign
```

Sources: [docs/report_02.md:96-102](), [docs/report_02.md:28-54]()

## Benefits and Limitations

### Benefits

- Enables the model to handle variable durations, resolutions, and aspect ratios
- More efficient use of computational resources through progressive training
- Better generalization across different video formats
- Improved composition and framing in generated videos

### Limitations and Challenges

- Balancing batch sizes and learning rates across different resolutions
- Managing computational resources when training with high-resolution content
- Ensuring consistent quality across different resolution buckets
- Potential issues with unbalanced data distribution across buckets

Sources: [docs/report_02.md:104-114]()

## Conclusion

The multi-resolution training strategy is a crucial component of Open-Sora that enables the generation of high-quality videos across different formats. By combining bucketing with progressive training and dynamic downsampling, the system efficiently handles diverse video resolutions, aspect ratios, and frame counts while managing computational resources effectively.

---

# Page: VAE Training

# VAE Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opensora/models/__init__.py](opensora/models/__init__.py)
- [opensora/models/vae/discriminator.py](opensora/models/vae/discriminator.py)
- [opensora/models/vae/losses.py](opensora/models/vae/losses.py)
- [opensora/models/vae/utils.py](opensora/models/vae/utils.py)

</details>



This document outlines the training process for the Variational Autoencoder (VAE) component in Open-Sora. The VAE serves as the video compression network, transforming raw video data into a compact latent representation and back, enabling efficient processing by the ST-DiT diffusion model. For information about the overall VAE architecture, see [Video Compression Network (VAE)](#2.1).

## VAE Training Overview

```mermaid
flowchart TD
    subgraph "VAE Training Pipeline"
        VideoData["Input Video Data"] --> VAEEncoder["VAE Encoder"]
        VAEEncoder --> LatentRep["Latent Representation"]
        LatentRep --> VAEDecoder["VAE Decoder"]
        VAEDecoder --> ReconVideo["Reconstructed Video"]
        ReconVideo --> LossCalc["Loss Calculation"]
        VideoData --> LossCalc
        LossCalc --> Optimization["Optimization Step"]
        Optimization --> ModelUpdate["Update VAE Parameters"]
    end

    subgraph "Loss Components"
        ReconLoss["Reconstruction Loss (L1)"]
        PerceptLoss["Perceptual Loss (LPIPS)"]
        KLLoss["KL Divergence Loss"]
        DiscLoss["Discriminator Loss"]
        
        ReconLoss & PerceptLoss & KLLoss & DiscLoss --> TotalLoss["Total VAE Loss"]
    end

    LossCalc --> ReconLoss
    LossCalc --> PerceptLoss
    LossCalc --> KLLoss
    LossCalc --> DiscLoss
    TotalLoss --> Optimization
```

Sources: [opensora/models/vae/losses.py:86-153](), [opensora/models/vae/utils.py:112-151]()

## VAE Loss Components

The VAE training utilizes a combination of multiple loss functions to achieve high-quality video compression and reconstruction:

| Loss Component | Purpose | Implementation |
|----------------|---------|----------------|
| Reconstruction Loss | Ensures pixel-level accuracy | L1 loss between original and reconstructed video |
| Perceptual Loss | Captures perceptual similarity | LPIPS (Learned Perceptual Image Patch Similarity) |
| KL Divergence | Regularizes the latent space | Enforces latent distribution close to standard normal |
| Discriminator Loss | Improves visual quality | Adversarial loss using 3D PatchGAN discriminator |

### VAE Loss Implementation

The primary loss calculation is handled by the `VAELoss` class which combines reconstruction loss, perceptual loss, and KL divergence:

```mermaid
classDiagram
    class VAELoss {
        +logvar: Parameter
        +kl_weight: float
        +perceptual_loss_fn: LPIPS
        +perceptual_loss_weight: float
        +forward(video, recon_video, posterior): dict
    }
    
    class LPIPS {
        +Perceptual similarity measurement
    }
    
    class DiagonalGaussianDistribution {
        +mean: Tensor
        +logvar: Tensor
        +std: Tensor
        +var: Tensor
        +sample(): Tensor
        +kl(): Tensor
        +mode(): Tensor
    }
    
    VAELoss --> LPIPS: uses
    VAELoss ..> DiagonalGaussianDistribution: processes
```

Sources: [opensora/models/vae/losses.py:86-153](), [opensora/models/vae/utils.py:112-151]()

During training, the VAE loss calculation:

1. Computes L1 reconstruction loss between original and reconstructed video
2. Calculates perceptual loss using LPIPS
3. Combines these into the negative log-likelihood loss
4. Adds KL divergence weighted by `kl_weight` parameter

The implementation reshapes video tensors from `(batch, channels, time, height, width)` to `(batch*time, channels, height, width)` format for efficient processing.

## Adversarial Training Components

The VAE is also trained with adversarial components to improve visual quality.

### Generator Loss

The `GeneratorLoss` class manages the generator component of adversarial training:

```mermaid
flowchart LR
    subgraph "GeneratorLoss"
        FakeLogits["Discriminator Predictions\non Fake Data"] --> GLoss["Generator Loss"]
        NLLLoss["NLL Loss"] --> AdaptiveWeight["Adaptive Weight Calculation"]
        LastLayer["Last Layer Parameters"] --> AdaptiveWeight
        GLoss --> AdaptiveWeight
        AdaptiveWeight --> WeightedGLoss["Weighted Generator Loss"]
        DiscFactor["Discriminator Factor"] --> WeightedGLoss
    end
```

Sources: [opensora/models/vae/losses.py:156-189]()

Key features of the generator loss:
- Uses adaptive weight calculation to balance reconstruction and adversarial objectives
- Includes a discriminator factor that increases over time based on training step
- Helps the VAE generate more realistic video reconstructions

### Discriminator Architecture

The discriminator used in adversarial training is a 3D PatchGAN discriminator:

```mermaid
flowchart TD
    subgraph "NLayerDiscriminator3D"
        Input["Input Video"] --> Conv1["Conv3D + LeakyReLU"]
        Conv1 --> Blocks["Multiple Conv3D Blocks\nwith BatchNorm, LeakyReLU, Dropout"]
        Blocks --> FinalConv["Final Conv3D Layer"]
        FinalConv --> Output["Patch-level Real/Fake Predictions"]
    end
```

Sources: [opensora/models/vae/discriminator.py:29-97]()

The discriminator architecture:
- Uses 3D convolutions to process spatio-temporal video data
- Incorporates batch normalization, LeakyReLU activation, and dropout for stability
- Produces patch-level predictions rather than a single scalar output
- Follows the PatchGAN approach, classifying if each N×N×N patch is real or fake

## Latent Space Management

The VAE training uses a diagonal Gaussian distribution to model the latent space:

```mermaid
classDiagram
    class DiagonalGaussianDistribution {
        +parameters: Tensor
        +mean: Tensor
        +logvar: Tensor
        +std: Tensor
        +var: Tensor
        +deterministic: bool
        +sample(): Tensor
        +kl(): Tensor
        +mode(): Tensor
    }
```

Sources: [opensora/models/vae/utils.py:112-151]()

Key aspects of the latent space management:
- Splits network output parameters into mean and log-variance
- Clamps log-variance for numerical stability (-30.0 to 20.0)
- Provides sampling method for generating latent vectors during training
- Calculates KL divergence against standard normal distribution or another distribution
- Supports deterministic mode which disables sampling (used during inference)

## Memory Optimization Techniques

To handle large video tensors during training, several memory optimization techniques are employed:

1. **Chunked Operations**: Large tensors are split into smaller chunks for operations like convolution and pooling
2. **Channel Chunking**: Divides operations along the channel dimension for memory-efficient processing
3. **Custom Padding**: Specialized padding functions for 3D convolutions

```mermaid
flowchart TD
    subgraph "Memory Optimization"
        LargeTensor["Large Video Tensor"] --> NuMelCheck["Check tensor size\nvs NUMEL_LIMIT"]
        NuMelCheck -->|Under limit| StandardOp["Standard Operation"]
        NuMelCheck -->|Over limit| ChunkCalc["Calculate optimal\nnumber of chunks"]
        ChunkCalc --> SplitChunks["Split tensor into chunks"]
        SplitChunks --> ProcessChunks["Process each chunk separately"]
        ProcessChunks --> CombineResults["Combine chunk results"]
    end
```

Sources: [opensora/models/vae/utils.py:8-215]()

The chunking mechanism:
- Sets a numerical limit (`NUMEL_LIMIT`) to determine when chunking is needed
- Calculates the optimal number of chunks based on tensor size and operation type
- Applies the operation to each chunk independently
- Combines the results efficiently to minimize memory usage

## Discriminator Loss Types

The VAE training supports multiple discriminator loss types:

| Loss Type | Description | Implementation |
|-----------|-------------|----------------|
| Hinge Loss | Uses a maximum margin approach | `hinge_d_loss` function |
| Vanilla Loss | Standard GAN loss | `vanilla_d_loss` function |
| WGAN-GP Loss | Wasserstein GAN with gradient penalty | `wgan_gp_loss` function |

Sources: [opensora/models/vae/losses.py:9-26](), [opensora/models/vae/losses.py:192-223]()

The discriminator loss implementation:
- Supports different loss functions depending on the training configuration
- Includes a `disc_factor` parameter that controls when adversarial training begins
- Uses weight adoption to gradually increase the importance of the discriminator loss

By combining these various loss components and optimization techniques, the VAE training process produces a video compression model that effectively balances reconstruction quality, perceptual similarity, and computational efficiency.

---

# Page: System Optimization

# System Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opensora/datasets/pin_memory_cache.py](opensora/datasets/pin_memory_cache.py)
- [opensora/models/vae/discriminator.py](opensora/models/vae/discriminator.py)
- [opensora/models/vae/utils.py](opensora/models/vae/utils.py)
- [opensora/utils/misc.py](opensora/utils/misc.py)

</details>



This document outlines the various optimization techniques implemented in Open-Sora to improve performance, memory efficiency, and computational throughput. It focuses on how the system handles large video tensors, manages memory, supports distributed training, and leverages profiling tools to identify bottlenecks.

For information about model architecture optimizations, see [Architecture](#2), [Video Compression Network (VAE)](#2.1), and [Spatio-Temporal Diffusion Transformer (ST-DiT)](#2.2).

## Memory Management Techniques

Open-Sora implements several memory management strategies to handle the memory-intensive nature of video generation.

### Tensor Chunking

Video generation models must process large 4D tensors (batch × channels × height × width × frames), which can easily exceed GPU memory capacity. Open-Sora addresses this by implementing tensor chunking operations that break large operations into smaller, memory-manageable chunks.

```mermaid
flowchart LR
    subgraph "Tensor Chunking Operations"
        Input["Large Input Tensor"] --> SplitOp["Split into N Chunks"]
        SplitOp --> Chunk1["Chunk 1"]
        SplitOp --> Chunk2["Chunk 2"]
        SplitOp --> ChunkN["Chunk N..."]
        
        Chunk1 --> Operation1["Process Chunk"]
        Chunk2 --> Operation2["Process Chunk"]
        ChunkN --> OperationN["Process Chunk"]
        
        Operation1 --> Result1["Result 1"]
        Operation2 --> Result2["Result 2"]
        OperationN --> ResultN["Result N..."]
        
        Result1 & Result2 & ResultN --> Concat["Concatenate Results"]
        Concat --> Output["Final Output Tensor"]
    end
```

Key chunked operations include:

1. **Chunked 1D Average Pooling**: Breaks large tensors into chunks for memory-efficient pooling
   - Implementation: `chunked_avg_pool1d` [opensora/models/vae/utils.py:15-29]()

2. **Chunked Interpolation**: Performs interpolation operations in chunks
   - Implementation: `chunked_interpolate` [opensora/models/vae/utils.py:32-44]()

3. **Channel Chunked 3D Convolution**: Splits convolutional operations along the channel dimension
   - Implementation: `channel_chunk_conv3d` [opensora/models/vae/utils.py:65-109]() 
   - Class implementation: `ChannelChunkConv3d` [opensora/models/vae/utils.py:153-190]()

Sources: [opensora/models/vae/utils.py]()

### Memory Monitoring

Open-Sora includes utilities for tracking and logging memory usage during model training and inference:

```mermaid
flowchart TD
    subgraph "Memory Monitoring System"
        TrainingLoop["Training Loop"] --> MemCheck["Memory Check Points"]
        
        subgraph "Memory Logging Functions"
            LogCuda["log_cuda_memory()"]
            LogCudaMax["log_cuda_max_memory()"]
            GetProcess["get_process_mem()"]
            GetTotal["get_total_mem()"]
            PrintMem["print_mem()"]
        end
        
        MemCheck --> LogCuda
        MemCheck --> LogCudaMax
        
        LogCuda --> MemLog["Memory Usage Logs"]
        LogCudaMax --> MemLog
        GetProcess --> MemLog
        GetTotal --> MemLog
        
        MemLog --> Analysis["Performance Analysis"]
    end
```

Key functions:
- `log_cuda_memory(stage)`: Logs current CUDA memory usage [opensora/utils/misc.py:43-53]()
- `log_cuda_max_memory(stage)`: Logs maximum CUDA memory allocated and reserved [opensora/utils/misc.py:56-67]()
- `get_process_mem()`: Returns process memory in GB [opensora/utils/misc.py:424-426]()
- `get_total_mem()`: Returns total system memory usage in GB [opensora/utils/misc.py:429-430]()
- `print_mem(prefix)`: Prints memory usage information [opensora/utils/misc.py:433-438]()

Sources: [opensora/utils/misc.py]()

### Pinned Memory Cache

Open-Sora utilizes a pinned memory cache to speed up CPU-to-GPU data transfers. Pinned memory (page-locked memory) allows for asynchronous data transfers, improving data loading throughput.

```mermaid
flowchart LR
    subgraph "PinMemoryCache System"
        Tensor["CPU Tensor"] --> GetPin["get()"]
        GetPin --> CacheCheck{"Cache Available?"}
        CacheCheck -->|"Yes"| ReuseCache["Reuse Pinned Memory"]
        CacheCheck -->|"No"| AllocNew["Allocate New Pinned Memory"]
        ReuseCache & AllocNew --> PinnedTensor["Pinned Tensor"]
        PinnedTensor --> DataLoader["DataLoader"]
        DataLoader --> GPU["GPU Processing"]
        GPU --> Done["Processing Complete"]
        Done --> Remove["remove()"]
        Remove --> FreePinnedMem["Free Pinned Memory"]
    end
```

The `PinMemoryCache` class [opensora/datasets/pin_memory_cache.py:7-76]() implements:

- Pre-allocation of pinned memory buffers
- Reuse of existing buffers when possible
- Memory management to avoid fragmentation
- Tracking of hit rate and memory usage statistics

Key methods:
- `get(tensor)`: Returns a pinned version of the input tensor
- `remove(output_tensor)`: Releases the corresponding cache tensor

Sources: [opensora/datasets/pin_memory_cache.py]()

## Computational Optimization

### Distributed Training Support

Open-Sora supports distributed training through ColossalAI integration:

```mermaid
flowchart TD
    subgraph "Distributed Training Architecture"
        Model["Open-Sora Model"] --> Distributed["Distributed Training"]
        
        subgraph "Distributed Operations"
            AllReduceMean["all_reduce_mean()"]
            AllReduceSum["all_reduce_sum()"]
            DistCoordinator["DistCoordinator"]
        end
        
        Distributed --> AllReduceMean & AllReduceSum
        AllReduceMean & AllReduceSum --> Sync["Synchronized Results"]
        DistCoordinator --> Barrier["Synchronization Barriers"]
    end
```

Key distributed training components:
- `all_reduce_mean`: Reduces tensors across processes and computes mean [opensora/utils/misc.py:158-161]()
- `all_reduce_sum`: Reduces tensors across processes and computes sum [opensora/utils/misc.py:164-166]()
- Integration with ColossalAI's `DistCoordinator` for coordination between processes

Sources: [opensora/utils/misc.py]()

### Model Parameter Efficiency

The system includes utilities to track and optimize model parameter counts:

- `get_model_numel(model)`: Returns total and trainable parameter counts [opensora/utils/misc.py:75-91]()
- `log_model_params(model)`: Logs parameter statistics for a model [opensora/utils/misc.py:94-104]()
- `format_numel_str(numel)`: Formats parameter numbers in human-readable format (B/M/K) [opensora/utils/misc.py:112-132]()

These tools help developers monitor model size and identify opportunities for parameter optimization.

Sources: [opensora/utils/misc.py]()

## Profiling and Benchmarking

Open-Sora includes comprehensive profiling tools to identify performance bottlenecks and optimize critical code paths.

### Timer System

```mermaid
flowchart TD
    subgraph "Timing System"
        TrainingLoop["Training Loop"] --> CreateTimers["Create Timers Object"]
        CreateTimers --> TimerStart["Timer Start"]
        TimerStart --> Operation["Operation Execution"]
        Operation --> TimerEnd["Timer End"]
        TimerEnd --> LogTiming["Log Timing Data"]
        
        subgraph "Timer Classes"
            Timer["Timer Class"]
            Timers["Timers Collection"]
        end
        
        TimerStart --> Timer
        CreateTimers --> Timers
    end
```

The system provides:

- `Timer` class: Measures execution time for code blocks [opensora/utils/misc.py:259-287]()
- `Timers` class: Manages multiple timers and provides aggregated statistics [opensora/utils/misc.py:290-312]()
- Support for synchronization barriers to ensure accurate timing in distributed settings

Example usage pattern:
```python
timers = Timers(record_time=True)
with timers["forward_pass"]:
    model_output = model(input_data)
```

Sources: [opensora/utils/misc.py]()

### NVIDIA Nsight Systems Integration

Open-Sora provides built-in support for NVIDIA Nsight Systems profiling through:

- `NsysRange`: For marking code regions in profiler traces [opensora/utils/misc.py:325-334]()
- `NsysProfiler`: For configuring and running Nsight Systems profiling [opensora/utils/misc.py:337-377]()

This enables detailed performance analysis including:
- CUDA kernel execution times
- Memory operations
- CPU/GPU synchronization points
- Custom NVTX ranges for code section analysis

Sources: [opensora/utils/misc.py]()

### PyTorch Profiler Integration

For more detailed Python and PyTorch-specific profiling, Open-Sora includes the `ProfilerContext` class [opensora/utils/misc.py:380-421]() which:

- Wraps PyTorch's native profiler
- Supports profile scheduling with wait/warmup/active phases
- Exports results to TensorBoard
- Configures CPU and CUDA activity tracking

Sources: [opensora/utils/misc.py]()

## VAE Optimization Techniques

Open-Sora's Video Compression Network (VAE) implements specific optimizations for efficient video processing.

### 3D PatchGAN Discriminator

The VAE employs a specialized discriminator architecture to improve training quality and efficiency:

```mermaid
flowchart LR
    subgraph "NLayerDiscriminator3D Architecture"
        Input["Input Video"] --> Conv1["Initial Conv3D + LeakyReLU"]
        
        subgraph "Discriminator Layers"
            Layer1["Layer 1: Conv3D + Norm + LeakyReLU + Dropout"]
            Layer2["Layer 2: Conv3D + Norm + LeakyReLU + Dropout"]
            LayerN["...Additional Layers..."]
            FinalLayer["Final Layer: Conv3D"]
        end
        
        Conv1 --> Layer1
        Layer1 --> Layer2
        Layer2 --> LayerN
        LayerN --> FinalLayer
        FinalLayer --> Output["Discrimination Scores"]
    end
```

Key features:
- Implements a 3D PatchGAN discriminator for video quality assessment
- Uses stride of 2 for first two layers, then (1,2,2) for subsequent layers to balance temporal and spatial resolution reduction
- Incorporates dropout for regularization
- Initialized with special weight initialization scheme

Implementation: `NLayerDiscriminator3D` [opensora/models/vae/discriminator.py:29-97]()

Sources: [opensora/models/vae/discriminator.py]()

### Specialized 3D Convolution Operations

The VAE implements specialized convolution operations for memory-efficient video processing:

- `PadConv3D`: Handles temporal padding for boundary frames [opensora/models/vae/utils.py:218-250]()
- `ChannelChunkPadConv3D`: Combines padding and chunking for large tensors [opensora/models/vae/utils.py:253-257]()
- Custom padding functions: `pad_for_conv3d` and `pad_for_conv3d_kernel_3x3x3` for efficient tensor padding [opensora/models/vae/utils.py:194-215]()

Sources: [opensora/models/vae/utils.py]()

### Diagonal Gaussian Distribution

The VAE uses a `DiagonalGaussianDistribution` class [opensora/models/vae/utils.py:112-151]() for efficient latent space modeling:

- Implements sampling from a diagonal Gaussian with controlled numerical stability
- Optimized KL divergence computation
- Clamped logvar values for training stability

Sources: [opensora/models/vae/utils.py]()

## Summary

Open-Sora implements multiple optimization techniques to handle the computational and memory challenges of video generation:

| Optimization Category | Key Techniques | Benefits |
|----------------------|----------------|----------|
| Memory Management | Tensor chunking, Pinned memory cache, Memory monitoring | Reduces GPU memory usage, Improves data transfer speed |
| Computational | Distributed training, Parameter efficiency | Enables training on multiple GPUs, Optimizes model size |
| Profiling | Timers, NVIDIA Nsys, PyTorch profiler | Identifies performance bottlenecks |
| VAE-specific | 3D PatchGAN, Specialized convolutions, Diagonal Gaussian | Improves video quality, Memory efficiency |

These optimizations work together to enable the training and inference of high-quality video generation models with reasonable computational resources.

---

# Page: Advanced Conditioning Techniques

# Advanced Conditioning Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/report_01.md](docs/report_01.md)
- [docs/report_02.md](docs/report_02.md)
- [docs/report_03.md](docs/report_03.md)
- [docs/zh_CN/report_v1.md](docs/zh_CN/report_v1.md)
- [gradio/app.py](gradio/app.py)
- [opensora/datasets/video_transforms.py](opensora/datasets/video_transforms.py)

</details>



This page documents the various conditioning methods supported by Open-Sora for controlling video generation. These techniques allow users to guide the model's output beyond basic text prompts, including image-to-video generation, video-to-video editing, and utilizing aesthetic and motion scores. For information about the model architecture itself, see [Architecture](#2), and for training processes, see [Training Pipeline](#5).

## Conditioning Overview

Open-Sora supports multiple conditioning approaches that can dramatically influence the generated content. The system is designed to handle several conditioning signals that guide the diffusion process during sampling.

```mermaid
flowchart TD
    subgraph "Conditioning Signals"
        TextPrompt["Text Prompt"]
        ReferenceImage["Reference Image"]
        ReferenceVideo["Reference Video"]
        AestheticScore["Aesthetic Score"]
        MotionScore["Motion Score"]
        CameraMotion["Camera Motion"]
        Resolution["Resolution & Aspect Ratio"]
    end

    subgraph "Conditioning Processing"
        TextEncoder["T5 Text Encoder"]
        ImageEncoder["Image Processor"]
        VideoEncoder["Video Processor"]
        MaskStrategy["Masking Strategy"]
        ScoreProcessor["Score Processor"]
    end

    subgraph "Generation System"
        STDiT["ST-DiT Model"]
        Scheduler["Diffusion Scheduler"]
        VAE["Video Decoder (VAE)"]
    end

    TextPrompt --> TextEncoder
    ReferenceImage --> ImageEncoder
    ReferenceVideo --> VideoEncoder
    AestheticScore --> ScoreProcessor
    MotionScore --> ScoreProcessor
    CameraMotion --> ScoreProcessor
    Resolution --> STDiT

    TextEncoder --> STDiT
    ImageEncoder --> MaskStrategy
    VideoEncoder --> MaskStrategy
    ScoreProcessor --> TextEncoder
    MaskStrategy --> STDiT

    STDiT --> Scheduler
    Scheduler --> VAE
    VAE --> Output["Generated Video"]
```

Sources: [gradio/app.py:237-461](), [docs/report_02.md:57-71](), [docs/report_03.md:117-129]()

## Text Conditioning

Text conditioning is the most basic form of guidance, where a natural language description is used to specify the desired video content. Open-Sora uses a T5 text encoder to convert text prompts into embedding vectors that guide the diffusion process.

### Text Preprocessing and Enhancement

Text prompts can be processed in multiple ways:

1. **Basic preprocessing**: Cleans and tokenizes text using the T5 tokenizer
2. **Prompt refinement**: Uses OpenAI's API to enhance prompts for better quality outputs
3. **Score embedding**: Automatically appends aesthetic and motion scores to the prompt

```mermaid
flowchart LR
    subgraph "Text Processing Pipeline"
        direction TB
        RawPrompt["Raw Text Prompt"]
        
        subgraph "Prompt Processing"
            Split["Split Prompt"]
            Refine["Refine with GPT (Optional)"]
            AppendScore["Append Scores"]
            T5Process["T5 Preprocessing"]
            Merge["Merge Prompt"]
        end
        
        Embedding["Text Embeddings"]
        Conditioning["Diffusion Conditioning"]
        
        RawPrompt --> Split
        Split --> Refine
        Refine --> AppendScore
        AppendScore --> T5Process
        T5Process --> Merge
        Merge --> Embedding
        Embedding --> Conditioning
    end
```

The text conditioning supports advanced features such as:

- Extending T5 token length from 120 to 200 tokens
- Appending scores and camera motion descriptions
- Dynamic prompt refinement through OpenAI's API

Sources: [gradio/app.py:350-388](), [README.md:256-262](), [docs/report_02.md:25-26]()

## Image Conditioning

Image-to-video generation allows users to animate a still image by providing it as a reference. The system treats the image as the first frame and generates subsequent frames that extend the image into a coherent video.

### Image Conditioning Pipeline

```mermaid
flowchart TD
    subgraph "Image-to-Video Pipeline"
        UploadImage["Upload Reference Image"]
        PrepImage["Prepare Image"]
        MaskSetup["Setup Mask Strategy '0'"]
        EncodedLatent["Encoded Latent"]
        MaskedLatent["Masked Latent"]
        Diffusion["Diffusion Process"]
        DecodedVideo["Decoded Video"]
        
        UploadImage --> PrepImage
        PrepImage --> EncodedLatent
        EncodedLatent --> MaskedLatent
        MaskSetup --> MaskedLatent
        MaskedLatent --> Diffusion
        Diffusion --> DecodedVideo
    end
```

When an image is provided as conditioning, a special masking strategy is applied where the first frame (index 0) is unmasked and preserved during the diffusion process. This ensures the generated video starts from the provided image.

Sources: [gradio/app.py:296-298](), [docs/report_02.md:57-67]()

## Video Conditioning

Video conditioning supports tasks like video extension and video-to-video editing. Similar to image conditioning, it uses masking strategies to preserve portions of the input video.

### Video Conditioning Methods

- **Video extension**: Generates additional frames that continue from an existing video
- **Video-to-video editing**: Modifies an existing video while preserving certain aspects
- **Connecting videos**: Creates transitions between different video clips

The implementation involves more complex masking strategies where multiple frames can be preserved at different positions.

Sources: [docs/report_02.md:58-71](), [README.md:94-95](), [README.md:220-236]()

## Masking Strategies

Masking is a key technique that enables Open-Sora to support various conditioning types. By selectively masking portions of the latent space, the model can preserve certain parts of the input while generating new content for the masked regions.

### Mask Strategies for Different Conditioning Types

```mermaid
flowchart TD
    subgraph "Mask Strategy Implementation"
        CondType["Conditioning Type"]
        TextOnly["Text-to-Video"]
        ImageCond["Image-to-Video"]
        VideoCond["Video-to-Video"]
        
        MaskNone["No Mask (None)"]
        MaskFirst["Mask '0' (First Frame)"]
        MaskComplex["Complex Mask Strategy"]
        
        ApplyMask["Apply Mask to Latents"]
        Diffusion["Diffusion Process"]
        
        CondType -->|"Text only"| TextOnly
        CondType -->|"With reference image"| ImageCond
        CondType -->|"With reference video"| VideoCond
        
        TextOnly --> MaskNone
        ImageCond --> MaskFirst
        VideoCond --> MaskComplex
        
        MaskNone --> ApplyMask
        MaskFirst --> ApplyMask
        MaskComplex --> ApplyMask
        
        ApplyMask --> Diffusion
    end
```

The masking strategy is represented as a string format that indicates which frames should be unmasked (preserved) during diffusion. For example, a mask strategy of "0" means the first frame is preserved.

### Mask Configuration Format

Masking strategies in Open-Sora follow a flexible configuration format that allows for precise control over which frames are preserved:

```
[start1:end1:stride1],[start2:end2:stride2],...
```

Where:
- `start`: Starting frame index
- `end`: Ending frame index (exclusive)
- `stride`: Step size between frames

For example:
- `0` preserves only the first frame (image-to-video)
- `0:5` preserves the first 5 frames
- `0:10:2` preserves frames 0, 2, 4, 6, 8
- `0,20:25` preserves frame 0 and frames 20 through 24

This flexible mechanism allows for advanced techniques like keyframe-based generation and video editing.

Sources: [gradio/app.py:286-301](), [docs/report_02.md:57-71](), [docs/report_02.md:57-71]()

## Score-Based Conditioning

Open-Sora incorporates score-based conditioning to provide additional control over the generated content. These scores are appended to the text prompt during processing.

### Aesthetic Score Conditioning

Aesthetic scores indicate the desired visual quality of the generated video. The system supports several aesthetic levels:

| Aesthetic Level | Description |
| --------------- | ----------- |
| Terrible | Lowest quality setting |
| Very Poor | Below average quality |
| Poor | Below average quality |
| Fair | Average quality |
| Good | Above average quality |
| Very Good | High quality |
| Excellent | Highest quality setting |

### Motion Score Conditioning

Motion scores control the level of movement in the generated video:

| Motion Level | Description |
| ------------ | ----------- |
| Very Low | Minimal movement |
| Low | Subtle movement |
| Fair | Average movement |
| High | Significant movement |
| Very High | Extensive movement |
| Extremely High | Maximum movement |

These scores are incorporated into the prompt as follows:

```
[Original Caption] aesthetic score: 5.5, motion score: 10, camera motion: pan left.
```

Sources: [gradio/app.py:651-667](), [docs/report_03.md:117-127](), [README.md:241-245]()

## Camera Motion Conditioning

Open-Sora supports specific camera motion styles that can be requested through conditioning:

| Camera Motion | Description |
| ------------- | ----------- |
| Pan Right | Camera moves horizontally to the right |
| Pan Left | Camera moves horizontally to the left |
| Tilt Up | Camera angles upward |
| Tilt Down | Camera angles downward |
| Zoom In | Camera moves closer to the subject |
| Zoom Out | Camera moves away from the subject |
| Static | No camera movement |

Camera motion is detected from video clips during training and can be explicitly requested during inference.

Sources: [gradio/app.py:669-674](), [docs/report_03.md:127-128]()

## Technical Implementation

The implementation of these conditioning techniques involves several key components in the codebase:

### Conditioning Data Flow

```mermaid
flowchart TD
    subgraph "Inference Pipeline"
        PrepInputs["Prepare Inputs"]
        LoadModels["Load Models (VAE, T5, STDiT)"]
        ConditionProcess["Process Conditions"]
        MaskGeneration["Generate Masks"]
        Sampling["Diffusion Sampling"]
        Decoding["VAE Decoding"]
        SaveOutput["Save Output"]
        
        PrepInputs --> LoadModels
        LoadModels --> ConditionProcess
        ConditionProcess --> MaskGeneration
        MaskGeneration --> Sampling
        Sampling --> Decoding
        Decoding --> SaveOutput
    end
    
    subgraph "Condition Processing Functions"
        TextPrep["text_preprocessing()"]
        ExtractJSON["extract_json_from_prompts()"]
        CollectRefs["collect_references_batch()"]
        PrepRefMask["prep_ref_and_mask()"]
        SplitPrompt["split_prompt()"]
        RefinePrompt["refine_prompts_by_openai()"]
        AppendScore["append_score_to_prompts()"]
        MergePrompt["merge_prompt()"]
    end
    
    ConditionProcess --> TextPrep
    ConditionProcess --> ExtractJSON
    ConditionProcess --> CollectRefs
    ConditionProcess --> PrepRefMask
    ConditionProcess --> SplitPrompt
    ConditionProcess --> RefinePrompt
    ConditionProcess --> AppendScore
    ConditionProcess --> MergePrompt
```

The key components for implementing conditioning include:

1. **Text Encoder**: Processes text prompts using the T5 model
2. **Reference Processing**: Handles reference images or videos
3. **Mask Application**: Applies masking strategies to the latent representation
4. **Scheduler**: Controls the diffusion process using the conditioning signals

Sources: [gradio/app.py:220-497]()

## Extending Conditioning Capabilities

Implementing custom conditioning approaches in Open-Sora involves:

1. Defining the conditioning type in the configuration
2. Implementing the appropriate masking strategy
3. Processing the conditioning signal (e.g., reference image)
4. Applying the conditioning during the diffusion process

This extensible framework allows researchers to experiment with new conditioning approaches.

In practice, users can combine multiple conditioning techniques (text, image, scores) to achieve fine-grained control over the generated content.

Sources: [README.md:236-274](), [docs/report_02.md:57-71](), [docs/report_03.md:117-129]()