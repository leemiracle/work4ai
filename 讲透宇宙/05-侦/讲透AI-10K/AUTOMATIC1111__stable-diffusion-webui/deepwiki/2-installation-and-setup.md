<!-- source: DeepWiki mcp.deepwiki.com · repo AUTOMATIC1111/stable-diffusion-webui · page 2 Installation and Setup · fetched 2026-11-19 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [environment-wsl2.yaml](environment-wsl2.yaml)
- [extensions-builtin/LDSR/vqvae_quantize.py](extensions-builtin/LDSR/vqvae_quantize.py)
- [launch.py](launch.py)
- [modules/cmd_args.py](modules/cmd_args.py)
- [requirements.txt](requirements.txt)
- [requirements_versions.txt](requirements_versions.txt)
- [webui-macos-env.sh](webui-macos-env.sh)
- [webui-user.bat](webui-user.bat)
- [webui-user.sh](webui-user.sh)
- [webui.bat](webui.bat)
- [webui.py](webui.py)
- [webui.sh](webui.sh)

</details>



This document provides detailed instructions for installing and configuring the Stable Diffusion Web UI on various operating systems and hardware configurations. It covers prerequisites, installation methods, and essential configuration options to get the interface up and running correctly.

For information about system requirements, see [System Requirements](#1.2).

## Quick Installation Guide

The Stable Diffusion Web UI offers installation methods for all major platforms. Choose the appropriate method for your system.

### Windows

```mermaid
flowchart TD
    A[Install Requirements] --> B[Download Repository]
    B --> C[Run Launcher Script]
    
    subgraph Requirements
    A1[Python 3.10.6] --> A
    A2[Git] --> A
    end
    
    subgraph Installation Methods
    C1[Automatic: Run webui-user.bat] --> C
    C2[Release Package: Download zip] --> C
    end
    
    C --> D[Web UI Opens in Browser]
```

1. **Prerequisites:**
   - Install [Python 3.10.6](https://www.python.org/downloads/release/python-3106/) (check "Add Python to PATH")
   - Install [Git](https://git-scm.com/download/win)

2. **Automatic Installation:**
   - Clone the repository: `git clone https://github.com/AUTOMATIC1111/stable-diffusion-webui.git`
   - Run `webui-user.bat` as a normal (non-administrator) user

3. **Using the Release Package:**
   - Download `sd.webui.zip` from the [releases page](https://github.com/AUTOMATIC1111/stable-diffusion-webui/releases/tag/v1.0.0-pre)
   - Extract the contents
   - Run `update.bat` to update to the latest version
   - Run `run.bat` to start the web UI

Sources: [README.md:107-118](), [webui.bat:1-99]()

### Linux

```mermaid
flowchart TD
    A[Install Dependencies] --> B[Download Repository]
    B --> C[Run Launcher Script]
    
    subgraph Dependencies
    A1[Python 3.10+] --> A
    A2[Git] --> A
    A3[System Libraries] --> A
    end
    
    C --> D[Web UI Opens in Browser]
```

1. **Install Dependencies:**
   ```bash
   # Debian-based:
   sudo apt install wget git python3 python3-venv libgl1 libglib2.0-0
   # Red Hat-based:
   sudo dnf install wget git python3 gperftools-libs libglvnd-glx
   # openSUSE-based:
   sudo zypper install wget git python3 libtcmalloc4 libglvnd
   # Arch-based:
   sudo pacman -S wget git python3
   ```

2. **Getting the Web UI:**
   - Option 1: Download the script and run it:
     ```bash
     wget -q https://raw.githubusercontent.com/AUTOMATIC1111/stable-diffusion-webui/master/webui.sh
     bash webui.sh
     ```
   - Option 2: Clone the repository:
     ```bash
     git clone https://github.com/AUTOMATIC1111/stable-diffusion-webui
     cd stable-diffusion-webui
     bash webui.sh
     ```

Sources: [README.md:119-158](), [webui.sh:1-305]()

### macOS (including Apple Silicon)

1. **Run the Installation Script:**
   - Clone the repository: `git clone https://github.com/AUTOMATIC1111/stable-diffusion-webui.git`
   - Run `bash webui.sh`
   - The script automatically detects Apple Silicon and configures suitable PyTorch versions

2. **Default Configuration:** 
   - The script automatically sets necessary optimizations for macOS, including:
     - `--skip-torch-cuda-test`
     - `--upcast-sampling`
     - `--no-half-vae`
     - `--use-cpu interrogate`
   - Sets the proper PyTorch version based on Intel/ARM architecture

Sources: [README.md:159-161](), [webui-macos-env.sh:1-18]()

## System Architecture and Startup Sequence

### Initialization and Launch Process

```mermaid
sequenceDiagram
    participant User
    participant Script as webui-user.bat/sh
    participant Launch as launch.py
    participant WebUI as webui.py
    participant Initialize as initialize.py
    participant Environment as prepare_environment()
    participant Models as sd_models.py
    
    User->>Script: Run startup script
    Script->>Launch: Execute launch.py
    Launch->>Environment: prepare_environment()
    Note over Environment: Install dependencies<br>Set up Python environment<br>Check for updates
    Environment-->>Launch: Environment ready
    Launch->>WebUI: start()
    WebUI->>Initialize: initialize()
    Initialize->>Models: list_models()
    Initialize->>Models: select_checkpoint()
    WebUI->>WebUI: Create UI/API
    WebUI-->>User: Open browser with UI
```

The startup sequence involves:

1. The user executes a platform-specific launcher script (`webui-user.bat` or `webui.sh`)
2. The launcher prepares the Python environment and executes `launch.py`
3. `launch.py` calls `prepare_environment()` to set up dependencies
4. `webui.py` initializes the application, loads models, and creates the UI or API

Sources: [launch.py:1-48](), [webui.py:1-162]()

## Configuration Options

### Launch Arguments

The Web UI supports numerous command-line arguments to customize its behavior. You can specify these in the `webui-user.bat` (Windows) or `webui-user.sh` (Linux/macOS) files.

#### Common Launch Arguments

| Argument | Description |
|----------|-------------|
| `--xformers` | Enable xformers for cross attention layers (improves performance) |
| `--medvram` | Optimize for medium VRAM usage |
| `--lowvram` | Optimize for low VRAM usage |
| `--precision [full/half/autocast]` | Set model precision |
| `--no-half` | Don't use half precision |
| `--port [number]` | Specify custom port (default: 7860) |
| `--share` | Create a public URL using Gradio |
| `--listen` | Make the server listen on network connections |
| `--api` | Enable the API |
| `--theme [light/dark]` | Set UI theme |

Example of setting arguments in `webui-user.sh`:
```bash
export COMMANDLINE_ARGS="--medvram --xformers --theme dark"
```

For a complete list of available arguments, see [Launch Options](#2.1).

Sources: [cmd_args.py:1-129](), [webui-user.sh:1-49](), [webui-user.bat:1-9]()

### Environment Variables

You can customize the Web UI behavior using environment variables in the user script files.

#### Key Environment Variables

| Variable | Description |
|----------|-------------|
| `PYTHON` | Python executable to use |
| `GIT` | Git executable to use |
| `VENV_DIR` | Directory for Python virtual environment |
| `TORCH_COMMAND` | Custom PyTorch installation command |
| `COMMANDLINE_ARGS` | Arguments passed to the Web UI |
| `REQS_FILE` | Requirements file to use (`requirements.txt` or `requirements_versions.txt`) |

Sources: [webui-user.sh:1-49](), [webui.sh:14-65](), [webui-user.bat:1-9](), [webui.bat:1-99]()

## Virtual Environment Setup

The launcher scripts automatically create and manage a Python virtual environment for the Web UI to ensure correct dependencies without interfering with your system Python installation.

```mermaid
flowchart TD
    A[Check venv_dir setting] -->|venv_dir specified| B[Look for existing venv]
    A -->|venv_dir="-"| C[Skip venv creation]
    B -->|Exists| D[Activate venv]
    B -->|Not found| E[Create new venv]
    E --> F[Install/upgrade pip]
    F --> D
    D --> G[Install dependencies]
    C --> G
    G --> H[Launch application]
```

To disable the virtual environment, you can:
- In Linux/macOS: Set `venv_dir="-"` in `webui-user.sh`
- In Windows: Set `VENV_DIR="-"` in `webui-user.bat`

Sources: [webui.sh:26-236](), [webui.bat:30-53]()

## Dependencies and Requirements

The Web UI requires several Python packages to function properly. These are listed in the requirements files:

- `requirements.txt`: General package requirements without version constraints
- `requirements_versions.txt`: Exact version requirements for reproducible environments

Key dependencies include:

| Package | Purpose |
|---------|---------|
| torch | PyTorch for deep learning operations |
| transformers | Hugging Face Transformers for text processing |
| gradio | Web interface framework |
| accelerate | Hugging Face Accelerate for model optimization |
| safetensors | Safe tensor serialization format |
| numpy | Numerical computing |
| Pillow | Image processing |
| fastapi | API support |

The installation scripts automatically install the appropriate version of PyTorch based on your hardware detection.

Sources: [requirements.txt:1-34](), [requirements_versions.txt:1-36]()

## Hardware-Specific Configurations

The installation process detects your hardware and applies appropriate optimizations:

### NVIDIA GPUs
- Default configuration works well with NVIDIA GPUs
- `--xformers` option is recommended for improved performance

### AMD GPUs
- Special PyTorch versions are automatically selected based on GPU model
- ROCM-specific optimizations are applied
- For Navi 1 GPUs: `HSA_OVERRIDE_GFX_VERSION=10.3.0` is set automatically

### CPU-only systems
- Use `--use-cpu all --no-half` to run on CPU only
- Performance will be significantly slower than GPU acceleration

### Apple Silicon
- Automatically configures MPS (Metal Performance Shaders) acceleration
- Sets appropriate PyTorch versions for Intel or ARM architecture

Sources: [webui.sh:128-177](), [webui-macos-env.sh:1-18]()

## Troubleshooting Installation Issues

### Common Problems

1. **Python version issues**
   - Use Python 3.10.6 for best compatibility
   - Newer versions may not work with all torch dependencies

2. **CUDA compatibility**
   - If you see CUDA errors, try updating your GPU drivers
   - Use `--skip-torch-cuda-test` to bypass CUDA testing

3. **Memory issues**
   - If you get "out of memory" errors, try using `--medvram` or `--lowvram`
   - For extreme cases, enable `--lowram` option

4. **Package installation failures**
   - Try running with `--reinstall-torch` or `--reinstall-xformers`
   - On Windows, temporary antivirus disabling might help during installation

For more comprehensive troubleshooting, see [Troubleshooting](#10).

Sources: [cmd_args.py:1-129](), [launch.py:1-48](), [README.md:95-161]()

## What's Next?

After successful installation, the Web UI will automatically download a default Stable Diffusion model (if none are present) and open in your default browser. You can now:

1. Start generating images using the text-to-image interface
2. Install extensions to enhance functionality
3. Add additional models to your models directory

For detailed information on using the Web UI interface, refer to [Web UI Guide](#3).

---

