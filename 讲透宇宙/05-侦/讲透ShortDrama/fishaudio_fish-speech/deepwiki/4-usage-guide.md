<!-- source: DeepWiki mcp.deepwiki.com · repo fishaudio/fish-speech · page 4 Usage Guide · fetched 2026-11-12 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/en/inference.md
- docs/ja/inference.md
- docs/ko/inference.md
- docs/pt/inference.md
- docs/zh/inference.md
- inference.ipynb
- mkdocs.yml
- pyproject.toml
- uv.lock

</details>



This document provides practical instructions for using the Fish Speech TTS system across its various interfaces and deployment methods. It covers the complete workflow from model setup to audio generation, data preparation, and model fine-tuning.

For detailed information about installing dependencies and setting up the environment, see [Installation and Setup](#2). For specific interface documentation, see [User Interfaces](#5).

## Usage Methods Overview

Fish Speech supports multiple usage patterns designed for different scenarios and technical requirements. The system bridges natural language processing with specialized code entities for audio synthesis.

### System Workflow Diagram
This diagram illustrates the relationship between user-facing scripts and the underlying model components.

```mermaid
graph TB
    User["User Input<br/>Text + Reference Audio"] --> CLI["Command Line Interface<br/>3-Step Process"]
    User --> WebUI["Web Interfaces<br/>Gradio / Awesome WebUI"]
    User --> API["HTTP API Server<br/>tools/api_server.py"]
    
    CLI --> T2S_Inf["fish_speech.models.text2semantic.inference"]
    CLI --> DAC_Inf["fish_speech.models.dac.inference"]
    
    WebUI --> ModelMgr["ModelManager<br/>tools/api_server.py"]
    API --> ModelMgr
    
    ModelMgr --> Checkpoints["checkpoints/s2-pro/"]
    T2S_Inf --> Checkpoints
    DAC_Inf --> Checkpoints
    
    T2S_Inf --> SemanticCodes["codes_N.npy files"]
    SemanticCodes --> DAC_Inf
    DAC_Inf --> AudioOut["fake.wav output"]
```

**Sources:** [docs/en/inference.md:1-98](), [docs/zh/inference.md:1-98](), [tools/api_server.py]()

## Model Checkpoints and Setup

### Required Model Files

The system requires downloading model weights before use. Common variants include `s2-pro` and `openaudio-s1-mini` [inference.ipynb:64-64]().

```bash
hf download fishaudio/s2-pro --local-dir checkpoints/s2-pro
```

| File | Purpose | Location |
|------|---------|----------|
| `model.pth` | Text-to-semantic LLaMA model weights | `checkpoints/s2-pro/model.pth` |
| `codec.pth` | VQ-GAN audio codec weights | `checkpoints/s2-pro/codec.pth` |
| Config files | Model architecture definitions | `checkpoints/s2-pro/` |

### Hardware Requirements

- **VRAM:** At least 24GB recommended for inference [docs/en/inference.md:3-3]().
- **Acceleration:** Use `sglang` for optimized inference or the `--compile` flag for CUDA kernel fusion to achieve up to 10x speedup [docs/en/inference.md:41-42](), [inference.ipynb:73-73]().
- **Precision:** Use `--half` for GPUs that do not support `bf16` [docs/en/inference.md:45-45]().

**Sources:** [docs/en/inference.md:1-12](), [docs/zh/inference.md:1-12](), [inference.ipynb:51-66]()

## Running Inference

Inference can be performed via the Command Line Interface (CLI) in a three-step pipeline or through user-friendly Web interfaces.

### Command Line Interface (CLI)
The CLI workflow exposes the internal model architecture:
1.  **VQ Extraction:** Convert reference audio to VQ tokens using `fish_speech/models/dac/inference.py` [docs/en/inference.md:21-24]().
2.  **Semantic Generation:** Generate semantic tokens from text using `fish_speech/models/text2semantic/inference.py` [docs/en/inference.md:31-36]().
3.  **Audio Decoding:** Synthesize final audio from semantic tokens using the DAC model again [docs/en/inference.md:50-52]().

### Web Interfaces
- **Gradio WebUI:** Legacy interface for compatibility, launched via `tools/run_webui.py` [docs/en/inference.md:58-64]().
- **Awesome WebUI:** Modern TypeScript/React interface. Requires building with `npm` and running `tools/api_server.py` as the backend [docs/en/inference.md:66-98]().

For a step-by-step guide, see [Running Inference](#4.1).

**Sources:** [docs/en/inference.md:13-98](), [docs/zh/inference.md:13-98](), [inference.ipynb:96-191]()

## Training and Fine-tuning

Fish Speech supports fine-tuning the LLaMA (text-to-semantic) component to improve performance on specific datasets or speaker patterns.

### Fine-tuning Workflow
1.  **Configuration:** Uses Lightning configuration files such as `text2semantic_finetune.yaml`.
2.  **Efficiency:** Supports LoRA fine-tuning for memory efficiency via configurations like `r_8_alpha_16.yaml`.
3.  **Post-Processing:** LoRA weights are typically merged back into base weights before production deployment.

For details on optimizer setup and reinforcement learning alignment (GRPO), see [Training and Fine-tuning](#4.2).

**Sources:** [pyproject.toml:21-22](), [pyproject.toml:34-34]()

## Data Preparation

Preparing high-quality data is critical for successful training. The workflow involves organizing audio, extracting features, and packing them into efficient formats.

### Preparation Pipeline
The following diagram maps the data processing stages to the specific scripts responsible for execution.

```mermaid
flowchart LR
    Audio["Audio Files<br/>(.wav, .mp3, .flac)"] --> Norm["Loudness Norm<br/>fish-audio-preprocess"]
    Norm --> VQ["VQ Extraction<br/>extract_vq.py"]
    VQ --> NPY[".npy Files"]
    NPY --> Pack["Protobuf Packing<br/>build_dataset.py"]
    Labels[".lab Transcription"] --> Pack
    Pack --> Protos[".protos Shards"]

    subgraph Scripts ["Code Entity Space"]
        VQ_Script["tools/vqgan/extract_vq.py"]
        Build_Script["tools/llama/build_dataset.py"]
    end

    VQ -.-> VQ_Script
    Pack -.-> Build_Script
```

### Key Tools
- **`extract_vq.py`**: Batch processes audio folders to extract VQ tokens into `.npy` files.
- **`build_dataset.py`**: Combines `.npy` features and `.lab` text files into serialized protobuf shards (`.protos`) for training.
- **`create_train_split.py`**: Handles dataset splitting into training and validation sets.

For detailed data organization and cleaning steps, see [Data Preparation](#4.3).

**Sources:** [pyproject.toml:16-20](), [pyproject.toml:45-46](), [tool.setuptools:127-128]()

---

