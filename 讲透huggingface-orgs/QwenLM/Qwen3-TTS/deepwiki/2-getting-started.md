<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-TTS · page 2 Getting Started · fetched 2026-11-18 -->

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

