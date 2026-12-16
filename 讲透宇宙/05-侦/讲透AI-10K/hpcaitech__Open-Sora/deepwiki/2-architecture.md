<!-- source: DeepWiki mcp.deepwiki.com · repo hpcaitech/Open-Sora · page 2 Architecture · fetched 2026-11-19 -->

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

