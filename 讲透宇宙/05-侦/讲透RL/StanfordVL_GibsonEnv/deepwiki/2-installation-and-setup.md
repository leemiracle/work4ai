<!-- source: DeepWiki mcp.deepwiki.com · repo StanfordVL/GibsonEnv · page 2 Installation and Setup · fetched 2026-11-13 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [build.sh](build.sh)
- [examples/demo/play_husky_parallel.py](examples/demo/play_husky_parallel.py)
- [examples/ros/gibson-ros/goggle.py](examples/ros/gibson-ros/goggle.py)
- [gibson/.gitignore](gibson/.gitignore)
- [gibson/core/channels/.gitignore](gibson/core/channels/.gitignore)
- [gibson/data/.gitignore](gibson/data/.gitignore)
- [misc/CHANGELOG.md](misc/CHANGELOG.md)
- [misc/agents.gif](misc/agents.gif)
- [setup.py](setup.py)

</details>



This document covers the installation process for GibsonEnv, including system requirements, dependency management, and configuration. GibsonEnv supports two primary installation methods: Docker-based deployment (recommended) and building from source. For information about environment configuration after installation, see [Environment Configuration](#5.2). For details about the core architecture components, see [Core Architecture](#3).

## Installation Methods Overview

GibsonEnv provides two installation pathways designed for different deployment scenarios and user requirements:

```mermaid
flowchart TD
    Start["Installation Decision"] --> Docker{"Use Docker?"}
    Docker -->|Yes| DockerPath["Docker Installation"]
    Docker -->|No| SourcePath["Source Installation"]
    
    DockerPath --> DockerPull["Pull Pre-built Image"]
    DockerPath --> DockerBuild["Build Custom Image"]
    
    SourcePath --> SysReq["Check System Requirements"]
    SysReq --> InstallDeps["Install Dependencies"]
    InstallDeps --> BuildLocal["Run build_local"]
    BuildLocal --> PipInstall["pip install -e ."]
    
    DockerPull --> DataMount["Mount Dataset"]
    DockerBuild --> DataMount
    PipInstall --> DataDownload["Download Assets"]
    DataMount --> Verify["Verify Installation"]
    DataDownload --> Verify
    
    Verify --> Complete["Installation Complete"]
```

**Docker Installation Decision Matrix:**

| Scenario | Docker | Source Build | Reason |
|----------|--------|--------------|---------|
| Production deployment | ✓ | | Containerized, reproducible |
| Development/customization | | ✓ | Direct access to build system |
| CI/CD pipelines | ✓ | | Consistent environment |
| Research/experimentation | ✓ | | Quick setup, isolated |

Sources: [README.md:57-59](), [README.md:82-127](), [README.md:126-169]()

## System Requirements

### Hardware Requirements

| Component | Docker Installation | Source Installation |
|-----------|-------------------|-------------------|
| Operating System | Ubuntu 16.04 | Ubuntu >= 14.04 |
| GPU | Nvidia GPU with VRAM > 6.0GB | Nvidia GPU with VRAM > 6.0GB |
| Nvidia Driver | >= 384 | >= 375 |
| CUDA | >= 9.0 | >= 8.0 |
| CuDNN | >= v7 | >= v5 |

### Software Dependencies

The build system requires multiple dependency categories:

```mermaid
graph TD
    subgraph "System Dependencies"
        SysDeps["System Packages"]
        SysDeps --> OpenGL["OpenGL Libraries"]
        SysDeps --> Build["Build Tools"]
        SysDeps --> Comms["Communication Libraries"]
    end
    
    subgraph "Python Dependencies"
        PyDeps["Python Packages"]
        PyDeps --> ML["Machine Learning"]
        PyDeps --> Sim["Simulation"]
        PyDeps --> Utils["Utilities"]
    end
    
    subgraph "Build Components"
        BuildComp["Build System"]
        BuildComp --> CUDA["CUDA Components"]
        BuildComp --> CPP["C++ Libraries"]
        BuildComp --> Render["Rendering Pipeline"]
    end
    
    OpenGL --> "libglew-dev, libglm-dev, libglu1-mesa-dev"
    Build --> "cmake, golang, build-essential"
    Comms --> "libzmq3-dev, libopenmpi-dev"
    
    ML --> "torch, torchvision, tensorflow"
    Sim --> "pybullet==1.9.4, gym==0.9.4"
    Utils --> "numpy, opencv-python, pyzmq"
    
    CUDA --> "CUDA Toolkit, nvidia-cuda-toolkit"
    CPP --> "glfw-3.1.2, assimp"
    Render --> "depth_render executable"
```

Sources: [README.md:63-76](), [setup.py:23-42](), [build.sh:75-86]()

## Docker Installation

### Method 1: Pre-built Image (Recommended)

The quickest installation path uses the pre-built Docker image:

```bash
# Download dataset separately
wget https://storage.googleapis.com/gibson_scenes/dataset.tar.gz

# Pull pre-built image
docker pull xf1280/gibson:0.3.1

# Enable X11 forwarding
xhost +local:root

# Run container with dataset mount
docker run --runtime=nvidia -ti --rm -e DISPLAY \
  -v /tmp/.X11-unix:/tmp/.X11-unix \
  -v <host_path_to_dataset>:/root/mount/gibson/gibson/assets/dataset \
  xf1280/gibson:0.3.1
```

### Method 2: Build Custom Image

For customization or development, build from the provided `Dockerfile`:

```bash
git clone https://github.com/StanfordVL/GibsonEnv.git
cd GibsonEnv
./download.sh  # Downloads and extracts assets
docker build . -t gibson
```

The `Dockerfile` build process follows this sequence:

```mermaid
sequenceDiagram
    participant User
    participant Docker
    participant BuildScript as "build.sh"
    participant Assets as "Asset Download"
    
    User->>Docker: docker build . -t gibson
    Docker->>Docker: Install CUDA base (nvidia/cudagl:9.0)
    Docker->>Docker: Install miniconda
    Docker->>Docker: Install Python packages
    Docker->>Docker: Install system dependencies
    Docker->>Docker: ADD source code
    Docker->>BuildScript: bash build.sh build_local
    BuildScript->>BuildScript: Build GLFW libraries
    BuildScript->>BuildScript: Build CUDA renderer
    Docker->>Docker: pip install -e .
    Docker->>User: Image ready
```

### Headless Server Deployment

For deployment on servers without displays, GibsonEnv supports X11VNC:

1. Install `nvidia-docker2` and `x11vnc`
2. Run X server and `x11vnc` on DISPLAY :0
3. Launch container with X11 socket mount
4. Access via `hostname:5900`

Sources: [README.md:82-127](), [Dockerfile:1-76](), [README.md:112-125]()

## Source Installation

### Dependency Installation

The source build requires manual dependency management:

```bash
# System packages (as root or with sudo)
apt-get update
apt-get install libglew-dev libglm-dev libassimp-dev xorg-dev libglu1-mesa-dev \
  libboost-dev mesa-common-dev freeglut3-dev libopenmpi-dev cmake golang \
  libjpeg-turbo8-dev wmctrl xdotool libzmq3-dev zlib1g-dev
```

### Python Environment Setup

Recommended Python 3.5 environment with conda:

```bash
conda create -n py35 python=3.5 anaconda
source activate py35
conda install -c conda-forge opencv
pip install http://download.pytorch.org/whl/cu90/torch-0.3.1-cp35-cp35m-linux_x86_64.whl
pip install torchvision==0.2.0
pip install tensorflow==1.3
```

### Build Process

The build system consists of multiple components managed by `build.sh`:

```mermaid
graph LR
    subgraph "build.sh Functions"
        BuildLocal["build_local()"]
        Install["install()"]
        VerifyCuda["verify_cuda()"]
        VerifyConda["verify_conda()"]
    end
    
    subgraph "Build Targets"
        GLFW["GLFW Library"]
        CudaRender["CUDA Renderer"]
        PythonPkg["Python Package"]
    end
    
    subgraph "External Dependencies"
        GLFWSrc["glfw-3.1.2.zip"]
        CudaSamples["CUDA Samples"]
        Baselines["OpenAI Baselines"]
    end
    
    BuildLocal --> GLFW
    BuildLocal --> CudaRender
    Install --> BuildLocal
    Install --> Baselines
    
    GLFW --> GLFWSrc
    CudaRender --> "gibson/core/render/build_cuda.sh"
    VerifyCuda --> CudaSamples
```

Execute the build sequence:

```bash
git clone https://github.com/StanfordVL/GibsonEnv.git
cd GibsonEnv
./download.sh                    # Download assets
./build.sh build_local          # Build C++/CUDA components  
pip install -e .               # Install Python package
```

### Build System Components

The `build_local()` function in `build.sh` performs these operations:

1. **GLFW Library Build**: Downloads and compiles GLFW 3.1.2 for window management
2. **CUDA Renderer Build**: Compiles the depth rendering pipeline using `build_cuda.sh`
3. **CMake Configuration**: Sets up build environment with debug configuration

Key build paths:
- GLFW source: `gibson/core/channels/external/glfw-3.1.2/`
- Build directory: `gibson/core/channels/build/`
- CUDA renderer: `gibson/core/render/`

Sources: [README.md:126-169](), [build.sh:92-110](), [setup.py:17-47]()

## Asset and Dataset Management

### Core Assets Download

The `download.sh` script retrieves essential assets:

```bash
# Core assets (~2GB)
wget https://storage.googleapis.com/gibson_scenes/assets_core_v2.tar.gz
tar -zxf assets_core_v2.tar.gz -C gibson/
```

### Dataset Structure

```mermaid
graph TD
    Assets["gibson/assets/"] --> Dataset["dataset/"]
    Assets --> Models["models/"]
    Assets --> Fillers["unfiller_*.pth"]
    
    Dataset --> Spaces["572 spaces"]
    Dataset --> Floors["1440 floors"]
    Models --> Robots["Robot URDF files"]
    Models --> Objects["Scene objects"]
    Fillers --> Neural["Neural completion networks"]
    
    Spaces --> "space1-space8 (included)"
    Spaces --> "Additional spaces (downloadable)"
```

### Extended Datasets

Additional datasets can be integrated:
- **Stanford 2D-3D-Semantics**: Semantic annotations
- **Matterport 3D**: High-quality scanned environments

Sources: [README.md:77-80](), [gibson/data/README.md](), [README.md:31-33]()

## Installation Verification

### Basic Verification

Test the installation with demo scripts:

```bash
# Non-visual navigation test
python examples/demo/play_husky_nonviz.py

# Visual navigation with camera output  
python examples/demo/play_husky_camera.py

# Training verification
python examples/train/train_husky_navigate_ppo2.py
```

### CUDA Verification

The build system includes CUDA verification through `verify_cuda()`:

```bash
./build.sh verify_cuda  # Runs NVIDIA CUDA samples
nvidia-smi              # Check GPU availability
```

### Component Verification Matrix

| Component | Verification Method | Expected Output |
|-----------|-------------------|----------------|
| CUDA | `nvidia-smi` | GPU listing with driver version |
| Python Environment | `import gibson` | No import errors |
| Rendering | Demo scripts | Visual output windows |
| Physics | Navigation demos | Robot movement |
| Dataset | Scene loading | No file errors |

Sources: [README.md:172-208](), [build.sh:3-28](), [examples/demo/play_husky_parallel.py:1-25]()

## Uninstallation

### Docker Cleanup

```bash
# Remove Gibson Docker images
docker images -a | grep "gibson" | awk '{print $3}' | xargs docker rmi
```

### Source Installation Cleanup

```bash
# Remove Python package
pip uninstall gibson

# Clean build artifacts (optional)
rm -rf gibson/core/channels/build/
rm -rf gibson/assets/
```

Sources: [README.md:165-169]()

---

