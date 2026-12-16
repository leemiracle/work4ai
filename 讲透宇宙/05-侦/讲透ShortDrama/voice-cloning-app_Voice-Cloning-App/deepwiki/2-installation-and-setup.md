<!-- source: DeepWiki mcp.deepwiki.com · repo voice-cloning-app/Voice-Cloning-App · page 2 Installation and Setup · fetched 2026-11-12 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- application/static/main.css
- faqs.md
- install.md
- install.sh
- maintenance.md
- requirements-cpu.txt
- requirements.txt

</details>



This document provides comprehensive instructions for installing and setting up the Voice Cloning App on different platforms. It covers all installation methods, system requirements, and initial configuration steps to prepare the application for use. For information about using the application after installation, please refer to the [Building the dataset](#4), [Training](#5), and [Synthesis](#6) guides.

## System Requirements

Before installing the Voice Cloning App, ensure your system meets the following requirements:

- **Operating System**: Windows 10 or Ubuntu 20.04+ (other Linux distributions may work but are not officially supported)
- **Disk Space**: At least 5GB free space
- **For GPU acceleration** (highly recommended for training):
  - NVIDIA GPU with at least 4GB VRAM
  - NVIDIA drivers version 456.38 or higher
  - CUDA 11.x compatible hardware

> **Note**: The application can run without a GPU, but local training will not be available in CPU-only mode.

Sources: [README.md:22-26](), [install.md:28-32]()

## Installation Methods Overview

The Voice Cloning App can be installed in several ways, depending on your platform and needs. The following diagram illustrates the available installation methods:

```mermaid
flowchart TD
    A["Installation Methods"] --> B["Windows Installation"]
    A --> C["Linux Installation"]
    A --> D["Manual Installation"]
    A --> E["Docker Installation"]
    
    B --> B1["Pre-built Executable"]
    B --> B2["CPU-only Executable"]
    
    C --> C1["Installation Script"]
    C --> C2["Manual with requirements-cpu.txt"]
    
    D --> D1["Windows Setup"]
    D --> D2["Linux Setup"]
    
    D1 --> VS["Visual Studio Components"]
    D1 --> PY["Python 3.6"]
    D1 --> REQ["pip install requirements"]
    
    D2 --> PYL["Python 3.6"]
    D2 --> REQL["pip install requirements"]
    
    E --> DOCK["Docker build & run"]
```

Sources: [install.md:4-26](), [README.md:35-40]()

## Windows Installation

The simplest way to install the Voice Cloning App on Windows is by using the pre-built executable.

### Using the Pre-built Executable

1. Download the latest executable from the [Releases](https://github.com/BenAAndrew/Voice-Cloning-App/releases) page.
2. Run the downloaded executable file.
3. The application will automatically open in your browser at http://localhost:5000/

> **Note**: If you don't have an NVIDIA GPU or don't plan to train models locally, you can use the CPU-only version by downloading the executable marked with `cpuonly` from the Releases page.

Sources: [install.md:4-6](), [install.md:30-31]()

## Linux Installation

### Using the Installation Script

1. Clone the repository:
   ```bash
   git clone https://github.com/BenAAndrew/Voice-Cloning-App.git
   cd Voice-Cloning-App
   ```

2. Run the installation script:
   ```bash
   ./install.sh
   ```

3. Start the application:
   ```bash
   python3.6 main.py
   ```

This script performs the following actions:
- Checks if an NVIDIA driver is installed
- Installs Python 3.6 if not already present
- Installs ffmpeg and libsndfile1
- Installs all Python dependencies from requirements.txt

Sources: [install.md:7-10](), [install.sh:1-29]()

## Manual Installation

If the automated installation methods don't work for your system, you can manually install the application.

### Windows Manual Setup

1. Clone the repository:
   ```bash
   git clone https://github.com/BenAAndrew/Voice-Cloning-App.git
   cd Voice-Cloning-App
   ```

2. Install [Python 3.6](https://www.python.org/downloads/release/python-368/).

3. Install Visual Studio 2019 with the following components:
   - MSVC toolset C++ 2019 v142 (x86,x64) latest
   - Visual C++ 2019 Redistributable Update
   - Windows 10 SDK (10.0.17763.0)

4. Install the Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```

5. Start the application:
   ```bash
   python main.py
   ```

### Linux Manual Setup

1. Clone the repository:
   ```bash
   git clone https://github.com/BenAAndrew/Voice-Cloning-App.git
   cd Voice-Cloning-App
   ```

2. Install Python 3.6:
   ```bash
   sudo apt-get install -y software-properties-common
   sudo add-apt-repository -y ppa:deadsnakes/ppa
   sudo apt-get update
   sudo apt-get install -y python3.6 python3.6-distutils python3.6-dev
   ```

3. Install ffmpeg and libsndfile1:
   ```bash
   sudo apt-get install -y ffmpeg libsndfile1
   ```

4. Install the Python dependencies:
   ```bash
   pip3.6 install -r requirements.txt
   ```

5. Start the application:
   ```bash
   python3.6 main.py
   ```

Sources: [install.md:12-20](), [install.sh:9-16](), [install.sh:22-27]()

## Docker Installation

Installing with Docker is a good option for users who prefer containerized applications:

1. Clone the repository:
   ```bash
   git clone https://github.com/BenAAndrew/Voice-Cloning-App.git
   cd Voice-Cloning-App
   ```

2. Build the Docker image:
   ```bash
   docker build -t voice-cloning:latest .
   ```

3. Run the Docker container:
   ```bash
   docker run -d -p 5000:5000 voice-cloning
   ```

4. Access the application at http://localhost:5000/

Sources: [install.md:22-26]()

## CPU-Only Installation

If you don't have an NVIDIA GPU or don't intend to use local training, you can install the CPU-only version of the application.

> **Note**: The CPU-only version supports all features except local training.

### Windows CPU-Only Installation

Download and run the latest `cpuonly` executable from the [Releases](https://github.com/BenAAndrew/Voice-Cloning-App/releases) page.

### Linux CPU-Only Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/BenAAndrew/Voice-Cloning-App.git
   cd Voice-Cloning-App
   ```

2. Install Python 3.6 as described in the Manual Installation section.

3. Install the CPU-only Python dependencies:
   ```bash
   pip3.6 install -r requirements-cpu.txt
   ```

4. Start the application:
   ```bash
   python3.6 main.py
   ```

Sources: [install.md:28-37](), [requirements-cpu.txt:1-28]()

## Dependencies Overview

The Voice Cloning App relies on a number of Python packages. The key dependencies are:

```mermaid
flowchart TD
    A["Voice Cloning App"] --> B["PyTorch Framework"]
    A --> C["Audio Processing"]
    A --> D["Web Interface"]
    A --> E["Speech Processing"]
    A --> F["Data Visualization"]
    
    B --> B1["torch"]
    B --> B2["torchvision"]
    B --> B3["torchaudio"]
    
    C --> C1["pydub"]
    C --> C2["librosa"]
    C --> C3["soundfile"]
    C --> C4["webrtcvad"]
    
    D --> D1["Flask"]
    D --> D2["Flask-SocketIO"]
    
    E --> E1["deepspeech"]
    E --> E2["inflect"]
    E --> E3["Unidecode"]
    
    F --> F1["matplotlib"]
    F --> F2["tensorboard"]
```

The following table shows the most critical dependencies and their versions:

| Category | Package | Version | Purpose |
|----------|---------|---------|---------|
| Deep Learning | torch | 1.9.0+cu111 | PyTorch deep learning framework with CUDA 11.1 support |
| Audio Processing | pydub | 0.24.1 | Audio file manipulation |
| Audio Processing | librosa | 0.6.0 | Audio analysis library |
| Audio Processing | soundfile | 0.10.3.post1 | Reading/writing sound files |
| Web Interface | Flask | 1.1.2 | Web application framework |
| Web Interface | Flask-SocketIO | 5.0.1 | Real-time communication for Flask |
| Speech Processing | deepspeech | 0.9.3 | Mozilla's speech-to-text engine |
| Visualization | matplotlib | 3.2.2 | Creating static, animated, and interactive visualizations |
| Visualization | tensorboard | 2.10.0 | TensorFlow's visualization toolkit |

Sources: [requirements.txt:1-28](), [requirements-cpu.txt:1-28]()

## Installation Process Flow

The following diagram illustrates what happens during the installation process, regardless of the method chosen:

```mermaid
sequenceDiagram
    participant User
    participant Installer
    participant PythonEnv
    participant System
    participant Application
    
    User->>Installer: Start installation
    Installer->>System: Check system requirements
    
    alt GPU Version
        Installer->>System: Check NVIDIA drivers
        System-->>Installer: Driver status
    end
    
    Installer->>System: Install FFmpeg
    System-->>Installer: FFmpeg installed
    
    Installer->>PythonEnv: Install Python packages
    PythonEnv-->>Installer: Packages installed
    
    Installer->>Application: Configure application
    Application-->>Installer: Configuration complete
    
    Installer-->>User: Installation complete
    User->>Application: Start application
    Application-->>User: Open in web browser
```

Sources: [install.sh:1-29](), [install.md:1-37]()

## Post-Installation Verification

After installing the Voice Cloning App, you should verify that it's working correctly:

1. Run the application:
   ```bash
   # If installed via executable or Docker, the app should already be running
   # For manual installation:
   python main.py  # or python3.6 main.py on Linux
   ```

2. Open your web browser and go to http://localhost:5000/

3. You should see the Voice Cloning App interface, which consists of four main sections:
   - Dataset Creation
   - Training
   - Synthesis
   - Settings

If you plan to use GPU acceleration for training, you can verify that the system recognizes your GPU:

1. Navigate to the "Training" tab in the application.
2. If your GPU is properly recognized, you should see information about GPU availability and estimated batch size.

Sources: [install.md:2-2](), [maintenance.md:27-47]()

## Common Installation Issues and Troubleshooting

### CUDA Issues

If you get an error saying "CUDA is not available on my system" but you have an NVIDIA GPU:

1. Ensure your NVIDIA drivers are properly installed and up-to-date. You can check this by running `nvidia-smi` in a terminal or command prompt.
2. Make sure your CUDA version is 11+. This can also be checked with `nvidia-smi`.
3. If you manually installed PyTorch, you might have installed the CPU-only version. Uninstall and reinstall PyTorch with the CUDA version:
   ```bash
   pip uninstall torch torchvision torchaudio
   pip install torch==1.9.0+cu111 torchvision==0.10.0+cu111 torchaudio===0.9.0 -f https://download.pytorch.org/whl/torch_stable.html
   ```

### FFmpeg Issues

If the application fails to start or process audio files, FFmpeg might not be installed correctly:

1. On Windows, the application attempts to download and install FFmpeg automatically.
2. On Linux, ensure ffmpeg is installed with:
   ```bash
   sudo apt-get install -y ffmpeg libsndfile1
   ```

### Python Version Issues

The application requires Python 3.6 specifically. If you have issues with other Python versions:

1. Check your Python version with `python --version` or `python3 --version`.
2. If using another version, install Python 3.6 and ensure you use it to run the application.

Sources: [faqs.md:3-6](), [maintenance.md:35-37]()

## Next Steps

After successfully installing the Voice Cloning App, you can proceed to:

1. [Building the dataset](#4) - Learn how to create and prepare a dataset for voice cloning
2. [Training](#5) - Train a voice model using your dataset
3. [Synthesis](#6) - Generate speech using your trained model

Sources: [README.md:35-40]()

---

