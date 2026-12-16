<!-- source: DeepWiki mcp.deepwiki.com · repo Liquid4All/liquid-audio · page 1 Overview · fetched 2026-11-26 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [src/liquid_audio/__init__.py](src/liquid_audio/__init__.py)

</details>



## Purpose and Scope

This document provides a high-level overview of the LFM2-Audio repository, which implements **LFM2-Audio-1.5B**, Liquid AI's first end-to-end audio foundation model. Built with the lightweight [LFM2](https://huggingface.co/LiquidAI/LFM2-1.2B) backbone, the system is designed for low-latency, real-time speech-to-speech interactions without sacrificing quality [README.md:1-6]().

The repository provides tools for multi-modal chat, Automatic Speech Recognition (ASR), and Text-to-Speech (TTS). It supports two distinct generation modes: **interleaved** for real-time flow and **sequential** for modality-specific tasks [README.md:5-6](). For detailed setup and usage, see [Installation and Setup](#1.1) and [Quick Start Guide](#1.2).

Sources: [README.md:1-6](), [src/liquid_audio/__init__.py:1-6]()

## System Architecture

The LFM2-Audio system integrates a language model backbone with specialized audio encoders and decoders.

### High-Level Component Architecture

```mermaid
graph TB
    subgraph "Core Interface"
        LFM2AudioModel["LFM2AudioModel<br/>(src/liquid_audio/model/lfm2_audio.py)"]
        LFM2AudioProcessor["LFM2AudioProcessor<br/>(src/liquid_audio/processor.py)"]
        ChatState["ChatState<br/>(src/liquid_audio/processor.py)"]
    end
    
    subgraph "Audio Processing Pipeline"
        ConformerEncoder["ConformerEncoder<br/>(Audio Feature Extraction)"]
        LFM2AudioDetokenizer["LFM2AudioDetokenizer<br/>(Audio Reconstruction)"]
        MimiCodec["Mimi Codec<br/>(8 Codebooks)"]
    end
    
    subgraph "Generation Logic"
        InterleavedGen["generate_interleaved()"]
        SequentialGen["generate_sequential()"]
    end
    
    subgraph "Demo & Apps"
        GradioDemo["liquid-audio-demo<br/>(src/liquid_audio/demo/chat.py)"]
        FastRTC["FastRTC / WebRTC"]
    end
    
    %% Relationships
    ChatState --> LFM2AudioProcessor
    LFM2AudioProcessor --> LFM2AudioModel
    LFM2AudioModel --> InterleavedGen
    LFM2AudioModel --> SequentialGen
    
    %% Audio flow
    LFM2AudioProcessor --> ConformerEncoder
    LFM2AudioModel --> LFM2AudioDetokenizer
    LFM2AudioDetokenizer --> MimiCodec
    
    %% Demo
    GradioDemo --> LFM2AudioModel
    GradioDemo --> FastRTC
```

Sources: [README.md:18-30](), [src/liquid_audio/__init__.py:1-6](), [pyproject.toml:30-35]()

### Data Flow and Token Processing

The system bridges natural language and audio signals by representing them as discrete tokens or continuous features within a shared embedding space.

```mermaid
graph LR
    subgraph "Inputs"
        Wav["Raw Audio<br/>(Waveform)"]
        Txt["Raw Text<br/>(String)"]
    end
    
    subgraph "LFM2AudioProcessor"
        LogMel["Log-mel Features"]
        TextTokens["Text Tokens"]
    end
    
    subgraph "LFM2AudioModel"
        Backbone["LFM2 Backbone<br/>(1.2B)"]
        AudioOut["Audio Tokens<br/>(8-entry Tensors)"]
        TextOut["Text Tokens<br/>(1-entry Tensors)"]
    end
    
    subgraph "Outputs"
        LFM2Detok["LFM2AudioDetokenizer<br/>(decode)"]
        FinalWav["Waveform<br/>(24kHz)"]
    end
    
    Wav --> LogMel
    Txt --> TextTokens
    LogMel --> Backbone
    TextTokens --> Backbone
    Backbone --> AudioOut
    Backbone --> TextOut
    AudioOut --> LFM2Detok
    LFM2Detok --> FinalWav
```

Sources: [README.md:18-22](), [README.md:91-105](), [src/liquid_audio/detokenizer.py:1-10]()

## Core Components

### LFM2AudioModel
The `LFM2AudioModel` is the primary interface for generation. It operates on tokens and supports two modes:
*   **Interleaved**: Generates text and audio in a fixed pattern to minimize time-to-first-audio [README.md:5-6]().
*   **Sequential**: The model uses special tokens to switch modalities, ideal for ASR or TTS [README.md:5-6]().

### LFM2AudioProcessor
The `LFM2AudioProcessor` handles the translation between raw data (text strings or audio waveforms) and the format required by the model (tokens or log-mel features) [README.md:21-22](). It also provides a `decode` method that utilizes the `LFM2AudioDetokenizer` for fast audio reconstruction [README.md:8-9]().

### ChatState
`ChatState` is a helper utility for managing conversational context. It handles turn-taking (`new_turn`, `end_turn`) and modality-specific input appending (`add_text`, `add_audio`), ensuring the correct chat templates are applied [README.md:23-24](), [README.md:73-82]().

Sources: [src/liquid_audio/__init__.py:1-6](), [README.md:18-24]()

## Generation Modes

| Mode | Purpose | Behavior |
| :--- | :--- | :--- |
| **Interleaved** | Real-time S2S | Fixed pattern of text/audio tokens to minimize latency [README.md:5](). |
| **Sequential** | ASR / TTS | Model decides modality switches via special tokens [README.md:5](). |

Sources: [README.md:5-6](), [README.md:18-19]()

## Token Representation

LFM2-Audio distinguishes modalities by the shape of the generated tensors:
*   **Text Tokens**: Tensors with 1 entry [README.md:19]().
*   **Audio Tokens**: Tensors with 8 entries, corresponding to 8 [Mimi](https://huggingface.co/docs/transformers/en/model_doc/mimi) codebooks [README.md:19]().

Sources: [README.md:19-20](), [README.md:91-97]()

## Key Features

*   **Low Latency**: Optimized for real-time conversation on resource-constrained devices [README.md:3-5]().
*   **High-Quality Detokenization**: Features a "lightning fast" LFM2-based audio detokenizer for superior voice quality [README.md:8-9]().
*   **Flexible Tasks**: Single model architecture capable of Speech-to-Speech, ASR, and TTS [README.md:5-9]().
*   **Gradio Integration**: Built-in support for WebRTC-based demos via `liquid-audio-demo` [README.md:25-30]().

Sources: [README.md:1-10](), [pyproject.toml:30-35]()

---

