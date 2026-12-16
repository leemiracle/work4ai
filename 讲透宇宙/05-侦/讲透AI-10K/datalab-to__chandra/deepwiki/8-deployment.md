<!-- source: DeepWiki mcp.deepwiki.com · repo datalab-to/chandra · page 8 Deployment · fetched 2026-11-19 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FULL_BENCHMARKS.md](FULL_BENCHMARKS.md)
- [README.md](README.md)
- [chandra/prompts.py](chandra/prompts.py)
- [chandra/scripts/vllm.py](chandra/scripts/vllm.py)

</details>



## Purpose and Scope

This page describes the deployment architecture for the Chandra OCR system, covering the available deployment modes and how they map to inference backends. It provides an overview of deployment options, their characteristics, and guidance on selecting the appropriate mode for your use case.

For detailed instructions on setting up local development environments, see [Local Development](#8.1). For production deployment with vLLM and Docker, see [Production with vLLM](#8.2). For information about the hosted API service, see [Hosted API](#8.3).

For configuration details applicable across all deployment modes, see [Configuration](#7).

---

## Deployment Modes Overview

Chandra supports three distinct deployment modes, each optimized for different use cases:

| Deployment Mode | Inference Backend | Computational Requirements | Best For |
|----------------|-------------------|---------------------------|----------|
| **Local Development** | HuggingFace (`method='hf'`) | Local GPU with 16GB+ VRAM | Development, testing, single documents |
| **Production with vLLM** | vLLM Server (`method='vllm'`) | GPU server with Docker support | Batch processing, high throughput |
| **Hosted API** | Managed vLLM | None (cloud-based) | Production without infrastructure |

The deployment mode determines how the system loads models and executes inference, but all modes share the same core processing pipeline defined in `InferenceManager` [chandra/model/__init__.py:12-16]() and the output generation logic in `process_output` [chandra/output.py:277-280]().

**Sources:** [README.md:25-42](), [README.md:97-113](), [chandra/model/__init__.py:12-85]()

---

## Deployment Architecture

The following diagram illustrates how deployment modes, entry points, and inference backends interact:

### Deployment Modes and Entry Points

```mermaid
graph TB
    subgraph DeploymentModes["Deployment Modes"]
        LocalDev["Local Development<br/>pip install chandra-ocr[hf]"]
        ProductionVLLM["Production vLLM<br/>Docker + GPU"]
        HostedAPI["Hosted API<br/>datalab.to"]
    end
    
    subgraph EntryPoints["Entry Points (pyproject.toml)"]
        CLI["chandra<br/>chandra.scripts.cli:main"]
        App["chandra_app<br/>chandra_app.__main__:main"]
        VLLMLauncher["chandra_vllm<br/>chandra.scripts.vllm:main"]
    end
    
    subgraph InferenceBackends["Inference Backends"]
        HF["HuggingFace Backend<br/>chandra/model/hf.py<br/>generate_hf()"]
        VLLM["vLLM Backend<br/>chandra/model/vllm.py<br/>generate_vllm()"]
    end
    
    subgraph Configuration["Configuration Layer"]
        Settings["chandra/settings.py<br/>Settings class"]
        EnvVars["Environment Variables<br/>VLLM_API_BASE, etc"]
    end
    
    LocalDev --> CLI
    LocalDev --> App
    
    ProductionVLLM --> VLLMLauncher
    VLLMLauncher --> DockerContainer["Docker Container<br/>vllm/vllm-openai"]
    
    CLI -->|--method hf| HF
    CLI -->|--method vllm| VLLM
    App -->|--method hf| HF
    App -->|--method vllm| VLLM
    
    DockerContainer --> VLLMServer["vLLM Server<br/>localhost:8000/v1"]
    VLLMServer --> VLLM
    
    HostedAPI -->|Alternative to| VLLMServer
    
    EnvVars --> Settings
    Settings -.->|Configures| HF
    Settings -.->|Configures| VLLM
```

**Sources:** [README.md:43-61](), [chandra/scripts/vllm.py:46-116](), [chandra/settings.py:10-50]()

---

## Inference Backend Selection

The `InferenceManager` class in [chandra/model/__init__.py:12-16]() provides method selection through the `method` parameter:

### Backend Characteristics

| Backend | Function | Default Batch Size | Parallelism | Use Case |
|---------|----------|--------------------|-------------|----------|
| **HuggingFace** | `generate_hf()` | 1 | Sequential | Local development |
| **vLLM** | `generate_vllm()` | 28 | Multi-worker | Production, batch processing |

The vLLM backend is the default [README.md:138-138]() and recommended option for production use due to its superior throughput. The HuggingFace backend is simpler for local testing but requires the `[hf]` extra [README.md:105-106]().

**Example CLI usage:**

```bash
# Local HuggingFace inference
chandra input.pdf ./output --method hf

# vLLM server inference (default)
chandra input.pdf ./output --method vllm
```

**Sources:** [README.md:130-145](), [chandra/model/__init__.py:12-85]()

---

## Configuration System

All deployment modes use the centralized configuration system defined in [chandra/settings.py:10-50](), which supports environment variables via `pydantic-settings`.

### Configuration Flow

```mermaid
graph LR
    EnvVars["Environment Variables<br/>Highest Priority"]
    Defaults["Default Values<br/>settings.py"]
    
    Settings["Settings Class<br/>BaseSettings"]
    
    EnvVars --> Settings
    Defaults --> Settings
    
    Settings --> ModelConfig["Model Config<br/>MODEL_CHECKPOINT<br/>TORCH_DEVICE"]
    Settings --> VLLMConfig["vLLM Config<br/>VLLM_API_BASE<br/>VLLM_MODEL_NAME"]
    Settings --> ImageConfig["Image Config<br/>IMAGE_DPI<br/>BBOX_SCALE"]
    
    ModelConfig -.-> HFBackend["generate_hf()"]
    VLLMConfig -.-> VLLMBackend["generate_vllm()"]
    ImageConfig -.-> InputProc["chandra/input.py<br/>load_file()"]
```

**Key Configuration Variables:**

| Variable | Purpose | Default |
|----------|---------|---------|
| `MODEL_CHECKPOINT` | HuggingFace model path | `datalab-to/chandra` |
| `VLLM_API_BASE` | vLLM server endpoint | `http://localhost:8000/v1` |
| `VLLM_MODEL_NAME` | Model name for vLLM | `chandra` |
| `IMAGE_DPI` | DPI for PDF rendering | `200` |

**Sources:** [chandra/settings.py:10-50](), [README.md:146-159]()

---

## Deployment Mode Selection Guide

### When to Use Local Development

- **Scenario:** Single documents, development, testing.
- **Setup:** `pip install chandra-ocr[hf]`.
- **Command:** `chandra input.pdf ./output --method hf`.
- **Requirements:** GPU with 16GB+ VRAM, Flash Attention recommended [README.md:112-113]().

See [Local Development](#8.1) for detailed setup instructions.

### When to Use Production vLLM

- **Scenario:** Batch processing, high throughput, production workloads.
- **Setup:** `chandra_vllm` to launch Docker container [chandra/scripts/vllm.py:64-96]().
- **Command:** `chandra input.pdf ./output --method vllm`.
- **Requirements:** Docker, NVIDIA GPU (H100, A100, etc.) [chandra/scripts/vllm.py:15-26]().
- **Advantages:** Prefix caching [chandra/scripts/vllm.py:91-91](), automatic VRAM-based parameter scaling [chandra/scripts/vllm.py:29-43]().

See [Production with vLLM](#8.2) for deployment instructions.

### When to Use Hosted API

- **Scenario:** Production without infrastructure management.
- **Setup:** Hosted API at [datalab.to](https://www.datalab.to/).
- **Advantages:** Faster, more accurate, no infrastructure maintenance [README.md:38-41]().

See [Hosted API](#8.3) for service details.

---

## Infrastructure Requirements

### Local Development Infrastructure

- **Python:** 3.11 or higher.
- **GPU:** NVIDIA GPU with 16GB+ VRAM.
- **Storage:** Space for model weights (~15-20GB).

**Sources:** [README.md:97-113]()

### Production vLLM Infrastructure

- **Container Runtime:** Docker with NVIDIA runtime [chandra/scripts/vllm.py:68-69]().
- **GPU:** Supported GPUs include H100 (80GB), A100 (40/80GB), L40S (48GB), 3090/4090 (24GB) [chandra/scripts/vllm.py:15-26]().
- **Network:** Port 8000 for API access [chandra/scripts/vllm.py:74-74]().

The `chandra_vllm` script automatically calculates optimal `max-num-batched-tokens` and `max-num-seqs` based on the detected or specified GPU VRAM [chandra/scripts/vllm.py:29-43]().

**Sources:** [chandra/scripts/vllm.py:10-43](), [README.md:162-168]()

---

