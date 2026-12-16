<!-- source: DeepWiki mcp.deepwiki.com · repo Liquid4All/liquid-audio · page 8 Glossary · fetched 2026-11-26 -->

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