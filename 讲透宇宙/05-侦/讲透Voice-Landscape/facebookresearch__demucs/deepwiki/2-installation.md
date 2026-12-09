<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/demucs · page 2 Installation · fetched 2026-12-09 -->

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

