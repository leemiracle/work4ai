<!-- source: DeepWiki mcp.deepwiki.com · repo rsxdalv/TTS-WebUI · page 2 Getting Started · fetched 2026-12-09 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/workflows/test-pip-install.yaml](.github/workflows/test-pip-install.yaml)
- [Dockerfile](Dockerfile)
- [installer_scripts/init_mamba.bat](installer_scripts/init_mamba.bat)
- [installer_scripts/init_mamba.sh](installer_scripts/init_mamba.sh)
- [installer_scripts/js/initializeApp.js](installer_scripts/js/initializeApp.js)
- [installer_scripts/root.sh](installer_scripts/root.sh)
- [installer_scripts/versions.json](installer_scripts/versions.json)
- [notebooks/google_colab.ipynb](notebooks/google_colab.ipynb)

</details>



This document provides an overview of the available installation and setup options for TTS-WebUI. It covers system requirements, installation methods, and guides you to the appropriate detailed setup procedures.

For detailed instructions on specific installation methods, see [Automated Installation](#2.1), [Manual Installation](#2.2), or [Docker Deployment](#2.3). For information about the core architecture after installation, see [Core Architecture](#3).

## Installation Options Overview

TTS-WebUI provides multiple installation paths to accommodate different user environments and preferences:

| Installation Method | Best For | Key Features |
|-------------------|----------|--------------|
| **Automated Installation** | Most users, first-time setup | Platform detection, dependency management, GPU configuration |
| **Manual Installation** | Advanced users, custom environments | Full control over dependencies and configuration |
| **Docker Deployment** | Containerized environments, cloud deployment | Isolated environment, easy scaling |
| **Google Colab** | Quick testing, no local installation | Cloud-based, pre-configured GPU access |

## System Requirements

### Hardware Requirements

```mermaid
graph TB
    subgraph "Hardware_Options"
        A["CPU_Only"]
        B["NVIDIA_GPU"]
        C["Apple_M_Series"]
        D["AMD_GPU_ROCM"]
    end
    
    subgraph "Memory_Requirements"
        E["8GB_RAM_Minimum"]
        F["16GB_RAM_Recommended"]
        G["4GB_VRAM_GPU"]
    end
    
    subgraph "Storage_Requirements"
        H["20GB_Base_Install"]
        I["Additional_Model_Storage"]
        J["Output_Files_Space"]
    end
    
    A --> E
    B --> F
    B --> G
    C --> F
    D --> F
    
    E --> H
    F --> H
    G --> H
    
    H --> I
    I --> J
```

**GPU Support Detection Flow**

Sources: [installer_scripts/js/initializeApp.js:77-93](), [installer_scripts/js/initializeApp.js:37-75]()

### Software Dependencies

The installation system automatically manages these core dependencies:

| Component | Version | Purpose |
|-----------|---------|---------|
| `python` | 3.10.11 | Core runtime environment |
| `nodejs` | 22.9.0 | React UI build system |
| `postgresql` | 16.4 | Database for metadata storage |
| `ffmpeg` | 4.4.2 | Audio processing backend |
| `torch` | 2.6.0 | PyTorch AI framework |

Sources: [installer_scripts/js/initializeApp.js:15-16](), [installer_scripts/init_mamba.sh:161](), [installer_scripts/init_mamba.bat:117]()

## Installation Flow Architecture

```mermaid
flowchart TD
    subgraph "Entry_Points"
        A["root.ps1_Windows"]
        B["root.sh_Linux_macOS"]
        C["Dockerfile"]
        D["google_colab.ipynb"]
    end
    
    subgraph "Platform_Detection"
        E["init_mamba.bat"]
        F["init_mamba.sh"]
        G["micromamba_installation"]
    end
    
    subgraph "Environment_Setup"
        H["initializeApp.js"]
        I["ensurePythonVersion"]
        J["applyCondaConfig"]
        K["getGPUChoice"]
    end
    
    subgraph "Dependency_Installation"
        L["installDependencies"]
        M["pip_install_all"]
        N["setupReactUI"]
        O["applyDatabaseConfig"]
    end
    
    subgraph "Service_Startup"
        P["server.py"]
        Q["Gradio_WebUI_7770"]
        R["React_UI_3000"]
        S["PostgreSQL_7773"]
    end
    
    A --> E
    B --> F
    C --> G
    D --> H
    
    E --> G
    F --> G
    G --> H
    
    H --> I
    I --> J
    J --> K
    
    K --> L
    L --> M
    M --> N
    N --> O
    
    O --> P
    P --> Q
    P --> R
    P --> S
```

**Automated Installation Flow**

Sources: [installer_scripts/root.sh:9-44](), [installer_scripts/js/initializeApp.js:275-289](), [installer_scripts/js/initializeApp.js:336-351]()

## Platform-Specific Installation Scripts

### Environment Detection and Setup

```mermaid
graph LR
    subgraph "Platform_Detection"
        A["OS_Detection"]
        B["Architecture_Detection"]
        C["GPU_Detection"]
    end
    
    subgraph "Micromamba_Setup"
        D["MAMBA_ROOT_PREFIX"]
        E["INSTALL_ENV_DIR"]
        F["micromamba_binary"]
    end
    
    subgraph "Package_Installation"
        G["PACKAGES_TO_INSTALL"]
        H["Python_3.10.11"]
        I["NodeJS_22.9.0"]
        J["PostgreSQL_16.4"]
        K["UV_Package_Manager"]
    end
    
    A --> D
    B --> D
    C --> G
    
    D --> E
    E --> F
    F --> G
    
    G --> H
    G --> I
    G --> J
    G --> K
```

**Platform Environment Configuration**

The installation system detects the operating system and architecture to configure the appropriate environment:

- **Linux/macOS**: Uses `init_mamba.sh` with OS detection via `uname -s` and `uname -m`
- **Windows**: Uses `init_mamba.bat` with batch script environment setup
- **Architecture Support**: x86_64, arm64/aarch64 for Apple Silicon and ARM processors

Sources: [installer_scripts/init_mamba.sh:127-140](), [installer_scripts/init_mamba.bat:102-117]()

### GPU Configuration Process

```mermaid
flowchart TD
    subgraph "GPU_Selection_Menu"
        A["askForGPUChoice"]
        B["NVIDIA_GPU"]
        C["Apple_M_Series_Chip"]
        D["CPU"]
        E["AMD_GPU_ROCM"]
    end
    
    subgraph "PyTorch_Installation"
        F["torch_2.6.0_cu124"]
        G["torch_2.6.0_cpu"]
        H["torch_2.6.0_mps"]
        I["torch_2.6.0_rocm"]
    end
    
    subgraph "Additional_Dependencies"
        J["xformers_0.0.29.post3"]
        K["nvidia-ml-py"]
        L["CUDA_12.4_Support"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    
    B --> F
    C --> H
    D --> G
    E --> I
    
    F --> J
    F --> K
    F --> L
```

**GPU-Specific PyTorch Installation**

The `installDependencies` function in `initializeApp.js` handles GPU-specific PyTorch installation:

- **NVIDIA GPU**: Installs PyTorch with CUDA 12.4 support and xformers acceleration
- **Apple M Series**: Installs PyTorch with Metal Performance Shaders (MPS) backend
- **CPU**: Installs CPU-only PyTorch build
- **AMD GPU (ROCM)**: Experimental ROCm support for Linux systems

Sources: [installer_scripts/js/initializeApp.js:37-75](), [installer_scripts/js/initializeApp.js:225-236]()

## Extension Installation Process

The installation system automatically installs core AI model extensions:

| Extension | Repository | Purpose |
|-----------|------------|---------|
| `extension_bark_voice_clone` | `rsxdalv/extension_bark_voice_clone@main` | Bark TTS model |
| `extension_rvc` | `rsxdalv/extension_rvc@main` | Real-time Voice Conversion |
| `extension_audiocraft` | `rsxdalv/extension_audiocraft@main` | Music generation models |
| `extension_styletts2` | `rsxdalv/extension_styletts2@main` | StyleTTS2 synthesis |
| `extension_vall_e_x` | `rsxdalv/extension_vall_e_x@main` | VALL-E voice cloning |
| `extension_maha_tts` | `rsxdalv/extension_maha_tts@main` | Multi-language TTS |
| `extension_stable_audio` | `rsxdalv/extension_stable_audio@main` | Stable Audio generation |

The `pip_install_all` function manages extension installation with fallback mechanisms and version tracking via `versions.json`.

Sources: [installer_scripts/js/initializeApp.js:197-207](), [installer_scripts/js/initializeApp.js:260-269](), [installer_scripts/versions.json:1-6]()

## Quick Start Commands

### Automated Installation
```bash
# Linux/macOS
./root.sh

# Windows
./root.ps1
```

### Docker Deployment
```bash
docker run -p 7770:7770 -p 3000:3000 -p 7773:7773 ghcr.io/rsxdalv/tts-webui:main
```

### Google Colab
Open the notebook at `notebooks/google_colab.ipynb` and run the installation cells.

Sources: [installer_scripts/root.sh:1-48](), [Dockerfile:1-58](), [notebooks/google_colab.ipynb:15-41]()

## Post-Installation Verification

After successful installation, the system will start three services:

- **Gradio Web Interface**: `http://localhost:7770`
- **React UI**: `http://localhost:3000`  
- **PostgreSQL Database**: `localhost:7773`

The `server.py` application coordinates these services and provides the main entry point for the TTS-WebUI system.

Sources: [installer_scripts/js/initializeApp.js:336-351](), [Dockerfile:54-57]()

## Next Steps

Once installation is complete:

1. **For basic usage**: Access the Gradio interface at `localhost:7770` (see [Gradio Web Interface](#4.1))
2. **For advanced features**: Use the React UI at `localhost:3000` (see [React UI](#4.2))
3. **For development**: Review the extension system (see [Extension System](#3.2))
4. **For model management**: Understand data organization (see [Data Management](#6))

Choose your preferred installation method from the detailed guides: [Automated Installation](#2.1), [Manual Installation](#2.2), or [Docker Deployment](#2.3).

---

