# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.python-version](.python-version)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This document covers the installation and initial configuration of the `liquid-audio` package, including system requirements, dependency management, and verification procedures. The installation process enables access to the LFM2-Audio model and associated processing components.

For information about loading and using models after installation, see [Quick Start Guide](#1.2). For advanced development setup and project configuration details, see [Project Configuration](#6.1).

## System Requirements

The `liquid-audio` package requires Python 3.12 or higher and is built with modern PyTorch dependencies for optimal audio processing performance.

### Python Version

The package specifically requires Python 3.12, as defined in the project configuration:

| Requirement | Version | Source |
|-------------|---------|---------|
| Python | ≥ 3.12 | [pyproject.toml:11]() |
| Recommended | 3.12 | [.python-version:1]() |

### Core Dependencies

The following dependencies are automatically installed with the base package:

| Package | Minimum Version | Purpose |
|---------|----------------|---------|
| `torch` | ≥ 2.8.0 | Core tensor operations and model execution |
| `torchaudio` | ≥ 2.8.0 | Audio processing and I/O operations |
| `torchcodec` | ≥ 0.9.1 | Efficient audio/video decoding |
| `transformers` | ≥ 4.55.4 | Model loading and tokenization infrastructure |
| `accelerate` | ≥ 1.10.1 | Model loading and distributed inference |
| `einops` | ≥ 0.8.1 | Tensor manipulation utilities |
| `librosa` | ≥ 0.11.0 | Audio feature extraction |
| `sentencepiece` | ≥ 0.2.1 | Text tokenization |

Sources: [pyproject.toml:12-21]()

## Basic Installation

### Standard Installation

Install the `liquid-audio` package using pip:

```bash
pip install liquid-audio
```

This installs the core functionality including the `LFM2AudioModel`, `LFM2AudioProcessor`, and `ChatState` classes needed for basic speech-to-speech operations.

### Installation with Demo Dependencies

To access the Gradio web interface and demo applications, install with the demo extras:

```bash
pip install "liquid-audio[demo]"
```

This additionally installs the `fastrtc[vad]` package for voice activity detection in real-time applications.

Sources: [pyproject.toml:29-35]()

## Optional Dependencies

### Development Dependencies

For development work, install the development dependency group:

```bash
pip install -e ".[dev]"
```

This includes:
- `mypy` for type checking
- `ruff` for linting and formatting
- `ipython` for interactive development

Sources: [pyproject.toml:41-46]()

## Package Structure and Entry Points

The following diagram illustrates the installed package structure and available entry points, bridging natural language concepts to the code entities defined in the project.

### Installation Flow

```mermaid
graph TD
    PIP["pip install liquid-audio"] --> CORE["Core Package Installation"]
    CORE --> DEPS["Core Dependencies"]
    CORE --> ENTRY["Entry Points"]
    
    DEMO_PIP["pip install liquid-audio[demo]"] --> DEMO_DEPS["Demo Dependencies"]
    
    DEPS --> TORCH["torch>=2.8.0"]
    DEPS --> AUDIO["torchaudio>=2.8.0"]
    DEPS --> CODEC["torchcodec>=0.9.1"]
    DEPS --> TRANS["transformers>=4.55.4"]
    DEPS --> ACCEL["accelerate>=1.10.1"]
    DEPS --> OTHER["einops, librosa, sentencepiece"]
    
    DEMO_DEPS --> VAD["fastrtc[vad]>=0.0.30"]
    
    ENTRY --> CLI["liquid-audio-demo script"]
    ENTRY --> IMPORTS["Python import liquid_audio"]
    
    CLI --> GRADIO["liquid_audio.demo.chat:main"]
    IMPORTS --> MODEL["LFM2AudioModel"]
    IMPORTS --> PROC["LFM2AudioProcessor"] 
    IMPORTS --> CHAT["ChatState"]
    
    VAD -.-> GRADIO
```

### Package Entry Points

```mermaid
graph LR
    subgraph "CLI Entry Points"
        CLI_CMD["liquid-audio-demo"] --> MAIN["liquid_audio.demo.chat:main"]
    end
    
    subgraph "Code Entities"
        PYTHON_IMPORT["import liquid_audio"] --> LFM2MODEL["LFM2AudioModel"]
        PYTHON_IMPORT --> LFM2PROC["LFM2AudioProcessor"]
        PYTHON_IMPORT --> CHATSTATE["ChatState"]
        
        LFM2MODEL --> GEN_INT["generate_interleaved()"]
        LFM2MODEL --> GEN_SEQ["generate_sequential()"]
        
        LFM2PROC --> PRETRAINED["from_pretrained()"]
        
        MAIN --> GRADIO_APP["fastrtc.WebRTC"]
    end
```

Sources: [pyproject.toml:2-4](), [pyproject.toml:29-30](), [pyproject.toml:32-35]()

## Installation Verification

### Verify Core Installation

Test the basic installation by importing core components in a Python shell:

```python
import liquid_audio
from liquid_audio import LFM2AudioModel, LFM2AudioProcessor, ChatState
print(f"Version: {liquid_audio.__version__}")
```

### Verify Demo Installation

If you installed the demo dependencies, verify the command-line tool is available:

```bash
liquid-audio-demo --help
```

### Model Loading Test

Verify model loading functionality (requires internet connection for initial download from Hugging Face):

```python
from liquid_audio import LFM2AudioModel, LFM2AudioProcessor

# Example repository path
HF_REPO = "LiquidAI/LFM2-Audio-1.5B"
processor = LFM2AudioProcessor.from_pretrained(HF_REPO)
model = LFM2AudioModel.from_pretrained(HF_REPO)
```

The models are downloaded using the `transformers` and `accelerate` backends and cached locally.

Sources: [pyproject.toml:3](), [pyproject.toml:13-20](), [pyproject.toml:29-30]()

## Configuration and Environment

### Build System

The project uses `uv` as the build backend, specifically `uv_build`.

| Setting | Value | Source |
|---------|-------|--------|
| Build Backend | `uv_build` | [pyproject.toml:39]() |
| Requires | `uv_build>=0.8.13,<0.9.0` | [pyproject.toml:38]() |

### Linter and Type Checker Configuration

The codebase uses `ruff` for linting with a line length of 127 characters. Several paths are excluded from linting and type checking due to external origins (e.g., Moshi or Conformer implementations).

| Tool | Excluded Paths | Source |
|------|----------------|--------|
| `ruff` | `src/liquid_audio/model/conformer`, `src/liquid_audio/moshi` | [pyproject.toml:50-53]() |
| `mypy` | `liquid_audio.model.conformer` | [pyproject.toml:111-113]() |

Sources: [pyproject.toml:48-53](), [pyproject.toml:106-113]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/asr.wav](assets/asr.wav)
- [assets/question.wav](assets/question.wav)
- [src/liquid_audio/__init__.py](src/liquid_audio/__init__.py)

</details>



This guide provides simple examples for getting started with the LFM2-Audio system. It covers basic model loading and demonstrates the three primary usage patterns: multi-modal chat, automatic speech recognition (ASR), and text-to-speech (TTS). The examples show how to use the core classes `LFM2AudioModel`, `LFM2AudioProcessor`, and `ChatState` for speech-to-speech interactions.

For detailed information about the model architecture, see [Core LFM2 Audio Architecture](). For advanced demo applications, see [Demo Applications]().

## Model Loading and Initialization

The LFM2-Audio system requires two main components: the model and processor. Both are loaded from the same Hugging Face repository using the `from_pretrained` method.

```python
from liquid_audio import LFM2AudioModel, LFM2AudioProcessor, ChatState, LFMModality

# Load the model and processor
HF_REPO = "LiquidAI/LFM2.5-Audio-1.5B"
processor = LFM2AudioProcessor.from_pretrained(HF_REPO).eval()
model = LFM2AudioModel.from_pretrained(HF_REPO).eval()
```

### Basic Component Overview

```mermaid
graph LR
    HF_REPO["HF_REPO<br/>LiquidAI/LFM2.5-Audio-1.5B"]
    
    subgraph "Core Components"
        PROC["LFM2AudioProcessor<br/>from_pretrained()"]
        MODEL["LFM2AudioModel<br/>from_pretrained()"]
        CHAT["ChatState<br/>processor"]
    end
    
    subgraph "Generation Methods"
        INTERLEAVED["generate_interleaved()"]
        SEQUENTIAL["generate_sequential()"]
    end
    
    subgraph "Token Processing"
        TEXT_TOK["Text Tokens<br/>numel() == 1"]
        AUDIO_TOK["Audio Tokens<br/>numel() == 8"]
        PROC_DEC["processor.decode()"]
    end
    
    HF_REPO --> PROC
    HF_REPO --> MODEL
    PROC --> CHAT
    
    MODEL --> INTERLEAVED
    MODEL --> SEQUENTIAL
    
    INTERLEAVED --> TEXT_TOK
    INTERLEAVED --> AUDIO_TOK
    SEQUENTIAL --> TEXT_TOK
    SEQUENTIAL --> AUDIO_TOK
    
    AUDIO_TOK --> PROC_DEC
```

**Sources:** [README.md:67-73](), [src/liquid_audio/__init__.py:1-6]()

## Generation Modes

The LFM2-Audio model supports two distinct generation modes, each optimized for different use cases.

### Generation Mode Mapping

| **Use Case** | **Generation Method** | **System Prompt** | **Output Pattern** |
|-------------|---------------------|------------------|-------------------|
| Multi-modal Chat | `generate_interleaved()` | "Respond with interleaved text and audio." | Text and audio tokens in fixed interleaved pattern |
| ASR | `generate_sequential()` | "Perform ASR." | Text tokens only |
| TTS | `generate_sequential()` | "Perform TTS." | Audio tokens only |

```mermaid
graph TB
    INPUT["User Input<br/>Text + Audio"]
    
    subgraph "ChatState Management"
        CHAT_NEW["chat.new_turn()"]
        CHAT_ADD["chat.add_text()<br/>chat.add_audio()"]
        CHAT_END["chat.end_turn()"]
        
        CHAT_NEW --> CHAT_ADD
        CHAT_ADD --> CHAT_END
    end
    
    subgraph "Generation Dispatch"
        GEN_CHECK{{"Generation Mode"}}
        INTERLEAVED["model.generate_interleaved()"]
        SEQUENTIAL["model.generate_sequential()"]
        
        GEN_CHECK -->|"Chat Mode"| INTERLEAVED
        GEN_CHECK -->|"ASR/TTS Mode"| SEQUENTIAL
    end
    
    subgraph "Token Processing"
        TOKEN_CHECK{{"t.numel()"}}
        TEXT_PROC["processor.text.decode()"]
        AUDIO_PROC["processor.decode()"]
        
        TOKEN_CHECK -->|"== 1"| TEXT_PROC
        TOKEN_CHECK -->|"> 1"| AUDIO_PROC
    end
    
    INPUT --> CHAT_NEW
    CHAT_END --> GEN_CHECK
    INTERLEAVED --> TOKEN_CHECK
    SEQUENTIAL --> TOKEN_CHECK
```

**Sources:** [README.md:5-6](), [README.md:19-24](), [README.md:90-97](), [README.md:140-141]()

## Interleaved Generation (Multi-modal Chat)

Interleaved generation produces both text and audio tokens in a fixed pattern, making it ideal for real-time conversational interactions.

```python
import torch
import torchaudio
from liquid_audio import LFM2AudioModel, LFM2AudioProcessor, ChatState, LFMModality

# Initialize chat state
chat = ChatState(processor)

# System prompt for interleaved mode
chat.new_turn("system")
chat.add_text("Respond with interleaved text and audio.")
chat.end_turn()

# Add user audio input
chat.new_turn("user")
wav, sampling_rate = torchaudio.load("assets/question.wav")
chat.add_audio(wav, sampling_rate)
chat.end_turn()

# Generate assistant response
chat.new_turn("assistant")
text_out: list[torch.Tensor] = []
audio_out: list[torch.Tensor] = []
modality_out: list[LFMModality] = []

for t in model.generate_interleaved(**chat, max_new_tokens=512, audio_temperature=1.0, audio_top_k=4):
    if t.numel() == 1:  # Text token
        print(processor.text.decode(t), end="", flush=True)
        text_out.append(t)
        modality_out.append(LFMModality.TEXT)
    else:  # Audio tokens (8 codebooks)
        audio_out.append(t)
        modality_out.append(LFMModality.AUDIO_OUT)

# Detokenize audio, removing the last "end-of-audio" codes
# Output waveform at 24kHz
audio_codes = torch.stack(audio_out[:-1], 1).unsqueeze(0)
waveform = processor.decode(audio_codes)
torchaudio.save("answer1.wav", waveform.cpu(), 24_000)

# Append newly generated tokens to chat history
chat.append(
    text = torch.stack(text_out, 1),
    audio_out = torch.stack(audio_out, 1),
    modality_flag = torch.tensor(modality_out),
)
chat.end_turn()
```

**Sources:** [README.md:61-113](), [README.md:19-24]()

## Sequential Generation (ASR)

Sequential generation for ASR processes audio input and produces text output with the system prompt "Perform ASR."

```python
# Set up ASR task
chat = ChatState(processor)

chat.new_turn("system")
chat.add_text("Perform ASR.")
chat.end_turn()

chat.new_turn("user")
wav, sampling_rate = torchaudio.load("assets/asr.wav")
chat.add_audio(wav, sampling_rate)
chat.end_turn()

chat.new_turn("assistant")

# Generate transcription
for t in model.generate_sequential(**chat, max_new_tokens=512):
    if t.numel() == 1:
        print(processor.text.decode(t), end="", flush=True)
```

**Sources:** [README.md:140-141](), [README.md:152-179]()

## Sequential Generation (TTS)

Sequential generation for TTS takes text input and produces audio output with the system prompt "Perform TTS."

```python
# Set up TTS task with voice description
chat = ChatState(processor)

chat.new_turn("system")
chat.add_text("Perform TTS.\nUse the following voice: A male speaker delivers his lines with a low-pitched voice and an animated tone.")
chat.end_turn()

chat.new_turn("user")
chat.add_text("What is this obsession people have with books?")
chat.end_turn()

chat.new_turn("assistant")

# Generate speech
audio_out = []
for t in model.generate_sequential(**chat, max_new_tokens=512, audio_temperature=0.8, audio_top_k=64):
    if t.numel() > 1:  # Audio tokens only
        audio_out.append(t)

# Decode to waveform
audio_codes = torch.stack(audio_out[:-1], 1).unsqueeze(0)
waveform = processor.decode(audio_codes)
torchaudio.save("tts_output.wav", waveform.cpu(), 24_000)
```

**Sources:** [README.md:200-234](), [README.md:8-9]()

## Core Classes and Methods

### Essential Components

| **Class** | **Purpose** | **Key Methods** |
|-----------|-------------|-----------------|
| `LFM2AudioModel` | Main generation model | `generate_interleaved()`, `generate_sequential()`, `from_pretrained()` |
| `LFM2AudioProcessor` | Token/data conversion | `text.decode()`, `decode()` (audio), `from_pretrained()` |
| `ChatState` | Conversation management | `new_turn()`, `add_text()`, `add_audio()`, `end_turn()`, `append()` |
| `LFMModality` | Token type enumeration | `TEXT`, `AUDIO_OUT`, `AUDIO_IN` |

### Token Structure

- **Text tokens**: `torch.Tensor` with `numel() == 1` [README.md:19-20]()
- **Audio tokens**: `torch.Tensor` with `numel() == 8` (8 Mimi codebooks) [README.md:19-20]()
- **Audio sampling rate**: 24 kHz output from the audio detokenizer [README.md:102-105]()

**Sources:** [README.md:18-24](), [src/liquid_audio/__init__.py:1-6]()

## Demo Interface

For interactive testing, install the demo dependencies and launch the Gradio interface:

```bash
pip install "liquid-audio [demo]"
liquid-audio-demo
```

The demo interface will be available at http://localhost:7860 and provides a web-based interface for real-time speech-to-speech interaction using WebRTC.

**Sources:** [README.md:25-30]()

## Next Steps

- For detailed model architecture information, see [LFM2 Audio Model]()
- For processor implementation details, see [Audio Processor]()  
- For chat state management, see [Chat State Management]()
- For demo application usage, see [Gradio Web Interface]()
- For advanced inference patterns, see [Moshi Inference System]()

---

# Page: Core LFM2 Audio Architecture

# Core LFM2 Audio Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/liquid_audio/__init__.py](src/liquid_audio/__init__.py)
- [src/liquid_audio/model/lfm2_audio.py](src/liquid_audio/model/lfm2_audio.py)
- [src/liquid_audio/processor.py](src/liquid_audio/processor.py)

</details>



This document provides a comprehensive overview of the core LFM2 Audio architecture, focusing on the `LFM2AudioModel` and `LFM2AudioProcessor` components that form the foundation of the end-to-end audio foundation model. This architecture enables speech-to-speech interactions through a unified transformer-based model that processes both text and audio modalities.

For information about the Conformer encoder specifics, see [Conformer Audio Processing Pipeline](#3). For chat state management details, see [Chat State Management](#2.3). For audio conversion details, see [Audio Processor](#2.2).

## System Overview

The core LFM2 Audio architecture combines several key components into a unified model capable of processing text and audio inputs to generate speech responses. The system centers around the `LFM2AudioModel` class, which integrates a base language model backbone with specialized audio processing capabilities.

**Core Architecture Diagram**

```mermaid
graph TD
    subgraph "Input Processing"
        TextInput["Text Tokens"]
        AudioInput["Raw Audio Waveform"]
        ModalityFlag["LFMModality Flags"]
    end
    
    subgraph "LFM2AudioModel Core [src/liquid_audio/model/lfm2_audio.py]"
        LFM2Config["LFM2AudioConfig"]
        LFM2Model["LFM2AudioModel"]
        Lfm2Backbone["Lfm2Model (HuggingFace)"]
        ConformerEncoder["ConformerEncoder"]
        AudioAdapter["MLP Audio Adapter"]
        AudioEmbedding["SharedEmbedding (Audio)"]
        Depthformer["RawLMBackbone (Depthformer)"]
        DepthEmbeddings["ModuleList[SharedEmbedding]"]
    end
    
    subgraph "Generation Modes"
        Sequential["generate_sequential()"]
        Interleaved["generate_interleaved()"]
    end
    
    subgraph "Output"
        TextTokens["Text Token Stream"]
        AudioTokens["Audio Token Stream"]
    end
    
    TextInput --> LFM2Model
    AudioInput --> ConformerEncoder
    ModalityFlag --> LFM2Model
    
    LFM2Config --> LFM2Model
    LFM2Model --> Lfm2Backbone
    ConformerEncoder --> AudioAdapter
    AudioAdapter --> Lfm2Backbone
    LFM2Model --> AudioEmbedding
    LFM2Model --> Depthformer
    LFM2Model --> DepthEmbeddings
    
    LFM2Model --> Sequential
    LFM2Model --> Interleaved
    
    Sequential --> TextTokens
    Sequential --> AudioTokens
    Interleaved --> TextTokens  
    Interleaved --> AudioTokens
```

Sources: [src/liquid_audio/model/lfm2_audio.py:57-121](), [src/liquid_audio/__init__.py:1-6]()

## LFM2AudioModel Architecture

The `LFM2AudioModel` class serves as the main model implementation, inheriting from `nn.Module` and integrating multiple specialized components for multimodal processing.

### Core Components

**Component Integration Diagram**

```mermaid
graph LR
    subgraph "Audio Processing Chain"
        ConformerEnc["conformer: ConformerEncoder"]
        AudioAdapt["audio_adapter: MLP"]
        ConformerEnc --> AudioAdapt
    end
    
    subgraph "LFM2 Backbone"  
        LfmModel["lfm: Lfm2Model"]
        EmbedTokens["lfm.embed_tokens"]
        LfmModel --> EmbedTokens
    end
    
    subgraph "Audio Token Processing"
        AudioEmbed["audio_embedding: SharedEmbedding"]
        CodebookOffsets["codebook_offsets: torch.Tensor"]
        AudioLossWeights["audio_loss_weights: torch.Tensor"]
        AudioEmbed --> CodebookOffsets
        AudioEmbed --> AudioLossWeights
    end
    
    subgraph "Depthformer System"
        DepthLinear["depth_linear: nn.Linear"]
        DepthformerCore["depthformer: RawLMBackbone"]
        DepthEmbeds["depth_embeddings: ModuleList"]
        DepthLinear --> DepthformerCore
        DepthformerCore --> DepthEmbeds
    end
    
    AudioAdapt --> LfmModel
    EmbedTokens --> LfmModel
    AudioEmbed --> LfmModel
    LfmModel --> DepthLinear
```

Sources: [src/liquid_audio/model/lfm2_audio.py:67-121]()

### Configuration Structure

The model configuration is defined through `LFM2AudioConfig`, which aggregates configurations for all subsystems:

| Component | Configuration Class | Purpose |
|-----------|-------------------|---------|
| `preprocessor` | `PreprocessorConfig` | Audio preprocessing parameters [src/liquid_audio/processor.py:18-32]() |
| `encoder` | `ConformerEncoderConfig` | Conformer encoder settings |
| `lfm` | `Lfm2Config` | Base language model configuration |
| `depthformer` | `DepthformerConfig` | Hierarchical audio generation [src/liquid_audio/model/lfm2_audio.py:50-55]() |

The configuration also includes multimodal-specific parameters:

- `codebooks`: Number of audio codebooks (typically 8) [src/liquid_audio/model/lfm2_audio.py:35]()
- `tie_audio_embeddings`: Whether to tie input/output audio embeddings [src/liquid_audio/model/lfm2_audio.py:36]()
- `semantic_codebook_factor`: Weighting for semantic vs acoustic codebooks [src/liquid_audio/model/lfm2_audio.py:38]()
- `codebook_weight`: Strategy for codebook loss weighting ("log" or "linear") [src/liquid_audio/model/lfm2_audio.py:39]()
- `interleaved_n_text`: Text tokens per interleaved generation step [src/liquid_audio/model/lfm2_audio.py:41]()
- `interleaved_n_audio`: Audio tokens per interleaved generation step [src/liquid_audio/model/lfm2_audio.py:42]()

Sources: [src/liquid_audio/model/lfm2_audio.py:31-55](), [src/liquid_audio/processor.py:18-32]()

## Model Loading and Initialization

The `LFM2AudioModel` supports pretrained model loading through the `from_pretrained` class method, which handles device placement, attention implementation selection, and checkpoint loading.

**Model Loading Flow**

```mermaid
graph TD
    RepoId["repo_id: str | Path"]
    CachePath["get_model_dir()"]
    ConfigJson["config.json"]
    ModelInit["init_on_device()"]
    AttnImpl["set_attn_implementation()"]
    LoadCheckpoint["load_checkpoint_in_model()"]
    
    RepoId --> CachePath
    CachePath --> ConfigJson
    ConfigJson --> ModelInit
    ModelInit --> AttnImpl
    AttnImpl --> LoadCheckpoint
    
    subgraph "Attention Implementation Selection"
        FlashAttn["flash_attention_2"]
        SDPA["sdpa (fallback)"]
        ModuleExists["module_exists('flash_attn')"]
        ModuleExists --> FlashAttn
        ModuleExists --> SDPA
    end
    
    AttnImpl --> ModuleExists
```

Sources: [src/liquid_audio/model/lfm2_audio.py:122-156]()

## Generation Modes

The model supports two distinct generation modes, each optimized for different use cases in speech-to-speech interaction.

### Sequential Generation

The `generate_sequential` method implements traditional ASR/TTS-style processing where text and audio are generated in distinct phases:

**Sequential Generation Flow**

```mermaid
graph TD
    Prefill["_prefill()"]
    InitState["current_modality = LFMModality.TEXT"]
    Cache["cache: Lfm2HybridConvCache | None"]
    
    Prefill --> InitState
    InitState --> Cache
    
    subgraph "Generation Loop"
        LfmForward["lfm(inputs_embeds, past_key_values)"]
        TextMode["LFMModality.TEXT"]
        AudioMode["LFMModality.AUDIO_OUT"]
        TextSample["_sample_text_token()"]
        AudioSample["_sample_audio_frame()"]
        
        LfmForward --> TextMode
        LfmForward --> AudioMode
        TextMode --> TextSample
        AudioMode --> AudioSample
        
        AudioStart["token == 128 (<|audio_start|>)"]
        AudioEnd["token[0] == 2048 (EOAudio)"]
        ImEnd["token == 7 (<|im_end|>)"]
        
        TextSample --> AudioStart
        AudioSample --> AudioEnd
        TextSample --> ImEnd
    end
    
    Cache --> LfmForward
```

Sources: [src/liquid_audio/model/lfm2_audio.py:158-217]()

### Interleaved Generation

The `generate_interleaved` method enables real-time speech-to-speech interaction by alternating between text and audio generation in fixed-size chunks:

**Interleaved Generation Flow**

```mermaid
graph TD
    Prefill["_prefill()"]
    InitState["current_modality = LFMModality.TEXT<br/>modality_left = interleaved_n_text"]
    
    Prefill --> InitState
    
    subgraph "Modality Switching Logic"
        TextPhase["Text Generation Phase"]
        AudioPhase["Audio Generation Phase"]
        TextCount["modality_left = interleaved_n_text"]
        AudioCount["modality_left = interleaved_n_audio"]
        
        TextPhase --> AudioPhase
        AudioPhase --> TextPhase
        TextCount --> TextPhase
        AudioCount --> AudioPhase
        
        TextEndToken["token == 130 (<|text_end|>)"]
        CountZero["modality_left == 0"]
        
        TextPhase --> TextEndToken
        TextPhase --> CountZero
        AudioPhase --> CountZero
    end
    
    InitState --> TextPhase
```

Sources: [src/liquid_audio/model/lfm2_audio.py:218-291]()

## Audio Processing Pipeline

The model processes audio through a sophisticated pipeline that handles encoding, adaptation, and hierarchical token generation.

### Input Processing

The `_prefill` method coordinates the processing of multimodal inputs, handling text tokens, audio features, and modality flags:

**Multimodal Input Processing**

```mermaid
graph TD
    subgraph "Input Validation"
        TextShape["text.shape == (1, L_text)"]
        AudioShape["audio_in.shape == (128, L_audio)"]
        ModalityShape["modality_flag.shape == (1, L_total)"]
    end
    
    subgraph "Text Processing"
        TextTokens["text: torch.Tensor"]
        TextEmbed["lfm.embed_tokens(text[0])"]
        TextMask["modality_flag == LFMModality.TEXT"]
        TextTokens --> TextEmbed
        TextEmbed --> TextMask
    end
    
    subgraph "Audio Input Processing"
        AudioIn["audio_in: torch.Tensor"]
        AudioSplit["audio_in.mT.split(audio_in_lens.tolist())"]
        AudioPad["nn.utils.rnn.pad_sequence()"]
        ConformerEnc["conformer(padded_audio_in.mT, audio_in_lens)"]
        AudioAdapt["audio_adapter(audio_enc_concatenated)"]
        AudioMask["modality_flag == LFMModality.AUDIO_IN"]
        
        AudioIn --> AudioSplit
        AudioSplit --> AudioPad
        AudioPad --> ConformerEnc
        ConformerEnc --> AudioAdapt
        AudioAdapt --> AudioMask
    end
    
    subgraph "Audio Output Processing"
        AudioOut["audio_out: torch.Tensor"]
        OffsetTokens["audio_out + codebook_offsets"]
        AudioOutEmbed["audio_embedding(offset_audio_tokens).sum(0)"]
        AudioOutMask["modality_flag == LFMModality.AUDIO_OUT"]
        
        AudioOut --> OffsetTokens
        OffsetTokens --> AudioOutEmbed
        AudioOutEmbed --> AudioOutMask
    end
    
    subgraph "Assembly"
        InEmb["in_emb: torch.Tensor (B, L, D)"]
        TextMask --> InEmb
        AudioMask --> InEmb
        AudioOutMask --> InEmb
    end
```

Sources: [src/liquid_audio/model/lfm2_audio.py:292-358]()

### Hierarchical Audio Generation

The model uses a specialized "Depthformer" architecture for generating multi-codebook audio tokens through the `_sample_audio_frame` method:

**Depthformer Audio Generation**

```mermaid
graph TD
    LfmEmbed["embedding: torch.Tensor (lfm_dim)"]
    DepthLinear["depth_linear(embedding)"]
    Reshape["rearrange(..., '(C D) -> C D')"]
    
    LfmEmbed --> DepthLinear
    DepthLinear --> Reshape
    
    subgraph "Codebook Loop (i = 0 to codebooks-1)"
        DepthInput["depthformer_in[i] + depthformer_token"]
        DepthForward["depthformer.forward_cached()"]
        DepthLogits["depth_embeddings[i].get_logits()"]
        TokenSample["torch.multinomial() or argmax()"]
        TokenEmbed["depth_embeddings[i](next_token)"]
        
        DepthInput --> DepthForward
        DepthForward --> DepthLogits
        DepthLogits --> TokenSample
        TokenSample --> TokenEmbed
        TokenEmbed --> DepthInput
    end
    
    Reshape --> DepthInput
    TokenSample --> OutTokens["torch.cat(out_tokens)"]
```

Sources: [src/liquid_audio/model/lfm2_audio.py:378-411]()

## Audio Vocabulary and Codebook Management

The model manages audio tokens through a hierarchical codebook system with vocabulary size management and loss weighting:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `audio_vocab_size` | 2049 | Base vocabulary size (2048 + 1 EOAudio) [src/liquid_audio/model/lfm2_audio.py:58]() |
| `codebook_offsets` | `torch.arange(codebooks) * audio_vocab_size` | Offset calculation for multi-codebook tokens [src/liquid_audio/model/lfm2_audio.py:89]() |
| `audio_loss_weights` | Configurable weights | Semantic vs acoustic codebook importance [src/liquid_audio/model/lfm2_audio.py:91-100]() |

The codebook weighting system supports two strategies:
- **Log weighting**: Exponential decay from semantic to acoustic codebooks [src/liquid_audio/model/lfm2_audio.py:92-93]()
- **Linear weighting**: Uniform weighting with semantic factor boost [src/liquid_audio/model/lfm2_audio.py:94-96]()

Sources: [src/liquid_audio/model/lfm2_audio.py:58-100]()

## Integration Points

The `LFM2AudioModel` integrates with other system components through well-defined interfaces:

- **LFM2AudioProcessor**: Handles tokenization and preprocessing ([Audio Processor](#2.2)) [src/liquid_audio/processor.py:34-183]()
- **ChatState**: Manages conversational context ([Chat State Management](#2.3)) [src/liquid_audio/processor.py:184-266]()
- **ConformerEncoder**: Provides audio feature extraction ([Conformer Audio Processing Pipeline](#3)) [src/liquid_audio/model/lfm2_audio.py:73]()
- **Moshi System**: Enables real-time inference ([Moshi Inference System](#5)) [src/liquid_audio/processor.py:11-14]()

Sources: [src/liquid_audio/__init__.py:1-6](), [src/liquid_audio/processor.py:1-183]()

---

# Page: LFM2 Audio Model

# LFM2 Audio Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/liquid_audio/model/__init__.py](src/liquid_audio/model/__init__.py)
- [src/liquid_audio/model/lfm2_audio.py](src/liquid_audio/model/lfm2_audio.py)

</details>



## Purpose and Scope

This page documents the `LFM2AudioModel` class, which serves as the core neural network architecture for the LFM2-Audio foundation model. The model implements an end-to-end transformer-based approach for speech-to-speech interactions, combining text and audio processing through a unified embedding space. This page covers the model's architecture, configuration, generation modes (sequential vs interleaved), and internal components.

For information about audio preprocessing and feature extraction, see [Audio Preprocessing](3.2). For details about the Conformer encoder used for audio processing, see [Conformer Encoder Architecture](3.1). For processor utilities that handle tokenization and data conversion, see [Audio Processor](2.2).

## Model Architecture Overview

The `LFM2AudioModel` combines multiple neural network components to process both text and audio inputs in a unified framework:

```mermaid
graph TB
    subgraph "Input Processing"
        TextInput["text: torch.Tensor"]
        AudioIn["audio_in: torch.Tensor"] 
        AudioOut["audio_out: torch.Tensor"]
        ModalityFlag["modality_flag: torch.Tensor"]
    end
    
    subgraph "LFM2AudioModel Core Components"
        Conformer["ConformerEncoder<br/>self.conformer"]
        AudioAdapter["MLP<br/>self.audio_adapter"] 
        LFM2["Lfm2Model<br/>self.lfm"]
        Depthformer["RawLMBackbone<br/>self.depthformer"]
        AudioEmbedding["SharedEmbedding<br/>self.audio_embedding"]
    end
    
    subgraph "Generation Methods"
        Sequential["generate_sequential()"]
        Interleaved["generate_interleaved()"]
    end
    
    subgraph "Output"
        TextTokens["Text Tokens"]
        AudioTokens["Audio Tokens<br/>(Multi-codebook)"]
    end
    
    AudioIn --> Conformer
    Conformer --> AudioAdapter
    AudioAdapter --> LFM2
    TextInput --> LFM2
    AudioOut --> AudioEmbedding
    AudioEmbedding --> LFM2
    
    LFM2 --> Sequential
    LFM2 --> Interleaved
    LFM2 --> Depthformer
    
    Sequential --> TextTokens
    Sequential --> AudioTokens
    Interleaved --> TextTokens  
    Interleaved --> AudioTokens
    
    Depthformer --> AudioTokens
```

Sources: [src/liquid_audio/model/lfm2_audio.py:57-121]()

## Model Configuration

The model configuration is defined through several main dataclasses that handle the hierarchical structure of the model:

| Configuration Class | Purpose | Key Parameters |
|-------------------|---------|----------------|
| `LFM2AudioConfig` | Main model configuration | `codebooks`, `tie_audio_embeddings`, `interleaved_n_text`, `interleaved_n_audio` |
| `DepthformerConfig` | Depthformer-specific settings | `layers`, `dim`, `tie` |
| `Lfm2Config` | Underlying LFM2 Backbone config | `hidden_size`, `num_hidden_layers` |

### LFM2AudioConfig Structure

```mermaid
graph LR
    subgraph "LFM2AudioConfig Components"
        Preprocessor["preprocessor:<br/>PreprocessorConfig"]
        Encoder["encoder:<br/>ConformerEncoderConfig"] 
        LFM["lfm:<br/>Lfm2Config"]
        Depth["depthformer:<br/>DepthformerConfig"]
        
        Codebooks["codebooks: int"]
        TieEmb["tie_audio_embeddings: bool"]
        InterleavedText["interleaved_n_text: int"]
        InterleavedAudio["interleaved_n_audio: int"]
    end
```

Sources: [src/liquid_audio/model/lfm2_audio.py:32-55]()

## Core Architecture Components

### Audio Processing Pipeline

The model processes audio through a multi-stage pipeline where raw features are encoded by a Conformer and then projected to the LFM hidden dimension:

```mermaid
graph LR
    AudioInput["Raw Audio<br/>torch.Tensor"] --> ConformerEnc["ConformerEncoder<br/>self.conformer"]
    ConformerEnc --> AudioAdpt["MLP Adapter<br/>self.audio_adapter"]
    AudioAdpt --> LFMEmb["LFM Embeddings<br/>hidden_size dim"]
    
    subgraph "Conformer Details"
        ConformerEnc --> FeatOut["_feat_out dimensions"]
        FeatOut --> AdapterMLP["MLP(feat_out, hidden_size, [hidden_size])"]
    end
```

Sources: [src/liquid_audio/model/lfm2_audio.py:73-74](), [src/liquid_audio/model/mlp.py:12-25]()

### Multi-Codebook Audio Representation (Depthformer)

The model uses a "Depthformer" architecture to generate multi-codebook audio tokens. This allows the model to predict multiple hierarchical audio tokens for a single time step:

```mermaid
graph TB
    subgraph "Audio Vocabulary"
        VocabSize["audio_vocab_size = 2048 + 1<br/>(includes EOAudio token)"]
        Codebooks["self.codebooks<br/>(configurable)"]
        Offsets["codebook_offsets<br/>torch.arange(codebooks) * vocab_size"]
    end
    
    subgraph "Depthformer Architecture" 
        DepthLinear["depth_linear<br/>Linear(hidden_size, depthformer_dim * codebooks)"]
        DepthLayers["depthformer<br/>RawLMBackbone(StandardBlock layers)"]
        DepthEmbeddings["depth_embeddings<br/>ModuleList[SharedEmbedding]"]
    end
    
    subgraph "Loss Weighting"
        WeightStrategy["codebook_weight: 'log' | 'linear'"]
        SemanticFactor["semantic_codebook_factor"]
        LossWeights["audio_loss_weights<br/>registered buffer"]
    end
    
    VocabSize --> DepthEmbeddings
    Codebooks --> DepthLinear
    Offsets --> DepthEmbeddings
    WeightStrategy --> LossWeights
    SemanticFactor --> LossWeights
```

Sources: [src/liquid_audio/model/lfm2_audio.py:58, 77-121]()

## Generation Modes

### Sequential Generation

Traditional mode where text and audio are generated in separate phases, typically used for turn-based interaction:

```mermaid
graph TB
    Start["generate_sequential()"] --> Prefill["_prefill()"]
    Prefill --> TextMode["current_modality = LFMModality.TEXT"]
    
    TextMode --> LFMForward["lfm(inputs_embeds, cache)"]
    LFMForward --> TextLogits["text_logits = linear(output, embed_tokens.weight)"]
    TextLogits --> SampleText["_sample_text_token()"]
    
    SampleText --> CheckAudioStart{"token == 128<br/><|audio_start|>?"}
    CheckAudioStart -->|Yes| AudioMode["current_modality = LFMModality.AUDIO_OUT"]
    CheckAudioStart -->|No| CheckEnd{"token == 7<br/><|im_end|>?"}
    CheckEnd -->|Yes| EndGen["End Generation"]
    CheckEnd -->|No| TextMode
    
    AudioMode --> SampleAudio["_sample_audio_frame()"]
    SampleAudio --> CheckEOAudio{"token[0] == 2048<br/>(EOAudio)?"}
    CheckEOAudio -->|Yes| TextMode
    CheckEOAudio -->|No| AudioMode
```

Sources: [src/liquid_audio/model/lfm2_audio.py:159-220]()

### Interleaved Generation  

Real-time mode where text and audio tokens are interleaved based on configured ratios (`interleaved_n_text` and `interleaved_n_audio`). This enables streaming speech-to-speech where text and audio are produced concurrently:

```mermaid
graph TB
    Start["generate_interleaved()"] --> Prefill["_prefill()"]
    Prefill --> InitMode["current_modality = LFMModality.TEXT<br/>modality_left = interleaved_n_text"]
    
    InitMode --> DecLeft["modality_left -= 1"]
    DecLeft --> LFMForward["lfm(inputs_embeds, cache)"]
    
    LFMForward --> CheckMode{"current_modality?"}
    CheckMode -->|TEXT| SampleText["_sample_text_token()"]
    CheckMode -->|AUDIO_OUT| SampleAudio["_sample_audio_frame()"]
    
    SampleText --> CheckTextEnd{"token == 130<br/><|text_end|>?"}
    CheckTextEnd -->|Yes| SetTextDone["text_done = True"]
    CheckTextEnd -->|No| CheckModalitySwitch
    
    SetTextDone --> CheckModalitySwitch{"!modality_left || text_done?"}
    CheckModalitySwitch -->|Yes| SwitchToAudio["current_modality = AUDIO_OUT<br/>modality_left = interleaved_n_audio"]
    CheckModalitySwitch -->|No| DecLeft
    
    SampleAudio --> CheckAudioSwitch{"!modality_left && !text_done?"}
    CheckAudioSwitch -->|Yes| SwitchToText["current_modality = TEXT<br/>modality_left = interleaved_n_text"]
    CheckAudioSwitch -->|No| DecLeft
    
    SwitchToAudio --> DecLeft
    SwitchToText --> DecLeft
```

Sources: [src/liquid_audio/model/lfm2_audio.py:221-294]()

## Model Loading and Initialization

### Pretrained Model Loading

The `from_pretrained` class method handles model initialization from saved checkpoints, including logic for selecting the attention implementation based on available hardware:

| Step | Operation | Implementation |
|------|-----------|----------------|
| 1 | Resolve path | `get_model_dir(repo_id, revision)` |
| 2 | Load config | `json.load(config.json)` |
| 3 | Create config objects | `LFM2AudioConfig`, `ConformerEncoderConfig`, `DepthformerConfig` |
| 4 | Initialize on device | `init_on_device(device, include_buffers=True)` |
| 5 | Set attention implementation | `flash_attention_2` or `sdpa` |
| 6 | Load checkpoint | `load_checkpoint_in_model(model, cache_path)` |

Sources: [src/liquid_audio/model/lfm2_audio.py:123-157]()

## Input Processing and Embedding

### Prefill Method Architecture

The `_prefill` method processes multi-modal inputs into a single sequence of unified embeddings. It handles the alignment of text tokens, encoded audio input (from the user), and previous audio output tokens:

```mermaid
graph TB
    subgraph "Input Processing"
        TextIn["text: torch.Tensor"]
        AudioIn["audio_in: torch.Tensor"] 
        AudioOut["audio_out: torch.Tensor"]
        ModalityFlag["modality_flag: torch.Tensor"]
    end
    
    subgraph "Audio-In Pipeline"
        Conformer["conformer(audio_in)"]
        Adapter["audio_adapter(conformer_out)"]
    end
    
    subgraph "Audio-Out Pipeline"
        Offset["audio_out + codebook_offsets"]
        SharedEmb["audio_embedding(offset)"]
        SumEmb["sum(embeddings, dim=0)"]
    end
    
    subgraph "Text Pipeline"
        LFMTextEmb["lfm.embed_tokens(text)"]
    end
    
    subgraph "Embedding Assembly"
        Combine["in_emb[modality_mask] = specific_emb"]
    end
    
    TextIn --> LFMTextEmb
    AudioIn --> Conformer --> Adapter
    AudioOut --> Offset --> SharedEmb --> SumEmb
    
    LFMTextEmb --> Combine
    Adapter --> Combine
    SumEmb --> Combine
    ModalityFlag --> Combine
```

Sources: [src/liquid_audio/model/lfm2_audio.py:295-361]()

## Sampling Methods

### Text Token Sampling

The `_sample_text_token` method implements standard temperature and top-k sampling for text generation:

Sources: [src/liquid_audio/model/lfm2_audio.py:363-379]()

### Audio Frame Sampling

The `_sample_audio_frame` method uses the depthformer for multi-codebook audio generation. It iterates through each codebook, using the previous codebook's prediction as context for the next:

```mermaid
graph TB
    LFMOutput["lfm_hidden_state"] --> DepthLinear["depth_linear(LFMOutput)"]
    DepthLinear --> Reshape["rearrange to (codebooks, depthformer_dim)"]
    
    subgraph "Autoregressive Depth Loop"
        Codebook1["Predict Codebook 1"] --> Codebook2["Predict Codebook 2"]
        Codebook2 --> CodebookN["Predict Codebook N"]
    end
    
    Reshape --> Codebook1
```

Sources: [src/liquid_audio/model/lfm2_audio.py:381-414]()

## Transformer Components Integration

The model leverages several key transformer components from the internal `transformer` module:

### SharedEmbedding Architecture

Used for audio embeddings, this component optionally ties the input embedding weights with the output projection (to_logits) weights.

Sources: [src/liquid_audio/model/transformer.py:473-508]()

### StandardBlock and RawLMBackbone

The Depthformer is constructed using `RawLMBackbone`, which is a sequence of `StandardBlock` layers. Each `StandardBlock` contains a sequence model operator (like Multi-Head Attention) and a Feed-Forward network (GLU).

Sources: [src/liquid_audio/model/transformer.py:344-391](), [src/liquid_audio/model/transformer.py:428-444]()

---

# Page: Audio Processor

# Audio Processor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/liquid_audio/processor.py](src/liquid_audio/processor.py)
- [src/liquid_audio/utils.py](src/liquid_audio/utils.py)

</details>



## Purpose and Scope

The `LFM2AudioProcessor` class is the central orchestrator for data transformation within the Liquid Audio ecosystem. It manages the lifecycle and execution of text tokenizers, audio feature extractors (Mel Spectrograms), and neural audio codecs (Mimi). Its primary role is to convert raw multimodal data into the specific tensor formats required by the `LFM2AudioModel` and to reconstruct human-perceivable audio and text from model-generated tokens.

For information about the core model architecture that consumes these tokens, see [LFM2 Audio Model](#2.1). For details about managing conversational context with the processor, see [Chat State Management](#2.3).

## Core Architecture

The `LFM2AudioProcessor` acts as a bridge between the raw data domain and the token domain, encapsulating multiple specialized processing units.

```mermaid
graph TB
    subgraph "Raw Data Domain"
        TEXT_STR["Text Strings"]
        AUDIO_WAV["Audio Waveforms (24kHz)"]
    end
    
    subgraph "LFM2AudioProcessor [src/liquid_audio/processor.py]"
        direction TB
        TEXT_PROC["text_tokenizer: AutoTokenizer"]
        AUDIO_FEAT["audio_processor: AudioToMelSpectrogramPreprocessor"]
        MIMI_CODEC["_mimi: MimiModel (Lazy Loaded)"]
        DETOK["_audio_detokenizer: LFM2AudioDetokenizer"]
    end
    
    subgraph "Token & Feature Domain"
        TEXT_TOKENS["Text Tokens"]
        MEL_FEATURES["Log-Mel Spectrogram Features"]
        AUDIO_CODES["Audio Codes (8 codebooks, 12.5Hz)"]
    end
    
    TEXT_STR -- "encode()" --> TEXT_PROC
    TEXT_PROC -- "tensors" --> TEXT_TOKENS
    
    AUDIO_WAV -- "forward()" --> AUDIO_FEAT
    AUDIO_FEAT -- "features" --> MEL_FEATURES
    
    AUDIO_CODES -- "decode()" --> DETOK
    DETOK -- "24kHz Waveform" --> AUDIO_WAV
    
    AUDIO_CODES -- "decode()" --> MIMI_CODEC
    MIMI_CODEC -- "Waveform" --> AUDIO_WAV
```
Sources: [src/liquid_audio/processor.py:34-54](), [src/liquid_audio/processor.py:166-178]()

## Processor Initialization

The processor is typically initialized via the `from_pretrained` class method, which resolves local cache paths and configures sub-components based on a `config.json` file.

| Component | Source / Class | Configuration |
| :--- | :--- | :--- |
| Text Tokenizer | `transformers.AutoTokenizer` | Loaded from repo root [src/liquid_audio/processor.py:45]() |
| Audio Preprocessor | `AudioToMelSpectrogramPreprocessor` | `PreprocessorConfig` from `config["preprocessor"]` [src/liquid_audio/processor.py:75]() |
| Audio Codec | `MimiModel` | `tokenizer-e351c8d8-checkpoint125.safetensors` [src/liquid_audio/processor.py:67-68]() |
| Detokenizer | `LFM2AudioDetokenizer` | `audio_detokenizer/config.json` [src/liquid_audio/processor.py:133-134]() |

```mermaid
sequenceDiagram
    participant User
    participant Proc as LFM2AudioProcessor
    participant Utils as get_model_dir
    participant Disk as Local Filesystem

    User->>Proc: from_pretrained(repo_id)
    Proc->>Utils: get_model_dir(repo_id)
    Utils-->>Proc: cache_path
    Proc->>Disk: Open config.json
    Disk-->>Proc: preprocessor config
    Proc->>Proc: __init__(text_path, audio_config, mimi_path, detok_path)
    Proc->>Proc: to(device)
    Proc-->>User: processor instance
```
Sources: [src/liquid_audio/processor.py:56-80](), [src/liquid_audio/utils.py:41-54]()

## Audio Processing Components

### 1. Feature Extraction (Mel Spectrogram)
The `audio_processor` attribute (an instance of `AudioToMelSpectrogramPreprocessor`) converts raw waveforms into the log-mel features used as input for the Conformer encoder.
- **Configurable Parameters**: `sample_rate`, `window_size`, `n_fft`, `features` (mel bins).
- **Length Conversion**: The utility `mel2emb_len` is used to calculate the resulting embedding length after the encoder's subsampling (typically a factor of 8).

Sources: [src/liquid_audio/processor.py:18-31](), [src/liquid_audio/utils.py:15-21]()

### 2. Audio Detokenization
The processor provides two paths for converting audio tokens (codes) back to waveforms:
1.  **LFM2 Detokenizer**: Accessible via `processor.decode(audio_codes)`. This uses a specialized `LFM2AudioDetokenizer` which is lazily loaded and converted from `llama.cpp` compatible configurations to `transformers` compatible layer types. [src/liquid_audio/processor.py:137-151]()
2.  **Mimi Codec**: Accessible via the `processor.mimi` property. This provides the standard `MimiModel` interface for decoding 8-codebook audio tokens. [src/liquid_audio/processor.py:102-119]()

```python
# Example Detokenization
# audio_codes shape: (1, 8, T)
waveform = processor.decode(audio_codes) 
```
Sources: [src/liquid_audio/processor.py:166-177]()

## Chat State Management

The `ChatState` class (defined in `processor.py`) uses an instance of `LFM2AudioProcessor` to maintain the conversational context. It handles the accumulation of text and audio tensors and ensures they are formatted correctly for the `LFM2AudioModel`.

### Model Input Mapping
`ChatState` prepares a dictionary of tensors corresponding to the model's expected input fields:
- `text`: Text tokens [src/liquid_audio/processor.py:194]()
- `audio_in`: Encoded audio features [src/liquid_audio/processor.py:195]()
- `audio_in_lens`: Lengths of audio segments [src/liquid_audio/processor.py:196]()
- `audio_out`: Previously generated audio tokens [src/liquid_audio/processor.py:185]()
- `modality_flag`: Identifiers for the current input type based on `LFMModality` [src/liquid_audio/utils.py:9-12]()

```mermaid
graph LR
    subgraph "ChatState [src/liquid_audio/processor.py]"
        CS_INIT["__init__(processor)"]
        CS_TEXT["text: torch.Tensor"]
        CS_AUDIO["audio_in: torch.Tensor"]
        CS_MOD["modality_flag: list"]
    end

    PROC["LFM2AudioProcessor"]
    MODEL["LFM2AudioModel"]

    PROC -- "text.encode()" --> CS_TEXT
    PROC -- "audio.forward()" --> CS_AUDIO
    CS_TEXT -- "model_inputs" --> MODEL
    CS_AUDIO -- "model_inputs" --> MODEL
```
Sources: [src/liquid_audio/processor.py:184-198]()

## Token Format Specifications

The processor distinguishes between modalities based on tensor shapes during generation:

| Modality | Codebook Count | Token Range | Frequency |
| :--- | :--- | :--- | :--- |
| **Text** | 1 (Scalar) | Varies by Vocabulary | Asynchronous |
| **Audio** | 8 (Vector) | [0, 2047] | 12.5 Hz |

The `decode` method specifically validates that audio codes are within the valid range `[0, 2047]` before passing them to the detokenizer.

Sources: [src/liquid_audio/processor.py:170-175](), [src/liquid_audio/processor.py:189]()

---

# Page: Chat State Management

# Chat State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/liquid_audio/processor.py](src/liquid_audio/processor.py)

</details>



## Purpose and Scope

The `ChatState` class is a helper utility designed to manage conversational context and multi-turn interactions for the LFM2-Audio system. It serves as a high-level manager that coordinates between the `LFM2AudioProcessor` for data encoding and the `LFM2AudioModel` for generation. `ChatState` simplifies the process of building conversation history, applying chat templates, and formatting inputs for interleaved or sequential generation modes.

Sources: [README.md:23-23](), [src/liquid_audio/processor.py:184-187]()

## ChatState Class Implementation

The `ChatState` class implements the `Mapping` interface, allowing it to be unpacked directly into model generation methods using the `**` operator. It maintains several internal tensors that represent the conversation history across text and audio modalities.

### Core Data Structure

`ChatState` manages five primary input fields required by the `LFM2AudioModel`:
*   `text`: Text tokens for the conversation.
*   `audio_in`: Log-mel features for user audio input.
*   `audio_in_lens`: Lengths of individual audio segments in the input.
*   `audio_out`: Generated audio tokens (Mimi codes) from previous turns.
*   `modality_flag`: A sequence of flags indicating whether a token at a specific position is text or audio.

Sources: [src/liquid_audio/processor.py:185-185](), [src/liquid_audio/processor.py:194-201]()

### Code Entity Space Mapping

The following diagram bridges the high-level conversation concepts to the specific code entities within the `ChatState` and `LFM2AudioProcessor` classes.

```mermaid
graph TD
    subgraph "Natural Language Space"
        USER_MSG["User Message (Text/Audio)"]
        SYS_PROMPT["System Instructions"]
        HISTORY["Conversation History"]
    end

    subgraph "Code Entity Space: ChatState"
        CS_CLASS["ChatState Class"]
        NEW_TURN["new_turn(role)"]
        ADD_TEXT["add_text(text)"]
        ADD_AUDIO["add_audio(wav, sr)"]
        APPEND["append(text, audio_out, modality_flag)"]
        
        CS_CLASS --> NEW_TURN
        CS_CLASS --> ADD_TEXT
        CS_CLASS --> ADD_AUDIO
        CS_CLASS --> APPEND
    end

    subgraph "Code Entity Space: LFM2AudioProcessor"
        PROC_CLASS["LFM2AudioProcessor Class"]
        TEXT_TOK["text_tokenizer (AutoTokenizer)"]
        AUDIO_PROC["audio_processor (AudioToMelSpectrogramPreprocessor)"]
        MIMI["mimi (MimiModel)"]
        
        PROC_CLASS --> TEXT_TOK
        PROC_CLASS --> AUDIO_PROC
        PROC_CLASS --> MIMI
    end

    USER_MSG --> ADD_TEXT
    USER_MSG --> ADD_AUDIO
    SYS_PROMPT --> ADD_TEXT
    ADD_TEXT -.-> TEXT_TOK
    ADD_AUDIO -.-> AUDIO_PROC
    APPEND -.-> HISTORY
```

Sources: [src/liquid_audio/processor.py:34-46](), [src/liquid_audio/processor.py:184-205](), [src/liquid_audio/processor.py:230-244]()

## Lifecycle and Data Flow

The lifecycle of a `ChatState` object involves initializing with a processor, building a turn, and then either generating new content or appending existing tokens.

### Interaction Flow Diagram

This diagram illustrates how data flows through `ChatState` methods to prepare inputs for the `LFM2AudioModel`.

```mermaid
graph LR
    subgraph "Input Phase"
        INIT["ChatState.__init__"]
        NT["new_turn('user'|'assistant')"]
        AT["add_text()"]
        AA["add_audio()"]
        ET["end_turn()"]
    end

    subgraph "Model Phase"
        GEN["LFM2AudioModel.generate_interleaved(**chat)"]
    end

    subgraph "Update Phase"
        APP["ChatState.append()"]
    end

    INIT --> NT
    NT --> AT
    NT --> AA
    AT --> ET
    AA --> ET
    ET --> GEN
    GEN --> APP
    APP --> NT
```

Sources: [src/liquid_audio/processor.py:187-210](), [src/liquid_audio/processor.py:230-258](), [src/liquid_audio/processor.py:270-295]()

### Key Methods and Behaviors

| Method | Role | Implementation Detail |
| :--- | :--- | :--- |
| `new_turn(role)` | Starts a new turn in the chat. | Appends `<\|im_start\|>{role}\n` to the `text` tensor and updates `modality_flag`. [src/liquid_audio/processor.py:230-238]() |
| `add_text(text)` | Encodes and adds text. | Uses `self.proc.text.encode` to convert string to tokens. [src/liquid_audio/processor.py:240-244]() |
| `add_audio(wav, sr)` | Processes raw audio. | Uses `self.proc.audio` to generate mel features and appends to `audio_in`. [src/liquid_audio/processor.py:246-258]() |
| `end_turn()` | Finalizes current turn. | Appends `<\|im_end\|>\n` and updates flags. [src/liquid_audio/processor.py:260-268]() |
| `append(...)` | Integrates model output. | Concatenates generated text and audio tokens into the history tensors. [src/liquid_audio/processor.py:270-295]() |

Sources: [src/liquid_audio/processor.py:230-295]()

## Multi-turn State Management

`ChatState` is essential for maintaining consistency in multi-turn dialogues. When the model generates tokens (text or Mimi audio codes), they are not automatically part of the conversation history. The developer must manually use `ChatState.append()` to commit these tokens to the state before starting the next turn.

### Modality Detection in Output
During generation, the model yields tensors of varying shapes. `ChatState` logic (and usage examples) distinguishes these by their element count:
*   **Text Tokens**: `t.numel() == 1`. These are standard vocabulary indices.
*   **Audio Tokens**: `t.numel() == 8`. These represent 8 Mimi codebooks for a single audio frame.

Sources: [README.md:19-19](), [README.md:91-97]()

### Implementation of `append()`
The `append` method handles the complex task of aligning text and audio output tokens. It ensures that the `modality_flag` tensor correctly identifies the sequence of generated modalities, which is critical for the model to attend to the correct history buffers during the next generation turn.

```python
def append(
    self,
    text: torch.Tensor,
    audio_out: torch.Tensor,
    modality_flag: torch.Tensor,
) -> None:
    # Concatenates new tokens to existing self.text, self.audio_out, etc.
    ...
```

Sources: [src/liquid_audio/processor.py:270-295]()

## Usage Patterns

### Interleaved Generation (Speech-to-Speech)
For real-time interactions, `ChatState` is configured with a system prompt: `"Respond with interleaved text and audio."`.

1.  Initialize `ChatState`.
2.  Add system turn with instructions.
3.  Add user turn with `add_audio`.
4.  Generate using `model.generate_interleaved(**chat)`.
5.  Collect outputs and `append` to `ChatState`.

Sources: [README.md:72-113]()

### Sequential Generation (ASR/TTS)
For non-conversational tasks, the state is used to set the task context (e.g., `"Perform ASR."`).

1.  Add system turn with task instruction.
2.  Add user turn with input modality (audio for ASR, text for TTS).
3.  Generate using `model.generate_sequential(**chat)`.

Sources: [README.md:165-177](), [README.md:215-227]()

---

# Page: Conformer Audio Processing Pipeline

# Conformer Audio Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/liquid_audio/model/conformer/__init__.py](src/liquid_audio/model/conformer/__init__.py)
- [src/liquid_audio/model/conformer/encoder.py](src/liquid_audio/model/conformer/encoder.py)
- [src/liquid_audio/model/conformer/processor.py](src/liquid_audio/model/conformer/processor.py)

</details>



## Purpose and Scope

The Conformer Audio Processing Pipeline implements the core audio feature extraction system for the LFM2-Audio model. This pipeline transforms raw audio spectrograms into encoded representations suitable for downstream speech processing tasks. The implementation is based on the Conformer architecture from "Conformer: Convolution-augmented Transformer for Speech Recognition" and is adapted from NVIDIA NeMo.

For information about the broader LFM2 model architecture that uses these audio features, see [Core LFM2 Audio Architecture](#2).

Detailed technical specifications are covered in the following child pages:
- [Conformer Encoder Architecture](#3.1) — Detailed explanation of the `ConformerEncoder` class, its layers, attention mechanisms, and streaming capabilities.
- [Audio Preprocessing](#3.2) — Documentation of the audio preprocessing pipeline including `AudioToMelSpectrogramPreprocessor` and feature extraction.
- [Attention Mechanisms](#3.3) — Explanation of multi-head attention implementations including relative positional encoding and local attention.
- [Subsampling and Core Modules](#3.4) — Documentation of the subsampling strategies (e.g., `ConvSubsampling`) and core `ConformerLayer` components.

## System Architecture Overview

The Conformer pipeline processes audio through multiple stages, from raw spectrograms to encoded representations. The `ConformerEncoder` acts as the primary orchestrator for these stages.

### Audio Pipeline Flow

```mermaid
graph TB
    subgraph "Input Processing"
        RAW["Raw Audio Spectrograms<br/>(B, feat_in, T)"]
        CONFIG["ConformerEncoderConfig"]
    end
    
    subgraph "ConformerEncoder Pipeline"
        SUBSAMPLE["ConvSubsampling<br/>pre_encode"]
        POSENC["RelPositionalEncoding<br/>pos_enc"]
        LAYERS["ConformerLayer Stack<br/>layers[0..n_layers-1]"]
        PROJ["Output Projection<br/>out_proj"]
    end
    
    subgraph "Output"
        ENCODED["Encoded Audio<br/>(B, feat_out, T')"]
        LENGTHS["Sequence Lengths"]
    end
    
    subgraph "Streaming Support"
        CACHE_CH["cache_last_channel"]
        CACHE_TIME["cache_last_time"] 
        STREAM_CFG["CacheAwareStreamingConfig<br/>streaming_cfg"]
    end
    
    RAW --> SUBSAMPLE
    CONFIG --> SUBSAMPLE
    CONFIG --> POSENC
    CONFIG --> LAYERS
    
    SUBSAMPLE --> POSENC
    POSENC --> LAYERS
    LAYERS --> PROJ
    PROJ --> ENCODED
    LAYERS --> LENGTHS
    
    STREAM_CFG --> CACHE_CH
    STREAM_CFG --> CACHE_TIME
    CACHE_CH --> LAYERS
    CACHE_TIME --> LAYERS
```

Sources: [src/liquid_audio/model/conformer/encoder.py:59-150](), [src/liquid_audio/model/conformer/encoder.py:365-488]()

## ConformerEncoder Configuration and Core Class

The `ConformerEncoderConfig` dataclass defines all configuration parameters for the encoder, while the `ConformerEncoder` class implements the complete audio processing pipeline.

### ConformerEncoder Class Structure

```mermaid
graph TB
    subgraph "ConformerEncoder Class"
        INIT["ConformerEncoder.__init__"]
        FORWARD["ConformerEncoder.forward"]
        FORWARD_INT["ConformerEncoder.forward_internal"]
        STREAM_SETUP["ConformerEncoder.setup_streaming_params"]
        MASK_CREATE["ConformerEncoder._create_masks"]
    end
    
    subgraph "Key Components"
        PRE_ENC["pre_encode: ConvSubsampling"]
        POS_ENC["pos_enc: RelPositionalEncoding"]
        LAYER_LIST["layers: nn.ModuleList[ConformerLayer]"]
        OUT_PROJ["out_proj: nn.Linear"]
    end
    
    subgraph "Configuration"
        CFG["ConformerEncoderConfig"]
        STREAM_CFG["streaming_cfg: CacheAwareStreamingConfig"]
    end
    
    INIT --> PRE_ENC
    INIT --> POS_ENC  
    INIT --> LAYER_LIST
    INIT --> OUT_PROJ
    CFG --> INIT
    
    FORWARD --> FORWARD_INT
    FORWARD_INT --> MASK_CREATE
    STREAM_SETUP --> STREAM_CFG
```

Sources: [src/liquid_audio/model/conformer/encoder.py:31-58](), [src/liquid_audio/model/conformer/encoder.py:59-216]()

## Audio Preprocessing and Subsampling

The preprocessing stage converts input audio spectrograms into suitable representations for the Conformer layers through subsampling and dimensionality transformation. This involves the `AudioPreprocessor` interface and its implementations.

### Preprocessing Pipeline Flow

```mermaid
graph LR
    subgraph "Input Format"
        AUDIO_IN["audio_signal<br/>(B, feat_in, T)"]
        LEN_IN["length: Tensor"]
    end
    
    subgraph "Preprocessing Logic"
        TRANSPOSE["torch.transpose(1, 2)<br/>→ (B, T, feat_in)"]
        SUBSAMPLE_CHECK{"subsampling_factor > 1?"}
        CONV_SUB["ConvSubsampling<br/>or StackingSubsampling"]
        LINEAR_SUB["nn.Linear(feat_in, d_model)"]
    end
    
    subgraph "Output Format"
        AUDIO_OUT["audio_signal<br/>(B, T', d_model)"]
        LEN_OUT["updated lengths"]
    end
    
    AUDIO_IN --> TRANSPOSE
    TRANSPOSE --> SUBSAMPLE_CHECK
    SUBSAMPLE_CHECK -->|Yes| CONV_SUB
    SUBSAMPLE_CHECK -->|No| LINEAR_SUB
    CONV_SUB --> AUDIO_OUT
    LINEAR_SUB --> AUDIO_OUT
    LEN_IN --> LEN_OUT
```

Sources: [src/liquid_audio/model/conformer/processor.py:28-74](), [src/liquid_audio/model/conformer/encoder.py:625-637]()

For details, see [Audio Preprocessing](#3.2) and [Subsampling and Core Modules](#3.4).

## Core Conformer Layer Processing

The heart of the Conformer architecture consists of stacked `ConformerLayer` modules that combine feed-forward networks, multi-head attention, and convolutional modules.

### Layer Processing Flow

Each audio sequence passes through multiple Conformer layers with the following processing pattern:

```mermaid
graph TB
    subgraph "Per-Layer Processing"
        INPUT["Layer Input<br/>audio_signal"]
        FF1["Feed Forward 1"]
        ATTN["Multi-Head Attention<br/>self_attn"]
        CONV["Convolutional Module"]
        FF2["Feed Forward 2"]
        OUTPUT["Layer Output"]
        
        CACHE_IN["cache_last_channel[lth]<br/>cache_last_time[lth]"]
        CACHE_OUT["Updated Caches"]
    end
    
    subgraph "Supporting Components"
        POS_EMB["pos_emb"]
        ATT_MASK["att_mask"]
        PAD_MASK["pad_mask"]
    end
    
    INPUT --> FF1
    FF1 --> ATTN
    ATTN --> CONV
    CONV --> FF2
    FF2 --> OUTPUT
    
    POS_EMB --> ATTN
    ATT_MASK --> ATTN
    PAD_MASK --> ATTN
    CACHE_IN --> ATTN
    ATTN --> CACHE_OUT
```

Sources: [src/liquid_audio/model/conformer/encoder.py:673-706](), [src/liquid_audio/model/conformer/encoder.py:447-469]()

For details, see [Conformer Encoder Architecture](#3.1).

## Streaming and Caching Support

The Conformer encoder provides comprehensive streaming support for real-time audio processing through sophisticated caching mechanisms defined in `CacheAwareStreamingConfig`.

### Cache State Management

```mermaid
graph TB
    subgraph "Cache Inputs"
        CACHE_CH_IN["cache_last_channel<br/>(n_layers, B, cache_size, d_model)"]
        CACHE_TIME_IN["cache_last_time<br/>(n_layers, B, d_model, conv_context)"]
        CACHE_LEN_IN["cache_last_channel_len<br/>(B,)"]
    end
    
    subgraph "Processing"
        LAYER_PROC["Layer Processing<br/>with Cache Updates"]
        CACHE_TRIM["Cache Trimming<br/>streaming_cfg.cache_drop_size"]
    end
    
    subgraph "Cache Outputs"
        CACHE_CH_OUT["cache_last_channel_next"]
        CACHE_TIME_OUT["cache_last_time_next"]
        CACHE_LEN_OUT["cache_last_channel_next_len"]
    end
    
    CACHE_CH_IN --> LAYER_PROC
    CACHE_TIME_IN --> LAYER_PROC
    CACHE_LEN_IN --> LAYER_PROC
    
    LAYER_PROC --> CACHE_TRIM
    CACHE_TRIM --> CACHE_CH_OUT
    CACHE_TRIM --> CACHE_TIME_OUT
    CACHE_TRIM --> CACHE_LEN_OUT
```

Sources: [src/liquid_audio/model/conformer/encoder.py:924-1069](), [src/liquid_audio/model/conformer/utils.py:28-40]()

For details, see [Conformer Encoder Architecture](#3.1).

---

# Page: Conformer Encoder Architecture

# Conformer Encoder Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/liquid_audio/model/conformer/encoder.py](src/liquid_audio/model/conformer/encoder.py)
- [src/liquid_audio/model/conformer/processor.py](src/liquid_audio/model/conformer/processor.py)
- [src/liquid_audio/model/conformer/utils.py](src/liquid_audio/model/conformer/utils.py)

</details>



This document provides a detailed explanation of the `ConformerEncoder` class, its layers, attention mechanisms, and streaming capabilities. The Conformer encoder is the core audio processing component that transforms audio features into encoded representations for the LFM2-Audio model.

For information about audio preprocessing and feature extraction, see [Audio Preprocessing](3.2). For details about the attention mechanisms used within Conformer layers, see [Attention Mechanisms](3.3).

## ConformerEncoder Architecture Overview

The `ConformerEncoder` class implements the Conformer architecture based on the paper "Conformer: Convolution-augmented Transformer for Speech Recognition". It combines convolutional and self-attention mechanisms to process audio sequences effectively.

```mermaid
graph TB
    subgraph "ConformerEncoder Class [src/liquid_audio/model/conformer/encoder.py]"
        CONFIG["ConformerEncoderConfig [line 32]"]
        INIT["__init__() [line 176]"]
        FORWARD["forward() [line 488]"]
        FORWARD_INT["forward_internal() [line 654]"]
        
        CONFIG --> INIT
        INIT --> FORWARD
        FORWARD --> FORWARD_INT
    end
    
    subgraph "Core Components"
        PRE_ENCODE["pre_encode (ConvSubsampling) [line 211]"]
        POS_ENC["pos_enc (RelPositionalEncoding) [line 271]"]
        LAYERS["layers (ModuleList[ConformerLayer]) [line 353]"]
        OUT_PROJ["out_proj (Linear) [line 444]"]
        
        INIT --> PRE_ENCODE
        INIT --> POS_ENC
        INIT --> LAYERS
        INIT --> OUT_PROJ
    end
    
    subgraph "Streaming Support"
        STREAMING_CFG["streaming_cfg (CacheAwareStreamingConfig) [line 458]"]
        SETUP_STREAMING["setup_streaming_params() [line 1031]"]
        CACHE_STATE["get_initial_cache_state() [line 924]"]
        
        INIT --> STREAMING_CFG
        INIT --> SETUP_STREAMING
        STREAMING_CFG --> CACHE_STATE
    end
    
    subgraph "Input Processing"
        AUDIO_IN["audio_signal (B, feat_in, T)"]
        LENGTH_IN["length (B,)"]
        
        AUDIO_IN --> FORWARD
        LENGTH_IN --> FORWARD
    end
    
    subgraph "Output"
        ENCODED_OUT["encoded (B, d_model, T_out)"]
        LENGTH_OUT["encoded_lengths (B,)"]
        
        FORWARD_INT --> ENCODED_OUT
        FORWARD_INT --> LENGTH_OUT
    end
```

**Sources:** [src/liquid_audio/model/conformer/encoder.py:32-57](), [src/liquid_audio/model/conformer/encoder.py:176-486](), [src/liquid_audio/model/conformer/encoder.py:488-750](), [src/liquid_audio/model/conformer/encoder.py:924-1069]()

## ConformerLayer Structure

Each `ConformerLayer` implements the core Conformer block with a specific arrangement of feed-forward, attention, and convolution modules.

```mermaid
graph LR
    subgraph "ConformerLayer [src/liquid_audio/model/conformer/modules.py:28]"
        INPUT["x (B, T, d_model)"]
        
        subgraph "Feed Forward 1"
            NORM_FF1["norm_feed_forward1 (LayerNorm) [line 73]"]
            FF1["feed_forward1 (ConformerFeedForward) [line 75]"]
        end
        
        subgraph "Multi-Head Attention"
            NORM_ATT["norm_self_att (LayerNorm) [line 78]"]
            SELF_ATTN["self_attn (RelPositionMultiHeadAttention) [line 80]"]
        end
        
        subgraph "Convolution"
            NORM_CONV["norm_conv (LayerNorm) [line 84]"]
            CONV["conv (ConformerConvolution) [line 86]"]
        end
        
        subgraph "Feed Forward 2"
            NORM_FF2["norm_feed_forward2 (LayerNorm) [line 92]"]
            FF2["feed_forward2 (ConformerFeedForward) [line 94]"]
        end
        
        NORM_OUT["norm_out (LayerNorm) [line 97]"]
        OUTPUT["output (B, T, d_model)"]
        
        INPUT --> NORM_FF1
        NORM_FF1 --> FF1
        FF1 --> NORM_ATT
        NORM_ATT --> SELF_ATTN
        SELF_ATTN --> NORM_CONV
        NORM_CONV --> CONV
        CONV --> NORM_FF2
        NORM_FF2 --> FF2
        FF2 --> NORM_OUT
        NORM_OUT --> OUTPUT
    end
```

**Sources:** [src/liquid_audio/model/conformer/modules.py:28-151](), [src/liquid_audio/model/conformer/modules.py:153-227]()

## Core Module Components

### ConformerConvolution

The `ConformerConvolution` module implements depthwise separable convolution with gated linear units:

| Component | Class | Purpose |
|-----------|-------|---------|
| Pointwise Conv 1 | `nn.Conv1d` | Expands channels by 2x [src/liquid_audio/model/conformer/modules.py:281]() |
| GLU Activation | `nn.functional.glu` | Gated linear unit [src/liquid_audio/model/conformer/modules.py:339]() |
| Depthwise Conv | `CausalConv1D` | Depthwise convolution with causal masking [src/liquid_audio/model/conformer/modules.py:289]() |
| Batch Normalization | `nn.BatchNorm1d` | Normalization layer [src/liquid_audio/model/conformer/modules.py:304]() |
| Activation | `nn.SiLU` | Swish activation [src/liquid_audio/model/conformer/modules.py:307]() |
| Pointwise Conv 2 | `nn.Conv1d` | Projects back to d_model [src/liquid_audio/model/conformer/modules.py:310]() |

**Sources:** [src/liquid_audio/model/conformer/modules.py:229-358]()

### ConformerFeedForward

The feed-forward network uses a simple two-layer MLP with SiLU activation:

| Layer | Purpose |
|-------|---------|
| `linear1` | Expands from `d_model` to `d_ff` [src/liquid_audio/model/conformer/modules.py:378]() |
| `activation` | SiLU activation function [src/liquid_audio/model/conformer/modules.py:382]() |
| `dropout` | Regularization [src/liquid_audio/model/conformer/modules.py:383]() |
| `linear2` | Projects back to `d_model` [src/liquid_audio/model/conformer/modules.py:384]() |

**Sources:** [src/liquid_audio/model/conformer/modules.py:360-391]()

### CausalConv1D

The `CausalConv1D` class extends `nn.Conv1d` to support causal convolution with controllable left and right context. It manages padding to ensure causality during inference:

```python
# Padding configuration in CausalConv1D.__init__
self._left_padding = padding[0]   # Left context size
self._right_padding = padding[1]  # Right context size
```

**Sources:** [src/liquid_audio/model/conformer/modules.py:393-471]()

## Streaming and Caching Support

The `ConformerEncoder` supports streaming inference through a sophisticated caching mechanism defined by `CacheAwareStreamingConfig`.

```mermaid
graph TB
    subgraph "Streaming Configuration [src/liquid_audio/model/conformer/utils.py]"
        STREAMING_CFG["CacheAwareStreamingConfig [line 43]"]
        CHUNK_SIZE["chunk_size [line 44]"]
        SHIFT_SIZE["shift_size [line 47]"]
        CACHE_SIZE["last_channel_cache_size [line 52]"]
        DROP_SIZE["cache_drop_size [line 51]"]
        
        STREAMING_CFG --> CHUNK_SIZE
        STREAMING_CFG --> SHIFT_SIZE
        STREAMING_CFG --> CACHE_SIZE
        STREAMING_CFG --> DROP_SIZE
    end
    
    subgraph "Cache Management [src/liquid_audio/model/conformer/encoder.py]"
        INIT_CACHE["get_initial_cache_state() [line 924]"]
        CHANNEL_CACHE["cache_last_channel (layers, B, T_cache, d_model)"]
        TIME_CACHE["cache_last_time (layers, B, d_model, T_cache)"]
        CACHE_LEN["cache_last_channel_len (B,)"]
        
        INIT_CACHE --> CHANNEL_CACHE
        INIT_CACHE --> TIME_CACHE
        INIT_CACHE --> CACHE_LEN
    end
```

**Sources:** [src/liquid_audio/model/conformer/utils.py:42-65](), [src/liquid_audio/model/conformer/encoder.py:924-1069]()

## Configuration Parameters

The `ConformerEncoderConfig` dataclass defines all configuration parameters:

| Parameter Group | Key Parameters | Purpose |
|----------------|----------------|---------|
| Architecture | `d_model`, `n_layers`, `n_heads` | Model dimensions [src/liquid_audio/model/conformer/encoder.py:35-46]() |
| Subsampling | `subsampling`, `subsampling_factor` | Input downsampling [src/liquid_audio/model/conformer/encoder.py:37-38]() |
| Attention | `self_attention_model`, `att_context_size` | Attention configuration [src/liquid_audio/model/conformer/encoder.py:45-47]() |
| Convolution | `conv_kernel_size`, `conv_context_size` | Convolution settings [src/liquid_audio/model/conformer/encoder.py:51-53]() |
| Regularization | `dropout`, `dropout_att`, `dropout_emb` | Dropout rates [src/liquid_audio/model/conformer/encoder.py:54-57]() |
| Streaming | `causal_downsampling` | Streaming support [src/liquid_audio/model/conformer/encoder.py:40]() |

**Sources:** [src/liquid_audio/model/conformer/encoder.py:31-57]()

## Attention Model Types

The encoder supports three attention mechanisms defined in the configuration:

| Type | Description |
|------|-------------|
| `rel_pos` | Relative positional embedding and Transformer-XL [src/liquid_audio/model/conformer/encoder.py:91]() |
| `rel_pos_local_attn` | Relative positional embedding with local attention using overlapping chunks [src/liquid_audio/model/conformer/encoder.py:93]() |
| `abs_pos` | Absolute positional embedding and standard Transformer [src/liquid_audio/model/conformer/encoder.py:96]() |

The attention model can be changed dynamically using the `change_attention_model()` method, which reconfigures the internal layers and positional encodings.

**Sources:** [src/liquid_audio/model/conformer/encoder.py:89-99](), [src/liquid_audio/model/conformer/encoder.py:1071-1199]()

## Mask Creation and Context Management

The encoder creates attention and padding masks through the `_create_masks()` method, which handles both symmetric and chunked limited context.

```mermaid
graph LR
    subgraph "Mask Types"
        ATT_MASK["att_mask (attention masking)"]
        PAD_MASK["pad_mask (padding masking)"]
    end
    
    subgraph "Context Styles [src/liquid_audio/model/conformer/encoder.py]"
        REGULAR["regular (symmetric context) [line 859]"]
        CHUNKED["chunked_limited (chunk-based context) [line 881]"]
    end
    
    subgraph "Context Parameters"
        LEFT_CTX["att_context_size[0] (left context)"]
        RIGHT_CTX["att_context_size[1] (right context)"]
    end
    
    ATT_MASK --> REGULAR
    ATT_MASK --> CHUNKED
    REGULAR --> LEFT_CTX
    REGULAR --> RIGHT_CTX
    CHUNKED --> LEFT_CTX
    CHUNKED --> RIGHT_CTX
```

**Sources:** [src/liquid_audio/model/conformer/encoder.py:791-845](), [src/liquid_audio/model/conformer/encoder.py:859-905]()

---

# Page: Audio Preprocessing

# Audio Preprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/liquid_audio/model/conformer/encoder.py](src/liquid_audio/model/conformer/encoder.py)
- [src/liquid_audio/model/conformer/processor.py](src/liquid_audio/model/conformer/processor.py)
- [src/liquid_audio/processor.py](src/liquid_audio/processor.py)

</details>



This document covers the audio preprocessing pipeline that converts raw audio waveforms into mel spectrogram features for input to the Conformer encoder. The preprocessing system is implemented in the `AudioToMelSpectrogramPreprocessor` and `FilterbankFeatures` classes, which handle feature extraction, normalization, and formatting.

For information about the Conformer encoder that processes these features, see [Conformer Encoder Architecture](3.1). For details about attention mechanisms applied to the preprocessed features, see [Attention Mechanisms](3.3).

## Architecture Overview

The audio preprocessing system follows a modular design with abstract base classes and concrete implementations for mel spectrogram generation. It is integrated into the high-level `LFM2AudioProcessor` which coordinates both text and audio processing.

**Audio Preprocessing Architecture**
```mermaid
graph TD
    subgraph "Input Layer"
        RAW_AUDIO["Raw Audio Waveform<br/>(B, T)"]
        LENGTHS["Sequence Lengths<br/>(B,)"]
    end
    
    subgraph "Processor Container [LFM2AudioProcessor]"
        PROC_CONT["LFM2AudioProcessor<br/>src/liquid_audio/processor.py"]
    end
    
    subgraph "Preprocessing Interface"
        AUDIO_PROC["AudioPreprocessor<br/>(Abstract Base)"]
        MEL_PROC["AudioToMelSpectrogramPreprocessor<br/>src/liquid_audio/model/conformer/processor.py"]
        
        AUDIO_PROC --> MEL_PROC
    end
    
    subgraph "Feature Extraction"
        FILTERBANK["FilterbankFeatures"]
        FILTERBANK_TA["FilterbankFeaturesTA<br/>(TorchAudio variant)"]
        
        MEL_PROC --> FILTERBANK
        MEL_PROC --> FILTERBANK_TA
    end
    
    subgraph "Processing Steps"
        STFT["torch.stft()"]
        MEL_FILTER["Mel Filterbank<br/>librosa.filters.mel"]
        NORMALIZE["normalize_batch()"]
        
        FILTERBANK --> STFT
        FILTERBANK --> MEL_FILTER  
        FILTERBANK --> NORMALIZE
    end
    
    subgraph "Output Layer"
        MEL_FEATURES["Mel Spectrograms<br/>(B, D, T)"]
        OUT_LENGTHS["Output Lengths<br/>(B,)"]
    end
    
    RAW_AUDIO --> PROC_CONT
    PROC_CONT --> MEL_PROC
    MEL_PROC --> FILTERBANK
    PROCESSING_STEPS --> MEL_FEATURES
    PROCESSING_STEPS --> OUT_LENGTHS
    
    STFT --> MEL_FEATURES
    MEL_FILTER --> MEL_FEATURES
    NORMALIZE --> MEL_FEATURES
```

Sources: [src/liquid_audio/processor.py:34-46](), [src/liquid_audio/model/conformer/processor.py:28-74](), [src/liquid_audio/model/conformer/processor.py:75-177](), [src/liquid_audio/model/conformer/processor.py:271-410]()

## Core Components

### LFM2AudioProcessor Integration

The `LFM2AudioProcessor` acts as the primary entry point for audio data. It initializes the `AudioToMelSpectrogramPreprocessor` using a `PreprocessorConfig` object, which encapsulates all hyperparameters for the spectral analysis.

| Component | Role | Source |
|-----------|------|--------|
| `LFM2AudioProcessor` | Top-level container for text and audio processing | [src/liquid_audio/processor.py:34-54]() |
| `PreprocessorConfig` | Dataclass for mel-spectrogram hyperparameters | [src/liquid_audio/processor.py:19-31]() |
| `audio` property | Accessor for the underlying audio preprocessor | [src/liquid_audio/processor.py:97-99]() |

Sources: [src/liquid_audio/processor.py:34-54](), [src/liquid_audio/processor.py:19-31]()

### AudioPreprocessor Base Class

The `AudioPreprocessor` serves as an abstract base class defining the interface for audio preprocessing modules. It handles dtype management and provides the forward pass structure.

| Component | Purpose | Key Features |
|-----------|---------|--------------|
| `dtype_sentinel_tensor` | Dtype detection | Determines output precision while maintaining float32 processing |
| `torch_windows` | Window functions | Supports hann, hamming, blackman, bartlett windowing |
| `forward()` | Main interface | Ensures float32 input, delegates to `get_features()` |

The base class enforces float32 processing internally while supporting various output dtypes, issuing warnings when inputs are not float32 to maintain numerical stability [src/liquid_audio/model/conformer/processor.py:62-68]().

Sources: [src/liquid_audio/model/conformer/processor.py:28-74]()

### AudioToMelSpectrogramPreprocessor

This is the main preprocessing class that users interact with. It configures and wraps the `FilterbankFeatures` implementation, supporting both standard and TorchAudio variants.

**Key Configuration Parameters:**

| Parameter | Default | Description |
|-----------|---------|-------------|
| `sample_rate` | 16000 | Input audio sample rate in Hz |
| `window_size` | 0.02 | STFT window size in seconds |
| `window_stride` | 0.01 | STFT hop length in seconds |
| `features` | 64 | Number of mel filterbank channels |
| `n_fft` | auto | FFT size (power of 2 ≥ window size) |
| `normalize` | "per_feature" | Normalization strategy |
| `log` | True | Apply log transformation |
| `pad_to` | 16 | Pad output to multiple of this value |

Sources: [src/liquid_audio/model/conformer/processor.py:178-254]()

### FilterbankFeatures

The core feature extraction engine that implements the mel spectrogram computation pipeline. This class handles the detailed STFT computation, mel filterbank application, and various preprocessing augmentations.

**Processing Configuration:**

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| Windowing | `torch.stft()` with configurable windows | Frequency domain conversion |
| Preemphasis | `x[1:] - preemph * x[:-1]` | High-frequency emphasis |
| Mel Filterbanks | `librosa.filters.mel()` | Perceptually-motivated frequency bins |
| Dithering | Gaussian noise addition | Training regularization |
| Narrowband Augmentation | High-frequency masking | Robustness to bandwidth limitations |

Sources: [src/liquid_audio/model/conformer/processor.py:271-410]()

## Processing Pipeline

The preprocessing pipeline transforms raw audio through multiple stages to produce mel spectrogram features.

**Mel Spectrogram Generation Pipeline**
```mermaid
graph LR
    subgraph "Input Processing"
        INPUT["input_signal<br/>(B, T)"]
        PAD["STFT Padding<br/>stft_pad_amount"]
        DITHER["Dithering<br/>+ noise * dither"]
        PREEMPH["Preemphasis<br/>x[1:] - α*x[:-1]"]
        
        INPUT --> PAD
        PAD --> DITHER
        DITHER --> PREEMPH
    end
    
    subgraph "Spectral Analysis"
        STFT["torch.stft()<br/>n_fft, hop_length"]
        MAGNITUDE["Magnitude<br/>sqrt(real² + imag²)"]
        POWER["Power Spectrum<br/>x^mag_power"]
        
        PREEMPH --> STFT
        STFT --> MAGNITUDE
        MAGNITUDE --> POWER
    end
    
    subgraph "Mel Transformation"
        MATMUL["torch.matmul(fb, x)<br/>Apply Mel Filterbank"]
        LOG["Log Transform<br/>log(x + guard)"]
        
        POWER --> MATMUL
        MATMUL --> LOG
    end
    
    subgraph "Post-Processing"
        SPLICE["Frame Splicing<br/>splice_frames()"]
        NORM["Normalization<br/>normalize_batch()"]
        MASK["Sequence Masking<br/>mask beyond seq_len"]
        PAD_OUT["Padding<br/>pad to pad_to multiple"]
        
        LOG --> SPLICE
        SPLICE --> NORM
        NORM --> MASK
        MASK --> PAD_OUT
    end
    
    subgraph "Output"
        OUTPUT["mel_features<br/>(B, nfilt, T')"]
        LENGTHS["output_lengths<br/>(B,)"]
        
        PAD_OUT --> OUTPUT
        PAD_OUT --> LENGTHS
    end
```

Sources: [src/liquid_audio/model/conformer/processor.py:448-527]()

## Processing Steps Detail

### STFT Computation

The Short-Time Fourier Transform converts time-domain audio to frequency domain:

```python
# Configurable parameters from FilterbankFeatures.__init__
self.n_fft = n_fft or 2 ** math.ceil(math.log2(self.win_length))
self.stft_pad_amount = (self.n_fft - self.hop_length) // 2 if exact_pad else None
```

The STFT uses configurable windowing and padding strategies, with support for exact padding when `exact_pad=True` to ensure deterministic output lengths [src/liquid_audio/model/conformer/processor.py:336-342]().

Sources: [src/liquid_audio/model/conformer/processor.py:411-421](), [src/liquid_audio/model/conformer/processor.py:336-342]()

### Mel Filterbank Application

Mel filterbanks are precomputed using librosa and applied via matrix multiplication:

```python
# Filterbank creation
filterbanks = torch.tensor(
    librosa.filters.mel(
        sr=sample_rate, n_fft=self.n_fft, n_mels=nfilt, 
        fmin=lowfreq, fmax=highfreq, norm=mel_norm
    ), dtype=torch.float
).unsqueeze(0)

# Application in forward pass
x = torch.matmul(self.fb.to(x.dtype), x)
```

Sources: [src/liquid_audio/model/conformer/processor.py:363-369](), [src/liquid_audio/model/conformer/processor.py:494-496]()

### Normalization Strategies

The system supports multiple normalization approaches via the `normalize_batch()` function:

| Strategy | Description | Use Case |
|----------|-------------|----------|
| `"per_feature"` | Normalize each mel bin independently | Standard speech recognition |
| `"all_features"` | Global normalization across all features | Consistent scaling |
| `"fixed_mean"/"fixed_std"` | Use predetermined statistics | Deployment consistency |

Sources: [src/liquid_audio/model/conformer/processor.py:529-582]()

## Output Format

The preprocessing pipeline outputs mel spectrogram features with the following characteristics:

**Output Tensor Shapes:**
- **Mel Features**: `(batch_size, n_mels, time_frames)`
- **Sequence Lengths**: `(batch_size,)`

**Time Dimension Calculation:**
```python
def get_seq_len(self, seq_len):
    pad_amount = self.stft_pad_amount * 2 if self.stft_pad_amount is not None else self.n_fft // 2 * 2
    seq_len = torch.floor_divide((seq_len + pad_amount - self.n_fft), self.hop_length)
    return seq_len.to(dtype=torch.long)
```

The output time dimension depends on the input length, STFT parameters, and padding configuration. With default settings (16kHz, 20ms window, 10ms hop), a 1-second audio clip produces approximately 100 time frames.

Sources: [src/liquid_audio/model/conformer/processor.py:438-442](), [src/liquid_audio/model/conformer/processor.py:514-527]()

---

# Page: Attention Mechanisms

# Attention Mechanisms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/liquid_audio/model/conformer/encoder.py](src/liquid_audio/model/conformer/encoder.py)
- [src/liquid_audio/model/conformer/mha.py](src/liquid_audio/model/conformer/mha.py)
- [src/liquid_audio/model/conformer/processor.py](src/liquid_audio/model/conformer/processor.py)

</details>



This document covers the multi-head attention implementations used within the Conformer encoder architecture of the LFM2-Audio system. It details the positional encoding strategies, attention computation methods, and their integration into the audio processing pipeline.

For information about the overall Conformer encoder architecture, see [Conformer Encoder Architecture](3.1). For details on how audio features are preprocessed before attention, see [Audio Preprocessing](3.2).

## Overview

The attention mechanisms in `liquid-audio` implement both standard and relative positional multi-head attention, designed specifically for processing sequential audio data. These implementations are adapted from NVIDIA NeMo and support both manual attention computation and PyTorch's scaled dot-product attention (SDPA) for improved performance.

## Attention Architecture Overview

The following diagram maps the logical attention components to their specific class implementations within the `mha.py` module.

```mermaid
graph TB
    subgraph "Positional Encoding Space"
        PE["PositionalEncoding [mha.py]"]
        RPE["RelPositionalEncoding [mha.py]"]
    end
    
    subgraph "Attention Implementation Space"
        MHA["MultiHeadAttention [mha.py]"] 
        RPMHA["RelPositionMultiHeadAttention [mha.py]"]
    end
    
    subgraph "Internal Logic"
        QKV["forward_qkv()"]
        SCORES["Manual Score Calculation"]
        SDPA["torch.nn.functional.scaled_dot_product_attention"]
        OUT["linear_out Projection"]
    end
    
    subgraph "Input/Context"
        FEAT["Audio Features"]
        MASK["Attention Mask"]
        CACHE["KV Cache [update_cache()]"]
    end
    
    FEAT --> PE
    FEAT --> RPE
    PE --> MHA
    RPE --> RPMHA
    
    MHA --> QKV
    RPMHA --> QKV
    QKV --> CACHE
    CACHE --> SDPA
    CACHE --> SCORES
    SCORES --> OUT
    SDPA --> OUT
    
    MASK --> SDPA
    MASK --> SCORES
```

**Sources:** [src/liquid_audio/model/conformer/mha.py:1-458]()

## Positional Encoding Strategies

The system implements two distinct positional encoding approaches to help attention mechanisms understand temporal relationships in audio sequences.

### Fixed Sinusoidal Encoding

The `PositionalEncoding` class [src/liquid_audio/model/conformer/mha.py:45-53]() provides traditional fixed sinusoidal positional embeddings that are added to input features before attention computation.

| Parameter | Type | Description |
|-----------|------|-------------|
| `d_model` | int | Embedding dimension |
| `dropout_rate` | float | Dropout applied to combined embeddings |
| `max_len` | int | Maximum sequence length (default: 5000) |
| `xscale` | bool | Whether to scale input by sqrt(d_model) |
| `dropout_rate_emb` | float | Additional dropout for positional embeddings |

The `create_pe` method [src/liquid_audio/model/conformer/mha.py:67-80]() populates a buffer with sine and cosine values at different frequencies. During the forward pass [src/liquid_audio/model/conformer/mha.py:89-106](), these are sliced to match the input length and added to the feature tensor.

**Sources:** [src/liquid_audio/model/conformer/mha.py:45-106]()

### Relative Positional Encoding

The `RelPositionalEncoding` class [src/liquid_audio/model/conformer/mha.py:108-117]() implements relative positional encoding as described in Transformer-XL. Unlike absolute encoding, it encodes relative distances between positions.

Key implementation details:
- **Buffer Size**: Generates `2*length-1` position encodings to cover relative distances from `-(L-1)` to `(L-1)` [src/liquid_audio/model/conformer/mha.py:121-127]().
- **Slicing Logic**: The `forward` method [src/liquid_audio/model/conformer/mha.py:129-152]() calculates a `center_pos` and slices the encoding buffer relative to the input and cache lengths.

**Sources:** [src/liquid_audio/model/conformer/mha.py:108-153]()

## Multi-Head Attention Implementation

### Standard Multi-Head Attention

The `MultiHeadAttention` class [src/liquid_audio/model/conformer/mha.py:155-175]() provides the core attention mechanism. It handles the projection of queries, keys, and values, manages streaming caches, and performs the attention calculation.

| Feature | Code Entity | Role |
|---------|-------------|------|
| **Projections** | `linear_q`, `linear_k`, `linear_v` [src/liquid_audio/model/conformer/mha.py:192-194]() | Linear transformations to head space |
| **Caching** | `update_cache()` [src/liquid_audio/model/conformer/mha.py:264-282]() | Concatenates new keys/values with history |
| **Fast Path** | `torch.nn.functional.scaled_dot_product_attention` [src/liquid_audio/model/conformer/mha.py:241-247]() | Optimized kernel execution |
| **Manual Path** | `matmul` + `softmax` [src/liquid_audio/model/conformer/mha.py:252-261]() | Fallback for custom masking or older hardware |

**Sources:** [src/liquid_audio/model/conformer/mha.py:155-313]()

### Relative Position Multi-Head Attention

The `RelPositionMultiHeadAttention` class [src/liquid_audio/model/conformer/mha.py:315-335]() extends standard attention with relative positional encoding support. This implementation follows the Transformer-XL approach with learnable bias parameters to decouple content and position.

#### Specialized Components

1. **Positional Linear Transformation**: `linear_pos` [src/liquid_audio/model/conformer/mha.py:343]() projects positional embeddings into the head space.
2. **Learnable Biases**: `pos_bias_u` and `pos_bias_v` [src/liquid_audio/model/conformer/mha.py:345-346]() are used for content-based and position-based attention terms respectively.
3. **Relative Shift**: The `rel_shift()` method [src/liquid_audio/model/conformer/mha.py:448-458]() performs a tensor manipulation to align relative position scores with the attention matrix.

```mermaid
graph TB
    subgraph "RelPositionMultiHeadAttention Code Flow"
        INPUT["forward(query, key, value, pos_emb)"]
        QKV["forward_qkv() [src/liquid_audio/model/conformer/mha.py:375]"]
        POS_P["linear_pos(pos_emb) [src/liquid_audio/model/conformer/mha.py:377]"]
        
        subgraph "Score Calculation [src/liquid_audio/model/conformer/mha.py:384-405]"
            TERM_AC["(Q + pos_bias_u) * K^T"]
            TERM_BD["(Q + pos_bias_v) * P^T"]
            SHIFT["rel_shift(TERM_BD)"]
            TOTAL["TERM_AC + SHIFT"]
        end
        
        SOFTMAX["Softmax + Dropout"]
        OUT["linear_out"]
    end
    
    INPUT --> QKV
    INPUT --> POS_P
    QKV --> TERM_AC
    QKV --> TERM_BD
    POS_P --> TERM_BD
    TERM_BD --> SHIFT
    TERM_AC --> TOTAL
    SHIFT --> TOTAL
    TOTAL --> SOFTMAX
    SOFTMAX --> OUT
```

**Sources:** [src/liquid_audio/model/conformer/mha.py:315-458]()

## Streaming and Caching Support

Both attention implementations support streaming inference through key-value caching mechanisms managed in the `update_cache` function [src/liquid_audio/model/conformer/mha.py:264-282]().

### Cache Logic
- **Concatenation**: If a cache exists, the new key/value tensors are concatenated with the cached ones along the time dimension [src/liquid_audio/model/conformer/mha.py:273-274]().
- **Pruning**: The `cache_drop_size` parameter allows dropping older entries from the beginning of the sequence to maintain a fixed-size context window [src/liquid_audio/model/conformer/mha.py:277-280]().

### Precision and Numerical Stability

The `avoid_float16_autocast_context` utility [src/liquid_audio/model/conformer/utils.py:25-40]() is used within attention blocks to prevent numerical instability. It ensures that attention scores are computed in `bfloat16` or `float32` even if the rest of the model is using `float16` autocast, which is critical for the large dynamic range of attention weights.

**Sources:** [src/liquid_audio/model/conformer/mha.py:218-220](), [src/liquid_audio/model/conformer/utils.py:25-40]()

## Integration with Conformer Architecture

These attention mechanisms are instantiated within the `ConformerLayer` [src/liquid_audio/model/conformer/modules.py:26](). The `ConformerEncoder` configures these layers based on the `self_attention_model` parameter [src/liquid_audio/model/conformer/encoder.py:89-99]():

- `rel_pos`: Uses `RelPositionMultiHeadAttention` with `RelPositionalEncoding`.
- `abs_pos`: Uses standard `MultiHeadAttention` with `PositionalEncoding`.
- `rel_pos_local_attn`: Implements local attention using overlapping chunks, constrained by the `att_context_size` [src/liquid_audio/model/conformer/encoder.py:104-107]().

**Sources:** [src/liquid_audio/model/conformer/encoder.py:59-150](), [src/liquid_audio/model/conformer/mha.py:1-458]()

---

# Page: Subsampling and Core Modules

# Subsampling and Core Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/liquid_audio/model/conformer/modules.py](src/liquid_audio/model/conformer/modules.py)
- [src/liquid_audio/model/conformer/subsampling.py](src/liquid_audio/model/conformer/subsampling.py)

</details>



This document covers the subsampling strategies and core building blocks that form the foundation of the Conformer audio processing pipeline. The subsampling components reduce temporal resolution of input features, while the core modules implement the fundamental layers used throughout Conformer blocks.

For information about the overall Conformer encoder architecture, see [Conformer Encoder Architecture](). For details about attention mechanisms used within these modules, see [Attention Mechanisms]().

## Subsampling Strategies

The `ConvSubsampling` class provides multiple approaches for downsampling input audio features before they enter the main Conformer layers. This reduces computational cost and helps the model focus on longer-range dependencies.

### Subsampling Strategy Overview

```mermaid
graph TB
    subgraph "ConvSubsampling Class [src/liquid_audio/model/conformer/subsampling.py]"
        CONV_SUB["ConvSubsampling"]
        VGGNET["vggnet"]
        STRIDING["striding"] 
        DW_STRIDING["dw_striding"]
        STRIDING_CONV1D["striding_conv1d"]
        DW_STRIDING_CONV1D["dw_striding_conv1d"]
        
        CONV_SUB --> VGGNET
        CONV_SUB --> STRIDING
        CONV_SUB --> DW_STRIDING  
        CONV_SUB --> STRIDING_CONV1D
        CONV_SUB --> DW_STRIDING_CONV1D
    end
    
    subgraph "Supporting Components"
        MASKED_CONV["MaskedConvSequential"]
        CAUSAL_CONV2D["CausalConv2D"]
        CALC_LENGTH["calc_length()"]
    end
    
    subgraph "Input Processing"
        FEAT_IN["feat_in (input features)"]
        LENGTHS["sequence lengths"]
    end
    
    subgraph "Output"
        FEAT_OUT["feat_out (downsampled)"]
        OUT_LENGTHS["output lengths"]
    end
    
    FEAT_IN --> CONV_SUB
    LENGTHS --> CONV_SUB
    CONV_SUB --> FEAT_OUT
    CONV_SUB --> OUT_LENGTHS
    
    MASKED_CONV -.-> CONV_SUB
    CAUSAL_CONV2D -.-> DW_STRIDING
    CAUSAL_CONV2D -.-> STRIDING
    CALC_LENGTH -.-> CONV_SUB
```

Sources: [src/liquid_audio/model/conformer/subsampling.py:28-344]()

### Subsampling Method Comparison

| Method | Type | Characteristics | Use Case |
|--------|------|----------------|----------|
| `vggnet` | 2D Conv + MaxPool | Traditional CNN approach with pooling | General purpose, well-tested [src/liquid_audio/model/conformer/subsampling.py:77-107]() |
| `striding` | Strided 2D Conv | Direct strided convolutions | Efficient, learnable downsampling [src/liquid_audio/model/conformer/subsampling.py:183-228]() |
| `dw_striding` | Depthwise + Pointwise | Separable convolutions for efficiency | Mobile/edge deployment [src/liquid_audio/model/conformer/subsampling.py:108-181]() |
| `striding_conv1d` | 1D Strided Conv | Direct 1D temporal processing | Temporal-focused tasks [src/liquid_audio/model/conformer/subsampling.py:230-273]() |
| `dw_striding_conv1d` | Depthwise 1D Conv | Most efficient 1D approach | Lightweight temporal processing [src/liquid_audio/model/conformer/subsampling.py:275-320]() |

Sources: [src/liquid_audio/model/conformer/subsampling.py:77-320]()

### Chunking and Memory Management

The `ConvSubsampling` class includes memory management for large inputs through chunking mechanisms, specifically to avoid PyTorch's 2^31 element limit in convolution kernels.

```mermaid
graph LR
    subgraph "Input Chunking Logic"
        LARGE_INPUT["Large Input Tensor"]
        CHUNK_FACTOR["subsampling_conv_chunking_factor"]
        AUTO_CHUNK["Auto Chunking (2^31 limit)"]
        MANUAL_CHUNK["Manual Chunking"]
        
        LARGE_INPUT --> CHUNK_FACTOR
        CHUNK_FACTOR --> AUTO_CHUNK
        CHUNK_FACTOR --> MANUAL_CHUNK
    end
    
    subgraph "Chunking Methods [src/liquid_audio/model/conformer/subsampling.py]"
        BATCH_SPLIT["conv_split_by_batch()"]
        CHANNEL_SPLIT["conv_split_by_channel()"]
        
        AUTO_CHUNK --> BATCH_SPLIT
        MANUAL_CHUNK --> BATCH_SPLIT
        BATCH_SPLIT --> CHANNEL_SPLIT
    end
    
    subgraph "Processing"
        CONV_PROCESS["Parallel Conv Processing"]
        CONCAT["torch.cat() Results"]
        
        BATCH_SPLIT --> CONV_PROCESS
        CHANNEL_SPLIT --> CONV_PROCESS
        CONV_PROCESS --> CONCAT
    end
```

Sources: [src/liquid_audio/model/conformer/subsampling.py:365-533]()

## Core Conformer Modules

The core modules implement the fundamental building blocks used throughout the Conformer architecture. Each module serves a specific purpose in the overall processing pipeline.

### Module Architecture Overview

```mermaid
graph TB
    subgraph "ConformerLayer Structure [src/liquid_audio/model/conformer/modules.py]"
        LAYER["ConformerLayer"]
        
        subgraph "Feed Forward Path"
            FF1["ConformerFeedForward (1st)"]
            FF2["ConformerFeedForward (2nd)"]
            NORM_FF1["norm_feed_forward1"]
            NORM_FF2["norm_feed_forward2"]
        end
        
        subgraph "Attention Path"
            ATTN["RelPositionMultiHeadAttention"]
            NORM_ATTN["norm_self_att"]
        end
        
        subgraph "Convolution Path"
            CONV["ConformerConvolution"]
            NORM_CONV["norm_conv"]
        end
        
        subgraph "Residual & Normalization"
            DROPOUT["nn.Dropout"]
            NORM_OUT["norm_out"]
            RESIDUAL["Residual Connections"]
        end
    end
    
    INPUT["Input (B, T, d_model)"] --> NORM_FF1
    NORM_FF1 --> FF1
    FF1 --> DROPOUT
    DROPOUT --> RESIDUAL
    
    RESIDUAL --> NORM_ATTN
    NORM_ATTN --> ATTN
    ATTN --> DROPOUT
    DROPOUT --> RESIDUAL
    
    RESIDUAL --> NORM_CONV  
    NORM_CONV --> CONV
    CONV --> DROPOUT
    DROPOUT --> RESIDUAL
    
    RESIDUAL --> NORM_FF2
    NORM_FF2 --> FF2
    FF2 --> DROPOUT
    DROPOUT --> RESIDUAL
    
    RESIDUAL --> NORM_OUT
    NORM_OUT --> OUTPUT["Output (B, T, d_model)"]
```

Sources: [src/liquid_audio/model/conformer/modules.py:28-227]()

### ConformerConvolution Module

The `ConformerConvolution` module implements the convolutional component with depthwise separable convolutions and GLU (Gated Linear Unit) activation.

```mermaid
graph LR
    subgraph "ConformerConvolution Pipeline [src/liquid_audio/model/conformer/modules.py]"
        INPUT_CONV["Input (B, T, d_model)"]
        TRANSPOSE1["transpose(1, 2)"]
        PW_CONV1["pointwise_conv1"]
        GLU_ACT["GLU Activation"]
        DW_CONV["CausalConv1D (depthwise)"]
        BATCH_NORM["batch_norm / layer_norm"]
        SILU["nn.SiLU()"]
        PW_CONV2["pointwise_conv2"]
        TRANSPOSE2["transpose(1, 2)"]
        OUTPUT_CONV["Output (B, T, d_model)"]
    end
    
    INPUT_CONV --> TRANSPOSE1
    TRANSPOSE1 --> PW_CONV1
    PW_CONV1 --> GLU_ACT
    GLU_ACT --> DW_CONV
    DW_CONV --> BATCH_NORM
    BATCH_NORM --> SILU
    SILU --> PW_CONV2
    PW_CONV2 --> TRANSPOSE2
    TRANSPOSE2 --> OUTPUT_CONV
    
    subgraph "Configuration Options"
        KERNEL_SIZE["kernel_size"]
        NORM_TYPE["norm_type"]
        CAUSAL["CausalConv1D support"]
        
        KERNEL_SIZE -.-> DW_CONV
        NORM_TYPE -.-> BATCH_NORM
        CAUSAL -.-> DW_CONV
    end
```

Sources: [src/liquid_audio/model/conformer/modules.py:229-344]()

### CausalConv1D Implementation

The `CausalConv1D` class extends `nn.Conv1d` to provide causal convolution support for streaming applications, ensuring that output at time $t$ only depends on inputs from time $\le t$.

```mermaid
graph TB
    subgraph "CausalConv1D Features [src/liquid_audio/model/conformer/modules.py]"
        BASE["nn.Conv1d"]
        CAUSAL_CONV["CausalConv1D"]
        
        BASE --> CAUSAL_CONV
        
        subgraph "Padding Management"
            LEFT_PAD["_left_padding"]
            RIGHT_PAD["_right_padding"]
            AUTO_PAD["Automatic padding calculation"]
            
            AUTO_PAD --> LEFT_PAD
            AUTO_PAD --> RIGHT_PAD
        end
        
        subgraph "Cache Management"
            CACHE_UPDATE["update_cache()"]
            MAX_CACHE["_max_cache_len"]
            CACHE_DROP["cache_drop_size"]
            
            CACHE_UPDATE --> MAX_CACHE
            CACHE_UPDATE --> CACHE_DROP
        end
        
        subgraph "Forward Processing"
            UPDATE["update_cache()"]
            SUPER_FORWARD["super().forward()"]
            
            UPDATE --> SUPER_FORWARD
        end
    end
    
    CAUSAL_CONV --> LEFT_PAD
    CAUSAL_CONV --> CACHE_UPDATE
    CAUSAL_CONV --> UPDATE
```

Sources: [src/liquid_audio/model/conformer/modules.py:393-471]()

## Data Flow and Integration

The subsampling and core modules work together to process audio features through the Conformer pipeline.

### Processing Pipeline Integration

```mermaid
graph TD
    subgraph "Input Stage"
        RAW_AUDIO["Raw Audio Features"]
        INPUT_LENGTHS["Input Lengths"]
    end
    
    subgraph "Subsampling Stage [src/liquid_audio/model/conformer/subsampling.py]"
        CONV_SUBSAMPLING["ConvSubsampling.forward()"]
        MASKED_CONV_SEQ["MaskedConvSequential"]
        SUBSAMPLE_OUT["Subsampled Features"]
        OUT_LENGTHS["Output Lengths"]
        
        RAW_AUDIO --> CONV_SUBSAMPLING
        INPUT_LENGTHS --> CONV_SUBSAMPLING
        CONV_SUBSAMPLING --> MASKED_CONV_SEQ
        MASKED_CONV_SEQ --> SUBSAMPLE_OUT
        MASKED_CONV_SEQ --> OUT_LENGTHS
    end
    
    subgraph "Conformer Processing [src/liquid_audio/model/conformer/modules.py]"
        CONFORMER_LAYERS["ConformerLayer Stack"]
        
        subgraph "Layer Components"
            FF_MODULE["ConformerFeedForward"]
            CONV_MODULE["ConformerConvolution"]  
            ATTN_MODULE["MultiHeadAttention"]
            CAUSAL_CONV["CausalConv1D"]
        end
        
        SUBSAMPLE_OUT --> CONFORMER_LAYERS
        CONFORMER_LAYERS --> FF_MODULE
        CONFORMER_LAYERS --> CONV_MODULE
        CONFORMER_LAYERS --> ATTN_MODULE
        CONV_MODULE --> CAUSAL_CONV
    end
    
    subgraph "Output Stage"
        ENCODED_FEATURES["Encoded Audio Features"]
        FINAL_LENGTHS["Final Sequence Lengths"]
    end
    
    CONFORMER_LAYERS --> ENCODED_FEATURES
    OUT_LENGTHS --> FINAL_LENGTHS
```

Sources: [src/liquid_audio/model/conformer/subsampling.py:351-404](), [src/liquid_audio/model/conformer/modules.py:153-226]()

### Memory and Performance Considerations

The implementation includes several optimizations for handling large-scale audio processing:

| Component | Optimization | Implementation |
|-----------|--------------|----------------|
| `ConvSubsampling` | Automatic chunking | [src/liquid_audio/model/conformer/subsampling.py:366-392]() |
| `CausalConv1D` | Cache management | [src/liquid_audio/model/conformer/modules.py:451-471]() |
| `MaskedConvSequential` | Length-aware processing | [src/liquid_audio/model/conformer/subsampling.py:558-606]() |
| `ConformerConvolution` | Efficient depthwise conv | [src/liquid_audio/model/conformer/modules.py:280-312]() |

The chunking mechanisms automatically detect when tensor operations would exceed PyTorch's 2^31 element limit and split processing accordingly, ensuring robust handling of long audio sequences.

Sources: [src/liquid_audio/model/conformer/subsampling.py:365-533](), [src/liquid_audio/model/conformer/modules.py:393-471]()

---

# Page: Demo Applications

# Demo Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/liquid_audio/demo/__init__.py](src/liquid_audio/demo/__init__.py)
- [src/liquid_audio/demo/chat.py](src/liquid_audio/demo/chat.py)
- [src/liquid_audio/demo/model.py](src/liquid_audio/demo/model.py)

</details>



This page covers the demonstration interfaces provided for interacting with the LFM2-Audio model. The demo applications showcase the model's speech-to-speech capabilities through web-based interfaces and provide examples of how to integrate the core LFM2 components into interactive applications.

For detailed documentation of the underlying LFM2 model architecture, see [Core LFM2 Audio Architecture](#2). For information about the Moshi inference system used in advanced demos, see [Moshi Inference System](#5).

## Overview

The demo applications provide user-friendly interfaces for experiencing the LFM2-Audio model's speech-to-speech capabilities. The primary demo is a web-based chat interface that enables real-time conversation with the model using voice input and output.

| Demo Type | Interface | Primary Use Case |
|-----------|-----------|------------------|
| Gradio Web Chat | Browser-based WebRTC | Real-time speech-to-speech conversation |
| Command Line | Terminal interface | Development and testing |
| WebSocket Client | Network-based | Integration with Moshi servers |

For details, see [Gradio Web Interface](#4.1).

## Demo System Architecture

The demo applications are built around a modular architecture that integrates core LFM2 components with web technologies for real-time audio processing.

### Demo Application Flow

```mermaid
graph TB
    subgraph "User Interface Layer"
        UI["Gradio Web Interface"]
        WebRTC["WebRTC Audio Component"]
        TextBox["Text Output Display"] 
        ClearBtn["Reset Button"]
    end
    
    subgraph "Audio Processing Pipeline"
        AudioIn["User Audio Input"]
        AudioOut["Generated Audio Output"]
        ReplyOnPause["ReplyOnPause Handler"]
        AdditionalOutputs["AdditionalOutputs Handler"]
    end
    
    subgraph "Chat Management"
        ChatState["ChatState Instance"]
        ChatResponse["chat_response Function"]
        ChatProducer["chat_producer Function"]
        Queue["Threading Queue"]
    end
    
    subgraph "Model Integration"
        LFM2Audio["lfm2_audio Model"]
        Mimi["mimi Codec"]
        Processor["proc Text Processor"]
    end
    
    subgraph "Generation Threading"
        MainThread["Main UI Thread"]
        GenThread["Generation Thread"]
        TokenQueue["Token Queue"]
    end
    
    %% User interaction flow
    AudioIn --> WebRTC
    WebRTC --> ReplyOnPause
    ReplyOnPause --> ChatResponse
    
    %% Chat state management
    ChatResponse --> ChatState
    ChatState --> ChatProducer
    ChatProducer --> GenThread
    
    %% Model execution
    GenThread --> LFM2Audio
    LFM2Audio --> TokenQueue
    TokenQueue --> Mimi
    TokenQueue --> Processor
    
    %% Output generation
    Mimi --> AudioOut
    Processor --> AdditionalOutputs
    AdditionalOutputs --> TextBox
    AudioOut --> WebRTC
    
    %% UI controls
    ClearBtn --> ChatState
    UI --> WebRTC
    UI --> TextBox
    UI --> ClearBtn
```

Sources: [src/liquid_audio/demo/chat.py:14-137]()

## Core Demo Components

### Chat Response Handler

The `chat_response` function serves as the primary entry point for processing user audio input and coordinating the generation of responses. It manages the conversation state and orchestrates the threaded generation process.

```mermaid
graph LR
    subgraph "Input Processing"
        AudioInput["Audio Input (rate, wav)"]
        StateManagement["Chat State Updates"]
        ParameterValidation["Temperature/TopK Validation"]
    end
    
    subgraph "Generation Coordination"
        ThreadCreation["Generation Thread Creation"]
        QueueManagement["Token Queue Management"]
        OutputCollection["Response Collection"]
    end
    
    subgraph "Response Streaming"
        TextDecoding["Text Token Decoding"]
        AudioDecoding["Audio Decoding via mimi.decode"]
        YieldOutputs["Yield Streaming Results"]
    end
    
    AudioInput --> StateManagement
    StateManagement --> ParameterValidation
    ParameterValidation --> ThreadCreation
    ThreadCreation --> QueueManagement
    QueueManagement --> OutputCollection
    OutputCollection --> TextDecoding
    OutputCollection --> AudioDecoding
    TextDecoding --> YieldOutputs
    AudioDecoding --> YieldOutputs
```

Sources: [src/liquid_audio/demo/chat.py:40-99]()

### Generation Producer

The `chat_producer` function runs in a separate thread to perform the actual model generation without blocking the user interface. It uses the LFM2 model's interleaved generation capability to produce mixed text and audio responses.

| Generation Parameter | Type | Purpose |
|---------------------|------|---------|
| `chat` | `ChatState` | Conversation context and history |
| `temp` | `float \| None` | Audio generation temperature |
| `topk` | `int \| None` | Top-k sampling for audio tokens |
| `max_new_tokens` | `int` | Maximum tokens to generate (1024) |

Sources: [src/liquid_audio/demo/chat.py:14-38]()

## Model Loading and Setup

The demo applications rely on a centralized initialization script that loads the LFM2-Audio model and its associated processors from Hugging Face. This ensures consistency across different demo interfaces.

For details, see [Model Loading and Setup](#4.2).

### Component Integration Map

```mermaid
graph TB
    subgraph "Demo Layer"
        GradioBlocks["gr.Blocks Demo Interface"]
        WebRTCComponent["WebRTC Audio Stream"]
        ChatStateInstance["ChatState Instance"]
    end
    
    subgraph "Imported Model Components"
        ModelImports["from .model import"]
        LFM2AudioModel["lfm2_audio"]
        MimiCodec["mimi"] 
        TextProcessor["proc"]
    end
    
    subgraph "Core LFM2 System"
        GenerateInterleaved["lfm2_audio.generate_interleaved"]
        StreamingContext["mimi.streaming Context"]
        TextDecode["proc.text.decode"]
        MimiDecode["mimi.decode"]
    end
    
    subgraph "Liquid Audio Imports"
        ChatStateClass["ChatState"]
        LFMModalityEnum["LFMModality"]
    end
    
    %% Integration connections
    GradioBlocks --> WebRTCComponent
    WebRTCComponent --> ChatStateInstance
    ChatStateInstance --> ChatStateClass
    
    ModelImports --> LFM2AudioModel
    ModelImports --> MimiCodec
    ModelImports --> TextProcessor
    
    LFM2AudioModel --> GenerateInterleaved
    MimiCodec --> StreamingContext
    MimiCodec --> MimiDecode
    TextProcessor --> TextDecode
    
    ChatStateInstance --> GenerateInterleaved
    GenerateInterleaved --> MimiDecode
    GenerateInterleaved --> TextDecode
```

Sources: [src/liquid_audio/demo/model.py:13-20](), [src/liquid_audio/demo/chat.py:8-11]()

## Real-time Audio Processing

The demo implements sophisticated real-time audio processing using WebRTC for low-latency communication and threading for non-blocking generation.

### Audio Processing Pipeline

| Processing Stage | Component | Function |
|-----------------|-----------|----------|
| Input Capture | `WebRTC` | Browser microphone access |
| Voice Activity | `ReplyOnPause` | Automatic turn-taking detection |
| Format Conversion | NumPy processing | Convert to tensor format (wav / 32,768) |
| Model Processing | `generate_interleaved` | Text/audio generation |
| Audio Decoding | `mimi.decode` | Convert tokens to waveform |
| Output Streaming | `WebRTC` | Browser speaker output (24,000 Hz) |

The audio processing uses specific sample rates and formats:
- Input sample rate: 24,000 Hz [src/liquid_audio/demo/chat.py:125]()
- Output sample rate: 24,000 Hz [src/liquid_audio/demo/chat.py:126]()
- Audio format: 16-bit integer conversion from float tensors [src/liquid_audio/demo/chat.py:86]()
- Chunk size: 1920 samples per audio token [src/liquid_audio/demo/chat.py:85]()

Sources: [src/liquid_audio/demo/chat.py:58-87](), [src/liquid_audio/demo/chat.py:122-131]()

## Conversation State Management

The demo applications use the `ChatState` class to maintain conversation context across multiple turns, enabling coherent multi-turn speech-to-speech interactions.

### Chat State Workflow

```mermaid
graph TD
    subgraph "Initialization"
        CreateState["ChatState(proc)"]
        SystemTurn["Add System Message"]
        UserTurnStart["Start User Turn"]
    end
    
    subgraph "User Input Processing"
        AddAudio["chat.add_audio(tensor, rate)"]
        EndUserTurn["chat.end_turn()"]
        StartAssistantTurn["chat.new_turn('assistant')"]
    end
    
    subgraph "Response Generation"
        GenerateTokens["Generate Text/Audio Tokens"]
        AppendResponse["chat.append(text, audio_out, modality)"]
        EndAssistantTurn["chat.end_turn()"]
    end
    
    subgraph "Next Turn Preparation"
        NewUserTurn["chat.new_turn('user')"]
        StateReady["Ready for Next Input"]
    end
    
    CreateState --> SystemTurn
    SystemTurn --> UserTurnStart
    UserTurnStart --> AddAudio
    AddAudio --> EndUserTurn
    EndUserTurn --> StartAssistantTurn
    StartAssistantTurn --> GenerateTokens
    GenerateTokens --> AppendResponse
    AppendResponse --> EndAssistantTurn
    EndAssistantTurn --> NewUserTurn
    NewUserTurn --> StateReady
```

Sources: [src/liquid_audio/demo/chat.py:51-98](), [src/liquid_audio/demo/chat.py:101-103]()

## Audio Assets and Examples

The demo environment includes pre-configured audio assets and example prompts to help users get started with the model's capabilities.

For details, see [Audio Assets and Examples](#4.3).

## Demo Interface Features

The Gradio-based demo provides several key features for interactive speech-to-speech communication:

| Feature | Implementation | Purpose |
|---------|---------------|---------|
| Real-time Audio | WebRTC streaming | Low-latency voice interaction |
| Text Display | Gradio Textbox | Show generated text in real-time |
| Chat Reset | `clear` function | Start new conversations |
| Parameter Control | `temp`/`topk` settings | Adjust generation behavior |
| Turn Management | `ReplyOnPause` | Natural conversation flow |

Sources: [src/liquid_audio/demo/chat.py:101-137]()

---

# Page: Gradio Web Interface

# Gradio Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [src/liquid_audio/demo/chat.py](src/liquid_audio/demo/chat.py)

</details>



This document covers the web-based demonstration interface for LFM2-Audio, implemented using Gradio and WebRTC technologies. The interface provides real-time speech-to-speech interaction capabilities, allowing users to speak into their microphone and receive both text and audio responses from the model.

For information about the underlying model loading and initialization used by this interface, see [Model Loading and Setup](#4.2). For details about the core LFM2 audio processing architecture that powers the responses, see [Core LFM2 Audio Architecture](#2).

## Architecture Overview

The Gradio web interface serves as the primary user-facing demonstration of the LFM2-Audio model's capabilities. It integrates several key technologies to provide seamless real-time audio interaction.

### System Components

```mermaid
graph TD
    subgraph "Web Interface Layer"
        DEMO["gr.Blocks demo"]
        WEBRTC["WebRTC component"]
        TEXTBOX["gr.Textbox text_out"]
        CLEARBTN["gr.Button clear_btn"]
    end
    
    subgraph "Audio Processing"
        FASTRTC["fastrtc.WebRTC"]
        VAD["Voice Activity Detection"]
        REPLYONPAUSE["ReplyOnPause"]
        AUDIOSTREAM["Audio Streaming"]
    end
    
    subgraph "Model Integration"
        CHATRESPONSE["chat_response function"]
        CHATPRODUCER["chat_producer function"]
        CHATSTATE["ChatState"]
        QUEUE["Queue"]
    end
    
    subgraph "Core LFM2 System"
        LFM2AUDIO["lfm2_audio model"]
        MIMI["mimi codec"]
        PROC["proc processor"]
    end
    
    DEMO --> WEBRTC
    DEMO --> TEXTBOX
    DEMO --> CLEARBTN
    WEBRTC --> FASTRTC
    FASTRTC --> VAD
    FASTRTC --> REPLYONPAUSE
    REPLYONPAUSE --> CHATRESPONSE
    CHATRESPONSE --> CHATPRODUCER
    CHATPRODUCER --> QUEUE
    CHATRESPONSE --> CHATSTATE
    CHATPRODUCER --> LFM2AUDIO
    CHATPRODUCER --> MIMI
    CHATRESPONSE --> PROC
```

**Sources:** [src/liquid_audio/demo/chat.py:1-145]()

### Core Dependencies and Configuration

The web interface relies on several key dependencies configured in the project setup:

| Dependency | Purpose | Configuration |
|------------|---------|---------------|
| `gradio` | Web interface framework | Imported as `gr` |
| `fastrtc[vad]` | WebRTC with voice activity detection | Optional `demo` dependency |
| `numpy` | Audio data handling | For audio array processing |
| `torch` | Model inference | Tensor operations |

The interface is accessible via the CLI command `liquid-audio-demo`, which is defined in the project configuration and maps to the `main` function.

**Sources:** [pyproject.toml:29-35](), [src/liquid_audio/demo/chat.py:1-11]()

## WebRTC Integration

The interface uses FastRTC's WebRTC implementation to handle real-time audio streaming between the browser and the Python backend.

### WebRTC Configuration

```mermaid
graph LR
    subgraph "Browser Audio"
        MIC["User Microphone"]
        SPEAKER["User Speaker"]
    end
    
    subgraph "WebRTC Component"
        WEBRTCCOMP["WebRTC modality='audio'"]
        SENDRECEIVE["mode='send-receive'"]
        SAMPLERATE["24kHz Sample Rate"]
    end
    
    subgraph "FastRTC Processing"
        REPLYONPAUSE["ReplyOnPause handler"]
        INPUTSR["input_sample_rate=24_000"]
        OUTPUTSR["output_sample_rate=24_000"]
        NOINTERRUPT["can_interrupt=False"]
    end
    
    MIC --> WEBRTCCOMP
    WEBRTCCOMP --> SENDRECEIVE
    SENDRECEIVE --> SAMPLERATE
    SAMPLERATE --> REPLYONPAUSE
    REPLYONPAUSE --> INPUTSR
    REPLYONPAUSE --> OUTPUTSR
    REPLYONPAUSE --> NOINTERRUPT
    NOINTERRUPT --> SPEAKER
```

The WebRTC component is configured with bidirectional audio streaming at 24kHz sample rate, matching the model's expected input format. The `ReplyOnPause` handler automatically triggers model generation when the user stops speaking.

**Sources:** [src/liquid_audio/demo/chat.py:110-131]()

## Audio Processing Pipeline

The interface processes audio through a multi-stage pipeline that converts user speech into model responses.

### Input Processing Flow

```mermaid
graph TD
    subgraph "Audio Input"
        USERAUDIO["User Audio (rate, wav)"]
        NORMALIZE["Normalize to [-1, 1]"]
        TENSORIZE["Convert to torch.Tensor"]
    end
    
    subgraph "Chat State Management"
        CHECKSYSTEM["Check if system prompt exists"]
        NEWSYSTEMTURN["chat.new_turn('system')"]
        ADDSYSTEMTEXT["Add interleaved instruction"]
        NEWUSERTURN["chat.new_turn('user')"]
        ADDAUDIO["chat.add_audio(tensor, rate)"]
        ENDTURN["chat.end_turn()"]
    end
    
    subgraph "Generation Setup"
        NEWASSISTTURN["chat.new_turn('assistant')"]
        CREATEQUEUE["Create Queue"]
        STARTTHREAD["Start chat_producer thread"]
    end
    
    USERAUDIO --> NORMALIZE
    NORMALIZE --> TENSORIZE
    TENSORIZE --> CHECKSYSTEM
    CHECKSYSTEM --> NEWSYSTEMTURN
    NEWSYSTEMTURN --> ADDSYSTEMTEXT
    ADDSYSTEMTEXT --> NEWUSERTURN
    NEWUSERTURN --> ADDAUDIO
    ADDAUDIO --> ENDTURN
    ENDTURN --> NEWASSISTTURN
    NEWASSISTTURN --> CREATEQUEUE
    CREATEQUEUE --> STARTTHREAD
```

The audio normalization converts 16-bit integer samples to floating-point values in the range `[-1, 1]` by dividing by `32,768`.

**Sources:** [src/liquid_audio/demo/chat.py:40-66]()

### Response Generation Process

```mermaid
graph TD
    subgraph "chat_producer Thread"
        STARTGEN["Start generation"]
        MIMISTREAM["mimi.streaming(1)"]
        INTERLEAVED["lfm2_audio.generate_interleaved"]
        MAXTOKEN["max_new_tokens=1024"]
        TEMPERATURE["audio_temperature=temp"]
        TOPK["audio_top_k=topk"]
    end
    
    subgraph "Token Processing"
        CHECKSIZE["Check token size"]
        SINGLETOKEN["t.numel() == 1 (text)"]
        EIGHTTOKEN["t.numel() == 8 (audio tokens)"]
        CHUNKTOKEN["t.numel() == 1920 (wav chunk)"]
    end
    
    subgraph "Output Handling"
        QUEUETEXT["Queue text token"]
        QUEUEAUDIO["Queue audio token"]
        DECODECHUNK["mimi.decode chunk"]
        QUEUEWAV["Queue wav data"]
    end
    
    STARTGEN --> MIMISTREAM
    MIMISTREAM --> INTERLEAVED
    INTERLEAVED --> MAXTOKEN
    MAXTOKEN --> TEMPERATURE
    TEMPERATURE --> TOPK
    TOPK --> CHECKSIZE
    CHECKSIZE --> SINGLETOKEN
    CHECKSIZE --> EIGHTTOKEN
    CHECKSIZE --> CHUNKTOKEN
    SINGLETOKEN --> QUEUETEXT
    EIGHTTOKEN --> QUEUEAUDIO
    CHUNKTOKEN --> DECODECHUNK
    DECODECHUNK --> QUEUEWAV
```

The generation process runs in a separate thread to avoid blocking the UI. It uses the `lfm2_audio.generate_interleaved` method to produce mixed text and audio outputs.

**Sources:** [src/liquid_audio/demo/chat.py:14-38]()

## Chat State Management

The interface maintains conversation context through the `ChatState` class, which manages multi-turn dialogue history and modality flags.

### Chat Initialization and Reset

The chat state is initialized with a system prompt that instructs the model to respond with interleaved text and audio. The clear functionality provides a reset mechanism:

```mermaid
graph LR
    subgraph "Initial State"
        INITCHAT["ChatState(proc)"]
        GRSTATE["gr.State wrapper"]
    end
    
    subgraph "System Setup"
        FIRSTCHECK["len(chat.text) == 1"]
        SYSTEMPROMPT["'Respond with interleaved text and audio.'"]
        SETUPCOMPLETE["Ready for user input"]
    end
    
    subgraph "Clear Function"
        CLEARBUTTON["Clear button click"]
        NEWCHATSTATE["Return new ChatState(proc)"]
        CLEARTEXT["Clear text output"]
        GRINFO["Show 'Cleared' message"]
    end
    
    INITCHAT --> GRSTATE
    GRSTATE --> FIRSTCHECK
    FIRSTCHECK --> SYSTEMPROMPT
    SYSTEMPROMPT --> SETUPCOMPLETE
    CLEARBUTTON --> NEWCHATSTATE
    NEWCHATSTATE --> CLEARTEXT
    CLEARTEXT --> GRINFO
```

**Sources:** [src/liquid_audio/demo/chat.py:101-109](), [src/liquid_audio/demo/chat.py:51-56]()

## User Interface Components

The Gradio interface consists of several key components arranged in a `gr.Blocks` container.

### Component Structure

| Component | Type | Purpose | Configuration |
|-----------|------|---------|---------------|
| `demo` | `gr.Blocks` | Main container | Root interface block |
| `chat_state` | `gr.State` | State management | Holds `ChatState(proc)` |
| `webrtc` | `WebRTC` | Audio I/O | `modality="audio"`, `mode="send-receive"` |
| `text_out` | `gr.Textbox` | Text display | 4 lines, labeled "Output" |
| `clear_btn` | `gr.Button` | Reset function | "Reset chat" label |

### Event Handling

The interface connects user interactions to backend processing through several event handlers:

```mermaid
graph TD
    subgraph "Event Bindings"
        WEBRTCSTREAM["webrtc.stream()"]
        ADDITIONALOUT["webrtc.on_additional_outputs()"]
        CLEARCLICK["clear_btn.click()"]
    end
    
    subgraph "Handler Functions"
        REPLYONPAUSE["ReplyOnPause(chat_response)"]
        LAMBDATEXT["lambda s: s"]
        CLEARFUNC["clear function"]
    end
    
    subgraph "Input/Output Flow"
        WEBRTCINPUT["inputs=[webrtc, chat_state]"]
        WEBRTCOUTPUT["outputs=[webrtc]"]
        TEXTOUTPUT["outputs=[text_out]"]
        CLEAROUTPUT["outputs=[chat_state, text_out]"]
    end
    
    WEBRTCSTREAM --> REPLYONPAUSE
    REPLYONPAUSE --> WEBRTCINPUT
    WEBRTCINPUT --> WEBRTCOUTPUT
    ADDITIONALOUT --> LAMBDATEXT
    LAMBDATEXT --> TEXTOUTPUT
    CLEARCLICK --> CLEARFUNC
    CLEARFUNC --> CLEAROUTPUT
```

**Sources:** [src/liquid_audio/demo/chat.py:106-136]()

## Real-time Generation Process

The interface handles real-time generation through a producer-consumer pattern using Python's `Queue` and `Thread` primitives.

### Token Type Processing

The system processes distinct token shapes during generation to differentiate between text tokens, audio tokens (Mimi codes), and decoded waveform chunks:

```mermaid
graph TD
    subgraph "Token Classification"
        TOKENIN["Incoming Token t"]
        CHECKSIZE["Check t.numel()"]
        TEXTTOKEN["numel() == 1"]
        AUDIOTOKEN["numel() == 8"]
        WAVTOKEN["numel() == 1920"]
    end
    
    subgraph "Text Processing"
        DECODETEXT["proc.text.decode(t)"]
        APPENDTEXT["out_text.append(t)"]
        TEXTMODALITY["LFMModality.TEXT"]
        YIELDTEXT["yield AdditionalOutputs"]
    end
    
    subgraph "Audio Processing"
        APPENDAUDIO["out_audio.append(t)"]
        AUDIOMODALITY["LFMModality.AUDIO_OUT"]
        SKIPPROCESS["Continue processing"]
    end
    
    subgraph "Wav Processing"
        TONUMPY["t.cpu().numpy() * 32_767"]
        TOINT16["astype(np.int16)"]
        YIELDWAV["yield (24_000, np_chunk)"]
    end
    
    TOKENIN --> CHECKSIZE
    CHECKSIZE --> TEXTTOKEN
    CHECKSIZE --> AUDIOTOKEN
    CHECKSIZE --> WAVTOKEN
    TEXTTOKEN --> DECODETEXT
    DECODETEXT --> APPENDTEXT
    APPENDTEXT --> TEXTMODALITY
    TEXTMODALITY --> YIELDTEXT
    AUDIOTOKEN --> APPENDAUDIO
    APPENDAUDIO --> AUDIOMODALITY
    WAVTOKEN --> TONUMPY
    TONUMPY --> TOINT16
    TOINT16 --> YIELDWAV
```

Text tokens are immediately decoded and displayed via `AdditionalOutputs`, while waveform chunks are yielded to the `WebRTC` component for playback. The system converts floating-point audio back to 16-bit integers for WebRTC transmission.

**Sources:** [src/liquid_audio/demo/chat.py:72-96]()

### Temperature and Top-k Configuration

The interface supports configurable generation parameters passed to `generate_interleaved`:

- **Temperature**: Controls randomness in audio generation (default: 1.0).
- **Top-k**: Limits sampling to the top k most likely tokens (default: 4).

The `chat_response` function handles the conversion of UI inputs to the expected types, treating `0` as `None` to enable deterministic behavior.

**Sources:** [src/liquid_audio/demo/chat.py:40-49](), [src/liquid_audio/demo/chat.py:22-27]()

---

# Page: Model Loading and Setup

# Model Loading and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/liquid_audio/demo/__init__.py](src/liquid_audio/demo/__init__.py)
- [src/liquid_audio/demo/model.py](src/liquid_audio/demo/model.py)

</details>



This document covers how demo applications load and initialize the LFM2-Audio models and processors. This includes the loading sequence, component initialization, and warmup procedures used by the demo interfaces.

For general model usage patterns and API details, see [Quick Start Guide](#1.2). For the core model architecture, see [LFM2 Audio Model](#2.1).

## Purpose and Scope

The model loading and setup process is responsible for:
- Loading pre-trained models from HuggingFace Hub.
- Initializing the `LFM2AudioModel` and `LFM2AudioProcessor` components.
- Setting up the Mimi audio codec for tokenization.
- Performing model warmup for optimal inference performance.
- Providing ready-to-use model instances for demo applications.

## Loading Sequence

The model loading follows a specific sequence to ensure all components are properly initialized:

```mermaid
graph TD
    Start["Demo Application Start"] --> LoadProc["Load LFM2AudioProcessor"]
    LoadProc --> LoadModel["Load LFM2AudioModel"]
    LoadModel --> ExtractMimi["Extract Mimi Codec"]
    ExtractMimi --> WarmupMimi["Warmup Mimi Codec"]
    WarmupMimi --> Ready["Models Ready for Use"]
    
    LoadProc --> ProcEval["Set Processor to eval()"]
    LoadModel --> ModelEval["Set Model to eval()"]
    ExtractMimi --> MimiEval["Set Mimi to eval()"]
    
    ProcEval --> Ready
    ModelEval --> Ready
    MimiEval --> Ready
```

**Model Loading Flow**
Sources: [src/liquid_audio/demo/model.py:13-26]()

## Core Components

The model loading process initializes three main components that are exported for use by demo applications:

| Component | Variable Name | Purpose | Initialization Method |
|-----------|---------------|---------|----------------------|
| Audio Processor | `proc` | Text/audio tokenization and preprocessing | `LFM2AudioProcessor.from_pretrained()` |
| Audio Model | `lfm2_audio` | Core LFM2 model for generation | `LFM2AudioModel.from_pretrained()` |
| Mimi Codec | `mimi` | Audio encoding/decoding | Extracted from `proc.mimi` |

Sources: [src/liquid_audio/demo/model.py:11-20]()

## Model Loading Implementation

The loading process is implemented in a centralized module that handles all initialization:

```mermaid
graph LR
    HF_Repo["HuggingFace Repository<br/>LiquidAI/LFM2.5-Audio-1.5B"] --> FromPretrained["from_pretrained()"]
    FromPretrained --> ProcInstance["LFM2AudioProcessor Instance"]
    FromPretrained --> ModelInstance["LFM2AudioModel Instance"]
    
    ProcInstance --> MimiExtract["Extract proc.mimi"]
    MimiExtract --> MimiInstance["Mimi Codec Instance"]
    
    ProcInstance --> EvalMode1["Set to eval() mode"]
    ModelInstance --> EvalMode2["Set to eval() mode"]
    MimiInstance --> EvalMode3["Set to eval() mode"]
    
    EvalMode1 --> ExportProc["Export as 'proc'"]
    EvalMode2 --> ExportModel["Export as 'lfm2_audio'"]
    EvalMode3 --> ExportMimi["Export as 'mimi'"]
```

**Component Initialization and Export**
Sources: [src/liquid_audio/demo/model.py:13-20]()

### HuggingFace Repository Configuration

The models are loaded from a centralized HuggingFace repository:

- Repository: `LiquidAI/LFM2.5-Audio-1.5B`
- Contains both model weights and processor configuration.
- Used consistently across all demo applications.

Sources: [src/liquid_audio/demo/model.py:13]()

### Evaluation Mode Setup

All components are immediately set to evaluation mode using `.eval()`:
- Disables dropout and batch normalization training behavior.
- Ensures consistent inference results.
- Required for demo application usage.

Sources: [src/liquid_audio/demo/model.py:16-20]()

## Warmup Procedure

The model loading includes a warmup procedure specifically for the Mimi codec to optimize initial inference performance:

```mermaid
graph TD
    StartWarmup["Begin Mimi Warmup"] --> EnableStreaming["Enable mimi.streaming(1)"]
    EnableStreaming --> NoGrad["torch.no_grad() context"]
    NoGrad --> Loop["Loop 5 iterations"]
    Loop --> GenRandom["Generate random tensor<br/>(1, 8, 1) shape"]
    GenRandom --> Decode["mimi.decode(tensor)"]
    Decode --> CheckLoop["iteration < 5?"]
    CheckLoop -->|Yes| Loop
    CheckLoop -->|No| Complete["Warmup Complete"]
    
    GenRandom --> TensorDetails["Random tensor details:<br/>- Shape: (1, 8, 1)<br/>- Range: 0-2047<br/>- Device: cuda"]
```

**Mimi Codec Warmup Process**
Sources: [src/liquid_audio/demo/model.py:22-26]()

### Warmup Parameters

The warmup process uses specific parameters optimized for the Mimi codec:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| Streaming batch size | 1 | Simulates single-user inference |
| Warmup iterations | 5 | Sufficient for CUDA kernel optimization |
| Tensor shape | `(1, 8, 1)` | Matches Mimi's 8-codebook structure |
| Value range | 0-2047 | Valid codebook token range |
| Target device | `cuda` | GPU warmup for faster inference |

Sources: [src/liquid_audio/demo/model.py:23-26]()

## Integration with Demo Applications

The loaded models are used by various demo interfaces through a centralized import pattern:

```mermaid
graph TB
    ModelModule["src/liquid_audio/demo/model.py"] --> ExportsProc["Export: proc"]
    ModelModule --> ExportsModel["Export: lfm2_audio"]
    ModelModule --> ExportsMimi["Export: mimi"]
    
    ExportsProc --> GradioDemo["Gradio Web Interface"]
    ExportsModel --> GradioDemo
    ExportsMimi --> GradioDemo
    
    ExportsProc --> CLIDemo["Command Line Demo"]
    ExportsModel --> CLIDemo
    ExportsMimi --> CLIDemo
    
    ExportsProc --> MoshiClient["Moshi WebSocket Client"]
    ExportsModel --> MoshiClient
    ExportsMimi --> MoshiClient
```

**Model Export and Usage in Demo Applications**
Sources: [src/liquid_audio/demo/model.py:11]()

### Module Exports

The model loading module exports three key components via `__all__`:
- `lfm2_audio`: The main generation model.
- `mimi`: Audio codec for encoding/decoding.
- `proc`: Processor for text and audio preprocessing.

These exports provide a clean interface for demo applications to access pre-loaded, warmed-up models without handling the initialization complexity.

Sources: [src/liquid_audio/demo/model.py:11]()

## Error Handling and Logging

The loading process includes comprehensive logging to track initialization progress:

- Processor loading: "Loading processor"
- Model loading: "Loading model" 
- Tokenizer extraction: "Loading tokenizer"
- Warmup process: "Warmup tokenizer"

Each step is logged at the INFO level to provide visibility into the loading sequence and help diagnose any initialization issues.

Sources: [src/liquid_audio/demo/model.py:15-22]()

---

# Page: Audio Assets and Examples

# Audio Assets and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/asr.wav](assets/asr.wav)
- [assets/question.wav](assets/question.wav)

</details>



This document covers the audio assets provided with the LFM2-Audio repository and how they are utilized in demonstrations and testing scenarios. The assets serve as reference examples for speech-to-speech interactions and provide standardized test data for validating model performance.

For information about the Gradio web interface that uses these assets, see [Gradio Web Interface](#4.1). For details on model loading and initialization in demos, see [Model Loading and Setup](#4.2).

## Purpose and Scope

The audio assets in this repository serve multiple purposes:
- Demonstration examples for showcasing LFM2-Audio capabilities.
- Test data for validating speech-to-speech generation quality.
- Reference audio for debugging and development.
- Sample inputs for documentation and tutorials.

The repository includes specific WAV files such as `assets/asr.wav` [assets/asr.wav:1-1]() and `assets/question.wav` [assets/question.wav:1-1]() which are used to verify the audio processing pipeline.

## Asset Organization

The audio assets are organized to support various demonstration and testing scenarios across the LFM2-Audio pipeline.

```mermaid
graph TD
    subgraph "Audio_Asset_Files"
        ASR_WAV["assets/asr.wav"]
        QUEST_WAV["assets/question.wav"]
    end
    
    subgraph "File_Specifications"
        WAV_FMT["RIFF/WAVE Format"]
        PCM_S16["16-bit PCM"]
        MONO["Mono Channel"]
    end
    
    subgraph "Usage_Contexts"
        GRADIO["Gradio Web Demo"]
        CLI["Command Line Demo"]
        TESTING["Automated Testing"]
        VALIDATION["Model Validation"]
    end
    
    ASR_WAV --> WAV_FMT
    QUEST_WAV --> WAV_FMT
    WAV_FMT --> PCM_S16
    PCM_S16 --> MONO
    
    MONO --> GRADIO
    MONO --> TESTING
    
    subgraph "Processing_Pipeline"
        LOAD["Audio Loading"]
        PREPROC["LFM2AudioProcessor"]
        ENCODE["ConformerEncoder"]
        
        LOAD --> PREPROC
        PREPROC --> ENCODE
    end
    
    MONO --> LOAD
```

Sources: [assets/asr.wav:1-1](), [assets/question.wav:1-1]().

## Demo Integration

The audio assets integrate with the demonstration applications to provide consistent examples across different interfaces. In the provided assets, `asr.wav` represents a standard speech sample [assets/asr.wav:1-1](), while `question.wav` likely serves as a prompt for conversational testing [assets/question.wav:1-1]().

```mermaid
graph LR
    subgraph "Asset_Source"
        ASSETS_DIR["assets/"]
        ASR_FILE["asr.wav"]
        QUEST_FILE["question.wav"]
    end
    
    subgraph "LFM2_Code_Entities"
        LFM2AudioProcessor["LFM2AudioProcessor"]
        ConformerEncoder["ConformerEncoder"]
        LFM2AudioModel["LFM2AudioModel"]
    end
    
    subgraph "Demo_Applications"
        GradioDemo["Gradio Web Interface"]
        CLIDemo["Moshi CLI Client"]
    end
    
    ASSETS_DIR --> ASR_FILE
    ASSETS_DIR --> QUEST_FILE
    
    ASR_FILE --> LFM2AudioProcessor
    QUEST_FILE --> LFM2AudioProcessor
    
    LFM2AudioProcessor --> ConformerEncoder
    ConformerEncoder --> LFM2AudioModel
    
    LFM2AudioModel --> GradioDemo
    LFM2AudioModel --> CLIDemo
```

Sources: [assets/asr.wav:1-1](), [assets/question.wav:1-1]().

## Audio Format Support

The repository provides audio in formats optimized for the Conformer-based feature extraction pipeline.

| File | Format | Header | Bit Depth | Use Case |
|------|--------|--------|-----------|----------|
| `asr.wav` | WAV | `RIFF...WAVEfmt` | 16-bit | ASR Validation |
| `question.wav` | WAV | `RIFF...WAVEfmt` | 16-bit | Conversational QA |

The files use standard RIFF/WAVE headers [assets/asr.wav:1-1]() [assets/question.wav:1-1](). These assets are typically consumed by the `LFM2AudioProcessor` to be converted into mel-spectrograms or tokens.

## Voice Activity Detection Integration

The audio assets work with the voice activity detection (VAD) system to enable natural conversation flow. In streaming demos, the VAD identifies segments within the audio assets to trigger model inference.

```mermaid
graph TB
    subgraph "VAD_Pipeline"
        InputAudio["Audio Asset (WAV)"]
        VAD["Voice Activity Detection"]
        AudioBuffer["Audio Buffer"]
        
        InputAudio --> VAD
        VAD --> AudioBuffer
    end
    
    subgraph "LFM2_Processing"
        Processor["LFM2AudioProcessor"]
        Encoder["ConformerEncoder"]
        Model["LFM2AudioModel"]
        
        AudioBuffer --> Processor
        Processor --> Encoder
        Encoder --> Model
    end
    
    subgraph "Moshi_Inference"
        Mimi["MimiModel (VQ)"]
        Output["Audio Waveform"]
        
        Model --> Mimi
        Mimi --> Output
    end
```

Sources: Based on architecture described in [assets/asr.wav:1-1]() and [assets/question.wav:1-1]().

## Testing and Validation

Audio assets serve as standardized test cases for validating model performance across different scenarios.

### Test Categories

The test assets cover various speech characteristics and interaction patterns:

- **ASR Validation**: `asr.wav` is used to test the accuracy of the audio-to-text components [assets/asr.wav:1-1]().
- **Conversational Interaction**: `question.wav` provides a specific speech intent (a question) to test the model's ability to generate appropriate responses [assets/question.wav:1-1]().

### Validation Metrics

The assets enable measurement of key performance indicators:

```mermaid
graph LR
    subgraph "Input_Assets"
        ASR_WAV["assets/asr.wav"]
        QUEST_WAV["assets/question.wav"]
    end
    
    subgraph "Pipeline_Stages"
        Extraction["Feature Extraction"]
        Inference["LFM2 Generation"]
        Decoding["Mimi Decoding"]
        
        ASR_WAV --> Extraction
        QUEST_WAV --> Extraction
        Extraction --> Inference
        Inference --> Decoding
    end
    
    subgraph "Metrics"
        WER["Word Error Rate"]
        Latency["Inference Latency"]
        Quality["MOS / Audio Quality"]
    end
    
    Decoding --> WER
    Decoding --> Latency
    Decoding --> Quality
```

Sources: [assets/asr.wav:1-1](), [assets/question.wav:1-1]().

## Example Usage Patterns

### Loading Audio Assets

Audio assets are typically loaded through the preprocessing pipeline before being passed to the model components:

1. **Asset Loading**: Reading the raw bytes from `assets/asr.wav` [assets/asr.wav:1-1]().
2. **Format Normalization**: Ensuring the audio is at the correct sample rate (e.g., 16kHz or 24kHz).
3. **Feature Extraction**: Using the `ConformerEncoder` to transform the waveform into acoustic features.

### Real-time Streaming

For WebRTC-based demonstrations, assets may be streamed in chunks to simulate real-time audio input. The system processes these chunks incrementally, allowing the `LFM2AudioModel` to begin generating tokens before the entire asset has been "spoken."

### Batch Processing

For testing and validation scenarios, assets are processed in batches to evaluate model performance across the entire dataset, comparing the output of the `LFM2AudioDetokenizer` against reference transcripts or audio.

Sources: [assets/asr.wav:1-1](), [assets/question.wav:1-1]().

---

# Page: Moshi Inference System

# Moshi Inference System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/liquid_audio/moshi/__init__.py](src/liquid_audio/moshi/__init__.py)
- [src/liquid_audio/moshi/models/__init__.py](src/liquid_audio/moshi/models/__init__.py)
- [src/liquid_audio/moshi/modules/__init__.py](src/liquid_audio/moshi/modules/__init__.py)

</details>



The Moshi Inference System provides the core infrastructure for running Kyutai audio generation models in a client-server architecture. This system handles real-time audio streaming, WebSocket communication, conditioning mechanisms, and model serving capabilities. The codebase is adapted from Audiocraft and specialized for speech-to-speech interaction scenarios.

This page covers the foundational Moshi inference components and architecture. For specific client implementations, see [Moshi Client Architecture](#5.1). For utility functions and terminal interfaces, see [Client Utilities and Terminal Output](#5.2). For advanced conditioning capabilities, see [Conditioning Framework](#5.3).

## System Overview

The Moshi inference system operates as a modular framework built around several key architectural components:

**Moshi Package Structure**
```mermaid
graph TB
    subgraph "moshi Package Structure"
        INIT["__init__.py"]
        COND["conditioners/"]
        MODELS["models/"]
        MODULES["modules/"]
        QUANT["quantization/"]
        UTILS["utils/"]
    end
    
    subgraph "Core Components"
        INIT --> COND
        INIT --> MODELS  
        INIT --> MODULES
        INIT --> QUANT
        INIT --> UTILS
    end
    
    subgraph "moshi.models Entities"
        MIMI["MimiModel"]
        LM["LMModel"]
        LOADERS["loaders.py"]
    end

    MODELS --> MIMI
    MODELS --> LM
    MODELS --> LOADERS

    subgraph "moshi.modules Entities"
        CONV["StreamingConv1d"]
        SEANET["SEANetEncoder/Decoder"]
        TRANS["StreamingTransformer"]
    end

    MODULES --> CONV
    MODULES --> SEANET
    MODULES --> TRANS
```

Sources: [src/liquid_audio/moshi/__init__.py:1-20](), [src/liquid_audio/moshi/models/__init__.py:1-15](), [src/liquid_audio/moshi/modules/__init__.py:1-24]()

## Core Architecture Components

The Moshi system implements a real-time audio processing pipeline. The high-level architecture is divided into the compression system (Mimi) and the language modeling system (Moshi LM).

### Compression and Quantization
Moshi utilizes the `MimiModel` for audio compression, which relies on a SEANet-based architecture. This system converts raw audio into discrete tokens using Residual Vector Quantization (RVQ).
- For details on the compression architecture, see [Moshi Models and Quantization](#5.4).
- For details on the underlying SEANet and streaming convolution layers, see [Moshi Neural Modules](#5.5).

### Language Modeling and Generation
The `LMModel` and `LMGen` classes manage the autoregressive generation of audio and text tokens. These models are typically initialized using the loader utilities in `moshi.models.loaders`.
- For details on the LM architecture and generation logic, see [Moshi Models and Quantization](#5.4).

### Conditioning Framework
The system includes a sophisticated conditioning framework to guide the generation process based on various inputs (e.g., text, metadata).
- For details on the conditioning implementation, see [Conditioning Framework](#5.3).

## Neural Building Blocks

The `moshi.modules` package contains the fundamental layers used to build the Moshi architecture, designed specifically for streaming inference.

| Module Class | File Path | Purpose |
|--------------|-----------|---------|
| `StreamingConv1d` | [src/liquid_audio/moshi/modules/conv.py:16]() | 1D Convolution with state management for causal streaming |
| `SEANetEncoder` | [src/liquid_audio/moshi/modules/seanet.py:22]() | Multi-scale encoder for audio compression |
| `StreamingTransformer` | [src/liquid_audio/moshi/modules/transformer.py:23]() | Transformer architecture optimized for step-by-step token generation |

**Moshi Neural Component Relationship**
```mermaid
graph TD
    subgraph "moshi.modules Architecture"
        SC["StreamingConv1d"]
        SCT["StreamingConvTranspose1d"]
        ST["StreamingTransformer"]
    end

    subgraph "moshi.models Composition"
        MIMI_MODEL["MimiModel"]
        LM_MODEL["LMModel"]
    end

    SC --> MIMI_MODEL
    SCT --> MIMI_MODEL
    ST --> LM_MODEL

    subgraph "Data Flow"
        AUDIO["Raw Audio"]
        TOKENS["Discrete Tokens"]
        GEN["Generated Audio"]
    end

    AUDIO --> MIMI_MODEL
    MIMI_MODEL --> TOKENS
    TOKENS --> LM_MODEL
    LM_MODEL --> GEN
```

Sources: [src/liquid_audio/moshi/modules/__init__.py:13-24](), [src/liquid_audio/moshi/models/__init__.py:9-15]()

## Child Pages Documentation

The Moshi system is further detailed in the following sub-pages:

*   **[Moshi Client Architecture](#5.1)**: Documents the WebSocket client implementations for connecting to Moshi servers, including CLI and Gradio variants.
*   **[Client Utilities and Terminal Output](#5.2)**: Explains the utility functions for terminal output, logging, and client-side operations.
*   **[Conditioning Framework](#5.3)**: Advanced documentation of the conditioning system for managing and applying conditions during generation.
*   **[Moshi Models and Quantization](#5.4)**: Documents the Moshi compression models (`MimiModel`), language models, TTS models, and the residual vector quantization system used for audio tokenization.
*   **[Moshi Neural Modules](#5.5)**: Documents the low-level neural building blocks used in Moshi: SEANet encoder/decoder, streaming convolutions, RoPE, LoRA, gating, and resampling modules.

Sources: [src/liquid_audio/moshi/__init__.py:1-20]()

---

# Page: Moshi Client Architecture

# Moshi Client Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/liquid_audio/moshi/client.py](src/liquid_audio/moshi/client.py)
- [src/liquid_audio/moshi/client_gradio.py](src/liquid_audio/moshi/client_gradio.py)
- [src/liquid_audio/moshi/run_inference.py](src/liquid_audio/moshi/run_inference.py)
- [src/liquid_audio/moshi/run_tts.py](src/liquid_audio/moshi/run_tts.py)
- [src/liquid_audio/moshi/server.py](src/liquid_audio/moshi/server.py)

</details>



This document covers the WebSocket client implementations for connecting to Moshi inference servers. The Moshi client system provides two main interfaces: a command-line client for terminal-based interactions and a Gradio web client for browser-based real-time audio communication.

For information about the server-side Moshi inference system, see [Moshi Models and Quantization](5.4). For general demo applications, see [Gradio Web Interface](4.1).

## Overview

The Moshi client architecture consists of two primary implementations that enable real-time speech-to-speech communication with Moshi servers:

| Client Type | Implementation | Use Case |
|-------------|---------------|----------|
| CLI Client | `Connection` class | Terminal-based audio streaming |
| Web Client | `MoshiHandler` class | Browser-based WebRTC streaming |

Both clients use Opus audio encoding via the `sphn` library for efficient real-time audio transmission and follow a binary WebSocket message protocol.

## Client Architecture Overview

```mermaid
graph TB
    subgraph "CLI Client (client.py)"
        CLIMain["main()"]
        CLIConnection["Connection"]
        CLISoundDevice["sounddevice.InputStream/OutputStream"]
        CLIOpus["sphn.OpusStreamWriter/Reader"]
        CLIPrinter["AnyPrinter (Printer/RawPrinter)"]
    end
    
    subgraph "Gradio Client (client_gradio.py)"
        GradioMain["main()"]
        MoshiHandler["MoshiHandler"]
        WebRTC["gradio_webrtc.WebRTC"]
        GradioOpus["sphn.OpusStreamWriter/Reader"]
        GradioBlocks["gr.Blocks"]
    end
    
    subgraph "Shared Components"
        WebSocket["aiohttp.ClientWebSocketResponse / websockets.sync.client"]
        OpusCodec["Opus Audio Codec (via sphn)"]
        MoshiServer["Moshi Server (server.py: ServerState)"]
    end
    
    subgraph "Audio I/O"
        Microphone["Microphone Input"]
        Speakers["Speaker Output"]
        Browser["Browser WebRTC"]
    end
    
    CLIConnection --> WebSocket
    MoshiHandler --> WebSocket
    WebSocket --> MoshiServer
    
    CLISoundDevice --> Microphone
    CLISoundDevice --> Speakers
    WebRTC --> Browser
    
    CLIOpus --> OpusCodec
    GradioOpus --> OpusCodec
    
    CLIConnection --> CLIPrinter
    MoshiHandler --> GradioBlocks
```
Sources: [src/liquid_audio/moshi/client.py:19-51](), [src/liquid_audio/moshi/client_gradio.py:21-48](), [src/liquid_audio/moshi/server.py:40-61]()

## CLI Client Implementation

The CLI client is implemented through the `Connection` class [src/liquid_audio/moshi/client.py:19-27](), which manages real-time audio streaming over asynchronous WebSocket connections using `aiohttp`.

### Connection Class Architecture

```mermaid
graph TB
    subgraph "Connection Class"
        ConnectionInit["__init__()"]
        AudioInput["_on_audio_input()"]
        AudioOutput["_on_audio_output()"]
        QueueLoop["_queue_loop()"]
        DecoderLoop["_decoder_loop()"]
        RecvLoop["_recv_loop()"]
    end
    
    subgraph "Audio Streams"
        InputStream["sd.InputStream"]
        OutputStream["sd.OutputStream"]
        InputCallback["_on_audio_input"]
        OutputCallback["_on_audio_output"]
    end
    
    subgraph "Opus Processing"
        OpusWriter["sphn.OpusStreamWriter"]
        OpusReader["sphn.OpusStreamReader"]
        OutputQueue["queue.Queue"]
    end
    
    subgraph "WebSocket Communication"
        WebSocketSend["websocket.send_bytes()"]
        WebSocketReceive["async for message in websocket"]
        MessageTypes["Audio (0x01) / Text (0x02)"]
    end
    
    ConnectionInit --> InputStream
    ConnectionInit --> OutputStream
    ConnectionInit --> OpusWriter
    ConnectionInit --> OpusReader
    
    InputStream --> InputCallback
    OutputStream --> OutputCallback
    InputCallback --> AudioInput
    OutputCallback --> AudioOutput
    
    AudioInput --> OpusWriter
    QueueLoop --> OpusWriter
    QueueLoop --> WebSocketSend
    
    RecvLoop --> WebSocketReceive
    WebSocketReceive --> MessageTypes
    MessageTypes --> OpusReader
    DecoderLoop --> OpusReader
    DecoderLoop --> OutputQueue
    AudioOutput --> OutputQueue
```
Sources: [src/liquid_audio/moshi/client.py:19-142]()

### Key Components

**Connection Class Parameters:**
- `sample_rate`: Audio sample rate, typically 24000 Hz [src/liquid_audio/moshi/client.py:24]().
- `channels`: Number of audio channels, default 1 [src/liquid_audio/moshi/client.py:25]().
- `frame_size`: Audio frame size in samples, default 1920 [src/liquid_audio/moshi/client.py:26]().

**Audio Processing:**
- **Input**: Captured via `sd.InputStream` [src/liquid_audio/moshi/client.py:35](). The callback `_on_audio_input` appends PCM data to the `OpusStreamWriter` [src/liquid_audio/moshi/client.py:122-124]().
- **Output**: Managed by `sd.OutputStream` [src/liquid_audio/moshi/client.py:42](). The callback `_on_audio_output` pulls PCM data from `self._output_queue` [src/liquid_audio/moshi/client.py:126-136]().

**Asynchronous Loops:**
- `_queue_loop()`: Reads encoded bytes from `_opus_writer` and sends them via WebSocket with a `0x01` (audio) prefix [src/liquid_audio/moshi/client.py:52-64]().
- `_decoder_loop()`: Reads decoded PCM from `_opus_reader`, buffers it, and puts it into `_output_queue` in `frame_size` chunks [src/liquid_audio/moshi/client.py:66-80]().
- `_recv_loop()`: Listens for binary messages. If kind is `1` (audio), it appends to `_opus_reader` [src/liquid_audio/moshi/client.py:103-105](). If kind is `2` (text), it prints the decoded token via the printer [src/liquid_audio/moshi/client.py:107-109]().

Sources: [src/liquid_audio/moshi/client.py:52-141]()

## Gradio Web Client Implementation

The Gradio client uses the `MoshiHandler` class [src/liquid_audio/moshi/client_gradio.py:21-28](), which extends `gradio_webrtc.StreamHandler` to bridge the WebRTC stream with the Moshi WebSocket server.

### MoshiHandler Architecture

```mermaid
graph TB
    subgraph "MoshiHandler Class"
        HandlerInit["__init__()"]
        Receive["receive()"]
        Generator["generator()"]
        Emit["emit()"]
        Reset["reset()"]
    end
    
    subgraph "WebRTC Integration"
        WebRTCFrame["(sample_rate, NDArray) frame"]
        StreamHandler["gradio_webrtc.StreamHandler"]
        AdditionalOutputs["AdditionalOutputs (text)"]
    end
    
    subgraph "WebSocket Connection"
        SyncWebSocket["websockets.sync.client"]
        WSUrl["ws_url = .../api/chat"]
    end
    
    subgraph "Audio Processing"
        StreamWriter["sphn.OpusStreamWriter"]
        StreamReader["sphn.OpusStreamReader"]
        OutputData["all_output_data buffer"]
    end
    
    HandlerInit --> StreamHandler
    HandlerInit --> StreamWriter
    HandlerInit --> StreamReader
    
    Receive --> WebRTCFrame
    Receive --> StreamWriter
    Receive --> SyncWebSocket
    
    Generator --> SyncWebSocket
    Generator --> StreamReader
    Generator --> OutputData
    Generator --> AdditionalOutputs
    
    Emit --> Generator
```
Sources: [src/liquid_audio/moshi/client_gradio.py:21-111]()

### Gradio Integration

The web client uses `gradio_webrtc` to handle low-latency audio in the browser.
- **receive()**: Takes a PCM frame from the browser, encodes it via `OpusStreamWriter`, and sends it to the server [src/liquid_audio/moshi/client_gradio.py:50-57]().
- **generator()**: Iterates over messages from the synchronous WebSocket. It handles audio tokens (kind 1) by decoding them and yielding PCM chunks [src/liquid_audio/moshi/client_gradio.py:66-81](). It handles text tokens (kind 2) by yielding `AdditionalOutputs` [src/liquid_audio/moshi/client_gradio.py:82-84]().
- **emit()**: Drives the generator to return the next available output to the Gradio interface [src/liquid_audio/moshi/client_gradio.py:86-95]().

Sources: [src/liquid_audio/moshi/client_gradio.py:50-95](), [src/liquid_audio/moshi/client_gradio.py:132-157]()

## Message Protocol

Both clients and the server [src/liquid_audio/moshi/server.py:74-173]() adhere to a shared binary protocol over WebSockets.

### Message Format

| Prefix Byte | Message Type | Payload |
|-------------|--------------|---------|
| `0x00`      | Handshake    | Sent by server upon connection [src/liquid_audio/moshi/server.py:170](). |
| `0x01`      | Audio        | Opus-encoded audio bytes [src/liquid_audio/moshi/client.py:103](). |
| `0x02`      | Text         | UTF-8 encoded text token [src/liquid_audio/moshi/client.py:107](). |

### Data Flow in Server

The server handles these messages in `handle_chat` [src/liquid_audio/moshi/server.py:74]():
1. **recv_loop**: Receives audio bytes (kind 1) and appends to `opus_reader` [src/liquid_audio/moshi/server.py:98-100]().
2. **opus_loop**: Reads PCM from `opus_reader`, encodes it into tokens using `mimi.encode`, generates response tokens via `lm_gen.step`, and sends text tokens (kind 2) or audio (kind 1) back to the client [src/liquid_audio/moshi/server.py:107-151]().

Sources: [src/liquid_audio/moshi/server.py:74-173](), [src/liquid_audio/moshi/client.py:103-111]()

## Connection Management

### URL Construction

The CLI client supports connecting via host/port or a direct URL (e.g., Gradio tunnel). It automatically handles protocol mapping:
- If `--https` is set, it uses `wss://` [src/liquid_audio/moshi/client.py:147-149]().
- It maps `http/ws` to `ws` and `https/wss` to `wss` [src/liquid_audio/moshi/client.py:154-157]().

### Error Handling

The CLI client uses `_lost_connection()` to set a `_done` flag and log errors [src/liquid_audio/moshi/client.py:117-120](). The `_on_audio_output` callback handles empty queues by filling with zeros and printing a lag warning [src/liquid_audio/moshi/client.py:133-135]().

Sources: [src/liquid_audio/moshi/client.py:117-164](), [src/liquid_audio/moshi/client_gradio.py:29-39]()

---

# Page: Client Utilities and Terminal Output

# Client Utilities and Terminal Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/liquid_audio/moshi/client_utils.py](src/liquid_audio/moshi/client_utils.py)
- [src/liquid_audio/moshi/utils/__init__.py](src/liquid_audio/moshi/utils/__init__.py)
- [src/liquid_audio/moshi/utils/autocast.py](src/liquid_audio/moshi/utils/autocast.py)
- [src/liquid_audio/moshi/utils/compile.py](src/liquid_audio/moshi/utils/compile.py)
- [src/liquid_audio/moshi/utils/quantize.py](src/liquid_audio/moshi/utils/quantize.py)
- [src/liquid_audio/moshi/utils/sampling.py](src/liquid_audio/moshi/utils/sampling.py)
- [src/liquid_audio/moshi/utils/utils.py](src/liquid_audio/moshi/utils/utils.py)

</details>



This document covers the utility functions and classes that provide terminal output formatting, colored logging, and interactive console management for Moshi client applications. These utilities handle the visual presentation layer for command-line interactions with the Moshi inference system.

For information about the Moshi client architecture and WebSocket communication, see [Moshi Client Architecture](#5.1). For details about the conditioning framework used by Moshi, see [Conditioning Framework](#5.3).

## Purpose and Scope

The client utilities system provides a comprehensive set of tools for managing terminal output in Moshi client applications. This includes ANSI color formatting, structured logging, and dynamic line management for real-time text streaming. Beyond UI utilities, the system includes deep learning infrastructure helpers for torch compilation, autocasting, and quantization to support client-side model execution.

**Sources:** [src/liquid_audio/moshi/client_utils.py:1-217](), [src/liquid_audio/moshi/utils/autocast.py:1-46](), [src/liquid_audio/moshi/utils/compile.py:1-200]()

## System Overview

The client utilities are organized into several key components that work together to provide flexible terminal output and optimized inference capabilities:

```mermaid
graph TB
    subgraph "Terminal UI Space"
        colorize["colorize()"]
        make_log["make_log()"]
        RawPrinter["RawPrinter"]
        Printer["Printer"]
        Line["Line"]
    end
    
    subgraph "Inference Utility Space"
        TorchAutocast["TorchAutocast"]
        torch_compile_lazy["torch_compile_lazy()"]
        QLinear["QLinear"]
        sample_token["sample_token()"]
    end
    
    subgraph "Code Entity Mapping"
        Printer --> Line
        Line --> LineEntry["LineEntry"]
        torch_compile_lazy --> no_compile["no_compile()"]
        QLinear --> replace_linear_with_qlinear["replace_linear_with_qlinear()"]
    end
    
    colorize --> RawPrinter
    colorize --> Printer
    make_log --> Printer
```

**Sources:** [src/liquid_audio/moshi/client_utils.py:11-217](), [src/liquid_audio/moshi/utils/compile.py:21-54](), [src/liquid_audio/moshi/utils/quantize.py:13-58]()

## Color and Logging Utilities

### ANSI Color Formatting

The `colorize` function provides ANSI escape sequence formatting for colored terminal output:

| Function | Purpose | Parameters |
|----------|---------|------------|
| `colorize(text, color)` | Apply ANSI color codes to text | `text`: string to colorize<br/>`color`: ANSI color code |

The function wraps text with ANSI escape sequences using the pattern `\033[{color}m{text}\033[0m` to apply and reset colors [src/liquid_audio/moshi/client_utils.py:11-14]().

### Structured Logging

The logging system provides colored, categorized log messages:

```mermaid
graph LR
    make_log["make_log(level, msg)"]
    log_func["log(level, msg)"]
    
    subgraph "Log Levels"
        warning["warning<br/>[Warn] (red)"]
        info["info<br/>[Info] (blue)"]
        error["error<br/>[Err ] (red)"]
    end
    
    make_log --> log_func
    warning --> make_log
    info --> make_log
    error --> make_log
```

| Function | Purpose | Color Mapping |
|----------|---------|---------------|
| `make_log(level, msg)` | Format log message with colored prefix | warning/error: red (1;31)<br/>info: blue (1;34) |
| `log(level, msg)` | Print formatted log message | Calls `make_log` and prints result |

**Sources:** [src/liquid_audio/moshi/client_utils.py:17-31]()

## Printer Classes

### RawPrinter Class

The `RawPrinter` provides simple, unformatted output directly to streams:

```mermaid
graph TB
    RawPrinter["RawPrinter"]
    
    subgraph "Initialization"
        stream["stream: sys.stdout"]
        err_stream["err_stream: sys.stderr"]
    end
    
    subgraph "Methods"
        print_header_raw["print_header()<br/>(no-op)"]
        print_token_raw["print_token(token)<br/>Direct stream write"]
        log_raw["log(level, msg)<br/>Simple stderr output"]
        print_lag_raw["print_lag()<br/>Colored [LAG] to stderr"]
        print_pending_raw["print_pending()<br/>(no-op)"]
    end
    
    RawPrinter --> stream
    RawPrinter --> err_stream
    RawPrinter --> print_header_raw
    RawPrinter --> print_token_raw
    RawPrinter --> log_raw
    RawPrinter --> print_lag_raw
    RawPrinter --> print_pending_raw
```

**Sources:** [src/liquid_audio/moshi/client_utils.py:34-55]()

### Advanced Printer System

The advanced printer system consists of three interconnected classes: `LineEntry`, `Line`, and `Printer`.

#### LineEntry Dataclass

Represents a single colored text entry [src/liquid_audio/moshi/client_utils.py:57-61]():

| Field | Type | Purpose |
|-------|------|---------|
| `msg` | `str` | Text content |
| `color` | `str \| None` | Optional ANSI color code |

Key methods:
- `render()`: Returns colored or plain text based on color field [src/liquid_audio/moshi/client_utils.py:62-66]().
- `__len__()`: Returns length of message text [src/liquid_audio/moshi/client_utils.py:68-69]().

#### Line Class

Manages a single line of terminal output with dynamic content modification:

```mermaid
graph TB
    Line["Line(stream)"]
    
    subgraph "State Management"
        line_entries["_line: list[LineEntry]"]
        has_padding["_has_padding: bool"]
        max_length["_max_line_length: int"]
    end
    
    subgraph "Core Methods"
        add_method["add(msg, color)<br/>Add colored entry"]
        erase_method["erase(count)<br/>Remove entries"]
        newline_method["newline()<br/>Complete line"]
        flush_method["flush()<br/>Pad and flush"]
    end
    
    Line --> line_entries
    Line --> has_padding
    Line --> max_length
    Line --> add_method
    Line --> erase_method
    Line --> newline_method
    Line --> flush_method
```

**Sources:** [src/liquid_audio/moshi/client_utils.py:72-125]()

#### Printer Class

The main printer class provides column-aware, formatted output with advanced features like token wrapping and animation [src/liquid_audio/moshi/client_utils.py:127-135]().

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| Column width tracking | `max_cols` parameter | Prevent text overflow [src/liquid_audio/moshi/client_utils.py:129]() |
| Smart word wrapping | Token boundary detection | Maintain readable line breaks [src/liquid_audio/moshi/client_utils.py:151-190]() |
| Padding management | `_has_padding` state | Clean line erasure [src/liquid_audio/moshi/client_utils.py:123]() |
| Pending State | `_pending_count` | Animate spinners during async ops [src/liquid_audio/moshi/client_utils.py:205-214]() |

## Inference Utilities

The system includes specialized utilities for model execution and optimization.

### Compilation and Autocast

- **`TorchAutocast`**: A wrapper for `torch.autocast` that handles device-specific runtime errors and provides helpful debugging messages for cluster-specific dtypes [src/liquid_audio/moshi/utils/autocast.py:14-46]().
- **`torch_compile_lazy`**: A decorator that lazily compiles functions only when they are first called, avoiding overhead during startup or in environments where `NO_TORCH_COMPILE` is set [src/liquid_audio/moshi/utils/compile.py:37-54]().
- **`no_compile`**: A context manager to temporarily disable `torch.compile` [src/liquid_audio/moshi/utils/compile.py:25-36]().

### Quantization and Sampling

- **`QLinear`**: Implements 8-bit vectorwise quantization using `bitsandbytes` [src/liquid_audio/moshi/utils/quantize.py:13-40]().
- **`replace_linear_with_qlinear`**: Recursively replaces standard `nn.Linear` layers with quantized versions [src/liquid_audio/moshi/utils/quantize.py:43-58]().
- **`sample_token`**: A high-level sampling utility supporting greedy, Top-K, and Top-P (Nucleus) sampling strategies with temperature scaling [src/liquid_audio/moshi/utils/sampling.py:86-106]().

### Loss Computation

The `cross_entropy` utility computes codebook-level cross entropy for multi-codebook targets, featuring:
- Soft clipping of logits to avoid numerical instability [src/liquid_audio/moshi/utils/utils.py:9-20]().
- Memory-efficient chunked processing to prevent OOM on large cardinalities [src/liquid_audio/moshi/utils/utils.py:39-49]().
- Support for temporal masking [src/liquid_audio/moshi/utils/utils.py:51-52]().

**Sources:** [src/liquid_audio/moshi/utils/utils.py:7-53](), [src/liquid_audio/moshi/utils/sampling.py:86-106](), [src/liquid_audio/moshi/utils/quantize.py:13-58]()

---

# Page: Conditioning Framework

# Conditioning Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/liquid_audio/moshi/conditioners/__init__.py](src/liquid_audio/moshi/conditioners/__init__.py)
- [src/liquid_audio/moshi/conditioners/base.py](src/liquid_audio/moshi/conditioners/base.py)
- [src/liquid_audio/moshi/conditioners/tensors.py](src/liquid_audio/moshi/conditioners/tensors.py)
- [src/liquid_audio/moshi/conditioners/text.py](src/liquid_audio/moshi/conditioners/text.py)

</details>



This document covers the advanced conditioning system used in the Moshi inference pipeline for managing and applying conditions during audio generation. The framework provides a flexible architecture for incorporating various types of conditioning information (text, tensors) into the generation process through different fusion strategies.

For information about the broader Moshi inference system, see [Moshi Client Architecture](#5.1). For client-side utilities, see [Client Utilities and Terminal Output](#5.2).

## Overview

The conditioning framework implements a multi-stage pipeline that processes conditioning inputs, converts them to embeddings, and fuses them with the main model input using various strategies. The system supports both text-based and tensor-based conditions, with pluggable conditioner modules and configurable fusion methods.

**Core Conditioning Pipeline**

```mermaid
graph TB
    subgraph "Input Stage"
        CA["ConditionAttributes"]
        TEXT["text: Dict[str, Optional[str]]"]
        TENSOR["tensor: Dict[str, TensorCondition]"]
        CA --> TEXT
        CA --> TENSOR
    end
    
    subgraph "Processing Stage"
        CP["ConditionProvider"]
        BC["BaseConditioner instances"]
        PREP["prepare() method"]
        FORWARD["forward() method"]
        
        TEXT --> CP
        TENSOR --> CP
        CP --> BC
        BC --> PREP
        PREP --> FORWARD
    end
    
    subgraph "Output Stage"
        CT["ConditionType (condition, mask)"]
        CF["ConditionFuser"]
        FUSION["Fusion methods: sum/prepend/cross"]
        
        FORWARD --> CT
        CT --> CF
        CF --> FUSION
    end
    
    subgraph "Integration"
        MODEL["Model Input"]
        CROSS_ATTN["Cross Attention"]
        SUM_OFFSET["Sum Offset"]
        PREPEND_SEQ["Prepend Sequence"]
        
        FUSION --> CROSS_ATTN
        FUSION --> SUM_OFFSET
        FUSION --> PREPEND_SEQ
        CROSS_ATTN --> MODEL
        SUM_OFFSET --> MODEL
        PREPEND_SEQ --> MODEL
    end
```

Sources: [src/liquid_audio/moshi/conditioners/base.py:1-437](), [src/liquid_audio/moshi/conditioners/__init__.py:5-10]()

## Core Data Structures

The conditioning framework defines several key data structures for representing and processing conditioning information:

### ConditionType and TensorCondition

The `ConditionType` serves as the standard output format for all conditioners, while `TensorCondition` represents input to tensor-based conditioners:

```mermaid
classDiagram
    class ConditionType {
        +torch.Tensor condition
        +torch.Tensor mask
    }
    
    class TensorCondition {
        +torch.Tensor tensor
        +torch.Tensor mask
        +from_tensor(tensor) TensorCondition$
        +cat(conditions) TensorCondition$
    }
    
    class ConditionAttributes {
        +Dict[str, Optional[str]] text
        +Dict[str, TensorCondition] tensor
        +text_attributes() Iterable[str]
        +tensor_attributes() Iterable[str]
        +condition_types() FrozenSet[str]$
        +copy() ConditionAttributes
    }
    
    ConditionAttributes --> TensorCondition : contains
```

Sources: [src/liquid_audio/moshi/conditioners/base.py:25-30](), [src/liquid_audio/moshi/conditioners/base.py:33-60](), [src/liquid_audio/moshi/conditioners/base.py:62-88]()

### ConditionAttributes Structure

| Field | Type | Description |
|-------|------|-------------|
| `text` | `Dict[str, Optional[str]]` | Text-based conditions keyed by attribute name |
| `tensor` | `Dict[str, TensorCondition]` | Tensor-based conditions with masks |

The `TensorCondition.cat()` method enables batching multiple tensor conditions by padding and concatenating them appropriately [src/liquid_audio/moshi/conditioners/base.py:47-59]().

Sources: [src/liquid_audio/moshi/conditioners/base.py:71-72](), [src/liquid_audio/moshi/conditioners/base.py:47-59]()

## Conditioner Architecture

The conditioning framework uses an inheritance hierarchy based on `BaseConditioner` to support different types of conditioning inputs. 

**Conditioner Class Hierarchy**

```mermaid
classDiagram
    class BaseConditioner~Prepared~ {
        <<abstract>>
        +int dim
        +int output_dim
        +bool pad_empty
        +nn.Module output_proj
        +Optional~torch.Tensor~ learnt_padding
        +prepare(*args, **kwargs) Prepared*
        +_get_condition(inputs) ConditionType*
        +forward(inputs) ConditionType
    }
    
    class _BaseTextConditioner~Prepared~ {
        <<abstract>>
    }
    
    class _BaseTensorConditioner~Prepared~ {
        <<abstract>>
    }
    
    class TensorConditioner {
        +prepare(tensor) TensorCondition
        +_get_condition(inputs) ConditionType
    }

    class LUTConditioner {
        +nn.Embedding embed
        +Tokenizer tokenizer
        +prepare(x) TokenizedText
        +_get_condition(inputs) ConditionType
    }
    
    BaseConditioner <|-- _BaseTextConditioner
    BaseConditioner <|-- _BaseTensorConditioner
    _BaseTensorConditioner <|-- TensorConditioner
    _BaseTextConditioner <|-- LUTConditioner
```

Sources: [src/liquid_audio/moshi/conditioners/base.py:93-166](), [src/liquid_audio/moshi/conditioners/base.py:168-173](), [src/liquid_audio/moshi/conditioners/tensors.py:7-16](), [src/liquid_audio/moshi/conditioners/text.py:106-135]()

### BaseConditioner Implementation

The `BaseConditioner` class provides common functionality for all conditioners:

- **Output projection**: Configurable linear transformation to target dimensionality [src/liquid_audio/moshi/conditioners/base.py:118-122]().
- **Padding handling**: Optional learned or zero padding for empty conditions [src/liquid_audio/moshi/conditioners/base.py:124-129]().
- **Two-stage processing**: `prepare()` for synchronization-heavy operations (e.g., tokenization), `forward()` for computation [src/liquid_audio/moshi/conditioners/base.py:131-165]().

Sources: [src/liquid_audio/moshi/conditioners/base.py:105-129](), [src/liquid_audio/moshi/conditioners/base.py:151-165]()

### Specialized Conditioners

#### LUTConditioner
The `LUTConditioner` implements text conditioning via a Lookup Table (LUT) using `nn.Embedding` [src/liquid_audio/moshi/conditioners/text.py:106-118](). It utilizes a `Tokenizer` to map text strings to discrete indices. The `NoopTokenizer` variant supports a "hash trick" or a fixed list of `possible_values` to map strings to bins [src/liquid_audio/moshi/conditioners/text.py:76-103]().

#### TensorConditioner
The `TensorConditioner` is a pass-through module for raw tensor data, ensuring the input `TensorCondition` is moved to the correct device during the `prepare` phase [src/liquid_audio/moshi/conditioners/tensors.py:7-16]().

Sources: [src/liquid_audio/moshi/conditioners/text.py:106-135](), [src/liquid_audio/moshi/conditioners/text.py:34-44](), [src/liquid_audio/moshi/conditioners/tensors.py:7-16]()

## Condition Provider System

The `ConditionProvider` class orchestrates multiple conditioner instances and manages the preparation and processing of conditioning inputs:

**ConditionProvider Data Flow**

```mermaid
graph TB
    subgraph "Input Collation"
        ATTRS["List[ConditionAttributes]"]
        COLLATE_TEXT["_collate_text()"]
        COLLATE_TENSOR["_collate_tensors()"]
        TEXT_BATCH["Dict[str, List[Optional[str]]]"]
        TENSOR_BATCH["Dict[str, TensorCondition]"]
        
        ATTRS --> COLLATE_TEXT
        ATTRS --> COLLATE_TENSOR
        COLLATE_TEXT --> TEXT_BATCH
        COLLATE_TENSOR --> TENSOR_BATCH
    end
    
    subgraph "Conditioner Processing"
        CONDITIONERS["ModuleDict[str, BaseConditioner]"]
        PREPARE_PHASE["prepare() calls"]
        FORWARD_PHASE["forward() calls"]
        PREPARED["Dict[str, Any]"]
        CONDITIONS["Dict[str, ConditionType]"]
        
        TEXT_BATCH --> CONDITIONERS
        TENSOR_BATCH --> CONDITIONERS
        CONDITIONERS --> PREPARE_PHASE
        PREPARE_PHASE --> PREPARED
        PREPARED --> FORWARD_PHASE
        FORWARD_PHASE --> CONDITIONS
    end
    
    subgraph "Output"
        FINAL["ConditionTensors = Dict[str, ConditionType]"]
        CONDITIONS --> FINAL
    end
```

Sources: [src/liquid_audio/moshi/conditioners/base.py:225-347]()

### Collation Methods

The `ConditionProvider` implements specialized collation for different condition types:

- **Text Collation**: Aggregates text conditions across batch samples into lists keyed by attribute name [src/liquid_audio/moshi/conditioners/base.py:246-271]().
- **Tensor Collation**: Uses `TensorCondition.cat()` to batch tensor conditions with appropriate padding [src/liquid_audio/moshi/conditioners/base.py:273-291]().

Sources: [src/liquid_audio/moshi/conditioners/base.py:246-271](), [src/liquid_audio/moshi/conditioners/base.py:273-291]()

## Condition Fusion Methods

The `ConditionFuser` class implements three fusion strategies for integrating conditions with model inputs:

**Fusion Architecture**

```mermaid
graph TB
    subgraph "Fusion Configuration"
        FUSE2COND["fuse2cond: Dict[str, List[str]]"]
        SUM_CONFIG['"sum": condition_names']
        PREPEND_CONFIG['"prepend": condition_names']
        CROSS_CONFIG['"cross": condition_names']
        
        FUSE2COND --> SUM_CONFIG
        FUSE2COND --> PREPEND_CONFIG
        FUSE2COND --> CROSS_CONFIG
    end
    
    subgraph "Fusion Methods"
        GET_SUM["get_sum()"]
        GET_PREPEND["get_prepend()"]
        GET_CROSS["get_cross()"]
        
        SUM_CONFIG --> GET_SUM
        PREPEND_CONFIG --> GET_PREPEND
        CROSS_CONFIG --> GET_CROSS
    end
    
    subgraph "Output Tensors"
        SUM_TENSOR["Sum offset tensor"]
        PREPEND_TENSOR["Prepend sequence tensor"]
        CROSS_TENSOR["Cross attention tensor"]
        POS_EMB["Optional positional embeddings"]
        
        GET_SUM --> SUM_TENSOR
        GET_PREPEND --> PREPEND_TENSOR
        GET_CROSS --> CROSS_TENSOR
        CROSS_TENSOR --> POS_EMB
    end
    
    subgraph "Model Integration"
        TRANSFORMER["Transformer model"]
        SHARED_OFFSET["Shared step offset"]
        SEQUENCE_PREFIX["Sequence prefix"]
        CROSS_ATTENTION["Cross attention mechanism"]
        
        SUM_TENSOR --> SHARED_OFFSET
        PREPEND_TENSOR --> SEQUENCE_PREFIX
        POS_EMB --> CROSS_ATTENTION
        SHARED_OFFSET --> TRANSFORMER
        SEQUENCE_PREFIX --> TRANSFORMER
        CROSS_ATTENTION --> TRANSFORMER
    end
```

Sources: [src/liquid_audio/moshi/conditioners/base.py:349-436]()

### Fusion Method Details

| Method | Purpose | Implementation | Constraints |
|--------|---------|----------------|-------------|
| **sum** | Shared offset added to each step | Sums condition tensors element-wise [src/liquid_audio/moshi/conditioners/base.py:411-421]() | Conditions must have shape `[B, 1, D]` |
| **prepend** | Prefix tokens to transformer sequence | Concatenates conditions along sequence dimension [src/liquid_audio/moshi/conditioners/base.py:423-436]() | Combined with sum offset if present |
| **cross** | Cross-attention conditioning | Concatenates conditions for attention mechanism [src/liquid_audio/moshi/conditioners/base.py:392-409]() | Optional sinusoidal positional embeddings |

The `cross` fusion method supports positional embeddings controlled by `cross_attention_pos_emb` and `cross_attention_pos_emb_scale` parameters [src/liquid_audio/moshi/conditioners/base.py:396-409]().

Sources: [src/liquid_audio/moshi/conditioners/base.py:411-421](), [src/liquid_audio/moshi/conditioners/base.py:423-436](), [src/liquid_audio/moshi/conditioners/base.py:392-409]()

## Utility Functions

The framework provides several utility functions for condition manipulation:

- **Dropout Functions**: `dropout_tensor()`, `dropout_condition_()`, and `dropout_all_conditions()` enable nullifying conditions during training or inference for regularization or ablation studies [src/liquid_audio/moshi/conditioners/base.py:176-222]().
- **Masking**: `length_to_mask()` converts sequence lengths to boolean masks for padded operations [src/liquid_audio/moshi/conditioners/text.py:18-32]().

Sources: [src/liquid_audio/moshi/conditioners/base.py:176-222](), [src/liquid_audio/moshi/conditioners/text.py:18-32]()

---

# Page: Moshi Models and Quantization

# Moshi Models and Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/liquid_audio/moshi/models/compression.py](src/liquid_audio/moshi/models/compression.py)
- [src/liquid_audio/moshi/models/lm.py](src/liquid_audio/moshi/models/lm.py)
- [src/liquid_audio/moshi/models/lm_utils.py](src/liquid_audio/moshi/models/lm_utils.py)
- [src/liquid_audio/moshi/models/loaders.py](src/liquid_audio/moshi/models/loaders.py)
- [src/liquid_audio/moshi/models/tts.py](src/liquid_audio/moshi/models/tts.py)
- [src/liquid_audio/moshi/quantization/__init__.py](src/liquid_audio/moshi/quantization/__init__.py)
- [src/liquid_audio/moshi/quantization/base.py](src/liquid_audio/moshi/quantization/base.py)
- [src/liquid_audio/moshi/quantization/core_vq.py](src/liquid_audio/moshi/quantization/core_vq.py)
- [src/liquid_audio/moshi/quantization/vq.py](src/liquid_audio/moshi/quantization/vq.py)

</details>



Moshi is an end-to-end speech-to-speech foundation model that utilizes a hierarchical compression and language modeling system. This page documents the Moshi compression models (`MimiModel`), the language modeling architecture (`LMModel`), and the Residual Vector Quantization (RVQ) system used to discretize audio into tokens.

## Compression Architecture (Mimi)

The `MimiModel` serves as the audio tokenizer, converting raw waveforms into discrete codes and reconstructing audio from those codes [src/liquid_audio/moshi/models/compression.py:105-106](). It typically wraps a SEANet encoder-decoder architecture with an internal transformer and a quantizer [src/liquid_audio/moshi/models/compression.py:128-145]().

### Mimi Pipeline Data Flow

The following diagram illustrates how raw audio is processed through the Mimi system to produce discrete tokens for the Language Model.

**Audio Tokenization Flow**
```mermaid
graph TD
    subgraph "MimiModel Pipeline"
        Input["Raw Waveform [B, C, T]"] --> Encoder["SEANetEncoder"]
        Encoder --> EncTrans["Encoder Transformer"]
        EncTrans --> Resample["Latent Resampling"]
        Resample --> Quantizer["ResidualVectorQuantizer"]
        Quantizer --> Codes["Discrete Tokens [B, K, T]"]
        
        Codes --> DeQuant["VQ Decode"]
        DeQuant --> DecTrans["Decoder Transformer"]
        DecTrans --> Decoder["SEANetDecoder"]
        Decoder --> Output["Reconstructed Audio"]
    end
```
Sources: [src/liquid_audio/moshi/models/compression.py:105-156](), [src/liquid_audio/moshi/models/loaders.py:38-80]()

### Key Components of MimiModel
- **Encoder/Decoder**: Usually `SEANetEncoder` and `SEANetDecoder` instances [src/liquid_audio/moshi/models/loaders.py:23]().
- **Transformers**: Optional `encoder_transformer` and `decoder_transformer` for modeling long-range dependencies in the latent space [src/liquid_audio/moshi/models/compression.py:149-150]().
- **Resampling**: Mimi can handle differences between the encoder frame rate and the target quantizer frame rate using interpolation, convolution, or average pooling [src/liquid_audio/moshi/models/compression.py:183-197]().

## Residual Vector Quantization (RVQ)

Moshi uses a hierarchical quantization system where audio is represented by multiple streams of tokens (codebooks).

### RVQ Implementation
The `ResidualVectorQuantizer` class manages multiple vector quantizers. Each successive quantizer models the residual error of the previous ones [src/liquid_audio/moshi/quantization/vq.py:21-93]().

| Class | Role | Reference |
| :--- | :--- | :--- |
| `BaseQuantizer` | Abstract base for all quantization modules | [src/liquid_audio/moshi/quantization/base.py:31]() |
| `ResidualVectorQuantizer` | Implements standard RVQ with projection layers | [src/liquid_audio/moshi/quantization/vq.py:21]() |
| `SplitResidualVectorQuantizer` | Splits latent space for parallel quantization | [src/liquid_audio/moshi/quantization/vq.py:168]() |
| `EuclideanCodebook` | Manages the codebook vectors and EMA updates | [src/liquid_audio/moshi/quantization/core_vq.py:105]() |

### Codebook Management
The `EuclideanCodebook` uses Exponential Moving Averages (EMA) to update cluster centroids and includes logic for replacing "dead" or underused centroids based on a `threshold_usage_ratio` [src/liquid_audio/moshi/quantization/core_vq.py:133-148]().

Sources: [src/liquid_audio/moshi/quantization/vq.py:21-124](), [src/liquid_audio/moshi/quantization/core_vq.py:105-187]()

## Language Model Architecture (LMModel)

The `LMModel` is a transformer-based system that models multiple parallel streams of codes (text and audio) [src/liquid_audio/moshi/models/lm.py:49-50]().

### Delayed Streams Modeling (DSM)
To handle the temporal alignment between text and audio, Moshi uses a "delays" mechanism. Audio tokens are shifted in time relative to text tokens to allow the model to process acoustic information before predicting corresponding text or vice versa [src/liquid_audio/moshi/models/lm_utils.py:9-20]().

**LM Entity Mapping**
```mermaid
graph LR
    subgraph "LMModel (lm.py)"
        LM["LMModel"]
        Trans["StreamingTransformer"]
        Dep["Depformer (Inner Transformer)"]
    end

    subgraph "Input Streams"
        Text["Text Tokens"] --> T_Emb["text_emb (ScaledEmbedding)"]
        Audio["Audio Tokens [n_q]"] --> A_Emb["emb (ModuleList of ScaledEmbedding)"]
    end

    T_Emb --> LM
    A_Emb --> LM
    LM --> Trans
    Trans --> Dep
    Dep --> Logits["LMOutput (logits, mask)"]
```
Sources: [src/liquid_audio/moshi/models/lm.py:49-170](), [src/liquid_audio/moshi/models/lm_utils.py:66-124]()

### Model Configuration
Standard Moshi configurations involve a large transformer backbone (e.g., 32 layers, 4096 dim) and a smaller "Depformer" for modeling dependencies between codebooks at the same time step [src/liquid_audio/moshi/models/loaders.py:82-111]().

- **Main Transformer**: Processes the temporal sequence of muxed embeddings [src/liquid_audio/moshi/models/lm.py:145-157]().
- **Depformer**: A specialized transformer that predicts the $k$-th codebook token conditioned on the $0 \dots k-1$ tokens of the same frame [src/liquid_audio/moshi/models/lm.py:159-170]().

## TTS State Machine

For Text-to-Speech (TTS) tasks, Moshi uses a `StateMachine` to manage the transition from raw text to timed tokens [src/liquid_audio/moshi/models/tts.py:127-146]().

- **TokenIds**: Defines special tokens like `new_word`, `pad`, `main`, and `other` to control the generation flow [src/liquid_audio/moshi/models/tts.py:34-55]().
- **State**: Tracks the queue of words to be generated (`entries`) and the remaining forced padding [src/liquid_audio/moshi/models/tts.py:75-101]().
- **Process**: The `process` function determines if the model should output a new word or continue padding based on the current state and model prediction [src/liquid_audio/moshi/models/tts.py:157-180]().

Sources: [src/liquid_audio/moshi/models/tts.py:34-180]()

## Model Loading and Checkpoints

The `loaders.py` module provides utilities to retrieve pretrained weights from Hugging Face or local storage.

- **CheckpointInfo**: A dataclass containing paths to Moshi weights, Mimi weights, and text tokenizers [src/liquid_audio/moshi/models/loaders.py:136-167]().
- **Default Hyperparameters**: The system defaults to a sample rate of 24kHz and a frame rate of 12.5Hz for audio tokenization [src/liquid_audio/moshi/models/loaders.py:28-29]().

Sources: [src/liquid_audio/moshi/models/loaders.py:1-133]()

---

# Page: Moshi Neural Modules

# Moshi Neural Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/liquid_audio/moshi/modules/conv.py](src/liquid_audio/moshi/modules/conv.py)
- [src/liquid_audio/moshi/modules/conv_test.py](src/liquid_audio/moshi/modules/conv_test.py)
- [src/liquid_audio/moshi/modules/gating.py](src/liquid_audio/moshi/modules/gating.py)
- [src/liquid_audio/moshi/modules/lora.py](src/liquid_audio/moshi/modules/lora.py)
- [src/liquid_audio/moshi/modules/resample.py](src/liquid_audio/moshi/modules/resample.py)
- [src/liquid_audio/moshi/modules/rope.py](src/liquid_audio/moshi/modules/rope.py)
- [src/liquid_audio/moshi/modules/seanet.py](src/liquid_audio/moshi/modules/seanet.py)
- [src/liquid_audio/moshi/modules/seanet_test.py](src/liquid_audio/moshi/modules/seanet_test.py)
- [src/liquid_audio/moshi/modules/streaming.py](src/liquid_audio/moshi/modules/streaming.py)
- [src/liquid_audio/moshi/modules/transformer.py](src/liquid_audio/moshi/modules/transformer.py)

</details>



Moshi is built upon a foundation of specialized neural building blocks designed for high-performance audio processing and low-latency streaming. These modules encompass the SEANet architecture for audio compression, streaming-aware convolutions, rotational positional embeddings (RoPE), and parameter-efficient fine-tuning via LoRA.

## Streaming Infrastructure

The core of Moshi's real-time capability is the `StreamingModule` API. This framework allows modules to maintain an internal state across sequential forward passes, enabling processing of audio chunks without losing temporal context.

### State Management
The `State` class manages batch-specific metadata, including an `exec_mask` to handle variable-length sequences within a batch during inference [src/liquid_audio/moshi/modules/streaming.py:25-42]().

### Streaming Module API
`StreamingModule` provides a context manager `streaming(batch_size)` to initialize and tear down the streaming state across a model hierarchy [src/liquid_audio/moshi/modules/streaming.py:131-137](). It automatically propagates streaming status to all child modules [src/liquid_audio/moshi/modules/streaming.py:110-117]().

**Streaming Data Flow**
```mermaid
graph TD
    subgraph "Streaming Context"
        A["streaming(batch_size)"] --> B["_start_streaming"]
        B --> C["_init_streaming_state"]
        C --> D["Process Chunk 1"]
        D --> E["Update Internal State"]
        E --> F["Process Chunk 2"]
        F --> G["_stop_streaming"]
    end
    G --> H["Clear State"]
```
*Sources: [src/liquid_audio/moshi/modules/streaming.py:54-137]()*

## SEANet: Encoder and Decoder

The SEANet (Speech Enhancement and Analysis Network) architecture serves as the backbone for the Mimi audio codec. It consists of a symmetric encoder-decoder structure using residual blocks and strided convolutions.

### SEANetResnetBlock
The `SEANetResnetBlock` implements a residual branch with dilated convolutions to increase the receptive field [src/liquid_audio/moshi/modules/seanet.py:20-51](). It supports "true skip" (Identity) or a streamable 1x1 convolution shortcut [src/liquid_audio/moshi/modules/seanet.py:77-88]().

### Encoder and Decoder Structure
*   **SEANetEncoder**: Gradually downsamples the audio signal using strided `StreamingConv1d` layers and residual blocks [src/liquid_audio/moshi/modules/seanet.py:96-175]().
*   **SEANetDecoder**: Upsamples the latent representation back to the original audio sample rate using `StreamingConvTranspose1d` [src/liquid_audio/moshi/modules/seanet.py:236-320]().

**SEANet Entity Map**
```mermaid
graph LR
    subgraph "Encoder Space"
        E["SEANetEncoder"] -- "contains" --> EB["StreamingConv1d"]
        E -- "contains" --> ER["SEANetResnetBlock"]
    end
    subgraph "Decoder Space"
        D["SEANetDecoder"] -- "contains" --> DT["StreamingConvTranspose1d"]
        D -- "contains" --> DR["SEANetResnetBlock"]
    end
    EB -- "inherits" --> SM["StreamingModule"]
    DT -- "inherits" --> SM
```
*Sources: [src/liquid_audio/moshi/modules/seanet.py:96-320](), [src/liquid_audio/moshi/modules/conv.py:172-230]()*

## Convolutional Modules

Moshi utilizes specialized 1D convolutions that handle causal padding and state persistence.

| Class | Purpose | Key Features |
| :--- | :--- | :--- |
| `NormConv1d` | Standard Conv1d wrapper | Supports `weight_norm` [src/liquid_audio/moshi/modules/conv.py:113-134]() |
| `StreamingConv1d` | Causal convolution | Manages `_StreamingConv1dState` for temporal continuity [src/liquid_audio/moshi/modules/conv.py:172-212]() |
| `StreamingConvTranspose1d` | Causal upsampling | Handles overlap-add state during streaming [src/liquid_audio/moshi/modules/conv.py:236-281]() |

### Padding and Alignment
To ensure audio length consistency, the system uses `pad_for_conv1d`, which adds extra padding at the end of a signal so the last window is full [src/liquid_audio/moshi/modules/conv.py:62-76]().

*Sources: [src/liquid_audio/moshi/modules/conv.py:62-281]()*

## Attention and Positional Encoding

### Rotary Positional Embedding (RoPE)
The `RotaryEmbedding` class implements RoPE, which applies a rotation to queries and keys in the complex plane [src/liquid_audio/moshi/modules/rope.py:71-90](). This allows the model to capture relative positions effectively in a streaming context by applying an `offset` to the rotation frequencies [src/liquid_audio/moshi/modules/rope.py:12-23]().

### KVCache Management
The `RingKVCache` is an optimized cache system designed for compatibility with CUDA Graphs. It uses a circular buffer (ring) to manage keys and values with a fixed `capacity`, avoiding memory reallocations during inference [src/liquid_audio/moshi/modules/transformer.py:187-207]().

**Attention Module Map**
```mermaid
graph TD
    subgraph "Transformer Block"
        MHA["StreamingMultiheadAttention"]
        ROPE["RotaryEmbedding"]
        KV["RingKVCache"]
    end
    MHA -- "uses" --> ROPE
    MHA -- "maintains" --> KV
    ROPE -- "calls" --> AR["apply_rope"]
```
*Sources: [src/liquid_audio/moshi/modules/transformer.py:187-400](), [src/liquid_audio/moshi/modules/rope.py:11-90]()*

## Gating and LoRA

### Activation Gating
The `ActivationGating` module implements a Feed-Forward Network (FFN) with a gating mechanism: $x = \text{act}(W_{gate}x) \odot (W_{up}x)$ [src/liquid_audio/moshi/modules/gating.py:39-66](). It includes a `gating_forward_kernel` optimized for `torch.compile` [src/liquid_audio/moshi/modules/gating.py:13-22]().

### Low-Rank Adaptation (LoRA)
`LoRALinear` provides parameter-efficient fine-tuning by injecting low-rank matrices $A$ and $B$ alongside a frozen weight $W$ [src/liquid_audio/moshi/modules/lora.py:44-66]().
*   **Forward Pass**: $y = Wx + \text{scaling} \cdot (BAx)$ [src/liquid_audio/moshi/modules/lora.py:116-118]().
*   **Merging**: Weights can be merged back into a standard `nn.Linear` using `replace_lora_with_linear` for efficient inference [src/liquid_audio/moshi/modules/lora.py:25-42]().

*Sources: [src/liquid_audio/moshi/modules/gating.py:13-116](), [src/liquid_audio/moshi/modules/lora.py:5-123]()*

## Resampling Modules

The resampling modules provide learnable or fixed downsampling and upsampling using convolutions.

*   **ConvDownsample1d**: Uses a `StreamingConv1d` with a kernel size of $2 \times \text{stride}$. If not learnable, weights are initialized to a simple average [src/liquid_audio/moshi/modules/resample.py:14-56]().
*   **ConvTrUpsample1d**: Uses a `StreamingConvTranspose1d` for upsampling. It includes a normalization step to handle potential artifacts from the transposed convolution overlap [src/liquid_audio/moshi/modules/resample.py:68-119]().

*Sources: [src/liquid_audio/moshi/modules/resample.py:14-119]()*

---

# Page: Development and Infrastructure

# Development and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/check.yml](.github/workflows/check.yml)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This document covers the development infrastructure, build configuration, and CI/CD pipeline for the LFM2-Audio project. It provides essential information for developers contributing to the codebase, including project setup, automated quality checks, and configuration management.

## Project Configuration

The project uses modern Python packaging standards with `pyproject.toml` as the central configuration file. The build system leverages `uv` for fast dependency resolution and package management.

### Package Metadata and Dependencies

The project is configured as `liquid-audio` version 1.1.0 [pyproject.toml:2-3](), requiring Python 3.12 or later [pyproject.toml:11](). Core dependencies include:

| Dependency | Version | Purpose |
|------------|---------|---------|
| `torch` | ≥2.8.0 | Deep learning framework [pyproject.toml:17]() |
| `transformers` | ≥4.55.4 | HuggingFace model integration [pyproject.toml:20]() |
| `torchaudio` | ≥2.8.0 | Audio processing [pyproject.toml:18]() |
| `accelerate` | ≥1.10.1 | Model acceleration and distributed training [pyproject.toml:13]() |
| `librosa` | ≥0.11.0 | Audio analysis and feature extraction [pyproject.toml:15]() |
| `sentencepiece` | ≥0.2.1 | Text tokenization [pyproject.toml:16]() |
| `einops` | ≥0.8.1 | Tensor operations [pyproject.toml:14]() |
| `torchcodec` | ≥0.9.1 | Audio/Video decoding [pyproject.toml:19]() |

The project provides an optional `demo` dependency group that includes `fastrtc[vad]` for voice activity detection in real-time demos [pyproject.toml:32-35]().

### Console Scripts

The package exposes a single console script:
- `liquid-audio-demo`: Entry point for the chat demo interface, mapped to the `main` function in `liquid_audio.demo.chat` [pyproject.toml:29-30]().

For detailed explanation of pyproject.toml configuration, dependencies, and build settings, see [Project Configuration](#6.1).

### Build System Configuration

```mermaid
graph TB
    subgraph "Build System"
        UV_BUILD["uv_build"] 
        PYPROJECT["pyproject.toml"]
        UV_LOCK["uv.lock"]
    end
    
    subgraph "Dependencies"
        CORE_DEPS["Core Dependencies<br/>torch, transformers, etc."]
        OPTIONAL_DEPS["Optional Dependencies<br/>demo group"]
        DEV_DEPS["Development Dependencies<br/>ruff, mypy, ipython"]
    end
    
    subgraph "Package Output"
        WHEEL["liquid-audio wheel"]
        CONSOLE_SCRIPT["liquid-audio-demo script"]
    end
    
    PYPROJECT --> UV_BUILD
    UV_LOCK --> UV_BUILD
    CORE_DEPS --> UV_BUILD
    OPTIONAL_DEPS --> UV_BUILD
    DEV_DEPS --> UV_BUILD
    
    UV_BUILD --> WHEEL
    UV_BUILD --> CONSOLE_SCRIPT
```

The build system uses `uv_build` as the build backend [pyproject.toml:37-39](). Dependencies are locked in `uv.lock` for reproducible builds [uv.lock:1-7]().

Sources: [pyproject.toml:1-46](), [uv.lock:1-25]()

## CI/CD Pipeline

The project implements automated quality assurance through GitHub Actions, with a comprehensive check workflow that runs on every push and pull request to the `main` branch [.github/workflows/check.yml:1-14]().

### Workflow Configuration

```mermaid
graph TB
    subgraph "Trigger Events"
        PUSH["Push to main"]
        PR["Pull Request Events<br/>opened, reopened, synchronize"]
        MANUAL["workflow_dispatch"]
    end
    
    subgraph "Check Job"
        CHECKOUT["actions/checkout@v4"]
        PYTHON_SETUP["actions/setup-python@v5<br/>Python 3.12"]
        UV_SETUP["astral-sh/setup-uv@v3<br/>with cache"]
        INSTALL["uv sync --dev --frozen"]
        RUFF_CHECK["uv run ruff check"]
        RUFF_FORMAT["uv run ruff format --check"]
    end
    
    subgraph "Execution Context"
        UBUNTU["ubuntu-latest"]
        TIMEOUT["10 minute timeout"]
        CONCURRENCY["Cancel in-progress runs"]
    end
    
    PUSH --> CHECKOUT
    PR --> CHECKOUT
    MANUAL --> CHECKOUT
    
    CHECKOUT --> PYTHON_SETUP
    PYTHON_SETUP --> UV_SETUP
    UV_SETUP --> INSTALL
    INSTALL --> RUFF_CHECK
    RUFF_CHECK --> RUFF_FORMAT
    
    UBUNTU -.-> CHECKOUT
    TIMEOUT -.-> CHECKOUT
    CONCURRENCY -.-> CHECKOUT
```

### Job Execution Logic

The workflow includes intelligent conditional execution to avoid running on draft PRs unless a review is specifically requested [.github/workflows/check.yml:26-29](). It implements concurrency control to cancel in-progress runs for the same reference [.github/workflows/check.yml:20-22]().

For documentation on the GitHub Actions workflow for automated code quality checks, see [CI/CD Pipeline](#6.2).

Sources: [.github/workflows/check.yml:1-54]()

## Development Tools Configuration

### Ruff Configuration

Ruff serves as both linter and formatter with a line length of 127 to match the GitHub editor width [pyproject.toml:48-49](). The linting ruleset includes `pycodestyle` (E), `Pyflakes` (F), `isort` (I), and `flake8-bugbear` (B) among others [pyproject.toml:55-77]().

### MyPy Type Checking

MyPy provides static type checking with strict configuration, including `strict_equality` and `check_untyped_defs` [pyproject.toml:106-121]().

```mermaid
graph LR
    subgraph "MyPy Configuration"
        PACKAGES["Packages: liquid_audio"]
        EXCLUDES["Excludes: liquid_audio.model.conformer"]
        OVERRIDES["Overrides: liquid_audio.moshi.*"]
    end
    
    subgraph "Check Settings"
        STRICT["strict_equality=true"]
        EXTRA["extra_checks=true"]
        UNTYPED["check_untyped_defs=true"]
        UNUSED["warn_unused_*=true"]
    end
    
    PACKAGES --> STRICT
    EXCLUDES --> STRICT
    OVERRIDES --> STRICT
    
    STRICT --> EXTRA
    EXTRA --> UNTYPED
    UNTYPED --> UNUSED
```

### Excluded Directories

Both Ruff and MyPy exclude specific directories containing external code to prevent linting errors in third-party logic:
- `src/liquid_audio/model/conformer` [pyproject.toml:51, 112]()
- `src/liquid_audio/moshi` [pyproject.toml:52, 133-135]()

For an overview of the codebase organization and supporting files like `.gitignore`, see [Project Structure and Supporting Files](#6.3).

Sources: [pyproject.toml:48-136]()

---

# Page: Project Configuration

# Project Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This document covers the project configuration for the `liquid-audio` package, including dependencies, build settings, development tools, and package metadata defined in the project's configuration files. This includes the primary `pyproject.toml` configuration and the lockfile management.

For information about CI/CD pipeline configuration, see [CI/CD Pipeline](#6.2). For details about the overall project structure and organization, see [Project Structure and Supporting Files](#6.3).

## Project Metadata and Packaging

The `liquid-audio` project is configured as a standard Python package with metadata defined in [pyproject.toml:1-30](). The project follows modern Python packaging standards and includes comprehensive metadata for distribution.

### Package Information

| Field | Value |
|-------|-------|
| Name | `liquid-audio` |
| Version | `1.1.0` |
| Description | "Liquid Audio - Speech-to-Speech audio models" |
| License | `LicenseRef-LFM-Open-License-v1.0` |
| Python Requirement | `>=3.12` |
| Author | Liquid AI, Inc |

The project uses Python 3.12 as the minimum requirement, ensuring compatibility with the latest performance improvements and the `uv` build ecosystem.

**Project Metadata Configuration**
```mermaid
graph TB
    subgraph "Package Metadata [project]"
        NAME["name: liquid-audio"]
        VERSION["version: 1.1.0"]
        DESC["description: Speech-to-Speech audio models"]
        LICENSE["license: LicenseRef-LFM-Open-License-v1.0"]
    end
    
    subgraph "Project URLs [project.urls]"
        HOMEPAGE["Homepage: liquid.ai"]
        REPO["Repository: github.com/Liquid4All/liquid-audio"]
        ISSUES["Issues: github.com/Liquid4All/liquid-audio/issues"]
    end
    
    subgraph "Python Requirements"
        PYTHON_VER["requires-python: >=3.12"]
    end
    
    NAME --> HOMEPAGE
    VERSION --> REPO
    DESC --> ISSUES
    LICENSE --> PYTHON_VER
```

Sources: [pyproject.toml:1-27]()

## Dependencies and Requirements

The project defines core dependencies required for the LFM2-Audio model functionality, with additional optional dependencies for specific use cases.

### Core Dependencies

The core dependencies are specified in [pyproject.toml:12-21]() and include:

| Package | Version Requirement | Purpose |
|---------|-------------------|---------|
| `accelerate` | `>=1.10.1` | GPU acceleration and distributed training |
| `einops` | `>=0.8.1` | Tensor operations and reshaping |
| `librosa` | `>=0.11.0` | Audio processing and analysis |
| `sentencepiece` | `>=0.2.1` | Text tokenization |
| `torch` | `>=2.8.0` | Neural network framework |
| `torchaudio` | `>=2.8.0` | Audio processing with PyTorch |
| `torchcodec` | `>=0.9.1` | Efficient audio/video decoding |
| `transformers` | `>=4.55.4` | Transformer model implementations |

### Optional and Development Dependencies

The project defines optional dependency groups for specialized environments:

- **demo**: Includes `fastrtc[vad]>=0.0.30` for real-time communication and voice activity detection [pyproject.toml:32-35]().
- **dev**: Includes tools for code quality and interactive development [pyproject.toml:41-46]():
    - `ipython`: Interactive shell.
    - `mypy`: Static type checking.
    - `ruff`: Unified linting and formatting.

**Dependency Architecture**
```mermaid
graph TD
    subgraph "Core Dependencies [project.dependencies]"
        TORCH["torch>=2.8.0"]
        TORCHAUDIO["torchaudio>=2.8.0"] 
        TORCHCODEC["torchcodec>=0.9.1"]
        TRANSFORMERS["transformers>=4.55.4"]
        ACCELERATE["accelerate>=1.10.1"]
        LIBROSA["librosa>=0.11.0"]
        EINOPS["einops>=0.8.1"]
        SENTENCEPIECE["sentencepiece>=0.2.1"]
    end
    
    subgraph "Optional [project.optional-dependencies]"
        DEMO_GROUP["demo"]
        FASTRTC["fastrtc[vad]>=0.0.30"]
        DEMO_GROUP --> FASTRTC
    end
    
    subgraph "Development [dependency-groups.dev]" 
        DEV_GROUP["dev"]
        IPYTHON["ipython>=9.4.0"]
        MYPY["mypy>=1.17.1"] 
        RUFF["ruff>=0.12.10"]
        DEV_GROUP --> IPYTHON
        DEV_GROUP --> MYPY
        DEV_GROUP --> RUFF
    end
    
    subgraph "Package Entry Points [project.scripts]"
        SCRIPT["liquid-audio-demo"]
        MAIN_FUNC["liquid_audio.demo.chat:main"]
        SCRIPT --> MAIN_FUNC
        MAIN_FUNC -.-> DEMO_GROUP
    end
```

Sources: [pyproject.toml:12-21](), [pyproject.toml:29-35](), [pyproject.toml:41-46]()

## Build System Configuration

The project uses the `uv` ecosystem for high-performance builds and dependency resolution, as evidenced by the `uv.lock` file and `build-system` table.

### Build Backend

The project uses `uv_build` as the build backend [pyproject.toml:37-39]():
- **Backend**: `uv_build`
- **Version Requirement**: `>=0.8.13,<0.9.0`

### Package Entry Points

The project defines a console script entry point in [pyproject.toml:29-30]():
- **Script Name**: `liquid-audio-demo`
- **Entry Point**: `liquid_audio.demo.chat:main`
- **Context**: Requires the `[demo]` extra.

### Dependency Locking

The `uv.lock` file ensures reproducible environments across different Python versions (3.12 and 3.13) [uv.lock:1-7](). It tracks specific hashes and sources for all dependencies, including transitive ones like `huggingface-hub` and `safetensors` for `accelerate` [uv.lock:9-25]().

Sources: [pyproject.toml:29-30](), [pyproject.toml:37-39](), [uv.lock:1-25]()

## Development Tools Configuration

The project includes comprehensive configuration for development tools to maintain code quality and consistency.

### Ruff Configuration

Ruff is configured as the primary linting and formatting tool in [pyproject.toml:48-104]():

**Basic Settings:**
- **Line Length**: 127 characters (matching GitHub editor width).
- **Excluded Directories**: 
  - `src/liquid_audio/model/conformer`: Likely contains vendored or specialized code.
  - `src/liquid_audio/moshi`: Specialized inference modules.

**Enabled Linting Rules:**
The configuration selects a wide range of rules [pyproject.toml:55-77](), including `E` (pycodestyle), `F` (Pyflakes), `I` (isort), `PERF` (perflint), and `FURB` (refurb).

**Ignored Rules:**
- Formatting conflicts with the `ruff format` command (e.g., `W191`, `E111`) [pyproject.toml:79-95]().
- Readability preferences such as allowing the avoidance of ternary operators (`SIM108`) [pyproject.toml:96-97]().

### MyPy Configuration

Static type checking is configured in [pyproject.toml:106-136]():

**Basic Settings:**
- **MyPy Path**: `src` [pyproject.toml:107]().
- **Packages**: `liquid_audio` [pyproject.toml:108-110]().
- **Excluded Modules**: `liquid_audio.model.conformer` [pyproject.toml:111-113]().

**Strictness and Overrides:**
- Enables `strict_equality`, `extra_checks`, and `check_untyped_defs` [pyproject.toml:118-121]().
- Ignores missing imports for third-party libraries like `accelerate` and `torchaudio` [pyproject.toml:124-130]().
- Explicitly ignores all errors in the `liquid_audio.moshi.*` sub-packages [pyproject.toml:131-136]().

**Development Tools Integration**
```mermaid
graph TB
    subgraph "Code Quality Tools"
        RUFF_CONFIG["[tool.ruff]"]
        MYPY_CONFIG["[tool.mypy]"]
    end
    
    subgraph "Ruff Settings"
        LINE_LENGTH["line-length: 127"]
        RUFF_EXCLUDE["exclude: conformer, moshi"]
        LINT_RULES["select: E, F, UP, B, SIM, I, TRY, PERF, FURB, RUF"]
    end
    
    subgraph "MyPy Settings" 
        MYPY_PATH["mypy_path: src"]
        MYPY_STRICT["strict_equality: true"]
        MYPY_OVERRIDES["ignore_errors: liquid_audio.moshi.*"]
    end
    
    RUFF_CONFIG --> LINE_LENGTH
    RUFF_CONFIG --> RUFF_EXCLUDE
    RUFF_CONFIG --> LINT_RULES
    
    MYPY_CONFIG --> MYPY_PATH
    MYPY_CONFIG --> MYPY_STRICT
    MYPY_CONFIG --> MYPY_OVERRIDES
```

Sources: [pyproject.toml:48-136]()

## Configuration File Structure

The project configuration is organized into distinct sections within `pyproject.toml`:

| Section | Purpose | Lines |
|---------|---------|-------|
| `[project]` | Package metadata and core dependencies | [1-22]() |
| `[project.urls]` | Project links (Homepage, Repository, Issues) | [24-27]() |
| `[project.scripts]` | CLI entry points | [29-30]() |
| `[project.optional-dependencies]` | Optional features (e.g., `demo`) | [32-35]() |
| `[build-system]` | `uv_build` backend configuration | [37-39]() |
| `[dependency-groups]` | Development environment dependencies | [41-46]() |
| `[tool.ruff]` | Linter and formatter settings | [48-104]() |
| `[tool.mypy]` | Type checking configuration and overrides | [106-136]() |

Sources: [pyproject.toml:1-136]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/check.yml](.github/workflows/check.yml)

</details>



This document covers the automated continuous integration and continuous deployment (CI/CD) infrastructure for the liquid-audio repository. The CI/CD system ensures code quality through automated checks on every code change.

For information about project configuration and dependencies that support the CI/CD pipeline, see [Project Configuration](6.1). For details about the overall project structure, see [Project Structure and Supporting Files](6.3).

## Overview

The liquid-audio repository implements a streamlined CI/CD pipeline using GitHub Actions to maintain code quality and consistency. The pipeline focuses on automated code quality checks rather than deployment, as this is primarily a research/library codebase.

## GitHub Actions Workflow

The primary CI/CD pipeline is implemented through a single GitHub Actions workflow located at [.github/workflows/check.yml:1-54](). This workflow provides automated code quality assurance for all contributions to the repository.

### Workflow Structure

```mermaid
graph TD
    TRIGGER_PUSH["Push to main"] --> WORKFLOW["check.yml workflow"]
    TRIGGER_PR["Pull Request events"] --> WORKFLOW
    TRIGGER_MANUAL["Manual dispatch"] --> WORKFLOW
    
    WORKFLOW --> CONDITION{"Skip draft PRs?"}
    CONDITION -->|No| JOB_CHECK["check job"]
    CONDITION -->|Yes| SKIP["Skip execution"]
    
    JOB_CHECK --> CHECKOUT["actions/checkout@v4"]
    CHECKOUT --> PYTHON_SETUP["actions/setup-python@v5"]
    PYTHON_SETUP --> UV_INSTALL["astral-sh/setup-uv@v3"]
    UV_INSTALL --> DEPS_INSTALL["uv sync --dev --frozen"]
    DEPS_INSTALL --> RUFF_CHECK["uv run ruff check"]
    RUFF_CHECK --> RUFF_FORMAT["uv run ruff format --check"]
    
    RUFF_FORMAT --> SUCCESS["✓ Checks passed"]
    RUFF_CHECK --> FAILURE["✗ Checks failed"]
    RUFF_FORMAT --> FAILURE
```

Sources: [.github/workflows/check.yml:1-54]()

### Trigger Events

The workflow activates on multiple events to ensure comprehensive coverage:

| Event Type | Trigger Conditions |
|------------|-------------------|
| **Push** | Commits to `main` branch |
| **Pull Request** | `opened`, `reopened`, `synchronize`, `ready_for_review`, `review_requested` to `main` |
| **Manual** | Workflow dispatch via GitHub UI |

The workflow includes intelligent filtering to skip draft pull requests unless they have been specifically marked for review ([.github/workflows/check.yml:26-29]()).

Sources: [.github/workflows/check.yml:3-14](), [.github/workflows/check.yml:26-29]()

### Execution Environment

```mermaid
graph LR
    RUNNER["ubuntu-latest"] --> PYTHON["Python 3.12"]
    PYTHON --> UV["uv package manager"]
    UV --> DEPS["Development dependencies"]
    
    RUNNER --> TIMEOUT["10 minute timeout"]
    RUNNER --> CONCURRENCY["Cancel previous runs"]
    
    DEPS --> RUFF["ruff linter/formatter"]
```

The workflow runs on `ubuntu-latest` with a 10-minute timeout and uses concurrency control to cancel previous runs when new commits are pushed ([.github/workflows/check.yml:20-22](), [.github/workflows/check.yml:30-31]()).

Sources: [.github/workflows/check.yml:30-31](), [.github/workflows/check.yml:20-22](), [.github/workflows/check.yml:35-38]()

## Code Quality Checks

The pipeline implements two primary code quality gates using the `ruff` tool:

### Linting Check
```yaml
- name: Run ruff check
  run: uv run ruff check
```

This step runs static analysis to identify code quality issues, potential bugs, and style violations according to the project's linting configuration.

### Format Check
```yaml
- name: Run ruff format check
  run: uv run ruff format --check
```

This step verifies that all code follows the project's formatting standards without making changes (check-only mode).

Sources: [.github/workflows/check.yml:49-53]()

## Dependency Management

The pipeline uses `uv` as the modern Python package manager for fast and reliable dependency installation:

```mermaid
graph TD
    UV_SETUP["astral-sh/setup-uv@v3"] --> UV_CONFIG["enable-cache: true"]
    UV_CONFIG --> CACHE_KEY["cache-dependency-glob: uv.lock"]
    CACHE_KEY --> INSTALL["uv sync --dev --frozen"]
    
    INSTALL --> DEV_DEPS["Development dependencies"]
    INSTALL --> PROD_DEPS["Production dependencies"]
    INSTALL --> LOCK_RESPECT["Respect uv.lock versions"]
```

The `--dev --frozen` flags ensure that both development and production dependencies are installed while respecting the exact versions specified in `uv.lock` ([.github/workflows/check.yml:47]()).

Sources: [.github/workflows/check.yml:40-47]()

## Concurrency Control

The workflow implements concurrency control to optimize resource usage:

```yaml
concurrency:
  group: ${{ github.workflow }}-${{ github.ref || github.run_id }}
  cancel-in-progress: true
```

This configuration ensures that:
- Only one instance of the workflow runs per branch/PR
- Previous runs are automatically cancelled when new commits are pushed
- Resource waste is minimized by avoiding redundant checks

Sources: [.github/workflows/check.yml:20-22]()

## Permissions Model

The workflow operates with minimal required permissions for security:

| Permission | Level | Purpose |
|------------|-------|---------|
| `contents` | `read` | Access repository code for checkout |
| `pull-requests` | `read` | Read PR metadata for conditional execution |

This follows the principle of least privilege, granting only the permissions necessary for the workflow to function ([.github/workflows/check.yml:16-18]()).

Sources: [.github/workflows/check.yml:16-18]()

## Integration Points

The CI/CD pipeline integrates with several other project components:

- **Project Configuration**: Relies on `pyproject.toml` for `ruff` configuration and dependency specifications
- **Package Management**: Uses `uv.lock` for reproducible builds and dependency resolution  
- **Code Quality Tools**: Leverages `ruff` for both linting and formatting enforcement

The pipeline serves as a gatekeeper, preventing code that doesn't meet quality standards from being merged into the main branch, thereby maintaining the overall health and consistency of the liquid-audio codebase.

Sources: [.github/workflows/check.yml:1-54]()

---

# Page: Project Structure and Supporting Files

# Project Structure and Supporting Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [src/liquid_audio/moshi/py.typed](src/liquid_audio/moshi/py.typed)
- [src/liquid_audio/py.typed](src/liquid_audio/py.typed)

</details>



This page documents the organization of the liquid-audio codebase, including the package structure, module hierarchy, and supporting development files. It provides developers with an understanding of how the codebase is organized and where to find specific components within the project.

For information about project configuration and dependencies, see [Project Configuration](). For details about the CI/CD infrastructure, see [CI/CD Pipeline]().

## Package Structure Overview

The liquid-audio project follows a standard Python package structure with source code organized under the `src/` directory. The main package `liquid_audio` contains subpackages that correspond to the major system components.

```mermaid
graph TD
    ROOT["liquid-audio/"]
    SRC["src/"]
    MAIN["liquid_audio/"]
    
    ROOT --> SRC
    SRC --> MAIN
    
    MODEL["model/"]
    CONFORMER["conformer/"]
    MOSHI["moshi/"]
    DEMO["demo/"]
    
    MAIN --> MODEL
    MAIN --> CONFORMER
    MAIN --> MOSHI
    MAIN --> DEMO
    
    MODEL_FILES["LFM2AudioModel<br/>LFM2AudioProcessor<br/>ChatState"]
    MODEL --> MODEL_FILES
    
    CONF_FILES["ConformerEncoder<br/>Audio Processing<br/>Attention Layers"]
    CONFORMER --> CONF_FILES
    
    MOSHI_FILES["Client Architecture<br/>Conditioning Framework<br/>Inference System"]
    MOSHI --> MOSHI_FILES
    
    DEMO_FILES["Gradio Interface<br/>WebRTC Components<br/>Audio Assets"]
    DEMO --> DEMO_FILES
```

**Package Structure Hierarchy**

The codebase is organized into logical components that mirror the system architecture:

| Package | Purpose | Key Components |
|---------|---------|----------------|
| `liquid_audio.model` | Core LFM2 audio model and processing | `LFM2AudioModel`, `LFM2AudioProcessor`, `ChatState` |
| `liquid_audio.conformer` | Conformer audio processing pipeline | `ConformerEncoder`, attention mechanisms, subsampling |
| `liquid_audio.moshi` | Moshi inference system and conditioning | Client architecture, conditioning framework |
| `liquid_audio.demo` | Demo applications and interfaces | Gradio web interface, WebRTC audio handling |

Sources: [src/liquid_audio/py.typed:1-1]()

## Core Package Organization

The main `liquid_audio` package serves as the entry point and contains the core model implementations. Each subpackage is designed to be relatively self-contained while providing clear interfaces for inter-component communication. The presence of `py.typed` files indicates that the package supports type checking (PEP 561).

```mermaid
graph LR
    subgraph "Core Package Structure"
        TYPED_MAIN["py.typed"]
        MODEL_PKG["model/"]
        CONF_PKG["conformer/"]
        MOSHI_PKG["moshi/"]
        DEMO_PKG["demo/"]
    end
    
    subgraph "Model Package"
        LFM2_MODEL["LFM2AudioModel"]
        LFM2_PROC["LFM2AudioProcessor"] 
        CHAT_STATE["ChatState"]
    end
    
    subgraph "Moshi Package"
        TYPED_MOSHI["moshi/py.typed"]
        MOSHI_INF["Moshi Inference"]
    end
    
    MODEL_PKG --> LFM2_MODEL
    MODEL_PKG --> LFM2_PROC
    MODEL_PKG --> CHAT_STATE
    
    MOSHI_PKG --> TYPED_MOSHI
    MOSHI_PKG --> MOSHI_INF
```

**Type Safety and Imports**

The package follows Python best practices for library distribution. The `py.typed` files in the root and subpackages ensure that static analysis tools like `mypy` can utilize the type hints provided in the source code.

Sources: [src/liquid_audio/py.typed:1-1](), [src/liquid_audio/moshi/py.typed:1-1]()

## Supporting Development Files

The project includes several supporting files that facilitate development, version control, and project maintenance. These files follow industry standards and best practices for Python projects.

### Version Control Configuration

The `.gitignore` file defines patterns for files and directories that should be excluded from version control:

```mermaid
graph TD
    GITIGNORE[".gitignore"]
    
    PYTHON["Python Generated Files"]
    VENV["Virtual Environments"] 
    MACOS["MacOS System Files"]
    BUILD["Build Artifacts"]
    
    GITIGNORE --> PYTHON
    GITIGNORE --> VENV
    GITIGNORE --> MACOS
    GITIGNORE --> BUILD
    
    PYTHON --> PYCACHE["__pycache__/"]
    PYTHON --> PYCOMPILED["*.py[oc]"]
    PYTHON --> EGGINFO["*.egg-info"]
    
    BUILD --> BUILD_DIR["build/"]
    BUILD --> DIST_DIR["dist/"]
    BUILD --> WHEELS["wheels/"]
    
    VENV --> VENV_DIR[".venv"]
    MACOS --> DS_STORE[".DS_Store"]
```

**Gitignore Categories**

| Category | Files/Patterns | Purpose |
|----------|----------------|---------|
| Python Generated | `__pycache__/`, `*.py[oc]`, `*.egg-info` | Compiled Python bytecode and package metadata |
| Build Artifacts | `build/`, `dist/`, `wheels/` | Distribution and build output directories |
| Virtual Environments | `.venv` | Local Python virtual environment |
| System Files | `.DS_Store` | MacOS system-generated files |

Sources: [.gitignore:1-14]()

### Licensing

The project is distributed under the **LFM Open License v1.0**. This license includes specific definitions for "Commercial Use", "Threshold" (set at $10,000,000 annual revenue), and "Qualified Non-Profit Organization". It grants a perpetual, worldwide, non-exclusive, royalty-free copyright and patent license subject to the Commercial Use limitations.

Sources: [LICENSE:6-34]()

### Development File Organization

The project maintains a clean separation between source code, configuration, and development artifacts:

```mermaid
graph TB
    PROJECT_ROOT["Project Root"]
    
    SRC_CODE["Source Code"]
    CONFIG["Configuration"]
    DEV_FILES["Development Files"]
    LICENSE_FILE["LICENSE"]
    
    PROJECT_ROOT --> SRC_CODE
    PROJECT_ROOT --> CONFIG
    PROJECT_ROOT --> DEV_FILES
    PROJECT_ROOT --> LICENSE_FILE
    
    SRC_LIQUID["src/liquid_audio/"]
    SRC_CODE --> SRC_LIQUID
    
    PYPROJECT["pyproject.toml"]
    CONFIG --> PYPROJECT
    
    GITIGNORE_FILE[".gitignore"]
    GITHUB_DIR[".github/"]
    
    DEV_FILES --> GITIGNORE_FILE
    DEV_FILES --> GITHUB_DIR
```

**File System Layout**

The project follows a standard Python package layout with clear separation of concerns:

- **Source Code**: Located in `src/liquid_audio/` following the src-layout pattern.
- **Type Information**: `py.typed` files are present in `src/liquid_audio/` and `src/liquid_audio/moshi/` to signal type hint availability.
- **Licensing**: The `LICENSE` file at the root contains the LFM Open License v1.0 terms.
- **Configuration**: Project configuration in `pyproject.toml` and other config files.
- **Development**: Git configuration (`.gitignore`) and CI/CD workflows.
- **Artifacts**: Build outputs (`build/`, `dist/`) and cache files (`__pycache__`) are explicitly ignored by version control.

Sources: [.gitignore:1-14](), [LICENSE:1-35](), [src/liquid_audio/py.typed:1-1](), [src/liquid_audio/moshi/py.typed:1-1]()

---

# Page: Advanced Components

# Advanced Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/liquid_audio/detokenizer.py](src/liquid_audio/detokenizer.py)
- [src/liquid_audio/model/mlp.py](src/liquid_audio/model/mlp.py)
- [src/liquid_audio/model/transformer.py](src/liquid_audio/model/transformer.py)

</details>



This document covers the low-level neural network building blocks that form the foundation of the LFM2-Audio system. These components include the audio detokenizer, MLP layers, transformer blocks, and custom signal processing implementations like ISTFT.

For information about how these components are assembled into complete audio processing pipelines, see [Core LFM2 Audio Architecture](#2) and [Conformer Audio Processing Pipeline](#3).

## Audio Detokenizer

The `LFM2AudioDetokenizer` is responsible for converting discrete audio tokens back into raw waveforms. It utilizes a combination of specialized embeddings, a transformer backbone, and a custom Inverse Short-Time Fourier Transform (ISTFT) implementation.

For details, see [Audio Detokenizer](#7.1).

### Waveform Reconstruction Pipeline

```mermaid
graph TD
    subgraph "Detokenization Flow"
        INPUT["Audio Tokens<br/>(Discrete Codes)"]
        FUSED_EMB["FusedEmbedding<br/>(Codebook Merging)"]
        INTERPOLATE["Nearest Interpolation<br/>(6x Upsampling)"]
        LFM_BACKBONE["Lfm2Model<br/>(Transformer Backbone)"]
        LINEAR_HEAD["Linear Projection<br/>(Log-Mag & Angle)"]
        POLAR_CONV["torch.polar<br/>(Complex Spectrogram)"]
        CUSTOM_ISTFT["ISTFT<br/>(Custom Overlap-Add)"]
        WAVEFORM["Output Waveform"]

        INPUT --> FUSED_EMB
        FUSED_EMB --> INTERPOLATE
        INTERPOLATE --> LFM_BACKBONE
        LFM_BACKBONE --> LINEAR_HEAD
        LINEAR_HEAD --> POLAR_CONV
        POLAR_CONV --> CUSTOM_ISTFT
        CUSTOM_ISTFT --> WAVEFORM
    end

    subgraph "Code Entities"
        FUSED_EMB_CLASS["FusedEmbedding<br/>detokenizer.py:6"]
        ISTFT_CLASS["ISTFT<br/>detokenizer.py:27"]
        DETOK_CLASS["LFM2AudioDetokenizer<br/>detokenizer.py:110"]
    end
```

**Sources:** [src/liquid_audio/detokenizer.py:110-136](), [src/liquid_audio/detokenizer.py:6-24](), [src/liquid_audio/detokenizer.py:27-107]()

## Transformer and MLP Building Blocks

The system relies on a set of standardized transformer primitives and MLP structures defined in the `model` subdirectory. These components implement modern architectural features such as RMSNorm, SwiGLU, and Rotary Positional Embeddings (RoPE).

For details, see [Transformer and MLP Building Blocks](#7.2).

### Core Abstractions

The `SequenceModel` abstract base class defines the interface for all sequence processing components, establishing conventions for input/output shapes `[N, T, dim]` and KV-caching behavior.

```mermaid
graph TD
    subgraph "SequenceModel Hierarchy"
        SEQ_MODEL["SequenceModel<br/>(transformer.py:16)"]
        RMS_NORM["RMSNorm<br/>(transformer.py:65)"]
        GLU_LAYER["GLU<br/>(transformer.py:84)"]
        MHA_LAYER["MHA<br/>(transformer.py:229)"]
        STANDARD_BLOCK["StandardBlock<br/>(transformer.py:344)"]
        RAW_BACKBONE["RawLMBackbone<br/>(transformer.py:510)"]
        
        SEQ_MODEL -.-> RMS_NORM
        SEQ_MODEL -.-> GLU_LAYER
        SEQ_MODEL -.-> MHA_LAYER
        SEQ_MODEL -.-> STANDARD_BLOCK
        SEQ_MODEL -.-> RAW_BACKBONE
    end
    
    subgraph "Utility Blocks"
        MLP_CLASS["MLP<br/>(mlp.py:5)"]
        KV_CACHE["LayerKVCache<br/>(transformer.py:38)"]
    end
```

### Component Overview

| Component | Key Features | Code Reference |
|-----------|--------------|----------------|
| `RMSNorm` | Root Mean Square normalization without centering | [src/liquid_audio/model/transformer.py:65-82]() |
| `GLU` | Supports SwiGLU and standard GELU gated units | [src/liquid_audio/model/transformer.py:84-138]() |
| `MHA` | Multi-head attention with MQA/GQA and RoPE support | [src/liquid_audio/model/transformer.py:229-342]() |
| `MLP` | Configurable multi-layer perceptron with LayerNorm | [src/liquid_audio/model/mlp.py:5-41]() |
| `StandardBlock` | Pre-norm residual block combining attention and FFN | [src/liquid_audio/model/transformer.py:344-391]() |

**Sources:** [src/liquid_audio/model/transformer.py:16-36](), [src/liquid_audio/model/transformer.py:38-63](), [src/liquid_audio/model/mlp.py:5-41]()

## Normalization and Attention

The `BoundedAttention` class implements the core scaled dot-product attention logic, while `RMSNorm` provides the stabilization required for deep transformer training.

### BoundedAttention Head Styles
The attention mechanism supports three primary configurations:
1.  **MHA (Multi-Head Attention):** Standard configuration where Q, K, and V all have the same number of heads.
2.  **GQA (Grouped-Query Attention):** Queries are grouped, sharing a smaller number of Key/Value heads.
3.  **MQA (Multi-Query Attention):** All queries share a single Key/Value head.

**Sources:** [src/liquid_audio/model/transformer.py:140-227](), [src/liquid_audio/model/transformer.py:65-82]()

## Signal Processing Utilities

The `ISTFT` class in `detokenizer.py` provides a custom implementation of the Inverse Short-Time Fourier Transform. It is specifically designed to handle "same" padding, which is common in neural vocoding but not natively supported by `torch.istft` when using windowing due to NOLA (Nonzero Overlap Add) constraints.

**Sources:** [src/liquid_audio/detokenizer.py:27-107]()

---

# Page: Audio Detokenizer

# Audio Detokenizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/liquid_audio/detokenizer.py](src/liquid_audio/detokenizer.py)

</details>



The Audio Detokenizer is a specialized neural component responsible for reconstructing high-fidelity audio waveforms from discrete audio tokens. It serves as the final stage in the LFM2 audio generation pipeline, bridging the gap between the symbolic representation (tokens) and the continuous time-domain signal.

## Overview

The `LFM2AudioDetokenizer` uses a multi-stage process to convert discrete codes into audio. It first maps codes to a continuous embedding space, upsamples the representation to match the target audio frame rate, refines these features using a Liquid Foundation Model (LFM) backbone, and finally performs an Inverse Short-Time Fourier Transform (ISTFT) to produce the raw waveform [src/liquid_audio/detokenizer.py:110-137]().

### Natural Language to Code Entity Mapping

The following diagram illustrates how conceptual stages of audio reconstruction map to specific classes and functions within the `liquid_audio` package.

**Diagram: Reconstruction Pipeline Mapping**
```mermaid
graph TD
    subgraph "Discrete Space"
        A["Audio Tokens (Codes)"]
    end

    subgraph "Continuous Feature Space"
        B["FusedEmbedding"]:::code
        C["Linear Interpolation"]
        D["Lfm2Model (Backbone)"]:::code
    end

    subgraph "Spectral Space"
        E["Linear Projection"]
        F["Polar Coordinate Conversion"]
    end

    subgraph "Waveform Space"
        G["ISTFT"]:::code
        H["Raw Audio Waveform"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H

    classDef code font-family:monospace, font-weight:bold;
```
Sources: [src/liquid_audio/detokenizer.py:6-24](), [src/liquid_audio/detokenizer.py:27-107](), [src/liquid_audio/detokenizer.py:110-137]()

---

## FusedEmbedding

The `FusedEmbedding` class is responsible for converting multi-codebook discrete tokens into a single unified embedding vector. In the LFM2 architecture, audio is typically represented by multiple parallel codebooks (e.g., 8 codebooks) [src/liquid_audio/detokenizer.py:12]().

### Implementation Details
- **Offset Calculation**: To use a single `nn.Embedding` layer for multiple codebooks, the class applies an offset to each codebook's indices based on the `vocab_size` [src/liquid_audio/detokenizer.py:22-23]().
- **Aggregation**: After looking up the embeddings for all codebooks, the results are averaged across the codebook dimension to produce the final embedding of shape `(Batch, Length, Dimension)` [src/liquid_audio/detokenizer.py:24]().

Sources: [src/liquid_audio/detokenizer.py:6-24]()

---

## LFM2AudioDetokenizer Architecture

The `LFM2AudioDetokenizer` encapsulates the logic for the entire neural vocoding process.

### Data Flow and Transformation
1. **Embedding**: Input tokens are passed through `FusedEmbedding` [src/liquid_audio/detokenizer.py:121]().
2. **Upsampling**: The sequence length is increased by a factor of 6 using `nearest-exact` interpolation to match the required temporal resolution for the spectral frames [src/liquid_audio/detokenizer.py:122-123]().
3. **LFM Refinement**: The upsampled embeddings are processed by an `Lfm2Model`. This stage uses a sliding window attention mask defined by `backbone_config.sliding_window` [src/liquid_audio/detokenizer.py:118-130]().
4. **Spectral Projection**: A linear layer projects the refined features to 1282 dimensions, which are then split into log-magnitude and phase angle components [src/liquid_audio/detokenizer.py:115-133]().
5. **Complex Reconstruction**: The log-magnitude is exponentiated, and `torch.polar` is used to combine it with the angle into a complex-valued spectrogram [src/liquid_audio/detokenizer.py:134]().
6. **Waveform Synthesis**: The complex spectrogram is passed to the custom `ISTFT` module [src/liquid_audio/detokenizer.py:136]().

**Diagram: Detokenizer Data Flow**
```mermaid
graph LR
    Input["x (Tokens)"] --> FE["FusedEmbedding.forward()"]
    FE --> Interp["nn.functional.interpolate"]
    Interp --> Mask["Sliding Window Mask"]
    Mask --> LFM["Lfm2Model.forward()"]
    LFM --> Lin["nn.Linear (Projection)"]
    Lin --> Chunk["torch.chunk (Log-Abs, Angle)"]
    Chunk --> Polar["torch.polar"]
    Polar --> ISTFT["ISTFT.forward()"]
    ISTFT --> Output["Waveform"]
```
Sources: [src/liquid_audio/detokenizer.py:110-137]()

---

## Custom ISTFT Implementation

The `ISTFT` class provides a custom implementation of the Inverse Short-Time Fourier Transform. It is designed to overcome limitations in the standard `torch.istft`, specifically regarding "same" padding and windowing constraints (NOLA check) during neural vocoding [src/liquid_audio/detokenizer.py:27-35]().

### Key Features
- **Padding Modes**: Supports both `center` (falling back to native PyTorch) and `same` (analogous to CNN padding) [src/liquid_audio/detokenizer.py:45-47]().
- **Overlap and Add (OLA)**: Uses `torch.nn.functional.fold` to handle the sliding window reconstruction of the signal from frames [src/liquid_audio/detokenizer.py:87-92]().
- **Normalization**: Calculates a window envelope using the squared window function and normalizes the reconstructed signal to ensure amplitude consistency [src/liquid_audio/detokenizer.py:95-105]().

### Configuration Parameters
| Parameter | Description | Default/Value |
| :--- | :--- | :--- |
| `n_fft` | Size of Fourier transform | 1280 |
| `hop_length` | Distance between neighboring frames | 320 |
| `win_length` | Size of window frame | 1280 |
| `padding` | Type of padding | "same" |

Sources: [src/liquid_audio/detokenizer.py:27-107](), [src/liquid_audio/detokenizer.py:117]()

---

# Page: Transformer and MLP Building Blocks

# Transformer and MLP Building Blocks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/liquid_audio/model/mlp.py](src/liquid_audio/model/mlp.py)
- [src/liquid_audio/model/transformer.py](src/liquid_audio/model/transformer.py)

</details>



This page documents the core architectural primitives used to construct the LFM2-Audio model. These components include normalization layers, gated feed-forward networks, attention mechanisms, and the high-level transformer blocks that compose the language model backbone.

## Overview of Sequence Models

All transformer-related modules in the codebase inherit from the `SequenceModel` abstract base class [src/liquid_audio/model/transformer.py:16-22](). This base class enforces a standard interface for handling sequences with input shapes of `[Batch, Time, Dimension]` and provides methods for both standard and cached forward passes [src/liquid_audio/model/transformer.py:31-35]().

### Cache Management
To support efficient autoregressive generation, the system utilizes `LayerKVCache` [src/liquid_audio/model/transformer.py:38-42](). This class manages the concatenation of new key and value tensors with previous history during inference [src/liquid_audio/model/transformer.py:48-56]().

## Core Primitives

### RMSNorm
The `RMSNorm` (Root Mean Square Layer Normalization) class implements a scaling-only normalization that is computationally more efficient than standard LayerNorm [src/liquid_audio/model/transformer.py:65-70]().
- **Implementation**: It calculates the reciprocal square root of the mean of squared inputs [src/liquid_audio/model/transformer.py:71-72]().
- **Weights**: It maintains a learnable `weight` parameter of size `dim` [src/liquid_audio/model/transformer.py:69-69]().

### GLU (Gated Linear Unit)
The `GLU` module provides the feed-forward network (FFN) capability for the transformer blocks [src/liquid_audio/model/transformer.py:84-95]().
- **SwiGLU Support**: If `use_swiglu` is enabled, it uses the SiLU (Swish) activation function and an additional linear projection `w3` [src/liquid_audio/model/transformer.py:103-121]().
- **Dimension Scaling**: The hidden dimension `ff_dim` is typically 4x the input dimension, adjusted for SwiGLU requirements and rounded to a multiple of 256 for hardware efficiency [src/liquid_audio/model/transformer.py:101-108]().

### MLP Adapter
The `MLP` class in `mlp.py` is a general-purpose multi-layer perceptron used for feature projection and adaptation [src/liquid_audio/model/mlp.py:5-14]().
- **Structure**: It builds a sequence of `Linear` layers interleaved with `GELU` activations and optional `Dropout` [src/liquid_audio/model/mlp.py:23-35]().
- **Normalization**: Can optionally prepend a `LayerNorm` to the input [src/liquid_audio/model/mlp.py:20-21]().

## Attention Mechanisms

### BoundedAttention
The `BoundedAttention` class is the primary implementation of Multi-Head Attention (MHA), supporting multiple variants [src/liquid_audio/model/transformer.py:140-149]():
- **MHA**: Standard Multi-Head Attention.
- **GQA**: Grouped Query Attention for reduced memory bandwidth.
- **MQA**: Multi-Query Attention (single K/V head).

It supports advanced features like `qk_layernorm` (applying RMSNorm to Q and K before dot product) [src/liquid_audio/model/transformer.py:166-169]() and Rotary Positional Embeddings (RoPE) via `apply_rotary_emb` [src/liquid_audio/model/transformer.py:198-199]().

### Multi-Head Attention (MHA)
The `MHA` class wraps `BoundedAttention` and handles the linear projections for Query, Key, and Value, as well as the final output projection [src/liquid_audio/model/transformer.py:246-271]().

**Data Flow: MHA to BoundedAttention**
The following diagram illustrates how the `MHA` class prepares tensors for the `BoundedAttention` core.

```mermaid
graph TD
    subgraph "MHA Class [src/liquid_audio/model/transformer.py]"
        Input["Input (x)"] --> WQ["wq (Linear)"]
        Input --> WK["wk (Linear)"]
        Input --> WV["wv (Linear)"]
    end

    subgraph "BoundedAttention Class [src/liquid_audio/model/transformer.py]"
        WQ --> QNorm["q_layernorm (RMSNorm)"]
        WK --> KNorm["k_layernorm (RMSNorm)"]
        QNorm --> RoPE["apply_rotary_emb"]
        KNorm --> RoPE
        RoPE --> SDPA["scaled_dot_product_attention"]
        WV --> SDPA
    end

    SDPA --> WO["wo (Linear)"]
    WO --> Output["Output"]
```
**Sources:** [src/liquid_audio/model/transformer.py:171-209](), [src/liquid_audio/model/transformer.py:291-309]()

## Transformer Blocks and Backbone

### StandardBlock
The `StandardBlock` implements a standard transformer layer consisting of an attention mechanism followed by a feed-forward network (GLU), with residual connections around both [src/liquid_audio/model/transformer.py:333-350]().
- **Pre-Normalization**: Uses `RMSNorm` before the attention and FFN components [src/liquid_audio/model/transformer.py:365-368]().

### RawLMBackbone
The `RawLMBackbone` is the container for the entire stack of transformer blocks [src/liquid_audio/model/transformer.py:381-395]().
- **Initialization**: It creates a `ModuleList` of `StandardBlock` instances based on the `n_layers` configuration [src/liquid_audio/model/transformer.py:408-418]().
- **Output**: Applies a final `RMSNorm` after all blocks have been processed [src/liquid_audio/model/transformer.py:431-432]().

**Entity Mapping: Transformer Hierarchy**
This diagram maps the logical transformer components to their specific code implementations.

```mermaid
graph TD
    subgraph "LFM2 Backbone Architecture"
        Backbone["RawLMBackbone [src/liquid_audio/model/transformer.py]"] -- "contains N x" --> Block["StandardBlock [src/liquid_audio/model/transformer.py]"]
        
        Block -- "Residual Branch 1" --> Attn["MHA [src/liquid_audio/model/transformer.py]"]
        Block -- "Residual Branch 2" --> FeedForward["GLU [src/liquid_audio/model/transformer.py]"]
        
        Attn -- "Core Logic" --> Bounded["BoundedAttention [src/liquid_audio/model/transformer.py]"]
        Attn -- "Normalization" --> Norm1["RMSNorm [src/liquid_audio/model/transformer.py]"]
        FeedForward -- "Normalization" --> Norm2["RMSNorm [src/liquid_audio/model/transformer.py]"]
    end

    subgraph "MLP Utilities"
        Adapter["MLP [src/liquid_audio/model/mlp.py]"]
    end
```
**Sources:** [src/liquid_audio/model/transformer.py:333-432](), [src/liquid_audio/model/mlp.py:5-37]()

## Technical Summary Table

| Component | Class Name | Purpose | Key Parameters |
| :--- | :--- | :--- | :--- |
| **Normalization** | `RMSNorm` | Stable gradient flow | `dim`, `eps` |
| **Feed Forward** | `GLU` | Feature transformation | `use_swiglu`, `ffn_dim_multiplier` |
| **Attention** | `MHA` | Temporal dependency modeling | `num_heads`, `head_style` (MHA/GQA/MQA) |
| **Layer Block** | `StandardBlock` | Transformer layer unit | `attention`, `feed_forward` |
| **Model Stack** | `RawLMBackbone`| Sequence representation | `n_layers`, `dim` |
| **Adapter** | `MLP` | Dimension projection | `hidden_dim`, `use_layer_norm` |

**Sources:** [src/liquid_audio/model/transformer.py:65-432](), [src/liquid_audio/model/mlp.py:5-40]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/liquid_audio/detokenizer.py](src/liquid_audio/detokenizer.py)
- [src/liquid_audio/model/conformer/encoder.py](src/liquid_audio/model/conformer/encoder.py)
- [src/liquid_audio/model/conformer/processor.py](src/liquid_audio/model/conformer/processor.py)
- [src/liquid_audio/model/lfm2_audio.py](src/liquid_audio/model/lfm2_audio.py)
- [src/liquid_audio/moshi/models/compression.py](src/liquid_audio/moshi/models/compression.py)
- [src/liquid_audio/processor.py](src/liquid_audio/processor.py)
- [src/liquid_audio/utils.py](src/liquid_audio/utils.py)

</details>



This page provides definitions for codebase-specific terms, domain concepts, and architectural components within the `liquid-audio` repository. It serves as a reference for onboarding engineers to understand the jargon and implementation details of the LFM2-Audio system.

## Domain Concepts & Jargon

### Interleaved vs. Sequential Generation
The model supports two primary modes of operation to balance latency and task flexibility [README.md:5-5]().

*   **Interleaved Generation**: A mode where the model outputs text and audio tokens in a fixed interleaved pattern. This minimizes the Time To First Audio (TTFA) and is optimized for real-time speech-to-speech interactions [README.md:5-5](), [README.md:19-19]().
*   **Sequential Generation**: A mode where the model generates one modality completely before switching to another (e.g., Speech-to-Text/ASR or Text-to-Speech/TTS). Modality switches are triggered by special tokens like `<|audio_start|>` [README.md:5-5](), [src/liquid_audio/model/lfm2_audio.py:199-200]().

### Audio Tokens (Codes)
Audio is represented as discrete tokens derived from the **Mimi** neural audio codec. In this codebase, a single "audio frame" typically consists of 8 entries, corresponding to 8 Mimi codebooks [README.md:19-19](). These values range from `[0, 2047]` [src/liquid_audio/processor.py:170-171]().

### Codebook Offsets
To represent multiple codebooks in a single embedding space, an offset is applied to the audio tokens based on their codebook index. This allows the model to distinguish between the same token value across different codebooks [src/liquid_audio/model/lfm2_audio.py:88-89]().

### Modality Flag
An enumeration (`LFMModality`) used to track whether the current context or generated token belongs to `TEXT`, `AUDIO_IN`, or `AUDIO_OUT` [src/liquid_audio/utils.py:9-12]().

---

## Core Components

### LFM2AudioModel
The top-level neural network class that integrates the LFM2 backbone with audio-specific components [src/liquid_audio/model/lfm2_audio.py:57-60]().

| Component | Class / Implementation | Role |
| :--- | :--- | :--- |
| **Backbone** | `Lfm2Model` | The core language model transformer [src/liquid_audio/model/lfm2_audio.py:70-70](). |
| **Audio Encoder** | `ConformerEncoder` | Processes log-mel features into latent representations [src/liquid_audio/model/lfm2_audio.py:73-73](). |
| **Depthformer** | `RawLMBackbone` | A secondary transformer stack used to model the hierarchy of audio codebooks [src/liquid_audio/model/lfm2_audio.py:108-108](). |
| **Audio Adapter** | `MLP` | Projects Conformer features to the LFM2 hidden dimension [src/liquid_audio/model/lfm2_audio.py:74-74](). |

### Depthformer
A specific transformer architecture used within `LFM2AudioModel` to process the "depth" dimension of audio tokens (i.e., the 8 codebooks). It uses `StandardBlock` and `MHA` (Multi-Head Attention) modules [src/liquid_audio/model/lfm2_audio.py:104-108]().

### LFM2AudioProcessor
A high-level utility class that manages both text tokenization and audio featurization. It wraps the `AutoTokenizer` for text and `AudioToMelSpectrogramPreprocessor` for audio [src/liquid_audio/processor.py:34-46]().

### Detokenizer
The `LFM2AudioDetokenizer` is responsible for converting discrete audio codes back into a 24kHz waveform [src/liquid_audio/processor.py:166-173](). It uses a `FusedEmbedding` to combine codebooks and an `ISTFT` (Inverse Short-Time Fourier Transform) for final reconstruction [src/liquid_audio/detokenizer.py:110-117]().

---

## Architectural Diagrams

### From Natural Language to Code Entities: Processing Pipeline
The following diagram bridges the conceptual "Audio Processing" task to the specific classes and methods in the codebase.

Title: Audio Processing Pipeline (Concept to Code)
```mermaid
graph TD
    subgraph "Natural Language / User Space"
        A["Raw Waveform (.wav)"]
        B["Text String"]
    end

    subgraph "Processor Space (src/liquid_audio/processor.py)"
        C["LFM2AudioProcessor.audio"] --> D["AudioToMelSpectrogramPreprocessor"]
        E["LFM2AudioProcessor.text"] --> F["AutoTokenizer"]
    end

    subgraph "Model Space (src/liquid_audio/model/)"
        D -- "Log-Mel Features" --> G["ConformerEncoder"]
        G -- "Features" --> H["MLP (audio_adapter)"]
        H --> I["Lfm2Model (Backbone)"]
        F -- "Tokens" --> I
    end

    subgraph "Output Space"
        I -- "Audio Tokens" --> J["LFM2AudioDetokenizer"]
        J -- "ISTFT" --> K["24kHz Waveform"]
    end

    A --> C
    B --> E
```
**Sources:** [src/liquid_audio/processor.py:34-54](), [src/liquid_audio/model/lfm2_audio.py:70-80](), [src/liquid_audio/detokenizer.py:110-120]()

### Code Entity Space: LFM2AudioModel Internal Data Flow
This diagram details how data moves between specific class instances inside the model during a forward pass.

Title: LFM2AudioModel Internal Data Flow
```mermaid
graph LR
    subgraph "Input Modules"
        TI["text_tokens"]
        AI["audio_in (mel)"]
    end

    subgraph "LFM2AudioModel (src/liquid_audio/model/lfm2_audio.py)"
        CONF["ConformerEncoder"]
        ADPT["MLP (audio_adapter)"]
        EMB["SharedEmbedding (audio_embedding)"]
        LFM["Lfm2Model"]
        DEPTH["RawLMBackbone (depthformer)"]
    end

    AI --> CONF
    CONF --> ADPT
    ADPT --> LFM
    TI --> LFM
    
    LFM -- "last_hidden_state" --> DEPTH
    DEPTH -- "logits" --> OUT["Audio/Text Tokens"]
```
**Sources:** [src/liquid_audio/model/lfm2_audio.py:70-110](), [src/liquid_audio/model/lfm2_audio.py:191-212]()

---

## Technical Terms Reference Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Mimi** | The underlying neural codec used for audio tokenization/detokenization. | [src/liquid_audio/moshi/models/compression.py:105-105]() |
| **ISTFT** | Inverse Short-Time Fourier Transform; used to reconstruct audio from a complex spectrogram. | [src/liquid_audio/detokenizer.py:27-27]() |
| **FusedEmbedding** | A module that combines multiple codebook indices into a single embedding vector by averaging. | [src/liquid_audio/detokenizer.py:6-24]() |
| **ChatState** | A helper class for managing conversational context, multi-turn history, and modality flags. | [src/liquid_audio/processor.py:184-190]() |
| **Log-Mel** | The feature representation of audio (spectrogram) used as input to the Conformer encoder. | [src/liquid_audio/model/conformer/processor.py:75-75]() |
| **Causal Conv** | Convolutions that only look at past data, used for streaming-compatible processing. | [src/liquid_audio/model/conformer/modules.py:26-26]() |

**Sources:** [src/liquid_audio/detokenizer.py:6-43](), [src/liquid_audio/processor.py:184-190](), [src/liquid_audio/model/lfm2_audio.py:57-120]()