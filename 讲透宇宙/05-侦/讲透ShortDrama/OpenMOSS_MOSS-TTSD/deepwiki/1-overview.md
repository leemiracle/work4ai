<!-- source: DeepWiki mcp.deepwiki.com · repo OpenMOSS/MOSS-TTSD · page 1 Overview · fetched 2026-11-12 -->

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

