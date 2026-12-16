<!-- source: DeepWiki mcp.deepwiki.com · repo devnen/Chatterbox-TTS-Server · page 3 Deployment · fetched 2026-11-12 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Dockerfile
- Dockerfile.rocm
- docker-compose-rocm.yml
- docker-compose.yml

</details>



This document covers the various deployment strategies and containerization options available for the Chatterbox TTS Server. It provides an overview of the different environments supported (NVIDIA GPU, AMD ROCm, local development) and the key configuration considerations for each deployment method.

For detailed Docker-specific instructions, see [Docker Deployment](#3.1). For setting up a local development environment, see [Local Development Setup](#3.2). For cloud-based deployment using Google Colab, see [Quick Start with Google Colab](#2.2).

## Deployment Strategy Overview

The Chatterbox TTS Server supports multiple deployment strategies to accommodate different hardware configurations and use cases:

| Deployment Type | Use Case | GPU Support | Container Base |
|-----------------|----------|-------------|----------------|
| NVIDIA Docker | Production with NVIDIA GPUs | CUDA 12.8.1 | `nvidia/cuda:12.8.1-runtime-ubuntu22.04` |
| ROCm Docker | Production with AMD GPUs | ROCm Platform | `rocm/dev-ubuntu-22.04:latest` |
| Local Development | Development and testing | CPU/Optional GPU | Native Python environment |
| Google Colab | Quick demos and testing | T4/V100 GPUs | Colab runtime environment |

## Deployment Architecture

```mermaid
graph TB
    subgraph "Deployment Options"
        NvidiaDocker["NVIDIA Docker<br/>docker-compose.yml"]
        ROCmDocker["ROCm Docker<br/>docker-compose-rocm.yml"]
        LocalDev["Local Development<br/>python server.py"]
        ColabDemo["Google Colab<br/>Chatterbox_TTS_Colab_Demo.ipynb"]
    end
    
    subgraph "Container Images"
        NvidiaImage["Dockerfile<br/>nvidia/cuda:12.8.1-runtime"]
        ROCmImage["Dockerfile.rocm<br/>rocm/dev-ubuntu-22.04"]
    end
    
    subgraph "Dependency Sets"
        BaseReqs["requirements.txt<br/>Core dependencies"]
        NvidiaReqs["requirements-nvidia.txt<br/>CUDA dependencies"]
        ROCmReqs["requirements-rocm.txt<br/>ROCm dependencies"]
    end
    
    subgraph "Application Core"
        ServerPy["server.py<br/>FastAPI Application"]
        ConfigYaml["config.yaml<br/>Configuration File"]
    end
    
    subgraph "Persistent Data"
        VoicesVol["./voices<br/>Predefined voices"]
        RefAudioVol["./reference_audio<br/>Cloning samples"]
        OutputsVol["./outputs<br/>Generated audio"]
        LogsVol["./logs<br/>Application logs"]
        HfCacheVol["hf_cache<br/>Model cache volume"]
    end
    
    NvidiaDocker --> NvidiaImage
    ROCmDocker --> ROCmImage
    LocalDev --> BaseReqs
    
    NvidiaImage --> BaseReqs
    NvidiaImage --> NvidiaReqs
    ROCmImage --> ROCmReqs
    
    NvidiaDocker --> ServerPy
    ROCmDocker --> ServerPy
    LocalDev --> ServerPy
    ColabDemo --> ServerPy
    
    ServerPy --> ConfigYaml
    
    NvidiaDocker -.-> VoicesVol
    NvidiaDocker -.-> RefAudioVol
    NvidiaDocker -.-> OutputsVol
    NvidiaDocker -.-> LogsVol
    NvidiaDocker -.-> HfCacheVol
    
    ROCmDocker -.-> VoicesVol
    ROCmDocker -.-> RefAudioVol
    ROCmDocker -.-> OutputsVol
    ROCmDocker -.-> LogsVol
    ROCmDocker -.-> HfCacheVol
```

Sources: [docker-compose.yml:1-52](), [docker-compose-rocm.yml:1-50](), [Dockerfile:1-53](), [Dockerfile.rocm:1-46]()

## Container Configuration Comparison

The deployment system uses different container configurations optimized for specific GPU architectures:

### NVIDIA GPU Configuration

The NVIDIA deployment uses a multi-method GPU access approach with fallback options:

```mermaid
graph LR
    subgraph "NVIDIA GPU Access Methods"
        ModernGPU["deploy.resources.reservations<br/>Modern Docker Compose"]
        LegacyGPU["runtime: nvidia<br/>Legacy Docker Compose"]
    end
    
    subgraph "Environment Variables"
        NvidiaVisible["NVIDIA_VISIBLE_DEVICES=all"]
        NvidiaCapabilities["NVIDIA_DRIVER_CAPABILITIES=compute,utility"]
        HfTransfer["HF_HUB_ENABLE_HF_TRANSFER=1"]
    end
    
    subgraph "GPU Resources"
        GPUCount["count: 1"]
        GPUDriver["driver: nvidia"]
        GPUCapabilities["capabilities: [gpu]"]
    end
    
    ModernGPU --> GPUCount
    ModernGPU --> GPUDriver
    ModernGPU --> GPUCapabilities
    
    ModernGPU -.->|"CDI issues"| LegacyGPU
    
    NvidiaVisible --> GPUAccess["GPU Access"]
    NvidiaCapabilities --> GPUAccess
    HfTransfer --> ModelDownload["Faster Downloads"]
```

Sources: [docker-compose.yml:24-47]()

### ROCm GPU Configuration

The ROCm deployment provides comprehensive AMD GPU access with device-level permissions:

```mermaid
graph LR
    subgraph "ROCm Device Access"
        KfdDevice["/dev/kfd<br/>Kernel Fusion Driver"]
        DriDevice["/dev/dri<br/>Direct Rendering Infrastructure"]
    end
    
    subgraph "System Permissions"
        VideoGroup["group_add: video"]
        RenderGroup["group_add: render"]
        IpcHost["ipc: host"]
        ShmSize["shm_size: 8g"]
        SeccompOff["seccomp=unconfined"]
    end
    
    subgraph "Optional Enhanced Access"
        PrivilegedMode["privileged: true"]
        SysPtrace["SYS_PTRACE capability"]
        DevMem["/dev/mem access"]
    end
    
    KfdDevice --> AMDGPUAccess["AMD GPU Access"]
    DriDevice --> AMDGPUAccess
    
    VideoGroup --> SystemPerms["System Permissions"]
    RenderGroup --> SystemPerms
    IpcHost --> SystemPerms
    ShmSize --> SystemPerms
    SeccompOff --> SystemPerms
    
    PrivilegedMode -.->|"Troubleshooting"| EnhancedAccess["Enhanced Access"]
    SysPtrace -.->|"Troubleshooting"| EnhancedAccess
    DevMem -.->|"Troubleshooting"| EnhancedAccess
```

Sources: [docker-compose-rocm.yml:20-47]()

## Volume Mount Strategy

Both container deployments use a consistent volume mounting strategy for data persistence:

| Local Path | Container Path | Purpose | Volume Type |
|------------|----------------|---------|-------------|
| `./config.yaml` | `/app/config.yaml` | Configuration persistence | Bind mount |
| `./voices` | `/app/voices` | Predefined voice assets | Bind mount |
| `./reference_audio` | `/app/reference_audio` | Voice cloning samples | Bind mount |
| `./outputs` | `/app/outputs` | Generated audio files | Bind mount |
| `./logs` | `/app/logs` | Application logs | Bind mount |
| `hf_cache` | `/app/hf_cache` | Hugging Face model cache | Named volume |

The named volume `hf_cache` persists across container rebuilds, preventing model re-downloads and improving startup performance.

Sources: [docker-compose.yml:14-22](), [docker-compose-rocm.yml:11-18]()

## Environment Configuration

### Runtime Build Arguments

The Dockerfile supports conditional dependency installation through build arguments:

```mermaid
graph TD
    subgraph "Build Process"
        BuildArg["ARG RUNTIME=nvidia"]
        BaseInstall["pip install requirements.txt"]
        ConditionalCheck["if RUNTIME == nvidia"]
        NvidiaInstall["pip install requirements-nvidia.txt"]
    end
    
    subgraph "Environment Setup"
        PythonEnv["PYTHONDONTWRITEBYTECODE=1<br/>PYTHONUNBUFFERED=1"]
        HfHome["HF_HOME=/app/hf_cache"]
        DebianFE["DEBIAN_FRONTEND=noninteractive"]
    end
    
    BuildArg --> ConditionalCheck
    BaseInstall --> ConditionalCheck
    ConditionalCheck -->|"Yes"| NvidiaInstall
    ConditionalCheck -->|"No"| SkipNvidia["Skip NVIDIA deps"]
    
    PythonEnv --> OptimizedRuntime["Optimized Runtime"]
    HfHome --> CacheLocation["Cache Location"]
    DebianFE --> SilentInstall["Silent Install"]
```

Sources: [Dockerfile:3-42]()

### Port and Service Configuration

The deployment configuration uses environment variable substitution for flexible port assignment:

- Default port: `8004`
- Environment override: `PORT` variable
- Docker Compose syntax: `"${PORT:-8004}:8004"`

The application exposes the FastAPI server on the configured port and automatically starts via the CMD instruction `python3 server.py`.

Sources: [docker-compose.yml:12](), [docker-compose-rocm.yml:9](), [Dockerfile:50-53](), [Dockerfile.rocm:43-46]()

## GPU Version Compatibility

### ROCm GPU Override

For unsupported AMD GPUs, the ROCm deployment supports manual GPU architecture specification:

| GPU Series | HSA Override Value | Example Command |
|------------|-------------------|-----------------|
| RX 5000/6000 | `10.3.0` | `HSA_OVERRIDE_GFX_VERSION=10.3.0 docker compose -f docker-compose-rocm.yml up` |
| RX 7000 | `11.0.0` | `HSA_OVERRIDE_GFX_VERSION=11.0.0 docker compose -f docker-compose-rocm.yml up` |
| Vega | `9.0.6` | `HSA_OVERRIDE_GFX_VERSION=9.0.6 docker compose -f docker-compose-rocm.yml up` |

Sources: [docker-compose-rocm.yml:45-47]()

---

