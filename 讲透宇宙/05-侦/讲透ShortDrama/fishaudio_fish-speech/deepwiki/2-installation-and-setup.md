<!-- source: DeepWiki mcp.deepwiki.com · repo fishaudio/fish-speech · page 2 Installation and Setup · fetched 2026-11-12 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .dockerignore
- compose.base.yml
- compose.yml
- docker/Dockerfile
- docs/en/install.md
- docs/zh/install.md
- inference.ipynb
- pyproject.toml
- uv.lock

</details>



This document covers the installation process, dependency management, and initial configuration required to run the Fish Audio S2 text-to-speech system. It includes Conda, UV package manager, and Docker-based installation methods, along with hardware backend configuration for CUDA, CPU, Intel Arc XPU, and AMD ROCm.

For detailed configuration of the development environment, see [Environment Setup](#2.1). For production-specific containerization, see [Docker Deployment](#2.2).

## System Requirements

Fish Audio S2 has specific hardware and software requirements that vary depending on the chosen deployment method.

### Hardware Requirements

| Component | Minimum Specification | Recommended | Purpose |
|-----------|----------------------|-------------|---------|
| GPU Memory (CUDA) | 24GB VRAM | H200/A100 | Inference with 4B parameter model |
| GPU (Intel Arc XPU) | Intel Arc GPU | - | Experimental XPU backend support |
| GPU (AMD ROCm) | RDNA3 / RDNA4 | Radeon PRO W7900 | AMD hardware support |
| CPU | Multi-core processor | - | CPU-only fallback mode |
| System | Linux, WSL | Ubuntu 24.04 | Primary supported platforms |

**Note**: The `compile` option (utilizing `torch.compile`) is not supported on Windows and macOS. Linux is required for this optimization. [docs/en/install.md:64-66]()

### System Dependencies

The following system packages are required for audio processing and build tools:

| Component | Purpose | Package Names |
|-----------|---------|---------------|
| Audio Libraries | Sox audio processing | `libsox-dev` |
| Port Audio | Audio I/O and `pyaudio` | `portaudio19-dev`, `libportaudio2` |
| Media Processing | FFmpeg for audio/video | `ffmpeg` |
| Build Tools | Compiling dependencies | `build-essential`, `cmake` |

**Install on Ubuntu/Debian:**
```bash
apt install portaudio19-dev libsox-dev ffmpeg build-essential cmake
```

Sources: [docs/en/install.md:10-13](), [pyproject.toml:15-50](), [docker/Dockerfile:148-156]()

### Python Requirements

- **Python Version**: >=3.10 (3.12 recommended) [pyproject.toml:9]()
- **Core Frameworks**: PyTorch 2.8.0, Torchaudio 2.8.0 [pyproject.toml:17-18]()
- **Package Manager**: UV (recommended for speed) or Conda [pyproject.toml:74-87]()

## Installation Methods

Fish Audio S2 supports three primary installation methods: Conda, UV, and Docker.

### Method 1: Conda Installation

Conda is recommended for local development where environment isolation is required.

```bash
conda create -n fish-speech python=3.12
conda activate fish-speech

# GPU installation (choose CUDA version: cu126, cu128, cu129)
pip install -e .[cu129]

# CPU-only installation
pip install -e .[cpu]
```

Sources: [docs/en/install.md:15-33]()

### Method 2: UV Installation

UV provides the fastest dependency resolution and uses the `uv.lock` file for reproducible builds.

```bash
# GPU installation
uv sync --python 3.12 --extra cu129

# CPU-only installation
uv sync --python 3.12 --extra cpu
```

Sources: [docs/en/install.md:35-45](), [uv.lock:1-10]()

### Method 3: Intel Arc XPU & AMD ROCm

Fish Audio S2 provides support for non-NVIDIA accelerators.

- **Intel Arc**: Requires `libstdcxx` and nightly XPU builds of PyTorch. [docs/en/install.md:47-63]()
- **AMD ROCm**: Supported via specialized Docker images (`docker/Dockerfile.rocm`) for RDNA3/RDNA4 architectures. [docs/en/install.md:193-212]()

### Installation Architecture

```mermaid
graph TB
    subgraph "Entry Points"
        Conda["Conda Setup"]
        UV["UV Sync"]
        Docker["Docker Build/Compose"]
    end
    
    subgraph "Backend Config [pyproject.toml]"
        CU129["extra: cu129"]
        CPU["extra: cpu"]
        ROCm["ROCm (via Docker)"]
        XPU["XPU (Manual pip)"]
    end
    
    subgraph "Core Dependencies"
        Torch["torch==2.8.0"]
        DAC["descript-audio-codec"]
        Transformers["transformers<=4.57.3"]
        Lightning["lightning>=2.1.0"]
    end
    
    subgraph "Code Entities"
        Model["fish_speech.models"]
        Tools["tools/run_webui.py"]
    end
    
    Conda --> CU129
    UV --> CU129
    Docker --> ROCm
    
    CU129 --> Torch
    CPU --> Torch
    
    Torch --> Model
    DAC --> Model
    Transformers --> Model
    Model --> Tools
```

Sources: [pyproject.toml:15-50](), [docs/en/install.md:1-66](), [docker/Dockerfile:1-38]()

## Docker Installation

Docker provides a containerized environment with all dependencies pre-configured.

For details, see [Docker Deployment](#2.2).

### Docker Compose Profiles

Fish Speech uses Docker profiles to separate the WebUI and API server services.

```bash
# Start WebUI (CUDA default)
docker compose --profile webui up

# Start API Server
docker compose --profile server up
```

Sources: [compose.yml:4-27](), [docs/en/install.md:80-103]()

### Volume Mounts and Persistence

The following directories must be mounted for the container to function:

| Local Path | Container Path | Purpose |
|-----------|----------------|---------|
| `./checkpoints` | `/app/checkpoints` | Stores model weights (e.g., `openaudio-s1-mini`) |
| `./references` | `/app/references` | Stores reference audio for cloning |

Sources: [compose.base.yml:11-13](), [.dockerignore:87-97](), [docs/en/install.md:172-178]()

## Environment Configuration

### Runtime Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `COMPILE` | `0` | Enable `torch.compile` for ~10x speedup [docs/en/install.md:179-180]() |
| `BACKEND` | `cuda` | Set to `cpu` for non-GPU systems [compose.base.yml:7]() |
| `CUDA_VER` | `12.9.0` | Base image CUDA version [docker/Dockerfile:64]() |
| `UV_EXTRA` | `cu129` | PyTorch CUDA variant [docker/Dockerfile:66]() |

## Installation Verification

Verify your installation by running a complete inference pipeline.

### Inference Workflow Diagram

```mermaid
sequenceDiagram
    participant User
    participant DAC as "models/dac/inference.py"
    participant T2S as "models/text2semantic/inference.py"
    participant Weights as "checkpoints/"

    User->>DAC: Encode Ref Audio (-i ref.wav)
    DAC->>Weights: Load codec.pth
    DAC-->>User: Save fake.npy (VQ Tokens)
    
    User->>T2S: Generate Semantic Tokens (--text "...")
    T2S->>Weights: Load llama checkpoint
    T2S->>User: Save codes_0.npy
    
    User->>DAC: Decode Semantic Tokens (-i codes_0.npy)
    DAC-->>User: Save final fake.wav
```

Sources: [inference.ipynb:103-191](), [fish_speech/models/text2semantic/inference.py:209-222]()

### Verification Commands
1. **Encode**: `python fish_speech/models/dac/inference.py -i ref.wav --checkpoint-path checkpoints/codec.pth` [inference.ipynb:123-125]()
2. **Semantic**: `python fish_speech/models/text2semantic/inference.py --text "text" --prompt-tokens fake.npy --checkpoint-path checkpoints/model` [inference.ipynb:157-162]()
3. **Decode**: `python fish_speech/models/dac/inference.py -i codes_0.npy --checkpoint-path checkpoints/codec.pth` [inference.ipynb:183-186]()

---

