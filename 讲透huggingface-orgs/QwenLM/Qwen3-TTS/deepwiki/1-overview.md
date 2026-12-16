<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-TTS · page 1 Overview · fetched 2026-11-18 -->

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

