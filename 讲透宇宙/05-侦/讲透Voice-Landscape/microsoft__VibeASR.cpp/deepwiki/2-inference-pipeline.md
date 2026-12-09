<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/VibeASR.cpp · page 2 Inference Pipeline · fetched 2026-12-09 -->

# Inference Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/asr_infer.cpp](demo/asr_infer.cpp)
- [src/asr_server.cpp](src/asr_server.cpp)
- [src/vae.cpp](src/vae.cpp)

</details>



The VibeASR.cpp inference pipeline is a multimodal system that transforms raw audio waveforms into text by bridging a Variational Autoencoder (VAE) and a Large Language Model (LM). The pipeline is designed for high efficiency on commodity CPUs, utilizing a heterogeneous quantization strategy where the VAE operates with `I8_S` (signed 8-bit integer) precision and the LM utilizes `I2_S` (2-bit BitNet) weights.

### End-to-End Flow

The pipeline follows a multi-stage process to align audio features with the language model's embedding space:

1.  **Audio Pre-processing**: Loading and resampling of WAV files to 24kHz [demo/asr_infer.cpp:171-175]().
2.  **Dual-Path VAE Encoding**: Simultaneous extraction of acoustic and semantic features using the `AudioVAEEncoder` [src/vae.cpp:240-246]().
3.  **Prompt Construction**: Building a multimodal sequence including text tokens (system prompts, context) and speech placeholders [demo/asr_infer.cpp:244-248]().
4.  **Segmented Prefill**: Injecting VAE embeddings directly into the LM's KV-cache via a specialized prefill mechanism that handles text and speech segments separately [demo/asr_infer.cpp:273-280]().
5.  **Autoregressive Decoding**: Generating text tokens using a sampler chain until an end-of-sequence token is reached [demo/asr_infer.cpp:315-350]().

### Pipeline Architecture: Code to System Mapping

The following diagram illustrates the relationship between the high-level inference steps and the specific code entities responsible for them.

**Inference Flow and Code Entities**
```mermaid
graph TD
    subgraph AudioIO ["Audio Input (audio_io.h)"]
        A["load_wav()"] --> B["normalize_audio()"]
    end

    subgraph VAE_Encoder ["VAE Subsystem (vae.cpp)"]
        C["vae_encode_acoustic()"]
        D["vae_encode_semantic()"]
    end

    subgraph Bridge ["Multimodal Bridge (prompt_builder.h)"]
        E["build_prompt()"]
        F["build_speech_embeddings()"]
        G["prefill_segmented()"]
    end

    subgraph LM_Decoder ["LM Subsystem (llama.cpp / BitNet)"]
        H["llama_decode()"]
        I["llama_sample_token()"]
    end

    B --> C
    B --> D
    C --> F
    D --> F
    E --> G
    F --> G
    G --> H
    H --> I
    I -- "Autoregressive Loop" --> H
```
**Sources:** [src/vae.cpp:240-246](), [demo/asr_infer.cpp:171-350](), [src/asr_server.cpp:134-220]().

### Runtime Modes

VibeASR.cpp supports two primary runtime modes to cater to different deployment scenarios:

#### 1. Batch Inference (`asr_infer`)
The `asr_infer` binary is a standalone utility for processing individual audio files. It handles the entire lifecycle from model loading to final transcription in a single execution. It is primarily used for evaluation and offline processing.

For details, see [Batch Inference: asr_infer](#2.1).

#### 2. Streaming Server (`asr_stream_server`)
The `asr_stream_server` is a persistent process designed for integration with larger applications (like the Gradio web demo). It loads models into memory once and communicates via a specialized stdin/stdout protocol to process multiple audio chunks sequentially. This significantly reduces latency for subsequent requests by eliminating model reload time.

For details, see [Streaming Server: asr_stream_server](#2.2).

### Component Interaction

The pipeline coordinates between the VAE and LM using the `llama_context` and `vae_context_t` structures. The VAE output dimensions are retrieved dynamically to ensure the `build_speech_embeddings` function correctly aligns the features for the LM.

**Data Flow Architecture**
```mermaid
graph LR
    subgraph "Input Space"
        WAV["Audio Samples (float*)"]
    end

    subgraph "Feature Space (VAE)"
        AC["Acoustic Tensors"]
        SE["Semantic Tensors"]
    end

    subgraph "KV-Cache Space (LM)"
        TX1["Text Prefix Tokens"]
        SP["Speech Embeddings (Fused)"]
        TX2["Text Suffix Tokens"]
    end

    WAV --> AC
    WAV --> SE
    AC & SE --> SP
    TX1 --> TX2
    SP --> TX2
```
**Sources:** [demo/asr_infer.cpp:244-280](), [src/asr_server.cpp:152-185]().

### Child Pages
*   [Batch Inference: asr_infer](#2.1) — Detailed walkthrough of the standalone inference binary.
*   [Streaming Server: asr_stream_server](#2.2) — Documentation of the persistent server and its communication protocol.
*   [Gradio Web Demo](#2.3) — Overview of the Python-based web interface and chunked streaming logic.

---

