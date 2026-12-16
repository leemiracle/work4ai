# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/Qwen3_TTS.pdf](assets/Qwen3_TTS.pdf)
- [finetuning/prepare_data.py](finetuning/prepare_data.py)
- [pyproject.toml](pyproject.toml)

</details>



This page provides a high-level introduction to Qwen3-TTS, covering its purpose, capabilities, model variants, supported languages, and primary code components. For installation instructions and basic usage, see [Getting Started](). For detailed architecture information, see [Core Architecture]().

## Introduction

Qwen3-TTS is a multi-model text-to-speech system developed by Qwen that provides three specialized speech generation capabilities:

1.  **Voice Cloning** - Clone any voice from a short reference audio (3+ seconds) using the Base model.
2.  **Custom Voice Generation** - Generate speech using 9 premium pre-trained speakers with instruction-based control.
3.  **Voice Design** - Create novel voices from natural language descriptions (e.g., "a young girl with a soft voice").

The system is built on a unified architecture featuring the `Qwen3TTSModel` language model (0.6B/1.7B parameters) and the `Qwen3TTSTokenizer` for audio encoding/decoding. All models support streaming generation with latencies as low as 97ms and cover 10 major languages.

**Sources:** [README.md:1-56](), [README.md:73-80]()

## Key Features

Qwen3-TTS distinguishes itself through four primary technical capabilities:

| Feature | Description | Implementation |
| :--- | :--- | :--- |
| **Speech Tokenization** | Qwen3-TTS-Tokenizer-12Hz with 16 codebooks, 2048 vocabulary per codebook | `Qwen3TTSTokenizer` class |
| **Multi-Codebook LM** | Discrete language model architecture avoiding DiT cascading errors | `Qwen3TTSModel` with `Talker` module |
| **Dual-Track Streaming** | Hybrid streaming architecture enabling 97ms end-to-end latency | Streaming support in `generate_*` methods |
| **Natural Language Control** | Instruction-based voice attribute control (emotion, tone, prosody) | `instruct` parameter in generation APIs |

The system operates entirely end-to-end without traditional vocoder cascading, which eliminates information bottlenecks and reduces cumulative errors.

**Sources:** [README.md:50-56](), [qwen_tts/inference/qwen3_tts_tokenizer.py:18-25]()

## System Architecture

The following diagram maps user-facing entry points to core implementation classes and their file locations:

### System Component Map
```mermaid
graph TB
    subgraph "EntryPoints"
        PyPkg["qwen_tts/__init__.py<br/>Qwen3TTSModel<br/>Qwen3TTSTokenizer"]
        CLI["qwen_tts/cli/demo.py<br/>main()<br/>qwen-tts-demo"]
    end
    
    subgraph "CoreImplementation"
        Model["qwen_tts/inference/qwen3_tts_model.py<br/>class Qwen3TTSModel<br/>from_pretrained()"]
        Tokenizer["qwen_tts/inference/qwen3_tts_tokenizer.py<br/>class Qwen3TTSTokenizer<br/>encode() / decode()"]
        CoreModel["qwen_tts/modeling_qwen3_tts.py<br/>Qwen3TTSForConditionalGeneration"]
        Config["qwen_tts/configuration_qwen3_tts.py<br/>Qwen3TTSConfig"]
    end
    
    subgraph "TokenizerBackends"
        TokV2["qwen_tts/tokenizers/tokenizer_12hz/<br/>modeling_qwen3_tts_tokenizer_v2.py<br/>Qwen3TTSTokenizerV2Model"]
        TokV1["qwen_tts/tokenizers/tokenizer_25hz/<br/>modeling_qwen3_tts_tokenizer_v1.py<br/>Qwen3TTSTokenizerV1Model"]
    end
    
    subgraph "ModelVariants"
        Base["Qwen3-TTS-12Hz-Base<br/>(Voice Cloning)"]
        CV["Qwen3-TTS-12Hz-CustomVoice<br/>(9 Speakers)"]
        VD["Qwen3-TTS-12Hz-VoiceDesign<br/>(NL Prompting)"]
    end
    
    subgraph "FineTuning"
        PrepData["finetuning/prepare_data.py<br/>Extracts audio_codes"]
        SFT["finetuning/sft_12hz.py<br/>Training loop"]
    end
    
    PyPkg --> Model
    CLI --> Model
    
    Model --> CoreModel
    Model --> Tokenizer
    Model --> Config
    
    Tokenizer --> TokV2
    Tokenizer --> TokV1
    
    Model --> Base
    Model --> CV
    Model --> VD
    
    PrepData --> Tokenizer
    SFT --> CoreModel
```

The architecture consists of three layers:
-   **Entry Points**: Python package (`qwen_tts.__init__`) and CLI tool (`qwen_tts/cli/demo.py`).
-   **Core Components**: `Qwen3TTSModel` wrapper, `Qwen3TTSTokenizer` wrapper, and `Qwen3TTSForConditionalGeneration` core model.
-   **Specializations**: Three checkpoint variants (Base, CustomVoice, VoiceDesign) and fine-tuning scripts in `finetuning/`.

**Sources:** [pyproject.toml:38-42](), [README.md:58-62](), [qwen_tts/inference/qwen3_tts_model.py:28-35]()

## Model Variants

Qwen3-TTS offers three specialized model types, each with distinct capabilities and API methods:

| Model Type | Hugging Face ID | Primary Method | Key Parameters | Use Case |
| :--- | :--- | :--- | :--- | :--- |
| **Base** | `Qwen3-TTS-12Hz-{1.7B,0.6B}-Base` | `generate_voice_clone()` | `ref_audio`, `ref_text` | Voice cloning, fine-tuning foundation |
| **CustomVoice** | `Qwen3-TTS-12Hz-{1.7B,0.6B}-CustomVoice` | `generate_custom_voice()` | `speaker`, `instruct` | Premium speakers with instruction control |
| **VoiceDesign** | `Qwen3-TTS-12Hz-1.7B-VoiceDesign` | `generate_voice_design()` | `instruct` | Creative voice generation from text |

### Generation Method Mapping

The following diagram maps model checkpoints to their exposed API methods in `Qwen3TTSModel`:

### API Method Routing
```mermaid
graph TB
    subgraph "Checkpoints"
        BaseCkpt["Qwen3-TTS-12Hz-Base<br/>tts_model_type='base'"]
        CVCkpt["Qwen3-TTS-12Hz-CustomVoice<br/>tts_model_type='custom_voice'"]
        VDCkpt["Qwen3-TTS-12Hz-VoiceDesign<br/>tts_model_type='voice_design'"]
    end
    
    subgraph "Qwen3TTSModelMethods"
        BaseMethod["generate_voice_clone()<br/>Uses ref_audio"]
        CVMethod["generate_custom_voice()<br/>Uses speaker_id"]
        VDMethod["generate_voice_design()<br/>Uses instruct"]
    end
    
    subgraph "InternalFlow"
        CoreGen["_generate_internal()<br/>model.generate()"]
        TokDecode["Qwen3TTSTokenizer.decode()"]
    end
    
    BaseCkpt --> BaseMethod
    CVCkpt --> CVMethod
    VDCkpt --> VDMethod
    
    BaseMethod --> CoreGen
    CVMethod --> CoreGen
    VDMethod --> CoreGen
    
    CoreGen --> TokDecode
```

All generation methods in `Qwen3TTSModel` route through `_generate_internal()` which calls `model.generate()` on `Qwen3TTSForConditionalGeneration`, then decodes the resulting audio codes using `Qwen3TTSTokenizer.decode()`.

**Sources:** [README.md:64-79](), [qwen_tts/inference/qwen3_tts_model.py:148-155](), [qwen_tts/inference/qwen3_tts_model.py:202-210]()

### Supported Speakers (CustomVoice Models)

CustomVoice models include 9 premium speakers:

| Speaker | Voice Characteristics | Native Language | Dialect |
| :--- | :--- | :--- | :--- |
| Vivian | Bright, slightly edgy young female | Chinese | Mandarin |
| Serena | Warm, gentle young female | Chinese | Mandarin |
| Uncle\_Fu | Seasoned male, low mellow timbre | Chinese | Mandarin |
| Dylan | Youthful Beijing male, clear natural | Chinese | Beijing Dialect |
| Eric | Lively Chengdu male, husky brightness | Chinese | Sichuan Dialect |
| Ryan | Dynamic male, strong rhythmic drive | English | American |
| Aiden | Sunny American male, clear midrange | English | American |
| Ono\_Anna | Playful Japanese female, light nimble | Japanese | Standard |
| Sohee | Warm Korean female, rich emotion | Korean | Standard |

**Sources:** [README.md:187-199]()

## Supported Languages

All Qwen3-TTS models support 10 major languages:

| Language | ISO Code | Notes |
| :--- | :--- | :--- |
| Chinese | `zh` | Includes Beijing and Sichuan dialects |
| English | `en` | American accent primary |
| Japanese | `ja` | Standard pronunciation |
| Korean | `ko` | Standard pronunciation |
| German | `de` | Standard German |
| French | `fr` | Standard French |
| Russian | `ru` | Standard Russian |
| Portuguese | `pt` | Brazilian Portuguese primary |
| Spanish | `es` | Standard Spanish |
| Italian | `it` | Standard Italian |

**Sources:** [README.md:50-51](), [README.md:167-169]()

## Core Components

### Component Class Hierarchy and File Structure

The following diagram maps system components to their implementation files and key classes:

### Implementation Class Map
```mermaid
graph TB
    subgraph "Configuration"
        Config["qwen_tts/configuration_qwen3_tts.py<br/>class Qwen3TTSConfig"]
    end
    
    subgraph "NeuralArchitecture"
        CoreModel["qwen_tts/modeling_qwen3_tts.py<br/>class Qwen3TTSForConditionalGeneration"]
        Talker["class Qwen3TTSTalker<br/>Predicts first codebook"]
        Speaker["class Qwen3TTSSpeakerEncoder<br/>ECAPA-TDNN"]
        SubTalker["class Qwen3TTSSubTalker<br/>Predicts codebooks 2-16"]
        
        CoreModel --> Talker
        CoreModel --> Speaker
        Talker --> SubTalker
    end
    
    subgraph "TokenizerBackends"
        TokV2["qwen_tts/tokenizers/tokenizer_12hz/<br/>modeling_qwen3_tts_tokenizer_v2.py<br/>class Qwen3TTSTokenizerV2Model"]
        TokV1["qwen_tts/tokenizers/tokenizer_25hz/<br/>modeling_qwen3_tts_tokenizer_v1.py<br/>class Qwen3TTSTokenizerV1Model"]
    end
    
    subgraph "DataProcessing"
        PrepScript["finetuning/prepare_data.py<br/>Extracts audio_codes via tokenizer"]
        Dataset["finetuning/dataset.py<br/>class TTSDataset"]
    end
    
    Config --> CoreModel
    PrepScript --> Tokenizer
    Dataset --> PrepScript
```

### Key File Locations

| Component | File Path | Primary Classes/Functions |
| :--- | :--- | :--- |
| Wrapper API (Model) | `qwen_tts/inference/qwen3_tts_model.py` | `Qwen3TTSModel` |
| Wrapper API (Tokenizer) | `qwen_tts/inference/qwen3_tts_tokenizer.py` | `Qwen3TTSTokenizer` |
| Core TTS Model | `qwen_tts/modeling_qwen3_tts.py` | `Qwen3TTSForConditionalGeneration`, `Qwen3TTSTalker` |
| Tokenizer V2 (12Hz) | `qwen_tts/tokenizers/tokenizer_12hz/modeling_qwen3_tts_tokenizer_v2.py` | `Qwen3TTSTokenizerV2Model` |
| Tokenizer V1 (25Hz) | `qwen_tts/tokenizers/tokenizer_25hz/modeling_qwen3_tts_tokenizer_v1.py` | `Qwen3TTSTokenizerV1Model` |
| Data Preparation | `finetuning/prepare_data.py` | `main()` script using `tokenizer.encode()` |

**Sources:** [pyproject.toml:38-39](), [qwen_tts/inference/qwen3_tts_model.py:28-35](), [finetuning/prepare_data.py:24-35]()

## Data Flow Overview

The data transformation pipeline follows this sequence:
1.  **Text Path**: `Qwen3TTSProcessor` tokenizes text and instructions into `input_ids`.
2.  **Audio Path**: For voice cloning, `Qwen3TTSTokenizer.encode()` extracts discrete codes from reference audio.
3.  **Speaker Path**: `Qwen3TTSSpeakerEncoder` extracts embeddings for speaker identity.
4.  **Generation**: `Qwen3TTSForConditionalGeneration` predicts audio codes autoregressively.
5.  **Decoding**: `Qwen3TTSTokenizer.decode()` converts codes back into a 24kHz waveform.

**Sources:** [README.md:52-54](), [finetuning/prepare_data.py:49-52]()

## Package Installation and Entry Points

The system can be accessed through two primary local interfaces:

### 1. Python Package API
Install via PyPI (configured in `pyproject.toml`):
```bash
pip install qwen-tts
```
The package metadata defines dependencies like `transformers`, `torchaudio`, and `onnxruntime`.

**Sources:** [pyproject.toml:22-32]()

### 2. CLI Demo Interface
The package provides the `qwen-tts-demo` command:
```bash
qwen-tts-demo Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice
```
This launches a Gradio web interface defined in `qwen_tts.cli.demo:main`.

**Sources:** [pyproject.toml:38-39](), [README.md:377-380]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [finetuning/prepare_data.py](finetuning/prepare_data.py)
- [pyproject.toml](pyproject.toml)

</details>



This page provides an overview of how to begin using Qwen3-TTS, including the different interaction methods available and the basic workflow to generate speech. It covers the conceptual steps from installation through your first synthesis task.

For detailed installation procedures including dependency management and environment setup, see [Installation](#2.1). For specific code examples demonstrating each model variant, see [Quick Start Examples](#2.2). For comprehensive API documentation, see [Python API Reference](#5).

## Overview of Interaction Methods

Qwen3-TTS provides three primary methods for users to interact with the system, each suited to different use cases:

```mermaid
graph TB
    User["User"]
    
    subgraph "Entry Points"
        PyPkg["Python Package<br/>qwen-tts"]
        CLI["CLI Demo<br/>qwen-tts-demo"]
        Cloud["DashScope Cloud API"]
    end
    
    subgraph "Core Implementation"
        Model["Qwen3TTSModel"]
        Tokenizer["Qwen3TTSTokenizer"]
    end
    
    subgraph "Output"
        Audio["Generated Speech<br/>WAV files"]
    end
    
    User --> PyPkg
    User --> CLI
    User --> Cloud
    
    PyPkg --> Model
    PyPkg --> Tokenizer
    CLI --> Model
    Cloud -.-> Model
    
    Model --> Audio
    Tokenizer --> Audio
```

**Diagram 1: Qwen3-TTS Entry Points**

| Method | Best For | Setup Complexity | Flexibility |
|--------|----------|------------------|-------------|
| Python Package | Programmatic integration, custom workflows, batch processing | Medium | High |
| CLI Demo | Quick testing, interactive exploration, demos | Low | Medium |
| DashScope Cloud API | Production deployments, minimal infrastructure | Very Low | Medium |

**Sources:** [README.md:104-429](), [pyproject.toml:38-39]()

## Prerequisites

Before using Qwen3-TTS, ensure your environment meets the following requirements:

- **Python Version:** Python 3.9 or higher [pyproject.toml:10-17]()
- **Operating System:** Linux, macOS, or Windows with WSL
- **Hardware:** CUDA-compatible GPU recommended for optimal performance
- **RAM:** Minimum 8GB system RAM; 96GB+ recommended for FlashAttention 2 compilation
- **GPU Memory:** Varies by model size (0.6B models: ~4GB, 1.7B models: ~8GB)

**Sources:** [README.md:108-142](), [pyproject.toml:10-17]()

## Basic Workflow

The typical workflow for using Qwen3-TTS follows these steps:

```mermaid
flowchart TD
    Start["Start"]
    Install["Install Package<br/>pip install qwen-tts"]
    LoadModel["Load Model<br/>Qwen3TTSModel.from_pretrained"]
    SelectMode{"Select Model Type"}
    
    CustomVoice["CustomVoice Model<br/>generate_custom_voice"]
    VoiceDesign["VoiceDesign Model<br/>generate_voice_design"]
    VoiceClone["Base Model<br/>generate_voice_clone"]
    
    PrepareInputs["Prepare Inputs<br/>text + parameters"]
    Generate["Call Generation Method"]
    SaveOutput["Save Audio Output<br/>soundfile.write"]
    End["End"]
    
    Start --> Install
    Install --> LoadModel
    LoadModel --> SelectMode
    
    SelectMode -->|"9 Premium Speakers"| CustomVoice
    SelectMode -->|"NL Description"| VoiceDesign
    SelectMode -->|"Reference Audio"| VoiceClone
    
    CustomVoice --> PrepareInputs
    VoiceDesign --> PrepareInputs
    VoiceClone --> PrepareInputs
    
    PrepareInputs --> Generate
    Generate --> SaveOutput
    SaveOutput --> End
```

**Diagram 2: Basic Usage Workflow**

**Sources:** [README.md:144-376]()

## Code Entity Mapping

The `qwen_tts` package exposes high-level API classes that wrap lower-level model implementations. Understanding these mappings is essential for programmatic usage:

```mermaid
graph TB
    subgraph "Package: qwen_tts"
        Init["qwen_tts/__init__.py"]
    end
    
    subgraph "User-Facing API Classes"
        Model["Qwen3TTSModel"]
        Tokenizer["Qwen3TTSTokenizer"]
    end
    
    subgraph "Core Implementation"
        CoreModel["Qwen3TTSForConditionalGeneration"]
        Tok12["Qwen3TTSTokenizer12Hz"]
        Tok25["Qwen3TTSTokenizer25Hz"]
        Config["Qwen3TTSConfig"]
        Processor["Qwen3TTSProcessor"]
        SpeakerEnc["SpeakerEncoder"]
    end
    
    subgraph "Generation Methods"
        GenCustom["generate_custom_voice()"]
        GenDesign["generate_voice_design()"]
        GenClone["generate_voice_clone()"]
        CreatePrompt["create_voice_clone_prompt()"]
    end
    
    subgraph "Tokenizer Methods"
        Encode["encode()"]
        Decode["decode()"]
    end
    
    Init --> Model
    Init --> Tokenizer
    
    Model --> CoreModel
    Model --> Config
    Model --> Processor
    Model --> SpeakerEnc
    Model --> GenCustom
    Model --> GenDesign
    Model --> GenClone
    Model --> CreatePrompt
    
    Tokenizer --> Tok12
    Tokenizer --> Tok25
    Tokenizer --> Encode
    Tokenizer --> Decode
    
    CoreModel -.uses.-> Tok12
    CoreModel -.uses.-> Tok25
```

**Diagram 3: Core Code Entities and Their Relationships**

### Primary API Classes

| Class | Purpose |
|-------|---------|
| `Qwen3TTSModel` | High-level API for speech generation |
| `Qwen3TTSTokenizer` | High-level API for audio encoding/decoding |

### Core Implementation Classes

| Class | Purpose |
|-------|---------|
| `Qwen3TTSForConditionalGeneration` | Main TTS model with speaker encoder, talker, and code predictor |
| `Qwen3TTSTokenizer12Hz` | V2 tokenizer architecture (12.5 Hz frame rate) |
| `Qwen3TTSTokenizer25Hz` | V1 tokenizer architecture (25 Hz frame rate) |
| `Qwen3TTSConfig` | Configuration management for model variants |
| `Qwen3TTSProcessor` | Text tokenization and audio preprocessing |

### Generation Methods by Model Type

| Method | Model Type (`tts_model_type`) | Required Parameters |
|--------|------------------------------|---------------------|
| `generate_custom_voice()` | `"custom_voice"` | `text`, `language`, `speaker` |
| `generate_voice_design()` | `"voice_design"` | `text`, `language`, `instruct` |
| `generate_voice_clone()` | `"base"` | `text`, `language`, `ref_audio`, `ref_text` |

**Sources:** [README.md:144-376](), [pyproject.toml:38-43](), [finetuning/prepare_data.py:20-35]()

## Installation and Environment Setup

The `qwen-tts` package is distributed via PyPI. Basic installation:

```bash
pip install -U qwen-tts
```

This installs the package defined in [pyproject.toml:1-46]() with dependencies listed in [pyproject.toml:22-32](), including `transformers==4.57.3`, `accelerate==1.12.0`, audio processing libraries (`librosa`, `torchaudio`, `soundfile`, `sox`), `gradio` for the web UI, and `onnxruntime` for ONNX model support.

**Key Installation Artifacts:**

| Component | Source | Purpose |
|-----------|--------|---------|
| `qwen_tts` package | [pyproject.toml:42]() | Core Python package containing all modules |
| `qwen-tts-demo` CLI | [pyproject.toml:38-39]() | Command-line entrypoint registered as executable |
| Dependencies | [pyproject.toml:22-32]() | Required runtime libraries |

For detailed installation procedures including environment setup, FlashAttention 2 installation, and troubleshooting, see [Installation](#2.1).

**Sources:** [README.md:106-142](), [pyproject.toml:1-46]()

## Model Loading

All Qwen3-TTS models are loaded using the `Qwen3TTSModel.from_pretrained()` class method. This method instantiates the underlying `Qwen3TTSForConditionalGeneration` model and automatically loads the associated `Qwen3TTSTokenizer`.

**Model Loading Code Flow:**

```mermaid
sequenceDiagram
    participant User
    participant API as Qwen3TTSModel
    participant HF as "Hugging Face Hub"
    participant Core as Qwen3TTSForConditionalGeneration
    participant Tok as Qwen3TTSTokenizer
    
    User->>API: "from_pretrained(model_id)"
    API->>HF: "Download config.json, model.safetensors"
    HF-->>API: "Model weights"
    API->>Core: "Instantiate from config"
    API->>Tok: "Load Qwen3-TTS-Tokenizer-12Hz"
    Core-->>API: "Initialized model"
    Tok-->>API: "Initialized tokenizer"
    API-->>User: "Qwen3TTSModel instance"
```

**Diagram 4: Model Loading Sequence with Code Entities**

### Loading Parameters

The `from_pretrained()` method accepts standard Hugging Face parameters:

| Parameter | Type | Purpose | Example Values |
|-----------|------|---------|----------------|
| `pretrained_model_name_or_path` | str | Model identifier or local path | `"Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice"` |
| `device_map` | str/dict | Device placement strategy | `"cuda:0"`, `"auto"`, `"cpu"` |
| `dtype` | torch.dtype | Model precision | `torch.bfloat16`, `torch.float16` |
| `attn_implementation` | str | Attention backend | `"flash_attention_2"`, `"sdpa"`, `"eager"` |

### Model Identifiers and Configuration

Each model identifier corresponds to a specific `tts_model_type` in its `config.json`:

| Model Identifier | `tts_model_type` | Parameters | Key Features |
|------------------|------------------|------------|--------------|
| `Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice` | `"custom_voice"` | 1.7B | 9 speakers in `spk_id` mapping, instruction control |
| `Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign` | `"voice_design"` | 1.7B | Natural language `instruct` for voice description |
| `Qwen/Qwen3-TTS-12Hz-1.7B-Base` | `"base"` | 1.7B | `ref_audio`/`ref_text` voice cloning, fine-tunable |
| `Qwen/Qwen3-TTS-12Hz-0.6B-CustomVoice` | `"custom_voice"` | 0.6B | 9 speakers in `spk_id` mapping |
| `Qwen/Qwen3-TTS-12Hz-0.6B-Base` | `"base"` | 0.6B | `ref_audio`/`ref_text` voice cloning, fine-tunable |

The `Qwen3TTSTokenizer` is automatically loaded from `Qwen/Qwen3-TTS-Tokenizer-12Hz` when instantiating a model, but can be loaded independently using `Qwen3TTSTokenizer.from_pretrained()`.

**Sources:** [README.md:64-101](), [README.md:144-162](), [finetuning/prepare_data.py:32-35]()

## First Speech Generation

After loading a model, speech generation follows a pattern of calling the appropriate generation method based on the model's `tts_model_type`:

```mermaid
graph TB
    subgraph "Input Preparation"
        Text["text: str or List[str]"]
        Lang["language: str or List[str]"]
        ModelType{"tts_model_type<br/>from config.json"}
    end
    
    subgraph "Model-Specific Parameters"
        Speaker["speaker: str<br/>(CustomVoice)"]
        Instruct["instruct: str<br/>(VoiceDesign/CustomVoice)"]
        RefAudio["ref_audio: str/tuple<br/>(Base)"]
        RefText["ref_text: str<br/>(Base)"]
    end
    
    subgraph "API Methods"
        GenCustom["model.generate_custom_voice()"]
        GenDesign["model.generate_voice_design()"]
        GenClone["model.generate_voice_clone()"]
    end
    
    subgraph "Internal Processing"
        Core["Qwen3TTSForConditionalGeneration.generate()"]
        Tokenizer["Qwen3TTSTokenizer12Hz.decode()"]
    end
    
    subgraph "Output"
        Tuple["(wavs, sr) tuple"]
        Wavs["wavs: List[np.ndarray]"]
        SR["sr: int = 24000"]
    end
    
    Text --> ModelType
    Lang --> ModelType
    
    ModelType -->|"custom_voice"| Speaker
    ModelType -->|"voice_design"| Instruct
    ModelType -->|"base"| RefAudio
    ModelType -->|"base"| RefText
    
    Speaker --> GenCustom
    Text --> GenCustom
    Lang --> GenCustom
    
    Instruct --> GenDesign
    Text --> GenDesign
    Lang --> GenDesign
    
    RefAudio --> GenClone
    RefText --> GenClone
    Text --> GenClone
    Lang --> GenClone
    
    GenCustom --> Core
    GenDesign --> Core
    GenClone --> Core
    
    Core --> Tokenizer
    Tokenizer --> Tuple
    Tuple --> Wavs
    Tuple --> SR
```

**Diagram 5: Generation Process Flow with Code Entities**

### Return Format

All generation methods (`generate_custom_voice()`, `generate_voice_design()`, `generate_voice_clone()`) return a tuple `(wavs, sr)`:
- `wavs`: `List[numpy.ndarray]` where each array contains audio samples for one input (shape: `[num_samples]`)
- `sr`: `int` sample rate, always 24000 Hz for 12Hz tokenizer models

### Saving Output

Audio output is saved using the `soundfile` library:

```python
import soundfile as sf
sf.write("output.wav", wavs[0], sr)
```

**Sources:** [README.md:165-185](), [README.md:206-239](), [README.md:242-286](), [pyproject.toml:28]()

## Alternative Interfaces

### CLI Demo

For quick experimentation, the `qwen-tts-demo` command (registered in [pyproject.toml:38-39]()) launches a Gradio web interface:

```bash
qwen-tts-demo Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice --ip 0.0.0.0 --port 8000
```

**CLI Entrypoint Mapping:**

| CLI Command | Python Module | Function |
|-------------|---------------|----------|
| `qwen-tts-demo` | `qwen_tts.cli.demo` | `main()` |

### DashScope Cloud API

For production deployments, Alibaba Cloud provides real-time API endpoints for all three model types. These APIs handle model hosting and optimization.

API documentation is available at:
- Custom Voice API: [https://help.aliyun.com/zh/model-studio/qwen-tts-realtime]()
- Voice Clone API: [https://help.aliyun.com/zh/model-studio/qwen-tts-voice-cloning]()
- Voice Design API: [https://help.aliyun.com/zh/model-studio/qwen-tts-voice-design]()

**Sources:** [README.md:377-429](), [pyproject.toml:38-39]()

## Next Steps

Now that you understand the basic workflow and entry points:

1. **Set up your environment:** Follow the detailed instructions in [Installation](#2.1) to create a proper Python environment and install dependencies.
2. **Try the examples:** See [Quick Start Examples](#2.2) for complete, runnable code demonstrating each model variant.
3. **Explore model variants:** Learn about the three model types in [Model Variants](#4).
4. **Deep dive into the API:** Consult the [Python API Reference](#5) for comprehensive method documentation.
5. **Launch the demo:** Experiment interactively using the [CLI and Web Demo](#7).

For users planning to fine-tune models for custom speakers, see the [Fine-tuning Guide](#6) and the data preparation utility in [finetuning/prepare_data.py:1-71]().

**Sources:** [README.md:1-429](), [finetuning/prepare_data.py:1-71]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [pyproject.toml](pyproject.toml)

</details>



This page guides you through installing the `qwen-tts` Python package and its dependencies. For usage examples and model inference, see [Quick Start Examples](#2.2). For advanced development setup, see [Development Setup](#9.2).

## Overview

The `qwen-tts` package provides Python APIs for all Qwen3-TTS model variants, speech tokenizers, and the `qwen-tts-demo` command-line tool. Installation involves setting up a Python environment, installing the package, and optionally configuring performance optimizations. Model weights are automatically downloaded from HuggingFace or ModelScope on first use, but can also be pre-downloaded manually.

**Sources:** [pyproject.toml:5-46]()

## System Requirements

### Python Version

The `qwen-tts` package requires Python 3.9 or later. The following Python versions are officially supported and tested:

| Python Version | Support Status |
|---------------|----------------|
| 3.9 | ✅ Supported |
| 3.10 | ✅ Supported |
| 3.11 | ✅ Supported |
| 3.12 | ✅ Supported (Recommended) |
| 3.13 | ✅ Supported |

**Sources:** [pyproject.toml:10-17]()

### Hardware Requirements

**GPU Requirements:**
- NVIDIA GPU with CUDA support is recommended for inference.
- Minimum 8GB VRAM for 0.6B models.
- Minimum 12GB VRAM for 1.7B models.
- FlashAttention 2 requires Ampere architecture or later (RTX 30xx series, A100, H100, etc.).

**Memory Requirements:**
- Minimum 16GB system RAM for standard installation.
- 96GB+ RAM recommended if compiling FlashAttention with default settings.
- Less than 96GB RAM requires limiting compilation parallelism (see [Optional Dependencies](#optional-dependencies)).

## Installation Methods

### Installation Flow

```mermaid
graph TB
    Start["Start Installation"]
    
    subgraph "Environment_Setup"
        CreateEnv["Create Python Environment<br/>(conda/venv)"]
        ActivateEnv["Activate Environment"]
    end
    
    subgraph "Package_Installation"
        ChooseMethod{"Installation Method?"}
        PipInstall["pip install -U qwen-tts"]
        GitClone["git clone repository"]
        PipEditable["pip install -e ."]
    end
    
    subgraph "Optional_Optimizations"
        FlashAttn["Install FlashAttention 2"]
        RAMCheck{"System RAM < 96GB?"}
        MaxJobsInstall["MAX_JOBS=4 pip install<br/>flash-attn --no-build-isolation"]
        DefaultInstall["pip install flash-attn<br/>--no-build-isolation"]
    end
    
    subgraph "Model_Weights"
        AutoDownload["Automatic Download<br/>(on first use)"]
        ManualDownload["Manual Pre-download<br/>(optional)"]
    end
    
    Complete["Installation Complete"]
    
    Start --> CreateEnv
    CreateEnv --> ActivateEnv
    ActivateEnv --> ChooseMethod
    
    ChooseMethod -->|"PyPI (Recommended)"| PipInstall
    ChooseMethod -->|"From Source"| GitClone
    GitClone --> PipEditable
    
    PipInstall --> FlashAttn
    PipEditable --> FlashAttn
    
    FlashAttn --> RAMCheck
    RAMCheck -->|"Yes"| MaxJobsInstall
    RAMCheck -->|"No"| DefaultInstall
    
    MaxJobsInstall --> AutoDownload
    DefaultInstall --> AutoDownload
    
    AutoDownload -.->|"Or"| ManualDownload
    
    AutoDownload --> Complete
    ManualDownload --> Complete
```

**Sources:** [pyproject.toml:5-46]()

### Via PyPI (Recommended)

The simplest installation method is via PyPI. First, create and activate a clean Python environment:

```bash
# Using conda (recommended)
conda create -n qwen3-tts python=3.12 -y
conda activate qwen3-tts

# Or using venv
python3.12 -m venv qwen3-tts
source qwen3-tts/bin/activate  # On Linux/macOS
# qwen3-tts\Scripts\activate.bat  # On Windows
```

Then install the package:

```bash
pip install -U qwen-tts
```

This installs the `qwen-tts` package (version 0.1.1) with all required runtime dependencies.

**Sources:** [pyproject.toml:6-7]()

### From Source

For development or to use the latest unreleased code, install from source in editable mode:

```bash
git clone https://github.com/QwenLM/Qwen3-TTS.git
cd Qwen3-TTS
pip install -e .
```

The editable installation allows you to modify the source code in `qwen_tts/` and immediately use the changes without reinstalling.

**Sources:** [pyproject.toml:41-42]()

## Core Dependencies

### Dependency Structure

```mermaid
graph TB
    subgraph "qwen-tts_Package"
        QwenTTS["qwen-tts"]
    end
    
    subgraph "Core_ML_Framework"
        Transformers["transformers==4.57.3"]
        Accelerate["accelerate==1.12.0"]
        PyTorch["torch (implicit)"]
    end
    
    subgraph "Audio_Processing"
        Librosa["librosa"]
        TorchAudio["torchaudio"]
        SoundFile["soundfile"]
        Sox["sox"]
    end
    
    subgraph "UI_and_Inference"
        Gradio["gradio"]
        ONNX["onnxruntime"]
    end
    
    subgraph "Utilities"
        Einops["einops"]
    end
    
    QwenTTS --> Transformers
    QwenTTS --> Accelerate
    QwenTTS --> Librosa
    QwenTTS --> TorchAudio
    QwenTTS --> SoundFile
    QwenTTS --> Sox
    QwenTTS --> Gradio
    QwenTTS --> ONNX
    QwenTTS --> Einops
    
    Transformers --> PyTorch
    Accelerate --> PyTorch
    TorchAudio --> PyTorch
```

**Sources:** [pyproject.toml:22-32]()

The `qwen-tts` package declares the following dependencies, which are automatically installed:

| Dependency | Version | Purpose |
|-----------|---------|---------|
| `transformers` | 4.57.3 | HuggingFace model loading and inference framework |
| `accelerate` | 1.12.0 | Multi-GPU support and device management |
| `gradio` | (latest) | Web UI for `qwen-tts-demo` command |
| `librosa` | (latest) | Audio analysis and feature extraction |
| `torchaudio` | (latest) | PyTorch audio I/O and transformations |
| `soundfile` | (latest) | Audio file reading/writing |
| `sox` | (latest) | Audio format conversion utilities |
| `onnxruntime` | (latest) | Speaker embedding extraction |
| `einops` | (latest) | Tensor operation utilities |

**PyTorch** is not explicitly listed but is required as a transitive dependency through `transformers`, `accelerate`, and `torchaudio`. The package installation process will automatically install a compatible PyTorch version.

**Sources:** [pyproject.toml:22-32]()

## Optional Dependencies

### FlashAttention 2

FlashAttention 2 significantly reduces GPU memory usage during inference. It is highly recommended but not required:

```bash
pip install -U flash-attn --no-build-isolation
```

**For systems with less than 96GB RAM and many CPU cores**, limit compilation parallelism to avoid out-of-memory errors:

```bash
MAX_JOBS=4 pip install -U flash-attn --no-build-isolation
```

**Hardware Requirements:**
- NVIDIA GPU with Ampere architecture or newer (Compute Capability ≥ 8.0)
- Compatible GPUs: RTX 30xx/40xx series, A100, H100, etc.

## Model Weight Management

### Automatic Download

By default, model weights are automatically downloaded from HuggingFace Hub or ModelScope when you call `Qwen3TTSModel.from_pretrained()` or `Qwen3TTSTokenizer.from_pretrained()` with a model identifier.

### Manual Pre-download

If your runtime environment has restricted network access, you can pre-download model weights to a local directory using tools like `huggingface-cli` or `modelscope`.

After downloading, reference the local directory path instead of the model identifier:

```python
# Example of loading from local path
# model = Qwen3TTSModel.from_pretrained("./local_path_to_model")
```

## Package Structure

### Installed Components

```mermaid
graph LR
    subgraph "Installation_Methods"
        PyPI["pip install qwen-tts"]
        Source["pip install -e ."]
    end
    
    subgraph "Package_qwen_tts"
        API["qwen_tts.Qwen3TTSModel"]
        Tokenizer["qwen_tts.Qwen3TTSTokenizer"]
        Modeling["qwen_tts.modeling_qwen3_tts"]
        Tok12Hz["qwen_tts.tokenizer_12hz"]
        Tok25Hz["qwen_tts.tokenizer_25hz"]
        CLI["qwen_tts.cli.demo"]
    end
    
    subgraph "Entry_Points"
        Command["qwen-tts-demo command"]
    end
    
    subgraph "Package_Data"
        PyTyped["py.typed"]
        NPZFiles["**/*.npz"]
    end
    
    PyPI --> API
    PyPI --> Tokenizer
    PyPI --> Modeling
    PyPI --> Tok12Hz
    PyPI --> Tok25Hz
    PyPI --> CLI
    PyPI --> PyTyped
    PyPI --> NPZFiles
    
    Source --> API
    Source --> Tokenizer
    Source --> Modeling
    Source --> Tok12Hz
    Source --> Tok25Hz
    Source --> CLI
    Source --> PyTyped
    Source --> NPZFiles
    
    CLI --> Command
```

**Sources:** [pyproject.toml:38-46](), [MANIFEST.in:1-13]()

After installation, the following components are available:

**Python Modules:**
- `qwen_tts` - Main package namespace [pyproject.toml:42]().
- `qwen_tts.cli.demo` - Logic for the Gradio web interface [pyproject.toml:39]().

**Command-Line Tools:**
- `qwen-tts-demo` - Web UI demo launcher, mapped to `qwen_tts.cli.demo:main` [pyproject.toml:39]().

**Package Data:**
- `py.typed` - PEP 561 type checking marker [pyproject.toml:46]().
- `**/*.npz` - Pre-computed data files included in the package [pyproject.toml:46](), [MANIFEST.in:4]().

**Sources:** [pyproject.toml:38-46](), [MANIFEST.in:1-13]()

## Verification

### Verify Installation

After installation, verify that the package is correctly installed:

```bash
# Check package version
python -c "import qwen_tts; print('qwen-tts version installed')"

# Verify CLI tool is available
qwen-tts-demo --help
```

### Test Model Loading

Verify that you can load the package components:

```python
import torch
# Example import test
# from qwen_tts import Qwen3TTSModel
print("Imports successful")
```

**Sources:** [pyproject.toml:5-46]()

## Troubleshooting

### Common Issues

| Issue | Solution |
|-------|----------|
| `ImportError: No module named 'qwen_tts'` | Ensure the package is installed: `pip install -U qwen-tts` |
| FlashAttention compilation fails with OOM | Use `MAX_JOBS=4` to limit parallelism |
| `sox` command not found | Install system-level sox: `apt-get install sox` (Linux) or `brew install sox` (macOS) |

**Sources:** [pyproject.toml:22-32]()

---

# Page: Quick Start Examples

# Quick Start Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/test_model_12hz_base.py](examples/test_model_12hz_base.py)
- [examples/test_model_12hz_custom_voice.py](examples/test_model_12hz_custom_voice.py)
- [examples/test_model_12hz_voice_design.py](examples/test_model_12hz_voice_design.py)
- [examples/test_tokenizer_12hz.py](examples/test_tokenizer_12hz.py)
- [finetuning/prepare_data.py](finetuning/prepare_data.py)

</details>



This page provides minimal working examples to help you start generating speech with Qwen3-TTS immediately after installation. Each example demonstrates one of the three model variants: **CustomVoice**, **VoiceDesign**, and **Base** (voice cloning). These examples focus on the most common usage patterns with default settings.

For detailed API documentation including all parameters and advanced options, see [Python API Reference](). For installation instructions, see [Installation](). For CLI and web demo usage, see [CLI and Web Demo]().

---

## Choosing the Right Model Variant

The three model variants serve different use cases and expose different generation methods on the `Qwen3TTSModel` class:

**Model Selection Logic:**

```mermaid
flowchart TD
    Start["User needs TTS generation"] --> Question{"What input do you have?"}
    
    Question -->|"Predefined speaker name<br/>(e.g., 'Vivian', 'Ryan')"| CustomVoice["Use CustomVoice Model"]
    Question -->|"Natural language description<br/>(e.g., '17yo male tenor')"| VoiceDesign["Use VoiceDesign Model"]
    Question -->|"Reference audio clip<br/>(3+ seconds)"| Base["Use Base Model"]
    
    CustomVoice --> CVMethod["Qwen3TTSModel.generate_custom_voice()"]
    VoiceDesign --> VDMethod["Qwen3TTSModel.generate_voice_design()"]
    Base --> BCMethod["Qwen3TTSModel.generate_voice_clone()"]
    
    CVMethod --> CV1["Required: text, speaker"]
    CVMethod --> CV2["Optional: language, instruct"]
    
    VDMethod --> VD1["Required: text, instruct"]
    VDMethod --> VD2["Optional: language"]
    
    BCMethod --> BC1["Required: text, ref_audio, ref_text"]
    BCMethod --> BC2["Optional: language, x_vector_only_mode"]
    
    CV2 --> Output["Returns: (wavs, sample_rate)"]
    VD2 --> Output
    BC2 --> Output
```

**Model Selection Summary:**

| Model Variant | Model Path | Method | Primary Use Case |
|---------------|------------|--------|------------------|
| CustomVoice | `Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice` | `generate_custom_voice()` | High-quality voices with 9 premium speakers and instruction-based control |
| VoiceDesign | `Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign` | `generate_voice_design()` | Creative voice generation from natural language descriptions |
| Base | `Qwen/Qwen3-TTS-12Hz-1.7B-Base` | `generate_voice_clone()` | Clone any voice from a short reference audio clip |

**Sources:** [README.md:73-79](), [examples/test_model_12hz_custom_voice.py:25-25](), [examples/test_model_12hz_voice_design.py:25-25](), [examples/test_model_12hz_base.py:44-44]()

---

## Loading a Model

All examples begin by loading a model using `Qwen3TTSModel.from_pretrained()`. This is the entry point for all generation tasks:

```python
import torch
from qwen_tts import Qwen3TTSModel

model = Qwen3TTSModel.from_pretrained(
    "Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice",  # or VoiceDesign, Base
    device_map="cuda:0",                       # GPU device
    dtype=torch.bfloat16,                      # Recommended dtype
    attn_implementation="flash_attention_2",   # Optional: faster attention
)
```

**Key Parameters:**
- `device_map`: Device placement (`"cuda:0"`, `"cpu"`, or `"auto"`) [examples/test_model_12hz_custom_voice.py:24-29]()
- `dtype`: Model precision (`torch.bfloat16` or `torch.float16` recommended) [examples/test_model_12hz_custom_voice.py:30-30]()
- `attn_implementation`: Use `"flash_attention_2"` for reduced memory and faster inference [examples/test_model_12hz_custom_voice.py:31-31]()

For detailed loading options, see [Loading Models]().

**Sources:** [examples/test_model_12hz_custom_voice.py:23-32](), [examples/test_model_12hz_base.py:48-53]()

---

## CustomVoice Model Examples

The CustomVoice model provides 9 premium speakers with natural emotional control via instructions. This is the simplest entry point for high-quality TTS.

### Basic CustomVoice Generation

```python
import torch
import soundfile as sf
from qwen_tts import Qwen3TTSModel

model = Qwen3TTSModel.from_pretrained(
    "Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice",
    device_map="cuda:0",
    dtype=torch.bfloat16,
    attn_implementation="flash_attention_2",
)

# Generate speech with a specific speaker
wavs, sr = model.generate_custom_voice(
    text="其实我真的有发现，我是一个特别善于观察别人情绪的人。",
    language="Chinese",  # or "Auto" for automatic detection
    speaker="Vivian",
    instruct="用特别愤怒的语气说",  # Optional: emotional instruction
)

sf.write("output.wav", wavs[0], sr)
```

**Key Parameters:**
- `text` (str or list): Text to synthesize [examples/test_model_12hz_custom_voice.py:39-39]()
- `speaker` (str or list): Speaker name [examples/test_model_12hz_custom_voice.py:41-41]()
- `language` (str or list): Target language (`"Chinese"`, `"English"`, etc.) [examples/test_model_12hz_custom_voice.py:40-40]()
- `instruct` (str or list): Optional instruction for emotional/stylistic control [examples/test_model_12hz_custom_voice.py:42-42]()

**Available Speakers:**

| Speaker | Voice Description | Native Language |
|---------|-------------------|-----------------|
| `Vivian` | Bright, slightly edgy young female | Chinese |
| `Serena` | Warm, gentle young female | Chinese |
| `Uncle_Fu` | Seasoned male, low mellow timbre | Chinese |
| `Dylan` | Youthful Beijing male, clear natural | Chinese (Beijing Dialect) |
| `Eric` | Lively Chengdu male, slightly husky | Chinese (Sichuan Dialect) |
| `Ryan` | Dynamic male, strong rhythmic drive | English |
| `Aiden` | Sunny American male, clear midrange | English |
| `Ono_Anna` | Playful Japanese female, light nimble | Japanese |
| `Sohee` | Warm Korean female, rich emotion | Korean |

**Sources:** [README.md:76-78](), [examples/test_model_12hz_custom_voice.py:34-50]()

### Batch CustomVoice Generation

Generate multiple utterances in a single call for better efficiency:

```python
# Batch generation with different speakers and instructions
texts = ["其实我真的有发现，我是一个特别善于观察别人情绪的人。", "She said she would be here by noon."]
languages = ["Chinese", "English"]
speakers = ["Vivian", "Ryan"]
instructs = ["", "Very happy."]

wavs, sr = model.generate_custom_voice(
    text=texts,
    language=languages,
    speaker=speakers,
    instruct=instructs,
    max_new_tokens=2048,
)

# Save each output
for i, w in enumerate(wavs):
    sf.write(f"output_{i}.wav", w, sr)
```

**Sources:** [examples/test_model_12hz_custom_voice.py:51-73]()

---

## VoiceDesign Model Examples

The VoiceDesign model generates voices from natural language descriptions, enabling creative voice synthesis without reference audio.

### Basic VoiceDesign Generation

```python
import torch
import soundfile as sf
from qwen_tts import Qwen3TTSModel

model = Qwen3TTSModel.from_pretrained(
    "Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign",
    device_map="cuda:0",
    dtype=torch.bfloat16,
    attn_implementation="flash_attention_2",
)

# Generate speech from a voice description
wavs, sr = model.generate_voice_design(
    text="哥哥，你回来啦，人家等了你好久好久了，要抱抱！",
    language="Chinese",
    instruct="体现撒娇稚嫩的萝莉女声，音调偏高且起伏明显，营造出黏人、做作又刻意卖萌的听觉效果。",
)

sf.write("output.wav", wavs[0], sr)
```

**Sources:** [examples/test_model_12hz_voice_design.py:23-49]()

### Batch VoiceDesign Generation

```python
texts = ["哥哥，你回来啦...", "It's in the top drawer..."]
languages = ["Chinese", "English"]
instructs = ["体现撒娇稚嫩的萝莉女声...", "Speak in an incredulous tone..."]

wavs, sr = model.generate_voice_design(
    text=texts,
    language=languages,
    instruct=instructs,
    max_new_tokens=2048,
)

for i, w in enumerate(wavs):
    sf.write(f"output_{i}.wav", w, sr)
```

**Sources:** [examples/test_model_12hz_voice_design.py:50-76]()

---

## Voice Clone (Base Model) Examples

The Base model clones voices from short reference audio clips (3+ seconds). It supports two modes: **ICL mode** (in-context learning with transcript) and **x-vector mode** (speaker embedding only).

### Basic Voice Clone Generation

```python
import torch
import soundfile as sf
from qwen_tts import Qwen3TTSModel

model = Qwen3TTSModel.from_pretrained(
    "Qwen/Qwen3-TTS-12Hz-1.7B-Base",
    device_map="cuda:0",
    dtype=torch.bfloat16,
    attn_implementation="flash_attention_2",
)

# Reference audio and text
ref_audio = "https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen3-TTS-Repo/clone_2.wav"
ref_text = "Okay. Yeah. I resent you. I love you. I respect you. But you know what? You blew it!"

# Generate new speech in the reference voice
wavs, sr = model.generate_voice_clone(
    text="Good one. Okay, fine, I'm just gonna leave this sock monkey here. Goodbye.",
    language="Auto",
    ref_audio=ref_audio,
    ref_text=ref_text,
    x_vector_only_mode=False, # Set True for x-vector mode
)

sf.write("output.wav", wavs[0], sr)
```

**Sources:** [examples/test_model_12hz_base.py:42-105]()

### Reusable Voice Clone Prompts

For efficiency when generating multiple utterances with the same reference voice, create a reusable prompt using `create_voice_clone_prompt()`:

```python
# Create prompt once
voice_clone_prompt = model.create_voice_clone_prompt(
    ref_audio=ref_audio,
    ref_text=ref_text,
    x_vector_only_mode=False,
)

# Reuse for multiple generations without re-processing reference
wavs, sr = model.generate_voice_clone(
    text="Some other text to synthesize.",
    language="English",
    voice_clone_prompt=voice_clone_prompt,
)
```

**Sources:** [examples/test_model_12hz_base.py:107-119]()

---

## Tokenizer-Only Usage

The `Qwen3TTSTokenizer` can be used independently for audio compression and reconstruction.

**Code to Audio Data Flow:**

```mermaid
flowchart LR
    Audio["Audio Input<br/>(Path/URL/Array)"] -- "Qwen3TTSTokenizer.encode()" --> Codes["Audio Codes<br/>(torch.Tensor)"]
    Codes -- "Qwen3TTSTokenizer.decode()" --> Reconstructed["Wavs + Sample Rate<br/>(numpy.ndarray, int)"]
```

**Example Usage:**

```python
import soundfile as sf
from qwen_tts import Qwen3TTSTokenizer

tokenizer = Qwen3TTSTokenizer.from_pretrained(
    "Qwen/Qwen3-TTS-Tokenizer-12Hz",
    device_map="cuda:0",
)

# Encode audio to discrete codes
audio_url = "https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen3-TTS-Repo/tokenizer_demo_1.wav"
enc = tokenizer.encode(audio_url)

# Decode codes back to audio
# Can accept Tensor, dict, or list of dicts
wavs, sr = tokenizer.decode(enc)
sf.write("reconstructed.wav", wavs[0], sr)
```

**Sources:** [examples/test_tokenizer_12hz.py:22-33](), [examples/test_tokenizer_12hz.py:41-44](), [finetuning/prepare_data.py:32-49]()

---

## Complete Example Files

For more comprehensive examples including timing measurements and advanced patterns:

| Model Type | Example File | Key Demonstrations |
|------------|--------------|-------------------|
| CustomVoice | [examples/test_model_12hz_custom_voice.py]() | Single/batch generation, timing [examples/test_model_12hz_custom_voice.py:1-78]() |
| VoiceDesign | [examples/test_model_12hz_voice_design.py]() | Single/batch generation, timing [examples/test_model_12hz_voice_design.py:1-80]() |
| Base (Clone) | [examples/test_model_12hz_base.py]() | ICL/x-vector modes, reusable prompts, batch [examples/test_model_12hz_base.py:1-193]() |
| Tokenizer | [examples/test_tokenizer_12hz.py]() | Various input formats, batch encode/decode [examples/test_tokenizer_12hz.py:1-65]() |

**Sources:** [examples/test_model_12hz_custom_voice.py:1-78](), [examples/test_model_12hz_voice_design.py:1-80](), [examples/test_model_12hz_base.py:1-193](), [examples/test_tokenizer_12hz.py:1-65]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwen_tts/core/__init__.py](qwen_tts/core/__init__.py)
- [qwen_tts/core/models/modeling_qwen3_tts.py](qwen_tts/core/models/modeling_qwen3_tts.py)

</details>



This page provides an architectural overview of the Qwen3-TTS system, describing its core components and how they interact. It covers the high-level design patterns, component relationships, and package organization. For detailed documentation of individual components, see [Model Components](#3.1), [Tokenizer System](#3.2), and [Configuration System](#3.3). For usage patterns, see [Python API Reference](#5).

## System Overview

Qwen3-TTS is built on three primary architectural components that work together to enable text-to-speech generation:

| Component | Primary Class | Responsibility | Location |
|-----------|--------------|----------------|----------|
| **Model** | `Qwen3TTSForConditionalGeneration` | Conditional generation, orchestrates Talker and Speaker Encoder | [qwen_tts/core/models/modeling_qwen3_tts.py]() |
| **Tokenizer** | `Qwen3TTSTokenizerV2Model` (12Hz) / `Qwen3TTSTokenizerV1Model` (25Hz) | Audio encoding/decoding, mel-spectrogram extraction | [qwen_tts/core/tokenizer_12hz/]() and [qwen_tts/core/tokenizer_25hz/]() |
| **Configuration** | `Qwen3TTSConfig` | Model parameters, hyperparameters, and metadata | [qwen_tts/core/models/configuration_qwen3_tts.py]() |

The system follows a modular design where each component has well-defined interfaces and can be configured independently through the configuration hierarchy.

**Sources:** [qwen_tts/core/models/modeling_qwen3_tts.py:1000-1050](), [qwen_tts/core/__init__.py:16-19]()

## Component Architecture

```mermaid
graph TB
    subgraph "Qwen3TTSForConditionalGeneration"
        direction TB
        Model["Qwen3TTSForConditionalGeneration<br/>(Main Model Class)"]
        
        subgraph "Core Modules"
            Talker["Qwen3TTSTalker<br/>(Multi-Codebook Language Model)"]
            SpeakerEnc["Qwen3TTSSpeakerEncoder<br/>(ECAPA-TDNN)"]
            CodePred["Qwen3TTSTalkerCodePredictor<br/>(Sub-Talker)"]
        end
        
        Processor["Qwen3TTSProcessor<br/>(Text Tokenization)"]
    end
    
    subgraph "Tokenizer Subsystem"
        TokenizerV2["Qwen3TTSTokenizerV2Model<br/>(12Hz, Primary)"]
        TokenizerV1["Qwen3TTSTokenizerV1Model<br/>(25Hz, Legacy)"]
        
        subgraph "Tokenizer Operations"
            Encode["encode()<br/>audio → codes"]
            Decode["decode()<br/>codes → audio"]
            ExtractMels["extract_mels()<br/>audio → mel-spectrograms"]
        end
    end
    
    subgraph "Configuration Hierarchy"
        MainConfig["Qwen3TTSConfig"]
        TalkerConfig["Qwen3TTSTalkerConfig"]
        CodePredConfig["Qwen3TTSTalkerCodePredictorConfig"]
        SpkEncConfig["Qwen3TTSSpeakerEncoderConfig"]
    end
    
    Model --> Talker
    Model --> SpeakerEnc
    Model --> Processor
    Talker --> CodePred
    
    Model -.uses.-> TokenizerV2
    
    TokenizerV2 --> Encode
    TokenizerV2 --> Decode
    TokenizerV2 --> ExtractMels
    
    MainConfig --> TalkerConfig
    MainConfig --> SpkEncConfig
    TalkerConfig --> CodePredConfig
    
    Model -.configured by.-> MainConfig
    Talker -.configured by.-> TalkerConfig
    CodePred -.configured by.-> CodePredConfig
    SpeakerEnc -.configured by.-> SpkEncConfig
```

**Qwen3TTSForConditionalGeneration Architecture**

This diagram maps the architectural components to their concrete class implementations. The main model class `Qwen3TTSForConditionalGeneration` orchestrates two primary modules: the `Qwen3TTSTalker` (language model) and `Qwen3TTSSpeakerEncoder` (voice encoder). The Talker contains a nested `Qwen3TTSTalkerCodePredictor` sub-component. Text processing is handled by `Qwen3TTSProcessor`, while audio processing uses the tokenizer subsystem.

**Sources:** [qwen_tts/core/models/modeling_qwen3_tts.py:1000-1050](), [qwen_tts/core/models/configuration_qwen3_tts.py:454-502]()

## Data Flow Architecture

```mermaid
flowchart LR
    subgraph "Input Layer"
        TextIn["text: str"]
        AudioIn["ref_audio: wav/url/ndarray"]
        InstructIn["instruct: str"]
        SpeakerIn["speaker_id: int"]
    end
    
    subgraph "Preprocessing"
        ProcText["Qwen3TTSProcessor<br/>tokenize()"]
        EncAudio["TokenizerV2.encode()<br/>→ audio_codes"]
        ExtMel["TokenizerV2.extract_mels()<br/>→ ref_mel"]
    end
    
    subgraph "Model Core"
        SpkEnc["Qwen3TTSSpeakerEncoder<br/>forward(ref_mel)"]
        TalkerEmbed["Qwen3TTSTalker<br/>Embedding Layer"]
        TalkerLayers["Qwen3TTSTalker<br/>Transformer Layers"]
        CodePredHead["Qwen3TTSTalkerCodePredictor<br/>Code Generation Head"]
    end
    
    subgraph "Postprocessing"
        DecAudio["TokenizerV2.decode()<br/>codes → waveform"]
    end
    
    subgraph "Output"
        WavOut["audio: ndarray<br/>(24kHz waveform)"]
        CodesOut["audio_codes: Tensor<br/>(discrete tokens)"]
    end
    
    TextIn --> ProcText
    AudioIn --> EncAudio
    AudioIn --> ExtMel
    InstructIn --> ProcText
    
    ProcText --> TalkerEmbed
    EncAudio --> TalkerEmbed
    ExtMel --> SpkEnc
    SpeakerIn --> TalkerEmbed
    
    SpkEnc --> TalkerLayers
    TalkerEmbed --> TalkerLayers
    TalkerLayers --> CodePredHead
    CodePredHead --> DecAudio
    
    DecAudio --> WavOut
    CodePredHead --> CodesOut
```

**End-to-End Data Flow**

This diagram shows how different input modalities flow through the system's processing pipeline. Text and instructions are tokenized by `Qwen3TTSProcessor`. Reference audio is either encoded to discrete codes or converted to mel-spectrograms. The `Qwen3TTSSpeakerEncoder` extracts speaker embeddings from mel-spectrograms. The `Qwen3TTSTalker` integrates all inputs through its embedding layer and transformer layers, then the `Qwen3TTSTalkerCodePredictor` generates audio codes. Finally, the tokenizer decodes codes back to waveforms.

**Sources:** [qwen_tts/core/models/configuration_qwen3_tts.py:22-68](), [qwen_tts/core/models/configuration_qwen3_tts.py:259-452]()

## Configuration Hierarchy

The configuration system follows a hierarchical structure where `Qwen3TTSConfig` serves as the root configuration class, delegating specialized configurations to sub-components:

```mermaid
graph TD
    Root["Qwen3TTSConfig<br/>(Root Configuration)"]
    
    Talker["Qwen3TTSTalkerConfig<br/>(Language Model Config)"]
    SpkEnc["Qwen3TTSSpeakerEncoderConfig<br/>(Speaker Encoder Config)"]
    
    CodePred["Qwen3TTSTalkerCodePredictorConfig<br/>(Code Predictor Config)"]
    
    Root -->|"talker_config"| Talker
    Root -->|"speaker_encoder_config"| SpkEnc
    Talker -->|"code_predictor_config"| CodePred
    
    subgraph "Root Level Parameters"
        RootParams["• tokenizer_type<br/>• tts_model_size<br/>• tts_model_type<br/>• im_start_token_id<br/>• im_end_token_id<br/>• tts_pad_token_id<br/>• tts_bos_token_id<br/>• tts_eos_token_id"]
    end
    
    subgraph "Talker Parameters"
        TalkerParams["• vocab_size<br/>• hidden_size (1024)<br/>• num_hidden_layers (20)<br/>• num_attention_heads (16)<br/>• num_key_value_heads (2)<br/>• num_code_groups (32)<br/>• text_hidden_size (2048)<br/>• codec_*_token_ids"]
    end
    
    subgraph "Speaker Encoder Parameters"
        SpkEncParams["• mel_dim (128)<br/>• enc_dim (1024)<br/>• enc_channels [512, 512, ...]<br/>• enc_kernel_sizes [5, 3, 3, ...]<br/>• enc_dilations [1, 2, 3, ...]<br/>• enc_attention_channels (128)<br/>• sample_rate (24000)"]
    end
    
    subgraph "Code Predictor Parameters"
        CodePredParams["• vocab_size (2048)<br/>• hidden_size (1024)<br/>• num_hidden_layers (5)<br/>• num_attention_heads (16)<br/>• num_code_groups (32)<br/>• max_position_embeddings"]
    end
    
    Root -.-> RootParams
    Talker -.-> TalkerParams
    SpkEnc -.-> SpkEncParams
    CodePred -.-> CodePredParams
```

**Configuration Class Hierarchy**

The configuration system is implemented using the `sub_configs` pattern from Hugging Face Transformers. Each configuration class inherits from `PretrainedConfig` and can be instantiated independently or as part of the parent configuration.

**Sources:** [qwen_tts/core/models/configuration_qwen3_tts.py:454-502](), [qwen_tts/core/models/configuration_qwen3_tts.py:259-452](), [qwen_tts/core/models/configuration_qwen3_tts.py:70-257](), [qwen_tts/core/models/configuration_qwen3_tts.py:22-68]()

### Configuration Loading Pattern

The configuration hierarchy uses nested initialization:

| Level | Class | Instantiation | Default Behavior |
|-------|-------|---------------|------------------|
| **Level 0** | `Qwen3TTSConfig` | `Qwen3TTSConfig(**kwargs)` | Creates sub-configs from dict or uses defaults |
| **Level 1** | `Qwen3TTSTalkerConfig` | Via `talker_config` parameter | Initialized with default values if None |
| **Level 1** | `Qwen3TTSSpeakerEncoderConfig` | Via `speaker_encoder_config` parameter | Initialized with default values if None |
| **Level 2** | `Qwen3TTSTalkerCodePredictorConfig` | Via `code_predictor_config` parameter | Initialized within TalkerConfig if None |

The configuration classes define the `sub_configs` class attribute to enable automatic nested configuration handling:

[qwen_tts/core/models/configuration_qwen3_tts.py:460-463]()
[qwen_tts/core/models/configuration_qwen3_tts.py:368-368]()

**Sources:** [qwen_tts/core/models/configuration_qwen3_tts.py:465-500](), [qwen_tts/core/models/configuration_qwen3_tts.py:370-452](), [qwen_tts/core/models/configuration_qwen3_tts.py:432-440]()

## Package Organization

The core architecture is organized into a modular package structure:

```mermaid
graph TB
    subgraph "qwen_tts Package"
        Init["__init__.py<br/>(Package Entry Point)"]
        
        subgraph "qwen_tts/core"
            CoreInit["core/__init__.py"]
            
            subgraph "models"
                ModelsInit["models/__init__.py"]
                ModelingFile["modeling_qwen3_tts.py"]
                ConfigFile["configuration_qwen3_tts.py"]
                ProcessingFile["processing_qwen3_tts.py"]
            end
            
            subgraph "tokenizer_12hz"
                Tok12HzConfig["configuration_qwen3_tts_tokenizer_v2.py"]
                Tok12HzModel["modeling_qwen3_tts_tokenizer_v2.py"]
            end
            
            subgraph "tokenizer_25hz"
                Tok25HzConfig["configuration_qwen3_tts_tokenizer_v1.py"]
                Tok25HzModel["modeling_qwen3_tts_tokenizer_v1.py"]
            end
        end
    end
    
    Init -.exports.-> ModelsInit
    Init -.exports.-> CoreInit
    
    CoreInit --> Tok12HzConfig
    CoreInit --> Tok12HzModel
    CoreInit --> Tok25HzConfig
    CoreInit --> Tok25HzModel
    
    ModelsInit --> ConfigFile
    ModelsInit --> ModelingFile
    ModelsInit --> ProcessingFile
    
    ConfigFile -.defines.-> Qwen3TTSConfig["Qwen3TTSConfig"]
    ModelingFile -.defines.-> ModelClass["Qwen3TTSForConditionalGeneration"]
    ProcessingFile -.defines.-> ProcessorClass["Qwen3TTSProcessor"]
    
    Tok12HzConfig -.defines.-> V2Config["Qwen3TTSTokenizerV2Config"]
    Tok12HzModel -.defines.-> V2Model["Qwen3TTSTokenizerV2Model"]
    
    Tok25HzConfig -.defines.-> V1Config["Qwen3TTSTokenizerV1Config"]
    Tok25HzModel -.defines.-> V1Model["Qwen3TTSTokenizerV1Model"]
```

**Package Structure and Exports**

The package follows a layered export pattern where the top-level `__init__.py` re-exports key classes from sub-modules. The `core/` directory contains the model implementations and two tokenizer variants. The `models/` sub-package contains the main TTS model, while separate directories house the 12Hz (V2, primary) and 25Hz (V1, legacy) tokenizer implementations.

**Sources:** [qwen_tts/core/__init__.py:16-19](), [qwen_tts/core/models/modeling_qwen3_tts.py:1000-1050]()

### Import Paths

The package provides both direct and convenient import paths:

| Component | Direct Import | Convenient Import |
|-----------|---------------|-------------------|
| Main Model | `from qwen_tts.core.models.modeling_qwen3_tts import Qwen3TTSForConditionalGeneration` | `from qwen_tts import Qwen3TTSModel` |
| Configuration | `from qwen_tts.core.models.configuration_qwen3_tts import Qwen3TTSConfig` | `from qwen_tts import Qwen3TTSConfig` |
| Processor | `from qwen_tts.core.models.processing_qwen3_tts import Qwen3TTSProcessor` | `from qwen_tts import Qwen3TTSProcessor` |
| Tokenizer V2 (12Hz) | `from qwen_tts.core.tokenizer_12hz.modeling_qwen3_tts_tokenizer_v2 import Qwen3TTSTokenizerV2Model` | `from qwen_tts import Qwen3TTSTokenizer` |
| Tokenizer V1 (25Hz) | `from qwen_tts.core.tokenizer_25hz.modeling_qwen3_tts_tokenizer_v1 import Qwen3TTSTokenizerV1Model` | Legacy path |

The convenient import paths alias `Qwen3TTSForConditionalGeneration` as `Qwen3TTSModel` and `Qwen3TTSTokenizerV2Model` as `Qwen3TTSTokenizer` for simpler user-facing APIs.

**Sources:** [qwen_tts/core/__init__.py:16-19](), [qwen_tts/core/models/modeling_qwen3_tts.py:1000-1050]()

## Architectural Patterns

### Transformer-Based Language Modeling

Both `Qwen3TTSTalker` and `Qwen3TTSTalkerCodePredictor` use transformer architectures based on the Qwen model family. Key architectural features include:

| Feature | Implementation | Configuration Parameter |
|---------|----------------|-------------------------|
| **Attention Mechanism** | Grouped Query Attention (GQA) | `num_key_value_heads` < `num_attention_heads` |
| **Position Encoding** | Rotary Position Embedding (RoPE) | `rope_theta`, `rope_scaling` |
| **Normalization** | RMSNorm | `rms_norm_eps` |
| **Activation** | SiLU (Swish) | `hidden_act` |
| **Sliding Window** | Optional local attention | `use_sliding_window`, `sliding_window`, `max_window_layers` |

**Sources:** [qwen_tts/core/models/configuration_qwen3_tts.py:187-256](), [qwen_tts/core/models/configuration_qwen3_tts.py:370-426]()

### Multi-Codebook Architecture

The system uses a multi-codebook approach where audio is represented as multiple parallel sequences of discrete codes:

- **Talker**: Generates coarse codes using a transformer language model with `num_code_groups=32` parallel codebooks
- **Code Predictor**: Generates fine-grained codes for higher quality audio reconstruction
- **Tokenizer**: Encodes/decodes between waveforms and multi-codebook representations

The `num_code_groups` parameter ([qwen_tts/core/models/configuration_qwen3_tts.py:391](), [qwen_tts/core/models/configuration_qwen3_tts.py:210](), [qwen_tts/core/models/configuration_qwen3_tts.py:440]()) defines how many parallel codebook sequences are processed simultaneously.

**Sources:** [qwen_tts/core/models/configuration_qwen3_tts.py:391](), [qwen_tts/core/models/configuration_qwen3_tts.py:210](), [qwen_tts/core/models/configuration_qwen3_tts.py:256]()

### Speaker Encoder Design

The speaker encoder uses ECAPA-TDNN (Emphasized Channel Attention, Propagation and Aggregation in Time Delay Neural Network) architecture for extracting speaker embeddings from mel-spectrograms:

```mermaid
graph LR
    Input["Mel Spectrogram<br/>(mel_dim=128)"]
    
    TDNN1["Initial TDNN<br/>(kernel=5, dilation=1)"]
    
    SERes2_1["SERes2NetBlock<br/>(kernel=3, dilation=2)"]
    SERes2_2["SERes2NetBlock<br/>(kernel=3, dilation=3)"]
    SERes2_3["SERes2NetBlock<br/>(kernel=3, dilation=4)"]
    
    Aggregate["Multi-layer Aggregation<br/>(kernel=1)"]
    
    Pool["Attentive Statistics Pooling<br/>(attention_channels=128)"]
    
    Output["Speaker Embedding<br/>(enc_dim=1024)"]
    
    Input --> TDNN1
    TDNN1 --> SERes2_1
    SERes2_1 --> SERes2_2
    SERes2_2 --> SERes2_3
    SERes2_3 --> Aggregate
    Aggregate --> Pool
    Pool --> Output
```

**ECAPA-TDNN Speaker Encoder Pipeline**

The speaker encoder processes mel-spectrograms through a series of time-delay neural network layers with squeeze-excitation blocks and Res2Net connections. Configuration parameters in `Qwen3TTSSpeakerEncoderConfig` ([qwen_tts/core/models/configuration_qwen3_tts.py:47-67]()) control the architecture: `enc_channels` defines output channels for each layer, `enc_kernel_sizes` and `enc_dilations` specify temporal receptive fields, and `enc_attention_channels` controls the attentive pooling mechanism.

**Sources:** [qwen_tts/core/models/modeling_qwen3_tts.py:95-176](), [qwen_tts/core/models/configuration_qwen3_tts.py:22-68]()

## Model Variants and Shared Architecture

All three model variants (Base, CustomVoice, VoiceDesign) share the same underlying architecture but differ in their configuration and usage patterns:

| Variant | Configuration Field | Value | Capability Difference |
|---------|---------------------|-------|----------------------|
| **Base** | `tts_model_type` | `"base"` | Voice cloning with reference audio, fine-tuning support |
| **CustomVoice** | `tts_model_type` | `"custom_voice"` | 9 premium speakers, instruction-based control |
| **VoiceDesign** | `tts_model_type` | `"voice_design"` | Natural language voice descriptions, creative voice generation |

The `tts_model_type` field ([qwen_tts/core/models/configuration_qwen3_tts.py:471]()) determines which generation method is exposed at the model API level, but the underlying architecture remains consistent across all variants.

**Sources:** [qwen_tts/core/models/configuration_qwen3_tts.py:465-500]()

---

# Page: Model Components

# Model Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwen_tts/core/models/__init__.py](qwen_tts/core/models/__init__.py)
- [qwen_tts/core/models/configuration_qwen3_tts.py](qwen_tts/core/models/configuration_qwen3_tts.py)
- [qwen_tts/core/models/modeling_qwen3_tts.py](qwen_tts/core/models/modeling_qwen3_tts.py)
- [qwen_tts/core/models/processing_qwen3_tts.py](qwen_tts/core/models/processing_qwen3_tts.py)

</details>



This page provides a detailed technical deep dive into the architecture of `Qwen3TTSForConditionalGeneration` [qwen_tts/core/models/modeling_qwen3_tts.py:17](). It explains the three primary modules—the **Talker** (multi-codebook language model), the **Code Predictor** (hierarchical audio code generator), and the **Speaker Encoder** (ECAPA-TDNN-based voice embedding extractor)—along with their implementation details and data flow.

---

## Component Architecture Overview

The `Qwen3TTSForConditionalGeneration` model is a composite architecture designed to transform text and reference audio into discrete audio codes. It is governed by `Qwen3TTSConfig` [qwen_tts/core/models/configuration_qwen3_tts.py:454-502](), which manages the sub-configurations for each module.

### High-Level Component Structure

```mermaid
graph TB
    subgraph "Qwen3TTSForConditionalGeneration [modeling_qwen3_tts.py:17]"
        Config["Qwen3TTSConfig [configuration_qwen3_tts.py:454]"]
        
        subgraph "Talker Module [modeling_qwen3_tts.py:1255]"
            TalkerConfig["Qwen3TTSTalkerConfig [configuration_qwen3_tts.py:259]"]
            Talker["Qwen3TTSTalker [modeling_qwen3_tts.py:1255]"]
            
            subgraph "Code Predictor Sub-module [modeling_qwen3_tts.py:917]"
                CPConfig["Qwen3TTSTalkerCodePredictorConfig [configuration_qwen3_tts.py:70]"]
                CP["Qwen3TTSTalkerCodePredictor [modeling_qwen3_tts.py:917]"]
            end
        end
        
        subgraph "Speaker Encoder Module [modeling_qwen3_tts.py:321]"
            SEConfig["Qwen3TTSSpeakerEncoderConfig [configuration_qwen3_tts.py:22]"]
            SE["Qwen3TTSSpeakerEncoder [modeling_qwen3_tts.py:321]"]
        end
    end
    
    Config --> TalkerConfig
    Config --> SEConfig
    TalkerConfig --> CPConfig
    
    TalkerConfig -."configures" .-> Talker
    CPConfig -. "configures" .-> CP
    SEConfig -. "configures" .-> SE
    
    Talker --> CP
```

**Sources:** [qwen_tts/core/models/modeling_qwen3_tts.py:17-1300](), [qwen_tts/core/models/configuration_qwen3_tts.py:1-503]()

| Component | Class Name | Primary Role |
|-----------|------------|--------------|
| **Talker** | `Qwen3TTSTalker` | Multi-codebook language model processing text and speaker embeddings [qwen_tts/core/models/modeling_qwen3_tts.py:1255](). |
| **Code Predictor** | `Qwen3TTSTalkerCodePredictor` | Transformer-based sub-component predicting 32 parallel audio code groups [qwen_tts/core/models/modeling_qwen3_tts.py:917](). |
| **Speaker Encoder** | `Qwen3TTSSpeakerEncoder` | ECAPA-TDNN network extracting speaker embeddings from mel-spectrograms [qwen_tts/core/models/modeling_qwen3_tts.py:321](). |

---

## Speaker Encoder (ECAPA-TDNN)

The `Qwen3TTSSpeakerEncoder` [qwen_tts/core/models/modeling_qwen3_tts.py:321]() is responsible for voice cloning. It processes mel-spectrograms to produce a fixed-length speaker embedding.

### Architecture Details
The encoder follows the ECAPA-TDNN architecture, utilizing:
1.  **Initial TDNN:** A `TimeDelayNetBlock` [qwen_tts/core/models/modeling_qwen3_tts.py:339]() with a kernel size of 5.
2.  **SE-Res2Net Blocks:** Three `SqueezeExcitationRes2NetBlock` layers [qwen_tts/core/models/modeling_qwen3_tts.py:349-363]() with dilated convolutions (dilations: 2, 3, 4).
3.  **Feature Aggregation:** Concatenates outputs from all Res2Net blocks followed by a 1x1 TDNN [qwen_tts/core/models/modeling_qwen3_tts.py:365]().
4.  **Attentive Statistics Pooling:** `AttentiveStatisticsPooling` [qwen_tts/core/models/modeling_qwen3_tts.py:159]() calculates channel-wise mean and standard deviation weighted by attention [qwen_tts/core/models/modeling_qwen3_tts.py:374]().

### Data Flow: Audio to Embedding

```mermaid
graph LR
    Input["Mel Spectrogram [batch, 128, time]"]
    
    subgraph "Qwen3TTSSpeakerEncoder [modeling_qwen3_tts.py:321]"
        TDNN1["TimeDelayNetBlock [modeling_qwen3_tts.py:339]"]
        SERes2["SqueezeExcitationRes2NetBlock x3 [modeling_qwen3_tts.py:349]"]
        Agg["TDNN Aggregation [modeling_qwen3_tts.py:365]"]
        Pool["AttentiveStatisticsPooling [modeling_qwen3_tts.py:374]"]
        Proj["Linear Projection [modeling_qwen3_tts.py:382]"]
    end
    
    Output["Speaker Embedding [batch, 1024]"]
    
    Input --> TDNN1 --> SERes2 --> Agg --> Pool --> Proj --> Output
```

**Sources:** [qwen_tts/core/models/modeling_qwen3_tts.py:321-410](), [qwen_tts/core/models/configuration_qwen3_tts.py:22-68]()

---

## Talker Module

The `Qwen3TTSTalker` [qwen_tts/core/models/modeling_qwen3_tts.py:1255]() is the core LLM of the system. It is a decoder-only Transformer that models the relationship between text tokens, speaker embeddings, and the resulting audio hidden states.

### Key Characteristics
-   **Multi-Modal Input:** Combines text embeddings, speaker embeddings (via `speaker_project` [qwen_tts/core/models/modeling_qwen3_tts.py:1287]()), and audio prompt embeddings.
-   **Dual-Track Logic:** Manages "thinking" tokens and "codec" tokens to allow the model to reason before generating speech [qwen_tts/core/models/modeling_qwen3_tts.py:1255]().
-   **Rotary Positional Embeddings (RoPE):** Uses `Qwen2RotaryEmbedding` for long-context stability [qwen_tts/core/models/modeling_qwen3_tts.py:1278]().

### Data Flow: Natural Language to Code Entity Space

```mermaid
graph TD
    subgraph "Natural Language Space"
        Text["Input Text Tokens"]
        SpkID["Speaker ID / Ref Audio"]
    end

    subgraph "Qwen3TTSTalker [modeling_qwen3_tts.py:1255]"
        Embed["embed_tokens [modeling_qwen3_tts.py:1270]"]
        SpkProj["speaker_project [modeling_qwen3_tts.py:1287]"]
        Layers["Qwen2DecoderLayer x20 [modeling_qwen3_tts.py:1273]"]
    end

    subgraph "Code Entity Space"
        Hiddens["Hidden States [batch, seq, 1024]"]
    end

    Text --> Embed
    SpkID --> SpkProj
    Embed --> Layers
    SpkProj --> Layers
    Layers --> Hiddens
```

**Sources:** [qwen_tts/core/models/modeling_qwen3_tts.py:1255-1350](), [qwen_tts/core/models/configuration_qwen3_tts.py:259-452]()

---

## Code Predictor

The `Qwen3TTSTalkerCodePredictor` [qwen_tts/core/models/modeling_qwen3_tts.py:917]() is a specialized sub-module that converts the Talker's hidden states into 32 parallel groups of audio codes.

### Implementation Details
-   **Transformer Backbone:** A small 5-layer Transformer [qwen_tts/core/models/modeling_qwen3_tts.py:935]() that refines the Talker's output.
-   **Parallel Heads:** Uses `nn.ModuleList` of 32 `nn.Linear` layers [qwen_tts/core/models/modeling_qwen3_tts.py:946]() to predict codes for each codebook level simultaneously.
-   **Code Grouping:** Each group corresponds to a level of acoustic detail, from semantic (Group 0) to fine-grained acoustic (Group 31) [qwen_tts/core/models/configuration_qwen3_tts.py:210-256]().

### Code Generation Diagram

```mermaid
graph TB
    subgraph "Qwen3TTSTalker Output"
        H["Hidden States [modeling_qwen3_tts.py:1348]"]
    end

    subgraph "Qwen3TTSTalkerCodePredictor [modeling_qwen3_tts.py:917]"
        CPLayers["Transformer Layers [modeling_qwen3_tts.py:935]"]
        CPNorm["RMSNorm [modeling_qwen3_tts.py:944]"]
        subgraph "Prediction Heads [modeling_qwen3_tts.py:946]"
            Head0["Linear Head 0"]
            HeadN["Linear Head 1-31"]
        end
    end

    subgraph "Audio Code Output"
        Codes["32x Parallel Audio Codes"]
    end

    H --> CPLayers --> CPNorm
    CPNorm --> Head0
    CPNorm --> HeadN
    Head0 --> Codes
    HeadN --> Codes
```

**Sources:** [qwen_tts/core/models/modeling_qwen3_tts.py:917-1050](), [qwen_tts/core/models/configuration_qwen3_tts.py:70-257]()

---

## Component Interaction in Generation

The `Qwen3TTSForConditionalGeneration.forward` method [qwen_tts/core/models/modeling_qwen3_tts.py:1414]() orchestrates these components:

1.  **Embedding Extraction:** If `speaker_values` are provided, they are passed through `speaker_encoder` [qwen_tts/core/models/modeling_qwen3_tts.py:1447]().
2.  **Talker Processing:** The `talker` processes input IDs and speaker embeddings to generate latent representations [qwen_tts/core/models/modeling_qwen3_tts.py:1463]().
3.  **Code Prediction:** The resulting hidden states are passed to the `code_predictor` within the talker to generate the final logits for all 32 codebooks [qwen_tts/core/models/modeling_qwen3_tts.py:1348]().

**Sources:** [qwen_tts/core/models/modeling_qwen3_tts.py:1414-1500]()

---

# Page: Tokenizer System

# Tokenizer System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwen_tts/core/tokenizer_12hz/configuration_qwen3_tts_tokenizer_v2.py](qwen_tts/core/tokenizer_12hz/configuration_qwen3_tts_tokenizer_v2.py)
- [qwen_tts/core/tokenizer_12hz/modeling_qwen3_tts_tokenizer_v2.py](qwen_tts/core/tokenizer_12hz/modeling_qwen3_tts_tokenizer_v2.py)
- [qwen_tts/core/tokenizer_25hz/configuration_qwen3_tts_tokenizer_v1.py](qwen_tts/core/tokenizer_25hz/configuration_qwen3_tts_tokenizer_v1.py)
- [qwen_tts/core/tokenizer_25hz/modeling_qwen3_tts_tokenizer_v1.py](qwen_tts/core/tokenizer_25hz/modeling_qwen3_tts_tokenizer_v1.py)
- [qwen_tts/core/tokenizer_25hz/vq/assets/mel_filters.npz](qwen_tts/core/tokenizer_25hz/vq/assets/mel_filters.npz)
- [qwen_tts/core/tokenizer_25hz/vq/core_vq.py](qwen_tts/core/tokenizer_25hz/vq/core_vq.py)
- [qwen_tts/core/tokenizer_25hz/vq/speech_vq.py](qwen_tts/core/tokenizer_25hz/vq/speech_vq.py)
- [qwen_tts/core/tokenizer_25hz/vq/whisper_encoder.py](qwen_tts/core/tokenizer_25hz/vq/whisper_encoder.py)

</details>



## Purpose and Scope

The Tokenizer System provides audio encoding and decoding capabilities for Qwen3-TTS. It converts raw audio waveforms into discrete token sequences (`audio_codes`) and reconstructs audio from those codes. This system is fundamental to all Qwen3-TTS operations, enabling efficient acoustic compression, transport, and generation.

This document covers the architecture, implementation details, and technical specifications of the two primary tokenizer versions: **12Hz (V2)** and **25Hz (V1)**.

## System Architecture

The Tokenizer System comprises two main variants with a unified interface. The **12Hz variant (V2)** is the primary tokenizer used by current Qwen3-TTS models, while the **25Hz variant (V1)** serves specific research and high-temporal-resolution use cases.

### High-Level Class Relationships

The following diagram bridges the natural language concepts of "Encoding" and "Decoding" to the specific classes and configurations in the codebase.

```mermaid
graph TB
    subgraph "Natural Language Space"
        Input["Raw Audio Input<br/>(Wav/Numpy/URL)"]
        Output["Reconstructed Audio"]
    end

    subgraph "Code Entity Space (V2 - 12Hz)"
        V2Model["Qwen3TTSTokenizerV2Model"]
        V2Config["Qwen3TTSTokenizerV2Config"]
        V2Enc["MimiModel (Encoder)"]
        V2Dec["Qwen3TTSTokenizerV2DecoderPreTrainedModel"]
        
        V2Model -.->|"configured by"| V2Config
        V2Model -->|"uses"| V2Enc
        V2Model -->|"uses"| V2Dec
    end

    subgraph "Code Entity Space (V1 - 25Hz)"
        V1Model["Qwen3TTSTokenizerV1Model"]
        V1Enc["WhisperEncoderVQ"]
        V1Dec["Qwen3TTSTokenizerV1DecoderPreTrainedModel"]
        
        V1Model -->|"uses"| V1Enc
        V1Model -->|"uses"| V1Dec
    end

    Input --> V2Model
    Input --> V1Model
    V2Model --> Output
    V1Model --> Output
```

**Sources**: [qwen_tts/core/tokenizer_12hz/modeling_qwen3_tts_tokenizer_v2.py:148-156](), [qwen_tts/core/tokenizer_12hz/configuration_qwen3_tts_tokenizer_v2.py:124-142](), [qwen_tts/core/tokenizer_25hz/modeling_qwen3_tts_tokenizer_v1.py:88-96]()

## 12Hz Tokenizer (V2)

The V2 tokenizer is the standard for Qwen3-TTS, operating at 12.5Hz (one frame every 80ms). It utilizes a `MimiModel` for encoding and a custom causal transformer-based decoder for high-fidelity reconstruction.

### V2 Architecture Detail

```mermaid
sequenceDiagram
    participant Wave as Waveform [Batch, Time]
    participant Mimi as MimiModel (Encoder)
    participant Quant as Vector Quantizer (16 levels)
    participant Dec as Qwen3TTSTokenizerV2Decoder
    participant Out as Audio [24kHz]

    Wave->>Mimi: Input signal
    Mimi->>Quant: Latent features
    Quant->>Dec: audio_codes [Batch, 16, T/1920]
    Note over Quant,Dec: 2048 entries per codebook
    Dec->>Out: Transposed Conv Upsampling
```

**Sources**: [qwen_tts/core/tokenizer_12hz/modeling_qwen3_tts_tokenizer_v2.py:52-61](), [qwen_tts/core/tokenizer_12hz/configuration_qwen3_tts_tokenizer_v2.py:72-94]()

### Key Implementation Components (V2)
- **Causal Convolution**: The decoder uses `Qwen3TTSTokenizerV2CausalConvNet` to ensure streaming compatibility [qwen_tts/core/tokenizer_12hz/modeling_qwen3_tts_tokenizer_v2.py:159-182]().
- **Sliding Window Attention**: Implemented via `create_sliding_window_causal_mask` to handle long sequences efficiently [qwen_tts/core/tokenizer_12hz/modeling_qwen3_tts_tokenizer_v2.py:32-33]().
- **Upsampling**: Uses a series of transposed convolutions defined by `upsample_rates` (default: 8, 5, 4, 3) and `upsampling_ratios` (2, 2) to reach 24kHz [qwen_tts/core/tokenizer_12hz/configuration_qwen3_tts_tokenizer_v2.py:89-91]().

## 25Hz Tokenizer (V1)

The V1 tokenizer operates at 25Hz (one frame every 40ms). It is characterized by a `WhisperEncoderVQ` and a more complex decoding pipeline involving Diffusion Transformers (DiT) or BigVGAN.

### V1 Data Flow and Code Entities

```mermaid
flowchart TD
    subgraph "Encoding Path"
        Aud["Audio Waveform"] --> Mel["log_mel_spectrogram"]
        Mel --> WEnc["WhisperEncoderVQ"]
        WEnc --> VQ["DistributedGroupResidualVectorQuantization"]
        VQ --> Codes["audio_codes"]
    end

    subgraph "Decoding Path"
        Codes --> DiT["Qwen3TTSTokenizerV1DecoderDiT"]
        DiT --> BigV["Qwen3TTSTokenizerV1DecoderBigVGAN"]
        BigV --> FinalAud["Output Audio"]
    end

    subgraph "Auxiliary Features"
        Aud --> XVec["XVectorExtractor"]
        XVec --> XV["xvectors"]
    end
```

**Sources**: [qwen_tts/core/tokenizer_25hz/modeling_qwen3_tts_tokenizer_v1.py:32-41](), [qwen_tts/core/tokenizer_25hz/vq/whisper_encoder.py:62-107](), [qwen_tts/core/tokenizer_25hz/vq/speech_vq.py:118-125]()

### Key Implementation Components (V1)
- **Vector Quantization**: Uses `EuclideanCodebook` with EMA (Exponential Moving Average) for codebook updates [qwen_tts/core/tokenizer_25hz/vq/core_vq.py:113-150]().
- **Speaker Embeddings**: Includes an `XVectorExtractor` that uses ONNX runtime to extract speaker-specific vectors for voice cloning [qwen_tts/core/tokenizer_25hz/vq/speech_vq.py:118-140]().
- **DiT Decoder**: A Diffusion Transformer `Qwen3TTSTokenizerV1DecoderDiT` handles the mapping from discrete tokens back to mel-spectrogram space [qwen_tts/core/tokenizer_25hz/configuration_qwen3_tts_tokenizer_v1.py:24-67]().

## Technical Specifications Comparison

| Feature | 12Hz V2 (Standard) | 25Hz V1 (High-Res) |
| :--- | :--- | :--- |
| **Frame Rate** | 12.5 Hz (80ms/frame) | 25 Hz (40ms/frame) |
| **Codebooks** | 16 | Variable (Configurable) |
| **Vocab Size** | 2048 per codebook | 32768 per codebook |
| **Architecture** | Mimi + Causal Transformer | Whisper-VQ + DiT/BigVGAN |
| **Output Rate** | 24,000 Hz | 16,000 Hz / 24,000 Hz |
| **Primary Use** | Production TTS, Streaming | Research, Fine-grained Control |

**Sources**: [qwen_tts/core/tokenizer_12hz/configuration_qwen3_tts_tokenizer_v2.py:147-152](), [qwen_tts/core/tokenizer_25hz/configuration_qwen3_tts_tokenizer_v1.py:69-87]()

## Encoding/Decoding Process

### Encoding
The encoding process converts audio into a `ModelOutput` object containing discrete codes.

1. **Preprocessing**: Audio is resampled and converted to log-mel spectrograms (for V1) or raw frames (for V2).
2. **Feature Extraction**: The encoder (Mimi or Whisper) extracts latent representations.
3. **Quantization**: Latents are mapped to the nearest entries in the `EuclideanCodebook` [qwen_tts/core/tokenizer_25hz/vq/core_vq.py:186-194]().

### Decoding
The decoding process reconstructs the waveform from discrete codes.

1. **Dequantization**: Indices are used to look up vectors in the codebook [qwen_tts/core/tokenizer_25hz/vq/core_vq.py:196-198]().
2. **Synthesis**:
    - **V2**: A causal transformer and transposed convolutions reconstruct the signal [qwen_tts/core/tokenizer_12hz/modeling_qwen3_tts_tokenizer_v2.py:148-150]().
    - **V1**: Codes are passed through a DiT to generate mel-spectrograms, followed by BigVGAN for waveform generation [qwen_tts/core/tokenizer_25hz/configuration_qwen3_tts_tokenizer_v1.py:124-142]().

**Sources**: [qwen_tts/core/tokenizer_12hz/modeling_qwen3_tts_tokenizer_v2.py:54-72](), [qwen_tts/core/tokenizer_25hz/modeling_qwen3_tts_tokenizer_v1.py:48-73]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [qwen_tts/core/models/configuration_qwen3_tts.py](qwen_tts/core/models/configuration_qwen3_tts.py)
- [qwen_tts/core/models/processing_qwen3_tts.py](qwen_tts/core/models/processing_qwen3_tts.py)

</details>



## Purpose and Scope

This document describes the Qwen3-TTS configuration system, covering package-level configuration, model architecture configurations, and generation parameters. The configuration system defines how the package is distributed, how model components are initialized, and how inference behavior is controlled.

For information about loading and using models via the high-level API, see [Loading Models](#5.1). For details on the model architecture components themselves, see [Model Components](#3.1).

---

## Package Configuration

The package is configured via `pyproject.toml`, which defines distribution metadata, dependencies, and entry points.

### Package Metadata

The package is distributed as `qwen-tts` version `0.1.1` with Python 3.9+ support:

| Property | Value |
|----------|-------|
| Package Name | `qwen-tts` |
| Version | `0.1.1` |
| Python Requirement | `>=3.9` |
| License | Apache-2.0 |
| Build System | setuptools |

**Sources:** [pyproject.toml:5-20]()

### Core Dependencies

The package requires specific versions of key dependencies:

| Dependency | Version | Purpose |
|------------|---------|---------|
| `transformers` | `4.57.3` | Model architecture and training utilities |
| `accelerate` | `1.12.0` | Multi-device training and inference |
| `gradio` | (latest) | Web UI framework |
| `librosa` | (latest) | Audio processing |
| `torchaudio` | (latest) | Audio I/O and transformations |
| `soundfile` | (latest) | Audio file reading/writing |
| `sox` | (latest) | Audio effects and processing |
| `onnxruntime` | (latest) | Speaker encoder inference |
| `einops` | (latest) | Tensor operations |

**Sources:** [pyproject.toml:22-32]()

### CLI Entry Points

The package exposes one command-line tool:

```
qwen-tts-demo = "qwen_tts.cli.demo:main"
```

This entry point launches the Gradio web demo interface. See [CLI and Web Demo](#7) for usage details.

**Sources:** [pyproject.toml:38-39]()

---

## Model Configuration Architecture

The Qwen3-TTS configuration system uses a hierarchical structure with multiple specialized configuration classes that compose together to define the complete model architecture.

### Configuration Class Hierarchy

```mermaid
graph TB
    subgraph "Main Configuration"
        Qwen3TTSConfig["Qwen3TTSConfig<br/>(Main Model Config)"]
    end
    
    subgraph "Component Configurations"
        TalkerConfig["Qwen3TTSTalkerConfig<br/>(Talker Model)"]
        SpeakerConfig["Qwen3TTSSpeakerEncoderConfig<br/>(Speaker Encoder)"]
        PredictorConfig["Qwen3TTSTalkerCodePredictorConfig<br/>(Code Predictor)"]
    end
    
    subgraph "Model Variant Settings"
        ModelType["tts_model_type<br/>'base' | 'custom_voice' | 'voice_design'"]
        ModelSize["tts_model_size<br/>'0.6B' | '1.7B'"]
        TokenizerType["tokenizer_type<br/>'v1' | 'v2'"]
    end
    
    subgraph "Token Definitions"
        TokenIDs["Special Token IDs<br/>tts_bos_token_id<br/>tts_eos_token_id<br/>tts_pad_token_id"]
    end
    
    subgraph "Talker Sub-Config"
        TalkerVocab["vocab_size<br/>text_vocab_size"]
        TalkerEmbed["hidden_size<br/>text_hidden_size"]
        TalkerLayers["num_hidden_layers<br/>num_attention_heads"]
        CodecIDs["codec_bos_id<br/>codec_eos_token_id<br/>codec_pad_id<br/>codec_think_id"]
        SpeakerIDs["spk_id: dict<br/>codec_language_id: dict<br/>spk_is_dialect: dict"]
    end
    
    Qwen3TTSConfig --> TalkerConfig
    Qwen3TTSConfig --> SpeakerConfig
    Qwen3TTSConfig --> ModelType
    Qwen3TTSConfig --> ModelSize
    Qwen3TTSConfig --> TokenizerType
    Qwen3TTSConfig --> TokenIDs
    
    TalkerConfig --> PredictorConfig
    TalkerConfig --> TalkerVocab
    TalkerConfig --> TalkerEmbed
    TalkerConfig --> TalkerLayers
    TalkerConfig --> CodecIDs
    TalkerConfig --> SpeakerIDs
```

**Sources:** [qwen_tts/core/models/configuration_qwen3_tts.py:22-46](), [qwen_tts/core/models/configuration_qwen3_tts.py:70-125]()

### Configuration Components

#### Qwen3TTSSpeakerEncoderConfig

Configuration for the ECAPA-TDNN speaker encoder used in Base models:

| Attribute | Type | Default | Description |
|-----------|------|---------|-------------|
| `mel_dim` | `int` | `128` | Number of mel spectrogram bins |
| `enc_dim` | `int` | `1024` | Output speaker embedding dimension |
| `enc_channels` | `list[int]` | `[512, 512, 512, 512, 1536]` | Channel dimensions for encoder layers |
| `enc_kernel_sizes` | `list[int]` | `[5, 3, 3, 3, 1]` | Kernel sizes for each encoder layer |
| `enc_dilations` | `list[int]` | `[1, 2, 3, 4, 1]` | Dilation rates for each encoder layer |
| `enc_attention_channels` | `int` | `128` | Attention pooling channel dimension |
| `enc_res2net_scale` | `int` | `8` | Scale parameter for Res2Net blocks |
| `enc_se_channels` | `int` | `128` | Squeeze-excitation channel dimension |
| `sample_rate` | `int` | `24000` | Expected audio sample rate |

**Sources:** [qwen_tts/core/models/configuration_qwen3_tts.py:47-67]()

#### Qwen3TTSTalkerCodePredictorConfig

Configuration for the transformer-based code predictor that generates codebooks 2-16:

| Attribute | Type | Default | Description |
|-----------|------|---------|-------------|
| `vocab_size` | `int` | `151936` | Codec vocabulary size |
| `hidden_size` | `int` | `4096` | Hidden dimension for representations |
| `num_hidden_layers` | `int` | `32` | Number of transformer layers |
| `num_attention_heads` | `int` | `32` | Number of attention heads |
| `num_key_value_heads` | `int` | `32` | Number of KV heads (for GQA) |
| `intermediate_size` | `int` | `22016` | MLP intermediate dimension |
| `max_position_embeddings` | `int` | `32768` | Maximum sequence length |
| `rope_theta` | `float` | `10000.0` | Base period of RoPE embeddings |

**Sources:** [qwen_tts/core/models/configuration_qwen3_tts.py:79-114]()

#### Qwen3TTSProcessor Configuration

The `Qwen3TTSProcessor` manages the text tokenization and formatting. It uses a default keyword argument structure to ensure consistent text processing.

| Attribute | Value |
|-----------|-------|
| `padding` | `False` |
| `padding_side` | `"left"` |
| `tokenizer_class` | `("Qwen2Tokenizer", "Qwen2TokenizerFast")` |

**Sources:** [qwen_tts/core/models/processing_qwen3_tts.py:19-39]()

---

## Generation Parameters

Generation parameters control inference behavior and sampling strategy. The system supports parameters for the main talker and the code predictor.

### Parameter Categories

```mermaid
graph TB
    subgraph "Generation Control"
        MaxTokens["max_new_tokens<br/>Maximum sequence length"]
        EOS["eos_token_id<br/>Early stopping token"]
    end
    
    subgraph "Main Talker Sampling"
        DoSample["do_sample<br/>Enable/disable sampling"]
        TopK["top_k<br/>Top-k filtering"]
        TopP["top_p<br/>Nucleus sampling threshold"]
        Temp["temperature<br/>Logit scaling"]
    end
    
    subgraph "Sub-Talker Sampling"
        SubSample["subtalker_dosample<br/>Enable/disable sampling"]
        SubTopK["subtalker_top_k<br/>Top-k filtering"]
        SubTopP["subtalker_top_p<br/>Nucleus sampling"]
        SubTemp["subtalker_temperature<br/>Logit scaling"]
    end
    
    subgraph "Mode Selection"
        StreamMode["non_streaming_mode<br/>Prefill all text vs stream"]
    end
    
    MaxTokens --> TalkerGeneration["Talker Generation<br/>First codebook"]
    EOS --> TalkerGeneration
    
    DoSample --> TalkerGeneration
    TopK --> TalkerGeneration
    TopP --> TalkerGeneration
    Temp --> TalkerGeneration
    
    SubSample --> PredictorGeneration["Code Predictor Generation<br/>Codebooks 2-16"]
    SubTopK --> PredictorGeneration
    SubTopP --> PredictorGeneration
    SubTemp --> PredictorGeneration
    
    StreamMode --> TalkerGeneration
```

### Processor Execution Flow

The `Qwen3TTSProcessor` handles the conversion of natural language strings into model-ready features.

```mermaid
graph LR
    Input["Raw Text String"]
    Processor["Qwen3TTSProcessor.__call__"]
    MergeKwargs["_merge_kwargs<br/>(Qwen3TTSProcessorKwargs)"]
    Tokenizer["Qwen2TokenizerFast"]
    Output["BatchFeature"]

    Input --> Processor
    Processor --> MergeKwargs
    MergeKwargs --> Tokenizer
    Tokenizer --> Output
```

**Sources:** [qwen_tts/core/models/processing_qwen3_tts.py:46-75]()

---

## Configuration Loading and Processing

The `Qwen3TTSProcessor` acts as the interface between the raw input and the model's expected input format.

### Processor Methods

| Method | Role |
|--------|------|
| `__call__` | Prepares text for the model by forwarding to the tokenizer with merged kwargs. |
| `decode` | Forwards to `tokenizer.decode` to convert IDs back to text. |
| `batch_decode` | Forwards to `tokenizer.batch_decode` for processing multiple sequences. |
| `apply_chat_template` | Formats conversations using Jinja templates. |

**Sources:** [qwen_tts/core/models/processing_qwen3_tts.py:46-94]()

### Special Token Management

The processor identifies and manages specific input names required by the model:

```python
@property
def model_input_names(self):
    tokenizer_input_names = self.tokenizer.model_input_names
    return list(
        dict.fromkeys(
            tokenizer_input_names
        )
    )
```

**Sources:** [qwen_tts/core/models/processing_qwen3_tts.py:96-103]()

---

This configuration system provides a comprehensive framework for customizing model architecture, controlling generation behavior, and managing the package distribution. The hierarchical structure allows fine-grained control while maintaining sensible defaults.

---

# Page: Model Variants

# Model Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [finetuning/prepare_data.py](finetuning/prepare_data.py)
- [qwen_tts/inference/qwen3_tts_model.py](qwen_tts/inference/qwen3_tts_model.py)

</details>



This page documents the three model variants provided by Qwen3-TTS: **CustomVoice**, **VoiceDesign**, and **Base**. Each variant serves a distinct use case and exposes different generation capabilities through variant-specific API methods.

For detailed API usage of each variant, see [Voice Cloning API](#5.2), [Custom Voice Generation API](#5.3), and [Voice Design API](#5.4). For information on fine-tuning Base models to create custom speakers, see [Fine-tuning Guide](#6).

## Overview of Model Variants

Qwen3-TTS provides three model types that differ in their input requirements, generation modes, and intended use cases:

| Variant | Sizes Available | Primary Use Case | Input Requirements |
|---------|----------------|------------------|-------------------|
| **CustomVoice** | 0.6B, 1.7B | Speech generation with predefined premium speakers | Text + Speaker ID + Language |
| **VoiceDesign** | 1.7B | Voice creation from natural language descriptions | Text + Voice Description + Language |
| **Base** | 0.6B, 1.7B | Voice cloning from audio samples + Fine-tuning foundation | Text + Reference Audio/Embedding + Language |

All variants:
- Support 10 languages (Chinese, English, Japanese, Korean, German, French, Russian, Portuguese, Spanish, Italian) [README.md:50-50]()
- Support streaming generation via Dual-Track hybrid architecture [README.md:54-54]()
- Output 24kHz audio [README.md:52-52]()
- Use the same underlying `Qwen3TTSForConditionalGeneration` architecture [qwen_tts/inference/qwen3_tts_model.py:65-65]()

**Sources:** [README.md:73-79](), [README.md:50-56](), [qwen_tts/inference/qwen3_tts_model.py:54-68]()

## Model Variant Architecture

The following diagram maps high-level generation tasks to the specific `Qwen3TTSModel` methods and their internal logic.

### Natural Language to Code Entity Mapping
```mermaid
graph TB
    subgraph "Model Variant Decision"
        Config["Qwen3TTSConfig<br/>tts_model_type field"]
        
        Config -->|"custom_voice"| CustomVoice["CustomVoice Variant"]
        Config -->|"voice_design"| VoiceDesign["VoiceDesign Variant"]
        Config -->|"base"| Base["Base Variant"]
    end
    
    subgraph "CustomVoice Features"
        CV_API["Qwen3TTSModel.generate_custom_voice()"]
        CV_Input["Input: text + speaker + language + instruct*"]
        CV_Speakers["9 Premium Speakers<br/>Vivian, Serena, Uncle_Fu, etc."]
        CV_Embed["codec_embedding[speaker_id]<br/>Pretrained embeddings"]
        CV_Instruct["Instruction Control<br/>1.7B only"]
        
        CV_API --> CV_Input
        CV_Input --> CV_Speakers
        CV_Input --> CV_Instruct
        CV_Speakers --> CV_Embed
    end
    
    subgraph "VoiceDesign Features"
        VD_API["Qwen3TTSModel.generate_voice_design()"]
        VD_Input["Input: text + instruct + language"]
        VD_NL["Natural Language<br/>Voice Description"]
        VD_Creative["Creative Synthesis<br/>No Reference Audio"]
        
        VD_API --> VD_Input
        VD_Input --> VD_NL
        VD_Input --> VD_Creative
    end
    
    subgraph "Base Features"
        B_API["Qwen3TTSModel.generate_voice_clone()"]
        B_Create["create_voice_clone_prompt()"]
        B_Input["Input: text + ref_audio + ref_text"]
        B_ICL["ICL Mode<br/>ref_code + ref_text"]
        B_XVec["X-Vector Mode<br/>speaker_embedding only"]
        B_FT["Fine-tunable<br/>Create CustomVoice"]
        
        B_API --> B_Input
        B_Create --> B_Input
        B_Input --> B_ICL
        B_Input --> B_XVec
        Base --> B_FT
    end
    
    CustomVoice --> CV_API
    VoiceDesign --> VD_API
    Base --> B_API
    Base --> B_Create
```

**Sources:** [qwen_tts/inference/qwen3_tts_model.py:54-68](), [qwen_tts/inference/qwen3_tts_model.py:469-475](), [qwen_tts/inference/qwen3_tts_model.py:636-642](), [qwen_tts/inference/qwen3_tts_model.py:731-737]()

## Model Naming Convention

All released models follow a consistent naming pattern:

```
Qwen3-TTS-{tokenizer_hz}Hz-{size}B-{variant}
```

Where:
- `{tokenizer_hz}`: Tokenizer frame rate, currently `12` (V2 architecture) [README.md:20-20]()
- `{size}`: Model parameter count, either `0.6` or `1.7` [README.md:78-79]()
- `{variant}`: Model type, either `CustomVoice`, `VoiceDesign`, or `Base` [README.md:75-77]()

### Released Model Matrix

| Model Name | Tokenizer | Size | Variant | HuggingFace ID |
|------------|-----------|------|---------|----------------|
| Qwen3-TTS-12Hz-1.7B-CustomVoice | 12Hz (V2) | 1.7B | CustomVoice | `Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice` |
| Qwen3-TTS-12Hz-0.6B-CustomVoice | 12Hz (V2) | 0.6B | CustomVoice | `Qwen/Qwen3-TTS-12Hz-0.6B-CustomVoice` |
| Qwen3-TTS-12Hz-1.7B-VoiceDesign | 12Hz (V2) | 1.7B | VoiceDesign | `Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign` |
| Qwen3-TTS-12Hz-1.7B-Base | 12Hz (V2) | 1.7B | Base | `Qwen/Qwen3-TTS-12Hz-1.7B-Base` |
| Qwen3-TTS-12Hz-0.6B-Base | 12Hz (V2) | 0.6B | Base | `Qwen/Qwen3-TTS-12Hz-0.6B-Base` |

The model variant is determined at load time by the `tts_model_type` field in the model's `config.json`. This field controls which generation methods are available and how the model processes inputs.

**Sources:** [README.md:73-79](), [README.md:81-101](), [qwen_tts/inference/qwen3_tts_model.py:108-110]()

## Variant Detection and Validation

The `Qwen3TTSModel` wrapper validates model variant compatibility at generation time by checking the `tts_model_type` configuration field.

### Runtime Validation Logic
```mermaid
graph LR
    subgraph "Qwen3TTSModel Runtime Validation"
        GenCall["User calls generate method"]
        
        GenCall -->|"generate_custom_voice()"| CheckCV["Check: tts_model_type == 'custom_voice'"]
        GenCall -->|"generate_voice_design()"| CheckVD["Check: tts_model_type == 'voice_design'"]
        GenCall -->|"generate_voice_clone()"| CheckBase["Check: tts_model_type == 'base'"]
        
        CheckCV -->|"Match"| ProceedCV["Proceed with CustomVoice generation"]
        CheckCV -->|"Mismatch"| ErrorCV["ValueError: model does not support generate_custom_voice"]
        
        CheckVD -->|"Match"| ProceedVD["Proceed with VoiceDesign generation"]
        CheckVD -->|"Mismatch"| ErrorVD["ValueError: model does not support generate_voice_design"]
        
        CheckBase -->|"Match"| ProceedBase["Proceed with voice clone generation"]
        CheckBase -->|"Mismatch"| ErrorBase["ValueError: model does not support generate_voice_clone"]
    end
```

The validation logic is implemented in the respective generation methods:
- `generate_custom_voice()` validates at [qwen_tts/inference/qwen3_tts_model.py:788-794]()
- `generate_voice_design()` validates at [qwen_tts/inference/qwen3_tts_model.py:686-692]()
- `generate_voice_clone()` validates at [qwen_tts/inference/qwen3_tts_model.py:548-554]()

**Sources:** [qwen_tts/inference/qwen3_tts_model.py:788-794](), [qwen_tts/inference/qwen3_tts_model.py:686-692](), [qwen_tts/inference/qwen3_tts_model.py:548-554]()

## CustomVoice Variant

The CustomVoice variant provides speech generation with 9 predefined premium speaker voices. Each speaker has distinct characteristics optimized for specific languages and use cases.

### Key Characteristics

- **9 Premium Speakers:** Vivian, Serena, Uncle_Fu, Dylan, Eric, Ryan, Aiden, Ono_Anna, Sohee [README.md:188-199]()
- **Instruction Control:** 1.7B model supports optional natural language style instructions; 0.6B model does not support instructions [qwen_tts/inference/qwen3_tts_model.py:799-800]()
- **Speaker Embeddings:** Each speaker ID maps to a pretrained embedding in the model's `codec_embedding` layer.
- **Speaker Validation:** Runtime validation ensures requested speakers are supported via `get_supported_speakers()` [qwen_tts/inference/qwen3_tts_model.py:165-186]()

For details, see [CustomVoice Model](#4.2).

**Sources:** [README.md:188-199](), [qwen_tts/inference/qwen3_tts_model.py:799-800](), [qwen_tts/inference/qwen3_tts_model.py:165-186]()

## VoiceDesign Variant

The VoiceDesign variant enables voice creation from natural language descriptions without requiring reference audio. This variant is only available as a 1.7B model.

### Key Characteristics

- **Natural Language Voice Control:** Accepts free-form text descriptions of desired voice characteristics [README.md:55-55]()
- **Zero-Shot Voice Creation:** Generates voices without reference audio samples.
- **Creative Synthesis:** Interprets semantic attributes (age, gender, emotion, timbre, prosody).
- **Instruction Required:** Voice description (`instruct` parameter) is the primary control mechanism [qwen_tts/inference/qwen3_tts_model.py:636-642]()
- **1.7B Only:** This capability is exclusive to the larger model size [README.md:75-75]()

For details, see [VoiceDesign Model](#4.3).

**Sources:** [README.md:75-75](), [README.md:55-55](), [qwen_tts/inference/qwen3_tts_model.py:636-642]()

## Base Variant

The Base variant provides voice cloning capabilities from short reference audio samples and serves as the foundation for fine-tuning custom speaker models.

### Key Characteristics

- **Voice Cloning:** Clone voice characteristics from 3-second audio samples [README.md:77-77]()
- **Two Operation Modes:** ICL (In-Context Learning) and X-Vector-Only [qwen_tts/inference/qwen3_tts_model.py:449-450]()
- **Fine-tunable:** Can be trained on custom data to create CustomVoice models [README.md:77-77]()
- **Prompt Reusability:** `create_voice_clone_prompt()` enables efficient batch generation [qwen_tts/inference/qwen3_tts_model.py:356-362]()
- **No Instruction Control:** Unlike CustomVoice 1.7B and VoiceDesign, Base models do not support instruction text.

### ICL Mode vs X-Vector Mode

| Aspect | ICL Mode (`x_vector_only_mode=False`) | X-Vector Mode (`x_vector_only_mode=True`) |
|--------|----------------------------------------|-------------------------------------------|
| **Reference Audio** | Required | Required |
| **Reference Text** | Required (transcript of reference audio) | Not required |
| **Conditioning** | In-context learning with codes + text + embedding | Speaker embedding only |
| **Quality** | Higher quality, better timbre matching | Lower quality, reduced clone fidelity |

For details, see [Base Model - Voice Cloning](#4.1).

**Sources:** [qwen_tts/inference/qwen3_tts_model.py:356-458](), [qwen_tts/inference/qwen3_tts_model.py:449-450](), [README.md:77-77]()

## Model Selection Decision Tree

```mermaid
graph TD
    Start["Select Model Variant"]
    
    Start --> Q1["Do you need predefined<br/>professional speaker voices?"]
    Q1 -->|"Yes"| Q2["Do you need instruction control<br/>over tone/emotion?"]
    Q1 -->|"No"| Q3["Do you have reference audio<br/>for voice cloning?"]
    
    Q2 -->|"Yes"| CV17["CustomVoice 1.7B<br/>9 speakers + instruct"]
    Q2 -->|"No"| Q4["What model size?"]
    Q4 -->|"Smaller"| CV06["CustomVoice 0.6B<br/>9 speakers, no instruct"]
    Q4 -->|"Larger"| CV17
    
    Q3 -->|"Yes"| Q5["Which clone mode?"]
    Q3 -->|"No"| Q6["Can you describe voice<br/>in natural language?"]
    
    Q5 -->|"ICL: ref_audio + ref_text"| Base["Base Model<br/>ICL mode<br/>x_vector_only_mode=False"]
    Q5 -->|"X-Vector: ref_audio only"| BaseXV["Base Model<br/>X-Vector mode<br/>x_vector_only_mode=True"]
    
    Q6 -->|"Yes"| VD["VoiceDesign 1.7B<br/>Natural language voice control"]
    Q6 -->|"No"| Q7["Do you want to fine-tune<br/>on custom speaker data?"]
    
    Q7 -->|"Yes"| BaseFT["Base Model<br/>Fine-tune → CustomVoice"]
    Q7 -->|"No"| Reconsider["Use CustomVoice<br/>or VoiceDesign"]
```

**Sources:** [README.md:73-79](), [README.md:188-199]()

---

# Page: Base Model - Voice Cloning

# Base Model - Voice Cloning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/test_model_12hz_base.py](examples/test_model_12hz_base.py)
- [finetuning/prepare_data.py](finetuning/prepare_data.py)
- [qwen_tts/inference/qwen3_tts_model.py](qwen_tts/inference/qwen3_tts_model.py)

</details>



## Purpose and Scope

This document covers the **Base model** variant of Qwen3-TTS (`Qwen3-TTS-12Hz-1.7B-Base` and `Qwen3-TTS-12Hz-0.6B-Base`), which specializes in **voice cloning** capabilities. The Base model enables rapid voice cloning from 3+ seconds of reference audio and serves as the foundation for fine-tuning custom single-speaker models. [README.md:77-79]().

For instruction-based voice control with premium speakers, see [CustomVoice Model](#4.2). For generating voices from natural language descriptions, see [VoiceDesign Model](#4.3). For fine-tuning procedures, see [Fine-tuning Guide](#6).

**Sources:** [README.md:77-79](), [qwen_tts/inference/qwen3_tts_model.py:54-68]()

---

## Overview

The Base model clones a speaker's voice characteristics from reference audio and synthesizes new content in that voice. It operates in two distinct modes:

- **ICL Mode (In-Context Learning)**: Uses both the reference audio codes and speaker embedding for high-quality cloning. [qwen_tts/inference/qwen3_tts_model.py:50]().
- **X-Vector Only Mode**: Uses only the speaker embedding, sacrificing some quality but eliminating the need for reference text transcription. [qwen_tts/inference/qwen3_tts_model.py:49]().

The Base model supports all 10 languages (Chinese, English, Japanese, Korean, German, French, Russian, Portuguese, Spanish, Italian) and can be used for fine-tuning (FT) other models. [README.md:77-79]().

**Sources:** [README.md:77-79](), [qwen_tts/inference/qwen3_tts_model.py:41-52](), [examples/test_model_12hz_base.py:91-105]()

---

## Operating Modes

### ICL Mode (In-Context Learning)

ICL mode is the **default and recommended** operating mode. It provides the highest cloning quality by incorporating both:
1. **Reference audio codes**: Discrete token representation of the reference audio. [qwen_tts/inference/qwen3_tts_model.py:47]().
2. **Speaker embedding**: X-vector extracted from the reference audio. [qwen_tts/inference/qwen3_tts_model.py:48]().

**Requirements:**
- Reference audio (3+ seconds recommended).
- Accurate transcription of the reference audio (`ref_text`). [qwen_tts/inference/qwen3_tts_model.py:51]().

**When to use:** When you have accurate transcripts and need the best cloning quality.

```python
wavs, sr = model.generate_voice_clone(
    text="Target text to synthesize",
    language="English",
    ref_audio="path/to/reference.wav",
    ref_text="Exact transcript of reference audio",
    x_vector_only_mode=False,  # ICL mode (default)
)
```

**Sources:** [qwen_tts/inference/qwen3_tts_model.py:41-52](), [examples/test_model_12hz_base.py:91-105]()

### X-Vector Only Mode

X-vector only mode uses **only the speaker embedding** without audio codes. This mode:
- Does not require `ref_text` transcription. [examples/test_model_12hz_base.py:101-102]().
- Provides faster prompt preparation.
- Results in **reduced cloning quality** compared to ICL mode.

**Requirements:**
- Reference audio only.

**When to use:** When transcripts are unavailable or when lower quality is acceptable for rapid prototyping.

```python
wavs, sr = model.generate_voice_clone(
    text="Target text to synthesize",
    language="English",
    ref_audio="path/to/reference.wav",
    ref_text=None,  # Not required
    x_vector_only_mode=True,
)
```

**Sources:** [qwen_tts/inference/qwen3_tts_model.py:49](), [examples/test_model_12hz_base.py:91-105]()

---

## API Reference

### generate_voice_clone

The primary method for voice cloning synthesis. Accepts both direct reference audio parameters and pre-built prompt items. [qwen_tts/inference/qwen3_tts_model.py:61]().

**Key Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `text` | `str` or `List[str]` | Target text(s) to synthesize |
| `language` | `str` or `List[str]` | Target language(s), or `"Auto"` for automatic detection |
| `ref_audio` | `AudioLike` | Reference audio as file path, URL, base64 string, or `(numpy_array, sample_rate)` |
| `ref_text` | `str` or `List[str]` | Transcript of reference audio (required unless `x_vector_only_mode=True`) |
| `x_vector_only_mode` | `bool` or `List[bool]` | Whether to use x-vector only mode (default: `False`) |
| `voice_clone_prompt` | `VoiceClonePromptItem` | Pre-built prompt(s) from `create_voice_clone_prompt` |
| `**generation_kwargs` | | Standard parameters: `max_new_tokens`, `temperature`, `top_k`, `top_p`, etc. |

**Returns:** `Tuple[List[np.ndarray], int]` - List of waveforms and sample rate. [qwen_tts/inference/qwen3_tts_model.py:62]().

**Sources:** [qwen_tts/inference/qwen3_tts_model.py:54-68](), [examples/test_model_12hz_base.py:78-89]()

### create_voice_clone_prompt

Creates reusable prompt items from reference audio, avoiding redundant feature extraction when generating multiple utterances with the same voice. [qwen_tts/inference/qwen3_tts_model.py:61]().

**Workflow:**
1. Loads and processes reference audio.
2. Extracts speaker embedding (x-vector).
3. Encodes audio to discrete codes (if ICL mode). [qwen_tts/inference/qwen3_tts_model.py:47]().
4. Returns `VoiceClonePromptItem` object(s). [qwen_tts/inference/qwen3_tts_model.py:41-52]().

**Example:**
```python
# Create prompt once
prompt_items = model.create_voice_clone_prompt(
    ref_audio="reference.wav",
    ref_text="Reference transcript",
    x_vector_only_mode=False,
)

# Reuse for multiple generations
for sentence in sentences:
    wavs, sr = model.generate_voice_clone(
        text=sentence,
        language="English",
        voice_clone_prompt=prompt_items,
    )
```

**Sources:** [qwen_tts/inference/qwen3_tts_model.py:41-61](), [examples/test_model_12hz_base.py:108-124]()

### VoiceClonePromptItem

A data structure containing all necessary information for voice cloning. [qwen_tts/inference/qwen3_tts_model.py:41-52]().

**Structure:**
```python
@dataclass
class VoiceClonePromptItem:
    ref_code: Optional[torch.Tensor]  # (T, Q) or (T,) depending on tokenizer
    ref_spk_embedding: torch.Tensor   # (D,)
    x_vector_only_mode: bool
    icl_mode: bool
    ref_text: Optional[str] = None
```

**Sources:** [qwen_tts/inference/qwen3_tts_model.py:41-52]()

---

## Voice Clone Data Flow

The following diagram illustrates how reference audio and text flow through the system to enable voice cloning:

```mermaid
flowchart TB
    subgraph "Input"
        RefAudio["Reference Audio<br/>(file/URL/numpy)"]
        RefText["Reference Text<br/>(transcript)"]
        TargetText["Target Text<br/>(to synthesize)"]
        XVecMode["x_vector_only_mode<br/>(bool)"]
    end
    
    subgraph "Prompt Creation (create_voice_clone_prompt)"
        AudioLoad["Load & Normalize Audio"]
        MelExtract["extract_mels()<br/>Extract Mel Spectrogram"]
        SpeakerEnc["Speaker Encoder<br/>(ECAPA-TDNN)<br/>→ x-vector"]
        
        CheckMode{"x_vector_only_mode?"}
        
        TokenEncode["Qwen3TTSTokenizer.encode()<br/>Audio → Codes"]
        TextProc["Qwen3TTSProcessor.tokenize()<br/>Text → Token IDs"]
        
        BuildItem["Build VoiceClonePromptItem"]
    end
    
    subgraph "Code Entity Space"
        RefCode["VoiceClonePromptItem.ref_code<br/>Tensor[T, Q]"]
        RefSpk["VoiceClonePromptItem.ref_spk_embedding<br/>Tensor[192]"]
        Flags["VoiceClonePromptItem.icl_mode<br/>bool"]
    end
    
    subgraph "Generation (generate_voice_clone)"
        PrepInputs["Prepare Generation Inputs"]
        TalkerLM["Qwen3TTSForConditionalGeneration<br/>(Talker Module)"]
        CodePred["Code Predictor<br/>(Sub-talker)"]
        TokenDecode["Qwen3TTSTokenizer.decode()<br/>Codes → Waveform"]
    end
    
    subgraph "Output"
        OutputWav["Output Audio<br/>(numpy array, sample_rate)"]
    end
    
    RefAudio --> AudioLoad
    RefText --> CheckMode
    XVecMode --> CheckMode
    
    AudioLoad --> MelExtract
    AudioLoad --> TokenEncode
    MelExtract --> SpeakerEnc
    
    SpeakerEnc --> BuildItem
    
    CheckMode -->|"True (x-vec only)"| BuildItem
    CheckMode -->|"False (ICL)"| TextProc
    CheckMode -->|"False (ICL)"| TokenEncode
    
    TextProc --> BuildItem
    TokenEncode --> BuildItem
    
    BuildItem --> RefCode
    BuildItem --> RefSpk
    BuildItem --> Flags
    
    RefCode --> PrepInputs
    RefSpk --> PrepInputs
    Flags --> PrepInputs
    TargetText --> PrepInputs
    
    PrepInputs --> TalkerLM
    TalkerLM --> CodePred
    CodePred --> TokenDecode
    TokenDecode --> OutputWav
```

**Key Processing Steps:**

1. **Audio Processing**: Reference audio is loaded and converted to mel spectrograms.
2. **Speaker Embedding**: ECAPA-TDNN speaker encoder extracts 192-dimensional x-vector.
3. **Mode Branch**:
   - **ICL Mode**: `Qwen3TTSTokenizer` encodes audio to codes; `Qwen3TTSProcessor` tokenizes reference text. [qwen_tts/inference/qwen3_tts_model.py:47-51]().
   - **X-Vector Only**: Skip code/text encoding. [qwen_tts/inference/qwen3_tts_model.py:49]().
4. **Prompt Item**: All features packaged into `VoiceClonePromptItem`. [qwen_tts/inference/qwen3_tts_model.py:41-52]().
5. **Generation**: `Qwen3TTSForConditionalGeneration` conditions on prompt features to generate audio codes. [qwen_tts/core/models.py:29]().
6. **Decoding**: Tokenizer decodes codes back to waveform.

**Sources:** [qwen_tts/inference/qwen3_tts_model.py:41-68](), [examples/test_model_12hz_base.py:108-189](), [qwen_tts/core/models.py:29]()

---

## Usage Patterns

### Single Voice Clone

```python
import torch
import soundfile as sf
from qwen_tts import Qwen3TTSModel

model = Qwen3TTSModel.from_pretrained(
    "Qwen/Qwen3-TTS-12Hz-1.7B-Base",
    device_map="cuda:0",
    dtype=torch.bfloat16,
)

wavs, sr = model.generate_voice_clone(
    text="Good one. Okay, fine, I'm just gonna leave this sock monkey here.",
    language="English",
    ref_audio="https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen3-TTS-Repo/clone_1.wav",
    ref_text="Okay. Yeah. I resent you. I love you. I respect you. But you blew it!",
)

sf.write("output.wav", wavs[0], sr)
```

**Sources:** [examples/test_model_12hz_base.py:48-70](), [examples/test_model_12hz_base.py:95-105]()

### Batch Processing

**Single Reference, Multiple Targets:**
```python
wavs, sr = model.generate_voice_clone(
    text=[
        "First sentence to synthesize.",
        "Second sentence to synthesize.",
    ],
    language=["English", "English"],
    ref_audio="reference.wav",
    ref_text="Reference transcript",
)
```

**Sources:** [examples/test_model_12hz_base.py:127-137]()

### Reusable Prompts

For generating multiple utterances with the same voice, create the prompt once:

```python
# Step 1: Create prompt once
prompt_items = model.create_voice_clone_prompt(
    ref_audio="reference.wav",
    ref_text="Reference transcript",
    x_vector_only_mode=False,
)

# Step 2: Reuse for many generations
for sentence in sentences:
    wavs, sr = model.generate_voice_clone(
        text=sentence,
        language="English",
        voice_clone_prompt=prompt_items,
    )
```

**Sources:** [examples/test_model_12hz_base.py:108-124]()

---

## Fine-Tuning and Data Preparation

The Base model serves as the foundation for fine-tuning. Before training, data must be prepared using `prepare_data.py`. [finetuning/prepare_data.py:1-71]().

```mermaid
flowchart LR
    subgraph "Data Prep Pipeline"
        InputJSONL["input_jsonl<br/>(audio paths)"]
        Tokenizer["Qwen3TTSTokenizer.from_pretrained()"]
        BatchInfer["Batch Encode (size=32)"]
        OutputJSONL["output_jsonl<br/>(with audio_codes)"]
        
        InputJSONL --> BatchInfer
        Tokenizer --> BatchInfer
        BatchInfer --> OutputJSONL
    end
```

**Key Steps in `prepare_data.py`:**
1. Loads `Qwen3TTSTokenizer` from path. [finetuning/prepare_data.py:32-35]().
2. Iterates through input JSONL in batches of 32. [finetuning/prepare_data.py:22]().
3. Calls `tokenizer_12hz.encode(batch_audios)` to extract codes. [finetuning/prepare_data.py:49]().
4. Appends `audio_codes` to each JSON entry and saves to output. [finetuning/prepare_data.py:51-52]().

**Sources:** [finetuning/prepare_data.py:1-71]()

---

## Generation Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `max_new_tokens` | `int` | `2048` | Maximum audio codes to generate |
| `temperature` | `float` | `0.9` | Sampling temperature for main talker |
| `top_k` | `int` | `50` | Top-k filtering for main talker |
| `repetition_penalty` | `float` | `1.05` | Penalize repetition |
| `subtalker_dosample` | `bool` | `True` | Enable sampling for sub-talker |
| `subtalker_temperature` | `float` | `0.9` | Temperature for sub-talker |

**Sources:** [examples/test_model_12hz_base.py:78-89]()

---

# Page: CustomVoice Model

# CustomVoice Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/test_model_12hz_custom_voice.py](examples/test_model_12hz_custom_voice.py)
- [finetuning/prepare_data.py](finetuning/prepare_data.py)
- [qwen_tts/inference/qwen3_tts_model.py](qwen_tts/inference/qwen3_tts_model.py)

</details>



This document describes the CustomVoice model variant of Qwen3-TTS, which provides text-to-speech synthesis using predefined premium speaker voices with optional instruction-based control. For voice cloning from reference audio, see **4.1 Base Model - Voice Cloning**. For creating voices from natural language descriptions, see **4.3 VoiceDesign Model**.

## Overview

The CustomVoice model offers high-quality speech synthesis using a curated set of 9 premium speaker voices. Unlike the Base model which requires reference audio to extract embeddings via a speaker encoder, CustomVoice uses embedded speaker identities that are directly indexed during generation. This approach provides consistent voice quality and eliminates the need for reference audio processing at inference time.

### Natural Language to Code Entity Space: CustomVoice Generation

The following diagram maps the high-level CustomVoice generation process to specific code entities and functions within the `qwen_tts` package.

```mermaid
graph TB
    subgraph "User Space"
        Input["Input: text, speaker, language, instruct"]
    end

    subgraph "Inference Wrapper (qwen_tts/inference/qwen3_tts_model.py)"
        API["Qwen3TTSModel.generate_custom_voice()"]
        ValSpk["_validate_speakers()"]
        ValLang["_validate_languages()"]
        FmtText["_build_assistant_text()"]
        FmtInst["_build_instruct_text()"]
        Tokenize["_tokenize_texts()"]
    end

    subgraph "Core Model (qwen_tts/core/models/)"
        Generate["Qwen3TTSForConditionalGeneration.generate()"]
        Talker["Talker Model (First Codebook)"]
        Predictor["Code Predictor (Remaining Codebooks)"]
    end

    subgraph "Tokenizer (qwen_tts/core/models/)"
        Processor["Qwen3TTSProcessor"]
        Decode["Qwen3TTSTokenizer.decode()"]
    end

    Input --> API
    API --> ValSpk
    API --> ValLang
    API --> FmtText
    API --> FmtInst
    FmtText --> Tokenize
    FmtInst --> Tokenize
    Tokenize --> Processor
    API --> Generate
    Generate --> Talker
    Talker --> Predictor
    Predictor --> Decode
    Decode --> Output["wavs: List[np.ndarray]"]

    style API stroke-width:2px
    style Generate stroke-width:2px
```

**Sources:** [qwen_tts/inference/qwen3_tts_model.py:730-839](), [README.md:76-77]()

## Model Variants

CustomVoice is available in two model sizes with different capabilities. The 1.7B model supports instruction-based control for fine-grained manipulation of prosody, emotion, and speaking style, while the 0.6B model provides faster inference without instruction capabilities.

| Model | Parameters | Instruction Control | Streaming | Model Path |
|-------|-----------|---------------------|-----------|------------|
| Qwen3-TTS-12Hz-1.7B-CustomVoice | 1.7B | ✅ Supported | ✅ | `Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice` |
| Qwen3-TTS-12Hz-0.6B-CustomVoice | 0.6B | ❌ Not Supported | ✅ | `Qwen/Qwen3-TTS-12Hz-0.6B-CustomVoice` |

**Sources:** [README.md:76-79](), [qwen_tts/inference/qwen3_tts_model.py:799-800]()

## Supported Speakers and Languages

CustomVoice models provide 9 premium speakers. While each speaker has a native language, all speakers can synthesize speech in any of the 10 supported languages (Chinese, English, Japanese, Korean, German, French, Russian, Portuguese, Spanish, and Italian).

| Speaker ID | Voice Description | Native Language | Gender |
|-----------|------------------|-----------------|--------|
| `Vivian` | Bright, slightly edgy young female voice | Chinese | Female |
| `Serena` | Warm, gentle young female voice | Chinese | Female |
| `Uncle_Fu` | Seasoned male voice with low, mellow timbre | Chinese | Male |
| `Dylan` | Youthful Beijing male voice (Dialect) | Chinese | Male |
| `Eric` | Lively Chengdu male voice (Dialect) | Chinese | Male |
| `Ryan` | Dynamic male voice with strong rhythmic drive | English | Male |
| `Aiden` | Sunny American male voice | English | Male |
| `Ono_Anna` | Playful Japanese female voice | Japanese | Female |
| `Sohee` | Warm Korean female voice | Korean | Female |

Setting `language="Auto"` enables automatic language detection based on input text via the `_validate_languages` and internal processing logic.

**Sources:** [README.md:187-199](), [qwen_tts/inference/qwen3_tts_model.py:141-186]()

## Generation API

The `generate_custom_voice()` method in `Qwen3TTSModel` provides the primary interface for synthesis. It handles batch normalization, input validation, and coordinate the flow between the processor and the core generation model.

### Execution Flow

```mermaid
sequenceDiagram
    participant U as User
    participant M as Qwen3TTSModel
    participant P as Qwen3TTSProcessor
    participant G as Qwen3TTSForConditionalGeneration
    participant T as Qwen3TTSTokenizer

    U->>M: generate_custom_voice(text, speaker, language, instruct)
    M->>M: _ensure_list() normalization
    M->>M: _validate_speakers() & _validate_languages()
    M->>M: _build_assistant_text() & _build_instruct_text()
    M->>P: _tokenize_texts(formatted_texts)
    P-->>M: input_ids, instruct_ids
    M->>G: generate(input_ids, instruct_ids, languages, speakers)
    G-->>M: talker_codes (audio codes)
    M->>T: decode(talker_codes)
    T-->>M: wavs, sample_rate
    M-->>U: (wavs, sr)
```

### Usage Example

```python
from qwen_tts import Qwen3TTSModel
import torch
import soundfile as sf

tts = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice", device_map="cuda:0")

# Batch generation with mixed instructions
wavs, sr = tts.generate_custom_voice(
    text=["其实我真的有发现。", "She said she would be here by noon."],
    language=["Chinese", "English"],
    speaker=["Vivian", "Ryan"],
    instruct=["用特别愤怒的语气说", "Very happy."],
    max_new_tokens=2048
)

for i, w in enumerate(wavs):
    sf.write(f"output_{i}.wav", w, sr)
```

**Sources:** [qwen_tts/inference/qwen3_tts_model.py:730-839](), [examples/test_model_12hz_custom_voice.py:23-73]()

## Instruction Control

The 1.7B model supports natural language instructions to control emotion and prosody. These are formatted using a chat-style template before being tokenized.

- **Formatting:** Instructions are wrapped in `<|im_start|>user\n{instruct}<|im_end|>` via `_build_instruct_text()`.
- **Constraint:** The 0.6B model does not support instructions. If `instruct` is provided to a 0.6B model, it is ignored and set to `None` before reaching the `generate` call.

**Sources:** [qwen_tts/inference/qwen3_tts_model.py:275-276](), [qwen_tts/inference/qwen3_tts_model.py:799-806]()

## Extending with Custom Speakers

New speakers can be added to the CustomVoice framework through fine-tuning. This process effectively converts a `Base` model into a `CustomVoice` model by training on specific speaker data.

### Data Preparation and Training

1.  **Code Extraction:** Use `prepare_data.py` to convert raw audio files into discrete audio codes using `Qwen3TTSTokenizer.encode()`.
2.  **Speaker Embedding:** During fine-tuning, the model learns to associate a specific speaker ID (defaulting to 3000 for new speakers) with the target voice characteristics.
3.  **Deployment:** The resulting checkpoint's `config.json` should have `tts_model_type` set to `custom_voice` and include the new speaker mapping in `spk_id`.

```python
# prepare_data.py snippet
enc_res = tokenizer_12hz.encode(batch_audios)
for code, line in zip(enc_res.audio_codes, batch_lines):
    line['audio_codes'] = code.cpu().tolist()
```

**Sources:** [finetuning/prepare_data.py:48-52](), [README.md:459-461]()

## Internal Architecture: Speaker ID Mapping

Speaker names are validated against the model's `config.spk_id` dictionary, which maps speaker names to integer IDs. The validation is case-insensitive.

- **Pre-trained IDs:** Pre-trained speakers use IDs in a lower range (e.g., 0-8).
- **Embedding Lookup:** Unlike the Base model which uses an external speaker encoder, CustomVoice retrieves pre-computed embeddings directly from the `codec_embedding` layer using the `speaker_id`. This significantly reduces runtime overhead.

**Sources:** [qwen_tts/inference/qwen3_tts_model.py:165-186](), [qwen_tts/inference/qwen3_tts_model.py:788-839]()

---

# Page: VoiceDesign Model

# VoiceDesign Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/test_model_12hz_voice_design.py](examples/test_model_12hz_voice_design.py)
- [finetuning/prepare_data.py](finetuning/prepare_data.py)
- [qwen_tts/inference/qwen3_tts_model.py](qwen_tts/inference/qwen3_tts_model.py)

</details>



## Purpose and Scope

This document provides technical documentation for the **VoiceDesign Model** variant of Qwen3-TTS, which enables the generation of synthetic voices from natural language descriptions. Unlike voice cloning which requires a reference audio file, the VoiceDesign model allows users to specify voice characteristics using free-form text instructions (e.g., "17-year-old male with a tenor range" or "warm female voice with a slight rasp").

This model is particularly suited for creative content generation, character design, and scenarios where a specific target persona is needed but no high-quality recording is available.

**Sources:** [README.md:16-16](), [README.md:55-55](), [README.md:75-75]()

---

## Overview

The VoiceDesign model (`Qwen3-TTS-12Hz-1.7B-VoiceDesign`) is a specialized variant of the Qwen3-TTS series. It leverages the powerful semantic understanding of the Qwen architecture to map linguistic descriptions of acoustic properties to discrete audio codes.

### Key Capabilities

| Feature | Description |
|---------|-------------|
| **Natural Language Input** | Accepts free-form text descriptions of desired voice characteristics. |
| **Instruction-Based Control** | Supports detailed style guidance including emotion, tone, age, gender, and prosody. |
| **Multi-Language Support** | Covers 10 languages: Chinese, English, Japanese, Korean, German, French, Russian, Portuguese, Spanish, and Italian. |
| **Streaming Support** | Based on the Dual-Track hybrid streaming architecture for low-latency output. |
| **Model Size** | 1.7B parameters, utilizing the 12Hz multi-codebook tokenizer. |

**Sources:** [README.md:50-55](), [README.md:75-75]()

---

## Model Architecture

The VoiceDesign model functions by integrating natural language instructions directly into the transformer's conditioning space. The `Qwen3TTSForConditionalGeneration` class handles the logic of merging text content tokens with voice design instruction tokens.

### Logic Flow: Description to Audio

The following diagram bridges the **Natural Language Space** (user input) to the **Code Entity Space** (classes and functions in the repository).

```mermaid
graph TD
    subgraph "Natural Language Space (Input)"
        UserText["'Hello world'"]
        UserInstruct["'Warm female voice'"]
        UserLang["'English'"]
    end

    subgraph "Code Entity Space (qwen_tts package)"
        Processor["Qwen3TTSProcessor"]
        Model["Qwen3TTSForConditionalGeneration"]
        Tokenizer["Qwen3TTSTokenizer (12Hz)"]
        
        subgraph "Internal Model Components"
            Talker["Talker (Transformer LM)"]
            SubTalker["Code Predictor (Sub-talker)"]
        end
    end

    UserText -->|text| Processor
    UserInstruct -->|instruct| Processor
    UserLang -->|language| Processor

    Processor -->|inputs| Model
    Model --> Talker
    Talker -->|semantic codes| SubTalker
    SubTalker -->|acoustic codes| Tokenizer
    Tokenizer -->|decode()| FinalWav["Output .wav"]
```

**Architecture Components:**

- **Talker Module:** A discrete multi-codebook LM architecture that realizes full-information end-to-end speech modeling [README.md:53-53]().
- **Code Predictor:** A lightweight non-DiT architecture responsible for high-fidelity speech reconstruction [README.md:52-52]().
- **Qwen3TTSProcessor:** Handles the simultaneous encoding of the content text and the voice design instructions [qwen_tts/inference/qwen3_tts_model.py:72-72]().

**Sources:** [README.md:52-55](), [qwen_tts/inference/qwen3_tts_model.py:29-30](), [qwen_tts/inference/qwen3_tts_model.py:70-73]()

---

## API Usage

### Loading the Model

The model is initialized using the `Qwen3TTSModel` wrapper, which internally registers the `Qwen3TTSConfig` and `Qwen3TTSForConditionalGeneration` classes with the HuggingFace `AutoModel` registry.

```python
import torch
from qwen_tts import Qwen3TTSModel

# Path to the 1.7B VoiceDesign variant
MODEL_PATH = "Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign"

tts = Qwen3TTSModel.from_pretrained(
    MODEL_PATH,
    device_map="cuda:0",
    dtype=torch.bfloat16,
    attn_implementation="flash_attention_2",
)
```

**Sources:** [examples/test_model_12hz_voice_design.py:25-32](), [qwen_tts/inference/qwen3_tts_model.py:108-112]()

### The generate_voice_design Method

This is the primary entry point for voice design. It accepts text, language, and instructions, returning the synthesized waveform.

```python
wavs, sr = tts.generate_voice_design(
    text="哥哥，你回来啦，人家等了你好久好久了，要抱抱！",
    language="Chinese",
    instruct="体现撒娇稚嫩的萝莉女声，音调偏高且起伏明显，营造出黏人、做作又刻意卖萌的听觉效果。",
)
```

**Method Breakdown:**
1. **Validation:** Checks if the requested `language` is supported via `_validate_languages` [qwen_tts/inference/qwen3_tts_model.py:141-163]().
2. **Tokenization:** Uses `Qwen3TTSProcessor` to prepare input tensors.
3. **Generation:** Calls `model.generate()` with specific voice design conditioning.

**Sources:** [examples/test_model_12hz_voice_design.py:38-42](), [qwen_tts/inference/qwen3_tts_model.py:65-68]()

---

## Implementation Detail: Data Flow

The following diagram illustrates the data flow within the `generate_voice_design` call, mapping user parameters to internal function calls.

```mermaid
sequenceDiagram
    participant User
    participant Wrapper as Qwen3TTSModel
    participant Proc as Qwen3TTSProcessor
    participant Core as Qwen3TTSForConditionalGeneration
    participant Tok as Qwen3TTSTokenizer

    User->>Wrapper: generate_voice_design(text, lang, instruct)
    Wrapper->>Wrapper: _validate_languages(lang)
    Wrapper->>Proc: __call__(text, instruct, language)
    Proc-->>Wrapper: input_ids, attention_mask, etc.
    Wrapper->>Core: generate(input_ids, ...)
    Note right of Core: Transformer predicts<br/>16 codebooks
    Core-->>Wrapper: audio_codes (Tensor)
    Wrapper->>Tok: decode(audio_codes)
    Tok-->>Wrapper: waveform (numpy)
    Wrapper-->>User: (wavs, sample_rate)
```

**Sources:** [qwen_tts/inference/qwen3_tts_model.py:141-150](), [examples/test_model_12hz_voice_design.py:38-42](), [finetuning/prepare_data.py:49-51]()

---

## Batch Inference

The model supports efficient batching of multiple descriptions and texts. When passing lists to `generate_voice_design`, the processor handles padding and attention masking automatically.

```python
texts = ["Hello world", "Bonjour le monde"]
languages = ["English", "French"]
instructs = ["A deep male voice", "A soft female voice"]

wavs, sr = tts.generate_voice_design(
    text=texts,
    language=languages,
    instruct=instructs,
    max_new_tokens=2048,
)
```

**Sources:** [examples/test_model_12hz_voice_design.py:51-69]()

---

## Advanced Workflow: Design-then-Clone

A unique feature of the Qwen3-TTS ecosystem is the ability to use the VoiceDesign model to create a "seed" audio, which is then used as a reference for the Base model to ensure long-term consistency across different sessions.

1. **Step 1:** Generate a short reference clip using `generate_voice_design`.
2. **Step 2:** Use `create_voice_clone_prompt` on the generated audio to extract the speaker embedding (`ref_spk_embedding`) and reference codes (`ref_code`) [qwen_tts/inference/qwen3_tts_model.py:41-48]().
3. **Step 3:** Perform high-volume generation using `generate_voice_clone` with the `VoiceClonePromptItem` [qwen_tts/inference/qwen3_tts_model.py:41-52]().

**Sources:** [README.md:32-34](), [qwen_tts/inference/qwen3_tts_model.py:41-52]()

---

## Best Practices for Voice Instructions

To achieve high-quality results with the VoiceDesign model, instructions should be descriptive and multidimensional:

| Dimension | Example Keywords |
|-----------|------------------|
| **Age/Gender** | "17-year-old male", "elderly woman", "child-like" |
| **Vocal Range** | "tenor", "soprano", "deep bass", "high-pitched" |
| **Texture** | "raspy", "breathy", "clear", "nasal", "warm" |
| **Emotion/Tone** | "incredulous", "panic", "soothing", "angry", "playful" |
| **Pacing** | "speaking slowly", "rapid fire", "hesitant" |

**Sources:** [examples/test_model_12hz_voice_design.py:41-41](), [examples/test_model_12hz_voice_design.py:57-58]()

---

# Page: Python API Reference

# Python API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwen_tts/__init__.py](qwen_tts/__init__.py)
- [qwen_tts/inference/qwen3_tts_model.py](qwen_tts/inference/qwen3_tts_model.py)
- [qwen_tts/inference/qwen3_tts_tokenizer.py](qwen_tts/inference/qwen3_tts_tokenizer.py)

</details>



This document provides a comprehensive reference for the Qwen3-TTS Python API. It covers the main classes, methods, and patterns for programmatic usage of Qwen3-TTS models.

For step-by-step usage examples, see [Quick Start Examples](#2.2). For detailed documentation of specific APIs:
- Loading models and configuration: [Loading Models](#5.1)
- Voice cloning functionality: [Voice Cloning API](#5.2)
- Custom voice generation: [Custom Voice Generation API](#5.3)
- Voice design from descriptions: [Voice Design API](#5.4)
- Audio encoding/decoding: [Tokenizer API](#5.5)

## Package Structure

The `qwen-tts` package exposes two primary classes and one helper data structure:

| Symbol | Type | Purpose |
|--------|------|---------|
| `Qwen3TTSModel` | Class | Main interface for TTS generation across all model variants [qwen_tts/inference/qwen3_tts_model.py:54-68]() |
| `Qwen3TTSTokenizer` | Class | Audio codec for encoding speech to discrete codes and decoding back [qwen_tts/inference/qwen3_tts_tokenizer.py:44-55]() |
| `VoiceClonePromptItem` | Data Class | Container for reusable voice clone prompt features [qwen_tts/inference/qwen3_tts_model.py:40-51]() |

### Importing

```python
from qwen_tts import Qwen3TTSModel, Qwen3TTSTokenizer, VoiceClonePromptItem
```

The package entry point is defined in [qwen_tts/__init__.py:21-22]().

**Sources:** [qwen_tts/__init__.py:1-24](), [qwen_tts/inference/qwen3_tts_model.py:40-68](), [qwen_tts/inference/qwen3_tts_tokenizer.py:44-55]()

## API Architecture

The following diagram illustrates how the main API classes relate to each other and to the model variants:

```mermaid
graph TB
    subgraph "Entry Points"
        Model["Qwen3TTSModel"]
        Tokenizer["Qwen3TTSTokenizer"]
    end
    
    subgraph "Loading Methods"
        FP["from_pretrained()"]
    end
    
    subgraph "Model Variants"
        Base["Base Model<br/>12Hz-1.7B/0.6B-Base"]
        CV["CustomVoice Model<br/>12Hz-1.7B/0.6B-CustomVoice"]
        VD["VoiceDesign Model<br/>12Hz-1.7B-VoiceDesign"]
    end
    
    subgraph "Generation Methods"
        GVC["generate_voice_clone()"]
        GCVP["create_voice_clone_prompt()"]
        GCV["generate_custom_voice()"]
        GVD["generate_voice_design()"]
    end
    
    subgraph "Codec Methods"
        Enc["encode()"]
        Dec["decode()"]
    end
    
    subgraph "Helper Methods"
        GSS["get_supported_speakers()"]
        GSL["get_supported_languages()"]
    end
    
    subgraph "Data Structures"
        VCPI["VoiceClonePromptItem"]
    end
    
    Model --> FP
    Tokenizer --> FP
    
    FP --> Base
    FP --> CV
    FP --> VD
    
    Base --> GVC
    Base --> GCVP
    CV --> GCV
    CV --> GSS
    CV --> GSL
    VD --> GVD
    VD --> GSL
    
    GCVP --> VCPI
    GVC --> VCPI
    
    Tokenizer --> Enc
    Tokenizer --> Dec
```

**Sources:** [qwen_tts/inference/qwen3_tts_model.py:54-121](), [qwen_tts/inference/qwen3_tts_tokenizer.py:64-99]()

## Model Variant Method Matrix

Different model types expose different generation methods via the `Qwen3TTSModel` wrapper. The table below summarizes which methods are available for each variant:

| Method | Base | CustomVoice | VoiceDesign | Description |
|--------|------|-------------|-------------|-------------|
| `generate_voice_clone()` | ✅ | ❌ | ❌ | Clone a voice from 3+ seconds of reference audio |
| `create_voice_clone_prompt()` | ✅ | ❌ | ❌ | Pre-compute reusable voice clone features |
| `generate_custom_voice()` | ❌ | ✅ | ❌ | Generate speech using one of 9 premium speakers |
| `generate_voice_design()` | ❌ | ❌ | ✅ | Create voice from natural language description |
| `get_supported_speakers()` | ❌ | ✅ | ❌ | List available premium speakers [qwen_tts/inference/qwen3_tts_model.py:132-139]() |
| `get_supported_languages()` | ✅ | ✅ | ✅ | List supported languages [qwen_tts/inference/qwen3_tts_model.py:123-130]() |

**Sources:** [qwen_tts/inference/qwen3_tts_model.py:54-139]()

## Generation Workflow by Model Type

### CustomVoice Workflow

```mermaid
flowchart LR
    Input["Input:<br/>text, language,<br/>speaker, instruct"]
    
    Model["Qwen3TTSModel<br/>(CustomVoice)"]
    
    Method["generate_custom_voice()"]
    
    Processor["Qwen3TTSProcessor<br/>(text tokenization)"]
    
    SpeakerEmbed["Speaker Embedding<br/>Lookup"]
    
    Talker["Qwen3TTSForConditionalGeneration<br/>(Talker Module)"]
    
    Decoder["Qwen3TTSTokenizer.decode()"]
    
    Output["Output:<br/>wavs, sample_rate"]
    
    Input --> Method
    Method --> Processor
    Method --> SpeakerEmbed
    Processor --> Talker
    SpeakerEmbed --> Talker
    Talker --> Decoder
    Decoder --> Output
    
    Model -.contains.-> Method
```

### VoiceDesign Workflow

```mermaid
flowchart LR
    Input["Input:<br/>text, language,<br/>instruct (NL desc)"]
    
    Model["Qwen3TTSModel<br/>(VoiceDesign)"]
    
    Method["generate_voice_design()"]
    
    Processor["Qwen3TTSProcessor<br/>(text + instruct)"]
    
    Talker["Qwen3TTSForConditionalGeneration<br/>(Instruct-conditioned LM)"]
    
    Decoder["Qwen3TTSTokenizer.decode()"]
    
    Output["Output:<br/>wavs, sample_rate"]
    
    Input --> Method
    Method --> Processor
    Processor --> Talker
    Talker --> Decoder
    Decoder --> Output
    
    Model -.contains.-> Method
```

### Voice Clone Workflow

```mermaid
flowchart LR
    Input["Input:<br/>text, language,<br/>ref_audio, ref_text"]
    
    Model["Qwen3TTSModel<br/>(Base)"]
    
    CreatePrompt["create_voice_clone_prompt()"]
    
    RefEncode["Qwen3TTSTokenizer.encode()"]
    
    RefMel["extract_mels()"]
    
    XVectorEnc["Speaker Encoder<br/>(ECAPA-TDNN)"]
    
    PromptItem["VoiceClonePromptItem"]
    
    Generate["generate_voice_clone()"]
    
    Processor["Qwen3TTSProcessor"]
    
    Talker["Qwen3TTSForConditionalGeneration<br/>(Prompt-conditioned LM)"]
    
    Decoder["Qwen3TTSTokenizer.decode()"]
    
    Output["Output:<br/>wavs, sample_rate"]
    
    Input --> CreatePrompt
    CreatePrompt --> RefEncode
    CreatePrompt --> RefMel
    RefMel --> XVectorEnc
    RefEncode --> PromptItem
    XVectorEnc --> PromptItem
    
    PromptItem --> Generate
    Input --> Generate
    Generate --> Processor
    Processor --> Talker
    PromptItem --> Talker
    Talker --> Decoder
    Decoder --> Output
    
    Model -.contains.-> CreatePrompt
    Model -.contains.-> Generate
```

**Sources:** [qwen_tts/inference/qwen3_tts_model.py:40-68](), [qwen_tts/inference/qwen3_tts_tokenizer.py:44-55]()

## Common Parameters

### Text Input Parameters

| Parameter | Type | Accepted By | Description |
|-----------|------|-------------|-------------|
| `text` | `str` or `List[str]` | All `generate_*` methods | Text to synthesize. Can be single string or batch list |
| `language` | `str` or `List[str]` | All `generate_*` methods | Language code (e.g., "English", "Chinese"). |
| `instruct` | `str` or `List[str]` | `generate_custom_voice`, `generate_voice_design` | Natural language instruction for controlling tone/emotion |

### Audio Input Parameters

| Parameter | Type | Accepted By | Description |
|-----------|------|-------------|-------------|
| `ref_audio` | `AudioLike` | `generate_voice_clone`, `create_voice_clone_prompt` | Reference audio as file path, URL, base64, or `(numpy_array, sr)` tuple [qwen_tts/inference/qwen3_tts_model.py:31-35]() |
| `ref_text` | `str` or `List[str]` | `generate_voice_clone`, `create_voice_clone_prompt` | Transcript of reference audio (required unless `x_vector_only_mode=True`) |

### Model-Specific Parameters

| Parameter | Type | Accepted By | Description |
|-----------|------|-------------|-------------|
| `speaker` | `str` or `List[str]` | `generate_custom_voice` | Speaker name validated via `_validate_speakers()` [qwen_tts/inference/qwen3_tts_model.py:165-187]() |
| `voice_clone_prompt` | `VoiceClonePromptItem` | `generate_voice_clone` | Pre-computed prompt features [qwen_tts/inference/qwen3_tts_model.py:41-52]() |
| `x_vector_only_mode` | `bool` | `generate_voice_clone`, `create_voice_clone_prompt` | Use only speaker embedding (no audio codes). Default: `False` |

**Sources:** [qwen_tts/inference/qwen3_tts_model.py:19-52](), [qwen_tts/inference/qwen3_tts_model.py:141-187]()

## Return Types

### Generation Methods

All `generate_*` methods return a tuple:

```python
(wavs, sample_rate) = model.generate_**(...)
```

| Field | Type | Description |
|-------|------|-------------|
| `wavs` | `List[np.ndarray]` | List of 1D numpy arrays, one per input text. Shape: `(audio_length,)` |
| `sample_rate` | `int` | Sampling rate in Hz (typically 24000 for 12Hz models) |

### Tokenizer Methods

```python
# Encoding
codes = tokenizer.encode(audio_input)  # Returns: List[List[List[int]]]

# Decoding
wavs, sr = tokenizer.decode(codes)      # Returns: (List[np.ndarray], int)
```

| Method | Return Type | Description |
|--------|-------------|-------------|
| `encode()` | `List[List[List[int]]]` | Audio codes with shape `[batch_size, num_codebooks, num_frames]` [qwen_tts/inference/qwen3_tts_tokenizer.py:49]() |
| `decode()` | `(List[np.ndarray], int)` | Tuple of waveforms and sample rate [qwen_tts/inference/qwen3_tts_tokenizer.py:50]() |

**Sources:** [qwen_tts/inference/qwen3_tts_model.py:62](), [qwen_tts/inference/qwen3_tts_tokenizer.py:44-55]()

## VoiceClonePromptItem Structure

```mermaid
classDiagram
    class VoiceClonePromptItem {
        +ref_code: torch.Tensor
        +ref_spk_embedding: torch.Tensor
        +x_vector_only_mode: bool
        +icl_mode: bool
        +ref_text: str
    }
    
    class Qwen3TTSModel {
        +create_voice_clone_prompt() VoiceClonePromptItem
        +generate_voice_clone(voice_clone_prompt)
    }
    
    Qwen3TTSModel ..> VoiceClonePromptItem : creates
    Qwen3TTSModel ..> VoiceClonePromptItem : consumes
```

The `VoiceClonePromptItem` encapsulates pre-computed features for efficient reuse:

| Attribute | Type | Description |
|-----------|------|-------------|
| `ref_spk_embedding` | `torch.Tensor` | Speaker embedding extracted by ECAPA-TDNN encoder [qwen_tts/inference/qwen3_tts_model.py:48]() |
| `ref_code` | `torch.Tensor` or `None` | Encoded reference audio codes (None if `x_vector_only_mode=True`) [qwen_tts/inference/qwen3_tts_model.py:47]() |
| `x_vector_only_mode` | `bool` | Flag indicating whether prompt uses only speaker embedding [qwen_tts/inference/qwen3_tts_model.py:49]() |

**Sources:** [qwen_tts/inference/qwen3_tts_model.py:41-52]()

## Processor Integration

The `Qwen3TTSProcessor` handles text tokenization internally and is not directly exposed in the public API. It wraps the model's core processing logic.

```mermaid
graph LR
    UserText["User Text Input"]
    GenMethod["generate_*() method"]
    Processor["Qwen3TTSProcessor<br/>(internal)"]
    Model["Qwen3TTSForConditionalGeneration"]
    
    UserText --> GenMethod
    GenMethod --> Processor
    Processor --> Model
```

The processor is initialized during `from_pretrained()`:
[qwen_tts/inference/qwen3_tts_model.py:118-121]()

**Sources:** [qwen_tts/inference/qwen3_tts_model.py:70-121]()

## Model Loading Parameters

The `from_pretrained()` class method accepts standard Hugging Face parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `pretrained_model_name_or_path` | `str` | Required | HuggingFace model ID or local directory path [qwen_tts/inference/qwen3_tts_model.py:98-99]() |
| `**kwargs` | `Any` | - | Forwarded to `AutoModel.from_pretrained(...)` (e.g., `device_map`, `dtype`) [qwen_tts/inference/qwen3_tts_model.py:100-103]() |

For detailed loading examples, see [Loading Models](#5.1).

**Sources:** [qwen_tts/inference/qwen3_tts_model.py:83-107]()

## API Usage Patterns

### Pattern 1: Single-Shot Generation

```python
from qwen_tts import Qwen3TTSModel

model = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice")
wavs, sr = model.generate_custom_voice(
    text="Hello world",
    language="English",
    speaker="Ryan"
)
```

### Pattern 2: Batch Generation

```python
wavs, sr = model.generate_custom_voice(
    text=["First sentence", "Second sentence"],
    language=["English", "Chinese"],
    speaker=["Ryan", "Vivian"]
)
```

### Pattern 3: Reusable Prompts

```python
# Create prompt once
prompt = model.create_voice_clone_prompt(
    ref_audio="reference.wav",
    ref_text="Reference transcript"
)

# Reuse for multiple generations
for text in texts:
    wavs, sr = model.generate_voice_clone(
        text=text,
        language="English",
        voice_clone_prompt=prompt
    )
```

**Sources:** [qwen_tts/inference/qwen3_tts_model.py:54-68]()

## Error Handling

The API performs validation before inference:

| Exception | When Raised |
|-----------|-------------|
| `ValueError` | Unsupported languages or speakers [qwen_tts/inference/qwen3_tts_model.py:163-187]() |
| `TypeError` | AutoModel returns unexpected class [qwen_tts/inference/qwen3_tts_model.py:113-116]() |

**Sources:** [qwen_tts/inference/qwen3_tts_model.py:113-187]()

## Next Steps

- [Loading Models](#5.1): Detailed guide to `from_pretrained()` and device configuration
- [Voice Cloning API](#5.2): Complete reference for `generate_voice_clone()` and `create_voice_clone_prompt()`
- [Custom Voice Generation API](#5.3): Documentation for `generate_custom_voice()` with speaker control
- [Voice Design API](#5.4): Reference for `generate_voice_design()` with natural language descriptions
- [Tokenizer API](#5.5): Low-level `encode()` and `decode()` methods for audio processing

---

# Page: Loading Models

# Loading Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwen_tts/inference/qwen3_tts_model.py](qwen_tts/inference/qwen3_tts_model.py)
- [qwen_tts/inference/qwen3_tts_tokenizer.py](qwen_tts/inference/qwen3_tts_tokenizer.py)

</details>



This page documents the technical implementation and usage of `Qwen3TTSModel.from_pretrained` and `Qwen3TTSTokenizer.from_pretrained`. These methods provide a HuggingFace-compatible interface for initializing the speech generation models and their associated audio tokenizers.

## Overview

The loading system is built on top of the `transformers` library, utilizing `AutoConfig`, `AutoModel`, and `AutoProcessor` to handle model weights, configurations, and preprocessing components. The `Qwen3TTSModel` and `Qwen3TTSTokenizer` classes act as high-level wrappers that manage the underlying core entities.

## Qwen3TTSModel Loading

The `Qwen3TTSModel` wrapper encapsulates a `Qwen3TTSForConditionalGeneration` model and a `Qwen3TTSProcessor` [qwen_tts/inference/qwen3_tts_model.py:54-68]().

### Implementation Detail: from_pretrained

The `from_pretrained` method performs several registration and initialization steps:

1.  **Registration**: It registers the custom `qwen3_tts` model type, configuration, and processor with the HuggingFace `Auto` classes [qwen_tts/inference/qwen3_tts_model.py:108-110]().
2.  **Model Loading**: It calls `AutoModel.from_pretrained`, forwarding all `kwargs` (such as `device_map`, `torch_dtype`, and `attn_implementation`) [qwen_tts/inference/qwen3_tts_model.py:112]().
3.  **Processor Loading**: It initializes the `Qwen3TTSProcessor` [qwen_tts/inference/qwen3_tts_model.py:118]().
4.  **Configuration**: It extracts `generate_config` from the model instance to set default generation parameters [qwen_tts/inference/qwen3_tts_model.py:120]().

### Model Loading Architecture

The following diagram bridges the high-level Python API to the internal class structures.

**Model Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserCode["User Application Code"]
        PretrainedID["Model ID (e.g. Qwen/Qwen3-TTS-...)"]
    end

    subgraph "Code Entity Space (qwen_tts.inference)"
        Wrapper["Qwen3TTSModel (Wrapper Class)"]
        FromPretrained["Qwen3TTSModel.from_pretrained()"]
    end

    subgraph "Code Entity Space (qwen_tts.core)"
        CoreModel["Qwen3TTSForConditionalGeneration"]
        CoreConfig["Qwen3TTSConfig"]
        CoreProcessor["Qwen3TTSProcessor"]
    end

    UserCode --> FromPretrained
    PretrainedID --> FromPretrained
    FromPretrained --> Wrapper
    Wrapper o-- CoreModel
    Wrapper o-- CoreProcessor
    CoreModel o-- CoreConfig
```

**Sources:** [qwen_tts/inference/qwen3_tts_model.py:54-121]()

## Qwen3TTSTokenizer Loading

The `Qwen3TTSTokenizer` supports two distinct architectures: the 25Hz V1 model and the 12Hz V2 model [qwen_tts/inference/qwen3_tts_tokenizer.py:44-55]().

### Implementation Detail: from_pretrained

When `Qwen3TTSTokenizer.from_pretrained` is called, it dynamically registers and loads the correct version based on the configuration found in the provided path:

1.  **V1 Registration**: Registers `qwen3_tts_tokenizer_25hz` with `Qwen3TTSTokenizerV1Config` and `Qwen3TTSTokenizerV1Model` [qwen_tts/inference/qwen3_tts_tokenizer.py:81-82]().
2.  **V2 Registration**: Registers `qwen3_tts_tokenizer_12hz` with `Qwen3TTSTokenizerV2Config` and `Qwen3TTSTokenizerV2Model` [qwen_tts/inference/qwen3_tts_tokenizer.py:84-85]().
3.  **Component Loading**:
    *   `AutoFeatureExtractor`: Handles audio normalization and resampling [qwen_tts/inference/qwen3_tts_tokenizer.py:87]().
    *   `AutoModel`: Loads the actual neural codec model [qwen_tts/inference/qwen3_tts_tokenizer.py:88]().

### Tokenizer Loading Flow

**Tokenizer Entity Mapping**
```mermaid
graph TD
    subgraph "Input Space"
        Path["pretrained_model_name_or_path"]
        KWARGS["**kwargs (device_map, dtype, etc.)"]
    end

    subgraph "Logic: Qwen3TTSTokenizer.from_pretrained"
        Registry["AutoConfig/AutoModel Registry"]
        LoadFE["AutoFeatureExtractor.from_pretrained"]
        LoadModel["AutoModel.from_pretrained"]
    end

    subgraph "Loaded Components"
        FE["feature_extractor (Audio Preprocessing)"]
        TModel["model (V1 25Hz or V2 12Hz)"]
        Config["config (Tokenizer Configuration)"]
    end

    Path --> LoadFE
    Path --> LoadModel
    KWARGS --> LoadModel
    LoadFE --> FE
    LoadModel --> TModel
    TModel --> Config
```

**Sources:** [qwen_tts/inference/qwen3_tts_tokenizer.py:64-99]()

## Parameter Reference

Both loading methods accept standard HuggingFace `kwargs`. Key parameters include:

| Parameter | Description | Implementation Detail |
| :--- | :--- | :--- |
| `pretrained_model_name_or_path` | Local directory or HF Repo ID. | Used by `AutoModel.from_pretrained` [qwen_tts/inference/qwen3_tts_model.py:98-99]() |
| `device_map` | Strategy for placing model layers on devices (e.g., `"cuda:0"`, `"auto"`). | Forwarded to `AutoModel` [qwen_tts/inference/qwen3_tts_model.py:101-102]() |
| `torch_dtype` | Tensor data type (e.g., `torch.bfloat16`, `torch.float16`). | Forwarded to `AutoModel` [qwen_tts/inference/qwen3_tts_model.py:101-102]() |
| `attn_implementation` | Attention backend (e.g., `"flash_attention_2"`, `"sdpa"`, `"eager"`). | Forwarded to `AutoModel` [qwen_tts/inference/qwen3_tts_model.py:101-102]() |

### Device Inference
If `device_map` is not provided, the wrappers attempt to infer the device from the model parameters [qwen_tts/inference/qwen3_tts_model.py:75-80](). For the tokenizer, if no device is found, it defaults to `"cpu"` [qwen_tts/inference/qwen3_tts_tokenizer.py:91-97]().

## Data Flow: From Load to Inference

Once loaded, the `Qwen3TTSModel` instance manages the flow between the processor and the model.

```mermaid
sequenceDiagram
    participant U as User Code
    participant W as Qwen3TTSModel Wrapper
    participant P as Qwen3TTSProcessor
    participant M as Qwen3TTSForConditionalGeneration

    U->>W: generate_custom_voice(text, speaker, ...)
    W->>P: __call__(text, ...)
    P-->>W: input_ids, attention_mask, etc.
    W->>M: generate(input_ids, ...)
    M-->>W: audio_codes
    W->>U: (wavs, sample_rate)
```

**Sources:** [qwen_tts/inference/qwen3_tts_model.py:70-121](), [qwen_tts/inference/qwen3_tts_tokenizer.py:57-99]()

---

# Page: Voice Cloning API

# Voice Cloning API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/test_model_12hz_base.py](examples/test_model_12hz_base.py)
- [qwen_tts/inference/qwen3_tts_model.py](qwen_tts/inference/qwen3_tts_model.py)

</details>



This page documents the voice cloning API methods for the Base model (`Qwen3-TTS-12Hz-1.7B-Base` and `Qwen3-TTS-12Hz-0.6B-Base`). Voice cloning allows you to synthesize speech in a target voice by providing a reference audio sample and its transcript.

For model loading instructions, see [Loading Models](#5.1). For other generation modes (CustomVoice and VoiceDesign), see [Custom Voice Generation API](#5.3) and [Voice Design API](#5.4).

## API Overview

The voice cloning API provides two primary methods within the `Qwen3TTSModel` class:

| Method | Purpose |
|--------|---------|
| `generate_voice_clone()` | Main generation method that accepts reference audio and target text |
| `create_voice_clone_prompt()` | Pre-processes reference audio into a reusable `VoiceClonePromptItem` object |

These methods are specifically designed for the Base model variants which support In-Context Learning (ICL) and X-vector modes.

**Sources:** [qwen_tts/inference/qwen3_tts_model.py:54-68](), [examples/test_model_12hz_base.py:95-124]()

## Core Generation Method

### generate_voice_clone

```python
wavs, sr = model.generate_voice_clone(
    text: Union[str, List[str]],
    language: Union[str, List[str]],
    ref_audio: Optional[MaybeList[AudioLike]] = None,
    ref_text: Optional[MaybeList[str]] = None,
    x_vector_only_mode: Union[bool, List[bool]] = False,
    voice_clone_prompt: Optional[MaybeList[VoiceClonePromptItem]] = None,
    **kwargs
)
```

This method synthesizes speech by cloning the voice characteristics from a reference audio sample. It internally handles audio loading, feature extraction, and model inference.

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `text` | `str` \| `List[str]` | Text to synthesize (single string or batch list) |
| `language` | `str` \| `List[str]` | Language code (e.g., "English", "Chinese", "Auto") |
| `ref_audio` | `AudioLike` | Reference audio (path, URL, base64, or `(ndarray, sr)`). Required if `voice_clone_prompt` is `None`. |
| `ref_text` | `str` | Transcript of reference audio. Required for ICL mode (`x_vector_only_mode=False`). |
| `x_vector_only_mode` | `bool` | If `True`, uses only speaker embedding; if `False`, uses full ICL mode. |
| `voice_clone_prompt` | `VoiceClonePromptItem` | Pre-processed prompt from `create_voice_clone_prompt()`. |
| `**kwargs` | various | Generation parameters (e.g., `max_new_tokens`, `temperature`, `top_p`). |

**Returns:**
- `wavs`: List of numpy arrays containing generated audio waveforms.
- `sr`: Sample rate (integer).

**Sources:** [qwen_tts/inference/qwen3_tts_model.py:440-455](), [examples/test_model_12hz_base.py:97-104]()

### Reference Audio Input Formats

The `AudioLike` type in `ref_audio` supports flexible input formats:

```mermaid
flowchart TD
    RefAudio["ref_audio (AudioLike)"]
    
    RefAudio --> FilePath["str: Local Path<br/>'path/to/audio.wav'"]
    RefAudio --> URL["str: URL<br/>'https://.../ref.wav'"]
    RefAudio --> Base64["str: Base64<br/>'data:audio/wav;base64,...'"]
    RefAudio --> Tuple["Tuple: (ndarray, int)<br/>(waveform, sample_rate)"]
    
    FilePath --> Load["_load_audio()"]
    URL --> Load
    Base64 --> Load
    Tuple --> Load
    
    Load --> Processor["Qwen3TTSProcessor"]
    Processor --> Features["Speaker Embedding & Audio Codes"]
```

**Sources:** [qwen_tts/inference/qwen3_tts_model.py:31-35](), [qwen_tts/inference/qwen3_tts_model.py:188-251]()

## Operation Modes

### ICL Mode vs X-Vector Only Mode

The Base model supports two voice cloning modes, which determine how the reference audio influences the output:

```mermaid
graph LR
    subgraph "ICL Mode (x_vector_only_mode=False)"
        ICL_Input["ref_audio + ref_text"]
        ICL_Process["Extract:<br/>1. ref_spk_embedding<br/>2. ref_code (Audio Codes)<br/>3. ref_text tokens"]
        ICL_Output["High-fidelity clone<br/>with prosody preservation"]
        
        ICL_Input --> ICL_Process
        ICL_Process --> ICL_Output
    end
    
    subgraph "X-Vector Only (x_vector_only_mode=True)"
        XV_Input["ref_audio only"]
        XV_Process["Extract:<br/>ref_spk_embedding only"]
        XV_Output["Timbre-focused clone<br/>(prosody not cloned)"]
        
        XV_Input --> XV_Process
        XV_Process --> XV_Output
    end
```

1.  **ICL (In-Context Learning) Mode** (`x_vector_only_mode=False`):
    *   **Requirements**: Requires both `ref_audio` and `ref_text`.
    *   **Mechanism**: Uses the reference audio codes as a prefix for the `Talker` model, providing context for prosody and style.
    *   **Best For**: High-quality cloning where you want to match the speaker's specific delivery style.

2.  **X-Vector Only Mode** (`x_vector_only_mode=True`):
    *   **Requirements**: Only `ref_audio` is needed; `ref_text` is ignored.
    *   **Mechanism**: Uses only the global speaker embedding (`ref_spk_embedding`) to condition the model.
    *   **Best For**: Scenarios where transcripts are unavailable or only the general timbre is required.

**Sources:** [qwen_tts/inference/qwen3_tts_model.py:40-52](), [examples/test_model_12hz_base.py:91-105]()

## Reusable Voice Clone Prompts

### create_voice_clone_prompt

For efficiency when generating multiple utterances for the same speaker, use `create_voice_clone_prompt()` to pre-calculate features.

```python
prompt_items = model.create_voice_clone_prompt(
    ref_audio: MaybeList[AudioLike],
    ref_text: Optional[MaybeList[str]] = None,
    x_vector_only_mode: Union[bool, List[bool]] = False
)
```

This returns a `VoiceClonePromptItem` (or list of them) containing:
*   `ref_code`: Tokenized audio codes (for ICL mode).
*   `ref_spk_embedding`: Extracted speaker embedding.
*   `icl_mode`: Boolean flag derived from `x_vector_only_mode`.

**Sources:** [qwen_tts/inference/qwen3_tts_model.py:40-52](), [qwen_tts/inference/qwen3_tts_model.py:381-390]()

### Reusable Prompt Workflow

```mermaid
sequenceDiagram
    participant User
    participant Model as Qwen3TTSModel
    participant Prompt as create_voice_clone_prompt
    participant Gen as generate_voice_clone
    
    User->>Prompt: ref_audio, ref_text
    Prompt->>Model: Extract features (ECAPA-TDNN + Tokenizer)
    Model-->>Prompt: ref_spk_embedding, ref_code
    Prompt-->>User: VoiceClonePromptItem
    
    Note over User,Gen: Reusing prompt for multiple sentences
    
    loop Every Sentence
        User->>Gen: text, voice_clone_prompt=VoiceClonePromptItem
        Gen->>Model: generate(..., voice_clone_prompt=...)
        Model-->>User: wav, sr
    end
```

**Sources:** [qwen_tts/inference/qwen3_tts_model.py:381-438](), [examples/test_model_12hz_base.py:108-124]()

## Usage Patterns

The API supports single-speaker and multi-speaker batching:

### Pattern 1: Direct Single Reference

```python
wavs, sr = model.generate_voice_clone(
    text="Hello world",
    language="English",
    ref_audio="speaker_ref.wav",
    ref_text="This is what the speaker said."
)
```
**Sources:** [examples/test_model_12hz_base.py:97-104]()

### Pattern 2: Single Reference, Batch Texts (Reusable)

```python
# Pre-process once
prompt = model.create_voice_clone_prompt(
    ref_audio="speaker_ref.wav",
    ref_text="Transcript of ref."
)

# Generate batch
wavs, sr = model.generate_voice_clone(
    text=["Sentence one", "Sentence two"],
    language=["English", "English"],
    voice_clone_prompt=prompt
)
```
**Sources:** [examples/test_model_12hz_base.py:140-156]()

### Pattern 3: Batch References, Batch Texts

```python
wavs, sr = model.generate_voice_clone(
    text=["Text for speaker A", "Text for speaker B"],
    language=["English", "Chinese"],
    ref_audio=["ref_A.wav", "ref_B.wav"],
    ref_text=["Transcript A", "Transcript B"]
)
```
**Sources:** [examples/test_model_12hz_base.py:159-169]()

## Parameter Reference

### Generation Configuration

Parameters passed via `**kwargs` control the decoding process of the `Talker` and `SubTalker` modules.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `max_new_tokens` | `int` | `2048` | Maximum length of generated audio codes. |
| `do_sample` | `bool` | `True` | Whether to use sampling for the main Talker model. |
| `temperature` | `float` | `0.9` | Randomness control for the Talker model. |
| `repetition_penalty` | `float` | `1.05` | Penalty for repeating audio codes. |
| `subtalker_dosample` | `bool` | `True` | Whether to use sampling for the Code Predictor. |
| `subtalker_temperature`| `float` | `0.9` | Randomness for the Code Predictor. |

**Sources:** [examples/test_model_12hz_base.py:78-89](), [qwen_tts/inference/qwen3_tts_model.py:120-121]()

## Data Flow: Code Entity Space

The following diagram maps the logical flow to specific code entities within the `qwen_tts` package.

```mermaid
flowchart TB
    Input["text, ref_audio, ref_text"] --> ModelWrapper["Qwen3TTSModel<br/>(inference/qwen3_tts_model.py)"]
    
    subgraph "Preprocessing"
        ModelWrapper --> Proc["Qwen3TTSProcessor<br/>(core/models/qwen3_tts_processor.py)"]
        Proc --> AudioEnc["Speaker Encoder<br/>(ECAPA-TDNN)"]
        Proc --> Tokenizer["Qwen3TTSTokenizer<br/>(core/tokenizers)"]
    end
    
    subgraph "Core Inference"
        ModelWrapper --> CoreModel["Qwen3TTSForConditionalGeneration<br/>(core/models/qwen3_tts_model.py)"]
        CoreModel --> Talker["Talker Model<br/>(LLM-based code generator)"]
        Talker --> SubTalker["Sub-Talker<br/>(Code Predictor)"]
    end
    
    SubTalker --> Codes["Audio Codes"]
    Codes --> TokenizerDecode["Tokenizer.decode()"]
    TokenizerDecode --> Output["WAV (numpy)"]
```

**Sources:** [qwen_tts/inference/qwen3_tts_model.py:29-30](), [qwen_tts/inference/qwen3_tts_model.py:70-81](), [qwen_tts/inference/qwen3_tts_model.py:440-520]()

---

# Page: Custom Voice Generation API

# Custom Voice Generation API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/test_model_12hz_custom_voice.py](examples/test_model_12hz_custom_voice.py)
- [qwen_tts/inference/qwen3_tts_model.py](qwen_tts/inference/qwen3_tts_model.py)

</details>



This page documents the `generate_custom_voice` method for the CustomVoice model variants. This API enables text-to-speech synthesis using premium curated speakers with optional instruction-based control over vocal characteristics such as emotion, tone, and speaking style.

**Scope**: This page covers the CustomVoice API only. For voice cloning from reference audio, see [Voice Cloning API](#5.2). For generating voices from natural language descriptions, see [Voice Design API](#5.4). For general model loading, see [Loading Models](#5.1).

## Overview

The CustomVoice model variants (e.g., `Qwen3-TTS-12Hz-1.7B-CustomVoice`) provide access to 9 professionally recorded speakers across multiple languages and dialects. Unlike the Base model which requires reference audio, CustomVoice models use predefined speaker identities that can be selected by name.

### Key Capabilities

| Feature | Support |
|---------|---------|
| Premium Speakers | 9 curated voices (Vivian, Serena, Uncle_Fu, Dylan, Eric, Ryan, Aiden, Ono_Anna, Sohee) |
| Languages | 10 (Chinese, English, Japanese, Korean, German, French, Russian, Portuguese, Spanish, Italian) |
| Instruction Control | Yes (1.7B model only) |
| Batch Inference | Yes |

Sources: [qwen_tts/inference/qwen3_tts_model.py:54-68](), [examples/test_model_12hz_custom_voice.py:25-32]()

## Method Signature

The `generate_custom_voice` method is defined in the `Qwen3TTSModel` wrapper class.

```python
def generate_custom_voice(
    self,
    text: Union[str, List[str]],
    language: Union[str, List[str]] = "Auto",
    speaker: Union[str, List[str]] = None,
    instruct: Union[str, List[str]] = "",
    **kwargs,
) -> Tuple[List[np.ndarray], int]:
```

### Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `text` | `str` or `List[str]` | Yes | Input text to synthesize. Can be a single string or list of strings for batch processing. |
| `language` | `str` or `List[str]` | No | Target language. Use `"Auto"` for automatic detection, or specify explicitly (e.g., `"Chinese"`, `"English"`). Default: `"Auto"`. |
| `speaker` | `str` or `List[str]` | Yes | Speaker identity. Must be one of the 9 supported speakers (e.g., `"Vivian"`). |
| `instruct` | `str` or `List[str]` | No | Natural language instruction for vocal control (e.g., `"用特别愤怒的语气说"`). Only effective on 1.7B model. |
| `**kwargs` | Various | No | Additional generation parameters forwarded to the underlying model's `generate` method. |

### Returns

| Return Value | Type | Description |
|--------------|------|-------------|
| `wavs` | `List[numpy.ndarray]` | List of audio waveforms (one per input text). |
| `sr` | `int` | Sample rate in Hz (determined by the model's configuration). |

Sources: [qwen_tts/inference/qwen3_tts_model.py:321-332](), [examples/test_model_12hz_custom_voice.py:38-43]()

## API Call Flow

The following diagram illustrates the data flow from the high-level `Qwen3TTSModel.generate_custom_voice` call down to the core model components.

```mermaid
sequenceDiagram
    participant User
    participant Wrapper["Qwen3TTSModel"]
    participant Proc["Qwen3TTSProcessor"]
    participant Model["Qwen3TTSForConditionalGeneration"]
    participant Tok["Qwen3TTSTokenizer"]
    
    User->>Wrapper: generate_custom_voice(text, language, speaker, instruct)
    
    Wrapper->>Wrapper: _validate_speakers(speaker)
    Wrapper->>Wrapper: _validate_languages(language)
    
    Wrapper->>Proc: __call__(text, language, speaker, instruct)
    Note over Proc: Formats inputs into model-ready tensors
    Proc->>Wrapper: model_inputs (input_ids, speaker_id, etc.)
    
    Wrapper->>Model: generate(**model_inputs, **kwargs)
    Note over Model: Runs Transformer-based<br/>audio code prediction
    Model->>Wrapper: audio_codes (torch.Tensor)
    
    Wrapper->>Tok: decode(audio_codes)
    Tok->>Wrapper: waveforms (np.ndarray)
    
    Wrapper->>User: (wavs, sample_rate)
```

Sources: [qwen_tts/inference/qwen3_tts_model.py:334-393](), [qwen_tts/inference/qwen3_tts_model.py:141-187]()

## Premium Speaker Catalog

The CustomVoice models include 9 professionally recorded speakers. Each speaker has a native language optimized for best quality, though all speakers can speak any of the 10 supported languages.

| Speaker | Native Language |
|---------|-----------------|
| `Vivian` | Chinese (Mandarin) |
| `Serena` | Chinese (Mandarin) |
| `Uncle_Fu` | Chinese (Mandarin) |
| `Dylan` | Chinese (Beijing Dialect) |
| `Eric` | Chinese (Sichuan Dialect) |
| `Ryan` | English |
| `Aiden` | English |
| `Ono_Anna` | Japanese |
| `Sohee` | Korean |

Sources: [examples/test_model_12hz_custom_voice.py:41-54]()

## Retrieving Supported Speakers and Languages

The model provides helper methods to query available speakers and languages at runtime by calling internal methods on the underlying `Qwen3TTSForConditionalGeneration` instance.

```python
# Get list of supported speakers
# Internally calls model.get_supported_speakers()
speakers = tts._supported_speakers_set()

# Get list of supported languages
# Internally calls model.get_supported_languages()
languages = tts._supported_languages_set()
```

Sources: [qwen_tts/inference/qwen3_tts_model.py:123-140]()

## Instruction Control

The 1.7B CustomVoice model supports natural language instructions to control vocal characteristics. These instructions are processed by the `Qwen3TTSProcessor` and appended to the text prompt to condition the generation.

### Instruction Format
- **Language**: Instructions can be in any supported language (Chinese, English, etc.).
- **Empty String**: Pass `""` or omit the parameter for default neutral delivery.

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        T["Text: 'Hello'"]
        I["Instruct: 'Very happy'"]
    end

    subgraph "Code Entity Space"
        P["Qwen3TTSProcessor"]
        M["Qwen3TTSForConditionalGeneration"]
        G["generate() method"]
    end

    T --> P
    I --> P
    P -- "formatted prompt" --> M
    M -- "audio codes" --> G
```

Sources: [qwen_tts/inference/qwen3_tts_model.py:334-360](), [examples/test_model_12hz_custom_voice.py:42]()

## Usage Examples

### Single Inference with Instruction

```python
import torch
import soundfile as sf
from qwen_tts import Qwen3TTSModel

# Initialize model
tts = Qwen3TTSModel.from_pretrained(
    "Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice",
    device_map="cuda:0",
    dtype=torch.bfloat16,
)

# Generate with instruction
wavs, sr = tts.generate_custom_voice(
    text="其实我真的有发现，我是一个特别善于观察别人情绪的人。",
    language="Chinese",
    speaker="Vivian",
    instruct="用特别愤怒的语气说",
)

sf.write("output.wav", wavs[0], sr)
```

Sources: [examples/test_model_12hz_custom_voice.py:27-49]()

### Batch Inference

The API supports processing multiple requests in parallel by passing lists to the arguments.

```python
texts = ["Hello world.", "She said she would be here."]
languages = ["English", "English"]
speakers = ["Ryan", "Ryan"]
instructs = ["", "Very happy."]

wavs, sr = tts.generate_custom_voice(
    text=texts,
    language=languages,
    speaker=speakers,
    instruct=instructs,
    max_new_tokens=2048,
)
```

Sources: [examples/test_model_12hz_custom_voice.py:52-66]()

## Parameter Mapping and Data Flow

The following diagram maps user-provided parameters to the internal `Qwen3TTSProcessor` and model inputs.

```mermaid
flowchart TD
    subgraph "Input Parameters"
        text["text"]
        lang["language"]
        spk["speaker"]
        inst["instruct"]
    end

    subgraph "Qwen3TTSProcessor.__call__"
        direction TB
        format["Format Text + Instruct"]
        spk_id["Lookup Speaker ID"]
        enc["Tokenize Prompt"]
    end

    subgraph "Model Inputs"
        input_ids["input_ids"]
        speaker_id["speaker_id"]
    end

    text --> format
    inst --> format
    spk --> spk_id
    format --> enc
    enc --> input_ids
    spk_id --> speaker_id
    lang --> enc
```

Sources: [qwen_tts/inference/qwen3_tts_model.py:334-360]()

## Performance Characteristics

### Inference Speed
The `generate_custom_voice` method is optimized for low-latency generation. On a modern GPU (e.g., A100), single-sentence generation typically takes under 500ms.

### Memory Requirements
- **1.7B Model**: Requires ~8GB VRAM in `bfloat16`.
- **0.6B Model**: Requires ~4GB VRAM in `bfloat16`.

Sources: [examples/test_model_12hz_custom_voice.py:27-32](), [examples/test_model_12hz_custom_voice.py:46-47]()

---

# Page: Voice Design API

# Voice Design API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/test_model_12hz_voice_design.py](examples/test_model_12hz_voice_design.py)
- [qwen_tts/inference/qwen3_tts_model.py](qwen_tts/inference/qwen3_tts_model.py)

</details>



This page documents the `generate_voice_design()` method, which enables speech synthesis driven by natural language voice descriptions. This method is exclusive to the VoiceDesign model variant (e.g., `Qwen3-TTS-12Hz-1.7B-VoiceDesign`). For generating speech with predefined speakers, see [Custom Voice Generation API](5.3). For voice cloning from reference audio, see [Voice Cloning API](5.2).

**Sources:** [qwen_tts/inference/qwen3_tts_model.py:636-728]()

---

## Overview

The Voice Design API allows users to create synthesized speech by describing the desired voice characteristics in natural language rather than providing reference audio or selecting from predefined speakers. The `instruct` parameter accepts descriptive text specifying attributes such as age, gender, emotion, speaking style, pitch, and timbre.

**Key Capabilities:**
- Generate voices from textual descriptions without reference audio.
- Control multiple acoustic attributes simultaneously (timbre, emotion, prosody, speaking rate).
- Support for 10 languages (Chinese, English, Japanese, Korean, German, French, Russian, Portuguese, Spanish, Italian).
- Single and batch inference.
- Configurable generation parameters for both the main talker and the sub-talker (12Hz models).

**Sources:** [qwen_tts/inference/qwen3_tts_model.py:636-645](), [examples/test_model_12hz_voice_design.py:38-69]()

---

## Method Signature

The primary entry point is defined in the `Qwen3TTSModel` wrapper class:

```python
def generate_voice_design(
    self,
    text: Union[str, List[str]],
    instruct: Union[str, List[str]],
    language: Union[str, List[str]] = None,
    non_streaming_mode: bool = True,
    **kwargs,
) -> Tuple[List[np.ndarray], int]
```

**Sources:** [qwen_tts/inference/qwen3_tts_model.py:637-644]()

---

## Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `text` | `str` or `List[str]` | Required | Text(s) to synthesize into speech. |
| `instruct` | `str` or `List[str]` | Required | Natural language description(s) of the desired voice. Empty string `""` is allowed. |
| `language` | `str` or `List[str]` | `None` | Language(s) for each sample. If `None`, defaults to `"Auto"`. Validated against `model.get_supported_languages()`. |
| `non_streaming_mode` | `bool` | `True` | If `False`, simulates streaming text input (passed to `model.generate`). |
| `do_sample` | `bool` | From config | Whether to use sampling for the main talker. |
| `top_k` | `int` | From config | Top-k sampling parameter for the main talker. |
| `top_p` | `float` | From config | Top-p (nucleus) sampling parameter for the main talker. |
| `temperature` | `float` | From config | Sampling temperature for the main talker. |
| `repetition_penalty` | `float` | From config | Penalty to reduce repeated tokens. |
| `subtalker_dosample` | `bool` | From config | Enable sampling for sub-talker (12Hz tokenizer only). |
| `subtalker_top_k` | `int` | From config | Top-k for sub-talker sampling. |
| `subtalker_top_p` | `float` | From config | Top-p for sub-talker sampling. |
| `subtalker_temperature` | `float` | From config | Temperature for sub-talker sampling. |
| `max_new_tokens` | `int` | From config | Maximum number of codec tokens to generate. |

**Returns:** `Tuple[List[np.ndarray], int]` — A tuple of `(wavs, sample_rate)` where `wavs` is a list of float32 numpy arrays and `sample_rate` is the audio sampling rate (24000 Hz).

**Sources:** [qwen_tts/inference/qwen3_tts_model.py:648-681](), [qwen_tts/inference/qwen3_tts_model.py:287-352]()

---

## Instruction Format

The `instruct` parameter accepts natural language descriptions. Effective instructions can specify:

*   **Gender and Age:** "male, 17 years old", "warm Korean female voice".
*   **Timbre:** "tenor range", "low, mellow timbre", "slightly husky brightness".
*   **Emotion:** "incredulous tone", "hint of panic", "体现撒娇稚嫩的萝莉女声" (coquettish loli voice).
*   **Prosody:** "音调偏高且起伏明显" (high pitch with obvious fluctuations).
*   **Speaking Style:** "gaining confidence", "deeper breath support".

**Sources:** [examples/test_model_12hz_voice_design.py:39-59]()

---

## Usage Examples

### Single Sample Generation

```python
import torch
import soundfile as sf
from qwen_tts import Qwen3TTSModel

tts = Qwen3TTSModel.from_pretrained(
    "Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign",
    device_map="cuda:0",
    dtype=torch.bfloat16,
)

wavs, sr = tts.generate_voice_design(
    text="哥哥，你回来啦，人家等了你好久好久了，要抱抱！",
    language="Chinese",
    instruct="体现撒娇稚嫩的萝莉女声，音调偏高且起伏明显，营造出黏人、做作又刻意卖萌的听觉效果。",
)
sf.write("output.wav", wavs[0], sr)
```

**Sources:** [examples/test_model_12hz_voice_design.py:23-48]()

### Batch Generation

```python
texts = ["Hello world", "How are you?"]
languages = ["English", "English"]
instructs = ["A deep male voice", "A cheerful female voice"]

wavs, sr = tts.generate_voice_design(
    text=texts,
    language=languages,
    instruct=instructs,
    max_new_tokens=2048,
)
```

**Sources:** [examples/test_model_12hz_voice_design.py:51-69]()

---

## Voice Design Processing Flow

The following diagram illustrates the data flow from high-level natural language inputs to the underlying code entities and the `Qwen3TTSForConditionalGeneration.generate` call.

### Natural Language to Code Entity Space

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Text["Input Text: 'Hello world'"]
        NL_Instruct["Input Instruction: 'Warm voice'"]
        NL_Lang["Language: 'English'"]
    end

    subgraph "Code Entity Space (qwen_tts/inference/qwen3_tts_model.py)"
        Model["Qwen3TTSModel"]
        Validate["_validate_languages()"]
        BuildText["_build_assistant_text()"]
        BuildInstruct["_build_instruct_text()"]
        Tokenize["_tokenize_texts()"]
        MergeKwargs["_merge_generate_kwargs()"]
    end

    subgraph "Core Model Space (qwen_tts/core/models.py)"
        CoreGen["Qwen3TTSForConditionalGeneration.generate()"]
    end

    NL_Text --> Model
    NL_Instruct --> Model
    NL_Lang --> Model
    
    Model --> Validate
    Model --> BuildText
    Model --> BuildInstruct
    
    BuildText --> Tokenize
    BuildInstruct --> Tokenize
    
    Tokenize --> CoreGen
    MergeKwargs --> CoreGen
```

**Sources:** [qwen_tts/inference/qwen3_tts_model.py:686-728](), [qwen_tts/inference/qwen3_tts_model.py:269-276]()

### Internal Execution Flow

This diagram details the logic inside `generate_voice_design` and how it interacts with the `Qwen3TTSProcessor`.

```mermaid
graph TD
    Start["generate_voice_design()"] --> CheckType["Verify tts_model_type == 'voice_design'"]
    CheckType --> Normalize["_ensure_list() for inputs"]
    Normalize --> ValLang["_validate_languages()"]
    
    ValLang --> TemplateText["Wrap text in Assistant Template<br/>&lt;|im_start|&gt;assistant\n{text}&lt;|im_end|&gt;\n&lt;|im_start|&gt;assistant\n"]
    ValLang --> TemplateInst["Wrap instruct in User Template<br/>&lt;|im_start|&gt;user\n{instruct}&lt;|im_end|&gt;\n"]
    
    TemplateText --> Proc["Qwen3TTSProcessor.tokenizer"]
    TemplateInst --> Proc
    
    Proc --> Gen["Qwen3TTSForConditionalGeneration.generate()"]
    Gen --> Dec["Qwen3TTSTokenizer.decode()"]
    Dec --> End["Return (wavs, sample_rate)"]
```

**Sources:** [qwen_tts/inference/qwen3_tts_model.py:686-728](), [qwen_tts/inference/qwen3_tts_model.py:269-276]()

---

## Implementation Details

### Model Type Validation
The method performs a strict check on `self.model.tts_model_type`. If the model is not configured as `"voice_design"`, it raises a `ValueError` to prevent invalid inference attempts.

**Sources:** [qwen_tts/inference/qwen3_tts_model.py:686-692]()

### Template Construction
The system uses chat-style templates to distinguish between the synthesis content and the voice design instructions:
*   **Assistant Text:** `_build_assistant_text` appends the `<|im_start|>assistant` header to the target text.
*   **Instruction Text:** `_build_instruct_text` wraps the instruction in `<|im_start|>user` and `<|im_end|>` tags.

**Sources:** [qwen_tts/inference/qwen3_tts_model.py:269-276]()

### Batch Processing and Broadcasting
If `text` is a list but `language` or `instruct` are single strings, the method automatically broadcasts the single values to match the batch size of `text`. This is handled by `_ensure_list` and subsequent length validation.

**Sources:** [qwen_tts/inference/qwen3_tts_model.py:694-704]()

### Parameter Merging
Generation parameters (like `temperature` or `top_p`) are resolved using `_merge_generate_kwargs`. This method prioritizes:
1.  Explicitly passed `kwargs`.
2.  Defaults from the model's `generate_config` (loaded from `generate_config.json`).
3.  Hard-coded fallback values defined in the class.

**Sources:** [qwen_tts/inference/qwen3_tts_model.py:287-352](), [qwen_tts/inference/qwen3_tts_model.py:717]()

---

# Page: Tokenizer API

# Tokenizer API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/test_tokenizer_12hz.py](examples/test_tokenizer_12hz.py)
- [qwen_tts/inference/qwen3_tts_tokenizer.py](qwen_tts/inference/qwen3_tts_tokenizer.py)

</details>



This document describes the `Qwen3TTSTokenizer` class API for encoding audio into discrete codes and decoding codes back to audio. The tokenizer is used for audio compression, transport, and training data preparation.

**Sources:** [qwen_tts/inference/qwen3_tts_tokenizer.py:44-411](), [examples/test_tokenizer_12hz.py:20-65]()

## Overview

The `Qwen3TTSTokenizer` class wraps the neural audio codec models (`Qwen3TTSTokenizerV1Model` and `Qwen3TTSTokenizerV2Model`) and provides a HuggingFace-style interface for encoding and decoding audio.

**Architecture:**
- **V1 (25Hz)**: Uses `Qwen3TTSTokenizerV1Model` [qwen_tts/inference/qwen3_tts_tokenizer.py:81-82]() with `WhisperEncoderVQ` encoder and `DiT + BigVGAN` decoder.
- **V2 (12Hz)**: Uses `Qwen3TTSTokenizerV2Model` [qwen_tts/inference/qwen3_tts_tokenizer.py:84-85]() with `MimiModel` encoder and custom decoder with `SplitResidualVQ`.

**Technical specifications (V2 12Hz):**
- **Frame rate**: 12 Hz (2000 waveform samples per code frame) [qwen_tts/inference/qwen3_tts_tokenizer.py:395-402]().
- **Codebooks**: 16 parallel quantizers [qwen_tts/inference/qwen3_tts_tokenizer.py:237-237]().
- **Input/Output sample rate**: 24000 Hz [qwen_tts/inference/qwen3_tts_tokenizer.py:377-393]().

**Primary use cases:**
1. Training data preparation via discrete code extraction.
2. Audio compression for storage/transmission.
3. Internal use by `Qwen3TTSModel` during voice cloning.

**Sources:** [qwen_tts/inference/qwen3_tts_tokenizer.py:44-55](), [qwen_tts/inference/qwen3_tts_tokenizer.py:81-85]()

## Data Flow and Class Structure

The following diagram bridges the natural language concepts of audio processing to the specific code entities in the `Qwen3TTSTokenizer`.

**Diagram: Qwen3TTSTokenizer Entity Mapping and Data Flow**

```mermaid
graph TD
    subgraph "Natural Language Space"
        InputAudio["Audio Source (Path, URL, B64, Array)"]
        AudioCodes["Discrete Audio Tokens"]
        OutputWav["Reconstructed Waveform"]
    end

    subgraph "Code Entity Space (qwen_tts.inference)"
        TokenizerClass["Qwen3TTSTokenizer"]
        LoadAudio["load_audio()"]
        Normalize["_normalize_audio_inputs()"]
        Encode["encode()"]
        Decode["decode()"]
        
        subgraph "Internal Components"
            AutoFE["AutoFeatureExtractor"]
            AutoM["AutoModel (V1 or V2)"]
        end
    end

    InputAudio --> LoadAudio
    LoadAudio --> Normalize
    Normalize --> AutoFE
    AutoFE --> Encode
    Encode --> AutoM
    AutoM --> AudioCodes
    
    AudioCodes --> Decode
    Decode --> AutoM
    AutoM --> OutputWav
```

**Sources:** [qwen_tts/inference/qwen3_tts_tokenizer.py:44-55](), [qwen_tts/inference/qwen3_tts_tokenizer.py:122-159](), [qwen_tts/inference/qwen3_tts_tokenizer.py:208-257]()

## Loading the Tokenizer

### from_pretrained Class Method

The `Qwen3TTSTokenizer.from_pretrained()` method initializes the tokenizer by loading the model and feature extractor using HuggingFace `transformers` logic.

**Method signature:**
```python
@classmethod
def from_pretrained(cls, pretrained_model_name_or_path: str, **kwargs) -> "Qwen3TTSTokenizer"
```

**Implementation details:**
1. Registers `Qwen3TTSTokenizerV1Config` and `Qwen3TTSTokenizerV2Config` with `AutoConfig` [qwen_tts/inference/qwen3_tts_tokenizer.py:81-84]().
2. Registers model classes with `AutoModel` [qwen_tts/inference/qwen3_tts_tokenizer.py:82-85]().
3. Loads `AutoFeatureExtractor` and `AutoModel` from the provided path [qwen_tts/inference/qwen3_tts_tokenizer.py:87-88]().
4. Automatically detects the device from model parameters [qwen_tts/inference/qwen3_tts_tokenizer.py:91-97]().

**Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `pretrained_model_name_or_path` | `str` | HuggingFace repo ID or local directory [qwen_tts/inference/qwen3_tts_tokenizer.py:69-70](). |
| `**kwargs` | `Any` | Forwarded to `AutoModel.from_pretrained()` (e.g., `device_map`, `torch_dtype`) [qwen_tts/inference/qwen3_tts_tokenizer.py:71-73](). |

**Sources:** [qwen_tts/inference/qwen3_tts_tokenizer.py:63-99](), [examples/test_tokenizer_12hz.py:26-29]()

## Encoding Audio

### encode Method

The `encode()` method converts audio waveforms into discrete codes. It supports single or batch inputs and handles normalization automatically.

**Method signature:**
```python
def encode(self, audios: AudioInput, sr: Optional[int] = None, return_dict: bool = True)
```

**Supported Input Formats (`AudioInput`):**
- **File path**: `str` (e.g., `"path/to/audio.wav"`) [qwen_tts/inference/qwen3_tts_tokenizer.py:37]().
- **URL**: `str` (e.g., `"http://example.com/audio.wav"`) [qwen_tts/inference/qwen3_tts_tokenizer.py:140-144]().
- **Base64**: `str` (raw or data URL) [qwen_tts/inference/qwen3_tts_tokenizer.py:145-148]().
- **NumPy Array**: `np.ndarray` (requires `sr` parameter) [qwen_tts/inference/qwen3_tts_tokenizer.py:38,194-195]().
- **Batch**: `List` of any of the above [qwen_tts/inference/qwen3_tts_tokenizer.py:39-40]().

**Return types:**
- **V2 (12Hz)**: Returns an object with `audio_codes` (List of `torch.LongTensor` with shape `[T, 16]`) [qwen_tts/inference/qwen3_tts_tokenizer.py:237-238]().
- **V1 (25Hz)**: Returns an object with `audio_codes`, `xvectors`, and `ref_mels` [qwen_tts/inference/qwen3_tts_tokenizer.py:230-235]().

**Sources:** [qwen_tts/inference/qwen3_tts_tokenizer.py:36-41](), [qwen_tts/inference/qwen3_tts_tokenizer.py:208-257](), [examples/test_tokenizer_12hz.py:60-65]()

## Decoding Audio Codes

### decode Method

The `decode()` method reconstructs audio waveforms from discrete codes.

**Method signature:**
```python
def decode(self, encoded) -> Tuple[List[np.ndarray], int]
```

**Input Formats for `encoded`:**
1. **Encoder Output**: The direct return value of `encode()` [qwen_tts/inference/qwen3_tts_tokenizer.py:273-274]().
2. **Dictionary**: A dict containing `audio_codes` (and `xvectors`/`ref_mels` for V1) [qwen_tts/inference/qwen3_tts_tokenizer.py:276-281]().
3. **List of Dictionaries**: A list of the above for batch decoding [qwen_tts/inference/qwen3_tts_tokenizer.py:283-285]().

**Internal Logic for V2 (12Hz):**
- Extracts `audio_codes` and converts them to `torch.Tensor` [qwen_tts/inference/qwen3_tts_tokenizer.py:304-315]().
- Pads sequences for batch processing [qwen_tts/inference/qwen3_tts_tokenizer.py:317-318]().
- Calls `self.model.decode()` [qwen_tts/inference/qwen3_tts_tokenizer.py:339-340]().
- Returns a list of float32 NumPy arrays and the output sample rate [qwen_tts/inference/qwen3_tts_tokenizer.py:363-365]().

**Sources:** [qwen_tts/inference/qwen3_tts_tokenizer.py:259-365](), [examples/test_tokenizer_12hz.py:41-58]()

## Configuration and Metadata

The tokenizer provides helper methods to query the underlying model's configuration.

| Method | Return Type | Description |
|--------|-------------|-------------|
| `get_model_type()` | `str` | Returns `"qwen3_tts_tokenizer_12hz"` or `"qwen3_tts_tokenizer_25hz"` [qwen_tts/inference/qwen3_tts_tokenizer.py:367-375](). |
| `get_input_sample_rate()` | `int` | Returns the expected input sample rate (24000) [qwen_tts/inference/qwen3_tts_tokenizer.py:377-384](). |
| `get_output_sample_rate()` | `int` | Returns the reconstructed audio sample rate (24000) [qwen_tts/inference/qwen3_tts_tokenizer.py:386-393](). |
| `get_encode_downsample_rate()`| `int` | Samples per code frame (2000 for 12Hz) [qwen_tts/inference/qwen3_tts_tokenizer.py:395-402](). |
| `get_decode_upsample_rate()` | `int` | Reconstruction upsample factor (2000 for 12Hz) [qwen_tts/inference/qwen3_tts_tokenizer.py:404-411](). |

**Sources:** [qwen_tts/inference/qwen3_tts_tokenizer.py:367-411]()

## Implementation Detail: Audio Loading

The `load_audio` method handles the complexity of fetching and resampling audio from various sources.

**Diagram: Audio Loading Logic (`load_audio`)**

```mermaid
graph TD
    Input["Input String (x)"]
    IsURL{"_is_url(x)?"}
    IsB64{"_is_probably_base64(x)?"}
    
    FetchURL["urllib.request.urlopen()"]
    ReadBytes["sf.read(BytesIO)"]
    DecodeB64["_decode_base64_to_wav_bytes()"]
    LibrosaLoad["librosa.load(path)"]
    
    Mono["np.mean(axis=-1) if multi-channel"]
    Resample["librosa.resample(orig_sr -> target_sr)"]
    
    Input --> IsURL
    IsURL -- "Yes" --> FetchURL --> ReadBytes
    IsURL -- "No" --> IsB64
    IsB64 -- "Yes" --> DecodeB64 --> ReadBytes
    IsB64 -- "No" --> LibrosaLoad
    
    ReadBytes --> Mono
    LibrosaLoad --> Mono
    Mono --> Resample
```

**Sources:** [qwen_tts/inference/qwen3_tts_tokenizer.py:101-159]()

---

# Page: Fine-tuning Guide

# Fine-tuning Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [finetuning/README.md](finetuning/README.md)
- [finetuning/prepare_data.py](finetuning/prepare_data.py)
- [finetuning/sft_12hz.py](finetuning/sft_12hz.py)

</details>



This document provides an overview of the fine-tuning system for Qwen3-TTS Base models. Fine-tuning enables you to create custom speaker voices from your own audio data, transforming a Base model checkpoint into a CustomVoice model with a dedicated speaker ID.

**Scope:** This guide covers single-speaker fine-tuning for `Qwen3-TTS-12Hz-1.7B-Base` and `Qwen3-TTS-12Hz-0.6B-Base` models only [finetuning/README.md:1-10](). Multi-speaker fine-tuning is not currently supported.

**Related pages:**
- For detailed data preparation steps, see [Data Preparation](#6.1)
- For training process details, see [Training Process](#6.2)
- For using fine-tuned models, see [Using Fine-tuned Models](#6.3)

## Overview

Fine-tuning a Base model involves training the model on speaker-specific audio data to create a new speaker identity that can be reliably invoked via a speaker ID. The process consists of four stages: preparing training data in JSONL format, extracting audio codes using the tokenizer, training the model with speaker embedding extraction, and loading the resulting CustomVoice checkpoint.

### Fine-tuning Pipeline Architecture

```mermaid
graph TB
    subgraph "Input Data"
        RawJSON["train_raw.jsonl<br/>{audio, text, ref_audio}"]
    end
    
    subgraph "Stage 1: Data Preparation"
        PrepScript["prepare_data.py"]
        Tokenizer["Qwen3TTSTokenizer.encode()"]
        PrepJSON["train_with_codes.jsonl<br/>{audio, text, ref_audio, audio_codes}"]
    end
    
    subgraph "Stage 2: Training"
        SFTScript["sft_12hz.py"]
        BaseModel["Qwen3-TTS-12Hz-Base<br/>Pre-trained Checkpoint"]
        TTSDataset["TTSDataset<br/>Batch Loading"]
        TrainLoop["Training Loop<br/>speaker_encoder()<br/>talker.forward()<br/>code_predictor.forward_sub_talker()"]
        Checkpoint["checkpoint-epoch-N"]
    end
    
    subgraph "Stage 3: Model Conversion"
        ConfigUpdate["Update config.json<br/>tts_model_type: 'custom_voice'<br/>spk_id: {speaker_name: 3000}"]
        WeightUpdate["Update model.safetensors<br/>codec_embedding[3000] = speaker_emb"]
        CustomModel["CustomVoice Checkpoint"]
    end
    
    subgraph "Stage 4: Inference"
        LoadModel["Qwen3TTSModel.from_pretrained()"]
        Generate["generate_custom_voice()<br/>speaker='speaker_name'"]
        Output["Audio Output"]
    end
    
    RawJSON --> PrepScript
    PrepScript --> Tokenizer
    Tokenizer --> PrepJSON
    
    PrepJSON --> SFTScript
    BaseModel --> SFTScript
    SFTScript --> TTSDataset
    TTSDataset --> TrainLoop
    TrainLoop --> Checkpoint
    
    Checkpoint --> ConfigUpdate
    Checkpoint --> WeightUpdate
    ConfigUpdate --> CustomModel
    WeightUpdate --> CustomModel
    
    CustomModel --> LoadModel
    LoadModel --> Generate
    Generate --> Output
```

**Sources:** [finetuning/README.md:1-121](), [finetuning/prepare_data.py:1-72](), [finetuning/sft_12hz.py:1-162]()

The fine-tuning system modifies only the talker model weights while freezing the speaker encoder [finetuning/sft_12hz.py:82-113](). The trained speaker embedding is embedded directly into the `codec_embedding` layer at index 3000, eliminating the need for runtime speaker encoding during inference [finetuning/sft_12hz.py:155-156]().

## System Requirements

The fine-tuning system requires:

| Component | Requirement |
|-----------|-------------|
| **Python Package** | `qwen-tts` installed via pip [finetuning/README.md:3]() |
| **GPU Memory** | Sufficient for model size (1.7B or 0.6B) + batch processing |
| **PyTorch** | Compatible version with `torch.bfloat16` support [finetuning/sft_12hz.py:50]() |
| **Dependencies** | `accelerate`, `transformers`, `safetensors`, `flash-attn` [finetuning/sft_12hz.py:22-28]() |

**Sources:** [finetuning/README.md:1-10](), [finetuning/sft_12hz.py:22-28]()

## Fine-tuning Workflow

The complete workflow consists of four sequential stages, each handled by specific scripts and components:

### Workflow Components and Scripts

```mermaid
graph LR
    subgraph "prepare_data.py"
        PD_ArgParser["argparse.ArgumentParser<br/>device, tokenizer_model_path<br/>input_jsonl, output_jsonl"]
        PD_Tokenizer["Qwen3TTSTokenizer.from_pretrained()"]
        PD_Encode["tokenizer_12hz.encode()<br/>batch_audios"]
        PD_Output["Write output_jsonl<br/>with audio_codes"]
    end
    
    subgraph "sft_12hz.py"
        SFT_ArgParser["argparse.ArgumentParser<br/>init_model_path, output_model_path<br/>train_jsonl, batch_size<br/>lr, num_epochs, speaker_name"]
        SFT_Model["Qwen3TTSModel.from_pretrained()"]
        SFT_Dataset["TTSDataset<br/>collate_fn"]
        SFT_Train["Training Loop<br/>model.speaker_encoder()<br/>model.talker()<br/>model.talker.forward_sub_talker_finetune()"]
        SFT_Save["Save Checkpoint<br/>config.json update<br/>model.safetensors"]
    end
    
    subgraph "Inference"
        INF_Load["Qwen3TTSModel.from_pretrained()<br/>checkpoint-epoch-N"]
        INF_Gen["generate_custom_voice()<br/>speaker=speaker_name"]
    end
    
    PD_ArgParser --> PD_Tokenizer
    PD_Tokenizer --> PD_Encode
    PD_Encode --> PD_Output
    
    PD_Output --> SFT_ArgParser
    SFT_ArgParser --> SFT_Model
    SFT_Model --> SFT_Dataset
    SFT_Dataset --> SFT_Train
    SFT_Train --> SFT_Save
    
    SFT_Save --> INF_Load
    INF_Load --> INF_Gen
```

**Sources:** [finetuning/prepare_data.py:24-72](), [finetuning/sft_12hz.py:31-162]()

### Stage 1: Input Data Format

Training data must be provided as a JSONL file where each line contains a JSON object with three required fields [finetuning/README.md:12-20]():

| Field | Type | Description |
|-------|------|-------------|
| `audio` | string | Path to target training audio file (WAV format) |
| `text` | string | Transcript corresponding to the audio |
| `ref_audio` | string | Path to reference speaker audio (WAV format) |

**Important:** Using the same `ref_audio` file for all samples is strongly recommended for speaker consistency [finetuning/README.md:26-28](). For details, see [Data Preparation](#6.1).

**Sources:** [finetuning/README.md:12-29]()

### Stage 2: Audio Code Extraction

The `prepare_data.py` script uses `Qwen3TTSTokenizer` to encode audio files and extract discrete audio codes [finetuning/prepare_data.py:32-54](). This preprocessing step is essential because the training loop requires pre-computed audio codes rather than raw audio. For details, see [Data Preparation](#6.1).

**Key operations in prepare_data.py:**
- [prepare_data.py:32-35](): Load `Qwen3TTSTokenizer.from_pretrained()`.
- [prepare_data.py:43-54](): Batch audio files for efficient encoding (batch size 32).
- [prepare_data.py:49](): Call `tokenizer_12hz.encode(batch_audios)` to extract audio codes.

**Sources:** [finetuning/README.md:31-41](), [finetuning/prepare_data.py:1-72]()

### Stage 3: Training Execution

The `sft_12hz.py` script orchestrates the fine-tuning process using the Hugging Face `accelerate` library [finetuning/sft_12hz.py:44](). For details, see [Training Process](#6.2).

**Training parameters [finetuning/sft_12hz.py:34-42]():**

| Parameter | Default | Description |
|-----------|---------|-------------|
| `init_model_path` | Qwen/Qwen3-TTS-12Hz-1.7B-Base | Pre-trained Base model path |
| `output_model_path` | output | Directory for checkpoint storage |
| `train_jsonl` | (required) | Path to prepared JSONL with audio_codes |
| `batch_size` | 2 | Training batch size per device |
| `lr` | 2e-5 | Learning rate for AdamW optimizer |
| `num_epochs` | 3 | Number of training epochs |
| `speaker_name` | speaker_test | Name for the custom speaker ID |

**Sources:** [finetuning/README.md:44-63](), [finetuning/sft_12hz.py:34-42]()

### Stage 4: Using Fine-tuned Models

After training, checkpoints are saved as `checkpoint-epoch-N` directories [finetuning/README.md:59-63](). Each checkpoint is a complete CustomVoice model that can be loaded directly with `Qwen3TTSModel.from_pretrained()`. For details, see [Using Fine-tuned Models](#6.3).

**Sources:** [finetuning/README.md:66-86]()

## Training Architecture Details

### Forward Pass and Loss Computation

The training loop in [sft_12hz.py:70-113]() performs several key operations per batch, including speaker embedding extraction via `model.speaker_encoder()` [finetuning/sft_12hz.py:82](), injection of the embedding into the talker's input [finetuning/sft_12hz.py:91](), and computation of a combined loss using `forward_sub_talker_finetune` [finetuning/sft_12hz.py:111-113]().

**Sources:** [finetuning/sft_12hz.py:70-122]()

### Checkpoint Structure Transformation

After each epoch, `sft_12hz.py` saves a checkpoint converted from Base format to CustomVoice format by updating the `config.json` [finetuning/sft_12hz.py:130-145]() and modifying the `model.safetensors` to include the trained speaker embedding at index 3000 [finetuning/sft_12hz.py:155-158]().

**Sources:** [finetuning/sft_12hz.py:126-158]()

## One-Click Shell Script

A complete example script for automated fine-tuning is provided in [finetuning/README.md:90-121](). This script automates the entire workflow from raw data to trained checkpoint.

**Sources:** [finetuning/README.md:88-121]()

---

# Page: Data Preparation

# Data Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [finetuning/README.md](finetuning/README.md)
- [finetuning/dataset.py](finetuning/dataset.py)
- [finetuning/prepare_data.py](finetuning/prepare_data.py)
- [finetuning/sft_12hz.py](finetuning/sft_12hz.py)

</details>



## Purpose and Scope

This page documents the data preparation process required before fine-tuning Qwen3-TTS Base models. The preparation step converts raw training data into a format optimized for the training pipeline by pre-extracting audio codes using the `Qwen3-TTS-Tokenizer-12Hz`. This process is a prerequisite for the actual training described in [Training Process]().

For information about using fine-tuned models after training completes, see [Using Fine-tuned Models](). For general fine-tuning overview, see [Fine-tuning Guide]().

---

## Input JSONL Format

The raw training data must be provided as a JSONL file where each line contains a single JSON object representing one training sample. Three fields are required for each sample:

| Field | Type | Description |
|-------|------|-------------|
| `audio` | string | Path to the target training audio file (WAV format) |
| `text` | string | Exact transcript corresponding to the target audio |
| `ref_audio` | string | Path to the reference speaker audio file (WAV format) |

### Example Input

```jsonl
{"audio":"./data/utt0001.wav","text":"其实我真的有发现，我是一个特别善于观察别人情绪的人。","ref_audio":"./data/ref.wav"}
{"audio":"./data/utt0002.wav","text":"She said she would be here by noon.","ref_audio":"./data/ref.wav"}
```

### Reference Audio Strategy

The `ref_audio` field serves as the speaker reference that the fine-tuned model will use to extract speaker embeddings during training [finetuning/sft_12hz.py:82](). The official recommendation is to use the **same reference audio file across all training samples** [finetuning/README.md:27-28](). This approach provides several benefits:

- **Consistency**: Ensures the model learns a single, coherent speaker identity.
- **Stability**: Reduces variability in speaker embedding extraction during training.
- **Quality**: Improves the final model's ability to generate consistent voice characteristics.

The reference audio should be a clean recording (3-10 seconds) representative of the target speaker's voice characteristics [finetuning/README.md:26-29]().

**Sources:** [finetuning/README.md:12-29](), [finetuning/sft_12hz.py:82]()

---

## Audio Code Extraction Overview

Before training, the system pre-extracts **audio codes** from each target audio file. Audio codes are discrete token representations of the acoustic signal produced by the `Qwen3-TTS-Tokenizer-12Hz` encoder [README.md:52](). This tokenizer compresses audio into 16 codebooks of discrete codes at a 12Hz frame rate.

### Why Pre-extract Audio Codes?

Pre-extraction serves two purposes:

1. **Training Efficiency**: The tokenizer encoding is computationally expensive. By extracting codes once during preparation, the training loop can load pre-computed codes directly, significantly accelerating training.
2. **Determinism**: Ensures identical encoded representations across training epochs, eliminating variability from on-the-fly encoding.

### Audio Code Structure

For the 12Hz tokenizer, each audio file is encoded into a 2D tensor:

- **Dimensions**: `(sequence_length, 16)` where 16 is the number of codebooks.
- **Values**: Integer codes representing quantized acoustic features.
- **Frame Rate**: 12 codes per second of audio.

**Sources:** [README.md:52](), [finetuning/README.md:31-42]()

---

## The prepare_data.py Script

The `prepare_data.py` script orchestrates the audio code extraction process. It loads the `Qwen3TTSTokenizer` model, processes audio files in batches, and generates an enriched JSONL file containing the extracted codes [finetuning/prepare_data.py:24-72]().

### Command-Line Interface

```bash
python prepare_data.py \
  --device cuda:0 \
  --tokenizer_model_path Qwen/Qwen3-TTS-Tokenizer-12Hz \
  --input_jsonl train_raw.jsonl \
  --output_jsonl train_with_codes.jsonl
```

| Argument | Description | Default |
|----------|-------------|---------|
| `--device` | Device for tokenizer inference | `cuda:0` |
| `--tokenizer_model_path` | HuggingFace model ID or local path | `Qwen/Qwen3-TTS-Tokenizer-12Hz` |
| `--input_jsonl` | Path to input JSONL file (raw format) | Required |
| `--output_jsonl` | Path to output JSONL file (with codes) | Required |

### Processing Flow

```mermaid
graph TB
    InputJSONL["Input JSONL File<br/>(audio, text, ref_audio)"]
    LoadTokenizer["Qwen3TTSTokenizer<br/>from_pretrained()"]
    ReadLines["Read and Parse<br/>JSON Lines"]
    BatchAccumulator["Batch Accumulator<br/>(BATCH_INFER_NUM=32)"]
    EncodeAudios["tokenizer.encode()<br/>Extract Audio Codes"]
    AttachCodes["Attach audio_codes<br/>to JSON Objects"]
    OutputJSONL["Output JSONL File<br/>(audio, text, ref_audio, audio_codes)"]
    
    InputJSONL --> ReadLines
    LoadTokenizer --> EncodeAudios
    ReadLines --> BatchAccumulator
    BatchAccumulator -->|Batch Full| EncodeAudios
    EncodeAudios --> AttachCodes
    AttachCodes --> OutputJSONL
    BatchAccumulator -->|More Lines| BatchAccumulator
```

**Batch Processing Logic**

The script processes audio files in batches of 32 (`BATCH_INFER_NUM`) to maximize GPU utilization [finetuning/prepare_data.py:22]():

1. **Accumulation Phase**: Collects up to 32 audio file paths [finetuning/prepare_data.py:43-48]().
2. **Encoding Phase**: Invokes `tokenizer_12hz.encode(batch_audios)` to process the batch [finetuning/prepare_data.py:49]().
3. **Attachment Phase**: Converts tensor codes to lists and attaches to corresponding JSON objects [finetuning/prepare_data.py:50-52]().
4. **Finalization**: Processes any remaining samples after the main loop [finetuning/prepare_data.py:56-62]().

**Sources:** [finetuning/prepare_data.py:1-72]()

---

## Implementation Details

### Key Components

```mermaid
graph LR
    subgraph "prepare_data.py"
        ArgParser["ArgumentParser<br/>CLI Arguments"]
        TokenizerLoader["Qwen3TTSTokenizer<br/>.from_pretrained()"]
        JSONLReader["File Reader<br/>Parse JSONL"]
        BatchProcessor["Batch Processor<br/>32 samples/batch"]
        CodeExtractor["Encoder<br/>tokenizer.encode()"]
        JSONLWriter["File Writer<br/>Output JSONL"]
    end
    
    ArgParser --> TokenizerLoader
    ArgParser --> JSONLReader
    JSONLReader --> BatchProcessor
    TokenizerLoader --> CodeExtractor
    BatchProcessor --> CodeExtractor
    CodeExtractor --> JSONLWriter
```

### Tokenizer Invocation

The script uses `Qwen3TTSTokenizer.from_pretrained()` to load the 12Hz tokenizer model [finetuning/prepare_data.py:32-35](). The tokenizer is initialized with the specified device mapping.

The encoding call signature is:

```python
enc_res = tokenizer_12hz.encode(batch_audios)
```

Where:
- `batch_audios` is a list of audio file paths (strings) [finetuning/prepare_data.py:46]().
- `enc_res.audio_codes` returns the extracted discrete codes [finetuning/prepare_data.py:50]().

### Code Serialization

Extracted codes are converted from PyTorch tensors to Python lists for JSON serialization:

```python
line['audio_codes'] = code.cpu().tolist()
```

This converts the tensor of shape `(sequence_length, 16)` into a nested Python list suitable for JSONL storage [finetuning/prepare_data.py:51]().

**Sources:** [finetuning/prepare_data.py:24-72]()

---

## Output JSONL Format

The output JSONL file contains all original fields plus the extracted `audio_codes` field [finetuning/prepare_data.py:51]().

```jsonl
{"audio":"./data/utt0001.wav","text":"其实我真的有发现，我是一个特别善于观察别人情绪的人。","ref_audio":"./data/ref.wav","audio_codes":[[234,567,123,...],[432,876,234,...],...]}
```

### audio_codes Structure

The `audio_codes` field is a 2D list with dimensions:

- **Outer dimension**: Temporal sequence (frame count = audio_duration_seconds × 12).
- **Inner dimension**: Fixed size of 16, corresponding to the 16 codebooks in the tokenizer.

For example, a 3-second audio clip produces approximately 36 frames (3 seconds × 12 Hz), each containing 16 codes [README.md:52]().

### Data Flow Diagram

```mermaid
graph LR
    RawAudio["WAV Audio File<br/>24kHz, Variable Length"]
    Tokenizer["Qwen3-TTS-Tokenizer-12Hz<br/>Encoder Network"]
    Codes["Audio Codes Tensor<br/>shape: (T, 16)<br/>dtype: long"]
    JSONField["audio_codes Field<br/>List[List[int]]"]
    
    RawAudio -->|"tokenizer.encode()"| Tokenizer
    Tokenizer -->|"Inference"| Codes
    Codes -->|".cpu().tolist()"| JSONField
```

**Sources:** [finetuning/prepare_data.py:50-52](), [README.md:70]()

---

## Data Requirements and Recommendations

### Audio Quality Requirements

| Requirement | Specification |
|-------------|---------------|
| **Format** | WAV (PCM) |
| **Sample Rate** | 24kHz recommended (Internal extraction uses 24kHz) |
| **Channels** | Mono (dataset.py loads as mono) |
| **Duration** | Target audio: 2-10 seconds; Reference audio: 3-10 seconds |

The `TTSDataset` class in `dataset.py` handles audio loading via `librosa`, ensuring mono conversion [finetuning/dataset.py:45-50](). It also explicitly asserts that audio for mel-spectrogram extraction must be 24kHz [finetuning/dataset.py:105]().

### Audio Content Guidelines

**For Target Audio (`audio` field):**
- Clean recordings with minimal background noise.
- Transcripts must be **exact** matches to the spoken content.
- The `TTSDataset` wraps transcripts in the ChatML format: `<|im_start|>assistant\n{text}<|im_end|>\n<|im_start|>assistant\n` [finetuning/dataset.py:92]().

**For Reference Audio (`ref_audio` field):**
- High-quality recording of the target speaker.
- **Use the same file across all training samples** (strongly recommended) [finetuning/README.md:27-28]().
- Used to compute `ref_mels` for the `speaker_encoder` [finetuning/sft_12hz.py:82]().

### Common Issues and Solutions

| Issue | Cause | Solution |
|-------|-------|----------|
| Inconsistent voice quality | Multiple reference audios | Use same `ref_audio` for all samples. |
| Training instability | Poor quality target audio | Filter out noisy/corrupt audio files. |
| Out of memory errors | Batch size too high | Reduce `--batch_size` in `sft_12hz.py`. |

**Sources:** [finetuning/README.md:26-29](), [finetuning/dataset.py:45-105](), [finetuning/sft_12hz.py:82]()

---

## Complete Preparation Workflow

The following diagram shows how data preparation fits into the overall fine-tuning pipeline:

```mermaid
graph TB
    subgraph "Data Collection"
        RecordAudio["Record Audio Samples<br/>Target Speaker"]
        TranscribeAudio["Create Transcripts<br/>Exact Text Matching"]
        SelectRef["Select Reference Audio<br/>3-10 sec, Clean Quality"]
    end
    
    subgraph "JSONL Creation"
        CreateRaw["Create train_raw.jsonl<br/>{audio, text, ref_audio}"]
    end
    
    subgraph "prepare_data.py"
        LoadTok["Load Tokenizer<br/>Qwen3-TTS-Tokenizer-12Hz"]
        BatchEnc["Batch Encode Audio<br/>Extract audio_codes"]
        WriteOut["Write train_with_codes.jsonl<br/>{audio, text, ref_audio, audio_codes}"]
    end
    
    subgraph "Training (sft_12hz.py)"
        LoadDataset["TTSDataset<br/>Load Prepared Data"]
        TrainLoop["Training Loop<br/>Compute Loss & Backprop"]
    end
    
    RecordAudio --> CreateRaw
    TranscribeAudio --> CreateRaw
    SelectRef --> CreateRaw
    
    CreateRaw --> LoadTok
    LoadTok --> BatchEnc
    BatchEnc --> WriteOut
    
    WriteOut --> LoadDataset
    LoadDataset --> TrainLoop
```

**Sources:** [finetuning/README.md:1-121](), [finetuning/prepare_data.py:1-72](), [finetuning/dataset.py:33-144]()

---

## Example Shell Script

For convenience, here is a complete shell script that performs data preparation as part of the one-click workflow [finetuning/README.md:90-111]():

```bash
#!/usr/bin/env bash
set -e

# Configuration
DEVICE="cuda:0"
TOKENIZER_MODEL_PATH="Qwen/Qwen3-TTS-Tokenizer-12Hz"
RAW_JSONL="train_raw.jsonl"
TRAIN_JSONL="train_with_codes.jsonl"

# Run data preparation
python prepare_data.py \
  --device ${DEVICE} \
  --tokenizer_model_path ${TOKENIZER_MODEL_PATH} \
  --input_jsonl ${RAW_JSONL} \
  --output_jsonl ${TRAIN_JSONL}

echo "Data preparation complete: ${TRAIN_JSONL}"
```

**Sources:** [finetuning/README.md:88-111]()

---

# Page: Training Process

# Training Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finetuning/README.md](finetuning/README.md)
- [finetuning/dataset.py](finetuning/dataset.py)
- [finetuning/sft_12hz.py](finetuning/sft_12hz.py)

</details>



## Purpose and Scope

This page documents the supervised fine-tuning (SFT) process for Qwen3-TTS Base models using the `sft_12hz.py` script. It covers training hyperparameters, the training loop structure, loss computation, checkpoint management, and speaker embedding injection. For preparing training data with audio codes extraction, see [Data Preparation](#6.1). For loading and using the resulting fine-tuned models, see [Using Fine-tuned Models](#6.3).

Sources: [finetuning/sft_12hz.py:1-30](), [finetuning/README.md:1-12]()

---

## Training Script Overview

The fine-tuning process uses `sft_12hz.py` as the main training script. This script performs single-speaker supervised fine-tuning on the Qwen3-TTS-12Hz Base model (1.7B or 0.6B variants) to create a custom voice model.

**Key responsibilities:**
- Load the Base model with Flash Attention 2 and bfloat16 precision.
- Initialize the training dataset using `TTSDataset` which handles text tokenization and Mel extraction.
- Execute the training loop with gradient accumulation via `accelerate`.
- Inject learned speaker embeddings into the `codec_embedding` layer.
- Update configuration to mark the model as `custom_voice` type.

**Primary script:** [finetuning/sft_12hz.py]()

Sources: [finetuning/sft_12hz.py:31-64](), [finetuning/README.md:44-64]()

---

## Command-Line Arguments

The `sft_12hz.py` script accepts the following arguments:

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--init_model_path` | `str` | `"Qwen/Qwen3-TTS-12Hz-1.7B-Base"` | Path or HuggingFace identifier for the Base model to fine-tune. |
| `--output_model_path` | `str` | `"output"` | Directory where checkpoints will be saved. |
| `--train_jsonl` | `str` | **Required** | Path to the prepared training JSONL with `audio_codes`. |
| `--batch_size` | `int` | `2` | Batch size per device (effective batch size is `batch_size * 4` due to accumulation). |
| `--lr` | `float` | `2e-5` | Learning rate for AdamW optimizer. |
| `--num_epochs` | `int` | `3` | Number of training epochs. |
| `--speaker_name` | `str` | `"speaker_test"` | Name for the custom speaker (used in inference). |

**Example usage:**
```bash
python sft_12hz.py \
  --init_model_path Qwen/Qwen3-TTS-12Hz-1.7B-Base \
  --output_model_path output \
  --train_jsonl train_with_codes.jsonl \
  --batch_size 2 \
  --lr 2e-5 \
  --num_epochs 3 \
  --speaker_name my_custom_speaker
```

Sources: [finetuning/sft_12hz.py:34-42](), [finetuning/README.md:49-57]()

---

## Training Architecture Setup

### Training Architecture Flow

```mermaid
flowchart TB
    CLI["python sft_12hz.py<br/>--train_jsonl train_with_codes.jsonl"]
    
    subgraph "Initialization"
        Accel["Accelerator<br/>gradient_accumulation_steps=4<br/>mixed_precision='bf16'"]
        LoadModel["Qwen3TTSModel.from_pretrained<br/>attn_implementation='flash_attention_2'<br/>torch_dtype=torch.bfloat16"]
        LoadData["TTSDataset<br/>data_list, processor, config"]
        DataLoader["DataLoader<br/>batch_size, shuffle, collate_fn"]
        Optimizer["AdamW<br/>lr, weight_decay=0.01"]
    end
    
    subgraph "Training Components"
        Model["qwen3tts.model<br/>(talker + speaker_encoder)"]
        Dataset["TTSDataset<br/>collate_fn()"]
        OptimWrap["Wrapped optimizer"]
    end
    
    subgraph "Prepared for Training"
        PrepModel["Prepared model"]
        PrepOpt["Prepared optimizer"]
        PrepData["Prepared dataloader"]
    end
    
    CLI --> Accel
    CLI --> LoadModel
    CLI --> LoadData
    
    LoadModel --> Model
    LoadData --> Dataset
    Dataset --> DataLoader
    Model --> Optimizer
    
    Accel --> PrepModel
    Optimizer --> PrepOpt
    DataLoader --> PrepData
    
    Model --> PrepModel
    OptimWrap --> PrepOpt
    DataLoader --> PrepData
    
    PrepModel --> TrainLoop["Training Loop"]
    PrepOpt --> TrainLoop
    PrepData --> TrainLoop
```

**Initialization sequence:**

1. **Accelerator Setup** [finetuning/sft_12hz.py:44](): Creates an `Accelerator` with `gradient_accumulation_steps=4` and `mixed_precision="bf16"`.
2. **Model Loading** [finetuning/sft_12hz.py:48-52](): Loads the model using `Qwen3TTSModel.from_pretrained` with Flash Attention 2 enabled.
3. **Dataset Creation** [finetuning/sft_12hz.py:55-58](): Instantiates `TTSDataset` [finetuning/dataset.py:33]() which performs on-the-fly Mel extraction using `extract_mels` [finetuning/dataset.py:104]().
4. **Optimizer Creation** [finetuning/sft_12hz.py:60](): Creates AdamW optimizer targeting `qwen3tts.model.parameters()`.
5. **Preparation** [finetuning/sft_12hz.py:62-64](): Wraps model, optimizer, and dataloader with `accelerator.prepare()`.

Sources: [finetuning/sft_12hz.py:44-64](), [finetuning/dataset.py:33-116]()

---

## Training Loop Structure

### Training Loop Flow

```mermaid
sequenceDiagram
    participant Loop as "Epoch Loop"
    participant Batch as "Batch Iterator"
    participant Acc as "Accelerator Context"
    participant Fwd as "Forward Pass"
    participant Back as "Backward Pass"
    participant Opt as "Optimizer"
    participant Ckpt as "Checkpoint Saver"
    
    Loop->>Loop: "for epoch in range(num_epochs)"
    Loop->>Batch: "for step, batch in enumerate(dataloader)"
    
    Batch->>Acc: "with accelerator.accumulate(model)"
    
    Acc->>Fwd: "Extract batch components"
    Fwd->>Fwd: "speaker_encoder(ref_mels)"
    Note over Fwd: "Store first speaker_embedding<br/>in target_speaker_embedding"
    
    Fwd->>Fwd: "text_embedding(input_text_ids)"
    Fwd->>Fwd: "codec_embedding(input_codec_ids)"
    Fwd->>Fwd: "Inject speaker_embedding at position 6"
    
    Fwd->>Fwd: "Add codec_1 to codec_15 embeddings"
    Fwd->>Fwd: "talker(inputs_embeds, attention_mask, labels)"
    
    Fwd->>Fwd: "Extract hidden_states for codec positions"
    Fwd->>Fwd: "forward_sub_talker_finetune(codec_ids, hidden_states)"
    
    Fwd->>Fwd: "loss = talker_loss + 0.3 * sub_talker_loss"
    
    Fwd->>Back: "loss"
    Back->>Back: "accelerator.backward(loss)"
    Back->>Back: "clip_grad_norm_(model.parameters(), 1.0)"
    
    Back->>Opt: "optimizer.step()"
    Opt->>Opt: "optimizer.zero_grad()"
    
    Opt->>Batch: "Continue next batch"
    
    Batch->>Loop: "Epoch complete"
    Loop->>Ckpt: "save_checkpoint(epoch)"
```

### Forward Pass Details

The forward pass constructs input embeddings from multiple sources and computes two losses:

**1. Batch Component Extraction** [finetuning/sft_12hz.py:73-80]():
Extracts `input_ids`, `codec_ids`, `ref_mels`, `text_embedding_mask`, `codec_embedding_mask`, `attention_mask`, `codec_0_labels`, and `codec_mask`.

**2. Speaker Embedding Extraction** [finetuning/sft_12hz.py:82-84]():
- Passes `ref_mels` through `model.speaker_encoder` to obtain the reference embedding.
- Stores the first batch's embedding in `target_speaker_embedding` for checkpoint injection.

**3. Embedding Construction** [finetuning/sft_12hz.py:86-98]():
- `input_text_embedding`: Text channel embeddings masked by `text_embedding_mask`.
- `input_codec_embedding`: Codec channel embeddings masked by `codec_embedding_mask`.
- **Position 6 injection**: Speaker embedding replaces the codec embedding at index 6 [finetuning/sft_12hz.py:91]().
- **Residual Codebooks**: Embeddings for codebooks 1-15 are retrieved via `model.talker.code_predictor.get_input_embeddings()` and added to the base embeddings.

**4. Talker Forward Pass** [finetuning/sft_12hz.py:100-105]():
- Computes cross-entropy loss for the first codebook (codebook 0).
- Returns hidden states for sub-talker processing.

**5. Sub-Talker Processing** [finetuning/sft_12hz.py:107-111]():
- Extracts hidden states specifically at codec positions using `codec_mask`.
- Calls `forward_sub_talker_finetune` to predict remaining codebooks.

**6. Total Loss** [finetuning/sft_12hz.py:113]():
`loss = outputs.loss + 0.3 * sub_talker_loss`

Sources: [finetuning/sft_12hz.py:69-113](), [finetuning/dataset.py:146-218]()

---

## Loss Computation and Backward Pass

### Loss Components

```mermaid
graph LR
    subgraph "Forward Pass Outputs"
        TalkerOut["talker() outputs<br/>outputs.loss"]
        HiddenStates["outputs.hidden_states[0][-1]<br/>Last layer hidden states"]
    end
    
    subgraph "Codebook 0 Loss"
        Labels0["codec_0_labels<br/>(batch, seq_len)"]
        TalkerLoss["outputs.loss<br/>Cross-entropy loss"]
    end
    
    subgraph "Codebook 1-15 Loss"
        CodecPos["codec_mask positions<br/>Extract codec hidden states"]
        SubTalkerFwd["forward_sub_talker_finetune<br/>(codec_ids, hidden_states)"]
        SubTalkerLoss["sub_talker_loss<br/>Multi-codebook CE loss"]
    end
    
    subgraph "Total Loss"
        TotalLoss["loss = outputs.loss + 0.3 * sub_talker_loss"]
    end
    
    TalkerOut --> TalkerLoss
    Labels0 --> TalkerLoss
    
    HiddenStates --> CodecPos
    CodecPos --> SubTalkerFwd
    SubTalkerFwd --> SubTalkerLoss
    
    TalkerLoss --> TotalLoss
    SubTalkerLoss --> TotalLoss
```

The training uses a two-component loss function:
1. **Talker Loss**: Standard language modeling cross-entropy loss on the first codebook.
2. **Sub-Talker Loss**: Weighted multi-codebook prediction loss (weight coefficient: 0.3) [finetuning/sft_12hz.py:113]().

**Backward pass** [finetuning/sft_12hz.py:115-121]():
- `accelerator.backward(loss)` computes gradients.
- `accelerator.clip_grad_norm_(model.parameters(), 1.0)` prevents gradient explosion.
- `optimizer.step()` and `optimizer.zero_grad()` update weights.

Sources: [finetuning/sft_12hz.py:100-121]()

---

## Checkpoint Management

### Checkpoint Structure and Saving

```mermaid
flowchart TB
    subgraph "Epoch Complete"
        CheckMain["accelerator.is_main_process"]
    end
    
    subgraph "Directory Setup"
        CopyBase["shutil.copytree(MODEL_PATH, output_dir)<br/>Copy all base model files"]
        OutputDir["output_model_path/checkpoint-epoch-N/"]
    end
    
    subgraph "Config Update"
        LoadConfig["Load config.json"]
        SetType["tts_model_type = 'custom_voice'"]
        SetSpkID["talker_config.spk_id = {speaker_name: 3000}"]
        SetDialect["talker_config.spk_is_dialect = {speaker_name: False}"]
        SaveConfig["Save updated config.json"]
    end
    
    subgraph "State Dict Processing"
        Unwrap["accelerator.unwrap_model(model)"]
        GetState["model.state_dict()"]
        DropSpkEnc["Remove speaker_encoder.* keys"]
        InjectEmb["codec_embedding.weight[3000] = target_speaker_embedding"]
    end
    
    subgraph "Save Model Weights"
        SaveSafe["save_file(state_dict, 'model.safetensors')"]
    end
    
    CheckMain --> CopyBase
    CopyBase --> OutputDir
    OutputDir --> LoadConfig
    
    LoadConfig --> SetType
    SetType --> SetSpkID
    SetSpkID --> SetDialect
    SetDialect --> SaveConfig
    
    SaveConfig --> Unwrap
    Unwrap --> GetState
    GetState --> DropSpkEnc
    DropSpkEnc --> InjectEmb
    InjectEmb --> SaveSafe
```

After each epoch, the main process saves a checkpoint:

**1. Copy Base Model Files** [finetuning/sft_12hz.py:127-128](): Copies the entire initial model directory to the output path.

**2. Update Configuration** [finetuning/sft_12hz.py:130-145]():
- Sets `tts_model_type` to `"custom_voice"`.
- Assigns the new speaker to `spk_id` index `3000`.
- Updates `spk_is_dialect` to `False`.

**3. State Dictionary Processing** [finetuning/sft_12hz.py:147-153]():
- Unwraps the model and detaches tensors.
- Removes `speaker_encoder` keys to reduce checkpoint size.

**4. Speaker Embedding Injection** [finetuning/sft_12hz.py:155-156]():
- Injects the `target_speaker_embedding` (extracted during the first training step) into the `talker.model.codec_embedding.weight` at index `3000`.

**5. Save to Safetensors** [finetuning/sft_12hz.py:157-158](): Saves the modified state dict to `model.safetensors`.

Sources: [finetuning/sft_12hz.py:126-158]()

---

## Speaker Embedding Injection

The speaker embedding injection process involves two stages: **training-time conditioning** and **checkpoint-time persistence**.

### Training-Time Injection

During each forward pass [finetuning/sft_12hz.py:82-91]():
```python
speaker_embedding = model.speaker_encoder(ref_mels.to(model.device).to(model.dtype)).detach()
# ...
input_codec_embedding[:, 6, :] = speaker_embedding
```
**Position 6** in the sequence is the dedicated speaker embedding slot defined in the `collate_fn` [finetuning/dataset.py:185-201]().

### Checkpoint-Time Injection

At checkpoint saving [finetuning/sft_12hz.py:155-156]():
```python
state_dict['talker.model.codec_embedding.weight'][3000] = target_speaker_embedding[0].detach()
```
**Index 3000** is a reserved index in the codec embedding table. The configuration update maps the speaker name to this index [finetuning/sft_12hz.py:136-138]().

Sources: [finetuning/sft_12hz.py:82-91](), [finetuning/sft_12hz.py:155-158](), [finetuning/dataset.py:185-201]()

---

## Monitoring Training Progress

### Progress Logging

The training script prints loss information every 10 steps [finetuning/sft_12hz.py:123-124]():
```python
if step % 10 == 0:
    accelerator.print(f"Epoch {epoch} | Step {step} | Loss: {loss.item():.4f}")
```

### TensorBoard Integration

The Accelerator is initialized with TensorBoard logging [finetuning/sft_12hz.py:44]():
```python
accelerator = Accelerator(gradient_accumulation_steps=4, mixed_precision="bf16", log_with="tensorboard")
```

### Hyperparameter Recommendations

| Parameter | Default | Recommended Range | Notes |
|-----------|---------|-------------------|-------|
| `batch_size` | 2 | 1-4 | Effective batch size is `batch_size * 4` |
| `lr` | 2e-5 | 2e-6 to 2e-5 | Lower LR (2e-6) recommended for 1.7B models [finetuning/README.md:54]() |
| `num_epochs` | 3 | 3-10 | Default is 3 [finetuning/sft_12hz.py:40](); README suggests 10 [finetuning/README.md:55]() |

Sources: [finetuning/sft_12hz.py:34-45](), [finetuning/sft_12hz.py:123-124](), [finetuning/README.md:49-57]()

---

# Page: Using Fine-tuned Models

# Using Fine-tuned Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finetuning/README.md](finetuning/README.md)
- [finetuning/sft_12hz.py](finetuning/sft_12hz.py)
- [qwen_tts/inference/qwen3_tts_model.py](qwen_tts/inference/qwen3_tts_model.py)

</details>



This page covers how to load and use fine-tuned Qwen3-TTS models after completing the training process. For information on preparing training data, see [Data Preparation](). For details on the training process itself, see [Training Process]().

The fine-tuning process transforms a Base model into a custom single-speaker model by injecting a learned speaker embedding and converting the model type to `custom_voice`. This page explains the structural changes that occur during fine-tuning and how to properly load and use the resulting checkpoints.

## Fine-tuned Model Structure

During the fine-tuning process, the training script [finetuning/sft_12hz.py]() makes several structural modifications to create a custom voice model:

### Configuration Changes

The model configuration is modified to reflect its new type and speaker capabilities:

| Configuration Field | Original Value | Fine-tuned Value |
|-------------------|----------------|------------------|
| `tts_model_type` | `"base"` | `"custom_voice"` |
| `talker_config.spk_id` | Not present | `{"speaker_name": 3000}` |
| `talker_config.spk_is_dialect` | Not present | `{"speaker_name": false}` |

These changes are applied in [finetuning/sft_12hz.py:130-145]().

### Speaker Embedding Injection

The learned speaker embedding is injected into the model's codec embedding layer at a fixed index:

```mermaid
graph LR
    subgraph "Training_Process"
        [SE_speaker_encoder] --> [Embed_speaker_embedding]
        [RefMel_ref_mels] --> [SE_speaker_encoder]
    end
    
    subgraph "Model_Weights"
        [CodecEmbed_talker.model.codec_embedding.weight]
        [Index3000_Index_3000]
    end
    
    [Embed_speaker_embedding] -->|"Inject_during_checkpoint_save"| [Index3000_Index_3000]
    [Index3000_Index_3000] -.->|"Part_of"| [CodecEmbed_talker.model.codec_embedding.weight]
```

**Diagram: Speaker Embedding Injection Process**

The speaker embedding extraction and injection occurs in [finetuning/sft_12hz.py:82-84]() during training and [finetuning/sft_12hz.py:156]() during checkpoint saving.

Sources: [finetuning/sft_12hz.py:82-159]()

## Checkpoint Directory Structure

After fine-tuning, checkpoints are saved with the following structure:

```mermaid
graph TB
    subgraph "output_dir"
        [CE0_checkpoint-epoch-0]
        [CE1_checkpoint-epoch-1]
        [CE2_checkpoint-epoch-2]
    end
    
    subgraph "checkpoint_epoch_N"
        [Config_config.json]
        [Model_model.safetensors]
        [GenConfig_generation_config.json]
        [TokConfig_tokenizer_config.json]
    end
    
    [CE0_checkpoint-epoch-0] -.-> [Config_config.json]
    [CE1_checkpoint-epoch-1] -.-> [Config_config.json]
    [CE2_checkpoint-epoch-2] -.-> [Config_config.json]
```

**Diagram: Fine-tuned Checkpoint Structure**

Each checkpoint is a complete, self-contained model directory that can be loaded independently. The training script copies the entire base model directory and then modifies the configuration and weights ([finetuning/sft_12hz.py:126-158]()).

Sources: [finetuning/sft_12hz.py:126-159](), [finetuning/README.md:59-63]()

## Loading Fine-tuned Checkpoints

Fine-tuned checkpoints are loaded using the same `from_pretrained()` method as base models, but pointing to the checkpoint directory:

### Basic Loading Pattern

```python
import torch
from qwen_tts import Qwen3TTSModel

device = "cuda:0"
checkpoint_path = "output/checkpoint-epoch-2"

tts = Qwen3TTSModel.from_pretrained(
    checkpoint_path,
    device_map=device,
    dtype=torch.bfloat16,
    attn_implementation="flash_attention_2",
)
```

The model automatically recognizes it is a `custom_voice` type based on the modified configuration ([finetuning/sft_12hz.py:134]()).

### Loading Parameters

The same device and precision configurations apply as with base models:

| Parameter | Recommended Value | Purpose |
|-----------|------------------|---------|
| `device_map` | `"cuda:0"` or `"auto"` | GPU allocation |
| `dtype` | `torch.bfloat16` | Memory efficiency |
| `attn_implementation` | `"flash_attention_2"` | Performance optimization |

The `Qwen3TTSModel.from_pretrained` method handles the registration of custom configurations and model classes [qwen_tts/inference/qwen3_tts_model.py:108-110]().

Sources: [finetuning/README.md:68-79](), [qwen_tts/inference/qwen3_tts_model.py:83-122]()

## Inference with Fine-tuned Models

Fine-tuned models use the `generate_custom_voice()` method rather than `generate_voice_clone()`. This is because the speaker identity is now embedded in the model itself.

### Generation Method Mapping

```mermaid
graph LR
    subgraph "Model_Types"
        [Base_tts_model_type_base]
        [FineTuned_tts_model_type_custom_voice]
    end
    
    subgraph "Generation_Methods"
        [VoiceClone_generate_voice_clone]
        [CustomVoice_generate_custom_voice]
    end
    
    [Base_tts_model_type_base] -->|"Uses"| [VoiceClone_generate_voice_clone]
    [FineTuned_tts_model_type_custom_voice] -->|"Uses"| [CustomVoice_generate_custom_voice]
```

**Diagram: Model Type to Generation Method Mapping**

Sources: [finetuning/README.md:80-85](), [finetuning/sft_12hz.py:134]()

### Basic Inference Example

```python
import soundfile as sf

# Generate with the fine-tuned speaker
wavs, sr = tts.generate_custom_voice(
    text="She said she would be here by noon.",
    speaker="speaker_test",  # Must match --speaker_name from training
)

sf.write("output.wav", wavs[0], sr)
```

The `speaker` parameter must exactly match the `speaker_name` provided during training ([finetuning/sft_12hz.py:41](), [finetuning/sft_12hz.py:136-138]()).

### Speaker Name Mapping

The speaker name is mapped to the embedding index (3000) via the configuration:

```mermaid
graph LR
    [SpeakerParam_speaker_speaker_test] -->|"Lookup_in"| [ConfigMap_talker_config.spk_id]
    [ConfigMap_talker_config.spk_id] -->|"Maps_to"| [EmbedIndex_codec_embedding.weight_3000]
```

**Diagram: Speaker Name Resolution**

If the speaker name does not match, the model will raise an error because it cannot resolve the embedding index during `_validate_speakers` [qwen_tts/inference/qwen3_tts_model.py:165-187]().

Sources: [finetuning/sft_12hz.py:136-141](), [qwen_tts/inference/qwen3_tts_model.py:165-187]()

## Advanced Generation Options

Fine-tuned models support the same generation parameters as the CustomVoice variant:

### Instruction-based Control

Fine-tuned models inherit the instruction-following capability from the base model. The `instruct` parameter can guide prosody, emotion, and speaking style:

| Instruction Type | Example | Effect |
|-----------------|---------|--------|
| Emotion | `"Speak with sadness"` | Adjusts prosody for emotion |
| Tone | `"Use a professional tone"` | Affects formality level |
| Pace | `"Speak slowly and clearly"` | Controls speaking rate |

Sources: [finetuning/README.md:80-85]()

## Multi-Epoch Checkpoint Selection

Training produces multiple checkpoints, one per epoch [finetuning/sft_12hz.py:127-128]():

```mermaid
graph TB
    [Train_sft_12hz.py] -->|"Saves_after_each_epoch"| [E0_checkpoint-epoch-0]
    [Train_sft_12hz.py] --> [E1_checkpoint-epoch-1]
    [Train_sft_12hz.py] --> [E2_checkpoint-epoch-2]
    
    [E0_checkpoint-epoch-0] -.-> [Decision_Quality_Evaluation]
    [E1_checkpoint-epoch-1] -.-> [Decision_Quality_Evaluation]
    [E2_checkpoint-epoch-2] -.-> [Decision_Quality_Evaluation]
    
    [Decision_Quality_Evaluation] -->|"Best_checkpoint"| [Selected_Selected_for_deployment]
```

**Diagram: Checkpoint Selection Workflow**

Sources: [finetuning/README.md:59-63](), [finetuning/sft_12hz.py:69-125]()

## Inference Workflow Comparison

The following diagram contrasts inference workflows between Base and fine-tuned models:

```mermaid
sequenceDiagram
    participant User
    participant Model as Qwen3TTSModel
    participant CodecEmbed as talker.model.codec_embedding
    participant Talker as talker.model

    Note over User,Talker: Base Model Workflow
    User->>Model: generate_voice_clone()
    Model->>Model: speaker_encoder(ref_mels)
    Model->>CodecEmbed: Insert embedding at pos 6
    Model->>Talker: Generate
    
    Note over User,Talker: Fine-tuned Model Workflow
    User->>Model: generate_custom_voice(speaker="speaker_test")
    Model->>CodecEmbed: Lookup embedding at index 3000
    Model->>Talker: Generate
```

**Diagram: Inference Workflow Comparison**

Sources: [finetuning/sft_12hz.py:82-91](), [qwen_tts/inference/qwen3_tts_model.py:54-70]()

## Troubleshooting

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| Speaker name not found | `speaker` parameter doesn't match training | Use exact `speaker_name` from `sft_12hz.py --speaker_name` |
| Wrong API method used | Using `generate_voice_clone()` on fine-tuned model | Use `generate_custom_voice()` instead |
| Checkpoint not found | Incorrect path to checkpoint directory | Verify path to `checkpoint-epoch-N/` directory |

### Speaker Name Verification

To verify the available speaker names in a checkpoint, inspect the configuration:

```python
import json

with open("output/checkpoint-epoch-2/config.json") as f:
    config = json.load(f)

speaker_names = config["talker_config"]["spk_id"].keys()
print("Available speakers:", list(speaker_names))
```

Sources: [finetuning/sft_12hz.py:136-142]()

---

# Page: CLI and Web Demo

# CLI and Web Demo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [qwen_tts/cli/demo.py](qwen_tts/cli/demo.py)

</details>



This page documents the `qwen-tts-demo` command-line tool and its Gradio-based web interface for interacting with Qwen3-TTS models. This covers the basic architecture, invocation, and high-level design of the demo system. For detailed documentation of the Gradio interface features for each model type, see [Demo Interface Features](#7.1). For command-line arguments and server configuration options, see [Demo Configuration](#7.2).

## Overview

The `qwen-tts-demo` command provides a quick way to launch a local web interface for any Qwen3-TTS model. The demo automatically detects the model type (CustomVoice, VoiceDesign, or Base) and presents an appropriate interface with model-specific controls. The system is implemented as a Gradio application that wraps the Python API documented in [Python API Reference](#5).

**Purpose:**
- Provide immediate hands-on experience with Qwen3-TTS without writing code
- Support all three model variants with specialized interfaces
- Enable voice cloning workflow with save/load functionality
- Serve as a reference implementation for integrating Qwen3-TTS into web applications

Sources: [pyproject.toml:39-39](), [qwen_tts/cli/demo.py:16-30]()

## Command-Line Entry Point

The demo is installed as a console script entry point named `qwen-tts-demo` [pyproject.toml:39-39](). When invoked, it accepts a model checkpoint (either a local path or HuggingFace model ID) and optional configuration arguments.

**Basic invocation patterns:**

```bash
# CustomVoice model
qwen-tts-demo Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice

# VoiceDesign model with custom port
qwen-tts-demo Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign --port 8000 --ip 127.0.0.1

# Base model with specific device
qwen-tts-demo Qwen/Qwen3-TTS-12Hz-1.7B-Base --device cuda:0

# With model loading options
qwen-tts-demo Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice --dtype bfloat16 --no-flash-attn
```

The checkpoint can be specified as a positional argument `checkpoint_pos` [qwen_tts/cli/demo.py:79-83]() or via the `-c/--checkpoint` flag [qwen_tts/cli/demo.py:84-89](). The parser is defined in `build_parser()` [qwen_tts/cli/demo.py:62-168]() and supports both model loading parameters and Gradio server configuration.

Sources: [qwen_tts/cli/demo.py:62-168](), [pyproject.toml:38-40]()

## System Architecture

The demo system follows a three-layer architecture that separates command-line parsing, model loading, and UI construction:

Title: Demo System Architecture
```mermaid
flowchart TD
    CLI["qwen-tts-demo CLI Entry Point<br/>main()"]
    ArgParser["Argument Parser<br/>build_parser()"]
    ModelLoader["Model Loading<br/>Qwen3TTSModel.from_pretrained()"]
    TypeDetect["Model Type Detection<br/>_detect_model_kind()"]
    DemoBuilder["Demo Builder<br/>build_demo()"]
    GradioUI["Gradio Interface<br/>gr.Blocks"]
    
    subgraph "Model-Specific UI Components"
        CV_UI["CustomVoice UI<br/>Speaker + Instruction"]
        VD_UI["VoiceDesign UI<br/>Voice Description"]
        Base_UI["Base UI<br/>Clone + Save/Load Tabs"]
    end
    
    subgraph "Generation Functions"
        CV_Gen["run_instruct()<br/>generate_custom_voice()"]
        VD_Gen["run_voice_design()<br/>generate_voice_design()"]
        Clone_Gen["run_voice_clone()<br/>generate_voice_clone()"]
        SaveLoad["save_prompt() / load_prompt_and_gen()<br/>create_voice_clone_prompt()"]
    end
    
    CLI --> ArgParser
    ArgParser --> ModelLoader
    ModelLoader --> TypeDetect
    TypeDetect --> DemoBuilder
    
    DemoBuilder --> CV_UI
    DemoBuilder --> VD_UI
    DemoBuilder --> Base_UI
    
    CV_UI --> CV_Gen
    VD_UI --> VD_Gen
    Base_UI --> Clone_Gen
    Base_UI --> SaveLoad
    
    CV_Gen --> GradioUI
    VD_Gen --> GradioUI
    Clone_Gen --> GradioUI
    SaveLoad --> GradioUI
```

**Flow description:**

1. **CLI Entry Point** [qwen_tts/cli/demo.py:595-634](): The `main()` function orchestrates the entire flow.
2. **Argument Parsing** [qwen_tts/cli/demo.py:62-168](): `build_parser()` creates an `ArgumentParser` with model, server, and generation options.
3. **Model Loading** [qwen_tts/cli/demo.py:608-613](): Loads the model with specified device, dtype, and attention implementation.
4. **Type Detection** [qwen_tts/cli/demo.py:246-251](): `_detect_model_kind()` inspects `tts.model.tts_model_type` to determine interface type.
5. **Demo Construction** [qwen_tts/cli/demo.py:254-592](): `build_demo()` creates the appropriate Gradio interface based on model type.
6. **Server Launch** [qwen_tts/cli/demo.py:616-630](): Configures and launches the Gradio server with queue concurrency.

Sources: [qwen_tts/cli/demo.py:595-634](), [qwen_tts/cli/demo.py:246-251](), [qwen_tts/cli/demo.py:254-592]()

## Model Type Detection

The demo determines which interface to present by inspecting the loaded model's `tts_model_type` attribute. This attribute is set during model initialization and indicates which specialized capabilities are available.

Title: Model Type Logic
```mermaid
flowchart LR
    Model["Qwen3TTSModel Instance"]
    Attr["tts.model.tts_model_type"]
    
    subgraph "Type Detection Logic"
        Check["_detect_model_kind()"]
    end
    
    subgraph "Interface Selection"
        CV["'custom_voice' → CustomVoice UI"]
        VD["'voice_design' → VoiceDesign UI"]
        Base["'base' → Base UI"]
    end
    
    Model --> Attr
    Attr --> Check
    Check --> CV
    Check --> VD
    Check --> Base
```

The detection logic [qwen_tts/cli/demo.py:246-251]() validates that the model type is one of the three supported values. If an unexpected type is encountered, it raises a `ValueError`. This ensures the demo only operates with properly configured Qwen3-TTS models.

Sources: [qwen_tts/cli/demo.py:246-251]()

## Gradio Interface Construction

The `build_demo()` function [qwen_tts/cli/demo.py:254-592]() constructs a `gr.Blocks` interface tailored to the detected model type. All three interfaces share common infrastructure but differ in their input components and generation handlers.

**Shared infrastructure:**

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| Theme | Soft theme with Source Sans Pro font | `gr.themes.Soft()` [qwen_tts/cli/demo.py:257-257]() |
| CSS | Removes max-width constraint | `.gradio-container {max-width: none !important;}` [qwen_tts/cli/demo.py:258-258]() |
| Language dropdown | Standardized language selection | Built from `tts.model.get_supported_languages()` [qwen_tts/cli/demo.py:271-271]() |
| Display mapping | Title-case display names | `_build_choices_and_map()` maps display names to internal codes [qwen_tts/cli/demo.py:39-44]() |
| Audio normalization | Converts various audio formats to float32 | `_normalize_audio()` handles int/float conversion and clipping [qwen_tts/cli/demo.py:192-221]() |
| Error handling | Try-catch in all generation handlers | Returns error messages to status textbox [qwen_tts/cli/demo.py:318-335]() |

**Language and speaker mapping:**

The demo builds display-friendly dropdown choices by calling model methods:
- `tts.model.get_supported_languages()` [qwen_tts/cli/demo.py:271-271]() → returns list like `["Chinese", "English", "Auto", ...]`
- `tts.model.get_supported_speakers()` [qwen_tts/cli/demo.py:276-276]() → returns list like `["Vivian", "Ryan", ...]`

These are converted to title-case for display using `_title_case_display()` [qwen_tts/cli/demo.py:33-36](), and a reverse mapping is maintained to convert user selections back to internal codes [qwen_tts/cli/demo.py:39-44]().

Sources: [qwen_tts/cli/demo.py:254-284](), [qwen_tts/cli/demo.py:33-44](), [qwen_tts/cli/demo.py:257-266](), [qwen_tts/cli/demo.py:271-275]()

## Audio Processing Pipeline

The demo implements a robust audio handling pipeline that normalizes various input formats into a consistent internal representation:

Title: Audio Processing Flow
```mermaid
flowchart TD
    Input["Audio Input<br/>Multiple formats"]
    
    subgraph "Input Format Detection"
        Tuple["Tuple Format<br/>(sr, ndarray)"]
        Dict["Dict Format<br/>{'sampling_rate': sr, 'data': ndarray}"]
    end
    
    Normalize["_normalize_audio()<br/>Convert to float32"]
    
    subgraph "Normalization Steps"
        IntCheck["Integer dtype?"]
        IntConv["Scale by max value<br/>to [-1, 1]"]
        FloatCheck["Float dtype?"]
        FloatScale["Scale if |max| > 1"]
        Clip["Clip to [-1, 1]"]
        Mono["Convert to mono<br/>if multichannel"]
    end
    
    ToTuple["_audio_to_tuple()<br/>Returns (ndarray, sr)"]
    Model["Pass to model API"]
    
    Input --> Tuple
    Input --> Dict
    
    Tuple --> ToTuple
    Dict --> ToTuple
    
    ToTuple --> Normalize
    
    Normalize --> IntCheck
    IntCheck -->|Yes| IntConv
    IntCheck -->|No| FloatCheck
    FloatCheck -->|Yes| FloatScale
    IntConv --> Clip
    FloatScale --> Clip
    Clip --> Mono
    Mono --> Model
```

**Audio format handling functions:**

1. **`_audio_to_tuple()`** [qwen_tts/cli/demo.py:224-238](): Detects whether input is a `(sr, wav)` tuple or Gradio's dict format with `sampling_rate` and `data` keys. Returns standardized `(ndarray, sr)` tuple or `None`.

2. **`_normalize_audio()`** [qwen_tts/cli/demo.py:192-221](): Converts audio to float32 in the range [-1, 1]:
   - Integer inputs: Divides by the max value of the dtype (handles signed/unsigned).
   - Float inputs: Scales only if values exceed 1.0.
   - Always clips to [-1, 1].
   - Converts multichannel to mono by averaging.

3. **`_wav_to_gradio_audio()`** [qwen_tts/cli/demo.py:241-243](): Converts model output back to Gradio's expected `(sr, ndarray)` format.

Sources: [qwen_tts/cli/demo.py:192-243]()

## Generation Handler Pattern

Each model type implements generation handlers that follow a consistent pattern:

```python
def run_<type>(input_params...):
    try:
        # 1. Validate inputs
        if not text or not text.strip():
            return None, "Error message"
        
        # 2. Convert UI selections to internal codes
        language = lang_map.get(lang_disp, "Auto")
        speaker = spk_map.get(spk_disp, spk_disp)
        
        # 3. Collect default generation kwargs
        kwargs = _gen_common_kwargs()
        
        # 4. Call model API
        wavs, sr = tts.generate_<method>(
            text=text.strip(),
            language=language,
            ...,
            **kwargs,
        )
        
        # 5. Convert output and return success
        return _wav_to_gradio_audio(wavs[0], sr), "Finished."
    except Exception as e:
        return None, f"{type(e).__name__}: {e}"
```

This pattern is implemented in:
- **`run_instruct()`** [qwen_tts/cli/demo.py:317-335](): Calls `generate_custom_voice()` for CustomVoice models.
- **`run_voice_design()`** [qwen_tts/cli/demo.py:364-380](): Calls `generate_voice_design()` for VoiceDesign models.
- **`run_voice_clone()`** [qwen_tts/cli/demo.py:420-444](): Calls `generate_voice_clone()` for Base models.

The `_collect_gen_kwargs()` function [qwen_tts/cli/demo.py:178-189]() processes generation parameters passed via command-line arguments (like `--max-new-tokens`, `--temperature`, etc.), allowing users to customize sampling behavior without modifying code.

Sources: [qwen_tts/cli/demo.py:317-380](), [qwen_tts/cli/demo.py:420-444](), [qwen_tts/cli/demo.py:178-189]()

## Voice Clone Prompt Persistence

The Base model interface includes a unique "Save / Load Voice" tab that enables reusable voice prompts. This solves the problem of repeatedly extracting features from the same reference audio.

Title: Voice Prompt Persistence
```mermaid
sequenceDiagram
    participant User
    participant UI as "Gradio UI"
    participant SaveHandler as "save_prompt()"
    participant API as "create_voice_clone_prompt()"
    participant File as "Prompt File (.pt)"
    participant LoadHandler as "load_prompt_and_gen()"
    participant GenAPI as "generate_voice_clone()"
    
    User->>UI: Upload ref audio + text
    UI->>SaveHandler: ref_aud, ref_txt, use_xvec
    SaveHandler->>API: ref_audio, ref_text, x_vector_only_mode
    API-->>SaveHandler: List[VoiceClonePromptItem]
    SaveHandler->>SaveHandler: Convert to dict with asdict()
    SaveHandler->>File: torch.save(payload, path)
    File-->>User: Download prompt file
    
    Note over User,File: --- Later session ---
    
    User->>UI: Upload prompt file + new text
    UI->>LoadHandler: file_obj, text, language
    LoadHandler->>File: torch.load(path)
    File-->>LoadHandler: payload dict
    LoadHandler->>LoadHandler: Reconstruct VoiceClonePromptItem objects
    LoadHandler->>GenAPI: text, language, voice_clone_prompt=items
    GenAPI-->>LoadHandler: wavs, sr
    LoadHandler-->>User: Generated audio
```

**Implementation details:**

1. **Saving** [qwen_tts/cli/demo.py:501-524]():
   - Calls `tts.create_voice_clone_prompt()` to extract voice features.
   - Converts `VoiceClonePromptItem` objects to dicts using `asdict()`.
   - Stores as `{"items": [dict, ...]}` using `torch.save()`.
   - Returns path to temporary file for user download.

2. **Loading** [qwen_tts/cli/demo.py:526-579]():
   - Reads file using `torch.load()` with `weights_only=True` for security.
   - Validates payload structure (must have `items` list).
   - Reconstructs `VoiceClonePromptItem` objects from dicts.
   - Passes reconstructed items to `generate_voice_clone()`.

Sources: [qwen_tts/cli/demo.py:452-582]()

## HTTPS and Server Configuration

The demo supports HTTPS configuration via command-line arguments to enable microphone access in browsers, which requires a secure context.

**Launching with HTTPS:**

```bash
qwen-tts-demo Qwen/Qwen3-TTS-12Hz-1.7B-Base \
  --ip 0.0.0.0 --port 8000 \
  --ssl-certfile cert.pem \
  --ssl-keyfile key.pem \
  --no-ssl-verify
```

The SSL configuration [qwen_tts/cli/demo.py:138-154]() is passed to Gradio's `launch()` method [qwen_tts/cli/demo.py:618-627](). The demo also supports adjusting queue concurrency via the `--concurrency` argument [qwen_tts/cli/demo.py:131-134](), which defaults to 16 [qwen_tts/cli/demo.py:133-133]().

Sources: [qwen_tts/cli/demo.py:131-154](), [qwen_tts/cli/demo.py:618-630]()

---

# Page: Demo Interface Features

# Demo Interface Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [finetuning/prepare_data.py](finetuning/prepare_data.py)
- [qwen_tts/cli/demo.py](qwen_tts/cli/demo.py)

</details>



This page documents the Gradio web interface provided by the `qwen-tts-demo` CLI tool (entry point: `qwen_tts.cli.demo:main`). The interface automatically adapts based on the loaded model's `tts_model_type` configuration attribute, presenting distinct UI layouts for `custom_voice`, `voice_design`, and `base` model types.

## Overview

The demo provides a browser-based interface for TTS generation without code. Implemented in [qwen_tts/cli/demo.py](), it uses Gradio components (`gr.Textbox`, `gr.Audio`, `gr.Dropdown`, etc.) that map directly to `Qwen3TTSModel` generation methods. The interface detects model type at runtime and constructs the appropriate UI workflow.

**Sources:** [qwen_tts/cli/demo.py:16-168](), [README.md:36]()

## Model Type Detection and UI Construction

The `main()` function in [qwen_tts/cli/demo.py]() loads the model using `Qwen3TTSModel.from_pretrained()`, reads `model.tts_model_type` from the checkpoint configuration, and dispatches to the appropriate `build_demo()` implementation based on the model variant.

**Model Type Detection and UI Dispatch Flow**

```mermaid
flowchart TD
    main["main()<br/>qwen_tts/cli/demo.py"] --> parse["build_parser()<br/>argparse.parse_args()"]
    parse --> load["tts = Qwen3TTSModel.from_pretrained(<br/>ckpt, device_map=args.device, ... )"]
    load --> detect["kind = _detect_model_kind(tts)"]
    detect --> check["tts.tts_model_type"]
    
    check -->|"'custom_voice'"| buildCV["demo = build_demo(tts, kind, args)<br/>CustomVoice layout"]
    check -->|"'voice_design'"| buildVD["demo = build_demo(tts, kind, args)<br/>VoiceDesign layout"]
    check -->|"'base'"| buildBase["demo = build_demo(tts, kind, args)<br/>Base model tabs"]
    
    buildCV --> queue["demo.queue(concurrency_count=args.concurrency)"]
    buildVD --> queue
    buildBase --> queue
    
    queue --> launch["demo.launch(<br/>server_name=args.ip,<br/>server_port=args.port,<br/>ssl_certfile=args.ssl_certfile,<br/>ssl_keyfile=args.ssl_keyfile)"]
    
    launch --> serve["Gradio server listening"]
```

**Sources:** [qwen_tts/cli/demo.py:595-630](), [qwen_tts/cli/demo.py:246-252](), [qwen_tts/cli/demo.py:254-593]()

## CustomVoice Model Interface

For `tts_model_type='custom_voice'`, the interface provides controls for the 9 pre-defined premium speakers with optional instruction-based control via the `instruct` parameter.

### Layout and Components

The UI uses `gr.Blocks` with two columns (input/output). Components are defined in [qwen_tts/cli/demo.py:286-337]().

| Component Variable | Gradio Type | Maps To | Code Reference |
|-------------------|-------------|---------|----------------|
| `text_in` | `gr.Textbox(lines=5)` | `generate_custom_voice(text=...)` | [qwen_tts/cli/demo.py:289-293]() |
| `lang_dropdown` | `gr.Dropdown(choices=lang_choices)` | `generate_custom_voice(language=...)` | [qwen_tts/cli/demo.py:295-300]() |
| `spk_dropdown` | `gr.Dropdown(choices=spk_choices)` | `generate_custom_voice(speaker=...)` | [qwen_tts/cli/demo.py:301-306]() |
| `instruct_in` | `gr.Textbox(lines=3)` | `generate_custom_voice(instruct=...)` | [qwen_tts/cli/demo.py:307-311]() |
| `gen_btn` | `gr.Button("Generate")` | Triggers `run_instruct()` | [qwen_tts/cli/demo.py:312]() |
| `audio_out` | `gr.Audio(label="Generated Audio")` | Receives `_wav_to_gradio_audio()` output | [qwen_tts/cli/demo.py:314]() |
| `status_box` | `gr.Textbox(label="Status")` | Displays errors | [qwen_tts/cli/demo.py:315]() |

**Sources:** [qwen_tts/cli/demo.py:286-337](), [qwen_tts/cli/demo.py:257-266]()

### CustomVoice Generation Handler Flow

The `gen_btn.click()` event binds to the `run_instruct()` handler which performs validation, mapping, and API invocation.

**run_instruct() Execution Flow**

```mermaid
flowchart TD
    click["gen_btn.click(run_instruct)"] --> recv["run_instruct(<br/>text_in, lang_dropdown,<br/>spk_dropdown, instruct_in)"]
    
    recv --> val1{"text_in?"}
    val1 -->|"empty"| err1["return (None, 'Error: text required')"]
    val1 -->|"ok"| val2{"spk_dropdown?"}
    
    val2 -->|"empty"| err2["return (None, 'Error: speaker required')"]
    val2 -->|"ok"| map["lang = lang_map[lang_dropdown]<br/>spk = spk_map[spk_dropdown]"]
    
    map --> kwargs["gen_kwargs = _collect_gen_kwargs(args)"]
    kwargs --> gen["wavs, sr = tts.generate_custom_voice(<br/>text=text_in,<br/>language=lang,<br/>speaker=spk,<br/>instruct=instruct_in or None,<br/>**gen_kwargs)"]
    
    gen --> conv["audio_data = _wav_to_gradio_audio(<br/>wavs[0], sr)"]
    conv --> ret["return (audio_data, f'Generated {len(wavs[0])} samples')"]
```

**Sources:** [qwen_tts/cli/demo.py:317-337](), [qwen_tts/cli/demo.py:257-266](), [qwen_tts/cli/demo.py:178-189]()

## VoiceDesign Model Interface

For `tts_model_type='voice_design'`, the interface accepts natural language voice descriptions as the `instruct` parameter to `generate_voice_design()`.

### Layout and Components

Defined in [qwen_tts/cli/demo.py:339-382]() as `gr.Blocks` with a two-column layout.

| Component Variable | Gradio Type | Maps To | Code Reference |
|-------------------|-------------|---------|----------------|
| `text_in` | `gr.Textbox(lines=5)` | `generate_voice_design(text=...)` | [qwen_tts/cli/demo.py:342-346]() |
| `lang_dropdown` | `gr.Dropdown(choices=lang_choices)` | `generate_voice_design(language=...)` | [qwen_tts/cli/demo.py:347-353]() |
| `design_in` | `gr.Textbox(lines=3)` | `generate_voice_design(instruct=...)` | [qwen_tts/cli/demo.py:354-358]() |
| `gen_btn` | `gr.Button("Generate")` | Triggers `run_voice_design()` | [qwen_tts/cli/demo.py:359]() |
| `audio_out` | `gr.Audio(label="Generated Audio")` | Receives `_wav_to_gradio_audio()` output | [qwen_tts/cli/demo.py:361]() |

**Sources:** [qwen_tts/cli/demo.py:339-382]()

## Base Model Interface

For `tts_model_type='base'`, the interface provides two workflows in separate `gr.Tabs`: Tab 1 for immediate clone+generate, and Tab 2 for saving/loading reusable voice prompts as `.pt` files.

### Tab 1: Clone & Generate

This tab performs voice cloning and generation in a single step using `tts.generate_voice_clone()`. The `x_vector_only` checkbox toggles between ICL mode (requires `ref_text`) and x-vector mode (ref_text optional).

**Clone & Generate Component Bindings**

| Component Variable | Gradio Type | Maps To | Code Reference |
|-------------------|-------------|---------|----------------|
| `ref_audio_in` | `gr.Audio(type="filepath")` | `generate_voice_clone(ref_audio=...)` | [qwen_tts/cli/demo.py:389-391]() |
| `ref_text_in` | `gr.Textbox(lines=3)` | `generate_voice_clone(ref_text=...)` | [qwen_tts/cli/demo.py:392-396]() |
| `x_vector_only` | `gr.Checkbox(value=False)` | `generate_voice_clone(x_vector_only_mode=...)` | [qwen_tts/cli/demo.py:397-400]() |
| `target_text_in` | `gr.Textbox(lines=5)` | `generate_voice_clone(text=...)` | [qwen_tts/cli/demo.py:403-407]() |
| `gen_btn` | `gr.Button("Generate")` | Triggers `run_voice_clone()` | [qwen_tts/cli/demo.py:414]() |

**Sources:** [qwen_tts/cli/demo.py:386-450]()

### Tab 2: Save / Load Voice

This tab enables a reusable prompt workflow: extract voice features once using `tts.create_voice_clone_prompt()`, save to `.pt`, then load for multiple generations.

**Save Voice Section Components**

| Component Variable | Gradio Type | Handler | Code Reference |
|-------------------|-------------|---------|----------------|
| `ref_audio_save` | `gr.Audio(type="filepath")` | `save_prompt()` input | [qwen_tts/cli/demo.py:462]() |
| `ref_text_save` | `gr.Textbox(lines=3)` | `save_prompt()` input | [qwen_tts/cli/demo.py:463-467]() |
| `save_btn` | `gr.Button("Save Voice File")` | Triggers `save_prompt()` | [qwen_tts/cli/demo.py:472]() |
| `prompt_file_out` | `gr.File(label="Download Voice File")` | Receives `.pt` file path | [qwen_tts/cli/demo.py:473]() |

**Sources:** [qwen_tts/cli/demo.py:452-582]()

**save_prompt() Handler Flow**

```mermaid
flowchart TD
    click["save_btn.click(save_prompt)"] --> recv["save_prompt(<br/>ref_audio_save, ref_text_save,<br/>x_vector_only_save)"]
    
    recv --> val{"ref_audio_save?"}
    val -->|"ok"| conv["ref_tuple = _audio_to_tuple(<br/>ref_audio_save)"]
    
    conv --> create["prompt_items = tts.create_voice_clone_prompt(<br/>ref_audio=ref_tuple,<br/>ref_text=ref_text_save or None,<br/>x_vector_only_mode=x_vector_only_save)"]
    
    create --> items["List[VoiceClonePromptItem]"]
    items --> serial["items_dict = [asdict(item)<br/>for item in prompt_items]"]
    
    serial --> payload["payload = {'items': items_dict}"]
    payload --> save["torch.save(payload, tmp_file.name)"]
    save --> ret["return (tmp_file.name, 'Voice saved')"]
```

**Sources:** [qwen_tts/cli/demo.py:501-524](), [qwen_tts/qwen3_tts_model.py:30]()

## Utility Functions

### Audio Normalization Pipeline

The demo normalizes audio inputs from various Gradio formats into standardized `(numpy.ndarray, sample_rate)` tuples for API compatibility.

**_audio_to_tuple() and _normalize_audio() Processing**

```mermaid
flowchart TD
    input["Gradio Audio Input"] --> audio_to_tuple["_audio_to_tuple(audio)"]
    
    audio_to_tuple --> check_type{"type?"}
    check_type -->|"tuple"| extract_tuple["waveform, sr = audio"]
    check_type -->|"dict"| extract_dict["waveform, sr = audio['array'], audio['sampling_rate']"]
    
    extract_tuple --> normalize["_normalize_audio(waveform)"]
    extract_dict --> normalize
    
    normalize --> dtype_check{"waveform.dtype?"}
    dtype_check -->|"integer"| int_conv["waveform = waveform.astype(float32)<br/>waveform /= max(abs(info.min), info.max)"]
    
    int_conv --> clip["waveform = np.clip(waveform, -1.0, 1.0)"]
    
    clip --> channel_check{"waveform.ndim > 1?"}
    channel_check -->|"yes"| mono["waveform = np.mean(waveform, axis=1)"]
    channel_check -->|"no"| done["return (waveform, sr)"]
    mono --> done
```

**Sources:** [qwen_tts/cli/demo.py:192-238]()

### Display Name Mapping

The UI uses human-readable display names (e.g., "Uncle Fu") while internal APIs require exact IDs (e.g., "Uncle_Fu"). The `_build_choices_and_map()` function creates bidirectional mappings.

**Sources:** [qwen_tts/cli/demo.py:33-44](), [qwen_tts/cli/demo.py:257-266]()

### Generation Parameter Collection

CLI arguments configure default generation parameters passed to all `generate_*()` calls via `**gen_kwargs`.

| CLI Argument | API Parameter | Code Reference |
|--------------|---------------|----------------|
| `--max-new-tokens` | `max_new_tokens` | [qwen_tts/cli/demo.py:157]() |
| `--temperature` | `temperature` | [qwen_tts/cli/demo.py:158]() |
| `--top-k` | `top_k` | [qwen_tts/cli/demo.py:159]() |
| `--top-p` | `top_p` | [qwen_tts/cli/demo.py:160]() |
| `--repetition-penalty` | `repetition_penalty` | [qwen_tts/cli/demo.py:161]() |

**Sources:** [qwen_tts/cli/demo.py:157-166](), [qwen_tts/cli/demo.py:178-189]()

---

# Page: Demo Configuration

# Demo Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [qwen_tts/cli/demo.py](qwen_tts/cli/demo.py)

</details>



This page documents the command-line arguments and server configuration options for the `qwen-tts-demo` tool. For information about the Gradio interface features and UI components, see [Demo Interface Features](#7.1). For general installation and basic usage, see [Getting Started](#2).

The `qwen-tts-demo` command launches a Gradio web interface for any Qwen3-TTS model variant (CustomVoice, VoiceDesign, or Base). This page covers all configuration parameters available through command-line flags, including server settings, model loading options, SSL/HTTPS setup, and default generation parameters.

## Command-Line Argument Reference

The demo tool is implemented in [qwen_tts/cli/demo.py:62-168]() via the `build_parser()` function. The entry point is defined in the package metadata as `qwen-tts-demo = qwen_tts.cli.demo:main` [pyproject.toml:39-39]().

### Argument Categories

**Model Checkpoint**

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `checkpoint_pos` | positional | `None` | Model path or HuggingFace repo ID (positional) [qwen_tts/cli/demo.py:79-83]() |
| `-c, --checkpoint` | flag | `None` | Model path or HuggingFace repo ID (optional if positional provided) [qwen_tts/cli/demo.py:84-89]() |

**Model Loading Configuration**

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--device` | string | `cuda:0` | Device for `device_map` (e.g., `cpu`, `cuda`, `cuda:0`) [qwen_tts/cli/demo.py:93-96]() |
| `--dtype` | choice | `bfloat16` | Torch dtype for model weights (`bfloat16`, `float16`, `float32`) [qwen_tts/cli/demo.py:98-102]() |
| `--flash-attn/--no-flash-attn` | boolean | `True` | Enable or disable FlashAttention-2 [qwen_tts/cli/demo.py:104-109]() |

**Server Configuration**

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--ip` | string | `0.0.0.0` | Server bind IP address for Gradio [qwen_tts/cli/demo.py:113-116]() |
| `--port` | integer | `8000` | Server port for Gradio [qwen_tts/cli/demo.py:118-122]() |
| `--share/--no-share` | boolean | `False` | Create public Gradio share link [qwen_tts/cli/demo.py:124-129]() |
| `--concurrency` | integer | `16` | Gradio queue concurrency limit [qwen_tts/cli/demo.py:131-135]() |

**HTTPS/SSL Configuration**

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--ssl-certfile` | path | `None` | Path to SSL certificate file for HTTPS [qwen_tts/cli/demo.py:139-142]() |
| `--ssl-keyfile` | path | `None` | Path to SSL private key file for HTTPS [qwen_tts/cli/demo.py:143-147]() |
| `--ssl-verify/--no-ssl-verify` | boolean | `True` | Whether to verify SSL certificates [qwen_tts/cli/demo.py:149-154]() |

**Generation Parameter Defaults**

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--max-new-tokens` | integer | `None` | Maximum new tokens for generation [qwen_tts/cli/demo.py:157-157]() |
| `--temperature` | float | `None` | Sampling temperature [qwen_tts/cli/demo.py:158-158]() |
| `--top-k` | integer | `None` | Top-k sampling parameter [qwen_tts/cli/demo.py:159-159]() |
| `--top-p` | float | `None` | Top-p (nucleus) sampling parameter [qwen_tts/cli/demo.py:160-160]() |
| `--repetition-penalty` | float | `None` | Repetition penalty multiplier [qwen_tts/cli/demo.py:161-161]() |
| `--subtalker-top-k` | integer | `None` | Subtalker top-k (tokenizer v2 only) [qwen_tts/cli/demo.py:162-162]() |
| `--subtalker-top-p` | float | `None` | Subtalker top-p (tokenizer v2 only) [qwen_tts/cli/demo.py:163-163]() |
| `--subtalker-temperature` | float | `None` | Subtalker temperature (tokenizer v2 only) [qwen_tts/cli/demo.py:164-166]() |

Sources: [qwen_tts/cli/demo.py:62-168](), [pyproject.toml:38-39]()

## Configuration Processing Flow

The following diagram shows how command-line arguments flow through the demo initialization process in `main()` [qwen_tts/cli/demo.py:595-634]():

### Diagram: CLI to Code Entity Flow

```mermaid
graph TB
    subgraph "CLI Entry"
        Args["argparse.Namespace<br/>(from build_parser)"]
    end
    
    subgraph "Logic Processing"
        CkptRes["_resolve_checkpoint()<br/>demo.py:171-175"]
        DtypeConv["_dtype_from_str()<br/>demo.py:47-55"]
        GenKwargs["_collect_gen_kwargs()<br/>demo.py:178-189"]
    end
    
    subgraph "Model Space"
        ModelLoad["Qwen3TTSModel.from_pretrained()<br/>demo.py:608-613"]
    end
    
    subgraph "UI Space"
        BuildDemo["build_demo()<br/>demo.py:254-592"]
        LaunchConfig["launch_kwargs dict<br/>demo.py:618-627"]
    end
    
    Args --> CkptRes
    Args --> DtypeConv
    Args --> GenKwargs
    
    CkptRes --> ModelLoad
    DtypeConv --> ModelLoad
    Args --> ModelLoad
    
    GenKwargs --> BuildDemo
    ModelLoad --> BuildDemo
    CkptRes --> BuildDemo
    
    Args --> LaunchConfig
    
    BuildDemo --> GradioLaunch["demo.queue().launch()<br/>demo.py:629"]
    LaunchConfig --> GradioLaunch
```

Sources: [qwen_tts/cli/demo.py:595-634](), [qwen_tts/cli/demo.py:47-55](), [qwen_tts/cli/demo.py:171-189]()

## Network and Port Configuration

The `--ip` and `--port` flags control server binding. These are mapped to `server_name` and `server_port` in the `launch_kwargs` dictionary [qwen_tts/cli/demo.py:618-621]().

```python
launch_kwargs = {
    "server_name": args.ip,
    "server_port": args.port,
    "share": args.share,
}
```

- **IP Binding**: Use `0.0.0.0` to listen on all interfaces or `127.0.0.1` for local access only [qwen_tts/cli/demo.py:113-116]().
- **Public Sharing**: The `--share` flag enables Gradio's public link feature [qwen_tts/cli/demo.py:124-129]().
- **Concurrency**: The `--concurrency` argument sets `default_concurrency_limit` on the Gradio queue [qwen_tts/cli/demo.py:629]().

Sources: [qwen_tts/cli/demo.py:112-135](), [qwen_tts/cli/demo.py:618-629]()

## HTTPS/SSL Configuration

### Why HTTPS is Required
When using the **Base model** (Voice Cloning), the web UI requires microphone access. Modern browsers block microphone permissions on non-secure origins. Providing SSL certificates allows the demo to run over `https://`, enabling microphone functionality.

### SSL Parameter Implementation
The demo processes SSL arguments and injects them into the Gradio `launch()` call [qwen_tts/cli/demo.py:622-627]():

```python
launch_kwargs.update({
    "ssl_verify": True if args.ssl_verify else False,
})
if args.ssl_certfile is not None:
    launch_kwargs["ssl_certfile"] = args.ssl_certfile
if args.ssl_keyfile is not None:
    launch_kwargs["ssl_keyfile"] = args.ssl_keyfile
```

Sources: [qwen_tts/cli/demo.py:138-154](), [qwen_tts/cli/demo.py:622-627]()

## Model Loading Logic

The demo uses `Qwen3TTSModel.from_pretrained` to initialize the model based on CLI flags [qwen_tts/cli/demo.py:608-613]().

### Diagram: Model Initialization Parameters

```mermaid
graph LR
    subgraph "CLI Arguments"
        A1["--device"]
        A2["--dtype"]
        A3["--flash-attn"]
    end

    subgraph "Code Transformation"
        F1["_dtype_from_str()"]
        F2["attn_impl logic"]
    end

    subgraph "Qwen3TTSModel Space"
        Init["from_pretrained()"]
        Inst["Model Instance"]
    end

    A1 -->|device_map| Init
    A2 --> F1
    F1 -->|torch_dtype| Init
    A3 --> F2
    F2 -->|attn_implementation| Init
    Init --> Inst
```

- **Precision**: `_dtype_from_str` supports `bf16`, `fp16`, and `fp32` variants [qwen_tts/cli/demo.py:47-55]().
- **Attention**: `attn_implementation` defaults to `"flash_attention_2"` if `--flash-attn` is set (default) [qwen_tts/cli/demo.py:104-109](), [qwen_tts/cli/demo.py:606-612]().

Sources: [qwen_tts/cli/demo.py:47-55](), [qwen_tts/cli/demo.py:605-613]()

## Generation Parameter Defaults

Optional generation parameters set via CLI are collected into a dictionary using `_collect_gen_kwargs()` [qwen_tts/cli/demo.py:178-189](). This dictionary is passed to `build_demo()` and serves as the baseline for all synthesis requests in the UI.

### Subtalker Parameters (12Hz Models)
For models using the `12Hz` tokenizer (v2), the following parameters control the `CodePredictor` component:
- `subtalker_top_k` [qwen_tts/cli/demo.py:162]()
- `subtalker_top_p` [qwen_tts/cli/demo.py:163]()
- `subtalker_temperature` [qwen_tts/cli/demo.py:165]()

These parameters are filtered to exclude `None` values before being passed to the model's generation methods [qwen_tts/cli/demo.py:189-189]().

Sources: [qwen_tts/cli/demo.py:157-166](), [qwen_tts/cli/demo.py:178-189]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwen_tts/core/models/modeling_qwen3_tts.py](qwen_tts/core/models/modeling_qwen3_tts.py)
- [qwen_tts/inference/qwen3_tts_model.py](qwen_tts/inference/qwen3_tts_model.py)

</details>



## Purpose and Scope

This section covers advanced features and configurations of Qwen3-TTS that extend beyond basic usage. Topics include streaming generation architecture, multi-language processing, generation parameter tuning, and performance optimization techniques.

For basic model usage and API reference, see [Python API Reference](#5). For fine-tuning workflows, see [Fine-tuning Guide](#6).

## Overview

Qwen3-TTS provides several advanced capabilities:

- **Streaming Generation**: Dual-Track hybrid architecture enabling low-latency (<100ms) real-time synthesis. For details, see [Streaming Generation](#8.1).
- **Multi-Language Support**: Support for 10 languages with automatic detection and cross-lingual synthesis. For details, see [Multi-Language Support](#8.2).
- **Generation Control**: Fine-grained control through sampling parameters, repetition penalties, and sub-talker configurations. For details, see [Generation Parameters Reference](#8.3).
- **Speaker Encoding**: ECAPA-TDNN architecture for robust speaker representation extraction.

## Speaker Encoder Architecture

The speaker encoder uses an ECAPA-TDNN (Emphasized Channel Attention, Propagation and Aggregation in Time Delay Neural Network) architecture to extract robust speaker embeddings from reference audio.

### Speaker Encoder Pipeline

```mermaid
graph TB
    Audio["Audio Input<br/>(waveform)"]
    MelSpec["mel_spectrogram()<br/>Convert to Mel Spectrogram"]
    Encoder["Qwen3TTSSpeakerEncoder<br/>ECAPA-TDNN"]
    
    subgraph "ECAPA-TDNN Layers"
        TDNN1["TimeDelayNetBlock<br/>Initial TDNN"]
        SE1["SqueezeExcitationRes2NetBlock<br/>SE-Res2Net Layer 1"]
        SE2["SqueezeExcitationRes2NetBlock<br/>SE-Res2Net Layer 2"]
        SE3["SqueezeExcitationRes2NetBlock<br/>SE-Res2Net Layer 3"]
        MFA["TimeDelayNetBlock<br/>Multi-layer Feature Aggregation"]
        ASP["AttentiveStatisticsPooling<br/>Attention-based Pooling"]
        FC["Conv1d Linear<br/>Final Projection"]
    end
    
    Embedding["Speaker Embedding<br/>(enc_dim dimensional)"]
    
    Audio --> MelSpec
    MelSpec --> Encoder
    Encoder --> TDNN1
    TDNN1 --> SE1
    SE1 --> SE2
    SE2 --> SE3
    SE3 --> MFA
    MFA --> ASP
    ASP --> FC
    FC --> Embedding
```

**Speaker Encoder Architecture Diagram**: ECAPA-TDNN processing pipeline from audio waveform to speaker embedding.

### Key Components

| Component | Class/Function | Description |
|-----------|---------------|-------------|
| Mel Conversion | `mel_spectrogram()` | Converts waveform to mel spectrogram using librosa filterbank. |
| Speaker Encoder | `Qwen3TTSSpeakerEncoder` | Main encoder implementing ECAPA-TDNN. |
| TDNN Block | `TimeDelayNetBlock` | Time-delay convolution with dilation. |
| SE-Res2Net | `SqueezeExcitationRes2NetBlock` | Combines Res2Net with squeeze-excitation attention. |
| Res2Net | `Res2NetBlock` | Multi-scale feature extraction. |
| SE Block | `SqueezeExcitationBlock` | Channel attention mechanism. |
| ASP | `AttentiveStatisticsPooling` | Weighted pooling using attention. |

**Sources**: [qwen_tts/core/models/modeling_qwen3_tts.py:311-394](), [qwen_tts/core/models/modeling_qwen3_tts.py:399-464](), [qwen_tts/core/models/modeling_qwen3_tts.py:95-127](), [qwen_tts/core/models/modeling_qwen3_tts.py:269-309]()

### Mel Spectrogram Configuration

The speaker encoder requires mel spectrograms computed with specific parameters:

```mermaid
graph LR
    subgraph "mel_spectrogram Parameters"
        Waveform["Input<br/>y: waveform tensor"]
        NFFT["n_fft: FFT size"]
        NumMels["num_mels: mel bins"]
        SR["sampling_rate: audio SR"]
        HopSize["hop_size: frame shift"]
        WinSize["win_size: window length"]
        Fmin["fmin: min frequency"]
        Fmax["fmax: max frequency"]
    end
    
    Waveform --> STFT["torch.stft<br/>with Hann window"]
    NFFT --> STFT
    HopSize --> STFT
    WinSize --> STFT
    
    STFT --> MagSpec["Magnitude Spectrum"]
    
    MelBasis["librosa_mel_fn<br/>Mel filterbank"]
    NumMels --> MelBasis
    SR --> MelBasis
    NFFT --> MelBasis
    Fmin --> MelBasis
    Fmax --> MelBasis
    
    MagSpec --> MatMul["Matrix Multiply"]
    MelBasis --> MatMul
    MatMul --> LogCompress["dynamic_range_compression_torch<br/>log compression"]
    LogCompress --> MelOut["Mel Spectrogram Output"]
```

**Mel Spectrogram Computation Flow**: Shows the transformation from waveform to log mel spectrogram.

The function uses reflection padding to maintain temporal alignment and applies dynamic range compression for numerical stability.

**Sources**: [qwen_tts/core/models/modeling_qwen3_tts.py:399-464](), [qwen_tts/core/models/modeling_qwen3_tts.py:396-397]()

## Rotary Position Embeddings

Qwen3-TTS employs two types of rotary position embeddings (RoPE) for different model components:

### Standard RoPE

Used by the main TTS model and code predictor:

- **Class**: `Qwen3TTSRotaryEmbedding`
- **Implementation**: Standard 1D rotary embeddings for sequential positions.
- **Location**: Applied in `Qwen3TTSAttention` layers.

### Multimodal RoPE (M-RoPE)

Used by the talker model to handle 3D positional information:

- **Class**: `Qwen3TTSTalkerRotaryEmbedding`
- **Implementation**: 3D embeddings split across temporal, height, and width dimensions.
- **Application**: `apply_multimodal_rotary_pos_emb()` applies separate rotations for each dimension.
- **Configuration**: `mrope_section` parameter defines channel splits for each dimension.

```mermaid
graph TB
    subgraph "Standard RoPE"
        SPos["position_ids<br/>(1D sequence)"]
        SInvFreq["inv_freq<br/>(frequencies)"]
        SEmb["cos, sin embeddings"]
        SPos --> SEmb
        SInvFreq --> SEmb
    end
    
    subgraph "Multimodal RoPE (M-RoPE)"
        MPos["position_ids<br/>(3D: temporal, height, width)"]
        MInvFreq["inv_freq<br/>(frequencies)"]
        MSection["mrope_section<br/>[dim_t, dim_h, dim_w]"]
        MSplit["Split head_dim<br/>across 3 modalities"]
        MEmb["cos, sin for each dimension"]
        
        MPos --> MSplit
        MInvFreq --> MSplit
        MSection --> MSplit
        MSplit --> MEmb
    end
    
    QKV["Query, Key tensors"]
    
    SEmb --> Apply1["apply_rotary_pos_emb()"]
    MEmb --> Apply2["apply_multimodal_rotary_pos_emb()"]
    
    QKV --> Apply1
    QKV --> Apply2
    
    Apply1 --> Out1["Rotated Q, K"]
    Apply2 --> Out2["Rotated Q, K"]
```

**RoPE Variants Comparison**: Standard vs Multimodal rotary position embeddings.

**Sources**: [qwen_tts/core/models/modeling_qwen3_tts.py:561-593](), [qwen_tts/core/models/modeling_qwen3_tts.py:526-559](), [qwen_tts/core/models/modeling_qwen3_tts.py:660-724](), [qwen_tts/core/models/modeling_qwen3_tts.py:858-882]()

## Model Component Integration

The main `Qwen3TTSForConditionalGeneration` model integrates multiple specialized components:

```mermaid
graph TB
    subgraph "Model Initialization"
        Config["Qwen3TTSConfig"]
        TalkerCfg["Qwen3TTSTalkerConfig"]
        CodePredCfg["Qwen3TTSTalkerCodePredictorConfig"]
        SpkEncCfg["Qwen3TTSSpeakerEncoderConfig"]
    end
    
    subgraph "Main Model Components"
        Talker["talker: Qwen3TTSTalkerModelForConditionalGeneration<br/>Generates first codebook"]
        CodePred["code_predictor: Qwen3TTSTalkerCodePredictorModelForConditionalGeneration<br/>Generates remaining codebooks"]
        SpkEnc["speaker_encoder: Qwen3TTSSpeakerEncoder<br/>Extracts speaker embeddings"]
        TextEmbed["text_embedding: nn.Embedding<br/>Text token embeddings"]
    end
    
    subgraph "Specialized Embeddings"
        SpkEmbed["speaker_embedding: nn.Embedding<br/>For CustomVoice model"]
        LangEmbed["language_embedding: nn.Embedding<br/>For language IDs"]
        InstEmbed["instruct_embedding: nn.Embedding<br/>For instruction tokens"]
    end
    
    Config --> Talker
    TalkerCfg --> Talker
    Config --> CodePred
    CodePredCfg --> CodePred
    Config --> SpkEnc
    SpkEncCfg --> SpkEnc
    Config --> TextEmbed
    
    Config --> SpkEmbed
    Config --> LangEmbed
    Config --> InstEmbed
    
    Talker --> Generate["generate() method"]
    CodePred --> Generate
    SpkEnc --> Generate
    TextEmbed --> Generate
    SpkEmbed --> Generate
    LangEmbed --> Generate
    InstEmbed --> Generate
```

**Model Component Integration**: How configuration classes initialize specialized components.

The model type (`custom_voice`, `voice_design`, or `base`) is determined by `tts_model_type` in the config and controls which embeddings are activated.

**Sources**: [qwen_tts/core/models/modeling_qwen3_tts.py:1934-2132](), [qwen_tts/core/models/configuration_qwen3_tts.py:1-300]()

## Advanced Generation Patterns

### Caching and Reuse

For repeated generation with the same speaker or prompt, create reusable artifacts:

```mermaid
sequenceDiagram
    participant User
    participant Model as Qwen3TTSModel
    participant SpeakerEnc as speaker_encoder
    participant Tokenizer
    
    Note over User,Tokenizer: One-Time Setup
    User->>Model: create_voice_clone_prompt(ref_audio, ref_text)
    Model->>Tokenizer: encode(ref_audio)
    Tokenizer-->>Model: ref_codes
    Model->>SpeakerEnc: extract_speaker_embedding(ref_audio)
    SpeakerEnc-->>Model: speaker_emb
    Model-->>User: VoiceClonePromptItems(ref_codes, speaker_emb, ...)
    
    Note over User,Tokenizer: Reuse for Multiple Generations
    User->>Model: generate_voice_clone(text_1, voice_clone_prompt=prompt)
    Model-->>User: audio_1
    User->>Model: generate_voice_clone(text_2, voice_clone_prompt=prompt)
    Model-->>User: audio_2
    User->>Model: generate_voice_clone(text_3, voice_clone_prompt=prompt)
    Model-->>User: audio_3
```

**Prompt Reuse Pattern**: Avoiding redundant feature extraction for batch generation.

This pattern is implemented in `create_voice_clone_prompt()` which returns a `VoiceClonePromptItems` object containing pre-computed features.

**Sources**: [qwen_tts/inference/qwen3_tts_model.py:41-52](), [qwen_tts/inference/qwen3_tts_model.py:440-515]()

### Batch Processing Considerations

When processing multiple inputs, the `Qwen3TTSModel` handles list-based inputs for batched inference:

| Scenario | Approach | Key Parameter |
|----------|----------|--------------|
| Same speaker, multiple texts | Use `voice_clone_prompt` parameter | `create_voice_clone_prompt()` |
| Different speakers, batched | Pass lists to `generate_voice_clone()` | `ref_audio`, `ref_text` as lists |
| CustomVoice batched | Pass lists to `generate_custom_voice()` | `text`, `speaker`, `language` as lists |

**Sources**: [qwen_tts/inference/qwen3_tts_model.py:218-245](), [qwen_tts/inference/qwen3_tts_model.py:338-364]()

## Tokenizer Version Selection

Two tokenizer architectures are available with different tradeoffs:

| Feature | V1 (25Hz) | V2 (12Hz) |
|---------|-----------|-----------|
| Frame Rate | 25 Hz | 12.5 Hz |
| Codebooks | Variable | 16 fixed |
| Primary Model | `Qwen3-TTS-Tokenizer-25Hz` | `Qwen3-TTS-Tokenizer-12Hz` |
| Use Case | Higher temporal resolution | Better semantic compression |

Select based on your deployment requirements. V2 (12Hz) is recommended for most use cases and is the default for current model releases.

**Sources**: [qwen_tts/core/models/configuration_qwen3_tts.py:122-123](), [qwen_tts/inference/qwen3_tts_model.py:47-48]()

## Configuration System

### Model Configuration Classes

```mermaid
graph TB
    MainCfg["Qwen3TTSConfig<br/>Main model configuration"]
    
    subgraph "Component Configs"
        TalkerCfg["Qwen3TTSTalkerConfig<br/>talker_config"]
        CodePredCfg["Qwen3TTSTalkerCodePredictorConfig<br/>code_predictor_config"]
        SpkEncCfg["Qwen3TTSSpeakerEncoderConfig<br/>speaker_encoder_config"]
    end
    
    MainCfg --> TalkerCfg
    MainCfg --> CodePredCfg
    MainCfg --> SpkEncCfg
    
    TalkerCfg --> TalkerParams["hidden_size<br/>num_hidden_layers<br/>num_attention_heads<br/>rope_scaling<br/>sliding_window"]
    
    CodePredCfg --> CodePredParams["hidden_size<br/>num_hidden_layers<br/>num_code_groups<br/>vocab_size<br/>layer_types"]
    
    SpkEncCfg --> SpkEncParams["mel_dim<br/>enc_channels<br/>enc_dilations<br/>enc_dim"]
    
    MainCfg --> GlobalParams["tts_model_type<br/>num_languages<br/>spk_id<br/>tokenizer_version"]
```

**Configuration Hierarchy**: Nested configuration structure for model components.

Each component config is a separate dataclass that gets nested within the main `Qwen3TTSConfig`.

**Sources**: [qwen_tts/core/models/configuration_qwen3_tts.py:1-300]()

### Runtime Generation Configuration

Generation behavior is controlled through parameters passed to `generate()` methods:

| Parameter Category | Key Parameters | Purpose |
|-------------------|----------------|---------|
| Length Control | `max_new_tokens` | Maximum tokens to generate. |
| Sampling | `temperature`, `top_p`, `top_k` | Randomness and diversity. |
| Repetition | `repetition_penalty` | Avoid repetitive outputs. |
| Sub-talker | `use_subtalker`, `subtalker_weight` | Enable secondary talker for refinement. |
| Caching | `use_cache` | Enable KV-cache for faster generation. |

For details, see [Generation Parameters Reference](#8.3).

**Sources**: [qwen_tts/core/models/modeling_qwen3_tts.py:2145-2250]()

## Performance Optimization

### Memory Optimization

Enable FlashAttention 2 for reduced memory usage by passing `attn_implementation="flash_attention_2"` during model loading.

```python
model = Qwen3TTSModel.from_pretrained(
    model_path,
    attn_implementation="flash_attention_2",
    torch_dtype=torch.bfloat16,
)
```

**Sources**: [qwen_tts/inference/qwen3_tts_model.py:101-102]()

### Inference Optimization

| Technique | Implementation | Benefit |
|-----------|---------------|---------|
| KV-Caching | `use_cache=True` in generate | Faster autoregressive generation. |
| Prompt Reuse | `create_voice_clone_prompt()` | Avoid redundant encoding. |
| Batch Processing | List inputs to generate methods | Parallelized computation. |
| Mixed Precision | `torch_dtype=torch.bfloat16` | Reduced memory, faster compute. |

**Sources**: [qwen_tts/inference/qwen3_tts_model.py:112-121](), [qwen_tts/inference/qwen3_tts_model.py:440-515]()

### Gradient Checkpointing

For fine-tuning with limited memory, enable gradient checkpointing. The main model class supports this feature via the standard Transformers interface.

**Sources**: [qwen_tts/core/models/modeling_qwen3_tts.py:35](), [qwen_tts/core/models/modeling_qwen3_tts.py:2129-2130]()

## Advanced Embedding Techniques

### Speaker Embedding Modes

The model supports multiple ways to represent speakers:

| Mode | Source | Use Case |
|------|--------|----------|
| X-Vector Only | `speaker_encoder` | Fast inference, less context. |
| ICL (In-Context Learning) | Prompt with ref codes | Better prosody match. |
| Learned Embedding | `speaker_embedding` layer | CustomVoice with fixed ID. |

X-vector mode can be enabled with `x_vector_only_mode=True` in `VoiceClonePromptItem`.

**Sources**: [qwen_tts/inference/qwen3_tts_model.py:41-52]()

### Multi-Scale Feature Aggregation

The speaker encoder uses multi-layer feature aggregation (MFA) to combine representations from different depths:

```mermaid
graph TB
    Input["Input Mel Spectrogram"]
    
    subgraph "Feature Extraction Layers"
        L1["TDNN Layer 1<br/>TimeDelayNetBlock"]
        L2["SE-Res2Net Layer 2<br/>SqueezeExcitationRes2NetBlock"]
        L3["SE-Res2Net Layer 3"]
        L4["SE-Res2Net Layer 4"]
    end
    
    Input --> L1
    L1 --> L2
    L2 --> L3
    L3 --> L4
    
    L2 --> Concat["Concatenate<br/>hidden_states_list[1:]"]
    L3 --> Concat
    L4 --> Concat
    
    Concat --> MFA["MFA<br/>TimeDelayNetBlock"]
    MFA --> ASP["Attentive Statistical Pooling"]
    ASP --> Final["Final Conv1d Projection"]
    Final --> Embedding["Speaker Embedding"]
```

**Multi-Layer Feature Aggregation**: Combining features from multiple encoder depths.

Note that layer 1 output is excluded from concatenation (only layers 2-4 are aggregated), then processed through a final TDNN layer for integration.

**Sources**: [qwen_tts/core/models/modeling_qwen3_tts.py:377-384]()

## Attention Mechanisms

### Query-Key Normalization

Both talker and main model attention layers apply RMS normalization to queries and keys before computing attention:

```mermaid
graph LR
    Q["Query Projection<br/>q_proj"]
    K["Key Projection<br/>k_proj"]
    V["Value Projection<br/>v_proj"]
    
    Q --> QNorm["Qwen3TTSRMSNorm<br/>q_norm"]
    K --> KNorm["Qwen3TTSRMSNorm<br/>k_norm"]
    
    QNorm --> QRope["Apply RoPE"]
    KNorm --> KRope["Apply RoPE"]
    
    QRope --> Attn["Attention Computation"]
    KRope --> Attn
    V --> Attn
    
    Attn --> Out["Output"]
```

**Query-Key Normalization**: RMS normalization applied before RoPE.

Normalization is applied per-head (on `head_dim`) rather than across all heads.

**Sources**: [qwen_tts/core/models/modeling_qwen3_tts.py:752-757](), [qwen_tts/core/models/modeling_qwen3_tts.py:910-913](), [qwen_tts/core/models/modeling_qwen3_tts.py:773-774]()

### Sliding Window Attention

Certain layers use sliding window attention for efficiency:

- **Configuration**: Set via `sliding_window` parameter in config.
- **Layer Selection**: Determined by `layer_types` array (e.g., `["full_attention", "sliding_attention"]`).
- **Implementation**: `create_sliding_window_causal_mask()` creates appropriate attention masks.

**Sources**: [qwen_tts/core/models/modeling_qwen3_tts.py:914](), [qwen_tts/core/models/modeling_qwen3_tts.py:1029](), [qwen_tts/core/models/modeling_qwen3_tts.py:1109-1110]()

---

# Page: Streaming Generation

# Streaming Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [finetuning/prepare_data.py](finetuning/prepare_data.py)
- [qwen_tts/core/models/modeling_qwen3_tts.py](qwen_tts/core/models/modeling_qwen3_tts.py)

</details>



## Purpose and Scope

This document explains the Dual-Track hybrid streaming generation architecture in Qwen3-TTS, which enables ultra-low-latency audio synthesis suitable for real-time interactive applications. This page covers the architectural design, latency characteristics, and how streaming integrates with the model components.

For information about using the Python API to generate audio, see [Python API Reference](). For details on the multi-codebook language model that enables streaming, see [Model Components](). For tokenizer decoding behavior, see [Tokenizer API]().

---

## Overview of Dual-Track Architecture

Qwen3-TTS employs a **Dual-Track hybrid streaming generation** architecture that enables the core model (`Qwen3TTSForConditionalGeneration`) to support both streaming and non-streaming generation modes using the same weights and architecture [README.md:54](). This design achieves end-to-end synthesis latency as low as **97 milliseconds**, enabling the system to output the first audio packet immediately after processing a single character of input text [README.md:54]().

### Key Capabilities

| Feature | Description |
|---------|-------------|
| **Unified Model Architecture** | `Qwen3TTSForConditionalGeneration` supports both streaming and non-streaming [README.md:54]() |
| **Ultra-Low Latency** | 97ms end-to-end synthesis latency in streaming mode [README.md:54]() |
| **Immediate Response** | First audio packet output after single character input [README.md:54]() |
| **Full Feature Parity** | All model variants (Base, CustomVoice, VoiceDesign) support streaming [README.md:73-79]() |
| **No Quality Trade-off** | Streaming mode maintains the same audio quality as non-streaming [README.md:52-54]() |

### Model Support Matrix

All 12Hz model variants support streaming generation at the architectural level:

| Model Variant | Streaming Support | Frame Rate | Core Implementation |
|---------------|-------------------|------------|---------------------|
| `Qwen3-TTS-12Hz-1.7B-Base` | ✅ | 12.5 Hz | `Qwen3TTSForConditionalGeneration` |
| `Qwen3-TTS-12Hz-0.6B-Base` | ✅ | 12.5 Hz | `Qwen3TTSForConditionalGeneration` |
| `Qwen3-TTS-12Hz-1.7B-CustomVoice` | ✅ | 12.5 Hz | `Qwen3TTSForConditionalGeneration` |
| `Qwen3-TTS-12Hz-0.6B-CustomVoice` | ✅ | 12.5 Hz | `Qwen3TTSForConditionalGeneration` |
| `Qwen3-TTS-12Hz-1.7B-VoiceDesign` | ✅ | 12.5 Hz | `Qwen3TTSForConditionalGeneration` |

**Sources:** [README.md:73-79](), [README.md:54]()

---

## Architectural Foundation

The streaming capability is built upon two key architectural components that work together to enable incremental audio generation:

### Multi-Codebook Language Model Architecture

**Dual-Track Streaming Architecture in Code**

```mermaid
graph TB
    Input["Text Input<br/>(character stream)"]
    
    subgraph "Qwen3TTSForConditionalGeneration"
        Embed["text_embedding<br/>speech_embedding<br/>codec_embedding"]
        
        subgraph "Qwen3TTSTalkerModel"
            TalkerLayers["Qwen3TTSTalkerDecoderLayer<br/>(multiple layers)"]
            TalkerNorm["norm: Qwen3TTSRMSNorm"]
        end
        
        TalkerHead["talker_lm_head<br/>(first codebook)"]
        
        subgraph "Qwen3TTSTalkerCodePredictorModelForConditionalGeneration"
            PredModel["model: Qwen3TTSTalkerCodePredictorModel"]
            PredHeads["lm_head[0-14]<br/>(codebooks 2-16)"]
        end
    end
    
    subgraph "Dual Tracks"
        Track1["Semantic Codes<br/>Codebooks 1-8"]
        Track2["Acoustic Codes<br/>Codebooks 9-16"]
    end
    
    Tokenizer["Qwen3TTSTokenizer.decode"]
    AudioChunk["Audio Chunk<br/>(80ms @ 12.5Hz)"]
    
    Input --> Embed
    Embed --> TalkerLayers
    TalkerLayers --> TalkerNorm
    TalkerNorm --> TalkerHead
    TalkerHead --> Track1
    TalkerNorm --> PredModel
    PredModel --> PredHeads
    PredHeads --> Track1 & Track2
    Track1 --> Tokenizer
    Track2 --> Tokenizer
    Tokenizer --> AudioChunk
```

The architecture divides the 16 codebooks into two functional tracks [README.md:52-54]():

1. **Semantic Track (Codebooks 1-8)**: Generated by `talker_lm_head` and initial `code_predictor.lm_head` layers; captures linguistic content, prosody, and high-level acoustic features [qwen_tts/core/models/modeling_qwen3_tts.py:1515-1554]().
2. **Acoustic Track (Codebooks 9-16)**: Generated by remaining `code_predictor.lm_head` layers; captures fine-grained acoustic details and environmental characteristics [qwen_tts/core/models/modeling_qwen3_tts.py:1156-1320]().

The `Qwen3TTSTalkerModel` generates the first codebook autoregressively [qwen_tts/core/models/modeling_qwen3_tts.py:1486-1524](), while the `Qwen3TTSTalkerCodePredictorModelForConditionalGeneration` predicts the remaining 15 codebooks in parallel [qwen_tts/core/models/modeling_qwen3_tts.py:1156-1160](). At 12.5 Hz frame rate, each generated token corresponds to approximately 80ms of audio [README.md:52]().

**Sources:** [README.md:52-54](), [qwen_tts/core/models/modeling_qwen3_tts.py:1427-1554](), [qwen_tts/core/models/modeling_qwen3_tts.py:1156-1320]()

---

## Streaming Generation Flow

### Token-by-Token Processing

**Token-Level Streaming Sequence**

```mermaid
sequenceDiagram
    participant User
    participant API as "Qwen3TTSModel"
    participant Model as "Qwen3TTSForConditionalGeneration"
    participant Talker as "Qwen3TTSTalkerModel"
    participant Predictor as "code_predictor:<br/>Qwen3TTSTalkerCodePredictor..."
    participant Tokenizer as "Qwen3TTSTokenizer"
    participant AudioOut as "Audio Stream"
    
    User->>API: generate_* method
    API->>Model: forward() with text embeddings
    
    loop For each text token (autoregressive)
        Model->>Talker: forward() - generate first codebook
        Talker->>Talker: Qwen3TTSTalkerDecoderLayer<br/>(with KV cache)
        Talker->>Model: hidden_states
        Model->>Model: talker_lm_head(hidden_states)
        Model->>Model: First codebook token
        
        Model->>Predictor: forward() with first codebook
        Predictor->>Predictor: Generate codebooks 2-16<br/>(parallel prediction)
        Predictor->>Model: 15 additional codebook tokens
        
        Model->>Tokenizer: decode([cb1, cb2, ..., cb16])
        Tokenizer->>AudioOut: Audio chunk (~80ms @ 12.5Hz)
        AudioOut->>User: Stream audio packet
    end
```

At 12.5 Hz frame rate, each generated token corresponds to approximately 80ms of audio (1000ms / 12.5 frames ≈ 80ms per frame) [README.md:54](). The `Qwen3TTSTalkerModel` uses a KV cache (`DynamicCache`) to maintain attention states across autoregressive steps, enabling efficient incremental generation without recomputing past tokens [qwen_tts/core/models/modeling_qwen3_tts.py:1082-1093]().

**Sources:** [README.md:54](), [qwen_tts/core/models/modeling_qwen3_tts.py:1486-1524](), [qwen_tts/core/models/modeling_qwen3_tts.py:1082-1093]()

---

## Latency Analysis

### End-to-End Latency Breakdown

The 97ms total latency comprises several processing stages [README.md:54]():

**Latency Component Breakdown (Approximate)**

```mermaid
graph LR
    T1["Text<br/>Processing<br/>~10ms"]
    T2["Model<br/>Inference<br/>~40ms"]
    T3["Code<br/>Prediction<br/>~20ms"]
    T4["Audio<br/>Decoding<br/>~15ms"]
    T5["Buffer<br/>Output<br/>~12ms"]
    
    T1 --> T2 --> T3 --> T4 --> T5
    
    style T1 fill:#fff
    style T2 fill:#fff
    style T3 fill:#fff
    style T4 fill:#fff
    style T5 fill:#fff
```

| Stage | Component | Latency | Description |
|-------|-----------|---------|-------------|
| 1 | Text Tokenization | ~10ms | `Qwen3TTSProcessor` converts text to embeddings |
| 2 | LM Forward Pass | ~40ms | `Talker` module processes embeddings |
| 3 | Code Generation | ~20ms | `Code Predictor` generates multi-codebook tokens |
| 4 | Audio Decoding | ~15ms | `Qwen3TTSTokenizer.decode()` produces waveform |
| 5 | Output Buffering | ~12ms | System I/O and audio streaming overhead |
| **Total** | **End-to-End** | **~97ms** | First audio packet output latency |

### Latency Characteristics

- **First Token Latency**: 97ms from first character input to first audio output [README.md:54]().
- **Sustained Throughput**: ~80ms audio per inference step (at 12Hz) [README.md:52]().
- **Chunk Size**: Each streaming chunk contains approximately 80ms of audio [README.md:54]().
- **Real-Time Factor**: Can synthesize faster than real-time on modern GPUs [README.md:54]().

**Sources:** [README.md:54]()

---

## Integration with Model Components

### Talker Module Streaming Behavior

The `Qwen3TTSTalkerModel` implements autoregressive generation with caching that naturally supports streaming [qwen_tts/core/models/modeling_qwen3_tts.py:1486-1487]():

**Talker Module Architecture for Streaming**

```mermaid
graph TB
    subgraph "Qwen3TTSForConditionalGeneration"
        Config["Qwen3TTSConfig<br/>num_codebooks=16<br/>tokenizer_frame_rate=12.5"]
        
        subgraph "Qwen3TTSTalkerModel"
            TextEmbed["text_embedding:<br/>nn.Embedding"]
            CodecEmbed["codec_embedding:<br/>nn.Embedding"]
            
            Layers["layers:<br/>nn.ModuleList[<br/>Qwen3TTSTalkerDecoderLayer]"]
            
            Norm["norm:<br/>Qwen3TTSRMSNorm"]
            
            RoPE["rotary_emb:<br/>Qwen3TTSTalkerRotaryEmbedding"]
        end
        
        TalkerHead["talker_lm_head:<br/>nn.Linear (codebook 1)"]
        
        subgraph "code_predictor"
            PredModel["model.codec_embedding:<br/>nn.ModuleList (15 embeddings)"]
            PredLayers["model.layers:<br/>Qwen3TTSDecoderLayer"]
            PredHeads["lm_head:<br/>nn.ModuleList (15 heads)"]
        end
        
        KVCache["DynamicCache<br/>(past_key_values)"]
    end
    
    TextTokens["Text Tokens"] --> TextEmbed
    TextEmbed --> Layers
    Layers <--> KVCache
    Layers --> Norm
    Norm --> TalkerHead
    TalkerHead --> CB1["Codebook 1"]
    
    CB1 --> CodecEmbed
    CodecEmbed --> PredLayers
    PredLayers --> PredHeads
    PredHeads --> CBs["Codebooks 2-16"]
    
    RoPE -.-> Layers
    Config -.-> Layers
```

Key aspects enabling streaming:

1. **Autoregressive Generation**: `Qwen3TTSTalkerModel.forward()` generates the first codebook token-by-token [qwen_tts/core/models/modeling_qwen3_tts.py:1486-1524]().
2. **KV Cache**: `DynamicCache` stores previous attention states across `Qwen3TTSTalkerDecoderLayer` layers [qwen_tts/core/models/modeling_qwen3_tts.py:1082-1083]().
3. **Parallel Code Prediction**: After the first codebook is generated, the `code_predictor` predicts the remaining 15 codebooks in a single forward pass [qwen_tts/core/models/modeling_qwen3_tts.py:1156-1160]().
4. **12.5 Hz Frame Rate**: Lower frame rate reduces computational load per time unit compared to 25 Hz variants [README.md:52]().

**Sources:** [qwen_tts/core/models/modeling_qwen3_tts.py:1427-1445](), [qwen_tts/core/models/modeling_qwen3_tts.py:1486-1487](), [qwen_tts/core/models/modeling_qwen3_tts.py:1082-1083]()

---

## Tokenizer Streaming Decoding

### Progressive Audio Reconstruction

The `Qwen3TTSTokenizer` decoder handles audio code sequences [finetuning/prepare_data.py:49-52]():

**Tokenizer Decode Flow**

```mermaid
graph LR
    subgraph "Input: Audio Codes"
        C1["audio_codes[0]<br/>shape: (16, seq_len)"]
        C2["audio_codes[1]<br/>shape: (16, seq_len)"]
        C3["audio_codes[2]<br/>shape: (16, seq_len)"]
    end
    
    subgraph "Qwen3TTSTokenizer"
        Encode["AudioEncoderOutput<br/>(from encode method)"]
        
        subgraph "Decoder Pipeline"
            Model["model: MimiModelWrapper<br/>(encoder/decoder)"]
            Decoder["model.decoder:<br/>SplitResidualVQ + Transformer"]
            Upsample["Upsample blocks"]
        end
    end
    
    subgraph "Output: Audio Waveforms"
        A1["wavs[0]<br/>shape: (samples,)"]
        A2["wavs[1]<br/>shape: (samples,)"]
        A3["wavs[2]<br/>shape: (samples,)"]
    end
    
    C1 --> Model
    C2 --> Model
    C3 --> Model
    Model --> Decoder
    Decoder --> Upsample
    Upsample --> A1
    Upsample --> A2
    Upsample --> A3
```

The `Qwen3TTSTokenizer.decode()` method processes audio codes by applying `SplitResidualVQ` dequantization and transformer processing followed by progressive upsampling to reconstruct the waveform at a 24kHz sample rate [README.md:52]().

**Sources:** [finetuning/prepare_data.py:49-52](), [README.md:52]()

---

## Streaming vs. Non-Streaming Modes

### Mode Comparison

| Aspect | Streaming Mode | Non-Streaming Mode |
|--------|----------------|-------------------|
| **Latency** | 97ms first packet [README.md:54]() | Full utterance generation time |
| **Output Pattern** | Incremental chunks (~80ms each) [README.md:54]() | Complete audio at end |
| **Memory Usage** | Lower (processes incrementally) | Higher (full sequence in memory) |
| **Quality** | Identical [README.md:54]() | Identical |
| **Use Cases** | Interactive conversations, real-time dubbing | Batch synthesis, offline processing |

### Architectural Advantages

1. **No Separate Streaming Model**: Unlike systems requiring distinct streaming/non-streaming models, Qwen3-TTS uses the same weights for both modes [README.md:54]().
2. **Avoided Information Bottleneck**: The multi-codebook approach preserves full acoustic information in discrete codes [README.md:52]().
3. **No Cascading Errors**: End-to-end generation avoids error accumulation from multi-stage pipelines [README.md:53]().
4. **Efficient Inference**: Lower frame rate (12Hz) reduces computational cost while maintaining quality [README.md:52]().

**Sources:** [README.md:52-54]()

---

## System Architecture Integration

### Complete Streaming Pipeline

**End-to-End Streaming Architecture**

```mermaid
graph TB
    subgraph "Input Processing"
        UserText["User Text Input"]
        API["Qwen3TTSModel<br/>(high-level API)"]
    end
    
    subgraph "Qwen3TTSForConditionalGeneration"
        TextProc["processor.tokenizer<br/>(Qwen2Tokenizer)"]
        
        subgraph "Speaker Conditioning"
            SpeakerEnc["speaker_encoder:<br/>Qwen3TTSSpeakerEncoder<br/>(ECAPA-TDNN)"]
            SpeakerEmbed["speaker embeddings"]
        end
        
        subgraph "Talker (First Codebook)"
            TalkerModel["talker:<br/>Qwen3TTSTalkerModel"]
            TalkerCache["past_key_values:<br/>DynamicCache"]
            TalkerHead["talker_lm_head"]
        end
        
        subgraph "Code Predictor (Codebooks 2-16)"
            CodePred["code_predictor:<br/>Qwen3TTSTalkerCodePredictor..."]
            PredCache["past_key_values:<br/>DynamicCache"]
        end
    end
    
    subgraph "Qwen3TTSTokenizer"
        Decode["tokenizer.decode()<br/>(MimiModelWrapper)"]
    end
    
    subgraph "Output"
        AudioCodes["audio_codes<br/>(16, seq_len)"]
        AudioWavs["wavs, sample_rate<br/>(PCM waveforms @ 24kHz)"]
    end
    
    UserText --> API
    API --> TextProc
    API -.-> SpeakerEnc
    SpeakerEnc -.-> SpeakerEmbed
    
    TextProc --> TalkerModel
    SpeakerEmbed -.-> TalkerModel
    TalkerModel <--> TalkerCache
    TalkerModel --> TalkerHead
    TalkerHead --> CodePred
    CodePred <--> PredCache
    CodePred --> AudioCodes
    
    AudioCodes --> Decode
    Decode --> AudioWavs
```

1. **Input Processing**: High-level API methods tokenize text via the internal processor.
2. **Speaker Conditioning**: `Qwen3TTSSpeakerEncoder` extracts embeddings for voice cloning [qwen_tts/core/models/modeling_qwen3_tts.py:1911-1990]().
3. **Talker Generation**: `Qwen3TTSTalkerModel` generates the first codebook with `DynamicCache` [qwen_tts/core/models/modeling_qwen3_tts.py:1486-1487]().
4. **Code Prediction**: `code_predictor` generates remaining 15 codebooks [qwen_tts/core/models/modeling_qwen3_tts.py:1156-1160]().
5. **Audio Decoding**: `Qwen3TTSTokenizer.decode()` converts codes to PCM waveforms [finetuning/prepare_data.py:49-52]().

**Sources:** [qwen_tts/core/models/modeling_qwen3_tts.py:1911-1990](), [qwen_tts/core/models/modeling_qwen3_tts.py:1486-1487](), [qwen_tts/core/models/modeling_qwen3_tts.py:1082-1083](), [finetuning/prepare_data.py:49-52]()

---

# Page: Multi-Language Support

# Multi-Language Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [finetuning/prepare_data.py](finetuning/prepare_data.py)
- [qwen_tts/inference/qwen3_tts_model.py](qwen_tts/inference/qwen3_tts_model.py)

</details>



## Purpose and Scope

This page documents Qwen3-TTS's multi-language capabilities, including the 10 supported languages, language code specifications, dialect support, and cross-lingual synthesis features. It explains how language parameters are specified across different API methods and validated by the system.

For information about using specific model variants with different languages, see [Model Variants](). For generation parameter details, see [Generation Parameters Reference]().

---

## Supported Languages Overview

Qwen3-TTS supports 10 major languages across all model variants (Base, CustomVoice, and VoiceDesign). The system handles language specification through string codes that are validated at runtime and passed through the generation pipeline [qwen_tts/inference/qwen3_tts_model.py:123-163]().

**Supported Languages:**

| Language Code | Language Name | ISO 639-1 | Dialect Support |
|---------------|---------------|-----------|-----------------|
| `Chinese` | Chinese (Mandarin) | zh | Yes (Beijing, Sichuan) |
| `English` | English | en | No |
| `Japanese` | Japanese | ja | No |
| `Korean` | Korean | ko | No |
| `German` | German | de | No |
| `French` | French | fr | No |
| `Russian` | Russian | ru | No |
| `Portuguese` | Portuguese | pt | No |
| `Spanish` | Spanish | es | No |
| `Italian` | Italian | it | No |
| `Auto` | Automatic Detection | - | - |

**Sources:** [README.md:50](), [README.md:75-79]()

---

## Language Code Architecture

The following diagram shows how language codes flow through the API layers from user input to model generation:

### Language Data Flow Diagram
```mermaid
graph TD
    User["User API Call"]
    
    subgraph "Qwen3TTSModel_Layer"
        GenCV["Qwen3TTSModel.generate_custom_voice()"]
        GenVD["Qwen3TTSModel.generate_voice_design()"]
        GenVC["Qwen3TTSModel.generate_voice_clone()"]
        
        EnsureList["_ensure_list()<br/>Normalize to List"]
        ValidateLang["_validate_languages()<br/>Check Against Supported"]
        GetSupported["_supported_languages_set()<br/>Query Model"]
    end
    
    subgraph "Model_Layer"
        ModelGen["Qwen3TTSForConditionalGeneration.generate()"]
        GetLangMethod["get_supported_languages()"]
    end
    
    subgraph "Validation_Data"
        SupportedSet["Supported Languages Set<br/>{chinese, english, japanese,...}"]
    end
    
    User -->|"language='Chinese'"| GenCV
    User -->|"language='English'"| GenVD
    User -->|"language=['Chinese', 'English']"| GenVC
    
    GenCV --> EnsureList
    GenVD --> EnsureList
    GenVC --> EnsureList
    
    EnsureList --> ValidateLang
    ValidateLang --> GetSupported
    GetSupported --> GetLangMethod
    GetLangMethod --> SupportedSet
    
    ValidateLang -->|"Validated"| ModelGen
```

**Sources:** [qwen_tts/inference/qwen3_tts_model.py:123-163](), [qwen_tts/inference/qwen3_tts_model.py:557-563]()

---

## Language Specification in API Methods

All generation methods in `Qwen3TTSModel` accept a `language` parameter that can be specified as a single string or a list of strings for batch processing [qwen_tts/inference/qwen3_tts_model.py:556-563]().

### Single Sample Generation

```python
# CustomVoice
wavs, sr = model.generate_custom_voice(
    text="Hello world",
    language="English",  # Single language string
    speaker="Ryan"
)

# VoiceDesign
wavs, sr = model.generate_voice_design(
    text="Bonjour le monde",
    language="French",  # Single language string
    instruct="Warm, friendly voice"
)
```

### Batch Generation and Broadcasting

When a single language is provided with multiple text samples, the language is automatically broadcasted to match the batch size [qwen_tts/inference/qwen3_tts_model.py:694-704]().

```python
# Multiple samples with different languages
wavs, sr = model.generate_custom_voice(
    text=["你好世界", "Hello world"],
    language=["Chinese", "English"],  # List matches text length
    speaker=["Vivian", "Ryan"]
)

# Single language broadcasted to all samples
wavs, sr = model.generate_custom_voice(
    text=["First sentence", "Second sentence"],
    language="English",  # Broadcasted to both samples
    speaker="Ryan"
)
```

**Sources:** [qwen_tts/inference/qwen3_tts_model.py:556-563](), [qwen_tts/inference/qwen3_tts_model.py:694-704](), [qwen_tts/inference/qwen3_tts_model.py:796-813]()

---

## Language Validation Mechanism

The system validates language inputs through a multi-stage process before passing them to the `Qwen3TTSForConditionalGeneration.generate()` method [qwen_tts/inference/qwen3_tts_model.py:141-163]().

### Validation Logic Flow
```mermaid
graph TB
    Input["language parameter<br/>(str or List[str])"]
    
    subgraph "Normalization_Process"
        EnsureList["_ensure_list()"]
        Broadcast["Broadcast to match batch size"]
    end
    
    subgraph "Validation_Logic"
        GetSupported["_supported_languages_set()"]
        CheckModel["Qwen3TTSForConditionalGeneration.get_supported_languages()"]
        Lowercase["Convert to lowercase"]
        CheckEach["Check each language against supported set"]
    end
    
    subgraph "Execution_Result"
        Valid["Pass to generate()"]
        Invalid["Raise ValueError"]
    end
    
    Input --> EnsureList
    EnsureList --> Broadcast
    Broadcast --> GetSupported
    GetSupported --> CheckModel
    CheckModel --> Lowercase
    Lowercase --> CheckEach
    
    CheckEach -->|"All valid"| Valid
    CheckEach -->|"Any invalid"| Invalid
```

### Implementation Details

The `_validate_languages()` method performs case-insensitive validation by querying the underlying model [qwen_tts/inference/qwen3_tts_model.py:141-163](). If the model implements `get_supported_languages()`, the wrapper ensures all requested languages are present in the returned set [qwen_tts/inference/qwen3_tts_model.py:123-130]().

**Sources:** [qwen_tts/inference/qwen3_tts_model.py:141-163](), [qwen_tts/inference/qwen3_tts_model.py:123-130]()

---

## Automatic Language Detection

When `language` is set to `"Auto"` or omitted, the model attempts automatic language detection based on text content. This is particularly useful for multi-language datasets where manual tagging is impractical [README.md:50]().

### Auto Mode Recommendations
- **Reliability:** High for languages with distinct scripts (Chinese, Japanese, Korean, Russian).
- **Ambiguity:** Lower for Latin-script languages (English, French, Spanish, etc.).
- **Best Practice:** Explicitly specify the language for maximum quality and to avoid Latin-script ambiguity.

**Sources:** [README.md:50](), [README.md:167]()

---

## Dialect Support

Qwen3-TTS provides specialized dialect support for Chinese through dedicated speaker profiles in the CustomVoice model [README.md:50]().

| Dialect | Speaker ID | Native Language Code |
|---------|------------|----------------------|
| Beijing Dialect | `Dylan` | `Chinese` |
| Sichuan Dialect | `Eric` | `Chinese` |

While the language code remains `"Chinese"`, the speaker embedding captures dialect-specific prosody and phonetic patterns.

**Sources:** [README.md:76-78](), [README.md:187-199]()

---

## Cross-Lingual Voice Synthesis

Qwen3-TTS supports cross-lingual synthesis, allowing any speaker to speak any of the 10 supported languages. The `Talker Model` and `Code Predictor` architecture within `Qwen3TTSForConditionalGeneration` handles the combination of text phonemes, language prosody, and speaker timbre [README.md:53-55]().

### Cross-Lingual API Usage
```python
# Chinese speaker (Vivian) speaking English
wavs, sr = model.generate_custom_voice(
    text="Hello, how are you today?",
    language="English",
    speaker="Vivian"
)
```

### Performance Benchmarks
The system maintains high quality across language pairs [README.md:771-869]():
- **English → Chinese:** 4.77 WER
- **Chinese → English:** 2.77 WER

**Sources:** [README.md:53-55](), [README.md:771-869]()

---

## Language Parameter in Fine-Tuning

During fine-tuning using `finetuning/prepare_data.py`, the training process is largely language-agnostic at the acoustic level. The `Qwen3TTSTokenizer` encodes audio into codes regardless of the spoken language [finetuning/prepare_data.py:43-54]().

**Data Preparation Flow:**
1. Audio is processed by `Qwen3TTSTokenizer.encode()` [finetuning/prepare_data.py:49]().
2. Resulting `audio_codes` are stored in the JSONL [finetuning/prepare_data.py:51]().
3. Language is specified only at inference time, allowing the fine-tuned speaker to be used across all 10 supported languages.

**Sources:** [finetuning/prepare_data.py:20-71](), [finetuning/prepare_data.py:43-54]()

---

## Querying Supported Languages

Users can query supported languages directly from the model wrapper:

```python
# Returns a list of supported language strings
langs = model.get_supported_languages()
```

This calls the internal `_supported_languages_set()` which retrieves constraints from the model configuration [qwen_tts/inference/qwen3_tts_model.py:123-130]().

**Sources:** [qwen_tts/inference/qwen3_tts_model.py:123-130](), [qwen_tts/inference/qwen3_tts_model.py:861-877]()

---

# Page: Generation Parameters Reference

# Generation Parameters Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/test_model_12hz_base.py](examples/test_model_12hz_base.py)
- [qwen_tts/core/models/modeling_qwen3_tts.py](qwen_tts/core/models/modeling_qwen3_tts.py)
- [qwen_tts/inference/qwen3_tts_model.py](qwen_tts/inference/qwen3_tts_model.py)

</details>



This page provides a comprehensive technical reference for the generation parameters used in Qwen3-TTS. These parameters control the autoregressive decoding process of the primary "Talker" model and the non-autoregressive refinement of the "Sub-talker" (Code Predictor).

## Overview of Generation Logic

Qwen3-TTS employs a dual-stage generation process. The first stage uses a Transformer-based language model (the Talker) to generate the first layer of audio codes (Codebook 0) and text tokens. The second stage uses a dedicated Code Predictor (the Sub-talker) to predict the remaining 15 layers of audio codes (Codebooks 1-15) based on the first layer.

```mermaid
graph TD
    subgraph "Stage 1: Talker Generation (Autoregressive)"
        Input["Input Prompt (Text/Audio)"]
        Talker["Qwen3TTSTalker"]
        Sample1["Sampling (top_k, top_p, temp, rep_penalty)"]
        Code0["Codebook 0 Tokens"]
        
        Input --> Talker
        Talker --> Sample1
        Sample1 --> Code0
    end

    subgraph "Stage 2: Sub-talker Generation (Non-Autoregressive)"
        Code0 --> SubTalker["Qwen3TTSTalkerCodePredictor"]
        SubTalker --> Sample2["Sub-talker Sampling (sub_top_k, sub_top_p, sub_temp)"]
        Codes1_15["Codebooks 1-15"]
        Sample2 --> Codes1_15
    end

    Codes1_15 --> Decoder["Audio Decoder/Vocoder"]
    Code0 --> Decoder
```

**Sources:** [qwen_tts/core/models/modeling_qwen3_tts.py:1186-1250](), [qwen_tts/core/models/modeling_qwen3_tts.py:1330-1365]()

## Primary Talker Parameters

These parameters control the `generate()` method of the `Qwen3TTSForConditionalGeneration` class, which inherits from Hugging Face's `GenerationMixin`.

### Length and Stopping Criteria

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `max_new_tokens` | `int` | `2048` | The maximum number of tokens to generate, including both text and audio codes. [examples/test_model_12hz_base.py:79]() |
| `min_new_tokens` | `int` | `0` | The minimum number of tokens to generate. |
| `eos_token_id` | `int` | `151673` | The token ID that signals the end of the sequence. [qwen_tts/core/models/modeling_qwen3_tts.py:1120-1125]() |

### Sampling and Diversity

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `do_sample` | `bool` | `True` | Whether to use sampling; if `False`, greedy decoding is used. [examples/test_model_12hz_base.py:80]() |
| `temperature` | `float` | `0.9` | Modulates the next token probabilities. Lower values make the output more deterministic. [examples/test_model_12hz_base.py:83]() |
| `top_k` | `int` | `50` | The number of highest probability vocabulary tokens to keep for filtering. [examples/test_model_12hz_base.py:81]() |
| `top_p` | `float` | `1.0` | If set to < 1.0, only the smallest set of most probable tokens with cumulative probability >= `top_p` are kept. [examples/test_model_12hz_base.py:82]() |

### Penalty Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `repetition_penalty` | `float` | `1.05` | The parameter for repetition penalty. 1.0 means no penalty. Higher values discourage repetition. [examples/test_model_12hz_base.py:84]() |

**Sources:** [qwen_tts/core/models/modeling_qwen3_tts.py:1115-1150](), [examples/test_model_12hz_base.py:78-89]()

## Sub-talker (Code Predictor) Parameters

The Sub-talker generates the residual codebook layers. It uses a separate set of sampling parameters prefixed with `subtalker_` to allow fine-grained control over the acoustic detail and "crispness" of the voice.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `subtalker_dosample` | `bool` | `True` | Whether to use sampling for the residual codebooks. [examples/test_model_12hz_base.py:85]() |
| `subtalker_top_k` | `int` | `50` | Top-k filtering for the Sub-talker. [examples/test_model_12hz_base.py:86]() |
| `subtalker_top_p` | `float` | `1.0` | Top-p (nucleus) filtering for the Sub-talker. [examples/test_model_12hz_base.py:87]() |
| `subtalker_temperature` | `float` | `0.9` | Temperature for the Sub-talker. Higher values can increase acoustic variety but may introduce artifacts. [examples/test_model_12hz_base.py:88]() |

**Sources:** [qwen_tts/core/models/modeling_qwen3_tts.py:1335-1350](), [examples/test_model_12hz_base.py:85-88]()

## Implementation Details

### The `generate` Method

The `Qwen3TTSForConditionalGeneration.generate` method is the entry point for all inference. It coordinates the Talker and Sub-talker.

```mermaid
sequenceDiagram
    participant User
    participant Wrapper as Qwen3TTSModel
    participant Model as Qwen3TTSForConditionalGeneration
    participant Talker as Talker (Transformer)
    participant SubTalker as Sub-talker (CodePredictor)

    User->>Wrapper: generate_voice_clone(text, ...)
    Wrapper->>Model: generate(input_ids, voice_clone_prompt, **gen_kwargs)
    Model->>Talker: Autoregressive Decode (Codebook 0)
    Talker-->>Model: Generated Tokens
    Model->>SubTalker: Predict Codebooks 1-15 (Batch)
    SubTalker-->>Model: Refined Audio Codes
    Model-->>Wrapper: Final Tensor (Codes)
    Wrapper-->>User: Waveform (Audio)
```

**Sources:** [qwen_tts/core/models/modeling_qwen3_tts.py:1108-1180](), [qwen_tts/inference/qwen3_tts_model.py:280-320]()

### Parameter Data Flow

1.  **Input Handling**: `Qwen3TTSModel` receives user parameters (e.g., `temperature`, `subtalker_temperature`) and packages them into a `gen_kwargs` dictionary. [qwen_tts/inference/qwen3_tts_model.py:70-73]()
2.  **Talker Execution**: The `Model.generate` method extracts standard HF parameters (like `top_k`) for the first stage. [qwen_tts/core/models/modeling_qwen3_tts.py:1108-1115]()
3.  **Sub-talker Dispatch**: After the Talker finishes, the generated `output_ids` are passed to `predict_codes`. This function looks for the `subtalker_` keys in the arguments to configure the secondary sampling. [qwen_tts/core/models/modeling_qwen3_tts.py:1330-1345]()

### Voice Cloning Modes

When using the `Base` model for voice cloning, two boolean parameters significantly alter the prompt construction:

*   **`x_vector_only_mode`**: If `True`, the model uses only the global speaker embedding from the reference audio. This is faster but may capture less prosodic detail. [qwen_tts/inference/qwen3_tts_model.py:49]()
*   **`icl_mode`**: In-Context Learning mode. If `True`, the model uses the reference audio's tokens as a prefix to the generation, allowing for better mimicry of the reference's speaking style. [qwen_tts/inference/qwen3_tts_model.py:50]()

**Sources:** [qwen_tts/inference/qwen3_tts_model.py:41-52](), [examples/test_model_12hz_base.py:91-105]()

## Recommended Settings

For most use cases, the following defaults are recommended:

| Use Case | `temperature` | `repetition_penalty` | `subtalker_temperature` |
|----------|---------------|----------------------|-------------------------|
| **Standard TTS** | `0.9` | `1.05` | `0.9` |
| **High Stability** | `0.7` | `1.1` | `0.5` |
| **Expressive/Creative** | `1.0` | `1.0` | `1.0` |

**Sources:** [examples/test_model_12hz_base.py:78-89]()

---

# Page: Development and Contributing

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/.DS_Store](.github/.DS_Store)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [pyproject.toml](pyproject.toml)

</details>



This page provides an overview of the development workflow and contribution process for the Qwen3-TTS project. It covers the package structure, development environment setup, contribution guidelines, and automated workflows that support the project's maintenance and growth.

For detailed package organization and module structure, see [Package Structure](#9.1). For step-by-step development environment configuration, see [Development Setup](#9.2). For specific contribution procedures and guidelines, see [Contributing Guidelines](#9.3). For information about continuous integration and automated processes, see [CI/CD and Automation](#9.4).

## Project Overview

The Qwen3-TTS project is organized as a Python package distributed through PyPI and hosted on GitHub. The repository contains the core TTS models, tokenizers, training infrastructure, CLI tools, and documentation. The project follows standard Python packaging conventions and uses GitHub for version control, issue tracking, and automated workflows.

### Package Distribution

The project is packaged and distributed as `qwen-tts` through the Python Package Index (PyPI). The package configuration is defined in [pyproject.toml:1-46]() using the PEP 517/518 build system specification.

**Key Package Metadata:**

| Property | Value |
|----------|-------|
| Package Name | `qwen-tts` |
| Current Version | `0.1.1` |
| Python Requirement | `>=3.9` |
| License | Apache-2.0 |
| Build System | `setuptools>=68` |
| Repository | https://github.com/Qwen/Qwen3-TTS |

The package supports Python versions 3.9 through 3.13, as specified in [pyproject.toml:11-18]().

**Sources:** [pyproject.toml:1-46]()

### Core Dependencies

The package has several key dependencies that enable its functionality:

**Dependency Graph**
```mermaid
graph TB
    subgraph "Package: qwen-tts"
        QTT["qwen_tts<br/>package"]
    end
    
    subgraph "Model & Training Dependencies"
        TF["transformers==4.57.3"]
        ACC["accelerate==1.12.0"]
        EINOPS["einops"]
    end
    
    subgraph "Audio Processing Dependencies"
        LIB["librosa"]
        TORCH_AUD["torchaudio"]
        SF["soundfile"]
        SOX["sox"]
    end
    
    subgraph "Inference & UI Dependencies"
        ONNX["onnxruntime"]
        GRAD["gradio"]
    end
    
    QTT --> TF
    QTT --> ACC
    QTT --> EINOPS
    QTT --> LIB
    QTT --> TORCH_AUD
    QTT --> SF
    QTT --> SOX
    QTT --> ONNX
    QTT --> GRAD
```

**Dependency Categories:**

1. **Model & Training**: `transformers` (4.57.3) for model architecture, `accelerate` (1.12.0) for distributed training, `einops` for tensor operations.
2. **Audio Processing**: `librosa`, `torchaudio`, `soundfile`, `sox` for audio manipulation and I/O.
3. **Inference & UI**: `onnxruntime` for ONNX model execution, `gradio` for web interface.

The specific version pin on `transformers` (4.57.3) ensures compatibility with the model architecture defined in the codebase.

**Sources:** [pyproject.toml:22-32]()

## Package Entry Points

The package provides a command-line tool for running demonstrations and interactive sessions. This entry point is defined in the package configuration and registered during installation.

**CLI Entry Point Flow**
```mermaid
graph LR
    subgraph "Installation"
        PIP["pip install qwen-tts"]
    end
    
    subgraph "Entry Point Registration"
        SETUP["[project.scripts]<br/>pyproject.toml:38-39"]
        ENTRY["qwen-tts-demo"]
    end
    
    subgraph "Code Implementation"
        MODULE["qwen_tts.cli.demo"]
        MAIN["main() function"]
    end
    
    subgraph "Execution"
        CMD["$ qwen-tts-demo<br/>command line"]
    end
    
    PIP --> SETUP
    SETUP --> ENTRY
    ENTRY --> MODULE
    MODULE --> MAIN
    ENTRY --> CMD
```

**Command-Line Tool:**

- **Entry Point Name**: `qwen-tts-demo`
- **Module Path**: `qwen_tts.cli.demo`
- **Function**: `main()`
- **Configuration**: [pyproject.toml:38-39]()

When users install the `qwen-tts` package, the `qwen-tts-demo` command becomes available in their shell environment, allowing them to launch the Gradio web interface for interactive TTS generation. For details on the demo interface and its features, see [CLI and Web Demo](#7).

**Sources:** [pyproject.toml:38-39]()

## Development Areas

The Qwen3-TTS project supports contributions across multiple areas, each with distinct technical requirements and workflows:

**Code Entity Mapping**
```mermaid
graph TB
    subgraph "Core Development Areas"
        MODELS["Model Development<br/>modeling_qwen3_tts.py<br/>Qwen3TTSForConditionalGeneration"]
        TOKENIZERS["Tokenizer Development<br/>qwen3_tts_tokenizer.py<br/>Qwen3TTSTokenizer"]
        TRAINING["Training Infrastructure<br/>finetuning/sft_12hz.py<br/>finetuning/dataset.py"]
    end
    
    subgraph "User-Facing Components"
        API["Python API<br/>qwen3_tts_model.py<br/>Qwen3TTSModel"]
        CLI["CLI & Web UI<br/>qwen_tts.cli.demo:main<br/>Gradio interface"]
    end
    
    subgraph "Infrastructure & Tooling"
        BUILD["Package Configuration<br/>pyproject.toml"]
        DOCS["Documentation<br/>README.md<br/>Wiki pages"]
        ISSUES["Issue Management<br/>.github/ISSUE_TEMPLATE/"]
    end
    
    MODELS --> API
    TOKENIZERS --> API
    TRAINING --> API
    API --> CLI
    BUILD --> MODELS
    BUILD --> TOKENIZERS
    BUILD --> API
    BUILD --> CLI
```

**Contribution Categories:**

| Area | Focus | Key Files |
|------|-------|-----------|
| **Model Architecture** | TTS model components, speaker encoding | `modeling_qwen3_tts.py` |
| **Tokenizer Systems** | Audio encoding/decoding, codec development | `qwen3_tts_tokenizer.py` |
| **Training & Fine-tuning** | Data preparation, training scripts, loss functions | `finetuning/sft_12hz.py`, `finetuning/dataset.py`, `finetuning/prepare_data.py` |
| **Python API** | High-level interfaces for generation | `qwen3_tts_model.py`, `qwen3_tts_tokenizer.py` |
| **CLI & Web UI** | User interface, demo applications | `qwen_tts/cli/demo.py` |
| **Documentation** | Technical documentation, examples, guides | `README.md`, wiki pages |
| **Infrastructure** | Packaging, dependencies, automation | `pyproject.toml`, `.github/` |

**Sources:** [pyproject.toml:41-46]()

## Package Structure

The package follows a modular organization with clear separation between layers:

**Module Hierarchy**
```mermaid
graph TB
    subgraph "qwen_tts Package Root"
        INIT["__init__.py"]
        TYPED["py.typed<br/>Type hints marker"]
        NPZ["**/*.npz<br/>Embedded data files"]
    end
    
    subgraph "High-Level APIs"
        MODEL_API["qwen3_tts_model.py<br/>Qwen3TTSModel"]
        TOK_API["qwen3_tts_tokenizer.py<br/>Qwen3TTSTokenizer"]
    end
    
    subgraph "Core Model Components"
        MODELING["modeling_qwen3_tts.py<br/>Qwen3TTSForConditionalGeneration"]
        CONFIG["configuration_qwen3_tts.py<br/>Qwen3TTSConfig"]
    end
    
    subgraph "CLI Layer"
        DEMO["cli/demo.py<br/>main()"]
    end
    
    INIT --> MODEL_API
    INIT --> TOK_API
    MODEL_API --> MODELING
    MODELING --> CONFIG
```

The package structure is configured in [pyproject.toml:41-46]() using the `find` directive to automatically discover all `qwen_tts*` packages. Package data includes:

- **`py.typed`**: Marker file indicating the package supports type hints [pyproject.toml:46]().
- **`**/*.npz`**: NumPy compressed archives containing model artifacts or data files [pyproject.toml:46]().

For a detailed breakdown of the package organization, module responsibilities, and internal structure, see [Package Structure](#9.1).

**Sources:** [pyproject.toml:41-46]()

## Contributing Workflow

The standard contribution workflow follows GitHub's pull request model with specific requirements for different types of contributions:

```mermaid
sequenceDiagram
    participant C as Contributor
    participant GH as GitHub Repository
    participant IT as Issue Tracker
    participant CI as CI/CD Workflows
    participant M as Maintainers
    
    Note over C,M: Bug Reports & Feature Requests
    C->>IT: Open issue using template
    IT->>M: Issue notification
    M->>IT: Triage & label
    
    Note over C,M: Code Contributions
    C->>C: Fork repository
    C->>C: Create feature branch
    C->>C: Implement changes
    C->>C: Test locally
    C->>GH: Submit pull request
    GH->>CI: Trigger automated checks
    CI->>GH: Report status
    M->>GH: Review code
    M->>C: Request changes (if needed)
    C->>GH: Update pull request
    M->>GH: Approve & merge
```

### Issue Reporting

The project uses structured issue templates to ensure consistent and actionable bug reports. The bug report template is defined in [.github/ISSUE_TEMPLATE/bug_report.yml:1-74]().

**Issue Template Structure:**

1. **Description**: Problem statement and context [.github/ISSUE_TEMPLATE/bug_report.yml:35-41]().
2. **Reproduction**: Minimal reproducible code [.github/ISSUE_TEMPLATE/bug_report.yml:43-49]().
3. **Logs**: Error messages and stack traces [.github/ISSUE_TEMPLATE/bug_report.yml:51-59]().
4. **Environment Information**: System details, versions, GPU info [.github/ISSUE_TEMPLATE/bug_report.yml:61-67]().
5. **Known Issue Check**: Verification against existing documentation [.github/ISSUE_TEMPLATE/bug_report.yml:69-73]().

**Issue Guidelines:**

The template emphasizes several key requirements [.github/ISSUE_TEMPLATE/bug_report.yml:4-34]():

| Guideline | Requirement |
|-----------|-------------|
| **Language** | Use English for global accessibility |
| **Title Format** | Include model ID (e.g., `Qwen3-TTS-12Hz-1.7B-CustomVoice`) and framework |
| **Reproducibility** | Provide self-contained code snippets with environment details |
| **Scope** | One issue per report; open separate issues for multiple bugs |
| **Precision** | Include only necessary context and code |

The template also clarifies that the repository is for open-weight models; API services and closed-source variants should be directed to Alibaba Cloud support [.github/ISSUE_TEMPLATE/bug_report.yml:32-33]().

For detailed information on the contribution process and guidelines, see [Contributing Guidelines](#9.3).

**Sources:** [.github/ISSUE_TEMPLATE/bug_report.yml:1-74]()

## Build System

The package uses a modern Python build system based on PEP 517/518 standards:

**Build Pipeline**
```mermaid
graph LR
    subgraph "Build Configuration"
        BUILD_SYS["[build-system]<br/>pyproject.toml:1-3"]
        REQUIRES["requires:<br/>setuptools>=68<br/>wheel"]
        BACKEND["build-backend:<br/>setuptools.build_meta"]
    end
    
    subgraph "Package Configuration"
        PROJECT["[project]<br/>pyproject.toml:5-32"]
        METADATA["name, version,<br/>description, readme,<br/>license, authors"]
        DEPS["dependencies:<br/>transformers, accelerate,<br/>gradio, librosa, etc."]
    end
    
    subgraph "Build Process"
        SOURCE["Source Code<br/>qwen_tts/"]
        BUILD["python -m build"]
        WHEEL["qwen_tts-0.1.1-py3-none-any.whl"]
        INSTALL["pip install qwen-tts"]
    end
    
    BUILD_SYS --> REQUIRES
    BUILD_SYS --> BACKEND
    PROJECT --> METADATA
    PROJECT --> DEPS
    
    REQUIRES --> BUILD
    BACKEND --> BUILD
    SOURCE --> BUILD
    BUILD --> WHEEL
    WHEEL --> INSTALL
```

**Build System Components:**

- **Build Tool**: `setuptools>=68` with `wheel` [pyproject.toml:2]().
- **Build Backend**: `setuptools.build_meta` [pyproject.toml:3]().
- **Package Discovery**: Automatic package finding in current directory, including all `qwen_tts*` packages [pyproject.toml:42]().
- **Package Data**: Type hints marker (`py.typed`) and NumPy archives (`**/*.npz`) [pyproject.toml:46]().

For detailed development setup instructions, including environment configuration and testing procedures, see [Development Setup](#9.2).

**Sources:** [pyproject.toml:1-46]()

## Getting Involved

Contributors can get involved in several ways depending on their interests and expertise:

| Contribution Type | Starting Point | Documentation |
|-------------------|----------------|---------------|
| **Bug Reports** | Use issue template at `.github/ISSUE_TEMPLATE/bug_report.yml` | [Contributing Guidelines](#9.3) |
| **Feature Requests** | Open issue with detailed use case | [Contributing Guidelines](#9.3) |
| **Code Contributions** | Fork repository, create branch, submit PR | [Development Setup](#9.2) |
| **Documentation** | Edit wiki pages or README.md | [Development Setup](#9.2) |
| **Model Fine-tuning** | Follow data preparation and training guides | [Fine-tuning Guide](#6) |

**Next Steps:**

1. Review [Package Structure](#9.1) to understand the codebase organization.
2. Follow [Development Setup](#9.2) to configure your local environment.
3. Read [Contributing Guidelines](#9.3) for submission requirements.
4. Check [CI/CD and Automation](#9.4) to understand automated workflows.

**Sources:** [pyproject.toml:1-46](), [.github/ISSUE_TEMPLATE/bug_report.yml:1-74]()

---

# Page: Package Structure

# Package Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [qwen_tts/__init__.py](qwen_tts/__init__.py)
- [qwen_tts/__main__.py](qwen_tts/__main__.py)
- [qwen_tts/core/__init__.py](qwen_tts/core/__init__.py)

</details>



This document provides an overview of the `qwen_tts` codebase organization and package architecture. It is intended for developers who want to understand how the codebase is structured, where to find specific components, and how the modules relate to each other.

## Package Organization

The Qwen3-TTS repository is organized into several major directories. The distribution package (the part installed via `pip`) includes only the `qwen_tts/` directory plus essential metadata files.

| Directory | Purpose | Included in Distribution |
|-----------|---------|-------------------------|
| `qwen_tts/` | Main Python package containing all core functionality | Yes |
| `finetuning/` | Fine-tuning scripts and dataset utilities | No |
| `examples/` | Example scripts and test files | No |

The package metadata and build system are defined in `pyproject.toml`, which specifies dependencies such as `transformers`, `torch`, and `gradio` [pyproject.toml:22-32]().

**Sources:** [pyproject.toml:5-46]()

## Repository Structure

The following diagram maps the physical file structure to the logical components of the system.

```mermaid
graph TB
    subgraph "Repository Root"
        PyProject["pyproject.toml<br/>Package metadata"]
        Readme["README.md"]
    end
    
    subgraph "qwen_tts/ (Distributed Package)"
        Init["__init__.py<br/>Package entry point"]
        Main["__main__.py<br/>CLI entry point"]
        
        subgraph "core/"
            CoreInit["core/__init__.py<br/>Tokenizer exports"]
            
            subgraph "tokenizer_25hz/"
                Tok25Config["configuration_qwen3_tts_tokenizer_v1.py"]
                Tok25Model["modeling_qwen3_tts_tokenizer_v1.py"]
            end
            
            subgraph "tokenizer_12hz/"
                Tok12Config["configuration_qwen3_tts_tokenizer_v2.py"]
                Tok12Model["modeling_qwen3_tts_tokenizer_v2.py"]
            end
        end
        
        subgraph "inference/"
            InfModel["qwen3_tts_model.py"]
            InfTokenizer["qwen3_tts_tokenizer.py"]
        end
        
        subgraph "cli/"
            DemoScript["demo.py"]
        end
    end
    
    subgraph "finetuning/ (Not Distributed)"
        PrepData["prepare_data.py"]
        SFT["sft_12hz.py"]
    end
    
    Init --> InfModel
    Init --> InfTokenizer
    CoreInit --> Tok25Config
    CoreInit --> Tok25Model
    CoreInit --> Tok12Config
    CoreInit --> Tok12Model
    
    InfModel --> Tok12Model
    InfTokenizer --> Tok12Model
```

**Sources:** [qwen_tts/__init__.py:21-24](), [qwen_tts/core/__init__.py:16-19](), [pyproject.toml:38-43](), [qwen_tts/__main__.py:16-24]()

## Core Package Structure

The `qwen_tts` package is organized into several submodules that separate low-level modeling from high-level inference APIs.

### core/ Submodule

The `core/` submodule contains the implementation of the audio tokenizers. These are the fundamental units that convert continuous audio into discrete codes (and vice versa).

| Module | Primary Class | Purpose |
|--------|---------------|---------|
| `tokenizer_25hz/` | `Qwen3TTSTokenizerV1Model` | 25Hz audio tokenization (V1) [qwen_tts/core/__init__.py:17]() |
| `tokenizer_12hz/` | `Qwen3TTSTokenizerV2Model` | 12Hz audio tokenization (V2) [qwen_tts/core/__init__.py:19]() |

The `core/__init__.py` module exports these tokenizer classes for use within the package [qwen_tts/core/__init__.py:16-19]().

**Sources:** [qwen_tts/core/__init__.py:1-19]()

### inference/ Submodule

The `inference/` submodule provides high-level user-facing APIs that wrap the core components. This layer abstracts away the complexity of managing individual model components.

```mermaid
graph TB
    subgraph "qwen_tts/inference/"
        InfModel["qwen3_tts_model.py"]
        InfTokenizer["qwen3_tts_tokenizer.py"]
    end
    
    subgraph "Exported Classes"
        Qwen3TTSModel["Qwen3TTSModel"]
        VoiceClonePromptItem["VoiceClonePromptItem"]
        Qwen3TTSTokenizer["Qwen3TTSTokenizer"]
    end
    
    InfModel --> Qwen3TTSModel
    InfModel --> VoiceClonePromptItem
    InfTokenizer --> Qwen3TTSTokenizer
```

- `Qwen3TTSModel`: The primary interface for performing inference (voice cloning, custom voice, etc.) [qwen_tts/__init__.py:21]().
- `Qwen3TTSTokenizer`: A simplified tokenizer interface [qwen_tts/__init__.py:22]().

**Sources:** [qwen_tts/__init__.py:21-22]()

## Package Entry Points

The `qwen_tts` package supports both programmatic usage and command-line execution.

### Python API

The `qwen_tts/__init__.py` module defines the public API surface. Users typically interact with the package by importing from the root:

```python
from qwen_tts import Qwen3TTSModel, Qwen3TTSTokenizer
```

**Sources:** [qwen_tts/__init__.py:21-24]()

### CLI Entry Points

The package defines a console script for launching the web demonstration:

| Command | Function | Description |
|---------|----------|-------------|
| `qwen-tts-demo` | `qwen_tts.cli.demo:main` | Launches the Gradio-based web interface [pyproject.toml:39]() |

Additionally, running the package as a module (`python -m qwen_tts`) provides information about available CLI entrypoints [qwen_tts/__main__.py:16-21]().

**Sources:** [pyproject.toml:38-40](), [qwen_tts/__main__.py:1-24]()

## Distribution Configuration

The package distribution is controlled by `pyproject.toml`.

### Metadata and Dependencies

The package metadata specifies:
- **Name:** `qwen-tts` [pyproject.toml:6]()
- **Version:** `0.1.1` [pyproject.toml:7]()
- **Dependencies:** Includes `transformers`, `accelerate`, `gradio`, and audio processing libraries like `librosa` and `torchaudio` [pyproject.toml:22-32]().

### Package Inclusion

The build system is configured to find all packages starting with `qwen_tts` [pyproject.toml:42](). It also includes package data such as type information (`py.typed`) and NumPy data files (`.npz`) [pyproject.toml:46]().

**Sources:** [pyproject.toml:1-46]()

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [MANIFEST.in](MANIFEST.in)
- [pyproject.toml](pyproject.toml)

</details>



This page guides developers through setting up a local development environment for working on the Qwen3-TTS codebase. It covers installing from source, understanding the build system, and preparing for development work. For information about installing the published package for end-users, see [Installation](#2.1). For package structure and organization, see [Package Structure](#9.1). For contributing code changes, see [Contributing Guidelines](#9.3).

## Prerequisites

The Qwen3-TTS project requires Python 3.9 or higher. The project supports Python 3.9, 3.10, 3.11, 3.12, and 3.13 as specified in [pyproject.toml:13-17]().

**Sources:** [pyproject.toml:10](), [pyproject.toml:11-18]()

## Cloning the Repository

To set up a development environment, first clone the repository from GitHub:

```bash
git clone https://github.com/QwenLM/Qwen3-TTS.git
cd Qwen3-TTS
```

The repository structure includes source code in `qwen_tts/`, examples in `examples/`, fine-tuning code in `finetuning/`, and configuration files at the root level.

**Sources:** [pyproject.toml:35-36]()

## Development Environment Setup Flow

The following diagram illustrates the transition from the natural language concept of "Setting up a Dev Environment" to the specific code entities and configurations involved in the process.

**Diagram: Setup Flow to Code Entities**
```mermaid
graph TB
    Clone["git clone<br/>QwenLM/Qwen3-TTS"]
    CreateEnv["Create Virtual Environment<br/>python -m venv venv"]
    ActivateEnv["Activate Environment<br/>source venv/bin/activate"]
    InstallEditable["pip install -e .<br/>Editable Install"]
    
    subgraph "Build System Processing"
        PyProject["pyproject.toml"]
        Setuptools["setuptools>=68<br/>build backend"]
        FindPackages["setuptools.find<br/>qwen_tts*"]
        PackageData["Include py.typed<br/>and *.npz files"]
    end
    
    subgraph "Installed Components"
        CoreDeps["Core Dependencies<br/>transformers==4.57.3<br/>accelerate==1.12.0"]
        AudioDeps["Audio Processing<br/>librosa, torchaudio<br/>soundfile, sox"]
        OtherDeps["Other Dependencies<br/>gradio, onnxruntime<br/>einops"]
        CLI["CLI Entrypoint<br/>qwen-tts-demo"]
        QwenTTS["qwen_tts package<br/>in editable mode"]
    end
    
    Clone --> CreateEnv
    CreateEnv --> ActivateEnv
    ActivateEnv --> InstallEditable
    
    InstallEditable --> PyProject
    PyProject --> Setuptools
    Setuptools --> FindPackages
    FindPackages --> PackageData
    
    PackageData --> CoreDeps
    PackageData --> AudioDeps
    PackageData --> OtherDeps
    PackageData --> CLI
    PackageData --> QwenTTS
```

**Sources:** [pyproject.toml:1-46]()

## Installing from Source

Install the package in editable mode using pip:

```bash
# Create and activate a virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install in editable mode
pip install -e .
```

The `-e` flag installs the package in editable mode, allowing code changes to be immediately reflected without reinstalling. This mode creates a link from the Python environment to the source directory.

**Sources:** [pyproject.toml:1-46]()

## Build System Configuration

The Qwen3-TTS project uses a PEP 517-compliant build system configured through `pyproject.toml`.

### Build Backend

The build system uses setuptools as the backend with minimum version 68:

| Component | Value | Purpose |
|-----------|-------|---------|
| Build Backend | `setuptools.build_meta` | [pyproject.toml:3]() |
| Required Version | `setuptools>=68` | [pyproject.toml:2]() |
| Additional Tool | `wheel` | [pyproject.toml:2]() |

**Sources:** [pyproject.toml:1-3]()

### Package Discovery

The `setuptools.find` configuration automatically discovers packages:

- **Base Directory:** `.` (repository root) [pyproject.toml:42]()
- **Include Pattern:** `qwen_tts*` - matches `qwen_tts` and all subpackages [pyproject.toml:42]()
- **Package Data:** `py.typed` marker file and all `*.npz` files [pyproject.toml:46]()

This configuration ensures that the `qwen_tts` package and all its submodules (e.g., `qwen_tts.cli`, `qwen_tts.tokenizer_12hz`, `qwen_tts.tokenizer_25hz`) are included in the distribution.

**Sources:** [pyproject.toml:41-46]()

## Dependencies

The project declares its dependencies in the `dependencies` array of `pyproject.toml`.

### Core Dependencies

```mermaid
graph LR
    subgraph "Required Dependencies"
        TF["transformers==4.57.3"]
        ACC["accelerate==1.12.0"]
        GRAD["gradio"]
        LIB["librosa"]
        TA["torchaudio"]
        SF["soundfile"]
        SOX["sox"]
        ONNX["onnxruntime"]
        EIN["einops"]
    end
    
    subgraph "Functionality Groups"
        ModelInf["Model Loading<br/>& Inference"]
        Audio["Audio Processing<br/>& I/O"]
        UI["Web Interface"]
    end
    
    TF --> ModelInf
    ACC --> ModelInf
    ONNX --> ModelInf
    EIN --> ModelInf
    
    LIB --> Audio
    TA --> Audio
    SF --> Audio
    SOX --> Audio
    
    GRAD --> UI
```

### Dependency Details

| Dependency | Version | Purpose |
|------------|---------|---------|
| `transformers` | 4.57.3 | HuggingFace model loading and configuration [pyproject.toml:23]() |
| `accelerate` | 1.12.0 | Distributed training and mixed precision [pyproject.toml:24]() |
| `gradio` | Latest | Web UI framework for CLI demo [pyproject.toml:25]() |
| `librosa` | Latest | Audio analysis and feature extraction [pyproject.toml:26]() |
| `torchaudio` | Latest | PyTorch audio I/O and transforms [pyproject.toml:27]() |
| `soundfile` | Latest | Audio file reading/writing [pyproject.toml:28]() |
| `sox` | Latest | Sound eXchange audio processing [pyproject.toml:29]() |
| `onnxruntime` | Latest | ONNX model execution (for speaker extraction) [pyproject.toml:30]() |
| `einops` | Latest | Tensor operations for neural networks [pyproject.toml:31]() |

The exact version pins for `transformers` and `accelerate` ensure compatibility with the model architecture and generation code.

**Sources:** [pyproject.toml:22-32]()

## Package Structure in Development

When installed in editable mode, the package structure is organized as follows. This diagram bridges the logical structure to the physical file entities.

**Diagram: Repository to Code Entities Mapping**
```mermaid
graph TB
    Root["Repository Root"]
    QwenTTS["qwen_tts/<br/>Main Package"]
    
    subgraph "Core Modules"
        Model["modeling_qwen3_tts.py<br/>Qwen3TTSForConditionalGeneration"]
        Config["configuration_qwen3_tts.py<br/>Qwen3TTSConfig"]
        API["qwen3_tts_model.py<br/>Qwen3TTSModel"]
        TokAPI["qwen3_tts_tokenizer.py<br/>Qwen3TTSTokenizer"]
    end
    
    subgraph "Tokenizer Implementations"
        Tok12["tokenizer_12hz/<br/>V2 Architecture"]
        Tok25["tokenizer_25hz/<br/>V1 Architecture"]
    end
    
    subgraph "CLI and Utilities"
        CLI["cli/demo.py<br/>qwen-tts-demo entry point"]
    end
    
    subgraph "Package Data"
        PyTyped["py.typed<br/>Type hints marker"]
        NPZ["*.npz<br/>Binary data files"]
    end
    
    subgraph "Excluded from Package"
        Examples["examples/<br/>Usage examples"]
        Finetuning["finetuning/<br/>Training scripts"]
        Assets["assets/<br/>Images and media"]
    end
    
    Root --> QwenTTS
    QwenTTS --> Model
    QwenTTS --> Config
    QwenTTS --> API
    QwenTTS --> TokAPI
    QwenTTS --> Tok12
    QwenTTS --> Tok25
    QwenTTS --> CLI
    QwenTTS --> PyTyped
    QwenTTS --> NPZ
    
    Root -.excluded.-> Examples
    Root -.excluded.-> Finetuning
    Root -.excluded.-> Assets
```

The `MANIFEST.in` file controls which files are included in source distributions. Key exclusions include `assets/`, `examples/`, and `finetuning/`.

**Sources:** [pyproject.toml:41-46](), [MANIFEST.in:1-13](), [.gitignore:1-24]()

## CLI Entry Point

The package registers the `qwen-tts-demo` command-line tool through the `[project.scripts]` section:

```toml
[project.scripts]
qwen-tts-demo = "qwen_tts.cli.demo:main"
```

After installation, this command becomes available in the environment's PATH. In development mode, changes to `qwen_tts/cli/demo.py` are immediately reflected when running `qwen-tts-demo`.

**Sources:** [pyproject.toml:38-39]()

## Development Files and Ignored Patterns

The `.gitignore` file specifies patterns for files that should not be committed to version control:

### Build and Distribution Artifacts

- `build/`, `dist/`, `*.egg-info/` - Build output directories [.gitignore:6-8, 18]()
- `*.egg`, `wheels/` - Package distribution files [.gitignore:17, 20]()
- `__pycache__/`, `*.py[cod]` - Python bytecode [.gitignore:1-2]()

### Development Environment

- `venv/`, `env/` - Virtual environment directories [.gitignore:23-24]()
- `.idea/`, `.vscode/` - IDE configuration directories [.gitignore:21-22]()

### System Files

- `*.so` - Compiled shared libraries [.gitignore:4]()
- `.Python` - Python-specific build files [.gitignore:5]()

**Sources:** [.gitignore:1-24]()

## Building the Package

To build distributable packages (wheel and source distribution):

```bash
# Install build tools
pip install build

# Build the package
python -m build
```

This creates files in `dist/`:
- `qwen_tts-0.1.1-py3-none-any.whl` - Binary wheel distribution
- `qwen_tts-0.1.1.tar.gz` - Source distribution

The build process uses the configuration in `pyproject.toml` and `MANIFEST.in` to determine which files to include.

**Sources:** [pyproject.toml:1-3](), [MANIFEST.in:1-13]()

## Package Data Inclusion

The package includes non-Python files through the `[tool.setuptools.package-data]` section:

| File Pattern | Purpose |
|--------------|---------|
| `py.typed` | PEP 561 marker indicating type hints are available [pyproject.toml:46]() |
| `**/*.npz` | NumPy compressed archives (model data files) [pyproject.toml:46]() |

These files are automatically included when the package is built or installed in editable mode. The `**/*.npz` pattern recursively matches `.npz` files in all subdirectories of `qwen_tts/`.

**Sources:** [pyproject.toml:45-46](), [MANIFEST.in:3-4]()

## System Requirements

Beyond Python version requirements, the dependencies impose additional system requirements:

- **sox:** May require system-level installation (`apt-get install sox` on Ubuntu, `brew install sox` on macOS) [pyproject.toml:29]()
- **torchaudio:** Requires PyTorch, which may need CUDA for GPU support [pyproject.toml:27]()
- **onnxruntime:** Works with CPU by default; GPU version available separately [pyproject.toml:30]()

**Sources:** [pyproject.toml:22-32]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [LICENSE](LICENSE)

</details>



This document provides comprehensive guidelines for contributing to the Qwen3-TTS project. It covers how to report bugs, request features, ask questions, and participate in community discussions using the structured GitHub issue templates and discussion categories.

## Overview

Qwen3-TTS welcomes community contributions through multiple channels. The project uses GitHub's issue tracking and discussion features to manage bug reports, feature requests, and general questions. All contributions are governed by the Apache License 2.0 [LICENSE:1-201]() and must follow established community guidelines to ensure effective collaboration.

## Contribution Channels

The project provides four primary channels for community engagement, each serving a distinct purpose. Blank issues are explicitly disabled [[.github/ISSUE_TEMPLATE/config.yml:1]()] to ensure all reports follow the structured formats.

### Contribution Flow Architecture

The following diagram maps the relationship between contributor intent and the specific code-defined templates and discussion categories.

```mermaid
flowchart TB
    Contributor["Contributor"]
    
    Contributor --> Decision{"Contribution Type"}
    
    Decision -->|"Bug or Error"| BugIssue["Bug Report Issue"]
    Decision -->|"Feature Idea"| FeatureDisc["Feature Request Poll"]
    Decision -->|"Question"| QADisc["Q&A Discussion"]
    Decision -->|"General Topic"| GenDisc["General Discussion"]
    
    subgraph GitHub_Templates [".github/ISSUE_TEMPLATE/"]
        BugIssue --> BugReportYAML["bug_report.yml"]
        ConfigYAML["config.yml"]
    end
    
    subgraph Discussion_Categories ["GitHub Discussions"]
        FeatureDisc --> Polls["/discussions/categories/polls"]
        QADisc --> QA["/discussions/categories/q-a"]
        GenDisc --> General["/discussions/categories/general"]
    end
    
    BugReportYAML --> Fields["Required Fields:<br/>- Description<br/>- Reproduction<br/>- Environment"]
    ConfigYAML -.->|"Defines Links"| Polls
    ConfigYAML -.->|"Defines Links"| QA
    ConfigYAML -.->|"Defines Links"| General
    
    Fields --> Review["Maintainer Review"]
    Polls --> Community["Community Voting"]
    QA --> Response["Community Response"]
    General --> Conversation["Open Conversation"]
```

**Sources:** [.github/ISSUE_TEMPLATE/config.yml:1-11](), [.github/ISSUE_TEMPLATE/bug_report.yml:1-3]()

### Channel Selection Table

| Channel Type | Use Case | Target URL/Template |
|--------------|----------|---------------------|
| **Bug Reports** | Unexpected behavior, errors, or quality badcases | `.github/ISSUE_TEMPLATE/bug_report.yml` |
| **Feature Request** | Create a poll for new features | `discussions/categories/polls` |
| **Question** | Quick questions (what/when/where/why/how) | `discussions/categories/q-a` |
| **General Discussion** | General feedback and discussion | `discussions/categories/general` |

**Sources:** [.github/ISSUE_TEMPLATE/config.yml:3-11](), [.github/ISSUE_TEMPLATE/bug_report.yml:1-2]()

## Reporting Bugs

Bug reports are the primary mechanism for identifying and resolving issues. The project uses a structured YAML template to ensure all necessary technical context is collected.

### Bug Report Technical Requirements

The bug report template enforces several key requirements to ensure issues can be effectively triaged.

#### 1. Language and Clarity
- **Use English**: Required for global accessibility and tool compatibility [[.github/ISSUE_TEMPLATE/bug_report.yml:13-14]()].
- **Descriptive Titles**: Titles must include the Model ID (e.g., `Qwen3-TTS-12Hz-1.7B-CustomVoice`) and the environment (e.g., `qwen-tts`, `vllm-omni`) [[.github/ISSUE_TEMPLATE/bug_report.yml:16-18]()].

#### 2. Reproducibility
Contributors must provide:
- **Minimal reproducible code**: A self-contained snippet [[.github/ISSUE_TEMPLATE/bug_report.yml:47-49]()].
- **Environment Info**: OS, Python version, GPU/CUDA details, and NVIDIA Driver versions [[.github/ISSUE_TEMPLATE/bug_report.yml:63-67]()].
- **Context**: Exact commands, prompts, and sampling parameters used [[.github/ISSUE_TEMPLATE/bug_report.yml:23]()].

#### 3. Scope
- **One issue per report**: Focus on a single bug to maintain clarity [[.github/ISSUE_TEMPLATE/bug_report.yml:27]()].
- **Open-weight focus**: This repository is for open-weight **Qwen Omni** versions. For closed-source API services, contact Alibaba Cloud support [[.github/ISSUE_TEMPLATE/bug_report.yml:32-33]()].

### Bug Report Data Flow

The following diagram illustrates how user input is processed through the `bug_report.yml` structure.

```mermaid
graph TD
    subgraph User_Input ["User Input via bug_report.yml"]
        Title["Title: [ModelID] Summary"]
        Desc["Description (Required)"]
        Repro["Reproduction Code (Required)"]
        Logs["Log Output (Optional)"]
        Env["Env Info (Required)"]
        Check["Known Issue Checkbox"]
    end

    subgraph Validation_Logic ["Template Validation"]
        TitleVal{"Title includes<br/>Model ID?"}
        FieldVal{"Required fields<br/>filled?"}
        DupCheck{"Checked existing<br/>Issues/Docs?"}
    end

    User_Input --> Validation_Logic
    Logs -->|"Rendered as"| ShellBlock["Shell Code Block"]
    
    Validation_Logic -->|"Pass"| GitHubIssue["Open GitHub Issue"]
    Validation_Logic -->|"Fail"| UserCorrection["Request Correction"]

    style ShellBlock stroke-dasharray: 5 5
```

**Sources:** [.github/ISSUE_TEMPLATE/bug_report.yml:35-74]()

## Feature Requests and Discussions

Feature requests and general inquiries are handled via GitHub Discussions to prevent issue tracker bloat and encourage community voting.

- **Feature Requests**: Contributors are encouraged to create polls in the `polls` category to see if others are interested in the proposed enhancement [[.github/ISSUE_TEMPLATE/config.yml:3-5]()].
- **Q&A**: Technical questions should be directed to the `q-a` category [[.github/ISSUE_TEMPLATE/config.yml:7-8]()].
- **General**: Broad feedback or non-technical discussion belongs in the `general` category [[.github/ISSUE_TEMPLATE/config.yml:9-11]()].

## Legal and Licensing

By contributing to this project, you agree that your contributions will be licensed under the **Apache License 2.0**.

### Contribution Submission
Unless explicitly stated otherwise, any contribution intentionally submitted for inclusion in the work by you to the licensor shall be under the terms and conditions of the Apache License, without any additional terms or conditions [[LICENSE:130-136]()].

### Key License Provisions
- **Grant of Copyright License**: Contributors grant a perpetual, worldwide, non-exclusive, no-charge, royalty-free, irrevocable copyright license to reproduce and distribute their work [[LICENSE:66-71]()].
- **Grant of Patent License**: Contributors grant a patent license for claims necessarily infringed by their contribution alone or by combination with the work [[LICENSE:73-81]()].
- **Redistribution**: If you redistribute the work with your modifications, you must include a copy of the license and prominent notices stating that you changed the files [[LICENSE:89-98]()].

**Sources:** [LICENSE:1-201]()

## Best Practices for Contributors

1. **Search First**: Before opening an issue, verify that the problem hasn't been addressed in Documentation, existing Issues, or Discussions [[.github/ISSUE_TEMPLATE/bug_report.yml:73]()].
2. **Logs**: Copy and paste relevant log output. For long logs, use a public [GitHub Gist](https://gist.github.com) and link it [[.github/ISSUE_TEMPLATE/bug_report.yml:53-56]()].
3. **Conciseness**: Include only the context and code necessary to understand and reproduce the problem [[.github/ISSUE_TEMPLATE/bug_report.yml:28]()].
4. **Professionalism**: Think of your issue as future documentation for others who may encounter the same challenge [[.github/ISSUE_TEMPLATE/bug_report.yml:29]()].

**Sources:** [.github/ISSUE_TEMPLATE/bug_report.yml:7-30]()

---

# Page: CI/CD and Automation

# CI/CD and Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/.DS_Store](.github/.DS_Store)
- [.github/workflows/inactive.yaml](.github/workflows/inactive.yaml)
- [.github/workflows/translate.yaml](.github/workflows/translate.yaml)

</details>



## Purpose and Scope

This page documents the continuous integration and automation systems configured for the Qwen3-TTS repository. These automated workflows handle repository maintenance tasks including issue lifecycle management and multilingual content translation. For information about development setup and testing, see [Development Setup](). For package structure and organization, see [Package Structure]().

The Qwen3-TTS project employs GitHub Actions workflows to automate repetitive maintenance tasks, reducing manual intervention and improving community engagement across language barriers.

## Automation Architecture

The repository implements two primary automation workflows:

| Workflow | Trigger | Purpose | File |
|----------|---------|---------|------|
| Inactive Thread Management | Daily cron schedule | Auto-mark, close, and lock stale issues/PRs | [.github/workflows/inactive.yaml:1-40]() |
| Content Translation | Issue/discussion creation/edit | Auto-translate non-English content to English | [.github/workflows/translate.yaml:1-26]() |

### Workflow Architecture Diagram

This diagram maps the high-level automation logic to the specific workflow files and jobs defined in the codebase.

```mermaid
graph TB
    subgraph "Scheduled_Workflows"
        Cron["Cron Schedule<br/>0 8 * * *<br/>(Daily at 8:00 UTC)"]
    end
    
    subgraph "Event-Driven_Workflows"
        IssueEvents["Issue Events<br/>opened, edited"]
        CommentEvents["Comment Events<br/>created, edited"]
        DiscussionEvents["Discussion Events<br/>created, edited"]
    end
    
    subgraph "inactive_yaml_Workflow"
        InactiveJob["manage-inactive job<br/>ubuntu-latest"]
        StaleAction["actions/stale@v9<br/>Mark/Close Stale"]
        LockAction["dessant/lock-threads@v5<br/>Lock Closed Threads"]
    end
    
    subgraph "translate_yaml_Workflow"
        TranslateJob["translate job<br/>ubuntu-latest"]
        CheckoutAction["actions/checkout@v3"]
        TranslateAction["lizheming/github-translate-action"]
    end
    
    subgraph "GitHub_Resources"
        Issues["Issues"]
        PRs["Pull Requests"]
        Discussions["Discussions"]
    end
    
    Cron --> InactiveJob
    InactiveJob --> StaleAction
    InactiveJob --> LockAction
    StaleAction --> Issues
    StaleAction --> PRs
    LockAction --> Issues
    LockAction --> PRs
    
    IssueEvents --> TranslateJob
    CommentEvents --> TranslateJob
    DiscussionEvents --> TranslateJob
    TranslateJob --> CheckoutAction
    CheckoutAction --> TranslateAction
    TranslateAction --> Issues
    TranslateAction --> Discussions
```

**Sources:** [.github/workflows/inactive.yaml:1-40](), [.github/workflows/translate.yaml:1-26]()

## Inactive Thread Management Workflow

The inactive thread management workflow (`inactive.yaml`) runs daily to maintain repository hygiene by identifying and managing inactive threads.

### Configuration and Timing

The workflow executes on a cron schedule defined at [.github/workflows/inactive.yaml:3-4]():
- **Schedule:** `0 8 * * *` (daily at 08:00 UTC)
- **Runner:** `ubuntu-latest` [.github/workflows/inactive.yaml:7]()
- **Permissions:** `actions: write`, `issues: write`, `pull-requests: write` [.github/workflows/inactive.yaml:8-11]()

### Two-Stage Process

The issue lifecycle is governed by specific thresholds defined in the YAML configuration.

```mermaid
stateDiagram-v2
    [*] --> Active: "Issue/PR Created"
    
    Active --> Stale: "45 days no activity"
    
    Stale --> Active: "New comment/activity"
    Stale --> Closed: "30 additional days<br/>no activity"
    
    Closed --> Locked: "60 days after close<br/>no activity"
    
    Locked --> [*]
    
    note right of Stale
        Label: inactive
        Message: automatically marked
        Exempt: enhancement, discussion
    end note
    
    note right of Locked
        Auto-comment added
        Thread locked
        No further comments allowed
    end note
```

### Stage 1: Stale Detection and Closure

Implemented using `actions/stale@v9` [.github/workflows/inactive.yaml:13-27]():

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `days-before-issue-stale` | 45 | Days of inactivity before marking as stale [.github/workflows/inactive.yaml:15]() |
| `days-before-issue-close` | 30 | Additional days before closing stale issues [.github/workflows/inactive.yaml:16]() |
| `stale-issue-label` | `inactive` | Label applied to stale issues [.github/workflows/inactive.yaml:17]() |
| `exempt-issue-labels` | `enhancement,discussion` | Labels that prevent stale marking [.github/workflows/inactive.yaml:23]() |
| `days-before-pr-stale` | -1 | PRs are never marked stale (disabled) [.github/workflows/inactive.yaml:24]() |
| `days-before-pr-close` | -1 | PRs are never auto-closed (disabled) [.github/workflows/inactive.yaml:25]() |
| `operations-per-run` | 128 | Maximum operations per workflow run [.github/workflows/inactive.yaml:26]() |

### Stage 2: Thread Locking

Implemented using `dessant/lock-threads@v5` [.github/workflows/inactive.yaml:28-40]():

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `issue-inactive-days` | 60 | Days after closure before locking issues [.github/workflows/inactive.yaml:30]() |
| `pr-inactive-days` | 90 | Days after closure before locking PRs [.github/workflows/inactive.yaml:35]() |

**Sources:** [.github/workflows/inactive.yaml:1-40]()

## Translation Workflow

The translation workflow (`translate.yaml`) automatically translates non-English content to English to improve accessibility for maintainers and the global community.

### Trigger Events

The workflow is triggered by multiple events across Issues and Discussions [.github/workflows/translate.yaml:2-10]():
- **Issue events:** `opened`, `edited` [.github/workflows/translate.yaml:3-4]()
- **Issue comment events:** `created`, `edited` [.github/workflows/translate.yaml:5-6]()
- **Discussion events:** `created`, `edited` [.github/workflows/translate.yaml:7-8]()
- **Discussion comment events:** `created`, `edited` [.github/workflows/translate.yaml:9-10]()

### Translation Configuration

The workflow uses `lizheming/github-translate-action` [.github/workflows/translate.yaml:21-26]() with the following configuration:

| Parameter | Value | Effect |
|-----------|-------|--------|
| `IS_MODIFY_TITLE` | `true` | Translates issue/discussion titles [.github/workflows/translate.yaml:25]() |
| `APPEND_TRANSLATION` | `true` | Appends translation instead of replacing original [.github/workflows/translate.yaml:26]() |

### Permissions

The workflow requires explicit write access to several GitHub resources [.github/workflows/translate.yaml:14-17]():
- `issues: write`
- `discussions: write`
- `pull-requests: write`

**Sources:** [.github/workflows/translate.yaml:1-26]()

## Workflow Permissions and Security

Both workflows use GitHub's `GITHUB_TOKEN` secret for authentication [.github/workflows/inactive.yaml:27](), [.github/workflows/translate.yaml:23]().

### Permission Model Diagram

This diagram maps the workflow files to the GitHub permissions they request and the repository resources they interact with.

```mermaid
graph TB
    subgraph "GitHub_Actions_Secrets"
        Token["GITHUB_TOKEN<br/>Auto-generated secret"]
    end
    
    subgraph "inactive_yaml_Permissions"
        IP1["actions: write"]
        IP2["issues: write"]
        IP3["pull-requests: write"]
    end
    
    subgraph "translate_yaml_Permissions"
        TP1["issues: write"]
        TP2["discussions: write"]
        TP3["pull-requests: write"]
    end
    
    subgraph "Repository_Resources"
        R1["Issues"]
        R2["Pull Requests"]
        R3["Discussions"]
        R4["Actions_Logs"]
    end
    
    Token --> IP1
    Token --> IP2
    Token --> IP3
    Token --> TP1
    Token --> TP2
    Token --> TP3
    
    IP1 --> R4
    IP2 --> R1
    IP3 --> R2
    TP1 --> R1
    TP2 --> R3
    TP3 --> R2
```

**Sources:** [.github/workflows/inactive.yaml:8-11](), [.github/workflows/translate.yaml:14-17]()

## Workflow Execution Details

### Inactive Workflow Execution Flow

```mermaid
sequenceDiagram
    participant Cron as "GitHub Cron Scheduler"
    participant Runner as "ubuntu-latest Runner"
    participant Stale as "actions/stale@v9"
    participant Lock as "dessant/lock-threads@v5"
    participant Issues as "GitHub API"
    
    Cron->>Runner: Trigger daily at 08:00 UTC
    Runner->>Stale: Execute stale action
    
    loop Max 128 operations
        Stale->>Issues: Query issues by age
        Issues->>Stale: Return issue list
        alt 45+ days inactive, not exempt
            Stale->>Issues: Add 'inactive' label
            Stale->>Issues: Post stale message
        end
        alt 75+ days inactive (45+30)
            Stale->>Issues: Close issue
        end
    end
    
    Runner->>Lock: Execute lock action
    
    loop For all closed threads
        Lock->>Issues: Query closed issues/PRs
        alt 60+ days after close (issues)
            Lock->>Issues: Post lock message & Lock
        end
        alt 90+ days after close (PRs)
            Lock->>Issues: Post lock message & Lock
        end
    end
```

### Translation Workflow Execution Flow

```mermaid
sequenceDiagram
    participant User as "User Activity"
    participant Event as "GitHub Event System"
    participant Runner as "ubuntu-latest Runner"
    participant Checkout as "actions/checkout@v3"
    participant Translate as "github-translate-action"
    participant API as "GitHub API"
    
    User->>Event: Create/edit issue or discussion
    Event->>Runner: Trigger translate workflow
    Runner->>Checkout: Clone repository
    
    Runner->>Translate: Execute translation
    Translate->>API: Fetch content body/title
    
    alt Content is non-English
        Translate->>Translate: Machine Translation
        Translate->>API: Update title (IS_MODIFY_TITLE)
        Translate->>API: Append body (APPEND_TRANSLATION)
    end
```

**Sources:** [.github/workflows/inactive.yaml:1-40](), [.github/workflows/translate.yaml:1-26]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [finetuning/README.md](finetuning/README.md)
- [finetuning/prepare_data.py](finetuning/prepare_data.py)
- [finetuning/sft_12hz.py](finetuning/sft_12hz.py)
- [qwen_tts/core/models/modeling_qwen3_tts.py](qwen_tts/core/models/modeling_qwen3_tts.py)
- [qwen_tts/core/tokenizer_12hz/modeling_qwen3_tts_tokenizer_v2.py](qwen_tts/core/tokenizer_12hz/modeling_qwen3_tts_tokenizer_v2.py)
- [qwen_tts/core/tokenizer_25hz/modeling_qwen3_tts_tokenizer_v1.py](qwen_tts/core/tokenizer_25hz/modeling_qwen3_tts_tokenizer_v1.py)
- [qwen_tts/inference/qwen3_tts_model.py](qwen_tts/inference/qwen3_tts_model.py)

</details>



This page provides definitions and technical implementation details for codebase-specific terms, domain concepts, and architectural components within the Qwen3-TTS system. It serves as a reference for onboarding engineers to understand the jargon and data structures used across the repository.

## Core Architectural Concepts

### Qwen3-TTS-Tokenizer
The specialized neural audio codec system used to compress continuous audio signals into discrete tokens (codes) and reconstruct them back into waveforms. The codebase supports two main versions:
*   **12Hz (V2):** Operates at a 12Hz frame rate with 16 quantizers, used by the latest 0.6B and 1.7B models [README.md:20-20](). Implementation: `Qwen3TTSTokenizerV2` [qwen_tts/core/tokenizer_12hz/modeling_qwen3_tts_tokenizer_v2.py:15-15]().
*   **25Hz (V1):** Operates at a 25Hz frame rate, used in earlier or specific model variants. Implementation: `Qwen3TTSTokenizerV1` [qwen_tts/core/tokenizer_25hz/modeling_qwen3_tts_tokenizer_v1.py:15-15]().

### Audio Codes
The discrete integer representations of audio generated by the Tokenizer.
*   In the 12Hz model, these are typically represented as a tensor of shape `(L, 16)`, where `L` is the number of frames and 16 is the number of codebooks (quantizers) [qwen_tts/core/tokenizer_12hz/modeling_qwen3_tts_tokenizer_v2.py:56-57]().
*   During fine-tuning, these are extracted and stored in JSONL files as `audio_codes` [finetuning/README.md:33-41]().

### Talker Model
The core Language Model (LM) component responsible for predicting the first codebook ($C_0$) of the audio sequence based on text and speaker prompts [qwen_tts/core/models/modeling_qwen3_tts.py:49-50](). It uses a `Qwen3TTSTalker` class which wraps a transformer backbone [qwen_tts/core/models/modeling_qwen3_tts.py:1335-1340]().

### Code Predictor (Sub-Talker)
A module that predicts the remaining codebooks ($C_1$ to $C_{15}$) based on the hidden states of the Talker model and the previously predicted codes [qwen_tts/core/models/modeling_qwen3_tts.py:1260-1265](). In fine-tuning, it is referred to as the `sub_talker` [finetuning/sft_12hz.py:111-111]().

### Speaker Encoder
A neural network (often based on Res2Net and Attentive Statistics Pooling) that extracts a fixed-length embedding from a reference audio clip to represent the speaker's timbre [qwen_tts/core/models/modeling_qwen3_tts.py:95-177]().

### Data Flow: Text-to-Speech Generation
The following diagram illustrates how natural language inputs map to code entities during the generation process.

**Diagram: Natural Language to Code Entity Space (Generation)**
```mermaid
graph TD
    subgraph "Natural Language / User Input"
        A["Input Text (String)"]
        B["Speaker Reference (Audio File)"]
        C["Instructions (Style/Emotion)"]
    end

    subgraph "Code Entity Space (qwen_tts.core)"
        D["Qwen3TTSProcessor"]
        E["SpeakerEncoder"]
        F["Qwen3TTSTalker (LM)"]
        G["Qwen3TTSTalkerCodePredictor"]
        H["Qwen3TTSTokenizerV2 (Decoder)"]
    end

    A --> D
    B --> E
    C --> D
    E -->|"speaker_embedding"| F
    D -->|"input_ids"| F
    F -->|"hidden_states"| G
    G -->|"audio_codes (C1-C15)"| H
    F -->|"audio_codes (C0)"| H
    H -->|"audio_values"| I["Final Waveform"]
```
Sources: [qwen_tts/core/models/modeling_qwen3_tts.py:1260-1280](), [qwen_tts/inference/qwen3_tts_model.py:54-68]()

---

## Domain Jargon & Abbreviations

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **ICL Mode** | In-Context Learning mode. Uses a short audio prompt to guide the model's generation style without full fine-tuning. | `icl_mode` in `VoiceClonePromptItem` [qwen_tts/inference/qwen3_tts_model.py:50-50]() |
| **X-Vector** | A specific type of speaker embedding used for voice identity. | `XVectorExtractor` [qwen_tts/core/tokenizer_25hz/modeling_qwen3_tts_tokenizer_v1.py:33-33]() |
| **SFT** | Supervised Fine-Tuning. The process of adapting the Base model to a specific speaker. | `sft_12hz.py` [finetuning/sft_12hz.py:1-1]() |
| **Dual-Track** | An architecture supporting both streaming and non-streaming generation paths. | [README.md:54-54]() |
| **Mel Spectrogram** | A representation of audio used as input for the Speaker Encoder. | `ref_mels` [qwen_tts/core/models/modeling_qwen3_tts.py:1450-1455]() |

---

## Fine-tuning Concepts

### Base Model
The pre-trained checkpoint (e.g., `Qwen3-TTS-12Hz-1.7B-Base`) used as the starting point for SFT [finetuning/README.md:1-1](). It contains the `speaker_encoder` which is used to extract embeddings during training but is often dropped in the final `CustomVoice` deployment [finetuning/sft_12hz.py:150-153]().

### CustomVoice Model
A model variant that has been fine-tuned or configured with specific `spk_id` mappings in its `config.json` [finetuning/sft_12hz.py:134-142]().

### Audio Code Extraction
The process of using the `Qwen3TTSTokenizer` to convert training WAV files into the `audio_codes` required for the LM loss calculation [finetuning/prepare_data.py:49-52]().

### Data Flow: Fine-tuning Pipeline
This diagram bridges the training data concepts to the specific training script entities.

**Diagram: Training Data to Code Entity Space (Fine-tuning)**
```mermaid
graph TD
    subgraph "Natural Language / Data Space"
        J["train_raw.jsonl (Text + Path)"]
        K["Reference Audio (WAV)"]
    end

    subgraph "Preparation (prepare_data.py)"
        L["Qwen3TTSTokenizer.encode()"]
        M["train_with_codes.jsonl"]
    end

    subgraph "Training (sft_12hz.py)"
        N["TTSDataset"]
        O["Qwen3TTSModel.model.speaker_encoder"]
        P["Qwen3TTSTalker (model.talker)"]
        Q["sub_talker_loss"]
    end

    J --> L
    L --> M
    M --> N
    K --> O
    N -->|"codec_ids"| P
    O -->|"target_speaker_embedding"| P
    P -->|"hidden_states"| Q
```
Sources: [finetuning/prepare_data.py:32-52](), [finetuning/sft_12hz.py:82-113]()

---

## Technical Abbreviations in Code

*   **`spk_id`**: Speaker Identifier. An integer index in the embedding lookup table representing a specific voice [finetuning/sft_12hz.py:136-138]().
*   **`ref_audio`**: Reference Audio. The audio clip used to provide the target timbre for cloning or training [finetuning/README.md:18-18]().
*   **`codec_0_labels`**: The ground-truth tokens for the first codebook, used as targets for the Talker LM cross-entropy loss [finetuning/sft_12hz.py:79-79]().
*   **`attn_implementation`**: Configuration for the attention mechanism, typically set to `flash_attention_2` for performance [qwen_tts/inference/qwen3_tts_model.py:103-103]().

Sources:
*   [README.md:1-90]()
*   [qwen_tts/core/models/modeling_qwen3_tts.py:1-177]()
*   [qwen_tts/core/tokenizer_12hz/modeling_qwen3_tts_tokenizer_v2.py:15-185]()
*   [qwen_tts/core/tokenizer_25hz/modeling_qwen3_tts_tokenizer_v1.py:15-207]()
*   [qwen_tts/inference/qwen3_tts_model.py:1-190]()
*   [finetuning/sft_12hz.py:1-160]()
*   [finetuning/prepare_data.py:1-72]()
*   [finetuning/README.md:1-121]()