<!-- source: DeepWiki mcp.deepwiki.com · repo fishaudio/fish-speech · page 2 Installation and Setup · fetched 2026-11-19 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/install.md](docs/en/install.md)
- [docs/ja/install.md](docs/ja/install.md)
- [docs/ko/install.md](docs/ko/install.md)
- [docs/pt/install.md](docs/pt/install.md)
- [docs/zh/install.md](docs/zh/install.md)

</details>



This page provides a high-level overview of the installation paths, hardware requirements, and checkpoint configuration needed to deploy Fish Speech. Fish Speech supports two flagship models—**Drama 3 (35B-A3B)** and **S2-Pro (4B)**—which share a unified runtime and CLI/API server architecture [docs/en/install.md:13-15](). 

For detailed technical configuration of Python dependencies, environment pinning, and backend setups, see [Environment Setup](#2.1). For production containerization, volume mounts, and compose profiles, see [Docker Deployment](#2.2).

Sources: [docs/en/install.md:1-16]()

---

## Hardware and Software Requirements

System requirements depend heavily on whether you are running the high-performance Drama 3 model or the lighter S2-Pro architecture [docs/en/install.md:1-7]().

| Model | Minimum GPU Memory | Supported Hardware | Notes |
| --- | --- | --- | --- |
| **Drama 3** | At least 48 GB (FP8) | NVIDIA GPU only | No CPU, Apple MPS, or AMD ROCm; no `--compile` support [docs/en/install.md:5]() |
| **S2-Pro** | At least 24 GB | NVIDIA GPU or CPU | Supports CPU fallback and optional compilation [docs/en/install.md:6]() |

- **Operating System**: Linux (recommended) or WSL [docs/en/install.md:8]()
- **System Dependencies**: Audio processing tools including `portaudio19-dev`, `libsox-dev`, and `ffmpeg` [docs/en/install.md:17-20]()

```mermaid
graph TB
    subgraph "Hardware Options"
        Nvidia["NVIDIA GPU (SM80+)"]
        CPU["CPU Fallback"]
        Other["Apple MPS / AMD ROCm"]
    end

    subgraph "Model Selection"
        Drama3["Drama 3 (35B-A3B)"]
        S2Pro["S2-Pro (4B)"]
    end

    Nvidia --> Drama3
    Nvidia --> S2Pro
    CPU --> S2Pro
    Other -.->|"Unsupported for Drama 3"| Drama3

    Sources: [docs/en/install.md:3-8]()
```

Sources: [docs/en/install.md:1-8]()

---

## Installation Paths

Fish Speech supports multiple installation methods ranging from manual environment managers like Conda and UV to automated Docker deployments [docs/en/install.md:13-105]().

### Conda and UV Package Management
For local development, you can create a Python 3.12 environment and install dependencies via pip or UV [docs/en/install.md:22-53](). UV offers faster dependency resolution using pinned lock files [docs/en/install.md:43-45]().

For detailed dependency pinning, torch versions, CUDA backend selections (`cu126`, `cu128`, `cu129`), CPU fallbacks, and verification steps, see [Environment Setup](#2.1).

Sources: [docs/en/install.md:22-53]()

### Docker Deployment
Pre-built Docker images and Docker Compose profiles are available for running the API server and integrated WebUI (`http://localhost:8080/ui`) [docs/en/install.md:101-106](). 

For documentation on `docker/Dockerfile`, ROCm builds, compose files (`compose.yml`, `compose.base.yml`), volume mounts (`checkpoints`, `references`), and runtime environment variables (`COMPILE`, `LLAMA_CHECKPOINT_PATH`), see [Docker Deployment](#2.2).

Sources: [docs/en/install.md:101-106]()

---

## Checkpoint Management

Both Drama 3 and S2-Pro share the same inference engine and command-line interfaces; the model type is automatically identified from the checkpoint's `config.json` [docs/en/install.md:75-77](). Checkpoints should be placed within a shared `checkpoints` directory [docs/en/install.md:75-77]().

Using the Hugging Face CLI [docs/en/install.md:79-83](), download the required model weights:

```bash
# Install Hugging Face CLI
pip install -U "huggingface_hub[cli]"

# Download Drama 3
hf download fishaudio/drama-3 --local-dir checkpoints/drama-3

# Download S2-Pro (also provides fallback codec.pth if needed)
hf download fishaudio/s2-pro --local-dir checkpoints/s2-pro
```

> **Note**: If the Drama 3 checkpoint directory does not contain a `codec.pth` file, the system falls back to the S2-Pro codec at `checkpoints/s2-pro/codec.pth` [docs/en/install.md:91-92]().

Sources: [docs/en/install.md:75-98]()

---

