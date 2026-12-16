<!-- source: DeepWiki mcp.deepwiki.com · repo jianchang512/clone-voice · extra page Pre-compiled Installation · fetched 2026-11-12 -->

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

