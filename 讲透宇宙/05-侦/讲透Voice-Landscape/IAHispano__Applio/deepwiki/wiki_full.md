# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [README.md](README.md)
- [app.py](app.py)
- [assets/config_template.json](assets/config_template.json)
- [core.py](core.py)
- [docker-compose.yaml](docker-compose.yaml)
- [requirements.txt](requirements.txt)
- [run-applio.sh](run-applio.sh)
- [run-tensorboard.sh](run-tensorboard.sh)
- [tabs/train/train.py](tabs/train/train.py)

</details>



## Purpose and Scope

Applio is a comprehensive, high-quality voice conversion system built around RVC (Retrieval-based Voice Conversion) technology, designed for ease of use and performance [README.md:13-13](). This document provides a high-level overview of Applio's system architecture, core components, and the data flow through its various subsystems.

For detailed installation instructions, see [Installation & Setup](), and for in-depth technical documentation, refer to [Core System Architecture]().

## System Architecture

Applio's architecture centers around a central orchestration layer in `core.py`, which coordinates between user interfaces (Gradio, CLI) and the underlying RVC processing modules.

### High-Level System Architecture

```mermaid
graph TB
    subgraph "User_Interfaces"
        app_py["app.py<br/>Gradio Web Interface"]
        core_cli["core.py<br/>CLI Commands"]
        colab["assets/Applio.ipynb<br/>Google Colab"]
    end
    
    subgraph "Core_Orchestration"
        core_py["core.py<br/>Central Dispatcher"]
        config_py["rvc/configs/config.py<br/>Config Loader"]
    end
    
    subgraph "Processing_Systems"
        rvc_train["rvc/train/<br/>Training Pipeline"]
        rvc_infer["rvc/infer/<br/>Inference Engine"]
        rvc_realtime["rvc/realtime/<br/>Real-time Processing"]
        tabs_tts["tabs/tts/<br/>Text-to-Speech"]
    end
    
    subgraph "Configuration_Layer"
        config_json["assets/config.json<br/>System Configuration"]
        i18n["assets/i18n/<br/>Localization"]
        plugins["tabs/plugins/<br/>Plugin System"]
    end
    
    app_py --> core_py
    core_cli --> core_py
    colab --> app_py
    
    core_py --> rvc_train
    core_py --> rvc_infer
    core_py --> rvc_realtime
    core_py --> tabs_tts
    
    config_json --> config_py
    config_py --> core_py
    i18n --> app_py
    plugins --> app_py
```
Sources: [app.py:101-111](), [core.py:48-52](), [README.md:30-33]()

## Key Features

Applio provides a modular feature set accessible through a tabbed Gradio interface defined in `app.py` [app.py:167-211]().

| Feature | Code Entity / Implementation | Configuration |
|---------|---------------|---------------|
| **Voice Conversion** | `VoiceConverter.convert_audio` [core.py:41-45]() | `pth_path`, `index_path` |
| **Model Training** | `run_train_script` [tabs/train/train.py:15-15]() | `logs/` directory structure |
| **Real-time Conversion** | `realtime_tab` [app.py:110-110]() | `assets/config.json` [assets/config_template.json:15-24]() |
| **Text-to-Speech** | `edge-tts` integration [requirements.txt:27-27]() | `rvc/lib/tools/tts_voices.json` |
| **Model Blending** | `model_blender` [core.py:21-21]() | Weighted ratio fusion |
| **Plugin System** | `plugins_tab` [app.py:108-108]() | `assets/config.json` plugin list |
| **Localization** | `I18nAuto` class [assets/i18n/i18n.py]() | `lang` in config |

### Deployment and Distribution Architecture

```mermaid
graph LR
    subgraph "Local_Entry_Points"
        run_install_sh["run-install.sh<br/>Unix Setup"]
        run_applio_sh["run-applio.sh<br/>Unix Startup"]
        makefile["Makefile<br/>Development Commands"]
    end
    
    subgraph "Containerization"
        dockerfile["Dockerfile<br/>Python 3.12 Image"]
        docker_compose["docker-compose.yaml<br/>NVIDIA GPU Setup"]
    end
    
    subgraph "Application_Core"
        app_main["app.py<br/>Main Entry"]
        core_main["core.py<br/>CLI Entry"]
    end
    
    run_install_sh --> app_main
    run_applio_sh --> app_main
    makefile --> run_install_sh
    
    dockerfile --> app_main
    docker_compose --> dockerfile
```
Sources: [run-applio.sh:9-9](), [Makefile:9-18](), [Dockerfile:34-35](), [docker-compose.yaml:10-16]()

## Data Flow Architecture

### Inference Pipeline
The inference process is managed by `VoiceConverter` in `rvc/infer/infer.py` [core.py:41-44](). It takes an input audio path and applies a series of transformations including pitch extraction and index retrieval.

```mermaid
graph TD
    subgraph "Input"
        audio_in["Audio Input"]
        model_pth["Model (.pth)"]
        index_file["Index (.index)"]
    end
    
    subgraph "Conversion_Logic"
        vc_class["VoiceConverter.convert_audio"]
        f0_method["F0 Extraction<br/>(RMVPE/FCPE/CREPE)"]
        embedder["ContentVec/Hubert<br/>Feature Extraction"]
        faiss_idx["FAISS Index<br/>Feature Retrieval"]
    end
    
    subgraph "Output"
        post_proc["Post-processing<br/>(Pedalboard/Limiter)"]
        audio_out["Converted Audio"]
    end
    
    audio_in --> vc_class
    model_pth --> vc_class
    index_file --> vc_class
    
    vc_class --> f0_method
    vc_class --> embedder
    embedder --> faiss_idx
    faiss_idx --> post_proc
    post_proc --> audio_out
```
Sources: [core.py:55-181](), [requirements.txt:7-12]()

### Training Pipeline
Training follows a four-stage process: preprocessing, feature extraction, model training, and index generation.

```mermaid
graph TD
    subgraph "Preparation"
        dataset["assets/datasets/"]
        preprocess["run_preprocess_script"]
    end
    
    subgraph "Extraction"
        extract["run_extract_script"]
        f0_ext["F0 Extraction"]
        emb_ext["Embedding Extraction"]
    end
    
    subgraph "Training"
        train["run_train_script"]
        logs["logs/ (Checkpoints)"]
    end
    
    subgraph "Finalization"
        index["run_index_script"]
        export["extract_model"]
    end
    
    dataset --> preprocess
    preprocess --> extract
    extract --> f0_ext
    extract --> emb_ext
    f0_ext --> train
    emb_ext --> train
    train --> logs
    logs --> index
    logs --> export
```
Sources: [tabs/train/train.py:10-16](), [tabs/train/train.py:79-84]()

## Deployment Options

Applio supports multiple environments to cater to different hardware capabilities:

| Method | Script/File | Requirement |
|--------|-------------|-------------|
| **Windows** | `run-install.bat` | Windows OS |
| **Linux/macOS** | `run-install.sh` | Bash environment |
| **Docker** | `Dockerfile` | Docker + NVIDIA Container Toolkit |
| **Cloud** | `Applio.ipynb` | Google Colab / Kaggle |
| **CLI** | `core.py` | Python 3.10+ |

Sources: [README.md:60-72](), [Dockerfile:1-35](), [core.py:6-23]()

## Terms of Use
Applio is licensed under the **MIT License** [README.md:50-50](). Users are required to use the tool responsibly, respecting copyrights and privacy rights [README.md:44-48](). By using the official version, users accept responsibility for complying with the [TERMS_OF_USE.md]() [README.md:56-56]().

## Next Steps

1.  **[Installation & Setup]()**: Set up your local or cloud environment.
2.  **[Core System Architecture]()**: Understand the internal workings of the RVC engine.
3.  **[Training System]()**: Learn how to create your own voice models.
4.  **[Inference System]()**: Convert audio using existing models.

---

# Page: Installation & Setup

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [README.md](README.md)
- [assets/installation_checker.py](assets/installation_checker.py)
- [docker-compose.yaml](docker-compose.yaml)
- [run-applio.bat](run-applio.bat)
- [run-applio.sh](run-applio.sh)
- [run-install.bat](run-install.bat)
- [run-install.sh](run-install.sh)
- [run-tensorboard.sh](run-tensorboard.sh)

</details>



This document provides a comprehensive guide to installing and configuring Applio, covering multiple installation methods and deployment scenarios. It focuses on the technical setup process, system requirements, and initial configuration steps required to get Applio running in different environments.

For detailed instructions specific to each installation method, see [Local Installation](#2.1), [Cloud Environment Setup](#2.2), [Docker Deployment](#2.3), and [Configuration Management](#2.4).

## Installation Methods Overview

Applio supports multiple installation and deployment strategies to accommodate different user needs and environments. The system provides automated installation scripts, cloud-ready notebooks, and containerized deployments.

### Installation Method Comparison

| Method | Platform | Complexity | Prerequisites | Best For |
|--------|----------|------------|---------------|----------|
| Local Windows | Windows 10/11 | Low | Git, Miniconda | Windows users, local dev |
| Local Unix | Linux/macOS | Medium | Python 3.12, FFmpeg | Unix users, servers |
| Google Colab | Web browser | Low | Google account | Quick testing, no local setup |
| Docker | Any OS | Medium | Docker, NVIDIA Container Toolkit | Production, isolation |

### Installation Architecture

```mermaid
graph TB
    subgraph "Installation Methods"
        WIN["run-install.bat<br/>Windows Installation"]
        UNIX["run-install.sh<br/>Unix Installation"]
        COLAB["Applio.ipynb<br/>Google Colab"]
        DOCKER["Dockerfile<br/>Container Deployment"]
    end
    
    subgraph "Core Dependencies"
        REQ["requirements.txt<br/>Python Packages"]
        TORCH["PyTorch 2.7.1<br/>CUDA 12.8"]
        FFMPEG["FFmpeg<br/>Audio Processing"]
        UV["uv<br/>Fast Package Installer"]
    end
    
    subgraph "Runtime Environment"
        VENV[".venv / env<br/>Virtual Environment"]
        APP["app.py<br/>Gradio Interface"]
        CORE["core.py<br/>CLI Interface"]
    end
    
    subgraph "Validation"
        CHECKER["assets/installation_checker.py<br/>Path Validation"]
    end
    
    WIN --> VENV
    UNIX --> VENV
    COLAB --> REQ
    DOCKER --> VENV
    
    VENV --> UV
    UV --> REQ
    REQ --> TORCH
    REQ --> FFMPEG
    
    VENV --> APP
    VENV --> CORE
    APP --> CHECKER
```

*Sources: [run-install.bat:8-26](), [run-install.sh:122-155](), [Dockerfile:19-25](), [README.md:30-32]()*

## System Requirements

### Core Dependencies

The system requires specific versions of key dependencies as defined in `requirements.txt`. Note that Applio has transitioned to **Python 3.12** for its primary environments.

**Essential Components:**
- **Python**: 3.12 [run-install.sh:132](), [run-install.bat:78]()
- **PyTorch**: 2.7.1 with CUDA 12.8 support for GPU acceleration [Dockerfile:24]()
- **Audio Processing**: FFmpeg (system-wide), `python-ffmpeg` [run-install.sh:138]()
- **Environment Management**: `uv` is the preferred installer for all platforms [run-install.sh:126-129](), [run-install.bat:84-87]()

**Platform-Specific Requirements:**
- **Windows**: Miniconda3 for environment management [run-install.bat:9-12]()
- **macOS**: Homebrew for package management, `faiss` installation, and MPS fallback enabled [run-install.sh:167-178]()
- **Linux**: System package manager (`apt`, `pacman`, `dnf`) for `build-essential` and `ffmpeg` [run-install.sh:33-67]()

### Path Validation Logic
Applio includes a safety utility `InstallationError` in `assets/installation_checker.py` to prevent common setup issues:
- **No Spaces**: The working directory must not contain spaces [assets/installation_checker.py:29-32]().
- **ASCII Only**: Paths must use ASCII characters only [assets/installation_checker.py:33-38]().
- **System Drive**: On Windows, it must be installed on the system drive [assets/installation_checker.py:16-21]().
- **No OneDrive**: Installation inside OneDrive folders is prohibited to prevent sync conflicts [assets/installation_checker.py:25-28]().

*Sources: [requirements.txt:1-32](), [assets/installation_checker.py:1-38]()*

## Installation Process Flow

### Automated Installation Pipeline

The installation process follows a standardized workflow across different platforms, using `uv` to handle the heavy lifting of dependency resolution.

```mermaid
flowchart TD
    START["Installation Start"]
    
    subgraph "Platform Detection"
        DETECT["Platform Detection"]
        WIN_PATH["Windows Path<br/>run-install.bat"]
        UNIX_PATH["Unix Path<br/>run-install.sh"]
    end
    
    subgraph "Environment Setup"
        CLEAN["Cleanup Old Files<br/>(Makefile/Scripts)"]
        CREATE_ENV["Create Virtual Environment<br/>(.venv or env)"]
        INSTALL_UV["Install uv Package Manager"]
    end
    
    subgraph "System Dependencies"
        INSTALL_FFMPEG["Install FFmpeg<br/>(System level)"]
        INSTALL_TOOLS["Install Build Tools<br/>(gcc/build-essential)"]
    end
    
    subgraph "Python Dependencies"
        INSTALL_TORCH["Install PyTorch CUDA 12.8"]
        INSTALL_REQ["Install requirements.txt"]
    end
    
    subgraph "Completion"
        FINISH["Success Message"]
    end
    
    START --> DETECT
    DETECT --> WIN_PATH
    DETECT --> UNIX_PATH
    
    WIN_PATH --> CLEAN
    UNIX_PATH --> CLEAN
    
    CLEAN --> CREATE_ENV
    CREATE_ENV --> INSTALL_UV
    INSTALL_UV --> INSTALL_TOOLS
    INSTALL_TOOLS --> INSTALL_FFMPEG
    INSTALL_FFMPEG --> INSTALL_TORCH
    INSTALL_TORCH --> INSTALL_REQ
    INSTALL_REQ --> FINISH
```

*Sources: [run-install.bat:23-27](), [run-install.sh:122-155](), [run-install.bat:51-56]()*

### Installation Script Analysis

**Windows Installation (`run-install.bat`):**
- Downloads and installs Miniconda if not present [run-install.bat:58-74]().
- Creates a conda environment named `env` with Python 3.12 [run-install.bat:76-82]().
- Uses `uv` to install dependencies from `requirements.txt` with the CUDA 12.8 extra index [run-install.bat:92-99]().

**Unix Installation (`run-install.sh`):**
- Automatically deletes `.bat` files to keep the directory clean [run-install.sh:11-12]().
- Attempts to install `build-essential` via `apt`, `pacman`, or `dnf` [run-install.sh:33-47]().
- Creates a `.venv` virtual environment [run-install.sh:131-132]().
- For macOS, it installs `faiss` via Homebrew and sets `PYTORCH_ENABLE_MPS_FALLBACK=1` [run-install.sh:167-178]().

## Startup Process

After installation, the system can be launched through multiple entry points:

| Entry Point | Command / Script | Target File |
|-------------|------------------|-------------|
| **Windows UI** | `run-applio.bat` | `app.py` [run-applio.bat:22]() |
| **Unix UI** | `run-applio.sh` | `app.py` [run-applio.sh:9]() |
| **TensorBoard** | `run-tensorboard.sh` | `core.py tensorboard` [run-tensorboard.sh:6]() |
| **Docker** | `docker-compose up` | `app.py --server-name 0.0.0.0` [Dockerfile:35]() |

**Docker Configuration:**
- The `Dockerfile` exposes port `6969` [Dockerfile:5]().
- It mounts `/app/logs/` as a volume for persistent storage of trained models [Dockerfile:28]().
- GPU support is configured in `docker-compose.yaml` using the `nvidia` driver and `gpu` capabilities [docker-compose.yaml:10-16]().

*Sources: [run-applio.bat:22](), [run-applio.sh:9](), [Dockerfile:35](), [docker-compose.yaml:10-16]()*

---

# Page: Local Installation

# Local Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [README.md](README.md)
- [assets/zluda/patch-zluda-hip57.bat](assets/zluda/patch-zluda-hip57.bat)
- [assets/zluda/patch-zluda-hip61.bat](assets/zluda/patch-zluda-hip61.bat)
- [assets/zluda/patch-zluda-hip62.bat](assets/zluda/patch-zluda-hip62.bat)
- [assets/zluda/patch-zluda-hip64.bat](assets/zluda/patch-zluda-hip64.bat)
- [assets/zluda/run-applio-amd.bat](assets/zluda/run-applio-amd.bat)
- [docker-compose.yaml](docker-compose.yaml)
- [run-applio.bat](run-applio.bat)
- [run-applio.sh](run-applio.sh)
- [run-install.bat](run-install.bat)
- [run-install.sh](run-install.sh)
- [run-tensorboard.sh](run-tensorboard.sh)

</details>



This document provides detailed instructions for installing Applio locally on Windows, macOS, and Linux systems. For cloud-based deployments, see [2.2 Cloud Environment Setup](), and for container-based installations, refer to [2.3 Docker Deployment]().

## System Requirements

Applio has the following minimum system requirements for local installation:

| Component | Minimum Requirement | Recommended |
|-----------|---------------------|-------------|
| Operating System | Windows 10/11, macOS 10.15+, Linux (Ubuntu 22.04+) | Windows 11, macOS 14+, Ubuntu 24.04+ |
| CPU | 4-core processor | 8-core processor |
| RAM | 8GB | 16GB+ |
| GPU | NVIDIA GPU (CUDA) or AMD (Zluda/ROCm) | NVIDIA GPU with 8GB+ VRAM |
| Storage | 10GB free space | 20GB+ free space |
| Python | Python 3.12 | Python 3.12 |

Sources: [run-install.bat:78](), [run-install.sh:132](), [README.md:35-40]()

## Installation Process Overview

```mermaid
flowchart TD
    Start["Start Installation"] --> DetectOS["Detect Operating System"]
    
    DetectOS -->|"Windows"| WinInstall["run-install.bat"]
    DetectOS -->|"macOS/Linux"| UnixInstall["run-install.sh"]
    
    WinInstall --> CheckMiniconda["Check for Miniconda"]
    CheckMiniconda -->|"Not Found"| InstallMiniconda["Download & Install Miniconda"]
    CheckMiniconda -->|"Found"| CreateWinEnv["Create Conda Environment"]
    InstallMiniconda --> CreateWinEnv
    
    CreateWinEnv --> InstallUV["Install uv package manager"]
    InstallUV --> InstallWinDeps["uv pip install -r requirements.txt"]
    InstallWinDeps --> WinComplete["Windows Installation Complete"]
    
    UnixInstall --> BuildTools["Install Build Tools (apt/pacman/dnf)"]
    BuildTools --> InstallUVUnix["Install uv (astral.sh)"]
    InstallUVUnix --> CreateVenv["uv venv .venv --python 3.12"]
    
    CreateVenv --> InstallFFmpeg["Install FFmpeg & python-ffmpeg"]
    InstallFFmpeg --> InstallUnixDeps["uv pip install -r requirements.txt"]
    InstallUnixDeps --> UnixComplete["macOS/Linux Installation Complete"]
    
    WinComplete --> LaunchApplio["Launch Applio (run-applio.bat/sh)"]
    UnixComplete --> LaunchApplio
```

Sources: [run-install.bat:23-49](), [run-install.sh:122-155]()

## Installation Instructions

### Windows Installation

1. Download Applio from the [GitHub repository](https://github.com/IAHispano/Applio).
2. Extract the archive to a directory of your choice.
3. Double-click `run-install.bat` [run-install.bat:1-3]().
4. The script will automatically:
   - Perform a cleanup of non-Windows files like `Makefile` and `.sh` scripts [run-install.bat:51-56]().
   - Download and install **Miniconda** (Python 3.12) if missing [run-install.bat:58-74]().
   - Create a Conda environment in the `env/` folder [run-install.bat:76-82]().
   - Install the `uv` package manager for significantly faster dependency resolution [run-install.bat:84-89]().
   - Install dependencies using `uv pip` with the Torch `cu128` extra index for CUDA 12.8 support [run-install.bat:95]().

Sources: [run-install.bat:1-112](), [README.md:60-66]()

### macOS and Linux Installation

1. Open a terminal in the Applio root directory.
2. Execute the installation script:
```bash
chmod +x run-install.sh
./run-install.sh
```
3. The script provides a high degree of automation:
   - **Build Tools**: Automatically attempts to install `build-essential` (Ubuntu/Debian), `base-devel` (Arch), or `Development Tools` (Fedora) to ensure wheel compilation works [run-install.sh:33-47]().
   - **FFmpeg**: Installs via system package managers or fallback to Flatpak if needed [run-install.sh:49-97]().
   - **uv Manager**: Installs the standalone `uv` binary via `astral.sh` [run-install.sh:126-129]().
   - **Virtual Environment**: Creates a `.venv` using Python 3.12 [run-install.sh:131-134]().
   - **macOS (Metal)**: Installs `faiss` via Homebrew and configures `PYTORCH_ENABLE_MPS_FALLBACK` for Apple Silicon acceleration [run-install.sh:167-178]().

Sources: [run-install.sh:1-185](), [README.md:65-66]()

## AMD GPU Support (Zluda)

Applio includes experimental support for AMD GPUs on Windows using **Zluda**, which translates CUDA calls to HIP.

1. **Patching**: Use one of the `patch-zluda-hipXX.bat` scripts in `assets/zluda/` to download the Zluda binaries and replace specific Torch DLLs (like `cublas64_11.dll`) with Zluda-compatible versions [assets/zluda/patch-zluda-hip64.bat:1-11]().
2. **Launching**: Run Applio via `assets/zluda/run-applio-amd.bat`. This script sets environment variables like `HIP_VISIBLE_DEVICES="0"` and wraps the Python execution with `zluda.exe` [assets/zluda/run-applio-amd.bat:11-14]().

Sources: [assets/zluda/run-applio-amd.bat:1-16](), [assets/zluda/patch-zluda-hip64.bat:1-11]()

## Installation Directory Structure

```mermaid
flowchart TD
    AppRoot["Applio Root Directory"] --> Scripts["Scripts"]
    AppRoot --> PythonEnv["Environments"]
    AppRoot --> ZludaDir["assets/zluda/"]
    
    Scripts --> RunInstallWin["run-install.bat"]
    Scripts --> RunInstallUnix["run-install.sh"]
    Scripts --> RunApplioWin["run-applio.bat"]
    Scripts --> RunApplioUnix["run-applio.sh"]
    
    PythonEnv -->|"Windows"| CondaEnv["env/ (Conda)"]
    PythonEnv -->|"Unix"| VenvDir[".venv/ (Standard venv)"]
    
    ZludaDir --> PatchScripts["patch-zluda-hip*.bat"]
    ZludaDir --> AmdLaunch["run-applio-amd.bat"]
```

Sources: [run-install.bat:8-10](), [run-install.sh:106-132](), [assets/zluda/run-applio-amd.bat:1-16]()

## Running the Application

### Core Application
- **Windows**: Run `run-applio.bat`. It checks for the existence of the `env` folder before launching `app.py --open` [run-applio.bat:16-22]().
- **macOS/Linux**: Run `run-applio.sh`. It activates the `.venv`, sets MPS environment variables for macOS, and launches `app.py --open` [run-applio.sh:3-9]().

### TensorBoard
To monitor training loss and metrics:
- **Windows**: Run `run-tensorboard.bat`.
- **macOS/Linux**: Run `run-tensorboard.sh`, which calls `python core.py tensorboard` [run-tensorboard.sh:6]().

Sources: [run-applio.sh:1-10](), [run-applio.bat:1-24](), [run-tensorboard.sh:1-6]()

## Dependency Management

Applio uses a `requirements.txt` file for its main dependency list. On non-macOS systems, the installers utilize the PyTorch CUDA 12.8 index to ensure high-performance GPU acceleration.

| Feature | Windows Implementation | Unix Implementation |
|---------|------------------------|---------------------|
| Env Manager | Miniconda [run-install.bat:9]() | uv / venv [run-install.sh:132]() |
| Pkg Manager | `uv pip` [run-install.bat:85]() | `uv pip` [run-install.sh:138]() |
| Audio | `python-ffmpeg` [run-install.sh:101]() | `ffmpeg` (system) [run-install.sh:50]() |
| Acceleration | CUDA 12.8 [run-install.bat:95]() | CUDA 12.8 / MPS [run-install.sh:147,175]() |

Sources: [run-install.bat:9-95](), [run-install.sh:50-175]()

## Troubleshooting

### Common Installation Issues

| Issue | Root Cause | Solution |
|-------|------------|----------|
| `Wheel` build fail | Missing C++ compilers | `run-install.sh` handles this via `install_build_tools` [run-install.sh:33](). |
| Slow Download | UV timeout | `UV_HTTP_TIMEOUT` is set to 300 in the shell script [run-install.sh:142](). |
| Admin error | Running as System32 | `run-applio.bat` prevents running as Admin to avoid permission issues [run-applio.bat:3-9](). |
| Broken Env | Partial install | The installer offers to delete `.venv` and restart if detected [run-install.sh:106-118](). |

Sources: [run-install.sh:33-142](), [run-applio.bat:3-9]()

---

# Page: Cloud Environment Setup

# Cloud Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/Applio.ipynb](assets/Applio.ipynb)
- [assets/Applio_Kaggle.ipynb](assets/Applio_Kaggle.ipynb)
- [assets/Applio_NoUI.ipynb](assets/Applio_NoUI.ipynb)

</details>



This document covers the installation and configuration of Applio in cloud computing environments, specifically Google Colab and Kaggle notebooks. Cloud deployment enables users to access high-performance GPU resources without local hardware requirements and provides persistent storage through cloud drives.

For local installation procedures, see [2.1 Local Installation](). For containerized deployments, see [2.3 Docker Deployment]().

## Supported Cloud Platforms

Applio provides pre-configured Jupyter notebooks for major cloud platforms. These notebooks automate system dependency installation, repo cloning, and environment setup.

| Platform | Notebook File | GPU Support | Storage Integration |
|----------|---------------|-------------|-------------------|
| Google Colab | `assets/Applio.ipynb` | Yes (T4/V100/L4) | Google Drive |
| Google Colab (NoUI) | `assets/Applio_NoUI.ipynb` | Yes (T4/V100/L4) | Google Drive |
| Kaggle | `assets/Applio_Kaggle.ipynb` | Yes (P100/T4) | Kaggle Datasets / Local Output |

The **NoUI** variant focuses on a command-line-driven experience using `core.py`, bypassing the Gradio web interface for batch processing and automated workflows [assets/Applio_NoUI.ipynb:9-10]().

Sources: [assets/Applio.ipynb:1-30](), [assets/Applio_NoUI.ipynb:1-30](), [assets/Applio_Kaggle.ipynb:1-20]()

## Cloud Installation Architecture

The cloud setup follows a layered approach: initializing the Linux environment, installing the `uv` package manager for fast dependency resolution, and then executing the Applio prerequisite suite.

```mermaid
graph TD
    subgraph "Cloud Runtime Environment"
        Runtime["Jupyter Notebook Instance"]
        Storage["Ephemeral Storage (/content or /kaggle/working)"]
    end
    
    subgraph "Dependency Management"
        Apt["apt-get install portaudio19-dev"]
        UV["uv package manager (astral.sh/uv)"]
        Pip["uv pip install requirements.txt"]
    end

    subgraph "Applio Core Initialization"
        CorePre["python core.py prerequisites"]
        Models["Download: models, pretraineds-hifigan"]
        Config["Init: config_template.json -> config.json"]
    end

    Runtime --> Apt
    Apt --> UV
    UV --> Pip
    Pip --> CorePre
    CorePre --> Models
    CorePre --> Config
    Config --> Storage
```

Sources: [assets/Applio.ipynb:70-100](), [assets/Applio_NoUI.ipynb:78-100](), [assets/Applio_Kaggle.ipynb:55-62]()

## Environment Setup Process

### Fast Dependency Resolution with UV
To minimize startup time in ephemeral environments, Applio uses `uv` for dependency management [assets/Applio.ipynb:93-94](). This is significant for installing the heavy `torch` and `torchaudio` stacks required for RVC.

```bash
# Example Setup Flow
!curl -LsSf https://astral.sh/uv/install.sh | sh
!uv pip install -q -r requirements.txt --extra-index-url https://download.pytorch.org/whl/cu128
```

### Core Prerequisites
The `core.py` script is used to fetch binary assets and model weights that are too large to be hosted in the Git repository [assets/Applio.ipynb:98]().

- `--models`: Downloads basic RVC models.
- `--pretraineds-hifigan`: Fetches vocoder weights needed for the synthesis stage.
- `--exe`: Downloads platform-specific executables (RMVPE/FCPE binaries).

Sources: [assets/Applio.ipynb:89-100](), [assets/Applio_NoUI.ipynb:90-100](), [assets/Applio_Kaggle.ipynb:58-62]()

## Storage and Persistence Management

### Google Drive Integration and Sync
Because Cloud Runtimes delete all data upon session termination, Applio implements a synchronization layer between the local `logs/` directory and `Google Drive`.

**Key Locations:**
- **Local Logs**: `/content/Applio/logs` [assets/Applio.ipynb:80]()
- **Remote Backup**: `/content/drive/MyDrive/ApplioBackup` [assets/Applio.ipynb:81]()

**The Sync Algorithm:**
1. **Mount**: Drive is mounted via `google.colab.drive.mount` [assets/Applio.ipynb:52]().
2. **Symlink Check**: The system checks if `LOGS_PATH` is a symlink. If not, it begins the migration [assets/Applio.ipynb:202]().
3. **Conflict Resolution**: If a folder exists in both local and remote storage, the notebook calculates `get_date()` and `get_size()` to present the user with a choice via `ipywidgets` [assets/Applio.ipynb:129-190]().
4. **Linking**: Non-training assets (like `mute`, `reference`, `zips`) are moved to `/tmp/rvc_logs` to preserve Drive space, while training checkpoints and models are symlinked to the Drive [assets/Applio.ipynb:214-230]().

### Visual Data Flow: Persistence
This diagram bridges the code entities responsible for data movement.

```mermaid
graph LR
    subgraph "Python Entities (Notebook)"
        Drive["google.colab.drive"]
        SyncF["sync_folders()"]
        GetD["get_date()"]
        GetS["get_size()"]
    end

    subgraph "File System Entities"
        Local["/content/Applio/logs/"]
        Tmp["/tmp/rvc_logs/"]
        Remote["/content/drive/MyDrive/ApplioBackup/"]
    end

    Drive -- "Mounts" --> Remote
    SyncF -- "Detects Conflicts" --> Local
    SyncF -- "Calls" --> GetD
    SyncF -- "Calls" --> GetS
    Local -- "Symlinked to" --> Remote
    Local -- "Non-bak moved to" --> Tmp
```

Sources: [assets/Applio.ipynb:51-60](), [assets/Applio.ipynb:114-230](), [assets/Applio_NoUI.ipynb:51-67]()

## Network Access and Tunneling

Since cloud instances run behind firewalls, Applio utilizes several tunneling methods to expose the Gradio Web UI and supplementary tools (TensorBoard, FileBrowser).

### Tunneling Options
1. **Gradio Share**: Uses the `--share` flag in `app.py`. Simple but prone to intermittent connection drops in some regions.
2. **Ngrok**: Provides stable tunnels. Requires an `authtoken` [assets/Applio_Kaggle.ipynb:164]().
3. **LocalTunnel (lt)**: An alternative to Ngrok that doesn't require an account. Often used for secondary ports like TensorBoard (8077) or FileBrowser (9876) [assets/Applio_Kaggle.ipynb:121-160]().
4. **Horizon**: A specific tunnel supported in the Kaggle environment [assets/Applio_Kaggle.ipynb:175]().

### Port Mapping (Kaggle Example)
| Service | Port | Tunnel Entity |
|---------|------|---------------|
| Applio UI | 6969 | `p_tunnel` |
| TensorBoard | 8077 | `t_tunnel` |
| FileBrowser | 9876 | `f_tunnel` |

Sources: [assets/Applio_Kaggle.ipynb:107-178](), [assets/Applio.ipynb:274-285]()

## Automation via NoUI Mode

For technical users, `assets/Applio_NoUI.ipynb` provides a programmatic interface to the `core.py` CLI. This bypasses the UI resource overhead.

### Code-to-Logic Mapping for NoUI

```mermaid
graph TD
    subgraph "core.py Commands"
        DL["download"]
        INF["infer"]
        PRE["preprocess"]
        EXT["extract"]
        TRN["train"]
        IDX["index"]
    end

    subgraph "Notebook Logic"
        C1["Download Weights Cell"]
        C2["Batch Inference Cell"]
        C3["Auto-Training Loop"]
    end

    C1 -- "Executes" --> DL
    C2 -- "Passes --pth_path & --index_path" --> INF
    C3 -- "Sequential Calls" --> PRE
    PRE --> EXT
    EXT --> TRN
    TRN --> IDX
```

### Batch Inference Parameters
In NoUI mode, inference is typically configured with variables like `f0_up_key`, `f0_method` (e.g., rmvpe), and `index_rate`. These are passed directly to `core.py infer` [assets/Applio_NoUI.ipynb:300-335]().

### Training Sequence
The NoUI training lifecycle follows a strict sequence:
1. `preprocess`: Slices and prepares audio [assets/Applio_NoUI.ipynb:427]().
2. `extract`: Extracts pitch and feature embeddings [assets/Applio_NoUI.ipynb:451]().
3. `train`: Runs the GAN training loop [assets/Applio_NoUI.ipynb:504]().
4. `index`: Generates the FAISS index for voice retrieval [assets/Applio_NoUI.ipynb:476]().

Sources: [assets/Applio_NoUI.ipynb:258-506]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [Dockerfile_cuda](Dockerfile_cuda)
- [Makefile](Makefile)
- [README.md](README.md)
- [docker-compose.yaml](docker-compose.yaml)
- [run-applio.sh](run-applio.sh)
- [run-tensorboard.sh](run-tensorboard.sh)

</details>



This document covers containerized deployment of Applio using Docker and Docker Compose. It explains the Docker configuration, build process, runtime requirements, and deployment options for running Applio in containerized environments.

For local installation without containers, see [Local Installation](#2.1). For cloud environment setup, see [Cloud Environment Setup](#2.2).

## Docker Configuration Overview

Applio provides a complete Docker setup consisting of a `Dockerfile` for building container images and a `docker-compose.yaml` file for orchestrated deployment. The containerized deployment maintains all core functionality while providing isolation and reproducible deployments.

### Container Architecture

The Docker setup uses a Python 3.12 base image with the following key components:

"Container Environment to Code Entities"
```mermaid
graph TB
    subgraph "Container Environment"
        BaseImage["python:3.12-trixie"]
        SystemDeps["System Dependencies<br/>ffmpeg, libportaudio2"]
        VirtualEnv["/app/.venv<br/>Python Virtual Environment"]
        AppCode["/app/<br/>Application Code"]
        LogsVolume["/app/logs/<br/>VOLUME persistence"]
    end
    
    subgraph "External Access"
        Port6969["Port 6969<br/>app.py --port 6969"]
        GPUAccess["NVIDIA GPU<br/>CUDA 12.8 Support"]
    end
    
    BaseImage --> SystemDeps
    SystemDeps --> VirtualEnv
    VirtualEnv --> AppCode
    AppCode --> LogsVolume
    AppCode --> Port6969
    VirtualEnv --> GPUAccess
```

Sources: [Dockerfile:1-35](), [docker-compose.yaml:1-16]()

## Building and Running with Docker

### Container Build Process

The Docker build process follows these stages as defined in the `Dockerfile`:

1. **Base Image Setup**: Uses `python:3.12-trixie` as the foundation [Dockerfile:2]().
2. **System Dependencies**: Installs `ffmpeg` and `libportaudio2`, then cleans package cache [Dockerfile:11-14]().
3. **Application Code**: Copies entire codebase into `/app` [Dockerfile:17]().
4. **Virtual Environment**: Creates `.venv` and installs Python dependencies [Dockerfile:20-21]().
5. **PyTorch Installation**: Installs CUDA-enabled PyTorch 2.7.1 targeting CUDA 12.8 [Dockerfile:24]().
6. **Requirements**: Installs additional dependencies from `requirements.txt` if present [Dockerfile:25]().

### Build Command

```bash
docker build -t applio .
```

### Running the Container

```bash
docker run -p 6969:6969 -v applio_logs:/app/logs applio
```

The container exposes the web interface on port 6969 and mounts a volume for persistent model storage [Dockerfile:5](), [Dockerfile:28]().

Sources: [Dockerfile:2-35]()

## Docker Compose Deployment

### Compose Configuration

The `docker-compose.yaml` provides a simplified deployment with GPU support:

"Docker Compose Service Mapping"
```mermaid
graph LR
    subgraph "Docker Compose Service"
        ApplioService["applio service"]
        BuildContext["context: ./"]
        DockerfileRef["dockerfile: Dockerfile"]
        Port["ports: 6969"]
        GPUReservation["deploy.resources.reservations<br/>driver: nvidia"]
    end
    
    ApplioService --> BuildContext
    BuildContext --> DockerfileRef
    ApplioService --> Port
    ApplioService --> GPUReservation
```

### Deployment Commands

Start the service:
```bash
docker-compose up -d
```

View logs:
```bash
docker-compose logs -f applio
```

Stop the service:
```bash
docker-compose down
```

Sources: [docker-compose.yaml:1-16]()

## Volume Management and Persistence

### Persistent Storage

The Docker configuration defines a volume at `/app/logs/` to preserve:
- Trained models (`.pth` files)
- Training checkpoints
- Index files
- Configuration data

### Volume Mapping

When using Docker directly:
```bash
docker run -v /host/path/logs:/app/logs applio
```

The logs directory structure matches the standard Applio layout for model storage and retrieval [Dockerfile:28]().

Sources: [Dockerfile:28]()

## GPU Support Configuration

### NVIDIA GPU Access

The Docker Compose configuration includes GPU reservations for CUDA acceleration [docker-compose.yaml:10-16]():

- **Driver**: `nvidia`
- **Device Count**: 1
- **Capabilities**: `[gpu]`

### CUDA Dependencies

The container installs PyTorch with CUDA 12.8 support [Dockerfile:24]():
- `torch==2.7.1`
- `torchaudio==2.7.1`
- Index URL: `https://download.pytorch.org/whl/cu128`

Alternatively, the `Dockerfile_cuda` uses `nvidia/cuda:12.8.1-cudnn-devel-ubuntu24.04` as a base for specialized environments [Dockerfile_cuda:1]().

### Prerequisites

Ensure the host system has:
- NVIDIA Docker runtime installed
- Compatible NVIDIA drivers
- Docker Compose with GPU support

Sources: [docker-compose.yaml:10-16](), [Dockerfile:24](), [Dockerfile_cuda:1]()

## Environment Configuration

### Container Environment

The Docker container sets the following environment variables:

| Variable | Value | Purpose |
|----------|-------|---------|
| `PATH` | `/app/.venv/bin:$PATH` | Python virtual environment activation [Dockerfile:31]() |
| `WORKDIR` | `/app` | Application working directory [Dockerfile:8]() |
| `EXPOSE` | `6969` | Web interface port [Dockerfile:5]() |

### Entry Point Configuration

The container uses:
- **ENTRYPOINT**: `python3` [Dockerfile:34]()
- **CMD**: `app.py --server-name 0.0.0.0 --port 6969` [Dockerfile:35]()

This configuration starts the Gradio web interface, binding to all interfaces to allow external access.

### Comparison with Local Execution

The containerized execution differs from local scripts:

| Method | Command | Environment |
|--------|---------|-------------|
| Container | `python3 app.py --server-name 0.0.0.0` | Isolated container [Dockerfile:35]() |
| Local Script | `python app.py --open` | Host system [run-applio.sh:9]() |
| Makefile | `python app.py --share` | Host system [Makefile:18]() |

Sources: [Dockerfile:30-35](), [run-applio.sh:9](), [Makefile:18]()

## Runtime Dependencies and Services

### System-Level Dependencies

The container installs essential system packages via `apt` [Dockerfile:11-14]():
- `ffmpeg`: Audio processing and format conversion.
- `libportaudio2`: Required for audio device interfacing.

### Python Dependencies Installation

"Python Dependency Flow"
```mermaid
graph TD
    PipUpgrade["pip install --upgrade pip"]
    PythonFFmpeg["pip install python-ffmpeg"]
    PyTorchCUDA["PyTorch 2.7.1 + CUDA 12.8<br/>torch==2.7.1<br/>torchaudio==2.7.1"]
    Requirements["pip install -r requirements.txt"]
    
    PipUpgrade --> PythonFFmpeg
    PythonFFmpeg --> PyTorchCUDA
    PyTorchCUDA --> Requirements
```

### Service Integration

The containerized Applio maintains full compatibility with:
- Core voice conversion pipeline
- Training functionality
- Real-time processing
- TTS integration
- Model management

Sources: [Dockerfile:11-25]()

## Troubleshooting and Best Practices

### Common Issues

- **Port Binding**: Ensure port 6969 is available on the host system [Dockerfile:5]().
- **GPU Access**: Verify NVIDIA Docker runtime is properly configured if using `nvidia` driver in compose [docker-compose.yaml:14]().
- **Volume Permissions**: Check that the host directory has appropriate write permissions for the `/app/logs/` volume [Dockerfile:28]().

### Performance Optimization

- **Image Size**: The `Dockerfile` uses `apt clean && rm -rf /var/lib/apt/lists/*` to keep image size small [Dockerfile:14]().
- **Cache**: Uses `--no-cache-dir` during `pip install` to prevent unnecessary storage bloat [Dockerfile:22-25]().

Sources: [Dockerfile:11-14](), [Dockerfile:21-25]()

---

# Page: Configuration Management

# Configuration Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/config_template.json](assets/config_template.json)
- [rvc/configs/32000.json](rvc/configs/32000.json)
- [rvc/configs/40000.json](rvc/configs/40000.json)
- [rvc/configs/48000.json](rvc/configs/48000.json)
- [rvc/configs/config.py](rvc/configs/config.py)
- [rvc/lib/algorithm/commons.py](rvc/lib/algorithm/commons.py)
- [rvc/lib/predictors/F0Extractor.py](rvc/lib/predictors/F0Extractor.py)
- [rvc/lib/predictors/RMVPE.py](rvc/lib/predictors/RMVPE.py)
- [rvc/train/mel_processing.py](rvc/train/mel_processing.py)

</details>



Applio utilizes a multi-layered configuration system designed to handle global application state, hardware-specific optimizations, and model architecture parameters. This system ensures that the application can adapt to different GPU environments while maintaining consistent versioning for CI/CD pipelines.

## Overview

The configuration architecture is divided into three distinct layers:
1.  **Global Application Config**: Persistent settings for the UI, localization, and versioning.
2.  **Hardware Runtime Config**: Dynamic detection of compute resources (CUDA/CPU) and VRAM-based optimization.
3.  **Model Architecture Config**: Fixed hyperparameters for the RVC neural network at various sample rates (32k, 40k, 48k).

## Global Application Configuration

The primary state is managed via `assets/config_template.json` (used as a blueprint for the user's `config.json`). This file defines the operational environment for the Gradio web interface and the real-time processing engine.

### Configuration Structure

```mermaid
graph TD
    subgraph "assets/config_template.json"
        A["Root Config Object"] --> B["theme"]
        A --> C["plugins"]
        A --> D["lang"]
        A --> E["realtime"]
        A --> F["version"]
        A --> G["precision"]
        
        B --> B1["file: 'Applio.py'"]
        B --> B2["class: 'Applio'"]
        
        D --> D1["override: bool"]
        D --> D2["selected_lang: str"]
        
        E --> E1["input_device"]
        E --> E2["output_device"]
        E --> E3["model_file"]
    end
```

### Key Parameters
| Parameter | Description | Implementation Detail |
| :--- | :--- | :--- |
| `version` | Current release version | Used by CI/CD for tagging [assets/config_template.json:12]() |
| `precision` | Floating point precision | Supports `fp16`, `bf16`, or `fp32` [assets/config_template.json:14]() |
| `lang` | Localization settings | Managed by the `I18nAuto` system [assets/config_template.json:8-11]() |
| `realtime` | Device & Model persistence | Stores I/O device indices for the VoiceChanger [assets/config_template.json:15-24]() |

Sources: [assets/config_template.json:1-25]()

## Hardware Runtime Configuration

The `Config` class in `rvc/configs/config.py` acts as a singleton to manage hardware interaction. It determines the compute device and calculates memory-dependent processing offsets (`x_pad`, `x_query`, etc.).

### Device Logic and Optimization
The system detects the available VRAM and adjusts internal padding and query parameters to prevent Out-Of-Memory (OOM) errors during inference.

```mermaid
graph LR
    subgraph "rvc/configs/config.py"
        C["Config Class"] --> Init["__init__"]
        Init --> DevDet["Device Detection"]
        DevDet -->|CUDA| VRAM["set_cuda_config()"]
        VRAM --> Opt["device_config()"]
        Opt --> Params["x_pad, x_query, x_center, x_max"]
    end
    
    subgraph "Hardware Entities"
        T["torch.cuda"]
        T -->|total_memory| VRAM
    end
```

### Memory Thresholds
Applio applies specific optimizations if the detected GPU VRAM is 4GB or less:
- **Standard ( > 4GB)**: `x_pad=1, x_query=6, x_center=38, x_max=41` [rvc/configs/config.py:52]()
- **Low Memory ( <= 4GB)**: `x_pad=1, x_query=5, x_center=30, x_max=32` [rvc/configs/config.py:55]()

Sources: [rvc/configs/config.py:24-64]()

## Model Architecture Configuration

Model-specific hyperparameters are stored in sample-rate-indexed JSON files. These are loaded into the `Config.json_config` dictionary during initialization.

### Configuration Files
- `rvc/configs/32000.json`: Settings for 32kHz models [rvc/configs/32000.json:1-42]()
- `rvc/configs/40000.json`: Settings for 40kHz models [rvc/configs/40000.json:1-42]()
- `rvc/configs/48000.json`: Settings for 48kHz models [rvc/configs/48000.json:1-42]()

### Architecture Parameters
These files define the structure of the `Synthesizer` and `Discriminator`:
- **Generator**: `upsample_rates`, `upsample_kernel_sizes`, `gin_channels` [rvc/configs/48000.json:35-39]()
- **Data Pipeline**: `filter_length`, `hop_length`, `n_mel_channels` [rvc/configs/48000.json:16-19]()
- **Training**: `learning_rate`, `betas`, `segment_size` [rvc/configs/48000.json:5-9]()

Sources: [rvc/configs/config.py:5-10](), [rvc/configs/48000.json:1-42]()

## Configuration Data Flow

The following diagram illustrates how configuration data propagates from static files to the core processing modules.

```mermaid
graph TD
    subgraph "Config Files"
        TC["config_template.json"]
        SRC["32k/40k/48k.json"]
    end

    subgraph "Logic Layer"
        CS["Config Singleton"]
        FE["F0Extractor"]
        MP["mel_processing"]
    end

    subgraph "Processing Layer"
        VC["VoiceConverter"]
        TR["Training Loop"]
    end

    TC -.->|UI State| VC
    SRC --> CS
    CS -->|device/json_config| FE
    CS -->|json_config| TR
    FE -->|device| VC
    MP -->|n_mels/sr| TR
```

### Implementation Details
- **Singleton Pattern**: The `Config` class uses a decorator to ensure only one instance exists, preventing redundant hardware polling [rvc/configs/config.py:13-21]().
- **F0 Integration**: The `F0Extractor` consumes `config.device` to ensure pitch extraction (RMVPE/CREPE) runs on the correct hardware [rvc/lib/predictors/F0Extractor.py:13-15]().
- **Mel Processing**: Functions like `spectrogram_torch` and `mel_spectrogram_torch` use configuration parameters (n_fft, hop_size) derived from the sample rate JSONs [rvc/train/mel_processing.py:9-102]().

Sources: [rvc/configs/config.py:13-43](), [rvc/lib/predictors/F0Extractor.py:13-52](), [rvc/train/mel_processing.py:81-102]()

---

# Page: Core System Architecture

# Core System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app.py](app.py)
- [core.py](core.py)
- [requirements.txt](requirements.txt)
- [rvc/lib/tools/prerequisites_download.py](rvc/lib/tools/prerequisites_download.py)
- [rvc/lib/tools/split_audio.py](rvc/lib/tools/split_audio.py)
- [rvc/lib/utils.py](rvc/lib/utils.py)
- [tabs/train/train.py](tabs/train/train.py)

</details>



This page provides a technical overview of Applio's core architecture, focusing on the main entry points, orchestration layer, and key components that enable voice conversion capabilities. The architecture is designed as a modular system with clear separation between user interfaces, core orchestration, and specialized processing components.

## 1. Application Entry Points and Control Flow

Applio's architecture is built around a clear separation between user interfaces and core orchestration logic. The system provides both web-based and programmatic interfaces to the same underlying voice conversion capabilities.

### Primary Entry Points

```mermaid
graph TD
    subgraph "User Interfaces"
        app_py["app.py<br/>Main Gradio Application"]
        cli_entry["Command Line Interface<br/>core.py @click.group"]
    end

    subgraph "Gradio Tab Components"
        inference_tab["inference_tab()"]
        train_tab["train_tab()"]
        tts_tab["tts_tab()"]
        realtime_tab["realtime_tab()"]
    end

    subgraph "Core Orchestration (core.py)"
        run_infer_script["run_infer_script()"]
        run_batch_infer_script["run_batch_infer_script()"]
        run_preprocess_script["run_preprocess_script()"]
        run_extract_script["run_extract_script()"]
        run_train_script["run_train_script()"]
    end

    subgraph "Core Engine Layer"
        import_voice_converter["import_voice_converter()"]
        VoiceConverter_class["VoiceConverter class"]
        subprocess_calls["subprocess.run() calls"]
    end

    app_py --> inference_tab
    app_py --> train_tab  
    app_py --> tts_tab
    app_py --> realtime_tab
    
    inference_tab --> run_infer_script
    train_tab --> run_preprocess_script
    train_tab --> run_extract_script
    train_tab --> run_train_script
    
    cli_entry --> run_infer_script
    
    run_infer_script --> import_voice_converter
    import_voice_converter --> VoiceConverter_class
    run_preprocess_script --> subprocess_calls
    run_extract_script --> subprocess_calls
    run_train_script --> subprocess_calls
```

For details, see [Application Entry Points](#3.1).

Sources:
- [app.py:101-111]()
- [app.py:179-210]()
- [core.py:41-45]()
- [core.py:55-181]()
- [core.py:414-449]()

## 2. Central Command Dispatcher (core.py)

The `core.py` module serves as the primary orchestration layer, implementing a command dispatcher pattern that provides a unified API for all operations. It abstracts subprocess management for training and direct class invocation for inference.

### Caching Strategy and Resource Management

The dispatcher implements strategic caching using `@lru_cache` to optimize performance and ensure singleton-like access to heavy resources:

| Function | Cache Configuration | Resource Impact |
|----------|-------------------|-----------------|
| `import_voice_converter()` | `@lru_cache(maxsize=None)` | Reuses single `VoiceConverter` instance [core.py:40-44]() |
| `get_config()` | `@lru_cache(maxsize=1)` | Caches `Config` singleton [core.py:47-51]() |
| `load_voices_data()` | `@lru_cache(maxsize=1)` | Caches static TTS voices JSON [core.py:28-33]() |

### Parameter Marshalling Pattern

The command functions implement extensive parameter marshalling to bridge UI components with backend implementations. For example, `run_infer_script` maps nearly 60 UI parameters into a `kwargs` dictionary passed to the engine. [core.py:55-178]()

Sources:
- [core.py:28-51]()
- [core.py:116-178]()

## 3. Voice Conversion Engine Architecture

The voice conversion engine is built around three primary classes that implement the core RVC (Retrieval-based Voice Conversion) algorithm. The architecture follows a clear separation between model management, processing pipeline, and neural network components.

### Core Class Architecture

```mermaid
classDiagram
    class VoiceConverter {
        -config: Config
        -hubert_model: HubertModel
        -net_g: SynthesizerTrnMsNSFsid
        -vc: Pipeline
        +convert_audio()
        +get_vc()
        +load_model()
    }
    
    class Pipeline {
        -sample_rate: int
        -device: torch.device
        +get_f0()
        +voice_conversion()
        +pipeline()
    }
    
    class Synthesizer {
        -enc_p: TextEncoder
        -dec: Generator
        +infer()
    }

    VoiceConverter --> Pipeline : orchestrates
    VoiceConverter --> Synthesizer : loads weights into
    Pipeline --> Synthesizer : executes forward pass
```

For details, see [Voice Conversion Engine](#3.2) and [Neural Network Components](#3.3).

Sources:
- [core.py:42]()
- [rvc/infer/infer.py:41-45]() (Referenced via core.py import)

## 4. Audio Processing Pipeline

The system processes audio through a multi-stage pipeline involving loading, feature extraction, conversion, and post-processing.

### Data Flow

```mermaid
graph LR
    subgraph "Input [rvc/lib/utils.py]"
        A["load_audio_infer()"] --> B["StftPitchShift"]
    end
    subgraph "Conversion [rvc/infer/pipeline.py]"
        B --> C["Feature Extraction"]
        C --> D["Synthesizer.infer()"]
    end
    subgraph "Post-Process [core.py]"
        D --> E["Pedalboard Effects"]
        E --> F["Format Export"]
    end
```

For details, see [Audio Processing Pipeline](#3.4).

Sources:
- [rvc/lib/utils.py:63-95]()
- [core.py:136-174]()
- [rvc/lib/tools/split_audio.py:5-26]()

## 5. Training System Architecture

The training system operates via subprocesses to isolate the heavy ML training loops from the UI/API thread. It follows a four-stage lifecycle: Preprocess -> Extract -> Train -> Index.

| Stage | Script/Function | Role |
|-------|-----------------|------|
| **Preprocess** | `run_preprocess_script` | Audio slicing and normalization [core.py:414-449]() |
| **Extract** | `run_extract_script` | F0 and feature embedding extraction [core.py:451-487]() |
| **Train** | `run_train_script` | GAN training loop execution [core.py:491-555]() |
| **Index** | `run_index_script` | FAISS index generation [core.py:559-569]() |

For details, see the **Training System** parent page.

## 6. Configuration and Resource Management

Applio uses a centralized `Config` class and the `prerequisites_download` system to ensure environmental stability.

*   **Platform Detection**: `platform_config()` handles OS-specific pathing and backend selection (CUDA, MPS, or CPU). [app.py:22-24]()
*   **Asset Management**: `prequisites_download_pipeline` ensures models like RMVPE and ContentVec are present before launch. [rvc/lib/tools/prerequisites_download.py:137-167]()
*   **I18n**: The `I18nAuto` class manages localization across the UI. [app.py:123-125]()

Sources:
- [rvc/configs/config.py:49-51]() (Referenced via core.py)
- [rvc/lib/tools/prerequisites_download.py:137-167]()
- [app.py:12-24]()

---

# Page: Application Entry Points

# Application Entry Points

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app.py](app.py)
- [core.py](core.py)
- [requirements.txt](requirements.txt)
- [rvc/lib/tools/launch_tensorboard.py](rvc/lib/tools/launch_tensorboard.py)
- [rvc/lib/tools/tts.py](rvc/lib/tools/tts.py)
- [tabs/settings/sections/restart.py](tabs/settings/sections/restart.py)
- [tabs/tensorboard/tensorboard.py](tabs/tensorboard/tensorboard.py)
- [tabs/train/train.py](tabs/train/train.py)

</details>



This document covers the primary entry points for the Applio voice conversion system, focusing on the two main interfaces that users and developers interact with: the command-line interface (`core.py` with `click` commands) and the web-based Gradio interface (`app.py`). These entry points serve as orchestration layers that coordinate the various subsystems of Applio, including the TensorBoard monitoring proxy and the FastAPI-capable realtime interface.

## Overview

Applio provides two primary entry points for user interaction, both utilizing the `core.py` logic for backend operations:

| Entry Point | File | Purpose | Interface Type |
|-------------|------|---------|----------------|
| Command Line | `core.py` | Direct programmatic access and automation | CLI (Click) |
| Web Interface | `app.py` | Interactive GUI for end users | Gradio web application |
| Realtime API | `app.py --client` | Low-latency audio streaming | FastAPI / WebSockets |

Both entry points ultimately delegate to the same underlying systems but provide different interaction paradigms suited to different use cases.

## Command-Line Interface (core.py)

The `core.py` file serves as the main command-line orchestrator. It uses the `click` library to expose internal pipelines as terminal commands, allowing for headless execution and scripting.

### Core Orchestration Functions

The file exposes several key orchestration functions that handle different aspects of the voice conversion pipeline:

```mermaid
graph TB
    CLI["core.py (Click CLI)"] --> Commands["@click.group()"]
    
    Commands --> InferCmd["infer"]
    Commands --> BatchCmd["batch_infer"] 
    Commands --> TTSCmd["tts"]
    Commands --> TrainCmd["train"]
    Commands --> PreprocCmd["preprocess"]
    Commands --> ExtractCmd["extract"]
    
    InferCmd --> RunInfer["run_infer_script()"]
    BatchCmd --> RunBatch["run_batch_infer_script()"]
    TTSCmd --> RunTTS["run_tts_script()"]
    TrainCmd --> RunTrain["run_train_script()"]
    PreprocCmd --> RunPreproc["run_preprocess_script()"]
    ExtractCmd --> RunExtract["run_extract_script()"]
    
    RunInfer --> VoiceConv["import_voice_converter()"]
    RunBatch --> VoiceConv
    
    VoiceConv --> VCClass["VoiceConverter.convert_audio()"]
```
Sources: [core.py:6-22](), [core.py:55-183](), [core.py:185-230]()

### Key Import and Initialization Functions

The core module provides several cached import functions that serve as lazy-loading mechanisms for expensive components to improve CLI startup time:

- `import_voice_converter()`: Returns a cached `VoiceConverter` instance [core.py:41-45]().
- `get_config()`: Returns a cached `Config` instance for system-wide settings [core.py:48-52]().
- `load_voices_data()`: Loads the `tts_voices.json` catalog for edge-tts integration [core.py:29-34]().

### Primary Operation Functions

Each major operation in Applio is exposed through dedicated functions that wrap the underlying RVC library:

| Function | Purpose | Implementation Detail |
|----------|---------|-----------------------|
| `run_infer_script` | Single audio conversion | Calls `VoiceConverter.convert_audio` [core.py:178]() |
| `run_batch_infer_script` | Folder-to-folder conversion | Iterates files and calls `convert_audio` [core.py:185-230]() |
| `run_train_script` | Model training | Spawns training subprocesses [tabs/train/train.py:15]() |
| `run_preprocess_script` | Dataset preparation | Handles audio slicing and normalization [tabs/train/train.py:13]() |
| `run_extract_script` | Feature extraction | Executes F0 and embedding extraction [tabs/train/train.py:11]() |

Sources: [core.py:55-115](), [tabs/train/train.py:10-16]()

## Web Interface (app.py)

The `app.py` file implements the Gradio-based web interface, organizing functionality into tabs and providing an interactive GUI.

### Application Architecture and Initialization

Before launching the UI, `app.py` performs several environment checks and patches:
1. **Config Validation**: Creates `config.json` from `config_template.json` if missing [app.py:12-20]().
2. **Platform Setup**: Executes `platform_config()` for OS-specific optimizations [app.py:22-24]().
3. **Gradio Patches**: Overrides `gr.Number.preprocess` to handle invalid values and precision [app.py:83-92]().
4. **Prerequisites**: Runs `run_prerequisites_script` to ensure models like HiFi-GAN are present [app.py:114-120]().

```mermaid
graph TB
    AppEntry["app.py Entry Point"] --> Init["Environment Setup"]
    Init --> Zluda["rvc.lib.zluda (AMD Support)"]
    Init --> TabsLoad["Import Tab Modules"]
    
    TabsLoad --> GradioApp["gr.Blocks(title='Applio')"]
    
    GradioApp --> InferTab["inference_tab()"]
    GradioApp --> TrainTab["train_tab()"]
    GradioApp --> TTSTab["tts_tab()"]
    GradioApp --> RealtimeTab["realtime_tab()"]
    GradioApp --> TBTab["tensorboard_tab()"]
    
    RealtimeTab --> ClientMode{"client_mode?"}
    ClientMode -- Yes --> JS["Inject main.js"]
    
    GradioApp --> Launch["Applio.launch()"]
```
Sources: [app.py:98-111](), [app.py:146-211](), [app.py:220-242]()

### Specialized Entry Points

#### TensorBoard Proxy
Applio includes an integrated TensorBoard viewer. The backend is managed by `rvc/lib/tools/launch_tensorboard.py`, which starts a TensorBoard instance in a background thread [rvc/lib/tools/launch_tensorboard.py:37-40](). The UI then embeds this via an `iframe` pointing to the `/tensorboard/` path prefix [tabs/tensorboard/tensorboard.py:14]().

#### Realtime API (Client Mode)
When started with the `--client` flag, `app.py` enables the realtime processing interface [app.py:57-59](). This mode mounts the FastAPI-based realtime API and injects `main.js` into the Gradio frontend to handle WebSocket communication for low-latency audio streaming [app.py:152-162]().

## Entry Point Integration and Data Flow

The web interface serves as a GUI wrapper around the logic defined in `core.py` and the `rvc/` library.

### Unified Data Flow Diagram

This diagram associates system operations with their specific code entities across the UI and Core layers.

```mermaid
graph TD
    subgraph "User Interface (tabs/)"
        UI_Inf["inference_tab()"]
        UI_Train["train_tab()"]
        UI_TTS["tts_tab()"]
    end

    subgraph "Core Orchestration (core.py)"
        Core_Inf["run_infer_script()"]
        Core_Train["run_train_script()"]
        Core_TTS["run_tts_script()"]
    end

    subgraph "RVC Engine (rvc/)"
        VC["VoiceConverter.convert_audio()"]
        TrainProc["rvc.train.process"]
        TTSProc["rvc.lib.tools.tts.py"]
    end

    UI_Inf -- "calls" --> Core_Inf
    UI_Train -- "calls" --> Core_Train
    UI_TTS -- "calls" --> Core_TTS

    Core_Inf -- "executes" --> VC
    Core_Train -- "spawns" --> TrainProc
    Core_TTS -- "runs" --> TTSProc
```
Sources: [tabs/train/train.py:10-16](), [app.py:101-111](), [core.py:177-178](), [rvc/lib/tools/tts.py:8-29]()

### Process Management
For long-running tasks like training and inference, Applio tracks process IDs (PIDs) to allow for clean termination:
- **Training**: PIDs are stored in the model's `config.json` within the `logs/` directory [tabs/settings/sections/restart.py:15-21]().
- **Inference**: PIDs are tracked in `assets/infer_pid.txt` [tabs/settings/sections/restart.py:53-56]().
- **Restart**: The `restart_applio()` function uses `os.execl` to replace the current process with a fresh instance [tabs/settings/sections/restart.py:77-83]().

Sources: [tabs/settings/sections/restart.py:11-83]()

---

# Page: Voice Conversion Engine

# Voice Conversion Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core.py](core.py)
- [rvc/infer/infer.py](rvc/infer/infer.py)
- [rvc/infer/pipeline.py](rvc/infer/pipeline.py)
- [rvc/lib/predictors/f0.py](rvc/lib/predictors/f0.py)
- [tabs/train/train.py](tabs/train/train.py)

</details>



This document covers the core voice conversion engine that performs the actual audio-to-audio transformation in Applio. The voice conversion engine is responsible for loading trained models, processing input audio, and generating converted speech output using neural networks.

For information about training models, see [Training System](#4). For details about the user interface components, see [User Interface](#7). For audio preprocessing and feature extraction during training, see [Audio Processing Pipeline](#3.4).

## Overview

The voice conversion engine consists of two primary components: the `VoiceConverter` class which orchestrates the conversion process, and the `Pipeline` class which handles the low-level neural network inference and audio processing. The engine supports both single file and batch processing, various pitch extraction methods, and extensive post-processing effects.

### System Architecture Diagram

```mermaid
graph TB
    subgraph "High-Level Orchestration"
        CORE["core.py<br/>run_infer_script()"]
        UI_INFER["tabs/inference/inference.py"]
        UI_TTS["tabs/tts/tts.py"]
    end
    
    subgraph "Voice Conversion Engine"
        VC["VoiceConverter<br/>rvc/infer/infer.py"]
        PIPELINE["Pipeline<br/>rvc/infer/pipeline.py"]
    end
    
    subgraph "Supporting Components"
        UTILS["rvc/lib/utils.py<br/>load_audio_infer()"]
        SPLIT["rvc/lib/tools/split_audio.py<br/>process_audio()"]
        SYNTH["rvc/lib/algorithm/synthesizers.py"]
    end
    
    subgraph "Models & Data"
        HUBERT["HuBERT Models<br/>Embeddings"]
        GENERATOR["Generator Networks<br/>.pth files"]
        INDEX["FAISS Index<br/>.index files"]
    end
    
    UI_INFER --> CORE
    UI_TTS --> CORE
    CORE --> VC
    VC --> PIPELINE
    VC --> UTILS
    VC --> SPLIT
    PIPELINE --> SYNTH
    PIPELINE --> HUBERT
    PIPELINE --> GENERATOR
    PIPELINE --> INDEX
```
Sources: [core.py:55-182](), [rvc/infer/infer.py:40-61](), [rvc/infer/pipeline.py:165-199]()

## Core Components

### VoiceConverter Class
Defined in [rvc/infer/infer.py:40-61](), the `VoiceConverter` class serves as the primary interface for voice conversion operations. It manages model lifecycle, coordinates audio processing, and handles both single and batch conversion requests.

| Component | Type | Purpose | Key Methods |
|-----------|------|---------|-------------|
| `VoiceConverter` | Class | Main conversion orchestrator | `convert_audio()`, `convert_audio_batch()`, `get_vc()` |
| `hubert_model` | Model | Speaker embedding extraction | Loaded via `load_hubert()` |
| `net_g` | Model | Generator network for synthesis | Loaded in `setup_network()` |
| `vc` | Pipeline | Low-level conversion pipeline | Created in `setup_vc_instance()` |

**Key Responsibilities:**
- **Model Management**: Loading and caching HuBERT embedder models and generator networks via `get_vc()` [rvc/infer/infer.py:415-442]().
- **Audio Processing**: Input/output handling, format conversion [rvc/infer/infer.py:95-127](), and noise reduction [rvc/infer/infer.py:75-93]().
- **Workflow Coordination**: Orchestrating the conversion pipeline and post-processing effects [rvc/infer/infer.py:129-191]().
- **Resource Management**: GPU memory management and model cleanup via `cleanup_model()` [rvc/infer/infer.py:488]().

```mermaid
graph LR
    subgraph "VoiceConverter Workflow"
        INPUT["Audio Input<br/>load_audio_infer()"]
        LOAD_MODEL["Model Loading<br/>get_vc()"]
        LOAD_HUBERT["HuBERT Loading<br/>load_hubert()"]
        SPLIT_CHECK{"Split Audio?"}
        PROCESS_CHUNKS["process_audio()<br/>Split into chunks"]
        CONVERT["Pipeline Conversion<br/>vc.pipeline()"]
        MERGE["merge_audio()<br/>Combine chunks"]
        POST_PROCESS["Post Processing<br/>Effects & Cleanup"]
        OUTPUT["Audio Output<br/>Format conversion"]
    end
    
    INPUT --> LOAD_MODEL
    LOAD_MODEL --> LOAD_HUBERT
    LOAD_HUBERT --> SPLIT_CHECK
    SPLIT_CHECK -->|Yes| PROCESS_CHUNKS
    SPLIT_CHECK -->|No| CONVERT
    PROCESS_CHUNKS --> CONVERT
    CONVERT --> MERGE
    MERGE --> POST_PROCESS
    POST_PROCESS --> OUTPUT
```
Sources: [rvc/infer/infer.py:193-347](), [rvc/lib/tools/split_audio.py:30-30]()

### Pipeline Class
Defined in [rvc/infer/pipeline.py:165-199](), the `Pipeline` class handles the neural network inference and low-level audio processing operations. It manages F0 extraction, feature processing, and the actual voice conversion through trained models.

**Core Pipeline Operations:**

| Operation | Method | Purpose | F0 Methods Supported |
|-----------|--------|---------|---------------------|
| F0 Extraction | `get_f0()` | Fundamental frequency estimation | `crepe`, `rmvpe`, `fcpe`, `hybrid` |
| Voice Conversion | `voice_conversion()` | Neural network inference | Uses quantized F0 + speaker embeddings |
| Audio Processing | `AudioProcessor.change_rms()` | RMS level adjustment | Volume envelope blending |
| Autotune | `Autotune.autotune_f0()` | Pitch correction | Snap to chromatic grid |

```mermaid
graph TB
    subgraph "F0 Extraction Methods"
        CREPE["CREPE.get_f0()<br/>rvc/lib/predictors/f0.py"]
        RMVPE["RMVPE.get_f0()<br/>rvc/lib/predictors/f0.py"]
        FCPE["FCPE.get_f0()<br/>rvc/lib/predictors/f0.py"]
        HYBRID["Pipeline.get_f0_hybrid()<br/>Median combination"]
    end
    
    subgraph "Voice Conversion Core"
        F0_PROCESS["F0 Processing<br/>Pitch shift & quantization"]
        EMBEDDINGS["Speaker Embeddings<br/>HuBERT features"]
        INDEX_LOOKUP["Index Retrieval<br/>FAISS similarity search"]
        SYNTHESIS["Neural Synthesis<br/>Synthesizer forward"]
    end
    
    subgraph "Audio Processing"
        RMS["RMS Adjustment<br/>AudioProcessor.change_rms()"]
        AUTOTUNE["Autotune<br/>Autotune.autotune_f0()"]
        PROTECT["Protection<br/>Preserve consonants"]
    end
    
    CREPE --> F0_PROCESS
    RMVPE --> F0_PROCESS  
    FCPE --> F0_PROCESS
    HYBRID --> F0_PROCESS
    
    F0_PROCESS --> SYNTHESIS
    EMBEDDINGS --> INDEX_LOOKUP
    INDEX_LOOKUP --> SYNTHESIS
    SYNTHESIS --> RMS
    RMS --> AUTOTUNE
    AUTOTUNE --> PROTECT
```
Sources: [rvc/infer/pipeline.py:200-340](), [rvc/lib/predictors/f0.py:10-89](), [rvc/infer/pipeline.py:35-82]()

## Voice Conversion Workflow

### Single Audio Conversion
The `convert_audio()` method in `VoiceConverter` [rvc/infer/infer.py:193-347]() implements the main conversion workflow:

1.  **Model Loading**: Load generator network and HuBERT embedder if not cached via `get_vc()` [rvc/infer/infer.py:203]().
2.  **Audio Preprocessing**: Load audio at 16kHz, normalize amplitude [rvc/infer/infer.py:227]().
3.  **Audio Segmentation**: Optionally split long audio into chunks using `process_audio()` [rvc/infer/infer.py:255]().
4.  **Conversion Processing**: Run each chunk through `self.vc.pipeline()` [rvc/infer/infer.py:262]().
5.  **Post-processing**: Apply noise reduction [rvc/infer/infer.py:317](), audio effects [rvc/infer/infer.py:325](), and format conversion [rvc/infer/infer.py:339]().

### Batch Processing
The `convert_audio_batch()` method [rvc/infer/infer.py:349-413]() processes multiple audio files in a directory:
- **File Discovery**: Scan input directory for supported audio formats [rvc/infer/infer.py:365-373]().
- **Iterative Processing**: Apply single conversion workflow to each file [rvc/infer/infer.py:383-404]().
- **Error Handling**: Continue processing remaining files if one fails [rvc/infer/infer.py:406-409]().

Sources: [core.py:185-316](), [rvc/infer/infer.py:349-413]()

## Audio Processing Pipeline

### F0 Extraction Methods
Multiple pitch extraction algorithms are supported in `Pipeline.get_f0()` [rvc/infer/pipeline.py:200-282]():

| Method | Implementation | Characteristics |
|--------|---------------|-----------------|
| `crepe` | `CREPE.get_f0()` | High accuracy, slower [rvc/lib/predictors/f0.py:25-56]() |
| `rmvpe` | `RMVPE.get_f0()` | Balanced speed/accuracy (Default) [rvc/lib/predictors/f0.py:10-23]() |
| `fcpe` | `FCPE.get_f0()` | Fast, specialized for certain voices [rvc/lib/predictors/f0.py:59-89]() |

### Voice Conversion Process
The core `Pipeline.pipeline()` method [rvc/infer/pipeline.py:406-493]() implements the neural network inference:
1.  **Feature Extraction**: Process audio through HuBERT embedder model.
2.  **Speaker Embedding Retrieval**: Use FAISS index to find similar speaker features if an index is provided [rvc/infer/pipeline.py:428-444]().
3.  **Feature Interpolation**: Blend original and retrieved features based on `index_rate`.
4.  **Neural Synthesis**: Generate output audio using the `Synthesizer` generator network [rvc/infer/pipeline.py:476-487]().

Sources: [rvc/infer/pipeline.py:406-493](), [rvc/lib/algorithm/synthesizers.py:1-100]()

## Model Management

### Model Loading Strategy
The `VoiceConverter` implements efficient model caching and loading:
- **Lazy Loading**: Models are loaded only when needed via `get_vc()` [rvc/infer/infer.py:415-442]().
- **Caching**: Previously loaded models are retained in `self.loaded_model` [rvc/infer/infer.py:417]().
- **Checkpoint Handling**: `load_model()` loads PyTorch `.pth` files [rvc/infer/infer.py:444-463]().

### Model Components

| Component | File Type | Purpose | Loading Method |
|-----------|-----------|---------|----------------|
| Generator Network | `.pth` | Neural synthesis | `setup_network()` [rvc/infer/infer.py:465-472]() |
| FAISS Index | `.index` | Speaker embedding search | Loaded in Pipeline [rvc/infer/pipeline.py:428]() |
| HuBERT Embedder | `.bin` | Feature extraction | `load_hubert()` [rvc/infer/infer.py:63-74]() |

Sources: [rvc/infer/infer.py:415-488](), [rvc/lib/utils.py:29-29]()

## Integration Points

### Entry Points
- **`core.py`**: Provides `run_infer_script()` [core.py:55-182]() and `run_batch_infer_script()` [core.py:185-316]() functions.
- **`import_voice_converter()`**: Factory function that creates cached `VoiceConverter` instances [core.py:41-45]().

### Post-Processing Effects
The engine supports extensive audio effects through the `post_process_audio()` method [rvc/infer/infer.py:129-191]() using the Pedalboard library:
- **Reverb**: `room_size`, `damping`, `wet/dry` [rvc/infer/infer.py:135-144]().
- **Limiter**: `threshold_db`, `release_ms` [rvc/infer/infer.py:148-153]().
- **Compressor**: `threshold`, `ratio`, `attack/release` [rvc/infer/infer.py:172-182]().

Sources: [core.py:38-42](), [rvc/infer/infer.py:129-191](), [tabs/train/train.py:10-16]()

---

# Page: Neural Network Components

# Neural Network Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rvc/lib/algorithm/attentions.py](rvc/lib/algorithm/attentions.py)
- [rvc/lib/algorithm/discriminators.py](rvc/lib/algorithm/discriminators.py)
- [rvc/lib/algorithm/encoders.py](rvc/lib/algorithm/encoders.py)
- [rvc/lib/algorithm/generators/__init__.py](rvc/lib/algorithm/generators/__init__.py)
- [rvc/lib/algorithm/generators/hifigan.py](rvc/lib/algorithm/generators/hifigan.py)
- [rvc/lib/algorithm/generators/hifigan_mrf.py](rvc/lib/algorithm/generators/hifigan_mrf.py)
- [rvc/lib/algorithm/generators/hifigan_nsf.py](rvc/lib/algorithm/generators/hifigan_nsf.py)
- [rvc/lib/algorithm/generators/refinegan.py](rvc/lib/algorithm/generators/refinegan.py)
- [rvc/lib/algorithm/modules.py](rvc/lib/algorithm/modules.py)
- [rvc/lib/algorithm/normalization.py](rvc/lib/algorithm/normalization.py)
- [rvc/lib/algorithm/residuals.py](rvc/lib/algorithm/residuals.py)
- [rvc/lib/algorithm/synthesizers.py](rvc/lib/algorithm/synthesizers.py)
- [rvc/lib/tools/pretrained_selector.py](rvc/lib/tools/pretrained_selector.py)
- [rvc/lib/zluda.py](rvc/lib/zluda.py)

</details>



This page provides a comprehensive overview of the neural network architectures and components used in Applio's voice conversion system. It covers the core models, generators, discriminators, encoders, and building blocks that form the foundation of the RVC (Retrieval-based Voice Conversion) architecture.

For information about the training process that uses these components, see [Training System](). For details about how these models are used during inference, see [Inference System]().

## Architecture Overview

The Applio voice conversion system is built around a variational autoencoder (VAE) architecture with flow-based modeling and multiple generator options. The core orchestration happens through the `Synthesizer` class, which coordinates various neural network components.

### System Architecture Diagram

```mermaid
graph TB
    subgraph "Input Processing"
        PhoneSeq["phone: Phoneme Sequence"]
        F0Input["pitch/nsff0: F0 Sequence"]
        AudioInput["y: Audio Spectrogram"]
    end
    
    subgraph "Synthesizer Core"
        SynthClass["Synthesizer"]
        EmbG["emb_g: Speaker Embedding"]
    end
    
    subgraph "Encoder Components"
        TextEnc["enc_p: TextEncoder"]
        PostEnc["enc_q: PosteriorEncoder"]
    end
    
    subgraph "Flow Component"
        FlowModel["flow: ResidualCouplingBlock"]
    end
    
    subgraph "Generator Options"
        HiFiGAN["HiFiGANGenerator"]
        HiFiGANNSF["HiFiGANNSFGenerator"]
        HiFiGANMRF["HiFiGANMRFGenerator"] 
        RefineGAN["RefineGANGenerator"]
    end
    
    subgraph "Output"
        AudioOut["Generated Audio Waveform"]
    end
    
    PhoneSeq --> TextEnc
    F0Input --> TextEnc
    AudioInput --> PostEnc
    
    TextEnc --> SynthClass
    PostEnc --> SynthClass
    EmbG --> SynthClass
    
    SynthClass --> FlowModel
    FlowModel --> HiFiGAN
    FlowModel --> HiFiGANNSF
    FlowModel --> HiFiGANMRF
    FlowModel --> RefineGAN
    
    HiFiGAN --> AudioOut
    HiFiGANNSF --> AudioOut
    HiFiGANMRF --> AudioOut
    RefineGAN --> AudioOut
```

Sources: [rvc/lib/algorithm/synthesizers.py:12-183]()

## Generator Components

The system supports multiple generator architectures, each with different characteristics and capabilities. The choice of generator is configurable through the `vocoder` parameter [rvc/lib/algorithm/synthesizers.py:62]().

### Generator Selection Logic

| Generator Type | F0 Required | Key Features |
|---|---|---|
| `HiFiGANGenerator` | No | Basic HiFi-GAN without pitch conditioning [rvc/lib/algorithm/synthesizers.py:127-135]() |
| `HiFiGANNSFGenerator` | Yes | Neural Source Filter with harmonic generation [rvc/lib/algorithm/synthesizers.py:108-118]() |
| `HiFiGANMRFGenerator` | Yes | Multi-Receptive Field blocks for improved quality [rvc/lib/algorithm/synthesizers.py:86-97]() |
| `RefineGANGenerator` | Yes | Sine-based harmonic modeling with refinement [rvc/lib/algorithm/synthesizers.py:98-106]() |

### Generator Architecture Diagram

```mermaid
graph TB
    subgraph "HiFiGANNSFGenerator"
        NSF_PreConv["conv_pre: Initial Conv1d"]
        NSF_Source["m_source: SourceModuleHnNSF"]
        NSF_Ups["ups: ConvTranspose1d Layers"]
        NSF_ResBlocks["resblocks: ResBlock Array"]
        NSF_PostConv["conv_post: Final Conv1d"]
    end
    
    subgraph "HiFiGANMRFGenerator"
        MRF_PreConv["conv_pre: Initial Conv1d"]
        MRF_Source["m_source: SourceModuleHnNSF"]
        MRF_Ups["upsamples: ConvTranspose1d Layers"]
        MRF_Blocks["mrfs: MRFBlock Arrays"]
        MRF_PostConv["conv_post: Final Conv1d"]
    end
    
    subgraph "RefineGANGenerator"
        RG_SineGen["m_source: SineGenerator"]
        RG_PreConv["pre_conv: F0 Processing"]
        RG_MelConv["mel_conv: Mel Processing"]
        RG_UpsampleBlocks["upsample_blocks: Upsample Layers"]
        RG_ParallelRes["upsample_conv_blocks: ParallelResBlock Array"]
        RG_PostConv["conv_post: Final Conv1d"]
    end
    
    subgraph "Input/Output"
        MelInput["x: Mel Spectrogram"]
        F0Input["f0: Fundamental Frequency"]
        GlobalCond["g: Global Conditioning"]
        AudioOutput["Generated Audio"]
    end
    
    MelInput --> NSF_PreConv
    F0Input --> NSF_Source
    GlobalCond --> NSF_PreConv
    
    MelInput --> MRF_PreConv
    F0Input --> MRF_Source
    GlobalCond --> MRF_PreConv
    
    MelInput --> RG_MelConv
    F0Input --> RG_SineGen
    GlobalCond --> RG_MelConv
    
    NSF_PreConv --> NSF_Ups
    NSF_Source --> NSF_Ups
    NSF_Ups --> NSF_ResBlocks
    NSF_ResBlocks --> NSF_PostConv
    NSF_PostConv --> AudioOutput
    
    MRF_PreConv --> MRF_Ups
    MRF_Source --> MRF_Ups
    MRF_Ups --> MRF_Blocks
    MRF_Blocks --> MRF_PostConv
    MRF_PostConv --> AudioOutput
    
    RG_SineGen --> RG_PreConv
    RG_PreConv --> RG_UpsampleBlocks
    RG_MelConv --> RG_UpsampleBlocks
    RG_UpsampleBlocks --> RG_ParallelRes
    RG_ParallelRes --> RG_PostConv
    RG_PostConv --> AudioOutput
```

Sources: [rvc/lib/algorithm/generators/hifigan_nsf.py:55-172](), [rvc/lib/algorithm/generators/hifigan_mrf.py:223-300](), [rvc/lib/algorithm/generators/refinegan.py:268-451](), [rvc/lib/algorithm/generators/hifigan.py:11-113]()

### Harmonic Source Generation

All F0-conditioned generators use harmonic source modules to generate excitation signals based on fundamental frequency:

- **`SineGenerator`**: Generates sine waves with harmonics and noise modulation [rvc/lib/algorithm/generators/refinegan.py:180-214]().
- **`SourceModuleHnNSF`**: Combines harmonic generation with neural filtering [rvc/lib/algorithm/generators/hifigan_nsf.py:14-53]().

Key components:
- `_f02sine()`: Converts F0 to sine wave phases [rvc/lib/algorithm/generators/hifigan_mrf.py:129-157]().
- `_f02uv()`: Generates voiced/unvoiced masks based on a threshold [rvc/lib/algorithm/generators/hifigan_mrf.py:117-127]().
- Harmonic multiplication for overtone generation [rvc/lib/algorithm/generators/hifigan_mrf.py:161-166]().

Sources: [rvc/lib/algorithm/generators/refinegan.py:180-266](), [rvc/lib/algorithm/generators/hifigan_mrf.py:86-221](), [rvc/lib/algorithm/generators/hifigan_nsf.py:14-53]()

## Discriminator Components

The training process uses a multi-period discriminator architecture that operates on both time-domain and frequency-domain features [rvc/lib/algorithm/discriminators.py:10-22]().

### Discriminator Architecture

```mermaid
graph TB
    subgraph "MultiPeriodDiscriminator"
        MPD["MultiPeriodDiscriminator"]
        DS["DiscriminatorS: Scale Discriminator"]
        DP2["DiscriminatorP: Period=2"]
        DP3["DiscriminatorP: Period=3"]
        DP5["DiscriminatorP: Period=5"]
        DP7["DiscriminatorP: Period=7"]
        DP11["DiscriminatorP: Period=11"]
        DP17["DiscriminatorP: Period=17"]
        DP23["DiscriminatorP: Period=23"]
        DP37["DiscriminatorP: Period=37"]
    end
    
    subgraph "Input"
        RealAudio["y: Real Audio"]
        FakeAudio["y_hat: Generated Audio"]
    end
    
    subgraph "Output"
        RealScores["y_d_rs: Real Audio Scores"]
        FakeScores["y_d_gs: Fake Audio Scores"]
        RealFeatures["fmap_rs: Real Feature Maps"]
        FakeFeatures["fmap_gs: Fake Feature Maps"]
    end
    
    RealAudio --> DS
    RealAudio --> DP2
    RealAudio --> DP3
    RealAudio --> DP5
    RealAudio --> DP7
    RealAudio --> DP11
    RealAudio --> DP17
    RealAudio --> DP23
    RealAudio --> DP37
    
    FakeAudio --> DS
    FakeAudio --> DP2
    FakeAudio --> DP3
    FakeAudio --> DP5
    FakeAudio --> DP7
    FakeAudio --> DP11
    FakeAudio --> DP17
    FakeAudio --> DP23
    FakeAudio --> DP37
    
    DS --> RealScores
    DS --> FakeScores
    DS --> RealFeatures
    DS --> FakeFeatures
    
    DP2 --> RealScores
    DP3 --> RealScores
    DP5 --> RealScores
    DP7 --> RealScores
    DP11 --> RealScores
    DP17 --> RealScores
    DP23 --> RealScores
    DP37 --> RealScores
```

### Discriminator Types

**`DiscriminatorS` (Scale Discriminator)**:
- Operates on full-resolution audio [rvc/lib/algorithm/discriminators.py:69-76]().
- Uses 1D convolutions with grouping [rvc/lib/algorithm/discriminators.py:82-91]().
- Kernel sizes: [15, 41, 41, 41, 41, 5] [rvc/lib/algorithm/discriminators.py:84-89]().

**`DiscriminatorP` (Period Discriminator)**:
- Reshapes audio into 2D based on period [rvc/lib/algorithm/discriminators.py:158-161]().
- Uses 2D convolutions [rvc/lib/algorithm/discriminators.py:137-150]().
- Multiple periods: [2, 3, 5, 7, 11, 17, 23, 37] for v2 [rvc/lib/algorithm/discriminators.py:36]().

Sources: [rvc/lib/algorithm/discriminators.py:9-170]()

## Encoder Components

The system uses two main encoder architectures for different purposes in the VAE framework.

### Encoder Architecture Diagram

```mermaid
graph TB
    subgraph "TextEncoder"
        TE_PhoneEmb["emb_phone: Linear(embedding_dim, hidden_channels)"]
        TE_PitchEmb["emb_pitch: Embedding(256, hidden_channels)"]
        TE_CoreEncoder["encoder: Encoder (Transformer)"]
        TE_Proj["proj: Conv1d(hidden_channels, out_channels*2)"]
    end
    
    subgraph "PosteriorEncoder"
        PE_Pre["pre: Conv1d(in_channels, hidden_channels)"]
        PE_WaveNet["enc: WaveNet"]
        PE_Proj["proj: Conv1d(hidden_channels, out_channels*2)"]
    end
    
    subgraph "Core Encoder (Transformer)"
        Enc_Attn["attn_layers: MultiHeadAttention"]
        Enc_Norm1["norm_layers_1: LayerNorm"]
        Enc_FFN["ffn_layers: FFN"]
        Enc_Norm2["norm_layers_2: LayerNorm"]
    end
    
    subgraph "Input/Output"
        PhoneInput["phone: Phoneme Embeddings"]
        PitchInput["pitch: Pitch Sequence"]
        AudioSpec["x: Audio Spectrogram"]
        TextOut["m_p, logs_p: Text Encoding"]
        PosteriorOut["z, m_q, logs_q: Posterior Encoding"]
    end
    
    PhoneInput --> TE_PhoneEmb
    PitchInput --> TE_PitchEmb
    TE_PhoneEmb --> TE_CoreEncoder
    TE_PitchEmb --> TE_CoreEncoder
    TE_CoreEncoder --> TE_Proj
    TE_Proj --> TextOut
    
    AudioSpec --> PE_Pre
    PE_Pre --> PE_WaveNet
    PE_WaveNet --> PE_Proj
    PE_Proj --> PosteriorOut
    
    TE_CoreEncoder --> Enc_Attn
    Enc_Attn --> Enc_Norm1
    Enc_Norm1 --> Enc_FFN
    Enc_FFN --> Enc_Norm2
```

### Encoder Specifications

**`TextEncoder`**:
- Processes phoneme sequences with optional pitch information [rvc/lib/algorithm/encoders.py:88-102]().
- Supports configurable embedding dimensions (256 for v1, 768 for v2) [rvc/lib/algorithm/encoders.py:100]().
- Uses Transformer architecture with multi-head attention [rvc/lib/algorithm/encoders.py:123-125]().

**`PosteriorEncoder`**:
- Encodes audio spectrograms to latent space [rvc/lib/algorithm/encoders.py:147-159]().
- Uses WaveNet-based architecture with dilated convolutions [rvc/lib/algorithm/encoders.py:174-180]().
- Supports global conditioning via `gin_channels` [rvc/lib/algorithm/encoders.py:158]().

Sources: [rvc/lib/algorithm/encoders.py:11-208]()

## Flow-Based Components

The system uses normalizing flows to model the latent space distribution, implemented through residual coupling blocks [rvc/lib/algorithm/residuals.py:103-115]().

### Flow Architecture

```mermaid
graph TB
    subgraph "ResidualCouplingBlock"
        RCB_Flows["flows: ModuleList"]
        RCB_Coupling1["ResidualCouplingLayer (0)"]
        RCB_Flip1["Flip (1)"]
        RCB_Coupling2["ResidualCouplingLayer (2)"]
        RCB_Flip2["Flip (3)"]
    end
    
    subgraph "ResidualCouplingLayer"
        RCL_Pre["pre: Conv1d(half_channels, hidden_channels)"]
        RCL_WaveNet["enc: WaveNet"]
        RCL_Post["post: Conv1d(hidden_channels, half_channels)"]
        RCL_Split["Split: x0, x1"]
        RCL_Transform["Affine Transform: x1 = m + x1 * exp(logs)"]
        RCL_Concat["Concatenate: [x0, x1]"]
    end
    
    subgraph "Input/Output"
        FlowInput["z: Latent Vector"]
        FlowMask["x_mask: Sequence Mask"]
        GlobalCond["g: Global Conditioning"]
        FlowOutput["Transformed Latent"]
    end
    
    FlowInput --> RCB_Coupling1
    FlowMask --> RCB_Coupling1
    GlobalCond --> RCB_Coupling1
    
    RCB_Coupling1 --> RCB_Flip1
    RCB_Flip1 --> RCB_Coupling2
    RCB_Coupling2 --> RCB_Flip2
    RCB_Flip2 --> FlowOutput
    
    RCB_Coupling1 --> RCL_Split
    RCL_Split --> RCL_Pre
    RCL_Pre --> RCL_WaveNet
    RCL_WaveNet --> RCL_Post
    RCL_Post --> RCL_Transform
    RCL_Transform --> RCL_Concat
    RCL_Concat --> RCB_Coupling1
```

### Flow Components

**`ResidualCouplingBlock`**:
- Stacks multiple coupling layers with flip operations [rvc/lib/algorithm/residuals.py:136-150]().
- Default of 4 flows (`n_flows=4`) [rvc/lib/algorithm/residuals.py:113]().
- Supports bidirectional transformation (forward/reverse) [rvc/lib/algorithm/residuals.py:151-164]().

**`ResidualCouplingLayer`**:
- Splits input into two halves [rvc/lib/algorithm/residuals.py:228-229]().
- Transforms one half based on the other using WaveNet [rvc/lib/algorithm/residuals.py:233-238]().
- Supports mean-only coupling [rvc/lib/algorithm/residuals.py:241-242]().

**`Flip`**:
- Simple channel reordering operation along the time dimension [rvc/lib/algorithm/residuals.py:87-100]().

Sources: [rvc/lib/algorithm/residuals.py:87-261]()

## Building Blocks and Utilities

### Attention Mechanisms

**`MultiHeadAttention`**:
- Supports relative positional encoding [rvc/lib/algorithm/attentions.py:56-66]().
- Optional proximal bias for local attention [rvc/lib/algorithm/attentions.py:102-104]().
- Scaled dot-product attention implementation [rvc/lib/algorithm/attentions.py:89-125]().

Sources: [rvc/lib/algorithm/attentions.py:6-243]()

### Residual Blocks

**`ResBlock` (in residuals.py)**:
- Dilated convolutions with residual connections [rvc/lib/algorithm/residuals.py:34-41]().
- Captures information at different scales due to varying dilation rates [rvc/lib/algorithm/residuals.py:72-80]().

**`ParallelResBlock` (in refinegan.py)**:
- Applies multiple residual blocks with different kernel sizes in parallel and averages the result [rvc/lib/algorithm/generators/refinegan.py:118-172]().

Sources: [rvc/lib/algorithm/residuals.py:34-85](), [rvc/lib/algorithm/generators/refinegan.py:118-179]()

### WaveNet Architecture

**`WaveNet`**:
- Dilated residual blocks as used in WaveGlow [rvc/lib/algorithm/modules.py:5-16]().
- Global conditioning support via `cond_layer` [rvc/lib/algorithm/modules.py:43-47]().
- Fused tanh-sigmoid activation via `fused_add_tanh_sigmoid_multiply` [rvc/lib/algorithm/modules.py:96-97]().

Sources: [rvc/lib/algorithm/modules.py:5-117]()

### Normalization and Acceleration

**`LayerNorm`**:
- Custom implementation for 1D sequences, transposing between channel and time dimensions [rvc/lib/algorithm/normalization.py:4-26]().

**`AdaIN` (Adaptive Instance Normalization)**:
- Applies a scaling factor to input based on a learnable weight, used in RefineGAN [rvc/lib/algorithm/generators/refinegan.py:89-116]().

**ZLUDA Support**:
- Applio includes specific optimizations for AMD GPUs via ZLUDA, hijacking `torch.stft` for accelerated mel-spectrogram loss calculation [rvc/lib/zluda.py:1-76]().

Sources: [rvc/lib/algorithm/normalization.py:4-26](), [rvc/lib/algorithm/generators/refinegan.py:89-116](), [rvc/lib/zluda.py:1-76]()

---

# Page: Audio Processing Pipeline

# Audio Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rvc/configs/config.py](rvc/configs/config.py)
- [rvc/infer/infer.py](rvc/infer/infer.py)
- [rvc/infer/pipeline.py](rvc/infer/pipeline.py)
- [rvc/lib/algorithm/commons.py](rvc/lib/algorithm/commons.py)
- [rvc/lib/predictors/F0Extractor.py](rvc/lib/predictors/F0Extractor.py)
- [rvc/lib/predictors/RMVPE.py](rvc/lib/predictors/RMVPE.py)
- [rvc/lib/predictors/f0.py](rvc/lib/predictors/f0.py)
- [rvc/lib/tools/prerequisites_download.py](rvc/lib/tools/prerequisites_download.py)
- [rvc/lib/tools/split_audio.py](rvc/lib/tools/split_audio.py)
- [rvc/lib/utils.py](rvc/lib/utils.py)
- [rvc/train/mel_processing.py](rvc/train/mel_processing.py)

</details>



This page documents the audio processing pipeline used throughout Applio's voice conversion system. The pipeline handles audio loading, preprocessing, F0 extraction, and audio transformations required for both training and inference operations.

For information about the core voice conversion engine, see page 3.2. For details about training system components, see page 4.

## Overview

The audio processing pipeline in Applio transforms raw audio through multiple stages for voice conversion. The pipeline handles various audio formats, performs F0 extraction, applies audio effects, and manages the complete conversion workflow from input to output.

**High-Level Audio Processing Flow**

```mermaid
graph TD
    RawAudio["Raw Audio Input<br/>Multiple formats"]
    AudioLoader["load_audio_infer()<br/>rvc/lib/utils.py"]
    F0Extractor["F0 Prediction<br/>RMVPE/CREPE/FCPE"]
    Pipeline["Pipeline.pipeline()<br/>rvc/infer/pipeline.py"]
    PostProcess["Post-processing<br/>Pedalboard & Format Conversion"]
    OutputAudio["Converted Audio Output"]
    
    RawAudio --> AudioLoader
    AudioLoader --> F0Extractor
    AudioLoader --> Pipeline
    F0Extractor --> Pipeline
    Pipeline --> PostProcess
    PostProcess --> OutputAudio
    
    subgraph "VoiceConverter Class"
        AudioLoader
        F0Extractor
        Pipeline
        PostProcess
    end
```

Sources: [rvc/infer/infer.py:40-192](), [rvc/lib/utils.py:63-96](), [rvc/lib/predictors/f0.py:1-89]()

## Audio Loading and Preprocessing

Applio provides multiple audio loading functions in `rvc/lib/utils.py` for different use cases throughout the pipeline.

### Audio Loading Functions

**Primary Audio Loading Process**

```mermaid
graph TD
    InputFile["Audio File<br/>(.wav, .flac, .mp3, .ogg, etc.)"]
    LoadAudioInfer["load_audio_infer()<br/>Main inference loader"]
    LoadAudio["load_audio()<br/>Training loader"]
    LoadAudio16k["load_audio_16k()<br/>F0/feature extraction"]
    
    SoundFileRead["sf.read()<br/>File reading"]
    MonoConvert["librosa.to_mono()<br/>Stereo to mono"]
    Resample["librosa.resample()<br/>Sample rate conversion"]
    FormantShift["StftPitchShift<br/>Optional formant shifting"]
    NumpyArray["np.array().flatten()<br/>Flattened output"]
    
    InputFile --> LoadAudioInfer
    InputFile --> LoadAudio
    InputFile --> LoadAudio16k
    
    LoadAudioInfer --> SoundFileRead
    SoundFileRead --> MonoConvert
    MonoConvert --> Resample
    Resample --> FormantShift
    FormantShift --> NumpyArray
```

### Audio Loading Specifications

| Function | Target Sample Rate | Formant Shifting | Primary Use |
|----------|-------------------|------------------|-------------|
| `load_audio_infer()` | Configurable | Optional | Voice conversion inference [rvc/lib/utils.py:63-96]() |
| `load_audio()` | Configurable | No | Training data preparation [rvc/lib/utils.py:47-61]() |
| `load_audio_16k()` | 16000 Hz | No | F0 extraction, feature extraction [rvc/lib/utils.py:37-45]() |

The `load_audio_infer()` function includes additional preprocessing options:

- **Formant Shifting**: Uses `StftPitchShift` for gender conversion effects, adjusting `quefrency` and `distortion` parameters [rvc/lib/utils.py:84-92]().
- **Error Handling**: Comprehensive exception handling with detailed error messages [rvc/lib/utils.py:94]().
- **Format Support**: Multiple audio formats via `soundfile` [rvc/lib/utils.py:73]().

Sources: [rvc/lib/utils.py:37-96]()

## F0 Prediction Pipeline

Applio supports multiple F0 (fundamental frequency) extraction methods through the `rvc/lib/predictors/f0.py` module. Each method provides different trade-offs between accuracy, speed, and resource usage.

### F0 Prediction Methods

**F0 Predictor Classes Architecture**

```mermaid
graph TD
    F0Input["Audio Input<br/>numpy array"]
    
    subgraph "F0 Predictors"
        RMVPE["RMVPE<br/>RMVPE0Predictor"]
        CREPE["CREPE<br/>torchcrepe backend"]
        FCPE["FCPE<br/>torchfcpe backend"]
    end
    
    F0Input --> RMVPE
    F0Input --> CREPE
    F0Input --> FCPE
    
    F0Output["F0 Output<br/>pitch contour array"]
    
    RMVPE --> F0Output
    CREPE --> F0Output
    FCPE --> F0Output
```

### F0 Method Specifications

| Method | Model File | Device Support | Special Features |
|---------|------------|----------------|------------------|
| `RMVPE` | `rmvpe.pt` | CPU/GPU | Robust deep-learning based predictor [rvc/lib/predictors/f0.py:10-23]() |
| `CREPE` | Built-in torchcrepe | CPU/GPU | High accuracy, uses `torchcrepe.predict` [rvc/lib/predictors/f0.py:25-57]() |
| `FCPE` | `fcpe.pt` | CPU/GPU | Fast Content-based Pitch Estimator [rvc/lib/predictors/f0.py:59-89]() |

### F0 Processing Implementation

The `Pipeline.get_f0()` method in `rvc/infer/pipeline.py` handles F0 extraction with additional processing:

- **Pitch shifting**: Adjusts key by applying `pow(2, pitch / 12)` to the F0 contour [rvc/infer/pipeline.py:249]().
- **Autotune**: Snaps frequencies to the closest musical note using a pre-defined `note_dict` [rvc/infer/pipeline.py:151-162]().
- **Proposed pitch**: Automatic pitch adjustment based on a threshold (default 155.0) [rvc/infer/pipeline.py:255-263]().
- **Butterworth Filter**: A high-pass filter (48Hz cutoff, 5th order) is applied to the signal before F0 extraction to remove low-frequency noise [rvc/infer/pipeline.py:22-27]().

Sources: [rvc/lib/predictors/f0.py:1-89](), [rvc/infer/pipeline.py:22-27](), [rvc/infer/pipeline.py:85-162](), [rvc/infer/pipeline.py:200-299]()

## Voice Conversion Pipeline

The core voice conversion is handled by the `Pipeline` class in `rvc/infer/pipeline.py`, which orchestrates F0 extraction, feature processing, and audio synthesis.

### RMS Level Adjustment

The `AudioProcessor.change_rms()` method provides volume envelope blending between source and target audio using linear interpolation and `librosa.feature.rms` [rvc/infer/pipeline.py:35-82]().

```python
# RMS adjustment process
rms1 = librosa.feature.rms(source_audio)  # Source RMS
rms2 = librosa.feature.rms(target_audio)  # Target RMS
# Adjust target audio RMS based on the source audio RMS
adjusted_audio = target_audio * (torch.pow(rms1, 1 - rate) * torch.pow(rms2, rate - 1)).numpy()
```

### Pipeline Configuration

The `Pipeline` class is initialized with key parameters from the `Config` class that control audio processing [rvc/infer/pipeline.py:171-199]():

| Parameter | Purpose | Source |
|-----------|---------|--------|
| `x_pad` | Audio padding duration | `config.x_pad` |
| `x_query` | Query window size | `config.x_query` |
| `x_center` | Center window size | `config.x_center` |
| `x_max` | Maximum segment size | `config.x_max` |

Sources: [rvc/infer/pipeline.py:30-83](), [rvc/infer/pipeline.py:165-199](), [rvc/configs/config.py:25-57]()

## Training Audio Processing

The training pipeline utilizes specialized mel-spectrogram processing for the generator and discriminator.

### Mel-Spectrogram Processing

The `rvc/train/mel_processing.py` module contains functions for converting waveforms to the frequency domain using Short-Time Fourier Transform (STFT) and Mel filter banks.

- **`spectrogram_torch`**: Computes the magnitude spectrogram using a Hann window [rvc/train/mel_processing.py:9-50]().
- **`spec_to_mel_torch`**: Converts a magnitude spectrogram to a mel-spectrogram using `librosa.filters.mel` basis [rvc/train/mel_processing.py:53-78]().
- **`MultiScaleMelSpectrogramLoss`**: A loss module that computes mel-spectrograms at multiple scales (different window lengths and mel bins) to improve training stability and audio quality [rvc/train/mel_processing.py:113-187]().

Sources: [rvc/train/mel_processing.py:1-187]()

## Audio Effects and Post-Processing

The `VoiceConverter` class provides comprehensive post-processing capabilities including noise reduction, format conversion, and an audio effects chain powered by the `pedalboard` library.

### Post-Processing Pipeline

**Audio Effects Chain**

```mermaid
graph TD
    ConvertedAudio["Converted Audio<br/>From synthesis"]
    
    subgraph "VoiceConverter.post_process_audio()"
        Pedalboard["Pedalboard()<br/>Effects processor"]
        
        subgraph "Available Effects"
            Reverb["Reverb"]
            PitchShift["PitchShift"]
            Limiter["Limiter"]
            Gain["Gain"]
            Distortion["Distortion"]
            Chorus["Chorus"]
            Bitcrush["Bitcrush"]
            Clipping["Clipping"]
            Compressor["Compressor"]
            Delay["Delay"]
        end
    end
    
    NoiseReduction["remove_audio_noise()<br/>noisereduce library"]
    FormatConversion["convert_audio_format()<br/>Export to various formats"]
    FinalOutput["Final Audio Output"]
    
    ConvertedAudio --> NoiseReduction
    NoiseReduction --> Pedalboard
    Pedalboard --> Reverb
    Pedalboard --> PitchShift
    Pedalboard --> Limiter
    Pedalboard --> Gain
    Pedalboard --> Distortion
    Pedalboard --> Chorus
    Pedalboard --> Bitcrush
    Pedalboard --> Clipping
    Pedalboard --> Compressor
    Pedalboard --> Delay
    Pedalboard --> FormatConversion
    FormatConversion --> FinalOutput
```

### Noise Reduction

The `remove_audio_noise()` method uses the `noisereduce` library for spectral subtraction-based denoising with a configurable `reduction_strength` [rvc/infer/infer.py:76-92]().

### Pedalboard Effects Chain

The `post_process_audio()` method dynamically appends effects to a `Pedalboard` instance based on user-provided keyword arguments [rvc/infer/infer.py:129-192](). Effects include:
- **Reverb**: Room size, damping, and wet/dry levels [rvc/infer/infer.py:136-144]().
- **Compressor**: Threshold, ratio, attack, and release [rvc/infer/infer.py:176-182]().
- **Limiter**: Threshold and release parameters [rvc/infer/infer.py:149-153]().

### Format Conversion

The `convert_audio_format()` method handles exporting the final audio to formats like MP3 or WAV, including automatic resampling to the closest standard sample rate using `soxr_vhq` [rvc/infer/infer.py:95-127]().

Sources: [rvc/infer/infer.py:76-192]()

## Audio Splitting and Chunking

For processing long audio files, Applio provides audio splitting capabilities to divide audio into segments while maintaining quality.

### Audio Splitting Utilities

- **`process_audio`**: Splits an audio signal into segments based on a silence threshold (`top_db`) and minimum silence length [rvc/lib/tools/split_audio.py:5-26]().
- **`merge_audio`**: Recombines processed segments back into a single signal, compensating for duration differences and restoring silent gaps [rvc/lib/tools/split_audio.py:29-79]().

Sources: [rvc/lib/tools/split_audio.py:1-79]()

---

# Page: Training System

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core.py](core.py)
- [rvc/train/process/extract_index.py](rvc/train/process/extract_index.py)
- [rvc/train/process/extract_model.py](rvc/train/process/extract_model.py)
- [rvc/train/process/model_information.py](rvc/train/process/model_information.py)
- [rvc/train/train.py](rvc/train/train.py)
- [rvc/train/utils.py](rvc/train/utils.py)
- [tabs/train/train.py](tabs/train/train.py)

</details>



The Training System transforms raw audio datasets into trained voice conversion models through a comprehensive pipeline of data preprocessing, feature extraction, neural network training, and model export. The system is orchestrated through `core.py` and can be initiated via the web interface, command line, or programmatically.

The training process follows the Retrieval-based Voice Conversion (RVC) methodology, using GAN-based neural networks to learn voice conversion mappings. The system supports distributed training across multiple GPUs and includes advanced features like checkpointing and automated model export.

Sources: [core.py:491-555](), [rvc/train/train.py:1-974](), [tabs/train/train.py:1-800]()

## Training Pipeline Overview

The training system follows a sequential pipeline that processes raw audio files through multiple stages to produce trained models ready for inference.

**Training Pipeline Architecture**

```mermaid
graph TD
    subgraph "Input Data"
        RAW_AUDIO["Raw Audio Files<br/>(.wav, .mp3, .flac, etc.)"]
        CONFIG_JSON["Training Configuration<br/>config.json"]
    end
    
    subgraph "Preprocessing Stage"
        PREPROCESS_PY["PreProcess class<br/>preprocess.py"]
        SLICER["Slicer<br/>Audio segmentation"]
        SLICED_AUDIOS["sliced_audios/<br/>Training segments"]
    end
    
    subgraph "Feature Extraction Stage"
        EXTRACT_PY["FeatureInput class<br/>extract.py"]
        F0_EXTRACTION["F0 Extraction<br/>RMVPE/CREPE/FCPE"]
        EMBEDDING_EXTRACTION["Embedding Extraction<br/>ContentVec/HuBERT"]
        EXTRACTED_DIR["extracted/ directory<br/>Embeddings"]
        FILELIST["filelist.txt<br/>Training manifest"]
    end
    
    subgraph "Training Stage"
        TRAIN_PY["train.py<br/>Main training script"]
        SYNTHESIZER["Synthesizer<br/>Generator network"]
        DISCRIMINATOR["MultiPeriodDiscriminator<br/>Discriminator network"]
        CHECKPOINTS["G_*.pth & D_*.pth<br/>Model checkpoints"]
    end
    
    subgraph "Model Export Stage"
        EXTRACT_MODEL["extract_model()<br/>Model extraction"]
        EXTRACT_INDEX["extract_index.py<br/>FAISS index generation"]
        FINAL_MODEL["Final .pth model<br/>Inference-ready"]
        INDEX_FILE[".index file<br/>Feature search index"]
    end
    
    RAW_AUDIO --> PREPROCESS_PY
    CONFIG_JSON --> PREPROCESS_PY
    PREPROCESS_PY --> SLICER
    SLICER --> SLICED_AUDIOS
    
    SLICED_AUDIOS --> EXTRACT_PY
    EXTRACT_PY --> F0_EXTRACTION
    EXTRACT_PY --> EMBEDDING_EXTRACTION
    EMBEDDING_EXTRACTION --> EXTRACTED_DIR
    EXTRACTED_DIR --> FILELIST
    
    FILELIST --> TRAIN_PY
    TRAIN_PY --> SYNTHESIZER
    TRAIN_PY --> DISCRIMINATOR
    SYNTHESIZER --> CHECKPOINTS
    
    CHECKPOINTS --> EXTRACT_MODEL
    EXTRACTED_DIR --> EXTRACT_INDEX
    EXTRACT_MODEL --> FINAL_MODEL
    EXTRACT_INDEX --> INDEX_FILE
```

Sources: [rvc/train/train.py:1-974](), [rvc/train/process/extract_model.py:1-115](), [rvc/train/process/extract_index.py:1-75]()

For details on the full lifecycle and hardware management, see [Training Pipeline Overview](#4.1).

## Data Preprocessing

The preprocessing stage transforms raw audio files into training-ready segments. This stage handles audio normalization, high-pass filtering, and noise reduction before slicing the audio into smaller chunks for efficient training.

The system uses a `Slicer` utility to detect voice activity and segment audio based on silence thresholds. The processed segments are stored in the `sliced_audios/` directory within the experiment folder.

For details, see [Data Preprocessing](#4.2).

Sources: [rvc/train/train.py:105-107](), [tabs/train/train.py:160-188]()

## Feature Extraction

Feature extraction transforms audio segments into fundamental frequency (F0) curves and speaker embeddings. 

- **F0 Extraction**: Supports multiple predictors including `RMVPE`, `FCPE`, and `CREPE` to capture the melodic contour of the voice.
- **Embedding Extraction**: Uses models like `ContentVec` or `HuBERT` to extract semantic speech representations.
- **Manifest Generation**: Produces a `filelist.txt` manifest that maps audio segments to their extracted features.

For details, see [Feature Extraction](#4.3).

Sources: [rvc/train/train.py:118](), [rvc/train/process/extract_index.py:13-36]()

## Model Training Process

The core training loop is implemented in `rvc/train/train.py`. It utilizes a Generative Adversarial Network (GAN) architecture consisting of a `Synthesizer` (Generator) and a `MultiPeriodDiscriminator`.

**Core Training Code Entities**

```mermaid
classDiagram
    class TrainProcess {
        +main()
        +start()
        +run()
    }
    class TrainingLoop {
        +train_and_evaluate()
        +save_checkpoint()
        +load_checkpoint()
    }
    class DataManagement {
        +DistributedBucketSampler
        +DataLoader
        +cache_data_in_gpu
    }
    TrainProcess --> TrainingLoop : orchestrates
    TrainingLoop --> DataManagement : consumes
    TrainingLoop --> Synthesizer : updates
    TrainingLoop --> MultiPeriodDiscriminator : updates
```

The system supports multi-GPU distributed training using `torch.distributed` and `DistributedDataParallel`. Key optimizations include `cache_data_in_gpu` for faster iterations and `save_only_latest` to manage disk space by pruning old checkpoints.

For details, see [Model Training Process](#4.4).

Sources: [rvc/train/train.py:165-234](), [rvc/train/train.py:61-66](), [rvc/train/utils.py:34-123]()

## Loss Functions and Optimization

Applio employs a sophisticated loss objective to ensure high-fidelity voice cloning. The optimization process uses the `AnyPrecisionAdamW` optimizer, supporting `bf16` and `fp16` mixed precision for improved performance on modern hardware.

| Loss Category | Implementation | Purpose |
|---------------|----------------|---------|
| **Adversarial** | `discriminator_loss`, `generator_loss` | Ensures realistic waveform generation |
| **Feature** | `feature_loss` | Matches internal discriminator representations |
| **Spectral** | `MultiScaleMelSpectrogramLoss` | Ensures frequency-domain accuracy |
| **Variational** | `kl_loss` | Regularizes the latent space |

For details, see [Loss Functions and Optimization](#4.5).

Sources: [rvc/train/train.py:25-30](), [rvc/train/train.py:90-101](), [rvc/train/losses.py]()

## Model Finalization and Indexing

Once training is complete, the model must be finalized for inference. This involves two critical steps:

1. **Model Extraction**: The `extract_model` function strips training-specific gradients and optimizer states, producing a lightweight `.pth` file containing only the generator weights and necessary metadata.
2. **Index Generation**: The `extract_index.py` script uses the `FAISS` library to create a retrieval index. It clusters extracted features using `MiniBatchKMeans` to enable efficient feature matching during voice conversion.

Sources: [rvc/train/process/extract_model.py:27-115](), [rvc/train/process/extract_index.py:49-75](), [rvc/train/process/model_information.py:15-47]()

---

# Page: Training Pipeline Overview

# Training Pipeline Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core.py](core.py)
- [rvc/train/process/extract_index.py](rvc/train/process/extract_index.py)
- [rvc/train/process/extract_model.py](rvc/train/process/extract_model.py)
- [rvc/train/process/model_information.py](rvc/train/process/model_information.py)
- [rvc/train/train.py](rvc/train/train.py)
- [rvc/train/utils.py](rvc/train/utils.py)
- [tabs/train/train.py](tabs/train/train.py)

</details>



This document provides a comprehensive overview of Applio's training system, covering the complete pipeline from raw audio data to trained voice conversion models. The training process consists of several sequential stages: preprocessing, feature extraction, model training, and index generation.

## Training Workflow Overview

The training pipeline follows a multi-stage approach orchestrated through the `core.py` module and the Gradio web UI in `tabs/train/train.py`. The process begins with a terms-of-use enforcement gate before proceeding through the four-stage lifecycle.

```mermaid
graph TD
    Input["`Raw Audio Files
    Dataset`"] --> TermsGate["`enforce_terms Gate
    tabs/train/train.py:465`"]
    
    TermsGate --> Preprocess["`run_preprocess_script()
    core.py:414`"]
    
    Preprocess --> SlicedAudio["`logs/{model_name}/sliced_audios/
    Segmented Audio`"]
    
    SlicedAudio --> Extract["`run_extract_script()
    core.py:453`"]
    
    Extract --> Features["`logs/{model_name}/f0/
    logs/{model_name}/extracted/`"]
    
    Features --> TrainSubprocess["`subprocess.run('rvc/train/train.py')
    core.py:516`"]
    
    TrainSubprocess --> Checkpoints["`logs/{model_name}/G_*.pth
    logs/{model_name}/D_*.pth`"]
    
    Checkpoints --> IndexGen["`run_index_script()
    core.py:559`"]
    
    IndexGen --> FinalOutput["`Final Model + Index
    *.pth + *.index`"]
```

**Training Pipeline Orchestration**

The orchestration is primarily managed by `run_train_script()` in [core.py:491-555](), which coordinates the initiation of `rvc/train/train.py`. The UI frontend in [tabs/train/train.py:438-518]() provides the parameters for these scripts, including sample rate, vocoder choice, and hardware utilization.

Sources: [core.py:491-555](), [tabs/train/train.py:438-518](), [core.py:414-449](), [core.py:453-487]()

## Core Training Components

The training system is built around several key modules that handle data loading, model definition, and training orchestration:

```mermaid
graph TB
    subgraph "Data Pipeline"
        Loader["`TextAudioLoader
        (via rvc/train/train.py:352)`"]
        Collate["`TextAudioCollate
        (via rvc/train/train.py:374)`"]
        Sampler["`DistributedBucketSampler
        (via rvc/train/train.py:381)`"]
    end
    
    subgraph "Neural Networks"
        NetG["`Synthesizer (Generator)
        rvc/train/train.py:415`"]
        NetD["`MultiPeriodDiscriminator
        rvc/train/train.py:421`"]
    end
    
    subgraph "Training Control"
        TrainLoop["`train_and_evaluate()
        rvc/train/train.py:598`"]
        EpochRec["`EpochRecorder
        rvc/train/train.py:144`"]
        Checkpointer["`save_checkpoint()
        rvc/train/utils.py:86`"]
    end
    
    subgraph "Loss Functions"
        D_Loss["`discriminator_loss()
        rvc/train/losses.py`"]
        G_Loss["`generator_loss()
        rvc/train/losses.py`"]
        MelLoss["`MultiScaleMelSpectrogramLoss
        rvc/train/mel_processing.py`"]
    end
    
    Loader --> TrainLoop
    Sampler --> TrainLoop
    NetG --> TrainLoop
    NetD --> TrainLoop
    
    TrainLoop --> D_Loss
    TrainLoop --> G_Loss
    TrainLoop --> MelLoss
    TrainLoop --> EpochRec
    TrainLoop --> Checkpointer
```

**Core Training System Architecture**

The training system uses specialized loaders and samplers to handle audio data efficiently. The `EpochRecorder` class in [rvc/train/train.py:144-162]() tracks training velocity. Precision is dynamically set based on `assets/config.json`, supporting `bf16`, `fp16`, and `fp32` [rvc/train/train.py:82-101]().

Sources: [rvc/train/train.py:144-162](), [rvc/train/train.py:82-101](), [rvc/train/train.py:415-428](), [rvc/train/utils.py:86-123]()

## Training Execution Flow

The training process is orchestrated through `core.py` functions that manage subprocess calls and parameter passing:

| Stage | Core Function | Subprocess Target | Key Parameters | Output |
|-------|---------------|-------------------|----------------|--------|
| Preprocessing | `run_preprocess_script()` | `rvc/train/process/preprocess.py` | `model_name`, `dataset_path`, `sample_rate` | Sliced audio segments |
| Feature Extraction | `run_extract_script()` | `rvc/train/process/extract.py` | `f0_method`, `embedder_model` | F0 features, embeddings |
| Model Training | `run_train_script()` | `rvc/train/train.py` | `batch_size`, `total_epoch`, `gpus` | Model checkpoints |
| Index Generation | `run_index_script()` | `rvc/train/process/extract_index.py` | `index_algorithm` | FAISS index file |

The main training script `rvc/train/train.py` accepts command-line arguments defined in [rvc/train/train.py:47-66]():
- `sys.argv[1]`: `model_name` - Experiment log directory.
- `sys.argv[4/5]`: `pretrainG` / `pretrainD` - Paths to pretrained backbone weights.
- `sys.argv[6]`: `gpus` - GPU IDs (e.g., "0-1").
- `sys.argv[11]`: `cache_data_in_gpu` - Boolean to determine if dataset is cached in VRAM.
- `sys.argv[13]`: `vocoder` - Choice of vocoder (e.g., "HiFi-GAN", "RefineGAN").

Sources: [core.py:414-569](), [rvc/train/train.py:47-78](), [tabs/train/train.py:438-518]()

## Training Loop Architecture  

The training process implements a Generative Adversarial Network (GAN) approach. The `train_and_evaluate` function in [rvc/train/train.py:598-888]() manages the alternating optimization of the generator and discriminator.

**Optimization Sequence:**
1. **Discriminator Update**: Calculates `discriminator_loss` using real audio and generated (y_hat) audio [rvc/train/train.py:703-719]().
2. **Generator Update**: Calculates a composite loss including adversarial `generator_loss`, `feature_loss` (feature matching), `kl_loss` (VAELoss), and mel-spectrogram reconstruction loss [rvc/train/train.py:721-772]().
3. **Mel Loss Scaling**: If using `RefineGAN`, it utilizes `MultiScaleMelSpectrogramLoss` [rvc/train/train.py:76-78]().

Sources: [rvc/train/train.py:703-772](), [rvc/train/train.py:598-888](), [rvc/train/losses.py:1-68]()

## Distributed Training and Monitoring

Applio supports multi-GPU distributed training using the PyTorch `DistributedDataParallel` (DDP) wrapper.

```mermaid
graph TD
    subgraph "Process Orchestration"
        Main["`main()
        rvc/train/train.py:165`"]
        StartFunc["`start()
        rvc/train/train.py:201`"]
        MultiProcess["`mp.Process(target=run)
        rvc/train/train.py:215`"]
    end
    
    subgraph "Distributed Setup"
        RunFunc["`run()
        rvc/train/train.py:297`"]
        DistInit["`dist.init_process_group()
        rvc/train/train.py:333`"]
        DDPWrapper["`DistributedDataParallel
        rvc/train/train.py:466`"]
    end
    
    subgraph "Monitoring"
        TBoard["`SummaryWriter
        rvc/train/train.py:329`"]
        AvgLoss["`avg_losses Deque
        rvc/train/train.py:128`"]
    end
    
    Main --> StartFunc
    StartFunc --> MultiProcess
    MultiProcess --> RunFunc
    RunFunc --> DistInit
    DistInit --> DDPWrapper
    RunFunc --> TBoard
    RunFunc --> AvgLoss
```

**Infrastructure Details:**
- **Multi-GPU**: The `start()` function spawns a process for each GPU ID provided in the `gpus` argument [rvc/train/train.py:214-231]().
- **Distributed Backend**: Uses `gloo` for Windows/CPU and `nccl` for Linux/CUDA [rvc/train/train.py:333-337]().
- **Monitoring**: Metrics are logged to TensorBoard via `SummaryWriter` [rvc/train/train.py:329]() and tracked internally using `avg_losses` deques for rolling averages [rvc/train/train.py:128-137]().

Sources: [rvc/train/train.py:201-233](), [rvc/train/train.py:297-468](), [rvc/train/train.py:128-137]()

## Model Export and Indexing

After training, the model must be prepared for inference. This involves weight stripping and index generation.

### Model Extraction
The `extract_model` function [rvc/train/process/extract_model.py:27-115]() converts training checkpoints into inference-ready `.pth` files. It:
- Strips training-only weights (e.g., `enc_q`).
- Converts weights to half-precision (`.half()`) [rvc/train/process/extract_model.py:62]().
- Injects metadata such as `model_hash`, `creation_date`, `sr`, and `embedder_model` [rvc/train/process/extract_model.py:86-101]().

### Index Generation
The `rvc/train/process/extract_index.py` script creates a FAISS index to allow the model to retrieve features from the training dataset during inference.
- **Clustering**: If the dataset exceeds 200,000 features, `MiniBatchKMeans` is used to reduce the index size [rvc/train/process/extract_index.py:49-60]().
- **Index Type**: Default is an IVF (Inverted File) index (`IVF{n},Flat`) [rvc/train/process/extract_index.py:65]().

Sources: [rvc/train/process/extract_model.py:27-115](), [rvc/train/process/extract_index.py:13-75]()

---

# Page: Data Preprocessing

# Data Preprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rvc/train/extract/extract.py](rvc/train/extract/extract.py)
- [rvc/train/extract/preparing_files.py](rvc/train/extract/preparing_files.py)
- [rvc/train/preprocess/preprocess.py](rvc/train/preprocess/preprocess.py)
- [rvc/train/preprocess/slicer.py](rvc/train/preprocess/slicer.py)

</details>



This page documents the audio preprocessing components in Applio's voice conversion system. Data preprocessing is the first critical step in preparing raw audio recordings for voice model training. For information about feature extraction, see [Feature Extraction](#4.3), and for the complete training pipeline, see [Training Pipeline Overview](#4.1).

## Overview

Data preprocessing transforms raw audio recordings into a consistent, normalized format suitable for training voice conversion models. The preprocessing stage handles audio format standardization, quality enhancement, and intelligent segmentation to create optimal training data.

The key steps in data preprocessing are:

1.  **Audio Loading and Validation**: Loading audio files with proper sample rate handling.
2.  **Audio Enhancement**: Normalization, high-pass filtering, and optional noise reduction.
3.  **Audio Segmentation**: Intelligent slicing using various methods (manual, automatic, or skip).
4.  **Multi-format Output**: Generating both full sample rate and 16kHz versions for different pipeline stages.

Data Preprocessing Workflow:
```mermaid
flowchart TD
    A["Raw Audio Dataset"] --> B["PreProcess"]
    B --> C["Audio Loading & Validation"]
    C --> D["Audio Enhancement"]
    D --> E{"Slicing Method"}
    
    E -->|"Skip"| F1["process_audio_segment"]
    E -->|"Simple"| F2["simple_cut"]
    E -->|"Automatic"| F3["Slicer.slice"]
    
    F1 --> G["gt_wavs_dir (full SR)"]
    F2 --> G
    F3 --> G
    
    F1 --> H["wavs16k_dir (16kHz)"]
    F2 --> H
    F3 --> H
    
    G --> I["Ready for Training"]
    H --> J["Ready for Feature Extraction"]
```

Sources:
- [rvc/train/preprocess/preprocess.py:43-217]()
- [rvc/train/preprocess/preprocess.py:271-338]()

## PreProcess Class Architecture

The `PreProcess` class serves as the central component for all audio preprocessing operations. It manages audio loading, processing, and output generation.

PreProcess Class Implementation:
```mermaid
classDiagram
    class PreProcess {
        +slicer: Slicer
        +sr: int
        +b_high: ndarray
        +a_high: ndarray
        +exp_dir: str
        +device: str
        +gt_wavs_dir: str
        +wavs16k_dir: str
        +__init__(sr, exp_dir)
        +_normalize_audio(audio) ndarray
        +process_audio_segment(audio, sid, idx0, idx1, normalization_mode)
        +simple_cut(audio, sid, idx0, chunk_len, overlap_len, normalization_mode)
        +process_audio(path, idx0, sid, cut_preprocess, process_effects, noise_reduction, reduction_strength, chunk_len, overlap_len, normalization_mode) float
    }
    
    class SlicerImport {
        <<imported from rvc.train.preprocess.slicer>>
        +slice(audio) Iterator
    }
    
    class SignalButter {
        <<from scipy.signal>>
        +butter(N, Wn, btype, fs) tuple
    }
    
    PreProcess --> SlicerImport : uses
    PreProcess --> SignalButter : creates high-pass filter
```

### Key Methods

| Method | Purpose | Returns |
| :--- | :--- | :--- |
| `_normalize_audio` | Normalizes audio amplitude with clipping detection | `np.ndarray` or `None` |
| `process_audio_segment` | Saves processed audio segments in both sample rates | `void` |
| `simple_cut` | Cuts audio into fixed chunks with overlap | `void` |
| `process_audio` | Main processing method handling all preprocessing steps | `float` (duration) |

Sources:
- [rvc/train/preprocess/preprocess.py:43-63]()
- [rvc/train/preprocess/preprocess.py:28]() (Slicer import)
- [rvc/train/preprocess/preprocess.py:54-56]() (signal.butter usage)
- [rvc/train/preprocess/preprocess.py:64-69]() (normalize_audio implementation)

## Audio Enhancement Pipeline

The preprocessing system applies several audio enhancement techniques to improve training data quality and consistency.

Audio Enhancement Flow:
```mermaid
flowchart TD
    A["Raw Audio"] --> B["load_audio"]
    B --> C{"process_effects"}
    
    C -->|true| D["High-Pass Filter"]
    C -->|false| G["Skip Effects"]
    
    D --> E["_normalize_audio (pre)"]
    E --> F{"Audio Valid?"}
    F -->|yes| H["Enhanced Audio"]
    F -->|no| I["Filter Out"]
    
    G --> H
    H --> J{"noise_reduction"}
    J -->|true| K["noisereduce.reduce_noise"]
    J -->|false| L["Final Audio"]
    K --> L
```

### Audio Processing Effects

The system provides configurable audio enhancement options:

1.  **High-Pass Filtering**: Removes low-frequency noise below 48Hz using a 5th-order Butterworth filter [rvc/train/preprocess/preprocess.py:38-56]().
2.  **Audio Normalization**: Applies amplitude normalization. The system supports `pre` (before slicing) and `post` (after slicing) normalization modes [rvc/train/preprocess/preprocess.py:160-161]().
3.  **Noise Reduction**: Optional noise suppression using spectral gating via the `noisereduce` library [rvc/train/preprocess/preprocess.py:162-165]().

### Processing Constants

| Constant | Value | Purpose |
| :--- | :--- | :--- |
| `HIGH_PASS_CUTOFF` | 48 Hz | Removes low-frequency noise |
| `MAX_AMPLITUDE` | 0.9 | Maximum normalized amplitude |
| `ALPHA` | 0.75 | Normalization blend factor |
| `SAMPLE_RATE_16K` | 16000 Hz | Feature extraction sample rate |
| `RES_TYPE` | "soxr_vhq" | High-quality resampling algorithm |

Sources:
- [rvc/train/preprocess/preprocess.py:34-40]() (processing constants)
- [rvc/train/preprocess/preprocess.py:54-56]() (Butterworth filter setup)
- [rvc/train/preprocess/preprocess.py:64-69]() (normalize_audio method)
- [rvc/train/preprocess/preprocess.py:158-165]() (audio effects and noise reduction)

## File Organization and Output Structure

The preprocessing system creates a structured output directory that organizes processed audio files for downstream pipeline stages.

Directory Structure:
```mermaid
flowchart TD
    A["exp_dir (Model Directory)"] --> B["sliced_audios/"]
    A --> C["sliced_audios_16k/"]
    A --> D["model_info.json"]
    
    B --> E["Full sample rate files\nfor training"]
    C --> F["16kHz files for\nfeature extraction"]
    D --> G["Dataset metadata\nand duration info"]
    
    subgraph "File Naming Convention"
        H["sid_idx0_idx1.wav"]
        I["Example: 0_5_12.wav"]
        J["Speaker 0, File 5, Segment 12"]
    end
```

### Output Files

The preprocessing generates several types of output:

1.  **Training Audio Files** (`gt_wavs_dir`): Full sample rate audio files saved in `exp_dir/sliced_audios` [rvc/train/preprocess/preprocess.py:59-61]().
2.  **Feature Audio Files** (`wavs16k_dir`): 16kHz downsampled versions saved in `exp_dir/sliced_audios_16k` [rvc/train/preprocess/preprocess.py:60-62]().
3.  **Metadata** (`model_info.json`): Dataset information including total duration and speaker count [rvc/train/extract/preparing_files.py:85-97]().

Sources:
- [rvc/train/preprocess/preprocess.py:59-62]() (directory creation)
- [rvc/train/preprocess/preprocess.py:83-98]() (saving logic in process_audio_segment)
- [rvc/train/extract/preparing_files.py:18-31]() (filelist and directory usage)

## Audio Slicing and Segmentation

The preprocessing system provides three different approaches for segmenting audio data.

### Slicing Methods

1.  **Skip**: Processes the entire audio file as a single segment. Useful for pre-segmented data [rvc/train/preprocess/preprocess.py:166-174]().
2.  **Simple**: The `simple_cut` function divides audio into fixed-length chunks (`chunk_len`) with configurable `overlap_len` [rvc/train/preprocess/preprocess.py:100-139]().
3.  **Automatic**: Uses the `Slicer` class to detect silence and create segments based on RMS thresholds [rvc/train/preprocess/preprocess.py:185-212]().

### The Slicer Utility
The `Slicer` class [rvc/train/preprocess/slicer.py:4-184]() calculates RMS for audio frames and detects silence segments based on a dB threshold (default -42dB in `PreProcess` [rvc/train/preprocess/preprocess.py:47]()). It intelligently handles leading, middle, and trailing silence to avoid cutting off speech abruptly.

Sources:
- [rvc/train/preprocess/preprocess.py:100-139]() (simple_cut)
- [rvc/train/preprocess/preprocess.py:166-212]() (slicing logic)
- [rvc/train/preprocess/slicer.py:4-184]() (Slicer implementation)

## Integration with Training Pipeline

After preprocessing, the system generates a `filelist.txt` to map audio segments to their respective features and speaker IDs.

Filelist Generation:
```mermaid
flowchart TD
    A["sliced_audios/"] --> B["generate_filelist"]
    C["extracted/ (embeddings)"] --> B
    D["f0/"] --> B
    E["f0_voiced/"] --> B
    
    B --> F["Intersect File Names"]
    F --> G["Add Mute Files"]
    G --> H["filelist.txt"]
    
    subgraph "Filelist Entry Format"
        I["rel_wav|rel_feat|rel_f0|rel_f0nsf|sid"]
    end
```

### Mute File Injection
To improve model stability during silence, the system injects "mute" files into the filelist. These are silence segments associated with every speaker ID in the dataset [rvc/train/extract/preparing_files.py:65-83]().

Sources:
- [rvc/train/extract/preparing_files.py:18-102]() (generate_filelist)
- [rvc/train/extract/preparing_files.py:31]() (intersection of processed files)
- [rvc/train/extract/preparing_files.py:80-83]() (mute file loop)

## API Reference

### Core Preprocessing Functions

| Function | Location | Purpose |
| :--- | :--- | :--- |
| `preprocess_training_set` | [preprocess.py:271]() | Main entry point for dataset preprocessing. |
| `PreProcess.process_audio` | [preprocess.py:140]() | Orchestrates the enhancement and slicing of a single file. |
| `PreProcess._normalize_audio` | [preprocess.py:64]() | Applies amplitude scaling with a safety check for values > 2.5. |
| `generate_filelist` | [preparing_files.py:18]() | Creates the manifest linking audio to extracted features. |

Sources:
- [rvc/train/preprocess/preprocess.py:43-217]()
- [rvc/train/extract/preparing_files.py:18-102]()

---

# Page: Feature Extraction

# Feature Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [logs/mute_spin-v2/extracted/mute.npy](logs/mute_spin-v2/extracted/mute.npy)
- [logs/mute_spin-v2/f0/mute.wav.npy](logs/mute_spin-v2/f0/mute.wav.npy)
- [logs/mute_spin-v2/f0_voiced/mute.wav.npy](logs/mute_spin-v2/f0_voiced/mute.wav.npy)
- [logs/mute_spin-v2/sliced_audios/mute32000.wav](logs/mute_spin-v2/sliced_audios/mute32000.wav)
- [logs/mute_spin-v2/sliced_audios/mute40000.wav](logs/mute_spin-v2/sliced_audios/mute40000.wav)
- [logs/mute_spin-v2/sliced_audios/mute48000.wav](logs/mute_spin-v2/sliced_audios/mute48000.wav)
- [logs/mute_spin-v2/sliced_audios_16k/mute.wav](logs/mute_spin-v2/sliced_audios_16k/mute.wav)
- [logs/reference/create_reference.py](logs/reference/create_reference.py)
- [logs/reference/spin-v2/feats.npy](logs/reference/spin-v2/feats.npy)
- [rvc/configs/config.py](rvc/configs/config.py)
- [rvc/lib/algorithm/commons.py](rvc/lib/algorithm/commons.py)
- [rvc/lib/predictors/F0Extractor.py](rvc/lib/predictors/F0Extractor.py)
- [rvc/lib/predictors/RMVPE.py](rvc/lib/predictors/RMVPE.py)
- [rvc/train/extract/extract.py](rvc/train/extract/extract.py)
- [rvc/train/extract/preparing_files.py](rvc/train/extract/preparing_files.py)
- [rvc/train/mel_processing.py](rvc/train/mel_processing.py)
- [rvc/train/preprocess/preprocess.py](rvc/train/preprocess/preprocess.py)

</details>



## Purpose and Scope

Feature extraction is the critical step in the training pipeline that converts preprocessed audio into numerical representations suitable for neural network training. This process extracts two primary types of features: fundamental frequency (F0) information for pitch control and high-level audio embeddings that capture voice characteristics.

This document covers the feature extraction pipeline that processes the sliced audio segments from [Data Preprocessing](#4.2) and prepares feature files for [Model Training Process](#4.4). For information about the preprocessing steps that prepare audio before feature extraction, see [Data Preprocessing](#4.2).

## Feature Extraction Pipeline Overview

The feature extraction system operates through the `FeatureInput` class in the main extraction module, coordinating F0 extraction and embedding generation across multiple processing devices.

```mermaid
flowchart TD
    PreprocessedAudio["Preprocessed Audio Files<br/>(sliced_audios_16k/)"]
    FeatureInput["FeatureInput Class<br/>(rvc/train/extract/extract.py)"]
    F0Extraction["F0 Extraction Pipeline"]
    EmbeddingExtraction["Embedding Extraction Pipeline"]
    
    subgraph F0Methods ["F0 Prediction Methods"]
        RMVPE["RMVPE Predictor"]
        CREPE["CREPE Predictor"] 
        FCPE["FCPE Predictor"]
    end
    
    subgraph EmbedderModels ["Embedder Models"]
        ContentVec["ContentVec"]
        SPIN["SPIN / SPIN-v2"]
        Custom["Custom Models"]
    end
    
    subgraph OutputFiles ["Feature Output Files"]
        F0Full["f0_voiced/ (full F0)"]
        F0Coarse["f0/ (coarse F0)"]
        Embeddings["extracted/ (embeddings)"]
    end
    
    ConfigFiles["config.json & filelist.txt"]
    
    PreprocessedAudio --> FeatureInput
    FeatureInput --> F0Extraction
    FeatureInput --> EmbeddingExtraction
    
    F0Extraction --> F0Methods
    EmbeddingExtraction --> EmbedderModels
    
    F0Methods --> F0Full
    F0Methods --> F0Coarse
    EmbedderModels --> Embeddings
    
    F0Full --> ConfigFiles
    F0Coarse --> ConfigFiles
    Embeddings --> ConfigFiles
```

Sources: [rvc/train/extract/extract.py:28-91](), [rvc/train/extract/preparing_files.py:11-102]()

## F0 (Fundamental Frequency) Extraction

### F0 Prediction Methods

The system supports multiple F0 extraction algorithms through the `FeatureInput` class, each with different accuracy and performance characteristics:

| Method | Class | Strengths | Configuration |
|--------|-------|-----------|---------------|
| RMVPE | `RMVPE` | Fast, reliable | Default filter radius: 0.03 [rvc/train/extract/extract.py:58]() |
| CREPE | `CREPE` | High accuracy | Models: "full", "tiny" [rvc/train/extract/extract.py:54-56]() |
| FCPE | `FCPE` | GPU optimized | Default filter radius: 0.006 [rvc/train/extract/extract.py:60]() |

The `FeatureInput` class initializes the appropriate predictor based on the specified method:

```mermaid
flowchart TD
    AudioInput["16kHz Audio Input<br/>(load_audio_16k)"]
    FeatureInput["FeatureInput.__init__<br/>(rvc/train/extract/extract.py)"]
    
    subgraph MethodSelection ["F0 Method Selection"]
        RMVPEInit["RMVPE(device, sample_rate, hop_size)"]
        CREPEInit["CREPE(device, sample_rate, hop_size)"]
        FCPEInit["FCPE(device, sample_rate, hop_size)"]
    end
    
    ComputeF0["compute_f0(x, p_len)"]
    CoarseF0["coarse_f0(f0)"]
    
    subgraph OutputProcessing ["F0 Output Processing"]
        F0Mel["F0 → Mel Scale Conversion"]
        F0Quantization["Quantization to 256 bins"]
        F0Clipping["Clipping to valid range"]
    end
    
    subgraph SavedFiles ["Saved F0 Files"]
        FullF0["f0_voiced/{filename}.wav.npy<br/>(continuous F0 values)"]
        CoarseF0File["f0/{filename}.wav.npy<br/>(quantized F0 bins)"]
    end
    
    AudioInput --> ComputeF0
    FeatureInput --> MethodSelection
    MethodSelection --> ComputeF0
    ComputeF0 --> CoarseF0
    CoarseF0 --> OutputProcessing
    OutputProcessing --> SavedFiles
    ComputeF0 --> FullF0
    OutputProcessing --> CoarseF0File
```

Sources: [rvc/train/extract/extract.py:29-73](), [rvc/lib/predictors/F0Extractor.py:39-88]()

### F0 Processing Pipeline

The F0 extraction process converts fundamental frequency to both continuous and discrete representations:

**Mel Scale Conversion**: Raw F0 values are converted to mel scale using the formula:
`f0_mel = 1127.0 * np.log(1.0 + f0 / 700.0)` [rvc/train/extract/extract.py:64]()

**Coarse Quantization**: Mel-scale F0 is quantized into 256 discrete bins (default) for training:
`f0_mel = np.clip((f0_mel - self.f0_mel_min) * (self.f0_bin - 2) / (self.f0_mel_max - self.f0_mel_min) + 1, 1, self.f0_bin - 1)` [rvc/train/extract/extract.py:65-71]()

Sources: [rvc/train/extract/extract.py:63-73]()

## Audio Embedding Extraction

### Embedding Model Pipeline

Audio embeddings are extracted using pretrained transformer models (HuBERT/ContentVec/SPIN) that capture high-level voice characteristics. The process is managed by `run_embedding_extraction` [rvc/train/extract/extract.py:149-172]().

```mermaid
flowchart TD
    AudioFiles["16kHz Audio Files"]
    LoadEmbedding["load_embedding(embedder_model)<br/>(rvc/lib/utils.py)"]
    
    subgraph ModelTypes ["Supported Embedder Models"]
        ContentVec["contentvec"]
        SPIN["spin"]
        SPINv2["spin-v2"]
        Custom["custom models"]
    end
    
    subgraph ProcessingFlow ["Embedding Processing"]
        LoadAudio["load_audio_16k(wav_file_path)"]
        TensorConvert["torch.from_numpy() → GPU"]
        ModelForward["model(feats)[\"last_hidden_state\"]"]
        Extract["result.squeeze(0).float().cpu()"]
    end
    
    subgraph Validation ["Output Validation"]
        NaNCheck["np.isnan(feats_out).any()"]
        SaveValid["np.save(out_file_path, feats_out)"]
        SkipInvalid["Skip NaN outputs"]
    end
    
    AudioFiles --> LoadAudio
    LoadEmbedding --> ModelTypes
    ModelTypes --> ProcessingFlow
    ProcessingFlow --> Validation
    Validation --> SaveValid
    Validation --> SkipInvalid
```

Sources: [rvc/train/extract/extract.py:121-147](), [logs/reference/create_reference.py:38-66]()

### Parallel Processing Architecture

Both F0 and embedding extraction support multi-device parallel processing using `concurrent.futures.ProcessPoolExecutor` [rvc/train/extract/extract.py:105]().

```mermaid
flowchart TD
    DeviceConfig["Device Configuration<br/>(CPU or CUDA devices)"]
    ProcessPool["ProcessPoolExecutor<br/>(max_workers=len(devices))"]
    
    subgraph TaskDistribution ["Task Distribution"]
        F0Tasks["F0 Extraction Tasks<br/>(files[i::len(devices)])"]
        EmbedTasks["Embedding Tasks<br/>(files[i::len(devices)])"]
    end
    
    subgraph Workers ["Parallel Workers"]
        Worker1["Worker 1<br/>(device 0)"]
        Worker2["Worker 2<br/>(device 1)"]
        WorkerN["Worker N<br/>(device N)"]
    end
    
    Progress["Progress Tracking<br/>(tqdm progress bars)"]
    
    DeviceConfig --> ProcessPool
    ProcessPool --> TaskDistribution
    TaskDistribution --> Workers
    Workers --> Progress
```

Sources: [rvc/train/extract/extract.py:92-120](), [rvc/train/extract/extract.py:149-173]()

## Configuration and File Management

### Directory Structure and File Organization

The feature extraction process creates a structured output directory layout [rvc/train/extract/extract.py:193-195]():

```
experiment_directory/
├── sliced_audios/              # Full SR audio segments
├── sliced_audios_16k/          # Input: 16kHz audio for extraction
├── f0/                         # Output: Coarse F0 (.npy files)
├── f0_voiced/                  # Output: Full F0 (.npy files)  
├── extracted/                  # Output: Audio embeddings (.npy files)
├── config.json                 # Generated: Model configuration
└── filelist.txt               # Generated: Training manifest
```

### Configuration Generation

The `generate_config` function copies the appropriate sample rate template from `rvc/configs/` to the model directory [rvc/train/extract/preparing_files.py:11-16]().

Sources: [rvc/train/extract/preparing_files.py:11-16](), [rvc/configs/config.py:37-43]()

### Training Filelist Generation

The `generate_filelist` function creates the training manifest by matching feature files across all extraction outputs [rvc/train/extract/preparing_files.py:18-32]().

**File Matching Logic**:
1. Scan all output directories (`sliced_audios`, `extracted`, `f0`, `f0_voiced`).
2. Find the intersection of available filenames across all directories [rvc/train/extract/preparing_files.py:31]().
3. Extract speaker IDs (`sid`) from filenames (prefix before the first underscore) [rvc/train/extract/preparing_files.py:51]().
4. Generate training entries in format: `rel_wav|rel_feat|rel_f0|rel_f0nsf|sid` [rvc/train/extract/preparing_files.py:61-63]().

**Mute File Integration**:
To improve model stability, the system injects silence samples. The path to these samples depends on the chosen embedder [rvc/train/extract/preparing_files.py:41-46]():
*   **SPIN**: `logs/mute_spin/`
*   **SPIN-v2**: `logs/mute_spin-v2/`
*   **Default**: `logs/mute/`

Sources: [rvc/train/extract/preparing_files.py:18-102]()

## Integration with Training Pipeline

### Pipeline Dependencies

Feature extraction serves as the bridge between preprocessing and training:

```mermaid
flowchart LR
    Preprocessing["Data Preprocessing<br/>(4.2)"]
    FeatureExtraction["Feature Extraction<br/>(4.3)"]
    Training["Model Training<br/>(4.4)"]
    
    subgraph InputFiles ["Input Requirements"]
        SlicedAudio["sliced_audios_16k/"]
    end
    
    subgraph OutputFiles ["Output Products"]
        F0Files["F0 feature files"]
        EmbeddingFiles["Embedding files"] 
        ConfigFile["config.json"]
        Filelist["filelist.txt"]
    end
    
    Preprocessing --> InputFiles
    InputFiles --> FeatureExtraction
    FeatureExtraction --> OutputFiles
    OutputFiles --> Training
```

### Model Information Tracking

The extraction process updates `model_info.json` with the total number of speaker IDs identified during the filelist generation [rvc/train/extract/preparing_files.py:85-97]().

Sources: [rvc/train/extract/extract.py:200-202](), [rvc/train/extract/preparing_files.py:85-97]()

---

# Page: Model Training Process

# Model Training Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rvc/train/anyprecision_optimizer.py](rvc/train/anyprecision_optimizer.py)
- [rvc/train/process/extract_index.py](rvc/train/process/extract_index.py)
- [rvc/train/process/extract_model.py](rvc/train/process/extract_model.py)
- [rvc/train/process/model_information.py](rvc/train/process/model_information.py)
- [rvc/train/train.py](rvc/train/train.py)
- [rvc/train/utils.py](rvc/train/utils.py)

</details>



This document covers the core model training loop and infrastructure in Applio's RVC (Real-time Voice Conversion) system. It focuses on the GAN-based training process that occurs after data preprocessing and feature extraction are complete.

For information about data preprocessing, see [Data Preprocessing](#4.2). For feature extraction details, see [Feature Extraction](#4.3). For understanding loss functions, see [Loss Functions and Optimization](#4.5).

## Training Pipeline Architecture

The training process orchestrates GAN training between a generator (`Synthesizer`) and discriminator (`MultiPeriodDiscriminator`) using distributed training across multiple GPUs. The system uses `torch.multiprocessing` to spawn independent processes for each GPU.

### System Flow to Code Entity Mapping
The following diagram maps high-level training stages to the specific functions and classes in `rvc/train/train.py`.

```mermaid
graph TD
    TrainPy["rvc/train/train.py<br/>main()"] --> GPUSetup["GPU Detection<br/>& Process Setup"]
    GPUSetup --> ProcessSpawn["mp.Process spawn<br/>per GPU"]
    ProcessSpawn --> RunFunc["run()<br/>per process"]
    
    RunFunc --> DatasetInit["TextAudioLoaderMultiNSFsid<br/>DistributedBucketSampler"]
    RunFunc --> ModelInit["Synthesizer (net_g)<br/>MultiPeriodDiscriminator (net_d)"]
    RunFunc --> OptimizerInit["AdamW/AnyPrecisionAdamW<br/>optim_g, optim_d"]
    
    DatasetInit --> TrainLoop["train_and_evaluate()"]
    ModelInit --> TrainLoop
    OptimizerInit --> TrainLoop
    
    TrainLoop --> ForwardPass["net_g forward<br/>y_hat generation"]
    ForwardPass --> DiscLoss["discriminator_loss()<br/>+ grad_norm(net_d.parameters())"]
    ForwardPass --> GenLoss["generator_loss()<br/>+ feature_loss()<br/>+ mel_loss + kl_loss()"]
    
    DiscLoss --> DiscUpdate["optim_d.step()"]
    GenLoss --> GenUpdate["optim_g.step()"]
    
    DiscUpdate --> Checkpoint["save_checkpoint()<br/>extract_model()"]
    GenUpdate --> Checkpoint
```
Sources: [rvc/train/train.py:165-200](), [rvc/train/train.py:214-233](), [rvc/train/train.py:333-593]()

## Core Training Components

The training system centers around key neural network components and their interactions during the GAN training process.

```mermaid
graph LR
    subgraph "Input Processing"
        Phone["phone<br/>(phoneme features)"]
        Pitch["pitch, pitchf<br/>(F0 features)"]
        Spec["spec<br/>(mel spectrogram)"]
        SID["sid<br/>(speaker ID)"]
    end
    
    subgraph "Generator Network"
        NetG["net_g<br/>Synthesizer"]
        TextEnc["TextEncoder"]
        PosteriorEnc["PosteriorEncoder"] 
        Flow["ResidualCouplingBlock"]
        HiFiGAN["HiFiGAN/RefineGAN<br/>vocoder"]
    end
    
    subgraph "Discriminator Network"
        NetD["net_d<br/>MultiPeriodDiscriminator"]
        MPD["MultiPeriodDiscriminator<br/>sub-discriminators"]
    end
    
    subgraph "Loss Computation"
        GenLoss["generator_loss()"]
        DiscLoss["discriminator_loss()"]
        FMLoss["feature_loss()"]
        KLLoss["kl_loss()"]
        MelLoss["MultiScaleMelSpectrogramLoss"]
    end
    
    Phone --> NetG
    Pitch --> NetG
    Spec --> NetG
    SID --> NetG
    
    NetG --> NetD
    NetG --> GenLoss
    NetD --> DiscLoss
    NetD --> FMLoss
    NetG --> KLLoss
    NetG --> MelLoss
```
Sources: [rvc/train/train.py:415-428](), [rvc/train/train.py:688-754](), [rvc/train/losses.py:1-50]()

## Distributed Training Setup

The training system supports multi-GPU distributed training using PyTorch's `DistributedDataParallel` with process-based parallelism.

| Component | Implementation | Purpose |
|-----------|----------------|---------|
| Process Spawning | `mp.Process` per GPU | Isolate GPU processes [rvc/train/train.py:215-231]() |
| Data Distribution | `DistributedBucketSampler` | Balance batch sizes across GPUs [rvc/train/train.py:363-371]() |
| Model Wrapping | `DDP(net_g)`, `DDP(net_d)` | Synchronize gradients [rvc/train/train.py:466-468]() |
| Backend | `nccl` (CUDA) / `gloo` (CPU/Windows) | Communication protocol [rvc/train/train.py:333-338]() |
| Optimizer | `AnyPrecisionAdamW` | Flexible precision AdamW [rvc/train/anyprecision_optimizer.py:19-31]() |

```mermaid
graph TB
    MainProcess["main()<br/>Master Process"] --> ProcessSpawn["Process Spawning<br/>per GPU"]
    
    subgraph "GPU 0 Process"
        Init0["dist.init_process_group()<br/>rank=0"]
        DDP0["DDP(net_g, device_ids=[0])<br/>DDP(net_d, device_ids=[0])"]
        Train0["train_and_evaluate()<br/>rank=0"]
    end
    
    subgraph "GPU N Process" 
        InitN["dist.init_process_group()<br/>rank=N"]
        DDPN["DDP(net_g, device_ids=[N])<br/>DDP(net_d, device_ids=[N])"]
        TrainN["train_and_evaluate()<br/>rank=N"]
    end
    
    ProcessSpawn --> Init0
    ProcessSpawn --> InitN
    Init0 --> DDP0
    InitN --> DDPN
    DDP0 --> Train0
    DDPN --> TrainN
    
    Train0 -.->|"gradient sync"| TrainN
```
Sources: [rvc/train/train.py:207-229](), [rvc/train/train.py:333-338](), [rvc/train/train.py:466-468]()

## Training Loop Execution

The core training loop processes batches through forward passes, loss computation, and parameter updates with comprehensive logging and automatic mixed precision support via `torch.amp.autocast`.

```mermaid
graph TD
    BatchLoop["Batch Loop<br/>tqdm(train_loader)"] --> DataToGPU["tensor.cuda(device_id,<br/>non_blocking=True)"]
    DataToGPU --> AutocastForward["torch.amp.autocast<br/>enabled=use_amp"]
    
    AutocastForward --> ForwardG["net_g(phone, phone_lengths,<br/>pitch, pitchf, spec, spec_lengths, sid)"]
    
    ForwardG --> SliceWave["commons.slice_segments()<br/>match generated slice"]
    SliceWave --> DiscStep["d_step_per_g_step loop<br/>(default x1)"]
    
    DiscStep --> ForwardD1["net_d(wave, y_hat.detach())<br/>discriminator training"]
    ForwardD1 --> DiscLossCalc["discriminator_loss()<br/>(y_d_hat_r, y_d_hat_g)"]
    
    DiscLossCalc --> DiscBackward["scaler.scale(loss_disc).backward()<br/>if fp16 else loss_disc.backward()"]
    DiscBackward --> DiscUpdate["grad_norm_d = commons.grad_norm()<br/>optim_d.step()"]
    
    DiscUpdate --> ForwardD2["net_d(wave, y_hat)<br/>generator training"]
    ForwardD2 --> GenLossCalc["loss_gen + loss_fm +<br/>loss_mel + loss_kl"]
    
    GenLossCalc --> GenBackward["scaler.scale(loss_gen_all).backward()<br/>if fp16 else loss_gen_all.backward()"]
    GenBackward --> GenUpdate["grad_norm_g = commons.grad_norm()<br/>optim_g.step()"]
    
    GenUpdate --> UpdateMetrics["avg_losses deque.append()<br/>rolling 50-step averages"]
    UpdateMetrics --> TensorBoard["summarize() every 50 steps<br/>SummaryWriter logging"]
    TensorBoard --> NextBatch["global_step += 1"]
```
Sources: [rvc/train/train.py:665-819](), [rvc/train/train.py:703-772](), [rvc/train/utils.py:125-154]()

## Checkpointing and Model Persistence

The system implements comprehensive checkpointing. It distinguishes between training checkpoints (containing optimizer states) and extracted models (weights-only for inference).

### Model Saving Logic
*   **Full Checkpoints**: Saved via `save_checkpoint` [rvc/train/utils.py:86-123](). These include the model state, optimizer state, iteration count, and learning rate.
*   **Disk Management**: If `save_only_latest` is enabled, the script identifies and removes older `G_*.pth` and `D_*.pth` files using `glob` and `os.remove` [rvc/train/train.py:974]().
*   **Inference Extraction**: The `extract_model` function strips training-specific components (like `enc_q`) and converts weights to half-precision (`.half()`) [rvc/train/process/extract_model.py:27-64]().

```mermaid
graph TD
    SaveCondition["epoch % save_every_epoch == 0"] --> SaveCheckpoint["save_checkpoint()<br/>G_*.pth, D_*.pth"]
    
    SaveCheckpoint --> CheckpointData["{'model': state_dict,<br/>'iteration': epoch,<br/>'optimizer': optim.state_dict(),<br/>'learning_rate': lr}"]
    
    SaveCondition --> ExtractModel["extract_model()<br/>inference-ready .pth"]
    
    ExtractModel --> ModelData["{'weight': ckpt,<br/>'config': hps.model,<br/>'epoch': epoch,<br/>'sr': sample_rate,<br/>'model_hash': hash}"]
    
    subgraph "File Outputs"
        GCheckpoint["G_[step].pth<br/>Generator checkpoint"]
        DCheckpoint["D_[step].pth<br/>Discriminator checkpoint"] 
        InferenceModel["[model_name]_[epoch]e_[step]s.pth<br/>Inference model"]
    end
    
    CheckpointData --> GCheckpoint
    CheckpointData --> DCheckpoint
    ModelData --> InferenceModel
```
Sources: [rvc/train/train.py:974](), [rvc/train/process/extract_model.py:60-111](), [rvc/train/utils.py:99-108]()

## Index Generation

After training, an index file is generated for retrieval-based voice conversion. This uses FAISS for efficient similarity searching of speaker features.

1.  **Feature Loading**: Loads all `.npy` feature files from the `extracted` directory [rvc/train/process/extract_index.py:28-35]().
2.  **Clustering**: If the dataset is large (>200,000 samples), it uses `MiniBatchKMeans` to reduce the feature space [rvc/train/process/extract_index.py:49-60]().
3.  **FAISS Indexing**: Creates an `IVF` index, trains it on the features, and saves it as a `.index` file [rvc/train/process/extract_index.py:65-74]().

Sources: [rvc/train/process/extract_index.py:1-75]()

## Data Pipeline and Caching

The training system implements efficient data loading with optional GPU caching for improved performance.

| Component | Class/Function | Purpose |
|-----------|----------------|---------|
| Dataset | `TextAudioLoaderMultiNSFsid` | Load audio and feature files |
| Sampler | `DistributedBucketSampler` | Distribute batches by length [rvc/train/train.py:363-371]() |
| Collation | `TextAudioCollateMultiNSFsid` | Batch tensor preparation |
| Caching | `cache_data_in_gpu` | GPU memory caching [rvc/train/train.py:628-647]() |

```mermaid
graph LR
    DataLoader["DataLoader<br/>train_loader"] --> CacheCheck["cache_data_in_gpu?"]
    
    CacheCheck -->|"True"| GPUCache["Load all data to GPU<br/>cache = [(batch_idx, tensors)]"]
    CacheCheck -->|"False"| StreamLoad["Stream from disk<br/>enumerate(train_loader)"]
    
    GPUCache --> ShuffleCache["shuffle(cache)<br/>randomize order"]
    StreamLoad --> CudaTransfer["tensor.cuda()<br/>non_blocking=True"]
    ShuffleCache --> CudaTransfer
    
    CudaTransfer --> BatchProcess["Extract batch data<br/>(phone, pitch, spec, wave, sid)"]
```
Sources: [rvc/train/train.py:628-647](), [rvc/train/train.py:344-371]()

---

# Page: Loss Functions and Optimization

# Loss Functions and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rvc/lib/predictors/FCPE.py](rvc/lib/predictors/FCPE.py)
- [rvc/train/data_utils.py](rvc/train/data_utils.py)
- [rvc/train/losses.py](rvc/train/losses.py)
- [rvc/train/process/change_info.py](rvc/train/process/change_info.py)
- [rvc/train/process/extract_index.py](rvc/train/process/extract_index.py)
- [rvc/train/process/extract_model.py](rvc/train/process/extract_model.py)
- [rvc/train/process/model_blender.py](rvc/train/process/model_blender.py)
- [rvc/train/process/model_information.py](rvc/train/process/model_information.py)
- [rvc/train/train.py](rvc/train/train.py)
- [rvc/train/utils.py](rvc/train/utils.py)

</details>



This document covers the loss functions and optimization strategies used in Applio's model training pipeline. It focuses on the mathematical foundations and implementation details of the various loss components that drive the adversarial training process between generators and discriminators.

For information about the overall training process and how these losses are applied, see [Model Training Process](#4.4). For details about the neural network architectures that these losses train, see [Neural Network Components](#3.3).

## Loss Function Architecture

Applio implements a multi-component loss system designed for Generative Adversarial Network (GAN) training. The system combines adversarial losses, feature matching losses, and regularization terms to train high-quality voice conversion models.

### Loss Function Components

```mermaid
graph TD
    subgraph "GAN Training Loop"
        REAL_AUDIO["Real Audio Samples"]
        GEN_AUDIO["Generated Audio Samples"]
        GENERATOR["Generator Network"]
        DISCRIMINATOR["Discriminator Network"]
    end
    
    subgraph "Loss Computation Pipeline"
        DISC_REAL["disc_real_outputs"]
        DISC_FAKE["disc_generated_outputs"]
        FMAP_REAL["fmap_r (feature maps)"]
        FMAP_GEN["fmap_g (feature maps)"]
    end
    
    subgraph "Loss Functions"
        DISC_LOSS["discriminator_loss()"]
        GEN_LOSS["generator_loss()"]
        FEAT_LOSS["feature_loss()"]
        KL_LOSS["kl_loss()"]
        MS_MEL_LOSS["MultiScaleMelSpectrogramLoss"]
        SCALED_DISC["discriminator_loss_scaled()"]
        SCALED_GEN["generator_loss_scaled()"]
    end
    
    subgraph "Optimization"
        DISC_OPTIMIZER["Discriminator Optimizer"]
        GEN_OPTIMIZER["Generator Optimizer"]
        TOTAL_LOSS["Combined Loss"]
    end
    
    REAL_AUDIO --> DISCRIMINATOR
    GEN_AUDIO --> DISCRIMINATOR
    GENERATOR --> GEN_AUDIO
    
    DISCRIMINATOR --> DISC_REAL
    DISCRIMINATOR --> DISC_FAKE
    DISCRIMINATOR --> FMAP_REAL
    DISCRIMINATOR --> FMAP_GEN
    
    DISC_REAL --> DISC_LOSS
    DISC_FAKE --> DISC_LOSS
    DISC_REAL --> SCALED_DISC
    DISC_FAKE --> SCALED_DISC
    
    DISC_FAKE --> GEN_LOSS
    DISC_FAKE --> SCALED_GEN
    
    FMAP_REAL --> FEAT_LOSS
    FMAP_GEN --> FEAT_LOSS
    
    GEN_AUDIO --> MS_MEL_LOSS
    REAL_AUDIO --> MS_MEL_LOSS
    
    DISC_LOSS --> DISC_OPTIMIZER
    SCALED_DISC --> DISC_OPTIMIZER
    
    GEN_LOSS --> TOTAL_LOSS
    SCALED_GEN --> TOTAL_LOSS
    FEAT_LOSS --> TOTAL_LOSS
    KL_LOSS --> TOTAL_LOSS
    MS_MEL_LOSS --> TOTAL_LOSS
    TOTAL_LOSS --> GEN_OPTIMIZER
```

Sources: [rvc/train/losses.py:1-132](), [rvc/train/train.py:25-30]()

## Adversarial Loss Functions

### Discriminator Loss

The discriminator loss trains the discriminator to distinguish between real and generated audio samples using a least-squares GAN objective.

**Discriminator Loss Computation Flow**

```mermaid
graph TD
    subgraph "Input Processing"
        disc_real_outputs["disc_real_outputs"]
        disc_generated_outputs["disc_generated_outputs"]
    end
    
    subgraph "Loss Components"
        r_loss["r_loss = mean((1-dr)²)"]
        g_loss["g_loss = mean(dg²)"]
    end
    
    subgraph "Loss Functions"
        discriminator_loss["discriminator_loss()"]
        discriminator_loss_scaled["discriminator_loss_scaled()"]
    end
    
    subgraph "Output"
        total_loss["loss = r_loss + g_loss"]
        r_losses["r_losses (list)"]
        g_losses["g_losses (list)"]
    end
    
    disc_real_outputs --> r_loss
    disc_generated_outputs --> g_loss
    
    r_loss --> discriminator_loss
    g_loss --> discriminator_loss
    r_loss --> discriminator_loss_scaled
    g_loss --> discriminator_loss_scaled
    
    discriminator_loss --> total_loss
    discriminator_loss --> r_losses
    discriminator_loss --> g_losses
```

**Implementation Details:**

| Function | Formula | Scaling Strategy |
|----------|---------|------------------|
| `discriminator_loss` | `(1-dr)² + dg²` | Standard unscaled loss |
| `discriminator_loss_scaled` | `((1-dr)² + dg²) * scale` | Applies scaling to second half of discriminator outputs |

The `discriminator_loss_scaled` function implements progressive training by applying different scaling factors:
- First half of outputs: standard weighting
- Second half of outputs: scaled by `scale` parameter

Sources: [rvc/train/losses.py:19-38](), [rvc/train/losses.py:77-96]()

### Generator Loss

The generator loss trains the generator to fool the discriminator by making generated samples appear real.

**Generator Loss Implementation**

```mermaid
graph TD
    subgraph "Input"
        disc_outputs["disc_outputs (discriminator outputs for generated samples)"]
    end
    
    subgraph "Processing"
        generator_loss_func["generator_loss()"]
        generator_loss_scaled_func["generator_loss_scaled()"]
        
        standard_calc["l = mean((1-dg)²)"]
        scaled_calc["l = mean((1-dg)²) * scale"]
    end
    
    subgraph "Output"
        total_loss["total generator loss"]
        gen_losses["gen_losses (individual losses)"]
    end
    
    disc_outputs --> generator_loss_func
    disc_outputs --> generator_loss_scaled_func
    
    generator_loss_func --> standard_calc
    generator_loss_scaled_func --> scaled_calc
    
    standard_calc --> total_loss
    scaled_calc --> total_loss
    
    generator_loss_func --> gen_losses
    generator_loss_scaled_func --> gen_losses
```

**Function Comparison:**

| Function | Core Formula | Scaling Strategy | Returns |
|----------|-------------|------------------|---------|
| `generator_loss` | `mean((1-dg.float())²)` | No scaling | `(loss, gen_losses)` |
| `generator_loss_scaled` | `mean((1-d_fake)²) * scale` | Second half scaled | `(loss, None, None)` |

Both functions implement the least-squares generator objective, maximizing discriminator confidence in generated samples by minimizing `(1 - discriminator_output)²`.

Sources: [rvc/train/losses.py:41-55](), [rvc/train/losses.py:99-115]()

## Multi-Scale Mel-Spectrogram Loss

Applio supports `MultiScaleMelSpectrogramLoss` for advanced vocoders like RefineGAN. This loss compares the mel-spectrograms of real and generated audio across multiple scales (different FFT sizes and window lengths) to ensure high-fidelity reconstruction.

**Implementation Logic:**
- If the vocoder is set to "RefineGAN", `multiscale_mel_loss` is enabled [rvc/train/train.py:76-78]().
- The `MultiScaleMelSpectrogramLoss` class computes the spectral distance at various resolutions [rvc/train/train.py:26-27]().

Sources: [rvc/train/train.py:76-78](), [rvc/train/train.py:26-30]()

## Feature Matching Loss

The `feature_loss` function implements feature matching to improve training stability and output quality by comparing intermediate feature representations.

```mermaid
graph TD
    subgraph "Feature Matching Process"
        DISC_LAYERS["Discriminator Layers"]
        REAL_FEATURES["fmap_r (Real Features)"]
        GEN_FEATURES["fmap_g (Generated Features)"]
        
        L1_DIFF["L1 Distance: |rl - gl|"]
        SCALED_LOSS["2 * mean(L1_diff)"]
    end
    
    DISC_LAYERS --> REAL_FEATURES
    DISC_LAYERS --> GEN_FEATURES
    
    REAL_FEATURES --> L1_DIFF
    GEN_FEATURES --> L1_DIFF
    L1_DIFF --> SCALED_LOSS
    
    subgraph "Implementation Details"
        NESTED_LOOP["Nested loop over discriminators and layers"]
        FEATURE_FUNC["feature_loss()"]
    end
    
    SCALED_LOSS --> FEATURE_FUNC
    NESTED_LOOP --> FEATURE_FUNC
```

The feature loss computes the L1 distance between feature maps from real and generated samples across all discriminator layers, scaled by a factor of 2.

Sources: [rvc/train/losses.py:4-16]()

## Regularization Losses

### KL Divergence Loss

The `kl_loss` function implements Kullback-Leibler divergence for regularizing the latent space in variational models.

**KL Loss Parameters:**

| Parameter | Description | Shape |
|-----------|-------------|-------|
| `z_p` | Latent variable | `[b, h, t_t]` |
| `logs_q` | Log variance of q | `[b, h, t_t]` |
| `m_p` | Mean of p | `[b, h, t_t]` |
| `logs_p` | Log variance of p | `[b, h, t_t]` |
| `z_mask` | Latent variable mask | `[b, h, t_t]` |

**KL Loss Formula:**
```
kl = logs_p - logs_q - 0.5 + 0.5 * ((z_p - m_p)² * exp(-2 * logs_p))
loss = sum(kl * z_mask) / sum(z_mask)
```

Sources: [rvc/train/losses.py:118-132]()

### Binary Cross Entropy Loss (FCPE)

The FCPE model uses binary cross entropy loss for F0 prediction training:

```python
loss_all = self.loss_mse_scale * F.binary_cross_entropy(x, gt_cent_f0)
```

This loss is applied when `infer=False` in the FCPE forward pass, comparing predicted F0 distributions against ground truth cent-based F0 representations.

Sources: [rvc/lib/predictors/FCPE.py:670]()

## Optimization and Precision

Applio employs modern optimization techniques to improve training speed and stability across various hardware.

### AnyPrecisionAdamW and Dtypes

Applio dynamically selects the training precision based on the `assets/config.json` settings and hardware capabilities:
- **bf16**: Used if `precision == "bf16"` and `torch.cuda.is_bf16_supported()` is true [rvc/train/train.py:90-95]().
- **fp16**: Used if `precision == "fp16"` and CUDA is available [rvc/train/train.py:96-97]().
- **fp32**: Default fallback for CPU or standard GPU training [rvc/train/train.py:99-101]().

The training loop also supports an experimental `bf16_adamw` flag to utilize higher precision in the optimizer states while maintaining efficiency [rvc/train/train.py:73]().

### Optimizer Integration

The loss functions integrate into the training loop through the following pattern:

| Training Phase | Losses Used | Optimizer Target |
|----------------|-------------|------------------|
| Discriminator Update | `discriminator_loss` or `discriminator_loss_scaled` | Discriminator parameters |
| Generator Update | `generator_loss` + `feature_loss` + `kl_loss` (+ `mel_loss`) | Generator parameters |

The generator loss is typically a weighted combination of adversarial loss, feature matching loss, and regularization terms, while the discriminator is trained solely on the adversarial objective.

Sources: [rvc/train/losses.py:1-132](), [rvc/train/train.py:89-101]()

## Scaled Loss Strategies

The scaled loss functions (`discriminator_loss_scaled` and `generator_loss_scaled`) implement progressive training strategies for multi-scale discriminators.

**Multi-Scale Discriminator Loss Scaling**

```mermaid
graph TD
    subgraph "Input Processing"
        disc_real["disc_real (list of outputs)"]
        disc_fake["disc_fake (list of outputs)"]
        scale_param["scale parameter"]
    end
    
    subgraph "Scaling Logic"
        midpoint_calc["midpoint = len(disc_real) // 2"]
        first_half["indices < midpoint: weight = 1.0"]
        second_half["indices >= midpoint: weight = scale"]
    end
    
    subgraph "Loss Computation"
        real_loss["real_loss = (1-d_real)².mean()"]
        fake_loss["fake_loss = d_fake².mean()"]
        total_loss_scaled["total_loss *= scale if i >= midpoint"]
    end
    
    disc_real --> midpoint_calc
    disc_fake --> midpoint_calc
    midpoint_calc --> first_half
    midpoint_calc --> second_half
    
    first_half --> real_loss
    second_half --> real_loss
    first_half --> fake_loss
    second_half --> fake_loss
    
    real_loss --> total_loss_scaled
    fake_loss --> total_loss_scaled
    scale_param --> total_loss_scaled
```

**Scaling Implementation Details:**

| Function | Midpoint Calculation | Scaling Application |
|----------|---------------------|-------------------|
| `discriminator_loss_scaled` | `midpoint = len(disc_real) // 2` | Apply `scale` to losses where `i >= midpoint` |
| `generator_loss_scaled` | `midpoint = len(disc_outputs) // 2` | Apply `scale` to losses where `i >= midpoint` |

This strategy enables different weighting for different discriminator scales, commonly used in multi-scale GAN architectures where coarse-to-fine discriminators receive different emphasis during training.

Sources: [rvc/train/losses.py:77-96](), [rvc/train/losses.py:99-115]()

---

# Page: Inference System

# Inference System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rvc/infer/infer.py](rvc/infer/infer.py)
- [rvc/infer/pipeline.py](rvc/infer/pipeline.py)
- [rvc/lib/predictors/f0.py](rvc/lib/predictors/f0.py)
- [tabs/inference/inference.py](tabs/inference/inference.py)
- [tabs/tts/tts.py](tabs/tts/tts.py)

</details>



The Inference System is responsible for performing voice conversion using trained RVC models. It handles model loading, audio processing, F0 extraction, voice conversion, and post-processing effects. This system supports both single-file and batch processing modes, as well as integration with Text-to-Speech (TTS) engines.

For detailed technical breakdowns, see the following child pages:
- [Voice Conversion Process](#5.1) — Step-by-step pipeline execution.
- [Model Loading and Management](#5.2) — Caching and checkpoint handling.
- [F0 Prediction and Audio Processing](#5.3) — Pitch extraction algorithms.
- [Post-processing Effects](#5.4) — Pedalboard enhancements and RMS blending.

## System Architecture Overview

The inference system transforms input audio through trained voice models using a layered architecture of specialized components:

```mermaid
graph TB
    subgraph "User Interfaces"
        UI["tabs/inference/inference.py<br/>inference_tab()"]
        TTS_UI["tabs/tts/tts.py<br/>tts_tab()"]
        CLI["core.py<br/>parse_arguments()"]
    end
    
    subgraph "Core Orchestration"
        IMPORT_VC["core.py<br/>import_voice_converter()"]
        RUN_INFER["core.py<br/>run_infer_script()"]
        RUN_BATCH["core.py<br/>run_batch_infer_script()"]
        RUN_TTS["core.py<br/>run_tts_script()"]
    end
    
    subgraph "VoiceConverter Engine"
        VC_CLASS["VoiceConverter<br/>rvc/infer/infer.py"]
        CONVERT_AUDIO["convert_audio()"]
        CONVERT_BATCH["convert_audio_batch()"]
        GET_VC["get_vc()"]
    end
    
    subgraph "Pipeline Processing"
        PIPELINE_CLASS["Pipeline<br/>rvc/infer/pipeline.py"]
        PIPELINE_METHOD["pipeline()"]
        GET_F0["get_f0()"]
        VOICE_CONV["voice_conversion()"]
    end
    
    subgraph "Model Components"
        LOAD_MODEL["load_model()"]
        SETUP_NETWORK["setup_network()"]
        LOAD_HUBERT["load_hubert()"]
        SYNTHESIZER["Synthesizer<br/>rvc/lib/algorithm/synthesizers"]
    end
    
    subgraph "F0 Predictors"
        CREPE_CLASS["CREPE<br/>rvc/lib/predictors/f0.py"]
        RMVPE_CLASS["RMVPE<br/>rvc/lib/predictors/f0.py"]
        FCPE_CLASS["FCPE<br/>rvc/lib/predictors/f0.py"]
    end
    
    UI --> RUN_INFER
    TTS_UI --> RUN_TTS
    CLI --> RUN_INFER
    CLI --> RUN_BATCH
    
    RUN_INFER --> IMPORT_VC
    RUN_BATCH --> IMPORT_VC
    RUN_TTS --> IMPORT_VC
    IMPORT_VC --> VC_CLASS
    
    VC_CLASS --> CONVERT_AUDIO
    VC_CLASS --> CONVERT_BATCH
    VC_CLASS --> GET_VC
    
    GET_VC --> LOAD_MODEL
    GET_VC --> SETUP_NETWORK
    GET_VC --> LOAD_HUBERT
    
    CONVERT_AUDIO --> PIPELINE_CLASS
    PIPELINE_CLASS --> PIPELINE_METHOD
    PIPELINE_METHOD --> GET_F0
    PIPELINE_METHOD --> VOICE_CONV
    
    GET_F0 --> CREPE_CLASS
    GET_F0 --> RMVPE_CLASS
    GET_F0 --> FCPE_CLASS
    
    SETUP_NETWORK --> SYNTHESIZER
    VOICE_CONV --> SYNTHESIZER
```

**Sources:** [rvc/infer/infer.py:40-62](), [rvc/infer/pipeline.py:165-171](), [tabs/inference/inference.py:13-16](), [rvc/lib/predictors/f0.py:10-89]()

## Core Components

### VoiceConverter Class
The `VoiceConverter` class in [rvc/infer/infer.py:40-62]() serves as the primary entry point for inference. It manages the lifecycle of the `Synthesizer` network and the `HuBERT` embedder. For a deep dive into how these models are cached and swapped, see [Model Loading and Management](#5.2).

### Pipeline Class
The `Pipeline` class in [rvc/infer/pipeline.py:165-171]() contains the logic for the actual conversion process. It coordinates feature extraction, F0 estimation, and the generator forward pass. Detailed execution steps are documented in [Voice Conversion Process](#5.1).

### F0 Predictors
Pitch extraction is handled by specialized classes in [rvc/lib/predictors/f0.py]().
- **RMVPE**: A robust, default predictor [rvc/lib/predictors/f0.py:10-23]().
- **CREPE**: High-accuracy pitch tracking [rvc/lib/predictors/f0.py:25-57]().
- **FCPE**: Fast, low-latency predictor [rvc/lib/predictors/f0.py:59-89]().

For more information on pitch quantization and autotune, see [F0 Prediction and Audio Processing](#5.3).

## Inference Workflows

### Conversion Lifecycle
The system follows a linear progression from audio ingestion to final output. This includes optional pre-processing (like noise reduction) and mandatory feature extraction.

```mermaid
sequenceDiagram
    participant UI as Inference Tab
    participant VC as VoiceConverter
    participant PL as Pipeline
    participant SYN as Synthesizer
    
    UI->>VC: convert_audio(params)
    VC->>VC: load_hubert()
    VC->>VC: get_vc()
    VC->>PL: pipeline(audio)
    PL->>PL: get_f0()
    PL->>PL: voice_conversion()
    PL->>SYN: net_g.infer()
    SYN-->>PL: raw_audio
    PL-->>VC: converted_audio
    VC->>VC: post_process_audio()
    VC-->>UI: output_path
```

**Sources:** [rvc/infer/infer.py:193-348](), [rvc/infer/pipeline.py:301-384]()

### TTS Integration
Applio integrates with `edge-tts` to provide text-to-speech capabilities. The resulting audio is automatically routed through the RVC inference pipeline to apply a custom voice model.
- **Voice Selection:** Users can choose from a variety of voices defined in `tts_voices.json` [tabs/tts/tts.py:31-37]().
- **Workflow:** Text is synthesized to a temporary file, which is then passed to `VoiceConverter.convert_audio()` [tabs/tts/tts.py:157-168]().

## Audio Processing & Post-Processing

### Fundamental Frequency (F0)
The system adjusts pitch using `Autotune` and `proposed_pitch` logic. The `Autotune` class snaps frequencies to the nearest musical note based on a reference frequency dictionary [rvc/infer/pipeline.py:85-162]().

### Pedalboard Chain
After conversion, the audio can be enhanced using a chain of effects in `post_process_audio` [rvc/infer/infer.py:129-192](). This includes:
- **Dynamics:** Limiter, Compressor, Gain.
- **Modulation:** Chorus, Distortion, Bitcrush.
- **Space:** Reverb, Delay.

For details on effect parameters, see [Post-processing Effects](#5.4).

### Format Management
The system handles conversion between various audio formats (WAV, MP3, FLAC, etc.) and ensures sample rate consistency using `librosa` and `soxr` [rvc/infer/infer.py:94-128]().

**Sources:** [rvc/infer/infer.py:76-92](), [rvc/infer/pipeline.py:35-82](), [tabs/inference/inference.py:38-52]()

---

# Page: Voice Conversion Process

# Voice Conversion Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core.py](core.py)
- [rvc/infer/infer.py](rvc/infer/infer.py)
- [rvc/infer/pipeline.py](rvc/infer/pipeline.py)
- [rvc/lib/predictors/f0.py](rvc/lib/predictors/f0.py)
- [tabs/train/train.py](tabs/train/train.py)

</details>



This document provides a detailed technical breakdown of how voice conversion is performed during inference in Applio. It covers the step-by-step process from audio input to converted output, including model loading, feature extraction, neural network processing, and post-processing effects.

For information about model loading and management during inference, see **5.2 Model Loading and Management**. For details about fundamental frequency extraction, see **5.3 F0 Prediction and Audio Processing**.

## Overview and Architecture

The voice conversion process in Applio follows a multi-stage pipeline that transforms source audio into target voice characteristics while preserving content and prosody. The process is orchestrated by the `VoiceConverter` class and executed through a series of coordinated components.

### Natural Language to Code Entity Space: Inference Orchestration
```mermaid
flowchart TD
    A["`run_infer_script()`<br/>core.py"] --> B["`VoiceConverter()`<br/>rvc/infer/infer.py"]
    B --> C["`load_hubert()`<br/>Embedder Loading"]
    B --> D["`convert_audio()`<br/>Execution Loop"]
    
    D --> E["`load_audio_infer()`<br/>Audio Loading"]
    D --> F["`Pipeline.pipeline()`<br/>rvc/infer/pipeline.py"]
    
    F --> G["`get_f0()`<br/>Pitch Extraction"]
    F --> H["`voice_conversion()`<br/>Neural Processing"]
    
    H --> I["`post_process_audio()`<br/>Effects & Cleanup"]
    I --> J["`convert_audio_format()`<br/>Output Generation"]
```
**Sources:** [core.py:55-182](), [rvc/infer/infer.py:40-61](), [rvc/infer/pipeline.py:165-170]()

## Entry Points and Orchestration

The voice conversion process begins through several entry points that converge on the core inference pipeline:

| Entry Point | Function | Purpose |
|-------------|----------|---------|
| CLI | `run_infer_script()` | Command-line inference for single files [core.py:55-182]() |
| Batch Processing | `run_batch_infer_script()` | Multiple file processing in a folder [core.py:185-316]() |
| TTS Integration | `run_tts_script()` | Text-to-speech generation followed by RVC conversion [core.py:320-410]() |
| Web UI | Gradio interface | Interactive conversion via the Inference Tab [tabs/inference/inference.py]() |

The main orchestration function `run_infer_script()` accepts parameters controlling every aspect of the conversion process, from basic settings like `pitch` and `index_rate` to advanced post-processing effects like `reverb`, `chorus`, and `distortion` [core.py:55-115](). The function builds a comprehensive `kwargs` dictionary and passes it to `VoiceConverter.convert_audio()` [core.py:177-178]().

**Sources:** [core.py:55-410](), [rvc/infer/infer.py:202-348]()

## Model Loading and Setup

Before conversion can begin, the system must load and configure the voice model, index file, and embedder model. The `VoiceConverter` class manages these assets.

- **Generator Network**: The `Synthesizer` class implements the neural vocoder [rvc/lib/algorithm/synthesizers.py]().
- **Embedder Model**: HuBERT or ContentVec models are loaded via `load_hubert()` to extract speaker-independent features [rvc/infer/infer.py:63-74]().
- **Device Management**: The system utilizes `rvc.configs.config.Config` to determine the execution device (CUDA, MPS, or CPU) [rvc/infer/infer.py:49]().

**Sources:** [rvc/infer/infer.py:40-74](), [rvc/lib/utils.py:106-156]()

## Audio Preprocessing and Loading

Audio preprocessing prepares the input for the neural network by standardizing format and normalizing amplitude levels.

- **Format Standardization**: `load_audio_infer` converts input to mono and resamples to 16kHz for the embedder [rvc/lib/utils.py:53-86]().
- **Audio Splitting**: If `split_audio` is enabled, the input is segmented using `process_audio` based on silence detection to prevent VRAM overflow on long files [rvc/lib/tools/split_audio.py:5-26]().
- **Noise Reduction**: Optional noise reduction can be applied to the input signal using `remove_audio_noise` which utilizes the `noisereduce` library [rvc/infer/infer.py:76-93]().

**Sources:** [rvc/lib/utils.py:53-86](), [rvc/lib/tools/split_audio.py:5-26](), [rvc/infer/infer.py:255-287]()

## Feature Extraction and Index Retrieval

Feature extraction transforms raw audio into speaker-independent content representations. This is a critical step that separates linguistic content from speaker identity.

### Natural Language to Code Entity Space: Feature Processing
```mermaid
flowchart TD
    A["`Audio Chunk (16kHz)`"] --> B["`hubert_model`"]
    B --> C["`model(feats)['last_hidden_state']`"]
    
    C --> D{"`Index Path Provided?`"}
    D -->|Yes| E["`faiss.read_index()`"]
    D -->|No| F["`F.interpolate(scale_factor=2)`"]
    
    E --> G["`index.search(npy, k=8)`"]
    G --> H["`index_rate blending`"]
    H --> F
    
    F --> I["`Upsampled Features`"]
```

The process involves:
1. **Content Encoding**: The HuBERT model extracts hidden states from the 16kHz audio [rvc/infer/pipeline.py:365-375]().
2. **Speaker Embedding Retrieval**: If an `.index` file is provided, the system uses `faiss` to perform a K-Nearest Neighbors search against training features [rvc/infer/pipeline.py:328-356]().
3. **Feature Blending**: The retrieved features are blended with the extracted features based on the `index_rate` [rvc/infer/pipeline.py:351-356]().
4. **Temporal Upsampling**: Features are interpolated to match the higher sampling rate required by the `Synthesizer` [rvc/infer/pipeline.py:382-384]().

**Sources:** [rvc/infer/pipeline.py:301-397](), [rvc/lib/utils.py:31-35]()

## F0 (Pitch) Extraction

Fundamental frequency extraction is crucial for preserving prosody. Applio supports multiple F0 extraction algorithms:

- **RMVPE**: Robust Minimum Variance Pitch Estimation, the default for high quality and speed [rvc/lib/predictors/f0.py:10-23]().
- **CREPE**: A convolutional neural network for pitch estimation [rvc/lib/predictors/f0.py:25-56]().
- **FCPE**: Fast Conditioned Pitch Estimator [rvc/lib/predictors/f0.py:59-89]().

The `Pipeline.get_f0` method orchestrates these predictors and applies optional processing:
- **Autotune**: Snaps the F0 contour to the nearest musical notes using `Autotune.autotune_f0` [rvc/infer/pipeline.py:151-162]().
- **Pitch Shifting**: Adjusts the key by a specified number of semitones [rvc/infer/pipeline.py:265-270]().

**Sources:** [rvc/infer/pipeline.py:200-299](), [rvc/lib/predictors/f0.py:1-89]()

## Neural Network Forward Pass

The core conversion happens in `Pipeline.voice_conversion`. The upsampled content features and the extracted F0 (if the model uses F0) are fed into the `Synthesizer`.

- **Protection Mechanism**: The `protect` parameter blends the original features with converted features to safeguard voiced segments and consonants from artifacts [rvc/infer/pipeline.py:456-477]().
- **Synthesis**: The `net_g.infer` (Generator) produces the raw waveform from the processed features [rvc/infer/pipeline.py:481-488]().

**Sources:** [rvc/infer/pipeline.py:398-495](), [rvc/lib/algorithm/synthesizers.py]()

## Post-processing and Effects

After synthesis, Applio applies a chain of audio effects using the `Pedalboard` library in `VoiceConverter.post_process_audio` [rvc/infer/infer.py:129-192]().

Supported effects include:
- **Spatial**: `Reverb` (room size, damping) [rvc/infer/infer.py:135-144]().
- **Dynamics**: `Limiter`, `Compressor`, and `Gain` [rvc/infer/infer.py:148-156, 175-182]().
- **Modulation**: `Chorus` and `PitchShift` [rvc/infer/infer.py:145-147, 160-168]().
- **Creative**: `Distortion`, `Bitcrush`, and `Delay` [rvc/infer/infer.py:157-159, 169-171, 183-188]().

Finally, the audio is exported to the requested format (e.g., MP3, FLAC) using `convert_audio_format` [rvc/infer/infer.py:95-127]().

**Sources:** [rvc/infer/infer.py:95-192](), [rvc/lib/tools/split_audio.py:29-79]()

---

# Page: Model Loading and Management

# Model Loading and Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rvc/infer/infer.py](rvc/infer/infer.py)
- [rvc/infer/pipeline.py](rvc/infer/pipeline.py)
- [rvc/lib/predictors/f0.py](rvc/lib/predictors/f0.py)
- [rvc/lib/tools/gdown.py](rvc/lib/tools/gdown.py)
- [rvc/lib/tools/model_download.py](rvc/lib/tools/model_download.py)
- [rvc/train/process/extract_index.py](rvc/train/process/extract_index.py)
- [rvc/train/process/extract_model.py](rvc/train/process/extract_model.py)
- [rvc/train/process/model_information.py](rvc/train/process/model_information.py)
- [rvc/train/train.py](rvc/train/train.py)
- [rvc/train/utils.py](rvc/train/utils.py)
- [tabs/download/download.py](tabs/download/download.py)
- [tabs/extra/model_information.py](tabs/extra/model_information.py)

</details>



This document describes how Applio loads, caches, and manages the various types of models required for voice conversion during inference. This covers the loading mechanisms, caching strategies, model types, and memory management for optimal performance.

## Overview

Applio's model management system handles multiple types of models simultaneously:

- **Voice conversion models** (`.pth` files) containing the trained generator networks and metadata.
- **Index files** (`.index` files) containing FAISS indices for speaker embedding retrieval.
- **Embedder models** (HuBERT variants) for audio feature extraction.
- **Pretrained models** used as initialization points for training.

The system implements intelligent caching via the `VoiceConverter` class to avoid redundant loading operations and provides weight stripping (`extract_model`) for efficient distribution.

## Model Types and Storage Structure

### Directory Organization
Voice models and their associated indices are stored within the `logs/` directory, while fixed assets like embedders reside in `rvc/models/`.

| Model Type | Location | Purpose |
|------------|----------|---------|
| Voice Models | `logs/{model_name}/{model_name}.pth` | Trained generator networks and config [rvc/train/process/extract_model.py:110-111]() |
| Index Files | `logs/{model_name}/{model_name}.index` | FAISS indices for embedding retrieval [rvc/train/process/extract_index.py:22-23]() |
| Embedders | `rvc/models/embedders/` | Feature extraction models (ContentVec, etc.) [rvc/infer/infer.py:71-72]() |
| Pretraineds | `rvc/models/pretraineds/custom/` | Training initialization models [tabs/download/download.py:123-124]() |

### Code Entity Space to System Names
The following diagram maps internal class attributes and functions to their roles in the model management lifecycle.

```mermaid
graph TB
    subgraph "VoiceConverter Class [rvc/infer/infer.py]"
        VC_Class["VoiceConverter"]
        VC_NetG["self.net_g (Synthesizer)"]
        VC_Hubert["self.hubert_model"]
        VC_Cpt["self.cpt (Checkpoint Dict)"]
        
        Load_H["load_hubert()"]
        Load_M["load_model()"]
    end

    subgraph "Model Extraction [rvc/train/process/extract_model.py]"
        Ext_Fn["extract_model()"]
        Strip_W["Weight Stripping (half precision)"]
    end

    VC_Class --> Load_M
    Load_M --> VC_Cpt
    VC_Cpt --> VC_NetG
    Load_H --> VC_Hubert
    Ext_Fn --> Strip_W
    Strip_W --> Pth_File[".pth File"]
```
Sources: [rvc/infer/infer.py:40-61](), [rvc/train/process/extract_model.py:27-64]()

## The `.pth` File Structure

Applio uses a specialized `.pth` structure created by `extract_model`. Unlike raw training checkpoints, these files are optimized for inference by stripping training-only components (like the discriminator or optimizer states) and converting weights to half-precision (`fp16`).

### Metadata Fields
The `extract_model` function injects a dictionary containing:
- `weight`: The generator weights (`Synthesizer`) converted to `.half()` [rvc/train/process/extract_model.py:61-64]().
- `config`: A list of architecture hyperparameters (filter length, channels, layers, etc.) [rvc/train/process/extract_model.py:65-84]().
- `model_info`: Metadata including `model_hash`, `author`, `creation_date`, and `embedder_model` [rvc/train/process/extract_model.py:86-100]().

Sources: [rvc/train/process/extract_model.py:60-100]()

## Model Information Inspection

The `model_information` function in `rvc/train/process/model_information.py` is used to inspect `.pth` files without fully initializing the inference pipeline. It extracts and prettifies the metadata stored during the extraction process.

```python
def model_information(path):
    model_data = torch.load(path, map_location="cpu", weights_only=True)
    # ... extracts model_name, epoch, sr, f0, author, embedder_model ...
    return formatted_string
```
Sources: [rvc/train/process/model_information.py:15-47]()

## Model Loading and Caching (`get_vc`)

The `VoiceConverter` class manages the lifecycle of loaded models. It uses a caching mechanism to ensure that if the same model is requested multiple times, it is not reloaded from disk.

### Loading Logic Flow
When a model is requested for inference:
1. **Cache Check**: The system checks if `self.loaded_model` matches the requested path [rvc/infer/infer.py:429-437]().
2. **Model Loading**: If not cached, `load_model` uses `torch.load` with `weights_only=True` for security [rvc/infer/infer.py:454-465]().
3. **Weight Mapping**: `load_checkpoint` (used in training) or the internal `VoiceConverter` logic handles key replacement to ensure compatibility between different PyTorch versions (e.g., mapping `.weight_v` to `.parametrizations.weight.original1`) [rvc/train/utils.py:48-55]().
4. **Synthesizer Initialization**: The `Synthesizer` is initialized using the `config` list found inside the `.pth` file [rvc/infer/infer.py:472-488]().

```mermaid
sequenceDiagram
    participant App as app.py / core.py
    participant VC as VoiceConverter
    participant Disk as File System

    App->>VC: get_vc(model_path)
    VC->>VC: Check self.loaded_model
    alt Not Cached
        VC->>Disk: torch.load(model_path)
        Disk-->>VC: cpt (Checkpoint)
        VC->>VC: setup_network(cpt)
        Note over VC: Initialize Synthesizer with config
        VC->>VC: Set self.loaded_model = model_path
    else Cached
        Note over VC: Return existing instance
    end
    VC-->>App: Model Ready
```
Sources: [rvc/infer/infer.py:416-437](), [rvc/infer/infer.py:467-488](), [rvc/train/utils.py:34-55]()

## Weight Stripping (`extract_model`)

During training, checkpoints contain large amounts of data (optimizer states, discriminator weights) unnecessary for inference. The `extract_model` process prepares a model for distribution:

1. **Filtering**: It iterates through the checkpoint and excludes keys containing `enc_q` (encoder quantizer used only in training) [rvc/train/process/extract_model.py:62]().
2. **Precision Reduction**: It converts the remaining generator weights to half-precision (`.half()`) to reduce file size by ~50% [rvc/train/process/extract_model.py:62]().
3. **Metadata Injection**: It saves the specific `hps` (hyperparameters) required to reconstruct the model architecture during `get_vc` [rvc/train/process/extract_model.py:65-84]().

Sources: [rvc/train/process/extract_model.py:27-111]()

## Index File Management

Index files (`.index`) are managed separately from the `.pth` weights. They are generated using `faiss` and `sklearn.cluster.MiniBatchKMeans` to index the features extracted during training.

1. **Generation**: Features are concatenated and clustered if they exceed 200,000 vectors [rvc/train/process/extract_index.py:43-60]().
2. **IVF Indexing**: A `Flat` IVF index is created using `faiss.index_factory(768, "IVF...,Flat")` [rvc/train/process/extract_index.py:65]().
3. **Loading**: During inference, the `Pipeline` class loads the index using `faiss.read_index` [rvc/infer/pipeline.py:438-444]().

Sources: [rvc/train/process/extract_index.py:43-75](), [rvc/infer/pipeline.py:438-444]()

## Download and Retrieval

Applio provides utilities to retrieve models from external sources like Hugging Face or Google Drive.

- **`model_download_pipeline`**: Orchestrates downloading, unzipping, and organizing files into the `logs/` directory [rvc/lib/tools/model_download.py:162-171]().
- **`gdown` integration**: A custom implementation to handle Google Drive confirmation pages and large file downloads [rvc/lib/tools/gdown.py:100-130]().
- **Drop Model**: The UI allows users to drop `.pth` and `.index` files, which are then automatically formatted and moved to the correct log subfolder [tabs/download/download.py:29-53]().

Sources: [rvc/lib/tools/model_download.py:162-192](), [tabs/download/download.py:29-55]()

---

# Page: F0 Prediction and Audio Processing

# F0 Prediction and Audio Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rvc/configs/config.py](rvc/configs/config.py)
- [rvc/infer/infer.py](rvc/infer/infer.py)
- [rvc/infer/pipeline.py](rvc/infer/pipeline.py)
- [rvc/lib/algorithm/commons.py](rvc/lib/algorithm/commons.py)
- [rvc/lib/predictors/F0Extractor.py](rvc/lib/predictors/F0Extractor.py)
- [rvc/lib/predictors/RMVPE.py](rvc/lib/predictors/RMVPE.py)
- [rvc/lib/predictors/f0.py](rvc/lib/predictors/f0.py)
- [rvc/lib/tools/analyzer.py](rvc/lib/tools/analyzer.py)
- [rvc/train/mel_processing.py](rvc/train/mel_processing.py)

</details>



This document covers Applio's fundamental frequency (F0) prediction and audio processing systems, which are critical components of the voice conversion pipeline. F0 prediction extracts pitch information from audio signals, while the audio processing pipeline handles spectrogram computation, mel-frequency analysis, and other signal processing operations required for voice conversion.

## F0 Prediction Overview

Applio supports multiple F0 prediction algorithms to extract pitch information from audio signals. The system provides a unified interface through the `F0Extractor` class and the `Pipeline.get_f0` method, supporting different underlying algorithms optimized for various use cases.

### F0 Prediction Class Relationships

```mermaid
graph TD
    subgraph "High Level Interface"
        F0Ext["F0Extractor Class<br/>(rvc/lib/predictors/F0Extractor.py)"]
        PipeF0["Pipeline.get_f0<br/>(rvc/infer/pipeline.py)"]
    end
    
    subgraph "Algorithm Wrappers"
        RM["RMVPE Class<br/>(rvc/lib/predictors/f0.py)"]
        CR["CREPE Class<br/>(rvc/lib/predictors/f0.py)"]
        FC["FCPE Class<br/>(rvc/lib/predictors/f0.py)"]
    end
    
    subgraph "Model Implementations"
        RM_P["RMVPE0Predictor<br/>(rvc/lib/predictors/RMVPE.py)"]
        CR_L["torchcrepe library"]
        FC_L["torchfcpe library"]
    end
    
    F0Ext --> RM
    F0Ext --> CR
    F0Ext --> FC
    
    PipeF0 --> RM
    PipeF0 --> CR
    PipeF0 --> FC
    
    RM --> RM_P
    CR --> CR_L
    FC --> FC_L
```

**Sources:** [rvc/lib/predictors/F0Extractor.py:19-88](), [rvc/infer/pipeline.py:200-210](), [rvc/lib/predictors/f0.py:10-89]()

## F0 Extractor Interface

The `F0Extractor` class provides a unified interface for F0 prediction, primarily used during the feature extraction stage of training. It handles audio loading, resampling, and method dispatch.

### Key Class Attributes
- `wav_path`: Path to the input audio file [rvc/lib/predictors/F0Extractor.py:20]().
- `sample_rate`: Target sampling rate (default 44100) [rvc/lib/predictors/F0Extractor.py:21]().
- `f0_min/f0_max`: Pitch range boundaries (50-1600 Hz) [rvc/lib/predictors/F0Extractor.py:23-24]().
- `method`: Choice of "rmvpe", "crepe", or "fcpe" [rvc/lib/predictors/F0Extractor.py:25]().

**Sources:** [rvc/lib/predictors/F0Extractor.py:18-26]()

## RMVPE Implementation

RMVPE (Robust Multi-view Vocal Pitch Estimation) is the primary F0 prediction method in Applio. It uses a DeepUnet architecture combined with a BiGRU to estimate pitch from mel-spectrograms.

### RMVPE Architecture

```mermaid
graph TD
    Input["Input Audio (16kHz)"] --> MelSpec["MelSpectrogram (N_MELS=128)"]
    
    subgraph "DeepUnet Structure"
        Encoder["Encoder<br/>(5 ResEncoderBlocks)"]
        Inter["Intermediate<br/>(4 ResEncoderBlocks)"]
        Decoder["Decoder<br/>(5 ResDecoderBlocks)"]
    end
    
    MelSpec --> Encoder
    Encoder --> Inter
    Inter --> Decoder
    
    subgraph "Pitch Classification Head"
        CNN["CNN Layer"]
        BiGRU["BiGRU (Bidirectional GRU)"]
        FC["Linear + Sigmoid"]
    end
    
    Decoder --> CNN
    CNN --> BiGRU
    BiGRU --> FC --> Output["N_CLASS=360 Pitch Classes"]
```

**Sources:** [rvc/lib/predictors/RMVPE.py:9-10](), [rvc/lib/predictors/RMVPE.py:289-350](), [rvc/lib/predictors/RMVPE.py:420-441]()

### Neural Network Components
- **ConvBlockRes**: A convolutional block with residual connections using `BatchNorm2d` and `ReLU` [rvc/lib/predictors/RMVPE.py:13-58]().
- **ResEncoderBlock**: Combines multiple `ConvBlockRes` units followed by `AvgPool2d` for downsampling [rvc/lib/predictors/RMVPE.py:60-92]().
- **ResDecoderBlock**: Uses `ConvTranspose2d` for upsampling and concatenates skip connections from the encoder [rvc/lib/predictors/RMVPE.py:175-213]().

## Inference-Time F0 Processing

During inference, the `Pipeline` class applies several post-processing steps to the extracted F0 contour to improve musicality and consistency.

### Autotune and Pitch Adjustment
- **Autotune**: The `Autotune` class snaps F0 frequencies to the nearest musical note frequency defined in `self.note_dict` [rvc/infer/pipeline.py:85-162]().
- **Pitch Shifting**: F0 values are multiplied by `2^(pitch/12)` to perform semitone-based key transposition [rvc/infer/pipeline.py:270-271]().
- **Proposed Pitch**: An optional adjustment that filters pitch values based on a threshold (default 155 Hz) [rvc/infer/pipeline.py:209-210]().

### Coarse vs. Fine F0
The system generates two versions of F0 for the generator:
1. **Coarse F0**: Quantized into 256 bins for models using quantized pitch embeddings [rvc/infer/pipeline.py:274-279]().
2. **Fine F0**: The raw floating-point frequency values used for continuous pitch guidance [rvc/infer/pipeline.py:281]().

**Sources:** [rvc/infer/pipeline.py:151-162](), [rvc/infer/pipeline.py:270-281]()

## Audio Processing Pipeline

Applio performs several signal processing operations to prepare audio for the neural networks.

### Butterworth Pre-filter
A high-pass Butterworth filter is applied to input audio to remove low-frequency noise below 48Hz.
- **Order**: 5 [rvc/infer/pipeline.py:22]().
- **Cutoff**: 48 Hz [rvc/infer/pipeline.py:23]().
- **Implementation**: `signal.butter` is used to generate filter coefficients `bh` and `ah` [rvc/infer/pipeline.py:25-27]().

### RMS Normalization
The `AudioProcessor.change_rms` function adjusts the volume envelope of converted audio to match the source audio. It uses `librosa.feature.rms` to calculate energy levels and `torch.nn.functional.interpolate` to align the envelopes before blending according to a specified `rate` [rvc/infer/pipeline.py:35-82]().

### Mel-Spectrogram Extraction
For training and RMVPE, audio is converted to log-mel spectrograms:
- **STFT**: `spectrogram_torch` computes the magnitude using a cached Hann window [rvc/train/mel_processing.py:9-50]().
- **Mel Conversion**: `spec_to_mel_torch` applies a mel filter bank generated by `librosa.filters.mel` [rvc/train/mel_processing.py:53-78]().

**Sources:** [rvc/infer/pipeline.py:22-27](), [rvc/infer/pipeline.py:30-82](), [rvc/train/mel_processing.py:81-102]()

## Pedalboard Post-Processing

After voice conversion, the `VoiceConverter.post_process_audio` method can apply a chain of VST-like effects using the `pedalboard` library.

| Effect | Key Parameters | Implementation |
| :--- | :--- | :--- |
| **Reverb** | `room_size`, `wet_level`, `damping` | [rvc/infer/infer.py:135-144]() |
| **Compressor** | `threshold_db`, `ratio`, `attack_ms` | [rvc/infer/infer.py:175-182]() |
| **Limiter** | `threshold_db`, `release_ms` | [rvc/infer/infer.py:148-153]() |
| **Distortion** | `drive_db` | [rvc/infer/infer.py:157-159]() |
| **Chorus** | `rate_hz`, `depth`, `mix` | [rvc/infer/infer.py:160-168]() |

**Sources:** [rvc/infer/infer.py:129-190]()

---

# Page: Post-processing Effects

# Post-processing Effects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/formant_shift/f2m.json](assets/formant_shift/f2m.json)
- [assets/formant_shift/m2f.json](assets/formant_shift/m2f.json)
- [assets/formant_shift/random.json](assets/formant_shift/random.json)
- [rvc/infer/infer.py](rvc/infer/infer.py)
- [rvc/infer/pipeline.py](rvc/infer/pipeline.py)
- [rvc/lib/predictors/f0.py](rvc/lib/predictors/f0.py)
- [tabs/inference/inference.py](tabs/inference/inference.py)
- [tabs/tts/tts.py](tabs/tts/tts.py)

</details>



This document covers Applio's post-processing effects system, which applies audio enhancements and restorative processing after the core voice conversion inference. Post-processing occurs after the Synthesizer generates the audio and before the final export.

## Overview

Applio's post-processing system provides a collection of audio effects designed to enhance the converted voice, manage volume consistency, and reduce artifacts. The system comprises three main layers:
1.  **Pedalboard Chain**: A sequence of creative and corrective effects (reverb, limiter, compressor, etc.).
2.  **RMS Volume Blending**: Matching the volume envelope of the converted audio to the original input.
3.  **Restorative Processing**: Noise reduction and formant shifting.

Sources: [rvc/infer/infer.py:129-133](), [rvc/infer/pipeline.py:30-34](), [rvc/infer/infer.py:76-84]()

## Post-processing Architecture

The following diagram illustrates the data flow from the raw Synthesizer output through the various enhancement layers.

```mermaid
flowchart TD
    Synthesizer["Synthesizer Output (Tensor)"] --> ToNumpy["Convert to NumPy"]
    ToNumpy --> RMSLayer["RMS Volume Blending (AudioProcessor.change_rms)"]
    RMSLayer --> NoiseRedCheck{"Noise Reduction enabled?"}
    
    NoiseRedCheck -->|Yes| NR["VoiceConverter.remove_audio_noise (noisereduce)"]
    NoiseRedCheck -->|No| FormantCheck{"Formant Shift enabled?"}
    NR --> FormantCheck
    
    FormantCheck -->|Yes| FS["Formant Shifting (stft/praat-like)"]
    FormantCheck -->|No| PedalboardCheck{"post_process enabled?"}
    FS --> PedalboardCheck
    
    PedalboardCheck -->|Yes| PB["VoiceConverter.post_process_audio (Pedalboard)"]
    PedalboardCheck -->|No| FinalAudio["Final Audio Export"]
    
    subgraph "Pedalboard Chain (Ordered)"
        direction TB
        PB_1["Reverb"] --> PB_2["PitchShift"]
        PB_2 --> PB_3["Limiter"]
        PB_3 --> PB_4["Gain"]
        PB_4 --> PB_5["Distortion"]
        PB_5 --> PB_6["Chorus"]
        PB_6 --> PB_7["Bitcrush"]
        PB_7 --> PB_8["Clipping"]
        PB_8 --> PB_9["Compressor"]
        PB_9 --> PB_10["Delay"]
    end
    
    PB --> PB_1
    PB_10 --> FinalAudio
```

Sources: [rvc/infer/infer.py:134-192](), [rvc/infer/pipeline.py:35-82](), [rvc/infer/infer.py:321-347]()

## RMS Volume Blending

To prevent the converted voice from sounding "flat" or losing the dynamic expression of the original performance, Applio uses the `AudioProcessor.change_rms` method. 

This function calculates the Root Mean Square (RMS) energy envelopes for both the source (input) audio and the target (converted) audio. It then applies a linear interpolation to match the target's envelope to the source's envelope based on a user-defined `rms_mix_rate`.

- **Function**: `AudioProcessor.change_rms` [rvc/infer/pipeline.py:35-82]()
- **Implementation**: Uses `librosa.feature.rms` for energy detection and `torch.nn.functional.interpolate` for temporal alignment [rvc/infer/pipeline.py:53-74]().
- **Formula**: `adjusted_audio = target_audio * (rms1^(1-rate) * rms2^(rate-1))` [rvc/infer/pipeline.py:78-81]().

Sources: [rvc/infer/pipeline.py:35-82]()

## Restorative Processing

### Noise Reduction
Applio integrates the `noisereduce` library via the `VoiceConverter.remove_audio_noise` static method. This is typically used to clean up artifacts that may have been amplified during the inference process.
- **Strength**: Controlled by `reduction_strength` (default 0.7) [rvc/infer/infer.py:76-83]().
- **Library**: `noisereduce` [rvc/infer/infer.py:10]().

### Formant Shifting
Formant shifting allows for adjusting the "vocal size" or timbre without changing the pitch. This is managed through preset files in `assets/formant_shift/`.
- **Presets**: Files like `m2f.json` (Male to Female) and `f2m.json` (Female to Male) contain `formant_qfrency` and `formant_timbre` values [assets/formant_shift/m2f.json:1-4](), [assets/formant_shift/f2m.json:1-4]().
- **UI Logic**: `update_sliders_formant` loads these values into the inference tab [tabs/inference/inference.py:156-164]().

Sources: [rvc/infer/infer.py:76-92](), [tabs/inference/inference.py:156-164]()

## Pedalboard Effects Chain

The `VoiceConverter.post_process_audio` method utilizes the `Pedalboard` library to chain professional-grade audio effects.

### Effect Processing Order
The order in which effects are added to the `board` is critical to avoid feedback loops or unwanted distortion:

| Order | Effect | Purpose | Implementation Class |
| :--- | :--- | :--- | :--- |
| 1 | **Reverb** | Adds spatial depth. | `Reverb` [rvc/infer/infer.py:136-144]() |
| 2 | **Pitch Shift** | Fine-tuning transposition. | `PitchShift` [rvc/infer/infer.py:145-147]() |
| 3 | **Limiter** | Prevents digital clipping. | `Limiter` [rvc/infer/infer.py:148-153]() |
| 4 | **Gain** | Final volume adjustment. | `Gain` [rvc/infer/infer.py:154-156]() |
| 5 | **Distortion** | Adds harmonic saturation. | `Distortion` [rvc/infer/infer.py:157-159]() |
| 6 | **Chorus** | Modulates delay for thickness. | `Chorus` [rvc/infer/infer.py:160-168]() |
| 7 | **Bitcrush** | Lo-fi bit reduction. | `Bitcrush` [rvc/infer/infer.py:169-171]() |
| 8 | **Clipping** | Hard saturation. | `Clipping` [rvc/infer/infer.py:172-174]() |
| 9 | **Compressor** | Balances dynamic range. | `Compressor` [rvc/infer/infer.py:175-182]() |
| 10 | **Delay** | Echo/Feedback effects. | `Delay` [rvc/infer/infer.py:183-186]() |

Sources: [rvc/infer/infer.py:129-192]()

## UI and Code Entity Mapping

The following diagram maps UI components in the Gradio interface to the underlying post-processing logic and configuration files.

```mermaid
graph LR
    subgraph "Gradio UI (tabs/inference/inference.py)"
        UI_Slider["RMS Mix Slider"]
        UI_PostCheck["Post-process Checkbox"]
        UI_Formant["Formant Presets Dropdown"]
    end

    subgraph "Core Logic (rvc/infer/)"
        Logic_RMS["AudioProcessor.change_rms"]
        Logic_PB["VoiceConverter.post_process_audio"]
        Logic_NR["VoiceConverter.remove_audio_noise"]
    end

    subgraph "Configuration (assets/)"
        JSON_Formant["formant_shift/*.json"]
        JSON_Preset["presets/*.json"]
    end

    UI_Slider -- "rms_mix_rate" --> Logic_RMS
    UI_PostCheck -- "enable_post_process" --> Logic_PB
    UI_Formant -- "load JSON" --> JSON_Formant
    JSON_Formant -- "update UI" --> UI_Formant
    Logic_PB -- "appends" --> PB_Effects["Pedalboard.append()"]
```

Sources: [tabs/inference/inference.py:143-164](), [rvc/infer/infer.py:129-192](), [rvc/infer/pipeline.py:35-41]()

## Implementation Details

### Configuration Flow
The parameters for these effects are passed from the UI via the `run_infer_script` or `run_batch_infer_script` commands [tabs/inference/inference.py:13](). These scripts invoke the `VoiceConverter.convert_audio` method, which serves as the orchestrator for the post-processing sequence.

### Resampling and Export
Before final saving, if a format other than WAV is requested (e.g., MP3, FLAC), the system uses `librosa.resample` with the `soxr_vhq` backend to ensure the audio matches standard sample rates supported by the target codec [rvc/infer/infer.py:105-123]().

Sources: [rvc/infer/infer.py:94-127](), [core.py:76-112]()

---

# Page: Real-time Processing

# Real-time Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rvc/realtime/audio.py](rvc/realtime/audio.py)
- [rvc/realtime/callbacks.py](rvc/realtime/callbacks.py)
- [rvc/realtime/client.py](rvc/realtime/client.py)
- [rvc/realtime/core.py](rvc/realtime/core.py)
- [rvc/realtime/pipeline.py](rvc/realtime/pipeline.py)
- [rvc/realtime/utils/torch.py](rvc/realtime/utils/torch.py)
- [rvc/realtime/utils/vad.py](rvc/realtime/utils/vad.py)
- [rvc/realtime/worker.py](rvc/realtime/worker.py)
- [tabs/realtime/main.js](tabs/realtime/main.js)
- [tabs/realtime/realtime.py](tabs/realtime/realtime.py)

</details>



The real-time processing system enables live voice conversion in Applio, allowing users to convert their voice as they speak with minimal latency. This system processes audio input from microphones or other devices, applies RVC voice conversion models, and outputs the transformed audio to speakers, virtual cables, or monitoring devices.

For batch voice conversion, see [Inference System](#5). For training models used in real-time processing, see [Training System](#4).

## Architecture Overview

The real-time processing system consists of several interconnected components working together to achieve low-latency voice conversion. It utilizes a worker-process model to separate the heavy ML inference from the audio I/O handling.

```mermaid
graph TB
    subgraph "Audio Input Layer"
        InputDevice["Input Audio Device"]
        AudioStream["Audio (sounddevice)"]
        InputGain["Input Gain Control"]
    end
    
    subgraph "Orchestration & Workers"
        AudioCallbacks["AudioCallbacks"]
        VoiceChangerWorker["VoiceChangerWorker (Multiprocessing)"]
        VoiceChanger["VoiceChanger (core)"]
    end
    
    subgraph "Processing Pipeline"
        Realtime["Realtime (core)"]
        Pipeline["Realtime_Pipeline"]
        RealtimeVC["RealtimeVoiceConverter"]
    end
    
    subgraph "Audio Analysis"
        VAD["VADProcessor"]
        TorchGate["TorchGate (Noise Reduction)"]
        Pedalboard["Pedalboard (Post-processing)"]
    end
    
    subgraph "Voice Conversion"
        F0Extraction["F0 Extraction (RMVPE/FCPE)"]
        Hubert["HubertModelWithFinalProj"]
        IndexRetrieval["IndexWrapper (FAISS)"]
        Synthesizer["Synthesizer (net_g)"]
    end
    
    subgraph "Audio Output Layer"
        PhaseVocoder["phase_vocoder (Crossfading)"]
        SOLA["SOLA Algorithm"]
        OutputDevice["Output Audio Device"]
    end
    
    InputDevice --> AudioStream
    AudioStream --> AudioCallbacks
    AudioCallbacks --> VoiceChangerWorker
    VoiceChangerWorker --> VoiceChanger
    VoiceChanger --> Realtime
    
    Realtime --> Pipeline
    Pipeline --> RealtimeVC
    
    Realtime --> VAD
    Realtime --> TorchGate
    Realtime --> Pedalboard
    
    Pipeline --> F0Extraction
    Pipeline --> Hubert
    Pipeline --> IndexRetrieval
    RealtimeVC --> Synthesizer
    
    VoiceChanger --> PhaseVocoder
    PhaseVocoder --> SOLA
    SOLA --> OutputDevice
```

**Real-time Processing System Architecture**

Sources: [rvc/realtime/callbacks.py:12-79](), [rvc/realtime/worker.py:13-50](), [rvc/realtime/core.py:98-172](), [rvc/realtime/pipeline.py:95-127]()

## Core Components

### RealtimeVoiceConverter
The `RealtimeVoiceConverter` class handles the loading of the RVC model weights and the initialization of the `Synthesizer` generator network. It is optimized for low-latency inference by stripping unnecessary parametrizations from the model after loading.

For details, see [Real-time Architecture](#6.1).

Sources: [rvc/realtime/pipeline.py:22-93]()

### Realtime_Pipeline
The `Realtime_Pipeline` manages the inference flow, including pitch (F0) extraction using methods like `RMVPE` or `FCPE`, and feature extraction via `Hubert`. It also handles the integration of the `IndexWrapper` for speaker embedding retrieval.

For details, see [Real-time Architecture](#6.1).

Sources: [rvc/realtime/pipeline.py:95-200]()

### VoiceChanger and Worker Lifecycle
The `VoiceChanger` class (in `core.py`) manages the `SOLA` (Synchronized Overlap-Add) algorithm and crossfade windows to ensure smooth audio transitions. To prevent blocking the UI or audio streams, the `VoiceChangerWorker` runs this logic in a separate `multiprocessing` loop, communicating via `input_q` and `output_q`.

For details, see [Real-time Architecture](#6.1).

Sources: [rvc/realtime/core.py:229-260](), [rvc/realtime/worker.py:13-49]()

## Audio Device Management

### sounddevice Integration
Applio uses the `sounddevice` library to interface with hardware. The `list_audio_device` function queries available hardware and filters them into `audio_input_device` and `audio_output_device` lists.

| Class/Function | Purpose |
|----------------|---------|
| `ServerAudioDevice` | Dataclass storing device index, name, and host API. |
| `list_audio_device()` | Queries PortAudio for all available devices. |
| `resolve_sample_rate()` | Determines the optimal rate (e.g., 48kHz) for the selected device. |

For details, see [Audio Device Management](#6.2).

Sources: [rvc/realtime/audio.py:16-96](), [rvc/realtime/audio.py:99-118]()

### Client-Side Processing (FastAPI & Weblets)
Applio supports a FastAPI-based client mode where audio processing is offloaded. On the web side, `AudioWorkletProcessor` nodes (`input-processor` and `playback-processor`) handle high-performance audio buffering in the browser to maintain a stable stream to the server.

For details, see [Audio Device Management](#6.2).

Sources: [rvc/realtime/client.py:13-19](), [tabs/realtime/main.js:53-169]()

## Performance Optimization

### Latency and VAD
To minimize latency, the system uses several strategies:
- **Voice Activity Detection (VAD):** The `VADProcessor` uses `webrtcvad` to skip inference on silent frames, significantly reducing GPU load.
- **Chunk Size Tuning:** Users can adjust the `block_frame` size to balance between low latency and audio stability.
- **Noise Reduction:** `TorchGate` provides real-time noise suppression before the conversion stage.

For details, see [Performance Optimization](#6.3).

Sources: [rvc/realtime/utils/vad.py:5-25](), [rvc/realtime/core.py:156-163](), [rvc/realtime/worker.py:87-97]()

### SOLA and Crossfading
To prevent "clicks" and "pops" during real-time conversion, the `VoiceChanger` implements a `phase_vocoder` and `SOLA` algorithm. It maintains a `sola_buffer` and applies `fade_in_window` / `fade_out_window` to overlapping chunks.

For details, see [Performance Optimization](#6.3).

Sources: [rvc/realtime/core.py:34-95](), [rvc/realtime/core.py:274-342]()

## Configuration and Settings

### Dynamic Parameter Hot-Swapping
The system supports updating parameters without restarting the audio stream. The `_apply_config` function in the worker loop handles hot-swapping:
- **Model Hot-swap:** Reloading `.pth` weights via `vc.load_model()`.
- **Index Update:** Updating the `IndexWrapper` for retrieval strength.
- **F0 Method:** Switching between `rmvpe` and `fcpe` on the fly.

Sources: [rvc/realtime/worker.py:51-210](), [rvc/realtime/client.py:18-220]()

### User Interface Integration
The `realtime_tab` in Gradio provides a comprehensive dashboard for these settings, utilizing `match_index` logic to automatically pair voice models with their corresponding FAISS indexes based on file naming conventions.

Sources: [tabs/realtime/realtime.py:142-216](), [tabs/realtime/realtime.py:310-400]()

---

# Page: Real-time Architecture

# Real-time Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rvc/realtime/audio.py](rvc/realtime/audio.py)
- [rvc/realtime/callbacks.py](rvc/realtime/callbacks.py)
- [rvc/realtime/client.py](rvc/realtime/client.py)
- [rvc/realtime/core.py](rvc/realtime/core.py)
- [rvc/realtime/pipeline.py](rvc/realtime/pipeline.py)
- [rvc/realtime/utils/torch.py](rvc/realtime/utils/torch.py)
- [rvc/realtime/utils/vad.py](rvc/realtime/utils/vad.py)
- [rvc/realtime/worker.py](rvc/realtime/worker.py)
- [tabs/realtime/main.js](tabs/realtime/main.js)
- [tabs/realtime/realtime.py](tabs/realtime/realtime.py)

</details>



This document describes the architecture and implementation of Applio's real-time voice conversion system. It covers how audio is captured from input devices, processed through the voice conversion pipeline, and output to target devices with minimal latency, as well as the specialized WebSocket-based client mode.

The real-time system enables live voice conversion suitable for applications like streaming, voice chat, and live performance. For batch audio processing, see [Voice Conversion Process](#5.1).

## System Overview

The real-time architecture consists of several interconnected layers that handle everything from audio device management to neural network inference. It supports both a local `sounddevice`-based loop and a FastAPI-powered WebSocket interface for remote or low-latency web-based client interaction.

### High-Level Architecture

```mermaid
graph TD
    subgraph "User Interface Layer"
        RealtimeTab["realtime_tab()"]
        ClientJS["tabs/realtime/main.js"]
    end
    
    subgraph "API & Remote Layer"
        FastAPI["rvc/realtime/client.py"]
        WS_Audio["/ws-audio"]
        WS_Config["/change-config"]
    end
    
    subgraph "Callback Orchestration Layer"
        AudioCallbacks["AudioCallbacks"]
        WorkerProcess["VoiceChangerWorker (Multiprocessing)"]
    end
    
    subgraph "Audio Device Management Layer"
        Audio["Audio"]
        AudioStream["sd.Stream"]
        ListDevices["list_audio_device()"]
    end
    
    subgraph "Core Processing Layer"
        VoiceChanger["VoiceChanger"]
        Realtime["Realtime"]
        SOLA["SOLA Algorithm (Phase Vocoder)"]
    end
    
    subgraph "Voice Conversion Pipeline"
        RealtimePipeline["Realtime_Pipeline"]
        RealtimeVoiceConverter["RealtimeVoiceConverter"]
        HubertModel["HubertModelWithFinalProj"]
    end
    
    RealtimeTab --> AudioCallbacks
    AudioCallbacks --> WorkerProcess
    WorkerProcess --> VoiceChanger
    AudioCallbacks --> Audio
    Audio --> AudioStream
    ClientJS -- "WebSocket" --> FastAPI
    FastAPI --> VoiceChanger
    VoiceChanger --> Realtime
    Realtime --> RealtimePipeline
    Realtime --> SOLA
    RealtimePipeline --> RealtimeVoiceConverter
    RealtimePipeline --> HubertModel
```

Sources: [tabs/realtime/realtime.py:310-893](), [rvc/realtime/callbacks.py:12-75](), [rvc/realtime/audio.py:120-136](), [rvc/realtime/client.py:13-113](), [rvc/realtime/worker.py:13-50]()

## Component Architecture

### Core Classes and Their Responsibilities

| Class | File | Primary Responsibility |
|-------|------|----------------------|
| `AudioCallbacks` | `rvc/realtime/callbacks.py` | High-level interface orchestrating `Audio` and `VoiceChangerWorker`. |
| `VoiceChangerWorker` | `rvc/realtime/worker.py` | Manages a background process for voice conversion to prevent UI blocking. |
| `Audio` | `rvc/realtime/audio.py` | Manages local hardware audio devices via `sounddevice`. |
| `VoiceChanger` | `rvc/realtime/core.py` | Orchestrates SOLA overlap-add, buffering, and recording logic. |
| `Realtime` | `rvc/realtime/core.py` | Core inference engine managing VAD, noise reduction, and resampling. |
| `Realtime_Pipeline` | `rvc/realtime/pipeline.py` | Handles feature extraction (HuBERT), F0 prediction, and index retrieval. |
| `RealtimeVoiceConverter` | `rvc/realtime/pipeline.py` | Loads `.pth` weights and manages the `Synthesizer` (generator) network. |

### Multiprocessing and Worker Lifecycle
To ensure that audio processing does not stutter during heavy CPU/GPU tasks or UI updates, Applio uses a `VoiceChangerWorker` which spawns a dedicated process using `multiprocessing`.

1. **Initialization**: `AudioCallbacks` initializes `VoiceChangerWorker` with a dictionary of settings [rvc/realtime/callbacks.py:55-79]().
2. **Execution**: The `_worker_loop` waits for audio blocks in an `input_q`, processes them via `vc.process_audio`, and pushes results to an `output_q` [rvc/realtime/worker.py:13-49]().
3. **Synchronization**: Config updates (like changing models or pitch) are sent via a `config_q` and applied between audio blocks [rvc/realtime/worker.py:20-25]().

Sources: [rvc/realtime/worker.py:13-50](), [rvc/realtime/callbacks.py:78-80]()

## Client Mode and WebSockets

The FastAPI client mode allows Applio to function as a server, receiving audio from a browser or remote client.

### Endpoints
- `/ws-audio`: Handles bi-directional binary audio streaming. The client sends a float32 PCM chunk, and the server returns the converted chunk [rvc/realtime/client.py:214-257]().
- `/change-config`: Receives JSON commands to hot-swap model parameters [rvc/realtime/client.py:18-212]().

### Browser-side Implementation (`main.js`)
The browser uses the **Web Audio API** and **Audio Worklets** for low-latency processing:
- `InputProcessor`: A worklet that slices mic input into uniform `block_frame` chunks and sends them via WebSocket [tabs/realtime/main.js:53-102]().
- `PlaybackProcessor`: A worklet that manages a circular buffer of returned audio to prevent crackling (underflow protection) [tabs/realtime/main.js:104-169]().

Sources: [rvc/realtime/client.py:13-40](), [tabs/realtime/main.js:53-102](), [tabs/realtime/main.js:104-169]()

## Data Flow: From Mic to Speaker

### Audio Pipeline Sequence

```mermaid
sequenceDiagram
    participant Mic as "Audio Input (48kHz)"
    participant ResampleIn as "Resample (16kHz)"
    participant VAD as "VAD Processor"
    participant HuBERT as "HuBERT/ContentVec"
    participant Index as "FAISS Index"
    participant Synth as "Synthesizer"
    participant SOLA as "SOLA Algorithm"
    participant Out as "Output (48kHz)"

    Mic->>ResampleIn: Mono float32 block
    ResampleIn->>VAD: 16kHz audio
    VAD->>VAD: is_speech() check
    alt Speech Detected
        VAD->>HuBERT: Extract features
        HuBERT->>Index: Feature retrieval (if enabled)
        Index->>Synth: Blended features + F0
        Synth->>SOLA: Windowed synthesized chunk
        SOLA->>Out: Overlap-add + Phase alignment
    else Silence
        VAD->>Out: Zero-filled block
    end
```

Sources: [rvc/realtime/core.py:129-223](), [rvc/realtime/pipeline.py:229-333](), [rvc/realtime/utils/vad.py:27-85]()

## Core Algorithms

### SOLA (Synchronous Overlap and Add)
To maintain a continuous stream without clicks, the `phase_vocoder` function performs a crossfade between the current block and the previous buffer. It aligns the phase in the frequency domain using a Real FFT (`rfft`) [rvc/realtime/core.py:34-95]().

The `VoiceChanger` class manages the `sola_buffer` and `fade_in/out` windows. It performs a crossfade of size `crossfade_frame` [rvc/realtime/core.py:274-315]().

### Hot-swapping Parameters
The system supports modifying model parameters without restarting the stream. The `_apply_config` function in the worker process (or the `/change-config` endpoint) handles:
- **Model Loading**: Calling `vc.load_model(path)` and `setup_network()` [rvc/realtime/worker.py:125-140]().
- **Buffer Reallocation**: If `crossfade_frame` or `extra_frame` sizes change, the buffers are deleted and `vc.vc_model.realloc()` is called [rvc/realtime/worker.py:66-80]().
- **F0 Method Change**: Swapping between `RMVPE`, `FCPE`, or `Crepe` on the fly [rvc/realtime/worker.py:195-199]().

Sources: [rvc/realtime/core.py:34-95](), [rvc/realtime/worker.py:51-220](), [rvc/realtime/client.py:18-212]()

## Audio Device Management

Applio uses `sounddevice` to query and manage hardware [rvc/realtime/audio.py:36-49]().

### Sample Rate Resolution
The function `resolve_sample_rate` determines the streaming rate. For **ASIO**, it respects the user-selected rate. For other APIs (MME, DirectSound, WASAPI), it defaults to the hardware's native `default_samplerate` to minimize OS-level resampling latency [rvc/realtime/audio.py:99-118]().

### Device Listing
`list_audio_device()` filters devices into `audio_input_device` and `audio_output_device` lists, providing metadata like `host_api` and `max_input_channels` [rvc/realtime/audio.py:50-96]().

Sources: [rvc/realtime/audio.py:36-118](), [tabs/realtime/realtime.py:15-17]()

## Summary of Key Metrics
- **Processing Rate**: Internally 16kHz for HuBERT and F0 extraction [rvc/realtime/core.py:30]().
- **Output Rate**: Defaults to 48kHz for high-fidelity output [rvc/realtime/core.py:31]().
- **Latency Reporting**: The system tracks conversion time in milliseconds, reported via `self.latency` in the `Audio` class [rvc/realtime/audio.py:188]().

Sources: [rvc/realtime/core.py:30-31](), [rvc/realtime/audio.py:185-191]()

---

# Page: Audio Device Management

# Audio Device Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rvc/realtime/audio.py](rvc/realtime/audio.py)
- [rvc/realtime/client.py](rvc/realtime/client.py)
- [rvc/realtime/pipeline.py](rvc/realtime/pipeline.py)
- [rvc/realtime/utils/torch.py](rvc/realtime/utils/torch.py)
- [rvc/realtime/utils/vad.py](rvc/realtime/utils/vad.py)
- [rvc/realtime/worker.py](rvc/realtime/worker.py)
- [tabs/realtime/realtime.py](tabs/realtime/realtime.py)
- [tabs/settings/sections/filter.py](tabs/settings/sections/filter.py)
- [tabs/settings/sections/realtime_audio.py](tabs/settings/sections/realtime_audio.py)
- [tabs/settings/settings.py](tabs/settings/settings.py)

</details>



This document describes Applio's audio device management system for real-time voice conversion. It covers device discovery, selection, configuration, and integration with the real-time processing pipeline.

## Purpose and Scope

The audio device management system handles the discovery, configuration, and management of audio input/output devices for real-time voice conversion. This includes microphones, speakers, virtual audio cables, and specialized audio interfaces supporting WASAPI and ASIO protocols. The system provides both programmatic APIs and user interface components for device selection and configuration.

## Device Discovery Architecture

The audio device discovery system uses the `sounddevice` library to query available audio hardware and validates device capabilities before presenting them to users.

```mermaid
graph TB
    subgraph "Device Discovery Flow"
        QueryDevices["sd.query_devices()"]
        QueryHostAPIs["sd.query_hostapis()"]
        FilterInput["Filter Input Devices<br/>max_input_channels > 0"]
        FilterOutput["Filter Output Devices<br/>max_output_channels > 0"]
        ValidateDevices["check_the_device()<br/>Test Device Accessibility"]
        CreateServerObjects["Create ServerAudioDevice Objects"]
    end
    
    subgraph "Device Types"
        InputDevices["Input Devices<br/>Microphones, Line-in"]
        OutputDevices["Output Devices<br/>Speakers, Virtual Cables"]
    end
    
    subgraph "Host API Support"
        WASAPI["WASAPI<br/>Windows Audio"]
        ASIO["ASIO<br/>Professional Audio"]
        DirectSound["DirectSound<br/>Legacy Windows"]
        MME["MME<br/>Windows Multimedia"]
    end
    
    QueryDevices --> FilterInput
    QueryDevices --> FilterOutput
    QueryHostAPIs --> CreateServerObjects
    FilterInput --> ValidateDevices
    FilterOutput --> ValidateDevices
    ValidateDevices --> CreateServerObjects
    CreateServerObjects --> InputDevices
    CreateServerObjects --> OutputDevices
    
    WASAPI --> CreateServerObjects
    ASIO --> CreateServerObjects
    DirectSound --> CreateServerObjects
    MME --> CreateServerObjects
```

Sources: [rvc/realtime/audio.py:36-96]()

The `list_audio_device()` function serves as the primary entry point for device discovery:

| Function | Purpose | Returns |
|----------|---------|---------|
| `list_audio_device()` | Discovers and validates audio devices [rvc/realtime/audio.py:36-96]() | Tuple of (input_devices, output_devices) |
| `check_the_device()` | Tests device accessibility and filters Linux hardware [rvc/realtime/audio.py:26-34]() | Boolean indicating device availability |
| `ServerAudioDevice` | Device information container [rvc/realtime/audio.py:17-24]() | Dataclass with device properties |

## Sample Rate Resolution and ASIO Support

Applio handles sample rates differently depending on the host API. For standard APIs (MME, DirectSound, WASAPI), it queries the device's default rate. For ASIO, it relies on user-defined settings due to driver reporting inconsistencies.

```mermaid
graph TD
    subgraph "Code Entity Space"
        resolve_sample_rate["resolve_sample_rate()"]
        sd_query["sd.query_devices()"]
        AUDIO_SAMPLE_RATE["AUDIO_SAMPLE_RATE (16000)"]
    end

    subgraph "Logic Space"
        IsASIO{Is ASIO Enabled?}
        QuerySuccess{Query Successful?}
        UseManual[Use User-Selected Rate]
        UseDefault[Use Device Default Rate]
        UseFallback[Use 16kHz Fallback]
    end

    resolve_sample_rate --> IsASIO
    IsASIO -- Yes --> UseManual
    IsASIO -- No --> sd_query
    sd_query --> QuerySuccess
    QuerySuccess -- Yes --> UseDefault
    QuerySuccess -- No --> UseFallback
    UseFallback --> AUDIO_SAMPLE_RATE
```

Sources: [rvc/realtime/audio.py:99-118](), [rvc/realtime/core.py:10-10]()

### ASIO Configuration
ASIO support is toggled in the settings tab and persists in `config.json`. When enabled, users can manually select sample rates up to 192kHz [tabs/settings/sections/realtime_audio.py:63-79]().

## Settings Persistence System

Device selections and configurations are stored in `assets/config.json` to maintain user preferences across sessions.

| Setting Key | Description | File Source |
|-------------|-------------|-------------|
| `asio_enabled` | Boolean flag for ASIO driver support | [tabs/settings/sections/realtime_audio.py:33-44]() |
| `audio_sample_rate` | Target streaming sample rate | [tabs/settings/sections/realtime_audio.py:46-57]() |
| `model_index_filter` | UI filter for model/index lists | [tabs/settings/sections/filter.py:29-35]() |

### Config Logic
The `_load()` function in `realtime_audio.py` attempts to read the `realtime` block from the global configuration file, falling back to `AUDIO_SAMPLE_RATE` (16000Hz) if the file is missing or corrupted [tabs/settings/sections/realtime_audio.py:18-30]().

## Audio Stream Orchestration

The `Audio` class manages the lifecycle of `sounddevice` streams and bridges the gap between raw hardware buffers and the `AudioCallbacks` layer.

```mermaid
graph TB
    subgraph "Audio Class [rvc/realtime/audio.py]"
        InputBuffer["indata (np.ndarray)"]
        GainIn["input_audio_gain"]
        ProcessData["process_data()"]
        OutputBuffer["outdata (np.ndarray)"]
        MonitorQueue["mon_queue (Queue)"]
    end
    
    subgraph "Orchestration Layer"
        Callbacks["AudioCallbacks.change_voice()"]
    end
    
    InputBuffer --> GainIn
    GainIn --> ProcessData
    ProcessData --> Callbacks
    Callbacks --> OutputBuffer
    Callbacks --> MonitorQueue
```

Sources: [rvc/realtime/audio.py:120-156](), [rvc/realtime/audio.py:169-183]()

### Callback Execution
The `audio_stream_callback` function is the high-frequency entry point called by the audio driver. It performs the following sequence:
1. Receives `indata` from the hardware [rvc/realtime/audio.py:204-206]().
2. Applies input gain and converts to mono via `librosa.to_mono` [rvc/realtime/audio.py:170-171]().
3. Invokes `self.callbacks.change_voice()` to trigger the RVC pipeline [rvc/realtime/audio.py:173-183]().
4. Measures performance latency in milliseconds [rvc/realtime/audio.py:188-188]().
5. populates the `outdata` buffer for playback [rvc/realtime/audio.py:214-217]().

## Real-time Parameter Hot-swapping

Device management also involves dynamic updates to the processing pipeline without restarting the audio stream. This is handled by the `_apply_config` function in the worker or the `/change-config` endpoint in client mode.

- **VAD Management**: The `VADProcessor` is initialized or destroyed based on `vad_enabled` [rvc/realtime/worker.py:87-97]().
- **Noise Reduction**: `TorchGate` instances are created or updated with new `clean_strength` values [rvc/realtime/worker.py:100-113]().
- **Model Loading**: The `RealtimeVoiceConverter.load_model()` and `setup_network()` methods are called to swap `.pth` files mid-stream [rvc/realtime/pipeline.py:43-78](), [rvc/realtime/worker.py:125-140]().

Sources: [rvc/realtime/worker.py:51-208](), [rvc/realtime/client.py:18-206]()

---

# Page: Performance Optimization

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rvc/realtime/audio.py](rvc/realtime/audio.py)
- [rvc/realtime/client.py](rvc/realtime/client.py)
- [rvc/realtime/pipeline.py](rvc/realtime/pipeline.py)
- [rvc/realtime/utils/torch.py](rvc/realtime/utils/torch.py)
- [rvc/realtime/utils/vad.py](rvc/realtime/utils/vad.py)
- [rvc/realtime/worker.py](rvc/realtime/worker.py)
- [tabs/realtime/realtime.py](tabs/realtime/realtime.py)

</details>



This page covers performance optimization strategies and techniques used in Applio's real-time voice conversion system. It focuses on reducing latency, managing CPU/GPU resources efficiently, and providing smooth audio processing through various optimization techniques including Voice Activity Detection, buffer management, and audio device configuration.

For information about the overall real-time system architecture, see [Real-time Architecture](#6.1). For audio device setup and configuration, see [Audio Device Management](#6.2).

## Voice Activity Detection (VAD) Optimization

The system employs Voice Activity Detection to significantly reduce CPU usage by only processing audio when speech is detected. This optimization is crucial for maintaining performance during periods of silence.

### VAD Data Flow
```mermaid
graph TB
    subgraph "VAD Processing Flow"
        AudioInput["Audio Input<br/>(float32)"] --> VADCheck["VADProcessor.is_speech()"]
        VADCheck --> SpeechDetected{"Speech<br/>Detected?"}
        SpeechDetected -->|Yes| ProcessAudio["Full Voice<br/>Conversion"]
        SpeechDetected -->|No| BusyWait["Busy Wait<br/>Conversion"]
        BusyWait --> SilentOutput["Silent Output"]
        ProcessAudio --> AudioOutput["Converted Audio"]
    end
    
    subgraph "VAD Configuration"
        Sensitivity["sensitivity_mode: 0-3<br/>(3 = most aggressive)"]
        FrameMs["frame_duration_ms: 10/20/30"]
        SampleRate["sample_rate: 16000 Hz"]
    end
    
    Sensitivity --> VADCheck
    FrameMs --> VADCheck  
    SampleRate --> VADCheck
```

The `VADProcessor` class [rvc/realtime/utils/vad.py:5-85]() implements WebRTC-based voice activity detection. It requires audio at specific sample rates (8k, 16k, 32k, 48k Hz) and frame durations (10, 20, 30 ms) [rvc/realtime/utils/vad.py:17-20](). When speech is not detected, the `VoiceChanger` core performs a "busy wait" to keep GPU clocks stable while outputting silence [rvc/realtime/core.py:172-176]().

**Sources**: [rvc/realtime/utils/vad.py:5-85](), [rvc/realtime/core.py:153-176](), [rvc/realtime/client.py:69-80]()

## Audio Buffering and Chunk Size Optimization

The system uses multiple buffer types to balance latency against quality. Smaller chunk sizes reduce latency but increase CPU overhead, while larger chunks provide better quality at the cost of increased latency.

### Buffer Management Logic
```mermaid
graph LR
    subgraph "Buffer Management"
        ChunkSize["chunk_size<br/>(ms)"] --> BlockFrame["block_frame<br/>(samples)"]
        CrossfadeSize["crossfade_overlap_size<br/>(seconds)"] --> CrossfadeFrame["crossfade_frame<br/>(samples)"]
        ExtraSize["extra_convert_size<br/>(seconds)"] --> ExtraFrame["extra_frame<br/>(samples)"]
        
        BlockFrame --> AudioBuffer["audio_buffer"]
        CrossfadeFrame --> ConvertBuffer["convert_buffer"] 
        ExtraFrame --> ConvertBuffer
        
        ConvertBuffer --> VoiceConversion["Voice Conversion<br/>Pipeline"]
        AudioBuffer --> VolumeCheck["Volume Detection"]
    end
    
    subgraph "Performance Trade-offs"
        LowerLatency["Lower Latency"] --> SmallerChunks["Smaller Chunks"]
        SmallerChunks --> HigherCPU["Higher CPU Load"]
        
        BetterQuality["Better Quality"] --> LargerChunks["Larger Chunks"] 
        LargerChunks --> HigherLatency["Higher Latency"]
    end
```

| Parameter | Purpose | Performance Impact |
|-----------|---------|-------------------|
| `chunk_size` | Audio block size in milliseconds | Lower values = less latency, more CPU usage |
| `crossfade_overlap_size` | Fade duration between chunks | Prevents clicks but increases processing [rvc/realtime/client.py:35-37]() |
| `extra_convert_size` | Extra context for model | Improves quality but increases CPU load [rvc/realtime/client.py:38]() |
| `silent_threshold` | Volume threshold for processing | Saves CPU on quiet input [rvc/realtime/client.py:65-67]() |

**Sources**: [rvc/realtime/client.py:35-64](), [rvc/realtime/core.py:77-127](), [rvc/realtime/worker.py:67-81]()

## Audio Device Optimization

The system supports multiple audio APIs with specific optimizations for low-latency performance, including sample rate resolution based on the host API.

### Audio API Optimization
```mermaid
graph TB
    subgraph "Audio API Optimization"
        ASIO["ASIO<br/>(Professional Audio)"] --> ASIORate["resolve_sample_rate<br/>(Returns User Rate)"]
        ASIORate --> UltraLow["Ultra-low Latency<br/>Professional Grade"]
        
        StandardAPI["Other APIs<br/>(WASAPI/MME/DirectSound)"] --> OSDefault["resolve_sample_rate<br/>(Returns default_samplerate)"]
        OSDefault --> LowLatency["Matches OS Driver Rate"]
    end
    
    subgraph "Device Configuration"
        InputDevice["input_audio_device"] --> InputGain["input_audio_gain"]
        OutputDevice["output_audio_device"] --> OutputGain["output_audio_gain"] 
        MonitorDevice["monitor"] --> MonitorGain["monitor_audio_gain"]
        
        InputGain --> AudioStream["Audio.process_data"]
        OutputGain --> AudioStream
        MonitorGain --> AudioStream
    end
```

The `resolve_sample_rate` function [rvc/realtime/audio.py:99-118]() ensures the stream matches the rate the OS/driver operates at, except for ASIO where the user-selected rate is prioritized. The `Audio` class manages gain for input, output, and monitoring streams [rvc/realtime/audio.py:120-156]().

**Sources**: [rvc/realtime/audio.py:99-118](), [rvc/realtime/audio.py:120-156](), [rvc/realtime/audio.py:169-183]()

## GPU/CPU Optimization Strategies

The system implements several strategies to maintain optimal GPU utilization and prevent performance degradation during idle periods.

### Resource Management
```mermaid
graph TB
    subgraph "Busy Wait Strategy" 
        NoSpeech["No Speech/<br/>Low Volume"] --> BusyWait["Run Pipeline<br/>with Dummy Data"]
        BusyWait --> KeepGPUWarm["Keep GPU Clocks<br/>Stable"]
        KeepGPUWarm --> FastResume["Fast Resume<br/>on Voice Detection"]
    end
    
    subgraph "Memory Management"
        TensorAlloc["Tensor Allocation<br/>torch.zeros()"] --> CircularWrite["circular_write()"]
        CircularWrite --> ReuseMemory["Reuse Memory<br/>No Reallocation"]
    end
    
    subgraph "Model Optimization"
        ModelLoad["RealtimeVoiceConverter.load_model"] --> SetupNet["RealtimeVoiceConverter.setup_network"]
        SetupNet --> StripParams["strip_parametrizations"]
        StripParams --> EvalMode["net_g.eval()"]
    end
```

The `RealtimeVoiceConverter` [rvc/realtime/pipeline.py:22-93]() handles efficient model loading. It uses `strip_parametrizations` [rvc/realtime/pipeline.py:76]() to optimize the generator network (`net_g`) for inference. Tensors for pitch and rate are pre-allocated and reused to avoid per-block allocation overhead [rvc/realtime/pipeline.py:124-126]().

**Sources**: [rvc/realtime/pipeline.py:22-93](), [rvc/realtime/pipeline.py:124-126](), [rvc/realtime/utils/torch.py:7-11]()

## Crossfade and SOLA Optimization

Synchronous Overlap-Add (SOLA) algorithm is used to seamlessly blend audio chunks while maintaining temporal coherence and preventing artifacts.

### SOLA Logic
```mermaid
graph LR
    subgraph "SOLA Processing"
        AudioChunk["New Audio Chunk"] --> ConvFilter["Correlation Filter<br/>F.conv1d()"]
        SOLABuffer["sola_buffer<br/>(Previous Chunk)"] --> ConvFilter
        ConvFilter --> FindOffset["Find Best Offset<br/>torch.argmax()"]
        FindOffset --> ApplyOffset["Apply Offset"]
    end
    
    subgraph "Crossfade Windows"
        FadeIn["fade_in_window"] --> BlendAudio["Blend Audio<br/>Chunks"]
        FadeOut["fade_out_window"] --> BlendAudio
        BlendAudio --> UpdateBuffer["Update sola_buffer"]
    end
    
    ApplyOffset --> BlendAudio
```

The `VoiceChanger` core manages `fade_in_window`, `fade_out_window`, and `sola_buffer` [rvc/realtime/core.py:112-127](). When parameters like `crossfade_frame` change, these buffers are reallocated to maintain alignment [rvc/realtime/worker.py:70-79]().

**Sources**: [rvc/realtime/core.py:112-127](), [rvc/realtime/worker.py:70-79](), [rvc/realtime/client.py:40-62]()

## Performance Monitoring and Latency Tracking

The system provides real-time performance monitoring with latency measurements calculated in the worker process and reported back to the main application.

### Latency Reporting
```mermaid
graph TB
    subgraph "Latency Measurement"
        StartTimer["start = time.perf_counter()"] --> ProcessAudio["vc.process_audio"]
        ProcessAudio --> EndTimer["perf_ms = (end - start) * 1000"]
        EndTimer --> QueuePut["output_q.put_nowait"]
    end
    
    subgraph "UI Metrics"
        PerfMs["perf_ms"] --> LatencyDisplay["latency_ms"]
        VolLevel["vol"] --> VolumeDisplay["volume"]
    end
```

The `_worker_loop` [rvc/realtime/worker.py:13-49]() measures the exact time taken for `vc.process_audio`. This performance metric, along with volume and warmup status, is passed through the `output_q` to the `Audio` callback layer [rvc/realtime/audio.py:185-191]().

**Sources**: [rvc/realtime/worker.py:33-46](), [rvc/realtime/audio.py:185-191](), [rvc/realtime/core.py:360-376]()

## Circular Buffer Implementation

The system uses efficient circular buffers to manage audio data flow without frequent memory allocations, which is critical for real-time performance.

### Buffer Operations
```mermaid
graph LR
    subgraph "Circular Buffer Operations"
        NewData["new_data<br/>(torch.Tensor)"] --> ShiftLeft["target[:-offset] =<br/>target[offset:]"]
        ShiftLeft --> WriteNew["target[-offset:] =<br/>new_data"]
        WriteNew --> UpdatedBuffer["circular_write"]
    end
    
    subgraph "Buffer Types"
        AudioBuf["audio_buffer"]
        PitchBuf["pitch_buffer"]
        PitchfBuf["pitchf_buffer"]
    end
```

The `circular_write` function [rvc/realtime/utils/torch.py:7-11]() updates tensors by cloning and shifting memory rather than reallocating. This is used throughout `VoiceChanger` to maintain the `audio_buffer`, `pitch_buffer`, and `pitchf_buffer` [rvc/realtime/core.py:143-148]().

**Sources**: [rvc/realtime/utils/torch.py:7-11](), [rvc/realtime/core.py:143-148](), [rvc/realtime/core.py:112-127]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app.py](app.py)
- [requirements.txt](requirements.txt)
- [tabs/inference/inference.py](tabs/inference/inference.py)
- [tabs/tts/tts.py](tabs/tts/tts.py)

</details>



This document covers Applio's web-based user interface system, including its architecture, tab organization, and integration with backend services. The UI is built using Gradio and provides a comprehensive interface for voice conversion, model training, and system management.

For details, see [Gradio Web Interface](#7.1).

## Main Application Architecture

Applio's user interface is centered around a Gradio web application defined in `app.py`. The application uses a tab-based organization to separate functional areas, with each tab implemented as a separate module in the `tabs/` directory.

The boot sequence involves checking for the `config.json` [app.py:12-20](), applying platform-specific patches for Windows [app.py:69-80](), and initializing the theme engine [app.py:141-143]().

### UI Architecture Diagram
Title: UI Component and Code Entity Mapping
```mermaid
graph TB
    subgraph "Main Application [app.py]"
        AppPy["app.py<br/>Main Gradio Entry"]
        LaunchGradio["launch_gradio()<br/>gr.Blocks.launch"]
    end
    
    subgraph "UI Foundation"
        GradioBlocks["gr.Blocks<br/>Interface Container"]
        ThemeLoader["loadThemes.load_theme()<br/>assets/themes/loadThemes.py"]
        I18nSystem["I18nAuto<br/>assets/i18n/i18n.py"]
    end
    
    subgraph "Tab Modules [tabs/]"
        InferenceTab["inference_tab()<br/>tabs/inference/inference.py"]
        TrainingTab["train_tab()<br/>tabs/train/train.py"]
        TTSTab["tts_tab()<br/>tabs/tts/tts.py"]
        RealtimeTab["realtime_tab()<br/>tabs/realtime/realtime.py"]
        SettingsTab["settings_tab()<br/>tabs/settings/settings.py"]
    end
    
    subgraph "Logic Layer [core.py]"
        InferCore["run_infer_script()"]
        TrainCore["run_train_script()"]
        Prereqs["run_prerequisites_script()"]
    end
    
    AppPy --> Prereqs
    AppPy --> GradioBlocks
    GradioBlocks --> InferenceTab
    GradioBlocks --> TrainingTab
    GradioBlocks --> TTSTab
    
    InferenceTab --> InferCore
    TrainingTab --> TrainCore
```
**Sources:** [app.py:101-125](), [app.py:146-216](), [app.py:219-242]()

## Tab System Organization

The interface is organized into logical tabs, each mapped to a specific feature set. For details on the architecture of this aggregation, see [Gradio Web Interface](#7.1).

*   **Inference:** Single and batch voice conversion. See [Inference Tab](#7.2).
*   **Training:** Custom model creation pipeline. See [Training Tab](#7.3).
*   **TTS:** Text-to-Speech integration using `edge-tts`. See [TTS Tab](#7.4).
*   **Settings & Utilities:** System configuration, downloads, and extra tools. See [Additional Tabs and Features](#7.5).

**Sources:** [app.py:179-211]()

## Inference Tab Interface

The Inference tab provides the primary interface for voice conversion. It features an automated discovery system for `.pth` (models) and `.index` (feature indices) files located in the `logs/` directory [tabs/inference/inference.py:23-24]().

A key feature is the `match_index` logic which attempts to auto-pair a selected voice model with its corresponding index file based on naming conventions [tabs/inference/inference.py:226-231](). It also supports complex presets for parameters like pitch, index rate, and volume envelope [tabs/inference/inference.py:143-153]().

For details, see [Inference Tab](#7.2).

**Sources:** [tabs/inference/inference.py:88-123](), [tabs/inference/inference.py:172-205]()

## Training Tab Interface

The Training tab manages the full lifecycle of model creation. It integrates a "Dataset Creator" for processing raw audio and provides controls for the four-stage training pipeline (preprocess, extract, train, index). 

The UI handles hardware-specific settings such as batch size and total epochs, and interacts with `core.py` to trigger the underlying CLI commands. For details, see [Training Tab](#7.3).

**Sources:** [app.py:182-183](), [requirements.txt:16-19]()

## TTS Tab Interface

The TTS tab acts as a bridge between Text-to-Speech engines and the RVC inference pipeline. It uses a voice catalog defined in `tts_voices.json` [tabs/tts/tts.py:31-34]().

### TTS Pipeline Mapping
Title: TTS UI to Core Pipeline
```mermaid
graph LR
    subgraph "UI Layer [tabs/tts/tts.py]"
        TextIn["tts_text<br/>gr.Textbox"]
        VoiceSel["tts_voice<br/>gr.Dropdown"]
        ModelSel["model_file<br/>gr.Dropdown"]
    end

    subgraph "Orchestration [core.py]"
        TTS_Script["run_tts_script()"]
    end

    subgraph "External/Lib"
        EdgeTTS["edge-tts<br/>Middleware"]
        RVC_Infer["VoiceConverter<br/>rvc/infer/infer.py"]
    end

    TextIn --> TTS_Script
    VoiceSel --> TTS_Script
    TTS_Script --> EdgeTTS
    EdgeTTS --> RVC_Infer
    ModelSel --> RVC_Infer
```
For details, see [TTS Tab](#7.4).

**Sources:** [tabs/tts/tts.py:51-121](), [tabs/tts/tts.py:157-182]()

## Additional Tabs and Features

Applio includes several auxiliary interfaces:
*   **Settings:** Manages `config.json` updates, including theme selection via `loadThemes.py` and internationalization via `I18nAuto`.
*   **Download:** Interface for `model_download.py` to fetch models from URLs or Google Drive.
*   **Extra:** Utilities for audio analysis and model information viewing.
*   **TensorBoard:** A proxied interface to monitor training progress.

For details, see [Additional Tabs and Features](#7.5).

**Sources:** [app.py:203-210](), [tabs/inference/inference.py:15-16]()

---

# Page: Gradio Web Interface

# Gradio Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app.py](app.py)
- [core.py](core.py)
- [requirements.txt](requirements.txt)
- [rvc/lib/tools/launch_tensorboard.py](rvc/lib/tools/launch_tensorboard.py)
- [rvc/lib/tools/tts.py](rvc/lib/tools/tts.py)
- [tabs/settings/sections/restart.py](tabs/settings/sections/restart.py)
- [tabs/tensorboard/tensorboard.py](tabs/tensorboard/tensorboard.py)
- [tabs/train/train.py](tabs/train/train.py)

</details>



The Gradio Web Interface serves as the primary user interface for Applio, providing a browser-based graphical interface for all voice conversion functionality. This document covers the web application architecture, tab aggregation pattern, boot sequence, and platform-specific implementations.

## Application Architecture

Applio utilizes a modular Gradio architecture where `app.py` acts as the orchestrator, aggregating specialized tab modules from the `tabs/` directory.

### System Orchestration Diagram
This diagram bridges the visual UI tabs to their respective Python implementations and the central `core.py` service layer.

```mermaid
graph TD
    subgraph "Frontend (Gradio UI)"
        UI["gr.Blocks (Applio)"]
        Tab1["'Inference' Tab"]
        Tab2["'Training' Tab"]
        Tab3["'TTS' Tab"]
        Tab10["'TensorBoard' Tab"]
    end

    subgraph "UI Logic (tabs/)"
        inference_tab["inference_tab()<br/>tabs/inference/inference.py"]
        train_tab["train_tab()<br/>tabs/train/train.py"]
        tts_tab["tts_tab()<br/>tabs/tts/tts.py"]
        tensorboard_tab["tensorboard_tab()<br/>tabs/tensorboard/tensorboard.py"]
    end

    subgraph "Service Layer (core.py)"
        Core["core.py Functions"]
        VC["VoiceConverter"]
        Config["Config()"]
    end

    UI --> Tab1 & Tab2 & Tab3 & Tab10
    Tab1 --> inference_tab
    Tab2 --> train_tab
    Tab3 --> tts_tab
    Tab10 --> tensorboard_tab

    inference_tab --> Core
    train_tab --> Core
    Core --> VC
    Core --> Config
```
Sources: [app.py:101-111](), [app.py:179-210](), [core.py:41-52]()

## Boot Sequence and Initialization

The application follows a strict boot sequence to ensure the environment is prepared before the UI is rendered.

1.  **Configuration Integrity**: Checks for `assets/config.json`. If missing, it clones the template.
    Sources: [app.py:7-19]()
2.  **Platform Patching**: Executes `platform_config()` to handle OS-specific requirements.
    Sources: [app.py:22-24]()
3.  **Dependency Hijacking**: 
    - **Windows Proactor Fix**: Patches `asyncio` to suppress `ConnectionResetError` (WinError 10054).
      Sources: [app.py:69-80]()
    - **Gradio Number Patch**: Fixes a `NoneType` error in `gr.Number.preprocess` by injecting custom logic via `types.MethodType`.
      Sources: [app.py:83-92]()
    - **Zluda**: Imports `rvc.lib.zluda` for AMD GPU compatibility.
      Sources: [app.py:98]()
4.  **Prerequisites Check**: Runs `run_prerequisites_script` to ensure HiFi-GAN and standard models are downloaded.
    Sources: [app.py:114-120]()
5.  **Telemetry/Presence**: Initializes Discord Rich Presence if enabled in config.
    Sources: [app.py:128-133]()

## Tab System Implementation

Each tab is encapsulated in a function (e.g., `train_tab()`) that populates a `with gr.Tab()` block.

### State and Filter Management
Tabs manage state through internal Python lists that are updated via "Refresh" buttons. For example, in the Training tab:
- `get_models_list()` scans the `logs/` directory.
- `get_datasets_list()` scans `assets/datasets/`.
- `refresh_models_and_datasets()` returns a dictionary with `"__type__": "update"` to refresh Gradio dropdowns.

Sources: [tabs/train/train.py:87-121]()

### TensorBoard Proxy
Applio includes a specialized tab for monitoring training progress via TensorBoard. 
- **Backend**: `rvc/lib/tools/launch_tensorboard.py` uses the `tensorboard.program` API to launch a local server.
- **Proxy Pattern**: It configures a `--path_prefix` at `/tensorboard`.
- **UI Integration**: The `tensorboard_tab` renders an `gr.HTML` element containing an `<iframe>` pointing to the proxied URL.

Sources: [rvc/lib/tools/launch_tensorboard.py:15-23](), [tabs/tensorboard/tensorboard.py:8-36]()

## Platform-Specific Implementation Details

### Process Management
The UI includes mechanisms to terminate background processes (Training/Inference) to prevent resource leaks.
- **Training Termination**: `stop_train(model_name)` reads the PIDs from `logs/{model_name}/config.json`, kills child processes recursively via `psutil`, and then terminates the parent.
- **Applio Restart**: `restart_applio()` uses `os.execl(sys.executable, ...)` to perform a hot-reload of the entire application.

Sources: [tabs/settings/sections/restart.py:11-49](), [tabs/settings/sections/restart.py:77-83]()

### Server Launch Lifecycle
The `launch_gradio` function handles the final execution, supporting standard CLI arguments:
| Argument | Implementation Detail |
| :--- | :--- |
| `--port` | Default `6969`, attempts up to 10 increments if occupied. |
| `--client` | Enables "Client Mode" which prevents thread locking and mounts JS for the Realtime API. |
| `--share` | Generates a temporary `.gradio.live` public URL. |

Sources: [app.py:32-61](), [app.py:219-250]()

## Code Entity Space Mapping
This table maps UI conceptual actions to the specific code functions invoked.

| UI Action | Code Entity | File Path |
| :--- | :--- | :--- |
| Inference Execution | `run_infer_script` | [core.py:55]() |
| Dataset Preprocessing | `run_preprocess_script` | [core.py:231]() |
| Model Training | `run_train_script` | [core.py:287]() |
| Voice Blending | `model_blender` | [core.py:21]() |
| Metadata Viewing | `model_information` | [core.py:22]() |
| Audio Analysis | `analyze_audio` | [core.py:17]() |

Sources: [core.py:17-22](), [tabs/inference/inference.py:1074-1167]()

---

# Page: Inference Tab

# Inference Tab

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/presets/Default.json](assets/presets/Default.json)
- [assets/presets/Good for Anything.json](assets/presets/Good for Anything.json)
- [assets/presets/Music.json](assets/presets/Music.json)
- [tabs/inference/inference.py](tabs/inference/inference.py)
- [tabs/tts/tts.py](tabs/tts/tts.py)

</details>



The Inference Tab provides the primary user interface for performing voice conversion using trained RVC models. This component allows users to convert audio files by applying voice characteristics from trained models, with extensive configuration options for fine-tuning the conversion process.

For information about training models, see [Training Tab](#7.3). For text-to-speech functionality, see [TTS Tab](#7.4).

## Overview

The Inference Tab is implemented as a Gradio-based web interface that orchestrates the voice conversion process. It provides both single-file and batch processing capabilities, along with extensive parameter controls and post-processing effects. It features a discovery system for models and indices, an auto-pairing mechanism, and a preset management system.

## UI Component Architecture

```mermaid
graph TB
    subgraph "Inference Tab UI [tabs/inference/inference.py]"
        ModelSelection["model_file, index_file<br/>Dropdowns"]
        AudioInput["upload_audio, audio<br/>Audio Input Components"]
        
        subgraph "Processing Modes"
            SingleTab["Single Tab<br/>Individual File Processing"]
            BatchTab["Batch Tab<br/>Multiple File Processing"]
        end
        
        subgraph "Parameter Controls"
            CoreParams["pitch, index_rate<br/>volume_envelope, protect"]
            F0Settings["f0_method, autotune<br/>proposed_pitch"]
            PostProcess["formant_shifting<br/>post_process effects"]
        end
        
        subgraph "Advanced Settings Accordion"
            AudioClean["clean_audio, clean_strength"]
            OutputConfig["export_format, output_path"]
            EffectsStack["reverb, chorus, delay<br/>distortion, compressor"]
        end
    end
    
    ModelSelection --> CoreParams
    AudioInput --> SingleTab
    AudioInput --> BatchTab
    CoreParams --> PostProcess
    PostProcess --> AudioClean
    AudioClean --> OutputConfig
    OutputConfig --> EffectsStack
```

**UI Component Data Flow**
```mermaid
graph LR
    UserInput["User Input<br/>Model + Audio Selection"] --> UIValidation["UI Validation<br/>change_choices()"]
    UIValidation --> CoreDispatch["Core Dispatch<br/>run_infer_script()"]
    CoreDispatch --> VoiceConverter["VoiceConverter<br/>convert_audio()"]
    VoiceConverter --> AudioOutput["Converted Audio<br/>File Export"]
```

Sources: [tabs/inference/inference.py:352-437](), [tabs/inference/inference.py:90-224]()

## File Discovery and Auto-Pairing

Applio automates the discovery and pairing of `.pth` models and `.index` files from the `logs/` directory.

### Discovery Logic
The `get_files` function recursively scans the model root directory. It uses `alias_score` to prioritize files based on folder naming conventions (e.g., a `.pth` file inside a folder named "weights" receives a higher score than one in an "index" folder).
- **Supported Model Extensions**: `.pth`, `.onnx` [tabs/inference/inference.py:91]()
- **Supported Index Extensions**: `.index` [tabs/inference/inference.py:91]()
- **Ignored Prefixes**: `G_`, `D_` (training checkpoints) [tabs/inference/inference.py:92]()

### `match_index` Logic
When a user selects a model, the `match_index` function attempts to automatically find the corresponding index file [tabs/inference/inference.py:236-248](). It searches for an `.index` file whose filename contains the base name of the selected model [tabs/inference/inference.py:241]().

Sources: [tabs/inference/inference.py:59-122](), [tabs/inference/inference.py:236-248]()

## Core Processing Architecture

The inference system follows a layered architecture with clear separation between UI, orchestration, and processing layers:

```mermaid
graph TB
    subgraph "User Interface Layer [tabs/inference/inference.py]"
        InferenceTab["inference_tab()<br/>Gradio Components"]
    end
    
    subgraph "Orchestration Layer [core.py]"  
        CoreInfer["run_infer_script()<br/>Single File Handler"]
        CoreBatch["run_batch_infer_script()<br/>Batch File Handler"]
        VCFactory["import_voice_converter()<br/>Factory Function"]
    end
    
    subgraph "Business Logic Layer [rvc/infer/infer.py]"
        VoiceConverter["VoiceConverter<br/>Main Processing Class"]
        GetVC["get_vc()<br/>Model Loading"]
        ConvertAudio["convert_audio()<br/>Conversion Logic"]
    end
    
    subgraph "ML Pipeline Layer [rvc/infer/pipeline.py]"
        Pipeline["Pipeline<br/>Voice Conversion Pipeline"]
        GetF0["get_f0()<br/>Pitch Extraction"]
        VoiceConversion["voice_conversion()<br/>Neural Network Processing"]
    end
    
    InferenceTab --> CoreInfer
    InferenceTab --> CoreBatch
    CoreInfer --> VCFactory
    CoreBatch --> VCFactory
    VCFactory --> VoiceConverter
    VoiceConverter --> GetVC
    VoiceConverter --> ConvertAudio
    ConvertAudio --> Pipeline
    Pipeline --> GetF0
    Pipeline --> VoiceConversion
```

Sources: [core.py:52-183](), [rvc/infer/infer.py:41-63](), [rvc/infer/pipeline.py:165-199]()

## Preset Management

Applio allows users to save and load inference configurations as JSON presets stored in `assets/presets/`.

- **Internal Data Structure**: Presets store key parameters including `pitch`, `index_rate`, `rms_mix_rate`, and `protect` [tabs/inference/inference.py:178-185]().
- **Default Presets**: Examples include "Default.json", "Music.json", and "Good for Anything.json" [assets/presets/Default.json:1-6](), [assets/presets/Music.json:1-6]().
- **Operations**:
    - `export_presets_button`: Saves current UI values to a new JSON file [tabs/inference/inference.py:187-194]().
    - `update_sliders`: Reads a preset file and updates the Gradio slider components [tabs/inference/inference.py:143-154]().

Sources: [tabs/inference/inference.py:143-216](), [assets/presets/Default.json:1-6]()

## Key Configuration Parameters

The inference system provides extensive configuration through several parameter categories:

### Core Voice Conversion Parameters

| Parameter | Description | Code Reference |
|-----------|-------------|----------------|
| `pitch` | F0 pitch adjustment (-24 to +24 semitones) | [tabs/inference/inference.py:680-690]() |
| `index_rate` | Speaker embedding influence (0.0 to 1.0) | [tabs/inference/inference.py:691-701]() |
| `volume_envelope` | RMS mixing rate (0.0 to 1.0) | [tabs/inference/inference.py:702-712]() |
| `protect` | Consonant protection (0.0 to 0.5) | [tabs/inference/inference.py:713-723]() |
| `f0_method` | Pitch extraction algorithm | [tabs/inference/inference.py:724-740]() |

### Advanced Processing Options

| Parameter | Description | Implementation |
|-----------|-------------|----------------|
| `f0_autotune` | Chromatic pitch snapping | [rvc/infer/pipeline.py:151-162]() |
| `proposed_pitch` | Automatic pitch range adjustment | [rvc/infer/pipeline.py:259-286]() |
| `clean_audio` | Noise reduction processing | [rvc/infer/infer.py:77-93]() |
| `formant_shifting` | Timbre modification | [rvc/lib/utils.py:80-92]() |
| `split_audio` | Chunk-based processing | [rvc/lib/tools/split_audio.py]() |

Sources: [tabs/inference/inference.py:439-522](), [core.py:53-112]()

## Processing Modes

### Single File Inference
Uses `run_infer_script()`. It requires an input audio path and processes the file through the `VoiceConverter` class. It includes the `enforce_terms` gate, ensuring the user has accepted the terms of use before execution [core.py:52-53]().

### Batch Processing
Uses `run_batch_infer_script()`. It scans an input folder for all supported audio extensions (defined in `sup_audioext`) and iterates through them using the same `VoiceConverter` instance for efficiency [core.py:186-316]().

Sources: [core.py:52-183](), [core.py:186-316](), [tabs/inference/inference.py:38-52]()

## Speaker ID Selection
For models trained with multiple speakers, the UI provides a `sid` (Speaker ID) dropdown. The function `get_speakers_id` inspects the model's metadata or internal configuration to populate this list, allowing the user to select the specific voice character to use during the `Synthesizer` forward pass [tabs/inference/inference.py:249-261]().

Sources: [tabs/inference/inference.py:249-261](), [tabs/tts/tts.py:176-182]()

---

# Page: Training Tab

# Training Tab

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core.py](core.py)
- [rvc/train/process/extract_index.py](rvc/train/process/extract_index.py)
- [rvc/train/process/extract_model.py](rvc/train/process/extract_model.py)
- [rvc/train/process/model_information.py](rvc/train/process/model_information.py)
- [rvc/train/train.py](rvc/train/train.py)
- [rvc/train/utils.py](rvc/train/utils.py)
- [tabs/train/train.py](tabs/train/train.py)

</details>



The Training Tab provides a complete pipeline for training custom voice conversion models in Applio. This interface guides users through the entire process from dataset preparation to model export, implementing a four-stage workflow: preprocessing, feature extraction, training, and model export.

## Purpose and Workflow Overview

The Training Tab orchestrates the complete model training pipeline through a sequential workflow implemented in `tabs/train/train.py`. The process follows these mandatory stages:

```mermaid
graph LR
    subgraph "Gradio UI (tabs/train/train.py)"
        A["Dataset Input"] --> B["Preprocess Tab"]
        B --> C["Extract Tab"] 
        C --> D["Train Tab"]
        D --> E["Export Tab"]
    end
    
    subgraph "Core Orchestration (core.py)"
        B --> B1["run_preprocess_script()"]
        C --> C1["run_extract_script()"]
        D --> D1["run_train_script()"]
        E --> E1["export_pth() / export_index()"]
    end

    subgraph "Process Execution"
        B1 --> P1["rvc/train/process/preprocess.py"]
        C1 --> P2["rvc/train/process/extract.py"]
        D1 --> P3["rvc/train/train.py"]
        E1 --> P4["rvc/train/process/extract_model.py"]
    end
```

**Training Pipeline Workflow**
Sources: [tabs/train/train.py:10-16](), [core.py:413-575](), [rvc/train/train.py:165-234]()

Each stage must complete successfully before proceeding to the next, with the interface providing real-time feedback through output information textboxes.

## Model Settings Configuration

The Model Settings section configures fundamental parameters that cannot be changed after training begins. These settings are implemented in `tabs/train/train.py`.

| Parameter | Purpose | Default | Implementation |
|-----------|---------|---------|---------------|
| `model_name` | Identifies the training session | "my-project" | Creates directory in `logs/` [core.py:415-420]() |
| `sampling_rate` | Audio sample rate | "40k" | Passed to `extract_model` [rvc/train/process/extract_model.py:88]() |
| `vocoder` | Audio synthesis method | "HiFi-GAN" | Sets `disc_version` in training [rvc/train/train.py:76-79]() |

```mermaid
graph TD
    MS["Model Settings (tabs/train/train.py)"] --> MN["model_name"]
    MS --> SR["sampling_rate"]
    MS --> VO["vocoder"]
    
    MN --> LD["logs/{model_name}/"]
    SR --> HPS["HParams.data.sample_rate"]
    VO --> DV["disc_version (v2/v3)"]
    
    HPS --> P3["rvc/train/train.py"]
    DV --> P3
```

**Model Settings Dependencies**
Sources: [tabs/train/train.py:305-343](), [rvc/train/train.py:76-79](), [rvc/train/process/extract_model.py:83-88]()

## Preprocessing Stage

The preprocessing stage prepares raw audio data for training through the `run_preprocess_script()` function in `core.py`. This stage handles dataset creation, audio format conversion, and initial processing.

### Dataset Management

The interface provides multiple dataset input methods implemented in `tabs/train/train.py`:

```mermaid
graph LR
    DI["Dataset Input"] --> DC["Dataset Creator"]
    DI --> DP["Dataset Path Dropdown"]
    
    DC --> SAD["save_drop_dataset_audio()"]
    DP --> RD["refresh_datasets()"]
    
    SAD --> AP["assets/datasets/{name}/"]
    RD --> GDL["get_datasets_list()"]
```

**Dataset Input Methods**
Sources: [tabs/train/train.py:78-96](), [tabs/train/train.py:160-186]()

Preprocessing behavior is controlled through parameters such as `chunk_len` (default 3.0s) and `overlap_len` (default 0.3s) which are passed to the underlying slicing logic [core.py:423-424]().

## Feature Extraction Stage

Feature extraction implements F0 (pitch) extraction and speaker embedding generation through `run_extract_script()` in `core.py`.

### F0 Extraction and Embedders

The system supports multiple pitch extraction algorithms and speaker embedding models:

| Component | Options | Source |
|-----------|---------|--------|
| **F0 Method** | crepe, rmvpe, fcpe | [tabs/train/train.py:500-509]() |
| **Embedder** | contentvec, hubert, custom | [tabs/train/train.py:510-523]() |

Custom embedder support is implemented through `create_folder_and_move_files()` which organizes user-provided models into `rvc/models/embedders/embedders_custom` [tabs/train/train.py:190-212]().

## Training Stage

The training stage executes the actual neural network training through `run_train_script()` in `core.py`. This implements GAN-based training with configurable parameters.

### Training Loop Implementation

The core training loop is managed by `rvc/train/train.py`. It initializes multi-GPU processes using `torch.multiprocessing` [rvc/train/train.py:215-231]() and handles checkpointing.

```mermaid
graph TD
    subgraph "Training Process (rvc/train/train.py)"
        START["main()"] --> INIT["mp.Process(target=run)"]
        INIT --> LOAD["load_checkpoint()"]
        LOAD --> LOOP["Epoch Loop"]
        LOOP --> STEP["Batch Step"]
        STEP --> SAVE["save_checkpoint()"]
        SAVE --> EXT["extract_model()"]
    end

    subgraph "Utility functions (rvc/train/utils.py)"
        LOAD -.-> LC["load_checkpoint()"]
        SAVE -.-> SC["save_checkpoint()"]
    end
```

**Training Execution Flow**
Sources: [rvc/train/train.py:165-234](), [rvc/train/utils.py:34-124]()

### Advanced Training Options

Advanced settings provide fine-grained control over the training process:
- `save_only_latest`: Manages disk space by keeping only the most recent checkpoint [rvc/train/train.py:61]().
- `cache_data_in_gpu`: Accelerates training by loading the dataset into VRAM [rvc/train/train.py:63]().
- `vocoder`: If set to "RefineGAN", the system enables `multiscale_mel_loss` and sets `disc_version` to "v3" [rvc/train/train.py:76-79]().

## Model Export and Management

After training completion, the Export Model section enables model distribution through weight stripping and indexing.

### Extract Model Process

The `extract_model()` function in `rvc/train/process/extract_model.py` converts a full training checkpoint into a lightweight `.pth` file for inference by:
1. Stripping training-only keys like `enc_q` [rvc/train/process/extract_model.py:62]().
2. Converting weights to half-precision (`.half()`) [rvc/train/process/extract_model.py:62]().
3. Embedding metadata including `model_hash`, `creation_date`, and `vocoder` type [rvc/train/process/extract_model.py:90-100]().

### Index Generation

Index generation uses the FAISS library to create a retrieval index from extracted features [rvc/train/process/extract_index.py:65-74](). This process can utilize `MiniBatchKMeans` for clustering if the dataset is large (over 200,000 features) [rvc/train/process/extract_index.py:49-60]().

### Cloud Integration

Google Drive integration for cloud storage is implemented in the UI, allowing users to upload exported models directly to a designated drive folder [tabs/train/train.py:278-300]().

```mermaid
graph TD
    GD["Google Drive Upload"] --> UTG["upload_to_google_drive()"]
    UTG --> FC["shutil.copy()"]
    FC --> GDF["/content/drive/MyDrive/ApplioExported"]
```

**Cloud Storage Integration**
Sources: [tabs/train/train.py:278-300]()

## Hardware Monitoring and Optimization

Training relies on system configuration from `rvc/configs/config.py` for hardware awareness:
- **GPU Detection**: Uses `get_number_of_gpus()` and `get_gpu_info()` to allocate resources [tabs/train/train.py:17]().
- **Precision**: Automatically selects `torch.bfloat16`, `torch.float16`, or `torch.float32` based on hardware support and `assets/config.json` settings [rvc/train/train.py:83-101]().

Sources: [rvc/train/train.py:83-101](), [rvc/configs/config.py:16-17](), [tabs/train/train.py:17]()

---

# Page: TTS Tab

# TTS Tab

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rvc/lib/tools/launch_tensorboard.py](rvc/lib/tools/launch_tensorboard.py)
- [rvc/lib/tools/tts.py](rvc/lib/tools/tts.py)
- [rvc/lib/tools/tts_voices.json](rvc/lib/tools/tts_voices.json)
- [tabs/inference/inference.py](tabs/inference/inference.py)
- [tabs/settings/sections/restart.py](tabs/settings/sections/restart.py)
- [tabs/tensorboard/tensorboard.py](tabs/tensorboard/tensorboard.py)
- [tabs/tts/tts.py](tabs/tts/tts.py)

</details>



The TTS (Text-to-Speech) Tab provides Speech-to-Speech conversion functionality by integrating **EdgeTTS** with Applio's RVC voice conversion technology. This section allows users to convert text into speech with a selected EdgeTTS voice, then transform that speech using a trained RVC model to achieve desired vocal characteristics.

## Interface Overview

The TTS Tab offers a streamlined workflow for transforming text into customized vocal audio:

### Natural Language to Code Entity Space: UI Flow
Title: "TTS Tab UI to Core Mapping"
```mermaid
flowchart TB
    subgraph "tabs/tts/tts.py"
        ModelSelection["model_file (Dropdown)"] --> TTSConfig["tts_voice (Dropdown)"]
        TTSConfig --> TextInput["tts_text (Textbox) / txt_file (File)"]
        TextInput --> OutputConfig["output_tts_path / output_rvc_path"]
        OutputConfig --> ConversionSettings["pitch / index_rate / f0_method"]
    end
    
    subgraph "core.py"
        run_tts_script["run_tts_script()"]
    end

    subgraph "Processing Pipeline"
        Text["Input Text"] --> EdgeTTS["edge_tts.Communicate"]
        EdgeTTS --> BaseSpeech["tts_output.wav"]
        BaseSpeech --> RVC["rvc.infer.infer.VoiceConverter"]
        RVC --> FinalOutput["tts_rvc_output.wav"]
    end
    
    ConversionSettings --> run_tts_script
    run_tts_script --> Text
    run_tts_script --> RVC
```
Sources: [tabs/tts/tts.py:51-292](), [core.py:319-410]()

## Key Components

### Voice Model Selection
Users select the target RVC model and its associated feature index. The UI utilizes helper functions from the inference module to populate these fields.
*   **Voice Model**: Loaded via `get_files("model")` [tabs/tts/tts.py:58]().
*   **Index File**: Automatically paired using `match_index()` [tabs/tts/tts.py:76]().
*   **Filter**: Allows searching for specific models in the `logs/` directory [tabs/tts/tts.py:63-71]().

Sources: [tabs/tts/tts.py:55-86](), [tabs/inference/inference.py:88-123]()

### TTS Voices Catalog
Applio integrates a catalog of Microsoft Edge voices.
*   **tts_voices.json**: A local database containing metadata for hundreds of voices including `ShortName`, `Gender`, and `Locale` [rvc/lib/tools/tts_voices.json:1-219]().
*   **TTS Speed**: The `tts_rate` slider adjusts the synthesis speed by generating a percentage string (e.g., `+20%` or `-10%`) [tabs/tts/tts.py:123-131](), [rvc/lib/tools/tts.py:15]().

Sources: [tabs/tts/tts.py:31-36](), [rvc/lib/tools/tts.py:8-25]()

### Text Input Modes
The tab supports two primary input methods:
1.  **Text to Speech**: Direct string input into `tts_text` [tabs/tts/tts.py:135-140]().
2.  **File to Speech**: Uploading a `.txt` file which is validated for UTF-8 encoding via `process_input()` [tabs/tts/tts.py:39-48]().

Sources: [tabs/tts/tts.py:134-153]()

## Technical Architecture

The TTS system operates through a two-stage pipeline: asynchronous synthesis followed by RVC inference.

### Data Flow: Text to Converted Audio
Title: "TTS Execution Pipeline"
```mermaid
sequenceDiagram
    participant UI as "tabs/tts/tts.py"
    participant Core as "core.py:run_tts_script"
    participant Script as "rvc/lib/tools/tts.py"
    participant Edge as "edge_tts Library"
    participant RVC as "rvc/infer/infer.py"
    
    UI->>Core: Trigger with parameters
    Core->>Script: Subprocess call (python tts.py ...)
    Script->>Edge: await Communicate(text, voice, rate).save()
    Edge-->>Script: Write tts_output.wav
    Script-->>Core: Exit 0
    Core->>RVC: Instantiate VoiceConverter
    RVC->>RVC: convert_audio(input=tts_output.wav)
    RVC-->>UI: Final audio path
```
Sources: [core.py:347-368](), [rvc/lib/tools/tts.py:8-29](), [core.py:372-406]()

### EdgeTTS Middleware
The synthesis is handled by a standalone script `rvc/lib/tools/tts.py`. It uses the `edge_tts` library to communicate with Microsoft's servers.
*   **Rate Formatting**: Converts integer slider values to the required string format: `f"+{rate}%"` [rvc/lib/tools/tts.py:15]().
*   **File Handling**: If a `tts_file` path is provided, it overrides the raw `text` parameter [rvc/lib/tools/tts.py:17-23]().

Sources: [rvc/lib/tools/tts.py:1-29]()

## Advanced Settings & RVC Pipeline
Once the base TTS audio is generated, it is fed into the standard RVC inference pipeline with the following parameters:

| Parameter | UI Component | Internal Variable |
| :--- | :--- | :--- |
| **Speaker ID** | `sid` | `sid` |
| **Pitch** | `vc_transform0` | `pitch` |
| **F0 Method** | `f0method0` | `f0_method` |
| **Index Rate** | `index_rate1` | `index_rate` |
| **Volume Envelope** | `rms_mix_rate1` | `volume_envelope` |
| **Consonant Protection** | `protect0` | `protect` |
| **Autotune** | `autotune` | `autotune` |

Sources: [tabs/tts/tts.py:176-292](), [core.py:372-406]()

## Integration with Applio System
The TTS Tab is integrated into the main Gradio application via the `tts_tab()` function called in `app.py`.

```mermaid
graph TD
    subgraph "Applio UI Structure"
        App["app.py"] --> Tabs["gr.Tabs()"]
        Tabs --> Inf["inference_tab()"]
        Tabs --> TTS["tts_tab()"]
        Tabs --> Train["training_tab()"]
    end
    
    subgraph "TTS Logic"
        TTS --> TTS_Logic["tabs/tts/tts.py"]
        TTS_Logic --> TTS_Tool["rvc/lib/tools/tts.py"]
        TTS_Logic --> Core_Infer["core.py:run_infer_script"]
    end
```
Sources: [tabs/tts/tts.py:51](), [core.py:13]()

---

# Page: Additional Tabs and Features

# Additional Tabs and Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/i18n/scan.py](assets/i18n/scan.py)
- [rvc/lib/tools/gdown.py](rvc/lib/tools/gdown.py)
- [rvc/lib/tools/launch_tensorboard.py](rvc/lib/tools/launch_tensorboard.py)
- [rvc/lib/tools/model_download.py](rvc/lib/tools/model_download.py)
- [rvc/lib/tools/tts.py](rvc/lib/tools/tts.py)
- [tabs/download/download.py](tabs/download/download.py)
- [tabs/extra/extra.py](tabs/extra/extra.py)
- [tabs/extra/model_information.py](tabs/extra/model_information.py)
- [tabs/extra/sections/analyzer.py](tabs/extra/sections/analyzer.py)
- [tabs/extra/sections/f0_extractor.py](tabs/extra/sections/f0_extractor.py)
- [tabs/extra/sections/processing.py](tabs/extra/sections/processing.py)
- [tabs/report/report.py](tabs/report/report.py)
- [tabs/settings/sections/filter.py](tabs/settings/sections/filter.py)
- [tabs/settings/sections/realtime_audio.py](tabs/settings/sections/realtime_audio.py)
- [tabs/settings/sections/restart.py](tabs/settings/sections/restart.py)
- [tabs/settings/settings.py](tabs/settings/settings.py)
- [tabs/tensorboard/tensorboard.py](tabs/tensorboard/tensorboard.py)

</details>



This document covers the supplementary tabs and utility features in Applio's web interface beyond the core inference, training, and TTS functionality. These include model management tools, download capabilities, extra audio utilities, and system configuration interfaces.

## Tab Architecture Overview

Applio's additional tabs provide specialized functionality for model management, system utilities, and extensibility. The main application structure defines these tabs alongside the core voice conversion features.

```mermaid
graph TB
    subgraph "app.py Tab Structure"
        AppEntry["Applio Application Entry"]
        AppEntry --> InferenceTab["inference_tab()"]
        AppEntry --> TrainingTab["train_tab()"]
        AppEntry --> TTSTab["tts_tab()"]
        AppEntry --> DownloadTab["download_tab()"]
        AppEntry --> ReportTab["report_tab()"]
        AppEntry --> ExtraTab["extra_tab()"]
        AppEntry --> SettingsTab["settings_tab()"]
        AppEntry --> TensorBoardTab["tensorboard_tab()"]
    end
    
    subgraph "Core Function Orchestration"
        CoreModule["core.py"]
        CoreModule --> DownloadScript["run_download_script()"]
        CoreModule --> InfoScript["run_model_information_script()"]
    end
    
    subgraph "Tab Implementation Modules"
        DownloadModule["tabs/download/download.py"]
        ExtraModule["tabs/extra/extra.py"]
        SettingsModule["tabs/settings/settings.py"]
        ReportModule["tabs/report/report.py"]
        TBModule["tabs/tensorboard/tensorboard.py"]
    end
    
    DownloadTab --> DownloadModule
    ExtraTab --> ExtraModule
    SettingsTab --> SettingsModule
    ReportTab --> ReportModule
    TensorBoardTab --> TBModule
    
    DownloadModule --> DownloadScript
    ExtraModule --> InfoScript
```

**Sources:** [tabs/download/download.py:185-228](), [tabs/extra/extra.py:17-25](), [tabs/settings/settings.py:23-44](), [tabs/tensorboard/tensorboard.py:8-36]()

## Download Tab System

The download tab provides comprehensive model acquisition capabilities, supporting multiple sources and formats. It integrates with the model management system to automatically organize downloaded models into the `logs/` directory.

### Download Architecture

```mermaid
graph TB
    subgraph "Download Interface Components"
        ModelLinkInput["model_link TextBox"]
        DropboxFile["dropbox File Upload"]
        PretrainedDropdown["pretrained_model Dropdown"]
    end
    
    subgraph "Download Processing Pipeline"
        DownloadScript["run_download_script()"]
        ModelDownloadPipeline["model_download_pipeline()"]
        SaveDropModel["save_drop_model()"]
        FetchPretrainedData["fetch_pretrained_data()"]
    end
    
    subgraph "Download Backend Systems"
        URLProcessor["download_from_url()"]
        GoogleDriveHandler["extract_google_drive_id()"]
        HuggingFaceHandler["download_from_huggingface()"]
        FileExtractor["extract() - zip handling"]
        ModelOrganizer["clean_extracted_files()"]
    end
    
    subgraph "Storage Organization"
        LogsDirectory["logs/ directory"]
        ZipsDirectory["logs/zips/ directory"]
        ModelDirectories["logs/model_name/ directories"]
    end
    
    ModelLinkInput --> DownloadScript
    DropboxFile --> SaveDropModel
    
    DownloadScript --> ModelDownloadPipeline
    ModelDownloadPipeline --> URLProcessor
    URLProcessor --> GoogleDriveHandler
    URLProcessor --> HuggingFaceHandler
    URLProcessor --> FileExtractor
    FileExtractor --> ModelOrganizer
    ModelOrganizer --> ModelDirectories
    
    SaveDropModel --> LogsDirectory
```

**Sources:** [tabs/download/download.py:185-218](), [rvc/lib/tools/model_download.py:162-172](), [rvc/lib/tools/model_download.py:36-62]()

### Download Source Support

The system supports multiple download sources with specialized handlers:

| Source Type | Handler Function | Supported Formats |
|-------------|------------------|-------------------|
| Google Drive | `extract_google_drive_id()` | Direct file IDs, `drive.google.com` links |
| HuggingFace | `download_from_huggingface()` | Repository tree links, blob/resolve URLs |
| Direct URLs | `download_file()` | Direct file downloads via `requests` |
| Local Files | `save_drop_model()` | Drag-and-drop `.pth` and `.index` files |

**Sources:** [rvc/lib/tools/model_download.py:64-69](), [rvc/lib/tools/model_download.py:105-122](), [tabs/download/download.py:29-56]()

### Model Organization System

Downloaded models are automatically organized using a standardized directory structure. The `clean_extracted_files` function handles flattening nested folders and renaming files to match the model name.

```mermaid
graph TB
    subgraph "Model Storage Hierarchy"
        LogsRoot["logs/"]
        LogsRoot --> ZipsTemp["zips/ (temporary)"]
        LogsRoot --> ModelDirs["model_name/"]
        ModelDirs --> PthFile["model_name.pth"]
        ModelDirs --> IndexFile["model_name.index"]
    end
    
    subgraph "Organization Process"
        ExtractedFiles["Extracted Files"]
        FormatTitle["format_title()"]
        CleanFiles["clean_extracted_files()"]
    end
    
    ExtractedFiles --> FormatTitle
    FormatTitle --> CleanFiles
    CleanFiles --> ModelDirs
```

**Sources:** [rvc/lib/tools/model_download.py:17-19](), [rvc/lib/tools/model_download.py:195-225](), [tabs/download/download.py:35-52]()

## Extra Utilities Tab

The Extra tab contains utility features for model analysis and F0 curve extraction.

- **Model Information**: Uses `run_model_information_script` to inspect `.pth` file metadata, including sample rate, version, and training configuration. [tabs/extra/model_information.py:9-29]()
- **F0 Curve Extractor**: Provides a dedicated interface for extracting fundamental frequency curves from audio. [tabs/extra/sections/f0_extractor.py]()
- **Audio Analyzer**: Visualizes audio properties and metrics. [tabs/extra/sections/analyzer.py]()

**Sources:** [tabs/extra/extra.py:17-25](), [tabs/extra/model_information.py:9-29]()

## TensorBoard Integration

Applio integrates TensorBoard to monitor training metrics like generator/discriminator loss and mel-spectrogram reconstruction loss in real-time.

### TensorBoard Lifecycle
1. **Launch**: The `launch_tensorboard` function starts a background thread using `tensorboard.program.TensorBoard`. [rvc/lib/tools/launch_tensorboard.py:31-40]()
2. **Configuration**: It points to the `logs` directory and sets a path prefix `/tensorboard`. [rvc/lib/tools/launch_tensorboard.py:48]()
3. **UI Display**: The Gradio UI renders an `gr.HTML` iframe pointing to the local TensorBoard instance. [tabs/tensorboard/tensorboard.py:14]()

**Sources:** [rvc/lib/tools/launch_tensorboard.py:43-62](), [tabs/tensorboard/tensorboard.py:8-36]()

## Settings and Configuration Management

The Settings tab provides access to system configuration, language preferences, and hardware settings.

### General Settings
- **Filter State**: Manages the global filter state for model discovery. [tabs/settings/sections/filter.py]()
- **Language**: Controlled via `lang_tab`, which interfaces with the `I18nAuto` class. [tabs/settings/sections/lang.py]()
- **Restart**: Provides a method to clear the console and re-execute the Python process (`os.execl`). [tabs/settings/sections/restart.py:77-83]()
- **Real-time Audio**: Configures ASIO support and sample rates for low-latency streaming. [tabs/settings/sections/realtime_audio.py:59-95]()

### Training Settings
- **Precision**: Configures FP16, BF16, or FP32 training modes. [tabs/settings/sections/precision.py]()
- **Model Author**: Sets the default author metadata for trained models. [tabs/settings/sections/model_author.py]()

**Sources:** [tabs/settings/settings.py:27-44](), [tabs/settings/sections/realtime_audio.py:18-30]()

## Report System

The Report tab provides a specialized tool for recording the screen to capture bugs, which are then converted from Base64 to an `.mp4` file for GitHub issue submission.

- **Function**: `save_base64_video` decodes the recorded stream. [tabs/report/report.py:29-36]()
- **UI Integration**: Uses a custom JavaScript bridge (`record_button.js`) to interact with the browser's MediaRecorder API. [tabs/report/report.py:15-26]()

**Sources:** [tabs/report/report.py:39-80]()

---

# Page: Model Management

# Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rvc/lib/tools/gdown.py](rvc/lib/tools/gdown.py)
- [rvc/lib/tools/model_download.py](rvc/lib/tools/model_download.py)
- [rvc/train/process/extract_index.py](rvc/train/process/extract_index.py)
- [rvc/train/process/extract_model.py](rvc/train/process/extract_model.py)
- [rvc/train/process/model_information.py](rvc/train/process/model_information.py)
- [rvc/train/train.py](rvc/train/train.py)
- [rvc/train/utils.py](rvc/train/utils.py)
- [tabs/download/download.py](tabs/download/download.py)
- [tabs/extra/model_information.py](tabs/extra/model_information.py)

</details>



This document provides a comprehensive guide to Applio's model management system, covering downloading pre-trained models, managing model metadata, voice model blending, and model export/distribution. The system integrates multiple components for acquiring, organizing, and manipulating voice conversion models through both UI and programmatic interfaces.

For information about using models during voice conversion inference, see [Inference System](#5). For details about training new models, see [Training System](#4).

## 8.1 Downloading Pre-trained Models

This subsection covers the comprehensive model download system that supports multiple sources and provides both UI and programmatic interfaces for model acquisition.

### Download System Architecture

The model download system integrates multiple source handlers with automatic processing and organization:

```mermaid
graph TB
    subgraph "UI Layer"
        download_tab["download_tab()"]
        model_link["model_link (Textbox)"]
        dropbox["dropbox (File)"]
        pretrained_model["pretrained_model (Dropdown)"]
        save_drop_model["save_drop_model()"]
    end
    
    subgraph "Core Pipeline"
        run_download_script["run_download_script()"]
        model_download_pipeline["model_download_pipeline()"]
        download_from_url["download_from_url()"]
        handle_extraction_process["handle_extraction_process()"]
    end
    
    subgraph "Source Handlers" 
        extract_google_drive_id["extract_google_drive_id()"]
        download_from_huggingface["download_from_huggingface()"]
        download_blob_or_resolve["download_blob_or_resolve()"]
        gdown_download["gdown.download()"]
    end
    
    subgraph "File Processing"
        extract["extract()"]
        clean_extracted_files["clean_extracted_files()"]
        search_pth_index["search_pth_index()"]
        format_title["format_title()"]
    end
    
    download_tab --> model_link
    download_tab --> dropbox
    download_tab --> pretrained_model
    
    model_link --> run_download_script
    dropbox --> save_drop_model
    run_download_script --> model_download_pipeline
    model_download_pipeline --> download_from_url
    
    download_from_url --> extract_google_drive_id
    download_from_url --> download_from_huggingface
    download_from_url --> download_blob_or_resolve
    extract_google_drive_id --> gdown_download
    
    download_from_url --> handle_extraction_process
    handle_extraction_process --> extract
    extract --> clean_extracted_files
    clean_extracted_files --> search_pth_index
    save_drop_model --> format_title
```

Sources: [tabs/download/download.py:185-218](), [rvc/lib/tools/model_download.py:162-171](), [rvc/lib/tools/model_download.py:36-61]()

### Model Download Sources

The system supports multiple model sources with specialized handlers:

| Source Type | Handler Function | Detection Pattern | Processing Method |
|-------------|------------------|-------------------|-------------------|
| Google Drive | `extract_google_drive_id()` | `drive.google.com` | `gdown` library with ID extraction |
| HuggingFace | `download_from_huggingface()` | `/tree/main` | BeautifulSoup HTML parsing |
| Blob/Resolve URLs | `download_blob_or_resolve()` | `/blob/`, `/resolve/` | URL transformation |
| Direct URLs | `download_file()` | Other patterns | Direct HTTP download |

Sources: [rvc/lib/tools/model_download.py:64-132](), [rvc/lib/tools/gdown.py:100-112]()

### Pretrained Model Management

The system maintains a catalog of pretrained models (base models for training) from a remote configuration:

```mermaid
graph LR
    subgraph "Pretrained Flow"
        json_url["json_url (pretrains.json)"]
        fetch_pretrained_data["fetch_pretrained_data()"]
        local_storage["rvc/models/pretraineds/custom/"]
        
        get_pretrained_list["get_pretrained_list()"]
        get_pretrained_sample_rates["get_pretrained_sample_rates()"]
        download_pretrained_model["download_pretrained_model()"]
    end
    
    json_url --> fetch_pretrained_data
    fetch_pretrained_data --> local_storage
    fetch_pretrained_data --> get_pretrained_list
    fetch_pretrained_data --> get_pretrained_sample_rates
    
    get_pretrained_sample_rates --> download_pretrained_model
```

The system fetches pretrains from HuggingFace to populate the `pretrained_model` dropdown in the UI.

Sources: [tabs/download/download.py:58-94](), [tabs/download/download.py:122-162]()

## 8.2 Model Information and Metadata

This subsection covers the model storage architecture, metadata extraction, and information management systems.

### Model Metadata Structure

The `extract_model()` function creates weight-stripped model files (`.pth`) with embedded metadata for distribution.

| Field | Source Key | Description |
|-------|------------|-------------|
| Model Name | `model_name` | Original training name [rvc/train/process/extract_model.py:96]() |
| Model Creator | `author` | Model author from config [rvc/train/process/extract_model.py:97]() |
| Epochs | `epoch` | Training epochs completed [rvc/train/process/extract_model.py:86]() |
| Steps | `step` | Training steps completed [rvc/train/process/extract_model.py:87]() |  
| Sampling Rate | `sr` | Audio sample rate [rvc/train/process/extract_model.py:88]() |
| Dataset Length | `dataset_length` | Training dataset duration [rvc/train/process/extract_model.py:95]() |
| Creation Date | `creation_date` | Model creation timestamp [rvc/train/process/extract_model.py:91]() |
| Model Hash | `model_hash` | SHA256 hash of parameters [rvc/train/process/extract_model.py:94]() |
| Vocoder | `vocoder` | Vocoder type (e.g., RefineGAN) [rvc/train/process/extract_model.py:100]() |
| Embedder Model | `embedder_model` | Feature embedder used [rvc/train/process/extract_model.py:98]() |

Sources: [rvc/train/process/extract_model.py:60-101](), [rvc/train/process/model_information.py:15-47]()

### Model Information System

The `model_information()` function extracts and prettifies these fields for display in the "Extra" tab of the web UI.

```mermaid
graph TB
    subgraph "Metadata Flow"
        pth_path["Path to .pth"]
        torch_load["torch.load(weights_only=True)"]
        prettify_date["prettify_date()"]
        info_str["Formatted Information String"]
    end
    
    pth_path --> torch_load
    torch_load --> prettify_date
    prettify_date --> info_str
```

Sources: [rvc/train/process/model_information.py:15-47](), [tabs/extra/model_information.py:9-29]()

## 8.3 Voice Model Blending

This subsection covers the voice model blending system that allows combining two trained models to create hybrid voice characteristics using a weighted ratio.

### Model Fusion Process

The blending system allows users to interpolate between the weights of two models. This is primarily handled via the `voice_blender_tab` in the UI.

| Parameter | UI Component | Range | Purpose |
|-----------|--------------|-------|---------|
| Model Name | `model_fusion_name` | Text | Output model filename |
| Model A Path | `model_fusion_a` | File path | Primary model source |
| Model B Path | `model_fusion_b` | File path | Secondary model source |
| Blend Ratio | `alpha_a` | 0.0 - 1.0 | Weighting factor (Alpha) |

The fusion involves loading two checkpoints and calculating `new_weight = (Alpha * Weight_A) + ((1 - Alpha) * Weight_B)`.

Sources: [tabs/voice_blender/voice_blender.py:17-98]()

## 8.4 Model Export and Distribution

Applio includes tools for packaging models for sharing, ensuring they are optimized for inference.

### Extraction and Weight Stripping
During or after training, `extract_model()` is used to remove optimizer states and non-essential weights (like `enc_q` for VAE-based RVC), significantly reducing file size.
- **Precision**: Weights are converted to half-precision (`.half()`) to save space [rvc/train/process/extract_model.py:62]().
- **Compatibility**: The system uses `replace_keys_in_dict` to ensure `state_dict` keys are compatible with the inference engine [rvc/train/process/extract_model.py:103-109]().

### FAISS Index Export
For high-quality retrieval, an index file is generated using the `extract_index.py` script. It uses `faiss` to create an `IVF` (Inverted File) index of the extracted speech features.
- **Algorithm**: Supports `KMeans` clustering for large datasets [rvc/train/process/extract_index.py:49-60]().
- **Storage**: Saved as a `{model_name}.index` file alongside the `.pth` [rvc/train/process/extract_index.py:22-23]().

Sources: [rvc/train/process/extract_model.py:27-111](), [rvc/train/process/extract_index.py:10-75]()

---

# Page: Downloading Pre-trained Models

# Downloading Pre-trained Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rvc/lib/tools/gdown.py](rvc/lib/tools/gdown.py)
- [rvc/lib/tools/model_download.py](rvc/lib/tools/model_download.py)
- [rvc/lib/tools/prerequisites_download.py](rvc/lib/tools/prerequisites_download.py)
- [rvc/lib/tools/split_audio.py](rvc/lib/tools/split_audio.py)
- [rvc/lib/utils.py](rvc/lib/utils.py)
- [tabs/download/download.py](tabs/download/download.py)
- [tabs/extra/model_information.py](tabs/extra/model_information.py)

</details>



This document covers the pre-trained model downloading system in Applio, including the various download sources, user interfaces, and processing pipelines. This system enables users to acquire voice conversion models through multiple methods: direct URL downloads, drag-and-drop file uploads, and selection from a curated pretrained model catalog. It also details the automated `prerequisites_download` system for core RVC components like HiFi-GAN and embedders.

For information about managing downloaded models after acquisition, see [Model Information and Metadata](#8.2). For details on training custom models, see [Training System](#4).

## Overview

The downloading system supports three primary acquisition methods:
- **URL-based downloads** from Google Drive, HuggingFace, and direct HTTP links [rvc/lib/tools/model_download.py:37-56]().
- **Drag-and-drop uploads** for local `.pth` and `.index` files [tabs/download/download.py:207-218]().
- **Pretrained model catalog** with curated models from remote repositories [tabs/download/download.py:221-230]().
- **Prerequisites System**: Automated downloading of necessary RVC assets (Hubert, RMVPE, HiFi-GAN) [rvc/lib/tools/prerequisites_download.py:137-167]().

## System Architecture

```mermaid
graph TB
    subgraph "User Interfaces"
        DownloadTab["download_tab()"]
        DropBox["gr.File dropbox"]
        URLInput["model_link TextBox"]
        PretrainedDropdown["pretrained_model Dropdown"]
    end
    
    subgraph "Core Download Pipeline"
        ModelDownloadPipeline["model_download_pipeline()"]
        SaveDropModel["save_drop_model()"]
        DownloadPretrainedModel["download_pretrained_model()"]
        PrerequisitesPipeline["prequisites_download_pipeline()"]
    end
    
    subgraph "Download Handlers"
        DownloadFromURL["download_from_url()"]
        ExtractGoogleDriveID["extract_google_drive_id()"]
        DownloadBlobOrResolve["download_blob_or_resolve()"]
        DownloadFromHuggingface["download_from_huggingface()"]
        GdownDownload["gdown.download()"]
        WgetDownload["wget.download()"]
    end
    
    subgraph "Processing & Storage"
        HandleExtractionProcess["handle_extraction_process()"]
        ExtractZip["extract()"]
        CleanExtractedFiles["clean_extracted_files()"]
        SearchPthIndex["search_pth_index()"]
    end
    
    subgraph "Storage Locations"
        ZipsPath["logs/zips/"]
        LogsPath["logs/{model_name}/"]
        PretrainedPath["rvc/models/pretraineds/custom/"]
        EmbedderPath["rvc/models/embedders/"]
    end
    
    URLInput --> ModelDownloadPipeline
    ModelDownloadPipeline --> DownloadFromURL
    DownloadFromURL --> ExtractGoogleDriveID
    DownloadFromURL --> DownloadBlobOrResolve
    DownloadFromURL --> DownloadFromHuggingface
    DownloadFromURL --> GdownDownload
    
    DropBox --> SaveDropModel
    SaveDropModel --> LogsPath
    
    PretrainedDropdown --> DownloadPretrainedModel
    DownloadPretrainedModel --> PretrainedPath
    
    ModelDownloadPipeline --> HandleExtractionProcess
    HandleExtractionProcess --> ExtractZip
    ExtractZip --> CleanExtractedFiles
    CleanExtractedFiles --> SearchPthIndex
    
    PrerequisitesPipeline --> DownloadMappingFiles["download_mapping_files()"]
    DownloadMappingFiles --> EmbedderPath
    
    DownloadFromURL --> ZipsPath
    HandleExtractionProcess --> LogsPath
```

Sources: [tabs/download/download.py:186-230](), [rvc/lib/tools/model_download.py:162-192](), [rvc/lib/tools/prerequisites_download.py:137-149]()

## Prerequisites Download System

Applio features a specialized pipeline to ensure all required pre-trained neural network components are present before operation. This is handled by `rvc/lib/tools/prerequisites_download.py`.

### Component Categories
The system categorizes assets into four lists:
1.  **HiFi-GAN/RefineGAN**: Vocoder pretraineds used for generator and discriminator training [rvc/lib/tools/prerequisites_download.py:8-31]().
2.  **Predictors**: Models like `rmvpe.pt` and `fcpe.pt` for pitch extraction [rvc/lib/tools/prerequisites_download.py:32]().
3.  **Embedders**: Content extractors such as `contentvec` [rvc/lib/tools/prerequisites_download.py:33]().
4.  **Executables**: Platform-specific binaries like `ffmpeg.exe` (Windows only) [rvc/lib/tools/prerequisites_download.py:34-36]().

### Implementation Details
- **Multi-threading**: Uses `ThreadPoolExecutor` to download multiple files concurrently [rvc/lib/tools/prerequisites_download.py:85-99]().
- **Size Calculation**: `calculate_total_size()` performs a HEAD request via `requests.head` to determine download volume before starting [rvc/lib/tools/prerequisites_download.py:118-134]().
- **Dynamic Mapping**: Files are mapped from remote HuggingFace paths to local directory structures using `folder_mapping_list` [rvc/lib/tools/prerequisites_download.py:38-44]().

Sources: [rvc/lib/tools/prerequisites_download.py:47-60](), [rvc/lib/tools/prerequisites_download.py:80-99]()

## URL-Based Downloads

The `model_download_pipeline()` routes URLs to specialized handlers:

### Google Drive Support
- **Function**: `extract_google_drive_id()` and `gdown.download()` [rvc/lib/tools/model_download.py:40-47]().
- **Mechanism**: The `gdown.py` utility handles Google's security confirmation pages by extracting download tokens and UUIDs [rvc/lib/tools/gdown.py:29-70]().
- **Session Management**: Uses a persistent `requests.session()` to manage cookies for bypassing download warnings [rvc/lib/tools/gdown.py:73-97]().

### HuggingFace Repository Support
- **Function**: `download_from_huggingface()` [rvc/lib/tools/model_download.py:105-122]().
- **Logic**: If a URL contains `/tree/main`, the system uses `BeautifulSoup` to scrape the page for `.zip` links, then converts the `blob` path to a `resolve` path for direct downloading [rvc/lib/tools/model_download.py:107-117]().

Sources: [rvc/lib/tools/model_download.py:64-69](), [rvc/lib/tools/gdown.py:100-141]()

## Pretrained Model Catalog

Applio provides a curated list of pre-trained base models (e.g., "Titan") via a remote JSON manifest.

### Catalog Logic
- **Remote Fetching**: Attempts to download `pretrains.json` from HuggingFace [tabs/download/download.py:58-75]().
- **Local Fallback**: If offline, it attempts to read the cached version in `rvc/models/pretraineds/custom/pretrains.json` [tabs/download/download.py:61-70]().
- **Parallel Fetching**: The `download_pretrained_model` function uses `ThreadPoolExecutor(max_workers=2)` to fetch the Discriminator (D) and Generator (G) files simultaneously [tabs/download/download.py:154-159]().

Sources: [tabs/download/download.py:97-105](), [tabs/download/download.py:122-144]()

## Embedder Model Management

Embedders (Hubert, ContentVec, SPIN) are managed via `rvc/lib/utils.py`.

```mermaid
flowchart LR
    A["load_embedding(embedder_model)"] --> B{Local exists?}
    B -- No --> C["Download .bin & .json"]
    C --> D["wget.download()"]
    B -- Yes --> E["HubertModel.from_pretrained()"]
    D --> E
```

### Supported Embedders
The system maintains a registry of URLs for various embedders:
- `contentvec` [rvc/lib/utils.py:118]()
- `spin` and `spin-v2` [rvc/lib/utils.py:119-120]()
- Language-specific Hubert variants (Chinese, Japanese, Korean) [rvc/lib/utils.py:121-123]()

### Custom Embedders
Users can provide a `custom_embedder` path. If the path does not exist, the system defaults back to `contentvec` [rvc/lib/utils.py:135-140]().

Sources: [rvc/lib/utils.py:106-156]()

## File Processing and Organization

### Extraction and Cleaning
After a ZIP is downloaded to `logs/zips/`, `handle_extraction_process()` triggers:
1.  **Extraction**: Unzips the archive into `logs/{model_name}` [rvc/lib/tools/model_download.py:176-181]().
2.  **macOS Cleanup**: Deletes `__MACOSX` folders if present [rvc/lib/tools/model_download.py:196-198]().
3.  **Directory Flattening**: If the ZIP contains a single nested folder, its contents are moved up to the root model directory [rvc/lib/tools/model_download.py:200-212]().
4.  **Renaming**: Files are renamed to match the `model_name` (e.g., `myvoice.pth` and `myvoice.index`) [rvc/lib/tools/model_download.py:214-221]().

### Drag-and-Drop
The `save_drop_model` function validates uploaded files. It specifically checks for the presence of "pth" or "index" in the filename before moving the file from the Gradio temporary directory to the permanent `logs/{model_name}` folder [tabs/download/download.py:29-53]().

Sources: [rvc/lib/tools/model_download.py:174-192](), [tabs/download/download.py:35-51]()

---

# Page: Model Information and Metadata

# Model Information and Metadata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rvc/lib/tools/gdown.py](rvc/lib/tools/gdown.py)
- [rvc/lib/tools/model_download.py](rvc/lib/tools/model_download.py)
- [rvc/train/process/extract_index.py](rvc/train/process/extract_index.py)
- [rvc/train/process/extract_model.py](rvc/train/process/extract_model.py)
- [rvc/train/process/model_information.py](rvc/train/process/model_information.py)
- [rvc/train/train.py](rvc/train/train.py)
- [rvc/train/utils.py](rvc/train/utils.py)
- [tabs/download/download.py](tabs/download/download.py)
- [tabs/extra/model_information.py](tabs/extra/model_information.py)

</details>



This document covers the structure, metadata, and management of voice conversion models in Applio. It explains how model files are organized, what metadata they contain, and how this information is used throughout the system.

For information about training new models, see [Training System](#4). For details about using models for voice conversion, see [Inference System](#5). For model downloading interfaces, see [Downloading Pre-trained Models](#8.1).

## Model File Structure

Applio voice conversion models are stored as PyTorch `.pth` files containing both the neural network weights and comprehensive metadata. Each model file is a serialized dictionary with standardized keys that enable compatibility checking, version management, and system integration.

### Core Model Components

```mermaid
graph TD
    ModelFile["model.pth file"] --> Weights["weight dictionary"]
    ModelFile --> Config["config array"]
    ModelFile --> Metadata["metadata fields"]
    
    Weights --> ModelWeights["Neural network parameters"]
    Config --> Architecture["Model architecture params"]
    Config --> AudioParams["Audio processing params"]
    
    Metadata --> TrainingInfo["Training metadata"]
    Metadata --> SystemInfo["System metadata"] 
    Metadata --> CompatInfo["Compatibility info"]
    
    TrainingInfo --> Epoch["epoch"]
    TrainingInfo --> Step["step"]
    TrainingInfo --> DatasetLength["dataset_length"]
    
    SystemInfo --> CreationDate["creation_date"]
    SystemInfo --> ModelHash["model_hash"]
    SystemInfo --> Author["author"]
    SystemInfo --> ModelName["model_name"]
    
    CompatInfo --> SampleRate["sr"]
    CompatInfo --> F0["f0"]
    CompatInfo --> Version["version"]
    CompatInfo --> Vocoder["vocoder"]
    CompatInfo --> EmbedderModel["embedder_model"]
    CompatInfo --> SpeakersId["speakers_id"]
```

Sources: [rvc/train/process/extract_model.py:60-101]()

### Metadata Fields Reference

The `extract_model` function populates an `OrderedDict` with the following fields before saving:

| Field | Type | Description | Usage |
|-------|------|-------------|-------|
| `weight` | dict | Neural network parameters | Core model weights (FP16 converted) excluding `enc_q` [rvc/train/process/extract_model.py:61-64]() |
| `config` | list | Architecture configuration | 18-element list defining model structure [rvc/train/process/extract_model.py:65-84]() |
| `epoch` | int | Training epochs completed | Training progress tracking [rvc/train/process/extract_model.py:86]() |
| `step` | int | Training steps completed | Fine-grained progress tracking [rvc/train/process/extract_model.py:87]() |
| `sr` | int | Sample rate (Hz) | Audio compatibility checking [rvc/train/process/extract_model.py:88]() |
| `f0` | bool | Pitch guidance enabled | Determines inference pipeline [rvc/train/process/extract_model.py:89]() |
| `version` | str | Model version ("v1", "v2") | Architecture compatibility [rvc/train/process/extract_model.py:90]() |
| `creation_date` | str | ISO timestamp of creation | Model provenance tracking [rvc/train/process/extract_model.py:91]() |
| `model_hash` | str | SHA256 hash identifier | Unique model identification based on name, epoch, step, and config [rvc/train/process/extract_model.py:93-94]() |
| `dataset_length` | float | Training data duration | Pulled from `model_info.json` [rvc/train/process/extract_model.py:95]() |
| `model_name` | str | Human-readable name | UI display and organization [rvc/train/process/extract_model.py:96]() |
| `author` | str | Model creator | Pulled from `assets/config.json` [rvc/train/process/extract_model.py:97]() |
| `vocoder` | str | Vocoder type used | Audio synthesis compatibility [rvc/train/process/extract_model.py:100]() |
| `embedder_model` | str | Speaker embedder used | Feature extraction method [rvc/train/process/extract_model.py:98]() |
| `speakers_id` | int | Maximum speaker ID | Multi-speaker model support [rvc/train/process/extract_model.py:99]() |

Sources: [rvc/train/process/extract_model.py:43-101]()

## Model Information Extraction

The `model_information` function provides a standardized way to inspect model metadata without loading the full model weights into memory by using `weights_only=True`.

### Information Loading Process

```mermaid
graph TD
    LoadModel["torch.load(path, map_location='cpu', weights_only=True)"] --> ExtractFields["Extract metadata fields"]
    ExtractFields --> FormatOutput["Format for display"]
    
    ExtractFields --> CoreFields["Core model info"]
    ExtractFields --> TrainingFields["Training info"] 
    ExtractFields --> SystemFields["System info"]
    
    CoreFields --> ModelName["model_name"]
    CoreFields --> SampleRate["sr"]
    CoreFields --> Vocoder["vocoder"]
    
    TrainingFields --> Epochs["epoch"]
    TrainingFields --> Steps["step"]
    TrainingFields --> DatasetLen["dataset_length"]
    
    SystemFields --> CreationDate["creation_date"]
    SystemFields --> Author["author"]
    SystemFields --> Hash["model_hash"]
    
    FormatOutput --> DisplayText["Formatted text output"]
```

Sources: [rvc/train/process/model_information.py:15-47]()

### Date Formatting

Model creation dates are stored in ISO format and converted via `prettify_date` for human-readable display:

```python
def prettify_date(date_str):
    if date_str is None:
        return "None"
    try:
        date_time_obj = datetime.strptime(date_str, "%Y-%m-%dT%H:%M:%S.%f")
        return date_time_obj.strftime("%Y-%m-%d %H:%M:%S")
    except ValueError:
        return "Invalid date format"
```

Sources: [rvc/train/process/model_information.py:5-12]()

## Model Storage and Indexing

Applio organizes models within the `logs/` directory. Each model typically consists of a weights file (`.pth`) and a feature retrieval index (`.index`).

### Directory Structure

```mermaid
graph TD
    LogsDir["logs/ directory"] --> ModelDirs["Individual model directories"]
    ModelDirs --> ModelFolder["model_name/"]
    
    ModelFolder --> PthFile["model_name.pth"]
    ModelFolder --> IndexFile["model_name.index"]
    ModelFolder --> InfoFile["model_info.json"]
    ModelFolder --> TrainingFiles["Training artifacts"]
    
    TrainingFiles --> Checkpoints["G_*.pth, D_*.pth"]
    TrainingFiles --> ExtractedFeatures["extracted/ directory"]
    TrainingFiles --> SlicedAudios["sliced_audios/ directory"]
    
    ZipsDir["logs/zips/"] --> TempZips["Temporary zip files"]
```

Sources: [rvc/train/train.py:103-106](), [rvc/lib/tools/model_download.py:17-18](), [rvc/train/process/extract_index.py:13-23]()

### Index Generation

The `extract_index.py` script generates the FAISS index required for feature retrieval during inference. It processes extracted features from the `extracted/` folder and uses `MiniBatchKMeans` if the dataset exceeds 200,000 vectors.

- **Algorithm**: `IVF{n},Flat` [rvc/train/process/extract_index.py:65]()
- **Dimension**: 768 (ContentVec/HuBERT standard) [rvc/train/process/extract_index.py:65]()
- **Clustering**: `MiniBatchKMeans` with 10,000 clusters [rvc/train/process/extract_index.py:51-59]()

Sources: [rvc/train/process/extract_index.py:43-75]()

## Model Download and Extraction

The model download system handles various sources and automatically extracts and organizes downloaded models.

### Download Sources Support

```mermaid
graph TD
    DownloadURL["Input URL"] --> URLType["Determine URL type"]
    
    URLType --> GoogleDrive["Google Drive"]
    URLType --> HuggingFace["Hugging Face"]
    URLType --> BlobResolve["Blob/Resolve URLs"]
    URLType --> DirectFile["Direct file URLs"]
    
    GoogleDrive --> GDriveID["extract_google_drive_id()"]
    HuggingFace --> HFDownload["download_from_huggingface()"]
    BlobResolve --> BlobDownload["download_blob_or_resolve()"]
    
    GDriveID --> GDown["gdown.download()"]
    HFDownload --> SaveContent["save_response_content()"]
    BlobDownload --> SaveContent
    
    SaveContent --> Extraction["handle_extraction_process()"]
    Extraction --> Clean["clean_extracted_files()"]
```

Sources: [rvc/lib/tools/model_download.py:36-56](), [rvc/lib/tools/gdown.py:100-112]()

### Automatic File Organization

The `clean_extracted_files` function standardizes the contents of a downloaded model folder by:
1. Removing macOS metadata (`__MACOSX`) [rvc/lib/tools/model_download.py:196-198]().
2. Flattening nested subdirectories [rvc/lib/tools/model_download.py:200-212]().
3. Renaming `.pth` and `.index` files to match the model folder name [rvc/lib/tools/model_download.py:214-225]().

Sources: [rvc/lib/tools/model_download.py:195-225]()

## Checkpoint Management

During training, the system distinguishes between full training checkpoints and "extracted" weights.

### Checkpoint vs. Extracted Model

| Feature | Full Checkpoint (`G_*.pth`) | Extracted Model (`.pth`) |
|-------|------|-------------|
| **Contents** | Weights, Optimizer state, Scaler, Iteration [rvc/train/utils.py:102-108]() | Stripped weights, Config, Metadata [rvc/train/process/extract_model.py:60-101]() |
| **Size** | Large (includes gradients/optimizer) | Small (weights only, half-precision) |
| **Purpose** | Resuming training [rvc/train/utils.py:34-43]() | Inference and distribution |
| **Precision** | Full (FP32) | Half (FP16) [rvc/train/process/extract_model.py:62]() |

Sources: [rvc/train/utils.py:86-120](), [rvc/train/process/extract_model.py:60-111]()

---

# Page: Voice Model Blending

# Voice Model Blending

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/themes/Applio.py](assets/themes/Applio.py)
- [assets/themes/theme_list.json](assets/themes/theme_list.json)
- [core.py](core.py)
- [rvc/lib/predictors/FCPE.py](rvc/lib/predictors/FCPE.py)
- [rvc/train/data_utils.py](rvc/train/data_utils.py)
- [rvc/train/losses.py](rvc/train/losses.py)
- [rvc/train/process/change_info.py](rvc/train/process/change_info.py)
- [rvc/train/process/model_blender.py](rvc/train/process/model_blender.py)
- [tabs/train/train.py](tabs/train/train.py)
- [tabs/voice_blender/voice_blender.py](tabs/voice_blender/voice_blender.py)

</details>



Voice Model Blending allows users to combine two trained RVC voice models by interpolating their neural network weights to create a new hybrid model that exhibits characteristics from both source models. This process creates entirely new voice models by mathematically blending the learned features of existing models.

For information about downloading and managing voice models, see [Downloading Pre-trained Models](#8.1). For details about model metadata and file formats, see [Model Information and Metadata](#8.2).

## Blending Process Overview

Voice model blending works by performing weighted interpolation between the parameters of two compatible RVC models. The process takes two `.pth` model files and creates a new model whose characteristics fall somewhere between the two source models based on a user-specified blend ratio.

```mermaid
graph TD
    A["Source Model A<br/>(.pth file)"] --> C["model_blender()"]
    B["Source Model B<br/>(.pth file)"] --> C
    D["Blend Ratio<br/>(0.0 to 1.0)"] --> C
    C --> E["Compatibility Check<br/>(sample rates, architecture)"]
    E --> F["Weight Extraction<br/>extract()"]
    F --> G["Linear Interpolation<br/>ratio * A + (1-ratio) * B"]
    G --> H["New Blended Model<br/>(logs/{name}.pth)"]
    
    E --> I["Error: Incompatible Models"]
```

**Sources:** [rvc/train/process/model_blender.py:17-76]()

## Core Implementation

The blending functionality is implemented in the `model_blender()` function which handles the mathematical interpolation of model weights.

### Model Loading and Validation

The system first loads both model files and performs compatibility checks:

```mermaid
graph LR
    A["torch.load(path1)"] --> B["Extract Sample Rate"]
    C["torch.load(path2)"] --> D["Extract Sample Rate"]
    B --> E["Sample Rate Comparison"]
    D --> E
    E --> F{"Rates Match?"}
    F -->|Yes| G["Architecture Check"]
    F -->|No| H["Return Error"]
    G --> I{"Keys Match?"}
    I -->|Yes| J["Proceed to Blending"]
    I -->|No| K["Return Architecture Error"]
```

**Sources:** [rvc/train/process/model_blender.py:20-31](), [rvc/train/process/model_blender.py:47-48]()

### Weight Extraction Process

The `extract()` function processes model checkpoints to isolate the neural network weights:

| Component | Action | Purpose |
|-----------|---------|---------|
| `ckpt["model"]` | Extract model weights | Get trainable parameters |
| `"enc_q"` keys | Skip/ignore | Remove encoder quantization weights [rvc/train/process/model_blender.py:11-12]() |
| `opt["weight"]` | Store filtered weights | Prepare for interpolation |

**Sources:** [rvc/train/process/model_blender.py:6-14]()

### Blending Algorithm

The core blending operation performs linear interpolation between corresponding model parameters:

```mermaid
graph TD
    A["Model A Weights"] --> C["Linear Interpolation"]
    B["Model B Weights"] --> C
    D["Blend Ratio (α)"] --> C
    C --> E["For each weight key:"]
    E --> F["Special Case: emb_g.weight"]
    E --> G["Standard Case: Other weights"]
    F --> H["Handle shape mismatch<br/>min_shape0 = min(A.shape[0], B.shape[0])"]
    G --> I["Standard interpolation<br/>α * A + (1-α) * B"]
    H --> J["Result weights"]
    I --> J
```

The interpolation formula used is:
- Standard weights: `ratio * (ckpt1[key].float()) + (1 - ratio) * (ckpt2[key].float())` [rvc/train/process/model_blender.py:61-62]()
- Special case for `emb_g.weight` when shapes differ: Uses minimum shape dimension to prevent size mismatch errors [rvc/train/process/model_blender.py:53-58]().
- Precision: The resulting weights are converted to half-precision (`.half()`) to optimize file size and inference performance [rvc/train/process/model_blender.py:58-62]().

**Sources:** [rvc/train/process/model_blender.py:52-62]()

## User Interface Integration

The voice blender interface is implemented as a Gradio tab that provides an intuitive way to perform model blending operations.

### UI Component Structure

The `voice_blender_tab()` function in `tabs/voice_blender/voice_blender.py` aggregates the necessary UI elements for the fusion process.

```mermaid
graph TD
    A["voice_blender_tab()"] --> B["Model Name Input<br/>model_fusion_name"]
    A --> C["Model A Section"]
    A --> D["Model B Section"]
    A --> E["Blend Controls"]
    
    C --> F["File Dropbox<br/>model_fusion_a_dropbox"]
    C --> G["Path Input<br/>model_fusion_a"]
    
    D --> H["File Dropbox<br/>model_fusion_b_dropbox"]
    D --> I["Path Input<br/>model_fusion_b"]
    
    E --> J["Blend Ratio Slider<br/>alpha_a (0-1)"]
    E --> K["Fusion Button<br/>model_fusion_button"]
    
    K --> L["run_model_blender_script()"]
    L --> M["Output Info<br/>model_fusion_output_info"]
    L --> N["Download Link<br/>model_fusion_pth_output"]
```

**Sources:** [tabs/voice_blender/voice_blender.py:17-98]()

### File Upload Handling

The interface supports both file drag-and-drop and manual path entry through the `update_model_fusion()` callback:

| Input Method | Component | Handler |
|--------------|-----------|---------|
| Drag & Drop | `model_fusion_a_dropbox` | `update_model_fusion()` [tabs/voice_blender/voice_blender.py:88-92]() |
| Manual Path | `model_fusion_a` | Direct text input [tabs/voice_blender/voice_blender.py:38-44]() |
| Drag & Drop | `model_fusion_b_dropbox` | `update_model_fusion()` [tabs/voice_blender/voice_blender.py:94-98]() |
| Manual Path | `model_fusion_b` | Direct text input [tabs/voice_blender/voice_blender.py:49-55]() |

**Sources:** [tabs/voice_blender/voice_blender.py:13-14](), [tabs/voice_blender/voice_blender.py:17-98]()

## Model Compatibility Requirements

For successful blending, models must meet specific compatibility criteria:

### Sample Rate Matching

Both models must have identical sample rates. The system performs string normalization by replacing 'k' with '000' for comparison:

```python
sr1 = str(ckpt1["sr"]).lower().replace("k", "000")
sr2 = str(ckpt2["sr"]).lower().replace("k", "000")
```

**Sources:** [rvc/train/process/model_blender.py:23-24]()

### Architecture Compatibility

The models must have identical network architectures, verified by comparing the sorted list of parameter keys. Models with different architectures will fail with the error: "Fail to merge the models. The model architectures are not the same."

**Sources:** [rvc/train/process/model_blender.py:47-48]()

### Configuration Preservation

The blended model inherits configuration from the first model (Model A):

| Parameter | Source | Purpose |
|-----------|---------|---------|
| `config` | Model A | Network architecture configuration [rvc/train/process/model_blender.py:32]() |
| `f0` | Model A | F0 (pitch) guidance setting [rvc/train/process/model_blender.py:33]() |
| `version` | Model A | RVC version compatibility [rvc/train/process/model_blender.py:34]() |
| `vocoder` | Model A | Vocoder type (default: "HiFi-GAN") [rvc/train/process/model_blender.py:36]() |

**Sources:** [rvc/train/process/model_blender.py:32-36](), [rvc/train/process/model_blender.py:64-69]()

## Output and Storage

The blended model is saved to the `logs/` directory with comprehensive metadata:

### Output File Structure

```mermaid
graph LR
    A["Blended Model"] --> B["logs/{name}.pth"]
    B --> C["Model Weights<br/>opt['weight']"]
    B --> D["Configuration<br/>opt['config']"]
    B --> E["Metadata<br/>sr, f0, version, etc."]
    B --> F["Blend Information<br/>opt['info']"]
    
    F --> G["Blend message:<br/>'Model {path1} and {path2}<br/>are merged with alpha {ratio}'"]
```

### Return Values

The `model_blender()` function returns a tuple containing:
1. Status message describing the blend operation [rvc/train/process/model_blender.py:19]()
2. Full path to the created model file (`os.path.join("logs", f"{name}.pth")`) [rvc/train/process/model_blender.py:73]()

**Sources:** [rvc/train/process/model_blender.py:71-73]()

## Error Handling

The system includes comprehensive error handling for common failure scenarios:

| Error Type | Condition | Message |
|------------|-----------|---------|
| Sample Rate Mismatch | `sr1 != sr2` | "The sample rates of the two models are not the same." [rvc/train/process/model_blender.py:30]() |
| Architecture Mismatch | Different parameter keys | "Fail to merge the models. The model architectures are not the same." [rvc/train/process/model_blender.py:48]() |
| General Exception | Any other error | Exception details are printed and returned [rvc/train/process/model_blender.py:74-76]() |

**Sources:** [rvc/train/process/model_blender.py:27-30](), [rvc/train/process/model_blender.py:74-76]()

---

# Page: Model Export and Distribution

# Model Export and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/code_formatter.yml](.github/workflows/code_formatter.yml)
- [.github/workflows/pre_compiled.yml](.github/workflows/pre_compiled.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [rvc/train/process/extract_index.py](rvc/train/process/extract_index.py)
- [rvc/train/process/extract_model.py](rvc/train/process/extract_model.py)
- [rvc/train/process/model_information.py](rvc/train/process/model_information.py)
- [rvc/train/train.py](rvc/train/train.py)
- [rvc/train/utils.py](rvc/train/utils.py)

</details>



This document covers the process of exporting trained voice models from Applio's training pipeline and preparing them for distribution. This includes converting training checkpoints into final exportable models, generating index files for efficient inference, packaging model metadata, and the automated CI/CD pipeline for software distribution.

For information about the training process that creates these models, see [Training System](#4). For details on how exported models are loaded and used during inference, see [Model Loading and Management](#5.2).

## Export Process Overview

The model export process transforms training artifacts into distributable packages. This involves weight stripping, half-precision conversion, and feature index generation.

### Training to Export Pipeline

```mermaid
graph TB
    subgraph "Training Phase"
        TRAIN["train.py<br/>Training Loop"]
        CHECKPOINTS["Checkpoint Saving<br/>G_*.pth, D_*.pth"]
        BEST["Best Epoch Detection<br/>Overtraining Prevention"]
    end
    
    subgraph "Export Phase"
        EXTRACT["extract_model()<br/>Model Extraction"]
        INDEX["extract_index.py<br/>FAISS Index Generation"]
        METADATA["model_info.json<br/>Metadata Collection"]
    end
    
    subgraph "Distribution Package"
        PTH["ModelName.pth<br/>Final Model File"]
        IDX["ModelName.index<br/>Search Index"]
        JSON["model_info.json<br/>Model Metadata"]
    end
    
    TRAIN --> CHECKPOINTS
    CHECKPOINTS --> BEST
    BEST --> EXTRACT
    EXTRACT --> PTH
    CHECKPOINTS --> INDEX
    INDEX --> IDX
    EXTRACT --> METADATA
    METADATA --> JSON
```

Sources: [rvc/train/train.py:47-66](), [rvc/train/process/extract_model.py:27-115](), [rvc/train/process/extract_index.py:10-75]()

## Checkpoint Management During Training

During training, Applio continuously saves model checkpoints. The `save_checkpoint` function in `rvc/train/utils.py` handles the serialization of model and optimizer states.

### Checkpoint Types and Naming

| Checkpoint Type | File Pattern | Purpose |
|----------------|--------------|---------|
| Generator | `G_<step>.pth` | Generator model weights and optimizer state |
| Discriminator | `D_<step>.pth` | Discriminator model weights and optimizer state |
| Best Epoch | `<model>_<epoch>e_<step>s_best_epoch.pth` | Extracted model from best performing epoch |

### Checkpoint Saving Logic

The `save_checkpoint()` function applies key transformations to ensure backward compatibility by mapping newer PyTorch parametrization keys back to legacy formats (e.g., `.weight_v` and `.weight_g`).

```mermaid
graph LR
    subgraph "save_checkpoint()"
        MODEL["Model State Dict"]
        OPTIMIZER["Optimizer State"]
        METADATA["Training Metadata<br/>epoch, lr, iteration"]
    end
    
    subgraph "Checkpoint File"
        SAVED["checkpoint.pth<br/>{'model': state_dict,<br/>'optimizer': opt_state,<br/>'iteration': epoch,<br/>'learning_rate': lr}"]
    end
    
    MODEL --> SAVED
    OPTIMIZER --> SAVED
    METADATA --> SAVED
```

Sources: [rvc/train/utils.py:86-123](), [rvc/train/train.py:214-233]()

## Model Extraction Process

The `extract_model` function in `rvc/train/process/extract_model.py` is the primary mechanism for generating inference-ready models. It performs weight stripping and precision conversion.

### Weight Optimization and Precision
1. **Weight Filtering**: The process iterates through the state dictionary and removes all keys containing `enc_q`, as the posterior encoder is not required for inference [rvc/train/process/extract_model.py:60-64]().
2. **Half Precision**: All remaining weights are converted to half-precision (`.half()`) to reduce file size and improve inference speed on modern GPUs [rvc/train/process/extract_model.py:62]().
3. **Architecture Config**: A specific list of architecture hyperparameters (filter length, hidden channels, layers, etc.) is bundled into the `config` key of the saved dictionary [rvc/train/process/extract_model.py:65-84]().

### Metadata Embedding
The exported `.pth` file includes extensive metadata:
- **Model Identity**: `model_name`, `author`, and a unique `model_hash` generated via SHA256 [rvc/train/process/extract_model.py:93-97]().
- **Training Context**: `epoch`, `step`, `sr` (sample rate), and `vocoder` type [rvc/train/process/extract_model.py:86-100]().
- **Dataset Info**: `dataset_length` and `embedder_model` used during feature extraction [rvc/train/process/extract_model.py:95-98]().

Sources: [rvc/train/process/extract_model.py:27-116]()

## Index File Generation

Applio uses `faiss` to create a search index for feature retrieval during inference. This is handled by `rvc/train/process/extract_index.py`.

### Index Generation Pipeline

```mermaid
graph TB
    subgraph "Feature Collection"
        EXTRACT_DIR["extracted/<br/>Feature embeddings"]
        NPY_FILES[".npy files<br/>Individual embeddings"]
        CONCAT["np.concatenate()<br/>Combine all features"]
    end
    
    subgraph "Index Processing"
        SHUFFLE["Random Shuffle<br/>Improve distribution"]
        KMEANS["MiniBatchKMeans<br/>Clustering (if >200k samples)"]
        IVF_CALC["IVF Calculation<br/>n_ivf = min(16*sqrt(n), n//39)"]
    end
    
    subgraph "FAISS Index Creation"
        FACTORY["faiss.index_factory<br/>IVF{n_ivf},Flat"]
        TRAIN_IDX["index.train()<br/>Train on features"]
        ADD_BATCH["index.add()<br/>Batch addition (8192)"]
    end
    
    subgraph "Output"
        INDEX_FILE["ModelName.index<br/>FAISS index file"]
    end
    
    EXTRACT_DIR --> NPY_FILES
    NPY_FILES --> CONCAT
    CONCAT --> SHUFFLE
    SHUFFLE --> KMEANS
    KMEANS --> IVF_CALC
    IVF_CALC --> FACTORY
    FACTORY --> TRAIN_IDX
    TRAIN_IDX --> ADD_BATCH
    ADD_BATCH --> INDEX_FILE
```

If the dataset is large (over 200,000 samples), Applio uses `MiniBatchKMeans` from `sklearn` to cluster the features before training the index [rvc/train/process/extract_index.py:49-60](). The final index is saved as a `.index` file using `faiss.write_index` [rvc/train/process/extract_index.py:74]().

Sources: [rvc/train/process/extract_index.py:10-75]()

## Automated Distribution (CI/CD)

Applio utilizes GitHub Actions for automated packaging and distribution of the software itself, including pre-compiled binaries and compiled model assets.

### Hugging Face Upload Pipeline
The `pre_compiled.yml` workflow automates the creation of a Windows distribution:
1. **Compilation**: Runs `run-install.bat` and downloads prerequisites using `core.py` [ .github/workflows/pre_compiled.yml:25-26]().
2. **Packaging**: Compresses the environment and source code into a ZIP file named with the version detected from `assets/config_template.json` [.github/workflows/pre_compiled.yml:31-39]().
3. **Upload**: Uses `huggingface_hub` to upload the compiled ZIP to the `IAHispano/Applio` repository [.github/workflows/pre_compiled.yml:45-61]().

### Release and Changelog Generation
The `release.yml` workflow manages version tagging and release notes:
- **Version Detection**: Extracts the version string from `assets/config_template.json` using `jq` [.github/workflows/release.yml:22-28]().
- **AI Changelog**: Uses the Gemini API to summarize commit history into a user-friendly bulleted list [.github/workflows/release.yml:30-90]().
- **GitHub Release**: Publishes the release using `gh-release` with specific installation guidelines [.github/workflows/release.yml:114-132]().

Sources: [.github/workflows/pre_compiled.yml:1-61](), [.github/workflows/release.yml:1-135]()

## Metadata Inspection

The `model_information` function in `rvc/train/process/model_information.py` provides a technical summary of any exported model file.

| Field | Description | Source in Code |
|-------|-------------|----------------|
| `Model Name` | Name assigned during training | [rvc/train/process/model_information.py:20]() |
| `Epochs/Steps` | Training duration metrics | [rvc/train/process/model_information.py:21-22]() |
| `Vocoder` | Vocoder architecture (e.g., HiFi-GAN) | [rvc/train/process/model_information.py:26]() |
| `Embedder Model` | The feature extractor used (e.g., ContentVec) | [rvc/train/process/model_information.py:30]() |
| `Hash` | SHA256 integrity check | [rvc/train/process/model_information.py:28]() |

Sources: [rvc/train/process/model_information.py:1-47]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/i18n/i18n.py](assets/i18n/i18n.py)
- [assets/themes/Applio.py](assets/themes/Applio.py)
- [assets/themes/loadThemes.py](assets/themes/loadThemes.py)
- [assets/themes/theme_list.json](assets/themes/theme_list.json)
- [assets/version_checker.py](assets/version_checker.py)
- [tabs/plugins/plugins.py](tabs/plugins/plugins.py)
- [tabs/plugins/plugins_core.py](tabs/plugins/plugins_core.py)
- [tabs/settings/sections/model_author.py](tabs/settings/sections/model_author.py)
- [tabs/settings/sections/precision.py](tabs/settings/sections/precision.py)
- [tabs/settings/sections/themes.py](tabs/settings/sections/themes.py)
- [tabs/voice_blender/voice_blender.py](tabs/voice_blender/voice_blender.py)

</details>



## Purpose and Scope

This document covers Applio's advanced extensibility and customization features, including the plugin system, internationalization support, theme customization, and specialized settings management. These features allow users to extend Applio's functionality, adapt it to different languages, and customize the user interface appearance.

For details on extending the system, see [Plugin System](#9.1). For localization details, see [Internationalization](#9.2). For UI customization, see [Theme Customization](#9.3).

## Advanced Features Architecture

The advanced features system in Applio is built around three core extensibility mechanisms: plugins, internationalization, and themes. These systems work together to provide a flexible and customizable user experience.

```mermaid
graph TB
    subgraph "Configuration Layer"
        ConfigJSON["assets/config.json"]
    end
    
    subgraph "Plugin System"
        PluginsCore["tabs/plugins/plugins_core.py"]
        PluginsTab["tabs/plugins/plugins.py"]
        InstalledPlugins["tabs/plugins/installed/"]
        PluginDropbox["Plugin Installation Interface"]
    end
    
    subgraph "Internationalization System"
        I18nCore["assets/i18n/i18n.py"]
        I18nAuto["I18nAuto Class"]
        LanguageFiles["assets/i18n/languages/"]
        LocaleDetection["Locale Detection"]
    end
    
    subgraph "Theme System"
        ThemeLoader["assets/themes/loadThemes.py"]
        ThemeFiles["assets/themes/*.py"]
        ThemeList["assets/themes/theme_list.json"]
        ThemeSelector["tabs/settings/sections/themes.py"]
    end
    
    subgraph "Version Management"
        VersionChecker["assets/version_checker.py"]
        GithubAPI["GitHub API Integration"]
    end
    
    subgraph "Application Layer"
        WebUI["Web Interface"]
        Settings["Settings Tab"]
        RestartFunction["restart_applio()"]
    end
    
    ConfigJSON --> PluginsCore
    ConfigJSON --> I18nCore
    ConfigJSON --> ThemeLoader
    
    PluginsCore --> InstalledPlugins
    PluginsCore --> RestartFunction
    PluginDropbox --> PluginsCore
    PluginsTab --> PluginsCore
    
    I18nCore --> LanguageFiles
    I18nCore --> LocaleDetection
    I18nAuto --> I18nCore
    
    ThemeLoader --> ThemeFiles
    ThemeLoader --> ThemeList
    ThemeSelector --> ThemeLoader
    
    VersionChecker --> GithubAPI
    VersionChecker --> ConfigJSON
    
    PluginsTab --> WebUI
    I18nAuto --> WebUI
    ThemeLoader --> WebUI
    Settings --> ThemeSelector
```

**Advanced Features Architecture Overview**
*Relationship between plugin system, internationalization, theme management, and configuration*

Sources: [tabs/plugins/plugins_core.py:1-134](), [assets/i18n/i18n.py:1-52](), [assets/themes/loadThemes.py:1-115](), [assets/version_checker.py:1-57]()

## Plugin System

The plugin system allows users to extend Applio's functionality by installing custom plugins as ZIP files. Plugins can add new tabs and dependencies to the application.

### Plugin Lifecycle
The `save_plugin_dropbox` function handles the installation lifecycle [tabs/plugins/plugins_core.py:40-96](). When a user uploads a plugin, the system extracts it to the `installed/` directory, checks for a `requirements.txt` to install dependencies via `pip`, and updates the registry in `assets/config.json`.

| Component | Role | Code Reference |
|-----------|------|----------------|
| `plugins_core.py` | Installation logic & dependency management | [tabs/plugins/plugins_core.py:1-134]() |
| `plugins.py` | UI Tab generation and plugin discovery | [tabs/plugins/plugins.py:1-34]() |
| `installed/` | Storage for extracted plugin code | [tabs/plugins/plugins_core.py:16-18]() |

For detailed technical implementation, see [Plugin System](#9.1).

Sources: [tabs/plugins/plugins_core.py:40-134](), [tabs/plugins/plugins.py:29-34]()

## Internationalization (i18n)

Applio supports multi-language localization through the `I18nAuto` class, which manages translation lookups from JSON files located in `assets/i18n/languages/`.

```mermaid
graph LR
    subgraph "Detection Logic"
        C["config.json"] -->|lang.override| O{Override?}
        O -->|False| D["getdefaultlocale()"]
        O -->|True| S["lang.selected_lang"]
    end
    
    subgraph "Translation Mapping"
        D --> M["I18nAuto.language_map"]
        S --> M
        M -->|key lookup| R["Translated String"]
    end
    
    subgraph "Code Entities"
        I18nClass["class I18nAuto"]
        LoadMethod["_load_language_list()"]
    end
```

**Internationalization Data Flow**
*How system locales or manual overrides lead to localized UI strings*

The system defaults to `en_US` if a matching language file is not found [assets/i18n/i18n.py:30](). It uses a callable pattern `i18n("key")` for convenient translation throughout the UI [assets/i18n/i18n.py:51-52]().

For the full list of supported languages and file structure, see [Internationalization](#9.2).

Sources: [assets/i18n/i18n.py:10-52]()

## Theme Customization

The theme system allows users to change the look and feel of the Gradio interface. It supports both local Python theme classes (like the default `Applio` class) and remote themes from the Gradio theme gallery.

### Theme Management Functions
The `loadThemes.py` module handles the logic for theme discovery and selection:
- `get_theme_list()`: Combines local `.py` files in the themes folder with external IDs from `theme_list.json` [assets/themes/loadThemes.py:34-51]().
- `select_theme(name)`: Updates `assets/config.json` with the chosen theme's class and file path [assets/themes/loadThemes.py:54-79]().
- `load_theme()`: Dynamically imports the selected theme module at startup [assets/themes/loadThemes.py:81-102]().

For instructions on creating custom themes, see [Theme Customization](#9.3).

Sources: [assets/themes/loadThemes.py:1-115](), [assets/themes/Applio.py:11-42](), [tabs/settings/sections/themes.py:14-30]()

## Specialized Settings

Applio provides granular control over several advanced system parameters through the Settings tab:

### Precision Settings
Users can toggle between `fp32`, `fp16`, and `bf16` precision for training and inference [tabs/settings/sections/precision.py:41-47](). These values are persisted in `assets/config.json` via the `set_precision` function [tabs/settings/sections/precision.py:14-28]().

### Model Metadata
The system allows users to set a default `model_author` which is embedded into the metadata of exported models [tabs/settings/sections/model_author.py:14-28]().

### Version Checker
Applio includes an automated version comparison tool [assets/version_checker.py:38-57](). It fetches the latest release tag from the GitHub API and compares it against the local `version` defined in `assets/config.json` [assets/version_checker.py:12-35]().

Sources: [tabs/settings/sections/precision.py:14-60](), [tabs/settings/sections/model_author.py:14-60](), [assets/version_checker.py:1-57]()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tabs/plugins/plugins.py](tabs/plugins/plugins.py)
- [tabs/plugins/plugins_core.py](tabs/plugins/plugins_core.py)
- [tabs/settings/sections/model_author.py](tabs/settings/sections/model_author.py)
- [tabs/settings/sections/precision.py](tabs/settings/sections/precision.py)

</details>



The Plugin System provides extensibility to Applio by allowing users to install and manage third-party plugins that add new functionality to the application. This system handles plugin installation, dependency management, configuration tracking, and dynamic loading of plugin interfaces into the main Gradio web UI.

For information about UI customization through themes, see 9.3 Theme Customization. For details about the main user interface structure, see 7.1 Gradio Web Interface.

## Plugin Architecture Overview

The plugin system consists of three main components: installation management, configuration tracking, and dynamic UI integration. Plugins are stored in the `tabs/plugins/installed` directory [tabs/plugins/plugins_core.py:16-18]() and are automatically loaded into the web interface as separate tabs [tabs/plugins/plugins.py:29-34]().

### Natural Language to Code Entity Bridge: Plugin Core

| System Concept | Code Entity | File Reference |
| :--- | :--- | :--- |
| **Plugin Directory** | `plugins_path` | [tabs/plugins/plugins_core.py:16]() |
| **Registry File** | `json_file_path` | [tabs/plugins/plugins_core.py:19]() |
| **Install Handler** | `save_plugin_dropbox()` | [tabs/plugins/plugins_core.py:40]() |
| **Auto-Scanner** | `check_new_folders()` | [tabs/plugins/plugins_core.py:99]() |
| **Tab Generator** | `plugins_tab()` | [tabs/plugins/plugins.py:16]() |

```mermaid
graph TB
    subgraph "Plugin Management"
        PluginsCore["plugins_core.py<br/>Installation & Management"]
        PluginsUI["plugins.py<br/>UI Integration"]
        ConfigJSON["assets/config.json<br/>Plugin Registry"]
    end
    
    subgraph "Plugin Storage"
        InstalledDir["tabs/plugins/installed/<br/>Plugin Directories"]
        PluginZip["*.zip<br/>Plugin Packages"]
    end
    
    subgraph "Individual Plugin Structure"
        PluginPy["plugin.py<br/>Main Plugin File"]
        RequirementsTxt["requirements.txt<br/>Dependencies"]
        PluginAssets["Plugin Assets<br/>Additional Files"]
    end
    
    subgraph "Main Application"
        GradioApp["Gradio Web Interface"]
        TabSystem["gr.TabItem System"]
        RestartSystem["restart_applio()"]
    end
    
    PluginZip --> PluginsCore
    PluginsCore --> InstalledDir
    PluginsCore --> ConfigJSON
    PluginsCore --> RestartSystem
    
    InstalledDir --> PluginPy
    InstalledDir --> RequirementsTxt
    InstalledDir --> PluginAssets
    
    PluginsUI --> InstalledDir
    PluginsUI --> GradioApp
    PluginPy --> TabSystem
    TabSystem --> GradioApp
    
    ConfigJSON --> PluginsUI
```
Sources: [tabs/plugins/plugins_core.py:1-134](), [tabs/plugins/plugins.py:1-34]()

## Plugin Installation Process

The installation process handles zip file extraction, dependency installation, configuration updates, and application restart. The `save_plugin_dropbox` function orchestrates the entire installation workflow [tabs/plugins/plugins_core.py:40-96]().

### Workflow Sequence

1. **Validation**: The system checks if the uploaded file has a `.zip` extension [tabs/plugins/plugins_core.py:41-44]().
2. **Extraction**: Files are extracted to the `tabs/plugins/installed` directory, and the zip file is deleted [tabs/plugins/plugins_core.py:54-59]().
3. **Dependency Check**: If a `requirements.txt` exists, a subprocess runs `pip install` [tabs/plugins/plugins_core.py:61-85]().
4. **Registration**: The folder name is added to the `plugins` list in `assets/config.json` [tabs/plugins/plugins_core.py:87]().
5. **Lifecycle**: The application triggers `restart_applio()` to mount the new module [tabs/plugins/plugins_core.py:95]().

```mermaid
sequenceDiagram
    participant User
    participant "plugins.py"
    participant "save_plugin_dropbox()"
    participant "FileSystem"
    participant "pip subprocess"
    participant "config.json"
    participant "restart_applio()"
    
    User->>+"plugins.py": Drop plugin.zip file
    "plugins.py"->>+"save_plugin_dropbox()": Process uploaded file
    
    "save_plugin_dropbox()"->>+"save_plugin_dropbox()": Validate .zip extension
    "save_plugin_dropbox()"->>FileSystem: Extract to tabs/plugins/installed/
    "save_plugin_dropbox()"->>FileSystem: Remove original .zip file
    
    alt requirements.txt exists
        "save_plugin_dropbox()"->>+"pip subprocess": Install dependencies
        "pip subprocess"-->>-"save_plugin_dropbox()": Installation complete
    else no requirements.txt
        "save_plugin_dropbox()"->>>"save_plugin_dropbox()": Skip dependency installation
    end
    
    "save_plugin_dropbox()"->>+"config.json": Update plugins list
    "config.json"-->>-"save_plugin_dropbox()": Configuration saved
    
    "save_plugin_dropbox()"->>+"restart_applio()": Restart application
    restart_applio()-->>User: Application restarted with plugin
    
    "save_plugin_dropbox()"-->>-"plugins.py": Installation complete
    "plugins.py"-->>-User: Plugin installed successfully
```
Sources: [tabs/plugins/plugins_core.py:40-96](), [tabs/plugins/plugins.py:23-27]()

## Plugin Development Structure

Each plugin must follow a specific directory structure and implement required functions. The plugin system expects a `plugin.py` file with an `applio_plugin()` function that defines the Gradio interface [tabs/plugins/plugins.py:29-34]().

### Required Plugin Structure
```text
plugin_name/
├── plugin.py              # Main plugin file with applio_plugin()
├── requirements.txt       # Optional dependencies
└── [additional files]     # Plugin-specific assets
```

### Plugin Implementation Requirements
The system dynamically imports the plugin using the path `tabs.plugins.installed.{plugin}.plugin` [tabs/plugins/plugins.py:30-31](). It then calls `plugin_import.applio_plugin()` [tabs/plugins/plugins.py:34]() inside a `gr.TabItem` context.

Sources: [tabs/plugins/plugins.py:29-34]()

## Plugin Configuration Management

The system tracks installed plugins through the `assets/config.json` file [tabs/plugins/plugins_core.py:19]().

### Configuration Functions

| Function | Purpose |
| :--- | :--- |
| `get_existing_folders()` | Reads the `plugins` key from `config.json` [tabs/plugins/plugins_core.py:23-29](). |
| `save_existing_folders()` | Updates the `plugins` key in `config.json` while preserving other settings [tabs/plugins/plugins_core.py:32-37](). |
| `check_new_folders()` | Scans the disk for subfolders not currently in the JSON registry and installs their requirements [tabs/plugins/plugins_core.py:99-134](). |

`check_new_folders()` is executed every time `tabs/plugins/plugins.py` is initialized [tabs/plugins/plugins.py:13](), ensuring manually moved folders are registered.

Sources: [tabs/plugins/plugins_core.py:23-37](), [tabs/plugins/plugins_core.py:99-134](), [tabs/plugins/plugins.py:13]()

## Dependency Management

The system automatically handles Python package dependencies through `pip` subprocess execution. 

### Implementation Logic: pip Subprocess
The system checks for `requirements.txt` in each plugin directory and installs packages using platform-appropriate Python executable paths:
- **Windows (`nt`)**: Uses `os.path.join("env", "python.exe")` [tabs/plugins/plugins_core.py:65]().
- **Unix/Linux**: Uses the `python` command [tabs/plugins/plugins_core.py:76]().

```mermaid
graph LR
    subgraph "OS Detection logic"
        OS_NT["os.name == 'nt'"]
        OS_OTHER["Unix/Other"]
    end
    
    subgraph "Code Execution"
        WIN_PIP["subprocess.run: env/python.exe -m pip install"]
        UNIX_PIP["subprocess.run: python -m pip install"]
    end
    
    OS_NT --> WIN_PIP
    OS_OTHER --> UNIX_PIP
    
    WIN_PIP --> REQ["requirements.txt"]
    UNIX_PIP --> REQ
```
Sources: [tabs/plugins/plugins_core.py:61-85](), [tabs/plugins/plugins_core.py:108-132]()

## Integration with UI System

The plugin system integrates seamlessly with Applio's Gradio-based UI through the tab system. 

### UI Integration Components
- **Plugin Installer**: Located under a `gr.TabItem` named "Plugin Installer", utilizing `gr.File` with type `"filepath"` for uploads [tabs/plugins/plugins.py:17-21]().
- **Dynamic Tabs**: For each directory in `installed/`, it creates a `gr.TabItem(plugin)` and executes the plugin's UI code [tabs/plugins/plugins.py:29-34]().
- **Internationalization**: Labels are wrapped in `i18n()` calls using the `I18nAuto` class [tabs/plugins/plugins.py:8, 17, 19]().

Sources: [tabs/plugins/plugins.py:1-34](), [tabs/plugins/plugins_core.py:7-9]()

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/i18n/i18n.py](assets/i18n/i18n.py)
- [assets/i18n/languages/en_US.json](assets/i18n/languages/en_US.json)
- [assets/i18n/languages/es_ES.json](assets/i18n/languages/es_ES.json)
- [assets/i18n/scan.py](assets/i18n/scan.py)
- [assets/themes/loadThemes.py](assets/themes/loadThemes.py)
- [assets/version_checker.py](assets/version_checker.py)
- [tabs/extra/sections/analyzer.py](tabs/extra/sections/analyzer.py)
- [tabs/extra/sections/f0_extractor.py](tabs/extra/sections/f0_extractor.py)
- [tabs/extra/sections/processing.py](tabs/extra/sections/processing.py)
- [tabs/report/report.py](tabs/report/report.py)
- [tabs/settings/sections/themes.py](tabs/settings/sections/themes.py)

</details>



## Purpose and Scope

This document covers Applio's internationalization (i18n) system that provides multi-language support across the entire application interface. The system enables dynamic language switching, automatic locale detection, and centralized translation management through JSON-based language files.

For information about theme customization and UI appearance, see [Theme Customization](#9.3). For plugin system integration, see [Plugin System](#9.1).

## Architecture Overview

Applio's internationalization system is built around the `I18nAuto` class which provides automatic language detection, translation loading, and runtime text localization. The system integrates with Applio's configuration management to allow persistent language selection with override capabilities.

### Core I18n System Architecture

```mermaid
graph TB
    subgraph "Configuration Layer"
        ConfigJSON["assets/config.json"]
        LangConfig["lang.selected_lang"]
        OverrideFlag["lang.override"]
    end
    
    subgraph "I18n Core"
        I18nAuto["I18nAuto"]
        LanguageMap["language_map"]
        LocaleDetect["getdefaultlocale()"]
    end
    
    subgraph "Language Files"
        LangPath["assets/i18n/languages/"]
        EnUS["en_US.json"]
        EsES["es_ES.json"] 
        OtherLangs["...50+ language files"]
    end
    
    subgraph "Application Components"
        ReportTab["tabs/report/report.py"]
        SettingsTab["tabs/settings/sections/themes.py"]
        ExtraTabs["tabs/extra/sections/*.py"]
    end
    
    ConfigJSON --> I18nAuto
    LangConfig --> I18nAuto
    OverrideFlag --> I18nAuto
    LocaleDetect --> I18nAuto
    
    I18nAuto --> LanguageMap
    LangPath --> I18nAuto
    EnUS --> LanguageMap
    EsES --> LanguageMap
    OtherLangs --> LanguageMap
    
    I18nAuto --> ReportTab
    I18nAuto --> SettingsTab
    I18nAuto --> ExtraTabs
```

Sources: [assets/i18n/i18n.py:10-52](), [tabs/report/report.py:8-13](), [tabs/settings/sections/themes.py:5-11]()

### Language Selection Flow

```mermaid
flowchart TD
    Start["Application Startup"]
    LoadConfig["Load assets/config.json"]
    CheckOverride["Check lang.override flag"]
    UseSelected["Use lang.selected_lang"]
    DetectLocale["getdefaultlocale()"]
    ExtractPrefix["Extract 2-char prefix"]
    ScanAvailable["Scan available language files"]
    FindMatch["Find matching language"]
    SetDefault["Set default: en_US"]
    LoadLangMap["Load language_map from JSON"]
    Ready["I18n Ready"]
    
    Start --> LoadConfig
    LoadConfig --> CheckOverride
    CheckOverride -->|override=true| UseSelected
    CheckOverride -->|override=false| DetectLocale
    DetectLocale --> ExtractPrefix
    ExtractPrefix --> ScanAvailable
    ScanAvailable --> FindMatch
    FindMatch -->|match found| LoadLangMap
    FindMatch -->|no match| SetDefault
    SetDefault --> LoadLangMap
    UseSelected --> LoadLangMap
    LoadLangMap --> Ready
```

Sources: [assets/i18n/i18n.py:13-31](), [assets/i18n/i18n.py:44-49]()

## Language Configuration System

The i18n system integrates with Applio's central configuration file to manage language preferences and override behavior.

### Configuration Structure

The language configuration is accessed in `assets/config.json` with the following structure:

```json
{
  "lang": {
    "override": boolean,
    "selected_lang": "language_code"
  }
}
```

When `override` is `false`, the system uses `getdefaultlocale()` to determine the system language. When `true`, it uses the `selected_lang` value specified in the configuration.

Sources: [assets/i18n/i18n.py:14-25]()

### I18nAuto Class Implementation

The `I18nAuto` class handles the lifecycle of translation data:

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `__init__(language=None)` | Loads config, detects locale, and initializes language map | `None` |
| `_load_language_list()` | Reads the specific `.json` file for the current language | `dict` |
| `_get_available_languages()` | Scans the language directory using `Path.glob("*.json")` | `list` |
| `_language_exists(language)` | Validates if a translation file exists for a given code | `bool` |
| `__call__(key)` | The primary translation interface; returns value for key | `str` |

Sources: [assets/i18n/i18n.py:10-52]()

## Translation Loading Process

### File System Integration

```mermaid
graph TB
    subgraph "Language Detection"
        LANGUAGE_PATH["I18nAuto.LANGUAGE_PATH"]
        PathGlob["Path(...).glob('*.json')"]
        FileList["Available language files"]
    end
    
    subgraph "Language Loading"
        SelectedLang["Selected language code"]
        FilePath["Path/language_code.json"]
        FileRead["open(file_path, 'r', encoding='utf-8')"]
        JSONLoad["json.load(file)"]
        LanguageMap["self.language_map"]
    end
    
    subgraph "Error Handling"
        FileNotFound["FileNotFoundError"]
        ErrorMsg["Failed to load language file"]
    end
    
    LANGUAGE_PATH --> PathGlob
    PathGlob --> FileList
    FileList --> SelectedLang
    SelectedLang --> FilePath
    FilePath --> FileRead
    FileRead --> JSONLoad
    FileRead --> FileNotFound
    JSONLoad --> LanguageMap
    FileNotFound --> ErrorMsg
```

Sources: [assets/i18n/i18n.py:34-46](), [assets/i18n/i18n.py:48-50]()

## Language File Structure

### JSON Format Specification

Each language file (e.g., `en_US.json`, `es_ES.json`) maps an English source string (key) to its translated counterpart (value).

Example from `es_ES.json`:
```json
{
    "## Voice Blender": "## Mezclador de Voz",
    "Advanced Settings": "Ajustes Avanzados",
    "Apply reverb to the audio.": "Aplica reverb al audio."
}
```

Sources: [assets/i18n/languages/en_US.json:1-34](), [assets/i18n/languages/es_ES.json:1-34]()

### Supported Languages

Applio includes over 50 language files in `assets/i18n/languages/`. Examples include:

- `en_US.json`: English (United States) - The source reference.
- `es_ES.json`: Spanish (Spain).
- Many others (e.g., `ko_KO`, `ja_JA`, `tr_TR`, `de_DE`).

Sources: [assets/i18n/languages/]()

## I18n Scan Tool

Applio includes a maintenance script `assets/i18n/scan.py` to synchronize translation files with the source code.

| Function | Role |
|----------|------|
| `extract_i18n_strings(node)` | Recursively traverses the AST (Abstract Syntax Tree) to find calls to the `i18n()` function. |
| `process_file(file_path)` | Parses a `.py` file into an AST and extracts string literals passed to `i18n`. |
| **Logic** | Compares extracted keys from code (`code_keys`) against keys in `en_US.json` (`standard_keys`). |

This tool identifies:
- **Unused keys**: Keys in the JSON but not found in the code.
- **Missing keys**: Keys used in the code but not present in the JSON.

Sources: [assets/i18n/scan.py:7-33](), [assets/i18n/scan.py:51-67]()

## Usage Patterns

### Basic Translation Usage

Developers use the `I18nAuto` instance (typically named `i18n`) as a callable to wrap UI text.

```python
from assets.i18n.i18n import I18nAuto
i18n = I18nAuto()

# In Gradio components
gr.Textbox(label=i18n("Path to Model"))
```

Sources: [tabs/extra/sections/processing.py:9-16](), [tabs/report/report.py:39-42]()

### Component Integration Pattern  

```mermaid
graph LR
    subgraph "Code Entity Space"
        I18nAuto_Class["class I18nAuto"]
        Call_Method["def __call__(self, key)"]
        Scan_Script["scan.py"]
    end
    
    subgraph "Natural Language Space"
        Key_String["'Path to Model'"]
        Translation["'Ruta al Modelo'"]
        JSON_File["es_ES.json"]
    end
    
    Key_String --> Call_Method
    Call_Method -- "lookup" --> JSON_File
    JSON_File -- "match" --> Translation
    Scan_Script -- "verifies" --> Key_String
    Scan_Script -- "updates" --> JSON_File
```

Sources: [assets/i18n/i18n.py:51-52](), [assets/i18n/scan.py:69-74]()

## Adding New Languages

To add a new language to Applio:

1.  **Create File**: Place a new `.json` file in `assets/i18n/languages/` (e.g., `fr_FR.json`).
2.  **Populate Keys**: Use the keys from `en_US.json` and provide localized values.
3.  **Auto-Detection**: The `_get_available_languages` method will automatically detect the new file via `Path.glob`.
4.  **Activation**: Users can select the language in the Settings tab, or the system will auto-select it if the system locale matches the file prefix.

Sources: [assets/i18n/i18n.py:44-46](), [assets/i18n/i18n.py:23-30]()

---

# Page: Theme Customization

# Theme Customization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/i18n/i18n.py](assets/i18n/i18n.py)
- [assets/themes/Applio.py](assets/themes/Applio.py)
- [assets/themes/loadThemes.py](assets/themes/loadThemes.py)
- [assets/themes/theme_list.json](assets/themes/theme_list.json)
- [assets/version_checker.py](assets/version_checker.py)
- [tabs/settings/sections/filter.py](tabs/settings/sections/filter.py)
- [tabs/settings/sections/realtime_audio.py](tabs/settings/sections/realtime_audio.py)
- [tabs/settings/sections/themes.py](tabs/settings/sections/themes.py)
- [tabs/settings/settings.py](tabs/settings/settings.py)
- [tabs/voice_blender/voice_blender.py](tabs/voice_blender/voice_blender.py)

</details>



## Purpose and Scope

This document covers theme customization in Applio, explaining how to select, create, and manage custom themes for the user interface. Theme customization allows users to modify the visual appearance of Applio's Gradio-based interface through both built-in themes and custom theme development.

The system is centered around `loadThemes.py`, which manages the discovery, selection, and instantiation of themes by interacting with the global `config.json` file.

## Architecture Overview

The Theme System in Applio follows a flexible architecture that allows for both built-in and external themes. The system is designed to work with Gradio's theming capabilities while providing an abstraction layer for easier management.

### Theme Logic Data Flow
```mermaid
graph TD
    User["User"] --> ThemeUI["tabs/settings/sections/themes.py: theme_tab()"]
    ThemeUI --> ThemeLoader["assets/themes/loadThemes.py"]
    
    subgraph "Storage and Discovery"
        ThemeLoader --> ConfigFile[("assets/config.json")]
        ThemeLoader --> ThemeFiles["assets/themes/*.py (Local Themes)"]
        ThemeLoader --> ThemeRegistry["assets/themes/theme_list.json (URL Themes)"]
        
        ConfigFile -- "stores selected\ntheme/class" --> ThemeLoader
        ThemeFiles -- "scanned by get_class()" --> ThemeLoader
        ThemeRegistry -- "provides online\nIDs" --> ThemeLoader
    end
    
    ThemeLoader --> GradioUI["gr.Blocks(theme=load_theme())"]
```
Sources: [assets/themes/loadThemes.py:7-13](), [tabs/settings/sections/themes.py:14-30]()

## Theme Storage and Management

Themes in Applio are managed through three primary data sources:

1.  **Local Theme Files**: Python files located in `assets/themes/`. These files define custom classes inheriting from `gr.themes.Base` or its derivatives [assets/themes/loadThemes.py:36-41]().
2.  **Theme Registry (`theme_list.json`)**: A JSON array of objects containing `id` fields. These represent themes hosted on the Gradio theme gallery (e.g., `"gradio/seafoam"`) [assets/themes/theme_list.json:1-81]().
3.  **Configuration Storage**: The application state is persisted in `assets/config.json` under the `theme` key, storing both the filename and the class name [assets/themes/loadThemes.py:84-86]().

### The Default Applio Theme
Applio provides a flagship custom theme defined in `assets/themes/Applio.py`. This class extends `gradio.themes.base.Base` and overrides a comprehensive list of CSS variables to achieve the Applio aesthetic [assets/themes/Applio.py:11-107]().

Key attributes defined in `Applio(Base)`:
*   **Primary/Neutral Hues**: Uses `colors.neutral` [assets/themes/Applio.py:15-17]().
*   **Typography**: Uses "Syne" and "Nunito Sans" via `fonts.GoogleFont` [assets/themes/Applio.py:21-30]().
*   **Color Palette**: Hardcoded hex values for `secondary` shades (50-950) and specific UI elements like `background_fill_primary` (#110F0F) [assets/themes/Applio.py:43-60]().

Sources: [assets/themes/Applio.py:11-107](), [assets/themes/loadThemes.py:34-51]()

## Theme Selection and Loading Process

### Selection Lifecycle
When a user interacts with the `themes_select` dropdown in the settings tab, the following sequence occurs:

1.  **Discovery**: `get_theme_list()` combines filenames from the `assets/themes/` folder with IDs from `theme_list.json` [assets/themes/loadThemes.py:34-51]().
2.  **Validation**: `select_theme(name)` checks if a corresponding `.py` file exists.
    *   If it exists, `get_class(filename)` parses the file to find the class definition [assets/themes/loadThemes.py:24-31]().
    *   If it does not exist, it treats the name as a Gradio Hub ID [assets/themes/loadThemes.py:61-63]().
3.  **Persistence**: The selection is written to `assets/config.json` [assets/themes/loadThemes.py:73-74]().
4.  **Notification**: A `gr.Info` message alerts the user that a restart is required [assets/themes/loadThemes.py:78]().

### Loading at Runtime
During application startup (typically in `app.py`), `load_theme()` is called:

```mermaid
sequenceDiagram
    participant App as App Startup
    participant Loader as loadThemes.load_theme()
    participant Config as config.json
    participant Mod as Dynamic Module

    App->>Loader: Call load_theme()
    Loader->>Config: Read theme.file & theme.class
    alt Local Theme (.py)
        Loader->>Mod: importlib.import_module(selected_file)
        Loader->>Mod: getattr(module, class_name)
        Mod-->>Loader: Return Class Instance
    else External Theme (Gradio Hub)
        Loader-->>App: Return class_name string
    end
    Loader-->>App: Apply to gr.Blocks(theme=...)
```
Sources: [assets/themes/loadThemes.py:81-101]()

## Code Implementation Details

### Key Functions in `loadThemes.py`

| Function | Description |
| :--- | :--- |
| `get_class(filename)` | Uses string splitting to find the name of the first `class` defined in a Python file [assets/themes/loadThemes.py:24-31](). |
| `get_theme_list()` | Merges local `.py` file stems with remote IDs from `theme_list.json` [assets/themes/loadThemes.py:34-51](). |
| `select_theme(name)` | Updates `config.json` with the chosen theme's file and class [assets/themes/loadThemes.py:54-79](). |
| `load_theme()` | Instantiates the theme class via `importlib` for local files or returns the string for remote themes [assets/themes/loadThemes.py:81-101](). |
| `read_current_theme()` | Returns the active theme name, defaulting to `ParityError/Interstellar` if loading fails [assets/themes/loadThemes.py:104-115](). |

### UI Integration
The theme selection interface is defined in `tabs/settings/sections/themes.py`. It uses a `gr.Dropdown` that triggers `loadThemes.select_theme` on the `change` event [tabs/settings/sections/themes.py:17-30]().

Sources: [assets/themes/loadThemes.py:24-115](), [tabs/settings/sections/themes.py:14-30]()

## Fallback Mechanism
The system includes a robust fallback. If `config.json` is missing or the theme class cannot be found, `read_current_theme()` and `load_theme()` default to the `"ParityError/Interstellar"` theme to ensure the UI remains functional [assets/themes/loadThemes.py:111-115]().

## Creating Custom Themes

### Basic Theme Structure
To create a custom theme for Applio:
1.  Create a Python file (e.g., `MyTheme.py`) in `assets/themes/`.
2.  Define a class that inherits from `gradio.themes.Base`.
3.  Implement the `__init__` method to set hues and sizes.

```python
import gradio as gr
from gradio.themes.base import Base

class MyTheme(Base):
    def __init__(self):
        super().__init__(
            primary_hue="blue",
            neutral_hue="slate",
        )
```

The `get_class` function will automatically detect `MyTheme` by searching for the `class ` string in the file [assets/themes/loadThemes.py:27-30]().

Sources: [assets/themes/Applio.py:11-41](), [assets/themes/loadThemes.py:24-31]()

---

# Page: Development & Deployment

# Development & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/code_formatter.yml](.github/workflows/code_formatter.yml)
- [.github/workflows/pre_compiled.yml](.github/workflows/pre_compiled.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [README.md](README.md)
- [docker-compose.yaml](docker-compose.yaml)
- [run-applio.sh](run-applio.sh)
- [run-tensorboard.sh](run-tensorboard.sh)

</details>



This document covers the development workflow, build processes, and deployment strategies for Applio. It provides technical details for developers contributing to the project, understanding the automated release pipeline, and managing deployments across different environments.

For information about local installation and setup, see [Local Installation](#2.1). For Docker-specific deployment details, see [Docker Deployment](#2.3). For configuration management, see [Configuration Management](#2.4).

## CI/CD Pipeline Architecture

The Applio project uses GitHub Actions for continuous integration, automated formatting, and releases. The primary workflow is triggered by commits to the main branch and handles version detection, AI-powered changelog generation, and multi-platform distribution.

### Release Workflow Process

```mermaid
flowchart TD
    subgraph "Trigger Events"
        PUSH["Push to main/master"]
        PATH_TRIG["assets/config_template.json modification"]
    end
    
    subgraph "Version Detection"
        CHECKOUT["actions/checkout@v4"]
        VERSION_CHECK["salsify/action-detect-and-tag-new-version@v2.0.3"]
        CONFIG_READ["cat ./assets/config_template.json | jq -r '.version'"]
    end
    
    subgraph "Changelog Generation"
        COMMIT_HISTORY["GitHub API compare fetch"]
        GEMINI_API["Gemini 3.6-flash API summarization"]
        CHANGELOG_CREATE["summarized_changelog.txt creation"]
    end
    
    subgraph "Release Publication"
        NODE_SETUP["actions/setup-node@v4"]
        GH_RELEASE["npx gh-release"]
        PACKAGE_JSON["package.json generation"]
    end
    
    subgraph "Pre-Compiled Worker"
        DISPATCH["workflow_dispatch trigger"]
        WIN_BUILD["Windows Runner compilation"]
        HF_UPLOAD["HuggingFace Hub upload"]
    end
    
    PUSH --> PATH_TRIG
    PATH_TRIG --> CHECKOUT
    CHECKOUT --> VERSION_CHECK
    VERSION_CHECK --> CONFIG_READ
    CONFIG_READ --> COMMIT_HISTORY
    COMMIT_HISTORY --> GEMINI_API
    GEMINI_API --> CHANGELOG_CREATE
    CHANGELOG_CREATE --> NODE_SETUP
    NODE_SETUP --> PACKAGE_JSON
    PACKAGE_JSON --> GH_RELEASE
    GH_RELEASE -.-> DISPATCH
    DISPATCH --> WIN_BUILD
    WIN_BUILD --> HF_UPLOAD
```

Sources: [.github/workflows/release.yml:1-11](), [.github/workflows/release.yml:22-29](), [.github/workflows/pre_compiled.yml:1-8]()

### Version Management System

The version management system uses `assets/config_template.json` as the single source of truth for version information during the release cycle.

```mermaid
graph LR
    subgraph "Version Source"
        TEMPLATE["assets/config_template.json"]
        VERSION_FIELD["version: '3.2.9'"]
    end
    
    subgraph "Detection Process"
        JQ_COMMAND["jq -r '.version'"]
        VERSION_CHECK_ACTION["salsify/action-detect-and-tag-new-version"]
        TAG_TEMPLATE["tag-template: '{VERSION}'"]
    end
    
    subgraph "Release Artifacts"
        GIT_TAG["Git Tag (vX.X.X)"]
        GITHUB_RELEASE["GitHub Release"]
        HUGGINGFACE_ZIP["HF Compiled/Windows/ApplioVX.zip"]
    end
    
    TEMPLATE --> VERSION_FIELD
    VERSION_FIELD --> JQ_COMMAND
    JQ_COMMAND --> VERSION_CHECK_ACTION
    VERSION_CHECK_ACTION --> TAG_TEMPLATE
    TAG_TEMPLATE --> GIT_TAG
    GIT_TAG --> GITHUB_RELEASE
    GITHUB_RELEASE --> HUGGINGFACE_ZIP
```

Sources: [.github/workflows/release.yml:27-28](), [.github/workflows/pre_compiled.yml:31-35]()

## Build and Release Process

### Automated Release Pipeline

The release process is automated and consists of several key stages:

| Stage | Component | Function |
|-------|-----------|----------|
| **Version Detection** | `salsify/action-detect-and-tag-new-version` | Compares `config_template.json` version with existing tags. |
| **Changelog Generation** | Gemini AI (`gemini-3.6-flash`) | Analyzes commit history and file diffs to create a user-facing summary. |
| **Release Creation** | `gh-release` npm package | Publishes the GitHub release with the AI-generated changelog. |
| **Windows Compilation** | `pre_compiled.yml` | Builds a standalone Windows environment and uploads to Hugging Face. |

The pipeline uses several external dependencies:
- **Gemini API**: AI-powered changelog summarization using the `gemini-3.6-flash` model [.github/workflows/release.yml:66]().
- **Custom gh-release**: Modified version from `https://github.com/IAHispano/gh-release.git` [.github/workflows/release.yml:101]().
- **Hugging Face Hub**: Storage for pre-compiled Windows binaries [.github/workflows/pre_compiled.yml:47-60]().

Sources: [.github/workflows/release.yml:30-90](), [.github/workflows/pre_compiled.yml:11-61]()

### Changelog Generation Process

The changelog generation uses an AI-powered approach to summarize commit history while filtering noise like formatting or CI updates:

```mermaid
sequenceDiagram
    participant Pipeline as "Release Pipeline"
    participant GitHub as "GitHub API"
    participant Gemini as "Gemini AI"
    participant Release as "GitHub Release"
    
    Pipeline->>GitHub: Fetch commits/files since PREV_TAG
    GitHub-->>Pipeline: Raw commit & file status data
    Pipeline->>Gemini: Send history + System Instructions
    Note over Gemini: Group by impact, ignore noise,<br/>No file names, No 'volume envelope'
    Gemini-->>Pipeline: Summarized bullet points
    Pipeline->>Release: Create release with summary
```

Sources: [.github/workflows/release.yml:30-82]()

## Distribution Architecture

### Multi-Platform Distribution Strategy

Applio employs a distribution strategy targeting local, containerized, and cloud environments:

```mermaid
graph TB
    subgraph "Source Control"
        MAIN_REPO["IAHispano/Applio<br/>GitHub Repository"]
        TEMPLATE_VER["config_template.json<br/>Version: 3.2.9"]
    end
    
    subgraph "Release Channels"
        GITHUB_RELEASES["GitHub Releases<br/>Source Code + Tags"]
        HUGGINGFACE_HUB["HuggingFace Hub<br/>Compiled Windows ZIP"]
    end
    
    subgraph "Deployment Methods"
        WIN_INSTALL["run-install.bat<br/>Local Windows"]
        UNIX_INSTALL["run-install.sh<br/>Linux/macOS"]
        DOCKER_ENV["Dockerfile<br/>Containerized"]
        CLOUD_ENV["Applio.ipynb<br/>Colab/Kaggle"]
    end
    
    MAIN_REPO --> TEMPLATE_VER
    TEMPLATE_VER --> GITHUB_RELEASES
    GITHUB_RELEASES --> HUGGINGFACE_HUB
    
    HUGGINGFACE_HUB --> WIN_INSTALL
    GITHUB_RELEASES --> UNIX_INSTALL
    GITHUB_RELEASES --> DOCKER_ENV
    GITHUB_RELEASES --> CLOUD_ENV
```

Sources: [Dockerfile:1-35](), [README.md:26-32](), [README.md:60-75]()

### Release Artifacts

| Artifact Type | Location | Target Environment |
|---------------|----------|-------------------|
| **Source Release** | GitHub Releases | Developers, Linux/macOS source builds. |
| **Compiled Windows** | `HuggingFace/Compiled/Windows/ApplioV{version}.zip` | Windows users (standalone environment). |
| **Docker Image** | Built from `Dockerfile` | Containerized environments (NVIDIA GPU support). |
| **Cloud Notebooks** | `assets/Applio.ipynb` | Google Colab, Kaggle. |

The pre-compiled Windows worker removes unnecessary files like `.git`, `.github`, and shell scripts before compression to reduce size [.github/workflows/pre_compiled.yml:27-30]().

Sources: [.github/workflows/pre_compiled.yml:36-61](), [Dockerfile:28-35](), [README.md:30-32]()

## Contributing Workflow

### Code Formatting Standards

Applio enforces strict code formatting using `autoflake` and `black`. The `code_formatter.yml` workflow automatically applies these standards to pull requests and commits to `main`.

- **autoflake**: Removes unused imports and variables [.github/workflows/code_formatter.yml:33-34]().
- **black**: Enforces a consistent code style across the entire repository [.github/workflows/code_formatter.yml:36-37]().

Sources: [.github/workflows/code_formatter.yml:1-57]()

### Build Scripts

The repository includes several scripts to simplify development and installation:

- **`run-install.bat` / `run-install.sh`**: Sets up the environment and installs dependencies [.github/workflows/pre_compiled.yml:25](), [README.md:62-65]().
- **`run-applio.sh`**: Launches the Gradio interface with MPS fallback for macOS [.run-applio.sh:1-11]().
- **`Makefile`**: Provides shortcuts for `run-install`, `run-applio`, and `run-tensorboard` [.Makefile:9-23]().
- **`run-tensorboard.sh`**: Launches TensorBoard monitoring [.run-tensorboard.sh:1-6]().

Sources: [README.md:60-82](), [Makefile:1-22](), [run-applio.sh:1-10]()

## Configuration and Environment Management

### Docker Configuration

The `Dockerfile` provides a standardized environment based on `python:3.12-trixie`. It includes:
- **System Deps**: `ffmpeg`, `libportaudio2` [Dockerfile:11-14]().
- **PyTorch**: Specifically version `2.7.1` with CUDA `12.8` support [Dockerfile:24]().
- **Persistence**: Volume mapping for `/app/logs/` to store trained models [Dockerfile:28]().
- **Networking**: Default port `6969` [Dockerfile:5]().

Sources: [Dockerfile:1-35](), [docker-compose.yaml:1-16]()

---

# Page: Build and Release Process

# Build and Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/code_formatter.yml](.github/workflows/code_formatter.yml)
- [.github/workflows/pre_compiled.yml](.github/workflows/pre_compiled.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [assets/config_template.json](assets/config_template.json)

</details>



This document covers Applio's automated build and release system, including version management, GitHub Actions workflows, and distribution mechanisms. The build system creates both source releases and pre-compiled Windows binaries that are distributed through GitHub Releases and Hugging Face Hub.

For information about CI/CD pipeline details and testing workflows, see [CI/CD Pipeline](#10.2). For contributing and development setup, see [Contributing Guidelines](#10.4).

## Overview

Applio uses a fully automated release process that is triggered by version changes in the template configuration file. The system creates GitHub releases with automatically generated changelogs using Gemini AI and distributes pre-compiled Windows binaries through Hugging Face Hub.

### Release Pipeline Flow

```mermaid
flowchart TD
    config["assets/config_template.json"] --> trigger["Push to main/master branch"]
    trigger --> detect["salsify/action-detect-and-tag-new-version"]
    detect --> changelog["Generate changelog with Gemini AI"]
    changelog --> release["Create GitHub Release via gh-release"]
    release --> precompiled["Trigger pre_compiled.yml workflow"]
    precompiled --> install["Install dependencies with run-install.bat"]
    install --> cleanup["Clean unnecessary files (LICENSE, .git, etc.)"]
    cleanup --> zip["Create ZIP archive (Compress-Archive)"]
    zip --> upload["Upload to Hugging Face Hub (huggingface_hub)"]
    
    config --> version{{"version: '3.6.4'"}}
    detect --> tag{{"Git tag creation {VERSION}"}}
    release --> ghrelease{{"GitHub Release with Gemini summary"}}
    upload --> hfhub{{"ApplioV{version}.zip on HF Hub"}}
```

*Sources: [.github/workflows/release.yml:1-125](), [.github/workflows/pre_compiled.yml:1-61]()*

## Version Management System

The release system is centered around version detection from the template configuration file. Version changes in this specific file automatically trigger the entire release pipeline.

### Version Detection Mechanism

| Component | File/Path | Purpose |
|-----------|-----------|---------|
| Configuration Template | `assets/config_template.json` | Stores the authoritative version string |
| Version Detection Action | `salsify/action-detect-and-tag-new-version@v2.0.3` | Monitors version changes on push |
| Version Command | `cat ./assets/config_template.json \| jq -r '.version'` | Shell command to extract version |

The version is stored as a simple string in the configuration template:

```json
{
  "version": "3.6.4"
}
```

*Sources: [assets/config_template.json:12](), [.github/workflows/release.yml:22-29]()*

## Automated Release Workflow

The main release workflow (`release.yml`) orchestrates the entire release process through several key stages, including AI-driven documentation.

### Workflow Triggers and Dependencies

```mermaid
flowchart LR
    subgraph "Trigger Conditions"
        push["Push to main/master"]
        paths["Paths filter"]
    end
    
    subgraph "Monitored Files"
        config["assets/config_template.json"]
        workflow[".github/workflows/release.yml"]
    end
    
    subgraph "Workflow Steps"
        checkout["actions/checkout@v4 (fetch-depth: 2)"]
        detect["salsify/action-detect-and-tag-new-version"]
        history["GitHub API Compare (Commits & Files)"]
        gemini["Gemini-1.5-Flash AI Summarization"]
        nodejs["actions/setup-node@v4"]
        ghrelease["gh-release (npm)"]
    end
    
    push --> paths
    paths --> config
    paths --> workflow
    config --> checkout
    workflow --> checkout
    checkout --> detect
    detect --> history
    history --> gemini
    gemini --> nodejs
    nodejs --> ghrelease
```

*Sources: [.github/workflows/release.yml:3-11](), [.github/workflows/release.yml:17-29]()*

### AI Changelog Generation

The system uses Gemini AI to generate release changelogs by analyzing commit history and file diffs.

#### Commit History Analysis Process

1. **Fetch Commit Data**: Uses the GitHub API `compare` endpoint to retrieve commits and modified files between the `PREV_TAG` and `NEW_TAG` [[.github/workflows/release.yml:39-42]]().
2. **Data Extraction**: Extracts file statuses (ADDED, REMOVED, MODIFIED) and filters out noise commits like merges, formatting, or CI updates [[.github/workflows/release.yml:44-49]]().
3. **AI Summarization**: Sends the filtered list to the `gemini-1.5-flash` model via the Google Generative Language API [[.github/workflows/release.yml:66-79]]().
4. **Prompt Engineering**: The `SYSTEM_INSTRUCTION` enforces strict rules: no file names, no mentions of "volume envelope", and a focus on user-facing functional impact [[.github/workflows/release.yml:58]]().

*Sources: [.github/workflows/release.yml:31-91]()*

## Pre-compilation and Distribution

The pre-compilation workflow (`pre_compiled.yml`) creates Windows binaries that include a pre-configured environment and required models.

### Pre-compilation Workflow Architecture

```mermaid
flowchart TD
    subgraph "Workflow Dispatch"
        trigger["Manual trigger (workflow_dispatch)"]
        runner["windows-latest runner"]
    end
    
    subgraph "Build Environment Setup"
        checkout["actions/checkout@v4"]
        python["actions/setup-python@v5 (3.12)"]
        install["run-install.bat execution"]
        prereqs["core.py prerequisites"]
    end
    
    subgraph "Cleanup & Packaging"
        cleanup["Remove-Item (LICENSE, .git, .github, etc.)"]
        pycache["Remove __pycache__"]
        version["Read version from config_template.json"]
        zip["Compress-Archive (ZIP)"]
    end
    
    subgraph "Hugging Face Upload"
        login["huggingface_hub.login"]
        upload["huggingface_hub.upload_file"]
        path["Compiled/Windows/ApplioV{version}.zip"]
    end
    
    trigger --> runner
    runner --> checkout
    checkout --> python
    python --> install
    install --> prereqs
    prereqs --> cleanup
    cleanup --> pycache
    pycache --> version
    version --> zip
    zip --> login
    login --> upload
    upload --> path
```

*Sources: [.github/workflows/pre_compiled.yml:1-61]()*

### Build Dependencies and Prerequisites

The pre-compilation process installs comprehensive dependencies including models and executables using the `core.py` CLI:

#### Core Installation Command
```powershell
.\env\python.exe core.py prerequisites --pretraineds-hifigan --models --exe
```

#### File Cleanup Process
The build removes development-specific files to create a clean distribution for Windows users:
- **Scripts**: `run-tensorboard.sh`, `run-install.sh`, `run-applio.sh`, `run-install.bat` [[.github/workflows/pre_compiled.yml:29]]().
- **Git/CI**: `.git`, `.github`, `.gitignore` [[.github/workflows/pre_compiled.yml:29]]().
- **Metadata**: `LICENSE`, `requirements.txt` [[.github/workflows/pre_compiled.yml:29]]().
- **Cache**: All `__pycache__` directories [[.github/workflows/pre_compiled.yml:30]]().

*Sources: [.github/workflows/pre_compiled.yml:23-30]()*

## Release Artifacts and Distribution

### Distribution Channels

| Artifact Type | Distribution Channel | Format | Target Audience |
|---------------|---------------------|--------|-----------------|
| Source Release | GitHub Releases | Git tag + changelog | Developers |
| Windows Binary | Hugging Face Hub | ZIP archive | End users |
| Installation Guide | GitHub Release Notes | Markdown | All users |

### Release Notes Structure

Each release includes standardized installation guidelines and the Gemini-generated changelog:

#### Installation Guidelines
- **File Location**: Dedicated folder on C drive [[.github/workflows/release.yml:128]]().
- **Access Control**: Avoid folders requiring elevated privileges [[.github/workflows/release.yml:129]]().
- **Administrator Rights**: Do not run `run-install.bat` as admin [[.github/workflows/release.yml:130]]().
- **Path Requirements**: Path must be free of spaces or special characters [[.github/workflows/release.yml:131]]().
- **Security**: Temporarily disable antivirus/firewall during installation [[.github/workflows/release.yml:132]]().

### Hugging Face Hub Integration

The Windows binary distribution uses the `huggingface_hub` Python library to upload large compiled packages to the `IAHispano/Applio` repository:

```python
upload_file(
    commit_message=f'{version}',
    path_or_fileobj=repo_file_path,
    path_in_repo=f'Compiled/Windows/ApplioV{version}.zip',
    repo_id='IAHispano/Applio',
    token=token
)
```

*Sources: [.github/workflows/pre_compiled.yml:45-61]()*

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/BUG.yml](.github/ISSUE_TEMPLATE/BUG.yml)
- [.github/ISSUE_TEMPLATE/FEATURE.yml](.github/ISSUE_TEMPLATE/FEATURE.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/code_formatter.yml](.github/workflows/code_formatter.yml)
- [.github/workflows/pre_compiled.yml](.github/workflows/pre_compiled.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)

</details>



This document details Applio's continuous integration and deployment workflows. The system automates code quality enforcement, cross-platform compilation for Windows, and sophisticated release orchestration using AI-generated changelogs.

## Overview

The Applio CI/CD pipeline is implemented via GitHub Actions, consisting of three primary workflows that manage the lifecycle of the codebase from contribution to distribution.

| Workflow | File | Trigger | Purpose |
| :--- | :--- | :--- | :--- |
| **Release** | `release.yml` | Push to main (version change) | Tags releases, generates AI changelogs, and publishes to GitHub. |
| **Pre-Compiled** | `pre_compiled.yml` | Manual (`workflow_dispatch`) | Compiles a standalone Windows environment and uploads to Hugging Face. |
| **Code Formatter** | `code_formatter.yml` | Push to main (`.py`, `.ipynb`) | Automates `autoflake` and `black` formatting via Pull Requests. |

## Release Orchestration

The release pipeline is triggered when changes are pushed to `main` that modify `assets/config_template.json` or the workflow itself [[.github/workflows/release.yml:3-10]]().

### Version Detection and AI Changelog
The system uses a multi-step process to generate user-facing release notes:
1. **Detection**: It extracts the version string from `assets/config_template.json` using `jq` [[.github/workflows/release.yml:22-28]]().
2. **Data Gathering**: It fetches the diff between the previous tag and the current commit, collecting modified file statuses and commit messages [[.github/workflows/release.yml:38-56]]().
3. **AI Summarization**: The raw commit history and file metadata are sent to the **Gemini 1.5 Flash** model (`gemini-1.5-flash`) [[.github/workflows/release.yml:66]](). The model follows strict system instructions to ignore noise (CI/CD, formatting, merges) and produce a concise, action-oriented bulleted list [[.github/workflows/release.yml:58-73]]().
4. **Publication**: The workflow uses `gh-release` to create a GitHub Release with the AI-generated notes and standard installation guidelines [[.github/workflows/release.yml:114-132]]().

```mermaid
graph TD
    subgraph "Trigger Phase"
        T1["Push to main"] --> T2{"assets/config_template.json modified?"}
    end

    subgraph "Analysis Phase"
        T2 -- Yes --> V1["Detect Version (jq)"]
        V1 --> V2["Fetch Git Diff & Commits"]
        V2 --> AI["Gemini AI Processing"]
    end

    subgraph "Deployment Phase"
        AI --> REL["Create GitHub Release"]
        REL --> TAG["Tag: {VERSION}"]
    end
```
*Sources: [.github/workflows/release.yml:22-90, 114-132]()*

## Windows Pre-Compilation Worker

To simplify deployment for Windows users, Applio provides a pre-compiled ZIP containing a portable Python environment and necessary binaries. This is managed by `pre_compiled.yml` [[.github/workflows/pre_compiled.yml:1-12]]().

### Compilation Steps
1. **Environment Setup**: Runs on `windows-latest` with Python 3.12 [[.github/workflows/pre_compiled.yml:12-22]]().
2. **Dependency Injection**: Executes `run-install.bat` followed by a specialized `core.py` command to download prerequisites (HiFi-GAN, models, and executable binaries) [[.github/workflows/pre_compiled.yml:25-26]]().
3. **Cleanup**: Removes source-only files (`.sh` scripts, `.git` folders, `__pycache__`) to minimize the distribution size [[.github/workflows/pre_compiled.yml:29-30]]().
4. **Archiving**: Compresses the environment into a ZIP named `ApplioV{version}.zip` [[.github/workflows/pre_compiled.yml:39]]().
5. **Hugging Face Upload**: Uses the `huggingface_hub` library to upload the artifact to the `IAHispano/Applio` repository under the `Compiled/Windows/` path [[.github/workflows/pre_compiled.yml:45-60]]().

```mermaid
graph LR
    subgraph "Build Environment"
        W1["windows-latest"]
        W2["run-install.bat"]
        W3["core.py prerequisites"]
    end

    subgraph "Packaging"
        P1["Remove .sh / .git / pycache"]
        P2["Compress-Archive"]
    end

    subgraph "Distribution"
        D1["Hugging Face Hub"]
        D2["Compiled/Windows/ApplioVX.zip"]
    end

    W1 --> W2 --> W3 --> P1 --> P2 --> D1 --> D2
```
*Sources: [.github/workflows/pre_compiled.yml:11-61]()*

## Code Quality and Formatting

The `code_formatter.yml` workflow ensures the codebase adheres to PEP 8 and project standards without requiring manual developer intervention [[.github/workflows/code_formatter.yml:1-10]]().

### Automated Formatting Pipeline
1. **Trigger**: Activates on any push to `main` involving `.py` or `.ipynb` files [[.github/workflows/code_formatter.yml:3-10]]().
2. **Autoflake**: Automatically removes unused imports and unused variables recursively [[.github/workflows/code_formatter.yml:33-34]]().
3. **Black**: Formats Python code to a consistent style, excluding Jupyter notebooks from the standard black pass [[.github/workflows/code_formatter.yml:36-37]]().
4. **PR Automation**: If changes are detected, the system commits them as `github-actions[bot]` and creates a new Pull Request targeting the branch [[.github/workflows/code_formatter.yml:43-57]]().

| Tool | Function | Implementation |
| :--- | :--- | :--- |
| **autoflake** | Code Cleanup | `autoflake --in-place --recursive .` |
| **Black** | Formatting | `black . --exclude=".*\.ipynb$"` |
| **PR Creator** | Automation | `peter-evans/create-pull-request@v5` |

*Sources: [.github/workflows/code_formatter.yml:30-57]()*

## Contribution Management

The repository uses standardized templates to maintain high-quality issues and contributions.

- **Bug Reports**: Requires version, platform, and reproduction steps [[.github/ISSUE_TEMPLATE/BUG.yml:1-88]]().
- **Feature Requests**: Structured to include the problem description and proposed solutions [[.github/ISSUE_TEMPLATE/FEATURE.yml:1-37]]().
- **Pull Requests**: Enforces a checklist including code style adherence and documentation updates [[.github/PULL_REQUEST_TEMPLATE.md:1-38]]().

### Sponsorship
Project funding is configured via `.github/FUNDING.yml`, supporting the `iahispano` Ko-fi account [[.github/FUNDING.yml:1-6]]().

*Sources: [.github/ISSUE_TEMPLATE/BUG.yml](), [.github/ISSUE_TEMPLATE/FEATURE.yml](), [.github/PULL_REQUEST_TEMPLATE.md](), [.github/FUNDING.yml]()*

---

# Page: Code Organization

# Code Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [assets/audios/audio-others/.gitkeep](assets/audios/audio-others/.gitkeep)
- [logs/mute_spin-v2/extracted/mute.npy](logs/mute_spin-v2/extracted/mute.npy)
- [logs/mute_spin-v2/f0/mute.wav.npy](logs/mute_spin-v2/f0/mute.wav.npy)
- [logs/mute_spin-v2/f0_voiced/mute.wav.npy](logs/mute_spin-v2/f0_voiced/mute.wav.npy)
- [logs/mute_spin-v2/sliced_audios/mute32000.wav](logs/mute_spin-v2/sliced_audios/mute32000.wav)
- [logs/mute_spin-v2/sliced_audios/mute40000.wav](logs/mute_spin-v2/sliced_audios/mute40000.wav)
- [logs/mute_spin-v2/sliced_audios/mute48000.wav](logs/mute_spin-v2/sliced_audios/mute48000.wav)
- [logs/mute_spin-v2/sliced_audios_16k/mute.wav](logs/mute_spin-v2/sliced_audios_16k/mute.wav)
- [logs/reference/create_reference.py](logs/reference/create_reference.py)
- [logs/reference/spin-v2/feats.npy](logs/reference/spin-v2/feats.npy)
- [rvc/lib/platform.py](rvc/lib/platform.py)
- [rvc/models/embedders/.gitkeep](rvc/models/embedders/.gitkeep)
- [rvc/models/predictors/.gitkeep](rvc/models/predictors/.gitkeep)
- [rvc/models/pretraineds/.gitkeep](rvc/models/pretraineds/.gitkeep)

</details>



This document explains the structure and organization of the Applio codebase, providing a comprehensive overview of how code modules are arranged, how they interact with each other, and the key architectural patterns used throughout the system. This covers the physical organization of source files, module dependencies, and the main entry points that orchestrate the application's functionality.

For information about specific subsystems like the training pipeline or inference engine, see [Training System](#4) and [Inference System](#5). For deployment and build processes, see [Build and Release Process](#10.1).

## Directory Structure Overview

The Applio codebase follows a hierarchical organization pattern with clear separation of concerns across different functional domains.

```mermaid
graph TD
    root["Applio Root Directory"]
    
    root --> app_py["app.py<br/>Main Application Entry Point"]
    root --> core_py["core.py<br/>Central Command Orchestrator"]
    root --> tabs["tabs/<br/>UI Components"]
    root --> rvc["rvc/<br/>Core Voice Conversion"]
    root --> assets["assets/<br/>Static Resources"]
    root --> logs["logs/<br/>Workspace & Training Data"]
    
    tabs --> tabs_inference["tabs/inference/"]
    tabs --> tabs_train["tabs/train/"]
    tabs --> tabs_tts["tabs/tts/"]
    tabs --> tabs_settings["tabs/settings/"]
    
    rvc --> rvc_train["rvc/train/<br/>Training Pipeline"]
    rvc --> rvc_infer["rvc/infer/<br/>Inference Engine"]
    rvc --> rvc_lib["rvc/lib/<br/>Core Libraries"]
    rvc --> rvc_models["rvc/models/<br/>Embedders & Predictors"]
    
    rvc_lib --> rvc_lib_algorithm["rvc/lib/algorithm/<br/>ML Components"]
    rvc_lib --> rvc_lib_predictors["rvc/lib/predictors/<br/>F0 Prediction"]
    
    assets --> assets_config["assets/config.json"]
    
    logs --> logs_mute["logs/mute_.../<br/>Training Artifacts"]
    logs --> logs_ref["logs/reference/<br/>Feature Extraction Refs"]
```

**Sources:** [.gitignore:18-26](), [rvc/lib/platform.py:14-16](), [logs/reference/create_reference.py:64-68]()

## Application Entry Points

The application provides multiple entry points for different use cases, all orchestrated through a central dispatcher pattern.

```mermaid
graph TB
    subgraph "Entry Points"
        gradio_app["app.py<br/>Gradio Web Interface"]
        cli_core["core.py<br/>Command Line Interface"]
    end
    
    subgraph "Core Orchestration"
        core_functions["core.py Functions"]
        run_infer["run_infer_script()"]
        run_train["run_train_script()"]
    end
    
    subgraph "Backend Systems"
        voice_converter["VoiceConverter<br/>rvc/infer/infer.py"]
        platform_cfg["platform_config()<br/>rvc/lib/platform.py"]
    end
    
    gradio_app --> core_functions
    cli_core --> core_functions
    
    core_functions --> run_infer
    core_functions --> run_train
    
    run_infer --> voice_converter
    run_train --> voice_converter
    
    gradio_app --> platform_cfg
```

**Sources:** [rvc/lib/platform.py:7-20](), [logs/reference/create_reference.py:5-6]()

## Workspace and Logs Structure

The `logs/` directory serves as the primary workspace for training and feature extraction. It contains structured subdirectories for datasets, extracted features, and model checkpoints.

| Directory Path | Purpose | Key Files |
|:---|:---|:---|
| `logs/reference/` | Stores reference features for pitch and embeddings | `pitch_coarse.npy`, `feats.npy` |
| `logs/{model_name}/sliced_audios/` | Processed audio segments for training | `mute40000.wav`, `mute48000.wav` |
| `logs/{model_name}/extracted/` | Extracted HuBERT/ContentVec features | `mute.npy` |
| `logs/{model_name}/f0/` | Extracted fundamental frequency data | `mute.wav.npy` |

```mermaid
graph TD
    subgraph "logs/ Directory Structure"
        L_ROOT["logs/"]
        L_REF["reference/"]
        L_MODEL["{model_name}/"]
    end
    
    L_REF --> REF_CV["contentvec/feats.npy"]
    L_REF --> REF_SPIN["spin-v2/feats.npy"]
    L_REF --> REF_PITCH["pitch_fine.npy"]
    
    L_MODEL --> MOD_SLICE["sliced_audios/*.wav"]
    L_MODEL --> MOD_FEAT["extracted/*.npy"]
    L_MODEL --> MOD_F0["f0/*.wav.npy"]
```

**Sources:** [logs/reference/create_reference.py:64-68](), [logs/mute_spin-v2/extracted/mute.npy:1]()

## RVC Library Layout (`rvc/`)

The `rvc/` directory is the core engine of Applio, containing the implementation of inference, training, and neural network architectures.

*   **`rvc/infer/`**: Contains the `VoiceConverter` and `Pipeline` classes responsible for the inference lifecycle.
*   **`rvc/train/`**: Logic for preprocessing, feature extraction, and the GAN training loop.
*   **`rvc/lib/`**: Shared libraries, including:
    *   `algorithm/`: Implementation of `Synthesizer` and `Discriminator` architectures.
    *   `predictors/`: Pitch extraction algorithms like `RMVPE` [logs/reference/create_reference.py:5]().
    *   `platform.py`: Platform-specific optimizations (ASIO for Windows, OMP threads for macOS) [rvc/lib/platform.py:7-20]().
*   **`rvc/models/`**: Storage for pre-trained embedders (ContentVec, SPIN) and predictors [logs/reference/create_reference.py:38-45]().

## Resource Management (`assets/`)

The `assets/` directory contains static resources and global configurations.

*   **`assets/config.json`**: The central configuration file for the application [rvc/lib/platform.py:14-16]().
*   **`assets/audios/`**: Sample audios and datasets used for testing or default inputs.
*   **`assets/i18n/`**: Localization files for multi-language support.

**Sources:** [rvc/lib/platform.py:14-16](), [.gitignore:18-20]()

## Platform-Specific Orchestration

Applio includes logic to handle environment-specific configurations, particularly for audio processing and GPU acceleration.

```mermaid
graph LR
    subgraph "rvc/lib/platform.py"
        PC["platform_config()"]
    end
    
    PC -->|Darwin arm64| ENV_MAC["OMP_NUM_THREADS=1"]
    PC -->|Win32 + ASIO| ENV_WIN["SD_ENABLE_ASIO=1"]
    
    subgraph "Config Loading"
        CFG["assets/config.json"]
    end
    
    PC -.-> CFG
```

**Sources:** [rvc/lib/platform.py:7-20]()

## Data Flow: Feature Extraction

The feature extraction process bridges raw audio to the "Code Entity Space" by generating `.npy` files used for training and reference.

```mermaid
sequenceDiagram
    participant A as "Raw Audio (.wav)"
    participant P as "RMVPE Predictor<br/>rvc/lib/predictors/f0"
    participant E as "HubertModel (Embedder)<br/>rvc/models/embedders"
    participant L as "Logs Workspace<br/>logs/reference/"

    A->>P: rmvpe_model.get_f0()
    P-->>L: Save pitch_fine.npy
    A->>E: cv_model(feats)
    E-->>L: Save contentvec/feats.npy
```

**Sources:** [logs/reference/create_reference.py:32-33](), [logs/reference/create_reference.py:51-54](), [logs/reference/create_reference.py:64-68]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [.github/ISSUE_TEMPLATE/BUG.yml](.github/ISSUE_TEMPLATE/BUG.yml)
- [.github/ISSUE_TEMPLATE/FEATURE.yml](.github/ISSUE_TEMPLATE/FEATURE.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [LICENSE](LICENSE)
- [TERMS_OF_USE.md](TERMS_OF_USE.md)
- [assets/ICON.ico](assets/ICON.ico)

</details>



This document provides comprehensive guidelines for contributing to the Applio voice conversion system. It covers development workflow, code standards, legal requirements, and submission processes for both code and documentation updates.

## Development Workflow Overview

The Applio project follows a structured development workflow with automated code formatting, continuous integration, and clear contribution standards.

```mermaid
graph TD
    Developer["Developer"]
    Fork["Fork Repository"]
    LocalDev["Local Development"]
    CodeFormat["Code Formatting"]
    Testing["Testing & Validation"]
    PR["Pull Request"]
    Review["Code Review"]
    CI["CI/CD Pipeline"]
    Merge["Merge to Main"]
    
    Developer --> Fork
    Fork --> LocalDev
    LocalDev --> CodeFormat
    CodeFormat --> Testing
    Testing --> PR
    PR --> Review
    PR --> CI
    Review --> Merge
    CI --> Merge
    
    subgraph "Automated Processes"
        AutoFormat["github-actions[bot]<br/>Code Formatter"]
        AutoBuild["Automated Builds<br/>Release Workflow"]
    end
    
    LocalDev --> AutoFormat
    Merge --> AutoBuild
```

## Legal and Ethical Framework

All contributors must adhere to the project's ethical guidelines and licensing terms.

### Terms of Use Enforcement
Applio is designed for personal projects, academic research, and ethical commercial use [TERMS_OF_USE.md:29-37](). Contributors must ensure their code does not facilitate prohibited activities, such as:
- Generating audio to defame or manipulate others [TERMS_OF_USE.md:42]().
- Unauthorized distribution of copyrighted material [TERMS_OF_USE.md:43]().
- Deceptive practices or fraud [TERMS_OF_USE.md:44]().

### MIT License
The project is licensed under the MIT License [LICENSE:1-21](). By contributing, you agree that your code will be subject to these terms:
- **Copyright:** Copyright (c) 2026 AI Hispano [LICENSE:3]().
- **Disclaimer:** The software is provided "as is", without warranty of any kind [LICENSE:15-17]().

Sources: [TERMS_OF_USE.md:1-52](), [LICENSE:1-21]()

## Issue Reporting Guidelines

Before opening a new issue, search existing issues to avoid duplicates [.github/ISSUE_TEMPLATE/BUG.yml:31-37]().

### Bug Reports
When reporting a bug, use the provided template and include:
- **Environment Details:** Project version, Platform/OS (e.g., Windows 10 64-bit), and affected devices [.github/ISSUE_TEMPLATE/BUG.yml:6-29]().
- **Reproduction:** Clear, numbered steps to reproduce the issue [.github/ISSUE_TEMPLATE/BUG.yml:48-56]().
- **Evidence:** Stack traces, compiler errors, or screenshots [.github/ISSUE_TEMPLATE/BUG.yml:66-80]().

### Feature Requests
Feature requests should clearly define:
- **Problem Statement:** What problem will this solve? [.github/ISSUE_TEMPLATE/FEATURE.yml:14-21]().
- **Proposed Solution:** How should it be implemented? [.github/ISSUE_TEMPLATE/FEATURE.yml:22-29]().
- **Alternatives:** Other approaches considered [.github/ISSUE_TEMPLATE/FEATURE.yml:30-37]().

Sources: [.github/ISSUE_TEMPLATE/BUG.yml:1-88](), [.github/ISSUE_TEMPLATE/FEATURE.yml:1-37]()

## Code Standards and Formatting

Applio enforces consistent code formatting through automated tools and GitHub Actions.

### Automated Code Formatting
The project uses `autoflake` and `black` to maintain code quality.

| Tool | Purpose |
|------|---------|
| `autoflake` | Removes unused imports and variables. |
| `black` | Formats Python code to a consistent style. |

The formatting workflow:
1. Triggers on pushes to the `main` branch.
2. Runs `autoflake --in-place --recursive .`.
3. Runs `black . --exclude='.*\\.ipynb$'`.
4. Commits changes via `github-actions[bot]`.

Sources: [.github/workflows/code_formatter.yml:30-57]()

## Pull Request Process

### Submission Template
All Pull Requests (PRs) must follow the standard template [.github/PULL_REQUEST_TEMPLATE.md:1-37]().

| Section | Requirement |
|---------|-------------|
| **Description** | Detailed summary of changes [.github/PULL_REQUEST_TEMPLATE.md:3-6](). |
| **Motivation** | Why is this change required? Link to relevant issues [.github/PULL_REQUEST_TEMPLATE.md:7-11](). |
| **Testing** | Describe testing environment and tests performed [.github/PULL_REQUEST_TEMPLATE.md:12-17](). |
| **Type** | Categorize as Bug fix, New feature, or Breaking change [.github/PULL_REQUEST_TEMPLATE.md:20-27](). |

### PR Checklist
- [ ] Code follows project style (Black/Autoflake).
- [ ] Documentation has been updated.
- [ ] Tests have been added and passed.

Sources: [.github/PULL_REQUEST_TEMPLATE.md:28-37]()

## Code Entity Mapping

The following diagram maps the contribution workflow to specific files and automation entities within the repository.

```mermaid
graph LR
    subgraph "Issue Space"
        BugT["BUG.yml"]
        FeatT["FEATURE.yml"]
    end

    subgraph "Code Quality Space"
        Black["Black Formatter"]
        Autoflake["Autoflake"]
        Workflow["code_formatter.yml"]
    end

    subgraph "Legal Space"
        MIT["LICENSE"]
        ToU["TERMS_OF_USE.md"]
    end

    subgraph "Submission Space"
        PRT["PULL_REQUEST_TEMPLATE.md"]
        GitIgnore[".gitignore"]
    end

    BugT --> PRT
    FeatT --> PRT
    PRT --> Workflow
    Workflow --> Black
    Workflow --> Autoflake
    MIT --> PRT
    ToU --> PRT
    GitIgnore --> PRT
```

Sources: [.github/ISSUE_TEMPLATE/BUG.yml:1-5](), [.github/ISSUE_TEMPLATE/FEATURE.yml:1-5](), [.github/PULL_REQUEST_TEMPLATE.md:1-37](), [.github/workflows/code_formatter.yml:1-10](), [LICENSE:1-5](), [TERMS_OF_USE.md:1-5]()

## Community and Funding

Contributors can support the project through various platforms. The primary funding channel is Ko-fi.

- **Ko-fi:** [iahispano](https://ko-fi.com/iahispano) [.github/FUNDING.yml:6]()

Sources: [.github/FUNDING.yml:1-13]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/config_template.json](assets/config_template.json)
- [assets/i18n/i18n.py](assets/i18n/i18n.py)
- [assets/themes/loadThemes.py](assets/themes/loadThemes.py)
- [assets/version_checker.py](assets/version_checker.py)
- [core.py](core.py)
- [rvc/infer/infer.py](rvc/infer/infer.py)
- [rvc/infer/pipeline.py](rvc/infer/pipeline.py)
- [rvc/lib/algorithm/discriminators.py](rvc/lib/algorithm/discriminators.py)
- [rvc/lib/algorithm/synthesizers.py](rvc/lib/algorithm/synthesizers.py)
- [rvc/lib/predictors/f0.py](rvc/lib/predictors/f0.py)
- [rvc/lib/tools/pretrained_selector.py](rvc/lib/tools/pretrained_selector.py)
- [rvc/lib/zluda.py](rvc/lib/zluda.py)
- [rvc/realtime/client.py](rvc/realtime/client.py)
- [rvc/train/extract/extract.py](rvc/train/extract/extract.py)
- [rvc/train/extract/preparing_files.py](rvc/train/extract/preparing_files.py)
- [rvc/train/preprocess/preprocess.py](rvc/train/preprocess/preprocess.py)
- [rvc/train/process/extract_index.py](rvc/train/process/extract_index.py)
- [rvc/train/process/extract_model.py](rvc/train/process/extract_model.py)
- [rvc/train/process/model_information.py](rvc/train/process/model_information.py)
- [rvc/train/train.py](rvc/train/train.py)
- [rvc/train/utils.py](rvc/train/utils.py)
- [tabs/realtime/realtime.py](tabs/realtime/realtime.py)
- [tabs/settings/sections/themes.py](tabs/settings/sections/themes.py)
- [tabs/train/train.py](tabs/train/train.py)

</details>



This page provides technical definitions for codebase-specific terms, jargon, and domain concepts used within the Applio system.

## Core Concepts & Terms

### .pth (PyTorch Checkpoint)
In Applio, a `.pth` file refers to two distinct types of files:
1.  **Full Checkpoints:** Large files saved during training containing the `model`, `optimizer`, `iteration`, and `scaler` states [rvc/train/utils.py:102-108](). These allow training to resume.
2.  **Extracted Models:** Stripped-down versions containing only the Generator weights (converted to half-precision) and a configuration list [rvc/train/process/extract_model.py:60-84](). These are used for inference.

### FAISS Index (.index)
A file generated using the Facebook AI Similarity Search (FAISS) library. It stores features extracted from the training dataset. During inference, the system performs a search in this index to retrieve features that most closely match the input audio's hidden states, improving voice characteristic reproduction [rvc/infer/pipeline.py:7-12]().

### Embedder (ContentVec / HuBERT / SPIN)
The neural network used to extract high-level hidden features (embeddings) from audio. These features are speaker-agnostic and represent the "content" of the speech [rvc/train/extract/extract.py:124-138]().
*   **Default:** `contentvec` [rvc/train/extract/preparing_files.py:39]().
*   **Advanced:** `spin` or `spin-v2` [rvc/train/extract/preparing_files.py:41-44]().

### F0 (Fundamental Frequency)
The physical property corresponding to the perceived pitch of the voice. Applio uses multiple predictors to estimate this:
*   **RMVPE:** Robust Minimum Variance Pitch Estimation [rvc/lib/predictors/f0.py:19]().
*   **FCPE:** Fast Context-based Pitch Estimation [rvc/lib/predictors/f0.py:19]().
*   **CREPE:** Convolutional Representation for Pitch Estimation [rvc/lib/predictors/f0.py:19]().

### Pipeline
The high-level class orchestrating the data flow during inference, from F0 estimation to model forward pass and RMS adjustment [rvc/infer/pipeline.py:165-225]().

---

## Data Flow: Natural Language to Code Entities

### 1. Training Cycle
This diagram maps the user-facing training stages to the core Python execution logic.

"Natural Language Training Stage" to "Code Entity Space"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Preprocess Data"]
        B["Feature Extraction"]
        C["Train Model"]
        D["Save Weights"]
    end

    subgraph "Code Entity Space"
        A --> PRE["rvc/train/preprocess/preprocess.py"]
        B --> EXT["rvc/train/extract/extract.py"]
        C --> TRN["rvc/train/train.py"]
        D --> EXM["rvc/train/process/extract_model.py"]
        
        TRN -.->|"Uses Losses"| LSS["rvc/train/losses.py"]
        TRN -.->|"Uses Utils"| UTL["rvc/train/utils.py"]
        PRE -.->|"Uses Slicer"| SLC["rvc/train/preprocess/slicer.py"]
    end
```
**Sources:** [rvc/train/train.py:1-45](), [rvc/train/preprocess/preprocess.py:43-140](), [rvc/train/extract/extract.py:28-120]().

### 2. Inference & UI Interaction
This diagram maps the Gradio Web UI components to the underlying inference engine.

"UI Interaction Space" to "Inference Engine Space"
```mermaid
graph LR
    subgraph "Gradio UI (tabs/)"
        INF_T["tabs/inference/inference.py"]
        REA_T["tabs/realtime/realtime.py"]
    end

    subgraph "Inference Logic (core.py / rvc/)"
        CR["core.py:run_infer_script"]
        VC["rvc/infer/infer.py:VoiceConverter"]
        PL["rvc/infer/pipeline.py:Pipeline"]
        RT["rvc/realtime/core.py:VoiceChanger"]
    end

    INF_T --> CR
    CR --> VC
    VC --> PL
    REA_T --> RT
```
**Sources:** [core.py:55-115](), [tabs/train/train.py:10-16](), [rvc/infer/infer.py:40-61](), [tabs/realtime/realtime.py:14-17]().

---

## Technical Abbreviations

| Abbreviation | Full Term | Definition | Code Reference |
| :--- | :--- | :--- | :--- |
| **SR** | Sample Rate | The number of samples of audio carried per second (e.g., 40000, 44100). | [rvc/train/train.py:54]() |
| **RMS** | Root Mean Square | A measure of the average power/volume of an audio signal. | [rvc/infer/pipeline.py:30-41]() |
| **SID** | Speaker ID | An integer index used in multi-speaker models to identify a specific voice. | [rvc/infer/infer.py:175]() |
| **HPS** | Hyper-parameters | Configuration settings used to define the model architecture or training loop. | [rvc/train/utils.py:222-225]() |
| **VDP** | DistributedDataParallel | PyTorch wrapper for scaling training across multiple GPUs. | [rvc/train/train.py:17]() |

---

## Architecture Terms

### VoiceConverter
The primary interface for standard file-based inference. It handles model loading, device management (CPU/GPU), and post-processing chains [rvc/infer/infer.py:40-62]().

### VoiceChanger
The real-time equivalent of the VoiceConverter, designed for low-latency streaming audio. It utilizes specialized buffers and the SOLA (Synchronous Overlap-Add) algorithm [rvc/realtime/client.py:11-14]().

### Pedalboard Post-Processing
A chain of audio effects applied after the neural network conversion.
*   **Key Effects:** Reverb, Distortion, Limiter, Compressor, Gain, Chorus, Bitcrush, Delay [rvc/infer/infer.py:11-23]().
*   **Implementation:** Handled via the `Pedalboard` library within the `post_process_audio` method [rvc/infer/infer.py:129-182]().

### Model Blender
A utility to fuse multiple `.pth` weights into a single model using a weighted ratio.
*   **Logic:** `model_blender` function [rvc/train/process/model_blender.py]() (referenced in [core.py:21]()).

**Sources:**
*   `VoiceConverter` definition: [rvc/infer/infer.py:40-62]()
*   `run_infer_script`: [core.py:55-115]()
*   Post-processing effects: [rvc/infer/infer.py:129-182]()
*   FAISS Index usage: [rvc/infer/pipeline.py:7-12]()
*   Embedder extraction: [rvc/train/extract/extract.py:124-138]()
*   Checkpoint structure: [rvc/train/utils.py:102-108]()
*   Model extraction logic: [rvc/train/process/extract_model.py:60-101]()