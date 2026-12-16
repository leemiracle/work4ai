# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.python-version](.python-version)
- [.release](.release)
- [README.md](README.md)
- [assets/js/info_tooltip.js](assets/js/info_tooltip.js)
- [assets/style.css](assets/style.css)
- [kohya_gui.py](kohya_gui.py)
- [kohya_gui/offline_assets.py](kohya_gui/offline_assets.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [test/test_allowed_paths.py](test/test_allowed_paths.py)
- [tests/test_gradio_pin_policy.py](tests/test_gradio_pin_policy.py)
- [tests/test_info_tooltip_gradio6.py](tests/test_info_tooltip_gradio6.py)
- [tests/test_offline_gui_assets.py](tests/test_offline_gui_assets.py)
- [uv.lock](uv.lock)

</details>



This document provides a comprehensive introduction to the Kohya_ss repository, a user-friendly graphical interface for training and fine-tuning diffusion models. It explains the purpose, architecture, and core components of the system, offering a high-level understanding of how the GUI acts as an adapter for underlying training scripts.

## Purpose and Core Features

Kohya_ss is a Gradio-based GUI that wraps Kohya's Stable Diffusion training scripts (`sd-scripts`), providing an accessible interface for complex model training operations [README.md:8-12](). The project serves as a parameter-to-CLI adapter, automatically generating the command-line interface (CLI) commands required to execute backend scripts [README.md:14-16]().

### Supported Architectures and Methods
The GUI supports a wide range of diffusion model architectures and training methodologies:
- **Model Architectures:** Stable Diffusion 1.5/2.x, SDXL, SD3, Flux.1, Lumina Image 2.0, Anima, and HunyuanImage-2.1 [README.md:18-18]().
- **Training Methods:** LoRA (including LoHa, LoKr, and LyCORIS), DreamBooth, Fine-tuning, Textual Inversion, and LECO (concept erasure) [README.md:17-19]().
- **Optimizations:** Support for advanced optimizers like Prodigy, DAdaptation, and Lion, as well as memory-efficient techniques like FP8 training and block swapping for Flux models [requirements.txt:7-27](), [pyproject.toml:11-56]().

Sources: [README.md:8-19](), [requirements.txt:7-27]()

## System Architecture

### High-Level Component Overview

The following diagram illustrates the main components of the Kohya_ss system and how the Gradio interface orchestrates various training tabs and utility modules.

**System Entrypoint and Tab Orchestration**
```mermaid
graph TD
    subgraph "Frontend (Gradio UI)"
        kohya_gui["kohya_gui.py"]
        dreambooth_tab["dreambooth_gui.py:dreambooth_tab"]
        lora_tab["lora_gui.py:lora_tab"]
        ti_tab["textual_inversion_gui.py:ti_tab"]
        finetune_tab["finetune_gui.py:finetune_tab"]
        leco_tab["leco_gui.py:leco_tab"]
        utilities_tab["kohya_gui/utilities.py:utilities_tab"]
    end

    subgraph "Backend (sd-scripts Submodule)"
        train_db["sd-scripts/train_db.py"]
        train_network["sd-scripts/train_network.py"]
        train_ti["sd-scripts/train_textual_inversion.py"]
        fine_tune["sd-scripts/fine_tune.py"]
    end

    kohya_gui --> dreambooth_tab
    kohya_gui --> lora_tab
    kohya_gui --> ti_tab
    kohya_gui --> finetune_tab
    kohya_gui --> leco_tab
    kohya_gui --> utilities_tab

    dreambooth_tab -- "CLI Generation" --> train_db
    lora_tab -- "CLI Generation" --> train_network
    ti_tab -- "CLI Generation" --> train_ti
    finetune_tab -- "CLI Generation" --> fine_tune
```
Sources: [kohya_gui.py:17-25](), [kohya_gui.py:81-113](), [README.md:10-12]()

### Parameter and Configuration Data Flow

The system uses a dual-configuration approach: Gradio state for the UI and `config.toml` for persistent defaults.

```mermaid
flowchart TD
    subgraph "Configuration Management"
        config_toml["config.toml (Persistent Defaults)"]
        KohyaSSGUIConfig["class KohyaSSGUIConfig"]
        GUIState["Gradio Component State"]
    end

    subgraph "Execution Pipeline"
        CommandExecutor["CommandExecutor (Subprocess)"]
        Accelerate["accelerate launch"]
        SDScripts["sd-scripts/*.py"]
    end

    config_toml --> KohyaSSGUIConfig
    KohyaSSGUIConfig --> kohya_gui["kohya_gui.py"]
    kohya_gui --> GUIState
    GUIState -- "Build Arguments" --> CommandExecutor
    CommandExecutor --> Accelerate
    Accelerate --> SDScripts
```
Sources: [kohya_gui.py:144-148](), [kohya_gui.py:156-164](), [README.md:124-130]()

## Offline and Air-Gapped Operation

A key architectural feature of the GUI is its ability to run in offline environments after the initial installation. The system includes logic to patch Gradio assets to prevent calls to external CDNs.

- **Offline Theme:** The `build_offline_theme()` function configures Gradio to use local/system fonts (e.g., IBM Plex Sans) instead of fetching from Google Fonts [kohya_gui/offline_assets.py:52-67]().
- **HTML Patching:** The `rewrite_html_for_offline()` function strips remote script tags (like `cdnjs` for `iframe-resizer`) and injects vendored local versions [kohya_gui/offline_assets.py:105-130]().
- **README Sanitization:** The `sanitize_readme_for_about()` function removes remote badges and images from the Markdown displayed in the "About" tab to prevent tracking or loading failures in air-gapped setups [kohya_gui/offline_assets.py:91-97]().

Sources: [kohya_gui/offline_assets.py:1-157](), [kohya_gui.py:32-36]()

## Core Dependencies

The project relies on a modern Python stack (3.10 to 3.11) with the following primary dependencies:

| Category | Key Packages | Version (approx) | Purpose |
| :--- | :--- | :--- | :--- |
| **Framework** | `gradio` | 6.17.3 | GUI Framework [pyproject.toml:18]() |
| **Training Core** | `accelerate` | ≥ 1.7.0 | Distributed training/GPU orchestration [pyproject.toml:8]() |
| | `diffusers` | 0.32.2 | Diffusion model primitives [pyproject.toml:13]() |
| | `transformers` | 4.54.1 | Tokenizers and text encoders [pyproject.toml:52]() |
| **Optimization** | `bitsandbytes` | ≥ 0.45.0 | 8-bit quantization support [pyproject.toml:11]() |
| | `xformers` | ≥ 0.0.30 | Efficient attention kernels [pyproject.toml:56]() |
| **Specialized** | `lycoris-lora` | 3.2.0.post2 | LyCORIS algorithm support [pyproject.toml:25]() |
| | `prodigyopt` | 1.1.2 | Prodigy optimizer [pyproject.toml:34]() |

Sources: [pyproject.toml:6-57](), [requirements.txt:1-41]()

## Execution Environment

The GUI supports multiple installation and execution lifecycles:
- **Local:** Managed via `uv` or `pip`. `uv` is recommended for faster dependency isolation [README.md:66-82]().
- **Cloud:** Support for RunPod, Colab, and Novita via specialized setup scripts [README.md:83-109]().
- **Containerized:** A multi-stage Docker deployment using `docker-compose.yaml` [README.md:109-109]().

Sources: [README.md:56-110](), [.python-version:1-1]()

---

# Page: Installation and Setup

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

# Page: Windows Installation

# Windows Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config_files/accelerate/runpod.yaml](config_files/accelerate/runpod.yaml)
- [docs/Installation/pip_linux.md](docs/Installation/pip_linux.md)
- [docs/Installation/pip_windows.md](docs/Installation/pip_windows.md)
- [docs/Installation/uv_linux.md](docs/Installation/uv_linux.md)
- [docs/Installation/uv_windows.md](docs/Installation/uv_windows.md)
- [docs/installation_docker.md](docs/installation_docker.md)
- [docs/installation_novita.md](docs/installation_novita.md)
- [docs/installation_runpod.md](docs/installation_runpod.md)
- [docs/troubleshooting_tesla_v100.md](docs/troubleshooting_tesla_v100.md)
- [gui.bat](gui.bat)
- [gui.ps1](gui.ps1)
- [requirements_linux.txt](requirements_linux.txt)
- [requirements_macos_amd64.txt](requirements_macos_amd64.txt)
- [requirements_macos_arm64.txt](requirements_macos_arm64.txt)
- [requirements_pytorch_windows.txt](requirements_pytorch_windows.txt)
- [requirements_runpod.txt](requirements_runpod.txt)
- [requirements_windows.txt](requirements_windows.txt)
- [setup-runpod.sh](setup-runpod.sh)
- [setup.bat](setup.bat)
- [setup.ps1](setup.ps1)
- [setup/setup_common.py](setup/setup_common.py)
- [setup/setup_linux.py](setup/setup_linux.py)
- [setup/setup_runpod.py](setup/setup_runpod.py)
- [setup/setup_windows.py](setup/setup_windows.py)
- [setup/validate_requirements.py](setup/validate_requirements.py)
- [tests/test_headless_recommendation.py](tests/test_headless_recommendation.py)

</details>



This document covers the Windows-specific installation process for the kohya_ss GUI system, including setup scripts, dependency management, and Windows-specific configurations. For installation on other platforms, see [Linux and macOS Installation](#2.2). For cloud deployment options, see [RunPod Installation](#2.3) and [Docker Deployment](#2.4).

## Installation Overview

The Windows installation process uses a series of batch scripts and PowerShell scripts to create a virtual environment, install dependencies, and configure the system for GPU acceleration. The installation supports both traditional `pip`-based dependency management and modern `uv` package management.

### Installation Flow

```mermaid
graph TB
    User[User] --> SetupBat["setup.bat"]
    User --> SetupPs1["setup.ps1"]
    
    SetupBat --> VenvCheck["Virtual Environment Check"]
    SetupPs1 --> VenvCheck
    
    VenvCheck --> CreateVenv["python -m venv venv"]
    VenvCheck --> ActivateVenv["call venv/Scripts/activate.bat"]
    
    CreateVenv --> InstallSetuptools["pip install setuptools"]
    ActivateVenv --> InstallSetuptools
    
    InstallSetuptools --> SetupWindowsPy["setup_windows.py"]
    
    SetupWindowsPy --> MainMenu["main_menu()"]
    MainMenu --> InstallKohya["install_kohya_ss_torch2()"]
    MainMenu --> OptionalCudnn["cudnn_install()"]
    MainMenu --> OptionalBitsandbytes["install_bitsandbytes_*()"]
    MainMenu --> OptionalTriton["install_triton_2_1_0()"]
    MainMenu --> ConfigAccelerate["accelerate config default"]
    
    InstallKohya --> CheckRepo["check_repo_version()"]
    CheckRepo --> CheckPython["check_python_version()"]
    CheckPython --> UpdateSubmodule["update_submodule()"]
    UpdateSubmodule --> InstallPip["install('pip')"]
    InstallPip --> InstallPytorch["install_requirements_inbulk('requirements_pytorch_windows.txt')"]
```

Sources: [setup.bat:3-26](), [setup/setup_windows.py:188-259](), [setup/setup_windows.py:112-142]()

## Setup Scripts

### Primary Setup Entry Points

The Windows installation provides two main entry points for the `pip` method:

| Script | Purpose | Implementation Detail |
|--------|---------|-----------------------|
| `setup.bat` | Standard Batch entry point | Detects double-click vs CLI via `%cmdcmdline%` [setup.bat:19-26]() |
| `setup.ps1` | PowerShell entry point | Uses `Start-Process` to run Python [setup.ps1:17]() |

### Setup Script Architecture

```mermaid
graph LR
    subgraph "Entry Scripts"
        SetupBat["setup.bat"]
        SetupPs1["setup.ps1"]
        GuiBat["gui.bat"]
        GuiPs1["gui.ps1"]
    end
    
    subgraph "Python Logic"
        SetupWindowsPy["setup_windows.py"]
        SetupCommonPy["setup_common.py"]
    end
    
    subgraph "Virtual Environment"
        VenvDir["venv/"]
        VenvActivate["venv/Scripts/activate.bat"]
    end
    
    subgraph "Requirements Files"
        ReqPytorch["requirements_pytorch_windows.txt"]
        ReqWindows["requirements_windows.txt"]
        ReqBase["requirements.txt"]
    end
    
    SetupBat --> VenvActivate
    VenvActivate --> SetupWindowsPy
    SetupWindowsPy --> SetupCommonPy
    SetupWindowsPy --> ReqPytorch
    ReqPytorch --> ReqWindows
    ReqWindows --> ReqBase
    
    GuiBat --> VenvActivate
    GuiPs1 --> VenvActivate
```

Sources: [setup.bat:14-25](), [setup/setup_windows.py:112-142](), [requirements_pytorch_windows.txt:1-13](), [requirements_windows.txt:1-13]()

### Interactive Setup Menu

The `setup_windows.py` script provides an interactive menu system:

```mermaid
graph TD
    MainMenu["main_menu()"] --> Choice1["1. Install kohya_ss GUI"]
    MainMenu --> Choice2["2. Install CuDNN files"]
    MainMenu --> Choice3["3. Install Triton 2.1.0"]
    MainMenu --> Choice4["4. Install bitsandbytes versions"]
    MainMenu --> Choice5["5. Configure Accelerate"]
    
    Choice1 --> InstallKohya["install_kohya_ss_torch2()"]
    Choice2 --> CudnnInstall["cudnn_install()"]
    Choice3 --> TritonInstall["install_triton_2_1_0()"]
    Choice4 --> BitsMenu["Submenu for 0.35.0, 0.40.1, 0.41.1, 0.41.2"]
```

Sources: [setup/setup_windows.py:188-259]()

## Windows-Specific Dependencies

### PyTorch and Hardware Support

The Windows installation targets CUDA 12.4 by default via specialized requirement files:

- **PyTorch**: `torch==2.5.0+cu124` and `torchvision==0.20.0+cu124` [requirements_pytorch_windows.txt:2-3]()
- **Index URL**: `https://download.pytorch.org/whl/cu124` [requirements_pytorch_windows.txt:1]()
- **Xformers**: `xformers==0.0.28.post2` [requirements_pytorch_windows.txt:4]()

### Windows-Specific Package Handling

#### CUDNN Installation

The `cudnn_install()` function automates the placement of NVIDIA CUDNN DLLs into the PyTorch library directory:

1. Installs `nvidia-cudnn-cu11==8.9.5.29` via pip [setup/setup_windows.py:19-24]().
2. Locates source DLLs in `venv\Lib\site-packages\nvidia\cudnn\bin` [setup/setup_windows.py:27-32]().
3. Copies DLLs to the `torch\lib` directory, which is retrieved via `sysconfig.get_paths()["purelib"]` [setup/setup_windows.py:33-50]().

#### Bitsandbytes Syncing

For `bitsandbytes` version 0.35.0, the script performs a manual sync of Windows-specific binaries:

```mermaid
graph LR
    SourceDir["bitsandbytes_windows/"] --> SyncFunc["sync_bits_and_bytes_files()"]
    SyncFunc --> DestBase["site-packages/bitsandbytes/"]
    
    subgraph "File Routing"
        MainPy["main.py, paths.py"] --> CudaSetup["cuda_setup/"]
        DLLs["*.dll, *.so"] --> BaseDir["bitsandbytes/ root"]
    end
```

Sources: [setup/setup_windows.py:57-110](), [setup/setup_windows.py:144-149]()

## GUI Launch System

### GUI Launcher Scripts

The GUI is launched via `gui.bat` or `gui.ps1`. These scripts ensure the environment is correctly configured before execution:

1. **Venv Activation**: Calls `.\venv\Scripts\activate.bat` [gui.bat:9]().
2. **Pip Maintenance**: Updates pip to the latest version [gui.bat:12]().
3. **PATH Injection**: Appends the `torch\lib` directory to the system PATH to ensure DLLs are discoverable [gui.bat:14](), [gui.ps1:13]().
4. **Execution**: Runs `python.exe kohya_gui.py` with passed arguments [gui.bat:25-29](), [gui.ps1:23]().

### PowerShell Parameter Handling

The `gui.ps1` script supports a `gui_parameters.txt` file for persistent CLI arguments:

- It reads the file, splits content by spaces, and filters out comments starting with `#` [gui.ps1:18-20]().
- Combined arguments are passed to the final Python call [gui.ps1:21-23]().

## Installation Function Details

### Core Setup Logic

The `install_kohya_ss_torch2()` function implements the primary provisioning sequence:

1. **Version Validation**: Checks Python version (must be >= 3.10.9 and < 3.13.0) [setup_common.py:13-14](), [setup_common.py:43-48]().
2. **Submodule Initialization**: Runs `git submodule update --init --recursive` [setup_common.py:63]().
3. **Requirement Installation**: Uses `install_requirements_inbulk()` to process `requirements_pytorch_windows.txt` [setup/setup_windows.py:125-129]().
4. **Acceleration Config**: Executes `accelerate config default` to set up the default training environment [setup/setup_windows.py:141]().

## Troubleshooting

### Common Windows Issues

1. **Path with Spaces**: The `check_path_with_space()` function in `validate_requirements.py` will raise a `RuntimeError` if the installation path contains spaces, as this breaks many training scripts [setup/validate_requirements.py:24-37]().
2. **Toolkit Detection**: The system uses `shutil.which("nvidia-smi")` and checks `C:\Windows\System32\nvidia-smi.exe` to detect NVIDIA hardware [setup/validate_requirements.py:43-50]().
3. **DLL Discovery**: If training fails to find CUDA libraries, ensure `gui.bat` was used to launch the app, as it injects the necessary paths into `%PATH%` [gui.bat:14]().

Sources: [setup/validate_requirements.py:24-50](), [gui.bat:14](), [setup_common.py:32-55]()

---

# Page: Linux and macOS Installation

# Linux and macOS Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Installation/pip_linux.md](docs/Installation/pip_linux.md)
- [docs/Installation/pip_windows.md](docs/Installation/pip_windows.md)
- [docs/Installation/uv_linux.md](docs/Installation/uv_linux.md)
- [docs/Installation/uv_windows.md](docs/Installation/uv_windows.md)
- [docs/installation_docker.md](docs/installation_docker.md)
- [docs/installation_novita.md](docs/installation_novita.md)
- [docs/installation_runpod.md](docs/installation_runpod.md)
- [docs/troubleshooting_tesla_v100.md](docs/troubleshooting_tesla_v100.md)
- [gui-uv.bat](gui-uv.bat)
- [gui-uv.sh](gui-uv.sh)
- [gui.sh](gui.sh)
- [kohya_ss_colab.ipynb](kohya_ss_colab.ipynb)
- [requirements_ipex_xpu.txt](requirements_ipex_xpu.txt)
- [requirements_linux.txt](requirements_linux.txt)
- [requirements_linux_ipex.txt](requirements_linux_ipex.txt)
- [requirements_linux_rocm.txt](requirements_linux_rocm.txt)
- [requirements_macos_amd64.txt](requirements_macos_amd64.txt)
- [requirements_macos_arm64.txt](requirements_macos_arm64.txt)
- [requirements_pytorch_windows.txt](requirements_pytorch_windows.txt)
- [requirements_runpod.txt](requirements_runpod.txt)
- [requirements_windows.txt](requirements_windows.txt)
- [setup.sh](setup.sh)
- [setup/setup_common.py](setup/setup_common.py)
- [setup/setup_linux.py](setup/setup_linux.py)
- [setup/setup_runpod.py](setup/setup_runpod.py)
- [setup/setup_windows.py](setup/setup_windows.py)
- [setup/validate_requirements.py](setup/validate_requirements.py)
- [tests/test_headless_recommendation.py](tests/test_headless_recommendation.py)

</details>



This document covers the installation process for kohya_ss on Unix-like systems (Linux and macOS). It includes both traditional pip-based installation and modern uv-based package management approaches, hardware-specific configurations, and environment setup procedures.

For Windows installation, see [Windows Installation](). For cloud-specific setups, see [RunPod Installation]() and [Docker Deployment]().

## Installation Overview

The kohya_ss installation system provides comprehensive cross-platform support through shell scripts that handle package management, hardware detection, and environment configuration. The installation process supports both traditional pip/venv workflows and modern uv-based package management.

### Installation Flow Architecture

```mermaid
graph TD
    SetupScript["setup.sh"] --> PythonDetection["get_python_command()"]
    SetupScript --> StorageCheck["check_storage_space()"]
    SetupScript --> GitUpdate["update_submodule()"]
    SetupScript --> InstallDeps["install_python_dependencies()"]
    SetupScript --> ConfigAccel["configure_accelerate()"]
    
    InstallDeps --> HardwareDetection["Hardware Detection"]
    HardwareDetection --> RequirementsSelection["Requirements File Selection"]
    
    RequirementsSelection --> LinuxReqs["requirements_linux.txt"]
    RequirementsSelection --> MacOSARM["requirements_macos_arm64.txt"]
    RequirementsSelection --> MacOSIntel["requirements_macos_amd64.txt"]
    RequirementsSelection --> ROCmReqs["requirements_linux_rocm.txt"]
    RequirementsSelection --> IPEXReqs["requirements_ipex_xpu.txt"]
    RequirementsSelection --> RunPodReqs["requirements_runpod.txt"]
    
    ConfigAccel --> HFCache["$HF_HOME/accelerate/default_config.yaml"]
    ConfigAccel --> XDGCache["$XDG_CACHE_HOME/huggingface/accelerate/"]
    ConfigAccel --> HomeCache["$HOME/.cache/huggingface/accelerate/"]
    
    GuiScript["gui.sh"] --> EnvActivation["Environment Activation"]
    EnvActivation --> CondaEnv["Conda Environment"]
    EnvActivation --> VenvEnv["venv/bin/activate"]
    EnvActivation --> KohyaLaunch["kohya_gui.py"]
```
Sources: [setup.sh:1-173](), [setup.sh:202-231](), [gui.sh:45-56](), [setup/setup_common.py:58-86]()

## Package Management Options

### Traditional pip/venv Installation

The traditional installation method uses Python's built-in `venv` module and pip package manager via `setup.sh` [setup.sh:202-228](). It targets specific Python versions, preferring 3.11 or 3.10 [setup.sh:5-15]().

```bash
./setup.sh
```

### Modern uv Installation

The modern installation method uses Astral's `uv` package manager for faster dependency resolution. The `gui-uv.sh` script handles automatic `uv` installation if not found [gui-uv.sh:39-48]().

```bash
./gui-uv.sh
```

### Package Management Comparison

| Feature | Traditional (pip/venv) | Modern (uv) |
|---------|----------------------|-------------|
| Configuration File | `requirements_*.txt` | `pyproject.toml` |
| Execution Script | `setup.sh` / `gui.sh` | `gui-uv.sh` |
| Environment Dir | `venv/` | `.venv/` |
| Python Version Support | `3.10.9` to `<3.13.0` | `3.10.9` to `<3.13.0` |

Sources: [setup/setup_common.py:13-14](), [gui-uv.sh:2-26](), [setup.sh:5-15]()

## Hardware-Specific Configuration

### Hardware Detection and Requirements Selection

The system utilizes a multi-stage detection process to select the appropriate requirement files.

```mermaid
graph LR
    HardwareDetection["detect_toolkit()"] --> NVIDIAPath["nvidia-smi check"]
    HardwareDetection --> AMDPath["rocminfo check"]
    HardwareDetection --> IntelPath["--use-ipex flag / sycl-ls"]
    HardwareDetection --> RunPodPath["RUNPOD_POD_ID check"]
    
    NVIDIAPath --> LinuxReqs["requirements_linux.txt"]
    AMDPath --> ROCmReqs["requirements_linux_rocm.txt"]
    IntelPath --> IPEXReqs["requirements_ipex_xpu.txt"]
    RunPodPath --> RunPodReqs["requirements_runpod.txt"]
    
    LinuxReqs --> PyTorchCUDA["PyTorch 2.7.0+cu128"]
    ROCmReqs --> PyTorchROCm["PyTorch ROCm Support"]
    IPEXReqs --> PyTorchXPU["Native PyTorch XPU"]
```
Sources: [setup/validate_requirements.py:40-66](), [gui.sh:73-95](), [requirements_linux.txt:1-14](), [setup/setup_common.py:18-29]()

### NVIDIA GPU Configuration
Detected via `nvidia-smi` [setup/validate_requirements.py:44-50]().
- **Primary Backend**: CUDA 12.8 [requirements_linux.txt:4]().
- **Optimizations**: `xformers>=0.0.30`, `bitsandbytes>=0.45.0` [requirements_linux.txt:6-8]().

### AMD GPU Configuration (ROCm)
Detected via `rocminfo` [setup/validate_requirements.py:52-54]().
- **Requirement File**: `requirements_linux_rocm.txt` [gui.sh:88]().

### Intel GPU Configuration (XPU)
Intel Arc and Data Center GPUs use native PyTorch XPU support. Historically triggered by the `--use-ipex` flag [setup/setup_common.py:22-29]().
- **Requirement File**: `requirements_ipex_xpu.txt` [setup/setup_common.py:19]().
- **Environment Tuning**: The `gui.sh` script exports several SYCL and XPU variables to optimize performance [gui.sh:107-118]().

## Platform-Specific Setup

### Linux Distribution Support
`setup.sh` contains logic to detect distributions like Ubuntu, Fedora, Arch, and OpenSUSE to provide tailored instructions for system dependencies like `python3-tk` [setup.sh:112-157]().

### macOS Configuration
macOS installation distinguishes between Apple Silicon (M1/M2/M3) and Intel-based Macs.
- **Apple Silicon**: Uses `requirements_macos_arm64.txt` [gui.sh:76](). Includes `tensorflow-metal` for acceleration [requirements_macos_arm64.txt:6]().
- **Intel Mac**: Uses `requirements_macos_amd64.txt` [gui.sh:78]().

## Environment Setup and Validation

### Validation System
The `setup/validate_requirements.py` script performs critical environment checks:
- **Path Spaces**: Detects if the installation path contains spaces, which is unsupported [setup/validate_requirements.py:24-38]().
- **Toolkit Detection**: Identifies NVIDIA, AMD, or Intel hardware [setup/validate_requirements.py:40-66]().
- **Torch Verification**: Validates the Torch backend (CUDA, ROCm, XPU, or MPS) [setup/validate_requirements.py:69-123]().

### Environment Variables
The launch scripts manage library paths and hardware-specific flags:
- **WSL2**: Automatically sets `LD_LIBRARY_PATH` to `/usr/lib/wsl/lib/` if detected [gui.sh:14-24]().
- **Sudo Handling**: Preserves `LD_LIBRARY_PATH` when running with sudo [gui.sh:34-37]().

## GUI Launch Process

### Launch Flow Architecture

```mermaid
graph TD
    Launcher["gui.sh / gui-uv.sh"] --> Submodule["git submodule update"]
    Submodule --> EnvAct["Activate venv or .venv"]
    EnvAct --> ReqSelect["Determine requirements_*.txt"]
    ReqSelect --> PythonExec["python kohya_gui.py"]
    
    PythonExec --> ArgPass["Pass --requirements and CLI args"]
```
Sources: [gui.sh:45-138](), [gui-uv.sh:2-56](), [gui-uv.sh:90-91]()

### Execution Lifecycle
1. **Directory Context**: Changes to the script directory [gui.sh:40-43]().
2. **Environment Activation**: Checks for Conda or a local `venv` [gui.sh:46-56]().
3. **Hardware-Requirement Mapping**: Selects the correct `.txt` file based on `OSTYPE` and hardware flags [gui.sh:73-95]().
4. **Subprocess Launch**: Executes `kohya_gui.py` with the selected requirements file and any user-provided arguments [gui.sh:138]().

Sources: [gui.sh:1-138](), [setup/validate_requirements.py:1-186](), [setup/setup_common.py:1-195]()

---

# Page: RunPod Installation

# RunPod Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [setup.sh](setup.sh)
- [setup/setup_common.py](setup/setup_common.py)
- [setup/setup_linux.py](setup/setup_linux.py)
- [setup/setup_runpod.py](setup/setup_runpod.py)
- [setup/setup_windows.py](setup/setup_windows.py)
- [setup/validate_requirements.py](setup/validate_requirements.py)

</details>



This page provides detailed technical documentation for deploying the Kohya_ss system on RunPod cloud infrastructure. RunPod environments require specialized handling for GPU optimization, library symlinking, and automated configuration of the `accelerate` backend.

## Environment Detection and Lifecycle

The codebase uses environment variable detection to trigger RunPod-specific logic during both setup and execution. The system identifies a RunPod environment if either `RUNPOD_POD_ID` or `RUNPOD_API_KEY` is present in the environment [setup.sh:61-63](), [gui.sh:28-30]().

### RunPod Execution Flow
```mermaid
sequenceDiagram
    participant User
    participant Shell as setup.sh / gui.sh
    participant Python as setup_runpod.py
    participant HF as Accelerate Config

    User->>Shell: Executes script
    Shell->>Shell: env_var_exists RUNPOD_POD_ID
    Note over Shell: Sets RUNPOD=true
    Shell->>Python: Launch with --platform-requirements-file requirements_runpod.txt
    Python->>Python: install_requirements_inbulk()
    Python->>HF: configure_accelerate()
    HF->>HF: Copy runpod.yaml to /root/.cache/
    Python-->>User: Setup Complete
```
Sources: [setup.sh:61-63](), [gui.sh:28-30](), [setup/setup_runpod.py:15-26](), [setup/setup_runpod.py:87-95]()

## Specialized Setup Components

### 1. RunPod Requirements (`requirements_runpod.txt`)
Unlike standard Linux installations, the RunPod environment uses a specific set of pinned dependencies optimized for the typical RunPod CUDA 12.4 stack. This includes `torch==2.5.0+cu124`, `xformers==0.0.28.post2`, and specific `tensorrt` packages for hardware acceleration [requirements_runpod.txt:1-11]().

### 2. Automated Accelerate Configuration
The `configure_accelerate` function in `setup_runpod.py` bypasses the interactive `accelerate config` prompt by forcefully placing a pre-defined configuration file [setup/setup_runpod.py:15-26]().

- **Source**: `setup/config_files/accelerate/runpod.yaml`
- **Destination**: `/root/.cache/huggingface/accelerate/default_config.yaml`

### 3. System Provisioning
The `setup_environment` function handles the low-level Debian-based provisioning required for the GUI and virtual environments [setup/setup_runpod.py:29-48]():
- Updates `apt` repositories.
- Installs `python3-tk` (required for Gradio/Tkinter interactions).
- Installs `python3.10-venv` for isolated dependency management.

Sources: [requirements_runpod.txt:1-14](), [setup/setup_runpod.py:15-48]()

## Code Entity Mapping

The following diagram maps the natural language setup steps to the specific Python functions and shell logic responsible for execution.

```mermaid
flowchart LR
    subgraph "System Provisioning"
        A["apt install"] -- "Implemented in" --> B["setup_environment()"]
    end

    subgraph "Dependency Management"
        C["requirements_runpod.txt"] -- "Processed by" --> D["install_requirements_inbulk()"]
        D -- "Defined in" --> E["setup_common.py"]
    end

    subgraph "Hardware Optimization"
        F["runpod.yaml"] -- "Deployed by" --> G["configure_accelerate()"]
        H["TensorRT/ONNX"] -- "Included in" --> C
    end

    B --> G
    G --> D
```
Sources: [setup/setup_runpod.py:15-26](), [setup/setup_runpod.py:29-48](), [setup/setup_common.py:193-195](), [requirements_runpod.txt:10-11]()

## Implementation Details

### Directory Logic
On RunPod, the default installation directory is hardcoded to `/workspace/kohya_ss` within the shell scripts to ensure persistence across pod restarts if the `/workspace` volume is mounted [setup.sh:71-72]().

### Symlink Management
The `create_symlinks` function in the setup utility is used to ensure that critical shared libraries (like TensorRT or specific CUDA `.so` files) are correctly mapped into the environment's library path [setup.sh:176-199]().

### Launching the GUI
When `gui.sh` detects a RunPod environment, it automatically selects `requirements_runpod.txt` as the validation target for the `kohya_gui.py` entry point [gui.sh:92-94]().

```bash
# Example RunPod Launch Command
./gui.sh --share --headless
```
This execution triggers `kohya_gui.py` with the `--requirements` flag set to the RunPod-specific file [gui.sh:138]().

| Variable / Flag | Role | Source |
| :--- | :--- | :--- |
| `RUNPOD` | Boolean flag for environment state | [gui.sh:27-30]() |
| `REQUIREMENTS_FILE` | Path to `requirements_runpod.txt` | [gui.sh:93]() |
| `STARTUP_CMD` | Defaults to `python` | [gui.sh:133-136]() |

Sources: [setup.sh:71-72](), [setup.sh:176-199](), [gui.sh:92-94](), [gui.sh:138]()

## Manual Installation via CLI
For users not using the pre-built template, the manual path involves forcing the RunPod flags:

```bash
# Force RunPod installation even if detection fails
./setup.sh --runpod --skip-space-check
```

The `--runpod` flag ensures that `setup.sh` ignores standard Linux distro checks and proceeds with the `/workspace` pathing and RunPod requirement sets [setup.sh:41](), [setup.sh:71-72]().

Sources: [setup.sh:30-41](), [setup.sh:71-72]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.env](.env)
- [.hadolint.yml](.hadolint.yml)
- [Dockerfile](Dockerfile)
- [docker-compose.yaml](docker-compose.yaml)
- [setup/docker_setup.py](setup/docker_setup.py)

</details>



This document covers the Docker deployment method for the Kohya_ss GUI, which provides containerized deployment using Docker and Docker Compose. The Docker setup creates isolated environments with GPU support and automated dependency management via `uv`. For standard installation methods on Windows, Linux, or macOS, see [Installation and Setup](#2).

## Overview of Docker Deployment

Docker deployment for Kohya_ss consists of two services defined in `docker-compose.yaml`: the `kohya-ss-gui` service and the `tensorboard` service. The main container runs `kohya_gui.py` in headless mode, while TensorBoard provides training visualization.

### Docker Container Architecture

```mermaid
graph TB
    subgraph host["Host System"]
        nvidia_gpu["NVIDIA GPU"]
        host_storage["Host Storage"]
        docker_engine["Docker Engine"]
    end
    
    subgraph compose["docker-compose.yaml"]
        kohya_service["kohya-ss-gui service"]
        tensorboard_service["tensorboard service"]
    end
    
    subgraph kohya_container["kohya-ss-gui Container"]
        python311["python:3.11-slim-bookworm"]
        uv_venv["/venv (uv virtual env)"]
        kohya_gui_py["kohya_gui.py --headless"]
        cuda_128["CUDA 12.8"]
        dumb_init["dumb-init (PID 1)"]
    end
    
    subgraph tensorboard_container["tensorboard Container"]
        tensorflow_gpu["tensorflow/tensorflow:latest-gpu"]
        tensorboard_cmd["tensorboard --logdir=/app/logs"]
    end
    
    subgraph volumes["Volume Mounts"]
        app_models["./models:/app/models"]
        dataset_root["./dataset:/dataset"]
        dataset_outputs["./dataset/outputs:/app/outputs"]
        dataset_logs["./dataset/logs:/app/logs"]
        cache_config["./.cache/config:/app/config"]
    end
    
    docker_engine --> compose
    compose --> kohya_service
    compose --> tensorboard_service
    
    kohya_service --> kohya_container
    tensorboard_service --> tensorboard_container
    
    dumb_init --> kohya_gui_py
    python311 --> uv_venv
    uv_venv --> kohya_gui_py
    
    nvidia_gpu --> kohya_container
    nvidia_gpu --> tensorboard_container
    
    host_storage --> volumes
    volumes --> kohya_container
    volumes --> tensorboard_container
    
    kohya_container -- "Port 7860" --> gui_interface["Web UI Interface"]
    tensorboard_container -- "Port 6006" --> tensorboard_interface["TensorBoard Interface"]
```

Sources: [docker-compose.yaml:1-60](), [Dockerfile:1-180]()

## Docker Build Process

The `Dockerfile` implements a multi-stage build process for optimal image size and layer caching. It specifically targets CUDA 12.8 and uses `uv` for high-performance dependency management. [Dockerfile:9-105]()

### Multi-Stage Build Architecture

```mermaid
graph TB
    subgraph dockerfile_stages["Dockerfile Multi-Stage Build"]
        base_stage["base Stage"]
        build_stage["build Stage"]
        final_stage["final Stage"]
    end
    
    subgraph base_components["Base Stage Components"]
        python311_base["python:3.11-slim-bookworm"]
        cuda_keyring["cuda-keyring_1.1-1_all.deb"]
        cuda_nvcc["cuda-nvcc-12-8"]
        cuda_env["CUDA_HOME=/usr/local/cuda"]
    end
    
    subgraph build_components["Build Stage Components"]
        uv_binary["uv from ghcr.io/astral-sh/uv:latest"]
        torch_install["torch==2.7.0+cu128"]
        triton_install["triton>=3.1.0"]
        tensorflow_install["tensorflow>=2.16.1"]
        onnxruntime_install["onnxruntime-gpu==1.19.2"]
        uv_sync["uv sync --frozen --no-dev"]
        pillow_simd["pillow-simd (x86_64 only)"]
    end
    
    subgraph final_components["Final Stage Components"]
        user_1000["UID 1000 user"]
        dumb_init_entrypoint["dumb-init entrypoint"]
        venv_copy["COPY --from=build /venv /venv"]
        app_copy["COPY . /app"]
        volume_dataset["VOLUME /dataset"]
        expose_7860["EXPOSE 7860"]
    end
    
    base_stage --> build_stage
    build_stage --> final_stage
    
    base_stage --> base_components
    build_stage --> build_components
    final_stage --> final_components
    
    python311_base --> cuda_keyring
    cuda_keyring --> cuda_nvcc
    
    uv_binary --> torch_install
    torch_install --> uv_sync
    uv_sync --> pillow_simd
    
    venv_copy --> dumb_init_entrypoint
    app_copy --> volume_dataset
    volume_dataset --> expose_7860
```

Sources: [Dockerfile:9-180]()

### kohya-ss-gui Container

The main container runs the Kohya GUI web interface with the following configuration:

- **Base Image**: `python:3.11-slim-bookworm` [Dockerfile:9]()
- **CUDA Version**: 12.8 with `cuda-nvcc-12-8` package [Dockerfile:35-39]()
- **Python Environment**: `/venv` managed by `uv` package manager [Dockerfile:57-58]()
- **Entry Point**: `dumb-init` as PID 1 for proper signal handling [Dockerfile:164]()
- **Command**: `python3 kohya_gui.py --listen 0.0.0.0 --server_port 7860 --headless --noverify` [Dockerfile:165]()
- **User**: UID 1000 with group 0 for OpenShift compatibility [Dockerfile:123-125]()
- **Port**: 7860 exposed for web interface [Dockerfile:157]()

### tensorboard Container

The TensorBoard container provides training visualization:

- **Base Image**: `tensorflow/tensorflow:latest-gpu` [docker-compose.yaml:46]()
- **Command**: `tensorboard --logdir=/app/logs --bind_all` [docker-compose.yaml:52]()
- **Port**: Configurable via `TENSORBOARD_PORT` environment variable (default 6006) [docker-compose.yaml:49]()
- **Volume Access**: Shares `./dataset/logs:/app/logs` with main container [docker-compose.yaml:51]()

Sources: [docker-compose.yaml:1-60](), [Dockerfile:9-165]()

## Volume Structure

The Docker setup uses several volumes to persist data and share it between containers. The host paths are mapped to internal container paths to ensure that training artifacts and configurations survive container restarts. [docker-compose.yaml:21-35]()

| Host Path | Container Path | Purpose |
|-----------|---------------|---------|
| `./models` | `/app/models` | Store pre-trained models and trained outputs |
| `./dataset` | `/dataset` | Main dataset storage location |
| `./dataset/images` | `/app/data` | Training images |
| `./dataset/logs` | `/app/logs` | Training logs for TensorBoard |
| `./dataset/outputs` | `/app/outputs` | Generated models and outputs |
| `./dataset/regularization` | `/app/regularization` | Regularization images |
| `./.cache/config` | `/app/config` | Configuration files |
| `./.cache/user` | `/home/1000/.cache` | User cache directory |
| `./.cache/triton` | `/home/1000/.triton` | Triton cache |
| `./.cache/nv` | `/home/1000/.nv` | NVIDIA cache |
| `./.cache/keras` | `/home/1000/.keras` | Keras cache |
| `/tmp/.X11-unix` | `/tmp/.X11-unix` | X11 socket for GUI applications |

### Volume Mount Configuration

```mermaid
graph LR
    subgraph host_paths["Host Paths"]
        models_host["./models"]
        dataset_host["./dataset"]
        cache_host["./.cache/*"]
        x11_host["/tmp/.X11-unix"]
    end
    
    subgraph container_paths["Container Paths"]
        models_container["/app/models"]
        dataset_container["/dataset"]
        data_container["/app/data"]
        logs_container["/app/logs"]
        outputs_container["/app/outputs"]
        regularization_container["/app/regularization"]
        config_container["/app/config"]
        user_cache["/home/1000/.cache"]
        triton_cache["/home/1000/.triton"]
        nv_cache["/home/1000/.nv"]
        keras_cache["/home/1000/.keras"]
        x11_container["/tmp/.X11-unix"]
    end
    
    models_host --> models_container
    dataset_host --> dataset_container
    dataset_host --> data_container
    dataset_host --> logs_container
    dataset_host --> outputs_container
    dataset_host --> regularization_container
    cache_host --> config_container
    cache_host --> user_cache
    cache_host --> triton_cache
    cache_host --> nv_cache
    cache_host --> keras_cache
    x11_host --> x11_container
```

Sources: [docker-compose.yaml:21-35]()

## Configuration

### Environment Variables

The Docker setup supports the following environment variables:

- `SAFETENSORS_FAST_GPU`: Enables fast GPU operations for safetensors (default: 1) [docker-compose.yaml:17]()
- `TENSORBOARD_PORT`: Sets the TensorBoard port (default: 6006) [docker-compose.yaml:18](), [.env:1]()

### GPU Configuration

Both containers are configured to access NVIDIA GPUs via the Docker `deploy` specification: [docker-compose.yaml:36-43]()

```yaml
deploy:
  resources:
    reservations:
      devices:
        - driver: nvidia
          capabilities: [gpu]
          device_ids: ["all"]
```

Sources: [docker-compose.yaml:36-42](), [docker-compose.yaml:53-59]()

## Build Optimizations

The `Dockerfile` implements several key design patterns for high-performance training:

| Optimization | Implementation | Purpose |
|-------------|----------------|---------|
| **Multi-stage build** | `base` → `build` → `final` stages | Minimize final image size [Dockerfile:9-105]() |
| **Layer caching** | `--mount=type=cache` for apt and uv | Speed up rebuilds [Dockerfile:28, 64, 86]() |
| **Minimal CUDA** | `cuda-nvcc-12-8` only | Reduce image size (~8GB savings) [Dockerfile:22-35]() |
| **uv package manager** | `UV_INDEX=https://download.pytorch.org/whl/cu128` | Faster dependency resolution [Dockerfile:54-61]() |
| **Pillow-SIMD** | x86_64 only replacement | Optimized image processing [Dockerfile:92-100]() |
| **tcmalloc preload** | `LD_PRELOAD=libtcmalloc.so` | Memory allocation optimization [Dockerfile:144]() |

### Dependency Pinning

Large dependencies are installed separately in the build stage to ensure layer caching is effective: [Dockerfile:73-83]()
- `torch==2.7.0+cu128`
- `triton>=3.1.0`
- `tensorflow>=2.16.1`
- `onnxruntime-gpu==1.19.2`

Sources: [Dockerfile:9-180](), [docker-compose.yaml:1-60]()

---

# Page: Environment Validation

# Environment Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.python-version](.python-version)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [setup/setup_common.py](setup/setup_common.py)
- [setup/setup_linux.py](setup/setup_linux.py)
- [setup/setup_runpod.py](setup/setup_runpod.py)
- [setup/setup_windows.py](setup/setup_windows.py)
- [setup/validate_requirements.py](setup/validate_requirements.py)
- [tests/test_check_torch_native_xpu.py](tests/test_check_torch_native_xpu.py)
- [tests/test_configure_accelerate_hf_home.py](tests/test_configure_accelerate_hf_home.py)
- [tests/test_install_requirements_failure.py](tests/test_install_requirements_failure.py)
- [tests/test_setup_common_installed.py](tests/test_setup_common_installed.py)
- [tests/test_xpu_requirements.py](tests/test_xpu_requirements.py)
- [uv.lock](uv.lock)

</details>



This document covers the environment validation system that ensures proper setup and configuration of the `kohya_ss` environment before training operations. The validation system checks Python version compatibility, hardware toolkit availability, package installations, and system configurations.

For information about the actual installation process, see [Windows Installation](2.1), [Linux and macOS Installation](2.2), or [Docker Deployment](2.4).

## Validation Workflow

The environment validation follows a structured workflow that validates critical system components before allowing the application to run.

### Overall Validation Process

The main entry point for validation is `validate_requirements.py`, which orchestrates checks across `setup_common.py` and hardware detection logic.

```mermaid
graph TB
    Start["validate_requirements.py main()"] --> CheckRepo["setup_common.check_repo_version()"]
    CheckRepo --> CheckPath["check_path_with_space()"]
    CheckPath --> UpdateSub["setup_common.update_submodule()"]
    UpdateSub --> CheckTorch["check_torch()"]
    CheckTorch --> CheckPython["setup_common.check_python_version()"]
    CheckPython --> InstallReqs["setup_common.install_requirements_inbulk()"]
    InstallReqs --> Success["Validation Complete"]
    
    CheckPath --> PathError["RuntimeError: Invalid path"]
    CheckTorch --> TorchError["sys.exit(1)"]
    CheckPython --> PythonError["sys.exit(1)"]
    
    subgraph "Validation Steps"
        CheckRepo
        CheckPath
        UpdateSub
        CheckTorch
        CheckPython
        InstallReqs
    end
    
    subgraph "Error Conditions"
        PathError
        TorchError
        PythonError
    end
```

**Sources**: [setup/validate_requirements.py:172-207](), [setup/setup_common.py:32-56]()

### Hardware Detection System

The validation system automatically detects available hardware toolkits and configures PyTorch accordingly. This is handled primarily by `detect_toolkit()` and the subsequent backend logging functions.

```mermaid
graph TB
    DetectStart["detect_toolkit()"] --> CheckNvidia["shutil.which('nvidia-smi')"]
    CheckNvidia --> NvidiaFound["Return 'nVidia'"]
    CheckNvidia --> CheckAMD["shutil.which('rocminfo')"]
    CheckAMD --> AMDFound["Return 'AMD'"]
    CheckAMD --> CheckIntel["shutil.which('sycl-ls') or ONEAPI_ROOT"]
    CheckIntel --> IntelFound["Return 'Intel'"]
    CheckIntel --> CPUDefault["Return 'CPU'"]
    
    subgraph "Hardware Toolkit Detection"
        CheckNvidia
        CheckAMD
        CheckIntel
    end
    
    subgraph "PyTorch Backend Configuration"
        NvidiaFound --> CUDAInfo["log_cuda_info()"]
        AMDFound --> CUDAInfo
        IntelFound --> XPUInfo["log_xpu_info()"]
        CPUDefault --> NoGPU["log.warning('GPU not available')"]
    end
    
    CUDAInfo --> TorchVersion["torch.__version__"]
    XPUInfo --> TorchVersion
    NoGPU --> TorchVersion
```

**Sources**: [setup/validate_requirements.py:40-66](), [setup/validate_requirements.py:69-123](), [setup/validate_requirements.py:155-170]()

## Package Validation System

The environment validation includes comprehensive package verification and installation capabilities. It distinguishes between standard `pip` and the `uv` package manager for faster dependency resolution.

### Package Installation and Verification

The `install_requirements_inbulk()` function is the primary driver for dependency synchronization. It verifies if a package is already `installed()` before attempting a download.

```mermaid
graph LR
    ReqFile["requirements_file"] --> InstallBulk["install_requirements_inbulk()"]
    InstallBulk --> CheckUV["installed('uv')"]
    CheckUV --> UVCmd["uv pip install -r requirements_file"]
    CheckUV --> PipCmd["pip install -r requirements_file"]
    
    subgraph "Package Verification"
        PkgCheck["installed(package)"] --> ParsePkg["Parse package name/version"]
        ParsePkg --> CheckMetadata["importlib.metadata.version(package)"]
        CheckMetadata --> VerifyVersion["Verify version constraints"]
        VerifyVersion --> ReturnResult["Return True/False"]
    end
    
    subgraph "Installation Process"
        UVCmd
        PipCmd
        Process["subprocess.Popen()"]
        FilterOutput["Filter 'Requirement already satisfied'"]
    end
    
    UVCmd --> Process
    PipCmd --> Process
    Process --> FilterOutput
    FilterOutput --> LogOutput["log.info(output)"]
```

**Sources**: [setup/setup_common.py:193-226](), [setup/setup_common.py:647-686](), [tests/test_install_requirements_failure.py:32-56]()

### Python Version Validation

The system enforces strict Python version requirements to ensure compatibility with `sd-scripts` and complex dependencies like `xformers`.

| Component | Requirement | Validation Function |
|-----------|-------------|-------------------|
| Minimum Python Version | 3.10.9 | `check_python_version()` |
| Maximum Python Version | < 3.13.0 | `check_python_version()` |
| Logic Implementation | `sys.version_info` | [setup/setup_common.py:32-56]() |
| `pyproject.toml` Constraint | `>=3.10,<3.12` | [pyproject.toml:6-6]() |
| `.python-version` | `3.11` | [.python-version:1-1]() |

**Sources**: [setup/setup_common.py:13-14](), [setup/setup_common.py:32-56](), [pyproject.toml:6-6]()

## System Configuration Validation

### Path Validation

The validation system checks for common path-related issues. Specifically, spaces in the current working directory are disallowed as they break many underlying CLI tools used by `sd-scripts`.

```mermaid
graph TB
    PathCheck["check_path_with_space()"] --> GetCWD["os.getcwd()"]
    GetCWD --> CheckSpace["' ' in cwd"]
    CheckSpace --> SpaceFound["log.error('Path contains spaces')"]
    CheckSpace --> PathOK["Continue validation"]
    SpaceFound --> RuntimeError["raise RuntimeError('Invalid path')"]
```

**Sources**: [setup/validate_requirements.py:24-38]()

### Git Submodule Validation

The system ensures that the `sd-scripts` submodule is properly initialized, as it contains the core training logic.

```mermaid
graph LR
    UpdateSub["update_submodule()"] --> GitCmd["git submodule update --init --recursive"]
    GitCmd --> CheckSuccess["subprocess.run(check=True)"]
    CheckSuccess --> Success["log.info('Submodule updated')"]
    CheckSuccess --> GitError["subprocess.CalledProcessError"]
    GitError --> LogError["log.error('Git command failed')"]
```

**Sources**: [setup/setup_common.py:58-85]()

## Hardware-Specific Validation

### GPU Backend Detection

The validation system detects and configures different GPU backends automatically. Note that Intel XPU support has transitioned to native PyTorch XPU following IPEX EOL.

| Backend | Detection Method | Configuration |
|---------|------------------|---------------|
| NVIDIA CUDA | `nvidia-smi` or `nvidia-smi.exe` | `log_cuda_info()` |
| AMD ROCm | `rocminfo` or `/opt/rocm/bin/rocminfo` | `log_cuda_info()` |
| Intel XPU | `sycl-ls` or `ONEAPI_ROOT` | `log_xpu_info()` |
| Apple MPS | `torch.mps.is_available()` | `log_mps_info()` |
| CPU Only | Default fallback | Warning message |

**Sources**: [setup/validate_requirements.py:40-66](), [setup/validate_requirements.py:125-153](), [tests/test_check_torch_native_xpu.py:19-34]()

### Accelerate Configuration Pipeline

The system automatically configures Hugging Face Accelerate. On platforms like RunPod, this involves copying a pre-defined YAML config.

```mermaid
graph TB
    ConfigAccel["configure_accelerate()"] --> CheckPlatform["Is it RunPod?"]
    CheckPlatform --> RunPodPath["Copy runpod.yaml to HF cache"]
    CheckPlatform --> DefaultPath["run 'accelerate config default'"]
    
    subgraph "Accelerate Config Files"
        RunPodYaml["setup/config_files/accelerate/runpod.yaml"]
        DefaultConfig["~/.cache/huggingface/accelerate/default_config.yaml"]
    end
    
    RunPodPath --> RunPodYaml
    RunPodPath --> DefaultConfig
```

**Sources**: [setup/setup_runpod.py:15-27](), [setup/setup_windows.py:141-141](), [setup/setup_linux.py:41-42]()

## Troubleshooting Common Issues

### Validation Failures

| Error Type | Cause | Solution |
|------------|-------|----------|
| Python version error | Unsupported Python version | Install Python 3.10.9 - 3.12.x |
| Path space error | Directory contains spaces | Move repo to a path without spaces (e.g., `C:\kohya_ss`) |
| Git submodule error | Missing submodule files | Run `git submodule update --init --recursive` manually |
| IPEX / XPU error | IPEX EOL (#3499) | Use `requirements_ipex_xpu.txt` for native XPU support |
| Windows DLL error | Missing CuDNN | Use setup menu option 2 to install CuDNN files |

**Sources**: [setup/validate_requirements.py:24-38](), [setup/setup_windows.py:18-55](), [tests/test_xpu_requirements.py:26-35]()

### Logging Configuration

The validation system uses a specialized logging setup to capture environment state during initialization.

```mermaid
graph LR
    SetupLog["setup_logging()"] --> RichConsole["Rich Console with timestamps"]
    SetupLog --> FileLog["Log file in ../logs/setup/"]
    SetupLog --> LogLevel["LOG_LEVEL constant or env var"]
    
    subgraph "Log Entities"
        LogDir["LOG_DIR = '../logs/setup/'"]
        LogSD["log = logging.getLogger('sd')"]
    end
    
    SetupLog --> LogDir
    SetupLog --> LogSD
```

**Sources**: [setup/setup_common.py:15-16](), [setup/setup_common.py:154-191](), [setup/validate_requirements.py:17-21]()

---

# Page: GUI Framework

# GUI Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/js/info_tooltip.js](assets/js/info_tooltip.js)
- [assets/style.css](assets/style.css)
- [kohya_gui.py](kohya_gui.py)
- [kohya_gui/class_accelerate_launch.py](kohya_gui/class_accelerate_launch.py)
- [kohya_gui/class_basic_training.py](kohya_gui/class_basic_training.py)
- [kohya_gui/class_command_executor.py](kohya_gui/class_command_executor.py)
- [kohya_gui/class_configuration_file.py](kohya_gui/class_configuration_file.py)
- [kohya_gui/class_sample_images.py](kohya_gui/class_sample_images.py)
- [kohya_gui/class_source_model.py](kohya_gui/class_source_model.py)
- [kohya_gui/common_gui.py](kohya_gui/common_gui.py)
- [kohya_gui/offline_assets.py](kohya_gui/offline_assets.py)
- [test/test_allowed_paths.py](test/test_allowed_paths.py)
- [tests/test_command_executor.py](tests/test_command_executor.py)
- [tests/test_gradio_pin_policy.py](tests/test_gradio_pin_policy.py)
- [tests/test_info_tooltip_gradio6.py](tests/test_info_tooltip_gradio6.py)
- [tests/test_offline_gui_assets.py](tests/test_offline_gui_assets.py)

</details>



This document covers the core GUI framework architecture of the kohya_ss system, focusing on the Gradio-based web interface structure, main application orchestration, and the integration patterns between different training modules. For specific training method implementations, see [LoRA Training](#3.1), [DreamBooth Training](#3.2), [Fine-tuning](#3.3), [Textual Inversion](#3.4), and [Flux.1 Training](#3.5). For utility tools integrated within the GUI, see [Utility Tools](#5).

## Main Application Architecture

The GUI framework is built around a single-page Gradio application that orchestrates multiple training interfaces through a tabbed interface. The main entry point is `kohya_gui.py`, which handles application initialization, configuration loading, and UI construction.

### Application Entry Point and Initialization

```mermaid
graph TB
    Main["kohya_gui.py UI()"] --> OfflinePatch["install_offline_template_patches()"]
    OfflinePatch --> Localization["add_javascript(language)"]
    Localization --> ConfigLoad["KohyaSSGUIConfig(config_file_path)"]
    ConfigLoad --> UIInit["initialize_ui_interface()"]
    UIInit --> ShellParams["shell_params (css, head, theme)"]
    ShellParams --> Launch["ui_interface.launch(**launch_params)"]
    
    subgraph "Configuration"
        ConfigLoad --> ConfigCheck["config.is_config_loaded()"]
        ConfigCheck --> ShellConfig["config.get('settings.use_shell')"]
    end
    
    subgraph "UI Construction"
        UIInit --> CSS["read_file_content('./assets/style.css')"]
        UIInit --> TooltipJS["read_file_content('./assets/js/info_tooltip.js')"]
        UIInit --> GradioBlocks["gr.Blocks(title, analytics_enabled=False)"]
        GradioBlocks --> TabCreation["Create gr.Tab instances"]
    end
```

The application initialization is handled by the `UI()` function [kohya_gui.py:127-164](). It coordinates the loading of configuration via `KohyaSSGUIConfig` [kohya_gui.py:145](), determines shell execution behavior [kohya_gui.py:149-152](), and constructs the interface via `initialize_ui_interface()` [kohya_gui.py:51-123]().

Sources: [kohya_gui.py:51-123](), [kohya_gui.py:127-164]()

### Tab System Architecture

The GUI framework uses a modular tab system where each training method is implemented as a separate tab with its own interface and logic.

```mermaid
graph TB
    GradioBlocks["gr.Blocks()"] --> DreamboothTab["gr.Tab('Dreambooth')"]
    GradioBlocks --> LoRATab["gr.Tab('LoRA')"]
    GradioBlocks --> TITab["gr.Tab('Textual Inversion')"]
    GradioBlocks --> FinetuneTab["gr.Tab('Finetuning')"]
    GradioBlocks --> UtilitiesTab["gr.Tab('Utilities')"]
    GradioBlocks --> SettingsTab["gr.Tab('Settings')"]
    
    DreamboothTab --> dreambooth_tab["dreambooth_tab(headless, config, use_shell_flag)"]
    LoRATab --> lora_tab["lora_tab(headless, config, use_shell_flag)"]
    TITab --> ti_tab["ti_tab(headless, config, use_shell_flag)"]
    FinetuneTab --> finetune_tab["finetune_tab(headless, config, use_shell_flag)"]
    UtilitiesTab --> utilities_tab["utilities_tab(train_data_dir_input, ...)"]
    UtilitiesTab --> LoRATools["LoRATools(headless)"]
    
    subgraph "Shared Component State"
        dreambooth_tab --> SharedInputs["train_data_dir_input, reg_data_dir_input, output_dir_input, logging_dir_input"]
        SharedInputs --> utilities_tab
    end
```

Each tab function is imported and instantiated within the `gr.Blocks` context [kohya_gui.py:81-119](). Shared inputs from the `dreambooth_tab` are passed to the `utilities_tab` to allow directory sharing between training and preprocessing tools [kohya_gui.py:101-109]().

Sources: [kohya_gui.py:16-25](), [kohya_gui.py:81-119]()

## Core Framework Classes

The framework utilizes several base classes to standardize UI components and backend logic across different training tabs.

### UI Orchestration Components

| Class | Purpose | Key File |
|-------|---------|----------|
| `SourceModel` | Handles model selection, path resolution, and model type detection. | [kohya_gui/class_source_model.py:33-51]() |
| `BasicTraining` | Manages fundamental training parameters like batch size, epochs, and learning rate. | [kohya_gui/class_basic_training.py:9-52]() |
| `ConfigurationFile` | Orchestrates the saving and loading of GUI state via JSON presets. | [kohya_gui/class_configuration_file.py:10-36]() |
| `CommandExecutor` | Manages subprocess lifecycles, log tailing, and "Start/Stop" button state. | [kohya_gui/class_command_executor.py:96-121]() |
| `AccelerateLaunch` | Configures hardware-specific parameters for `accelerate launch`. | [kohya_gui/class_accelerate_launch.py:12-149]() |
| `SampleImages` | Configures periodic sample generation during training. | [kohya_gui/class_sample_images.py:107-122]() |

### Command Execution and Monitoring

The `CommandExecutor` class handles the execution of the generated training commands [kohya_gui/class_command_executor.py:122-157](). It supports a "tee" mechanism to pipe subprocess output to both the console and a ring buffer for UI display [kohya_gui/class_command_executor.py:159-167]().

Sources: [kohya_gui/class_command_executor.py:122-167](), [kohya_gui/class_accelerate_launch.py:12-149]()

## Custom Styling and Assets

The GUI framework injects custom CSS and JavaScript to enhance the Gradio interface, providing features like hover-tooltips and offline font support.

### CSS and JS Injection

```mermaid
graph LR
    StyleCSS["assets/style.css"] --> UIInit["initialize_ui_interface()"]
    TooltipJS["assets/js/info_tooltip.js"] --> HeadInjection["head variable"]
    IconTitlesJS["assets/js/icon_button_titles.js"] --> HeadInjection
    HeadInjection --> LaunchParams["shell_params['head']"]
    
    subgraph "Styling Entities"
        StyleCSS --> OpenFolder[".dark #open_folder_small"]
        StyleCSS --> InfoText[".info-text"]
        TooltipJS --> TooltipLogic["window.KOHYA_INFO_TOOLTIP_ENABLED"]
    end
```

The framework uses `read_file_content` to load assets [kohya_gui.py:55-63](). Custom JavaScript in `assets/js/info_tooltip.js` implements a `position: fixed` tooltip system to prevent UI reflow when displaying help text [assets/js/info_tooltip.js:1-10]().

Sources: [kohya_gui.py:55-72](), [assets/style.css:51-75](), [assets/js/info_tooltip.js:1-10]()

### Offline Asset Patching

To support air-gapped or low-connectivity environments, the framework includes an offline asset patching system [kohya_gui/offline_assets.py:1-5]().

*   **Theme Patching**: `build_offline_theme()` replaces Google Fonts with local system fonts (e.g., IBM Plex Sans, ui-sans-serif) [kohya_gui/offline_assets.py:52-67]().
*   **Template Patching**: `install_offline_template_patches()` monkey-patches Gradio's `TemplateResponse` to rewrite HTML on-the-fly, removing remote preconnects and CDN scripts [kohya_gui/offline_assets.py:133-156]().
*   **Content Sanitization**: `sanitize_readme_for_about()` strips remote images and badges from the README to prevent external fetches [kohya_gui/offline_assets.py:91-97]().

Sources: [kohya_gui/offline_assets.py:52-156](), [kohya_gui.py:130-132]()

## Common GUI Utilities

The `kohya_gui/common_gui.py` module provides shared logic for path resolution, model type identification, and cross-platform compatibility.

*   **Executable Resolution**: `get_executable_path()` resolves console scripts like `accelerate`, falling back to the interpreter's `Scripts` or `bin` directory if not on `PATH` [kohya_gui/common_gui.py:68-101]().
*   **Headless Detection**: `should_recommend_headless()` detects SSH or display-less environments where native file dialogs (Tkinter/EasyGUI) would hang the process [kohya_gui/common_gui.py:122-159]().
*   **Model Validation**: `check_if_model_exist()` provides overwrite confirmation logic, respecting headless mode by skipping interactive prompts [kohya_gui/common_gui.py:170-204]().

Sources: [kohya_gui/common_gui.py:68-101](), [kohya_gui/common_gui.py:122-204]()

---

# Page: LoRA Training

# LoRA Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Finetuning/top_level.md](docs/Finetuning/top_level.md)
- [docs/LoRA/options.md](docs/LoRA/options.md)
- [docs/LoRA/top_level.md](docs/LoRA/top_level.md)
- [kohya_gui/class_basic_training.py](kohya_gui/class_basic_training.py)
- [kohya_gui/class_configuration_file.py](kohya_gui/class_configuration_file.py)
- [kohya_gui/class_lora_tab.py](kohya_gui/class_lora_tab.py)
- [kohya_gui/class_source_model.py](kohya_gui/class_source_model.py)
- [kohya_gui/common_gui.py](kohya_gui/common_gui.py)
- [kohya_gui/dreambooth_gui.py](kohya_gui/dreambooth_gui.py)
- [kohya_gui/finetune_gui.py](kohya_gui/finetune_gui.py)
- [kohya_gui/flux_extract_lora_gui.py](kohya_gui/flux_extract_lora_gui.py)
- [kohya_gui/flux_merge_lora_gui.py](kohya_gui/flux_merge_lora_gui.py)
- [kohya_gui/lora_gui.py](kohya_gui/lora_gui.py)
- [kohya_gui/textual_inversion_gui.py](kohya_gui/textual_inversion_gui.py)
- [presets/finetune/SDXL - AI_Now PagedAdamW8bit v1.0.json](presets/finetune/SDXL - AI_Now PagedAdamW8bit v1.0.json)
- [presets/lora/SDXL - 1 image LoRA v1.0.json](presets/lora/SDXL - 1 image LoRA v1.0.json)
- [presets/lora/SDXL - LoHA AI_Characters v1.0.json](presets/lora/SDXL - LoHA AI_Characters v1.0.json)
- [presets/lora/SDXL - LoRA AI_Now prodigy v1.0.json](presets/lora/SDXL - LoRA AI_Now prodigy v1.0.json)
- [presets/lora/SDXL - LoRA AI_characters standard v1.0.json](presets/lora/SDXL - LoRA AI_characters standard v1.0.json)
- [presets/lora/iA3-Prodigy-sd15.json](presets/lora/iA3-Prodigy-sd15.json)
- [presets/lora/ia3-sd15.json](presets/lora/ia3-sd15.json)
- [presets/lora/locon-dadaptation-sdxl.json](presets/lora/locon-dadaptation-sdxl.json)
- [presets/lora/loha-sd15.json](presets/lora/loha-sd15.json)
- [presets/lora/lokr-sd15.json](presets/lora/lokr-sd15.json)
- [test/config/Standard-AdamW.json](test/config/Standard-AdamW.json)
- [test/config/iA3-Prodigy.json](test/config/iA3-Prodigy.json)
- [tools/prepare_presets.py](tools/prepare_presets.py)

</details>



This document covers the LoRA (Low-Rank Adaptation) training system within the kohya_ss GUI framework. This system provides a comprehensive interface for training LoRA models on various diffusion model architectures including Stable Diffusion 1.5/2.1, SDXL, SD3, and Flux.1.

For information about other training methods, see [DreamBooth Training](#3.2), [Fine-tuning](#3.3), and [Textual Inversion](#3.4). For Flux.1-specific training features, see [Flux.1 Training](#3.5).

## Architecture Overview

The LoRA training system is built around a modular Gradio-based GUI that orchestrates training execution through the `sd-scripts` library. The system provides extensive configuration options, preset management, and real-time training monitoring.

### System Components

```mermaid
graph TB
    subgraph "GUI Layer"
        LoRAGUI["lora_gui.py<br/>Main LoRA Interface"]
        BasicTraining["BasicTraining<br/>class_basic_training.py"]
        AdvTraining["AdvancedTraining<br/>class_advanced_training.py"]
    end
    
    subgraph "Configuration Management"
        ConfigFile["ConfigurationFile<br/>class_configuration_file.py"]
        SourceModel["SourceModel<br/>class_source_model.py"]
        Folders["Folders<br/>class_folders.py"]
        SDXLParams["SDXLParameters<br/>class_sdxl_parameters.py"]
        SD3Training["sd3Training<br/>class_sd3.py"]
        Flux1Training["flux1Training<br/>class_flux1.py"]
    end
    
    subgraph "Execution Layer"
        CommandExecutor["CommandExecutor<br/>class_command_executor.py"]
        AccelerateLaunch["AccelerateLaunch<br/>class_accelerate_launch.py"]
        SDScripts["sd-scripts<br/>External Training Library"]
    end
    
    subgraph "Support Systems"
        SampleImages["SampleImages<br/>class_sample_images.py"]
        Tensorboard["TensorboardManager<br/>class_tensorboard.py"]
        HuggingFace["HuggingFace<br/>class_huggingface.py"]
        MetaData["MetaData<br/>class_metadata.py"]
    end
    
    LoRAGUI --> BasicTraining
    LoRAGUI --> AdvTraining
    LoRAGUI --> ConfigFile
    LoRAGUI --> SourceModel
    LoRAGUI --> Folders
    LoRAGUI --> SDXLParams
    LoRAGUI --> SD3Training
    LoRAGUI --> Flux1Training
    LoRAGUI --> CommandExecutor
    CommandExecutor --> AccelerateLaunch
    AccelerateLaunch --> SDScripts
    LoRAGUI --> SampleImages
    LoRAGUI --> Tensorboard
    LoRAGUI --> HuggingFace
    LoRAGUI --> MetaData
```

Sources: [kohya_gui/lora_gui.py:36-54](), [kohya_gui/class_basic_training.py:9-33](), [kohya_gui/class_advanced_training.py:27-46]()

## LoRA Type System

The system supports multiple LoRA variants and architectures. The `LoRA_type` selection determines which network module is loaded and which hyperparameters are active.

### Supported LoRA Types and Variants

| LoRA Type | Implementation | Description |
|-----------|----------------|-------------|
| **Standard** | `networks.lora` | Traditional Low-Rank Adaptation for U-Net and Text Encoders [docs/LoRA/options.md:53-53](). |
| **LoHa** | `lycoris.kohya` | FedPara Low-rank Adaptation (Hadamard Product) [kohya_gui/lora_gui.py:1298-1298](). |
| **LoKr** | `lycoris.kohya` | Kronecker Product Adaptation [kohya_gui/lora_gui.py:1301-1301](). |
| **DyLoRA** | `networks.dylora` | Dynamic search for optimal rank during training [docs/LoRA/options.md:53-53](). |
| **LoRA-FA** | `networks.lora_fa` | Memory-efficient LoRA variant [kohya_gui/lora_gui.py:1280-1280](). |
| **LyCORIS** | `lycoris.kohya` | Support for BOFT, Diag-OFT, and GLoRA via the LyCORIS library [kohya_gui/lora_gui.py:1310-1340](). |

### LoRA Architecture Branching
The system differentiates between standard U-Net architectures and newer Diffusion Transformer (DiT) models like Flux.1 and SD3.

```mermaid
graph TD
    "lora_gui.train_model()" --> "Check Architecture"
    "Check Architecture" -- "Flux.1" --> "networks.lora_flux"
    "Check Architecture" -- "SD3" --> "networks.lora_sd3"
    "Check Architecture" -- "SD1.5/SDXL" --> "networks.lora"
    "Check Architecture" -- "LyCORIS" --> "lycoris.kohya"
```

Sources: [kohya_gui/lora_gui.py:1273-1340](), [kohya_gui/lora_gui.py:1434-1440]()

## Training Configuration System

The GUI utilizes a `FIELD_REGISTRY` pattern to map Gradio components to CLI arguments and configuration keys.

### The FIELD_REGISTRY Pattern
The `lora_tab` function populates `last_built_field_registry` with `(param_name, component)` pairs. This registry is used by `save_configuration` and `train_model` to collect values without hardcoding component references.

Sources: [kohya_gui/lora_gui.py:74-78](), [kohya_gui/lora_gui.py:102-361]()

### Core Configuration Classes

1.  **SourceModel**: Manages model paths, architecture detection (v2, v_parameterization, SDXL, Flux), and output naming [kohya_gui/class_source_model.py:33-51]().
2.  **BasicTraining**: Handles hyperparameters like batch size, epochs, learning rates, and optimizer selection (AdamW, Prodigy, etc.) [kohya_gui/class_basic_training.py:82-130]().
3.  **AdvancedTraining**: Manages complex features like Noise Offset, Min-SNR Gamma, and memory optimizations (Gradient Checkpointing, Xformers) [kohya_gui/class_advanced_training.py:74-120]().

### Configuration Flow (JSON/TOML)
The GUI state is saved as **JSON**, while the training backend (`sd-scripts`) consumes **TOML**.

```mermaid
graph LR
    GUI["Gradio GUI State"] -- "Save Config" --> JSON["config.json"]
    JSON -- "Load Config" --> GUI
    GUI -- "Train Model" --> TOML["temp_config.toml"]
    TOML -- "CLI Argument" --> SDScripts["train_network.py"]
```

Sources: [kohya_gui/lora_gui.py:22-34](), [kohya_gui/class_configuration_file.py:38-51]()

## Training Execution Pipeline

Training is executed via `subprocess` through the `CommandExecutor` and `AccelerateLaunch` classes.

### Lifecycle of `train_model`
1.  **Validation**: Calls `validate_args_setting` and checks paths for source models and datasets [kohya_gui/lora_gui.py:1026-1062]().
2.  **Step Calculation**: Uses `calculate_max_train_steps` to determine the total training duration based on image count, repeats, batch size, and epochs [kohya_gui/common_gui.py:104-119]().
3.  **Command Construction**:
    *   Constructs the `accelerate launch` command [kohya_gui/lora_gui.py:1239-1260]().
    *   Appends architecture-specific scripts (e.g., `sdxl_train_network.py` or `flux_train_network.py`) [kohya_gui/lora_gui.py:1262-1269]().
4.  **TOML Generation**: Writes training parameters to a temporary TOML file to bypass CLI character limits [kohya_gui/lora_gui.py:1455-1460]().
5.  **Execution**: `executor.execute_command(run_cmd)` starts the background process [kohya_gui/lora_gui.py:1480-1485]().

Sources: [kohya_gui/lora_gui.py:985-1500](), [kohya_gui/class_command_executor.py:15-30]()

## Multi-Text-Encoder Handling

Different architectures require specific learning rate handling for their text encoders:

*   **SD1.5/2.1**: Single `text_encoder_lr`.
*   **SDXL**: Supports `learning_rate_te1` (CLIP-L) and `learning_rate_te2` (CLIP-G) [kohya_gui/class_basic_training.py:263-280]().
*   **Flux.1**: Handles `t5xxl_lr` and `clip_l_lr` [kohya_gui/lora_gui.py:230-231]().

The GUI provides a `get_effective_lr_messages` utility to inform users of the actual rates being applied when specific TE rates are set to 0 (inheritance from the main learning rate).

Sources: [kohya_gui/lora_gui.py:684-739](), [kohya_gui/class_basic_training.py:249-300]()

## Utility and Support Tools

The LoRA tab integrates several sub-tools via the `LoRATools` class:
*   **Merging**: `merge_lora_gui.py` and `flux_merge_lora_gui.py` for combining weights [kohya_gui/class_lora_tab.py:26-31]().
*   **Extraction**: Creating LoRAs from the difference between two full models [kohya_gui/class_lora_tab.py:23-25]().
*   **Resizing**: Adjusting the rank/dimension of an existing LoRA [kohya_gui/class_lora_tab.py:29-29]().

Sources: [kohya_gui/class_lora_tab.py:15-32](), [kohya_gui/flux_merge_lora_gui.py:50-89]()

---

# Page: DreamBooth Training

# DreamBooth Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/image_folder_structure.md](docs/image_folder_structure.md)
- [kohya_gui/dataset_balancing_gui.py](kohya_gui/dataset_balancing_gui.py)
- [kohya_gui/dreambooth_folder_creation_gui.py](kohya_gui/dreambooth_folder_creation_gui.py)
- [kohya_gui/dreambooth_gui.py](kohya_gui/dreambooth_gui.py)
- [kohya_gui/finetune_gui.py](kohya_gui/finetune_gui.py)
- [kohya_gui/lora_gui.py](kohya_gui/lora_gui.py)
- [kohya_gui/textual_inversion_gui.py](kohya_gui/textual_inversion_gui.py)
- [test/config/Standard-AdamW8bit.json](test/config/Standard-AdamW8bit.json)
- [test/config/dreambooth-AdamW.json](test/config/dreambooth-AdamW.json)
- [test/config/dreambooth-AdamW8bit.json](test/config/dreambooth-AdamW8bit.json)
- [test/config/locon-AdamW.json](test/config/locon-AdamW.json)
- [test/config/locon-AdamW8bit.json](test/config/locon-AdamW8bit.json)
- [tests/test_dreambooth_folder_creation_gui.py](tests/test_dreambooth_folder_creation_gui.py)

</details>



This document covers the DreamBooth training methodology and GUI configuration within the kohya_ss repository. DreamBooth allows for fine-tuning diffusion models on specific subjects or concepts by modifying the base model weights directly.

## Overview

The DreamBooth implementation in kohya_ss acts as a high-level wrapper around `sd-scripts`. It provides a structured interface for preparing datasets, balancing concepts, and configuring hyperparameters for Stable Diffusion 1.5/2.x, SDXL, SD3, and Flux.1. Unlike LoRA, which trains rank-decomposition matrices, DreamBooth training targets the entire U-Net (or DiT) and Text Encoders [kohya_gui/dreambooth_gui.py:852-860]().

## GUI Architecture and Data Flow

The DreamBooth interface is managed by `dreambooth_gui.py`, which orchestrates several specialized classes to handle the training lifecycle.

### System Entity Mapping

This diagram bridges the Natural Language concepts to the specific Code Entities that implement them.

```mermaid
graph TD
    subgraph "GUI Layer (Gradio)"
        DB_GUI["dreambooth_gui.py"]
        FC_GUI["dreambooth_folder_creation_gui.py"]
        DB_BAL["dataset_balancing_gui.py"]
    end

    subgraph "Logic & State Management"
        CONF["class_configuration_file.ConfigurationFile"]
        EXEC["class_command_executor.CommandExecutor"]
        BT["class_basic_training.BasicTraining"]
        AT["class_advanced_training.AdvancedTraining"]
    end

    subgraph "Backend Execution (sd-scripts)"
        TDB["train_db.py"]
        SDXL_T["sdxl_train.py"]
        FLUX_T["flux_train.py"]
    end

    DB_GUI -->| "Manages" | CONF
    DB_GUI -->| "Invokes" | EXEC
    DB_GUI -->| "Embeds" | FC_GUI
    DB_GUI -->| "Embeds" | DB_BAL
    
    EXEC -->| "Spawns subprocess" | TDB
    EXEC -->| "Spawns subprocess" | SDXL_T
    EXEC -->| "Spawns subprocess" | FLUX_T
```

Sources: [kohya_gui/dreambooth_gui.py:34-45](), [kohya_gui/dreambooth_gui.py:47-52]()

### Training Execution Pipeline

The `train_model` function in `dreambooth_gui.py` is the primary entry point for starting a training run. It performs validation, calculates steps, and builds the CLI command.

```mermaid
graph TD
    ENTRY["dreambooth_gui.train_model()"] --> VAL["Validation Logic<br/>validate_folder_path()<br/>validate_model_path()"]
    VAL --> CALC["Step Calculation<br/>repeats * images / batch_size"]
    CALC --> TOML["write_toml_config()"]
    TOML --> ACCEL["AccelerateLaunch.run_cmd()"]
    ACCEL --> EXEC["CommandExecutor.run()"]
```

Sources: [kohya_gui/dreambooth_gui.py:478-490](), [kohya_gui/dreambooth_gui.py:725-803](), [kohya_gui/dreambooth_gui.py:1180-1200]()

## Dataset Preparation and Balancing

DreamBooth requires a specific folder structure to manage instance images (the subject) and regularization images (to prevent over-fitting/language drift).

### Folder Structure Pattern
The GUI expects folders named using the pattern `n_prompt`, where `n` is the number of repeats [docs/image_folder_structure.md:12-26]().

- **Instance Images**: `train_data_dir/10_subject_name`
- **Regularization Images**: `reg_data_dir/1_class_name`

### Automated Folder Creation
The `dreambooth_folder_preparation` function in `dreambooth_folder_creation_gui.py` automates the creation of this structure. It includes safety checks to prevent "copy bombs" (recursive directory nesting) [kohya_gui/dreambooth_folder_creation_gui.py:49-81]().

| Function | Logic | Source |
| :--- | :--- | :--- |
| `_validate_copy_pair` | Prevents source/destination overlap or nesting | [kohya_gui/dreambooth_folder_creation_gui.py:49-81]() |
| `_safe_copytree_replace` | Uses a staging directory to safely replace existing data | [kohya_gui/dreambooth_folder_creation_gui.py:84-136]() |
| `dataset_balancing` | Renames folders to ensure equal concept representation | [kohya_gui/dataset_balancing_gui.py:18-96]() |

Sources: [kohya_gui/dreambooth_folder_creation_gui.py](), [kohya_gui/dataset_balancing_gui.py]()

## Training Configuration

DreamBooth training uses a dual configuration system: a JSON file for GUI state and a TOML file for the `sd-scripts` backend.

### Key Hyperparameters

| Parameter | GUI Component | CLI Argument |
| :--- | :--- | :--- |
| Learning Rate | `learning_rate` | `--learning_rate` |
| Text Encoder LR | `learning_rate_te` | `--learning_rate_te` |
| Resolution | `max_resolution` | `--resolution` |
| Prior Loss Weight | `prior_loss_weight` | `--prior_loss_weight` |
| Cache Latents | `cache_latents` | `--cache_latents` |

Sources: [kohya_gui/dreambooth_gui.py:92-108](), [kohya_gui/dreambooth_gui.py:894-950]()

### Script Selection Logic
The GUI dynamically selects the training script based on the model architecture flags:

1.  **Flux.1**: If `flux1_checkbox` is enabled, targets `flux_train.py` [kohya_gui/dreambooth_gui.py:852-854]().
2.  **SD3**: If `sd3_checkbox` is enabled, targets `sd3_train.py` [kohya_gui/dreambooth_gui.py:855-857]().
3.  **SDXL**: If `sdxl` is enabled, targets `sdxl_train.py` [kohya_gui/dreambooth_gui.py:858-859]().
4.  **Standard**: Defaults to `train_db.py` [kohya_gui/dreambooth_gui.py:860]().

## DreamBooth Specific Presets

The repository includes pre-configured JSON presets for common DreamBooth scenarios, typically using the `AdamW8bit` optimizer to reduce VRAM consumption.

| Preset File | Optimizer | Target |
| :--- | :--- | :--- |
| `dreambooth-AdamW8bit.json` | `AdamW8bit` | SD 1.5/2.x |
| `dreambooth-AdamW.json` | `AdamW` | Standard Training |

Sources: [test/config/dreambooth-AdamW8bit.json](), [test/config/dreambooth-AdamW.json]()

## Implementation Details

### Training Steps Calculation
If a manual `dataset_config` TOML is not provided, `dreambooth_gui.py` calculates `max_train_steps` by scanning the image directories. It applies a `reg_factor` of 2 if regularization images are present, effectively doubling the steps per epoch to maintain balance between the subject and the class [kohya_gui/dreambooth_gui.py:783-803]().

### Metadata and Logging
DreamBooth models can be saved with embedded metadata (Author, Description, Title) using the `MetaData` class [kohya_gui/dreambooth_gui.py:43](). Training progress is monitored via `TensorboardManager` which handles the lifecycle of the TensorBoard subprocess [kohya_gui/dreambooth_gui.py:52]().

Sources: [kohya_gui/dreambooth_gui.py:43-52](), [kohya_gui/dreambooth_gui.py:783-803]()

---

# Page: Fine-tuning

# Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Finetuning/top_level.md](docs/Finetuning/top_level.md)
- [docs/LoRA/top_level.md](docs/LoRA/top_level.md)
- [kohya_gui/blip2_caption_gui.py](kohya_gui/blip2_caption_gui.py)
- [kohya_gui/class_folders.py](kohya_gui/class_folders.py)
- [kohya_gui/class_gui_config.py](kohya_gui/class_gui_config.py)
- [kohya_gui/dreambooth_gui.py](kohya_gui/dreambooth_gui.py)
- [kohya_gui/finetune_gui.py](kohya_gui/finetune_gui.py)
- [kohya_gui/lora_gui.py](kohya_gui/lora_gui.py)
- [kohya_gui/textual_inversion_gui.py](kohya_gui/textual_inversion_gui.py)
- [kohya_gui/utilities.py](kohya_gui/utilities.py)
- [presets/finetune/adafactor.json](presets/finetune/adafactor.json)
- [presets/finetune/lion.json](presets/finetune/lion.json)
- [presets/finetune/prepare_presets.md](presets/finetune/prepare_presets.md)
- [test/config/Standard-AdamW.json](test/config/Standard-AdamW.json)
- [test/config/finetune-AdamW.json](test/config/finetune-AdamW.json)
- [test/config/iA3-Prodigy.json](test/config/iA3-Prodigy.json)

</details>



Fine-tuning is a comprehensive training approach that modifies the entire base model weights rather than training lightweight adapters. This training method is implemented through the `finetune_gui.py` interface and supports full model fine-tuning for Stable Diffusion, SDXL, SD3, and Flux.1 architectures.

For LoRA-based adapter training, see [LoRA Training](#3.1). For subject-specific training with regularization, see [DreamBooth Training](#3.2). For embedding-based concept training, see [Textual Inversion](#3.4).

## Architecture Overview

The fine-tuning system operates through a modular architecture that handles configuration management, data preparation, and model training across multiple Stable Diffusion architectures.

### Fine-tuning System Components

```mermaid
graph TB
    subgraph "Fine-tuning GUI Layer"
        FinetuneGUI["finetune_gui.py<br/>Main Interface"]
        SaveConfig["save_configuration()<br/>Config Persistence"]
        OpenConfig["open_configuration()<br/>Config Loading"]
        TrainModel["train_model()<br/>Training Orchestration"]
    end
    
    subgraph "Configuration Classes"
        BasicTraining["BasicTraining<br/>Core Parameters"]
        AdvancedTraining["AdvancedTraining<br/>Advanced Options"]
        SourceModel["SourceModel<br/>Model Selection"]
        Folders["Folders<br/>Path Management"]
    end
    
    subgraph "Data Preparation"
        MergeCaptions["merge_captions_to_metadata.py<br/>Caption Database"]
        PrepareBuckets["prepare_buckets_latents.py<br/>Bucket Generation"]
        ImageProcessing["Image Processing<br/>Preprocessing Pipeline"]
    end
    
    subgraph "Training Execution"
        AccelerateLaunch["AccelerateLaunch<br/>Distributed Training"]
        SDScripts["sd-scripts Training<br/>Model-specific Scripts"]
        CommandExecutor["CommandExecutor<br/>Process Management"]
    end
    
    FinetuneGUI --> SaveConfig
    FinetuneGUI --> OpenConfig
    FinetuneGUI --> TrainModel
    
    TrainModel --> BasicTraining
    TrainModel --> AdvancedTraining
    TrainModel --> SourceModel
    TrainModel --> Folders
    
    TrainModel --> MergeCaptions
    TrainModel --> PrepareBuckets
    TrainModel --> ImageProcessing
    
    TrainModel --> AccelerateLaunch
    AccelerateLaunch --> SDScripts
    TrainModel --> CommandExecutor
```

Sources: [kohya_gui/finetune_gui.py:1-60](), [kohya_gui/finetune_gui.py:504-510](), [kohya_gui/finetune_gui.py:34-46]()

### Model Architecture Support

```mermaid
graph LR
    subgraph "Fine-tuning Entry Point"
        TrainModel["train_model()<br/>finetune_gui.py:504"]
    end
    
    subgraph "Model Type Detection"
        SDXLCheck["sdxl_checkbox<br/>SDXL Detection"]
        Flux1Check["flux1_checkbox<br/>Flux.1 Detection"] 
        SD3Check["sd3_checkbox<br/>SD3 Detection"]
        StandardSD["Standard SD<br/>Default Path"]
    end
    
    subgraph "Training Scripts"
        SDXLTrain["sdxl_train.py<br/>SDXL Fine-tuning"]
        FluxTrain["flux_train.py<br/>Flux.1 Fine-tuning"]
        SD3Train["sd3_train.py<br/>SD3 Fine-tuning"]
        TrainDB["train_db.py<br/>Standard SD Fine-tuning"]
    end
    
    TrainModel --> SDXLCheck
    TrainModel --> Flux1Check
    TrainModel --> SD3Check
    TrainModel --> StandardSD
    
    SDXLCheck --> SDXLTrain
    Flux1Check --> FluxTrain
    SD3Check --> SD3Train
    StandardSD --> TrainDB
```

Sources: [kohya_gui/finetune_gui.py:852-859](), [kohya_gui/finetune_gui.py:862-868](), [kohya_gui/finetune_gui.py:871-877]()

## Configuration Management

Fine-tuning configuration is managed through JSON-based persistence with support for presets and parameter validation.

### Configuration System

| Component | Function | Description |
|-----------|----------|-------------|
| `save_configuration()` | Parameter persistence | Saves all training parameters to JSON file using `SaveConfigFile` [kohya_gui/finetune_gui.py:235-239]() |
| `open_configuration()` | Configuration loading | Loads parameters from JSON or TOML with preset support [kohya_gui/finetune_gui.py:281-300]() |
| `update_my_data()` | Parameter migration | Updates deprecated parameters and validates settings for UI consistency |
| Training presets | Preset management | Pre-configured parameter sets located in `presets/finetune/` [kohya_gui/finetune_gui.py:83-83]() |

The configuration system handles parameter validation and migration:

```mermaid
graph TB
    subgraph "Configuration Workflow"
        LoadConfig["open_configuration()<br/>finetune_gui.py:281"]
        ApplyPreset["apply_preset<br/>Preset Selection"]
        ValidateParams["update_my_data()<br/>Parameter Migration"]
        SaveConfig["save_configuration()<br/>finetune_gui.py:86"]
    end
    
    subgraph "Parameter Sources"
        JSONFile["JSON Config File<br/>User Configuration"]
        PresetFile["Preset File<br/>presets/finetune/*.json"]
        DefaultValues["Default Values<br/>Function Parameters"]
    end
    
    subgraph "Validation Pipeline"
        TypeConversion["Type Conversion<br/>String to Number"]
        DeprecatedUpdate["Deprecated Parameter<br/>Migration"]
        OptimizerUpdate["Optimizer Settings<br/>Validation"]
    end
    
    LoadConfig --> ApplyPreset
    ApplyPreset --> PresetFile
    LoadConfig --> JSONFile
    LoadConfig --> DefaultValues
    
    LoadConfig --> ValidateParams
    ValidateParams --> TypeConversion
    ValidateParams --> DeprecatedUpdate
    ValidateParams --> OptimizerUpdate
    
    ValidateParams --> SaveConfig
```

Sources: [kohya_gui/finetune_gui.py:86-241](), [kohya_gui/finetune_gui.py:281-305](), [kohya_gui/class_configuration_file.py:1-10]()

## Training Workflow

The fine-tuning workflow consists of data preparation, configuration validation, and model training phases.

### Data Preparation Pipeline

Fine-tuning requires specific metadata generation steps that differ from the folder-naming convention used in DreamBooth:

1. **Caption Metadata Generation**: Uses `merge_captions_to_metadata.py` to create a JSON database linking images to their captions [kohya_gui/finetune_gui.py:752-760]().
2. **Latent Metadata Generation**: Uses `prepare_buckets_latents.py` to organize images into resolution buckets and optionally pre-compute latents to disk [kohya_gui/finetune_gui.py:813-825]().
3. **Training Step Calculation**: Computes total training steps based on dataset size and repeats [kohya_gui/finetune_gui.py:614-630]().

```mermaid
graph TB
    subgraph "Data Preparation Phase"
        CheckDataset["Dataset Config Check<br/>dataset_config validation"]
        GenCaptions["generate_caption_database<br/>create_caption flag"]
        GenBuckets["generate_image_buckets<br/>create_buckets flag"]
    end
    
    subgraph "Caption Processing"
        MergeScript["merge_captions_to_metadata.py<br/>Caption Database Creation"]
        CaptionMeta["caption_metadata_filename<br/>Output File"]
        ImageFolder["image_folder<br/>Source Images"]
    end
    
    subgraph "Bucket Processing"
        PrepareScript["prepare_buckets_latents.py<br/>Bucket Generation"]
        LatentMeta["latent_metadata_filename<br/>Latent Cache"]
        BucketConfig["Bucket Configuration<br/>Resolution Parameters"]
    end
    
    CheckDataset --> GenCaptions
    CheckDataset --> GenBuckets
    
    GenCaptions --> MergeScript
    MergeScript --> CaptionMeta
    ImageFolder --> MergeScript
    
    GenBuckets --> PrepareScript
    PrepareScript --> LatentMeta
    BucketConfig --> PrepareScript
```

Sources: [kohya_gui/finetune_gui.py:752-836](), [kohya_gui/finetune_gui.py:125-126]()

### Training Execution

The training execution phase handles model-specific script selection and parameter configuration:

```mermaid
graph TB
    subgraph "Training Orchestration"
        TrainStart["train_model()<br/>Training Entry Point"]
        PathValidation["Path Validation<br/>Input/Output Validation"]
        StepCalculation["Step Calculation<br/>Training Duration"]
        ScriptSelection["Script Selection<br/>Model-specific Training"]
    end
    
    subgraph "Command Building"
        AccelerateCmd["accelerate launch<br/>Distributed Training Setup"]
        TrainingScript["Training Script<br/>Model-specific sd-scripts"]
        ConfigTOML["Configuration TOML<br/>Parameter Serialization"]
        CommandExec["Command Executor<br/>Process Management"]
    end
    
    TrainStart --> PathValidation
    PathValidation --> StepCalculation
    StepCalculation --> ScriptSelection
    
    ScriptSelection --> AccelerateCmd
    AccelerateCmd --> TrainingScript
    TrainingScript --> ConfigTOML
    ConfigTOML --> CommandExec
```

Sources: [kohya_gui/finetune_gui.py:504-1178](), [kohya_gui/finetune_gui.py:889-895](), [kohya_gui/finetune_gui.py:915-932]()

## Parameter Configuration

Fine-tuning supports extensive parameter configuration through integration with core training classes.

### Core Training Parameters

| Parameter Category | Key Parameters | Purpose |
|-------------------|----------------|---------|
| Learning Rate | `learning_rate`, `learning_rate_te1`, `learning_rate_te2` | Controls training speed for different model components [kohya_gui/finetune_gui.py:108-122]() |
| Metadata | `caption_metadata_filename`, `latent_metadata_filename` | Paths to the generated metadata files [kohya_gui/finetune_gui.py:105-106]() |
| Dataset | `dataset_repeats`, `image_folder` | Controls data iteration and source [kohya_gui/finetune_gui.py:95-112]() |
| Optimization | `optimizer`, `optimizer_args`, `lr_scheduler` | Selection of optimizer (e.g., AdamW, Adafactor) and scheduler [kohya_gui/finetune_gui.py:171-174]() |

### Advanced Configuration Options

The fine-tuning system inherits advanced configuration options from the `AdvancedTraining` class:

- **Memory Optimization**: `gradient_checkpointing`, `mem_eff_attn` [kohya_gui/finetune_gui.py:145-149]().
- **Precision Settings**: `full_fp16`, `full_bf16`, `mixed_precision` [kohya_gui/finetune_gui.py:116-124]().
- **Noise Configuration**: `noise_offset`, `adaptive_noise_scale`, `multires_noise_iterations` [kohya_gui/finetune_gui.py:176-180]().
- **Loss Functions**: `loss_type`, `huber_schedule`, `min_snr_gamma` [kohya_gui/finetune_gui.py:188-193]().

Sources: [kohya_gui/finetune_gui.py:86-200](), [kohya_gui/class_basic_training.py:1-10](), [kohya_gui/class_advanced_training.py:1-10]()

## Dataset Configuration Comparison

Fine-tuning distinguishes itself from DreamBooth by how datasets are defined:

| Feature | DreamBooth-style | Fine-tuning-style |
|---------|------------------|-------------------|
| **Structure** | Folder-based (e.g., `10_concept`) | Metadata-based (JSON/TOML) |
| **Captions** | Filename-based (`.txt` files) | Database-based (`metadata.json`) |
| **Latents** | Cached on the fly | Pre-cached to disk via `prepare_buckets_latents.py` |
| **Scaling** | Repeat count in folder name | `dataset_repeats` parameter |

Sources: [kohya_gui/finetune_gui.py:105-112](), [kohya_gui/dreambooth_gui.py:88-91](), [test/config/finetune-AdamW.json:13-35]()

---

# Page: Textual Inversion

# Textual Inversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kohya_gui/dreambooth_gui.py](kohya_gui/dreambooth_gui.py)
- [kohya_gui/finetune_gui.py](kohya_gui/finetune_gui.py)
- [kohya_gui/lora_gui.py](kohya_gui/lora_gui.py)
- [kohya_gui/textual_inversion_gui.py](kohya_gui/textual_inversion_gui.py)
- [test/config/Diag-OFT-AdamW8bit-toml.json](test/config/Diag-OFT-AdamW8bit-toml.json)
- [test/config/TI-AdamW8bit-toml.json](test/config/TI-AdamW8bit-toml.json)
- [test/config/locon-AdamW8bit-toml.json](test/config/locon-AdamW8bit-toml.json)
- [test/config/loha-Prodigy.json](test/config/loha-Prodigy.json)

</details>



## Overview

Textual Inversion is a technique for teaching Stable Diffusion models new concepts through optimization of word embedding vectors. The kohya_ss implementation provides a Gradio-based GUI through [kohya_gui/textual_inversion_gui.py:1-956]() that interfaces with the sd-scripts backend. Unlike LoRA training (page 3.1) or DreamBooth training (page 3.2), which modify model weights, Textual Inversion creates small embedding files that can be used with any compatible Stable Diffusion model.

The system executes training by calling either `train_textual_inversion.py` or `sdxl_train_textual_inversion.py` from sd-scripts, depending on the model type selected [kohya_gui/textual_inversion_gui.py:737-740]().

## System Architecture

### GUI Interface Structure

The Textual Inversion interface is implemented in [kohya_gui/textual_inversion_gui.py:1-956]() and integrates with the main kohya_gui system through shared components like `SourceModel`, `BasicTraining`, and `AdvancedTraining`.

```mermaid
flowchart TD
    A["kohya_gui.py"] --> B["textual_inversion_gui.py"]
    
    B --> C1["class SourceModel"]
    B --> C2["class BasicTraining"]
    B --> C3["class AdvancedTraining"]
    B --> C4["class Folders"]
    B --> C5["class ConfigurationFile"]
    B --> C6["class AccelerateLaunch"]
    B --> C7["class CommandExecutor"]
    
    subgraph "TI Specific Components"
        D1["token_string"]
        D2["init_word"]
        D3["num_vectors_per_token"]
        D4["weights"]
        D5["template"]
    end
    
    B --> D1
    B --> D2
    B --> D3
    B --> D4
    B --> D5
    
    B --> E["train_model()"]
    E --> F1["train_textual_inversion.py"]
    E --> F2["sdxl_train_textual_inversion.py"]
```

Sources: [kohya_gui/textual_inversion_gui.py:34-44](), [kohya_gui/textual_inversion_gui.py:140-145]()

### Function Architecture

The GUI utilizes a parameter-to-CLI adapter pattern where UI components are mapped to a dictionary and then serialized to a TOML configuration file for the backend scripts.

```mermaid
flowchart LR
    A["save_configuration()"] --> B["SaveConfigFile"]
    C["open_configuration()"] --> D["update_my_data()"]
    E["train_model()"] --> F["validate_args_setting()"]
    F --> G["write_toml_config()"]
    G --> H["AccelerateLaunch.run_cmd()"]
    H --> I["CommandExecutor.run()"]
    
    subgraph "Backend sd-scripts"
        J["train_textual_inversion.py"]
        K["sdxl_train_textual_inversion.py"]
    end
    
    I --> J
    I --> K
```

Sources: [kohya_gui/textual_inversion_gui.py:235-239](), [kohya_gui/textual_inversion_gui.py:530-534](), [kohya_gui/textual_inversion_gui.py:894-895]()

## How Textual Inversion Works

Textual Inversion focuses on optimizing token embeddings in the text encoder's embedding space rather than modifying the model weights. This creates a representation that helps the model better understand specific concepts from your training images.

```mermaid
flowchart LR
    A["Training Images"] --> B["Feature Extraction"]
    C["init_word"] --> D["Text Encoder"]
    D --> E["Initial Embedding Vector"]
    
    E --> F["Optimization Process"]
    B --> F
    
    F --> G["Updated Embedding Vector"]
    G --> H["Save as .safetensors"]
    
    subgraph "Natural Language Space"
        C
    end
    
    subgraph "Latent Space"
        E
        G
    end
    
    subgraph "Image Space"
        A
    end
```

Sources: [kohya_gui/textual_inversion_gui.py:140-145](), [test/config/TI-AdamW8bit-toml.json:21-54]()

## Configuration Components

### Source Model Configuration

The `SourceModel` class [kohya_gui/class_source_model.py]() handles base model selection and output configuration. The GUI determines whether to use the SDXL variant of the training script based on the `sdxl` checkbox [kohya_gui/textual_inversion_gui.py:737-740]().

### Basic Training Configuration

The `BasicTraining` class [kohya_gui/class_basic_training.py]() provides core training parameters like learning rate and batch size.

Key parameters in the training configuration [kohya_gui/textual_inversion_gui.py:90-110]():
- `learning_rate`: Controls embedding optimization speed.
- `stop_text_encoder_training`: Percentage of steps after which to stop training the text encoder.
- `train_batch_size`: Number of images processed per optimization step.

### Advanced Training Settings

The `AdvancedTraining` class [kohya_gui/class_advanced_training.py]() provides optimization techniques like gradient accumulation and noise offset.

Key advanced options [kohya_gui/textual_inversion_gui.py:160-167]():
- **Noise Offset**: Adds noise to the training process to improve dynamic range.
- **Gradient Accumulation Steps**: Accumulate gradients over multiple batches before updating weights.

### Folder Configuration

The `Folders` class [kohya_gui/class_folders.py]() manages directories for outputs, logs, and regularization data.

Main folder settings [kohya_gui/textual_inversion_gui.py:84-87]():
- **Output directory**: Where the trained embedding files will be saved.
- **Logging directory**: For TensorBoard logs.

## Textual Inversion Specific Parameters

Textual inversion requires specific parameters that are unique to embedding optimization, found in the `ti_tab` within `textual_inversion_gui.py`.

### Core TI Parameters

| Parameter | Code Variable | Description |
|-----------|---------------|-------------|
| **Token String** | `token_string` | The unique identifier (e.g., `*zxc*`) used in prompts to trigger the concept [kohya_gui/textual_inversion_gui.py:140](). |
| **Init Word** | `init_word` | An existing word used to initialize the embedding vector (e.g., "man" for a person) [kohya_gui/textual_inversion_gui.py:141](). |
| **Vectors per Token** | `num_vectors_per_token` | Number of embedding vectors used to represent the concept. More vectors allow for more detail but use more context window [kohya_gui/textual_inversion_gui.py:142](). |
| **Weights** | `weights` | Path to a pre-trained embedding to resume training from [kohya_gui/textual_inversion_gui.py:144](). |
| **Template** | `template` | Path to a text file containing prompt templates (e.g., "a photo of a {}") [kohya_gui/textual_inversion_gui.py:145](). |

Sources: [kohya_gui/textual_inversion_gui.py:140-145](), [test/config/TI-AdamW8bit-toml.json:21-83]()

### Parameter Validation

The `train_model` function performs specific validation for textual inversion:

- **Token Validation**: Both `token_string` and `init_word` must be provided [kohya_gui/textual_inversion_gui.py:576-582]().
- **Path Validation**: Uses `validate_file_path` and `validate_folder_path` for all directory inputs before launching the process [kohya_gui/textual_inversion_gui.py:545-571]().

## Training Execution Process

### Function Call Chain

```mermaid
sequenceDiagram
    participant User
    participant TI_GUI as "textual_inversion_gui.py"
    participant TM as "train_model()"
    participant AL as "AccelerateLaunch"
    participant CE as "CommandExecutor"
    
    User->>TI_GUI: Click "Train model"
    TI_GUI->>TM: Pass UI components
    TM->>TM: validate_args_setting()
    TM->>TM: build config_toml_data
    TM->>AL: run_cmd(args)
    AL->>CE: executor.run(cmd)
    CE->>Backend: python train_textual_inversion.py ...
```

Sources: [kohya_gui/textual_inversion_gui.py:530-534](), [kohya_gui/textual_inversion_gui.py:894-895]()

### Configuration Generation

The training configuration is serialized to TOML format and passed to sd-scripts via a temporary file [kohya_gui/textual_inversion_gui.py:826-872](). This TOML includes TI-specific keys:

```toml
token_string = "zxc"
init_word = "*"
num_vectors_per_token = 8
weights = ""
template = "style template"
```

Sources: [test/config/TI-AdamW8bit-toml.json:21-83]()

## Output Files and Usage

The primary output is a `.safetensors` or `.pt` file [kohya_gui/textual_inversion_gui.py:113]().

- **SD1.5/2.1**: Results in a single embedding file.
- **SDXL**: May produce embeddings optimized for the dual text encoders (CLIP-L and OpenCLIP-G).

To use the trained embedding, the file must be placed in the embeddings folder of an inference UI (like Automatic1111 or ComfyUI) and referenced by its filename or the `token_string` defined during training.

Sources: [kohya_gui/textual_inversion_gui.py:737-740](), [test/config/TI-AdamW8bit-toml.json:73-83]()

---

# Page: Flux.1 Training

# Flux.1 Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config example.toml](config example.toml)
- [kohya_gui/class_advanced_training.py](kohya_gui/class_advanced_training.py)
- [kohya_gui/class_flux1.py](kohya_gui/class_flux1.py)
- [kohya_gui/class_lora_tab.py](kohya_gui/class_lora_tab.py)
- [kohya_gui/flux_extract_lora_gui.py](kohya_gui/flux_extract_lora_gui.py)
- [kohya_gui/flux_merge_lora_gui.py](kohya_gui/flux_merge_lora_gui.py)
- [presets/lora/flux1D - adamw8bit fp8.json](presets/lora/flux1D - adamw8bit fp8.json)
- [test/config/t5clrs.json](test/config/t5clrs.json)

</details>



This document covers the Flux.1 training interface and configuration system within the kohya_ss GUI framework. The Flux.1 training module provides specialized configuration options for training diffusion models using the Flux.1 architecture, including advanced memory optimization, block-specific training controls, and multi-component model handling.

For general training configuration concepts, see **4.1 Basic Training Options** and **4.2 Advanced Training Options**. For information about other model architectures, see **3.1 LoRA Training** and **3.3 Fine-tuning**.

## System Architecture

The Flux.1 training system integrates with the broader kohya_ss training pipeline while providing specialized configuration for Flux.1-specific parameters and optimizations. It supports both standard Flux.1 (Dev/Schnell) and the Chroma variant.

### Flux.1 Training Integration

```mermaid
graph TB
    subgraph "Training Method Selection"
        MainGUI["kohya_gui.py"]
        LoRAGUI["lora_gui.py"]
        FinetuneGUI["finetune_gui.py"]
    end
    
    subgraph "Flux.1 Configuration"
        Flux1Class["flux1Training"]
        Flux1Accordion["Flux.1 Accordion"]
        ModelPaths["Model Path Configuration"]
        TrainingParams["Training Parameters"]
        MemoryOpts["Memory Optimization"]
        BlockConfig["Block Configuration"]
    end
    
    subgraph "Execution Pipeline"
        CommandExec["CommandExecutor"]
        AccelLaunch["AccelerateLaunch"]
        SDScripts["sd-scripts execution"]
    end
    
    subgraph "Configuration Management"
        ConfigSys["KohyaSSGUIConfig"]
        ConfigTOML["config.toml"]
    end
    
    MainGUI --> LoRAGUI
    MainGUI --> FinetuneGUI
    LoRAGUI --> Flux1Class
    FinetuneGUI --> Flux1Class
    
    Flux1Class --> Flux1Accordion
    Flux1Accordion --> ModelPaths
    Flux1Accordion --> TrainingParams
    Flux1Accordion --> MemoryOpts
    Flux1Accordion --> BlockConfig
    
    Flux1Class --> CommandExec
    CommandExec --> AccelLaunch
    AccelLaunch --> SDScripts
    
    ConfigSys --> ConfigTOML
    ConfigSys --> Flux1Class
    
    style Flux1Class fill:#f9f9f9
    style Flux1Accordion fill:#f0f0f0
    style SDScripts fill:#e8e8e8
```

Sources: [kohya_gui/class_flux1.py:1-337](), [kohya_gui/class_command_executor.py:1-94](), [kohya_gui/class_accelerate_launch.py:1-207]()

## Core Components

### flux1Training Class Structure

The `flux1Training` class handles the initialization of UI elements and the mapping of configuration keys to Gradio components.

```mermaid
graph TB
    subgraph "Initialization"
        Constructor["flux1Training.__init__()"]
        ConfigLoad["config: dict"]
        ModeFlags["finetuning: bool<br/>headless: bool<br/>training_type: str"]
        Checkbox["flux1_checkbox: gr.Checkbox"]
    end
    
    subgraph "UI Components"
        Accordion["flux1_accordion"]
        ModelComponents["Model Path Controls"]
        TrainingControls["Training Parameter Controls"]
        MemoryControls["Memory Optimization Controls"]
        BlockControls["Block Training Controls"]
        RankControls["Rank Configuration Controls"]
    end
    
    subgraph "Model Path Configuration"
        AEPath["ae: gr.Textbox"]
        CLIPLPath["clip_l: gr.Textbox"]
        T5XXLPath["t5xxl: gr.Textbox"]
        PathButtons["File Browser Buttons"]
    end
    
    subgraph "Training Parameters"
        FlowShift["discrete_flow_shift: gr.Number"]
        PredType["model_prediction_type: gr.Dropdown"]
        TimestepSampling["timestep_sampling: gr.Dropdown"]
        AttnMask["apply_t5_attn_mask: gr.Checkbox"]
        GuidanceScale["guidance_scale: gr.Number"]
        MaxTokenLen["t5xxl_max_token_length: gr.Number"]
    end
    
    Constructor --> ConfigLoad
    Constructor --> ModeFlags
    Constructor --> Checkbox
    Constructor --> Accordion
    
    Accordion --> ModelComponents
    Accordion --> TrainingControls
    Accordion --> MemoryControls
    Accordion --> BlockControls
    Accordion --> RankControls
    
    ModelComponents --> AEPath
    ModelComponents --> CLIPLPath
    ModelComponents --> T5XXLPath
    ModelComponents --> PathButtons
    
    TrainingControls --> FlowShift
    TrainingControls --> PredType
    TrainingControls --> TimestepSampling
    TrainingControls --> AttnMask
    TrainingControls --> GuidanceScale
    TrainingControls --> MaxTokenLen
    
    style Constructor fill:#f9f9f9
    style Accordion fill:#f0f0f0
    style ModelComponents fill:#e8e8e8
    style TrainingControls fill:#e8e8e8
```

Sources: [kohya_gui/class_flux1.py:9-23](), [kohya_gui/class_flux1.py:33-91](), [kohya_gui/class_flux1.py:92-122]()

## Configuration Categories

### Model Variant Handling (Chroma)
The GUI supports a specialized `model_type` dropdown for `flux` or `chroma`. The `chroma` variant (based on FLUX.1-schnell) omits the CLIP-L text encoder and recommends setting `guidance_scale=0.0` and `apply_t5_attn_mask=True` [kohya_gui/class_flux1.py:40-50]().

### Model Path Configuration
Flux.1 training requires multiple distinct model files. Unlike SD1.5 or SDXL, these are often provided as separate tensors:

| Component | Purpose | Configuration Key | UI Control |
|-----------|---------|-------------------|------------|
| **VAE** | Variational Autoencoder | `flux1.ae` | `ae` textbox [kohya_gui/class_flux1.py:53-58]() |
| **CLIP-L** | CLIP Large text encoder | `flux1.clip_l` | `clip_l` textbox [kohya_gui/class_flux1.py:75-81]() |
| **T5-XXL** | T5-XXL text encoder | `flux1.t5xxl` | `t5xxl` textbox [kohya_gui/class_flux1.py:94-99]() |

Sources: [kohya_gui/class_flux1.py:53-111]()

### Training Parameters
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `discrete_flow_shift` | Number | 3.0 | Euler Discrete Scheduler shift [kohya_gui/class_flux1.py:114-122]() |
| `model_prediction_type` | Dropdown | "sigma_scaled" | raw, additive, or sigma_scaled [kohya_gui/class_flux1.py:123-130]() |
| `timestep_sampling` | Dropdown | "sigma" | Sampling method (flux_shift, sigma, shift, sigmoid, uniform) [kohya_gui/class_flux1.py:131-136]() |
| `apply_t5_attn_mask` | Checkbox | False | Apply mask to T5 and double blocks [kohya_gui/class_flux1.py:137-142]() |
| `guidance_scale` | Number | 3.5 | Training guidance scale [kohya_gui/class_flux1.py:155-162]() |

Sources: [kohya_gui/class_flux1.py:114-162]()

## Memory Optimization Features

Flux.1 is a high-parameter DiT (Diffusion Transformer) model requiring significant VRAM. The GUI provides several optimization toggles:

- **Cache Text Encoder Outputs**: Saves T5/CLIP outputs to VRAM or disk (`flux1_cache_text_encoder_outputs_to_disk`) to avoid re-encoding [kohya_gui/class_flux1.py:181-196]().
- **Block Swapping**: Allows offloading `single_blocks` or `double_blocks` to CPU to save VRAM [kohya_gui/class_flux1.py:214-231]().
- **Blockwise Fused Optimizers**: Specifically for fine-tuning, this uses fused backward passes to reduce memory overhead [kohya_gui/class_flux1.py:234-242]().

Sources: [kohya_gui/class_flux1.py:181-253]()

## LoRA Specific Tools

Beyond training, the repository includes Flux-specific LoRA utilities located in the LoRA Tools tab [kohya_gui/class_lora_tab.py:24-31]().

### Flux LoRA Extraction
The `gradio_flux_extract_lora_tab` facilitates extracting a LoRA from a finetuned Flux model by comparing it against the original base model [kohya_gui/flux_extract_lora_gui.py:105-108](). It uses `sd-scripts/networks/flux_extract_lora.py` [kohya_gui/flux_extract_lora_gui.py:64]().

### Flux LoRA Merging
The `GradioFluxMergeLoRaTab` allows merging up to 4 Flux LoRAs into a Flux base model or merging them together [kohya_gui/flux_merge_lora_gui.py:86-89]().

Sources: [kohya_gui/flux_extract_lora_gui.py:26-96](), [kohya_gui/flux_merge_lora_gui.py:50-200]()

## Advanced Block Configuration

### Block Training Control
For LoRA training, users can target specific transformer blocks using indices:

```mermaid
graph TB
    subgraph "Block Training Configuration"
        TrainBlocks["train_blocks: Dropdown"]
        DoubleIndices["train_double_block_indices: Textbox"]
        SingleIndices["train_single_block_indices: Textbox"]
    end
    
    subgraph "Block Index Formats"
        IntList["Integer List: '0,1,5,8'"]
        IntRange["Integer Range: '0,1,4-5,7'"]
        AllBlocks["All Blocks: 'all'"]
        NoBlocks["No Blocks: 'none'"]
    end
    
    TrainBlocks --> DoubleIndices
    TrainBlocks --> SingleIndices
    
    DoubleIndices --> IntList
    DoubleIndices --> IntRange
    DoubleIndices --> AllBlocks
    
    SingleIndices --> IntList
    SingleIndices --> IntRange
    SingleIndices --> AllBlocks
```

Sources: [kohya_gui/class_flux1.py:150-155](), [kohya_gui/class_flux1.py:262-273]()

### Fine-grained Rank Configuration
Flux.1 LoRA allows setting independent ranks for different components of the transformer blocks:
- **Image/Text Attention**: `img_attn_dim`, `txt_attn_dim` [kohya_gui/class_flux1.py:277-290]()
- **MLP Layers**: `img_mlp_dim`, `txt_mlp_dim` [kohya_gui/class_flux1.py:291-304]()
- **Modulation**: `img_mod_dim`, `txt_mod_dim` [kohya_gui/class_flux1.py:305-318]()

Sources: [kohya_gui/class_flux1.py:275-331]()

## Integration with Training Pipeline

The interface uses dynamic visibility control to show/hide the Flux.1 accordion based on the `flux1_checkbox` [kohya_gui/class_flux1.py:332-336](). When training is initiated, these parameters are converted into CLI arguments for `flux_train.py` or `flux_train_network.py` via the `CommandExecutor`.

Sources: [kohya_gui/class_flux1.py:332-336](), [kohya_gui/class_command_executor.py:1-94]()

---

# Page: Training Configuration

# Training Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config example.toml](config example.toml)
- [kohya_gui/class_advanced_training.py](kohya_gui/class_advanced_training.py)
- [kohya_gui/class_basic_training.py](kohya_gui/class_basic_training.py)
- [kohya_gui/class_configuration_file.py](kohya_gui/class_configuration_file.py)
- [kohya_gui/class_flux1.py](kohya_gui/class_flux1.py)
- [kohya_gui/class_source_model.py](kohya_gui/class_source_model.py)
- [kohya_gui/common_gui.py](kohya_gui/common_gui.py)

</details>



## Purpose and Scope

This document covers the training configuration system in `kohya_ss`, which manages parameter settings, validation, and persistence for various diffusion model training methods. The configuration system provides both basic and advanced parameter controls through a unified GUI interface that generates command-line arguments for the underlying `sd-scripts` training scripts.

The system relies on a duality between **JSON** files (used to save/load the GUI state) and **TOML** files (used to pass arguments to the backend training scripts).

*   For information about the specific training GUI implementations, see [LoRA Training](#3.1), [DreamBooth Training](#3.2), [Fine-tuning](#3.3), and [Textual Inversion](#3.4).
*   For details about the underlying training execution, see [Advanced Features](#6).

## Configuration Architecture

The training configuration system is built around a modular class hierarchy that separates basic and advanced parameters, with specialized handling for different training types.

### Configuration Class Structure

```mermaid
graph TB
    ["BasicTraining"] -- "kohya_gui/class_basic_training.py" --> LoRAGUI["lora_gui.py"]
    ["AdvancedTraining"] -- "kohya_gui/class_advanced_training.py" --> LoRAGUI
    ["SourceModel"] -- "kohya_gui/class_source_model.py" --> LoRAGUI
    ["ConfigurationFile"] -- "kohya_gui/class_configuration_file.py" --> LoRAGUI
    ["flux1Training"] -- "kohya_gui/class_flux1.py" --> LoRAGUI
    
    subgraph "Training Type Handlers"
        LoRAGUI["lora_gui.py<br/>save_configuration()<br/>open_configuration()<br/>train_model()"]
        DreamBoothGUI["dreambooth_gui.py"]
        FinetuneGUI["finetune_gui.py"]
    end
    
    subgraph "Utilities"
        CommonGUI["common_gui.py<br/>calculate_max_train_steps()"]
        AccelerateLaunch["class_accelerate_launch.py"]
    end
    
    LoRAGUI --- CommonGUI
    DreamBoothGUI --- CommonGUI
    LoRAGUI --- AccelerateLaunch
```

Sources: [kohya_gui/class_basic_training.py:9-33](), [kohya_gui/class_advanced_training.py:13-46](), [kohya_gui/class_source_model.py:33-51](), [kohya_gui/class_configuration_file.py:10-36](), [kohya_gui/class_flux1.py:9-22]()

### Parameter Flow and Processing

The system bridges the gap between the Gradio frontend and the `sd-scripts` CLI.

```mermaid
graph LR
    subgraph "Natural Language Space (GUI)"
        UI["Gradio UI<br/>Slider: 'Train batch size'<br/>Checkbox: 'Cache latents'"]
    end
    
    subgraph "Code Entity Space (Backend)"
        ["BasicTraining.train_batch_size"]
        ["AdvancedTraining.gradient_accumulation_steps"]
        ["ConfigurationFile.config_file_name"]
    end
    
    subgraph "Execution"
        ["calculate_max_train_steps()"]
        ["run_cmd()"]
        ["train_network.py"]
    end
    
    UI --> ["BasicTraining.train_batch_size"]
    ["BasicTraining.train_batch_size"] --> ["calculate_max_train_steps()"]
    ["calculate_max_train_steps()"] --> ["run_cmd()"]
    ["run_cmd()"] --> ["train_network.py"]
```

Sources: [kohya_gui/common_gui.py:104-119](), [kohya_gui/class_basic_training.py:89-95](), [kohya_gui/class_advanced_training.py:81-88]()

## Basic Training Parameters

The `BasicTraining` class manages fundamental parameters common across all training types. These control the core training loop and optimization. For full details, see [Basic Training Options](#4.1).

### Core Training Controls
The class initializes UI components for batch size, epochs, and steps [kohya_gui/class_basic_training.py:82-129](). It also handles the `caption_extension` for dataset processing [kohya_gui/class_basic_training.py:124-129]().

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `train_batch_size` | `gr.Slider` | Samples per training batch | 1 |
| `epoch` | `gr.Number` | Number of training epochs | 1 |
| `max_train_steps` | `gr.Number` | Overrides total steps if > 0 | 1600 |
| `seed` | `gr.Number` | Random seed for reproducibility | 0 |

Sources: [kohya_gui/class_basic_training.py:87-144]()

## Advanced Training Parameters

The `AdvancedTraining` class provides sophisticated controls for optimization and regularization. For full details, see [Advanced Training Options](#4.2).

### Memory and Noise Optimization
Advanced options include `gradient_accumulation_steps` to simulate larger batches [kohya_gui/class_advanced_training.py:81-88]() and `noise_offset` to improve dynamic range in generated images [kohya_gui/class_advanced_training.py:404-411]().

### Loss Scheduling
The system supports `Scheduled Huber Loss`, allowing users to select between `huber`, `smooth_l1`, `l1`, and `l2` loss types [kohya_gui/class_advanced_training.py:147-152](), with schedules like `exponential` or `snr` [kohya_gui/class_advanced_training.py:153-162]().

Sources: [kohya_gui/class_advanced_training.py:145-179](), [kohya_gui/class_advanced_training.py:404-477]()

## Model and Dataset Configuration

The `SourceModel` class handles the selection of base models and output paths. For full details, see [Model and Dataset Configuration](#4.3).

*   **Model Detection**: Supports standard paths and HuggingFace identifiers like `runwayml/stable-diffusion-v1-5` [kohya_gui/class_source_model.py:114-116]().
*   **Dataset TOML**: Allows providing a specialized TOML file for complex dataset configurations (multiple folders, different resolutions) [kohya_gui/class_source_model.py:186-193]().
*   **Save Formats**: Models can be saved as `safetensors`, `ckpt`, or `diffusers` [kohya_gui/class_source_model.py:36-42]().

Sources: [kohya_gui/class_source_model.py:33-200]()

## Configuration Management

The `ConfigurationFile` class manages the persistence of GUI states into JSON files, typically stored in the `./presets` directory [kohya_gui/class_configuration_file.py:31-33]().

### Configuration Actions
*   **Load**: Reads a JSON file and populates the Gradio components.
*   **Save**: Serializes the current state of all registered fields.
*   **Refresh**: Updates the dropdown list of available configuration presets [kohya_gui/class_configuration_file.py:69-77]().

Sources: [kohya_gui/class_configuration_file.py:52-95]()

## Child Pages
- [Basic Training Options](#4.1) — Learning rates, optimizers, and batch settings.
- [Advanced Training Options](#4.2) — Noise offset, Huber loss, and memory optimizations.
- [Model and Dataset Configuration](#4.3) — Path management and dataset TOML structures.

---

# Page: Basic Training Options

# Basic Training Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/LoRA/options.md](docs/LoRA/options.md)
- [kohya_gui/class_basic_training.py](kohya_gui/class_basic_training.py)
- [kohya_gui/class_configuration_file.py](kohya_gui/class_configuration_file.py)
- [kohya_gui/class_source_model.py](kohya_gui/class_source_model.py)
- [kohya_gui/common_gui.py](kohya_gui/common_gui.py)
- [setup/tkinter_preflight.sh](setup/tkinter_preflight.sh)
- [test/config/SDXL-Standard-Adafactor.json](test/config/SDXL-Standard-Adafactor.json)
- [test/config/SDXL-Standard-AdamW.json](test/config/SDXL-Standard-AdamW.json)
- [test/config/SDXL-Standard-AdamW8bit.json](test/config/SDXL-Standard-AdamW8bit.json)

</details>



This page documents the fundamental training parameters managed by the `BasicTraining` class in Kohya_ss. These core options control learning rates, batch sizes, epochs, and essential training settings that apply across all training methods (LoRA, DreamBooth, Textual Inversion, and Fine-tuning).

## BasicTraining Class Architecture

The `BasicTraining` class [kohya_gui/class_basic_training.py:9-21]() provides a unified interface for core training parameters. It initializes Gradio UI components and manages parameter configuration.

```mermaid
flowchart TD
    subgraph "Training GUI Integration"
        lora_gui["lora_gui.py"] --> BasicTraining["BasicTraining Class"]
        dreambooth_gui["dreambooth_gui.py"] --> BasicTraining
        finetune_gui["finetune_gui.py"] --> BasicTraining
    end
    
    subgraph "BasicTraining Parameter Groups"
        BasicTraining --> init_training_controls["init_training_controls()"]
        BasicTraining --> init_precision_and_resources_controls["init_precision_and_resources_controls()"]
        BasicTraining --> init_lr_and_optimizer_controls["init_lr_and_optimizer_controls()"]
        BasicTraining --> init_learning_rate_controls["init_learning_rate_controls()"]
        BasicTraining --> init_scheduler_controls["init_scheduler_controls()"]
        BasicTraining --> init_resolution_and_bucket_controls["init_resolution_and_bucket_controls()"]
    end
```

Sources: [kohya_gui/class_basic_training.py:9-80]()

## Parameter Flow Architecture

The `BasicTraining` class creates UI components that feed parameters into the training execution pipeline. Parameters are collected into a dictionary and then converted to CLI arguments for the `sd-scripts` backend.

```mermaid
flowchart LR
    subgraph "UI Component Creation"
        BasicTraining_init["BasicTraining.initialize_ui_components()"] --> train_batch_size["self.train_batch_size"]
        BasicTraining_init --> learning_rate["self.learning_rate"]
        BasicTraining_init --> lr_scheduler["self.lr_scheduler"]
        BasicTraining_init --> optimizer["self.optimizer"]
    end
    
    subgraph "Parameter Collection"
        train_batch_size --> save_config["ConfigurationFile.save_configuration()"]
        learning_rate --> save_config
        optimizer --> save_config
        
        save_config --> train_model_func["train_model()"]
    end
    
    subgraph "Training Execution"
        train_model_func --> sd_scripts_execution["sd-scripts: train_network.py / sdxl_train.py"]
    end
```

Sources: [kohya_gui/class_basic_training.py:61-80](), [kohya_gui/class_configuration_file.py:52-96]()

## Training Controls

The `init_training_controls()` method [kohya_gui/class_basic_training.py:82-130]() creates UI components for core training loop parameters.

| Parameter | UI Component | Description | Default | Code Reference |
|-----------|--------------|-------------|---------|----------------|
| Train batch size | `gr.Slider` | Number of images processed per training step | 1 | [kohya_gui/class_basic_training.py:89-95]() |
| Epoch | `gr.Number` | Number of complete passes through training dataset | 1 | [kohya_gui/class_basic_training.py:97-99]() |
| Max train epochs | `gr.Number` | Override for total training epochs (0 = no override) | 0 | [kohya_gui/class_basic_training.py:101-108]() |
| Max train steps | `gr.Number` | Override for total training steps (0 = no override) | 1600 | [kohya_gui/class_basic_training.py:109-116]() |
| Save every N epochs | `gr.Number` | How often to save model checkpoints | 1 | [kohya_gui/class_basic_training.py:118-122]() |
| Caption extension | `gr.Dropdown` | File extension for caption files (.txt, .cap, etc.) | .txt | [kohya_gui/class_basic_training.py:124-129]() |

### Max Train Steps Calculation
The total steps are calculated based on the dataset size and parameters:
`max_train_steps = ceil(total_steps / train_batch_size / gradient_accumulation_steps * epoch * reg_factor)`
Sources: [kohya_gui/common_gui.py:104-120]()

## Precision and Resources Controls

The `init_precision_and_resources_controls()` method [kohya_gui/class_basic_training.py:131-154]() manages system resource utilization.

| Parameter | UI Component | Description | Default | Code Reference |
|-----------|--------------|-------------|---------|----------------|
| Seed | `gr.Number` | Random seed for reproducibility (0 = random) | 0 | [kohya_gui/class_basic_training.py:137-144]() |
| Cache latents | `gr.Checkbox` | Cache latent representations to speed up training | true | [kohya_gui/class_basic_training.py:146-149]() |
| Cache latents to disk | `gr.Checkbox` | Store cached latents on disk instead of memory | false | [kohya_gui/class_basic_training.py:151-154]() |

Sources: [kohya_gui/class_basic_training.py:131-154]()

## Learning Rate Configuration

Learning rate (LR) configuration is handled through multiple methods to accommodate standard and SDXL models.

### Learning Rate Controls Implementation

The UI provides granular control over different model components:

| Parameter | UI Component | Description | Default | Code Reference |
|-----------|--------------|-------------|---------|----------------|
| Learning rate | `gr.Number` | Primary learning rate for the model | 1e-6 | [kohya_gui/class_basic_training.py:255-261]() |
| Learning rate TE | `gr.Number` | LR for Text Encoder (SD1.5/2.x) | 1e-6 | [kohya_gui/class_basic_training.py:263-269]() |
| Learning rate TE1 | `gr.Number` | LR for Text Encoder 1 (SDXL) | 1e-6 | [kohya_gui/class_basic_training.py:271-277]() |
| Learning rate TE2 | `gr.Number` | LR for Text Encoder 2 (SDXL) | 1e-6 | [kohya_gui/class_basic_training.py:279-285]() |
| LR Scheduler | `gr.Dropdown` | How LR changes during training | constant | [kohya_gui/class_basic_training.py:162-178]() |
| LR warmup | `gr.Slider` | Percentage of total steps for warmup | 0 | [kohya_gui/class_basic_training.py:287-293]() |

### SDXL Learning Rate Visibility Control
The `update_learning_rate_te()` method [kohya_gui/class_basic_training.py:426-450]() dynamically shows/hides Text Encoder learning rate inputs based on the `sdxl_checkbox` state.

```mermaid
flowchart TD
    subgraph "SDXL LR Toggle Logic"
        sdxl_check["sdxl_checkbox == True?"] --> |Yes| show_sdxl_te["Show TE1 & TE2\nHide standard TE"]
        sdxl_check --> |No| show_std_te["Show standard TE\nHide TE1 & TE2"]
    end
```

Sources: [kohya_gui/class_basic_training.py:249-340](), [kohya_gui/class_basic_training.py:426-450]()

## Optimizers

The GUI supports a wide variety of optimizers, including memory-efficient 8-bit variants and advanced adaptive optimizers like Prodigy.

| Optimizer | Description | Reference |
|-----------|-------------|-----------|
| **AdamW / AdamW8bit** | Standard weight decay Adam; 8-bit reduces VRAM. | [test/config/SDXL-Standard-AdamW8bit.json:60]() |
| **Prodigy** | Adaptive optimizer that attempts to find the optimal LR. | [kohya_gui/class_basic_training.py:204]() |
| **DAdaptation** | D-Adaptation for learning rate-free training. | [kohya_gui/class_basic_training.py:199]() |
| **Lion / Lion8bit** | Memory efficient optimizer from Google. | [kohya_gui/class_basic_training.py:202]() |
| **Adafactor** | Low-memory optimizer. | [test/config/SDXL-Standard-Adafactor.json:62]() |

Sources: [kohya_gui/class_basic_training.py:192-214]()

## Resolution and Bucketing

The `init_resolution_and_bucket_controls()` method [kohya_gui/class_basic_training.py:365-406]() handles image dimensions and the aspect ratio bucketing system.

| Parameter | Description | Default |
|-----------|-------------|---------|
| **Max resolution** | Maximum height,width for training (e.g., "1024,1024"). | "512,512" |
| **Enable bucket** | Group images of similar aspect ratios to minimize padding. | True |
| **Min/Max bucket reso** | The resolution range allowed for buckets. | 256 / 2048 |
| **Bucket reso steps** | Step size for bucket dimensions. | 64 |

```mermaid
flowchart LR
    subgraph "Bucket Resolution Logic"
        img["Training Image"] --> aspect["Calculate Aspect Ratio"]
        aspect --> bucket["Assign to closest Bucket\n(step: bucket_reso_steps)"]
        bucket --> batch["Form Batch from same Bucket"]
    end
```

Sources: [kohya_gui/class_basic_training.py:365-406](), [test/config/SDXL-Standard-AdamW.json:9-10]()

## Configuration Management

The `ConfigurationFile` class [kohya_gui/class_configuration_file.py:10-13]() handles the persistence of these basic options into JSON files, typically stored in the `presets` directory [kohya_gui/class_configuration_file.py:31-33]().

```mermaid
flowchart LR
    subgraph "Config Lifecycle"
        GUI["GUI Fields"] -- "💾 Save" --> JSON["JSON Config File"]
        JSON -- "↩️ Load" --> GUI
        JSON -- "Convert" --> TOML["TOML (for sd-scripts)"]
    end
```

Sources: [kohya_gui/class_configuration_file.py:52-96]()

---

# Page: Advanced Training Options

# Advanced Training Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config example.toml](config example.toml)
- [kohya_gui/class_advanced_training.py](kohya_gui/class_advanced_training.py)
- [kohya_gui/class_flux1.py](kohya_gui/class_flux1.py)
- [kohya_gui/class_huggingface.py](kohya_gui/class_huggingface.py)
- [kohya_gui/class_metadata.py](kohya_gui/class_metadata.py)
- [kohya_gui/class_sdxl_parameters.py](kohya_gui/class_sdxl_parameters.py)
- [test/config/dreambooth-AdamW8bit-masked_loss-toml.json](test/config/dreambooth-AdamW8bit-masked_loss-toml.json)
- [test/config/locon-AdamW8bit-masked_loss-toml.json](test/config/locon-AdamW8bit-masked_loss-toml.json)

</details>



## Purpose and Scope

This document covers the advanced training parameters and optimization techniques available in the kohya_ss training system. These parameters provide fine-grained control over training behavior, memory optimization, and specialized configurations beyond the basic training settings covered in [Basic Training Options](4.1).

Advanced training options encompass memory management, optimization techniques, loss function configurations, checkpoint management, and distributed training settings. For model-specific configurations like SDXL or Flux.1 parameters, see [Model and Dataset Configuration](4.3).

## Advanced Training Parameter Architecture

The advanced training system is organized into several interconnected configuration classes that manage different aspects of the training process. The `AdvancedTraining` class serves as the primary container for these settings.

### Core Advanced Training Components

```mermaid
graph TB
    subgraph "GUI Layer"
        LoRAGUI["lora_gui.py"]
        DreamBoothGUI["dreambooth_gui.py"]
        FineTuneGUI["finetune_gui.py"]
        TIGUI["textual_inversion_gui.py"]
    end
    
    subgraph "Configuration Classes"
        AdvTraining["AdvancedTraining"]
        AccelLaunch["AccelerateLaunch"]
        Flux1Training["flux1Training"]
        SDXLParams["SDXLParameters"]
    end
    
    subgraph "Parameter Categories"
        MemOpt["Memory Optimization"]
        LossConfig["Loss Configuration"]
        SaveConfig["Checkpoint Management"]
        DistTraining["Distributed Training"]
        NoiseConfig["Noise Configuration"]
        MaskedLoss["Masked Loss"]
    end
    
    LoRAGUI --> AdvTraining
    DreamBoothGUI --> AdvTraining
    FineTuneGUI --> AdvTraining
    TIGUI --> AdvTraining
    
    AdvTraining --> MemOpt
    AdvTraining --> LossConfig
    AdvTraining --> SaveConfig
    AdvTraining --> NoiseConfig
    AdvTraining --> MaskedLoss
    
    style AdvTraining fill:#e1f5fe
    style AccelLaunch fill:#fff3e0
```

Sources: [kohya_gui/class_advanced_training.py:13-47](), [kohya_gui/class_flux1.py:9-22](), [kohya_gui/class_sdxl_parameters.py:4-18]()

## Memory Optimization Parameters

### Precision and Memory Management

The `AdvancedTraining` class provides several memory optimization options that directly impact VRAM usage and training performance:

| Parameter | Purpose | Implementation |
|-----------|---------|----------------|
| `fp8_base` | Use FP8 precision for base model | [kohya_gui/class_advanced_training.py:251-255]() |
| `fp8_base_unet` | FP8 for UNet, bf16/fp16 for CLIP-L | [kohya_gui/class_advanced_training.py:256-260]() |
| `full_fp16` | Full FP16 training (experimental) | [kohya_gui/class_advanced_training.py:261-264]() |
| `full_bf16` | Full BF16 training (experimental) | [kohya_gui/class_advanced_training.py:265-269]() |
| `gradient_accumulation_steps` | Updates accumulated before backward pass | [kohya_gui/class_advanced_training.py:81-88]() |
| `gradient_checkpointing` | Recompute activations during backward pass | [kohya_gui/class_advanced_training.py:295-300]() |

### SDXL-Specific Memory Optimizations

SDXL training includes specialized memory management handled by `SDXLParameters`:

*   **Cache Text Encoder Outputs**: Reduces GPU memory by caching CLIP outputs [kohya_gui/class_sdxl_parameters.py:24-29]().
*   **No Half VAE**: Prevents NaNs by keeping VAE in full precision [kohya_gui/class_sdxl_parameters.py:30-34]().
*   **Fused Backward Pass**: Memory optimization specifically for AdaFactor optimizer [kohya_gui/class_sdxl_parameters.py:35-40]().

Sources: [kohya_gui/class_advanced_training.py:251-269](), [kohya_gui/class_sdxl_parameters.py:19-53]()

## Loss Function Configuration

### Scheduled Huber Loss

The system supports multiple loss functions with configurable scheduling to improve training stability:

```mermaid
graph LR
    subgraph "Loss Configuration"
        LossType["loss_type"]
        HuberSched["huber_schedule"]
        HuberC["huber_c"]
    end
    
    subgraph "Loss Types"
        L2["l2"]
        L1["l1"] 
        Huber["huber"]
        SmoothL1["smooth_l1"]
    end
    
    subgraph "Scheduling Options"
        Constant["constant"]
        Exponential["exponential"]
        SNR["snr"]
    end
    
    LossType --> L2
    LossType --> L1
    LossType --> Huber
    LossType --> SmoothL1
    
    HuberSched --> Constant
    HuberSched --> Exponential
    HuberSched --> SNR
```

Sources: [kohya_gui/class_advanced_training.py:145-178]()

### Masked Loss and Noise Configuration

Advanced noise configuration and regional loss control:

*   **Masked Loss**: Allows focusing training on specific regions of images using masks [kohya_gui/class_advanced_training.py:321-325]().
*   **Noise Offset**: Adds offset to noise to improve contrast/dynamic range [kohya_gui/class_advanced_training.py:421-425]().
*   **Multires Noise**: Hierarchical noise generation for better structural learning [kohya_gui/class_advanced_training.py:445-450]().
*   **Min-SNR Gamma**: Stabilizes training by reweighting loss based on SNR [kohya_gui/class_advanced_training.py:314-320]().

Sources: [kohya_gui/class_advanced_training.py:314-325](), [kohya_gui/class_advanced_training.py:421-466]()

## Flux.1 Advanced Parameters

Flux.1 training introduces unique architectural parameters managed by `flux1Training`:

| Parameter | Purpose | Implementation |
|-----------|---------|----------------|
| `discrete_flow_shift` | Euler Discrete Scheduler shift (default 3.0) | [kohya_gui/class_flux1.py:114-122]() |
| `model_prediction_type` | raw, additive, or sigma_scaled | [kohya_gui/class_flux1.py:123-130]() |
| `timestep_sampling` | flux_shift, sigma, shift, sigmoid, uniform | [kohya_gui/class_flux1.py:131-136]() |
| `apply_t5_attn_mask` | Apply mask to T5-XXL and double blocks | [kohya_gui/class_flux1.py:137-142]() |
| `train_blocks` | Select double, single, or all blocks | [kohya_gui/class_flux1.py:150-155]() |

Sources: [kohya_gui/class_flux1.py:112-162]()

## Checkpoint and State Management

### State Save and Resume

The system provides granular control over saving the training state, which allows for resuming training exactly where it left off:

```mermaid
graph TB
    subgraph "State Controls"
        SaveState["save_state"]
        SaveStateEnd["save_state_on_train_end"]
        Resume["resume"]
    end
    
    subgraph "Storage Options"
        LocalDir["state_dir"]
        HFRepo["huggingface_repo_id"]
    end
    
    SaveState --> LocalDir
    SaveStateEnd --> LocalDir
    Resume --> LocalDir
    
    subgraph "HuggingFace Integration"
        HFSave["save_state_to_huggingface"]
        HFResume["resume_from_huggingface"]
    end
    
    HFSave --> HFRepo
    HFResume --> HFRepo
```

Sources: [kohya_gui/class_advanced_training.py:180-210](), [kohya_gui/class_huggingface.py:68-77]()

## Token and Caption Management

### Advanced Caption Processing

The system provides sophisticated caption and token handling:

*   **Weighted Captions**: Enables support for prompt weighting (e.g., `(word:1.2)`) [kohya_gui/class_advanced_training.py:89-92]().
*   **No Token Padding**: Disables padding of captions to max length, useful for certain fine-tuning styles [kohya_gui/class_advanced_training.py:77-80]().
*   **Keep Tokens**: Preserves a specific number of tokens from being shuffled [config example.toml:92]().
*   **Caption Dropout**: Randomly drops captions or tags during training to improve model robustness [config example.toml:77-78]().

Sources: [kohya_gui/class_advanced_training.py:76-92](), [config example.toml:77-92]()

## Metadata Integration

The `MetaData` class allows embedding custom information into the generated `safetensors` files:

*   **Title/Author**: Descriptive fields for identification [kohya_gui/class_metadata.py:14-25]().
*   **Description/License**: Legal and usage information [kohya_gui/class_metadata.py:26-38]().
*   **Tags**: Comma-separated tags for model indexing [kohya_gui/class_metadata.py:39-44]().

Sources: [kohya_gui/class_metadata.py:6-45]()

---

# Page: Model and Dataset Configuration

# Model and Dataset Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/image_folder_structure.md](docs/image_folder_structure.md)
- [kohya_gui/class_basic_training.py](kohya_gui/class_basic_training.py)
- [kohya_gui/class_configuration_file.py](kohya_gui/class_configuration_file.py)
- [kohya_gui/class_huggingface.py](kohya_gui/class_huggingface.py)
- [kohya_gui/class_source_model.py](kohya_gui/class_source_model.py)
- [kohya_gui/common_gui.py](kohya_gui/common_gui.py)
- [kohya_gui/sd_modeltype.py](kohya_gui/sd_modeltype.py)
- [setup/tkinter_preflight.sh](setup/tkinter_preflight.sh)
- [test/config/SDXL-Standard-Adafactor.json](test/config/SDXL-Standard-Adafactor.json)
- [test/config/SDXL-Standard-AdamW.json](test/config/SDXL-Standard-AdamW.json)
- [test/config/SDXL-Standard-AdamW8bit.json](test/config/SDXL-Standard-AdamW8bit.json)

</details>



This document covers the configuration of source models and training datasets within the Kohya SS training system. This includes selecting pretrained models, configuring training data directories, managing dataset configuration files, handling model type auto-detection, and managing configuration presets.

## Overview

The model and dataset configuration system manages the selection and setup of source models and training data before training begins. This system handles model type detection, dataset path management, and configuration file operations through the `SourceModel`, `SDModelType`, and `ConfigurationFile` classes.

```mermaid
graph TD
    User["User Input"] --> SourceModel["SourceModel Class"]
    User --> ConfigFile["ConfigurationFile Class"]
    
    SourceModel --> ModelSelection["pretrained_model_name_or_path"]
    SourceModel --> DatasetSelection["train_data_dir"]
    SourceModel --> TomlConfig["dataset_config"]
    SourceModel --> SDModelType["SDModelType Detection"]
    
    ConfigFile --> LoadConfig["Load Configuration"]
    ConfigFile --> SaveConfig["Save Configuration"]
    
    ModelSelection --> DefaultModels["default_models list"]
    ModelSelection --> LocalModels["Local Model Files"]
    
    DatasetSelection --> TrainingData["Training Images"]
    TomlConfig --> DatasetToml["Dataset TOML Files"]
    
    SDModelType --> V1["SD1 Detection"]
    SDModelType --> V2["SD2 Detection"]
    SDModelType --> SDXL["SDXL Detection"]
    SDModelType --> SD3["SD3 Detection"]
    SDModelType --> Flux["FLUX.1 Detection"]
    
    LoadConfig --> JSONPresets["JSON Preset Files"]
    SaveConfig --> JSONPresets
```

Sources: [kohya_gui/class_source_model.py:1-379](), [kohya_gui/class_configuration_file.py:10-104](), [kohya_gui/sd_modeltype.py:17-66]()

## Source Model Configuration

The `SourceModel` class manages the selection and configuration of pretrained models. It provides a comprehensive interface for model selection, type detection, and output configuration.

### Model Selection and Detection

The system provides multiple ways to select source models and includes an auto-detection mechanism (`SDModelType`) that inspects the internal keys of `.safetensors` files to identify the architecture.

```mermaid
graph LR
    ModelInput["pretrained_model_name_or_path"] --> DefaultModels["Default Model List"]
    ModelInput --> LocalFiles["Local Model Files"]
    ModelInput --> HuggingFace["Hugging Face Integration"]
    
    subgraph "SDModelType Detection Logic"
    LocalFiles --> SafeOpen["safe_open()"]
    SafeOpen --> KeyCheck{"Check Keys"}
    KeyCheck -- "model.diffusion_model.x_embedder..." --> SD3["SD3"]
    KeyCheck -- "double_blocks.0.img_attn..." --> FLUX["FLUX.1"]
    KeyCheck -- "conditioner." --> SDXL["SDXL"]
    KeyCheck -- "cond_stage_model.model." --> SD2["SD2"]
    KeyCheck -- "model." --> SD1["SD1"]
    end
```

The `SDModelType` class implementation uses specific key prefixes to determine the model architecture, ensuring that training parameters (like `sdxl_checkbox` or `v2`) are correctly applied based on the source weights [kohya_gui/sd_modeltype.py:17-48]().

Sources: [kohya_gui/class_source_model.py:20-30](), [kohya_gui/class_source_model.py:111-149](), [kohya_gui/sd_modeltype.py:17-66]()

### Model Type Checkbox Behavior

The GUI uses a set of checkboxes to define the model architecture for the training script. The `toggle_checkboxes` function in `SourceModel` manages mutual exclusivity between these types:

- **SDXL**: Enables SDXL-specific training logic [kohya_gui/class_source_model.py:265-280]().
- **SD3**: Specialized for Stable Diffusion 3 [kohya_gui/class_source_model.py:297-312]().
- **Flux.1**: Configures the environment for Flux models [kohya_gui/class_source_model.py:314-329]().
- **V2**: Used for SD 2.x models, often paired with `v_parameterization` [kohya_gui/class_source_model.py:246-263]().

Sources: [kohya_gui/class_source_model.py:246-329]()

## Dataset Preparation

Dataset configuration involves setting up the folder structure for images and optionally defining advanced settings in a TOML file.

### DreamBooth Folder Structure (repeats_name pattern)

For DreamBooth and LoRA training, the repository expects a specific folder naming convention to handle image repeats and concept naming.

| Folder Name Pattern | Description | Example |
|---------------------|-------------|---------|
| `{repeats}_{prompt}` | The folder name defines how many times each image is processed per epoch and the default prompt. | `30_cat` (30 repeats, concept "cat") |
| `regularization` | Optional folder containing images used to prevent overfitting. | `1_cat` (1 repeat, class images) |

**Note**: If a `.txt` or `.caption` file exists with the same name as an image, its content takes precedence over the folder name for the concept description [docs/image_folder_structure.md:52-57]().

Sources: [docs/image_folder_structure.md:1-50]()

### Dataset Configuration Files (TOML)

For complex multi-concept training, users can provide a dataset TOML configuration. This is handled in the GUI via the `dataset_config` input [kohya_gui/class_source_model.py:194-206]().

Key features include:
- **Cache Latents**: Enabling `cache_latents` pre-calculates VAE outputs to speed up training [kohya_gui/class_basic_training.py:146-154]().
- **Cache to Disk**: `cache_latents_to_disk` saves these latents to the drive to avoid re-calculation in future sessions [test/config/SDXL-Standard-AdamW.json:12]().

Sources: [kohya_gui/class_source_model.py:194-206](), [kohya_gui/class_basic_training.py:146-154]()

## HuggingFace Integration

The `HuggingFace` class manages credentials and repository settings for uploading models or resuming training from the HuggingFace Hub.

```mermaid
graph TB
    HF["HuggingFace Class"] --> RepoID["huggingface_repo_id"]
    HF --> Token["huggingface_token"]
    HF --> Visibility["huggingface_repo_visibility"]
    HF --> Async["async_upload"]
    HF --> Resume["resume_from_huggingface"]
    HF --> SaveState["save_state_to_huggingface"]
```

The system supports both public and private repositories and allows for asynchronous uploads to minimize training downtime [kohya_gui/class_huggingface.py:31-82]().

Sources: [kohya_gui/class_huggingface.py:5-82]()

## Configuration Management

The `ConfigurationFile` class handles the duality between the GUI state (JSON) and the training parameters.

### Preset Registry and config.toml

The GUI can pre-fill paths using a `config.toml` registry. This allows the `SourceModel` and `ConfigurationFile` classes to initialize with user-defined default directories for models, datasets, and presets [kohya_gui/class_source_model.py:58-66](), [kohya_gui/class_configuration_file.py:31-33]().

### Configuration File Operations

| Action | Code Entity | Description |
|--------|-------------|-------------|
| **Load** | `button_load_config` | Restores GUI state from a selected `.json` preset [kohya_gui/class_configuration_file.py:91-95](). |
| **Save** | `button_save_config` | Serializes current GUI fields into a `.json` file [kohya_gui/class_configuration_file.py:86-90](). |
| **Refresh** | `create_refresh_button` | Scans the `presets` directory for new configuration files [kohya_gui/class_configuration_file.py:69-77](). |

Sources: [kohya_gui/class_configuration_file.py:10-104](), [kohya_gui/class_source_model.py:58-66]()

---

# Page: Utility Tools

# Utility Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kohya_gui/basic_caption_gui.py](kohya_gui/basic_caption_gui.py)
- [kohya_gui/blip2_caption_gui.py](kohya_gui/blip2_caption_gui.py)
- [kohya_gui/blip_caption_gui.py](kohya_gui/blip_caption_gui.py)
- [kohya_gui/class_folders.py](kohya_gui/class_folders.py)
- [kohya_gui/class_gui_config.py](kohya_gui/class_gui_config.py)
- [kohya_gui/convert_lcm_gui.py](kohya_gui/convert_lcm_gui.py)
- [kohya_gui/extract_lora_gui.py](kohya_gui/extract_lora_gui.py)
- [kohya_gui/git_caption_gui.py](kohya_gui/git_caption_gui.py)
- [kohya_gui/group_images_gui.py](kohya_gui/group_images_gui.py)
- [kohya_gui/merge_lora_gui.py](kohya_gui/merge_lora_gui.py)
- [kohya_gui/utilities.py](kohya_gui/utilities.py)
- [kohya_gui/wd14_caption_gui.py](kohya_gui/wd14_caption_gui.py)

</details>



## Overview and Purpose

The utility tools system provides a comprehensive suite of data preparation and model manipulation utilities for training workflows. These tools are primarily focused on image captioning, dataset preparation, and model conversion tasks. The utilities are accessible through a unified Gradio-based interface that organizes tools into logical groupings.

For information about training-specific configuration, see [Training Configuration](#4). For detailed model manipulation tools, see [Model Manipulation](#5.3).

## Architecture

The utility tools are organized through a centralized orchestration system that creates tabbed interfaces for different categories of utilities.

### Utility Organization Structure

```mermaid
graph TB
    MainUtilities["utilities_tab"] --> CaptioningTab["Captioning Tab"]
    MainUtilities --> ConvertModel["gradio_convert_model_tab"]
    MainUtilities --> GroupImages["gradio_group_images_gui_tab"]
    
    CaptioningTab --> BasicCaption["gradio_basic_caption_gui_tab"]
    CaptioningTab --> BlipCaption["gradio_blip_caption_gui_tab"]
    CaptioningTab --> Blip2Caption["gradio_blip2_caption_gui_tab"]
    CaptioningTab --> GitCaption["gradio_git_caption_gui_tab"]
    CaptioningTab --> WD14Caption["gradio_wd14_caption_gui_tab"]
    CaptioningTab --> ManualCaption["gradio_manual_caption_gui_tab"]
    CaptioningTab --> KontextCaption["gradio_kontext_manual_caption_gui_tab"]
    
    subgraph "Configuration"
        Config["KohyaSSGUIConfig"]
    end
    
    subgraph "Common Functions"
        CommonGUI["common_gui functions"]
        FolderOps["get_folder_path, list_dirs"]
        Environment["setup_environment"]
    end
    
    MainUtilities --> Config
    BasicCaption --> CommonGUI
    BlipCaption --> CommonGUI
    WD14Caption --> CommonGUI
    ManualCaption --> CommonGUI
    
    CommonGUI --> FolderOps
    CommonGUI --> Environment
```

Sources: [kohya_gui/utilities.py:14-42]()

### Core Utility Interface

The main `utilities_tab` function in [kohya_gui/utilities.py:14-42]() creates the top-level organization structure. It accepts common GUI components and configuration objects, then orchestrates the creation of all individual utility tabs.

```mermaid
graph LR
    subgraph "Input Parameters"
        TrainDataDir["train_data_dir_input"]
        RegDataDir["reg_data_dir_input"]
        OutputDir["output_dir_input"]
        LoggingDir["logging_dir_input"]
        HeadlessMode["headless"]
        ConfigObj["config: KohyaSSGUIConfig"]
    end
    
    subgraph "Utility Categories"
        CaptioningGroup["Captioning Tools Group"]
        ModelConversion["Model Conversion"]
        ImageGrouping["Image Grouping"]
    end
    
    TrainDataDir --> CaptioningGroup
    RegDataDir --> CaptioningGroup
    OutputDir --> CaptioningGroup
    LoggingDir --> CaptioningGroup
    HeadlessMode --> CaptioningGroup
    ConfigObj --> CaptioningGroup
    
    HeadlessMode --> ModelConversion
    HeadlessMode --> ImageGrouping
```

Sources: [kohya_gui/utilities.py:14-42]()

## Image Captioning Tools

The captioning tools provide various approaches to automatically generate or manually manage image captions for training datasets. For deep technical details on these tools, see [Image Captioning](#5.1).

### Automated Captioning
*   **WD14 Captioning**: Uses anime/illustration-focused tagging models (e.g., ConvNext, ViT) to generate descriptive tags [kohya_gui/wd14_caption_gui.py:27-37]().
*   **BLIP / BLIP2 Captioning**: Generates natural language descriptions using Salesforce's BLIP models [kohya_gui/blip_caption_gui.py:14-25](), [kohya_gui/blip2_caption_gui.py:112-126]().
*   **GIT Captioning**: Uses Microsoft's GenerativeImage2Text model [kohya_gui/git_caption_gui.py:15-24]().
*   **Basic Captioning**: A simple utility to create uniform caption files or perform batch find/replace operations on existing tags [kohya_gui/basic_caption_gui.py:22-31]().

### Manual Captioning
*   **Manual Captioning**: An interactive Gradio interface for per-image editing with pagination and quick-tagging features [kohya_gui/manual_caption_gui.py:164-249]().
*   **Kontext Manual Captioning**: Specialized tool for paired control/target image captioning [kohya_gui/utilities.py:29-33]().

## Image Processing

Utilities for preparing image datasets before training. For details, see [Image Processing](#5.2).

*   **Group Images**: Groups images into subfolders based on aspect ratio to optimize bucket training [kohya_gui/group_images_gui.py:15-23]().
*   **Dataset Balancing**: Tools for calculating repeats and balancing datasets (dataset_balancing_gui.py).

## Model Manipulation

Tools for extracting, merging, and converting trained models. For details, see [Model Manipulation](#5.3).

*   **Extract LoRA**: Extracts a LoRA network by calculating the difference between a finetuned model and its base model [kohya_gui/extract_lora_gui.py:28-43]().
*   **Merge LoRA**: Merges up to 4 LoRA models together or into a base Stable Diffusion checkpoint [kohya_gui/merge_lora_gui.py:104-107]().
*   **Convert to LCM**: Converts models to Latent Consistency Models (LCM) for faster inference [kohya_gui/convert_lcm_gui.py:25-30]().

## Model Analysis

Advanced utilities for inspecting and verifying model integrity. For details, see [Model Analysis](#5.4).

*   **LoHA/LyCORIS Analysis**: Specialized tools for analyzing and merging non-standard LoRA variants like LoHA and LoKr.
*   **LoRA Verification**: Tools to verify the compatibility and contents of `.safetensors` files.

## Folder and Configuration Management

The `Folders` class [kohya_gui/class_folders.py:6-21]() provides centralized folder selection and management, ensuring consistent paths across the GUI. Configuration is handled by `KohyaSSGUIConfig` [kohya_gui/class_gui_config.py:9-13](), which manages the `config.toml` persistence layer.

Sources: [kohya_gui/class_folders.py:6-21](), [kohya_gui/class_gui_config.py:9-13]()

---

# Page: Image Captioning

# Image Captioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [kohya_gui/basic_caption_gui.py](kohya_gui/basic_caption_gui.py)
- [kohya_gui/blip2_caption_gui.py](kohya_gui/blip2_caption_gui.py)
- [kohya_gui/blip_caption_gui.py](kohya_gui/blip_caption_gui.py)
- [kohya_gui/class_folders.py](kohya_gui/class_folders.py)
- [kohya_gui/class_gui_config.py](kohya_gui/class_gui_config.py)
- [kohya_gui/class_tensorboard.py](kohya_gui/class_tensorboard.py)
- [kohya_gui/git_caption_gui.py](kohya_gui/git_caption_gui.py)
- [kohya_gui/kontext_manual_caption_gui.py](kohya_gui/kontext_manual_caption_gui.py)
- [kohya_gui/manual_caption_gui.py](kohya_gui/manual_caption_gui.py)
- [kohya_gui/utilities.py](kohya_gui/utilities.py)
- [kohya_gui/wd14_caption_gui.py](kohya_gui/wd14_caption_gui.py)
- [local_train.py](local_train.py)
- [test/config/DyLoRA-Adafactor-toml.json](test/config/DyLoRA-Adafactor-toml.json)
- [test/config/dataset.toml](test/config/dataset.toml)
- [test/config/dreambooth-AdamW8bit-toml.json](test/config/dreambooth-AdamW8bit-toml.json)
- [tools/caption.py](tools/caption.py)
- [tools/caption_from_filename.py](tools/caption_from_filename.py)
- [tools/cleanup_captions.py](tools/cleanup_captions.py)
- [tools/convert_html_to_md.py](tools/convert_html_to_md.py)
- [tools/convert_images_to_hq_jpg.py](tools/convert_images_to_hq_jpg.py)
- [tools/convert_images_to_webp.py](tools/convert_images_to_webp.py)
- [tools/extract_loha.ps1](tools/extract_loha.ps1)

</details>



## Purpose and Overview

The Image Captioning functionality in Kohya_ss provides automated and manual methods to generate caption files for images used in training diffusion models. These captions serve as textual descriptions or tags essential for training high-quality models. The system includes multiple distinct captioning approaches implemented as Gradio GUI tabs, allowing users to choose between natural language descriptions (BLIP/GIT) or booru-style tags (WD14).

This page covers the image captioning tools available in Kohya_ss, their configuration options, and implementation details.

### System Architecture

```mermaid
flowchart TD
    subgraph "utilities_tab (kohya_gui/utilities.py)"
        direction TB
        UtilitiesTab["utilities_tab()"] --> CaptioningTab["Captioning Tab"]
        
        subgraph "Captioning Modules"
            BasicGUI["gradio_basic_caption_gui_tab()"]
            BlipGUI["gradio_blip_caption_gui_tab()"]
            Blip2GUI["gradio_blip2_caption_gui_tab()"]
            GitGUI["gradio_git_caption_gui_tab()"]
            WD14GUI["gradio_wd14_caption_gui_tab()"]
            ManualGUI["gradio_manual_caption_gui_tab()"]
            KontextGUI["gradio_kontext_manual_caption_gui_tab()"]
        end
        
        CaptioningTab --> PostProcess["add_pre_postfix()
        find_replace()"]
        PostProcess --> TrainingData["Training Ready Data"]
    end
    
    subgraph "External sd-scripts & Tools"
        TagScript["tag_images_by_wd14_tagger.py"]
        CaptionScript["tools/caption.py"]
        BlipScript["finetune/make_captions.py"]
        GitScript["finetune/make_captions_by_git.py"]
    end
    
    WD14GUI --> TagScript
    BasicGUI --> CaptionScript
    BlipGUI --> BlipScript
    GitGUI --> GitScript
```

The Image Captioning system is organized under the `utilities_tab()` function and consists of individual GUI modules that either call external scripts via `subprocess` or implement captioning logic directly.

Sources: [kohya_gui/utilities.py:14-37](), [kohya_gui/wd14_caption_gui.py:1-13](), [kohya_gui/blip_caption_gui.py:1-5](), [kohya_gui/blip2_caption_gui.py:1-6](), [kohya_gui/git_caption_gui.py:1-5](), [kohya_gui/basic_caption_gui.py:1-12](), [kohya_gui/manual_caption_gui.py:1-8](), [kohya_gui/kontext_manual_caption_gui.py:1-12]()

## Captioning Methods

| Method | GUI Function | Implementation | Best For |
| :--- | :--- | :--- | :--- |
| **WD14 Tagger** | `gradio_wd14_caption_gui_tab()` | External script via `subprocess` | Anime/illustration tagging |
| **BLIP** | `gradio_blip_caption_gui_tab()` | External script via `subprocess` | Natural language descriptions |
| **BLIP2** | `gradio_blip2_caption_gui_tab()` | Direct Transformers implementation | Advanced natural language |
| **GIT** | `gradio_git_caption_gui_tab()` | External script via `subprocess` | Microsoft GIT-based descriptions |
| **Basic** | `gradio_basic_caption_gui_tab()` | External script via `subprocess` | Uniform captions for all images |
| **Manual** | `gradio_manual_caption_gui_tab()` | Interactive GUI | Review and fine-tuning tags |
| **Kontext** | `gradio_kontext_manual_caption_gui_tab()`| Interactive GUI | Control/Target paired captioning |

Sources: [kohya_gui/utilities.py:22-33](), [kohya_gui/wd14_caption_gui.py:1584-1584](), [kohya_gui/blip_caption_gui.py:115-115](), [kohya_gui/blip2_caption_gui.py:211-211](), [kohya_gui/git_caption_gui.py:87-87](), [kohya_gui/basic_caption_gui.py:124-124](), [kohya_gui/manual_caption_gui.py:253-253](), [kohya_gui/kontext_manual_caption_gui.py:29-31]()

## WD14 Captioning (Tagger)

WD14 Captioning is specialized for anime and illustration tagging. It uses the `SmilingWolf` tagger models to generate comma-separated tags.

### Implementation Flow

```mermaid
sequenceDiagram
    participant GUI as wd14_caption_gui.py
    participant Script as tag_images_by_wd14_tagger.py
    participant ONNX as ONNX Runtime
    
    GUI->>GUI: sanitize_hf_repo_id()
    GUI->>GUI: resolve_wd14_model_dir()
    GUI->>Script: subprocess.run(PYTHON, tagger_script, ...)
    Script->>ONNX: Load Model (if onnx=True)
    Script->>Script: Process images in batch_size
    Script->>Script: Filter by general_threshold
    Script-->>GUI: Completion
```

### Key Logic
- **Path Safety**: The `resolve_wd14_model_dir` function ensures the model cache stays within the `{scriptdir}/wd14_tagger_model` directory to prevent path injection [kohya_gui/wd14_caption_gui.py:61-78]().
- **Keras vs ONNX**: If `onnx` is `False`, `check_keras_backend_ready()` validates that NumPy 1.x and TensorFlow are installed, as Keras/TF paths are incompatible with NumPy 2.x [kohya_gui/wd14_caption_gui.py:91-119]().
- **Command Construction**: The `caption_images` function builds a `run_cmd` list that targets `sd-scripts/finetune/tag_images_by_wd14_tagger.py` [kohya_gui/wd14_caption_gui.py:193-240]().

Sources: [kohya_gui/wd14_caption_gui.py:61-78](), [kohya_gui/wd14_caption_gui.py:91-119](), [kohya_gui/wd14_caption_gui.py:193-240]()

## BLIP2 Captioning

BLIP2 is implemented directly within the GUI codebase using the `transformers` library, avoiding the overhead of launching a separate process for each batch.

### Model Loading
The `load_model()` function performs a lazy import of `transformers` to prevent slow GUI startup times [kohya_gui/blip2_caption_gui.py:59-62](). It uses a pinned revision of `Salesforce/blip2-opt-2.7b` to avoid fast-tokenizer issues [kohya_gui/blip2_caption_gui.py:14-15]().

### Generation Process
1. **Device Detection**: `get_caption_device()` selects `cuda`, `xpu`, `mps`, or `cpu` [kohya_gui/blip2_caption_gui.py:18-40]().
2. **Caption Generation**: `generate_caption()` iterates through a file list, opens images with `PIL`, and generates text using either Beam Search or Nucleus Sampling (Top-p) [kohya_gui/blip2_caption_gui.py:112-179]().
3. **File Output**: Captions are written to `.txt` (or custom extension) files with UTF-8 encoding [kohya_gui/blip2_caption_gui.py:171-175]().

Sources: [kohya_gui/blip2_caption_gui.py:14-15](), [kohya_gui/blip2_caption_gui.py:18-40](), [kohya_gui/blip2_caption_gui.py:59-62](), [kohya_gui/blip2_caption_gui.py:112-179]()

## Manual Captioning Tools

Manual captioning provides a visual interface for human-in-the-loop dataset preparation.

### manual_caption_gui.py
This tool displays images alongside their captions for quick editing.
- **Pagination**: Uses `IMAGES_TO_SHOW = 5` per page [kohya_gui/manual_caption_gui.py:13]().
- **Quick Tags**: Users can define a comma-separated list of "Quick Tags". These appear as checkboxes. Selecting a checkbox adds the tag to the caption; unselecting removes it [kohya_gui/manual_caption_gui.py:30-49]().
- **Auto-save**: If enabled, any change to the text or checkboxes triggers `save_caption()` immediately [kohya_gui/manual_caption_gui.py:86-87]().
- **Tag Import**: `import_tags_from_captions()` scans the entire folder to build a unique list of existing tags for the Quick Tags bar [kohya_gui/manual_caption_gui.py:116-155]().

### kontext_manual_caption_gui.py
A specialized version of the manual captioner designed for training ControlNet or paired-image models (e.g., ControlNet-LLLite).
- **Paired Display**: Shows a "Control" image (e.g., Canny/Depth) and a "Target" image (original) side-by-side [kohya_gui/kontext_manual_caption_gui.py:114-118]().
- **Target Folder Derivation**: Automatically attempts to find a sibling directory named "target" if given a "control" folder [kohya_gui/kontext_manual_caption_gui.py:65-76]().
- **Synchronized Deletion**: `delete_images_and_caption()` removes the control image, target image, and the caption file simultaneously to keep datasets clean [kohya_gui/kontext_manual_caption_gui.py:95-119]().

Sources: [kohya_gui/manual_caption_gui.py:13-15](), [kohya_gui/manual_caption_gui.py:30-49](), [kohya_gui/manual_caption_gui.py:116-155](), [kohya_gui/kontext_manual_caption_gui.py:65-76](), [kohya_gui/kontext_manual_caption_gui.py:95-119]()

## Common Data Flow (Subprocess-based)

For Basic, BLIP, and GIT captioning, the GUI acts as a parameter-to-CLI adapter.

```mermaid
flowchart LR
    subgraph "Gradio UI (Natural Language Space)"
        InputFolder["Image Folder Path"]
        BatchSize["Batch Size"]
        Ext["Extension (.txt)"]
    end
    
    subgraph "Code Entity Space"
        CmdBuilder["caption_images()"]
        Env["setup_environment()"]
        Proc["subprocess.run()"]
    end
    
    InputFolder --> CmdBuilder
    BatchSize --> CmdBuilder
    CmdBuilder --> Env
    Env --> Proc
    Proc --> Script["sd-scripts/finetune/*.py"]
```

### Basic Captioning Logic
The `caption_images` function in `basic_caption_gui.py` builds a command for `tools/caption.py`. If `overwrite` is enabled, it also triggers `add_pre_postfix()` and `find_replace()` to modify existing files [kohya_gui/basic_caption_gui.py:67-111]().

### BLIP/GIT Logic
These functions (`blip_caption_gui.py` and `git_caption_gui.py`) construct commands for `make_captions.py` and `make_captions_by_git.py` respectively, passing NLP-specific arguments like `num_beams`, `top_p`, and `max_length` [kohya_gui/blip_caption_gui.py:58-81](), [kohya_gui/git_caption_gui.py:36-59]().

Sources: [kohya_gui/basic_caption_gui.py:67-111](), [kohya_gui/blip_caption_gui.py:58-81](), [kohya_gui/git_caption_gui.py:36-59]()

---

# Page: Image Processing

# Image Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kohya_gui/convert_lcm_gui.py](kohya_gui/convert_lcm_gui.py)
- [kohya_gui/dataset_balancing_gui.py](kohya_gui/dataset_balancing_gui.py)
- [kohya_gui/extract_lora_gui.py](kohya_gui/extract_lora_gui.py)
- [kohya_gui/group_images_gui.py](kohya_gui/group_images_gui.py)
- [kohya_gui/merge_lora_gui.py](kohya_gui/merge_lora_gui.py)
- [tools/crop_images_to_n_buckets.py](tools/crop_images_to_n_buckets.py)
- [tools/group_images.py](tools/group_images.py)
- [tools/group_images_recommended_size.py](tools/group_images_recommended_size.py)
- [tools/lcm_convert.py](tools/lcm_convert.py)

</details>



## Purpose and Scope

This document covers the image processing utilities in the Kohya_ss repository, designed to prepare, balance, and optimize datasets for training Stable Diffusion models. The primary focus is on batch processing images to ensure consistent aspect ratios and dimensions, as well as managing dataset repeats for DreamBooth and LoRA training.

These tools address common dataset preparation challenges: handling varying aspect ratios, optimizing bucket sizes, and ensuring concept balancing. The utilities are accessible via the Gradio GUI or as standalone command-line scripts.

## Image Processing Architecture

The image processing ecosystem in `kohya_ss` consists of GUI wrappers that interface with specialized backend scripts.

**Image Processing System Mapping**
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        G1["Group Images GUI"]
        G2["Dataset Balancing GUI"]
        G3["LCM Conversion GUI"]
    end

    subgraph "Code Entity Space"
        E1["kohya_gui/group_images_gui.py"]
        E2["kohya_gui/dataset_balancing_gui.py"]
        E3["kohya_gui/convert_lcm_gui.py"]
        
        S1["tools/group_images.py"]
        S2["tools/group_images_recommended_size.py"]
        S3["tools/lcm_convert.py"]
    end

    G1 --> E1
    G2 --> E2
    G3 --> E3
    
    E1 -- "subprocess.run" --> S1
    E3 -- "subprocess.run" --> S3
    S1 -. "Analysis Tool" .-> S2
```
Sources: [kohya_gui/group_images_gui.py:34-61](), [kohya_gui/convert_lcm_gui.py:48-72](), [kohya_gui/dataset_balancing_gui.py:18-96]()

## Image Grouping and Aspect Ratio Optimization

### The ImageProcessor Utility

The `tools/group_images.py` script organizes images into groups based on aspect ratio similarity to minimize information loss during resizing.

**ImageProcessor Class Logic**
```mermaid
classDiagram
    class ImageProcessor {
        +input_folder: str
        +output_folder: str
        +group_size: int
        +pad: bool
        +caption: bool
        +get_image_paths()
        +group_images(images)
        +process_group(group, index)
        +crop_image(img, avg_ratio)
        +pad_image(img, avg_ratio)
    }
```
Sources: [tools/group_images.py:14-24]()

#### Processing Workflow
1.  **Collection**: `get_image_paths()` scans for extensions like `.png`, `.jpg`, `.jpeg`, `.gif`, `.webp`, and `.tiff` [tools/group_images.py:25-36]().
2.  **Sorting**: Images are sorted by aspect ratio (width/height) [tools/group_images.py:39]().
3.  **Batching**: Images are divided into groups of `group_size` [tools/group_images.py:40]().
4.  **Averaging**: For each group, the mean aspect ratio is calculated [tools/group_images.py:46]().
5.  **Adjustment**:
    *   **Cropping**: If `pad` is false, `crop_image()` reduces the image dimensions from the center to match the average ratio [tools/group_images.py:73-87]().
    *   **Padding**: If `pad` is true, `pad_image()` uses `ImageOps.expand` to add black borders [tools/group_images.py:154-166]().
6.  **Output**: Images are resized to the group's maximum dimensions and saved as `group-N-M-filename.jpg` [tools/group_images.py:90-100]().

### Recommended Size Analysis
`tools/group_images_recommended_size.py` uses Monte Carlo optimization to suggest the best group size. It iterates through combinations of images to find a `group_size` that minimizes "crop loss" (the percentage of pixels discarded) [tools/group_images_recommended_size.py:66-90]().

## Dataset Balancing

The `dataset_balancing_gui.py` utility automates the folder naming convention required by `sd-scripts` for concept repeats (e.g., `10_conceptname`).

**Balancing Logic Flow**
```mermaid
flowchart TD
    A["Input: total_repeats_number"] --> B["Iterate Subdirectories"]
    B --> C{"Folder matches pattern?"}
    C -- "Yes/Insecure" --> D["Count images in folder"]
    D --> E{"Check for multiplier {n}"}
    E -- "Found" --> F["repeats = round(total / images * n)"]
    E -- "Not Found" --> G["repeats = round(total / images)"]
    F & G --> H["Rename folder to <repeats>_<name>"]
```
Sources: [kohya_gui/dataset_balancing_gui.py:18-96]()

*   **Multiplier Syntax**: If a folder name starts with `{n}`, the calculated repeats are multiplied by `n` [kohya_gui/dataset_balancing_gui.py:58-68]().
*   **Insecure Mode**: Allows renaming folders that do not follow the standard `num_text` syntax [kohya_gui/dataset_balancing_gui.py:100-108]().

## Bucket Cropping

`tools/crop_images_to_n_buckets.py` provides an alternative to standard grouping by cropping images into a specific number of aspect ratio "buckets".

1.  **Sort**: Images are sorted by aspect ratio [tools/crop_images_to_n_buckets.py:33-43]().
2.  **Group**: Images are split into `n_groups` [tools/crop_images_to_n_buckets.py:45-70]().
3.  **Center Crop**: Each image is center-cropped to the average aspect ratio of its assigned group [tools/crop_images_to_n_buckets.py:98-139]().
4.  **Metadata Preservation**: The script copies related files (like `.txt` or `.caption`) to the output directory, renaming them to match the new image filename [tools/crop_images_to_n_buckets.py:141-173]().

## Model Conversion Utilities

### LCM Conversion
The `kohya_gui/convert_lcm_gui.py` provides a GUI for `tools/lcm_convert.py`, which fuses Latent Consistency Model (LCM) LoRA weights into a base model.

*   **Fusing**: Uses `diffusers` to load the model and `fuse_lora(lora_scale=...)` to merge weights [tools/lcm_convert.py:29-33]().
*   **Architecture Support**: Supports SD1.5, SDXL, and SSD-1B architectures [tools/lcm_convert.py:59-62]().
*   **Precision**: Converts the final model to `torch.float16` before saving as a safetensors checkpoint [tools/lcm_convert.py:35-63]().

## LoRA Extraction and Merging

The GUI provides specialized tabs for manipulating LoRA weights without full retraining.

### Extraction
`kohya_gui/extract_lora_gui.py` wraps `networks/extract_lora_from_models.py`. It calculates the difference between a fine-tuned model and its base model to create a standalone LoRA [kohya_gui/extract_lora_gui.py:76-97]().
*   **Parameters**: Supports `dim`, `conv_dim`, and `clamp_quantile` to control the quality and size of the extracted LoRA [kohya_gui/extract_lora_gui.py:89-96]().

### Merging
`kohya_gui/merge_lora_gui.py` allows merging up to 4 LoRAs into each other or directly into a Stable Diffusion checkpoint [kohya_gui/merge_lora_gui.py:104-107]().
*   **SDXL Support**: Automatically detects SDXL models to adjust merging logic [kohya_gui/merge_lora_gui.py:150-154]().

## Command Line Parameters Reference

### Group Images (`group_images.py`)
| Argument | Description |
| :--- | :--- |
| `input_folder` | Source image directory |
| `output_folder` | Target directory for processed images |
| `group_size` | Number of images per aspect ratio group |
| `--include_subfolders` | Recurse into subdirectories |
| `--pad` | Pad images instead of cropping |
| `--caption` | Generate `.txt` files from folder names |

Sources: [tools/group_images.py:168-182]()

### LCM Convert (`lcm_convert.py`)
| Argument | Description |
| :--- | :--- |
| `--model` | Path to the base model |
| `--name` | Output filename |
| `--lora-scale` | Strength of the LCM fusion (default 1.0) |
| `--sdxl` | Flag for SDXL models |

Sources: [tools/lcm_convert.py:14-21]()

---

# Page: Model Manipulation

# Model Manipulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kohya_gui/class_lora_tab.py](kohya_gui/class_lora_tab.py)
- [kohya_gui/convert_lcm_gui.py](kohya_gui/convert_lcm_gui.py)
- [kohya_gui/convert_model_gui.py](kohya_gui/convert_model_gui.py)
- [kohya_gui/extract_lora_from_dylora_gui.py](kohya_gui/extract_lora_from_dylora_gui.py)
- [kohya_gui/extract_lora_gui.py](kohya_gui/extract_lora_gui.py)
- [kohya_gui/extract_lycoris_locon_gui.py](kohya_gui/extract_lycoris_locon_gui.py)
- [kohya_gui/flux_extract_lora_gui.py](kohya_gui/flux_extract_lora_gui.py)
- [kohya_gui/flux_merge_lora_gui.py](kohya_gui/flux_merge_lora_gui.py)
- [kohya_gui/group_images_gui.py](kohya_gui/group_images_gui.py)
- [kohya_gui/merge_lora_gui.py](kohya_gui/merge_lora_gui.py)
- [kohya_gui/merge_lycoris_gui.py](kohya_gui/merge_lycoris_gui.py)
- [kohya_gui/resize_lora_gui.py](kohya_gui/resize_lora_gui.py)
- [kohya_gui/svd_merge_lora_gui.py](kohya_gui/svd_merge_lora_gui.py)
- [kohya_gui/verify_lora_gui.py](kohya_gui/verify_lora_gui.py)
- [tests/test_resize_lora_model.py](tests/test_resize_lora_model.py)
- [tools/resize_lora.py](tools/resize_lora.py)

</details>



This document covers the model manipulation utilities in the kohya_ss system, which provide comprehensive tools for extracting, merging, resizing, and converting various types of machine learning models, particularly LoRA (Low-Rank Adaptation) networks and Stable Diffusion models. These utilities operate as GUI wrappers around the underlying sd-scripts toolkit and provide file management, parameter validation, and command execution capabilities.

For information about model analysis and inspection utilities, see [Model Analysis](#5.4). For image processing and dataset preparation tools, see [Image Processing](#5.2).

## System Architecture

The model manipulation system is organized around the `LoRATools` class, which orchestrates multiple specialized GUI modules. Each module provides a specific transformation capability and follows a consistent pattern of parameter collection, validation, and command execution.

### Model Manipulation Architecture

```mermaid
graph TB
    subgraph "GUI Layer"
        LoRATools["LoRATools<br/>class_lora_tab.py"]
        ExtractGUI["extract_lora_gui.py<br/>gradio_extract_lora_tab()"]
        MergeGUI["merge_lora_gui.py<br/>GradioMergeLoRaTab"]
        ResizeGUI["resize_lora_gui.py<br/>gradio_resize_lora_tab()"]
        ConvertGUI["convert_model_gui.py<br/>gradio_convert_model_tab()"]
        FluxGUI["flux_merge_lora_gui.py<br/>GradioFluxMergeLoRaTab"]
        LyCORISGUI["merge_lycoris_gui.py<br/>gradio_merge_lycoris_tab()"]
        LCMGUI["convert_lcm_gui.py<br/>gradio_convert_lcm_tab()"]
        DyLoRAGUI["extract_lora_from_dylora_gui.py<br/>gradio_extract_dylora_tab()"]
    end
    
    subgraph "Common Infrastructure"
        CommonGUI["common_gui.py<br/>get_file_path(), setup_environment()"]
        Logging["custom_logging.py<br/>setup_logging()"]
        FileUtils["list_files(), create_refresh_button()"]
    end
    
    subgraph "Backend Scripts"
        ExtractScript["sd-scripts/networks/<br/>extract_lora_from_models.py"]
        MergeScript["sd-scripts/networks/<br/>merge_lora.py"]
        ResizeScript["sd-scripts/networks/<br/>resize_lora.py"]
        ConvertScript["sd-scripts/tools/<br/>convert_diffusers20_original_sd.py"]
        FluxScript["sd-scripts/networks/<br/>flux_merge_lora.py"]
        LyCORISScript["tools/merge_lycoris.py"]
        LCMScript["tools/lcm_convert.py"]
        DyLoRAScript["sd-scripts/networks/<br/>extract_lora_from_dylora.py"]
    end
    
    LoRATools --> ExtractGUI
    LoRATools --> MergeGUI
    LoRATools --> ResizeGUI
    LoRATools --> ConvertGUI
    LoRATools --> FluxGUI
    LoRATools --> LyCORISGUI
    LoRATools --> LCMGUI
    LoRATools --> DyLoRAGUI
    
    ExtractGUI --> CommonGUI
    MergeGUI --> CommonGUI
    ResizeGUI --> CommonGUI
    ConvertGUI --> CommonGUI
    FluxGUI --> CommonGUI
    LyCORISGUI --> CommonGUI
    LCMGUI --> CommonGUI
    DyLoRAGUI --> CommonGUI
    
    ExtractGUI --> ExtractScript
    MergeGUI --> MergeScript
    ResizeGUI --> ResizeScript
    ConvertGUI --> ConvertScript
    FluxGUI --> FluxScript
    LyCORISGUI --> LyCORISScript
    LCMGUI --> LCMScript
    DyLoRAGUI --> DyLoRAScript
    
    CommonGUI --> FileUtils
    ExtractGUI --> Logging
    MergeGUI --> Logging
    ResizeGUI --> Logging
```

**Sources:** [kohya_gui/class_lora_tab.py:15-32](), [kohya_gui/common_gui.py:1-50](), [kohya_gui/custom_logging.py:1-18]()

### Command Execution Pattern

All model manipulation utilities follow a consistent execution pattern that handles environment setup, parameter validation, and subprocess execution:

```mermaid
graph LR
    subgraph "Parameter Collection"
        GradioInputs["Gradio UI Components<br/>Dropdowns, Sliders, Checkboxes"]
        Validation["Input Validation<br/>File existence, parameter ranges"]
        PathResolution["Path Resolution<br/>Relative to absolute paths"]
    end
    
    subgraph "Command Construction"
        PythonPath["PYTHON = sys.executable"]
        ScriptPath["scriptdir + script_name"]
        Arguments["Command line arguments"]
        Environment["setup_environment()"]
    end
    
    subgraph "Execution"
        SubprocessRun["subprocess.run(run_cmd, env=env)"]
        Logging["log.info(command_to_run)"]
        ErrorHandling["Return on validation failure"]
    end
    
    GradioInputs --> Validation
    Validation --> PathResolution
    PathResolution --> PythonPath
    PythonPath --> ScriptPath
    ScriptPath --> Arguments
    Arguments --> Environment
    Environment --> SubprocessRun
    SubprocessRun --> Logging
    Validation --> ErrorHandling
```

**Sources:** [kohya_gui/extract_lora_gui.py:76-121](), [kohya_gui/merge_lora_gui.py:393-472](), [kohya_gui/resize_lora_gui.py:67-103]()

## LoRA Manipulation Utilities

### LoRA Extraction

The `extract_lora` function in `extract_lora_gui.py` extracts LoRA networks from finetuned models by comparing them against their base models. It supports various precision settings and model types including SDXL and v2 models.

| Parameter | Type | Description |
|-----------|------|-------------|
| `model_tuned` | str | Path to finetuned model |
| `model_org` | str | Path to original base model |
| `save_to` | str | Output path for extracted LoRA |
| `dim` | int | Network dimension (rank) |
| `conv_dim` | int | Convolutional dimension |
| `clamp_quantile` | float | Quantile for clamping values |
| `device` | str | Computing device (cpu/cuda) |

The extraction process validates input files, constructs command arguments, and executes the underlying `extract_lora_from_models.py` script with appropriate model type flags.

**Sources:** [kohya_gui/extract_lora_gui.py:28-121](), [kohya_gui/extract_lora_gui.py:161-226]()

### LoRA Merging

The `GradioMergeLoRaTab` class provides functionality to merge up to 4 LoRA models together or combine them with a Stable Diffusion checkpoint. It includes validation logic to ensure valid combinations of models and ratios via `verify_conditions`.

```mermaid
graph TB
    subgraph "Input Validation"
        SDModel["SD Model (Optional)"]
        LoRAModels["LoRA Models A, B, C, D"]
        Ratios["Merge Ratios (0.0-1.0)"]
        Conditions["verify_conditions()<br/>SD + 1 LoRA OR 2+ LoRA"]
    end
    
    subgraph "Command Construction"
        ScriptSelection["merge_lora.py vs<br/>sdxl_merge_lora.py"]
        ModelArgs["--models + valid_models"]
        RatioArgs["--ratios + valid_ratios"]
        PrecisionArgs["--precision, --save_precision"]
    end
    
    subgraph "Execution"
        SubprocessCall["subprocess.run(run_cmd, env=env)"]
        OutputFile["Merged model output"]
    end
    
    SDModel --> Conditions
    LoRAModels --> Conditions
    Ratios --> Conditions
    Conditions --> ScriptSelection
    ScriptSelection --> ModelArgs
    ModelArgs --> RatioArgs
    RatioArgs --> PrecisionArgs
    PrecisionArgs --> SubprocessCall
    SubprocessCall --> OutputFile
```

**Sources:** [kohya_gui/merge_lora_gui.py:41-48](), [kohya_gui/merge_lora_gui.py:393-472]()

### LoRA Resizing

The `resize_lora` function modifies the rank of existing LoRA models using dynamic methods such as singular value decomposition. It supports multiple resizing strategies controlled by the `dynamic_method` parameter.

| Dynamic Method | Description | Parameter Range |
|----------------|-------------|-----------------|
| `sv_ratio` | Singular value ratio | >= 2.0 |
| `sv_fro` | Frobenius norm threshold | 0.0 - 1.0 |
| `sv_cumulative` | Cumulative variance threshold | 0.0 - 1.0 |
| `None` | Fixed rank resizing | N/A |

**Sources:** [kohya_gui/resize_lora_gui.py:26-103](), [kohya_gui/resize_lora_gui.py:47-59]()

## Model Format Conversion

The `convert_model` function in `convert_model_gui.py` handles conversion between different Stable Diffusion model formats, including checkpoint files, safetensors, and diffusers formats.

### Format Conversion Workflow

```mermaid
graph LR
    subgraph "Source Detection"
        SourcePath["source_model_input<br/>File or directory path"]
        SourceType["source_model_type<br/>Model architecture identifier"]
        ModelVersion["V1/V2 Detection<br/>Based on model type"]
    end
    
    subgraph "Target Configuration"
        TargetFolder["target_model_folder_input"]
        TargetName["target_model_name_input"]
        TargetType["target_model_type<br/>diffuser/ckpt/safetensors"]
        TargetPrecision["target_save_precision_type"]
    end
    
    subgraph "Conversion Process"
        ScriptExecution["convert_diffusers20_original_sd.py"]
        VersionFlags["--v1 or --v2"]
        FormatFlags["--use_safetensors, --reference_model"]
        OutputPath["Constructed output path"]
    end
    
    SourcePath --> ModelVersion
    SourceType --> ModelVersion
    ModelVersion --> VersionFlags
    TargetFolder --> OutputPath
    TargetName --> OutputPath
    TargetType --> FormatFlags
    TargetPrecision --> FormatFlags
    VersionFlags --> ScriptExecution
    FormatFlags --> ScriptExecution
    OutputPath --> ScriptExecution
```

**Sources:** [kohya_gui/convert_model_gui.py:20-106](), [kohya_gui/convert_model_gui.py:55-97]()

## Specialized Model Tools

### Flux Model Support

Specialized utilities for Flux models are provided through `GradioFluxMergeLoRaTab` and `gradio_flux_extract_lora_tab`. These handle the specific requirements of Flux architecture models, including memory-efficient loading and metadata management.

**Flux-specific features:**
- `concat` flag for concatenation-based merging [kohya_gui/flux_merge_lora_gui.py:98]()
- `mem_eff_safe_open` for memory-efficient loading [kohya_gui/flux_merge_lora_gui.py:31]()
- `flux_extract_lora_gui.py` for rank extraction from Flux checkpoints.

**Sources:** [kohya_gui/flux_merge_lora_gui.py:86-470](), [kohya_gui/flux_extract_lora_gui.py:1-20]()

### LyCORIS and DyLoRA Extraction

- **LyCORIS/LoCon**: `extract_lycoris_locon` supports extracting LyCORIS networks with various modes: `fixed`, `threshold`, `ratio`, and `quantile`. [kohya_gui/extract_lycoris_locon_gui.py:26-45]()
- **DyLoRA**: `extract_dylora` extracts a specific rank (unit) from a DyLoRA model. [kohya_gui/extract_lora_from_dylora_gui.py:25-71]()

### LCM Conversion

The `convert_lcm` function in `convert_lcm_gui.py` converts standard Stable Diffusion or SDXL models into Latent Consistency Models (LCM) by applying a LoRA scale and utilizing the `lcm_convert.py` script. [kohya_gui/convert_lcm_gui.py:25-76]()

## Integration with sd-scripts Backend

All model manipulation utilities integrate with the sd-scripts backend through subprocess execution.

### Backend Script Mapping

| GUI Module | Backend Script | Purpose |
|------------|----------------|---------|
| `extract_lora_gui.py` | `sd-scripts/networks/extract_lora_from_models.py` | LoRA extraction |
| `merge_lora_gui.py` | `sd-scripts/networks/merge_lora.py` | Standard LoRA merging |
| `resize_lora_gui.py` | `sd-scripts/networks/resize_lora.py` | LoRA resizing |
| `convert_model_gui.py` | `sd-scripts/tools/convert_diffusers20_original_sd.py` | Format conversion |
| `convert_lcm_gui.py` | `tools/lcm_convert.py` | LCM conversion |
| `merge_lycoris_gui.py` | `tools/merge_lycoris.py` | LyCORIS merging |
| `extract_lora_from_dylora_gui.py` | `sd-scripts/networks/extract_lora_from_dylora.py` | DyLoRA extraction |

**Sources:** [kohya_gui/extract_lora_gui.py:78](), [kohya_gui/resize_lora_gui.py:70](), [kohya_gui/convert_model_gui.py:52](), [kohya_gui/convert_lcm_gui.py:50](), [kohya_gui/merge_lycoris_gui.py:41](), [kohya_gui/extract_lora_from_dylora_gui.py:53]()

---

# Page: Model Analysis

# Model Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kohya_gui/extract_lycoris_locon_gui.py](kohya_gui/extract_lycoris_locon_gui.py)
- [kohya_gui/merge_lycoris_gui.py](kohya_gui/merge_lycoris_gui.py)
- [kohya_gui/resize_lora_gui.py](kohya_gui/resize_lora_gui.py)
- [tools/analyse_loha.py](tools/analyse_loha.py)
- [tools/dummy_loha.py](tools/dummy_loha.py)
- [tools/extract loha and lora examples.txt](tools/extract loha and lora examples.txt)
- [tools/extract_locon.py](tools/extract_locon.py)
- [tools/extract_loha_from_model.py](tools/extract_loha_from_model.py)
- [tools/extract_lora_from_models-new.py](tools/extract_lora_from_models-new.py)
- [tools/extract_model_difference.py](tools/extract_model_difference.py)
- [tools/lycoris_locon_extract.py](tools/lycoris_locon_extract.py)
- [tools/merge_lycoris.py](tools/merge_lycoris.py)

</details>



## Purpose and Scope

The Model Analysis utilities provide advanced tools for inspecting, analyzing, and manipulating safetensors model files. These tools are particularly focused on model difference extraction, LyCORIS (LoCon/LoHA) model analysis, and model manipulation including resizing and merging.

For general model manipulation tools like LoRA extraction and merging, see [Model Manipulation](#5.3). For specialized LyCORIS training details, see [LyCORIS Training](#6.2).

## Model Difference Extraction

The system provides multiple scripts for calculating weight differences between a base model and a fine-tuned model. This is used to extract the "delta" or to create a LoRA/LoCon from a DreamBooth model.

### Delta Weight Extraction
The `extract_model_differences` function computes the raw delta between two state dictionaries. This is useful for understanding fine-tuning changes or creating delta files.

```mermaid
flowchart TD
    Input["Base Model Path<br/>Fine-tuned Model Path"] --> LoadBase["load_file()<br/>base_state_dict"]
    Input --> LoadFT["load_file()<br/>finetuned_state_dict"] 
    LoadBase --> KeyAnalysis["Key Set Analysis<br/>common_keys<br/>keys_only_in_finetuned<br/>keys_only_in_base"]
    LoadFT --> KeyAnalysis
    KeyAnalysis --> DiffCalc["Difference Calculation<br/>ft_tensor.to(float32) - base_tensor.to(float32)"]
    DiffCalc --> DeltaDict["delta_state_dict<br/>OrderedDict"]
    DeltaDict --> SaveDelta["save_file()<br/>output_delta_path"]
    DeltaDict --> Return["Return delta_state_dict"]
```

Sources: [tools/extract_model_difference.py:7-127]()

### LyCORIS LoCon Extraction
For more advanced extraction, `tools/lycoris_locon_extract.py` and `tools/extract_locon.py` utilize SVD (Singular Value Decomposition) to decompose model differences into LoCon/LyCORIS structures.

**Key Extraction Modes:**
*   **fixed**: Uses a specific `network_dim` and `conv_dim` [tools/lycoris_locon_extract.py:48-50]().
*   **threshold/ratio/quantile**: Dynamic rank determination based on singular values [tools/lycoris_locon_extract.py:70-104]().

Sources: [tools/lycoris_locon_extract.py:134-187](), [kohya_gui/extract_lycoris_locon_gui.py:26-136]()

## Model Analysis and Inspection

### LoHA/Safetensors Analysis
The `analyze_safetensors_file` function in `tools/analyse_loha.py` provides a deep inspection of model files, grouping tensors by module and parsing internal metadata.

```mermaid
graph TD
    StateDict["state_dict.keys()"] --> SortKeys["sorted_keys"]
    SortKeys --> ExtractPrefixes["module_prefixes<br/>'.'.join(key.split('.')[:-1])"]
    ExtractPrefixes --> GroupByPrefix["Group tensors by prefix"]
    GroupByPrefix --> TensorInfo["For each tensor:<br/>Shape, Dtype<br/>Scalar values for .alpha/.dim"]
    TensorInfo --> MetadataExtraction["Metadata Extraction<br/>safetensors.safe_open()<br/>f.metadata()"]
```

Sources: [tools/analyse_loha.py:25-147]()

### LoHA Optimization and Extraction
`tools/extract_loha_from_model.py` is a specialized tool that uses an optimization-based approach to extract LoHA weights from a tuned model. It features:
*   **Rank Retries**: Automatically increases rank if the `target_loss` is not met [tools/extract_loha_from_model.py:67-76]().
*   **Warm-starting**: Uses previous rank parameters to seed higher-rank optimizations [tools/extract_loha_from_model.py:70-74]().
*   **EMA Projection**: Predicts if the target loss is reachable given current progress [tools/extract_loha_from_model.py:83-98]().

Sources: [tools/extract_loha_from_model.py:19-123]()

## Model Manipulation Tools

### Resize LoRA
The `resize_lora` utility allows users to change the rank of an existing LoRA model using SVD-based resizing.

```mermaid
flowchart LR
    Source["Source LoRA<br/>(High Rank)"] --> SVD["SVD Decomposition<br/>sd-scripts/networks/resize_lora.py"]
    SVD --> Dynamic["Dynamic Methods:<br/>sv_ratio, sv_fro, sv_cumulative"]
    Dynamic --> Target["Resized LoRA<br/>(New Rank)"]
```

Sources: [kohya_gui/resize_lora_gui.py:26-107]()

### Merge LyCORIS
The `merge_lycoris` utility facilitates merging a LyCORIS/LoHA model back into a standard Stable Diffusion checkpoint (SD1.5, SD2.x, or SDXL).

| Parameter | Role |
|-----------|------|
| `base_model` | The SD checkpoint to merge into [tools/merge_lycoris.py:9-11]() |
| `lycoris_model` | The LoHA/LoCon model to apply [tools/merge_lycoris.py:13-17]() |
| `weight` | The ratio of the merge (e.g., 1.0 for 100%) [tools/merge_lycoris.py:40-42]() |
| `is_sdxl` | Flag for SDXL architecture handling [tools/merge_lycoris.py:27-32]() |

Sources: [tools/merge_lycoris.py:64-122](), [kohya_gui/merge_lycoris_gui.py:26-72]()

## Testing and Validation

### Dummy LoHA Generation
The `create_dummy_loha_file` function in `tools/dummy_loha.py` generates structurally valid but non-functional LoHA files. This is primarily used to test compatibility with third-party loaders like ComfyUI.

```mermaid
graph LR
    Config["EXAMPLE_LAYERS_CONFIG"] --> TensorGen["Generate Random Tensors<br/>hada_w1_a, hada_w1_b<br/>hada_w2_a, hada_w2_b"]
    TensorGen --> Meta["Add LyCORIS Metadata<br/>ss_network_algo: loha"]
    Meta --> Save["save_file()"]
```

Sources: [tools/dummy_loha.py:83-189]()

### Model Difference Reports
The repository includes `tools/model_diff_report.py` (referenced in examples) to generate visual reports of differences between models, including histograms of weight changes [tools/extract loha and lora examples.txt:62-65]().

Sources: [tools/extract loha and lora examples.txt:1-65]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [_typos.toml](_typos.toml)
- [assets/js/iframeResizer.contentWindow.min.js](assets/js/iframeResizer.contentWindow.min.js)
- [kohya_gui/anima_lllite_gui.py](kohya_gui/anima_lllite_gui.py)
- [kohya_gui/class_anima.py](kohya_gui/class_anima.py)
- [kohya_gui/class_hunyuan_image.py](kohya_gui/class_hunyuan_image.py)
- [kohya_gui/class_lumina.py](kohya_gui/class_lumina.py)
- [kohya_gui/class_sd3.py](kohya_gui/class_sd3.py)
- [kohya_gui/leco_gui.py](kohya_gui/leco_gui.py)
- [presets/dreambooth/sd3_bdsqlsz_v1.json](presets/dreambooth/sd3_bdsqlsz_v1.json)
- [test/config/leco_prompts.toml](test/config/leco_prompts.toml)
- [tests/test_anima_lllite_gui.py](tests/test_anima_lllite_gui.py)
- [tests/test_anima_lora_gui.py](tests/test_anima_lora_gui.py)
- [tests/test_get_executable_path.py](tests/test_get_executable_path.py)
- [tests/test_hunyuan_image_lora_gui.py](tests/test_hunyuan_image_lora_gui.py)
- [tests/test_leco_gui.py](tests/test_leco_gui.py)
- [tests/test_lumina_lora_gui.py](tests/test_lumina_lora_gui.py)
- [tests/test_training_setup_errors.py](tests/test_training_setup_errors.py)

</details>



This page covers advanced training methodologies and specialized model types that extend beyond standard LoRA, DreamBooth, and Fine-tuning approaches. These features provide sophisticated capabilities for specific use cases, including concept erasure, lightweight control mechanisms, and state-of-the-art architectures like SD3, Flux.1, and HunyuanImage-2.1.

For basic training configuration, see [Basic Training Options](#4.1) and [Advanced Training Options](#4.2). For standard training methods, see [GUI Framework](#3).

## Overview

The advanced features system provides specialized training implementations that require deeper technical configuration and understanding of the underlying model architectures. These include lightweight control mechanisms, advanced network architectures, and specialized training pipelines.

```mermaid
graph TB
    subgraph "Advanced Training System"
        AdvancedFeatures["Advanced Features Controller"]
        ControlNetLLLite["ControlNet-LLLite Training<br/>anima_train_control_net_lllite.py"]
        LyCORIS["LyCORIS Training<br/>Advanced LoRA Variants"]
        LECO["LECO Concept Erasure<br/>train_leco.py / sdxl_train_leco.py"]
        NewArchs["Modern Architectures<br/>SD3, Flux.1, HunyuanImage, Anima, Lumina"]
    end
    
    subgraph "Core Training System"
        MainGUI["kohya_gui.py"]
        BasicTraining["Basic Training Options"]
        SDScripts["sd-scripts Integration"]
    end
    
    subgraph "Data Processing"
        ConditioningData["Conditioning Data<br/>conditioning_data_dir"]
        RegularData["Regular Training Data<br/>image_dir"]
        PromptsFile["Prompts File<br/>leco_prompts.toml"]
    end
    
    MainGUI --> AdvancedFeatures
    AdvancedFeatures --> ControlNetLLLite
    AdvancedFeatures --> LyCORIS
    AdvancedFeatures --> LECO
    AdvancedFeatures --> NewArchs
    
    ControlNetLLLite --> SDScripts
    BasicTraining --> ControlNetLLLite
    
    ConditioningData --> ControlNetLLLite
    PromptsFile --> LECO
    
    style ControlNetLLLite fill:#e1f5fe
    style NewArchs fill:#fff3e0
    style ConditioningData fill:#e8f5e8
```

Sources: [docs/train_lllite_README.md:1-25](), [kohya_gui/leco_gui.py:126-135](), [kohya_gui/anima_lllite_gui.py:1-7]()

## Specialized Architectures

The GUI includes dedicated modules for managing the complex requirements of modern DiT (Diffusion Transformer) models. These architectures often require multiple text encoders (e.g., T5-XXL, CLIP-G, Qwen2.5-VL) and specialized flow-matching parameters.

### System Mapping: GUI to Code Entities

```mermaid
graph LR
    subgraph "GUI Classes"
        SD3Class["sd3Training<br/>class_sd3.py"]
        HunyuanClass["hunyuanImageTraining<br/>class_hunyuan_image.py"]
        AnimaClass["animaTraining<br/>class_anima.py"]
        LuminaClass["luminaTraining<br/>class_lumina.py"]
    end

    subgraph "Code Parameters"
        SD3Args["logit_mean<br/>mode_scale<br/>t5xxl_device"]
        HunyuanArgs["discrete_flow_shift<br/>byt5<br/>fp8_vl"]
        AnimaArgs["qwen3<br/>llm_adapter_path<br/>timestep_sampling"]
    end

    SD3Class --> SD3Args
    HunyuanClass --> HunyuanArgs
    AnimaClass --> AnimaArgs

    subgraph "Scripts"
        SD3Script["sd3_train_network.py"]
        HunyuanScript["hunyuan_image_train_network.py"]
        AnimaScript["anima_train_network.py"]
    end

    SD3Args -.-> SD3Script
    HunyuanArgs -.-> HunyuanScript
    AnimaArgs -.-> AnimaScript
```

Sources: [kohya_gui/class_sd3.py:13-175](), [kohya_gui/class_hunyuan_image.py:8-163](), [kohya_gui/class_anima.py:9-162](), [tests/test_hunyuan_image_lora_gui.py:170-188]()

## ControlNet-LLLite

ControlNet-LLLite is a lightweight alternative to standard ControlNet, specifically optimized for SDXL and Anima models. It uses a LoRA-like module to inject control signals into the U-Net or DiT blocks.

- **Architecture**: Integrates conditioning image embeddings into CrossAttention layers [docs/train_lllite_README.md:19-24]().
- **Implementation**: Managed via `anima_lllite_gui.py` which wraps `anima_train_control_net_lllite.py` [kohya_gui/anima_lllite_gui.py:1-7]().
- **Key Parameters**: `cond_emb_dim` (conditioning embedding dimension) and `lllite_target_layers` (e.g., `self_attn_qkv`) [kohya_gui/anima_lllite_gui.py:73-84]().

For details, see [ControlNet-LLLite](#6.1).

## LyCORIS Training

LyCORIS (LoRA-like Convolutional Networks) provides a variety of algorithms that offer different trade-offs between parameter efficiency and model expressiveness.

- **Supported Algorithms**: LoCon, LoHa, LoKr, DyLoRA, IA3, GLoRA, and BOFT.
- **Analysis Tools**: Includes `analyse_loha.py` and `lycoris_locon_extract.py` for model inspection and conversion [kohya_gui/lora_gui.py:1-50]().

For details, see [LyCORIS Training](#6.2).

## LECO (Low-rank Erasing)

LECO is used for concept erasure (e.g., removing specific artistic styles or objects) from a model without full fine-tuning.

- **Logic**: Uses a prompts file (`leco_prompts.toml`) to define the concepts to be erased and the guidance scale for denoising [kohya_gui/leco_gui.py:80-103]().
- **Scripts**: Routes to `train_leco.py` for SD1.5/2.1 and `sdxl_train_leco.py` for SDXL [kohya_gui/leco_gui.py:126-135]().

For details, see [Additional Model Architectures](#6.3).

## Training Data and Memory Flow

Advanced features often demand higher VRAM. The system implements several strategies to mitigate this:

| Feature | Code Implementation | Description |
|-----------|-----------|-------------|
| **FP8 Training** | `fp8_scaled`, `fp8_vl` | Uses 8-bit floating point for DiT and VLM encoders [kohya_gui/class_hunyuan_image.py:134-145](). |
| **CPU Offloading** | `text_encoder_cpu` | Runs heavy encoders (like T5-XXL or Qwen2.5-VL) on CPU [kohya_gui/class_hunyuan_image.py:148-153](). |
| **Memory Caching** | `cache_text_encoder_outputs` | Saves encoder outputs to RAM or disk to avoid redundant computation [kohya_gui/class_hunyuan_image.py:163-165](). |
| **Block Swapping** | `blocks_to_swap` | (Flux/SD3) Swaps transformer blocks in/out of VRAM during the forward/backward pass. |

```mermaid
graph TB
    subgraph "Data Preparation"
        BaseModel["Base Model<br/>pretrained_model_name_or_path"]
        ImageProcessing["Image Processing<br/>Canny, Depth, etc."]
    end
    
    subgraph "Dataset Structure"
        TrainingImages["Training Images<br/>image_dir"]
        ConditioningImages["Conditioning Images<br/>conditioning_data_dir"]
        DatasetConfig["Dataset Configuration<br/>dataset.toml"]
    end
    
    subgraph "Memory Optimization"
        FP8["FP8 Scaling<br/>--fp8_base"]
        CPUExt["CPU Text Encoder<br/>--text_encoder_cpu"]
        LatentCache["Latent Caching<br/>--cache_latents"]
    end
    
    BaseModel --> TrainingImages
    TrainingImages --> ImageProcessing
    ImageProcessing --> ConditioningImages
    ConditioningImages --> DatasetConfig
    
    DatasetConfig --> LatentCache
    CPUExt --> FP8
    FP8 --> TrainingProcess["Advanced Training Script"]
    
    style TrainingProcess fill:#e1f5fe
    style ConditioningImages fill:#e8f5e8
```

Sources: [kohya_gui/class_hunyuan_image.py:134-165](), [docs/train_lllite_README.md:27-42](), [kohya_gui/anima_lllite_gui.py:110-113]()

## Configuration Summary

Advanced features require specialized configuration management:

| Configuration Section | Required Parameters | Source File |
|----------------------|-------------------|-------------|
| **SD3** | `clip_l`, `clip_g`, `t5xxl`, `logit_mean` | [kohya_gui/class_sd3.py]() |
| **HunyuanImage** | `text_encoder`, `byt5`, `vae`, `discrete_flow_shift` | [kohya_gui/class_hunyuan_image.py]() |
| **Anima** | `qwen3`, `vae`, `llm_adapter_path` | [kohya_gui/class_anima.py]() |
| **LECO** | `prompts_file`, `leco_denoise_guidance_scale` | [kohya_gui/leco_gui.py]() |

Sources: [kohya_gui/class_sd3.py:74-149](), [kohya_gui/class_hunyuan_image.py:31-94](), [kohya_gui/class_anima.py:36-90](), [kohya_gui/leco_gui.py:81-103]()

---

# Page: ControlNet-LLLite

# ControlNet-LLLite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/train_lllite_README-ja.md](docs/train_lllite_README-ja.md)
- [docs/train_lllite_README.md](docs/train_lllite_README.md)
- [kohya_gui/anima_lllite_gui.py](kohya_gui/anima_lllite_gui.py)
- [kohya_gui/leco_gui.py](kohya_gui/leco_gui.py)
- [test/config/leco_prompts.toml](test/config/leco_prompts.toml)
- [tests/test_anima_lllite_gui.py](tests/test_anima_lllite_gui.py)
- [tests/test_leco_gui.py](tests/test_leco_gui.py)
- [tests/test_training_setup_errors.py](tests/test_training_setup_errors.py)

</details>



ControlNet-LLLite is a lightweight implementation of ControlNet specifically designed for SDXL models within the kohya_ss training framework. This system provides a "LoRA Like Lite" approach that combines conditioning image embeddings with LoRA-inspired network structures to enable controlled image generation with reduced computational requirements compared to full ControlNet implementations.

The system is currently experimental and supports only SDXL models. For standard LoRA training approaches, see [LoRA Training](#3.1). For other advanced training methodologies, see [LyCORIS Training](#6.2).

## Architecture Overview

ControlNet-LLLite implements a hybrid architecture that maps conditioning images to latent spaces while maintaining the lightweight characteristics of LoRA networks.

### Core Components

```mermaid
graph TB
    subgraph "ControlNet-LLLite Architecture"
        CondImg["Conditioning Image Input"]
        CondEmb["conditioning_image_embedding"]
        LoRANet["LoRA-like Network Module"]
        UNet["SDXL U-Net"]
        
        CondImg --> CondEmb
        CondEmb --> LoRANet
        LoRANet --> UNet
        
        subgraph "U-Net Integration Points"
            CrossAttn["CrossAttention Layers"]
            Attn1["attn1 (q/k/v)"]
            Attn2["attn2 (q)"]
            
            CrossAttn --> Attn1
            CrossAttn --> Attn2
        end
        
        LoRANet --> CrossAttn
    end
    
    subgraph "Configuration Parameters"
        CondEmbDim["--cond_emb_dim"]
        NetworkDim["--network_dim"]
        
        CondEmbDim --> CondEmb
        NetworkDim --> LoRANet
    end
```

Sources: [docs/train_lllite_README.md:19-24]()

### Training and Inference Pipeline

```mermaid
graph LR
    subgraph "Training Pipeline"
        TrainScript["sdxl_train_control_net_lllite.py"]
        ConfigTOML["dataset.toml"]
        TrainData["Training Images"]
        CondData["Conditioning Images"]
        
        ConfigTOML --> TrainScript
        TrainData --> TrainScript
        CondData --> TrainScript
    end
    
    subgraph "Model Output"
        LLLiteModel["LLLite Model (.safetensors)"]
        TrainScript --> LLLiteModel
    end
    
    subgraph "Inference Pipeline"
        InferScript["sdxl_gen_img.py"]
        GuideImage["--guide_image_path"]
        ControlNetParam["--control_net_lllite_models"]
        
        LLLiteModel --> ControlNetParam
        GuideImage --> InferScript
        ControlNetParam --> InferScript
    end
    
    subgraph "Generated Output"
        GenImages["Generated Images"]
        InferScript --> GenImages
    end
```

Sources: [docs/train_lllite_README.md:46-47](), [docs/train_lllite_README.md:85-87]()

## Training Configuration

### GUI and Field Registry

The training interface is implemented in `anima_lllite_gui.py`. It uses a `FIELD_REGISTRY` pattern to manage the mapping between GUI components and training parameters. This ensures that the order of arguments passed to `train_model` remains consistent with the configuration saving and loading logic.

```mermaid
graph TD
    subgraph "GUI Entity Mapping"
        GUI["anima_lllite_tab()"]
        Registry["last_built_field_registry"]
        Entries["last_built_gui_entries"]
        
        GUI --> Registry
        GUI --> Entries
        
        Registry -- "pairs" --> ParamName["Parameter Name"]
        Registry -- "pairs" --> Component["Gradio Component"]
        
        Entries -- "click_adapters" --> TrainBtn["Train Button"]
        Entries -- "click_adapters" --> SaveBtn["Save Button"]
    end
```

Sources: [kohya_gui/anima_lllite_gui.py:59-66](), [tests/test_anima_lllite_gui.py:1-5]()

### Core Training Parameters

The training process uses `sdxl_train_control_net_lllite.py` or `anima_train_control_net_lllite.py` as the main training script with specific parameters for ControlNet-LLLite:

| Parameter | Purpose | Default/Example |
|-----------|---------|-----------------|
| `--cond_emb_dim` | Conditioning image embedding dimension | 32 |
| `--network_dim` | LoRA-like module rank | 64 |
| `--lllite_target_layers` | Target layers for LLLite modules | `self_attn_q` |
| `--full_bf16` | Enable BFloat16 for memory efficiency | true |
| `--gradient_checkpointing` | Enable gradient checkpointing | true |

Sources: [docs/train_lllite_README.md:46-50](), [kohya_gui/anima_lllite_gui.py:73-84]()

### Training Configuration Example

```toml
pretrained_model_name_or_path = "/path/to/model_trained_on.safetensors"
max_train_epochs = 12
max_data_loader_n_workers = 4
persistent_data_loader_workers = true
seed = 42
gradient_checkpointing = true
mixed_precision = "bf16"
save_precision = "bf16"
full_bf16 = true
optimizer_type = "adamw8bit"
learning_rate = 2e-4
xformers = true
output_dir = "/path/to/output/dir"
output_name = "output_name"
save_every_n_epochs = 1
save_model_as = "safetensors"
vae_batch_size = 4
cache_latents = true
cache_latents_to_disk = true
cache_text_encoder_outputs = true
cache_text_encoder_outputs_to_disk = true
network_dim = 64
cond_emb_dim = 32
dataset_config = "/path/to/dataset.toml"
```

Sources: [docs/train_lllite_README.md:56-81]()

## Dataset Requirements

### Dataset Structure

ControlNet-LLLite requires a specialized dataset configuration that includes both training images and corresponding conditioning images:

```mermaid
graph TB
    subgraph "Dataset Configuration"
        DatasetTOML["dataset.toml"]
        
        subgraph "Required Directories"
            ImageDir["image_dir"]
            CondDir["conditioning_data_dir"]
        end
        
        subgraph "Image Files"
            TrainImg["Training Images"]
            CondImg["Conditioning Images"]
            CaptionFiles["Caption Files (.txt)"]
        end
        
        DatasetTOML --> ImageDir
        DatasetTOML --> CondDir
        
        ImageDir --> TrainImg
        ImageDir --> CaptionFiles
        CondDir --> CondImg
        
        subgraph "Naming Convention"
            SameBasename["Same basename required"]
            TrainImg --> SameBasename
            CondImg --> SameBasename
        end
    end
```

Sources: [docs/train_lllite_README.md:27-36]()

### Dataset Configuration Format

```toml
[[datasets.subsets]]
image_dir = "path/to/image/dir"
caption_extension = ".txt"
conditioning_data_dir = "path/to/conditioning/image/dir"
```

Sources: [docs/train_lllite_README.md:31-36]()

## Inference Process

### Inference Configuration

Inference uses `sdxl_gen_img.py` with specific parameters for ControlNet-LLLite:

| Parameter | Purpose | Requirements |
|-----------|---------|--------------|
| `--control_net_lllite_models` | LLLite model file path | .safetensors format |
| `--guide_image_path` | Conditioning image for inference | Pre-processed format |
| Dimension parameters | Auto-extracted from model | No manual specification |

Sources: [docs/train_lllite_README.md:85-87]()

### Unsupported Features

The following ControlNet parameters are not supported in ControlNet-LLLite:
- `--control_net_preps`
- `--control_net_weights` 
- `--control_net_ratios`

Sources: [docs/train_lllite_README.md:87]()

## Integration with kohya_ss

### Memory Optimization

ControlNet-LLLite integrates with kohya_ss memory optimization features:

- **Caching**: Supports `cache_latents` and `cache_text_encoder_outputs`
- **Gradient Checkpointing**: Compatible with `gradient_checkpointing`
- **Mixed Precision**: Supports `full_bf16` for RTX 30+ GPUs
- **Memory Requirements**: Confirmed working with 24GB VRAM

Sources: [docs/train_lllite_README.md:48-49]()

### Limitations and Constraints

- **Model Support**: SDXL only.
- **Augmentation**: `random_crop` is not supported.
- **Architecture**: Only CrossAttention layers (attn1 q/k/v, attn2 q) are supported.
- **Experimental Options**: Options such as `blocks_to_swap`, `cpu_offload_checkpointing`, and `deepspeed` are intentionally not exposed in the GUI as the backend is experimental.

Sources: [docs/train_lllite_README.md:23-24](), [docs/train_lllite_README.md:38-42](), [kohya_gui/anima_lllite_gui.py:1-7]()

### External Integration

ControlNet-LLLite provides external integration options:

- **Sample Models**: Available at `https://huggingface.co/kohya-ss/controlnet-lllite`
- **ComfyUI Support**: Custom node available at `https://github.com/kohya-ss/ControlNet-LLLite-ComfyUI`

Sources: [docs/train_lllite_README.md:13-15]()

---

# Page: LyCORIS Training

# LyCORIS Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kohya_gui/dreambooth_gui.py](kohya_gui/dreambooth_gui.py)
- [kohya_gui/extract_lycoris_locon_gui.py](kohya_gui/extract_lycoris_locon_gui.py)
- [kohya_gui/finetune_gui.py](kohya_gui/finetune_gui.py)
- [kohya_gui/lora_gui.py](kohya_gui/lora_gui.py)
- [kohya_gui/merge_lycoris_gui.py](kohya_gui/merge_lycoris_gui.py)
- [kohya_gui/resize_lora_gui.py](kohya_gui/resize_lora_gui.py)
- [kohya_gui/textual_inversion_gui.py](kohya_gui/textual_inversion_gui.py)
- [presets/lora/iA3-Prodigy-sd15.json](presets/lora/iA3-Prodigy-sd15.json)
- [presets/lora/ia3-sd15.json](presets/lora/ia3-sd15.json)
- [presets/lora/locon-dadaptation-sdxl.json](presets/lora/locon-dadaptation-sdxl.json)
- [presets/lora/loha-sd15.json](presets/lora/loha-sd15.json)
- [presets/lora/lokr-sd15.json](presets/lora/lokr-sd15.json)
- [presets/lora/sd15 - GLoRA v1.0.json](presets/lora/sd15 - GLoRA v1.0.json)
- [presets/lora/sd15 - LoKr v1.1.json](presets/lora/sd15 - LoKr v1.1.json)
- [tools/extract_locon.py](tools/extract_locon.py)
- [tools/lycoris_locon_extract.py](tools/lycoris_locon_extract.py)
- [tools/merge_lycoris.py](tools/merge_lycoris.py)
- [tools/prepare_presets.py](tools/prepare_presets.py)

</details>



## Purpose and Scope

This document covers LyCORIS (LoRA-like Convolutional Networks) training and analysis tools within the kohya_ss system. LyCORIS is an advanced training methodology that extends LoRA techniques to convolutional layers using various algorithm variants including LoHA, LoKr, and OFT. This page details the training configuration, algorithm variants, extraction tools, and merging utilities specific to LyCORIS.

For general LoRA training configuration, see [LoRA Training](#3.1). For other advanced training features, see [Advanced Features](#6).

## LyCORIS Architecture Overview

LyCORIS extends traditional LoRA by applying low-rank decomposition to convolutional layers through specialized mathematical structures. While standard LoRA typically targets linear layers in the Attention blocks, LyCORIS can target the entire U-Net and Text Encoder, including convolutional blocks.

### LyCORIS Training Data Flow

```mermaid
graph TD
    "GUI_lora_gui.py" -- "User Input" --> "save_configuration"
    "save_configuration" -- "TOML Config" --> "run_cmd_advanced_training"
    "run_cmd_advanced_training" -- "CLI Args" --> "sd-scripts/train_network.py"
    
    subgraph "LyCORIS_Engine"
        "sd-scripts/train_network.py" -- "--network_module=lycoris.kohya" --> "LyCORIS_Wrapper"
        "LyCORIS_Wrapper" -- "algo selection" --> "Algorithm_Variants"
    end
    
    subgraph "Algorithm_Variants"
        "LoHA"["LoHA (Hadamard)"]
        "LoKr"["LoKr (Kronecker)"]
        "BOFT"["BOFT (Orthogonal)"]
        "IA3"["IA3 (Scaling)"]
    end
```

Sources: [kohya_gui/lora_gui.py:236-268](), [kohya_gui/lora_gui.py:102-150]()

### Supported Algorithm Variants

The system supports multiple LyCORIS algorithms via the `--network_args` parameter, often configured through presets.

| Algorithm | Key Feature | Implementation Detail |
|-----------|-------------|-----------------------|
| **LoCon** | Standard LoRA for Conv | Applies `lora_up` and `lora_down` to 2D Convolutions. |
| **LoHA** | Hadamard Product | Uses `hada_w1_a/b` and `hada_w2_a/b` for decomposition. [tools/dummy_loha.py:14-17]() |
| **LoKr** | Kronecker Product | Extremely parameter efficient for large layers. |
| **IA3** | Infused Adapter | Scales activations rather than adding weights. |
| **BOFT/Diag-OFT** | Orthogonal Finetuning | Maintains the orthogonal property of pretrained weights. |
| **GLoRA** | Generalized LoRA | Combines multiple adaptation techniques. |

Sources: [kohya_gui/lora_gui.py:92-99](), [kohya_gui/lora_gui.py:236-248]()

## Training Configuration

LyCORIS training is primarily managed through the LoRA tab by setting the `LoRA_type` to `LyCORIS` or using specific `network_args`.

### LyCORIS Presets
The GUI provides standard presets for targeting specific model components:
- `attn-mlp`: Targets Attention layers and Multi-Layer Perceptrons.
- `attn-only`: Targets only Attention layers.
- `full`: Targets all supported layers.
- `unet-transformer-only`: Specific to SDXL/SD1.5 Transformer blocks.
- `unet-convblock-only`: Targets the ResNet/Convolutional blocks.

Sources: [kohya_gui/lora_gui.py:92-99]()

### Technical Parameters

| GUI Field | CLI Argument | Description |
|-----------|--------------|-------------|
| `conv_dim` | `--network_args conv_dim=X` | Rank for convolutional layers. [kohya_gui/lora_gui.py:249]() |
| `conv_alpha` | `--network_args conv_alpha=X` | Alpha scaling for convolutional layers. [kohya_gui/lora_gui.py:250]() |
| `use_cp` | `--network_args use_cp=True` | Uses CP-Decomposition for convolutional layers. [kohya_gui/lora_gui.py:240]() |
| `decompose_both` | `--network_args decompose_both=True` | Decomposes both dimensions in LoKr. [kohya_gui/lora_gui.py:247]() |

Sources: [kohya_gui/lora_gui.py:232-268](), [presets/lora/locon-dadaptation-sdxl.json:17-21]()

## Analysis and Utility Tools

### LyCORIS Extraction (LoCon/LoHA)

The `lycoris_locon_extract.py` utility allows users to extract the difference between a fine-tuned model and its base model as a LyCORIS module.

```mermaid
graph LR
    "Base_Model"["Base Model (SD1.5/SDXL)"] --> "Extractor[lycoris_locon_extract.py]"
    "FineTuned_Model"["Fine-tuned Checkpoint"] --> "Extractor[lycoris_locon_extract.py]"
    
    "Extractor[lycoris_locon_extract.py]" -- "SVD/Mode Selection" --> "Extraction_Logic"
    
    subgraph "Extraction_Logic"
        "Fixed"["Fixed Dim"]
        "Threshold"["Singular Value Threshold"]
        "Ratio"["Ratio-based"]
    end
    
    "Extraction_Logic" --> "Output_LyCORIS"["LyCORIS (.safetensors)"]
```

Sources: [tools/lycoris_locon_extract.py:7-50](), [kohya_gui/extract_lycoris_locon_gui.py:26-45]()

#### Extraction Modes
- **Fixed**: Uses specific `linear_dim` and `conv_dim`. [tools/lycoris_locon_extract.py:58-68]()
- **Threshold**: Extracts components based on a singular value threshold. [tools/lycoris_locon_extract.py:70-80]()
- **Ratio**: Uses a ratio of singular values to determine rank. [tools/lycoris_locon_extract.py:82-92]()

### Merging LyCORIS

The `merge_lycoris.py` tool integrates a LyCORIS module back into a standard Stable Diffusion checkpoint.

- **Inputs**: Base model path, LyCORIS model path, and merge weight. [tools/merge_lycoris.py:9-17]()
- **Functionality**: Uses `lycoris.utils.merge` to apply weights to the TE and U-Net state dicts. [tools/merge_lycoris.py:49-95]()
- **Output**: A standalone `.safetensors` or `.ckpt` file. [tools/merge_lycoris.py:98-121]()

Sources: [kohya_gui/merge_lycoris_gui.py:26-35](), [tools/merge_lycoris.py:64-95]()

## Model Structure and Metadata

### Metadata Configuration

LyCORIS models store training hyperparameters in the safetensors metadata for reproducibility and compatibility with loaders like ComfyUI or A1111.

| Field | Purpose |
|-------|---------|
| `ss_network_module` | Set to `lycoris.kohya`. [tools/dummy_loha.py:142]() |
| `ss_network_algo` | Defines the specific algorithm (e.g., `locon`, `loha`, `lokr`). [tools/dummy_loha.py:145]() |
| `ss_network_args` | JSON string containing `conv_dim`, `conv_alpha`, etc. [tools/dummy_loha.py:148-161]() |

Sources: [tools/dummy_loha.py:142-162]()

### LoHA Tensor Organization

LoHA models use a dual-weight structure for the Hadamard product:

```mermaid
graph TD
    "Module_Prefix"["lora_unet_..."] --> "hada_w1_a"["Weight 1A (Rank)"]
    "Module_Prefix" --> "hada_w1_b"["Weight 1B (Dim)"]
    "Module_Prefix" --> "hada_w2_a"["Weight 2A (Rank)"]
    "Module_Prefix" --> "hada_w2_b"["Weight 2B (Dim)"]
    "Module_Prefix" --> "alpha"["Scaling Alpha"]
```

Sources: [tools/dummy_loha.py:104-140](), [tools/analyse_loha.py:46-96]()

## Usage Examples

### Extraction via CLI
```bash
python tools/lycoris_locon_extract.py \
    --is_sdxl \
    --mode fixed \
    --linear_dim 32 \
    --conv_dim 16 \
    --safetensors \
    path/to/base_model.safetensors \
    path/to/db_model.safetensors \
    path/to/output_lycoris.safetensors
```
Sources: [tools/lycoris_locon_extract.py:134-187]()

### Merging via CLI
```bash
python tools/merge_lycoris.py \
    path/to/base_model.safetensors \
    path/to/lycoris_model.safetensors \
    path/to/merged_output.safetensors \
    --weight 1.0 \
    --dtype float16
```
Sources: [tools/merge_lycoris.py:64-121]()

---

# Page: Additional Model Architectures

# Additional Model Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [_typos.toml](_typos.toml)
- [assets/js/iframeResizer.contentWindow.min.js](assets/js/iframeResizer.contentWindow.min.js)
- [kohya_gui/anima_lllite_gui.py](kohya_gui/anima_lllite_gui.py)
- [kohya_gui/class_anima.py](kohya_gui/class_anima.py)
- [kohya_gui/class_hunyuan_image.py](kohya_gui/class_hunyuan_image.py)
- [kohya_gui/class_lumina.py](kohya_gui/class_lumina.py)
- [kohya_gui/class_sd3.py](kohya_gui/class_sd3.py)
- [kohya_gui/leco_gui.py](kohya_gui/leco_gui.py)
- [presets/dreambooth/sd3_bdsqlsz_v1.json](presets/dreambooth/sd3_bdsqlsz_v1.json)
- [test/config/leco_prompts.toml](test/config/leco_prompts.toml)
- [tests/test_anima_finetune_gui.py](tests/test_anima_finetune_gui.py)
- [tests/test_anima_lllite_gui.py](tests/test_anima_lllite_gui.py)
- [tests/test_anima_lora_gui.py](tests/test_anima_lora_gui.py)
- [tests/test_get_executable_path.py](tests/test_get_executable_path.py)
- [tests/test_hunyuan_image_lora_gui.py](tests/test_hunyuan_image_lora_gui.py)
- [tests/test_leco_gui.py](tests/test_leco_gui.py)
- [tests/test_lumina_finetune_gui.py](tests/test_lumina_finetune_gui.py)
- [tests/test_lumina_lora_gui.py](tests/test_lumina_lora_gui.py)
- [tests/test_training_setup_errors.py](tests/test_training_setup_errors.py)

</details>



The `kohya_ss` GUI extends support beyond standard Stable Diffusion models to include specialized architectures like **Anima**, **Lumina**, **HunyuanImage-2.1**, and **Stable Diffusion 3 (SD3)**. Additionally, it integrates **LECO (Low-rank Adaptation for Concept Erasure)** for targeted concept removal. These architectures often require unique text encoders (Qwen, T5-XXL, byT5), specific flow-matching parameters, and dedicated training scripts.

## Architecture Integration Map

The following diagram illustrates how the GUI components map to the underlying training scripts and model-specific logic.

### Natural Language Space to Code Entity Space
| System Name | GUI Component Class | Backend Script |
|:---|:---|:---|
| **Anima** | `animaTraining` [[kohya_gui/class_anima.py:9]]() | `anima_train_network.py` [[tests/test_anima_lora_gui.py:198]]() |
| **Lumina** | `luminaTraining` [[kohya_gui/class_lumina.py]]() | `lumina_train_network.py` |
| **HunyuanImage** | `hunyuanImageTraining` [[kohya_gui/class_hunyuan_image.py:8]]() | `hunyuan_image_train_network.py` [[tests/test_hunyuan_image_lora_gui.py:187]]() |
| **SD3** | `sd3Training` [[kohya_gui/class_sd3.py:13]]() | `sd3_train_network.py` |
| **LECO** | `leco_tab` [[kohya_gui/leco_gui.py:350]]() | `train_leco.py` / `sdxl_train_leco.py` [[kohya_gui/leco_gui.py:129-133]]() |

```mermaid
graph TD
    subgraph "GUI Layer (Gradio)"
        A["lora_gui.py"] -- "calls" --> B["animaTraining"]
        A -- "calls" --> C["hunyuanImageTraining"]
        A -- "calls" --> D["sd3Training"]
        E["leco_gui.py"] -- "independent tab" --> F["leco_tab"]
    end

    subgraph "Parameter Mapping"
        B -- "configures" --> B1["anima_train_network.py"]
        C -- "configures" --> C1["hunyuan_image_train_network.py"]
        D -- "configures" --> D1["sd3_train_network.py"]
        F -- "configures" --> F1["train_leco.py"]
    end

    subgraph "Model Specific Entities"
        B1 --> B2["Qwen2-VL / Qwen3"]
        C1 --> C2["byT5 + Qwen2.5-VL"]
        D1 --> D2["T5-XXL + CLIP-L/G"]
    end
```
**Sources:** [[kohya_gui/class_anima.py:9]](), [[kohya_gui/class_hunyuan_image.py:8]](), [[kohya_gui/class_sd3.py:13]](), [[kohya_gui/leco_gui.py:129-133]](), [[tests/test_anima_lora_gui.py:198]]().

---

## 1. Anima & ControlNet-LLLite
The Anima architecture utilizes the `animaTraining` class to manage its complex dependency on the Qwen text encoder and specific VAE requirements.

### Key Implementation Details
- **Text Encoders:** Requires paths for `qwen3` (Qwen3-0.6B) and an optional `t5_tokenizer_path` [[kohya_gui/class_anima.py:36-109]]().
- **Flow Matching:** Supports `discrete_flow_shift` and various `timestep_sampling` strategies like `sigmoid` or `flux_shift` [[kohya_gui/class_anima.py:112-126]]().
- **ControlNet-LLLite:** A specialized interface in `anima_lllite_gui.py` allows training ControlNet-LLLite models for Anima, targeting specific layers like `self_attn_qkv` or `mlp_fc1_pre` [[kohya_gui/anima_lllite_gui.py:73-84]]().

**Sources:** [[kohya_gui/class_anima.py:36-126]](), [[kohya_gui/anima_lllite_gui.py:73-84]]().

---

## 2. HunyuanImage-2.1
HunyuanImage-2.1 training is characterized by its dual text encoder setup and specific memory optimization flags.

### Data Flow & Constraints
- **Mandatory Paths:** Users must provide `text_encoder` (Qwen2.5-VL), `byt5` (byT5), and `vae` paths [[kohya_gui/class_hunyuan_image.py:31-83]]().
- **Memory Optimization:** Includes `text_encoder_cpu` to offload encoders to system RAM and `fp8_vl` for 8-bit quantization of the VLM [[kohya_gui/class_hunyuan_image.py:140-153]]().
- **Forced Settings:** When HunyuanImage is selected, the GUI forces `network_train_unet_only` to `True` because the current implementation does not support training the text encoders via LoRA [[tests/test_hunyuan_image_lora_gui.py:123-126]]().

**Sources:** [[kohya_gui/class_hunyuan_image.py:31-153]](), [[tests/test_hunyuan_image_lora_gui.py:123-126]]().

---

## 3. Stable Diffusion 3 (SD3)
The `sd3Training` class manages the specific weighting schemes and triple-model loading (CLIP-L, CLIP-G, T5-XXL) required for SD3.

### SD3 Specific Parameters
| Parameter | Role | Default |
|:---|:---|:---|
| `weighting_scheme` | Controls noise scheduling (e.g., `logit_normal`, `sigma_sqrt`) | `logit_normal` |
| `logit_mean` / `logit_std` | Parameters for the logit-normal weighting distribution | `0.0` / `1.0` |
| `t5xxl_device` | Allows offloading the large T5-XXL model to a specific device | `""` |
| `save_t5xxl` | Whether to include T5-XXL weights in the output | `False` |

**Sources:** [[kohya_gui/class_sd3.py:74-175]]().

---

## 4. LECO (Concept Erasure)
The LECO interface (`leco_gui.py`) is a standalone training pipeline used to erase specific concepts from a model by providing positive and negative prompts rather than a traditional image dataset.

### LECO Execution Logic
```mermaid
sequenceDiagram
    participant GUI as leco_gui.py
    participant CE as CommandExecutor
    participant Script as train_leco.py

    GUI->>GUI: open_configuration() (Load JSON)
    GUI->>GUI: validate_args_setting()
    GUI->>CE: run_cmd_advanced_training()
    CE->>Script: accelerate launch --prompts_file [PATH]
    Script->>Script: Calculate cross-attention loss
    Script-->>GUI: Update training status
```
- **Prompts File:** Unlike other tabs, LECO requires a `.toml` prompts file containing the concepts to be erased and their target anchors [[kohya_gui/leco_gui.py:81]]().
- **Denoising Guidance:** Uses `leco_denoise_guidance_scale` to control the strength of the concept removal during the training steps [[kohya_gui/leco_gui.py:103]]().

**Sources:** [[kohya_gui/leco_gui.py:81-103]](), [[tests/test_leco_gui.py:136-145]]().

---

## 5. Testing and Validation
The repository maintains regression tests to ensure that model-specific parameters are correctly forwarded to the backend TOML configurations.

- **Anima Regression:** `tests/test_anima_lora_gui.py` verifies that `network_module` is correctly set to `networks.lora_anima` and that incompatible SD1.5 arguments (like `clip_skip`) are stripped [[tests/test_anima_lora_gui.py:123-164]]().
- **Hunyuan Regression:** `tests/test_hunyuan_image_lora_gui.py` ensures that `--v2` is excluded even if set, as it is incompatible with the Hunyuan architecture [[tests/test_hunyuan_image_lora_gui.py:151-158]]().
- **LECO Field Registry:** `tests/test_leco_gui.py` validates that the `FIELD_REGISTRY` stays in sync with the `train_model` signature to prevent argument mismatch during execution [[tests/test_leco_gui.py:170-192]]().

**Sources:** [[tests/test_anima_lora_gui.py:123-164]](), [[tests/test_hunyuan_image_lora_gui.py:151-158]](), [[tests/test_leco_gui.py:170-192]]().

---

# Page: Monitoring and Visualization

# Monitoring and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [kohya_gui/class_accelerate_launch.py](kohya_gui/class_accelerate_launch.py)
- [kohya_gui/class_command_executor.py](kohya_gui/class_command_executor.py)
- [kohya_gui/class_sample_images.py](kohya_gui/class_sample_images.py)
- [kohya_gui/class_tensorboard.py](kohya_gui/class_tensorboard.py)
- [kohya_gui/kontext_manual_caption_gui.py](kohya_gui/kontext_manual_caption_gui.py)
- [kohya_gui/manual_caption_gui.py](kohya_gui/manual_caption_gui.py)
- [local_train.py](local_train.py)
- [test/config/dataset.toml](test/config/dataset.toml)
- [test/config/dreambooth-AdamW8bit-toml.json](test/config/dreambooth-AdamW8bit-toml.json)
- [tests/test_command_executor.py](tests/test_command_executor.py)
- [tests/test_tensorboard_visibility.py](tests/test_tensorboard_visibility.py)
- [tools/extract_loha.ps1](tools/extract_loha.ps1)

</details>



This document covers the monitoring and visualization capabilities of the kohya_ss system. The system provides comprehensive monitoring tools for training processes, including TensorBoard integration for metrics visualization, command execution management with subprocess tracking, and automated sample image generation.

## TensorBoard Integration

The kohya_ss system provides integrated TensorBoard support through the `TensorboardManager` class, which handles the lifecycle management of TensorBoard processes.

### TensorBoard Manager Architecture

```mermaid
graph TB
    subgraph "TensorBoard Management"
        TBManager["TensorboardManager"]
        TBProcess["tensorboard_proc (subprocess.Popen)"]
        TBThread["thread (Thread)"]
        StopEvent["stop_event (Event)"]
    end
    
    subgraph "GUI Interface"
        StartBtn["button_start_tensorboard"]
        StopBtn["button_stop_tensorboard"]
        OpenBtn["button_open_tensorboard"]
    end
    
    subgraph "Configuration"
        TBPort["tensorboard_port (DEFAULT: 6006)"]
        TBHost["tensorboard_host (DEFAULT: 0.0.0.0)"]
        LogDir["logging_dir"]
    end
    
    subgraph "External Process"
        TBServer["TensorBoard Server (localhost:6006)"]
        Browser["Web Browser"]
    end
    
    TBManager --> TBProcess
    TBManager --> TBThread
    TBManager --> StopEvent
    
    StartBtn --> TBManager
    StopBtn --> TBManager
    OpenBtn --> Browser
    
    TBPort --> TBManager
    TBHost --> TBManager
    LogDir --> TBManager
    
    TBProcess --> TBServer
    TBThread --> Browser
    TBServer --> Browser
```

The `TensorboardManager` class [kohya_gui/class_tensorboard.py:27]() handles the visibility of the TensorBoard UI based on system support. It checks for `tensorboard` in the PATH and AVX instruction support via `check_avx_support()` [kohya_gui/class_tensorboard.py:9-19]().

**Sources:** [kohya_gui/class_tensorboard.py:9-46](), [tests/test_tensorboard_visibility.py:9-32]()

### TensorBoard Lifecycle Management

The system manages TensorBoard processes through the following methods:

| Method | Purpose | Implementation Details |
|--------|---------|------------------------|
| `start_tensorboard()` | Launches process | Terminates existing processes first, validates `logging_dir`, and uses `subprocess.Popen` with `setup_environment()` [kohya_gui/class_tensorboard.py:58-100](). |
| `stop_tensorboard()` | Cleans up | Terminates the subprocess and joins the browser-opening thread [kohya_gui/class_tensorboard.py:102-118](). |
| `open_tensorboard_url()`| Browser Launch | Constructs the URL using `tensorboard_host` and `tensorboard_port` [kohya_gui/class_tensorboard.py:53-56](). |

The manager supports a `headless` mode [kohya_gui/class_tensorboard.py:31](). In non-headless mode, it spawns a background `Thread` to automatically open the browser after a configurable `wait_time` [kohya_gui/class_tensorboard.py:92-98]().

**Sources:** [kohya_gui/class_tensorboard.py:53-118]()

## Command Execution Monitoring

The `CommandExecutor` class [kohya_gui/class_command_executor.py:96]() manages the execution of training scripts (e.g., `train_network.py`) and provides real-time feedback and termination controls.

### Process Management and Log Teeing

```mermaid
graph TB
    subgraph "CommandExecutor Entity Space"
        Executor["CommandExecutor"]
        Popen["subprocess.Popen"]
        TeeThread["_tee_thread (Thread)"]
        RingBuffer["_output_lines (Deque)"]
    end

    subgraph "Function Logic"
        Exec["execute_command()"]
        Drain["drain_stream_to_buffer()"]
        Kill["kill_command()"]
        Wait["wait_for_training_to_end()"]
    end

    Executor --> Exec
    Exec --> Popen
    Exec --> TeeThread
    TeeThread --> Drain
    Drain --> RingBuffer
    Kill --> Executor
    Wait --> Executor
```

The `CommandExecutor` uses a "tee" mechanism to capture the last 40 lines of training logs while still streaming them to the standard output [kohya_gui/class_command_executor.py:108-111](). This is implemented via `drain_stream_to_buffer` [kohya_gui/class_command_executor.py:40-68](), which reads from the subprocess `stdout` and appends to a `collections.deque`.

**Sources:** [kohya_gui/class_command_executor.py:40-68](), [kohya_gui/class_command_executor.py:108-167]()

### Failure Summarization

When a training process ends, `summarize_training_end()` [kohya_gui/class_command_executor.py:70-93]() determines the final status:
*   **User Stop:** If `_stopped_by_user` is true, it reports a "cancelled" status even if the exit code is non-zero [kohya_gui/class_command_executor.py:81-82]().
*   **Success:** Exit code 0 is reported as successful [kohya_gui/class_command_executor.py:87-88]().
*   **Failure:** Non-zero exit codes trigger an error message that includes the last log lines from the ring buffer to provide immediate context (e.g., OOM errors) [kohya_gui/class_command_executor.py:90-92]().

**Sources:** [kohya_gui/class_command_executor.py:70-93](), [tests/test_command_executor.py:58-93]()

## Sample Image Generation

The `SampleImages` class [kohya_gui/class_sample_images.py:107]() provides a Gradio interface for configuring sample generation during the training loop.

### Configuration Parameters
The training scripts (via `sd-scripts`) interpret specific flags configured in this tab:
*   `sample_every_n_steps`: Triggers generation every X steps [kohya_gui/class_sample_images.py:128]().
*   `sample_every_n_epochs`: Triggers generation every X epochs [kohya_gui/class_sample_images.py:134]().
*   `sample_sampler`: Selection of samplers such as `euler_a`, `ddim`, or `dpmsolver++` [kohya_gui/class_sample_images.py:140-162]().
*   `sample_prompts`: A multi-line textbox where each line represents a prompt. It supports flags like `--w` (width), `--h` (height), `--d` (seed), and `--n` (negative prompt) [kohya_gui/class_sample_images.py:164-171]().

### Prompt File Lifecycle
The function `create_prompt_file()` [kohya_gui/class_sample_images.py:20-39]() is responsible for saving these prompts into a `prompt.txt` file located in the `sample` subdirectory of the training output directory. This file is then passed to the training script via the `--sample_prompts` argument.

**Sources:** [kohya_gui/class_sample_images.py:20-39](), [kohya_gui/class_sample_images.py:123-172]()

## Accelerate Launch Configuration

The `AccelerateLaunch` class [kohya_gui/class_accelerate_launch.py:12]() manages the resource selection and hardware configuration for launching training via Hugging Face's `accelerate` library.

### Resource Selection
The interface allows users to monitor and configure:
*   **Mixed Precision:** Options for `fp16`, `bf16`, or `fp8` [kohya_gui/class_accelerate_launch.py:21-26]().
*   **Compute Resources:** `num_processes`, `num_machines`, and `num_cpu_threads_per_process` [kohya_gui/class_accelerate_launch.py:27-52]().
*   **Dynamo Optimization:** Integration with PyTorch 2.0 Dynamo backends (e.g., `inductor`, `tensorrt`) and modes (`reduce-overhead`, `max-autotune`) [kohya_gui/class_accelerate_launch.py:54-97]().

### Hardware and Multi-GPU Monitoring
For multi-GPU setups, the class provides:
*   `multi_gpu` checkbox to enable distributed training [kohya_gui/class_accelerate_launch.py:101-105]().
*   `gpu_ids` textbox for specific device targeting, including a `validate_gpu_ids` blur event to ensure valid integer IDs between 0 and 128 [kohya_gui/class_accelerate_launch.py:108-130]().
*   `main_process_port` for inter-process communication [kohya_gui/class_accelerate_launch.py:132-140]().

**Sources:** [kohya_gui/class_accelerate_launch.py:19-150]()

## Manual Captioning Visualization

While primarily a utility, the manual captioning interfaces (`ManualCaptionGui` and `KontextManualCaptionGui`) provide visualization of the dataset during the preparation phase.

*   **Pagination:** Images are displayed in batches (default `IMAGES_TO_SHOW = 5`) with pagination controls [kohya_gui/manual_caption_gui.py:13](), [kohya_gui/manual_caption_gui.py:61-62]().
*   **Tag Visualization:** `_get_tag_checkbox_updates` [kohya_gui/manual_caption_gui.py:39-49]() dynamically generates checkboxes for "Quick Tags," allowing users to see which tags are currently present in an image's caption file.
*   **Paired Visualization:** `KontextManualCaptionGui` [kohya_gui/kontext_manual_caption_gui.py:1]() visualizes "control" vs "target" image pairs, useful for ControlNet-style training datasets.

**Sources:** [kohya_gui/manual_caption_gui.py:13-62](), [kohya_gui/kontext_manual_caption_gui.py:14-81]()

---

# Page: Development and CI/CD

# Development and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker_publish.yml](.github/workflows/docker_publish.yml)
- [.github/workflows/typos.yaml](.github/workflows/typos.yaml)
- [AGENTS.md](AGENTS.md)
- [SECURITY.md](SECURITY.md)
- [_typos.toml](_typos.toml)
- [assets/js/icon_button_titles.js](assets/js/icon_button_titles.js)
- [assets/js/iframeResizer.contentWindow.min.js](assets/js/iframeResizer.contentWindow.min.js)
- [docs/AGENTS.md](docs/AGENTS.md)
- [examples/pull kohya_ss sd-scripts updates in.md](examples/pull kohya_ss sd-scripts updates in.md)
- [kohya_gui/AGENTS.md](kohya_gui/AGENTS.md)
- [kohya_gui/class_anima.py](kohya_gui/class_anima.py)
- [kohya_gui/class_hunyuan_image.py](kohya_gui/class_hunyuan_image.py)
- [kohya_gui/localization.py](kohya_gui/localization.py)
- [kohya_gui/localization_ext.py](kohya_gui/localization_ext.py)
- [kohya_gui/settings_gui.py](kohya_gui/settings_gui.py)
- [localizations/zh-TW.json](localizations/zh-TW.json)
- [test/AGENTS.md](test/AGENTS.md)
- [tests/AGENTS.md](tests/AGENTS.md)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_anima_lora_gui.py](tests/test_anima_lora_gui.py)
- [tests/test_dreambooth_gui.py](tests/test_dreambooth_gui.py)
- [tests/test_finetune_gui.py](tests/test_finetune_gui.py)
- [tests/test_get_executable_path.py](tests/test_get_executable_path.py)
- [tests/test_hunyuan_image_lora_gui.py](tests/test_hunyuan_image_lora_gui.py)
- [tests/test_lora_gui.py](tests/test_lora_gui.py)
- [tests/test_textual_inversion_gui.py](tests/test_textual_inversion_gui.py)
- [tools/AGENTS.md](tools/AGENTS.md)

</details>



This document covers the development tools, continuous integration/continuous deployment (CI/CD) pipeline, code quality management, and localization systems used in the kohya_ss repository. This includes automated testing, code quality checks, translation management, and deployment processes that support the development workflow.

## Code Quality Management

The repository implements automated code quality checks through GitHub Actions workflows and configuration-driven tools.

### Typos Detection System

The codebase uses the `typos` tool for automated spell checking and typo detection across the entire repository.

```mermaid
graph TD
    subgraph "GitHub Actions"
        PushEvent["Push Event"]
        PREvent["Pull Request Event"]
        TyposWorkflow["typos.yaml workflow"]
    end
    
    subgraph "Typos Configuration"
        TyposConfig["_typos.toml"]
        ExtendWords["extend-words section"]
        ExtendIds["extend-identifiers section"]
        FileExclusions["files.extend-exclude"]
    end
    
    subgraph "Typos Tool"
        TyposAction["crate-ci/typos@v1.34.0"]
        TyposCheck["Typo Detection"]
        TyposReport["Error Report"]
    end
    
    PushEvent --> TyposWorkflow
    PREvent --> TyposWorkflow
    TyposWorkflow --> TyposAction
    TyposConfig --> TyposAction
    ExtendWords --> TyposAction
    ExtendIds --> TyposAction
    FileExclusions --> TyposAction
    TyposAction --> TyposCheck
    TyposCheck --> TyposReport
```

The typos checking system is configured through `_typos.toml` [1-41]() with custom word extensions and exclusions. The workflow `.github/workflows/typos.yaml` [1-22]() runs automatically on pushes and pull requests, using the `crate-ci/typos@v1.34.0` action.

**Sources:** [.github/workflows/typos.yaml:1-22](), [_typos.toml:1-41]()

### Configuration Structure

The typos configuration supports several key sections:

| Section | Purpose | Example |
|---------|---------|---------|
| `[default.extend-words]` | Custom words to allow | `parms="parms"`, `byt="byt"` (ByT5) |
| `[default.extend-identifiers]` | Custom identifiers | Technical abbreviations |
| `[files]` | File exclusions | `extend-exclude = ["_typos.toml", "venv"]` |

The configuration includes numerous technical terms and abbreviations commonly used in machine learning contexts, such as `nin`, `parms`, `shs`, `sts`, and model-specific terms like `byt` for the ByT5 text encoder used in HunyuanImage-2.1 [_typos.toml:7-32]().

**Sources:** [_typos.toml:4-32](), [_typos.toml:35-41]()

## Test Suite Structure

The repository maintains a regression test suite using `unittest` and `pytest` to ensure GUI logic correctly maps to backend CLI arguments.

### Test Architecture and Flow

```mermaid
graph TD
    subgraph "Test Execution"
        Pytest["pytest"]
        Conftest["conftest.py"]
    end

    subgraph "Test Classes"
        LoraTests["TestLoraGuiFieldRegistry"]
        HunyuanTests["TestHunyuanImageLoraConfigOutput"]
        AnimaTests["TestAnimaLoraConfigOutput"]
    end

    subgraph "Mocking & Adapters"
        MockExec["mock_executor()"]
        BuildKwargs["build_train_model_kwargs()"]
        RunLoadTOML["run_train_model_and_load_toml()"]
    end

    subgraph "Code Entities"
        TrainModel["lora_gui.train_model"]
        FieldReg["FIELD_REGISTRY"]
        PrintTOML["print_command_and_toml"]
    end

    Pytest --> Conftest
    Conftest --> BuildKwargs
    BuildKwargs --> TrainModel
    LoraTests --> FieldReg
    HunyuanTests --> RunLoadTOML
    AnimaTests --> RunLoadTOML
    RunLoadTOML --> PrintTOML
    MockExec --> TrainModel
```

### Key Testing Components

*   **Regression Testing**: Tests verify that specific GitHub issues (e.g., #3520, #3522, #3543) remain fixed. For instance, `TestLoraGuiFieldRegistry` ensures the `FIELD_REGISTRY` matches the `train_model` signature order [tests/test_lora_gui.py:4-11]().
*   **Headless Validation**: The `build_train_model_kwargs` function in `conftest.py` [78-125]() allows calling training functions without a live Gradio session by filling missing parameters with type-appropriate defaults.
*   **TOML Verification**: `run_train_model_and_load_toml` [tests/conftest.py:136-150]() executes the training logic in `print_only` mode, captures the generated TOML configuration, and loads it for assertion.
*   **Model Specific Tests**:
    *   **HunyuanImage-2.1**: Verifies that `network_module` is set to `networks.lora_hunyuan_image` and incompatible SD args like `clip_skip` are excluded [tests/test_hunyuan_image_lora_gui.py:119-150]().
    *   **Anima**: Ensures `anima_train_network.py` is invoked when the Anima checkbox is enabled [tests/test_anima_lora_gui.py:182-199]().

**Sources:** [tests/test_lora_gui.py:1-11](), [tests/conftest.py:78-150](), [tests/test_hunyuan_image_lora_gui.py:119-150](), [tests/test_anima_lora_gui.py:182-199]()

## Localization System

The localization system uses JSON-based translation files to map English keys to various languages.

### Translation Architecture

The system uses `localization.py` and `localization_ext.py` to handle string replacements. The [localizations/zh-TW.json]() file provides a comprehensive mapping for Traditional Chinese.

| English Key | Translation (zh-TW) | Context |
|-------------|---------------------|---------|
| `"Learning rate"` | `"學習率"` | Basic Training [localizations/zh-TW.json:185]() |
| `"Cache latents"` | `"暫存潛空間資料"` | Performance [localizations/zh-TW.json:52]() |
| `"Network Dimension (Rank)"` | `"網路維度 (Rank)"` | LoRA Configuration [localizations/zh-TW.json:254]() |

**Sources:** [localizations/zh-TW.json:52-254]()

## CI/CD Pipeline

The repository uses GitHub Actions for both quality assurance and automated deployment.

### Docker Publish Workflow

The `.github/workflows/docker_publish.yml` workflow automates the creation of container images.

```mermaid
graph LR
    subgraph "Triggers"
        TagPush["Tag Push (v*)"]
        Manual["workflow_dispatch"]
    end

    subgraph "Job: docker-tag"
        Checkout["Checkout (submodules: true)"]
        DiskSpace["Free Disk Space"]
        Buildx["Set up Docker Buildx"]
        BuildPush["Build and Push"]
    end

    subgraph "Registry"
        GHCR["ghcr.io/kohya-ss-gui"]
    end

    TagPush --> Checkout
    Manual --> Checkout
    Checkout --> DiskSpace
    DiskSpace --> Buildx
    Buildx --> BuildPush
    BuildPush --> GHCR
```

*   **Image Metadata**: Uses `docker/metadata-action` to tag images with semver patterns (e.g., `v2`, `v2.1.0`) [.github/workflows/docker_publish.yml:45-58]().
*   **Resource Management**: Includes a "Free Disk Space" step to handle the large image size (~10GB) [.github/workflows/docker_publish.yml:33-44]().
*   **Caching**: Implements registry-based caching (`type=registry`) to avoid GitHub Actions capacity limits [.github/workflows/docker_publish.yml:87-89]().

**Sources:** [.github/workflows/docker_publish.yml:1-92]()

## Coding Guidelines (AGENTS.md)

The repository includes `AGENTS.md` files (e.g., in `kohya_gui/`, `tools/`, `tests/`) which serve as instructions for AI coding agents and developers. These guidelines emphasize:
*   Maintaining the `FIELD_REGISTRY` pattern for Gradio component management.
*   Ensuring argument parity between GUI tabs and backend scripts.
*   Handling path resolution via `resolve_repo_path` to maintain cross-platform compatibility [tests/conftest.py:56-75]().

**Sources:** [tests/conftest.py:56-75](), [kohya_gui/AGENTS.md](), [AGENTS.md]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.python-version](.python-version)
- [.release](.release)
- [README.md](README.md)
- [config example.toml](config example.toml)
- [docs/LoRA/options.md](docs/LoRA/options.md)
- [kohya_gui/class_advanced_training.py](kohya_gui/class_advanced_training.py)
- [kohya_gui/class_basic_training.py](kohya_gui/class_basic_training.py)
- [kohya_gui/class_configuration_file.py](kohya_gui/class_configuration_file.py)
- [kohya_gui/class_flux1.py](kohya_gui/class_flux1.py)
- [kohya_gui/class_source_model.py](kohya_gui/class_source_model.py)
- [kohya_gui/common_gui.py](kohya_gui/common_gui.py)
- [kohya_gui/dreambooth_gui.py](kohya_gui/dreambooth_gui.py)
- [kohya_gui/finetune_gui.py](kohya_gui/finetune_gui.py)
- [kohya_gui/lora_gui.py](kohya_gui/lora_gui.py)
- [kohya_gui/textual_inversion_gui.py](kohya_gui/textual_inversion_gui.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [uv.lock](uv.lock)

</details>



This page provides technical definitions for domain-specific terms, architectural patterns, and jargon used within the `kohya_ss` codebase. It serves as a reference for engineers onboarding to the repository.

## Core Concepts & Architectures

### LoRA (Low-Rank Adaptation)
A training technique that freezes the weights of the base model and injects trainable rank decomposition matrices into each layer of the Transformer architecture. In `kohya_ss`, LoRA is the primary training method supported across multiple tabs [kohya_gui/lora_gui.py:12-54]().

### LyCORIS
**L**o**y**er-**C**onstrained **O**ptimized **R**ank-**I**ncremental **S**liding. A library of algorithms (including LoHa and LoKr) that extend the LoRA concept to more complex weight manipulations.
*   **LoHa (Hadamard Product LoRA):** Uses Hadamard products for weight updates, potentially offering higher capacity than standard LoRA.
*   **LoKr (Kronecker Product LoRA):** Uses Kronecker products to approximate weight updates, significantly reducing parameter count [kohya_gui/lora_gui.py:92-99]().

### DreamBooth
A fine-tuning method used to teach a model a specific subject or style using a small set of images (3-5). It often utilizes "Prior Preservation" by training on regularization images to prevent language drift [kohya_gui/dreambooth_gui.py:127-131]().

### Textual Inversion (TI)
A method to find a specific pseudo-word (embedding) in the model's token space that represents a new concept. Unlike LoRA, it does not modify the U-Net or Text Encoder weights, only the embedding table [kohya_gui/textual_inversion_gui.py:140-145]().

### LLLite (ControlNet-LLLite)
A lightweight implementation of ControlNet designed for SDXL, allowing for spatial conditioning (like Canny edges or Depth maps) with significantly fewer parameters than a full ControlNet [README.md:14-19]().

---

## Technical Infrastructure

### FIELD_REGISTRY
A pattern used in the GUI modules (e.g., `lora_gui.py`, `dreambooth_gui.py`) to track the mapping between Gradio component instances and their internal parameter names. This registry is essential for the "Save/Load Configuration" logic and for bridging the GUI state to the CLI arguments [kohya_gui/lora_gui.py:74-78]().

### TOML/JSON Config Duality
*   **JSON:** Used by the GUI to save the state of all UI components (sliders, checkboxes, paths) for easy reloading in the browser [kohya_gui/lora_gui.py:2-6]().
*   **TOML:** The format required by the underlying `sd-scripts` backend. The GUI translates UI states into a TOML file which is then passed to the training script via the `--dataset_config` or `--config_file` arguments [kohya_gui/common_gui.py:31-34]().

### Headless Mode
A execution state (triggered by `--headless`) where the GUI process skips native OS dialogs (like `easygui` or `tkinter` file pickers) that would otherwise hang the process in SSH or remote environments [kohya_gui/common_gui.py:122-143]().

### Logic Flow: GUI to CLI Execution
The following diagram illustrates how user input in the Gradio interface is transformed into a background process.

**Data Flow: Configuration to Execution**
```mermaid
graph TD
    subgraph "Gradio UI (Natural Language Space)"
        A["User Input (Batch Size, LR, etc.)"] --> B["FIELD_REGISTRY"]
    end

    subgraph "Backend Logic (Code Entity Space)"
        B --> C["SaveConfigFile (common_gui.py)"]
        C --> D["TOML Configuration File"]
        D --> E["CommandExecutor (class_command_executor.py)"]
    end

    subgraph "Execution"
        E --> F["accelerate launch (subprocess)"]
        F --> G["sd-scripts/train_network.py"]
    end
```
Sources: [kohya_gui/lora_gui.py:74-85](), [kohya_gui/common_gui.py:235-241](), [kohya_gui/class_command_executor.py:41-44]()

---

## Training Parameters

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **Bucket** | A grouping of training images by aspect ratio to allow training on non-square images without cropping. | [kohya_gui/class_basic_training.py:78-80]() |
| **Cache Latents** | Pre-calculating the VAE latent representations of images and storing them (in RAM or disk) to speed up training. | [kohya_gui/class_basic_training.py:146-153]() |
| **Noise Offset** | Adds a mean offset to the noise during training, allowing the model to generate very dark or very light images. | [kohya_gui/class_advanced_training.py:56-71]() |
| **Min-SNR Gamma** | A loss weighting strategy that improves training stability by scaling loss based on the Signal-to-Noise Ratio. | [kohya_gui/class_advanced_training.py:205-205]() |
| **v-parameterization** | A specific model distillation/sampling formulation used in SD 2.1 768px and some SDXL models. | [kohya_gui/common_gui.py:44-48]() |
| **Block Swapping** | A memory optimization for Flux.1 training that swaps model blocks between CPU and GPU to fit large models on smaller VRAM. | [kohya_gui/dreambooth_gui.py:253-255]() |

---

## Environment & Dependencies

### accelerate
A library by Hugging Face that abstracts the complexities of multi-GPU, TPU, and mixed-precision training. The GUI uses `AccelerateLaunch` to build the execution command [kohya_gui/class_accelerate_launch.py:33-36]().

### uv
A high-performance Python package installer and resolver used in the project's setup scripts as a faster alternative to `pip` [README.md:77-81]().

### bitsandbytes
A library providing 8-bit optimizers (like `AdamW8bit`) and quantization functions, critical for training large models on consumer hardware [pyproject.toml:11-11]().

### xformers
A library providing optimized attention mechanisms (Memory Efficient Attention) that significantly reduce VRAM usage during training [pyproject.toml:56-56]().

### Safetensors
A secure and fast file format for storing tensors (model weights), replacing the legacy and potentially unsafe Python `pickle` format [pyproject.toml:39-39]().

### System Architecture: Component Interaction
This diagram maps the high-level functional blocks to the specific classes and files that implement them.

**System Component Map**
```mermaid
graph LR
    subgraph "GUI Layer"
        GUI["kohya_gui.py"]
        LORA["lora_gui.py"]
        DB["dreambooth_gui.py"]
    end

    subgraph "Parameter Classes"
        BT["class_basic_training.py"]
        AT["class_advanced_training.py"]
        SM["class_source_model.py"]
    end

    subgraph "Execution Layer"
        AL["class_accelerate_launch.py"]
        CE["class_command_executor.py"]
    end

    GUI --> LORA
    GUI --> DB
    LORA --> BT
    LORA --> AT
    LORA --> SM
    BT --> AL
    AT --> AL
    AL --> CE
```
Sources: [kohya_gui/lora_gui.py:36-40](), [kohya_gui/dreambooth_gui.py:33-40](), [kohya_gui/common_gui.py:68-101]()