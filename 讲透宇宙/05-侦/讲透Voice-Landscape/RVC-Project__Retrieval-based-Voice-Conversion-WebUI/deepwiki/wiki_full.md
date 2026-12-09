# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/en/README.en.md](docs/en/README.en.md)
- [docs/fr/README.fr.md](docs/fr/README.fr.md)
- [docs/jp/README.ja.md](docs/jp/README.ja.md)
- [docs/kr/Changelog_KO.md](docs/kr/Changelog_KO.md)
- [docs/kr/README.ko.han.md](docs/kr/README.ko.han.md)
- [docs/kr/README.ko.md](docs/kr/README.ko.md)
- [docs/pt/README.pt.md](docs/pt/README.pt.md)
- [docs/tr/README.tr.md](docs/tr/README.tr.md)
- [infer-web.py](infer-web.py)

</details>



This document provides a comprehensive overview of the Retrieval-based Voice Conversion WebUI (RVC), an open-source framework for converting the voice characteristics of one speaker to another while preserving speech content. This page explains the system's purpose, architecture, key components, and workflows.

For detailed installation instructions, see [Installation and Setup](#1.1). For hardware requirements, see [System Requirements](#1.2).

## Purpose and Key Features

RVC is designed to provide a user-friendly interface for voice conversion tasks, with the following key capabilities:

- **Retrieval-based approach**: Uses top1 retrieval to replace input source features with training set features to eliminate tone leakage
- **Efficient training**: Works effectively even on lower-end GPUs
- **Low data requirements**: Can be trained with relatively small datasets (≥10 minutes of low-noise speech recommended)
- **Model fusion**: Supports changing voice timbres by merging different models
- **Audio processing**: Includes UVR5 for vocal and instrumental separation
- **Advanced pitch extraction**: Incorporates multiple algorithms including RMVPE (Robust Maximum Value Pitch Extractor)
- **Cross-platform support**: Compatible with NVIDIA, AMD, and Intel graphics cards

Sources: [README.md:46-55](), [docs/en/README.en.md:50-59]()

## System Architecture

The following diagram illustrates the high-level architecture of the Retrieval-based Voice Conversion WebUI system:

```mermaid
flowchart TD
    User[User] --- WebUI["WebUI Interface (infer-web.py)"]
    User --- RealTimeGUI["Real-time GUI (gui_v1.py)"]
    
    WebUI --> Training["Training Pipeline"]
    WebUI --> Inference["Inference Pipeline"]
    WebUI --> UVR5["UVR5 Audio Source Separation"]
    WebUI --> ModelMgmt["Model Management"]

    RealTimeGUI --> RealtimeInference["Real-time Voice Conversion"]
    
    subgraph "Core Components"
        VCModule["VC Module (infer.modules.vc.modules)"]
        HubertModel["HuBERT Feature Extraction"]
        F0Extraction["F0/Pitch Extraction (pm/harvest/crepe/rmvpe)"]
        SynthModel["Neural Synthesizer"]
        IndexRetrieval["Feature Retrieval via FAISS Index"]
    end
    
    Training --> FeatureExtraction["Feature Extraction"]
    Training --> ModelTraining["Model Training"]
    Training --> IndexTraining["Index Training (FAISS)"]
    
    Inference --> VCModule
    RealtimeInference --> VCModule
    
    VCModule --> HubertModel
    VCModule --> F0Extraction
    VCModule --> SynthModel
    VCModule --> IndexRetrieval
    
    UVR5 --> MDXNetDereverb["MDXNet Dereverberation"]
    UVR5 --> AudioPre["Vocal/Instrument Separation"]
    
    ModelMgmt --> CkptMerge["Model Fusion"]
    ModelMgmt --> OnnxExport["ONNX Export"]
```

The system provides two user interfaces:
1. **Web interface** (`infer-web.py`): For voice conversion, training, model management, and audio processing
2. **Real-time GUI** (`gui_v1.py`): For low-latency real-time voice conversion

At its core, the system is built around the Voice Conversion (VC) module which orchestrates the conversion process by integrating feature extraction, pitch analysis, and neural synthesis.

Sources: [infer-web.py:1-54](), [infer-web.py:804-816]()

## Voice Conversion Process

The following diagram shows the voice conversion workflow, highlighting the data flow from input audio to converted output:

```mermaid
flowchart LR
    Input["Input Audio"] --> AudioProcessing["Audio Processing"]
    AudioProcessing --> HubertFeatures["HuBERT Feature Extraction"]
    Input --> F0Extraction["F0/Pitch Extraction"]
    
    F0Extraction --> PitchMethod{"F0 Method Selection"}
    PitchMethod -->|"pm"| Parselmouth["Parselmouth Algorithm"]
    PitchMethod -->|"harvest"| Harvest["PyWorld Harvest"]
    PitchMethod -->|"crepe"| Crepe["TorchCrepe"]
    PitchMethod -->|"rmvpe"| RMVPE["RMVPE Model"]
    
    Parselmouth & Harvest & Crepe & RMVPE --> F0Curve["F0/Pitch Curve"]
    
    HubertFeatures --> FeatureRetrieval["Feature Retrieval"]
    FeatureRetrieval --> FAISSIndex["FAISS Index Search (index_rate parameter)"]
    FAISSIndex --> RetrievedFeatures["Retrieved Features"]
    
    F0Curve --> PitchShift["Pitch Shifting (vc_transform parameter)"]
    PitchShift --> ModifiedF0["Modified F0"]
    
    RetrievedFeatures --> NeuralVocoder["Neural Vocoder"]
    ModifiedF0 --> NeuralVocoder
    
    NeuralVocoder --> ConvertedAudio["Converted Audio"]
    ConvertedAudio --> PostProcessing["Post-processing (rms_mix_rate, protect)"]
    PostProcessing --> FinalOutput["Final Output"]
```

The conversion process involves several key steps:
1. **Feature extraction**: Converting input audio to HuBERT features
2. **Pitch analysis**: Extracting and optionally shifting the fundamental frequency (F0)
3. **Feature retrieval**: Using the FAISS index to retrieve similar features from the training set
4. **Neural synthesis**: Generating the output audio with the target voice characteristics

The process is controlled by various parameters in the UI, including:
- `index_rate`: Controls how much of the retrieved features are used (0-1)
- `vc_transform`: Pitch shifting in semitones
- `f0method`: Pitch extraction algorithm (pm, harvest, crepe, rmvpe)
- `protect`: Protects consonants and breathing sounds (0-0.5)
- `rms_mix_rate`: Controls the mixing of input/output volume envelopes (0-1)

Sources: [infer-web.py:840-926](), [infer-web.py:948-967]()

## Training Pipeline

The training pipeline prepares data, extracts features, and trains models for voice conversion:

```mermaid
flowchart TD
    RawAudio["Raw Audio Data"] --> DataPreprocessing["Data Preprocessing"]
    DataPreprocessing --> AudioSlicing["Audio Slicing & Normalization"]
    AudioSlicing --> Resampling["Resampling (32k/40k/48k)"]
    
    Resampling --> FeatureExtraction["Feature Extraction"]
    FeatureExtraction --> HubertFeatures["HuBERT Features"]
    FeatureExtraction --> F0Extraction["F0 Extraction"]
    
    F0Extraction --> F0Method{"F0 Method Selection"}
    F0Method -->|"harvest"| I1["Harvest"]
    F0Method -->|"pm"| I2["Parselmouth"]
    F0Method -->|"crepe"| I3["Crepe"]
    F0Method -->|"rmvpe"| I4["RMVPE"]
    
    I1 & I2 & I3 & I4 --> F0Features["F0 Features"]
    
    HubertFeatures --> ModelTraining["Model Training"]
    F0Features --> ModelTraining
    
    ModelTraining --> Generator["Generator Network"]
    ModelTraining --> Discriminator["Discriminator Network"]
    
    Generator & Discriminator --> TrainedModel["Trained Model Checkpoint (.pth)"]
    
    HubertFeatures --> IndexTraining["Index Training"]
    IndexTraining --> FAISSIndex["FAISS Index (.index)"]
    
    TrainedModel --> ExtractSmallModel["Extract Small Model"]
    ExtractSmallModel --> DeployableModel["Deployable Model"]
```

The training process consists of these major steps:
1. **Data preprocessing**: Preparing audio data through slicing, normalization, and resampling
2. **Feature extraction**: Extracting HuBERT features and F0 information
3. **Model training**: Training the generator and discriminator networks
4. **Index training**: Creating a FAISS index for feature retrieval
5. **Model extraction**: Creating smaller deployable models from the trained checkpoints

The WebUI provides a one-click training option that automates the entire training pipeline from data preprocessing to index creation.

Sources: [infer-web.py:218-254](), [infer-web.py:449-615](), [infer-web.py:714-778]()

## Hardware and Device Support

RVC supports multiple hardware platforms through different acceleration backends:

```mermaid
flowchart TD
    VCSystem["Retrieval-based Voice Conversion System"] --> HardwarePlatform{"Hardware Platform"}
    
    HardwarePlatform -->|"NVIDIA GPU"| CUDA["CUDA Acceleration"]
    HardwarePlatform -->|"AMD GPU"| AMDGPU["ROCm or DirectML"]
    HardwarePlatform -->|"Intel GPU"| IntelGPU["DirectML or IPEX"]
    HardwarePlatform -->|"CPU only"| CPU["CPU Fallback"]
    
    CUDA & AMDGPU & IntelGPU & CPU --> Functionality{"Functionality"}
    
    Functionality -->|"Training"| TrainingCapability["Full Training Support"]
    Functionality -->|"Inference"| InferenceCapability["Full Inference Support"]
    Functionality -->|"Real-time VC"| RealtimeCapability["Low-latency Voice Conversion"]
    
    CUDA --> TrainingCapability & InferenceCapability & RealtimeCapability
    AMDGPU --> TrainingCapability & InferenceCapability
    AMDGPU -.->|"Limited"| RealtimeCapability
    IntelGPU --> TrainingCapability & InferenceCapability
    IntelGPU -.->|"Limited"| RealtimeCapability
    CPU --> TrainingCapability & InferenceCapability
    CPU -.->|"Very Limited"| RealtimeCapability
```

The system detects available hardware and configures itself accordingly:
- **NVIDIA GPUs**: Full support via CUDA
- **AMD GPUs**: Support via ROCm (Linux) or DirectML (Windows)
- **Intel GPUs**: Support via DirectML or IPEX
- **CPU-only**: Fallback support with reduced performance

Different requirement files are provided for different hardware configurations:
- `requirements.txt`: For NVIDIA GPUs
- `requirements-dml.txt`: For AMD/Intel GPUs on Windows (DirectML)
- `requirements-amd.txt`: For AMD GPUs on Linux (ROCm)
- `requirements-ipex.txt`: For Intel Arc GPUs on Linux (IPEX)

Sources: [infer-web.py:57-120](), [README.md:59-98]()

## Key Components and Technologies

The table below summarizes the main components of the RVC system:

| Component | Description | Implementation |
|-----------|-------------|----------------|
| **Web Interface** | Primary user interface for all functions | Gradio-based UI in `infer-web.py` |
| **Real-time GUI** | Low-latency interface for real-time conversion | PySimpleGUI-based UI in `gui_v1.py` |
| **HuBERT Encoder** | Extracts semantic features from audio | Facebook's HuBERT model |
| **F0 Extractors** | Various algorithms for pitch extraction | RMVPE, Crepe, Parselmouth, Harvest |
| **Feature Retrieval** | Matches input features to training features | FAISS high-dimensional similarity search |
| **Neural Vocoder** | Synthesizes audio from features and F0 | Based on VITS and HIFI-GAN architectures |
| **UVR5** | Audio source separation | Separates vocals from instruments |
| **Model Management** | Tools for model fusion and export | `process_ckpt.py` functions |
| **Audio Processing** | Audio loading and format conversion | Uses librosa, soundfile, and FFmpeg |

The system consists of three main functional areas:
1. **Training**: Data preparation, feature extraction, model training, index creation
2. **Inference**: Voice conversion processing for pre-recorded audio
3. **Real-time**: Low-latency voice conversion for live applications

Sources: [infer-web.py:8-32](), [README.md:198-209]()

## Internationalization Support

RVC includes comprehensive internationalization (i18n) support managed by the `I18nAuto` class:

```mermaid
flowchart TD
    Config["Config"] --> I18nAuto["I18nAuto Class"]
    I18nAuto --> LanguageDetection["Language Detection"]
    LanguageDetection --> SystemLocale["System Locale"]
    
    I18nAuto --> TranslationStorage["Translation Storage"]
    TranslationStorage --> EnglishDefault["English (Default)"]
    TranslationStorage --> ChineseSimplified["Chinese Simplified"]
    TranslationStorage --> Japanese["Japanese"]
    TranslationStorage --> Korean["Korean"]
    TranslationStorage --> OtherLanguages["Other Languages..."]
    
    I18nAuto --> UIElements["UI Text Elements"]
    UIElements --> ButtonLabels["Button Labels"]
    UIElements --> FormLabels["Form Labels"]
    UIElements --> Notifications["Notifications"]
    UIElements --> Messages["Messages"]
```

The system automatically detects the user's language based on system locale and displays the interface in the appropriate language. English is used as the fallback when a translation is not available.

Sources: [infer-web.py:16](), [infer-web.py:65-66]()

## Conclusion

The Retrieval-based Voice Conversion WebUI is a comprehensive framework for voice conversion that combines advanced machine learning techniques with a user-friendly interface. Its modular architecture enables flexible deployment across different hardware platforms, and the retrieval-based approach provides high-quality voice conversion with minimal data requirements.

The system continues to evolve with ongoing improvements to the core algorithms, interface usability, and hardware support. For more detailed information on specific components or functionalities, please refer to the other sections of this wiki.

Sources: [README.md:21-26](), [docs/en/README.en.md:44-48]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/en/README.en.md](docs/en/README.en.md)
- [docs/fr/README.fr.md](docs/fr/README.fr.md)
- [docs/jp/README.ja.md](docs/jp/README.ja.md)
- [docs/kr/Changelog_KO.md](docs/kr/Changelog_KO.md)
- [docs/kr/README.ko.han.md](docs/kr/README.ko.han.md)
- [docs/kr/README.ko.md](docs/kr/README.ko.md)
- [docs/pt/README.pt.md](docs/pt/README.pt.md)
- [docs/tr/README.tr.md](docs/tr/README.tr.md)
- [infer/lib/uvr5_pack/lib_v5/spec_utils.py](infer/lib/uvr5_pack/lib_v5/spec_utils.py)
- [requirements-amd.txt](requirements-amd.txt)
- [requirements-dml.txt](requirements-dml.txt)
- [requirements-ipex.txt](requirements-ipex.txt)
- [requirements-py311.txt](requirements-py311.txt)
- [requirements-win-for-realtime_vc_gui-dml.txt](requirements-win-for-realtime_vc_gui-dml.txt)
- [requirements-win-for-realtime_vc_gui.txt](requirements-win-for-realtime_vc_gui.txt)
- [requirements.txt](requirements.txt)
- [run.sh](run.sh)
- [tools/dlmodels.bat](tools/dlmodels.bat)
- [tools/dlmodels.sh](tools/dlmodels.sh)
- [venv.sh](venv.sh)

</details>



This page provides detailed instructions for installing and configuring the Retrieval-based Voice Conversion WebUI across different operating systems and hardware configurations. For information about hardware requirements, see [System Requirements](#1.2).

## Overview

The installation process involves three main steps:

1. Setting up the Python environment and dependencies
2. Downloading pre-trained models
3. Installing additional requirements like FFmpeg

```mermaid
flowchart TD
    A["Install Python Environment"] --> B["Install Dependencies"]
    B --> C["Download Pre-trained Models"]
    C --> D["Install Additional Requirements"]
    D --> E["Launch WebUI"]
    
    subgraph "Hardware-specific Installations"
        F["NVIDIA GPU\n(CUDA)"]
        G["AMD GPU\n(ROCm/DirectML)"]
        H["Intel GPU\n(IPEX/DirectML)"]
        I["CPU Only"]
    end
    
    B --> F & G & H & I
```

Sources: [README.md:59-61]()+[docs/en/README.en.md:60-62]()

## Platform Installation Guides

### Common Installation Steps

The following steps are applicable across all platforms:

1. Ensure you have Python 3.8 or higher installed
2. Clone or download the repository
3. Choose one of the installation methods below

#### Installation Methods Comparison

| Method | Advantages | Recommended For |
|--------|------------|-----------------|
| pip | Simple, direct | Most users, beginners |
| poetry | Better dependency management | Advanced users, developers |
| One-click package | No manual setup needed | Windows/macOS users |

Sources: [README.md:62-82]()+[docs/en/README.en.md:63-102]()

### Windows Installation

```mermaid
flowchart TD
    A["Download Repository"] --> B["Install Python 3.8+"]
    B --> C{"Choose Installation Method"}
    C -->|"Simple installation"| D["Run pip install with appropriate requirements file"]
    C -->|"Pre-packaged"| E["Download and extract RVC-beta.7z\nRun go-web.bat"]
    C -->|"Advanced management"| F["Install Poetry\nRun poetry commands"]
    
    D -->|"NVIDIA GPU"| G["pip install -r requirements.txt"]
    D -->|"AMD/Intel GPU"| H["pip install -r requirements-dml.txt"]
    
    G & H & E & F --> I["Download Pre-trained Models"]
    I --> J["Install FFmpeg"]
    J --> K["Run WebUI\n(python infer-web.py)"]
```

#### Option 1: Direct pip installation

1. Install PyTorch and core dependencies:
   ```bash
   pip install torch torchvision torchaudio
   ```

2. For Windows with NVIDIA Ampere architecture (RTX30xx):
   ```bash
   pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu117
   ```

3. Install other dependencies based on your GPU:
   - NVIDIA GPU:
     ```bash
     pip install -r requirements.txt
     ```
   - AMD/Intel GPU:
     ```bash
     pip install -r requirements-dml.txt
     ```

4. Download and place FFmpeg executables in the root directory:
   - [ffmpeg.exe](https://huggingface.co/lj1995/VoiceConversionWebUI/blob/main/ffmpeg.exe)
   - [ffprobe.exe](https://huggingface.co/lj1995/VoiceConversionWebUI/blob/main/ffprobe.exe)

#### Option 2: Using the one-click package

1. Download and extract `RVC-beta.7z`
2. Double-click `go-web.bat` to start the WebUI

Sources: [README.md:83-185]()+[docs/en/README.en.md:186-192]()

### Linux Installation

```mermaid
flowchart TD
    A["Install Python 3.8+"] --> B["Clone Repository"]
    B --> C{"Choose Installation Method"}
    C -->|"Simple installation"| D["Run pip install with appropriate requirements file"]
    C -->|"Advanced management"| E["Install Poetry\nRun poetry commands"]
    
    D -->|"NVIDIA GPU"| F["pip install -r requirements.txt"]
    D -->|"AMD GPU (ROCm)"| G["pip install -r requirements-amd.txt"]
    D -->|"Intel GPU (IPEX)"| H["pip install -r requirements-ipex.txt"]
    
    F & G & H & E --> I["Install FFmpeg\n(apt/yum/pacman)"]
    
    G --> J["Configure ROCm\n(AMD GPU only)"]
    H --> K["Set up oneAPI environment\n(Intel GPU only)"]
    
    I & J & K --> L["Download Pre-trained Models"]
    L --> M["Run WebUI\n(python infer-web.py)"]
```

#### Option 1: Direct pip installation

1. Install PyTorch and core dependencies:
   ```bash
   pip install torch torchvision torchaudio
   ```

2. For Linux with AMD GPUs:
   ```bash
   pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/rocm5.4.2
   ```

3. Install other dependencies based on your GPU:
   - NVIDIA GPU:
     ```bash
     pip install -r requirements.txt
     ```
   - AMD GPU with ROCm (Linux only):
     ```bash
     pip install -r requirements-amd.txt
     ```
   - Intel GPU with IPEX (Linux only):
     ```bash
     pip install -r requirements-ipex.txt
     ```

4. Install FFmpeg:
   ```bash
   sudo apt install ffmpeg   # For Ubuntu/Debian
   # OR
   sudo yum install ffmpeg   # For CentOS/RHEL
   # OR
   sudo pacman -S ffmpeg     # For Arch Linux
   ```

#### AMD GPU ROCm Setup (Linux only)

For AMD GPU users who want to use ROCm acceleration:

1. Install ROCm drivers as described in the [ROCm documentation](https://rocm.docs.amd.com/en/latest/deploy/linux/os-native/install.html)

2. For Arch Linux:
   ```bash
   pacman -S rocm-hip-sdk rocm-opencl-sdk
   ```

3. Set environment variables (e.g., for RX6700XT):
   ```bash
   export ROCM_PATH=/opt/rocm
   export HSA_OVERRIDE_GFX_VERSION=10.3.0
   ```

4. Ensure user is in the correct groups:
   ```bash
   sudo usermod -aG render $USERNAME
   sudo usermod -aG video $USERNAME
   ```

#### Intel GPU IPEX Setup (Linux only)

For Intel GPU users with IPEX acceleration:

1. Set up the oneAPI environment:
   ```bash
   source /opt/intel/oneapi/setvars.sh
   ```

2. Then launch the WebUI.

Sources: [README.md:83-165]()+[docs/en/README.en.md:163-199]()

### macOS Installation

```mermaid
flowchart TD
    A["Install Python 3.8+"] --> B["Clone Repository"]
    B --> C["Run the setup script"]
    C --> D["Install dependencies via run.sh"]
    D --> E["Install FFmpeg using brew"]
    E --> F["Download Pre-trained Models"]
    F --> G["Launch WebUI\n(sh ./run.sh)"]
```

For macOS users, the process is simplified:

1. Install Python 3.8 or higher
2. Clone the repository
3. Install FFmpeg:
   ```bash
   brew install ffmpeg
   ```
4. Run the setup script:
   ```bash
   sh ./run.sh
   ```

This script will:
- Create a Python virtual environment if one doesn't exist
- Install the required dependencies
- Download the necessary models
- Launch the WebUI

Sources: [README.md:104-108]()+[docs/en/README.en.md:105-108]()+[run.sh:1-62]()

## Downloading Pre-trained Models

The application requires several pre-trained models to function. These can be downloaded either manually or using the provided scripts.

### Required Models Structure

```mermaid
graph TD
    subgraph "assets/"
        A["hubert/\nhubert_base.pt"]
        B["pretrained/\nD32k.pth, D40k.pth, D48k.pth,\nG32k.pth, G40k.pth, G48k.pth,\netc."]
        C["uvr5_weights/\nHP2_all_vocals.pth, HP3_all_vocals.pth,\nHP5_only_main_vocal.pth, etc."]
        D["pretrained_v2/\nD40k.pth, G40k.pth,\nf0D40k.pth, f0G40k.pth\n(optional for v2 models)"]
    end
    
    subgraph "Root Directory"
        E["rmvpe.pt\n(for vocal pitch extraction)"]
        F["rmvpe.onnx\n(for AMD/Intel GPUs)"]
    end
```

### Using the Download Script

The easiest way to download all required models is to use the provided scripts:

- For Windows:
  ```bash
  tools/dlmodels.bat
  ```

- For Linux/macOS:
  ```bash
  python tools/download_models.py
  # OR
  sh ./tools/dlmodels.sh
  ```

### Manual Download

You can also download the models manually from the [Hugging Face repository](https://huggingface.co/lj1995/VoiceConversionWebUI/tree/main/):

1. Create the following directory structure if it doesn't exist:
   ```
   ./assets/hubert/
   ./assets/pretrained/
   ./assets/uvr5_weights/
   ./assets/uvr5_weights/onnx_dereverb_By_FoxJoy/
   ./assets/pretrained_v2/ (optional for v2 models)
   ```

2. Download the following files:
   - `hubert_base.pt` → `./assets/hubert/`
   - Pretrained models → `./assets/pretrained/`
   - UVR5 weights → `./assets/uvr5_weights/`
   - `rmvpe.pt` → root directory (for vocal pitch extraction)
   - `rmvpe.onnx` → root directory (for AMD/Intel GPU users)

Sources: [README.md:110-145]()+[docs/en/README.en.md:110-144]()+[tools/dlmodels.sh:1-82]()+[tools/dlmodels.bat:1-363]()

## Starting the Application

After completing the installation and downloading the required models, you can start the application:

### Direct Launch

```bash
python infer-web.py
```

If you installed dependencies using Poetry:

```bash
poetry run python infer-web.py
```

### Using Pre-packaged Scripts

- Windows: Double-click `go-web.bat`
- macOS: Run `sh ./run.sh`
- Linux with Intel IPEX:
  ```bash
  source /opt/intel/oneapi/setvars.sh
  python infer-web.py
  ```

Sources: [README.md:174-197]()+[docs/en/README.en.md:182-199]()

## Dependency Structure

The following diagram illustrates the core dependencies of the system:

```mermaid
graph TD
    subgraph "Core Libraries"
        A["PyTorch\nNeural network framework"]
        B["Fairseq\nSequence modeling toolkit"]
        C["FAISS\nSimilarity search library"]
        D["Librosa\nAudio processing"]
        E["Gradio\nWeb interface"]
    end
    
    subgraph "Hardware Acceleration"
        F["CUDA\nNVIDIA GPUs"]
        G["ROCm\nAMD GPUs (Linux)"]
        H["DirectML\nAMD/Intel GPUs (Windows)"]
        I["IPEX\nIntel GPUs (Linux)"]
    end
    
    subgraph "Additional Tools"
        J["FFmpeg\nAudio/video conversion"]
        K["UVR5\nVocal separation"]
        L["RMVPE\nPitch extraction"]
    end
    
    A --> F & G & H & I
    M["RVC WebUI"] --> A & B & C & D & E & J & K & L
```

Sources: [requirements.txt:1-50]()+[requirements-dml.txt:1-47]()+[requirements-amd.txt:1-50]()+[requirements-ipex.txt:1-56]()

## Troubleshooting Common Installation Issues

### CUDA/PyTorch Compatibility Issues

For Windows + NVIDIA Ampere Architecture (RTX30xx series), you might need to specify the CUDA version:

```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu117
```

### FFmpeg Missing

If you encounter errors about missing FFmpeg:

- Windows: Download and place the executables in the root directory
- Linux: Install via your package manager (`apt`, `yum`, or `pacman`)
- macOS: Install via Homebrew (`brew install ffmpeg`)

### Model Download Failures

If the automatic model download fails:

1. Create the required directories manually
2. Download models directly from the Hugging Face repository
3. Place them in the appropriate directories as described in the "Downloading Pre-trained Models" section

### AMD GPU Setup on Linux

If you encounter issues with AMD GPU acceleration:

1. Ensure your GPU is supported by ROCm
2. Check if you've added your user to the `render` and `video` groups
3. Set the appropriate environment variables for your GPU model

Sources: [README.md:145-167]()+[docs/en/README.en.md:163-177]()

## Next Steps

After successful installation, you can proceed to:

1. Learn how to use the Web UI for voice conversion
2. Set up the real-time voice conversion GUI
3. Train your own voice conversion models

For more information on using the system, refer to the other wiki pages in this documentation.

---

# Page: System Requirements

# System Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/en/README.en.md](docs/en/README.en.md)
- [docs/fr/README.fr.md](docs/fr/README.fr.md)
- [docs/jp/README.ja.md](docs/jp/README.ja.md)
- [docs/kr/Changelog_KO.md](docs/kr/Changelog_KO.md)
- [docs/kr/README.ko.han.md](docs/kr/README.ko.han.md)
- [docs/kr/README.ko.md](docs/kr/README.ko.md)
- [docs/pt/README.pt.md](docs/pt/README.pt.md)
- [docs/tr/README.tr.md](docs/tr/README.tr.md)
- [infer/lib/uvr5_pack/lib_v5/spec_utils.py](infer/lib/uvr5_pack/lib_v5/spec_utils.py)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [requirements-amd.txt](requirements-amd.txt)
- [requirements-dml.txt](requirements-dml.txt)
- [requirements-ipex.txt](requirements-ipex.txt)
- [requirements-py311.txt](requirements-py311.txt)
- [requirements-win-for-realtime_vc_gui-dml.txt](requirements-win-for-realtime_vc_gui-dml.txt)
- [requirements-win-for-realtime_vc_gui.txt](requirements-win-for-realtime_vc_gui.txt)
- [requirements.txt](requirements.txt)

</details>



This page outlines the hardware and software requirements needed to run the Retrieval-based Voice Conversion WebUI. It provides information about minimum specifications, recommended configurations, platform-specific requirements, and necessary dependencies. For installation instructions, please refer to [Installation and Setup](#1.1).

## Hardware Requirements

The RVC system can run on various hardware setups, with performance varying significantly based on your configuration, particularly for training models and real-time voice conversion.

### Minimum and Recommended Specifications

```mermaid
graph TD
    Hardware["Hardware Requirements"] --> Minimum["Minimum Configuration"]
    Hardware --> Recommended["Recommended Configuration"]
    
    Minimum --> MinCPU["CPU: Dual Core 2.0+ GHz"]
    Minimum --> MinRAM["RAM: 4GB"]
    Minimum --> MinStorage["Storage: 10GB free space"]
    Minimum --> MinGPU["GPU: Entry-level supported GPU<br/>or CPU-only (slower)"]
    
    Recommended --> RecCPU["CPU: Quad Core or better"]
    Recommended --> RecRAM["RAM: 16GB+"]
    Recommended --> RecStorage["Storage: 20GB+ SSD"]
    Recommended --> RecGPU["GPU: NVIDIA GTX 1060 6GB+<br/>AMD RX 570 8GB+<br/>Intel Arc A750+"]
```

### GPU Memory Requirements

| Operation | Minimum VRAM | Recommended VRAM | RAM (CPU-only mode) |
|-----------|--------------|------------------|---------------------|
| Inference | 2 GB         | 4 GB             | 8 GB                |
| Training  | 4 GB         | 8 GB+            | 16 GB+              |
| Real-time | 4 GB         | 6 GB+            | Not recommended     |

### Real-time Voice Conversion Requirements

For using the real-time voice conversion interface (`go-realtime-gui.bat`):

- **CPU**: Quad-core processor or better
- **RAM**: 8 GB or more
- **GPU**: Recommended for low latency
- **Audio Interface**: Low-latency audio interface recommended
- **For lowest latency**: ASIO-compatible audio input/output devices

According to the documentation, the system can achieve end-to-end latency of 170ms, and with ASIO input/output devices, latency as low as 90ms is possible (hardware-dependent).

Sources: [README.md:40-42](), [docs/en/README.en.md:39-41]()

## Supported Hardware Platforms

```mermaid
graph TD
    Hardware["Supported Hardware"] --> NVIDIA["NVIDIA GPUs"]
    Hardware --> AMD["AMD GPUs"]
    Hardware --> Intel["Intel GPUs"]
    Hardware --> CPU["CPU Only"]
    
    NVIDIA --> NVReq["CUDA Support<br/>requirements.txt"]
    AMD --> AMDWin["Windows: DirectML<br/>requirements-dml.txt"]
    AMD --> AMDLinux["Linux: ROCm<br/>requirements-amd.txt"]
    Intel --> IntelWin["Windows: DirectML<br/>requirements-dml.txt"]
    Intel --> IntelLinux["Linux: IPEX<br/>requirements-ipex.txt"]
    CPU --> CPUReq["requirements.txt<br/>(slower performance)"]
```

### NVIDIA GPU Support

NVIDIA GPUs use CUDA acceleration and are the most widely tested platform.

- Supported via `requirements.txt`
- For Windows + NVIDIA Ampere Architecture (RTX 30xx), specify CUDA version:
  ```bash
  pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu117
  ```
- From GTX 10xx series to the latest RTX series are supported

Sources: [README.md:69-72](), [docs/en/README.en.md:71-72]()

### AMD GPU Support

AMD GPUs are supported through two different backends:

- **Windows**: DirectML backend, installed via `requirements-dml.txt`
- **Linux**: ROCm backend, installed via `requirements-amd.txt`

For Linux ROCm support, additional setup is required:
1. Install ROCm drivers as described in [ROCm documentation](https://rocm.docs.amd.com/en/latest/deploy/linux/os-native/install.html)
2. For Arch Linux: `pacman -S rocm-hip-sdk rocm-opencl-sdk`
3. Set environment variables (e.g., for RX6700XT):
   ```bash
   export ROCM_PATH=/opt/rocm
   export HSA_OVERRIDE_GFX_VERSION=10.3.0
   ```
4. Add user to render and video groups:
   ```bash
   sudo usermod -aG render $USERNAME
   sudo usermod -aG video $USERNAME
   ```

Sources: [README.md:74-89](), [docs/en/README.en.md:94-104](), [docs/en/README.en.md:163-180]()

### Intel GPU Support

Intel GPUs are supported through two different backends:

- **Windows**: DirectML backend, installed via `requirements-dml.txt`
- **Linux**: IPEX backend, installed via `requirements-ipex.txt`

For Intel ARC graphics cards using IPEX on Linux:
```bash
source /opt/intel/oneapi/setvars.sh  # Run before starting the application
```

Sources: [README.md:86-89](), [docs/en/README.en.md:97-98](), [docs/en/README.en.md:196-199]()

## Software Requirements

### Operating System Support

- **Windows**: Windows 10 or later (64-bit)
- **Linux**: Ubuntu 18.04+, Debian 10+, Arch Linux, or similar distributions
- **macOS**: macOS 10.15 (Catalina) or later

### Python Environment

- **Python**: Version 3.8 or higher (3.10 recommended for Intel IPEX)
- Python 3.7-3.10 recommended for Poetry installation

Sources: [README.md:60](), [docs/en/README.en.md:62](), [README.md:97-98]()

### External Dependencies

The system requires FFmpeg to be installed:

- **Windows**: Download executables and place in root directory:
  - [ffmpeg.exe](https://huggingface.co/lj1995/VoiceConversionWebUI/blob/main/ffmpeg.exe)
  - [ffprobe.exe](https://huggingface.co/lj1995/VoiceConversionWebUI/blob/main/ffprobe.exe)
- **Linux**: `sudo apt install ffmpeg` (Ubuntu/Debian) or equivalent for your distribution
- **macOS**: `brew install ffmpeg`

Sources: [README.md:128-144](), [docs/en/README.en.md:146-162]()

## Pre-trained Models

The system requires several pre-trained models that are not included in the repository and must be downloaded separately.

### Required Models

- `./assets/hubert/hubert_base.pt` - Content encoder
- `./assets/pretrained` - Pre-trained voice conversion models
- `./assets/uvr5_weights` - Audio source separation models
- For v2 models: Additional models in `./assets/pretrained_v2`
- For vocal pitch extraction (RMVPE algorithm):
  - `rmvpe.pt` - For NVIDIA GPUs
  - `rmvpe.onnx` - For AMD/Intel GPUs (DirectML)

You can download all required models using:
```bash
python tools/download_models.py
```

Or download them manually from the [Hugging Face repository](https://huggingface.co/lj1995/VoiceConversionWebUI/tree/main/).

Sources: [README.md:110-153](), [docs/en/README.en.md:110-143]()

## Dependency Management Options

The system provides two methods for managing dependencies:

### Using pip

Direct installation via pip (select appropriate requirements file based on your hardware):

```bash
# For NVIDIA GPUs
pip install -r requirements.txt

# For AMD/Intel GPUs on Windows
pip install -r requirements-dml.txt

# For AMD GPUs on Linux (ROCm)
pip install -r requirements-amd.txt

# For Intel ARC GPUs on Linux (IPEX)
pip install -r requirements-ipex.txt
```

Sources: [README.md:74-89](), [docs/en/README.en.md:89-102]()

### Using Poetry

For a more controlled environment:

```bash
# Install Poetry if not already installed
curl -sSL https://install.python-poetry.org | python3 -

# Initialize and install dependencies
poetry init -n
poetry env use "path to your python.exe"  # Optional: specify Python interpreter
poetry install
```

Note: When using Poetry, Python versions 3.7-3.10 are recommended to avoid conflicts with llvmlite==0.39.0.

Sources: [README.md:91-102](), [docs/en/README.en.md:78-87]()

## Feature-Specific Requirements

```mermaid
flowchart TD
    Features["RVC Features"] --> Training["Model Training"]
    Features --> Inference["Voice Conversion<br/>Inference"]
    Features --> Realtime["Real-time<br/>Voice Conversion"]
    Features --> UVR["Audio Source<br/>Separation"]
    
    Training --> TRAINreq["High VRAM GPU<br/>Large RAM<br/>Storage space for datasets"]
    Inference --> INFreq["Medium GPU/CPU<br/>Pre-trained models"]
    Realtime --> RTreq["Low-latency audio devices<br/>GPU acceleration<br/>Stable audio drivers"]
    UVR --> UVRreq["UVR5 weights<br/>GPU acceleration recommended"]
    
    subgraph "Hardware Impact"
        TRAINreq -.- TRAINperf["Better GPU = Faster training<br/>More RAM = Larger datasets"]
        INFreq -.- INFperf["Better GPU = Faster conversion<br/>CPU-only = Possible but slower"]
        RTreq -.- RTperf["ASIO devices = Lowest latency (90ms)<br/>Standard devices = ~170ms latency"]
    end
```

### Training Requirements

Training voice conversion models is the most resource-intensive operation:
- **GPU**: 8GB+ VRAM recommended for faster training
- **RAM**: 16GB+ for processing larger datasets
- **Storage**: Space for your audio datasets and checkpoints
- **Time**: Varies based on dataset size and hardware capability

Sources: [README.md:52-55](), [docs/en/README.en.md:51-55]()

### Real-time Voice Conversion

For real-time voice conversion (using `go-realtime-gui.bat`):
- **Audio Devices**: Both input and output devices should be of the same type (e.g., both MME)
- **GPU Acceleration**: Strongly recommended for low latency
- **Audio Interface**: Low-latency audio interface recommended
- **ASIO Support**: For lowest latency (90ms), ASIO input/output devices are needed

Sources: [docs/kr/Changelog_KO.md:3-11]()

## Compatibility Notes

- For Python 3.11+: Some dependencies may need adjustments
- NVIDIA RTX 30xx cards: May require specific CUDA versions
- 16-series NVIDIA GPUs: Fully supported as of April 2023 update
- 4GB VRAM GPUs: Special inference settings available

Sources: [docs/kr/Changelog_KO.md:112]()

---

# Page: Hardware Support

# Hardware Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/en/README.en.md](docs/en/README.en.md)
- [docs/fr/README.fr.md](docs/fr/README.fr.md)
- [docs/jp/README.ja.md](docs/jp/README.ja.md)
- [docs/kr/Changelog_KO.md](docs/kr/Changelog_KO.md)
- [docs/kr/README.ko.han.md](docs/kr/README.ko.han.md)
- [docs/kr/README.ko.md](docs/kr/README.ko.md)
- [docs/pt/README.pt.md](docs/pt/README.pt.md)
- [docs/tr/README.tr.md](docs/tr/README.tr.md)
- [infer/lib/uvr5_pack/lib_v5/spec_utils.py](infer/lib/uvr5_pack/lib_v5/spec_utils.py)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [requirements-amd.txt](requirements-amd.txt)
- [requirements-dml.txt](requirements-dml.txt)
- [requirements-ipex.txt](requirements-ipex.txt)
- [requirements-py311.txt](requirements-py311.txt)
- [requirements-win-for-realtime_vc_gui-dml.txt](requirements-win-for-realtime_vc_gui-dml.txt)
- [requirements-win-for-realtime_vc_gui.txt](requirements-win-for-realtime_vc_gui.txt)
- [requirements.txt](requirements.txt)

</details>



This page documents how the Retrieval-based Voice Conversion WebUI system works with different hardware platforms for both training and inference operations. For general system requirements, see [System Requirements](#1.2).

## Overview of Hardware Support

RVC supports multiple hardware platforms through different acceleration backends to accommodate a wide range of user hardware setups. This flexibility allows users to run the system on various GPUs or even CPU-only environments when necessary.

```mermaid
graph TD
    RVC["RVC System"] --> NVIDIA["NVIDIA GPUs"]
    RVC --> AMD["AMD GPUs"]
    RVC --> Intel["Intel GPUs"]
    RVC --> CPUOnly["CPU Only"]
    
    NVIDIA --> CUDA["CUDA Acceleration"]
    AMD --> ROCm["ROCm on Linux"]
    AMD --> DirectML_AMD["DirectML on Windows"]
    Intel --> IPEX["IPEX on Linux"]
    Intel --> DirectML_Intel["DirectML on Windows"]
    
    CUDA --> NVTraining["Full Training Support"]
    CUDA --> NVInference["Full Inference Support"]
    CUDA --> NVRealtime["Full Realtime VC"]
    
    ROCm --> AMDTraining["Training Support"]
    ROCm --> AMDInference["Inference Support"]
    ROCm --> AMDRealtime["Limited Realtime VC"]
    
    DirectML_AMD --> DMLAMDTraining["CPU Training"]
    DirectML_AMD --> DMLAMDInference["Inference Support"]
    DirectML_AMD --> DMLAMDRealtime["Limited Realtime VC"]
    
    IPEX --> IPEXTraining["Training Support"]
    IPEX --> IPEXInference["Inference Support"]
    IPEX --> IPEXRealtime["Limited Realtime VC"]
    
    DirectML_Intel --> DMLIntelTraining["CPU Training"]
    DirectML_Intel --> DMLIntelInference["Inference Support"]
    DirectML_Intel --> DMLIntelRealtime["Limited Realtime VC"]
    
    CPUOnly --> CPUTraining["Slow Training"]
    CPUOnly --> CPUInference["Slow Inference"]
    CPUOnly --> CPURealtime["Very Limited Realtime VC"]
```

Sources: [README.md:55-56](), [requirements.txt](), [requirements-dml.txt](), [requirements-amd.txt](), [requirements-ipex.txt]()

## Installation for Different Hardware Platforms

The RVC project provides different requirement files tailored to specific hardware platforms.

### NVIDIA GPUs (CUDA)

NVIDIA GPUs offer the most comprehensive support with CUDA acceleration:

```bash
# Install PyTorch with CUDA (if not already installed)
pip install torch torchvision torchaudio

# Install RVC dependencies
pip install -r requirements.txt
```

For NVIDIA Ampere architecture (RTX 30xx series), you need to specify the CUDA version:

```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu117
```

Sources: [README.md:66-72](), [docs/en/README.en.md:67-72]()

### AMD GPUs

#### Linux (ROCm)

AMD GPUs on Linux can use the ROCm platform for acceleration:

```bash
# Install ROCm-specific dependencies
pip install -r requirements-amd.txt
```

Additional setup required for ROCm:
```bash
# Set ROCm environment variables (example for RX6700XT)
export ROCM_PATH=/opt/rocm
export HSA_OVERRIDE_GFX_VERSION=10.3.0

# Add user to necessary groups
sudo usermod -aG render $USERNAME
sudo usermod -aG video $USERNAME
```

Sources: [README.md:82-89](), [docs/en/README.en.md:100-101](), [docs/en/README.en.md:163-177]()

#### Windows (DirectML)

AMD GPUs on Windows use DirectML:

```bash
pip install -r requirements-dml.txt
```

Sources: [README.md:78-81](), [docs/en/README.en.md:94-95]()

### Intel GPUs

#### Linux (IPEX)

Intel GPUs on Linux use Intel Extension for PyTorch (IPEX):

```bash
pip install -r requirements-ipex.txt
```

Before running RVC, you must set up the Intel oneAPI environment:
```bash
source /opt/intel/oneapi/setvars.sh
```

Sources: [README.md:86-89](), [docs/en/README.en.md:97-98](), [README.md:194-197]()

#### Windows (DirectML)

Intel GPUs on Windows use DirectML:

```bash
pip install -r requirements-dml.txt
```

Sources: [README.md:78-81](), [docs/en/README.en.md:94-95]()

### CPU-Only Operation

For systems without compatible GPUs, RVC will fall back to CPU-only operation, which is considerably slower but functional.

## Hardware Selection Flowchart

The diagram below shows how to select the appropriate configuration based on your hardware:

```mermaid
flowchart TD
    start["Start"] --> checkHW{"What GPU do you have?"}
    
    checkHW -->|"NVIDIA"| checkOS1{"Which OS?"}
    checkHW -->|"AMD"| checkOS2{"Which OS?"}
    checkHW -->|"Intel"| checkOS3{"Which OS?"}
    checkHW -->|"None/Other"| useCPU["Use CPU Mode"]
    
    checkOS1 -->|"Windows/Linux/Mac"| useCUDA["Use CUDA\nrequirements.txt"]
    
    checkOS2 -->|"Linux"| useROCm["Use ROCm\nrequirements-amd.txt"]
    checkOS2 -->|"Windows"| useDML1["Use DirectML\nrequirements-dml.txt"]
    
    checkOS3 -->|"Linux"| useIPEX["Use IPEX\nrequirements-ipex.txt"]
    checkOS3 -->|"Windows"| useDML2["Use DirectML\nrequirements-dml.txt"]
    
    useCUDA --> installCUDA["Install PyTorch with CUDA"]
    useROCm --> installROCm["Install ROCm Drivers\nSet Environment Variables"]
    useDML1 --> installDML1["Install DirectML Dependencies"]
    useIPEX --> installIPEX["Install IPEX\nSource oneAPI Environment"]
    useDML2 --> installDML2["Install DirectML Dependencies"]
    
    installCUDA --> done["Ready to Use RVC"]
    installROCm --> done
    installDML1 --> done
    installIPEX --> done
    installDML2 --> done
    useCPU --> done
```

Sources: [README.md:60-102](), [docs/en/README.en.md:64-98]()

## Feature Support Matrix

Different hardware platforms support different RVC features with varying performance levels:

| Hardware Platform | Training | Inference | Real-time VC | RMVPE Support |
|-------------------|----------|-----------|--------------|---------------|
| NVIDIA GPU (CUDA) | Full     | Full      | Full         | Via PyTorch   |
| AMD GPU (ROCm)    | Full     | Full      | Limited      | Via ONNX      |
| AMD GPU (DirectML)| CPU Only | Full      | Limited      | Via ONNX      |
| Intel GPU (IPEX)  | Full     | Full      | Limited      | Via ONNX      |
| Intel GPU (DirectML)| CPU Only | Full     | Limited     | Via ONNX      |
| CPU Only          | Very Slow| Slow      | Very Limited | Via PyTorch   |

Sources: [README.md:46-56](), [docs/en/README.en.md:51-59](), [requirements-dml.txt](), [requirements-amd.txt](), [requirements-ipex.txt]()

## RMVPE Pitch Extraction Support

The RMVPE (Robust Multi-Voice Pitch Extraction) algorithm requires specific model files depending on your hardware:

1. For all platforms: Download `rmvpe.pt` to the root directory
2. For AMD/Intel GPUs with DirectML: Additionally download `rmvpe.onnx` to the root directory

```bash
# For all platforms
wget https://huggingface.co/lj1995/VoiceConversionWebUI/resolve/main/rmvpe.pt

# Additional for AMD/Intel with DirectML
wget https://huggingface.co/lj1995/VoiceConversionWebUI/resolve/main/rmvpe.onnx
```

The system automatically detects and uses the appropriate model for your hardware configuration.

Sources: [README.md:145-154](), [docs/en/README.en.md:136-143]()

## Runtime Requirements

Some hardware platforms require additional steps at runtime:

1. **Intel GPUs with IPEX**: Source the oneAPI environment before launching:
   ```bash
   source /opt/intel/oneapi/setvars.sh
   python infer-web.py
   ```

2. **AMD GPUs with ROCm**: Set environment variables if needed for your specific GPU model:
   ```bash
   export ROCM_PATH=/opt/rocm
   export HSA_OVERRIDE_GFX_VERSION=10.3.0  # For certain GPU models like RX6700XT
   python infer-web.py
   ```

Sources: [README.md:194-197](), [docs/en/README.en.md:196-198](), [docs/en/README.en.md:163-177]()

## Performance Characteristics

Performance varies significantly across hardware platforms:

- **NVIDIA GPUs**: Provide the best overall performance, especially for training and real-time voice conversion. The system can achieve end-to-end latency of 90ms with ASIO devices on these GPUs.

- **AMD GPUs with ROCm**: Offer good performance for training and inference, but more limited for real-time voice conversion.

- **AMD/Intel GPUs with DirectML**: Good for inference and acceptable for real-time voice conversion, but training operations run on CPU, which is significantly slower.

- **Intel GPUs with IPEX**: Provide good performance on supported hardware, especially for inference tasks.

- **CPU-only**: Usable for inference with smaller models, but training is very slow and real-time voice conversion may not be practical.

Sources: [README.md:40-43](), [docs/en/README.en.md:40-41]()

## Hardware-Specific Backends

The codebase implements hardware support through different backend technologies:

1. **PyTorch with CUDA**: Used for NVIDIA GPUs, handles all operations including RMVPE pitch extraction
2. **PyTorch with ROCm**: Used for AMD GPUs on Linux
3. **ONNX with DirectML**: Used for AMD/Intel GPUs on Windows
4. **PyTorch with IPEX**: Used for Intel GPUs on Linux
5. **PyTorch CPU**: Fallback for unsupported hardware

The implementation architecture shows how hardware acceleration layers interact with the core RVC components:

```mermaid
graph TD
    User["User Interface\ninfer-web.py / gui_v1.py"] --> HW_Detect["Hardware Detection"]
    
    HW_Detect --> NVIDIA_HW["NVIDIA GPU Detected"]
    HW_Detect --> AMD_HW["AMD GPU Detected"]
    HW_Detect --> Intel_HW["Intel GPU Detected"]
    HW_Detect --> CPU_HW["No Supported GPU"]
    
    NVIDIA_HW --> CUDA_Backend["PyTorch CUDA Backend"]
    
    AMD_HW --> OS_Check_AMD{"OS?"}
    OS_Check_AMD -->|"Linux"| ROCm_Backend["PyTorch ROCm Backend"]
    OS_Check_AMD -->|"Windows"| DML_Backend["ONNX DirectML Backend"]
    
    Intel_HW --> OS_Check_Intel{"OS?"}
    OS_Check_Intel -->|"Linux"| IPEX_Backend["PyTorch IPEX Backend"]
    OS_Check_Intel -->|"Windows"| DML_Backend
    
    CPU_HW --> CPU_Backend["PyTorch CPU Backend"]
    
    CUDA_Backend --> PT_Model["PyTorch Models\nHubert/F0/Generator"]
    ROCm_Backend --> PT_Model
    IPEX_Backend --> PT_Model
    DML_Backend --> ONNX_Model["ONNX Models\nRMVPE"]
    DML_Backend --> PT_Model_Limited["Limited PyTorch Models\nGenerator Only"]
    CPU_Backend --> PT_Model
    
    PT_Model --> Inference["Voice Conversion\nProcessing"]
    ONNX_Model --> Inference
    PT_Model_Limited --> Inference
    
    Inference --> Output["Converted Audio Output"]
```

Sources: [requirements.txt](), [requirements-dml.txt](), [requirements-amd.txt](), [requirements-ipex.txt]()

## Troubleshooting Hardware Issues

### NVIDIA GPU Issues
- For Ampere architecture (RTX 30xx), specify the correct CUDA version:
  ```bash
  pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu117
  ```
- Ensure your NVIDIA drivers are up to date
- Use `nvidia-smi` to verify GPU detection

### AMD GPU Issues on Linux
- Ensure your GPU is supported by ROCm
- Check that your user is added to render and video groups
- Set environment variables for specific GPU models

### Intel GPU Issues
- On Linux, ensure oneAPI environment is sourced before running RVC
- On Windows, ensure DirectML requirements are installed correctly

### DirectML Issues (AMD/Intel on Windows)
- Ensure latest graphics drivers are installed
- DirectML backend primarily supports inference; training operations will run on CPU

Sources: [README.md:70-72](), [docs/en/README.en.md:71-72](), [docs/en/README.en.md:163-177]()

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/config.json](configs/config.json)
- [gui_v1.py](gui_v1.py)
- [infer-web.py](infer-web.py)
- [infer/lib/infer_pack/models.py](infer/lib/infer_pack/models.py)
- [tools/rvc_for_realtime.py](tools/rvc_for_realtime.py)

</details>



This document provides an overview of the different user interfaces available in the Retrieval-based Voice Conversion WebUI system. The project offers two primary user interfaces, each designed for different use cases:

1. Web UI (infer-web.py) - A comprehensive web-based interface for model training, inference, and management
2. Real-time GUI (gui_v1.py) - A lightweight desktop application focused on low-latency real-time voice conversion

For detailed information about specific functions within these interfaces, see [Web UI](#2.1) and [Real-time GUI](#2.2).

## Interface Architecture Overview

```mermaid
flowchart TD
    User["User"]
    
    subgraph "User Interfaces"
        WebUI["Web UI\n(infer-web.py)"]
        RealTimeGUI["Real-time GUI\n(gui_v1.py)"]
    end
    
    subgraph "Core Components"
        VC["Voice Conversion Module\n(infer/modules/vc/modules.py)"]
        UVR["UVR5 Module\n(infer/modules/uvr5/modules.py)"]
        TrainLib["Training Library\n(infer/lib/train/*)"]
    end
    
    User --> WebUI
    User --> RealTimeGUI
    
    WebUI --> VC
    WebUI --> UVR
    WebUI --> TrainLib
    
    RealTimeGUI --> RTEngine["Real-time VC Engine\n(infer/lib/rtrvc.py)"]
    RTEngine --> VC
```

Sources: [infer-web.py:1-10](), [gui_v1.py:1-20]()

## Web UI

The Web UI is implemented using Gradio, a Python library for creating customizable web interfaces for machine learning models. It provides a comprehensive interface for all system functions including voice conversion, model training, and audio processing.

### Key Features

- Single and batch voice conversion
- Model training and management
- Audio source separation (UVR5)
- Index creation for retrieval-based conversion
- Model information display and modification

### Interface Structure

```mermaid
flowchart TD
    subgraph "Web UI Components"
        MainBlocks["Main Blocks Container"]
        MainBlocks --> HeaderMD["Header\n(Title & License Info)"]
        
        MainBlocks --> TabContainer["Tab Container"]
        
        TabContainer --> InferenceTab["Model Inference Tab"]
        InferenceTab --> SingleInference["Single Inference Tab"]
        InferenceTab --> BatchInference["Batch Inference Tab"]
        
        TabContainer --> ProcessingTab["Process Tab"]
        ProcessingTab --> UVR5Interface["UVR5 Audio Separation"]
        
        TabContainer --> TrainingTab["Model Training Tab"]
        TrainingTab --> PreprocessInterface["Dataset Preprocessing"]
        TrainingTab --> FeatureExtractionInterface["Feature Extraction"]
        TrainingTab --> ModelTrainingInterface["Model Training"]
        TrainingTab --> IndexCreationInterface["Index Creation"]
        
        TabContainer --> ExtraTab["Extra Functions Tab"]
        ExtraTab --> ModelInfoInterface["Model Info Viewer"]
        ExtraTab --> ModelMergeInterface["Model Fusion"]
        ExtraTab --> ModelExtractionInterface["Small Model Extraction"]
        ExtraTab --> OnnxExportInterface["ONNX Export"]
    end
```

Sources: [infer-web.py:809-1067]()

### Implementation Details

The Web UI is implemented as a Gradio application in `infer-web.py`. The main interface is defined using Gradio's `Blocks` component and organized into tabs for different functionalities.

Key components include:

1. **Model Inference Tab**:
   - Dropdown for selecting voice models
   - Controls for pitch shifting, audio paths, and feature indices
   - Audio processing parameters like resample rate and filter settings
   - Convert button and output display area

2. **Processing Tab**:
   - UVR5 vocal separation tools
   - Audio format conversion

3. **Training Tab**:
   - Dataset preprocessing controls
   - Feature extraction settings
   - Model training parameters
   - Index training for retrieval

4. **Extra Functions Tab**:
   - Model information display
   - Model fusion tools
   - Small model extraction for deployment
   - ONNX export functionality

The interface connects directly to the core modules of the system:

- Voice conversion module (`VC` class)
- UVR5 audio separation (`uvr` module)
- Training functions for model and index creation

Sources: [infer-web.py:53-54](), [infer-web.py:809-1067]()

## Real-time GUI

The Real-time GUI is a PySimpleGUI-based desktop application focused on low-latency voice conversion for real-time applications. It prioritizes performance and simplicity over the comprehensive feature set of the Web UI.

### Key Features

- Real-time voice conversion with minimal latency
- Audio device selection and configuration
- Pitch and formant shifting
- Multiple F0 (pitch) extraction algorithms
- Noise reduction and audio processing options

### Interface Structure

```mermaid
flowchart TD
    subgraph "Real-time GUI Components"
        MainWindow["Main Window\n(GUI class)"]
        
        MainWindow --> ModelFrame["Model Loading Frame"]
        ModelFrame --> PthSelector["Model (.pth) File Selector"]
        ModelFrame --> IndexSelector["Index File Selector"]
        
        MainWindow --> AudioDeviceFrame["Audio Device Frame"]
        AudioDeviceFrame --> HostAPISelector["Host API Selector"]
        AudioDeviceFrame --> InputDeviceSelector["Input Device Selector"]
        AudioDeviceFrame --> OutputDeviceSelector["Output Device Selector"]
        AudioDeviceFrame --> SampleRateSettings["Sample Rate Settings"]
        
        MainWindow --> GeneralSettingsFrame["General Settings Frame"]
        GeneralSettingsFrame --> ThresholdSlider["Response Threshold"]
        GeneralSettingsFrame --> PitchSlider["Pitch Setting"]
        GeneralSettingsFrame --> FormantSlider["Gender Factor/Voice Thickness"]
        GeneralSettingsFrame --> IndexRateSlider["Index Rate"]
        GeneralSettingsFrame --> RMSMixRateSlider["Loudness Factor"]
        GeneralSettingsFrame --> F0MethodRadio["Pitch Algorithm Selection"]
        
        MainWindow --> PerformanceFrame["Performance Settings Frame"]
        PerformanceFrame --> BlockTimeSlider["Sampling Length"]
        PerformanceFrame --> CPUSlider["Harvest Process Count"]
        PerformanceFrame --> CrossfadeSlider["Fade In/Out Length"]
        PerformanceFrame --> ExtraTimeSlider["Extra Inference Time"]
        PerformanceFrame --> NoiseReduceCheckboxes["Noise Reduction Options"]
        PerformanceFrame --> PhaseVocoderCheckbox["Phase Vocoder Option"]
        
        MainWindow --> ControlButtons["Control Buttons"]
        ControlButtons --> StartButton["Start Conversion"]
        ControlButtons --> StopButton["Stop Conversion"]
        ControlButtons --> FunctionRadio["Function Selection\n(Input/Output)"]
        
        MainWindow --> PerformanceMetrics["Performance Metrics Display"]
        PerformanceMetrics --> DelayDisplay["Algorithm Delay Display"]
        PerformanceMetrics --> InferTimeDisplay["Inference Time Display"]
    end
```

Sources: [gui_v1.py:137-532]()

### Implementation Details

The Real-time GUI is implemented in `gui_v1.py` using PySimpleGUI (imported as FreeSimpleGUI). The main interface is managed by the `GUI` class, which handles the creation of the interface and event processing.

The interface is organized into several frames:

1. **Model Loading Frame**:
   - File browsers for selecting model (.pth) and index files

2. **Audio Device Frame**:
   - Selection of audio host API (e.g., WASAPI, MME)
   - Input and output device selection
   - Sample rate configuration options

3. **General Settings Frame**:
   - Controls for voice modification (pitch, formant)
   - Threshold for audio processing
   - Index rate for retrieval-based conversion
   - Selection of F0 (pitch) extraction algorithm

4. **Performance Settings Frame**:
   - Block time and crossfade settings
   - CPU utilization controls
   - Noise reduction and audio processing options

5. **Control Buttons**:
   - Start/stop buttons for voice conversion
   - Function selection (input monitoring or output conversion)
   - Performance metrics display (latency, inference time)

The real-time processing is handled by a streaming audio system built on `sounddevice`, which captures audio, processes it through the voice conversion pipeline, and plays it back with minimal latency.

Sources: [gui_v1.py:137-532](), [gui_v1.py:848-877]()

## Audio Processing Pipeline

```mermaid
flowchart LR
    subgraph "UI Input"
        WebUIInput["Web UI Input Parameters"]
        RTGUIInput["Real-time GUI Input Parameters"]
    end
    
    subgraph "Audio Processing"
        InputAudio["Input Audio"]
        Resampling["Resampling (16kHz)"]
        HuBERTFeatures["HuBERT Feature Extraction"]
        F0Extraction["F0/Pitch Extraction"]
        IndexRetrieval["Feature Retrieval via Index"]
        Synthesis["Neural Synthesis"]
        PostProcessing["Post-processing"]
    end
    
    subgraph "Output"
        OutputAudio["Converted Audio"]
    end
    
    WebUIInput --> |"Configuration"| AudioProcessing
    RTGUIInput --> |"Real-time Configuration"| AudioProcessing
    
    InputAudio --> Resampling
    Resampling --> HuBERTFeatures
    Resampling --> F0Extraction
    
    F0Extraction --> |"F0 Curve"| Synthesis
    HuBERTFeatures --> |"Content Features"| IndexRetrieval
    IndexRetrieval --> |"Retrieved Features"| Synthesis
    
    Synthesis --> PostProcessing
    PostProcessing --> OutputAudio
```

Sources: [infer-web.py:949-966](), [gui_v1.py:848-877](), [tools/rvc_for_realtime.py:347-446]()

## Interface Comparison

The following table compares the key characteristics of the two user interfaces:

| Feature | Web UI | Real-time GUI |
|---------|--------|---------------|
| **Primary Purpose** | Comprehensive model training and inference | Low-latency real-time voice conversion |
| **Technology** | Gradio (web-based) | PySimpleGUI (desktop application) |
| **Key Use Cases** | Model training, batch conversion, audio separation | Live streaming, real-time applications |
| **Latency** | Higher (optimized for quality) | Lower (optimized for speed) |
| **Feature Set** | Full system functionality | Focused on real-time conversion |
| **F0 Methods** | PM, Harvest, Crepe, RMVPE | PM, Harvest, Crepe, RMVPE, FCPE |
| **Audio Processing** | Comprehensive options | Performance-focused options |
| **Training Support** | Full training pipeline | No training functionality |

Sources: [infer-web.py:809-1067](), [gui_v1.py:137-532]()

## Voice Conversion Components Integration

Both interfaces ultimately utilize the same voice conversion core components, though the real-time GUI uses a specialized version optimized for streaming.

```mermaid
flowchart TD
    subgraph "User Interfaces"
        WebUI["Web UI\n(infer-web.py)"]
        RealTimeGUI["Real-time GUI\n(gui_v1.py)"]
    end
    
    subgraph "Voice Conversion Components"
        VC["Voice Conversion Module\n(VC class)"]
        RTVC["Real-time Voice Conversion\n(RVC class)"]
        
        subgraph "Shared Components"
            HuBERT["HuBERT Model\n(Fairseq)"]
            F0Methods["F0 Extraction Methods\n(PM/Harvest/Crepe/RMVPE/FCPE)"]
            VocoderModels["Neural Vocoder Models\n(SynthesizerTrn classes)"]
            FeatureIndexing["Feature Indexing\n(FAISS)"]
        end
        
        VC --> HuBERT
        VC --> F0Methods
        VC --> VocoderModels
        VC --> FeatureIndexing
        
        RTVC --> HuBERT
        RTVC --> F0Methods
        RTVC --> VocoderModels
        RTVC --> FeatureIndexing
    end
    
    WebUI --> VC
    RealTimeGUI --> RTVC
```

Sources: [infer-web.py:53-54](), [gui_v1.py:709-720](), [tools/rvc_for_realtime.py:47-59](), [infer/lib/infer_pack/models.py:602-777]()

## Key Classes and Their Relationships

The interfaces interact with several key classes to provide voice conversion functionality:

```mermaid
classDiagram
    class VC {
        +vc_single()
        +vc_batch()
        +get_vc()
    }
    
    class RVC {
        +__init__()
        +infer()
        +get_f0()
        +get_f0_crepe()
        +get_f0_rmvpe()
        +get_f0_fcpe()
        +change_key()
        +change_index_rate()
    }
    
    class SynthesizerTrnMs256NSFsid {
        +forward()
        +infer()
    }
    
    class SynthesizerTrnMs768NSFsid {
        +forward()
        +infer()
    }
    
    class GUI {
        +__init__()
        +load()
        +launcher()
        +event_handler()
        +set_values()
        +start_vc()
        +start_stream()
        +stop_stream()
        +audio_callback()
    }
    
    class GUIConfig {
        +pth_path: str
        +index_path: str
        +pitch: int
        +formant: float
        +sr_type: str
        +block_time: float
        +...other properties
    }
    
    VC <-- "infer-web.py"
    RVC <-- "gui_v1.py"
    
    SynthesizerTrnMs256NSFsid <-- VC
    SynthesizerTrnMs768NSFsid <-- VC
    SynthesizerTrnMs256NSFsid <-- RVC
    SynthesizerTrnMs768NSFsid <-- RVC
    
    GUI --* GUIConfig
    GUI --> RVC
```

Sources: [infer-web.py:53-54](), [tools/rvc_for_realtime.py:47-59](), [infer/lib/infer_pack/models.py:602-777](), [gui_v1.py:114-136](), [gui_v1.py:137-532]()

The user interfaces provide different ways to interact with the same underlying voice conversion technology. The Web UI offers a comprehensive feature set for model training, voice conversion, and model management through a web browser. The Real-time GUI focuses specifically on low-latency voice conversion for real-time applications. Both interfaces connect to the same core voice conversion components, but the Real-time GUI uses optimized implementations for streaming audio processing.

---

# Page: Web UI (infer-web.py)

# Web UI (infer-web.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/en/README.en.md](docs/en/README.en.md)
- [docs/fr/README.fr.md](docs/fr/README.fr.md)
- [docs/jp/README.ja.md](docs/jp/README.ja.md)
- [docs/kr/Changelog_KO.md](docs/kr/Changelog_KO.md)
- [docs/kr/README.ko.han.md](docs/kr/README.ko.han.md)
- [docs/kr/README.ko.md](docs/kr/README.ko.md)
- [docs/pt/README.pt.md](docs/pt/README.pt.md)
- [docs/tr/README.tr.md](docs/tr/README.tr.md)
- [infer-web.py](infer-web.py)

</details>



The Web UI is the primary interface for interacting with the Retrieval-based Voice Conversion (RVC) system. It provides a comprehensive graphical interface that allows users to perform voice conversion tasks, train new models, manage models, and separate vocals from instrumental tracks. This page focuses on the web interface implemented in `infer-web.py`, which is the main entry point for most users. For information about the real-time voice conversion interface, see [Real-time GUI](#2.2).

## Overview

The Web UI is built using Gradio, a Python library for creating customizable web interfaces for machine learning models. The interface provides access to the core features of the RVC system through a tabbed layout that organizes functionality into logical sections.

```mermaid
flowchart TD
    User["User"] --> WebUI["infer-web.py\nWeb Interface"]
    
    WebUI --> InferTab["Model Inference Tab"]
    WebUI --> BatchTab["Batch Processing Tab"]
    WebUI --> ProcessTab["Model Management Tab"]
    WebUI --> TrainTab["Training Tab"]
    WebUI --> UVR5Tab["UVR5 Audio Separation Tab"]
    
    InferTab --> VCSingle["Single File\nVoice Conversion"]
    BatchTab --> VCMulti["Batch\nVoice Conversion"]
    
    TrainTab --> Preprocess["Data\nPreprocessing"]
    TrainTab --> ExtractFeatures["Feature\nExtraction"]
    TrainTab --> ModelTraining["Model\nTraining"]
    TrainTab --> TrainIndex["Index\nTraining"]
    
    ProcessTab --> ModelMerge["Model\nMerging"]
    ProcessTab --> ModelInfo["Model\nInformation"]
    ProcessTab --> ExtractModel["Model\nExtraction"]
    ProcessTab --> OnnxExport["ONNX\nExport"]
    
    UVR5Tab --> VocalSeparation["Vocal/Instrumental\nSeparation"]
```

Sources: [infer-web.py:809-816](), [infer-web.py:817-974](), [infer-web.py:975-1067](), [infer-web.py:1154-1224](), [infer-web.py:1385-1563]()

## Core Components

The Web UI integrates several key components of the RVC system:

1. **Voice Conversion Module (VC)**: Handles the core voice conversion functionality
2. **UVR5 Module**: Provides audio source separation capabilities
3. **Training Utilities**: Processes data and trains models
4. **Model Management Tools**: Handles checkpoint manipulation, model merging, extraction, and information display

```mermaid
graph TD
    subgraph "Web Interface (infer-web.py)"
        WebUI["Gradio Interface"]
        Config["Configuration"]
        I18n["Internationalization\n(i18n)"]
    end
    
    subgraph "Voice Conversion Core"
        VC["VC Module"]
        HuBERT["HuBERT Feature\nExtraction"]
        F0["F0 Pitch\nExtraction"]
        IndexRetrieval["Feature\nRetrieval"]
    end
    
    subgraph "Audio Processing"
        UVR5["UVR5 Module"]
        FFmpeg["FFmpeg"]
    end
    
    subgraph "Training System"
        Preprocess["Data\nPreprocessing"]
        ExtractFeatures["Feature\nExtraction"]
        Train["Model\nTraining"]
        IndexBuilder["Index\nBuilding"]
    end
    
    subgraph "Model Management"
        ModelOps["Checkpoint\nOperations"]
    end
    
    WebUI --> VC
    WebUI --> UVR5
    WebUI --> Preprocess
    WebUI --> ExtractFeatures
    WebUI --> Train
    WebUI --> IndexBuilder
    WebUI --> ModelOps
    
    VC --> HuBERT
    VC --> F0
    VC --> IndexRetrieval
```

Sources: [infer-web.py:8-15](), [infer-web.py:53-54]()

## Interface Structure

The Web UI is organized into several tabs, each focused on a specific aspect of the RVC system:

### 1. Model Inference Tab

This tab provides options for single audio file voice conversion. Users can select a voice model, adjust pitch, select feature index files, choose pitch extraction methods, and configure other conversion parameters.

```mermaid
graph TD
    subgraph "Model Inference Tab"
        AudioInput["Audio Input"]
        ModelSelector["Voice Model\nSelector"]
        F0Method["Pitch Extraction\nMethod Selector"]
        PitchAdjustment["Pitch Adjustment"]
        IndexSelector["Feature Index\nSelector"]
        
        ProtectParam["Protection Level\n(for consonants/breathing)"]
        EnvelopeParam["Volume Envelope\nMix Rate"]
        ResampleParam["Output\nResample Rate"]
        
        ConvertButton["Convert\nButton"]
        
        AudioOutput["Audio Output"]
        InfoOutput["Information\nOutput"]
    end
    
    AudioInput --> ConvertButton
    ModelSelector --> ConvertButton
    F0Method --> ConvertButton
    PitchAdjustment --> ConvertButton
    IndexSelector --> ConvertButton
    ProtectParam --> ConvertButton
    EnvelopeParam --> ConvertButton
    ResampleParam --> ConvertButton
    
    ConvertButton --> |"vc.vc_single()"| Process
    Process --> AudioOutput
    Process --> InfoOutput
```

Sources: [infer-web.py:817-867](), [infer-web.py:876-946]()

### 2. Batch Processing Tab

This tab allows users to convert multiple audio files in a batch. It provides similar options to the single inference tab but is designed for processing folders of audio files.

```mermaid
graph TD
    subgraph "Batch Processing Tab"
        InputFolder["Input Folder"]
        OutputFolder["Output Folder"]
        ModelSelector["Voice Model\nSelector"]
        F0Method["Pitch Extraction\nMethod"]
        PitchAdjustment["Pitch Adjustment"]
        IndexSelector["Feature Index\nSelector"]
        
        FormatSelector["Output Format\nSelector"]
        ProtectParam["Protection Level"]
        EnvelopeParam["Volume Envelope\nMix Rate"]
        ResampleParam["Output\nResample Rate"]
        
        ProcessButton["Process\nButton"]
        
        StatusOutput["Process Status\nOutput"]
    end
    
    InputFolder --> ProcessButton
    OutputFolder --> ProcessButton
    ModelSelector --> ProcessButton
    F0Method --> ProcessButton
    PitchAdjustment --> ProcessButton
    IndexSelector --> ProcessButton
    FormatSelector --> ProcessButton
    ProtectParam --> ProcessButton
    EnvelopeParam --> ProcessButton
    ResampleParam --> ProcessButton
    
    ProcessButton --> |"vc.vc_multi()"| BatchProcess
    BatchProcess --> StatusOutput
```

Sources: [infer-web.py:968-1067]()

### 3. Training Tab

The training tab provides a comprehensive interface for training new voice models. It includes steps for data preprocessing, feature extraction, model training, and index creation.

```mermaid
graph TD
    subgraph "Training Tab"
        ExperimentName["Experiment Name"]
        TrainingSet["Training Dataset\nDirectory"]
        SamplingRate["Sampling Rate"]
        PitchGuidance["Use Pitch\nGuidance"]
        SpeakerID["Speaker ID"]
        PretrainedModel["Pretrained Model\nSelection"]
        BatchSize["Batch Size"]
        EpochSettings["Epoch Settings"]
        
        PreprocessButton["Preprocess\nButton"]
        ExtractFeaturesButton["Extract Features\nButton"]
        TrainButton["Train Model\nButton"]
        IndexButton["Train Index\nButton"]
        OneClickButton["One-Click\nTraining Button"]
        
        LogOutput["Training Log\nOutput"]
    end
    
    ExperimentName --> OneClickButton
    TrainingSet --> OneClickButton
    SamplingRate --> OneClickButton
    PitchGuidance --> OneClickButton
    SpeakerID --> OneClickButton
    PretrainedModel --> OneClickButton
    BatchSize --> OneClickButton
    EpochSettings --> OneClickButton
    
    OneClickButton --> |"train1key()"| FullTrainingPipeline
    FullTrainingPipeline --> LogOutput
    
    ExperimentName --> PreprocessButton
    TrainingSet --> PreprocessButton
    SamplingRate --> PreprocessButton
    PreprocessButton --> |"preprocess_dataset()"| DataPreprocess
    DataPreprocess --> LogOutput
    
    ExperimentName --> ExtractFeaturesButton
    PitchGuidance --> ExtractFeaturesButton
    ExtractFeaturesButton --> |"extract_f0_feature()"| FeatureExtract
    FeatureExtract --> LogOutput
    
    ExperimentName --> TrainButton
    SamplingRate --> TrainButton
    PitchGuidance --> TrainButton
    SpeakerID --> TrainButton
    PretrainedModel --> TrainButton
    BatchSize --> TrainButton
    EpochSettings --> TrainButton
    TrainButton --> |"click_train()"| ModelTraining
    ModelTraining --> LogOutput
    
    ExperimentName --> IndexButton
    IndexButton --> |"train_index()"| IndexTraining
    IndexTraining --> LogOutput
```

Sources: [infer-web.py:1154-1224](), [infer-web.py:218-254](), [infer-web.py:258-395](), [infer-web.py:465-612](), [infer-web.py:615-711](), [infer-web.py:714-778]()

### 4. Model Management Tab

The model management tab provides utilities for manipulating model checkpoints, including merging models, extracting smaller models, and viewing model information.

```mermaid
graph TD
    subgraph "Model Management Tab"
        ModelSelector1["Model A\nSelector"]
        ModelSelector2["Model B\nSelector"]
        MergeRatio["Merge Ratio"]
        ExportPath["Export Path"]
        
        MergeButton["Merge Models\nButton"]
        ExtractButton["Extract Small\nModel Button"]
        InfoButton["Model Info\nButton"]
        OnnxButton["Export ONNX\nButton"]
        
        OutputInfo["Operation\nStatus Output"]
    end
    
    ModelSelector1 --> MergeButton
    ModelSelector2 --> MergeButton
    MergeRatio --> MergeButton
    ExportPath --> MergeButton
    MergeButton --> |"merge()"| MergeOperation
    MergeOperation --> OutputInfo
    
    ModelSelector1 --> ExtractButton
    ExportPath --> ExtractButton
    ExtractButton --> |"extract_small_model()"| ExtractOperation
    ExtractOperation --> OutputInfo
    
    ModelSelector1 --> InfoButton
    InfoButton --> |"show_info()"| InfoOperation
    InfoOperation --> OutputInfo
    
    ModelSelector1 --> OnnxButton
    ExportPath --> OnnxButton
    OnnxButton --> |"export_onnx()"| OnnxOperation
    OnnxOperation --> OutputInfo
```

Sources: [infer-web.py:1385-1563](), [infer-web.py:181-185]()

### 5. UVR5 Audio Separation Tab

This tab provides an interface for the UVR5 vocal separation functionality, allowing users to separate vocals from instrumental tracks.

```mermaid
graph TD
    subgraph "UVR5 Audio Separation Tab"
        InputPath["Input Audio\nPath"]
        OutputPath["Output\nDirectory"]
        ModelType["UVR5 Model\nType"]
        WindowSize["Window Size"]
        AggregateSize["Aggregate Size"]
        
        SeperateButton["Separate\nButton"]
        
        ProcessOutput["Processing\nStatus Output"]
    end
    
    InputPath --> SeperateButton
    OutputPath --> SeperateButton
    ModelType --> SeperateButton
    WindowSize --> SeperateButton
    AggregateSize --> SeperateButton
    
    SeperateButton --> |"uvr()"| SeparationProcess
    SeparationProcess --> ProcessOutput
```

Sources: [infer-web.py:1068-1153]()

## Initialization and Setup

When the Web UI is launched, it performs several initialization steps to prepare the environment for voice conversion tasks:

1. **Environment Setup**: Configures paths, temporary directories, and logging
2. **GPU Detection**: Identifies available CUDA-capable GPUs and their specifications
3. **Model Discovery**: Scans directories for available voice models and index files
4. **Interface Creation**: Builds the Gradio web interface with all tabs and components

```mermaid
sequenceDiagram
    participant User
    participant WebUI as "infer-web.py"
    participant Config as "Config"
    participant VC as "VC Module"
    participant UVR as "UVR5 Module"
    participant I18n as "i18n Module"
    participant CUDA as "CUDA System"
    
    User->>WebUI: Launch application
    WebUI->>Config: Load configuration
    WebUI->>I18n: Initialize i18n
    WebUI->>VC: Initialize VC module
    WebUI->>UVR: Initialize UVR module
    WebUI->>CUDA: Check GPU availability
    CUDA-->>WebUI: Return GPU information
    WebUI->>WebUI: Scan for models and indices
    WebUI->>WebUI: Build web interface
    WebUI-->>User: Display interface
```

Sources: [infer-web.py:1-66](), [infer-web.py:67-120](), [infer-web.py:133-157]()

## User Workflow

The typical workflow for a user interacting with the Web UI involves the following steps:

### Voice Conversion Workflow

```mermaid
sequenceDiagram
    participant User
    participant WebUI as "Web UI"
    participant VC as "VC Module"
    
    User->>WebUI: Select voice model
    User->>WebUI: Configure conversion parameters
    User->>WebUI: Provide input audio
    User->>WebUI: Click 'Convert' button
    WebUI->>VC: Send conversion request
    VC->>VC: Extract features from input audio
    VC->>VC: Retrieve features using index
    VC->>VC: Perform voice conversion
    VC-->>WebUI: Return converted audio
    WebUI-->>User: Display and play converted audio
```

Sources: [infer-web.py:817-947]()

### Training Workflow

```mermaid
sequenceDiagram
    participant User
    participant WebUI as "Web UI"
    participant Preprocess as "Preprocess Module"
    participant Feature as "Feature Extraction"
    participant Train as "Training Module"
    participant Index as "Index Builder"
    
    User->>WebUI: Provide training dataset
    User->>WebUI: Configure training parameters
    User->>WebUI: Click 'One-Click Training' button
    
    WebUI->>Preprocess: Preprocess dataset
    Preprocess-->>WebUI: Update log
    
    WebUI->>Feature: Extract pitch and features
    Feature-->>WebUI: Update log
    
    WebUI->>Train: Train model
    Train-->>WebUI: Update log
    
    WebUI->>Index: Build feature index
    Index-->>WebUI: Update log
    
    WebUI-->>User: Display completion status
```

Sources: [infer-web.py:714-778]()

## Key Functions and Components

### Voice Conversion (VC) Module

The VC module is the core component that handles the voice conversion process. It takes an input audio file, extracts features, performs pitch adjustments, and generates the converted audio.

Main functions in the VC module called by the Web UI:

1. `vc_single`: Converts a single audio file
2. `vc_multi`: Converts multiple audio files in batch mode

Sources: [infer-web.py:948-967](), [infer-web.py:1076-1132]()

### Training Pipeline

The training pipeline consists of several steps:

1. **Data Preprocessing**: Slices and normalizes audio files
2. **Feature Extraction**: Extracts HuBERT features and F0 (pitch) information
3. **Model Training**: Trains the generator and discriminator networks
4. **Index Building**: Creates a searchable index of features for inference

The Web UI provides interfaces for performing each step individually or automatically in sequence.

Sources: [infer-web.py:218-254](), [infer-web.py:258-395](), [infer-web.py:465-612](), [infer-web.py:615-711]()

### UVR5 Audio Separation

The UVR5 module provides tools for separating vocals from instrumental tracks in music. This functionality is useful for preparing training data or processing audio for voice conversion.

Sources: [infer-web.py:1068-1153]()

### Model Management

The Web UI provides several tools for managing voice conversion models:

1. **Model Merging**: Combines two models with a specified ratio
2. **Model Extraction**: Creates smaller, optimized models from full checkpoints
3. **Model Information**: Displays details about a model's parameters and configuration
4. **ONNX Export**: Exports models to the ONNX format for deployment

Sources: [infer-web.py:1385-1563](), [infer-web.py:181-185]()

## Internationalization

The Web UI includes comprehensive internationalization support, allowing the interface to be displayed in multiple languages. The language is automatically detected based on the system locale.

Sources: [infer-web.py:16](), [infer-web.py:65]()

## Technical Implementation

The Web UI is implemented using Gradio, which provides a convenient way to create web interfaces for machine learning models. The interface is defined as a series of tabs, each containing input components (sliders, dropdowns, text inputs) and output components (text areas, audio players).

Each interface component is connected to a Python function that processes the inputs and returns outputs. Gradio handles the web server, JavaScript interface, and communication between the browser and the Python backend.

```mermaid
graph TD
    subgraph "WebUI Architecture"
        Server["Gradio Server"]
        Frontend["Web Browser\nInterface"]
        Backend["Python\nBackend"]
        
        Models["Voice Models\n(.pth files)"]
        Indices["Feature Indices\n(.index files)"]
        
        Config["Configuration"]
        I18n["Internationalization"]
    end
    
    Frontend <--> |"HTTP/WebSocket"| Server
    Server <--> |"Function Calls"| Backend
    
    Backend --> |"Load"| Models
    Backend --> |"Load"| Indices
    Backend --> |"Use"| Config
    Backend --> |"Use"| I18n
```

Sources: [infer-web.py:21-31](), [infer-web.py:809-1704]()

## Conclusion

The Web UI provides a comprehensive and user-friendly interface for interacting with the Retrieval-based Voice Conversion system. It allows users to convert voices, train models, manage checkpoints, and separate audio components, all through a convenient web interface.

The modular design of the interface makes it easy to navigate and use, while the underlying Python code handles the complex processing required for high-quality voice conversion.

---

# Page: Real-time GUI

# Real-time GUI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/config.json](configs/config.json)
- [environment_dml.yaml](environment_dml.yaml)
- [gui_v1.py](gui_v1.py)
- [infer/lib/infer_pack/models.py](infer/lib/infer_pack/models.py)
- [tools/rvc_for_realtime.py](tools/rvc_for_realtime.py)

</details>



This page documents the Real-time GUI component of the Retrieval-based Voice Conversion WebUI, which provides a low-latency interface for voice conversion in real-time applications. While the main [Web UI](#2.1) focuses on comprehensive features for training, batch conversion, and model management, the Real-time GUI specifically addresses use cases that require immediate voice conversion with minimal latency.

## 1. Overview

The Real-time GUI offers a streamlined interface focused on real-time voice transformation. It processes incoming audio from a microphone or audio input device, applies the selected voice conversion model, and outputs the result with minimal delay, making it suitable for live streaming, voice chats, or other interactive applications.

```mermaid
graph TD
    User["User"] --> |"Speaks into\nmicrophone"| GUI["Real-time GUI\n(gui_v1.py)"]
    GUI --> |"Captures audio\nin blocks"| Processing["Audio Processing Pipeline"]
    Processing --> |"Extracts\nfeatures"| Conversion["Voice Conversion"]
    Conversion --> |"Generates\noutput audio"| GUI
    GUI --> |"Plays converted\nvoice"| Speaker["Speaker Output"]
    
    subgraph "Core Components"
        Processing
        Conversion
    end
```

Sources: [gui_v1.py:137-150](). [gui_v1.py:843-854]()

## 2. System Architecture

The Real-time GUI is built as a standalone application separate from the main web interface. It consists of multiple interconnected components that handle audio input/output, feature extraction, and voice conversion in a pipeline fashion.

```mermaid
graph TD
    GUI["GUI Class\n(gui_v1.py)"] --> Config["GUIConfig\nSettings Management"]
    GUI --> AudioDevices["Audio Device\nManagement"]
    GUI --> Stream["Audio Stream\n(sounddevice)"]
    
    Stream --> Callback["audio_callback\nMethod"]
    Callback --> VAD["Voice Activity\nDetection"]
    Callback --> VC["Voice Conversion\nPipeline"]
    
    GUI --> RVC["RVC Class\n(rvc_for_realtime.py)"]
    RVC --> HuBERT["HuBERT Model\nFeature Extraction"]
    RVC --> F0["F0 Extraction\n(RMVPE/FCPE/PM/Harvest/Crepe)"]
    RVC --> Index["FAISS Index\nFeature Retrieval"]
    RVC --> Synthesizer["Neural Synthesizer\n(models.py)"]
    
    VC --> RVC
    RVC --> VC
    VC --> CrossFade["Cross-fade\nSOLA Algorithm"]
```

Sources: [gui_v1.py:114-136](). [gui_v1.py:707-720](). [tools/rvc_for_realtime.py:47-193]()

### 2.1 Key Components

The Real-time GUI system consists of several key components:

1. **GUI Interface**: Manages user interaction, settings, and displays status information
2. **Audio Stream Management**: Handles audio device setup and real-time input/output streams
3. **RVC Model**: Core voice conversion functionality with feature extraction and synthesis
4. **Audio Processing Pipeline**: Processes audio in chunks, applying necessary transformations

#### GUI Class Hierarchy

| Class | File | Purpose |
|-------|------|---------|
| `GUI` | gui_v1.py | Main interface class, manages the application lifecycle |
| `GUIConfig` | gui_v1.py | Stores and manages user configuration settings |
| `RVC` | tools/rvc_for_realtime.py | Handles voice conversion model and inference |
| `Harvest` | gui_v1.py | Multiprocessing worker for F0 extraction |

Sources: [gui_v1.py:50-72](). [gui_v1.py:114-136](). [gui_v1.py:137-150](). [tools/rvc_for_realtime.py:47-60]()

## 3. Interface and Controls

The GUI provides a comprehensive set of controls organized into logical sections for managing the voice conversion process:

```mermaid
graph TD
    MainWindow["Real-time GUI Window"] --> ModelLoading["Model Loading Section"]
    MainWindow --> AudioDevices["Audio Device Section"]
    MainWindow --> GeneralSettings["General Settings Section"]
    MainWindow --> PerformanceSettings["Performance Settings Section"]
    MainWindow --> Controls["Control Section"]
    
    ModelLoading --> ModelPath[".pth Model Selection"]
    ModelLoading --> IndexPath[".index File Selection"]
    
    AudioDevices --> HostAPI["Audio Host API"]
    AudioDevices --> InputDevice["Input Device Selection"]
    AudioDevices --> OutputDevice["Output Device Selection"]
    AudioDevices --> SampleRateMode["Sample Rate Mode"]
    
    GeneralSettings --> ThresholdSlider["Response Threshold"]
    GeneralSettings --> PitchSlider["Pitch Adjustment"]
    GeneralSettings --> GenderSlider["Gender Factor/Formant"]
    GeneralSettings --> IndexRateSlider["Index Rate"]
    GeneralSettings --> LoudnessSlider["Loudness Factor"]
    GeneralSettings --> F0Method["F0 Algorithm Selection"]
    
    PerformanceSettings --> BlockTimeSlider["Sampling Length"]
    PerformanceSettings --> ProcessSlider["harvest Process Count"]
    PerformanceSettings --> CrossfadeSlider["Fade-in/out Length"]
    PerformanceSettings --> ExtraTimeSlider["Extra Inference Time"]
    PerformanceSettings --> NoiseOptions["Noise Reduction Options"]
    PerformanceSettings --> PhaseVocoder["Phase Vocoder Option"]
    
    Controls --> StartButton["Start Conversion"]
    Controls --> StopButton["Stop Conversion"]
    Controls --> ModeSelector["Input Monitor/Output Conversion"]
    Controls --> Metrics["Latency & Processing Time"]
```

Sources: [gui_v1.py:227-530]()

### 3.1 Model Settings

The top section allows loading the voice conversion model (.pth file) and its corresponding feature index (.index file). These files define the target voice for conversion.

Sources: [gui_v1.py:229-258]()

### 3.2 Audio Device Settings

This section provides options for configuring audio input and output:

- Host API selection (e.g., MME, WASAPI, ASIO)
- Exclusive WASAPI mode option (for lower latency on Windows)
- Input device selection
- Output device selection
- Sample rate mode (model's sample rate or device sample rate)

Sources: [gui_v1.py:260-320]()

### 3.3 General Settings

Controls for voice conversion quality and characteristics:

- Response threshold: Sets the volume level to trigger voice conversion
- Pitch adjustment: Changes the output pitch (semitones)
- Gender factor/voice thickness: Adjusts formant shifting for gender characteristics
- Index rate: Controls the blend between extracted and retrieved features
- Loudness factor: Adjusts the volume transfer from input to output
- F0 algorithm: Selection of pitch extraction methods (PM, Harvest, Crepe, RMVPE, FCPE)

Sources: [gui_v1.py:322-419]()

### 3.4 Performance Settings

Settings that affect processing performance and latency:

- Sampling length: Size of audio blocks for processing (smaller = lower latency but less stable)
- Harvest process count: Number of CPU cores for parallel pitch extraction
- Fade-in/out length: Crossfade time between audio blocks
- Extra inference time: Additional buffer time for processing
- Noise reduction options: For input and output audio
- Phase vocoder option: Alternative algorithm for improved sound quality

Sources: [gui_v1.py:420-507]()

### 3.5 Control Section

Buttons and status displays:

- Start/Stop conversion buttons
- Mode selection (Input monitoring or Output conversion)
- Algorithm delay display (in milliseconds)
- Inference time display (processing time)

Sources: [gui_v1.py:508-529]()

## 4. Real-time Audio Processing Pipeline

The real-time processing occurs in the `audio_callback` method, which is called by the audio stream for each block of audio data.

```mermaid
flowchart TD
    Input["Input Audio Block"] --> RMS["Calculate RMS Level"]
    RMS --> ThresholdCheck{"Above Threshold?"}
    
    ThresholdCheck -->|"No"| GenerateSilence["Generate Silence"]
    ThresholdCheck -->|"Yes"| InputNR{"Input Noise\nReduction?"}
    
    InputNR -->|"Yes"| NoiseReduce["Apply Noise Gate"]
    InputNR -->|"No"| SkipNR["Skip Noise Reduction"]
    
    NoiseReduce --> ShiftBuffer["Shift Input Buffer"]
    SkipNR --> ShiftBuffer
    
    ShiftBuffer --> Resample["Resample to 16kHz"]
    Resample --> InferVC["Call RVC.infer()"]
    
    InferVC --> F0Extract["Extract F0/Pitch"]
    InferVC --> FeatureExtract["Extract Content Features"]
    InferVC --> IndexSearch["Search Feature Index\n(if enabled)"]
    InferVC --> Synthesize["Neural Synthesis"]
    
    Synthesize --> OutputNR{"Output Noise\nReduction?"}
    
    OutputNR -->|"Yes"| OutputNoiseReduce["Apply Output Noise Gate"]
    OutputNR -->|"No"| SkipOutputNR["Skip Noise Reduction"]
    
    OutputNoiseReduce --> Crossfade["Apply SOLA Crossfade"]
    SkipOutputNR --> Crossfade
    
    GenerateSilence --> Crossfade
    
    Crossfade --> OutputBuffer["Write to Output Buffer"]
    OutputBuffer --> Output["Output Audio Block"]
```

Sources: [gui_v1.py:848-913](). [tools/rvc_for_realtime.py:347-445]()

### 4.1 Voice Activity Detection

The system uses RMS (Root Mean Square) energy level detection to determine when the user is speaking. When the RMS level is below the threshold, the system generates silence to conserve processing power.

Sources: [gui_v1.py:857-881]()

### 4.2 Audio Buffer Management

The system maintains several buffers for managing audio data:

| Buffer | Purpose |
|--------|---------|
| `input_wav` | Stores raw input audio samples |
| `input_wav_denoise` | Stores noise-reduced input audio |
| `input_wav_res` | Stores resampled input audio (16kHz) |
| `sola_buffer` | Stores previous output for crossfading |
| `output_buffer` | Stores final output audio |

Sources: [gui_v1.py:761-781]()

### 4.3 SOLA Crossfading

The system uses Synchronous Overlap-Add (SOLA) algorithm to smooth transitions between consecutive audio blocks, reducing artifacts at block boundaries.

Sources: [gui_v1.py:26-47](). [gui_v1.py:795-799]()

## 5. Voice Conversion Process

The voice conversion process is handled by the `RVC` class, which implements the retrieval-based voice conversion algorithm.

```mermaid
sequenceDiagram
    participant GUI as GUI
    participant RVC as RVC Class
    participant HuBERT as HuBERT Model
    participant F0 as F0 Extractor
    participant FAISS as FAISS Index
    participant NSF as Neural Synthesizer
    
    GUI->>RVC: input_wav, block_frame, skip_head, return_length, f0method
    RVC->>HuBERT: Extract features from input_wav
    HuBERT->>RVC: Content features
    
    alt Index search enabled (index_rate > 0)
        RVC->>FAISS: Search for similar features
        FAISS->>RVC: Retrieved features
        RVC->>RVC: Blend original and retrieved features
    end
    
    RVC->>F0: Extract F0 from input_wav with selected method
    F0->>RVC: Pitch information
    
    RVC->>NSF: Features, pitch, speaker embedding
    NSF->>RVC: Synthesized audio
    RVC->>GUI: return converted audio
```

Sources: [tools/rvc_for_realtime.py:347-445](). [infer/lib/infer_pack/models.py:746-776]()

### 5.1 Feature Extraction

Content features are extracted using a pre-trained HuBERT model, which captures the linguistic and acoustic characteristics of the speech.

Sources: [tools/rvc_for_realtime.py:101-116](). [tools/rvc_for_realtime.py:356-372]()

### 5.2 Pitch Extraction

Pitch information (F0) is extracted using one of several algorithms:

- **FCPE** (Fast Context-based Pitch Estimation): Default, balances speed and accuracy
- **RMVPE** (Robust Mixed Voice Pitch Estimation): High accuracy but more resource-intensive
- **Crepe**: Neural network-based with good accuracy but higher GPU usage
- **Parselmouth (PM)**: Based on Praat, fast with moderate accuracy
- **Harvest**: From WORLD vocoder, good quality but slower

Sources: [tools/rvc_for_realtime.py:218-345]()

### 5.3 Feature Retrieval

If index search is enabled (index_rate > 0), the system searches a pre-built FAISS index for features similar to the extracted ones, which helps reduce tone leakage from the source voice.

Sources: [tools/rvc_for_realtime.py:373-398]()

### 5.4 Neural Synthesis

The neural synthesizer generates the final audio by combining the content features, pitch information, and speaker embedding from the target voice.

Sources: [tools/rvc_for_realtime.py:416-437](). [infer/lib/infer_pack/models.py:523-565]()

## 6. Performance Considerations

### 6.1 Latency Sources

Total latency in the system comes from several sources:

1. **Device latency**: Hardware audio input/output buffer latency
2. **Block time**: Size of audio chunks processed (larger = more latency)
3. **Processing time**: Time taken for feature extraction and synthesis
4. **Crossfade time**: Time for smoothing between consecutive blocks

Sources: [gui_v1.py:605-615]()

### 6.2 Optimizing Performance

To achieve lower latency:

- Use smaller block times (0.1-0.2s recommended)
- Select faster F0 methods (FCPE or PM for lowest latency)
- Disable index search when low latency is critical
- Use exclusive WASAPI mode on Windows if available
- Reduce crossfade length (but may introduce artifacts)

Sources: [gui_v1.py:420-505]()

### 6.3 Hardware Considerations

The system automatically selects the appropriate device (CUDA for NVIDIA GPUs, ROCm/DirectML for AMD GPUs, or CPU) based on availability. Real-time performance is best on GPU devices, especially for the more intensive algorithms like RMVPE or Crepe.

Sources: [tools/rvc_for_realtime.py:99-109](). [tools/rvc_for_realtime.py:290-295]()

## 7. Implementation Details

### 7.1 GUI Framework

The GUI is built using FreeSimpleGUI (a fork of PySimpleGUI), which provides a simple way to create user interfaces with Python.

Sources: [gui_v1.py:87-90]()

### 7.2 Audio Library

Audio device management and streaming are handled by the `sounddevice` library, which provides a cross-platform way to work with audio devices.

Sources: [gui_v1.py:88-89](). [gui_v1.py:830-837]()

### 7.3 Multi-processing

F0 extraction using the Harvest algorithm is parallelized across multiple CPU cores to improve performance.

Sources: [gui_v1.py:50-72](). [gui_v1.py:106-112](). [tools/rvc_for_realtime.py:245-287]()

## 8. Usage Guide

1. **Select Models**: Choose a trained .pth model file and corresponding .index file
2. **Configure Audio Devices**: Select appropriate input and output devices
3. **Adjust Settings**: Set pitch, formant, threshold, and other parameters
4. **Start Conversion**: Click "Start Audio Conversion" to begin
5. **Monitor Performance**: Check the delay time and adjust settings if needed
6. **Stop Conversion**: Click "Stop Audio Conversion" when finished

Sources: [gui_v1.py:533-653]()

### 8.1 Typical Settings by Use Case

| Use Case | Block Time | F0 Method | Index Rate | Noise Reduction |
|----------|------------|-----------|------------|-----------------|
| Low Latency Gaming | 0.1-0.15s | FCPE/PM | 0 | Input only |
| Streaming | 0.2-0.3s | FCPE/RMVPE | 0.3-0.5 | Input & Output |
| High Quality Recording | 0.3-0.5s | RMVPE | 0.6-1.0 | Output only |

Sources: [gui_v1.py:323-506]()

## 9. Conclusion

The Real-time GUI provides a dedicated interface for low-latency voice conversion, making it suitable for interactive applications where immediate voice transformation is required. By offering extensive customization options, it balances between conversion quality and processing latency to meet various user requirements.

---

# Page: Voice Conversion System

# Voice Conversion System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/en/README.en.md](docs/en/README.en.md)
- [docs/fr/README.fr.md](docs/fr/README.fr.md)
- [docs/jp/README.ja.md](docs/jp/README.ja.md)
- [docs/kr/Changelog_KO.md](docs/kr/Changelog_KO.md)
- [docs/kr/README.ko.han.md](docs/kr/README.ko.han.md)
- [docs/kr/README.ko.md](docs/kr/README.ko.md)
- [docs/pt/README.pt.md](docs/pt/README.pt.md)
- [docs/tr/README.tr.md](docs/tr/README.tr.md)
- [infer-web.py](infer-web.py)
- [infer/modules/vc/__init__.py](infer/modules/vc/__init__.py)
- [infer/modules/vc/modules.py](infer/modules/vc/modules.py)
- [infer/modules/vc/pipeline.py](infer/modules/vc/pipeline.py)
- [infer/modules/vc/utils.py](infer/modules/vc/utils.py)

</details>



## Purpose and Scope

The Voice Conversion System is the core component of Retrieval-based Voice Conversion WebUI, responsible for transforming input audio to match the voice characteristics of a target speaker. It implements a retrieval-based approach that replaces input features with training set features to minimize tone leakage. This page explains the system architecture, components, and workflow, focusing on the inference process. For training models, see [Training Pipeline](#4). For using the web interface, see [Web UI](#2.1).

## System Architecture

The Voice Conversion System consists of several interconnected components that process audio data through various transformation stages.

### High-Level Architecture

```mermaid
flowchart TD
    subgraph "Voice Conversion System"
        VC["VC Class"]
        Pipeline["Pipeline Class"]
        Utils["Utility Functions"]
        
        VC -->|"Uses"| Pipeline
        VC -->|"Uses"| Utils
        Pipeline -->|"Uses"| Utils
    end
    
    subgraph "External Models"
        Hubert["Hubert Model"]
        Synthesizer["Neural Vocoder Models"]
        F0Extractors["F0 Extraction Modules"]
        FAISSIndex["FAISS Index"]
    end
    
    VC -->|"Loads"| Hubert
    VC -->|"Loads"| Synthesizer
    Pipeline -->|"Uses"| F0Extractors
    Pipeline -->|"Uses"| FAISSIndex
    
    Audio["Input Audio"] -->|"Process"| VC
    VC -->|"Returns"| ConvertedAudio["Converted Audio"]
```

Sources: [infer/modules/vc/modules.py](infer/modules/vc/modules.py), [infer/modules/vc/pipeline.py](infer/modules/vc/pipeline.py), [infer/modules/vc/utils.py](infer/modules/vc/utils.py)

### Component Interaction

```mermaid
sequenceDiagram
    participant User
    participant VC as "VC Class"
    participant Pipeline as "Pipeline Class"
    participant Hubert as "Hubert Model"
    participant F0 as "F0 Extractor"
    participant FAISS as "FAISS Index"
    participant Vocoder as "Neural Vocoder"
    
    User->>VC: vc_single(sid, input_audio_path, ...)
    VC->>VC: Load model if not loaded
    VC->>Hubert: Load Hubert if not loaded
    VC->>Pipeline: pipeline(hubert_model, net_g, sid, audio, ...)
    
    Pipeline->>FAISS: Read index if provided
    Pipeline->>Pipeline: Preprocess audio
    Pipeline->>F0: Extract F0/pitch data
    F0-->>Pipeline: Return pitch information
    
    Pipeline->>Hubert: Extract features
    Hubert-->>Pipeline: Return feature vector
    
    alt If index and index_rate > 0
        Pipeline->>FAISS: Search features in index
        FAISS-->>Pipeline: Return retrieved features
        Pipeline->>Pipeline: Mix original and retrieved features
    end
    
    Pipeline->>Pipeline: Apply voice protection if enabled
    Pipeline->>Vocoder: Convert audio
    Vocoder-->>Pipeline: Return converted audio
    
    Pipeline->>Pipeline: Post-process audio
    Pipeline-->>VC: Return processed audio
    VC-->>User: Return output audio and info
```

Sources: [infer/modules/vc/modules.py:146-225](infer/modules/vc/modules.py:146-225), [infer/modules/vc/pipeline.py:281-457](infer/modules/vc/pipeline.py:281-457)

## Core Components

### VC Class

The `VC` class in [infer/modules/vc/modules.py](infer/modules/vc/modules.py) serves as the main interface for voice conversion operations. It handles model loading, management, and provides methods for single and batch conversion.

Key methods:

| Method | Purpose | Key Parameters |
|--------|---------|----------------|
| `get_vc(sid, ...)` | Loads the voice model for a specified speaker ID | `sid`: Speaker ID |
| `vc_single(...)` | Converts a single audio file | `sid`, `input_audio_path`, `f0_up_key`, `f0_method`, etc. |
| `vc_multi(...)` | Batch converts multiple audio files | `sid`, `dir_path`, `paths`, `f0_method`, etc. |

When a model is loaded via `get_vc()`, the appropriate neural vocoder is selected based on the model version and F0 support:

```mermaid
flowchart TD
    LoadModel["Load Model Checkpoint"] --> CheckVersion{"Check Version"}
    CheckVersion -->|"v1"| CheckF0_v1{"Check if_f0"}
    CheckVersion -->|"v2"| CheckF0_v2{"Check if_f0"}
    
    CheckF0_v1 -->|"if_f0=1"| SynthV1F0["SynthesizerTrnMs256NSFsid"]
    CheckF0_v1 -->|"if_f0=0"| SynthV1NoF0["SynthesizerTrnMs256NSFsid_nono"]
    
    CheckF0_v2 -->|"if_f0=1"| SynthV2F0["SynthesizerTrnMs768NSFsid"]
    CheckF0_v2 -->|"if_f0=0"| SynthV2NoF0["SynthesizerTrnMs768NSFsid_nono"]
```

Sources: [infer/modules/vc/modules.py:36-144](infer/modules/vc/modules.py:36-144)

### Pipeline Class

The `Pipeline` class in [infer/modules/vc/pipeline.py](infer/modules/vc/pipeline.py) handles the actual audio processing pipeline, including feature extraction, F0 extraction, and voice conversion.

Key methods:

| Method | Purpose | Key Parameters |
|--------|---------|----------------|
| `get_f0(...)` | Extracts pitch information | `input_audio_path`, `x`, `f0_up_key`, `f0_method`, etc. |
| `vc(...)` | Performs the core voice conversion | `model`, `net_g`, `sid`, `audio0`, `pitch`, etc. |
| `pipeline(...)` | Orchestrates the full conversion process | `model`, `net_g`, `sid`, `audio`, `f0_method`, etc. |

Sources: [infer/modules/vc/pipeline.py:65-457](infer/modules/vc/pipeline.py:65-457)

### Utility Functions

The [infer/modules/vc/utils.py](infer/modules/vc/utils.py) file contains utility functions supporting the voice conversion process:

| Function | Purpose |
|----------|---------|
| `get_index_path_from_model(sid)` | Finds the corresponding index file for a model |
| `load_hubert(config)` | Loads and configures the Hubert model for feature extraction |

Sources: [infer/modules/vc/utils.py:6-33](infer/modules/vc/utils.py:6-33)

## Voice Conversion Process

### Audio Processing Pipeline

```mermaid
flowchart LR
    Input["Input Audio"] --> Preprocess["Preprocess Audio"]
    Preprocess --> FeatExtract["Feature Extraction\n(Hubert)"]
    Preprocess --> F0Extract["F0 Extraction"]
    
    F0Extract --> F0Method{"F0 Method"}
    F0Method -->|"pm"| PM["Parselmouth"]
    F0Method -->|"harvest"| Harvest["PyWorld Harvest"]
    F0Method -->|"crepe"| Crepe["TorchCrepe"]
    F0Method -->|"rmvpe"| RMVPE["RMVPE Model"]
    
    PM & Harvest & Crepe & RMVPE --> ProcessedF0["Processed F0"]
    
    FeatExtract --> Features["Audio Features"]
    
    Features --> IndexRetrieval{"Index Retrieval"}
    IndexRetrieval -->|"If index provided"| RetrieveFeatures["Retrieve Features\nfrom FAISS Index"]
    IndexRetrieval -->|"No index"| NoRetrieve["Use Original Features"]
    
    RetrieveFeatures --> MixFeatures["Mix Retrieved and\nOriginal Features"]
    NoRetrieve --> OrigFeatures["Original Features"]
    
    MixFeatures & OrigFeatures --> Protection{"Voice Protection"}
    Protection -->|"protect < 0.5"| ApplyProtect["Apply Voice Protection"]
    Protection -->|"protect >= 0.5"| NoProtect["No Protection"]
    
    ProcessedF0 --> VoiceConversion["Voice Conversion\n(Neural Vocoder)"]
    ApplyProtect & NoProtect --> VoiceConversion
    
    VoiceConversion --> PostProcess["Post-Processing"]
    PostProcess --> Output["Converted Audio"]
```

Sources: [infer/modules/vc/pipeline.py:281-457](infer/modules/vc/pipeline.py:281-457)

### F0 Extraction Methods

The system supports multiple methods for extracting F0 (pitch) information from audio, each with different characteristics:

| Method | Implementation | Characteristics | Best For |
|--------|---------------|-----------------|----------|
| PM (Parselmouth) | `parselmouth.Sound(...)` | Fast but less accurate for non-song inputs | Song inputs |
| Harvest | `pyworld.harvest(...)` | Good for low frequencies but very slow | Low voices |
| Crepe | `torchcrepe.predict(...)` | High accuracy but GPU-intensive | When quality is critical |
| RMVPE | `RMVPE.infer_from_audio(...)` | Best quality, moderate GPU usage | General purpose |

Sources: [infer/modules/vc/pipeline.py:84-154](infer/modules/vc/pipeline.py:84-154), [README.md:53-54](README.md:53-54)

### Feature Retrieval

A key aspect of Retrieval-based Voice Conversion is replacing input audio features with features from the training set using a FAISS index. This process helps minimize tone leakage:

```mermaid
flowchart TD
    HubertFeatures["Hubert Features"] --> FAISSSearch["FAISS Search"]
    FAISSIndex["FAISS Index\n(Training Set Features)"] --> FAISSSearch
    FAISSSearch --> TopMatches["Top Matches"]
    TopMatches --> WeightedAverage["Weighted Average of Matches"]
    HubertFeatures --> FeatureMix["Feature Mixing"]
    WeightedAverage --> FeatureMix
    FeatureMix --> MixedFeatures["Mixed Features\n(Based on index_rate)"]
    MixedFeatures --> VoiceConversion["Neural Vocoder"]
```

Sources: [infer/modules/vc/pipeline.py:222-245](infer/modules/vc/pipeline.py:222-245), [README.md:48](README.md:48)

## Advanced Features

### Voice Protection

The system includes a voice protection feature that helps preserve unvoiced sounds and breaths to prevent artifacts like electrical tearing sounds:

```python
if protect < 0.5 and pitch is not None and pitchf is not None:
    pitchff = pitchf.clone()
    pitchff[pitchf > 0] = 1
    pitchff[pitchf < 1] = protect
    pitchff = pitchff.unsqueeze(-1)
    feats = feats * pitchff + feats0 * (1 - pitchff)
```

The `protect` parameter (range 0-0.5) controls the strength of protection, with lower values providing stronger protection but potentially reducing the index effect.

Sources: [infer/modules/vc/pipeline.py:260-266](infer/modules/vc/pipeline.py:260-266), [README.md:53](README.md:53)

### Volume Envelope Mixing

The system can mix the output volume envelope with the input's, which helps maintain the original volume dynamics:

```python
if rms_mix_rate != 1:
    audio_opt = change_rms(audio, 16000, audio_opt, tgt_sr, rms_mix_rate)
```

The `rms_mix_rate` parameter controls this feature, with values closer to 1 favoring the output envelope.

Sources: [infer/modules/vc/pipeline.py:443-444](infer/modules/vc/pipeline.py:443-444)

## Neural Vocoder Models

The system supports several neural vocoder models depending on the version and F0 support:

| Model Class | Version | F0 Support | Description |
|-------------|---------|------------|-------------|
| `SynthesizerTrnMs256NSFsid` | v1 | Yes | Original model with F0 support |
| `SynthesizerTrnMs256NSFsid_nono` | v1 | No | Original model without F0 support |
| `SynthesizerTrnMs768NSFsid` | v2 | Yes | Enhanced model with F0 support (768-dim features) |
| `SynthesizerTrnMs768NSFsid_nono` | v2 | No | Enhanced model without F0 support |

Sources: [infer/modules/vc/modules.py:109-127](infer/modules/vc/modules.py:109-127)

## Usage Examples

### Single Audio Conversion

```python
vc = VC(config)
info, audio = vc.vc_single(
    sid=0,                      # Speaker ID
    input_audio_path="input.wav",  # Input audio path
    f0_up_key=0,                # Pitch shift (semitones)
    f0_file=None,               # F0 file (optional)
    f0_method="rmvpe",          # F0 extraction method
    file_index="model.index",   # Index file path
    file_index2="",             # Alternative index path
    index_rate=0.75,            # Index rate
    filter_radius=3,            # Filter radius
    resample_sr=0,              # Resample rate (0 for no resampling)
    rms_mix_rate=0.25,          # RMS mix rate
    protect=0.33                # Voice protection
)
```

### Batch Conversion

```python
vc = VC(config)
for info in vc.vc_multi(
    sid=0,                      # Speaker ID
    dir_path="input_dir",       # Input directory
    opt_root="output_dir",      # Output directory
    paths=[],                   # List of paths (if dir_path is empty)
    f0_up_key=0,                # Pitch shift (semitones)
    f0_method="rmvpe",          # F0 extraction method
    file_index="model.index",   # Index file path
    file_index2="",             # Alternative index path
    index_rate=0.75,            # Index rate
    filter_radius=3,            # Filter radius
    resample_sr=0,              # Resample rate (0 for no resampling)
    rms_mix_rate=0.25,          # RMS mix rate
    protect=0.33,               # Voice protection
    format1="wav"               # Output format
):
    print(info)
```

Sources: [infer/modules/vc/modules.py:146-225](infer/modules/vc/modules.py:146-225), [infer/modules/vc/modules.py:227-304](infer/modules/vc/modules.py:227-304)

## Integration in the Larger System

The Voice Conversion System is used by both the main WebUI and the Real-time GUI interfaces:

```mermaid
flowchart TD
    User[User] --> WebUI["WebUI Interface\n(infer-web.py)"]
    User --> RealTimeGUI["Real-time GUI\n(gui_v1.py)"]
    
    WebUI --> VC["Voice Conversion System\n(VC Class)"]
    RealTimeGUI --> VC
    
    VC --> HubertFeatures["Feature Extraction\n(Hubert)"]
    VC --> F0Extraction["F0/Pitch Extraction\n(PM/Harvest/Crepe/RMVPE)"]
    VC --> FeatureRetrieval["Feature Retrieval\n(FAISS Index)"]
    VC --> NeuralVocoder["Neural Synthesis\n(SynthesizerTrn Models)"]
    
    HubertFeatures & F0Extraction & FeatureRetrieval --> NeuralVocoder
    NeuralVocoder --> ConvertedAudio["Converted Audio"]
```

Sources: [infer-web.py:53-54](infer-web.py:53-54), [README.md:32-43](README.md:32-43)

## Summary

The Voice Conversion System is a sophisticated audio processing pipeline that transforms input audio to match the voice characteristics of a target speaker. It achieves this through multiple stages:

1. Feature extraction using the Hubert model
2. F0/pitch extraction using various methods (PM, Harvest, Crepe, RMVPE)
3. Feature retrieval and replacement using FAISS index
4. Voice conversion using neural vocoder models
5. Post-processing including voice protection and volume envelope mixing

The system's retrieval-based approach reduces tone leakage, resulting in more accurate voice conversions with minimal contamination from the source speaker's voice characteristics.

Sources: [infer/modules/vc/modules.py](infer/modules/vc/modules.py), [infer/modules/vc/pipeline.py](infer/modules/vc/pipeline.py), [README.md:46-54](README.md:46-54)

---

# Page: Core Voice Conversion Process

# Core Voice Conversion Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [infer/modules/vc/__init__.py](infer/modules/vc/__init__.py)
- [infer/modules/vc/modules.py](infer/modules/vc/modules.py)
- [infer/modules/vc/pipeline.py](infer/modules/vc/pipeline.py)
- [infer/modules/vc/utils.py](infer/modules/vc/utils.py)
- [tools/calc_rvc_model_similarity.py](tools/calc_rvc_model_similarity.py)
- [tools/infer_batch_rvc.py](tools/infer_batch_rvc.py)
- [tools/infer_cli.py](tools/infer_cli.py)

</details>



This document explains the technical details of the core voice conversion process in the Retrieval-based Voice Conversion WebUI system. It covers how audio is processed from input through transformation to final output, detailing each step in the pipeline. For information about the user interfaces that interact with this system, see [User Interfaces](#2). For details on training your own voice models, see [Training Pipeline](#4).

## 1. Overview of the Voice Conversion Process

The Retrieval-based Voice Conversion (RVC) system uses a combination of feature extraction, pitch manipulation, and neural vocoding to convert the vocal characteristics of an input audio sample while preserving its content. The process is designed to minimize tone leakage (unwanted artifacts from the source voice) through a retrieval-based approach.

```mermaid
flowchart TD
    A["Input Audio"] --> B["Audio Processing"]
    B --> C["Feature Extraction via Hubert"]
    A --> D["F0/Pitch Extraction"]
    
    D --> E{"F0 Method Selection"}
    E -->|"PM"| F1["Parselmouth"]
    E -->|"Harvest"| F2["PyWorld Harvest"]
    E -->|"Crepe"| F3["TorchCrepe"]
    E -->|"RMVPE"| F4["RMVPE Model"]
    
    F1 --> G["F0 Curve"]
    F2 --> G
    F3 --> G
    F4 --> G
    
    C --> H["Feature Retrieval"]
    H --> |"Index Rate"| I["FAISS Index Search"]
    I --> J["Retrieved Features"]
    
    G --> |"Pitch Shift"| K["Modified F0"]
    J --> L["Neural Vocoder (SynthesizerTrn)"]
    K --> L
    
    L --> M["Converted Audio"]
    M --> |"Post-processing"| N["Final Output"]
```

Sources: [infer/modules/vc/modules.py:146-225](), [infer/modules/vc/pipeline.py:281-457]()

## 2. Core Components and Classes

The voice conversion process is implemented through several key classes that work together:

| Component | Class/File | Purpose |
|-----------|------------|---------|
| Voice Conversion Controller | `VC` | Main controller that handles model loading and conversion requests |
| Pipeline Manager | `Pipeline` | Orchestrates the conversion process from input to output |
| Feature Extractor | `HuBERT` | Extracts content features from audio |
| Pitch Extractor | Multiple methods | Extracts and manipulates pitch information |
| Neural Vocoder | `SynthesizerTrnMs*` | Generates audio from extracted features |
| Feature Retrieval | FAISS index | Retrieves similar features from a trained index |

Sources: [infer/modules/vc/modules.py:22-33](), [infer/modules/vc/pipeline.py:65-83]()

## 3. Detailed Pipeline Process

### 3.1 Model Loading and Initialization

Before conversion can occur, the system must load the appropriate models:

```mermaid
flowchart TD
    A["VC.get_vc()"] --> B["Load Model from Path"]
    B --> C["Determine Model Version & F0 Status"]
    C --> D["Select Appropriate Synthesizer Class"]
    D --> E["Load Model Weights"]
    E --> F["Create Pipeline Object"]
    F --> G["Return Model Config"]
    
    subgraph "Model Classes"
        H1["SynthesizerTrnMs256NSFsid"]
        H2["SynthesizerTrnMs256NSFsid_nono"]
        H3["SynthesizerTrnMs768NSFsid"]
        H4["SynthesizerTrnMs768NSFsid_nono"]
    end
    
    D --> H1
    D --> H2
    D --> H3
    D --> H4
```

The system supports different model variants based on:
- Version (v1, v2)
- F0 support (with or without pitch information)

The model is loaded from a `.pth` file containing the weights and configuration, and placed into one of four synthesizer model classes.

Sources: [infer/modules/vc/modules.py:36-144]()

### 3.2 Audio Preprocessing

The input audio undergoes several preprocessing steps:

1. **Loading**: Audio is loaded and converted to the appropriate format (16kHz sample rate)
2. **Amplitude Normalization**: Audio is normalized to prevent clipping
3. **Filtering**: A high-pass filter is applied to remove low-frequency noise
4. **Padding**: Audio is padded on both ends to handle edge effects during processing

For longer audio files, the system splits the audio into manageable chunks with optimal cut points to prevent artifacts.

Sources: [infer/modules/vc/pipeline.py:318-341]()

### 3.3 Feature Extraction

#### 3.3.1 Content Features (HuBERT)

The HuBERT model extracts content features from the input audio:

```mermaid
flowchart LR
    A["Audio Input"] --> B["HuBERT Model"]
    B --> C["Extract Features"]
    C --> D["Final Projection Layer"]
    D --> E["Content Embeddings"]
    
    subgraph "HuBERT Processing"
        B
        C
        D
    end
```

The HuBERT model processes the audio to produce content embeddings that represent the linguistic content of the speech, independent of the speaker characteristics.

Sources: [infer/modules/vc/utils.py:22-33](), [infer/modules/vc/pipeline.py:212-221]()

#### 3.3.2 Pitch Extraction (F0)

The system supports multiple methods for F0 (fundamental frequency/pitch) extraction:

| Method | Implementation | Characteristics |
|--------|---------------|-----------------|
| Parselmouth (pm) | `parselmouth.Sound.to_pitch_ac` | Fast, works well for clean audio |
| Harvest | `pyworld.harvest` | More robust for noisy audio |
| Crepe | `torchcrepe.predict` | Neural network-based, very accurate but slower |
| RMVPE | Custom `RMVPE` model | Most accurate, balance of speed and quality |

The extracted F0 is then processed to create a pitch curve that can be manipulated (shifted up or down) during conversion.

Sources: [infer/modules/vc/pipeline.py:84-184]()

### 3.4 Feature Retrieval and Manipulation

#### 3.4.1 FAISS Index-based Retrieval

If an index is provided, the system uses it to retrieve similar features from the trained model:

```mermaid
flowchart TD
    A["Extracted Features"] --> B["FAISS Index Search"]
    B --> C["Retrieve Top K Features"]
    C --> D["Apply Weight Based on Similarity"]
    D --> E["Combine Retrieved Features"]
    E --> F["Mix with Original Features"]
```

This retrieval approach helps maintain the target voice characteristics more faithfully by using actual examples from the training data rather than relying solely on model generation.

Sources: [infer/modules/vc/pipeline.py:223-245]()

#### 3.4.2 Pitch Manipulation

The F0 curve extracted earlier is manipulated based on user settings:

1. **Pitch Shifting**: Shifting the entire F0 curve up or down by a specified number of semitones
2. **Formant Protection**: Optional protection of formants to maintain naturalness
3. **Custom F0 Curves**: Support for loading custom F0 curves from files

Sources: [infer/modules/vc/pipeline.py:161-176](), [infer/modules/vc/pipeline.py:352-368]()

### 3.5 Neural Vocoding

The neural vocoder (SynthesizerTrn model) takes the processed content features and F0 information to generate the converted audio:

```mermaid
flowchart LR
    A["Content Features"] --> C["SynthesizerTrn Model"]
    B["F0 Information"] --> C
    D["Speaker ID"] --> C
    C --> E["Generated Audio"]
    
    subgraph "SynthesizerTrn"
        F["Encoder"] --> G["Flow"]
        G --> H["Decoder"]
    end
    
    C --- F
```

The vocoder is a neural network that transforms the abstract features back into an audio waveform, applying the target voice characteristics in the process.

Sources: [infer/modules/vc/pipeline.py:268-272](), [infer/modules/vc/modules.py:12-17]()

### 3.6 Post-processing

After generation, the audio undergoes final processing:

1. **RMS Mixing**: Optional mixing of the RMS (volume) characteristics between the original and converted audio
2. **Resampling**: Changing the sample rate if needed
3. **Normalization**: Final amplitude normalization to prevent clipping

Sources: [infer/modules/vc/pipeline.py:442-453]()

## 4. End-to-End Process Flow

Below is a detailed diagram showing the complete voice conversion process from input to output:

```mermaid
sequenceDiagram
    participant User
    participant VC as "VC Controller"
    participant Pipeline as "Pipeline Manager"
    participant HuBERT
    participant F0 as "F0 Extractor"
    participant FAISS as "FAISS Index"
    participant Synth as "Neural Synthesizer"
    
    User->>VC: Request conversion (vc_single)
    VC->>VC: Load models if needed
    VC->>Pipeline: pipeline(audio, params)
    Pipeline->>Pipeline: Preprocess audio
    
    par Feature Extraction
        Pipeline->>HuBERT: Extract features
        HuBERT-->>Pipeline: Content features
    and Pitch Extraction
        Pipeline->>F0: get_f0(audio, method)
        F0-->>Pipeline: F0 curve
    end
    
    alt Index available
        Pipeline->>FAISS: Search similar features
        FAISS-->>Pipeline: Retrieved features
        Pipeline->>Pipeline: Mix features
    end
    
    Pipeline->>Pipeline: Apply pitch shifting
    
    Pipeline->>Synth: Generate audio
    Synth-->>Pipeline: Raw converted audio
    
    Pipeline->>Pipeline: Post-process audio
    Pipeline-->>VC: Processed audio
    VC-->>User: Return converted audio
```

Sources: [infer/modules/vc/modules.py:146-225](), [infer/modules/vc/pipeline.py:281-457]()

## 5. Runtime Configuration Options

The voice conversion process can be customized with several parameters:

| Parameter | Description | Default | Impact |
|-----------|-------------|---------|--------|
| `f0_up_key` | Pitch shift in semitones | 0 | Higher values increase pitch |
| `f0_method` | F0 extraction method | "harvest" | Affects pitch extraction accuracy |
| `index_rate` | Feature retrieval blend rate | 0.66 | Higher values use more index features |
| `filter_radius` | Median filter radius for F0 | 3 | Smooths pitch contour |
| `resample_sr` | Output sample rate | Model SR | Changes final audio sample rate |
| `rms_mix_rate` | Volume characteristic mixing | 1.0 | Blend source/target volume patterns |
| `protect` | Formant protection | 0.33 | Preserves some characteristics of source |

Sources: [infer/modules/vc/modules.py:146-225](), [infer/modules/vc/pipeline.py:43-62](), [tools/infer_cli.py:19-38]()

## 6. Integration with Other Components

The core voice conversion process integrates with other components of the system:

```mermaid
flowchart TD
    A["WebUI Interface"] --> B["Voice Conversion Core"]
    C["Real-time GUI"] --> B
    D["CLI Tools"] --> B
    
    B --> E["HuBERT Model"]
    B --> F["F0 Extraction"]
    B --> G["Voice Models"]
    B --> H["Feature Indices"]
    
    subgraph "Core Process"
        B
        E
        F
        G
        H
    end
    
    I["UVR5 Module"] -.-> A
    J["Model Management"] -.-> A
    K["Training Pipeline"] -.-> G
    K -.-> H
```

The voice conversion core acts as the central processing unit for several user interfaces and tooling options, while connecting to various models and resources.

Sources: [infer/modules/vc/modules.py:22-145](), [tools/infer_cli.py:41-67](), [tools/infer_batch_rvc.py:41-72]()

## 7. Technical Limitations and Considerations

- **Processing Time**: The complete pipeline includes several computationally intensive steps, especially feature extraction and neural vocoding.
- **Memory Usage**: Loading models and processing audio requires significant memory, particularly for long audio files.
- **Hardware Acceleration**: The system supports hardware acceleration via CUDA, ROCm, DirectML, or IPEX, significantly improving performance.
- **Index Size**: Feature indices can be large, affecting memory usage and retrieval speed.
- **Audio Quality Tradeoffs**: Different F0 methods and parameter settings offer tradeoffs between quality, speed, and stability.

Sources: [infer/modules/vc/pipeline.py:122-160](), [infer/modules/vc/modules.py:123-127]()

---

# Page: Audio Processing

# Audio Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [infer/lib/audio.py](infer/lib/audio.py)
- [infer/lib/infer_pack/onnx_inference.py](infer/lib/infer_pack/onnx_inference.py)
- [infer/lib/uvr5_pack/lib_v5/spec_utils.py](infer/lib/uvr5_pack/lib_v5/spec_utils.py)
- [infer/modules/uvr5/mdxnet.py](infer/modules/uvr5/mdxnet.py)
- [infer/modules/uvr5/modules.py](infer/modules/uvr5/modules.py)
- [infer/modules/uvr5/vr.py](infer/modules/uvr5/vr.py)
- [requirements-amd.txt](requirements-amd.txt)
- [requirements-dml.txt](requirements-dml.txt)
- [requirements-ipex.txt](requirements-ipex.txt)
- [requirements-py311.txt](requirements-py311.txt)
- [requirements-win-for-realtime_vc_gui-dml.txt](requirements-win-for-realtime_vc_gui-dml.txt)
- [requirements-win-for-realtime_vc_gui.txt](requirements-win-for-realtime_vc_gui.txt)
- [requirements.txt](requirements.txt)

</details>



## Overview

This page documents the audio processing components within the Retrieval-based Voice Conversion WebUI system. These components are responsible for loading, transforming, and preparing audio files for feature extraction and voice conversion. The audio processing pipeline handles tasks such as audio loading, format conversion, vocal isolation, and spectral transformations.

For information about the UVR5 Audio Source Separation subsystem, see [UVR5 (Audio Source Separation)](#3.3).

Sources: [infer/lib/audio.py](), [requirements.txt]()

## Audio Processing Pipeline

The audio processing pipeline is a series of operations applied to audio files before they can be used for voice conversion or training. The pipeline ensures that audio is in the correct format and quality for optimal results.

```mermaid
flowchart LR
    A["Input Audio File"] --> B["Audio Loading"]
    B --> C["Format Conversion"]
    C --> D["Resampling"]
    D --> E["Channel Processing"]
    E --> F["Normalization"]
    F --> G["Processed Audio"]
    
    %% Optional paths
    C -.-> H["Source Separation"]
    H -.-> I["Vocal Extraction"]
    H -.-> J["Instrument Extraction"]
    I & J -.-> F
```

Sources: [infer/lib/audio.py](), [infer/modules/uvr5/modules.py]()

## Audio Loading and Format Handling

The system uses multiple audio processing libraries to handle various audio formats and operations:

- **FFmpeg**: Primary tool for audio format conversion and loading
- **Librosa**: Used for audio analysis and processing
- **SoundFile**: Provides file I/O for audio files
- **PyDub**: For audio manipulation
- **av**: Python wrapper for FFmpeg, used for encoding and decoding

### Primary Audio Loading Function

The main audio loading function is `load_audio()` in [infer/lib/audio.py:33-52](), which uses FFmpeg to decode audio while handling resampling and channel conversion. It converts audio to a normalized float32 numpy array.

```mermaid
flowchart TD
    A["load_audio(file, sr)"] --> B{"Check if file exists"}
    B -->|No| C["Raise RuntimeError"]
    B -->|Yes| D["Use FFmpeg to read audio"]
    D --> E["Convert to PCM float mono at target sample rate"]
    E --> F["Convert to NumPy array"]
    F --> G["Return audio array"]

    H["wav2(i, o, format)"] --> I["Open input with av"]
    I --> J["Create output with specified format"]
    J --> K["Decode and re-encode frames"]
    K --> L["Return converted audio"]
```

### Audio Format Conversion

The `wav2()` function in [infer/lib/audio.py:10-30]() handles audio format conversion between various formats like mp4, ogg, and aac using the `av` library.

Sources: [infer/lib/audio.py:10-52](), [requirements.txt:1-50]()

## Spectral Processing

Audio is often processed in the frequency domain through spectral transformations. These transformations convert the time-domain audio signal into time-frequency representations (spectrograms) that can be manipulated for voice conversion.

### Spectrogram Conversion

The system includes several functions for converting between waveform and spectrogram representations:

- `wave_to_spectrogram`: Converts audio waveforms to spectrograms
- `wave_to_spectrogram_mt`: Multi-threaded version of the above
- `spectrogram_to_wave`: Converts spectrograms back to audio waveforms
- `combine_spectrograms`: Merges spectrograms from different frequency bands

```mermaid
flowchart TD
    A["Audio Waveform"] --> B["STFT\n(Short-Time Fourier Transform)"]
    B --> C["Magnitude and Phase Spectrogram"]
    C --> D["Spectral Processing\n(e.g., filtering, masking)"]
    D --> E["Inverse STFT"]
    E --> F["Processed Audio Waveform"]
    
    G["wave_to_spectrogram()"] --> B
    C --> H["spectrogram_to_wave()"]
    I["combine_spectrograms()"] --> D
    D --> J["cmb_spectrogram_to_wave()"]
```

Sources: [infer/lib/uvr5_pack/lib_v5/spec_utils.py:30-677]()

## Audio Preprocessing for Voice Conversion

Before voice conversion, audio needs to be preprocessed to ensure it's in the optimal format for the models. This includes resampling to the correct sample rate, normalization, and possibly source separation.

### Resampling

Audio is typically resampled to a standard sample rate (often 16kHz for feature extraction and 44.1kHz for synthesis):

```mermaid
flowchart LR
    A["Source Audio\n(any sample rate)"] --> B["Hubert Feature Extraction\n(16kHz)"]
    A --> C["F0 Extraction\n(original sample rate)"]
    B & C --> D["Voice Conversion Model"]
    D --> E["Output Audio\n(model sample rate)"]
```

Sources: [infer/lib/infer_pack/onnx_inference.py:117-123]()

## Hardware Support for Audio Processing

The audio processing system supports different hardware platforms for acceleration:

| Hardware Platform | Acceleration Backend | Features Supported |
|-------------------|----------------------|-------------------|
| NVIDIA GPU        | CUDA                 | Full audio processing capabilities, including UVR5 |
| AMD GPU           | ROCm, DirectML       | Full audio processing capabilities |
| Intel GPU         | DirectML, IPEX       | Full audio processing capabilities |
| CPU Only          | -                    | All features supported but slower performance |

Sources: [requirements.txt](), [requirements-dml.txt](), [requirements-amd.txt](), [requirements-ipex.txt]()

## Audio Processing Parameters

Various parameters control the audio processing pipeline:

| Parameter      | Description                               | Typical Values  |
|----------------|-------------------------------------------|-----------------|
| Sample Rate    | Audio sampling frequency                  | 16kHz, 44.1kHz  |
| Hop Size       | Frame shift for STFT                      | 512 samples     |
| FFT Size       | Size of FFT for spectrogram               | 1024, 2048      |
| Window Type    | Window function for STFT                  | Hann window     |
| Channels       | Mono or stereo processing                 | 1 (mono), 2 (stereo) |
| Format         | Output audio format                       | WAV, FLAC, MP3  |

Sources: [infer/modules/uvr5/vr.py:31-33](), [infer/lib/infer_pack/onnx_inference.py:64-86]()

## UVR5 Audio Processing

The UVR5 component provides advanced audio preprocessing capabilities:

### MDXNet Dereverberation

The `MDXNetDereverb` class in [infer/modules/uvr5/mdxnet.py:241-257]() handles dereverberation of audio signals, which removes echo and room reverberation from recordings.

### Vocal and Instrument Separation

The `AudioPre` and `AudioPreDeEcho` classes in [infer/modules/uvr5/vr.py:18-368]() provide functionality for separating vocals from instruments in music recordings. This is useful for isolating vocals before voice conversion.

```mermaid
flowchart TD
    A["Original Audio"] --> B["UVR5 Module"]
    B --> C["MDXNetDereverb\nDereverberation"]
    B --> D["AudioPre\nVocal/Instrument Separation"]
    B --> E["AudioPreDeEcho\nEcho-free Separation"]
    
    C & D & E --> F["Separated Vocals"]
    C & D & E --> G["Separated Instruments"]
```

The separation process involves:
1. Loading the audio
2. Converting to spectrograms
3. Applying a neural network model to separate components
4. Converting back to waveform
5. Saving the separated components

Sources: [infer/modules/uvr5/mdxnet.py:241-257](), [infer/modules/uvr5/vr.py:18-368](), [infer/modules/uvr5/modules.py:17-108]()

## Integration with Voice Conversion

The audio processing components feed into the voice conversion pipeline:

```mermaid
flowchart LR
    A["Original Audio"] --> B["Audio Processing\nLoad and Format"]
    B --> C["Optional: UVR5\nSource Separation"]
    C --> D["Hubert Feature Extraction"]
    B --> E["F0/Pitch Extraction"]
    D & E --> F["Voice Conversion\nModel"]
    F --> G["Processed Audio Output"]
```

When using ONNX export, the audio processing pipeline includes specific optimizations for inference:

Sources: [infer/lib/infer_pack/onnx_inference.py:98-149]()

## Common Audio Processing Libraries

The system relies on several audio processing libraries:

| Library        | Purpose                                  | Key Functions Used               |
|----------------|------------------------------------------|----------------------------------|
| FFmpeg         | Format conversion, encoding/decoding     | Input/output, format conversion  |
| Librosa        | Audio analysis and processing            | Loading, resampling, STFT        |
| SoundFile      | Audio file I/O                           | File reading and writing         |
| NumPy          | Numerical processing of audio arrays     | Array operations                 |
| ONNX Runtime   | Neural network inference                 | Model inference                  |
| PyTorch        | Neural network processing                | Model processing                 |
| PyWorld        | F0 extraction and manipulation           | Pitch extraction                 |
| Parselmouth    | Praat interface for audio processing     | F0 analysis                      |
| TorchCrepe     | Neural pitch estimation                  | Pitch extraction                 |

These libraries work together to provide a comprehensive audio processing pipeline that prepares audio for voice conversion.

Sources: [requirements.txt:1-50](), [requirements-dml.txt:1-47](), [requirements-amd.txt:1-50](), [requirements-ipex.txt:1-56]()

---

# Page: UVR5 (Audio Source Separation)

# UVR5 (Audio Source Separation)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [infer-web.py](infer-web.py)
- [infer/lib/audio.py](infer/lib/audio.py)
- [infer/lib/infer_pack/onnx_inference.py](infer/lib/infer_pack/onnx_inference.py)
- [infer/modules/uvr5/mdxnet.py](infer/modules/uvr5/mdxnet.py)
- [infer/modules/uvr5/modules.py](infer/modules/uvr5/modules.py)
- [infer/modules/uvr5/vr.py](infer/modules/uvr5/vr.py)

</details>



UVR5 is the audio source separation component of the Retrieval-based Voice Conversion WebUI. It provides functionality for separating vocals from instrumental tracks and for removing reverb from audio recordings. This capability is crucial for preparing clean vocal samples for voice conversion training and inference.

## 1. Overview

UVR5 enables users to process audio files in various ways:

- Separating vocals from instrumental backgrounds
- Removing reverb and echo effects from recordings
- Processing audio in batch mode with multiple files
- Supporting various output formats (WAV, FLAC, MP3, M4A)

The component integrates with the main interface and provides both algorithmic vocal separation and neural network-based audio processing.

Sources: [infer/modules/uvr5/modules.py:17-108](), [infer-web.py:8-10]()

## 2. Architecture

UVR5 consists of two primary processing components:

1. **MDXNetDereverb** - Neural network model for dereverberation
2. **AudioPre/AudioPreDeEcho** - Models for vocal and instrument separation

The architecture follows a modular design where the main UVR function routes processing requests to the appropriate model based on user selection.

```mermaid
flowchart TD
    A["Audio Input"] --> B["UVR Function"]
    B --> C{"Model Selection"}
    C -->|"onnx_dereverb_By_FoxJoy"| D["MDXNetDereverb"]
    C -->|"Other Models"| E["AudioPre / AudioPreDeEcho"]
    D --> F["Dereverberation Processing"]
    E --> G["Vocal/Instrument Separation"]
    F --> H["Processed Audio Output"]
    G --> H
    
    subgraph "Core Processing"
        C
        D
        E
        F
        G
    end
```

Sources: [infer/modules/uvr5/modules.py:17-108](), [infer/modules/uvr5/mdxnet.py:15-257](), [infer/modules/uvr5/vr.py:18-369]()

## 3. Models and Processing

### 3.1. Available Models

UVR5 supports several models that are selected based on the processing needs:

| Model Type | Implementation | Purpose |
|------------|---------------|---------|
| ONNX Dereverb | MDXNetDereverb | Removes room reverb and echo |
| Regular Models | AudioPre | Separates vocals from instruments |
| DeEcho Models | AudioPreDeEcho | Specialized for echo removal while separating |

The models are loaded from weight files located in the directory specified by the `weight_uvr5_root` environment variable.

Sources: [infer/modules/uvr5/modules.py:27-38](), [infer-web.py:134-158]()

### 3.2. Dereverberation Process

The MDXNetDereverb class implements a deep learning approach to removing reverb:

```mermaid
flowchart LR
    A["Input Audio"] --> B["STFT\nShort-Time Fourier Transform"]
    B --> C["Spectrogram"]
    C --> D["MDXNet Model\nONNX Inference"]
    D --> E["Processed Spectrogram"]
    E --> F["Inverse STFT"]
    F --> G["Dereverberated Audio"]
    
    subgraph "MDXNetDereverb Processing"
        B
        C
        D
        E
        F
    end
```

The model uses a Convolutional TDF (Time-Domain Frequency) network approach to process the audio spectrogram and remove reverb artifacts.

Sources: [infer/modules/uvr5/mdxnet.py:15-257]()

### 3.3. Vocal Separation Process

The AudioPre and AudioPreDeEcho classes handle the separation of vocals from instruments:

```mermaid
flowchart TD
    A["Input Audio"] --> B["Multi-band Processing"]
    B --> C["Spectrogram Conversion"]
    C --> D["Neural Network Model"]
    D --> E{"Output Type"}
    E -->|"Vocal"| F["Vocal Output"]
    E -->|"Instrument"| G["Instrumental Output"]
    
    subgraph "AudioPre Processing"
        B
        C
        D
    end
```

The process involves:
1. Splitting audio into multiple frequency bands
2. Converting to spectrogram representation 
3. Processing through the neural network
4. Reconstructing separate vocal and instrumental outputs

Sources: [infer/modules/uvr5/vr.py:18-196](), [infer/modules/uvr5/vr.py:198-369]()

## 4. Integration with RVC WebUI

UVR5 is integrated into the main RVC WebUI through a dedicated tab that provides user controls for the separation process.

### 4.1. User Interface Elements

The user interface for UVR5 in the main application includes:

- Model selection dropdown
- Input directory specification
- Output directories for vocals and instruments
- Format selection (WAV, FLAC, MP3, M4A)
- Aggressiveness parameter control
- Batch processing capability

Sources: [infer-web.py:5126-5211]()

### 4.2. Processing Flow

When a user initiates audio separation, the following process occurs:

```mermaid
sequenceDiagram
    participant User
    participant WebUI
    participant UVR_Module
    participant AudioProcessor
    participant FileSystem
    
    User->>WebUI: Select model & parameters
    User->>WebUI: Input audio path
    User->>WebUI: Click "Convert"
    WebUI->>UVR_Module: Call uvr() function
    UVR_Module->>AudioProcessor: Initialize selected model
    AudioProcessor->>FileSystem: Load audio files
    AudioProcessor->>AudioProcessor: Process audio
    AudioProcessor->>FileSystem: Save separated tracks
    UVR_Module->>WebUI: Return processing results
    WebUI->>User: Display completion message
```

Sources: [infer-web.py:5135-5151](), [infer/modules/uvr5/modules.py:17-108]()

## 5. Implementation Details

### 5.1. Key Classes

The core implementation consists of these key classes:

| Class | File | Purpose |
|-------|------|---------|
| MDXNetDereverb | mdxnet.py | Dereverberation using ONNX model |
| ConvTDFNetTrim | mdxnet.py | Network architecture for MDXNet |
| Predictor | mdxnet.py | Handles inference for the MDXNet model |
| AudioPre | vr.py | Standard vocal separation |
| AudioPreDeEcho | vr.py | Vocal separation with echo removal |

Sources: [infer/modules/uvr5/mdxnet.py:15-257](), [infer/modules/uvr5/vr.py:18-369]()

### 5.2. Common Processing Parameters

Both AudioPre and AudioPreDeEcho share common processing parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| agg | Aggressiveness of separation (0-100) | Varies by UI setting |
| high_end_process | High frequency handling | "mirroring" |
| postprocess | Post-processing flag | False |
| window_size | STFT window size | 512 |

Sources: [infer/modules/uvr5/vr.py:22-31](), [infer/modules/uvr5/vr.py:202-211]()

### 5.3. File Format Handling

UVR5 supports multiple output formats through format conversion after processing:

1. Direct output for WAV and FLAC formats
2. For MP3 and M4A, temporary WAV files are created and then converted using FFmpeg
3. Temporary files are automatically cleaned up after conversion

Sources: [infer/modules/uvr5/vr.py:129-154](), [infer/modules/uvr5/mdxnet.py:209-238]()

## 6. Usage Examples

### 6.1. Basic Separation

To separate vocals from instruments in the Web UI:

1. Select a UVR5 model (e.g., "HP5_only_vocal")
2. Set the input directory or upload files
3. Specify output directories for vocals and instruments
4. Choose output format
5. Adjust the aggressiveness slider (higher = more aggressive separation)
6. Click "Convert"

### 6.2. Batch Processing

For batch processing multiple files:

1. Select the desired model
2. Specify the input directory containing multiple audio files
3. Set output directories
4. Run the conversion process once
5. All files will be processed sequentially

Sources: [infer-web.py:5126-5211]()

## 7. Technical Considerations

### 7.1. Resource Usage

- MDXNet models use ONNX runtime which supports CPU, CUDA, and DirectML acceleration
- Processing large files or high sample rates requires more memory
- Batch processing multiple files can be memory-intensive

### 7.2. Audio Quality Factors

The quality of separation depends on several factors:

- Selected model type
- Aggressiveness setting
- Original audio quality
- Presence of effects in the original recording
- Complexity of the instrumental background

Sources: [infer/modules/uvr5/mdxnet.py:92-107](), [infer/modules/uvr5/vr.py:96-102]()

## 8. Relation to Other RVC Components

UVR5 is primarily used in the preprocessing stage of the voice conversion workflow:

- For training: Helps create clean vocal samples for model training
- For inference: Can clean input audio before voice conversion
- Works alongside other audio processing components in the pipeline

UVR5 operates independently of the core voice conversion process but provides crucial input preparation functionality that affects overall voice conversion quality.

Sources: [infer-web.py:8-9]()

---

# Page: ONNX Export and Inference

# ONNX Export and Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [infer-web.py](infer-web.py)
- [infer/lib/infer_pack/attentions_onnx.py](infer/lib/infer_pack/attentions_onnx.py)
- [infer/lib/infer_pack/models_onnx.py](infer/lib/infer_pack/models_onnx.py)
- [infer/modules/onnx/export.py](infer/modules/onnx/export.py)

</details>



This document explains how to export trained Retrieval-based Voice Conversion (RVC) models to ONNX format and use these exported models for inference. The ONNX (Open Neural Network Exchange) format allows models trained with PyTorch to be deployed and executed in various inference environments that may not directly support PyTorch.

## Overview of ONNX Export

The RVC system provides functionality to export a trained voice conversion model to the ONNX format through the web UI or via direct function calls. This enables deployment on platforms with limited PyTorch support or where performance optimization is needed.

```mermaid
flowchart TD
    A["Trained PyTorch Model (.pth)"] --> B["export_onnx() Function"]
    B --> C["Load Model Checkpoint"]
    C --> D["Create ONNX-Compatible Model"]
    D --> E["Configure Dynamic Axes"]
    E --> F["Export to ONNX Format"]
    F --> G["Simplify Model with onnxsim"]
    G --> H["Final ONNX Model (.onnx)"]
```

Sources: [infer/modules/onnx/export.py:6-54](), [infer-web.py:181-184]()

## ONNX Export Implementation

The ONNX export functionality is implemented in the `export_onnx` function, which:

1. Loads a PyTorch model checkpoint
2. Creates an ONNX-compatible model structure
3. Sets up test tensors for all required inputs
4. Exports to ONNX with dynamic axes configuration
5. Simplifies the exported model

### Export Function

The main export function takes two parameters:

```python
def export_onnx(ModelPath, ExportedPath):
    # Implementation details...
```

This function is called from the web UI when a user clicks the "Export to ONNX" button.

Sources: [infer/modules/onnx/export.py:6-54](), [infer-web.py:181-184]()

### Web UI Integration

In the web UI, the ONNX export functionality is available through the following function:

```python
def export_onnx(ModelPath, ExportedPath):
    from infer.modules.onnx.export import export_onnx as eo
    eo(ModelPath, ExportedPath)
```

Sources: [infer-web.py:181-184]()

## ONNX Model Architecture

The exported ONNX model preserves the architecture of the original PyTorch model, with modifications to ensure ONNX compatibility.

```mermaid
flowchart LR
    subgraph "Inputs"
        phone["phone
        [1, seq_len, vec_channels]"]
        phone_lengths["phone_lengths
        [1]"]
        pitch["pitch
        [1, seq_len]"]
        pitchf["pitchf (NSF F0)
        [1, seq_len]"]
        ds["ds (Speaker ID)
        [1]"]
        rnd["rnd (Noise)
        [1, 192, seq_len]"]
    end

    subgraph "SynthesizerTrnMsNSFsidM"
        enc["TextEncoder
        (256 or 768 dim)"]
        flow["ResidualCouplingBlock"]
        emb["Speaker Embedding"]
        dec["GeneratorNSF"]
    end

    subgraph "Output"
        audio["audio
        [1, 1, audio_len]"]
    end

    phone --> enc
    phone_lengths --> enc
    pitch --> enc
    enc --> |"m_p, logs_p, x_mask"| flow
    flow --> |"z"| dec
    pitchf --> dec
    ds --> emb
    emb --> |"g"| dec
    emb --> |"g"| flow
    rnd --> |"Used with logs_p"| enc
    dec --> audio
```

Sources: [infer/lib/infer_pack/models_onnx.py:529-649](), [infer/modules/onnx/export.py:20-22]()

### Model Components

The ONNX-compatible model consists of these key components:

| Component | Description | Defined In |
|-----------|-------------|------------|
| TextEncoder256/768 | Processes input features (256 or 768 dim based on version) | models_onnx.py |
| ResidualCouplingBlock | Flow-based module for converting between latent spaces | models_onnx.py |
| GeneratorNSF | Neural source-filter based waveform generator | models_onnx.py |
| SourceModuleHnNSF | Generates source excitation from F0 | models_onnx.py |
| SynthesizerTrnMsNSFsidM | Main model combining all components | models_onnx.py |

Sources: [infer/lib/infer_pack/models_onnx.py:27-649]()

## ONNX Export Process Details

The export process configures the model with specific tensor inputs to ensure compatibility with ONNX:

```mermaid
flowchart TD
    A["Start Export"] --> B["Load Checkpoint (.pth)"]
    B --> C["Extract Model Config"]
    C --> D["Create SynthesizerTrnMsNSFsidM"]
    D --> E["Create Test Tensors"]
    E --> F["Configure Export Settings"]
    F --> G["Export with torch.onnx.export()"]
    G --> H["Simplify with onnxsim"]
    H --> I["Save Final ONNX Model"]
```

Sources: [infer/modules/onnx/export.py:7-53]()

### Test Tensors

The export process creates the following test tensors to trace the model:

| Tensor | Shape | Type | Description |
|--------|-------|------|-------------|
| test_phone | [1, 200, vec_channels] | float32 | Input features (256 or 768 dim) |
| test_phone_lengths | [1] | int64 | Length of input sequence |
| test_pitch | [1, 200] | int64 | Pitch values (5-255 range) |
| test_pitchf | [1, 200] | float32 | NSF pitch values |
| test_ds | [1] | int64 | Speaker ID |
| test_rnd | [1, 192, 200] | float32 | Random noise for generation |

Sources: [infer/modules/onnx/export.py:11-16]()

### Dynamic Axes Configuration

The export process configures dynamic axes to allow variable input lengths:

```python
dynamic_axes={
    "phone": [1],         # Variable sequence length
    "pitch": [1],         # Variable sequence length
    "pitchf": [1],        # Variable sequence length
    "rnd": [2],           # Variable sequence length
}
```

This allows the exported model to process inputs of different lengths during inference.

Sources: [infer/modules/onnx/export.py:40-45]()

## ONNX Model Limitations

The ONNX export implementation includes several important limitations to be aware of:

1. The warning at the top of ONNX-related files indicates that Python built-in types are not supported in ONNX export
2. The model is exported using opset_version 18
3. The model is exported in fp32 precision, even if the original model was half precision

```
############################## Warning! ##############################
#                                                                    #
#           Onnx Export Not Support All Of Non-Torch Types           #
#           Include Python Built-in Types!!!!!!!!!!!!!!!!!           #
#                   If You Want TO Change This File                  #
#                  Do Not Use All Of Non-Torch Types!                #
#                                                                    #
############################## Warning! ##############################
```

Sources: [infer/lib/infer_pack/models_onnx.py:1-8](), [infer/lib/infer_pack/attentions_onnx.py:1-8]()

## Using ONNX Models for Inference

Once exported, the ONNX model can be used with any ONNX Runtime implementation. The inference process follows these steps:

```mermaid
flowchart TD
    A["Load ONNX Model"] --> B["Prepare Input Tensors"]
    B --> C["Run Inference with ONNX Runtime"]
    C --> D["Post-process Audio Output"]
    D --> E["Final Audio"]
```

### Input Requirements

When performing inference with the exported ONNX model, you must provide:

1. `phone`: Feature vector from a content encoder (e.g., HuBERT)
2. `phone_lengths`: Length of the phone tensor
3. `pitch`: Integer pitch values
4. `pitchf`: Float NSF pitch values
5. `ds`: Speaker ID (integer)
6. `rnd`: Random noise for generation

The dimensions must match those specified in the dynamic axes configuration, with only the sequence length allowed to vary.

## Differences from PyTorch Models

The ONNX-compatible model includes several specific differences from the original PyTorch implementation:

1. Special attention mechanisms in `attentions_onnx.py` modified for ONNX compatibility
2. Model inputs and outputs are strictly typed to work with ONNX
3. Control flow operations are implemented differently to ensure compatibility

Sources: [infer/lib/infer_pack/attentions_onnx.py:22-459]()

## How to Export a Model

To export a model to ONNX from the web UI:

1. Navigate to the "Model Management" section of the RVC WebUI
2. Specify the source model path (trained PyTorch model)
3. Specify the target export path
4. Click the "Export" button

The export process typically takes a few minutes depending on the model size and your hardware.

Sources: [infer-web.py:181-184]()

## Conclusion

ONNX export provides a powerful way to deploy RVC models in various environments beyond PyTorch. The exported models maintain the same architecture and capabilities as the original models, but can be used with optimized inference runtimes like ONNX Runtime.

For more information about model training and creation, see the [Training Pipeline](#4) documentation. For details about other model management features like model merging, see [Model Management](#4.4).

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/config.py](configs/config.py)
- [docs/en/README.en.md](docs/en/README.en.md)
- [docs/fr/README.fr.md](docs/fr/README.fr.md)
- [docs/jp/README.ja.md](docs/jp/README.ja.md)
- [docs/kr/Changelog_KO.md](docs/kr/Changelog_KO.md)
- [docs/kr/README.ko.han.md](docs/kr/README.ko.han.md)
- [docs/kr/README.ko.md](docs/kr/README.ko.md)
- [docs/pt/README.pt.md](docs/pt/README.pt.md)
- [docs/tr/README.tr.md](docs/tr/README.tr.md)
- [infer-web.py](infer-web.py)
- [infer/lib/rmvpe.py](infer/lib/rmvpe.py)
- [infer/lib/train/data_utils.py](infer/lib/train/data_utils.py)
- [infer/lib/train/mel_processing.py](infer/lib/train/mel_processing.py)
- [infer/lib/train/utils.py](infer/lib/train/utils.py)
- [infer/modules/train/train.py](infer/modules/train/train.py)

</details>



The Training Pipeline is the core component of the Retrieval-based Voice Conversion (RVC) system that enables users to create custom voice models. This document explains the complete training process, from raw audio preparation to model deployment.

For information about the inference process, see [Voice Conversion System](#3). For real-time conversion, see [Real-time GUI](#2.2).

## Overview of the Training Pipeline

The RVC Training Pipeline transforms raw voice recordings into a specialized neural model that can convert any source voice into the target voice. The pipeline consists of four major stages:

1. **Data Preprocessing**: Converting raw audio recordings into a standardized format
2. **Feature Extraction**: Extracting acoustic features and pitch information
3. **Model Training**: Training the neural network models for voice conversion
4. **Index Training**: Building a feature retrieval index for top-1 similarity search

```mermaid
flowchart TD
    A["Raw Voice Recordings"] --> B["Data Preprocessing"]
    B --> C["Feature Extraction"]
    C --> D["Model Training"]
    C --> E["Index Training"]
    D --> F["Trained Voice Model (.pth)"]
    E --> G["Feature Index (.index)"]
    
    classDef process fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef data fill:#f9f9f9,stroke:#333,stroke-width:1px;
    
    class B,C,D,E process;
    class A,F,G data;
```

Sources: [infer-web.py:218-254](), [infer-web.py:258-395](), [infer-web.py:464-612](), [infer-web.py:615-711]()

## Training Data Requirements

For optimal results, the RVC system requires:

- At least 10 minutes of clean audio recordings of the target voice
- Low background noise and consistent recording quality
- Diverse phonetic content (various sounds and speech patterns)
- Consistent voice characteristics across recordings

Audio files should be in WAV format, though the system can convert other formats automatically.

## The One-Key Training Process

The RVC system provides a streamlined "one-key" training option that automatically executes all training stages in sequence.

```mermaid
sequenceDiagram
    participant User
    participant WebUI
    participant DataProcessor
    participant FeatureExtractor
    participant ModelTrainer
    participant IndexTrainer
    
    User->>WebUI: Configure training parameters
    User->>WebUI: Select audio dataset
    User->>WebUI: Start one-key training
    WebUI->>DataProcessor: preprocess_dataset()
    DataProcessor-->>WebUI: Processed data
    WebUI->>FeatureExtractor: extract_f0_feature()
    FeatureExtractor-->>WebUI: Extracted features
    WebUI->>ModelTrainer: click_train()
    ModelTrainer-->>WebUI: Trained model
    WebUI->>IndexTrainer: train_index()
    IndexTrainer-->>WebUI: Feature index
    WebUI-->>User: Complete trained model
```

Sources: [infer-web.py:714-778]()

## Training Pipeline Components

### 1. Data Preprocessing

Data preprocessing standardizes the raw audio data to make it suitable for model training.

```mermaid
flowchart TD
    A["Raw Audio Files"] --> B["Audio Slicing"]
    B --> C["Audio Resampling (to 16kHz)"]
    C --> D["Normalized Audio"]
    D --> E["Preprocessed Dataset\n/logs/{exp_dir}/0_gt_wavs/"]
    
    classDef process fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef data fill:#f9f9f9,stroke:#333,stroke-width:1px;
    
    class B,C process;
    class A,D,E data;
```

Key preprocessing operations:
- **Audio slicing**: Breaking long audio files into manageable segments
- **Resampling**: Converting all audio to a standard sample rate (16kHz for feature extraction)
- **Normalization**: Adjusting audio volume to a standard level

Sources: [infer-web.py:218-254]()

### 2. Feature Extraction

The feature extraction stage converts preprocessed audio into acoustic features and pitch information required for training.

```mermaid
flowchart TD
    subgraph "Feature Extraction"
        A["Preprocessed Audio"] --> B["HuBERT Feature Extraction"]
        A --> C["F0/Pitch Extraction"]
        
        C -->|"PM"| D1["Parselmouth Algorithm"]
        C -->|"Harvest"| D2["PyWorld Harvest"]
        C -->|"Crepe"| D3["TorchCrepe"]
        C -->|"RMVPE"| D4["RMVPE Algorithm"]
        
        D1 --> E["F0 Features\n/logs/{exp_dir}/2a_f0/"]
        D2 --> E
        D3 --> E
        D4 --> E
        
        E --> F["F0 NSF Features\n/logs/{exp_dir}/2b-f0nsf/"]
        B --> G["Content Features\n/logs/{exp_dir}/3_feature256/ or 3_feature768/"]
    end
    
    classDef process fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef data fill:#f9f9f9,stroke:#333,stroke-width:1px;
    
    class B,C,D1,D2,D3,D4 process;
    class A,E,F,G data;
```

Key feature extraction components:
- **Content features**: Using HuBERT to extract acoustic features (256-dim for v1 or 768-dim for v2)
- **F0 features**: Extracting pitch information using one of four methods:
  - Parselmouth (PM): Fast and suitable for most voices
  - Harvest: Better for low-pitched voices but slower
  - Crepe: High accuracy but GPU-intensive
  - RMVPE: Best accuracy and performance balance, suitable for all voices

The extracted features are stored in the experiment directory for model training.

Sources: [infer-web.py:258-395](), [infer/lib/rmvpe.py:162-372]()

### 3. Model Training

The model training stage uses the extracted features to train a neural voice conversion model.

```mermaid
flowchart TD
    A["Content Features"] --> E["Data Loader"]
    B["F0 Features"] --> E
    C["F0 NSF Features"] --> E
    D["Speaker ID"] --> E
    
    E --> F["Training Loop"]
    
    G["Pretrained Generator\n(optional)"] --> F
    H["Pretrained Discriminator\n(optional)"] --> F
    
    F --> I["Generator Network"]
    F --> J["Discriminator Network"]
    
    I --> K["Loss Functions"]
    J --> K
    
    K --> L["Gradient Updates"]
    L --> F
    
    F --> M["Checkpoint Saving"]
    M --> N["Final Model\n.pth files"]
    
    classDef process fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef data fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class A,B,C,D,G,H,N data;
    class E,F,I,J,K,L,M process;
```

Key model training components:
- **Neural architecture**: Uses a GAN-based model with Generator and Discriminator
- **Model versions**: 
  - v1: Uses 256-dim features from 9-layer HuBERT + final_proj
  - v2: Uses 768-dim features from 12-layer HuBERT and adds 3 period discriminators
- **Training parameters**: 
  - batch_size: Amount of data processed in each iteration
  - epochs: Number of complete passes through the training dataset
  - learning_rate: Controls the speed of model updates

During training, the system periodically saves checkpoints to allow resuming training or extracting models at different stages.

Sources: [infer-web.py:464-612](), [infer/modules/train/train.py:95-636]()

### 4. Index Training

The index training stage builds a feature retrieval index that enables the voice conversion system to replace source features with the most similar features from the training set.

```mermaid
flowchart TD
    A["Content Features"] --> B["Feature Concatenation"]
    B --> C["Feature Processing"]
    C -->|"Large Dataset"| D["K-means Clustering\n(for large datasets)"]
    D --> E["FAISS Index Creation"]
    C -->|"Small Dataset"| E
    E --> F["Index Training"]
    F --> G["Add Features to Index"]
    G --> H["Final Index\n.index file"]
    
    classDef process fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef data fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class A,H data;
    class B,C,D,E,F,G process;
```

Key index training components:
- **Feature concatenation**: Combines all content features into a single large matrix
- **K-means clustering** (for large datasets): Reduces the feature space to improve efficiency
- **FAISS index**: Uses Facebook AI Similarity Search for efficient top-1 retrieval
- **Index parameters**: Configures the index for optimal retrieval performance
  - `n_ivf`: Number of Voronoi cells (calculated based on dataset size)
  - `nprobe`: Number of cells to search during retrieval

The final index is saved alongside the model and is used during inference to perform feature replacement.

Sources: [infer-web.py:615-711]()

## Training Configuration Parameters

The training process can be customized with various parameters:

| Parameter | Description | Default Value | Notes |
|-----------|-------------|---------------|-------|
| `exp_dir` | Experiment directory name | (required) | Created under `logs/` |
| `sr` | Audio sample rate | "40k" | Options: "32k", "40k", "48k" |
| `if_f0` | Whether to use F0 (pitch) | 1 (true) | Set to 0 for pitch-insensitive models |
| `f0method` | Pitch extraction method | "rmvpe" | Options: "pm", "harvest", "crepe", "rmvpe" |
| `batch_size` | Training batch size | Varies by GPU | Larger = faster but needs more VRAM |
| `total_epoch` | Total training epochs | 20 | Higher = better quality but more time |
| `save_epoch` | Save frequency (epochs) | 5 | How often to save checkpoints |
| `if_save_latest` | Save only latest checkpoint | "是" (yes) | Saves disk space but limits options |
| `pretrained_G` | Pretrained generator path | "" | For transfer learning |
| `pretrained_D` | Pretrained discriminator path | "" | For transfer learning |
| `gpus` | GPU indices to use | "0" | Multiple GPUs: "0-1-2" |
| `if_cache_gpu` | Cache dataset in GPU | "否" (no) | Speeds up training but uses more VRAM |
| `if_save_every_weights` | Save model at each save_epoch | "否" (no) | Creates multiple checkpoints |
| `version` | Model version | "v1" | Options: "v1", "v2" |

Sources: [infer-web.py:714-778](), [infer/lib/train/utils.py:291-396]()

## Training Pipeline File Structure

The training pipeline organizes files in the following directory structure:

```
logs/
└── {exp_dir}/
    ├── 0_gt_wavs/           # Preprocessed audio files
    ├── 1_16k_wavs/          # Resampled audio (16kHz)
    ├── 2a_f0/               # F0 (pitch) features
    ├── 2b-f0nsf/            # F0 features for NSF
    ├── 3_feature256/        # HuBERT features (v1)
    │   or
    ├── 3_feature768/        # HuBERT features (v2)
    ├── filelist.txt         # List of training files
    ├── train.log            # Training log
    ├── G_*.pth              # Generator checkpoints
    ├── D_*.pth              # Discriminator checkpoints
    ├── total_fea.npy        # Combined features for indexing
    └── added_*.index        # FAISS index file
```

Sources: [infer-web.py:481-489](), [infer-web.py:659-711]()

## Model Architecture

The RVC system uses a GAN architecture with specialized components for voice conversion:

```mermaid
flowchart TD
    subgraph "Generator Architecture"
        A["Input Features"] --> B["Encoder"]
        B --> C["Transformer Blocks"]
        C --> D["Flow-based Decoder"]
        D --> E["Neural Source Filter (NSF)"]
        E --> F["Converted Audio"]
    end
    
    subgraph "Discriminator Architecture"
        G["Audio Input"] --> H["Multi-Period Discriminator"]
        H --> I["Multi-Scale Discriminator"]
        I --> J["Real/Fake Classification"]
    end
    
    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef data fill:#f9f9f9,stroke:#333,stroke-width:1px;
    
    class B,C,D,E,H,I component;
    class A,F,G,J data;
```

Key architecture details:
- **Generator**: Transforms source voice features to target voice
  - v1: Uses 256-dimensional features from HuBERT
  - v2: Uses 768-dimensional features from HuBERT
- **Discriminator**: Ensures the generated voice sounds realistic
  - v1: Standard multi-period discriminator
  - v2: Enhanced with 3 additional period discriminators

Sources: [infer/modules/train/train.py:56-68](), [infer/modules/train/train.py:166-184]()

## Loss Functions

The training process uses multiple loss functions to achieve high-quality voice conversion:

1. **Generator Loss Components**:
   - Generator adversarial loss
   - Feature matching loss
   - Mel-spectrogram reconstruction loss
   - KL divergence loss

2. **Discriminator Loss Components**:
   - Discriminator real loss
   - Discriminator fake loss

These losses work together to ensure the converted voice sounds natural and matches the target voice characteristics.

Sources: [infer/modules/train/train.py:477-494](), [infer/lib/train/losses.py]()

## Training Process Workflow

The complete training process workflow from raw audio to deployed model:

```mermaid
flowchart TD
    A["Raw Audio Dataset"] --> B["preprocess_dataset()"]
    B --> C["Processed Audio Files"]
    
    C --> D["extract_f0_feature()"]
    D --> E1["Content Features"]
    D --> E2["F0 Features"]
    
    E1 --> F["click_train()"]
    E2 --> F
    F --> G["Trained Model"]
    
    E1 --> H["train_index()"]
    H --> I["Feature Index"]
    
    G --> J["Ready for Inference"]
    I --> J
    
    classDef process fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef data fill:#f9f9f9,stroke:#333,stroke-width:1px;
    
    class B,D,F,H process;
    class A,C,E1,E2,G,I,J data;
```

Sources: [infer-web.py:714-778]()

## Performance Considerations

Training performance depends on hardware resources, dataset size, and configuration parameters:

- **GPU Memory Requirements**:
  - 4GB VRAM: Limited batch size, longer training time
  - 8GB VRAM: Reasonable performance for most models
  - 16GB+ VRAM: Optimal training performance, larger batch sizes

- **Training Time Examples**:
  - 10-minute dataset, 16GB VRAM: ~1-2 hours
  - 30-minute dataset, 16GB VRAM: ~3-5 hours

- **Multi-GPU Training**:
  - Specify multiple GPUs in the `gpus` parameter (e.g., "0-1")
  - Distributed training splits the workload across GPUs
  - Proportionally increases batch size for faster training

Sources: [infer-web.py:67-119](), [configs/config.py:138-200](), [infer/modules/train/train.py:96-117]()

## Troubleshooting Common Training Issues

| Issue | Possible Causes | Solutions |
|-------|----------------|-----------|
| Out of memory errors | Batch size too large, insufficient GPU memory | Reduce batch size, use lower precision (fp16) |
| Poor audio quality | Insufficient training data, noisy source audio | Add more clean training data, preprocess audio better |
| Training hangs or crashes | Hardware limitations, corrupted data | Check GPU usage, verify dataset integrity |
| Overfitting | Too many epochs with small dataset | Use early stopping, add more diverse training data |
| Slow training | Inefficient F0 method, low batch size | Use faster F0 method (PM or RMVPE), optimize batch size |

## Conclusion

The RVC Training Pipeline transforms raw voice recordings into a specialized voice conversion model through a series of interconnected stages. By preprocessing data, extracting features, training neural models, and building feature indices, the system creates high-quality voice conversion models that can transform any source voice into the target voice.

The training pipeline is designed to be accessible to users with varying technical expertise, offering both one-click training for beginners and advanced customization options for experienced users.

---

# Page: Data Preprocessing

# Data Preprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [infer-web.py](infer-web.py)
- [infer/lib/train/process_ckpt.py](infer/lib/train/process_ckpt.py)
- [infer/modules/train/extract/extract_f0_print.py](infer/modules/train/extract/extract_f0_print.py)
- [infer/modules/train/extract/extract_f0_rmvpe.py](infer/modules/train/extract/extract_f0_rmvpe.py)
- [infer/modules/train/extract/extract_f0_rmvpe_dml.py](infer/modules/train/extract/extract_f0_rmvpe_dml.py)
- [infer/modules/train/preprocess.py](infer/modules/train/preprocess.py)

</details>



This page documents the data preprocessing pipeline used in the Retrieval-based Voice Conversion WebUI. Data preprocessing converts raw audio recordings into normalized, sliced, and properly formatted data that can be used for training voice conversion models. For information about feature extraction that follows preprocessing, see [Feature Extraction](#4.2).

## Preprocessing Pipeline Overview

The data preprocessing pipeline transforms raw audio inputs into standardized segments ready for feature extraction and model training. The pipeline handles audio normalization, slicing, filtering, and sample rate conversion.

```mermaid
flowchart TD
    A["Raw Audio Files"] --> B["Audio Loading"]
    B --> C["High-pass Filtering"]
    C --> D["Audio Slicing"]
    D --> E["Volume Normalization"]
    E --> F1["Save Original SR Audio\n(0_gt_wavs)"]
    E --> F2["Resample to 16kHz\n(1_16k_wavs)"]
    
    F1 --> G["Ready for\nFeature Extraction"]
    F2 --> G
    
    subgraph "Preprocessing Pipeline"
        B
        C
        D
        E
        F1
        F2
    end
```

Sources: [infer/modules/train/preprocess.py:34-110](), [infer-web.py:218-254]()

## Core Preprocessing Class

The primary component responsible for audio preprocessing is the `PreProcess` class in `preprocess.py`. This class orchestrates the entire preprocessing workflow.

```mermaid
classDiagram
    class PreProcess {
        +sr: int
        +bh, ah: filter coefficients
        +per: float
        +overlap: float
        +tail: float
        +max: float
        +alpha: float
        +exp_dir: string
        +gt_wavs_dir: string
        +wavs16k_dir: string
        +slicer: Slicer
        +__init__(sr, exp_dir, per)
        +norm_write(tmp_audio, idx0, idx1)
        +pipeline(path, idx0)
        +pipeline_mp(infos)
        +pipeline_mp_inp_dir(inp_root, n_p)
    }
    
    class Slicer {
        +sr: int
        +threshold: float
        +min_length: int
        +min_interval: int
        +hop_size: int
        +max_sil_kept: int
        +slice(audio)
    }
    
    PreProcess --> Slicer : uses
```

Sources: [infer/modules/train/preprocess.py:35-131]()

## Audio Loading and High-pass Filtering

The preprocessing begins with loading the audio file and applying a high-pass filter to remove unwanted low-frequency components. This helps eliminate rumble, background noise, and other low-frequency artifacts that could negatively impact the training process.

1. Audio is loaded using the `load_audio` function from `infer.lib.audio`
2. A 5th-order Butterworth high-pass filter with a cutoff frequency of 48 Hz is applied

```
filter = signal.butter(N=5, Wn=48, btype="high", fs=sample_rate)
filtered_audio = signal.lfilter(filter[0], filter[1], audio)
```

Sources: [infer/modules/train/preprocess.py:82-86]()

## Audio Slicing

Audio slicing divides the input audio into manageable segments for training. The system uses a custom `Slicer` class that detects appropriate points to split audio based on silence detection.

The slicer parameters are:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| threshold | -42 | Volume threshold (in dB) for silence detection |
| min_length | 1500 | Minimum length of a valid audio segment (in samples) |
| min_interval | 400 | Minimum interval between slices (in samples) |
| hop_size | 15 | Analysis hop size for silence detection |
| max_sil_kept | 500 | Maximum silence length to keep at segment boundaries |

After slicing, the pipeline further segments the audio into fixed-length chunks based on the `per` parameter (default: 3.7 seconds) with optional overlap.

Sources: [infer/modules/train/preprocess.py:36-44](), [infer/modules/train/preprocess.py:89-102]()

## Volume Normalization

Each audio segment is normalized to ensure consistent volume levels across the training dataset. The normalization process involves:

1. Checking if the maximum amplitude exceeds a threshold (2.5) to filter out potentially problematic segments
2. Applying a weighted normalization formula that combines scaling to a target level with the original audio

The normalization formula is:
```
normalized_audio = (audio / max_value * (target_max * alpha)) + (1 - alpha) * audio
```

Where:
- `target_max` defaults to 0.9
- `alpha` defaults to 0.75

This approach helps prevent extreme amplification while maintaining a consistent volume level across samples.

Sources: [infer/modules/train/preprocess.py:59-66]()

## Sample Rate Conversion

The preprocessing pipeline outputs two versions of each audio segment:

1. Original sample rate version (stored in `0_gt_wavs` directory)
2. 16kHz resampled version (stored in `1_16k_wavs` directory)

The 16kHz version is used for feature extraction, while the original sample rate version is used for the actual voice synthesis training to maintain high fidelity.

```python
# Original sample rate audio
wavfile.write("%s/%s_%s.wav" % (self.gt_wavs_dir, idx0, idx1), self.sr, tmp_audio.astype(np.float32))

# Resampled 16kHz audio
tmp_audio = librosa.resample(tmp_audio, orig_sr=self.sr, target_sr=16000)
wavfile.write("%s/%s_%s.wav" % (self.wavs16k_dir, idx0, idx1), 16000, tmp_audio.astype(np.float32))
```

Sources: [infer/modules/train/preprocess.py:67-78]()

## Multiprocessing Support

To accelerate preprocessing of large datasets, the system supports parallel processing. The `pipeline_mp_inp_dir` method distributes the preprocessing workload across multiple processes:

```mermaid
flowchart LR
    A["Input Directory"] --> B["Split Files into Batches"]
    B --> C1["Process 1"]
    B --> C2["Process 2"]
    B --> C3["Process 3"]
    B --> C4["Process N"]
    C1 --> D["Output Files"]
    C2 --> D
    C3 --> D
    C4 --> D
```

The multiprocessing implementation distributes files evenly among available processes, with each process handling a non-overlapping subset of the input files.

Sources: [infer/modules/train/preprocess.py:107-131]()

## WebUI Integration

The preprocessing stage is integrated into the WebUI via the `preprocess_dataset` and `train1key` functions in `infer-web.py`. The WebUI provides a simple interface to:

1. Specify the input directory containing raw audio files
2. Set the target sample rate for the output files
3. Configure the number of processes for parallel processing
4. Monitor the preprocessing progress via logs

The WebUI calls the preprocessing script with the following command structure:

```
python infer/modules/train/preprocess.py [input_dir] [sample_rate] [n_processes] [exp_dir] [noparallel] [per]
```

Where:
- `input_dir`: Directory containing raw audio files
- `sample_rate`: Target sample rate (usually 32k, 40k, or 48k)
- `n_processes`: Number of parallel processes to use
- `exp_dir`: Experiment directory for output files
- `noparallel`: Boolean flag to disable multiprocessing
- `per`: Duration in seconds for each audio segment (default: 3.7)

Sources: [infer-web.py:218-254](), [infer-web.py:741-746]()

## Directory Structure

The preprocessing stage creates the following directory structure:

```
[exp_dir]/
├── 0_gt_wavs/           # Original sample rate processed audio files
├── 1_16k_wavs/          # 16kHz resampled audio files for feature extraction
├── logs/                # Preprocessing logs
    └── preprocess.log
```

These directories will be used by subsequent stages in the pipeline, particularly the feature extraction process.

Sources: [infer/modules/train/preprocess.py:52-57]()

## Preprocessing Parameters

The preprocessing stage can be customized with several parameters to suit different audio characteristics and training requirements:

| Parameter | Default | Description |
|-----------|---------|-------------|
| sr | Varies | Sample rate of the output audio (32k, 40k, or 48k) |
| per | 3.7 | Duration in seconds for each processed audio segment |
| overlap | 0.3 | Overlap between consecutive segments in seconds |
| threshold | -42 | Silence detection threshold in dB |
| min_length | 1500 | Minimum length of audio segments in samples |
| min_interval | 400 | Minimum interval between slices in samples |
| hop_size | 15 | Analysis hop size for silence detection |
| max_sil_kept | 500 | Maximum silence length to keep at boundaries |
| max | 0.9 | Target maximum amplitude after normalization |
| alpha | 0.75 | Mixing coefficient for normalization |

Sources: [infer/modules/train/preprocess.py:36-50]()

## Common Issues and Troubleshooting

### Audio Files Not Properly Sliced

If your audio files aren't being properly sliced, consider:

1. Adjusting the `threshold` parameter (lower values make the system more sensitive to silence)
2. Modifying the `min_length` and `min_interval` parameters to better match your content
3. Ensuring your audio doesn't have background noise or very quiet sections that might be misinterpreted

### Segments Filtered Out

The preprocessing system filters out segments that have a maximum absolute amplitude exceeding 2.5. These segments are considered potentially problematic (often containing clipping or extreme volume fluctuations). If too many segments are being filtered out:

1. Normalize your audio before preprocessing
2. Check for clipping or distortion in your recordings
3. Ensure your recording equipment is properly configured

### Performance Considerations

The preprocessing stage can be time-consuming for large datasets. To improve performance:

1. Increase the number of processes (`n_p` parameter) up to the number of available CPU cores
2. Use faster storage (SSD instead of HDD) for both input and output files
3. Consider preprocessing in smaller batches if memory is limited

Sources: [infer/modules/train/preprocess.py:59-62](), [infer-web.py:222-231]()

---

# Page: Feature Extraction

# Feature Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [infer/lib/train/process_ckpt.py](infer/lib/train/process_ckpt.py)
- [infer/modules/ipex/attention.py](infer/modules/ipex/attention.py)
- [infer/modules/ipex/hijacks.py](infer/modules/ipex/hijacks.py)
- [infer/modules/train/extract/extract_f0_print.py](infer/modules/train/extract/extract_f0_print.py)
- [infer/modules/train/extract/extract_f0_rmvpe.py](infer/modules/train/extract/extract_f0_rmvpe.py)
- [infer/modules/train/extract/extract_f0_rmvpe_dml.py](infer/modules/train/extract/extract_f0_rmvpe_dml.py)
- [infer/modules/train/extract_feature_print.py](infer/modules/train/extract_feature_print.py)
- [infer/modules/train/preprocess.py](infer/modules/train/preprocess.py)
- [tools/app.py](tools/app.py)
- [tools/infer/infer-pm-index256.py](tools/infer/infer-pm-index256.py)
- [tools/infer/train-index-v2.py](tools/infer/train-index-v2.py)
- [tools/infer/train-index.py](tools/infer/train-index.py)
- [tools/onnx_inference_demo.py](tools/onnx_inference_demo.py)

</details>



Feature extraction is a critical process in the Retrieval-based Voice Conversion (RVC) system that converts audio data into specialized representations used for model training and inference. This page documents the feature extraction pipeline, including Hubert feature extraction, F0 (pitch) extraction, and the feature indexing processes. For information about the data preprocessing that occurs before feature extraction, see [Data Preprocessing](#4.1).

## Feature Extraction Pipeline Overview

The feature extraction process in RVC involves two main types of features:

1. **Hubert Features**: Content information extracted using the Hubert (Hidden-Unit BERT) model
2. **F0 Features**: Pitch/fundamental frequency information extracted using various algorithms

These features are processed in parallel and later combined during training and inference.

```mermaid
flowchart TD
    A["Preprocessed Audio<br>(16kHz Mono WAV)"] --> B["Hubert Feature Extraction"]
    A --> C["F0 Feature Extraction"]
    
    B --> D["Hubert Features<br>(.npy files)"]
    C --> E["Coarse F0<br>(2a_f0)"]
    C --> F["Raw F0<br>(2b_f0nsf)"]
    
    D --> G["Feature Index Training<br>(Optional)"]
    G --> H["FAISS Index<br>(.index files)"]
    
    subgraph "Feature Types"
        D
        E
        F
    end
    
    subgraph "F0 Extraction Methods"
        I["Parselmouth (PM)"]
        J["Harvest"]
        K["CREPE"]
        L["RMVPE"]
    end
    
    C --- I
    C --- J
    C --- K
    C --- L
```

Sources: [infer/modules/train/extract_feature_print.py](), [infer/modules/train/extract/extract_f0_print.py](), [tools/infer/train-index.py]()

## Hubert Feature Extraction

The Hubert model extracts content features from audio by transforming the raw waveform into a high-dimensional representation that captures linguistic and content information while reducing speaker identity information.

### Process Flow

```mermaid
sequenceDiagram
    participant Audio as "16kHz WAV Audio"
    participant Hubert as "Hubert Model"
    participant Features as "Feature Files"
    
    Note over Hubert: fairseq implementation<br>loads from hubert_base.pt
    
    Audio->>Hubert: Load and normalize audio
    Hubert->>Hubert: Extract features (layer 9 or 12)
    Hubert->>Features: Save as .npy files (256 or 768 dims)
    
    Note over Features: Stored in "3_feature256" or<br>"3_feature768" directory
```

Sources: [infer/modules/train/extract_feature_print.py]()

### Implementation Details

The Hubert feature extraction is performed by `extract_feature_print.py`, which:

1. Loads the Hubert model from `assets/hubert/hubert_base.pt`
2. Processes audio files in the `1_16k_wavs` directory
3. Extracts features from a specific layer (9 for v1, 12 for v2)
4. Saves the features as `.npy` files in the `3_feature256` (v1) or `3_feature768` (v2) directory

The key code section that performs the feature extraction:

```
inputs = {
    "source": feats.half().to(device) if is_half and device not in ["mps", "cpu"] else feats.to(device),
    "padding_mask": padding_mask.to(device),
    "output_layer": 9 if version == "v1" else 12,  # layer 9 or 12
}

with torch.no_grad():
    logits = model.extract_features(**inputs)
    feats = model.final_proj(logits[0]) if version == "v1" else logits[0]
```

Sources: [infer/modules/train/extract_feature_print.py:117-131]()

## F0 (Pitch) Extraction

F0 extraction captures the fundamental frequency (pitch) information from audio, which is essential for preserving the intonation patterns during voice conversion.

### Supported F0 Extraction Methods

RVC supports multiple F0 extraction algorithms, each with different characteristics:

| Method | Description | Advantages | Disadvantages |
|--------|-------------|------------|--------------|
| Parselmouth (PM) | Based on Praat's autocorrelation algorithm | Fast, good for singing | May struggle with noisy audio |
| Harvest | Part of PyWorld library | Better for low pitches | Very slow processing |
| CREPE | Neural network based pitch tracker | Most accurate | GPU-intensive |
| RMVPE | Robust Multi-resolution Vocoder Pitch Estimation | Balanced accuracy and speed | Requires model loading |

### F0 Extraction Process

```mermaid
flowchart TD
    A["Audio Input<br>(16kHz WAV)"] --> B{"F0 Method Selection"}
    
    B -->|"pm"| C["Parselmouth<br>Algorithm"]
    B -->|"harvest"| D["PyWorld<br>Harvest"]
    B -->|"crepe"| E["CREPE<br>Neural Network"]
    B -->|"rmvpe"| F["RMVPE<br>Model"]
    
    C & D & E & F --> G["Raw F0 Features"]
    
    G --> H["F0-to-Mel Conversion"]
    H --> I["Quantization<br>(1-255 bins)"]
    I --> J["Coarse F0<br>(2a_f0/*.npy)"]
    
    G --> K["Raw F0 Storage<br>(2b-f0nsf/*.npy)"]
```

Sources: [infer/modules/train/extract/extract_f0_print.py](), [infer/modules/train/extract/extract_f0_rmvpe.py]()

### F0 Conversion to Coarse F0

After extracting raw F0 values, the system converts them to a coarse representation for the model:

1. F0 values are converted to the mel scale using: `f0_mel = 1127 * np.log(1 + f0 / 700)`
2. The mel values are normalized to a range of 1-255
3. Values are rounded to integers to create coarse, quantized F0 values

This process is implemented in the `coarse_f0` method:

```python
def coarse_f0(self, f0):
    f0_mel = 1127 * np.log(1 + f0 / 700)
    f0_mel[f0_mel > 0] = (f0_mel[f0_mel > 0] - self.f0_mel_min) * (self.f0_bin - 2) / (self.f0_mel_max - self.f0_mel_min) + 1
    
    # use 0 or 1
    f0_mel[f0_mel <= 1] = 1
    f0_mel[f0_mel > self.f0_bin - 1] = self.f0_bin - 1
    f0_coarse = np.rint(f0_mel).astype(int)
    return f0_coarse
```

Sources: [infer/modules/train/extract/extract_f0_print.py:95-108](), [infer/modules/train/extract/extract_f0_rmvpe.py:58-70]()

## Feature Indexing for Retrieval

After extracting Hubert features, the system can build a searchable index to enable the retrieval mechanism during inference. This is a key component of the "retrieval-based" aspect of RVC.

### Indexing Process

```mermaid
flowchart LR
    A["Extracted Hubert Features<br>(NPY Files)"] --> B["Feature Concatenation"]
    B --> C["Feature Normalization"]
    
    C -->|"Optional for Large Datasets"| D["K-means Clustering<br>(Dimensionality Reduction)"]
    D --> E["FAISS Index Creation<br>(IVF + Flat)"]
    C -->|"Small Datasets"| E
    
    E --> F["Index Training"]
    F --> G["Feature Addition to Index"]
    G --> H["Serialized Index<br>(.index file)"]
```

Sources: [tools/infer/train-index.py](), [tools/infer/train-index-v2.py]()

### Implementation Details

The indexing process is implemented in `train-index.py` and `train-index-v2.py`:

1. Load all extracted feature files and concatenate them into a single large array
2. For very large datasets, optionally use K-means clustering to reduce the dataset size
3. Create a FAISS index with the IVF (Inverted File) structure for efficient similarity search
4. Train the index on the feature data
5. Add all features to the index
6. Save the index for later use during inference

The key components of the indexing code:

```python
# Create FAISS index
index = faiss.index_factory(256, "IVF512,Flat")  # For 256-dim features
index_ivf = faiss.extract_index_ivf(index)
index_ivf.nprobe = 9  # Number of clusters to search

# Train and add features
index.train(big_npy)
index.add(big_npy)

# Save index
faiss.write_index(index, "added_IVF512_Flat_mi_baseline_src_feat.index")
```

Sources: [tools/infer/train-index.py:26-34]()

## Integration with Training Pipeline

Feature extraction is a critical step in the RVC training pipeline. Here's how it fits into the overall workflow:

```mermaid
flowchart TD
    A["Raw Audio"] --> B["Data Preprocessing<br>(preprocess.py)"]
    B --> C["16kHz WAV Files<br>(1_16k_wavs/)"]
    
    C --> D["Hubert Feature Extraction<br>(extract_feature_print.py)"]
    C --> E["F0 Extraction<br>(extract_f0_print.py)"]
    
    D --> F["Hubert Features<br>(3_feature256/ or 3_feature768/)"]
    E --> G["Coarse F0<br>(2a_f0/)"]
    E --> H["Raw F0<br>(2b-f0nsf/)"]
    
    F & G & H --> I["Model Training<br>(RVC Training Process)"]
    F --> J["Optional: FAISS Index Training<br>(train-index.py)"]
    J --> K["Feature Index<br>(.index file)"]
    
    I --> L["Trained Voice Model<br>(.pth file)"]
    K --> M["Inference Process"]
    L --> M
```

Sources: [infer/modules/train/preprocess.py](), [infer/modules/train/extract_feature_print.py](), [infer/modules/train/extract/extract_f0_print.py]()

## Feature Usage in Inference

During inference, both Hubert features and F0 features are extracted from the input audio and used in the voice conversion process:

```mermaid
flowchart TD
    A["Input Audio"] --> B["Audio Processing"]
    B --> C["Hubert Feature Extraction"]
    B --> D["F0 Extraction"]
    
    C --> E["Feature Vectors"]
    E --> F["Index Lookup<br>FAISS Similarity Search"]
    
    F --> G["Retrieved Target Features"]
    D --> H["F0 Processing<br>(Optional Pitch Shifting)"]
    
    G & H --> I["Neural Vocoder<br>Synthesis"]
    I --> J["Converted Voice Output"]
```

Sources: [tools/infer/infer-pm-index256.py](), [tools/app.py]()

## Utility in ONNX Export

The extracted features are also used when exporting models to ONNX format for deployment:

```python
model = OnnxRVC(model_path, vec_path=vec_name, sr=sampling_rate, hop_size=hop_size, device="cuda")
audio = model.inference(wav_path, sid, f0_method=f0_method, f0_up_key=f0_up_key)
```

Sources: [tools/onnx_inference_demo.py]()

## Hardware Considerations

Feature extraction can be performed on different hardware platforms:

| Hardware | Supported | Notes |
|----------|-----------|-------|
| CUDA (NVIDIA GPUs) | Yes | Fastest overall performance, especially for CREPE and RMVPE |
| ROCm (AMD GPUs) | Yes | Good performance but with some limitations |
| DirectML (Windows GPUs) | Yes | Compatible with various GPUs including Intel Arc |
| Intel IPEX | Yes | Optimized for Intel GPUs and CPUs |
| CPU only | Yes | Significantly slower, especially for neural methods |

The system uses environment variables and conditional imports to support different hardware platforms:

```python
device = sys.argv[1]
if "privateuseone" not in device:
    device = "cpu"
    if torch.cuda.is_available():
        device = "cuda"
    elif torch.backends.mps.is_available():
        device = "mps"
else:
    import torch_directml
    device = torch_directml.device(torch_directml.default_device())
```

Sources: [infer/modules/train/extract_feature_print.py:27-36](), [infer/modules/ipex/hijacks.py](), [infer/modules/ipex/attention.py]()

## Summary

Feature extraction in RVC consists of extracting Hubert features for content representation and F0 features for pitch information. These features are used during both training and inference, with optional indexing to enable the retrieval-based mechanism that gives RVC its name and effectiveness in voice conversion.

---

# Page: Model Training

# Model Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/config.py](configs/config.py)
- [infer-web.py](infer-web.py)
- [infer/lib/rmvpe.py](infer/lib/rmvpe.py)
- [infer/lib/train/data_utils.py](infer/lib/train/data_utils.py)
- [infer/lib/train/mel_processing.py](infer/lib/train/mel_processing.py)
- [infer/lib/train/utils.py](infer/lib/train/utils.py)
- [infer/modules/train/train.py](infer/modules/train/train.py)

</details>



This document provides a comprehensive guide to training voice conversion models using the Retrieval-based Voice Conversion WebUI system. It covers model configuration, training workflows, and optimization strategies. For information about data preprocessing before training, see [Data Preprocessing](#4.1). For feature extraction, see [Feature Extraction](#4.2).

## Model Architecture Overview

The RVC system uses a GAN-based architecture with two main components:

1. **Generator Network**: Converts input features into output audio
2. **Discriminator Network**: Distinguishes between real and generated audio

The system offers two model versions (v1 and v2) and can train models with or without pitch (F0) information.

```mermaid
flowchart TB
    subgraph "Training Architecture"
        direction TB
        InputFeature["Input Features<br>(HuBERT/Content)"] --> Generator
        F0["F0 Information<br>(Optional)"] --> Generator
        SpeakerID["Speaker ID"] --> Generator
        Generator --> GeneratedAudio["Generated Audio"]
        RealAudio["Real Audio<br>(Ground Truth)"] --> Discriminator
        GeneratedAudio --> Discriminator
        
        subgraph "Loss Calculation"
            Discriminator --> DiscriminatorLoss["Discriminator Loss"]
            GeneratedAudio --> ReconstructionLoss["Reconstruction Loss<br>(Mel + KL + Feature)"]
            
            DiscriminatorLoss --> TotalLoss["Total Loss"]
            ReconstructionLoss --> TotalLoss
        end
        
        TotalLoss --> BackProp["Backpropagation"]
        BackProp --> UpdateParams["Update Model Parameters"]
    end
```

Sources: [infer/modules/train/train.py:63-68](), [infer/modules/train/train.py:477-494]()

## Model Variants

The system supports different model architectures based on version and whether F0 (pitch) information is used:

| Model Version | F0 Support | Feature Dim | Generator Class | Discriminator Class |
|---------------|------------|-------------|-----------------|---------------------|
| v1            | Yes        | 256         | SynthesizerTrnMs256NSFsid | MultiPeriodDiscriminator |
| v1            | No         | 256         | SynthesizerTrnMs256NSFsid_nono | MultiPeriodDiscriminator |
| v2            | Yes        | 768         | SynthesizerTrnMs768NSFsid | MultiPeriodDiscriminatorV2 |
| v2            | No         | 768         | SynthesizerTrnMs768NSFsid_nono | MultiPeriodDiscriminatorV2 |

Sources: [infer/modules/train/train.py:57-68]()

## Training Configuration

### Configuration Files

The system uses JSON configuration files for different sampling rates and model versions:

```mermaid
flowchart LR
    Config["Config Files"] --> V1["Version 1"]
    Config --> V2["Version 2"]
    
    V1 --> V1_40k["40k.json"]
    V1 --> V1_48k["48k.json"]
    
    V2 --> V2_32k["32k.json"]
    V2 --> V2_48k["48k.json"]
```

Sources: [configs/config.py:24-30]()

### Training Parameters

The following parameters can be configured for training:

- **Sample Rate**: 32k, 40k, or 48k
- **Batch Size**: Number of samples in a training batch
- **Total Epochs**: Total number of training epochs
- **Save Frequency**: How often to save model checkpoints
- **F0 Mode**: Whether to use pitch information (1) or not (0)
- **Pretrained Models**: Optional paths to pretrained generator/discriminator models
- **GPU Configuration**: Which GPUs to use for training
- **Half-Precision**: Whether to use FP16 precision for faster training

Sources: [infer/lib/train/utils.py:307-337](), [infer-web.py:464-608]()

## Training Process Overview

The training process consists of these main steps:

```mermaid
flowchart TB
    PrepareData["1. Prepare Data<br>Create filelist.txt"] --> SetConfig["2. Set Configuration<br>Load/create config.json"]
    SetConfig --> InitModels["3. Initialize Models<br>Generator & Discriminator"]
    InitModels --> LoadPretrained["4. Load Pretrained Weights<br>(If available)"]
    LoadPretrained --> TrainLoop["5. Training Loop<br>For n epochs"]
    TrainLoop --> SaveCheckpoint["6. Save Checkpoint<br>At specified intervals"]
    TrainLoop --> SaveFinalModel["7. Save Final Model<br>After training completion"]
```

Sources: [infer-web.py:464-608](), [infer/modules/train/train.py:95-137](), [infer/modules/train/train.py:264-294]()

## Training Initialization

### Data Preparation

1. The system creates a `filelist.txt` containing paths to:
   - Ground truth audio files
   - Feature files (HuBERT)
   - F0 files (if F0 mode is enabled)
   - Speaker ID

2. Sample format of `filelist.txt` (with F0 enabled):
```
/path/to/0_gt_wavs/sample.wav|/path/to/3_feature768/sample.npy|/path/to/2a_f0/sample.wav.npy|/path/to/2b-f0nsf/sample.wav.npy|speaker_id
```

Sources: [infer-web.py:481-546]()

### Model Initialization

The training script initializes:

1. The appropriate Generator model (with or without F0)
2. A Discriminator model
3. AdamW optimizers for both models
4. Distributed Data Parallel (DDP) wrappers for multi-GPU training
5. A GradScaler for mixed-precision training

```mermaid
flowchart TB
    subgraph "Model Initialization"
        direction TB
        Config["Load Config Parameters"] --> ChooseArch["Choose Architecture<br>(F0/NoF0, v1/v2)"]
        ChooseArch --> InitGen["Initialize Generator"]
        ChooseArch --> InitDisc["Initialize Discriminator"]
        
        InitGen --> CreateOptimG["Create Generator Optimizer"]
        InitDisc --> CreateOptimD["Create Discriminator Optimizer"]
        
        CreateOptimG --> CheckPretrainG["Check Pretrained Generator"]
        CreateOptimD --> CheckPretrainD["Check Pretrained Discriminator"]
        
        CheckPretrainG --> LoadPretrainG["Load Pretrained Weights<br>(if available)"]
        CheckPretrainD --> LoadPretrainD["Load Pretrained Weights<br>(if available)"]
        
        LoadPretrainG --> WrapDDP["Wrap Models in DDP<br>(if multi-GPU)"]
        LoadPretrainD --> WrapDDP
    end
```

Sources: [infer/modules/train/train.py:162-254]()

## Training Loop

The training loop consists of the following steps for each batch:

1. **Load data**: Get spectrogram, waveform, phone features, pitch (if F0)
2. **Forward pass**: Generate audio using the generator model
3. **Discriminator update**:
   - Feed real and generated audio to discriminator
   - Calculate discriminator loss
   - Update discriminator weights
4. **Generator update**:
   - Calculate mel reconstruction loss, KL loss, feature matching loss
   - Calculate generator adversarial loss
   - Update generator weights
5. **Logging**: Log metrics to TensorBoard at specified intervals

```mermaid
flowchart TB
    subgraph "Training Loop Per Batch"
        direction TB
        LoadData["Load Batch Data"] --> ForwardPassG["Generator Forward Pass"]
        ForwardPassG --> DiscUpdate["Discriminator Update"]
        
        subgraph "Discriminator Training"
            DiscUpdate --> CalcDiscLoss["Calculate Discriminator Loss"]
            CalcDiscLoss --> BackpropD["Backpropagate Discriminator"]
            BackpropD --> UpdateD["Update Discriminator"]
        end
        
        UpdateD --> GenUpdate["Generator Update"]
        
        subgraph "Generator Training"
            GenUpdate --> CalcGenLoss["Calculate Generator Losses:<br>Adversarial + Reconstruction + KL + Feature"]
            CalcGenLoss --> BackpropG["Backpropagate Generator"]
            BackpropG --> UpdateG["Update Generator"]
        end
        
        UpdateG --> LogMetrics["Log Metrics<br>(if interval reached)"]
    end
```

Sources: [infer/modules/train/train.py:396-561]()

### Loss Functions

The training uses several loss components:

1. **Discriminator Loss**: Adversarial loss for real vs. generated samples
2. **Generator Adversarial Loss**: Fool the discriminator
3. **Mel Reconstruction Loss**: L1 loss between original and generated mel spectrograms
4. **KL Divergence Loss**: Regularization for latent space
5. **Feature Matching Loss**: Match intermediate features in the discriminator

Sources: [infer/modules/train/train.py:474-494]()

## Checkpointing and Model Saving

The system saves model checkpoints in two ways:

1. **Regular Checkpoints**: Full model states saved at specified intervals
   - `G_*.pth`: Generator checkpoint
   - `D_*.pth`: Discriminator checkpoint

2. **Final Model**: After training completes, a standalone model is extracted
   - Contains only necessary information for inference
   - Includes metadata about sample rate, F0 usage, version

```mermaid
flowchart TB
    subgraph "Model Checkpoint System"
        direction TB
        TrainEpoch["Training Epoch"] --> CheckSaveInterval["Check if Save Interval Reached"]
        CheckSaveInterval -- "Yes" --> SaveCheckpoints["Save Full Checkpoints<br>(G_*.pth, D_*.pth)"]
        CheckSaveInterval -- "No" --> TrainEpoch
        
        SaveCheckpoints --> CheckFinalEpoch["Check if Final Epoch"]
        CheckFinalEpoch -- "Yes" --> ExtractFinalModel["Extract Inference Model<br>(*.pth)"]
        CheckFinalEpoch -- "No" --> TrainEpoch
    end
```

Sources: [infer/modules/train/train.py:564-635]()

## Multi-GPU Training

The system uses PyTorch's Distributed Data Parallel (DDP) for multi-GPU training:

1. A separate training process is spawned for each GPU
2. The `DistributedBucketSampler` ensures efficient batching across GPUs
3. Gradients are synchronized across GPUs automatically by DDP

```mermaid
flowchart TB
    subgraph "Multi-GPU Training Architecture"
        direction TB
        MainProcess["Main Process<br>infer/modules/train/train.py:main()"] --> SpawnProcesses["Spawn Process Per GPU"]
        
        SpawnProcesses --> GPU0["GPU 0 Process<br>Rank 0"]
        SpawnProcesses --> GPU1["GPU 1 Process<br>Rank 1"]
        SpawnProcesses --> GPUn["GPU n Process<br>Rank n"]
        
        GPU0 --> InitDDP0["Initialize DDP<br>Create Model Copy"]
        GPU1 --> InitDDP1["Initialize DDP<br>Create Model Copy"]
        GPUn --> InitDDPn["Initialize DDP<br>Create Model Copy"]
        
        InitDDP0 --- SyncGradients["Synchronize Gradients<br>Across GPUs"]
        InitDDP1 --- SyncGradients
        InitDDPn --- SyncGradients
        
        SyncGradients --> UpdateModels["Update All Model Copies"]
    end
```

Sources: [infer/modules/train/train.py:95-118](), [infer/modules/train/train.py:129-136](), [infer/modules/train/train.py:202-206]()

## Advanced Training Options

### Using Pretrained Models

The system supports starting from pretrained models to speed up training:

1. Specify paths to pretrained Generator and Discriminator models
2. The system will load weights that match the current model architecture
3. Mismatched layers will be initialized randomly

Sources: [infer/modules/train/train.py:208-254]()

### Caching Data in GPU

For faster training, data can be cached in GPU memory:

1. Set `if_cache_data_in_gpu` to 1 (enabled)
2. On the first epoch, data is loaded and stored in GPU memory
3. Subsequent epochs reuse the cached data, avoiding CPU-GPU transfers

Sources: [infer/modules/train/train.py:315-392]()

### Mixed Precision Training

The system uses mixed precision (FP16) training to improve performance:

1. Model calculations use lower precision where possible
2. A `GradScaler` scales gradients to prevent underflow
3. This is controlled by the `fp16_run` setting in config files

Sources: [infer/modules/train/train.py:429-444](), [infer/modules/train/train.py:486-494]()

## Monitoring Training Progress

Training progress can be monitored in several ways:

1. **Console Output**: Displays loss values and learning rate
2. **Log Files**: Detailed logs in `logs/experiment_name/train.log`
3. **TensorBoard**: Visualize loss curves and spectrograms
   - Loss components
   - Learning rate
   - Gradient norms
   - Example spectrograms (original vs. generated)

```mermaid
flowchart LR
    Training["Training Process"] --> ConsoleOutput["Console Output<br>Loss Values & LR"]
    Training --> LogFile["Log File<br>train.log"]
    Training --> TensorBoard["TensorBoard<br>Visualizations"]
    
    TensorBoard --> LossCurves["Loss Curves"]
    TensorBoard --> SpectrogramViz["Spectrogram<br>Visualizations"]
    TensorBoard --> GradientStats["Gradient Statistics"]
```

Sources: [infer/modules/train/train.py:502-560]()

## Command Line Usage

For advanced users, the training can be initiated directly through the command line:

```bash
python infer/modules/train/train.py -e "experiment_name" -sr 40k -f0 1 -bs 16 -g 0,1 -te 100 -se 10 -pg "path/to/pretrained_G.pth" -pd "path/to/pretrained_D.pth" -l 1 -c 0 -sw 1 -v v2
```

Parameters:
- `-e`: Experiment directory name
- `-sr`: Sample rate (32k/40k/48k)
- `-f0`: Use F0 (1) or not (0)
- `-bs`: Batch size
- `-g`: GPU indices to use
- `-te`: Total epochs
- `-se`: Save frequency (epochs)
- `-pg`: Pretrained generator path
- `-pd`: Pretrained discriminator path
- `-l`: Save latest model only (1) or all checkpoints (0)
- `-c`: Cache data in GPU (1) or not (0)
- `-sw`: Save extracted weights in weights directory (1) or not (0)
- `-v`: Model version (v1/v2)

Sources: [infer/lib/train/utils.py:307-390]()

## Training via Web UI

The WebUI provides an intuitive interface for training with the following workflow:

```mermaid
flowchart TB
    subgraph "WebUI Training Workflow"
        direction TB
        DataDir["1. Select Dataset Directory"] --> ConfigOptions["2. Configure Training Options<br>- Sample Rate<br>- F0 Mode<br>- Speaker ID<br>- Version<br>- Batch Size<br>- Save Frequency<br>- Pretrained Models"]
        
        ConfigOptions --> PreProcess["3. Preprocess Dataset"]
        PreProcess --> ExtractFeatures["4. Extract F0 & HuBERT Features"]
        ExtractFeatures --> TrainModel["5. Train Model"]
        TrainModel --> TrainIndex["6. Train Index<br>(After Training)"]
    end
```

Sources: [infer-web.py:714-778]()

## Troubleshooting Common Issues

| Issue | Possible Causes | Solutions |
|-------|-----------------|-----------|
| Out of memory errors | Batch size too large, model too big | Reduce batch size, use half precision, reduce segment size |
| NaN loss values | Learning rate too high, gradient explosion | Reduce learning rate, check data normalization |
| Slow training | Data loading bottleneck, CPU feature extraction | Enable GPU caching, use more preprocessing workers |
| Poor voice quality | Insufficient training, poor data quality | Train longer, ensure clean audio source data |
| Training crashes | CUDA errors, insufficient system resources | Update GPU drivers, close other applications |

Sources: [infer/modules/train/train.py:193-254](), [configs/config.py:164-200]()

## Recommended Training Configurations

For different hardware configurations:

| Hardware | Sample Rate | Batch Size | Half Precision | Cache in GPU | Notes |
|----------|-------------|------------|----------------|--------------|-------|
| 1x NVIDIA RTX 3090 (24GB) | 48k | 16-24 | Yes | Yes | Can train v2 models comfortably |
| 1x NVIDIA RTX 3080 (10GB) | 40k | 8-12 | Yes | No | May need smaller batch for v2 models |
| 1x NVIDIA RTX 2060 (6GB) | 40k | 4-6 | Yes | No | Better to use v1 models |
| Multiple GPUs | 48k | 16 per GPU | Yes | Optional | Scale total batch size with GPUs |
| CPU only | 32k | 1-2 | No | No | Very slow, not recommended |

Sources: [configs/config.py:183-199](), [infer-web.py:102-119]()

---

# Page: Model Management

# Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [infer-web.py](infer-web.py)
- [infer/lib/infer_pack/attentions_onnx.py](infer/lib/infer_pack/attentions_onnx.py)
- [infer/lib/infer_pack/models_onnx.py](infer/lib/infer_pack/models_onnx.py)
- [infer/modules/onnx/export.py](infer/modules/onnx/export.py)

</details>



Model Management in the Retrieval-based Voice Conversion WebUI provides tools for handling trained voice conversion models. This page covers checkpoint manipulation, model information viewing and modification, model extraction, model fusion, and ONNX export functionality.

For information about training new models, see [Model Training](#4.3). For details on using models for inference, see [Core Voice Conversion Process](#3.1).

## Overview

The RVC WebUI provides several model management capabilities that allow users to work with trained models (.pth files) in various ways. These capabilities are accessible through the WebUI interface and are implemented across several modules.

```mermaid
graph TD
    User["User"] --> WebUI["WebUI Interface"]
    WebUI --> ModelMgmt["Model Management"]
    
    ModelMgmt --> ViewInfo["View Model Info\nshow_info()"]
    ModelMgmt --> ChangeInfo["Modify Model Info\nchange_info()"]
    ModelMgmt --> ExtractModel["Extract Smaller Model\nextract_small_model()"]
    ModelMgmt --> MergeModels["Merge Models\nmerge()"]
    ModelMgmt --> ExportONNX["Export to ONNX\nexport_onnx()"]
    
    ViewInfo --> ModelFile["Model File (.pth)"]
    ChangeInfo --> ModelFile
    ExtractModel --> ModelFile
    MergeModels --> |"Input"| ModelFile
    MergeModels --> |"Output"| NewModelFile["New Model File (.pth)"]
    ExportONNX --> |"Input"| ModelFile
    ExportONNX --> |"Output"| ONNXFile["ONNX Model (.onnx)"]
    
    style ModelMgmt fill:#f5f5f5,stroke:#333,stroke-width:2px
```

Sources: [infer-web.py:10-15]()

## Model Information Management

### Viewing Model Information

RVC models are stored in `.pth` files that contain both the model weights and configuration information. The WebUI allows users to view this information to understand the capabilities and settings of a model.

Key information stored in models includes:
- Sample rate (e.g., 40kHz, 48kHz)
- Whether the model uses F0 (pitch) information
- The version of the model (v1 or v2)

The model information is typically stored in a `train.log` file alongside the model checkpoint and can be accessed programmatically using the `change_info_` function.

```mermaid
flowchart LR
    ModelPath["Model Path"] --> CheckLogFile["Check for train.log"]
    CheckLogFile --> ParseLog["Parse log information"]
    ParseLog --> ExtractInfo["Extract sample rate, F0 setting, version"]
    ExtractInfo --> DisplayInfo["Display model information"]
```

Sources: [infer-web.py:782-795]()

### Modifying Model Information

The WebUI also provides functionality to modify model metadata without affecting the model's performance. This is useful for correcting mistakes or updating information.

Modifiable model information includes:
- Version information (v1/v2)
- Sample rate
- F0 (pitch) information flag

Sources: [infer-web.py:11]()

## Model Transformation

### Model Extraction

The RVC system includes functionality to extract a smaller, more deployable model from a full training checkpoint. This process, implemented in `extract_small_model()`, reduces model size by removing components only needed during training (such as the discriminator) while preserving inference capabilities.

Benefits of extracted models:
- Smaller file size
- Faster loading times
- More suitable for deployment and sharing

```mermaid
flowchart LR
    FullModel["Full Model Checkpoint"] --> ExtractFunction["extract_small_model()"]
    ExtractFunction --> |"Remove training-only components"| SmallModel["Small Model"]
    
    subgraph "Full Model Contents"
        FullGenerator["Generator Network"]
        Discriminator["Discriminator Network"]
        TrainingMetadata["Training Metadata"]
        OptimizationStates["Optimization States"]
    end
    
    subgraph "Small Model Contents"
        SmallGenerator["Generator Network"]
        InferenceMetadata["Inference Metadata"]
    end
```

Sources: [infer-web.py:12]()

### Model Fusion (Checkpoint Merging)

The model fusion functionality, implemented in the `merge()` function, allows combining multiple models to create a new model that blends characteristics from its components. This is particularly useful for creating hybrid voice models that incorporate qualities from multiple sources.

The merging process works through weighted interpolation of model parameters, where users can control the influence of each source model on the final result.

```mermaid
flowchart LR
    ModelA["Source Model A"] --> MergeProcess["Merge Process"]
    ModelB["Source Model B"] --> MergeProcess
    ModelC["Source Model C (optional)"] --> MergeProcess
    MergeProcess --> WeightedBlend["Weighted Parameter Blending"]
    WeightedBlend --> MergedModel["Merged Model"]
    
    WeightConfig["Weight Configuration\n(e.g., A:0.5, B:0.3, C:0.2)"] --> MergeProcess
```

Sources: [infer-web.py:13]()

## ONNX Export

### What is ONNX?

ONNX (Open Neural Network Exchange) is an open format designed to represent machine learning models. Exporting RVC models to ONNX format enables:
- Cross-platform deployment
- Integration with other systems and frameworks
- Performance optimization through ONNX runtime
- Deployment on devices without PyTorch dependencies

### Export Process

The RVC WebUI provides functionality to export trained PyTorch models to ONNX format through the `export_onnx()` function.

```mermaid
flowchart TD
    ModelPath["Model Path (.pth)"] --> LoadModel["Load PyTorch Model"]
    LoadModel --> PrepareInputs["Prepare Sample Inputs"]
    PrepareInputs --> ConfigureExport["Configure Export Parameters"]
    ConfigureExport --> RunExport["Run torch.onnx.export()"]
    RunExport --> SimplifyModel["Simplify Model (onnxsim)"]
    SimplifyModel --> SaveModel["Save ONNX Model"]
    
    subgraph "Sample Inputs"
        Phone["phone: (1, 200, 256/768)"]
        PhoneLengths["phone_lengths: [200]"]
        Pitch["pitch: (1, 200)"]
        PitchF["pitchf: (1, 200)"]
        Speaker["ds: [0]"]
        Random["rnd: (1, 192, 200)"]
    end
    
    Phone --> PrepareInputs
    PhoneLengths --> PrepareInputs
    Pitch --> PrepareInputs
    PitchF --> PrepareInputs
    Speaker --> PrepareInputs
    Random --> PrepareInputs
```

The export process includes several key steps:
1. Loading the PyTorch model from the .pth file
2. Preparing sample inputs for tracing the model
3. Setting dynamic axes for variable-length inputs
4. Running the PyTorch ONNX export function
5. Simplifying the model with onnxsim
6. Saving the final ONNX model

Key technical details:
- The export supports both v1 (256-dimensional) and v2 (768-dimensional) models
- The process exports models in FP32 precision for maximum compatibility
- Dynamic axes are configured to handle variable-length inputs during inference

Sources: [infer/modules/onnx/export.py:6-54](), [infer-web.py:181-185](), [infer/lib/infer_pack/models_onnx.py:529-649]()

## Implementation Details

The model management functionality is implemented across several files:

| Feature | Primary Implementation | Description |
|---------|------------------------|-------------|
| View Model Info | `change_info_` in infer-web.py | Reads and parses model information from train.log file |
| Change Model Info | `change_info` (imported) | Modifies metadata in model checkpoint files |
| Extract Small Model | `extract_small_model` (imported) | Creates deployment-ready models by removing training components |
| Merge Models | `merge` (imported) | Blends multiple model checkpoints with configurable weights |
| ONNX Export | `export_onnx` in modules/onnx/export.py | Converts PyTorch models to ONNX format |

The model import, transformation, and export functions interact with the underlying model architecture:

```mermaid
graph TD
    ckpt["Checkpoint (.pth)"] --> |"Load"| model["SynthesizerTrnMsNSFsidM"]
    
    subgraph "Model Architecture"
        model --> encoder["Text Encoder (enc_p)"]
        model --> decoder["NSF Generator (dec)"]
        model --> posterior["Posterior Encoder (enc_q)"]
        model --> flow["Residual Coupling (flow)"]
        model --> embeddings["Speaker Embeddings (emb_g)"]
    end
    
    model --> |"Save/Export"| outputs["Model Outputs (.pth/.onnx)"]
    
    subgraph "Export Configuration"
        inputs["Input Definitions"]
        dynamicAxes["Dynamic Axes"]
        version["ONNX Version"]
    end
    
    inputs --> |"Configure"| export["export_onnx()"]
    dynamicAxes --> |"Configure"| export
    version --> |"Configure"| export
    model --> |"Convert"| export
    export --> outputs
```

Sources: [infer/lib/infer_pack/models_onnx.py:529-649](), [infer/modules/onnx/export.py:6-54]()

## WebUI Integration

The model management features are integrated into the WebUI system through the Gradio interface. The functions are connected to UI elements that allow users to:

1. Upload model files
2. View model information
3. Configure and execute model transformations
4. Export models to different formats

The implementation leverages Gradio components such as buttons, dropdowns, and text inputs to provide an intuitive interface for these operations.

Sources: [infer-web.py:809-1107]()

## Best Practices

When working with RVC model management features, consider the following best practices:

1. **Model Extraction**: Always extract a small model before deployment to reduce file size and improve loading times.

2. **Model Merging**: 
   - Start with models that have similar characteristics (same sample rate, both with F0 or both without)
   - Use balanced weights for initial experiments, then refine
   - Test merged models thoroughly to ensure desired voice qualities are achieved

3. **ONNX Export**:
   - Verify the exported model works correctly by comparing inference results with the PyTorch model
   - For production deployment, consider quantizing the model for better performance
   - Be aware that not all PyTorch operations may be supported in ONNX

By following these practices, you can effectively manage your RVC models and optimize them for various use cases.

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/genlocale.yml](.github/workflows/genlocale.yml)
- [.github/workflows/pull_format.yml](.github/workflows/pull_format.yml)
- [.github/workflows/push_format.yml](.github/workflows/push_format.yml)
- [.github/workflows/sync_dev.yml](.github/workflows/sync_dev.yml)
- [.github/workflows/unitest.yml](.github/workflows/unitest.yml)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [Retrieval_based_Voice_Conversion_WebUI.ipynb](Retrieval_based_Voice_Conversion_WebUI.ipynb)
- [Retrieval_based_Voice_Conversion_WebUI_v2.ipynb](Retrieval_based_Voice_Conversion_WebUI_v2.ipynb)
- [docs/en/README.en.md](docs/en/README.en.md)
- [docs/fr/README.fr.md](docs/fr/README.fr.md)
- [docs/jp/README.ja.md](docs/jp/README.ja.md)
- [docs/kr/Changelog_KO.md](docs/kr/Changelog_KO.md)
- [docs/kr/README.ko.han.md](docs/kr/README.ko.han.md)
- [docs/kr/README.ko.md](docs/kr/README.ko.md)
- [docs/pt/README.pt.md](docs/pt/README.pt.md)
- [docs/tr/README.tr.md](docs/tr/README.tr.md)

</details>



This page provides essential information for developers who want to understand, modify, or contribute to the Retrieval-based Voice Conversion WebUI codebase. This document covers the project structure, dependency management, internationalization system, Docker deployment capabilities, and CI/CD workflows.

For information about actual voice conversion functionality, see [Voice Conversion System](#3), and for details about the training pipeline, see [Training Pipeline](#4).

## Project Structure

The RVC (Retrieval-based Voice Conversion) project follows an organized structure to manage its various components, including web interfaces, core voice conversion modules, training systems, and internationalization support.

```mermaid
graph TD
    subgraph "Repository Root"
        ROOT["RVC Repository"]
        CONFIG["Configuration Files"]
        ENTRYPOINTS["Entry Point Scripts"]
        MODULES["Core Modules"]
        ASSETS["Assets Directory"]
        I18N["i18n Directory"]
        DOCS["Documentation"]
        TOOLS["Utility Tools"]
        GH["GitHub Workflows"]
    end

    ROOT --> CONFIG
    ROOT --> ENTRYPOINTS
    ROOT --> MODULES
    ROOT --> ASSETS
    ROOT --> I18N
    ROOT --> DOCS
    ROOT --> TOOLS
    ROOT --> GH

    CONFIG --> CFG1["requirements*.txt - Dependencies"]
    CONFIG --> CFG2["pyproject.toml - Poetry config"]
    CONFIG --> CFG3[".gitignore - Excluded files"]

    ENTRYPOINTS --> EP1["infer-web.py - Web UI"]
    ENTRYPOINTS --> EP2["gui_v1.py - Realtime GUI"]

    MODULES --> MOD1["infer/ - Inference & training code"]
    MODULES --> MOD2["configs/ - System configuration"]
    MODULES --> MOD3["lib/ - Core libraries"]

    ASSETS --> AST1["hubert/ - Feature extraction models"]
    ASSETS --> AST2["pretrained/ - Base models"]
    ASSETS --> AST3["uvr5_weights/ - Audio separation models"]

    I18N --> I18N1["locale/ - Translation files"]
    I18N --> I18N2["scan_i18n.py - i18n scanner"]
    I18N --> I18N3["locale_diff.py - Translation diff generator"]

    DOCS --> DOC1["en/ - English documentation"]
    DOCS --> DOC2["jp/ - Japanese documentation"]
    DOCS --> DOC3["kr/ - Korean documentation"]
    DOCS --> DOC4["fr/ - French documentation"]
    DOCS --> DOC5["tr/ - Turkish documentation"]
    DOCS --> DOC6["pt/ - Portuguese documentation"]

    TOOLS --> TOOL1["download_models.py - Model downloader"]
    TOOLS --> TOOL2["other utility scripts"]

    GH --> GH1["unitest.yml - Testing workflow"]
    GH --> GH2["genlocale.yml - i18n sync"]
    GH --> GH3["push_format.yml - Code formatting"]
    GH --> GH4["docker.yml - Docker build & publish"]
```

Sources: [README.md](), [.gitignore](), [.github/workflows/genlocale.yml](), [.github/workflows/unitest.yml]()

### Key Files and Their Purposes

| File/Directory | Purpose |
|----------------|---------|
| `infer-web.py` | Main entry point for web-based UI for training and inference |
| `gui_v1.py` | Entry point for real-time voice conversion GUI |
| `infer/` | Contains modules for inference, training, and models |
| `i18n/` | Contains internationalization framework and translation files |
| `assets/` | Storage for pre-trained models and weights |
| `docs/` | Documentation in multiple languages |
| `tools/` | Utility scripts for tasks like downloading models |
| `.github/workflows/` | CI/CD configuration files |
| `requirements*.txt` | Dependency specifications for different platforms |

Sources: [README.md](), [.gitignore]()

## Dependency Management

The RVC project uses a flexible dependency management approach, supporting both traditional pip-based installation and Poetry for more advanced dependency management. This allows the project to accommodate various hardware platforms and operating systems.

### Platform-Specific Requirements Files

```mermaid
flowchart TD
    subgraph "Dependency Management"
        START["User Environment"]
        
        START --> PLATFORM{"Which Platform?"}
        
        PLATFORM -->|"NVIDIA GPU"| NVIDIA["requirements.txt"]
        PLATFORM -->|"AMD/Intel GPU (Windows)"| DML["requirements-dml.txt"]
        PLATFORM -->|"AMD GPU (Linux)"| ROCM["requirements-amd.txt"]
        PLATFORM -->|"Intel GPU (Linux)"| IPEX["requirements-ipex.txt"]
        
        NVIDIA --> PYTORCH["PyTorch with CUDA"]
        DML --> PYTORCH_DML["PyTorch with DirectML"]
        ROCM --> PYTORCH_ROCM["PyTorch with ROCm"]
        IPEX --> PYTORCH_IPEX["PyTorch with IPEX"]
        
        PYTORCH & PYTORCH_DML & PYTORCH_ROCM & PYTORCH_IPEX --> COMMON["Common Dependencies"]
        
        COMMON --> FAISS["FAISS for feature retrieval"]
        COMMON --> GRADIO["Gradio for Web UI"]
        COMMON --> AUDIO["Audio Processing Libraries"]
    end
```

Sources: [README.md:64-90](), [docs/en/README.en.md:61-102]()

The project uses different requirement files for different hardware platforms:

| Requirements File | Target Platform | Key Dependencies |
|-------------------|-----------------|------------------|
| `requirements.txt` | NVIDIA GPUs | PyTorch with CUDA |
| `requirements-dml.txt` | AMD/Intel GPUs on Windows | PyTorch with DirectML |
| `requirements-amd.txt` | AMD GPUs on Linux | PyTorch with ROCm |
| `requirements-ipex.txt` | Intel GPUs on Linux | PyTorch with IPEX |

### Poetry Integration

For more advanced dependency management, the project supports Poetry:

```bash
# Install Poetry
curl -sSL https://install.python-poetry.org | python3 -

# Initialize Poetry in the project directory
poetry init -n
poetry env use "path to your python.exe"

# Install dependencies
poetry install
```

Poetry is particularly useful for managing Python version conflicts and creating reproducible environments.

Sources: [README.md:91-102](), [docs/en/README.en.md:78-86]()

## Internationalization (i18n)

The RVC project features a comprehensive internationalization system to support multiple languages. The system uses JSON-based translation files and includes automated workflows for keeping translations synchronized.

```mermaid
flowchart TD
    subgraph "i18n System"
        DEV["Developer adds/modifies UI text"]
        SCAN["scan_i18n.py detects changes"]
        DIFF["locale_diff.py generates diffs"]
        PR["GitHub Action creates Pull Request"]
        MERGE["Updated translations merged"]
        
        DEV --> SCAN
        SCAN --> DIFF
        DIFF --> PR
        PR --> MERGE
        MERGE --> RUNTIME["Runtime language selection"]
        
        RUNTIME --> DETECT["System language detection"]
        RUNTIME --> USER["User language selection"]
        
        DETECT & USER --> LOAD["Load appropriate locale"]
        LOAD --> UI["Localized UI"]
    end
```

Sources: [.github/workflows/genlocale.yml]()

### Supported Languages

The project currently supports the following languages:

- English (en_US)
- Chinese Simplified (zh_CN)
- Japanese (ja_JP)
- Korean (ko_KR)
- French (fr_FR)
- Turkish (tr_TR)
- Portuguese (pt_PT)

### Translation Workflow

1. UI text is defined in the code
2. The `scan_i18n.py` script detects translatable strings
3. The `locale_diff.py` script generates diffs between current translations and needed translations
4. A GitHub Action (`genlocale.yml`) automatically creates a Pull Request with updated translation JSONs
5. When merged, the new translations become available to users

### Adding New Translations

To add support for a new language:

1. Create a new JSON file in the `i18n/locale` directory
2. Add translations for all existing keys
3. Update the language selection UI to include the new language

Sources: [.github/workflows/genlocale.yml:1-38]()

## Docker Deployment

The RVC project supports deployment via Docker, making it easy to run in containerized environments without worrying about dependencies.

```mermaid
flowchart LR
    subgraph "Docker Deployment"
        TAG["New version tagged"]
        ACTION["docker.yml workflow triggered"]
        BUILD["Docker image built for multiple architectures"]
        PUSH["Image pushed to GitHub Container Registry"]
        DEPLOY["Users pull and deploy container"]
        
        TAG --> ACTION
        ACTION --> BUILD
        BUILD --> PUSH
        PUSH --> DEPLOY
    end
```

Sources: [.github/workflows/docker.yml]()

### Docker Workflow

1. A new version is tagged in the repository
2. The `docker.yml` GitHub Action workflow is triggered
3. Docker images are built for multiple architectures (linux/amd64, linux/arm64)
4. Images are published to GitHub Container Registry (ghcr.io)
5. Users can pull and run the container

The Docker workflow support makes it easier for users to deploy the application without dealing with dependency management themselves.

Sources: [.github/workflows/docker.yml:1-71]()

## CI/CD Workflows

The RVC project uses GitHub Actions for continuous integration and deployment, automating testing, code formatting, and release processes.

```mermaid
flowchart TD
    subgraph "CI/CD Workflows"
        PR["Pull Request Created"]
        PUSH["Push to Branch"]
        TAG["Version Tagged"]
        
        PR --> CHECK["pull_format.yml checks PR format"]
        PR --> TEST["unitest.yml runs tests"]
        
        CHECK -->|"Invalid (non-dev target)"| CLOSE["PR closed"]
        CHECK -->|"Valid"| FORMAT["code formatted with Black"]
        
        PUSH --> I18N["genlocale.yml syncs translations"]
        PUSH --> FORMAT
        
        FORMAT --> COMMIT["Formatted code committed"]
        
        PUSH -->|"to dev branch"| DEV["dev branch"]
        DEV -->|"Manual trigger sync_dev.yml"| SYNC["Sync to main branch"]
        SYNC --> MAIN["main branch"]
        
        MAIN --> TAG
        TAG --> DOCKER["docker.yml builds image"]
        DOCKER --> PUBLISH["Publish to registry"]
    end
```

Sources: [.github/workflows/unitest.yml](), [.github/workflows/push_format.yml](), [.github/workflows/pull_format.yml](), [.github/workflows/sync_dev.yml]()

### Key Workflows

| Workflow | File | Purpose |
|----------|------|---------|
| Unit Testing | `unitest.yml` | Runs tests across multiple Python versions |
| Pull Request Format | `pull_format.yml` | Ensures PRs are correctly targeted to dev branch |
| Code Formatting | `push_format.yml` | Automatically formats code with Black |
| i18n Sync | `genlocale.yml` | Synchronizes translation files |
| Branch Sync | `sync_dev.yml` | Merges dev into main branch |
| Docker Build | `docker.yml` | Builds and publishes Docker images |

### Development Workflow Guidelines

1. Development should be done on the `dev` branch or in feature branches
2. Pull requests should always target the `dev` branch (PRs to `main` are automatically closed)
3. Code is automatically formatted using Black when pushed
4. Translation files are automatically synchronized
5. The `main` branch is updated from `dev` using a manual workflow trigger
6. Docker images are built automatically when new versions are tagged

Sources: [.github/workflows/unitest.yml:1-37](), [.github/workflows/push_format.yml:1-53](), [.github/workflows/pull_format.yml:1-49](), [.github/workflows/genlocale.yml:1-38](), [.github/workflows/sync_dev.yml:1-24]()

## Contributing to the Project

To contribute to the RVC project, follow these guidelines:

1. Fork the repository
2. Create a branch from `dev` for your changes
3. Make your changes, ensuring tests pass
4. Format your code using Black (`black .`)
5. Create a pull request targeting the `dev` branch
6. Wait for automated checks to pass and for maintainers to review

The project uses the MIT license, allowing for open use, modification, and distribution.

Sources: [LICENSE]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/en/README.en.md](docs/en/README.en.md)
- [docs/fr/README.fr.md](docs/fr/README.fr.md)
- [docs/jp/README.ja.md](docs/jp/README.ja.md)
- [docs/kr/Changelog_KO.md](docs/kr/Changelog_KO.md)
- [docs/kr/README.ko.han.md](docs/kr/README.ko.han.md)
- [docs/kr/README.ko.md](docs/kr/README.ko.md)
- [docs/pt/README.pt.md](docs/pt/README.pt.md)
- [docs/tr/README.tr.md](docs/tr/README.tr.md)
- [infer-web.py](infer-web.py)

</details>



This document provides an overview of the Retrieval-based Voice Conversion WebUI (RVC) project structure, including its directory organization, key components, and how they interact. It serves as a technical guide for developers who want to understand the codebase architecture and contribute to the project.

For information about installing and setting up the system, see [Installation and Setup](#1.1). For details on the voice conversion process itself, see [Core Voice Conversion Process](#3.1).

## Overview of System Architecture

The RVC project is organized around two main user interfaces: a comprehensive web interface for training and inference, and a real-time GUI for low-latency voice conversion. Both interfaces interact with core components that handle voice conversion, audio processing, and model management.

```mermaid
graph TD
    subgraph "User Interfaces"
        A["infer-web.py<br>Web Interface"] 
        B["gui_v1.py<br>Real-time GUI"]
    end
    
    subgraph "Core Components"
        C["VC Module<br>(Voice Conversion)"]
        D["UVR5<br>(Audio Separation)"]
        E["Training Pipeline"]
        F["Model Management"]
    end
    
    subgraph "Resources"
        G["Assets<br>(Pre-trained Models)"]
        H["Weights<br>(User Models)"]
        I["FAISS Indices"]
    end
    
    A --> C
    A --> D
    A --> E
    A --> F
    
    B --> C
    
    C --> G
    C --> H
    C --> I
    
    E --> H
    E --> I
    
    F --> H
```

Sources: [infer-web.py:1-67](), [README.md:24-45]()

## Root Directory Structure

The repository is organized into several key directories, each with a specific purpose:

```mermaid
graph TD
    root["Root Directory"] --> A["assets/"]
    root --> B["configs/"]
    root --> C["docs/"]
    root --> D["i18n/"]
    root --> E["infer/"]
    root --> F["logs/"]
    root --> G["tools/"]
    root --> H["weights/"]
    root --> I["TEMP/"]
    
    A --> A1["hubert/"]
    A --> A2["pretrained/"]
    A --> A3["pretrained_v2/"]
    A --> A4["uvr5_weights/"]
    A --> A5["weights/"]
    
    E --> E1["lib/"]
    E --> E2["modules/"]
    
    E2 --> E2A["vc/"]
    E2 --> E2B["uvr5/"]
    
    F --> F1["Model Experiment Dirs"]
```

Sources: [infer-web.py:40-48](), [.gitignore:13-26]()

### Key Directories Explained

- **assets/**: Contains pre-trained models and weights
  - **hubert/**: Contains the HuBERT base model used for feature extraction
  - **pretrained/**: Pre-trained models for v1 version
  - **pretrained_v2/**: Pre-trained models for v2 version
  - **uvr5_weights/**: Weights for the UVR5 (Ultimate Vocal Remover) model
  
- **configs/**: Configuration files for the application
  
- **docs/**: Documentation files in multiple languages
  
- **i18n/**: Internationalization resources

- **infer/**: Core inference and training code
  - **lib/**: Library code used by the inference modules
  - **modules/**: Module implementations
    - **vc/**: Voice conversion module
    - **uvr5/**: Audio source separation module
    
- **logs/**: Training logs and experiments data

- **tools/**: Utility scripts for tasks like model downloading

- **weights/**: User-trained models

- **TEMP/**: Temporary files directory

Sources: [infer-web.py:40-48](), [README.md:115-154]()

## Entry Points

The project has two main entry points:

### Web Interface (infer-web.py)

The main entry point that provides a comprehensive web UI for both training and inference. It uses Gradio to create the interface.

```mermaid
graph TD
    subgraph "Web Interface (infer-web.py)"
        A1["Config Loading"]
        A2["Model Initialization"]
        A3["Gradio UI Setup"]
        A4["Tabs and Features"]
        
        A1 --> A2 --> A3 --> A4
        
        A4 --> B1["Inference Tab"]
        A4 --> B2["Batch Processing Tab"]
        A4 --> B3["Training Tab"]
        A4 --> B4["UVR5 Tab"]
        A4 --> B5["Model Management Tab"]
    end
    
    B1 --> C1["VC.vc_single()"]
    B2 --> C2["VC.vc_multi()"]
    B3 --> D1["preprocess_dataset()"]
    B3 --> D2["extract_f0_feature()"]
    B3 --> D3["train1key()"]
    B5 --> E1["extract_small_model()"]
    B5 --> E2["merge()"]
```

Sources: [infer-web.py:1-20](), [infer-web.py:52-66](), [infer-web.py:807-968]()

### Real-time GUI (gui_v1.py)

A specialized interface for real-time voice conversion with low latency, designed for use cases like streaming or live performance.

```mermaid
graph TD
    subgraph "Real-time GUI (gui_v1.py)"
        F1["Audio Device Setup"]
        F2["Model Loading"]
        F3["Real-time Processing"]
        F4["Low-latency Pipeline"]
        
        F1 --> F2 --> F3 --> F4
    end
```

Sources: [README.md:31-46]()

## Core Components

### Voice Conversion (VC) Module

The VC module is the central component responsible for transforming voice from one speaker to another. It uses a retrieval-based approach to replace source features with training-set features to minimize tone leakage.

```mermaid
graph LR
    subgraph "Voice Conversion Process"
        A["Input Audio"] --> B["HuBERT<br>Feature Extraction"]
        A --> C["F0/Pitch Extraction"]
        
        B --> D["Feature Retrieval<br>(FAISS Index)"]
        C --> E["F0 Modification"]
        
        D --> F["Neural Vocoder"]
        E --> F
        
        F --> G["Converted Audio"]
    end
```

Sources: [infer-web.py:8](), [README.md:46-51]()

### UVR5 Module (Audio Source Separation)

The UVR5 module provides audio processing capabilities, primarily for separating vocals from background music or other sounds.

```mermaid
graph LR
    subgraph "UVR5 Module"
        A["Input Audio"] --> B["Vocal Separation"]
        A --> C["Dereverberation"]
        A --> D["De-echo"]
        
        B --> E["Vocals"]
        B --> F["Instrumental"]
        C --> G["Clean Audio"]
        D --> H["Echo-free Audio"]
    end
```

Sources: [infer-web.py:9](), [README.md:53]()

### Training Pipeline

The training pipeline handles the process of creating new voice conversion models from audio data.

```mermaid
graph TD
    subgraph "Training Pipeline"
        A["Audio Dataset"] --> B["Preprocessing<br>(preprocess_dataset)"]
        B --> C["Feature Extraction<br>(extract_f0_feature)"]
        C --> D["Model Training<br>(click_train)"]
        D --> E["Index Training<br>(train_index)"]
        
        E --> F["Trained Model<br>(.pth file)"]
        E --> G["Feature Index<br>(.index file)"]
    end
```

Sources: [infer-web.py:218-250](), [infer-web.py:258-395](), [infer-web.py:464-612](), [infer-web.py:616-778]()

### Model Management

Tools for handling model checkpoints, including merging models, extracting smaller models, and exporting to different formats.

```mermaid
graph TD
    subgraph "Model Management"
        A["Model Checkpoint<br>(.pth file)"] --> B["Extract Small Model<br>(extract_small_model)"]
        A --> C["Model Fusion<br>(merge)"]
        A --> D["Show Info<br>(show_info)"]
        A --> E["Change Info<br>(change_info)"]
        A --> F["ONNX Export<br>(export_onnx)"]
        
        C --> G["Merged Model<br>(.pth file)"]
        B --> H["Small Model<br>(.pth file)"]
        F --> I["ONNX Model<br>(.onnx file)"]
    end
```

Sources: [infer-web.py:10-15](), [infer-web.py:181-185]()

## Configuration System

The configuration system centralizes settings used throughout the application.

```mermaid
graph TD
    subgraph "Configuration System"
        A["Config Class<br>(configs/config.py)"] --> B["Hardware Settings"]
        A --> C["Path Settings"]
        A --> D["Training Parameters"]
        A --> E["Model Parameters"]
        
        B --> B1["Device Selection<br>(CUDA/ROCm/DirectML/IPEX)"]
        B --> B2["Multi-GPU Setup"]
        
        C --> C1["Asset Paths"]
        C --> C2["Model Paths"]
        
        E --> E1["Model Version Settings"]
        E --> E2["Audio Sample Rates"]
    end
```

Sources: [infer-web.py:5-7](), [infer-web.py:53](), [infer-web.py:57-64]()

## Internationalization (I18n)

The project supports multiple languages through a comprehensive internationalization system.

```mermaid
graph TD
    subgraph "Internationalization"
        A["I18nAuto Class<br>(i18n/i18n.py)"] --> B["Language Detection"]
        A --> C["Translation Lookup"]
        
        B --> D["User Locale"]
        C --> E["Translation Tables"]
        
        E --> F["English (en_US)"]
        E --> G["Chinese (zh_CN)"]
        E --> H["Japanese (ja_JP)"]
        E --> I["Korean (ko_KR)"]
        E --> J["Other Languages"]
    end
```

Sources: [infer-web.py:16](), [infer-web.py:65-66]()

## Hardware Support and Environment Setup

The project supports various hardware platforms through different acceleration backends.

```mermaid
graph TD
    subgraph "Hardware Support"
        A["Environment Detection"] --> B["NVIDIA GPUs<br>(CUDA)"]
        A --> C["AMD GPUs<br>(ROCm/DirectML)"]
        A --> D["Intel GPUs<br>(DirectML/IPEX)"]
        A --> E["CPU Only"]
        
        B --> F["Full Capabilities"]
        C --> G["Limited Capabilities"]
        D --> H["Limited Capabilities"]
        E --> I["Basic Capabilities"]
    end
```

Sources: [infer-web.py:67-120](), [README.md:59-196]()

## Key Files and Their Purpose

Below is a table of important files in the project and their primary functions:

| File | Purpose |
|------|---------|
| `infer-web.py` | Main entry point for the web interface, initializes components and sets up the Gradio UI |
| `gui_v1.py` | Real-time voice conversion GUI with low latency |
| `configs/config.py` | Configuration settings for the application |
| `i18n/i18n.py` | Internationalization system for multi-language support |
| `infer/modules/vc/modules.py` | Core voice conversion implementation |
| `infer/modules/uvr5/modules.py` | Audio source separation implementation |
| `infer/lib/train/process_ckpt.py` | Functions for model checkpoint processing |
| `infer/modules/train/train.py` | Model training implementation |
| `infer/modules/train/preprocess.py` | Data preprocessing for training |
| `infer/modules/train/extract_feature_print.py` | Feature extraction for model training |
| `infer/modules/train/extract/extract_f0_print.py` | F0 (pitch) extraction for training |
| `infer/modules/onnx/export.py` | ONNX model export utilities |

Sources: [infer-web.py:1-20](), [README.md:175-199]()

## External Dependencies and Requirements

The project relies on several external libraries and pre-trained models:

### Key Python Libraries

- **torch**, **torchaudio**, **torchvision**: Deep learning framework
- **gradio**: Web interface creation
- **faiss**: Efficient similarity search for feature retrieval
- **fairseq**: Sequence modeling toolkit
- **numpy**: Numerical computing
- **sklearn**: Machine learning utilities

### Pre-trained Models

- **HuBERT**: For audio feature extraction (`assets/hubert/hubert_base.pt`)
- **Pre-trained voice models**: Base models for voice conversion
- **UVR5 weights**: For voice separation
- **RMVPE**: For pitch extraction

```mermaid
graph TD
    subgraph "Project Dependencies"
        A["Python Libraries"] --> A1["PyTorch Ecosystem"]
        A --> A2["Audio Processing"]
        A --> A3["Feature Processing"]
        A --> A4["Web Interface"]
        
        B["External Models"] --> B1["HuBERT<br>(Feature Extraction)"]
        B --> B2["Pre-trained Voice Models"]
        B --> B3["UVR5 Models<br>(Vocal Separation)"]
        B --> B4["RMVPE<br>(Pitch Extraction)"]
        
        C["External Tools"] --> C1["FFmpeg"]
        
        A1 --> A1a["torch"]
        A1 --> A1b["torchaudio"]
        A2 --> A2a["librosa"]
        A2 --> A2b["soundfile"]
        A3 --> A3a["faiss"]
        A3 --> A3b["numpy"]
        A4 --> A4a["gradio"]
    end
```

Sources: [infer-web.py:17-33](), [README.md:60-196](), [README.md:146-177]()

## File Organization by Functionality

The project's files are organized by functionality, with clear separation between components:

```mermaid
graph TD
    subgraph "Functional Organization"
        A["User Interface Layer"] --> A1["infer-web.py<br>(Web UI)"]
        A --> A2["gui_v1.py<br>(Real-time UI)"]
        
        B["Core Components"] --> B1["Voice Conversion<br>(infer/modules/vc)"]
        B --> B2["Audio Processing<br>(infer/modules/uvr5)"]
        B --> B3["Model Training<br>(infer/modules/train)"]
        B --> B4["Model Management<br>(infer/lib/train)"]
        
        C["Configuration"] --> C1["configs/config.py"]
        C --> C2["Environment Variables"]
        
        D["Support Systems"] --> D1["i18n/i18n.py<br>(Internationalization)"]
        D --> D2["tools/<br>(Utility Scripts)"]
        
        E["Data Storage"] --> E1["assets/<br>(Pre-trained Models)"]
        E --> E2["logs/<br>(Experiment Data)"]
        E --> E3["weights/<br>(Generated Models)"]
    end
```

Sources: [infer-web.py:1-50](), [.gitignore:12-27]()

## Data Flow

The data flow in the system follows a pipeline pattern, with audio data being transformed through several stages:

```mermaid
graph LR
    subgraph "Voice Conversion Data Flow"
        A["Input Audio"] --> B["Audio Preprocessing"]
        B --> C["Feature Extraction<br>(HuBERT)"]
        B --> D["F0 Extraction<br>(Pitch)"]
        
        C --> E["Feature Retrieval<br>(FAISS)"]
        D --> F["F0 Modification"]
        
        E --> G["Neural Synthesis"]
        F --> G
        
        G --> H["Post-processing"]
        H --> I["Output Audio"]
    end
```

Sources: [README.md:46-54]()

## Training Process Flow

The training process involves several steps from data preparation to model deployment:

```mermaid
graph TD
    subgraph "Training Process Flow"
        A["Audio Dataset"] --> B["Data Preprocessing<br>(preprocess_dataset)"]
        B --> C["Feature Extraction<br>(extract_f0_feature)"]
        C --> D["Model Training<br>(click_train)"]
        D --> E["Index Training<br>(train_index)"]
        
        subgraph "Data Preprocessing Steps"
            B1["Audio Slicing"]
            B2["Resampling"]
            B3["Normalization"]
            
            B1 --> B2 --> B3
        end
        
        subgraph "Feature Extraction Steps"
            C1["HuBERT Feature Extraction"]
            C2["F0 Extraction<br>(PM/Harvest/Crepe/RMVPE)"]
            
            C1
            C2
        end
        
        subgraph "Model Training Steps"
            D1["Generator Training"]
            D2["Discriminator Training"]
            D3["Checkpoint Saving"]
            
            D1 --> D2 --> D3
        end
        
        subgraph "Index Training Steps"
            E1["Feature Collection"]
            E2["FAISS Index Building"]
            E3["Index Saving"]
            
            E1 --> E2 --> E3
        end
    end
```

Sources: [infer-web.py:218-395](), [infer-web.py:464-612](), [infer-web.py:616-778](), [infer-web.py:714-778]()

---

# Page: Dependency Management

# Dependency Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [infer/lib/uvr5_pack/lib_v5/spec_utils.py](infer/lib/uvr5_pack/lib_v5/spec_utils.py)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [requirements-amd.txt](requirements-amd.txt)
- [requirements-dml.txt](requirements-dml.txt)
- [requirements-ipex.txt](requirements-ipex.txt)
- [requirements-py311.txt](requirements-py311.txt)
- [requirements-win-for-realtime_vc_gui-dml.txt](requirements-win-for-realtime_vc_gui-dml.txt)
- [requirements-win-for-realtime_vc_gui.txt](requirements-win-for-realtime_vc_gui.txt)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document describes how dependencies are managed in the Retrieval-based Voice Conversion WebUI project. It covers the different dependency management approaches used, explains the platform-specific dependency files, and provides guidance on using the appropriate dependencies for your hardware configuration.

For information about the overall project structure, see [Project Structure](#5.1).

## Overview of Dependency Management Approaches

The project uses two main approaches for dependency management:

1. **Pip requirements files** - Traditional `.txt` files listing required packages
2. **Poetry configuration** - Modern dependency management using `pyproject.toml`

These approaches serve different use cases and hardware configurations, as illustrated below:

```mermaid
flowchart TD
    A["RVC Project"] --> B["Dependency Management"]
    B --> C["pip requirements.txt"]
    B --> D["Poetry (pyproject.toml)"]
    
    C --> E["Default requirements.txt"]
    C --> F["Platform-specific requirements"]
    
    F --> G["requirements-amd.txt"]
    F --> H["requirements-dml.txt"]
    F --> I["requirements-ipex.txt"]
    F --> J["requirements-py311.txt"]
    F --> K["requirements-win-for-realtime_vc_gui.txt"]
    F --> L["requirements-win-for-realtime_vc_gui-dml.txt"]
    
    E --> M["Common Core Dependencies"]
    G --> M
    H --> M
    I --> M
    D --> M
    
    G --> N["AMD-specific Deps"]
    H --> O["DirectML-specific Deps"]
    I --> P["Intel IPEX-specific Deps"]
    K --> Q["Real-time GUI Deps"]
    L --> Q
    L --> O
```

Sources: [requirements.txt](), [pyproject.toml](), [requirements-dml.txt](), [requirements-amd.txt](), [requirements-ipex.txt](), [requirements-py311.txt](), [requirements-win-for-realtime_vc_gui.txt](), [requirements-win-for-realtime_vc_gui-dml.txt]()

## Core Dependencies

The project relies on several key dependencies across all configurations:

| Category | Dependencies | Purpose |
|----------|-------------|---------|
| Machine Learning | torch, torchaudio, numpy, scipy | Core ML functionality |
| Audio Processing | librosa, soundfile, pydub, ffmpeg-python | Audio manipulation and analysis |
| Voice Analysis | praat-parselmouth, pyworld, torchcrepe | F0/pitch extraction |
| Feature Extraction | fairseq (Hubert), faiss-cpu | Voice feature extraction and indexing |
| Web Interface | gradio, fastapi, uvicorn | Web UI and API |
| Neural Networks | tensorboardX, tensorboard | Training visualization |
| Optimization | numba | Performance acceleration |

Sources: [requirements.txt](), [pyproject.toml]()

## Hardware-specific Dependencies

A key feature of the dependency management system is its support for different hardware platforms:

```mermaid
flowchart TB
    A["Hardware Platform"] -->|"Choose dependency file"| B["Dependency Requirements"]
    
    A -->|"NVIDIA GPU"| C["requirements.txt"]
    A -->|"AMD GPU"| D["requirements-amd.txt"]
    A -->|"Intel GPU/CPU"| E["requirements-ipex.txt"]
    A -->|"DirectML"| F["requirements-dml.txt"]
    
    B --> G["Core Audio Processing"]
    B --> H["Feature Extraction"]
    B --> I["Model Inference"]
    
    C --> J["CUDA-optimized PyTorch"]
    C --> K["onnxruntime-gpu"]
    
    D --> L["tensorflow-rocm"]
    D --> M["ROCm-compatible packages"]
    
    E --> N["intel_extension_for_pytorch"]
    E --> O["Custom torch wheels"]
    
    F --> P["onnxruntime-directml"]
    F --> Q["DirectML-compatible packages"]
```

Sources: [requirements.txt](), [requirements-amd.txt](), [requirements-ipex.txt](), [requirements-dml.txt]()

### Key hardware-specific differences

Below are the primary differences in the hardware-specific requirement files:

| Platform | Key Packages | File |
|----------|-------------|------|
| NVIDIA (default) | onnxruntime-gpu | requirements.txt |
| AMD ROCm | tensorflow-rocm, onnxruntime-gpu | requirements-amd.txt |
| DirectML | onnxruntime-directml | requirements-dml.txt |
| Intel IPEX | intel_extension_for_pytorch, custom torch wheels | requirements-ipex.txt |
| Python 3.11 | fairseq from GitHub, relaxed version constraints | requirements-py311.txt |

Sources: [requirements.txt:42-43](), [requirements-amd.txt:1-2](), [requirements-dml.txt:41](), [requirements-ipex.txt:1-4]()

## Version Pinning Strategy

The project uses specific version pinning for critical dependencies to ensure stability:

```mermaid
graph TD
    A["Version Pinning Strategy"] --- B["Exact Pins (==)"]
    A --- C["Minimum Versions (>=)"]
    A --- D["Compatible Releases (^)"]
    
    B --- E["numpy==1.23.5"]
    B --- F["fairseq==0.12.2"]
    B --- G["faiss-cpu==1.7.3"]
    B --- H["gradio==3.34.0"]
    B --- I["numba==0.56.4"]
    B --- J["llvmlite==0.39.0"]
    
    C --- K["pydub>=0.25.1"]
    C --- L["soundfile>=0.12.1"]
    C --- M["Jinja2>=3.1.2"]
    
    D --- N["Poetry only"]
    D --- O["Most dependencies in pyproject.toml"]
```

Sources: [requirements.txt:3-10](), [pyproject.toml:10-61]()

## Poetry Configuration

For users who prefer Poetry for dependency management, the project includes a `pyproject.toml` file with more precisely defined dependency specifications:

| Feature | Description |
|---------|-------------|
| Version specification | Uses caret (`^`) for compatible releases |
| Core dependencies | Same as requirements.txt but with more precise versioning |
| Build system | Uses poetry-core ≥ 1.0.0 |
| Python compatibility | Requires Python ≥ 3.9 |

Sources: [pyproject.toml:1-64]()

## Real-time GUI Dependencies 

The real-time voice conversion GUI has its own dependency files:

| File | Purpose |
|------|---------|
| requirements-win-for-realtime_vc_gui.txt | Windows dependencies for the real-time GUI |
| requirements-win-for-realtime_vc_gui-dml.txt | Windows dependencies with DirectML support |

These files include additional packages like `PySimpleGUI` and `sounddevice` that are specifically required for the real-time interface but not needed for the web UI.

Sources: [requirements-win-for-realtime_vc_gui.txt:25-26](), [requirements-win-for-realtime_vc_gui-dml.txt:25-29]()

## Dependency Flow in the System

Below is a diagram showing how the dependencies relate to the main system components:

```mermaid
flowchart TD
    A["User Interface"] --> B["WebUI (Gradio)"]
    A --> C["Real-time GUI (PySimpleGUI)"]
    
    B --> D["Voice Conversion Core"]
    C --> D
    
    D --> E["Feature Extraction (HuBERT)"]
    D --> F["F0 Extraction"]
    D --> G["Neural Synthesis"]
    D --> H["Feature Retrieval"]
    
    E --> I["fairseq"]
    F --> J["praat-parselmouth/pyworld/torchcrepe/rmvpe"]
    G --> K["torch/torchaudio"]
    H --> L["faiss-cpu"]
    
    B --> M["Audio Source Separation (UVR5)"]
    M --> N["librosa"]
    M --> O["ffmpeg-python"]
    
    B --> P["Training System"]
    P --> Q["tensorboard/tensorboardX"]
    P --> R["numpy/scipy"]
    P --> S["torch"]
    
    B --> T["Model Export"]
    T --> U["onnxruntime/onnxruntime-gpu"]
    
    subgraph "Hardware Acceleration"
        V["CUDA/ROCm/DirectML/IPEX"]
    end
    
    K --> V
    S --> V
    U --> V
```

Sources: [requirements.txt](), [pyproject.toml](), [infer/lib/uvr5_pack/lib_v5/spec_utils.py:6-8]()

## Installation Workflow

The installation process for dependencies depends on the user's hardware platform:

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Identify Hardware Platform"]
    
    B -->|"NVIDIA GPU"| C["pip install -r requirements.txt"]
    B -->|"AMD GPU"| D["pip install -r requirements-amd.txt"]
    B -->|"Intel GPU/CPU"| E["pip install -r requirements-ipex.txt"]
    B -->|"DirectML"| F["pip install -r requirements-dml.txt"]
    B -->|"Python 3.11"| G["pip install -r requirements-py311.txt"]
    B -->|"Poetry Users"| H["poetry install"]
    
    C & D & E & F & G & H --> I["Install PyTorch"]
    
    I -->|"NVIDIA"| J["pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118"]
    I -->|"AMD"| K["Custom PyTorch installation steps"]
    I -->|"DirectML"| L["DirectML PyTorch installation"]
    I -->|"Intel"| M["IPEX-specific installation"]
    I -->|"Poetry"| N["Already handled by poetry install"]
    
    J & K & L & M & N --> O["Run the application"]
    
    O -->|"Web UI"| P["python infer-web.py"]
    O -->|"Real-time GUI"| Q["python gui_v1.py"]
```

Sources: [requirements.txt](), [requirements-amd.txt](), [requirements-dml.txt](), [requirements-ipex.txt](), [requirements-py311.txt](), [pyproject.toml](), [requirements-win-for-realtime_vc_gui.txt:1-5]()

## Best Practices

When working with dependencies in this project, follow these best practices:

1. **Use the correct requirements file** for your hardware platform
2. **Don't mix dependency sources** (stick to either pip requirements or poetry)
3. **Check torch compatibility** with your CUDA/ROCm/DirectML version
4. **Install optional dependencies** only if needed (e.g., real-time GUI dependencies)
5. **Create a virtual environment** to isolate the project dependencies
6. **Report dependency conflicts** in the project issues if encountered

## Troubleshooting Common Issues

| Issue | Possible Solution |
|-------|------------------|
| CUDA version mismatch | Install PyTorch version matching your CUDA version |
| "Module not found" errors | Verify you used the correct requirements file for your platform |
| Poetry dependency resolution errors | Try using pip requirements as an alternative |
| Audio library issues | Install system-level dependencies (e.g., portaudio, ffmpeg) |
| Real-time GUI not working | Check if PySimpleGUI and sounddevice are properly installed |

## Conclusion

The dependency management system in the Retrieval-based Voice Conversion WebUI is designed to support a wide range of hardware platforms and use cases. By using the appropriate requirements file for your platform, you can ensure that all components of the system function correctly. The project provides flexibility by supporting both traditional pip requirements and modern Poetry-based dependency management.

---

# Page: Internationalization (i18n)

# Internationalization (i18n)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/genlocale.yml](.github/workflows/genlocale.yml)
- [.github/workflows/pull_format.yml](.github/workflows/pull_format.yml)
- [.github/workflows/push_format.yml](.github/workflows/push_format.yml)
- [.github/workflows/sync_dev.yml](.github/workflows/sync_dev.yml)
- [.github/workflows/unitest.yml](.github/workflows/unitest.yml)
- [Retrieval_based_Voice_Conversion_WebUI.ipynb](Retrieval_based_Voice_Conversion_WebUI.ipynb)
- [Retrieval_based_Voice_Conversion_WebUI_v2.ipynb](Retrieval_based_Voice_Conversion_WebUI_v2.ipynb)
- [i18n/locale/en_US.json](i18n/locale/en_US.json)
- [i18n/locale/es_ES.json](i18n/locale/es_ES.json)
- [i18n/locale/fr_FR.json](i18n/locale/fr_FR.json)
- [i18n/locale/it_IT.json](i18n/locale/it_IT.json)
- [i18n/locale/ja_JP.json](i18n/locale/ja_JP.json)
- [i18n/locale/ru_RU.json](i18n/locale/ru_RU.json)
- [i18n/locale/tr_TR.json](i18n/locale/tr_TR.json)
- [i18n/locale/zh_CN.json](i18n/locale/zh_CN.json)
- [i18n/locale/zh_HK.json](i18n/locale/zh_HK.json)
- [i18n/locale/zh_SG.json](i18n/locale/zh_SG.json)
- [i18n/locale/zh_TW.json](i18n/locale/zh_TW.json)
- [i18n/locale_diff.py](i18n/locale_diff.py)
- [i18n/scan_i18n.py](i18n/scan_i18n.py)

</details>



The Retrieval-based Voice Conversion WebUI project includes a comprehensive internationalization (i18n) system to support multiple languages throughout the user interface. This document explains how the internationalization system is structured, how it's maintained, and how to update or add translations.

The i18n system enables the application to display text in various languages including English, French, Spanish, Chinese (multiple variants), Japanese, Russian, Turkish, and Italian. This allows users from different regions to interact with the application in their preferred language.

## Locale File Structure

The internationalization system is built around JSON locale files that contain key-value pairs, where the key is the original text (in Chinese) and the value is the translated text in the target language.

```mermaid
graph TD
    A["i18n Directory"] --> B["locale Directory"]
    B --> D["zh_CN.json<br>(Standard/Base File)"]
    B --> E["en_US.json<br>(English)"]
    B --> F["fr_FR.json<br>(French)"]
    B --> G["es_ES.json<br>(Spanish)"]
    B --> H["ja_JP.json<br>(Japanese)"]
    B --> I["ru_RU.json<br>(Russian)"]
    B --> J["tr_TR.json<br>(Turkish)"]
    B --> K["Other language files"]
```

Sources: [i18n/locale/en_US.json](), [i18n/locale/fr_FR.json](), [i18n/locale/es_ES.json](), [i18n/locale/zh_CN.json](), [i18n/locale/ja_JP.json](), [i18n/locale/ru_RU.json](), [i18n/locale/tr_TR.json]()

Each locale file follows the same format where the Chinese text serves as the key and the translated text serves as the value. Here's a simplified example from the English locale file:

```json
{
    "训练": "Train",
    "推理音色": "Inferencing voice:",
    "变调(整数, 半音数量, 升八度12降八度-12)": "Transpose (integer, number of semitones, raise by an octave: 12, lower by an octave: -12):",
    "常规设置": "General settings"
}
```

The Chinese locale file (`zh_CN.json`) serves as the standard/base file, with the keys being identical to the values since it's the original language. All other locale files are synchronized to ensure they have the same keys as the standard file.

## Translation Maintenance Workflow

The repository includes an automated workflow for maintaining translations. This workflow uses GitHub Actions to scan the codebase for i18n keys, compare them with existing translations, and update locale files as needed.

```mermaid
flowchart TD
    A["Push to main/dev branch"] --> B["GitHub Action:<br>genlocale.yml"]
    B --> C["Run scan_i18n.py<br>Scan codebase for i18n keys"]
    C --> D["Run locale_diff.py<br>Compare keys across locale files"]
    D --> E{"Changes<br>Detected?"}
    E -->|"Yes"| F["Commit changes to repository"]
    F --> G["Create Pull Request for<br>updated locale files"]
    E -->|"No"| H["No action needed"]
    
    subgraph "locale_diff.py process"
        I["Load zh_CN.json<br>(standard file)"] --> J["Load each language file"]
        J --> K["Find keys missing in language file"]
        K --> L["Add missing keys to language file"]
        L --> M["Save updated language file"]
    end
```

Sources: [.github/workflows/genlocale.yml](), [i18n/locale_diff.py]()

The workflow consists of these key steps:

1. When code is pushed to the main or dev branch, the GitHub Action is triggered
2. The `scan_i18n.py` script analyzes the codebase to identify all translatable strings
3. The `locale_diff.py` script compares these strings with the existing locale files
4. If any locale file is missing keys, those keys are added (with empty translations)
5. Changes are committed back to the repository
6. A pull request is created if there are changes

This ensures that all locale files contain the same set of keys, which is essential for maintaining a consistent user interface across all languages.

## Adding or Updating Translations

When contributing translations to the project, follow these steps:

1. Locate the appropriate locale file in the `i18n/locale/` directory
2. Find the keys that need translation (they may have empty values or outdated translations)
3. Add or update the translations for these keys
4. Submit a pull request with your changes

For new languages, you would create a new locale file based on the standard file (`zh_CN.json`), using the appropriate language code for the filename (e.g., `de_DE.json` for German).

### Best Practices

1. Maintain the same formatting as the original text (e.g., preserve placeholders like `{0}`, `{1}`, etc.)
2. Preserve any HTML tags or special syntax that might be in the original text
3. Keep translations concise but clear
4. Test your translations in the application if possible before submitting

## Integration with the UI

The i18n system is integrated with the application's UI to display text in the user's preferred language. While the exact implementation details are beyond the scope of this document, the general process involves:

```mermaid
sequenceDiagram
    participant User
    participant UI as "Web UI"
    participant I18n as "i18n System"
    participant LocaleFiles as "Locale Files"
    
    User->>UI: Select language preference
    UI->>I18n: Request translations for selected language
    I18n->>LocaleFiles: Load appropriate locale file
    LocaleFiles-->>I18n: Return translation mapping
    I18n-->>UI: Provide translated strings
    UI-->>User: Display UI in selected language
```

The application loads the appropriate locale file based on the user's language preference and uses it to translate the UI text at runtime.

## Automated Locale Generation

The project includes a GitHub workflow that automatically generates and synchronizes locale files when changes are pushed to the main or dev branch.

```yaml
name: Generate and Sync Locale
on:
  push:
    branches:
      - main
      - dev
jobs:
  genlocale:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@master
      - name: Run locale generation
        run: |
          python3 i18n/scan_i18n.py
          cd i18n
          python3 locale_diff.py
      # ...remaining workflow configuration...
```

Sources: [.github/workflows/genlocale.yml:1-18]()

This workflow ensures that all translation files stay in sync with the codebase as it evolves, automatically adding new keys when necessary.

## Summary

The internationalization system in the Retrieval-based Voice Conversion WebUI provides a robust framework for supporting multiple languages. By centralizing translations in JSON locale files and automating the maintenance process, the system makes it easy to add new languages and keep existing translations up to date.

Sources: [.github/workflows/genlocale.yml](), [i18n/locale_diff.py](), [i18n/locale/en_US.json](), [i18n/locale/zh_CN.json]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docker-compose.yml](docker-compose.yml)
- [docs/en/README.en.md](docs/en/README.en.md)
- [docs/fr/README.fr.md](docs/fr/README.fr.md)
- [docs/jp/README.ja.md](docs/jp/README.ja.md)
- [docs/kr/Changelog_KO.md](docs/kr/Changelog_KO.md)
- [docs/kr/README.ko.han.md](docs/kr/README.ko.han.md)
- [docs/kr/README.ko.md](docs/kr/README.ko.md)
- [docs/pt/README.pt.md](docs/pt/README.pt.md)
- [docs/tr/README.tr.md](docs/tr/README.tr.md)

</details>



This page provides comprehensive documentation on deploying the Retrieval-based Voice Conversion WebUI system using Docker. Docker containerization offers consistent environment setup with pre-installed dependencies and simplified deployment across different platforms.

For standard installation instructions without Docker, see [Installation and Setup](#1.1).

## Overview

The RVC project provides official Docker support through a Dockerfile and docker-compose configuration. Using Docker offers several advantages:

1. Consistent environment with all dependencies pre-installed
2. Easy deployment across different operating systems
3. Isolated environment that doesn't affect your system
4. GPU acceleration support via NVIDIA Container Toolkit
5. Simple volume management for persisting model data

### Docker Deployment Architecture

```mermaid
graph TD
    User["User"] --> WebBrowser["Web Browser"]
    WebBrowser --> |"http://localhost:7865"| HostPort["Host Port: 7865"]
    HostPort --> ContainerPort["Container Port: 7865"]
    ContainerPort --> WebUI["RVC WebUI\n(infer-web.py)"]
    WebUI --> ModelProcessor["RVC Processing Pipeline"]
    ModelProcessor --> |"Read/Write"| WeightsVolume["Volume: /app/assets/weights"]
    ModelProcessor --> |"Read/Write"| OptVolume["Volume: /app/opt"]
    ModelProcessor --> |"GPU Acceleration"| NVIDIA["NVIDIA GPU"]
    
    subgraph "Docker Container"
        ContainerPort
        WebUI
        ModelProcessor
        WeightsVolume
        OptVolume
    end
    
    subgraph "Host Machine"
        User
        WebBrowser
        HostPort
        HostWeights["./weights directory"]
        HostOpt["./opt directory"]
        NVIDIA
    end
    
    WeightsVolume -.-> HostWeights
    OptVolume -.-> HostOpt
```

Sources: [Dockerfile](), [docker-compose.yml]()

## Prerequisites

Before deploying RVC with Docker, ensure you have:

1. **Docker Engine** installed (version 19.03 or newer)
2. **Docker Compose** installed (version 1.27.0 or newer)
3. **NVIDIA Container Toolkit** (for GPU acceleration)
4. **Compatible NVIDIA GPU** with drivers installed

The Dockerfile is based on CUDA 11.6.2 with cuDNN 8 on Ubuntu 20.04, as specified in the base image.

Sources: [Dockerfile:3]()

## Deployment Methods

### Method 1: Using Docker Compose (Recommended)

Docker Compose simplifies deployment by handling container creation, volume mapping, and GPU configuration with a single command.

1. Clone the RVC repository and navigate to the root directory
2. Start the container:
   ```bash
   docker-compose up -d
   ```
3. Access the WebUI at `http://localhost:7865`
4. To view logs:
   ```bash
   docker-compose logs -f
   ```
5. To stop the container:
   ```bash
   docker-compose down
   ```

Sources: [docker-compose.yml]()

### Method 2: Using Dockerfile Directly

For more manual control, you can use the Dockerfile directly:

1. Build the Docker image:
   ```bash
   docker build -t rvc .
   ```
2. Run the container with GPU support:
   ```bash
   docker run --gpus all -p 7865:7865 \
     -v ./weights:/app/assets/weights \
     -v ./opt:/app/opt \
     --name rvc rvc
   ```
3. Access the WebUI at `http://localhost:7865`

Sources: [Dockerfile]()

## Docker Compose Configuration

The default `docker-compose.yml` file includes:

| Configuration | Value | Purpose |
|---------------|-------|---------|
| Container name | `rvc` | Identifies the container |
| Ports | `7865:7865` | Maps container port to host port |
| Volumes | `./weights:/app/assets/weights`<br>`./opt:/app/opt` | Persists model data and configurations |
| GPU support | NVIDIA driver with GPU capabilities | Enables hardware acceleration |

You can customize this configuration by editing the `docker-compose.yml` file.

Sources: [docker-compose.yml:2-20]()

### Deployment Workflow

```mermaid
flowchart TD
    A["Start"] --> B["Clone RVC Repository"]
    B --> C["Navigate to Repository Root"]
    C --> D{"Choose Deployment Method"}
    
    D -->|"Docker Compose"| E["Run docker-compose up -d"]
    D -->|"Docker Directly"| F["Run docker build -t rvc ."]
    
    F --> G["Run docker run command\nwith appropriate volumes"]
    
    E --> H["Access WebUI at\nhttp://localhost:7865"]
    G --> H
    
    H --> I["Use RVC Features"]
    I --> J["Models saved to\nmounted volumes"]
    J --> K["Stop container when done"]
    K --> L["End"]
```

Sources: [Dockerfile:48](), [docker-compose.yml:12-13]()

## Volume Management

The RVC Docker configuration uses volume mapping to persist data between container restarts:

```mermaid
graph LR
    subgraph "Host Machine"
        HostWeights["./weights/\nTrained Models & Checkpoints"]
        HostOpt["./opt/\nConfiguration Files"]
        HostDataset["./dataset/\nTraining Data (Optional)"]
    end
    
    subgraph "Docker Container"
        ContainerWeights["/app/assets/weights/"]
        ContainerOpt["/app/opt/"]
        ContainerDataset["/app/dataset/"]
    end
    
    HostWeights <-->|"Volume Mount"| ContainerWeights
    HostOpt <-->|"Volume Mount"| ContainerOpt
    HostDataset <-.->|"Optional Volume Mount"| ContainerDataset
    
    ContainerWeights --> RVC["RVC System"]
    ContainerOpt --> RVC
    ContainerDataset --> RVC
```

Sources: [docker-compose.yml:8-11](), [Dockerfile:46]()

The default configuration includes two volume mounts:

1. **weights volume**: Maps the local `./weights` directory to `/app/assets/weights` in the container
   - Stores your trained models, checkpoints, and extracted models
   - Persists even when the container is stopped or removed

2. **opt volume**: Maps the local `./opt` directory to `/app/opt` in the container
   - Stores configuration files and temporary processing files
   - Persists between container restarts

Optional volume for training:
- **dataset volume**: You can uncomment the dataset volume line in `docker-compose.yml` to mount a local dataset directory for model training

Sources: [docker-compose.yml:11]()

## Dockerfile Details

The Dockerfile performs several key steps:

1. Uses NVIDIA CUDA 11.6.2 with cuDNN 8 as the base image
2. Exposes port 7865 for the web interface
3. Installs system dependencies including FFmpeg and aria2
4. Sets up Python 3.9
5. Installs Python dependencies from requirements.txt
6. Downloads pre-trained models necessary for operation:
   - Pretrained generator and discriminator models (D40k.pth, G40k.pth, f0D40k.pth, f0G40k.pth)
   - UVR5 voice separation models
   - HuBERT base model
   - RMVPE pitch extraction model
7. Sets up volumes for data persistence
8. Runs the WebUI server via `infer-web.py`

Sources: [Dockerfile:3-48]()

## Pre-trained Models

The Dockerfile automatically downloads these essential pre-trained models:

| Model | Purpose | Location in Container |
|-------|---------|------------------------|
| D40k.pth, G40k.pth, f0D40k.pth, f0G40k.pth | Pretrained v2 generator/discriminator models | /app/assets/pretrained_v2/ |
| HP2/HP5 models | Voice/instrument separation models | /app/assets/uvr5_weights/ |
| hubert_base.pt | Feature extraction model | /app/assets/hubert/ |
| rmvpe.pt | Pitch extraction model | /app/assets/rmvpe/ |

Sources: [Dockerfile:34-44]()

## Custom Configurations

### Modifying Port Mappings

If port 7865 is already in use on your host system, you can change the port mapping in `docker-compose.yml`:

```yaml
ports:
  - 8080:7865  # Maps container port 7865 to host port 8080
```

### Adding Dataset Volume for Training

To use local training data, uncomment the dataset volume line in `docker-compose.yml`:

```yaml
volumes:
  - ./weights:/app/assets/weights
  - ./opt:/app/opt
  - ./dataset:/app/dataset  # Uncomment this line
```

Sources: [docker-compose.yml:11]()

### Changing GPU Configuration

For multi-GPU setups or to limit GPU resources, modify the `deploy` section in `docker-compose.yml`:

```yaml
deploy:
  resources:
    reservations:
      devices:
        - driver: nvidia
          count: 2  # Use 2 GPUs instead of 1
          capabilities: [gpu]
```

Sources: [docker-compose.yml:14-20]()

## Troubleshooting

### Common Issues

1. **GPU Not Detected**
   - Verify NVIDIA Container Toolkit is properly installed
   - Check that your GPU drivers are up to date
   - Run `nvidia-smi` to confirm GPU is detected by the host

2. **Port Conflicts**
   - If port 7865 is already in use, change the port mapping in docker-compose.yml
   - Check if another RVC instance is already running

3. **Volume Permission Issues**
   - Ensure the host directories for volumes exist and have appropriate permissions
   - If using Linux, you may need to adjust ownership with `chown`

4. **Container Fails to Start**
   - Check logs with `docker-compose logs` or `docker logs rvc`
   - Verify your Docker and NVIDIA Container Toolkit installations

5. **Missing Pre-trained Models**
   - The Dockerfile should download these automatically
   - If downloads fail, check your internet connection or proxy settings
   - You can manually place the models in the appropriate directories

### Path Discrepancy Note

Note that there is a minor discrepancy between the volume definition in the Dockerfile (`/app/weights`) and the mapping in docker-compose.yml (`/app/assets/weights`). The docker-compose.yml configuration takes precedence when using docker-compose, so follow the paths as defined there.

Sources: [Dockerfile:46](), [docker-compose.yml:9]()

## Conclusion

Using Docker for RVC deployment provides a consistent and isolated environment that works across platforms. By following this guide, you should be able to successfully run the Retrieval-based Voice Conversion WebUI in a Docker container with GPU acceleration.

For more details about the core voice conversion system, see [Voice Conversion System](#3).

---

# Page: CI/CD Workflows

# CI/CD Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/genlocale.yml](.github/workflows/genlocale.yml)
- [.github/workflows/pull_format.yml](.github/workflows/pull_format.yml)
- [.github/workflows/push_format.yml](.github/workflows/push_format.yml)
- [.github/workflows/sync_dev.yml](.github/workflows/sync_dev.yml)
- [.github/workflows/unitest.yml](.github/workflows/unitest.yml)
- [README.md](README.md)
- [Retrieval_based_Voice_Conversion_WebUI.ipynb](Retrieval_based_Voice_Conversion_WebUI.ipynb)
- [Retrieval_based_Voice_Conversion_WebUI_v2.ipynb](Retrieval_based_Voice_Conversion_WebUI_v2.ipynb)
- [docs/en/README.en.md](docs/en/README.en.md)
- [docs/fr/README.fr.md](docs/fr/README.fr.md)
- [docs/jp/README.ja.md](docs/jp/README.ja.md)
- [docs/kr/Changelog_KO.md](docs/kr/Changelog_KO.md)
- [docs/kr/README.ko.han.md](docs/kr/README.ko.han.md)
- [docs/kr/README.ko.md](docs/kr/README.ko.md)
- [docs/pt/README.pt.md](docs/pt/README.pt.md)
- [docs/tr/README.tr.md](docs/tr/README.tr.md)

</details>



This page documents the continuous integration and continuous deployment (CI/CD) workflows utilized by the Retrieval-based Voice Conversion WebUI project. These automated workflows help maintain code quality, ensure consistent formatting, run tests, and streamline the release process.

For information about the general project structure, see [Project Structure](#5.1).

## Overview

The RVC project implements several GitHub Actions workflows to automate various aspects of the development and release process. These workflows enhance collaboration among contributors, maintain code quality, and simplify deployment.

```mermaid
flowchart TD
    subgraph "Development Process"
        A["Feature Development\n(branch)"] -->|"Pull Request"| B["dev branch"]
        B -->|"sync_dev workflow"| C["main branch"]
        C -->|"Tag (vX.Y.Z)"| D["Release"]
    end
    
    subgraph "Automated Workflows"
        PR["pull_format\n(PR validation)"] -.->|"validates"| A
        UnitTest["unitest\n(Test Runner)"] -.->|"validates"| A
        PushFormat["push_format\n(Code Standardization)"] -.->|"formats"| B
        GenLocale["genlocale\n(i18n Sync)"] -.->|"updates"| B
        Docker["docker\n(Image Builder)"] -.->|"builds from"| D
    end
```

Sources: [.github/workflows/sync_dev.yml](), [.github/workflows/genlocale.yml](), [.github/workflows/push_format.yml](), [.github/workflows/pull_format.yml](), [.github/workflows/unitest.yml](), [.github/workflows/docker.yml]()

## Branching Strategy

The project follows a two-branch strategy with additional feature branches:

1. `main`: The stable production branch
2. `dev`: The development branch where features are integrated and tested
3. Feature branches: Short-lived branches for specific features or fixes

All pull requests must target the `dev` branch, not `main`. Changes are periodically merged from `dev` to `main` using the `sync_dev` workflow.

```mermaid
gitGraph
   commit id: "initial commit"
   branch dev
   checkout dev
   commit id: "feature 1 development"
   branch feature-branch
   checkout feature-branch
   commit id: "work on feature 2"
   commit id: "complete feature 2"
   checkout dev
   merge feature-branch id: "PR merge"
   commit id: "more development"
   checkout main
   merge dev id: "sync_dev workflow"
   checkout dev
   commit id: "continue development"
```

Sources: [.github/workflows/pull_format.yml:17-21](), [.github/workflows/sync_dev.yml]()

## Individual Workflows

### Code Formatting Workflow

The `push_format` and `pull_format` workflows ensure consistent code style using the Black Python formatter. When code is pushed to the `main` or `dev` branches, or when a pull request is opened, the formatter automatically standardizes code style.

```mermaid
flowchart LR
    subgraph "push_format (on push to main/dev)"
        A1["Git push to\nmain/dev branch"] --> B1["Checkout\nrepository"]
        B1 --> C1["Install Black\nformatter"]
        C1 --> D1["Run Black on\ncode files"]
        D1 --> E1["Commit formatted\ncode"]
        E1 --> F1["Create PR with\nformatting changes"]
    end
    
    subgraph "pull_format (on PR open/reopen)"
        A2["Open/reopen PR"] --> B2["Validate PR\ntarget branch"]
        B2 -->|"Not targeting dev"| C2["Close PR with\nexplanation"]
        B2 -->|"Targeting dev"| D2["Checkout PR\nbranch"]
        D2 --> E2["Install Black\nformatter"]
        E2 --> F2["Run Black on\ncode files"]
    end
```

The formatter is configured to standardize Python files, including Jupyter notebooks, ensuring a consistent style across the codebase.

Sources: [.github/workflows/push_format.yml](), [.github/workflows/pull_format.yml]()

### Internationalization Workflow

The `genlocale` workflow automates the management of translation files. When changes are pushed to the `main` or `dev` branches, this workflow:

1. Scans the codebase for new internationalization strings
2. Updates translation files with the new strings
3. Creates a pull request with the changes if any updates were made

```mermaid
flowchart TD
    A["Push to main/dev"] --> B["Checkout repository"]
    B --> C["Run scan_i18n.py"]
    C --> D["Run locale_diff.py"]
    D --> E["Check for changes"]
    E -->|"Changes detected"| F["Commit changes"]
    F --> G["Create PR with\ntranslation updates"]
    E -->|"No changes"| H["Workflow ends"]
```

This workflow ensures that translation files are kept up-to-date with the latest strings in the codebase, making it easier to maintain multiple language translations.

Sources: [.github/workflows/genlocale.yml]()

### Unit Testing Workflow

The `unitest` workflow runs the project's test suite on every push and pull request. It tests the code across multiple Python versions (3.8, 3.9, and 3.10) on Ubuntu.

```mermaid
flowchart TD
    A["Push or PR"] --> B["Matrix: Python 3.8, 3.9, 3.10\non Ubuntu"]
    B --> C["Checkout repository"]
    C --> D["Set up Python environment"]
    D --> E["Install system dependencies\n(ffmpeg, aria2)"]
    E --> F["Download required models"]
    F --> G["Install Python\ndependencies"]
    G --> H["Run test scripts"]
```

The tests include basic preprocessing and feature extraction functionality to ensure that core features of the application continue to work as expected.

Sources: [.github/workflows/unitest.yml]()

### Development to Main Sync Workflow

The `sync_dev` workflow facilitates merging changes from the `dev` branch into the `main` branch. This workflow is manually triggered through the GitHub Actions interface.

```mermaid
flowchart LR
    A["Manual trigger\nworkflow_dispatch"] --> B["Checkout main\nbranch"]
    B --> C["Create PR from\ndev to main"]
    C --> D["Review and merge\nby maintainers"]
```

This workflow creates a pull request from `dev` to `main`, which can then be reviewed and merged by project maintainers. This ensures that all changes going to `main` have been properly vetted.

Sources: [.github/workflows/sync_dev.yml]()

### Docker Image Build Workflow

The `docker` workflow builds and pushes Docker images when a new tag is pushed or when manually triggered. It builds images for multiple platforms (amd64 and arm64) and pushes them to GitHub Container Registry (GHCR).

```mermaid
flowchart TD
    A["Push tag (vX.Y.Z) or\nmanual trigger"] --> B["Checkout repository"]
    B --> C["Set up QEMU and\nDocker Buildx"]
    C --> D["Login to GHCR"]
    D --> E["Extract metadata\n(tags, labels)"]
    E --> F["Build multi-platform\nDocker image"]
    F --> G["Push image to GHCR"]
```

The Docker images provide a containerized environment for running the RVC WebUI, making it easier to deploy and use without dealing with dependency installation.

Sources: [.github/workflows/docker.yml]()

## Workflow Implementations

### Code Quality Gates

Pull requests must pass several quality gates before they can be merged:

1. **Branch Validation**: PRs must target the `dev` branch
2. **Unit Tests**: All tests must pass
3. **Code Formatting**: Code must conform to the project's style guidelines

```mermaid
flowchart TD
    A["Create/Update PR"] --> B1["Branch\nValidation"]
    A --> B2["Unit\nTests"]
    A --> B3["Code\nFormatting"]
    
    B1 -->|"Pass"| C1["✓"]
    B1 -->|"Fail"| D1["PR closed\nautomatically"]
    
    B2 -->|"Pass"| C2["✓"]
    B2 -->|"Fail"| D2["Fix required\nbefore merge"]
    
    B3 -->|"Pass"| C3["✓"]
    B3 -->|"Fail"| D3["Automatic formatting\napplied"]
    
    C1 & C2 & C3 --> E["PR eligible\nfor review/merge"]
```

These gates ensure that only high-quality code that meets the project's standards makes it into the codebase.

Sources: [.github/workflows/pull_format.yml:9-22](), [.github/workflows/unitest.yml]()

### Release Process

The release process is partially automated through the CI/CD workflows:

1. Features are developed and tested in the `dev` branch
2. The `sync_dev` workflow is used to create a PR from `dev` to `main`
3. After the PR is merged, a new tag (e.g., `v1.2.3`) can be pushed
4. The `docker` workflow automatically builds and pushes Docker images for the new release

```mermaid
sequenceDiagram
    participant D as Dev Branch
    participant M as Main Branch
    participant T as Git Tag
    participant CI as GitHub Actions
    participant DR as Docker Registry

    D->>CI: Push changes
    CI->>D: Run tests & formatting
    D->>CI: Trigger sync_dev workflow
    CI->>M: Create PR from dev to main
    M->>M: Merge PR
    M->>T: Create and push tag (vX.Y.Z)
    T->>CI: Trigger docker workflow
    CI->>DR: Build and push Docker images
```

This process ensures that releases are methodical and consistent, with appropriate testing and validation at each step.

Sources: [.github/workflows/sync_dev.yml](), [.github/workflows/docker.yml:3-9]()

## Translation Management

The project supports internationalization through a structured system of translation files. The `genlocale` workflow automates the management of these files.

The translation workflow scans the codebase for internationalization calls and maintains JSON files for each supported language. This is critical for a global user base, ensuring that the UI is accessible to users in multiple languages.

```mermaid
flowchart TD
    subgraph "Codebase"
        A["Python Files\nwith i18n Strings"]
    end
    
    subgraph "i18n Tools"
        B["scan_i18n.py"]
        C["locale_diff.py"]
    end
    
    subgraph "Language Files"
        D["en_US.json"]
        E["zh_CN.json"]
        F["ja_JP.json"]
        G["ko_KR.json"]
        H["fr_FR.json"]
        I["tr_TR.json"]
        J["pt_PT.json"]
    end
    
    A -->|"Contains strings"| B
    B -->|"Extracts strings"| C
    C -->|"Updates"| D & E & F & G & H & I & J
```

When new UI text is added to the codebase, the workflow automatically identifies these strings and adds them to the translation files, simplifying the process of maintaining translations across multiple languages.

Sources: [.github/workflows/genlocale.yml:13-17]()

## Conclusion

The CI/CD workflows in the Retrieval-based Voice Conversion WebUI project provide automated processes for code formatting, testing, internationalization, and releases. These workflows help maintain code quality, ensure consistent style, and streamline the development and release process.

By understanding these workflows, contributors can more effectively participate in the project, knowing how their contributions will be processed and integrated into the codebase.