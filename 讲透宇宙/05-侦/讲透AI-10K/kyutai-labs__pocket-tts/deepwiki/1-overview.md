<!-- source: DeepWiki mcp.deepwiki.com · repo kyutai-labs/pocket-tts · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/gh-pages.yml](.github/workflows/gh-pages.yml)
- [README.md](README.md)
- [docs/API Reference/Reference/tts_model.md](docs/API Reference/Reference/tts_model.md)
- [docs/index.md](docs/index.md)
- [docs/mascot.png](docs/mascot.png)
- [mkdocs.yml](mkdocs.yml)
- [pocket_tts/default_parameters.py](pocket_tts/default_parameters.py)
- [pocket_tts/models/tts_model.py](pocket_tts/models/tts_model.py)
- [tests/test_teacher_force_previous_chunk.py](tests/test_teacher_force_previous_chunk.py)

</details>



## Purpose and Scope

This document provides a high-level introduction to Pocket TTS, explaining its core purpose as a lightweight, CPU-optimized text-to-speech system, key features, high-level architecture, and repository organization. 

As a parent page, this overview provides a macroscopic view of the codebase. For minimal installation and basic usage examples, see [Quick Start](#1.1). For detailed architectural deep-dives into the dual-model design and streaming pipeline, see [System Architecture](#1.2).

**Sources:** [README.md:1-28](), [pocket_tts/models/tts_model.py:47-83]()

## What is Pocket TTS?

Pocket TTS is a lightweight text-to-speech (TTS) application designed to run efficiently on standard CPU hardware without requiring GPUs or external web APIs [README.md:5-6](). The system generates natural-sounding speech from text input using a compact neural network architecture (around 100 million parameters for standard models, with smaller English variants down to 1.9M parameters) optimized for real-time performance on restricted compute budgets [README.md:18-30]().

The core design centers around two cooperating neural models:
- **`FlowLMModel`**: Generates latent audio sequences autoregressively from text tokens and voice conditioning [pocket_tts/models/flow_lm.py:1-40]().
- **`MimiModel`**: A neural audio codec that handles encoding audio prompts into latents and decoding generated latents back into 24 kHz PCM audio waveforms [pocket_tts/models/mimi.py:1-40]().

The system supports zero-shot voice cloning from audio prompts, streaming audio generation with ~200ms first-chunk latency, and arbitrary-length text processing via intelligent sentence chunking [README.md:27-34]().

**Sources:** [README.md:5-36](), [pocket_tts/models/tts_model.py:84-135]()

## Key Technical Characteristics

| Characteristic | Value/Description |
|---------------|-------------------|
| Model Size | ~100M parameters (English variants down to 1.9M) |
| CPU Utilization | Optimized for low-core usage (~2 CPU cores) |
| Sample Rate | 24 kHz mono [pocket_tts/models/tts_model.py:133-134]() |
| First Audio Latency | ~200ms |
| Real-Time Factor | ~6x real-time on Apple M4 CPU (up to 25x on smaller variants) |
| Language Support | English, French, German, Portuguese, Italian, Spanish, Dutch [README.md:33]() |
| Voice Cloning | Supported via audio prompts or exported safetensors |
| Python Support | Python 3.10 through 3.14 with PyTorch 2.5+ (CPU version) [README.md:8]() |

**Sources:** [README.md:8-36](), [pocket_tts/models/tts_model.py:133-134]()

## High-Level Architecture

### System Component Diagram (Code Entities)

```mermaid
graph TB
    subgraph EntryPoints["User Entry Points"]
        CLI["CLI Commands<br/>pocket_tts/main.py"]
        WebUI["Web Interface<br/>pocket_tts/main.py:serve"]
        PythonAPI["Python API<br/>pocket_tts.TTSModel"]
    end
    
    subgraph CoreLayer["Core Orchestration Layer"]
        TTS["TTSModel<br/>pocket_tts/models/tts_model.py"]
    end
    
    subgraph ModelLayer["Neural Network Models"]
        FlowLM["FlowLMModel<br/>pocket_tts/models/flow_lm.py"]
        Mimi["MimiModel<br/>pocket_tts/models/mimi.py"]
        
        FlowLM --> Conditioner["LUTConditioner<br/>pocket_tts/conditioners/base.py"]
        FlowLM --> Trans["StreamingTransformer<br/>pocket_tts/modules/streaming_transformer.py"]
        
        Mimi --> Enc["SEANetEncoder<br/>pocket_tts/modules/seanet.py"]
        Mimi --> Dec["SEANetDecoder<br/>pocket_tts/modules/seanet.py"]
    end
    
    CLI --> TTS
    WebUI --> TTS
    PythonAPI --> TTS
    
    TTS --> FlowLM
    TTS --> Mimi
```

**Sources:** [pocket_tts/models/tts_model.py:84-166](), [pocket_tts/models/flow_lm.py:1-50](), [pocket_tts/models/mimi.py:1-50]()

The `TTSModel` class ([pocket_tts/models/tts_model.py:84-166]()) serves as the central orchestrator for all generation pipelines. Whether invoked via the CLI, the FastAPI web server, or directly through the Python API, requests flow through `TTSModel` to coordinate text tokenization, autoregressive latent sampling, and neural audio decoding. For a detailed breakdown of the internal streaming pipeline and dual-model interactions, see [System Architecture](#1.2).

**Sources:** [pocket_tts/models/tts_model.py:84-166]()

## Repository Layout

The Pocket TTS repository is organized into distinct subprojects separating inference, training, standalone execution, and documentation:

```mermaid
graph TB
    subgraph Root["pocket-tts repository"]
        Pkg["pocket_tts/<br/>Main Python package"]
        Training["training/<br/>CALM training & distillation pipeline"]
        Rust["rust/<br/>Standalone Rust CLI and server port"]
        Docs["docs/<br/>MkDocs Material documentation"]
    end
    
    subgraph PkgContents["pocket_tts/ Layout"]
        PkgModels["models/<br/>tts_model.py, flow_lm.py, mimi.py"]
        PkgModules["modules/<br/>streaming_transformer.py, seanet.py"]
        PkgData["data/<br/>audio.py, audio_utils.py"]
        PkgUtils["utils/<br/>utils.py, config.py, weights_loading.py"]
    end
    
    Pkg --> PkgModels
    Pkg --> PkgModules
    Pkg --> PkgData
    Pkg --> PkgUtils
```

- **`pocket_tts/`**: The core Python package containing model definitions ([pocket_tts/models/]()], neural building blocks ([pocket_tts/modules/]()), audio utilities ([pocket_tts/data/]()), and configuration managers ([pocket_tts/utils/]()).
- **`training/`**: Contains the training pipeline, data loading manifests, distillation recipes, and evaluation scripts for training custom Pocket TTS models.
- **`rust/`**: A standalone Rust implementation of the CLI and inference engine, enabling text-to-speech execution without a Python runtime.
- **`docs/`**: MkDocs configuration and Markdown source files for generating the official documentation site.

**Sources:** [README.md:20](), [pocket_tts/models/tts_model.py:31-55]()

## Next Steps

- For installation instructions and quick usage examples, see [Quick Start](#1.1).
- For a deep dive into the dual-model architecture and streaming data flow, see [System Architecture](#1.2).
- For command-line usage options, see [Command-Line Interface](#2).

**Sources:** [README.md:43-97]()

---

