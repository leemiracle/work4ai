<!-- source: DeepWiki mcp.deepwiki.com · repo bmaltais/kohya_ss · page 2 Installation and Setup · fetched 2026-11-19 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config_files/accelerate/runpod.yaml](config_files/accelerate/runpod.yaml)
- [gui.bat](gui.bat)
- [gui.ps1](gui.ps1)
- [gui.sh](gui.sh)
- [requirements_ipex_xpu.txt](requirements_ipex_xpu.txt)
- [requirements_linux.txt](requirements_linux.txt)
- [requirements_linux_ipex.txt](requirements_linux_ipex.txt)
- [requirements_linux_rocm.txt](requirements_linux_rocm.txt)
- [requirements_macos_amd64.txt](requirements_macos_amd64.txt)
- [requirements_macos_arm64.txt](requirements_macos_arm64.txt)
- [requirements_pytorch_windows.txt](requirements_pytorch_windows.txt)
- [requirements_runpod.txt](requirements_runpod.txt)
- [requirements_windows.txt](requirements_windows.txt)
- [setup-runpod.sh](setup-runpod.sh)
- [setup.bat](setup.bat)
- [setup.ps1](setup.ps1)
- [setup.sh](setup.sh)
- [setup/setup_common.py](setup/setup_common.py)
- [setup/setup_linux.py](setup/setup_linux.py)
- [setup/setup_runpod.py](setup/setup_runpod.py)
- [setup/setup_windows.py](setup/setup_windows.py)
- [setup/validate_requirements.py](setup/validate_requirements.py)

</details>



This document provides an overview of installation methods and environment setup for the kohya_ss system across different platforms. It covers the core installation options, platform-specific considerations, package manager choices, and initial configuration requirements.

For detailed platform-specific instructions, see [Windows Installation](#2.1), [Linux and macOS Installation](#2.2), [RunPod Installation](#2.3), and [Docker Deployment](#2.4). For troubleshooting installation issues, see [Environment Validation](#2.5).

## Installation Methods Overview

The kohya_ss system supports multiple installation approaches to accommodate different user environments and preferences. The installation process centers around setting up the Python environment, installing dependencies, and configuring the Gradio-based GUI.

### Installation Flow Architecture

```mermaid
graph TB
    subgraph "Platform Entry Points"
        WindowsSetup["setup.bat"]
        LinuxSetup["setup.sh"]
        RunPodSetup["setup-runpod.sh"]
    end
    
    subgraph "Package Managers"
        UVManager["uv package manager<br/>pyproject.toml"]
        PipManager["pip package manager<br/>requirements.txt"]
    end
    
    subgraph "Environment Setup"
        VenvCreation["Virtual Environment<br/>Creation"]
        DepInstall["Dependency Installation<br/>sd-scripts submodule"]
        Validation["Environment Validation<br/>validate_requirements.py"]
    end
    
    subgraph "Launch Scripts"
        WindowsGUI["gui.bat"]
        LinuxGUI["gui.sh"]
        PSGUI["gui.ps1"]
    end
    
    subgraph "Core Entry"
        KohyaGui["kohya_gui.py"]
    end
    
    WindowsSetup --> PipManager
    LinuxSetup --> PipManager
    RunPodSetup --> PipManager
    
    PipManager --> VenvCreation
    VenvCreation --> DepInstall
    DepInstall --> Validation
    
    Validation --> WindowsGUI
    Validation --> LinuxGUI
    Validation --> PSGUI
    
    WindowsGUI --> KohyaGui
    LinuxGUI --> KohyaGui
    PSGUI --> KohyaGui
    
    style WindowsSetup fill:#ffffff
    style LinuxSetup fill:#ffffff
    style PipManager fill:#ffffff
    style KohyaGui fill:#ffffff
```

Sources: [setup.sh:1-47](), [setup.bat:1-30](), [gui.sh:1-138](), [gui.bat:1-31](), [setup/validate_requirements.py:1-186]()

## Platform Support Matrix

The kohya_ss system provides comprehensive cross-platform support with platform-specific setup scripts and launch mechanisms. The system requires Python version >= 3.10.9 and < 3.13.0 [setup/setup_common.py:13-14]().

| Platform | Setup Script | Launch Script | Hardware Target | Documentation |
|----------|-------------|---------------|-----------------|---------------|
| Windows | `setup.bat` | `gui.bat`, `gui.ps1` | CUDA, XPU | [Windows Installation](#2.1) |
| Linux | `setup.sh` | `gui.sh` | CUDA, ROCm, XPU | [Linux and macOS Installation](#2.2) |
| macOS | `setup.sh` | `gui.sh` | MPS (Apple Silicon) | [Linux and macOS Installation](#2.2) |
| RunPod | `setup-runpod.sh` | `gui.sh` | CUDA (NVIDIA) | [RunPod Installation](#2.3) |
| Docker | `Dockerfile` | `docker-compose` | Containerized | [Docker Deployment](#2.4) |

Sources: [setup.sh:70-92](), [setup/setup_common.py:32-55](), [setup/validate_requirements.py:40-66]()

## Hardware and Dependency Management

The installation process dynamically selects requirement files based on the detected hardware and operating system. This is handled primarily by `gui.sh` for POSIX and `setup/setup_windows.py` for Windows.

### Requirement Selection Logic

```mermaid
graph TD
    Start["Launch Setup/GUI"] --> OS{Check OS}
    OS -- "Darwin (macOS)" --> Arch{Check Arch}
    Arch -- "arm64" --> MacOSArm["requirements_macos_arm64.txt"]
    Arch -- "amd64" --> MacOSAmd["requirements_macos_amd64.txt"]
    
    OS -- "Linux" --> Env{Check Env}
    Env -- "RunPod" --> RunPodReq["requirements_runpod.txt"]
    Env -- "Standard" --> Toolkit{Detect Toolkit}
    Toolkit -- "nVidia" --> LinuxNV["requirements_linux.txt"]
    Toolkit -- "AMD (ROCm)" --> LinuxROCm["requirements_linux_rocm.txt"]
    Toolkit -- "Intel (XPU)" --> LinuxIPEX["requirements_ipex_xpu.txt"]
    
    OS -- "Windows" --> WinReq["requirements_pytorch_windows.txt"]
    
    style Start fill:#ffffff
    style OS fill:#ffffff
    style WinReq fill:#ffffff
```

Sources: [gui.sh:73-95](), [setup/setup_common.py:18-29](), [setup/setup_windows.py:125-129](), [setup/validate_requirements.py:40-66]()

### Specialized Dependencies

| Component | Version | Purpose |
|-----------|---------|---------|
| `bitsandbytes` | 0.44.0+ | 8-bit optimization; Windows requires specific DLL syncing [setup/setup_windows.py:57-110]() |
| `cudnn` | 8.9.5.29 | Optional high-performance library for NVIDIA GPUs [setup/setup_windows.py:18-55]() |
| `xformers` | 0.0.28+ | Memory-efficient attention [requirements_runpod.txt:4]() |
| `triton` | 2.1.0 | Optional Windows training optimization (Experimental) [setup/setup_windows.py:179-186]() |

## Environment Validation System

Before execution, the system performs a multi-stage validation via `validate_requirements.py` and `setup_common.py`. This ensures the environment is capable of running the training scripts.

### Validation Flow

1.  **Path Check**: Verifies the installation path does not contain spaces, which can break certain backend scripts [setup/validate_requirements.py:24-38]().
2.  **Python Check**: Ensures the Python version is within the supported range (3.10.x - 3.12.x) [setup/setup_common.py:32-55]().
3.  **Hardware Detection**: Checks for `nvidia-smi`, `rocminfo`, or Intel OneAPI indicators to identify the GPU backend [setup/validate_requirements.py:40-66]().
4.  **Torch Backend**: Validates that PyTorch can successfully initialize the detected hardware (CUDA, ROCm, XPU, or MPS) [setup/validate_requirements.py:69-114]().

Sources: [setup/validate_requirements.py:172-186](), [setup/setup_common.py:13-14]()

## Configuration and Launch

Once installed, the GUI is typically launched via platform-specific wrappers that handle virtual environment activation and library pathing.

### GUI Launch Scripts

| Script | Purpose |
|--------|---------|
| `gui.bat` / `gui.ps1` | Activates `venv`, adds `torch/lib` to `PATH`, and executes `kohya_gui.py` [gui.bat:1-31](), [gui.ps1:1-23](). |
| `gui.sh` | Detects `venv` or `conda`, sets `LD_LIBRARY_PATH` (crucial for WSL2/Linux), and launches the GUI with correct requirement flags [gui.sh:13-138](). |

### Startup Command Customization
The system allows overriding the startup command (e.g., using `ipexrun` for Intel XPU optimization) and passing arguments directly to the Gradio interface [gui.sh:119-138]().

Sources: [gui.sh:45-56](), [gui.bat:14-16](), [gui.ps1:13-23]()

---

