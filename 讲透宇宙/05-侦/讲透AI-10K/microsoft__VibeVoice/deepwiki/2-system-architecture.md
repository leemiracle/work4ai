<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/VibeVoice · page 2 System Architecture · fetched 2026-11-19 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demo/web/index.html](demo/web/index.html)
- [pyproject.toml](pyproject.toml)
- [vibevoice/__init__.py](vibevoice/__init__.py)
- [vibevoice/modular/__init__.py](vibevoice/modular/__init__.py)
- [vibevoice/processor/__init__.py](vibevoice/processor/__init__.py)

</details>



This page describes the shared architectural foundation of the VibeVoice model family. VibeVoice utilizes a next-token diffusion framework that integrates Large Language Models (LLMs) with continuous speech tokenizers to bridge natural language processing and high-fidelity audio synthesis.

## Architectural Foundation

The VibeVoice system is built on a unified framework consisting of four primary pillars: continuous speech tokenizers, a next-token diffusion objective, a Qwen2.5-based LLM backbone, and a specialized diffusion head.

```mermaid
graph TB
    subgraph "Input Processing"
        AUDIO_IN["Audio Input (ASR)"]
        TEXT_IN["Text Input (TTS)"]
        PROMPT["User Context/Hotwords"]
    end
    
    subgraph "VibeVoice Core [vibevoice.modular]"
        BACKBONE["Qwen2.5 LLM Backbone<br/>(Decoder-only Transformer)"]
        
        subgraph "Speech Tokenization [vibevoice.processor]"
            SEMANTIC["Semantic Tokenizer<br/>(7.5 Hz)"]
            ACOUSTIC["Acoustic Tokenizer<br/>(7.5 Hz)"]
        end
        
        DIFF_HEAD["Diffusion Head<br/>(Next-Token Diffusion)"]
    end
    
    subgraph "Output Generation"
        TRANSCRIPT["Structured Transcription<br/>(Who, When, What)"]
        SPEECH_OUT["High-Fidelity Audio"]
    end

    AUDIO_IN --> SEMANTIC
    AUDIO_IN --> ACOUSTIC
    SEMANTIC --> BACKBONE
    ACOUSTIC --> BACKBONE
    TEXT_IN --> BACKBONE
    PROMPT --> BACKBONE
    
    BACKBONE --> DIFF_HEAD
    BACKBONE --> TRANSCRIPT
    DIFF_HEAD --> SPEECH_OUT
```

**Sources:** [README.md:54-58](), [vibevoice/processor/__init__.py:1-11]()

### Continuous Speech Tokenizers
VibeVoice employs both Acoustic and Semantic tokenizers operating at an ultra-low frame rate of **7.5 Hz**. This design choice allows the model to process extremely long sequences (up to 60-90 minutes) by significantly reducing the number of tokens required to represent audio while maintaining high fidelity.
*   **Acoustic Tokenizer**: Captures fine-grained audio details.
*   **Semantic Tokenizer**: Extracts high-level linguistic and speaker information.

**Sources:** [README.md:58-59](), [README.md:78-79]()

### Next-Token Diffusion Framework
Unlike traditional autoregressive audio models that predict discrete codes, VibeVoice uses a next-token diffusion framework. The LLM backbone predicts the "context" for the next audio segment, and the diffusion head refines this into high-fidelity acoustic details. This approach combines the reasoning capabilities of LLMs with the generative quality of diffusion models.

**Sources:** [README.md:58-59]()

## Package Structure

The `vibevoice` Python package is organized into modular components to support different tasks (ASR, TTS, and Real-time streaming). The package is defined as a standard Python distribution via `pyproject.toml`.

| Module | Purpose | Key Entities |
| :--- | :--- | :--- |
| `vibevoice.modular` | Core model definitions and inference logic. | `VibeVoiceStreamingConfig`, `VibeVoiceStreamingModel`, `VibeVoiceStreamingForConditionalGenerationInference` |
| `vibevoice.processor` | Audio/Text preprocessing and tokenization. | `VibeVoiceProcessor`, `VibeVoiceTokenizerProcessor`, `AudioNormalizer` |
| `vllm_plugin` | High-throughput deployment integration. | `register_vibevoice` |

**Sources:** [pyproject.toml:5-7](), [pyproject.toml:47-48](), [vibevoice/__init__.py:1-16](), [vibevoice/modular/__init__.py:1-14](), [vibevoice/processor/__init__.py:1-11]()

## Model Variants

VibeVoice is distributed in four distinct variants optimized for different scales and tasks. For a detailed comparison of parameter counts and capabilities, see [Model Variants](#2.1).

*   **VibeVoice-ASR-7B**: A large-scale model for long-form speech recognition (60+ minutes), diarization, and timestamping.
*   **VibeVoice-ASR-Streaming-7B**: A unified streaming ASR model that transcribes as speech arrives.
*   **VibeVoice-TTS-1.5B**: Optimized for long-form multi-speaker synthesis (Note: code removed from main repo for RAI compliance).
*   **VibeVoice-Realtime-0.5B**: A small, low-latency model designed for streaming text-to-speech with ~200ms first-token latency.

**Sources:** [README.md:27-27](), [README.md:35-36](), [README.md:44-45](), [README.md:47-47](), [README.md:65-71]()

## Core Architecture Components

The internal logic relies on a composition pattern where specialized configuration classes define the behavior of the tokenizers and the diffusion head.

```mermaid
classDiagram
    class VibeVoiceConfig {
        +is_composition: bool
        +get_text_config()
    }
    class VibeVoiceASRConfig {
        +semantic_tokenizer_config
        +acoustic_tokenizer_config
    }
    class VibeVoiceStreamingConfig {
        +diffusion_head_config
    }
    class VibeVoiceTokenizerProcessor {
        +encode()
        +decode()
    }
    class VibeVoiceStreamingForConditionalGenerationInference {
        +generate()
    }
    VibeVoiceConfig <|-- VibeVoiceASRConfig
    VibeVoiceConfig <|-- VibeVoiceStreamingConfig
    VibeVoiceStreamingConfig *-- VibeVoiceTokenizerProcessor : uses
    VibeVoiceStreamingForConditionalGenerationInference --> VibeVoiceStreamingModel : wraps
```

For a deep dive into the projection layers (`SpeechConnector`), the Qwen2 backbone integration, and specific configuration parameters, see [Core Architecture](#2.2).

**Sources:** [vibevoice/modular/__init__.py:2-11](), [vibevoice/processor/__init__.py:4-10]()

---

