# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides an introduction to the Demucs codebase, a state-of-the-art music source separation system that allows for separating music tracks into their constituent stems (vocals, drums, bass, and other instruments). It describes the overall architecture, main components, and processing flow of the system.

For installation instructions, see [Installation](#2). For usage information, see [Command-Line Interface](#3) or [Python API](#4). For details on the model architecture, see [Model Architecture](#5).

## What is Demucs?

Demucs (Deep Extractor for Music Sources) is an audio source separation model designed to separate music tracks into multiple stems. The latest version (v4) is called Hybrid Transformer Demucs, which combines time-domain and frequency-domain processing with transformer architecture to achieve state-of-the-art separation quality.

Features:
- Separation of music into 4 stems (vocals, drums, bass, other) or 6 stems (adding piano and guitar)
- Multiple model variants with different quality/speed tradeoffs
- Command-line and Python API interfaces
- GPU acceleration for faster processing
- Support for various audio formats and sampling rates

Sources: [README.md:1-41]()

## System Architecture Overview

The Demucs system consists of several interacting components that handle different parts of the audio separation process.

### High-Level Component Overview

```mermaid
graph TD
    User(["User"]) --> CLI["Command-line Interface"]
    User --> API["Python API"]
    
    CLI --> SeparationEngine["Separation Engine"]
    API --> SeparationEngine
    
    SeparationEngine --> ModelLoading["Model Loading"]
    SeparationEngine --> AudioProcessing["Audio Processing"]
    SeparationEngine --> ModelApplication["Model Application"]
    
    ModelLoading --> PretrainedModels[("Pre-trained Models")]
    
    AudioProcessing --> AudioFiles[("Audio Files")]
    
    ModelApplication --> OutputFiles[("Separated Stems")]
    
    TrainingSystem["Training System"] --> PretrainedModels
```

Sources: [README.md:183-204](), [README.md:256-270]()

### Code Component Relationships

```mermaid
graph TD
    subgraph "User Interface"
        CLI["demucs/__main__.py"]
        API["demucs/api.py"]
    end
    
    subgraph "Core Processing"
        Separation["demucs/separate.py"]
        Apply["demucs/apply.py"]
        Audio["demucs/audio.py"]
    end
    
    subgraph "Model Architecture"
        Demucs["demucs/demucs.py"]
        HDemucs["demucs/hdemucs.py"]
        HTDemucs["demucs/htdemucs.py"]
    end
    
    subgraph "Model Management"
        Pretrained["demucs/pretrained.py"]
        Repo["demucs/repo.py"]
    end
    
    CLI --> Separation
    API --> Apply
    API --> Pretrained
    
    Separation --> Apply
    Separation --> Pretrained
    
    Apply --> Audio
    Apply --> ModelArchitecture["Model Architecture"]
    
    Pretrained --> Repo
    
    subgraph "Training"
        Train["demucs/train.py"]
        Evaluate["demucs/evaluate.py"]
        Augment["demucs/augment.py"]
    end
```

Sources: [README.md:274-275]()

## Separation Process Flow

The separation process involves several steps from loading an audio file to outputting separated stems.

```mermaid
flowchart TD
    A["Input Audio File"] --> B["Load Audio"]
    B --> C{"Split Audio?"}
    C -->|"Yes"| D["Break into Chunks"]
    C -->|"No"| E["Process Complete File"]
    D --> F{"Apply Time Shifts?"}
    E --> F
    F -->|"Yes"| G["Apply Multiple Shifts"]
    F -->|"No"| H["Direct Processing"]
    G --> I["Average Results"]
    H --> J["Model Forward Pass"]
    I --> J
    J --> K["Combine Chunks"]
    K --> L["Post-process Output"]
    L --> M{"Two-stem Mode?"}
    M -->|"Yes"| N["Selected Source Only"]
    M -->|"No"| O["All Sources"]
    N --> P["Output Files"]
    O --> P
```

Sources: [README.md:196-213](), [README.md:235-238](), [README.md:239-241]()

### Detailed Processing Steps

1. **Input Processing**: Audio files are loaded and preprocessed (resampling, channel conversion)
2. **Chunking**: For memory efficiency, long tracks are split into overlapping segments
3. **Time Shifting**: Optional technique to improve quality by averaging multiple predictions with slight time shifts
4. **Model Application**: The core separation happens here, applying the neural network to extract sources
5. **Recombination**: Chunks are recombined, and any post-processing (like clipping prevention) is applied
6. **Output**: Separated stems are saved as audio files (WAV, MP3, or FLAC)

Sources: [README.md:208-217]()

## Model Architectures

Demucs has evolved through several model architectures, with each version improving separation quality.

### Model Evolution

```mermaid
graph TD
    BaseModel["Base Demucs"] --> HDemucs["Hybrid Demucs v3"]
    HDemucs --> HTDemucs["Hybrid Transformer Demucs v4"]
    BaseModel --> BagOfModels["Bag of Models"]

    subgraph "Domain Processing"
        HTDemucs --> TimeDomain["Time Domain Branch"]
        HTDemucs --> FreqDomain["Frequency Domain Branch"]
        HTDemucs --> CrossDomainTransformer["Cross-Domain Transformer"]
    end

    subgraph "Stem Options"
        HTDemucs --> FourStem["4-source: drums/bass/vocals/other"]
        HTDemucs --> SixStem["6-source: +piano/guitar"]
    end
    
    BagOfModels --> ModelEnsemble["Model Ensemble"]
```

Sources: [README.md:12-32](), [README.md:220-233]()

### Hybrid Transformer Architecture (v4)

```mermaid
graph TD
    subgraph "HT Demucs Architecture"
        Input["Audio Input"] --> Encode["Encode"]
        Encode --> TimeFeatures["Time Domain Features"]
        Encode --> FreqFeatures["Frequency Domain Features"]
        
        TimeFeatures --> Transformer["Cross-Domain Transformer"]
        FreqFeatures --> Transformer
        
        Transformer --> TimeDecoding["Time Domain Decoding"]
        Transformer --> FreqDecoding["Frequency Domain Decoding"]
        
        TimeDecoding --> Output["Separated Stems"]
        FreqDecoding --> Output
    end
```

Sources: [README.md:19-26](), [README.md:43-47]()

### Available Pre-trained Models

Demucs provides several pre-trained models with different characteristics:

| Model | Description | Training Data | Sources |
|-------|-------------|--------------|---------|
| `htdemucs` | Hybrid Transformer Demucs (default) | MusDB + 800 songs | 4 stems |
| `htdemucs_ft` | Fine-tuned version (higher quality but slower) | Same as `htdemucs` | 4 stems |
| `htdemucs_6s` | Six-source version | Same as `htdemucs` | 6 stems (adds piano, guitar) |
| `hdemucs_mmi` | Hybrid Demucs v3 | MusDB + 800 songs | 4 stems |
| `mdx` | MDX challenge winner | MusDB HQ only | 4 stems |
| `mdx_extra` | MDX challenge runner-up | Extended dataset | 4 stems |
| `mdx_q`, `mdx_extra_q` | Quantized versions (smaller file size) | Same as unquantized | 4 stems |

Sources: [README.md:220-232]()

## Key System Components

### Command-Line Interface

The primary entry point for most users is the command-line interface implemented in `demucs/__main__.py`. It provides a simple way to separate audio tracks with various options:

```
demucs PATH_TO_AUDIO_FILE [options]
```

Common options include:
- `-n MODEL`: Select the model to use
- `--two-stems=SOURCE`: Extract only one source (e.g., vocals)
- `--segment SECONDS`: Process in chunks to reduce memory usage
- `--shifts SHIFTS`: Apply the shift trick for better quality
- `--mp3`: Save output as MP3 instead of WAV

Sources: [README.md:183-204](), [README.md:235-254]()

### Python API

For programmatic use, Demucs provides a Python API in `demucs/api.py` that allows integration into other applications:

```python
import demucs.separate
demucs.separate.main(["--mp3", "--two-stems", "vocals", "-n", "mdx_extra", "track.mp3"])
```

Sources: [README.md:256-270]()

### Audio Processing

The audio processing pipeline (`demucs/audio.py`) handles:
- Loading audio files in various formats
- Resampling to the model's required rate
- Channel conversion
- Chunking and overlap-adding for long tracks
- Output format conversion and saving

Sources: [README.md:208-217]()

### Separation Engine

The separation engine (`demucs/separate.py`) coordinates the separation process:
- Loads the requested model
- Preprocesses the audio
- Applies the model (with optional time shifts)
- Handles post-processing and output

Sources: [README.md:196-204]()

### Model Implementation

The actual model implementations are in:
- `demucs/demucs.py`: Original Demucs model
- `demucs/hdemucs.py`: Hybrid Demucs (v3)
- `demucs/htdemucs.py`: Hybrid Transformer Demucs (v4)

These files contain the neural network architectures that power the separation capabilities.

Sources: [README.md:19-26]()

## Maintenance Status

It's important to note that the repository at `facebookresearch/demucs` is no longer actively maintained. Development has moved to a personal fork by the original author at `adefossez/demucs`. Only critical bug fixes are being processed on the new repository.

Sources: [README.md:7-10]()

## Summary

Demucs is a powerful music source separation system with state-of-the-art performance. It offers multiple model architectures, with the latest Hybrid Transformer Demucs (v4) achieving the highest quality. The system provides both command-line and API interfaces for separating audio tracks into their constituent stems.

For more details on specific aspects of the system, refer to the other wiki pages:
- For installation instructions, see [Installation](#2)
- For command-line usage, see [Command-Line Interface](#3)
- For API usage, see [Python API](#4)
- For model architecture details, see [Model Architecture](#5)
- For training your own models, see [Training System](#7)

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/linter.yml](.github/workflows/linter.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [README.md](README.md)
- [docs/linux.md](docs/linux.md)
- [docs/mac.md](docs/mac.md)
- [docs/windows.md](docs/windows.md)

</details>



This page provides comprehensive instructions for installing Demucs on various operating systems and environments. Demucs is a state-of-the-art music source separation model that requires specific dependencies and setup to run properly. For information about using the Command-Line Interface after installation, see [Command-Line Interface](#3).

## System Requirements

Before installing Demucs, ensure your system meets the following requirements:

- **Python**: Version 3.8 or newer
- **Operating System**: Windows, macOS, or Linux (32-bit systems are NOT supported)
- **Memory**: 
  - CPU: At least 4GB RAM recommended
  - GPU: For acceleration, NVIDIA GPU with at least 3GB VRAM (7GB recommended)
- **Disk Space**: ~3GB for models and dependencies

```mermaid
flowchart LR
    subgraph "System Requirements"
        Python["Python 3.8+"]
        OS["Operating System"]
        Memory["Memory"]
        Disk["Disk Space: ~3GB"]
        
        subgraph "OS Options"
            Windows
            macOS
            Linux
        end
        
        subgraph "Memory Options"
            CPU["CPU: 4GB+ RAM"]
            GPU["GPU: 3GB+ VRAM\n(NVIDIA only)"]
        end
        
        OS --- OS_Options
        Memory --- Memory_Options
    end
```

Sources: [README.md:105-106](), [docs/windows.md:5](), [README.md:249-252]()

## Installation Methods

Demucs offers several installation methods depending on your needs and technical expertise:

### Method 1: Simple Installation (For Musicians/Users)

For users who simply want to separate tracks:

```bash
# Install using pip
python3 -m pip install -U demucs

# On Windows, use:
python.exe -m pip install -U demucs SoundFile
```

This method installs Demucs and its minimal dependencies for audio separation.

### Method 2: Advanced Installation (For Researchers/Developers)

For machine learning scientists who want to train models or modify the code:

```bash
# Clone the repository
git clone https://github.com/facebookresearch/demucs
cd demucs

# Create and activate conda environment
conda env update -f environment-cpu.yml  # for CPU-only
# OR
conda env update -f environment-cuda.yml  # for GPU support

conda activate demucs
pip install -e .
```

This method provides the full development environment with all dependencies needed for training and development.

### Method 3: Platform-Specific Installation

See detailed instructions in the platform-specific sections below.

```mermaid
flowchart TD
    Start["Choose Installation Method"]
    
    Start --> UserType["What is your use case?"]
    
    UserType -- "Simple track separation" --> Simple["Simple Installation\npip install -U demucs"]
    UserType -- "Research/Development" --> Advanced["Advanced Installation\nwith conda environments"]
    UserType -- "Platform-specific needs" --> Platform["Follow OS-specific\ninstructions"]
    
    Simple --> Dependencies["Install Dependencies\n(ffmpeg, etc.)"]
    Advanced --> Dependencies
    Platform --> Win["Windows\nSee Windows section"]
    Platform --> Mac["macOS\nSee macOS section"]
    Platform --> Lin["Linux\nSee Linux section"]
    
    Dependencies -- "GPU acceleration?" --> GPU{"Do you have\nan NVIDIA GPU?"}
    GPU -- "Yes" --> PyTorchCUDA["Install PyTorch\nwith CUDA support"]
    GPU -- "No" --> CPU["Use CPU version"]
    
    PyTorchCUDA --> Test["Test installation:\ndemucs -d cpu test.mp3"]
    CPU --> Test
```

Sources: [README.md:116-148](), [docs/windows.md:19-36](), [docs/linux.md:3-13](), [docs/mac.md:3-23]()

## Platform-Specific Instructions

### Windows Installation

Windows requires specific steps due to its environment:

1. Install Anaconda with Python 3.8+ from [Anaconda's website](https://www.anaconda.com/download)
2. Open Anaconda Prompt
3. Install required packages:
   ```bash
   conda install -c conda-forge ffmpeg
   python.exe -m pip install -U demucs SoundFile
   ```

For GPU support on Windows:
1. Uninstall existing PyTorch if installed: `python.exe -m pip uninstall torch torchaudio`
2. Visit the [PyTorch website](https://pytorch.org/get-started/locally/) to get the correct CUDA installation command
3. Install PyTorch with CUDA support (ensure torchaudio is no greater than version 2.1)

Common Windows issues:
- If you get an error about `mkl_intel_thread.dll`, run:
  ```bash
  conda install -c defaults intel-openmp -f
  # If that doesn't work, also try:
  set CONDA_DLL_SEARCH_MODIFICATION_ENABLE=1
  ```
- Permission errors may require running Anaconda Prompt as administrator

### macOS Installation

For macOS users:

1. Basic installation:
   ```bash
   python3 -m pip install --user -U demucs
   ```

2. Using Anaconda (recommended):
   ```bash
   # Install Anaconda 3.8+ for macOS
   # Open Anaconda Prompt
   conda activate
   pip3 install -U demucs
   ```

3. Install ffmpeg for mp3 support:
   ```bash
   # Using Homebrew
   brew install ffmpeg
   # OR using Conda
   conda install ffmpeg -c conda-forge
   ```

### Linux Installation

For Linux users:

1. Basic installation (Python 3.8+):
   ```bash
   pip3 install --user -U demucs
   ```

2. Using Miniconda (recommended for older Python or for training):
   ```bash
   # Install Miniconda
   conda activate
   pip3 install -U demucs
   ```

3. Install ffmpeg for mp3 support:
   ```bash
   # Using apt (Ubuntu/Debian)
   sudo apt-get install ffmpeg
   # OR using conda
   conda install ffmpeg -c conda-forge
   ```

Sources: [docs/windows.md:1-67](), [docs/mac.md:1-28](), [docs/linux.md:1-28]()

## Special Installation Methods

### Docker Installation

For users preferring containerized installation:

1. Use the Docker image from [Docker Facebook Demucs](https://github.com/xserrat/docker-facebook-demucs)
2. This ensures all libraries are correctly installed without interfering with the host OS

### Google Colab

For users without local installation:

1. Use the [Demucs on Google Colab](https://colab.research.google.com/drive/1dC9nVxk3V_VPjUADsnFu8EiT-xnU1tGH?usp=sharing) notebook
2. This allows Demucs usage without local installation, though file transfer speeds may be slower

### Graphical User Interfaces

Several GUI options are available:

1. [Demucs-Gui](https://github.com/CarlGao4/Demucs-Gui) - Standalone GUI for Windows and macOS
2. [UVR (Ultimate Vocal Remover)](https://github.com/facebookresearch/demucs/issues/334) - Self-contained GUI that supports Demucs

Sources: [README.md:151-182]()

## Installation Components and Dependencies

The following diagram shows the key components and dependencies involved in a Demucs installation:

```mermaid
graph TD
    subgraph "Demucs Installation Components"
        Core["demucs package"]
        Models["Pre-trained Models"]
        Dependencies["Python Dependencies"]
        
        subgraph "Core Dependencies"
            PyTorch["PyTorch"]
            TorchAudio["TorchAudio"]
            FFmpeg["FFmpeg"]
            SoundFile["SoundFile"]
        end
        
        subgraph "Optional Dependencies"
            SoundStretch["SoundStretch\n(for training)"]
            CUDA["CUDA Toolkit\n(for GPU)"]
        end
        
        Core --> Models
        Core --> Dependencies
        Dependencies --> Core_Dependencies
        Dependencies --> Optional_Dependencies
    end
    
    Models -.-> PretrainedModels["pretrained.py:\nModel Loading System"]
    Core -.-> SeparateModule["separate.py:\nSeparation Engine"]
    Core -.-> ApplyModule["apply.py:\nModel Application"]
    Core -.-> AudioModule["audio.py:\nAudio Processing"]
```

Sources: [README.md:105-148](), [README.md:249-253]()

## Verifying Installation

After installation, verify that Demucs works correctly by running a simple test:

```bash
# For basic users
demucs -d cpu PATH_TO_AUDIO_FILE

# For Windows users from Anaconda Prompt
demucs -d cpu "PATH_TO_AUDIO_FILE"

# If you installed with --user and demucs is not in your PATH
python3 -m demucs -d cpu PATH_TO_AUDIO_FILE
```

The output should show separation progress and create a `separated` folder with the separated tracks.

## GPU Acceleration Requirements

If you want to use GPU acceleration:

- Minimum: 3GB VRAM (NVIDIA only)
- Recommended: 7GB VRAM for default settings
- For limited VRAM, use the `--segment` option:
  ```bash
  demucs --segment 8 PATH_TO_AUDIO_FILE  # For GPUs with ~3GB VRAM
  ```
- Set the environment variable `PYTORCH_NO_CUDA_MEMORY_CACHING=1` to reduce memory usage further
- If you still encounter memory issues, use CPU mode with `-d cpu`

Sources: [README.md:249-253]()

## Upgrading Demucs

To upgrade an existing Demucs installation:

```bash
# For pip installations
python3 -m pip install -U demucs

# For Windows
python.exe -m pip install -U demucs

# For development installations (from repo)
git pull
pip install -e .
```

Sources: [docs/windows.md:33-35](), [README.md:116-120]()

## Troubleshooting Common Issues

| Issue | Solution |
|-------|----------|
| Missing `ffmpeg` | Install using `conda install -c conda-forge ffmpeg` or your OS package manager |
| CUDA out of memory | Use `--segment` option with a smaller value (e.g., 8) |
| PyTorch CUDA issues | Ensure correct CUDA version matches your GPU drivers |
| Audio format errors | Install `ffmpeg` which is required for most audio formats |
| `mkl_intel_thread.dll` error (Windows) | Run `conda install -c defaults intel-openmp -f` |
| Permission errors | Run terminal/Anaconda Prompt as administrator |

Sources: [docs/windows.md:58-61](), [README.md:249-253](), [README.md:200-207]()

---

# Page: Environment Setup

# Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)
- [requirements_minimal.txt](requirements_minimal.txt)

</details>



This document details the process of setting up the environment for Demucs, covering both CPU and GPU acceleration configurations. This guide focuses specifically on preparing your system to run Demucs. For general installation instructions, see [Installation](#2).

## Prerequisites

Before setting up Demucs, ensure you have:

- Python 3.7 or higher
- pip package manager
- Git (to clone the repository)
- For GPU acceleration: NVIDIA GPU with compatible drivers

## Setup Process Overview

```mermaid
flowchart TD
    A["Create Python Environment"] --> B["Install PyTorch & TorchAudio"]
    B --> C["Install Demucs Dependencies"]
    C --> D["Install Platform-Specific Components"]
    D --> E["Verify Installation"]
```

Sources: requirements.txt, requirements_minimal.txt

## 1. Python Environment

It's recommended to use a virtual environment to avoid dependency conflicts:

```bash
# Using venv
python -m venv demucs_env
source demucs_env/bin/activate  # On Unix/MacOS
# OR
demucs_env\Scripts\activate     # On Windows

# OR using conda
conda create -n demucs python=3.9
conda activate demucs
```

## 2. PyTorch Installation

PyTorch is the primary deep learning framework used by Demucs, and proper installation is critical.

### GPU Setup (Recommended)

For GPU acceleration, install PyTorch with CUDA support:

```bash
# Check your CUDA version first with nvidia-smi
# Example for CUDA 11.8:
pip install torch>=1.8.1 torchaudio>=0.8,<2.1 --index-url https://download.pytorch.org/whl/cu118
```

### CPU-Only Setup

If you don't have a compatible GPU:

```bash
pip install torch>=1.8.1 torchaudio>=0.8,<2.1
```

Sources: requirements.txt:1,15-16, requirements_minimal.txt:1,8-9

## 3. Demucs Dependencies

Clone the Demucs repository and install its dependencies:

```bash
git clone https://github.com/facebookresearch/demucs.git
cd demucs
```

### For Basic Usage

```bash
pip install -r requirements_minimal.txt
```

Key minimal dependencies include:

| Dependency | Version | Purpose |
|------------|---------|---------|
| `julius` | >=0.2.3 | High-quality audio resampling |
| `lameenc` | >=1.2 | MP3 encoding for output files |
| `einops` | - | Tensor operations for model processing |
| `dora-search` | - | Experiment tracking and model management |
| `openunmix` | - | Used by some separation models |
| `tqdm` | - | Progress bars for processing feedback |

### For Development and Training

```bash
pip install -r requirements.txt
```

Additional dependencies for development include:

| Dependency | Version | Purpose |
|------------|---------|---------|
| `diffq` | >=0.2.1 | Model quantization |
| `hydra-core` | >=1.1 | Configuration management |
| `hydra-colorlog` | >=1.1 | Logging for training |
| `museval` | - | Evaluation metrics for model quality |
| `flake8` | - | Code quality |
| `mypy` | - | Type checking |
| `submitit` | - | Job submission for distributed training |

Sources: requirements.txt:2-19, requirements_minimal.txt:2-10

## 4. Platform-Specific Components

### Windows

Windows users need the `soundfile` package, which is included in the full requirements:

```bash
pip install soundfile>=0.10.3
```

### Audio Processing

Demucs requires `ffmpeg` for audio format conversion:

```bash
# Ubuntu/Debian
sudo apt-get install ffmpeg

# macOS
brew install ffmpeg

# Windows (using Chocolatey)
choco install ffmpeg
```

Sources: requirements.txt:19

## 5. Verification

Verify your setup with these commands:

```bash
# Check PyTorch GPU support (if applicable)
python -c "import torch; print('CUDA available:', torch.cuda.is_available())"

# Verify Demucs CLI works
python -m demucs -h
```

## Environment Components Diagram

The following diagram illustrates the key components required for the Demucs environment:

```mermaid
graph TD
    subgraph "DemucsEnvironment"
        subgraph "CoreDependencies"
            A["PyTorch (>=1.8.1)"]
            B["TorchAudio (>=0.8,<2.1)"]
            C["Julius (>=0.2.3)"]
            D["lameenc (>=1.2)"]
            E["einops"]
            F["dora-search"]
        end
        
        subgraph "DevelopmentDependencies"
            G["diffq (>=0.2.1)"]
            H["hydra-core (>=1.1)"]
            I["museval"]
            J["flake8/mypy"]
        end
        
        subgraph "PlatformSpecific"
            K["soundfile (Windows)"]
            L["ffmpeg (External)"]
        end
        
        M["DemucsApplication"] --> A
        M --> B
        M --> C
        M --> D
        M --> E
        M --> F
        M -.-> G
        M -.-> H
        M -.-> I
        M -.-> J
        M -.-> K
        M --> L
    end
```

Sources: requirements.txt, requirements_minimal.txt

## Hardware Considerations

```mermaid
graph TD
    subgraph "HardwareRequirements"
        A["CPU"] --> A1["Basic: Multi-core processor"]
        A --> A2["Recommended: 4+ cores"]
        
        B["RAM"] --> B1["Basic: 4GB"]
        B --> B2["Recommended: 8GB+"]
        B --> B3["Training: 16GB+"]
        
        C["GPU"] --> C1["Basic: Any CUDA-compatible"]
        C --> C2["Recommended: 8GB+ VRAM"]
        C --> C3["Training: 12GB+ VRAM"]
    end
```

- **GPU Acceleration**: Using a CUDA-capable GPU significantly improves separation speed (5-10x faster) and enables model training
- **CPU Performance**: For CPU-only setups, multiple cores help parallelize audio processing
- **Memory Requirements**: Higher quality models and longer audio files require more RAM/VRAM

## Common Issues and Solutions

| Issue | Possible Solution |
|-------|------------------|
| `ImportError: No module named torch` | Verify PyTorch installation with `pip list \| grep torch` |
| PyTorch doesn't detect GPU | Check CUDA installation with `nvidia-smi` and ensure compatible PyTorch CUDA version |
| `OSError: ffmpeg not found` | Install ffmpeg and ensure it's in your PATH |
| Out of memory errors | Process audio in smaller chunks with `--segment` option |

By following these setup instructions, you should have a working Demucs environment that's ready for audio source separation. The next step would be to explore the Command-Line Interface ([Command-Line Interface](#3)) or Python API ([Python API](#4)) to start using Demucs.

---

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demucs/__main__.py](demucs/__main__.py)
- [demucs/separate.py](demucs/separate.py)

</details>



This document provides a comprehensive reference for using Demucs' command-line interface (CLI) for audio source separation. The CLI is the primary method for end users to perform music source separation tasks. For information about using Demucs programmatically, see the [Python API](#4).

## Overview

The Demucs command-line interface allows users to separate audio tracks into individual stems (vocals, drums, bass, other) using various pre-trained models. It provides numerous options for controlling input/output formats, separation quality, and resource utilization.

```mermaid
flowchart TD
    subgraph "CLI Architecture"
        User(["User"]) -->|"demucs track.mp3"| MainEntry["__main__.py entry point"]
        MainEntry --> SeparateMain["separate.py: main()"]
        SeparateMain --> ArgParser["get_parser()"]
        SeparateMain --> |"creates"| SepObject["Separator object"]
        SepObject --> |"for each track"| SepProcess["separate_audio_file()"]
        SepProcess --> SaveOutput["save_audio()"]
    end
```

Sources: [demucs/__main__.py:1-10](), [demucs/separate.py:102-221]()

## Basic Usage

The simplest way to use Demucs is to run the following command:

```bash
demucs path/to/audio_file.mp3
```

This will:
1. Load the default model (currently `htdemucs`)
2. Separate the audio into four stems (vocals, drums, bass, other)
3. Save the output as WAV files in `separated/MODEL_NAME/TRACK_NAME/`

When processing multiple files, simply list them after the command:

```bash
demucs track1.mp3 track2.wav path/to/track3.flac
```

Sources: [demucs/separate.py:154-162]()

## Command-Line Arguments

Demucs offers numerous command-line arguments for customizing the separation process.

### Input and Output Options

```mermaid
graph LR
    subgraph "Input/Output Arguments"
        Tracks["tracks"] -->|"Input audio files"| IO["I/O Control"]
        OutDir["--out, -o"] -->|"Output directory"| IO
        Filename["--filename"] -->|"Output filename template"| IO
        Format["--mp3, --flac"] -->|"Output format"| IO
        BitDepth["--int24, --float32"] -->|"Output bit depth"| IO
        MP3Options["--mp3-bitrate, --mp3-preset"] -->|"MP3 encoding options"| IO
    end
```

Sources: [demucs/separate.py:24-42](), [demucs/separate.py:74-92]()

| Argument | Description | Default |
|----------|-------------|---------|
| `tracks` | Path to input audio files | Required argument |
| `-o, --out` | Directory where separated tracks will be saved | `separated` |
| `--filename` | Template for output filenames | `{track}/{stem}.{ext}` |
| `--int24` | Save WAV files as 24-bit integer | False |
| `--float32` | Save WAV files as 32-bit float | False |
| `--mp3` | Convert output to MP3 format | False |
| `--mp3-bitrate` | Bitrate for MP3 files | 320 |
| `--mp3-preset` | MP3 encoder preset (2-7, 2=highest quality) | 2 |
| `--flac` | Convert output to FLAC format | False |
| `--clip-mode` | Clipping strategy (`rescale`, `clamp`, `none`) | `rescale` |

Sources: [demucs/separate.py:29-92]()

### Model Selection and Processing Options

```mermaid
graph TD
    subgraph "Model and Processing Arguments"
        Model["--name, -n"] -->|"Select model"| ModelControl["Model Control"]
        Repo["--repo"] -->|"Model repository"| ModelControl
        
        Device["--device, -d"] -->|"CPU/CUDA"| ProcControl["Processing Control"]
        Shifts["--shifts"] -->|"Random shifts"| ProcControl
        Segment["--segment"] -->|"Chunk size"| ProcControl
        Split["--no-split"] -->|"Disable chunking"| ProcControl
        Overlap["--overlap"] -->|"Overlap between chunks"| ProcControl
        Jobs["--jobs, -j"] -->|"Parallel jobs"| ProcControl
    end
```

Sources: [demucs/separate.py:42-97]()

| Argument | Description | Default |
|----------|-------------|---------|
| `-n, --name` | Model to use for separation | `htdemucs` |
| `--repo` | Repository to fetch models from | - |
| `-d, --device` | Device to use for processing | `cuda` if available, else `cpu` |
| `--shifts` | Number of random shifts for equivariant stabilization | 1 |
| `--overlap` | Overlap between splits | 0.25 |
| `--segment` | Split size of each chunk in seconds | - |
| `--no-split` | Don't split audio (may use more memory) | - |
| `-j, --jobs` | Number of parallel jobs | 0 |

Sources: [demucs/separate.py:42-97]()

### Special Separation Modes

```mermaid
graph LR
    subgraph "Two-Stem Separation"
        TwoStems["--two-stems=vocals"] -->|"Karaoke mode"| Output["Vocals + No-Vocals"]
        OtherMethod["--other-method"] -->|"add/minus/none"| Output
    end
```

Sources: [demucs/separate.py:66-72]()

| Argument | Description | Default |
|----------|-------------|---------|
| `--two-stems` | Only separate the specified stem (e.g., `vocals`) | - |
| `--other-method` | How to get complementary stem (`add`, `minus`, `none`) | `add` |

Sources: [demucs/separate.py:66-72]()

## Separation Process

The separation process follows this flow:

```mermaid
flowchart TD
    A["Input Audio"] --> B["Load Audio"]
    B --> C{"Split into Chunks?"}
    C -->|"Yes"| D["Process in Chunks"]
    C -->|"No"| E["Process as Single File"]
    D --> F["Apply Model"]
    E --> F
    F --> G{"Two-stem Mode?"}
    G -->|"Yes"| H["Extract Selected Source"]
    G -->|"No"| I["All Sources"]
    H --> J["Save Output Files"]
    I --> J
```

Sources: [demucs/separate.py:154-219]()

The CLI handles the following key steps:
1. Parsing command-line arguments using `get_parser()`
2. Creating a `Separator` object with the specified parameters
3. Processing each input track to extract stems
4. Saving the separated stems according to output specifications

## Example Commands

### Basic Separation
```bash
demucs input.mp3
```

### Using a Specific Model
```bash
demucs -n mdx_extra input.mp3
```

### Karaoke Mode (Vocals Extraction)
```bash
demucs --two-stems=vocals input.mp3
```

### Memory-Efficient Processing
```bash
demucs --segment 10 -d cpu input.mp3
```

### MP3 Output
```bash
demucs --mp3 --mp3-bitrate 320 input.mp3
```

Sources: [demucs/separate.py:184-218]()

## Memory Management

The memory requirements for separation depend on the model and input audio length. For GPU acceleration, you need at least 3GB of VRAM, with approximately 7GB recommended for optimal performance.

Memory usage can be controlled with these options:
- `--segment`: Sets the maximum audio chunk size in seconds
- `--device cpu`: Forces CPU processing (slower but uses less GPU memory)
- `--overlap`: Controls the overlap between segments (lower values use less memory)

For Transformer-based models like `htdemucs`, there is a maximum allowed segment length (typically 7.8 seconds).

Sources: [demucs/separate.py:129-136](), [README.md:201-202]()

## Available Models

The CLI can use various pre-trained models:

| Model | Description |
|-------|-------------|
| `htdemucs` | Hybrid Transformer Demucs (default) |
| `htdemucs_ft` | Fine-tuned version of `htdemucs` (better quality, slower) |
| `htdemucs_6s` | 6-source version (adds piano and guitar) |
| `hdemucs_mmi` | Hybrid Demucs v3 |
| `mdx` | MDX challenge winning model |
| `mdx_extra` | MDX challenge 2nd place with extra training data |
| `mdx_q`, `mdx_extra_q` | Quantized (smaller) versions of MDX models |

Use `demucs --list-models` to see all available models.

Sources: [demucs/separate.py:105-111](), [README.md:220-232]()

## Output Structure

By default, separated tracks are stored with this directory structure:
```
separated/MODEL_NAME/TRACK_NAME/SOURCE.wav
```

Where:
- `MODEL_NAME` is the model used (e.g., `htdemucs`)
- `TRACK_NAME` is the input filename without extension
- `SOURCE` is one of the stems (e.g., `vocals`, `drums`, `bass`, `other`)

The output filename pattern can be customized with the `--filename` option using these variables:
- `{track}`: Input filename without extension
- `{trackext}`: Input file extension
- `{stem}`: Name of the stem
- `{ext}`: Output file extension

Sources: [demucs/separate.py:35-41](), [demucs/separate.py:151-153]()

## CLI Architecture

The CLI functionality is implemented through these key components:

```mermaid
graph TD
    subgraph "CLI Implementation"
        MainEntry["__main__.py: Entry point"] -->|"calls"| MainFunc["separate.py: main()"]
        MainFunc -->|"creates"| Parser["separate.py: get_parser()"]
        MainFunc -->|"instantiates"| SepApi["api.py: Separator class"]
        SepApi -->|"utilizes"| AudioProcess["Audio Processing"]
        SepApi -->|"loads"| ModelLoad["Model Loading"]
        SepApi -->|"for each track"| Separation["Separation Logic"]
        Separation --> SaveAudio["save_audio()"]
    end
```

Sources: [demucs/__main__.py:1-10](), [demucs/separate.py:21-100](), [demucs/separate.py:102-221]()

The command-line interface is implemented by:
1. `__main__.py`: Simple entry point that calls `separate.main()`
2. `separate.py`: Contains the argument parser and main separation logic
3. `api.py`: Contains the `Separator` class used by the CLI

---

# Page: Python API

# Python API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Demucs.ipynb](Demucs.ipynb)
- [demucs/api.py](demucs/api.py)
- [demucs/remote/mdx_extra_q.yaml](demucs/remote/mdx_extra_q.yaml)
- [docs/api.md](docs/api.md)

</details>



The Demucs Python API provides a programmatic interface for integrating Demucs' music source separation capabilities into your Python applications. This page documents how to use the API to separate audio tracks into their constituent stems (vocals, drums, bass, other) without using the command-line interface. For information about using the command-line interface, see [Command-Line Interface](#3).

## API Overview

The Python API exposes core Demucs functionality through a clean interface that handles model management, audio processing, and source separation. The API is designed to be simple to use while providing access to advanced features.

### Python API Architecture

```mermaid
graph TD
    subgraph "API Components"
        API["demucs.api Module"] --> Separator["Separator Class"]
        API --> SaveAudio["save_audio() Function"]
        API --> ListModels["list_models() Function"]
    end
    
    subgraph "Core Processing"
        Separator --> ApplyModel["apply_model() Function"]
        ApplyModel --> ModelApplication["Model Application"]
        Separator --> AudioProcessing["Audio Processing"]
    end
    
    subgraph "Model Management"
        Separator --> GetModel["get_model() Function"]
        GetModel --> ModelLoading["Model Loading"]
        ListModels --> ModelRepo["ModelOnlyRepo"]
    end
    
    subgraph "Audio I/O"
        AudioProcessing --> AudioFile["AudioFile Class"]
        SaveAudio --> AudioSaving["Audio Saving Utilities"]
    end
```

Sources: [demucs/api.py:1-393]()

### Main Components

- **Separator class**: The central class for performing audio separation
- **save_audio function**: Utility for saving separated audio in various formats
- **list_models function**: Returns a dictionary of available pre-trained models

## Using the Separator Class

The `Separator` class handles the entire separation workflow, from loading models to processing audio and returning separated stems.

### Separation Workflow

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Sep as "Separator"
    participant ModelLoad as "get_model()"
    participant AudioIO as "AudioFile/convert_audio"
    participant ApplyModel as "apply_model()"
    
    User->>Sep: "Create Separator(model='htdemucs')"
    Sep->>ModelLoad: "Load specified model"
    ModelLoad-->>Sep: "Return model object"
    
    User->>Sep: "separate_audio_file('song.mp3')"
    Sep->>AudioIO: "_load_audio(track)"
    AudioIO-->>Sep: "Return audio tensor"
    
    Sep->>ApplyModel: "apply_model(model, wav, ...)"
    ApplyModel-->>Sep: "Return separated stems"
    
    Sep->>Sep: "Post-process output"
    Sep-->>User: "Return (original, separated)"
    
    User->>AudioIO: "save_audio(stem, filename, ...)"
```

Sources: [demucs/api.py:53-307](), [Demucs.ipynb:56-89]()

### Initialization

To use the Separator, first import and instantiate it:

```python
from demucs.api import Separator

# Initialize with default parameters (htdemucs model)
separator = Separator()

# Or specify a different model and parameters
separator = Separator(
    model="mdx_extra",  # Model name
    segment=12,         # Segment length in seconds
    device="cuda"       # Use GPU for processing
)
```

The `Separator` constructor accepts the following parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model` | str | "htdemucs" | Pre-trained model name |
| `repo` | Path | None | Repository folder containing models |
| `device` | str | "cuda" or "cpu" | Processing device |
| `shifts` | int | 1 | Random shifts for time-invariant prediction |
| `overlap` | float | 0.25 | Overlap between segments |
| `split` | bool | True | Whether to split input into segments |
| `segment` | int | None | Length of each segment in seconds |
| `jobs` | int | 0 | Number of parallel jobs |
| `progress` | bool | False | Whether to show a progress bar |
| `callback` | Callable | None | Function for progress updates |
| `callback_arg` | dict | None | Additional arguments for callback |

Sources: [demucs/api.py:54-122](), [docs/api.md:13-23]()

### Parameter Configuration

You can update parameters after initialization using the `update_parameter` method:

```python
# Reduce segment size to handle memory constraints
separator.update_parameter(segment=4)

# Switch to CPU processing
separator.update_parameter(device="cpu")
```

This allows adjusting settings without recreating the Separator instance.

Sources: [demucs/api.py:124-201](), [docs/api.md:35-36]()

### Separating Audio

The Separator provides two main methods for audio separation:

1. `separate_audio_file()`: Processes an audio file from disk
2. `separate_tensor()`: Processes an audio tensor already in memory

Both methods return a tuple containing:
- The original audio (potentially resampled)
- A dictionary mapping stem names to separated audio tensors

```python
# Separate an audio file
original, separated = separator.separate_audio_file("path/to/song.mp3")

# Process the separated stems
for stem_name, stem_audio in separated.items():
    print(f"Separated {stem_name}")
    # Perform further processing on stem_audio tensor
```

Sources: [demucs/api.py:241-307](), [docs/api.md:29-33]()

## Handling Audio Files

### Loading Audio

The Separator handles audio loading automatically when using `separate_audio_file()`. Internally, it:

1. Attempts to load audio using the `AudioFile` class (which uses FFmpeg)
2. Falls back to `torchaudio.load` if FFmpeg fails
3. Automatically resamples to the model's sample rate
4. Converts to the required number of channels
5. Normalizes the audio

Sources: [demucs/api.py:210-239]()

### Saving Separated Stems

To save separated stems to disk, use the `save_audio` function:

```python
from demucs.api import save_audio

# After separation
original, separated = separator.separate_audio_file("path/to/song.mp3")

# Save each stem
for stem_name, stem_audio in separated.items():
    output_path = f"{stem_name}_output.wav"
    save_audio(stem_audio, output_path, samplerate=separator.samplerate)
```

The `save_audio` function supports multiple formats and parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `wav` | Tensor | Audio tensor to save |
| `path` | str | File path (.wav, .mp3, or .flac) |
| `samplerate` | int | Sample rate of the audio |
| `bitrate` | int | Bitrate for MP3 files |
| `clip` | str | Clipping prevention strategy |
| `bits_per_sample` | int | Bit depth for WAV files |
| `as_float` | bool | Save WAV as 32-bit float |

Sources: [docs/api.md:38-46](), [docs/api.md:170-192]()

## Model Management

### Available Models

Demucs comes with various pre-trained models for source separation:

| Model | Description |
|-------|-------------|
| `htdemucs` | Default hybrid transformer model (4 stems) |
| `htdemucs_6s` | Hybrid transformer with 6 stems (adds piano/guitar) |
| `mdx` | Model from the MDX challenge (4 stems) |
| `mdx_extra` | Ensemble of MDX models for higher quality |
| `mdx_q` | Quantized version with smaller size |

Sources: [demucs/remote/mdx_extra_q.yaml:1-3](), [Demucs.ipynb:66-69]()

### Listing Models

To get a list of available models, use the `list_models` function:

```python
from demucs.api import list_models

# List all available models
models = list_models()
print("Single models:", models["single"])
print("Model ensembles:", models["bag"])
```

This returns a dictionary with two keys:
- `"single"`: Individual models
- `"bag"`: Model ensembles (bags of models)

You can also specify a custom repository:

```python
from pathlib import Path
custom_models = list_models(repo=Path("/path/to/models"))
```

Sources: [demucs/api.py:322-346](), [docs/api.md:194-204]()

## Advanced Usage and Callbacks

### Progress Tracking with Callbacks

The Separator supports callback functions to monitor separation progress:

```python
def progress_callback(info):
    # The info dict contains details about the current processing state
    if info["state"] == "start":
        print(f"Starting segment at offset {info['segment_offset']}")
    elif info["state"] == "end":
        print(f"Finished segment at offset {info['segment_offset']}")
    
    # To abort processing, raise KeyboardInterrupt
    if some_condition:
        raise KeyboardInterrupt

# Use the callback
separator = Separator(
    callback=progress_callback,
    callback_arg={"custom_key": "custom_value"}
)
```

The callback receives a dictionary with the following information:

| Key | Description |
|-----|-------------|
| `model_idx_in_bag` | Index of current submodel |
| `shift_idx` | Current shift index |
| `segment_offset` | Offset of current segment in frames |
| `state` | Either "start" or "end" |
| `audio_length` | Total audio length in frames |
| `models` | Total number of submodels |

Sources: [demucs/api.py:94-115](), [docs/api.md:80-91]()

## Complete Example

Here's a complete example demonstrating the Demucs Python API:

```python
import os
from pathlib import Path
from demucs.api import Separator, save_audio

# Create output directory
output_dir = Path("separated_stems")
output_dir.mkdir(exist_ok=True)

# Initialize the separator with desired model
separator = Separator(
    model="htdemucs",  # The model to use
    segment=10,        # 10-second segments
    shifts=2,          # Use 2 random shifts for better quality
    progress=True      # Show progress bar
)

# Separate an audio file
audio_file = "input_song.mp3"
original, separated = separator.separate_audio_file(audio_file)

# Save each stem
for stem_name, stem_audio in separated.items():
    output_path = output_dir / f"{stem_name}.wav"
    save_audio(
        stem_audio,
        str(output_path),
        samplerate=separator.samplerate,
        bits_per_sample=24  # Higher quality WAV files
    )
    print(f"Saved {stem_name} to {output_path}")
```

This example separates "input_song.mp3" into its constituent stems (vocals, drums, bass, other) and saves them as 24-bit WAV files in the "separated_stems" directory.

Sources: [docs/api.md:1-46](), [demucs/api.py:349-392]()

---

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demucs/augment.py](demucs/augment.py)
- [demucs/demucs.py](demucs/demucs.py)
- [demucs/distrib.py](demucs/distrib.py)
- [demucs/ema.py](demucs/ema.py)
- [demucs/evaluate.py](demucs/evaluate.py)
- [demucs/hdemucs.py](demucs/hdemucs.py)
- [demucs/htdemucs.py](demucs/htdemucs.py)
- [demucs/spec.py](demucs/spec.py)

</details>



This document explains the model architecture of Demucs, a state-of-the-art music source separation system. It covers the various model architectures implemented in the codebase, including the original Demucs, Hybrid Demucs, and Hybrid Transformer Demucs, with a focus on design principles and implementation details. For information about specific pre-trained models and their performance characteristics, see [Models and Variants](#5.1). For details on how models are loaded and managed, see [Model Loading System](#5.2).

## Evolution of Demucs Architecture

Demucs has evolved through several major architectural iterations, each improving separation quality:

```mermaid
graph TD
    A["Demucs v1/v2 (Original)"] --> B["Demucs v3 (Hybrid)"]
    B --> C["Demucs v4 (Hybrid Transformer)"]
    
    A --> |"Waveform domain only"| A1["U-Net with convolutions"]
    B --> |"Dual-domain processing"| B1["Frequency + Time branches"]
    C --> |"Cross-domain attention"| C1["Transformer between domains"]
    
    style A1 stroke-width:2px
    style B1 stroke-width:2px
    style C1 stroke-width:2px
```

Sources: [README.md:12-26](), [demucs/demucs.py:219-448](), [demucs/hdemucs.py:338-794](), [demucs/htdemucs.py:27-660]()

## Architectural Foundations

All Demucs models share a common architectural foundation: they are based on a U-Net structure with an encoder-decoder design. The encoder progressively reduces the temporal resolution while increasing the channel dimension, and the decoder does the opposite to reconstruct the separated sources.

### Original Demucs

The original Demucs model operates entirely in the waveform (time) domain:

```mermaid
graph TD
    subgraph "Demucs Architecture"
        Input["Audio Input"] --> Encoder
        
        subgraph "Encoder"
            Conv1["Conv1d Layers"]
            Skip1["Skip Connections"]
        end
        
        subgraph "Decoder"
            DeConv["ConvTranspose1d Layers"]
            Skip2["Skip Connections"]
        end
        
        subgraph "Processing Features"
            DConv["DConv Residual Branches"]
            LSTM["Optional LSTM"]
            ReLU["Activation Functions"]
        end
        
        Encoder --> LSTM
        LSTM --> Decoder
        
        Encoder -.->|"Skip connections"| Decoder
        
        Decoder --> Sources["Separated Sources"]
    end
```

Sources: [demucs/demucs.py:219-448]()

Key components of the original Demucs:

1. **Encoder Layers**: Series of 1D convolutions with stride to downsample the audio
2. **LSTM**: Optional bidirectional LSTM at the bottleneck
3. **Decoder Layers**: Series of transposed convolutions to upsample back to the original resolution
4. **Skip Connections**: Direct connections from encoder to decoder at matching resolution levels
5. **DConv**: Dilated convolution residual branches for increasing receptive field

## Hybrid Demucs Architecture

Hybrid Demucs (v3) introduces dual-domain processing:

```mermaid
flowchart TD
    subgraph "Hybrid Demucs"
        Input["Audio Input"] --> Split["Split Processing"]
        Split --> TimeBranch["Time Domain Branch"]
        Split --> FreqBranch["Frequency Domain Branch"]
        
        TimeBranch --> |"Encoder Layers"| TimeFeatures["Time Features"]
        FreqBranch --> |"Encoder Layers"| FreqFeatures["Frequency Features"]
        
        TimeFeatures --> |"information exchange"| FreqFeatures
        
        FreqFeatures --> |"Decoder Layers"| FreqOutput["Freq Reconstruction"]
        TimeFeatures --> |"Decoder Layers"| TimeOutput["Time Reconstruction"]
        
        FreqOutput --> Combine["Combine Outputs"]
        TimeOutput --> Combine
        
        Combine --> Output["Separated Sources"]
    end
```

Sources: [demucs/hdemucs.py:338-794]()

The Hybrid Demucs architecture combines the benefits of both time and frequency domain processing:

1. **Frequency Branch**: 
   - Processes the STFT of the input audio
   - Uses 2D convolutions to operate on both time and frequency dimensions
   - Better at handling harmonic content

2. **Time Branch**:
   - Processes the raw waveform directly
   - Uses 1D convolutions along the time axis
   - Better at handling transients and temporal information

3. **Domain Interaction**:
   - Information is exchanged between time and frequency branches
   - The branches are merged at specific layers and then split again

Key implementation details:
- The `HEncLayer` and `HDecLayer` classes handle encoding and decoding in both domains
- Domain-specific processing is controlled by the `freq` parameter
- `DConv` adds dilated convolution residual branches to increase the receptive field

## Hybrid Transformer Demucs Architecture

The Hybrid Transformer Demucs (v4) extends the hybrid architecture with a cross-domain Transformer:

```mermaid
flowchart TD
    subgraph "Hybrid Transformer Demucs"
        Input["Audio Input"] --> Split["Split Processing"]
        Split --> STFTBlock["STFT"]
        Split --> WaveBlock["Waveform"]
        
        STFTBlock --> FreqEnc["Frequency Encoder"]
        WaveBlock --> TimeEnc["Time Encoder"]
        
        FreqEnc --> FreqEmbed["Frequency Features"]
        TimeEnc --> TimeEmbed["Time Features"]
        
        FreqEmbed --> CrossTransformer["Cross-Domain Transformer"]
        TimeEmbed --> CrossTransformer
        
        CrossTransformer --> FreqDecInput["Processed Freq Features"]
        CrossTransformer --> TimeDecInput["Processed Time Features"]
        
        FreqDecInput --> FreqDec["Frequency Decoder"]
        TimeDecInput --> TimeDec["Time Decoder"]
        
        FreqDec --> ISTFTBlock["ISTFT"]
        TimeDec --> WaveOut["Waveform Output"]
        
        ISTFTBlock --> Combine["Combine Outputs"]
        WaveOut --> Combine
        
        Combine --> Output["Separated Sources"]
    end
```

Sources: [demucs/htdemucs.py:27-660](), [demucs/hdemucs.py:338-794]()

The key enhancement in HTDemucs is the cross-domain Transformer, which enables more effective information sharing between time and frequency domains:

1. **Cross-Domain Transformer**:
   - Replaces the simple information exchange in Hybrid Demucs
   - Uses self-attention within each domain
   - Uses cross-attention across domains
   - Enhances the model's ability to correlate time and frequency features

2. **Transformer Implementation**:
   - Position embeddings to provide temporal context
   - Multi-head attention for each domain
   - Layer normalization and residual connections
   - Optional sparse attention mechanisms for efficiency

## Detailed Model Components

Let's examine the key building blocks used across all Demucs models:

### Encoder and Decoder Layers

```mermaid
classDiagram
    class HEncLayer {
        +chin: int
        +chout: int
        +stride: int
        +kernel_size: int
        +freq: bool
        +conv: Conv1d/Conv2d
        +norm1: GroupNorm
        +rewrite: Conv1d/Conv2d
        +norm2: GroupNorm
        +dconv: DConv
        +forward(x, inject)
    }
    
    class HDecLayer {
        +chin: int
        +chout: int
        +stride: int
        +kernel_size: int
        +freq: bool
        +last: bool
        +conv_tr: ConvTranspose1d/ConvTranspose2d
        +norm2: GroupNorm
        +rewrite: Conv1d/Conv2d
        +norm1: GroupNorm
        +dconv: DConv
        +forward(x, skip, length)
    }
    
    class DConv {
        +channels: int
        +compress: float
        +depth: int
        +layers: ModuleList
        +forward(x)
    }
    
    HEncLayer --> DConv
    HDecLayer --> DConv
```

Sources: [demucs/hdemucs.py:69-158](), [demucs/hdemucs.py:256-335](), [demucs/demucs.py:86-154]()

Key characteristics:

1. **HEncLayer**:
   - Handles both time (1D) and frequency (2D) domain encoding
   - Optional dilated convolution residual branch (DConv)
   - Supports injection of features from the other domain
   - GroupNorm for normalization (after certain layers)

2. **HDecLayer**:
   - Mirrors the encoder with transposed convolutions
   - Handles skip connections from the encoder
   - Supports both time and frequency domains
   - Final layer applies no activation function

3. **DConv**:
   - Provides a residual branch with dilated convolutions
   - Increases receptive field without increasing parameter count
   - Optional LSTM and attention mechanisms
   - Compression to reduce computational cost

### STFT and Signal Processing

The frequency domain branch operates on the spectrogram obtained through Short-Time Fourier Transform (STFT):

```mermaid
flowchart LR
    subgraph "STFT Processing"
        Input["Audio Waveform"] --> Padding["Padding"]
        Padding --> STFT["STFT Operation"]
        STFT --> Magnitude["Magnitude/CAC"]
        
        Magnitude --> Processing["Model Processing"]
        
        Processing --> Mask["Apply Mask/CAC"]
        Mask --> ISTFT["ISTFT Operation"]
        ISTFT --> Output["Reconstructed Waveform"]
    end
```

Sources: [demucs/hdemucs.py:587-631](), [demucs/spec.py:11-47]()

Key operations:

1. **STFT** (implemented in `_spec` method):
   - Converts waveform to complex spectrogram
   - Uses padding to ensure proper alignment with the time branch
   - Parameters: nfft=4096, hop_length=nfft//4 (75% overlap)

2. **Magnitude Extraction** (in `_magnitude` method):
   - Either extracts magnitude or uses complex-as-channels (CAC) approach
   - CAC treats real and imaginary parts as separate channels

3. **Mask Application** (in `_mask` method):
   - Applies the model's output as a mask to the input spectrogram
   - Supports complex-as-channels or Wiener filtering

4. **ISTFT** (implemented in `_ispec` method):
   - Converts processed spectrogram back to waveform
   - Removes padding to ensure proper output length

### Cross-Domain Transformer

The Hybrid Transformer Demucs model incorporates a Transformer to enhance information exchange between domains:

```mermaid
flowchart TD
    subgraph "Cross-Domain Transformer"
        TimeFeatures["Time Features"] --> TimeEmbed["Time Position Embedding"]
        FreqFeatures["Frequency Features"] --> FreqEmbed["Frequency Position Embedding"]
        
        TimeEmbed --> SelfAttnTime["Self-Attention (Time)"]
        FreqEmbed --> SelfAttnFreq["Self-Attention (Frequency)"]
        
        SelfAttnTime --> CrossAttnTime["Cross-Attention (Time→Freq)"]
        SelfAttnFreq --> CrossAttnFreq["Cross-Attention (Freq→Time)"]
        
        CrossAttnTime --> FFNTime["Feed-Forward Network"]
        CrossAttnFreq --> FFNFreq["Feed-Forward Network"]
        
        FFNTime --> OutputTime["Processed Time Features"]
        FFNFreq --> OutputFreq["Processed Frequency Features"]
    end
```

Sources: [demucs/htdemucs.py:384-418]()

The cross-domain Transformer implementation:

1. **Positional Embeddings**:
   - Provides temporal context to the otherwise permutation-invariant attention
   - Supports sinusoidal, learned, or Continuous Audio Position Encoding (CAPE)

2. **Self-Attention**:
   - Allows each element within a domain to attend to all other elements
   - Multi-head attention for learning different relationship patterns

3. **Cross-Attention**:
   - Enables information exchange between time and frequency domains
   - Helps correlate time and frequency features for better separation

4. **Feed-Forward Networks**:
   - Processes the attention outputs
   - Includes normalization and residual connections

## Forward Pass Flow

The following diagram illustrates the data flow during a forward pass through the Hybrid Transformer Demucs model:

```mermaid
sequenceDiagram
    participant Input as Audio Input
    participant TimeBranch as Time Branch
    participant FreqBranch as Frequency Branch
    participant Transformer as Cross Transformer
    participant Output as Separated Sources
    
    Input->>FreqBranch: STFT & Normalize
    Input->>TimeBranch: Normalize
    
    loop For each encoder layer
        FreqBranch->>FreqBranch: HEncLayer
        TimeBranch->>TimeBranch: HEncLayer
        Note over FreqBranch,TimeBranch: Save skip connections
        
        alt Last encoder layer
            TimeBranch-->>FreqBranch: Inject time features
        end
    end
    
    FreqBranch->>Transformer: Frequency features
    TimeBranch->>Transformer: Time features
    
    Transformer->>FreqBranch: Enhanced frequency features
    Transformer->>TimeBranch: Enhanced time features
    
    loop For each decoder layer
        FreqBranch->>FreqBranch: HDecLayer with skip connection
        TimeBranch->>TimeBranch: HDecLayer with skip connection
    end
    
    FreqBranch->>Output: ISTFT & unnormalize
    TimeBranch->>Output: Unnormalize
    
    Output->>Output: Combine outputs
```

Sources: [demucs/htdemucs.py:527-660](), [demucs/hdemucs.py:690-794]()

Key steps in the forward pass:

1. **Input Processing**:
   - Time branch: Normalize waveform
   - Frequency branch: STFT, extract magnitude/CAC, normalize

2. **Encoder Path**:
   - Process through encoder layers in both branches
   - Save skip connections for the decoder
   - Exchange information between branches at certain layers

3. **Transformer Processing**:
   - Apply cross-domain Transformer to the bottleneck features
   - Share information between time and frequency domains

4. **Decoder Path**:
   - Process through decoder layers using skip connections
   - Separate reconstruction in both domains

5. **Output Processing**:
   - Frequency branch: Apply mask, perform ISTFT
   - Time branch: Direct waveform output
   - Combine outputs from both branches
   - Unnormalize to original scale

## Model Configuration and Parameters

The model architecture supports extensive configuration options to control various aspects:

| Component | Parameters | Description |
|-----------|------------|-------------|
| **General** | `sources`, `audio_channels`, `channels` | Output sources, input/output channels, initial hidden channels |
| **STFT** | `nfft`, `hop_length` | FFT size and hop length for spectrogram |
| **Network** | `depth`, `growth` | Encoder/decoder depth, channel growth factor |
| **Convolution** | `kernel_size`, `stride` | Kernel size and stride for convolutions |
| **Frequency** | `freq_emb`, `multi_freqs` | Frequency embedding, multi-band processing |
| **Residual** | `dconv_mode`, `dconv_depth` | Dilated convolution configuration |
| **Transformer** | `t_layers`, `t_heads` | Number of transformer layers and attention heads |
| **Attention** | `t_sparse_self_attn`, `t_sparse_cross_attn` | Sparse attention options |
| **Output** | `cac`, `wiener_iters` | Complex-as-channels, Wiener filtering iterations |

Sources: [demucs/htdemucs.py:55-222](), [demucs/hdemucs.py:365-410](), [demucs/demucs.py:220-255]()

## Model Implementation Details

### HDemucs Class

The `HDemucs` class implements the Hybrid Demucs architecture with the following structure:

```python
class HDemucs(nn.Module):
    def __init__(self, sources, audio_channels=2, channels=48, ...):
        # Initialize model components
        self.encoder = nn.ModuleList()  # Frequency branch encoders
        self.decoder = nn.ModuleList()  # Frequency branch decoders
        self.tencoder = nn.ModuleList()  # Time branch encoders
        self.tdecoder = nn.ModuleList()  # Time branch decoders
        
        # Build encoder/decoder layers
        for index in range(depth):
            # Create and add encoder layers for both branches
            # Create and add decoder layers for both branches
            
    def forward(self, mix):
        # Process input through both branches
        # Combine outputs
```

Sources: [demucs/hdemucs.py:338-794]()

### HTDemucs Class

The `HTDemucs` class extends `HDemucs` with a cross-domain Transformer:

```python
class HTDemucs(nn.Module):
    def __init__(self, sources, audio_channels=2, channels=48, ...):
        # Similar initialization to HDemucs
        # Additional Transformer components
        self.crosstransformer = CrossTransformerEncoder(
            dim=transformer_channels,
            # Transformer configuration parameters
        )
        
    def forward(self, mix):
        # Similar processing to HDemucs
        # Additional Transformer processing
        if self.crosstransformer:
            x, xt = self.crosstransformer(x, xt)
```

Sources: [demucs/htdemucs.py:27-660]()

## Performance Considerations

The model architecture has several performance optimizations:

1. **Chunked Processing**:
   - Audio is processed in chunks to reduce memory requirements
   - Overlap-add technique for smooth reconstruction

2. **Multi-band Processing**:
   - Optional multi-frequency band processing through the `MultiWrap` class
   - Different processing for different frequency ranges

3. **Sparse Attention**:
   - Optional sparse attention mechanisms in the Transformer
   - Reduces computational complexity for long sequences

4. **Complex-as-Channels**:
   - Efficient handling of complex spectrograms
   - Avoids explicit phase reconstruction

Sources: [demucs/hdemucs.py:160-254](), [demucs/htdemucs.py:203-224]()

## Summary

The Demucs model architecture has evolved from a simple U-Net in the time domain to a sophisticated hybrid model with cross-domain Transformer components. The key advantages of the latest architecture include:

1. **Dual-domain processing** leveraging the strengths of both time and frequency domains
2. **Cross-domain information exchange** through transformer attention mechanisms
3. **Flexible configuration** through extensive parameterization
4. **Efficient implementation** with various performance optimizations

This architecture has enabled state-of-the-art performance in music source separation tasks, achieving SDR scores above 9.0 dB on standard benchmarks.

---

# Page: Models and Variants

# Models and Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demucs/remote/files.txt](demucs/remote/files.txt)
- [demucs/remote/htdemucs_6s.yaml](demucs/remote/htdemucs_6s.yaml)
- [docs/release.md](docs/release.md)

</details>



This page provides a detailed overview of the various model architectures and pre-trained variants available in the Demucs music source separation system. It covers model evolution, architecture differences, performance characteristics, and how to select specific variants for separation tasks. For information about how models are loaded and managed, see [Model Loading System](#5.2).

## Evolution of Demucs Architectures

Demucs has evolved through several major architectural iterations, each improving separation quality and introducing new techniques:

```mermaid
graph TD
    subgraph "Architecture Evolution"
        DemucsV1["Demucs v1/v2 (Waveform Domain)"]
        HDemucs["Hybrid Demucs v3 (Dual Domain)"]
        HTDemucs["Hybrid Transformer Demucs v4 (Cross-Domain Transformer)"]
        
        DemucsV1 --> HDemucs
        HDemucs --> HTDemucs
    end
    
    subgraph "Key Features"
        DemucsV1 --- DV1Features["- Waveform domain only\n- U-Net architecture\n- Conv + LSTM layers"]
        HDemucs --- HDFeatures["- Dual domain (waveform + spectrogram)\n- Parallel processing paths\n- Improved performance"]
        HTDemucs --- HTDFeatures["- Cross-domain transformer\n- Self-attention within domains\n- Cross-attention between domains"]
    end
    
    subgraph "Implementation"
        DemucsV1 -.- DemucsImpl["demucs/demucs.py"]
        HDemucs -.- HDemucsImpl["demucs/hdemucs.py"]
        HTDemucs -.- HTDemucsImpl["demucs/htdemucs.py"]
    end
```

Sources: [README.md:17-27]()

### Demucs v1/v2 (Waveform Domain)

The original Demucs architecture operates directly in the waveform domain, using a U-Net convolutional architecture inspired by Wave-U-Net. It processes audio samples directly without converting to spectrogram representations.

### Hybrid Demucs v3 (Dual Domain)

Hybrid Demucs (v3) introduced dual-domain processing, combining the strengths of both waveform and spectrogram domains. This architecture processes audio in parallel through both domains and combines the results.

### Hybrid Transformer Demucs v4 (Cross-Domain Transformer)

The latest Hybrid Transformer Demucs (v4) enhances the v3 architecture by adding a transformer module that facilitates cross-domain interactions. It uses self-attention within each domain and cross-attention between domains, allowing information to flow more effectively between the waveform and spectrogram representations.

Sources: [README.md:17-27](), [README.md:85-101]()

## Hybrid Transformer Demucs Architecture

The Hybrid Transformer Demucs architecture combines the dual-domain approach with transformer-based cross-domain interaction:

```mermaid
flowchart TD
    Input["Input Audio"] --> Split["Split into Time & Frequency Domains"]
    
    Split --> TEncoder["Time Domain Encoder"]
    Split --> FEncoder["Frequency Domain Encoder"]
    
    TEncoder --> CrossTransformer["Cross-Domain Transformer"]
    FEncoder --> CrossTransformer
    
    CrossTransformer --> TDecoder["Time Domain Decoder"]
    CrossTransformer --> FDecoder["Frequency Domain Decoder"]
    
    TDecoder --> TMasks["Time Domain Source Masks"]
    FDecoder --> FMasks["Frequency Domain Source Masks"]
    
    TMasks --> Combine["Combine Source Estimates"]
    FMasks --> Combine
    
    Combine --> Output["Separated Sources"]
    
    subgraph "Implementation Details"
        CrossTransformer -.- CTDetails["- Self-attention within domains\n- Cross-attention between domains\n- Unified representation learning"]
    end
```

Sources: [README.md:43-47]()

## Available Pre-trained Models

Demucs provides a range of pre-trained models with different characteristics and performance levels. These models are stored in a remote repository and downloaded automatically when needed.

### Core Model Variants

```mermaid
graph TD
    subgraph "Pre-trained Model Variants"
        htdemucs["htdemucs (Default)"]
        htdemucs_ft["htdemucs_ft (Fine-tuned)"]
        htdemucs_6s["htdemucs_6s (6-source)"]
        hdemucs_mmi["hdemucs_mmi (Hybrid v3)"]
        mdx["mdx (MusDB only)"]
        mdx_extra["mdx_extra (Extra data)"]
        mdx_q["mdx_q (Quantized)"]
        mdx_extra_q["mdx_extra_q (Quantized)"]
    end
    
    subgraph "Model Architecture Families"
        ht["Hybrid Transformer Models"]
        hd["Hybrid Demucs Models"]
        mdx_models["MDX Challenge Models"]
        quant["Quantized Models"]
    end
    
    htdemucs --> ht
    htdemucs_ft --> ht
    htdemucs_6s --> ht
    
    hdemucs_mmi --> hd
    
    mdx --> mdx_models
    mdx_extra --> mdx_models
    
    mdx_q --> quant
    mdx_extra_q --> quant
```

Sources: [README.md:220-233](), [demucs/remote/files.txt:23-32]()

### Model Characteristics Table

| Model | Architecture | Training Data | Sources | Special Features | Size | Performance (SDR) |
|-------|--------------|---------------|---------|------------------|------|------------------|
| `htdemucs` | Hybrid Transformer | MusDB + 800 songs | 4 (drums, bass, vocals, other) | Default model in v4 | Large | ~9.0 dB |
| `htdemucs_ft` | Hybrid Transformer | MusDB + 800 songs | 4 (drums, bass, vocals, other) | Fine-tuned version (4x slower) | Large | ~9.0 dB |
| `htdemucs_6s` | Hybrid Transformer | MusDB + 800 songs | 6 (adds guitar & piano) | Experimental 6-source model | Large | Not specified |
| `hdemucs_mmi` | Hybrid (v3) | MusDB + 800 songs | 4 (drums, bass, vocals, other) | Retrained v3 baseline | Medium | ~7.7 dB |
| `mdx` | Hybrid (v3) | MusDB HQ only | 4 (drums, bass, vocals, other) | MDX Challenge winner | Medium | ~7.8 dB |
| `mdx_extra` | Hybrid (v3) | MusDB + extra data | 4 (drums, bass, vocals, other) | MDX Challenge 2nd place | Medium | ~8.1 dB |
| `mdx_q` | Hybrid (v3) | MusDB HQ only | 4 (drums, bass, vocals, other) | Quantized version | Small | Slightly lower than mdx |
| `mdx_extra_q` | Hybrid (v3) | MusDB + extra data | 4 (drums, bass, vocals, other) | Quantized version | Small | Slightly lower than mdx_extra |

Sources: [README.md:220-233](), [README.md:85-101]()

## Source Support by Model Type

Different model variants support different audio sources for separation:

```mermaid
graph LR
    subgraph "Standard 4-Source Models"
        standard["htdemucs\nhtdemucs_ft\nhdemucs_mmi\nmdx/mdx_extra"]
        standard_sources["- drums\n- bass\n- vocals\n- other"]
        standard --- standard_sources
    end
    
    subgraph "6-Source Models"
        six_source["htdemucs_6s"]
        six_sources["- drums\n- bass\n- vocals\n- other\n- guitar\n- piano"]
        six_source --- six_sources
    end
    
    subgraph "Special 2-Stem Mode"
        two_stem["All models with\n--two-stems option"]
        two_sources["Select one source vs.\neverything else\n(e.g., vocals vs. accompaniment)"]
        two_stem --- two_sources
    end
```

Sources: [README.md:38-41](), [README.md:235-237]()

## Performance Comparison

The table below shows the performance metrics for different model architectures on the MUSDB HQ test set:

| Model | Domain | Extra data? | Overall SDR | MOS Quality | MOS Contamination |
|-------|--------|-------------|-------------|-------------|-------------------|
| Wave-U-Net | waveform | no | 3.2 | - | - |
| Open-Unmix | spectrogram | no | 5.3 | - | - |
| Conv-Tasnet | waveform | no | 5.7 | - | - |
| Demucs (v2) | waveform | no | 6.3 | 2.37 | 2.36 |
| Hybrid Demucs (v3) | hybrid | no | 7.7 | 2.83 | 3.04 |
| KUIELAB-MDX-Net | hybrid | no | 7.5 | 2.86 | 2.55 |
| Band-Split RNN | spectrogram | no | 8.2 | - | - |
| HT Demucs f.t. (v4) | hybrid | 800 songs | 9.0 | - | - |
| Band-Split RNN | spectrogram | 1.7k (mixes only) | 9.0 | - | - |

*MOS stands for Mean Opinion Score (1-5 scale, higher is better)*

Sources: [README.md:85-101]()

## Selecting Models for Separation

Models can be selected using the `-n` flag when running separation:

```bash
# Default model (htdemucs)
demucs track.mp3

# Specify a different model
demucs -n mdx_extra track.mp3

# Use quantized model for smaller size
demucs -n mdx_q track.mp3

# Use 6-source model
demucs -n htdemucs_6s track.mp3

# Fine-tuned model (best quality but slower)
demucs -n htdemucs_ft track.mp3
```

For two-stem separation (e.g., isolating vocals from accompaniment), use the `--two-stems` option:

```bash
demucs --two-stems=vocals track.mp3  # Separates vocals from the rest
```

Sources: [README.md:187-197](), [README.md:220-233](), [README.md:235-237]()

## Implementation and Technical Details

The model implementations are distributed across several files in the codebase:

```mermaid
classDiagram
    class AnyModel {
        <<interface>>
        +forward(audio) SeparatedSources
    }
    
    class BagOfModels {
        -models: List[AnyModel]
        -weights: List[float]
        +forward(audio) SeparatedSources
    }
    
    class Demucs {
        -encoder: Encoder
        -decoder: Decoder
        -lstm: LSTM
        +forward(audio) SeparatedSources
    }
    
    class HDemucs {
        -spec_encoder: Encoder
        -wav_encoder: Encoder
        -spec_decoder: Decoder
        -wav_decoder: Decoder
        +forward(audio) SeparatedSources
    }
    
    class HTDemucs {
        -spec_encoder: Encoder
        -wav_encoder: Encoder
        -transformer: CrossDomainTransformer
        -spec_decoder: Decoder
        -wav_decoder: Decoder
        +forward(audio) SeparatedSources
    }
    
    AnyModel <|-- Demucs
    AnyModel <|-- HDemucs
    AnyModel <|-- HTDemucs
    AnyModel <|-- BagOfModels
```

The model weights are stored in a remote repository and downloaded automatically when needed. The files are organized by model family:

- MDX models: Stored in `mdx_final/` directory
- Hybrid Transformer models: Stored in `hybrid_transformer/` directory
- Six-source model (experimental): `5c90dfd2-34c22ccb.th`

Sources: [demucs/remote/files.txt:1-32](), [demucs/remote/htdemucs_6s.yaml:1-2]()

## Model Selection and Loading Process

The model selection and loading process follows this flow:

```mermaid
sequenceDiagram
    participant User
    participant CLI as Command Line Interface
    participant ModelLoader as Model Loading System
    participant Repository as Model Repository
    participant Cache as Local Cache
    participant Model as Selected Model
    
    User->>CLI: Run with -n MODEL_NAME
    CLI->>ModelLoader: Request model MODEL_NAME
    ModelLoader->>Cache: Check if model exists
    
    alt Model in cache
        Cache->>ModelLoader: Return cached model
    else Model not in cache
        ModelLoader->>Repository: Request model files
        Repository->>ModelLoader: Download model files
        ModelLoader->>Cache: Store downloaded files
    end
    
    ModelLoader->>Model: Instantiate model
    Model->>CLI: Return ready model
    CLI->>User: Process audio with model
```

Sources: [README.md:220-233]()

## Memory and Performance Considerations

Different models have different memory and performance characteristics:

- **Standard Models**: Require more memory but provide better quality
- **Quantized Models** (`mdx_q`, `mdx_extra_q`): Smaller download and storage footprint with slightly reduced quality
- **Fine-tuned Models** (`htdemucs_ft`): 4x slower but potentially better quality
- **Segmentation**: For all models, memory usage can be reduced by using the `--segment` parameter to process audio in smaller chunks

The Hybrid Transformer models (HTDemucs) only support a maximum segment length of 7.8 seconds due to architecture constraints.

Sources: [README.md:199-203]()

---

# Page: Model Loading System

# Model Loading System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demucs/pretrained.py](demucs/pretrained.py)
- [demucs/repo.py](demucs/repo.py)
- [demucs/states.py](demucs/states.py)
- [hubconf.py](hubconf.py)

</details>



This document explains the system responsible for loading and managing models in Demucs. It covers how both individual models and ensembles ("bags of models") are loaded from local or remote repositories, and how model states are serialized and deserialized.

For information about the different model architectures and their variants, see [Models and Variants](#5.1).

## Overview of the Model Loading System

The model loading system in Demucs is designed to handle the following key requirements:

- Load pretrained models from a remote repository (hosted on AWS)
- Load locally trained models from the filesystem
- Support "bags of models" (ensembles of multiple models)
- Handle different model architectures transparently
- Support quantized models (via the diffq library)

```mermaid
flowchart TD
    User["User/Application"] --> CLI["Command Line\nInterface"]
    User --> API["Python API"]
    
    CLI --> GetModelFromArgs["get_model_from_args()"]
    API --> GetModel["get_model()"]
    
    GetModelFromArgs --> GetModel
    
    GetModel --> AnyRepo["AnyModelRepo"]
    
    AnyRepo --> ModelRepo["ModelOnlyRepo\n(RemoteRepo/LocalRepo)"]
    AnyRepo --> BagRepo["BagOnlyRepo"]
    
    ModelRepo --> LoadModel["load_model()"]
    BagRepo --> ModelRepo
    
    LoadModel --> SetState["set_state()"]
```

Sources: [demucs/pretrained.py:59-98](), [demucs/repo.py:148-166](), [demucs/states.py:50-107]()

## Repository Architecture

The repository system defines a hierarchical structure for accessing models from various sources. All repository classes implement methods for checking model availability (`has_model`), retrieving models (`get_model`), and listing available models (`list_model`).

```mermaid
classDiagram
    class ModelOnlyRepo {
        +has_model(sig: str): bool
        +get_model(sig: str): Model
        +list_model(): Dict[str, Union[str, Path]]
    }
    
    class RemoteRepo {
        -_models: Dict[str, str]
        +has_model(sig: str): bool
        +get_model(sig: str): Model
        +list_model(): Dict[str, Union[str, Path]]
    }
    
    class LocalRepo {
        -root: Path
        -_models: Dict[str, Path]
        -_checksums: Dict[str, str]
        +scan()
        +has_model(sig: str): bool
        +get_model(sig: str): Model
        +list_model(): Dict[str, Union[str, Path]]
    }
    
    class BagOnlyRepo {
        -root: Path
        -model_repo: ModelOnlyRepo
        -_bags: Dict[str, Path]
        +scan()
        +has_model(name: str): bool
        +get_model(name: str): BagOfModels
        +list_model(): Dict[str, Union[str, Path]]
    }
    
    class AnyModelRepo {
        -model_repo: ModelOnlyRepo
        -bag_repo: BagOnlyRepo
        +has_model(name_or_sig: str): bool
        +get_model(name_or_sig: str): AnyModel
        +list_model(): Dict[str, Union[str, Path]]
    }
    
    ModelOnlyRepo <|-- RemoteRepo
    ModelOnlyRepo <|-- LocalRepo
    AnyModelRepo o-- ModelOnlyRepo
    AnyModelRepo o-- BagOnlyRepo
    BagOnlyRepo o-- ModelOnlyRepo
```

Sources: [demucs/repo.py:43-166]()

### ModelOnlyRepo

`ModelOnlyRepo` is the base class for repositories that handle individual models. It defines the interface that all model repositories must implement.

### RemoteRepo

`RemoteRepo` handles models stored on a remote server (AWS). It maintains a dictionary mapping model signatures to URLs and downloads models using PyTorch's `hub.load_state_dict_from_url`.

### LocalRepo

`LocalRepo` manages models stored locally on the filesystem. It scans a directory for model files (with `.th` extension) and can validate model checksums for integrity verification.

### BagOnlyRepo

`BagOnlyRepo` handles collections of models ("bags") defined in YAML files. It delegates the actual model loading to a `ModelOnlyRepo` instance.

### AnyModelRepo

`AnyModelRepo` is a unified interface that can retrieve both individual models and bags of models by delegating to the appropriate repository.

Sources: [demucs/repo.py:43-166]()

## Loading Pretrained Models

The main entry point for loading models is the `get_model()` function in `pretrained.py`. This function accepts either a model name or signature and an optional repository path.

```mermaid
flowchart TD
    GetModel["get_model(name, repo)"] --> CheckDemucsUnittest{"name == 'demucs_unittest'?"}
    
    CheckDemucsUnittest -->|Yes| ReturnTestModel["Return test model"]
    CheckDemucsUnittest -->|No| CheckRepo{"repo is None?"}
    
    CheckRepo -->|Yes| SetupRemote["Setup remote repo:\n- Parse remote files\n- Create RemoteRepo\n- Create BagOnlyRepo"]
    CheckRepo -->|No| SetupLocal["Setup local repo:\n- Create LocalRepo\n- Create BagOnlyRepo"]
    
    SetupRemote --> CreateAnyRepo["Create AnyModelRepo"]
    SetupLocal --> CreateAnyRepo
    
    CreateAnyRepo --> GetModelFromRepo["Get model from repo"]
    
    GetModelFromRepo --> CheckDiffQ{"ImportError with diffq?"}
    
    CheckDiffQ -->|Yes| CheckDiffQInstall["Check diffq installation"]
    CheckDiffQ -->|No| Return["Return model.eval()"]
    
    CheckDiffQInstall --> RaiseError["Raise error"]
```

Sources: [demucs/pretrained.py:59-85]()

The `get_model()` function follows these steps:

1. If the name is 'demucs_unittest', return a simple test model
2. Set up the appropriate repositories:
   - For remote repos, parse the remote file list and create a `RemoteRepo`
   - For local repos, create a `LocalRepo` with the specified path
3. Create a `BagOnlyRepo` and an `AnyModelRepo`
4. Use the `AnyModelRepo` to load the requested model
5. Handle any import errors (particularly for quantized models requiring the diffq library)
6. Set the model to evaluation mode and return it

For convenience, there's also a `get_model_from_args()` function that loads a model from command-line arguments, with a default model of 'htdemucs' (Hybrid Transformer Demucs).

Sources: [demucs/pretrained.py:88-98]()

## Model Loading Process

The actual loading of model states is handled by the `load_model()` function in `states.py`. This function can load either from a serialized dictionary or a file path.

```mermaid
flowchart TD
    LoadModel["load_model(path_or_package, strict)"] --> CheckType{"Type of\npath_or_package?"}
    
    CheckType -->|Dict| UseDict["Use as package"]
    CheckType -->|Path/String| LoadFile["Load using torch.load()"]
    CheckType -->|Other| RaiseError["Raise ValueError"]
    
    UseDict --> ExtractInfo["Extract klass, args, kwargs"]
    LoadFile --> ExtractInfo
    
    ExtractInfo --> CheckStrict{"strict=True?"}
    
    CheckStrict -->|Yes| CreateModel["Create model with exact args"]
    CheckStrict -->|No| FilterArgs["Filter incompatible kwargs"]
    
    FilterArgs --> CreateModelFiltered["Create model with filtered args"]
    
    CreateModel --> LoadState["Set state on model"]
    CreateModelFiltered --> LoadState
    
    LoadState --> ReturnModel["Return model"]
```

Sources: [demucs/states.py:50-80]()

The `load_model()` function:

1. Handles both pre-loaded dictionaries and paths to saved models
2. Extracts the model class, arguments, and state
3. Instantiates the model (strictly or with argument filtering)
4. Loads the model state
5. Returns the instantiated and initialized model

## Bag of Models System

A key feature of Demucs is its support for "bags of models" - ensembles of multiple models that are combined to produce better separation results. Bags are defined in YAML files with the following structure:

```yaml
models:
  - model_signature_1
  - model_signature_2
  - ...
weights:  # Optional weights for each model
  - 1.0
  - 0.8
  - ...
segment: true  # Optional, whether to use segmentation
```

The `BagOnlyRepo` class is responsible for loading these bag definitions and creating `BagOfModels` instances.

```mermaid
flowchart TD
    BagRepo["BagOnlyRepo.get_model(name)"] --> FindYaml["Find YAML file for bag"]
    
    FindYaml --> LoadYaml["Load YAML content"]
    
    LoadYaml --> ExtractSigs["Extract model signatures"]
    
    ExtractSigs --> LoadModels["Load individual models\nfrom ModelRepo"]
    
    LoadModels --> ExtractParams["Extract weights and segment flag"]
    
    ExtractParams --> CreateBag["Create BagOfModels instance"]
    
    CreateBag --> ReturnBag["Return BagOfModels"]
```

Sources: [demucs/repo.py:113-145]()

## Model State Management

The `states.py` module provides utilities for managing model states, including serialization, deserialization, and state swapping.

### State Loading and Saving

The key functions for state management are:

- `get_state(model, quantizer, half)`: Extracts the state from a model, optionally with quantization and half-precision
- `set_state(model, state, quantizer)`: Applies a state to a model, handling quantized states if needed
- `serialize_model(model, training_args, quantizer, half)`: Creates a complete serializable representation of a model
- `save_with_checksum(content, path)`: Saves model content with a SHA-256 checksum for integrity verification

### Handling Quantized Models

For quantized models, additional logic is implemented to handle the quantization state via the `diffq` library. If a state is marked as quantized (`state.get('__quantized')` is `True`), the system will:

1. Check if the `diffq` library is installed
2. Use the appropriate method to restore the quantized state
3. Raise an error if `diffq` is not available

Sources: [demucs/states.py:83-132]()

## Integration with PyTorch Hub

Demucs exposes its model loading system through PyTorch Hub via the `hubconf.py` file, which enables users to load models using:

```python
model = torch.hub.load('facebookresearch/demucs', 'get_model', name='htdemucs')
```

Sources: [hubconf.py:1-11]()

## Loading Models from the Command Line

The command-line interface includes flags for specifying which model to load:

```
-s, --sig        Locally trained XP signature
-n, --name       Pretrained model name or signature (default: htdemucs)
--repo           Folder containing pretrained models for use with -n
```

These flags are processed by the `add_model_flags()` function in `pretrained.py` and then used by `get_model_from_args()` to load the appropriate model.

Sources: [demucs/pretrained.py:32-38](), [demucs/pretrained.py:88-98]()

## Default Model Handling

The system defines a default model (`DEFAULT_MODEL = 'htdemucs'`) which is used when no specific model is requested. This model is the latest Hybrid Transformer Demucs model (v4).

Sources: [demucs/pretrained.py:24]()

## Loading Process Sequence

The following table summarizes the typical sequence of operations when loading a model:

| Step | Main Function | Description |
|------|---------------|-------------|
| 1 | `get_model()` or `get_model_from_args()` | Entry point for model loading |
| 2 | Creation of appropriate repositories | Sets up `RemoteRepo`, `LocalRepo`, `BagOnlyRepo`, and `AnyModelRepo` |
| 3 | `AnyModelRepo.get_model()` | Delegates to the appropriate repository |
| 4 | `ModelOnlyRepo.get_model()` or `BagOnlyRepo.get_model()` | Loads the model or bag from its source |
| 5 | `load_model()` | Handles the actual loading of model states |
| 6 | `set_state()` | Applies the loaded state to the model |
| 7 | Model returned in eval mode | Final step before returning to the caller |

Sources: [demucs/pretrained.py:59-98](), [demucs/repo.py:148-166](), [demucs/states.py:50-107]()

---

# Page: Audio Processing Pipeline

# Audio Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demucs/apply.py](demucs/apply.py)
- [demucs/audio.py](demucs/audio.py)

</details>



This document describes the audio processing pipeline in Demucs, detailing how audio is handled from input to output during the source separation process. The pipeline includes loading audio files, processing them for model application, applying separation models, and generating the final output audio stems. For information about model architectures, see [Model Architecture](#5).

## Overview of the Audio Processing Pipeline

The audio processing pipeline in Demucs manages the entire flow of audio data through the system, encompassing loading, transformation, model application, and output generation. This pipeline is designed to handle various audio formats and efficiently process them while maintaining high quality output.

```mermaid
flowchart TD
    A["Input Audio"] --> B["Audio Loading"]
    B --> C["Preprocessing"]
    C --> D["Model Application"]
    D --> E["Postprocessing"]
    E --> F["Output Stems"]

    subgraph "Audio Loading"
        B1["AudioFile Class"]
        B2["ffmpeg Decoding"]
    end

    subgraph "Preprocessing"
        C1["Resampling"]
        C2["Channel Conversion"]
        C3["Chunking"]
    end

    subgraph "Model Application"
        D1["Time Shifting"]
        D2["Overlap Processing"]
        D3["Model Forward Pass"]
    end

    subgraph "Postprocessing"
        E1["Combining Chunks"]
        E2["Clip Prevention"]
        E3["Format Conversion"]
    end

    B --> B1
    B1 --> B2
    C --> C1
    C1 --> C2
    C2 --> C3
    D --> D1
    D1 --> D2
    D2 --> D3
    E --> E1
    E1 --> E2
    E2 --> E3
```

Sources: [demucs/audio.py:27-142](), [demucs/apply.py:145-322]()

## Audio Input Processing

The audio input processing component handles loading audio files in various formats and preparing them for model application. This stage is critical as it ensures that audio data is in the correct format expected by the separation models.

### The AudioFile Class

The `AudioFile` class is the primary entry point for loading audio data in Demucs. It provides a flexible interface to read audio from any format supported by ffmpeg, with support for resampling and channel conversion on the fly.

```mermaid
classDiagram
    class AudioFile {
        +path: Path
        +_info: dict
        +__init__(path: Path)
        +info() dict
        +duration() float
        +_audio_streams() list
        +channels(stream=0) int
        +samplerate(stream=0) int
        +read(seek_time, duration, streams, samplerate, channels) Tensor
    }
```

Key capabilities of the `AudioFile` class:
- Reading audio from any ffmpeg-supported format
- Extracting specific time segments
- Resampling to a target sample rate
- Converting to a specific number of channels
- Handling multi-stream audio files

Sources: [demucs/audio.py:28-140]()

### Audio Reading Process

The reading process uses ffmpeg to decode audio files and convert them to raw PCM format, which is then loaded as a PyTorch tensor:

```mermaid
flowchart LR
    A["Audio File"] --> B["ffprobe\nMetadata Extraction"]
    A --> C["ffmpeg\nDecoding"]
    C --> D["Raw PCM Data"]
    D --> E["PyTorch Tensor\nConversion"]
    E --> F["Channel & Sample Rate\nConversion"]
    F --> G["Final Audio Tensor"]
```

The `read` method in `AudioFile` provides several options:
- `seek_time`: For reading from a specific point in the audio
- `duration`: For limiting the length of audio read
- `streams`: For selecting specific audio streams
- `samplerate`: For resampling during reading
- `channels`: For converting to mono or specific channel count

Sources: [demucs/audio.py:71-140]()

## Audio Processing for Model Application

Once audio is loaded, it must be processed appropriately for model application. This involves handling chunks of audio, applying time shifts, and managing overlaps between segments.

### Chunking and Overlap Processing

For long audio files or models with large memory requirements, Demucs uses a chunking strategy that breaks the audio into smaller segments, processes each segment, and then combines the results:

```mermaid
flowchart TD
    A["Full Audio"] --> B["Split into Chunks"]
    B --> C["Process Each Chunk"]
    C --> D["Apply Weight Window"]
    D --> E["Overlap-Add Combination"]
    E --> F["Complete Separated Audio"]

    subgraph "Chunk Processing"
        C1["Chunk 1"]
        C2["Chunk 2"]
        C3["Chunk 3"]
        C4["..."]
    end
    
    C --> C1
    C --> C2
    C --> C3
    C --> C4
```

Key aspects of chunking:
- Segments are typically 8 seconds long (configurable via the `segment` parameter)
- Overlapping windows use a transition power to ensure smooth transitions
- A weighted average is used for the overlapping regions

Sources: [demucs/apply.py:257-301]()

### The TensorChunk Class

The `TensorChunk` class provides an efficient way to handle audio chunks without creating unnecessary copies of data:

```mermaid
classDiagram
    class TensorChunk {
        +tensor: Tensor
        +offset: int
        +length: int
        +device: Device
        +__init__(tensor, offset, length)
        +shape() list
        +padded(target_length) Tensor
    }
```

This class allows for:
- Referencing a portion of a tensor without copying
- Adding padding as needed for processing
- Efficient handling of overlaps

Sources: [demucs/apply.py:82-132]()

### Time Shifting Technique

The "shift trick" is a key technique used to improve separation quality:

```mermaid
flowchart TD
    A["Original Mix"] --> B["Apply Random Time Shifts"]
    B --> C["Process Each Shifted Version"]
    C --> D["Apply Inverse Time Shifts"]
    D --> E["Average Results"]
    
    subgraph "Shifted Versions"
        C1["Shift 1"]
        C2["Shift 2"]
        C3["Shift n"]
    end
    
    C --> C1
    C --> C2
    C --> C3
```

The shift trick:
- Applies random time shifts (up to 0.5 seconds) to the input
- Processes each shifted version independently
- Applies the inverse shift to the output
- Averages all shifted outputs
- Makes the system effectively time-equivariant, improving SDR by up to 0.2 points

Sources: [demucs/apply.py:238-256]()

## Model Application Process

The core of the separation process is the application of one or more models to the processed audio input. This section covers how models are applied to audio data.

### The apply_model Function

The `apply_model` function is the central component for applying models to mixes:

```mermaid
flowchart TD
    A["Input Mix"] --> B{"Apply Shifts?"}
    B -->|"Yes"| C["Apply Multiple Shifts"]
    B -->|"No"| D{"Split?"}
    
    C --> I["Average Results"]
    I --> J["Return Separated Audio"]
    
    D -->|"Yes"| E["Split into Segments"]
    D -->|"No"| F["Process Entire Mix"]
    
    E --> G["Process Each Segment"]
    G --> H["Combine Segments"]
    H --> J
    
    F --> J
```

Key parameters:
- `shifts`: Number of time shifts to apply
- `split`: Whether to break the audio into segments
- `overlap`: Overlap between consecutive segments
- `transition_power`: Control for transition smoothness
- `segment`: Override for model segment length

Sources: [demucs/apply.py:145-322]()

### Bag of Models

For improved separation quality, Demucs supports using multiple models together as a "bag of models":

```mermaid
classDiagram
    class BagOfModels {
        +models: ModuleList
        +weights: list
        +audio_channels: int
        +samplerate: int
        +sources: list
        +__init__(models, weights, segment)
        +max_allowed_segment() float
    }
```

When applying a `BagOfModels`:
- Each model is applied independently
- Results are weighted according to the specified weights
- The weighted results are averaged to produce the final output

Sources: [demucs/apply.py:29-79](), [demucs/apply.py:201-229]()

## Audio Output Processing

After model application, the separated audio needs to be processed for output. This includes preventing clipping and converting to the desired output format.

### Clip Prevention

To prevent clipping in the output audio, Demucs provides several strategies:

```mermaid
flowchart LR
    A["Raw Separated Audio"] --> B{"Clip Prevention Mode"}
    B -->|"rescale"| C["Scale by Maximum Value"]
    B -->|"clamp"| D["Clamp to [-0.99, 0.99]"]
    B -->|"tanh"| E["Apply tanh Function"]
    B -->|"none"| F["No Prevention"]
    C --> G["Final Audio"]
    D --> G
    E --> G
    F --> G
```

Sources: [demucs/audio.py:218-233]()

### Format Conversion and Saving

Demucs supports saving audio in various formats with configurable parameters:

```mermaid
flowchart TD
    A["Separated Audio Tensor"] --> B["Clip Prevention"]
    B --> C{"Output Format"}
    C -->|".mp3"| D["MP3 Encoding"]
    C -->|".wav"| E["WAV Encoding"]
    C -->|".flac"| F["FLAC Encoding"]
    D --> G["Final Output Files"]
    E --> G
    F --> G
```

The `save_audio` function provides options for:
- Bitrate (for MP3)
- Bits per sample (for WAV and FLAC)
- Floating-point vs. integer PCM format
- MP3 encoding quality preset

Sources: [demucs/audio.py:236-265]()

## Key Utilities and Helper Functions

The audio processing pipeline includes several utility functions that support audio transformation and conversion.

### Channel Conversion

The `convert_audio_channels` function handles conversion between different channel configurations:

- **Mono to Stereo**: Duplicates the mono channel across all target channels
- **Stereo to Mono**: Averages all channels
- **Multi-channel to Fewer Channels**: Takes the first channels
- **Fewer Channels to More Channels**: Only supported for mono input

Sources: [demucs/audio.py:143-166]()

### Sample Rate Conversion

Sample rate conversion is handled through the `julius` library, which provides high-quality resampling:

```mermaid
flowchart LR
    A["Input Audio"] --> B["Channel Conversion"]
    B --> C["julius.resample_frac()"]
    C --> D["Output Audio"]
```

Sources: [demucs/audio.py:169-172]()

### PCM Format Conversions

Various functions handle PCM format conversions:
- `i16_pcm`: Converts to 16-bit integer PCM
- `f32_pcm`: Converts to 32-bit float PCM
- `as_dtype_pcm`: Converts based on the specified dtype

Sources: [demucs/audio.py:175-196]()

## Complete Pipeline Flow

This diagram illustrates the complete flow of audio through the Demucs processing pipeline:

```mermaid
flowchart TD
    A["Input Audio File"] --> B["AudioFile.read()"]
    B --> C["Channel & Sample Rate Conversion"]
    C --> D{"Multiple Models?"}
    
    D -->|"Yes"| E["BagOfModels Processing"]
    D -->|"No"| F{"Apply Shifts?"}
    
    E --> K["Weighted Average"]
    
    F -->|"Yes"| G["Process Multiple Shifts"]
    F -->|"No"| H{"Split Audio?"}
    
    G --> L["Average Results"]
    
    H -->|"Yes"| I["Process Audio Chunks"]
    H -->|"No"| J["Process Entire Audio"]
    
    I --> M["Weighted Combination"]
    
    J --> N["Single Model Output"]
    L --> N
    M --> N
    K --> N
    
    N --> O["Clip Prevention"]
    O --> P["Format Conversion"]
    P --> Q["Output Files"]
```

Sources: [demucs/audio.py:1-265](), [demucs/apply.py:1-322]()

## Summary

The Audio Processing Pipeline in Demucs provides a robust and flexible framework for handling audio throughout the source separation process. Key features include:

1. **Flexible audio loading** via the `AudioFile` class with support for various formats
2. **Efficient chunking** to handle long audio tracks while maintaining memory efficiency
3. **Time shifting** to improve separation quality
4. **Model ensemble support** through the `BagOfModels` class
5. **Sophisticated output processing** with clip prevention and multiple format support

This pipeline ensures high-quality audio source separation while providing multiple configuration options to balance quality, speed, and memory requirements.

Sources: [demucs/audio.py:1-265](), [demucs/apply.py:1-322]()

---

# Page: Utilities and Helper Functions

# Utilities and Helper Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demucs/utils.py](demucs/utils.py)

</details>



The Demucs codebase includes a collection of utility functions and helper classes that provide common functionality used throughout the source separation system. This page documents these utilities, which support audio processing operations, dataset handling, and execution flow management. For information about the main audio processing pipeline, see [Audio Processing Pipeline](#6).

## Overview of Utilities

The utilities in Demucs primarily reside in the `utils.py` module and offer functionality that includes tensor manipulation, metric tracking, file management, and execution control. These functions serve as building blocks for the more complex operations in the source separation pipeline.

```mermaid
graph TD
    subgraph "Tensor Operations"
        A["unfold()"] --> B["Frame Extraction"]
        C["center_trim()"] --> D["Tensor Alignment"]
    end
    
    subgraph "Metrics and Monitoring"
        E["pull_metric()"] --> F["Metric Extraction"]
        G["EMA()"] --> H["Exponential Moving Average"]
        I["sizeof_fmt()"] --> J["Human-readable Sizes"]
    end
    
    subgraph "File and Data Management"
        K["temp_filenames()"] --> L["Temporary File Handling"]
        M["random_subset()"] --> N["Dataset Sampling"]
    end
    
    subgraph "Execution Control"
        O["DummyPoolExecutor"] --> P["Sequential Execution"]
    end
```

Sources: [demucs/utils.py:1-150]()

## Tensor Manipulation Functions

### Frame Extraction with `unfold`

The `unfold` function extracts frames from a tensor with a given kernel size and stride, essential for processing audio in overlapping windows.

```mermaid
flowchart LR
    A["Input Tensor [*OT, T]"] --> B["Pad to Required Length"]
    B --> C["Calculate Strides"]
    C --> D["Create Strided View"]
    D --> E["Output Tensor [*OT, F, K]"]
```

**Function Signature:**
```python
def unfold(a, kernel_size, stride)
```

- **Parameters:**
  - `a`: Input tensor of shape `[*OT, T]`
  - `kernel_size`: Size of each frame (K)
  - `stride`: Step size between consecutive frames
- **Returns:** Tensor of shape `[*OT, F, K]` where F is the number of frames

This function pads the input to ensure that it can be fully covered by frames of the specified kernel size with the given stride. It uses `as_strided` for memory-efficient frame extraction without creating copies of the data.

Sources: [demucs/utils.py:20-35]()

### Tensor Alignment with `center_trim`

The `center_trim` function trims a tensor symmetrically to match a reference length, ensuring alignment between tensors of different sizes.

```mermaid
flowchart TD
    A["Input Tensor"] --> B{"Tensor size > Reference size?"}
    B -->|Yes| C["Calculate trim amount"]
    C --> D["Trim equally from both sides"]
    D --> F["Trimmed Tensor"]
    B -->|No| E["Error: Tensor must be larger than reference"]
```

**Function Signature:**
```python
def center_trim(tensor: torch.Tensor, reference: tp.Union[torch.Tensor, int])
```

- **Parameters:**
  - `tensor`: Tensor to trim
  - `reference`: Reference tensor or integer length
- **Returns:** Trimmed tensor

This function is particularly useful for aligning the output of a model with the input when processing causes changes in tensor dimensions. If the size difference is odd, the extra sample is removed from the right side.

Sources: [demucs/utils.py:38-54]()

## Metrics and Monitoring

### Metric Extraction with `pull_metric`

The `pull_metric` function extracts specific metrics from a list of metric dictionaries using dot notation for nested fields.

**Function Signature:**
```python
def pull_metric(history: tp.List[dict], name: str)
```

- **Parameters:**
  - `history`: List of metric dictionaries
  - `name`: Name of the metric to extract (can use dot notation for nested fields)
- **Returns:** List of extracted metric values

This function is useful for extracting training or evaluation metrics from logged history for analysis or visualization.

Sources: [demucs/utils.py:57-64]()

### Exponential Moving Average with `EMA`

The `EMA` function creates a stateful calculator for computing exponential moving averages of metrics.

```mermaid
flowchart LR
    A["Initial State"] --> B["EMA Calculator"]
    B --> C["Update with new metrics"]
    C --> D["Updated averages"]
    D --> C
```

**Function Signature:**
```python
def EMA(beta: float = 1)
```

- **Parameters:**
  - `beta`: Smoothing factor (1 = simple average, <1 = exponential average)
- **Returns:** Function that updates and returns averaged metrics

The returned function takes a dictionary of metrics and a weight, updating the internal state and returning the new averaged values. This is particularly useful for smoothing training metrics over time.

Sources: [demucs/utils.py:67-85]()

### Human-Readable Size Formatting with `sizeof_fmt`

The `sizeof_fmt` function converts a byte size to a human-readable string representation.

**Function Signature:**
```python
def sizeof_fmt(num: float, suffix: str = 'B')
```

- **Parameters:**
  - `num`: Size in bytes
  - `suffix`: Unit suffix (default 'B' for bytes)
- **Returns:** Formatted string (e.g., "3.1MiB")

This utility helps in displaying file sizes or memory usage in a user-friendly format.

Sources: [demucs/utils.py:88-97]()

## File and Data Management

### Temporary File Management with `temp_filenames`

The `temp_filenames` context manager creates and manages temporary filenames for operations that require disk storage.

```mermaid
flowchart TD
    A["Enter context"] --> B["Create temporary filenames"]
    B --> C["Yield filenames"]
    C --> D["Operations using filenames"]
    D --> E["Exit context"]
    E --> F["Delete temporary files"]
```

**Function Signature:**
```python
@contextmanager
def temp_filenames(count: int, delete=True)
```

- **Parameters:**
  - `count`: Number of temporary filenames to create
  - `delete`: Whether to delete the files when done (default True)
- **Yields:** List of temporary filenames

This context manager is useful for operations that need to save intermediate results to disk, ensuring proper cleanup afterward.

Sources: [demucs/utils.py:100-110]()

### Dataset Sampling with `random_subset`

The `random_subset` function creates a random subset of a dataset for faster experimentation or validation.

**Function Signature:**
```python
def random_subset(dataset, max_samples: int, seed: int = 42)
```

- **Parameters:**
  - `dataset`: Original dataset
  - `max_samples`: Maximum number of samples to include
  - `seed`: Random seed for reproducibility
- **Returns:** Subset of the original dataset

This function is particularly useful during development and testing phases when working with the full dataset would be too time-consuming.

Sources: [demucs/utils.py:113-119]()

## Execution Control

### Sequential Task Execution with `DummyPoolExecutor`

The `DummyPoolExecutor` class provides a drop-in replacement for `concurrent.futures.ThreadPoolExecutor` that executes tasks sequentially instead of in parallel.

```mermaid
flowchart LR
    A["DummyPoolExecutor"] --> B["submit(func, *args)"]
    B --> C["DummyResult object"]
    C --> D["result() method"]
    D --> E["Sequential execution"]
    A --> F["shutdown()"]
    F --> G["Cancel pending tasks"]
```

**Class Methods:**
- `__init__(workers=0)`: Initialize the executor
- `submit(func, *args, **kwargs)`: Submit a function for execution
- `shutdown(*_, **__)`: Cancel pending tasks
- Context manager support (`__enter__`, `__exit__`)

This class is useful for debugging or in environments where parallel execution is problematic. It maintains the same interface as `ThreadPoolExecutor` for compatibility.

Sources: [demucs/utils.py:122-149]()

## Integration with Demucs System

The utility functions in `utils.py` support various components of the Demucs system. The following diagram illustrates how these utilities are integrated into the main system:

```mermaid
graph TD
    subgraph "Audio Processing"
        A["unfold()"] --> B["Chunking Audio"]
        C["center_trim()"] --> D["Aligning Outputs"]
    end
    
    subgraph "Training System"
        E["pull_metric()"] --> F["Performance Tracking"]
        G["EMA()"] --> H["Metric Smoothing"]
        I["random_subset()"] --> J["Dataset Management"]
    end
    
    subgraph "Separation Engine"
        K["temp_filenames()"] --> L["Intermediate Storage"]
        M["DummyPoolExecutor"] --> N["Execution Control"]
        O["sizeof_fmt()"] --> P["Progress Reporting"]
    end
    
    B --> Q["Model Application"]
    D --> Q
    J --> R["Model Training"]
    H --> R
    F --> S["Evaluation"]
    L --> T["Output Processing"]
    N --> U["Parallel Processing"]
    P --> V["User Interface"]
```

Sources: [demucs/utils.py:1-150]()

## Usage Patterns

The utility functions are used in various patterns throughout the codebase:

### Audio Frame Processing

For audio processing, a common pattern involves:
1. Using `unfold` to break audio into frames
2. Processing each frame through the model
3. Using `center_trim` to align the outputs

### Metric Tracking

For monitoring training progress:
1. Collecting metrics during training
2. Using `EMA` to smooth fluctuations
3. Using `pull_metric` to extract specific metrics for visualization

### Execution Flow

For controlling parallel execution:
1. Using `DummyPoolExecutor` during development or debugging
2. Switching to `ThreadPoolExecutor` for production

### File Management

For temporary storage needs:
1. Using `temp_filenames` to create temporary files
2. Processing and storing intermediate results
3. Automatic cleanup when operations complete

These patterns demonstrate how the utility functions serve as essential building blocks for the more complex operations in the Demucs source separation system.

---

# Page: Training System

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demucs/grids/repro.py](demucs/grids/repro.py)
- [demucs/train.py](demucs/train.py)
- [docs/training.md](docs/training.md)

</details>



This document outlines the training system used in Demucs for training music source separation models. It covers dataset preparation, model architecture selection, configuration management, training workflow, and model evaluation and export. For information about using pre-trained models for audio separation, see [Command-Line Interface](#3) and [Python API](#4).

## System Architecture

The training system in Demucs is built around several key components that work together to facilitate the training of source separation models.

```mermaid
graph TD
    User([User]) --> DoraRun["dora run command"]
    DoraRun --> TrainPy["train.py main()"]
    
    TrainPy --> GetSolver["get_solver()"]
    GetSolver --> DataPipeline["Dataset Preparation"]
    GetSolver --> ModelSetup["Model Setup"]
    GetSolver --> OptimSetup["Optimizer Setup"]
    GetSolver --> SolverInit["Solver Initialization"]
    
    DataPipeline --> GetDatasets["get_datasets()"]
    GetDatasets --> DataLoaders["Train/Valid Loaders"]
    
    ModelSetup --> GetModel["get_model()"]
    GetModel --> ModelArch["Model Architecture"]
    
    OptimSetup --> GetOptimizer["get_optimizer()"]
    GetOptimizer --> Optimizer["Optimizer Configuration"]
    
    SolverInit --> Solver["Solver class"]
    Solver --> TrainMethod["solver.train()"]
    
    TrainMethod --> Training["Training Loop"]
    Training --> Evaluation["Evaluation"]
    Evaluation --> Checkpoints["Checkpointing"]
    
    Checkpoints --> ExportTool["tools.export"]
    ExportTool --> ReleasedModel["Released Model"]
```

The main components are:
- **Dataset Preparation**: Handles loading and preprocessing audio datasets
- **Model Setup**: Initializes model architecture based on configuration
- **Optimizer Setup**: Configures the optimization algorithm
- **Training Loop**: Executes training iterations, loss calculation, and backpropagation
- **Evaluation**: Assesses model performance during and after training
- **Export**: Prepares trained models for use in separation

Sources: [demucs/train.py:1-251]()

## Dataset Preparation

The training system supports multiple dataset formats and sources:

```mermaid
flowchart TD
    A["get_datasets()"] --> B{"Use MusDB?"}
    B -->|"Yes"| C["get_musdb_wav_datasets()"]
    B -->|"No"| D["Empty Sets"]
    
    A --> E{"Use WAV?"}
    E -->|"Yes"| F["get_wav_datasets()"]
    
    A --> G{"Use WAV2?"}
    G -->|"Yes"| H["get_wav_datasets(wav2)"]
    
    C --> I["train_set, valid_set"]
    D --> I
    F --> J["extra_train_set, extra_valid_set"]
    H --> K["extra_train_set2, extra_valid_set2"]
    
    J --> L["ConcatDataset"]
    K --> L
    I --> L
    
    L --> M["Augmentation"]
    M --> N["RepitchedWrapper"]
    
    N --> O["DataLoader"]
    O --> P["Distributed DataLoader"]
```

### Supported Datasets

| Dataset Type | Description | Configuration |
|--------------|-------------|---------------|
| **MusDB HQ** | Standard benchmark dataset for music source separation | Path set in `conf/config.yaml` under `dset.musdb` |
| **Custom WAV datasets** | User-provided WAV files organized by source | Path set in `conf/config.yaml` under `dset.wav` |
| **Automix dataset** | Generated dataset aligning BPM, first beat, and pitches | Created using `tools/automix.py` |

The dataset loading is managed by the `get_datasets()` function [demucs/train.py:109-148](), which loads both training and validation sets. It can combine multiple datasets with configurable weighting:

```python
# From demucs/train.py
def get_datasets(args):
    if args.dset.use_musdb:
        train_set, valid_set = get_musdb_wav_datasets(args.dset)
    else:
        train_set, valid_set = [], []
    if args.dset.wav:
        extra_train_set, extra_valid_set = get_wav_datasets(args.dset)
        train_set = ConcatDataset([train_set, extra_train_set])
        valid_set = ConcatDataset([valid_set, extra_valid_set])
    # ... additional dataset handling
```

Dataset metadata is cached to speed up loading. If a dataset changes, the cache can be cleared by deleting the `metadata` folder.

Sources: [demucs/train.py:109-148](), [docs/training.md:8-43]()

## Model Architecture Selection

The training system supports several model architectures:

```mermaid
graph TD
    subgraph "Model Selection"
        GetModel["get_model()"] --> ModelCheck{"Which model?"}
        ModelCheck -->|"model=demucs"| Demucs["Demucs Class"]
        ModelCheck -->|"model=hdemucs"| HDemucs["HDemucs Class"]
        ModelCheck -->|"model=htdemucs"| HTDemucs["HTDemucs Class"]
        ModelCheck -->|"model=torch_hdemucs"| TorchHDemucs["TorchHDemucsWrapper"]
    end
    
    subgraph "Model Parameters"
        Params["Common Parameters:
        - sources
        - audio_channels
        - samplerate
        - segment"]
    end
    
    Params --> Demucs
    Params --> HDemucs
    Params --> HTDemucs
    Params --> TorchHDemucs
    
    Demucs --> ModelInstance["Model Instance"]
    HDemucs --> ModelInstance
    HTDemucs --> ModelInstance
    TorchHDemucs --> ModelInstance
```

### Available Architectures

| Architecture | Description | Class |
|--------------|-------------|-------|
| **demucs** | Original time-domain model | `Demucs` |
| **hdemucs** | Hybrid Demucs (v3) with time and frequency domain processing | `HDemucs` |
| **htdemucs** | Hybrid Transformer Demucs (v4) with cross-domain transformer | `HTDemucs` |
| **torch_hdemucs** | TorchAudio implementation of HDemucs | `TorchHDemucsWrapper` |

Model selection and initialization is handled by the `get_model()` function [demucs/train.py:57-72]():

```python
def get_model(args):
    extra = {
        'sources': list(args.dset.sources),
        'audio_channels': args.dset.channels,
        'samplerate': args.dset.samplerate,
        'segment': args.model_segment or 4 * args.dset.segment,
    }
    klass = {
        'demucs': Demucs,
        'hdemucs': HDemucs,
        'htdemucs': HTDemucs,
        'torch_hdemucs': TorchHDemucsWrapper,
    }[args.model]
    kw = OmegaConf.to_container(getattr(args, args.model), resolve=True)
    model = klass(**extra, **kw)
    return model
```

Sources: [demucs/train.py:57-72](), [docs/training.md:92-103]()

## Training Configuration and Experimentation

The training system uses Hydra for configuration management and Dora for experiment tracking.

```mermaid
flowchart TD
    A["Hydra Config"] --> B["conf/config.yaml"]
    B --> C["Base Configuration"]
    
    B --> D["Model Configs"]
    D --> D1["demucs: {...}"]
    D --> D2["hdemucs: {...}"]
    D --> D3["htdemucs: {...}"]
    
    B --> E["Dataset Configs"]
    E --> E1["dset: {...}"]
    
    B --> F["Optimizer Configs"]
    F --> F1["optim: {...}"]
    
    G["Command-line Overrides"] --> H["Final Config"]
    C --> H
    D --> H
    E --> H
    F --> H
    
    H --> I["Dora Experiment"]
    I --> J["Unique Signature"]
    J --> K["Experiment Folder"]
    K --> L["Checkpoints"]
    K --> M["Logs"]
    
    N["dora run Command"] --> G
    O["dora grid Command"] --> P["Grid Search"]
    P --> N
```

### Configuration System

The configuration system uses a hierarchical structure:

| Configuration Type | Description | Location |
|-------------------|-------------|----------|
| **Base Configuration** | Core settings and defaults | `conf/config.yaml` |
| **Model-specific** | Parameters for each model architecture | Model-specific sections in `conf/config.yaml` |
| **Dataset Configuration** | Dataset paths and parameters | `conf/dset/*.yaml` |
| **Variant Configuration** | Predefined parameter combinations | `conf/variant/*.yaml` |

### Dora Experiment Management

The training system uses [Dora](https://github.com/facebookresearch/dora) for experiment management, providing:

1. **Unique Experiment Signatures**: Each hyperparameter combination gets a unique hash (e.g., `9357e12e`)
2. **Automatic Checkpointing**: Experiments can be stopped and resumed seamlessly
3. **Experiment Tracking**: Logs and metrics stored in experiment-specific folders
4. **Grid Search**: Easy exploration of multiple hyperparameter combinations

Key Dora commands:

```bash
# Get information about an experiment
dora info -f 81de367c

# Run an experiment with the same hyperparameters as a previous one
dora run -d -f 81de367c

# Run an experiment with modified hyperparameters
dora run -d -f 81de367c hdemucs.channels=32
```

Sources: [docs/training.md:45-81](), [docs/training.md:84-91](), [demucs/train.py:207-243]()

## Training Loop and Optimizer

The training loop is implemented in the `Solver` class and handles all aspects of model training.

```mermaid
graph TD
    subgraph "Optimizer Setup"
        A["get_optimizer()"] --> B["Create Parameter Groups"]
        B --> C{"Optimizer Type"}
        C -->|"optim=adam"| D["torch.optim.Adam"]
        C -->|"optim=adamw"| E["torch.optim.AdamW"]
        D --> F["Configured Optimizer"]
        E --> F
    end
    
    subgraph "Training Loop"
        G["solver.train()"] --> H["For each epoch"]
        H --> I["For each batch"]
        I --> J["Forward Pass"]
        J --> K["Loss Calculation"]
        K --> L["Backward Pass"]
        L --> M["Optimizer Step"]
        M --> N["Update EMA"]
        N --> O{"Checkpoint?"}
        O -->|"Yes"| P["Save Checkpoint"]
        O -->|"No"| I
        P --> Q{"Evaluate?"}
        Q -->|"Yes"| R["Evaluate Model"]
        Q -->|"No"| H
        R --> H
    end
```

### Optimizer Configuration

The optimizer is configured by the `get_optimizer()` function [demucs/train.py:75-106]():

```python
def get_optimizer(model, args):
    seen_params = set()
    other_params = []
    groups = []
    for n, module in model.named_modules():
        if hasattr(module, "make_optim_group"):
            group = module.make_optim_group()
            params = set(group["params"])
            assert params.isdisjoint(seen_params)
            seen_params |= set(params)
            groups.append(group)
    # ... parameter grouping logic
    if args.optim.optim == "adam":
        return torch.optim.Adam(
            parameters,
            lr=args.optim.lr,
            betas=(args.optim.momentum, args.optim.beta2),
            weight_decay=args.optim.weight_decay,
        )
    elif args.optim.optim == "adamw":
        return torch.optim.AdamW(
            parameters,
            lr=args.optim.lr,
            betas=(args.optim.momentum, args.optim.beta2),
            weight_decay=args.optim.weight_decay,
        )
```

This function creates parameter groups for different model components and initializes either the Adam or AdamW optimizer based on configuration.

### Data Augmentation

The training system supports data augmentation, particularly repitching for vocals through the `RepitchedWrapper` class:

```python
# Applying repitching augmentation
if args.augment.repitch.proba:
    vocals = []
    if 'vocals' in args.dset.sources:
        vocals.append(args.dset.sources.index('vocals'))
    else:
        logger.warning('No vocal source found')
    if args.augment.repitch.proba:
        train_set = RepitchedWrapper(train_set, vocals=vocals, **args.augment.repitch)
```

This augmentation helps the model generalize better to vocals with varying pitches.

Sources: [demucs/train.py:75-106](), [demucs/train.py:180-188]()

## Model Evaluation and Export

The training system includes tools for evaluating models and exporting them for use in separation.

```mermaid
flowchart TD
    A["Trained Model"] --> B["Evaluation"]
    B --> C["SDR Metrics"]
    
    A --> D["Model Export"]
    D --> E["tools/export.py"]
    E --> F["Exported Model in release_models/"]
    
    F --> G["Single Model Use"]
    F --> H["Bag of Models"]
    
    H --> I["Custom YAML Configuration"]
    I --> J["Weighted Combination"]
    
    G --> K["Use with demucs command"]
    J --> K
```

### Evaluation Metrics

Models are evaluated using:

| Metric | Description | Frequency |
|--------|-------------|-----------|
| **MDX SDR** | Signal-to-Distortion Ratio definition from the MDX competition | Every 20 epochs |
| **Old-style SDR** | Original SDR definition | End of training |

### Model Export

Trained models can be exported using the `tools/export.py` script:

```bash
python -m tools.export 9357e12e [OTHER SIGS ...]
```

The exported models are stored in `release_models/` and can be used with the `demucs` separation command:

```bash
demucs --repo ./release_models -n 9357e12e my_track.mp3
```

### Bag of Models

Multiple models can be combined into a "bag of models" for better performance by creating a YAML configuration file:

```yaml
# Example bag configuration
models:
  - 0d19c1c6  # First model signature
  - 7ecf8ec1  # Second model signature
  - c511e2ab  # Third model signature
weights:
  - [1, 1, 1, 1]  # Weights for first model (drums, bass, other, vocals)
  - [0, 1, 0, 0]  # Second model only for bass
  - [0, 0, 1, 1]  # Third model for other and vocals
```

Sources: [docs/training.md:130-158](), [docs/training.md:159-175]()

## Fine-tuning and Advanced Usage

The training system supports fine-tuning pre-trained models and other advanced workflows.

```mermaid
flowchart TD
    A["Base Model"] --> B["Fine-tuning"]
    B --> C["dora run command with continue_from"]
    
    D["Grid Search"] --> E["dora grid FILE"]
    E --> F["Multiple Experiments"]
    
    G["Model Combination"] --> H["Bag of Models"]
    H --> I["Equal Weights"]
    H --> J["Custom Weights per Source"]
```

### Fine-tuning

Models can be fine-tuned from a previous checkpoint:

```bash
dora run -d -f 81de367c continue_from=81de367c dset=auto_mus variant=finetune
```

This command:
1. Uses hyperparameters from experiment `81de367c`
2. Loads weights from the same experiment
3. Uses the automix dataset
4. Applies fine-tuning configuration variant

### Grid Search

The training system supports grid search through grid definition files in `demucs/grids/`:

```python
# Example from demucs/grids/repro.py
@MyExplorer
def explorer(launcher):
    launcher.bind_({'ema.epoch': [0.9, 0.95]})
    launcher.bind_({'ema.batch': [0.9995, 0.9999]})
    launcher.bind_({'epochs': 600})
    
    base = {'model': 'demucs', 'demucs.dconv_mode': 0, 'demucs.gelu': False,
            'demucs.lstm_layers': 2}
    newt = {'model': 'demucs', 'demucs.normalize': True}
    hdem = {'model': 'hdemucs'}
    
    with launcher.job_array():
        for model in [base, newt, hdem]:
            sub = launcher.bind(model)
            sub(svd)
            sub(svd, seed=43)
```

Run a grid search with:
```bash
dora grid gridname
```

Sources: [docs/training.md:117-128](), [demucs/grids/repro.py:1-51]()

## Complete Training Workflow

A typical workflow for training and using a Demucs model:

```mermaid
flowchart TD
    A["1. Setup Environment"] --> B["2. Prepare Dataset"]
    B --> C["3. Configure Training"]
    C --> D["4. Run Training"]
    D --> E["5. Evaluate Model"]
    E --> F["6. Export Model"]
    F --> G["7. Use for Separation"]
```

### Step-by-Step Process

1. **Setup Environment**
   - Install dependencies with Anaconda or pip
   - `conda env create -f environment-cuda.yml` or `pip install -r requirements.txt`

2. **Prepare Dataset**
   - Set up MusDB HQ dataset
   - Update paths in `conf/config.yaml`
   - For fine-tuning, create automix dataset: `python -m tools.automix`

3. **Configure Training**
   - Choose model architecture and hyperparameters
   - Create variant configuration if needed

4. **Run Training**
   - Use Dora: `dora run -d model=hdemucs hdemucs.channels=48 epochs=500`
   - Training progress is logged automatically

5. **Evaluate Model**
   - `python -m tools.test_pretrained --repo ./release_models -n SIGNATURE`

6. **Export Model**
   - `python -m tools.export SIGNATURE`

7. **Use for Separation**
   - `demucs --repo ./release_models -n SIGNATURE my_track.mp3`

Sources: [docs/training.md:3-6](), [docs/training.md:130-158]()

## Conclusion

The Demucs Training System provides a comprehensive framework for training music source separation models with different architectures, datasets, and training configurations. The integration with Dora and Hydra enables efficient experiment management and reproducibility, making it straightforward to train and evaluate models for different separation tasks.

For information about using pre-trained models for audio separation, see the [Command-Line Interface](#3) and [Python API](#4) documentation.

Sources: [demucs/train.py:1-251](), [docs/training.md:1-291]()

---

# Page: Dataset Preparation

# Dataset Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demucs/grids/repro.py](demucs/grids/repro.py)
- [demucs/repitch.py](demucs/repitch.py)
- [demucs/wav.py](demucs/wav.py)
- [docs/training.md](docs/training.md)
- [setup.py](setup.py)

</details>



This page explains how to prepare datasets for training music source separation models in the Demucs system. It covers the dataset types supported by Demucs, how to structure your data, metadata creation, and augmentation techniques. For information about training models with these datasets, see [Training System](#7).

## Dataset Support Overview

Demucs supports several dataset formats for training:

1. **MusDB HQ** - The primary dataset used for music source separation
2. **Custom WAV Datasets** - User-created datasets with specific directory structure
3. **Automix Dataset** - Generated dataset for fine-tuning with musically plausible remixes

```mermaid
flowchart TD
    subgraph "Supported Datasets"
        A["MusDB HQ Dataset"] --> D["Wavset"]
        B["Custom WAV Dataset"] --> D
        C["Automix Dataset<br>(for fine-tuning)"] --> D
        
        D --> E["Training System"]
        D --> F["RepitchedWrapper<br>(Optional Augmentation)"] --> E
    end
    
    subgraph "Dataset Preparation Flow"
        P1["Provide Dataset Path"] --> P2["Build Metadata"]
        P2 --> P3["Cache Metadata"]
        P3 --> P4["Create Wavset Instance"]
        P4 --> P5["Apply Optional Augmentation"]
    end
```

Sources: [demucs/wav.py:107-151](), [docs/training.md:8-40](), [demucs/repitch.py:18-56]()

## Directory Structure Requirements

### MusDB HQ Dataset

The MusDB HQ dataset (not the regular MusDB dataset, which is no longer supported) should be structured according to the musdb library expectations. For training with Demucs, you must specify the path to MusDB HQ in the configuration file.

### Custom WAV Dataset

Custom datasets must follow this directory structure:

```
custom_dataset/
├── train/
│   ├── track1/
│   │   ├── mixture.wav
│   │   ├── drums.wav
│   │   ├── bass.wav
│   │   ├── vocals.wav
│   │   └── other.wav
│   ├── track2/
│   │   └── ...
│   └── ...
└── valid/
    ├── track1/
    │   └── ...
    └── ...
```

Each track must be in its own folder, with separate WAV files for each source and the mixture. If the mixture file is missing, it will be automatically created by summing the sources.

Sources: [demucs/wav.py:30-75](), [docs/training.md:10-16]()

## Wavset: The Core Dataset Class

The `Wavset` class is the primary dataset representation in Demucs. It handles reading audio files, segmentation, normalization, and channel conversion.

```mermaid
classDiagram
    class Wavset {
        +root: Path
        +metadata: OrderedDict
        +segment: float
        +shift: float
        +normalize: bool
        +sources: list[str]
        +channels: int
        +samplerate: int
        +ext: str
        +num_examples: list
        +__len__()
        +get_file(name, source)
        +__getitem__(index)
    }
    
    Wavset --> "OrderedDict~metadata~"
    Wavset --> "AudioProcessing"
```

Key features of `Wavset`:

- **Segmentation**: Splits tracks into fixed-length segments for training
- **Normalization**: Normalizes audio based on track-level statistics
- **Resampling**: Converts audio to the target sample rate
- **Channel Conversion**: Ensures consistent number of channels

Sources: [demucs/wav.py:107-184]()

## Metadata Management

Metadata is crucial for efficient dataset processing. It includes information about each track such as:
- Length (in samples)
- Mean and standard deviation (for normalization)
- Sample rate

```mermaid
flowchart TD
    A["build_metadata()"] -->|"Scans dataset"| B["Metadata JSON"]
    
    B -->|"Cached for reuse"| C["metadata/wav_{hash}.json"]
    
    D["get_wav_datasets()"] -->|"Loads metadata"| B
    E["get_musdb_wav_datasets()"] -->|"Loads metadata"| B
    
    B -->|"Used to create"| F["Wavset"]
```

The metadata is created once and cached to avoid rescanning the dataset on every run. If you change your dataset, you should delete the cached metadata file in the `metadata` folder to force a rescan.

Sources: [demucs/wav.py:78-104](), [demucs/wav.py:187-254](), [docs/training.md:40-43]()

## Data Augmentation with RepitchedWrapper

Demucs provides data augmentation through the `RepitchedWrapper` class, which applies random pitch and tempo changes to the audio.

### RepitchedWrapper Configuration

| Parameter    | Description                                        | Default Value |
|-------------|----------------------------------------------------|--------------|
| proba       | Probability of applying augmentation               | 0.2          |
| max_pitch   | Maximum pitch shift in semitones                   | 2            |
| max_tempo   | Maximum tempo change in percentage                 | 12           |
| tempo_std   | Standard deviation for tempo change distribution   | 5            |
| vocals      | Indices of vocal sources (for vocal-specific processing) | [3]      |
| same        | Whether to apply the same transformation to all sources | True      |

The implementation uses `soundstretch` as an external tool for high-quality pitch and tempo modification.

Sources: [demucs/repitch.py:18-86]()

## Automix Dataset for Fine-tuning

For the MDX 2021 competition models, a special fine-tuning dataset is created using the `automix.py` script. This script remixes songs in a musically plausible way, ensuring that BPM, first beat, and pitches are aligned.

To create the automix dataset:

1. Set the `MUSDB_PATH` in `tools/automix.py` to point to your MusDB HQ dataset
2. Set the `OUTPATH` to where you want to save the generated dataset
3. Run the script: `export NUMBA_NUM_THREADS=1; python3 -m tools.automix`
4. Update the configuration in `conf/dset/auto_mus.yaml` to point to your generated dataset

Note that the automix script will show many errors during execution, which is normal. These errors indicate when stems don't match due to BPM or musical scale differences.

Sources: [docs/training.md:17-38]()

## Configuring Dataset Parameters

Dataset parameters can be configured in the YAML configuration files or by passing command-line arguments. The main parameters include:

| Parameter   | Description                                  |
|------------|----------------------------------------------|
| dset.musdb | Path to the MusDB HQ dataset                 |
| dset.wav   | Path to a custom WAV dataset                 |
| segment    | Length of audio segments in seconds          |
| shift      | Stride between segments in seconds           |
| samplerate | Target sample rate for the audio             |
| channels   | Target number of channels                    |
| normalize  | Whether to normalize the audio               |
| sources    | List of source names to extract              |

Example configuration in Hydra:

```yaml
dset:
  musdb: /path/to/musdb_hq
  wav: /path/to/custom_dataset
segment: 10
shift: 5
samplerate: 44100
channels: 2
normalize: true
sources: ["drums", "bass", "vocals", "other"]
```

Sources: [demucs/wav.py:187-213](), [docs/training.md:13-16](), [docs/training.md:83-115]()

## Complete Dataset Preparation Workflow

The following diagram illustrates the complete workflow for dataset preparation in Demucs:

```mermaid
graph TD
    subgraph "Dataset Preparation"
        A["Dataset Path<br>(MusDB HQ or Custom WAV)"] --> B["build_metadata()"]
        B -->|"First-time scan"| C["Metadata JSON File"]
        
        C --> D["Wavset Creation"]
        D --> E{"Apply<br>Augmentation?"}
        
        E -->|"Yes"| F["RepitchedWrapper"]
        E -->|"No"| G["Final Dataset"]
        F --> G
        
        G --> H["DataLoader"]
        H --> I["Training Loop"]
    end
    
    subgraph "Metadata Generation"
        B1["_track_metadata()"] -->|"For each track"| B2["Extract length<br>and statistics"]
        B2 --> B3["Create mixture.wav<br>if missing"]
        B3 --> B4["Calculate normalization<br>statistics"]
    end
```

Sources: [demucs/wav.py:78-104](), [demucs/wav.py:187-254](), [demucs/repitch.py:18-56]()

## Dataset Usage in the Training Loop

Once the dataset is prepared, it's used in the training loop through PyTorch's DataLoader. The key methods involved are:

1. `get_wav_datasets()` or `get_musdb_wav_datasets()` to create the dataset instances
2. Optional wrapping with `RepitchedWrapper` for augmentation
3. Creation of DataLoader with appropriate batch size and other parameters

The dataset preparation is tightly integrated with the configuration management system using Hydra, which allows for flexible experiment configuration.

Sources: [demucs/wav.py:187-254](), [docs/training.md:45-115]()

## Working with Custom Datasets

To use your own dataset for training Demucs:

1. Organize your data following the directory structure described above
2. Update the configuration to point to your dataset path
3. Make sure each track has the same set of sources (e.g., drums, bass, vocals, other)
4. Ensure all audio files for a track have the same length and sample rate

For fine-tuning existing models, you can also use the automix approach or directly use your own multi-track data.

```mermaid
flowchart TD
    A["Prepare Audio Files<br>with stems per track"] --> B["Organize in train/valid<br>structure"]
    B --> C["Update config file<br>with dataset path"]
    C --> D["Run training<br>with dora run command"]
    
    E["Optional:<br>Clear metadata cache"] --> D
    F["Optional:<br>Fine-tune existing model"] -->|"continue_from=MODEL_SIG"| D
```

Sources: [docs/training.md:17-38](), [docs/training.md:117-128](), [demucs/wav.py:107-184]()

---

# Page: Configuration and Experimentation

# Configuration and Experimentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conf/config.yaml](conf/config.yaml)
- [conf/dset/sdx23_bleeding.yaml](conf/dset/sdx23_bleeding.yaml)
- [conf/dset/sdx23_labelnoise.yaml](conf/dset/sdx23_labelnoise.yaml)
- [demucs/grids/sdx23.py](demucs/grids/sdx23.py)
- [docs/sdx23.md](docs/sdx23.md)

</details>



This page documents the configuration system and experimentation framework used in Demucs. It covers how to configure the system for training, how to set up and run experiments, and how to track results. For information about dataset preparation, see [Dataset Preparation](#7.1). For details on model architectures, see [Model Architecture](#5).

## 1. Configuration System Overview

Demucs uses the Hydra configuration framework combined with the Dora experimentation toolkit to manage configurations and track experiments.

```mermaid
flowchart TD
    A["Configuration Files"]
    B["Hydra Framework"]
    C["Dora Experiment Tracking"]
    D["Training System"]
    E["Results & Models"]
    
    A -->|"Loaded by"| B
    B -->|"Processes config"| D
    C -->|"Tracks experiments"| D
    D -->|"Produces"| E
    C -->|"Records"| E

    subgraph "Configuration Sources"
        A1["Base config (config.yaml)"]
        A2["Dataset configs (dset/*.yaml)"]
        A3["Model variants (variant/*.yaml)"]
        A4["Command-line overrides"]
        
        A1 --- A2
        A2 --- A3
        A3 --- A4
    end
    
    A1 --> A
    A2 --> A
    A3 --> A
    A4 --> A
```

Sources:
- [conf/config.yaml]()
- [docs/sdx23.md]()

### 1.1 Hydra Configuration Framework

Hydra manages configurations through a hierarchical YAML structure, allowing for composable configuration with inheritance and overrides.

Key features:
- Default configurations defined in `conf/config.yaml`
- Modular configuration through config groups (dset, variant, etc.)
- Command-line overrides for easy experimentation
- Configuration composition for complex experiment setups

Sources:
- [conf/config.yaml:1-7]()

### 1.2 Dora Experiment Tracking

Dora is a lightweight experiment tracking tool integrated with Hydra, providing:
- Unique signatures for each experiment run
- Result tracking and organization
- Grid search capabilities for hyperparameter optimization
- Job management (including SLURM integration)

Configuration parameters for Dora are specified in the config:

```
dora:
  dir: outputs
  exclude: ["misc.*", "slurm.*", 'test.reval', 'flag', 'dset.backend']
```

Sources:
- [conf/config.yaml:290-292]()
- [demucs/grids/sdx23.py:7-9]()

## 2. Configuration File Structure

The main configuration file is organized into logical sections that control different aspects of the Demucs system.

```mermaid
classDiagram
    class ConfigYAML {
        defaults
        dset
        test
        epochs
        batch_size
        optim
        augment
        model
        model_architectures
        svd
        quant
        dora
        slurm
        hydra
    }
    
    class ModelArchitectures {
        demucs
        hdemucs
        torch_hdemucs
        htdemucs
    }
    
    class DatasetConfig {
        musdb
        wav
        segment
        samplerate
        channels
        sources
    }
    
    class OptimConfig {
        lr
        loss
        optim
        weight_decay
    }
    
    class AugmentConfig {
        repitch
        remix
        scale
        flip
    }
    
    ConfigYAML --> ModelArchitectures
    ConfigYAML --> DatasetConfig
    ConfigYAML --> OptimConfig
    ConfigYAML --> AugmentConfig
```

Sources:
- [conf/config.yaml]()

### 2.1 Dataset Configuration

Dataset configuration controls the data sources and preprocessing for training:

| Parameter | Description | Example |
|-----------|-------------|---------|
| `musdb` | Path to MusDB dataset | `/checkpoint/defossez/datasets/musdbhq` |
| `use_musdb` | Whether to use MusDB for training | `true` |
| `wav` | Path to custom WAV dataset | |
| `segment` | Audio segment length (in seconds) | `11` |
| `samplerate` | Audio sample rate | `44100` |
| `channels` | Number of audio channels | `2` |
| `sources` | Source tracks to separate | `['drums', 'bass', 'other', 'vocals']` |

Sources:
- [conf/config.yaml:10-26]()
- [conf/dset/sdx23_bleeding.yaml]()
- [conf/dset/sdx23_labelnoise.yaml]()

### 2.2 Model Architecture Configuration

Each model architecture has its own configuration section with parameters specific to that architecture:

1. **Base Demucs** (`demucs`):
   - Core parameters: channels, depth, kernel_size
   - Activation functions: gelu, glu
   - Normalization: norm_groups, norm_starts
   - Convolutions: context, stride, dconv parameters

2. **Hybrid Demucs** (`hdemucs`):
   - Time-frequency domain parameters: nfft, hybrid
   - Frequency branch parameters: multi_freqs, freq_emb
   - Additional parameters compared to base model

3. **Hybrid Transformer Demucs** (`htdemucs`):
   - Transformer parameters: t_layers, t_heads, t_dropout
   - Positional embedding: t_emb, t_max_positions
   - Attention mechanisms: t_sparse_self_attn, t_sparse_cross_attn

Sources:
- [conf/config.yaml:95-271]()

### 2.3 Training Parameters

Training parameters control the optimization process:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `epochs` | Number of training epochs | `360` |
| `batch_size` | Batch size for training | `64` |
| `optim.lr` | Learning rate | `3e-4` |
| `optim.loss` | Loss function (l1 or mse) | `l1` |
| `optim.optim` | Optimizer type | `adam` |
| `optim.weight_decay` | Weight decay for regularization | `0` |
| `seed` | Random seed for reproducibility | `42` |

Sources:
- [conf/config.yaml:40-51]()
- [conf/config.yaml:53-58]()

### 2.4 Augmentation Configuration

Data augmentation strategies to improve model generalization:

| Augmentation | Description | Parameters |
|--------------|-------------|------------|
| `repitch` | Adjust tempo/pitch | `proba: 0.2, max_tempo: 12` |
| `remix` | Remix sources | `proba: 1, group_size: 4` |
| `scale` | Scale audio amplitude | `proba: 1, min: 0.25, max: 1.25` |
| `flip` | Flip channels | `true` |

Sources:
- [conf/config.yaml:60-72]()

## 3. Running Experiments

### 3.1 Basic Experiment Setup

To run a basic experiment with the default configuration:

```
python -m demucs.train
```

To override specific configuration values:

```
python -m demucs.train dset=musdb44 model=htdemucs batch_size=32
```

Sources:
- [docs/sdx23.md:37-42]()

### 3.2 Experiment Grids with Dora

Dora allows setting up experiment grids to run multiple configurations:

```mermaid
flowchart TD
    A["Define Explorer"]
    B["Configure Grid Parameters"]
    C["Execute Grid"]
    D["Analyze Results"]
    
    A --> B
    B --> C
    C --> D
    
    subgraph "Grid Definition"
        B1["Set Compute Resources"]
        B2["Define Parameter Variants"]
        B3["Set Job Array"]
        
        B1 --> B2
        B2 --> B3
    end
    
    B1 --> B
    B2 --> B
    B3 --> B
```

Example grid definition:

```python
@MyExplorer
def explorer(launcher: Launcher):
    # Set compute resources
    launcher.slurm_(gpus=8, time=3*24*60, partition="partition_name")
    
    # Set common parameters
    launcher.bind_({"dset.use_musdb": False})
    
    # Define parameter variations
    with launcher.job_array():
        launcher(dset='sdx23_bleeding')
        launcher(dset='sdx23_labelnoise')
```

To run an experiment grid:

```
dora grid gridname
```

To run a specific configuration:

```
dora run -f SIGNATURE -d
```

Sources:
- [demucs/grids/sdx23.py]()
- [docs/sdx23.md:37-42]()

### 3.3 Configuration Overrides

There are several ways to override default configurations:

1. **Command-line overrides**:
   ```
   python -m demucs.train dset.segment=8 optim.lr=1e-4
   ```

2. **Configuration files**:
   Create a custom configuration file in `conf/dset/` or other appropriate directory.

3. **Dora run parameters**:
   ```
   dora run -f SIG -d +dset.segment=8 +optim.lr=1e-4
   ```

Sources:
- [docs/sdx23.md:37-42]()
- [conf/dset/sdx23_bleeding.yaml]()
- [conf/dset/sdx23_labelnoise.yaml]()

## 4. Advanced Configuration

### 4.1 SLURM Integration

For cluster environments, Demucs includes SLURM configuration:

```
slurm:
  time: 4320
  constraint: volta32gb
  setup: ['module load cudnn/v8.4.1.50-cuda.11.6 NCCL/2.11.4-6-cuda.11.6 cuda/11.6']
```

This allows running experiments on HPC clusters using SLURM job scheduling.

Sources:
- [conf/config.yaml:294-297]()
- [demucs/grids/sdx23.py:13-14]()

### 4.2 Continuing from Pretrained Models

Demucs supports continuing training from pretrained models:

| Parameter | Description |
|-----------|-------------|
| `continue_from` | Dora signature of a previous experiment |
| `continue_pretrained` | Signature of a pretrained model |
| `pretrained_repo` | Repository for pretrained model |
| `continue_best` | Whether to continue from best checkpoint | 
| `continue_opt` | Whether to continue optimizer state |

Sources:
- [conf/config.yaml:74-78]()

### 4.3 Testing and Evaluation Configuration

Test and evaluation parameters control how models are evaluated:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `test.save` | Save test outputs | `False` |
| `test.best` | Use best model for testing | `True` |
| `test.workers` | Number of test workers | `2` |
| `test.shifts` | Number of shifts for test-time augmentation | `1` |
| `test.overlap` | Overlap ratio for test segments | `0.25` |
| `test.sdr` | Calculate SDR metrics | `true` |
| `test.metric` | Metric for model selection | `'loss'` |

Sources:
- [conf/config.yaml:28-38]()

## 5. Practical Examples

### 5.1 SDX23 Challenge Configuration

The SDX23 challenge provides a practical example of configuring Demucs for specific tasks:

1. **Dataset configuration**:
   ```yaml
   dset:
     wav: /path/to/dataset
     use_musdb: false
     samplerate: 44100
     channels: 2
     backend: soundfile
   epochs: 320
   ```

2. **Experiment grid**:
   ```python
   @MyExplorer
   def explorer(launcher: Launcher):
       launcher.slurm_(gpus=8, time=3 * 24 * 60, partition="partition_name")
       launcher.bind_({"dset.use_musdb": False})
       
       with launcher.job_array():
           launcher(dset='sdx23_bleeding')
           launcher(dset='sdx23_labelnoise')
   ```

3. **Running the experiments**:
   ```
   dora grid sdx23 --init --dry_run
   dora run -f SIGNATURE -d
   ```

Sources:
- [conf/dset/sdx23_bleeding.yaml]()
- [conf/dset/sdx23_labelnoise.yaml]()
- [demucs/grids/sdx23.py]()
- [docs/sdx23.md:37-42]()

### 5.2 Model Export and Submission

After training, models can be exported for submission or deployment:

```
python -m tools.export SIGNATURE
```

This exports the trained model to the `release_models` folder.

Sources:
- [docs/sdx23.md:49-55]()

## 6. Configuration Best Practices

1. **Organize related parameters** in your own configuration files
2. **Use Dora for experiment tracking** to maintain a history of experimental results
3. **Override only necessary parameters** rather than creating entirely new configurations
4. **Use grid search** for systematic hyperparameter optimization
5. **Version control configurations** alongside code to ensure reproducibility
6. **Document experiment signatures** to track which configurations produced which results

Sources:
- [conf/config.yaml]()
- [docs/sdx23.md]()

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/linter.yml](.github/workflows/linter.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [docs/linux.md](docs/linux.md)

</details>



This document provides information about the development workflow and testing infrastructure for the Demucs project. It is intended for developers who want to contribute to the codebase or modify it for their own purposes. For information about using Demucs for audio separation, see [Command-Line Interface](#3) or [Python API](#4).

## Development Setup

### Prerequisites

Before starting development on Demucs, you need:

1. Python 3.8 or later
2. FFmpeg (required for audio processing)
3. Git

### Setting up a Development Environment

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Install Dependencies"]
    B --> C["Set Up Development Environment"]
    C --> D["Run Tests"]
    
    B1["pip install -r requirements.txt"] --> B
    B2["pip install '.[dev]'"] --> B
    
    C1["make linter"] --> C
    
    D1["make tests"] --> D
```

1. Clone the repository:
   ```
   git clone https://github.com/facebookresearch/demucs.git
   cd demucs
   ```

2. Install dependencies:
   ```
   pip install -r requirements.txt
   pip install '.[dev]'  # Development dependencies
   ```

3. Verify your setup by running the linter and tests:
   ```
   make linter
   make tests
   ```

Sources: [.github/workflows/linter.yml:25-30](), [Makefile:1-8]()

## Code Quality Tools

Demucs uses several tools to maintain code quality:

### Linting and Type Checking

```mermaid
flowchart LR
    A["Source Code"] --> B["Flake8"]
    A --> C["MyPy"]
    B --> D["Code Quality Report"]
    C --> D
```

The project uses:
- **Flake8**: For style checking and identifying programming errors
- **MyPy**: For static type checking

Run both tools with:
```
make linter
```

Sources: [Makefile:3-5](), [.github/workflows/linter.yml:33-36]()

## Testing Infrastructure

### Testing Components

```mermaid
graph TD
    subgraph "Testing Infrastructure"
        A["make tests"]
        B["make test_train"]
        C["make test_eval"]
        
        A --> B
        A --> C
    end
    
    subgraph "Training Tests"
        B --> D["Training Pipeline Tests"]
        D --> D1["Model Creation"]
        D --> D2["Dataset Loading"]
        D --> D3["Training Loop"]
    end
    
    subgraph "Evaluation Tests"
        C --> E1["Basic Separation"]
        C --> E2["Two-stem Mode"]
        C --> E3["Different Output Formats"]
        C --> E4["Segmented Processing"]
        C --> E5["API Usage"]
        C --> E6["Model Listing"]
    end
```

The testing infrastructure consists of two primary components:

1. **Training Tests** (`make test_train`):
   - Tests the model training pipeline
   - Uses a small test MUSDB dataset
   - Tests with simplified model parameters
   - Verifies data loading, training loop, and model creation

2. **Evaluation Tests** (`make test_eval`):
   - Tests the separation functionality
   - Verifies different modes of operation:
     - Basic separation
     - Two-stem mode (vocals/accompaniment)
     - Different output formats (MP3, FLAC)
     - Bit depth options (int24)
     - Clip mode options
     - Segmented processing
     - Python API functionality
     - Model listing

Sources: [Makefile:7-23]()

### Running Tests Locally

To run specific test components:

```bash
# Run all tests
make tests

# Run only training tests
make test_train

# Run only evaluation tests
make test_eval
```

The test audio file (`test.mp3`) is included in the repository for evaluation tests.

Sources: [Makefile:15-23]()

## Continuous Integration

```mermaid
flowchart TD
    A["Git Push/PR"] --> B["GitHub Actions"]
    
    subgraph "CI Workflows"
        B --> C["Linter Workflow"]
        B --> D["Tests Workflow"]
        
        C --> C1["Set Up Python 3.8"]
        C1 --> C2["Install Dependencies"]
        C2 --> C3["Run make linter"]
        
        D --> D1["Set Up Python 3.8"]
        D1 --> D2["Install Dependencies + FFmpeg"]
        D2 --> D3["Run make test_eval"]
    end
    
    C3 --> E["CI Results"]
    D3 --> E
```

Demucs uses GitHub Actions for continuous integration with two primary workflows:

1. **Linter Workflow**:
   - Triggered on pushes to main and pull requests
   - Runs `make linter` to verify code quality
   - Uses Python 3.8 on Ubuntu

2. **Tests Workflow**:
   - Triggered on pushes to main and pull requests
   - Runs `make test_eval` to verify separation functionality
   - Uses Python 3.8 on Ubuntu with FFmpeg installed

The CI system caches the Python environment to speed up workflow execution.

Sources: [.github/workflows/tests.yml:1-36](), [.github/workflows/linter.yml:1-36]()

## Project Structure for Testing

```mermaid
graph LR
    subgraph "Test Files & Directories"
        A["tests/musdb"] --> B["Test Dataset"]
        C["test.mp3"] --> D["Test Audio File"]
        E["Makefile"] --> F["Test Targets"]
        G[".github/workflows"] --> H["CI Configuration"]
    end
    
    subgraph "Test Output Directories"
        I["separated/"] --> J["Separation Results"]
        K["tests/"] --> L["Generated Test Data"]
    end
```

The repository includes:

- **Test Dataset**: Generated in `tests/musdb` (downloaded during `make test_train`)
- **Test Audio**: `test.mp3` for separation tests
- **Test Outputs**: Stored in `separated/` (gitignored)
- **CI Configuration**: Stored in `.github/workflows/`

Sources: [Makefile:25-28](), [.gitignore:1-18]()

## Debugging Tips

### Common Issues

| Issue | Possible Solution |
|-------|-------------------|
| Missing FFmpeg | Install via system package manager (`apt-get install ffmpeg`) or conda (`conda install ffmpeg -c conda-forge`) |
| Failed linter | Run `make linter` locally to identify and fix issues |
| Test dataset errors | Make sure `tests/musdb` is properly created with `make tests/musdb` |
| Segmentation issues | Test with smaller segments using `--segment` flag |

### Testing with Different Options

To test specific functionality, you can use the commands from the `test_eval` target:

```bash
# Test basic separation
python3 -m demucs -n demucs_unittest test.mp3

# Test two-stem mode
python3 -m demucs -n demucs_unittest --two-stems=vocals test.mp3

# Test different output formats
python3 -m demucs -n demucs_unittest --mp3 test.mp3
python3 -m demucs -n demucs_unittest --flac --int24 test.mp3

# Test API functionality
python3 -m demucs.api -n demucs_unittest --segment 8 test.mp3
```

Sources: [Makefile:15-23](), [docs/linux.md:1-28]()

## Code Structure for Development and Testing

```mermaid
classDiagram
    class Main {
        __main__.py
        Entry point for CLI
    }
    
    class API {
        api.py
        Python API entry point
    }
    
    class TestWorkflow {
        Makefile
        Test targets
        GitHub workflows
    }
    
    class TestData {
        test.mp3
        tests/musdb/
    }
    
    TestWorkflow --> Main: Tests
    TestWorkflow --> API: Tests
    TestWorkflow ..> TestData: Uses
```

The testing infrastructure interacts with the main components of Demucs:

1. **CLI Entry Point**: `demucs/__main__.py` - Tested with various arguments
2. **Python API**: `demucs/api.py` - Tested for programmatic usage
3. **Test Workflow**: Defined in `Makefile` and GitHub workflow files
4. **Test Data**: Includes test audio and a small MUSDB dataset

Sources: [Makefile:15-23](), [.github/workflows/tests.yml:1-36]()

## Contributing Guidelines

When contributing to Demucs, follow these steps:

1. Set up your development environment as described above
2. Make your changes
3. Run linter checks with `make linter`
4. Run tests with `make tests` or the appropriate test target
5. Ensure CI checks pass before submitting a pull request

For significant changes, consider:
- Adding new test cases
- Updating documentation
- Following the existing code style

Sources: [.github/workflows/linter.yml:1-36](), [.github/workflows/tests.yml:1-36]()

---

# Page: Version History and Release Notes

# Version History and Release Notes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demucs/__init__.py](demucs/__init__.py)
- [docs/release.md](docs/release.md)

</details>



This page documents the evolution of Demucs through its major and minor releases, highlighting significant features, improvements, and breaking changes in each version. For information about installation instructions, see [Installation](#2), and for model architecture details, see [Model Architecture](#5).

## Version Timeline Overview

Demucs has evolved through several major versions, each introducing significant improvements to separation quality, model architecture, and usability features.

```mermaid
timeline
    title "Demucs Version Evolution"
    section Major Versions
        April 2021 : "v2.0.0" : "Major rewrite with new augmentations"
        November 2021 : "v3.0.1" : "Hybrid domain separation"
        December 2022 : "v4.0.0" : "Hybrid Transformer architecture"
    section Current
        September 2023 : "v4.0.1" : "Memory optimization, FLAC support"
        Present : "v4.1.0a2" : "API improvements, additional separation methods"
```

Sources: [docs/release.md:34-93](). [demucs/__init__.py:7]()

## Major Versions and Architectural Evolution

Demucs has undergone significant architectural changes across its major versions, with each iteration improving separation quality and introducing new capabilities.

```mermaid
graph TD
    subgraph "Version 2.x"
        v2["Demucs v2.0.0 (April 2021)"]
        aug["New augmentations:<br>- Random scaling<br>- Pitch & tempo augmentation"]
        quant["Quantized models (DiffQ)<br>Model size: 150MB"]
        v2 --- aug
        v2 --- quant
        v2 --- overlap["Overlap mode for separation<br>(25% overlap)"]
    end
    
    subgraph "Version 3.x"
        v3["Demucs v3.0.1 (November 2021)"]
        hybrid["Hybrid Domain Separation<br>(time & frequency domain)"]
        v3 --- hybrid
        v3 --- memory["Memory usage improvements"]
    end
    
    subgraph "Version 4.x"
        v4["Demucs v4.0.0 (December 2022)"]
        transformer["Hybrid Transformer architecture<br>(HTDemucs)"]
        v4 --- transformer
        v4 --- sixstem["Six-source separation model<br>(htdemucs_6s)"]
        v4 --- torch["Torchaudio implementation support"]
    end
    
    v2 --> v3
    v3 --> v4
```

Sources: [docs/release.md:34-41](), [docs/release.md:72-76](), [docs/release.md:91-112]()

## Feature Evolution by Version

The following table summarizes key features introduced in each significant version:

| Version | Release Date | Key Features | Python Requirements |
|---------|--------------|--------------|---------------------|
| v4.1.0a2 | Current | API improvements, Additional separation methods | Python 3.8+ |
| v4.0.1 | Sept 2023 | FLAC output support, Memory optimizations, CPU/MPS device improvements | Python 3.8+ |
| v4.0.0 | Dec 2022 | Hybrid Transformer model, 6-source separation model, Torchaudio implementation | Python 3.8+ |
| v3.0.6 | Nov 2022 | Customizable output path | Python 3.7+ |
| v3.0.5 | Aug 2022 | Customizable segment length | Python 3.7+ |
| v3.0.4 | Feb 2022 | Two-stem separation mode, Output format options | Python 3.7+ |
| v3.0.3 | Dec 2021 | Improved memory usage, Multithreaded CPU evaluation | Python 3.7+ |
| v3.0.1 | Nov 2021 | Hybrid domain separation | Python 3.7+ |
| v2.0.2 | May 2021 | FFmpeg priority for audio processing | Python 3.7+ |
| v2.0.1 | May 2021 | MusDB HQ support, Custom WAV dataset support | Python 3.7+ |
| v2.0.0 | Apr 2021 | On-the-fly resampling, Audio augmentations, Quantized models | Python 3.7+ |

Sources: [docs/release.md:3-112](), [demucs/__init__.py:7]()

## Detailed Version History

### Version 4.x Series: Transformer-based Models

#### v4.1.0a2 (Current Development)

The current development version introduces:

- Addition of `api.py` for easier integration with other programs
- New `--other-method` option with three approaches for handling non-targeted stems:
  - `add`: Sum up all other stems
  - `minus`: Subtract specific stem from original track
  - `none`: Discard other stems
- Support for `HTDemucs` type in the `AnyModel` type alias

Sources: [docs/release.md:3-15](), [demucs/__init__.py:7]()

#### v4.0.1 (September 8, 2023)

This release dropped Python 3.7 support and introduced:

- Support for `segment` parameter in HTDemucs models
- FLAC (Free Lossless Audio Codec) output format
- MPS device optimization (uses CPU for complex numbers, GPU for other computations)
- Memory usage optimizations
- Customizable MP3 preset settings
- Made the `diffq` dependency optional

Sources: [docs/release.md:17-32]()

#### v4.0.0 (December 7, 2022)

Major release introducing the transformer-based architecture:

- Hybrid Transformer Demucs model (HTDemucs)
- Support for Torchaudio implementation of HDemucs
- Experimental 6-source model (`htdemucs_6s`) that separates:
  - drums
  - bass
  - other
  - vocals
  - piano
  - guitar

Sources: [docs/release.md:34-41]()

### Version 3.x Series: Hybrid Domain Separation

```mermaid
graph LR
    subgraph "v3.x Component Evolution"
        input["Input Audio"]
        
        subgraph "v3.0.1: Hybrid Domain Architecture"
            time["Time Domain Branch"]
            freq["Frequency Domain Branch"]
            hybrid["Hybrid Combination"]
        end
        
        subgraph "v3.0.3-v3.0.6: Usability Improvements"
            mem["Memory Optimization"]
            mt["Multi-threaded CPU"]
            segment["Custom Segment Length"]
            output["Custom Output Paths"]
        end
        
        subgraph "v3.0.4: Output Options"
            two["Two-stem Mode"]
            fmt["Output Format Options:<br>- float32<br>- int24<br>- clip-mode"]
        end
        
        input --> time
        input --> freq
        time --> hybrid
        freq --> hybrid
        hybrid --> mem
        mem --> segment
        segment --> output
        hybrid --> two
        two --> fmt
    end
```

Sources: [docs/release.md:42-76]()

#### v3.0.6 (November 16, 2022)
- Added option to customize output path of stems
- Fixed bug in pad1d causing occasional failures

#### v3.0.5 (August 17, 2022)
- Added `--segment` flag to customize segment length and reduce memory usage
- Fixed reflect padding bug on small inputs
- Compatibility with PyTorch 1.12

#### v3.0.4 (February 24, 2022)
- Added option to split into two stems (e.g., vocals vs. non-vocals)
- Added `--float32`, `--int24`, and `--clip-mode` options for output customization

#### v3.0.3 (December 2, 2021)
- Fixed bug in weights used for different sources
- Drastically improved memory usage on GPU for long files
- Added multithreaded evaluation on CPU (`-j` option)

#### v3.0.1 (November 12, 2021)
- Released Demucs v3 with hybrid domain separation
- Dropped support for Conv-Tasnet and non-HQ MusDB dataset training

Sources: [docs/release.md:42-76]()

### Version 2.x Series: Foundational Improvements

```mermaid
graph TD
    subgraph "v2.x Feature Evolution"
        v2["Demucs v2.0.0"]
        
        audio["Audio Processing"]
        model["Model Improvements"]
        train["Training Enhancements"]
        dist["Distribution Improvements"]
        
        v2 --> audio
        v2 --> model
        v2 --> train
        v2 --> dist
        
        audio --> resample["On-the-fly Resampling (2x)"]
        audio --> overlap["25% Overlap Mode"]
        audio --> ffmpeg["FFmpeg Priority"]
        
        model --> channels["Reduced Channels: 100→64"]
        model --> size["Smaller Model: 2.4GB→1GB"]
        model --> quant["Quantized Model: 150MB (DiffQ)"]
        
        train --> scale["Random Source Scaling"]
        train --> pitch["Pitch & Tempo Augmentation"]
        train --> hq["MusDB HQ Support"]
        train --> wav["Custom WAV Dataset Support"]
        
        dist --> hub["TorchHub Integration"]
        dist --> pypi["PyPI Packaging"]
    end
```

Sources: [docs/release.md:77-112]()

#### v2.0.2 (May 26, 2021)
- Fixed issues in Tasnet
- Prioritized FFmpeg over torchaudio to avoid small shifts in MP3 data

#### v2.0.1 (May 11, 2021)
- Added MusDB HQ support
- Added custom WAV dataset support
- Fixed padding issues with MP3 files and torchaudio reading
- Updated pre-trained Demucs model

#### v2.0.0 (April 28, 2021)
Major release with many breaking changes:
- On-the-fly resampling by a factor of 2 (improved SDR by ~0.3 points)
- Random scaling of each source (from Uhlich et al. 2017)
- Random pitch and tempo augmentation (from Cohen-Hadria et al. 2019)
- Reduced model size from 2.4GB to 1GB (64 channels instead of 100)
- Improved SDR from 5.6 to 6.3 when trained only on MusDB
- Added quantized model using DiffQ (150MB size)
- Added TorchHub interface for pre-trained models
- Added overlap mode for separation (25% overlap) to limit inconsistencies at frame boundaries

Sources: [docs/release.md:77-112]()

## Breaking Changes and Compatibility Notes

```mermaid
graph TD
    subgraph "Breaking Changes Timeline"
        py37["Python 3.7 Support"]
        convt["Conv-Tasnet Support"]
        musdb["Non-HQ MusDB Support"]
        
        py37 --- drop37["Dropped in v4.0.1 (Sept 2023)"]
        convt --- dropconv["Dropped in v3.0.1 (Nov 2021)"]
        musdb --- dropmusdb["Dropped in v3.0.1 (Nov 2021)"]
        
        major["Major API Changes"]
        major --- v2["v2.0.0: Complete rewrite"]
        
        dep["Dependencies"]
        dep --- torch["PyTorch 1.12+ (v3.0.5)"]
        dep --- diffq["diffq became optional (v4.0.1)"]
    end
```

Sources: [docs/release.md:17-19](), [docs/release.md:72-76](), [docs/release.md:91-94]()

### Key Compatibility Notes:

1. **Python Version Requirements**:
   - v4.0.1 and later: Python 3.8+
   - v3.0.1 - v4.0.0: Python 3.7+

2. **Dropped Features**:
   - v3.0.1: Dropped Conv-Tasnet support
   - v3.0.1: Dropped training on non-HQ MusDB dataset

3. **Major Rewrites**:
   - v2.0.0: Complete rewrite with breaking changes requiring fresh installation

4. **Dependencies**:
   - v4.0.1: Made diffq optional (with error message if needed but not installed)
   - v3.0.5: Compatible with PyTorch 1.12+

Sources: [docs/release.md:17-19](), [docs/release.md:72-76](), [docs/release.md:91-94]()

## Model Capability Evolution

The following table shows how model capabilities have evolved across versions:

| Version | Model Architecture | Sources | Model Size | SDR Performance | Key Features |
|---------|-------------------|---------|------------|-----------------|--------------|
| v4.0.0+ | HTDemucs (Hybrid Transformer) | 4 or 6 | Not specified | Not specified | Transformer architecture, 6-source option |
| v3.0.1+ | HDemucs (Hybrid Domain) | 4 | Not specified | Not specified | Time + frequency domain processing |
| v2.0.0+ | Demucs (Improved) | 4 | 1GB (64 channels) | 6.3 SDR | Advanced augmentations |
| v2.0.0+ | Demucs (Quantized) | 4 | 150MB | Similar to full model | DiffQ quantization |
| Pre-v2.0.0 | Demucs (Original) | 4 | 2.4GB (100 channels) | 5.6 SDR | Time domain processing only |

Sources: [docs/release.md:34-41](), [docs/release.md:72-76](), [docs/release.md:91-112]()

## Feature Availability by Version

This table highlights when specific features became available:

| Feature | Introduced In | Notes |
|---------|---------------|-------|
| Python API | v4.1.0a1 | Dedicated API for integration with other programs |
| Six-source separation | v4.0.0 | Added piano and guitar as separate sources |
| FLAC output | v4.0.1 | Added lossless compression option |
| Customizable output path | v3.0.6 | Control over where stems are saved |
| Customizable segment length | v3.0.5 | Memory usage control via `--segment` flag |
| Two-stem mode | v3.0.4 | Extract one source vs. everything else |
| Multi-threaded CPU processing | v3.0.3 | Added with `-j` option |
| Hybrid domain separation | v3.0.1 | Combined time and frequency domain processing |
| Custom WAV dataset support | v2.0.1 | Train on custom datasets |
| Quantized models | v2.0.0 | 150MB model size using DiffQ |
| TorchHub integration | v2.0.0 | Simplified model loading |
| Overlap mode | v2.0.0 | 25% overlap to reduce boundary artifacts |

Sources: [docs/release.md:3-112]()