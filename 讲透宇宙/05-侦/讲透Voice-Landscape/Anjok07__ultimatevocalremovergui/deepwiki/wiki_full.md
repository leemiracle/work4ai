# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [UVR.py](UVR.py)
- [requirements.txt](requirements.txt)

</details>



Ultimate Vocal Remover GUI (UVR) is an open-source application designed to extract vocals and instrumental components from audio files using state-of-the-art deep learning models. This document provides a comprehensive overview of the system architecture, key components, and basic workflow of UVR.

For installation instructions, see [Installation](#1.1). For a quick guide on how to use the application, see [Quick Start Guide](#1.2).

## Purpose and Scope

UVR enables users to:

- Separate vocals from instrumentals in music tracks
- Extract specific instrument stems (vocals, drums, bass, other)
- Process audio files in various formats (WAV, MP3, FLAC)
- Apply post-processing options to improve separation quality
- Create ensembles of multiple models for superior results

The system integrates multiple AI model architectures (VR Architecture, MDX-Net, and Demucs) into a user-friendly GUI that requires no programming knowledge to operate.

Sources: [README.md:7-16](), [UVR.py:47-51]()

## System Architecture

UVR follows a modular architecture that separates the user interface from the core audio processing functionality.

### High-Level Architecture

```mermaid
flowchart TB
    subgraph "User Interface"
        MainWindow["MainWindow (UVR.py)"]
        ModelData["ModelData Class"]
        Ensembler["Ensembler Class"]
        AudioTools["AudioTools Class"]
    end
    
    subgraph "Core Processing"
        SeparationCore["Separation Core Classes (separate.py)"]
        SpecUtils["Audio Signal Processing (spec_utils.py)"]
    end
    
    subgraph "Model Types"
        VR["VR Architecture"]
        MDX["MDX-Net Models"]
        MDXC["MDX-Net C Models"]
        Demucs["Demucs Models"]
    end
    
    User(("User")) --> MainWindow
    MainWindow --> ModelData
    MainWindow --> Ensembler
    MainWindow --> AudioTools
    ModelData --> SeparationCore
    SeparationCore --> SpecUtils
    
    SeparationCore --> VR
    SeparationCore --> MDX
    SeparationCore --> MDXC
    SeparationCore --> Demucs
```

Sources: [UVR.py:47-51](), [UVR.py:328-432](), [UVR.py:748-831](), [UVR.py:845-921]()

### Processing Pipeline

```mermaid
sequenceDiagram
    participant User
    participant MainWindow as "MainWindow"
    participant ModelData as "ModelData"
    participant Separator as "Separation Classes"
    participant Audio as "Audio Processing"
    
    User->>MainWindow: Select input file
    User->>MainWindow: Choose model type
    User->>MainWindow: Select model
    User->>MainWindow: Configure parameters
    User->>MainWindow: Start processing
    
    MainWindow->>ModelData: Initialize with parameters
    ModelData->>MainWindow: Return model configuration
    
    MainWindow->>Separator: Process file with model
    
    alt VR Architecture
        Separator->>Audio: Convert to spectrogram
        Audio->>Separator: Return spectrogram
        Separator->>Separator: Apply VR model
    else MDX-Net
        Separator->>Separator: Process with MDX model
    else Demucs
        Separator->>Separator: Process with Demucs model
    end
    
    Separator->>Audio: Post-process audio
    Audio->>Separator: Return processed audio
    Separator->>MainWindow: Return results
    MainWindow->>User: Display completion status
```

Sources: [UVR.py:1565-1597](), [UVR.py:47-51]()

## Key Components

### Main Application Class

The `MainWindow` class ([UVR.py:1272-1345]()) serves as the central controller of the application. It:

1. Creates and manages the GUI
2. Handles user input
3. Initializes processing jobs
4. Manages the model configurations

```mermaid
classDiagram
    class MainWindow {
        +inputPaths: list
        +export_path_var: StringVar
        +progress_bar_main_var: IntVar
        +command_Text: ThreadSafeConsole
        +process_initialize()
        +selection_action_process_method()
        +update_available_models()
        +assemble_model_data()
    }
    
    class ModelData {
        +model_name: str
        +process_method: str
        +model_status: bool
        +primary_stem: str
        +secondary_stem: str
        +model_path: str
        +get_model_hash()
        +get_model_data()
    }
    
    class Ensembler {
        +ensemble_outputs()
        +get_files_to_ensemble()
        +combine_audio()
    }
    
    class AudioTools {
        +align_inputs()
        +match_inputs()
        +pitch_or_time_shift()
    }
    
    MainWindow --> ModelData: creates
    MainWindow --> Ensembler: creates
    MainWindow --> AudioTools: creates
```

Sources: [UVR.py:1272-1631](), [UVR.py:328-746](), [UVR.py:748-844](), [UVR.py:845-921]()

### Model Management

The `ModelData` class ([UVR.py:328-746]()) is responsible for:

1. Loading model parameters and configurations
2. Determining model capabilities and compatibility
3. Managing model paths and model hash verification
4. Configuring processing parameters based on model type

Each model is identified by its MD5 hash, which is used to retrieve the correct configuration parameters from JSON files located in the model directories.

Sources: [UVR.py:328-746](), [UVR.py:220-238]()

### Audio Processing

Audio processing is handled by separate classes in the `separate.py` module:

| Class | Purpose |
|-------|---------|
| `SeperateVR` | Processes audio using VR Architecture models |
| `SeperateMDX` | Processes audio using MDX-Net models |
| `SeperateMDXC` | Processes audio using MDX-Net C models |
| `SeperateDemucs` | Processes audio using Demucs models |

These classes implement different approaches to audio source separation, each optimized for specific separation tasks.

Sources: [UVR.py:47-51]()

## Supported Model Architectures

UVR supports multiple AI model architectures, each with its own strengths:

### VR Architecture

The VR Architecture uses spectrogram masking techniques to separate audio sources. It:

1. Converts audio to a time-frequency representation (spectrogram)
2. Applies a neural network to create masks for each source
3. Applies masks to the original spectrogram
4. Converts the masked spectrogram back to audio

Sources: [UVR.py:452-483]()

### MDX-Net

MDX-Net models use a convolutional architecture with TFC-TDF (Time-Frequency Convolutional Time-Delay Flow) blocks:

1. Processes audio directly in chunks
2. Uses specialized layers for time and frequency domain processing
3. Supports models of varying complexity
4. Includes regular MDX models and MDX-C models with YAML configuration

Sources: [UVR.py:485-541]()

### Demucs

Demucs models use a hybrid approach:

1. Combines time and frequency domain processing
2. Can separate into multiple stems simultaneously (vocals, drums, bass, other)
3. Supports different versions (v3, v4) with varying capabilities
4. Can process in split mode for memory efficiency

Sources: [UVR.py:543-557]()

## Processing Flow

```mermaid
flowchart LR
    Audio["Input Audio"] --> ProcessInit["process_initialize()"]
    ProcessInit --> ModelSetup["assemble_model_data()"]
    ModelSetup --> Separator["separate.py Classes"]
    
    subgraph "Separation Process"
        Separator --> LoadModel["Load Model"]
        LoadModel --> PreProcess["Pre-process Audio"]
        PreProcess --> ApplyModel["Apply Model"]
        ApplyModel --> PostProcess["Post-process"]
        PostProcess --> SaveOutput["Save Output"]
    end
    
    SaveOutput --> Result["Separated Audio Files"]
```

The processing flow begins when the user clicks the "Start Processing" button, which calls `process_initialize()`:

1. The application gathers all user-selected parameters
2. Creates appropriate `ModelData` instances based on the selected processing method
3. Initializes separation classes from `separate.py`
4. Loads the selected models
5. Processes audio through the models
6. Applies any post-processing operations
7. Saves the separated audio in the selected format

Sources: [UVR.py:1565-1597](), [UVR.py:47-51]()

## User Interface Structure

The UVR user interface is built with Tkinter and organized into several key sections:

```mermaid
flowchart TB
    MainWindow["MainWindow (UVR.py)"] --> TitleLabel["Title Banner"]
    MainWindow --> FilePathsFrame["File Paths Frame"]
    MainWindow --> OptionsFrame["Options Frame"]
    MainWindow --> ConversionButton["Conversion Button"]
    MainWindow --> ProgressBar["Progress Bar"]
    MainWindow --> ConsoleFrame["Console Frame"]
    
    FilePathsFrame --> InputSelect["Select Input Files"]
    FilePathsFrame --> OutputSelect["Select Output Directory"]
    
    OptionsFrame --> SaveFormat["Save Format Options"]
    OptionsFrame --> ProcessMethod["Process Method Selection"]
    OptionsFrame --> ModelSelect["Model Selection"]
    OptionsFrame --> Parameters["Processing Parameters"]
    
    ProcessMethod --> VR["VR Architecture"]
    ProcessMethod --> MDX["MDX-Net"]
    ProcessMethod --> Demucs["Demucs"]
    ProcessMethod --> Ensemble["Ensemble Mode"]
    
    Parameters --> StemOptions["Stem Selection"]
    Parameters --> OverlapOptions["Segment/Overlap"]
    Parameters --> AdvancedOptions["Advanced Settings"]
```

Sources: [UVR.py:1634-1770](), [UVR.py:1677-1702](), [UVR.py:1704-1770]()

### File Selection Frame

The file paths frame allows users to:
- Select input audio files via file dialog
- Choose an output directory for processed files
- Open the containing folders directly from the application

Sources: [UVR.py:1677-1702]()

### Options Frame

The options frame contains:
- Output format selection (WAV, FLAC, MP3)
- Process method selection (VR, MDX-Net, Demucs, Ensemble)
- Model selection dropdown
- Processing parameters specific to each model type
- Stem selection options for multi-stem models

Sources: [UVR.py:1704-1770]()

### Console and Progress Tracking

The application provides:
- A console that displays processing status and information
- A progress bar showing the completion percentage
- Start and stop buttons to control processing

Sources: [UVR.py:1660-1673]()

## Data Flow

```mermaid
flowchart TD
    Input["Input Audio File"] --> MainWindow["MainWindow"]
    MainWindow --> ModelData["ModelData Configuration"]
    ModelData --> ModelLoad["Load Model from Disk"]
    
    ModelLoad --> ProcessAudio["Process Audio"]
    ProcessAudio --> PrimarySource["Primary Source"]
    ProcessAudio --> SecondarySource["Secondary Source"]
    
    PrimarySource --> PostProcess["Optional Post-Processing"]
    SecondarySource --> PostProcess
    
    PostProcess --> FormatConversion["Format Conversion"]
    FormatConversion --> Output["Output Audio Files"]
```

The data flow through the application follows these steps:

1. User selects input audio file(s) and output directory
2. User configures processing options and selects model
3. When processing starts, the application creates `ModelData` instances
4. `ModelData` loads the appropriate model parameters and paths
5. Separation is performed by the appropriate class in `separate.py`
6. The model creates primary and secondary stems (e.g., vocals and instrumental)
7. Optional post-processing is applied (e.g., high-end processing, vocal cleanup)
8. The resulting audio is saved in the requested format

Sources: [UVR.py:1565-1597](), [UVR.py:328-746](), [UVR.py:47-51]()

## System Requirements

UVR has different hardware and software requirements depending on the platform:

| Requirement | Specification |
|-------------|--------------|
| Operating System | Windows 10+, macOS Big Sur+, Linux (Debian/Arch-based) |
| GPU | NVIDIA GTX 1060 6GB minimum for GPU acceleration |
| CPU | Modern multicore CPU (for CPU-only processing) |
| RAM | 8GB minimum, 16GB+ recommended |
| Storage | 2GB+ for application and models |
| Python | Python 3.9+ (for manual installation) |
| Dependencies | PyTorch, FFmpeg, and various Python packages |

Sources: [README.md:236-245](), [requirements.txt:1-43]()

## Conclusion

Ultimate Vocal Remover GUI provides a user-friendly interface to powerful audio separation technology. By integrating multiple model architectures and providing extensive configuration options, it offers flexibility and high-quality results for both casual and professional users.

This overview covered the main components and architecture of the system. For more detailed information about specific aspects, refer to the other sections of this documentation.

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides comprehensive installation instructions for the Ultimate Vocal Remover GUI (UVR) on Windows, macOS, and Linux platforms. For usage instructions after installation, see [Quick Start Guide](#1.2).

## System Requirements

Before installing UVR, ensure your system meets these minimum requirements:

| Platform | Minimum Requirements | Recommended Specifications |
|----------|----------------------|----------------------------|
| Windows  | Windows 10 or higher<br>Intel/AMD 64-bit CPU (not Pentium/Celeron)<br>8GB RAM<br>Installation on C:\ drive | Windows 10/11<br>16GB+ RAM<br>Nvidia GPU with 8GB+ VRAM |
| macOS    | macOS Big Sur or higher<br>8GB RAM | macOS Monterey or higher<br>16GB+ RAM<br>Apple M1/M2 chip |
| Linux    | Debian/Ubuntu/Arch-based 64-bit system<br>8GB RAM | 16GB+ RAM<br>Nvidia GPU with CUDA support |

```mermaid
flowchart TB
    subgraph "Hardware Requirements"
        CPU["64-bit CPU"]
        RAM["Minimum 8GB RAM"]
        GPU["GPU (Optional but Recommended)"]
        VRAM["Min 6GB VRAM for Nvidia GPUs"]
    end
    
    subgraph "Platform Support"
        Win["Windows 10+"]
        Mac["macOS Big Sur+"]
        Linux["Debian/Ubuntu/Arch"]
    end
    
    CPU --> RAM
    RAM --> GPU
    GPU --> VRAM
    
    Win & Mac & Linux --> Install["Installation Options"]
    
    subgraph "Installation Options"
        WinInstaller["Windows Installer"]
        MacDMG["macOS DMG Files"]
        ManualInstall["Manual Installation"]
    end
```

Sources: [README.md:17-25](), [README.md:236-246]()

## Windows Installation

### Automated Installation (Recommended)

1. Download the installer from one of these sources:
   - [Main installer](https://github.com/Anjok07/ultimatevocalremovergui/releases/download/v5.6/UVR_v5.6.0_setup.exe)
   - For AMD/Intel GPU users: [DirectML Version](https://github.com/Anjok07/ultimatevocalremovergui/releases/download/v5.6/UVR_1_15_25_22_30_BETA_full.exe)

2. Run the installer and follow the on-screen instructions
3. **Important**: Install to the C:\ drive to avoid instability issues

### Manual Windows Installation

For users who prefer manual installation:

1. Download and extract the repository
2. Install Python 3.9.8 (ensure "Add python.exe to PATH" is checked)
3. Install dependencies via pip
4. Install optional components (FFmpeg, Rubber Band)

```mermaid
flowchart TD
    Start["Start Windows Installation"] --> Choice{"Choose Installation Method"}
    Choice -->|"Recommended"| Automated["Automated Installation"]
    Choice -->|"Advanced Users"| Manual["Manual Installation"]
    
    Automated --> DownloadA["Download Installer"]
    DownloadA --> RunA["Run Installer"]
    RunA --> InstallC["Install to C:\ Drive"]
    InstallC --> Launch["Launch Application"]
    
    Manual --> DownloadM["Download Repository"]
    DownloadM --> InstallPython["Install Python 3.9.8"]
    InstallPython --> InstallDeps["Install Dependencies:
    pip install -r requirements.txt"]
    InstallDeps --> InstallTorch["Install PyTorch:
    For NVIDIA GPU users"]
    InstallTorch --> InstallFF["Install FFmpeg (Optional)"]
    InstallFF --> InstallRB["Install Rubber Band (Optional)"]
    InstallRB --> Launch
```

Sources: [README.md:22-75]()

## macOS Installation

### DMG Installation

1. Download the appropriate DMG for your Mac:
   - [Mac M1/M2 (arm64)](https://github.com/Anjok07/ultimatevocalremovergui/releases/download/v5.6/Ultimate_Vocal_Remover_v5_6_MacOS_arm64.dmg)
   - [Mac Intel (x86_64)](https://github.com/Anjok07/ultimatevocalremovergui/releases/download/v5.6/Ultimate_Vocal_Remover_v5_6_MacOS_x86_64.dmg)

2. Mount the DMG file
3. Drag the application to your Applications folder

### Troubleshooting macOS Installation

If you encounter "App cannot be opened" errors:

1. Open Terminal and disable Gatekeeper restrictions:
   ```bash
   sudo spctl --master-disable
   ```

2. Bypass Apple's notarization check:
   ```bash
   sudo xattr -rd com.apple.quarantine /Applications/Ultimate\ Vocal\ Remover.app
   ```

### Manual macOS Installation

For advanced users who prefer manual setup:

1. Download the repository
2. Install Python 3.10
3. Install dependencies via pip
4. Install FFmpeg and Rubber Band

```mermaid
flowchart TD
    Start["Start macOS Installation"] --> Choice{"Choose Mac Type"}
    Choice -->|"Apple Silicon (M1/M2)"| ARM["Download arm64 DMG"]
    Choice -->|"Intel Mac"| X86["Download x86_64 DMG"]
    
    ARM & X86 --> Mount["Mount DMG File"]
    Mount --> DragDrop["Drag to Applications Folder"]
    DragDrop --> OpenApp["Attempt to Open App"]
    
    OpenApp --> Error{"App Opens?"}
    Error -->|"Yes"| Done["Start Using UVR"]
    Error -->|"No"| Fix["Fix Permission Issues"]
    
    Fix --> DisableGK["Disable Gatekeeper:
    sudo spctl --master-disable"]
    DisableGK --> Notarize["Bypass Notarization:
    sudo xattr -rd com.apple.quarantine /path/to/app"]
    Notarize --> Done
    
    subgraph "Manual Installation (Alternative)"
        ManualRepo["Download Repository"]
        ManualPython["Install Python 3.10"]
        ManualDeps["Install Dependencies"]
        ManualFF["Install FFmpeg"]
    end
```

Sources: [README.md:77-147]()

## Linux Installation

### Automated Installation

There is currently no automated installer for Linux. Manual installation is required.

### Manual Linux Installation

1. **Download the Repository**:
   ```bash
   git clone https://github.com/Anjok07/ultimatevocalremovergui.git
   cd ultimatevocalremovergui
   ```

2. **Install System Dependencies**:

   For Debian-based systems (Ubuntu, Mint):
   ```bash
   sudo apt update && sudo apt upgrade
   sudo apt-get install -y ffmpeg python3-pip python3-tk
   ```

   For Arch-based systems:
   ```bash
   sudo pacman -Syu
   sudo pacman -S ffmpeg python-pip tk
   ```

3. **Set Up a Virtual Environment**:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

4. **Run the Application**:
   ```bash
   python UVR.py
   ```

```mermaid
flowchart TD
    Start["Start Linux Installation"] --> ChooseDistro{"Linux Distribution"}
    ChooseDistro -->|"Debian/Ubuntu"| Debian["Install Debian Dependencies:
    sudo apt-get install -y ffmpeg python3-pip python3-tk"]
    ChooseDistro -->|"Arch-based"| Arch["Install Arch Dependencies:
    sudo pacman -S ffmpeg python-pip tk"]
    
    Debian & Arch --> Clone["Clone Repository:
    git clone https://github.com/Anjok07/ultimatevocalremovergui.git"]
    
    Clone --> Venv["Create Virtual Environment:
    python3 -m venv venv"]
    Venv --> Activate["Activate Virtual Environment:
    source venv/bin/activate"]
    Activate --> Install["Install Dependencies:
    pip install -r requirements.txt"]
    Install --> Run["Run Application:
    python UVR.py"]
```

Sources: [README.md:150-233]()

## Installation Verification and Common Issues

After installation, verify that UVR is working correctly:

1. Launch the application
2. The main interface should appear without errors
3. Try loading a sample audio file to ensure functionality

### Common Installation Issues

| Issue | Platform | Solution |
|-------|----------|----------|
| "App cannot be opened" | macOS | Use Terminal commands to bypass Gatekeeper |
| MacOS Sonoma mouse click issues | macOS | Update to the latest version of UVR |
| Memory allocation errors | All | Lower "Segment" or "Window" sizes in settings |
| FFmpeg errors | All | Ensure FFmpeg is correctly installed |
| Missing audio formats | All | Verify FFmpeg installation |
| Slow model loading | All | First-time loads are slow while caching |

```mermaid
flowchart TD
    Start["Start Application"] --> Check{"Check for Issues"}
    
    Check -->|"No Issues"| Success["Successfully Installed"]
    Check -->|"Has Issues"| ProblemType{"Identify Problem"}
    
    ProblemType -->|"MacOS Security"| MacFix["Use Terminal to
    Bypass Security"]
    ProblemType -->|"Windows Path Issues"| WinFix["Ensure Installed
    on C:\ Drive"]
    ProblemType -->|"Missing FFmpeg"| FFmpegFix["Install FFmpeg"]
    ProblemType -->|"Memory Errors"| MemFix["Lower Segment/Window Size"]
    ProblemType -->|"GPU Issues"| GPUFix["Check GPU Compatibility"]
    
    MacFix & WinFix & FFmpegFix & MemFix & GPUFix --> Retry["Retry Launch"]
    Retry --> Check
```

Sources: [README.md:251-269]()

## Dependencies and Platform-Specific Components

The installation process includes several key components:

| Component | Purpose | Installation |
|-----------|---------|------------|
| Python | Core runtime | Included in bundles or manually installed |
| PyTorch | ML framework | Included in bundles or via pip |
| FFmpeg | Audio processing | Included in bundles or manually installed |
| Rubber Band | Time stretching/pitch shifting | Included in Windows bundle or manually installed |
| Tkinter | GUI framework | Included in Python installation |

The relationship between these components and the application is illustrated below:

```mermaid
graph TD
    subgraph "Core Components"
        Python["Python Runtime"]
        PyTorch["PyTorch"]
        FFmpeg["FFmpeg"]
        RubberBand["Rubber Band"]
    end
    
    subgraph "UVR Application"
        Core["UVR Core (separate.py)"]
        GUI["UVR GUI (UVR.py)"]
        Models["ML Models"]
    end
    
    Python --> PyTorch
    Python --> GUI
    PyTorch --> Core
    FFmpeg --> Core
    RubberBand --> Core
    
    GUI --> Core
    Core --> Models
```

Sources: [README.md:20-21](), [README.md:236-246]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [UVR.py](UVR.py)
- [requirements.txt](requirements.txt)

</details>



This guide provides step-by-step instructions for using Ultimate Vocal Remover GUI to separate vocals from instrumentals or extract individual stems from music tracks. For installation instructions, see [Installation](#1.1).

## Overview

Ultimate Vocal Remover (UVR) is a powerful audio separation application that uses state-of-the-art AI models to extract vocals and various instrumental components from audio files. This guide will walk you through the basic workflow to get you started quickly.

## Basic Workflow

The fundamental process for separating audio using UVR follows these steps:

```mermaid
flowchart LR
    A["Select Input File(s)"] --> B["Choose Output Directory"]
    B --> C["Select Process Method"]
    C --> D["Choose Model"]
    D --> E["Configure Options"]
    E --> F["Start Processing"]
    F --> G["Access Results"]
```

Sources: [UVR.py:1635-1673]()

## Main Interface Components

The UVR interface is organized into several key sections that correspond to the workflow:

```mermaid
graph TD
    subgraph "MainWindow Components"
        Banner["title_Label: Application Banner"]
        FilePathsFrame["filePaths_Frame: Input/Output Selection"]
        OptionsFrame["options_Frame: Processing Configuration"]
        ConversionButton["conversion_Button: Start Processing"]
        StopButton["stop_Button: Stop Current Process"]
        SettingsButton["settings_Button: Advanced Settings"]
        ProgressBar["progressbar: Progress Indicator"]
        ConsoleFrame["console_Frame: Status Messages"]
    end
    
    FilePathsFrame --> InputSelect["filePaths_musicFile_Button: Input Selection"]
    FilePathsFrame --> OutputSelect["filePaths_saveTo_Button: Output Selection"]
    
    OptionsFrame --> FormatOptions["save_format_var: WAV/FLAC/MP3"]
    OptionsFrame --> ProcessMethod["chosen_process_method_var: Method Selection"]
    OptionsFrame --> ModelSelection["Model Selection Dropdowns"]
    OptionsFrame --> StemOptions["Stem Type Selection Dropdowns"]
    
    ModelSelection --> VRModels["vr_model_var: VR Models"]
    ModelSelection --> MDXModels["mdx_net_model_var: MDX Models"]
    ModelSelection --> DemucsModels["demucs_model_var: Demucs Models"]
    
    ConversionButton --> ProcessFunction["process_initialize()"]
    ProcessFunction --> Processing["Audio Processing"]
    Processing --> Results["Separated Audio Files"]
```

Sources: [UVR.py:1272-1673](), [UVR.py:1674-1702](), [UVR.py:1704-1769]()

## Step 1: Select Input File(s)

1. Click the **Select Input** button in the File Paths section
2. Browse and select the audio file(s) you want to process
3. The path will appear in the input field

**Note**: You can also drag and drop files directly onto the input field if your system supports it.

**Supported Formats**: WAV, MP3, FLAC, and other common audio formats

Sources: [UVR.py:1674-1692](), [UVR.py:290-326]()

## Step 2: Choose Output Directory

1. Click the **Select Output** button in the File Paths section
2. Browse and select the directory where you want to save the processed files
3. The selected path will appear in the output field

**Tip**: Click the folder icon next to the output field to open the output directory in your file explorer.

Sources: [UVR.py:1695-1702]()

## Step 3: Select Processing Method

Choose from one of the following processing methods in the dropdown menu:

| Method | Description | Best For |
|--------|-------------|----------|
| VR Architecture | Uses spectrogram masking | General-purpose separation, faster processing |
| MDX-Net | Uses TFC-TDF neural networks | High-quality vocal isolation |
| Demucs | Time and frequency domain hybrid | Multi-stem separation (vocals, drums, bass, other) |
| Ensemble | Combines multiple models | Highest quality results (slower processing) |

Sources: [UVR.py:1726-1732](), [UVR.py:47-51]()

## Step 4: Choose a Model

After selecting a processing method, choose a specific model from the corresponding dropdown menu:

```mermaid
flowchart TD
    ProcessMethod["chosen_process_method_var"]
    
    ProcessMethod -- "VR Architecture" --> VRModel["vr_model_var"]
    ProcessMethod -- "MDX-Net" --> MDXModel["mdx_net_model_var"]
    ProcessMethod -- "Demucs" --> DemucsModel["demucs_model_var"]
    ProcessMethod -- "Ensemble" --> EnsembleMode["ensemble_listbox_Option"]
    
    VRModel --> VRModelDir["VR_MODELS_DIR/*.pth"]
    MDXModel --> MDXModelDir["MDX_MODELS_DIR/*.onnx"]
    DemucsModel --> DemucsModelDir["DEMUCS_MODELS_DIR/*.yaml"]
    EnsembleMode --> CombinedModels["Multiple Selected Models"]
```

**Model Selection Tips**:
- For general vocal removal: Try VR Architecture models like "UVR-MDX-NET-Inst_HQ_3"
- For high-quality vocal isolation: Try MDX-Net models
- For separating multiple stems: Use Demucs models like "htdemucs_ft"

Sources: [UVR.py:221-224](), [UVR.py:1743-1749]()

## Step 5: Configure Options

### Output Format
Select your preferred output format using the radio buttons at the top of the Options Frame:
- **WAV**: Highest quality, uncompressed (larger files)
- **FLAC**: Lossless compression (medium size)
- **MP3**: Lossy compression (smallest files)

### Stem Selection
For multi-stem capable models (Demucs and some MDX-Net models):
- Select which stem you want to extract (Vocals, Instrumental, Bass, Drums, Other)
- Use the dropdown menu labeled "Choose Stems"

### Additional Settings
- **GPU Conversion**: Enable this option if you have a compatible GPU for faster processing
- **Normalization**: Normalizes the volume of output files

Sources: [UVR.py:1713-1723](), [UVR.py:328-627]()

## Step 6: Start Processing

1. Click the **Start Processing** button to begin
2. The progress bar will show the current status
3. The console will display processing information
4. A notification sound will play when processing is complete

**Note**: To stop processing at any time, click the Stop button (icon to the right of the Start Processing button).

```mermaid
sequenceDiagram
    participant User
    participant MainWindow
    participant ModelData
    participant Separator as "SeperateVR/MDX/Demucs"
    
    User->>MainWindow: Click Start Processing
    MainWindow->>MainWindow: process_initialize()
    MainWindow->>ModelData: Create model configuration
    MainWindow->>Separator: Initialize with ModelData
    Separator->>Separator: Process audio
    Separator-->>MainWindow: Update progress_bar_main_var
    Separator-->>MainWindow: Send status to command_Text
    Separator->>MainWindow: Return processed files
    MainWindow->>User: Play completion sound
```

Sources: [UVR.py:1642-1645]()

## Step 7: Access Your Results

1. Processed files are saved to your selected output directory
2. Files are named following the pattern: `original_filename_(Stem_Type).format`
   - Example: `song_(Vocals).wav`, `song_(Instrumental).wav`
3. Use the folder icon next to the output field to quickly open the directory

Sources: [UVR.py:1699-1700]()

## Common Options Explained

| Option | Description | When to Use |
|--------|-------------|-------------|
| GPU Conversion | Uses GPU for faster processing | When you have a compatible NVIDIA GPU (GTX 1060 6GB or better) |
| Normalization | Normalizes output volume | When you want consistent volume across outputs |
| Primary Stem Only | Only saves the main stem | When you only need vocals or one specific stem |
| Secondary Stem Only | Only saves the secondary stem | When you only need instrumentals or background |
| VR Aggressiveness | Controls separation strength | Higher values for stronger separation |
| MDX Overlap | Controls processing window overlap | Higher values for better quality (slower) |
| Segment Size | Controls memory usage | Lower values for systems with limited RAM |

Sources: [README.md:236-246](), [UVR.py:328-627]()

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Memory Error | Reduce "Segment" or "Window" sizes in advanced settings |
| Slow Processing | Enable GPU conversion if you have a compatible GPU |
| Poor Separation Quality | Try a different model or use Ensemble mode |
| Application Not Responding | Process large files in smaller segments |
| FFmpeg Error | Make sure FFmpeg is installed for non-WAV file processing |

**For Detailed Errors**: Click the Settings button and then "Error Log" to see detailed error information.

Sources: [README.md:251-268]()

## Next Steps

For more advanced usage, refer to:
- [User Interface](#2) for detailed interface components
- [Audio Separation Models](#3) for comprehensive model information
- [Advanced Processing Options](#4.3) for fine-tuning separation
- [Ensemble Mode](#3.4) for combining multiple models

Sources: [UVR.py:748-843]() - Ensembler class implementation

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UVR.py](UVR.py)
- [gui_data/app_size_values.py](gui_data/app_size_values.py)
- [gui_data/change_log.txt](gui_data/change_log.txt)
- [gui_data/constants.py](gui_data/constants.py)
- [gui_data/error_handling.py](gui_data/error_handling.py)
- [gui_data/fail_chime.wav](gui_data/fail_chime.wav)
- [gui_data/img/File.png](gui_data/img/File.png)
- [gui_data/img/GUI-Icon.ico](gui_data/img/GUI-Icon.ico)
- [gui_data/img/GUI-Icon.png](gui_data/img/GUI-Icon.png)
- [gui_data/img/UVR-banner.png](gui_data/img/UVR-banner.png)
- [gui_data/img/UVR.icns](gui_data/img/UVR.icns)
- [gui_data/img/clear.png](gui_data/img/clear.png)
- [gui_data/img/copy.png](gui_data/img/copy.png)
- [gui_data/img/down.png](gui_data/img/down.png)
- [gui_data/img/left.png](gui_data/img/left.png)
- [gui_data/img/right.png](gui_data/img/right.png)
- [gui_data/img/splash.bmp](gui_data/img/splash.bmp)
- [gui_data/model_manual_download.json](gui_data/model_manual_download.json)
- [gui_data/own_font.json](gui_data/own_font.json)
- [requirements.txt](requirements.txt)

</details>



This document provides a comprehensive overview of the User Interface (UI) for the Ultimate Vocal Remover GUI (UVR) application. It covers the main UI components, their layout, interactions, and how they connect to the core processing functionality. For information about the actual audio processing methods, see [Audio Processing Pipeline](#4).

## Overview

The UVR interface is a cross-platform GUI built with Python's Tkinter library that provides access to multiple AI-based audio separation technologies. The UI is designed to be user-friendly while offering advanced options for experienced users. It supports various processing methods, model selections, and output formats.

```mermaid
flowchart TD
    subgraph "Main UI Structure"
        MainWindow["MainWindow Class"]
        Banner["Banner Frame"]
        FilePaths["File Paths Frame"]
        Options["Options Frame"]
        Control["Control Buttons Frame"]
        Progress["Progress Bar Frame"]
        Console["Console Frame"]
    end
    
    MainWindow --> Banner
    MainWindow --> FilePaths
    MainWindow --> Options
    MainWindow --> Control
    MainWindow --> Progress
    MainWindow --> Console
    
    subgraph "User Interactions"
        FileSelection["File Selection"]
        ModelSelection["Model Selection"]
        ProcessMethod["Process Method Selection"]
        ProcessingOptions["Processing Options"]
        StartProcess["Start Processing"]
        Advanced["Advanced Settings"]
    end
    
    FilePaths <--> FileSelection
    Options <--> ModelSelection
    Options <--> ProcessMethod
    Options <--> ProcessingOptions
    Control <--> StartProcess
    Options <--> Advanced
    
    subgraph "Core Components"
        SeparationCore["Separation Core"]
        ModelData["ModelData Class"]
        Ensembler["Ensembler Class"]
        ErrorHandling["Error Handling"]
    end
    
    StartProcess --> SeparationCore
    ModelSelection --> ModelData
    ProcessMethod --> SeparationCore
```

Sources: [UVR.py:1-96](), [UVR.py:270-294](), [UVR.py:328-747]()

## Main Window Structure

The UVR application's main window is constructed through the MainWindow class in UVR.py. The UI follows a vertical layout with distinct sections for different functionalities:

```mermaid
flowchart TD
    subgraph "Window Layout"
        direction TB
        Banner["Banner (UVR-banner.png)"]
        FilePathsFrame["File Paths Frame
        - Input Files
        - Output Directory"]
        OptionsFrame["Options Frame
        - Processing Method
        - Model Selection
        - Configuration Options"]
        ControlFrame["Control Frame
        - Start/Stop Processing"]
        ProgressFrame["Progress Bar"]
        ConsoleFrame["Console Output"]
    end
    
    Banner --> FilePathsFrame
    FilePathsFrame --> OptionsFrame
    OptionsFrame --> ControlFrame
    ControlFrame --> ProgressFrame
    ProgressFrame --> ConsoleFrame
```

The main window dimensions and layout are dynamically adjusted based on the user's screen resolution, with distinct configurations for different screen sizes.

Sources: [UVR.py:223-254](), [gui_data/app_size_values.py:22-368]()

## File Selection and Output Frame

The File Paths Frame handles input audio selection and output directory specification. It supports both manual selection via buttons and drag-and-drop functionality across all supported operating systems.

```mermaid
flowchart LR
    subgraph "File Paths Frame"
        InputFile["Input File Selection"]
        InputEntry["Input Path Entry"]
        InputBrowse["Browse Button"]
        OutputDir["Output Directory Selection"]
        OutputEntry["Output Path Entry"]
        OutputBrowse["Browse Button"]
    end
    
    InputFile --> InputEntry
    InputFile --> InputBrowse
    OutputDir --> OutputEntry
    OutputDir --> OutputBrowse
    
    subgraph "File Operations"
        FileDialogs["File Dialogs"]
        DragDrop["Drag & Drop Handling"]
        FileVerification["File Verification"]
    end
    
    InputBrowse --> FileDialogs
    OutputBrowse --> FileDialogs
    DragDrop --> InputEntry
    DragDrop --> OutputEntry
    InputEntry --> FileVerification
```

The application supports multiple file selection for batch processing and verifies compatibility with the supported audio formats. Drag-and-drop functionality is implemented using the tkinterdnd2 library, with platform-specific handling for path formatting.

Sources: [UVR.py:290-326](), [gui_data/constants.py:792-799]()

## Options Frame

The Options Frame is the central control panel where users select processing methods, models, and configure processing parameters. This frame dynamically updates based on the selected processing method.

```mermaid
flowchart TD
    subgraph "Options Frame"
        ProcessMethodSelection["Process Method Selection
        - VR Architecture
        - MDX-Net
        - Demucs
        - Ensemble Mode
        - Audio Tools"]
        
        ModelSelection["Model Selection
        (Dynamic based on Method)"]
        
        ConfigOptions["Configuration Options
        (Dynamic based on Method)"]
        
        SaveFormatOptions["Save Format Options
        - WAV
        - FLAC
        - MP3"]
    end
    
    ProcessMethodSelection --> |"Updates available options"| ModelSelection
    ProcessMethodSelection --> |"Updates available parameters"| ConfigOptions
    ModelSelection --> |"Loads model parameters"| ConfigOptions
    ConfigOptions --> SaveFormatOptions
    
    subgraph "Processing Methods"
        VR["VR Architecture Options"]
        MDX["MDX-Net Options"]
        Demucs["Demucs Options"]
        Ensemble["Ensemble Options"]
        AudioTools["Audio Tools Options"]
    end
    
    ProcessMethodSelection --> |"VR Architecture"| VR
    ProcessMethodSelection --> |"MDX-Net"| MDX
    ProcessMethodSelection --> |"Demucs"| Demucs
    ProcessMethodSelection --> |"Ensemble Mode"| Ensemble
    ProcessMethodSelection --> |"Audio Tools"| AudioTools
```

The Options Frame adapts its UI elements based on the user's selections, showing only relevant options for the current processing method. This is achieved through dynamic UI rendering based on the selected options.

Sources: [UVR.py:328-607](), [gui_data/constants.py:356-357](), [gui_data/constants.py:553-664]()

## ModelData and Configuration Handling

The ModelData class serves as a crucial bridge between the UI and the processing core. It captures all user-selected options and model configurations necessary for audio processing.

```mermaid
classDiagram
    class ModelData {
        +model_name: string
        +process_method: string
        +model_status: boolean
        +model_path: string
        +primary_stem: string
        +secondary_stem: string
        +model_hash: string
        +is_ensemble_mode: boolean
        +is_secondary_model: boolean
        +get_model_hash()
        +get_model_data()
        +get_mdx_model_path()
        +get_demucs_model_path()
        +get_demucs_model_data()
        +secondary_model_data()
    }
    
    class MainWindow {
        +model_hash_table: dict
        +vr_hash_MAPPER: dict
        +mdx_hash_MAPPER: dict
        +demucs_name_select_MAPPER: dict
        +process_determine_secondary_model()
        +process_determine_vocal_split_model()
        +process_determine_demucs_pre_proc_model()
        +chosen_process_method_var: StringVar
    }
    
    ModelData --> MainWindow: "Gets data from"
```

The ModelData class collects numerous parameters from the UI based on the selected processing method and model, including:

- Processing method (VR Architecture, MDX-Net, Demucs)
- Model selection and path
- Various processing parameters (window size, batch size, overlap, etc.)
- Secondary model options
- Output format options

This information is then used by the separation core to process audio files according to the user's specifications.

Sources: [UVR.py:328-607](), [gui_data/constants.py:553-664]()

## Control and Progress Display

The Control and Progress sections provide user feedback and processing control:

```mermaid
flowchart LR
    subgraph "Control Panel"
        StartButton["Start Processing Button"]
        StopButton["Stop Processing Button"]
        ProgressBar["Progress Bar"]
        ConsoleOutput["Console Output Text Widget"]
    end
    
    StartButton --> |"Initiates"| ProcessingThread["KThread Processing"]
    ProcessingThread --> |"Updates"| ProgressBar
    ProcessingThread --> |"Logs to"| ConsoleOutput
    StopButton --> |"Terminates"| ProcessingThread
    
    subgraph "Processing State"
        ProcessingStatus["Processing Status
        - 'Start Processing'
        - 'Please wait...'
        - 'Halting process, please wait...'
        - 'Loading models...'"]
    end
    
    StartButton <--> ProcessingStatus
    StopButton <--> ProcessingStatus
```

The application uses threaded processing to keep the UI responsive while performing intensive audio separation tasks. Progress is displayed through both the progress bar and text updates in the console area.

Sources: [UVR.py:124-130](), [gui_data/constants.py:124-128]()

## Error Handling in the UI

The UVR application implements a comprehensive error handling system that communicates issues to users through the UI:

```mermaid
flowchart TD
    subgraph "Error Handling System"
        ErrorOccurs["Error Occurs During Processing"]
        ErrorHandling["error_handling Module"]
        ErrorMapper["ERROR_MAPPER Dictionary"]
        ErrorText["error_text Function"]
        ErrorDialogue["error_dialouge Function"]
        UIDisplay["Display Error in Console/Dialog"]
    end
    
    ErrorOccurs --> ErrorHandling
    ErrorHandling --> ErrorMapper
    ErrorMapper --> ErrorText
    ErrorMapper --> ErrorDialogue
    ErrorText --> UIDisplay
    ErrorDialogue --> UIDisplay
    
    subgraph "Common Error Types"
        MemoryErrors["Memory Errors (CUDA/System)"]
        ModelErrors["Model Missing Errors"]
        FileErrors["File Errors"]
        ConfigErrors["Configuration Errors"]
    end
    
    ErrorMapper --- MemoryErrors
    ErrorMapper --- ModelErrors
    ErrorMapper --- FileErrors
    ErrorMapper --- ConfigErrors
```

The error handling system maps technical error messages to user-friendly explanations and provides guidance on resolving common issues.

Sources: [gui_data/error_handling.py:1-110]()

## Cross-Platform UI Adaptations

The UVR interface adapts its appearance and behavior based on the user's operating system:

| Operating System | Adaptations |
|------------------|-------------|
| Windows | Default font sizes, standard Tkinter widgets, uses os.startfile() for opening files |
| macOS | Adjusted font sizes, specific file opener, adjusted UI element placement (banner_placement) |
| Linux | Specific right-click handling, custom file opener, different font metrics |

The application detects the operating system at startup and applies the appropriate configurations for optimal appearance and functionality on each platform.

Sources: [UVR.py:98-123](), [gui_data/app_size_values.py:142-219]()

## Theme System

The UI incorporates a theming system using the sv_ttk module for a more modern appearance:

```mermaid
flowchart LR
    subgraph "Theme System"
        SVTtk["sv_ttk Module"]
        ThemeSelection["Theme Selection"]
        TkinterWidgets["Tkinter Widgets"]
        CustomFonts["Custom Fonts"]
    end
    
    SVTtk --> TkinterWidgets
    ThemeSelection --> SVTtk
    CustomFonts --> TkinterWidgets
    
    subgraph "Font Management"
        FontChecker["font_checker Function"]
        MainFontName["MAIN_FONT_NAME: Montserrat"]
        SecFontName["SEC_FONT_NAME: Century Gothic"]
        FontPath["Font Files in gui_data/fonts/"]
    end
    
    FontChecker --> MainFontName
    FontChecker --> SecFontName
    MainFontName --> FontPath
    SecFontName --> FontPath
```

The application uses the sv_ttk module to apply a modern theme to the standard Tkinter widgets. It also includes custom font handling to ensure a consistent appearance across platforms.

Sources: [UVR.py:5](), [UVR.py:196-214](), [UVR.py:254-262]()

## Visual Elements

The UI includes various visual elements to enhance usability:

| Element | Description | Path |
|---------|-------------|------|
| GUI Icon | Application icon | gui_data/img/GUI-Icon.ico, GUI-Icon.png |
| Banner | UVR banner image | gui_data/img/UVR-banner.png |
| Navigation Icons | Icons for navigation (up, down, left, right) | gui_data/img/*.png |
| Action Icons | Icons for actions (play, pause, stop, clear, etc.) | gui_data/img/*.png |
| Splash Screen | Application splash screen | gui_data/img/splash.bmp |

The ImagePath class in app_size_values.py handles loading and scaling these images for the UI.

Sources: [gui_data/app_size_values.py:75-138](), [UVR.py:82-83](), [UVR.py:93]()

## Drag and Drop Functionality

The application supports drag and drop for file selection using the tkinterdnd2 library:

```mermaid
flowchart TD
    subgraph "Drag and Drop System"
        TkinterDnD["TkinterDnD Module"]
        DndBinding["DND Binding to Widgets"]
        DropFunction["drop() Function"]
        PathProcessing["Path Processing (OS-specific)"]
    end
    
    TkinterDnD --> DndBinding
    DndBinding --> DropFunction
    DropFunction --> PathProcessing
    PathProcessing --> |"Updates UI"| InputEntry["Input Path Entry"]
    PathProcessing --> |"Updates UI"| OutputEntry["Output Path Entry"]
    
    subgraph "OS-Specific Handling"
        WindowsDnd["Windows Path Handling"]
        MacOSDnd["macOS Path Handling"]
        LinuxDnd["Linux Path Handling"]
    end
    
    PathProcessing --> WindowsDnd
    PathProcessing --> MacOSDnd
    PathProcessing --> LinuxDnd
```

The drop() function handles platform-specific path formatting to ensure compatibility across operating systems.

Sources: [UVR.py:290-326](), [gui_data/constants.py:815-821]()

## Settings and Configuration Persistence

The application maintains user settings and configurations between sessions using a pickle-based persistence system:

```mermaid
flowchart LR
    subgraph "Settings Persistence"
        SaveData["save_data() Function"]
        LoadData["load_data() Function"]
        DefaultData["DEFAULT_DATA Dictionary"]
        DataFile["data.pkl File"]
    end
    
    SaveData --> DataFile
    LoadData --> DataFile
    DefaultData --> |"Provides defaults"| LoadData
    
    subgraph "User Interface"
        UIComponents["UI Component Values"]
        SettingsMenu["Settings Menu"]
        SaveSettings["Save Settings Button"]
        LoadSettings["Load Settings Button"]
        ResetDefaults["Reset to Default Button"]
    end
    
    UIComponents --> SaveData
    LoadData --> UIComponents
    SaveSettings --> SaveData
    LoadSettings --> LoadData
    ResetDefaults --> DefaultData
```

The save_data() and load_data() functions manage storing and retrieving user preferences, including selected models, processing methods, and various configuration options.

Sources: [UVR.py:160-189](), [gui_data/constants.py:553-785]()

## Audio Player Controls

The UI includes basic audio playback controls for previewing audio files:

```mermaid
flowchart LR
    subgraph "Audio Player Controls"
        PlayButton["Play Button"]
        PauseButton["Pause Button"]
        StopButton["Stop Button"]
        StatusLabel["Status Label"]
    end
    
    PlayButton --> |"Plays"| AudioFile["Audio File"]
    PauseButton --> |"Pauses"| AudioFile
    StopButton --> |"Stops"| AudioFile
    AudioFile --> |"Updates"| StatusLabel
    
    subgraph "Status Indicators"
        PlayingStatus["Playing Status"]
        PausedStatus["Paused Status"]
        StoppedStatus["Stopped Status"]
    end
    
    PlayButton --> PlayingStatus
    PauseButton --> PausedStatus
    StopButton --> StoppedStatus
    
    PlayingStatus --> |"Updates"| StatusLabel
    PausedStatus --> |"Updates"| StatusLabel
    StoppedStatus --> |"Updates"| StatusLabel
```

The audio player provides basic controls with status indicators to allow users to preview audio files before and after processing.

Sources: [gui_data/constants.py:491-494]()

## Summary

The UVR User Interface is designed to provide access to powerful audio separation capabilities through an intuitive interface. It combines user-friendly controls with advanced options, cross-platform compatibility, and comprehensive error handling to create a robust application for audio processing tasks.

The UI connects to the core audio processing capabilities through the ModelData class, which collects and organizes user selections for use by the separation algorithms. This modular design allows the application to support multiple processing methods while maintaining a consistent user experience.

---

# Page: Main Window Components

# Main Window Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UVR.py](UVR.py)
- [gui_data/app_size_values.py](gui_data/app_size_values.py)
- [gui_data/change_log.txt](gui_data/change_log.txt)
- [gui_data/constants.py](gui_data/constants.py)
- [gui_data/error_handling.py](gui_data/error_handling.py)
- [gui_data/model_manual_download.json](gui_data/model_manual_download.json)
- [gui_data/own_font.json](gui_data/own_font.json)
- [requirements.txt](requirements.txt)

</details>



This document provides a detailed overview of the graphical user interface (GUI) components in the main window of Ultimate Vocal Remover (UVR). For information about the audio processing workflow, see [Audio Processing Pipeline](#4), and for details on the individual models, see [Audio Separation Models](#3).

## Overview of the Main Window

The main window of UVR is built using the Tkinter library and contains several key functional areas that allow users to configure and execute audio separation tasks.

```mermaid
graph TD
    subgraph "Main Application Window"
        Banner["Banner/Image Section"]
        FilePaths["File Paths Frame"]
        Options["Options Frame"]
        ControlButtons["Control Buttons"]
        Console["Console Frame"]
        ProgressBar["Progress Bar"]
    end

    FilePaths --> InputFile["Input File Selection"]
    FilePaths --> OutputDir["Output Directory Selection"]
    
    Options --> SaveFormat["Save Format Options"]
    Options --> ProcessMethod["Process Method Selection"]
    Options --> ModelSelection["Model Selection"]
    Options --> ProcessingParams["Processing Parameters"]
    
    ControlButtons --> StartButton["Start Processing"]
    ControlButtons --> StopButton["Stop Processing"]
    
    Console --> LogOutput["Processing Log"]
    
    ProgressBar --> ProcessStatus["Conversion Progress"]
```

Sources: [UVR.py](), [gui_data/app_size_values.py:222-238]()

## Component Dimensions and Layout

The main window layout is defined by specific height values for each section, providing a consistent user interface across different operating systems.

| Component | Height (px) | Description |
|-----------|-------------|-------------|
| Banner/Image | 140 | Application banner at the top of the window |
| File Paths Frame | 75 | Area for selecting input files and output directory |
| Options Frame | 262 | Configuration options for audio processing |
| Conversion Button | 30 | Button to start/stop the processing |
| Console Frame | 141 | Text area displaying logs and operation status |
| Progress Bar | 25 | Visual indicator of processing progress |
| Total Width | 680 | Overall window width |

Sources: [gui_data/app_size_values.py:222-238](), [gui_data/app_size_values.py:248-305]()

## File Paths Frame

The File Paths Frame allows users to select input audio files and specify an output directory for the processed files.

```mermaid
graph LR
    subgraph "FilePaths Frame"
        InputSection["Input Files Section"]
        OutputSection["Output Directory Section"]
    end
    
    InputSection --> InputEntry["Input Entry Field"]
    InputSection --> BrowseInput["Browse Button"]
    InputSection --> DragDrop["Drag & Drop Zone"]
    
    OutputSection --> OutputEntry["Output Entry Field"]
    OutputSection --> BrowseOutput["Browse Button"]
    
    DragDrop --> DropFunction["drop() function"]
    BrowseInput --> FileDialog["filedialog.askopenfilename()"]
    BrowseOutput --> DirDialog["filedialog.askdirectory()"]
```

The File Paths Frame includes:

1. **Input Files Section**: 
   - Text entry field displaying selected file path(s)
   - Browse button that opens a file selection dialog
   - Support for drag-and-drop file selection 

2. **Output Directory Section**: 
   - Text entry field displaying the selected output directory
   - Browse button to open a directory selection dialog

Drag and drop functionality is implemented through the `drop()` function which processes dropped files and updates the UI accordingly.

Sources: [UVR.py:290-326](), [gui_data/app_size_values.py:248-285]()

## Options Frame

The Options Frame contains multiple sections for configuring audio processing parameters. It dynamically updates based on the selected processing method.

```mermaid
graph TD
    subgraph "Options Frame"
        SaveFormat["Save Format Options"]
        ProcessMethod["Process Method Selection"]
        ModelSelection["Model Selection"]
        ProcessingParams["Processing Parameters"]
        EnsembleOpt["Ensemble Options"]
        AudioTools["Audio Tools"]
    end
    
    SaveFormat --> FormatSelector["Format: WAV/FLAC/MP3"]
    SaveFormat --> BitRateSelector["MP3 Bit Rate Selector"]
    SaveFormat --> WavTypeSelector["WAV Type Selector"]
    
    ProcessMethod --> MethodSelector["Method Selection Dropdown"]
    ProcessMethod --> MethodOptions["Method-Specific Options"]
    
    ModelSelection --> ModelDropdown["Model Selection Dropdown"]
    ModelSelection --> SecondaryModel["Secondary Model Options"]
    
    ProcessingParams --> ParamControls["Parameter Controls"]
    
    EnsembleOpt --> AlgorithmSelector["Ensemble Algorithm"]
    EnsembleOpt --> StemPairSelector["Stem Pair Selection"]
    
    AudioTools --> ToolSelector["Audio Tool Selection"]
```

Key components in the Options Frame:

1. **Save Format Options**:
   - Radio buttons for selecting output format (WAV, FLAC, MP3)
   - Dropdown for MP3 bit rate selection when MP3 is chosen
   - WAV type selection options for WAV format

2. **Process Method Selection**:
   - Dropdown menu for selecting between VR Architecture, MDX-Net, Demucs, and Ensemble Mode
   - The available options dynamically change based on the selected method

3. **Model Selection**:
   - Dropdown menu for selecting the specific model to use
   - Options vary based on the selected processing method

4. **Processing Parameters**:
   - Method-specific parameters like Window Size, Aggression, Segment Size, etc.
   - Checkboxes for additional options like TTA, High-End Processing, etc.

5. **Ensemble Options** (when Ensemble Mode is selected):
   - Algorithm selection dropdown
   - Stem pair selection options

6. **Audio Tools** (when Audio Tools is selected):
   - Options for manual ensemble, time stretching, pitch changing, etc.

The option controls are populated based on constants defined in `constants.py` and their visibility is managed based on the selected processing method.

Sources: [gui_data/constants.py:356-357](), [gui_data/constants.py:505-507](), [gui_data/app_size_values.py:287-305]()

## Control Buttons

The Control Buttons section contains buttons to start and stop the processing operation.

```mermaid
graph LR
    subgraph "Control Buttons"
        StartButton["Start Processing Button"]
        StopButton["Stop Button"]
        SettingsButton["Settings Button"]
    end
    
    StartButton -- "Clicked" --> StartProcessingFunction["Start Processing Function"]
    StartButton -- "Text Changes" --> ButtonStates["Button States:
    - START_PROCESSING
    - WAIT_PROCESSING
    - STOP_PROCESSING"]
    
    StopButton -- "Clicked" --> StopProcessingFunction["Stop Processing Function"]
    
    SettingsButton -- "Clicked" --> SettingsMenu["Settings Menu"]
```

The Control Buttons include:

1. **Start Processing Button**:
   - Initiates the audio processing based on selected options
   - Label changes between different states:
     - "Start Processing" (ready to start)
     - "Please wait..." (during initialization)
     - "Halting process, please wait..." (when stopping)

2. **Stop Button**:
   - Halts the ongoing processing
   - Only enabled during active processing

3. **Settings Button**:
   - Opens a menu with additional settings options

The button labels are defined as constants in `constants.py` and dynamically updated based on the application state.

Sources: [gui_data/constants.py:125-128](), [gui_data/app_size_values.py:248-252]()

## Console Frame

The Console Frame displays text output providing information about the current operation, results, and error messages.

```mermaid
graph TD
    subgraph "Console Frame"
        TextArea["Text Area"]
        Scrollbar["Scrollbar"]
    end
    
    TextArea -- "Displays" --> ProcessingInfo["Processing Information"]
    TextArea -- "Displays" --> ResultInfo["Result Information"]
    TextArea -- "Displays" --> ErrorMessages["Error Messages"]
    
    ErrorMessages -- "Generated by" --> ErrorHandling["Error Handling System"]
```

The Console Frame features:

1. **Text Area**:
   - Displays real-time processing information
   - Shows operation results upon completion
   - Presents formatted error messages when issues occur

2. **Scrollbar**:
   - Allows navigation through log output

Error messages are processed through the error handling system defined in `gui_data/error_handling.py`, which formats exceptions into user-friendly messages.

Sources: [gui_data/app_size_values.py:253-254](), [gui_data/error_handling.py:81-95]()

## Progress Bar

The Progress Bar provides visual feedback on the processing status and completion percentage.

```mermaid
graph LR
    subgraph "Progress Bar"
        ProgressIndicator["Progress Indicator"]
    end
    
    ProgressIndicator -- "Updates during" --> FileProcessing["File Processing"]
    ProgressIndicator -- "Updates during" --> ModelLoading["Model Loading"]
    ProgressIndicator -- "Resets after" --> ProcessComplete["Process Completion"]
```

The Progress Bar:
- Provides visual indication of processing progress
- Updates incrementally during file processing
- Displays completion state when processing finishes
- Resets when a new operation begins

Sources: [gui_data/app_size_values.py:251-252]()

## Component Relationships to Code

The following diagram illustrates the relationships between UI components and their corresponding code implementations:

```mermaid
graph TD
    subgraph "User Interface Components"
        MainWindow["Main Window (root)"]
        Banner["Banner/Image"]
        FilePaths["File Paths Frame"]
        Options["Options Frame"]
        Controls["Control Buttons"]
        Console["Console Frame"]
        Progress["Progress Bar"]
    end
    
    subgraph "Code Implementation"
        TkRoot["Tkinter root (root)"]
        ImagePathClass["ImagePath Class"]
        FilePathsFrame["File Paths Frame Implementation"]
        OptionsFrame["Options Frame Implementation"]
        ControlButtons["Button Implementations"]
        ConsoleFrame["Console Frame Implementation"]
        ProgressBar["ttk.Progressbar Implementation"]
        Constants["Constants (constants.py)"]
        SizeValues["Size Values (app_size_values.py)"]
        ModelDataClass["ModelData Class"]
        DropFunction["drop() Function"]
    end
    
    MainWindow -- "Implemented as" --> TkRoot
    Banner -- "Uses" --> ImagePathClass
    FilePaths -- "Implemented in" --> FilePathsFrame
    FilePaths -- "Uses" --> DropFunction
    Options -- "Implemented in" --> OptionsFrame
    Options -- "Uses" --> ModelDataClass
    Options -- "Configured by" --> Constants
    Controls -- "Implemented in" --> ControlButtons
    Controls -- "Labels from" --> Constants
    Console -- "Implemented in" --> ConsoleFrame
    Progress -- "Implemented as" --> ProgressBar
    
    TkRoot -- "Sized by" --> SizeValues
    FilePathsFrame -- "Positioned by" --> SizeValues
    OptionsFrame -- "Positioned by" --> SizeValues
    ControlButtons -- "Positioned by" --> SizeValues
    ConsoleFrame -- "Positioned by" --> SizeValues
    ProgressBar -- "Positioned by" --> SizeValues
```

## Data Flow Between Components

This diagram shows how data flows between the main window components:

```mermaid
flowchart TD
    subgraph "User Input"
        FileSelection["File Selection"]
        OutputDirSelection["Output Directory Selection"]
        ProcessMethodSelection["Process Method Selection"]
        ModelSelection["Model Selection"]
        ParameterSelection["Parameter Selection"]
        StartButtonClick["Start Button Click"]
    end
    
    subgraph "Internal Processing"
        ModelDataCreation["ModelData Creation"]
        FileProcessing["File Processing"]
        ModelLoading["Model Loading"]
        AudioSeparation["Audio Separation"]
        ResultSaving["Result Saving"]
    end
    
    subgraph "User Feedback"
        ConsoleOutput["Console Output"]
        ProgressUpdate["Progress Bar Update"]
        CompletionNotification["Completion Notification"]
    end
    
    FileSelection --> FilePaths["File Paths Frame"]
    OutputDirSelection --> FilePaths
    
    ProcessMethodSelection --> Options["Options Frame"]
    ModelSelection --> Options
    ParameterSelection --> Options
    
    StartButtonClick --> Controls["Control Buttons"]
    
    FilePaths -- "Input/Output Paths" --> ModelDataCreation
    Options -- "Processing Configuration" --> ModelDataCreation
    
    Controls -- "Triggers" --> FileProcessing
    
    ModelDataCreation -- "Model Parameters" --> ModelLoading
    FileProcessing -- "Audio Data" --> AudioSeparation
    ModelLoading -- "Loaded Model" --> AudioSeparation
    AudioSeparation -- "Separated Audio" --> ResultSaving
    
    FileProcessing -- "Status Updates" --> ConsoleOutput
    ModelLoading -- "Status Updates" --> ConsoleOutput
    AudioSeparation -- "Status Updates" --> ConsoleOutput
    ResultSaving -- "Status Updates" --> ConsoleOutput
    
    FileProcessing -- "Progress" --> ProgressUpdate
    AudioSeparation -- "Progress" --> ProgressUpdate
    
    ResultSaving -- "Completion" --> CompletionNotification
    CompletionNotification -- "Displayed in" --> ConsoleOutput
```

Sources: [UVR.py:328-747](), [gui_data/app_size_values.py:222-238]()

## Conclusion

The main window of UVR provides a comprehensive user interface for audio separation tasks, organized into logical sections that guide the user through the process of selecting files, configuring processing options, executing the separation, and reviewing the results. The interface is designed to adapt to the selected processing method, showing only relevant options and controls.

The various components work together through a structured data flow, with user inputs being captured through the UI components, processed by the internal logic, and results being communicated back to the user through the console and progress bar.

---

# Page: Configuration Options

# Configuration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UVR.py](UVR.py)
- [gui_data/app_size_values.py](gui_data/app_size_values.py)
- [gui_data/change_log.txt](gui_data/change_log.txt)
- [gui_data/constants.py](gui_data/constants.py)
- [gui_data/error_handling.py](gui_data/error_handling.py)
- [gui_data/model_manual_download.json](gui_data/model_manual_download.json)
- [gui_data/own_font.json](gui_data/own_font.json)
- [requirements.txt](requirements.txt)

</details>



This page provides a comprehensive overview of the configuration options available in the Ultimate Vocal Remover GUI. Understanding these options is essential for achieving optimal audio separation results. This document covers general settings as well as architecture-specific parameters that affect how the application processes audio files.

For information about the main user interface elements, see [Main Window Components](#2.1). For details about visual customization, see [Themes and Visual Styling](#2.3).

## Configuration Categories Overview

The UVR application offers a wide range of configuration options organized into several categories, as illustrated below:

```mermaid
graph TD
    subgraph "Configuration Categories"
        General["General Options"]
        ArchSpecific["Architecture-Specific Options"]
        Output["Output Settings"]
        Advanced["Advanced Options"]
    end

    General --> DeviceOpt["Device Options"]
    General --> NormOpt["Normalization Options"]
    General --> PitchOpt["Pitch Options"]

    ArchSpecific --> VROpt["VR Architecture Options"]
    ArchSpecific --> MDXOpt["MDX-Net Options"]
    ArchSpecific --> DemucsOpt["Demucs Options"]
    ArchSpecific --> EnsembleOpt["Ensemble Mode Options"]

    Output --> FormatOpt["File Format Options"]
    Output --> QualityOpt["Quality Settings"]
    Output --> NamingOpt["Naming Options"]

    Advanced --> SecondaryOpt["Secondary Model Options"]
    Advanced --> PreProcOpt["Pre-Processing Options"]
    Advanced --> SampleOpt["Sample Mode Options"]

    classDef category fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class General,ArchSpecific,Output,Advanced category;
```

Sources: [UVR.py:327-746](), [gui_data/constants.py:553-675]()

## General Configuration Options

These settings apply across all processing methods and affect general behavior of the application.

### Device Options

| Option | Description | Default Value |
|--------|-------------|---------------|
| GPU Conversion | Enables GPU acceleration for processing (CUDA or MPS) | Off |
| Device Selection | Choose specific GPU device when multiple are available | Default |
| Use OpenCL | Use OpenCL instead of CUDA for compatible systems | Off |

### Audio Processing Options

| Option | Description | Default Value |
|--------|-------------|---------------|
| Normalization | Normalize audio levels in the output | Off |
| Semitone Shift | Adjust the pitch of output audio (range: -12 to +12) | 0 |
| Match Frequency Pitch | Match frequency and pitch characteristics | On |
| Primary Stem Only | Extract only the primary stem (vocals, instrumental, etc.) | Off |
| Secondary Stem Only | Extract only the secondary stem | Off |

Sources: [UVR.py:342-362](), [gui_data/constants.py:642-652]()

## Process Method-Specific Options

The application supports multiple audio separation architectures, each with its own configuration parameters.

### VR Architecture Options

```mermaid
graph TD
    subgraph "VR Architecture Parameters"
        Window["Window Size"] --> WindowVal["320/512/1024"]
        Aggression["Aggression Setting"] --> AggrVal["0-50 range"]
        TTA["Test Time Augmentation"] --> TTAOpt["On/Off"]
        HighEnd["High-End Processing"] --> HighEndOpt["On/Off"]
        PostProc["Post-Processing"] --> PostProcOpt["On/Off"]
        PostProcThresh["Post-Process Threshold"] --> ThreshVal["0.1-0.3 range"]
        BatchSize["Batch Size"] --> BatchSizeVal["Default/2-10"]
        CropSize["Crop Size"] --> CropSizeVal["256/512/1024"]
    end
```

| Option | Description | Default Value |
|--------|-------------|---------------|
| Window Size | FFT window size, affecting spectral resolution | 512 |
| Aggression Setting | Controls separation aggressiveness (0-50) | 5 |
| Test Time Augmentation (TTA) | Improves quality but increases processing time | Off |
| High-End Processing | Special processing for high frequencies (mirroring) | Off |
| Post-Processing | Additional cleanup of the output | Off |
| Post-Process Threshold | Controls intensity of post-processing | 0.2 |
| Batch Size | Number of segments processed together | Default |
| Crop Size | Size of audio chunks for processing | 256 |

Sources: [UVR.py:451-459](), [gui_data/constants.py:556-560]()

### MDX-Net Options

```mermaid
graph TD
    subgraph "MDX-Net Parameters"
        SegSize["Segment Size"] --> SegSizeVal["32-4000 range"]
        Overlap["Overlap"] --> OverlapVal["0.1-0.99 range"]
        BatchSize["Batch Size"] --> BatchSizeVal["Default/2-10"]
        Comp["Compensation"] --> CompVal["Auto/Custom value"]
        Denoise["Denoise Option"] --> DenoiseOpt["None/Standard/Model"]
        Invert["Invert Spectrogram"] --> InvertOpt["On/Off"]
        ChunkMDX["Chunk MDXNet"] --> ChunkOpt["On/Off"]
        MDXCSegDef["MDX-C Segment Default"] --> MDXCOpt["On/Off"]
    end
```

| Option | Description | Default Value |
|--------|-------------|---------------|
| Segment Size | Size of audio chunks for processing | 256 |
| Overlap | Overlap between segments (0.1-0.99) | Default (0.25) |
| Batch Size | Number of segments processed together | Default |
| Compensation | Volume compensation for output | Auto |
| Denoise Option | Reduce noise in output | None |
| Invert Spectrogram | Use spectral inversion for cleaner secondary stem | Off |
| Chunk MDXNet | Process audio in chunks | Off |
| MDX-C Segment Default | Use default segment size for MDX-C models | Off |

Sources: [UVR.py:486-541](), [gui_data/constants.py:604-632]()

### Demucs Options

```mermaid
graph TD
    subgraph "Demucs Parameters"
        SegSize["Segment Size"] --> SegSizeVal["Default/1-100"]
        Shifts["Shifts"] --> ShiftsVal["0-20 range"]
        Overlap["Overlap"] --> OverlapVal["0.25/0.50/0.75/0.99"]
        SplitMode["Split Mode"] --> SplitOpt["On/Off"]
        StemSel["Stem Selection"] --> StemOpt["Vocals/Instrumental/All/Others"]
        Combine["Combine Stems"] --> CombineOpt["On/Off"]
        ChunkDemucs["Chunk Demucs"] --> ChunkOpt["On/Off"]
        MarginDemucs["Margin"] --> MarginVal["11025/22050/44100"]
    end
```

| Option | Description | Default Value |
|--------|-------------|---------------|
| Segment Size | Size of audio segments for processing | Default |
| Shifts | Number of random shifts for augmentation | 2 |
| Overlap | Overlap between segments | 0.25 |
| Split Mode | Whether to split audio for processing | On |
| Stem Selection | Which stems to extract | All Stems |
| Combine Stems | Combine remaining stems instead of using inversion | On |
| Chunk Demucs | Process audio in chunks | Off |
| Margin | Margin size in samples | 44100 |

Sources: [UVR.py:543-557](), [gui_data/constants.py:597-602]()

### Ensemble Mode Options

```mermaid
graph TD
    subgraph "Ensemble Mode Parameters"
        Algorithm["Ensemble Algorithm"] --> AlgoOpt["Max/Min/Average combinations"]
        StemPair["Stem Pairing"] --> StemOpt["Vocals/Instrumental/Other/etc."]
        SaveAll["Save All Outputs"] --> SaveOpt["On/Off"]
        AppendName["Append Ensemble Name"] --> AppendOpt["On/Off"]
        WavEnsemble["WAV Ensemble"] --> WaveOpt["On/Off"]
    end
```

| Option | Description | Default Value |
|--------|-------------|---------------|
| Ensemble Algorithm | How multiple models are combined (Max/Min/Average) | Max/Min |
| Stem Pairing | How stems are paired for processing | Choose Stem Pair |
| Save All Outputs | Whether to save individual model outputs | On |
| Append Ensemble Name | Include ensemble name in filename | Off |
| WAV Ensemble | Use WAV format for ensemble intermediate files | Off |

Sources: [UVR.py:435-447](), [gui_data/constants.py:632-636]()

## Output Settings

These options control the format and quality of output audio files.

```mermaid
graph TD
    subgraph "Output Settings"
        Format["File Format"] --> FormatOpt["WAV/FLAC/MP3"]
        
        FormatOpt -->|"WAV"| WAVType["WAV Type"]
        WAVType --> PCM["PCM Types"]
        WAVType --> Float["Float Types"]
        PCM --> PCM8["PCM_U8"]
        PCM --> PCM16["PCM_16"]
        PCM --> PCM24["PCM_24"]
        PCM --> PCM32["PCM_32"]
        Float --> Float32["32-bit Float"]
        Float --> Float64["64-bit Float"]
        
        FormatOpt -->|"MP3"| MP3Bit["MP3 Bit Rate"]
        MP3Bit --> Rate96["96k"]
        MP3Bit --> Rate128["128k"]
        MP3Bit --> Rate160["160k"]
        MP3Bit --> Rate224["224k"]
        MP3Bit --> Rate256["256k"]
        MP3Bit --> Rate320["320k"]
        
        Naming["File Naming"] --> AddModel["Add Model Name"]
        Naming --> TestMode["Testing Mode Prefix"]
    end
```

| Option | Description | Default Value |
|--------|-------------|---------------|
| File Format | Output audio format (WAV, FLAC, MP3) | WAV |
| WAV Type | PCM (8/16/24/32-bit) or Float (32/64-bit) | PCM_16 |
| MP3 Bit Rate | Audio quality for MP3 output (96k-320k) | 320k |
| Add Model Name | Include model name in output filename | Off |
| Testing Mode Prefix | Add timestamp prefix to output files during testing | Off |

Sources: [UVR.py:372-375](), [gui_data/constants.py:652-665]()

## Advanced Options

### Secondary Model Options

The application allows using secondary models to enhance the separation results of the primary model.

```mermaid
graph TD
    subgraph "Secondary Model System"
        Primary["Primary Model"] --> ModelType["VR/MDX/Demucs"]
        ModelType --> SecondaryEnable["Secondary Model Enable"]
        SecondaryEnable --> SecondarySelect["Secondary Model Selection"]
        SecondarySelect --> SecondaryScale["Secondary Model Scale"]
        
        SecondaryEnable -->|"For Demucs"| StemSelect["Per-Stem Secondary Models"]
        StemSelect --> VocalsModel["Vocals Secondary Model"]
        StemSelect --> OtherModel["Other Secondary Model"]
        StemSelect --> BassModel["Bass Secondary Model"]
        StemSelect --> DrumsModel["Drums Secondary Model"]
    end
```

Each architecture (VR, MDX-Net, Demucs) has its own set of secondary model options:

| Option | Description |
|--------|-------------|
| Secondary Model Activation | Enable/disable secondary model processing |
| Secondary Model Selection | Choose model to enhance primary model results |
| Secondary Model Scale | Control influence of secondary model (0.1-1.0) |
| Per-Stem Secondary Models | For Demucs, allows different secondary models per stem |

Sources: [UVR.py:574-592](), [gui_data/constants.py:566-574](), [gui_data/constants.py:621-630]()

### Pre-Processing Options

| Option | Description | Default Value |
|--------|-------------|---------------|
| Vocal DeReverb | Remove reverb from vocals (requires model) | Off |
| DeReverb Vocal Option | Select which vocal type to process | Main Vocals Only |
| Denoise | Remove noise from output | Off |
| Pre-Process Model | For Demucs, run inference through a model first | Off |

Sources: [UVR.py:342-346](), [gui_data/constants.py:609-619]()

### Sample Mode Options

| Option | Description | Default Value |
|--------|-------------|---------------|
| Sample Mode | Process only a part of track for testing | Off |
| Sample Duration | Length of sample clip in seconds | 30 |

Sources: [gui_data/constants.py:673-674]()

## Integration with Processing Pipeline

The following diagram illustrates how configuration options integrate with the audio processing pipeline:

```mermaid
sequenceDiagram
    participant User
    participant App as "UVR Application"
    participant ModelData as "ModelData Class"
    participant Processor as "Separation Core"
    participant Output as "Output Handler"
    
    User->>App: Set configuration options
    App->>ModelData: Initialize with selected configs
    Note over ModelData: Collects all settings based on<br/>selected processing method
    
    ModelData->>ModelData: Set arch-specific options
    
    alt VR Architecture
        ModelData->>ModelData: Set window_size, aggression, etc.
    else MDX-Net
        ModelData->>ModelData: Set segment_size, overlap, etc.
    else Demucs
        ModelData->>ModelData: Set segment, shifts, etc.
    else Ensemble
        ModelData->>ModelData: Set ensemble params
    end
    
    App->>Processor: Pass ModelData to process
    Processor->>Output: Generate files based on settings
    Output->>User: Return processed audio
```

Sources: [UVR.py:327-746](), [UVR.py:46-51]()

## Effects of Configuration Options on Processing

Different configuration options affect the processing in various ways:

### Performance vs. Quality Options

| Setting | Higher Values | Lower Values |
|---------|---------------|--------------|
| Window Size (VR) | Better quality, more RAM usage | Faster processing, less RAM |
| Segment Size (MDX) | Better quality, more RAM usage | Faster processing, less RAM |
| Shifts (Demucs) | Better quality, slower processing | Faster processing, lower quality |
| Overlap | Better transitions, slower processing | Faster processing, potential artifacts |
| Batch Size | Faster on powerful GPUs, more RAM | Less RAM usage, may be slower |

### Memory Usage Impact

The following options significantly impact memory usage:

1. **GPU Conversion** - Using GPU acceleration requires GPU memory
2. **Segment Size** (MDX-Net) - Larger segments consume more memory
3. **Window Size** (VR) - Larger windows require more memory
4. **Batch Size** - Larger batch sizes need more memory
5. **TTA** (VR) - Enabling Test Time Augmentation increases memory usage

Sources: [UVR.py:451-459](), [UVR.py:486-541](), [UVR.py:543-557]()

## Saving and Loading Configuration

The application can save and load configurations using the following functions:

| Function | Description |
|----------|-------------|
| Save Current Settings | Saves all current configuration options |
| Select Saved Settings | Loads previously saved configuration |
| Reset to Default | Reverts all settings to default values |

You can save process-method-specific settings or global application settings.

Sources: [UVR.py:160-189](), [gui_data/constants.py:512-515]()

## Default Configuration

The application comes with a set of default configurations defined in the `DEFAULT_DATA` dictionary that provides sensible starting points for all options.

Key default values include:
- Process Method: MDX-Net
- Aggression Setting: 5 (VR)
- Window Size: 512 (VR)
- Segment Size: 256 (MDX)
- Shifts: 2 (Demucs)
- Overlap: 0.25 (Demucs/MDX)
- Save Format: WAV
- WAV Type: PCM_16

Sources: [gui_data/constants.py:553-675]()

---

# Page: Themes and Visual Styling

# Themes and Visual Styling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui_data/fail_chime.wav](gui_data/fail_chime.wav)
- [gui_data/img/File.png](gui_data/img/File.png)
- [gui_data/img/GUI-Icon.ico](gui_data/img/GUI-Icon.ico)
- [gui_data/img/GUI-Icon.png](gui_data/img/GUI-Icon.png)
- [gui_data/img/UVR-banner.png](gui_data/img/UVR-banner.png)
- [gui_data/img/UVR.icns](gui_data/img/UVR.icns)
- [gui_data/img/clear.png](gui_data/img/clear.png)
- [gui_data/img/copy.png](gui_data/img/copy.png)
- [gui_data/img/down.png](gui_data/img/down.png)
- [gui_data/img/left.png](gui_data/img/left.png)
- [gui_data/img/right.png](gui_data/img/right.png)
- [gui_data/img/splash.bmp](gui_data/img/splash.bmp)
- [gui_data/saved_ensembles/saved_ensembles_go_here.txt](gui_data/saved_ensembles/saved_ensembles_go_here.txt)
- [gui_data/saved_settings/saved_settings_go_here.txt](gui_data/saved_settings/saved_settings_go_here.txt)
- [gui_data/sv_ttk/__init__.py](gui_data/sv_ttk/__init__.py)
- [gui_data/sv_ttk/sun-valley.tcl](gui_data/sv_ttk/sun-valley.tcl)
- [gui_data/sv_ttk/sun-valley_darwin.tcl](gui_data/sv_ttk/sun-valley_darwin.tcl)
- [gui_data/sv_ttk/theme/dark.tcl](gui_data/sv_ttk/theme/dark.tcl)
- [gui_data/sv_ttk/theme/dark/arrow-down.png](gui_data/sv_ttk/theme/dark/arrow-down.png)
- [gui_data/sv_ttk/theme/dark/arrow-right.png](gui_data/sv_ttk/theme/dark/arrow-right.png)
- [gui_data/sv_ttk/theme/dark/arrow-up.png](gui_data/sv_ttk/theme/dark/arrow-up.png)
- [gui_data/sv_ttk/theme/dark/button-accent-disabled.png](gui_data/sv_ttk/theme/dark/button-accent-disabled.png)
- [gui_data/sv_ttk/theme/dark/button-accent-hover.png](gui_data/sv_ttk/theme/dark/button-accent-hover.png)
- [gui_data/sv_ttk/theme/dark/button-accent-pressed.png](gui_data/sv_ttk/theme/dark/button-accent-pressed.png)

</details>



This document provides a comprehensive overview of the theme system and visual styling options in the Ultimate Vocal Remover GUI (UVR). It covers the theme architecture, configuration options, and customization capabilities that give UVR its modern, user-friendly interface.

## Theme Architecture

UVR implements a modern, visually appealing interface through the "Sun Valley" theme system. This theme system provides a contemporary look with proper attention to detail across all UI elements while maintaining a consistent experience across different platforms (Windows, macOS, and Linux).

The theme architecture is built on a customized implementation of the `sv_ttk` package, which extends Tkinter's theming capabilities with a more modern appearance.

```mermaid
flowchart TB
    subgraph "Theme System Architecture"
        sv_ttk["sv_ttk Package"]
        tcl_files["TCL Theme Files"]
        tk_widgets["Tkinter Widgets"]
        
        sv_ttk -->|"Initializes"| tcl_files
        tcl_files -->|"Styles"| tk_widgets
        
        subgraph "Platform Detection"
            platform["Platform Module"]
            darwin["sun-valley_darwin.tcl"]
            regular["sun-valley.tcl"]
            
            platform -->|"macOS"| darwin
            platform -->|"Windows/Linux"| regular
        end
        
        platform -->|"Determines"| sv_ttk
    end
    
    main_app["UVR Main Application"] -->|"Initializes"| sv_ttk
    ui_elements["UI Elements"] -->|"Rendered with"| tk_widgets
```

Sources: [gui_data/sv_ttk/__init__.py](), [gui_data/sv_ttk/sun-valley.tcl](), [gui_data/sv_ttk/sun-valley_darwin.tcl]()

## Theme Initialization

The UVR application initializes the Sun Valley theme at startup. The theme system detects the operating system and loads the appropriate theme file, ensuring a consistent yet platform-optimized appearance.

```mermaid
sequenceDiagram
    participant App as "UVR Application"
    participant SVTtk as "sv_ttk Module"
    participant Platform as "Platform Module"
    participant ThemeFile as "TCL Theme File"
    participant TkStyle as "Tkinter Style"
    
    App->>SVTtk: Initialize theme
    SVTtk->>Platform: Detect OS
    
    alt macOS
        Platform->>ThemeFile: Load sun-valley_darwin.tcl
    else Windows/Linux
        Platform->>ThemeFile: Load sun-valley.tcl
    end
    
    ThemeFile->>TkStyle: Configure theme variables
    ThemeFile->>TkStyle: Set dark theme
    SVTtk->>App: Theme initialized
    App->>SVTtk: set_theme("dark", font, size, color)
```

Sources: [gui_data/sv_ttk/__init__.py]()

## Theme Configuration Options

UVR primarily uses the dark theme variant of the Sun Valley theme. The theme can be configured with the following parameters:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| theme     | The theme variant | "dark" |
| font_name | Font family to use | "Century Gothic" |
| f_size    | Font size | 10 |
| fg_color_set | Foreground color | "#F6F6F7" |

These settings are applied using the `set_theme` function from the `sv_ttk` module:

```python
sv_ttk.set_theme("dark", font_name="Century Gothic", f_size=10, fg_color_set="#F6F6F7")
```

The theme configuration controls the appearance of all UI elements, including buttons, menus, text areas, and other widgets.

Sources: [gui_data/sv_ttk/__init__.py:41-47]()

## Core Theme Components

The Sun Valley theme in UVR comprises several key components that work together to create a cohesive visual experience:

```mermaid
graph TB
    subgraph "Theme Components"
        init["__init__.py<br>Main Theme Interface"]
        tcl_scripts["TCL Scripts<br>Theme Implementation"]
        dark_theme["dark.tcl<br>Dark Theme Definition"]
        assets["Theme Assets<br>Images & Icons"]
        
        init -->|"Provides API for"| tcl_scripts
        tcl_scripts -->|"Uses"| dark_theme
        tcl_scripts -->|"References"| assets
    end
    
    subgraph "Color Scheme"
        colors["Theme Colors"]
        background["-bg: #0e0e0f"]
        foreground["-fg: #F6F6F7"] 
        selectbg["-selectbg: #003b50"]
        selectfg["-selectfg: #F6F6F7"]
        
        colors --> background
        colors --> foreground
        colors --> selectbg
        colors --> selectfg
    end
    
    tcl_scripts -->|"Defines"| colors
```

Sources: [gui_data/sv_ttk/sun-valley.tcl](), [gui_data/sv_ttk/theme/dark.tcl]()

## Visual Assets

UVR uses a collection of visual assets for its user interface:

1. **Application Icons**: The main application icon (`GUI-Icon.png` and `GUI-Icon.ico`) used for window decorations and taskbar/dock icons.
   
2. **UI Action Icons**: Small icons for actions like copy, clear, directional navigation (left, right, down).
   
3. **Splash Screen**: A splash image (`splash.bmp`) displayed during application startup.
   
4. **Banner Image**: The UVR banner (`UVR-banner.png`) displayed in the application.

These assets are stored in the `gui_data/img/` directory and are loaded by the application as needed.

Sources: [gui_data/img/GUI-Icon.png](), [gui_data/img/UVR-banner.png](), [gui_data/img/splash.bmp](), [gui_data/img/copy.png](), [gui_data/img/left.png](), [gui_data/img/right.png](), [gui_data/img/down.png](), [gui_data/img/clear.png]()

## Widget Styling

The Sun Valley theme applies custom styling to various Tkinter widgets to create a modern, consistent look. The styling is defined in the TCL theme files and applied through the Tkinter styling system.

```mermaid
graph TD
    subgraph "Widget Styling Hierarchy"
        root["Root Style"]
        button["TButton"]
        toolbutton["Toolbutton"]
        menu["TMenubutton"]
        entry["TEntry"]
        combo["TCombobox"]
        notebook["TNotebook"]
        frame["TFrame"]
        label["TLabel"]
        
        root -->|"Base for"| button
        root -->|"Base for"| toolbutton
        root -->|"Base for"| menu
        root -->|"Base for"| entry
        root -->|"Base for"| combo
        root -->|"Base for"| notebook
        root -->|"Base for"| frame
        root -->|"Base for"| label
    end
    
    subgraph "Style Properties"
        bg["Background"]
        fg["Foreground"]
        font["Font"]
        padding["Padding"]
        relief["Relief"]
        border["Border"]
        
        button -->|"Has"| bg
        button -->|"Has"| fg
        button -->|"Has"| font
        button -->|"Has"| padding
        button -->|"Has"| relief
        button -->|"Has"| border
    end
```

Sources: [gui_data/sv_ttk/theme/dark.tcl]()

## Theme API

The `sv_ttk` module provides a simple API for manipulating the theme:

| Function | Description |
|----------|-------------|
| `set_theme(theme, font_name, f_size, fg_color_set)` | Sets the theme with customizable parameters |
| `get_theme()` | Returns the current theme ("dark" or "light") |
| `toggle_theme()` | Toggles between dark and light themes |
| `use_dark_theme()` | Shorthand for switching to dark theme |
| `use_light_theme()` | Shorthand for switching to light theme |

Note that while the API supports both dark and light themes, UVR primarily uses the dark theme variant.

Sources: [gui_data/sv_ttk/__init__.py:40-69]()

## Platform-Specific Considerations

The theme system accounts for differences between operating systems to ensure a consistent yet platform-appropriate experience:

1. **macOS-specific file**: The `sun-valley_darwin.tcl` file contains macOS-specific adjustments for the theme.

2. **Detection mechanism**: The system uses Python's `platform.system()` function to automatically detect the operating system and load the appropriate theme file.

```python
if platform.system() == "Darwin":
    sun_valley_tcl = "sun-valley_darwin.tcl"
else:
    sun_valley_tcl = "sun-valley.tcl"
```

Sources: [gui_data/sv_ttk/__init__.py:1-7](), [gui_data/sv_ttk/sun-valley_darwin.tcl]()

## Advanced Theme Customization

For advanced users or developers who want to customize the theme further, there are several approaches:

1. **Font customization**: Modify the font family and size by passing different parameters to `set_theme`.

2. **Color adjustments**: Change the foreground color by passing a different `fg_color_set` parameter.

3. **TCL file modification**: Advanced customization can be achieved by modifying the TCL theme files directly.

The theme system is designed to be modular, making it straightforward to adapt to different visual preferences while maintaining consistency across the application.

Sources: [gui_data/sv_ttk/__init__.py](), [gui_data/sv_ttk/sun-valley.tcl](), [gui_data/sv_ttk/theme/dark.tcl]()

---

# Page: Audio Separation Models

# Audio Separation Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__version__.py](__version__.py)
- [demucs/apply.py](demucs/apply.py)
- [demucs/demucs.py](demucs/demucs.py)
- [demucs/filtering.py](demucs/filtering.py)
- [demucs/hdemucs.py](demucs/hdemucs.py)
- [demucs/htdemucs.py](demucs/htdemucs.py)
- [demucs/repo.py](demucs/repo.py)
- [demucs/spec.py](demucs/spec.py)
- [demucs/states.py](demucs/states.py)
- [lib_v5/mdxnet.py](lib_v5/mdxnet.py)
- [lib_v5/mixer.ckpt](lib_v5/mixer.ckpt)
- [lib_v5/modules.py](lib_v5/modules.py)
- [lib_v5/spec_utils.py](lib_v5/spec_utils.py)
- [lib_v5/tfc_tdf_v3.py](lib_v5/tfc_tdf_v3.py)
- [lib_v5/vr_network/model_param_init.py](lib_v5/vr_network/model_param_init.py)
- [lib_v5/vr_network/modelparams/4band_v3_sn.json](lib_v5/vr_network/modelparams/4band_v3_sn.json)
- [lib_v5/vr_network/nets.py](lib_v5/vr_network/nets.py)
- [lib_v5/vr_network/nets_new.py](lib_v5/vr_network/nets_new.py)
- [separate.py](separate.py)

</details>



This page provides a comprehensive overview of the audio separation model architectures used in Ultimate Vocal Remover GUI (UVR). It focuses on the technical implementation details, internal structure, and characteristics of each model type that powers the source separation capabilities of UVR. For information about how to use these models through the UI, see [Configuration Options](#2.2).

## Model Architecture Overview

UVR incorporates three main families of audio source separation models, each with distinctive approaches to the separation problem:

```mermaid
graph TD
    A["Audio Separation Models"] --> B["VR Architecture"]
    A --> C["MDX-Net"]
    A --> D["Demucs"]
    
    C --> C1["Standard MDX-Net"]
    C --> C2["MDX-Net C"]
    
    D --> D1["Standard Demucs"]
    D --> D2["HDemucs (Hybrid)"]
    D --> D3["HTDemucs (Hybrid Transformer)"]
    
    B --> B1["CascadedASPPNet"]
    
    subgraph "Time-Frequency Domain"
        B1
        C1
        C2
    end
    
    subgraph "Waveform Domain / Hybrid"
        D1
        D2
        D3
    end
```

Sources: [separate.py:68-182](), [lib_v5/vr_network/nets.py:7-47](), [demucs/hdemucs.py:334-584](), [demucs/htdemucs.py:27-419](), [lib_v5/mdxnet.py:8-32]()

## Core Implementation Structure

The separation process in UVR is handled by specialized classes for each model type, derived from a common base class:

```mermaid
classDiagram
    class SeperateAttributes {
        +process_data: dict
        +model_path: str
        +process_method: str
        +is_gpu_conversion: bool
        +audio_file: str
        +export_path: str
        +start_inference_console_write()
        +running_inference_console_write()
        +pitch_fix()
        +check_label_secondary_stem_runs()
        +write_audio()
        +final_process()
    }
    
    SeperateAttributes <|-- SeperateMDX
    SeperateAttributes <|-- SeperateMDXC
    SeperateAttributes <|-- SeperateVR
    SeperateAttributes <|-- SeperateDemucs
    
    class SeperateMDX {
        +seperate()
        +demix()
        +run_model()
        +initialize_model_settings()
    }
    
    class SeperateMDXC {
        +seperate()
        +demix()
    }
    
    class SeperateVR {
        +seperate()
        +demix()
    }
    
    class SeperateDemucs {
        +seperate()
        +demix()
    }
```

Sources: [separate.py:68-182](), [separate.py:472-637](), [separate.py:639-732]()

## VR Architecture

The VR Architecture (Vocal Remover Architecture) is a spectrogram-based approach that processes audio in the time-frequency domain.

### Structure and Components

The VR Architecture uses a cascaded structure with multiple sub-networks:

```mermaid
flowchart TD
    Input["Input Spectrogram"] --> Split["Split into Bands"]
    Split --> LowBand["Low Band Network"]
    Split --> HighBand["High Band Network"]
    
    LowBand --> Aux1["Auxiliary Output 1"]
    HighBand --> Aux1
    
    Input --> Bridge1["Bridge Connection"]
    Aux1 --> Bridge1
    Bridge1 --> FullBand1["Full Band Network"]
    
    FullBand1 --> Aux2["Auxiliary Output 2"]
    
    Input --> Bridge2["Bridge Connection"]
    Aux1 --> Bridge2
    Aux2 --> Bridge2
    Bridge2 --> FullBand2["Final Full Band Network"]
    
    FullBand2 --> Sigmoid["Sigmoid Activation"]
    Sigmoid --> Mask["Separation Mask"]
    
    Mask --> Output["Separated Audio"]
    
    subgraph "BaseNet Components"
        BaseNet["BaseNet Structure"] --> Enc["Encoders (5 layers)"]
        BaseNet --> ASPP["ASPP Module"]
        BaseNet --> Dec["Decoders (4 layers)"]
        BaseNet --> LSTM["LSTM Module"]
    end
```

Sources: [lib_v5/vr_network/nets.py:7-47](), [lib_v5/vr_network/nets.py:99-158](), [lib_v5/vr_network/nets_new.py:7-39](), [lib_v5/vr_network/nets_new.py:41-126]()

### Key Features

- Uses Atrous Spatial Pyramid Pooling (ASPP) for multi-scale context gathering
- Cascaded structure with low-band and high-band specific processing paths
- Multiple auxiliary outputs for improved optimization during training
- Designed specifically for spectrogram-based vocal separation
- Parameters loaded from JSON configuration files

### Implementation Details

The VR architecture is implemented in the `lib_v5/vr_network` directory and includes several key components:

1. **Model Parameters**: Loaded from JSON configuration files that define processing bands
   ```json
   {
      "n_bins": 672,
      "unstable_bins": 8,
      "stable_bins": 530,
      "band": {
         "1": {
            "sr": 7350,
            "hl": 80,
            "n_fft": 640,
            "crop_start": 0,
            "crop_stop": 85,
            "lpf_start": 25,
            "lpf_stop": 53
         },
         // Additional bands...
      }
   }
   ```

2. **CascadedASPPNet**: The main model architecture that splits processing into bands
3. **BaseASPPNet**: The fundamental building block used in different stages of processing

The architecture uses a multi-band approach where the audio spectrum is divided into bands that are processed separately and then recombined.

Sources: [lib_v5/vr_network/model_param_init.py:1-31](), [lib_v5/vr_network/modelparams/4band_v3_sn.json:1-54](), [lib_v5/vr_network/nets.py:7-158]()

## MDX-Net Models

MDX-Net is a family of models based on the TFC-TDF (Time-Frequency Channel - Time-Domain Frequency) architecture.

### Structure and Components

```mermaid
flowchart TD
    Input["Input Audio STFT"] --> FirstConv["First Conv (1x1)"]
    FirstConv --> EncoderBlocks["Encoder Blocks"]
    
    subgraph "Encoder Path"
        EncoderBlocks --> TFC_TDF1["TFC-TDF Block"]
        TFC_TDF1 --> Downscale1["Downscale"]
        Downscale1 --> TFC_TDF2["TFC-TDF Block"]
        TFC_TDF2 --> Downscale2["Downscale"]
    end
    
    Downscale2 --> Bottleneck["Bottleneck TFC-TDF Block"]
    
    subgraph "Decoder Path"
        Bottleneck --> Upscale1["Upscale"]
        Upscale1 --> Concat1["Concat with Skip Connection"]
        Concat1 --> TFC_TDF3["TFC-TDF Block"]
        TFC_TDF3 --> Upscale2["Upscale"]
        Upscale2 --> Concat2["Concat with Skip Connection"]
        Concat2 --> TFC_TDF4["TFC-TDF Block"]
    end
    
    TFC_TDF4 --> FinalConv["Final Conv (1x1)"]
    FinalConv --> Output["Separated Audio STFT"]
    
    subgraph "TFC-TDF Block Structure"
        TFC["Time-Frequency Convolution"] --> TDF["Time-Domain Frequency"]
        TDF --> Res["Residual Connection"]
    end
```

Sources: [lib_v5/tfc_tdf_v3.py:5-53](), [lib_v5/tfc_tdf_v3.py:108-146](), [lib_v5/tfc_tdf_v3.py:149-251](), [lib_v5/mdxnet.py:30-96]()

### Key Features

- **TFC (Time-Frequency Convolution)**: Applies 2D convolutions to capture both time and frequency patterns
- **TDF (Time-Domain Frequency)**: Processes each frequency band individually through a dense bottleneck
- **Skip Connections**: Uses skip connections between encoder and decoder stages
- **Two Variants**:
  - **Standard MDX-Net**: Works on fixed size spectrograms
  - **MDX-Net C**: A newer variant with configurable parameters for multiple source separation

### Implementation Details

MDX-Net is implemented through several key components:

1. **STFT Class**: Handles conversion between time and time-frequency domains
   ```python
   class STFT:
       def __init__(self, n_fft, hop_length, dim_f, device):
           self.n_fft = n_fft
           self.hop_length = hop_length
           self.window = torch.hann_window(window_length=self.n_fft, periodic=True)
           self.dim_f = dim_f
           self.device = device
   ```

2. **TFC_TDF Block**: The core processing unit combining time-frequency convolutions and time-domain frequency processing
   ```python
   class TFC_TDF(nn.Module):
       def __init__(self, in_c, c, l, f, bn, norm, act):
           # Initialize layers
           # ...
       
       def forward(self, x):
           # Process through TFC and TDF components
           # ...
   ```

3. **TFC_TDF_net**: The complete network architecture
   ```python
   class TFC_TDF_net(nn.Module):
       def __init__(self, config, device):
           # Initialize encoder, bottleneck and decoder blocks
           # ...
       
       def forward(self, x):
           # Process audio through the network
           # ...
   ```

The MDX-Net process in UVR includes:
1. Converting the input audio to the time-frequency domain using STFT
2. Processing through the TFC-TDF network
3. Converting back to the time domain using inverse STFT

Sources: [lib_v5/tfc_tdf_v3.py:5-53](), [lib_v5/tfc_tdf_v3.py:108-146](), [lib_v5/tfc_tdf_v3.py:149-251](), [separate.py:472-637](), [separate.py:639-732]()

## Demucs Models

Demucs is a family of models that primarily operate in the waveform domain, with hybrid variants that combine waveform and spectrogram processing.

### Structure and Components

```mermaid
flowchart TD
    Input["Input Audio"] --> Branch{"Model Type"}
    
    Branch -->|"Standard Demucs"| Encoder1["Waveform Encoder"]
    Branch -->|"HDemucs/HTDemucs"| Split["Split Processing"]
    
    Split --> FreqEncoder["Frequency Encoder"]
    Split --> TimeEncoder["Time Encoder"]
    
    FreqEncoder --> FreqBottleneck["Frequency Bottleneck"]
    TimeEncoder --> TimeBottleneck["Time Bottleneck"]
    
    FreqBottleneck --> Merge["Merge Features"]
    TimeBottleneck --> Merge
    
    Merge -->|"HTDemucs Only"| Transformer["Cross Transformer"]
    
    Merge -->|"HDemucs"| Split2["Split Decoding"]
    Transformer -->|"HTDemucs"| Split2
    
    Split2 --> FreqDecoder["Frequency Decoder"]
    Split2 --> TimeDecoder["Time Decoder"]
    
    FreqDecoder --> Combine["Combine Outputs"]
    TimeDecoder --> Combine
    
    Encoder1 --> Bottleneck1["Bottleneck"]
    Bottleneck1 --> Decoder1["Waveform Decoder"]
    
    Decoder1 --> Output1["Separated Audio"]
    Combine --> Output2["Separated Audio"]
    
    subgraph "Encoder/Decoder Structure"
        EncBlock["Conv + Activation + Pooling/Upsample"]
        EncBlock --> DConv["DConv Residual Branch"]
    end
```

Sources: [demucs/demucs.py:231-533](), [demucs/hdemucs.py:334-584](), [demucs/htdemucs.py:27-419](), [demucs/apply.py:73-272]()

### Key Features

Demucs comes in several variants:

1. **Standard Demucs**:
   - Operates directly in the waveform domain
   - Uses convolutional encoders and decoders with skip connections
   - Includes residual DConv (Dilated Convolution) branches

2. **HDemucs (Hybrid Demucs)**:
   - Processes audio in both frequency and time domains
   - Includes frequency-domain processing for better harmonic separation
   - Combines time-domain processing for transient handling

3. **HTDemucs (Hybrid Transformer Demucs)**:
   - Extends HDemucs with a transformer architecture
   - Adds cross-attention between frequency and time branches
   - Improves separation quality through attention mechanisms

### Implementation Details

The Demucs family implementation includes several key components:

1. **Encoder/Decoder Layers**: Process audio with increasing/decreasing number of channels
   ```python
   class HEncLayer(nn.Module):
       def __init__(self, chin, chout, kernel_size=8, stride=4, norm_groups=1, 
                    empty=False, freq=True, dconv=True, norm=True, context=0, 
                    dconv_kw={}, pad=True, rewrite=True):
           # Initialize convolution, normalization, and optional DConv branch
           # ...
   
   class HDecLayer(nn.Module):
       def __init__(self, chin, chout, last=False, kernel_size=8, stride=4, 
                    norm_groups=1, empty=False, freq=True, dconv=True, 
                    norm=True, context=1, dconv_kw={}, pad=True, 
                    context_freq=True, rewrite=True):
           # Initialize transpose convolution and related components
           # ...
   ```

2. **DConv Residual Branch**: Enhances model capacity through dilated convolutions
   ```python
   class DConv(nn.Module):
       def __init__(self, channels: int, compress: float = 4, depth: int = 2, 
                    init: float = 1e-4, norm=True, attn=False, heads=4, 
                    ndecay=4, lstm=False, gelu=True, kernel=3, dilate=True):
           # Initialize dilated convolution layers with optional attention and LSTM
           # ...
   ```

3. **Transformer Components** (in HTDemucs):
   ```python
   class CrossTransformerEncoder:
       # Transformer implementation for cross-attention between branches
       # ...
   ```

4. **Apply Module**: Handles model inference with chunking and overlap
   ```python
   def apply_model(model, mix, shifts=1, split=True, overlap=0.25, 
                  transition_power=1., static_shifts=1, set_progress_bar=None, 
                  device=None, progress=False, num_workers=0, pool=None):
       # Apply model with overlap-add and optional time shifts
       # ...
   ```

The Demucs separation process includes:
1. Optional resampling of the input audio
2. Encoding through time and/or frequency branches
3. Processing through bottleneck or transformer components
4. Decoding back to the time domain
5. Optional Wiener filtering for multichannel audio

Sources: [demucs/demucs.py:98-166](), [demucs/hdemucs.py:65-331](), [demucs/apply.py:73-272](), [demucs/filtering.py:336-502]()

## Model Selection and Pipeline

The UVR application handles model selection and configuration through a unified interface:

```mermaid
flowchart TD
    Audio["Input Audio File"] --> ModelSelect["Model Selection"]
    ModelSelect --> ArchitectureType{"Architecture Type"}
    
    ArchitectureType -->|"VR Architecture"| VRPath["SeperateVR"]
    ArchitectureType -->|"MDX-Net"| MDXPath["SeperateMDX"]
    ArchitectureType -->|"MDX-Net C"| MDXCPath["SeperateMDXC"]
    ArchitectureType -->|"Demucs"| DemucsPath["SeperateDemucs"]
    
    VRPath --> ProcessPipeline["Processing Pipeline"]
    MDXPath --> ProcessPipeline
    MDXCPath --> ProcessPipeline
    DemucsPath --> ProcessPipeline
    
    ProcessPipeline --> Primary["Primary Stem Extraction"]
    ProcessPipeline --> Secondary["Secondary Stem Extraction"]
    
    Primary --> PostProcess["Optional Post-Processing"]
    Secondary --> PostProcess
    
    PostProcess --> Output["Output Audio Files"]
    
    subgraph "Processing Pipeline Steps"
        Load["Load Model"]
        Preprocess["Preprocess Audio"]
        Apply["Apply Separation Model"]
        InvertStem["Generate Secondary Stem"]
        WriteAudio["Write Output Files"]
    end
```

Sources: [separate.py:68-182](), [separate.py:278-382](), [separate.py:383-457]()

### Common Processing Pipeline

Despite the different architectures, UVR implements a unified processing pipeline:

1. **Model Loading**: Each architecture loads model weights with architecture-specific code
2. **Audio Preprocessing**: Converting input audio to the format required by the model
3. **Model Inference**: Running the audio through the separation model
4. **Post-processing**: Optional steps like pitch shifting, secondary model application
5. **Output Generation**: Creating audio files for primary and secondary stems

### Model Parameters and Configuration

Each model architecture has specific parameters:

1. **VR Architecture**:
   - Window size (FFT parameters)
   - Band configurations from JSON files
   - High-end processing options
   - Aggressiveness setting

2. **MDX-Net**:
   - Segment size
   - Overlap amount
   - Dimension settings (F and T)
   - Batch size

3. **Demucs**:
   - Segment size for chunked processing
   - Shifts for time-invariance
   - Stem selection for multi-stem models
   - Overlap amount

### Model Ensemble

UVR supports model ensembling, allowing multiple models to be combined for improved separation quality:

```python
# Simplified ensemble process
estimates = 0
for sub_model, weight in zip(model.models, model.weights):
    out = apply_model(sub_model, mix, **kwargs)
    for k, inst_weight in enumerate(weight):
        out[:, k, :, :] *= inst_weight
        totals[k] += inst_weight
    estimates += out
```

Sources: [demucs/apply.py:29-72](), [demucs/apply.py:176-206](), [separate.py:68-182]()

## Comparison of Model Characteristics

| Feature | VR Architecture | MDX-Net | Demucs |
|---------|----------------|---------|--------|
| **Domain** | Time-Frequency | Time-Frequency | Waveform (Standard)<br>Hybrid (HDemucs/HTDemucs) |
| **Input Format** | Spectrogram | Spectrogram | Waveform or Spectrogram |
| **Architecture** | Cascaded ASPP Network | TFC-TDF Blocks | Convolutional Encoder-Decoder<br>with optional Transformer |
| **Skip Connections** | Yes | Yes | Yes |
| **Multi-band Processing** | Yes | No | Optional in Hybrid variants |
| **GPU Acceleration** | Yes | Yes | Yes |
| **Typical Use Cases** | Vocal Separation | General Source Separation | General Source Separation |
| **Stems Supported** | 2 (Primary/Secondary) | 2+ (Config dependent) | 2-4+ (Model dependent) |

Sources: [separate.py:68-182](), [lib_v5/vr_network/nets.py:7-158](), [lib_v5/tfc_tdf_v3.py:149-251](), [demucs/demucs.py:231-533](), [demucs/hdemucs.py:334-584]()

## Inference Process

The inference process in UVR follows these general steps:

1. **Load Model**: Based on user selection, the appropriate model architecture is loaded
2. **Prepare Input**: Audio is converted to the format required by the specific model
3. **Process in Chunks**: For long audio files, processing is done in overlapping chunks
4. **Combine Results**: Overlapping chunks are combined using fade-in/fade-out windows
5. **Generate Secondary Stem**: If needed, generate the second stem by subtracting from the mix
6. **Post-process**: Apply optional processing like pitch shifting, vocal deverbing, etc.
7. **Save Output**: Write the separated audio to files in the requested format

This workflow is implemented in the `seperate()` method of each model-specific class.

Sources: [separate.py:472-503](), [separate.py:639-669](), [demucs/apply.py:123-272]()

---

# Page: VR Architecture

# VR Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__version__.py](__version__.py)
- [demucs/filtering.py](demucs/filtering.py)
- [lib_v5/vr_network/model_param_init.py](lib_v5/vr_network/model_param_init.py)
- [lib_v5/vr_network/modelparams/4band_v3_sn.json](lib_v5/vr_network/modelparams/4band_v3_sn.json)
- [lib_v5/vr_network/nets.py](lib_v5/vr_network/nets.py)
- [lib_v5/vr_network/nets_new.py](lib_v5/vr_network/nets_new.py)
- [separate.py](separate.py)

</details>



This document provides an in-depth explanation of the VR Architecture model within the Ultimate Vocal Remover GUI (UVR) system. VR Architecture is one of the core audio source separation models that enables the system to separate vocals from instrumental tracks. For information about other separation models, see [MDX-Net Models](#3.2) and [Demucs Models](#3.3).

## Overview

VR Architecture represents the classic vocal removal approach in UVR based on spectrogram masking with deep neural networks. It follows a frequency-domain approach to audio separation, operating on spectrograms rather than raw waveforms. The architecture processes audio in a multi-band fashion, handling different frequency ranges separately before combining them for the final result.

The main characteristics of the VR Architecture include:
- Multi-band processing for different frequency ranges
- Spectrogram-based approach using STFT (Short-Time Fourier Transform)
- Neural network-based mask estimation
- Support for high-end frequency processing

Sources: [separate.py:261-277](), [lib_v5/vr_network/nets.py:7-166](), [lib_v5/vr_network/nets_new.py:6-125]()

## Network Architecture

The VR Architecture utilizes a cascaded network structure that processes different frequency bands. There are two main network implementations:

1. **Classic VR Network** (in `nets.py`): Uses `CascadedASPPNet` with Atrous Spatial Pyramid Pooling
2. **Newer VR Network** (in `nets_new.py`): Uses `CascadedNet` with improved handling of multi-band processing

### Architecture Diagram

```mermaid
graph TD
    subgraph "VR Architecture Overview"
        A["Audio Input"] --> B["Multi-band Decomposition"]
        B --> C1["Low Band Processing"]
        B --> C2["High Band Processing"]
        C1 --> D["Band Recombination"]
        C2 --> D
        D --> E["Mask Generation"]
        E --> F["Mask Application"]
        F --> G["Inverse STFT"]
        G --> H["Separated Audio"]
    end
```

Sources: [lib_v5/vr_network/nets.py:99-158](), [lib_v5/vr_network/nets_new.py:42-125]()

### Neural Network Structure

The core of the VR Architecture is its neural network implementation. The cascaded approach uses multiple stages of processing:

```mermaid
graph TD
    subgraph "Cascaded Network Structure"
        Input["Input Spectrogram"] --> Stage1["Stage 1: Band-specific Processing"]
        
        subgraph "Stage 1"
            S1LB["Low Band Network"]
            S1HB["High Band Network"]
        end
        
        Stage1 --> Stage2["Stage 2: Refined Processing"]
        
        subgraph "Stage 2"
            S2LB["Low Band Network"]
            S2HB["High Band Network"]
        end
        
        Stage2 --> Stage3["Stage 3: Full-band Integration"]
        
        subgraph "Stage 3"
            S3FB["Full Band Network"]
        end
        
        Stage3 --> MaskOut["Output Mask"]
    end
```

Sources: [lib_v5/vr_network/nets_new.py:53-68](), [lib_v5/vr_network/nets.py:99-158]()

The CascadedNet class has several key components:
- Stage 1: Initial processing of low and high frequency bands separately
- Stage 2: Refined processing incorporating first stage outputs
- Stage 3: Full-band integration combining all previous information
- Output: Generation of a mask that separates vocal and instrumental components

Sources: [lib_v5/vr_network/nets_new.py:70-106]()

## Processing Pipeline

The VR Architecture processes audio through a series of steps to separate vocals from instruments:

```mermaid
sequenceDiagram
    participant Audio as "Audio Input"
    participant STFT as "STFT Conversion"
    participant Multi as "Multi-band Split"
    participant NN as "Neural Network"
    participant Mask as "Mask Application"
    participant ISTFT as "Inverse STFT"
    participant Output as "Separated Output"
    
    Audio->>STFT: Convert to time-frequency domain
    STFT->>Multi: Split into frequency bands
    Multi->>NN: Process each band
    NN->>Mask: Generate separation mask
    Mask->>STFT: Apply mask to input spectrogram
    STFT->>ISTFT: Convert back to time domain
    ISTFT->>Output: Output separated sources
    
    Note over NN,Mask: Optional high-end processing
    Note over ISTFT,Output: Optional post-processing
```

Sources: [separate.py:261-277]()

### Detailed Pipeline Stages

1. **Input Processing**: Audio is loaded and converted to the time-frequency domain using STFT
2. **Multi-band Decomposition**: The spectrogram is split into multiple frequency bands
3. **Neural Network Processing**: Each band is processed through its corresponding neural network
4. **Mask Generation**: The networks generate a mask that identifies which parts of the spectrogram belong to vocals
5. **Mask Application**: The mask is applied to the original spectrogram to separate sources
6. **Conversion to Audio**: The processed spectrogram is converted back to audio using inverse STFT

Additionally, the VR Architecture supports:
- High-end frequency processing for better quality at higher frequencies
- TTA (Test-Time Augmentation) for improved performance
- Post-processing for removing artifacts

Sources: [separate.py:261-277]()

## Model Parameters and Configuration

The VR Architecture uses a JSON configuration file to define processing parameters. These parameters control how the audio is split into bands and how each band is processed.

### Model Parameters Class

The `ModelParameters` class loads and manages these configurations:

```mermaid
classDiagram
    class ModelParameters {
        +param: dict
        +load_from_json(config_path)
        +get_parameters()
    }
    
    class VRParameters {
        +bins: int
        +sr: int
        +band: dict
        +pre_filter_start: int
        +pre_filter_stop: int
        +aggr_correction: float
    }
    
    ModelParameters --> VRParameters: Loads
```

Sources: [lib_v5/vr_network/model_param_init.py:22-32]()

### Sample Parameter Configuration

Here's an example of parameter configuration for a 4-band VR model:

| Parameter | Description | Value |
|-----------|-------------|-------|
| n_bins | Total number of frequency bins | 672 |
| band[1].sr | Sample rate for band 1 | 7350 Hz |
| band[1].n_fft | FFT size for band 1 | 640 |
| band[2].sr | Sample rate for band 2 | 7350 Hz |
| band[2].n_fft | FFT size for band 2 | 320 |
| band[3].sr | Sample rate for band 3 | 14700 Hz |
| band[3].n_fft | FFT size for band 3 | 512 |
| band[4].sr | Sample rate for band 4 | 44100 Hz |
| band[4].n_fft | FFT size for band 4 | 960 |

Sources: [lib_v5/vr_network/modelparams/4band_v3_sn.json:1-55]()

## VR Architecture Implementation

The VR Architecture is implemented in UVR through the `SeperateVR` class which inherits from `SeperateAttributes`. This class contains the separation logic specific to VR models.

### Class Relationship

```mermaid
classDiagram
    class SeperateAttributes {
        +process_data: dict
        +model_path: str
        +model_name: str
        +primary_stem: str
        +secondary_stem: str
        +write_audio()
        +process_secondary_stem()
    }
    
    class SeperateVR {
        +mp: ModelParameters
        +high_end_process: bool
        +is_tta: bool
        +window_size: int
        +batch_size: int
        +aggressiveness: dict
        +seperate()
        +inference()
        +process_high_end()
    }
    
    SeperateAttributes <|-- SeperateVR
```

Sources: [separate.py:68-167](), [separate.py:261-277]()

### Key VR Attributes

The VR Architecture implementation includes these key attributes:

| Attribute | Description |
|-----------|-------------|
| mp | Model parameters loaded from JSON configuration |
| high_end_process | Whether to use specialized high-frequency processing |
| is_tta | Whether to use Test-Time Augmentation |
| is_post_process | Whether to apply post-processing |
| window_size | Size of processing window |
| batch_size | Number of segments processed at once |
| aggressiveness | Controls the intensity of vocal separation |

Sources: [separate.py:261-277]()

## Integration with UVR System

The VR Architecture integrates with the larger UVR system through the separation core:

```mermaid
graph TB
    subgraph "User Interface"
        UI["Main UVR Interface"]
    end
    
    subgraph "Separation Core"
        SC["separate.py"]
        SA["SeperateAttributes"]
        SVR["SeperateVR"]
    end
    
    subgraph "VR Network Components"
        MP["ModelParameters"]
        NET["Neural Networks"]
        SPEC["Spectrogram Processing"]
    end
    
    UI --> SC
    SC --> SA
    SA --> SVR
    SVR --> MP
    SVR --> NET
    SVR --> SPEC
    
    NET --> |"CascadedNet"| SPEC
    MP --> |"Loads config"| SVR
```

Sources: [separate.py:261-277](), [lib_v5/vr_network/model_param_init.py:22-32](), [lib_v5/vr_network/nets_new.py:42-125]()

When a user selects a VR model for processing, the system:

1. Loads the appropriate model parameters from the JSON configuration
2. Initializes the neural network with the correct architecture
3. Sets up the processing pipeline based on user preferences
4. Executes the separation process
5. Returns the separated audio tracks

All VR models in UVR use the same underlying architecture but differ in their parameters and training data, allowing them to specialize in different types of audio content.

Sources: [separate.py:261-277]()

## Conclusion

The VR Architecture represents a powerful approach to vocal separation that utilizes spectrogram masking and multi-band processing. Its flexible architecture allows for different model configurations optimized for various audio types. While newer architectures like MDX-Net and Demucs have been introduced, VR Architecture remains a solid baseline approach with reliable results for many audio sources.

---

# Page: MDX-Net Models

# MDX-Net Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__version__.py](__version__.py)
- [demucs/filtering.py](demucs/filtering.py)
- [lib_v5/mdxnet.py](lib_v5/mdxnet.py)
- [lib_v5/mixer.ckpt](lib_v5/mixer.ckpt)
- [lib_v5/modules.py](lib_v5/modules.py)
- [lib_v5/spec_utils.py](lib_v5/spec_utils.py)
- [lib_v5/tfc_tdf_v3.py](lib_v5/tfc_tdf_v3.py)
- [separate.py](separate.py)

</details>



This documentation covers the MDX-Net architecture used in Ultimate Vocal Remover for audio source separation. MDX-Net is one of the main model architectures available alongside VR Architecture (see [VR Architecture](#3.1)) and Demucs Models (see [Demucs Models](#3.3)).

## Introduction to MDX-Net

MDX-Net is a deep learning architecture designed for high-quality music source separation, particularly optimized for vocal and instrumental separation. It employs a specialized neural network structure called TFC-TDF (Time-Frequency Convolutional Time-Delay Flow) to process audio spectrograms and separate different components.

The MDX-Net models in UVR provide excellent separation quality with moderate computational requirements, making them a popular choice for many separation tasks.

Sources: [separate.py:472-637](), [lib_v5/tfc_tdf_v3.py:149-252]()

## Architecture Overview

MDX-Net uses a convolutional neural network architecture with specialized blocks for audio processing. The core components include:

```mermaid
flowchart TD
    subgraph "MDX-Net Architecture"
        Input["Input Audio Spectrogram"] --> FirstConv["First Conv Layer"]
        FirstConv --> EncoderBlocks["Encoder Blocks (TFC-TDF)"]
        EncoderBlocks --> Bottleneck["Bottleneck Block (TFC-TDF)"]
        Bottleneck --> DecoderBlocks["Decoder Blocks (TFC-TDF)"]
        DecoderBlocks --> FinalConv["Final Conv Layer"]
        FinalConv --> Output["Output Separated Sources"]
    end

    subgraph "TFC-TDF Block Structure"
        TFCInput["Block Input"] --> TFC1["TFC Layer 1"]
        TFC1 --> TDF["TDF Layer"]
        TDF --> TFC2["TFC Layer 2"]
        TFC2 --> TFCOutput["Block Output"]
        TFCInput --"Shortcut"--> TFCOutput
    end
```

### TFC-TDF Building Blocks

The TFC-TDF block, the core component of MDX-Net, consists of:

1. **TFC (Time-Frequency Convolution)**: Applies 2D convolutions to capture patterns across both time and frequency dimensions
2. **TDF (Time-Direction Flow)**: Processes frequency information through linear layers to capture frequency relationships

These blocks are stacked in encoder-decoder format with skip connections to maintain detailed information throughout the network.

Sources: [lib_v5/tfc_tdf_v3.py:108-146](), [lib_v5/modules.py:45-73]()

## MDX-Net Variants

UVR supports two primary types of MDX-Net models:

1. **Standard MDX-Net**: Processed by `SeperateMDX` class
   - Available in both PyTorch checkpoint (.ckpt) and ONNX formats
   - Configurable dimension and processing parameters
   
2. **MDX-Net C**: Processed by `SeperateMDXC` class
   - More advanced configuration options
   - Support for multiple stems and target instrument selection

```mermaid
graph TD
    subgraph "MDX-Net Model Types"
        MDX["MDX-Net Architecture"]
        MDX --> StandardMDX["Standard MDX-Net"]
        MDX --> MDXC["MDX-Net C"]
        
        StandardMDX --> ONNX["ONNX Format"]
        StandardMDX --> CKPT["Checkpoint Format"]
        
        MDXC --> MultiStem["Multi-Stem Support"]
        MDXC --> TargetInst["Target Instrument Selection"]
    end
    
    subgraph "Processing Classes"
        SeperateMDX["SeperateMDX Class"] --> StandardMDX
        SeperateMDXC["SeperateMDXC Class"] --> MDXC
        TFC_TDF_net["TFC_TDF_net Class"] --> MDXC
        ConvTDFNet["ConvTDFNet Class"] --> StandardMDX
    end
```

Sources: [separate.py:472-501](), [separate.py:639-733](), [lib_v5/mdxnet.py:30-120]()

## Processing Pipeline

The MDX-Net audio processing pipeline consists of several key steps:

```mermaid
flowchart LR
    AudioFile["Audio File"] --> LoadAudio["Load Audio"]
    LoadAudio --> PreProcess["Preprocessing"]
    PreProcess --> STFT["STFT Transform"]
    STFT --> ModelProcess["Model Processing"]
    ModelProcess --> ISTFT["Inverse STFT"]
    ISTFT --> PostProcess["Post-processing"]
    PostProcess --> SaveAudio["Save Separated Audio"]
    
    subgraph "Model Processing Detail"
        ModelInput["Model Input"] --> Segment["Segment Audio"]
        Segment --> BatchProcess["Process Batches"]
        BatchProcess --> Overlap["Combine with Overlap"]
        Overlap --> ModelOutput["Model Output"]
    end
```

Key steps in the pipeline:

1. **Loading**: Audio is loaded and converted to the appropriate format
2. **Preprocessing**: Optional pitch shifting, format adjustments
3. **STFT**: Conversion to spectrograms using Short-Time Fourier Transform
4. **Model Processing**: 
   - Segmentation into chunks for processing
   - Processing through the neural network
   - Combining segments with overlap
5. **Inverse STFT**: Converting back to audio waveform
6. **Post-processing**: Optional denoising, compensation, etc.

Sources: [separate.py:473-636](), [separate.py:535-637]()

## Key Parameters

MDX-Net models use several important parameters that affect processing quality and performance:

| Parameter | Description | Impact |
|-----------|-------------|--------|
| `mdx_segment_size` | Size of each segment for processing | Affects memory usage and quality |
| `dim_f` | Frequency dimension for spectrogram | Controls frequency resolution |
| `dim_t` | Time dimension for spectrogram | Controls time resolution |
| `overlap_mdx` | Overlap between segments | Reduces artifacts at segment boundaries |
| `n_fft` | FFT size for spectrogram | Affects frequency precision |
| `mdx_batch_size` | Batch size for processing | Affects memory usage and speed |
| `compensate` | Output compensation amount | Adjusts output levels |
| `is_denoise` | Whether to apply denoising | Improves quality but may affect detail |

### Parameter Relationships

```mermaid
graph TD
    subgraph "Memory Usage"
        mdx_segment_size["mdx_segment_size"]
        mdx_batch_size["mdx_batch_size"]
        dim_f["dim_f"]
        dim_t["dim_t"]
    end
    
    subgraph "Quality Control"
        overlap_mdx["overlap_mdx"]
        n_fft["n_fft"]
        compensate["compensate"]
        is_denoise["is_denoise"]
    end
    
    mdx_segment_size -->|"Increases"| MemoryUsage["Memory Usage ↑"]
    mdx_batch_size -->|"Increases"| MemoryUsage
    dim_f -->|"Increases"| MemoryUsage
    dim_t -->|"Increases"| MemoryUsage
    
    overlap_mdx -->|"Increases"| QualityImproved["Quality ↑"]
    overlap_mdx -->|"Increases"| ProcessingSlower["Speed ↓"]
    n_fft -->|"Increases"| FrequencyDetail["Frequency Detail ↑"]
    compensate -->|"Adjusts"| OutputLevels["Output Levels"]
    is_denoise -->|"Enables"| NoiseReduction["Noise Reduction"]
```

Sources: [separate.py:210-216](), [separate.py:535-541]()

## STFT Implementation

MDX-Net relies on the STFT (Short-Time Fourier Transform) to convert audio signals into spectrograms that the neural network can process. The `STFT` class handles both forward and inverse transformations:

```mermaid
graph TD
    subgraph "STFT Process"
        AudioSignal["Audio Signal"] --> ForwardSTFT["Forward STFT"]
        ForwardSTFT --> Spectrogram["Spectrogram"]
        Spectrogram --> ModelProcessing["Model Processing"]
        ModelProcessing --> ProcessedSpec["Processed Spectrogram"]
        ProcessedSpec --> InverseSTFT["Inverse STFT"]
        InverseSTFT --> ProcessedAudio["Processed Audio"]
    end
    
    subgraph "STFT Implementation"
        STFTClass["STFT Class"]
        STFTClass -->|"__call__"| WindowFunction["Apply Window Function"]
        WindowFunction --> FFT["Perform FFT"]
        FFT --> ReturnSpec["Return Spectrogram"]
        
        STFTClass -->|"inverse"| InvWindow["Apply Window"]
        InvWindow --> IFFT["Perform IFFT"]
        IFFT --> ReturnAudio["Return Audio"]
    end
```

Sources: [lib_v5/tfc_tdf_v3.py:5-53]()

## Advanced Features

MDX-Net models in UVR support several advanced features:

### 1. Secondary Model Processing

You can apply a secondary model to further enhance the output, useful for difficult separations:

```mermaid
graph LR
    Audio["Audio"] --> PrimaryModel["Primary MDX-Net Model"]
    PrimaryModel --> InitialSeparation["Initial Separation"]
    InitialSeparation --> SecondaryModel["Secondary Model"]
    SecondaryModel --> EnhancedOutput["Enhanced Output"]
```

### 2. Ensemble Mode

Multiple models can be combined for better results:

```mermaid
graph TD
    Audio["Audio"] --> ModelA["MDX-Net Model A"]
    Audio --> ModelB["MDX-Net Model B"]
    ModelA --> OutputA["Output A"]
    ModelB --> OutputB["Output B"]
    OutputA --> Ensembler["Ensembler"]
    OutputB --> Ensembler
    Ensembler --> FinalOutput["Final Output"]
```

### 3. Stem Management

MDX-Net C models support multiple stem configurations:

```mermaid
graph TD
    subgraph "Stem Configuration Options"
        MDX_C["MDX-Net C Model"]
        MDX_C --> SingleStem["Single Stem Processing"]
        MDX_C --> MultiStem["Multi-Stem Processing"]
        MDX_C --> CombinedStem["Combined Stem Output"]
        
        SingleStem --> Vocals["Vocals Only"]
        SingleStem --> Instruments["Instruments Only"]
        
        MultiStem --> AllStems["All Stems Output"]
        
        CombinedStem --> CustomMix["Custom Mix of Stems"]
    end
```

### 4. The Mixer Module

For some MDX-Net models, a specialized Mixer module can be used to optimize the balance between separated stems:

```mermaid
graph LR
    MDXOutputs["MDX-Net Outputs"] --> MixerModule["Mixer Module"]
    MixerModule --> RebalancedOutputs["Rebalanced Outputs"]
```

Sources: [separate.py:372-378](), [separate.py:385-457](), [lib_v5/mdxnet.py:122-135]()

## Usage Tips and Performance Considerations

For optimal results with MDX-Net models:

1. **Model Selection**: Choose appropriate MDX-Net models based on your source material
   - Vocals-focused models for vocal extraction
   - Instrument-focused models for backing track extraction
   
2. **Parameter Tuning**:
   - Increase `overlap_mdx` for better quality at segment boundaries (typically 0.1-0.3)
   - Adjust `compensate` if output levels seem too low or high
   - For higher quality, consider increasing `mdx_segment_size` if your system has sufficient memory

3. **Resource Management**:
   - GPU acceleration significantly improves performance for MDX-Net models
   - Reduce batch size if experiencing out-of-memory errors
   - Consider model size vs. quality tradeoffs for your specific hardware

4. **Processing Tips**:
   - For challenging material, try the ensemble mode with multiple models
   - Secondary model processing can significantly improve difficult separations
   - Experiment with denoising options for cleaner vocal extractions

Sources: [separate.py:472-733](), [separate.py:535-637]()

## Conclusion

MDX-Net models provide a powerful solution for audio source separation in the Ultimate Vocal Remover application. Their specialized TFC-TDF architecture offers excellent separation quality while maintaining reasonable computational requirements. Understanding the parameters and options available for these models allows for optimal results across different separation scenarios.

For information about other model architectures, refer to [VR Architecture](#3.1) and [Demucs Models](#3.3). For ensemble configurations combining multiple model types, see [Ensemble Mode](#3.4).

---

# Page: Demucs Models

# Demucs Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__version__.py](__version__.py)
- [demucs/__init__.py](demucs/__init__.py)
- [demucs/__main__.py](demucs/__main__.py)
- [demucs/apply.py](demucs/apply.py)
- [demucs/demucs.py](demucs/demucs.py)
- [demucs/filtering.py](demucs/filtering.py)
- [demucs/hdemucs.py](demucs/hdemucs.py)
- [demucs/htdemucs.py](demucs/htdemucs.py)
- [demucs/model.py](demucs/model.py)
- [demucs/model_v2.py](demucs/model_v2.py)
- [demucs/pretrained.py](demucs/pretrained.py)
- [demucs/repo.py](demucs/repo.py)
- [demucs/spec.py](demucs/spec.py)
- [demucs/states.py](demucs/states.py)
- [demucs/tasnet.py](demucs/tasnet.py)
- [demucs/utils.py](demucs/utils.py)
- [models/Demucs_Models/model_data/model_name_mapper.json](models/Demucs_Models/model_data/model_name_mapper.json)
- [separate.py](separate.py)

</details>



This page documents the Demucs family of models integrated into Ultimate Vocal Remover GUI and explains how they work, what variants are available, and how to configure them for optimal audio separation. For information about other model architectures in UVR, please see [VR Architecture](#3.1) and [MDX-Net Models](#3.2).

## Introduction to Demucs

Demucs (Deep Extractor for Music Sources) is a state-of-the-art neural network framework for music source separation developed by Facebook Research. It's designed to separate mixed audio into its component sources like vocals, drums, bass, and other instruments.

Demucs models in UVR are characterized by:
- Strong performance for multi-stem separation
- Ability to work in both time and frequency domains (hybrid models)
- Several architectural variants with different capabilities
- Flexibility in segment size and processing options

Sources: [demucs/hdemucs.py:334-416](), [demucs/pretrained.py:28-33]()

## Demucs Architecture Evolution

```mermaid
graph LR
    subgraph "Demucs Versions"
        DV1["Demucs v1"]
        DV2["Demucs v2"]
        DV3["Demucs v3"]
        DV4["Demucs v4"]
    end
    
    subgraph "Architecture Types"
        Demucs["Original Demucs<br>(Time Domain)"]
        Tasnet["Conv-TasNet<br>(Time Domain)"]
        HDemucs["Hybrid Demucs<br>(Time+Frequency)"]
        HTDemucs["Hybrid Transformer<br>Demucs"]
    end
    
    DV1 --> Demucs
    DV1 --> Tasnet
    DV2 --> Demucs
    DV2 --> Tasnet
    DV3 --> HDemucs
    DV4 --> HTDemucs
    
    classDef version fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef arch fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class DV1,DV2,DV3,DV4 version;
    class Demucs,Tasnet,HDemucs,HTDemucs arch;
```

Sources: [demucs/model.py:61-218](), [demucs/hdemucs.py:334-464](), [demucs/htdemucs.py:27-219](), [demucs/tasnet.py:67-131]()

## Model Variants

Demucs comes in several architectural variants, each with different strengths:

1. **Original Demucs**: Time-domain convolutional neural network with optional LSTM layers.
2. **Conv-TasNet**: Time-domain model using a different architecture that works with shorter segments.
3. **Hybrid Demucs (HDemucs)**: Works in both time and frequency domains for improved performance.
4. **Hybrid Transformer Demucs (HTDemucs)**: Adds transformer architecture to the hybrid model.

Within UVR's implementation, these are organized by version:

| Version | Model Types | Key Features |
|---------|-------------|--------------|
| v1 | Demucs, Tasnet, Light | Base models, time domain only |
| v2 | Demucs, Tasnet, Demucs48_hq | Improved performance, new channel configurations |  
| v3 | mdx, mdx_extra, mdx_q, UVR_Models | Hybrid models (time+frequency domain) |
| v4 | hdemucs_mmi, htdemucs, htdemucs_ft, htdemucs_6s | Transformer-based models, 6-stem variants |

Sources: [models/Demucs_Models/model_data/model_name_mapper.json:1-34](), [demucs/hdemucs.py:334-464](), [demucs/htdemucs.py:27-219]()

## Hybrid Demucs Architecture

```mermaid
graph TD
    subgraph "Input"
        audio["Audio Input"]
    end
    
    subgraph "Processing Branches"
        time["Time Domain Branch"]
        freq["Frequency Domain Branch"]
    end
    
    subgraph "HDemucs Architecture"
        subgraph "Encoder"
            enc_time["Time Encoder Layers"]
            enc_freq["Frequency Encoder Layers"]
            merge["Branch Merge"]
        end
        
        subgraph "Core Processing"
            lstm["Optional LSTM"]
            transformer["Transformer<br>(HTDemucs only)"]
        end
        
        subgraph "Decoder"
            dec_freq["Frequency Decoder Layers"]
            dec_time["Time Decoder Layers"]
            split["Branch Split"]
        end
    end
    
    subgraph "Output"
        stems["Separated Stems"]
    end
    
    audio --> freq
    audio --> time
    
    freq --> enc_freq
    time --> enc_time
    
    enc_freq --> merge
    enc_time --> merge
    
    merge --> lstm
    lstm --> transformer
    
    transformer --> split
    
    split --> dec_freq
    split --> dec_time
    
    dec_freq --> stems
    dec_time --> stems
    
    classDef process fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class time,freq,enc_time,enc_freq,merge,lstm,transformer,split,dec_freq,dec_time process;
```

Sources: [demucs/hdemucs.py:334-464](), [demucs/hdemucs.py:704-795]()

## HDemucs Internal Structure

The Hybrid Demucs architecture combines time-domain and frequency-domain processing:

1. **Frequency Processing**:
   - Converts audio to spectrograms
   - Uses 2D convolutions on spectrogram data
   - Frequency embedding to enhance processing of different frequency bands

2. **Time Processing**:
   - Processes raw waveforms directly
   - Uses 1D convolutions for time-domain features

3. **Layer Structure**:
   - Encoder layers (with decreasing time/frequency resolution, increasing channels)
   - Core processing (LSTM and/or transformers)
   - Decoder layers (with increasing time/frequency resolution, decreasing channels)
   - Skip connections between encoder and decoder (like U-Net)

Sources: [demucs/hdemucs.py:65-153](), [demucs/hdemucs.py:252-331](), [demucs/spec.py:11-53]()

## Integration in UVR

```mermaid
flowchart TB
    subgraph "UVR Application"
        UI["UVR Main Interface"]
        Options["Demucs Options:<br>- Model Selection<br>- Segment Size<br>- Shifts<br>- Overlap"]
    end
    
    subgraph "Separation Core"
        separate["separate.py"]
        SepAttr["SeperateAttributes<br>Base Class"]
        SepDemucs["SeperateDemucs<br>Class"]
    end
    
    subgraph "Demucs Framework"
        apply["apply_model()"]
        bag["BagOfModels"]
        models["Demucs Model Variants"]
        segments["demucs_segments()"]
    end
    
    UI --> Options
    Options --> separate
    
    separate --> SepAttr
    SepAttr --> SepDemucs
    
    SepDemucs --> apply
    SepDemucs --> segments
    
    apply --> models
    apply --> bag
    
    classDef uvrClass fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef sepClass fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef demucsClass fill:#f9f9f9,stroke:#333,stroke-width:1px;
    
    class UI,Options uvrClass;
    class separate,SepAttr,SepDemucs sepClass;
    class apply,bag,models,segments demucsClass;
```

Sources: [separate.py:220-236](), [separate.py:1098-1277](), [demucs/apply.py:123-273](), [demucs/apply.py:274-304]()

## Demucs Processing Flow

```mermaid
sequenceDiagram
    participant User
    participant UVR as UVR Interface
    participant SepDemucs as SeperateDemucs
    participant Demucs as Demucs Model
    participant Apply as apply_model()
    
    User->>UVR: Select Demucs model & options
    UVR->>SepDemucs: Initialize separation
    SepDemucs->>SepDemucs: Load model
    SepDemucs->>SepDemucs: Configure segment size
    
    SepDemucs->>SepDemucs: Prepare mix
    SepDemucs->>Apply: Call apply_model()
    
    Apply->>Apply: Split audio into segments
    
    loop For each segment
        Apply->>Demucs: Process segment
        Demucs->>Demucs: Encode (time & freq branches)
        Demucs->>Demucs: Optional transformer processing
        Demucs->>Demucs: Decode (time & freq branches)
        Demucs->>Apply: Return separated segment
        Apply->>Apply: Crossfade segments
    end
    
    Apply->>SepDemucs: Return separated sources
    
    alt Dual output mode
        SepDemucs->>SepDemucs: Process primary stem
        SepDemucs->>SepDemucs: Invert to get secondary stem
    end
    
    SepDemucs->>UVR: Return separated audio
    UVR->>User: Save separated files
```

Sources: [separate.py:1098-1277](), [demucs/apply.py:123-273](), [demucs/hdemucs.py:687-796]()

## Key Configuration Parameters

When using Demucs models in UVR, these are the primary parameters that affect performance and quality:

### Model Selection
Choosing the right model is critical for optimal separation:

- **Demucs v1/v2**: Original time-domain models (tasnet, demucs, light)
- **Demucs v3**: Hybrid models combining time and frequency domain (mdx, mdx_extra)
- **Demucs v4**: Transformer-based models (htdemucs variants)

Specialized UVR models are also available: `UVR_Model_1`, `UVR_Model_2`, and `UVR_Model_ht`.

### Processing Options

| Parameter | Description | Impact |
|-----------|-------------|--------|
| Segment Size | Size of audio chunks processed together | Larger values use more memory but may improve quality |
| Shifts | Number of time-shifted evaluations | Higher values improve quality but increase processing time |
| Overlap | Overlap between segments (0-1) | Higher values can reduce artifacts at segment boundaries |
| Split Mode | Splitting strategy for frequency bands | Affects how frequency content is processed |
| Stem Selection | Which stems to extract | Selects which sources to separate |

Sources: [separate.py:220-236](), [separate.py:1098-1138](), [demucs/apply.py:123-178]()

## Available Demucs Models

UVR includes a variety of pre-trained Demucs models:

### Version 3 (Hybrid Models)
- **mdx**: Base hybrid model
- **mdx_extra**: Enhanced hybrid model (better quality)
- **mdx_q**: Quantized version (smaller, faster)
- **UVR_Model_1/2**: Custom UVR-optimized models

### Version 4 (Transformer Models)
- **htdemucs**: Hybrid transformer model
- **htdemucs_ft**: Fine-tuned version
- **htdemucs_6s**: 6-stem version (vocals, drums, bass, guitar, piano, other)
- **UVR_Model_ht**: UVR-optimized transformer model

Sources: [models/Demucs_Models/model_data/model_name_mapper.json:20-33](), [demucs/pretrained.py:92-106]()

## Performance Considerations

Demucs models have different performance characteristics:

- **Memory Usage**: Hybrid and Transformer models require more RAM
- **Processing Time**: Affected by shifts, segment size, model complexity
- **GPU Acceleration**: Significantly improves processing speed
- **Stem Quality**: Different models excel at different stems (vocals, drums, etc.)

Best practices:
1. For vocals, HTDemucs models often provide the best quality
2. For instrumental separation, larger segment sizes usually work better
3. For speed, consider quantized models (mdx_q) or reducing shifts
4. For low memory systems, use smaller segment sizes or earlier Demucs versions

Sources: [separate.py:1098-1277](), [demucs/apply.py:123-273]()

## Technical Implementation

The integration of Demucs in UVR is handled by the `SeperateDemucs` class:

1. **Initialization**: Sets up model parameters from UVR interface
2. **Model Loading**: Loads appropriate Demucs model variant
3. **Audio Processing**:
   - Splits audio into segments based on configured segment size
   - Applies processing with configured shifts and overlap
   - Handles stem selection and optional secondary stems
4. **Output Handling**:
   - Returns primary and/or secondary stems
   - Handles format conversion and normalization

The class interfaces with the core Demucs framework through the `apply_model()` function, which manages the splitting of audio into segments and the application of the model.

Sources: [separate.py:1098-1277](), [demucs/apply.py:123-273]()

## Conclusion

Demucs models represent the most advanced audio separation technology integrated into UVR. From the original time-domain models to the latest hybrid transformer architectures, they offer flexibility and high-quality separation for a wide range of audio sources. By understanding the different model variants and configuration options, users can optimize their separation tasks for specific requirements in quality, speed, and resource usage.

---

# Page: Ensemble Mode

# Ensemble Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UVR.py](UVR.py)
- [__version__.py](__version__.py)
- [demucs/filtering.py](demucs/filtering.py)
- [requirements.txt](requirements.txt)
- [separate.py](separate.py)

</details>



Ensemble Mode is an advanced feature in Ultimate Vocal Remover GUI (UVR) that enables combining the outputs of multiple audio separation models to achieve higher quality results than what individual models can produce alone. By leveraging the strengths of different models and applying specialized combination algorithms, users can often achieve superior vocal and instrumental separations.

## Overview

Ensemble Mode works by processing the same audio input through multiple models, then intelligently combining their outputs using user-specified algorithms. This approach can often overcome the limitations of individual models, resulting in cleaner separations with fewer artifacts.

```mermaid
flowchart TB
    subgraph "Ensemble Mode Process"
        Input["Input Audio File"] --> Process["Process with Multiple Models"]
        Process --> Outputs["Individual Model Outputs"]
        Outputs --> EnsembleAlgorithm["Apply Ensemble Algorithm"]
        EnsembleAlgorithm --> FinalOutput["Final Ensembled Output"]
    end
    
    subgraph "Model Processing"
        Process --> Model1["VR Architecture Model"]
        Process --> Model2["MDX-Net Model"]
        Process --> Model3["Demucs Model"]
        Model1 --> Stem1["Model 1 Output"]
        Model2 --> Stem2["Model 2 Output"]
        Model3 --> Stem3["Model 3 Output"]
        Stem1 --> Outputs
        Stem2 --> Outputs
        Stem3 --> Outputs
    end
```

Sources: [UVR.py:748-806](), [separate.py:69-138]()

## Key Components and Implementation

Ensemble Mode is primarily implemented through the `Ensembler` class, which handles the configuration, processing, and combining of the outputs from multiple models.

```mermaid
classDiagram
    class Ensembler {
        +__init__(is_manual_ensemble)
        +ensemble_outputs(audio_file_base, export_path, stem, is_4_stem, is_inst_mix)
        +ensemble_manual(audio_inputs, audio_file_base, is_bulk)
        +get_files_to_ensemble(folder, prefix, suffix)
        -is_save_all_outputs_ensemble
        -chosen_ensemble
        -primary_algorithm
        -secondary_algorithm
        -ensemble_primary_stem
        -ensemble_secondary_stem
        -is_normalization
        -is_wav_ensemble
    }
    
    class ModelData {
        +is_ensemble_mode
        +ensemble_primary_stem
        +ensemble_secondary_stem
        +is_4_stem_ensemble
        +is_multi_stem_ensemble
    }
    
    class SeperateAttributes {
        +is_ensemble_mode
        +ensemble_primary_stem
        +is_4_stem_ensemble
        +is_multi_stem_ensemble
    }
    
    ModelData --> Ensembler : provides configuration
    SeperateAttributes --> Ensembler : uses for processing
```

Sources: [UVR.py:748-806](), [UVR.py:328-447](), [separate.py:68-138]()

### Ensemble Types

UVR supports three main types of ensemble operations:

1. **Standard Ensemble (2-stem)**: Combines the primary stem (usually vocals) and secondary stem (usually instrumental) separately
2. **4-Stem Ensemble**: Processes and ensembles four stems independently (vocals, drums, bass, and other)
3. **Multi-Stem Ensemble**: Allows for flexible combinations of different stem types

| Ensemble Type | Description | Primary Use Case |
|---------------|-------------|------------------|
| Standard | Processes primary and secondary stems separately | General vocal/instrumental separation |
| 4-Stem | Processes vocals, drums, bass, and other independently | Complete music unmixing |
| Multi-Stem | Flexible combination of multiple stem types | Custom separation tasks |

Sources: [UVR.py:435-447]()

## Ensemble Processing Workflow

The ensemble process follows a specific workflow, from initial model selection to final output:

```mermaid
sequenceDiagram
    participant User
    participant GUI as UVR GUI
    participant Ensembler
    participant Models as Separation Models
    participant SpecUtils as spec_utils.ensemble_inputs

    User->>GUI: Select Ensemble Mode
    User->>GUI: Choose ensemble algorithm
    User->>GUI: Configure stem settings
    User->>GUI: Start processing
    
    GUI->>Models: Process audio with Model 1
    Models->>GUI: Return Model 1 output
    GUI->>Models: Process audio with Model 2
    Models->>GUI: Return Model 2 output
    GUI->>Models: Process audio with Model N
    Models->>GUI: Return Model N output
    
    GUI->>Ensembler: Initialize ensemble process
    Ensembler->>Ensembler: Collect model outputs
    Ensembler->>SpecUtils: Apply ensemble algorithm
    SpecUtils->>Ensembler: Return ensembled result
    Ensembler->>GUI: Return final output
    GUI->>User: Display completed ensembled files
```

Sources: [UVR.py:773-796](), [separate.py:72-146]()

### Ensemble Algorithm Selection

The system supports different algorithms for combining the outputs, which can be configured separately for primary and secondary stems:

1. **Average**: Simple arithmetic mean of all model outputs
2. **Min-Mag**: Selects minimum magnitude for each frequency bin
3. **Max-Mag**: Selects maximum magnitude for each frequency bin
4. **Median**: Uses the median value across all model outputs

The selection of the appropriate algorithm depends on the specific characteristics of the audio being processed and the models used.

Sources: [UVR.py:754-764]()

## Configuration Options

Ensemble Mode offers a variety of configuration options:

### Basic Options

- **Ensemble Algorithm**: Selection of combination algorithm for primary and secondary stems
- **Save All Outputs**: Option to save individual model outputs alongside the ensembled result
- **Ensemble Name**: Custom name for the ensemble operation (appended to output files)
- **Audio Format Settings**: WAV type, MP3 bitrate, normalization, etc.

### Advanced Options

- **Wave Domain Ensemble**: Option to ensemble in waveform domain instead of spectrogram domain
- **Normalization**: Apply normalization to the outputs before ensembling
- **Stem Selection**: Choose which stems to ensemble (primary/secondary)

Sources: [UVR.py:749-772]()

## Implementation Details

The ensemble process is implemented primarily through two methods in the `Ensembler` class:

1. **`ensemble_outputs`**: Processes outputs from automatic ensemble operations
2. **`ensemble_manual`**: Allows users to manually select files for ensembling

The actual combining of audio files is performed by `spec_utils.ensemble_inputs()`, which takes the following key parameters:
- List of audio files to ensemble
- Ensemble algorithm to use
- Normalization flag
- Output path

Sources: [UVR.py:773-807]()

## Integration with Model Types

Ensemble Mode works with all three main model types in UVR:

| Model Architecture | Implementation in Ensemble | Stem Support |
|--------------------|----------------------------|--------------|
| VR Architecture | Leverages vocal and instrumental separation | 2-stem |
| MDX-Net | Supports flexible stem configuration | 2-stem or 4-stem |
| Demucs | Full support for multi-stem separation | 2-stem, 4-stem, or 6-stem |

This integration happens through the `ModelData` class, which handles the configuration and processing of each model type in the ensemble context.

Sources: [UVR.py:434-447](), [separate.py:221-244](), [separate.py:280-288]()

## Usage Examples

### Basic 2-Stem Ensemble

1. Select "Ensemble Mode" as the processing method
2. Choose models to include in the ensemble
3. Select an ensemble algorithm (e.g., "Average")
4. Process the audio file
5. The system will produce ensembled vocal and instrumental tracks

### 4-Stem Ensemble

1. Select "Ensemble Mode" as the processing method
2. Choose "4-Stem" from the ensemble stem options
3. Select appropriate models that support multi-stem separation
4. Process the audio file
5. The system will produce ensembled outputs for vocals, drums, bass, and other instruments

## Best Practices

- Use models that have complementary strengths for better results
- For vocal separation, try Average or Min-Mag algorithms
- For instrumental separation, try Max-Mag for better preservation of details
- Experiment with different algorithm combinations for primary and secondary stems
- Consider saving all outputs when testing to compare individual model results with the ensemble

## Technical Limitations

- Ensemble processing requires significantly more computational resources
- Processing time increases with the number of models used
- Memory usage can be substantial when using multiple large models
- Some combination algorithms may work better than others depending on the specific audio material

Sources: [UVR.py:748-807](), [separate.py:68-138]()

---

# Page: Audio Processing Pipeline

# Audio Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__version__.py](__version__.py)
- [demucs/filtering.py](demucs/filtering.py)
- [lib_v5/mdxnet.py](lib_v5/mdxnet.py)
- [lib_v5/mixer.ckpt](lib_v5/mixer.ckpt)
- [lib_v5/modules.py](lib_v5/modules.py)
- [lib_v5/spec_utils.py](lib_v5/spec_utils.py)
- [lib_v5/tfc_tdf_v3.py](lib_v5/tfc_tdf_v3.py)
- [separate.py](separate.py)

</details>



This document provides a technical overview of the audio processing pipeline in the Ultimate Vocal Remover GUI (UVR). It explains how audio data flows through the system from input to output, covering the various processing stages, model architectures, and transformation techniques. For information about specific model architectures, see [Audio Separation Models](#3), and for advanced processing options, see [Advanced Processing Options](#4.3).

## Pipeline Overview

The UVR audio processing pipeline transforms input audio files into separated stems (vocal and instrumental components) through a series of well-defined stages. The system supports multiple separation model architectures, each with its own processing approach.

```mermaid
flowchart TD
    subgraph "Input Processing"
        A["Audio File Input"] --> B["Format Decoding"]
        B --> C["Data Preparation"]
    end
    
    subgraph "Model Selection & Routing"
        C --> D{"Model Architecture Type"}
        D -->|"VR" Architecture| E["SeperateVR"]
        D -->|"MDX-Net"| F["SeperateMDX"]
        D -->|"MDX-Net C"| G["SeperateMDXC"]
        D -->|"Demucs"| H["SeperateDemucs"]
    end
    
    subgraph "Core Processing"
        E --> I["Spectral Processing"]
        F --> J["TFC-TDF Network Processing"]
        G --> K["MDX-C Model Processing"]
        H --> L["Demucs Processing"]
        
        I & J & K & L --> M["Raw Separation Results"]
    end
    
    subgraph "Post-Processing"
        M --> N["Optional Secondary Model"]
        N --> O["Source Inversion (if needed)"]
        O --> P["Optional Vocal Splitting"]
        P --> Q["Formatting & Normalization"]
    end
    
    subgraph "Output Generation"
        Q --> R["File Export (WAV/FLAC/MP3)"]
    end
```

Sources: [separate.py:68-457]()

## Input Processing

The pipeline begins with loading and preprocessing the input audio file. This stage handles format conversion, resampling if necessary, and preparing the audio data for the selected model architecture.

### Audio Loading

The system loads audio using librosa, supporting various input formats including WAV, MP3, and FLAC. Input audio is converted to a standardized format (typically stereo at 44.1kHz sample rate).

```mermaid
flowchart TD
    A["prepare_mix()"] --> B["librosa.load()"]
    B --> C["Convert to numpy array"]
    C --> D["Format as (channels, samples)"]
    D --> E["Handle pitch changes if needed"]
    E --> F["Normalized audio data ready for processing"]
```

Sources: [separate.py:497-498](), [lib_v5/spec_utils.py:83-92](), [lib_v5/spec_utils.py:94-108]()

## Separation Architecture Routing

The UVR system determines which separation architecture to use based on the selected model. Each architecture follows a different approach but shares common base functionality through the `SeperateAttributes` class.

### Architecture Selection Logic

```mermaid
classDiagram
    class SeperateAttributes {
        +initialize model settings
        +process audio
        +check_label_secondary_stem_runs()
        +running_inference_console_write()
        +write_audio()
        +pitch_fix()
    }
    
    SeperateAttributes <|-- SeperateMDX
    SeperateAttributes <|-- SeperateMDXC
    SeperateAttributes <|-- SeperateVR
    SeperateAttributes <|-- SeperateDemucs
    
    class SeperateMDX {
        +seperate()
        +initialize_model_settings()
        +demix()
        +run_model()
    }
    
    class SeperateMDXC {
        +seperate()
        +demix()
    }
    
    class SeperateVR {
        +seperate()
        +inference()
        +process_map()
    }
    
    class SeperateDemucs {
        +seperate()
        +run_demucs()
        +run_model()
    }
```

Sources: [separate.py:68-187](), [separate.py:472-625](), [separate.py:639-733]()

## Core Processing Methods

Each separation architecture employs different techniques for isolating vocals and instruments.

### MDX-Net Processing Pipeline

The MDX-Net approach uses a Convolutional TFC-TDF Network to separate audio components in the spectral domain.

```mermaid
flowchart TD
    A["Input Audio"] --> B["STFT Conversion"]
    B --> C["Initialize TFC-TDF Model"]
    C --> D["Process in Chunks"]
    
    subgraph "MDX Processing Loop"
        D --> E["Split into Batches"]
        E --> F["Apply Model (forward pass)"]
        F --> G["Apply Window if Needed"]
        G --> H["Accumulate Results"]
        H --> I["Process Next Chunk"]
    end
    
    I --> J["Combine Results"]
    J --> K["Apply Compensation"]
    K --> L["Optional Pitch Fixing"]
    L --> M["Optional Denoising"]
```

Sources: [separate.py:472-625](), [lib_v5/tfc_tdf_v3.py:5-53](), [lib_v5/tfc_tdf_v3.py:149-252]()

### STFT Processing

At the core of spectral-based separation is the Short-Time Fourier Transform (STFT), which converts time-domain audio signals to time-frequency representations:

```mermaid
flowchart LR
    A["Audio Waveform"] --> B["STFT"]
    B --> C["Magnitude & Phase"]
    C --> D["Model Processing"]
    D --> E["Modified Spectrogram"]
    E --> F["Inverse STFT"]
    F --> G["Separated Audio"]
    
    subgraph "STFT Implementation"
        B1["window = hann_window"] --> B2["torch.stft()"]
        B2 --> B3["Reshape & Permute"]
    end
    
    subgraph "Inverse STFT Implementation"
        F1["Reshape"] --> F2["torch.istft()"]
        F2 --> F3["Reshape to (channels, samples)"]
    end
```

Sources: [lib_v5/tfc_tdf_v3.py:5-53](), [lib_v5/spec_utils.py:252-282](), [lib_v5/spec_utils.py:284-307]()

## Model Application Process

The system applies the selected model to process audio data in an optimized way, utilizing GPU acceleration when available.

### Inference Process

```mermaid
flowchart TD
    A["Initialize Model"] --> B["Set Device (CPU/CUDA/MPS)"]
    B --> C["Prepare Audio Data"]
    C --> D["Process in Chunks"]
    
    subgraph "Processing Loop"
        D --> E["Extract Chunk"]
        E --> F["Apply Model"]
        F --> G["Store Results"]
        G --> H{"More Chunks?"}
        H -->|"Yes"| E
        H -->|"No"| I["Finalize Processing"]
    end
    
    I --> J["Apply Post-processing"]
    J --> K["Return Separated Sources"]
```

Sources: [separate.py:542-625](), [separate.py:483-494]()

## TFC-TDF Network Architecture

The TFC-TDF (Time-Frequency Convolutional Time-Delay Flow) architecture is a key component of the MDX-Net models:

```mermaid
flowchart TB
    subgraph "TFC_TDF_net"
        A["Input"] --> B["STFT"]
        B --> C["First Conv"]
        
        subgraph "Encoder Blocks"
            C --> D["TFC_TDF Block 1"]
            D --> E["Downscale"]
            E --> F["TFC_TDF Block 2"]
            F --> G["Downscale"]
            G --> H["..."]
        end
        
        H --> I["Bottleneck TFC_TDF"]
        
        subgraph "Decoder Blocks"
            I --> J["Upscale"]
            J --> K["TFC_TDF Block n"]
            K --> L["Upscale"]
            L --> M["TFC_TDF Block n-1"]
            M --> N["..."]
        end
        
        N --> O["Final Conv"]
        O --> P["Inverse STFT"]
        P --> Q["Output"]
    end
```

Sources: [lib_v5/tfc_tdf_v3.py:149-252](), [lib_v5/tfc_tdf_v3.py:108-146]()

## Post-Processing Capabilities

After the initial separation, the system offers several post-processing options to enhance results.

### Secondary Model Processing

The system can apply a secondary model to refine the separation results:

```mermaid
flowchart LR
    A["Primary Separation"] --> B{"Secondary Model Enabled?"}
    B -->|"No"| D["Final Result"]
    B -->|"Yes"| C["Apply Secondary Model"]
    C --> E["Scale and Combine Results"]
    E --> D
```

Sources: [separate.py:372-378](), [separate.py:507-508]()

### Vocal Splitting

The system can split vocals into lead and backing components:

```mermaid
flowchart TD
    A["Vocal Stem"] --> B{"Vocal Split Enabled?"}
    B -->|"No"| E["Final Vocal Output"]
    B -->|"Yes"| C["Process with Vocal Split Model"]
    C --> D["Lead Vocals & Backing Vocals"]
    D --> E
```

Sources: [separate.py:345-370](), [separate.py:429-452]()

## Output Generation

The final stage of the pipeline handles formatting and saving the processed audio.

### Audio Output Process

```mermaid
flowchart TD
    A["Separated Sources"] --> B["Normalize Audio"]
    B --> C{"Output Format Selection"}
    C -->|"WAV"| D["Save as WAV"]
    C -->|"FLAC"| E["Save as FLAC"]
    C -->|"MP3"| F["Save as MP3"]
    
    D & E & F --> G["Optional Deverb Processing"]
    G --> H["Final Output Files"]
```

Sources: [separate.py:386-457](), [lib_v5/spec_utils.py:83-92]()

## Data Flow Diagram

The following diagram illustrates the complete data flow through the UVR audio processing pipeline:

```mermaid
flowchart LR
    A["Audio File"] --> B["prepare_mix()"]
    B --> C["Model Selection"]
    
    subgraph "Model-specific Processing"
        C --> D1["SeperateMDX.seperate()"]
        C --> D2["SeperateMDXC.seperate()"]
        C --> D3["SeperateVR.seperate()"]
        C --> D4["SeperateDemucs.seperate()"]
    end
    
    D1 & D2 & D3 & D4 --> E["primary_source/secondary_source"]
    
    E --> F["process_secondary_stem()"]
    F --> G["final_process()"]
    G --> H["write_audio()"]
    
    H --> I1["vocals.wav"]
    H --> I2["instrumental.wav"]
    H --> I3["Optional split stems"]
    
    J["Secondary Model"] -.-> F
    K["Vocal Split Model"] -.-> H
```

Sources: [separate.py:472-532](), [separate.py:639-732](), [separate.py:380-383](), [separate.py:386-457]()

## Key Classes and Functions Reference

The following table summarizes the key components of the audio processing pipeline:

| Component | Purpose | Location |
|-----------|---------|----------|
| `SeperateAttributes` | Base class with shared attributes for all separation methods | [separate.py:68-187]() |
| `SeperateMDX` | Implementation for MDX-Net models | [separate.py:472-625]() |
| `SeperateMDXC` | Implementation for MDX-Net C models | [separate.py:639-733]() |
| `STFT` | Short-Time Fourier Transform implementation | [lib_v5/tfc_tdf_v3.py:5-53]() |
| `TFC_TDF_net` | Neural network architecture for MDX models | [lib_v5/tfc_tdf_v3.py:149-252]() |
| `process_secondary_stem` | Processes audio with secondary model | [separate.py:372-378]() |
| `final_process` | Handles final processing and audio writing | [separate.py:380-383]() |
| `write_audio` | Saves audio to file with various formats | [separate.py:386-457]() |
| `normalize` | Normalizes audio to prevent clipping | [lib_v5/spec_utils.py:83-92]() |

Sources: [separate.py](), [lib_v5/tfc_tdf_v3.py](), [lib_v5/spec_utils.py]()

---

# Page: Vocal Removal Process

# Vocal Removal Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__version__.py](__version__.py)
- [demucs/filtering.py](demucs/filtering.py)
- [lib_v5/mdxnet.py](lib_v5/mdxnet.py)
- [lib_v5/mixer.ckpt](lib_v5/mixer.ckpt)
- [lib_v5/modules.py](lib_v5/modules.py)
- [lib_v5/spec_utils.py](lib_v5/spec_utils.py)
- [lib_v5/tfc_tdf_v3.py](lib_v5/tfc_tdf_v3.py)
- [separate.py](separate.py)

</details>



This document provides a detailed technical explanation of how UVR (Ultimate Vocal Remover) processes audio files to separate vocal and instrumental stems. It covers the core separation workflow, model-specific implementation details, and the technical aspects of the audio processing pipeline.

For information about audio format conversion options, see [Audio Formats and Conversion](#4.2). For post-processing options after vocal removal, see [Advanced Processing Options](#4.3).

## Overview of the Separation Process

The vocal removal process in UVR is implemented through a modular architecture that supports multiple separation approaches. At its core, the process involves transforming an input audio file into separate vocal and instrumental stems (or other stem types depending on the model and configuration).

```mermaid
flowchart TD
    A["Input Audio"] --> B["Audio Preparation"]
    B --> C["Model Selection & Loading"]
    C --> D{"Model Architecture"}
    D -->|"VR Architecture"| E1["Spectrogram-based Separation"]
    D -->|"MDX-Net"| E2["TFC-TDF Network Processing"]
    D -->|"Demucs"| E3["Waveform-based Separation"]
    E1 & E2 & E3 --> F["Source Generation"]
    F --> G1["Primary Stem (e.g., Vocals)"]
    F --> G2["Secondary Stem (e.g., Instrumental)"]
    G1 & G2 --> H["Post-Processing"]
    H --> I["Output Files"]
```

Sources: [separate.py:1-86](), [separate.py:288-312]()

## Separation Architecture

UVR implements a class-based architecture for audio separation with a base class `SeperateAttributes` that provides common functionality and derived classes for specific model architectures.

```mermaid
classDiagram
    class SeperateAttributes {
        +process_data: dict
        +model_path: str
        +model_name: str
        +primary_stem: str
        +secondary_stem: str
        +device: torch.device
        +start_inference_console_write()
        +running_inference_console_write()
        +load_cached_sources()
        +write_audio()
        +process_secondary_stem()
        +final_process()
        +pitch_fix()
    }
    
    SeperateAttributes <|-- SeperateMDX
    SeperateAttributes <|-- SeperateMDXC
    SeperateAttributes <|-- SeperateVR
    SeperateAttributes <|-- SeperateDemucs
    
    class SeperateMDX {
        +seperate()
        +initialize_model_settings()
        +demix()
        +run_model()
    }
    
    class SeperateMDXC {
        +seperate()
        +demix()
    }
    
    class SeperateVR {
        +seperate()
        +inference()
    }
    
    class SeperateDemucs {
        +seperate()
        +run_model()
    }
```

Sources: [separate.py:68-172](), [separate.py:472-637](), [separate.py:639-746]()

## Core Separation Workflow

All model architectures follow a similar high-level workflow:

1. **Preparation**: Load audio file and initialize model
2. **Processing**: Apply model-specific separation algorithms
3. **Output Generation**: Process and save primary and secondary stems

### Initialization Phase

The separation process begins with the initialization of a model-specific separation class. The class is constructed with configuration parameters that determine the separation behavior.

```mermaid
sequenceDiagram
    participant User
    participant UVR as UVR Main Window
    participant Processor as Separation Processor
    participant Model as Model Class
    
    User->>UVR: Select file and configure parameters
    UVR->>Processor: Initialize separation with parameters
    Processor->>Model: Create model-specific separator instance
    Model->>Processor: Return initialized separator
    Processor->>UVR: Ready for processing
```

Sources: [separate.py:68-177]()

### Audio Preparation

Before applying the separation models, UVR prepares the audio by:

1. Loading the file using librosa
2. Converting to the appropriate format (mono/stereo)
3. Resampling to the model's required sample rate if necessary

This preparation is handled in the `prepare_mix` function which is called at the beginning of each separation class's `seperate` method.

Sources: [separate.py:472-504](), [separate.py:639-656]()

## Model-Specific Separation Approaches

UVR supports three primary model architectures, each with its own approach to audio separation:

### 1. MDX-Net Separation Process

MDX-Net models use a TFC-TDF (Time-Frequency Convolutional Time-Delay Flow) architecture to separate audio in the time-frequency domain.

```mermaid
flowchart TD
    A["Input Audio"] --> B["Short-Time Fourier Transform (STFT)"]
    B --> C["TFC-TDF Model Processing"]
    C --> D["Spectral Masking"]
    D --> E["Inverse STFT"]
    E --> F["Output Stems"]
    
    subgraph "TFC-TDF Network"
        TFC1["Temporal-Frequency Convolution 1"]
        TDF["Time-Delay Flow"]
        TFC2["Temporal-Frequency Convolution 2"]
        TFC1 --> TDF --> TFC2
    end
```

The MDX-Net separation process in UVR follows these steps:

1. **Initialization**: Load model weights from ONNX file or checkpoint
2. **STFT Conversion**: Convert audio to complex spectrogram
3. **Model Application**: Process spectrogram through TFC-TDF network
4. **Source Generation**: Convert model output back to time domain
5. **Post-Processing**: Apply optional denoising and other enhancements

Key components implemented in code:

- **STFT Class**: Handles the Fourier transform operations in [lib_v5/tfc_tdf_v3.py:5-53]()
- **TFC_TDF_net Class**: Implements the network in [lib_v5/tfc_tdf_v3.py:149-252]()
- **Separation Logic**: Implemented in `SeperateMDX.seperate()` method in [separate.py:472-634]()

Sources: [separate.py:472-634](), [lib_v5/tfc_tdf_v3.py:5-53](), [lib_v5/tfc_tdf_v3.py:149-252]()

### 2. VR Architecture Separation Process

The VR Architecture uses a spectrogram-based approach with:

1. **Spectrogram Conversion**: Convert audio to magnitude and phase spectrograms
2. **Neural Network Processing**: Apply trained model to create separation masks
3. **Mask Application**: Apply masks to separate components in frequency domain
4. **Inverse Transform**: Convert processed spectrograms back to audio

The VR Architecture handles bands differently based on frequencies:

| Band | Frequency Range | Processing |
|------|----------------|------------|
| Low  | 0 - Low cutoff | Apply low-pass filter |
| Mid  | Low cutoff - High cutoff | Apply band-pass filtering |
| High | High cutoff - Max | Apply high-pass filter + optional high-end processing |

Sources: [lib_v5/spec_utils.py:252-283](), [lib_v5/spec_utils.py:309-352]()

### 3. Demucs Separation Process

Demucs models work directly on the waveform using a U-Net-like architecture:

1. **Preprocessing**: Chunk audio into overlapping segments
2. **Waveform Processing**: Apply convolutional layers directly to time-domain signal
3. **Multiple Sources**: Generate multiple stems simultaneously (vocals, drums, bass, other)
4. **Overlap-Add**: Combine overlapping segments with crossfading

Sources: [separate.py:3-7]()

## Implementation Details

### Batch Processing and Memory Management

UVR implements a chunking approach to handle large audio files efficiently:

```mermaid
flowchart LR
    A["Audio Signal"] --> B["Split into Chunks"]
    B --> C{"Process Each Chunk"}
    C --> D["Window Function (optional)"]
    D --> E["Model Inference"]
    E --> F["Overlap-Add Reconstruction"]
    F --> G["Full Processed Audio"]
```

This approach is implemented in the `demix` method of separation classes. It:

1. Splits audio into overlapping chunks
2. Processes each chunk independently
3. Applies windowing functions to prevent artifacts
4. Recombines using overlap-add technique

Sources: [separate.py:542-607]()

### Device Management and GPU Acceleration

UVR supports multiple computation devices:

```python
# Device selection logic (simplified)
if self.is_gpu_conversion >= 0:
    if mps_available:  # macOS Metal support
        self.device, self.is_other_gpu = 'mps', True
    elif cuda_available:  # CUDA support
        self.device = CUDA_DEVICE
        self.run_type = ['CUDAExecutionProvider']
```

The code manages device selection based on:
- Available hardware (CUDA, Metal)
- User preferences
- Model compatibility with specific hardware

Sources: [separate.py:180-194]()

### Secondary Model Processing

UVR supports an optional secondary model to refine separation results:

```mermaid
flowchart TD
    A["Primary Model Processing"] --> B["Primary Source"]
    A --> C["Secondary Source"]
    D["Secondary Model"] --> E["Refined Primary Source"]
    D --> F["Refined Secondary Source"]
    B --> G["Mixing & Scaling"]
    E --> G
    G --> H["Final Primary Output"]
    C --> I["Mixing & Scaling"]
    F --> I
    I --> J["Final Secondary Output"]
```

The secondary model processing is implemented through:

1. The `process_secondary_stem` method that applies scaling and mixing
2. The `final_process` method that assembles the final output

Sources: [separate.py:372-383](), [separate.py:380-384]()

### Audio Output Generation

After processing, UVR saves the separated stems with these steps:

1. **Normalization**: Optional normalization to prevent clipping
2. **Format Conversion**: Save in the selected format (WAV, MP3, FLAC)
3. **Metadata**: Add appropriate metadata to output files

The actual saving happens in the `write_audio` method which handles:
- Normal stem output
- Vocal split variations (lead/backing vocals)
- Deverb processing
- Instrument-with-vocals variations

Sources: [separate.py:386-457]()

## Advanced Audio Processing Features

### Pitch Change Handling

UVR supports pitch shifting during the separation process:

```python
# Pitch shifting implementation
if self.is_pitch_change:
    mix, sr_pitched = spec_utils.change_pitch_semitones(mix, 44100, semitone_shift=-self.semitone_shift)
```

This is implemented in `spec_utils.py` and used by the separation classes to handle audio in different keys.

Sources: [separate.py:556-557](), [lib_v5/spec_utils.py:715-722]()

### Vocal Split Chain Processing

For models supporting vocal splitting (separating lead and backing vocals):

```mermaid
flowchart TD
    A["Master Vocal Source"] --> B["Vocal Split Model"]
    B --> C["Lead Vocals"]
    B --> D["Backing Vocals"]
    E["Master Instrumental Source"] --> F["Optional Instrumental with Lead"]
    E --> G["Optional Instrumental with Backing"]
    C --> F
    D --> G
```

This functionality is implemented in the `process_vocal_split_chain` method which:
1. Checks if conditions for vocal splitting are met
2. Processes the master vocal source to separate lead and backing vocals
3. Optionally creates instrumental tracks with either lead or backing vocals

Sources: [separate.py:345-371]()

## Conclusion

The vocal removal process in UVR represents a sophisticated audio processing pipeline that leverages multiple deep learning architectures to achieve high-quality source separation. The system's modular design allows for flexibility in processing approaches and supports additional features like vocal splitting and secondary model processing to enhance separation quality.

The implementation balances processing quality with resource efficiency through techniques like chunking, device optimization, and cached processing to provide a powerful yet accessible audio separation solution.

---

# Page: Audio Formats and Conversion

# Audio Formats and Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UVR.py](UVR.py)
- [__version__.py](__version__.py)
- [demucs/filtering.py](demucs/filtering.py)
- [requirements.txt](requirements.txt)
- [separate.py](separate.py)

</details>



This document details the audio formats supported by Ultimate Vocal Remover GUI and explains how audio conversion works within the application. For information about the audio processing pipeline, see [Audio Processing Pipeline](#4).

## Supported Audio Formats

Ultimate Vocal Remover GUI supports multiple audio formats for both input and output operations, ensuring flexibility when working with different audio sources and when saving the processed results.

### Input Formats

UVR leverages libraries like audioread and librosa to support reading from a wide variety of audio formats including:

- WAV (Waveform Audio File Format)
- MP3 (MPEG Audio Layer III)
- FLAC (Free Lossless Audio Codec)
- OGG (Ogg Vorbis)
- M4A/AAC (Advanced Audio Coding)

All input audio is internally converted to a format suitable for processing by the source separation models.

### Output Formats

The application allows saving processed audio in the following formats:

- WAV: High-quality, uncompressed audio suitable for further processing
- FLAC: Lossless compressed audio maintaining full quality while reducing file size
- MP3: Lossy compressed audio with configurable bitrates for smaller file sizes

Sources: [UVR.py:372-375](). [separate.py:386-394]().

## Audio Conversion Workflow

The following diagram illustrates how audio is loaded, processed, and saved in different formats within the UVR application:

```mermaid
flowchart TB
    subgraph "Input Stage"
        A["Input Audio File"] --> B["prepare_mix()"]
        B --> C["Convert to Internal\nRepresentation (numpy array)"]
    end

    subgraph "Processing Stage"
        C --> D["Source Separation Model"]
        D --> E["Processed Audio Stems\n(numpy arrays)"]
    end

    subgraph "Output Stage"
        E --> F["write_audio()"]
        F --> G["save_audio_file()"]
        G --> H{{"Format Selection"}}
        H --> |"WAV"| I["SF Write\n(WAV Format)"]
        H --> |"FLAC"| J["SF Write + Convert\n(FLAC Format)"]
        H --> |"MP3"| K["SF Write + Convert\n(MP3 Format)"]
    end

    classDef stage fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class "Input Stage" stage;
    class "Processing Stage" stage;
    class "Output Stage" stage;
```

Sources: [separate.py:386-394](), [UVR.py:47-51]().

## Format Conversion Implementation

UVR implements audio format conversion through a combination of the `write_audio` method in the separation classes and the `save_format` function. Here's how the conversion pipeline works:

```mermaid
sequenceDiagram
    participant Model as "Separation Model"
    participant Write as "write_audio()"
    participant Normalize as "spec_utils.normalize()"
    participant SF as "soundfile.write()"
    participant Convert as "save_format()"
    
    Model->>Write: Pass separated audio (numpy array)
    Write->>Normalize: Normalize audio if enabled
    Normalize->>SF: Write normalized audio to WAV
    SF->>Convert: Pass WAV path for format conversion
    
    alt Selected Format is WAV
        Convert->>Convert: Keep as WAV
    else Selected Format is FLAC
        Convert->>Convert: Convert WAV to FLAC
    else Selected Format is MP3
        Convert->>Convert: Convert WAV to MP3 with bitrate
    end
```

Sources: [separate.py:386-394](), [UVR.py:387-394]().

## Configuration Parameters

### WAV Format Types

UVR supports different WAV format types through the `wav_type_set` parameter:

| Parameter | Description | Effect |
|-----------|-------------|--------|
| `PCM_16` | 16-bit integer PCM | Standard CD quality, smaller files |
| `PCM_24` | 24-bit integer PCM | Higher quality, increased dynamic range |
| `PCM_32` | 32-bit integer PCM | Studio quality, larger files |
| `FLOAT` | 32-bit floating point | Highest precision, larger files |

### MP3 Bitrate Options

For MP3 output, UVR provides configurable bitrate settings through the `mp3_bit_set` parameter:

| Bitrate | Quality Level | Typical Use Case |
|---------|---------------|------------------|
| 128 kbps | Basic quality | Smaller file size, adequate for speech |
| 192 kbps | Medium quality | Balanced size/quality for casual listening |
| 256 kbps | High quality | Good quality music playback |
| 320 kbps | Very high quality | Near-transparent audio quality |

Sources: [UVR.py:372-375]().

## Implementation Details

### Core Classes and Methods

The audio format handling is primarily implemented through these core components:

1. **Separation Base Class (`SeperateAttributes`)**: Contains the base functionality for all separation models and includes audio saving capabilities.
   
2. **Write Audio Method**: The `write_audio` method defined in the `SeperateAttributes` class handles the saving of audio stems.

3. **Save Format Function**: The `save_format` function imported from the `separate` module handles the format conversion process.

### Key Implementation Aspects

The application uses:

- **SoundFile (sf)**: Used for writing WAV files with different subtype formats
- **Bit Depth Control**: Configurable bit depth for WAV files through the wav_type_set parameter
- **Normalization**: Optional audio normalization before saving
- **Cross-Platform Support**: Platform-specific implementations for macOS and other operating systems

The system first writes all audio to WAV format and then converts to the desired format if it's not WAV. This two-step approach ensures maximum compatibility and provides a common path for all output formats.

Sources: [separate.py:386-394](), [requirements.txt:1-43]().

## Audio Format Options in the UI

The user interface provides several options for controlling the output format:

```mermaid
graph TD
    subgraph "Format Selection UI Components"
        A["Save Format Dropdown"] --> |"Select"| B["WAV/FLAC/MP3"]
        C["WAV Type Dropdown"] --> |"Select"| D["PCM_16/PCM_24/PCM_32/FLOAT"]
        E["MP3 Bitrate Dropdown"] --> |"Select"| F["128/192/256/320 kbps"]
        G["Normalization Checkbox"] --> H["Enable/Disable Audio Normalization"]
    end
    
    subgraph "Internal Handling"
        B --> I["ModelData.save_format"]
        D --> J["ModelData.wav_type_set"]
        F --> K["ModelData.mp3_bit_set"]
        H --> L["ModelData.is_normalization"]
    end
    
    I & J & K & L --> M["write_audio() & save_format()"]
```

Sources: [UVR.py:332-337](), [UVR.py:372-375]().

## Format Conversion Technical Process

When converting between audio formats, UVR uses the following technical process:

1. **Initial WAV Write**: All processed audio is first written to WAV format using SoundFile
2. **Format Detection**: The system checks the requested output format
3. **Conversion Process**: If needed, the WAV file is converted to the desired format
4. **Cleanup**: Temporary WAV files are removed if the final format is different

For conversions from WAV to other formats, the application relies on specific libraries based on the format:

- **FLAC**: Uses SoundFile with FLAC subtype
- **MP3**: Uses platform-specific encoding libraries with the specified bitrate

Sources: [separate.py:386-394](), [UVR.py:47-51]().

## Cross-Platform Considerations

Audio format handling in UVR is designed to work across different operating systems:

- **Windows**: Uses standard libraries with Windows-specific path handling
- **macOS**: Uses PySoundFile instead of SoundFile for improved compatibility
- **Linux**: Uses standard libraries with Linux-specific path handling

These platform-specific adjustments ensure consistent audio format support regardless of the operating system.

Sources: [requirements.txt:39-40](), [UVR.py:98-123]().

---

# Page: Advanced Processing Options

# Advanced Processing Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UVR.py](UVR.py)
- [__version__.py](__version__.py)
- [demucs/filtering.py](demucs/filtering.py)
- [lib_v5/mdxnet.py](lib_v5/mdxnet.py)
- [lib_v5/mixer.ckpt](lib_v5/mixer.ckpt)
- [lib_v5/modules.py](lib_v5/modules.py)
- [lib_v5/spec_utils.py](lib_v5/spec_utils.py)
- [lib_v5/tfc_tdf_v3.py](lib_v5/tfc_tdf_v3.py)
- [requirements.txt](requirements.txt)
- [separate.py](separate.py)

</details>



This page covers additional audio processing capabilities that can be applied after the initial source separation to enhance your results. These options allow for further refinement, secondary processing, vocal splitting, and audio manipulation. For basic separation process information, see [Audio Processing Pipeline](#4).

## Overview of Advanced Processing Features

Ultimate Vocal Remover (UVR) provides several advanced processing options that can significantly improve separation quality or create specialized outputs. These features can be applied after the initial model separation or as part of a comprehensive processing chain.

```mermaid
flowchart TD
    A["Main Source Separation"]
    B["Secondary Model Processing"]
    C["Vocal Splitting"]
    D["Denoise/Deverb"]
    E["Pitch Shifting"]
    F["Post-Processing"]

    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    
    B --- B1["Secondary Model Selection"]
    B --- B2["Model Scaling"]
    
    C --- C1["Lead/Backing Vocal Split"]
    C --- C2["Voice Rebalancing"]
    
    D --- D1["Vocal Deverb"]
    D --- D2["Instrumental Denoise"]
    
    E --- E1["Semitone Shift"]
    E --- E2["Frequency Matching"]
    
    F --- F1["Artifacts Removal"]
    F --- F2["Normalization"]
```

Sources: [UVR.py:343-347](), [UVR.py:360-365](), [separate.py:345-370](), [separate.py:458-470](), [separate.py:412-426]()

## Secondary Model Processing

Secondary model processing allows for a "two-pass" separation approach, where the output from a primary model is enhanced by applying a secondary model. This can significantly improve separation quality by combining the strengths of different models.

### How Secondary Model Processing Works

```mermaid
sequenceDiagram
    participant Input as "Audio Input"
    participant PM as "Primary Model"
    participant SM as "Secondary Model"
    participant Output as "Final Output"
    
    Input->>PM: Process audio
    PM->>SM: Initial separation result
    SM->>SM: Process with different approach
    SM->>Output: Apply scaling and combine
    
    Note over SM,Output: Secondary model results are weighted<br/>and combined with primary results
```

The system combines the outputs of both models using a weighted average approach:

1. The primary model performs the initial separation
2. The secondary model processes the same audio
3. The results are combined by applying a scaling factor to the secondary model's output
4. The weighted results are combined to produce a final output with potentially better quality

### Configuration Options

To enable secondary model processing:

1. Check the "Enable Secondary Model" option in the processing settings panel
2. Select a compatible secondary model
3. Adjust the scaling factor (0.1-0.9) to control the influence of the secondary model

The scaling factor determines how much the secondary model's output contributes to the final result. A higher value gives more weight to the secondary model.

Sources: [UVR.py:127-129](), [UVR.py:574-592](), [separate.py:372-378](), [separate.py:507-525]()

## Vocal Splitting

Vocal splitting is a specialized process that further separates vocal stems into lead and backing vocals. This feature is particularly useful for karaoke applications, vocal isolation, or music remixing.

```mermaid
flowchart LR
    A["Vocal Stem"]
    B["Lead Vocal Model"]
    C["Lead Vocals"]
    D["Backing Vocals"]
    
    A --> B
    B --> C
    B --"Invert"--> D
    
    subgraph "Optional Processing"
        E["With-Lead Instrumental"]
        F["With-Backing Instrumental"]
    end
    
    C --- E
    D --- F
```

### Using Vocal Splitting

1. First perform a regular separation to obtain a vocal stem
2. Enable the vocal splitter option
3. Select a vocal splitting model (specialized models trained to separate lead and backing vocals)
4. Process the vocal stem

The vocal splitter will generate two new files:
- Lead vocals (main singer/vocalist)
- Backing vocals (background harmonies, choir parts)

### Optional Features

- **BV Rebalance**: Some models support backing vocal rebalancing to improve the separation of background vocals
- **Instrumental with Lead/Backing Vocals**: Option to create instrumental tracks that retain either lead or backing vocals
- **Save Both Vocals**: Save both lead and backing vocals as separate files

Sources: [UVR.py:602-617](), [separate.py:345-370](), [separate.py:395-407](), [separate.py:397-407]()

## Audio Enhancement Options

### Deverb Processing

Deverb processing removes reverb and echo effects from vocal tracks, creating a drier, cleaner sound. This is especially useful for vocals recorded in reverberant spaces or with heavy effects.

```mermaid
flowchart TD
    A["Vocal Track"]
    B["Deverb Model"]
    C["Deverbed Vocals"]
    D["Reverb Only"]
    
    A --> B
    B --> C
    B --> D
    
    style C fill:none
    style D fill:none
```

When deverb processing is enabled, the system will generate:
- A "deverbed" vocal track with minimal reverb
- A "reverb only" track containing just the removed reverberations

### Denoising

Denoising helps remove background noise, hiss, and artifacts from separated tracks. UVR provides two approaches to denoising:

1. **Model-based denoising**: Uses a specialized neural network model to remove noise
2. **Post-processing denoising**: Uses signal processing techniques to reduce artifacts

To enable denoising:
- For model-based denoising, select the "Denoise Model" option
- For post-processing denoising, select the "Denoise" option

Denoising is particularly effective for cleaning up instrumental stems after vocal removal or enhancing vocal clarity.

Sources: [UVR.py:343-347](), [UVR.py:347-352](), [separate.py:412-426](), [separate.py:617-623]()

## Pitch and Frequency Processing

### Semitone Shifting

UVR allows changing the pitch of processed audio by shifting it a specified number of semitones up or down. This can be useful for:

- Matching different key signatures
- Creating harmonies
- Special effects and creative purposes

The semitone shift is applied during the separation process using high-quality resampling algorithms to maintain audio quality.

### Frequency Matching

When pitch shifting is enabled, UVR can also match the frequency characteristics between pitched audio and the original, ensuring more natural-sounding results. This is particularly important when:

- Processing vocals that need to be combined with instrumental tracks
- Ensuring consistent frequency distribution in shifted audio

```mermaid
flowchart LR
    A["Audio Input"]
    B["Pitch Shifter"]
    C["Frequency Matcher"]
    D["Processed Output"]
    
    A --> B
    B --> C
    C --> D
    
    style B fill:none
    style C fill:none
```

Sources: [UVR.py:360-365](), [separate.py:458-470](), [spec_utils.py:715-723]()

## Post-Processing

Post-processing techniques refine the separated audio to reduce artifacts and improve overall quality. These are applied after the main separation process.

### Artifact Reduction

The post-processing algorithm analyzes the spectrum of separated audio and reduces inconsistencies, particularly in the following cases:

1. **Vocal bleed reduction**: Reduces vocal content that leaked into the instrumental track
2. **Instrumental bleed reduction**: Reduces instrumental content in the vocal track
3. **High-frequency artifact cleanup**: Smooths unnatural high-frequency content

The post-processing algorithm uses spectral masks to identify and reduce unwanted artifacts while preserving the desired audio content.

### Configuration Parameters

- **Post-processing threshold**: Controls the aggressiveness of the artifact reduction (higher values = more aggressive processing)
- **High-end processing**: Special processing for high-frequency content that improves clarity

```mermaid
flowchart TD
    A["Separated Audio"]
    B["Spectral Analysis"]
    C["Create Artifact Mask"]
    D["Apply Correction"]
    E["Final Output"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    
    style B fill:none
    style C fill:none
    style D fill:none
```

Sources: [UVR.py:265-266](), [UVR.py:276-276](), [spec_utils.py:143-197]()

## Ensemble Processing

Ensemble processing combines the outputs of multiple separation models to achieve superior results. This technique leverages the strengths of different model architectures to produce a more accurate separation.

### Ensemble Algorithms

UVR provides several algorithms for combining model outputs:

1. **Maximum Spectrogram (Max Spec)**: Takes the maximum value from each model's spectrogram at each time-frequency point
2. **Minimum Spectrogram (Min Spec)**: Takes the minimum value from each model's spectrogram
3. **Linear Ensemble**: Performs a weighted average of all model outputs
4. **Average**: Simple average of all model outputs

```mermaid
flowchart TD
    A["Audio Input"]
    
    subgraph "Model Processing"
        B["Model 1"]
        C["Model 2"]
        D["Model 3"]
    end
    
    E["Ensemble Algorithm"]
    F["Final Output"]
    
    A --> B
    A --> C
    A --> D
    
    B --> E
    C --> E
    D --> E
    
    E --> F
```

### Using Ensemble Processing

1. Select "Ensemble Mode" from the processing method dropdown
2. Select the models you wish to include in the ensemble
3. Choose the primary stem (what you want to extract)
4. Select an ensemble algorithm
5. Optionally enable "Save All Outputs" to save individual model results

For best results:
- Combine models with complementary strengths (e.g., a model that handles vocals well with one that excels at instrumentals)
- Experiment with different ensemble algorithms for your specific audio material

Sources: [UVR.py:748-807](), [spec_utils.py:526-591]()

## Implementation Details

### Processing Chain Sequence

The advanced processing options are applied in a specific sequence to ensure optimal results:

```mermaid
flowchart TD
    A["Audio Input"]
    B["Main Model Separation"]
    C["Secondary Model Processing"]
    D["Pitch/Frequency Processing"]
    E["Denoising/Deverb"]
    F["Post-Processing"]
    G["Vocal Splitting"]
    H["Final Output"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
```

This sequence ensures that each processing step builds upon the previous ones, with the more fundamental separation occurring before refinement steps.

### Advanced Algorithm Components

Many of the advanced processing features utilize specialized algorithms:

1. **Time-Frequency Convolutional Networks (TFC)**: Used in MDX-Net models for high-quality separation
2. **Spectral Masking**: Used in post-processing and artifact reduction
3. **Wiener Filtering**: Used in Demucs models and ensemble processing for optimal source combination
4. **Expectation-Maximization**: Used to refine source separation in iterative models

### Technical Limitations

When using advanced processing options, be aware of the following limitations:

- **Memory usage**: Multiple models and advanced processing require significant RAM
- **Processing time**: Complex chains of processing can be time-consuming
- **Artifact introduction**: In some cases, excessive processing can introduce new artifacts
- **Model compatibility**: Not all models support all advanced features

Sources: [lib_v5/tfc_tdf_v3.py:108-147](), [lib_v5/mdxnet.py:30-120](), [demucs/filtering.py:152-174](), [separate.py:68-179]()

## Integration with Main Processing Pipeline

The advanced processing options integrate with the main processing pipeline in UVR, allowing for flexible workflow creation:

```mermaid
flowchart TD
    A["User Interface"]
    B["Processing Configuration"]
    C["Model Selection"]
    D["Separation Core"]
    E["Advanced Processing"]
    F["Output Generation"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    
    subgraph "Advanced Processing Options"
        E1["Secondary Model"]
        E2["Vocal Splitting"]
        E3["Pitch Shifting"]
        E4["Post-Processing"]
        E5["Denoising/Deverb"]
    end
    
    E --> E1
    E --> E2
    E --> E3
    E --> E4
    E --> E5
```

This integration allows users to create complex processing chains tailored to specific audio material and desired outcomes.

Sources: [UVR.py:328-461](), [separate.py:68-117]()

---

# Page: Developer Documentation

# Developer Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UVR.py](UVR.py)
- [__version__.py](__version__.py)
- [demucs/apply.py](demucs/apply.py)
- [demucs/demucs.py](demucs/demucs.py)
- [demucs/filtering.py](demucs/filtering.py)
- [demucs/hdemucs.py](demucs/hdemucs.py)
- [demucs/htdemucs.py](demucs/htdemucs.py)
- [demucs/repo.py](demucs/repo.py)
- [demucs/spec.py](demucs/spec.py)
- [demucs/states.py](demucs/states.py)
- [lib_v5/mdxnet.py](lib_v5/mdxnet.py)
- [lib_v5/mixer.ckpt](lib_v5/mixer.ckpt)
- [lib_v5/modules.py](lib_v5/modules.py)
- [lib_v5/spec_utils.py](lib_v5/spec_utils.py)
- [lib_v5/tfc_tdf_v3.py](lib_v5/tfc_tdf_v3.py)
- [requirements.txt](requirements.txt)
- [separate.py](separate.py)

</details>



This document provides technical reference for developers working with the Ultimate Vocal Remover GUI (UVR) codebase. It outlines the system architecture, key components, and how they interact to perform audio source separation. For user documentation, see [Overview](#1) or [Quick Start Guide](#1.2).

## System Architecture Overview

Ultimate Vocal Remover GUI is a cross-platform application built with Python that provides an interface for separating vocals and instruments from audio using various deep learning models. The system is organized into several key components:

```mermaid
graph TD
    subgraph "Core Components"
        MainWindow["MainWindow - Main Application"]
        ModelData["ModelData - Model Parameter Management"]
        Ensembler["Ensembler - Multi-model Combining"]
        Separators["Separation Algorithms"]
    end
    
    subgraph "Audio Processing Pipeline"
        SepAttr["SeperateAttributes - Base Class"]
        SepVR["SeperateVR - VR Architecture"]
        SepMDX["SeperateMDX - MDX-Net"]
        SepMDXC["SeperateMDXC - MDX-Net C"]
        SepDemucs["SeperateDemucs - Demucs"]
    end
    
    subgraph "Supporting Services"
        SpecUtils["spec_utils - Signal Processing"]
        ModelLoader["Model Loading & Hashing"]
        AudioTools["Audio File Handling"]
    end
    
    MainWindow --> ModelData
    MainWindow --> Ensembler
    MainWindow --> Separators
    
    Separators --> SepAttr
    SepAttr --> SepVR
    SepAttr --> SepMDX
    SepAttr --> SepMDXC
    SepAttr --> SepDemucs
    
    SepVR & SepMDX & SepMDXC & SepDemucs --> SpecUtils
    SepVR & SepMDX & SepMDXC & SepDemucs --> ModelLoader
    MainWindow --> AudioTools
```

Sources: [UVR.py:6-50](), [separate.py:1-15](), [lib_v5/spec_utils.py:1-19]()

## Core Class Relationships

The codebase is structured around several key classes that handle different aspects of the application:

```mermaid
classDiagram
    class MainWindow {
        process_input_selections()
        update_inputPaths()
        process_determine_model()
        start_processing()
    }
    
    class ModelData {
        String model_name
        String process_method
        String model_path
        Bool model_status
        String primary_stem
        String secondary_stem
        get_model_hash()
        get_model_data()
    }
    
    class Ensembler {
        ensemble_outputs()
        ensemble_manual()
    }
    
    class SeperateAttributes {
        Dict process_data
        String audio_file
        String export_path
        process_secondary_stem()
        write_audio()
    }
    
    class SeperateMDX {
        seperate()
        demix()
        run_model()
    }
    
    class SeperateVR {
        seperate()
        inference()
    }
    
    class SeperateDemucs {
        seperate()
        run_model()
    }
    
    MainWindow --> ModelData : creates
    MainWindow --> Ensembler : creates
    ModelData --> SeperateAttributes : configures
    SeperateAttributes <|-- SeperateMDX
    SeperateAttributes <|-- SeperateVR
    SeperateAttributes <|-- SeperateDemucs
```

Sources: [UVR.py:328-614](), [separate.py:68-178](), [separate.py:179-626]()

## The ModelData Class

The `ModelData` class is responsible for loading and configuring separation models. It handles model selection, parameter initialization, and path resolution.

```mermaid
graph TD
    Init["ModelData.__init__\nInitialize parameters"] --> MP["Initialize model parameters\nbased on process_method"]
    MP --> VR["VR Architecture\nLoad model_hash and parameters"]
    MP --> MDX["MDX-Net\nLoad model_hash and parameters"]
    MP --> Demucs["Demucs\nInitialize model parameters"]
    
    VR --> Hash["get_model_hash()\nCompute MD5 hash of model file"]
    MDX --> Hash
    
    Hash --> Data["get_model_data()\nRetrieve model settings from JSON"]
    
    Data --> SecModel["Initialize secondary_model\nfor multi-stage processing"]
    
    SecModel --> VocSplit["Setup vocal_split_model\nif applicable"]
```

Sources: [UVR.py:328-607]()

Key attributes of `ModelData`:
- `model_name`: Name of the selected model
- `process_method`: Type of separation algorithm (VR, MDX, Demucs)
- `model_path`: Path to the model file
- `primary_stem`/`secondary_stem`: Target stems to extract
- `is_ensemble_mode`: Whether the model is part of an ensemble

The initialization process loads model-specific parameters based on the chosen architecture and initializes secondary model configurations when applicable.

## Audio Separation Pipeline

The audio separation process flows through several stages, from user interface to final output:

```mermaid
sequenceDiagram
    participant User
    participant GUI as MainWindow
    participant MD as ModelData
    participant Sep as Separation Classes
    participant Utils as spec_utils
    
    User->>GUI: Select input file
    User->>GUI: Choose process method
    User->>GUI: Select model & parameters
    User->>GUI: Click Start Processing
    
    GUI->>MD: Initialize ModelData with parameters
    GUI->>Sep: Create appropriate separator class
    
    Sep->>Sep: Initialize/load model
    
    loop For each audio chunk
        Sep->>Sep: Process audio segment
        Sep->>Utils: Apply signal processing
    end
    
    alt Secondary Model
        Sep->>Sep: Process with secondary model
        Sep->>Sep: Combine results
    end
    
    alt Ensembling
        Sep->>Sep: Process with multiple models
        Sep->>Utils: Combine model outputs
    end
    
    Sep->>GUI: Return separated audio
    GUI->>User: Save files and update UI
```

Sources: [UVR.py:100-190](), [separate.py:68-152](), [separate.py:290-320]()

## Separation Algorithm Classes

The codebase implements multiple separation algorithms through specialized classes:

### SeperateAttributes

This is the base class that implements common functionality for all separation algorithms:

- Audio file handling
- Device selection (CPU/GPU)
- Progress reporting
- File writing and normalization
- Post-processing hooks

Sources: [separate.py:68-178]()

### SeperateMDX and SeperateMDXC

These classes implement separation using MDX-Net and MDX-Net C models:

- MDX-Net uses TFC-TDF (Time-Frequency Convolutional Time-Delay Flow) architecture
- The MDX separation process uses spectral masking techniques
- Supports ONNX and checkpoint model formats
- Handles batch processing for memory efficiency

The core processing occurs in the `demix()` and `run_model()` methods.

Sources: [separate.py:472-624](), [lib_v5/tfc_tdf_v3.py:108-149]()

### SeperateVR

Implements the VR Architecture separation:

- Uses a spectrogram masking approach
- Converts audio to multi-band spectrograms
- Processes each band separately
- Includes options for post-processing and high-end bandwidth extension

Sources: [separate.py:625-799]()

### SeperateDemucs

Implements the Demucs separation algorithm:

- Supports multiple Demucs versions (v1-v4)
- Uses hybrid time-frequency domain processing
- Handles multi-source separation (vocals, bass, drums, other)
- Includes options for segment processing and overlap

Sources: [separate.py:800-954](), [demucs/apply.py:123-304](), [demucs/hdemucs.py:334-784]()

## Audio Processing Workflow

The overall audio processing workflow combines models, signal processing, and file handling:

```mermaid
flowchart LR
    A["Input Audio File"] --> B["Audio Decoding\n(librosa/audioread)"]
    B --> C{"Model Architecture"}
    
    C -->|VR| D["Spectrogram\nConversion"]
    D --> E["VR Model\nProcessing"]
    E --> F["Masking and\nInversion"]
    
    C -->|MDX-Net| G["MDX-Net\nProcessing"]
    G --> H["TFC-TDF\nBlocks"]
    
    C -->|Demucs| I["Demucs\nProcessing"]
    I --> J["Hybrid Time/Freq\nProcessing"]
    
    F & H & J --> K["Optional Secondary\nModel Processing"]
    K --> L["Optional\nEnsembling"]
    L --> M["Post-Processing\n(normalization, etc)"]
    M --> N["File Export\n(WAV/MP3/FLAC)"]
```

Sources: [UVR.py:100-190](), [separate.py:290-320](), [lib_v5/spec_utils.py:42-145]()

## Model Loading and Configuration

Models are loaded and configured through a combination of file operations and parameter initialization:

1. The model file is identified by name/path and loaded
2. The model's hash is computed for identification
3. Model-specific parameters are loaded from JSON files
4. The model is initialized with appropriate settings
5. Secondary models are configured if specified

```mermaid
graph TD
    A["Model Selection\nin UI"] --> B["ModelData class\ncreation"]
    
    B --> C["get_model_hash()\nCompute MD5 hash"]
    C --> D["Load parameter JSON\nfrom hash directory"]
    
    D -->|Success| E["Initialize model\nwith parameters"]
    D -->|Not found| F["Prompt user for\nparameter configuration"]
    F --> E
    
    E --> G["Secondary model\nsetup if activated"]
    
    G --> H["Create appropriate\nSeperate* class"]
    H --> I["Begin audio\nprocessing"]
```

Sources: [UVR.py:684-746](), [separate.py:68-178]()

## Ensembling System

The Ensembler class handles combining outputs from multiple models:

```mermaid
graph TD
    A["Ensemble mode\nselection"] --> B["Ensembler class\ncreation"]
    
    B --> C["Process audio with\nmultiple models"]
    C --> D{"Ensemble algorithm"}
    
    D -->|Max Spec| E["Maximum magnitude\ncombination"]
    D -->|Min Spec| F["Minimum magnitude\ncombination"]
    D -->|Linear| G["Weighted average\ncombination"]
    
    E & F & G --> H["Final source\ncombination"]
    H --> I["Save ensemble\noutput files"]
```

Sources: [UVR.py:748-803](), [lib_v5/spec_utils.py:545-591]()

Key features of the Ensembler:
- Supports different combination algorithms
- Provides weighted ensembling
- Handles multi-stem ensembling
- Manages temporary files and cleanup

## GPU Acceleration

The system supports GPU acceleration using either CUDA (for NVIDIA GPUs) or MPS (for Apple Silicon):

1. Device availability is detected on startup
2. The appropriate device is selected based on user settings
3. Models are moved to the selected device
4. Processing is performed on the device when possible

```python
# Device initialization from separate.py
if self.is_gpu_conversion >= 0:
    if mps_available:
        self.device, self.is_other_gpu = 'mps', True
    else:
        device_prefix = None
        if self.device_set != DEFAULT:
            device_prefix = CUDA_DEVICE
        if cuda_available:
            self.device = CUDA_DEVICE if not device_prefix else f'{device_prefix}:{self.device_set}'
            self.run_type = ['CUDAExecutionProvider']
```

Sources: [separate.py:180-194]()

## Adding New Models

To add a new model to the system:

1. Place the model file in the appropriate directory:
   - VR models: `models/VR_Models/`
   - MDX models: `models/MDX_Net_Models/`
   - Demucs models: `models/Demucs_Models/`

2. Create a model parameter JSON file in the model_data subdirectory with:
   - Primary stem information
   - Model-specific parameters
   - Architecture-specific settings

3. Update the model selection dropdown in the UI

4. If the model uses a new architecture, you may need to create a new separation class.

Sources: [UVR.py:684-746](), [separate.py:68-178]()

## Directory Structure

The main directories and files in the codebase:

- `UVR.py`: Main application entry point and UI
- `separate.py`: Core separation algorithms
- `lib_v5/`: Core libraries for audio processing
   - `spec_utils.py`: Signal processing utilities
   - `tfc_tdf_v3.py`: MDX-Net model implementation
   - `vr_network/`: VR architecture implementation
- `demucs/`: Demucs model implementation
   - `apply.py`: Demucs separation application
   - `hdemucs.py`: Hybrid Demucs implementation 
   - `htdemucs.py`: Hybrid Transformer Demucs
- `models/`: Model storage
   - `VR_Models/`: VR architecture models
   - `MDX_Net_Models/`: MDX-Net models
   - `Demucs_Models/`: Demucs models
- `gui_data/`: UI assets and configuration

Sources: [UVR.py:219-286]()

## Batch Processing

For batch processing multiple files:

1. Files are loaded into the input file queue
2. The application processes each file sequentially
3. Progress is reported through the UI
4. Completed files are saved to the output directory

Each file follows the processing workflow outlined above, with shared model initialization to improve performance.

Sources: [UVR.py:100-190]()

## Configuration Management

Configuration and constants are managed through:

- `constants.py`: Global constants and settings
- Command-line arguments (in future versions)
- User settings saved in `data.pkl`

The configuration includes:
- Model directories and paths
- UI constants and strings
- Default parameters
- File formats and settings

Sources: [UVR.py:218-269](), [gui_data/constants.py]()

## Error Handling

The system implements error handling through:

- Try/except blocks for critical operations
- Error logging to the console
- User-friendly error messages
- Graceful degradation when resources are unavailable

Error messages are displayed in the UI console and may trigger popup dialogs for critical errors.

Sources: [UVR.py:100-190](), [gui_data/error_handling.py]()

## Threading and Performance

The application uses threading to keep the UI responsive during processing:

- KThread is used for background processing
- Progress is reported back to the UI
- Processing can be canceled by the user
- Large files are processed in chunks to manage memory usage

Sources: [UVR.py:100-190](), [separate.py:290-320]()

## Development Guidelines

When extending the codebase:

1. Follow the existing class hierarchy and patterns
2. Implement new separation methods by extending `SeperateAttributes`
3. Add model parameters with appropriate documentation
4. Update UI elements to expose new features
5. Maintain backward compatibility with existing models

## Conclusion

The Ultimate Vocal Remover GUI codebase provides a flexible framework for audio source separation with multiple state-of-the-art algorithms. Its modular design allows for extending with new models and separation techniques. Understanding the core components and their interactions is key to successfully modifying or extending the system.

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UVR.py](UVR.py)
- [__version__.py](__version__.py)
- [demucs/apply.py](demucs/apply.py)
- [demucs/demucs.py](demucs/demucs.py)
- [demucs/filtering.py](demucs/filtering.py)
- [demucs/hdemucs.py](demucs/hdemucs.py)
- [demucs/htdemucs.py](demucs/htdemucs.py)
- [demucs/repo.py](demucs/repo.py)
- [demucs/spec.py](demucs/spec.py)
- [demucs/states.py](demucs/states.py)
- [lib_v5/mdxnet.py](lib_v5/mdxnet.py)
- [lib_v5/mixer.ckpt](lib_v5/mixer.ckpt)
- [lib_v5/modules.py](lib_v5/modules.py)
- [lib_v5/spec_utils.py](lib_v5/spec_utils.py)
- [lib_v5/tfc_tdf_v3.py](lib_v5/tfc_tdf_v3.py)
- [requirements.txt](requirements.txt)
- [separate.py](separate.py)

</details>



This document describes the technical architecture of the Ultimate Vocal Remover GUI (UVR), a cross-platform application for extracting vocals and instruments from audio files using various deep learning models. It covers the core components, their relationships, and how they work together to separate audio sources.

For information on installation, see [Installation](#1.1). For user interface details, see [User Interface](#2).

## Core Architecture Overview

UVR implements a layered architecture that separates the presentation layer (GUI) from the audio processing logic. This design enables support for multiple separation algorithms while maintaining a consistent user experience.

```mermaid
graph TD
    subgraph "User Interaction Layer"
        MainWindow["MainWindow Class"]
        ModelData["ModelData Class"]
        Ensembler["Ensembler Class"]
    end
    
    subgraph "Audio Processing Layer"
        SeperateAttributes["SeperateAttributes"]
        SeperateMDX["SeperateMDX"]
        SeperateVR["SeperateVR"]
        SeperateDemucs["SeperateDemucs"]
        SeperateMDXC["SeperateMDXC"]
    end
    
    subgraph "Model Implementations"
        VR["VR Architecture"]
        MDX["MDX-Net Models"]
        Demucs["Demucs Models"]
    end
    
    subgraph "Utility Layer"
        SpecUtils["spec_utils"]
        ConfigConstants["Constants & Config"]
    end
    
    MainWindow --> ModelData
    MainWindow --> Ensembler
    MainWindow --> SeperateAttributes
    
    ModelData --> SeperateAttributes
    
    SeperateAttributes --> SeperateMDX
    SeperateAttributes --> SeperateVR
    SeperateAttributes --> SeperateDemucs
    SeperateAttributes --> SeperateMDXC
    
    SeperateMDX --> MDX
    SeperateVR --> VR
    SeperateDemucs --> Demucs
    SeperateMDXC --> MDX
    
    SeperateMDX & SeperateVR & SeperateDemucs & SeperateMDXC --> SpecUtils
    
    MainWindow & ModelData --> ConfigConstants
```

Sources: [UVR.py:1-747](UVR.py:1-747), [separate.py:1-67](separate.py:1-67)

## Key Components and Their Roles

### Main Application (UVR.py)

The `UVR.py` file contains the main application entry point, GUI implementation, and core orchestration logic:

- **MainWindow**: The primary controller that handles user interactions and initiates processing
- **ModelData**: Manages model parameters, configuration, and metadata
- **Ensembler**: Combines multiple model outputs for improved separation results

```mermaid
classDiagram
    class MainWindow {
        +inputPaths: list
        +export_path_var: StringVar
        +ensemble_type_var: StringVar
        +create_widgets()
        +process_input_selections()
        +start_processing()
    }
    
    class ModelData {
        +model_name: str
        +process_method: str
        +model_status: bool
        +primary_stem: str
        +secondary_stem: str
        +get_model_hash()
        +get_model_data()
        +check_if_karaokee_model()
    }
    
    class Ensembler {
        +ensemble_folder_name: str
        +ensemble_primary_stem: str
        +ensemble_secondary_stem: str
        +ensemble_outputs()
        +ensemble_manual()
        +get_files_to_ensemble()
    }
    
    MainWindow -- ModelData: creates
    MainWindow -- Ensembler: uses
```

Sources: [UVR.py:328-747](UVR.py:328-747), [UVR.py:748-824](UVR.py:748-824)

### Audio Separation Core (separate.py)

The `separate.py` module contains the core logic for audio separation, with different implementations for each model architecture:

- **SeperateAttributes**: Base class with shared functionality for all separation methods
- **SeperateMDX**: Separation implementation using MDX-Net models
- **SeperateMDXC**: Separation implementation using MDX-Net C models
- **SeperateDemucs**: Separation implementation using Demucs models
- **SeperateVR**: Separation implementation using VR Architecture models

```mermaid
classDiagram
    class SeperateAttributes {
        +process_data: dict
        +model_path: str
        +model_name: str
        +primary_stem: str
        +secondary_stem: str
        +write_audio()
        +start_inference_console_write()
        +process_vocal_split_chain()
    }
    
    class SeperateMDX {
        +seperate()
        +demix()
        +run_model()
        +initialize_model_settings()
    }
    
    class SeperateVR {
        +seperate()
        +inference_vr()
    }
    
    class SeperateDemucs {
        +seperate()
        +demix()
    }
    
    class SeperateMDXC {
        +seperate()
        +demix()
    }
    
    SeperateAttributes <|-- SeperateMDX
    SeperateAttributes <|-- SeperateVR
    SeperateAttributes <|-- SeperateDemucs
    SeperateAttributes <|-- SeperateMDXC
```

Sources: [separate.py:68-167](separate.py:68-167), [separate.py:472-626](separate.py:472-626)

### Signal Processing Utilities (spec_utils.py)

The `spec_utils.py` module provides utilities for audio signal processing:

- **Spectrogram conversion**: Converting between time-domain and frequency-domain representations
- **Audio filtering**: Filtering audio signals in the frequency domain
- **Ensemble methods**: Combining multiple audio outputs

```mermaid
flowchart LR
    subgraph "Time Domain Operations"
        Wave["Audio Waveform"] 
        Normalize["normalize()"]
    end
    
    subgraph "Frequency Domain Operations"
        Spectrogram["Audio Spectrogram"]
        WaveToSpec["wave_to_spectrogram()"]
        SpecToWave["spectrogram_to_wave()"]
        CombineSpec["combine_spectrograms()"]
        Ensemble["ensembling()"]
    end
    
    Wave -->|"Convert to spectrogram"| WaveToSpec --> Spectrogram
    Spectrogram -->|"Convert to waveform"| SpecToWave --> Wave
    Spectrogram -->|"Combine multiple spectrograms"| CombineSpec
    Spectrogram -->|"Ensemble multiple spectrograms"| Ensemble
    Wave -->|"Normalize amplitude"| Normalize
```

Sources: [lib_v5/spec_utils.py:52-283](lib_v5/spec_utils.py:52-283)

## Model Architectures

UVR supports three primary model architectures for audio separation:

### VR Architecture

VR Architecture uses spectrogram masking with neural networks:

- Works in the frequency domain using spectrograms
- Applies neural network-generated masks to separate sources
- Supports high-end processing and post-processing options

### MDX-Net

MDX-Net models use TFC-TDF blocks (Time-Frequency Convolutional Time-Delay Flow):

- Combines time and frequency domain processing
- Implements a custom STFT layer for time-frequency conversion
- Utilizes convolutional neural networks with specialized blocks

```mermaid
classDiagram
    class STFT {
        +n_fft: int
        +hop_length: int
        +window: Tensor
        +__call__(x)
        +inverse(x)
    }
    
    class TFC_TDF_net {
        +config: dict
        +stft: STFT
        +first_conv: Conv2d
        +encoder_blocks: ModuleList
        +bottleneck_block: TFC_TDF
        +decoder_blocks: ModuleList
        +final_conv: Sequential
        +forward(x)
    }
    
    class ConvTDFNet {
        +dim_c: int
        +dim_f: int
        +dim_t: int
        +n_fft: int
        +hop_length: int
        +forward(x)
    }
    
    TFC_TDF_net --> STFT: uses
    ConvTDFNet --|> TFC_TDF_net: type of
```

Sources: [lib_v5/tfc_tdf_v3.py:5-251](lib_v5/tfc_tdf_v3.py:5-251), [lib_v5/mdxnet.py:8-133](lib_v5/mdxnet.py:8-133)

### Demucs

Demucs models use a hybrid approach combining time and frequency domain processing:

- **Demucs**: The original time-domain model using U-Net architecture
- **HDemucs**: Hybrid Demucs that combines time and frequency domain processing
- **HTDemucs**: Hybrid Transformer Demucs that adds transformer layers

```mermaid
classDiagram
    class Demucs {
        +sources: list[str]
        +audio_channels: int
        +samplerate: int
        +forward(x)
    }
    
    class HDemucs {
        +sources: list[str]
        +audio_channels: int
        +samplerate: int
        +encoder: ModuleList
        +decoder: ModuleList
        +tencoder: ModuleList
        +tdecoder: ModuleList
        +forward(x)
    }
    
    class HTDemucs {
        +sources: list[str]
        +audio_channels: int
        +samplerate: int
        +transformer: CrossTransformerEncoder
        +forward(x)
    }
    
    Demucs <|-- HDemucs: extends
    HDemucs <|-- HTDemucs: extends
```

Sources: [demucs/demucs.py:231-648](demucs/demucs.py:231-648), [demucs/hdemucs.py:334-775](demucs/hdemucs.py:334-775), [demucs/htdemucs.py:54-648](demucs/htdemucs.py:54-648)

## Application Workflow

The following sequence diagram illustrates the typical workflow for audio separation:

```mermaid
sequenceDiagram
    participant User
    participant GUI as MainWindow
    participant MData as ModelData
    participant SepCore as Separation Core
    participant Model as Neural Network Model
    
    User->>GUI: Select input file(s)
    User->>GUI: Select model/parameters
    User->>GUI: Click "Start Processing"
    
    GUI->>MData: Create ModelData with parameters
    GUI->>SepCore: Initialize separation with ModelData
    
    alt VR Architecture
        SepCore->>Model: Load VR model
        SepCore->>SepCore: Convert to spectrogram
        SepCore->>SepCore: Apply model to create mask
        SepCore->>SepCore: Apply mask and convert back
    else MDX-Net
        SepCore->>Model: Load MDX model
        SepCore->>SepCore: Apply STFT
        SepCore->>SepCore: Process with TFC-TDF network
        SepCore->>SepCore: Apply inverse STFT
    else Demucs
        SepCore->>Model: Load Demucs model
        SepCore->>SepCore: Apply model with shifts/overlap
    end
    
    SepCore->>SepCore: Apply post-processing if needed
    SepCore->>SepCore: Apply secondary model if enabled
    SepCore->>GUI: Return processed audio
    
    GUI->>User: Display completion
    GUI->>User: Save output files
```

Sources: [UVR.py:748-824](UVR.py:748-824), [separate.py:472-626](separate.py:472-626)

## Audio Processing Pipeline

The audio processing pipeline consists of the following stages:

1. **Input Preparation**: Loading and converting audio to the appropriate format
2. **Model Selection**: Determining which model to use based on user selection
3. **Audio Processing**: Applying the selected model to separate the audio
4. **Post-Processing**: Optionally applying additional processing or secondary models
5. **Output Generation**: Saving the separated stems in the selected format

```mermaid
flowchart LR
    Input["Input Audio"] --> Prep["Audio Preparation"]
    Prep --> ModelSelect["Model Selection"]
    ModelSelect --> Process["Audio Processing"]
    Process --> PostProc["Post-Processing"]
    PostProc --> Output["Output Generation"]
    
    subgraph "Model Selection"
        VR["VR Architecture"]
        MDX["MDX-Net"]
        MDXC["MDX-Net C"]
        Demucs["Demucs"]
        ModelSelect --> VR & MDX & MDXC & Demucs
    end
    
    subgraph "Post-Processing Options"
        Secondary["Secondary Model"]
        Ensemble["Ensemble Method"]
        VocalSplit["Vocal Split Chain"]
        PostProc --> Secondary & Ensemble & VocalSplit
    end
```

Sources: [separate.py:290-312](separate.py:290-312), [separate.py:472-505](separate.py:472-505)

## Model Management System

UVR implements a sophisticated model management system that handles model loading, configuration, and metadata:

1. **Model Hashing**: Each model file is hashed to create a unique identifier
2. **Parameter Storage**: Model parameters are stored in JSON files keyed by the hash
3. **Automatic Configuration**: The system automatically configures models based on their type and hash

```mermaid
flowchart TD
    ModelFile["Model File (.pth/.onnx)"] --> ModelHash["Generate Model Hash"]
    ModelHash --> LookupParams["Lookup Parameters"]
    
    subgraph "Parameter Sources"
        HashJSON["Hash JSON Files"]
        HardcodedParams["Hardcoded Parameters"]
        UserDefined["User-Defined Parameters"]
    end
    
    LookupParams --> HashJSON
    LookupParams --> HardcodedParams
    LookupParams --> UserDefined
    
    LookupParams --> ModelConfig["Model Configuration"]
    ModelConfig --> ModelInstance["Instantiate Model"]
    ModelInstance --> AudioProcessing["Audio Processing"]
```

Sources: [UVR.py:632-747](UVR.py:632-747)

## Cross-Platform Compatibility

UVR is designed to work across Windows, macOS, and Linux platforms, with platform-specific adaptations:

```python
if OPERATING_SYSTEM=="Darwin":  # macOS
    OPEN_FILE_func = lambda input_string:subprocess.Popen(["open", input_string])
    # Mac-specific configurations
elif OPERATING_SYSTEM=="Linux":
    OPEN_FILE_func = lambda input_string:subprocess.Popen(["xdg-open", input_string])
    # Linux-specific configurations
elif OPERATING_SYSTEM=="Windows":
    OPEN_FILE_func = lambda input_string:os.startfile(input_string)
    # Windows-specific configurations
```

Sources: [UVR.py:99-123](UVR.py:99-123)

## GPU Acceleration

The system supports GPU acceleration on CUDA-compatible devices and Apple's Metal Performance Shaders (MPS):

```mermaid
flowchart TD
    Device{Available Devices}
    Device -->|"CUDA Available"| CUDA["CUDA GPU Processing"]
    Device -->|"Apple MPS Available"| MPS["Metal Performance Shaders"]
    Device -->|"CPU Only"| CPU["CPU Processing"]
    
    CUDA & MPS & CPU --> ModelLoad["Load Model on Selected Device"]
    ModelLoad --> Processing["Audio Processing"]
```

Sources: [separate.py:42-44](separate.py:42-44), [separate.py:180-193](separate.py:180-193)

## Integration Layer

The `ModelData` class serves as the integration layer between the UI and audio processing components:

- Consolidates all model parameters and processing options
- Handles platform-specific configurations
- Manages model loading and preprocessing
- Determines which processing path to use

```mermaid
classDiagram
    class ModelData {
        +model_name: str
        +process_method: str
        +model_path: str
        +primary_stem: str
        +secondary_stem: str
        +model_status: bool
        +wav_type_set: str
        +save_format: str
        +is_secondary_model_activated: bool
        +get_model_hash()
        +get_model_data()
        +check_if_karaokee_model()
        +get_mdx_model_path()
        +get_demucs_model_data()
    }
    
    ModelData --> MainWindow: used by
    ModelData --> SeperateAttributes: passed to
```

Sources: [UVR.py:328-631](UVR.py:328-631)

## Key Implementation Details

### 1. Model Loading and Inference

The system dynamically loads models based on type:

- **VR Models**: Loaded using PyTorch and applied to spectrograms
- **MDX-Net Models**: Loaded either as ONNX models or PyTorch checkpoints
- **Demucs Models**: Loaded using custom loaders from the Demucs library

### 2. Audio Processing

Audio processing varies by model type but generally follows these steps:

1. Convert audio to the appropriate format (waveform or spectrogram)
2. Chunk the audio if necessary for memory efficiency
3. Apply the model to each chunk with appropriate overlap
4. Combine the results and apply post-processing

### 3. Ensemble Processing

For enhanced quality, UVR supports ensemble processing through the `Ensembler` class:

- Multiple models can be applied to the same audio
- Results are combined using various methods (min/max/average)
- Weights can be applied to prioritize certain models

Sources: [UVR.py:748-824](UVR.py:748-824)

## Conclusion

The Ultimate Vocal Remover GUI implements a modular, extensible architecture that separates the user interface from audio processing logic. This design allows it to support multiple model architectures while maintaining a consistent user experience. The system leverages PyTorch and other libraries to provide high-quality audio source separation with a user-friendly interface.

---

# Page: Model Configuration

# Model Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demucs/__init__.py](demucs/__init__.py)
- [demucs/__main__.py](demucs/__main__.py)
- [demucs/model.py](demucs/model.py)
- [demucs/model_v2.py](demucs/model_v2.py)
- [demucs/pretrained.py](demucs/pretrained.py)
- [demucs/tasnet.py](demucs/tasnet.py)
- [demucs/utils.py](demucs/utils.py)
- [lib_v5/vr_network/model_param_init.py](lib_v5/vr_network/model_param_init.py)
- [lib_v5/vr_network/modelparams/4band_v3_sn.json](lib_v5/vr_network/modelparams/4band_v3_sn.json)
- [lib_v5/vr_network/nets.py](lib_v5/vr_network/nets.py)
- [lib_v5/vr_network/nets_new.py](lib_v5/vr_network/nets_new.py)
- [models/Demucs_Models/model_data/model_name_mapper.json](models/Demucs_Models/model_data/model_name_mapper.json)

</details>



This page documents how models are configured in the Ultimate Vocal Remover GUI system. It covers model parameter structures, how to load models, and how to add new models to the system. For information about the specific model architectures and their internal workings, see [Audio Separation Models](#3).

## Model Architecture Overview

The UVR system supports three main types of separation models, each with different configuration approaches:

```mermaid
graph TD
    subgraph "Model Types"
        VR["VR Architecture Models"]
        MDX["MDX-Net Models"]
        Demucs["Demucs Models"]
    end

    subgraph "Configuration Methods"
        JSON["JSON Configuration Files"]
        ModelParams["Model Parameter Classes"]
        YAML["YAML Configuration Files"]
        THModels["TH Model Files"]
    end

    VR --> JSON
    VR --> ModelParams
    MDX --> THModels
    Demucs --> YAML
    Demucs --> THModels

    subgraph "Parameter Types"
        Architecture["Neural Network Architecture"]
        FFT["FFT Parameters"]
        Bands["Frequency Bands"]
        Channels["Audio Channels"]
        SpecialFeatures["Model-specific Features"]
    end

    JSON --> Architecture
    JSON --> FFT
    JSON --> Bands
    YAML --> Architecture
    YAML --> Channels
    YAML --> SpecialFeatures
    THModels --> Architecture
```

Sources: [lib_v5/vr_network/model_param_init.py:1-32](), [demucs/pretrained.py:94-112](), [demucs/model.py:59-104]()

## VR Architecture Model Configuration

VR Architecture models use JSON configuration files to define their parameters. These files specify the spectral processing parameters and neural network architecture.

### Parameter Structure

A typical VR model configuration JSON has the following structure:

```mermaid
graph TD
    subgraph "VR Model Configuration"
        NBins["n_bins: FFT size/2"]
        Bands["band: Frequency band configurations"]
        SampleRate["sr: Sample rate"]
        Filters["pre_filter_start/stop: Filter boundaries"]
    end

    subgraph "Band Configuration"
        Band["Band number"]
        SR["sr: Band sample rate"]
        HL["hl: Hop length"]
        NFFT["n_fft: FFT size"]
        Crop["crop_start/stop: Spectrogram crop"]
        Filters2["lpf/hpf settings: Filter parameters"]
        ResType["res_type: Resampling type"]
    end

    NBins --> ModelArch["Determines model architecture size"]
    Bands --> Band
    Band --> SR
    Band --> HL
    Band --> NFFT
    Band --> Crop
    Band --> Filters2
    Band --> ResType
```

Example configuration from `4band_v3_sn.json`:

```json
{
  "n_bins": 672,
  "unstable_bins": 8,
  "stable_bins": 530,
  "band": {
    "1": {
      "sr": 7350,
      "hl": 80,
      "n_fft": 640,
      "crop_start": 0,
      "crop_stop": 85,
      "lpf_start": 25,
      "lpf_stop": 53,
      "res_type": "polyphase"
    },
    // Additional bands...
  },
  "sr": 44100,
  "pre_filter_start": 668,
  "pre_filter_stop": 672
}
```

The `ModelParameters` class loads and parses these configuration files:

```python
class ModelParameters(object):
    def __init__(self, config_path=''):
        with open(config_path, 'r') as f:
            self.param = json.loads(f.read(), object_pairs_hook=int_keys)
                
        for k in ['mid_side', 'mid_side_b', 'mid_side_b2', 'stereo_w', 'stereo_n', 'reverse']:
            if not k in self.param:
                self.param[k] = False
                
        if N_BINS in self.param:
            self.param['bins'] = self.param[N_BINS]
```

The neural network architecture is determined based on the configuration parameters:

```python
def determine_model_capacity(n_fft_bins, nn_architecture):
    sp_model_arch = [31191, 33966, 129605]
    hp_model_arch = [123821, 123812]
    hp2_model_arch = [537238, 537227]
    
    # Select appropriate model capacity based on architecture ID
    if nn_architecture in sp_model_arch:
        model_capacity_data = [
            (2, 16),
            # More parameters...
        ]
    # Additional architecture types...
    
    cascaded = CascadedASPPNet
    model = cascaded(n_fft_bins, model_capacity_data, nn_architecture)
    
    return model
```

Sources: [lib_v5/vr_network/model_param_init.py:1-32](), [lib_v5/vr_network/nets.py:49-97](), [lib_v5/vr_network/modelparams/4band_v3_sn.json:1-55]()

## Demucs Model Configuration

Demucs models use two main configuration approaches: direct parameter initialization and YAML configuration files.

### Parameter Initialization

Demucs models can be initialized with explicit parameters:

```python
model = Demucs(
    sources=4,                  # Number of sources to separate
    audio_channels=2,           # Stereo or mono
    channels=64,                # First convolution channels
    depth=6,                    # Encoder/decoder layers
    rewrite=True,               # Add 1x1 convolution to encoder
    glu=True,                   # Use GLU instead of ReLU
    rescale=0.1,                # Rescale initial weights
    kernel_size=8,              # Kernel size for convolutions
    stride=4,                   # Stride for convolutions
    growth=2.0,                 # Channel growth factor
    lstm_layers=2,              # Number of LSTM layers
    context=3,                  # Context size for decoder
    samplerate=44100            # Sample rate of audio
)
```

### Pretrained Model Loading

Pretrained Demucs models are loaded using the `get_model` function:

```python
def get_model(name, repo=None):
    """Load a model by name from the remote AWS repo or local repo."""
    if name == 'demucs_unittest':
        return demucs_unittest()
    
    model_repo = None
    if repo is None:
        models = _parse_remote_files(REMOTE_ROOT / 'files.txt')
        model_repo = RemoteRepo(models)
        bag_repo = BagOnlyRepo(REMOTE_ROOT, model_repo)
    else:
        model_repo = LocalRepo(repo)
        bag_repo = BagOnlyRepo(repo, model_repo)
        
    any_repo = AnyModelRepo(model_repo, bag_repo)
    model = any_repo.get_model(name)
    model.eval()
    return model
```

### Model Name Mapping

The system uses a mapping file to provide user-friendly names for models:

```json
{
    "tasnet.th": "v1 | Tasnet",
    "demucs.th": "v1 | Demucs",
    "demucs48_hq-28a1282c.th": "v2 | Demucs48_hq",
    "mdx.yaml": "v3 | mdx",
    "htdemucs.yaml": "v4 | htdemucs",
    "htdemucs_ft.yaml": "v4 | htdemucs_ft"
}
```

Sources: [demucs/model.py:59-104](), [demucs/pretrained.py:63-82](), [models/Demucs_Models/model_data/model_name_mapper.json:1-34]()

## Model Loading Process

The model loading process differs by model type, but follows a general pattern:

```mermaid
flowchart TB
    subgraph "Model Loading Process"
        Start["User selects model"] --> CheckType["Determine model type"]
        CheckType --> VRType["VR Model"]
        CheckType --> DemucsType["Demucs Model"]
        CheckType --> MDXType["MDX-Net Model"]
        
        VRType --> LoadVRParams["Load JSON parameters"]
        LoadVRParams --> CreateVRNet["Create network architecture"]
        CreateVRNet --> LoadVRWeights["Load model weights"]
        
        DemucsType --> ParseYAML["Parse YAML config"]
        ParseYAML --> RemoteOrLocal["Check remote/local"]
        RemoteOrLocal --> DownloadIfNeeded["Download if needed"]
        DownloadIfNeeded --> LoadDemucsModel["Load model"]
        
        MDXType --> LoadMDXConfig["Load model configuration"]
        LoadMDXConfig --> CreateMDXNet["Create MDX network"]
        CreateMDXNet --> LoadMDXWeights["Load weights"]
        
        LoadVRWeights & LoadDemucsModel & LoadMDXWeights --> ReturnModel["Return model instance"]
    end
```

### Loading VR Models

```python
# Create model architecture based on FFT bins and architecture ID
model = determine_model_capacity(n_fft_bins, nn_architecture)

# Load model parameters from JSON file
model_params = ModelParameters(config_path)
```

### Loading Demucs Models

```python
# Using pretrained function
model = load_pretrained("demucs")  # or other model name

# Or from file
model = get_model("mdx_extra_q", repo=repo_path)
```

### Model State Management

Models can be saved and loaded using state dictionaries:

```python
# Save model state
def get_state(model, quantizer):
    if quantizer is None:
        state = {k: p.data.to('cpu') for k, p in model.state_dict().items()}
    else:
        state = quantizer.get_quantized_state()
        buf = io.BytesIO()
        th.save(state, buf)
        state = {'compressed': zlib.compress(buf.getvalue())}
    return state

# Load model state
def set_state(model, quantizer, state):
    if quantizer is None:
        model.load_state_dict(state)
    else:
        buf = io.BytesIO(zlib.decompress(state["compressed"]))
        state = th.load(buf, "cpu")
        quantizer.restore_quantized_state(state)
    return state
```

Sources: [demucs/utils.py:398-445](), [demucs/pretrained.py:115-131](), [lib_v5/vr_network/nets.py:49-97]()

## Adding New Models

To add new models to the UVR system, follow these steps based on the model type:

### Adding a VR Architecture Model

1. Create a JSON configuration file with the appropriate parameters
2. Place it in the `lib_v5/vr_network/modelparams` directory
3. The model architecture will be determined automatically based on the parameters

### Adding a Demucs Model

1. Place the model file (`.th` or `.yaml`) in the appropriate model directory
2. Update the `model_name_mapper.json` file to include the new model
3. For YAML models, ensure the YAML file has the required configuration parameters

### Model Versioning

The system supports multiple versions of models, as seen in the model name mapper:

```json
{
    "tasnet.th": "v1 | Tasnet",
    "demucs-e07c671f.th": "v2 | Demucs",
    "mdx.yaml": "v3 | mdx",
    "htdemucs.yaml": "v4 | htdemucs"
}
```

The version prefix (v1, v2, etc.) indicates the model architecture version, which determines how the model is loaded and processed.

Sources: [models/Demucs_Models/model_data/model_name_mapper.json:1-34](), [demucs/pretrained.py:94-112]()

## Model Application

When applying models to audio, the system uses different approaches based on model type:

```mermaid
flowchart TB
    subgraph "Model Application Process"
        Input["Input Audio"]
        
        subgraph "Preprocessing"
            VRPreproc["VR: Convert to spectrogram"]
            DemucsPreproc["Demucs: Apply initial processing"]
            MDXPreproc["MDX: Prepare input chunks"]
        end
        
        subgraph "Model Application"
            VRApply["Apply VR model to create mask"]
            DemucsApply["Process with Demucs model"]
            MDXApply["Process with MDX model"]
        end
        
        subgraph "Postprocessing"
            VRPost["Apply mask & convert back to waveform"]
            DemucsPost["Format Demucs output"]
            MDXPost["Format MDX output"]
        end
        
        Input --> ModelType{"Model Type?"}
        ModelType --> VRPreproc
        ModelType --> DemucsPreproc
        ModelType --> MDXPreproc
        
        VRPreproc --> VRApply
        DemucsPreproc --> DemucsApply
        MDXPreproc --> MDXApply
        
        VRApply --> VRPost
        DemucsApply --> DemucsPost
        MDXApply --> MDXPost
        
        VRPost & DemucsPost & MDXPost --> Output["Separated Audio"]
    end
```

### Demucs Model Application

```python
def apply_model_v2(model, mix, shifts=None, split=False,
               overlap=0.25, transition_power=1., progress=False, set_progress_bar=None):
    """
    Apply model to a given mixture.
    
    Args:
        shifts: for time-equivariance improvement
        split: split input into segments
        overlap: overlap between segments
        transition_power: sharpness of transitions
        progress: show progress bar
    """
    # Implementation details...
```

Sources: [demucs/utils.py:292-369]()

## Performance Considerations

When configuring models, consider these performance tradeoffs:

1. **Model Size vs. Quality**: Larger models (higher channel counts, more layers) generally produce better separation but require more memory and processing time.

2. **GPU Memory Usage**: 
   - Demucs models with `split=True` use less peak memory but take longer to process
   - VR models with smaller FFT sizes use less memory

3. **Processing Speed**: 
   - Models with fewer parameters process faster
   - Increasing `shifts` parameter improves quality but multiplies processing time

4. **Audio Quality Factors**:
   - Sample rate affects high-frequency reproduction
   - FFT size affects frequency resolution
   - Hop length affects time resolution

Sources: [demucs/utils.py:292-369](), [demucs/model.py:167-194]()

## Model Quantization

The system supports model quantization to reduce model size:

```python
def get_quantizer(model, args, optimizer=None):
    quantizer = None
    if args.diffq:
        quantizer = DiffQuantizer(
            model, min_size=args.q_min_size, group_size=8)
        if optimizer is not None:
            quantizer.setup_optimizer(optimizer)
    elif args.qat:
        quantizer = UniformQuantizer(
                model, bits=args.qat, min_size=args.q_min_size)
    return quantizer
```

Models with `_q` in their name are quantized versions that use less memory but may have slightly lower quality.

Sources: [demucs/utils.py:385-395](), [models/Demucs_Models/model_data/model_name_mapper.json:19-23]()