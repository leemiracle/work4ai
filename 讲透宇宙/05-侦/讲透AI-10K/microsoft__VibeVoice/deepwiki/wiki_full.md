# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Figures/MOS-preference.png](Figures/MOS-preference.png)
- [Figures/VibeVoice.jpg](Figures/VibeVoice.jpg)
- [Figures/VibeVoice_logo.png](Figures/VibeVoice_logo.png)
- [Figures/VibeVoice_logo_white.png](Figures/VibeVoice_logo_white.png)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [demo/web/index.html](demo/web/index.html)

</details>



## Purpose and Scope

VibeVoice is a family of open-source frontier voice AI models developed by Microsoft, encompassing both **Automatic Speech Recognition (ASR)** and **Text-to-Speech (TTS)** capabilities. This document introduces the core architectural philosophy shared across the VibeVoice family, details the primary model variants—including new streaming ASR capabilities—and provides a technical map of the system's capabilities and implementation strategies.

Sources: [README.md:54-58](), [README.md:27-27]()

## What is VibeVoice

VibeVoice represents a shift toward unified, long-form audio processing. Unlike traditional speech systems that process audio in short, disconnected chunks, VibeVoice is designed for **holistic sequence modeling**. It can handle up to 60 minutes of audio in a single pass for ASR or generate consistent multi-speaker audio for TTS.

### Key Capabilities

*   **Long-form Context**: Support for up to 64K token context windows in ASR tasks [README.md:35-35]().
*   **Rich Transcription**: Joint ASR, diarization, and timestamping (Who, When, What) [README.md:35-35]().
*   **Streaming ASR**: Real-time transcription that emits text per audio chunk while audio is still arriving [README.md:39-39]().
*   **Low Latency TTS**: Real-time streaming TTS with ~200ms first-audible-token latency [README.md:44-44]().
*   **Multilingual Support**: Native support for over 50 languages in ASR and 9+ languages in TTS [README.md:36-36](), [README.md:42-42]().

## Shared Architectural Philosophy

The VibeVoice family is built on a unified technical foundation: **Continuous Speech Tokenizers** combined with a **Next-Token Diffusion** framework.

### The Next-Token Diffusion Framework

VibeVoice leverages a Large Language Model (LLM) backbone (typically from the Qwen2.5 family) to provide high-level semantic understanding and dialogue flow. This is coupled with a diffusion head that generates high-fidelity acoustic details.

**Conceptual Model Architecture**
```mermaid
graph TD
    subgraph "Input Space"
        A["Audio Input (ASR)"]
        T["Text Input (TTS)"]
    end

    subgraph "Tokenization Layer"
        ST["Semantic Tokenizer<br/>(Captures speech semantics)"]
        AT["Acoustic Tokenizer<br/>(7.5 Hz frame rate)"]
    end

    subgraph "Backbone LLM"
        Q["Qwen2.5 Backbone<br/>(0.5B / 1.5B / 7B)"]
    end

    subgraph "Generation Head"
        DH["Diffusion Head<br/>(Next-token diffusion)"]
    end

    A --> ST
    A --> AT
    ST --> Q
    AT --> Q
    T --> Q
    Q --> DH
    DH --> Output["High-Fidelity Audio / Rich Text"]

    style Q stroke-width:4px
```

**Key Technical Components:**
1.  **Continuous Speech Tokenizers**: Operating at an ultra-low frame rate of **7.5 Hz**, these tokenizers (Acoustic and Semantic) preserve audio fidelity while drastically reducing the computational cost of long sequences [README.md:58-58]().
2.  **Backbone LLM**: Models utilize Qwen2.5 variants to understand context. For example, `VibeVoice-ASR-7B` uses a 7B parameter backbone to handle complex multilingual transcriptions [README.md:67-67]().
3.  **Diffusion Head**: Instead of discrete token prediction, VibeVoice uses a diffusion-based approach to model the continuous acoustic space, ensuring natural-sounding results [README.md:58-58]().

Sources: [README.md:54-58]()

## Model Variants

VibeVoice is released in distinct variants optimized for different task directions and scales.

### Model Comparison Table

| Model Variant | Scale | Primary Task | Key Feature | HF Access |
| :--- | :--- | :--- | :--- | :--- |
| **VibeVoice-ASR-7B** | 7B | Speech-to-Text | 60-min single-pass; Rich Transcription | [HF Link](https://huggingface.co/microsoft/VibeVoice-ASR) |
| **VibeVoice-ASR-Streaming** | 7B | Streaming ASR | Continuous transcription; Hotwords support | [HF Link](https://huggingface.co/microsoft/VibeVoice-ASR-Streaming-7B) |
| **VibeVoice-ASR-BitNet** | 7B | CPU ASR | Quantized (I8_S + I2_S) for Edge CPU | [HF Link](https://huggingface.co/microsoft/VibeVoice-ASR-BitNet) |
| **VibeVoice-TTS-1.5B** | 1.5B | Text-to-Speech | 90-min multi-speaker synthesis | [HF Link](https://huggingface.co/microsoft/VibeVoice-1.5B) |
| **VibeVoice-Realtime-0.5B** | 0.5B | Streaming TTS | ~200ms latency; Streaming text input | [HF Link](https://huggingface.co/microsoft/VibeVoice-Realtime-0.5B) |

Sources: [README.md:27-29](), [README.md:65-71]()

### 1. VibeVoice-ASR (Batch & Streaming)
Designed for long-form transcription, these models perform ASR, speaker diarization, and timestamping simultaneously. The **Streaming** variant emits text per audio chunk as speech arrives [README.md:39-39](). Both support **Customized Hotwords**, allowing users to provide technical terms or names to improve recognition accuracy in specialized domains [README.md:35-35]().

### 2. VibeVoice-ASR-BitNet
An edge-optimized version of the ASR model compressed from 4.62 GB to 1.58 GB. It enables real-time inference (RTF < 1) on standard CPUs using 3+ threads without requiring a GPU [README.md:29-29]().

### 3. VibeVoice-Realtime-0.5B
Optimized for speed, this variant uses an interleaved windowed generation design to achieve sub-second latency (~200ms first token). It is ideal for interactive AI agents and supports streaming text input [README.md:44-44]().

## System Implementation Map

The following diagram bridges the high-level concepts to the specific code entities found within the repository.

**Code Entity Mapping**
```mermaid
graph LR
    subgraph "Logical Systems"
        ASR_System["ASR Batch/Streaming"]
        TTS_System["Realtime TTS Service"]
    end

    subgraph "Code Entities"
        V_ASR["VibeVoiceASRForConditionalGeneration"]
        V_STREAM["VibeVoiceStreamingForConditionalGeneration"]
        V_PROC["VibeVoiceTokenizerProcessor"]
        V_CONFIG["VibeVoiceConfig"]
    end

    V_CONFIG --> V_ASR
    V_CONFIG --> V_STREAM
    V_PROC --> ASR_System
    V_ASR --> ASR_System
    V_STREAM --> TTS_System
    
    ASR_System -.->|Env Var| FFMPEG_LIMIT["VIBEVOICE_FFMPEG_MAX_CONCURRENCY"]
    TTS_System -.->|Frontend| WEB_UI["demo/web/index.html"]
```

Sources: [README.md:33-39](), [demo/web/index.html:1-4]()

## Responsible AI and Licensing

VibeVoice is released under the **MIT License** [LICENSE:1-21](). 

The project adheres to strict **Responsible AI Guidelines**. Microsoft removed the VibeVoice-TTS synthesis code from the public repository in September 2025 following discoveries of use cases inconsistent with research intent [README.md:47-47](). Security vulnerabilities should be reported through official Microsoft channels rather than public GitHub issues [SECURITY.md:8-12]().

Sources: [LICENSE:1-21](), [README.md:47-47](), [SECURITY.md:8-12]()

---

# Page: System Architecture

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

# Page: Model Variants

# Model Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Figures/VibeVoice-TTS-results.jpg](Figures/VibeVoice-TTS-results.jpg)
- [Figures/language_distribution_horizontal.png](Figures/language_distribution_horizontal.png)
- [README.md](README.md)
- [demo/web/index.html](demo/web/index.html)
- [docs/vibevoice-asr.md](docs/vibevoice-asr.md)
- [docs/vibevoice-realtime-0.5b.md](docs/vibevoice-realtime-0.5b.md)
- [docs/vibevoice-tts.md](docs/vibevoice-tts.md)

</details>



This page provides a technical comparison of the four primary model variants in the VibeVoice family: **VibeVoice-ASR-7B**, **VibeVoice-ASR-Streaming-7B**, **VibeVoice-TTS-1.5B**, and **VibeVoice-Realtime-0.5B**. While they share a core architectural philosophy based on continuous speech tokenization and next-token diffusion, each is specialized for distinct tasks ranging from long-form batch transcription to low-latency streaming synthesis.

---

## Variant Side-by-Side Comparison

VibeVoice models are categorized by their task direction, parameter scale, and processing mode (batch vs. streaming).

| Feature | VibeVoice-ASR-7B | VibeVoice-ASR-Streaming-7B | VibeVoice-TTS-1.5B | VibeVoice-Realtime-0.5B |
| :--- | :--- | :--- | :--- | :--- |
| **Primary Task** | Speech Recognition (ASR) | Streaming ASR | Text-to-Speech (TTS) | Streaming TTS |
| **Parameter Scale** | 7.0 Billion | 7.0 Billion | 1.5 Billion | 0.5 Billion |
| **Base LLM** | Qwen2.5-7B | Qwen2.5-7B | Qwen2.5-1.5B | Qwen2.5-0.5B |
| **Task Direction** | Audio $\rightarrow$ Text | Audio $\rightarrow$ Text (Streaming) | Text $\rightarrow$ Audio | Text $\rightarrow$ Audio (Streaming) |
| **Context Window** | 64K (~60 min) | 64K (Session-based) | 64K (~90 min) | 8K (~10 min) |
| **Tokenizer(s)** | Semantic + Acoustic | Semantic + Acoustic | Semantic + Acoustic | Acoustic Only |
| **Unique Capability** | Who/When/What Transcription | Per-chunk Emission | 4-Speaker Conversations | ~200ms First-Token Latency |
| **Availability** | [Active](https://huggingface.co/microsoft/VibeVoice-ASR) | [Active](https://huggingface.co/microsoft/VibeVoice-ASR-Streaming-7B) | [Disabled](https://huggingface.co/microsoft/VibeVoice-1.5B) | [Active](https://huggingface.co/microsoft/VibeVoice-Realtime-0.5B) |

**Sources:** [README.md:27-29](), [README.md:65-71](), [docs/vibevoice-asr.md:6-12](), [docs/vibevoice-tts.md:15-20](), [docs/vibevoice-realtime-0.5b.md:28-35]()

---

## 1. VibeVoice-ASR-7B (Long-form Batch)

VibeVoice-ASR is a unified model that treats speech recognition as a long-context sequence generation task. It processes up to 60 minutes of audio in a single pass without chunking [docs/vibevoice-asr.md:18-19]().

### Technical Implementation
The model performs **Rich Transcription**, jointly generating text content, speaker labels (diarization), and timestamps [docs/vibevoice-asr.md:24-25](). It utilizes `VibeVoiceASRForConditionalGeneration` to handle multimodal inputs through projection layers.

```mermaid
graph TD
    subgraph "Input Layer [VibeVoiceTokenizerProcessor]"
        Audio["60-min Audio"] --> Norm["AudioNormalizer"]
        Norm --> STok["Semantic Tokenizer (7.5Hz)"]
        Norm --> ATok["Acoustic Tokenizer (7.5Hz)"]
    end

    subgraph "Model Backbone [VibeVoiceASRForConditionalGeneration]"
        STok --> Proj["SpeechConnector"]
        ATok --> Proj
        Proj --> Qwen["Qwen2.5-7B Decoder"]
        HW["Customized Hotwords"] --> Qwen
    end

    subgraph "Output Space"
        Qwen --> RichText["Structured Output:<br/>[Speaker] [Timestamp] Text"]
    end
```
**Diagram: VibeVoice-ASR Batch Data Flow**

**Sources:** [docs/vibevoice-asr.md:6-10](), [docs/vibevoice-asr.md:33-35](), [README.md:58-60]()

---

## 2. VibeVoice-ASR-Streaming-7B (Unified Streaming)

Released in September 2026, this variant provides continuous transcription as speech arrives [README.md:27](). It maintains the 7B scale to ensure high accuracy for "who said what" even in streaming scenarios.

### Unique Capabilities
- **Per-chunk Emission:** Emits text tokens once per audio chunk rather than waiting for the end of a long file [README.md:39]().
- **Prefix-Cached Sessions:** Utilizes vLLM-based streaming deployment with prefix caching to manage session state efficiently [README.md:39]().
- **Hotword Support:** Supports customized context even in streaming mode [README.md:27]().

**Sources:** [README.md:27-28](), [README.md:39]()

---

## 3. VibeVoice-TTS-1.5B (Long-form Synthesis)

VibeVoice-TTS is designed for expressive, multi-speaker conversational audio generation [docs/vibevoice-tts.md:6]().

### Key Capabilities
- **Multi-speaker Support:** Handles up to 4 distinct speakers with natural turn-taking [docs/vibevoice-tts.md:27-28]().
- **Long-form Stability:** Generates up to 90 minutes of audio in a single pass [docs/vibevoice-tts.md:24-25]().
- **Emergent Behaviors:** Exhibits spontaneous background music (BGM) and singing, attributed to the non-denoised training data [docs/vibevoice-tts.md:114-129]().

**Note:** The code for this variant was removed from the repository to ensure responsible AI use, although technical specifications remain documented [README.md:47-50]().

**Sources:** [docs/vibevoice-tts.md:6-10](), [docs/vibevoice-tts.md:38-46](), [README.md:47-50]()

---

## 4. VibeVoice-Realtime-0.5B (Streaming Synthesis)

The Realtime variant is a lightweight 0.5B model optimized for ultra-low latency, producing initial speech in ~200ms [docs/vibevoice-realtime-0.5b.md:8]().

### Architectural Divergence
To minimize latency, this model removes the semantic tokenizer and relies solely on an efficient acoustic tokenizer operating at 7.5 Hz [docs/vibevoice-realtime-0.5b.md:17]().

```mermaid
graph LR
    subgraph "Streaming Input [StreamingTTSService]"
        TextStream["Incremental Text Tokens"]
    end

    subgraph "Model Backbone [VibeVoiceStreamingForConditionalGenerationInference]"
        TextStream --> QwenTiny["Qwen2.5-0.5B"]
        Voice["Voice Preset (.pt)"] --> QwenTiny
        QwenTiny --> DiffHead["Diffusion Head (DDPM/DPM)"]
    end

    subgraph "Acoustic Reconstruction"
        DiffHead --> ATok["Acoustic Tokenizer (7.5Hz)"]
        ATok --> PCM["PCM16 Audio Chunks"]
    end

    PCM --> WS["WebSocket /stream"]
```
**Diagram: VibeVoice-Realtime Streaming Pipeline**

### Capabilities
- **First-Token Latency:** ~200ms audible latency [docs/vibevoice-realtime-0.5b.md:30]().
- **Speaker Presets:** Uses embedded voice prompts (e.g., stored in `voices/streaming_model/`) to mitigate deepfake risks [docs/vibevoice-realtime-0.5b.md:37]().
- **Multilingual:** Includes experimental support for 9 languages (DE, FR, IT, JP, KR, NL, PL, PT, ES) [docs/vibevoice-realtime-0.5b.md:15]().

**Sources:** [docs/vibevoice-realtime-0.5b.md:8-18](), [docs/vibevoice-realtime-0.5b.md:107-113](), [README.md:42-44]()

---

## Tokenizer Architecture Comparison

The ultra-low frame rate (7.5 Hz) continuous tokenizer is the foundation of the VibeVoice family, but its composition varies:

| Component | ASR-7B / ASR-Streaming | TTS-1.5B | Realtime-0.5B |
| :--- | :--- | :--- | :--- |
| **Acoustic Tokenizer** | Required (Input) | Required (Output) | Required (Output) |
| **Semantic Tokenizer** | Required (Input) | Required (Output) | **Removed** |
| **Diffusion Head** | N/A | Required | Required |
| **Sampling rate** | 7.5 Hz | 7.5 Hz | 7.5 Hz |

**Sources:** [README.md:58](), [docs/vibevoice-tts.md:41-42](), [docs/vibevoice-realtime-0.5b.md:17]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Figures/VibeVoice_ASR_archi.png](Figures/VibeVoice_ASR_archi.png)
- [demo/vibevoice_asr_gradio_demo.py](demo/vibevoice_asr_gradio_demo.py)
- [demo/vibevoice_asr_inference_from_file.py](demo/vibevoice_asr_inference_from_file.py)
- [vibevoice/modular/configuration_vibevoice.py](vibevoice/modular/configuration_vibevoice.py)
- [vibevoice/modular/modeling_vibevoice.py](vibevoice/modular/modeling_vibevoice.py)
- [vibevoice/modular/modular_vibevoice_diffusion_head.py](vibevoice/modular/modular_vibevoice_diffusion_head.py)
- [vibevoice/processor/audio_utils.py](vibevoice/processor/audio_utils.py)
- [vllm_plugin/inputs.py](vllm_plugin/inputs.py)
- [vllm_plugin/model.py](vllm_plugin/model.py)

</details>



## Purpose and Scope

The VibeVoice core architecture provides a unified framework for both discriminative (ASR) and generative (TTS) speech tasks. It is built upon a shared foundation of continuous speech tokenizers operating at a low frame rate (7.5 Hz), a Qwen2-based LLM backbone, and a next-token diffusion framework. This architecture enables high-fidelity audio processing with long-context capabilities, such as 60-minute single-pass ASR and low-latency streaming TTS.

The system uses a composition-based configuration pattern where high-level model configs (e.g., `VibeVoiceASRConfig`, `VibeVoiceStreamingConfig`) aggregate sub-component configurations for the acoustic/semantic tokenizers and the diffusion head.

---

## Shared Architectural Foundation

VibeVoice models share a common structural blueprint consisting of four primary modules: Speech Tokenizers, SpeechConnectors, the LLM Backbone, and the Diffusion Head.

### System Component Map

The following diagram bridges the high-level system components to their respective code entities within the `vibevoice` package.

```mermaid
graph TD
    subgraph "Speech Tokenization Space"
        AT["Acoustic Tokenizer<br/>(VibeVoiceAcousticTokenizerModel)"]
        ST["Semantic Tokenizer<br/>(VibeVoiceSemanticTokenizerModel)"]
    end

    subgraph "Projection & Alignment"
        AC["Acoustic Connector<br/>(SpeechConnector)"]
        SC["Semantic Connector<br/>(SpeechConnector)"]
    end

    subgraph "Language Modeling Backbone"
        QW["Qwen2 Decoder<br/>(AutoModel / Qwen2Config)"]
    end

    subgraph "Generation & Diffusion"
        DH["Diffusion Head<br/>(VibeVoiceDiffusionHead)"]
        NS["Noise Scheduler<br/>(DPMSolverMultistepScheduler)"]
    end

    AT --> AC
    ST --> SC
    AC --> QW
    SC --> QW
    QW --> DH
    DH --> NS
```

**Sources:** [vibevoice/modular/modeling_vibevoice.py:120-143](), [vibevoice/modular/modeling_vibevoice.py:59-70](), [vibevoice/modular/configuration_vibevoice.py:182-190]()

---

## Internal Components

### 1. Speech Tokenizers (Acoustic & Semantic)
VibeVoice utilizes two distinct continuous tokenizers to represent audio. Unlike discrete tokenizers (e.g., EnCodec), these produce continuous latent vectors at a frame rate of 7.5 Hz.
- **Acoustic Tokenizer**: Captures fine-grained paralinguistic information (pitch, timbre, emotion). Defined via `VibeVoiceAcousticTokenizerConfig` [vibevoice/modular/configuration_vibevoice.py:31-62]().
- **Semantic Tokenizer**: Captures linguistic content and phonetic structure. Defined via `VibeVoiceSemanticTokenizerConfig` [vibevoice/modular/configuration_vibevoice.py:94-121]().

### 2. SpeechConnector Projection Layers
The `SpeechConnector` class [vllm_plugin/model.py:135-150]() acts as a bridge between the tokenizer latent space and the LLM embedding space. It consists of:
- A linear layer (`fc1`) to project from input dimensions to LLM `output_dim` [vllm_plugin/model.py:142]().
- `LlamaRMSNorm` for feature normalization [vllm_plugin/model.py:143]().
- A second linear layer (`fc2`) to finalize the alignment [vllm_plugin/model.py:144]().

### 3. Qwen2 Decoder Backbone
The core reasoning engine is a Qwen2-based causal language model. 
- In **ASR** tasks, it processes speech embeddings (via connectors) and text tokens to generate transcriptions [demo/vibevoice_asr_gradio_demo.py:81-87]().
- In **TTS** tasks, it generates the next acoustic latent in a causal sequence.

### 4. Diffusion Head
The `VibeVoiceDiffusionHead` [vibevoice/modular/modular_vibevoice_diffusion_head.py:191-201]() is responsible for predicting the audio latents. It implements a multi-layer transformer architecture that integrates:
- **TimestepEmbedder**: Sinusoidal embeddings for diffusion timesteps [vibevoice/modular/modular_vibevoice_diffusion_head.py:48-93]().
- **HeadLayer**: Transformer blocks using `adaLN_modulation` (Adaptive Layer Norm) to condition the diffusion process on the LLM's hidden states [vibevoice/modular/modular_vibevoice_diffusion_head.py:126-162]().

**Sources:** [vllm_plugin/model.py:135-150](), [vibevoice/modular/modular_vibevoice_diffusion_head.py:191-201](), [vibevoice/modular/configuration_vibevoice.py:148-180]()

---

## Configuration Composition Pattern

VibeVoice uses a hierarchical configuration pattern where a master config class inherits from `PretrainedConfig` and contains instances of sub-configs. This allows for modular swapping of tokenizers or LLM backbones.

### Configuration Hierarchy

```mermaid
classDiagram
    class VibeVoiceConfig {
        +is_composition: bool = True
        +acoustic_tokenizer_config: VibeVoiceAcousticTokenizerConfig
        +semantic_tokenizer_config: VibeVoiceSemanticTokenizerConfig
        +decoder_config: Qwen2Config
        +diffusion_head_config: VibeVoiceDiffusionHeadConfig
    }
    class VibeVoiceASRConfig {
        +is_composition: bool = True
        +acoustic_tokenizer_config
        +semantic_tokenizer_config
        +decoder_config
    }
    
    VibeVoiceConfig --|> PretrainedConfig
    VibeVoiceASRConfig --|> PretrainedConfig
```

### Key Configuration Implementation Details
- **Serialization**: The `_convert_dtype_to_string` helper [vibevoice/modular/configuration_vibevoice.py:14-28]() ensures that `torch.dtype` objects are converted to strings (e.g., `"bfloat16"`) to prevent JSON serialization errors during model saving.
- **Composition Flag**: Classes like `VibeVoiceConfig` set `is_composition = True` [vibevoice/modular/configuration_vibevoice.py:184]() and define a `sub_configs` map [vibevoice/modular/configuration_vibevoice.py:185-188]() to manage internal components.
- **Audio Preprocessing**: The `VibeVoiceTokenizerProcessor` (referenced in ASR paths) handles audio loading via `load_audio_use_ffmpeg` [vibevoice/processor/audio_utils.py:24-77]() and normalization via `AudioNormalizer` [vibevoice/processor/audio_utils.py:149-217]().

**Sources:** [vibevoice/modular/configuration_vibevoice.py:182-205](), [vibevoice/modular/configuration_vibevoice.py:14-28](), [vibevoice/processor/audio_utils.py:24-77]()

---

## Data Flow: From Audio to Text (ASR)

In the ASR path (e.g., `VibeVoiceASRForConditionalGeneration`), raw audio is processed into continuous tokens which are then projected into the LLM space.

```mermaid
flowchart LR
    Audio["Raw Audio<br/>(24kHz)"] --> AT["Acoustic Tokenizer<br/>(encode)"]
    Audio --> ST["Semantic Tokenizer<br/>(encode)"]
    
    subgraph "Feature Projection"
        AT --> AC["Acoustic Connector<br/>(SpeechConnector)"]
        ST --> SC["Semantic Connector<br/>(SpeechConnector)"]
    end
    
    AC --> LLM["Qwen2 LLM<br/>(forward pass)"]
    SC --> LLM
    LLM --> LMHead["lm_head<br/>(Linear)"]
    LMHead --> Text["Generated Text<br/>(Transcriptions)"]
```

**Sources:** [vllm_plugin/model.py:168-182](), [demo/vibevoice_asr_inference_from_file.py:128-160](), [demo/vibevoice_asr_gradio_demo.py:148-179]()

---

# Page: VibeVoice-ASR

# VibeVoice-ASR

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Figures/VibeVoice_ASR_archi.png](Figures/VibeVoice_ASR_archi.png)
- [Figures/language_distribution_horizontal.png](Figures/language_distribution_horizontal.png)
- [demo/vibevoice_asr_gradio_demo.py](demo/vibevoice_asr_gradio_demo.py)
- [demo/vibevoice_asr_inference_from_file.py](demo/vibevoice_asr_inference_from_file.py)
- [docs/vibevoice-asr.md](docs/vibevoice-asr.md)
- [vibevoice/modular/modeling_vibevoice.py](vibevoice/modular/modeling_vibevoice.py)

</details>



[![Hugging Face](https://img.shields.io/badge/HuggingFace-Collection-orange?logo=huggingface)](https://huggingface.co/microsoft/VibeVoice-ASR)
[![Live Playground](https://img.shields.io/badge/Live-Playground-green?logo=gradio)](https://aka.ms/vibevoice-asr)

This page is the landing section for **VibeVoice-ASR**, covering what the model is, what it produces, and how the codebase is organized around it. The five sub-pages go deeper into each operational area:

- **[Features and Capabilities](#3.1)** — Evaluation benchmarks (DER, cpWER, tcpWER, WER), supported languages (50+), and the Rich Transcription output format.
- **[Python Inference](#3.2)** — Direct inference classes (`VibeVoiceASRBatchInference`, `VibeVoiceASRInference`), the Gradio demo, and model forward pass logic.
- **[vLLM Deployment](#3.3)** — High-throughput OpenAI-compatible serving via Docker, plugin registration, and auto-recovery mechanisms.
- **[LoRA Fine-tuning](#3.4)** — Adapting the 7B model to custom domains using JSON+audio training pairs and merging weights.
- **[Streaming ASR](#3.5)** — The `VibeVoice-ASR-Streaming-7B` variant for real-time transcription with chunked processing and prefix-cached sessions.

For information about the shared acoustic/semantic tokenizer architecture that underpins VibeVoice-ASR, see [Core Architecture](#2.2). For a side-by-side comparison with VibeVoice-TTS and VibeVoice-Realtime, see [Model Variants](#2.1).

---

## What VibeVoice-ASR Does

VibeVoice-ASR is a 7-billion-parameter speech-to-text model designed to handle **60-minute long-form audio in a single pass** [docs/vibevoice-asr.md:6-10](). It operates within a 64K token context window, ensuring consistent speaker tracking and semantic coherence without the need to slice audio into short chunks [docs/vibevoice-asr.md:18-19]().

The model generates a structured transcription combining three dimensions of information, collectively referred to as **Rich Transcription**:

| Dimension | Label | Description |
|-----------|-------|-------------|
| Speaker identity | **WHO** | Joint diarization — identifying which speaker is talking [docs/vibevoice-asr.md:24-25](). |
| Timing | **WHEN** | Precise timestamps for each speech segment [docs/vibevoice-asr.md:24-25](). |
| Content | **WHAT** | Multilingual ASR text, including native code-switching support [docs/vibevoice-asr.md:24-28](). |

The model also supports **User-Customized Context** (Customized Hotwords). Users can provide specific names, technical terms, or background information to guide the recognition process, improving accuracy on domain-specific content [docs/vibevoice-asr.md:21-22]().

Sources: [docs/vibevoice-asr.md:1-29]()

---

## Model at a Glance

| Property | Value |
|----------|-------|
| Parameter count | 7B [demo/vibevoice_asr_gradio_demo.py:113]() |
| Max audio input | 60 minutes [docs/vibevoice-asr.md:19]() |
| Context window | 64K tokens [docs/vibevoice-asr.md:19]() |
| LLM backbone | Qwen2.5 [demo/vibevoice_asr_inference_from_file.py:50]() |
| Tokenizer type | Acoustic + Semantic [vibevoice/modular/modeling_vibevoice.py:125-126]() |
| Languages | 50+ (Multilingual & Code-Switching) [docs/vibevoice-asr.md:27-28]() |
| Weights | `microsoft/VibeVoice-ASR` on Hugging Face [docs/vibevoice-asr.md:8]() |
| Live demo | `https://aka.ms/vibevoice-asr` [docs/vibevoice-asr.md:9]() |
| Technical report | arXiv 2601.18184 [docs/vibevoice-asr.md:10]() |

Sources: [docs/vibevoice-asr.md:6-29](), [demo/vibevoice_asr_gradio_demo.py:113](), [vibevoice/modular/modeling_vibevoice.py:120-130]()

---

## Codebase Layout

The following diagram maps the major code entities that implement, serve, and tune VibeVoice-ASR.

**VibeVoice-ASR System Map**

```mermaid
graph TD
    subgraph "Core_Model_Logic"
        MCfg["VibeVoiceASRConfig\n(vibevoice/modular/configuration_vibevoice_asr.py)"]
        MModel["VibeVoiceASRForConditionalGeneration\n(vibevoice/modular/modeling_vibevoice_asr.py)"]
    end

    subgraph "Audio_Processing"
        Proc["VibeVoiceASRProcessor\n(vibevoice/processor/vibevoice_asr_processor.py)"]
        FFmpeg["load_audio_use_ffmpeg\n(vibevoice/processor/audio_utils.py)"]
    end

    subgraph "Python_Inference_Paths"
        Batch["VibeVoiceASRBatchInference\n(demo/vibevoice_asr_inference_from_file.py)"]
        Single["VibeVoiceASRInference\n(demo/vibevoice_asr_gradio_demo.py)"]
    end

    subgraph "vLLM_Deployment_Stack"
        Plugin["VibeVoiceForCausalLM\n(vllm_plugin/model.py)"]
        Server["start_server.py\n(vllm_plugin/scripts/start_server.py)"]
    end

    subgraph "Streaming_Variant"
        StreamDemo["vibevoice_asr_streaming_fastapi_demo.py"]
        StreamServer["start_streaming_server.py"]
    end

    MCfg --> MModel
    MModel --> Proc
    Proc --> FFmpeg

    MModel --> Batch
    MModel --> Single
    
    MModel --> Plugin
    Plugin --> Server

    MModel --> StreamDemo
    MModel --> StreamServer
```

Sources: [demo/vibevoice_asr_gradio_demo.py:54-56](), [demo/vibevoice_asr_inference_from_file.py:21-23](), [vibevoice/modular/modeling_vibevoice.py:120-130]()

---

## Deployment and Inference Paths

VibeVoice-ASR supports distinct operational modes depending on the scale and environment of the task.

**Request Flow: Direct Python vs. vLLM Server**

```mermaid
flowchart LR
    Audio["Audio File\n(up to 60 min)"]
    Hotwords["context_info\n(Hotwords)"]

    subgraph "Direct_Inference"
        PA1["VibeVoiceASRBatchInference"]
        PA2["VibeVoiceASRProcessor"]
        PA3["VibeVoiceASRForConditionalGeneration"]
        PA1 --> PA2 --> PA3
    end

    subgraph "High_Throughput_vLLM"
        PB1["/v1/chat/completions\n(OpenAI API)"]
        PB2["VIBEVOICE_FFMPEG_MAX_CONCURRENCY"]
        PB3["VibeVoiceForCausalLM"]
        PB1 --> PB2 --> PB3
    end

    Audio --> PA1
    Audio --> PB1
    Hotwords --> PA1
    Hotwords --> PB1

    PA3 --> Output["WHO, WHEN, WHAT\nStructured Output"]
    PB3 --> Output
```

| Feature | Direct Python Path | vLLM Deployment Path |
|---|---|---|
| **Entry Point** | `demo/vibevoice_asr_inference_from_file.py` [demo/vibevoice_asr_inference_from_file.py:3]() | `vllm_plugin/scripts/start_server.py` |
| **Primary Class** | `VibeVoiceASRForConditionalGeneration` [demo/vibevoice_asr_gradio_demo.py:54]() | `VibeVoiceForCausalLM` |
| **Concurrency** | Manual `batch_size` | Continuous batching via vLLM engine |
| **Interface** | CLI or Gradio UI [docs/vibevoice-asr.md:78-88]() | OpenAI-compatible HTTP API |
| **Best For** | Research, prototyping, single-pass scripts | Production, high-throughput, API services |

Sources: [demo/vibevoice_asr_gradio_demo.py:59-128](), [demo/vibevoice_asr_inference_from_file.py:26-108](), [docs/vibevoice-asr.md:76-88]()

---

## Fine-tuning Support

VibeVoice-ASR supports LoRA (Low-Rank Adaptation) fine-tuning to adapt the base 7B model to specific domains or languages [docs/vibevoice-asr.md:91-92](). The workflow utilizes `lora_finetune.py` and requires training data in a JSON format that specifies `audio_path`, `audio_duration`, and segments containing `speaker`, `text`, `start`, and `end` times.

For detailed instructions on data preparation and weight merging via `PeftModel.merge_and_unload()`, see [LoRA Fine-tuning](#3.4).

Sources: [docs/vibevoice-asr.md:91-92]()

---

## Quick Reference: Entry Points

| Task | Command / File |
|------|---------------|
| **Gradio Web Demo** | `python demo/vibevoice_asr_gradio_demo.py --model_path microsoft/VibeVoice-ASR --share` [docs/vibevoice-asr.md:82]() |
| **File Inference** | `python demo/vibevoice_asr_inference_from_file.py --model_path microsoft/VibeVoice-ASR --audio_files <path>` [docs/vibevoice-asr.md:87]() |
| **vLLM Server** | `python vllm_plugin/scripts/start_server.py` (Inside Docker) |
| **Streaming Demo** | `python demo/vibevoice_asr_streaming_fastapi_demo.py` |

Sources: [docs/vibevoice-asr.md:78-92]()

---

# Page: Features and Capabilities

# Features and Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Figures/DER.jpg](Figures/DER.jpg)
- [Figures/cpWER.jpg](Figures/cpWER.jpg)
- [Figures/language_distribution_horizontal.png](Figures/language_distribution_horizontal.png)
- [Figures/tcpWER.jpg](Figures/tcpWER.jpg)
- [docs/vibevoice-asr.md](docs/vibevoice-asr.md)

</details>



This page documents the four primary capabilities of **VibeVoice-ASR-7B**: long-form audio processing, structured rich transcription, customized hotword injection, and multilingual support. It also presents evaluation metrics and benchmark results for each.

This page covers *what* the model can do. For how to run inference, see [Python Inference](#3.2). For vLLM-based production deployment, see [vLLM Deployment](#3.3). For fine-tuning on custom data, see [LoRA Fine-tuning](#3.4). For the underlying architecture (tokenizers, LLM backbone), see [Core Architecture](#2.2).

---

## Overview

VibeVoice-ASR is a 7-billion-parameter model that accepts raw audio and produces structured transcriptions. Unlike chunk-based ASR pipelines, it processes the entire recording in a single forward pass, preserving global speaker and semantic context throughout. [docs/vibevoice-asr.md:6-10]()

**Capability Summary**

| Capability | Detail |
|---|---|
| Max audio duration | 60 minutes |
| Context window | 64K tokens |
| Output structure | Speaker + Timestamp + Transcript (Who / When / What) |
| Hotword injection | User-supplied terms improve domain-specific accuracy |
| Language support | 50+ languages, no explicit language tag required |
| Code-switching | Handled natively within and across utterances |

Sources: [docs/vibevoice-asr.md:15-28]()

---

## Capability 1: 60-Minute Single-Pass Processing

Conventional ASR systems segment audio into short windows (typically 10–30 seconds) and stitch results together. This loses cross-segment speaker tracking and semantic coherence.

VibeVoice-ASR accepts up to **60 minutes of continuous audio** in one pass, enabled by a **64K token context window** in the underlying Qwen2 LLM backbone. Audio is encoded at a 7.5 Hz frame rate by the acoustic and semantic tokenizers, yielding approximately 27,000 tokens for a 60-minute recording — well within the 64K limit. [docs/vibevoice-asr.md:17-19]()

**How the context budget maps to audio duration**

```mermaid
graph LR
    A["Audio Input\n(up to 60 min)"] --> B["Acoustic Tokenizer\n7.5 Hz frame rate"]
    B --> C["~27,000 tokens\n(60 min @ 7.5 Hz)"]
    C --> D["Qwen2 LLM\n64K token context"]
    D --> E["Single-pass output\n(no chunking)"]
```

Sources: [docs/vibevoice-asr.md:17-19]()

---

## Capability 2: Rich Transcription (Who / When / What)

The model jointly performs three tasks in a single inference call:

- **Who** — Speaker diarization: which speaker produced each segment
- **When** — Timestamps: start and end time of each utterance
- **What** — Transcribed text content

This is referred to as **Rich Transcription** in the documentation. The output is a structured sequence combining all three dimensions rather than a flat transcript. [docs/vibevoice-asr.md:23-26]()

**Rich Transcription output structure**

```mermaid
graph TD
    input["Audio Input"] --> model["VibeVoiceASRForConditionalGeneration"]
    model --> who["WHO\nSpeaker identity / diarization"]
    model --> when["WHEN\nTimestamps (start, end)"]
    model --> what["WHAT\nTranscribed text"]
    who --> seg["Structured Segment Output"]
    when --> seg
    what --> seg
```

The structured output is produced by `VibeVoiceASRForConditionalGeneration`. The processor that prepares inputs — including audio normalization and tokenization — is `VibeVoiceASRProcessor`.

Sources: [docs/vibevoice-asr.md:23-26]()

---

## Capability 3: Customized Hotwords

Users can supply a list of domain-specific terms — proper nouns, technical vocabulary, product names — to guide the recognition process. These are injected as a `customized_context` field alongside the audio input, allowing the model to bias output toward known terminology. [docs/vibevoice-asr.md:20-22]()

This is particularly useful for:
- Meeting transcription with participant names
- Medical or legal domains with specialized vocabulary
- Product demos with brand-specific terminology

Both inference paths support hotword injection:
- **Direct Python path**: passed as an argument to `VibeVoiceASRBatchInference` or `VibeVoiceASRInference`.
- **vLLM path**: passed in the chat completion prompt payload.

The LoRA fine-tuning data format also includes a `customized_context` field in each training record, allowing domain vocabulary to be baked into fine-tuned checkpoints. [docs/vibevoice-asr.md:91-92]()

Sources: [docs/vibevoice-asr.md:20-22](), [docs/vibevoice-asr.md:91-92]()

---

## Capability 4: Multilingual and Code-Switching Support

VibeVoice-ASR handles over **50 languages** with no explicit language declaration required. The model infers the language from the audio content. It natively supports **code-switching** — utterances that mix two or more languages — both within a single sentence and across speakers. [docs/vibevoice-asr.md:26-28]()

**Inference path for multilingual input**

```mermaid
flowchart LR
    A["Multilingual Audio\n(no language tag)"] --> B["VibeVoiceTokenizerProcessor\naudio_utils / FFmpeg"]
    B --> C["Acoustic Tokenizer\n+ Semantic Tokenizer"]
    C --> D["Qwen2 LLM backbone\n(language-agnostic context)"]
    D --> E["Transcript\n(detected language)"]
```

Languages with evaluated performance on the MLC-Challenge benchmark include English, French, German, Italian, Japanese, Korean, Portuguese, Russian, Spanish, Thai, and Vietnamese. The model has also been tested on Chinese (Mandarin) via AISHELL-4 and AliMeeting datasets. [docs/vibevoice-asr.md:97-120]()

Sources: [docs/vibevoice-asr.md:26-28](), [docs/vibevoice-asr.md:97-120](), [docs/vibevoice-asr.md:124-127]()

---

## Evaluation Metrics

VibeVoice-ASR is evaluated on four metrics that together capture transcription quality, speaker attribution accuracy, and timing correctness. [docs/vibevoice-asr.md:45-50]()

| Metric | Full Name | What It Measures |
|---|---|---|
| `DER` | Diarization Error Rate | Speaker assignment accuracy (lower is better) |
| `cpWER` | Concatenated minimum-Permutation WER | Word error rate with optimal speaker permutation matching |
| `tcpWER` | Time-Constrained minimum-Permutation WER | cpWER with additional timestamp constraints |
| `WER` | Word Error Rate | Standard transcription accuracy metric |

**Metric relationships**

```mermaid
graph TD
    DER["DER\nDiarization Error Rate\n(speaker only)"]
    WER["WER\nWord Error Rate\n(text only)"]
    cpWER["cpWER\nConcatenated Permutation WER\n(text + speaker)"]
    tcpWER["tcpWER\nTime-Constrained Permutation WER\n(text + speaker + time)"]

    WER --> cpWER
    DER --> cpWER
    cpWER --> tcpWER
```

`tcpWER` is the most demanding metric as it requires correct speaker assignment, correct transcript, and correct timestamps simultaneously.

Sources: [docs/vibevoice-asr.md:45-50](), [docs/vibevoice-asr.md:98-120]()

---

## Benchmark Results

### MLC-Challenge (Multilingual)

Results across 11 languages on the MLC-Challenge benchmark: [docs/vibevoice-asr.md:97-111]()

| Language | DER | cpWER | tcpWER | WER |
|---|---|---|---|---|
| English | 4.28 | 11.48 | 13.02 | 7.99 |
| French | 3.80 | 18.80 | 19.64 | 15.21 |
| German | 1.04 | 17.10 | 17.26 | 16.30 |
| Italian | 2.08 | 15.76 | 15.91 | 13.91 |
| Japanese | 0.82 | 15.33 | 15.41 | 14.69 |
| Korean | 4.52 | 15.35 | 16.07 | 9.65 |
| Portuguese | 7.98 | 29.91 | 31.65 | 21.54 |
| Russian | 0.90 | 12.94 | 12.98 | 12.40 |
| Spanish | 2.67 | 10.51 | 11.71 | 8.04 |
| Thai | 4.09 | 14.91 | 15.57 | 13.61 |
| Vietnamese | 0.16 | 14.57 | 14.57 | 14.43 |
| **Average** | **3.42** | **14.81** | **15.66** | **12.07** |

### Meeting Benchmarks

Results on standard multi-speaker meeting corpora: [docs/vibevoice-asr.md:114-120]()

| Dataset | Language | DER | cpWER | tcpWER | WER |
|---|---|---|---|---|---|
| AISHELL-4 | Chinese | 6.77 | 24.99 | 25.35 | 21.40 |
| AMI-IHM | English | 11.92 | 20.41 | 20.82 | 18.81 |
| AMI-SDM | English | 13.43 | 28.82 | 29.80 | 24.65 |
| AliMeeting | Chinese | 10.92 | 29.33 | 29.51 | 27.40 |

**Benchmark dataset characteristics**

| Dataset | Domain | Mic type | Languages |
|---|---|---|---|
| MLC-Challenge | General / multi-domain | Mixed | 11 languages |
| AISHELL-4 | Meeting | Array | Chinese |
| AMI-IHM | Meeting | Head-mounted | English |
| AMI-SDM | Meeting | Single distant | English |
| AliMeeting | Meeting | Array | Chinese |

`IHM` (Individual Headset Microphone) results are consistently better than `SDM` (Single Distant Microphone) — expected due to the higher noise and reverberation in distant microphone conditions.

Sources: [docs/vibevoice-asr.md:96-120]()

---

## Capability Interaction Diagram

The diagram below maps the four user-facing capabilities to the code components that implement them.

```mermaid
graph TD
    subgraph "User-Facing Capabilities"
        C1["60-min Single Pass"]
        C2["Rich Transcription\n(Who/When/What)"]
        C3["Customized Hotwords"]
        C4["Multilingual\n50+ Languages"]
    end

    subgraph "vibevoice/processor/"
        PROC["VibeVoiceASRProcessor\n(resample, normalize, tokenize)"]
        NORM["AudioNormalizer\n(target_dB_FS)"]
        FFM["load_audio_use_ffmpeg\n(audio decode)"]
    end

    subgraph "vibevoice/modular/"
        MODEL["VibeVoiceASRForConditionalGeneration\n(7B params, 64K context)"]
        CFG["VibeVoiceASRConfig\n(max_new_tokens, attn_implementation)"]
    end

    C1 --> CFG
    C2 --> MODEL
    C3 --> PROC
    C4 --> MODEL

    FFM --> PROC
    NORM --> PROC
    PROC --> MODEL
    CFG --> MODEL
```

Sources: [docs/vibevoice-asr.md:1-134]()

---

# Page: Python Inference

# Python Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Figures/VibeVoice_ASR_archi.png](Figures/VibeVoice_ASR_archi.png)
- [demo/vibevoice_asr_gradio_demo.py](demo/vibevoice_asr_gradio_demo.py)
- [demo/vibevoice_asr_inference_from_file.py](demo/vibevoice_asr_inference_from_file.py)
- [docs/setup_gradio_demo.md](docs/setup_gradio_demo.md)
- [vibevoice/modular/modeling_vibevoice.py](vibevoice/modular/modeling_vibevoice.py)
- [vibevoice/modular/modeling_vibevoice_asr.py](vibevoice/modular/modeling_vibevoice_asr.py)
- [vibevoice/modular/modular_vibevoice_text_tokenizer.py](vibevoice/modular/modular_vibevoice_text_tokenizer.py)
- [vibevoice/processor/vibevoice_asr_processor.py](vibevoice/processor/vibevoice_asr_processor.py)

</details>



This page documents the direct Python inference path for VibeVoice-ASR. It covers the `VibeVoiceASRInference` and `VibeVoiceASRBatchInference` wrapper classes, the Gradio-based interactive demo, and the file-based batch processing script.

## Core Inference Classes

VibeVoice provides two primary wrapper classes for ASR inference located in the `demo/` directory. These classes manage the lifecycle of the `VibeVoiceASRProcessor` and the `VibeVoiceASRForConditionalGeneration` model.

### VibeVoiceASRInference
The `VibeVoiceASRInference` class is designed for single-sample inference and streaming-compatible generation. It is used primarily by the Gradio web demo.

*   **Initialization**: Loads the processor and model with specified `attn_implementation` (e.g., `flash_attention_2`, `sdpa`). [demo/vibevoice_asr_gradio_demo.py:62-106]()
*   **Transcribe**: The `transcribe()` method handles audio loading, processor encoding, and model generation. It supports `context_info` for hotwords and a `streamer` for real-time text output. [demo/vibevoice_asr_gradio_demo.py:115-179]()

### VibeVoiceASRBatchInference
The `VibeVoiceASRBatchInference` class is optimized for high-throughput batch processing, allowing multiple audio files to be processed in a single GPU forward pass.

*   **Batch Preparation**: Uses the processor to pad multiple audio inputs into a single tensor. [demo/vibevoice_asr_inference_from_file.py:129-135]()
*   **Structured Parsing**: After decoding, it uses `processor.post_process_transcription()` to convert raw model strings into structured segments with timestamps and speaker labels. [demo/vibevoice_asr_inference_from_file.py:182-186]()

Sources: [demo/vibevoice_asr_gradio_demo.py:59-114](), [demo/vibevoice_asr_inference_from_file.py:26-71]()

## Data Flow: Audio to Text

The following diagram maps the logical inference flow to the specific code entities involved in transforming raw audio into structured transcription.

### ASR Inference Data Flow
```mermaid
flowchart TD
    subgraph "Input Space"
        audio["Raw Audio (File/Array)"]
        hotwords["context_info (Hotwords)"]
    end

    subgraph "Processing Space (vibevoice.processor)"
        proc["VibeVoiceASRProcessor"]
        audio_utils["load_audio_use_ffmpeg"]
    end

    subgraph "Model Space (vibevoice.modular)"
        model["VibeVoiceASRForConditionalGeneration"]
        qwen["Qwen2.5-7B (language_model)"]
        connect_a["acoustic_connector"]
        connect_s["semantic_connector"]
    end

    audio --> audio_utils
    audio_utils --> proc
    hotwords --> proc
    
    proc -->|input_ids / speech_tensors| model
    model --> connect_a
    model --> connect_s
    connect_a --> qwen
    connect_s --> qwen
    qwen -->|logits| model
    
    model -->|generated_ids| proc
    proc -->|post_process_transcription| final["Structured Segments (JSON)"]
```
Sources: [demo/vibevoice_asr_gradio_demo.py:148-160](), [vibevoice/modular/modeling_vibevoice_asr.py:154-175](), [demo/vibevoice_asr_inference_from_file.py:129-186]()

## Key Arguments and Configuration

When initializing or running inference, several key parameters control performance and quality:

| Argument | Description | Impact |
| :--- | :--- | :--- |
| `model_path` | Local path or HF hub ID. | Loads weights and config via `from_pretrained`. [demo/vibevoice_asr_gradio_demo.py:81-104]() |
| `batch_size` | Number of samples in one pass. | Higher values increase throughput but require more VRAM. [demo/vibevoice_asr_inference_from_file.py:125-126]() |
| `attn_implementation` | `flash_attention_2`, `sdpa`, or `eager`. | `flash_attention_2` is recommended for 64K context support. [demo/vibevoice_asr_inference_from_file.py:54-61]() |
| `max_new_tokens` | Maximum length of generated text. | Prevents infinite loops; default is 512. [demo/vibevoice_asr_inference_from_file.py:74]() |
| `context_info` | String containing hotwords/names. | Biases the model toward specific vocabulary during processing. [demo/vibevoice_asr_gradio_demo.py:142-155]() |

Sources: [demo/vibevoice_asr_inference_from_file.py:29-44](), [demo/vibevoice_asr_gradio_demo.py:62-71](), [demo/vibevoice_asr_gradio_demo.py:129-147]()

## Model Forward Pass Implementation

The `VibeVoiceASRForConditionalGeneration` model coordinates the multi-modal input through its `forward` and `generate` methods.

1.  **Acoustic/Semantic Encoding**: The model initializes `acoustic_tokenizer` and `semantic_tokenizer` from their respective configs to handle speech encoding. [vibevoice/modular/modeling_vibevoice_asr.py:81-82]()
2.  **Projection**: These features are projected into the LLM's embedding space via `acoustic_connector` and `semantic_connector` (instances of `SpeechConnector`). [vibevoice/modular/modeling_vibevoice_asr.py:84-85]()
3.  **LLM Backbone**: The underlying `language_model` (typically Qwen2) processes the interleaved embeddings. [vibevoice/modular/modeling_vibevoice_asr.py:78-79]()
4.  **Language Modeling Head**: The generation head produces text tokens based on the hidden states of the language model. [vibevoice/modular/modeling_vibevoice_asr.py:165-175]()

### Model Architecture Components
```mermaid
graph LR
    subgraph "VibeVoiceASRModel"
        AT["acoustic_tokenizer"]
        ST["semantic_tokenizer"]
        AC["acoustic_connector (SpeechConnector)"]
        SC["semantic_connector (SpeechConnector)"]
        LM["language_model (Qwen2)"]
    end
    
    subgraph "VibeVoiceASRForConditionalGeneration"
        HEAD["lm_head (Linear)"]
    end

    AT --> AC
    ST --> SC
    AC --> LM
    SC --> LM
    LM --> HEAD
```
Sources: [vibevoice/modular/modeling_vibevoice_asr.py:64-86](), [vibevoice/modular/modeling_vibevoice_asr.py:154-175](), [vibevoice/modular/modeling_vibevoice.py:59-70]()

## Interactive and File-based Demos

### Gradio Demo
The script `demo/vibevoice_asr_gradio_demo.py` launches a web interface. It uses `TextIteratorStreamer` to provide real-time feedback as the model transcribes audio files. It also applies `liger-kernel` optimizations if available to speed up Qwen2 components like RoPE and RMSNorm. [demo/vibevoice_asr_gradio_demo.py:33-42]()

### File-based Inference
The script `demo/vibevoice_asr_inference_from_file.py` is used for batch processing. It allows users to process multiple audio files or arrays in a single batch, comparing batch results against single-sample processing to ensure consistency. [demo/vibevoice_asr_inference_from_file.py:1-7](), [demo/vibevoice_asr_inference_from_file.py:100-121]()

Sources: [demo/vibevoice_asr_gradio_demo.py:1-57](), [demo/vibevoice_asr_inference_from_file.py:1-23]()

---

# Page: vLLM Deployment

# vLLM Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/asr_demo/demo2-song.mp4](demo/asr_demo/demo2-song.mp4)
- [demo/asr_demo/demo3-hotwords.wav](demo/asr_demo/demo3-hotwords.wav)
- [docs/vibevoice-vllm-asr.md](docs/vibevoice-vllm-asr.md)
- [vllm_plugin/__init__.py](vllm_plugin/__init__.py)
- [vllm_plugin/model.py](vllm_plugin/model.py)
- [vllm_plugin/scripts/gradio_asr_demo_api_video.py](vllm_plugin/scripts/gradio_asr_demo_api_video.py)
- [vllm_plugin/scripts/start_server.py](vllm_plugin/scripts/start_server.py)
- [vllm_plugin/tests/test_api.py](vllm_plugin/tests/test_api.py)
- [vllm_plugin/tests/test_api_auto_recover.py](vllm_plugin/tests/test_api_auto_recover.py)
- [vllm_plugin/tools/generate_tokenizer_files.py](vllm_plugin/tools/generate_tokenizer_files.py)

</details>



This page covers the high-throughput production serving path for VibeVoice-ASR using the vLLM inference engine. It documents the plugin architecture, Docker setup, multi-GPU deployment strategies, model internals, API contract, and the test client scripts including auto-recovery logic.

For the direct Python inference path (no vLLM required), see [Python Inference (3.2)](). For ASR capabilities and output format details, see [Features and Capabilities (3.1)]().

---

## Overview

The vLLM serving path lives in `vllm_plugin/`. It integrates VibeVoice-ASR with vLLM's continuous-batching scheduler through vLLM's **general plugin entry point**, requiring no modification to vLLM source code [vllm_plugin/__init__.py:1-9](). The plugin exposes a standard OpenAI-compatible `/v1/chat/completions` endpoint that accepts base64-encoded audio in the request body [vllm_plugin/model.py:2-5]().

**Deployment component map:**

```mermaid
graph TD
    pyproject["pyproject.toml\n(vllm.general_plugins entry point)"]
    init["vllm_plugin/__init__.py\nregister_vibevoice()"]
    model["vllm_plugin/model.py\nVibeVoiceForCausalLM"]
    start["vllm_plugin/scripts/start_server.py"]
    test1["vllm_plugin/tests/test_api.py"]
    test2["vllm_plugin/tests/test_api_auto_recover.py"]

    subgraph vLLM["vLLM Runtime"]
        registry["ModelRegistry"]
        mm_registry["MULTIMODAL_REGISTRY"]
        scheduler["Continuous Batching Scheduler"]
    end

    pyproject -->|"calls on startup"| init
    init -->|"register_model()"| registry
    init -->|"AutoConfig.register()"| registry
    model -->|"MULTIMODAL_REGISTRY.register_processor"| mm_registry
    start -->|"os.execvp(vllm serve)"| scheduler
    test1 -->|"POST /v1/chat/completions"| scheduler
    test2 -->|"POST /v1/chat/completions"| scheduler
```

Sources: [vllm_plugin/__init__.py:1-63](), [vllm_plugin/model.py:898-903](), [vllm_plugin/scripts/start_server.py:1-18]()

---

## Plugin Registration

When vLLM starts, it discovers and calls all functions listed under the `vllm.general_plugins` entry point. For VibeVoice, this calls `register_vibevoice()` in `vllm_plugin/__init__.py` [vllm_plugin/__init__.py:20-29]().

`register_vibevoice()` performs the following registrations:

| Registration | Registry | Object |
|---|---|---|
| Configuration class | `AutoConfig` | `VibeVoiceConfig` [vllm_plugin/__init__.py:31-31]() |
| Tokenizer (fast) | `AutoTokenizer` | `VibeVoiceASRTextTokenizerFast` [vllm_plugin/__init__.py:41-45]() |
| Processor | `AutoProcessor` | `Qwen2AudioProcessor` [vllm_plugin/__init__.py:51-51]() |
| Model class | vLLM `ModelRegistry` | `VibeVoiceForCausalLM` [vllm_plugin/__init__.py:57-58]() |

The model is registered under architecture names including `"VibeVoice"`, `"VibeVoiceForASRTraining"`, and `"VibeVoiceForASRStreamingTraining"` [vllm_plugin/__init__.py:57-62]().

---

## Docker and Server Deployment

The recommended deployment uses the official vLLM Docker image. The entrypoint script `vllm_plugin/scripts/start_server.py` automates system dependency installation (FFmpeg), VibeVoice package installation, model downloading, and tokenizer generation [vllm_plugin/scripts/start_server.py:2-10]().

### Startup sequence:

```mermaid
flowchart LR
    A["install_system_deps()\n(apt-get ffmpeg)"]
    B["install_vibevoice()\n(pip install -e /app[vllm])"]
    C["download_model()\n(huggingface_hub)"]
    D["generate_tokenizer()\n(tools.generate_tokenizer_files)"]
    E["start_vllm_server()\n(os.execvp vllm serve)"]

    A --> B --> C --> D --> E
```
Sources: [vllm_plugin/scripts/start_server.py:40-110]()

### Multi-GPU Parallelism

The launcher supports two scaling modes via `--tp` and `--dp` flags [docs/vibevoice-vllm-asr.md:39-47]():

*   **Tensor Parallel (`--tp N`)**: Splits one model across N GPUs (useful for memory-constrained environments) [docs/vibevoice-vllm-asr.md:82-97]().
*   **Data Parallel (`--dp N`)**: Runs N independent replicas. When `dp > 1`, the script automatically configures an **nginx reverse proxy** on the frontend port to load-balance across the replicas using `least_conn` [vllm_plugin/scripts/start_server.py:149-201]().

**Deployment Example (4 GPUs, Hybrid DPxTP):**
```bash
python3 start_server.py --dp 2 --tp 2
```
Sources: [vllm_plugin/scripts/start_server.py:202-207](), [docs/vibevoice-vllm-asr.md:99-112]()

---

## Model Architecture (`vllm_plugin/model.py`)

The following diagram maps the plugin classes to their roles in the multimodal request lifecycle.

**Class hierarchy and data flow:**

```mermaid
flowchart TD
    subgraph vllm_plugin_model["vllm_plugin/model.py"]
        VFCL["VibeVoiceForCausalLM\n(SupportsMultiModal, SupportsPP)"]
        VAE["VibeVoiceAudioEncoder\n(nn.Module)"]
        SC["SpeechConnector\n(fc1 → RMSNorm → fc2)"]
        PMIO["_PatchedAudioMediaIO\n(FFmpeg-based decoding)"]

        subgraph processing["Multimodal Processing"]
            VMMP["VibeVoiceMultiModalProcessor\n(BaseMultiModalProcessor)"]
            VPI["VibeVoiceProcessingInfo\n(BaseProcessingInfo)"]
            VDIB["VibeVoiceDummyInputsBuilder\n(BaseDummyInputsBuilder)"]
        end

        subgraph tokenizers["Audio Tokenizers (from vibevoice.modular)"]
            AT["VibeVoiceAcousticTokenizerModel"]
            ST["VibeVoiceSemanticTokenizerModel"]
        end

        subgraph llm["LLM Backbone"]
            QWEN["Qwen2 LM\n(init_vllm_registered_model)"]
        end
    end

    PMIO -->|"load_bytes / load_file"| VAE
    VAE --> AT
    VAE --> ST
    AT -->|"acoustic_embeds"| SC
    ST -->|"semantic_embeds"| SC
    SC -->|"combined_embeds"| QWEN

    VMMP --> VPI
    VMMP --> VDIB
    VFCL --> VAE
    VFCL --> QWEN
    VFCL -->|"MULTIMODAL_REGISTRY.register_processor"| VMMP
```
Sources: [vllm_plugin/model.py:57-68](), [vllm_plugin/model.py:135-150](), [vllm_plugin/model.py:168-197](), [vllm_plugin/model.py:451-465](), [vllm_plugin/model.py:676-685](), [vllm_plugin/model.py:898-903]()

### FFmpeg Audio I/O Patching
The plugin replaces vLLM's default `AudioMediaIO` with `_PatchedAudioMediaIO` [vllm_plugin/model.py:57-68](). This ensures all audio (bytes, base64, or file) is decoded using FFmpeg via `load_audio_bytes_use_ffmpeg` or `load_audio_use_ffmpeg`, resampled to **24 kHz**, and normalized using `AudioNormalizer` [vllm_plugin/model.py:26-46]().

### `VibeVoiceAudioEncoder`
This module encapsulates the Acoustic and Semantic VAE tokenizers [vllm_plugin/model.py:168-182]().
*   **Streaming support**: The encoder includes logic for streaming long audio (>60s) [vllm_plugin/model.py:176-177]().
*   **SpeechConnector**: Projects speech features to language model hidden dimensions using a sequence of `Linear` layers and `LlamaRMSNorm` [vllm_plugin/model.py:135-150]().

### `VibeVoiceMultiModalProcessor`
This class handles prompt expansion [vllm_plugin/model.py:451-465](). It calculates the required number of audio placeholder tokens based on the audio duration and `speech_tok_compress_ratio` [vllm_plugin/model.py:536-545](). It expands the `<|AUDIO|>` placeholder in the text into a sequence bounded by `<|object_ref_start|>` and `<|object_ref_end|>` [vllm_plugin/model.py:554-565]().

---

## API and Client Usage

The server exposes an OpenAI-compatible `/v1/chat/completions` endpoint [docs/vibevoice-vllm-asr.md:10-10]().

### Request Format
Audio is provided as a base64 data URL within the `messages` array [vllm_plugin/tests/test_api.py:158-172]().
**Hotwords** are supported by embedding the string `"with extra info: {hotwords}"` directly into the text prompt [vllm_plugin/tests/test_api.py:144-149]().

### Auto-Recovery Client (`test_api_auto_recover.py`)
This script includes a `RepetitionDetector` to handle long-form ASR where the model might enter a repetition loop [vllm_plugin/tests/test_api_auto_recover.py:5-9]().

**Recovery Logic:**
1.  **Detection**: Monitors streaming output for repeated substrings or word phrases [vllm_plugin/tests/test_api_auto_recover.py:143-198]().
2.  **Truncation**: If a loop is detected, it finds the last safe JSON segment boundary (`},`) [vllm_plugin/tests/test_api_auto_recover.py:102-111]().
3.  **Retry**: Re-submits the request with an increased `temperature` (incrementing from 0.0 to 0.4) and `top_p=0.95` to break the loop [vllm_plugin/tests/test_api_auto_recover.py:14-17]().

Sources: [vllm_plugin/tests/test_api_auto_recover.py:126-201](), [vllm_plugin/tests/test_api.py:138-179]()

---

## Configuration and Tuning

| Environment Variable | Default | Description |
|---|---|---|
| `VIBEVOICE_FFMPEG_MAX_CONCURRENCY` | `64` | Max concurrent FFmpeg processes for audio decoding [docs/vibevoice-vllm-asr.md:157-157](). |
| `PYTORCH_ALLOC_CONF` | `expandable_segments:True` | Optimizes memory allocation for long audio processing [docs/vibevoice-vllm-asr.md:158-158](). |

### vLLM Tuning Parameters
*   `--max-model-len`: Set to `65536` to support ~60 minutes of audio [vllm_plugin/scripts/start_server.py:91-91]().
*   `--gpu-memory-utilization`: Adjust based on dedicated vs. shared GPU usage (default `0.8`) [vllm_plugin/scripts/start_server.py:92-92]().
*   `--max-num-seqs`: Increase to improve throughput via batching [docs/vibevoice-vllm-asr.md:165-165]().

Sources: [vllm_plugin/scripts/start_server.py:87-109](), [docs/vibevoice-vllm-asr.md:153-167]()

---

# Page: LoRA Fine-tuning

# LoRA Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finetuning-asr/README.md](finetuning-asr/README.md)
- [finetuning-asr/inference_lora.py](finetuning-asr/inference_lora.py)
- [finetuning-asr/lora_finetune.py](finetuning-asr/lora_finetune.py)
- [finetuning-asr/toy_dataset/0.json](finetuning-asr/toy_dataset/0.json)
- [finetuning-asr/toy_dataset/0.mp3](finetuning-asr/toy_dataset/0.mp3)
- [finetuning-asr/toy_dataset/1.json](finetuning-asr/toy_dataset/1.json)
- [finetuning-asr/toy_dataset/1.mp3](finetuning-asr/toy_dataset/1.mp3)

</details>



This page covers the LoRA fine-tuning workflow for **VibeVoice-ASR-7B**, including the required data format, script arguments, training commands, inference with a fine-tuned adapter, and weight merging. The fine-tuning code lives entirely in the `finetuning-asr/` directory.

For general information about the ASR model's inference behavior, see [Python Inference (3.2)](). For vLLM-based production deployment, see [vLLM Deployment (3.3)]().

---

## Overview

LoRA (Low-Rank Adaptation) allows fine-tuning a small number of additional parameters injected into the frozen base model. The primary use cases are:

- Adapting transcription quality to a specific domain (e.g., legal, medical, podcast)
- Improving recognition of rare words and proper nouns via `customized_context`
- Training on a specific speaker population or accent

The workflow uses [🤗 PEFT](https://github.com/huggingface/peft) and HuggingFace `Trainer`, and supports single-GPU and multi-GPU runs via `torchrun`.

Sources: [finetuning-asr/README.md:1-20](), [finetuning-asr/lora_finetune.py:1-42]()

---

## Requirements

```bash
# Install vibevoice first
pip install -e .

pip install peft
```

The full NVIDIA PyTorch container environment used for ASR inference is also appropriate here. See [Installation and Setup (5.1)]() for details.

Sources: [finetuning-asr/README.md:5-12]()

---

## Training Data Format

Training data is organized as matched pairs of audio files and JSON labels placed in the same directory.

```
toy_dataset/
├── 0.mp3
├── 0.json
├── 1.mp3
├── 1.json
└── ...
```

### JSON Label Schema

Each JSON label file must conform to this structure:

| Field | Type | Required | Description |
|---|---|---|---|
| `audio_path` | string | ✅ | Filename of the audio file (relative to same directory) [finetuning-asr/lora_finetune.py:161]() |
| `audio_duration` | float | ✅ | Duration in seconds [finetuning-asr/lora_finetune.py:162]() |
| `segments` | array | ✅ | List of transcript segments [finetuning-asr/lora_finetune.py:163]() |
| `segments[].speaker` | int | ✅ | Speaker index (0-based) [finetuning-asr/lora_finetune.py:165]() |
| `segments[].text` | string | ✅ | Transcribed text for segment [finetuning-asr/lora_finetune.py:166]() |
| `segments[].start` | float | ✅ | Segment start time in seconds [finetuning-asr/lora_finetune.py:167]() |
| `segments[].end` | float | ✅ | Segment end time in seconds [finetuning-asr/lora_finetune.py:168]() |
| `customized_context` | array of strings | ❌ | Domain-specific terms or context sentences [finetuning-asr/lora_finetune.py:172]() |

The `customized_context` field maps directly to the hotwords/context feature. Each entry can be a term (e.g., `"Tea Brew"`) or a full sentence providing context.

**Example** ([finetuning-asr/toy_dataset/0.json:1-10]()):

```json
{
  "audio_duration": 351.73,
  "audio_path": "0.mp3",
  "segments": [
    {
      "speaker": 0,
      "text": "Hey everyone, welcome back to Tea Brew...",
      "start": 0.0,
      "end": 38.68
    }
  ],
  "customized_context": ["Tea Brew", "Aiden Host", "The property is near Meter Street."]
}
```

> **Note:** The included `toy_dataset/` uses **synthetic audio generated by VibeVoice TTS** for demonstration only [finetuning-asr/README.md:16-22](). Production use requires real recordings with accurate transcriptions.

Sources: [finetuning-asr/README.md:23-60](), [finetuning-asr/toy_dataset/0.json:1-73](), [finetuning-asr/toy_dataset/1.json:1-79]()

---

## Code Architecture

### Training Data Pipeline

**Diagram: Data loading and batching components**

```mermaid
flowchart LR
    dir["data_dir/\n*.json + *.mp3"]

    subgraph dataset["VibeVoiceASRDataset"]
        load["_load_samples()\n(glob *.json, validate audio_path)"]
        getitem["__getitem__()\n(load audio, build prompt,\ncall processor)"]
    end

    subgraph collator["VibeVoiceASRDataCollator"]
        batch["__call__(features)\n(right-pad input_ids,\nattention_mask, labels,\nacoustic_input_mask,\nspeech_tensors, speech_masks)"]
    end

    proc["VibeVoiceASRProcessor"]
    trainer["HuggingFace Trainer"]
    model["VibeVoiceASRForConditionalGeneration\n+ LoRA adapter"]

    dir --> load
    load --> getitem
    proc --> getitem
    getitem --> batch
    batch --> trainer
    trainer --> model
```

Sources: [finetuning-asr/lora_finetune.py:88-148](), [finetuning-asr/lora_finetune.py:151-203]()

### LoRA Configuration and Model Wrapping

**Diagram: Argument dataclasses to PEFT model construction**

```mermaid
flowchart TD
    LA["LoraArguments\n(lora_r, lora_alpha, lora_dropout)"]
    MA["ModelArguments\n(model_path)"]
    DA["DataArguments\n(data_dir, max_audio_length,\nuse_customized_context)"]

    LC["LoraConfig\n(r=lora_r, lora_alpha=lora_alpha,\ndropout=lora_dropout,\ntask_type=TaskType.CAUSAL_LM)"]
    base["VibeVoiceASRForConditionalGeneration\n.from_pretrained(model_path)"]
    peft["get_peft_model(base, LC)\n→ PeftModel (frozen base + trainable LoRA weights)"]
    ta["TrainingArguments\n(HuggingFace standard)"]
    tr["Trainer\n(model=peft, args=ta,\ntrain_dataset, data_collator)"]

    LA --> LC
    MA --> base
    LC --> peft
    base --> peft
    DA --> tr
    ta --> tr
    peft --> tr
```

Sources: [finetuning-asr/lora_finetune.py:44-85](), [finetuning-asr/lora_finetune.py:25-33]()

---

## Script Arguments

Arguments are parsed by `HfArgumentParser` across three dataclasses in `lora_finetune.py`.

### `LoraArguments` — LoRA hyperparameters

[finetuning-asr/lora_finetune.py:71-85]()

| Argument | Default | Description |
|---|---|---|
| `--lora_r` | `16` | LoRA rank. Lower = fewer extra parameters; higher = more expressive adapter. |
| `--lora_alpha` | `32` | Scaling factor. Typically set to `2 × lora_r`. |
| `--lora_dropout` | `0.05` | Dropout applied within LoRA layers. |

### `DataArguments` — Dataset options

[finetuning-asr/lora_finetune.py:54-68]()

| Argument | Default | Description |
|---|---|---|
| `--data_dir` | `./toy_dataset` | Directory containing `*.json` label files and matching audio files. |
| `--max_audio_length` | `None` | Skip files longer than this many seconds. Useful for memory-constrained training. |
| `--use_customized_context` | `True` | If `True`, includes `customized_context` from each JSON as part of the model prompt. |

### `ModelArguments` — Model source

[finetuning-asr/lora_finetune.py:45-51]()

| Argument | Default | Description |
|---|---|---|
| `--model_path` | `microsoft/VibeVoice-ASR` | HuggingFace model ID or local path to the base model. |

### `TrainingArguments` — Standard HuggingFace training flags

The script accepts all standard HuggingFace `TrainingArguments`. Key ones highlighted in `README.md`:

| Argument | Recommended | Description |
|---|---|---|
| `--num_train_epochs` | 3 | Training epochs. |
| `--per_device_train_batch_size` | 1 | Batch size per GPU. Audio inputs are large; keep this at 1 unless memory allows more. |
| `--gradient_accumulation_steps` | 4 | Effective batch size multiplier. |
| `--learning_rate` | `1e-4` | LoRA learning rates of `1e-4` to `2e-4` are typical. |
| `--gradient_checkpointing` | *(flag)* | Reduces memory usage at the cost of recomputation. |
| `--bf16` | *(flag)* | Train in bfloat16. Requires Ampere or newer GPU. |

Sources: [finetuning-asr/README.md:118-128](), [finetuning-asr/lora_finetune.py:44-85]()

---

## Running Fine-tuning

### Minimal single-GPU run

```bash
torchrun --nproc_per_node=1 lora_finetune.py \
    --model_path microsoft/VibeVoice-ASR \
    --data_dir ./toy_dataset \
    --output_dir ./output \
    --num_train_epochs 3 \
    --per_device_train_batch_size 1 \
    --learning_rate 1e-4 \
    --bf16 \
    --report_to none
```

### Full multi-GPU example (4 GPUs)

```bash
CUDA_VISIBLE_DEVICES=0,1,2,3 torchrun --nproc_per_node=4 lora_finetune.py \
    --model_path microsoft/VibeVoice-ASR \
    --data_dir ./toy_dataset \
    --output_dir ./output \
    --lora_r 16 \
    --lora_alpha 32 \
    --lora_dropout 0.05 \
    --num_train_epochs 3 \
    --per_device_train_batch_size 1 \
    --gradient_accumulation_steps 4 \
    --learning_rate 1e-4 \
    --warmup_ratio 0.1 \
    --weight_decay 0.01 \
    --max_grad_norm 1.0 \
    --logging_steps 10 \
    --save_steps 100 \
    --gradient_checkpointing \
    --bf16 \
    --report_to none
```

Checkpoint adapter weights are saved to `--output_dir` at the interval set by `--save_steps`.

Sources: [finetuning-asr/README.md:63-114]()

---

## Inference with a Fine-tuned Adapter

The `inference_lora.py` script loads the base model together with a saved adapter and runs single-file ASR:

```bash
python inference_lora.py \
    --base_model microsoft/VibeVoice-ASR \
    --lora_path ./output \
    --audio_file ./toy_dataset/0.mp3 \
    --context_info "Tea Brew, Aiden Host"
```

The script implements `load_lora_model` [finetuning-asr/inference_lora.py:23-71]() which:
1. Loads the `VibeVoiceASRProcessor` [finetuning-asr/inference_lora.py:44]().
2. Loads the base `VibeVoiceASRForConditionalGeneration` [finetuning-asr/inference_lora.py:50]().
3. Wraps it with the LoRA adapter using `PeftModel.from_pretrained(model, lora_path)` [finetuning-asr/inference_lora.py:63]().

Sources: [finetuning-asr/README.md:130-138](), [finetuning-asr/inference_lora.py:1-231]()

---

## Merging LoRA Weights (Optional)

For production inference, the adapter weights can be merged permanently into the base model to eliminate the PEFT overhead. This produces a standard `VibeVoiceASRForConditionalGeneration` checkpoint.

```python
from peft import PeftModel
from vibevoice.modular.modeling_vibevoice_asr import VibeVoiceASRForConditionalGeneration

# Load base model + LoRA
model = VibeVoiceASRForConditionalGeneration.from_pretrained("microsoft/VibeVoice-ASR")
model = PeftModel.from_pretrained(model, "./output")

# Merge and save
model = model.merge_and_unload()
model.save_pretrained("./merged_model")
```

After calling `merge_and_unload()`, the resulting model is a standard PyTorch model without the LoRA adapter structure [finetuning-asr/README.md:152]().

**Diagram: Adapter lifecycle**

```mermaid
flowchart LR
    base["VibeVoiceASRForConditionalGeneration\n(frozen, from HuggingFace)"]
    peft["PeftModel\n(base + trainable LoRA layers)"]
    ckpt["./output/\n(adapter weights only, ~MB scale)"]
    merged["./merged_model/\n(full merged model, ~GB scale)"]

    base -->|"get_peft_model()"| peft
    peft -->|"Trainer.train()\n+ save_pretrained()"| ckpt
    base -->|"PeftModel.from_pretrained()"| peft
    ckpt -->|"loaded by"| peft
    peft -->|"merge_and_unload()\n+ save_pretrained()"| merged
```

Sources: [finetuning-asr/README.md:140-154]()

---

## Data Collation Details

`VibeVoiceASRDataCollator` handles variable-length batching. Unlike inference (which uses left-padding), training uses **right-padding** [finetuning-asr/lora_finetune.py:124]().

The collated batch contains:

| Key | Shape | Description |
|---|---|---|
| `input_ids` | `[B, max_seq_len]` | Right-padded token IDs [finetuning-asr/lora_finetune.py:131](). |
| `attention_mask` | `[B, max_seq_len]` | `1` for real tokens, `0` for padding [finetuning-asr/lora_finetune.py:132](). |
| `labels` | `[B, max_seq_len]` | Right-padded labels; padding positions set to `-100` [finetuning-asr/lora_finetune.py:133](). |
| `acoustic_input_mask` | `[B, max_seq_len]` | Boolean mask marking positions that carry acoustic tokens [finetuning-asr/lora_finetune.py:134](). |
| `speech_tensors` | `[B, max_speech_len]` | Padded raw audio waveform [finetuning-asr/lora_finetune.py:138](). |
| `speech_masks` | `[B, max_vae_len]` | Boolean mask over the acoustic token sequence [finetuning-asr/lora_finetune.py:139](). |

Sources: [finetuning-asr/lora_finetune.py:88-148]()

---

# Page: Streaming ASR

# Streaming ASR

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/vibevoice_asr_streaming_fastapi_demo.py](demo/vibevoice_asr_streaming_fastapi_demo.py)
- [demo/vibevoice_asr_streaming_inference_from_file.py](demo/vibevoice_asr_streaming_inference_from_file.py)
- [docs/vibevoice-asr-streaming.md](docs/vibevoice-asr-streaming.md)
- [docs/vibevoice-vllm-asr-streaming.md](docs/vibevoice-vllm-asr-streaming.md)
- [vllm_plugin/asr_streaming.py](vllm_plugin/asr_streaming.py)
- [vllm_plugin/asr_streaming_server.py](vllm_plugin/asr_streaming_server.py)
- [vllm_plugin/scripts/fastapi_asr_streaming_demo_api.py](vllm_plugin/scripts/fastapi_asr_streaming_demo_api.py)
- [vllm_plugin/scripts/start_streaming_server.py](vllm_plugin/scripts/start_streaming_server.py)
- [vllm_plugin/tests/test_api_streaming.py](vllm_plugin/tests/test_api_streaming.py)

</details>



VibeVoice-ASR-Streaming-7B is a specialized variant of the VibeVoice architecture designed for true streaming transcription. Unlike standard ASR models that require the entire audio file to be present before processing, the streaming variant emits text incrementally as audio chunks arrive. This is achieved through a specific training format where the model transcribes an interleaved sequence of audio windows and text tokens, terminating each text segment with a unique `<|text_chunk_end|>` token [vllm_plugin/asr_streaming.py:3-11]().

## Core Concepts and Data Flow

### Chunk Geometry
The streaming model operates on a fixed temporal geometry defined in the checkpoint's `preprocessor_config.json`. This geometry ensures the model performs inference using the exact windowing parameters it was trained on [vllm_plugin/asr_streaming.py:43-51]().

| Parameter | Code Entity | Description |
| :--- | :--- | :--- |
| **Chunk Frames** | `chunk_frames` | The number of new audio frames processed in each step [vllm_plugin/asr_streaming.py:56](). |
| **Lookahead Frames** | `lookahead_frames` | Future audio frames provided for context that are repeated in the next window [vllm_plugin/asr_streaming.py:57](). |
| **Window Frames** | `window_frames` | The total size of one audio segment (`chunk + lookahead`) [vllm_plugin/asr_streaming.py:60-61](). |
| **Advance** | `chunk_seconds` | The temporal distance the model moves forward per step [vllm_plugin/asr_streaming.py:72-79](). |

### Sequence Format
The model processes a single growing interleaved sequence:
`Prompt + [<sp_start> AudioWindow <sp_end> Text <|text_chunk_end|>] * N` [vllm_plugin/asr_streaming.py:5]().

The `<|text_chunk_end|>` token (ID `151665`) is critical; it signals the end of a transcription segment for a specific audio window, allowing the engine to stop generating and wait for the next audio chunk [vllm_plugin/asr_streaming.py:26-31]().

### Data Flow: Browser to Model
The following diagram illustrates the flow of audio data from a client to the vLLM-backed inference engine.

**Streaming ASR Communication Architecture**
```mermaid
graph TD
    subgraph "Client Space"
        A["Browser Microphone / File"] -- "PCM Float32" --> B["WebSocket Client"]
    end

    subgraph "Relay Space (fastapi_asr_streaming_demo_api.py)"
        B -- "WS /ws/asr" --> C["_pump_up"]
        D["_pump_down"] -- "Text Chunks" --> B
    end

    subgraph "Server Space (asr_streaming_server.py)"
        C -- "WS /v1/stream" --> E["VibeVoiceAsyncEngine"]
        E -- "KV Cache + New Audio" --> F["vLLM Engine"]
        F -- "text_chunk_end" --> D
    end

    subgraph "Model Space"
        F -- "streaming_generate_step" --> G["VibeVoiceASRForConditionalGeneration"]
    end
```
**Sources:** [vllm_plugin/scripts/fastapi_asr_streaming_demo_api.py:117-159](), [vllm_plugin/asr_streaming_server.py:93-120](), [vllm_plugin/asr_streaming.py:5-11]()

## Deployment and Inference

### vLLM Streaming Server
The high-performance deployment path uses `start_streaming_server.py`, which launches a specialized FastAPI server (`vllm_plugin.asr_streaming_server`) capable of managing persistent sessions [vllm_plugin/scripts/start_streaming_server.py:13-17]().

Key features of the vLLM deployment:
* **Prefix-Cached Sessions**: Reuses the KV cache of previous chunks to keep compute costs flat as the session length grows [docs/vibevoice-vllm-asr-streaming.md:12]().
* **WebSocket Endpoint**: `/v1/stream` handles live audio input [vllm_plugin/asr_streaming_server.py:22]().
* **REST Endpoints**: Includes `/v1/transcribe` for whole files and `/v1/config` to retrieve the model's `ChunkGeometry` [vllm_plugin/asr_streaming_server.py:18-21]().
* **Hotwords Support**: Uses the `context_info` parameter to bias recognition towards specific terms by embedding them in the prompt [vllm_plugin/asr_streaming.py:114-118]().

### Python-Based Inference
For local testing or file-based processing without a full server, two scripts are provided:

1.  **File Inference**: `vibevoice_asr_streaming_inference_from_file.py` transcribes audio files chunk-by-chunk using the `model.streaming_generate` generator [demo/vibevoice_asr_streaming_inference_from_file.py:137-146]().
2.  **FastAPI Demo**: `vibevoice_asr_streaming_fastapi_demo.py` loads the model in-process and serves a local web UI for microphone testing [demo/vibevoice_asr_streaming_fastapi_demo.py:3-5]().

**Entity Mapping: Streaming Logic to Code**
```mermaid
graph LR
    subgraph "Sequence Management"
        A["ChunkGeometry"] --- B["vllm_plugin/asr_streaming.py"]
        C["split_windows"] --- B
    end

    subgraph "Inference Engine"
        D["VibeVoiceAsyncEngine"] --- E["vllm_plugin/asr_streaming_server.py"]
        F["streaming_generate_step"] --- G["vibevoice/modular/modeling_vibevoice_asr.py"]
    end

    subgraph "Deployment"
        H["start_streaming_server.py"] --- I["vllm_plugin/scripts/"]
        J["fastapi_asr_streaming_demo_api.py"] --- I
    end
```
**Sources:** [vllm_plugin/asr_streaming.py:43-121](), [vllm_plugin/asr_streaming_server.py:93-145](), [demo/vibevoice_asr_streaming_fastapi_demo.py:83-90]()

## Configuration and Tuning

### Server Startup Parameters
When launching the server via `start_streaming_server.py`, several critical parameters control memory and performance:

| Argument | Description | Default |
| :--- | :--- | :--- |
| `--max-model-len` | Maximum context length (audio windows + text) | 16384 [vllm_plugin/scripts/start_streaming_server.py:90]() |
| `--max-audio-windows` | Caps the number of chunks in a single session | 512 [vllm_plugin/scripts/start_streaming_server.py:91]() |
| `--mm-processor-cache-gb` | GPU memory reserved for the multi-modal processor cache | 16.0 [vllm_plugin/scripts/start_streaming_server.py:92]() |
| `--tp` | Tensor parallel size for multi-GPU distribution | 1 [vllm_plugin/scripts/start_streaming_server.py:168]() |

### Hotwords (Customized Context)
Hotwords are supported by both the file-based inference and the streaming server. They are passed via the `context_info` argument and appended to the system prompt as `"... and extra info: {context_info}"` [vllm_plugin/asr_streaming.py:116-118](). This biases the LLM backbone toward recognizing specific proper nouns or technical terms [docs/vibevoice-vllm-asr-streaming.md:110]().

**Sources:**
* `docs/vibevoice-asr-streaming.md`
* `docs/vibevoice-vllm-asr-streaming.md`
* `vllm_plugin/asr_streaming.py`
* `vllm_plugin/asr_streaming_server.py`
* `vllm_plugin/scripts/start_streaming_server.py`
* `vllm_plugin/scripts/fastapi_asr_streaming_demo_api.py`
* `demo/vibevoice_asr_streaming_inference_from_file.py`
* `demo/vibevoice_asr_streaming_fastapi_demo.py`

---

# Page: VibeVoice-Realtime TTS

# VibeVoice-Realtime TTS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/realtime_model_inference_from_file.py](demo/realtime_model_inference_from_file.py)
- [demo/web/app.py](demo/web/app.py)
- [docs/vibevoice-realtime-0.5b.md](docs/vibevoice-realtime-0.5b.md)

</details>



## Purpose and Scope

VibeVoice-Realtime-0.5B is a lightweight, high-performance text-to-speech model designed specifically for streaming applications. Unlike the larger 1.5B and 7B variants, this model is optimized for **low-latency interaction**, achieving approximately **200ms first-audible latency** [docs/vibevoice-realtime-0.5b.md:8-9](). It supports streaming text input, allowing it to begin synthesis as an LLM generates tokens, making it ideal for real-time voice assistants and live narration [docs/vibevoice-realtime-0.5b.md:8-9]().

The model utilizes a 0.5B parameter backbone based on Qwen2.5, balancing computational efficiency with high-fidelity speech synthesis [docs/vibevoice-realtime-0.5b.md:29-29](), [docs/vibevoice-realtime-0.5b.md:130-130]().

Sources: [docs/vibevoice-realtime-0.5b.md:8-33](), [docs/vibevoice-realtime-0.5b.md:130-130]()

---

## Architectural Overview

VibeVoice-Realtime employs an **interleaved, windowed generation design**. It incrementally encodes incoming text chunks while simultaneously performing diffusion-based acoustic latent generation from the prior context [docs/vibevoice-realtime-0.5b.md:17-17](). To minimize overhead, this variant removes the semantic tokenizer used in larger VibeVoice models, relying solely on an efficient acoustic tokenizer operating at a low frame rate of **7.5 Hz** [docs/vibevoice-realtime-0.5b.md:17-18]().

### System Component Map

```mermaid
graph TD
    subgraph "Input Layer"
        TextStream["Streaming Text Input"]
        VoicePreset[".pt Voice Preset"]
    end

    subgraph "Core Model (VibeVoice-Realtime-0.5B)"
        LLM["Qwen2.5-0.5B Backbone"]
        DiffHead["Diffusion Head"]
        AcousticTok["Acoustic Tokenizer (7.5Hz)"]
    end

    subgraph "Output Layer"
        PCM["PCM16 Audio Chunks"]
        AudioOut["AudioContext Playback"]
    end

    TextStream --> LLM
    VoicePreset --> LLM
    LLM --> DiffHead
    DiffHead --> AcousticTok
    AcousticTok --> PCM
    PCM --> AudioOut
```

Sources: [docs/vibevoice-realtime-0.5b.md:17-18](), [demo/web/app.py:116-121]()

---

## Sub-Pages and Detailed Documentation

### [Features and Capabilities](#4.1)
This section details the technical specifications of the 0.5B model. Key features include an **8K context window** capable of generating approximately 10 minutes of continuous audio and support for **DPM-Solver++** diffusion sampling [docs/vibevoice-realtime-0.5b.md:33-33](), [demo/web/app.py:116-120](). It also covers the model's multilingual capabilities in 9 languages (DE, FR, IT, JP, KR, NL, PL, PT, ES) [docs/vibevoice-realtime-0.5b.md:15-15]().

For details, see [Features and Capabilities](#4.1).

### [Streaming Web Demo](#4.2)
The codebase includes a production-ready FastAPI implementation for streaming TTS. This system uses the `StreamingTTSService` class [demo/web/app.py:43-49]() to manage the model lifecycle and provides a WebSocket endpoint for real-time communication. The service handles audio chunking via `AudioStreamer` [demo/web/app.py:27-27]() and performs efficient PCM16 conversion for browser playback.

For details, see [Streaming Web Demo](#4.2).

### [Voice Presets](#4.3)
VibeVoice-Realtime uses a specialized voice preset system to mitigate deepfake risks. Instead of raw audio prompts, it uses **embedded voice formats** stored as `.pt` files [docs/vibevoice-realtime-0.5b.md:37-37](). The `VoiceMapper` class [demo/realtime_model_inference_from_file.py:21-25]() and `StreamingTTSService` [demo/web/app.py:128-135]() scan the `voices/streaming_model/` directory to load and cache these presets.

For details, see [Voice Presets](#4.3).

---

## Deployment and Hardware Requirements

The model is designed to be deployment-friendly. In internal testing, **NVIDIA T4** GPUs and **Apple Mac M4 Pro** chips achieved real-time performance [docs/vibevoice-realtime-0.5b.md:108-108](). The model supports multiple attention implementations including `flash_attention_2` for CUDA and `sdpa` for MPS/CPU environments [demo/web/app.py:79-87]().

### Code Entity to System Bridge

```mermaid
graph LR
    subgraph "Inference Entities"
        CLI["realtime_model_inference_from_file.py"]
        Srv["StreamingTTSService"]
    end

    subgraph "Logic Entities"
        Proc["VibeVoiceStreamingProcessor"]
        Model["VibeVoiceStreamingForConditionalGenerationInference"]
        Mapper["VoiceMapper"]
    end

    subgraph "Storage Entities"
        VoiceDir["voices/streaming_model/"]
        ModelHub["microsoft/VibeVoice-Realtime-0.5B"]
    end

    CLI --> Proc
    CLI --> Mapper
    Srv --> Model
    Proc --> Model
    Mapper --> VoiceDir
    Model --> ModelHub
```

Sources: [docs/vibevoice-realtime-0.5b.md:108-120](), [demo/web/app.py:21-27](), [demo/realtime_model_inference_from_file.py:11-25]()

---

# Page: Features and Capabilities

# Features and Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/vibevoice-realtime-0.5b.md](docs/vibevoice-realtime-0.5b.md)
- [vibevoice/schedule/dpm_solver.py](vibevoice/schedule/dpm_solver.py)
- [vibevoice/schedule/timestep_sampler.py](vibevoice/schedule/timestep_sampler.py)

</details>



This page documents the technical capabilities of the VibeVoice model family, with a specific focus on the **VibeVoice-Realtime-0.5B** variant. It details the architectural innovations that enable low-latency streaming speech synthesis, long-form generation, and multilingual support.

For ASR-specific capabilities, see the ASR section of this wiki. For the underlying shared architecture, see [Core Architecture](#2.2).

---

## VibeVoice-Realtime-0.5B Overview

VibeVoice-Realtime-0.5B is a lightweight (0.5B parameter) text-to-speech model designed for **streaming text input** and **real-time audible output**. It targets applications where a Large Language Model (LLM) needs to begin speaking immediately as tokens are generated, rather than waiting for a full sentence or paragraph completion. [docs/vibevoice-realtime-0.5b.md:8-13]()

### Key Performance Metrics

| Metric | Value |
|---|---|
| First Audible Latency | ~200ms (hardware dependent) |
| Context Window | 8K tokens (~10 minutes of audio) |
| Parameter Scale | 0.5B (Qwen2.5 backbone) |
| Frame Rate | 7.5 Hz (Acoustic-only) |

Sources: [docs/vibevoice-realtime-0.5b.md:8-33]()

---

## Interleaved Windowed Generation

Unlike standard TTS models that process text in discrete blocks, VibeVoice-Realtime uses an **interleaved windowed design**. This allows the model to incrementally encode incoming text chunks while simultaneously performing diffusion-based acoustic latent generation from the preceding context. [docs/vibevoice-realtime-0.5b.md:17-18]()

### Design Philosophy
- **Acoustic-Only Tokenizer**: To achieve ultra-low latency, the realtime variant removes the semantic tokenizer used in larger VibeVoice models. It relies solely on a continuous acoustic tokenizer operating at 7.5 Hz. [docs/vibevoice-realtime-0.5b.md:17-18]()
- **Continuous Diffusion**: The model employs a diffusion head that generates acoustic latents step-by-step.
- **Streaming Buffer**: Managed by `AudioStreamer` to handle the flow of generated audio chunks to the client.

**Realtime Generation Data Flow**
```mermaid
graph TD
    Text["Streaming Text Input\n(Tokens from LLM)"] --> Encoder["Qwen2.5-0.5B\nText Encoder"]
    Encoder --> Window["Interleaved Window\nBuffer"]
    Window --> Diffusion["Diffusion Head\n(DDPM / DPM-Solver++)"]
    Diffusion --> Tokenizer["Acoustic Tokenizer\n(Decoder Only)"]
    Tokenizer --> Streamer["AudioStreamer\n(PCM16 Buffer)"]
    Streamer --> Output["~200ms Latency Output"]
```

Sources: [docs/vibevoice-realtime-0.5b.md:17-18](), [docs/vibevoice-realtime-0.5b.md:30-33]()

---

## Diffusion Scheduling

The model supports multiple diffusion scheduling algorithms to balance speed and quality. These are implemented in the `vibevoice/schedule/` directory.

- **DDPM (Denoising Diffusion Probabilistic Models)**: Standard sampling path.
- **DPM-Solver++**: A fast, high-order solver for diffusion ODEs that can significantly reduce the number of steps required for high-quality synthesis. [vibevoice/schedule/dpm_solver.py:122-125]()
- **Timestep Samplers**: Includes `UniformSampler` and `LogitNormalSampler` for controlling the noise schedule during inference and training. [vibevoice/schedule/timestep_sampler.py:5-18]()

### Beta Scheduling
The `betas_for_alpha_bar` function provides multiple noise schedule types, including `cosine`, `exp`, `cauchy`, and `laplace`, allowing fine-grained control over how noise is removed during the generation process. [vibevoice/schedule/dpm_solver.py:28-83]()

Sources: [vibevoice/schedule/dpm_solver.py:122-157](), [vibevoice/schedule/timestep_sampler.py:5-18]()

---

## Multilingual Support

While primarily optimized for English, VibeVoice-Realtime-0.5B exhibits zero-shot multilingual capabilities across several languages. Microsoft provides experimental voice presets for the following:

- **European**: German (DE), French (FR), Italian (IT), Dutch (NL), Polish (PL), Portuguese (PT), Spanish (ES).
- **Asian**: Japanese (JP), Korean (KR).

These capabilities are inherent to the Qwen2.5 backbone and the acoustic tokenizer's ability to represent diverse phonetic structures. [docs/vibevoice-realtime-0.5b.md:15-16]()

Sources: [docs/vibevoice-realtime-0.5b.md:15-16](), [docs/vibevoice-realtime-0.5b.md:123-127]()

---

## Technical Comparison: Realtime vs. ASR

The following diagram bridges the "Natural Language Space" of features to the "Code Entity Space" of the VibeVoice repository.

```mermaid
graph TD
    subgraph "Capabilities"
        RT["Real-time TTS\n(~200ms)"]
        ASR_L["Long-form ASR\n(60 min)"]
        MULTI["Multilingual\nSupport"]
    end

    subgraph "Code Entities (vibevoice/)"
        DPM["DPMSolverMultistepScheduler\n(schedule/dpm_solver.py)"]
        STREAM["AudioStreamer\n(streaming_inference.py)"]
        V_ASR["VibeVoiceASRForConditionalGeneration\n(modular/model_asr.py)"]
        V_RT["VibeVoiceStreamingForConditionalGenerationInference\n(modular/model_streaming.py)"]
    end

    RT --> DPM
    RT --> STREAM
    RT --> V_RT
    ASR_L --> V_ASR
    MULTI --> V_ASR
    MULTI --> V_RT
```

Sources: [docs/vibevoice-realtime-0.5b.md:1-35](), [vibevoice/schedule/dpm_solver.py:122-140]()

---

## Benchmark Performance

VibeVoice-Realtime-0.5B achieves competitive zero-shot TTS performance on standard benchmarks, despite its small parameter count. [docs/vibevoice-realtime-0.5b.md:56-79]()

### Zero-shot TTS (LibriSpeech test-clean)
| Model | WER (%) ↓ | Speaker Similarity ↑ |
|---|---|---|
| VALL-E 2 | 2.40 | 0.643 |
| **VibeVoice-Realtime-0.5B** | **2.00** | **0.695** |

### Zero-shot TTS (SEED test-en)
| Model | WER (%) ↓ | Speaker Similarity ↑ |
|---|---|---|
| CosyVoice2 | 2.57 | 0.652 |
| **VibeVoice-Realtime-0.5B** | **2.05** | **0.633** |

Sources: [docs/vibevoice-realtime-0.5b.md:60-79]()

---

# Page: Streaming Web Demo

# Streaming Web Demo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demo/realtime_model_inference_from_file.py](demo/realtime_model_inference_from_file.py)
- [demo/vibevoice_realtime_demo.py](demo/vibevoice_realtime_demo.py)
- [demo/web/app.py](demo/web/app.py)
- [demo/web/index.html](demo/web/index.html)

</details>



This page documents the browser-based streaming TTS demo: the FastAPI server ([demo/web/app.py]()) and the browser client ([demo/web/index.html]()). It covers the `StreamingTTSService` class, the `/stream` WebSocket endpoint, the `/config` HTTP endpoint, concurrency control, and the client-side audio pipeline.

For the voice preset files that the service loads, see [Voice Presets (4.3)](). For the underlying model that performs generation, see [Features and Capabilities (4.1)](). For how to launch the demo server and the Colab quickstart, see [Quick Start with Colab (5.2)]().

---

## System Overview

The demo is a two-process system: a FastAPI server running on the host machine and a browser client communicating over WebSocket. Text entered in the browser is sent as a query parameter on connection; the server generates audio in a background thread and streams PCM16 chunks back over the socket in real time.

**Diagram: Component Overview**

```mermaid
graph TD
    Browser["\"Browser (index.html)\""]
    FastAPI["\"FastAPI app (app.py)\""]
    Lock["\"asyncio.Lock\\n(one stream at a time)\""]
    Service["\"StreamingTTSService\""]
    Model["\"VibeVoiceStreamingForConditionalGenerationInference\""]
    Processor["\"VibeVoiceStreamingProcessor\""]
    Streamer["\"AudioStreamer\""]
    VoiceFiles["\"voices/streaming_model/*.pt\""]

    Browser -- "WS /stream?text=...&voice=...&cfg=...&steps=..." --> FastAPI
    Browser -- "GET /config" --> FastAPI
    FastAPI --> Lock
    Lock --> Service
    Service --> Processor
    Service --> Model
    Service --> VoiceFiles
    Model --> Streamer
    Streamer -- "float32 chunks" --> Service
    Service -- "PCM16 bytes via WS" --> Browser
```

Sources: [demo/web/app.py:16-27](), [demo/web/app.py:43-69](), [demo/web/app.py:335-356]()

---

## Server Entry Point and Startup

The FastAPI application is defined at module level as `app` in [demo/web/app.py:335-356](). On startup, the `_startup` coroutine reads two environment variables:

| Variable | Default | Description |
|---|---|---|
| `MODEL_PATH` | *(required)* | HuggingFace repo ID or local path to the model |
| `MODEL_DEVICE` | `"cuda"` | Compute device: `"cuda"`, `"mps"`, `"mpx"`, or `"cpu"` |

The startup handler constructs a `StreamingTTSService`, calls `service.load()`, stores the service on `app.state.tts_service`, and initializes a single `asyncio.Lock` at `app.state.websocket_lock` [demo/web/app.py:338-356]().

The demo server is launched via `demo/vibevoice_realtime_demo.py`, which passes `--model_path` and starts the FastAPI application using Uvicorn [demo/vibevoice_realtime_demo.py:1-17]().

Sources: [demo/web/app.py:335-356](), [demo/vibevoice_realtime_demo.py:1-17]()

---

## StreamingTTSService

`StreamingTTSService` [demo/web/app.py:43-332]() owns the model, processor, and voice cache for the lifetime of the server process. It exposes three primary methods: `load`, `stream`, and `chunk_to_pcm16`.

### Initialization

The constructor [demo/web/app.py:44-69]() accepts `model_path`, `device`, and `inference_steps`. Device normalization happens here:

- `"mpx"` is treated as `"mps"` [demo/web/app.py:61-63]().
- `"mps"` falls back to `"cpu"` if `torch.backends.mps.is_available()` returns `False` [demo/web/app.py:64-66]().

### `load()`

`load()` [demo/web/app.py:70-127]() performs all blocking initialization and must be called once before the server begins serving requests.

**Steps performed:**

1. Instantiates `VibeVoiceStreamingProcessor` via `from_pretrained` [demo/web/app.py:72]().
2. Selects `torch_dtype` and `attn_implementation` based on device [demo/web/app.py:76-87]():

| Device | dtype | attn_implementation |
|---|---|---|
| `cuda` | `bfloat16` | `flash_attention_2` (falls back to `sdpa`) |
| `mps` | `float32` | `sdpa` |
| `cpu` | `float32` | `sdpa` |

3. Loads `VibeVoiceStreamingForConditionalGenerationInference` via `from_pretrained` [demo/web/app.py:91-112]().
4. Reconfigures the noise scheduler to `sde-dpmsolver++` with `beta_schedule="squaredcos_cap_v2"` [demo/web/app.py:116-120]().
5. Calls `set_ddpm_inference_steps(num_steps=self.inference_steps)` [demo/web/app.py:121]().
6. Calls `_load_voice_presets()` and caches the default voice [demo/web/app.py:123-126]().

Sources: [demo/web/app.py:70-127]()

### Voice Preset Loading and Caching

`_load_voice_presets()` [demo/web/app.py:128-141]() scans `demo/voices/streaming_model/` recursively for `.pt` files. Each file's stem (e.g., `en-Carter_man`) becomes the preset key.

`_ensure_voice_cached(key)` [demo/web/app.py:155-171]() loads a preset using `torch.load(..., weights_only=True)` into `self._voice_cache` on first access [demo/web/app.py:163-169]().

The default voice key falls back in order: `VOICE_PRESET` environment variable → `"en-Carter_man"` → alphabetically first available preset [demo/web/app.py:143-153]().

Sources: [demo/web/app.py:128-171]()

### `stream()`

`stream()` [demo/web/app.py:234-327]() is a generator that yields `np.ndarray` float32 audio chunks.

**Steps:**

1. Calls `_get_voice_resources(voice_key)` to resolve the voice preset [demo/web/app.py:246]().
2. Calls `_prepare_inputs(text, prefilled_outputs)` which uses `VibeVoiceStreamingProcessor` and moves tensors to the target device [demo/web/app.py:179-197]().
3. Creates an `AudioStreamer(batch_size=1)` [demo/web/app.py:255]().
4. Spawns a daemon thread running `_run_generation()`, which calls `self.model.generate(...)` with the `audio_streamer` argument [demo/web/app.py:199-233]().
5. Iterates `audio_streamer.get_stream(0)`, converting chunks to float32 numpy arrays and peak-normalizing if amplitude exceeds 1.0 [demo/web/app.py:265-300]().
6. On exit (normal or exception), sets `stop_signal`, calls `audio_streamer.end()`, and joins the thread [demo/web/app.py:311-327]().

Key parameters forwarded to `model.generate`:

| Parameter | Source |
|---|---|
| `cfg_scale` | WebSocket query param `cfg` |
| `inference_steps` | WebSocket query param `steps` |
| `voice_key` | WebSocket query param `voice` |
| `do_sample`, `temperature`, `top_p` | Hardcoded defaults in `stream()` signature [demo/web/app.py:234-241]() |
| `refresh_negative` | Hardcoded `True` [demo/web/app.py:214]() |

Sources: [demo/web/app.py:179-233](), [demo/web/app.py:234-327]()

### `chunk_to_pcm16()`

`chunk_to_pcm16(chunk)` [demo/web/app.py:329-332]() converts a float32 numpy array to raw PCM16 bytes:

1. Clips to `[-1.0, 1.0]`.
2. Multiplies by `32767.0` and casts to `np.int16`.
3. Returns `.tobytes()`.

This is the wire format sent over the WebSocket to the browser.

Sources: [demo/web/app.py:329-332]()

---

## HTTP and WebSocket Endpoints

**Diagram: Endpoint Map**

```mermaid
graph LR
    subgraph "FastAPI app (app.py)"
        E1["\"GET /\\n→ FileResponse(index.html)\""]
        E2["\"GET /config\\n→ {voices, default_voice}\""]
        E3["\"WS /stream\\n?text=&voice=&cfg=&steps=\\n→ binary PCM16 + JSON log frames\""]
    end

    Browser["\"Browser (index.html)\""]
    Browser -- "fetch('/config')" --> E2
    Browser -- "new WebSocket('/stream?...')" --> E3
    Browser -- "page load" --> E1
```

### `GET /config`

[demo/web/app.py:507-514]()

Returns a JSON object containing available `voices` and the `default_voice`. The browser client calls this on page load to populate the speaker dropdown.

### `GET /`

[demo/web/app.py:502-504]()

Serves `demo/web/index.html` as a `FileResponse`.

### `WS /stream`

[demo/web/app.py:363-499]()

Query parameters include `text`, `voice`, `cfg`, and `steps`. Message types sent to the client:

| Direction | Format | Content |
|---|---|---|
| Server → Client | `bytes` | Raw PCM16 audio chunk |
| Server → Client | `text` (JSON) | Log frame: `{type: "log", event: "...", data: {...}, timestamp: "..."}` |

Log event names include `backend_request_received`, `backend_first_chunk_sent`, `model_progress`, `generation_error`, `backend_error`, `client_disconnected`, and `backend_stream_complete`.

Sources: [demo/web/app.py:363-514]()

---

## Concurrency Control

A single `asyncio.Lock` at `app.state.websocket_lock` serializes all `/stream` WebSocket sessions. Only one generation can run at a time [demo/web/app.py:349]().

**Behavior when locked:**

1. The handler checks `lock.locked()` before attempting acquisition [demo/web/app.py:388-401]().
2. If locked, a `backend_busy` log frame is sent to the client and the connection is closed with WebSocket close code `1013` (Try Again Later).
3. If unlocked, `lock.acquire()` is called. The lock is released in the `finally` block regardless of how the handler exits [demo/web/app.py:497-499]().

Sources: [demo/web/app.py:349](), [demo/web/app.py:385-499]()

---

## Request Lifecycle

**Diagram: WebSocket Stream Sequence**

```mermaid
sequenceDiagram
    participant C as "Browser (index.html)"
    participant W as "WS /stream handler"
    participant L as "asyncio.Lock"
    participant S as "StreamingTTSService.stream()"
    participant T as "background Thread (_run_generation)"
    participant A as "AudioStreamer"

    C->>W: "WS connect /stream?text=...&voice=...&cfg=...&steps=..."
    W->>L: "lock.locked() check"
    alt "locked"
        W->>C: "JSON {type:log, event:backend_busy}"
        W->>C: "close(1013)"
    else "available"
        W->>L: "lock.acquire()"
        W->>S: "stream(text, cfg_scale, inference_steps, voice_key)"
        S->>T: "Thread.start() → model.generate(audio_streamer=AudioStreamer)"
        loop "for each audio chunk"
            T->>A: "AudioStreamer.put(chunk)"
            A->>S: "yield float32 np.ndarray"
            S->>W: "yield float32 chunk"
            W->>W: "chunk_to_pcm16(chunk)"
            W->>C: "ws.send_bytes(pcm16_bytes)"
        end
        W->>C: "JSON {event:backend_stream_complete}"
        W->>L: "lock.release()"
    end
```

Sources: [demo/web/app.py:363-499](), [vibevoice/modular/streamer.py:13-87]()

---

## Browser Client

The browser client is a single-file application in `demo/web/index.html`. All audio handling is in an IIFE. There is no external JavaScript dependency.

### Audio Pipeline

The audio pipeline uses the Web Audio API with a `SAMPLE_RATE` of `24000` and a `ScriptProcessorNode` frame size of `2048`.

- Incoming PCM16 bytes are converted to `Float32Array` by dividing each `Int16` sample by `32768`.
- Samples are appended to a `Float32Array` ring buffer.
- `onaudioprocess` drains samples from the buffer.
- The pre-buffer logic holds output silent until the buffer reaches a minimum threshold.

### `start()` Function

1. Reads `text`, `cfg`, `steps`, and `voice` from form controls.
2. Initializes the `AudioContext` and `ScriptProcessorNode`.
3. Constructs the WebSocket URL and opens a connection with `binaryType = 'arraybuffer'`.
4. Handles binary frames (audio) and string frames (logs) via `onmessage`.

### `stop()` Function

Closes the socket and tears down the `AudioContext`, finalizes the recording, and updates the UI state.

### Save to WAV

All received raw PCM16 `ArrayBuffer` chunks are accumulated. On completion, the client assembles a standard 44-byte WAV header followed by the concatenated PCM16 data to create a downloadable blob.

Sources: [demo/web/index.html:386-1015]()

---

## Data Flow Summary

**Diagram: PCM16 Audio Data Path**

```mermaid
flowchart LR
    ModelGenerate["\"model.generate()\\n(background thread)\""]
    AudioStreamer["\"AudioStreamer.get_stream(0)\\nyields float32 chunks\""]
    StreamMethod["\"StreamingTTSService.stream()\\npeak-normalizes → yields np.ndarray\""]
    ChunkToPCM["\"chunk_to_pcm16()\\nclip → *32767 → int16 → bytes\""]
    WSendBytes["\"ws.send_bytes(pcm16_bytes)\""]
    BrowserOnMessage["\"socket.onmessage\\nArrayBuffer received\""]
    Int16ToFloat["\"Int16 / 32768 → Float32Array\""]
    AppendAudio["\"appendAudio()\\nappended to Float32Array buffer\""]
    ScriptProcessor["\"ScriptProcessorNode.onaudioprocess\\npullAudio(2048) → output channel\""]

    ModelGenerate --> AudioStreamer
    AudioStreamer --> StreamMethod
    StreamMethod --> ChunkToPCM
    ChunkToPCM --> WSendBytes
    WSendBytes --> BrowserOnMessage
    BrowserOnMessage --> Int16ToFloat
    Int16ToFloat --> AppendAudio
    AppendAudio --> ScriptProcessor
```

Sources: [demo/web/app.py:199-332](), [demo/web/index.html:849-960](), [vibevoice/modular/streamer.py:13-104]()

---

# Page: Voice Presets

# Voice Presets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [demo/download_experimental_voices.sh](demo/download_experimental_voices.sh)
- [demo/realtime_model_inference_from_file.py](demo/realtime_model_inference_from_file.py)
- [demo/text_examples/1p_vibevoice.txt](demo/text_examples/1p_vibevoice.txt)
- [demo/voices/streaming_model/de-Spk0_man.pt](demo/voices/streaming_model/de-Spk0_man.pt)
- [demo/voices/streaming_model/en-Carter_man.pt](demo/voices/streaming_model/en-Carter_man.pt)
- [demo/voices/streaming_model/en-Davis_man.pt](demo/voices/streaming_model/en-Davis_man.pt)
- [demo/voices/streaming_model/en-Emma_woman.pt](demo/voices/streaming_model/en-Emma_woman.pt)
- [demo/voices/streaming_model/en-Frank_man.pt](demo/voices/streaming_model/en-Frank_man.pt)
- [demo/web/app.py](demo/web/app.py)

</details>



This page covers the voice preset system for **VibeVoice-Realtime-0.5B**: what preset files are, where they live, how `StreamingTTSService` and `VoiceMapper` load and cache them, and how to acquire additional multilingual presets. For information about the streaming web service that consumes these presets at request time, see [4.2](). For the model's broader features and language support, see [4.1]().

---

## What a Voice Preset Is

Each voice preset is a serialized PyTorch tensor bundle (`.pt` file) containing pre-computed **prefilled prompt outputs**. This represents the model's KV-cache state (specifically `past_key_values` for the LLM and TTS components) after processing a fixed speaker reference segment [demo/voices/streaming_model/de-Spk0_man.pt:1-12](). At inference time, the model resumes generation from this cached state rather than re-encoding a raw audio prompt, which eliminates the speaker-encoding latency from the hot path [demo/web/app.py:161-169]().

Presets are identified by their **filename stem** (the filename without the `.pt` extension), e.g. `en-Carter_man` [demo/web/app.py:135](). This string becomes the voice key used throughout the system.

Sources: [demo/web/app.py:161-169](), [demo/voices/streaming_model/de-Spk0_man.pt:1-16]()

---

## Directory Layout

```
demo/
└── voices/
    └── streaming_model/
        ├── en-Carter_man.pt          ← built-in English preset (default)
        ├── ...                       ← other built-in English presets
        └── experimental_voices/      ← populated by download_experimental_voices.sh
            ├── de-*.pt
            ├── fr-*.pt
            ├── jp-*.pt
            └── ...
```

The system uses two primary mechanisms for discovering these files:
1.  **`StreamingTTSService._load_voice_presets()`**: Performs a recursive glob (`voices_dir.rglob("*.pt")`) over the `streaming_model/` subtree [demo/web/app.py:134]().
2.  **`VoiceMapper.setup_voice_presets()`**: Used in file-based inference, it uses `glob.glob` with `recursive=True` to find all `.pt` files [demo/realtime_model_inference_from_file.py:43-47]().

Sources: [demo/web/app.py:128-141](), [demo/realtime_model_inference_from_file.py:30-62](), [demo/download_experimental_voices.sh:10]()

---

## Built-in English Presets

The repository includes 11 built-in English style voices located in `demo/voices/streaming_model/`. These provide a variety of male and female personas for immediate use.

| Preset Filename | Persona | Gender |
|---|---|---|
| `en-Carter_man.pt` | Carter | Male (Default) |
| `en-Emma_woman.pt` | Emma | Female |
| `en-Davis_man.pt` | Davis | Male |
| `en-Frank_man.pt` | Frank | Male |

The default preset used by the `StreamingTTSService` is `en-Carter_man` [demo/web/app.py:147](). The full list of available presets is served dynamically to the frontend via the `/config` HTTP endpoint [demo/web/app.py:507-514]().

Sources: [demo/web/app.py:143-153](), [demo/voices/streaming_model/en-Carter_man.pt:1](), [demo/voices/streaming_model/en-Emma_woman.pt:1](), [demo/voices/streaming_model/en-Davis_man.pt:1](), [demo/voices/streaming_model/en-Frank_man.pt:1]()

---

## Experimental Multilingual Presets

Support for additional languages (DE, FR, IT, JP, KR, NL, PL, PT, ES) is provided through an external download script `demo/download_experimental_voices.sh`. These voices are not bundled with the main repository and are ignored by git via `.gitignore` [demo/download_experimental_voices.sh:1-46](), [.gitignore:178]().

**Supported Languages in Download Script:**

| Language | Code | Archive Name |
|---|---|---|
| German | DE | `experimental_voices_de.tar.gz` |
| French | FR | `experimental_voices_fr.tar.gz` |
| Japanese | JP | `experimental_voices_jp.tar.gz` |
| Korean | KR | `experimental_voices_kr.tar.gz` |
| Polish | PL | `experimental_voices_pl.tar.gz` |
| Portuguese| PT | `experimental_voices_pt.tar.gz` |
| Spanish | ES | `experimental_voices_sp.tar.gz` |

**Installation:**
```bash
bash demo/download_experimental_voices.sh
```

The script automates the process of downloading archives from GitHub attachments, extracting them into `demo/voices/streaming_model/experimental_voices/`, and cleaning up the temporary `.tar.gz` files [demo/download_experimental_voices.sh:33-44](). Once extracted, these voices are immediately available to the system upon the next restart [demo/web/app.py:123]().

Sources: [demo/download_experimental_voices.sh:20-30](), [demo/download_experimental_voices.sh:33-44](), [.gitignore:178]()

---

## Loading and Caching in `StreamingTTSService`

The `StreamingTTSService` manages the lifecycle of these presets, ensuring they are loaded onto the correct compute device and cached for performance.

**Preset Discovery and Caching Logic:**

```mermaid
flowchart TD
    A["StreamingTTSService.load()"] --> B["_load_voice_presets()"]
    B --> C["rglob(\"*.pt\") over\n voices/streaming_model/"]
    C --> D["voice_presets: Dict[str, Path]\n (stem -> Path)"]
    D --> E["_determine_voice_key(VOICE_PRESET env)"]
    E --> F{"VOICE_PRESET\nfound?"}
    F -- "yes" --> G["default_voice_key = env_val"]
    F -- "no" --> H{"\"en-Carter_man\"\nexists?"}
    H -- "yes" --> G
    H -- "no" --> I["default_voice_key = first_key"]
    G --> J["_ensure_voice_cached(default_voice_key)"]
    I --> J
    J --> K["torch.load(.pt, map_location=device)"]
    K --> L["_voice_cache[key] = prefilled_outputs"]
```

### Key Implementation Details

*   **`_load_voice_presets()`**: Recursively searches the voices directory and builds a mapping of preset names to their file system paths [demo/web/app.py:128-141]().
*   **`_determine_voice_key(name)`**: Implements the fallback logic for selecting the initial default voice. It prioritizes the `VOICE_PRESET` environment variable, then `en-Carter_man`, then the first alphabetically sorted preset [demo/web/app.py:143-153]().
*   **`_ensure_voice_cached(key)`**: Performs the actual I/O. It loads the `.pt` file using `torch.load` with `weights_only=True` and specific `safe_globals` (e.g., `BaseModelOutputWithPast`, `DynamicCache`) and maps it to the target `_torch_device` [demo/web/app.py:155-171]().

Sources: [demo/web/app.py:121-171](), [demo/web/app.py:57-68]()

---

## Voice Selection at Request Time

When a user selects a voice in the web interface or via file-based inference, the voice key is resolved to its cached tensors.

**Data Flow: Request to Inference:**

```mermaid
sequenceDiagram
    participant UI as "Web UI / File CLI"
    participant WS as "StreamingTTSService"
    participant GVR as "_get_voice_resources()"
    participant CACHE as "_voice_cache"
    participant MODEL as "VibeVoiceStreamingModel"

    UI->>WS: "Request voice: en-Emma_woman"
    WS->>GVR: "_get_voice_resources(\"en-Emma_woman\")"
    GVR->>CACHE: "Lookup key"
    CACHE-->>GVR: "prefilled_outputs"
    GVR-->>WS: "prefilled_outputs"
    WS->>MODEL: "generate(..., all_prefilled_outputs=deepcopy(prefilled_outputs))"
```

The service uses `copy.deepcopy()` on the cached tensors before passing them to the model [demo/web/app.py:227](). This is critical because the model's generation process is stateful and would otherwise mutate the shared cached preset, leading to corrupted audio in subsequent requests.

Sources: [demo/web/app.py:173-177](), [demo/web/app.py:227](), [demo/realtime_model_inference_from_file.py:65-85]()

---

## Technical Reference: Service Attributes

| Attribute | Type | Description |
|---|---|---|
| `voice_presets` | `Dict[str, Path]` | Mapping of discovered preset names to file paths [demo/web/app.py:57](). |
| `default_voice_key` | `Optional[str]` | The fallback voice key used when no specific voice is requested [demo/web/app.py:58](). |
| `_voice_cache` | `Dict[str, Tuple]` | In-memory cache of loaded PyTorch tensor bundles [demo/web/app.py:59](). |

Sources: [demo/web/app.py:57-59]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demo/web/index.html](demo/web/index.html)
- [pyproject.toml](pyproject.toml)

</details>



This page serves as the entry point for new users to the VibeVoice ecosystem. It provides a high-level overview of system requirements and the primary installation paths for different model variants, including ASR, TTS, and the new Streaming ASR capabilities [README.md:27-71]().

VibeVoice is a family of frontier voice AI models, including **VibeVoice-ASR-7B** for long-form recognition, **VibeVoice-ASR-Streaming-7B** for real-time transcription, and **VibeVoice-Realtime-0.5B** for streaming synthesis [README.md:51-71]().

---

## Prerequisites

To run VibeVoice models effectively, ensure your environment meets these technical specifications.

### Hardware Requirements
| Component | Requirement | Notes |
|-----------|-------------|-------|
| **GPU** | NVIDIA GPU (16GB+ VRAM) | Required for 7B ASR models and low-latency Realtime TTS. |
| **Python** | 3.10+ | Required by `pyproject.toml` [pyproject.toml:13](). |
| **OS** | Linux (Recommended) | Best support for Docker and vLLM deployment. |

### Core Software Dependencies
The project relies on several key libraries defined in the package configuration [pyproject.toml:19-39]():
*   `torch`: Primary deep learning framework.
*   `transformers >= 4.51.3`: Model loading and backbone LLM execution.
*   `diffusers`: Manages the diffusion head generation process.
*   `fastapi` & `uvicorn`: Powers the streaming service backends.
*   `ffmpeg`: System-level dependency required for audio loading and processing.

**Sources**: [pyproject.toml:13-39](), [README.md:51-58]()

---

## Installation Paths

VibeVoice supports multiple installation workflows depending on your target model and deployment scale. For detailed, step-by-step commands, see [Installation and Setup](#5.1).

### 1. Direct Python Installation
Best for research, local experimentation, and standard ASR/TTS inference.
*   **Base Install**: `pip install -e .` [pyproject.toml:54-56]()
*   **Realtime TTS Extras**: `pip install -e .[streamingtts]` [pyproject.toml:42-45]()
*   **Requirement**: Manual installation of `flash-attn` is highly recommended for performance.

### 2. Docker & vLLM (Production ASR)
Recommended for high-throughput ASR deployment using the vLLM engine.
*   **Container**: `nvcr.io/nvidia/pytorch:25.12-py3` (for ASR) or `24.07-py3` (for Realtime TTS).
*   **Plugin**: Uses a custom vLLM plugin registered via entry points to enable multimodal support [pyproject.toml:47-48]().
*   **Capability**: Provides OpenAI-compatible APIs for long-form and streaming transcription [README.md:38-39]().

### 3. Google Colab (Zero Setup)
The fastest way to test **VibeVoice-Realtime-0.5B**.
*   Uses a pre-configured notebook to clone the repo, install dependencies via `uv`, and launch a public tunnel.
*   For details, see [Quick Start with Colab](#5.2).

**Sources**: [pyproject.toml:42-56](), [README.md:27-44]()

---

## System Orientation

The following diagrams bridge the gap between high-level system concepts and the actual code entities you will interact with.

### ASR System Mapping (Code vs. Concept)
This diagram shows how the ASR capabilities map to specific classes and entry points in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        ASR["Long-form ASR (60 min)"]
        Streaming["Streaming ASR (Real-time)"]
        Diarization["Who is speaking?"]
        Hotwords["Customized Hotwords"]
    end

    subgraph "Code Entity Space (vibevoice package)"
        InferenceClass["VibeVoiceASRInference"]
        StreamingDemo["vibevoice_asr_streaming_fastapi_demo.py"]
        ConfigClass["VibeVoiceASRConfig"]
        vLLMPlugin["vllm_plugin:register_vibevoice"]
    end

    ASR --> InferenceClass
    Streaming --> StreamingDemo
    Diarization --> InferenceClass
    Hotwords --> ConfigClass
    vLLMPlugin --> InferenceClass
```

### Realtime TTS System Mapping
This diagram illustrates the relationship between the streaming service and its underlying components.

```mermaid
graph TD
    subgraph "Natural Language Space"
        StreamingTTS["Low-latency Streaming TTS"]
        Voices["Multilingual Voices"]
    end

    subgraph "Code Entity Space (vibevoice package)"
        Service["StreamingTTSService"]
        Processor["VibeVoiceTokenizerProcessor"]
        WebUI["demo/web/index.html"]
        VoiceFiles["voices/streaming_model/*.pt"]
    end

    StreamingTTS --> Service
    Voices --> VoiceFiles
    Service --> Processor
    WebUI --> Service
```

**Sources**: [pyproject.toml:47-48](), [README.md:27-71](), [demo/web/index.html:1-4]()

---

## Next Steps

*   **Ready to install?** Proceed to [Installation and Setup](#5.1) for environment-specific commands.
*   **Want a quick demo?** Check out [Quick Start with Colab](#5.2) to run the model in your browser immediately.
*   **Looking for ASR details?** Visit the [VibeVoice-ASR](#3) landing page for 7B model documentation, including the new streaming variant [README.md:27]().
*   **Interested in TTS?** See the [VibeVoice-Realtime TTS](#4) section for synthesis details and experimental voice support [README.md:42]().

**Sources**: [README.md:62-71]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/setup_gradio_demo.md](docs/setup_gradio_demo.md)
- [pyproject.toml](pyproject.toml)
- [vibevoice/__init__.py](vibevoice/__init__.py)
- [vibevoice/modular/__init__.py](vibevoice/modular/__init__.py)
- [vibevoice/processor/__init__.py](vibevoice/processor/__init__.py)

</details>



This page covers the concrete steps to install VibeVoice for either the ASR or Realtime TTS model. The two models have slightly different container and package requirements based on their specific dependencies and verified environments.

For a zero-install quickstart, see page 5.2 (Quick Start with Colab). For vLLM production deployment, see page 3.3. For performance tuning after setup, see page 7.1.

## Prerequisites

| Requirement | Specification |
|---|---|
| **Python** | >= 3.10 |
| **PyTorch** | via NVIDIA container (recommended) or manual install |
| **GPU** | NVIDIA recommended (e.g., A100, H100, T4); Mac M4 Pro for Realtime TTS verified |
| **Docker** | Required for the NVIDIA container path |

Sources: [pyproject.toml:13-13]()

## Installation by Model

The two available models use different NVIDIA container versions and different `pip install` commands.

**Installation paths by model:**

| Model | Docker Image | pip command | Extra notes |
|---|---|---|---|
| VibeVoice-ASR-7B | `nvcr.io/nvidia/pytorch:25.12-py3` | `pip install -e .` | `ffmpeg` required for Gradio demo |
| VibeVoice-Realtime-0.5B | `nvcr.io/nvidia/pytorch:24.07-py3` | `pip install -e .[streamingtts]` | Pins `transformers==4.51.3` |

Sources: [pyproject.toml:42-45]()

---

### VibeVoice-ASR: Installation

**Step 1 — Launch NVIDIA PyTorch container:**

```bash
sudo docker run --privileged --net=host --ipc=host \
  --ulimit memlock=-1:-1 --ulimit stack=-1:-1 \
  --gpus all --rm -it nvcr.io/nvidia/pytorch:25.12-py3
```

Container versions 24.07 through 25.12 are verified. Earlier versions are also compatible.

**Step 2 — Clone and install:**

```bash
git clone https://github.com/microsoft/VibeVoice.git
cd VibeVoice
pip install -e .
```

**Step 3 (optional) — Install Flash Attention:**

Flash Attention is included in recent NVIDIA containers. If your container does not include it:

```bash
pip install flash-attn --no-build-isolation
```

**Step 4 (Gradio demo only) — Install ffmpeg:**

The Gradio demo script requires `ffmpeg` for audio decoding. Install it inside the container:

```bash
apt update && apt install ffmpeg -y
```

Sources: [pyproject.toml:19-39]()

---

### VibeVoice-Realtime-0.5B: Installation

**Step 1 — Launch NVIDIA PyTorch container:**

```bash
sudo docker run --privileged --net=host --ipc=host \
  --ulimit memlock=-1:-1 --ulimit stack=-1:-1 \
  --gpus all --rm -it nvcr.io/nvidia/pytorch:24.07-py3
```

Verified with container versions 24.07, 24.10, and 24.12.

**Step 2 — Clone and install with the `streamingtts` extra:**

```bash
git clone https://github.com/microsoft/VibeVoice.git
cd VibeVoice/
pip install -e .[streamingtts]
```

The `[streamingtts]` optional dependency group pins `transformers==4.51.3` to ensure streaming inference compatibility.

**Step 3 (optional) — Install Flash Attention:**

```bash
pip install flash-attn --no-build-isolation
```

Sources: [pyproject.toml:42-45]()

---

## vLLM-Based Deployment Setup

For high-throughput ASR scenarios, VibeVoice uses a vLLM-based server architecture. This setup uses a specific vLLM container and a custom plugin registration.

**Launch vLLM ASR Server:**

```bash
docker run -d --gpus '"device=0"' --name vibevoice-asr-demo \
  --ipc=host \
  -p 6001:6001 \
  -e VIBEVOICE_FFMPEG_MAX_CONCURRENCY=64 \
  -e PYTORCH_ALLOC_CONF=expandable_segments:True \
  -v $(pwd):/app \
  -w /app \
  --entrypoint bash \
  vllm/vllm-openai:v0.14.1 \
  -c "python3 /app/vllm_plugin/scripts/start_server.py --port 6001"
```

The server utilizes the `vllm.general_plugins` entry point to register the `vibevoice` plugin.

Sources: [docs/setup_gradio_demo.md:25-35](), [pyproject.toml:47-48]()

---

## Package Structure and Dependencies

The following diagram maps the `pyproject.toml` dependency groups to the runtime components they support.

**Diagram: `pyproject.toml` dependency groups and their runtime roles**

```mermaid
graph TD
    subgraph "pyproject.toml"
        base["base dependencies\n(pip install -e .)"]
        streamingtts_extra["[streamingtts] extra\n(pip install -e .[streamingtts])"]
        vllm_entry["vllm.general_plugins\n(vibevoice = vllm_plugin:register_vibevoice)"]
    end

    subgraph "Core Runtime"
        torch["torch"]
        transformers["transformers>=4.51.3,<5.0.0"]
        accelerate["accelerate"]
        diffusers["diffusers"]
        librosa["librosa"]
        scipy["scipy"]
        numpy["numpy"]
        numba["numba>=0.57.0"]
        llvmlite["llvmlite>=0.40.0"]
        ml_collections["ml-collections"]
        absl_py["absl-py"]
    end

    subgraph "Demo / Web Service"
        gradio["gradio"]
        fastapi["fastapi"]
        uvicorn["uvicorn[standard]"]
        av["av"]
        aiortc["aiortc"]
        pydub["pydub"]
        requests["requests"]
    end

    subgraph "Streaming TTS Pin"
        transformers_pin["transformers==4.51.3"]
    end

    subgraph "Optional System Dep"
        ffmpeg["ffmpeg (system)\napt install ffmpeg"]
        flash_attn["flash-attn\npip install flash-attn"]
    end

    base --> torch
    base --> transformers
    base --> accelerate
    base --> diffusers
    base --> librosa
    base --> scipy
    base --> numpy
    base --> numba
    base --> llvmlite
    base --> ml_collections
    base --> absl_py
    base --> gradio
    base --> fastapi
    base --> uvicorn
    base --> av
    base --> aiortc
    base --> pydub
    base --> requests

    streamingtts_extra --> transformers_pin
    vllm_entry --> base

    flash_attn -. "optional, improves throughput" .-> torch
    ffmpeg -. "required for audio processing" .-> av
```

Sources: [pyproject.toml:19-48]()

## Installation Verification

After installation, verify your setup by checking the following component status.

**Diagram: Verification Workflow**

```mermaid
flowchart TD
    subgraph "Initialization"
        Start["Start Verification"] --> Import["import vibevoice"]
        Import --> CheckProcessor["Check Processor Availability"]
    end

    subgraph "Component Check"
        CheckProcessor --> P1["VibeVoiceTokenizerProcessor"]
        CheckProcessor --> P2["VibeVoiceStreamingProcessor"]
        CheckProcessor --> P3["VibeVoiceStreamingForConditionalGenerationInference"]
    end

    subgraph "Runtime Check"
        P1 --> GPU{"torch.cuda.is_available()?"}
        P2 --> GPU
        P3 --> GPU
        GPU -- "Yes" --> Success["System Ready"]
        GPU -- "No" --> Warning["CPU Mode (Limited Performance)"]
    end
```

Sources: [vibevoice/__init__.py:1-16](), [vibevoice/processor/__init__.py:1-11](), [vibevoice/modular/__init__.py:1-14]()

## Troubleshooting Common Issues

### Package Conflicts
If you encounter dependency conflicts, ensure you are using the `[streamingtts]` extra specifically when working with the Realtime model, as it enforces the exact `transformers` version (`4.51.3`) required for streaming generation logic.

### FFmpeg Missing
The `av` and `pydub` libraries used in the demo scripts rely on system-level `ffmpeg`. If audio files fail to load or the server returns errors, verify `ffmpeg` is installed. In Docker, use `apt-get install -y ffmpeg`.

### vLLM Plugin Loading
If the vLLM server fails to recognize the VibeVoice model, ensure you installed the package in editable mode (`pip install -e .`) so the `vllm.general_plugins` entry point is correctly registered in the environment.

Sources: [pyproject.toml:42-48](), [docs/setup_gradio_demo.md:95-96]()

---

# Page: Quick Start with Colab

# Quick Start with Colab

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/vibevoice_realtime_colab.ipynb](demo/vibevoice_realtime_colab.ipynb)

</details>



## Purpose and Scope

This page provides a technical guide to the Google Colab notebook quickstart for **VibeVoice-Realtime-0.5B**. The notebook automated workflow handles hardware verification, dependency management, model acquisition, and public ingress via Cloudflare tunnels. This allows users to experiment with the streaming TTS capabilities of VibeVoice without local hardware constraints.

For local installation instructions, see page 5.1. For technical details on the FastAPI streaming service launched by the notebook, see page 4.2.

## Overview

The Colab notebook [demo/vibevoice_realtime_colab.ipynb:1-216]() is designed to provide a "one-click" deployment of the VibeVoice-Realtime streaming demo. It leverages `uv` for high-speed dependency resolution and `cloudflared` to bypass Colab's local networking restrictions.

| Phase | Key Actions | Code Entities / Tools |
| :--- | :--- | :--- |
| **Environment** | T4 GPU check, Repo clone | `torch.cuda`, `git` |
| **Dependencies** | Project install, tunnel binary | `uv pip`, `wget cloudflared` |
| **Model** | Snapshot download | `huggingface_hub.snapshot_download` |
| **Orchestration** | Parallel server & tunnel launch | `subprocess.Popen`, `threading.Thread` |
| **Ingress** | Regex URL extraction | `re.compile`, `trycloudflare.com` |

## Setup Implementation

### Hardware and Repository Initialization
The notebook first verifies the presence of an NVIDIA T4 GPU, which is the recommended baseline for the 0.5B model's real-time inference [demo/vibevoice_realtime_colab.ipynb:44-62](). It then performs a shallow clone of the repository to `/content/VibeVoice` [demo/vibevoice_realtime_colab.ipynb:65]().

### Dependency Management
The notebook uses `uv` to install the package with the `streamingtts` extra, ensuring all FastAPI and streaming dependencies are present [demo/vibevoice_realtime_colab.ipynb:69]().

```bash
# Install with streaming extras
!uv pip --quiet install --system -e /content/VibeVoice[streamingtts]
```

### Model Acquisition
The `microsoft/VibeVoice-Realtime-0.5B` model is pulled from the Hugging Face Hub. The notebook provides a fallback login mechanism using `huggingface_hub.login()` if the initial `snapshot_download` fails due to authentication or connectivity issues [demo/vibevoice_realtime_colab.ipynb:74-108]().

## Server Orchestration and Tunneling

The core of the quickstart is the simultaneous execution of the Python demo server and the Cloudflare tunnel binary. This is managed using Python's `subprocess` module to allow non-blocking execution within the Colab cell.

### Process Flow Diagram

```mermaid
graph TD
    subgraph "Main Cell Execution"
        Start["Start Cell 2"] --> SrvProc["srv = subprocess.Popen<br/>'python ...vibevoice_realtime_demo.py'"]
        Start --> CFProc["cf = subprocess.Popen<br/>'./cloudflared tunnel'"]
    end

    subgraph "Monitoring Threads"
        SrvProc --> T1["threading.Thread(target=read_srv)"]
        CFProc --> T2["threading.Thread(target=read_cf)"]
        
        T1 --> WatchSrv["Watch for 'Uvicorn running on'"]
        T2 --> WatchCF["Regex match .trycloudflare.com URL"]
    end

    subgraph "State Management"
        WatchSrv --> ReadyFlag["server_ready = True"]
        WatchCF --> URLVar["public_url = match"]
    end

    subgraph "Output Loop"
        ReadyFlag --> Loop["while True loop"]
        URLVar --> Loop
        Loop --> Print["Print ✅ Public URL"]
    end
```
Sources: [demo/vibevoice_realtime_colab.ipynb:146-185]()

### Implementation Details

The orchestration logic uses `subprocess.PIPE` to capture `stdout` and `stderr` combined, allowing the notebook to parse logs in real-time [demo/vibevoice_realtime_colab.ipynb:148-155]().

**Key Functions:**
- `read_srv()`: Iterates over `srv.stdout` to detect the Uvicorn startup sequence [demo/vibevoice_realtime_colab.ipynb:161-167]().
- `read_cf()`: Uses a regex pattern `(https://[a-z0-9-]+\.trycloudflare\.com)` to extract the dynamically generated tunnel URL from the `cloudflared` logs [demo/vibevoice_realtime_colab.ipynb:168-174]().

### Code-to-System Mapping

This diagram maps the Python orchestration entities to the underlying system processes and network components.

```mermaid
graph LR
    subgraph "Python Entity Space"
        srv["srv (subprocess.Popen)"]
        cf["cf (subprocess.Popen)"]
        url_pattern["url_pattern (re.Pattern)"]
        read_cf["read_cf (Function)"]
        read_srv["read_srv (Function)"]
    end

    subgraph "System Process Space"
        DemoScript["vibevoice_realtime_demo.py"]
        CFBinary["cloudflared-linux-amd64"]
        Uvicorn["Uvicorn Worker"]
    end

    subgraph "Network Space"
        LocalPort[":8000"]
        CFTunnel["Cloudflare Tunnel"]
        PublicURL["*.trycloudflare.com"]
    end

    srv --> DemoScript
    DemoScript --> Uvicorn
    Uvicorn --> LocalPort
    cf --> CFBinary
    CFBinary --> LocalPort
    CFBinary <--> CFTunnel
    CFTunnel --- PublicURL
    read_cf -- "parses stdout of" --> CFBinary
    read_cf -- "uses" --> url_pattern
    read_srv -- "parses stdout of" --> DemoScript
```
Sources: [demo/vibevoice_realtime_colab.ipynb:148-174]()

## Usage and Configuration

### Experimental Voices
The notebook includes an optional step to run `download_experimental_voices.sh`. This script populates the `voices/streaming_model/` directory with additional multilingual voice presets (e.g., DE, FR, JP, KR) which are then automatically detected by the server [demo/vibevoice_realtime_colab.ipynb:114-126]().

### Accessing the Interface
Once the `public_url` is printed, users can access the web interface. The interface establishes a WebSocket connection back through the Cloudflare tunnel to the Colab instance's port 8000, enabling low-latency PCM16 audio streaming [demo/vibevoice_realtime_colab.ipynb:181-184]().

**Sources:**
- [demo/vibevoice_realtime_colab.ipynb:36-77]() (Environment Setup)
- [demo/vibevoice_realtime_colab.ipynb:138-185]() (Server Launch Logic)
- [demo/vibevoice_realtime_colab.ipynb:118-125]() (Experimental Voices)

---

# Page: Technical Reference

# Technical Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vibevoice/__init__.py](vibevoice/__init__.py)
- [vibevoice/modular/__init__.py](vibevoice/modular/__init__.py)
- [vibevoice/processor/__init__.py](vibevoice/processor/__init__.py)
- [vibevoice/scripts/__init__.py](vibevoice/scripts/__init__.py)

</details>



This page serves as the index for internal technical documentation of the `vibevoice` package. It covers the core configuration hierarchy, audio processing utilities, diffusion scheduling, and the structural layout of the codebase. VibeVoice utilizes a modular architecture where complex models are composed of discrete sub-components (tokenizers, LLM backbones, and diffusion heads), each with its own dedicated configuration class.

For detailed documentation on specific areas, see the child pages:
- **[Model Configuration](#6.1)**: Details the configuration hierarchy, including `VibeVoiceConfig`, `VibeVoiceASRConfig`, and the sub-config composition pattern.
- **[Audio Processing](#6.2)**: Details the `VibeVoiceTokenizerProcessor`, `AudioNormalizer`, and FFmpeg-based audio loading utilities.
- **[Diffusion Scheduling and Streaming Inference](#6.3)**: Details the diffusion schedulers (DDPM/DPM-Solver++), the `AudioStreamer` buffer management, and the interleaved generation loop.

## Package Module Layout

The `vibevoice` package is organized into functional modules that separate model definitions, data processing, and inference logic.

```mermaid
graph TD
    subgraph "vibevoice_Package_Root"
        root_init["__init__.py"]
    end

    subgraph "Modular_Core_[vibevoice.modular]"
        mod_init["__init__.py"]
        streaming_config["configuration_vibevoice_streaming.py"]
        streaming_model["modeling_vibevoice_streaming.py"]
        inference["modeling_vibevoice_streaming_inference.py"]
        streamer["streamer.py"]
    end

    subgraph "Processors_[vibevoice.processor]"
        proc_init["__init__.py"]
        base_proc["vibevoice_processor.py"]
        stream_proc["vibevoice_streaming_processor.py"]
        tok_proc["vibevoice_tokenizer_processor.py"]
    end

    root_init --> mod_init
    root_init --> proc_init
    mod_init --> streaming_config
    mod_init --> streaming_model
    mod_init --> inference
    mod_init --> streamer
    proc_init --> base_proc
    proc_init --> stream_proc
    proc_init --> tok_proc
```

**VibeVoice Module Structure Diagram**

Sources: [vibevoice/__init__.py:1-16](), [vibevoice/modular/__init__.py:1-14](), [vibevoice/processor/__init__.py:1-11]()

## Model Configuration Overview

VibeVoice uses a hierarchical configuration system based on the `transformers.PretrainedConfig` class. The primary entry point for streaming models is `VibeVoiceStreamingConfig`, which manages the parameters for the backbone and the diffusion-based generation head.

### Configuration Hierarchy

| Class Name | Responsibility |
|:---|:---|
| `VibeVoiceStreamingConfig` | Root configuration for streaming TTS models; manages composition and architectural flags [vibevoice/modular/configuration_vibevoice_streaming.py:3-3](). |
| `VibeVoiceAcousticTokenizerConfig` | Parameters for the VAE-based acoustic encoder/decoder. |
| `VibeVoiceSemanticTokenizerConfig` | Parameters for semantic feature extraction (used in ASR variants). |
| `VibeVoiceDiffusionHeadConfig` | Settings for the DDPM/v-prediction diffusion head. |

For details on the `is_composition` flag and `to_dict()` serialization workarounds, see [Model Configuration](#6.1).

Sources: [vibevoice/modular/configuration_vibevoice_streaming.py:3-3](), [vibevoice/modular/__init__.py:3-3]()

## Audio Processing and Streaming

The codebase provides processors to handle audio ingestion and streaming generation. These components ensure that audio data is correctly normalized and buffered during real-time inference.

### Key Components

- **`VibeVoiceTokenizerProcessor`**: The primary interface for preparing audio for model consumption [vibevoice/processor/vibevoice_tokenizer_processor.py:4-4]().
- **`AudioNormalizer`**: A utility class to ensure consistent volume levels across input samples [vibevoice/processor/vibevoice_tokenizer_processor.py:4-4]().
- **`AudioStreamer`**: Manages the output buffer for streaming generation, allowing for chunk-based audio delivery [vibevoice/modular/streamer.py:5-5]().
- **`VibeVoiceStreamingForConditionalGenerationInference`**: Implements the interleaved windowed generation loop for low-latency TTS [vibevoice/modular/modeling_vibevoice_streaming_inference.py:2-2]().

For details on the diffusion schedulers (DPM-Solver++ and DDPM) and timestep sampling, see [Diffusion Scheduling and Streaming Inference](#6.3).

### Technical Space Mapping

The following diagram maps high-level system concepts to the specific classes and files that implement them within the codebase.

```mermaid
graph LR
    subgraph "Logical_Concept"
        config_pattern["Config Composition"]
        audio_ingest["Audio Processing"]
        streaming_logic["Streaming Generation"]
        buffer_mgmt["Audio Buffering"]
    end

    subgraph "Code_Entity_Space"
        VibeVoiceStreamingConfig["VibeVoiceStreamingConfig [configuration_vibevoice_streaming.py]"]
        AudioNormalizer["AudioNormalizer [vibevoice_tokenizer_processor.py]"]
        StreamingInference["VibeVoiceStreamingForConditionalGenerationInference [modeling_vibevoice_streaming_inference.py]"]
        AudioStreamer["AudioStreamer [streamer.py]"]
    end

    config_pattern -.-> VibeVoiceStreamingConfig
    audio_ingest -.-> AudioNormalizer
    streaming_logic -.-> StreamingInference
    buffer_mgmt -.-> AudioStreamer
```

**Conceptual to Code Mapping Diagram**

Sources: [vibevoice/modular/configuration_vibevoice_streaming.py:3-3](), [vibevoice/processor/vibevoice_tokenizer_processor.py:4-10](), [vibevoice/modular/modeling_vibevoice_streaming_inference.py:2-2](), [vibevoice/modular/streamer.py:5-5]()

---

# Page: Model Configuration

# Model Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vibevoice/configs/qwen2.5_1.5b_64k.json](vibevoice/configs/qwen2.5_1.5b_64k.json)
- [vibevoice/configs/qwen2.5_7b_32k.json](vibevoice/configs/qwen2.5_7b_32k.json)
- [vibevoice/modular/configuration_vibevoice.py](vibevoice/modular/configuration_vibevoice.py)
- [vibevoice/modular/configuration_vibevoice_streaming.py](vibevoice/modular/configuration_vibevoice_streaming.py)
- [vibevoice/modular/modeling_vibevoice_streaming_inference.py](vibevoice/modular/modeling_vibevoice_streaming_inference.py)
- [vibevoice/processor/audio_utils.py](vibevoice/processor/audio_utils.py)
- [vllm_plugin/inputs.py](vllm_plugin/inputs.py)

</details>



This page documents the configuration class hierarchy and parameter structures for the VibeVoice model family. VibeVoice utilizes a modular configuration pattern based on the Hugging Face `transformers` library, employing a sub-config composition strategy to manage the various components (acoustic/semantic tokenizers, LLM backbone, and diffusion head).

## Configuration Hierarchy

VibeVoice models are composed of several specialized sub-components, each with its own configuration class. The top-level configuration classes (`VibeVoiceConfig`, `VibeVoiceASRConfig`, and `VibeVoiceStreamingConfig`) act as containers that instantiate and manage these sub-configs.

### Sub-Config Composition Pattern
The configuration classes use the `is_composition = True` flag and a `sub_configs` dictionary to define their internal structure. This allows for a unified entry point while maintaining strict separation of concerns for each architectural component.

```mermaid
classDiagram
    class "PretrainedConfig" {
        <<transformers>>
    }
    class "VibeVoiceAcousticTokenizerConfig" {
        +int vae_dim
        +list encoder_ratios
        +bool causal
    }
    class "VibeVoiceSemanticTokenizerConfig" {
        +int vae_dim
        +list encoder_ratios
    }
    class "VibeVoiceDiffusionHeadConfig" {
        +int head_layers
        +string diffusion_type
        +int ddpm_num_steps
    }
    class "Qwen2Config" {
        <<transformers>>
        +int hidden_size
        +int num_hidden_layers
    }

    "PretrainedConfig" <|-- "VibeVoiceAcousticTokenizerConfig"
    "PretrainedConfig" <|-- "VibeVoiceSemanticTokenizerConfig"
    "PretrainedConfig" <|-- "VibeVoiceDiffusionHeadConfig"
    
    class "VibeVoiceConfig" {
        +bool is_composition
        +dict sub_configs
    }
    "PretrainedConfig" <|-- "VibeVoiceConfig"
    "VibeVoiceConfig" *-- "VibeVoiceAcousticTokenizerConfig"
    "VibeVoiceConfig" *-- "VibeVoiceSemanticTokenizerConfig"
    "VibeVoiceConfig" *-- "VibeVoiceDiffusionHeadConfig"
    "VibeVoiceConfig" *-- "Qwen2Config"

    class "VibeVoiceStreamingConfig" {
        +int tts_backbone_num_hidden_layers
    }
    "PretrainedConfig" <|-- "VibeVoiceStreamingConfig"
    "VibeVoiceStreamingConfig" *-- "VibeVoiceAcousticTokenizerConfig"
    "VibeVoiceStreamingConfig" *-- "VibeVoiceDiffusionHeadConfig"
    "VibeVoiceStreamingConfig" *-- "Qwen2Config"

    Sources: [vibevoice/modular/configuration_vibevoice.py:31-190](), [vibevoice/modular/configuration_vibevoice_streaming.py:14-41]()
```

## Component Configurations

### Acoustic & Semantic Tokenizers
The `VibeVoiceAcousticTokenizerConfig` and `VibeVoiceSemanticTokenizerConfig` define the parameters for the continuous speech tokenizers. They share a similar structure based on convolutional encoders and decoders.

| Parameter | Type | Default (Acoustic) | Description |
|-----------|------|--------------------|-------------|
| `vae_dim` | `int` | `64` | Dimension of the latent vector. |
| `encoder_ratios` | `List[int]` | `[8,5,5,4,2,2]` | Downsampling ratios for each encoder layer. |
| `causal` | `bool` | `True` | Whether to use causal convolutions (required for streaming). |
| `mixer_layer` | `str` | `'depthwise_conv'` | Type of mixer layer used in the architecture. |
| `fix_std` | `float` | `0.5` | Fixed standard deviation for Gaussian sampling (Acoustic only). |

**Sources:** [vibevoice/modular/configuration_vibevoice.py:31-92](), [vibevoice/modular/configuration_vibevoice.py:94-146]()

### Diffusion Head
The `VibeVoiceDiffusionHeadConfig` controls the next-token diffusion framework that generates acoustic latents.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `head_layers` | `int` | `4` | Number of transformer layers in the diffusion head. |
| `diffusion_type` | `str` | `"ddpm"` | The diffusion algorithm (e.g., DDPM). |
| `prediction_type` | `str` | `"v_prediction"` | The prediction target for the diffusion model. |
| `ddpm_num_steps` | `int` | `1000` | Total number of diffusion training steps. |
| `ddpm_num_inference_steps` | `int` | `20` | Default steps used during inference. |

**Sources:** [vibevoice/modular/configuration_vibevoice.py:148-181]()

## Model-Specific Configurations

### VibeVoiceStreamingConfig
Specifically designed for the Realtime-0.5B model, this configuration omits the semantic tokenizer and adds parameters for windowed generation.

- **`tts_backbone_num_hidden_layers`**: Defaults to `20`. This parameter defines the number of upper Transformer layers in the Qwen2 backbone dedicated to speech generation, while lower layers focus on text encoding. [vibevoice/modular/configuration_vibevoice_streaming.py:79-80]()
- **Composition**: Includes `acoustic_tokenizer_config`, `decoder_config` (Qwen2), and `diffusion_head_config`. [vibevoice/modular/configuration_vibevoice_streaming.py:17-21]()

### VibeVoiceConfig & VibeVoiceASRConfig
The `VibeVoiceConfig` is the most comprehensive, including both acoustic and semantic tokenizer configurations for full TTS/ASR capabilities. [vibevoice/modular/configuration_vibevoice.py:182-190]()

## Implementation Details

### Compatibility Shims
To maintain compatibility with newer versions of the Hugging Face `transformers` library (>= 4.57) and its cache system, the configuration classes implement specific proxy methods:

- **`get_text_config()`**: Returns the internal `decoder_config` (Qwen2) to satisfy cache initialization requirements. [vibevoice/modular/configuration_vibevoice_streaming.py:84-86]()
- **`num_hidden_layers` property**: A proxy that returns `self.decoder_config.num_hidden_layers`. [vibevoice/modular/configuration_vibevoice_streaming.py:88-91]()

### Torch Dtype Serialization Workaround
A common issue in the `transformers` library is the failure to serialize `torch.dtype` objects to JSON. VibeVoice implements a custom `_convert_dtype_to_string` utility to handle this.

- **Function**: `_convert_dtype_to_string(config_dict)` [vibevoice/modular/configuration_vibevoice.py:14-28]()
- **Usage**: Overridden `to_dict()` methods in `VibeVoiceConfig` and `VibeVoiceStreamingConfig` call this helper before returning the dictionary, ensuring that types like `torch.bfloat16` are converted to strings like `"bfloat16"`. [vibevoice/modular/configuration_vibevoice_streaming.py:93-100]()

## Data Flow: Config to Model Entity

The following diagram illustrates how configuration parameters are mapped to the actual code entities during model initialization.

```mermaid
graph TD
    "JSON_Config_File" -->|Load| "VVConfig_VibeVoiceStreamingConfig"
    
    subgraph "Code_Entity_Space"
        "VVConfig_VibeVoiceStreamingConfig" -->|instantiates| "Decoder_Qwen2Config"
        "VVConfig_VibeVoiceStreamingConfig" -->|instantiates| "DiffHead_VibeVoiceDiffusionHeadConfig"
        "VVConfig_VibeVoiceStreamingConfig" -->|instantiates| "Acoustic_VibeVoiceAcousticTokenizerConfig"
        
        "Decoder_Qwen2Config" -->|params| "LLM_Qwen2Model"
        "DiffHead_VibeVoiceDiffusionHeadConfig" -->|params| "DH_VibeVoiceDiffusionHead"
        "Acoustic_VibeVoiceAcousticTokenizerConfig" -->|params| "AT_VibeVoiceAcousticTokenizer"
        
        "LLM_Qwen2Model" -->|backbone| "Model_VibeVoiceStreamingForConditionalGenerationInference"
        "DH_VibeVoiceDiffusionHead" -->|head| "Model_VibeVoiceStreamingForConditionalGenerationInference"
        "AT_VibeVoiceAcousticTokenizer" -->|tokenizer| "Model_VibeVoiceStreamingForConditionalGenerationInference"
    end

    Sources: [vibevoice/modular/configuration_vibevoice_streaming.py:46-76](), [vibevoice/modular/modeling_vibevoice_streaming_inference.py:164-178]()
```

## Input Preprocessing Configuration

Beyond model weights, the system relies on runtime configurations for audio ingestion, particularly in high-throughput environments like vLLM.

- **`VIBEVOICE_MAX_AUDIO_DURATION`**: Environment variable (default `3660` seconds) used by `vibevoice_audio_input_mapper` to guard against Out-of-Memory (OOM) errors during tensor conversion. [vllm_plugin/inputs.py:17-20]()
- **`AudioNormalizer`**: Configures the target loudness (default `-25` dB FS) and clipping avoidance logic applied to all incoming audio signals before tokenization. [vibevoice/processor/audio_utils.py:157-166]()

### Parameter Examples (Qwen2.5-1.5B)
A typical configuration for the 1.5B model defines the following key dimensions:
- **`hidden_size`**: 1536 [vibevoice/configs/qwen2.5_1.5b_64k.json:46]()
- **`max_position_embeddings`**: 65536 (64K context) [vibevoice/configs/qwen2.5_1.5b_64k.json:49]()
- **`num_hidden_layers`**: 28 [vibevoice/configs/qwen2.5_1.5b_64k.json:53]()
- **`torch_dtype`**: `"bfloat16"` [vibevoice/configs/qwen2.5_1.5b_64k.json:60]()

**Sources:** [vibevoice/modular/configuration_vibevoice.py:1-188](), [vibevoice/modular/configuration_vibevoice_streaming.py:1-104](), [vibevoice/configs/qwen2.5_1.5b_64k.json:1-112](), [vllm_plugin/inputs.py:1-101](), [vibevoice/processor/audio_utils.py:149-217]()

---

# Page: Audio Processing

# Audio Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vibevoice/modular/configuration_vibevoice.py](vibevoice/modular/configuration_vibevoice.py)
- [vibevoice/modular/modular_vibevoice_tokenizer.py](vibevoice/modular/modular_vibevoice_tokenizer.py)
- [vibevoice/processor/audio_utils.py](vibevoice/processor/audio_utils.py)
- [vibevoice/processor/vibevoice_processor.py](vibevoice/processor/vibevoice_processor.py)
- [vibevoice/processor/vibevoice_streaming_processor.py](vibevoice/processor/vibevoice_streaming_processor.py)
- [vibevoice/processor/vibevoice_tokenizer_processor.py](vibevoice/processor/vibevoice_tokenizer_processor.py)
- [vllm_plugin/inputs.py](vllm_plugin/inputs.py)

</details>



This page documents the audio processing utilities and tokenization interfaces within the VibeVoice ecosystem. These utilities handle everything from raw audio loading via FFmpeg to sophisticated normalization and the high-level processor interfaces used by the ASR, Streaming ASR, and Realtime TTS models.

## Audio Loading and Concurrency Control

VibeVoice uses FFmpeg for robust audio loading and resampling across a wide variety of formats. To prevent CPU saturation in high-concurrency environments (like vLLM-based ASR deployment), a semaphore-based control mechanism is implemented.

### FFmpeg Utilities

The system provides two primary functions for loading audio:
- `load_audio_use_ffmpeg`: Opens a file path and reads it as a mono waveform [vibevoice/processor/audio_utils.py:24-77]().
- `load_audio_bytes_use_ffmpeg`: Decodes audio bytes via a `stdin` pipe, avoiding filesystem I/O. This function requires `resample=True` [vibevoice/processor/audio_utils.py:107-146]().

### Concurrency Semaphore

To manage system resources, the `_run_ffmpeg` wrapper utilizes a global semaphore controlled by the `VIBEVOICE_FFMPEG_MAX_CONCURRENCY` environment variable [vibevoice/processor/audio_utils.py:80-104]().

| Variable | Default | Description |
| :--- | :--- | :--- |
| `VIBEVOICE_FFMPEG_MAX_CONCURRENCY` | `0` (Unlimited) | Limits the number of simultaneous FFmpeg processes. Recommended to set based on CPU core count for production ASR. |

**Sources:** [vibevoice/processor/audio_utils.py:8-146](), [vllm_plugin/inputs.py:72-76]()

---

## Audio Normalization

The `AudioNormalizer` class ensures consistent input levels for the tokenizer models, which is critical for maintaining high-quality acoustic feature extraction and synthesis.

### Normalization Pipeline

The pipeline consists of two stages: target dB FS adjustment and clipping prevention.

```mermaid
flowchart LR
    Input["Raw Audio<br/>(np.ndarray)"] --> Tailor["tailor_dB_FS<br/>(Adjust to Target)"]
    Tailor --> Clip["avoid_clipping<br/>(Scale if Max > 1.0)"]
    Clip --> Output["Normalized Audio<br/>(np.ndarray)"]

    subgraph "tailor_dB_FS"
    RMS["Calculate RMS"] --> Scalar["scalar = 10^(target/20) / (rms + eps)"]
    end

    subgraph "avoid_clipping"
    MaxCheck["Check np.max(np.abs(audio))"] --> ScaleDown["audio / (max_val + eps)"]
    end
```

### Configuration Parameters

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `target_dB_FS` | float | `-25` | The target decibel Full Scale level [vibevoice/processor/audio_utils.py:157](). |
| `eps` | float | `1e-6` | Small value to avoid division by zero [vibevoice/processor/audio_utils.py:157](). |

**Sources:** [vibevoice/processor/audio_utils.py:149-215]()

---

## VibeVoiceTokenizerProcessor

The `VibeVoiceTokenizerProcessor` is the core feature extractor. It inherits from `FeatureExtractionMixin` and serves as the primary interface for preparing audio for the acoustic tokenizer [vibevoice/processor/vibevoice_tokenizer_processor.py:21-35]().

### Call Interface and Tensor Options

The `__call__` method [vibevoice/processor/vibevoice_tokenizer_processor.py:118-141]() supports various input types and return formats:

- **Input Types**: Supports `str` (path), `np.ndarray`, `List[float]`, or batches of these [vibevoice/processor/vibevoice_tokenizer_processor.py:129-134]().
- **`return_tensors` options**:
    - `"pt"`: Returns a PyTorch tensor with shape `(B, 1, T)` [vibevoice/processor/vibevoice_tokenizer_processor.py:180-186]().
    - `"np"`: Returns a NumPy array with shape `(B, 1, T)` [vibevoice/processor/vibevoice_tokenizer_processor.py:187-191]().
    - `None`: Returns raw processed arrays [vibevoice/processor/vibevoice_tokenizer_processor.py:193]().

### Internal Processing Flow

```mermaid
sequenceDiagram
    participant App as Application
    participant VP as VibeVoiceTokenizerProcessor
    participant FF as FFmpeg (audio_utils)
    participant AN as AudioNormalizer

    App->>VP: __call__(audio_path, return_tensors='pt')
    VP->>FF: load_audio_use_ffmpeg(path)
    FF-->>VP: audio_data (np.ndarray)
    VP->>VP: _ensure_mono(audio_data)
    VP->>AN: __call__(mono_audio)
    AN-->>VP: normalized_audio
    VP->>VP: Convert to torch.Tensor (B, 1, T)
    VP-->>App: {"input_features": tensor}
```

**Sources:** [vibevoice/processor/vibevoice_tokenizer_processor.py:21-193](), [vibevoice/processor/audio_utils.py:24-77]()

---

## Tokenizer Model Interfaces

VibeVoice utilizes specialized tokenizers defined via modular configurations and neural layers.

### Modular Architecture

The `modular_vibevoice_tokenizer.py` file implements the underlying neural layers, including specialized normalization modules like `ConvLayerNorm` and `ConvRMSNorm` [vibevoice/modular/modular_vibevoice_tokenizer.py:38-90](). These support both standard and optimized (APEX FusedRMSNorm) execution paths [vibevoice/modular/modular_vibevoice_tokenizer.py:25-35]().

### Tokenizer Roles and Configuration

| Tokenizer | Config Class | Purpose |
| :--- | :--- | :--- |
| **Acoustic** | `VibeVoiceAcousticTokenizerConfig` | Maps audio to continuous latent space at 7.5 Hz. Supports VAE dimensions and specific encoder/decoder ratios [vibevoice/modular/configuration_vibevoice.py:31-92](). |
| **Semantic** | `VibeVoiceSemanticTokenizerConfig` | Provides high-level speech representation. Typically uses `fix_std=0` and `std_dist_type='none'` [vibevoice/modular/configuration_vibevoice.py:94-146](). |

### JSON Serialization Fix
To avoid "Object of type dtype is not JSON serializable" errors, the configuration system includes `_convert_dtype_to_string`, which converts `torch.dtype` objects to their string representation before serialization [vibevoice/modular/configuration_vibevoice.py:14-28]().

**Sources:** [vibevoice/modular/configuration_vibevoice.py:1-188](), [vibevoice/modular/modular_vibevoice_tokenizer.py:1-167]()

---

## Specialized Processors

VibeVoice uses composite processors to bundle text tokenizers with audio feature extractors.

### VibeVoiceProcessor
The base composite processor used for standard synthesis and recognition tasks. It includes a default `system_prompt` for text-to-speech tasks [vibevoice/processor/vibevoice_processor.py:17-41]().

### VibeVoiceStreamingProcessor
Used by the Streaming ASR and Realtime TTS models. It handles the `speech_tok_compress_ratio` (default 3200) and can be instantiated from a `preprocessor_config.json` [vibevoice/processor/vibevoice_streaming_processor.py:17-123]().

### vLLM Input Mapping
For high-throughput deployment, the `vibevoice_audio_input_mapper` handles audio conversion for the vLLM multimodal pipeline. It includes a duration guard controlled by `VIBEVOICE_MAX_AUDIO_DURATION` (default 3660s) to prevent OOM errors [vllm_plugin/inputs.py:17-101]().

```mermaid
graph TD
    Data["Audio Data<br/>(str, bytes, or np.ndarray)"] --> Mapper["vibevoice_audio_input_mapper"]
    Mapper --> Guard{"Duration > _MAX_AUDIO_DURATION?"}
    Guard -- Yes --> Err["ValueError"]
    Guard -- No --> Load["Load & Normalize<br/>(audio_utils)"]
    Load --> Tensor["Convert to float32 Tensor"]
    Tensor --> Output["MultiModalInputs<br/>(audio, audio_length)"]
```

**Sources:** [vibevoice/processor/vibevoice_processor.py:17-157](), [vibevoice/processor/vibevoice_streaming_processor.py:17-161](), [vllm_plugin/inputs.py:43-101]()

---

# Page: Diffusion Scheduling and Streaming Inference

# Diffusion Scheduling and Streaming Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vibevoice/modular/configuration_vibevoice_streaming.py](vibevoice/modular/configuration_vibevoice_streaming.py)
- [vibevoice/modular/modeling_vibevoice_streaming.py](vibevoice/modular/modeling_vibevoice_streaming.py)
- [vibevoice/modular/modeling_vibevoice_streaming_inference.py](vibevoice/modular/modeling_vibevoice_streaming_inference.py)
- [vibevoice/modular/streamer.py](vibevoice/modular/streamer.py)
- [vibevoice/schedule/__init__.py](vibevoice/schedule/__init__.py)
- [vibevoice/schedule/dpm_solver.py](vibevoice/schedule/dpm_solver.py)
- [vibevoice/schedule/timestep_sampler.py](vibevoice/schedule/timestep_sampler.py)

</details>



This page documents the diffusion scheduling components and streaming inference architecture used by the VibeVoice-Realtime model. It covers the mathematical solvers for the diffusion process, the timestep sampling strategies used during training, and the windowed generation loop that enables low-latency streaming audio synthesis.

## Diffusion Scheduling

VibeVoice utilizes a diffusion-based head to generate continuous speech tokens. The scheduling logic, responsible for managing the noise levels (betas) and solving the reverse diffusion process, is implemented in the `vibevoice/schedule/` directory.

### DPM-Solver++
The primary inference scheduler is the `DPMSolverMultistepScheduler` [vibevoice/schedule/dpm_solver.py:122-157](). It is a high-order solver for diffusion Ordinary Differential Equations (ODEs) designed to reduce the number of inference steps required for high-quality synthesis.

*   **Beta Schedules**: The scheduler supports multiple alpha-bar transformation types, including `cosine`, `exp`, `cauchy`, and `laplace` [vibevoice/schedule/dpm_solver.py:51-76]().
*   **Zero Terminal SNR**: It includes logic to rescale betas to ensure zero terminal Signal-to-Noise Ratio (SNR), which is critical for generating samples from pure noise [vibevoice/schedule/dpm_solver.py:87-120]().

### Timestep Samplers
During training, timesteps are sampled to determine the noise level applied to the speech latents. VibeVoice provides two sampling strategies:
1.  **UniformSampler**: Samples timesteps uniformly across the range `[0, num_train_timesteps)` [vibevoice/schedule/timestep_sampler.py:5-9]().
2.  **LogitNormalSampler**: Samples timesteps according to a logit-normal distribution, which can be tuned to focus training on specific noise regimes using parameters `m` (mean) and `s` (standard deviation) [vibevoice/schedule/timestep_sampler.py:11-18]().

| Entity | Role | Source |
| :--- | :--- | :--- |
| `DPMSolverMultistepScheduler` | High-order ODE solver for fast inference. | [vibevoice/schedule/dpm_solver.py:122]() |
| `betas_for_alpha_bar` | Computes beta schedule based on alpha_bar functions. | [vibevoice/schedule/dpm_solver.py:28]() |
| `UniformSampler` | Basic random timestep selection for training. | [vibevoice/schedule/timestep_sampler.py:5]() |
| `LogitNormalSampler` | Probabilistic timestep selection for training. | [vibevoice/schedule/timestep_sampler.py:11]() |

**Sources:** [vibevoice/schedule/dpm_solver.py:28-157](), [vibevoice/schedule/timestep_sampler.py:5-19]()

---

## Streaming Inference Architecture

The streaming synthesis capability is centered around the `VibeVoiceStreamingForConditionalGenerationInference` class, which manages an interleaved windowed generation loop.

### Interleaved Windowed Generation
To achieve low latency, the model generates speech in small temporal windows rather than processing the entire sequence at once.
*   **Window Sizes**: The architecture defines specific window sizes for text and speech tokens. `TTS_TEXT_WINDOW_SIZE` is set to 5, and `TTS_SPEECH_WINDOW_SIZE` is set to 6 [vibevoice/modular/modeling_vibevoice_streaming_inference.py:29-30]().
*   **Streaming Cache**: It utilizes `VibeVoiceTokenizerStreamingCache` to maintain state across chunks [vibevoice/modular/modeling_vibevoice_streaming_inference.py:16]().
*   **EOS Classification**: A `BinaryClassifier` (referred to as `tts_eos_classifier`) is used during inference to detect the end of a speech segment [vibevoice/modular/modeling_vibevoice_streaming_inference.py:171-172]().

### AudioStreamer and Buffer Management
The `AudioStreamer` class [vibevoice/modular/streamer.py:13]() manages the delivery of generated audio chunks to the consumer.

*   **Batch Support**: It maintains a list of `audio_queues`, one for each sample in a batch, allowing simultaneous streaming for multiple users [vibevoice/modular/streamer.py:38]().
*   **Async Support**: `AsyncAudioStreamer` extends the base streamer to provide non-blocking `put` operations using `asyncio.Queue`, suitable for FastAPI or WebSocket integrations [vibevoice/modular/streamer.py:150-175]().
*   **Iteration**: The `AudioBatchIterator` yields chunks for all active samples, sleeping briefly if no data is ready to avoid busy-waiting [vibevoice/modular/streamer.py:106-148]().

### Diagram: Streaming Data Flow
The following diagram illustrates how text tokens are processed through the streaming model to produce audio chunks.

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["VibeVoiceStreamingForConditionalGenerationInference"]
        B["VibeVoiceStreamingModel"]
        C["DPMSolverMultistepScheduler"]
        D["AudioStreamer"]
        E["VibeVoiceTokenizerStreamingCache"]
    end

    subgraph "Natural Language Space"
        Input["Text Input Stream"]
        Loop["Interleaved Windowed Loop"]
        Audio["PCM16 Audio Chunks"]
    end

    Input --> A
    A --> Loop
    Loop -- "Windowed Context" --> B
    B -- "Denoising Steps" --> C
    C -- "Speech Latents" --> E
    E -- "Decoded Audio" --> D
    D --> Audio

    style A stroke-width:2px
    style D stroke-width:2px
```
**Sources:** [vibevoice/modular/modeling_vibevoice_streaming_inference.py:29-176](), [vibevoice/modular/streamer.py:13-182]()

---

## Configuration and Compatibility

### VibeVoiceStreamingConfig
The streaming model is configured via `VibeVoiceStreamingConfig`, which uses a composition pattern to group sub-configs for the tokenizer, decoder (Qwen2), and diffusion head [vibevoice/modular/configuration_vibevoice_streaming.py:14-21]().

*   **TTS Backbone Layers**: The `tts_backbone_num_hidden_layers` parameter defines how many of the upper Transformer layers are dedicated to the joint text-speech encoding and diffusion process [vibevoice/modular/configuration_vibevoice_streaming.py:79-80]().
*   **DType Handling**: The `to_dict()` method is overridden to ensure `torch.dtype` objects are serialized as strings to prevent JSON errors [vibevoice/modular/configuration_vibevoice_streaming.py:93-100]().

### Transformers Compatibility Layer
Due to refactors in `transformers >= 4.57`, VibeVoice includes a compatibility layer to handle the KV cache system:
*   **MockCacheLayer**: Implements the `layers` interface expected by `DynamicCache` in newer library versions [vibevoice/modular/modeling_vibevoice_streaming_inference.py:38-81]().
*   **_ensure_cache_has_layers**: A helper function that injects the necessary attributes into the cache object [vibevoice/modular/modeling_vibevoice_streaming_inference.py:83-114]().

### Diagram: Component Interaction
This diagram maps the internal components of the `VibeVoiceStreamingModel` to their functional roles.

```mermaid
graph LR
    subgraph "VibeVoiceStreamingModel [vibevoice/modular/modeling_vibevoice_streaming.py:94]"
        LM["language_model (Lower Layers)"]
        TTS_LM["tts_language_model (Upper Layers)"]
        PH["prediction_head (Diffusion)"]
        AC["acoustic_connector"]
        NS["noise_scheduler"]
    end

    subgraph "Processing Stages"
        T[Text Encoding]
        S[Speech Latent Projection]
        D[Diffusion Denoising]
    end

    T --> LM
    LM --> TTS_LM
    S --> AC
    AC --> TTS_LM
    TTS_LM --> PH
    PH -- "Iterative Solve" --> NS
```
**Sources:** [vibevoice/modular/configuration_vibevoice_streaming.py:14-100](), [vibevoice/modular/modeling_vibevoice_streaming.py:94-140](), [vibevoice/modular/modeling_vibevoice_streaming_inference.py:38-114]()

---

# Page: Limitations and Best Practices

# Limitations and Best Practices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Figures/MOS-preference.png](Figures/MOS-preference.png)
- [Figures/VibeVoice-TTS-results.jpg](Figures/VibeVoice-TTS-results.jpg)
- [Figures/VibeVoice.jpg](Figures/VibeVoice.jpg)
- [Figures/VibeVoice_logo.png](Figures/VibeVoice_logo.png)
- [Figures/VibeVoice_logo_white.png](Figures/VibeVoice_logo_white.png)
- [LICENSE](LICENSE)
- [SECURITY.md](SECURITY.md)
- [docs/vibevoice-tts.md](docs/vibevoice-tts.md)

</details>



This page documents the known limitations, constraints, and recommended practices for working with VibeVoice. It provides guidance on system boundaries, performance tuning, and responsible AI operation. VibeVoice is a research framework, and understanding these constraints is essential for safe and performant deployment.

For detailed technical tuning, see [Performance Optimization](#7.1). For ethical considerations and Microsoft's AI principles, see [Responsible AI Guidelines](#7.2).

---

## Overview

VibeVoice operates with specific technical and operational boundaries. These limitations are categorized into:

1.  **Technical Constraints**: Input/output restrictions, context window limits (64K for ASR, 8K for Realtime TTS), and hardware requirements.
2.  **Safety and Ethics**: Risks associated with voice synthesis, deepfakes, and the removal of the VibeVoice-TTS code to prevent misuse [docs/vibevoice-tts.md:88-89]().
3.  **Performance Boundaries**: Latency targets for VibeVoice-Realtime (~200ms) and throughput scaling for VibeVoice-ASR via vLLM.
4.  **Emergent Behavior**: Unstable cross-lingual transfer and spontaneous generation of background music or singing [docs/vibevoice-tts.md:114-115](), [docs/vibevoice-tts.md:128-129]().

**Sources**: [docs/vibevoice-tts.md:24-28](), [docs/vibevoice-tts.md:88-89](), [docs/vibevoice-tts.md:114-136](), [CONTRIBUTING.md:3-5]()

---

## System Constraints and Entity Mapping

The following diagram bridges the high-level limitation categories to the specific code entities responsible for managing or enforcing them.

### Diagram: Limitation Mapping to Code Entities
```mermaid
graph TB
    subgraph "Limitation Categories"
        InputLimits["Input Constraints<br/>(Length & Content)"]
        AudioLimits["Audio Processing Limits<br/>(Sample Rate & Formats)"]
        LangLimits["Language & Stability Support"]
        SafetyLimits["Safety & Ethics"]
    end
    
    subgraph "Code Entities (Natural Language Space to Code Space)"
        VProcessor["VibeVoiceTokenizerProcessor<br/>vibevoice/vibevoice_tokenizer_processor.py"]
        ASRInfer["VibeVoiceASRInference<br/>inference_asr.py"]
        RealtimeInfer["StreamingTTSService<br/>demo/vibevoice_realtime_demo.py"]
        VConfig["VibeVoiceConfig<br/>vibevoice/configuration_vibevoice.py"]
        RAI["Responsible AI Principles<br/>CONTRIBUTING.md"]
    end

    InputLimits --> VConfig
    InputLimits --> ASRInfer
    
    AudioLimits --> VProcessor
    
    LangLimits --> RealtimeInfer
    LangLimits --> ASRInfer
    
    SafetyLimits --> RAI
```
**Sources**: [vibevoice/vibevoice_tokenizer_processor.py:11-15](), [inference_asr.py:15-30](), [demo/vibevoice_realtime_demo.py:17](), [CONTRIBUTING.md:3-5](), [vibevoice/configuration_vibevoice.py:10-25]()

---

## Technical Limitations

### Input and Context Constraints
VibeVoice models utilize a context-heavy architecture, but they have fixed upper bounds:

| Model Variant | Max Context / Duration | Key Constraint | Code Reference |
| :--- | :--- | :--- | :--- |
| **VibeVoice-ASR** | 60 Minutes / 64K Tokens | Single-pass limit for coherence | [docs/vibevoice-tts.md:15-17]() |
| **VibeVoice-Realtime** | ~10 Minutes / 8K Tokens | Windowed generation design | [docs/vibevoice-tts.md:15-20]() |
| **VibeVoice-TTS** | 90 Minutes | **Code Removed** for safety | [docs/vibevoice-tts.md:88-89]() |

### Audio Specifications
The system is hardcoded to specific audio characteristics to ensure compatibility with the continuous speech tokenizers (7.5 Hz) [docs/vibevoice-tts.md:41]().

*   **Sample Rate**: All models expect or produce 24kHz audio [vibevoice/vibevoice_tokenizer_processor.py:21]().
*   **Format**: Primarily PCM16 for streaming and WAV for batch processing.
*   **Content**: Background music or sounds are spontaneous and content-aware; clean voice prompts are recommended if BGM is undesired [docs/vibevoice-tts.md:115-119]().

**Sources**: [docs/vibevoice-tts.md:41-42](), [docs/vibevoice-tts.md:114-123](), [vibevoice/vibevoice_tokenizer_processor.py:21-25]()

---

## Performance and Hardware Best Practices

To achieve the intended performance (e.g., ~200ms latency for Realtime TTS), users must follow specific hardware and software configurations.

### Hardware-to-Code Mapping
```mermaid
graph LR
    subgraph "Hardware Environment"
        GPU["NVIDIA GPU<br/>(T4/A100/H100)"]
        CPU["Multicore CPU"]
    end

    subgraph "Optimization Controls"
        VLLM["vLLM Engine<br/>--gpu-memory-utilization"]
        FFMPEG["VIBEVOICE_FFMPEG_MAX_CONCURRENCY"]
        PYTORCH["PYTORCH_ALLOC_CONF<br/>expandable_segments:True"]
    end

    GPU --> VLLM
    GPU --> PYTORCH
    CPU --> FFMPEG
    
    VLLM --> ASR["VibeVoice-ASR High Throughput"]
    FFMPEG --> AudioLoad["Audio Loading / Preprocessing"]
```
**Sources**: [vibevoice/vibevoice_tokenizer_processor.py:150-160](), [CONTRIBUTING.md:11-12]()

### Best Practices for Stability
1.  **Chinese Synthesis**: Use English punctuation (commas/periods) for Chinese text to improve stability [docs/vibevoice-tts.md:101-103]().
2.  **Speech Rate**: If generated voice is too fast, chunk text into multiple turns with the same speaker label [docs/vibevoice-tts.md:105]().
3.  **Concurrency Control**: Manage CPU load during audio preprocessing using the `VIBEVOICE_FFMPEG_MAX_CONCURRENCY` environment variable.
4.  **Code Quality**: Adhere to **code minimalism** and **functional purity** when contributing to ensure the research-oriented codebase remains readable [CONTRIBUTING.md:4-5]().

For detailed tuning, see [Performance Optimization](#7.1).

---

## Responsible AI and Ethics

Microsoft has taken specific steps to ensure VibeVoice is used ethically. This includes the removal of the VibeVoice-TTS-1.5B synthesis code from the public repository to mitigate the risk of unauthorized voice cloning and deepfakes [docs/vibevoice-tts.md:88-89]().

### Best Practices for Safe Operation
*   **Transparency**: Always disclose when audio has been generated or transcribed by AI.
*   **Security**: Report any discovered vulnerabilities through the official Microsoft Security portal rather than public GitHub issues [SECURITY.md:8-12]().
*   **Licensing**: Adhere to the MIT License terms, which provide the software "as is" without warranty [LICENSE:15-17]().
*   **AI-Generated Code**: Exercise caution with LLM-generated code; all contributions must undergo rigorous human verification to eliminate redundant logic [CONTRIBUTING.md:31-33]().

For more details, see [Responsible AI Guidelines](#7.2).

---

## Child Pages
- [Performance Optimization](#7.1) — Technical guidance on vLLM parameters, memory management, and latency reduction.
- [Responsible AI Guidelines](#7.2) — Detailed documentation on Microsoft's safety stance, license terms, and contribution principles.

**Sources**: [docs/vibevoice-tts.md:88-89](), [LICENSE:1-21](), [SECURITY.md:1-14](), [CONTRIBUTING.md:1-43]()

---

# Page: Performance Optimization

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/vibevoice-vllm-asr-streaming.md](docs/vibevoice-vllm-asr-streaming.md)
- [docs/vibevoice-vllm-asr.md](docs/vibevoice-vllm-asr.md)
- [vllm_plugin/scripts/start_server.py](vllm_plugin/scripts/start_server.py)
- [vllm_plugin/scripts/start_streaming_server.py](vllm_plugin/scripts/start_streaming_server.py)
- [vllm_plugin/tests/test_api.py](vllm_plugin/tests/test_api.py)
- [vllm_plugin/tests/test_api_auto_recover.py](vllm_plugin/tests/test_api_auto_recover.py)

</details>



This document provides practical tuning guidance for optimizing VibeVoice performance across ASR and TTS tasks. It covers vLLM deployment parameters, environment-level memory management, audio processing concurrency, and auto-recovery strategies for long-form audio transcription.

## vLLM ASR Deployment Tuning

When deploying VibeVoice-ASR using the vLLM engine, performance is primarily governed by GPU memory management and batching configurations. The `vllm_plugin` registers the `VibeVoiceForCausalLM` architecture to leverage vLLM's continuous batching and PagedAttention.

### Key vLLM Parameters

The `start_server.py` and `start_streaming_server.py` scripts provide high-level interfaces to tune these parameters. [vllm_plugin/scripts/start_server.py:87-109](), [vllm_plugin/scripts/start_streaming_server.py:88-115]()

| Parameter | Flag | Description | Trade-off |
|-----------|------|-------------|-----------|
| **GPU Memory Utilization** | `--gpu-memory-utilization` | Fraction of GPU memory to reserve for the KV cache. Default is `0.8` (non-streaming) or `0.85` (streaming). [vllm_plugin/scripts/start_server.py:101](), [vllm_plugin/scripts/start_streaming_server.py:93]() | Higher values (e.g., `0.9`) allow larger batches but increase OOM risk if system processes need memory. [docs/vibevoice-vllm-asr.md:164]() |
| **Max Number of Sequences** | `--max-num-seqs` | Maximum number of concurrent requests in a batch. Default is `64`. [vllm_plugin/scripts/start_server.py:99]() | Increasing this improves throughput but requires more KV cache memory. [docs/vibevoice-vllm-asr.md:165]() |
| **Max Model Length** | `--max-model-len` | Maximum context window (tokens). VibeVoice-ASR supports up to `65536`. [vllm_plugin/scripts/start_server.py:100]() | Reducing this (e.g., to `32768`) frees significant GPU memory for higher concurrency. [docs/vibevoice-vllm-asr.md:175]() |
| **MM Processor Cache** | `--mm-processor-cache-gb` | Size of the multi-modal processor cache for streaming audio features. [vllm_plugin/scripts/start_streaming_server.py:92]() | Essential for streaming ASR to maintain session state without re-encoding audio features. [vllm_plugin/scripts/start_streaming_server.py:113]() |

### Multi-GPU Scaling Strategies

VibeVoice supports two scaling modes via the launcher script:

1.  **Data Parallel (DP)**: Runs independent model replicas, one per GPU. This is recommended for scaling throughput as it avoids the HTTP bottleneck of a single process by using an Nginx reverse proxy to load balance between multiple vLLM instances. [docs/vibevoice-vllm-asr.md:48-52]()
2.  **Tensor Parallel (TP)**: Splits a single model across multiple GPUs. This is necessary if a single GPU has insufficient memory to hold the model weights and KV cache for the desired context length. [docs/vibevoice-vllm-asr.md:82-85]()

**Note for Streaming ASR**: Data Parallel (`--dp`) is not supported for the streaming server because session audio lives in a specific replica's prefix cache. To scale streaming throughput, run multiple servers on different ports and route **whole sessions** to specific instances. [docs/vibevoice-vllm-asr-streaming.md:60-63]()

**Sources:** [docs/vibevoice-vllm-asr.md:41-46](), [vllm_plugin/scripts/start_server.py:202-207](), [docs/vibevoice-vllm-asr-streaming.md:60-77]()

## System-Level Optimizations

### Memory Allocation (PYTORCH_ALLOC_CONF)

To prevent memory fragmentation and improve allocation speed in long-running ASR services, it is recommended to set `PYTORCH_ALLOC_CONF=expandable_segments:True`. This allows PyTorch to use a more flexible segment-based allocation strategy. [docs/vibevoice-vllm-asr.md:31](), [docs/vibevoice-vllm-asr.md:158]()

### FFmpeg Concurrency

VibeVoice uses FFmpeg for robust audio decoding across formats. The environment variable `VIBEVOICE_FFMPEG_MAX_CONCURRENCY` controls the maximum number of simultaneous FFmpeg processes. [docs/vibevoice-vllm-asr.md:157]()

- **Sizing Rule**: This should be tuned based on available CPU cores. A default of `64` is used, but for CPU-constrained environments, reducing this prevents context-switching overhead from slowing down the GPU-bound inference. [docs/vibevoice-vllm-asr.md:166]()

**Sources:** [docs/vibevoice-vllm-asr.md:73-74](), [docs/vibevoice-vllm-asr-streaming.md:32-33]()

## Auto-Recovery for Long Audio

Processing long audio (>30 minutes) can occasionally lead to the model entering repetition loops. The `test_api_auto_recover.py` script implements a client-side strategy to detect and recover from these states. [vllm_plugin/tests/test_api_auto_recover.py:8-18]()

### Repetition Detection Logic

The `RepetitionDetector` class monitors the streaming text for recurring patterns using substring matching and phrase frequency analysis. [vllm_plugin/tests/test_api_auto_recover.py:126-135]()

**Repetition Detection Data Flow**

```mermaid
graph TD
    "Chunk"["New Text Chunk"] --> "Detector"["RepetitionDetector.add_text()"]
    "Detector" --> "SubCheck"["Method 1: Substring Match<br/>(min_pattern_len=10)"]
    "Detector" --> "PhraseCheck"["Method 2: Phrase Match<br/>(2-5 words)"]
    "SubCheck" --> "Decision"{"Loop Detected?"}
    "PhraseCheck" --> "Decision"
    "Decision" -- "Yes" --> "Recovery"["Trigger Recovery Logic"]
    "Decision" -- "No" --> "Streaming"["Continue Normal Stream"]

    subgraph "Logic Entities"
        "Detector"
        "Recovery"
    end
```

### Recovery Strategy

When a loop is detected, the system performs the following steps:
1.  **Truncation**: The text is truncated back to the last valid segment boundary (marked by `},`). [vllm_plugin/tests/test_api_auto_recover.py:102-111]()
2.  **Retry with Randomness**: The request is retried starting from the last successful timestamp. To break the loop, the decoding parameters are shifted from greedy (temperature 0) to stochastic (temperature 0.2/0.3/0.4) with `top_p=0.95`. [vllm_plugin/tests/test_api_auto_recover.py:14-17]()

**Sources:** [vllm_plugin/tests/test_api_auto_recover.py:141-171](), [vllm_plugin/tests/test_api_auto_recover.py:173-197]()

## Attention Implementation Selection

VibeVoice supports two primary attention backends. The choice significantly impacts both speed and output quality.

| Implementation | Support | Recommendation |
|----------------|---------|----------------|
| `flash_attention_2` | CUDA (NVIDIA) | **Primary Choice**. Offers the best throughput and memory efficiency. |
| `sdpa` (Scaled Dot Product Attention) | MPS (Apple), CPU, Older GPUs | **Fallback**. Used automatically when Flash Attention is unavailable. |

**Attention Implementation Logic**

```mermaid
graph LR
    "Init"["Model Initialization"]
    "Flash"["attn_implementation='flash_attention_2'"]
    "SDPA"["attn_implementation='sdpa'"]
    "Error"["ImportError / Exception"]

    "Init" --> "Flash"
    "Flash" -- "Failure" --> "Error"
    "Error" --> "SDPA"

    subgraph "Code Entities"
        "Flash"
        "SDPA"
    end
```

**Sources:** [vllm_plugin/scripts/start_server.py:98](), [vllm_plugin/scripts/start_streaming_server.py:109]()

## Streaming ASR-Specific Tuning

Streaming ASR relies on **Prefix-Cached Sessions** to maintain low latency. Each chunk reuses the KV cache of previous chunks. [docs/vibevoice-vllm-asr-streaming.md:12]()

1.  **Prefix Caching**: Essential for keeping computational costs flat as a session grows. [docs/vibevoice-vllm-asr-streaming.md:12]()
2.  **Chunk Geometry**: The `ChunkGeometry` (chunk size and lookahead) is read directly from `preprocessor_config.json` to ensure the model runs at the geometry it was trained on. [vllm_plugin/scripts/start_streaming_server.py:80-85](), [vllm_plugin/scripts/start_streaming_server.py:140-142]()
3.  **Tokenizer Layout**: Streaming models require a specific tokenizer layout containing the `<|text_chunk_end|>` token (ID 151665). The `generate_streaming_tokenizer` function ensures this token is preserved. [vllm_plugin/scripts/start_streaming_server.py:52-60]()

**Sources:** [docs/vibevoice-vllm-asr-streaming.md:11-15](), [vllm_plugin/scripts/start_streaming_server.py:52-70]()

## Summary of Optimization Best Practices

| Task | Optimization | File Reference |
| :--- | :--- | :--- |
| **ASR Throughput** | Use `--dp N` for multi-GPU load balancing | [vllm_plugin/scripts/start_server.py:202]() |
| **ASR Latency** | Enable `--enable-chunked-prefill` in vLLM | [vllm_plugin/scripts/start_server.py:103]() |
| **Streaming ASR** | Tune `--mm-processor-cache-gb` for session state | [vllm_plugin/scripts/start_streaming_server.py:113]() |
| **Long Audio** | Use `RepetitionDetector` for auto-retry | [vllm_plugin/tests/test_api_auto_recover.py:126]() |
| **Memory Stability** | Set `expandable_segments:True` | [docs/vibevoice-vllm-asr.md:31]() |

**Sources:** [docs/vibevoice-vllm-asr.md:162-167](), [vllm_plugin/scripts/start_server.py:87-109]()

---

# Page: Responsible AI Guidelines

# Responsible AI Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Figures/MOS-preference.png](Figures/MOS-preference.png)
- [Figures/VibeVoice-TTS-results.jpg](Figures/VibeVoice-TTS-results.jpg)
- [Figures/VibeVoice.jpg](Figures/VibeVoice.jpg)
- [Figures/VibeVoice_logo.png](Figures/VibeVoice_logo.png)
- [Figures/VibeVoice_logo_white.png](Figures/VibeVoice_logo_white.png)
- [LICENSE](LICENSE)
- [SECURITY.md](SECURITY.md)
- [docs/vibevoice-tts.md](docs/vibevoice-tts.md)

</details>



## Purpose and Scope

This document outlines Microsoft's responsible AI stance for the VibeVoice project. It details the proactive measures taken to prevent misuse, the inherent risks of voice synthesis technology, and the legal and ethical frameworks governing the use of this codebase. VibeVoice is provided as a research framework under the MIT license, emphasizing code minimalism and functional purity to facilitate academic transparency while maintaining strict safety standards.

**Sources:** [docs/vibevoice-tts.md:89-89](), [CONTRIBUTING.md:1-5]()

---

## Microsoft's Responsible AI Stance

Microsoft is committed to the development of AI based on principles that put people first. Because responsible use of AI is a guiding principle, the project maintains a strict policy regarding the distribution of synthesis capabilities that could be leveraged for harm.

### Removal of VibeVoice-TTS Code
The VibeVoice-TTS code has been removed from the repository to mitigate the risk of widespread misuse [docs/vibevoice-tts.md:89-89](). While the model weights for VibeVoice-1.5B remain available on Hugging Face for transparency and research purposes [docs/vibevoice-tts.md:9-10](), the functional inference and training scripts for the long-form TTS variant are disabled. This action was taken to prevent the tool from being used in ways inconsistent with its academic research intent.

**Sources:** [docs/vibevoice-tts.md:3-6](), [docs/vibevoice-tts.md:89-89]()

### Known Misuse Risks
Voice synthesis models, particularly those capable of long-form generation (up to 90 minutes) and multi-speaker support (up to 4 speakers) like VibeVoice-TTS [docs/vibevoice-tts.md:6-7](), carry significant risks if deployed without safeguards:
*   **Identity Impersonation:** Creating "deepfake" audio that mimics specific individuals without consent, leveraging the model's ability to maintain speaker consistency [docs/vibevoice-tts.md:25-25]().
*   **Social Engineering:** Using synthetic voices to bypass voice-based authentication or conduct phishing.
*   **Disinformation:** Generating fraudulent audio evidence to spread false narratives.
*   **Automated Harassment:** Using streaming TTS to generate high volumes of toxic or harassing content.

**Sources:** [docs/vibevoice-tts.md:6-34](), [docs/vibevoice-tts.md:137-138]()

---

## Vulnerability Reporting and Security

Microsoft takes the security of its source code repositories seriously. Users and researchers who discover security vulnerabilities or potential for systemic misuse should not report them through public GitHub issues [SECURITY.md:8-9]().

### SECURITY.md Process
All security-related concerns must be reported following the official Microsoft security policy. This ensures that vulnerabilities are triaged and addressed by the appropriate security response teams before details are made public. Reporting information can be found at [https://aka.ms/SECURITY.md](https://aka.ms/SECURITY.md) [SECURITY.md:10-12]().

**Sources:** [SECURITY.md:3-12]()

---

## Licensing and Terms of Use

The VibeVoice codebase is released under the **MIT License** [LICENSE:1-1](). This permissive license allows for wide academic and commercial use, but it includes critical disclaimers regarding liability and warranty.

### MIT License Terms
*   **No Warranty:** The software is provided "as is", without warranty of any kind, express or implied [LICENSE:15-16]().
*   **Limitation of Liability:** In no event shall the authors or copyright holders (Microsoft) be liable for any claim, damages, or other liability arising from the use of the software [LICENSE:17-21]().
*   **Permission:** Users are granted the right to use, copy, modify, and merge the software, provided the original copyright notice and permission notice are included in all copies [LICENSE:5-13]().

**Sources:** [LICENSE:1-21]()

---

## Contribution Principles

The `CONTRIBUTING.md` file defines the technical and ethical boundaries for community involvement. These principles are designed to keep the project focused on its research goals and prevent the introduction of "bloat" that could obscure safety-critical logic.

### Core Principles
1.  **Code Minimalism:** Code must be concise, clear, and minimal [CONTRIBUTING.md:11-12]().
2.  **High Readability:** VibeVoice's documentation and code serve a global research community; changes must be succinct and accurate [CONTRIBUTING.md:37-39]().
3.  **Functional Purity:** Avoidance of over-engineering, unnecessary encapsulation, or excessive abstraction [CONTRIBUTING.md:16-18]().

### Review Policy for AI-Generated Code
To ensure safety and correctness, the project maintains a cautious stance toward Large Language Model (LLM) generated code. PRs containing large chunks of AI-generated code will be rejected unless they have undergone rigorous human cleaning and verification to eliminate redundant logic and subtle defects [CONTRIBUTING.md:31-33]().

**Sources:** [CONTRIBUTING.md:3-5](), [CONTRIBUTING.md:11-12](), [CONTRIBUTING.md:16-19](), [CONTRIBUTING.md:31-33]()

---

## Technical Safeguards and Data Flow

The architecture of VibeVoice models includes specific components that mediate the relationship between user input and audio output.

### Responsible AI Data Flow Diagram

The following diagram illustrates the relationship between the technical architecture and the governing responsible AI principles.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserText["User Text Input"]
        UserAudio["User Audio Input"]
        MisuseRisk["Misuse Risk (Deepfakes/Phishing)"]
    end

    subgraph "Code Entity Space"
        Processor["VibeVoiceTokenizerProcessor"]
        QwenBackbone["Qwen2.5 LLM Backbone"]
        DiffHead["Diffusion Head"]
        AcousticTok["Acoustic Tokenizer"]
        SemanticTok["Semantic Tokenizer"]
    end

    subgraph "Safeguard & Legal Layer"
        MIT["MIT License (LICENSE)"]
        RAI["RAI Stance (vibevoice-tts.md)"]
        Minimalism["Minimalism (CONTRIBUTING.md)"]
        SecurityProc["Security Policy (SECURITY.md)"]
    end

    UserText --> Processor
    UserAudio --> Processor
    Processor --> QwenBackbone
    QwenBackbone --> AcousticTok
    QwenBackbone --> SemanticTok
    AcousticTok --> DiffHead
    SemanticTok --> DiffHead
    
    RAI -.->|"Removed TTS Code"| DiffHead
    Minimalism -.->|"Governs"| QwenBackbone
    MIT -.->|"Limits Liability"| MisuseRisk
    SecurityProc -.->|"Reports Vulnerabilities"| CodeEntitySpace

    style Safeguard & Legal Layer stroke-dasharray: 5 5
```

**Sources:** [docs/vibevoice-tts.md:38-42](), [CONTRIBUTING.md:3-5](), [LICENSE:15-21](), [SECURITY.md:8-12]()

### System Entity Mapping

This table bridges the conceptual responsible AI guidelines to specific code entities within the repository.

| Conceptual Guideline | Code Entity / File | Implementation Role |
| :--- | :--- | :--- |
| **Functional Purity** | `CONTRIBUTING.md` | Defines the standard for rejecting over-engineered PRs [CONTRIBUTING.md:16-18](). |
| **Minimalism** | `CONTRIBUTING.md` | Ensures code remains auditable for safety defects [CONTRIBUTING.md:11-12](). |
| **ASR Integrity** | `VibeVoice-ASR` | Facilitates "Rich Transcription" (Who/When/What) for transparency [docs/vibevoice-tts.md:6-7](). |
| **Security Reporting** | `SECURITY.md` | Redirects public issue reporting to secure channels [SECURITY.md:8-12](). |
| **Legal Protection** | `LICENSE` | Provides the MIT framework for user responsibility [LICENSE:1-21](). |

**Sources:** [CONTRIBUTING.md:11-19](), [SECURITY.md:8-12](), [LICENSE:1-21]()

---

## Summary Checklist for Researchers

Researchers using VibeVoice should adhere to the following checklist to ensure alignment with Microsoft's Responsible AI stance:

1.  **Read the LICENSE:** Understand that you assume all liability for the outputs generated by the models [LICENSE:15-21]().
2.  **Verify Content:** Ensure that any audio synthesized or transcribed is used for legitimate research purposes.
3.  **Respect Privacy:** Do not use the ASR capabilities to process audio of individuals without their explicit consent.
4.  **Adhere to Principles:** If contributing back to the repository, ensure your code follows the **Minimalism First** principle to maintain system transparency [CONTRIBUTING.md:11-12]().
5.  **Report Securely:** Use [https://aka.ms/SECURITY.md](https://aka.ms/SECURITY.md) for any vulnerability disclosures [SECURITY.md:10-12]().

**Sources:** [LICENSE:15-21](), [CONTRIBUTING.md:11-12](), [SECURITY.md:10-12]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demo/web/index.html](demo/web/index.html)
- [docs/vibevoice-asr-streaming.md](docs/vibevoice-asr-streaming.md)
- [docs/vibevoice-vllm-asr-streaming.md](docs/vibevoice-vllm-asr-streaming.md)
- [vibevoice/modular/modeling_vibevoice_asr.py](vibevoice/modular/modeling_vibevoice_asr.py)
- [vibevoice/modular/modular_vibevoice_text_tokenizer.py](vibevoice/modular/modular_vibevoice_text_tokenizer.py)
- [vibevoice/processor/vibevoice_asr_processor.py](vibevoice/processor/vibevoice_asr_processor.py)
- [vllm_plugin/model.py](vllm_plugin/model.py)
- [vllm_plugin/scripts/start_streaming_server.py](vllm_plugin/scripts/start_streaming_server.py)

</details>



This page defines codebase-specific terms, jargon, and domain concepts used across the VibeVoice project. It covers the shared architectural foundation and the specific implementations for the ASR, TTS, and Realtime model variants, including the new streaming capabilities.

## Core Domain Concepts

### Continuous Speech Tokenizers
VibeVoice utilizes continuous speech tokenizers rather than discrete ones. These operate at an ultra-low frame rate of **7.5 Hz** [README.md:55-58]().
*   **Acoustic Tokenizer**: Captures high-fidelity acoustic details. Defined in `VibeVoiceAcousticTokenizerModel` [vllm_plugin/model.py:124-124]().
*   **Semantic Tokenizer**: Captures linguistic and semantic content. Defined in `VibeVoiceSemanticTokenizerModel` [vllm_plugin/model.py:125-125]().

### Next-Token Diffusion
A framework that leverages a Large Language Model (LLM) to understand context and a diffusion head to generate acoustic details [README.md:55-58](). In VibeVoice-Realtime, this uses specialized schedulers for efficient inference [vibevoice/modular/modeling_vibevoice_streaming_inference.py:18-18]().

### SpeechConnector
A projection layer that maps speech features from the tokenizer space to the hidden dimension of the language model backbone [vllm_plugin/model.py:135-140]().
*   **Implementation**: Consists of a linear layer (`fc1`), followed by `LlamaRMSNorm`, and a second linear layer (`fc2`) [vllm_plugin/model.py:141-150]().

### Rich Transcription
A specific ASR output format that combines three elements: **Who** (Speaker Diarization), **When** (Timestamps), and **What** (Content) [README.md:35-36]().

---

## Codebase Terminology

| Term | Description | Code Pointer |
| :--- | :--- | :--- |
| **Composition Config** | A configuration pattern where a main config (e.g., `VibeVoiceConfig`) contains instances of sub-configs for tokenizers and heads. | [vibevoice/modular/configuration_vibevoice.py:129-132]() |
| **Customized Hotwords** | User-provided terms (names, technical jargon) used to bias the ASR process for higher accuracy. | [docs/vibevoice-asr-streaming.md:49-50]() |
| **Streaming Cache** | A specialized cache for audio tokenization to support long-form processing without re-encoding previous chunks. | [vllm_plugin/model.py:126-126]() |
| **ChunkGeometry** | Defines the `chunk_len` and `lookahead_len` for streaming ASR, determining how many audio frames are processed in one step. | [vllm_plugin/scripts/start_streaming_server.py:36-36]() |
| **Prefix-Cached Sessions** | A vLLM-based optimization where each chunk reuses the KV cache of previous chunks in a session to keep computational costs flat. | [docs/vibevoice-vllm-asr-streaming.md:12-12]() |
| **text_chunk_end** | A special token (`<|text_chunk_end|>`) used in streaming ASR to signal the end of a transcription segment for a specific audio chunk. | [vllm_plugin/scripts/start_streaming_server.py:63-63]() |

---

## Architectural Diagrams

### Natural Language to Code Entity Mapping: ASR Path
This diagram bridges the conceptual "Speech-to-Text" flow with the specific classes and files implementing the ASR pipeline.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["Audio Input (WAV/MP3)"]
        B["Rich Transcription Output"]
    end

    subgraph "Code Entity Space"
        C["load_audio_use_ffmpeg"]
        D["VibeVoiceASRProcessor"]
        E["VibeVoiceASRForConditionalGeneration"]
        F["VibeVoiceTextTokenizer"]
    end

    A -->|"FFmpeg Decoding"| C
    C -->|"Preprocessing"| D
    D -->|"Forward Pass"| E
    E -->|"Decoding Tokens"| F
    F --> B

    style C stroke-dasharray: 5 5
    style F stroke-dasharray: 5 5
```
**Sources:** [vllm_plugin/model.py:23-46](), [vibevoice/processor/vibevoice_asr_processor.py:45-60](), [vibevoice/modular/modeling_vibevoice_asr.py:154-158](), [vibevoice/modular/modular_vibevoice_text_tokenizer.py:12-14]()

### Natural Language to Code Entity Mapping: Streaming ASR Pipeline
This diagram maps the streaming concepts to the specific implementation components used in the FastAPI demo and vLLM plugin.

```mermaid
graph LR
    subgraph "Natural Language Concepts"
        Audio["Live Audio Stream"]
        Transcript["Real-time Transcript"]
    end

    subgraph "Code Entity Space"
        WS["/v1/stream (WebSocket)"]
        CG["ChunkGeometry"]
        VSP["VibeVoiceASRProcessor"]
        TCE["text_chunk_end token"]
    end

    Audio --> WS
    WS --> CG
    CG --> VSP
    VSP --> TCE
    TCE --> Transcript
```
**Sources:** [docs/vibevoice-vllm-asr-streaming.md:11-13](), [vllm_plugin/scripts/start_streaming_server.py:80-84](), [vibevoice/processor/vibevoice_asr_processor.py:153-158]()

---

## Model Variants Comparison

| Variant | Backbone | Parameters | Purpose | Tokenizers Used |
| :--- | :--- | :--- | :--- | :--- |
| **VibeVoice-ASR-7B** | Qwen2.5-7B | 7B | Long-form (60m) ASR + Diarization | Acoustic & Semantic |
| **VibeVoice-ASR-Streaming** | Qwen2.5-7B | 7B | Real-time Streaming Transcription | Acoustic & Semantic |
| **VibeVoice-TTS-1.5B** | Qwen2.5-1.5B | 1.5B | Long-form Multi-speaker Synthesis | Acoustic & Semantic |
| **VibeVoice-Realtime-0.5B**| Qwen2.5-0.5B | 0.5B | Low-latency (~200ms) Streaming TTS | Acoustic Only |

**Sources:** [README.md:65-71](), [docs/vibevoice-asr-streaming.md:3-6](), [vibevoice/processor/vibevoice_asr_processor.py:160-162]()

---

## Infrastructure and Utilities

### FFmpeg Integration
VibeVoice strictly uses FFmpeg for audio decoding to ensure consistency across formats [vllm_plugin/model.py:19-20]().
*   **VIBEVOICE_FFMPEG_MAX_CONCURRENCY**: An environment variable used to limit concurrent FFmpeg processes to prevent CPU exhaustion [docs/vibevoice-vllm-asr-streaming.md:32-32]().
*   **Implementation**: `load_audio_bytes_use_ffmpeg` handles stdin-pipe decoding for memory efficiency [vllm_plugin/model.py:26-35]().

### vLLM Plugin Registration
The project integrates with vLLM via a native multimodal registry integration for speech-to-text inference [vllm_plugin/model.py:2-5]().
*   **Server Entry Point**: `start_streaming_server.py` launches the `vllm_plugin.asr_streaming_server` which adds WebSocket support for live audio [vllm_plugin/scripts/start_streaming_server.py:13-17]().

### Configuration Hierarchy
The configuration uses a composition pattern where `VibeVoiceASRConfig` (or similar) acts as a container for component configs [vibevoice/modular/modeling_vibevoice_asr.py:32-33]().
*   **Pre-processor Config**: `preprocessor_config.json` stores critical parameters like `speech_tok_compress_ratio` and `target_sample_rate` [vibevoice/processor/vibevoice_asr_processor.py:128-150]().
*   **Tokenizer Management**: `_ships_tokenizer` checks if a checkpoint carries its own `tokenizer_config.json` to avoid vocabulary mismatches with base LLMs [vibevoice/processor/vibevoice_asr_processor.py:30-42]().

**Sources:** [vllm_plugin/model.py:2-46](), [vibevoice/processor/vibevoice_asr_processor.py:1-170](), [vllm_plugin/scripts/start_streaming_server.py:1-40]()