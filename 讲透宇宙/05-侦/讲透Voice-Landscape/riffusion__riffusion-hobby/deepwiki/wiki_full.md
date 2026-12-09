# Page: Introduction to Riffusion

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

# Page: Installation Guide

# Installation Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [riffusion/py.typed](riffusion/py.typed)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This guide provides detailed instructions for installing and setting up the Riffusion project locally. It covers environment setup, dependency installation, backend configuration, and troubleshooting common issues. For information about running the installed system, see [Command Line Interface](#3.1), [Streamlit Web Application](#3.2), or [Running the Server](#4.1).

## System Requirements

- Python 3.9 or 3.10 (tested and verified in CI)
- FFmpeg (for audio formats other than WAV)
- Hardware options:
  - CPU (supported but slow)
  - NVIDIA GPU with CUDA support (recommended for real-time generation)
  - Apple Silicon for MPS backend (with some limitations)

## Installation Process Overview

```mermaid
flowchart TD
    A["Set up Python Environment"] --> B["Install Python Dependencies"]
    B --> C["Install System Dependencies\n(FFmpeg)"]
    C --> D["Configure Backends\n(CPU/CUDA/MPS)"]
    D --> E["Verify Installation"]
```

Sources: [README.md:39-63]()

## Python Environment Setup

It's highly recommended to set up a virtual Python environment to avoid dependency conflicts:

### Using Conda (Recommended)

```bash
conda create --name riffusion python=3.9
conda activate riffusion
```

### Using Virtualenv

```bash
python -m venv riffusion-env
source riffusion-env/bin/activate  # On Windows: riffusion-env\Scripts\activate
```

Sources: [README.md:42-47]()

## Installing Dependencies

### Python Dependencies

Install all required Python packages:

```bash
python -m pip install -r requirements.txt
```

This installs the following key components:

```mermaid
graph TD
    subgraph "PythonDependencies"
        DiffusersPackage["diffusers==0.9.0\nStable Diffusion implementation"]
        TorchPackages["torch, torchaudio, torchvision\nTensor operations"]
        WebPackages["flask, flask_cors\nAPI server components"]
        UIPackage["streamlit>=1.18.0\nWeb interface toolkit"]
        AudioPackages["pydub, soundfile, sox\nAudio processing utilities"]
    end
    
    subgraph "CodeModules"
        RiffusionPipeline["RiffusionPipeline\nCore ML pipeline class"]
        SpectrogramConverter["SpectrogramConverter\nAudio-image conversion"]
        APIServer["server.py\nREST API implementation"]
        CommandLine["cli.py\nCommand line interface"]
        WebInterface["streamlit/playground.py\nInteractive web app"]
    end
    
    DiffusersPackage --> RiffusionPipeline
    TorchPackages --> RiffusionPipeline
    TorchPackages --> SpectrogramConverter
    AudioPackages --> SpectrogramConverter
    WebPackages --> APIServer
    UIPackage --> WebInterface
    
    RiffusionPipeline --> CommandLine
    RiffusionPipeline --> APIServer
    RiffusionPipeline --> WebInterface
    SpectrogramConverter --> CommandLine
    SpectrogramConverter --> APIServer
    SpectrogramConverter --> WebInterface
```

Sources: [requirements.txt:1-21](), [README.md:49-52]()

### System Dependencies: FFmpeg

To use audio formats other than WAV, install FFmpeg:

**Linux:**
```bash
sudo apt-get install ffmpeg
```

**macOS:**
```bash
brew install ffmpeg
```

**Using Conda:**
```bash
conda install -c conda-forge ffmpeg
```

**Windows:**
Download from the [official FFmpeg website](https://ffmpeg.org/download.html)

Sources: [README.md:54-59]()

## Backend Configuration

Riffusion supports three backends with different performance characteristics:

```mermaid
graph TD
    subgraph "BackendOptions"
        CPU["CPU Backend\ntorch.device('cpu')"]
        CUDA["CUDA Backend\ntorch.device('cuda')"]
        MPS["MPS Backend\ntorch.device('mps')"]
    end
    
    subgraph "VerificationMethods"
        CPUCheck["CPU Verification\nimport torch\ntorch.device('cpu')"]
        CUDACheck["CUDA Verification\nimport torch\ntorch.cuda.is_available()"]
        MPSCheck["MPS Verification\nimport torch\ntorch.backends.mps.is_available()"]
    end
    
    subgraph "UsageInCode"
        ServerConfig["riffusion.server\n--device parameter"]
        PipelineConfig["RiffusionPipeline\n.to(device) method"]
        EnvVar["RIFFUSION_TEST_DEVICE\nenvironment variable"]
    end
    
    CPU --> CPUCheck
    CUDA --> CUDACheck
    MPS --> MPSCheck
    
    CPUCheck --> ServerConfig
    CUDACheck --> ServerConfig
    MPSCheck --> ServerConfig
    
    CPUCheck --> PipelineConfig
    CUDACheck --> PipelineConfig
    MPSCheck --> PipelineConfig
    
    CPUCheck --> EnvVar
    CUDACheck --> EnvVar
    MPSCheck --> EnvVar
```

### CPU Backend

- Works on all systems
- No additional configuration needed
- Significantly slower than GPU-based backends

### CUDA Backend (Recommended)

CUDA provides the best performance for real-time audio generation:

1. Ensure you have CUDA-compatible GPU drivers installed
2. Install PyTorch with CUDA support:
   ```bash
   # Example for CUDA 11.7
   pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu117
   ```
3. Verify CUDA availability:
   ```python
   import torch
   print(torch.cuda.is_available())  # Should return True
   ```

For real-time audio generation, you'll need a GPU capable of running stable diffusion with approximately 50 steps in under 5 seconds (e.g., NVIDIA 3090 or A10G).

### MPS Backend (Apple Silicon)

The `mps` backend on Apple Silicon has some limitations:

1. Some operations fall back to CPU, particularly for audio processing
2. The backend is not deterministic
3. You may need to set environment variable:
   ```bash
   export PYTORCH_ENABLE_MPS_FALLBACK=1
   ```
4. Verify MPS availability:
   ```python
   import torch
   print(torch.backends.mps.is_available())  # Should return True
   ```

Sources: [README.md:68-102]()

## Common Issues and Troubleshooting

### TorchAudio Backend Issues

If torchaudio reports no backend, you may need to install `libsndfile`:

**Linux:**
```bash
sudo apt-get install libsndfile1
```

**macOS:**
```bash
brew install libsndfile
```

### Diffusers Version

Riffusion has been tested with diffusers versions 0.9.0 to 0.11.0. If you encounter issues, try:
```bash
pip install diffusers==0.9.0
```

### Windows-Specific Installation

For Windows users, a community-created installation guide is available on Reddit: [Simple Install Guide for Windows](https://www.reddit.com/r/riffusion/comments/zrubc9/installation_guide_for_riffusion_app_inference/)

Sources: [README.md:61-66]()

## Verifying Installation

To verify your installation is working correctly:

1. Run the CLI help command to check if the basic functionality works:
   ```bash
   python -m riffusion.cli -h
   ```
   This should display available commands without errors.

2. Test backend availability in Python:
   ```python
   import torch
   
   # Check available devices
   print("CPU available:", True)  # Always available
   print("CUDA available:", torch.cuda.is_available())
   print("MPS available:", torch.backends.mps.is_available())
   ```

3. Run a simple test command:
   ```bash
   # List available CLI commands
   python -m riffusion.cli -h
   ```

Sources: [README.md:104-121]()

## Next Steps

After successful installation, you can:

- Use the [Command Line Interface](#3.1) for common tasks
- Try the [Streamlit Web Application](#3.2) for interactive use
- Set up the [REST API Server](#3.3) for programmatic access
- Explore [Development Guide](#5) if you plan to contribute

Sources: [README.md:124-150]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [riffusion/datatypes.py](riffusion/datatypes.py)

</details>



## Overview and Scope

This document describes the overall architecture of the Riffusion system, detailing how various components interact to enable audio generation and transformation. It covers the core components, data flow, and integration points of the system.

For specific installation instructions, refer to [Installation Guide](#1.1). For details on individual components, see the corresponding sections under [Core Components](#2).

## High-Level System Architecture

Riffusion's architecture is built around the concept of transforming audio into spectrogram images that can be processed using diffusion models, and then converting these images back into audio. This approach allows the system to leverage advancements in image generation to create and manipulate audio.

```mermaid
graph TD
    subgraph "Core Components"
        RiffusionPipeline["RiffusionPipeline"]
        SpectrogramConverter["SpectrogramConverter"] 
        SpectrogramImageConverter["SpectrogramImageConverter"]
    end
    
    subgraph "User Interfaces"
        CLI["Command Line Interface"]
        StreamlitUI["Streamlit Web UI"]
        FlaskServer["Flask API Server"]
    end
    
    subgraph "Integrations"
        Baseten["Baseten Integration"]
        Replicate["Replicate/Cog Integration"]
    end
    
    RiffusionPipeline ---|"Uses"| SpectrogramConverter
    SpectrogramConverter ---|"Converts to/from"| SpectrogramImageConverter
    
    CLI ---|"Uses"| RiffusionPipeline
    CLI ---|"Uses"| SpectrogramImageConverter
    
    StreamlitUI ---|"Uses"| RiffusionPipeline
    StreamlitUI ---|"Uses"| SpectrogramImageConverter
    
    FlaskServer ---|"Uses"| RiffusionPipeline
    FlaskServer ---|"Uses"| SpectrogramImageConverter
    
    Baseten ---|"Wraps"| FlaskServer
    Replicate ---|"Wraps"| RiffusionPipeline
```

Sources: [README.md:9-21]()

### Core Components

1. **RiffusionPipeline**: The main diffusion model pipeline that generates spectrogram images based on text prompts.
2. **SpectrogramConverter**: Handles the conversion of audio data to and from spectrogram representations.
3. **SpectrogramImageConverter**: Specializes in transforming between spectrogram data and image format suitable for the diffusion model.

### User Interfaces

1. **Command Line Interface**: Provides direct access to Riffusion functionality through command-line commands.
2. **Streamlit Web UI**: An interactive web interface that allows users to generate and manipulate audio visually.
3. **Flask API Server**: Exposes Riffusion functionality through a REST API, enabling programmatic access.

### External Integrations

1. **Baseten Integration**: Enables deployment of the Riffusion model on the Baseten platform.
2. **Replicate/Cog Integration**: Facilitates deployment on the Replicate platform using Cog.

Sources: [README.md:104-152]()

## Data Flow Architecture

Riffusion operates on two primary data flows: Text-to-Audio and Audio-to-Audio.

```mermaid
graph LR
    subgraph "Input Sources"
        TextPrompt["Text Prompt"]
        SeedImage["Seed Image"]
        AudioFile["Audio File"]
    end
    
    subgraph "Processing Pipeline"
        RiffusionPipeline["RiffusionPipeline"]
        SpectrogramImageConverter["SpectrogramImageConverter"]
    end
    
    subgraph "Outputs"
        SpectrogramImage["Spectrogram Image"]
        AudioOutput["Audio Output"]
    end
    
    %% Text to Audio Flow
    TextPrompt -->|"1. Input"| RiffusionPipeline
    SeedImage -->|"2. Conditioning"| RiffusionPipeline
    RiffusionPipeline -->|"3. Generate"| SpectrogramImage
    SpectrogramImage -->|"4. Convert"| SpectrogramImageConverter
    SpectrogramImageConverter -->|"5. Output"| AudioOutput
    
    %% Audio to Audio Flow
    AudioFile -->|"1. Input"| SpectrogramImageConverter
    SpectrogramImageConverter -->|"2. Convert"| SpectrogramImage
    SpectrogramImage -->|"3. Modify"| RiffusionPipeline
    RiffusionPipeline -->|"4. Generate"| SpectrogramImage
    SpectrogramImage -->|"5. Convert back"| SpectrogramImageConverter
    SpectrogramImageConverter -->|"6. Output"| AudioOutput
```

Sources: [README.md:15-16](), [datatypes.py:32-58]()

### Text-to-Audio Flow

1. User provides a text prompt and optional seed image
2. The text prompt is encoded using a CLIP text encoder
3. The RiffusionPipeline generates a spectrogram image based on the text embedding
4. The SpectrogramImageConverter transforms the spectrogram image into an audio file

### Audio-to-Audio Flow

1. User provides an existing audio file
2. The SpectrogramImageConverter transforms the audio into a spectrogram image
3. The user provides a text prompt for the transformation
4. The RiffusionPipeline modifies the spectrogram image based on the text prompt
5. The SpectrogramImageConverter transforms the modified spectrogram back into an audio file

## Core ML Pipeline Architecture

The heart of Riffusion is the ML pipeline that transforms text prompts into spectrogram images.

```mermaid
graph LR
    subgraph "RiffusionPipeline Components"
        TextEncoder["CLIP Text Encoder"]
        VAE["VAE Encoder/Decoder"]
        UNet["UNet Model"]
        Scheduler["Diffusion Scheduler"]
    end
    
    subgraph "Pipeline Inputs"
        PromptA["start: PromptInput"]
        PromptB["end: PromptInput"]
        Alpha["alpha: float"]
        SeedImage["seed_image_id: string"]
        MaskImage["mask_image_id: string (optional)"]
    end
    
    subgraph "Internal Processing"
        TextEmbeddings["Text Embeddings"]
        InterpolatedEmbeddings["Interpolated Embeddings"]
        ImageLatents["Image Latents"]
        NoisyLatents["Noisy Latents"]
        DenoisedLatents["Denoised Latents"]
    end
    
    subgraph "Pipeline Output"
        GeneratedImage["Spectrogram Image"]
    end
    
    %% Flow connections
    PromptA -->|"Encode"| TextEncoder
    PromptB -->|"Encode"| TextEncoder
    TextEncoder -->|"Generate"| TextEmbeddings
    TextEmbeddings -->|"Interpolate"| InterpolatedEmbeddings
    Alpha -->|"Control"| InterpolatedEmbeddings
    
    SeedImage -->|"Encode"| VAE
    VAE -->|"Produce"| ImageLatents
    ImageLatents -->|"Add noise"| NoisyLatents
    
    InterpolatedEmbeddings -->|"Guide"| UNet
    NoisyLatents -->|"Input"| UNet
    Scheduler -->|"Control"| UNet
    UNet -->|"Produce"| DenoisedLatents
    
    MaskImage -.->|"Apply to"| DenoisedLatents
    
    DenoisedLatents -->|"Decode"| VAE
    VAE -->|"Generate"| GeneratedImage
```

Sources: [datatypes.py:10-58]()

### Pipeline Data Model

The Riffusion pipeline uses a structured data model for its inputs and outputs:

1. **PromptInput**: Represents one end of the interpolation with:
   - `prompt`: Text prompt for CLIP model
   - `seed`: Random seed for denoising
   - `negative_prompt`: Optional text to avoid
   - `denoising`: Denoising strength (default: 0.75)
   - `guidance`: Classifier-free guidance strength (default: 7.0)

2. **InferenceInput**: Parameters for a single run of the model:
   - `start`: Starting PromptInput
   - `end`: Ending PromptInput
   - `alpha`: Interpolation factor between start and end (0-1)
   - `num_inference_steps`: Number of diffusion steps (default: 50)
   - `seed_image_id`: Which seed image to use
   - `mask_image_id`: Optional mask image ID

3. **InferenceOutput**: Response from the model:
   - `image`: Base64 encoded spectrogram image
   - `audio`: Base64 encoded audio clip
   - `duration_s`: Duration of the audio clip

Sources: [datatypes.py:10-74]()

## Audio Processing Pipeline

The audio processing in Riffusion converts between audio files and spectrogram images that can be processed by the diffusion model.

```mermaid
graph TD
    subgraph "Audio to Spectrogram"
        AudioSegment["Audio Segment"] -->|"SpectrogramConverter"| MelAmplitudes["Mel Amplitudes"]
        MelAmplitudes -->|"Image Processing"| SpectrogramImage["Spectrogram Image"]
    end
    
    subgraph "Spectrogram to Audio"
        SpectrogramImage2["Spectrogram Image"] -->|"Image Processing"| MelAmplitudes2["Mel Amplitudes"]
        MelAmplitudes2 -->|"Griffin-Lim Algorithm"| Waveform["Waveform"]
        Waveform -->|"SpectrogramConverter"| AudioSegment2["Audio Segment"]
        Filters["Audio Filters"] -.->|"Optional"| AudioSegment2
    end
    
    subgraph "Configuration"
        SpectrogramParams["SpectrogramParams"]
    end
    
    SpectrogramParams -->|"Configures"| "Audio to Spectrogram"
    SpectrogramParams -->|"Configures"| "Spectrogram to Audio"
    
    SpectrogramParams -->|"Stored in"| EXIF["Image EXIF Metadata"]
    EXIF -->|"Retrieved from"| SpectrogramImage2
```

Sources: [README.md:15-16]()

### Spectrogram Parameters

The audio conversion process is governed by a set of parameters that define how spectrograms are generated and interpreted. These parameters include:

1. Sample rate
2. Frequency ranges
3. Window sizes
4. Mel scale parameters

These parameters are stored in the EXIF metadata of spectrogram images to ensure consistent conversion back to audio.

## User Interface Options

Riffusion provides multiple interfaces for different use cases and user preferences.

```mermaid
graph TD
    User["User"] --> Interfaces
    
    subgraph "Interfaces"
        CLI["Command Line Interface"]
        Streamlit["Streamlit Web Application"]
        API["Flask API Server"]
        Integrations["Cloud Integrations"]
    end
    
    subgraph "CLI Commands"
        CLI --> audio_to_image["audio_to_image"]
        CLI --> image_to_audio["image_to_audio"]
        CLI --> sample_clips["sample_clips"]
        CLI --> print_exif["print_exif"]
        CLI --> batch_processing["batch_processing"]
    end
    
    subgraph "Streamlit Pages"
        Streamlit --> text_to_audio["text_to_audio"]
        Streamlit --> audio_to_audio["audio_to_audio"]
        Streamlit --> interpolation["interpolation"]
        Streamlit --> split_audio["split_audio"]
        Streamlit --> text_to_audio_batch["text_to_audio_batch"]
        Streamlit --> image_to_audio["image_to_audio"]
    end
    
    subgraph "API Endpoints"
        API --> run_inference["/run_inference"]
    end
    
    subgraph "Cloud Platforms"
        Integrations --> Baseten["Baseten"]
        Integrations --> Replicate["Replicate"]
    end
```

Sources: [README.md:104-152](), [datatypes.py:32-74]()

### Command Line Interface

The CLI provides direct access to Riffusion's core functionality through commands like:
- `audio-to-image`: Convert audio files to spectrogram images
- `image-to-audio`: Convert spectrogram images to audio files
- `sample-clips`: Generate sample audio clips
- `print-exif`: Display EXIF metadata from spectrogram images

Sources: [README.md:104-121]()

### Streamlit Web Application

The Streamlit-based interface offers an interactive web UI with various pages for different tasks:
- Text to Audio generation
- Audio to Audio transformation
- Interpolation between different audio styles
- Audio splitting into separate stems

The web application is accessible locally at http://127.0.0.1:8501/ when running.

Sources: [README.md:123-134]()

### REST API

The Flask server provides a REST API endpoint at `/run_inference` that accepts POST requests with `InferenceInput` objects and returns `InferenceOutput` objects containing generated spectrogram images and audio clips.

Sources: [README.md:136-152](), [datatypes.py:32-74]()

## System Requirements and Backends

Riffusion supports multiple computation backends with different performance characteristics:

| Backend | Support Level | Performance | Notes |
|---------|---------------|-------------|-------|
| CPU | Supported | Slow | Not recommended for real-time generation |
| CUDA | Fully Supported | Fast | Recommended for real-time generation |
| MPS (Apple Silicon) | Supported with limitations | Moderate | Some operations fall back to CPU |

For real-time audio generation (processing a 5-second clip in under 5 seconds), a powerful GPU like an NVIDIA 3090 or A10G is recommended.

Sources: [README.md:68-102]()

## Deployment Options

Riffusion can be deployed in several ways:

1. **Local Deployment**: Running the server locally on your machine
2. **Baseten**: Deploying the Flask server on the Baseten platform
3. **Replicate/Cog**: Deploying using Replicate's infrastructure with Cog

The local server can be started with:
```
python -m riffusion.server --host 127.0.0.1 --port 3013
```

Sources: [README.md:136-152]()

---

# Page: Core Components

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

# Page: RiffusionPipeline

# RiffusionPipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [riffusion/datatypes.py](riffusion/datatypes.py)

</details>



## Purpose and Scope

The `RiffusionPipeline` is the core machine learning component of Riffusion that handles the generation and transformation of spectrogram images from text prompts. It serves as the bridge between user inputs (text prompts, parameters) and the underlying diffusion model that generates spectrograms, which are later converted to audio. This document covers the architecture, functionality, inputs/outputs, and usage of the `RiffusionPipeline`.

For information about converting between audio and spectrogram images, see [Spectrogram Conversion](#2.2). For audio processing capabilities, see [Audio Processing and Manipulation](#2.3).

## Overview

The `RiffusionPipeline` is built on top of the Stable Diffusion architecture but specialized for generating spectrogram images that represent audio when properly decoded. It leverages a pretrained model to transform text descriptions into visual representations of sound.

```mermaid
graph TD
    subgraph "RiffusionPipeline Flow"
        Input["Input: Text Prompts, Seeds, Parameters"] --> Pipeline["RiffusionPipeline"]
        Pipeline --> SpectrogramImage["Output: Spectrogram Image"]
        SpectrogramImage --> Converter["Spectrogram Converter"]
        Converter --> Audio["Audio Output"]
    end
```

Sources: Based on system architecture and data flow diagrams.

## Pipeline Architecture

The `RiffusionPipeline` internally contains several key components from the diffusion model architecture:

```mermaid
graph LR
    subgraph "RiffusionPipeline Internal Components"
        TextEncoder["CLIP Text Encoder"]
        UNet["UNet"]
        VAE["VAE (Variational Autoencoder)"]
        Scheduler["Noise Scheduler"]
    end

    subgraph "Input Processing"
        Prompts["Text Prompts"] --> TextEncoder
        TextEncoder --> Embeddings["Text Embeddings"]
        SeedImage["Seed Spectrogram"] --> VAE
        VAE --> Latents["Image Latents"]
    end

    subgraph "Diffusion Process"
        Embeddings --> UNet
        Latents --> NoiseAdd["Add Noise"]
        NoiseAdd --> UNet
        Scheduler --> UNet
        UNet --> DenoisedLatents["Denoised Latents"]
    end

    subgraph "Output Generation"
        DenoisedLatents --> VAE2["VAE Decoder"]
        VAE2 --> SpectrogramImage["Generated Spectrogram"]
    end
```

Sources: Based on Core ML Pipeline Architecture diagram.

## Inputs and Parameters

The `RiffusionPipeline` accepts inputs defined in the `InferenceInput` dataclass, which includes:

| Parameter | Type | Description |
|-----------|------|-------------|
| `start` | `PromptInput` | Starting point for interpolation |
| `end` | `PromptInput` | Ending point for interpolation |
| `alpha` | `float` | Interpolation factor (0.0-1.0) |
| `num_inference_steps` | `int` | Number of denoising steps |
| `seed_image_id` | `str` | ID of the seed image to use |
| `mask_image_id` | `str` (optional) | ID of mask image for inpainting |

Each `PromptInput` includes:

| Parameter | Type | Description |
|-----------|------|-------------|
| `prompt` | `str` | Text description for the model |
| `seed` | `int` | Random seed for reproducibility |
| `negative_prompt` | `str` (optional) | Text to avoid in generation |
| `denoising` | `float` | Strength of denoising (default: 0.75) |
| `guidance` | `float` | Classifier-free guidance scale (default: 7.0) |

Sources: [riffusion/datatypes.py:10-30](). [riffusion/datatypes.py:32-58]().

## Interpolation Capability

A key feature of the `RiffusionPipeline` is its ability to interpolate between two prompts. This enables smooth transitions between different audio characteristics.

```mermaid
graph TD
    subgraph "Interpolation Process"
        PromptA["Prompt A"] --> TextEncoderA["Text Encoder"]
        PromptB["Prompt B"] --> TextEncoderB["Text Encoder"]
        
        TextEncoderA --> EmbeddingA["Embedding A"]
        TextEncoderB --> EmbeddingB["Embedding B"]
        
        EmbeddingA --> Interpolator["Interpolator"]
        EmbeddingB --> Interpolator
        Alpha["Alpha Value"] --> Interpolator
        
        Interpolator --> MixedEmbedding["Interpolated Embedding"]
        MixedEmbedding --> DiffusionModel["Diffusion Model"]
        DiffusionModel --> Output["Generated Spectrogram"]
    end
```

Sources: Based on Core ML Pipeline Architecture diagram and `InferenceInput` structure.

## Output

The `RiffusionPipeline` produces outputs defined in the `InferenceOutput` dataclass:

| Field | Type | Description |
|-------|------|-------------|
| `image` | `str` | Base64 encoded spectrogram image (JPEG) |
| `audio` | `str` | Base64 encoded audio clip (MP3) |
| `duration_s` | `float` | Duration of the audio clip in seconds |

Sources: [riffusion/datatypes.py:60-74]().

## Integration with Other Components

The `RiffusionPipeline` serves as the foundation for multiple interfaces in the Riffusion system:

```mermaid
graph TD
    subgraph "System Integration"
        RiffusionPipeline["RiffusionPipeline"]
        
        RiffusionPipeline --> CLI["Command Line Interface"]
        RiffusionPipeline --> WebUI["Streamlit Web UI"]
        RiffusionPipeline --> API["Flask API Server"]
        
        API --> Cloud["Cloud Deployments"]
        Cloud --> Baseten["Baseten"]
        Cloud --> Replicate["Replicate"]
    end
```

Sources: Based on Overall System Architecture diagram.

## Processing Flow

The complete processing flow from text to audio using the `RiffusionPipeline` involves several steps:

```mermaid
sequenceDiagram
    participant User
    participant Pipeline as RiffusionPipeline
    participant Converter as SpectrogramConverter
    
    User->>Pipeline: Submit text prompts, parameters
    Note over Pipeline: Process text with CLIP
    Note over Pipeline: Generate/modify latent representation
    Note over Pipeline: Run diffusion process
    Pipeline->>User: Return spectrogram image
    User->>Converter: Convert spectrogram to audio
    Converter->>User: Return audio file
```

Sources: Based on Data Flow Diagram.

## Usage Context

The `RiffusionPipeline` is typically used in one of the following scenarios:

1. **Text to Audio**: Converting a text description directly into audio
2. **Audio to Audio**: Transforming existing audio based on text prompts
3. **Interpolation**: Creating smooth transitions between different audio styles

The pipeline handles the core generative work in all these scenarios, while other components in the system handle pre-processing and post-processing steps.

Sources: Based on User Interface Options diagram.

## Technical Details

The `RiffusionPipeline` leverages a modified version of the Stable Diffusion model trained specifically for audio spectrogram generation. Key technical aspects include:

1. **Conditional Generation**: Uses text embeddings to guide the generation process
2. **Latent Diffusion**: Works in a compressed latent space rather than directly with images
3. **Interpolation**: Can blend between different text conditions for smooth transitions
4. **Inpainting**: Can selectively modify parts of an existing spectrogram using masks

Sources: Based on Core ML Pipeline Architecture diagram.

---

The `RiffusionPipeline` is the heart of the Riffusion system, providing the machine learning capabilities that enable the transformation of text descriptions into audio experiences. All other components in the system either feed data into the pipeline or process its outputs to create the final user experience.

---

# Page: Spectrogram Conversion

# Spectrogram Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [integrations/baseten.py](integrations/baseten.py)
- [riffusion/spectrogram_converter.py](riffusion/spectrogram_converter.py)
- [riffusion/spectrogram_image_converter.py](riffusion/spectrogram_image_converter.py)
- [riffusion/spectrogram_params.py](riffusion/spectrogram_params.py)
- [riffusion/util/fft_util.py](riffusion/util/fft_util.py)
- [test/image_util_test.py](test/image_util_test.py)
- [test/spectrogram_converter_test.py](test/spectrogram_converter_test.py)
- [test/spectrogram_image_converter_test.py](test/spectrogram_image_converter_test.py)

</details>



## Purpose and Overview

This page documents the spectrogram conversion system in Riffusion, which handles the translation between audio data and spectrogram images. This conversion is central to Riffusion's operation, as it enables the manipulation of audio content using image-based diffusion models.

The spectrogram conversion system includes:
- Converting audio to spectrogram representation (time-frequency domain)
- Converting spectrograms to images for processing by diffusion models
- Converting spectrogram images back to audio

For information about how these spectrograms are manipulated using diffusion models, see [RiffusionPipeline](#2.1).

Sources: [riffusion/spectrogram_converter.py](), [riffusion/spectrogram_image_converter.py]()

## Core Components

The spectrogram conversion system consists of three primary components that work together:

```mermaid
graph TD
    subgraph "Core Components"
        SpectrogramParams["SpectrogramParams"]
        SpectrogramConverter["SpectrogramConverter"]
        SpectrogramImageConverter["SpectrogramImageConverter"]
    end

    SpectrogramParams -->|"configures"| SpectrogramConverter
    SpectrogramConverter -->|"used by"| SpectrogramImageConverter
    SpectrogramParams -->|"configures"| SpectrogramImageConverter
```

Sources: [riffusion/spectrogram_params.py](), [riffusion/spectrogram_converter.py](), [riffusion/spectrogram_image_converter.py]()

### SpectrogramParams

`SpectrogramParams` is a dataclass that defines the parameters for converting between audio and spectrogram images. It includes:

- **Audio settings**: `stereo` (boolean for mono/stereo), `sample_rate` (default 44100 Hz)
- **FFT parameters**: Controls time-frequency resolution
  - `step_size_ms`: Controls time resolution (default 10ms)
  - `window_duration_ms`: Controls frequency resolution (default 100ms)
  - `padded_duration_ms`: Controls zero-padding for FFT (default 400ms)
- **Mel scale parameters**: Controls frequency mapping
  - `num_frequencies`: Number of frequency bins (default 512)
  - `min_frequency`/`max_frequency`: Frequency range (defaults 0-10000 Hz)
  - `mel_scale_type`: Scale type (default "htk")
- **Griffin-Lim parameters**: Controls audio reconstruction
  - `num_griffin_lim_iters`: Number of iterations (default 32)
- **Image representation**: Controls image conversion
  - `power_for_image`: Power scaling for visualization (default 0.25)

The class also provides methods for storing parameters in image EXIF metadata (`to_exif()`) and retrieving them (`from_exif()`).

Sources: [riffusion/spectrogram_params.py:9-115]()

### SpectrogramConverter

`SpectrogramConverter` handles the core conversion between audio segments and spectrogram tensors using torchaudio. Its key methods include:

- `spectrogram_from_audio()`: Converts audio to spectrogram representation
- `audio_from_spectrogram()`: Reconstructs audio from spectrogram using Griffin-Lim
- `mel_amplitudes_from_waveform()`: Low-level conversion from waveform to mel amplitudes
- `waveform_from_mel_amplitudes()`: Low-level conversion from mel amplitudes to waveform

Sources: [riffusion/spectrogram_converter.py:12-204]()

### SpectrogramImageConverter

`SpectrogramImageConverter` is a higher-level wrapper that converts between audio segments and spectrogram images. It uses `SpectrogramConverter` for the audio-spectrogram conversion and adds image processing:

- `spectrogram_image_from_audio()`: Creates a spectrogram image from audio
- `audio_from_spectrogram_image()`: Reconstructs audio from a spectrogram image

This class also handles storing and retrieving parameters in image EXIF metadata.

Sources: [riffusion/spectrogram_image_converter.py:10-91]()

## Conversion Process

### Audio to Spectrogram Image Flow

```mermaid
graph LR
    subgraph "Audio Domain"
        AudioSegment["Audio Segment"]
        Waveform["Waveform Tensor"]
    end

    subgraph "Frequency Domain"
        SpectrogramComplex["Complex Spectrogram"]
        Amplitudes["Amplitudes"]
        MelAmplitudes["Mel Amplitudes"]
    end

    subgraph "Image Domain"
        SpectrogramImage["Spectrogram Image"]
    end

    AudioSegment -->|"numpy array conversion"| Waveform
    Waveform -->|"spectrogram_func\ntorchaudio.transforms.Spectrogram"| SpectrogramComplex
    SpectrogramComplex -->|"torch.abs"| Amplitudes
    Amplitudes -->|"mel_scaler\ntorchaudio.transforms.MelScale"| MelAmplitudes
    MelAmplitudes -->|"image_from_spectrogram\npower scaling"| SpectrogramImage
    
    SpectrogramParams["SpectrogramParams"] -.->|"configures"| Waveform
    SpectrogramParams -.->|"configures"| SpectrogramComplex
    SpectrogramParams -.->|"configures"| MelAmplitudes
    SpectrogramParams -.->|"stored in EXIF"| SpectrogramImage
```

The audio-to-image conversion process:

1. **Audio to Waveform**: Audio segment is converted to a numerical waveform tensor
2. **Waveform to Complex Spectrogram**: FFT converts time-domain signal to frequency domain
3. **Complex to Amplitude**: Absolute value of complex spectrogram gives amplitudes
4. **Linear to Mel Scale**: Frequencies are mapped to perceptual Mel scale
5. **Mel Amplitudes to Image**: Values are scaled by a power factor for visualization
6. **Parameter Storage**: Conversion parameters are stored in the image's EXIF metadata

Sources: [riffusion/spectrogram_converter.py:101-125](), [riffusion/spectrogram_image_converter.py:23-63]()

### Spectrogram Image to Audio Flow

```mermaid
graph LR
    subgraph "Image Domain"
        SpectrogramImage["Spectrogram Image"]
    end

    subgraph "Frequency Domain"
        MelAmplitudes["Mel Amplitudes"]
        LinearAmplitudes["Linear Amplitudes"]
    end

    subgraph "Audio Domain"
        Waveform["Waveform Tensor"]
        AudioSegment["Audio Segment"]
    end

    SpectrogramImage -->|"spectrogram_from_image\npower scaling"| MelAmplitudes
    MelAmplitudes -->|"inverse_mel_scaler\ntorchaudio.transforms.InverseMelScale"| LinearAmplitudes
    LinearAmplitudes -->|"inverse_spectrogram_func\nGriffin-Lim Algorithm"| Waveform
    Waveform -->|"audio_from_waveform"| AudioSegment
    
    SpectrogramParams["SpectrogramParams"] -.->|"retrieved from EXIF"| SpectrogramImage
    SpectrogramParams -.->|"configures"| MelAmplitudes
    SpectrogramParams -.->|"configures"| LinearAmplitudes
    SpectrogramParams -.->|"configures"| Waveform
    
    AudioFilters["Audio Filters"] -.->|"optional post-processing"| AudioSegment
```

The image-to-audio conversion process:

1. **Image to Mel Amplitudes**: Image pixel values are scaled to recover mel amplitudes
2. **Mel to Linear Scale**: Mel frequencies are mapped back to linear scale
3. **Amplitude to Complex Spectrogram**: Griffin-Lim algorithm approximates phase information
4. **Complex Spectrogram to Waveform**: Inverse FFT converts to time-domain signal
5. **Waveform to Audio**: Numerical tensor is converted to audio segment
6. **Optional Filtering**: Audio can be processed with filters for improved quality

Sources: [riffusion/spectrogram_converter.py:127-163](), [riffusion/spectrogram_image_converter.py:65-91]()

## Technical Details

### Mel Spectrogram Computation

The system uses torchaudio transforms to compute spectrograms:

1. **Short-Time Fourier Transform (STFT)**: Implemented via `torchaudio.transforms.Spectrogram`
   - Divides audio into overlapping windows
   - Applies Hann window function to each segment
   - Computes FFT for each window
   
2. **Mel Scaling**: Implemented via `torchaudio.transforms.MelScale`
   - Maps linear frequency scale to perceptual Mel scale
   - Emphasizes frequencies humans are more sensitive to
   - Reduces dimensionality while preserving perceptual information

The window size (`window_duration_ms`) and step size (`step_size_ms`) control the time-frequency resolution trade-off:
- Larger windows provide better frequency resolution but worse time resolution
- Smaller step sizes provide more temporal detail but increase computation

Sources: [riffusion/spectrogram_converter.py:46-59](), [riffusion/spectrogram_converter.py:76-84]()

### Griffin-Lim Algorithm for Phase Reconstruction

When converting from spectrograms to audio, the phase information is missing (only amplitudes are stored). The Griffin-Lim algorithm approximates this phase information:

1. Starts with random phase values
2. Iteratively estimates phase by:
   - Converting to time domain via inverse STFT
   - Converting back to frequency domain via STFT
   - Keeping the original amplitudes but using the new phase
3. Converges to a consistent phase that works with the amplitude values

The number of iterations (`num_griffin_lim_iters`) controls the quality of reconstruction versus computation time.

Sources: [riffusion/spectrogram_converter.py:62-73]()

### EXIF Metadata for Parameter Storage

To ensure consistent conversion between audio and images, the `SpectrogramParams` are stored in the EXIF metadata of spectrogram images:

```
EXIF Tags:
- SAMPLE_RATE (11000): Sample rate of the audio
- STEREO (11005): Whether the audio is stereo or mono
- STEP_SIZE_MS (11010): Step size for STFT
- WINDOW_DURATION_MS (11020): Window duration for STFT
- PADDED_DURATION_MS (11030): Padding duration for STFT
- NUM_FREQUENCIES (11040): Number of frequency bins
- MIN_FREQUENCY (11050): Minimum frequency
- MAX_FREQUENCY (11060): Maximum frequency
- POWER_FOR_IMAGE (11070): Power scaling factor
- MAX_VALUE (11080): Maximum value in the spectrogram
```

This allows the system to recover the exact parameters used to create the spectrogram, ensuring proper reconstruction.

Sources: [riffusion/spectrogram_params.py:44-61](), [riffusion/spectrogram_params.py:83-115](), [riffusion/spectrogram_image_converter.py:57-61]()

## Usage Examples

### Converting Audio to Spectrogram Image

```python
# Create converter with desired parameters
params = SpectrogramParams(
    sample_rate=44100,
    stereo=False,
    step_size_ms=10,
    min_frequency=20,
    max_frequency=20000,
    num_frequencies=512,
)
converter = SpectrogramImageConverter(params=params, device="cuda")

# Load audio file
audio_segment = pydub.AudioSegment.from_file("audio.wav")

# Convert to spectrogram image
spectrogram_image = converter.spectrogram_image_from_audio(audio_segment)

# Save the image with EXIF metadata
spectrogram_image.save("spectrogram.png", exif=spectrogram_image.getexif())
```

### Converting Spectrogram Image to Audio

```python
# Load image with EXIF metadata
image = Image.open("spectrogram.png")

# Parameters will be automatically loaded from EXIF
params = SpectrogramParams.from_exif(image.getexif())
converter = SpectrogramImageConverter(params=params, device="cuda")

# Convert back to audio
audio_segment = converter.audio_from_spectrogram_image(
    image=image,
    apply_filters=True  # Optional post-processing
)

# Save the audio
audio_segment.export("reconstructed_audio.wav", format="wav")
```

Sources: [test/spectrogram_image_converter_test.py:25-91]()

## Limitations

1. **Information Loss**: The conversion process is lossy due to:
   - Mel frequency scaling reducing frequency precision
   - Griffin-Lim phase reconstruction being approximate
   - Power scaling for image representation

2. **Computational Intensity**: Griffin-Lim reconstruction is iterative and compute-intensive

3. **Parameter Sensitivity**: Results depend heavily on parameter selection:
   - Frequency range impacts represented sounds
   - Window parameters affect time/frequency resolution
   - Griffin-Lim iterations affect reconstruction quality

Despite these limitations, the system provides a robust way to represent audio as images for manipulation by diffusion models.

Sources: [test/spectrogram_converter_test.py:22-86](), [test/image_util_test.py:16-65]()

---

# Page: Audio Processing and Manipulation

# Audio Processing and Manipulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [riffusion/audio_splitter.py](riffusion/audio_splitter.py)
- [riffusion/util/audio_util.py](riffusion/util/audio_util.py)

</details>



This document details the audio processing and manipulation capabilities in the Riffusion system. It covers the utility functions for audio transformation, filtering, and combining, as well as the functionality for splitting audio into instrument stems. For information about converting between audio and spectrogram images, see [Spectrogram Conversion](#2.2).

## 1. Audio Utility Functions

Riffusion provides several core utility functions for manipulating audio data, primarily implemented in the `audio_util.py` module. These functions enable the conversion, filtering, and combining of audio segments.

### 1.1 Core Audio Utilities

The audio utilities provided by Riffusion include:

- **Waveform Conversion**: Converting raw numeric waveform data to playable audio
- **Audio Filtering**: Applying effects like normalization and compression
- **Segment Stitching**: Combining multiple audio segments with crossfading
- **Segment Overlaying**: Layering multiple audio segments on top of each other

```mermaid
graph TD
    subgraph "Audio Utility Functions"
        audioFromWaveform["audio_from_waveform()"]
        applyFilters["apply_filters()"]
        stitchSegments["stitch_segments()"]
        overlaySegments["overlay_segments()"]
    end

    subgraph "Audio Data Types"
        npArray["Numpy Array\n(waveform samples)"]
        audioSegment["pydub.AudioSegment"]
        multipleSegments["Multiple AudioSegments"]
        processedSegment["Processed AudioSegment"]
        combinedSegment["Combined AudioSegment"]
    end

    npArray -->|"Convert"| audioFromWaveform
    audioFromWaveform -->|"Creates"| audioSegment
    audioSegment -->|"Apply effects"| applyFilters
    applyFilters -->|"Produces"| processedSegment
    multipleSegments -->|"Combine with crossfade"| stitchSegments
    multipleSegments -->|"Layer together"| overlaySegments
    stitchSegments -->|"Produces"| combinedSegment
    overlaySegments -->|"Produces"| combinedSegment
```

Sources: [riffusion/util/audio_util.py:13-99]()

### 1.2 Waveform Conversion

The `audio_from_waveform` function converts numeric waveform data into a playable audio segment:

```mermaid
graph LR
    subgraph "audio_from_waveform Function"
        input["Input:\nNumpy array\n(channels, samples)"]
        normalize["Optional Normalization"]
        transpose["Transpose to\n(samples, channels)"]
        convert["Convert to int16"]
        write["Write to WAV format"]
        load["Load into pydub"]
        output["Output:\npydub.AudioSegment"]
    end
    
    input --> normalize
    normalize --> transpose
    transpose --> convert
    convert --> write
    write --> load
    load --> output
```

Key aspects of this conversion process:
- Accepts a numpy array with shape (channels, samples)
- Optionally normalizes values to fit within int16 range
- Transposes and converts data to the appropriate format
- Uses WAV as an intermediate format for loading into pydub

Sources: [riffusion/util/audio_util.py:13-36]()

### 1.3 Audio Filtering

The `apply_filters` function enhances audio quality by applying normalization and optional compression:

```mermaid
graph TD
    subgraph "apply_filters Function"
        input["Input Audio Segment"]
        compressionCheck{"Compression\nEnabled?"}
        normalize1["Normalize\n(initial)"]
        adjustGain1["Adjust Gain\nto -10 dBFS"]
        compress["Apply Dynamic\nRange Compression"]
        adjustGain2["Adjust Gain\nto -12 dBFS"]
        normalize2["Normalize\n(final)"]
        output["Output Audio Segment"]
    end
    
    input --> compressionCheck
    compressionCheck -->|"Yes"| normalize1
    normalize1 --> adjustGain1
    adjustGain1 --> compress
    compress --> adjustGain2
    compressionCheck -->|"No"| adjustGain2
    adjustGain2 --> normalize2
    normalize2 --> output
```

This function:
- Optionally applies dynamic range compression
- Normalizes audio to consistent levels
- Ensures audio maintains a target dBFS level (-12 dB)

Sources: [riffusion/util/audio_util.py:39-72]()

### 1.4 Combining Audio Segments

Riffusion provides two methods for combining multiple audio segments:

1. `stitch_segments`: Sequentially joins audio clips with crossfades
2. `overlay_segments`: Layers multiple audio clips on top of each other

```mermaid
graph TD
    subgraph "Audio Combining Methods"
        subgraph "stitch_segments"
            inputSeq1["Sequence of\nAudio Segments"]
            combine1["Join Sequentially\nwith Crossfade"]
            outputSeq1["Single Combined\nSequential Audio"]
        end
        
        subgraph "overlay_segments"
            inputSeq2["Sequence of\nAudio Segments"]
            combine2["Layer All Segments\nSimultaneously"]
            outputSeq2["Single Layered\nAudio Output"]
        end
    end
    
    inputSeq1 --> combine1
    combine1 --> outputSeq1
    
    inputSeq2 --> combine2
    combine2 --> outputSeq2
```

These functions are particularly useful for:
- Creating seamless transitions between generated audio clips
- Combining multiple instrument tracks into a single audio output
- Building complex audio compositions from simpler elements

Sources: [riffusion/util/audio_util.py:75-99]()

## 2. Audio Splitting

Riffusion includes capabilities for splitting audio into separate instrument stems (such as drums, bass, vocals, etc.) using source separation techniques.

### 2.1 Overview of Audio Splitting

The system provides two implementations for audio splitting:

1. **Command-line demucs integration**: The primary recommended approach
2. **AudioSplitter class**: A deprecated implementation using a PyTorch model

```mermaid
graph TD
    subgraph "Audio Splitting Functionality"
        input["Input Audio"]
        
        subgraph "split_audio Function"
            tempFile["Save to\nTemporary File"]
            demucsCmd["Run demucs\nCommand Line Tool"]
            loadStems["Load Separated\nStem Files"]
        end
        
        subgraph "AudioSplitter Class (Deprecated)"
            loadModel["Load HDEMUCS\nPyTorch Model"]
            processByChunks["Process Audio\nin Chunks"]
            smoothEdges["Apply Fade for\nSmooth Transitions"]
        end
        
        output["Output Stems\n{drums, bass, vocals, etc.}"]
    end
    
    input --> tempFile
    tempFile --> demucsCmd
    demucsCmd --> loadStems
    loadStems --> output
    
    input -.->|"Deprecated path"| loadModel
    loadModel -.-> processByChunks
    processByChunks -.-> smoothEdges
    smoothEdges -.-> output
```

Sources: [riffusion/audio_splitter.py:16-187]()

### 2.2 Primary Stem Separation with Demucs

The `split_audio` function provides a streamlined interface to the Demucs audio source separation tool:

```mermaid
graph LR
    subgraph "split_audio Function Flow"
        input["Input:\npydub.AudioSegment"]
        tempDir["Create\nTemporary Directory"]
        exportAudio["Export Audio\nto MP3"]
        runDemucs["Run Demucs CLI\nwith Model Selection"]
        loadResults["Load Separated\nStem Files"]
        cleanup["Remove\nTemporary Files"]
        output["Output:\nDictionary of Stems"]
    end
    
    input --> tempDir
    tempDir --> exportAudio
    exportAudio --> runDemucs
    runDemucs --> loadResults
    loadResults --> cleanup
    cleanup --> output
```

Key parameters for the `split_audio` function:
- `model_name`: Specifies which Demucs model to use (default: "htdemucs_6s")
- `extension`: Output file format (default: "wav")
- `jobs`: Number of parallel processing jobs (default: 4)
- `device`: Processing device ("cuda", "cpu", etc.)

The function returns a dictionary mapping stem names to their corresponding audio segments.

Sources: [riffusion/audio_splitter.py:16-65]()

### 2.3 Deprecated AudioSplitter Class

The repository also contains an `AudioSplitter` class that implements audio source separation directly with PyTorch, though it's marked as deprecated:

```mermaid
graph TD
    subgraph "AudioSplitter Class"
        init["__init__\nLoad Model & Set Parameters"]
        loadModel["load_model\nLoad HDEMUCS from PyTorch"]
        split["split\nProcess Audio Segment"]
        separateSources["separate_sources\nChunk & Process Waveform"]
    end
    
    subgraph "Processing Flow"
        input["Input Audio"]
        stereoConversion["Convert to Stereo\nif Needed"]
        toNumpy["Convert to Numpy Array"]
        toTorch["Convert to PyTorch Tensor"]
        normalize["Normalize Audio"]
        processChunks["Process in Chunks\nwith Overlap"]
        denormalize["Denormalize Output"]
        toAudioSegments["Convert to\nAudio Segments"]
        output["Output Stem Dictionary"]
    end
    
    init --> loadModel
    input --> split
    split --> stereoConversion
    stereoConversion --> toNumpy
    toNumpy --> toTorch
    toTorch --> normalize
    normalize --> separateSources
    separateSources --> processChunks
    processChunks --> denormalize
    denormalize --> toAudioSegments
    toAudioSegments --> output
```

The class processes audio by:
1. Converting to a standardized format
2. Breaking it into overlapping chunks for processing
3. Applying the HDEMUCS model for source separation
4. Applying fading to ensure smooth transitions between chunks
5. Combining results into output stems

While this implementation is marked as deprecated, it provides insight into the audio separation process.

Sources: [riffusion/audio_splitter.py:68-187]()

## 3. Integration with Riffusion System

The audio processing components integrate with the larger Riffusion system to enable audio manipulation tasks within the various interfaces.

### 3.1 Data Flow within the System

```mermaid
graph TD
    subgraph "Riffusion User Interfaces"
        cli["Command Line\nInterface"]
        streamlit["Streamlit Web UI"]
        flask["Flask API Server"]
    end
    
    subgraph "Audio Processing Components"
        audioUtils["Audio Utilities\n(audio_util.py)"]
        audioSplitter["Audio Splitter\n(audio_splitter.py)"]
    end
    
    subgraph "Core Components"
        spectrogram["Spectrogram\nConversion"]
        pipeline["Riffusion\nPipeline"]
    end
    
    audioInput["Input Audio"]
    processingOptions["Processing Options\n- Filter\n- Stitch\n- Split\n- Overlay"]
    outputAudio["Processed Audio"]
    
    audioInput --> cli
    audioInput --> streamlit
    audioInput --> flask
    
    cli --> processingOptions
    streamlit --> processingOptions
    flask --> processingOptions
    
    processingOptions -->|"Filter/Combine"| audioUtils
    processingOptions -->|"Split into Stems"| audioSplitter
    
    audioUtils --> outputAudio
    audioSplitter --> outputAudio
    
    audioUtils <-->|"Convert between\nformats"| spectrogram
    spectrogram <--> pipeline
```

This diagram illustrates how the audio processing components fit into the overall Riffusion architecture:
- Audio can be input through various interfaces
- Processing is performed by the audio utility functions or splitter
- Results can be further manipulated through spectrogram conversion and the Riffusion pipeline

Sources: [riffusion/util/audio_util.py:1-100](), [riffusion/audio_splitter.py:1-188]()

### 3.2 Common Audio Processing Workflows

```mermaid
graph LR
    subgraph "Audio Processing Workflows"
        subgraph "Audio Filtering"
            inputAudio1["Input Audio"] --> applyFilters
            applyFilters["apply_filters()"] --> enhancedAudio["Enhanced Audio"]
        end
        
        subgraph "Audio Stitching"
            segments["Multiple Audio\nSegments"] --> stitch["stitch_segments()"]
            stitch --> continuous["Continuous Audio\nwith Crossfades"]
        end
        
        subgraph "Audio Splitting"
            inputAudio2["Input Audio"] --> split["split_audio()"]
            split --> stems["Separated Stems\n{drums, bass, vocals, etc.}"]
            stems --> recombine["overlay_segments()"]
            recombine --> customMix["Custom Audio Mix"]
        end
        
        subgraph "Spectrogram Integration"
            inputAudio3["Input Audio"] --> toSpectrogram["Convert to\nSpectrogram"]
            toSpectrogram --> modify["Modify with\nRiffusion Pipeline"]
            modify --> fromSpectrogram["Convert back\nto Audio"]
            fromSpectrogram --> processedAudio["Processed Audio"]
            processedAudio --> filter["apply_filters()"]
            filter --> finalAudio["Final Enhanced Audio"]
        end
    end
```

This diagram shows typical workflows involving the audio processing components:
1. Simple audio enhancement through filtering
2. Creating continuous audio from multiple segments
3. Splitting, manipulating, and recombining audio stems
4. Integration with the spectrogram conversion and Riffusion pipeline for AI-driven audio transformation

Sources: [riffusion/util/audio_util.py:1-100](), [riffusion/audio_splitter.py:1-188]()

## 4. Summary

The audio processing components in Riffusion provide essential functionality for manipulating audio data:

| Component | Key Functions | Purpose |
|-----------|--------------|---------|
| Audio Utilities | `audio_from_waveform` | Convert raw waveform data to audio |
| | `apply_filters` | Enhance audio quality with normalization and compression |
| | `stitch_segments` | Join audio segments with crossfading |
| | `overlay_segments` | Layer multiple audio segments |
| Audio Splitter | `split_audio` | Separate audio into instrument stems |
| | `AudioSplitter` class (deprecated) | Alternative implementation of audio splitting |

These components enable a wide range of audio manipulation capabilities that are used throughout the Riffusion system to process, enhance, and transform audio content.

Sources: [riffusion/util/audio_util.py:1-100](), [riffusion/audio_splitter.py:1-188]()

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [riffusion/__init__.py](riffusion/__init__.py)
- [riffusion/server.py](riffusion/server.py)
- [riffusion/streamlit/playground.py](riffusion/streamlit/playground.py)

</details>



This document provides an overview of the different ways to interact with the Riffusion system. It covers the available user interfaces, their purposes, and their relationships to the core components. For detailed information about the core components themselves, see [Core Components](#2).

## Overview of User Interface Options

Riffusion provides three primary methods of interaction, each serving different use cases and user preferences:

1. **Command Line Interface (CLI)**: For direct terminal-based interaction and batch processing
2. **Streamlit Web Application**: For interactive exploration through a browser-based GUI
3. **REST API (Flask Server)**: For programmatic access and integration with other applications

```mermaid
graph TD
    User(("User")) --> CLI["Command Line Interface"]
    User --> Web["Streamlit Web Application"]
    User --> API["REST API (Flask Server)"]
    
    subgraph "Core Components"
        Pipeline["RiffusionPipeline"]
        Converter["SpectrogramImageConverter"]
    end
    
    CLI --> Pipeline
    CLI --> Converter
    Web --> Pipeline
    Web --> Converter
    API --> Pipeline
    API --> Converter
    
    subgraph "External Integrations"
        API --> Baseten["Baseten Deployment"]
        API --> Replicate["Replicate/Cog Integration"]
    end
```

*Diagram: User Interface Options in Riffusion*

Sources: [README.md:104-134](), [riffusion/server.py:1-45]()

## Command Line Interface

The command-line interface provides direct access to Riffusion's core functionality through terminal commands. It's ideal for batch processing and automation tasks.

The CLI is implemented as a Python module that can be invoked with specific commands:

```
python -m riffusion.cli [command] [options]
```

Available commands include:
- `image-to-audio`: Convert a spectrogram image to audio
- `audio-to-image`: Convert an audio file to a spectrogram image
- `sample-clips`: Generate sample audio clips
- `print-exif`: Display EXIF metadata from spectrogram images

For detailed information about the CLI, see [Command Line Interface](#3.1).

Sources: [README.md:104-121]()

## Streamlit Web Application

The Streamlit application provides an interactive, browser-based interface for exploring Riffusion's capabilities. It's designed for ease of use and experimentation without requiring technical knowledge.

```mermaid
graph TD
    User(("User")) --> Streamlit["Streamlit Web App"]
    
    subgraph "Streamlit Pages"
        Streamlit --> Home["🎛️ Home"]
        Streamlit --> TextToAudio["🌊 Text to Audio"]
        Streamlit --> AudioToAudio["✨ Audio to Audio"]
        Streamlit --> Interpolation["🎭 Interpolation"]
        Streamlit --> AudioSplitter["✂️ Audio Splitter"]
        Streamlit --> BatchGen["📜 Text to Audio Batch"]
        Streamlit --> SampleClips["📎 Sample Clips"]
        Streamlit --> ImageToAudio["⏈ Spectrogram to Audio"]
    end
    
    subgraph "Core Components"
        RiffusionPipeline["RiffusionPipeline"]
        SpectrogramConverter["SpectrogramImageConverter"]
    end
    
    TextToAudio --> RiffusionPipeline
    AudioToAudio --> RiffusionPipeline
    AudioToAudio --> SpectrogramConverter
    Interpolation --> RiffusionPipeline
    AudioSplitter --> SpectrogramConverter
    BatchGen --> RiffusionPipeline
    SampleClips --> RiffusionPipeline
    ImageToAudio --> SpectrogramConverter
```

*Diagram: Streamlit Web Application Structure*

The application can be launched with:

```
python -m riffusion.streamlit.playground
```

This will start a web server accessible at http://127.0.0.1:8501/ by default.

For more details about the Streamlit interface, see [Streamlit Web Application](#3.2).

Sources: [README.md:123-134](), [riffusion/streamlit/playground.py:1-38]()

### Streamlit Pages

The Streamlit application is organized into multiple pages, each focused on a specific task:

| Page | Purpose |
|------|---------|
| 🎛️ Home | Overview and introduction |
| 🌊 Text to Audio | Generate audio from text prompts |
| ✨ Audio to Audio | Transform existing audio using text prompts |
| 🎭 Interpolation | Demonstrate smooth transitions between prompts |
| ✂️ Audio Splitter | Split audio into separate stems |
| 📜 Text to Audio Batch | Generate multiple audio clips from text |
| 📎 Sample Clips | Browse and generate sample clips |
| ⏈ Spectrogram to Audio | Convert spectrogram images to audio |

Each page's functionality corresponds to a Python module in the `riffusion.streamlit.tasks` package, dynamically loaded based on user selection.

Sources: [riffusion/streamlit/playground.py:7-16](), [riffusion/streamlit/playground.py:19-29]()

## REST API (Flask Server)

The REST API provides programmatic access to Riffusion's functionality, enabling integration with other applications and services. The API is implemented as a Flask server that exposes inference endpoints.

```mermaid
graph TD
    Client["Client Application"] -->|HTTP POST| FlaskServer["Flask Server (server.py)"]
    
    subgraph "Flask Server Components"
        FlaskServer --> Endpoints["API Endpoints"]
        Endpoints --> RunInference["/run_inference/"]
        RunInference --> ComputeRequest["compute_request()"]
    end
    
    subgraph "Core Components"
        ComputeRequest --> Pipeline["RiffusionPipeline"]
        ComputeRequest --> Converter["SpectrogramImageConverter"]
    end
    
    Pipeline --> Diffusion["Stable Diffusion Model"]
    Converter --> Audio["Audio Processing"]
    
    ComputeRequest --> Response["InferenceOutput"]
    Response -->|JSON Response| Client
```

*Diagram: REST API Architecture*

The server can be started with:

```
python -m riffusion.server --host 127.0.0.1 --port 3013
```

The main inference endpoint is available at `/run_inference/` via POST requests, accepting a JSON payload conforming to the `InferenceInput` dataclass and returning data in the `InferenceOutput` format.

For more details about the REST API, see [REST API](#3.3).

Sources: [README.md:136-181](), [riffusion/server.py:1-183]()

## Interface Data Flow

All user interfaces operate on the same underlying core components, but with different workflows and input/output formats:

```mermaid
graph LR
    subgraph "User Interfaces"
        CLI["Command Line Interface"]
        Streamlit["Streamlit Web Application"]
        Flask["Flask API Server"]
    end
    
    subgraph "Input Types"
        TextPrompts["Text Prompts"]
        AudioFiles["Audio Files"]
        SpectrogramImages["Spectrogram Images"]
        APIRequests["API Requests"]
    end
    
    subgraph "Core Processing"
        RiffusionPipeline["RiffusionPipeline"]
        SpectrogramConverter["SpectrogramImageConverter"]
    end
    
    subgraph "Output Types"
        OutputAudio["Audio Files (.mp3, .wav)"]
        OutputImages["Spectrogram Images (.png)"]
        APIResponses["API Responses (JSON)"]
    end
    
    TextPrompts --> Streamlit
    TextPrompts --> CLI
    AudioFiles --> CLI
    AudioFiles --> Streamlit
    SpectrogramImages --> CLI
    SpectrogramImages --> Streamlit
    APIRequests --> Flask
    
    Streamlit --> RiffusionPipeline
    Streamlit --> SpectrogramConverter
    CLI --> RiffusionPipeline
    CLI --> SpectrogramConverter
    Flask --> RiffusionPipeline
    Flask --> SpectrogramConverter
    
    RiffusionPipeline --> OutputImages
    SpectrogramConverter --> OutputAudio
    
    OutputAudio --> CLI
    OutputImages --> CLI
    OutputAudio --> Streamlit
    OutputImages --> Streamlit
    OutputAudio --> APIResponses
    OutputImages --> APIResponses
    APIResponses --> Flask
```

*Diagram: Interface Data Flow*

Sources: [README.md:13-20](), [riffusion/server.py:75-113]()

## Integration with External Services

The Flask API server enables integration with external deployment platforms:

| Platform | Description |
|----------|-------------|
| Baseten | Hosting and serving ML models at scale |
| Replicate/Cog | Packaging and deploying models with versioned containers |

These integrations allow Riffusion to be accessed through cloud services, enabling broader availability without local installation requirements.

Sources: [README.md:21-24]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a comprehensive guide to Riffusion's Command Line Interface (CLI), which enables users to perform audio generation, conversion, and manipulation tasks directly from the terminal. The CLI offers a subset of Riffusion's functionality in a scriptable format that's ideal for batch processing and automation workflows.

For information on the interactive web interface, see [Streamlit Web Application](#3.2). For API access, see [REST API](#3.3).

## Overview

The Riffusion CLI provides commands for converting between audio and spectrogram images, extracting metadata, and performing batch operations. It acts as a direct interface to the core Riffusion components without requiring a graphical user interface.

```mermaid
graph TD
    User["User"] --> |"python -m riffusion.cli command"| CLI["Command Line Interface"]
    
    subgraph "CLI Commands"
        audio_to_image["audio-to-image"]
        image_to_audio["image-to-audio"]
        sample_clips["sample-clips"]
        print_exif["print-exif"]
    end
    
    CLI --> audio_to_image
    CLI --> image_to_audio
    CLI --> sample_clips
    CLI --> print_exif
    
    audio_to_image --> |Uses| SpectrogramConverter["SpectrogramConverter"]
    image_to_audio --> |Uses| SpectrogramConverter
    sample_clips --> |Uses| AudioProcessor["Audio Processing Utilities"]
    print_exif --> |Reads from| SpectrogramImageMetadata["Spectrogram Image Metadata"]
    
    SpectrogramConverter --> RiffusionPipeline["RiffusionPipeline"]
```

Sources: [README.md:104-121]()

## Accessing the CLI

The CLI is accessed by running the riffusion module with Python:

```
python -m riffusion.cli [command] [options]
```

To see all available commands:

```
python -m riffusion.cli -h
```

To get help for a specific command:

```
python -m riffusion.cli [command] -h
```

Sources: [README.md:108-111]()

## Available Commands

The Riffusion CLI includes the following primary commands:

| Command | Description |
|---------|-------------|
| `image-to-audio` | Converts a spectrogram image to an audio file |
| `audio-to-image` | Converts an audio file to a spectrogram image |
| `sample-clips` | Extracts sample clips from audio files |
| `print-exif` | Displays EXIF metadata from spectrogram images |

Additional batch processing commands may be available for handling multiple files.

Sources: [README.md:104-121]()

## Command Reference

### image-to-audio

Converts a spectrogram image to an audio file. This command extracts the spectral information from an image and recreates the corresponding audio.

```
python -m riffusion.cli image-to-audio --image [input_image] --audio [output_audio]
```

#### Parameters:

| Parameter | Description |
|-----------|-------------|
| `--image` | Path to input spectrogram image file |
| `--audio` | Path for output audio file (WAV, MP3, etc.) |

#### Example:

```
python -m riffusion.cli image-to-audio --image spectrogram_image.png --audio output_clip.wav
```

Sources: [README.md:119-121]()

### audio-to-image

Converts an audio file to a spectrogram image representation. This is useful for visualizing audio or preparing it for further processing with the Riffusion pipeline.

```
python -m riffusion.cli audio-to-image --audio [input_audio] --image [output_image]
```

#### Parameters:

| Parameter | Description |
|-----------|-------------|
| `--audio` | Path to input audio file |
| `--image` | Path for output spectrogram image |

Sources: [README.md:104-121]()

### sample-clips

Extracts sample clips from longer audio files. This is useful for creating training data or for processing segments of larger audio files.

```
python -m riffusion.cli sample-clips [options]
```

Sources: [README.md:104-121]()

### print-exif

Displays the EXIF metadata stored in spectrogram images. This metadata contains the parameters used to create the spectrogram, which are essential for accurate audio reconstruction.

```
python -m riffusion.cli print-exif --image [image_path]
```

#### Parameters:

| Parameter | Description |
|-----------|-------------|
| `--image` | Path to spectrogram image file |

Sources: [README.md:104-121]()

## Data Flow in CLI Operations

The following diagram illustrates how data flows through the CLI when performing common operations:

```mermaid
graph LR
    subgraph "Audio to Image Conversion"
        AudioFile["Audio File"] --> |"audio-to-image"| SpectrogramConverter["SpectrogramConverter"]
        SpectrogramConverter --> SpectrogramParams["Apply SpectrogramParams"]
        SpectrogramParams --> MelSpectrogram["Generate Mel Spectrogram"]
        MelSpectrogram --> ImageProcessing["Image Processing"]
        ImageProcessing --> SpectrogramImage["Spectrogram Image + EXIF Metadata"]
    end
    
    subgraph "Image to Audio Conversion"
        SpectrogramImage2["Spectrogram Image"] --> |"image-to-audio"| ExtractEXIF["Extract EXIF Metadata"]
        ExtractEXIF --> ExtractMel["Extract Mel Spectrogram"]
        ExtractMel --> PhaseReconstruction["Griffin-Lim Phase Reconstruction"]
        PhaseReconstruction --> AudioProcessing["Audio Processing"]
        AudioProcessing --> OutputAudio["Output Audio File"]
    end
```

Sources: [README.md:104-121]()

## Integration with Core Components

The CLI serves as a direct interface to Riffusion's core components. This diagram shows how CLI commands connect to the underlying system architecture:

```mermaid
graph TD
    CLI["Command Line Interface"] --> RiffusionCommands["Riffusion Commands"]
    
    subgraph "CLI to Core Integration"
        RiffusionCommands --> AudioImageConversion["Audio-Image Conversion"]
        RiffusionCommands --> MetadataManagement["Metadata Management"]
        RiffusionCommands --> AudioProcessing["Audio Processing"]
        
        AudioImageConversion --> SpectrogramImageConverter["SpectrogramImageConverter"]
        MetadataManagement --> EXIFUtilities["EXIF Utilities"]
        AudioProcessing --> AudioUtilities["Audio Utilities"]
        
        SpectrogramImageConverter --> CorePipeline["RiffusionPipeline"]
        EXIFUtilities --> SpectrogramParams["SpectrogramParams"]
        AudioUtilities --> TorchAudio["Torch Audio Framework"]
    end
```

Sources: [README.md:104-121]()

## Best Practices

When using the Riffusion CLI, consider the following best practices:

1. **File formats:** While WAV is natively supported, other formats like MP3 require ffmpeg installation (as mentioned in the README)

2. **Error handling:** Check command output for errors, particularly related to file permissions or format issues

3. **Backend selection:** The CLI uses the same backends as the rest of Riffusion (CPU, CUDA, MPS) - performance will vary accordingly

4. **Audio quality:** The quality of audio conversion depends on the spectrogram parameters and image resolution

5. **Automation:** The CLI is ideal for scripting and batch processing tasks, allowing integration into larger workflows

Sources: [README.md:52-60](), [README.md:68-102]()

## Use Cases

The CLI is particularly well-suited for:

- Batch processing of audio files
- Integrating Riffusion into automated workflows
- Command-line-based applications and scripts
- Server-side processing without a graphical interface
- Development and testing of Riffusion components

For interactive use cases, the Streamlit web application typically provides a more intuitive interface.

---

# Page: Streamlit Web Application

# Streamlit Web Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [riffusion/streamlit/playground.py](riffusion/streamlit/playground.py)
- [riffusion/streamlit/util.py](riffusion/streamlit/util.py)

</details>



The Riffusion Streamlit web application provides an interactive interface for using Riffusion's audio generation and manipulation capabilities. This page documents the structure, components, and functionality of the Streamlit interface.

For information about the command-line interface, see [Command Line Interface](#3.1). For the REST API, see [REST API](#3.3).

## Overview

The Streamlit application serves as a user-friendly frontend to Riffusion's core components, allowing users to generate audio from text prompts, transform existing audio using text, split audio into separate stems, and more - all through an intuitive web interface.

```mermaid
graph TD
    subgraph "Streamlit Web Application"
        WebUI["playground.py"]
        Pages["Task Pages"]
        Utils["util.py"]
    end

    subgraph "Core Components"
        RiffusionPipeline["RiffusionPipeline"]
        SpectrogramConverter["SpectrogramImageConverter"]
        AudioSplitter["AudioSplitter"]
    end

    WebUI --> Pages
    Pages --> Utils
    Utils --> RiffusionPipeline
    Utils --> SpectrogramConverter
    Utils --> AudioSplitter
```

Sources: [riffusion/streamlit/playground.py:1-38](), [riffusion/streamlit/util.py:1-437]()

## Application Structure

The Streamlit application is organized as a multi-page application with a sidebar navigation menu.

```mermaid
graph LR
    subgraph "Entry Point"
        playground["playground.py"]
    end

    subgraph "Pages"
        home["tasks.home"]
        text2audio["tasks.text_to_audio"]
        audio2audio["tasks.audio_to_audio"]
        interpolation["tasks.interpolation"]
        splitter["tasks.split_audio"]
        batch["tasks.text_to_audio_batch"]
        clips["tasks.sample_clips"]
        img2audio["tasks.image_to_audio"]
    end

    playground --> home
    playground --> text2audio
    playground --> audio2audio
    playground --> interpolation
    playground --> splitter
    playground --> batch
    playground --> clips
    playground --> img2audio
```

Sources: [riffusion/streamlit/playground.py:7-16]()

The main entry point of the application is the `playground.py` file, which sets up the page configuration and provides a sidebar for navigation between different tasks.

| Page | Description |
|------|-------------|
| 🎛️ Home | Introduction to the application |
| 🌊 Text to Audio | Generate audio from text prompts |
| ✨ Audio to Audio | Transform existing audio using text prompts |
| 🎭 Interpolation | Demonstrate interpolation between prompts |
| ✂️ Audio Splitter | Split audio into separate stems |
| 📜 Text to Audio Batch | Batch generation of audio from text |
| 📎 Sample Clips | Explore sample audio clips |
| ⏈ Spectrogram to Audio | Convert spectrogram images to audio |

Sources: [riffusion/streamlit/playground.py:7-16]()

## Utility Functions

The Streamlit application relies on a set of utility functions defined in `util.py` that provide cached wrappers around core Riffusion functionalities. These utilities handle model loading, inference, audio processing, and UI elements.

### Model Loading Utilities

```mermaid
graph TD
    subgraph "Model Loading Utilities"
        load_riffusion_checkpoint["@st.cache_resource\nload_riffusion_checkpoint()"]
        load_stable_diffusion_pipeline["@st.cache_resource\nload_stable_diffusion_pipeline()"]
        load_stable_diffusion_img2img_pipeline["@st.cache_resource\nload_stable_diffusion_img2img_pipeline()"]
        load_magic_mix_pipeline["@st.cache_resource\nload_magic_mix_pipeline()"]
    end

    subgraph "Model Types"
        riffusion["RiffusionPipeline"]
        sd["StableDiffusionPipeline"]
        img2img["StableDiffusionImg2ImgPipeline"]
        magicmix["DiffusionPipeline (magic_mix)"]
    end

    load_riffusion_checkpoint --> riffusion
    load_stable_diffusion_pipeline --> sd
    load_stable_diffusion_img2img_pipeline --> img2img
    load_magic_mix_pipeline --> magicmix
```

Sources: [riffusion/streamlit/util.py:36-49](), [riffusion/streamlit/util.py:52-77](), [riffusion/streamlit/util.py:120-145](), [riffusion/streamlit/util.py:301-314]()

These functions use Streamlit's caching mechanisms (`@st.cache_resource`) to efficiently load model checkpoints without reloading them for every operation.

### Audio Processing Utilities

```mermaid
graph TD
    subgraph "Audio Processing"
        spectrogram_image_converter["@st.cache_resource\nspectrogram_image_converter()"]
        spectrogram_image_from_audio["@st.cache\nspectrogram_image_from_audio()"]
        audio_segment_from_spectrogram_image["@st.cache_data\naudio_segment_from_spectrogram_image()"]
        audio_bytes_from_spectrogram_image["@st.cache_data\naudio_bytes_from_spectrogram_image()"]
        load_audio_file["@st.cache_data\nload_audio_file()"]
        get_audio_splitter["@st.cache_resource\nget_audio_splitter()"]
    end

    subgraph "Core Components"
        converter["SpectrogramImageConverter"]
        splitter["AudioSplitter"]
    end

    spectrogram_image_converter --> converter
    spectrogram_image_from_audio --> spectrogram_image_converter
    audio_segment_from_spectrogram_image --> spectrogram_image_converter
    audio_bytes_from_spectrogram_image --> audio_segment_from_spectrogram_image
    get_audio_splitter --> splitter
```

Sources: [riffusion/streamlit/util.py:187-227](), [riffusion/streamlit/util.py:292-298]()

These utilities handle converting between audio files and spectrogram images, which is a core functionality of Riffusion.

### Inference Utilities

The application provides several cached functions for running inference with the models:

1. `run_txt2img` - Generate images from text prompts
2. `run_img2img` - Transform images based on text prompts
3. `run_img2img_magic_mix` - Apply "magic mix" transformation to images

These functions are wrapped with Streamlit's caching to avoid redundant computations.

Sources: [riffusion/streamlit/util.py:148-184](), [riffusion/streamlit/util.py:317-351](), [riffusion/streamlit/util.py:354-396]()

### UI Helper Utilities

```mermaid
graph TD
    subgraph "UI Helpers"
        select_device["select_device()"]
        select_audio_extension["select_audio_extension()"]
        select_scheduler["select_scheduler()"]
        select_checkpoint["select_checkpoint()"]
        display_and_download_audio["display_and_download_audio()"]
        StreamlitCounter["StreamlitCounter class"]
    end

    subgraph "User Interface"
        sidebar["st.sidebar"]
        audio_player["st.audio"]
        download_button["st.download_button"]
    end

    select_device --> sidebar
    select_audio_extension --> sidebar
    select_scheduler --> sidebar
    select_checkpoint --> sidebar
    display_and_download_audio --> audio_player
    display_and_download_audio --> download_button
```

Sources: [riffusion/streamlit/util.py:230-287](), [riffusion/streamlit/util.py:399-436]()

These functions provide common UI elements and functionality used across different pages of the application.

## Thread Safety

The Streamlit application uses a global lock to prevent concurrent access to model pipelines, ensuring thread safety:

```mermaid
graph TD
    subgraph "Thread Safety"
        pipeline_lock["@st.cache_resource\npipeline_lock()"]
        lock["threading.Lock()"]
    end

    subgraph "Inference Functions"
        run_txt2img["run_txt2img()"]
        run_img2img["run_img2img()"]
        run_img2img_magic_mix["run_img2img_magic_mix()"]
    end

    pipeline_lock --> lock
    run_txt2img -- "with pipeline_lock()" --> lock
    run_img2img -- "with pipeline_lock()" --> lock
    run_img2img_magic_mix -- "with pipeline_lock()" --> lock
```

Sources: [riffusion/streamlit/util.py:112-117](), [riffusion/streamlit/util.py:164](), [riffusion/streamlit/util.py:334](), [riffusion/streamlit/util.py:367]()

## Page Integration Pattern

Each page in the Streamlit application follows a similar pattern:

1. Import necessary utilities from `util.py`
2. Define a `render()` function that constructs the UI
3. Use cached utility functions for expensive operations
4. Provide relevant UI controls specific to the page's functionality

The main `playground.py` script imports each page's module dynamically based on user selection and calls its `render()` function.

Sources: [riffusion/streamlit/playground.py:19-29]()

## Default Configuration

The application provides sensible defaults for various settings:

| Setting | Default | Notes |
|---------|---------|-------|
| Model Checkpoint | `riffusion/riffusion-model-v1` | The default Riffusion model |
| Scheduler | `DPMSolverMultistepScheduler` | First option in scheduler list |
| Device | CUDA if available, otherwise CPU or MPS | Selects the best available device |
| Audio Format | MP3 if FFmpeg is available, otherwise WAV | Depends on system configuration |

Sources: [riffusion/streamlit/util.py:21-33](), [riffusion/streamlit/util.py:230-263]()

## Running the Application

The entry point for the Streamlit application is the `playground.py` file, which can be run directly to start the application or through the Streamlit CLI:

```
python -m riffusion.streamlit.playground
```

or

```
streamlit run riffusion/streamlit/playground.py
```

Sources: [riffusion/streamlit/playground.py:32-37]()

## Detailed Task Pages

For more information about specific task pages, see:
- [Text to Audio Generation](#3.2.1)
- [Audio to Audio Transformation](#3.2.2)
- [Audio Splitting](#3.2.3)

---

# Page: Text to Audio Generation

# Text to Audio Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [riffusion/streamlit/tasks/text_to_audio.py](riffusion/streamlit/tasks/text_to_audio.py)
- [riffusion/streamlit/tasks/text_to_audio_batch.py](riffusion/streamlit/tasks/text_to_audio_batch.py)
- [riffusion/streamlit/util.py](riffusion/streamlit/util.py)

</details>



This document describes the Text to Audio Generation feature in Riffusion, which allows users to generate audio clips directly from text prompts. For information about transforming existing audio using text prompts, see [Audio to Audio Transformation](#3.2.2).

## Overview

The Text to Audio Generation feature provides a straightforward interface for creating audio content using natural language descriptions. This process leverages Riffusion's core pipeline to convert text prompts into spectrograms (visual representations of audio), which are then transformed into playable audio files.

```mermaid
graph TD
    subgraph "Text to Audio Process"
        prompt["Text Prompt"] --> StableDiffusion["Stable Diffusion Pipeline"]
        neg_prompt["Negative Prompt (Optional)"] --> StableDiffusion
        seed["Seed Value"] --> StableDiffusion
        StableDiffusion --> SpectrogramImage["Spectrogram Image"]
        SpectrogramImage --> SpectrogramConverter["Spectrogram Image Converter"]
        SpectrogramParams["Spectrogram Parameters"] --> SpectrogramConverter
        SpectrogramConverter --> AudioSegment["Audio Segment"]
        AudioSegment --> AudioFile["Audio File (MP3, WAV, etc.)"]
    end
```

Sources: [riffusion/streamlit/tasks/text_to_audio.py:93-117](), [riffusion/streamlit/util.py:148-227]()

## Interface

The Text to Audio Generation feature is implemented as a Streamlit interface, providing an intuitive web-based UI for users to interact with the system.

### Main Controls

The interface offers the following primary controls:

- **Prompt**: The text description of the audio you want to generate
- **Negative Prompt**: Text describing elements you want to avoid in the generated audio
- **Number of Clips**: How many variations to generate (with incrementing seeds)
- **Seed**: Starting random seed that determines the output variation
- **Device**: Computing device to use (CUDA recommended for GPU acceleration)
- **Output Format**: Audio file format (MP3, WAV, etc.)

### Advanced Settings

Additional parameters available in the sidebar:

- **Inference Steps**: Number of denoising steps (higher = better quality but slower)
- **Width**: Spectrogram image width (affects audio length)
- **Guidance**: How strictly the model follows the text prompt (higher = more faithful to prompt)
- **Scheduler**: Diffusion scheduler algorithm 
- **Use 20kHz**: Option to generate higher-frequency audio (up to 20kHz vs the default 10kHz)

Sources: [riffusion/streamlit/tasks/text_to_audio.py:27-71]()

## Technical Implementation

The implementation follows a pipeline architecture that connects various components to transform text into audio.

```mermaid
sequenceDiagram
    participant User
    participant StreamlitUI as "Streamlit UI (text_to_audio.py)"
    participant Pipeline as "StableDiffusion Pipeline"
    participant Converter as "SpectrogramImageConverter"
    
    User->>StreamlitUI: Enter prompt and parameters
    Note over StreamlitUI: Validate inputs
    
    StreamlitUI->>Pipeline: run_txt2img(prompt, steps, guidance, seed...)
    Note over Pipeline: Generate spectrogram image
    Pipeline-->>StreamlitUI: Return spectrogram image
    
    StreamlitUI->>Converter: audio_segment_from_spectrogram_image(image, params)
    Note over Converter: Convert image to audio using Griffin-Lim algorithm
    Converter-->>StreamlitUI: Return audio segment
    
    StreamlitUI->>User: Display and offer download of audio
```

Sources: [riffusion/streamlit/tasks/text_to_audio.py:92-117](), [riffusion/streamlit/util.py:148-227]()

### Key Functions

The process relies on several core functions:

1. `run_txt2img()`: Cached function that handles text-to-image generation using Stable Diffusion
   - Located in [riffusion/streamlit/util.py:148-184]()
   - Takes parameters for prompt, steps, guidance, seed, etc.
   - Returns a spectrogram image

2. `audio_segment_from_spectrogram_image()`: Converts spectrogram images to audio
   - Located in [riffusion/streamlit/util.py:205-212]()
   - Uses the SpectrogramImageConverter with specific parameters
   - Returns a pydub AudioSegment

3. `display_and_download_audio()`: Handles the UI for playing and downloading audio
   - Located in [riffusion/streamlit/util.py:417-436]()
   - Provides proper file naming and format handling

Sources: [riffusion/streamlit/util.py:148-184](), [riffusion/streamlit/util.py:205-212](), [riffusion/streamlit/util.py:417-436]()

## Spectrogram Parameters

The audio generation quality and characteristics are determined by the spectrogram parameters:

| Parameter | Default Value | High-Quality Setting | Description |
|-----------|---------------|----------------------|-------------|
| min_frequency | 0 Hz | 10 Hz | Lowest frequency in the spectrogram |
| max_frequency | 10,000 Hz | 20,000 Hz | Highest frequency in the spectrogram |
| sample_rate | 22,050 Hz | 44,100 Hz | Audio sampling rate |
| stereo | False | True | Whether to generate stereo audio |

These parameters can be adjusted to balance quality and computational requirements. The "Use 20kHz" checkbox in the interface enables high-quality settings.

Sources: [riffusion/streamlit/tasks/text_to_audio.py:77-89]()

## Batch Processing

For generating multiple audio clips from different prompts, Riffusion provides a batch processing interface. This feature allows users to:

1. Upload a JSON file containing multiple prompts and parameters
2. Generate audio for all entries in a single operation
3. Optionally save all outputs to disk

### Batch JSON Format

```json
{
  "params": {
    "checkpoint": "riffusion/riffusion-model-v1",
    "scheduler": "DPMSolverMultistepScheduler",
    "num_inference_steps": 50,
    "guidance": 7.0,
    "width": 512
  },
  "entries": [
    {
      "prompt": "Church bells",
      "seed": 42
    },
    {
      "prompt": "electronic beats",
      "negative_prompt": "drums",
      "seed": 100
    }
  ]
}
```

The batch processing system executes the same text-to-image-to-audio pipeline on each entry, creating a collection of audio clips with the specified characteristics.

Sources: [riffusion/streamlit/tasks/text_to_audio_batch.py:10-36](), [riffusion/streamlit/tasks/text_to_audio_batch.py:132-178]()

## Tips for Effective Prompts

The quality and characteristics of the generated audio depend significantly on the text prompts provided. Here are some tips for creating effective prompts:

- Be specific about musical elements (instruments, genre, tempo, mood)
- Use descriptive adjectives (smooth, energetic, distorted)
- Mention specific artists or styles for stylistic references
- Use negative prompts to avoid unwanted elements

Example: "A smooth jazz piano solo with light percussion and warm bass, inspired by Bill Evans" will likely produce better results than simply "jazz music".

## Under the Hood

Behind the scenes, text-to-audio generation uses a modified Stable Diffusion model trained specifically for audio spectrograms. The process involves:

1. Encoding the text prompt using a CLIP text encoder
2. Generating a spectrogram image using a diffusion model
3. Converting the spectrogram image back to audio using the Griffin-Lim algorithm for phase reconstruction

This approach allows leveraging powerful image generation capabilities for audio creation, with the spectrogram serving as an intermediate representation that bridges the visual and audio domains.

Sources: [riffusion/streamlit/util.py:52-77](), [riffusion/streamlit/util.py:187-227]()

---

# Page: Audio to Audio Transformation

# Audio to Audio Transformation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [riffusion/streamlit/tasks/audio_to_audio.py](riffusion/streamlit/tasks/audio_to_audio.py)
- [riffusion/streamlit/util.py](riffusion/streamlit/util.py)

</details>



This page documents the Audio to Audio transformation feature in Riffusion, which allows users to modify existing audio using text prompts. The system processes uploaded audio through a spectrogram-based diffusion model to transform its characteristics while preserving its overall structure. For information about generating audio from text without an initial audio input, see [Text to Audio Generation](#3.2.1).

## Overview

Audio to Audio transformation enables users to:
- Transform existing audio with text prompts
- Interpolate between two different prompts across the duration of the audio
- Process audio files of arbitrary length
- Control the strength of the transformation

```mermaid
graph TD
    subgraph "Audio to Audio Transformation Flow"
        AudioFile["Source Audio File"] --> SplitAudio["Split Into Overlapping Clips"]
        SplitAudio --> ConvertToSpectrograms["Convert To Spectrogram Images"]
        ConvertToSpectrograms --> ModifySpectrograms["Modify With Text Prompt"]
        ModifySpectrograms --> ConvertToAudio["Convert Back To Audio"]
        ConvertToAudio --> StitchAudio["Stitch With Crossfade"]
        StitchAudio --> FinalAudio["Transformed Audio"]
    end
```

Sources: [riffusion/streamlit/tasks/audio_to_audio.py:17-331]()

## How It Works

The Audio to Audio transformation works by:

1. **Slicing the audio** into overlapping clips of configurable duration
2. **Converting each clip** to a spectrogram image
3. **Modifying the spectrogram** using the diffusion model guided by a text prompt
4. **Converting the modified spectrogram** back to audio
5. **Stitching the audio clips** together with crossfading to eliminate seams

```mermaid
sequenceDiagram
    participant User
    participant Interface as "Streamlit Interface"
    participant Converter as "SpectrogramImageConverter"
    participant Pipeline as "RiffusionPipeline"
    participant Util as "Audio Utilities"
    
    User->>Interface: Upload audio file
    User->>Interface: Enter text prompt(s)
    User->>Interface: Set parameters
    User->>Interface: Start transformation
    
    Interface->>Interface: Slice audio into clips
    
    loop For each clip
        Interface->>Converter: Convert to spectrogram
        Converter-->>Interface: Return spectrogram image
        
        Interface->>Pipeline: Modify spectrogram with prompt
        Pipeline-->>Interface: Return modified spectrogram
        
        Interface->>Converter: Convert back to audio
        Converter-->>Interface: Return modified audio
    end
    
    Interface->>Util: Stitch audio clips with crossfade
    Util-->>Interface: Return combined audio
    
    Interface->>User: Display and offer download of result
```

Sources: [riffusion/streamlit/tasks/audio_to_audio.py:210-324]()

## Key Parameters and Options

The Audio to Audio transformation offers several parameters to control the transformation process:

| Parameter | Description |
|-----------|-------------|
| Prompt | The text description used to guide the audio transformation |
| Denoising Strength | Controls how strongly the prompt affects the audio (0.4 for light, 0.55 for heavy) |
| Seed | Random seed for reproducible results |
| Guidance | Controls how strictly the model follows the text prompt |
| Steps per Sample | Number of denoising steps in the diffusion process |

### Additional Options

- **Interpolation Mode**: Allows blending between two different prompts across the duration of the audio
- **Magic Mix**: An alternative transformation method with different parameters (kmin, kmax, mix factor)
- **High Frequency Mode**: Option to use extended frequency range (20kHz instead of 10kHz)
- **Scheduler Selection**: Different diffusion schedulers for various quality/speed tradeoffs

Sources: [riffusion/streamlit/tasks/audio_to_audio.py:48-166]()

## Technical Implementation

The Audio to Audio transformation is implemented as a Streamlit page within the Riffusion interface. The core components involved are:

```mermaid
graph LR
    subgraph "Key Components"
        AudioToAudio["audio_to_audio.py"] --> StreamlitUtil["streamlit_util.py"]
        AudioToAudio --> SpectrogramConverter["SpectrogramImageConverter"]
        AudioToAudio --> AudioUtil["audio_util.py"]
        
        StreamlitUtil --> RiffusionPipeline["RiffusionPipeline"]
        StreamlitUtil --> ImgToImgPipeline["StableDiffusionImg2ImgPipeline"]
        
        SpectrogramConverter --> SpectrogramParams["SpectrogramParams"]
    end
```

Sources: [riffusion/streamlit/tasks/audio_to_audio.py:1-16](), [riffusion/streamlit/util.py:12-16]()

### Process Flow

The code execution follows these key steps:

1. **User uploads audio**: The system loads the audio file and validates its sample rate
   ```python
   segment = streamlit_util.load_audio_file(audio_file)
   ```

2. **Audio slicing**: The audio is sliced into overlapping clips
   ```python
   clip_segments = slice_audio_into_clips(
       segment=segment,
       clip_start_times=clip_start_times,
       clip_duration_s=clip_duration_s,
   )
   ```

3. **For each clip**:
   - Convert to spectrogram image
   - Resize to ensure dimensions are multiples of 32 (model requirement)
   - Apply img2img transformation using the text prompt
   - Convert back to audio

4. **Stitch audio clips**: The transformed clips are combined with crossfading
   ```python
   combined_segment = audio_util.stitch_segments(result_segments, crossfade_s=overlap_duration_s)
   ```

Sources: [riffusion/streamlit/tasks/audio_to_audio.py:173-330]()

## Interpolation Mode

When interpolation is enabled, the system creates a smooth transition between two different prompts, seeds, or denoising values across the duration of the audio.

```mermaid
graph TD
    subgraph "Interpolation Process"
        AudioClips["Audio Clips"] --> AlphaValues["Calculate Alpha Values"]
        AlphaValues --> Interpolation["Interpolate Between Prompts"]
        
        PromptA["Prompt A"] --> Interpolation
        PromptB["Prompt B"] --> Interpolation
        
        Interpolation --> ModifiedSpectrograms["Modified Spectrograms"]
        ModifiedSpectrograms --> StitchedAudio["Stitched Audio"]
    end
```

This feature is useful for creating smooth transitions between different audio characteristics or for creating evolving soundscapes.

Sources: [riffusion/streamlit/tasks/audio_to_audio.py:109-206]()

## User Interface

The Audio to Audio transformation is available through the Streamlit web interface at the "Audio to Audio" page. The interface provides:

- Upload field for audio files
- Text input for prompt(s)
- Controls for transformation parameters
- Visualization of the original and transformed audio clips
- Download button for the resulting audio

The interface also allows users to see intermediate steps in the process, such as the spectrograms before and after transformation.

Sources: [riffusion/streamlit/tasks/audio_to_audio.py:17-42]()

## Best Practices

For optimal results with Audio to Audio transformation:

- Start with a **denoising strength of 0.4** for subtle changes or **0.55** for more dramatic transformations
- Use **clear, descriptive prompts** that specify the desired instrument, genre, or sound characteristics
- Experiment with different **seeds** to find variations that best match your vision
- When using **interpolation**, choose complementary prompts that create an interesting transition
- For longer audio files, **adjust the clip duration** to balance processing time with transformation quality

Sources: [riffusion/streamlit/tasks/audio_to_audio.py:25-42]()

---

# Page: Audio Splitting

# Audio Splitting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [riffusion/audio_splitter.py](riffusion/audio_splitter.py)

</details>



## Purpose and Overview

The Audio Splitting feature allows users to decompose audio files into separate instrumental stems (such as drums, bass, vocals, and other instruments) using the Streamlit web interface. This capability leverages source separation technology to extract individual components from mixed audio tracks.

For information about audio transformation rather than splitting, see [Audio to Audio Transformation](#3.2.2).

Sources: [riffusion/audio_splitter.py:16-65]()

## Technical Implementation

Riffusion implements audio splitting through integration with the Demucs source separation model. The primary implementation uses a command-line interface to the Demucs tool, while a deprecated PyTorch-based implementation is also maintained in the codebase.

```mermaid
graph TD
    subgraph "Audio Splitting Architecture"
        AudioInput["Input Audio"]
        SplitFunction["split_audio() Function"]
        DemucsCmd["Demucs Command"]
        TempStorage["Temporary Storage"]
        StemOutput["Separated Stems Dictionary"]
        
        AudioInput --> SplitFunction
        SplitFunction --> |"Export to temp MP3"| TempStorage
        SplitFunction --> |"Execute command"| DemucsCmd
        DemucsCmd --> |"Process audio"| TempStorage
        TempStorage --> |"Load stems"| StemOutput
    end
```

Sources: [riffusion/audio_splitter.py:16-65]()

### Primary Implementation: `split_audio` Function

The main audio splitting functionality is provided by the `split_audio` function, which:

1. Takes a pydub AudioSegment as input
2. Temporarily saves the audio file
3. Invokes the Demucs command-line tool
4. Loads the resulting separated stems
5. Returns a dictionary of stem names mapped to audio segments

Key parameters include:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `model_name` | "htdemucs_6s" | The Demucs model to use for separation |
| `extension` | "wav" | Output file format |
| `jobs` | 4 | Number of parallel jobs for processing |
| `device` | "cuda" | Processing device (CUDA for GPU acceleration) |

Sources: [riffusion/audio_splitter.py:16-65]()

### Alternate Implementation: `AudioSplitter` Class

The repository also contains a deprecated `AudioSplitter` class that implements source separation directly using PyTorch and the HDemucs model.

```mermaid
classDiagram
    class AudioSplitter {
        +segment_length_s: float
        +overlap_s: float
        +device: str
        +model: HDemucs
        +load_model() HDemucs
        +split(audio) Dict[str, AudioSegment]
        +separate_sources(waveform, sample_rate) Tensor
    }
```

Sources: [riffusion/audio_splitter.py:68-187]()

## Data Flow

The audio splitting process follows a specific data flow that processes the original audio into separate stems:

```mermaid
graph LR
    subgraph "Audio Splitting Data Flow"
        InputAudio["Input Audio File"]
        TempDir["Temporary Directory"]
        DemucsProcess["Demucs Process"]
        StemFiles["Stem Files"]
        StemDict["Stem Dictionary"]
        
        InputAudio -->|"1. Export to MP3"| TempDir
        TempDir -->|"2. Process with model"| DemucsProcess
        DemucsProcess -->|"3. Generate stem files"| StemFiles
        StemFiles -->|"4. Load into memory"| StemDict
        StemDict -->|"5. Return to UI"| OutputStems["Output Stems:\n- drums\n- bass\n- vocals\n- other"]
    end
```

Sources: [riffusion/audio_splitter.py:16-65]()

## Using Audio Splitting in Streamlit

The Audio Splitting feature is available as a dedicated page in the Streamlit web interface. While the exact UI code isn't provided in the excerpts, based on the system architecture, users can:

1. Upload an audio file
2. Select splitting parameters (model, quality, etc.)
3. Process the audio
4. Download individual stems

```mermaid
sequenceDiagram
    participant User
    participant StreamlitUI as "Streamlit UI"
    participant AudioSplitterModule as "Audio Splitter Module"
    participant Demucs as "Demucs Engine"
    
    User->>StreamlitUI: Upload audio file
    User->>StreamlitUI: Configure splitting parameters
    User->>StreamlitUI: Initiate splitting
    StreamlitUI->>AudioSplitterModule: Call split_audio()
    AudioSplitterModule->>Demucs: Invoke via subprocess
    Demucs->>AudioSplitterModule: Return separated stems
    AudioSplitterModule->>StreamlitUI: Return stem dictionary
    StreamlitUI->>User: Display playback controls
    StreamlitUI->>User: Provide stem download options
```

Sources: [riffusion/audio_splitter.py:16-65]()

## Technical Details

### Demucs Implementation

The `split_audio` function uses the Demucs command-line tool, which must be installed separately. The function:

1. Creates a temporary directory
2. Exports the audio segment to this directory
3. Calls the Demucs command with specified parameters
4. Loads the resulting stems into memory
5. Cleans up temporary files

Example command structure:
```
demucs audio.mp3 --name htdemucs_6s --out /tmp/dir --jobs 4 --device cuda
```

Sources: [riffusion/audio_splitter.py:32-54]()

### Stem Handling

After processing, the system collects the separate audio stems:

```python
# Load the stems
stems = {}
for stem_path in tmp_dir.glob(f"{model_name}/audio/*.{extension}"):
    stem = pydub.AudioSegment.from_file(stem_path)
    stems[stem_path.stem] = stem
```

Typical stems produced include:
- Drums
- Bass
- Vocals
- Other (remaining instruments)

Some models may produce additional stems depending on their configuration.

Sources: [riffusion/audio_splitter.py:56-61]()

## Usage Notes

1. **Hardware Requirements**: Audio splitting is computationally intensive. GPU acceleration (CUDA) is recommended for reasonable processing times.

2. **Quality Considerations**: Separation quality varies based on:
   - The complexity of the original audio
   - The selected model
   - The audio quality of the source file

3. **Model Selection**: The default "htdemucs_6s" model provides a good balance of quality and speed. Other models may be available depending on your Demucs installation.

4. **Limitations**: Perfect separation is not always possible, especially for complex mixes or recordings with heavy effects.

Sources: [riffusion/audio_splitter.py:16-65]()

---

# Page: REST API

# REST API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [riffusion/__init__.py](riffusion/__init__.py)
- [riffusion/datatypes.py](riffusion/datatypes.py)
- [riffusion/server.py](riffusion/server.py)

</details>



This document details the REST API provided by Riffusion, which allows developers to interact programmatically with the Riffusion audio generation system. The API enables remote access to Riffusion's core functionality for generating music from text prompts through spectrogram image manipulation.

For information about the command line interface, see [Command Line Interface](#3.1). For details about the web application, see [Streamlit Web Application](#3.2).

## 1. API Overview

The Riffusion REST API is implemented as a Flask server that exposes the core model functionality through HTTP endpoints. It facilitates text-to-audio generation by accepting structured JSON requests and returning spectrogram images and corresponding audio files.

```mermaid
graph TD
    subgraph "Client Applications"
        Client["External Client"]
    end

    subgraph "Riffusion API Server"
        Flask["Flask Server"]
        RunInference["/run_inference/ endpoint"]
        ComputeRequest["compute_request() function"]
        
        Pipeline["RiffusionPipeline"]
        Converter["SpectrogramImageConverter"]
        
        SeedImages["Seed Images Directory"]
    end

    Client -->|"POST JSON Request"| Flask
    Flask -->|"Routes request"| RunInference
    RunInference -->|"Processes request"| ComputeRequest
    ComputeRequest -->|"Loads seed image"| SeedImages
    ComputeRequest -->|"Generates spectrogram"| Pipeline
    ComputeRequest -->|"Converts to audio"| Converter
    ComputeRequest -->|"Returns JSON Response"| RunInference
    RunInference -->|"Returns JSON Response"| Client
```

Sources: [riffusion/server.py:24-26](), [riffusion/server.py:75-113](), [riffusion/server.py:116-183]()

## 2. Server Setup and Configuration

The API server can be started with various configuration options to customize its behavior.

### Starting the Server

The server is initialized and started using the `run_app` function, which loads the model checkpoint and starts the Flask application.

```mermaid
flowchart LR
    Start["start_server()"] 
    --> LoadModel["Load RiffusionPipeline"]
    --> ConfigureServer["Configure Flask server"]
    --> RunServer["Start Flask application"]
```

Sources: [riffusion/server.py:39-72]()

### Configuration Options

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `checkpoint` | string | "riffusion/riffusion-model-v1" | Path to the model checkpoint |
| `no_traced_unet` | boolean | False | Whether to avoid using a traced UNet model |
| `device` | string | "cuda" | Device to run the model on (e.g., "cuda", "cpu") |
| `host` | string | "127.0.0.1" | Host address to bind the server to |
| `port` | integer | 3013 | Port number for the server |
| `debug` | boolean | False | Enable Flask debug mode |
| `ssl_certificate` | string | None | Path to SSL certificate file |
| `ssl_key` | string | None | Path to SSL key file |

Sources: [riffusion/server.py:39-72]()

## 3. API Endpoints

### 3.1 `/run_inference/` Endpoint

The primary endpoint of the Riffusion API is `/run_inference/`, which accepts POST requests with a JSON payload that specifies the parameters for audio generation.

**Method**: POST

**URL**: `/run_inference/`

**Request Format**: JSON object conforming to the `InferenceInput` dataclass structure

**Response Format**: JSON object conforming to the `InferenceOutput` dataclass structure

Sources: [riffusion/server.py:75-113]()

## 4. Data Models

The API uses structured data models for both requests and responses, defined as Python dataclasses in the codebase.

### 4.1 Request Data Model

The request must follow the structure of the `InferenceInput` dataclass:

```mermaid
classDiagram
    class PromptInput {
        +string prompt
        +int seed
        +string? negative_prompt
        +float denoising
        +float guidance
    }
    
    class InferenceInput {
        +PromptInput start
        +PromptInput end
        +float alpha
        +int num_inference_steps
        +string seed_image_id
        +string? mask_image_id
    }
    
    InferenceInput --> PromptInput : start
    InferenceInput --> PromptInput : end
```

The `InferenceInput` represents the complete set of parameters required for a single run of the Riffusion model:

| Field | Type | Description |
|-------|------|-------------|
| `start` | `PromptInput` | Starting point of interpolation |
| `end` | `PromptInput` | Ending point of interpolation |
| `alpha` | float | Interpolation factor between start and end (0.0 to 1.0) |
| `num_inference_steps` | integer | Number of diffusion steps to perform |
| `seed_image_id` | string | ID of the seed spectrogram image to use |
| `mask_image_id` | string or null | Optional ID of a mask image |

The `PromptInput` represents parameters for one end of the interpolation:

| Field | Type | Description |
|-------|------|-------------|
| `prompt` | string | Text prompt describing the desired audio |
| `seed` | integer | Random seed for reproducibility |
| `negative_prompt` | string or null | Text prompt describing what to avoid |
| `denoising` | float | Strength of the denoising process (0.0 to 1.0) |
| `guidance` | float | Classifier-free guidance scale |

Sources: [riffusion/datatypes.py:10-57]()

### 4.2 Response Data Model

The response follows the structure of the `InferenceOutput` dataclass:

```mermaid
classDiagram
    class InferenceOutput {
        +string image
        +string audio
        +float duration_s
    }
```

| Field | Type | Description |
|-------|------|-------------|
| `image` | string | Base64-encoded JPEG of the generated spectrogram image (with data URL prefix) |
| `audio` | string | Base64-encoded MP3 of the generated audio (with data URL prefix) |
| `duration_s` | float | Duration of the audio clip in seconds |

Sources: [riffusion/datatypes.py:60-73]()

## 5. Request Processing

The server processes requests through a sequence of steps that transform the input parameters into audio output.

```mermaid
sequenceDiagram
    participant Client
    participant Server as "Flask Server"
    participant Pipeline as "RiffusionPipeline"
    participant Converter as "SpectrogramImageConverter"

    Client->>Server: POST /run_inference/ with InferenceInput JSON
    Server->>Server: Parse JSON into InferenceInput
    Server->>Server: Load seed image
    Server->>Server: Load mask image (if specified)
    Server->>Pipeline: Call riffuse() with parameters
    Pipeline->>Server: Return spectrogram image
    Server->>Converter: Convert spectrogram to audio
    Converter->>Server: Return audio segment
    Server->>Server: Encode image and audio to base64
    Server->>Client: Return InferenceOutput JSON
```

Sources: [riffusion/server.py:116-183]()

### 5.1 Processing Steps

1. The server receives a JSON payload and deserializes it to an `InferenceInput` object.
2. The appropriate seed image is loaded based on the `seed_image_id` parameter.
3. If a `mask_image_id` is provided, the corresponding mask image is loaded.
4. The `RiffusionPipeline` processes the input to generate a spectrogram image.
5. The `SpectrogramImageConverter` transforms the spectrogram image into audio.
6. The resulting image and audio are encoded as base64 strings with appropriate data URL prefixes.
7. The response is assembled as an `InferenceOutput` object and serialized to JSON.

Sources: [riffusion/server.py:116-183]()

## 6. Example Usage

Below is an example of how to call the Riffusion API from a Python client:

```python
import requests
import json

# API endpoint
url = "http://localhost:3013/run_inference/"

# Create the request payload
payload = {
    "start": {
        "prompt": "techno beat with driving bass",
        "seed": 42,
        "denoising": 0.75,
        "guidance": 7.0
    },
    "end": {
        "prompt": "jazzy saxophone solo",
        "seed": 123,
        "denoising": 0.75,
        "guidance": 7.0
    },
    "alpha": 0.5,
    "num_inference_steps": 50,
    "seed_image_id": "og_beat"
}

# Send the request
response = requests.post(url, json=payload)
response_data = json.loads(response.text)

# Process the response
image_base64 = response_data["image"]  # Base64 encoded JPEG with data URL prefix
audio_base64 = response_data["audio"]  # Base64 encoded MP3 with data URL prefix
duration = response_data["duration_s"]  # Duration in seconds
```

## 7. Error Handling

The API implements basic error handling for common issues:

| Error Condition | HTTP Status Code | Response |
|-----------------|------------------|----------|
| Invalid JSON format | 400 | Error message describing the parsing issue |
| Missing required fields | 400 | Error message listing the missing fields |
| Wrong data type | 400 | Error message describing the type mismatch |
| Invalid seed image ID | 400 | Error message indicating the invalid seed image |
| Invalid mask image ID | 400 | Error message indicating the invalid mask image |
| Server-side exceptions | 500 | Internal server error |

Sources: [riffusion/server.py:95-102](), [riffusion/server.py:132-133](), [riffusion/server.py:140-141]()

## 8. Integration with the System Architecture

The REST API serves as a key component in the Riffusion system architecture, providing a standardized interface for external applications to access the core functionality.

```mermaid
graph TD
    subgraph "External Applications"
        WebApp["Web Applications"]
        MobileApp["Mobile Applications"]
        ThirdParty["Third-Party Services"]
    end

    subgraph "Riffusion System"
        API["REST API Server"]
        Core["RiffusionPipeline"]
        Converter["SpectrogramImageConverter"]
        Storage["Seed Images"]
    end

    WebApp -->|"HTTP Requests"| API
    MobileApp -->|"HTTP Requests"| API
    ThirdParty -->|"HTTP Requests"| API
    
    API -->|"Uses"| Core
    API -->|"Uses"| Converter
    API -->|"Reads"| Storage
    
    Core -->|"Generates"| Spectrograms["Spectrogram Images"]
    Converter -->|"Transforms"| Spectrograms
    Converter -->|"Produces"| Audio["Audio Files"]
```

Sources: [riffusion/server.py:1-190]()

The API integrates with the core `RiffusionPipeline` (see [RiffusionPipeline](#2.1)) and the `SpectrogramImageConverter` (see [Spectrogram Conversion](#2.2)) to provide a complete text-to-audio generation service. It serves as the interface between client applications and the underlying model infrastructure.

---

# Page: Deployment Options

# Deployment Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [integrations/README.md](integrations/README.md)
- [integrations/__init__.py](integrations/__init__.py)

</details>



## Purpose and Scope

This document outlines the various ways to deploy and run the Riffusion system, including both local deployment options and cloud-based integrations. It covers running the Flask API server, using the Streamlit playground for interactive exploration, and deploying with cloud platforms such as Baseten and Replicate.

For information about system architecture, see [System Architecture](#1.2). For details on core components, see [Core Components](#2).

## Deployment Overview

Riffusion offers multiple deployment options depending on your needs, from local development environments to scalable cloud deployments.

### Deployment Options Architecture

```mermaid
graph TD
    User["User"] --> LocalDeploy
    User --> CloudDeploy
    
    subgraph "LocalDeploy[Local Deployment]"
        FlaskServer["riffusion.server"]
        StreamlitApp["riffusion.streamlit.playground"]
    end
    
    subgraph "CloudDeploy[Cloud Deployment]"
        BasetenIntegration["integrations.baseten"]
        ReplicateIntegration["integrations.cog_riffusion"]
    end
    
    FlaskServer --> RiffusionCore
    StreamlitApp --> RiffusionCore
    BasetenIntegration --> FlaskServer
    ReplicateIntegration --> RiffusionCore
    
    subgraph "RiffusionCore[Riffusion Core]"
        Pipeline["RiffusionPipeline"]
        Converter["SpectrogramImageConverter"]
    end
```

Sources: [README.md:136-151](), [integrations/README.md:1-27]()

## Local Deployment Options

### Flask API Server

The Flask API server provides Riffusion's capabilities as a REST API, making it suitable for integration with other applications or building custom frontends.

#### Running the Server

To run the Flask server locally:

```bash
python -m riffusion.server --host 127.0.0.1 --port 3013
```

Configuration parameters:
- `--host`: The host address to bind to
- `--port`: The port to listen on
- `--checkpoint`: Optional custom checkpoint directory or HuggingFace ID
- `--device`: Torch device to use (e.g., "cuda", "cpu", "mps")

Once running, the server provides an inference endpoint at `/run_inference` accessible via HTTP POST.

#### Flask Server Architecture

```mermaid
graph TD
    Client["Client Application"] -->|"HTTP POST"| FlaskServer["riffusion.server"]
    
    subgraph "FlaskServer"
        RunInferenceEndpoint["/run_inference Endpoint"]
        ModelInference["run_inference()"]
    end
    
    RunInferenceEndpoint --> ModelInference
    ModelInference --> RiffusionPipeline["RiffusionPipeline"]
    
    RiffusionPipeline -->|"Generate"| SpectrogramImage["Spectrogram Image"]
    SpectrogramImage -->|"Convert"| AudioOutput["Audio Output"]
    
    RunInferenceEndpoint -->|"InferenceOutput JSON"| Client
```

Sources: [README.md:136-173]()

#### API Usage

The server accepts POST requests with a JSON payload containing inference parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `alpha` | float | Interpolation factor between start and end prompts |
| `num_inference_steps` | int | Number of diffusion steps |
| `seed_image_id` | string | ID of seed image to use |
| `start.prompt` | string | Text prompt for the start position |
| `start.seed` | int | Random seed for start position |
| `start.denoising` | float | Denoising strength for start position |
| `start.guidance` | float | Guidance scale for start position |
| `end.prompt` | string | Text prompt for the end position |
| `end.seed` | int | Random seed for end position |
| `end.denoising` | float | Denoising strength for end position |
| `end.guidance` | float | Guidance scale for end position |

The server returns a JSON response with base64-encoded image and audio.

Sources: [README.md:153-181]()

### Streamlit Playground

The Streamlit app provides an interactive web interface for exploring Riffusion's capabilities without requiring programming knowledge.

#### Running the Streamlit App

To launch the Streamlit playground:

```bash
python -m riffusion.streamlit.playground
```

Then access the web interface at http://127.0.0.1:8501/

#### Streamlit App Architecture

```mermaid
graph TD
    User["User"] -->|"Web Browser"| StreamlitApp["riffusion.streamlit.playground"]
    
    subgraph "StreamlitApp"
        TextToAudioPage["Text to Audio Page"]
        AudioToAudioPage["Audio to Audio Page"]
        InterpolationPage["Interpolation Demo"]
        SplitAudioPage["Split Audio Page"]
    end
    
    TextToAudioPage --> RiffusionPipeline["RiffusionPipeline"]
    AudioToAudioPage --> RiffusionPipeline
    InterpolationPage --> RiffusionPipeline
    
    RiffusionPipeline --> SpectrogramConverter["SpectrogramImageConverter"]
    SpectrogramConverter --> AudioOutput["Audio Output"]
    
    AudioOutput --> User
```

Sources: [README.md:123-134]()

## Cloud Deployment Options

### Baseten Integration

[Baseten](https://baseten.com) is a platform for building and deploying machine learning models. The Riffusion integration with Baseten wraps the Flask API server, making it accessible through Baseten's infrastructure for scalable API access.

#### Baseten Deployment Architecture

```mermaid
graph TD
    User["User"] -->|"API Request"| BasetenPlatform["Baseten Platform"]
    
    BasetenPlatform -->|"Hosts"| BasetenIntegration["integrations.baseten"]
    
    BasetenIntegration --> FlaskServer["riffusion.server"]
    
    FlaskServer --> RiffusionPipeline["RiffusionPipeline"]
    RiffusionPipeline -->|"Returns"| User
```

Sources: [integrations/README.md:5-7]()

### Replicate/Cog Integration

[Replicate](https://replicate.com) allows for easy sharing and deployment of ML models. Riffusion can be packaged using [Cog](https://github.com/replicate/cog) and deployed on Replicate.

#### Setting up Replicate/Cog

1. Install Cog and download model weights:
   ```bash
   cog run python -m integrations.cog_riffusion --download_weights
   ```

2. Run predictions locally:
   ```bash
   cog predict -i prompt_a="funky synth solo"
   ```

3. For model owners, push an updated version to Replicate:
   ```bash
   cog login
   cog push r8.im/riffusion/riffusion
   ```

The Riffusion model is available on Replicate at https://replicate.com/riffusion/riffusion.

#### Replicate Deployment Architecture

```mermaid
graph TD
    User["User"] --> ReplicatePlatform["Replicate Platform"]
    
    ReplicatePlatform -->|"Hosts"| CogModel["integrations.cog_riffusion"]
    
    CogModel --> RiffusionPipeline["RiffusionPipeline"]
    
    RiffusionPipeline -->|"Generates"| SpectrogramImage["Spectrogram Image"]
    SpectrogramImage -->|"Converts to"| AudioOutput["Audio Output"]
    
    AudioOutput -->|"Returns to"| User
```

Sources: [integrations/README.md:9-27]()

## Deployment Options Comparison

| Deployment Option | Implementation | Setup | Scalability | Use Case |
|-------------------|----------------|-------|-------------|----------|
| Flask API Server | `riffusion.server` | Local setup with Python | Limited by local hardware | Development, integration with existing apps |
| Streamlit Playground | `riffusion.streamlit.playground` | Local setup with Python | Limited by local hardware | Interactive exploration, experimentation |
| Baseten | `integrations.baseten` | Deployed via Baseten platform | High (managed service) | Production deployment, scalable API access |
| Replicate/Cog | `integrations.cog_riffusion` | Packaged with Cog, deployed to Replicate | High (managed service) | Public sharing, on-demand access |

Sources: [README.md:136-151](), [integrations/README.md:1-27]()

## Hardware Requirements

All deployment options require appropriate hardware for running the stable diffusion model:

- For real-time audio generation (producing audio in under 5 seconds), a GPU that can run the model with approximately 50 steps is needed, such as an NVIDIA 3090 or A10G.
- CPUs are supported but significantly slower
- Apple Silicon (MPS backend) is supported but some operations fall back to CPU

Sources: [README.md:68-102]()

---

# Page: Running the Server

# Running the Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [riffusion/__init__.py](riffusion/__init__.py)
- [riffusion/server.py](riffusion/server.py)

</details>



This document explains how to deploy and configure the Riffusion server, which provides a REST API for generating music and audio using the Riffusion model. It covers server startup, configuration options, API endpoints, and performance considerations. For information about external platform integrations, see [External Integrations](#4.2).

## 1. Server Overview

The Riffusion server is a Flask-based API that loads the Riffusion model and provides an endpoint for generating audio from text prompts. The server is implemented in the `riffusion.server` module.

```mermaid
graph TD
    subgraph "Flask API Server"
        app["flask.Flask app"]
        run_app["run_app() function"]
        run_inference["run_inference() endpoint"]
        compute_request["compute_request() function"]
    end
    
    subgraph "Core Components"
        PIPELINE["PIPELINE: RiffusionPipeline"]
        converter["SpectrogramImageConverter"]
    end
    
    subgraph "Resources"
        SEED_IMAGES_DIR["SEED_IMAGES_DIR"]
    end
    
    Client["Client Application"] -->|"POST /run_inference/"| run_inference
    run_app -->|"Initializes"| PIPELINE
    run_inference -->|"Calls"| compute_request
    compute_request -->|"Uses"| PIPELINE
    compute_request -->|"Uses"| converter
    compute_request -->|"Loads from"| SEED_IMAGES_DIR
    PIPELINE -->|"Generates"| SpecImage["Spectrogram Image"]
    SpecImage -->|"Input to"| converter
    converter -->|"Produces"| AudioSegment["Audio Segment"]
```

Sources: [riffusion/server.py:1-34]()

## 2. Starting the Server

To start the Riffusion server, run:

```bash
python -m riffusion.server --host 127.0.0.1 --port 3013
```

This command will:
1. Initialize the Riffusion model pipeline
2. Start a Flask server on the specified host and port
3. Make the inference API available at `http://127.0.0.1:3013/run_inference`

Sources: [README.md:142-144](), [riffusion/server.py:186-189]()

## 3. Configuration Options

The server accepts several command-line parameters through the `run_app` function:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--checkpoint` | string | "riffusion/riffusion-model-v1" | Model checkpoint path or Hugging Face ID |
| `--no-traced-unet` | flag | False | Disable traced UNet optimization |
| `--device` | string | "cuda" | PyTorch device ("cuda", "cpu", "mps") |
| `--host` | string | "127.0.0.1" | Host address to bind to |
| `--port` | integer | 3013 | Port to listen on |
| `--debug` | flag | False | Enable Flask debug mode |
| `--ssl-certificate` | string | None | Path to SSL certificate file |
| `--ssl-key` | string | None | Path to SSL key file |

Example with custom options:

```bash
python -m riffusion.server --checkpoint custom/checkpoint --device cuda --host 0.0.0.0 --port 8080
```

Sources: [riffusion/server.py:39-72](), [README.md:146-148]()

## 4. API Endpoint: `/run_inference/`

The server exposes a single endpoint for generating audio from text prompts.

### Request Processing Flow

```mermaid
sequenceDiagram
    participant "Client" as client
    participant "run_inference()" as endpoint
    participant "compute_request()" as compute
    participant "RiffusionPipeline.riffuse()" as pipeline
    participant "SpectrogramImageConverter" as converter
    
    client->>endpoint: "POST /run_inference/"
    endpoint->>endpoint: "Parse JSON request"
    endpoint->>endpoint: "Validate InferenceInput"
    endpoint->>compute: "Call with inputs"
    compute->>compute: "Load seed image"
    compute->>compute: "Load mask image (if specified)"
    compute->>pipeline: "Execute model inference"
    pipeline-->>compute: "Return spectrogram image"
    compute->>converter: "audio_from_spectrogram_image()"
    converter-->>compute: "Return audio segment"
    compute->>compute: "Convert to MP3 and base64 encode"
    compute->>compute: "Encode image as JPEG and base64"
    compute->>endpoint: "Return InferenceOutput"
    endpoint->>client: "Return JSON response"
```

Sources: [riffusion/server.py:75-113]()

## 5. Request and Response Format

### 5.1 Request Format (InferenceInput)

The request must be a JSON object conforming to the `InferenceInput` dataclass structure:

```json
{
  "alpha": 0.75,
  "num_inference_steps": 50,
  "seed_image_id": "og_beat",
  "mask_image_id": null,

  "start": {
    "prompt": "church bells on sunday",
    "seed": 42,
    "denoising": 0.75,
    "guidance": 7.0
  },

  "end": {
    "prompt": "jazz with piano",
    "seed": 123,
    "denoising": 0.75,
    "guidance": 7.0
  }
}
```

| Parameter | Description |
|-----------|-------------|
| `alpha` | Interpolation weight between start and end prompts (0.0-1.0) |
| `num_inference_steps` | Number of diffusion steps to perform |
| `seed_image_id` | ID of initial spectrogram image from seed_images directory |
| `mask_image_id` | Optional ID of mask image from seed_images directory |
| `start.prompt` | Text prompt for the start state |
| `start.seed` | Random seed for the start state |
| `start.denoising` | Denoising strength for the start state (0.0-1.0) |
| `start.guidance` | Classifier-free guidance scale for the start state |
| `end.*` | Same parameters for the end state |

Sources: [riffusion/server.py:86-102](), [README.md:153-172]()

### 5.2 Response Format (InferenceOutput)

The response is a JSON object with the following structure:

```json
{
  "image": "data:image/jpeg;base64,/9j/4AAQSkZJRg...",
  "audio": "data:audio/mpeg;base64,SUQzBAAAAAAAI1...",
  "duration_s": 5.12
}
```

| Parameter | Description |
|-----------|-------------|
| `image` | Base64-encoded JPEG image of the generated spectrogram with data URL prefix |
| `audio` | Base64-encoded MP3 audio with data URL prefix |
| `duration_s` | Duration of the audio in seconds |

Sources: [riffusion/server.py:177-181](), [README.md:176-180]()

## 6. Request Processing Implementation

The `compute_request` function handles the main processing logic:

```mermaid
graph TD
    subgraph "compute_request function"
        A["Load seed image"]
        B["Load mask image (if specified)"]
        C["Execute pipeline.riffuse()"]
        D["Create SpectrogramImageConverter"]
        E["Convert spectrogram to audio"]
        F["Export audio to MP3"]
        G["Export image to JPEG"]
        H["Create InferenceOutput"]
    end
    
    A -->|"PIL.Image"| C
    B -->|"Optional PIL.Image"| C
    C -->|"Spectrogram image"| E
    D -->|"Configure"| E
    E -->|"AudioSegment"| F
    C -->|"Spectrogram image"| G
    F -->|"MP3 bytes"| H
    G -->|"JPEG bytes"| H
```

Key implementation details:
1. Seed images are loaded from the `SEED_IMAGES_DIR` directory
2. The model uses spectrogram parameters with frequency range 0-10000 Hz
3. Audio is generated from the spectrogram image using Griffin-Lim algorithm
4. Audio is exported as MP3 and image as JPEG, both base64-encoded
5. EXIF metadata from the image is preserved in the output

Sources: [riffusion/server.py:116-183]()

## 7. Device and Performance Considerations

For optimal performance:

| Device | Option | Notes |
|--------|--------|-------|
| NVIDIA GPU | `--device cuda` | Recommended for real-time generation |
| CPU | `--device cpu` | Functional but significantly slower |
| Apple Silicon | `--device mps` | Some operations fall back to CPU |

For real-time audio generation (under 5 seconds), a powerful GPU like an NVIDIA 3090 or A10G is recommended.

Sources: [README.md:68-102](), [riffusion/server.py:43-44]()

## 8. Logging and Troubleshooting

The server logs at the INFO level to both stdout and a file called `server.log`. Every request and response is logged, along with timing information.

Common issues:
- **Invalid seed image**: Ensure the requested `seed_image_id` exists in the seed_images directory
- **Memory issues**: Reduce `num_inference_steps` or use a device with more memory
- **SSL errors**: Ensure both certificate and key files are provided if using SSL

Sources: [riffusion/server.py:28-30](), [riffusion/server.py:92-102](), [riffusion/server.py:130-142]()

## 9. Integration with Web App

The primary purpose of this server is to enable the Riffusion web app to run locally. When the server is running, the web app can connect to it to generate audio from text prompts.

Sources: [README.md:137-138]()

---

# Page: External Integrations

# External Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cog.yaml](cog.yaml)
- [integrations/README.md](integrations/README.md)
- [integrations/__init__.py](integrations/__init__.py)
- [integrations/cog_riffusion.py](integrations/cog_riffusion.py)

</details>



This page documents the external platform integrations available for Riffusion. These integrations make it possible to deploy and run Riffusion on cloud platforms, making it accessible without requiring local hardware resources. For information about running Riffusion on your own server, see [Running the Server](#4.1).

## Overview of Available Integrations

Riffusion currently supports integration with two external platforms:

1. **Baseten** - A platform for building and deploying machine learning models
2. **Replicate/Cog** - A platform for packaging and deploying machine learning models with versioning

These integrations allow users to access Riffusion's capabilities through cloud APIs without needing to set up the infrastructure locally.

```mermaid
graph TD
    subgraph "External Platforms"
        B["Baseten Platform"]
        R["Replicate Platform"]
    end
    
    subgraph "Riffusion Integrations"
        BI["Baseten Integration"]
        CI["Cog/Replicate Integration"]
    end
    
    subgraph "Core Riffusion Components"
        API["Flask API Server"]
        RP["RiffusionPipeline"]
        SC["SpectrogramConverter"]
    end
    
    B --- BI
    R --- CI
    
    BI --- API
    CI --- RP
    RP --- SC
```

Sources: [integrations/README.md:1-28]()

## Baseten Integration

Baseten is a platform specifically designed for building and deploying machine learning models. The Riffusion Baseten integration wraps the Flask API server, allowing users to deploy Riffusion as a scalable API endpoint.

While detailed implementation information is not available in the repository, the integration enables users to access Riffusion's capabilities through Baseten's infrastructure.

Sources: [integrations/README.md:5-7]()

## Replicate/Cog Integration

Replicate is a platform that allows easy versioning, sharing, and deployment of machine learning models. Cog is a tool developed by Replicate that helps package machine learning models as Docker containers.

### Architecture

The Riffusion Replicate integration is built using Cog and directly wraps the `RiffusionPipeline` component:

```mermaid
graph TD
    subgraph "Cog Architecture"
        CP["Cog Predictor Interface"]
        RP["RiffusionPredictor Class"]
        CY["cog.yaml Configuration"]
    end
    
    subgraph "Core Components Used"
        RFP["RiffusionPipeline"]
        SIC["SpectrogramImageConverter"]
        SPC["SpectrogramParams"]
    end
    
    subgraph "Data Flow"
        Input["User Input via Replicate API"]
        Output["Output (audio + spectrogram)"]
    end
    
    CP --- RP
    CY --- RP
    RP --- RFP
    RP --- SIC
    RP --- SPC
    Input --> RP
    RP --> Output
```

Sources: [integrations/cog_riffusion.py:12-133](), [cog.yaml:1-38]()

### Implementation Details

The Replicate integration is implemented through the `RiffusionPredictor` class that conforms to Cog's `BasePredictor` interface. It consists of:

1. **Setup method** - Loads the RiffusionPipeline model onto GPU
2. **Predict method** - Handles inference by processing user inputs and returning generated audio

The predictor takes the following inputs:

| Parameter | Description | Default |
|-----------|-------------|---------|
| prompt_a | Main prompt for audio generation | "funky synth solo" |
| denoising | How much to transform input spectrogram (0-1) | 0.75 |
| prompt_b | Second prompt for interpolation (optional) | None |
| alpha | Interpolation value between prompts (0-1) | 0.5 |
| num_inference_steps | Number of diffusion steps | 50 |
| seed_image_id | Seed spectrogram to use | "vibes" |

The predictor returns:
- The generated audio file
- The spectrogram image
- Optional error message

Sources: [integrations/cog_riffusion.py:40-132]()

### Deployment Configuration

The integration uses a `cog.yaml` file that specifies the environment requirements:

- GPU required
- Ubuntu packages: ffmpeg, libsndfile1
- Python 3.9
- Various Python packages including torch, diffusers, transformers
- Predictor path: `integrations/cog_riffusion.py:RiffusionPredictor`

Sources: [cog.yaml:1-38]()

### Using the Replicate Integration

To run Riffusion as a Cog model locally:

1. Install Cog following Replicate's documentation
2. Download the model weights:
```
cog run python -m integrations.cog_riffusion --download_weights
```
3. Run predictions:
```
cog predict -i prompt_a="funky synth solo"
```

For model owners, pushing an updated version to Replicate:
```
# Download weights locally if needed
cog run python -m integrations.cog_riffusion --download_weights

cog login
cog push r8.im/riffusion/riffusion
```

The model is publicly available on Replicate at: https://replicate.com/riffusion/riffusion

Sources: [integrations/README.md:9-27]()

## Integration Data Flow

The following diagram shows how data flows through the Riffusion external integrations:

```mermaid
graph LR
    subgraph "User Interactions"
        B_API["Baseten API Request"]
        R_API["Replicate API Request"]
    end
    
    subgraph "Integration Layer"
        BI["Baseten Integration"]
        RP["RiffusionPredictor"]
    end
    
    subgraph "Core Processing"
        Flask["Flask API Server"]
        Pipeline["RiffusionPipeline.riffuse()"]
        Converter["SpectrogramImageConverter"]
    end
    
    subgraph "Results"
        B_Out["Baseten API Response"]
        R_Out["Replicate Results:\n- audio\n- spectrogram"]
    end
    
    B_API --> BI
    BI --> Flask
    Flask --> BI
    BI --> B_Out
    
    R_API --> RP
    RP --> Pipeline
    Pipeline --> RP
    RP --> Converter
    Converter --> RP
    RP --> R_Out
```

Sources: [integrations/cog_riffusion.py:40-132](), [integrations/README.md:1-28]()

## Implementation Comparison

| Feature | Baseten Integration | Replicate/Cog Integration |
|---------|--------------------|--------------------|
| Interface | Wraps Flask API Server | Directly uses RiffusionPipeline |
| Deployment | Baseten platform | Replicate platform or local with Cog |
| Configuration | Limited info available | Defined in cog.yaml |
| Inputs | Same as Flask API | Custom inputs defined in RiffusionPredictor |
| Output format | JSON response | Audio file and spectrogram image |
| Local testing | Not documented | Supported via Cog CLI |

Sources: [integrations/README.md:1-28](), [integrations/cog_riffusion.py:1-159](), [cog.yaml:1-38]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [pyproject.toml](pyproject.toml)

</details>



This guide provides essential information for developers who want to contribute to or extend the Riffusion project. It outlines development setup, code quality tools, testing procedures, and best practices for contributing to the codebase. For specific instructions about development environment setup, see [Development Setup](#5.1). For detailed information about testing and continuous integration, see [Testing and CI](#5.2).

## Development Environment Overview

```mermaid
graph TD
    subgraph "Development Prerequisites"
        python["Python 3.9 or 3.10"]
        system["System Dependencies"]
        virtualenv["Virtual Environment"]
    end
    
    subgraph "Code Quality Tools"
        black["Black - Formatter"]
        ruff["Ruff - Linter"]
        mypy["mypy - Type Checker"]
    end
    
    subgraph "Testing Infrastructure"
        unittest["unittest Framework"]
        ciPipeline["GitHub Actions CI"]
    end
    
    python --> virtualenv
    system --> virtualenv
    virtualenv --> black
    virtualenv --> ruff
    virtualenv --> mypy
    virtualenv --> unittest
    unittest --> ciPipeline
```

This diagram illustrates the key components of the Riffusion development environment, including the required Python version, code quality tools, and testing infrastructure.

Sources: [.github/workflows/ci.yml:14-25](), [pyproject.toml:1-56]()

## Repository Structure

```mermaid
graph TD
    subgraph "Repository Root"
        core["riffusion/ - Core Library"]
        tests["test/ - Test Cases"]
        apps["Applications"]
        config["Configuration Files"]
        ci["CI Configuration"]
    end
    
    subgraph "Core Components"
        core --> pipeline["riffusion_pipeline.py"]
        core --> spectro["spectrogram.py"]
        core --> audio["audio.py"]
        core --> cli["cli.py"]
        core --> streamlit["streamlit/"]
    end
    
    subgraph "Applications"
        apps --> streamlitApp["streamlit_app.py"]
        apps --> server["server.py"]
    end
    
    subgraph "Configuration"
        config --> pyproject["pyproject.toml"]
        config --> requirements["requirements*.txt"]
    end
    
    ci --> githubActions[".github/workflows/"]
```

This diagram shows the organization of the Riffusion codebase, highlighting the core components, applications, and configuration files that developers need to be familiar with.

Sources: [pyproject.toml](), [.github/workflows/ci.yml]()

## Code Quality Tools

Riffusion uses several tools to maintain code quality and consistency. These are configured in `pyproject.toml`.

### Black

Black is used for automatic code formatting with a line length of 100 characters.

```bash
black .
```

### Ruff

Ruff is used for linting with these rule sets:
- Pyflakes (F)
- Pycodestyle (E, W)
- isort (I001)

```bash
ruff check .
```

### mypy

mypy provides static type checking with Python 3.10 as the target version:

```bash
mypy .
```

Sources: [pyproject.toml:1-56]()

## Development Workflow

```mermaid
graph TD
    fork["Fork Repository"] --> clone["Clone Repository"]
    clone --> branch["Create Feature Branch"]
    branch --> implement["Implement Changes"]
    implement --> style["Run Code Style Tools"]
    style --> test["Run Local Tests"]
    test -->|"Tests Pass"| commit["Commit Changes"]
    test -->|"Tests Fail"| implement
    commit --> push["Push to Fork"]
    push --> pr["Create Pull Request"]
    pr --> ci["CI Checks Run"]
    ci -->|"Checks Pass"| review["Code Review"]
    ci -->|"Checks Fail"| implement
    review -->|"Approved"| merge["Merge to Main"]
    review -->|"Changes Requested"| implement
```

This diagram outlines the recommended development workflow for contributing to Riffusion, showing the steps from forking the repository to having your changes merged.

Sources: [.github/workflows/ci.yml:3-9]()

## Testing Infrastructure

Riffusion uses Python's `unittest` framework for testing. The CI pipeline runs tests on Python 3.9 and 3.10.

### Running Tests Locally

To run tests locally:

```bash
RIFFUSION_TEST_DEVICE=cpu python -m unittest test/*_test.py
```

Set `RIFFUSION_TEST_DEVICE` to `cuda` if you want to run tests on GPU.

### Continuous Integration

The CI pipeline is configured in `.github/workflows/ci.yml` and automatically runs on:
- Pushes to the main branch
- Pull requests (opened, synchronized, reopened, or ready for review)

```mermaid
graph TD
    subgraph "CI Pipeline"
        trigger["Push or PR Trigger"]
        matrixSetup["Matrix Setup"]
        checkout["Repository Checkout"]
        pythonSetup["Python Setup"]
        sysPackages["Install System Packages"]
        pipPackages["Install pip Packages"]
        runTests["Run Tests"]
    end
    
    trigger --> matrixSetup
    matrixSetup --> checkout
    checkout --> pythonSetup
    pythonSetup --> sysPackages
    sysPackages --> pipPackages
    pipPackages --> runTests
    
    subgraph "Matrix Configuration"
        matrixSetup --> py39["Python 3.9"]
        matrixSetup --> py310["Python 3.10"]
    end
    
    subgraph "System Dependencies"
        sysPackages --> ffmpeg["ffmpeg"]
        sysPackages --> libsndfile["libsndfile1"]
    end
```

The CI pipeline:
1. Runs on Ubuntu with Python 3.9 and 3.10
2. Installs system dependencies (ffmpeg, libsndfile1)
3. Installs Python dependencies from requirements_all.txt
4. Runs all tests with unittest on CPU

Sources: [.github/workflows/ci.yml:10-42]()

## Contributing Guidelines

When contributing to Riffusion:

1. **Code Style**: Ensure your code follows the established code style (Black, Ruff, mypy)
2. **Testing**: Write tests for new functionality
3. **Documentation**: Document your code and update relevant wiki pages
4. **Pull Requests**: Keep PRs focused on a single task or feature
5. **CI Compliance**: Ensure all CI checks pass before requesting review

### Common Development Tasks

| Task | Files to Modify | Testing Approach |
|------|----------------|------------------|
| Add new audio filter | `riffusion/audio.py` | Add unit tests in `test/audio_test.py` |
| Modify diffusion pipeline | `riffusion/riffusion_pipeline.py` | Test with various prompt combinations |
| Add Streamlit feature | Files in `riffusion/streamlit/` | Test UI with different inputs |
| Fix bugs | Depends on the bug | Add regression test |

## Development Environment Setup

### Required Dependencies

- Python 3.9 or 3.10
- System packages: ffmpeg, libsndfile1
- Python packages defined in requirements_all.txt

```bash
# Install system dependencies (Ubuntu example)
sudo apt-get update
sudo apt-get install -y ffmpeg libsndfile1

# Set up Python environment
python -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements_all.txt

# Install development tools
pip install black ruff mypy
```

Sources: [.github/workflows/ci.yml:27-38]()

## Debugging Tips

When developing for Riffusion:

1. **Audio Processing Issues**: Check spectrogram parameters and audio format compatibility
2. **Model Loading Errors**: Verify CUDA availability and memory requirements
3. **Streamlit UI Issues**: Run with `--logger.level=debug` for detailed logs
4. **Test Failures**: Run individual test files for more focused debugging

## Optimization Considerations

- Use half-precision (fp16) for GPU inference where appropriate
- Consider caching for expensive operations, especially in the Streamlit app
- Profile performance bottlenecks in audio processing or spectrogram conversion

By following these guidelines, you'll be able to contribute effectively to the Riffusion project while maintaining its code quality and performance standards.

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



This document provides comprehensive instructions for setting up a development environment for contributing to or extending the Riffusion project. It covers environment setup, dependency installation, and development tools configuration required for effective local development.

For information about running tests and continuous integration, see [Testing and CI](#5.2).

## Prerequisites

Before setting up the development environment, ensure you have the following prerequisites installed:

- Python 3.10 (as specified in the project configuration)
- Git (for cloning the repository)
- SoX (for audio processing, listed in requirements.txt)
- CUDA-compatible GPU (recommended for model inference)

```mermaid
graph TD
    A["Prerequisites"] --> B["Python 3.10"]
    A --> C["Git"]
    A --> D["SoX audio tool"]
    A --> E["CUDA-compatible GPU (recommended)"]
```

Sources: [pyproject.toml:47-48](), [requirements.txt:15]()

## Development Environment Setup

Follow these steps to set up your development environment:

### 1. Clone the Repository

```bash
git clone https://github.com/riffusion/riffusion-hobby.git
cd riffusion-hobby
```

### 2. Create and Activate a Virtual Environment

```bash
# Create a virtual environment
python -m venv venv

# Activate the virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

### 3. Install Dependencies

Install all required dependencies specified in the requirements.txt file:

```bash
pip install -r requirements.txt
```

This will install the following key dependencies:

| Category | Packages |
|----------|----------|
| ML Framework | torch, torchvision, torchaudio |
| Diffusion Models | diffusers (v0.9.0), transformers |
| Audio Processing | demucs, pydub, pysoundfile, soundfile, sox |
| Web UI | streamlit, flask, flask_cors |
| Utilities | accelerate, argh, dacite, numpy, pillow, plotly, scipy |

Sources: [requirements.txt:1-21]()

## Development Tooling

The Riffusion project uses several development tools for code quality, all configured in `pyproject.toml`:

```mermaid
graph LR
    A["Development Tools"] --> B["Black<br>Code Formatter"]
    A --> C["Ruff<br>Linter"]
    A --> D["MyPy<br>Type Checker"]
    
    B --> B1["line-length=100"]
    C --> C1["Runs Pyflakes, Pycodestyle<br>and isort checks"]
    C --> C2["Targets Python 3.10"]
    D --> D1["Python 3.10 typing"]
    D --> D2["Configured ignores for<br>external dependencies"]
```

Sources: [pyproject.toml:1-100]()

### Code Formatting with Black

The project uses Black for code formatting with a line length of 100 characters.

```bash
# Format all Python files
black .

# Check formatting without making changes
black --check .
```

Sources: [pyproject.toml:1-2]()

### Linting with Ruff

Ruff is configured to run several lint checks including Pyflakes (F), Pycodestyle (E, W), and isort (I001).

```bash
# Run the linter
ruff check .

# Automatically fix issues where possible
ruff check --fix .
```

Ruff configuration specifics:
- Line length: 100 characters
- Target Python version: 3.10
- Maximum complexity: 10

Sources: [pyproject.toml:4-52]()

### Type Checking with MyPy

MyPy is configured for type checking with Python 3.10 typing rules.

```bash
# Run type checking
mypy .
```

The configuration includes ignore settings for external dependencies that don't have type annotations:
- argh
- cog
- diffusers
- huggingface_hub
- numpy
- plotly
- pydub
- scipy
- torchaudio
- transformers

Sources: [pyproject.toml:54-99]()

## Development Workflow Architecture

This diagram illustrates the typical development workflow for the Riffusion project:

```mermaid
flowchart TD
    subgraph "Setup Phase"
        Clone["Clone Repository"] --> CreateEnv["Create Virtual Environment"]
        CreateEnv --> InstallDeps["Install Dependencies from requirements.txt"]
    end
    
    subgraph "Development Phase"
        Develop["Make Code Changes"] --> Format["Format with Black"]
        Format --> Lint["Lint with Ruff"]
        Lint --> TypeCheck["Type Check with MyPy"]
        TypeCheck --> Test["Run Tests"]
        Test --> |Issues Found| Develop
    end
    
    subgraph "Contribution Phase"
        Test --> |Tests Pass| Commit["Commit Changes"]
        Commit --> Push["Push to GitHub"]
        Push --> PR["Create Pull Request"]
    end
    
    Setup["Setup Phase"] --> Development["Development Phase"]
    Development --> Contribution["Contribution Phase"]
```

## Repository Structure

The Riffusion repository has the following key development components:

```mermaid
graph TD
    subgraph "Repository Structure"
        Root["riffusion-hobby/"] --> Requirements["requirements.txt<br>Python dependencies"]
        Root --> PyProject["pyproject.toml<br>Dev tool configuration"]
        Root --> RiffusionPkg["riffusion/<br>Core package"]
        Root --> UI["app<br>Streamlit UI"]
        Root --> Server["server<br>Flask API server"]
        Root --> Scripts["scripts/<br>Utility scripts"]
    end
    
    subgraph "Development Environment"
        VEnv["Virtual Environment"] --> DevTools["Development Tools"]
        DevTools --> Black["Black<br>Code formatter"]
        DevTools --> Ruff["Ruff<br>Linter"]
        DevTools --> MyPy["MyPy<br>Type checker"]
    end
    
    Requirements --> VEnv
```

Sources: [requirements.txt:1-21](), [pyproject.toml:1-100]()

## Dependency Management

The project's dependencies are managed through `requirements.txt`. Here's a categorized breakdown of the main dependencies:

```mermaid
graph TD
    subgraph "Dependencies"
        ML["Machine Learning"] --> Torch["torch<br>torchvision<br>torchaudio"]
        ML --> Diffusion["diffusers v0.9.0<br>transformers<br>accelerate"]
        
        Audio["Audio Processing"] --> AudioTools["pydub<br>soundfile<br>scipy<br>sox<br>demucs"]
        
        Web["Web Interfaces"] --> WebTools["flask<br>flask_cors<br>streamlit"]
        
        Utils["Utilities"] --> UtilsTools["numpy<br>pillow<br>plotly<br>dacite<br>argh"]
    end
```

Sources: [requirements.txt:1-21]()

## Local Development Verification

After setting up your development environment, you can verify that everything is working correctly by running the Streamlit application:

```bash
# Navigate to the app directory
cd app

# Run the Streamlit app
streamlit run streamlit_app.py
```

Or by running the Flask server:

```bash
# Navigate to the server directory
cd server

# Run the Flask server
python server.py
```

## Troubleshooting Common Issues

### GPU-related Issues

If you encounter GPU-related errors, ensure that:
1. You have a CUDA-compatible GPU
2. Your CUDA drivers are properly installed
3. PyTorch is installed with CUDA support

You can check your PyTorch CUDA support with:

```python
import torch
print(f"CUDA available: {torch.cuda.is_available()}")
print(f"CUDA version: {torch.version.cuda if torch.cuda.is_available() else 'N/A'}")
```

### Dependency Conflicts

If you encounter dependency conflicts, consider:
1. Creating a fresh virtual environment
2. Installing dependencies in the exact order specified
3. Ensuring you're using Python 3.10 as specified in the configuration

### SoX Installation Issues

SoX is required for audio processing but may require separate installation:

- **Windows**: Download from the [SoX website](https://sourceforge.net/projects/sox/)
- **macOS**: `brew install sox`
- **Linux**: `sudo apt-get install sox` or equivalent

## Conclusion

Following this setup guide will provide you with a properly configured development environment for contributing to the Riffusion project. Remember to run code quality tools (Black, Ruff, and MyPy) before submitting changes to ensure your contributions meet the project's standards.

Sources: [requirements.txt:1-21](), [pyproject.toml:1-100]()

---

# Page: Testing and CI

# Testing and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/black.yml](.github/workflows/black.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/mypy.yml](.github/workflows/mypy.yml)
- [.github/workflows/ruff.yml](.github/workflows/ruff.yml)

</details>



This document explains the testing framework and continuous integration (CI) setup for the Riffusion project. It covers how tests are organized, how to run tests locally, and how the CI system automatically ensures code quality and correctness with each code change.

For information about setting up a development environment, see [Development Setup](#5.1).

## Testing Framework

Riffusion uses Python's built-in unittest framework for testing. Tests are located in the `test/` directory and follow the naming pattern `*_test.py`.

### Test Structure

Diagram: Riffusion Test Structure

```mermaid
graph TD
    subgraph "test_directory"
        unittest_tests["Unit Tests (*_test.py)"]
    end
    
    subgraph "core_components"
        riffusion_pipeline["RiffusionPipeline"]
        spectrogram_converter["SpectrogramConverter"] 
        spectrogram_image_converter["SpectrogramImageConverter"]
        audio_processor["Audio Processing Utilities"]
    end
    
    unittest_tests -->|"Tests"| riffusion_pipeline
    unittest_tests -->|"Tests"| spectrogram_converter
    unittest_tests -->|"Tests"| spectrogram_image_converter
    unittest_tests -->|"Tests"| audio_processor
```

Sources: [.github/workflows/ci.yml:40-42]()

## Continuous Integration Setup

Riffusion uses GitHub Actions for continuous integration. The CI system runs automatically on:
- Push to the `main` branch
- Pull request events (opened, synchronized, reopened, or marked ready for review)

### CI Workflow Overview

Diagram: Riffusion CI Pipeline

```mermaid
graph TD
    pull_request["Pull Request / Push"] --> ci_workflows
    
    subgraph "ci_workflows"
        python_test["python_test workflow"]
        black_format["black_format workflow"]
        mypy_check["mypy_type_check workflow"]
        ruff_lint["ruff_lint workflow"]
    end
    
    python_test --> test_results["Test Results"]
    black_format --> code_quality_results["Code Quality Results"]
    mypy_check --> code_quality_results
    ruff_lint --> code_quality_results
    
    test_results --> merge_decision["Merge Decision"]
    code_quality_results --> merge_decision
```

Sources: 
- [.github/workflows/ci.yml:3-9]()
- [.github/workflows/black.yml:3-9]()
- [.github/workflows/mypy.yml:3-9]()
- [.github/workflows/ruff.yml:3-9]()

### Python Tests Workflow

The `python_test` workflow runs the project's test suite across multiple Python versions:

| Step | Action |
|------|--------|
| 1 | Checkout code (actions/checkout@v3) |
| 2 | Set up Python (3.9 and 3.10 via matrix strategy) |
| 3 | Install system packages (ffmpeg, libsndfile1) |
| 4 | Upgrade pip |
| 5 | Install Python dependencies from requirements_all.txt |
| 6 | Run tests with unittest on CPU |

The workflow uses the environment variable `RIFFUSION_TEST_DEVICE=cpu` to ensure tests run on CPU rather than GPU, making them consistent in the CI environment.

Sources: [.github/workflows/ci.yml:10-42]()

### Code Quality Workflows

#### Black Formatting

The `black_format` workflow ensures consistent code style:

- Uses the `psf/black@stable` GitHub Action
- Checks all Python files against Black's formatting rules
- Fails if any file does not meet the standard

Sources: [.github/workflows/black.yml:10-15]()

#### MyPy Type Checking

The `mypy_type_check` workflow enforces static type checking:

- Uses the `jpetrucciani/mypy-check@master` GitHub Action
- Applies configuration from pyproject.toml
- Installs dependencies from requirements_all.txt
- Checks for type errors throughout the codebase

Sources: [.github/workflows/mypy.yml:10-21]()

#### Ruff Linting

The `ruff_lint` workflow provides additional code quality checks:

- Uses the `jpetrucciani/ruff-check@main` GitHub Action
- Analyzes code for potential bugs, style issues, and anti-patterns
- Fails if any linting issues are found

Sources: [.github/workflows/ruff.yml:10-15]()

## Running Tests and Checks Locally

Developers should run the same tests and code quality checks locally before pushing code to ensure the CI pipeline will pass.

### Running Unit Tests

To run all unit tests:

```bash
python -m unittest test/*_test.py
```

To run tests on CPU (matching CI configuration):

```bash
RIFFUSION_TEST_DEVICE=cpu python -m unittest test/*_test.py
```

To run a specific test file:

```bash
python -m unittest test/specific_test.py
```

Sources: [.github/workflows/ci.yml:40-42]()

### Running Code Quality Checks

#### Black Formatting

```bash
# Check formatting without changing files
black --check .

# Apply formatting
black .
```

#### MyPy Type Checking

```bash
mypy --config-file pyproject.toml .
```

#### Ruff Linting

```bash
# Check for issues
ruff check .

# Fix issues automatically where possible
ruff check --fix .
```

Sources:
- [.github/workflows/black.yml:14-15]()
- [.github/workflows/mypy.yml:18-21]()
- [.github/workflows/ruff.yml:14-15]()

## CI Configuration Structure

Diagram: Riffusion CI Configuration Files

```mermaid
graph TD
    github_directory[".github directory"] --> workflows_directory["workflows directory"]
    
    workflows_directory --> ci_yml["ci.yml: Python test workflow"]
    workflows_directory --> black_yml["black.yml: Code formatting"]
    workflows_directory --> mypy_yml["mypy.yml: Type checking"]
    workflows_directory --> ruff_yml["ruff.yml: Linting"]
    
    ci_yml --> test_details["- Python 3.9, 3.10 matrix\n- System deps: ffmpeg, libsndfile1\n- RIFFUSION_TEST_DEVICE=cpu\n- unittest command"]
    
    black_yml --> black_details["- psf/black@stable\n- Check formatting"]
    mypy_yml --> mypy_details["- jpetrucciani/mypy-check@master\n- pyproject.toml config\n- requirements_all.txt"]
    ruff_yml --> ruff_details["- jpetrucciani/ruff-check@main\n- Check code quality"]
```

Sources:
- [.github/workflows/ci.yml:1-42]()
- [.github/workflows/black.yml:1-15]()
- [.github/workflows/mypy.yml:1-21]()
- [.github/workflows/ruff.yml:1-15]()

## Benefits of the CI Setup

The Riffusion CI setup provides several advantages:

1. **Consistency**: Ensures code is formatted consistently and follows type guidelines
2. **Early Detection**: Catches bugs and issues before they reach the main branch
3. **Multi-Version Testing**: Verifies compatibility with Python 3.9 and 3.10
4. **Automated Validation**: No manual steps required to verify basic code quality
5. **Environment Parity**: Tests run in clean environments, reducing "works on my machine" issues

The combination of unit tests and code quality checks helps maintain a high standard of code quality throughout the Riffusion codebase.

Sources:
- [.github/workflows/ci.yml:1-42]()
- [.github/workflows/black.yml:1-15]()
- [.github/workflows/mypy.yml:1-21]()
- [.github/workflows/ruff.yml:1-15]()