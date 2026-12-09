<!-- source: DeepWiki mcp.deepwiki.com · repo lucidrains/audiolm-pytorch · page 1 Overview · fetched 2026-12-09 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-publish.yml](.github/workflows/python-publish.yml)
- [README.md](README.md)
- [audiolm_pytorch/__init__.py](audiolm_pytorch/__init__.py)
- [audiolm_pytorch/version.py](audiolm_pytorch/version.py)
- [setup.py](setup.py)

</details>



This document introduces the audiolm-pytorch repository, a PyTorch implementation of AudioLM - a language modeling approach to audio generation developed by Google Research. The repository provides a comprehensive framework for generating high-quality audio using hierarchical transformer models.

## Purpose and Scope

AudioLM applies language modeling principles to audio generation by treating audio as a sequence of discrete tokens that can be generated autoregressively. The audiolm-pytorch implementation enables:

- Unconditional audio generation
- Audio generation from audio prompts
- Text-to-audio generation (extending beyond the original AudioLM paper)
- Complete training infrastructure for all system components

This overview introduces the main components and architecture of the system. For details about specific components, refer to the [Architecture](#2) page and its subpages on the [Core AudioLM Model](#2.1), [Audio Codecs](#2.2), and [Feature Extractors](#2.3).

## System Architecture

The AudioLM system consists of multiple specialized components that work together in a hierarchical generation pipeline:

```mermaid
graph TD
    subgraph "Core Components"
        AudioLM["AudioLM Class"] --> |uses| SemT["SemanticTransformer"]
        AudioLM --> |uses| CoarseT["CoarseTransformer"]
        AudioLM --> |uses| FineT["FineTransformer"]
        AudioLM --> |uses| Codec["SoundStream/EncodecWrapper"]
        AudioLM --> |uses| FeatureExt["HubertWithKmeans/FairseqVQWav2Vec"]
    end
    
    subgraph "Training Infrastructure"
        STrain["SoundStreamTrainer"] --> |trains| Codec
        SemTrain["SemanticTransformerTrainer"] --> |trains| SemT
        CoarseTrain["CoarseTransformerTrainer"] --> |trains| CoarseT
        FineTrain["FineTransformerTrainer"] --> |trains| FineT
    end
    
    subgraph "Text Conditioning"
        T5Encoder["T5 Text Encoder"] --> |conditions| SemT
        T5Encoder --> |conditions| CoarseT
        T5Encoder --> |conditions| FineT
    end
```

Sources:
- [audiolm_pytorch/__init__.py:8-20]()
- [README.md:3-10]()
- [README.md:255-270]()

## Hierarchical Audio Generation Pipeline

AudioLM generates audio through three progressive levels of representation, organized in a hierarchical manner:

```mermaid
flowchart LR
    Audio["Raw Audio"] --> FeatureExtractor["HubertWithKmeans/VQWav2Vec"]
    Audio --> Codec["SoundStream/Encodec"]
    
    FeatureExtractor --> SemTokens["Semantic Tokens"]
    SemTokens --> SemTransformer["SemanticTransformer"]
    
    subgraph "Generation Process"
        direction TB
        Text["Optional Text"] --> TextEncoder["T5 Encoder"]
        TextEncoder --> |conditions| SemTransformer
        SemTransformer --> GenSemTokens["Generated Semantic Tokens"]
        GenSemTokens --> CoarseTransformer
        TextEncoder --> |conditions| CoarseTransformer
        CoarseTransformer --> CoarseTokens["Coarse Acoustic Tokens"]
        CoarseTokens --> FineTransformer
        TextEncoder --> |conditions| FineTransformer
        FineTransformer --> FineTokens["Fine Acoustic Tokens"]
    end
    
    FineTokens --> Decoder["Codec Decoder"]
    Decoder --> GeneratedAudio["Generated Audio"]
```

1. **Semantic Level**: The `SemanticTransformer` generates tokens that capture high-level content and meaning.
2. **Coarse Level**: The `CoarseTransformer` uses semantic tokens to generate coarse acoustic tokens that model the overall acoustic structure.
3. **Fine Level**: The `FineTransformer` uses coarse tokens to generate fine acoustic tokens that add acoustic details.

The final tokens are decoded back into audio using the codec's decoder.

Sources:
- [README.md:255-277]()
- [audiolm_pytorch/__init__.py:8-20]()

## Key Components

### AudioLM

The `AudioLM` class is the main orchestration component that integrates all other parts of the system into a unified interface for audio generation.

```mermaid
classDiagram
    class AudioLM {
        +wav2vec: Feature extractor
        +codec: Audio codec
        +semantic_transformer: Transformer
        +coarse_transformer: Transformer
        +fine_transformer: Transformer
        +audio_conditioner: Optional
        +forward()
        +device()
    }
    
    AudioLM --> SemanticTransformer
    AudioLM --> CoarseTransformer
    AudioLM --> FineTransformer
    AudioLM --> SoundStream
    AudioLM --> HubertWithKmeans
```

The `AudioLM` class can generate audio from scratch, from an audio prompt, or conditioned on text input.

Sources:
- [audiolm_pytorch/__init__.py:8]()
- [README.md:255-277]()

### Audio Codecs

The system supports two audio codecs for converting between raw audio and discrete tokens:

1. **SoundStream**: A neural audio codec with encoder, decoder, and vector quantization components. The repository includes a MIT-licensed implementation.

2. **EncodecWrapper**: A wrapper for Facebook's Encodec neural audio codec, providing the same interface as SoundStream.

Sources:
- [audiolm_pytorch/__init__.py:9-10]()
- [README.md:11]()
- [README.md:53-114]()

### Feature Extractors

Two feature extractors are supported:

1. **HubertWithKmeans**: Uses the HuBERT model with K-means clustering to extract semantic tokens from audio.
2. **FairseqVQWav2Vec**: Uses the VQ-Wav2Vec model to extract semantic tokens from audio.

Sources:
- [audiolm_pytorch/__init__.py:15-16]()
- [README.md:158-164]()

### Transformer Models

Three transformer models form the core of the audio generation process:

| Transformer | Purpose | Wrapper |
|-------------|---------|---------|
| `SemanticTransformer` | Generates semantic tokens | `SemanticTransformerWrapper` |
| `CoarseTransformer` | Generates coarse acoustic tokens | `CoarseTransformerWrapper` |
| `FineTransformer` | Generates fine acoustic tokens | `FineTransformerWrapper` |

Each transformer has a corresponding wrapper class that handles additional processing specific to its level.

Sources:
- [audiolm_pytorch/__init__.py:12-13]()
- [README.md:156-252]()

## Training Infrastructure

The repository provides dedicated trainer classes for each component:

```mermaid
graph TD
    subgraph "Training Pipeline"
        SoundStreamTrainer --> |trains| SoundStream
        SemanticTransformerTrainer --> |trains| SemanticTransformer
        CoarseTransformerTrainer --> |trains| CoarseTransformer
        FineTransformerTrainer --> |trains| FineTransformer
    end
    
    subgraph "Training Features"
        Accelerate["🤗 Accelerate"] --> |enables multi-GPU| Trainers["All Trainers"]
        WandB["Weights & Biases"] --> |tracks experiments| Trainers
        GradAccum["Gradient Accumulation"] --> |effective batch size| Trainers
        Checkpointing["Checkpoint Saving/Loading"] --> Trainers
    end
```

The training infrastructure supports multi-GPU training through Hugging Face's Accelerate library and experiment tracking with Weights & Biases.

Sources:
- [audiolm_pytorch/__init__.py:18]()
- [README.md:134-148]()
- [README.md:345-358]()

## Text Conditioning

The system extends AudioLM by supporting text conditioning, enabling text-to-audio generation capabilities. This uses a T5 text encoder to condition each transformer through either cross-attention or self-attention prefix conditioning.

This capability makes the system functionally similar to VALL-E (a text-to-speech model), which follows a comparable architecture.

Sources:
- [README.md:7-8]()
- [README.md:279-342]()

## Installation and Version

The current version is 2.4.0. The package can be installed via pip:

```bash
pip install audiolm-pytorch
```

Key dependencies include:
- PyTorch (>=2.1)
- Torchaudio
- Hugging Face Transformers and Accelerate
- Encodec
- Fairseq
- vector-quantize-pytorch

Sources:
- [audiolm_pytorch/version.py:1]()
- [setup.py:4-49]()
- [README.md:45-49]()

For detailed information about using the system for training and generation, refer to the [Installation and Usage](#4) page and its subpages on [Training Models](#4.1) and [Generating Audio](#4.2).

---

