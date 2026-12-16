<!-- source: DeepWiki mcp.deepwiki.com · repo vietnh1009/Super-mario-bros-PPO-pytorch · page 6 Deployment and Infrastructure · fetched 2026-12-07 -->

# Deployment and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README.md](README.md)

</details>



This document covers the deployment architecture, infrastructure requirements, and containerization setup for the Super Mario Bros PPO reinforcement learning system. It provides technical guidance for deploying the training and testing environments using Docker, managing GPU resources, and handling common deployment challenges.

For step-by-step setup instructions, see [Getting Started](#2). For detailed Docker configuration, see [Docker Environment Setup](#6.1). For common issues and solutions, see [Troubleshooting Guide](#6.2).

## Infrastructure Overview

The system is designed to run in a containerized environment with GPU acceleration support. The deployment architecture centers around a Docker container that provides a consistent runtime environment across different host systems.

## Docker Container Architecture

The deployment infrastructure is built around a Docker container that encapsulates all necessary dependencies and runtime requirements.

```mermaid
graph TB
    subgraph "Host System"
        HostGPU["Host GPU (CUDA)"]
        HostFS["Host Filesystem"]
        DockerEngine["Docker Engine with NVIDIA Runtime"]
    end
    
    subgraph "Docker Container"
        BaseImage["pytorch/pytorch:1.5.1-cuda10.1-cudnn7-devel"]
        SystemDeps["System Dependencies<br/>libglib2.0-dev, libsm6, libxext6<br/>libxrender-dev, freeglut3-dev, ffmpeg"]
        PythonDeps["Python Dependencies<br/>gym-super-mario-bros==7.3.2<br/>opencv-python==4.3.0.36<br/>future==0.18.2, pyglet==1.5.7"]
        WorkDir["/Super-mario-bros-PPO-pytorch"]
    end
    
    subgraph "Runtime Execution"
        TrainPy["train.py"]
        TestPy["test.py"]
        EnvPy["src/env.py"]
        Models["trained_models/"]
        Output["output/"]
    end
    
    HostGPU --> DockerEngine
    HostFS --> DockerEngine
    DockerEngine --> BaseImage
    BaseImage --> SystemDeps
    SystemDeps --> PythonDeps
    PythonDeps --> WorkDir
    WorkDir --> TrainPy
    WorkDir --> TestPy
    WorkDir --> EnvPy
    WorkDir --> Models
    WorkDir --> Output
```

**Docker Container Deployment Architecture**

Sources: [README.md:62-78](), [Dockerfile:1-8]()

## System Requirements and Dependencies

The deployment requires specific system-level and Python dependencies managed through the Docker container.

| Component | Requirement | Purpose |
|-----------|-------------|---------|
| Base Runtime | `pytorch/pytorch:1.5.1-cuda10.1-cudnn7-devel` | PyTorch with CUDA support |
| Graphics Libraries | `libglib2.0-dev`, `libsm6`, `libxext6`, `libxrender-dev` | X11 graphics rendering |
| OpenGL Support | `freeglut3-dev` | 3D graphics acceleration |
| Video Processing | `ffmpeg` | Video encoding/decoding |
| Game Environment | `gym-super-mario-bros==7.3.2` | Super Mario Bros game interface |
| Computer Vision | `opencv-python==4.3.0.36` | Image processing |
| Utilities | `future==0.18.2`, `pyglet==1.5.7` | Python compatibility and graphics |

Sources: [Dockerfile:1-8]()

## Container Build and Runtime Process

The deployment process involves building the container image and running it with proper GPU access and volume mounting.

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Docker as "Docker Engine"
    participant Image as "Container Image"
    participant Runtime as "Running Container"
    participant HostFS as "Host Filesystem"
    participant GPU as "NVIDIA GPU"
    
    Note over Dev, GPU: Build Phase
    Dev->>Docker: "sudo docker build --network=host -t ppo ."
    Docker->>Image: Download pytorch/pytorch:1.5.1-cuda10.1-cudnn7-devel
    Docker->>Image: Install system dependencies
    Docker->>Image: Install Python packages
    Docker->>Image: Set WORKDIR /Super-mario-bros-PPO-pytorch
    
    Note over Dev, GPU: Runtime Phase
    Dev->>Docker: "docker run --runtime=nvidia -it --rm"
    Dev->>Docker: "--volume=\"$PWD\"/../Super-mario-bros-PPO-pytorch:/Super-mario-bros-PPO-pytorch"
    Dev->>Docker: "--gpus device=0 ppo"
    Docker->>Runtime: Create container instance
    Runtime->>GPU: Mount GPU device=0
    Runtime->>HostFS: Mount volume to /Super-mario-bros-PPO-pytorch
    Runtime->>Dev: Interactive shell ready
    
    Note over Dev, GPU: Execution Phase
    Dev->>Runtime: python train.py --world 4 --stage 4
    Dev->>Runtime: python test.py --world 4 --stage 4
```

**Container Lifecycle and Execution Flow**

Sources: [README.md:68-76]()

## Volume Mounting and Data Persistence

The system uses volume mounting to enable data persistence and code access between the host system and container.

### File System Mapping

```mermaid
graph LR
    subgraph "Host System"
        HostCode["$PWD/../Super-mario-bros-PPO-pytorch/"]
        HostModels["trained_models/"]
        HostOutput["output/"]
        HostDemo["demo/"]
    end
    
    subgraph "Container"
        ContainerWorkdir["/Super-mario-bros-PPO-pytorch/"]
        ContainerModels["trained_models/"]
        ContainerOutput["output/"]
        ContainerDemo["demo/"]
    end
    
    HostCode --> ContainerWorkdir
    HostModels --> ContainerModels
    HostOutput --> ContainerOutput
    HostDemo --> ContainerDemo
```

**Volume Mount Configuration**

The volume mount `--volume="$PWD"/../Super-mario-bros-PPO-pytorch:/Super-mario-bros-PPO-pytorch` ensures that:
- Source code changes are immediately available in the container
- Trained models persist on the host filesystem
- Generated output videos are accessible from the host
- Demo files remain available across container restarts

Sources: [README.md:74]()

## GPU Resource Management

The deployment leverages NVIDIA Docker runtime for GPU acceleration during training and inference.

### GPU Configuration

| Parameter | Value | Purpose |
|-----------|-------|---------|
| Runtime | `--runtime=nvidia` | Enable NVIDIA Docker runtime |
| GPU Selection | `--gpus device=0` | Use first GPU device |
| CUDA Version | `cuda10.1-cudnn7` | CUDA toolkit version |
| Base Image | `pytorch/pytorch:1.5.1` | PyTorch with CUDA support |

The GPU configuration enables hardware-accelerated training of the PPO neural networks and efficient environment rendering.

Sources: [README.md:74](), [Dockerfile:1]()

## Known Deployment Issues

### Docker Rendering Bug

The system has a known issue with graphics rendering when running inside Docker containers.

**Problem**: The `env.render()` function call causes rendering failures in Docker environments.

**Impact**: 
- Training: Affects visualization in [src/process.py]()
- Testing: Affects window display in [test.py]()

**Workaround**: Comment out `env.render()` calls when running in Docker. The system will continue to function normally and generate output videos for visualization.

**Alternative**: Use the generated MP4 files in the `output/` directory for visualization instead of real-time rendering.

Sources: [README.md:78-79]()

## Deployment Commands Reference

### Build Container
```bash
sudo docker build --network=host -t ppo .
```

### Run Container
```bash
docker run --runtime=nvidia -it --rm \
  --volume="$PWD"/../Super-mario-bros-PPO-pytorch:/Super-mario-bros-PPO-pytorch \
  --gpus device=0 ppo
```

### Execute Training
```bash
# Inside container
python train.py --world 4 --stage 4 --lr 1e-4
```

### Execute Testing
```bash
# Inside container
python test.py --world 4 --stage 4
```

Sources: [README.md:68-76]()

---

