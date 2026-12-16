<!-- source: DeepWiki mcp.deepwiki.com · repo deepfakes/faceswap · page 2 Installation and Setup · fetched 2026-11-19 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE.md](.github/ISSUE_TEMPLATE.md)
- [.install/linux/faceswap_setup_x64.sh](.install/linux/faceswap_setup_x64.sh)
- [.install/macos/app.zip](.install/macos/app.zip)
- [.install/macos/faceswap_setup_macos.sh](.install/macos/faceswap_setup_macos.sh)
- [.install/windows/install.nsi](.install/windows/install.nsi)
- [Dockerfile.cpu](Dockerfile.cpu)
- [Dockerfile.gpu](Dockerfile.gpu)
- [INSTALL.md](INSTALL.md)
- [README.md](README.md)
- [USAGE.md](USAGE.md)
- [config/.keep](config/.keep)
- [docs/full/lib/gpu_stats.rst](docs/full/lib/gpu_stats.rst)
- [docs/full/tests/tools.alignments.rst](docs/full/tests/tools.alignments.rst)
- [docs/sphinx_requirements.txt](docs/sphinx_requirements.txt)
- [lib/align/updater.py](lib/align/updater.py)
- [lib/gpu_stats/rocm.py](lib/gpu_stats/rocm.py)
- [lib/training/preview_cv.py](lib/training/preview_cv.py)
- [requirements/_requirements_base.txt](requirements/_requirements_base.txt)
- [requirements/requirements_apple_silicon.txt](requirements/requirements_apple_silicon.txt)
- [requirements/requirements_cpu.txt](requirements/requirements_cpu.txt)
- [requirements/requirements_directml.txt](requirements/requirements_directml.txt)
- [requirements/requirements_nvidia.txt](requirements/requirements_nvidia.txt)
- [requirements/requirements_rocm.txt](requirements/requirements_rocm.txt)
- [setup.py](setup.py)

</details>



This document covers the installation process and initial setup for Faceswap across different operating systems, hardware configurations, and backend options. It provides instructions for various installation methods and helps you choose the appropriate configuration for your system.

For information about running Faceswap after installation, see [Core Workflows](#3).

## System Requirements

Faceswap is a computationally intensive application that uses deep learning to perform face swapping. The requirements vary based on your intended use.

### Hardware Requirements

```mermaid
graph TD
    subgraph "Hardware Requirements"
        CPU["CPU"]
        GPU["GPU"]
        RAM["RAM (8GB+ recommended)"]
    end
    
    subgraph "GPU Options"
        NVIDIA["NVIDIA GPU"]
        AMD["AMD GPU"]
        APPLE["Apple Silicon"]
    end
    
    GPU --- NVIDIA
    GPU --- AMD
    GPU --- APPLE
    
    NVIDIA --> CUDA["CUDA Compute Capability 3.5+<br>(GTX 7xx+ series)"]
    AMD --> AMDWindows["Windows: DirectX 12"]
    AMD --> AMDLinux["Linux: ROCm"]
    APPLE --> M["M-series chips (M1/M2/M3)"]
```

- **CPU**: Any modern multicore CPU will work, but training will be very slow without a GPU
- **GPU**: One of the following options:
  - **NVIDIA GPU**: Cards with CUDA Compute Capability 3.5 or higher (GTX 7xx series or newer)
  - **AMD GPU**: 
    - Windows: DirectX 12 compatible cards
    - Linux: ROCm compatible cards
  - **Apple Silicon**: M-series chips (M1, M2, M3)
- **RAM**: Minimum 8GB, 16GB+ recommended for larger models or higher resolution

### Operating System Requirements

- **Windows 10/11**: Full support for NVIDIA and AMD GPUs
- **Linux**: Ubuntu/Debian or CentOS based distributions, supporting NVIDIA and AMD GPUs
- **macOS**: 
  - Apple Silicon Macs: Native GPU acceleration
  - Intel-based Macs: Limited support

Sources: [INSTALL.md:47-81](). [README.md:78-83]()

## Installation Methods

Faceswap offers multiple installation methods to accommodate different user needs and technical expertise.

```mermaid
flowchart TD
    subgraph "Installation Methods"
        direction TB
        A["Choose Installation Method"]
        A --> B["Automated Installer"]
        A --> C["Manual Installation"]
        A --> D["Docker Installation"]
        
        B --> B1["Windows Installer<br>.exe file"]
        B --> B2["Linux Installer<br>.sh script"]
        B --> B3["macOS Installer<br>.sh script"]
        
        C --> C1["Prerequisites:<br>- Python 3.10<br>- Conda<br>- Git"]
        C1 --> C2["Clone Repository"]
        C2 --> C3["Run setup.py"]
        
        D --> D1["CPU Docker"]
        D --> D2["NVIDIA Docker"]
    end
```

### Automated Installers

The easiest way to install Faceswap is by using the automated installers provided for each platform.

1. **Download the installer** from the [official releases page](https://github.com/deepfakes/faceswap/releases)
2. **Run the installer** for your platform:
   - **Windows**: Execute the `.exe` file
   - **Linux**: Run the `.sh` script
   - **macOS**: Run the `.sh` script

The installer will handle all dependencies, create a conda environment, and set up Faceswap with your chosen GPU backend.

Sources: [INSTALL.md:86-91](). [.install/windows/install.nsi:1-468](). [.install/linux/faceswap_setup_x64.sh:1-454](). [.install/macos/faceswap_setup_macos.sh:1-458]()

### Manual Installation

If you prefer more control or encounter issues with the automated installer, you can manually install Faceswap.

#### Prerequisites

- **Python 3.10** (64-bit)
- **Anaconda/Miniconda** (recommended for environment management)
- **Git** (for downloading the source code)

#### Installation Steps

1. **Clone the repository**:
   ```bash
   git clone --depth 1 https://github.com/deepfakes/faceswap.git
   cd faceswap
   ```

2. **Create and activate a conda environment**:
   ```bash
   conda create -n faceswap python=3.10
   conda activate faceswap
   ```

3. **Run the setup script**:
   ```bash
   python setup.py
   ```
   
   The setup script will:
   - Detect your system configuration
   - Ask which backend to install for (NVIDIA, AMD/DirectML, ROCm, Apple Silicon, or CPU)
   - Install the appropriate dependencies

Sources: [INSTALL.md:94-146](). [setup.py:79-295](). [setup.py:296-614]()

### Docker Installation

Faceswap provides Docker configurations for both CPU and NVIDIA GPU setups.

#### CPU Docker

```bash
# Build the Docker image
docker build -t faceswap-cpu https://raw.githubusercontent.com/deepfakes/faceswap/master/Dockerfile.cpu

# Run the container
docker run --rm -it faceswap-cpu
```

#### NVIDIA Docker

```bash
# Install Nvidia Container Toolkit
# See: https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/install-guide.html

# Build the Docker image
docker build -t faceswap-gpu https://raw.githubusercontent.com/deepfakes/faceswap/master/Dockerfile.gpu

# Run the container
docker run --runtime=nvidia --rm -it faceswap-gpu
```

Sources: [INSTALL.md:260-337](). [Dockerfile.cpu:1-19](). [Dockerfile.gpu:1-18]()

## Backend Configuration

Faceswap supports multiple backends to accommodate different hardware configurations. The setup script will detect your hardware and recommend an appropriate backend, but you can also choose manually.

```mermaid
flowchart TD
    subgraph "Backend Configuration"
        direction TB
        START["Select Backend"]
        
        START --> NVIDIA["NVIDIA (CUDA/cuDNN)"]
        START --> AMD["AMD GPU"]
        START --> APPLE["Apple Silicon"]
        START --> CPU["CPU-only"]
        
        NVIDIA --> CUDACUDNN["Requirements:<br>- CUDA 11.2<br>- cuDNN 8.1<br>- nvidia-ml-py<br>- tensorflow 2.10"]
        
        AMD --> AMDD["DirectML (Windows)"]
        AMD --> AMDR["ROCm (Linux)"]
        
        AMDD --> DMLREQ["Requirements:<br>- DirectX 12<br>- tensorflow-cpu<br>- tensorflow-directml-plugin"]
        
        AMDR --> ROCMREQ["Requirements:<br>- ROCm 5.2-5.4<br>- tensorflow-rocm"]
        
        APPLE --> APPLEREQ["Requirements:<br>- macOS 12.0+<br>- tensorflow-macos<br>- tensorflow-metal"]
        
        CPU --> CPUREQ["Requirements:<br>- tensorflow-cpu"]
    end
```

### NVIDIA GPU Backend

The NVIDIA backend uses CUDA and cuDNN to accelerate Faceswap on NVIDIA GPUs.

- **Requirements**:
  - CUDA 11.2
  - cuDNN 8.1
  - Tensorflow 2.10

During installation, the setup script will:
1. Check for existing CUDA/cuDNN installations
2. Verify compatibility with Tensorflow
3. Install the appropriate Tensorflow version for your CUDA setup

Sources: [setup.py:460-533](). [requirements/requirements_nvidia.txt:1-6]()

### AMD GPU Backend

AMD GPUs can be used through two different backends:

#### DirectML (Windows)

- **Requirements**:
  - Windows 10 or later
  - DirectX 12 compatible AMD GPU
  - tensorflow-directml-plugin

#### ROCm (Linux)

- **Requirements**:
  - Linux (Ubuntu or similar)
  - ROCm compatible AMD GPU
  - ROCm version 5.2-5.4
  - tensorflow-rocm

Sources: [setup.py:560-568](). [requirements/requirements_directml.txt:1-5](). [requirements/requirements_rocm.txt:1-3](). [lib/gpu_stats/rocm.py:1-161]()

### Apple Silicon Backend

For Macs with M-series chips (M1, M2, M3):

- **Requirements**:
  - macOS 12.0+
  - XQuartz (for GUI)
  - tensorflow-macos
  - tensorflow-metal

Sources: [INSTALL.md:166-214](). [requirements/requirements_apple_silicon.txt:1-8]()

### CPU-only Backend

For systems without compatible GPUs or for testing purposes:

- **Requirements**:
  - tensorflow-cpu

Note that training on CPU will be significantly slower than using a GPU.

Sources: [requirements/requirements_cpu.txt:1-3]()

## Environment Variables and Configuration Files

Faceswap uses several configuration mechanisms to manage its settings:

1. **Environment Variables**:
   - For Linux systems using NVIDIA GPUs with CUDA, the script sets `LD_LIBRARY_PATH` to ensure the correct CUDA libraries are found

2. **Configuration Files**:
   - `.faceswap` file in the config directory stores the backend configuration

Sources: [setup.py:232-293]()

## Post-Installation

### Creating Desktop Shortcuts

The installation scripts can create desktop shortcuts for easy access to Faceswap:

- **Windows**: Creates a `.bat` file on the desktop
- **Linux**: Creates a `.desktop` file
- **macOS**: Creates an application launcher

### Updating Faceswap

To update Faceswap to the latest version:

1. **Using the GUI**:
   - Go to Help → Check for Updates
   - If updates are available, go to Help → Update Faceswap
   - Restart Faceswap to complete the update

2. **Using the command line**:
   - Activate your conda environment
   - Navigate to the Faceswap directory
   - Run `git pull --all`
   - Update dependencies with `python update_deps.py`

Sources: [INSTALL.md:147-165]()

## Troubleshooting Common Issues

### CUDA/cuDNN Issues

If you encounter CUDA or cuDNN errors with NVIDIA GPUs:

1. Verify your CUDA and cuDNN versions are compatible with Tensorflow 2.10
2. Check that your GPU has CUDA Compute Capability 3.5 or higher
3. Ensure your graphics drivers are up to date

### Environment Setup Issues

If you encounter environment setup problems:

1. Make sure you're using Python 3.10 (64-bit)
2. Verify that Conda is properly installed and the environment is activated
3. Try removing the environment and recreating it: `conda env remove -n faceswap`

### Backend Selection Issues

If the wrong backend is selected or you want to change backends:

1. Edit the `.faceswap` configuration file in the config directory
2. Or reinstall with the setup script and select a different backend

Sources: [.github/ISSUE_TEMPLATE.md:1-25]()

## Installing Required Packages

Faceswap uses several key packages across all backends:

| Package | Purpose | Version |
|---------|---------|---------|
| numpy | Numerical computations | >=1.26.0,<2.0.0 |
| opencv-python | Image processing | >=4.9.0.0 |
| tensorflow | Deep learning | >=2.10.0,<2.11.0 |
| pillow | Image manipulation | >=9.4.0,<10.0.0 |
| scikit-learn | Machine learning utilities | >=1.3.0 |
| tqdm | Progress bars | >=4.65 |
| matplotlib | Plotting | >=3.8.0 |
| imageio-ffmpeg | Video processing | >=0.4.9 |

Backend-specific packages are installed based on your selection during setup.

Sources: [requirements/_requirements_base.txt:1-14](). [docs/sphinx_requirements.txt:1-22]()

## Conclusion

This document covered the installation and setup process for Faceswap across different operating systems and hardware configurations. For information on how to use Faceswap after installation, see the [Core Workflows](#3) guide which covers the extract, train, and convert processes.

If you encounter any issues not covered in this guide, please refer to the [Faceswap Forum](https://faceswap.dev/forum) or the [Discord server](https://discord.gg/FC54sYg) for additional help and support.

---

