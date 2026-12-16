<!-- source: DeepWiki mcp.deepwiki.com · repo fishaudio/fish-speech · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- docs/README.ja.md
- docs/en/index.md
- docs/zh/index.md

</details>



## Purpose and Scope

Fish Audio S2 is a state-of-the-art text-to-speech (TTS) system that generates natural, emotionally expressive speech from text input. This page provides a high-level overview of the system architecture, key features, and capabilities. For detailed information about specific subsystems, refer to the following pages:

- System architecture details: [System Architecture](#1.1)
- Installation instructions: [Installation and Setup](#2)
- Core model components: [Core Components](#3)
- Usage guides: [Usage Guide](#4)
- User interfaces: [User Interfaces](#5)
- Advanced features: [Advanced Topics](#6)

**Sources:** [README.md:1-194](), [docs/en/index.md:1-192]()

## What is Fish Audio S2?

Fish Audio S2 is a neural text-to-speech system developed by Fish Audio that combines a Dual-Autoregressive transformer architecture with reinforcement learning alignment to produce high-quality speech synthesis. The system was trained on over 10 million hours of audio data across more than 80 languages and achieves state-of-the-art performance on multiple benchmarks, including Seed-TTS Eval and EmergentTTS-Eval. [README.md:73-81](), [docs/zh/index.md:71-78]()

Key technical characteristics:
- **Model Size:** 4B parameters (Slow AR) + 400M parameters (Fast AR) [README.md:86-88](), [README.md:120-122]()
- **Training Data:** 10M+ hours, 80+ languages [README.md:76-77]()
- **Audio Codec:** 10-codebook RVQ at ~21 Hz frame rate [README.md:118-122]()
- **Alignment:** Group Relative Policy Optimization (GRPO) [README.md:126-130]()

**Sources:** [README.md:73-89](), [docs/zh/index.md:71-86]()

## System Architecture Overview

The following diagram bridges the high-level system concepts with the specific code entities found in the repository.

```mermaid
graph TB
    subgraph "User Interfaces & Entry Points"
        CLI["Command Line Tools<br/>tools/llama/generate.py"]
        WebUI["Gradio WebUI<br/>tools/webui.py"]
        API["REST API Server<br/>tools/api_server.py"]
    end
    
    subgraph "Core Model Space"
        DualAR["DualARTransformer<br/>fish_speech/models/text2semantic/"]
        SlowAR["Slow AR Path<br/>Predicts Semantic Codebook 0"]
        FastAR["Fast AR Path<br/>Predicts Residual Codebooks 1-9"]
        DualAR --> SlowAR
        DualAR --> FastAR
    end
    
    subgraph "Acoustic & Text Space"
        Tokenizer["FishTokenizer<br/>fish_speech/tokenizer.py"]
        DAC["VQGAN / DAC Codec<br/>fish_speech/models/vqgan/"]
    end
    
    subgraph "Data & Persistence"
        Checkpoints["checkpoints/<br/>Model Weights"]
        References["references/<br/>Voice Samples"]
        Dataset["VQGANDataset / Protobuf Shards<br/>tools/llama/build_dataset.py"]
    end
    
    CLI --> Tokenizer
    WebUI --> Tokenizer
    API --> Tokenizer
    
    Tokenizer --> DualAR
    DualAR --> DAC
    
    DualAR -.loads.-> Checkpoints
    DAC -.loads.-> Checkpoints
    WebUI -.reads.-> References
    Dataset -.trains.-> DualAR
```

**System Architecture Diagram**

The system consists of three main layers:

1. **User Interfaces:** Command-line tools (`tools/llama/generate.py`), Gradio WebUI (`tools/webui.py`), and REST API server (`tools/api_server.py`).
2. **Core Models:** The `DualARTransformer` architecture with asymmetric Slow AR (4B params) and Fast AR (400M params) paths. [README.md:118-124]()
3. **Supporting Components:** `FishTokenizer` for tiktoken-based processing and the VQGAN/DAC audio codec for waveform synthesis. [README.md:118-122]()

**Sources:** [README.md:113-124](), [docs/en/index.md:111-118]()

## Core Components

| Component | Location | Purpose |
|-----------|----------|---------|
| `DualARTransformer` | `fish_speech/models/text2semantic/` | Main text-to-semantic model with dual autoregressive architecture. |
| `FishTokenizer` | `fish_speech/tokenizer.py` | Text tokenization using tiktoken-based encoding. |
| `VQGAN` / `DAC` | `fish_speech/models/vqgan/` | 10-codebook VQ-GAN encoder/decoder for audio synthesis. |
| `ModelManager` | `tools/api_server.py` | Model loading and lifecycle management for the API. |
| `TTSInferenceEngine` | `tools/api_server.py` | Orchestrates the inference pipeline from text to audio. |

**Sources:** [README.md:113-128](), [docs/zh/index.md:111-118]()

## Key Features

### Dual-Autoregressive Architecture

The generation process is split into two stages to optimize for both semantic coherence and acoustic fidelity.

```mermaid
graph LR
    Input["Text + Tags"] --> SlowAR["Slow AR<br/>Time Axis<br/>Semantic Tokens"]
    SlowAR --> FastAR["Fast AR<br/>Depth Axis<br/>Acoustic Tokens"]
    FastAR --> DAC_Dec["DAC Decoder<br/>Waveform"]
```

**Dual-AR Generation Pipeline**

- **Slow AR:** Operates along the time axis to predict the primary semantic codebook autoregressively. [README.md:120-121]()
- **Fast AR:** Generates the remaining 9 residual codebooks at each timestep for fine-grained acoustic details. [README.md:121-122]()

For details, see [System Architecture](#1.1).

**Sources:** [README.md:116-124](), [docs/en/index.md:111-118]()

### Fine-Grained Inline Control

Fish Audio S2 Pro supports unprecedented control over prosody and emotion via natural language tags embedded directly in text. [README.md:109-115]()

- **15,000+ Unique Tags:** Supports free-form text like `[whisper in small voice]` or `[professional broadcast tone]`. [README.md:112-114]()
- **Sub-word Level Control:** Instructions can be placed precisely at any position in the text. [README.md:78-80]()

**Sources:** [README.md:109-115](), [docs/zh/index.md:107-110]()

### Reinforcement Learning Alignment

The model utilizes **Group Relative Policy Optimization (GRPO)** for post-training alignment. [README.md:126-130]()

- **Reward Models:** Uses the same models that filtered the training data to ensure objective consistency. [README.md:127-128]()
- **Multi-dimensional Signals:** Rewards are based on semantic accuracy, instruction adherence, acoustic preference, and timbre similarity. [README.md:129-130]()

**Sources:** [README.md:126-130](), [docs/en/index.md:120-122]()

### Production Streaming via SGLang

Fish Audio S2 is structurally isomorphic to standard LLMs, allowing it to leverage **SGLang** for production-grade serving. [README.md:131-139]()

- **Optimizations:** Supports continuous batching, paged KV cache, and CUDA Graph Replay. [README.md:133-134]()
- **Performance:** Achieves a Real-Time Factor (RTF) of 0.195 and throughput of 3,000+ acoustic tokens/s on an H200 GPU. [README.md:136-138]()

**Sources:** [README.md:131-139](), [docs/zh/index.md:124-132]()

## Model Variants

| Model | Parameters | Availability | Description |
|-------|-----------|--------------|-------------|
| **S2-Pro** | 4B | [HuggingFace](https://huggingface.co/fishaudio/s2-pro) | Flagship model with maximum quality, stability, and multilingual support. |

**Sources:** [README.md:82-88](), [docs/zh/index.md:80-86]()

## Benchmark Performance

Fish Audio S2 achieves state-of-the-art results across several competitive benchmarks. [README.md:90-103]()

| Benchmark | Fish Audio S2 | Result Type |
|-----------|---------------|-------------|
| Seed-TTS Eval (CN) | **0.54%** | WER (Lower is better) |
| Seed-TTS Eval (EN) | **0.99%** | WER (Lower is better) |
| Audio Turing Test | **0.515** | Posterior Mean |
| EmergentTTS-Eval | **81.88%** | Win Rate |

**Sources:** [README.md:90-103](), [docs/en/index.md:88-101]()

## Repository Structure

```mermaid
graph TB
    Root["/"]
    
    FishSpeech["fish_speech/<br/>Core Logic"]
    Tools["tools/<br/>Scripts & Preprocessing"]
    Docs["docs/<br/>Multilingual Documentation"]
    
    FishSpeech --> Models["models/<br/>DualARTransformer, DAC"]
    FishSpeech --> Configs["configs/<br/>Training YAMLs"]
    
    Tools --> Preproc["vqgan/extract_vq.py<br/>llama/build_dataset.py"]
    Tools --> Serving["api_server.py<br/>webui.py"]
```

**Repository Directory Structure**

- **`fish_speech/`**: Core library containing model definitions and tokenizers. [fish_speech/models/text2semantic/]()
- **`tools/`**: Utilities for dataset preparation (`build_dataset.py`), feature extraction (`extract_vq.py`), and inference. [tools/llama/build_dataset.py](), [tools/vqgan/extract_vq.py]()
- **`checkpoints/`**: Directory for storing downloaded model weights (e.g., S2-Pro). [README.md:86-88]()

**Sources:** Inferred from file paths and repository organization.

## Technical Reports and Citations

The system is documented in the following technical reports:

1. **Fish-Speech v1.4** (2024): Foundational multilingual TTS approach. [README.md:174-182]()
2. **Fish Audio S2 Technical Report** (2026): Current architecture and GRPO alignment. [README.md:184-192]()

**Sources:** [README.md:172-193](), [docs/en/index.md:170-191]()

---

