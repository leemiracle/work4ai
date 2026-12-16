<!-- source: DeepWiki mcp.deepwiki.com · repo abus-aikorea/voice-pro · page 2 Installation and Setup · fetched 2026-11-19 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README.eng.md](docs/README.eng.md)
- [docs/README.kor.md](docs/README.kor.md)
- [docs/README.spa.md](docs/README.spa.md)

</details>



This document provides comprehensive guidance for installing and configuring Voice-Pro, covering the automated installation process, environment setup, and common troubleshooting scenarios. The installation uses a series of batch scripts that automate the setup of Python environments, dependencies, and system requirements.

For detailed system requirements and hardware specifications, see [System Requirements](#1.1). For information about updating and maintaining your installation, see [Command-line Scripts](#2.1).

## Installation Overview

Voice-Pro uses an automated installation system built around Windows batch scripts that handle environment creation, dependency management, and system configuration. The installation process creates an isolated Python environment using Miniconda and downloads all necessary AI models and dependencies.

### Installation Workflow

```mermaid
flowchart TD
    USER["User Downloads Voice-Pro"]
    CONFIGURE["configure.bat"]
    START["start.bat"]
    CONDA_CHECK{"Miniconda Exists?"}
    CONDA_INSTALL["Download & Install Miniconda"]
    ENV_CHECK{"Python Environment Exists?"}
    ENV_CREATE["Create Conda Environment"]
    DEPS_INSTALL["Install Dependencies"]
    LAUNCH["Launch start-abus.py"]
    
    USER --> CONFIGURE
    CONFIGURE --> START
    START --> CONDA_CHECK
    CONDA_CHECK -->|No| CONDA_INSTALL
    CONDA_CHECK -->|Yes| ENV_CHECK
    CONDA_INSTALL --> ENV_CHECK
    ENV_CHECK -->|No| ENV_CREATE
    ENV_CHECK -->|Yes| DEPS_INSTALL
    ENV_CREATE --> DEPS_INSTALL
    DEPS_INSTALL --> LAUNCH
    
    START --> |"installer_files exists"| DEPS_INSTALL
```

Sources: [README.md:418-446](), [start.bat:1-171]()

### Environment Structure

```mermaid
graph TB
    ROOT["Voice-Pro Root Directory"]
    INSTALLER["installer_files/"]
    CONDA["installer_files/conda/"]
    ENV["installer_files/env/"]
    MODELS["installer_files/models/"]
    
    CONDA_EXE["conda/_conda.exe"]
    PYTHON_EXE["env/python.exe"]
    CONDABIN["conda/condabin/conda.bat"]
    
    SCRIPTS["Batch Scripts"]
    CONFIG_BAT["configure.bat"]
    START_BAT["start.bat"]
    UPDATE_BAT["update.bat"]
    UNINSTALL_BAT["uninstall.bat"]
    
    PYTHON_ENTRY["start-abus.py"]
    
    ROOT --> INSTALLER
    ROOT --> SCRIPTS
    ROOT --> PYTHON_ENTRY
    
    INSTALLER --> CONDA
    INSTALLER --> ENV
    INSTALLER --> MODELS
    
    CONDA --> CONDA_EXE
    CONDA --> CONDABIN
    ENV --> PYTHON_EXE
    
    SCRIPTS --> CONFIG_BAT
    SCRIPTS --> START_BAT
    SCRIPTS --> UPDATE_BAT
    SCRIPTS --> UNINSTALL_BAT
```

Sources: [start.bat:63-66](), [start.bat:144-145]()

## Installation Process

### Step 1: Download Voice-Pro

Obtain the Voice-Pro package from the GitHub repository:

```bash
git clone https://github.com/abus-aikorea/voice-pro.git
```

Alternatively, download the latest release as a ZIP file from the GitHub releases page.

Sources: [README.md:424-428]()

### Step 2: Initial Configuration

Run the configuration script to set up system dependencies:

1. **Execute configure.bat**
   - Sets up Git, FFmpeg, and CUDA (if NVIDIA GPU detected)
   - Requires internet connection
   - Takes approximately 1+ hour on first run
   - Do not close the command window during installation

The configuration script installs system-level dependencies and prepares the environment for Voice-Pro installation.

Sources: [README.md:432-435]()

### Step 3: Launch Voice-Pro

Run the startup script to complete installation and launch the application:

1. **Execute start.bat**
   - Downloads and installs Miniconda if not present
   - Creates isolated Python 3.10 environment
   - Installs Python dependencies
   - Launches the Gradio WebUI
   - First run may take 1+ hour for dependency installation

Sources: [README.md:436-439]()

## Environment Setup Details

### Miniconda Installation

The installation process uses Miniconda3 with Python 3.10.15:

| Component | Details |
|-----------|---------|
| **Download URL** | `https://repo.anaconda.com/miniconda/Miniconda3-py310_24.5.0-0-Windows-x86_64.exe` |
| **SHA256 Checksum** | `978114c55284286957be2341ad0090eb5287222183e895bab437c4d1041a0284` |
| **Installation Path** | `installer_files/conda/` |
| **Environment Path** | `installer_files/env/` |

Sources: [start.bat:74-76]()

### Environment Isolation

The startup script configures environment isolation to prevent conflicts:

```batch
set PYTHONNOUSERSITE=1
set PYTHONPATH=
set PYTHONHOME=
set "CUDA_PATH=%INSTALL_ENV_DIR%"
set "CUDA_HOME=%CUDA_PATH%"
```

This ensures Voice-Pro operates in a completely isolated Python environment.

Sources: [start.bat:138-142]()

### Dependency Management

Key Python packages installed during setup:

- **huggingface-hub==0.27.1**: For downloading AI models from Hugging Face
- Additional dependencies are installed automatically based on requirements

Sources: [start.bat:152-153]()

## Version Management

### Upgrade Scenarios

| Scenario | Process | Compatible |
|----------|---------|------------|
| **v2.x to v3.x** | Delete `installer_files` folder, run latest `start.bat` | ❌ No |
| **v3.x to v3.x** | Download latest code, run `update.bat` | ✅ Yes |
| **Fresh Install** | Run `configure.bat` then `start.bat` | ✅ Yes |

Sources: [README.md:97-100]()

### Update Process

For compatible updates within v3.x:

1. Download the latest Voice-Pro code
2. Run `update.bat` to refresh the Python environment
3. This process is faster than complete reinstallation

Sources: [README.md:442-443]()

## Troubleshooting Installation Issues

### Common Installation Problems

| Issue | Solution |
|-------|----------|
| **Installation Fails** | Delete `installer_files` folder, run `configure.bat` then `start.bat` |
| **Path with Spaces** | Move installation to path without spaces |
| **Special Characters** | Avoid special characters in installation path |
| **Permission Errors** | Run as administrator if needed |
| **Network Issues** | Ensure stable internet connection for downloads |

Sources: [README.md:101](), [start.bat:43](), [start.bat:47-50]()

### Path Validation

The installation script performs several path validations:

- **Spaces Check**: Installation fails if path contains spaces
- **Special Characters**: Warns about special characters that may cause issues
- **Architecture Check**: Ensures 64-bit execution environment

Sources: [start.bat:43](), [start.bat:47-51]()

### System Architecture Handling

The batch scripts include logic to ensure proper 64-bit execution:

```batch
if /i "%PROCESSOR_ARCHITECTURE%"=="x86" (
    if defined PROCESSOR_ARCHITEW6432 (
        %SystemRoot%\Sysnative\cmd.exe /c "%~dpnx0" %*
        exit /b
    )
)
```

This prevents issues with 32-bit compatibility mode on 64-bit systems.

Sources: [start.bat:5-13]()

## Uninstallation

### Complete Removal

Use `uninstall.bat` for complete system cleanup:

1. **Terminates Running Processes**: Stops all python.exe processes
2. **Removes System Packages**: Optional removal of Git, FFmpeg, CUDA
3. **Deletes Environment**: Removes `installer_files` folder
4. **System Reboot**: Optional reboot for complete cleanup

### Partial Removal

For a simple removal without affecting system packages:
- Delete the entire Voice-Pro folder (portable installation)
- Or run `uninstall.bat` and choose not to remove system packages

Sources: [uninstall.bat:47-93](), [README.md:444-445]()

The installation system is designed to be self-contained and portable, making both installation and removal straightforward processes that minimize impact on the host system.

---

