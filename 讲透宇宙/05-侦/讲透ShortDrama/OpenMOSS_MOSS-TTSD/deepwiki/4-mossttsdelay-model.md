<!-- source: DeepWiki mcp.deepwiki.com · repo OpenMOSS/MOSS-TTSD · page 4 MossTTSDelay Model · fetched 2026-11-12 -->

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

