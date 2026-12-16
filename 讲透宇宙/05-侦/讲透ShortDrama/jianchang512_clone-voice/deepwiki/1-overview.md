<!-- source: DeepWiki mcp.deepwiki.com · repo jianchang512/clone-voice · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE
- README.md
- README_EN.md
- version.json

</details>



This document provides an introduction to the Clone Voice repository, a voice cloning tool based on the xtts_v2 model from Coqui.ai. It enables users to synthesize text into speech using a specific voice (Text-to-Speech) or convert one voice into another (Speech-to-Speech). For detailed installation instructions, refer to [Installation & Setup](#1.1).

## Purpose and Core Functionality

Clone Voice provides a user-friendly approach to voice synthesis and cloning with the following capabilities:

- Convert text to speech using any human voice sample
- Transform one voice into another using voice cloning technology
- Support for 16 languages including Chinese, English, Japanese, Korean, French, German, and Italian
- Web-based interface for simple operation regardless of technical expertise
- Optional GPU acceleration via CUDA for faster processing
- Support for online voice recording through microphone

Sources: README.md:1-16, README_EN.md:1-16

## System Architecture

The following diagram illustrates the high-level architecture of Clone Voice:

```mermaid
graph TD
    User["User"] -->|"Interacts with"| WebUI["Web Interface (Flask-based)"]
    WebUI -->|"Sends requests to"| Flask["Flask Application (app.py)"]
    Flask -->|"Processes TTS requests"| TTS_Logic["TTS Logic (clone/logic.py)"]
    Flask -->|"Processes STS requests"| STS_Logic["STS Logic (clone/logic.py)"]
    
    subgraph "Core Components"
        TTS_Logic --> XTTS["XTTS v2 Model"]
        STS_Logic --> XTTS
        XTTS -->|"Uses when available"| GPU["CUDA Acceleration"]
        XTTS -->|"Falls back to"| CPU["CPU Processing"]
    end
    
    subgraph "Configuration"
        ENV[".env File"] --> Flask
        CFG["clone/cfg.py"] --> Flask
        VersionJSON["version.json"] --> WebUI
    end
    
    subgraph "File Management"
        VoiceDir["Voice Samples Directory"] --> TTS_Logic
        VoiceDir --> STS_Logic
        TTS_Logic -->|"Outputs to"| OutputDir["Output Audio Files"]
        STS_Logic -->|"Outputs to"| OutputDir
        XTTS -->|"Caches in"| TTS_Cache["tts_cache/ Directory"]
    end
```

The Clone Voice system follows a client-server architecture where a Flask web application serves as the interface between users and the XTTS v2 model. Configuration is managed through environment variables and Python modules, while file management handles voice samples and generated outputs.

Sources: README.md:8-16, README_EN.md:8-16, version.json

## Deployment Options

The system can be deployed in multiple ways to accommodate different user needs:

```mermaid
flowchart TD
    Start["Deployment Options"] --> PreCompiled["Precompiled Version (Windows)"]
    Start --> SourceCode["Source Code Deployment"]
    
    PreCompiled --> DownloadAppExe["Download app.exe"]
    DownloadAppExe --> DownloadModel["Download model files"]
    DownloadModel --> ExtractModel["Extract models to tts/ folder"]
    ExtractModel --> RunExecutable["Run app.exe"]
    
    SourceCode --> RepoClone["Clone GitHub Repository"]
    RepoClone --> CreateVenv["Create Python Virtual Environment (venv)"]
    CreateVenv --> InstallDeps["Install Dependencies (requirements.txt)"]
    InstallDeps --> RunCodeDev["Run code_dev.py"]
    RunCodeDev -->|"Downloads models"| ModelsDownloaded["Models Downloaded"]
    ModelsDownloaded --> RunAppPy["Run app.py"]
    
    InstallDeps -->|"Optional for GPU"| CUDASetup["Setup CUDA Environment"]
    CUDASetup --> PyTorchCUDA["Install CUDA PyTorch"]
    PyTorchCUDA --> RunCodeDev
```

The precompiled version (app.exe) provides a simpler setup for Windows users, while the source code deployment offers more flexibility and supports all platforms. GPU acceleration is optional but recommended for faster processing.

Sources: README.md:39-86, README_EN.md:35-97

## Voice Processing Workflow

The system handles two main voice processing workflows:

```mermaid
graph LR
    subgraph "Text-to-Speech Pipeline"
        TextInput["Text Input"] --> TextPreprocessing["Text Preprocessing"]
        TextPreprocessing -->|"Process via clone/logic.py"| TTSEngine["TTS Engine"]
        VoiceSample["Voice Sample (wav/mp3/flac)"] --> TTSEngine
        TTSEngine -->|"Uses"| XTTS_Model["XTTS v2 Model"]
        XTTS_Model --> TTSOutput["Generated Audio File"]
    end
    
    subgraph "Speech-to-Speech Pipeline"
        AudioInput["Source Audio (mp3/wav/flac)"] --> AudioPreprocessing["Audio Preprocessing"]
        AudioPreprocessing -->|"Process via clone/logic.py"| STSEngine["STS Engine"]
        TargetVoice["Target Voice Sample"] --> STSEngine
        STSEngine -->|"Uses"| XTTS_Model
        XTTS_Model --> STSOutput["Converted Audio File"]
    end
    
    subgraph "Hardware Acceleration"
        XTTS_Model -->|"Checks"| HardwareDetection["Hardware Detection Logic"]
        HardwareDetection -->|"If available"| GPUProcessing["CUDA GPU Processing"]
        HardwareDetection -->|"Otherwise"| CPUProcessing["CPU Processing"]
    end
```

Both workflows leverage the XTTS v2 model for voice synthesis or conversion. The system automatically detects and utilizes CUDA GPU acceleration when available, falling back to CPU processing otherwise.

Sources: README.md:52-57, README_EN.md:48-56, README.md:150-164

## Request Processing Flow

The following sequence diagram shows how user requests flow through the system:

```mermaid
sequenceDiagram
    actor User
    participant WebUI as "Web Interface (index.html)"
    participant Flask as "Flask Server (app.py)"
    participant Logic as "Processing Logic (clone/logic.py)"
    participant XTTS as "XTTS v2 Model"
    participant FileSystem as "File System"
    
    User->>WebUI: Select mode (TTS/STS)
    User->>WebUI: Input text or upload audio
    User->>WebUI: Select voice sample
    User->>WebUI: Click "Start generating"
    
    alt Text-to-Speech
        WebUI->>Flask: POST /tts
        Flask->>Logic: Process text with voice
        Logic->>XTTS: Generate speech
        XTTS->>FileSystem: Save output audio
        FileSystem-->>Logic: Return file path
        Logic-->>Flask: Return output info
    else Speech-to-Speech
        WebUI->>Flask: POST /sts
        Flask->>Logic: Process audio with voice
        Logic->>XTTS: Convert voice
        XTTS->>FileSystem: Save converted audio
        FileSystem-->>Logic: Return file path
        Logic-->>Flask: Return output info
    end
    
    Flask-->>WebUI: Return JSON response
    WebUI->>User: Display/play output audio
```

User interaction begins with the web interface, which sends requests to the Flask server. The processing logic then uses the XTTS model to generate or convert audio, which is saved to the file system and returned to the user.

Sources: README.md:51-56, README_EN.md:48-54

## Core Components and Files

The system consists of several key components and files:

| Component | Description | File Path |
|-----------|-------------|-----------|
| Web Server | Flask-based server handling HTTP requests | `app.py` |
| Web Interface | HTML/JS interface for user interaction | `templates/index.html` |
| Voice Processing Logic | Core processing for TTS and STS | `clone/logic.py` |
| Configuration | System configuration settings | `clone/cfg.py` |
| Environment Settings | External configuration variables | `.env` |
| Version Information | System version details | `version.json` |
| Model Downloader | Script to download XTTS models | `code_dev.py` |
| Custom Model Trainer | Optional training for custom models | `train.py` |
| Media Processing | FFmpeg binary for audio processing | `ffmpeg.exe` (Windows) or `ffmpeg` (Linux/Mac) |

Sources: README.md:37-86, README_EN.md:35-79, version.json

## CUDA Acceleration

The system can leverage NVIDIA GPU acceleration via CUDA to significantly improve processing speed:

```mermaid
graph TD
    Start["CUDA Acceleration"] --> GPUCheck["Check for NVIDIA GPU"]
    GPUCheck -->|"GPU Available"| DriverCheck["Check Graphics Driver"]
    GPUCheck -->|"No GPU"| CPUOnly["Use CPU Processing Only"]
    
    DriverCheck -->|"Updated Driver"| CUDAInstall["Install CUDA Toolkit 11.8"]
    DriverCheck -->|"Outdated Driver"| UpdateDriver["Update Graphics Driver"]
    UpdateDriver --> CUDAInstall
    
    CUDAInstall --> CUDNNInstall["Install cuDNN for CUDA 11.x"]
    CUDNNInstall --> PyTorchCUDA["Install CUDA-enabled PyTorch"]
    PyTorchCUDA --> Verification["Verify with nvcc --version and nvidia-smi"]
    Verification -->|"Success"| AcceleratedProcessing["CUDA-accelerated Processing"]
    Verification -->|"Failure"| Troubleshoot["Troubleshoot Installation"]
```

The system automatically detects and uses CUDA acceleration when available, providing much faster processing for both TTS and STS operations.

Sources: README.md:150-164, README_EN.md:100-112

## Licensing and Limitations

Clone Voice uses the xtts_v2 model from Coqui.ai, which is licensed under the [Coqui Public Model License 1.0.0](https://coqui.ai/cpml.txt). Key limitations include:

- Only non-commercial use is permitted
- Personal use for research, testing, and private entertainment is allowed
- Commercial entities may use it for testing and non-commercial research
- The model cannot be used for revenue-generating activities

Users should review the full license terms before using the system.

Sources: README.md:3-5, README_EN.md:3-5, LICENSE:1-54, README.md:112

## Related Projects

The repository author has developed several complementary audio and video processing tools:

1. **Video Translation and Dubbing Tool**: Translates subtitles and adds voiceovers  
   [pyvideotrans](https://github.com/jianchang512/pyvideotrans)

2. **Speech Recognition Tool**: Offline speech-to-text conversion  
   [stt](https://github.com/jianchang512/stt)

3. **Voice Separation Tool**: Separates vocals from background music  
   [vocal-separate](https://github.com/jianchang512/vocal-separate)

Sources: README.md:167-174

---

