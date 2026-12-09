<!-- source: DeepWiki mcp.deepwiki.com · repo IAHispano/Applio · page 2 Installation & Setup · fetched 2026-12-09 -->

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

