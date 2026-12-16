<!-- source: DeepWiki mcp.deepwiki.com · repo DrewThomasson/ebook2audiobook · page 5 Deployment Options · fetched 2026-11-12 -->

# Deployment Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Dockerfile
- README.md
- docker-compose.yml
- ebook2audiobook.cmd
- ebook2audiobook.sh
- lib/classes/device_installer.py
- podman-compose.yml

</details>



## Purpose and Scope

This document provides an overview of the three deployment methods available for ebook2audiobook: **Native Installation**, **Docker Containerization**, and **Cloud Deployment (HuggingFace Spaces)**. It explains how users access the system through various entry points, how the deployment mode is selected, and the architectural differences between native and containerized execution.

For detailed instructions on:
- Hardware detection and PyTorch installation for specific devices, see [Hardware Detection and Device Support](#5.1)
- Step-by-step native installation procedures, see [Native Installation](#5.2)
- Docker image building and container orchestration, see [Docker Deployment](#5.3)
- Running on HuggingFace Spaces, see [Cloud Deployment](#5.4)

---

## Deployment Modes Overview

The system supports three distinct deployment approaches, each optimized for different use cases:

| Deployment Mode | Use Case | Pros | Cons |
|---|---|---|---|
| **Native Installation** | Local development, direct hardware access | Full hardware support (CUDA, ROCm, XPU, MPS, Jetson), faster startup, persistent environment | Requires manual dependency management, OS-specific setup |
| **Docker Deployment** | Server deployments, reproducible environments, multi-user scenarios | Isolated dependencies, consistent across platforms, easy updates | Limited MPS support, requires Docker installation, additional abstraction layer |
| **Cloud Deployment** | Quick testing, no local setup required, public demos | Zero installation, accessible anywhere, shareable links | CPU-only, limited resources, public exposure (on HuggingFace) |

Sources: [README.md:1-180](), [ebook2audiobook.sh:36-100](), [ebook2audiobook.cmd:37-84]()

---

## System Entry Points

Users can invoke ebook2audiobook through three distinct entry points, all of which converge on the same application runtime:

```mermaid
graph TB
    subgraph "Entry Points"
        ShScript["ebook2audiobook.sh<br/>Linux/macOS<br/>Bash/Zsh"]
        CmdScript["ebook2audiobook.cmd<br/>Windows<br/>Batch/PowerShell"]
        DirectPy["python app.py<br/>Cross-platform<br/>Direct Python"]
    end
    
    subgraph "Mode Selection"
        ParseArgs["Argument Parser<br/>--script_mode<br/>--docker_device<br/>--headless"]
        ModeCheck{"script_mode?"}
    end
    
    subgraph "Execution Paths"
        NativeFlow["NATIVE mode<br/>Host environment<br/>Conda activation"]
        DockerBuildFlow["BUILD_DOCKER mode<br/>Container build<br/>Multi-stage process"]
    end
    
    subgraph "Application Runtime"
        AppPy["app.py:main()<br/>SessionContext<br/>Core conversion logic"]
    end
    
    ShScript --> ParseArgs
    CmdScript --> ParseArgs
    DirectPy --> ParseArgs
    
    ParseArgs --> ModeCheck
    
    ModeCheck -->|"NATIVE<br/>(default)"| NativeFlow
    ModeCheck -->|"BUILD_DOCKER<br/>(--script_mode build_docker)"| DockerBuildFlow
    
    NativeFlow --> AppPy
    DockerBuildFlow --> AppPy
```

**Key Entry Point Behaviors:**

1. **Shell Scripts** ([ebook2audiobook.sh](), [ebook2audiobook.cmd]())
   - Perform platform-specific initialization
   - Install missing system dependencies via package managers
   - Create and activate isolated Python environments
   - Detect hardware and install appropriate PyTorch variants
   - Support desktop application shortcuts (GUI mode)

2. **Direct Python Execution** (`python app.py`)
   - Assumes all dependencies are pre-installed
   - Useful for custom virtual environments
   - Required for cloud deployments (HuggingFace Spaces)

Sources: [ebook2audiobook.sh:1-100](), [ebook2audiobook.cmd:1-100](), [Diagram 1](), [Diagram 2]()

---

## Mode Selection and Environment Variables

The deployment mode is controlled through command-line arguments and environment variables:

### Script Mode Parameter

The `--script_mode` parameter determines execution behavior:

```mermaid
graph LR
    Input["User Command"]
    
    subgraph "Mode Selection Logic"
        Default["No --script_mode<br/>→ NATIVE mode"]
        BuildDocker["--script_mode build_docker<br/>→ BUILD_DOCKER mode"]
        FullDocker["--script_mode full_docker<br/>→ Container runtime<br/>(set by Dockerfile)"]
    end
    
    subgraph "Native Path"
        CheckEnv["Check virtual env<br/>Must be deactivated"]
        InstallDeps["Install system dependencies<br/>Homebrew/Scoop/apt"]
        SetupConda["Setup Miniforge3<br/>Create python_env"]
        DetectHW["DeviceInstaller.detect_device()<br/>Hardware detection"]
        InstallPyTorch["install_device_packages()<br/>PyTorch + dependencies"]
        RunApp["Activate conda env<br/>python app.py"]
    end
    
    subgraph "Docker Build Path"
        DetectHWDocker["DeviceInstaller.detect_device()<br/>Host hardware scan"]
        SelectTag["Select image tag<br/>cpu/cu128/rocm/xpu/jetson"]
        BuildImage["docker build or docker compose<br/>Multi-stage Dockerfile"]
        ShowInstructions["Display run commands<br/>with device flags"]
    end
    
    Input --> Default
    Input --> BuildDocker
    
    Default --> CheckEnv
    CheckEnv --> InstallDeps
    InstallDeps --> SetupConda
    SetupConda --> DetectHW
    DetectHW --> InstallPyTorch
    InstallPyTorch --> RunApp
    
    BuildDocker --> DetectHWDocker
    DetectHWDocker --> SelectTag
    SelectTag --> BuildImage
    BuildImage --> ShowInstructions
```

**Mode Values:**

- **`NATIVE`** (default): Install dependencies on host OS, run directly
- **`build_docker`**: Build a Docker image with appropriate hardware support
- **`full_docker`**: Internal mode used by Dockerfile entrypoint

Sources: [ebook2audiobook.sh:36-100](), [ebook2audiobook.cmd:37-174](), [lib/classes/device_installer.py:22-34]()

### Environment Variables

| Variable | Purpose | Example Values |
|---|---|---|
| `DEVICE_TAG` | Force specific hardware backend | `cpu`, `cu128`, `rocm61`, `xpu`, `jetson61`, `mps` |
| `SCRIPT_DIR` | Installation directory | `/path/to/ebook2audiobook` |
| `CONDA_HOME` | Miniforge3 installation path | `~/Miniforge3` |
| `TTS_CACHE` | Model cache directory | `$SCRIPT_DIR/models` |
| `TESSDATA_PREFIX` | Tesseract OCR data | `$SCRIPT_DIR/models/tessdata` |

The `DEVICE_TAG` environment variable allows users to override automatic hardware detection:

```bash
# Force CUDA 12.8 even if different version detected
export DEVICE_TAG=cu128
./ebook2audiobook.sh --script_mode build_docker

# Force CPU mode on a system with GPU
export DEVICE_TAG=cpu
./ebook2audiobook.sh
```

Sources: [ebook2audiobook.sh:26-34](), [ebook2audiobook.cmd:84](), [lib/classes/device_installer.py:382-393]()

---

## Native vs Docker Architecture

The two primary deployment paths diverge significantly in their dependency management and execution models:

```mermaid
graph TB
    subgraph "Native Installation Path"
        NativePkgMgr["Package Manager Detection<br/>Homebrew (macOS)<br/>apt/dnf/pacman (Linux)<br/>Scoop (Windows)"]
        NativeSysDeps["System Dependencies<br/>calibre, ffmpeg, espeak-ng<br/>tesseract, nodejs, sox, cmake"]
        NativePython["Miniforge3 Setup<br/>Isolated conda environment<br/>python_env directory"]
        NativeDeviceDetect["DeviceInstaller.detect_device()<br/>Hardware scanning<br/>Runtime detection"]
        NativePyTorch["PyTorch Installation<br/>Platform-specific wheels<br/>cu128/rocm/xpu/mps variants"]
        NativeReqs["requirements.txt<br/>40+ Python packages<br/>Progressive installation"]
        NativeApp["app.py execution<br/>Direct hardware access<br/>Full feature support"]
    end
    
    subgraph "Docker Build Path"
        DockerBase["Base Image<br/>python:3.12-slim-bookworm"]
        DockerArgs["Build Arguments<br/>DEVICE_TAG, DOCKER_DEVICE_STR<br/>PYTHON_VERSION, ISO3_LANG"]
        DockerSysDeps["System Layer<br/>apt-get install<br/>gcc, ffmpeg, tesseract-ocr-{lang}"]
        DockerRust["Optional Rust<br/>INSTALL_RUST=1<br/>Cargo toolchain"]
        DockerCalibre["Calibre Installation<br/>Official installer script<br/>Library symlinks"]
        DockerScript["ebook2audiobook.sh --script_mode build_docker<br/>--docker_device '{json_data}'"]
        DockerCleanup["Cleanup Layer<br/>Remove build tools<br/>Purge caches"]
        DockerImage["Final Image<br/>ebook2audiobook:{tag}<br/>Entry: python app.py"]
    end
    
    NativePkgMgr --> NativeSysDeps
    NativeSysDeps --> NativePython
    NativePython --> NativeDeviceDetect
    NativeDeviceDetect --> NativePyTorch
    NativePyTorch --> NativeReqs
    NativeReqs --> NativeApp
    
    DockerBase --> DockerArgs
    DockerArgs --> DockerSysDeps
    DockerSysDeps --> DockerRust
    DockerRust --> DockerCalibre
    DockerCalibre --> DockerScript
    DockerScript --> DockerCleanup
    DockerCleanup --> DockerImage
```

**Key Architectural Differences:**

| Aspect | Native Installation | Docker Deployment |
|---|---|---|
| **Dependency Installation** | Progressive, user-interactive | Single build-time layer |
| **Python Environment** | Conda-managed `python_env` directory | System-wide in container |
| **Hardware Detection** | Runtime, per execution | Build-time, baked into image tag |
| **System Modifications** | Modifies host environment | Isolated container filesystem |
| **Update Process** | `git pull` + re-run script | Rebuild image or pull new version |
| **Startup Time** | ~1-2 seconds (after initial setup) | ~3-5 seconds (container init) |
| **Disk Usage** | ~5-8 GB (models not included) | ~8-12 GB per image variant |

Sources: [ebook2audiobook.sh:364-546](), [Dockerfile:1-120](), [Diagram 4]()

---

## Docker Image Variants and Tags

The Docker deployment path produces multiple specialized images, each optimized for specific hardware:

```mermaid
graph TB
    subgraph "Image Build Process"
        BuildTrigger["Build Trigger<br/>--script_mode build_docker<br/>DEVICE_TAG environment variable"]
        DeviceInfo["DeviceInstaller.check_device_info()<br/>Returns JSON: name, os, arch, pyvenv, tag"]
        TagSelection["Image Tag Selection<br/>ebook2audiobook:{tag}"]
    end
    
    subgraph "Available Image Tags"
        CPU["cpu<br/>amd64 + arm64<br/>No GPU dependencies"]
        CU118["cu118<br/>CUDA 11.8<br/>amd64 only"]
        CU128["cu128 (latest)<br/>CUDA 12.8<br/>amd64 only"]
        ROCM61["rocm61<br/>ROCm 6.1<br/>amd64 only"]
        XPU["xpu<br/>Intel oneAPI<br/>amd64 only"]
        JETSON60["jetson60<br/>JetPack 6.0<br/>arm64 only<br/>Python 3.10"]
        JETSON61["jetson61<br/>JetPack 6.1<br/>arm64 only<br/>Python 3.10"]
    end
    
    subgraph "Runtime Flags"
        CPUFlags["docker run --rm -it<br/>-p 7860:7860"]
        CUDAFlags["docker run --gpus all<br/>--rm -it -p 7860:7860"]
        ROCMFlags["docker run<br/>--device=/dev/kfd<br/>--device=/dev/dri<br/>--rm -it -p 7860:7860"]
        XPUFlags["docker run<br/>--device=/dev/dri<br/>--rm -it -p 7860:7860"]
        JETSONFlags["docker run<br/>--runtime nvidia<br/>--gpus all<br/>--rm -it -p 7860:7860"]
    end
    
    BuildTrigger --> DeviceInfo
    DeviceInfo --> TagSelection
    
    TagSelection --> CPU
    TagSelection --> CU118
    TagSelection --> CU128
    TagSelection --> ROCM61
    TagSelection --> XPU
    TagSelection --> JETSON60
    TagSelection --> JETSON61
    
    CPU --> CPUFlags
    CU118 --> CUDAFlags
    CU128 --> CUDAFlags
    ROCM61 --> ROCMFlags
    XPU --> XPUFlags
    JETSON60 --> JETSONFlags
    JETSON61 --> JETSONFlags
```

**Image Tag Naming Convention:**

- **CPU**: `cpu` - Universal fallback
- **CUDA**: `cu{major}{minor}` - e.g., `cu118` (11.8), `cu128` (12.8)
- **ROCm**: `rocm{major}{minor}` - e.g., `rocm55` (5.5), `rocm61` (6.1)
- **XPU**: `xpu` - Intel Arc/oneAPI
- **Jetson**: `jetson{major}{minor}` - e.g., `jetson60` (JetPack 6.0)
- **MPS**: Not supported in Docker (use native installation on macOS)

The `latest` tag always points to `cu128` (most common CUDA version as of 2025).

Sources: [ebook2audiobook.sh:722-772](), [ebook2audiobook.cmd:529-586](), [lib/classes/device_installer.py:59-623](), [Dockerfile:7-9]()

---

## Volume Mounts and Data Persistence

Docker containers require explicit volume mounts to persist data and access host files:

```mermaid
graph LR
    subgraph "Host Filesystem"
        HostEbooks["/host/path/ebooks<br/>Input eBook files"]
        HostAudiobooks["/host/path/audiobooks<br/>Output audiobook files"]
        HostVoices["/host/path/voices<br/>Voice cloning samples"]
        HostModels["/host/path/models<br/>Fine-tuned TTS models"]
    end
    
    subgraph "Container Filesystem"
        ContainerEbooks["/app/ebooks<br/>Mounted input"]
        ContainerAudiobooks["/app/audiobooks<br/>Mounted output<br/>(defined in Dockerfile)"]
        ContainerVoices["/app/voices<br/>Mounted voices<br/>(defined in Dockerfile)"]
        ContainerModels["/app/models<br/>Cached models<br/>(defined in Dockerfile)"]
        ContainerTmp["/app/tmp<br/>Temporary processing<br/>(defined in Dockerfile)"]
    end
    
    HostEbooks -->|"-v mount"| ContainerEbooks
    HostAudiobooks -->|"-v mount"| ContainerAudiobooks
    HostVoices -->|"-v mount"| ContainerVoices
    HostModels -->|"-v mount"| ContainerModels
```

**Default Volume Declarations:**

The Dockerfile defines five volumes for data persistence:

```dockerfile
VOLUME \
    /app/audiobooks \
    /app/voices \
    /app/models \
    /app/tmp \
    /app/ebooks
```

**Headless Mode Example:**

```bash
docker run --gpus all --rm -it \
  -v "/home/user/mybooks:/app/ebooks" \
  -v "/home/user/audiobooks:/app/audiobooks" \
  -v "/home/user/voices:/app/voices" \
  -v "/home/user/models:/app/models" \
  -p 7860:7860 \
  ebook2audiobook:cu128 \
  --headless \
  --ebook "/app/ebooks/book.epub" \
  --voice "/app/voices/narrator.mp3" \
  --custom_model "/app/models/my_model.zip"
```

**Important Notes:**

1. Without volume mounts, all data is ephemeral and lost when container stops
2. Model downloads (several GB) will re-download each run without `/app/models` mount
3. Output audiobooks require `/app/audiobooks` mount to persist on host
4. Paths inside `--ebook`, `--voice`, `--custom_model` arguments must use container paths (`/app/...`)

Sources: [Dockerfile:77-82](), [README.md:407-415](), [docker-compose.yml:29-30]()

---

## Docker Compose and Podman Support

For persistent deployments, `docker-compose.yml` and `podman-compose.yml` provide declarative container orchestration:

### Docker Compose Configuration

```yaml
services:
  ebook2audiobook:
    image: ebook2audiobook:${DEVICE_TAG:-cu128}
    build:
      context: .
      dockerfile: Dockerfile
      args:
        DEVICE_TAG: ${DEVICE_TAG:-cu128}
    container_name: ebook2audiobook
    ports:
      - "7860:7860"
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: all
              capabilities: [gpu]
    volumes:
      - .:/app:rw
    restart: unless-stopped
```

**Usage:**

```bash
# Use default CUDA 12.8 image
docker compose up -d

# Build and run specific hardware variant
DEVICE_TAG=rocm61 docker compose up -d --build

# Stop and remove container
docker compose down
```

### Podman Compose Configuration

Podman requires additional security and device configurations for rootless operation:

```yaml
services:
  ebook2audiobook:
    # ... similar to docker-compose.yml ...
    security_opt:
      - label=disable  # Required for SELinux systems (Fedora, Unraid)
    devices:
      - nvidia.com/gpu=all       # NVIDIA via CDI
      - /dev/dri:/dev/dri        # Intel XPU / AMD ROCm
      - /dev/kfd:/dev/kfd        # AMD ROCm
    group_add:
      - video
      - render
```

**Podman-Specific Requirements:**

1. **NVIDIA CDI Setup**: Requires `nvidia-container-toolkit` with CDI generation:
   ```bash
   sudo nvidia-ctk cdi generate --output=/etc/cdi/nvidia.yaml
   ```

2. **SELinux**: The `label=disable` option is required on SELinux-enabled systems

3. **Rootless Groups**: `video` and `render` groups required for GPU access

**Usage:**

```bash
# Build and run with Podman
DEVICE_TAG=cu128 podman-compose up -d

# Stop
podman-compose down
```

Sources: [docker-compose.yml:1-37](), [podman-compose.yml:1-36](), [README.md:417-425]()

---

## Deployment Decision Matrix

Choose the appropriate deployment method based on your requirements:

```mermaid
graph TD
    Start["Deployment Choice"]
    
    Q1{"Need cloud access?<br/>No local hardware?"}
    Q2{"Need multiple<br/>hardware configs?"}
    Q3{"Need full hardware<br/>acceleration?"}
    Q4{"Using macOS<br/>Apple Silicon?"}
    Q5{"Need reproducible<br/>environment?"}
    Q6{"Have Docker<br/>installed?"}
    
    HuggingFace["HuggingFace Spaces<br/>Zero setup, CPU-only<br/>Public or private space"]
    NativeMPS["Native Installation<br/>Best MPS support<br/>Direct Metal access"]
    Docker["Docker Deployment<br/>Isolated, reproducible<br/>Multi-tag support"]
    Native["Native Installation<br/>Full hardware support<br/>Fastest performance"]
    
    Start --> Q1
    Q1 -->|Yes| HuggingFace
    Q1 -->|No| Q2
    
    Q2 -->|Yes| Docker
    Q2 -->|No| Q3
    
    Q3 -->|Yes| Q4
    Q3 -->|No| Docker
    
    Q4 -->|Yes| NativeMPS
    Q4 -->|No| Q5
    
    Q5 -->|Yes| Q6
    Q5 -->|No| Native
    
    Q6 -->|Yes| Docker
    Q6 -->|No| Native
```

**Recommendation Summary:**

| Scenario | Recommended Deployment | Rationale |
|---|---|---|
| **First-time user, testing only** | HuggingFace Spaces | Zero setup required, immediate access |
| **macOS Apple Silicon (M1/M2/M3)** | Native Installation | MPS acceleration not available in Docker |
| **Linux server, multiple users** | Docker Compose | Isolated environments, easy updates |
| **Windows development** | Native Installation | Better debugging experience, full tool support |
| **CI/CD pipelines** | Docker | Reproducible builds, version pinning |
| **NVIDIA Jetson devices** | Native Installation or Docker (jetson61) | Both well-supported, Docker simpler to maintain |
| **AMD ROCm workstations** | Docker (rocm61) | Easier ROCm version management |
| **Intel Arc GPUs** | Docker (xpu) or Native | Docker recommended for oneAPI toolkit isolation |
| **CPU-only, any platform** | Docker (cpu) | Simplest cross-platform deployment |

Sources: [README.md:127-136](), [Diagram 4](), All previous sections

---

## Platform-Specific Considerations

### Windows

- **Package Manager**: Scoop is automatically installed for dependency management ([ebook2audiobook.cmd:271-293]())
- **PowerShell**: Requires PowerShell 5.1+ or PowerShell 7+ ([ebook2audiobook.cmd:8-19]())
- **Constrained Language Mode**: Not supported (corporate lockdown environments) ([ebook2audiobook.cmd:14-19]())
- **Desktop Shortcuts**: Automatically created in Start Menu and Desktop ([ebook2audiobook.cmd:177-206]())

### macOS

- **Shell**: Automatically switches from Bash to Zsh on macOS ([ebook2audiobook.sh:10-13]())
- **Package Manager**: Homebrew is installed if not present ([ebook2audiobook.sh:392-403]())
- **LLVM Dependency**: llvm@15 required for numba/llvmlite ([ebook2audiobook.sh:404-409]())
- **Application Bundle**: Creates `.app` bundle in `~/Applications` ([ebook2audiobook.sh:219-291]())

### Linux

- **Package Manager Detection**: Supports apt, dnf, yum, zypper, pacman, apk, emerge ([ebook2audiobook.sh:415-452]())
- **Unraid Support**: Special `un-get` plugin installation ([ebook2audiobook.sh:432-446]())
- **Desktop Entry**: Creates `.desktop` files for system menu integration ([ebook2audiobook.sh:293-321]())
- **Sudo Requirements**: Required for system-wide dependency installation ([ebook2audiobook.sh:133]())

Sources: [ebook2audiobook.sh:10-546](), [ebook2audiobook.cmd:1-100]()

---

## Next Steps

- For hardware detection logic and PyTorch variant selection, see [Hardware Detection and Device Support](#5.1)
- For detailed native installation procedures, see [Native Installation](#5.2)
- For Docker image building and runtime configuration, see [Docker Deployment](#5.3)
- For HuggingFace Spaces deployment, see [Cloud Deployment](#5.4)

---

