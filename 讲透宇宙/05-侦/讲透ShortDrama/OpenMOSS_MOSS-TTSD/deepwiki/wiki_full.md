# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE
- README.md
- README_zh.md
- asset/moss_tts_family.jpeg
- asset/ttsd.png

</details>



## Introduction

MOSS-TTSD (Text to Spoken Dialogue) is an open-source multi-speaker dialogue synthesis system designed to transform dialogue scripts into natural, expressive conversational speech. Unlike traditional single-speaker TTS systems, MOSS-TTSD focuses on the rhythm, emotional nuances, and identity maintenance of multi-party interactions.

The system is built on the **MossTTSDelay** architecture, utilizing a large language model backbone (Qwen-based) extended with multi-channel speech generation capabilities. It integrates with the **MOSS-Audio-Tokenizer** (XY-Tokenizer), a neural audio codec operating at 32kHz with a 12.5Hz token rate.

The current version **v1.0** introduces extreme long-context modeling (up to 60 minutes) and expanded multilingual support for over 20 languages.

Sources: [README.md:22-37](), [README.md:49-50](), [README.md:63-73]()

## Key Capabilities

MOSS-TTSD provides specialized features for professional-grade long-form content creation:

*   **Multi-Speaker Dialogue Synthesis**: Supports 1 to 5 speakers with flexible control using `[S1]` through `[S5]` speaker tags, handling natural turn-taking and persona maintenance.
*   **Extreme Long-Context Modeling**: Architected for stability over long durations, supporting up to **60 minutes** of coherent audio in a single session.
*   **Zero-Shot Voice Cloning**: State-of-the-art cloning requiring only short (10-20s) reference audio to replicate a speaker's identity.
*   **Multilingual Support**: Robust performance across 20+ languages including Chinese, English, Japanese, Korean, and various European languages.
*   **Diverse Scenario Adaptation**: Optimized for AI podcasts, sports/esports commentary, audiobooks, dubbing, and crosstalk.

For detailed capability descriptions, see [Key Features and Capabilities](#1.3).

Sources: [README.md:39-44](), [README.md:63-73](), [README.md:91-92]()

## System Architecture

The MOSS-TTSD system follows a modular design that bridges Natural Language Processing with neural audio synthesis.

### High-Level Components

**Natural Language to Code Entity Mapping**
```mermaid
graph TB
    subgraph "Interface Layer"
        CLI["inference.py<br/>Local Batch Processor"]
        WebUI["gradio_demo.py<br/>Web Interface"]
        Podcast["Podever/podcast_generate.py<br/>Pipeline"]
        API["use_api.py<br/>SiliconFlow Client"]
    end
    
    subgraph "Processing & Orchestration"
        Processor["MossTTSDelayWithCodecProcessor<br/>transformers-compatible processor"]
        GenUtils["generation_utils.py<br/>run_infer_batch()<br/>prepare_sample()"]
    end
    
    subgraph "Model Core"
        MainModel["MossTTSDelay<br/>modeling_moss_tts_delay.py"]
        Codec["MOSS-Audio-Tokenizer<br/>XY_Tokenizer/modeling_xy_tokenizer.py"]
    end

    CLI --> GenUtils
    WebUI --> GenUtils
    GenUtils --> Processor
    Processor --> MainModel
    Processor --> Codec
    MainModel --> Codec
```

### Core Architecture Entities

The system relies on several critical classes and modules to function:

| Component | Code Entity | Role |
| :--- | :--- | :--- |
| **Dialogue Model** | `MossTTSDelay` | The 8B parameter backbone that predicts multi-channel audio tokens based on text and reference prompts. |
| **Audio Codec** | `XY_Tokenizer` | Compresses raw 32kHz audio into discrete tokens and reconstructs waveforms via a Vocos vocoder. |
| **Unified Processor** | `MossTTSDelayWithCodecProcessor` | Manages text tokenization, audio feature extraction, and formatting for the model. |
| **Batch Utility** | `run_infer_batch` | Orchestrates the inference loop, handling text normalization and prompt-augmented decoding. |

For a deep dive into the internal mechanics, see [System Architecture](#1.2).

Sources: [README.md:99-122](), [README.md:165-167](), [README.md:267-270]()

## Code Entity Space: Data Flow

The following diagram illustrates how data flows through specific code entities during a standard inference session.

**Inference Data Flow**
```mermaid
flowchart LR
    Input["JSONL/Text Input"] --> Norm["normalize_text()"]
    RefWav["Reference WAV"] --> Proc["MossTTSDelayWithCodecProcessor"]
    
    subgraph "Model Space"
        Proc --> Enc["audio_tokenizer.encode()"]
        Norm --> LM["MossTTSDelay.generate()"]
        Enc --> LM
    end
    
    LM --> Dec["audio_tokenizer.decode()"]
    Dec --> Output["32kHz Audio Output"]
```

Sources: [README.md:148-185](), [README.md:200-210]()

## Getting Started

To begin using MOSS-TTSD, users typically follow a **continuation** workflow:
1.  Provide reference audio for each speaker.
2.  Provide transcripts of the reference audio as a prefix.
3.  Provide the dialogue script to be synthesized.

The `AutoProcessor` and `AutoModel` classes from the `transformers` library are the primary entry points for loading the model from the HuggingFace Hub.

*   **Model Hub**: `OpenMOSS-Team/MOSS-TTSD-v1.0`
*   **Codec Hub**: `OpenMOSS-Team/MOSS-Audio-Tokenizer`

For installation steps and basic code examples, see [Getting Started](#1.1).

Sources: [README.md:89-122]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- asset/reference_02_s1.wav
- asset/reference_02_s2.wav
- requirements.txt

</details>



This page guides you through installing MOSS-TTSD, downloading required model weights (v1.0), and running your first inference using the `AutoProcessor` and `AutoModel` interfaces. MOSS-TTSD v1.0 represents a significant milestone, supporting up to 60-minute single-session context and multi-party interactions with up to 5 speakers.

## Prerequisites and System Requirements

MOSS-TTSD requires a modern Python environment and sufficient VRAM for long-form generation.

- **Python**: 3.10+ (3.12 recommended) [README.md:14](), [README.md:82]()
- **PyTorch**: 2.0+ (2.9.1+cu128 recommended) [README.md:15](), [requirements.txt:1]()
- **GPU**: NVIDIA GPU with CUDA support (strongly recommended for performance).
- **Transformers**: 5.0.0 [requirements.txt:3]()

### Hardware and VRAM Scaling
The memory requirement scales with the generation length. For the 8B parameter v1.0 model, VRAM usage follows a linear relationship relative to the context length.

| Audio Duration | VRAM Required (approx) |
|----------------|------------------------|
| 120s           | ~6.1 GB                |
| 600s           | ~6.9 GB                |
| 1200s          | ~8.0 GB                |
| 3600s (60m)    | ~12.1 GB               |

Sources: [README.md:41](), [README.md:49]()

## Installation Workflow

The following diagram illustrates the setup process from environment creation to model acquisition.

```mermaid
graph TD
    Start["Start Setup"] --> Conda["conda create -n moss_ttsd python=3.12"]
    Conda --> Activate["conda activate moss_ttsd"]
    Activate --> PipReqs["pip install -r requirements.txt"]
    PipReqs --> FlashAttn["pip install flash-attn"]
    
    subgraph "HuggingFace Model Hub"
        M1["OpenMOSS-Team/MOSS-TTSD-v1.0"]
        M2["OpenMOSS-Team/MOSS-Audio-Tokenizer"]
    end
    
    FlashAttn --> Download["AutoProcessor/AutoModel Load"]
    M1 -.-> Download
    M2 -.-> Download
    Download --> Inference["First Inference Run"]

    style M1 stroke-dasharray: 5 5
    style M2 stroke-dasharray: 5 5
```
**Sources:** [README.md:81-85](), [README.md:101-102]()

### Step 1: Environment Setup
Using `conda` is the recommended way to manage dependencies.

```bash
conda create -n moss_ttsd python=3.12 -y && conda activate moss_ttsd
pip install -r requirements.txt
pip install flash-attn
```
Sources: [README.md:82-84]()

## Running Your First Inference

MOSS-TTSD uses a **continuation** workflow. You provide reference audio for each speaker and their transcripts as a prefix; the model then continues the dialogue in those identities.

### Code Implementation (AutoModel/AutoProcessor)

The following example demonstrates how to use the high-level API to generate dialogue.

```python
import torch
import soundfile as sf
from transformers import AutoModel, AutoProcessor

# Model Identifiers
model_id = "OpenMOSS-Team/MOSS-TTSD-v1.0"
codec_id = "OpenMOSS-Team/MOSS-Audio-Tokenizer"

device = "cuda" if torch.cuda.is_available() else "cpu"
dtype = torch.bfloat16 if device == "cuda" else torch.float32

# 1. Initialize Processor and Model
processor = AutoProcessor.from_pretrained(
    model_id, 
    trust_remote_code=True, 
    codec_path=codec_id
)
model = AutoModel.from_pretrained(
    model_id, 
    trust_remote_code=True, 
    torch_dtype=dtype
).to(device)

# 2. Prepare Dialogue Input
# Format: [S1]Text...[S2]Text...
text = "[S1]Hello, how are you today?[S2]I'm doing great! Ready to record this podcast?"

# 3. Reference Audio (Voice Cloning)
# Map speaker tags to local wav files
prompt_audios = {
    "S1": "path/to/speaker1_ref.wav",
    "S2": "path/to/speaker2_ref.wav"
}
prompt_texts = {
    "S1": "The transcript of speaker 1 reference audio.",
    "S2": "The transcript of speaker 2 reference audio."
}

# 4. Processing and Generation
inputs = processor(
    text=text,
    prompt_audios=prompt_audios,
    prompt_texts=prompt_texts,
    return_tensors="pt",
).to(device)

with torch.no_grad():
    outputs = model.generate(**inputs, max_new_tokens=2048)

# 5. Save Output
audio_wav = processor.decode(outputs[0])
sf.write("output_dialogue.wav", audio_wav, 32000)
```
Sources: [README.md:91-119]()

## System Architecture Overview

The MOSS-TTSD system bridges the gap between text (Natural Language Space) and discrete audio tokens (Code Entity Space) using a multi-channel delay-pattern architecture.

```mermaid
sequenceDiagram
    participant U as User Script
    participant P as AutoProcessor
    participant M as MossTTSDelay (8B)
    participant C as MOSS-Audio-Tokenizer (Codec)
    participant V as Vocos Vocoder

    U->>P: Text + Ref Audio
    P->>C: encode_audios_from_wav()
    C-->>P: Acoustic Tokens (Codebooks)
    P->>M: Prepare Tensors (Text + Tokens)
    M->>M: Generate Delay-Pattern Tokens
    M-->>P: Predicted Audio Tokens
    P->>C: detokenize()
    C->>V: Decode to Waveform
    V-->>U: 32kHz Audio Output
```
**Data Flow and Code Entities**:
1. The `AutoProcessor` coordinates the `MOSS-Audio-Tokenizer` (codec) and text normalization.
2. `encode_audios_from_wav` converts reference audio into discrete tokens across multiple codebooks.
3. `MossTTSDelay` (the 8B LLM) predicts the next sequence of audio tokens based on the text and reference prompt.
4. The `Vocos` vocoder within the codec transforms predicted tokens back into high-fidelity 32kHz waveforms.

Sources: [README.md:34-43](), [README.md:106-119]()

## Supported Speaker Tags

MOSS-TTSD v1.0 supports up to 5 speakers in a single session. Use the following tags in your dialogue scripts:

| Tag | Speaker Role | Use Case |
|-----|--------------|----------|
| `[S1]` | Speaker 1 | Primary host / narrator |
| `[S2]` | Speaker 2 | Co-host / guest |
| `[S3]`-`[S5]` | Speakers 3-5 | Additional participants for panel discussions |

**Text Normalization**: It is recommended to use the `normalize_text` utility (often handled internally by the processor) to handle numbers, punctuation, and special tokens like `[laugh]` or `[笑]`.

Sources: [README.md:40](), [README.md:49]()

## Key Command Line Tools

For batch processing or rapid testing, the repository provides several scripts:

| Script | Purpose |
|--------|---------|
| `inference.py` | Local batch inference using JSONL input files. |
| `gradio_demo.py` | Web-based UI for interactive testing and voice cloning. |
| `use_api.py` | High-concurrency generation via SiliconFlow API. |
| `request_sglang_generation.py` | Ultra-fast inference using the SGLang engine (up to 16x speedup). |

Sources: [README.md:47-57]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- scripts/fuse_moss_tts_delay_with_codec.py
- scripts/processing_moss_tts_delay_with_codec.py

</details>



This document provides a technical overview of the MOSS-TTSD v1.0 architecture. MOSS-TTSD has transitioned from the v0.7 `Asteroid` architecture to a more robust, long-context dialogue generation system based on the **MossTTSDelay** model and the **MOSS-Audio-Tokenizer** (XY-Tokenizer).

## High-Level System Overview

The MOSS-TTSD system is structured into four primary layers: the application layer (interfaces), the processing layer (tokenization and normalization), the core model layer (MossTTSDelay), and the synthesis layer (audio reconstruction).

### v1.0 System Components

```mermaid
graph TB
    subgraph "Application Layer"
        CLI["inference.py<br/>Local Batch"]
        WEB["gradio_demo.py<br/>Web UI"]
        SGL["SGLang Server<br/>Accelerated Inference"]
        POD["podcast_generate.py<br/>Pipeline"]
    end
    
    subgraph "Processing Layer"
        PROC["MossTTSDelayWithCodecProcessor<br/>scripts/processing_moss_tts_delay_with_codec.py"]
        NORM["normalize_text()<br/>generation_utils.py"]
        GEN_UTILS["generation_utils.py<br/>Batch & IO Utils"]
    end
    
    subgraph "Core Model Layer"
        MOSS_MODEL["MossTTSDelay<br/>(8B Qwen3 Backbone)"]
        FUSED_MODEL["Fused Model<br/>(MossTTSDelay + Codec)"]
    end
    
    subgraph "Audio Codec (XY-Tokenizer)"
        ENC["OmniAudioEncoder<br/>Waveform to Tokens"]
        DEC["Vocos / OmniAudioDecoder<br/>Tokens to Waveform"]
    end
    
    CLI --> GEN_UTILS
    WEB --> GEN_UTILS
    SGL --> PROC
    POD --> GEN_UTILS
    
    GEN_UTILS --> PROC
    PROC --> NORM
    PROC --> ENC
    
    PROC --> MOSS_MODEL
    MOSS_MODEL --> DEC
    
    FUSED_MODEL -.-> SGL
```

**Sources:** [README.md:29-57](), [scripts/fuse_moss_tts_delay_with_codec.py:18-29](), [scripts/processing_moss_tts_delay_with_codec.py:14-36](), [generation_utils.py:1-24]()

## Core Model: MossTTSDelay

The core of MOSS-TTSD v1.0 is the `MossTTSDelay` model. Unlike traditional TTS, it utilizes a **delay-pattern** multi-codebook generation strategy. This allows the model to predict multiple levels of audio tokens (codebooks) with a temporal offset, significantly improving the stability of long-form generation (up to 60 minutes).

### Multi-Channel Architecture

The model operates on a multi-channel token space. Channel 0 contains interleaved text tokens and primary audio tokens, while Channels 1-N (where N is typically 7 or 31) contain subsequent audio codebook levels.

| Component | Code Entity | Description |
|-----------|-------------|-------------|
| **Backbone** | `language_model` | Qwen3-based LLM foundation. |
| **Heads** | `lm_heads` | `ModuleList` of linear layers for each codebook. |
| **Embeddings** | `embedding_list` | `ModuleList` of embeddings for multi-channel tokens. |
| **Processor** | `MossTTSDelayWithCodecProcessor` | Handles text/audio normalization and tokenization. |

**Sources:** [scripts/fuse_moss_tts_delay_with_codec.py:18-20](), [scripts/processing_moss_tts_delay_with_codec.py:14-80](), [README.md:39-44]()

## Processor and Tokenization

The `MossTTSDelayWithCodecProcessor` serves as the unified interface for preparing inputs. It encapsulates both the text tokenizer and the audio codec logic.

### MossTTSDelayWithCodecProcessor Data Flow

```mermaid
graph LR
    subgraph "Input Preparation"
        TEXT["Raw Text"]
        AUDIO["Reference Audio<br/>(Numpy Array)"]
    end

    subgraph "Processor Logic"
        direction TB
        NORM_T["_normalize_text_input()"]
        NORM_A["_normalize_audios()"]
        BUILD["_build_continuation_feature()"]
        UNIFY["_get_unified_codes()"]
    end

    subgraph "Output Feature"
        IDS["input_ids"]
        FEAT["audio_features"]
        MASK["feature_attention_mask"]
    end

    TEXT --> NORM_T
    AUDIO --> NORM_A
    NORM_A --> BUILD
    NORM_T --> UNIFY
    BUILD --> UNIFY
    
    UNIFY --> IDS
    NORM_A --> FEAT
    NORM_A --> MASK
```

**Sources:** [scripts/processing_moss_tts_delay_with_codec.py:82-125](), [scripts/processing_moss_tts_delay_with_codec.py:127-149](), [scripts/processing_moss_tts_delay_with_codec.py:150-178]()

## Inference Modes and Model Fusion

MOSS-TTSD v1.0 introduces a significant architecture shift for deployment, particularly for **SGLang** acceleration.

### Model Fusion for SGLang
To achieve up to 16x acceleration, the model and codec are fused into a single entity. The script `fuse_moss_tts_delay_with_codec.py` performs the following:
1.  **Prefix Mapping**: Maps `language_model.*` to `model.*` and `codec_model.*` to the fused structure. [scripts/fuse_moss_tts_delay_with_codec.py:18-20]()
2.  **Configuration Merging**: Combines the LLM and Codec configurations into a single `config.json`. [scripts/fuse_moss_tts_delay_with_codec.py:270-305]()
3.  **Processor Injection**: Packages `MossTTSDelayWithCodecProcessor` as the default processor for the fused model. [scripts/fuse_moss_tts_delay_with_codec.py:24-29]()

### Inference Comparison

| Mode | Entry Point | Backend | Best For |
|------|-------------|---------|----------|
| **Local Batch** | `inference.py` | PyTorch / `generation_utils.py` | Research, small batches, local dev. |
| **Streaming** | `streamer.py` | `AudioIteratorStreamer` | Low-latency applications, real-time UI. |
| **SGLang** | `request_sglang_generation.py` | SGLang Runtime | High-throughput production, long-form audio. |
| **API** | `use_api.py` | SiliconFlow API | Serverless integration. |

**Sources:** [README.md:47-57](), [scripts/fuse_moss_tts_delay_with_codec.py:1-50](), [generation_utils.py:340-350]()

## Generation Pipeline (v1.0 Workflow)

The standard generation workflow utilizes a "continuation" strategy. The model does not just "read" text; it continues the acoustic context provided by reference audio.

```mermaid
sequenceDiagram
    participant U as User / JSONL
    participant G as generation_utils.py
    participant P as MossTTSDelayWithCodecProcessor
    participant M as MossTTSDelay (Model)
    participant C as MOSS-Audio-Tokenizer (Codec)

    U->>G: Provide Text + Reference Audio
    G->>P: Call __call__(text, audios)
    P->>C: Encode Reference Audio
    C-->>P: Audio Tokens
    P->>P: Normalize Text & Insert [S1-S5] Tags
    P-->>G: BatchFeature (input_ids, audio_features)
    G->>M: model.generate()
    M->>M: Delay-Pattern Multi-Codebook Prediction
    M-->>G: Generated Tokens
    G->>C: Decode Generated Tokens
    C-->>U: Final 32kHz Waveform
```

**Sources:** [README.md:89-115](), [scripts/processing_moss_tts_delay_with_codec.py:82-125](), [generation_utils.py:340-477]()

---

# Page: Key Features and Capabilities

# Key Features and Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- README_zh.md
- asset/VS_Open-Source_Models.jpg
- asset/VS_Proprietary_Models.png

</details>



## Purpose and Scope

This page documents the distinctive features and capabilities that define MOSS-TTSD as a text-to-spoken dialogue synthesis system. It covers the technical implementation of zero-shot multi-speaker voice cloning, extreme long-form generation, multilingual support across 20+ languages, and diverse scenario adaptation. For architectural details of the core model, see [MossTTSDelay Model](#4). For practical usage instructions, see [Inference and Generation](#2).

---

## Zero-Shot Multi-Speaker Voice Cloning

MOSS-TTSD v1.0 expands zero-shot capabilities to support up to **5 speakers** simultaneously, requiring only 10-20 seconds of reference audio per speaker [README.md:39-43](). The system uses speaker tags `[S1]` through `[S5]` to control dialogue turns and maintain identity consistency [README.md:128-144]().

### Voice Cloning Flow

The system processes input through the `AutoProcessor`, which handles audio encoding via the `MOSS-Audio-Tokenizer` and text preparation for the `MossTTSDelay` model [README.md:106-122]().

```mermaid
flowchart TB
    Input["Input Dialogue Script\n(with [S1]-[S5] tags)"]
    RefAudios["Reference Audios\n(Speaker 1 to 5)"]
    
    subgraph "Processor Pipeline [MossTTSDelayWithCodecProcessor]"
        LoadAudio["sf.read() & resample()\nREADME.md:148-161"]
        EncodeRef["encode_audios_from_wav()\nREADME.md:165"]
        BuildMsg["build_user_message()\nREADME.md:173-176"]
    end
    
    subgraph "MOSS-Audio-Tokenizer (XY-Tokenizer)"
        Enc["inference_tokenize()\n32kHz high-quality encoding"]
        RVQ["ResidualVQ\nn_vq=8 channels @ 12.5Hz"]
    end
    
    subgraph "MossTTSDelay Generation"
        LM["Qwen-based Language Model\n8B Parameters"]
        MultiChannel["Multi-channel Delay Pattern\n(Text + 8 Audio Codebooks)"]
        Sample["Sampling with temperature/top_p\nREADME.md:214"]
    end
    
    Input --> BuildMsg
    RefAudios --> LoadAudio
    LoadAudio --> Enc
    Enc --> RVQ
    RVQ --> EncodeRef
    EncodeRef --> BuildMsg
    BuildMsg --> LM
    LM --> MultiChannel
    MultiChannel --> Sample
    Sample --> Output["Generated 32kHz Dialogue"]
```

**Sources:** [README.md:106-180](), [README.md:39-43]()

### Multi-Speaker Control Implementation

The model maintains distinct speaker personas by prepending encoded reference tokens to the generation sequence. The `[S1]-[S5]` tags act as semantic anchors within the text stream to trigger identity-specific acoustic features [README.md:39-40]().

| Tag | Usage | Identity Source |
|---|---|---|
| `[S1]` | Speaker 1 | `prompt_audio_speaker1` or index 0 in reference list |
| `[S2]` | Speaker 2 | `prompt_audio_speaker2` or index 1 in reference list |
| `[S3]-[S5]` | Speakers 3-5 | Indices 2-4 in reference list |

**Sources:** [README.md:128-144](), [README.md:165-176]()

---

## Extreme Long-Context Modeling

A core highlight of MOSS-TTSD v1.0 is the ability to generate up to **60 minutes** of coherent audio in a single session [README.md:41-41](). This is a significant expansion from v0.7 (1700s) and v0.5 (960s) [README.md:49-56]().

### Efficiency and Tokenization

The system achieves this long-form stability through a low-bitrate "delay-pattern" architecture and the `MOSS-Audio-Tokenizer` [README.md:41-41]().

| Metric | Value | Technical Detail |
|---|---|---|
| **Max Duration** | 60 Minutes | Single-session context support [README.md:49]() |
| **Sample Rate** | 32 kHz | High-fidelity output via Vocos vocoder [README.md:52]() |
| **Token Rate** | 12.5 Hz | Downsampled from 50Hz to 12.5Hz for efficiency |
| **Codebooks** | 8 | Residual Vector Quantization (RVQ) channels |

### Resource Requirements for Long Generation

VRAM usage scales with the context length. For v1.0, 60-minute generation typically requires hardware with significant memory (e.g., A100/H100) or optimized inference backends like SGLang [README.md:47-51]().

**Sources:** [README.md:41-56](), [README.md:490-500]()

---

## Multilingual Support

MOSS-TTSD supports **20 languages** with robust cross-lingual performance, allowing for zero-shot cloning where the reference language differs from the target language [README.md:43-43]().

### Supported Languages Table

| Code | Language | Code | Language | Code | Language |
|---|---|---|---|---|---|
| `zh` | Chinese | `en` | English | `de` | German |
| `es` | Spanish | `fr` | French | `ja` | Japanese |
| `it` | Italian | `he` | Hebrew | `ko` | Korean |
| `ru` | Russian | `fa` | Persian | `ar` | Arabic |
| `pl` | Polish | `pt` | Portuguese | `cs` | Czech |
| `da` | Danish | `sv` | Swedish | `hu` | Hungarian |
| `el` | Greek | `tr` | Turkish | | |

**Sources:** [README.md:63-73]()

### Multilingual Processing

Text is processed using a unified `AutoProcessor` that handles normalization across different scripts. The underlying `MossTTSDelay` model is trained on a massive multilingual corpus to ensure natural prosody and rhythm across these 20 languages [README.md:43]().

---

## Diverse Scenario Adaptation

Unlike traditional TTS systems optimized for flat reading (monologues), MOSS-TTSD is fine-tuned for high-variability conversational scenarios [README.md:39-42]().

### Key Adaptation Scenarios

1.  **AI Podcasts**: Optimized for natural turn-taking and conversational fillers. Supported by the `Podever` pipeline [README.md:57]().
2.  **Audiobooks & Dubbing**: Maintains character consistency over long chapters (up to 60 mins) [README.md:41-42]().
3.  **Sports/Esports Commentary**: Capable of handling the dynamic rhythm and spontaneous energy of live events [README.md:42]().
4.  **Crosstalk & Entertainment**: Handles overlapping speech patterns and expressive emotional nuances [README.md:35-42]().

### Scenario Implementation Mapping

```mermaid
graph LR
    subgraph "Content Source"
        URL["Web URL"]
        PDF["PDF Document"]
        TXT["Long Text"]
    end

    subgraph "Podever Pipeline [podcast_generate.py]"
        LLM["LLM Script Generation\n(Gemini/GPT)"]
        SpeakerAssign["Speaker Tagging\n[S1]-[S5]"]
    end

    subgraph "MOSS-TTSD Core"
        Inference["MossTTSDelay Inference\n(Batch/Streaming/SGLang)"]
        ScenarioOpt["Scenario-specific Prosody\n(Podcast/Commentary/Drama)"]
    end

    URL --> LLM
    PDF --> LLM
    TXT --> LLM
    LLM --> SpeakerAssign
    SpeakerAssign --> Inference
    Inference --> ScenarioOpt
    ScenarioOpt --> Output["Final Produced Audio"]
```

**Sources:** [README.md:34-43](), [README.md:57]()

---

## Inference and Acceleration Modes

MOSS-TTSD provides multiple ways to deploy these capabilities, ranging from local research to high-throughput production [README.md:47-56]().

| Mode | Implementation | Key Capability |
|---|---|---|
| **Local Batch** | `inference.py` | Standard processing for JSONL scripts [README.md:214]() |
| **Streaming** | `streamer.py` | Low-latency progressive generation [README.md:53]() |
| **SGLang** | `inference_sglang_server.py` | **16x acceleration** via CUDA graph and kernel fusion [README.md:51]() |
| **Web UI** | `gradio_demo.py` | Interactive multi-speaker testing [README.md:239]() |
| **Cloud API** | `use_api.py` | Integration via SiliconFlow API [README.md:54]() |

**Sources:** [README.md:47-56](), [README.md:490-510]()

---

# Page: Inference and Generation

# Inference and Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- generation_utils.py
- gradio_demo.py
- inference.py

</details>



This document provides an overview of the inference and generation capabilities in MOSS-TTSD. The system implements multiple execution paths optimized for different use cases, from local batch processing to real-time streaming and accelerated production deployments.

For detailed documentation of specific inference methods, see child pages: [Local Batch Inference](#2.1), [Streaming Inference](#2.2), [Web Interface](#2.3), [API Batch Processing](#2.4), [SGLang Accelerated Inference](#2.5), and [Generation Utilities and Core Processing](#2.6).

## Inference Execution Paths

MOSS-TTSD implements several distinct inference execution paths that share core generation logic but differ in orchestration, memory management, and output delivery.

**Inference Execution Paths Architecture**

```mermaid
graph TB
    subgraph "Path 1: Local Batch CLI"
        LocalEntry["inference.py"]
        LocalWorker["_worker_main()<br/>inference.py:115-179"]
        LocalLoad["_load_model_and_processor()<br/>inference.py:25-58"]
        LocalFlush["_flush_batch()<br/>inference.py:61-112"]
        LocalRun["run_infer_batch()<br/>generation_utils.py"]
    end
    
    subgraph "Path 2: Web UI"
        WebEntry["gradio_demo.py"]
        WebBackend["load_backend()<br/>gradio_demo.py:117-147"]
        WebInfer["generate_audio()<br/>gradio_demo.py"]
        WebRole["Role Audio Mode<br/>(Up to 5 speakers)"]
    end
    
    subgraph "Path 3: SGLang Accelerated"
        SGLEntry["request_sglang_generation.py"]
        SGLServer["SGLang Server<br/>--delay-pattern flag"]
        SGLFuse["Fused Model<br/>fuse_moss_tts_delay_with_codec.py"]
        SGLClient["MossTTSDelayWithCodecProcessor"]
    end
    
    subgraph "Shared Core Components"
        PrepSample["prepare_sample()<br/>generation_utils.py"]
        TextNorm["normalize_text()<br/>generation_utils.py:12-76"]
        JSONLReader["streaming_jsonl_reader()<br/>generation_utils.py:79-108"]
        Sampling["resolve_sampling_args()<br/>generation_utils.py:194-218"]
    end
    
    LocalEntry --> LocalWorker
    LocalWorker --> LocalLoad
    LocalWorker --> JSONLReader
    LocalWorker --> PrepSample
    LocalWorker --> LocalFlush
    LocalFlush --> LocalRun
    
    WebEntry --> WebBackend
    WebBackend --> WebInfer
    WebInfer --> WebRole
    
    SGLEntry --> SGLClient
    SGLClient --> SGLServer
    SGLServer --> SGLFuse
    
    PrepSample --> TextNorm
    LocalWorker --> Sampling
```

Sources: [inference.py:25-179](), [gradio_demo.py:117-147](), [generation_utils.py:12-218]()

### Path 1: Local Batch Inference
The `inference.py` CLI tool is designed for high-throughput local generation. It supports multi-GPU distribution via `mp.spawn` [inference.py:228-238]() and implements an error-resilient batching strategy. If a batch fails, the system automatically falls back to per-sample inference to ensure maximum completion rates [inference.py:90-112]().
For details, see [Local Batch Inference](#2.1).

### Path 2: Streaming Inference
The streaming system utilizes `AudioIteratorStreamer` to provide progressive audio generation. This path is optimized for reducing Time-to-First-Audio (TTFA) by yielding chunks of audio as tokens are generated, rather than waiting for the entire sequence to complete.
For details, see [Streaming Inference](#2.2).

### Path 3: Web Interface
The `gradio_demo.py` tool provides a user-friendly interface for single and multi-speaker generation. It includes a "Role Audio Mode" supporting up to 5 speakers [gradio_demo.py:26-27]() and manages backend selection for SDPA or Flash Attention based on hardware capabilities [gradio_demo.py:90-114]().
For details, see [Web Interface](#2.3).

### Path 4: SGLang Accelerated Inference
For production environments requiring maximum performance, MOSS-TTSD supports SGLang acceleration. This involves a model fusion step [fuse_moss_tts_delay_with_codec.py:1-20]() to combine the TTS model and codec into a single computational graph, enabling up to 16x faster inference.
For details, see [SGLang Accelerated Inference](#2.5).

## Core Generation Pipeline

All local inference methods rely on the core processing utilities defined in `generation_utils.py`. This pipeline handles the transition from raw text and audio inputs to the structured tokens required by the `MossTTSDelay` model.

**Core Generation Data Flow**

```mermaid
graph LR
    subgraph "Input Layer"
        RawJSONL["JSONL Input<br/>(text, prompt_audio)"]
        Reader["streaming_jsonl_reader()<br/>generation_utils.py:79"]
    end

    subgraph "Preprocessing"
        Norm["normalize_text()<br/>generation_utils.py:12"]
        Prep["prepare_sample()<br/>generation_utils.py"]
        MergeTags["_merge_consecutive_speaker_tags()<br/>generation_utils.py:155"]
    end

    subgraph "Model Execution"
        BatchRun["run_infer_batch()<br/>generation_utils.py"]
        Model["MossTTSDelay Model<br/>(AutoModel)"]
        SamplingRes["resolve_sampling_args()<br/>generation_utils.py:194"]
    end

    subgraph "Output"
        WAV["Output WAV<br/>(32kHz)"]
        JSONL_Out["output.jsonl<br/>(metadata)"]
    end

    RawJSONL --> Reader
    Reader --> Prep
    Prep --> Norm
    Norm --> MergeTags
    MergeTags --> BatchRun
    BatchRun --> SamplingRes
    SamplingRes --> Model
    Model --> WAV
    Model --> JSONL_Out
```

Sources: [generation_utils.py:12-218](), [inference.py:132-178]()

### Text Normalization and Speaker Tagging
The system employs a rigorous text normalization pipeline [generation_utils.py:12-76]() that:
- Standardizes speaker tags (e.g., `[1]` to `[S1]`).
- Removes decorative characters and standardizes punctuation.
- Converts laughter patterns into special tokens like `[笑]` or `[laugh]`.
- Merges consecutive text segments belonging to the same speaker to optimize context [generation_utils.py:155-176]().

### Sampling and Configuration
Inference parameters are resolved through a priority chain [generation_utils.py:194-218]():
1. CLI arguments (highest priority).
2. `generation_config.json` found in the model directory.
3. Hardcoded fallbacks (e.g., `temperature=1.1`, `top_p=0.9`).

## Inference Method Comparison

| Method | Use Case | Performance | Hardware |
| :--- | :--- | :--- | :--- |
| **Local Batch** | Large-scale offline generation | High (Multi-GPU) | Local GPU (8GB+ VRAM) |
| **Streaming** | Real-time / Interactive | Low Latency | Local GPU |
| **Web UI** | Prototyping / Demos | Moderate | Local GPU |
| **SGLang** | Production / API Services | Extreme (16x) | Linux + NVIDIA GPU |
| **API Batch** | Cloud-based processing | Scalable | Network Access |

## Performance and Resource Requirements

- **VRAM**: The v1.0 architecture is optimized for long-form generation. Memory usage scales with context length, but the base model (8B parameters) requires approximately 16GB VRAM for comfortable inference of medium-length dialogues in `bf16` precision.
- **Attention Backend**: The system automatically detects and uses the most efficient attention implementation [gradio_demo.py:90-114](). `flash_attention_2` is preferred for speed, while `sdpa` serves as a robust fallback for various GPU architectures.
- **Audio Quality**: All inference paths target 32kHz output, reconstructed via the `MOSS-Audio-Tokenizer` [gradio_demo.py:23]().

Sources: [gradio_demo.py:22-25](), [gradio_demo.py:90-114](), [inference.py:21-22]()

---

# Page: Local Batch Inference

# Local Batch Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- generation_utils.py
- inference.py

</details>



This page documents `inference.py`, the primary command line tool for local batch audio generation in MOSS-TTSD v1.0. This script processes multiple dialogue items from JSONL input files and generates complete audio outputs. It features multi-GPU distribution via `torch.multiprocessing`, error resilience with per-sample fallback, and support for various inference modes including zero-shot voice cloning.

## Overview

The `inference.py` script provides high-throughput local batch inference. It leverages `AutoProcessor` and `AutoModel` from the `transformers` library to load the 8B parameter `MossTTSDelay` model and the `MOSS-Audio-Tokenizer` (codec). Unlike the streaming interface, this tool is designed for offline processing where audio is generated in full before being saved to disk.

**Key Characteristics:**
- **Multi-GPU Support**: Uses `mp.spawn` to distribute JSONL lines across available GPUs [inference.py:115-130]().
- **Error Resilience**: If a batch fails during generation, the script automatically falls back to processing each sample in that batch individually to isolate and skip problematic inputs [inference.py:90-112]().
- **Flexible Modes**: Supports `generation`, `continuation`, `voice_clone`, and `voice_clone_and_continuation` [inference.py:188-197]().
- **Advanced Text Normalization**: Optional cleanup of symbols, punctuation standardization, and merging of consecutive speaker tags [generation_utils.py:12-76]().

**Sources:** [inference.py:1-112](), [generation_utils.py:12-76]()

## Execution Pipeline

The execution flow starts with argument parsing, followed by multi-process spawning where each process (rank) handles a subset of the input JSONL file.

**Architecture Diagram: Local Batch Inference Execution Flow**

```mermaid
graph TD
    subgraph "Initialization"
        START["main()"] --> PARSE["_parse_args()"]
        PARSE --> SPAWN["mp.spawn(_worker_main)"]
    end

    subgraph "Worker Process (Per GPU Rank)"
        WORKER["_worker_main()"] --> LOAD["_load_model_and_processor()"]
        LOAD --> READER["streaming_jsonl_reader()"]
        READER --> PREP["prepare_sample()"]
        PREP --> BATCH_COLLECT["Collect Batch Data"]
        BATCH_COLLECT --> FLUSH["_flush_batch()"]
    end

    subgraph "Inference Logic"
        FLUSH --> INFER_BATCH["run_infer_batch()"]
        INFER_BATCH --> MODEL_GEN["model.generate()"]
        MODEL_GEN --> DETOK["processor.batch_decode()"]
        DETOK --> SAVE["torchaudio.save()"]
    end

    subgraph "Error Handling"
        INFER_BATCH -- "Exception" --> FALLBACK["Per-sample Fallback Loop"]
        FALLBACK --> INFER_SINGLE["run_infer_batch(batch_size=1)"]
    end

    SAVE --> JSONL_OUT["Write output_rank_N.jsonl"]
```

**Sources:** [inference.py:115-178](), [inference.py:61-112](), [generation_utils.py:79-108]()

## Command Line Parameters

The script accepts several parameters to control the model behavior and resource utilization.

### CLI Arguments Reference

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--model_path` | string | `OpenMOSS-Team/MOSS-TTSD-v1.0` | Path to the MossTTSDelay model [inference.py:183]() |
| `--codec_model_path` | string | `OpenMOSS-Team/MOSS-Audio-Tokenizer` | Path to the codec tokenizer [inference.py:22]() |
| `--save_dir` | string | (Required) | Directory for output WAVs and JSONL logs [inference.py:184]() |
| `--input_jsonl` | string | (Required) | Path to input tasks [inference.py:185]() |
| `--batch_size` | int | `1` | Number of samples per inference pass [inference.py:186]() |
| `--mode` | choice | `generation` | Options: `generation`, `continuation`, `voice_clone`, `voice_clone_and_continuation` [inference.py:188-197]() |
| `--text_normalize` | flag | `False` | Enable text symbol cleanup and tag merging [inference.py:204-208]() |

**Sources:** [inference.py:181-213]()

### Sampling Parameters
If not provided via CLI, these parameters fallback to values in the model's `generation_config.json`, or hardcoded defaults [generation_utils.py:194-217]().

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--max_new_tokens` | `8192` | Maximum length of generated audio tokens [generation_utils.py:196]() |
| `--temperature` | `1.1` | Sampling temperature [generation_utils.py:197]() |
| `--top_p` | `0.9` | Nucleus sampling threshold [generation_utils.py:198]() |
| `--repetition_penalty` | `1.1` | Penalty for repeating tokens [generation_utils.py:200]() |

**Sources:** [generation_utils.py:194-217]()

## Data Flow and Processing

The script uses a structured data flow to transform JSONL inputs into audio files.

### 1. JSONL Reading and Distribution
The `streaming_jsonl_reader` function implements a "round-robin" distribution logic. Each worker process (rank) only processes lines where `(line_no - 1) % world_size == rank` [generation_utils.py:95-96]().

### 2. Sample Preparation
`prepare_sample` performs the following steps:
- Resolves relative paths for reference audio using `base_path` [generation_utils.py:129-135]().
- Normalizes text if enabled, converting numeric tags like `[1]` to `[S1]` and cleaning punctuation [generation_utils.py:12-76]().
- Merges consecutive speaker tags (e.g., `[S1]Hello [S1]World` becomes `[S1]Hello World`) [generation_utils.py:155-177]().

### 3. Inference and Fallback Logic
The `_flush_batch` function attempts a batch inference. If the batch fails (often due to VRAM limits or sequence length issues), it enters a fallback loop [inference.py:90-112]().

**Code Entity Space: Batch Processing Logic**

```mermaid
graph LR
    subgraph "inference.py"
        WM["_worker_main"] -- "calls" --> FB["_flush_batch"]
        FB -- "calls" --> RIB["run_infer_batch"]
    end

    subgraph "generation_utils.py"
        RIB -- "calls" --> PS["prepare_sample"]
        RIB -- "calls" --> NT["normalize_text"]
        RIB -- "calls" --> MCT["_merge_consecutive_speaker_tags"]
    end

    subgraph "Transformers / Model"
        RIB -- "calls" --> GEN["model.generate"]
        RIB -- "calls" --> PROC["processor.batch_decode"]
    end
```

**Sources:** [inference.py:61-112](), [generation_utils.py:12-177]()

## Model Loading and Device Management

The `_load_model_and_processor` function manages hardware acceleration:
- **Precision**: Uses `torch.bfloat16` for CUDA devices and `torch.float32` for CPU [inference.py:26]().
- **Attention Backend**: Attempts to load with `flash_attention_2`. If unavailable, it falls back to `sdpa` (Scaled Dot Product Attention) [inference.py:45-55]().
- **Codec Initialization**: The `MOSS-Audio-Tokenizer` is loaded and moved to the same device as the main model [inference.py:33-35]().

**Sources:** [inference.py:25-58]()

## Output Handling

Generated audio is saved as WAV files in the directory specified by `--save_dir`. 
- **WAV Files**: Saved using `torchaudio.save`.
- **Rank-specific JSONL**: Each process writes its results to `output_rank_XXXXXX.jsonl` [inference.py:130]().
- **Merging**: After all processes finish, the main process merges these individual JSONL files into a single `output.jsonl` and removes the rank-specific temporary files [inference.py:236-241]().

**Sources:** [inference.py:125-132](), [inference.py:236-241]()

---

# Page: Streaming Inference

# Streaming Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- legacy/v0.7/README.md
- legacy/v0.7/streamer.py

</details>



Streaming inference in MOSS-TTSD allows for progressive audio generation, significantly reducing the Time-to-First-Audio (TTFA) by outputting audio chunks as tokens are generated by the model. This is primarily implemented through the `AudioIteratorStreamer` class in `legacy/v0.7/streamer.py`.

## Overview and Architecture

The streaming system utilizes a producer-consumer pattern. A background thread runs the model's `generate` method, which pushes tokens to the `AudioIteratorStreamer`. The streamer accumulates these tokens, and once enough are collected to form a meaningful audio segment, it decodes them into a waveform chunk.

### Streaming Component Relationship

The following diagram bridges the natural language concepts of streaming to the specific code entities in `streamer.py`.

```mermaid
graph TB
    subgraph "Producer (Generation Thread)"
        MODEL_GEN["model.generate()"]
        GEN_ARGS["generation_config"]
    end
    
    subgraph "Streamer Logic [AudioIteratorStreamer]"
        PUT["put(value)"]
        CACHE["token_cache"]
        DECODE_LOGIC["decode(last_chunk)"]
        A_QUEUE["audio_queue"]
    end
    
    subgraph "Codec Interface [XY_Tokenizer]"
        DETOK["inference_detokenize()"]
    end

    subgraph "Consumer (Main Thread)"
        LOOP["for audio in streamer:"]
        SAVE["torchaudio.save()"]
    end

    MODEL_GEN -- "pushes tokens" --> PUT
    PUT -- "stores in" --> CACHE
    CACHE -- "triggers" --> DECODE_LOGIC
    DECODE_LOGIC -- "requests waveform" --> DETOK
    DETOK -- "returns PCM" --> DECODE_LOGIC
    DECODE_LOGIC -- "enqueues" --> A_QUEUE
    A_QUEUE -- "yields to" --> LOOP
    LOOP --> SAVE
```
Sources: [legacy/v0.7/streamer.py:34-158](), [legacy/v0.7/streamer.py:210-221]()

## The AudioIteratorStreamer Class

The `AudioIteratorStreamer` extends `transformers.generation.streamers.BaseStreamer` [legacy/v0.7/streamer.py:34-34](). It manages a token buffer and interfaces with the `XY_Tokenizer` to produce audio.

### Key Configuration Parameters
The streamer uses hardcoded and dynamic parameters to manage chunking:

| Parameter | Value / Source | Description |
| :--- | :--- | :--- |
| `MAX_TOKEN_LENGTH` | `16384` | Maximum capacity of the token buffer [legacy/v0.7/streamer.py:36-36](). |
| `CHUNK_SIZE` | `30` | Target seconds of audio per chunk [legacy/v0.7/streamer.py:37-37](). |
| `OVERLAP_SECONDS` | `10` | Overlap duration to ensure smooth transitions [legacy/v0.7/streamer.py:38-38](). |
| `duration_code_length` | Calculated | Number of tokens required for 30s of audio [legacy/v0.7/streamer.py:55-57](). |
| `valid_code_length` | Calculated | Non-overlapping token length per chunk [legacy/v0.7/streamer.py:61-61](). |

Sources: [legacy/v0.7/streamer.py:36-67]()

### Data Flow: Token to Audio

The data flow within the streamer follows a strict sequence to handle the multi-channel delay-pattern tokens used by MOSS-TTSD.

```mermaid
flowchart TD
    subgraph "put() Method"
        IN_TOKEN["Incoming Token Tensor"]
        PROMPT_CHECK{"is_prompt?"}
        CACHE_APPEND["Append to token_cache"]
        CHUNK_CHECK{"Cache >= Chunk Threshold?"}
    end

    subgraph "decode() Method"
        EXTRACT["Extract tokens from cache"]
        OFFSET["Apply speech_offset to Channel 0"]
        PERMUTE["Permute to (C, 1, T)"]
        DETOKENIZE["spt.inference_detokenize"]
        TRIM["Trim valid_wav_length"]
        Q_PUT["audio_queue.put()"]
    end

    IN_TOKEN --> PROMPT_CHECK
    PROMPT_CHECK -- "No" --> CACHE_APPEND
    CACHE_APPEND --> CHUNK_CHECK
    CHUNK_CHECK -- "Yes" --> EXTRACT
    EXTRACT --> OFFSET
    OFFSET --> PERMUTE
    PERMUTE --> DETOKENIZE
    DETOKENIZE --> TRIM
    TRIM --> Q_PUT
```
Sources: [legacy/v0.7/streamer.py:83-112](), [legacy/v0.7/streamer.py:113-140]()

## Implementation Details

### Token Handling and Offsets
Because MOSS-TTSD uses a multi-codebook (multi-channel) approach, the streamer must handle tokens across all channels simultaneously.
- The `token_cache` is initialized with shape `(MAX_TOKEN_LENGTH, channels)` [legacy/v0.7/streamer.py:70-72]().
- During decoding, the `speech_offset` is subtracted from the first channel (Channel 0) to convert model tokens back into codec-space indices [legacy/v0.7/streamer.py:94-95]().

### Chunking and Overlap
To maintain audio continuity, the streamer uses an overlap mechanism:
- It decodes a full `CHUNK_SIZE` (30s) but only outputs the `valid_wav_length` (approx 20s) [legacy/v0.7/streamer.py:106-107]().
- The `decoded_idx` is then incremented by `valid_code_length`, effectively sliding the window forward while keeping the overlap for the next iteration [legacy/v0.7/streamer.py:111-111]().

### Threading Logic
The inference is launched in a separate thread using `threading.Thread` to prevent blocking the main loop that consumes the audio queue [legacy/v0.7/streamer.py:210-213]().

```python
# snippet from streamer.py
thread = Thread(target=model.generate, kwargs=generation_kwargs)
thread.start()

for i, audio in enumerate(streamer):
    # Process audio chunk immediately
    torchaudio.save(f"chunk_{i}.flac", audio, ...)
```
Sources: [legacy/v0.7/streamer.py:210-221](), [legacy/v0.7/streamer.py:299-308]()

## Usage

Streaming is executed via `streamer.py`. It requires a JSONL input and currently supports a batch size of 1 [legacy/v0.7/streamer.py:173-173]().

### Command Example
```bash
python streamer.py \
    --jsonl examples/examples.jsonl \
    --output_dir ./streaming_outputs \
    --dtype bf16 \
    --attn_implementation flash_attention_2
```
Sources: [legacy/v0.7/streamer.py:224-248]()

### Input Format
The streamer supports the standard MOSS-TTSD JSONL formats, including speaker tags (`[S1]`, `[S2]`) and reference audios for voice cloning [legacy/v0.7/streamer.py:180-199](). Text normalization is applied if `--use_normalize` is set [legacy/v0.7/streamer.py:192-193]().

Sources: [legacy/v0.7/streamer.py:180-209](), [legacy/v0.7/README.md:93-117]()

---

# Page: Web Interface

# Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- gradio_demo.py
- requirements.txt

</details>



The Web Interface provides an interactive Gradio-based application for MOSS-TTSD, supporting zero-shot voice cloning, multi-speaker dialogue generation (up to 5 speakers), and continuation mode. It serves as a user-friendly frontend to the underlying `MossTTSDelay` model and `MOSS-Audio-Tokenizer`.

## Interface Architecture

The interface is implemented in `gradio_demo.py` [gradio_demo.py:1-536](). It manages model loading via `AutoModel` and `AutoProcessor`, handles audio resampling, and orchestrates the generation pipeline.

### System Data Flow and Entity Mapping

The following diagram maps the logical UI components to the specific code entities and data structures in `gradio_demo.py`.

```mermaid
graph TB
    subgraph "UI Layer (Gradio)"
        input_text["dialogue_text (Textbox)"]
        speaker_select["speaker_count (Slider)"]
        ref_audio_rows["s1_audio ... s5_audio (Audio)"]
        gen_button["generate_button (Button)"]
    end

    subgraph "Logic Layer (gradio_demo.py)"
        load_backend_fn["load_backend()"]
        infer_fn["process_generation()"]
        resample_fn["_resample_wav()"]
        normalize_fn["normalize_text()"]
    end

    subgraph "Model Layer (Transformers/Torch)"
        processor["AutoProcessor (MOSS-TTSD-v1.0)"]
        model["AutoModel (MossTTSDelay)"]
        tokenizer["MOSS-Audio-Tokenizer"]
    end

    input_text --> normalize_fn
    ref_audio_rows --> resample_fn
    normalize_fn --> infer_fn
    resample_fn --> infer_fn
    gen_button --> infer_fn
    
    load_backend_fn --> processor
    load_backend_fn --> model
    infer_fn --> model
    infer_fn --> processor
```

**Sources:** [gradio_demo.py:118-147](), [gradio_demo.py:150-161](), [gradio_demo.py:180-213]()

## Key Features

### 1. Multi-Speaker Management
The UI supports 1 to 5 speakers [gradio_demo.py:26-27](). Users can dynamically adjust the `speaker_count` slider, which triggers a toggle function to show or hide the corresponding reference audio and prompt text inputs for each speaker [gradio_demo.py:441-456]().

### 2. Backend and SDPA Management
The interface automatically manages the Scaled Dot-Product Attention (SDPA) backend based on the available hardware and environment:
*   **FlashAttention-2:** Preferred if `flash_attn` is installed and the GPU is Ampere (major version >= 8) or newer [gradio_demo.py:99-107]().
*   **SDPA:** Standard CUDA fallback using PyTorch SDPA kernels [gradio_demo.py:110-111]().
*   **Eager:** CPU fallback [gradio_demo.py:114]().
*   **Backend Fix:** The UI explicitly disables the potentially unstable cuDNN SDPA backend while keeping others enabled [gradio_demo.py:16-20]().

**Sources:** [gradio_demo.py:90-114](), [gradio_demo.py:16-20]()

### 3. Voice-Clone Continuation Mode
The interface provides a "Continuation Mode" checkbox. When enabled, it treats the provided reference audio as the preceding context for the generation, allowing the model to continue the speech naturally from the reference point rather than just cloning the voice for new text [gradio_demo.py:277-278]().

## Generation Pipeline

The generation process follows a strict sequence of text normalization, audio preprocessing, and model inference.

```mermaid
graph LR
    subgraph "Input Processing"
        raw_text["Raw Text"] -- "normalize_text()" --> clean_text["Normalized Text"]
        raw_audio["Reference Audio"] -- "_load_audio()" --> wav_tensor["WAV Tensor"]
        wav_tensor -- "_resample_wav()" --> target_wav["32kHz WAV"]
    end

    subgraph "Inference (process_generation)"
        target_wav -- "processor()" --> inputs["Model Inputs"]
        clean_text -- "processor()" --> inputs
        inputs -- "model.generate()" --> tokens["Audio Tokens"]
    end

    subgraph "Output"
        tokens -- "processor.decode()" --> final_audio["Final Waveform"]
    end
```

**Sources:** [gradio_demo.py:180-213](), [gradio_demo.py:164-177](), [gradio_demo.py:258-316]()

### Implementation Details

| Function | Description | File Reference |
| :--- | :--- | :--- |
| `load_backend` | Initializes the `AutoProcessor` and `AutoModel` with `bf16` precision (on CUDA) and resolved attention implementation. | [gradio_demo.py:118-147]() |
| `normalize_text` | Standardizes speaker tags (e.g., `[1]` to `[S1]`), removes illegal characters, and converts laughter text to special tokens like `[laugh]`. | [gradio_demo.py:180-213]() |
| `_resample_wav` | Uses linear interpolation to match the model's expected sampling rate (default 24kHz or 32kHz). | [gradio_demo.py:150-161]() |
| `process_generation` | The main Gradio callback. It constructs the prompt dictionary, handles `max_new_tokens`, and executes `model.generate`. | [gradio_demo.py:258-316]() |

## Usage Examples
The interface includes a `PRESET_EXAMPLES` list providing a "Quick Start" with two speakers [gradio_demo.py:51-61](). 
*   **S1 Reference:** `asset/reference_02_s1.wav` [gradio_demo.py:28]()
*   **S2 Reference:** `asset/reference_02_s2.wav` [gradio_demo.py:29]()
*   **Dialogue:** A predefined script involving a conversation between Speaker 1 and Speaker 2 [gradio_demo.py:37-50]().

**Sources:** [gradio_demo.py:28-61]()

## Dependencies
The web interface requires `gradio==6.5.1` and `transformers==5.0.0` as specified in the project requirements [requirements.txt:3,14]().

**Sources:** [requirements.txt:1-14]()

---

# Page: API Batch Processing

# API Batch Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- legacy/v0.7/README.md
- legacy/v0.7/use_api.py

</details>



## Purpose and Scope

The `use_api.py` tool is designed for concurrent batch processing of dialogue generation requests using the SiliconFlow cloud API. This tool enables GPU-free usage of MOSS-TTSD by offloading generation to a remote service, utilizing configurable concurrent workers for efficient parallel processing. It handles audio format conversion, base64 encoding, and thread-safe result logging.

**Sources:** [legacy/v0.7/use_api.py:1-26](), [legacy/v0.7/README.md:45-45]()

---

## System Overview

The API batch processing tool provides a cloud-based alternative to local inference by sending generation requests to the SiliconFlow API service. 

### API Workflow Architecture

```mermaid
graph TB
    subgraph "Local Environment [use_api.py]"
        Script["use_api.py<br/>Main Thread"]
        ThreadPool["ThreadPoolExecutor<br/>max_workers=N"]
        InputJSONL["Input JSONL<br/>Dialogue Scripts"]
        Results["output_results.jsonl<br/>write_lock protected"]
    end
    
    subgraph "Worker Logic [process_single_item]"
        AudioProc["audio_to_base64<br/>librosa/pydub"]
        Req["generate_speech<br/>OpenAI Client"]
    end
    
    subgraph "SiliconFlow Cloud"
        API["SiliconFlow API Endpoint<br/>v1/audio/speech/generate"]
        Model["MOSS-TTSD Model"]
    end
    
    InputJSONL --> Script
    Script --> ThreadPool
    ThreadPool --> Worker1["Worker 1"]
    ThreadPool --> Worker2["Worker 2"]
    
    Worker1 --> AudioProc
    AudioProc --> Req
    Req --> API
    API --> Model
    Model --> API
    API --> Req
    Req --> Results
    
    style Script fill:#ffffff,stroke:#333,stroke-width:2px
    style ThreadPool fill:#ffffff,stroke:#333,stroke-width:2px
    style API fill:#ffffff,stroke:#333,stroke-width:4px
```

**Architecture Overview:** The `use_api.py` script utilizes `concurrent.futures.ThreadPoolExecutor` to manage multiple worker threads. Each worker executes `process_single_item`, which performs audio preprocessing via `audio_to_base64` (resampling to 16kHz mono MP3) before calling `generate_speech`. The `generate_speech` function uses the `OpenAI` client library to communicate with the SiliconFlow endpoint.

**Sources:** [legacy/v0.7/use_api.py:3-26](), [legacy/v0.7/use_api.py:70-76](), [legacy/v0.7/use_api.py:192-198]()

---

## Environment Setup

### Required Environment Variables

The script requires authentication credentials configured as environment variables. It raises a `ValueError` if the `SILICONFLOW_API_KEY` is missing.

| Variable | Purpose | Code Reference |
|----------|---------|---------------|
| `SILICONFLOW_API_KEY` | Authentication token for SiliconFlow API | [legacy/v0.7/use_api.py:17-21]() |
| `SILICONFLOW_API_BASE` | Base URL (Default: `https://api.siliconflow.cn/v1`) | [legacy/v0.7/use_api.py:18-18]() |

**Sources:** [legacy/v0.7/use_api.py:16-23]()

---

## Implementation Details

### Audio Preprocessing (`audio_to_base64`)

Before transmission, reference audio is standardized to ensure compatibility and reduce payload size.

1.  **Loading**: Uses `librosa.load` to force `target_sr=16000` and `mono=True` [legacy/v0.7/use_api.py:39-39]().
2.  **Intermediate Conversion**: Saves to a temporary WAV file using `soundfile.write` [legacy/v0.7/use_api.py:44-44]().
3.  **Format Conversion**: Uses `pydub.AudioSegment` to export as MP3 with `128k` bitrate [legacy/v0.7/use_api.py:51-52]().
4.  **Encoding**: Reads the MP3 and converts it to a base64 string [legacy/v0.7/use_api.py:55-57]().

### Request Handling (`generate_speech`)

The script constructs a request payload compatible with the SiliconFlow generation endpoint.

-   **Model**: Currently targets `Pro/OpenMOSS-Team/MOSS-TTSD-v0.5` [legacy/v0.7/use_api.py:200-200]().
-   **Payload**: Includes the dialogue `input` text and a `references` list containing base64 audio and corresponding reference text [legacy/v0.7/use_api.py:202-205]().
-   **Response**: The generated audio is returned in the `response.content` and saved directly to the `output_path` [legacy/v0.7/use_api.py:210-211]().

**Sources:** [legacy/v0.7/use_api.py:29-67](), [legacy/v0.7/use_api.py:192-215]()

---

## Input and Output Formats

### Supported JSONL Formats

The `process_single_item` function supports two input structures:

1.  **Separate Format**: Requires `prompt_audio_speaker1/2` and `prompt_text_speaker1/2`. The script prepends `[S1]` or `[S2]` to the reference texts automatically [legacy/v0.7/use_api.py:82-118]().
2.  **Merged Format**: Requires `prompt_audio` and `prompt_text` [legacy/v0.7/use_api.py:130-151]().

### Output Files

-   **Audio Files**: Saved as `output_XXXX.wav` where `XXXX` is the zero-padded line number [legacy/v0.7/use_api.py:169-171]().
-   **Result Manifest**: `output_results.jsonl` stores the input data along with the final `output_audio` path. Writing to this file is protected by `write_lock` to prevent race conditions during concurrent execution [legacy/v0.7/use_api.py:180-182]().

**Sources:** [legacy/v0.7/use_api.py:70-184]()

---

## Batch Execution Workflow

```mermaid
sequenceDiagram
    participant M as Main Thread
    participant T as ThreadPoolExecutor
    participant W as Worker Thread
    participant API as SiliconFlow API
    
    M->>M: Load environment API_KEY
    M->>M: Parse CLI args (--jsonl_file, --max_workers)
    M->>T: Initialize with max_workers
    loop For each line in JSONL
        M->>T: submit(process_single_item, line_data)
    end
    T->>W: Start processing item
    W->>W: audio_to_base64()
    W->>API: generate_speech() request
    API-->>W: Binary audio data
    W->>W: Save .wav file
    W->>M: write_lock.acquire()
    W->>M: Append to output_results.jsonl
    W->>M: write_lock.release()
```

**Sources:** [legacy/v0.7/use_api.py:25-26](), [legacy/v0.7/use_api.py:180-182](), [legacy/v0.7/use_api.py:218-245]()

### Execution Logic

The `main` function performs the following steps:
1.  Creates the `output_dir` if it doesn't exist [legacy/v0.7/use_api.py:227-228]().
2.  Opens the input JSONL and reads lines [legacy/v0.7/use_api.py:231-233]().
3.  Initializes `ThreadPoolExecutor` with `max_workers` [legacy/v0.7/use_api.py:236-236]().
4.  Submits tasks using `executor.submit`, wrapping `process_single_item` with fixed arguments via `partial` [legacy/v0.7/use_api.py:238-241]().

**Sources:** [legacy/v0.7/use_api.py:218-245]()

---

# Page: SGLang Accelerated Inference

# SGLang Accelerated Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- scripts/fuse_moss_tts_delay_with_codec.py
- scripts/processing_moss_tts_delay_with_codec.py
- scripts/request_sglang_generation.py

</details>



## Purpose and Scope

This document covers the SGLang-based accelerated inference system for MOSS-TTSD, which provides up to 16x faster generation through compilation and kernel optimization. Deployment involves a model fusion step to combine the language model and codec into a single architecture, followed by launching an SGLang server and utilizing a specialized client for requests.

For general inference concepts, see [Generation Utilities and Core Processing](#2.6). For hardware requirements, see [Hardware Requirements and Performance](#8.2).

**Sources:** [README.md:47-51](), [README.md:536-548]()

## Model Fusion and Processing

Before deploying to SGLang, the MOSS-TTSD model must be fused with its codec. This process combines the `MossTTSDelay` language model and the `MOSS-Audio-Tokenizer` into a single `MossTTSDelayWithCodec` model type compatible with the SGLang backend.

### Fusion Script: `fuse_moss_tts_delay_with_codec.py`

The script [scripts/fuse_moss_tts_delay_with_codec.py]() performs the following operations:
1.  **Prefix Mapping**: It renames weights to follow a unified structure. Language model weights are prefixed with `model.` [scripts/fuse_moss_tts_delay_with_codec.py:19]() and codec weights with `codec_model.` [scripts/fuse_moss_tts_delay_with_codec.py:20]().
2.  **Config Merging**: It merges the base model configuration with codec-specific parameters like `n_vq`, `audio_pad_code`, and `downsample_rate` [scripts/fuse_moss_tts_delay_with_codec.py:42-48]().
3.  **Processor Injection**: It bundles the `MossTTSDelayWithCodecProcessor` [scripts/fuse_moss_tts_delay_with_codec.py:27]() into the output directory to handle end-to-end tokenization and audio feature extraction.

### Processor: `MossTTSDelayWithCodecProcessor`

Defined in [scripts/processing_moss_tts_delay_with_codec.py](), this class inherits from `ProcessorMixin` [scripts/processing_moss_tts_delay_with_codec.py:14](). It manages the interleaving of text tokens and audio delay-pattern tokens.

**Key Responsibilities:**
-   **Audio Normalization**: Normalizes loudness and coerces audio to 1D arrays [scripts/processing_moss_tts_delay_with_codec.py:168-180]().
-   **Feature Packing**: Converts raw audio into features for the model [scripts/processing_moss_tts_delay_with_codec.py:112]().
-   **Unified Tokenization**: Generates `input_ids` that include special slot tokens like `audio_start_token`, `audio_assistant_gen_slot_token`, and `audio_assistant_delay_slot_token` [scripts/processing_moss_tts_delay_with_codec.py:25-29]().

**Sources:** [scripts/fuse_moss_tts_delay_with_codec.py:1-29](), [scripts/processing_moss_tts_delay_with_codec.py:14-125]()

## Server Deployment

### Launching the Server

The SGLang server is launched using the `sglang.launch_server` module. It requires the fused model path and specific flags for the MOSS-TTSD architecture.

```bash
python -m sglang.launch_server \
    --model-path <path_to_fused_model> \
    --port 30000 \
    --host 0.0.0.0 \
    --delay-pattern \
    --mem-fraction-static 0.8
```

**Key Arguments:**
-   `--delay-pattern`: Required to handle the specific multi-codebook delay-pattern generation logic of MOSS-TTSD [README.md:542]().
-   `--mem-fraction-static`: Recommended to be set around 0.8 to leave VRAM for the integrated codec and compilation buffers [README.md:548]().

### Compilation and Memory

-   **Compilation**: Upon the first request, SGLang performs kernel compilation. This can take several minutes but results in significant speedups for subsequent requests [README.md:546-547]().
-   **VRAM**: The fused model requires more VRAM than the standalone language model because the codec weights are resident in memory. Users should account for approximately 10-12GB VRAM for stable 8B model inference with the integrated codec [README.md:548]().

**Sources:** [README.md:536-548]()

## Client Usage

The client interacts with the server via HTTP POST requests to the `/generate` endpoint [scripts/request_sglang_generation.py:12]().

### Request Structure

The request payload must include the text to generate, reference audio (encoded as Base64), and sampling parameters.

```mermaid
graph TD
    subgraph Client["Client (request_sglang_generation.py)"]
        Audio1["reference_02_s1.wav"] --> B64Enc["encode_audio_as_data_uri()"]
        Audio2["reference_02_s2.wav"] --> B64Enc
        Text["TEXT_TO_GENERATE"] --> Payload["build_payload()"]
        B64Enc --> Payload
    end

    subgraph SGLangServer["SGLang Server Process"]
        Payload --> Route["/generate"]
        Route --> FusedModel["MossTTSDelayWithCodec"]
        FusedModel --> LM["language_model (Qwen3)"]
        FusedModel --> Codec["codec_model (XY-Tokenizer)"]
        LM -- "delay-pattern tokens" --> Codec
    end

    Codec --> Response["WAV Binary (Base64)"]
    Response --> Client
    Client --> Save["Save to output.wav"]
```

**Sources:** [scripts/request_sglang_generation.py:12-54](), [scripts/fuse_moss_tts_delay_with_codec.py:18-20]()

### Implementation Example

The client script [scripts/request_sglang_generation.py]() demonstrates how to encode audio and construct the request:

1.  **Audio Encoding**: Reference WAV files are read and converted to data URIs [scripts/request_sglang_generation.py:35-38]().
2.  **Payload Construction**: Combines prompt text, reference audio URIs, and sampling parameters like `temperature` and `top_p` [scripts/request_sglang_generation.py:41-54]().
3.  **Response Handling**: The server returns the generated audio. The client decodes the response and writes it to a `.wav` file [scripts/request_sglang_generation.py:60-72]().

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `text` | string | Required | Combined prompt and generation text with [S1]-[S5] tags. |
| `audio_data` | list | Required | List of Base64-encoded reference audio strings. |
| `temperature` | float | 1.1 | Controls randomness in generation. |
| `max_new_tokens`| int | 2048 | Maximum length of the generated sequence. |

**Sources:** [scripts/request_sglang_generation.py:35-72]()

## Data Flow: Text to Audio

The following diagram illustrates the internal flow within the fused model during an SGLang request.

```mermaid
sequenceDiagram
    participant C as Client
    participant P as MossTTSDelayWithCodecProcessor
    participant S as SGLang Engine (Fused Model)
    participant V as Vocos/Decoder

    C->>P: Send Text + Reference Audios
    P->>P: normalize_text()
    P->>P: _pack_audio_features()
    P->>S: input_ids + audio_features
    Note over S: Kernel-Accelerated Inference
    S->>S: Predict Delay-Pattern Tokens
    S->>V: codec_model.decode(tokens)
    V->>C: Return 32kHz WAV Bytes
```

**Sources:** [scripts/processing_moss_tts_delay_with_codec.py:82-125](), [scripts/fuse_moss_tts_delay_with_codec.py:18-20]()

---

# Page: Generation Utilities and Core Processing

# Generation Utilities and Core Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- generation_utils.py

</details>



## Purpose and Scope

The `generation_utils.py` module provides the core utilities and orchestration logic used across all MOSS-TTSD inference modes. This module serves as the central processing layer that handles JSONL input parsing, text normalization, audio loading/resampling, batch processing, and prompt-augmented decoding. It manages the complex data flow between raw text/audio inputs and the multi-channel token format required by the `MossTTSDelay` model.

For information about specific inference modes that use these utilities, see:
- Local batch inference: [2.1]()
- Streaming inference: [2.2]()
- Web interface: [2.3]()
- API batch processing: [2.4]()
- SGLang accelerated inference: [2.5]()

---

## Input Processing and Data Flow

The module implements a multi-stage pipeline that transforms JSONL input items into model-ready tensors.

### JSONL Reading and Distributed Sharding

The `streaming_jsonl_reader` function allows for memory-efficient reading of large input files and supports distributed processing by sharding lines across different GPU ranks [generation_utils.py:79-108]().

**Diagram: Distributed JSONL Data Flow**

```mermaid
flowchart TD
    File["input.jsonl"]
    Reader["streaming_jsonl_reader()"]
    ShardLogic{"(line_no - 1) % world_size == rank"}
    
    Rank0["Rank 0 Process"]
    Rank1["Rank 1 Process"]
    
    File --> Reader
    Reader --> ShardLogic
    ShardLogic -->|"True for Rank 0"| Rank0
    ShardLogic -->|"True for Rank 1"| Rank1
    
    subgraph "Per-Rank Processing"
        LoadJSON["json.loads(line)"]
        Yield["yield line_no, sample"]
    end
    
    Rank0 --> LoadJSON
    Rank1 --> LoadJSON
```

Sources: [generation_utils.py:79-108]()

### Sample Preparation and Path Resolution

The `prepare_sample` function (and its internal helpers like `_make_output_record` and `_resolve_path`) handles the normalization of input records [generation_utils.py:129-152](). It resolves relative paths against a `base_path` and ensures that all audio references (e.g., `prompt_audio_speaker1`) are converted to absolute paths for the processing backend [generation_utils.py:111-127]().

---

## Text Normalization System

The `normalize_text` function implements multi-speaker dialogue normalization with Chinese and English language-specific rules [generation_utils.py:12-76]().

**Diagram: Text Normalization Logic**

```mermaid
flowchart TB
    Input["Raw Text with [1] or [S1] tags"]
    
    subgraph "Tag Standardization"
        ConvertTags["Replace [1] → [S1]<br/>regex: \[(\d+)\] → [S\1]"]
    end
    
    subgraph "Segment Splitting"
        Split["Split on (?=\[S\d+\])<br/>Preserve tags in segments"]
    end
    
    subgraph "Per-Segment Processing"
        ExtractTag["Extract [SN] tag and content"]
        RemoveChars["Remove decorative chars:<br/>【】《》（）『』「」～~-_"]
        
        subgraph "Laughter Handling"
            ChineseLaugh["哈{2,} → [笑]"]
            EnglishLaugh["haha/ha ha → [laugh]"]
        end
        
        subgraph "Punctuation Mapping"
            MultiChar["—— → ，<br/>…… → ，"]
            Internal["； → ，<br/>: → ，<br/>、 → ，"]
            FinalPeriod["Keep only final period<br/>Internal 。 → ，"]
        end
    end
    
    subgraph "Speaker Merging"
        MergeAdj["_merge_consecutive_speaker_tags()<br/>Combine content for same speaker"]
    end
    
    Output["Normalized Text"]
    
    Input --> ConvertTags
    ConvertTags --> Split
    Split --> ExtractTag
    ExtractTag --> RemoveChars
    RemoveChars --> ChineseLaugh
    RemoveChars --> EnglishLaugh
    ChineseLaugh --> MultiChar
    EnglishLaugh --> MultiChar
    MultiChar --> Internal
    Internal --> FinalPeriod
    FinalPeriod --> MergeAdj
    MergeAdj --> Output
```

Sources: [generation_utils.py:12-76](), [generation_utils.py:155-176]()

### Normalization Rules Details

1.  **Tag Conversion**: Standardizes numeric tags like `[1]` to the speaker format `[S1]` [generation_utils.py:13]().
2.  **Laughter Mapping**: Converts multiple "ha" sounds to standardized tokens like `[笑]` (Chinese) or `[laugh]` (English) [generation_utils.py:29-30]().
3.  **Punctuation Mapping**: Standardizes various dashes and ellipses to commas to control prosody [generation_utils.py:32-38]().
4.  **Speaker Merging**: The `_merge_consecutive_speaker_tags` function combines text from the same speaker if they appear in sequence to ensure continuous synthesis [generation_utils.py:155-176]().

---

## Audio Loading and Resampling

The module provides robust audio loading via `_load_mono_wav` and duration control via `pad_or_truncate_to_seconds`.

### Core Audio Utilities

-   **`_load_mono_wav`**: Uses `torchaudio` to load files, converts multi-channel audio to mono by averaging channels, and resamples to the target rate (typically 32kHz or 16kHz depending on the stage) [generation_utils.py:220-244]().
-   **`pad_or_truncate_to_seconds`**: Ensures the reference audio (prompt) is exactly the required length (e.g., 20 seconds for augmented decoding) by either truncating or zero-padding [generation_utils.py:247-275]().

---

## Generation Orchestration

The `run_infer_batch` function is the primary entry point for executing inference on a batch of samples [generation_utils.py:431-593]().

### Core Inference Workflow

**Diagram: run_infer_batch Execution Flow**

```mermaid
flowchart TB
    Input["batch: List[Dict]<br/>model, processor"]
    
    subgraph "Step 1: Sampling Args"
        Resolve["resolve_sampling_args()<br/>CLI > generation_config.json > Default"]
    end
    
    subgraph "Step 2: Input Encoding"
        Proc["processor.encode_inference_inputs()<br/>Text tokenization + Audio encoding"]
        ToDev["Move tensors to device (cuda/mps)"]
    end
    
    subgraph "Step 3: Model Generation"
        Gen["model.generate()<br/>Multi-channel delay pattern generation"]
    end
    
    subgraph "Step 4: Decoding"
        Decode["processor.decode_inference_outputs()<br/>Convert tokens back to waveform"]
    end
    
    subgraph "Step 5: Output Handling"
        Save["sf.write(output_audio_path)"]
        Merge["merge_rank_jsonl_files()<br/>Combine distributed results"]
    end
    
    Input --> Resolve
    Resolve --> Proc
    Proc --> ToDev
    ToDev --> Gen
    Gen --> Decode
    Decode --> Save
    Save --> Merge
```

Sources: [generation_utils.py:431-593](), [generation_utils.py:194-218]()

### Sampling Argument Resolution

The `resolve_sampling_args` function implements a priority chain for generation parameters like `temperature`, `top_p`, and `repetition_penalty` [generation_utils.py:194-218]():
1.  **CLI Arguments**: Highest priority.
2.  **`generation_config.json`**: Loaded from the model directory if CLI values are `None` [generation_utils.py:179-192]().
3.  **Fallback Defaults**: `max_new_tokens: 8192`, `temperature: 1.1`, `top_p: 0.9`, etc. [generation_utils.py:195-201]().

---

## Prompt-Augmented Decoding

For high-quality voice cloning, the system uses prompt-augmented decoding. This involves concatenating a fixed-length reference audio (the prompt) with the generated tokens before passing them to the codec decoder [generation_utils.py:247-275](). This ensures the decoder has a consistent speaker identity context for the entire duration of the generated audio.

---

## Distributed Output Merging

When running in multi-GPU mode, each rank writes its results to a temporary JSONL file. The `merge_rank_jsonl_files` function collects these files, sorts them by the original sample ID to restore order, and merges them into a single final output file [generation_utils.py:335-364]().

**Implementation Details**:
-   Reads all `*.jsonl.rank_*` files in the output directory [generation_utils.py:345]().
-   Parses each line and stores them in a list of tuples `(sample_id, data)` [generation_utils.py:352]().
-   Sorts the list by `sample_id` [generation_utils.py:357]().
-   Writes the sorted records to the final destination [generation_utils.py:361]().

Sources: [generation_utils.py:335-364]()

---

# Page: Podcast Generation Pipeline

# Podcast Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- legacy/v0.7/README.md
- legacy/v0.7/podcast_generate.py

</details>



## Purpose and Scope

The Podcast Generation Pipeline (`podcast_generate.py`) automates the conversion of written content into spoken podcast-style dialogue. It extracts text from diverse sources (web URLs, PDF documents, plain text files), generates natural two-speaker dialogue scripts using an LLM (Gemini 2.5 Pro), and synthesizes audio using the MOSS-TTSD system with zero-shot voice cloning.

This pipeline handles the entire workflow from content acquisition to final audio output. It serves as a specialized application layer on top of the core `generation_utils.py` logic.

**Sources:** [README.md:57-57](), [legacy/v0.7/podcast_generate.py:1-13](), [legacy/v0.7/podcast_generate.py:177-226]()

---

## System Architecture

The pipeline consists of three primary stages: **Content Extraction**, **Script Generation**, and **Audio Synthesis**. Each stage is implemented as a discrete processing step with clearly defined inputs and outputs.

### Complete Pipeline Flow

```mermaid
graph TB
    Input["Input Source<br/>URL | PDF | TXT"]
    
    subgraph "Stage 1: Content Extraction"
        ParseInput["parse_input_content()<br/>legacy/v0.7/podcast_generate.py:177"]
        CheckType{Input Type?}
        URLExtract["extract_web_content()<br/>BeautifulSoup parsing<br/>legacy/v0.7/podcast_generate.py:58"]
        PDFExtract["extract_text_from_pdf()<br/>PyPDF2.PdfReader<br/>legacy/v0.7/podcast_generate.py:38"]
        TXTExtract["extract_text_from_txt()<br/>UTF-8/GBK encoding<br/>legacy/v0.7/podcast_generate.py:153"]
        CleanedContent["Cleaned Text Content<br/>Title + Body"]
    end
    
    subgraph "Stage 2: Script Generation"
        GeminiClient["OpenAI Client<br/>OPENAI_API_KEY<br/>OPENAI_API_BASE"]
        LangSelect{Language?}
        ZHPrompt["Chinese Prompt<br/>1500+ chars<br/>legacy/v0.7/podcast_generate.py:242-278"]
        ENPrompt["English Prompt<br/>1500+ chars<br/>legacy/v0.7/podcast_generate.py:282-318"]
        GeminiAPI["Gemini 2.5 Pro API<br/>gemini-2.5-pro"]
        DialogueScript["Formatted Script<br/>[S1]...[S2]...[S1]..."]
    end
    
    subgraph "Stage 3: Voice Selection"
        LangVoice{Language?}
        ZHVoices["Chinese Voices<br/>pod_f_enhanced.wav<br/>pod_m_enhanced.wav<br/>legacy/v0.7/podcast_generate.py:28-31"]
        ENVoices["English Voices<br/>m1.wav<br/>m2.wav<br/>legacy/v0.7/podcast_generate.py:22-25"]
    end
    
    subgraph "Stage 4: Audio Synthesis"
        BuildItem["Build TTS Item<br/>text + prompt_audio_speaker1/2<br/>prompt_text_speaker1/2<br/>legacy/v0.7/podcast_generate.py:413-422"]
        ProcessBatch["process_batch()<br/>generation_utils.py"]
        SaveAudio["torchaudio.save()<br/>generated_podcast_N.wav<br/>legacy/v0.7/podcast_generate.py:448"]
    end
    
    Input --> ParseInput
    ParseInput --> CheckType
    CheckType -->|"http(s)://"| URLExtract
    CheckType -->|".pdf"| PDFExtract
    CheckType -->|".txt"| TXTExtract
    URLExtract --> CleanedContent
    PDFExtract --> CleanedContent
    TXTExtract --> CleanedContent
    
    CleanedContent --> GeminiClient
    GeminiClient --> LangSelect
    LangSelect -->|"zh"| ZHPrompt
    LangSelect -->|"en"| ENPrompt
    ZHPrompt --> GeminiAPI
    ENPrompt --> GeminiAPI
    GeminiAPI --> DialogueScript
    
    DialogueScript --> LangVoice
    LangVoice -->|"zh"| ZHVoices
    LangVoice -->|"en"| ENVoices
    
    DialogueScript --> BuildItem
    ZHVoices --> BuildItem
    ENVoices --> BuildItem
    BuildItem --> ProcessBatch
    ProcessBatch --> SaveAudio
```

**Sources:** [legacy/v0.7/podcast_generate.py:361-456](), [legacy/v0.7/podcast_generate.py:12-12]()

---

## Content Extraction

The pipeline supports three input formats through dedicated extraction functions. Each function returns plain text with minimal formatting.

### Input Format Handlers

| Input Type | Function | Library | Key Features |
|------------|----------|---------|--------------|
| Web URL | `extract_web_content()` | BeautifulSoup | Title extraction via h1/meta tags, script/style removal, text cleaning |
| PDF Document | `extract_text_from_pdf()` | PyPDF2 | Page-by-page extraction, newline preservation |
| Text File | `extract_text_from_txt()` | built-in | UTF-8 with GBK fallback, encoding detection |

### URL Content Extraction

The `extract_web_content()` function [legacy/v0.7/podcast_generate.py:58-150]() implements a robust web scraping strategy:

```mermaid
flowchart TB
    Request["HTTP GET Request<br/>User-Agent header<br/>10s timeout"]
    Parse["BeautifulSoup Parser<br/>html.parser<br/>UTF-8 encoding"]
    
    subgraph "Title Extraction Strategy"
        TryH1["Search all h1 tags"]
        TryTitle["Fallback: title tag"]
        TryMeta["Fallback: meta[property='og:title']"]
    end
    
    subgraph "Content Cleaning"
        RemoveUnwanted["Remove script, style, noscript<br/>decompose()"]
        GetText["get_text(separator='\\n', strip=True)"]
        CleanText["Remove excess whitespace<br/>Filter short lines<br/>Remove noise patterns"]
    end
    
    Request --> Parse
    Parse --> TryH1
    TryH1 -->|"if h1.text"| ExtractedTitle
    TryH1 -->|"if no h1"| TryTitle
    TryTitle -->|"if title"| ExtractedTitle
    TryTitle -->|"if no title"| TryMeta
    TryMeta --> ExtractedTitle["Extracted Title"]
    
    Parse --> RemoveUnwanted
    RemoveUnwanted --> GetText
    GetText --> CleanText
    CleanText --> CleanedContent["Cleaned Content"]
    
    ExtractedTitle --> Output["(title, content)"]
    CleanedContent --> Output
```

**Implementation details:**
- HTTP request includes a modern `User-Agent` header to avoid bot detection [legacy/v0.7/podcast_generate.py:69-74]().
- Multiple fallback strategies for title extraction including `h1`, `title` tag, and `og:title` [legacy/v0.7/podcast_generate.py:82-101]().
- Regex-based text cleaning removes lines matching `^[0-9\s\-\/\.]+$` [legacy/v0.7/podcast_generate.py:128]().
- Filters lines shorter than 3 characters and common noise patterns [legacy/v0.7/podcast_generate.py:125-130]().

### PDF and Text File Extraction

PDF extraction [legacy/v0.7/podcast_generate.py:38-55]() uses `PyPDF2.PdfReader` to iterate over all pages and extract text content.

Text file extraction [legacy/v0.7/podcast_generate.py:153-174]() attempts UTF-8 first, falling back to GBK encoding for legacy Chinese content.

**Sources:** [legacy/v0.7/podcast_generate.py:38-174](), [legacy/v0.7/podcast_generate.py:177-226]()

---

## Script Generation with LLM

The `generate_podcast_script()` function [legacy/v0.7/podcast_generate.py:231-356]() uses Gemini 2.5 Pro to convert extracted content into natural two-speaker dialogue.

### Gemini API Configuration

The system uses an OpenAI-compatible API with a Gemini-specific endpoint. The client initialization [legacy/v0.7/podcast_generate.py:235-238]() retrieves configuration from environment variables.

| Environment Variable | Purpose |
|---------------------|---------|
| `OPENAI_API_KEY` | Gemini API authentication key |
| `OPENAI_API_BASE` | `https://generativelanguage.googleapis.com/v1beta/openai/` |

### Prompt Structure

The prompts are extensive (1500+ characters) and provide detailed instructions for natural conversation.

```mermaid
graph TB
    subgraph "Prompt Components"
        RolePlay["Role Definition<br/>两位中文播客主持人 / two English podcast hosts"]
        
        LanguageStyle["Language Style<br/>- Natural, casual expressions<br/>- Simple vocabulary<br/>- Colloquialisms allowed"]
        
        SentenceStructure["Sentence Structure<br/>- Filler words: 这个, 其实, like, actually<br/>- Allow pauses and repetition"]
        
        DialogueStructure["Dialogue Structure<br/>- [S1]/[S2] speaker tags<br/>- Active listener feedback: 嗯, 对, Yeah, Right"]
        
        Formatting["Punctuation & Formatting<br/>- Strict punctuation limits<br/>- Numbers spelled out contextually"]
        
        ContentReqs["Content Requirements<br/>- Rewrite source material completely<br/>- Add analogies for complex concepts"]
    end
    
    RolePlay --> LanguageStyle
    LanguageStyle --> SentenceStructure
    SentenceStructure --> DialogueStructure
    DialogueStructure --> Formatting
    Formatting --> ContentReqs
```

**Key prompt engineering features:**

1. **Active Listener Feedback**: The prompts explicitly request frequent interjections like "嗯。" or "Right." to simulate natural listening behavior [legacy/v0.7/podcast_generate.py:259](), [legacy/v0.7/podcast_generate.py:296]().
2. **Number Pronunciation**: Contextual conversion rules for years and abbreviations are included to ensure correct TTS readout [legacy/v0.7/podcast_generate.py:265]().
3. **Strict Formatting**: To prevent TTS synthesis artifacts, prompts limit punctuation to commas, periods, and question marks [legacy/v0.7/podcast_generate.py:262](), [legacy/v0.7/podcast_generate.py:302]().

### API Call and Post-Processing

The function calls the Gemini API [legacy/v0.7/podcast_generate.py:325-329]() with model `gemini-2.5-pro`. Post-processing removes all newlines from the generated script [legacy/v0.7/podcast_generate.py:334]() to ensure continuous dialogue flow.

**Sources:** [legacy/v0.7/podcast_generate.py:231-356]()

---

## Voice Selection and Configuration

Voice references are language-specific and configured as module-level constants.

### Voice Configuration Table

| Language | Speaker | Audio File | Text Sample |
|----------|---------|------------|-------------|
| Chinese | Speaker 1 | `examples/pod_f_enhanced.wav` | Finance professional text [legacy/v0.7/podcast_generate.py:28-29]() |
| Chinese | Speaker 2 | `examples/pod_m_enhanced.wav` | Actuarial academy text [legacy/v0.7/podcast_generate.py:30-31]() |
| English | Speaker 1 | `examples/m1.wav` | Short query [legacy/v0.7/podcast_generate.py:22-23]() |
| English | Speaker 2 | `examples/m2.wav` | Conversational response [legacy/v0.7/podcast_generate.py:24-25]() |

The `process_input_to_audio()` function [legacy/v0.7/podcast_generate.py:372-382]() selects voice references based on the `language` parameter provided by the user.

**Sources:** [legacy/v0.7/podcast_generate.py:14-32](), [legacy/v0.7/podcast_generate.py:361-386]()

---

## Audio Synthesis Integration

The pipeline integrates with the MOSS-TTSD generation utilities through the `process_batch()` function.

### TTS Item Construction

The pipeline constructs a batch item [legacy/v0.7/podcast_generate.py:413-422]() using the following structure:

```python
{
    "text": script,                              # [S1]...[S2]... dialogue
    "base_path": "",                             # Empty for absolute paths
    "prompt_audio_speaker1": prompt_audio_speaker1,  # Voice reference 1
    "prompt_text_speaker1": prompt_text_speaker1,    # Text for voice 1
    "prompt_audio_speaker2": prompt_audio_speaker2,  # Voice reference 2
    "prompt_text_speaker2": prompt_text_speaker2     # Text for voice 2
}
```

### Model Loading and Processing

The `load_model()` function [legacy/v0.7/podcast_generate.py:406]() initializes the tokenizer, model, and codec. The `process_batch()` call [legacy/v0.7/podcast_generate.py:430-439]() then performs the inference.

**Model configuration constants:**
- `SYSTEM_PROMPT`: Standard instruction for the synthesizer [legacy/v0.7/podcast_generate.py:15]().
- `MODEL_PATH`: `"fnlp/MOSS-TTSD-v0.5"` (default for this pipeline version) [legacy/v0.7/podcast_generate.py:16]().
- `SPT_CONFIG_PATH` & `SPT_CHECKPOINT_PATH`: Paths for the XY-Tokenizer [legacy/v0.7/podcast_generate.py:17-18]().

### Output Saving

Generated audio is saved using `torchaudio.save()` [legacy/v0.7/podcast_generate.py:448-450](). The output filename format is `generated_podcast_{idx}.wav`.

**Sources:** [legacy/v0.7/podcast_generate.py:404-456](), [legacy/v0.7/podcast_generate.py:12-12]()

---

## Command-Line Interface

The pipeline is invoked via a CLI with support for URLs, PDFs, and text files.

### Arguments Table

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `input_path` | Positional | N/A | URL or file path [legacy/v0.7/podcast_generate.py:477]() |
| `-o`, `--output` | Optional | `"outputs"` | Output directory [legacy/v0.7/podcast_generate.py:478]() |
| `-l`, `--language` | Optional | `"zh"` | Script language (`"en"` or `"zh"`) [legacy/v0.7/podcast_generate.py:479]() |

### Usage Example

```bash
python podcast_generate.py "https://www.open-moss.com/cn/moss-ttsd/" -l zh
```

The argument parsing is implemented using `argparse.ArgumentParser` [legacy/v0.7/podcast_generate.py:461-479]().

**Sources:** [legacy/v0.7/podcast_generate.py:460-487]()

---

## Error Handling and Fallbacks

The pipeline implements defensive programming at each stage.

### Content Extraction Errors

- `extract_web_content()` includes `requests` exception handling and a 10s timeout [legacy/v0.7/podcast_generate.py:72](), [legacy/v0.7/podcast_generate.py:142-144]().
- `extract_text_from_txt()` handles `UnicodeDecodeError` by switching between UTF-8 and GBK [legacy/v0.7/podcast_generate.py:165-171]().

### Script Generation Fallback

If the LLM API call fails, the `generate_podcast_script()` function prints the error and returns a predefined sample script to allow for testing the downstream synthesis [legacy/v0.7/podcast_generate.py:350-355]().

**Sources:** [legacy/v0.7/podcast_generate.py:38-226](), [legacy/v0.7/podcast_generate.py:350-456]()

---

# Page: MossTTSDelay Model

# MossTTSDelay Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- legacy/v0.7/modeling_asteroid.py

</details>



This page documents the **MossTTSDelay** model (v1.0), the 8-billion parameter core dialogue generation engine of the MOSS-TTSD system. Built on a **Qwen3** foundation, the model utilizes a multi-channel architecture and a **delay-pattern** token generation strategy to synthesize expressive, long-form multi-speaker conversations.

For detailed information on model architecture components, see [Model Architecture and Components](#4.1). For multi-channel generation logic, see [Multi-Channel Generation Logic](#4.2). For voice cloning capabilities, see [Voice Cloning and Speaker Switching](#4.3).

## Model Overview

`MossTTSDelay` is a transformer-based language model designed to bridge the gap between text scripts and spoken dialogue. Unlike standard TTS models that generate single-speaker audio, MossTTSDelay is optimized for the rhythm, turn-taking, and emotional nuances of multi-party engagement.

| Feature | Specification |
|-------|---------|
| **Base Architecture** | Qwen3 (8B Parameters) |
| **Context Length** | Up to 60 minutes of audio |
| **Speaker Support** | 1 to 5 speakers simultaneously |
| **Token Channels** | 8 (1 Text/Acoustic + 7 Acoustic) |
| **Audio Quality** | 32kHz (via MOSS-Audio-Tokenizer) |

The model operates by interleaving text tokens and multi-channel audio tokens in a single sequence, allowing the language model to learn the direct mapping between text and acoustic features while maintaining speaker identity.

Sources: [README.md:34-43](), [README.md:49-50](), [legacy/v0.7/modeling_asteroid.py:23-36]()

### Model Components and Class Hierarchy

The implementation extends the HuggingFace `transformers` library, specifically the `Qwen3` classes, to handle the unique requirements of multi-codebook audio generation.

**Diagram 1: MossTTSDelay Class Structure**

```mermaid
graph TB
    subgraph "Transformers Library"
        Qwen3Model["Qwen3Model"]
        Qwen3Config["Qwen3Config"]
        GenerationMixin["GenerationMixin"]
    end

    subgraph "modeling_asteroid.py (Core Model)"
        AsteroidTTSConfig["AsteroidTTSConfig<br/>(channels=8, speech_vocab=1025)"]
        AsteroidTTSModel["AsteroidTTSModel<br/>(embedding_list[8], Qwen3Model)"]
        AsteroidTTSInstruct["AsteroidTTSInstruct<br/>(lm_heads[8], CustomMixin)"]
        CustomMixin["CustomMixin<br/>(Custom _sample method)"]
    end

    Qwen3Config --> AsteroidTTSConfig
    Qwen3Model --> AsteroidTTSModel
    GenerationMixin --> CustomMixin
    CustomMixin --> AsteroidTTSInstruct
    AsteroidTTSModel --> AsteroidTTSInstruct
```

Sources: [legacy/v0.7/modeling_asteroid.py:23-36](), [legacy/v0.7/modeling_asteroid.py:60-70](), [legacy/v0.7/modeling_asteroid.py:279-285](), [legacy/v0.7/modeling_asteroid.py:370-375]()

## Core Architecture

### Multi-Channel Embedding System

The model utilizes 8 distinct embedding layers to represent the 8 codebooks of the audio codec. 
- **Channel 0**: A hybrid channel containing the full text vocabulary (~152K tokens) and the first level of acoustic tokens.
- **Channels 1-7**: Pure acoustic channels containing Residual Vector Quantization (RVQ) tokens (1025 tokens each).

In the forward pass, the model sums embeddings from all 8 channels at each sequence position to form a unified input vector for the `Qwen3Model` backbone.

**Diagram 2: Multi-Channel Forward Pass (Natural Language to Code Entity)**

```mermaid
graph LR
    subgraph "Input Processing"
        TextTokens["Text Tokens<br/>(input_ids[:, :, 0])"]
        AudioTokens["Audio Tokens<br/>(input_ids[:, :, 1:8])"]
    end

    subgraph "AsteroidTTSModel [modeling_asteroid.py]"
        Embed0["embedding_list[0]<br/>(Text + Acoustic L1)"]
        Embed1_7["embedding_list[1:7]<br/>(Acoustic L2-L8)"]
        PrepareInputs["_prepare_multi_modal_inputs()"]
    end

    subgraph "Backbone"
        LM["language_model<br/>(Qwen3Model)"]
    end

    TextTokens --> Embed0
    AudioTokens --> Embed1_7
    Embed0 --> PrepareInputs
    Embed1_7 --> PrepareInputs
    PrepareInputs --> LM
```

Sources: [legacy/v0.7/modeling_asteroid.py:284-295](), [legacy/v0.7/modeling_asteroid.py:332-350]()

### Multi-Head Prediction

To generate 8 codebooks simultaneously, the model employs a `nn.ModuleList` of 8 linear heads (`lm_heads`). Each head predicts the next token for its respective channel based on the hidden state output of the language model.

| Head Index | Output Vocabulary Size | Purpose |
|------------|------------------------|---------|
| `lm_heads[0]` | `config.vocab_size` | Text and primary acoustic level |
| `lm_heads[1-7]` | `config.speech_vocab_size` | Acoustic RVQ levels 2-8 |

Sources: [legacy/v0.7/modeling_asteroid.py:382-389](), [legacy/v0.7/modeling_asteroid.py:430-445]()

## Generation Strategy: Delay-Pattern

MOSS-TTSD v1.0 employs a **delay-pattern** for token generation. This pattern introduces a fixed offset between the codebooks during generation, which allows the model to attend to the primary acoustic information of a frame (Channel 0) before predicting the finer details (Channels 1-7) in subsequent steps.

### Custom Generation Mixin
The standard HuggingFace `generate()` method is overridden by `CustomMixin._sample()`. This custom implementation handles:
1. **Synchronized Sampling**: Sampling 8 tokens (one per channel) at each step.
2. **Channel-Specific Logits**: Applying different `LogitsProcessorList` to each channel (e.g., different temperatures or repetition penalties).
3. **Padding Management**: Ensuring `speech_pad_token` (ID 1024) is handled correctly across delayed channels.

For details, see [Multi-Channel Generation Logic](#4.2).

Sources: [legacy/v0.7/modeling_asteroid.py:60-85](), [legacy/v0.7/modeling_asteroid.py:117-143]()

## Voice Cloning and Speaker Control

The model supports **zero-shot voice cloning** and **multi-speaker switching** (up to 5 speakers) through special control tags and reference audio continuation.

- **Speaker Tags**: Uses `[S1]`, `[S2]`, `[S3]`, `[S4]`, and `[S5]` tags within the text sequence to trigger identity shifts.
- **Reference Context**: Reference audio for each speaker is encoded by the codec and provided as a prefix to the generation, allowing the model to "continue" the audio in the target timbre.

For details, see [Voice Cloning and Speaker Switching](#4.3).

Sources: [README.md:40-43](), [README.md:91-93]()

## Deployment and Acceleration

For production use cases, the MossTTSDelay model can be fused with the audio codec into a single compute graph (`MossTTSDelayWithCodec`) for use with high-performance inference engines like **SGLang**.

- **SGLang Support**: Enables up to 16x acceleration.
- **Model Fusion**: Uses `fuse_moss_tts_delay_with_codec.py` to combine the LLM and the XY-Tokenizer.

For details on accelerated deployment, see [SGLang Accelerated Inference](#2.5).

Sources: [README.md:47-51]()

---

# Page: Model Architecture and Components

# Model Architecture and Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- legacy/v0.7/modeling_asteroid.py
- scripts/fuse_moss_tts_delay_with_codec.py

</details>



This document details the internal architecture and components of the `MossTTSDelay` model, which is the core dialogue generation model in MOSS-TTSD. It covers the configuration classes, model hierarchy, embedding layers, language model backbone integration, and multi-channel output heads. It also details the fused `MossTTSDelayWithCodec` model type used for high-performance deployment in SGLang.

## Configuration: MossTTSDelayConfig

The `MossTTSDelayConfig` class (aliased as `AsteroidTTSConfig` in legacy versions) extends the base language model configuration with multi-channel speech synthesis parameters. It defines the core architectural parameters that distinguish the dialogue model from a standard language model.

**Key Configuration Parameters:**

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `channels` | 8 | Number of parallel token channels for residual vector quantization |
| `speech_pad_token` | 1024 | Padding token ID for speech channels (1-7) |
| `speech_vocab_size` | 1025 | Vocabulary size for speech tokens (includes padding) |
| `speech_token_range` | [] | Range [start, end) defining which token IDs represent speech |

The `speech_token_range` is critical for distinguishing text tokens from speech tokens during generation. Channel 0 uses the full text vocabulary plus speech tokens, while channels 1-7 use only the speech vocabulary.

Sources: [legacy/v0.7/modeling_asteroid.py:23-36]()

## Model Class Hierarchy

The model architecture consists of layered classes that build upon each other to integrate language modeling with multi-codebook audio generation.

```mermaid
graph TB
    PreTrainedModel["transformers.PreTrainedModel<br/>(HuggingFace Base)"]
    Qwen3Config["transformers.Qwen3Config<br/>(Base LLM Config)"]
    
    MossTTSDelayConfig["MossTTSDelayConfig<br/>+channels=8<br/>+speech_pad_token<br/>+speech_vocab_size"]
    
    MossTTSDelayPretrainedModel["MossTTSDelayPretrainedModel<br/>config_class=MossTTSDelayConfig<br/>Gradient checkpointing support"]
    
    MossTTSDelayModel["MossTTSDelayModel<br/>+embedding_list: ModuleList<br/>+language_model: Qwen3Model<br/>+_prepare_multi_modal_inputs()"]
    
    MossTTSDelay["MossTTSDelay<br/>+lm_heads: ModuleList<br/>+forward()<br/>+can_generate()=True"]
    
    MossTTSDelayWithCodec["MossTTSDelayWithCodec<br/>+model: MossTTSDelay<br/>+codec_model: XY_Tokenizer<br/>(Fused for SGLang)"]
    
    Qwen3Config --> MossTTSDelayConfig
    PreTrainedModel --> MossTTSDelayPretrainedModel
    MossTTSDelayConfig --> MossTTSDelayPretrainedModel
    
    MossTTSDelayPretrainedModel --> MossTTSDelayModel
    MossTTSDelayModel --> MossTTSDelay
    MossTTSDelay --> MossTTSDelayWithCodec
    
    style MossTTSDelay stroke-width:3px
    style MossTTSDelayWithCodec stroke-width:3px
```

**MossTTSDelayModel**
- Contains the embedding layers and the transformer backbone (e.g., `Qwen3Model`).
- Implements `_prepare_multi_modal_inputs()` for element-wise embedding summation across channels.
- Handles input processing before feeding to the transformer.

**MossTTSDelay**
- Top-level model for instructable text-to-speech.
- Contains output projection heads (`lm_heads`) for each of the 8 channels.
- Implements loss computation across all channels during training.

Sources: [legacy/v0.7/modeling_asteroid.py:279-540](), [scripts/fuse_moss_tts_delay_with_codec.py:18-20]()

## Multi-Channel Embedding Architecture

The model uses separate embedding layers for each channel to handle the mixed text-speech vocabulary structure.

```mermaid
graph TB
    subgraph Input["Input: input_ids (batch, seq_len, 8)"]
        Ch0Input["Channel 0:<br/>Text + Speech Token IDs<br/>vocab_size = 152694"]
        Ch1Input["Channel 1:<br/>Speech Token IDs<br/>vocab_size = 1025"]
        ChNInput["Channels 2-7:<br/>Speech Token IDs<br/>vocab_size = 1025"]
    end
    
    subgraph EmbeddingList["embedding_list: nn.ModuleList[8]"]
        Emb0["nn.Embedding(152694, 3584)"]
        Emb1["nn.Embedding(1025, 3584)"]
        EmbN["nn.Embedding(1025, 3584) x6"]
    end
    
    PrepareMultiModal["_prepare_multi_modal_inputs()<br/>inputs_embeds = Σ embed_i(input_ids[..., i])"]
    
    Output["Unified Hidden Representation<br/>(batch, seq_len, 3584)"]
    
    Ch0Input --> Emb0
    Ch1Input --> Emb1
    ChNInput --> EmbN
    
    Emb0 --> PrepareMultiModal
    Emb1 --> PrepareMultiModal
    EmbN --> PrepareMultiModal
    
    PrepareMultiModal --> Output
    
    style PrepareMultiModal stroke-width:3px
```

**Channel 0 (Text+Speech):**
- Uses full vocabulary size (typically 152,694 tokens).
- Handles both dialogue text tokens and the first layer of acoustic codes.
- Created at [legacy/v0.7/modeling_asteroid.py:285-287]().

**Channels 1-7 (Speech Only):**
- Use speech vocabulary size (1025 tokens = 1024 codes + 1 padding).
- Handle residual quantization layers from the `MOSS-Audio-Tokenizer`.
- Created at [legacy/v0.7/modeling_asteroid.py:289-294]().

The `_prepare_multi_modal_inputs()` method performs element-wise summation across all channel embeddings [legacy/v0.7/modeling_asteroid.py:305-330](), allowing the model to learn joint representations where text and speech information are integrated at the embedding level.

Sources: [legacy/v0.7/modeling_asteroid.py:280-330]()

## Multi-Channel Output Heads (lm_heads)

After the backbone produces hidden states, separate linear projection heads decode each channel simultaneously.

```mermaid
graph TB
    HiddenStates["hidden_states<br/>(batch, seq_len, 3584)"]
    
    subgraph LMHeads["lm_heads: nn.ModuleList[8]"]
        Head0["lm_heads[0]<br/>Linear(3584, 152694)"]
        Head1["lm_heads[1]<br/>Linear(3584, 1025)"]
        HeadN["lm_heads[2-7]<br/>Linear(3584, 1025) x6"]
    end
    
    subgraph Logits["logits_all: Tuple[8]"]
        Logits0["logits[0]<br/>(batch, seq_len, 152694)"]
        Logits1["logits[1]<br/>(batch, seq_len, 1025)"]
        LogitsN["logits[2-7]<br/>(batch, seq_len, 1025)"]
    end
    
    HiddenStates --> Head0
    HiddenStates --> Head1
    HiddenStates --> HeadN
    
    Head0 --> Logits0
    Head1 --> Logits1
    HeadN --> LogitsN
    
    style LMHeads stroke-width:3px
```

Each head is a linear layer without bias. The output heads are tied to their corresponding embedding layers via `tie_weights()` [legacy/v0.7/modeling_asteroid.py:403-405](), which significantly reduces the parameter count and improves training stability.

Sources: [legacy/v0.7/modeling_asteroid.py:375-390](), [legacy/v0.7/modeling_asteroid.py:403-405]()

## Fused Model: MossTTSDelayWithCodec

For optimized deployment, particularly with SGLang, the dialogue model and the audio codec are fused into a single `MossTTSDelayWithCodec` model type. This fusion allows for seamless inference where the model directly interacts with the codec components.

**Components of the Fused Model:**
- **`language_model`**: The 8B parameter `MossTTSDelay` backbone.
- **`codec_model`**: The `XY_Tokenizer` (MOSS-Audio-Tokenizer) instance.
- **`processor`**: A `MossTTSDelayWithCodecProcessor` that handles the unified tokenization of text and audio.

The fusion process is managed by the `fuse_moss_tts_delay_with_codec.py` script, which renames state dict keys (e.g., prefixing `language_model.` with `model.`) and packages the `codec_model` weights into the same directory [scripts/fuse_moss_tts_delay_with_codec.py:18-20]().

**Deployment Advantages:**
- **Unified Loading**: The entire TTS system is loaded via a single `AutoModel.from_pretrained` call.
- **SGLang Compatibility**: The fused structure supports the `--delay-pattern` flag in SGLang for accelerated multi-codebook generation.
- **Reduced Overhead**: Eliminates the need to pass tensors between separate model instances in the inference pipeline.

Sources: [scripts/fuse_moss_tts_delay_with_codec.py:18-48](), [scripts/fuse_moss_tts_delay_with_codec.py:228-250]()

## Forward Pass and Loss

The `forward` pass in `MossTTSDelay` [legacy/v0.7/modeling_asteroid.py:425-540]() computes the loss across all 8 channels during training.

1. **Embedding Summation**: Input IDs from 8 channels are embedded and summed.
2. **Backbone Processing**: Summed embeddings pass through the transformer.
3. **Logit Projection**: Hidden states are projected through 8 `lm_heads`.
4. **Weighted Loss**: Loss is calculated for each channel and aggregated using a weighted sum. Default weights are typically uniform `[1, 1, 1, 1, 1, 1, 1, 1]` but can be customized via `set_weights()` [legacy/v0.7/modeling_asteroid.py:511-516]().

Sources: [legacy/v0.7/modeling_asteroid.py:425-540]()

---

# Page: Multi-Channel Generation Logic

# Multi-Channel Generation Logic

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- legacy/v0.7/modeling_asteroid.py
- scripts/processing_moss_tts_delay_with_codec.py

</details>



## Purpose and Scope

This page documents the core multi-channel generation logic implemented in the `MossTTSDelay` (and legacy `AsteroidTTSInstruct`) model architecture. It explains how the system orchestrates synchronized 8-channel token generation using a delay-pattern mechanism. This mechanism ensures that text tokens and multi-codebook speech tokens remain properly aligned during autoregressive generation.

For information about the overall model architecture and embedding layers, see Model Architecture and Components. For details on how the generated tokens are decoded into audio, see MOSS-Audio-Tokenizer Codec.

---

## Overview

MOSS-TTSD generates output across 8 parallel channels simultaneously to represent the multi-codebook structure of the audio codec:
- **Channel 0**: Primary stream handling both text tokens (vocabulary ~151K) and speech tokens (offset by 151665) [legacy/v0.7/modeling_asteroid.py:28-29]().
- **Channels 1-7**: Secondary acoustic streams handling speech tokens only (vocabulary 1025, where 1024 is the `speech_pad_token`) [legacy/v0.7/modeling_asteroid.py:27-35]().

The multi-channel generation logic solves a critical synchronization problem: when channel 0 generates a non-speech token (like text or speaker tags), the other 7 channels must continue generating for exactly 7 more steps to maintain the acoustic alignment required by the codec's Residual Vector Quantization (RVQ) structure. This is accomplished through the `needs_additional_steps` mechanism [legacy/v0.7/modeling_asteroid.py:102-104]().

**Key Components:**
- `CustomMixin._sample` method: Core generation loop that overrides standard Transformers behavior [legacy/v0.7/modeling_asteroid.py:61]().
- `needs_additional_steps` tensor: Tracks synchronization requirements per batch item [legacy/v0.7/modeling_asteroid.py:196-197]().
- Per-channel logits processors: Independent sampling parameters for text vs. acoustic features [legacy/v0.7/modeling_asteroid.py:119-140]().

Sources: [legacy/v0.7/modeling_asteroid.py:23-48](), [legacy/v0.7/modeling_asteroid.py:60-262]()

---

## Multi-Channel Architecture Overview

The following diagram bridges the "Natural Language Space" (Text/Speaker Tags) to the "Code Entity Space" (Multi-channel Logits and Tokens).

```mermaid
graph TB
    Input["input_ids<br/>[batch_size, seq_len, 8]"]
    
    subgraph "MossTTSDelay / AsteroidTTSModel"
        Forward["forward()"]
        LM_Heads["lm_heads (ModuleList)"]
    end
    
    subgraph "Code Entity Space: Output Heads"
        Head0["lm_heads[0]<br/>Text + Codebook 1"]
        Head1["lm_heads[1]<br/>Codebook 2"]
        Head2["lm_heads[2]<br/>Codebook 3"]
        Head7["lm_heads[7]<br/>Codebook 8"]
        
        Logits0["logits_all[0]"]
        Logits1["logits_all[1]"]
        Logits7["logits_all[7]"]
    end
    
    subgraph "CustomMixin._sample Loop"
        Proc0["realprocessor[0]"]
        Proc1["realprocessor[1]"]
        
        Sample0["Channel 0 Token"]
        Sample1["Channel 1 Token"]
        
        Sync{"Sync Logic<br/>needs_additional_steps"}
    end
    
    Input --> Forward
    Forward --> LM_Heads
    
    LM_Heads --> Head0
    LM_Heads --> Head1
    LM_Heads --> Head2
    LM_Heads --> Head7
    
    Head0 --> Logits0
    Head1 --> Logits1
    Head7 --> Logits7
    
    Logits0 --> Proc0
    Logits1 --> Proc1
    
    Proc0 --> Sample0
    Proc1 --> Sample1
    
    Sample0 --> Sync
    Sample1 --> Sync
```

Sources: [legacy/v0.7/modeling_asteroid.py:117-143](), [legacy/v0.7/modeling_asteroid.py:167-189]()

---

## The CustomMixin._sample Method

The `_sample` method in `CustomMixin` implements the multi-channel synchronization. This method is called by `model.generate()` when sampling-based generation is used [legacy/v0.7/modeling_asteroid.py:60-70]().

### Initialization and Tracking

1. **Extract configuration parameters** [legacy/v0.7/modeling_asteroid.py:72-84]():
   - `speech_pad_idx = 1024`: Padding token for speech channels.
   - `channels = 8`: Number of parallel streams.

2. **Initialize tracking tensors** [legacy/v0.7/modeling_asteroid.py:97-114]():
   - `unfinished_sequences`: Tracks which batch items are still generating.
   - `needs_additional_steps`: Initialized to `-1`. It tracks how many extra steps are needed to align the acoustic delay pattern when a text token is generated.
   - `input_ids = input_ids[:, : -(channels - 1)]`: Adjusts the input sequence to account for the delay pattern shift.

3. **Setup per-channel logits processors** [legacy/v0.7/modeling_asteroid.py:117-143]():
   - The system allows different sampling parameters (temperature, top_p, etc.) for each of the 8 channels via `generation_config.layers`.

Sources: [legacy/v0.7/modeling_asteroid.py:61-143]()

---

## The Delay-Pattern Mechanism

The delay pattern is essential for efficient audio synthesis. Because the codec uses Residual Vector Quantization (RVQ), the model predicts codebook $N$ at time $T+N-1$.

### Synchronization State Machine

The `needs_additional_steps` tensor implements a per-sequence state machine to handle transitions between text and audio [legacy/v0.7/modeling_asteroid.py:192-232]().

```mermaid
stateDiagram-v2
    [*] --> NormalGen: needs_additional_steps = -1
    
    NormalGen --> SyncMode: Ch0 generates non-speech<br/>(Text/Tag/EOS)
    SyncMode --> SyncMode: Decrement counter<br/>(Step 7 down to 1)
    SyncMode --> NormalGen: Counter reaches 0
    
    note right of SyncMode
        Force Ch0 to EOS
        Force Ch1-7 to speech_pad_token (1024)
        based on remaining delay steps
    end note
```

### Logic Implementation

**Detection and Activation** [legacy/v0.7/modeling_asteroid.py:192-197]():
When channel 0 generates a token that is not a speech token (determined by `is_speech_token`), and the sequence is not already in sync mode, `needs_additional_steps` is set to `channels - 1` (usually 7).

**Token Replacement** [legacy/v0.7/modeling_asteroid.py:204-209]():
During the synchronization steps:
- Channel 0 is forced to the `eos_token_id`.
- Channels 1-7 are gradually forced to the `speech_pad_idx` (1024) based on their specific position in the delay pattern.

**Completion** [legacy/v0.7/modeling_asteroid.py:228-232]():
A sequence is only considered finished when the `stopping_criteria` are met AND `needs_additional_steps` has reached 0, ensuring the acoustic tail is fully generated.

Sources: [legacy/v0.7/modeling_asteroid.py:192-232]()

---

## Interleaving Text and Audio Tokens

In the unified sequence, text and audio tokens are interleaved. The `MossTTSDelayWithCodecProcessor` handles the conversion of raw text and audio into these interleaved representations [scripts/processing_moss_tts_delay_with_codec.py:101-105]().

### Unified Sequence Structure

| Token Type | Channel 0 | Channels 1-7 |
| :--- | :--- | :--- |
| **Text** | Vocabulary ID (0-151664) | Padding (1024) |
| **Audio Start** | `<|audio_start|>` | Padding (1024) |
| **Audio Data** | Codebook 1 + Offset | Codebooks 2-8 |
| **Audio End** | `<|audio_end|>` | Padding (1024) |

The `_get_unified_codes` method in the processor constructs this sequence by calculating the necessary slots for audio features based on the `downsample_rate` [scripts/processing_moss_tts_delay_with_codec.py:221-255]().

Sources: [scripts/processing_moss_tts_delay_with_codec.py:14-80](), [scripts/processing_moss_tts_delay_with_codec.py:221-255]()

---

## Integration with SGLang and Fusion

For high-performance inference, the model is often fused with the codec. The `MossTTSDelayWithCodecProcessor` is specifically designed to work with these fused models [scripts/processing_moss_tts_delay_with_codec.py:14-36]().

### Data Flow in Fused Generation

```mermaid
graph LR
    UserText["User Text<br/>(TextInput)"]
    RefAudio["Reference Audio<br/>(np.ndarray)"]
    
    subgraph "MossTTSDelayWithCodecProcessor"
        NormText["_normalize_text_input"]
        NormAudio["_normalize_audios"]
        Unify["_get_unified_codes"]
    end
    
    subgraph "SGLang / Model Engine"
        InputIDs["input_ids<br/>[B, L, 8]"]
        SampleLoop["CustomMixin._sample"]
        SyncLogic["Delay Pattern Sync"]
    end
    
    UserText --> NormText
    RefAudio --> NormAudio
    NormText --> Unify
    NormAudio --> Unify
    Unify --> InputIDs
    InputIDs --> SampleLoop
    SampleLoop --> SyncLogic
```

Sources: [scripts/processing_moss_tts_delay_with_codec.py:82-125](), [legacy/v0.7/modeling_asteroid.py:60-70]()

---

## Summary of Generation Steps

1. **Input Processing**: The processor takes text and reference audio, tokenizes them, and aligns them into an 8-channel tensor [scripts/processing_moss_tts_delay_with_codec.py:101-119]().
2. **Forward Pass**: The model's 8 `lm_heads` predict the next token for each channel simultaneously [legacy/v0.7/modeling_asteroid.py:167-170]().
3. **Sampling**: Logits are processed per-channel. Masking is applied to prevent speech channels from generating padding tokens prematurely [legacy/v0.7/modeling_asteroid.py:171-189]().
4. **Synchronization**: If a non-speech token is sampled on Channel 0, the `needs_additional_steps` counter triggers the 7-step acoustic tail generation [legacy/v0.7/modeling_asteroid.py:192-209]().
5. **Streaming**: Tokens are pushed to the `streamer` (if provided) for progressive audio reconstruction [legacy/v0.7/modeling_asteroid.py:219-220]().

Sources: [legacy/v0.7/modeling_asteroid.py:60-262](), [scripts/processing_moss_tts_delay_with_codec.py:82-125]()

---

# Page: Voice Cloning and Speaker Switching

# Voice Cloning and Speaker Switching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- generation_utils.py
- gradio_demo.py

</details>



This document describes how MOSS-TTSD implements zero-shot voice cloning and handles multi-speaker dialogue synthesis. It covers the speaker tagging system, reference audio processing, and the prompt-augmented decoding mechanism that enables accurate voice cloning from short audio samples.

MOSS-TTSD v1.0 expands these capabilities to support up to 5 speakers simultaneously, long-form generation up to 60 minutes, and a continuation workflow for identity preservation.

## Zero-Shot Voice Cloning Overview

MOSS-TTSD supports zero-shot multi-speaker voice cloning, meaning it can synthesize dialogue with accurate speaker switching without requiring speaker-specific fine-tuning. The system requires only 10-20 seconds of reference audio per speaker to capture voice characteristics [README.md:43]().

**Key Capabilities:**
- **Zero-shot cloning**: No fine-tuning required for new voices [README.md:43]().
- **Multi-speaker dialogue**: Supports up to 5 speakers tagged as `[S1]` through `[S5]` [gradio_demo.py:27]().
- **Minimal reference audio**: 10-20 seconds per speaker is sufficient for identity preservation [README.md:91]().
- **Extreme Long-Context**: Supports up to 60 minutes of coherent audio in a single session with consistent identity [README.md:41]().

The voice cloning process follows a **continuation** workflow: reference audio for each speaker and their transcripts are provided as a prefix, and the model continues the dialogue in those identities [README.md:91]().

**Sources:** [README.md:41-43](), [README.md:91-93](), [gradio_demo.py:26-27]()

## Speaker Tag System

MOSS-TTSD uses bracket notation to indicate speaker turns in dialogue scripts. The system recognizes five speaker identifiers:

| Tag | Meaning | Usage |
|-----|---------|-------|
| `[S1]` | Speaker 1 | Marks segments spoken by the first speaker |
| `[S2]` | Speaker 2 | Marks segments spoken by the second speaker |
| `[S3]`-`[S5]` | Speakers 3-5 | Additional speaker identifiers for multi-party dialogue |

The `normalize_text` function [generation_utils.py:12-76]() processes these tags and standardizes the input:
- Converts legacy `[1]` notation to `[S1]` format [generation_utils.py:13]().
- Merges consecutive segments from the same speaker [generation_utils.py:62-74]().
- Standardizes punctuation and handles special tokens like `[laugh]` (from "haha") or `[笑]` (from "哈哈哈") [generation_utils.py:29-30]().

### Speaker Tag Flow Through System

```mermaid
flowchart LR
    Input["Input Text<br/>[S1]...[S2]..."]
    Normalize["normalize_text()<br/>generation_utils.py:12"]
    Merge["_merge_consecutive_speaker_tags()<br/>generation_utils.py:155"]
    Token["Speaker Tokens<br/>[S1]...[S5]"]
    Model["MossTTSDelay<br/>Multi-channel Generation"]
    Output["Speech Tokens<br/>8 channels synchronized"]
    
    Input --> Normalize
    Normalize --> Merge
    Merge --> Token
    Token --> Model
    Model --> Output
    
    Normalize -.->|"Handles [laugh] and<br/>punctuation normalization"| Normalize
    Merge -.->|"Reduces transitions by<br/>joining same-speaker lines"| Merge
```

**Sources:** [generation_utils.py:12-76](), [generation_utils.py:155-176]()

## Input Format Specifications

MOSS-TTSD uses JSONL formats to associate text with reference audio files.

### Multi-Speaker Reference Format

For multi-speaker scenarios, the JSONL should specify reference audio and prompt text for each speaker individually [generation_utils.py:138-148]():

```json
{
  "base_path": "/path/to/audios",
  "text": "[S1]Hello Jensen.[S2]Hello. How can I help?",
  "prompt_audio_speaker1": "s1_ref.wav",
  "prompt_text_speaker1": "[S1] Reference text for S1",
  "prompt_audio_speaker2": "s2_ref.wav",
  "prompt_text_speaker2": "[S2] Reference text for S2"
}
```

The system dynamically resolves these paths using the `base_path` if provided [generation_utils.py:129-135]().

### Path Resolution and Metadata

The `_abspath_record_paths` function ensures all audio paths are converted to absolute strings before processing [generation_utils.py:115-126](). It specifically targets keys matching patterns like `prompt_audio_speaker\d+` [generation_utils.py:117]().

**Sources:** [generation_utils.py:115-148](), [generation_utils.py:129-135]()

## Reference Audio Processing Pipeline

Reference audio is processed to ensure compatibility with the `MOSS-Audio-Tokenizer` codec.

### Audio Loading and Resampling

The `_load_mono_wav` utility [generation_utils.py:220-234]() performs the following:
1. Loads audio using `torchaudio.load`.
2. Resamples to the target rate (default 32kHz for v1.0).
3. Converts multi-channel audio to mono by averaging [generation_utils.py:230]().

### Codec Encoding

Reference audios are encoded into discrete tokens using the `XY_Tokenizer` (MOSS-Audio-Tokenizer). This converts the waveform into an 8-channel token matrix that the `MossTTSDelay` model uses as a prompt.

```mermaid
flowchart TB
    subgraph "Input Processing"
        Raw["Reference WAVs<br/>S1...S5"]
        Load["_load_mono_wav()<br/>generation_utils.py:220"]
        Resample["Resample to 32kHz<br/>torchaudio.functional.resample"]
    end
    
    subgraph "Encoding Pipeline"
        Codec["MOSS-Audio-Tokenizer<br/>(XY_Tokenizer)"]
        Encode["encode_audios_from_wav()<br/>Codec method"]
        Tokens["Prompt Tokens<br/>(8 channels)"]
    end
    
    Raw --> Load
    Load --> Resample
    Resample --> Codec
    Codec --> Encode
    Encode --> Tokens
    Tokens --> Model["MossTTSDelay<br/>Autoregressive Generation"]
```

**Sources:** [generation_utils.py:220-234](), [gradio_demo.py:164-177]()

## Prompt-Augmented Decoding for Identity Preservation

To maintain voice identity over long durations (up to 60 minutes), MOSS-TTSD employs a windowed decoding strategy that incorporates reference audio context.

### Windowed Synthesis Implementation

The system processes generated tokens in overlapping chunks to ensure smooth transitions and consistent timbre.

| Component | Function / Role |
|-----------|-----------------|
| `tokens_per_chunk` | Defines the segment size for decoding (~10-20s of audio). |
| `crossfade_concat` | Merges decoded audio chunks using linear fades [generation_utils.py:42-79](). |
| `pad_or_truncate_to_seconds` | Ensures reference prompts are a consistent length (e.g., 20s) for style injection [generation_utils.py:11-39](). |

### Crossfade Logic

The `crossfade_concat` function [generation_utils.py:42-79]() prevents audible "clicks" or transitions between synthesized segments:

```python
# generation_utils.py:62-65
fade_out = torch.linspace(1.0, 0.0, steps=cf_len)
fade_in = torch.linspace(0.0, 1.0, steps=cf_len)
overlap = out[0, -cf_len:] * fade_out + nxt[0, :cf_len] * fade_in
```

This linear interpolation ensures that the voice identity remains stable even as the model generates new content across long time windows.

**Sources:** [generation_utils.py:11-39](), [generation_utils.py:42-79]()

## Speaker Switching Accuracy

The model's ability to switch speakers accurately depends on the synchronization of text tokens and audio tokens.

1. **Tag Identification**: The model identifies speaker tags `[S1]`-`[S5]` within the text sequence.
2. **Multi-Channel Delay Pattern**: Audio tokens are generated across 8 channels with a specific delay pattern. When a speaker switch occurs in the text, the model learns to shift the acoustic characteristics of the generated tokens in all 8 channels simultaneously.
3. **Normalization Impact**: By using `_merge_consecutive_speaker_tags` [generation_utils.py:155](), the system ensures that the model doesn't receive redundant switching signals, which significantly improves the stability of the persona being synthesized.

**Sources:** [generation_utils.py:155-176](), [README.md:40-41]()

---

# Page: MOSS-Audio-Tokenizer Codec

# MOSS-Audio-Tokenizer Codec

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- legacy/v0.7/XY_Tokenizer/README.md

</details>



## Purpose and Scope

This document provides an overview of the **MOSS-Audio-Tokenizer** (also known as the **XY-Tokenizer**) neural audio codec system. It serves as the fundamental audio tokenization layer for MOSS-TTSD, converting raw audio waveforms into discrete token sequences for the language model and reconstructs high-quality 32kHz audio from generated tokens. This page covers the codec's dual-channel architecture, its role in the 60-minute long-form synthesis pipeline, and its integration with the `MossTTSDelay` model.

For detailed implementation of specific subsystems, see:
- **[Codec Architecture](#5.1)** — Detail the XY_Tokenizer/MOSS-Audio-Tokenizer model structure including semantic/acoustic encoders, ResidualVQ quantizer, decoders, and Vocos vocoder for 32kHz waveform reconstruction.
- **[Vector Quantization System](#5.2)** — Explain the ResidualVQ and VectorQuantize implementations, EMA updates, dead code replacement, codebook management, and the n_vq codebooks used in the delay-pattern architecture.
- **[Audio Processing Pipeline](#5.3)** — Document MelFeatureExtractor, OmniAudioEncoder/Decoder, Vocos vocoder, frequency domain transformations, and the feature extraction pipeline from raw waveform to codec tokens.
- **[Encoding and Decoding](#5.4)** — Explain encode/decode methods, inference_tokenize and inference_detokenize, chunking strategy for long audio, overlap handling, and the encode_audios_from_wav interface used by the processor.
- **[Configuration and Loading](#5.5)** — Document XY_Tokenizer/MOSS-Audio-Tokenizer configuration parameters (YAML configs, downsample_rate, n_vq, audio_pad_code), checkpoint loading, model initialization, and the codec_path parameter used in AutoProcessor.

**Sources:** [README.md:101-112](), [legacy/v0.7/XY_Tokenizer/README.md:1-13]()

## Overview

MOSS-Audio-Tokenizer is a high-efficiency speech codec that simultaneously models both semantic and acoustic aspects of speech. It achieves extreme compression, operating at a bitrate of approximately **1kbps** with a **12.5Hz** frame rate using **RVQ8** (8-layer Residual Vector Quantization).

### Key Specifications

| Parameter | Value | Description |
|-----------|-------|-------------|
| Input Sample Rate | 16kHz / 24kHz | Supported input audio sampling rates |
| Output Sample Rate | 32kHz | High-quality synthesized audio output |
| Token Rate | 12.5Hz | Discrete code generation rate (12.5 tokens/sec) |
| Quantization | RVQ8 | 8 layers of Residual Vector Quantization |
| Bitrate | ~1kbps | Highly efficient speech representation |
| Processing | Chunked | Support for long audio (>30s) via overlapping chunks |

The codec represents a paradigm shift from simple waveform compression to "script-to-conversation" modeling by preserving both the linguistic content (semantic) and the speaker's expressive nuances (acoustic).

**Sources:** [legacy/v0.7/XY_Tokenizer/README.md:3-12](), [README.md:50-52]()

## System Role and Integration

The MOSS-Audio-Tokenizer functions as the bridge between the continuous audio domain and the discrete token domain within the `MossTTSDelay` architecture.

### Natural Language to Code Entity Mapping

The following diagram bridges the system concepts to the specific code entities used in the repository:

```mermaid
graph TD
    subgraph "Audio Processing (Code Space)"
        Wav["Raw Waveform"]
        Proc["MossTTSDelayWithCodecProcessor"]
        Enc["XY_Tokenizer.encode_audios_from_wav"]
        Dec["XY_Tokenizer.decode_audios_to_wav"]
    end

    subgraph "Model Space (Code Space)"
        LM["MossTTSDelay Model"]
        Head["lm_heads (Multi-codebook)"]
        Tokens["Discrete Audio Tokens (8 channels)"]
    end

    Wav --> Proc
    Proc --> Enc
    Enc --> Tokens
    Tokens --> LM
    LM --> Head
    Head --> Tokens
    Tokens --> Dec
    Dec --> Wav
```

**Integration Points:**
1.  **Voice Cloning**: Reference audio is processed via `encode_audios_from_wav` to provide speaker identity tokens to the `MossTTSDelay` model [README.md:91-112]().
2.  **Generation**: The language model predicts 8 parallel streams of audio tokens (corresponding to the 8 RVQ layers) using a delay-pattern architecture [README.md:39-43]().
3.  **Synthesis**: The `decode` pipeline converts these predicted tokens back into 32kHz waveforms using an integrated `Vocos` vocoder [legacy/v0.7/XY_Tokenizer/README.md:12]().

**Sources:** [README.md:101-112](), [legacy/v0.7/XY_Tokenizer/README.md:58-69]()

## Architectural Components

The MOSS-Audio-Tokenizer (XY-Tokenizer) utilizes a dual-channel architecture to ensure that synthesized speech is both intelligible and expressive.

### High-Level Architecture

```mermaid
graph TB
    subgraph "Encoder Path"
        Input["Audio Waveform"]
        Mel["MelFeatureExtractor"]
        SemEnc["semantic_encoder (OmniAudioEncoder)"]
        AcEnc["acoustic_encoder (OmniAudioEncoder)"]
        RVQ["ResidualVQ (8 layers)"]
    end

    subgraph "Decoder Path"
        Codes["Discrete Tokens"]
        PostRVQ["Post-RVQ Adapter"]
        AcDec["acoustic_decoder (OmniAudioDecoder)"]
        Vocos["Vocos Vocoder"]
        Output["32kHz Waveform"]
    end

    Input --> Mel
    Mel --> SemEnc
    Mel --> AcEnc
    SemEnc --> RVQ
    AcEnc --> RVQ
    RVQ --> Codes
    Codes --> PostRVQ
    PostRVQ --> AcDec
    AcDec --> Vocos
    Vocos --> Output
```

1.  **Semantic Channel**: Captures high-level linguistic content and meaning, ensuring the "what" of the speech is preserved.
2.  **Acoustic Channel**: Preserves speaker characteristics, prosody, and emotional nuances—the "how" of the speech.
3.  **Residual Vector Quantization (RVQ)**: Compresses the fused semantic/acoustic features into 8 layers of discrete tokens at a 12.5Hz frame rate.
4.  **Vocos Vocoder**: A high-performance neural vocoder that reconstructs 32kHz audio from the decoded features.

**Sources:** [legacy/v0.7/XY_Tokenizer/README.md:58-69](), [README.md:50-52]()

## Long Audio and Chunking Strategy

To support the system's capability of generating up to **60 minutes** of audio, the codec implements a robust chunking strategy.

*   **30-Second Window**: The model typically processes audio in 30-second segments to manage memory and maintain local coherence.
*   **Overlap Handling**: When processing long files, segments are processed with overlap to prevent artifacts at the boundaries.
*   **Consistency**: This ensures that speaker identity remains stable across extremely long sessions, such as podcasts or audiobooks.

**Sources:** [legacy/v0.7/XY_Tokenizer/README.md:10-11](), [README.md:41-42]()

## Loading and Usage

The codec is typically loaded via the `AutoProcessor` or as a standalone component for custom pipelines.

```python
# Example of loading the codec as part of the processor
processor = AutoProcessor.from_pretrained(
    "OpenMOSS-Team/MOSS-TTSD-v1.0",
    trust_remote_code=True,
    codec_path="OpenMOSS-Team/MOSS-Audio-Tokenizer"
)
```

**Sources:** [README.md:106-110](), [legacy/v0.7/XY_Tokenizer/README.md:31-36]()

---

For more technical depth, proceed to the child pages:
- **[Codec Architecture](#5.1)**: Deep dive into the `OmniAudioEncoder` and `OmniAudioDecoder` blocks.
- **[Vector Quantization System](#5.2)**: Details on the `ResidualVQ` implementation and codebook management.
- **[Audio Processing Pipeline](#5.3)**: Details on `MelFeatureExtractor` and `Vocos` integration.
- **[Encoding and Decoding](#5.4)**: API reference for `inference_tokenize` and long-audio `encode` methods.
- **[Configuration and Loading](#5.5)**: Guide to YAML parameters and weight initialization.

---

# Page: Codec Architecture

# Codec Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- legacy/v0.7/XY_Tokenizer/README.md
- legacy/v0.7/XY_Tokenizer/xy_tokenizer/model.py

</details>



This document details the internal architecture of the `XY_Tokenizer` (also referred to as `MOSS-Audio-Tokenizer`) neural audio codec model. It covers the dual-channel (semantic and acoustic) encoder design, the residual vector quantization system, and the decoder pathway that reconstructs audio from discrete codes. The model is designed for 32kHz high-quality audio reconstruction while maintaining a low bitrate of approximately 1kbps.

## Purpose and Scope

The `XY_Tokenizer` is a neural audio codec that compresses 32kHz audio waveforms into discrete token sequences at 12.5Hz (80ms per token) using 8-level residual vector quantization. This extreme compression ratio (2560:1 for 32kHz) enables the `MossTTSDelay` language model to process audio as discrete tokens. This page focuses on the model's architectural components and how they transform audio through the encoding and decoding pipelines.

## High-Level Architecture

The `XY_Tokenizer` class [legacy/v0.7/XY_Tokenizer/xy_tokenizer/model.py:21-72]() implements a symmetric encoder-decoder architecture with a quantization bottleneck. The encoder uses two parallel paths (semantic and acoustic) that are merged before quantization, while the decoder uses a single acoustic reconstruction path leading to a Vocos vocoder.

### XY_Tokenizer Component Structure

```mermaid
graph TB
    Input["Audio Input<br/>(B, 1, T)<br/>32kHz waveform"]
    
    subgraph "Feature Extraction"
        FE["MelFeatureExtractor<br/>feature_extractor"]
        Mel["Mel Spectrogram<br/>(B, D, 3000)<br/>100Hz"]
    end
    
    subgraph "Dual-Channel Encoding"
        SE["OmniAudioEncoder<br/>semantic_encoder<br/>100Hz → 50Hz"]
        SEA["Transformer<br/>semantic_encoder_adapter<br/>50Hz"]
        AE["OmniAudioEncoder<br/>acoustic_encoder<br/>100Hz → 50Hz"]
        Concat["Concatenate<br/>semantic + acoustic<br/>channels"]
    end
    
    subgraph "Quantization Bottleneck"
        PreRVQ["Transformer<br/>pre_rvq_adapter<br/>50Hz"]
        Down["ResidualDownConv<br/>downsample<br/>50Hz → 12.5Hz"]
        RVQ["ResidualVQ<br/>quantizer<br/>8 quantizers"]
        PostRVQ["Transformer<br/>post_rvq_adapter<br/>12.5Hz"]
    end
    
    subgraph "Acoustic Decoding"
        Up["UpConv<br/>upsample<br/>12.5Hz → 50Hz"]
        AD["OmniAudioDecoder<br/>acoustic_decoder<br/>50Hz → 100Hz"]
        Vocos["Vocos Vocoder<br/>enhanced_vocos<br/>100Hz → 32kHz"]
    end
    
    Output["Audio Output<br/>(B, 1, T)<br/>32kHz waveform"]
    Codes["Discrete Codes<br/>(nq, B, T)<br/>nq=8, T at 12.5Hz"]
    
    Input --> FE
    FE --> Mel
    
    Mel --> SE
    Mel --> AE
    SE --> SEA
    SEA --> Concat
    AE --> Concat
    
    Concat --> PreRVQ
    PreRVQ --> Down
    Down --> RVQ
    RVQ --> Codes
    
    Codes --> PostRVQ
    PostRVQ --> Up
    Up --> AD
    AD --> Vocos
    Vocos --> Output
```

**Sources:** [legacy/v0.7/XY_Tokenizer/xy_tokenizer/model.py:21-72](), [legacy/v0.7/XY_Tokenizer/README.md:58-69]()

### Key Parameters and Rates

The codec operates at specific sampling rates and downsampling factors that define its compression characteristics:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `input_sample_rate` | 32000 Hz (target) | Input audio sampling rate [legacy/v0.7/XY_Tokenizer/xy_tokenizer/model.py:25]() |
| `output_sample_rate` | 32000 Hz | Output audio sampling rate [legacy/v0.7/XY_Tokenizer/xy_tokenizer/model.py:26]() |
| `encoder_downsample_rate` | Configurable | Total downsampling factor [legacy/v0.7/XY_Tokenizer/xy_tokenizer/model.py:28]() |
| Token rate | 12.5 Hz | Final quantized token frequency [legacy/v0.7/XY_Tokenizer/README.md:3]() |
| Mel rate | 100 Hz | Initial mel spectrogram frame rate [legacy/v0.7/XY_Tokenizer/xy_tokenizer/model.py:104]() |
| Quantizer levels | 8 | Number of RVQ codebooks (RVQ8) [legacy/v0.7/XY_Tokenizer/README.md:3]() |

This means 30 seconds of audio becomes 375 tokens (30 * 12.5), with each token representing 80ms of audio (1 / 12.5).

**Sources:** [legacy/v0.7/XY_Tokenizer/xy_tokenizer/model.py:21-30](), [legacy/v0.7/XY_Tokenizer/README.md:1-13]()

## Encoding Pipeline

The encoding pipeline transforms audio waveforms into discrete codes through a multi-stage process. The `inference_tokenize` method [legacy/v0.7/XY_Tokenizer/xy_tokenizer/model.py:73-140]() orchestrates this transformation.

### Encoding Dataflow with Code Entities

```mermaid
graph LR
    W["Waveform Tensor<br/>x"]
    FE["MelFeatureExtractor<br/>feature_extractor"]
    SE["OmniAudioEncoder<br/>semantic_encoder"]
    AE["OmniAudioEncoder<br/>acoustic_encoder"]
    SEA["Transformer<br/>semantic_encoder_adapter"]
    RVQ["ResidualVQ<br/>quantizer"]
    
    W -- "inference_tokenize" --> FE
    FE -- "input_mel" --> SE
    FE -- "input_mel" --> AE
    SE -- "semantic_encoder_output" --> SEA
    SEA -- "concatenated" --> RVQ
    AE -- "concatenated" --> RVQ
    RVQ -- "codes" --> Output["Quantization Codes"]
```

**Sources:** [legacy/v0.7/XY_Tokenizer/xy_tokenizer/model.py:73-140]()

### Encoding Stage Details

**Stage 1: Feature Extraction [lines 85-99]**
- Input: Waveform tensor `x` and `input_lengths`.
- The `MelFeatureExtractor` converts each waveform to a mel spectrogram.
- Output: `input_mel` tensor `(B, D, 3000)` at 100Hz and `audio_attention_mask`.

**Stage 2: Semantic Channel [lines 101-110]**
- Input: `input_mel` and `mel_output_length`.
- `semantic_encoder` (OmniAudioEncoder) downsamples 100Hz → 50Hz.
- `semantic_encoder_adapter` (Transformer) refines the linguistic representation.

**Stage 3: Acoustic Channel [lines 112-115]**
- Input: Same `input_mel` and `mel_output_length`.
- `acoustic_encoder` (OmniAudioEncoder) downsamples 100Hz → 50Hz to preserve speaker characteristics.

**Stage 4: Channel Merging and Downsampling [lines 117-130]**
- Semantic and acoustic outputs are concatenated along the channel dimension [line 118]().
- `pre_rvq_adapter` (Transformer) processes the merged features.
- `downsample` (ResidualDownConv) reduces the frame rate from 50Hz → 12.5Hz.

**Stage 5: Vector Quantization [lines 132-134]**
- `quantizer` (ResidualVQ) applies 8-level residual quantization.
- Output: `codes` (discrete tokens) and `zq` (quantized embeddings).

**Sources:** [legacy/v0.7/XY_Tokenizer/xy_tokenizer/model.py:73-140]()

## Decoding Pipeline

The decoding pipeline reconstructs 32kHz audio waveforms from discrete codes. The `inference_detokenize` method [legacy/v0.7/XY_Tokenizer/xy_tokenizer/model.py:142-175]() implements this reconstruction.

### Decoding Dataflow with Code Entities

```mermaid
graph LR
    Codes["Quantization Codes<br/>codes"]
    RVQ["ResidualVQ<br/>quantizer.decode_codes"]
    PRVQ["Transformer<br/>post_rvq_adapter"]
    US["UpConv<br/>upsample"]
    AD["OmniAudioDecoder<br/>acoustic_decoder"]
    Voc["Vocos<br/>enhanced_vocos"]
    
    Codes -- "inference_detokenize" --> RVQ
    RVQ -- "zq" --> PRVQ
    PRVQ -- "12.5Hz" --> US
    US -- "50Hz" --> AD
    AD -- "100Hz" --> Voc
    Voc -- "y" --> Output["32kHz Waveform"]
```

**Sources:** [legacy/v0.7/XY_Tokenizer/xy_tokenizer/model.py:142-175]()

### Decoding Stage Details

**Stage 1: Code Dequantization [line 153]**
- `quantizer.decode_codes` maps discrete codes back to continuous embeddings `zq` at 12.5Hz.

**Stage 2: Post-Quantization Processing [lines 155-157]**
- `post_rvq_adapter` (Transformer) refines the dequantized representation.

**Stage 3: Hierarchical Upsampling [lines 160-166]**
- `upsample` (UpConv) increases the rate from 12.5Hz → 50Hz.
- `acoustic_decoder` (OmniAudioDecoder) increases the rate from 50Hz → 100Hz.

**Stage 4: Waveform Generation [lines 168-170]**
- `enhanced_vocos` (Vocos vocoder) converts 100Hz features into the final 32kHz audio waveform.

**Sources:** [legacy/v0.7/XY_Tokenizer/xy_tokenizer/model.py:142-175]()

## Component Initialization

The `XY_Tokenizer.__init__` method [legacy/v0.7/XY_Tokenizer/xy_tokenizer/model.py:22-72]() instantiates all components using parameters from the `generator_params` configuration dictionary. 

### Component Configuration Mapping

| Component | Attribute Name | Component Type |
|-----------|---------------|----------------|
| Semantic Encoder | `semantic_encoder` | `OmniAudioEncoder` |
| Acoustic Encoder | `acoustic_encoder` | `OmniAudioEncoder` |
| Quantizer | `quantizer` | `ResidualVQ` |
| Vocoder | `enhanced_vocos` | `Vocos` |
| Feature Extractor | `feature_extractor` | `MelFeatureExtractor` |

**Sources:** [legacy/v0.7/XY_Tokenizer/xy_tokenizer/model.py:22-72]()

## Long Audio Processing

The codec supports processing audio files longer than 30 seconds through a chunking strategy with overlap [legacy/v0.7/XY_Tokenizer/README.md:10]().

### Chunked Encoding and Decoding

- **`encode` method [lines 178-260]**: Splits long waveforms into 30-second chunks with a configurable `overlap_seconds` (default 10s). It processes these chunks in batches, keeping only the valid (non-overlapping) portions of the generated codes.
- **`decode` method [lines 262-348]**: Similarly reconstructs long audio by processing code chunks and stitching the resulting waveforms together, ensuring smooth transitions between segments.

**Sources:** [legacy/v0.7/XY_Tokenizer/xy_tokenizer/model.py:177-348]()

## Model Loading

The `load_from_checkpoint` class method [legacy/v0.7/XY_Tokenizer/xy_tokenizer/model.py:350-371]() provides a standard interface for loading the model:

1. Loads the YAML configuration from `config_path`.
2. Initializes the `XY_Tokenizer` architecture.
3. Loads the state dictionary from the `.ckpt` file, handling cases where the weights are wrapped under a `"generator"` key.

**Sources:** [legacy/v0.7/XY_Tokenizer/xy_tokenizer/model.py:350-371]()

---

# Page: Vector Quantization System

# Vector Quantization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- legacy/v0.7/XY_Tokenizer/config/xy_tokenizer_32k_config.yaml
- legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/quantizer.py

</details>



## Purpose and Scope

This document describes the vector quantization system used within the MOSS-Audio-Tokenizer (XY_Tokenizer). Vector quantization (VQ) converts continuous audio embeddings into discrete codes through learned codebooks, enabling the discrete token representation required by the MossTTSDelay language model architecture.

The system implements two primary classes: `VectorQuantize` for single-layer quantization with EMA (Exponential Moving Average) codebook updates, and `ResidualVQ` for multi-layer residual quantization that progressively refines the quantized representation across 8 quantizer levels (corresponding to the `n_vq` codebooks used in the delay-pattern architecture).

**Sources:** [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/quantizer.py:1-499](), [legacy/v0.7/XY_Tokenizer/config/xy_tokenizer_32k_config.yaml:79-88]()

---

## Architecture Overview

The vector quantization system is organized hierarchically with `ResidualVQ` containing multiple `VectorQuantize` layers. Each layer operates on residual errors from previous quantization steps. In the MOSS-TTSD configuration, 8 quantizers are used to produce the multi-channel tokens.

### System Mapping: Conceptual to Code Entities

```mermaid
graph TB
    subgraph "ResidualVQ Implementation [quantizer.py]"
        Input["Input Features<br/>(B, D, T)"]
        InputProj["input_proj<br/>WNConv1d<br/>input_dim → rvq_dim"]
        
        subgraph "Quantizer Layers"
            Q0["quantizers[0]<br/>VectorQuantize"]
            Q1["quantizers[1]<br/>VectorQuantize"]
            Q2["quantizers[2]<br/>VectorQuantize"]
            QN["quantizers[N-1]<br/>VectorQuantize"]
        end
        
        OutputProj["output_proj<br/>WNConv1d<br/>rvq_dim → output_dim"]
        Output["Quantized Output<br/>(B, D, T)"]
        Codes["Codes<br/>(nq, B, T)"]
    end
    
    subgraph "VectorQuantize Class [quantizer.py]"
        ZE["in_project<br/>input_dim → codebook_dim"]
        CB["codebook buffer<br/>(codebook_size, codebook_dim)"]
        Dist["Distance Calculation<br/>L2 distance to codebook"]
        Indices["Argmin → indices<br/>(B, T)"]
        Decode["decode_code<br/>Embedding lookup"]
        ZQ["out_project<br/>codebook_dim → input_dim"]
        STE["Straight-Through<br/>Estimator"]
    end
    
    Input --> InputProj
    InputProj --> Q0
    Q0 --> |"residual -= z_q"| Q1
    Q1 --> |"residual -= z_q"| Q2
    Q2 --> QN
    QN --> OutputProj
    OutputProj --> Output
    
    Q0 --> Codes
    Q1 --> Codes
    Q2 --> Codes
    
    ZE --> CB
    CB --> Dist
    Dist --> Indices
    Indices --> Decode
    Decode --> STE
    STE --> ZQ
```

**Sources:** [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/quantizer.py:71-255](), [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/quantizer.py:257-493]()

---

## VectorQuantize Class

### Initialization and Configuration

The `VectorQuantize` class implements a single vector quantization layer. It manages a codebook buffer and associated EMA statistics.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `input_dim` | int | - | Input feature dimension |
| `codebook_size` | int | - | Number of vectors (1024 in 32k config) |
| `codebook_dim` | int | - | Dimension of codebook vector (512 in 32k config) |
| `commitment` | float | 1.0 | Weight for commitment loss |
| `decay` | float | 0.99 | EMA decay rate for codebook updates |
| `threshold_ema_dead` | int | 2 | Threshold for detecting dead codes |
| `kmeans_init` | bool | True | Use k-means initialization for codebook |

**Sources:** [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/quantizer.py:72-93](), [legacy/v0.7/XY_Tokenizer/config/xy_tokenizer_32k_config.yaml:79-88]()

### Forward Pass and Gradient Flow

```mermaid
graph TB
    Input["z (B, D, T)"]
    InProj["in_project<br/>WNConv1d projection"]
    ZE["z_e (B, D', T)<br/>Projected encodings"]
    
    Init{"inited buffer?"}
    KMeans["init_codebook<br/>kmeans() clustering"]
    
    Reshape["Rearrange<br/>(B, D', T) → (B*T, D')"]
    Distance["Distance Calculation<br/>L2 Norm (FP32)"]
    ArgMax["indices = argmax(-dist)<br/>(B*T) → (B, T)"]
    
    Lookup["decode_code<br/>F.embedding(indices, codebook)"]
    
    Train{"training mode?"}
    EMA["ema_update()<br/>Update cluster_size & embed_avg"]
    DeadCode["replace_dead_codes()<br/>Re-sample from batch"]
    
    STE["Straight-Through Estimator<br/>z_q = z_e + (z_q - z_e).detach()"]
    OutProj["out_project<br/>WNConv1d projection"]
    
    Input --> InProj
    InProj --> ZE
    ZE --> Init
    Init -->|False| KMeans
    KMeans --> Reshape
    Init -->|True| Reshape
    
    Reshape --> Distance
    Distance --> ArgMax
    ArgMax --> Lookup
    
    Lookup --> Train
    Train -->|Yes| EMA
    EMA --> DeadCode
    Train -->|No| STE
    DeadCode --> STE
    
    STE --> OutProj
    OutProj --> Output["z_q (B, D, T)"]
```

**Implementation Details:**
- **Distance Calculation**: Efficiently computed as `dist = encodings² - 2·encodings·codebook^T + codebook²` [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/quantizer.py:212-217]().
- **Precision**: Operations are forced to `torch.float32` to ensure numerical stability during quantization [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/quantizer.py:201-241]().
- **Straight-Through Estimator (STE)**: Bypasses the non-differentiable argmax by copying gradients from the quantized output directly to the encoder input [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/quantizer.py:240]().

**Sources:** [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/quantizer.py:199-255]()

---

## ResidualVQ Class

### Multi-Layer Residual Flow

`ResidualVQ` stacks multiple `VectorQuantize` layers. In MOSS-TTSD, `num_quantizers` is set to 8 [legacy/v0.7/XY_Tokenizer/config/xy_tokenizer_32k_config.yaml:83](). Each layer quantizes the residual error left by all preceding layers.

```mermaid
graph LR
    subgraph "Residual Quantization Loop"
        R0["residual = input"]
        
        Q0["quantizers[0]"]
        R1["residual -= z_q[0]"]
        
        Q1["quantizers[1]"]
        R2["residual -= z_q[1]"]
        
        QN["quantizers[7]"]
        
        Sum["quantized_out = Σ z_q[i]"]
    end
    
    R0 --> Q0
    Q0 --> R1
    R1 --> Q1
    Q1 --> R2
    R2 --> QN
    QN --> Sum
```

**Sources:** [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/quantizer.py:313-469]()

### Training Dynamics: Dropout and Skipping

To improve robustness and enable variable bitrate generation, the system implements two dropout mechanisms:

1.  **Quantizer Dropout**: During training, a random number of quantizers (between 1 and `num_quantizers`) is selected for a fraction of the batch defined by `quantizer_dropout` [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/quantizer.py:350-369]().
2.  **Skip RVQ**: Entire RVQ blocks can be skipped with a probability `skip_rvq_ratio`, forcing the model to handle unquantized features [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/quantizer.py:337-349]().

**Sources:** [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/quantizer.py:257-274](), [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/quantizer.py:313-469]()

---

## Codebook Management

### EMA Updates and Laplace Smoothing

Instead of gradient descent, codebooks are updated via Exponential Moving Average (EMA). This process aggregates statistics across distributed ranks.

- **Statistics Collection**: The system tracks `cluster_size` (count of assignments) and `embed_avg` (sum of vectors assigned to a code) [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/quantizer.py:121-127]().
- **Distributed Reduction**: If `dist.is_initialized()`, it performs an `all_reduce` on these statistics [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/quantizer.py:130-132]().
- **Laplace Smoothing**: Prevents division by zero and stabilizes rare codes using an `epsilon` value [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/quantizer.py:138-144]().

**Sources:** [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/quantizer.py:121-144]()

### Dead Code Replacement

"Dead codes" are codebook vectors that fall below the `threshold_ema_dead`. These are replaced with random samples from the current batch to maintain codebook utility.

- **Detection**: Uses the `cluster_size` buffer [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/quantizer.py:152]().
- **Replacement**: Rank 0 samples new vectors using `sample_vectors()` and broadcasts them to all other ranks [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/quantizer.py:154-166]().

**Sources:** [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/quantizer.py:19-26](), [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/quantizer.py:146-170]()

---

## Data Flow: Codebook to Tokens

The `ResidualVQ` system bridges the continuous embedding space and the discrete token space used by the `MossTTSDelay` model.

| Stage | Process | Entity |
|-------|---------|--------|
| **Encoding** | Continuous → Discrete | `ResidualVQ.forward()` produces `all_indices` [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/quantizer.py:313]() |
| **Inference** | Generation | `MossTTSDelay` predicts tokens for 8 channels [legacy/v0.7/XY_Tokenizer/config/xy_tokenizer_32k_config.yaml:83]() |
| **Decoding** | Discrete → Continuous | `ResidualVQ.decode_codes()` looks up vectors in `codebook` buffers [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/quantizer.py:471]() |

### K-means Initialization Logic

On the first forward pass, if `kmeans_init` is enabled, the codebook is initialized using the `kmeans()` utility:

```mermaid
graph TD
    A["First Batch Encodings"] --> B{"Is Rank 0?"}
    B -- "Yes" --> C["Run kmeans() for 10 iters"]
    B -- "No" --> D["Zero Tensors"]
    C --> E["dist.broadcast()"]
    D --> E
    E --> F["Update codebook & embed_avg"]
    F --> G["Set inited = True"]
```

**Sources:** [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/quantizer.py:29-68](), [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/quantizer.py:171-198]()

---

# Page: Audio Processing Pipeline

# Audio Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/feature_extractor.py
- legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/modules.py

</details>



## Purpose and Scope

This document covers the audio processing pipeline components within the **MOSS-Audio-Tokenizer** (XY-Tokenizer) system. The pipeline transforms raw audio waveforms through multiple stages: mel-spectrogram extraction, encoder/decoder processing, and final audio reconstruction via vocoding.

The audio processing pipeline consists of five major components:
- **MelFeatureExtractor**: Converts raw audio to mel-spectrogram features [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/feature_extractor.py:12-13]()
- **OmniAudioEncoder**: Encodes mel-spectrograms to latent representations [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/modules.py:260-261]()
- **OmniAudioDecoder**: Decodes latent representations back to mel-spectrograms [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/modules.py:401-402]()
- **Frequency Domain Transformations**: STFT/ISTFT and MDCT/IMDCT operations [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/modules.py:793-1049]()
- **Vocos Vocoder**: Reconstructs audio waveforms from latent features using ConvNeXt blocks [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/modules.py:1579-1580]()

---

## Pipeline Architecture Overview

The following diagram maps the high-level audio flow to the specific classes and modules implemented in the codebase.

```mermaid
flowchart TB
    subgraph "Input Processing"
        RawAudio["Raw Audio Waveform<br/>(B, 1, T_samples)"]
        MelExtractor["MelFeatureExtractor<br/>(feature_extractor.py)"]
        MelSpec["Mel Spectrogram<br/>(B, 80/128, T_frames)"]
    end
    
    subgraph "Encoding Stage"
        AudioEnc["OmniAudioEncoder<br/>(modules.py)"]
        SemEnc["Semantic Path<br/>(Transformer Stack)"]
        AcEnc["Acoustic Path<br/>(Transformer Stack)"]
        Downsample["ResidualDownConv<br/>(50Hz → 12.5Hz)"]
    end
    
    subgraph "Latent Representation"
        Latent["Latent Features<br/>(B, 1280, T_latent)"]
    end
    
    subgraph "Decoding Stage"
        Upsample["UpConv<br/>(12.5Hz → 50Hz)"]
        AudioDec["OmniAudioDecoder<br/>(modules.py)"]
        RecMel["Reconstructed Mel<br/>(B, 128, T_frames)"]
    end
    
    subgraph "Output Processing"
        VocosBackbone["VocosBackbone<br/>(ConvNeXt Blocks)"]
        ISTFTHead["ISTFTHead<br/>(Linear + ISTFT)"]
        OutputAudio["Audio Waveform<br/>(B, 1, T_samples)"]
    end
    
    RawAudio --> MelExtractor
    MelExtractor --> MelSpec
    MelSpec --> AudioEnc
    AudioEnc --> SemEnc
    AudioEnc --> AcEnc
    SemEnc --> Downsample
    AcEnc --> Downsample
    Downsample --> Latent
    
    Latent --> Upsample
    Upsample --> AudioDec
    AudioDec --> RecMel
    RecMel --> VocosBackbone
    VocosBackbone --> ISTFTHead
    ISTFTHead --> OutputAudio
```

**Sources**: [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/feature_extractor.py:12-159](), [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/modules.py:260-513]()

---

## Mel-Spectrogram Feature Extraction

### MelFeatureExtractor

The `MelFeatureExtractor` class implements GPU-accelerated Short-Time Fourier Transform (STFT) with mel-filterbank conversion. It extends HuggingFace's `SequenceFeatureExtractor` [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/feature_extractor.py:12-13]().

**Key Parameters** [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/feature_extractor.py:15-27]():

| Parameter | Default | Description |
|-----------|---------|-------------|
| `feature_size` | 80 | Number of mel-frequency bins |
| `sampling_rate` | 16000 | Audio sampling rate in Hz |
| `hop_length` | 160 | Frame shift (10ms at 16kHz) |
| `n_fft` | 400 | FFT window size (25ms at 16kHz) |
| `chunk_length` | 30 | Maximum audio chunk duration in seconds |

### GPU-Accelerated STFT Implementation

The `_torch_extract_fbank_features` method provides GPU-accelerated computation using `torch.stft` [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/feature_extractor.py:83-115]():

1. **Dithering**: Optional Gaussian noise addition to prevent quantization artifacts [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/feature_extractor.py:93-96]().
2. **STFT**: Uses a Hann window and `return_complex=True` [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/feature_extractor.py:91-100]().
3. **Mel Filtering**: Applies a pre-computed mel filterbank via matrix multiplication [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/feature_extractor.py:103-104]().
4. **Log Compression**: Computes `log10` with a floor of `1e-10` and clamps the dynamic range to 8.0 units below the maximum [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/feature_extractor.py:106-111]().
5. **Normalization**: Scaled to a standard range: `(log_spec + 4.0) / 4.0` [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/feature_extractor.py:112]().

**Sources**: [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/feature_extractor.py:83-116]()

---

## Audio Encoder (OmniAudioEncoder)

The `OmniAudioEncoder` converts mel-spectrograms to latent representations using a two-stage architecture: convolution-based downsampling followed by Transformer processing [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/modules.py:260-280]().

### Convolution-Based Downsampling

The encoder begins with two 1D convolutions that perform feature transformation and temporal downsampling [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/modules.py:288-296]():

1. **Conv1**: Maps `num_mel_bins` to `d_model` with `kernel_size=3`, `padding=1`.
2. **Conv2**: Downsamples by factor of `stride_size` (typically 2) with `kernel_size=3`, `stride=stride_size`, `padding=1`.

### Positional Embedding and Transformer Stack

- **Positional Embedding**: Uses sinusoidal embeddings generated by the `sinusoids` function [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/modules.py:22-29](), registered as a buffer [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/modules.py:298-300]().
- **Transformer Layers**: Stacks `num_hidden_layers` (default 32) of `OmniWhisperTransformerLayer` [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/modules.py:302-304]().
- **Attention**: Employs `VarLenAttention` which handles variable-length sequences via a custom mask [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/modules.py:60-191]().

**Sources**: [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/modules.py:260-398]()

---

## Audio Decoder (OmniAudioDecoder)

The `OmniAudioDecoder` performs the inverse operation, reconstructing mel-spectrograms from latent features using Transformer layers followed by transpose convolutions [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/modules.py:401-420]().

### Upsampling Logic

The decoder uses two `ConvTranspose1d` layers to restore temporal resolution [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/modules.py:427-434]():

1. **Deconv1**: Upsamples by `stride_size` (e.g., 2), mapping `d_model` to `d_model`.
2. **Deconv2**: Maps `d_model` back to `num_mel_bins`.

The output is trimmed to ensure it matches the expected length exactly [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/modules.py:505-508]().

**Sources**: [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/modules.py:401-513]()

---

## Frequency Domain Transformations

### STFT and ISTFT

The pipeline includes dedicated modules for spectral analysis and synthesis:

- **STFT Module**: Computes Short-Time Fourier Transform, returning log-magnitude and phase [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/modules.py:793-834]().
- **ISTFT Module**: A custom implementation of Inverse STFT that supports "same" padding and handles overlap-add operations via `torch.nn.functional.fold` [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/modules.py:837-921]().

### MDCT and IMDCT

Modified Discrete Cosine Transform (MDCT) is provided for critically-sampled frequency representation:

- **MDCT**: Uses a pre-twiddle, FFT, and post-twiddle approach to compute coefficients [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/modules.py:950-981]().
- **IMDCT**: Reconstructs the time-domain signal with perfect reconstruction properties using a mirror-and-conjugate strategy before IFFT [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/modules.py:984-1049]().

**Sources**: [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/modules.py:793-1049]()

---

## Vocos Vocoder

The **Vocos** vocoder is the final stage of the pipeline, converting spectral features into high-fidelity audio waveforms [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/modules.py:1579-1580]().

### Vocos Components

```mermaid
graph LR
    Latent["Latent Features<br/>(B, C, T)"]
    Backbone["VocosBackbone<br/>(ConvNeXt Blocks)"]
    Head["ISTFTHead<br/>(Magnitude & Phase)"]
    Audio["Reconstructed Audio<br/>(B, 1, Samples)"]
    
    Latent --> Backbone
    Backbone --> Head
    Head --> Audio
```

- **VocosBackbone**: Consists of multiple `ConvNeXtBlock` layers [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/modules.py:1475-1539](). Each block uses depthwise convolution, LayerNorm, and pointwise linear expansions [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/modules.py:1224-1283]().
- **ISTFTHead**: Projects backbone features to STFT parameters. It splits the output into magnitude and phase, then performs ISTFT to generate the waveform [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/modules.py:1067-1116]().

**Sources**: [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/modules.py:1067-1608]()

---

## Downsampling and Upsampling Modules

### ResidualDownConv
This module performs temporal downsampling (typically 4x) using a gated activation mechanism and residual connections [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/modules.py:516-574](). It reshapes the input sequence to pack temporal information into the channel dimension before a linear projection [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/modules.py:553-557]().

### UpConv
A simple `ConvTranspose1d` wrapper that performs the inverse temporal expansion, mapping the packed channel representation back to the original `d_model` dimension [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/modules.py:576-612]().

**Sources**: [legacy/v0.7/XY_Tokenizer/xy_tokenizer/nn/modules.py:516-612]()

---

# Page: Encoding and Decoding

# Encoding and Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- legacy/v0.7/XY_Tokenizer/inference.py
- legacy/v0.7/XY_Tokenizer/utils/helpers.py

</details>



This document explains the XY_Tokenizer (MOSS-Audio-Tokenizer) encoding and decoding methods that convert audio waveforms to discrete token representations and reconstruct audio from these tokens. The system provides both low-level methods (`inference_tokenize`, `inference_detokenize`) for single-pass operations and high-level methods (`encode`, `decode`) with chunking support for audio exceeding 30 seconds.

## Overview

The `XY_Tokenizer` class provides four primary methods for audio codec operations:

| Method | Purpose | Input Limit | Chunking |
|--------|---------|-------------|----------|
| `inference_tokenize` | Convert waveforms to codes | ≤30 seconds | No |
| `inference_detokenize` | Convert codes to waveforms | ≤30 seconds worth | No |
| `encode` | High-level encoding | Unlimited | Yes (30s chunks) |
| `decode` | High-level decoding | Unlimited | Yes (30s chunks) |

**Core Design:**
- **Low-level methods** process audio in a single forward pass through the neural network.
- **High-level methods** split long audio into overlapping chunks, process each chunk, and concatenate valid portions.
- **12.5Hz token rate**: ~375 tokens for 30 seconds of audio.
- **Overlap mechanism**: Configurable overlap (default 10s) reduces boundary artifacts.

Sources: [legacy/v0.7/XY_Tokenizer/xy_tokenizer/model.py:73-348]()

## Core Encoding: inference_tokenize

The `inference_tokenize` method converts audio waveforms to discrete token codes in a single forward pass.

```mermaid
flowchart TD
    Input["x: (B, 1, T)<br/>input_lengths: (B,)"] --> FeatureExtract["MelFeatureExtractor"]
    FeatureExtract --> InputMel["input_mel: (B, D, 3000)<br/>100Hz frames"]
    
    InputMel --> SemEnc["semantic_encoder<br/>100Hz → 50Hz"]
    InputMel --> AcEnc["acoustic_encoder<br/>100Hz → 50Hz"]
    
    SemEnc --> SemAdapter["semantic_encoder_adapter<br/>50Hz"]
    SemAdapter --> Concat["Concatenate channels"]
    AcEnc --> Concat
    
    Concat --> PreRVQ["pre_rvq_adapter<br/>50Hz"]
    PreRVQ --> Downsample["downsample<br/>50Hz → 12.5Hz"]
    Downsample --> Quantizer["ResidualVQ<br/>8-level quantization"]
    
    Quantizer --> Output["Output:<br/>zq: (B, D, T)<br/>codes: (nq, B, T)<br/>codes_lengths: (B,)"]
```

**inference_tokenize Data Flow**

**Input Specifications:**
- `x`: Waveform tensor with shape `(B, 1, T)` where T ≤ 30s × sample_rate [legacy/v0.7/XY_Tokenizer/xy_tokenizer/model.py:73-75]().
- `input_lengths`: Valid length for each sample in batch, shape `(B,)` [legacy/v0.7/XY_Tokenizer/xy_tokenizer/model.py:76]().
- Operates under `@torch.inference_mode()` for efficiency [legacy/v0.7/XY_Tokenizer/xy_tokenizer/model.py:86]().

**Processing Steps:**
1. **Feature Extraction**: Convert waveforms to mel spectrograms at 100Hz frame rate using `MelFeatureExtractor` [legacy/v0.7/XY_Tokenizer/xy_tokenizer/model.py:89-99]().
2. **Dual-Channel Encoding**: Process mel features through both semantic and acoustic encoders, each downsampling from 100Hz to 50Hz [legacy/v0.7/XY_Tokenizer/xy_tokenizer/model.py:101-115]().
3. **Channel Concatenation**: Combine semantic and acoustic representations [legacy/v0.7/XY_Tokenizer/xy_tokenizer/model.py:118-121]().
4. **Pre-Quantization Adaptation**: Apply transformer adapter at 50Hz [legacy/v0.7/XY_Tokenizer/xy_tokenizer/model.py:123-126]().
5. **Downsampling**: Reduce from 50Hz to 12.5Hz via `ResidualDownConv` [legacy/v0.7/XY_Tokenizer/xy_tokenizer/model.py:128-130]().
6. **Vector Quantization**: Apply 8-level residual VQ to produce discrete codes [legacy/v0.7/XY_Tokenizer/xy_tokenizer/model.py:132-134]().

Sources: [legacy/v0.7/XY_Tokenizer/xy_tokenizer/model.py:73-140]()

## Core Decoding: inference_detokenize

The `inference_detokenize` method reconstructs audio waveforms from discrete token codes.

```mermaid
flowchart TD
    Input["codes: (nq, B, T)<br/>codes_lengths: (B,)"] --> DecodeRVQ["quantizer.decode_codes<br/>Codes → Embeddings"]
    DecodeRVQ --> ZQ["zq: (B, D, T)<br/>12.5Hz"]
    
    ZQ --> PostRVQ["post_rvq_adapter<br/>12.5Hz"]
    PostRVQ --> Upsample["upsample<br/>12.5Hz → 50Hz"]
    Upsample --> AcDecoder["acoustic_decoder<br/>50Hz → 100Hz"]
    AcDecoder --> Vocos["enhanced_vocos<br/>100Hz → 16kHz"]
    
    Vocos --> Output["Output:<br/>y: (B, 1, T)<br/>output_length: (B,)"]
```

**inference_detokenize Data Flow**

**Input Specifications:**
- `codes`: Discrete quantization codes with shape `(nq, B, T)` where nq=8 [legacy/v0.7/XY_Tokenizer/xy_tokenizer/model.py:142-144]().
- `codes_lengths`: Valid code length for each sample, shape `(B,)` [legacy/v0.7/XY_Tokenizer/xy_tokenizer/model.py:145]().

**Processing Steps:**
1. **Code Decoding**: Convert discrete codes to continuous embeddings via `quantizer.decode_codes` [legacy/v0.7/XY_Tokenizer/xy_tokenizer/model.py:153]().
2. **Post-Quantization Adaptation**: Apply transformer adapter at 12.5Hz [legacy/v0.7/XY_Tokenizer/xy_tokenizer/model.py:155-157]().
3. **Upsampling**: Increase from 12.5Hz to 50Hz via `UpConv` [legacy/v0.7/XY_Tokenizer/xy_tokenizer/model.py:160-162]().
4. **Acoustic Decoding**: Further upsample from 50Hz to 100Hz through `acoustic_decoder` [legacy/v0.7/XY_Tokenizer/xy_tokenizer/model.py:164-166]().
5. **Vocoding**: Convert 100Hz acoustic features to waveform using `enhanced_vocos` [legacy/v0.7/XY_Tokenizer/xy_tokenizer/model.py:168-170]().

Sources: [legacy/v0.7/XY_Tokenizer/xy_tokenizer/model.py:142-175]()

## Long Audio Handling: encode Method

The `encode` method handles audio longer than 30 seconds by splitting it into overlapping chunks.

```mermaid
flowchart TD
    Input["wav_list: B * (T,)<br/>overlap_seconds=10"] --> CalcParams["Calculate chunk parameters:<br/>chunk_size = 30s samples<br/>duration_size = 20s samples<br/>code_duration_length = codes per 20s"]
    
    CalcParams --> PrepBatch["Prepare batch tensor:<br/>wav_tensor: (B, 1, max_length)"]
    PrepBatch --> ChunkLoop["For each 30s chunk"]
    
    ChunkLoop --> ExtractChunk["Extract chunk:<br/>start:end slice"]
    ExtractChunk --> EncodeChunk["inference_tokenize<br/>chunk → codes"]
    EncodeChunk --> ExtractValid["Extract valid portion:<br/>first 20s of codes"]
    ExtractValid --> AppendCodes["Append to codes_list"]
    
    AppendCodes --> MoreChunks{"More chunks?"}
    MoreChunks -->|Yes| ChunkLoop
    MoreChunks -->|No| Concatenate["Concatenate all chunks<br/>along time dimension"]
    
    Concatenate --> Trim["Trim to actual lengths<br/>per sample"]
    Trim --> Output["Output:<br/>codes_list: B * (nq, T)"]
```

**Processing Logic:**
1. **Parameter Calculation**: Determine chunk sizes in samples and code lengths [legacy/v0.7/XY_Tokenizer/xy_tokenizer/model.py:188-202]().
2. **Batch Tensor Preparation**: Pad all waveforms to maximum length in batch [legacy/v0.7/XY_Tokenizer/xy_tokenizer/model.py:204-213]().
3. **Chunk Extraction**: Process consecutive 30-second windows with 20-second stride [legacy/v0.7/XY_Tokenizer/xy_tokenizer/model.py:215-225]().
4. **Encoding**: Call `inference_tokenize` on each chunk [legacy/v0.7/XY_Tokenizer/xy_tokenizer/model.py:228-232]().
5. **Valid Portion Extraction**: Keep only the non-overlapped portion of codes [legacy/v0.7/XY_Tokenizer/xy_tokenizer/model.py:234-245]().

Sources: [legacy/v0.7/XY_Tokenizer/xy_tokenizer/model.py:177-260]()

## Audio Processing Interface

The processor uses `encode_audios_from_wav` as a high-level interface to convert raw audio files into tokens.

### encode_audios_from_wav Workflow

This method automates the loading and encoding process for multiple files:
1. **Audio Loading**: Uses `load_audio` to read files, normalize to mono, and resample to the codec's `input_sample_rate` [legacy/v0.7/XY_Tokenizer/utils/helpers.py:87-105]().
2. **Encoding**: Invokes `generator.encode` with specified `overlap_seconds` [legacy/v0.7/XY_Tokenizer/inference.py:84]().
3. **Result Collection**: Returns a list of code tensors, one per input file [legacy/v0.7/XY_Tokenizer/inference.py:85]().

### Audio Loading and Resampling

The utility functions in `helpers.py` ensure consistent audio input:

| Function | Role | Code Reference |
|----------|------|----------------|
| `load_audio` | Loads file, averages channels to mono, resamples, and returns `(1, 1, T)` tensor. | [legacy/v0.7/XY_Tokenizer/utils/helpers.py:87-105]() |
| `load_and_resample_audio` | Simplified loading and resampling returning a squeezed tensor. | [legacy/v0.7/XY_Tokenizer/utils/helpers.py:61-67]() |
| `save_audio` | Saves waveform tensor to disk using `torchaudio.save` with 16-bit PCM encoding. | [legacy/v0.7/XY_Tokenizer/utils/helpers.py:108-117]() |

### Inference Script Example

The `inference.py` script demonstrates the full pipeline:

```python
# Load codec model
generator = XY_Tokenizer.load_from_checkpoint(...)

# Load audio files
wav_list = [load_audio(path, target_sample_rate=generator.input_sample_rate)...]

# Encode (Long audio supported via chunking)
encode_result = generator.encode(wav_list, overlap_seconds=10)
codes_list = encode_result["codes_list"]

# Decode (Long audio supported via chunking)
decode_result = generator.decode(codes_list, overlap_seconds=10)
syn_wav_list = decode_result["syn_wav_list"]
```
Sources: [legacy/v0.7/XY_Tokenizer/inference.py:46-93]()

## Overlap and Chunking Strategy

The overlap mechanism in `encode` and `decode` methods reduces boundary artifacts in long audio generation.

**Overlap Processing:**
- **Chunk size**: 30 seconds (maximum context for the model).
- **Overlap**: 10 seconds (default).
- **Valid duration**: 20 seconds (the portion of output kept from each chunk).

**Implementation Details:**
- During `encode`, the system calculates `duration_size` as `(30 - overlap_seconds) * sample_rate` [legacy/v0.7/XY_Tokenizer/xy_tokenizer/model.py:188-195]().
- For `decode`, it calculates the corresponding `duration_code_length` based on the downsample rate [legacy/v0.7/XY_Tokenizer/xy_tokenizer/model.py:273-282]().

Sources: [legacy/v0.7/XY_Tokenizer/xy_tokenizer/model.py:177-348]()

## System Integration Diagram

The following diagram bridges the high-level logic to the specific code entities used in the encoding/decoding pipeline.

```mermaid
graph LR
    subgraph "Input Layer"
        WAV["WAV Files"]
        LA["load_audio()"]
    end

    subgraph "XY_Tokenizer (Code Entity)"
        ENC["encode()"]
        DEC["decode()"]
        IT["inference_tokenize()"]
        ID["inference_detokenize()"]
    end

    subgraph "Processing Components"
        RVQ["ResidualVQ"]
        VOC["Vocos (Vocoder)"]
        SEM["semantic_encoder"]
        ACO["acoustic_encoder"]
    end

    WAV --> LA
    LA --> ENC
    ENC --> IT
    IT --> SEM & ACO
    SEM & ACO --> RVQ
    RVQ --> ID
    ID --> DEC
    ID --> VOC
    DEC --> OUT["Reconstructed Audio"]
```

Sources: [legacy/v0.7/XY_Tokenizer/xy_tokenizer/model.py:13-52](), [legacy/v0.7/XY_Tokenizer/inference.py:46-93](), [legacy/v0.7/XY_Tokenizer/utils/helpers.py:87-105]()

---

# Page: Configuration and Loading

# Configuration and Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- legacy/v0.7/XY_Tokenizer/config/MOSS_TTSD_tokenizer.yaml
- legacy/v0.7/XY_Tokenizer/config/xy_tokenizer_32k_config.yaml
- legacy/v0.7/XY_Tokenizer/config/xy_tokenizer_config.yaml

</details>



This document covers the configuration system and model loading mechanisms for the MOSS-Audio-Tokenizer (also referred to as XY_Tokenizer). It explains how configuration parameters are structured, how the model initializes from these parameters, and how to load trained checkpoints. For information about the codec architecture and model implementation, see page 5.1. For details about encoding and decoding operations, see page 5.4.

## Configuration System Overview

The MOSS-Audio-Tokenizer uses YAML configuration files to define all model parameters, which are loaded and passed to the model's `__init__` method during initialization. The system supports multiple audio quality tiers by adjusting upsampling rates and vocoder parameters.

### Available Configurations

| Configuration File | Output Sample Rate | Input Sample Rate | Use Case |
|-------------------|-------------------|-------------------|----------|
| `xy_tokenizer_config.yaml` | 24 kHz | 16 kHz | Standard quality |
| `xy_tokenizer_32k_config.yaml` | 32 kHz | 16 kHz | Premium quality |
| `MOSS_TTSD_tokenizer.yaml` | 32 kHz | 16 kHz | Default MOSS-TTSD configuration |

These configurations are loaded by the `load_from_checkpoint` classmethod and passed to the model constructor as `generator_params`.

Sources: [legacy/v0.7/XY_Tokenizer/config/xy_tokenizer_config.yaml:1-8](), [legacy/v0.7/XY_Tokenizer/config/xy_tokenizer_32k_config.yaml:1-8](), [legacy/v0.7/XY_Tokenizer/config/MOSS_TTSD_tokenizer.yaml:1-5]()

**Configuration Structure Overview**
```mermaid
graph TB
    subgraph "Configuration Root"
        CONFIG["xy_tokenizer_config.yaml"]
        SAMPLE_RATES["Sample Rate Settings"]
        GENERATOR["generator_params"]
    end
    
    subgraph "Feature Processing"
        FEATURE_EXT["feature_extractor_kwargs"]
        MEL_SPECS["Mel-spectrogram Parameters"]
    end
    
    subgraph "Dual-Channel Encoding"
        SEM_ENC["semantic_encoder_kwargs"]
        SEM_ADAPT["semantic_encoder_adapter_kwargs"]
        ACO_ENC["acoustic_encoder_kwargs"]
    end
    
    subgraph "Quantization Pipeline"
        PRE_RVQ["pre_rvq_adapter_kwargs"]
        DOWNSAMPLE["downsample_kwargs"]
        QUANTIZER["quantizer_kwargs"]
        POST_RVQ["post_rvq_adapter_kwargs"]
        UPSAMPLE["upsample_kwargs"]
    end
    
    subgraph "Audio Reconstruction"
        ACO_DEC["acoustic_decoder_kwargs"]
        VOCOS["vocos_kwargs"]
    end
    
    CONFIG --> SAMPLE_RATES
    CONFIG --> GENERATOR
    GENERATOR --> FEATURE_EXT
    GENERATOR --> SEM_ENC
    GENERATOR --> SEM_ADAPT
    GENERATOR --> ACO_ENC
    GENERATOR --> PRE_RVQ
    GENERATOR --> DOWNSAMPLE
    GENERATOR --> QUANTIZER
    GENERATOR --> POST_RVQ
    GENERATOR --> UPSAMPLE
    GENERATOR --> ACO_DEC
    GENERATOR --> VOCOS
    
    FEATURE_EXT --> MEL_SPECS
```

## Model Loading Process

The `XY_Tokenizer` class provides a `load_from_checkpoint` classmethod for loading pretrained models from configuration and checkpoint files. This method is the primary entry point for initializing the codec within the `AutoProcessor` or inference scripts.

**Model Loading Flow**
```mermaid
flowchart TD
    CONFIG["xy_tokenizer_config.yaml<br/>YAML configuration file"]
    CKPT["checkpoint.pth<br/>Model weights"]
    LOAD["XY_Tokenizer.load_from_checkpoint()"]
    PARSE["yaml.safe_load()<br/>Parse YAML config"]
    INIT["XY_Tokenizer(generator_params)<br/>Initialize model structure"]
    WEIGHTS["torch.load(ckpt_path)<br/>Load checkpoint"]
    CHECK{{"'generator' key<br/>in checkpoint?"}}
    LOAD_GEN["load_state_dict(checkpoint['generator'])"]
    LOAD_DIRECT["load_state_dict(checkpoint)"]
    MODEL["Initialized XY_Tokenizer model"]
    
    CONFIG --> LOAD
    CKPT --> LOAD
    LOAD --> PARSE
    PARSE --> INIT
    LOAD --> WEIGHTS
    INIT --> CHECK
    WEIGHTS --> CHECK
    CHECK -->|Yes| LOAD_GEN
    CHECK -->|No| LOAD_DIRECT
    LOAD_GEN --> MODEL
    LOAD_DIRECT --> MODEL
```

The loading process handles two checkpoint formats: those with a `'generator'` key (typically from training checkpoints that include optimizer state) and those without (model-only checkpoints).

Sources: [legacy/v0.7/XY_Tokenizer/config/xy_tokenizer_config.yaml:1-8]()

## Model Initialization Parameters

The `__init__` method constructs the complete architecture from `generator_params`, initializing all encoder, decoder, quantizer, and vocoder components.

**Initialization Parameter Flow**
```mermaid
graph TB
    GP["generator_params<br/>from config YAML"]
    
    subgraph "Basic Parameters"
        ISR["input_sample_rate"]
        OSR["output_sample_rate"]
        EDR["encoder_downsample_rate"]
        DUR["decoder_upsample_rate"]
    end
    
    subgraph "Component Initialization"
        SEM_ENC["semantic_encoder = OmniAudioEncoder(**semantic_encoder_kwargs)"]
        SEM_ADA["semantic_encoder_adapter = Transformer(**semantic_encoder_adapter_kwargs)"]
        ACO_ENC["acoustic_encoder = OmniAudioEncoder(**acoustic_encoder_kwargs)"]
        PRE_RVQ["pre_rvq_adapter = Transformer(**pre_rvq_adapter_kwargs)"]
        DOWN["downsample = ResidualDownConv(**downsample_kwargs)"]
        QUANT["quantizer = ResidualVQ(**quantizer_kwargs)"]
        POST_RVQ["post_rvq_adapter = Transformer(**post_rvq_adapter_kwargs)"]
        UP["upsample = UpConv(**upsample_kwargs)"]
        ACO_DEC["acoustic_decoder = OmniAudioDecoder(**acoustic_decoder_kwargs)"]
        VOCOS["enhanced_vocos = Vocos(**vocos_kwargs)"]
        FE["feature_extractor = MelFeatureExtractor(**feature_extractor_kwargs)"]
    end
    
    GP --> ISR
    GP --> OSR
    GP --> EDR
    GP --> DUR
    
    GP --> SEM_ENC
    GP --> SEM_ADA
    GP --> ACO_ENC
    GP --> PRE_RVQ
    GP --> DOWN
    GP --> QUANT
    GP --> POST_RVQ
    GP --> UP
    GP --> ACO_DEC
    GP --> VOCOS
    GP --> FE
```

### Key Parameters and Downsampling

The following parameters are extracted at initialization and define the temporal resolution of the tokens:

| Attribute | Config Key | Purpose |
|-----------|-----------|---------|
| `input_sample_rate` | `input_sample_rate` | Input audio sample rate (16000) |
| `output_sample_rate` | `output_sample_rate` | Output audio sample rate (24000/32000) |
| `downsample_rate` | `encoder_downsample_rate` | Total encoding downsampling factor (1280) |
| `n_vq` | `quantizer_kwargs["num_quantizers"]` | Number of quantizer levels (8) |
| `audio_pad_code` | N/A | Padding token index (usually 1024) |

The `downsample_rate` of 1280 relative to 16kHz input results in a token rate of 12.5Hz (16000 / 1280).

Sources: [legacy/v0.7/XY_Tokenizer/config/xy_tokenizer_config.yaml:7-8](), [legacy/v0.7/XY_Tokenizer/config/xy_tokenizer_config.yaml:83]()

## Core Configuration Structure

### Sample Rate Configuration

The fundamental audio processing parameters are defined at the root level using YAML anchors for consistency.

```yaml
input_sample_rate: &input_sample_rate 16000
output_sample_rate: &output_sample_rate 32000
```

The `encoder_downsample_rate` and `decoder_upsample_rate` parameters in `generator_params` are calculated to ensure proper audio resolution handling. For 32kHz output, the upsample rate is 2560 (12.5Hz * 2560 = 32000Hz).

Sources: [legacy/v0.7/XY_Tokenizer/config/xy_tokenizer_32k_config.yaml:1-8]()

### Feature Extractor Configuration

The `feature_extractor_kwargs` section defines mel-spectrogram computation parameters.

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `chunk_length` | 30 | Maximum audio length in seconds |
| `feature_size` | 80 | Number of mel bins |
| `hop_length` | 160 | STFT hop size (10ms at 16kHz) |
| `n_fft` | 400 | FFT window size |
| `n_samples` | 480000 | Maximum samples (30s × 16kHz) |
| `nb_max_frames` | 3000 | Maximum feature frames |

Sources: [legacy/v0.7/XY_Tokenizer/config/xy_tokenizer_config.yaml:10-20]()

## Quantization Pipeline Configuration

### RVQ Quantizer Configuration

The Residual Vector Quantization (RVQ) system uses multiple codebooks to encode audio tokens efficiently:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `num_quantizers` | 8 | Number of RVQ codebooks (used for delay-pattern) |
| `codebook_size` | 1024 | Codes per codebook |
| `codebook_dim` | 512 | Codebook vector dimension |
| `input_dim` | 3072 | Input feature dimension to quantizer |
| `output_dim` | 3072 | Output feature dimension from quantizer |

This configuration provides 8 × log₂(1024) = 80 bits per frame at 12.5Hz.

Sources: [legacy/v0.7/XY_Tokenizer/config/xy_tokenizer_config.yaml:79-87]()

### Vocos Vocoder Configuration

The Vocos neural vocoder converts mel-spectrograms to final audio waveforms. Configuration differs between the two provided setups:

**24kHz Configuration:**
```yaml
vocos_kwargs:
    input_channels: 80
    n_fft: 960
    hop_size: 240
```

**32kHz Configuration:**
```yaml  
vocos_kwargs:
    input_channels: 80
    n_fft: 1280
    hop_size: 320
```

Sources: [legacy/v0.7/XY_Tokenizer/config/xy_tokenizer_config.yaml:117-124](), [legacy/v0.7/XY_Tokenizer/config/xy_tokenizer_32k_config.yaml:117-124]()

## Integration with AutoProcessor

In the MOSS-TTSD system, the `codec_path` parameter used in `AutoProcessor` points to the directory containing both the checkpoint and the corresponding YAML configuration. The processor uses these files to initialize the `XY_Tokenizer` instance required for encoding reference audios and decoding generated tokens.

**Processor Initialization Code Space**
```mermaid
graph LR
    subgraph "AutoProcessor"
        AP_INIT["from_pretrained(model_path, codec_path)"]
        AP_CODEC["self.codec = XY_Tokenizer.load_from_checkpoint(...)"]
    end
    
    subgraph "Filesystem"
        DIR["codec_path directory"]
        CKPT_FILE["pytorch_model.bin / model.pth"]
        CONF_FILE["config.yaml"]
    end
    
    AP_INIT --> DIR
    DIR --> CKPT_FILE
    DIR --> CONF_FILE
    CONF_FILE --> AP_CODEC
    CKPT_FILE --> AP_CODEC
```

Sources: [legacy/v0.7/XY_Tokenizer/config/MOSS_TTSD_tokenizer.yaml:1-5]()

---

# Page: Fine-tuning System

# Fine-tuning System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- legacy/v0.7/README.md
- legacy/v0.7/finetune/finetune_workflow.py

</details>



## Purpose and Scope

The Fine-tuning System provides comprehensive functionality for customizing and adapting the MOSS-TTSD model to specific voices, datasets, and use cases. This system supports both full parameter fine-tuning and parameter-efficient LoRA (Low-Rank Adaptation) fine-tuning methods. The system handles the complete training pipeline from data loading through model checkpointing and final model export.

For information about data preprocessing and preparation, see [Data Preprocessing](#6.1). For details about the core model architecture being fine-tuned, see [MossTTSDelay Model](#4).

## Fine-tuning System Architecture

The fine-tuning system is built around the HuggingFace Transformers training framework with custom components for handling the multi-channel audio token sequences used by MOSS-TTSD.

```mermaid
graph TB
    subgraph "Configuration Layer"
        TrainingConfig["training_config.yaml<br/>Training Parameters"]
        LoRAConfig["lora_config.yaml<br/>LoRA Parameters"] 
        WorkflowConfig["finetune_config.yaml<br/>Workflow Settings"]
    end
    
    subgraph "Data Processing"
        PickleData["*.pkl Files<br/>Preprocessed Training Data"]
        MetasData["*_metas.npy<br/>Data Index Arrays"]
        LazySupervisedDataset["LazySupervisedDataset<br/>Dataset Loader"]
        DataCollatorForSupervisedDataset["DataCollatorForSupervisedDataset<br/>Batch Collator"]
    end
    
    subgraph "Model Components"
        BaseModel["AsteroidTTSInstruct<br/>fnlp/MOSS-TTSD-v0.5"]
        LoRAModel["PEFT LoRA Model<br/>get_peft_model()"]
        AutoTokenizer["AutoTokenizer<br/>Text Processing"]
    end
    
    subgraph "Training Framework"
        Trainer["HF Transformers Trainer<br/>Training Loop"]
        TrainingArguments["TrainingArguments<br/>Training Configuration"]
        GradientCheckpointing["Gradient Checkpointing<br/>Memory Optimization"]
    end
    
    subgraph "Output"
        CheckpointDir["Checkpoint Directory<br/>Intermediate Saves"]
        FinalModel["Fine-tuned Model<br/>Complete or Merged"]
        TensorBoard["TensorBoard Logs<br/>Training Metrics"]
    end
    
    TrainingConfig --> TrainingArguments
    LoRAConfig --> LoRAModel
    WorkflowConfig --> BaseModel
    
    PickleData --> LazySupervisedDataset
    MetasData --> LazySupervisedDataset
    LazySupervisedDataset --> DataCollatorForSupervisedDataset
    
    BaseModel --> LoRAModel
    BaseModel --> Trainer
    LoRAModel --> Trainer
    AutoTokenizer --> DataCollatorForSupervisedDataset
    
    TrainingArguments --> Trainer
    DataCollatorForSupervisedDataset --> Trainer
    GradientCheckpointing --> BaseModel
    GradientCheckpointing --> LoRAModel
    
    Trainer --> CheckpointDir
    Trainer --> TensorBoard
    LoRAModel --> FinalModel
    BaseModel --> FinalModel
```

Sources: [legacy/v0.7/finetune/finetune.py:1-299](), [legacy/v0.7/finetune/finetune_workflow.py:1-113]()

## Fine-tuning Workflow Process

The complete fine-tuning process involves data preparation, model initialization, training execution, and model export. The `finetune_workflow.py` script automates these steps.

```mermaid
flowchart TD
    subgraph "Workflow Entry Points"
        DirectFT["finetune.py<br/>Direct Fine-tuning"]
        WorkflowFT["finetune_workflow.py<br/>Complete Workflow"]
    end
    
    subgraph "Configuration Loading"
        LoadYAML["yaml.safe_load()<br/>Config Parsing"]
        ValidateConfig["Configuration Validation<br/>Path Checks"]
    end
    
    subgraph "Data Pipeline" 
        DataPreprocess["data_preprocess.process_data()<br/>JSONL to PKL Conversion"]
        LoadDataset["LazySupervisedDataset.__init__()<br/>Load Training Data"]
        DataCollation["DataCollatorForSupervisedDataset<br/>Batch Processing"]
    end
    
    subgraph "Model Initialization"
        LoadModel["AsteroidTTSInstruct.from_pretrained()<br/>Load Base Model"]
        ConfigureWeights["model.set_weights([8,2,1,1,1,1,1,1])<br/>Channel Weight Setup"]
        LoRASetup["get_peft_model(model, lora_config)<br/>LoRA Wrapper"]
        GradCheckpoint["model.gradient_checkpointing_enable()<br/>Memory Optimization"]
    end
    
    subgraph "Training Execution"
        CreateTrainer["Trainer(model, args, data_collator)<br/>HF Trainer Setup"]
        TrainLoop["trainer.train()<br/>Training Loop"]
        Checkpointing["save_steps Checkpoints<br/>Periodic Model Saves"]
    end
    
    subgraph "Model Export"
        LoRAMerge["model.merge_and_unload()<br/>Merge LoRA Weights"]
        SaveModel["model.save_pretrained()<br/>Export Final Model"]
        SaveTokenizer["tokenizer.save_pretrained()<br/>Export Tokenizer"]
    end
    
    WorkflowFT --> LoadYAML
    DirectFT --> LoadYAML
    LoadYAML --> ValidateConfig
    ValidateConfig --> DataPreprocess
    DataPreprocess --> LoadDataset
    LoadDataset --> DataCollation
    
    ValidateConfig --> LoadModel
    LoadModel --> ConfigureWeights
    ConfigureWeights --> LoRASetup
    ConfigureWeights --> GradCheckpoint
    LoRASetup --> GradCheckpoint
    
    DataCollation --> CreateTrainer
    GradCheckpoint --> CreateTrainer
    CreateTrainer --> TrainLoop
    TrainLoop --> Checkpointing
    
    TrainLoop --> LoRAMerge
    TrainLoop --> SaveModel
    LoRAMerge --> SaveModel
    SaveModel --> SaveTokenizer
```

For details on the automated execution, see [Workflow Automation](#6.4).

Sources: [legacy/v0.7/finetune/finetune_workflow.py:14-112](), [legacy/v0.7/finetune/finetune.py:118-248]()

## Core Training Components

### LazySupervisedDataset

The `LazySupervisedDataset` class handles efficient loading of preprocessed training data from pickle files with memory optimization. It uses byte offset pointers from `*_metas.npy` files to load samples on-demand, which is critical for large-scale training.

For implementation details, see [Training Implementation](#6.2).

Sources: [legacy/v0.7/finetune/finetune.py:24-76]()

### DataCollatorForSupervisedDataset

The `DataCollatorForSupervisedDataset` handles batching and padding of variable-length sequences with multi-channel support. It ensures proper padding structure where channel 0 uses `pad_token_id` and other channels use a `filler_token_id` (defaulting to 1024).

Sources: [legacy/v0.7/finetune/finetune.py:78-116]()

## Training Modes

### Full Parameter Fine-tuning

Full fine-tuning trains all parameters of the `AsteroidTTSInstruct` model. This mode is memory-intensive and typically requires gradient checkpointing and multi-GPU setups via `torchrun`.

For configuration and multi-GPU setup, see [Training Implementation](#6.2).

Sources: [legacy/v0.7/finetune/finetune.py:124-144](), [legacy/v0.7/finetune/finetune.py:199-220]()

### LoRA Fine-tuning

LoRA (Low-Rank Adaptation) provides parameter-efficient fine-tuning by only training low-rank decomposition matrices. This significantly reduces VRAM requirements and allows for training on consumer-grade hardware. The system supports rank-stabilized LoRA (`use_rslora`) and target modules across the attention and MLP layers.

For adapter configuration and merging, see [LoRA Fine-tuning](#6.3).

Sources: [legacy/v0.7/finetune/finetune.py:146-192](), [legacy/v0.7/finetune/finetune.py:234-242]()

## Sub-pages

- [Data Preprocessing](#6.1) — Converting JSONL datasets to memory-mapped PKL format.
- [Training Implementation](#6.2) — Details on the training loop, datasets, and multi-GPU setup.
- [LoRA Fine-tuning](#6.3) — Configuration and management of parameter-efficient adapters.
- [Workflow Automation](#6.4) — End-to-end automation with `finetune_workflow.py`.

---

# Page: Data Preprocessing

# Data Preprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- legacy/v0.7/finetune/data_preprocess.py

</details>



This page documents the data preprocessing pipeline used to prepare training data for fine-tuning MOSS-TTSD models. The preprocessing system converts raw audio files and text transcripts into a tokenized format suitable for training the `MossTTSDelay` model. This process ensures efficient data loading through memory-mapped indexing during the training phase.

## Input Data Formats

The preprocessing system supports two distinct JSONL input formats, handled by the `process_data()` function in [legacy/v0.7/finetune/data_preprocess.py:186-311]().

### Format 1: Single Audio File

```json
{
  "file_path": "path/to/audio.wav",
  "full_transcript": "[S1]Hello there[S2]Hi, how are you?"
}
```

This format expects a single audio file containing the complete dialogue with speaker tags (`[S1]`, `[S2]`) marking different speakers in the transcript.

### Format 2: Separate Audio Files (Voice Cloning)

```json
{
  "reference_audio": "path/to/speaker1.wav", 
  "reference_text": "[S1]Hello there",
  "audio": "path/to/speaker2.wav",
  "text": "[S2]Hi, how are you?"
}
```

This format processes two separate audio files (a reference prompt and the target content) and concatenates their corresponding token segments during preprocessing.

**Input Format Processing Flow**

```mermaid
flowchart TD
    JSONL["JSONL Input File"]
    FORMAT1["Format 1: Single Audio<br/>(file_path + full_transcript)"]
    FORMAT2["Format 2: Dual Audio<br/>(reference_audio + audio)"]
    
    JSONL --> FORMAT1
    JSONL --> FORMAT2
    
    FORMAT1 --> LOAD1["load_audio_data()"]
    FORMAT2 --> LOAD2A["load_audio_data()<br/>(reference)"]
    FORMAT2 --> LOAD2B["load_audio_data()<br/>(main)"]
    
    LOAD1 --> NORMALIZE1["normalize_text()"]
    LOAD2A --> NORMALIZE2["normalize_text()"]
    LOAD2B --> NORMALIZE2
    
    NORMALIZE1 --> PROCESS1["process_inputs()<br/>(single audio)"]
    NORMALIZE2 --> PROCESS2["process_inputs()<br/>(dual audio)"]
    
    PROCESS1 --> OUTPUT["Processed Data<br/>(input_ids + labels)"]
    PROCESS2 --> OUTPUT
```

Sources: [legacy/v0.7/finetune/data_preprocess.py:186-266](), [legacy/v0.7/finetune/data_preprocess.py:14]()

## Processing Pipeline

The core processing is handled by the `process_inputs()` function, which converts text and audio into the multi-channel token format required by the model.

### Text Processing Components

The text processing pipeline creates a structured template with five distinct segments:

| Segment | Template | Purpose | Loss Computation |
|---------|----------|---------|------------------|
| Style Prompt | `<|begin_of_style|>{prompt}<|end_of_style|>` | System instructions | No (`-100`) |
| Text Content | User text with speaker tags | Dialogue content | No (`-100`) |
| Speech Marker | `<|end_of_text|><|begin_of_speech|>` | Transition marker | No (`-100`) |
| Audio Tokens | Encoded speech data | Target generation | Yes |
| End Marker | `<|end_of_speech|>` | Sequence termination | Yes |

Sources: [legacy/v0.7/finetune/data_preprocess.py:45-70](), [legacy/v0.7/finetune/data_preprocess.py:150-177]()

### Audio Processing Components

Audio processing involves multiple stages handled by the `XY_Tokenizer` (referred to as `spt` in the code):

**Audio Processing Pipeline**

```mermaid
flowchart TD
    AUDIO_INPUT["Audio Input<br/>(16kHz mono)"]
    SILENCE_ADD["Add Silence<br/>SILENCE_DURATION = 0.0s"]
    
    SINGLE_PATH["Single Audio Path"]
    DUAL_PATH["Dual Audio Path"]
    
    AUDIO_INPUT --> SINGLE_PATH
    AUDIO_INPUT --> DUAL_PATH
    
    SINGLE_PATH --> SILENCE_ADD
    DUAL_PATH --> REF_SILENCE["Add silence to<br/>reference_audio"]
    DUAL_PATH --> MAIN_SILENCE["Add silence to<br/>main_audio"]
    
    REF_SILENCE --> REF_ENCODE["spt.encode()<br/>(reference)"]
    MAIN_SILENCE --> MAIN_ENCODE["spt.encode()<br/>(main)"]
    SILENCE_ADD --> ENCODE["spt.encode()"]
    
    REF_ENCODE --> CONCAT["np.concatenate()<br/>(token level)"]
    MAIN_ENCODE --> CONCAT
    ENCODE --> OFFSET["Add offset +151665<br/>(first layer only)"]
    CONCAT --> OFFSET
    
    OFFSET --> CHANNELS["Channel alignment<br/>MAX_CHANNELS=8"]
    CHANNELS --> LABELS["Create labels array<br/>(copy of audio_token)"]
```

Sources: [legacy/v0.7/finetune/data_preprocess.py:71-147]()

### Tokenization and Encoding

The system uses two tokenizers working in parallel:

1. **Text Tokenizer**: `AutoTokenizer` for natural language processing [legacy/v0.7/finetune/data_preprocess.py:25]()
2. **Audio Tokenizer**: `XY_Tokenizer` for speech encoding [legacy/v0.7/finetune/data_preprocess.py:26-28]()

Key configuration constants:

- `MAX_CHANNELS = 8`: Multi-channel token format [legacy/v0.7/finetune/data_preprocess.py:20]()
- `SILENCE_DURATION = 0.0`: Fixed silence padding [legacy/v0.7/finetune/data_preprocess.py:21]()
- Audio offset: `+151665` applied to first layer tokens to distinguish from text tokens [legacy/v0.7/finetune/data_preprocess.py:136]()
- Padding token: `1024` for unused channels [legacy/v0.7/finetune/data_preprocess.py:43]()

**Multi-Channel Token Structure**

```mermaid
flowchart LR
    subgraph "Token Dimensions"
        SEQ["Sequence Length"]
        CHAN["8 Channels"]
    end
    
    subgraph "Channel Usage"
        CHAN0["Channel 0<br/>Text + Audio + Offset"]
        CHAN1["Channel 1<br/>Audio Layer 1"]
        CHAN2["Channel 2<br/>Audio Layer 2"]
        CHANX["Channel 7<br/>Audio Layer 7"]
        PAD["Unused Channels<br/>Padded with 1024"]
    end
    
    SEQ --> CHAN
    CHAN --> CHAN0
    CHAN --> CHAN1
    CHAN --> CHAN2
    CHAN --> CHANX
    CHAN --> PAD
```

Sources: [legacy/v0.7/finetune/data_preprocess.py:136-144]()

## Output Format

The preprocessing pipeline generates two output files using a custom serialization format for efficient training access.

### Data File (`.pkl`)

Contains serialized training examples. Each entry is written to the file using `pickle.dump()` [legacy/v0.7/finetune/data_preprocess.py:285]().
```python
{
    'input_ids': np.ndarray,  # Shape: [seq_len, 8]
    'labels': np.ndarray      # Shape: [seq_len, 8] 
}
```

### Metadata File (`_metas.npy`)

Contains three arrays stacked together using `np.stack()` to allow the `LazySupervisedDataset` to seek specific byte offsets in the `.pkl` file [legacy/v0.7/finetune/data_preprocess.py:291-297]():
- `pointers`: File byte offsets for each serialized entry.
- `tokens_lengths`: Total sequence length (text + audio) for each example.
- `tims_lengths`: Audio token length for each example.

**Output File Structure**

```mermaid
flowchart TD
    PROCESS["process_data()"]
    
    subgraph "Output Files"
        PKL["{data_name}.pkl<br/>Serialized training data"]
        META["{data_name}_metas.npy<br/>Metadata arrays"]
    end
    
    subgraph "PKL Contents"
        ENTRY1["Entry 0: {input_ids, labels}"]
        ENTRY2["Entry 1: {input_ids, labels}"]
        ENTRYN["Entry N: {input_ids, labels}"]
    end
    
    subgraph "META Contents"
        POINTERS["pointers: [offset0, offset1, ...]"]
        TOKENS["tokens_lengths: [len0, len1, ...]"]
        TIMS["tims_lengths: [audio_len0, ...]"]
    end
    
    PROCESS --> PKL
    PROCESS --> META
    PKL --> ENTRY1
    PKL --> ENTRY2
    PKL --> ENTRYN
    META --> POINTERS
    META --> TOKENS
    META --> TIMS
```

Sources: [legacy/v0.7/finetune/data_preprocess.py:280-302]()

## Usage and Configuration

### Command Line Interface

The preprocessing script is typically invoked via `finetune_workflow.py` or directly:

```bash
python legacy/v0.7/finetune/data_preprocess.py \
    --jsonl input_data.jsonl \
    --model_path fnlp/MOSS-TTSD-v0.5 \
    --output_dir ./processed_data \
    --data_name training_data \
    --use_normalize
```

### Configuration Constants

Key configuration values defined in [legacy/v0.7/finetune/data_preprocess.py:16-21]():

| Constant | Value | Purpose |
|----------|-------|---------|
| `MODEL_PATH` | `"fnlp/MOSS-TTSD-v0.5"` | Default base model for tokenizer |
| `SYSTEM_PROMPT` | Speech synthesizer instruction | Default system instruction for the template |
| `SPT_CONFIG_PATH` | `"XY_Tokenizer/config/xy_tokenizer_32k_config.yaml"` | Audio tokenizer configuration |
| `SPT_CHECKPOINT_PATH` | `"XY_Tokenizer/weights/xy_tokenizer.ckpt"` | Audio tokenizer weights |
| `MAX_CHANNELS` | `8` | Multi-channel token width |
| `SILENCE_DURATION` | `0.0` | Silence padding duration at the end of audio |

### Text Normalization

The optional `--use_normalize` flag applies text cleaning via the `normalize_text()` function. When enabled, speaker tags `[S1]` through `[S5]` are preserved but text is standardized for the synthesizer [legacy/v0.7/finetune/data_preprocess.py:215](), [legacy/v0.7/finetune/data_preprocess.py:253]().

Sources: [legacy/v0.7/finetune/data_preprocess.py:313-339](), [legacy/v0.7/finetune/data_preprocess.py:14]()

---

# Page: Training Implementation

# Training Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- legacy/v0.7/finetune/finetune.py
- legacy/v0.7/finetune/finetune_config.yaml
- legacy/v0.7/finetune/training_config.yaml

</details>



This page documents the MOSS-TTSD training pipeline implementation, covering the core training loop, dataset loading, data collation, HuggingFace Trainer integration, and LoRA (Low-Rank Adaptation) support. The training system uses `LazySupervisedDataset` for lazy loading from preprocessed PKL files, implements a delay pattern for multi-channel token processing, and supports both full-parameter and LoRA fine-tuning modes.

For workflow automation, see page 6.4. For data preprocessing, see page 6.1. For LoRA configuration, see page 6.3.

## Training Pipeline Architecture

The training implementation centers around the `train` function in [legacy/v0.7/finetune/finetune.py:134-288](), which orchestrates model initialization, data loading, and the training process using HuggingFace Transformers' `Trainer` class.

**Training Workflow Logic**

```mermaid
graph TB
    subgraph "Training Initialization"
        TOKENIZER["AutoTokenizer.from_pretrained()"]
        MODEL["AsteroidTTSInstruct.from_pretrained()"]
        CONFIG["training_config.yaml"]
    end
    
    subgraph "Model Configuration"
        WEIGHTS["model.set_weights([8,2,1,1,1,1,1,1])"]
        CACHE["model.config.use_cache = False"]
        GRAD_CHECKPOINT["gradient_checkpointing_enable()"]
        DEVICE["model.to(device)"]
    end
    
    subgraph "LoRA Integration"
        LORA_CHECK{"use_lora?"}
        LORA_CONFIG["LoraConfig"]
        PEFT_MODEL["get_peft_model()"]
        TRAINABLE_PARAMS["print_trainable_parameters()"]
    end
    
    subgraph "Data Pipeline"
        DATASET["LazySupervisedDataset"]
        COLLATOR["DataCollatorForSupervisedDataset"]
    end
    
    subgraph "Training Execution"
        TRAINING_ARGS["TrainingArguments"]
        TRAINER["Trainer"]
        TRAIN_LOOP["trainer.train()"]
    end
    
    subgraph "Model Saving"
        SAVE_CHECK{"use_lora?"}
        MERGE["model.merge_and_unload()"]
        SAVE_MODEL["save_pretrained()"]
        SAVE_TOKENIZER["tokenizer.save_pretrained()"]
    end
    
    TOKENIZER --> MODEL
    CONFIG --> MODEL
    MODEL --> WEIGHTS
    WEIGHTS --> CACHE
    CACHE --> GRAD_CHECKPOINT
    GRAD_CHECKPOINT --> DEVICE
    DEVICE --> LORA_CHECK
    
    LORA_CHECK -->|Yes| LORA_CONFIG
    LORA_CONFIG --> PEFT_MODEL
    PEFT_MODEL --> TRAINABLE_PARAMS
    TRAINABLE_PARAMS --> DATASET
    
    LORA_CHECK -->|No| DATASET
    
    DATASET --> COLLATOR
    COLLATOR --> TRAINING_ARGS
    TRAINING_ARGS --> TRAINER
    TRAINER --> TRAIN_LOOP
    
    TRAIN_LOOP --> SAVE_CHECK
    SAVE_CHECK -->|Yes| MERGE
    SAVE_CHECK -->|No| SAVE_MODEL
    MERGE --> SAVE_MODEL
    SAVE_MODEL --> SAVE_TOKENIZER
```

Sources: [legacy/v0.7/finetune/finetune.py:134-288]()

## Data Processing and Collation

The training pipeline uses a lazy loading approach with `LazySupervisedDataset` and implements a delay pattern for multi-channel audio token processing.

### LazySupervisedDataset

The `LazySupervisedDataset` class [legacy/v0.7/finetune/finetune.py:28-88]() loads preprocessed pickle files with corresponding metadata arrays.

1.  **Memory-Mapped Indexing**: It reads `_metas.npy` containing byte offsets (`pointers`) [legacy/v0.7/finetune/finetune.py:40-41]().
2.  **Lazy Loading**: It uses `f.seek(int(start_pointer))` to jump directly to sample locations in the PKL file [legacy/v0.7/finetune/finetune.py:44-46]().
3.  **Truncate and Shift**: The `truncate_and_shift` method [legacy/v0.7/finetune/finetune.py:54-75]() implements the temporal delay pattern required for the multi-channel `AsteroidTTSInstruct` architecture.

### Delay Pattern Implementation

The delay pattern shifts each channel's tokens by its index, ensuring that prediction of channel $N$ at time $T$ can depend on channel $N-1$ at time $T$.

```mermaid
graph LR
    subgraph "Input Processing"
        INPUT_IDS["input_ids[seq_len, 8]"]
        LABELS["labels[seq_len, 8]"]
    end
    
    subgraph "Shifting Logic"
        SHIFT_CALC["new_seq_len = seq_len + 7"]
        INIT_ARRAYS["Initialize shifted arrays with filler (1024)"]
        DELAY_LOOP["for i in range(channels)"]
    end
    
    subgraph "Channel Delays"
        CH0["Channel 0: offset 0"]
        CH1["Channel 1: offset 1"]
        CHN["Channel 7: offset 7"]
    end
    
    subgraph "Output"
        SHIFTED_INPUT["shifted_input_ids"]
        SHIFTED_LABELS["shifted_labels"]
        ATTENTION_MASK["attention_mask"]
    end
    
    INPUT_IDS --> SHIFT_CALC
    LABELS --> SHIFT_CALC
    SHIFT_CALC --> INIT_ARRAYS
    INIT_ARRAYS --> DELAY_LOOP
    
    DELAY_LOOP --> CH0
    DELAY_LOOP --> CH1
    DELAY_LOOP --> CHN
    
    CH0 --> SHIFTED_INPUT
    CH1 --> SHIFTED_INPUT
    CHN --> SHIFTED_INPUT
```

The shifting logic [legacy/v0.7/finetune/finetune.py:67-69]() populates `shifted_input_ids[i : (seq_len + i), i]` with the original data for each channel `i`.

### DataCollatorForSupervisedDataset

`DataCollatorForSupervisedDataset` [legacy/v0.7/finetune/finetune.py:91-131]() handles batch-level padding:
-   **Padding Tokens**: Channel 0 uses `pad_token_id`, while channels 1-7 use `filler_token_id=1024` [legacy/v0.7/finetune/finetune.py:111-112]().
-   **Labels**: Padded with `-100` to be ignored by the loss function [legacy/v0.7/finetune/finetune.py:114]().

Sources: [legacy/v0.7/finetune/finetune.py:28-131]()

## LoRA Integration

The system supports parameter-efficient LoRA fine-tuning using the PEFT library.

### LoRA Configuration

The default configuration targets all linear projections in the transformer backbone [legacy/v0.7/finetune/finetune.py:177-185]():
-   **Rank (`r`)**: 16
-   **Alpha**: 32
-   **Target Modules**: `q_proj`, `k_proj`, `v_proj`, `o_proj`, `gate_proj`, `up_proj`, `down_proj`.
-   **RS-LoRA**: Uses Rank-Stabilized LoRA (`use_rslora: True`) [legacy/v0.7/finetune/finetune.py:188]().

### PEFT Application

When `use_lora` is enabled, the model is wrapped via `get_peft_model` [legacy/v0.7/finetune/finetune.py:206](). After training, the adapters are merged back into the base model using `model.merge_and_unload()` [legacy/v0.7/finetune/finetune.py:277]() to produce a standalone checkpoint.

Sources: [legacy/v0.7/finetune/finetune.py:170-227](), [legacy/v0.7/finetune/finetune.py:274-281]()

## Training Configuration and Parameters

Training hyperparameters are defined in `training_config.yaml` and mapped to HuggingFace `TrainingArguments`.

### Configuration Files

-   **finetune_config.yaml**: High-level paths for data, model, and output [legacy/v0.7/finetune/finetune_config.yaml:1-9]().
-   **training_config.yaml**: Low-level training parameters [legacy/v0.7/finetune/training_config.yaml:1-13]().

### Key Hyperparameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `per_device_train_batch_size` | 1 | Batch size per GPU [legacy/v0.7/finetune/training_config.yaml:1]() |
| `num_train_epochs` | 50 | Total training passes [legacy/v0.7/finetune/training_config.yaml:3]() |
| `learning_rate` | 1e-4 | Peak learning rate [legacy/v0.7/finetune/training_config.yaml:4]() |
| `bf16` | True | Use bfloat16 precision [legacy/v0.7/finetune/training_config.yaml:5]() |
| `lr_scheduler_type` | "cosine" | Learning rate decay strategy [legacy/v0.7/finetune/training_config.yaml:11]() |
| `gradient_checkpointing` | True | Trade computation for memory [legacy/v0.7/finetune/training_config.yaml:12]() |

### Optimization Settings

The model is initialized with specific settings for TTS dialogue tasks:
-   **Loss Weights**: `model.set_weights([8, 2, 1, 1, 1, 1, 1, 1])` [legacy/v0.7/finetune/finetune.py:156]() prioritizes text and early audio codebooks.
-   **Attention**: Uses `flash_attention_2` for memory efficiency [legacy/v0.7/finetune/finetune.py:151]().
-   **Offloading**: Supports CPU offloading for large models during initialization [legacy/v0.7/finetune/finetune.py:152-153]().

Sources: [legacy/v0.7/finetune/finetune.py:143-168](), [legacy/v0.7/finetune/training_config.yaml:1-13]()

## Model Checkpointing and Saving

The saving logic ensures that the resulting model is ready for deployment.

```mermaid
graph TB
    subgraph "Training Completion"
        TRAIN_COMPLETE["trainer.train()"]
        CUDA_SYNC["torch.cuda.synchronize()"]
    end
    
    subgraph "Save Decision"
        LORA_CHECK{"use_lora?"}
    end
    
    subgraph "LoRA Save Path"
        MERGE_LORA["model.merge_and_unload()"]
        SAVE_MERGED["merged_model.save_pretrained()"]
        LORA_MSG["'LoRA weights merged and complete model saved'"]
    end
    
    subgraph "Full Model Save Path"
        SAVE_TRAINER["trainer.save_model()"]
        FULL_MSG["'Complete model saved'"]
    end
    
    subgraph "Finalize"
        SAVE_TOKENIZER["tokenizer.save_pretrained()"]
    end
    
    TRAIN_COMPLETE --> CUDA_SYNC
    CUDA_SYNC --> LORA_CHECK
    
    LORA_CHECK -->|Yes| MERGE_LORA
    MERGE_LORA --> SAVE_MERGED
    SAVE_MERGED --> LORA_MSG
    LORA_MSG --> SAVE_TOKENIZER
    
    LORA_CHECK -->|No| SAVE_TRAINER
    SAVE_TRAINER --> FULL_MSG
    FULL_MSG --> SAVE_TOKENIZER
```

The `Trainer` is configured to keep up to `save_total_limit=100` checkpoints [legacy/v0.7/finetune/training_config.yaml:8](). Final models are saved with `safe_serialization=False` [legacy/v0.7/finetune/finetune.py:258]() to maintain compatibility with standard PyTorch loading utilities.

Sources: [legacy/v0.7/finetune/finetune.py:235-287](), [legacy/v0.7/finetune/training_config.yaml:7-8]()

---

# Page: LoRA Fine-tuning

# LoRA Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- legacy/v0.7/finetune/finetune.py
- legacy/v0.7/finetune/lora_config.yaml

</details>



This page documents the Low-Rank Adaptation (LoRA) fine-tuning capabilities in MOSS-TTSD, including configuration parameters, memory-efficient training strategies, and adapter merging procedures. LoRA provides a resource-efficient alternative to full-parameter fine-tuning while maintaining model quality.

For general training implementation details, see [Training Implementation](#6.2). For automated workflow execution, see [Workflow Automation](#6.4).

---

## Overview

LoRA (Low-Rank Adaptation) is a parameter-efficient fine-tuning technique that freezes the base model weights and injects trainable low-rank matrices into specific layers. In MOSS-TTSD, LoRA adapters are applied to the `AsteroidTTSInstruct` model, targeting attention and feed-forward projection layers within its transformer backbone.

**Key Benefits:**
- **Reduced VRAM Usage**: Only adapter weights require gradient computation and optimizer states.
- **Faster Training**: Fewer parameters to optimize leads to reduced computational overhead.
- **Smaller Checkpoints**: Adapter weights are typically <1% of the full model size before merging.
- **Preserves Base Model**: Original weights remain frozen and unchanged during the training process.

Sources: [legacy/v0.7/finetune/finetune.py:169-227]()

---

## LoRA Configuration Parameters

LoRA behavior is controlled through a YAML configuration file, typically `legacy/v0.7/finetune/lora_config.yaml`. The configuration is loaded and applied via the `peft` library's `LoraConfig` class.

### Parameter Reference

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `r` | int | 16 | Rank of the low-rank decomposition. Controls bottleneck size. Lower values use less memory but may limit adaptation capability. |
| `lora_alpha` | int | 32 | Scaling factor for LoRA weights. Higher values give LoRA adapters more influence. Typically set to 2×r. |
| `target_modules` | list | See below | List of module names to apply LoRA. Targets attention and FFN projections. |
| `lora_dropout` | float | 0.05 | Dropout probability for LoRA layers. Provides regularization to prevent overfitting. |
| `bias` | str | "none" | Whether to train bias terms. Options: "none", "all", "lora_only". |
| `use_rslora` | bool | true | Enables rank-stabilized LoRA for improved training stability across different ranks. |

**Default Target Modules:**
The system defaults to targeting the linear projections within the transformer blocks:
```yaml
target_modules:
  - "q_proj"      # Query projection
  - "k_proj"      # Key projection
  - "v_proj"      # Value projection
  - "o_proj"      # Output projection
  - "gate_proj"   # Gate projection (FFN)
  - "up_proj"     # Up projection (FFN)
  - "down_proj"   # Down projection (FFN)
```

Sources: [legacy/v0.7/finetune/lora_config.yaml:1-13](), [legacy/v0.7/finetune/finetune.py:174-189]()

---

## Enabling LoRA Training

### Command Line Usage

LoRA training is enabled in `finetune.py` via the `--lora` flag. The training script can accept a path to a custom configuration file using `--lora_config`.

```bash
# Basic LoRA training with default configuration
python legacy/v0.7/finetune/finetune.py \
    --model_path fnlp/MOSS-TTSD-v1.0 \
    --data_dir processed_data/ \
    --output_dir output/lora_model \
    --training_config legacy/v0.7/finetune/training_config.yaml \
    --lora

# LoRA training with custom configuration
python legacy/v0.7/finetune/finetune.py \
    --model_path fnlp/MOSS-TTSD-v1.0 \
    --data_dir processed_data/ \
    --output_dir output/lora_model \
    --training_config legacy/v0.7/finetune/training_config.yaml \
    --lora_config legacy/v0.7/finetune/lora_config.yaml \
    --lora
```

### Multi-GPU LoRA Training

LoRA is fully compatible with distributed training via `torchrun`, which is the recommended method for handling the 8B parameter model:

```bash
torchrun --nproc_per_node=8 --master_port=29500 legacy/v0.7/finetune/finetune.py \
    --model_path fnlp/MOSS-TTSD-v1.0 \
    --data_dir processed_data/ \
    --output_dir output/lora_model \
    --training_config legacy/v0.7/finetune/training_config.yaml \
    --lora
```

Sources: [legacy/v0.7/finetune/finetune.py:318-320](), [legacy/v0.7/finetune/finetune.py:352-365]()

---

## LoRA Implementation Architecture

The following diagram illustrates how LoRA adapters integrate with the `AsteroidTTSInstruct` model architecture during the training setup.

### Model Preparation Flow
```mermaid
graph TB
    subgraph "Model Loading"
        ModelLoad["AsteroidTTSInstruct.from_pretrained<br/>(finetune.py:148)"]
        BaseModel["Base Model<br/>torch.bfloat16<br/>Frozen Weights"]
        LoRACheck{"use_lora flag?<br/>(finetune.py:170)"}
    end
    
    subgraph "LoRA Configuration"
        DefaultConfig["Default LoRA Config<br/>r=16, alpha=32<br/>(finetune.py:174)"]
        MergeConfig["Merge User YAML<br/>(finetune.py:192)"]
        CreateLoraConfig["LoraConfig Object<br/>task_type=CAUSAL_LM<br/>(finetune.py:197)"]
    end
    
    subgraph "PEFT Integration"
        GetPEFT["get_peft_model<br/>(finetune.py:206)"]
        PEFTModel["PeftModel Wrapper<br/>Base + Adapters"]
        GradCheck["Re-enable Gradient Checkpointing<br/>on model.base_model<br/>(finetune.py:213)"]
    end
    
    subgraph "Target Modules"
        Q["q_proj"]
        K["k_proj"]
        V["v_proj"]
        O["o_proj"]
        G["gate_proj"]
        U["up_proj"]
        D["down_proj"]
    end
    
    ModelLoad --> BaseModel
    BaseModel --> LoRACheck
    LoRACheck -->|Yes| DefaultConfig
    DefaultConfig --> MergeConfig
    MergeConfig --> CreateLoraConfig
    
    CreateLoraConfig --> GetPEFT
    BaseModel --> GetPEFT
    GetPEFT --> PEFTModel
    
    PEFTModel -.->|Injected into| Q
    PEFTModel -.->|Injected into| K
    PEFTModel -.->|Injected into| V
    PEFTModel -.->|Injected into| O
    PEFTModel -.->|Injected into| G
    PEFTModel -.->|Injected into| U
    PEFTModel -.->|Injected into| D
    
    PEFTModel --> GradCheck
```

Sources: [legacy/v0.7/finetune/finetune.py:148-227]()

---

## Implementation Details

### Model Preparation

The LoRA setup process follows these steps in the `train()` function:

1. **Load Base Model**: [legacy/v0.7/finetune/finetune.py:148-154]()
   - Model loaded with `torch.bfloat16` precision.
   - Flash attention implementation (`flash_attention_2`) for efficiency.
   - CPU offloading support enabled via `offload_folder`.

2. **Gradient Checkpointing (Initial)**: [legacy/v0.7/finetune/finetune.py:163-167]()
   - Applied to the base model before PEFT wrapping.
   - Uses `use_reentrant=False` for compatibility with modern training loops.

3. **PEFT Wrapping**: [legacy/v0.7/finetune/finetune.py:169-208]()
   - Loads user configuration or applies defaults from `default_lora_config`.
   - Creates a `LoraConfig` with `task_type=TaskType.CAUSAL_LM`.
   - Wraps the model using `get_peft_model()`.

4. **Gradient Checkpointing (Post-LoRA)**: [legacy/v0.7/finetune/finetune.py:210-218]()
   - Explicitly re-enabled on `model.base_model` after wrapping. This is critical as the PEFT wrapper can sometimes interfere with the base model's checkpointing state.

5. **Validation**: [legacy/v0.7/finetune/finetune.py:222-227]()
   - The script verifies that `trainable_params > 0` before proceeding to ensure the LoRA configuration was applied correctly.

### LoRA Layer Structure

Each targeted module (e.g., `q_proj`) receives a low-rank adapter. During the forward pass, the frozen weights and the trainable adapters are computed in parallel and summed.

Sources: [legacy/v0.7/finetune/finetune.py:134-230]()

---

## Adapter Merging and Model Saving

After training, LoRA adapters must be merged with the base model to create a standalone model for deployment. This prevents latency overhead during inference and simplifies model loading.

### Merging Logic
The merging occurs automatically in the `train()` function when `use_lora=True` is active.

```mermaid
graph TD
    subgraph "Training Finish"
        Done["trainer.train()<br/>(finetune.py:270)"]
        Sync["torch.cuda.synchronize()"]
    end
    
    subgraph "Merging Workflow"
        CheckLoRA{"is use_lora True?"}
        Merge["model.merge_and_unload()<br/>(finetune.py:277)"]
        SaveMerged["merged_model.save_pretrained<br/>(finetune.py:280)"]
    end
    
    subgraph "Deployment Ready"
        SaveTok["tokenizer.save_pretrained<br/>(finetune.py:287)"]
        FinalModel["Standard Weights<br/>(No Adapter Required)"]
    end
    
    Done --> Sync
    Sync --> CheckLoRA
    CheckLoRA -->|Yes| Merge
    Merge --> SaveMerged
    SaveMerged --> SaveTok
    SaveTok --> FinalModel
```

### Merging Details
1. **Merge and Unload**: [legacy/v0.7/finetune/finetune.py:277]()
   - The `merge_and_unload()` method from the `peft` library is called. This mathematically fuses the low-rank matrices into the base weights.
2. **Serialization**: [legacy/v0.7/finetune/finetune.py:280]()
   - The resulting model is saved using `save_pretrained`.
   - `safe_serialization=False` is used to ensure compatibility with standard PyTorch loading utilities.

Sources: [legacy/v0.7/finetune/finetune.py:274-287]()

---

## Memory Efficiency and Rank Guidelines

LoRA significantly reduces memory requirements by only requiring optimizer states for a fraction of the total parameters.

### Typical Resource Impact

| Rank (r) | Trainable Params | VRAM Savings (Est.) | Recommended Use Case |
|----------|------------------|---------------------|----------------------|
| 8 | ~0.1% | High | Minimal domain adaptation |
| 16 | ~0.2% | High | General dialogue fine-tuning |
| 32 | ~0.4% | Medium | Multi-speaker voice adaptation |
| 64 | ~0.8% | Medium | High-fidelity style cloning |

### Best Practices
- **Alpha Scaling**: Keep `lora_alpha` at double the rank (`r`) to maintain consistent weight scaling [legacy/v0.7/finetune/lora_config.yaml:1-2]().
- **Rank Stabilization**: Use `use_rslora: true` to help stabilize training when using higher ranks [legacy/v0.7/finetune/lora_config.yaml:13]().
- **Targeting**: Ensure all projection layers are targeted (`q, k, v, o, gate, up, down`) to allow the model enough degrees of freedom to adapt to the complex audio-text delay pattern [legacy/v0.7/finetune/lora_config.yaml:3-10]().

Sources: [legacy/v0.7/finetune/finetune.py:174-189](), [legacy/v0.7/finetune/lora_config.yaml:1-13]()

---

# Page: Workflow Automation

# Workflow Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- legacy/v0.7/finetune/finetune_workflow.py
- legacy/v0.7/finetune/requirements_finetune.txt

</details>



## Overview

The workflow automation system provides end-to-end orchestration of the fine-tuning pipeline through a single configuration file and command. The `finetune_workflow.py` script automates the complete process from raw JSONL data to a trained model, eliminating the need to manually execute separate preprocessing and training scripts. This system is designed for streamlined fine-tuning operations where both data preparation and model training are configured in advance.

The script integrates components from `data_preprocess.py` and `finetune.py` to handle the data flow from raw audio/text pairs into memory-mapped training data, followed by either full-parameter or LoRA fine-tuning.

**Sources:** [legacy/v0.7/finetune/finetune_workflow.py:1-113]()

## System Architecture

The workflow automation system coordinates three primary components: configuration management, data preprocessing, and model training. The following diagram illustrates the complete execution flow and its relationship to specific code entities.

### Execution Flow and Entity Mapping

```mermaid
flowchart TB
    subgraph "Entry & Configuration"
        CLI["finetune_workflow.py<br/>Main Entry"]
        YamlLoad["yaml.safe_load()<br/>Load finetune_config.yaml"]
    end
    
    subgraph "Data Preprocessing Phase"
        CheckSkip{"--pass_data_preprocess<br/>flag?"}
        ProcessData["process_data()<br/>(data_preprocess.py)"]
        RawData["JSONL + Audio Files"]
        PKL["PKL + _metas.npy<br/>(Memory-mapped)"]
    end
    
    subgraph "Training Phase"
        LoadTrain["yaml.safe_load()<br/>Load training_config_file"]
        LoadLora["yaml.safe_load()<br/>Load lora_config_file"]
        TrainFunc["finetune.train()<br/>(finetune.py)"]
        Output["Saved Checkpoint<br/>(safetensors/bin)"]
    end
    
    CLI --> YamlLoad
    YamlLoad --> CheckSkip
    CheckSkip -- "No" --> ProcessData
    RawData --> ProcessData
    ProcessData --> PKL
    PKL --> TrainFunc
    CheckSkip -- "Yes" --> TrainFunc
    
    YamlLoad --> LoadTrain
    YamlLoad --> LoadLora
    LoadTrain --> TrainFunc
    LoadLora --> TrainFunc
    TrainFunc --> Output
```

**Sources:** [legacy/v0.7/finetune/finetune_workflow.py:14-112](), [legacy/v0.7/finetune/finetune_workflow.py:7-7]()

## Configuration File Structure

The workflow is driven by a master configuration file (`finetune_config.yaml`) that specifies all parameters for both preprocessing and training. The configuration uses a flat YAML structure.

### Configuration Parameter Mapping

The following diagram bridges the YAML configuration keys to the internal variables and functions they control within `finetune_workflow.py`.

```mermaid
graph LR
    subgraph "YAML Configuration"
        P1["path_to_jsonl"]
        P2["data_output_directory"]
        P3["path_to_model"]
        P4["finetuned_model_output"]
        P5["training_config_file"]
        P6["use_lora"]
        P7["lora_config_file"]
    end

    subgraph "Code Logic / Variables"
        V1["process_data(jsonl=...)"]
        V2["output_dir (process_data)"]
        V3["model_path (finetune.train)"]
        V4["output_dir (finetune.train)"]
        V5["training_config (dict)"]
        V6["use_lora (bool)"]
        V7["lora_cfg (dict)"]
    end

    P1 --> V1
    P2 --> V1 & V2
    P3 --> V3
    P4 --> V4
    P5 --> V5
    P6 --> V6
    P7 --> V7
```

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `path_to_jsonl` | string | Yes* | Path to input JSONL file with training data. |
| `data_output_directory` | string | Yes | Directory for processed PKL and `_metas.npy` files. |
| `data_name` | string | No | Prefix for output files (default: `processed_data`). |
| `use_normalize` | boolean | No | Enable text normalization (default: `true`). |
| `path_to_model` | string | No | Pretrained model path (default: `fnlp/MOSS-TTSD-v0.5`). |
| `finetuned_model_output` | string | Yes | Directory for saving fine-tuned model. |
| `training_config_file` | string | No | Path to training hyperparameters YAML. |
| `use_lora` | boolean | No | Enable LoRA fine-tuning (default: `false`). |
| `lora_config_file` | string | No | Path to LoRA configuration YAML. |

\* Required only when not using the `--pass_data_preprocess` flag.

**Sources:** [legacy/v0.7/finetune/finetune_workflow.py:36-100]()

## Command-Line Interface

The workflow script provides two primary execution modes: full pipeline execution and training-only execution with existing preprocessed data.

### Command-Line Arguments

| Argument | Short Form | Type | Default | Description |
|----------|------------|------|---------|-------------|
| `--config` | `-c` | string | `./finetune/finetune_config.yaml` | Path to workflow configuration file. |
| `--pass_data_preprocess` | `-pd` | flag | False | Skip data preprocessing, use existing PKL files. |

### Usage Examples

**Full Pipeline Execution:**
```bash
python finetune/finetune_workflow.py --config my_config.yaml
```

**Multi-GPU Training with torchrun:**
```bash
torchrun --nproc_per_node=8 --master_port=29500 \
    finetune/finetune_workflow.py \
    --config my_config.yaml
```

**Sources:** [legacy/v0.7/finetune/finetune_workflow.py:15-30]()

## Execution Flow Details

The workflow script executes in distinct phases with validation at each step:

1.  **Initialization**: Disables tokenizers parallelism warnings via `os.environ["TOKENIZERS_PARALLELISM"] = "true"` [legacy/v0.7/finetune/finetune_workflow.py:10]().
2.  **Configuration Loading**: Loads the main YAML and validates the existence of required paths [legacy/v0.7/finetune/finetune_workflow.py:32-41]().
3.  **Preprocessing**: If not skipped, calls `process_data()` from `data_preprocess.py` [legacy/v0.7/finetune/finetune_workflow.py:54-60]().
4.  **Training Config Loading**: Loads the external `training_config_file` and `lora_config_file` if specified [legacy/v0.7/finetune/finetune_workflow.py:77-100]().
5.  **Training Execution**: Invokes `finetune.train()` with the consolidated configurations and the selected device [legacy/v0.7/finetune/finetune_workflow.py:102-112]().

**Sources:** [legacy/v0.7/finetune/finetune_workflow.py:10-112]()

## Multi-GPU Training Support

The workflow script is compatible with `torchrun` for distributed training. It handles device selection by checking for CUDA availability:

```python
device=str(
    config.get("device", "cuda" if torch.cuda.is_available() else "cpu")
)
```
[legacy/v0.7/finetune/finetune_workflow.py:107-109]()

The `finetune.train` function receives this device string and handles the internal setup for `DistributedDataParallel` (DDP) or standard single-device training depending on the environment.

**Sources:** [legacy/v0.7/finetune/finetune_workflow.py:102-112]()

## Requirements

The fine-tuning workflow requires several key libraries for audio processing and model training:

| Package | Minimum Version | Purpose |
|---------|-----------------|---------|
| `torch` | 2.0.0 | Core tensor operations and DDP. |
| `transformers` | 4.53.2 | Model backbone and Trainer API. |
| `peft` | - | Parameter-Efficient Fine-Tuning (LoRA). |
| `liger_kernel` | - | Optimized kernels for training efficiency. |
| `torchaudio` | 2.0.0 | Audio loading and resampling. |
| `PyYAML` | - | Configuration parsing. |

**Sources:** [legacy/v0.7/finetune/requirements_finetune.txt:1-20]()

---

# Page: Input and Output Formats

# Input and Output Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- generation_utils.py
- inference.py

</details>



This document provides comprehensive specifications for the input and output formats used by MOSS-TTSD. Understanding these formats is essential for using the system effectively, whether through local inference, streaming, API calls, or the podcast generation pipeline.

The MOSS-TTSD system processes structured JSONL input files containing dialogue text and reference audio, then generates high-quality spoken dialogue audio files. All system components share these common format specifications.

For usage examples with specific interfaces, see [Local Batch Inference](#2.1), [Streaming Inference](#2.2), [Web Interface](#2.3), and [API Batch Processing](#2.4).

## Input and Output Processing Flow

The following diagram shows how input formats flow through the system to produce output audio, mapping Natural Language concepts to Code Entity Space.

**Diagram: Input Processing Pipeline and Code Entities**

```mermaid
flowchart TB
    subgraph "Natural Language Space"
        JSONL["JSONL File<br/>dialogue + metadata"]
        RefAudio["Reference Audio<br/>10-20s WAV files"]
        TextContent["Dialogue Text<br/>[S1]-[S5] tags"]
    end
    
    subgraph "Code Entity Space (generation_utils.py)"
        streaming_jsonl_reader["streaming_jsonl_reader()<br/>Iterates lines"]
        prepare_sample["prepare_sample()<br/>Resolves paths & norms"]
        normalize_text["normalize_text()<br/>Cleans punctuation/tags"]
        run_infer_batch["run_infer_batch()<br/>Executes model inference"]
    end
    
    subgraph "Model Processing (AutoModel/AutoProcessor)"
        Encode["AutoProcessor.audio_tokenizer.encode()<br/>Audio to Tokens"]
        Generate["AutoModel.generate()<br/>Predicts Delay Pattern Tokens"]
        Decode["AutoProcessor.audio_tokenizer.decode()<br/>Tokens to Waveform"]
    end
    
    subgraph "Output Space"
        WAVFiles["WAV Audio Files<br/>32kHz mono"]
        JSONLOut["Output JSONL<br/>Metadata + relative paths"]
    end
    
    JSONL --> streaming_jsonl_reader
    RefAudio --> prepare_sample
    TextContent --> normalize_text
    
    streaming_jsonl_reader --> prepare_sample
    normalize_text --> prepare_sample
    prepare_sample --> run_infer_batch
    
    run_infer_batch --> Encode
    Encode --> Generate
    Generate --> Decode
    
    Decode --> WAVFiles
    run_infer_batch --> JSONLOut
```

**Sources:** [generation_utils.py:12-76](), [generation_utils.py:79-108](), [inference.py:115-179]()

## JSONL Input Specifications

MOSS-TTSD accepts input in JSONL (JSON Lines) format. The system supports two distinct formats to accommodate different speaker reference styles. For details, see [JSONL Input Specifications](#7.1).

### Format 1: Separate Speaker Audio References
This format provides individual reference audio files for each speaker (up to 5), allowing precise control over voice characteristics.

```json
{
  "base_path": "/path/to/audio/files",
  "text": "[S1]Speaker 1 dialogue content[S2]Speaker 2 dialogue content",
  "prompt_audio_speaker1": "spk1.wav",
  "prompt_text_speaker1": "Transcript for speaker 1",
  "prompt_audio_speaker2": "spk2.wav",
  "prompt_text_speaker2": "Transcript for speaker 2"
}
```

### Format 2: Shared Audio Reference
This format uses a single audio file containing multiple speakers, with speaker tags in the reference text.

```json
{
  "base_path": "/path/to/audio/files",
  "text": "[S1]Dialogue content[S2]Response",
  "prompt_audio": "shared_reference.wav",
  "prompt_text": "[S1]Ref text 1[S2]Ref text 2"
}
```

### Path Resolution Logic
The system uses `_resolve_path` to handle file locations. If a `base_path` is provided in the JSONL, relative paths for `prompt_audio` are resolved against it [generation_utils.py:129-135](). All output paths in the resulting JSONL are converted to absolute paths using `_to_abs_path_str` [generation_utils.py:111-127]().

**Sources:** [generation_utils.py:129-149](), [inference.py:134-149]()

## Reference Audio Requirements

Reference audio files provide voice characteristics for zero-shot voice cloning. The quality and properties of these files directly impact generation quality. For details, see [Reference Audio Requirements](#7.2).

### Audio Format Specifications

| Property | Requirement | Code Reference |
|----------|-------------|----------------|
| **Target Sample Rate** | 32,000 Hz | [inference.py:22]() |
| **Channels** | Mono | [generation_utils.py:220]() |
| **Duration** | 10-20s (Recommended) | - |
| **Format** | WAV (Recommended) | [generation_utils.py:7]() |

### Resampling and Normalization
The system can automatically resample prompt audios. If the `--sample_rate_normalize` flag is used in `inference.py`, the system identifies the lowest sample rate among prompts and resamples accordingly [inference.py:210-214]().

**Diagram: Audio Data Flow in prepare_sample**

```mermaid
flowchart LR
    subgraph "Input Audio"
        RawWav["Raw WAV File<br/>(Any SR)"]
    end

    subgraph "prepare_sample() logic"
        Load["torchaudio.load()<br/>generation_utils.py"]
        Resample["torchaudio.transforms.Resample()<br/>To 32kHz"]
        Norm["Sample Rate Normalization<br/>(Optional flag)"]
    end

    subgraph "Model Input"
        Tensor["Float32 Tensor<br/>[1, T]"]
    end

    RawWav --> Load
    Load --> Resample
    Resample --> Norm
    Norm --> Tensor
```

**Sources:** [inference.py:141-149](), [inference.py:210-214]()

## Speaker Tags and Text Formatting

MOSS-TTSD uses speaker tags to control voice switching and specific tokens for non-speech sounds. For details, see [Speaker Tags and Text Formatting](#7.3).

### Speaker Tag Syntax
Speaker tags follow a strict bracket notation: `[S1]`, `[S2]`, `[S3]`, `[S4]`, `[S5]`. The `normalize_text` function automatically converts numeric shorthand like `[1]` into the standard `[S1]` format [generation_utils.py:13]().

### Text Normalization Rules
The `normalize_text` function in `generation_utils.py` performs several critical cleanup steps:
1. **Symbol Cleanup**: Removes decorative characters like `【】《》（）` [generation_utils.py:15-28]().
2. **Laughter Conversion**: Converts "哈哈哈" to `[笑]` and English "hahaha" to `[laugh]` [generation_utils.py:29-30]().
3. **Punctuation Standardization**: Maps various ellipsis and dash styles (e.g., `——`, `...`, `…`) to commas [generation_utils.py:32-38]().
4. **Internal Punctuation Mapping**: Maps full-width colons and semicolons to commas [generation_utils.py:40-43]().
5. **Tag Merging**: The `_merge_consecutive_speaker_tags` function ensures that if a speaker has multiple consecutive text blocks, they are merged into a single segment to prevent redundant model prompts [generation_utils.py:155-176]().

### Output Formats
The system outputs audio primarily in **WAV** format. In `inference.py`, generated audio is saved to the directory specified by `--save_dir` [inference.py:125-130](). An `output.jsonl` (or rank-specific files in multi-GPU mode) is generated, containing the mapping between input IDs and the generated audio file paths [inference.py:132-178]().

**Sources:** [generation_utils.py:12-76](), [generation_utils.py:155-176](), [inference.py:125-132]()

---

# Page: JSONL Input Specifications

# JSONL Input Specifications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- generation_utils.py
- legacy/v0.7/examples/examples.jsonl
- legacy/v0.7/examples/examples_only_text.jsonl
- legacy/v0.7/examples/examples_single_reference.jsonl

</details>



This page documents the JSONL (JSON Lines) input format specifications for MOSS-TTSD dialogue generation. The system accepts JSONL files where each line contains a JSON object defining dialogue text, reference audio paths, and metadata for voice cloning and generation.

JSONL input is the primary structured format for batch inference, streaming, and API-based generation. The core logic for reading these files is implemented in `streaming_jsonl_reader` [generation_utils.py:79-108](), which supports distributed processing across multiple GPUs by partitioning lines based on rank.

## Overview of JSONL Input Formats

MOSS-TTSD supports two primary JSONL formats for dialogue generation, distinguished by how reference audio is provided:

| Format Type | Primary Use Case | Speaker Audio Handling | Example File |
|-------------|------------------|------------------------|--------------|
| **Format 1: Separate References** | Independent voice cloning per speaker | `prompt_audio_speakerN` fields | [legacy/v0.7/examples/examples.jsonl:1]() |
| **Format 2: Shared Reference** | Single audio containing both speakers | `prompt_audio` field with speaker-tagged `prompt_text` | [legacy/v0.7/examples/examples_single_reference.jsonl:1]() |

Both formats are processed by the same pipeline and support identical speaker tagging conventions using `[S1]` through `[S5]` markers.

Sources: [generation_utils.py:79-108](), [legacy/v0.7/examples/examples.jsonl:1](), [legacy/v0.7/examples/examples_single_reference.jsonl:1]()

## Format 1: Separate Speaker References

Format 1 provides independent reference audio for each speaker, enabling precise voice cloning control. This is the recommended format when you have distinct high-quality reference audio files for each speaker.

### JSON Schema

```json
{
  "base_path": "examples",
  "text": "[S1]Speaker 1 dialogue content[S2]Speaker 2 dialogue content",
  "prompt_audio_speaker1": "spk1.wav",
  "prompt_text_speaker1": "Transcription for speaker 1",
  "prompt_audio_speaker2": "spk2.wav",
  "prompt_text_speaker2": "Transcription for speaker 2"
}
```

### Field Specifications

| Field Name | Type | Required | Purpose |
|------------|------|----------|---------|
| `text` | string | **Yes** | Dialogue script with `[S1]`-`[S5]` tags. Processed by `normalize_text` [generation_utils.py:12-76](). |
| `prompt_audio_speakerN` | string | No | Path to Speaker N reference audio. Resolved via `_resolve_path` [generation_utils.py:129-135](). |
| `prompt_text_speakerN` | string | No | Transcription of Speaker N reference audio. Used for conditioning. |
| `base_path` | string | No | Base directory for relative audio paths [generation_utils.py:130-135](). |

**Processing Pipeline Diagram:**

```mermaid
graph TB
    subgraph "Format 1 Processing in generation_utils.py"
        JSONL["JSONL Line (Format 1)"]
        
        subgraph "Path Resolution Logic"
            MAKER["_make_output_record()"]
            RESOLVE["_resolve_path()"]
            ABS["_to_abs_path_str()"]
        end
        
        subgraph "Text Processing"
            NORM["normalize_text()"]
            MERGE["_merge_consecutive_speaker_tags()"]
        end
        
        subgraph "Data Entities"
            INPUT_ITEM["input_item (Dict)"]
            PROMPT_AUD["prompt_audio_speakerN"]
            PROMPT_TXT["prompt_text_speakerN"]
        end
    end
    
    JSONL --> MAKER
    MAKER --> RESOLVE
    RESOLVE --> ABS
    ABS --> PROMPT_AUD
    
    JSONL --> NORM
    NORM --> MERGE
    MERGE --> INPUT_ITEM
    
    PROMPT_AUD --> INPUT_ITEM
    JSONL --> PROMPT_TXT
    PROMPT_TXT --> INPUT_ITEM
```

Sources: [generation_utils.py:12-76](), [generation_utils.py:111-148](), [generation_utils.py:155-176]()

### Example Usage

From [legacy/v0.7/examples/examples.jsonl:1]():

```json
{
  "base_path": "examples",
  "text": "[S1]诶，我最近看了一篇讲人工智能的文章...[S2]哦？是吗...",
  "prompt_audio_speaker1": "zh_spk1_moon.wav",
  "prompt_text_speaker1": "周一到周五，每天早晨七点半...",
  "prompt_audio_speaker2": "zh_spk2_moon.wav",
  "prompt_text_speaker2": "如果大家想听到更丰富..."
}
```

## Format 2: Shared Reference Audio

Format 2 uses a single audio file containing multiple speakers' voices. The system uses the `prompt_text` field (containing speaker tags) to segment or associate the reference audio with specific speakers.

### Field Specifications

| Field Name | Type | Required | Purpose |
|------------|------|----------|---------|
| `text` | string | **Yes** | The dialogue to be generated. |
| `prompt_audio` | string | No | Path to shared reference audio containing both speakers. |
| `prompt_text` | string | No | Speaker-tagged transcription: `[S1]text1[S2]text2`. |

**Shared Reference Processing Diagram:**

```mermaid
sequenceDiagram
    participant J as JSONL Line
    participant G as generation_utils.py
    participant P as _make_output_record
    participant R as _resolve_path
    
    J->>G: Load Format 2 Object
    G->>P: Extract prompt_audio & base_path
    P->>R: Resolve relative path
    R-->>P: Absolute Path String
    P-->>G: Updated Record with ID
    G->>G: normalize_text(text)
    Note over G: Prepare sample for model conditioning
```

Sources: [generation_utils.py:138-149](), [legacy/v0.7/examples/examples_single_reference.jsonl:1]()

## base_path Resolution Logic

The `base_path` field controls how relative audio file paths are resolved. This is handled by `_resolve_path` [generation_utils.py:129-135]() and `_make_output_record` [generation_utils.py:138-149]().

### Resolution Algorithm

1. If `base_path` is `None`, the path is returned as-is [generation_utils.py:130-131]().
2. If the audio path is already absolute, it is returned as-is [generation_utils.py:133-134]().
3. If the path is relative and `base_path` exists, they are joined: `Path(base_path) / p` [generation_utils.py:135]().
4. Finally, `_to_abs_path_str` expands users (`~`) and resolves the final absolute path [generation_utils.py:111-112]().

### Resolution Examples

| base_path | prompt_audio_speaker1 | Resolved Path (on Linux) |
|-----------|----------------------|---------------|
| `"examples"` | `"m1.wav"` | `/current/dir/examples/m1.wav` |
| `"/data/ref"` | `"spk1.wav"` | `/data/ref/spk1.wav` |
| `None` | `"/tmp/ref.wav"` | `/tmp/ref.wav` |
| `"examples"` | `"~/ref.wav"` | `/home/user/ref.wav` |

Sources: [generation_utils.py:111-112](), [generation_utils.py:129-135]()

## Text Normalization and Merging

Before the dialogue is passed to the model, the `text` field undergoes several transformations in `normalize_text` [generation_utils.py:12-76]():

1. **Tag Standardization**: Converts `[1]` to `[S1]` using regex `r"\[(\d+)\]"` [generation_utils.py:13]().
2. **Character Cleaning**: Removes decorative characters like `【】《》` [generation_utils.py:15]().
3. **Laughter Conversion**: Converts "哈哈哈" to `[笑]` and "hahaha" to `[laugh]` [generation_utils.py:29-30]().
4. **Punctuation Mapping**: Maps various dashes (`——`, `...`, `…`) to commas for better prosody [generation_utils.py:32-38]().
5. **Consecutive Tag Merging**: If the same speaker tag appears consecutively, the segments are merged into a single block to prevent unnecessary speaker switching overhead [generation_utils.py:62-74]().

**Minimal Valid JSONL (Text-Only):**
As seen in [legacy/v0.7/examples/examples_only_text.jsonl:1](), only the `text` field is strictly required. If audio prompts are missing, the system defaults to base speaker identities.

```json
{"text": "[S1]Hello! [S2]Hi there!"}
```

Sources: [generation_utils.py:12-76](), [legacy/v0.7/examples/examples_only_text.jsonl:1]()

---

# Page: Reference Audio Requirements

# Reference Audio Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- asset/reference_02_s1.wav
- asset/reference_02_s2.wav
- generation_utils.py
- gradio_demo.py

</details>



This page documents the technical specifications and implementation details for reference audio used in MOSS-TTSD's zero-shot voice cloning. Reference audio serves as the prompt for the model to extract speaker characteristics (timbre, prosody, and style) before generating dialogue.

## Purpose and Scope

Reference audio is the foundational input for the zero-shot cloning capability of the `MossTTSDelay` model [gradio_demo.py:22-23](). The system uses these samples to condition the generation of audio tokens, allowing it to mimic voices without explicit fine-tuning.

## Technical Specifications

The system requires reference audio to meet specific format and quality standards to ensure successful tokenization and synthesis.

### Format and Encoding
*   **Container**: WAV (Standard RIFF/WAVE format) [gradio_demo.py:12]().
*   **Channels**: Mono (Single channel). If a stereo file is provided, the system automatically downmixes it to mono by averaging channels [gradio_demo.py:173-174]().
*   **Bit Depth**: 16-bit PCM or 32-bit float [gradio_demo.py:169]().

### Sample Rate Handling
The MOSS-TTSD pipeline targets a **32kHz** sample rate for high-fidelity audio [gradio_demo.py:23]().
*   **Internal Resampling**: The `_resample_wav` function in `gradio_demo.py` handles conversion if the input source does not match the model's target sampling rate [gradio_demo.py:150-161]().
*   **Implementation**: Resampling is performed using linear interpolation on the waveform tensor [gradio_demo.py:156-160]().

### Duration Recommendations
*   **Optimal Range**: 10–20 seconds.
*   **Minimum**: At least 3–5 seconds of clean speech is required for stable identity extraction.
*   **Maximum**: While longer audio can be processed, it may lead to increased VRAM usage during the prompt-encoding phase.

## Audio Processing Pipeline

The following diagram illustrates how raw reference audio is transformed into conditioning tokens for the model.

```mermaid
flowchart TD
    subgraph "Input Layer"
        WAV["Raw WAV File"]
        Path["audio_path"]
    end

    subgraph "Loading & Normalization"
        SF["sf.read()"]
        Mono["Channel Mean (Mono)"]
        Tensor["torch.from_numpy()"]
        Resample["_resample_wav()"]
    end

    subgraph "Code Entities"
        LoadFunc["_load_audio"]
        Processor["AutoProcessor"]
        Tokenizer["MOSS-Audio-Tokenizer"]
    end

    WAV --> Path
    Path --> LoadFunc
    LoadFunc --> SF
    SF --> Mono
    Mono --> Tensor
    Tensor --> Resample
    Resample --> Processor
    Processor --> Tokenizer
    Tokenizer --> Tokens["Audio Tokens (Conditioning)"]
```

**Reference Audio Data Flow Diagram**  
Sources: [gradio_demo.py:150-178](), [gradio_demo.py:127-135]()

## Voice Cloning Best Practices

To achieve high-quality voice cloning, reference audio should adhere to the following quality guidelines:

1.  **Signal-to-Noise Ratio (SNR)**: Audio should be clean, without background music, static, or environmental noise.
2.  **Single Speaker**: Ensure only one person is speaking in the reference file. Multi-speaker reference audio will result in "mixed" or unstable voice identities.
3.  **Prompt Text Alignment**: For best results, the `prompt_text` provided in the JSONL or UI should exactly match the spoken content in the reference audio [gradio_demo.py:30-36]().
4.  **No Digital Effects**: Avoid audio with heavy reverb, echo, or robotic modulation.

## Implementation Details

### Audio Loading Logic
The `_load_audio` function in `gradio_demo.py` is the primary entry point for reading reference files.

| Step | Function/Logic | File:Line |
| :--- | :--- | :--- |
| **Read** | `sf.read(path, dtype="float32", always_2d=True)` | [gradio_demo.py:169]() |
| **Check** | Validate `wav_np.size != 0` | [gradio_demo.py:170-171]() |
| **Mono** | `wav_np.mean(axis=1, keepdims=True)` | [gradio_demo.py:174]() |
| **Tensor** | `torch.from_numpy(wav_np.T)` | [gradio_demo.py:176]() |

### Integration with Codec
The reference audio is converted into tokens using the `MOSS-Audio-Tokenizer` [gradio_demo.py:23](). These tokens are then prepended to the generation sequence as a prefix, guiding the `MossTTSDelay` model's output [gradio_demo.py:132-135]().

```mermaid
sequenceDiagram
    participant U as User/JSONL
    participant P as AutoProcessor
    participant T as MOSS-Audio-Tokenizer
    participant M as MossTTSDelay

    U->>P: Provide prompt_audio path
    P->>P: _load_audio()
    P->>P: _resample_wav()
    P->>T: Encode waveform to tokens
    T-->>P: Return acoustic tokens
    P->>M: Concatenate (Text Tokens + Audio Prompt Tokens)
    M->>M: Generate Dialogue Tokens
```

**Prompt-Augmented Generation Sequence**  
Sources: [gradio_demo.py:127-147](), [generation_utils.py:146-148]()

## Usage in Input Formats

Reference audio is linked to specific speakers using the `prompt_audio_speakerN` field in JSONL files or through the Gradio UI [gradio_demo.py:55-58]().

*   **JSONL**: Paths can be relative to a `base_path` defined in the record [generation_utils.py:140-147]().
*   **Web UI**: Files are uploaded via `gr.Audio` components and processed before inference [gradio_demo.py:64-67]().

Sources: [gradio_demo.py:150-180](), [generation_utils.py:111-149](), [asset/reference_02_s1.wav:1-5]()

---

# Page: Speaker Tags and Text Formatting

# Speaker Tags and Text Formatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- generation_utils.py
- gradio_demo.py

</details>



This document describes the speaker tagging system and text formatting conventions used in MOSS-TTSD for multi-speaker dialogue synthesis. It covers the syntax for speaker tags, text normalization rules (implemented in `normalize_text`), laughter token conversion, punctuation standardization, and dialogue script formatting.

---

## Speaker Tag Syntax

MOSS-TTSD uses square-bracketed speaker tags to demarcate speaker turns in dialogue text. The system supports multi-speaker conversations using tags from `[S1]` up to `[S5]`.

### Tag Format

| Tag | Meaning | Usage |
|-----|---------|-------|
| `[S1]` | Speaker 1 | Marks the beginning of Speaker 1's dialogue segment |
| `[S2]` | Speaker 2 | Marks the beginning of Speaker 2's dialogue segment |
| `[S3]`-`[S5]` | Speakers 3-5 | Marks additional speakers in multi-party dialogue |

**Tag Placement Rules:**
- Tags must appear at the beginning of each speaker's dialogue segment [generation_utils.py:17-26]().
- No spaces between the tag and following text are required; the normalizer handles whitespace [generation_utils.py:21-26]().
- Tags can be used multiple times in a single text string to indicate speaker switching [generation_utils.py:17]().
- Sequential identical tags are automatically merged during normalization [generation_utils.py:66-74]().

**Example:**
```text
[S1]Listen, let's talk business. China. I'm hearing things.[S2]Well, the pace of innovation there is extraordinary.
```

Sources: [gradio_demo.py:37-50](), [generation_utils.py:12-76]()

### Internal Processing

The system internally converts speaker tags to special tokens during the processing of samples for the model:

```mermaid
graph LR
    Input["Input Text:<br/>[S1]...[S2]..."]
    Normalize["normalize_text()<br/>generation_utils.py:12"]
    Replace["Tag Replacement<br/>generation_utils.py:484"]
    Tokenize["Tokenizer Processing<br/>generation_utils.py:284"]
    Output["Model Input Sequence:<br/>&lt;speaker1&gt;...&lt;speaker2&gt;..."]
    
    Input --> Normalize
    Normalize --> Replace
    Replace --> Tokenize
    Tokenize --> Output
    
    subgraph "Logic in prepare_sample"
    Replace -.-> |"[S1] → &lt;speaker1&gt;"| Replace
    Replace -.-> |"[S2] → &lt;speaker2&gt;"| Replace
    end
```

**Diagram: Speaker Tag Processing Pipeline**

The conversion happens in the text processing pipeline:
1. Input text contains `[S1]` through `[S5]` tags.
2. Optional normalization via `normalize_text()` [generation_utils.py:12-76]().
3. Tag replacement: `[S1]` → `<speaker1>`, `[S2]` → `<speaker2>`, etc. [generation_utils.py:484-486]().
4. Tokenization for model input using the foundation model's tokenizer [generation_utils.py:284]().

Sources: [generation_utils.py:12-76](), [generation_utils.py:484-486](), [generation_utils.py:284]()

### Alternative Tag Formats

The normalization function also accepts numeric tags without the "S" prefix, which are automatically converted to the standard format:

| Input Format | Converted To |
|--------------|--------------|
| `[1]` | `[S1]` |
| `[2]` | `[S2]` |
| `[3]` | `[S3]` |

This conversion happens early in the normalization pipeline via regex substitution: `r"\[(\d+)\]"` → `r"[S\1]"` [generation_utils.py:13]().

Sources: [generation_utils.py:13]()

---

## Text Normalization Process

The `normalize_text()` function applies a comprehensive set of text cleaning and formatting rules to ensure consistent, model-friendly input. This is critical for maintaining stability over long generations.

```mermaid
flowchart TB
    Input["Raw Input Text"]
    TagConvert["Convert [N] to [SN]<br/>generation_utils.py:13"]
    Split["Split by Speaker Tags<br/>generation_utils.py:17"]
    
    subgraph "Per-Segment Processing"
        Extract["Extract Tag & Content<br/>generation_utils.py:25"]
        RemoveChars["Remove Decorative Chars<br/>generation_utils.py:28"]
        Laughter["Replace Laughter Patterns<br/>generation_utils.py:29"]
        PunctReplace["Punctuation Mapping<br/>generation_utils.py:32"]
        PeriodNorm["End-of-Sentence Norm<br/>generation_utils.py:48"]
    end
    
    Merge["Merge Consecutive Same Speaker<br/>generation_utils.py:66"]
    Output["Normalized Text"]
    
    Input --> TagConvert
    TagConvert --> Split
    Split --> Extract
    Extract --> RemoveChars
    RemoveChars --> Laughter
    Laughter --> PunctReplace
    PunctReplace --> PeriodNorm
    PeriodNorm --> Merge
    Merge --> Output
```

**Diagram: Text Normalization Flow**

Sources: [generation_utils.py:12-76]()

### Decorative Character Removal

The normalizer removes various decorative and formatting characters that do not contribute to speech synthesis to prevent tokenization artifacts:

**Removed Characters:**
```python
# From generation_utils.py:15
remove_chars = "【】《》（）『』「」" '"-_“”～~‘’'
```

Sources: [generation_utils.py:15](), [generation_utils.py:28]()

### Laughter Pattern Replacement

The system recognizes and normalizes laughter patterns in both Chinese and English into specific tokens:

| Pattern | Replacement | Language |
|---------|-------------|----------|
| `哈{2,}` (2+ consecutive "哈") | `[笑]` | Chinese |
| `haha`, `ha ha`, etc. | `[laugh]` | English |

The regex patterns used:
```python
# Chinese: generation_utils.py:29
content = re.sub(r"哈{2,}", "[笑]", content)

# English: generation_utils.py:30
content = re.sub(r"\b(ha(\s*ha)+)\b", "[laugh]", content, flags=re.IGNORECASE)
```

Sources: [generation_utils.py:29-30]()

### Punctuation Normalization

The normalization system applies several punctuation transformation rules to standardize sentence structure and pauses:

| Input | Output | Rule Type |
|-------|--------|-----------|
| `——`, `……`, `...`, `⸺`, `―`, `—`, `…` | `，` | Multi-char ellipsis/dashes to comma [generation_utils.py:32-38]() |
| `；`, `：`, `、` | `，` | Chinese internal punctuation to comma [generation_utils.py:40-41]() |
| `;`, `:` | `,` | English internal punctuation to comma [generation_utils.py:40-41]() |
| Trailing `，` | `。` | Sentence ending correction (Chinese) [generation_utils.py:49-53]() |
| Trailing `,` | `.` | Sentence ending correction (English) [generation_utils.py:49-53]() |

The function also handles internal periods: it converts internal periods to commas while preserving the final sentence-ending punctuation [generation_utils.py:54-55]().

Sources: [generation_utils.py:32-55]()

---

## Speaker Segment Merging

The normalization process automatically merges consecutive dialogue segments from the same speaker. This is handled by iterating through the processed parts and checking if the current tag matches the previous one.

```python
# Logic from generation_utils.py:66-74
for part in processed_parts[1:]:
    if part["tag"] == current_tag and current_tag:
        current_content.append(part["content"])
    else:
        merged_lines.append(f"{current_tag}{''.join(current_content)}".strip())
        current_tag = part["tag"]
        current_content = [part["content"]]
```

**Example:**
- **Before:** `[S1]Hello. [S1]How are you? [S2]I am fine.`
- **After:** `[S1]Hello.How are you?[S2]I am fine.`

Sources: [generation_utils.py:62-76]()

---

## Dialogue Script Formatting Conventions

For multi-speaker dialogue synthesis, the following conventions are recommended for the `text` field in JSONL inputs:

1.  **Turn-Taking:** Use a speaker tag at every point where the speaker changes.
2.  **Context Preservation:** In long-form generation, ensure that speaker identities are consistent across segments.
3.  **Prompt Merging:** The system merges `prompt_text` and `text` for inference. If `prompt_text` contains speaker tags, they should align with the tags used in the main `text` [generation_utils.py:161-169]().

### Example: Multi-Speaker JSONL Item

```json
{
  "id": "sample_001",
  "text": "[S1]Welcome to the show.[S2]Thanks for having me![S1]Today we discuss AI.",
  "prompt_text_speaker1": "[S1]This is the reference voice for speaker one.",
  "prompt_text_speaker2": "[S2]And this is for speaker two.",
  "prompt_audio_speaker1": "path/to/s1.wav",
  "prompt_audio_speaker2": "path/to/s2.wav"
}
```

In the logic for preparing the sample, if `prompt_text_speakerN` is provided, it is combined with the main text to form the full context for the model [generation_utils.py:161-175]().

Sources: [generation_utils.py:161-175](), [gradio_demo.py:37-50]()

---

## Code Entity Association

The following diagram maps the logical text processing steps to specific functions in the codebase.

```mermaid
classDiagram
    class TextProcessor {
        +normalize_text(text: str)
        +_merge_consecutive_speaker_tags(text: str)
    }
    class SamplePreparer {
        +prepare_sample(sample: dict)
        +process_jsonl_item(item: dict)
    }
    class ModelInference {
        +generate()
    }

    SamplePreparer --|> TextProcessor : calls normalize_text
    SamplePreparer ..> TextProcessor : calls _merge_consecutive_speaker_tags
    ModelInference ..> SamplePreparer : receives processed tokens
    
    note for TextProcessor "generation_utils.py:12-76"
    note for SamplePreparer "generation_utils.py:107-175"
    note for SamplePreparer "generation_utils.py:272-314"
```

**Diagram: Code Entity Mapping for Text Processing**

Sources: [generation_utils.py:12-76](), [generation_utils.py:107-175](), [generation_utils.py:272-314]()

---

# Page: Deployment and Configuration

# Deployment and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- requirements.txt

</details>



This document provides high-level guidance for deploying MOSS-TTSD in various environments, including hardware requirements, dependency management, performance tuning, and configuration options. This page serves as a central hub for technical infrastructure requirements across different deployment scenarios: local inference, web interface, streaming service, and accelerated SGLang deployment.

For detailed technical specifications, refer to the child pages linked in each section.

## Installation and Dependencies

MOSS-TTSD requires a modern Python environment (3.10+) and a specific stack of machine learning and audio processing libraries. The core dependencies include `torch`, `transformers`, `torchaudio`, and `gradio` for the web interface.

- **Python Version**: 3.12 is recommended for the latest v1.0 release [README.md:82]().
- **Core ML Stack**: Built on `torch==2.9.1+cu128` and `transformers==5.0.0` [requirements.txt:1-3]().
- **Audio Processing**: Relies on `librosa`, `soundfile`, and `torchaudio` for waveform manipulation and I/O [requirements.txt:11-13]().
- **Performance**: `flash-attn` is highly recommended for Linux-based GPU environments to optimize memory and speed [README.md:84]().

For step-by-step setup instructions and a complete list of required packages, see **[Installation and Dependencies](#8.1)**.

**Sources:** [README.md:82-85](), [requirements.txt:1-15]()

## Hardware Requirements and Performance

MOSS-TTSD v1.0 is designed for extreme long-context modeling, supporting up to 60 minutes of coherent audio in a single session [README.md:41](). This capability places specific demands on hardware, particularly VRAM.

### Hardware-Software Interaction

The following diagram illustrates how the system interfaces with hardware through different attention implementations and precision modes.

**Diagram: Hardware Interface and Execution Logic**

```mermaid
graph TD
    subgraph "Hardware Layer"
        GPU["NVIDIA GPU (CUDA)"]
        CPU["System CPU"]
    end

    subgraph "Execution Backend"
        BF16["bf16 Precision"]
        FP32["fp32 Precision"]
        FLASH["flash_attention_2"]
        SDPA["SDPA (Scaled Dot Product)"]
        EAGER["Eager Implementation"]
    end

    subgraph "Code Entities"
        MODEL["MossTTSDelay"]
        PROC["AutoProcessor"]
        RES_ATTN["resolve_attn_implementation"]
    end

    GPU --> BF16
    CPU --> FP32
    BF16 --> FLASH
    BF16 --> SDPA
    FP32 --> EAGER
    
    FLASH --> MODEL
    SDPA --> MODEL
    EAGER --> MODEL
    
    MODEL --> RES_ATTN
```

- **VRAM Requirements**: Scaling is roughly linear based on context length. For v1.0, 60-minute sessions require significant VRAM, typically necessitating high-end data center GPUs (e.g., A100/H100).
- **Attention Backends**: The system dynamically selects between `flash_attention_2`, `sdpa`, and `eager` based on available hardware and installed packages [README.md:106-110]().

For detailed VRAM formulas and performance tuning tips, see **[Hardware Requirements and Performance](#8.2)**.

**Sources:** [README.md:41](), [README.md:101-110]()

## Configuration Files and Parameters

The behavior of MOSS-TTSD is governed by several configuration files that define model architecture, processing logic, and generation sampling strategies.

- **Generation Config**: Controls the "creativity" and stability of the output via parameters like `temperature`, `top_p`, and `repetition_penalty`.
- **Processor Config**: Defines how text is normalized and how audio is tokenized by the `MOSS-Audio-Tokenizer` [README.md:102]().
- **Model Fusion**: For high-performance deployment, the model can be fused with the codec using `fuse_moss_tts_delay_with_codec.py` to streamline the inference pipeline.

For a full breakdown of parameter priority chains and configuration schemas, see **[Configuration Files and Parameters](#8.3)**.

**Sources:** [README.md:101-112]()

## Development Workflow

The MOSS-TTSD project maintains high code quality standards through automated linting and pre-commit hooks.

### Code Quality and Integration

**Diagram: Development and CI Workflow**

```mermaid
graph LR
    subgraph "Local Development"
        PRE["pre-commit hooks"]
        LINT_LOC["Local Linting"]
    end

    subgraph "GitHub Actions"
        LINT_YAML["lint.yaml"]
        CI_CHECK["CI Quality Check"]
    end

    subgraph "Codebase"
        MOD_AST["MossTTSDelay"]
        PROC_AST["MossTTSDelayWithCodecProcessor"]
    end

    PRE --> LINT_LOC
    LINT_LOC --> LINT_YAML
    LINT_YAML --> CI_CHECK
    CI_CHECK --> MOD_AST
    CI_CHECK --> PROC_AST
```

- **Linting**: Automated checks are defined in `.github/workflows/lint.yaml`.
- **Pre-commit**: The `.pre-commit-config.yaml` file ensures code adheres to formatting standards before being committed.

For contribution guidelines and setup instructions for the development environment, see **[Development Workflow](#8.4)**.

**Sources:** [README.md:49-57]() (implied by versioning and release history)

---

# Page: Installation and Dependencies

# Installation and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- legacy/v0.7/finetune/requirements_finetune.txt
- requirements.txt

</details>



This document covers the installation requirements and dependency management for MOSS-TTSD v1.0. It includes core package requirements, optional performance dependencies, platform-specific considerations, and setup procedures for different deployment scenarios.

## Dependency Overview

MOSS-TTSD v1.0 utilizes a unified architecture that integrates the audio codec directly into the generation pipeline. The dependency profile is centered around PyTorch 2.9.1 and Transformers 5.0.0.

```mermaid
graph TB
    subgraph "Core Environment (requirements.txt)"
        PyTorch["torch==2.9.1+cu128<br/>torchaudio==2.9.1+cu128"]
        Transformers["transformers==5.0.0"]
        NumPy["numpy==2.1.0"]
        Audio["Audio Libraries:<br/>soundfile, librosa"]
        Gradio["gradio==6.5.1"]
        Utils["Utility Libraries:<br/>orjson, safetensors, tiktoken<br/>PyYAML, einops, scipy"]
    end
    
    subgraph "Performance & Build"
        FlashAttn["flash-attn<br/>(Linux recommended)"]
        Build["Build Tools:<br/>ninja, setuptools, wheel, psutil"]
    end
    
    subgraph "SGLang Acceleration (Deployment)"
        SGLangServer["SGLang Server<br/>--delay-pattern flag"]
        Fusion["fuse_moss_tts_delay_with_codec.py"]
    end
    
    subgraph "Entry Points"
        Inference["inference.py<br/>Batch CLI"]
        GradioUI["gradio_demo.py<br/>Web Interface"]
        Finetune["finetune.py<br/>Training"]
        SGLangClient["request_sglang_generation.py"]
    end
    
    PyTorch --> Inference
    PyTorch --> GradioUI
    PyTorch --> Finetune
    
    Transformers --> Inference
    Transformers --> GradioUI
    Transformers --> Finetune
    
    Audio --> Inference
    Audio --> GradioUI
    
    Gradio --> GradioUI
    
    FlashAttn -.->|Optional| Inference
    FlashAttn -.->|Optional| Finetune
    
    Fusion --> SGLangServer
    SGLangServer --> SGLangClient
```

**Dependency Relationships**: The v1.0 system requires high-performance versions of PyTorch and Transformers to support the `MossTTSDelay` architecture. Core inference relies on `torchaudio` and `librosa` for audio manipulation, while `orjson` and `safetensors` provide high-speed data serialization.

Sources: [requirements.txt:1-24]()

## Core Requirements

### Python Version
MOSS-TTSD requires **Python 3.10 or higher**.

### PyTorch and CUDA Setup
The v1.0 release is optimized for CUDA 12.8 environments:

| Package | Version | Purpose |
|---------|---------|---------|
| `torch` | `2.9.1+cu128` | Primary tensor framework and SDPA support |
| `torchaudio` | `2.9.1+cu128` | Waveform manipulation and feature extraction |

Sources: [requirements.txt:1-2]()

### Transformers Library
The system utilizes a modern version of the Transformers library:

```text
transformers==5.0.0
```

This version supports the underlying Qwen-based foundation of the `MossTTSDelay` model and the `AutoModel`/`AutoProcessor` interfaces.

Sources: [requirements.txt:3]()

### Audio and Data Processing
The following libraries handle the conversion between raw audio and model-ready features:

| Library | Version | Purpose |
|---------|---------|---------|
| `librosa` | `0.11.0` | Audio analysis and resampling |
| `soundfile` | `0.13.1` | Audio file I/O (WAV/FLAC) |
| `orjson` | `3.11.4` | High-performance JSON parsing for batch manifests |
| `safetensors` | `0.6.2` | Secure and fast model weight loading |
| `tiktoken` | `0.12.0` | Fast BPE tokenization for text inputs |

Sources: [requirements.txt:4-13]()

## Installation Methods

### Standard Installation
The recommended way to install MOSS-TTSD is using a clean virtual environment:

```bash
# Create environment
conda create -n moss_ttsd python=3.10 -y
conda activate moss_ttsd

# Install core dependencies
pip install -r requirements.txt

# Install Flash Attention (Linux only)
pip install flash-attn --no-build-isolation
```

Sources: [requirements.txt:1-24]()

### Performance Optimization Tools
For building `flash-attn` from source or optimizing runtime performance, the following build-time dependencies are required:

- `ninja`: Parallel build system
- `psutil`: System resource monitoring
- `packaging`: Version handling
- `setuptools` / `wheel`: Python packaging tools

Sources: [requirements.txt:19-23]()

## Model Fusion and SGLang Deployment

For high-throughput deployment, MOSS-TTSD supports SGLang acceleration. This requires a fusion step where the `MossTTSDelay` model and the `MOSS-Audio-Tokenizer` (codec) are merged into a single computational graph.

```mermaid
graph LR
    subgraph "Code Entity Space"
        M1["MossTTSDelay<br/>(Core Model)"]
        C1["XY_Tokenizer<br/>(Audio Codec)"]
        F1["fuse_moss_tts_delay_with_codec.py"]
        P1["MossTTSDelayWithCodecProcessor"]
    end

    subgraph "System Output"
        Fused["Fused Model Weights<br/>(config.json + model.safetensors)"]
    end

    M1 --> F1
    C1 --> F1
    F1 --> Fused
    Fused --> P1
```

**Fusion Logic**: The script `fuse_moss_tts_delay_with_codec.py` takes the paths to the base model and the codec, creating a unified `MossTTSDelayWithCodec` model. This allows the SGLang server to handle both text-to-token and token-to-audio generation in a single request.

Sources: [requirements.txt:4-6]()

## Optional and Legacy Dependencies

### Fine-tuning (Legacy v0.7)
For users maintaining legacy v0.7 fine-tuning pipelines, the following additional packages are required:

| Package | Purpose |
|---------|---------|
| `peft` | LoRA (Low-Rank Adaptation) support |
| `liger_kernel` | Optimized CUDA kernels for training |
| `accelerate` | Distributed training management |
| `tensorboard` | Training visualization |

Sources: [legacy/v0.7/finetune/requirements_finetune.txt:1-20]()

### Web Interface
The Gradio UI requires:
- `gradio==6.5.1`
- `pybase64`: For audio transmission over HTTP

Sources: [requirements.txt:14-15]()

## Platform Considerations

### Linux (Recommended)
- Full support for `flash-attn`.
- Support for `torch.compile` in SGLang.
- Recommended CUDA version: 12.8.

### Windows
- `flash-attn` installation is complex; users should fall back to `sdpa` (Scaled Dot Product Attention) provided natively by `torch==2.9.1`.
- Use `--attn_implementation sdpa` in inference scripts to ensure compatibility.

### Hardware-Specific Precision
The dependencies are configured to support:
- **BF16**: Recommended for NVIDIA Ampere and newer (A100, H100, RTX 30/40 series).
- **FP16**: Fallback for older architectures.

Sources: [requirements.txt:1-3]()

---

# Page: Hardware Requirements and Performance

# Hardware Requirements and Performance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- gradio_demo.py
- inference.py

</details>



This page details the hardware requirements, memory usage patterns, precision options, attention implementations, and performance optimization strategies for MOSS-TTSD. This information is essential for deployment planning, performance tuning, and selecting appropriate hardware configurations for v1.0 and legacy versions.

## VRAM Requirements

### Memory Scaling and Context Capabilities

MOSS-TTSD features efficient memory usage with a linear scaling pattern. While v0.7 followed a specific formula for shorter contexts, v1.0 has been architected for extreme long-context modeling, supporting up to **60 minutes** of coherent audio in a single session.

#### V0.7 Scaling Formula (Legacy)
For v0.7, the VRAM requirement follows this formula:
$$ y = 0.00172x + 5.8832 $$
Where:
- `x` = desired audio length in seconds
- `y` = estimated VRAM cost in GB

**Sources:** [README.md:149-156](), [README.md:50-51]()

#### V1.0 Context Requirements
MOSS-TTSD v1.0 supports single-session context up to 60 minutes.
- **Base VRAM**: Approximately 16GB-24GB is recommended for stable long-form generation.
- **Maximum Length**: 3600 seconds (60 minutes).
- **Identity Consistency**: Architected for stability over long durations with consistent speaker identity.

**Sources:** [README.md:41-42](), [README.md:49-50]()

### Factors Affecting Memory Usage

```mermaid
graph TB
    subgraph "Hardware Factors"
        BaseVRAM["Base VRAM<br/>~6-16 GB<br/>(Model Weights + Static)"]
        GenLength["Generation Length<br/>(Linear Scaling)<br/>Up to 60 min (v1.0)"]
        PromptLength["Prompt Audio Length<br/>(Reference Encoding)"]
    end
    
    subgraph "Software Configuration"
        Precision["Precision Mode<br/>bf16: 1x<br/>fp16: 1x<br/>fp32: 2x"]
        Attention["Attention Implementation<br/>flash_attention_2: Optimized<br/>sdpa: Standard<br/>eager: Baseline"]
        Codec["SGLang Codec Model<br/>+4 GB Overhead<br/>(End-to-End Fusion)"]
    end
    
    BaseVRAM --> TotalVRAM["Total VRAM Usage"]
    GenLength --> TotalVRAM
    PromptLength --> TotalVRAM
    Precision --> TotalVRAM
    Attention --> TotalVRAM
    Codec --> TotalVRAM
```

**Diagram: VRAM Components and Scaling Factors**

**Sources:** [README.md:149-157](), [README.md:548](), [gradio_demo.py:118-147]()

## Precision Options

MOSS-TTSD supports three numerical precision modes, selectable via the `dtype` parameter in inference scripts and training configurations.

### Precision Comparison

| Precision | Memory Usage | Speed | Compatibility | Recommended For |
|-----------|--------------|-------|---------------|-----------------|
| `bf16` | 1x (baseline) | Fastest | NVIDIA Ampere+ (A100, RTX 30/40) | **Default** - Best balance |
| `fp16` | 1x | Fast | Most modern GPUs | Older GPU architectures |
| `fp32` | 2x | Slower | All GPUs / CPU | Debugging, CPU fallback |

### BFloat16 (bf16) - Default
BFloat16 is the recommended precision. It is automatically selected in the `AutoProcessor` and `AutoModel` workflows if a CUDA device is detected.
- **Logic**: `dtype = torch.bfloat16 if device == "cuda" else torch.float32` [README.md:104-104]()
- **Stability**: Provides a wider dynamic range than `fp16`, preventing overflows during long-form 60-minute generations.

**Sources:** [README.md:103-104](), [gradio_demo.py:120-120](), [inference.py:26-26]()

## Attention Implementation

MOSS-TTSD leverages the `transformers` library's attention abstraction. The system implements a `resolve_attn_implementation` logic to select the most efficient backend based on the environment.

### Implementation Logic
The system attempts to resolve the best attention backend in the following priority:
1. **Flash Attention 2**: Selected if `device.type == "cuda"`, `flash_attn` package is installed, and GPU capability is >= 8 (Ampere+).
2. **SDPA (Scaled Dot-Product Attention)**: Selected as the primary CUDA fallback or if explicitly requested.
3. **Eager**: Used as the final fallback for CPU or non-optimized environments.

```mermaid
graph TD
    A["resolve_attn_implementation"] --> B{"Requested == 'none'?"}
    B -- "Yes" --> C["Return None"]
    B -- "No" --> D{"Requested != 'auto'?"}
    D -- "Yes" --> E["Return Requested"]
    D -- "No" --> F{"Is CUDA + flash_attn + bf16/fp16?"}
    F -- "Yes" --> G{"Major Compute Capability >= 8?"}
    G -- "Yes" --> H["flash_attention_2"]
    G -- "No" --> I["sdpa"]
    F -- "No" --> J{"Is CUDA?"}
    J -- "Yes" --> I
    J -- "No" --> K["eager (CPU Fallback)"]
```

**Diagram: Attention Resolution Logic in gradio_demo.py**

**Sources:** [gradio_demo.py:90-114](), [inference.py:37-55]()

### Platform-Specific Constraints
- **Windows**: Does not support `flash_attention_2`. Users should use `sdpa`.
- **cuDNN Conflict**: The system explicitly disables the broken cuDNN SDPA backend while keeping other SDPA kernels enabled for stability:
  - `torch.backends.cuda.enable_cudnn_sdp(False)` [gradio_demo.py:16-16]()
  - `torch.backends.cuda.enable_flash_sdp(True)` [gradio_demo.py:18-18]()

## Multi-GPU Support

MOSS-TTSD supports multi-GPU execution for both batch inference and training.

### Batch Inference Distribution
The `inference.py` script utilizes `torch.multiprocessing` (mp.spawn) to distribute JSONL processing across multiple GPUs.
- **Mechanism**: The `_worker_main` function is spawned for each rank.
- **Data Splitting**: The `streaming_jsonl_reader` uses `rank` and `world_size` to ensure each GPU processes a unique subset of the input data. [inference.py:134-139]()
- **Merging**: Output files (e.g., `output_rank_000000.jsonl`) are merged into a single file after all processes complete using `merge_rank_jsonl_files`. [inference.py:11-11]()

### Training (Distributed Data Parallel)
Training is performed using `torchrun` for multi-GPU setups, supporting full-parameter and LoRA fine-tuning.
- **Integration**: Uses HuggingFace `Trainer` which handles DDP synchronization.
- **Efficiency**: Supports multi-node training for large-scale datasets.

**Sources:** [README.md:55-55](), [inference.py:7-8](), [inference.py:115-121]()

## Performance Optimization

### SGLang Accelerated Inference
SGLang provides the highest performance (up to 16x acceleration) by fusing the `MossTTSDelay` model with the `MOSS-Audio-Tokenizer` codec.
- **Fusion**: Accomplished via `fuse_moss_tts_delay_with_codec.py`.
- **Memory Overhead**: Integrating the codec adds approximately 4GB to the base VRAM requirement.
- **Server Flags**: Requires the `--delay-pattern` flag to handle the multi-codebook token structure.

**Sources:** [README.md:47-51](), [README.md:51-51]()

### Streaming vs. Batch
| Metric | Batch Inference (`inference.py`) | Streaming Inference (`streamer.py`) |
|--------|-----------------------------------|--------------------------------------|
| **TTFA** (Time to First Audio) | High (Full generation time) | Low (Chunk-based, ~20s latency) |
| **Throughput** | High (Multi-GPU batching) | Moderate (Sequential chunks) |
| **VRAM** | Formulaic scaling | Stable (per-chunk overhead) |

**Sources:** [README.md:53-53](), [gradio_demo.py:25-25]()

### Code Entity to Hardware Space Mapping

```mermaid
classDiagram
    class ModelBackend {
        <<Entity>>
        MossTTSDelay
        MossTTSDelayWithCodec
    }
    class PrecisionConfig {
        <<Logic>>
        torch.bfloat16
        torch.float32
    }
    class AttentionBackend {
        <<Logic>>
        flash_attention_2
        sdpa
        eager
    }
    class DistributionLogic {
        <<Entity>>
        mp.spawn
        torchrun
    }

    ModelBackend --> PrecisionConfig : uses
    ModelBackend --> AttentionBackend : resolves via resolve_attn_implementation
    ModelBackend --> DistributionLogic : scales via
```

**Diagram: Code Entity Hardware Integration**

**Sources:** [gradio_demo.py:90-147](), [inference.py:25-58](), [inference.py:115-178]()

---

# Page: Configuration Files and Parameters

# Configuration Files and Parameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- generation_utils.py
- scripts/fuse_moss_tts_delay_with_codec.py
- scripts/processing_moss_tts_delay_with_codec.py

</details>



## Purpose and Scope

This page documents the configuration structures and sampling parameters used in MOSS-TTSD v1.0. It covers the `generation_config.json` parameters used for audio synthesis, the `resolve_sampling_args` priority chain, and the internal configuration of the fused `MossTTSDdelayWithCodec` model used in high-performance inference environments like SGLang.

---

## Generation Configuration and Sampling

MOSS-TTSD utilizes a `generation_config.json` file located in the model directory to define default sampling behaviors. These parameters control the stochastic nature of the multi-codebook token generation.

### Sampling Parameters Reference

The system implements a hierarchical priority chain for sampling arguments: **CLI Arguments > `generation_config.json` > Hardcoded Fallbacks**.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `max_new_tokens` | int | 8192 | Maximum number of tokens to generate in a single session. |
| `temperature` | float | 1.1 | Controls randomness; higher values increase diversity. |
| `top_p` | float | 0.9 | Nucleus sampling threshold for cumulative probability. |
| `top_k` | int | 50 | Limits vocabulary to the top K most likely tokens. |
| `repetition_penalty`| float | 1.1 | Penalty applied to tokens that have already appeared. |

### Resolve Sampling Priority Chain

The function `resolve_sampling_args` in `generation_utils.py` manages the parameter resolution logic.

```mermaid
graph TD
    Start["[resolve_sampling_args] Start"] --> CLI_Check{"CLI Argument Provided?"}
    CLI_Check -- "Yes" --> Keep_CLI["Keep CLI Value"]
    CLI_Check -- "No" --> Config_Check{"Key in generation_config.json?"}
    
    Config_Check -- "Yes" --> Load_JSON["Load from JSON & Cast Type"]
    Config_Check -- "No" --> Load_Fallback["Use Hardcoded Fallback"]
    
    Keep_CLI --> End["Final Parameter Set"]
    Load_JSON --> End
    Load_Fallback --> End

    subgraph "Hardcoded Fallbacks [generation_utils.py:195-201]"
        F1["temp: 1.1"]
        F2["top_p: 0.9"]
        F3["top_k: 50"]
        F4["max_new_tokens: 8192"]
    end
```

**Sources:** [generation_utils.py:179-192](), [generation_utils.py:194-218]()

---

## Fused Model Configuration (`config.json`)

When deploying with SGLang or other accelerated backends, the model and codec are fused into a single entity. The resulting `config.json` incorporates metadata for both the language model backbone and the codec integration.

### Fused Model Structure

The fusion process (via `fuse_moss_tts_delay_with_codec.py`) modifies the standard Transformers config to include codec-specific fields required by the `MossTTSDelayWithCodecProcessor`.

| Field | Source | Description |
|-------|--------|-------------|
| `architectures` | Fused | Set to `["MossTTSDelayWithCodecForConditionalGeneration"]`. |
| `audio_start_token_id` | Tokenizer | ID for the `<|audio_start|>` token. |
| `audio_end_token_id` | Tokenizer | ID for the `<|audio_end|>` token. |
| `audio_pad_code` | Codec | Code used for padding audio sequences (default 1024). |
| `n_vq` | Codec | Number of vector quantization codebooks (typically 32). |
| `downsample_rate` | Codec | Ratio between audio samples and tokens (default 1920). |

### Code Entity Relationship: Fusion Logic

The following diagram illustrates how configuration data flows from separate components into the unified fused model configuration.

```mermaid
graph LR
    subgraph "Input Space"
        LM_Config["language_model/config.json"]
        Codec_Config["codec_model/config.json"]
        Tok_Config["tokenizer.json"]
    end

    subgraph "Fusion Script [fuse_moss_tts_delay_with_codec.py]"
        ResolveTok["resolve_processor_token_strings()"]
        MergeCfg["_create_fused_config()"]
    end

    subgraph "Output Entity"
        Fused_Config["Fused config.json"]
    end

    LM_Config --> MergeCfg
    Codec_Config --> MergeCfg
    Tok_Config --> ResolveTok
    ResolveTok --> MergeCfg
    MergeCfg --> Fused_Config
```

**Sources:** [scripts/fuse_moss_tts_delay_with_codec.py:157-175](), [scripts/fuse_moss_tts_delay_with_codec.py:465-515]()

---

## Processor Configuration (`processor_config.json`)

The `MossTTSDelayWithCodecProcessor` uses a dedicated configuration file to manage text-to-audio alignment and token mapping.

### Processor Fields and Defaults

| Field | Default Value | Implementation Role |
|-------|---------------|---------------------|
| `audio_pad_code` | 1024 | Used in `_get_unified_codes` for audio slots. |
| `text_pad_code` | 151643 | Used for padding text sequences. |
| `n_vq` | 32 | Defines the depth of the delay-pattern codebooks. |
| `downsample_rate` | 1920 | Calculates `audio_pad_lengths` from raw audio. |
| `shift` | True | Boolean flag for internal feature shifting. |

### Processor Initialization Flow

The `MossTTSDelayWithCodecProcessor` initializes by mapping string tokens from the tokenizer to their respective IDs for efficient sequence construction.

```mermaid
graph TD
    subgraph "Processor Class [processing_moss_tts_delay_with_codec.py]"
        Init["__init__"]
        MapIDs["convert_tokens_to_ids"]
        NormText["_normalize_text_input"]
        NormAudio["_normalize_audios"]
    end

    subgraph "Token IDs"
        StartID["audio_start_token_id"]
        EndID["audio_end_token_id"]
        GenID["audio_assistant_gen_slot_token_id"]
    end

    Init --> MapIDs
    MapIDs --> StartID
    MapIDs --> EndID
    MapIDs --> GenID
    
    NormText --> |"Wrapped Text"| Unified["_get_unified_codes"]
    NormAudio --> |"Pad Lengths"| Unified
```

**Sources:** [scripts/processing_moss_tts_delay_with_codec.py:20-80](), [scripts/processing_moss_tts_delay_with_codec.py:127-149]()

---

## Text Normalization and Formatting

Text processing parameters are hardcoded within `normalize_text` to ensure consistent dialogue formatting across all inference modes.

### Normalization Rules

The `normalize_text` function in `generation_utils.py` applies the following transformations:

1.  **Speaker Tag Standardization**: Converts `[1]` to `[S1]` using regex `r"\[(\d+)\]"`.
2.  **Character Stripping**: Removes decorative symbols like `【】《》（）`.
3.  **Laughter Conversion**: 
    *   Chinese "哈哈哈" becomes `[笑]`.
    *   English "hahaha" becomes `[laugh]`.
4.  **Punctuation Mapping**: 
    *   Converts `；：、` to `，`.
    *   Standardizes ellipses (`……`, `...`) to `，`.
5.  **Tag Merging**: Adjacent text segments with the same speaker tag are merged into a single block to prevent redundant tag generation.

**Sources:** [generation_utils.py:12-76](), [generation_utils.py:155-176]()

---

# Page: Development Workflow

# Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- legacy/v0.7/.github/workflows/lint.yaml
- legacy/v0.7/.gitignore
- legacy/v0.7/.pre-commit-config.yaml

</details>



This document describes the code quality tools, linting configuration, and automated checks used by MOSS-TTSD contributors. It covers the pre-commit hook system, formatting tools, validation checks, and continuous integration workflows.

## Overview

MOSS-TTSD uses automated code quality tools to maintain consistency and catch errors before code is committed. The system is built on three components:

1.  **Pre-commit hooks** - Local validation before commits are created.
2.  **Code formatters** - Automated style enforcement (`isort`, `black`).
3.  **GitHub Actions CI** - Automated validation on pull requests via the `Lint` workflow.

All configuration is declarative and version-controlled, ensuring consistent behavior across development environments.

Sources: [.pre-commit-config.yaml:1-32](), [legacy/v0.7/.github/workflows/lint.yaml:1-23]()

## Pre-commit Hook System Architecture

The following diagram shows how the pre-commit system integrates with the development workflow:

```mermaid
flowchart TB
    subgraph "DeveloperActions"
        Edit["Edit Code Files"]
        Stage["git add files"]
        Commit["git commit"]
        Push["git push"]
    end
    
    subgraph "LocalPreCommitHooks"
        PreCommit["pre-commit framework"]
        CheckStage["Check default_stages:<br/>pre-commit, pre-push, manual"]
    end
    
    subgraph "HookExecution"
        FileChecks["File System Checks:<br/>check-symlinks<br/>destroyed-symlinks<br/>check-added-large-files"]
        ContentChecks["Content Checks:<br/>trailing-whitespace<br/>end-of-file-fixer<br/>detect-private-key<br/>debug-statements"]
        SyntaxChecks["Syntax Validation:<br/>check-yaml<br/>check-toml<br/>check-ast"]
        MergeChecks["Merge Safety:<br/>check-merge-conflict<br/>no-commit-to-branch"]
        Formatters["Code Formatters:<br/>isort --profile black<br/>black-jupyter"]
    end
    
    subgraph "Results"
        Pass["All Checks Pass:<br/>Commit Created"]
        Fail["Check Failed:<br/>Commit Blocked<br/>Show Diff"]
        AutoFix["Auto-fixed Files:<br/>Re-stage Required"]
    end
    
    Edit --> Stage
    Stage --> Commit
    Commit --> PreCommit
    PreCommit --> CheckStage
    
    CheckStage --> FileChecks
    CheckStage --> ContentChecks
    CheckStage --> SyntaxChecks
    CheckStage --> MergeChecks
    CheckStage --> Formatters
    
    FileChecks --> Pass
    FileChecks --> Fail
    ContentChecks --> Pass
    ContentChecks --> AutoFix
    SyntaxChecks --> Pass
    SyntaxChecks --> Fail
    MergeChecks --> Fail
    MergeChecks --> Pass
    Formatters --> AutoFix
    
    Pass --> Commit
    AutoFix --> Stage
    
    Commit --> Push
```

**Pre-commit Hook Execution Flow**: When a developer runs `git commit`, the pre-commit framework intercepts the operation and executes configured hooks. Hooks are organized into categories: file system checks validate symlinks and file sizes, content checks clean whitespace and detect secrets, syntax checks validate YAML/TOML/Python, merge checks prevent conflicts and direct commits to protected branches, and formatters automatically fix import order and code style. Hooks either pass (allowing commit), fail (blocking commit), or auto-fix (requiring re-staging).

Sources: [legacy/v0.7/.pre-commit-config.yaml:1-32]()

## Pre-commit Configuration

The pre-commit system is configured in `.pre-commit-config.yaml` with three execution stages defined in `default_stages`: `[pre-commit, pre-push, manual]` [legacy/v0.7/.pre-commit-config.yaml:1]().

| Stage | Trigger | Use Case |
| :--- | :--- | :--- |
| `pre-commit` | Before `git commit` | Catch issues during local development |
| `pre-push` | Before `git push` | Final validation before sharing code |
| `manual` | Via `pre-commit run` | On-demand validation |

Sources: [legacy/v0.7/.pre-commit-config.yaml:1]()

## Code Quality Checks

The system uses hooks from `pre-commit/pre-commit-hooks` [legacy/v0.7/.pre-commit-config.yaml:4-20]() to enforce quality standards:

### File System and Repository Integrity

| Hook | Purpose | Action on Failure |
| :--- | :--- | :--- |
| `check-symlinks` | Validate symlink targets exist [legacy/v0.7/.pre-commit-config.yaml:7]() | Block commit |
| `destroyed-symlinks` | Detect broken symlinks after changes [legacy/v0.7/.pre-commit-config.yaml:8]() | Block commit |
| `check-added-large-files` | Prevent accidental large file commits [legacy/v0.7/.pre-commit-config.yaml:15]() | Block commit |
| `check-shebang-scripts-are-executable` | Ensure scripts with shebangs are executable [legacy/v0.7/.pre-commit-config.yaml:17]() | Block commit |
| `check-merge-conflict` | Detects unresolved merge conflict markers [legacy/v0.7/.pre-commit-config.yaml:16]() | Block commit |
| `no-commit-to-branch` | Prevents direct commits to protected branches [legacy/v0.7/.pre-commit-config.yaml:20]() | Block commit |

### Content Validation and Syntax

| Hook | Purpose | Behavior |
| :--- | :--- | :--- |
| `trailing-whitespace` | Remove trailing whitespace [legacy/v0.7/.pre-commit-config.yaml:9]() | Auto-fix |
| `end-of-file-fixer` | Ensure files end with newline [legacy/v0.7/.pre-commit-config.yaml:10]() | Auto-fix |
| `detect-private-key` | Scan for committed private keys [legacy/v0.7/.pre-commit-config.yaml:18]() | Block commit |
| `debug-statements` | Find leftover `pdb` or `breakpoint` calls [legacy/v0.7/.pre-commit-config.yaml:19]() | Block commit |
| `check-yaml` | Validate YAML syntax [legacy/v0.7/.pre-commit-config.yaml:11]() | Block commit |
| `check-toml` | Validate TOML syntax [legacy/v0.7/.pre-commit-config.yaml:13]() | Block commit |
| `check-ast` | Validate Python syntax via AST parsing [legacy/v0.7/.pre-commit-config.yaml:14]() | Block commit |

The `check-yaml` hook is configured with `args: [--allow-multiple-documents]` [legacy/v0.7/.pre-commit-config.yaml:12]() to support YAML files containing multiple document separators (`---`).

Sources: [legacy/v0.7/.pre-commit-config.yaml:4-20]()

## Code Formatting Tools

MOSS-TTSD uses `isort` and `black` to maintain consistent code style across the repository.

### Import Sorting with isort

The `isort` hook [legacy/v0.7/.pre-commit-config.yaml:25]() is configured with `args: ["--profile", "black"]` [legacy/v0.7/.pre-commit-config.yaml:26]() to ensure that import organization does not conflict with `black` formatting. It automatically groups standard library, third-party, and local imports.

### Code Formatting with black

The project uses the `black-jupyter` hook [legacy/v0.7/.pre-commit-config.yaml:31]() from the `psf/black` repository [legacy/v0.7/.pre-commit-config.yaml:28](). This ensures that both standard Python files (`.py`) and Jupyter notebooks (`.ipynb`) follow the same deterministic formatting rules.

Sources: [legacy/v0.7/.pre-commit-config.yaml:22-32]()

## GitHub Actions CI Workflow

The `Lint` workflow [legacy/v0.7/.github/workflows/lint.yaml:1]() automates code quality enforcement on every pull request.

```mermaid
flowchart TB
    subgraph "Trigger"
        PR["on: [pull_request]"]
    end
    
    subgraph "CI_Job"
        RunOn["runs-on: ubuntu-latest"]
        Checkout["actions/checkout@v4"]
        SetupPy["actions/setup-python@v4<br/>version: '3.10'"]
        InstallPC["pip install pre-commit<br/>pre-commit install"]
        RunLint["pre-commit run --all-files<br/>--show-diff-on-failure"]
    end
    
    PR --> RunOn
    RunOn --> Checkout
    Checkout --> SetupPy
    SetupPy --> InstallPC
    InstallPC --> RunLint
```

**GitHub Actions Linting Workflow**: On each pull request, the CI environment (Ubuntu Latest) sets up Python 3.10 [legacy/v0.7/.github/workflows/lint.yaml:14](), installs the `pre-commit` framework [legacy/v0.7/.github/workflows/lint.yaml:18](), and executes all hooks against all files in the repository [legacy/v0.7/.github/workflows/lint.yaml:22](). The `--show-diff-on-failure` flag ensures that formatting violations are visible in the CI logs for easier debugging.

Sources: [legacy/v0.7/.github/workflows/lint.yaml:1-23]()

## Git Ignore Patterns

The project maintains a `.gitignore` file to prevent temporary and build artifacts from entering the repository.

| Pattern | Purpose |
| :--- | :--- |
| `*.pyc` | Excludes compiled Python bytecode [legacy/v0.7/.gitignore:1]() |
| `outputs/*` | Excludes generated audio and log files from inference [legacy/v0.7/.gitignore:2]() |

Sources: [legacy/v0.7/.gitignore:1-3]()

## Local Development Setup

To align with the project's quality standards, contributors should initialize the pre-commit environment locally:

1.  **Install pre-commit**: `pip install pre-commit`
2.  **Install hooks**: `pre-commit install` [legacy/v0.7/.github/workflows/lint.yaml:19]()
3.  **Manual Check**: To verify all files before a PR, run `pre-commit run --all-files` [legacy/v0.7/.github/workflows/lint.yaml:22]().

### Hook Versions
The following versions are pinned in the configuration to ensure reproducibility:
*   **pre-commit-hooks**: `v5.0.0` [legacy/v0.7/.pre-commit-config.yaml:5]()
*   **isort**: `6.0.1` [legacy/v0.7/.pre-commit-config.yaml:23]()
*   **black**: `24.10.0` [legacy/v0.7/.pre-commit-config.yaml:29]()

Sources: [legacy/v0.7/.pre-commit-config.yaml:1-32](), [legacy/v0.7/.github/workflows/lint.yaml:16-22]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- README_zh.md
- generation_utils.py
- legacy/v0.7/README.md
- scripts/fuse_moss_tts_delay_with_codec.py
- scripts/processing_moss_tts_delay_with_codec.py

</details>



This page provides definitions and technical context for codebase-specific terms, jargon, and domain concepts used throughout the MOSS-TTSD project. It is intended for onboarding engineers to understand the relationship between the mathematical concepts of the model and their concrete implementation in the code.

## Core Concepts

### MossTTSDelay
The primary 8-billion parameter dialogue generation model. It is built upon a Qwen-based foundation and is designed to transform text scripts into multi-speaker conversational audio [README.md:29-36](). Unlike traditional TTS models that focus on single-speaker monologues, MossTTSDelay is architected to handle the rhythm, turn-taking, and persona maintenance of up to 5 speakers [README.md:39-43]().

### MOSS-Audio-Tokenizer (XY-Tokenizer)
A neural audio codec system that serves as the bridge between raw audio waveforms and discrete tokens. It uses a 32kHz high-quality output and provides both semantic and acoustic representations [README.md:49-52]().
*   **Implementation:** The model architecture includes encoders, a ResidualVQ (Residual Vector Quantization) block, and a Vocos-based vocoder for waveform reconstruction.
*   **Code Pointer:** Initialized via `AutoProcessor` using the `codec_path` parameter [README.md:106-110]().

### Delay-Pattern
The specific token interleaving strategy used by the model to handle multiple codebooks from the audio codec. In a multi-codebook setup (where $N$ codebooks represent different levels of acoustic detail), the delay pattern shifts tokens in time so that the model can predict them sequentially or in parallel streams while maintaining temporal alignment.
*   **Implementation:** Managed during inference through the `MossTTSDelayWithCodecProcessor` which handles unified code generation [scripts/processing_moss_tts_delay_with_codec.py:101-105]().

### Speaker Tags
Specialized tokens (e.g., `[S1]`, `[S2]`, `[S3]`, `[S4]`, `[S5]`) used to denote different participants in a dialogue script. These tags instruct the model to switch its internal state to the corresponding speaker's identity and prosody [README.md:39-43]().
*   **Normalization:** The `normalize_text` function converts various numeric formats (like `[1]`) into standard `[S1]` tags [generation_utils.py:12-14]().
*   **Merging:** Consecutive identical tags are merged to ensure clean generation sequences [generation_utils.py:155-176]().

---

## Code Entity Mapping

The following diagram maps high-level system components to their specific class and function implementations within the repository.

**System to Code Entity Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Text Script"]
        B["Reference Audio"]
        C["Dialogue Generation"]
    end

    subgraph "Code Entity Space"
        A -->|"normalize_text()"| D["generation_utils.py"]
        B -->|"encode_audios_from_wav()"| E["AutoProcessor"]
        C -->|"MossTTSDelay"| F["language_model"]
        
        E --> G["MOSS-Audio-Tokenizer"]
        F --> H["lm_heads (Multi-Codebook)"]
        
        D --> I["_merge_consecutive_speaker_tags"]
    end
    
    subgraph "Deployment Entities"
        J["SGLang Fusion"] --> K["fuse_moss_tts_delay_with_codec.py"]
        K --> L["MossTTSDelayWithCodecProcessor"]
    end
```
**Sources:** [README.md:101-122](), [generation_utils.py:12-76](), [scripts/fuse_moss_tts_delay_with_codec.py:24-29]()

---

## Technical Terms & Jargon

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **Continuation Workflow** | The process of providing reference audio and its transcript as a "prefix" so the model continues generating in that specific voice. | [README.md:89-91]() |
| **Zero-Shot Voice Cloning** | Synthesizing a new speaker's voice using only 10-20 seconds of unseen reference audio without fine-tuning. | [README.md:43-43]() |
| **SGLang Fusion** | The process of merging the `MossTTSDelay` model weights with the `codec_model` weights into a single checkpoint for optimized inference. | [scripts/fuse_moss_tts_delay_with_codec.py:18-20]() |
| **ResidualVQ (RVQ)** | A quantization technique where audio is represented by multiple layers (codebooks) of indices, each refining the residual error of the previous. | [scripts/processing_moss_tts_delay_with_codec.py:75-77]() |
| **TTFA** | Time-to-First-Audio. An optimization metric for streaming inference to minimize the delay before the first chunk of audio is heard. | [README.md:53-53]() |

---

## Data Flow: From Script to Waveform

This diagram illustrates the internal data flow, highlighting how text and audio prompts are processed by the core classes.

**Dialogue Generation Data Flow**
```mermaid
sequenceDiagram
    participant U as User Input (JSONL)
    participant P as MossTTSDelayWithCodecProcessor
    participant M as MossTTSDelay (LLM)
    participant C as MOSS-Audio-Tokenizer (Codec)
    
    U->>P: Text + Prompt Audio
    Note over P: normalize_text()
    P->>C: encode_audios_from_wav()
    C-->>P: Audio Tokens (Codebooks)
    P->>M: Unified Input Tokens (Text + Audio)
    Note over M: Generate next tokens via Delay-Pattern
    M-->>P: Predicted Audio Tokens
    P->>C: detokenize / decode()
    C-->>U: Final Waveform (32kHz)
```
**Sources:** [README.md:146-180](), [scripts/processing_moss_tts_delay_with_codec.py:82-125](), [generation_utils.py:12-57]()

---

## Evaluation and Parameters

### Sampling Arguments
The model uses standard LLM sampling parameters, but with specific defaults tuned for audio prosody. These are resolved in a priority chain: CLI Arguments > `generation_config.json` > Hardcoded Fallbacks [generation_utils.py:194-217]().
*   **Temperature:** Controls the diversity of the prosody (Default: 1.1) [generation_utils.py:197-197]().
*   **Top_P:** Nucleus sampling to ensure high-probability token selection (Default: 0.9) [generation_utils.py:198-198]().
*   **Repetition Penalty:** Prevents the model from getting stuck in acoustic loops (Default: 1.1) [generation_utils.py:200-200]().

### Special Tokens
*   `[laugh]` / `[笑]`: Tokens used to trigger expressive laughter in the output [generation_utils.py:29-30]().
*   `audio_start_token` / `audio_end_token`: Boundary markers used in the unified sequence to separate text from acoustic data [scripts/processing_moss_tts_delay_with_codec.py:27-28]().

**Sources:** [generation_utils.py:194-217](), [scripts/processing_moss_tts_delay_with_codec.py:24-36]()