# Page: Overview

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

# Page: Installation & Setup

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE
- README.md
- README_EN.md
- params.json
- requirements.txt
- train.py

</details>



This page provides detailed instructions for installing and setting up the Clone Voice system. You will learn how to install the application using three different methods (pre-compiled executable, source code, or Docker), configure required components, and prepare the system for use.

For usage instructions after installation, see [Usage Guide](#3). For development-specific setup, see [Building from Source](#5.1).

## System Requirements

Before installation, ensure your system meets the following requirements:

### Hardware Requirements

- **CPU**: Any modern multi-core processor
- **RAM**: Minimum 8GB, 16GB+ recommended
- **Storage**: Approximately 5GB for application and models
- **GPU**: Optional - NVIDIA GPU with CUDA support for acceleration

### Software Prerequisites

- **For Pre-compiled Version**: Windows operating system
- **For Source Code**: Python 3.9 - 3.11
- **Network**: Internet connection for initial model download
- **Proxy**: Required for source code installation if you cannot directly access huggingface.co or github.com

Sources: [README.md:39-109](), [README_EN.md:35-105]()

## Installation Methods Overview

Clone Voice offers three installation methods to accommodate different user needs:

```mermaid
flowchart TD
    User["User"]
    
    subgraph "Installation Methods"
        PreCompiled["Pre-compiled Installation
        (Windows only)"]
        SourceCode["Source Code Installation
        (Windows/Linux/Mac)"]
        Docker["Docker Installation
        (Cross-platform)"]
    end
    
    User --> |"Windows user,
    wants simplicity"| PreCompiled
    User --> |"Advanced user,
    needs customization"| SourceCode
    User --> |"Container environment"| Docker
    
    PreCompiled --> |"Download from
    Releases page"| AppExe["app.exe"]
    SourceCode --> |"Clone repository,
    Set up environment"| AppPy["app.py"]
    Docker --> |"Pull and run
    container"| DockerContainer["Docker Container"]
    
    AppExe --> WebInterface["Web Interface
    (127.0.0.1:9988)"]
    AppPy --> WebInterface
    DockerContainer --> WebInterface
```

**Method Comparison:**

| Method | Platforms | Pros | Cons | Recommended For |
|--------|-----------|------|------|-----------------|
| Pre-compiled | Windows only | Simple setup, no Python knowledge required | Limited customization | Beginners, quick testing |
| Source Code | Windows, Linux, Mac | Full customization, latest features | More complex setup, requires Python | Developers, advanced users |
| Docker | Any platform with Docker | Isolated environment, consistent setup | Requires Docker knowledge | Server deployments, shared environments |

Sources: [README.md:39-47](), [README_EN.md:35-56]()

## Pre-compiled Installation (Windows)

The pre-compiled version is the simplest installation method for Windows users.

### Download and Setup Process

1. Download the precompiled main file (approximately 1.7GB) and models (approximately 3GB) from the [Releases page](https://github.com/jianchang512/clone-voice/releases)
2. Extract the downloaded files to a location of your choice (e.g., `E:/clone-voice`)
3. Extract the model files to the `tts` folder within the application directory
4. Double-click `app.exe` to start the application

### Expected Directory Structure

```mermaid
graph TD
    Root["Application Root Directory"] --> AppExe["app.exe"]
    Root --> TTS["tts/ directory"]
    Root --> FFmpeg["ffmpeg.exe"]
    Root --> Other["Other application files"]
    
    TTS --> XTTS["xtts_v2/"]
    TTS --> WavLM["wavlm/"]
    TTS --> Encoder["encoder/"]
    
    XTTS --> Config["config.json"]
    XTTS --> Model["model.pth"]
    XTTS --> Other2["Other model files"]
```

### Verifying Installation

After launching `app.exe`, the application will automatically open a web browser to `http://127.0.0.1:9988`. If this doesn't happen automatically, open your browser and navigate to this address.

Sources: [README.md:39-47](), [README_EN.md:35-56]()

## Source Code Installation

Source code installation provides more flexibility and is available for Windows, Linux, and macOS.

### Prerequisites

- Python 3.9 - 3.11
- Git for cloning the repository
- Proxy configuration if you cannot directly access huggingface.co or github.com

### Step-by-Step Installation

1. **Create and prepare a directory**:
   ```bash
   mkdir clone-voice
   cd clone-voice
   ```

2. **Clone the repository**:
   ```bash
   git clone git@github.com:jianchang512/clone-voice.git .
   ```

3. **Create and activate a virtual environment**:
   
   For Windows:
   ```bash
   python -m venv venv
   venv\scripts\activate
   ```
   
   For Linux/Mac:
   ```bash
   python -m venv venv
   source venv/bin/activate
   ```

4. **Install dependencies**:
   ```bash
   pip install -r requirements.txt --no-deps
   ```

5. **Setup FFmpeg**:
   - For Windows: Extract `ffmpeg.7z` and place `ffmpeg.exe` in the project root directory
   - For Linux/Mac: Download FFmpeg from [ffmpeg.org](https://ffmpeg.org/download.html) and place the executable in the project root

6. **Set up proxy** (if needed): 
   Create or edit `.env` file in the root directory and add your proxy:
   ```
   HTTP_PROXY=http://your-proxy-address:port
   ```

7. **Download models**:
   ```bash
   python code_dev.py
   ```
   Accept the license agreement by typing `y` when prompted.

8. **Start the application**:
   ```bash
   python app.py
   ```

### Installation Process Diagram

```mermaid
sequenceDiagram
    participant User
    participant System
    participant Repository as "GitHub Repository"
    participant Models as "Model Files (huggingface.co)"
    
    User->>System: Clone repository
    User->>System: Create virtual environment
    User->>System: Activate virtual environment
    User->>System: Install dependencies
    User->>System: Extract/install FFmpeg
    User->>System: Configure proxy (if needed)
    User->>System: Run code_dev.py
    System->>Models: Download model files
    Models-->>System: Transfer model files
    User->>System: Run app.py
    System->>User: Open web interface
```

Sources: [README.md:61-106](), [README_EN.md:59-97](), [requirements.txt:1-193]()

## CUDA Acceleration Setup

CUDA acceleration significantly improves performance when using an NVIDIA GPU.

### Prerequisites

- NVIDIA GPU
- Updated NVIDIA drivers
- CUDA Toolkit 11.8
- cuDNN for CUDA 11.x

### Installation Steps

1. **Install NVIDIA drivers**: Download and install the latest drivers for your GPU from the NVIDIA website

2. **Install CUDA Toolkit**:
   - Download CUDA Toolkit 11.8 from [NVIDIA's website](https://developer.nvidia.com/cuda-downloads)
   - Follow the installation instructions for your operating system

3. **Install cuDNN**:
   - Download cuDNN for CUDA 11.x from [NVIDIA's website](https://developer.nvidia.com/rdp/cudnn-archive)
   - Follow the installation instructions for your operating system

4. **Verify installation**:
   Run the following commands in a terminal or command prompt:
   ```bash
   nvcc --version
   nvidia-smi
   ```
   Both should display version information confirming successful installation.

5. **Install PyTorch with CUDA support** (for source code installation):
   ```bash
   pip uninstall -y torch
   pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu121
   ```

### CUDA Integration with Clone Voice

When properly configured, Clone Voice will automatically detect and use CUDA acceleration for both text-to-speech and voice conversion operations.

```mermaid
graph TD
    Input["Input (Text or Audio)"] --> System["Clone Voice System"]
    System --> Detection["CUDA Detection Logic"]
    Detection -->|"CUDA Available"| GPU["GPU Processing
    (Accelerated)"]
    Detection -->|"CUDA Not Available"| CPU["CPU Processing
    (Standard)"]
    GPU --> Output["Generated Audio"]
    CPU --> Output
```

Sources: [README.md:150-163](), [README_EN.md:100-112]()

## Troubleshooting Common Setup Issues

### Model Download Issues

- **Problem**: Source code installation fails to download models
- **Solution**: Ensure your proxy configuration is correct in the `.env` file and that you have a stable connection
- **Alternative**: Use the pre-compiled version which includes models

### Pre-compiled "Voice-to-Voice" Function Fails

1. Verify the models are correctly placed in the `tts` folder with the following structure:
   - `tts/xtts_v2/`
   - `tts/wavlm/`
   - `tts/encoder/`

2. If the issue persists, download additional files for the `tts_cache` folder as mentioned in the README

### Text Length Limitations

- **Problem**: Error: "The text length exceeds the character limit of 182/82 for language"
- **Solution**: Break longer sentences with periods instead of commas, or modify limits in `clone/character.json`

### "Symbol not found __svml_cosf8_ha" Error

- **Solution**: Download `svml_dispmd.dll` from dll-files.com and place it in `C:\Windows\System32`

Sources: [README.md:110-146](), [README_EN.md:116-139]()

## Post-Installation Verification

After installation, verify that the system is working correctly:

1. Access the web interface at `http://127.0.0.1:9988`
2. Wait for the model to load (this may take a few minutes on first run)
3. Test a simple text-to-speech conversion:
   - Select the "Text->Voice" option
   - Enter a short text
   - Select a voice sample
   - Click "Start Generating"

If the system produces audio output, the installation was successful.

Sources: [README.md:51-57](), [README_EN.md:48-56]()

---

# Page: Pre-compiled Installation

# Pre-compiled Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE
- README.md
- README_EN.md

</details>



This guide provides step-by-step instructions for installing and configuring the pre-compiled version of Clone Voice. The pre-compiled version is intended for Windows users who want a simple installation process without dealing with source code or dependencies. For information about installing from source code, see [Source Code Installation](#1.1.2), and for Docker deployment, see [Docker Installation](#1.1.3).

## Overview

The pre-compiled version consists of two main components that need to be downloaded separately:
1. The main application file (`app.exe`) - approximately 1.7GB
2. The model files - approximately 3GB

These components work together to provide a user-friendly web interface for voice cloning functionality without requiring any programming knowledge.

## System Requirements

- Operating System: Windows (64-bit)
- Disk Space: At least 5GB of free space
- Memory: Minimum 8GB RAM recommended
- GPU: Optional but recommended for faster processing (NVIDIA GPU with CUDA support)
- Internet: Required only for initial setup

## Installation Process

### Installation Flow

```mermaid
flowchart TD
    Start["Start Installation"] --> GitHubReleases["Go to GitHub Releases Page"]
    GitHubReleases --> DownloadMain["Download Main Application (app.exe, 1.7GB)"]
    GitHubReleases --> DownloadModel["Download Model Files (3GB)"]
    DownloadMain --> ExtractMain["Extract to Directory (e.g., E:/clone-voice)"]
    DownloadModel --> ExtractModel["Extract Model to tts/ Folder"]
    ExtractMain --> Launch["Double-click app.exe"]
    ExtractModel --> Launch
    Launch --> WebUI["Web Interface Opens in Browser (http://127.0.0.1:9988)"]
    WebUI --> Ready["System Ready for Voice Cloning"]
```

Sources: [README.md:39-46](). [README_EN.md:36-43]()

### Step-by-Step Instructions

1. **Download the required files**:
   - Go to the [Releases page](https://github.com/jianchang512/clone-voice/releases) on GitHub
   - Download both the pre-compiled main application file (approximately 1.7GB) and the model files (approximately 3GB)

2. **Extract the main application**:
   - Extract the main application files to a folder of your choice (e.g., E:/clone-voice)
   - Ensure the path doesn't contain non-English characters to avoid potential issues

3. **Extract the model files**:
   - Extract the model files into the `tts` folder within your installation directory
   - After extraction, the `tts` folder should contain the model directories

4. **Launch the application**:
   - Double-click on `app.exe` in the root directory
   - Wait for the application to initialize (this may take a few minutes on first launch)
   - A command prompt window will open, followed by a web browser displaying the user interface

Sources: [README.md:41-46](). [README_EN.md:38-43]()

## Post-Installation Directory Structure

Once correctly installed, your installation directory should have the following structure:

```mermaid
graph TD
    RootDir["Root Directory (e.g., E:/clone-voice)"] --> AppExe["app.exe (Main Application)"]
    RootDir --> EnvFile[".env (Configuration File)"]
    RootDir --> TTSDir["tts/ (Model Directory)"]
    RootDir --> TTSCacheDir["tts_cache/ (Cache Directory)"]
    RootDir --> VoicesDir["voices/ (Voice Samples)"]
    RootDir --> OutputDir["tts_output/ (Generated Audio)"]
    
    TTSDir --> XTTSv2Dir["xtts_v2/ (XTTS v2 Model)"]
    TTSDir --> DvaeModel["dvae.pt (Model Component)"]
    TTSDir --> VocModel["vocoder.pt (Model Component)"]
```

Sources: [README.md:47-49](). [README_EN.md:44-46]()

The correct structure of the `tts` folder is critical for the application to function properly. After extraction, you should see the model directories as shown in the diagram above.

## How Pre-compiled Version Works

The pre-compiled version encapsulates the core Clone Voice functionality into a Windows executable that runs a Flask web server and provides access to the XTTS model:

```mermaid
graph TD
    User["User"] --> AppExe["app.exe (Windows Executable)"]
    
    AppExe --> FlaskApp["Flask Application (app.py)"]
    FlaskApp --> WebRoutes["Web Routes"]
    
    WebRoutes --> IndexRoute["/ (index.html)"]
    WebRoutes --> TTSRoute["/tts (Text-to-Speech API)"]
    WebRoutes --> STSRoute["/sts (Speech-to-Speech API)"]
    
    IndexRoute --> WebUI["Web Interface (templates/index.html)"]
    
    WebUI --> TTSForm["TTS Form"]
    WebUI --> STSForm["STS Form"]
    
    TTSForm --> TTSRoute
    STSForm --> STSRoute
    
    TTSRoute --> CloneLogic["clone/logic.py (Processing Logic)"]
    STSRoute --> CloneLogic
    
    CloneLogic --> XTTSModel["XTTS v2 Model (tts/xtts_v2/)"]
    
    XTTSModel --> GPUAccel["CUDA GPU Acceleration"]
    XTTSModel --> CPUProc["CPU Processing"]
    
    CloneLogic --> OutputDir["tts_output/ Directory"]
```

Sources: [README.md:10-16](). [README_EN.md:9-16]()

## Initial Configuration

### GPU Acceleration (Optional)

The pre-compiled version will automatically use CUDA acceleration if:
1. Your system has an NVIDIA GPU
2. You have installed the appropriate CUDA drivers and toolkit

To enable CUDA acceleration:
1. Install the latest NVIDIA drivers for your GPU
2. Install CUDA Toolkit 11.8 from the [NVIDIA website](https://developer.nvidia.com/cuda-downloads)
3. Install cuDNN for CUDA 11.x from the [NVIDIA Developer site](https://developer.nvidia.com/rdp/cudnn-archive)

You can verify your CUDA installation by running these commands in a command prompt:
```
nvcc --version
nvidia-smi
```

Sources: [README.md:149-164](). [README_EN.md:100-112]()

## Troubleshooting Common Issues

### Command Prompt Window Not Responding

If the command prompt window appears to freeze:
1. Click on the CMD window icon in the upper left corner
2. Select "Properties"
3. Uncheck both "Quick Edit Mode" and "Insert Mode"
4. Click OK

This prevents the command window from pausing when accidentally clicked.

Sources: [README.md:125-128](). [README_EN.md:130-131]()

### Voice-to-Voice Thread Startup Failure

If you encounter errors when trying to use the Voice-to-Voice (STS) functionality:

1. Verify that the model files are correctly placed in the `tts` directory
2. If the issue persists, download the [extra-to-tts_cache.zip](https://github.com/jianchang512/clone-voice/releases/download/v0.0.1/extra-to-tts_cache.zip) file
3. Extract the files from this archive to the `tts_cache` folder in your installation directory

Alternatively, you can configure a proxy by editing the `.env` file and adding a proxy address:
```
HTTP_PROXY=http://127.0.0.1:7890
```
(Replace with your actual proxy address and port)

Sources: [README.md:130-137](). [README_EN.md:134-137]()

### Text Length Exceeds Character Limit

If you receive an error about text length exceeding the character limit:
1. Break your long text into shorter sentences using periods instead of commas
2. Alternatively, you can modify the limits in the `clone/character.json` file

Sources: [README.md:139-142](). [README_EN.md:134-137]()

### Symbol Not Found Error

If you encounter a "symbol not found __svml_cosf8_ha" error:
1. Download the required DLL file from [dll-files.com](https://www.dll-files.com/svml_dispmd.dll.html)
2. Extract and copy the DLL file to C:\Windows\System32

Sources: [README.md:144-145]()

## Initial Usage

After successful installation:

1. **For Text-to-Speech conversion**:
   - Select the "Text->Voice" button in the web interface
   - Enter text in the input box or import an SRT subtitle file
   - Select a voice sample from the dropdown or upload/record your own
   - Click "Start Generating" and wait for the process to complete

2. **For Speech-to-Speech conversion**:
   - Select the "Voice->Voice" button in the web interface
   - Upload or drag-and-drop the audio file you want to convert
   - Select a target voice from the dropdown or upload/record your own
   - Click "Start Generating" and wait for the process to complete

The generated audio files will be saved in the `tts_output` directory and can be played directly from the web interface.

Sources: [README.md:52-56](). [README_EN.md:48-54]()

## Notes and Limitations

- The pre-compiled version is only available for Windows
- Initial startup may take several minutes as the model is loaded into memory
- Voice samples should be 5-20 seconds long with clear pronunciation and minimal background noise
- The XTTS model can only be used for non-commercial purposes according to the [Coqui Public Model License 1.0.0](https://coqui.ai/cpml.txt)
- English language has better results compared to other languages

Sources: [README.md:15-16](). [README_EN.md:14-16](). [LICENSE:1-4]()

---

# Page: Source Code Installation

# Source Code Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE
- README.md
- README_EN.md
- code_dev.py
- params.json
- requirements.txt
- train.py
- tts_cache/cache

</details>



This document provides detailed instructions for installing the Clone Voice system from source code. This installation method is suitable for users who need flexibility or are using operating systems other than Windows. For pre-compiled installation instructions, see [Pre-compiled Installation](#1.1.1), and for Docker deployment, see [Docker Installation](#1.1.3).

## Prerequisites

Before beginning the installation process, ensure you have:

- Python 3.9 to 3.11 (versions outside this range are not supported)
- Git client installed
- Internet access with stable proxy for downloading models (required if you cannot access huggingface.co directly)
- Sufficient disk space (~5GB for models)
- FFmpeg executable (bundled for Windows, must be downloaded separately for Linux/Mac)

Sources: [README.md:62-65](), [README_EN.md:59-64]()

## Installation Process Overview

The following diagram illustrates the complete source code installation process:

```mermaid
flowchart TD
    A["Git Clone Repository"] --> B["Create Python Virtual Environment"]
    B --> C["Activate Virtual Environment"]
    C --> D["Install Dependencies"]
    D --> E{"GPU Available?"}
    E -->|Yes| F["Install CUDA-enabled PyTorch"]
    E -->|No| G["Proceed with CPU-only PyTorch"]
    F --> H["Set up FFmpeg Executable"]
    G --> H
    H --> I["Run code_dev.py to Download Models"]
    I --> J["Edit Proxy Settings if Needed"]
    J --> K["Run app.py to Start Application"]
    
    subgraph "Model Download Process"
        I --> I1["Accept Coqui License Agreement"]
        I1 --> I2["Download XTTS v2 Model"]
        I2 --> I3["Download Voice Conversion Model"]
    end
    
    subgraph "Environment Configuration"
        CONFIG[".env File"]
        CONFIG --> HTTP_PROXY["HTTP_PROXY Setting"]
        HTTP_PROXY --> I
    end
```

Sources: [README.md:62-85](), [README_EN.md:59-78]()

## Step-by-Step Installation Instructions

### 1. Clone the Repository

Create an empty directory for the project and clone the repository:

```bash
mkdir clone-voice
cd clone-voice
git clone git@github.com:jianchang512/clone-voice.git .
```

Sources: [README.md:66-67](), [README_EN.md:65-66]()

### 2. Create and Activate Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate environment (Windows)
venv\scripts\activate

# Activate environment (Linux/Mac)
source ./venv/bin/activate
```

Sources: [README.md:68-69](), [README_EN.md:67-68]()

### 3. Install Dependencies

Install the required packages using pip:

```bash
pip install -r requirements.txt --no-deps
```

The project has a large number of dependencies as listed in `requirements.txt`, including TTS libraries, audio processing libraries, and web server components.

Sources: [README.md:70](), [README_EN.md:69](), [requirements.txt:1-193]()

### 4. Configure GPU Acceleration (Optional)

If you have an NVIDIA GPU and want to enable CUDA acceleration for faster voice processing:

```bash
# Remove the CPU-only PyTorch
pip uninstall -y torch

# Install CUDA-enabled PyTorch
pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu121
```

The application will automatically detect and use CUDA if available.

Sources: [README.md:71](), [README_EN.md:69]()

### 5. Set up FFmpeg

FFmpeg is required for audio processing:

- **Windows**: Extract `ffmpeg.7z` and place `ffmpeg.exe` in the same directory as `app.py`
- **Linux/Mac**: Download from [ffmpeg.org](https://ffmpeg.org/download.html) and place the executable in the root directory

The executable binary file `ffmpeg` must be in the same directory as `app.py`.

Sources: [README.md:72-74](), [README_EN.md:70-72]()

### 6. Download Models

Run the `code_dev.py` script to download the required models:

```bash
python code_dev.py
```

When prompted to accept the Coqui-AI license agreement, type `y`. This script will:
1. Set the TTS_HOME environment variable
2. Load environment variables from .env
3. Initialize the TTS system
4. Download the required models from huggingface.co

The script uses the following code components:

```mermaid
flowchart LR
    subgraph "code_dev.py"
        ENV["Set Environment Variables"] --> LOAD_ENV["Load .env file"]
        LOAD_ENV --> UPDATE_CACHE["Update Cache Function"]
        UPDATE_CACHE --> DEVICE_CHECK["Check CUDA Availability"]
        DEVICE_CHECK --> TTS_INIT["Initialize TTS Models"]
    end
    
    subgraph "External Components"
        TORCH["torch.cuda.is_available()"]
        DOTENV["dotenv.load_dotenv()"]
        TTS_API["TTS.api.TTS()"]
    end
    
    DEVICE_CHECK --> TORCH
    LOAD_ENV --> DOTENV
    TTS_INIT --> TTS_API
```

Sources: [README.md:76-80](), [README_EN.md:74-75](), [code_dev.py:1-46]()

### 7. Configure Proxy (If Needed)

If you're in a region where direct access to huggingface.co or github.com is restricted, you'll need to set up a proxy in the `.env` file:

```
HTTP_PROXY=http://your-proxy-address:port
```

If you encounter errors during the model download process despite setting a proxy, you may need to modify the aiohttp library directly:

1. Open `\venv\Lib\site-packages\aiohttp\client.py`
2. Around line 535, find `if proxy is not None:`
3. Above this line, add your proxy: `proxy="http://127.0.0.1:10809"` (adjust the address as needed)

Sources: [README.md:80-82](), [README.md:108-114](), [README_EN.md:120]()

### 8. Launch the Application

Once the model download is complete, start the application:

```bash
python app.py
```

The application will initialize and open a web browser window pointing to `http://127.0.0.1:9988`.

Sources: [README.md:84](), [README_EN.md:78]()

## Dependencies and Components

The following diagram illustrates the relationship between key system components during the source code installation process:

```mermaid
graph TD
    subgraph "Source Files"
        APP["app.py"]
        CODE_DEV["code_dev.py"]
        TRAIN["train.py"]
        ENV_FILE[".env"]
        README["README.md"]
        REQUIREMENTS["requirements.txt"]
    end
    
    subgraph "External Components"
        PYTORCH["PyTorch"]
        COQUI["Coqui TTS Library"]
        FFMPEG["FFmpeg Binary"]
        GIT["Git"]
        PIP["pip"]
    end
    
    subgraph "Downloaded Models"
        XTTS["XTTS v2 Model"]
        VOICE_CONV["Voice Conversion Model"]
        SPEAKER_ENC["Speaker Encoder"]
    end
    
    GIT --> |"Clone Repository"| README
    README --> |"Describes Installation Steps"| REQUIREMENTS
    REQUIREMENTS --> |"Defines"| PIP
    PIP --> |"Installs"| PYTORCH
    PIP --> |"Installs"| COQUI
    ENV_FILE --> |"Configures"| CODE_DEV
    CODE_DEV --> |"Downloads"| XTTS
    CODE_DEV --> |"Downloads"| VOICE_CONV
    CODE_DEV --> |"Downloads"| SPEAKER_ENC
    FFMPEG --> |"Required by"| APP
    APP --> |"Uses"| XTTS
    APP --> |"Uses"| VOICE_CONV
    TRAIN --> |"Can Train Custom Models"| XTTS
```

Sources: [README.md:62-85](), [requirements.txt:1-193](), [code_dev.py:1-46]()

## CUDA Acceleration Setup

For optimal performance with GPU acceleration:

1. Install the latest NVIDIA drivers for your graphics card
2. Download and install [CUDA Toolkit 11.8](https://developer.nvidia.com/cuda-downloads)
3. Download and install [cuDNN for CUDA 11.X](https://developer.nvidia.com/rdp/cudnn-archive)
4. Verify installation:
   - Run `nvcc --version` to check CUDA compiler
   - Run `nvidia-smi` to check the GPU and CUDA version

When the system starts, it will automatically detect and use available CUDA resources:

```python
device = "cuda" if torch.cuda.is_available() else "cpu"
```

Sources: [README.md:150-163](), [README_EN.md:100-112](), [code_dev.py:29]()

## Common Issues and Solutions

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| Model download failures | Unstable proxy or network | Ensure stable proxy configuration in `.env` file |
| "symbol not found __svml_cosf8_ha" | Missing system DLL | Download and install svml_dispmd.dll in System32 folder |
| Text length character limit | Long sentences | Add more periods to break up text or modify `clone/character.json` |
| Slow performance | Running on CPU | Configure CUDA acceleration as described above |
| Model updates at every startup | Default behavior | Modify `\venv\Lib\site-packages\TTS\utils\manage.py` |

To avoid model update checks at every startup:

1. Open `\venv\Lib\site-packages\TTS\utils\manage.py`
2. Find the `download_model` method (around line 389)
3. Comment out the code block that checks and updates models (provided in the README)

Sources: [README.md:110-145](), [README_EN.md:119-137]()

## Custom Model Training

After installing the system, you can optionally train custom voice models:

```bash
python train.py
```

Training parameters can be configured in `param.json`. The training process will:

1. Upload audio files as training material
2. Organize the data into training and evaluation sets
3. Train the model for the specified number of epochs
4. Save the resulting model for use in the system

Sources: [README.md:86](), [README_EN.md:78](), [train.py:1-427](), [params.json:1-8]()

## License Considerations

The XTTS v2 model used in this project is governed by the [Coqui Public Model License 1.0.0](https://coqui.ai/cpml.txt). This license:

- Allows non-commercial use only
- Requires attribution and license notices
- Prohibits commercial applications

When running `code_dev.py`, you will be prompted to accept this license agreement.

Sources: [README.md:3-5](), [README_EN.md:3-5](), [LICENSE:1-54]()

## Conclusion

After completing these installation steps, you will have a functioning Clone Voice system running from source code. The system provides text-to-speech conversion and voice cloning capabilities through a web interface accessible at http://127.0.0.1:9988 by default.

For instructions on using the system after installation, refer to the [Usage Guide](#3) section.

---

# Page: Docker Installation

# Docker Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .dockerignore
- .github/workflows/docker-image-tag-commit.yml
- docker/build@source/dockerfile
- docker/up@cpu/.models.json
- docker/up@cpu/docker-compose.yml
- docker/up@gpu/.models.json
- docker/up@gpu/docker-compose.yml

</details>



This page provides a comprehensive guide for deploying the Clone Voice system using Docker containers. Docker offers a consistent and isolated environment that simplifies deployment across different platforms. For source code installation, see [Source Code Installation](#1.1.2).

## Overview

The Clone Voice repository supports Docker deployment with both CPU and GPU acceleration options. Docker containers package all the necessary dependencies, making installation easier and more consistent across different environments.

```mermaid
flowchart TD
    subgraph "Docker Deployment Options"
        CPU["CPU Container"] --> |"For systems without GPU"| CloneVoice["Clone Voice Application"]
        GPU["GPU Container"] --> |"For CUDA-capable systems"| CloneVoice
    end
    
    CloneVoice --> |"Exposes"| WebUI["Web UI (port 9988)"]
    
    subgraph "Persistent Storage"
        Models["TTS Models"] --> |"Mounted to"| ModelVolume["/app/tts"]
        Cache["TTS Cache"] --> |"Mounted to"| CacheVolume["/app/tts_cache"]
    end
    
    CloneVoice --> |"Uses"| Models
    CloneVoice --> |"Stores temporary files in"| Cache
```

Sources: [docker/up@gpu/docker-compose.yml](), [docker/up@cpu/docker-compose.yml](), [docker/build@source/dockerfile]()

## Prerequisites

Before proceeding with Docker installation, ensure you have the following prerequisites installed:

1. **Docker**: Install Docker from the [official Docker website](https://www.docker.com/get-started).
2. **Docker Compose**: Typically included with Docker Desktop for Windows and Mac; may need to be installed separately on Linux.
3. **NVIDIA Docker (GPU only)**: For GPU acceleration, install the NVIDIA Container Toolkit by following the [NVIDIA documentation](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/install-guide.html).

## Docker Deployment Methods

There are two primary methods to deploy Clone Voice with Docker:

1. **Using pre-built images**: Pull the official image from Docker Hub
2. **Building from source**: Build a custom Docker image using the provided Dockerfile

The diagram below illustrates these deployment methods:

```mermaid
flowchart TD
    start["Start Docker Deployment"] --> choice{"Choose Deployment Method"}
    
    choice --> |"Pre-built Image"| pull["Pull Image from Docker Hub"]
    choice --> |"Build from Source"| build["Build Custom Image"]
    
    pull --> compose["Run Docker Compose"]
    build --> |"After build"| compose
    
    compose --> cpugpu{"Choose CPU or GPU"}
    
    cpugpu --> |"CPU"| cpu["Run CPU Configuration"]
    cpugpu --> |"GPU"| gpu["Run GPU Configuration"]
    
    cpu --> running["Clone Voice Running"]
    gpu --> running
    
    running --> webui["Access Web UI at http://localhost:9988"]
```

Sources: [docker/build@source/dockerfile](), [.github/workflows/docker-image-tag-commit.yml]()

## Using Pre-built Docker Images

The easiest way to deploy Clone Voice is to use the pre-built Docker images.

### CPU Deployment

1. Create a directory for your project:
```bash
mkdir clone-voice-docker
cd clone-voice-docker
```

2. Create a file named `docker-compose.yml` with the following content:
```yaml
services:
  clone-voice:
    image: jianchang512/clone-voice:main
    container_name: clone-voice
    environment:
      - DEVICE=CPU
      - LANG=en
      - PYTHONUNBUFFERED=1
    ports:
      - "9988:9988"
    volumes:
      - ./tts:/app/tts
      - ./tts_cache:/app/tts_cache
```

3. Start the container:
```bash
docker-compose up -d
```

4. Access the web interface at `http://localhost:9988`

Sources: [docker/up@cpu/docker-compose.yml]()

### GPU Deployment

For systems with NVIDIA GPUs and the NVIDIA Container Toolkit installed:

1. Create a directory for your project:
```bash
mkdir clone-voice-docker
cd clone-voice-docker
```

2. Create a file named `docker-compose.yml` with the following content:
```yaml
services:
  clone-voice:
    image: jianchang512/clone-voice:main
    container_name: clone-voice
    environment:
      - DEVICE=CUDA
      - LANG=en
      - PYTHONUNBUFFERED=1
    ports:
      - "9988:9988"
    volumes:
      - ./tts:/app/tts
      - ./tts_cache:/app/tts_cache
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              capabilities: [ gpu ]
```

3. Start the container:
```bash
docker-compose up -d
```

4. Access the web interface at `http://localhost:9988`

Sources: [docker/up@gpu/docker-compose.yml]()

## Model Setup

When you first start the container, the required models may not be present. The system will automatically download the models when needed, but this can take time depending on your internet connection. You can also manually download the models and place them in the appropriate directories.

### Understanding Volume Mapping

The Docker Compose configurations map two important volumes:

```mermaid
flowchart LR
    subgraph "Host Machine"
        HostTTS["./tts/"]
        HostCache["./tts_cache/"]
    end
    
    subgraph "Docker Container"
        ContainerTTS["/app/tts/"]
        ContainerCache["/app/tts_cache/"]
    end
    
    HostTTS -->|"Volume Mount"| ContainerTTS
    HostCache -->|"Volume Mount"| ContainerCache
    
    subgraph "Container Directories Purpose"
        ContainerTTS -->|"Contains"| Models["XTTS Models"]
        ContainerCache -->|"Contains"| Cache["Processing Cache"]
    end
```

Sources: [docker/build@source/dockerfile](), [docker/up@gpu/docker-compose.yml]()

### Manual Model Setup

If you want to manually set up the models:

1. Download the XTTS v2 model files from the Coqui.ai repository
2. Create a directory structure in your `./tts` folder:
   ```
   tts/
   └── tts_models--multilingual--multi-dataset--xtts_v2/
       ├── model.pth
       ├── config.json
       ├── vocab.json
       └── hash.md5
   ```

3. For speech-to-speech conversion, also set up:
   ```
   tts/
   └── voice_conversion_models--multilingual--vctk--freevc24/
       └── (model files)
   └── wavlm/
       └── (wavlm files)
   ```

4. Ensure the `.models.json` file is correctly set up for model configuration

Sources: [docker/up@gpu/.models.json](), [docker/up@cpu/.models.json]()

## Building a Custom Docker Image

If you want to customize the Docker image or build from source:

1. Clone the repository:
```bash
git clone https://github.com/jianchang512/clone-voice.git
cd clone-voice
```

2. Build the Docker image:
```bash
docker build -t clone-voice:custom -f docker/build@source/dockerfile .
```

3. Create a docker-compose.yml file based on the CPU or GPU examples above, but use your custom image:
```yaml
services:
  clone-voice:
    image: clone-voice:custom
    # ... rest of the configuration
```

4. Start the container:
```bash
docker-compose up -d
```

Sources: [docker/build@source/dockerfile](), [.github/workflows/docker-image-tag-commit.yml]()

## Configuration Options

You can customize the Clone Voice container through environment variables:

| Environment Variable | Description | Default | Options |
|----------------------|-------------|---------|---------|
| `DEVICE` | Processing device | `CPU` | `CPU`, `CUDA` |
| `LANG` | Interface language | `en` | `en`, `zh`, etc. |
| `WEB_ADDRESS` | Web server address | `0.0.0.0:9988` | Any valid host:port |
| `ENABLE_STS` | Enable speech-to-speech | `1` | `0` (disabled), `1` (enabled) |
| `PYTHONUNBUFFERED` | Python output buffering | `1` | `0` (buffered), `1` (unbuffered) |

To set these variables, add them to the `environment` section in your `docker-compose.yml` file.

Sources: [docker/build@source/dockerfile](), [docker/up@gpu/docker-compose.yml](), [docker/up@cpu/docker-compose.yml]()

## Docker Container Architecture

The following diagram illustrates the internal architecture of the Clone Voice Docker container:

```mermaid
flowchart TD
    subgraph "Clone Voice Docker Container"
        App["app.py"] --> |"Initializes"| Flask["Flask Web Server"]
        Flask --> |"Serves"| WebUI["Web Interface"]
        Flask --> |"Uses"| TTS["TTS System"]
        Flask --> |"Uses"| STS["Speech-to-Speech System"]
        
        TTS --> |"Uses"| XTTS["XTTS v2 Model"]
        STS --> |"Uses"| XTTS
        
        subgraph "Environment Variables"
            DEVICE["DEVICE (CPU/CUDA)"]
            LANG["LANG (Interface Language)"]
            WEB_ADDRESS["WEB_ADDRESS"]
        end
        
        DEVICE --> |"Configures"| XTTS
        LANG --> |"Configures"| WebUI
        WEB_ADDRESS --> |"Configures"| Flask
    end
    
    subgraph "Mounted Volumes"
        TTSVolume["/app/tts/"] --> |"Provides"| Models["TTS Models"]
        CacheVolume["/app/tts_cache/"] --> |"Stores"| ProcessingCache["Processing Cache"]
    end
    
    Models --> XTTS
    XTTS --> ProcessingCache
```

Sources: [docker/build@source/dockerfile](), [docker/up@gpu/docker-compose.yml](), [docker/up@cpu/docker-compose.yml]()

## Troubleshooting

### Common Issues

1. **Container fails to start with GPU configuration**:
   - Check that you have the NVIDIA Container Toolkit installed
   - Verify your GPU is CUDA-capable and drivers are up-to-date
   - Try switching to CPU mode by setting `DEVICE=CPU`

2. **Models not loading**:
   - Check that the volume mapping is correct
   - Verify model files are in the correct directory structure
   - Check the container logs for download errors

3. **Web UI not accessible**:
   - Verify the container is running with `docker ps`
   - Check port mapping is correct (9988:9988)
   - Ensure no firewall is blocking the port

### Viewing Container Logs

To view the logs from the running container:

```bash
docker logs clone-voice
```

For continuous monitoring:

```bash
docker logs -f clone-voice
```

## Advanced: Custom Model Configuration

The `.models.json` file in the Docker setup configures the available TTS models. This file is mounted into the container and provides the configuration for the Coqui TTS library to locate and use models.

If you want to use custom models or modify the model configuration:

1. Create a custom `.models.json` file based on the examples in the repository
2. Mount it in your docker-compose.yml:

```yaml
services:
  clone-voice:
    # ... other configuration
    volumes:
      # ... other volumes
      - ./.models.json:/opt/conda/lib/python3.10/site-packages/TTS/.models.json
```

This will override the default model configuration with your custom one.

Sources: [docker/up@gpu/.models.json](), [docker/up@cpu/.models.json]()

## Conclusion

Docker deployment provides a clean, isolated environment for running the Clone Voice system, making it easy to get started without complex setup procedures. With support for both CPU and GPU acceleration, you can choose the configuration that best fits your hardware.

For more information on using the system after installation, refer to the [Usage Guide](#3) section.

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- app.py
- clone/cfg.py
- clone/logic.py
- runapp.bat

</details>



This document provides a technical overview of the Clone Voice system architecture, explaining how different components interact to provide voice cloning functionality. The architecture enables users to perform text-to-speech (TTS) conversion using any voice sample and speech-to-speech (STS) conversion to transform one voice into another.

## System Overview

Clone Voice is built around the XTTS v2 model from Coqui.ai, providing voice cloning capabilities through a web interface. The system processes user requests through a Flask web application which communicates with worker threads that handle voice processing tasks using the XTTS model.

```mermaid
graph TD
    subgraph "User Interface"
        User["User"] --> |"Interacts with"| WebUI["Web Interface (Flask)"]
    end
    
    subgraph "Request Processing"
        WebUI --> |"Submits requests to"| API["Flask API Routes"]
        API --> |"Calls"| Logic["Process Logic"]
        Logic --> |"Creates tasks"| Queues["Processing Queues"]
    end
    
    subgraph "Backend Processing"
        Queues --> |"Consumed by"| Threads["Worker Threads"]
        Threads --> |"Use"| Models["XTTS Models"]
        Models --> |"Save output to"| Storage["File System"]
    end
    
    API --> |"Returns results from"| Storage
    Storage --> |"Delivers to"| WebUI
```

## Core Components

### Web Interface and API Layer

The web interface is implemented as a Flask application in `app.py`, which handles user requests and manages the system's overall operation. Key API endpoints include:

| Endpoint | Purpose | Implementation |
|----------|---------|----------------|
| `/` | Serves the main web interface | [app.py:64-73]() |
| `/tts` | Processes text-to-speech requests | [app.py:240-336]() |
| `/sts` | Processes speech-to-speech requests | [app.py:344-380]() |
| `/upload` | Handles audio file uploads | [app.py:77-113]() |
| `/apitts` | External API for text-to-speech | [app.py:135-231]() |
| `/onoroff` | Controls model loading/unloading | [app.py:386-407]() |

The Flask application initializes necessary components and starts worker threads during startup:

```mermaid
flowchart TD
    Start["Application Start"] --> |"Initialize"| Config["Load Configuration"]
    Config --> |"Create"| Dirs["Create Directories"]
    Dirs --> |"Start"| TTS["TTS Thread"]
    Dirs --> |"If enabled"| STS["STS Thread"]
    TTS --> |"Listen on"| Web["Web Server"]
    STS --> |"Listen on"| Web
```

Sources: [app.py:419-460](), [clone/cfg.py:33-55]()

### Task Queue System

The system uses Python's queue mechanism to manage asynchronous processing:

```mermaid
flowchart LR
    API["API Endpoints"] --> |"Add tasks to"| Q1["q (TTS Queue)"]
    API --> |"Add tasks to"| Q2["q_sts (STS Queue)"]
    Q1 --> |"Processed by"| T1["ttsloop Thread"]
    Q2 --> |"Processed by"| T2["stsloop Thread"]
    T1 --> |"Updates"| R1["global_tts_result"]
    T2 --> |"Updates"| R2["global_sts_result"]
    API --> |"Checks"| R1
    API --> |"Checks"| R2
```

The queues allow the web interface to remain responsive while voice processing tasks run in the background. Each request generates a unique identifier based on the input parameters, which is used to track the task's status.

Sources: [clone/cfg.py:77-83](), [clone/logic.py:44-75](), [clone/logic.py:78-112]()

### Voice Processing Pipelines

#### Text-to-Speech Pipeline

```mermaid
sequenceDiagram
    participant User
    participant WebUI as Web Interface
    participant API as Flask API
    participant Queue as TTS Queue
    participant Worker as TTS Thread
    participant XTTS as XTTS Model
    participant FS as File System
    
    User->>WebUI: Input text and select voice
    WebUI->>API: POST /tts
    API->>API: Generate unique filename
    API->>API: Check if output exists
    API->>Queue: Add TTS task
    API->>WebUI: Acknowledge request
    
    loop Until complete
        WebUI->>API: Check task status
    end
    
    Worker->>Queue: Get next task
    Worker->>XTTS: Process with XTTS model
    XTTS->>FS: Save generated audio
    Worker->>API: Update global_tts_result
    
    WebUI->>API: Get result
    API->>WebUI: Return audio file path
    WebUI->>User: Play generated audio
```

The TTS pipeline is implemented in the `ttsloop` function, which:
1. Initializes the TTS model with the XTTS v2 configuration
2. Continuously pulls tasks from the queue
3. Processes each task using the TTS model
4. Updates the global result dictionary when complete

Sources: [clone/logic.py:44-75](), [clone/logic.py:115-136]()

#### Speech-to-Speech Pipeline

The STS pipeline converts one voice to another using the `stsloop` function, which:
1. Initializes the voice conversion model
2. Pulls tasks from the STS queue
3. Processes each task using the voice conversion model
4. Updates the global result dictionary when complete

Sources: [clone/logic.py:78-112]()

### File Management System

The system organizes files into several key directories:

```mermaid
graph TD
    Root["Root Directory"] --> Static["static/"]
    Root --> TTS["tts/"]
    Root --> Clone["clone/"]
    Root --> Templates["templates/"]
    
    Static --> VoiceList["voicelist/: Voice samples"]
    Static --> TTSList["ttslist/: Generated audio"]
    Static --> Tmp["tmp/: Temporary files"]
    
    TTS --> Models["XTTS Model files"]
    TTS --> MyModels["mymodels/: Custom models"]
    
    Clone --> Logic["logic.py: Core processing"]
    Clone --> Config["cfg.py: Configuration"]
```

Sources: [clone/cfg.py:33-55]()

## Implementation Details

### Model Management

The system supports both default and custom models:

```mermaid
flowchart TD
    Default["Default XTTS Model"] --> |"Used by"| TTS["TTS Thread"]
    VC["Voice Conversion Model"] --> |"Used by"| STS["STS Thread"]
    
    Custom["Custom Models"] --> |"Loaded by"| LoadModel["load_model() function"]
    LoadModel --> |"Creates"| ModelQueue["Custom model queue"]
    ModelQueue --> |"Processed by"| RunTTS["run_tts() function"]
    
    subgraph "Custom Model Management"
        LoadModel
        ModelQueue
        RunTTS
    end
```

Custom models are stored in the `tts/mymodels` directory and can be loaded on demand through the `/onoroff` endpoint. The `load_model` function initializes the model and starts a dedicated thread to process requests for that model.

Sources: [clone/logic.py:373-406](), [clone/logic.py:407-451]()

### Audio Processing

The system includes several audio processing capabilities:

1. Format conversion using FFmpeg
2. Speech speed adjustment
3. Audio segment merging for handling longer inputs
4. Subtitle synchronization for generating audio from SRT files

```mermaid
flowchart TD
    Input["Input (Text/Audio)"] --> Process["Process Input"]
    Process --> |"Text input"| TTS["TTS Processing"]
    Process --> |"Audio input"| STS["STS Processing"]
    Process --> |"SRT input"| Parse["Parse Subtitles"]
    
    Parse --> Split["Split into Segments"]
    Split --> |"For each segment"| TTS
    TTS --> Segments["Processed Segments"]
    
    Segments --> Merge["merge_audio_segments()"]
    Merge --> Final["Final Audio Output"]
    
    STS --> Final
```

The `merge_audio_segments` function combines multiple audio segments into a single file, maintaining proper timing for subtitle synchronization.

Sources: [clone/logic.py:139-197](), [clone/logic.py:274-301]()

### Configuration System

The configuration system uses:
- Environment variables loaded through the `dotenv` library
- Configuration variables defined in `clone/cfg.py`
- Dynamic configuration updated at runtime

Key configuration options include:

| Configuration | Purpose | Location |
|---------------|---------|----------|
| `WEB_ADDRESS` | Web interface address | `.env` |
| `ENABLE_STS` | Enable/disable STS functionality | `.env` |
| `DEVICE` | CPU or CUDA for processing | `.env` and `cfg.py` |
| `HTTP_PROXY` | Proxy for model downloads | `.env` |
| Directory paths | File storage locations | `cfg.py` |

Sources: [clone/cfg.py:11-56](), [app.py:23-26]()

## Deployment Architecture

Clone Voice can be deployed in two main ways:

```mermaid
flowchart TD
    Deploy["Deployment Options"] --> Precompiled["Pre-compiled Executable"]
    Deploy --> Source["Source Code"]
    
    Precompiled --> Win["Windows app.exe"]
    Source --> Python["Python Environment"]
    
    Win --> Models["Download and Extract Models"]
    Python --> Dependencies["Install Dependencies"]
    Dependencies --> GPU["GPU Support (Optional)"]
    Dependencies --> Models
    
    Models --> Run["Run Application"]
```

Both deployment methods require the XTTS model files, which must be downloaded and placed in the `tts` directory.

Sources: [README.md:39-51](), [README.md:61-86]()

## Performance Considerations

The system optimizes performance through:

1. **GPU Acceleration**: Uses CUDA when available, configured through the `device` variable
2. **CPU Fallback**: Works on systems without compatible GPUs
3. **Asynchronous Processing**: Queue-based architecture prevents UI blocking
4. **Caching**: The `updatecache` function improves response times by caching model outputs
5. **Memory Management**: The `clear_gpu_cache` function manages GPU memory

```mermaid
flowchart TD
    Start["System Startup"] --> Check["Check for CUDA"]
    Check --> |"Available"| GPU["Use GPU (CUDA)"]
    Check --> |"Not available"| CPU["Use CPU"]
    
    GPU --> Queue["Process Queue"]
    CPU --> Queue
    
    Queue --> |"After processing"| Clear["Clear GPU Cache"]
    Clear --> Queue
```

Sources: [clone/cfg.py:77](), [clone/logic.py:365-368]()

## Communication Flow

The complete communication flow between components can be visualized as:

```mermaid
sequenceDiagram
    participant User
    participant WebUI as Web Interface
    participant Flask as Flask Application
    participant TTS as TTS Pipeline
    participant STS as STS Pipeline
    participant FS as File System
    
    User->>WebUI: Request (Text/Voice)
    WebUI->>Flask: HTTP Request
    
    alt Text-to-Speech
        Flask->>TTS: Add to TTS Queue
        TTS->>FS: Save generated audio
        TTS->>Flask: Update result status
    else Speech-to-Speech
        Flask->>STS: Add to STS Queue
        STS->>FS: Save converted audio
        STS->>Flask: Update result status
    end
    
    loop Until complete
        WebUI->>Flask: Check status
        Flask->>WebUI: Return current status
    end
    
    WebUI->>FS: Get audio file
    FS->>WebUI: Return audio file
    WebUI->>User: Play audio
```

Sources: [app.py:240-336](), [app.py:344-380](), [clone/logic.py:44-75](), [clone/logic.py:78-112]()

## Related Documents

- For installation instructions, see [Installation & Setup](#1.1)
- For API reference, see [API Reference](#2.4)
- For usage guide, see [Usage Guide](#3)

Sources: [README.md:39-106]()

## Summary

The Clone Voice system follows a modular architecture centered around the XTTS v2 model. It uses a queue-based processing system to handle asynchronous voice conversion tasks, with a Flask web application providing the user interface. The system supports both text-to-speech and speech-to-speech conversion, with options for custom voice models and GPU acceleration.

This architecture enables the system to process voice conversion tasks efficiently while maintaining a responsive user interface, making voice cloning technology accessible to users through a simple web interface.

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app.py
- clone/__init__.py
- clone/cfg.py
- clone/logic.py
- runapp.bat

</details>



This document provides a technical overview of the core components of the Clone Voice system. It covers the main system elements, their responsibilities, and interactions that enable the voice cloning functionality. For high-level system architecture information, see [System Architecture](#2), and for details about the user interface, see [Web Interface](#2.3).

## System Architecture Overview

```mermaid
graph TD
    subgraph "User Interface Layer"
        WebUI["Web Interface (templates/index.html)"]
        StaticFiles["Static Files"]
    end
    
    subgraph "Application Layer"
        Flask["Flask Application (app.py)"]
        Routes["API Routes (/tts, /sts, /apitts)"]
    end
    
    subgraph "Core Processing Layer"
        TTSThread["TTS Thread (ttsloop)"]
        STSThread["STS Thread (stsloop)"]
        QueueSystem["Task Queue System"]
        ResultTracking["Result Tracking"]
    end
    
    subgraph "Model Layer"
        TTSModel["XTTS v2 Model"]
        STSModel["FreeVC24 Model"]
        CustomModels["Custom Models"]
    end
    
    subgraph "File System Layer"
        VoiceDir["Voice Samples (VOICE_DIR)"]
        TTSDir["Generated Audio (TTS_DIR)"]
        TmpDir["Temporary Files (TMP_DIR)"]
    end
    
    WebUI --> Flask
    StaticFiles --> Flask
    Flask --> Routes
    Routes --> QueueSystem
    QueueSystem --> TTSThread
    QueueSystem --> STSThread
    TTSThread --> TTSModel
    STSThread --> STSModel
    Routes --> CustomModels
    TTSThread --> TTSDir
    STSThread --> TTSDir
    TTSThread --> ResultTracking
    STSThread --> ResultTracking
    ResultTracking --> Routes
```

Sources: [app.py:8-55](), [clone/cfg.py:34-38](), [clone/logic.py:43-75](), [clone/logic.py:78-112]()

## Queue and Threading System

The Clone Voice system implements an asynchronous processing model using Python's queue and threading modules to handle multiple voice processing requests without blocking the web interface.

```mermaid
graph TD
    subgraph "Thread Architecture"
        MainThread["Main Thread (app.py)"] --> FlaskServer["Flask Server (waitress.serve)"]
        MainThread --> TTSThreadStart["Start TTS Thread"]
        MainThread --> STSThreadStart["Start STS Thread (if enabled)"]
        MainThread --> UpdateThread["Check Update Thread"]
        
        TTSThreadStart --> TTSThread["TTS Thread (ttsloop)"]
        STSThreadStart --> STSThread["STS Thread (stsloop)"]
        
        subgraph "Queue System"
            TTSQueue["TTS Queue (cfg.q)"]
            STSQueue["STS Queue (cfg.q_sts)"]
            TTSResults["global_tts_result Dict"]
            STSResults["global_sts_result Dict"]
        end
        
        TTSThread --> TTSQueue
        STSThread --> STSQueue
        TTSQueue --> TTSResults
        STSQueue --> STSResults
        
        FlaskServer --> TTSEndpoint["/tts Endpoint"]
        FlaskServer --> STSEndpoint["/sts Endpoint"]
        FlaskServer --> APITTSEndpoint["/apitts Endpoint"]
        
        TTSEndpoint --> CreateTTS["create_tts() Function"]
        CreateTTS --> TTSQueue
        STSEndpoint --> STSQueue
        APITTSEndpoint --> CreateTTS
    end
```

Sources: [app.py:419-458](), [clone/cfg.py:78-83](), [clone/logic.py:43-75](), [clone/logic.py:78-112]()

### Queue Definitions

The system uses two main queues for task management:

1. **TTS Queue (`cfg.q`)**: Handles text-to-speech conversion tasks
2. **STS Queue (`cfg.q_sts`)**: Handles speech-to-speech conversion tasks

Result tracking is managed through two global dictionaries:

1. **`global_tts_result`**: Tracks the status and results of TTS tasks
2. **`global_sts_result`**: Tracks the status and results of STS tasks

Sources: [clone/cfg.py:78-83]()

### Thread Implementation

The system uses dedicated worker threads to process tasks from the queues:

1. **TTS Thread (`ttsloop`)**: 
   - Initializes the XTTS v2 model
   - Processes text-to-speech tasks from the TTS queue
   - Updates task status in the global results dictionary

2. **STS Thread (`stsloop`)**: 
   - Initializes the FreeVC24 model (when enabled)
   - Processes speech-to-speech tasks from the STS queue
   - Updates task status in the global results dictionary

Sources: [clone/logic.py:43-75](), [clone/logic.py:78-112](), [app.py:432-444]()

## Model Management

The system uses two primary models for voice processing and supports custom model loading:

### XTTS v2 Model

The XTTS v2 model is the core component for text-to-speech conversion. It's loaded using the TTS API in the `ttsloop` function:

```python
tts = TTS("tts_models/multilingual/multi-dataset/xtts_v2").to(cfg.device)
```

The model is initialized at application startup in a dedicated thread and processes tasks from the TTS queue.

Sources: [clone/logic.py:43-46](), [app.py:432-438]()

### FreeVC24 Model

The FreeVC24 model is used for speech-to-speech conversion. It's loaded in the `stsloop` function when the STS feature is enabled:

```python
tts = TTS(model_name='voice_conversion_models/multilingual/vctk/freevc24').to(cfg.device)
```

Sources: [clone/logic.py:79-81](), [app.py:441-444]()

### Custom Model Support

The system supports loading custom models from the `tts/mymodels` directory. Each custom model is managed by its own worker thread:

```mermaid
graph TD
    subgraph "Custom Model Management"
        LoadModel["load_model() Function"] --> CheckModelFiles["Check Model Files"]
        CheckModelFiles --> LoadConfig["Load XttsConfig"]
        LoadConfig --> InitModel["Initialize Xtts Model"]
        InitModel --> StartThread["Start Worker Thread"]
        
        subgraph "Custom Model Files"
            ModelPth["model.pth"]
            ConfigJson["config.json"]
            VocabJson["vocab.json"]
        end
        
        subgraph "Model State Management"
            MYMODEL_OBJS["MYMODEL_OBJS Dictionary"]
            MYMODEL_QUEUE["MYMODEL_QUEUE Dictionary"]
        end
        
        ModelPth --> CheckModelFiles
        ConfigJson --> CheckModelFiles
        VocabJson --> CheckModelFiles
        
        LoadModel --> MYMODEL_OBJS
        StartThread --> MYMODEL_QUEUE
    end
```

Custom models are loaded on demand through the `/onoroff` endpoint, which triggers the `load_model()` function. Each custom model has:

1. A dedicated worker thread
2. Its own queue for tasks
3. An entry in the `MYMODEL_OBJS` dictionary tracking its state

Sources: [clone/logic.py:372-451](), [clone/cfg.py:69-72](), [app.py:386-407]()

## Request Processing Flow

The system follows a specific flow for processing voice conversion requests:

```mermaid
sequenceDiagram
    participant Client as "Web Client"
    participant Server as "Flask Server (app.py)"
    participant TTS as "TTS Thread (ttsloop)"
    participant Model as "XTTS v2 Model"
    participant FS as "File System"
    
    Client->>Server: POST /tts with text and voice
    Server->>Server: Generate MD5 hash for filename
    Server->>Server: Call create_tts() function
    Server->>TTS: Push task to cfg.q
    Server->>Client: Return acknowledgment
    
    loop Until result ready
        Client->>Server: Poll for status
        Server->>Client: Return "processing" status
    end
    
    TTS->>Model: Process text with TTS model
    Model->>FS: Save generated audio to TTS_DIR
    TTS->>Server: Update global_tts_result
    
    Client->>Server: Poll for status
    Server->>Client: Return result path
    Client->>Server: Request audio file
    Server->>Client: Send audio file
```

Sources: [app.py:240-336](), [clone/logic.py:116-136](), [clone/logic.py:43-75]()

### Text-to-Speech Processing

1. Client sends text, reference voice, and language to the `/tts` endpoint
2. Server generates a unique filename with an MD5 hash of the parameters
3. Task is added to the TTS queue with `create_tts()`
4. TTS thread processes the task using the XTTS model
5. Generated audio is saved to the TTS directory
6. Status is updated in `global_tts_result`
7. Client receives the file path upon completion

For SRT files, the system processes each subtitle segment separately and then merges them with proper timing.

Sources: [app.py:240-336](), [clone/logic.py:116-136](), [clone/logic.py:139-197]()

### Speech-to-Speech Processing

1. Client uploads source audio and selects target voice via the `/sts` endpoint
2. Source audio is saved to the temporary directory
3. Task is added to the STS queue
4. STS thread processes the task using the FreeVC24 model
5. Generated audio is saved to the TTS directory
6. Status is updated in `global_sts_result`
7. Client receives the file path upon completion

Sources: [app.py:344-380](), [clone/logic.py:78-112]()

### External API

The system provides an external API endpoint (`/apitts`) for TTS functionality that follows a similar flow to the internal TTS processing.

Sources: [app.py:135-231]()

## Configuration System

The system configuration is managed through a combination of environment variables, configuration files, and directory structures:

```mermaid
graph TD
    subgraph "Configuration Sources"
        EnvFile[".env File"] --> EnvVars["Environment Variables"]
        CfgPy["clone/cfg.py"] --> Directories["Directory Paths"]
        CfgPy --> Queues["Queue Definitions"]
        CfgPy --> DeviceSettings["Device Settings"]
        CfgPy --> LangSettings["Language Settings"]
    end
    
    subgraph "Directory Structure"
        RootDir["ROOT_DIR"] --> VoiceDir["VOICE_DIR (static/voicelist)"]
        RootDir --> TTSDir["TTS_DIR (static/ttslist)"]
        RootDir --> TmpDir["TMP_DIR (static/tmp)"]
        RootDir --> TTSModels["tts/ (Model Files)"]
    end
    
    subgraph "Model Detection"
        TTSModels --> XTTS["XTTS v2 Model Path"]
        TTSModels --> FreeVC["FreeVC24 Model Path"]
        TTSModels --> MyModels["Custom Models Path"]
        
        XTTS --> TEXT_MODEL_EXISTS["TEXT_MODEL_EXISTS"]
        FreeVC --> VOICE_MODEL_EXISTS["VOICE_MODEL_EXISTS"]
        MyModels --> MYMODEL_OBJS["MYMODEL_OBJS Dictionary"]
    end
    
    EnvVars --> WebAddress["WEB_ADDRESS"]
    EnvVars --> EnableSTS["ENABLE_STS"]
    EnvVars --> DeviceEnv["DEVICE"]
    
    DeviceEnv --> DeviceSelector["Device Selection Logic"]
    DeviceSelector --> Device["cfg.device (CUDA or CPU)"]
```

Sources: [clone/cfg.py:11-55](), [clone/cfg.py:77](), [app.py:25-26]()

### Key Configuration Elements:

1. **Environment Variables**:
   - `WEB_ADDRESS`: Defines the server address and port
   - `ENABLE_STS`: Enables/disables speech-to-speech conversion
   - `DEVICE`: Controls GPU (CUDA) vs. CPU processing

2. **Directory Paths**:
   - `VOICE_DIR`: Contains reference voice samples
   - `TTS_DIR`: Stores generated audio files
   - `TMP_DIR`: Used for temporary file processing

3. **Model Detection**:
   - `TEXT_MODEL_EXITS`: Flag indicating XTTS model availability
   - `VOICE_MODEL_EXITS`: Flag indicating FreeVC24 model availability
   - `MYMODEL_OBJS`: Dictionary of custom models

4. **Device Selection**:
   - Automatic GPU detection with fallback to CPU
   - Controlled by `cfg.device` variable

Sources: [clone/cfg.py:34-48](), [clone/cfg.py:77]()

## File System Structure

The system organizes files across several key directories:

| Directory | Path | Purpose |
|-----------|------|---------|
| `ROOT_DIR` | Application root | Main application directory |
| `VOICE_DIR` | static/voicelist | Stores reference voice samples |
| `TTS_DIR` | static/ttslist | Stores generated audio files |
| `TMP_DIR` | static/tmp | Used for temporary files during processing |
| XTTS Model | tts/tts_models--multilingual--multi-dataset--xtts_v2 | TTS model files |
| FreeVC24 Model | tts/voice_conversion_models--multilingual--vctk--freevc24 | STS model files |
| Custom Models | tts/mymodels | Custom trained models |

Sources: [clone/cfg.py:34-38](), [clone/cfg.py:40-48](), [clone/cfg.py:69-71]()

## Audio Processing Utilities

The system includes several utilities for audio processing:

1. **Audio Merging**: Combines multiple audio segments with proper timing (for SRT files)
2. **Subtitle Processing**: Extracts timing information from SRT files
3. **Speed Adjustment**: Modifies playback speed of generated audio
4. **Format Conversion**: Converts between different audio formats

Sources: [clone/logic.py:139-197](), [clone/logic.py:221-301](), [app.py:310-318]()

## Summary

The core components of the Clone Voice system work together to provide powerful text-to-speech and speech-to-speech capabilities through a web interface. The system is built around the XTTS v2 model for text-to-speech conversion and the FreeVC24 model for speech-to-speech conversion, with support for custom models.

The asynchronous architecture using queues and worker threads allows the system to handle multiple requests efficiently without blocking the web interface. The system is highly configurable through environment variables and supports both CPU and GPU processing.

Sources: [app.py](), [clone/cfg.py](), [clone/logic.py]()

---

# Page: Voice Processing Pipeline

# Voice Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- app.py
- clone/logic.py
- code_dev.py
- test.py
- tts_cache/cache

</details>



This document details the voice processing pipeline of the Clone Voice system, explaining how text and audio inputs are processed to produce high-quality voice outputs. The system supports two main processing modes: Text-to-Speech (TTS) and Speech-to-Speech (STS) conversion. For information about the web interface that controls this pipeline, see [Web Interface](#2.3).

## Overview

The voice processing pipeline handles the core functionality of transforming inputs (text or speech) into voice outputs that match a target voice. It leverages the XTTS v2 model from Coqui.ai for text-to-speech conversion and the FreeVC24 model for voice conversion.

```mermaid
flowchart TD
    subgraph "Input Layer"
        TextInput["Text Input"] 
        SourceAudio["Source Audio"]
        ReferenceVoice["Reference Voice Sample"]
    end

    subgraph "Processing Layer"
        TTSQueue["TTS Queue (cfg.q)"]
        STSQueue["STS Queue (cfg.q_sts)"]
        TTSThread["TTS Thread (ttsloop)"]
        STSThread["STS Thread (stsloop)"]
        XTTS["XTTS v2 Model"]
        FreeVC["FreeVC24 Model"]
        CustomModel["Custom Model (MYMODEL_OBJS)"]
    end

    subgraph "Output Layer"
        CacheResults["Result Cache (global_tts_result/global_sts_result)"]
        OutputAudio["Output Audio (WAV file)"]
    end

    TextInput --> TTSQueue
    ReferenceVoice --> TTSQueue
    TTSQueue --> TTSThread
    TTSThread --> XTTS
    TTSThread --> CustomModel
    XTTS --> CacheResults
    CustomModel --> CacheResults
    
    SourceAudio --> STSQueue
    ReferenceVoice --> STSQueue
    STSQueue --> STSThread
    STSThread --> FreeVC
    FreeVC --> CacheResults
    
    CacheResults --> OutputAudio
```

Sources: [app.py:41-56](), [app.py:419-445](), [clone/logic.py:42-74](), [clone/logic.py:77-111]()

## Processing Modes

The system offers two primary processing modes that form the core of the voice processing pipeline.

### Text-to-Speech (TTS) Processing

The TTS processing converts text input into speech that mimics a reference voice sample. This is handled by the XTTS v2 model, which is a multilingual, multi-speaker text-to-speech model.

```mermaid
sequenceDiagram
    participant User
    participant API as "Flask API (/tts endpoint)"
    participant Queue as "TTS Queue (cfg.q)"
    participant Thread as "TTS Thread (ttsloop)"
    participant Model as "XTTS v2 Model"
    participant Storage as "TTS Directory"
    
    User->>API: Send text, reference voice, language
    API->>API: Generate filename hash based on inputs
    API->>API: Check if output already exists
    
    alt Output exists
        API->>User: Return existing audio file
    else Output doesn't exist
        API->>Queue: Add TTS task to queue
        Queue->>Thread: Process next task
        Thread->>Model: Generate speech with reference voice
        Model->>Storage: Save output audio file
        Thread->>API: Update result status
        API->>Storage: Check for generated file
        Storage->>API: Return file path
        API->>User: Return generated audio file
    end
```

Sources: [app.py:234-336](), [clone/logic.py:42-74](), [clone/logic.py:115-136]()

### Speech-to-Speech (STS) Processing

The STS processing converts source audio to match the characteristics of a target voice sample. This is handled by the FreeVC24 model, which is designed for voice conversion.

```mermaid
sequenceDiagram
    participant User
    participant API as "Flask API (/sts endpoint)"
    participant Queue as "STS Queue (cfg.q_sts)"
    participant Thread as "STS Thread (stsloop)"
    participant Model as "FreeVC24 Model"
    participant Storage as "TTS Directory"
    
    User->>API: Send source audio, target voice
    API->>Queue: Add STS task to queue
    Queue->>Thread: Process next task
    Thread->>Model: Convert voice using target sample
    Model->>Storage: Save converted audio file
    Thread->>API: Update result status
    API->>Storage: Check for converted file
    Storage->>API: Return file path
    API->>User: Return converted audio file
```

Sources: [app.py:343-380](), [clone/logic.py:77-111]()

## Core Components

The voice processing pipeline consists of several key components that work together to transform inputs into the desired voice outputs.

### Model Initialization

Before processing can begin, the models must be initialized. This is handled during application startup.

```mermaid
flowchart TD
    Start["Application Start"] --> CheckModels["Check for Model Availability"]
    
    CheckModels --> |"Models exist"| InitTTS["Initialize TTS Thread"]
    CheckModels --> |"Models don't exist"| ExitApp["Exit Application"]
    
    InitTTS --> CheckSTS["Check for STS Enablement"]
    CheckSTS --> |"STS Enabled"| InitSTSThread["Initialize STS Thread"]
    CheckSTS --> |"STS Disabled"| SkipSTS["Skip STS Initialization"]
    
    InitSTSThread --> StartWebServer["Start Web Server"]
    SkipSTS --> StartWebServer
```

Sources: [app.py:419-445](), [clone/logic.py:42-74](), [clone/logic.py:77-111]()

### Task Queuing System

Tasks are managed through queue systems to ensure orderly processing and resource allocation.

| Queue | Purpose | Handler Thread | Related Code |
|-------|---------|---------------|--------------|
| `cfg.q` | Text-to-speech tasks | `ttsloop()` | [clone/logic.py:42-74]() |
| `cfg.q_sts` | Speech-to-speech tasks | `stsloop()` | [clone/logic.py:77-111]() |
| `cfg.MYMODEL_QUEUE[name]` | Custom model TTS tasks | `run_tts(name)` | [clone/logic.py:407-451]() |

Sources: [app.py:419-445](), [clone/logic.py:42-74](), [clone/logic.py:77-111](), [clone/logic.py:407-451]()

### Result Management

Results are tracked and cached to avoid redundant processing and enable status checking.

```mermaid
flowchart LR
    subgraph "Result Tracking"
        TTSResult["global_tts_result"]
        STSResult["global_sts_result"]
    end
    
    subgraph "File Storage"
        TTS_DIR["TTS Directory (cfg.TTS_DIR)"]
    end
    
    TTSProcessing["TTS Processing"] --> |"Store result status"| TTSResult
    STSProcessing["STS Processing"] --> |"Store result status"| STSResult
    
    TTSProcessing --> |"Save audio file"| TTS_DIR
    STSProcessing --> |"Save audio file"| TTS_DIR
    
    TTSResult --> |"Check status"| APIResponse["API Response"]
    STSResult --> |"Check status"| APIResponse
    TTS_DIR --> |"Retrieve file"| APIResponse
```

Sources: [app.py:234-336](), [app.py:343-380](), [clone/logic.py:42-74](), [clone/logic.py:77-111]()

## Technical Details

This section provides a deeper look at the key technical aspects of the voice processing pipeline.

### Model Types and Usage

The system uses different models for different voice processing tasks.

| Model Type | Model Name | Purpose | Function | File |
|------------|------------|---------|----------|------|
| Text-to-Speech | XTTS v2 | Convert text to speech | `ttsloop()` | [clone/logic.py:42-74]() |
| Voice Conversion | FreeVC24 | Convert voice to another voice | `stsloop()` | [clone/logic.py:77-111]() |
| Custom Models | User-trained models | Specialized voice cloning | `load_model()`, `run_tts()` | [clone/logic.py:372-451]() |

Sources: [clone/logic.py:42-74](), [clone/logic.py:77-111](), [clone/logic.py:372-451](), [code_dev.py:31-36]()

### TTS Processing Flow

The text-to-speech processing flow involves several steps from input to output.

```mermaid
flowchart TD
    Start["API Request to /tts"] --> ParseInput["Parse Input Parameters (text, voice, language)"]
    ParseInput --> CheckSRT["Check if input is SRT format"]
    
    CheckSRT --> |"Is SRT"| ParseSRT["Parse SRT into text segments"]
    CheckSRT --> |"Not SRT"| SplitLines["Split text into lines"]
    
    ParseSRT --> ProcessSegments["Process each text segment"]
    SplitLines --> ProcessSegments
    
    ProcessSegments --> HashGeneration["Generate MD5 hash of inputs"]
    HashGeneration --> CheckCache["Check if output already exists"]
    
    CheckCache --> |"Exists"| ReturnCached["Return cached output"]
    CheckCache --> |"Doesn't exist"| QueueTask["Queue task for processing"]
    
    QueueTask --> WaitForCompletion["Wait for processing completion"]
    WaitForCompletion --> |"Processing complete"| MergeAudio["Merge audio segments (if multiple)"]
    MergeAudio --> ReturnResult["Return result to user"]
    ReturnCached --> ReturnResult
```

Sources: [app.py:234-336](), [clone/logic.py:115-136](), [clone/logic.py:138-197]()

### STS Processing Flow

The speech-to-speech processing flow converts one voice to another.

```mermaid
flowchart TD
    Start["API Request to /sts"] --> ParseInput["Parse Input Parameters (source audio, target voice)"]
    ParseInput --> QueueTask["Queue STS task for processing"]
    QueueTask --> WaitForCompletion["Wait for processing completion"]
    
    WaitForCompletion --> CheckResult["Check result status"]
    CheckResult --> |"Success"| ReturnFile["Return converted audio file"]
    CheckResult --> |"Error"| ReturnError["Return error message"]
```

Sources: [app.py:343-380](), [clone/logic.py:77-111]()

### Custom Model Integration

The system supports custom trained models for specialized voice cloning.

```mermaid
flowchart TD
    Start["Request with custom model"] --> CheckModel["Check if model is loaded"]
    
    CheckModel --> |"Not loaded"| LoadModel["Load custom model (load_model)"]
    CheckModel --> |"Already loaded"| UseModel["Use existing model"]
    
    LoadModel --> |"Success"| StartThread["Start processing thread (run_tts)"]
    LoadModel --> |"Failure"| ReturnError["Return error message"]
    
    StartThread --> QueueTask["Queue task for processing"]
    UseModel --> QueueTask
    
    QueueTask --> ProcessTask["Process task using custom model"]
    ProcessTask --> SaveResult["Save result and update status"]
```

Sources: [clone/logic.py:372-451](), [app.py:385-407]()

## Technical Implementation Details

### TTS Implementation

The core TTS functionality is implemented in the `ttsloop()` function in [clone/logic.py:42-74](). This function:

1. Initializes the XTTS v2 model
2. Continuously processes tasks from the TTS queue (`cfg.q`)
3. For each task, it:
   - Extracts the text, reference voice, and language
   - Calls the TTS model to convert text to speech
   - Saves the result to the TTS directory
   - Updates the result status in `cfg.global_tts_result`

The actual task creation happens in the `create_tts()` function [clone/logic.py:115-136](), which:
1. Generates a unique filename based on input parameters
2. Checks if the output already exists
3. If not, adds the task to the appropriate queue (main TTS queue or custom model queue)

Sources: [clone/logic.py:42-74](), [clone/logic.py:115-136]()

### STS Implementation

The STS functionality is implemented in the `stsloop()` function in [clone/logic.py:77-111](). This function:

1. Initializes the FreeVC24 model
2. Continuously processes tasks from the STS queue (`cfg.q_sts`)
3. For each task, it:
   - Extracts the source audio and target voice
   - Calls the voice conversion model to convert the voice
   - Saves the result to the TTS directory
   - Updates the result status in `cfg.global_sts_result`

Sources: [clone/logic.py:77-111]()

### Custom Model Management

Custom models are managed through the `load_model()` and `run_tts()` functions [clone/logic.py:372-451](). The system:

1. Checks if the model exists in the `MYMODEL_DIR` directory
2. Loads the model configuration and checkpoint
3. Initializes the model and moves it to GPU if available
4. Starts a processing thread for that model
5. Processes tasks from the model's queue

Sources: [clone/logic.py:372-451]()

## Performance Optimizations

The voice processing pipeline includes several optimizations to improve performance:

1. **Caching**: Generated audio is cached to avoid regenerating the same content [app.py:116-120](), [clone/logic.py:26-37]()
2. **GPU Acceleration**: Models use CUDA acceleration when available [clone/logic.py:366-368](), [code_dev.py:29]()
3. **Task Queuing**: Tasks are queued to manage resource utilization [app.py:419-445]()
4. **Parallel Processing**: Separate threads for TTS and STS processing [app.py:433-444]()

Sources: [app.py:116-120](), [clone/logic.py:26-37](), [clone/logic.py:366-368](), [code_dev.py:29](), [app.py:419-445](), [app.py:433-444]()

## Integration Points

The voice processing pipeline integrates with other system components in several ways:

1. **Web Interface**: API endpoints in `app.py` provide access to the pipeline [app.py:234-336](), [app.py:343-380]()
2. **File System**: Processed audio is saved to the TTS directory for retrieval [clone/logic.py:67-68](), [clone/logic.py:104]()
3. **External API**: Direct API access for programmatic use [app.py:134-231]()

Sources: [app.py:234-336](), [app.py:343-380](), [clone/logic.py:67-68](), [clone/logic.py:104](), [app.py:134-231]()

---

# Page: Web Interface

# Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app.py
- templates/index.html

</details>



This document describes the web interface component of the Clone Voice system, which provides users with a browser-based UI for interacting with the voice cloning functionality. It covers both the frontend implementation and the Flask routes that power the interface. For information about the API endpoints for programmatic integration, see [API Reference](#2.4).

## Overview

The Clone Voice web interface is built with a Flask backend and HTML/JavaScript frontend. It offers two primary operational modes:
- Text-to-Speech (TTS): Convert text to speech using a selected voice sample
- Speech-to-Speech (STS): Convert one voice recording to match the characteristics of another voice

The interface allows users to:
- Upload voice samples
- Record voice directly in the browser
- Select from available voice models
- Configure synthesis parameters
- Generate and play synthesized audio

## Web Interface Architecture

```mermaid
flowchart TD
    User["User Browser"] --> |"HTTP Request"| Flask["Flask Web Server"]
    
    subgraph "Frontend Components"
        HTML["index.html"] --> |"Includes"| JS["JavaScript Functions"]
        JS --> |"Makes AJAX calls to"| Routes["Flask Routes"]
        HTML --> |"Renders"| UIComponents["UI Components"]
    end
    
    subgraph "Backend Components"
        Flask --> |"Routes to"| Routes
        Routes --> |"Processes via"| LogicFunctions["clone.logic Functions"]
        Routes --> |"Uses"| Queue["Task Queues"]
    end
    
    UIComponents --> |"Displays"| TTS_UI["TTS Interface"]
    UIComponents --> |"Displays"| STS_UI["STS Interface"]
    UIComponents --> |"Displays"| VoiceSelector["Voice Selector"]
    UIComponents --> |"Displays"| Recorder["Audio Recorder"]
    
    LogicFunctions --> |"Calls"| TTSLoop["ttsloop()"]
    LogicFunctions --> |"Calls"| STSLoop["stsloop()"]
    LogicFunctions --> |"Uses"| XTTS["XTTS Model"]
    
    Queue --> |"Feeds tasks to"| TTSLoop
    Queue --> |"Feeds tasks to"| STSLoop
```

Sources: [app.py:7-56](), [templates/index.html:126-304]()

## UI Components and Functionality

The web interface is organized into distinct functional areas:

### Mode Selection
Users can toggle between Text-to-Speech and Speech-to-Speech modes using buttons at the top of the interface.

```mermaid
sequenceDiagram
    participant User
    participant UI as "Web Interface"
    participant Server as "Flask Server"
    
    User->>UI: Click "Text -> Speech" button
    UI->>UI: Show TTS interface section
    UI->>UI: Hide STS interface section
    
    User->>UI: Click "Speech -> Speech" button
    UI->>UI: Show STS interface section
    UI->>UI: Hide TTS interface section
    
    User->>UI: Select voice model
    UI->>Server: Request model status (GET /isstart)
    Server->>UI: Return model status
    
    User->>UI: Toggle model on/off
    UI->>Server: Update model status (POST /onoroff)
    Server->>UI: Confirm status change
```

Sources: [templates/index.html:153-158](), [templates/index.html:394-404]()

### Voice Management

The interface provides several ways to manage voice samples:

1. **Voice Selection**: A dropdown list of available voice samples
2. **Voice Upload**: Upload WAV, MP3, or FLAC audio files
3. **Voice Recording**: Record audio directly in the browser
4. **Custom Models**: Select from trained custom voice models

```mermaid
flowchart TD
    VoiceSelect["Voice Selection Dropdown"]
    
    subgraph "Voice Acquisition"
        Upload["Upload Voice File"]
        Record["Record Voice"]
        CustomModel["Custom Voice Model"]
    end
    
    Upload --> |"POST /upload"| ProcessVoice["Process Voice File"]
    Record --> |"Browser MediaRecorder API"| RecordBlob["Audio Blob"]
    RecordBlob --> |"POST /upload"| ProcessVoice
    
    ProcessVoice --> |"Add to"| VoiceList["Available Voices"]
    VoiceList --> VoiceSelect
    CustomModel --> |"Via /isstart"| VoiceSelect
    
    VoiceSelect --> |"Selected for"| TTS["Text-to-Speech"]
    VoiceSelect --> |"Selected for"| STS["Speech-to-Speech"]
```

Sources: [app.py:76-113](), [templates/index.html:204-232](), [templates/index.html:360-568]()

### Text-to-Speech Interface

The TTS interface allows users to:
- Select a voice sample or model
- Choose the target language
- Adjust the speech speed
- Enter text for conversion
- Import SRT subtitle files
- Generate and play the synthesized speech

```mermaid
sequenceDiagram
    participant User
    participant UI as "Web Interface"
    participant Server as "Flask Server"
    participant TTS as "TTS Processing"
    
    User->>UI: Enter text
    User->>UI: Select voice sample
    User->>UI: Select language
    User->>UI: Set speed (0.1-2.0)
    User->>UI: Click "Start generating"
    
    UI->>Server: POST /tts with parameters
    Server->>TTS: Queue TTS task
    Server->>UI: Return acknowledgment
    
    loop Until completion
        UI->>UI: Update progress indicator
    end
    
    TTS->>Server: Process and save audio
    UI->>Server: Check for completion
    Server->>UI: Return audio file path
    UI->>User: Display audio player with result
```

Sources: [app.py:240-336](), [templates/index.html:164-257](), [templates/index.html:587-656]()

### Speech-to-Speech Interface

The STS interface enables:
- Selection of a target voice sample
- Uploading or dragging/dropping source audio
- Converting the source audio to match the target voice characteristics

```mermaid
sequenceDiagram
    participant User
    participant UI as "Web Interface"
    participant Server as "Flask Server"
    participant STS as "STS Processing"
    
    User->>UI: Upload source audio
    User->>UI: Select target voice
    User->>UI: Click "Start generating"
    
    UI->>Server: POST /sts with parameters
    Server->>STS: Queue STS task
    Server->>UI: Return acknowledgment
    
    loop Until completion
        UI->>UI: Update progress indicator
    end
    
    STS->>Server: Process and save audio
    UI->>Server: Check for completion
    Server->>UI: Return audio file path
    UI->>User: Display audio player with result
```

Sources: [app.py:344-380](), [templates/index.html:259-285](), [templates/index.html:659-750]()

## Backend Integration

The web interface connects to the core voice processing system through Flask routes that manage task queues and processing threads.

### Route Implementation

The Flask application exposes multiple routes to handle different aspects of the web interface:

| Route | Method | Purpose |
|-------|--------|---------|
| `/` | GET | Render the main HTML interface |
| `/upload` | POST | Upload and process voice files |
| `/init` | GET | Get available voice samples |
| `/isstart` | GET/POST | Check model initialization status |
| `/apitts` | GET/POST | External API for TTS (programmatic access) |
| `/tts` | GET/POST | Internal route for TTS (from web UI) |
| `/sts` | GET/POST | Process Speech-to-Speech requests |
| `/onoroff` | GET/POST | Start or stop a model |
| `/checkupdate` | GET/POST | Check for software updates |
| `/stsstatus` | GET/POST | Check STS service status |

Sources: [app.py:64-415]()

### Task Management Flow

```mermaid
flowchart TD
    subgraph "Web Interface Routes"
        TTS_Route["/tts Route"]
        STS_Route["/sts Route"]
    end
    
    subgraph "Task Management"
        TTS_Queue["cfg.q_tts Queue"]
        STS_Queue["cfg.q_sts Queue"]
        TTS_Thread["ttsloop Thread"]
        STS_Thread["stsloop Thread"]
        Results["Global Results Dictionaries"]
    end
    
    subgraph "Processing Logic"
        TTS_Logic["create_tts()"]
        STS_Logic["Processing in stsloop()"]
        XTTS_Model["XTTS Model"]
    end
    
    TTS_Route --> |"Creates task"| TTS_Logic
    TTS_Logic --> |"Uses or queues"| TTS_Queue
    TTS_Queue --> |"Processed by"| TTS_Thread
    TTS_Thread --> |"Uses"| XTTS_Model
    TTS_Thread --> |"Stores result in"| Results
    
    STS_Route --> |"Queues task"| STS_Queue
    STS_Queue --> |"Processed by"| STS_Thread
    STS_Thread --> |"Uses"| STS_Logic
    STS_Logic --> |"Uses"| XTTS_Model
    STS_Thread --> |"Stores result in"| Results
    
    Results --> |"Checked by"| TTS_Route
    Results --> |"Checked by"| STS_Route
```

Sources: [app.py:242-336](), [app.py:346-380](), [app.py:432-444]()

## Client-Side JavaScript Features

The web interface includes several JavaScript functions to enhance usability:

### Audio Recording

The interface uses the browser's MediaRecorder API to capture audio directly from the user's microphone:

- `startRecording()`: Begins audio capture using the browser's MediaRecorder
- `stopRecording()`: Halts the recording and prepares the audio for upload
- `uploadRecording()`: Sends the recorded audio to the server

Sources: [templates/index.html:428-508]()

### Dynamic Content Updates

JavaScript functions handle dynamic updates to the interface:

- `init()`: Fetches available voice samples on page load
- `check_start()`: Checks and displays model status
- `toggle()`: Switches between TTS and STS interfaces
- `set_voice()`: Handles voice selection changes
- `update_status()`: Controls model start/stop status

Sources: [templates/index.html:366-391](), [templates/index.html:572-818]()

### File Handling

The interface supports various file operations:

- `uploadFromLocal()`: Uploads a voice file from the local system
- `uploadsrt()`: Imports SRT subtitle files for TTS
- `handleFileUpload()`: Processes drag-and-drop file uploads for STS

Sources: [templates/index.html:510-568](), [templates/index.html:659-750]()

## Initialization and Startup Process

The web interface is initialized when the Flask application starts:

```mermaid
sequenceDiagram
    participant App as "app.py main"
    participant Config as "clone.cfg"
    participant Logic as "clone.logic"
    participant TTS as "TTS Thread"
    participant STS as "STS Thread"
    participant Web as "Web Browser"
    
    App->>Config: Load configuration
    App->>Logic: updatecache()
    
    App->>App: Check if text model exists
    
    alt Text model exists
        App->>TTS: Start ttsloop() thread
    else Text model missing
        App->>App: Display error and exit
    end
    
    App->>App: Check if ENABLE_STS=1 and voice model exists
    
    alt STS enabled and voice model exists
        App->>STS: Start stsloop() thread
    end
    
    App->>Logic: Start checkupdate() thread
    App->>Logic: Start openweb() thread
    App->>App: Start Waitress server on configured host:port
    Logic->>Web: Open browser to web interface
```

Sources: [app.py:420-459]()

## Environment Configuration

The web interface behavior can be configured through environment variables:

| Variable | Default | Purpose |
|----------|---------|---------|
| `WEB_ADDRESS` | `127.0.0.1:9988` | Host and port for the web server |
| `ENABLE_STS` | `0` | Enable/disable Speech-to-Speech functionality |

Sources: [app.py:25-26]()

## Security Considerations

The web interface is primarily designed for local use:
- No authentication mechanism is implemented
- File uploads are accepted without size restrictions
- The system trusts client input for file handling

For production or internet-facing deployments, additional security measures would be necessary.

Sources: [app.py:76-113](), [app.py:344-380]()

## Integration Points with Other Components

The web interface integrates with other system components through:

1. **Task Queues** (`cfg.q_tts` and `cfg.q_sts`): Routes place tasks in these queues for processing
2. **Result Dictionaries** (`cfg.global_tts_result` and `cfg.global_sts_result`): Store processing results
3. **Configuration** (`clone.cfg`): Provides system paths and configuration values
4. **Logic Functions** (`clone.logic`): Contains the core processing functions

Sources: [app.py:16-17](), [app.py:242-336](), [app.py:346-380]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app.py
- appdingzhi.py
- change.md
- images/mp.jpg
- models/faster/models--Systran--faster-whisper-medium/refs/main
- models/faster/models--Systran--faster-whisper-medium/snapshots/ebe41f70d5b6dfa9166e2c581c45c9c0cfc57b66/config.json
- testapi.py

</details>



This document provides a comprehensive reference for the Clone Voice API, which allows programmatic access to the voice cloning system's text-to-speech (TTS) and speech-to-speech (STS) capabilities. For information about the web interface, see [Web Interface](#2.3), and for details about the voice processing pipeline, see [Voice Processing Pipeline](#2.2).

## API Overview

The Clone Voice system exposes several HTTP endpoints that enable developers to interact with the voice cloning capabilities. The API is implemented as a Flask application that handles various types of requests.

### API Endpoints Structure

```mermaid
graph TD
    subgraph "External API Endpoints"
        apitts["/apitts"] --> |"External TTS"| TTS_Process
    end

    subgraph "Core Functionality Endpoints"
        tts["/tts"] --> |"Web UI TTS"| TTS_Process
        sts["/sts"] --> |"Web UI STS"| STS_Process
        upload["/upload"] --> |"Upload voice samples"| FileManagement
    end

    subgraph "System Management Endpoints"
        init["/init"] --> |"List available voices"| FileManagement
        isstart["/isstart"] --> |"Check running models"| ModelManagement
        onoroff["/onoroff"] --> |"Start/stop models"| ModelManagement
        checkupdate["/checkupdate"] --> |"Check for updates"| SystemInfo
        stsstatus["/stsstatus"] --> |"Check STS status"| SystemInfo
    end

    subgraph "Processing"
        TTS_Process --> |"Creates TTS tasks"| TTS_Queue["global_tts_result"]
        STS_Process --> |"Creates STS tasks"| STS_Queue["global_sts_result"]
    end

    subgraph "Backend Components"
        TTS_Queue --> WorkerThreads
        STS_Queue --> WorkerThreads
        FileManagement --> FileSystem
        ModelManagement --> XTTS["XTTS v2 Model"]
        WorkerThreads --> XTTS
    end

    FileSystem --> |"Read/Write"| VoiceDir["Voice Samples (VOICE_DIR)"]
    FileSystem --> |"Read/Write"| TTSDir["TTS Output (TTS_DIR)"]
    FileSystem --> |"Read/Write"| TmpDir["Temporary Files (TMP_DIR)"]
```

Sources: [app.py:7-41](), [app.py:59-415]()

### API Request Flow

```mermaid
sequenceDiagram
    participant Client
    participant API as "Flask API Endpoints"
    participant Queue as "Task Queue"
    participant Worker as "Worker Thread"
    participant XTTS as "XTTS Model"
    participant FileSystem

    Client->>API: Send request (POST /tts, /sts, /apitts)
    API->>Queue: Add task to queue
    API->>Client: Return acknowledgment (taskID)
    
    Worker->>Queue: Poll for next task
    Queue-->>Worker: Return task details
    
    Worker->>XTTS: Process with XTTS model
    XTTS->>FileSystem: Save output audio
    Worker->>API: Update task status
    
    Client->>API: Poll for completion
    API-->>Client: Return task status
    
    Client->>API: Get result
    API-->>FileSystem: Retrieve audio file
    API-->>Client: Return result (audio file path/URL)
```

Sources: [app.py:134-231](), [app.py:240-336](), [app.py:344-380]()

## API Endpoints

### Text-to-Speech Endpoints

#### `/apitts` (External TTS API)

Converts text to speech using a specified voice sample.

- **Method**: POST
- **Parameters**:

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `text` | string | Yes | Text to convert to speech |
| `language` | string | Yes | Language code (e.g., "zh-cn", "en", "ja") |
| `voice` | string | No | Name of existing voice sample file (if omitted, audio file must be provided) |
| `audio` | file | No | Audio file to use as voice sample (if `voice` is omitted) |
| `model` | string | No | Custom model name to use |

- **Response**: JSON object with:

| Field | Type | Description |
|-------|------|-------------|
| `code` | integer | Status code (0 for success, non-zero for error) |
| `filename` | string | Absolute path to the generated audio file (if successful) |
| `name` | string | Filename of the generated audio file (if successful) |
| `url` | string | URL to access the generated audio file (if successful) |
| `msg` | string | Error message (if error) |

- **Example Request**:
```
POST /apitts
Content-Type: multipart/form-data

{
  "text": "Hello, this is a test",
  "language": "en",
  "voice": "sample.wav"
}
```

- **Example Response**:
```json
{
  "code": 0,
  "filename": "/path/to/static/ttslist/a1b2c3d4.wav",
  "name": "a1b2c3d4.wav",
  "url": "http://127.0.0.1:9988/static/ttslist/a1b2c3d4.wav"
}
```

Sources: [app.py:134-231]()

#### `/tts` (Web UI TTS)

Converts text to speech, with support for SRT files and multi-line text.

- **Method**: POST
- **Parameters**:

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `text` | string | Yes | Text or SRT content to convert to speech |
| `voice` | string | Yes | Path to voice sample file |
| `language` | string | Yes | Language code |
| `speed` | float | No | Playback speed (default: 1.0) |
| `model` | string | No | Custom model name to use |

- **Response**: JSON object with:

| Field | Type | Description |
|-------|------|-------------|
| `code` | integer | Status code (0 for success, non-zero for error) |
| `filename` | string | Absolute path to the generated audio file (if successful) |
| `name` | string | Filename of the generated audio file (if successful) |
| `msg` | string | Additional information or error message |

Sources: [app.py:240-336]()

### Speech-to-Speech Endpoints

#### `/sts` (Speech-to-Speech)

Converts one voice to another using speech-to-speech technology.

- **Method**: POST
- **Parameters**:

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `voice` | string | Yes | Target voice file to clone to |
| `name` | string | Yes | Source audio filename |

- **Response**: JSON object with:

| Field | Type | Description |
|-------|------|-------------|
| `code` | integer | Status code (0 for success, non-zero for error) |
| `filename` | string | Absolute path to the converted audio file (if successful) |
| `name` | string | Filename of the converted audio file (if successful) |
| `msg` | string | Error message (if error) |

Sources: [app.py:344-380]()

### File Management Endpoints

#### `/upload` (Upload Voice Sample)

Uploads a voice sample file to the server.

- **Method**: POST
- **Parameters**:

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `audio` | file | Yes | Audio file (.wav, .mp3, or .flac) |
| `save_dir` | string | No | Directory to save the file (defaults to VOICE_DIR) |

- **Response**: JSON object with:

| Field | Type | Description |
|-------|------|-------------|
| `code` | integer | Status code (0 for success, non-zero for error) |
| `msg` | string | Status message |
| `data` | string | Filename of the uploaded file (if successful) |

Sources: [app.py:77-113]()

#### `/init` (List Available Voices)

Retrieves a list of available voice samples.

- **Method**: GET
- **Parameters**: None
- **Response**: JSON array of voice sample filenames

Sources: [app.py:117-125]()

### System Management Endpoints

#### `/isstart` (Check Running Models)

Checks which models are currently running.

- **Method**: GET or POST
- **Parameters**: None
- **Response**: JSON object with model status information

Sources: [app.py:129-131]()

#### `/onoroff` (Start/Stop Model)

Starts or stops a specific model.

- **Method**: POST
- **Parameters**:

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `name` | string | Yes | Name of the model |
| `status_new` | string | Yes | "on" to start, "off" to stop |

- **Response**: JSON object with:

| Field | Type | Description |
|-------|------|-------------|
| `code` | integer | Status code (0 for success, non-zero for error) |
| `msg` | string | Status message |

Sources: [app.py:386-407]()

#### `/checkupdate` (Check for Updates)

Checks if updates are available.

- **Method**: GET or POST
- **Parameters**: None
- **Response**: JSON object with update information

Sources: [app.py:409-411]()

#### `/stsstatus` (Check STS Status)

Checks if the speech-to-speech functionality is running.

- **Method**: GET or POST
- **Parameters**: None
- **Response**: JSON object with STS status

Sources: [app.py:413-415]()

## API Implementation Details

### Processing Flow

```mermaid
flowchart TD
    subgraph "Request Processing"
        Request["API Request"] -->|"parse parameters"| Validation["Validate Parameters"]
        Validation -->|"valid"| HashComputation["Compute MD5 Hash of Parameters"]
        Validation -->|"invalid"| ErrorResponse["Return Error Response"]
        HashComputation --> CacheCheck["Check Cache for Existing Result"]
        CacheCheck -->|"exists"| ReturnCached["Return Cached Result"]
        CacheCheck -->|"not exists"| QueueTask["Queue Task for Processing"]
    end

    subgraph "Task Processing"
        QueueTask --> WorkerThread["Worker Thread (ttsloop/stsloop)"]
        WorkerThread --> ModelInference["XTTS Model Inference"]
        ModelInference --> SaveResult["Save Result to Filesystem"]
        SaveResult --> UpdateStatus["Update Task Status"]
    end

    subgraph "Result Retrieval"
        Client["Client"] -->|"poll"| StatusCheck["Check Task Status"]
        StatusCheck -->|"complete"| ResultRetrieval["Get Result Path/URL"]
        StatusCheck -->|"in progress"| Wait["Wait and Poll Again"]
        ResultRetrieval --> ReturnResult["Return Result to Client"]
    end
```

Sources: [app.py:134-231](), [app.py:240-336](), [app.py:344-380]()

### Key Components

#### Global Task Queues

The system uses global queues to manage TTS and STS tasks:

- `cfg.global_tts_result`: Dictionary storing TTS task results
- `cfg.global_sts_result`: Dictionary storing STS task results
- `cfg.q_sts`: Queue for STS processing tasks

Sources: [app.py:16](), [app.py:135-231](), [app.py:344-380]()

#### Worker Threads

Background threads process the queued tasks:

- `ttsloop`: Thread function for processing TTS tasks
- `stsloop`: Thread function for processing STS tasks

These threads are started at application initialization.

Sources: [app.py:17](), [app.py:420-456]()

## Error Handling

The API uses a consistent error response format across all endpoints:

```json
{
  "code": 1,
  "msg": "Error description"
}
```

Common error codes include:

| Code | Description |
|------|-------------|
| 0 | Success |
| 1 | General error or validation failure |
| 2 | File processing error |
| 3 | Empty text input |
| 4 | Missing required parameters |
| 5 | Timeout error |
| 6 | File not found |
| 7 | Exception during processing |

Sources: [app.py:134-231](), [app.py:240-336](), [app.py:344-380]()

## Usage Examples

### External TTS API Example

```python
import requests

# Basic TTS with existing voice sample
response = requests.post(
    "http://127.0.0.1:9988/apitts",
    data={
        "text": "Hello, this is a test speech synthesis",
        "language": "en",
        "voice": "sample.wav"
    }
)

# TTS with uploaded voice sample
with open("my_voice.wav", "rb") as f:
    response = requests.post(
        "http://127.0.0.1:9988/apitts",
        data={
            "text": "Hello, this is a test speech synthesis",
            "language": "en"
        },
        files={"audio": f}
    )

# Get the result
result = response.json()
if result["code"] == 0:
    print(f"Audio generated successfully: {result['url']}")
else:
    print(f"Error: {result['msg']}")
```

Sources: [testapi.py:4-7]()

### Speech-to-Speech Example

```python
import requests

# First upload a source audio file
with open("source_audio.wav", "rb") as f:
    upload_response = requests.post(
        "http://127.0.0.1:9988/upload",
        files={"audio": f}
    )

source_filename = upload_response.json()["data"]

# Then convert it to target voice
response = requests.post(
    "http://127.0.0.1:9988/sts",
    data={
        "voice": "target_voice.wav",
        "name": source_filename
    }
)

# Get the result
result = response.json()
if result["code"] == 0:
    print(f"Voice conversion successful: {result['filename']}")
else:
    print(f"Error: {result['msg']}")
```

Sources: [app.py:344-380]()

## API Configuration

The API behavior can be modified through environment variables:

| Variable | Description | Default |
|----------|-------------|---------|
| `WEB_ADDRESS` | Host and port for the web server | 127.0.0.1:9988 |
| `ENABLE_STS` | Enable speech-to-speech functionality (0 or 1) | 0 |

Sources: [app.py:21-26]()

## Limitations and Considerations

1. **Response Time**: TTS and STS operations are computationally intensive and may take time to complete. The API uses a polling mechanism where clients need to check for task completion.

2. **Resource Usage**: Running multiple concurrent requests can consume significant system resources, especially GPU memory.

3. **File Management**: The API generates files on the server's filesystem. Periodic cleanup may be necessary to prevent disk space issues.

4. **Language Support**: The system supports multiple languages, but performance may vary based on the language and the voice sample used.

Sources: [app.py:184-231](), [app.py:362-379]()

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE
- README.md
- README_EN.md
- templates/index.html

</details>



This document provides comprehensive instructions for using the Clone Voice system. It covers both text-to-speech conversion and voice cloning functionality through the web interface. For installation instructions, please refer to [Installation & Setup](#1.1).

## System Overview

The Clone Voice tool provides a web-based interface for interacting with the XTTS v2 model. The system offers two primary functions:

1. **Text-to-Speech (TTS)**: Convert written text to spoken audio using a selected voice
2. **Speech-to-Speech (STS)**: Clone a voice by transforming one audio file to use the characteristics of another voice

### User Workflow Diagram

```mermaid
flowchart TD
    Start["Web Interface (http://127.0.0.1:9988)"]
    ChooseMode["Select Mode via Toggle Buttons"]
    
    subgraph "Text-to-Speech Process"
        TTS_Model["Select TTS Model"]
        TTS_Voice["Select/Record Voice Sample"]
        TTS_Lang["Choose Language"]
        TTS_Speed["Set Speed (0.1-2.0)"]
        TTS_Input["Input Text/Import SRT"]
        TTS_Generate["Click 'Start generating'"]
    end
    
    subgraph "Speech-to-Speech Process"
        STS_Voice["Select Target Voice"]
        STS_Upload["Upload Source Audio"]
        STS_Generate["Click 'Start generating'"]
    end
    
    Result["Play/Download Generated Audio"]
    
    Start --> ChooseMode
    ChooseMode -->|"Text->Speech"| TTS_Model
    ChooseMode -->|"Speech->Speech"| STS_Voice
    
    TTS_Model --> TTS_Voice
    TTS_Voice --> TTS_Lang
    TTS_Lang --> TTS_Speed
    TTS_Speed --> TTS_Input
    TTS_Input --> TTS_Generate
    
    STS_Voice --> STS_Upload
    STS_Upload --> STS_Generate
    
    TTS_Generate --> Result
    STS_Generate --> Result
```

Sources: README.md, templates/index.html

## Text-to-Speech Usage

The Text-to-Speech functionality allows you to generate spoken audio from written text using a selected voice model.

### Step-by-step Instructions

1. In the web interface, click the **"Text ->Speech"** button at the top
2. Select a model from the "Model:" dropdown
   - Choose "Default" for the standard model
   - Custom models will be listed if available (must be enabled first)
3. Select a voice sample using one of these methods:
   - Choose from existing voices in the dropdown
   - Upload a voice sample by clicking "From Local Upload"
   - Record your own voice using the recording controls
4. Choose the language of your input text from the dropdown
5. Set the speech speed (between 0.1-2.0, with 1.0 being normal speed)
6. Enter the text you want to convert in the text box or import an SRT subtitle file
7. Click "Start generating immediately" to begin conversion
8. Once processing completes, the generated audio will appear at the bottom for playback

### Voice Recording

To record a voice sample directly in the browser:

1. Click the "Start recording" button to begin capturing audio
2. Speak clearly for 5-20 seconds (recording automatically stops after 20 seconds)
3. Click "Stop recording" when finished
4. Review your recording by playing it back
5. Click "Use this recording" to add it to your voice options

For optimal results:
- Record in a quiet environment with minimal background noise
- Speak clearly and at a consistent volume
- Aim for 5-20 seconds of continuous speech
- Use high-quality microphone if available

```mermaid
sequenceDiagram
    participant User
    participant UI as "Web Interface"
    participant API as "Flask API"
    participant Processor as "TTS Processor"
    participant Model as "XTTS Model"
    
    User->>UI: Select TTS mode
    User->>UI: Input text
    User->>UI: Select voice/language/speed
    User->>UI: Click "Start generating"
    
    UI->>API: POST to /tts endpoint
    API->>Processor: Process TTS request
    Processor->>Model: Generate speech with parameters
    Model->>API: Return processed audio
    API->>UI: Return audio file path
    UI->>User: Display audio player
```

Sources: README.md, templates/index.html(lines 154-258, 293-299)

## Voice-to-Voice Conversion (Voice Cloning)

The Speech-to-Speech functionality allows you to transform a source audio file to use the characteristics of a target voice.

### Step-by-step Instructions

1. In the web interface, click the **"Speech ->Speech"** button at the top
2. Select the target voice you want to clone from the dropdown menu
3. Upload a source audio file using one of these methods:
   - Drag and drop an audio file onto the upload area
   - Click on the upload area to browse and select a file
4. Click "Start generating immediately" to begin the voice conversion
5. Once processing completes, the generated audio will appear at the bottom for playback

### Source Audio Requirements

For best cloning results:
- Use clear audio with minimal background noise or music
- Use WAV, MP3, or FLAC format audio files
- Optimal duration for source material is 30-120 seconds
- Ensure the audio contains clear, distinct vocal characteristics

```mermaid
sequenceDiagram
    participant User
    participant UI as "Web Interface"
    participant Upload as "Upload Endpoint"
    participant API as "Flask API"
    participant Processor as "STS Processor"
    participant Model as "XTTS Model"
    
    User->>UI: Select STS mode
    User->>UI: Upload source audio
    UI->>Upload: POST to /upload endpoint
    Upload->>UI: Confirm upload success
    
    User->>UI: Select target voice
    User->>UI: Click "Start generating"
    
    UI->>API: POST to /sts endpoint
    API->>Processor: Process STS request
    Processor->>Model: Convert voice
    Model->>API: Return processed audio
    API->>UI: Return audio file path
    UI->>User: Display audio player
```

Sources: README.md, templates/index.html(lines 156-157, 259-285, 293-299)

## Model Management

The Clone Voice system supports both the default model and custom models. Models can be enabled or disabled as needed through the interface.

### Model Controls

Models are managed through the buttons at the top of the interface:

1. **Default model**: Always available and enabled
2. **Custom models**: Can be toggled on/off by clicking the corresponding model button

Each model button displays the current status:
- "Running" indicates the model is enabled and ready for use
- "Stopped" indicates the model is disabled

### Using Custom Models

To use a specific model for text-to-speech:

1. Ensure the model is enabled (shows "Running" status)
2. Select the model from the "Model:" dropdown
3. When using a custom model, the voice selection dropdown will be disabled as the model uses its built-in voice characteristics
4. Proceed with the text-to-speech process as normal

Sources: templates/index.html(lines 160-163, 169-172, 376-391)

## Language Support

The system supports 16 languages for text-to-speech conversion:

| Language | Code |
|----------|------|
| Chinese | zh-cn |
| English | en |
| Japanese | ja |
| Korean | ko |
| Spanish | es |
| German | de |
| French | fr |
| Italian | it |
| Turkish | tr |
| Russian | ru |
| Portuguese | pt |
| Polish | pl |
| Dutch | nl |
| Arabic | ar |
| Hungarian | hu |
| Czech | cs |

To select a language, use the "Language:" dropdown in the Text-to-Speech mode interface.

Sources: README.md(lines 12), templates/index.html(lines 174-193)

## System Architecture

The following diagram illustrates how requests flow through the system when using the web interface:

```mermaid
flowchart TD
    WebUI["Web Interface
    (templates/index.html)"]
    FlaskApp["Flask Application
    (app.py)"]
    
    TTS_API["TTS API Endpoint
    (/tts)"]
    STS_API["STS API Endpoint
    (/sts)"]
    
    Upload["Upload Endpoint
    (/upload)"]
    
    XTTSv2["XTTS v2 Model"]
    TTS_Processor["TTS Processor"]
    STS_Processor["STS Processor"]
    
    FileStorage["File Storage
    (/static/ttslist/)"]
    
    WebUI -->|"POST request"| TTS_API
    WebUI -->|"POST request"| STS_API
    WebUI -->|"POST file"| Upload
    
    TTS_API --> TTS_Processor
    STS_API --> STS_Processor
    
    TTS_Processor --> XTTSv2
    STS_Processor --> XTTSv2
    
    XTTSv2 --> FileStorage
    FileStorage -->|"File path"| FlaskApp
    FlaskApp -->|"JSON response"| WebUI
```

Sources: README.md, templates/index.html

## Performance Considerations

### CUDA Acceleration

If your system has an NVIDIA GPU with proper CUDA configuration, the application will automatically use GPU acceleration for faster processing. This significantly improves processing speed, especially for longer texts or complex voice transformations.

To verify CUDA is properly configured:
1. Run `nvcc --version` in a command prompt to check CUDA version
2. Run `nvidia-smi` to verify your GPU is properly detected

### Processing Time Factors

Several factors affect processing time:
- Text length (for TTS) or audio length (for STS)
- Voice complexity and quality
- Hardware capabilities (GPU vs CPU)
- Selected model
- Network speed (for first-time model loading)

During processing, a timer displays the elapsed time to indicate progress.

Sources: README.md(lines 57, 149-162), README_EN.md(lines 56, 100-112)

## Troubleshooting

Common issues and solutions:

| Issue | Solution |
|-------|----------|
| Model not loading | Ensure model files are correctly placed in the `tts` directory with all three folders present |
| "Text length exceeds character limit" error | Break longer sentences into shorter ones separated by periods, or modify the limits in `clone/character.json` |
| Speech-to-Speech not working | Check if STS is enabled in the `.env` file with `ENABLE_STS=1` |
| Slow processing | Verify CUDA is properly configured for GPU acceleration |
| Poor voice quality | Use clearer voice samples with minimal background noise |
| Symbol not found error (__svml_cosf8_ha) | Download the required DLL file as described in the README |

For more detailed configuration options, see [Configuration](#4).

Sources: README.md(lines 110-146), README_EN.md(lines 116-139)

## File Organization

Generated files and user uploads are organized in the following directories:

- **Voice samples**: Stored in `/static/voicelist/`
- **Generated TTS outputs**: Stored in `/static/ttslist/`
- **Temporary files**: Stored in `/static/tmp/`
- **Model files**: Stored in the `tts` directory

Sources: templates/index.html(lines 414, 636, 722)

---

# Page: Text-to-Speech

# Text-to-Speech

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE
- README.md
- README_EN.md
- templates/index.html

</details>



The Text-to-Speech (TTS) functionality in Clone Voice allows users to convert written text into natural-sounding speech using a selected voice sample. Unlike Speech-to-Speech functionality (covered in [Voice Cloning](#3.2)), which transforms existing audio from one voice to another, TTS starts with textual input and synthesizes speech that mimics the characteristics of a chosen voice.

This page covers the user workflow, system architecture, and technical implementation of the TTS feature within the Clone Voice system.

## User Workflow

The typical workflow for using the Text-to-Speech feature involves these steps:

```mermaid
sequenceDiagram
    actor "User"
    participant "WebUI" as "Web Interface"
    participant "TTS_Route" as "/tts Flask Route"
    participant "TTSProcessor" as "XTTS v2 Processor"
    participant "Audio" as "Audio Output"
    
    "User"->>+"WebUI": Select "Text->Speech" mode
    "User"->>+"WebUI": Enter text or import SRT file
    "User"->>+"WebUI": Select voice sample
    Note over "User","WebUI": Record new voice, upload file, or select existing
    "User"->>+"WebUI": Select language & adjust speed
    "User"->>+"WebUI": Click "Start generating"
    "WebUI"->>+"TTS_Route": Send AJAX request to /tts endpoint
    "TTS_Route"->>+"TTSProcessor": Process text with selected parameters
    "TTSProcessor"->>-"Audio": Generate speech audio file
    "Audio"->>-"TTS_Route": Return audio file path
    "TTS_Route"->>-"WebUI": Return response with file path
    "WebUI"->>-"User": Display audio player with generated speech
```

Detailed steps:
1. Select the "Text->Speech" button in the interface
2. Enter text to convert or import an SRT subtitle file
3. Select a voice sample through one of these methods:
   - Choose from existing samples in the dropdown
   - Upload an audio file (WAV, MP3, FLAC formats supported)
   - Record your voice through the browser (5-20 seconds recommended)
4. Select the language of the input text
5. Adjust the speech speed (0.1-2.0, with 1.0 being normal speed)
6. Click "Start generating" and wait for processing to complete
7. Play the generated audio or download it for later use

Sources: [templates/index.html:153-158](), [templates/index.html:164-258](), [templates/index.html:587-656]()

## System Architecture

The TTS functionality in Clone Voice is implemented through several interconnected components:

```mermaid
graph TD
    "webui"["Web Interface\nindex.html"]
    "tts_endpoint"["/tts Endpoint\napp.py"]
    "tts_queue"["TTS Task Queue\nclone/cfg.py"]
    "tts_processor"["TTS Processing Logic\nclone/logic.py"]
    "xtts_model"["XTTS v2 Model\nTTS/xtts"]
    "model_cache"["TTS Model Cache\ntts_cache directory"]
    "audio_storage"["Generated Audio Storage\nstatic/ttslist/"]
    "voice_samples"["Voice Samples\nstatic/voicelist/"]
    
    "webui" -->|"AJAX POST with\ntext, voice, language, speed"| "tts_endpoint"
    "tts_endpoint" -->|"Add task to queue"| "tts_queue"
    "tts_queue" -->|"Process next task"| "tts_processor"
    "tts_processor" -->|"Load and use model"| "xtts_model"
    "xtts_model" -->|"Load model data"| "model_cache"
    "voice_samples" -->|"Provide reference voice"| "xtts_model"
    "xtts_model" -->|"Generate audio file"| "audio_storage"
    "audio_storage" -->|"Serve audio file"| "webui"
```

Key components:
- **Web Interface**: HTML/JS frontend for collecting user inputs and parameters
- **TTS Endpoint**: Flask route that receives and validates TTS requests
- **Task Queue**: Manages processing requests in an orderly fashion
- **TTS Processing Logic**: Core logic that handles text preparation and model interaction
- **XTTS v2 Model**: The neural model that performs the actual speech synthesis
- **Model Cache**: Local storage for downloaded model files
- **Audio Storage**: Directory where generated audio files are saved
- **Voice Samples**: Directory containing reference voice samples

Sources: [templates/index.html:587-656](), [README.md:140-164]()

## Configuration Options

The TTS system offers several configuration options to customize the output:

| Option | Description | Values | Code Reference |
|--------|-------------|--------|----------------|
| Language | The language of the input text | zh-cn, en, ja, ko, es, de, fr, it, tr, ru, pt, pl, nl, ar, hu, cs | [templates/index.html:176-192]() |
| Speed | Speech rate multiplier | 0.1 to 2.0 (1.0 is normal) | [templates/index.html:197-202]() |
| Voice Sample | Reference voice to mimic | Any uploaded or recorded audio | [templates/index.html:205-223]() |
| Model | TTS model to use | Default or custom models | [templates/index.html:168-172]() |

### Character Limits

The system has built-in limits for text length per sentence:
- Chinese: approximately 182 characters per sentence
- Other languages: approximately 82 characters per sentence

This limitation is documented in the README under common issues, and users are advised to break longer sentences using periods.

Sources: [templates/index.html:164-258](), [README.md:140-142]()

## Technical Implementation

The TTS functionality is implemented through several key files and processing steps:

```mermaid
graph TD
    "client_js"["Client JavaScript\nstart() function"]
    "flask_route"["/tts Endpoint\napp.py"]
    "tts_logic"["TTS Logic\nclone/logic.py"]
    "text_processing"["Text Processing\nSplit into chunks"]
    "xtts_wrapper"["XTTS Model Wrapper\nCoqui TTS API"]
    "audio_processing"["Audio Processing\nOutput generation"]
    
    "client_js" -->|"$.post('/tts', params)"| "flask_route"
    "flask_route" -->|"Call processing function"| "tts_logic"
    "tts_logic" -->|"Prepare text"| "text_processing"
    "text_processing" -->|"Pass to model"| "xtts_wrapper"
    "xtts_wrapper" -->|"Generate raw audio"| "audio_processing"
    "audio_processing" -->|"Return file path"| "flask_route"
    "flask_route" -->|"Return JSON response"| "client_js"
```

### Client-Side Processing

The front-end handling of TTS requests is managed through JavaScript in the `index.html` template:

1. The user fills in the form with text and parameters (language, speed, voice)
2. The `start()` function is triggered when the user clicks "Start generating"
3. An AJAX POST request is sent to the `/tts` endpoint with the parameters
4. The client displays a progress indicator while waiting for the response
5. When the response is received, an audio player is displayed with the generated speech

Sources: [templates/index.html:587-656]()

### Server-Side Processing

The back-end processing is handled by Flask routes and supporting logic:

1. The `/tts` route receives the request and validates the inputs
2. The request is added to a task queue to manage processing load
3. The TTS logic processes the text, splitting it into manageable chunks based on language limits
4. The XTTS v2 model generates speech using the characteristics of the selected voice
5. The generated audio is saved to the `static/ttslist/` directory
6. A response containing the path to the audio file is returned to the client

Sources: [README.md:52-56]()

## Performance Considerations

### GPU vs CPU Processing

The TTS system automatically detects and uses CUDA acceleration when a compatible NVIDIA GPU is available. Without GPU acceleration, the system falls back to CPU processing, which works but is considerably slower.

For optimal GPU performance:
- Install CUDA Toolkit 11.8
- Install compatible cudnn library 
- Use GPU-specific PyTorch installation

Sources: [README.md:150-162](), [README_EN.md:100-112]()

### Optimization Tips

- **Voice Sample Quality**: Use 5-20 second samples with clear pronunciation and minimal background noise
- **Text Segmentation**: Break long texts into shorter sentences separated by periods to avoid hitting character limits
- **Cold Start**: Allow time for the system to load models on first use (can take a few minutes)
- **Memory Management**: Close other memory-intensive applications when processing large texts

## Troubleshooting

Common issues when using the TTS functionality:

1. **Character Limit Error**: "The text length exceeds the character limit of 182/82 for language"
   - **Solution**: Break longer sentences using periods instead of relying on commas

2. **Slow Processing**: Long processing times for text conversion
   - **Solution**: Enable GPU acceleration if available or reduce the text size

3. **Model Not Started**: "The model has not been launched yet"
   - **Solution**: Start the model by clicking its button in the model list

4. **Unclear Output**: Poor quality in generated speech
   - **Solution**: Use better quality voice samples with clear pronunciation and no background noise

Sources: [README.md:110-146](), [README_EN.md:134-136]()

## Language Support

The system supports 16 languages for text-to-speech conversion:

- Chinese (zh-cn)
- English (en)
- Japanese (ja)
- Korean (ko)
- Spanish (es)
- German (de)
- French (fr)
- Italian (it)
- Turkish (tr)
- Russian (ru)
- Portuguese (pt)
- Polish (pl)
- Dutch (nl)
- Arabic (ar)
- Hungarian (hu)
- Czech (cs)

The quality of speech synthesis may vary between languages, with English generally producing the best results.

Sources: [README.md:12](), [templates/index.html:176-192]()

---

# Page: Voice Cloning

# Voice Cloning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE
- README.md
- README_EN.md
- static/voicelist/cn-XiaoyiNeural.wav
- static/voicelist/cn-YunxiaNeural.wav
- static/voicelist/cn-nan.wav
- static/voicelist/cn-sx.wav
- static/voicelist/en-AriaNeural.wav
- static/voicelist/en-ClaraNeural.wav
- static/voicelist/en-GuyNeural.wav
- static/voicelist/en-MichelleNeural.wav
- templates/index.html

</details>



This page documents the voice cloning (speech-to-speech) functionality of the Clone Voice system. Voice cloning allows you to transform an existing audio file to sound as if it were spoken by a different person, whose voice characteristics are captured from a short sample recording.

For information about converting text to a specific voice, see [Text-to-Speech](#3.1).

## Voice Cloning Process Overview

The Clone Voice system implements voice cloning through a Speech-to-Speech (STS) conversion process powered by the XTTS v2 model from Coqui.ai. The process involves two main components:

1. **Voice Analysis**: The system extracts the unique vocal characteristics from a target voice sample
2. **Voice Transformation**: These characteristics are applied to transform any source audio to match the target voice

```mermaid
flowchart LR
    subgraph "Voice Cloning Process"
        A["Source Audio File"] --> B["XTTS v2 Model"]
        C["Target Voice Sample"] --> B
        B --> D["Converted Audio"]
    end
```

Sources: README.md:7-9, README_EN.md:8-10

## Input Requirements

For optimal voice cloning results, adhere to these requirements:

| Input Type | Requirements |
|------------|--------------|
| Target Voice Sample | 5-20 seconds of clear speech |
| | Clear pronunciation without background noise |
| | WAV, MP3, or FLAC format |
| Source Audio | Any WAV, MP3, or FLAC file to be converted |
| | Clear speech for best results |

Note that the system automatically converts uploaded files to the required format for internal processing.

Sources: README.md:11-15, README_EN.md:12-16

## User Interface for Voice Cloning

The web interface provides an intuitive workflow for voice cloning:

```mermaid
sequenceDiagram
    actor User
    participant UI as "Web Interface"
    participant Backend as "Flask Application"
    participant STS as "STS Processor"
    participant XTTS as "XTTS v2 Model"
    
    User->>UI: Select "Speech -> Speech" mode
    User->>UI: Upload or select target voice
    Note over User, UI: Via dropdown, upload, or recording
    User->>UI: Upload source audio file
    User->>UI: Click "Start generating"
    UI->>Backend: POST request to /sts endpoint
    Backend->>STS: Queue voice cloning task
    STS->>XTTS: Process with model
    XTTS->>STS: Return converted audio
    STS->>Backend: Store result
    Backend->>UI: Return result path
    UI->>User: Display/play converted audio
```

### Step-by-Step Guide

1. In the web interface, click the "Speech -> Speech" button
2. Select a target voice:
   - Choose from existing voice samples in the dropdown
   - Upload your own voice sample (WAV/MP3/FLAC)
   - Record a new voice sample (5-20 seconds recommended)
3. Upload the source audio by dragging and dropping or clicking on the upload area
4. Click "Start generating immediately"
5. Wait for processing to complete
6. Play the converted audio and download if desired

Sources: templates/index.html:154-158, templates/index.html:260-284, README.md:51-57, README_EN.md:48-56

## Technical Implementation

The voice cloning feature is implemented through a series of components that handle different aspects of the process:

```mermaid
flowchart TD
    A["Client Request"] --> B["Flask /sts Endpoint"]
    B --> C["Voice Sample Processor"]
    B --> D["Source Audio Processor"]
    C --> E["XTTS v2 Model"]
    D --> E
    E --> F["Voice Conversion Engine"]
    F --> G["Audio Post-processing"]
    G --> H["Converted Audio Output"]
    H --> I["Response to Client"]

    subgraph "Processing Components"
        C
        D
        E
        F
        G
    end
```

### Key Components and Data Flow

1. **Web Interface**: Managed through templates/index.html
2. **API Endpoint**: The `/sts` route handles voice cloning requests
3. **Task Queue**: Manages processing tasks to prevent server overload
4. **XTTS v2 Model**: The core AI model that performs voice analysis and transformation
5. **Audio Processing**: Handles format conversions and optimizations

Voice cloning requests follow this path:
1. User submits source audio and target voice via web interface
2. Request is sent to the `/sts` endpoint
3. Task is queued for processing
4. XTTS model analyzes target voice and transforms source audio
5. Converted audio is stored and returned to the client

### Configuration Requirements

Voice cloning functionality must be explicitly enabled in the system configuration. To enable it:

1. Open the `.env` file
2. Set `ENABLE_STS=1`
3. Restart the application

If `ENABLE_STS` is set to `0`, the system will display a message indicating that voice cloning is disabled.

Sources: templates/index.html:652-655, templates/index.html:697-714

## Performance Considerations

Voice cloning is computationally intensive, with significant performance differences based on hardware:

| Hardware | Performance |
|----------|-------------|
| CPU only | Functional but slower processing |
| NVIDIA GPU with CUDA | Significantly faster processing (recommended) |

The system automatically uses CUDA acceleration when available. For optimal performance on machines with NVIDIA GPUs, ensure CUDA is correctly installed and configured.

Sources: README.md:56-57, README.md:150-164, README_EN.md:56, README_EN.md:100-112

## Best Practices

For optimal voice cloning results:

1. **Voice Sample Quality**: Use clear speech without background noise
2. **Sample Duration**: Use 5-20 seconds of speech (longer samples don't necessarily improve results)
3. **Recording Environment**: Record in a quiet environment with minimal echo
4. **Pronunciation**: Ensure clear, natural pronunciation in the voice sample
5. **Multiple Attempts**: Try different voice samples if initial results aren't satisfactory
6. **Source Audio Quality**: Use clear, high-quality source audio
7. **CUDA Acceleration**: Enable CUDA if available for faster processing

Sources: README.md:11-16, README.md:56-57, README_EN.md:12-17, README_EN.md:56

## Language Support

The voice cloning system supports 16 languages:

- Chinese
- English
- Japanese
- Korean
- French
- German
- Italian
- Spanish
- Russian
- Portuguese
- Polish
- Dutch
- Arabic
- Turkish
- Hungarian
- Czech

For best results, the language of the source audio and target voice sample should match, though cross-language voice cloning is technically possible.

Sources: README.md:12, README_EN.md:13, templates/index.html:174-193

## Limitations and Legal Considerations

The XTTS v2 model used for voice cloning is licensed under the [Coqui Public Model License 1.0.0](https://coqui.ai/cpml.txt), which allows only non-commercial use. Creating voice clones of individuals without their consent may raise ethical and legal concerns depending on your jurisdiction.

Sources: LICENSE:1-54

---

# Page: Custom Model Training

# Custom Model Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- params.json
- requirements.txt
- train.py

</details>



This document provides a comprehensive guide to training custom voice models in the Clone Voice system. Custom training allows you to create specialized voice models for improved cloning quality with specific voice characteristics. This training utilizes the XTTS v2 architecture from Coqui.ai and provides a web-based interface for managing the entire training process.

For information about using pre-trained models, see [Text-to-Speech](#3.1) and [Voice Cloning](#3.2).

## Overview of Custom Training

The Clone Voice system supports training custom models to better capture unique voice characteristics. The training process involves providing voice samples from a single speaker, preprocessing these samples, training the model, and then integrating the trained model into the main application.

```mermaid
flowchart TB
    subgraph "Custom Training Workflow"
        direction TB
        A["Audio Files"] --> B["Preprocessing"]
        B --> C["Dataset Creation"]
        C --> D["Model Training"]
        D --> E["Trained Model"]
        E --> F["Model Testing"]
        F --> G["Integration with Clone Voice"]
    end
```

Sources: [train.py:392-407](), [README.md:86-87]()

## Training Interface and Setup

The training interface is provided through a Gradio web application that guides users through each step of the training process. The interface is accessed by running `train.py`.

### Launching the Training Interface

1. Run `python train.py` from the project directory
2. The system automatically opens a web browser with the training interface at http://127.0.0.1:5003
3. The interface is divided into steps that follow the training workflow

```mermaid
sequenceDiagram
    actor User
    participant TrainScript as "train.py"
    participant Gradio as "Gradio Interface"
    participant TTS as "TTS Training System"
    participant FileSystem as "File System"
    
    User->>TrainScript: Execute python train.py
    TrainScript->>Gradio: Launch training interface
    TrainScript->>User: Open browser with interface
    User->>Gradio: Upload audio files
    Gradio->>TTS: Process audio files
    TTS->>FileSystem: Save preprocessed data
    TTS->>Gradio: Return transcribed text
    User->>Gradio: Modify transcription (optional)
    User->>Gradio: Start training
    Gradio->>TTS: Train model with parameters
    TTS->>FileSystem: Save trained model files
    TTS->>Gradio: Return training status
    User->>Gradio: Test model
    Gradio->>TTS: Generate test audio
    TTS->>Gradio: Return generated audio
    User->>Gradio: Copy model to application
    Gradio->>FileSystem: Copy model files to models/mymodels/
```

Sources: [train.py:147-427]()

## Training Process Steps

The training interface guides you through a four-step process:

### Step 1: Data Preparation

In this step, you upload audio files that will be used for training the custom voice model.

1. Select a name for your trained model (alphanumeric characters and underscores only)
2. Choose the language of the voice in your audio files
3. Upload audio files (wav, mp3, or flac) containing only the target voice with no background noise
4. Click "第一步：上传音频文件后点击开始整理数据" (Step 1: Upload audio files and click to organize data)

The system will then:
- Process the audio files
- Split them into training and validation sets
- Generate transcriptions for each audio segment
- Display the transcribed text in the interface

**Important Requirements:**
- All audio files must contain the same speaker's voice
- Total audio duration must be at least 2 minutes
- Audio should be clear with minimal background noise
- Audio files are automatically stored in a randomly generated directory under the output path

Sources: [train.py:325-356](), [train.py:179-190]()

### Step 2: Text Correction and Training

After data preparation, you can optionally correct the transcribed text:

1. Review and correct any transcription errors in both training and validation datasets
2. Click "第二步：修改错别字后(或不修改)，点击启动训练" (Step 2: After correcting errors (or not), click to start training)

The system will then:
- Save the corrected transcriptions
- Begin model training using the parameters from `params.json`
- Display training progress in the logs

```mermaid
graph TD
    subgraph "Training Process Components"
        direction TB
        AudioFiles["Audio Files"] --> DataPreprocessing["format_audio_list()"]
        DataPreprocessing --> TrainingDataset["Training Dataset CSV"]
        DataPreprocessing --> ValidationDataset["Validation Dataset CSV"]
        
        TrainingDataset --> TrainGPT["train_gpt()"]
        ValidationDataset --> TrainGPT
        ParamsJSON["params.json"] --> TrainGPT
        
        TrainGPT --> ModelCheckpoint["best_model.pth"]
        TrainGPT --> ConfigFile["config.json"]
        TrainGPT --> VocabFile["vocab.json"]
    end
```

Training parameters in params.json:
- `num_epochs`: Number of training epochs (default: 4)
- `batch_size`: Batch size for training (default: 2)
- `grad_acumm`: Gradient accumulation steps (default: 1)
- `max_audio_length`: Maximum audio length in seconds (default: 10)

Sources: [train.py:284-323](), [params.json:1-8](), [train.py:217-239]()

### Step 3: Model Testing

After training completes:

1. The system automatically loads the trained model
2. A reference audio file is automatically selected
3. Enter text you want to synthesize in the target voice
4. Click "第三步：自动填充参考音频后，点击测试模型效果" (Step 3: After auto-filling reference audio, click to test model effect)

The system will then:
- Generate speech using your trained model
- Play the generated audio
- Display the reference audio used

Sources: [train.py:411-419](), [train.py:65-92](), [train.py:240-278]()

### Step 4: Integration with Clone Voice

If you're satisfied with the model's performance:

1. Click "第四步：效果如果满意，点击复制到clone-voice中使用它" (Step 4: If satisfied with the effect, click to copy to clone-voice for use)

The system will:
- Copy the model files to `models/mymodels/{model_name}/`
- Create the necessary directory structure
- Copy the reference audio file as `base.wav`

After this step, your custom model will be available in the main Clone Voice application.

Sources: [train.py:359-376](), [train.py:378-390](), [train.py:279-281]()

## Model File Structure

When training is complete, the following files are created and copied to the application:

| File | Description | Location After Integration |
|------|-------------|---------------------------|
| model.pth | Trained model weights | models/mymodels/{model_name}/model.pth |
| config.json | Model configuration | models/mymodels/{model_name}/config.json |
| vocab.json | Vocabulary file | models/mymodels/{model_name}/vocab.json |
| base.wav | Reference audio sample | models/mymodels/{model_name}/base.wav |

This structure allows the main application to automatically discover and use your custom model.

Sources: [train.py:359-376]()

## Technical Architecture

The training system uses several key components from the TTS library:

```mermaid
graph TB
    subgraph "Custom Model Training Architecture"
        direction TB
        TPScript["train.py"] --> GInterface["Gradio Interface"]
        GInterface --> APFunc["Audio Processing\n(format_audio_list)"]
        APFunc --> TrainFunc["Training Function\n(train_gpt)"]
        TrainFunc --> XTTSConfig["XttsConfig"]
        TrainFunc --> XTTSModel["Xtts Model"]
        
        ParamsFile["params.json"] --> TPScript
        
        XTTSModel --> ModelLoad["load_model()"]
        ModelLoad --> Inference["run_tts()"]
        Inference --> Output["Generated Audio"]
        
        XTTSModel --> ModelCopy["move_to_clone()"]
        ModelCopy --> CloneDir["models/mymodels/"]
    end
```

Sources: [train.py:19-20](), [train.py:22-23](), [train.py:48-63](), [train.py:65-92](), [train.py:359-376]()

## Best Practices for Training

For optimal training results:

1. **Audio Quality**:
   - Use high-quality recordings with minimal background noise
   - Ensure clear pronunciation in the audio samples
   - Maintain consistent recording conditions across samples

2. **Data Quantity**:
   - Provide at least 2 minutes of audio (more is better)
   - Include diverse speech patterns and intonations
   - Use multiple shorter samples rather than one long recording

3. **Text Correction**:
   - Carefully correct any transcription errors
   - Ensure punctuation is accurate
   - Verify that the text matches the audio precisely

4. **Training Parameters**:
   - For better quality, increase `num_epochs` (requires more training time)
   - If you have GPU memory constraints, reduce `batch_size`
   - For longer audio clips, adjust `max_audio_length` accordingly

Sources: [README.md:14-16](), [train.py:340-345](), [params.json:1-8]()

## Troubleshooting

Common issues and solutions during custom model training:

| Issue | Possible Solutions |
|-------|-------------------|
| "Total audio length must be at least 2 minutes" | Add more audio samples to meet the minimum requirement |
| Training taking too long | Reduce `num_epochs` or `batch_size` in params.json |
| Poor voice quality in results | Ensure audio samples are clear and free of background noise |
| Text transcription errors | Manually correct the transcribed text before training |
| Model fails to load | Check if all model files were properly created and copied |
| GPU memory errors | Reduce `batch_size` or `max_audio_length` in params.json |
| Missing proxy configuration | Set HTTP_PROXY in .env file if accessing external resources |

Sources: [train.py:340-345](), [README.md:109-146](), [params.json:1-8](), [train.py:149-150]()

## System Requirements

For efficient training:

- Python 3.9 to 3.11
- GPU with CUDA support recommended (but not required)
- At least 8GB of RAM
- Stable internet connection (for initial model download)
- Sufficient disk space (approximately 5GB)

Training on a CPU is possible but will be significantly slower than with GPU acceleration.

Sources: [README.md:63-66](), [README.md:71]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env
- README.md
- clone/cfg.py
- clone/character.json
- runapp.bat

</details>



This page documents the configuration options available in the Clone Voice system and explains how they affect system behavior. Clone Voice uses a combination of environment variables, configuration files, and directory structures to control its operation. For information about model management, see [Model Management](#4.2).

## Environment Variables

The primary configuration file is `.env` located in the root directory, which contains essential environment variables that control core system behaviors:

| Variable | Description | Default | Possible Values |
|----------|-------------|---------|----------------|
| `HTTP_PROXY` | Proxy server for downloading models | Empty | `http://address:port` |
| `WEB_ADDRESS` | Web interface address and port | `127.0.0.1:9988` | Any valid address:port |
| `ENABLE_STS` | Enable/disable speech-to-speech functionality | `0` (disabled) | `0` (disabled), `1` (enabled) |
| `DEVICE` | Hardware acceleration setting | `CUDA` | `CUDA` (for GPU), any other value for CPU |

```mermaid
flowchart TD
    subgraph "Environment Variables (.env file)"
        HTTP_PROXY["HTTP_PROXY"]
        WEB_ADDRESS["WEB_ADDRESS"]
        ENABLE_STS["ENABLE_STS"]
        DEVICE["DEVICE"]
    end
    
    subgraph "System Components"
        setorget_proxy["setorget_proxy() function"]
        Flask["Flask web server"]
        q_sts["q_sts queue"]
        device["device variable"]
    end
    
    HTTP_PROXY --> setorget_proxy
    WEB_ADDRESS --> Flask
    ENABLE_STS --> q_sts
    DEVICE --> device
```

Sources: [.env:1-4](), [clone/cfg.py:9-11](), [clone/cfg.py:24-30](), [clone/cfg.py:77]()

## Directory Configuration

The system uses several directories for storing voice samples, TTS outputs, and models, configured in `clone/cfg.py`:

| Directory | Purpose | Variable Name | 
|-----------|---------|---------------|
| `static/voicelist` | Voice samples storage | `VOICE_DIR` |
| `static/ttslist` | TTS output files | `TTS_DIR` |
| `static/tmp` | Temporary files | `TMP_DIR` |
| `tts/mymodels` | Custom trained models | `MYMODEL_DIR` |

```mermaid
flowchart TD
    ROOT_DIR["ROOT_DIR (current working directory)"]
    ROOT_DIR --> Static["static/"]
    ROOT_DIR --> TTS["tts/"]
    
    Static --> VOICE_DIR["voicelist/ (VOICE_DIR)"]
    Static --> TTS_DIR["ttslist/ (TTS_DIR)"]
    Static --> TMP_DIR["tmp/ (TMP_DIR)"]
    
    TTS --> XTTS_MODEL["xtts_models--multilingual--multi-dataset--xtts_v2/"]
    TTS --> VOICE_MODEL["voice_conversion_models--multilingual--vctk--freevc24/"]
    TTS --> MYMODEL_DIR["mymodels/ (MYMODEL_DIR)"]
    
    VOICE_DIR -->|"Stores"| VoiceSamples["Voice sample files (.wav, .mp3, .flac)"]
    TTS_DIR -->|"Stores"| TTSOutput["Generated audio files"]
    TMP_DIR -->|"Stores"| TempFiles["Temporary processing files"]
    MYMODEL_DIR -->|"Contains"| MYMODEL_OBJS["Custom trained models"]
```

Sources: [clone/cfg.py:12-13](), [clone/cfg.py:34-38](), [clone/cfg.py:70-72]()

## Character Limits Configuration

The system has character limits for different languages defined in `clone/character.json`. These limits determine the maximum length of text that can be processed in a single segment for each language:

| Language | Character Limit |
|----------|-----------------|
| English (en) | 250 |
| German (de) | 253 |
| French (fr) | 273 |
| Spanish (es) | 239 |
| Chinese (zh) | 82 |
| Japanese (ja) | 71 |
| Korean (ko) | 95 |
| Russian (ru) | 182 |

If your text exceeds these limits, you'll receive an error message like:
```
The text length exceeds the character limit of 182/82 for language
```

You can modify these limits by editing the `clone/character.json` file.

Sources: [clone/character.json:1-18](), [README.md:140-142]()

## Processing Queue Configuration

The system uses multiple queues for task processing, configured in `clone/cfg.py`:

| Queue | Variable Name | Purpose | Configuration |
|-------|---------------|---------|---------------|
| Text-to-speech queue | `q` | Holds TTS tasks | Maximum size: 2000 |
| Speech-to-speech queue | `q_sts` | Holds STS tasks | Maximum size: 2000 |
| TTS results dictionary | `global_tts_result` | Stores TTS results | Dictionary |
| STS results dictionary | `global_sts_result` | Stores STS results | Dictionary |

```mermaid
flowchart TD
    subgraph "Task Queuing System"
        q["q (TTS queue)"]
        q_sts["q_sts (STS queue)"]
        global_tts_result["global_tts_result dictionary"]
        global_sts_result["global_sts_result dictionary"]
        exit_event["exit_event (Threading.Event)"]
    end
    
    subgraph "User Interface"
        WebUI["Web Interface"]
    end
    
    subgraph "Processing"
        TTSThread["TTS Worker Thread"]
        STSThread["STS Worker Thread"]
    end
    
    WebUI -->|"Add TTS task"| q
    WebUI -->|"Add STS task"| q_sts
    
    q -->|"Process task"| TTSThread
    q_sts -->|"Process task"| STSThread
    
    TTSThread -->|"Store result"| global_tts_result
    STSThread -->|"Store result"| global_sts_result
    
    exit_event -->|"Signal shutdown"| TTSThread
    exit_event -->|"Signal shutdown"| STSThread
```

Sources: [clone/cfg.py:78-85]()

## Model Existence Detection

The system checks for the existence of required models on startup and sets configuration flags:

```mermaid
flowchart TD
    Start["System Startup"]
    
    Start --> CheckTTSModel["Check if TTS model exists
    os.path.exists(ROOT_DIR/tts/tts_models--multilingual--multi-dataset--xtts_v2/model.pth)"]
    
    Start --> CheckSTSModel["Check if STS model exists
    os.path.exists(ROOT_DIR/tts/voice_conversion_models--multilingual--vctk--freevc24/model.pth)"]
    
    CheckTTSModel --> TTSExists{"Model exists?"}
    CheckSTSModel --> STSExists{"Model exists?"}
    
    TTSExists -->|"Yes"| SetTTSTrue["TEXT_MODEL_EXITS = True"]
    TTSExists -->|"No"| SetTTSFalse["TEXT_MODEL_EXITS = False"]
    
    STSExists -->|"Yes"| SetSTSTrue["VOICE_MODEL_EXITS = True"]
    STSExists -->|"No"| SetSTSFalse["VOICE_MODEL_EXITS = False"]
```

Sources: [clone/cfg.py:40-48]()

## Hardware Acceleration Configuration

The system determines whether to use GPU acceleration based on the `DEVICE` environment variable and CUDA availability:

```mermaid
flowchart TD
    Start["Determine device for processing"]
    
    Start --> DeviceCheck{"DEVICE env var == 'CUDA'?"}
    DeviceCheck -->|"Yes"| CUDACheck{"torch.cuda.is_available()?"}
    DeviceCheck -->|"No"| SetCPU["device = 'cpu'"]
    
    CUDACheck -->|"Yes"| SetCUDA["device = 'cuda'"]
    CUDACheck -->|"No"| SetCPU
```

This configuration is crucial for performance, as GPU acceleration can significantly speed up processing.

Sources: [clone/cfg.py:77]()

## Proxy Configuration

For users behind firewalls or in regions with limited access to model repositories, the proxy configuration is essential:

```mermaid
flowchart TD
    Start["Configure proxy with setorget_proxy()"]
    
    Start --> CheckProxy{"HTTP_PROXY set in environment?"}
    
    CheckProxy -->|"Yes"| SetProxyVars["Set:
    AIOHTTP_PROXY
    HTTPS_PROXY"]
    
    CheckProxy -->|"No"| NoProxy["Return None"]
    
    SetProxyVars --> ReturnProxy["Return proxy address"]
```

Without proper proxy configuration, users in certain regions may be unable to download models from Hugging Face or GitHub.

Sources: [clone/cfg.py:24-30](), [README.md:0-14](), [README.md:63]()

## Language Settings

The system automatically detects the system language and sets the interface language based on locale settings:

```python
LANG = "en" if locale.getdefaultlocale()[0].split('_')[0].lower() != 'zh' else "zh"
```

This affects the language of system messages and the web interface.

Sources: [clone/cfg.py:16](), [clone/cfg.py:91-134]()

## Custom Model Configuration

Custom models are detected and registered during system initialization:

```mermaid
flowchart TD
    Start["Custom model initialization"]
    
    Start --> CheckDir["Check if MYMODEL_DIR exists"]
    
    CheckDir -->|"No"| ReturnEmpty["Return empty dict"]
    CheckDir -->|"Yes"| ListDir["List directories in MYMODEL_DIR"]
    
    ListDir --> ScanModels["For each directory in MYMODEL_DIR"]
    
    ScanModels --> CheckName{"Directory name matches pattern?"}
    ScanModels --> NextDir["Next directory"]
    
    CheckName -->|"No"| NextDir
    
    CheckName -->|"Yes"| CheckExists{"model.pth exists?"}
    
    CheckExists -->|"No"| NextDir
    CheckExists -->|"Yes"| AddToDict["Add to MYMODEL_OBJS dictionary"]
    
    AddToDict --> NextDir
```

The `get_models()` function scans the `MYMODEL_DIR` directory for valid models and registers them in the `MYMODEL_OBJS` dictionary.

Sources: [clone/cfg.py:57-67](), [clone/cfg.py:70-72]()

## Configuration Troubleshooting

### Common Issues

1. **Model Download Failures**
   - Ensure `HTTP_PROXY` is properly set in `.env` file
   - For source code deployment, global proxy must be configured
   - Check connection to Hugging Face and GitHub

2. **Speech-to-Speech Functionality Not Working**
   - Verify that `ENABLE_STS=1` is set in `.env`
   - Check if the STS model exists in the correct location
   - For missing models, download from the release page mentioned in the README

3. **Character Limit Errors**
   - Break text into smaller segments using periods
   - Edit `clone/character.json` to increase limits for specific languages

4. **CUDA Acceleration Not Working**
   - Ensure `DEVICE=CUDA` is set in `.env`
   - Verify CUDA is properly installed
   - Check NVIDIA drivers are up to date
   - For source code deployment, install the CUDA-enabled PyTorch version

Sources: [README.md:109-146](), [README.md:150-164]()

## Overall Configuration Flow

This diagram illustrates how configuration settings are loaded and applied during system startup:

```mermaid
sequenceDiagram
    participant ENV as .env file
    participant CFG as clone/cfg.py
    participant APP as app.py
    participant TTS as TTS System
    participant STS as STS System
    
    Note over ENV,APP: System Initialization
    
    APP->>CFG: Import configuration
    CFG->>ENV: load_dotenv()
    ENV-->>CFG: Environment variables
    
    CFG->>CFG: Set ROOT_DIR
    CFG->>CFG: Determine LANG
    CFG->>CFG: Setup directory paths
    
    CFG->>CFG: Check model existence
    CFG->>CFG: Configure device (CPU/CUDA)
    CFG->>CFG: Setup processing queues
    
    CFG-->>APP: Return configuration
    
    APP->>TTS: Initialize TTS thread if TEXT_MODEL_EXITS
    APP->>STS: Initialize STS thread if VOICE_MODEL_EXITS and ENABLE_STS=1
    
    Note over ENV,APP: System Ready
```

Sources: [clone/cfg.py:1-135](), [README.md:62-85]()

## Changing Configuration

To modify the system configuration:

1. **For environment variables**: Edit the `.env` file in the root directory
2. **For character limits**: Edit `clone/character.json`
3. **For custom model settings**: Place trained models in the `tts/mymodels` directory
4. **For training parameters**: Edit `param.json` before running training

After changing configuration files, restart the application for changes to take effect.

Sources: [README.md:140-142](), [README.md:62-87]()

---

# Page: Environment Variables

# Environment Variables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env
- README.md
- clone/cfg.py
- clone/character.json
- runapp.bat

</details>



Environment variables in Clone Voice provide a flexible way to configure the application's behavior without modifying source code. This page details all supported environment variables, their purposes, and how they affect system operation.

For information about general configuration, see [Configuration](#4), and for model management, see [Model Management](#4.2).

## Overview

Clone Voice uses environment variables for critical configuration parameters such as network proxy settings, web interface address, hardware acceleration preferences, and feature toggles. These variables can be set in a `.env` file at the root of the application directory.

```mermaid
flowchart TD
    subgraph "Configuration Sources"
        ENV[".env File"] --> |"Loaded by dotenv"| APP["Application"]
        SYS["System Environment"] --> |"May override .env"| APP
    end
    
    subgraph "Core Configuration Settings"
        APP --> PROXY["HTTP_PROXY\nModel downloading"]
        APP --> WEB["WEB_ADDRESS\nWeb interface binding"]
        APP --> STS["ENABLE_STS\nSpeech-to-Speech toggle"]
        APP --> DEV["DEVICE\nCUDA/CPU selection"]
    end
    
    subgraph "System Components"
        PROXY --> |"Affects"| MODEL["Model Downloading"]
        WEB --> |"Configures"| FLASK["Flask Web Server"]
        STS --> |"Enables/Disables"| STS_COMP["Speech-to-Speech Feature"]
        DEV --> |"Determines"| PROC["Processing Device"]
        PROC --> |"Either"| CPU["CPU Processing"]
        PROC --> |"Or"| GPU["CUDA Acceleration"]
    end
```

Sources: [.env:1-4](), [clone/cfg.py:9-11](), [clone/cfg.py:24-30](), [clone/cfg.py:77]()

## Environment Variables Reference

| Variable | Default | Description |
|----------|---------|-------------|
| HTTP_PROXY | (empty) | HTTP proxy for downloading models |
| WEB_ADDRESS | 127.0.0.1:9988 | Web interface binding address and port |
| ENABLE_STS | 0 | Toggle for speech-to-speech functionality (0=disabled, 1=enabled) |
| DEVICE | CUDA | Computation device (CUDA or anything else for CPU) |

Sources: [.env:1-4]()

### HTTP_PROXY

The `HTTP_PROXY` variable specifies the HTTP proxy server to use for downloading models. This is crucial for users in regions where direct access to model hosting services (huggingface.co and github.com) is restricted.

**Format:** `HTTP_PROXY=http://host:port`

**Example:** `HTTP_PROXY=http://127.0.0.1:7890`

When set, the system configures both HTTP and HTTPS proxy settings for the application, ensuring all network requests for model downloads pass through the specified proxy.

```mermaid
sequenceDiagram
    participant User
    participant App as "Clone Voice App"
    participant Proxy as "HTTP Proxy Server"
    participant HF as "HuggingFace/GitHub"
    
    User->>App: Start application
    Note over App: Load .env file
    App->>App: Set environment variables
    Note over App: setorget_proxy() called
    
    alt HTTP_PROXY is set
        App->>Proxy: Route model download requests
        Proxy->>HF: Forward requests
        HF->>Proxy: Return model files
        Proxy->>App: Forward model files
    else HTTP_PROXY is not set
        App->>HF: Direct model download requests
        Note over App,HF: May fail in restricted regions
    end
```

Sources: [clone/cfg.py:24-30](), [README.md:63](), [README.md:137]()

### WEB_ADDRESS

The `WEB_ADDRESS` variable configures the IP address and port that the web interface binds to. This determines how users access the web UI.

**Format:** `WEB_ADDRESS=host:port`

**Default:** `127.0.0.1:9988`

By default, the application is only accessible from the local machine. To make it accessible from other devices on the network, you can set this to `0.0.0.0:9988`.

Sources: [.env:2]()

### ENABLE_STS

The `ENABLE_STS` variable controls whether the speech-to-speech (voice conversion) functionality is enabled.

**Values:**
- `0`: Disabled (default)
- `1`: Enabled

When disabled, the system will not start the speech-to-speech processing thread, potentially saving system resources if this feature is not needed.

Sources: [.env:3]()

### DEVICE

The `DEVICE` variable determines whether the system uses GPU acceleration (CUDA) or CPU for processing.

**Values:**
- `CUDA`: Use NVIDIA GPU acceleration if available
- Any other value: Use CPU processing

```mermaid
flowchart TD
    ENV[".env DEVICE Setting"] --> CHECK{"Check Value"}
    CHECK --> |"DEVICE=CUDA"| CUDA_CHECK{"CUDA Available?"}
    CHECK --> |"Any other value"| CPU["Use CPU"]
    
    CUDA_CHECK --> |"Yes"| GPU["Use CUDA GPU"]
    CUDA_CHECK --> |"No"| CPU
    
    subgraph "Performance Impact"
        GPU --> HIGH["High Performance\nFaster Processing"]
        CPU --> LOW["Lower Performance\nSlower Processing"]
    end
```

The device selection has a significant impact on system performance, with CUDA acceleration providing much faster processing for both text-to-speech and speech-to-speech conversion.

Sources: [.env:4](), [clone/cfg.py:77]()

## Configuration Through .env File

The `.env` file is located in the root directory of the application and is automatically loaded when the application starts. This provides a convenient way to persist environment variable configurations between application runs.

**Example .env file:**

```
HTTP_PROXY=http://127.0.0.1:7890
WEB_ADDRESS=0.0.0.0:9988
ENABLE_STS=1
DEVICE=CUDA
```

If the `.env` file does not exist or a particular variable is not defined in it, the system will use default values or check system environment variables.

Sources: [.env:1-4](), [clone/cfg.py:9-11]()

## Impact on System Behavior

Environment variables have several critical impacts on system operation:

1. **Model Download Performance and Availability**:
   - With `HTTP_PROXY` properly configured, the system can download models even in regions with internet restrictions
   - Without a proper proxy when needed, model downloads will fail, preventing the application from functioning

2. **System Performance**:
   - With `DEVICE=CUDA` and NVIDIA GPU available, processing is significantly faster
   - With CPU processing, the system still functions but at reduced performance

3. **Feature Availability**:
   - Setting `ENABLE_STS=0` disables the speech-to-speech feature, which may be desirable to reduce resource usage

4. **Network Accessibility**:
   - Default `WEB_ADDRESS=127.0.0.1:9988` makes the interface accessible only from the local machine
   - Setting `WEB_ADDRESS=0.0.0.0:9988` makes it accessible from other devices on the network

Sources: [README.md:63](), [README.md:137](), [clone/cfg.py:77]()

## Environment Variables and System Components

```mermaid
flowchart LR
    subgraph "Environment Variables"
        HTTP_PROXY
        WEB_ADDRESS
        ENABLE_STS
        DEVICE
    end
    
    subgraph "Application Components"
        WebServer["Flask Web Server\n(app.py)"]
        TTSThread["Text-to-Speech Thread"]
        STSThread["Speech-to-Speech Thread"]
        ModelDownloader["Model Downloader\n(code_dev.py)"]
        ProcessDevice["Processing Device"]
    end
    
    HTTP_PROXY --> ModelDownloader
    WEB_ADDRESS --> WebServer
    ENABLE_STS --> STSThread
    DEVICE --> ProcessDevice
    
    ProcessDevice --> TTSThread
    ProcessDevice --> STSThread
```

This diagram illustrates how each environment variable connects to specific components of the Clone Voice system. The HTTP_PROXY affects model downloading, WEB_ADDRESS configures the web server, ENABLE_STS controls the speech-to-speech thread, and DEVICE determines which processing hardware is used.

Sources: [clone/cfg.py:24-30](), [clone/cfg.py:77](), [.env:1-4]()

## Common Issues and Troubleshooting

### Model Download Failures

If you encounter errors during model download, especially in regions with restricted internet access:

1. Set a working HTTP proxy in the `.env` file:
   ```
   HTTP_PROXY=http://your-proxy-host:port
   ```

2. For persistent download failures with "Downloading WavLM model" errors, you might need to modify the client.py file as described in the [README.md:82-82]().

### Speech-to-Speech Conversion Failures

If speech-to-speech conversion is failing:

1. Verify that the required model is properly downloaded and present in the correct location:
   ```
   tts/voice_conversion_models--multilingual--vctk--freevc24/model.pth
   ```

2. Ensure `ENABLE_STS=1` is set in your `.env` file

3. Check if the conversion thread started successfully in the console output

### CUDA Acceleration Issues

If CUDA acceleration is not working as expected:

1. Verify that you have an NVIDIA GPU and properly installed CUDA Toolkit and cuDNN as described in [README.md:152-163]()

2. Ensure `DEVICE=CUDA` is set in your `.env` file

3. For source code deployment, ensure you've installed the CUDA-enabled version of PyTorch as described in [README.md:71]()

Sources: [README.md:63](), [README.md:82-82](), [README.md:137](), [README.md:152-163](), [clone/cfg.py:77]()

## Relationship with Other Configuration Files

While environment variables provide high-level configuration, Clone Voice also uses other configuration mechanisms:

1. **character.json**: Contains language-specific character limits for text processing
2. **cfg.py**: Contains core application configuration and initializes environment variables
3. **.models.json**: Contains model registry information

Environment variables take precedence over hardcoded values in these files when there's overlap in configuration.

Sources: [clone/character.json:1-18](), [clone/cfg.py:1-135]()

---

# Page: Model Management

# Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- code_dev.py
- docker/up@cpu/.models.json
- docker/up@cpu/docker-compose.yml
- docker/up@gpu/.models.json
- docker/up@gpu/docker-compose.yml
- test.py
- tts_cache/cache

</details>



This document provides a comprehensive guide on how to manage models within the Clone Voice system. It covers downloading, updating, and working with custom voice models, as well as understanding the model registry and caching mechanisms.

For information about system configuration via environment variables, see [Environment Variables](#4.1).

## Overview of Model Management

The Clone Voice system relies on several machine learning models to perform text-to-speech (TTS) and speech-to-speech (voice conversion) functions. The core models include:

1. **XTTS v2 Model** - The primary text-to-speech model supporting multiple languages
2. **FreeVC24 Model** - Used for voice conversion between speakers
3. **WavLM Model** - Used for voice embedding and representation

These models are organized in a specific directory structure and managed through a model registry system.

```mermaid
flowchart TD
    User["User"] --> |"Installs/Updates"| Models["Model Files"]
    Models --> |"Stored in"| ModelDir["tts/ Directory"]
    Models --> |"Metadata in"| Registry[".models.json Registry"]
    Registry --> |"References"| ModelDir
    ModelDir --> |"Contains"| XTTS["XTTS v2 Model"]
    ModelDir --> |"Contains"| FreeVC["FreeVC24 Model"]
    ModelDir --> |"Contains"| WavLM["WavLM Model"]
    ModelDir --> |"Contains"| Custom["Custom Models"]
    
    XTTS --> |"Uses"| Cache["tts_cache/ Directory"]
    
    Models --> |"Downloaded by"| CodeDev["code_dev.py"]
    
    subgraph "Model Management Flow"
        CodeDev --> |"Updates"| Cache
        User --> |"Creates"| Custom
    end
```

Sources: [code_dev.py](), [.gitignore](), [docker/up@gpu/docker-compose.yml](), [docker/up@cpu/docker-compose.yml]()

## Model Directory Structure

Clone Voice organizes models in a specific directory structure under the main `tts/` directory. Understanding this structure is important for managing models correctly.

```mermaid
flowchart TD
    TTS["tts/ (Root Model Directory)"] 
    TTS --> |"Main TTS model"| XTTS["tts_models--multilingual--multi-dataset--xtts_v2/"]
    TTS --> |"Voice conversion model"| FreeVC["voice_conversion_models--multilingual--vctk--freevc24/"]
    TTS --> |"Speech embedding model"| WavLM["wavlm/"]
    TTS --> |"Custom user models"| MyModels["mymodels/"]
    
    XTTS --> |"Contains"| XTTS_files["model.pth, config.json, vocab.json"]
    FreeVC --> |"Contains"| VC_files["model files"]
    MyModels --> |"Can contain"| CustomModelDirs["Custom voice model directories"]
```

The naming convention follows Coqui TTS's model naming pattern, indicating the model type, language support, dataset, and model architecture.

Sources: [.gitignore](), [docker/up@gpu/docker-compose.yml](), [docker/up@cpu/docker-compose.yml]()

## Model Registry

The system uses a `.models.json` file as a model registry that contains metadata for all supported models. This JSON file defines which models are available, how to download them, and their properties.

The registry is organized into three main sections:

1. `tts_models` - Text-to-speech models
2. `vocoder_models` - Audio generation models
3. `voice_conversion_models` - Models for voice conversion

Each model entry includes:

| Field | Description |
|-------|-------------|
| `description` | Brief description of the model |
| `github_rls_url` or `hf_url` | Download URL(s) for the model files |
| `model_hash` | Hash for verifying model integrity |
| `default_vocoder` | Associated vocoder model (if applicable) |
| `license` | License information |
| `author` | Model creator |
| `contact` | Contact information |
| `commit` | Version information |
| `tos_required` | Whether terms of service acceptance is required |

### Example Model Registry Entry

```
"xtts_v2": {
    "description": "XTTS-v2.0.2 by Coqui with 16 languages.",
    "hf_url": [
        "https://hf-mirror.com/coqui/XTTS-v2/resolve/v2.0.2/model.pth",
        "https://hf-mirror.com/coqui/XTTS-v2/resolve/v2.0.2/config.json",
        "https://hf-mirror.com/coqui/XTTS-v2/resolve/v2.0.2/vocab.json",
        "https://hf-mirror.com/coqui/XTTS-v2/resolve/v2.0.2/hash.md5"
    ],
    "model_hash": "5ce0502bfe3bc88dc8d9312b12a7558c",
    "default_vocoder": null,
    "commit": "480a6cdf7",
    "license": "CPML",
    "contact": "info@coqui.ai",
    "tos_required": true
}
```

In Docker deployments, the `.models.json` file is mounted as a volume to ensure the container has access to the model registry.

Sources: [docker/up@gpu/.models.json](), [docker/up@cpu/.models.json]()

## Downloading and Updating Models

Models are downloaded when you first set up the Clone Voice system or when you manually update them. 

```mermaid
sequenceDiagram
    participant User
    participant CodeDev as "code_dev.py"
    participant TTS as "TTS API"
    participant Registry as ".models.json"
    participant FileSystem
    
    User->>CodeDev: Run code_dev.py
    CodeDev->>TTS: Import TTS API
    TTS->>Registry: Load model registry
    CodeDev->>CodeDev: updatecache()
    CodeDev->>TTS: Initialize TTS(model_name)
    TTS->>Registry: Check if model exists
    alt Model not downloaded
        TTS->>FileSystem: Download model files
    else Model exists
        TTS->>FileSystem: Verify model files
    end
    TTS->>CodeDev: Return TTS instance
    CodeDev->>User: Model ready for use
```

### Steps to Download/Update Models

1. When you run `code_dev.py`, it initializes the TTS API and loads the model registry
2. The script first updates the cache timestamps to prevent unnecessary updates
3. It then initializes the text-to-speech and voice conversion models
4. If the models are not already downloaded, the TTS API will download them based on the URLs in the model registry
5. Models are stored in their respective directories under the `tts/` folder

The file `code_dev.py` contains a function `updatecache()` that prevents unnecessary model updates when no network proxy is available, which is especially useful for users in regions with limited internet access.

Sources: [code_dev.py]()

## Model Caching

Clone Voice implements a caching mechanism to improve performance and reduce model loading times. The cache is stored in the `tts_cache/` directory.

```mermaid
flowchart LR
    TTS["TTS API"] --> |"Uses"| Cache["tts_cache/"]
    Cache --> |"Contains"| CacheFile["cache (JSON file)"]
    Cache --> |"Contains"| ModelCache["Cached model components"]
    
    CodeDev["code_dev.py"] --> |"Updates timestamps"| CacheFile
    CacheFile --> |"References"| ModelCache
```

The cache system works as follows:

1. The `tts_cache/cache` file is a JSON file that tracks cached model components
2. Each entry includes:
   - An identifier for the cached component
   - A file name hash
   - A timestamp
   - A unique identifier

3. The `updatecache()` function in `code_dev.py` updates the timestamps of existing cache entries to prevent them from being considered outdated

This caching mechanism helps reduce model loading times by maintaining preloaded model components in memory.

Sources: [code_dev.py](), [tts_cache/cache]()

## Working with Custom Models

Clone Voice supports using custom models that you may have trained or obtained from other sources. These models are stored in the `tts/mymodels/` directory.

```mermaid
flowchart TD
    User["User"] --> |"Creates/Adds"| CustomModel["Custom Model"]
    CustomModel --> |"Placed in"| ModelDir["tts/mymodels/MODEL_NAME/"]
    ModelDir --> |"Contains"| ModelFiles["model.pth, config.json, etc."]
    
    GetModels["get_models() function"] --> |"Scans"| ModelDir
    GetModels --> |"Returns"| ModelList["List of available models"]
    
    User --> |"Selects from"| ModelList
    ModelList --> |"Used by"| System["Clone Voice System"]
```

### Custom Model Directory Structure

Custom models should be placed in individual directories under `tts/mymodels/`. Each model directory should follow the correct structure expected by the TTS system.

### Accessing Custom Models

The system includes a function `get_models()` in `test.py` that can scan a model directory and return a list of available models:

```python
def get_models(path):
    objs={}
    for it in os.listdir(path):
        if re.match(r'^[0-9a-zA-Z_-]+$',it):
            objs[it]=None
    return objs
```

This function is used to list model directories that follow the naming convention (alphanumeric characters, underscores, and hyphens).

Sources: [test.py](), [.gitignore]()

## Docker Deployment Considerations

When deploying Clone Voice with Docker, the model directories need to be mounted as volumes to make them accessible to the container.

```mermaid
flowchart TD
    Host["Host System"] --> |"Contains"| HostModels["tts/ Model Directories"]
    Docker["Docker Container"] --> |"Mounts"| HostModels
    Docker --> |"Mounts"| Registry["Host .models.json"]
    
    HostModels --> |"Contains"| XTTS["XTTS v2 Model"]
    HostModels --> |"Contains"| FreeVC["FreeVC24 Model"]
    HostModels --> |"Contains"| WavLM["WavLM Model"]
    
    Registry --> |"Used by"| TTS["TTS API in Container"]
    TTS --> |"Accesses"| XTTS
    TTS --> |"Accesses"| FreeVC
    TTS --> |"Accesses"| WavLM
```

The Docker Compose files show how the model directories and registry are mounted:

```yaml
volumes:
  - ./../../tts/tts_models--multilingual--multi-dataset--xtts_v2:/app/tts/tts_models--multilingual--multi-dataset--xtts_v2
  - ./../../tts/voice_conversion_models--multilingual--vctk--freevc24:/app/tts/voice_conversion_models--multilingual--vctk--freevc24
  - ./../../tts/wavlm:/app/tts/wavlm
  - .models.json:/opt/conda/lib/python3.10/site-packages/TTS/.models.json
```

This configuration ensures that the Docker container has access to the same model files as the host system, and that the model registry is properly configured.

Sources: [docker/up@gpu/docker-compose.yml](), [docker/up@cpu/docker-compose.yml]()

## Best Practices for Model Management

Here are some recommended best practices for managing models in the Clone Voice system:

1. **Keep Original Models Intact**: Don't modify the original model files for XTTS v2 and FreeVC24
2. **Use the mymodels Directory**: Store all custom models in the `tts/mymodels/` directory
3. **Follow Naming Conventions**: Use alphanumeric characters, underscores, and hyphens for custom model directories
4. **Back Up Custom Models**: Regularly back up your custom models as they are not included in system updates
5. **Check Model Compatibility**: Ensure custom models are compatible with the current version of the system
6. **Monitor Disk Space**: Large model files can consume significant disk space

By following these practices, you can maintain a well-organized model directory structure and ensure smooth operation of the Clone Voice system.

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- clone/__init__.py
- code_dev.py
- params.json
- requirements.txt
- train.py
- tts_cache/cache

</details>



This guide is intended for developers who want to contribute to or modify the Clone Voice system. It covers setting up a development environment, building from source, training custom models, and understanding the system's architecture. For installation instructions for end-users, refer to [Installation & Setup](#1.1).

## Prerequisites

Before you begin development with Clone Voice, ensure you have the following:

- Python 3.8 or newer
- Git
- CUDA-capable GPU (recommended) with compatible drivers
- HTTP proxy for accessing GitHub repositories (optional but recommended)

## Development Environment Setup

Setting up your development environment involves several steps to prepare your system for working with the Clone Voice codebase.

### Clone the Repository

```bash
git clone https://github.com/jianchang512/clone-voice
cd clone-voice
```

### Create a Virtual Environment

It's recommended to use a virtual environment to avoid conflicts with other Python projects:

```bash
python -m venv venv
# On Windows
venv\Scripts\activate
# On macOS/Linux
source venv/bin/activate
```

### Install Dependencies

Install the required dependencies from the requirements files:

```bash
# For CPU-only development
pip install -r requirements.txt

# For GPU-accelerated development (recommended)
pip install -r requirements-gpu.txt
```

The system has a large number of dependencies, including TTS, PyTorch, Flask, and various audio processing libraries.

Sources: [requirements.txt:1-193]()

### Environment Variables

Create a `.env` file in the project root to configure environment variables:

```
# HTTP proxy for accessing GitHub repositories (optional)
HTTP_PROXY=your_proxy_address
HTTPS_PROXY=your_proxy_address

# Custom paths and configurations
TTS_HOME=/path/to/your/clone-voice/directory
```

### Initialize Models

Run the `code_dev.py` script to initialize the TTS models and agree to the Coqui.ai license:

```bash
python code_dev.py
```

This script is essential for source code deployment as it sets up the TTS environment, downloads or updates models, and handles the Coqui.ai license agreement.

Sources: [code_dev.py:1-47]()

## Source Code Structure

The Clone Voice repository is organized into several key components:

```mermaid
graph TD
    subgraph "Repository Structure"
        app["app.py"] --> |"Main Application"| clone["clone/ Package"]
        code_dev["code_dev.py"] --> |"Downloads Models"| tts_cache["tts_cache/"]
        train["train.py"] --> |"Custom Model Training"| models["models/mymodels/"]
        
        subgraph "Core Package"
            clone --> logic["logic.py"]
            clone --> cfg["cfg.py"]
            clone --> init["__init__.py"]
        end
        
        subgraph "Web Interface"
            app --> templates["templates/"]
            app --> static["static/"]
        end
        
        subgraph "Configuration"
            dotenv[".env"] --> app
            params["params.json"] --> train
        end
    end
```

Sources: [clone/__init__.py:1-2](), [code_dev.py:1-47](), [train.py:1-428](), [params.json:1-8]()

### Key Components

1. **app.py** - Main application entry point that serves the web interface
2. **clone/** - Core package containing the logic and configuration
3. **code_dev.py** - Script for development environment setup and model initialization
4. **train.py** - Script for training custom voice models
5. **tts_cache/** - Directory for storing downloaded TTS models
6. **models/mymodels/** - Directory for storing custom trained models

## Development Workflow

The typical development workflow for Clone Voice involves:

```mermaid
flowchart TD
    setup["Setup Environment"] --> code_dev["Run code_dev.py"]
    code_dev --> develop["Develop Features/Fix Bugs"]
    develop --> test["Test Changes"]
    test --> |"Success"| commit["Commit Changes"]
    test --> |"Failure"| develop
    
    subgraph "Custom Model Development"
        train_setup["Configure params.json"] --> run_train["Run train.py"]
        run_train --> test_model["Test Custom Model"]
        test_model --> |"Success"| integrate["Integrate with Main App"]
        test_model --> |"Needs Improvement"| adjust["Adjust Training Parameters"]
        adjust --> run_train
    end
```

Sources: [code_dev.py:1-47](), [train.py:1-428](), [params.json:1-8]()

## Building From Source

To build the application from source:

1. Set up your development environment as described above
2. Run the Flask application:
   ```bash
   python app.py
   ```
3. For creating executable builds, PyInstaller is used:
   ```bash
   # Install PyInstaller if not already installed
   pip install pyinstaller
   
   # Build the executable
   pyinstaller --onefile app.py
   ```

For more detailed information about building from source, including platform-specific instructions, see [Building from Source](#5.1).

Sources: [requirements.txt:125-126]()

## Training Custom Models

Clone Voice allows developers to train custom voice models using their own audio samples. The `train.py` script provides a web interface for this purpose.

### Training Process Flow

```mermaid
sequenceDiagram
    participant User
    participant TrainUI as "Training UI (Gradio)"
    participant DataProcessor as "Data Processor"
    participant Trainer as "Model Trainer"
    participant FileSystem as "File System"
    
    User->>TrainUI: Upload audio files
    User->>TrainUI: Select language
    User->>TrainUI: Click "Start processing data"
    TrainUI->>DataProcessor: Process audio files
    DataProcessor->>FileSystem: Create dataset directory
    DataProcessor->>FileSystem: Process and save audio samples
    DataProcessor->>TrainUI: Return processed text data
    User->>TrainUI: Edit transcriptions (optional)
    User->>TrainUI: Click "Start training"
    TrainUI->>Trainer: Start model training
    Trainer->>FileSystem: Save trained model
    Trainer->>TrainUI: Return model paths
    User->>TrainUI: Test model
    User->>TrainUI: Copy to clone-voice
```

Sources: [train.py:1-428](), [params.json:1-8]()

### Training Configuration

The training process is configured through the `params.json` file:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| port | Port for the training web interface | 5003 |
| out_path | Output path for trained models | "" (auto-determined) |
| num_epochs | Number of training epochs | 4 |
| batch_size | Batch size for training | 2 |
| grad_acumm | Gradient accumulation steps | 1 |
| max_audio_length | Maximum audio length in seconds | 10 |

Sources: [params.json:1-8](), [train.py:297-300]()

### Running the Training Interface

To start the training interface:

```bash
python train.py
```

This will launch a Gradio web interface on port 5003 (or as configured in `params.json`), which you can access in your web browser.

Sources: [train.py:421-427]()

## Development With Docker

Docker provides an isolated and reproducible environment for development and deployment.

For details on Docker-based development, see [Docker Deployment](#5.2).

## Version Management

The Clone Voice system uses a version numbering scheme defined in `clone/__init__.py`:

```python
VERSION=908
ver="0.908"
```

Version updates are managed by modifying these values. For more information about version management, see [Version Management](#5.3).

Sources: [clone/__init__.py:1-2]()

## Advanced Development Topics

### Model Cache Management

The TTS models are cached in the `tts_cache/` directory to avoid repeated downloads. The `code_dev.py` script includes a function to update the cache timestamps:

```python
def updatecache():
    # Update cache timestamps to prevent unnecessary downloads
    file=os.path.join(rootdir,'tts_cache/cache')
    if file:
        import json,time
        j=json.load(open(file,'r',encoding='utf-8'))
        for i,it in enumerate(j):
            if "time" in it and "fn" in it:
                cache_file=os.path.join(rootdir,f'tts_cache/{it["fn"]}')
                if os.path.exists(cache_file) and os.path.getsize(cache_file)>17000000:
                    it['time']=time.time()
                    j[i]=it
        json.dump(j,open(file,'w',encoding='utf-8'))
```

Sources: [code_dev.py:12-25](), [tts_cache/cache:1]()

### Development Architecture

The following diagram illustrates the development architecture and flow:

```mermaid
graph TD
    subgraph "Development Environment"
        dev_env["Development Environment Setup"]
        code_dev["code_dev.py"]
        env_vars[".env File"]
        
        dev_env --> code_dev
        env_vars --> code_dev
        code_dev --> tts_model["TTS Models Download"]
    end
    
    subgraph "Training Environment"
        train_py["train.py"]
        params["params.json"]
        training_ui["Gradio Web Interface"]
        
        params --> train_py
        train_py --> training_ui
        training_ui --> custom_model["Custom Model Training"]
    end
    
    subgraph "Application"
        app_py["app.py"]
        flask["Flask Application"]
        web_ui["Web Interface"]
        
        app_py --> flask
        flask --> web_ui
        custom_model --> app_py
    end
    
    code_dev -.-> app_py
    custom_model -.-> clone_models["models/mymodels/"]
```

Sources: [code_dev.py:1-47](), [train.py:1-428](), [params.json:1-8]()

## Testing and Debugging

### Testing Custom Models

After training a custom model, you can test it directly in the training interface before integrating it with the main application:

```python
def run_tts(lang, tts_text, speaker_audio_file):
    if XTTS_MODEL is None:
        gr.Error("Model not yet trained or loaded, please wait")
        return "Model not yet trained or loaded, please wait !!", None, None
    # ... [implementation details]
    return "Sound created!", out_path, speaker_audio_file
```

Sources: [train.py:65-92]()

### Debugging Tips

1. Check the logs for errors and warnings
2. Ensure the TTS models are correctly downloaded and cached
3. Verify that the environment variables are properly set
4. For GPU issues, check CUDA compatibility and installation
5. Use the training interface to test custom models before integrating them

## Contributing Guidelines

When contributing to the Clone Voice project:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

Follow the existing code style and organization. Ensure your changes are well-documented and include appropriate tests.

## Summary

The Development Guide provides the necessary information for developers to contribute to or modify the Clone Voice system. It covers setting up the development environment, understanding the source code structure, building from source, training custom models, and contributing to the project.

For more detailed information on specific aspects of development, refer to the relevant subsections:
- [Building from Source](#5.1)
- [Docker Deployment](#5.2)
- [Version Management](#5.3)

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app.py
- code_dev.py
- params.json
- requirements.txt
- train.py
- tts_cache/cache

</details>



This document provides comprehensive instructions for building and running the Clone Voice system from source code. It covers environment setup, dependency installation, model preparation, and application execution. If you're looking for pre-compiled installation options, see [Pre-compiled Installation](#1.1.1).

## System Requirements

Before building from source, ensure your system meets these requirements:

| Component | Minimum Requirements | Recommended |
| --------- | -------------------- | ----------- |
| Python    | 3.8                  | 3.9+ |
| GPU       | NVIDIA with CUDA support (for optimal performance) | NVIDIA RTX series |
| RAM       | 8GB                  | 16GB+ |
| Storage   | 5GB free space       | 10GB+ free space |
| OS        | Windows, Linux, macOS | Latest version with CUDA support |
| Internet  | Required for downloading models | High-speed connection |

Sources: [requirements.txt:1-193](), [code_dev.py:1-46]()

## Development Environment Setup Process

The following diagram illustrates the process of setting up the development environment and building the Clone Voice system from source:

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Create Python Environment"]
    B --> C["Install Dependencies"]
    C --> D["Configure Environment Variables"]
    D --> E["Run code_dev.py to Download Models"]
    E --> F["Run app.py to Start Application"]
    
    subgraph "Model Preparation"
        E --> E1["Download XTTS v2 Model"]
        E --> E2["Download Voice Conversion Model"]
        E1 --> E3["Configure Model Paths"]
        E2 --> E3
    end

    subgraph "Optional Components"
        F -.-> G["Custom Model Training"]
        G -.-> H["Run train.py"]
    end
```

Sources: [app.py:415-460](), [code_dev.py:1-46]()

## Step-by-Step Build Process

### 1. Clone the Repository

```bash
git clone https://github.com/jianchang512/clone-voice.git
cd clone-voice
```

### 2. Create and Activate Python Virtual Environment

Creating a virtual environment is recommended to avoid dependency conflicts:

```mermaid
flowchart LR
    subgraph "Virtual Environment Setup"
        A["Create venv"] --> B["Activate venv"]
        B --> C["Install Dependencies in venv"]
    end

    subgraph "Windows Commands"
        A1["python -m venv venv"] --> B1["venv\\Scripts\\activate"]
    end

    subgraph "Linux/Mac Commands"
        A2["python3 -m venv venv"] --> B2["source venv/bin/activate"]
    end
```

For Windows:
```bash
python -m venv venv
venv\Scripts\activate
```

For Linux/macOS:
```bash
python3 -m venv venv
source venv/bin/activate
```

Sources: [app.py:1-15](), [requirements.txt:1-10]()

### 3. Install Dependencies

Install the required dependencies:

```bash
# For CPU-only installation
pip install -r requirements.txt

# For GPU-enabled installation (recommended)
pip install -r requirements-gpu.txt
```

The primary dependencies include:

| Category | Key Dependencies |
|----------|-----------------|
| Web Framework | Flask, waitress |
| TTS Engine | TTS (Coqui.ai), XTTS v2 |
| Audio Processing | librosa, soundfile, pydub |
| Deep Learning | PyTorch, transformers |
| Utils | python-dotenv, tqdm |

Sources: [requirements.txt:1-193](), [app.py:7-22]()

### 4. Configure Environment Variables

Create a `.env` file in the project root directory to configure environment variables:

```
WEB_ADDRESS=127.0.0.1:9988
ENABLE_STS=0
HTTP_PROXY=your_proxy_url_if_needed
```

Key environment variables:

| Variable | Description | Default |
|----------|-------------|---------|
| WEB_ADDRESS | Host:port for the web interface | 127.0.0.1:9988 |
| ENABLE_STS | Enable speech-to-speech conversion | 0 (disabled) |
| HTTP_PROXY | Proxy for downloading models | None |

Sources: [app.py:21-26](), [code_dev.py:8-10](), [train.py:28-34]()

### 5. Download and Initialize Models

Run `code_dev.py` to download and initialize the required models:

```bash
python code_dev.py
```

This script:
1. Prompts for agreement to Coqui.ai's terms
2. Downloads necessary TTS models
3. Initializes the cache
4. Checks if CUDA is available

> **Important**: When prompted, enter 'y' to agree to the Coqui.ai license. If you're behind a firewall, set the HTTP_PROXY in your .env file.

Sources: [code_dev.py:1-46](), [tts_cache/cache:1]()

```mermaid
sequenceDiagram
    participant User
    participant code_dev.py
    participant TTS_API
    participant ModelServer as "Coqui.ai Model Server"
    participant Cache as "TTS Cache"
    
    User->>code_dev.py: Run script
    code_dev.py->>User: Display license agreement
    User->>code_dev.py: Input "y" to agree
    code_dev.py->>TTS_API: Initialize TTS
    TTS_API->>ModelServer: Request models
    ModelServer->>TTS_API: Download models
    TTS_API->>Cache: Store models
    code_dev.py->>User: Display completion message
```

Sources: [code_dev.py:1-46](), [tts_cache/cache:1]()

### 6. Run the Application

Now you can run the main application:

```bash
python app.py
```

The application will:
1. Start a Flask web server on the configured address
2. Initialize TTS and STS processing threads
3. Open a web browser with the user interface
4. Begin listening for TTS/STS requests

Sources: [app.py:419-460]()

## Source Code Architecture

The following diagram shows the relationship between the source files and components of the Clone Voice system:

```mermaid
graph TD
    subgraph "Entry Points"
        app["app.py"] --> Flask["Flask Web Application"]
        train["train.py"] --> Training["Training Interface"]
        code_dev["code_dev.py"] --> ModelDownload["Model Download & Setup"]
    end

    subgraph "Core Components"
        Flask --> logic["clone/logic.py"]
        logic --> TTSEngine["TTS Engine"]
        logic --> STSEngine["STS Engine"]
        TTSEngine --> Models["TTS/XTTS Models"]
        STSEngine --> Models
    end

    subgraph "Configuration"
        cfg["clone/cfg.py"] --> Flask
        env[".env File"] --> Flask
        cache["tts_cache/cache"] --> Models
    end

    subgraph "Web Interface"
        Flask --> routes["API Routes"]
        Flask --> templates["HTML Templates"]
        routes --> TTSProcessing["/tts Processing"]
        routes --> STSProcessing["/sts Processing"]
        routes --> FileUpload["/upload Handling"]
    end

    subgraph "Model Management"
        ModelDownload --> cache
        Training --> CustomModels["Custom Voice Models"]
        CustomModels --> Models
    end
```

Sources: [app.py:1-30](), [app.py:415-460](), [code_dev.py:1-46]()

## Debug and Development Workflow

The typical development workflow for Clone Voice looks like this:

```mermaid
flowchart LR
    subgraph "Development Workflow"
        A["Edit Code"] --> B["Run code_dev.py"]
        B --> C["Test Changes"]
        C --> D["Run app.py"]
        D --> A
    end

    subgraph "Debug Options"
        D -.-> E["View app.log"]
        D -.-> F["Check Console Output"]
    end

    subgraph "Custom Model"
        G["Prepare Voice Samples"] -.-> H["Edit params.json"]
        H -.-> I["Run train.py"]
        I -.-> D
    end
```

Sources: [app.py:31-55](), [train.py:139-427]()

## Train Custom Models (Optional)

If you want to train custom voice models, configure `params.json` and run:

```bash
python train.py
```

This will:
1. Open a training interface in a web browser
2. Guide you through uploading voice samples
3. Process and prepare the training data
4. Train a custom XTTS model
5. Allow you to test and use your custom voice model

Key training parameters in `params.json`:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| port | Port for the training UI | 5003 |
| num_epochs | Number of training epochs | 4 |
| batch_size | Batch size for training | 2 |
| grad_acumm | Gradient accumulation steps | 1 |
| max_audio_length | Maximum audio length in seconds | 10 |

Sources: [train.py:1-427](), [params.json:1-8]()

## Troubleshooting

Common issues when building from source:

| Problem | Possible Solution |
|---------|------------------|
| Missing models | Run `code_dev.py` to download models |
| Network errors during model download | Configure HTTP_PROXY in .env file |
| CUDA not detected | Install appropriate CUDA toolkit for your GPU |
| Import errors | Ensure all dependencies are installed correctly |
| App crashes on startup | Check app.log for detailed error messages |
| "Model not found" errors | Verify the model files in tts/ directory |

Sources: [app.py:415-460](), [code_dev.py:9-10]()

## Deployment Considerations

For deploying a built-from-source installation in production environments:

- Set `WEB_ADDRESS` to `0.0.0.0:port` to allow external connections
- Consider using a reverse proxy (Nginx/Apache) for SSL termination
- Use a process manager like systemd or supervisor to keep the application running
- Ensure CUDA drivers are properly installed for GPU acceleration
- Configure appropriate file permissions for the application directories

Sources: [app.py:449-454]()

## Next Steps

After successfully building from source, you may want to:

- Explore the [User Guide](#3) for using the system
- Learn about [API Reference](#2.4) for integrating with other applications
- Read about [Docker Deployment](#5.2) for containerized deployment
- Check [Environment Variables](#4.1) for advanced configuration options

Sources: [app.py:1-15](), [code_dev.py:1-10]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .dockerignore
- .github/workflows/docker-image-tag-commit.yml
- docker/build@source/dockerfile
- docker/up@cpu/.models.json
- docker/up@cpu/docker-compose.yml
- docker/up@gpu/.models.json
- docker/up@gpu/docker-compose.yml

</details>



This page provides a comprehensive guide for deploying the Clone Voice system using Docker. Docker deployment offers a consistent, isolated environment for running the voice cloning application without requiring complex system-level configuration. This document covers both CPU and GPU deployment options, custom configurations, and troubleshooting.

For information about building the system from source without Docker, see [Building from Source](#5.1).

## Deployment Options

Clone Voice provides two pre-configured Docker deployment options:

1. **CPU Deployment** - For systems without a GPU or for testing purposes
2. **GPU Deployment** - For systems with NVIDIA GPUs, providing accelerated performance

Both deployment methods use the same Docker image but are configured differently through Docker Compose files and environment variables.

```mermaid
flowchart TB
    subgraph "Deployment Options"
        CPU["CPU Deployment"]
        GPU["GPU Deployment"]
    end
    
    subgraph "Docker Components"
        Image["Docker Image\njianchang512/clone-voice:main"]
        CPU --> Image
        GPU --> Image
        Image --> Volumes["Volume Mounts\n- Models\n- Cache"]
        Image --> EnvVars["Environment Variables\n- DEVICE\n- LANG\n- etc."]
    end
    
    subgraph "Host System"
        CPUHost["CPU Only"]
        GPUHost["NVIDIA GPU\nwith CUDA"]
        CPU --> CPUHost
        GPU --> GPUHost
    end
```

Sources: [docker/up@cpu/docker-compose.yml](), [docker/up@gpu/docker-compose.yml](), [docker/build@source/dockerfile]()

## Prerequisites

Before deploying with Docker, ensure you have:

1. Docker and Docker Compose installed on your system
2. For GPU deployment: NVIDIA GPU with compatible drivers and NVIDIA Container Toolkit installed
3. Sufficient disk space for the Docker image (~4GB) and model files (~3-4GB)

## Using Pre-built Docker Images

The Clone Voice system provides pre-built Docker images available on Docker Hub and GitHub Container Registry.

```mermaid
sequenceDiagram
    participant User
    participant DockerHub as "Docker Hub"
    participant GHCR as "GitHub Container Registry"
    participant LocalDocker as "Local Docker Environment"
    participant CloneVoice as "Clone Voice Web Interface"
    
    User->>LocalDocker: Pull image
    LocalDocker->>DockerHub: Request "jianchang512/clone-voice:main"
    DockerHub->>LocalDocker: Download image
    
    alt Using GitHub Container Registry
        LocalDocker->>GHCR: Request "ghcr.io/jianchang512/clone-voice:main"
        GHCR->>LocalDocker: Download image
    end
    
    User->>LocalDocker: Run container
    LocalDocker->>CloneVoice: Start application
    CloneVoice->>User: Access web interface (port 9988)
```

Sources: [.github/workflows/docker-image-tag-commit.yml]()

### Pulling the Docker Image

Pull the latest Docker image using:

```bash
# From Docker Hub
docker pull jianchang512/clone-voice:main

# Or from GitHub Container Registry
docker pull ghcr.io/jianchang512/clone-voice:main
```

## CPU Deployment

The CPU deployment option is suitable for systems without a GPU or for testing purposes. It uses the same Docker image but configures it to run on CPU only.

### Docker Compose Configuration

The CPU deployment uses a Docker Compose file located at `docker/up@cpu/docker-compose.yml`.

Key components:
- Sets `DEVICE=CPU` in environment variables
- Maps port 9988 to host system
- Mounts volume directories for models and cache

```yaml
services:
  clone-voice:
    image: jianchang512/clone-voice:main
    container_name: clone-voice
    environment:
      - DEVICE=CPU
      - LANG=zh
      - PYTHONUNBUFFERED=1
    ports:
      - "9988:9988"
    volumes:
      - ./../../tts/tts_models--multilingual--multi-dataset--xtts_v2:/app/tts/tts_models--multilingual--multi-dataset--xtts_v2
      - ./../../tts/voice_conversion_models--multilingual--vctk--freevc24:/app/tts/voice_conversion_models--multilingual--vctk--freevc24
      - ./../../tts/wavlm:/app/tts/wavlm
      - .models.json:/opt/conda/lib/python3.10/site-packages/TTS/.models.json
```

Sources: [docker/up@cpu/docker-compose.yml]()

### Running CPU Deployment

To run the CPU deployment, navigate to the `docker/up@cpu` directory and run:

```bash
cd docker/up@cpu
docker-compose up -d
```

Access the web interface at `http://localhost:9988`.

## GPU Deployment

The GPU deployment option leverages NVIDIA GPUs for accelerated performance. It requires NVIDIA Container Toolkit to be installed on the host system.

### Docker Compose Configuration

The GPU deployment uses a Docker Compose file located at `docker/up@gpu/docker-compose.yml`.

Key differences from CPU deployment:
- Sets `DEVICE=CUDA` in environment variables
- Configures GPU resources using Docker Compose deploy settings
- Otherwise identical volume mounts and port mappings

```yaml
services:
  clone-voice:
    image: jianchang512/clone-voice:main
    container_name: clone-voice
    environment:
      - DEVICE=CUDA
      - LANG=zh
      - PYTHONUNBUFFERED=1
    ports:
      - "9988:9988"
    volumes:
      - ./../../tts/tts_models--multilingual--multi-dataset--xtts_v2:/app/tts/tts_models--multilingual--multi-dataset--xtts_v2
      - ./../../tts/voice_conversion_models--multilingual--vctk--freevc24:/app/tts/voice_conversion_models--multilingual--vctk--freevc24
      - ./../../tts/wavlm:/app/tts/wavlm
      - .models.json:/opt/conda/lib/python3.10/site-packages/TTS/.models.json
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              capabilities: [ gpu ]
```

Sources: [docker/up@gpu/docker-compose.yml]()

### Running GPU Deployment

To run the GPU deployment, navigate to the `docker/up@gpu` directory and run:

```bash
cd docker/up@gpu
docker-compose up -d
```

Access the web interface at `http://localhost:9988`.

## Docker Container Architecture

The Docker container runs the Clone Voice application in an isolated environment with all necessary dependencies pre-installed.

```mermaid
flowchart TD
    subgraph "Docker Container"
        direction TB
        Flask["Flask Application\n(app.py)"]
        TTS["TTS System\n(xtts_v2 model)"]
        ModelFiles["Model Files\n(Volume Mount)"]
        Cache["TTS Cache\n(Volume Mount)"]
        
        Flask --> TTS
        TTS --> ModelFiles
        TTS --> Cache
    end
    
    subgraph "Host System"
        Browser["Web Browser"]
        ModelStorage["Model Storage Directory"]
        CacheStorage["Cache Storage Directory"]
    end
    
    Browser <--> |"HTTP (Port 9988)"| Flask
    ModelStorage <--> |"Volume Mount"| ModelFiles
    CacheStorage <--> |"Volume Mount"| Cache
    
    subgraph "Processing Device"
        CPU["CPU Processing"]
        GPU["GPU Processing\n(CUDA)"]
    end
    
    TTS --> CPU
    TTS --> GPU
```

Sources: [docker/build@source/dockerfile](), [docker/up@cpu/docker-compose.yml](), [docker/up@gpu/docker-compose.yml]()

## Volume Mounts and Data Persistence

The Docker container uses volume mounts to persist data and models between container restarts. This approach has two key benefits:

1. Models are not included in the Docker image, reducing its size
2. Downloaded models and voice samples persist across container restarts

The key volume mounts include:

| Host Path | Container Path | Purpose |
|-----------|---------------|---------|
| `./../../tts/tts_models--multilingual--multi-dataset--xtts_v2` | `/app/tts/tts_models--multilingual--multi-dataset--xtts_v2` | Main XTTS model files |
| `./../../tts/voice_conversion_models--multilingual--vctk--freevc24` | `/app/tts/voice_conversion_models--multilingual--vctk--freevc24` | Voice conversion model files |
| `./../../tts/wavlm` | `/app/tts/wavlm` | WavLM model files |
| `.models.json` | `/opt/conda/lib/python3.10/site-packages/TTS/.models.json` | Model configuration file |

Sources: [docker/up@gpu/docker-compose.yml](), [docker/up@cpu/docker-compose.yml]()

## Environment Variables

The Docker container's behavior can be customized using environment variables:

| Variable | Description | Default Value | Options |
|----------|-------------|---------------|---------|
| `DEVICE` | Processing device to use | `CUDA` (GPU) or `CPU` | `CUDA`, `CPU` |
| `LANG` | Interface language | `zh` | `zh`, `en`, etc. |
| `WEB_ADDRESS` | Web interface address | `0.0.0.0:9988` | Any valid address:port |
| `ENABLE_STS` | Enable speech-to-speech conversion | `1` | `0` (disabled), `1` (enabled) |
| `PYTHONUNBUFFERED` | Python unbuffered mode for logging | `1` | `0`, `1` |

Sources: [docker/build@source/dockerfile](), [docker/up@gpu/docker-compose.yml](), [docker/up@cpu/docker-compose.yml]()

## Building Custom Docker Images

You can build custom Docker images from the source code if you need to modify the application or use a different base image.

### Dockerfile Structure

The main Dockerfile is located at `docker/build@source/dockerfile`:

```dockerfile
FROM pytorch/pytorch:2.3.1-cuda12.1-cudnn8-runtime

WORKDIR /app

RUN apt-get update && apt-get install -y \
    python3-pip \
    libgl1-mesa-glx \
    libsm6 \
    libxext6 \
    libglib2.0-0 \
    libxrender-dev \
    git \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

RUN pip3 install --upgrade pip

COPY ./requirements.txt /app/requirements.txt
RUN pip3 install --no-cache-dir -r requirements.txt

COPY . /app

ENV WEB_ADDRESS=0.0.0.0:9988
ENV ENABLE_STS=1
ENV DEVICE=CUDA
ENV PYTHONUNBUFFERED=1

EXPOSE 9988

VOLUME /app/tts
VOLUME /app/tts_cache

CMD ["python", "app.py"]
```

Key components:
- Base image: PyTorch with CUDA support
- System dependencies: FFmpeg and various libraries
- Python dependencies from requirements.txt
- Default environment variables
- Exposed port: 9988
- Defined volumes for data persistence

Sources: [docker/build@source/dockerfile]()

### Building the Docker Image

To build a custom Docker image:

```bash
# Clone the repository
git clone https://github.com/jianchang512/clone-voice.git
cd clone-voice

# Build the Docker image
docker build -t custom-clone-voice -f docker/build@source/dockerfile .
```

### Files Excluded During Build

The `.dockerignore` file prevents unnecessary files from being included in the Docker image:

```
.git/
.github/
.vscode/
cache/
docker/
tts/
.dockerignore
.gitignore
.env
app.log
environment.yml
runapp.bat
runtrain.bat
# Ignore generated files
**/*.pyc
```

This reduces the Docker image size and build time by excluding large directories (like `tts/` which contains the models) and development-specific files.

Sources: [.dockerignore]()

## Automated Docker Builds

The repository includes GitHub Actions workflows for automatically building and publishing Docker images on code changes.

```mermaid
flowchart TD
    subgraph "GitHub Actions Workflow"
        Push["Push to main branch"]
        Checkout["Checkout code"]
        Setup["Setup Docker Buildx"]
        Login["Login to Docker Hub & GHCR"]
        Build["Build and push image"]
        
        Push --> Checkout
        Checkout --> Setup
        Setup --> Login
        Login --> Build
    end
    
    subgraph "Docker Image Tags"
        MainTag["jianchang512/clone-voice:main"]
        CommitTag["jianchang512/clone-voice:commit-hash"]
        GHCRMainTag["ghcr.io/jianchang512/clone-voice:main"]
        GHCRCommitTag["ghcr.io/jianchang512/clone-voice:commit-hash"]
    end
    
    Build --> MainTag
    Build --> CommitTag
    Build --> GHCRMainTag
    Build --> GHCRCommitTag
    
    User["End User"] --> MainTag
    User --> GHCRMainTag
```

Sources: [.github/workflows/docker-image-tag-commit.yml]()

The workflow automatically:
1. Builds the Docker image when changes are pushed to the main branch
2. Tags the image with both `main` and the specific commit hash
3. Pushes to both Docker Hub and GitHub Container Registry

## Model Files Configuration

The Docker deployment uses a custom `.models.json` file that's mounted into the container. This file defines available models, their locations, and metadata.

The file is mounted at `/opt/conda/lib/python3.10/site-packages/TTS/.models.json` inside the container and includes configurations for:

- XTTS v2 model
- Various language-specific models
- Vocoder models

Sources: [docker/up@cpu/.models.json](), [docker/up@gpu/.models.json]()

## Troubleshooting

Here are some common issues and their solutions:

### Container Fails to Start with GPU Deployment

**Issue**: The container exits immediately when trying to use GPU deployment.

**Solution**: 
- Verify NVIDIA drivers are properly installed on the host
- Ensure NVIDIA Container Toolkit is installed
- Check that the GPU is compatible with the CUDA version in the image
- Run `nvidia-smi` on the host to verify GPU functionality

### Models Not Found

**Issue**: The application reports missing model files.

**Solution**:
- Ensure the volume paths in docker-compose.yml point to valid directories containing the models
- If models are missing, they need to be downloaded first - run the container in interactive mode to download them
- Verify the `.models.json` file is correctly mounted

### Port Conflicts

**Issue**: Cannot access the web interface on port 9988.

**Solution**:
- Check if another service is using port 9988
- Modify the port mapping in the docker-compose.yml file (e.g., change to `"9989:9988"`)

## Summary

Docker deployment provides a consistent, isolated environment for running the Clone Voice system. It offers both CPU and GPU deployment options through pre-configured Docker Compose files, with the ability to customize various aspects of the deployment through environment variables and volume mounts.

The pre-built Docker images are available on both Docker Hub and GitHub Container Registry, making deployment straightforward regardless of your preferred container registry.

For more complex customization needs, you can build your own Docker image using the provided Dockerfile, or contribute to the automated build process through GitHub Actions.

---

# Page: Version Management

# Version Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- clone/__init__.py
- version.json

</details>



## Purpose and Scope

This document describes the version management system used in the Clone Voice repository. It covers how version information is stored, updated, and used throughout the application. This includes the versioning scheme, version storage locations, update processes, and release procedures. For information about deployment options and installation, see [Installation & Setup](#1.1).

## Versioning Scheme

Clone Voice uses a decimal versioning scheme in the format `0.XXX` where XXX is an incremental version number. The version is represented in two forms:

1. A string format with a 'v' prefix (e.g., "v0.907")
2. A numeric format (e.g., 907)

The numeric version allows for easy comparison of version numbers programmatically, while the string version is used for display purposes in user interfaces and release tags.

```mermaid
graph TD
    subgraph "Versioning Scheme"
        VersionFormat["Version Format"] --> StringVer["String Version: v0.XXX"]
        VersionFormat --> NumericVer["Numeric Version: XXX"]
        StringVer --> |"Used for"| Display["Display & Tags"]
        NumericVer --> |"Used for"| Comparison["Version Comparison"]
    end
```

Sources: [version.json:1-5](), [clone/__init__.py:1-2]()

## Version Storage Locations

Version information is stored in two primary locations in the codebase:

1. **version.json**: A JSON file in the root directory containing both string and numeric representations
2. **clone/__init__.py**: Python module initialization file containing version constants

This dual storage approach serves different purposes - the JSON file is easily readable by external tools and deployment scripts, while the Python constants are accessible from within the application code.

```mermaid
graph TD
    subgraph "Version Storage"
        VersionInfo["Version Information"]
        VersionInfo --> VersionJson["version.json"]
        VersionInfo --> InitPy["clone/__init__.py"]
        
        VersionJson --> |"Contains"| JsonString["version: String (v0.XXX)"]
        VersionJson --> |"Contains"| JsonNum["version_num: Integer"]
        
        InitPy --> |"Contains"| PyVERSION["VERSION: Integer"]
        InitPy --> |"Contains"| PyVer["ver: String (0.XXX)"]
    end
```

Sources: [version.json:1-5](), [clone/__init__.py:1-2]()

## Version Update Process

When releasing a new version of Clone Voice, the version numbers must be updated in both storage locations. This is a manual process performed by developers before creating a new release.

```mermaid
flowchart TD
    Start["Start Version Update"] --> IdentifyChanges["Identify Changes for Release"]
    IdentifyChanges --> DetermineVersion["Determine New Version Number"]
    DetermineVersion --> UpdateVersionJson["Update version.json"]
    UpdateVersionJson --> UpdateInitPy["Update clone/__init__.py"]
    UpdateInitPy --> CommitChanges["Commit Version Changes"]
    CommitChanges --> CreateRelease["Create GitHub Release"]
    CreateRelease --> BuildPrecompiled["Build Pre-compiled Version"]
    BuildPrecompiled --> PublishRelease["Publish Release"]
    PublishRelease --> End["End Version Update"]
```

Sources: [version.json:1-5](), [clone/__init__.py:1-2](), [README.md:41-43]()

## Version Checking and Updates

The application includes a mechanism to check for updates when launched. This process connects to external sources to verify if newer versions are available and can potentially download updated models.

```mermaid
sequenceDiagram
    participant User
    participant App as "Clone Voice App"
    participant VersionCheck as "Version Check System"
    participant ExternalRepo as "GitHub Repository"
    
    User->>App: Launch application
    App->>VersionCheck: Check current version
    VersionCheck->>ExternalRepo: Request latest version info
    ExternalRepo->>VersionCheck: Return version information
    
    alt New version available
        VersionCheck->>App: Notify about new version
        App->>User: Display update notification
    else Current version
        VersionCheck->>App: Confirm current version
    end
    
    Note over App,VersionCheck: Model updates use a similar mechanism
```

Sources: [README.md:87-103]()

## Model Version Management

The Clone Voice system not only manages its own application version but also handles versioning of the underlying XTTS models. The application verifies model integrity using MD5 checksums and can download updated models when needed.

```mermaid
graph TD
    subgraph "Model Version Management"
        AppStart["Application Start"] --> CheckModelVersions["Check Model Versions"]
        CheckModelVersions --> |"Compare MD5 Checksums"| VerifyIntegrity["Verify Model Integrity"]
        
        VerifyIntegrity --> |"If outdated"| UpdateModels["Download Updated Models"]
        VerifyIntegrity --> |"If current"| UseExisting["Use Existing Models"]
        
        UpdateModels --> DownloadFromHF["Download from HuggingFace"]
        DownloadFromHF --> StoreModels["Store Models in tts Directory"]
    end
```

Sources: [README.md:87-103](), [README.md:47-49]()

## Disabling Automatic Updates

The system is configured to check for updates on each startup by default. For users who prefer to disable this behavior, the README provides instructions for modifying the underlying TTS package:

1. Locate the `manage.py` file in the virtual environment's site-packages
2. Comment out the code block responsible for MD5 checksum verification

This modification prevents the automatic model update checks during application startup.

Sources: [README.md:87-103]()

## Release Distribution

The Clone Voice system is distributed in two primary forms:

1. **Pre-compiled Release**: A Windows executable with separate model downloads
2. **Source Code**: The complete source code for users who need to build from source

```mermaid
flowchart TD
    subgraph "Release Distribution System"
        NewVersion["New Version Ready"] --> CreateRelease["Create GitHub Release"]
        
        CreateRelease --> CompileExe["Compile app.exe"]
        CreateRelease --> PackageSource["Package Source Code"]
        
        CompileExe --> UploadExe["Upload app.exe to Releases"]
        PackageSource --> UploadSource["Push to GitHub Repository"]
        
        UploadExe --> ReleaseModels["Release Model Files"]
        ReleaseModels --> ReleaseComplete["Release Complete"]
        UploadSource --> ReleaseComplete
    end
```

Sources: [README.md:39-56](), [README.md:61-84]()

## Version-Related Troubleshooting

When users encounter issues related to versioning or updates, most problems stem from:

1. **Proxy Configuration**: When downloading models from external sources
2. **Incomplete Model Downloads**: When updates are interrupted
3. **Version Mismatches**: Between application components

These issues typically manifest when:
- The application is being run for the first time
- Models need to be updated
- The user is trying to use a new feature that requires an updated model

Sources: [README.md:110-114](), [README.md:87-103]()

## Future Versioning Considerations

As the project evolves, the versioning system may be enhanced to support:

1. Automatic version updates
2. Model version-specific features
3. More granular semantic versioning (major.minor.patch)

These considerations will be important for maintaining backward compatibility as the application grows.