<!-- source: DeepWiki mcp.deepwiki.com · repo QwenAudio/CosyVoice · page 2 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cosyvoice/cli/cosyvoice.py](cosyvoice/cli/cosyvoice.py)
- [cosyvoice/cli/model.py](cosyvoice/cli/model.py)
- [cosyvoice/dataset/processor.py](cosyvoice/dataset/processor.py)
- [cosyvoice/utils/onnx.py](cosyvoice/utils/onnx.py)
- [examples/libritts/cosyvoice2/conf/cosyvoice2.yaml](examples/libritts/cosyvoice2/conf/cosyvoice2.yaml)
- [examples/libritts/cosyvoice3/conf/cosyvoice3.yaml](examples/libritts/cosyvoice3/conf/cosyvoice3.yaml)

</details>



The CosyVoice system implements a multi-stage neural pipeline designed for high-fidelity text-to-speech (TTS) and voice conversion (VC). The architecture transitions from linguistic and speaker representations to discrete speech tokens, then to acoustic features (Mel-spectrograms), and finally to raw audio waveforms.

## Pipeline Overview

The pipeline is orchestrated by the `CosyVoiceModel` class [cosyvoice/cli/model.py:29-63](), which manages the flow of data between three primary neural components:

1.  **LLM (Large Language Model):** Predicts discrete speech tokens from text and speaker embeddings.
2.  **Flow Matching:** Transforms speech tokens into continuous Mel-spectrogram features.
3.  **HiFiGAN Vocoder (HiFTNet):** Synthesizes the final waveform from Mel-spectrograms.

### System Data Flow

The following diagram illustrates the transformation of data from the `CosyVoiceFrontEnd` through the neural stages.

```mermaid
graph TD
    subgraph Frontend ["CosyVoiceFrontEnd [cosyvoice/cli/frontend.py]"]
        A["Input Text"] --> B["Text Normalization"]
        C["Reference Audio"] --> D["EmbeddingExtractor (CAM++)"]
        C --> E["SpeechTokenExtractor (Whisper)"]
    end

    subgraph NeuralPipeline ["CosyVoiceModel Pipeline [cosyvoice/cli/model.py]"]
        B & D & E --> F["LLM Stage (TransformerLM/Qwen2LM)"]
        F -- "Speech Tokens" --> G["Flow Matching Stage (CFM)"]
        G -- "Mel-spectrogram" --> H["Vocoder Stage (HiFTNet)"]
    end

    H --> I["Output Audio (PCM)"]

    style NeuralPipeline stroke-dasharray: 5 5
```
**Sources:** [cosyvoice/cli/model.py:29-63](), [cosyvoice/cli/cosyvoice.py:40-53](), [cosyvoice/cli/frontend.py:27-58]()

---

## Model Variants

CosyVoice has evolved through three major architectural iterations, primarily distinguished by the LLM backbone and the Flow Matching estimator.

| Version | LLM Backbone | Flow Estimator | Key Features |
| :--- | :--- | :--- | :--- |
| **CosyVoice1** | `TransformerLM` | `MaskedDiffWithXvec` | Initial release, standard Transformer-based LLM. |
| **CosyVoice2** | `Qwen2LM` | `CausalMaskedDiffWithXvec` | Qwen2-based LLM, improved streaming support. |
| **CosyVoice3** | `CosyVoice3LM` | `CausalMaskedDiffWithDiT` | Diffusion Transformer (DiT) estimator, FSQ tokenization. |

### Architectural Mapping

This diagram maps the high-level system components to their specific class implementations within the codebase.

```mermaid
graph LR
    subgraph "Model Logic"
        CV["CosyVoiceModel"]
    end

    subgraph "LLM Implementations"
        CV -- "llm" --> LLM1["TransformerLM"]
        CV -- "llm" --> LLM2["Qwen2LM"]
        CV -- "llm" --> LLM3["CosyVoice3LM"]
    end

    subgraph "Flow Implementations"
        CV -- "flow" --> F1["MaskedDiffWithXvec"]
        CV -- "flow" --> F2["CausalMaskedDiffWithXvec"]
        CV -- "flow" --> F3["CausalMaskedDiffWithDiT"]
    end

    subgraph "Vocoder Implementations"
        CV -- "hift" --> V1["HiFTGenerator"]
        CV -- "hift" --> V2["CausalHiFTGenerator"]
    end

    class LLM1,LLM2,LLM3,F1,F2,F3,V1,V2 internal
```
**Sources:** [cosyvoice/cli/model.py:22-22](), [examples/libritts/cosyvoice2/conf/cosyvoice2.yaml:23-88](), [examples/libritts/cosyvoice3/conf/cosyvoice3.yaml:23-101]()

---

## Subsystem Overviews

### Frontend & Preprocessing
The `CosyVoiceFrontEnd` handles text normalization, speaker embedding extraction using CAM++, and speech tokenization via Whisper-based ONNX models. It prepares the multi-modal input sequences required by the LLM.
For details, see [Frontend & Text/Audio Preprocessing](#2.1).

### LLM: Speech Token Generation
The LLM serves as the "brain" of the system, predicting speech tokens in an auto-regressive or bi-stream fashion. CosyVoice2 and 3 utilize Qwen2-based architectures and support Repetition Aware Sampling (RAS) to improve stability.
For details, see [LLM: Speech Token Generation](#2.2).

### Flow Matching: Acoustic Generation
The Flow Matching module uses Conditional Flow Matching (CFM) to bridge the gap between discrete tokens and continuous Mel-spectrograms. Versions 2 and 3 introduce causal mechanisms and Diffusion Transformers (DiT) to support low-latency streaming.
For details, see [Flow Matching: Acoustic Feature Generation](#2.3).

### HiFiGAN Vocoder: Waveform Synthesis
The `HiFTNet` vocoder is a source-filter based GAN that converts Mel-spectrograms into raw audio. It utilizes a harmonic-plus-noise source module and a causal generator for real-time performance.
For details, see [HiFiGAN Vocoder: Waveform Synthesis](#2.4).

### Transformer Building Blocks
Shared primitives such as `ConformerEncoder`, `UpsampleConformerEncoder`, and various attention mechanisms provide the foundation for all three stages of the pipeline.
For details, see [Transformer Building Blocks](#2.5).

### Tokenizer & Special Tokens
The system uses specialized tokenizers that handle a mix of linguistic text, phonetic tokens, and special audio event tokens (e.g., `[breath]`, `[laughter]`).
For details, see [Tokenizer & Special Tokens](#2.6).

---
**Sources:**
- [cosyvoice/cli/model.py:29-63]()
- [cosyvoice/cli/cosyvoice.py:27-63]()
- [examples/libritts/cosyvoice2/conf/cosyvoice2.yaml:1-112]()
- [examples/libritts/cosyvoice3/conf/cosyvoice3.yaml:1-120]()

---

