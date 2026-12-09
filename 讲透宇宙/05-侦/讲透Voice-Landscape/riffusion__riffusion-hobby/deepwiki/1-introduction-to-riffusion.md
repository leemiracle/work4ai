<!-- source: DeepWiki mcp.deepwiki.com · repo riffusion/riffusion-hobby · page 1 Introduction to Riffusion · fetched 2026-12-09 -->

# Introduction to Riffusion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

Riffusion is an open-source library for real-time music and audio generation using stable diffusion technology. This document provides a high-level overview of the Riffusion system, explaining its core components, capabilities, and architecture. For installation instructions, please see [Installation Guide](#1.1), and for detailed technical architecture, refer to [System Architecture](#1.2).

Sources: [README.md:9-20]()

## What is Riffusion?

Riffusion transforms text prompts into musical audio by applying stable diffusion technology to audio spectrograms. The system operates by generating or modifying spectrogram images (visual representations of audio frequencies over time), which are then converted back into listenable audio. This enables several key capabilities:

- Text-to-audio generation: Create music from descriptive text prompts
- Audio-to-audio transformation: Modify existing audio using text guidance
- Audio interpolation: Smoothly transition between different musical styles
- Audio splitting: Separate audio into instrumental stems

Sources: [README.md:9-20]()

## System Architecture

Riffusion consists of three main layers: core components, user interfaces, and deployment integrations.

```mermaid
graph TD
    subgraph "Core Components"
        riffPipeline["RiffusionPipeline"]
        specConverter["SpectrogramConverter"]
        specImageConverter["SpectrogramImageConverter"]
    end
    
    subgraph "User Interfaces"
        cli["Command Line Interface"]
        streamlitUI["Streamlit Web App"]
        flaskAPI["Flask API Server"]
    end
    
    subgraph "Deployment Integrations"
        baseten["Baseten Integration"]
        replicate["Replicate Integration"]
    end
    
    riffPipeline --- specConverter
    specConverter --- specImageConverter
    
    cli --> riffPipeline
    cli --> specImageConverter
    
    streamlitUI --> riffPipeline
    streamlitUI --> specImageConverter
    
    flaskAPI --> riffPipeline
    flaskAPI --> specImageConverter
    
    baseten --> flaskAPI
    replicate --> riffPipeline
```

**Diagram: High-level Architecture of Riffusion**

Sources: [README.md:15-20]()

## Core Components

### RiffusionPipeline

The RiffusionPipeline is the central machine learning component that handles text-to-spectrogram generation. It extends the stable diffusion pipeline with functionality for:

- Text prompt processing and embedding
- Prompt interpolation (blending between different prompts)
- Image conditioning and manipulation
- Diffusion model execution

```mermaid
graph LR
    subgraph "RiffusionPipeline"
        textEncoder["CLIP Text Encoder"]
        unet["UNet"]
        vae["VAE"]
        scheduler["Scheduler"]
    end
    
    subgraph "Inputs"
        promptA["Prompt A"]
        promptB["Prompt B"] 
        alpha["Alpha"]
        seedImage["Seed Image"]
    end
    
    subgraph "Outputs"
        spectrogramImage["Spectrogram Image"]
    end
    
    promptA --> textEncoder
    promptB --> textEncoder
    textEncoder --> unet
    
    seedImage --> vae
    vae -->|"Latents"| unet
    alpha --> unet
    
    unet -->|"Denoised Latents"| vae
    scheduler --> unet
    vae --> spectrogramImage
```

**Diagram: RiffusionPipeline Data Flow**

Sources: [README.md:15]()

### Spectrogram Conversion

The spectrogram conversion components handle transformations between audio and image representations:

- **SpectrogramConverter**: Converts between audio waveforms and mel-scale amplitudes
- **SpectrogramImageConverter**: Handles the conversion between mel-scale amplitudes and RGB images

```mermaid
graph LR
    subgraph "Audio to Image"
        audioFile["Audio File"] --> spectrogram["SpectrogramConverter"] 
        spectrogram --> melAmplitudes["Mel Amplitudes"]
        melAmplitudes --> imageConverter["SpectrogramImageConverter"]
        imageConverter --> spectrogramImage["Spectrogram Image"]
    end
    
    subgraph "Image to Audio"
        spectrogramImage2["Spectrogram Image"] --> imageConverter2["SpectrogramImageConverter"]
        imageConverter2 --> melAmplitudes2["Mel Amplitudes"]
        melAmplitudes2 --> spectrogram2["SpectrogramConverter\n(with Griffin-Lim)"]
        spectrogram2 --> audioFile2["Audio File"]
    end
    
    params["SpectrogramParams"] -->|"Configures"| spectrogram
    params -->|"Configures"| spectrogram2
    params -->|"Stored in EXIF"| spectrogramImage
```

**Diagram: Audio-Spectrogram Conversion Process**

Sources: [README.md:16]()

## User Interfaces

Riffusion provides three main ways to interact with the system:

### Command Line Interface

The CLI offers direct commands for common tasks like converting between audio and spectrogram images.

```
python -m riffusion.cli [command] [options]
```

Available commands include:
- `image-to-audio`: Convert spectrogram images to audio
- `audio-to-image`: Convert audio files to spectrogram images
- `sample-clips`: Generate audio clips from models
- `print-exif`: Extract metadata from spectrogram images

Sources: [README.md:104-122]()

### Streamlit Web Application

The interactive "Riffusion Playground" provides a web-based GUI for experimenting with different capabilities:

```
python -m riffusion.streamlit.playground
```

The playground includes pages for:
- Text-to-audio generation
- Audio-to-audio transformation
- Audio interpolation
- Audio splitting

Sources: [README.md:123-134]()

### Flask API Server

For programmatic access, Riffusion provides a Flask server that exposes model inference via API:

```
python -m riffusion.server --host 127.0.0.1 --port 3013
```

The API accepts JSON inputs specifying prompt parameters and returns generated spectrogram images and audio.

Sources: [README.md:136-181]()

## Data Flow

The following diagram illustrates how data flows through the Riffusion system:

```mermaid
graph TD
    subgraph "User Input"
        textPrompt["Text Prompt"]
        audioFile["Audio File"]
    end
    
    subgraph "Processing Pipeline"
        riffusionPipeline["RiffusionPipeline"]
        spectrogramConverter["SpectrogramConverter"]
    end
    
    subgraph "Output"
        spectrogramImage["Spectrogram Image"]
        audioOutput["Audio Output"]
    end
    
    textPrompt -->|"Text-to-Audio"| riffusionPipeline
    riffusionPipeline --> spectrogramImage
    spectrogramImage --> spectrogramConverter
    spectrogramConverter --> audioOutput
    
    audioFile -->|"Audio-to-Audio"| spectrogramConverter
    spectrogramConverter -->|"Creates"| spectrogramImage
    spectrogramImage -->|"Modified by"| riffusionPipeline
    riffusionPipeline -->|"New Spectrogram"| spectrogramConverter
    spectrogramConverter -->|"Transformed Audio"| audioOutput
```

**Diagram: Data Flow in Riffusion**

Sources: [README.md:15-16]()

## System Requirements

Riffusion supports multiple backends:

| Backend | Description | Performance |
|---------|-------------|-------------|
| CPU | Available on all systems | Slow, not suitable for real-time generation |
| CUDA | NVIDIA GPUs | Fast, recommended for real-time generation |
| MPS | Apple Silicon | Supported, but some operations fall back to CPU |

For real-time audio generation (creating audio in less than 5 seconds), a high-performance GPU such as an NVIDIA 3090 or A10G is recommended.

Dependencies include:
- Python 3.9 or 3.10
- PyTorch with CUDA support (for GPU acceleration)
- FFmpeg (for audio format support beyond WAV)
- Various Python packages (diffusers, flask, streamlit, etc.)

Sources: [README.md:68-102](), [requirements.txt:1-20]()

## Related Resources

- [Web app repository](https://github.com/riffusion/riffusion-app)
- [Model checkpoint on Hugging Face](https://huggingface.co/riffusion/riffusion-model-v1)

For more detailed information about specific aspects of Riffusion, please refer to:
- [Installation Guide](#1.1) for setup instructions
- [System Architecture](#1.2) for detailed technical architecture
- [Core Components](#2) for in-depth explanations of the technical components
- [User Interfaces](#3) for comprehensive documentation on using Riffusion

Sources: [README.md:22-24]()

---

