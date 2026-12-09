<!-- source: DeepWiki mcp.deepwiki.com · repo riffusion/riffusion-hobby · page 2 Core Components · fetched 2026-12-09 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [riffusion/datatypes.py](riffusion/datatypes.py)

</details>



This document provides an overview of the main technical components that power the Riffusion system. These core components form the foundation that enables Riffusion's audio generation and transformation capabilities. For more detailed information about specific components, see [RiffusionPipeline](#2.1), [Spectrogram Conversion](#2.2), and [Audio Processing and Manipulation](#2.3).

## Component Overview

Riffusion's architecture centers around three key components that work together to enable text-to-audio and audio-to-audio generation:

1. **RiffusionPipeline**: The main machine learning pipeline that handles the diffusion model processing
2. **Spectrogram Converter**: Converts between audio data and spectrogram representations
3. **Spectrogram Image Converter**: Translates between spectrogram data and visual images

These components provide the essential functionality upon which all of Riffusion's interfaces and extensions are built.

## Component Architecture

The following diagram illustrates how the core components relate to each other architecturally:

```mermaid
graph TD
    subgraph "Core Components"
        RP["RiffusionPipeline"]
        SC["SpectrogramConverter"]
        SIC["SpectrogramImageConverter"]
    end
    
    RP -->|"Uses"| SC
    SC -->|"Converts to/from"| SIC
    
    subgraph "Interfaces"
        CLI["Command Line Interface"]
        StreamlitUI["Streamlit Web UI"]
        FlaskServer["Flask API Server"]
    end
    
    CLI -->|"Uses"| RP
    CLI -->|"Uses"| SC
    StreamlitUI -->|"Uses"| RP
    StreamlitUI -->|"Uses"| SC
    FlaskServer -->|"Uses"| RP
    FlaskServer -->|"Uses"| SC
```

Sources: System Architecture Diagram

## Data Flow

The following diagram illustrates how data flows through the core components in both main use cases of Riffusion:

```mermaid
graph LR
    subgraph "Inputs"
        TP["TextPrompt"]
        SI["SeedImage"]
        AF["AudioFile"]
    end
    
    subgraph "Core Processing"
        RP["RiffusionPipeline"]
        SC["SpectrogramConverter"]
        SIC["SpectrogramImageConverter"]
    end
    
    subgraph "Outputs"
        SpectrogramImage["SpectrogramImage"]
        AudioOutput["AudioOutput"]
    end
    
    %% Text to Audio Flow
    TP -->|"InferenceInput"| RP
    SI -->|"Input"| RP
    RP -->|"Generate"| SpectrogramImage
    SpectrogramImage -->|"Convert"| SIC
    SIC -->|"Process"| SC
    SC -->|"Produce"| AudioOutput
    
    %% Audio to Audio Flow
    AF -->|"Process"| SC
    SC -->|"Convert"| SIC
    SIC -->|"Produce"| SpectrogramImage
    SpectrogramImage -->|"Transform"| RP
```

Sources: Data Flow Diagram

## RiffusionPipeline

The RiffusionPipeline is the central machine learning component responsible for generating and transforming spectrogram images based on text prompts. It integrates several ML model components into a cohesive pipeline:

```mermaid
graph LR
    subgraph "RiffusionPipeline"
        TE["CLIP Text Encoder"]
        UN["UNet"]
        VAE["VAE"]
        SCH["Scheduler"]
    end
    
    subgraph "Inputs"
        PA["Prompt A"]
        PB["Prompt B"]
        AL["Alpha"]
        SI["Seed Image"]
        MI["Mask Image"]
    end
    
    subgraph "Internal Processing"
        TEMB["Text Embeddings"]
        IEMB["Interpolated Embeddings"]
        IL["Image Latents"]
        NL["Noisy Latents"]
        DL["Denoised Latents"]
    end
    
    subgraph "Output"
        GSI["Generated Spectrogram Image"]
    end
    
    PA -->|"Encode"| TE
    PB -->|"Encode"| TE
    TE -->|"Generate"| TEMB
    TEMB -->|"Interpolate"| IEMB
    AL -->|"Control"| IEMB
    
    SI -->|"Encode"| VAE
    VAE -->|"Convert to"| IL
    IL -->|"Add noise"| NL
    
    IEMB -->|"Guide"| UN
    NL -->|"Input"| UN
    SCH -->|"Control"| UN
    UN -->|"Output"| DL
    MI -.->|"Optional mask"| DL
    
    DL -->|"Decode"| VAE
    VAE -->|"Generate"| GSI
```

The RiffusionPipeline's process:
1. Takes text prompts and converts them to embeddings using CLIP
2. Optionally interpolates between two different text embeddings
3. Processes seed images into latent representations
4. Adds noise to the latents based on the diffusion process
5. Applies the UNet model to denoise the latents guided by the text embeddings
6. Decodes the resulting latents back into spectrogram images

For detailed implementation, see [RiffusionPipeline](#2.1).

Sources: Core ML Pipeline Architecture Diagram

## Spectrogram Conversion System

The spectrogram conversion system handles the bidirectional transformation between audio data and spectrogram images:

```mermaid
graph TD
    subgraph "AudioToSpectrogram"
        AS["Audio Segment"] -->|"SpectrogramConverter"| MA["Mel Amplitudes"]
        MA -->|"Image Processing"| SI["Spectrogram Image"]
    end
    
    subgraph "SpectrogramToAudio"
        SI2["Spectrogram Image"] -->|"Image Processing"| MA2["Mel Amplitudes"]
        MA2 -->|"Griffin-Lim Algorithm"| WF["Waveform"]
        WF -->|"SpectrogramConverter"| AS2["Audio Segment"]
        FIL["Audio Filters"] -.->|"Optional"| AS2
    end
    
    subgraph "Configuration"
        SP["SpectrogramParams"]
    end
    
    SP -->|"Configures"| AS
    SP -->|"Configures"| SI2
    SP -->|"Stored in"| EX["Image EXIF Metadata"]
    EX -->|"Retrieved from"| SI2
```

The spectrogram conversion system provides:
1. **Audio to Spectrogram Image**: Converts audio data to mel spectrograms and then to visual images
2. **Spectrogram Image to Audio**: Extracts mel spectrogram data from images and reconstructs audio using the Griffin-Lim algorithm
3. **Parameter Preservation**: Stores conversion parameters in image EXIF metadata to ensure consistent bidirectional conversion

For detailed information about the spectrogram conversion process, see [Spectrogram Conversion](#2.2).

Sources: Audio Processing Pipeline Diagram

## Core Data Types

Riffusion uses several key data structures to facilitate communication between components:

### PromptInput

The `PromptInput` class represents parameters for one endpoint of the interpolation process:

| Field | Type | Description |
|-------|------|-------------|
| prompt | str | Text prompt fed into CLIP model |
| seed | int | Random seed for denoising |
| negative_prompt | Optional[str] | Negative prompt to avoid (optional) |
| denoising | float | Denoising strength (default: 0.75) |
| guidance | float | Classifier-free guidance strength (default: 7.0) |

### InferenceInput

The `InferenceInput` class defines parameters for a complete model run:

| Field | Type | Description |
|-------|------|-------------|
| start | PromptInput | Starting point of interpolation |
| end | PromptInput | Ending point of interpolation |
| alpha | float | Interpolation amount [0,1] |
| num_inference_steps | int | Diffusion steps (default: 50) |
| seed_image_id | str | Base image ID (default: "og_beat") |
| mask_image_id | Optional[str] | Mask image ID (optional) |

### InferenceOutput

The `InferenceOutput` class represents the response from the model inference:

| Field | Type | Description |
|-------|------|-------------|
| image | str | base64 encoded spectrogram image as JPEG |
| audio | str | base64 encoded audio clip as MP3 |
| duration_s | float | Audio duration in seconds |

Sources: [riffusion/datatypes.py:1-74]()

## Integration with User Interfaces

The core components are utilized by various user interfaces, each serving different interaction patterns:

```mermaid
graph TD
    subgraph "Core Components"
        RP["RiffusionPipeline"]
        SC["SpectrogramConverter"] 
        SIC["SpectrogramImageConverter"]
    end
    
    subgraph "User Interfaces"
        CLI["Command Line Interface"]
        StreamlitUI["Streamlit Web UI"]
        FlaskServer["Flask API Server"]
    end
    
    RP ---|"Used by"| CLI
    RP ---|"Used by"| StreamlitUI
    RP ---|"Used by"| FlaskServer
    
    SC ---|"Used by"| CLI
    SC ---|"Used by"| StreamlitUI
    SC ---|"Used by"| FlaskServer
    
    SIC ---|"Used by"| CLI
    SIC ---|"Used by"| StreamlitUI
    SIC ---|"Used by"| FlaskServer
```

For more information about the user interfaces, see [User Interfaces](#3).

Sources: Overall System Architecture Diagram

---

