<!-- source: DeepWiki mcp.deepwiki.com · repo kyutai-labs/pocket-tts · page 5 Core Components · fetched 2026-11-19 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pocket_tts/models/mimi.py](pocket_tts/models/mimi.py)
- [pocket_tts/models/tts_model.py](pocket_tts/models/tts_model.py)
- [pocket_tts/modules/attention.py](pocket_tts/modules/attention.py)
- [pocket_tts/modules/transformer.py](pocket_tts/modules/transformer.py)

</details>



## Purpose and Scope

This page provides a high-level overview of the internal model architecture and processing pipelines that power Pocket TTS. It links out to detailed child pages for specific subsystems: latent sequence generation, the audio codec, streaming mechanisms, and text preprocessing.

For deeper technical details, see:
- [FlowLMModel](#5.1) — Latent sequence generation, conditioning, transformer architecture, and flow sampling.
- [MimiModel](#5.2) — Mimi audio codec, SEANet encoder/decoder, quantization, and dual-role prompt/latent handling.
- [Streaming Architecture](#5.3) — StreamingTransformer, StreamingMultiheadAttention, StreamingConv1d, KV cache, and state persistence.
- [Text Processing](#5.4) — Text preprocessing, sentence splitting, tokenization backends, and long inputs.

Sources: [pocket_tts/models/tts_model.py:84-127](), [pocket_tts/models/flow_lm.py](), [pocket_tts/models/mimi.py:18-101]()

## Component Overview

Pocket TTS relies on a dual-model design coordinated by `TTSModel` (`[pocket_tts/models/tts_model.py:84]()`), combining a flow-matching language model (`FlowLMModel`) with a neural audio codec (`MimiModel`). Text inputs are cleaned, tokenized, and fed into the FlowLM alongside a voice conditioning state to generate latent audio representations. These latents are subsequently decoded into PCM audio waveforms by the Mimi decoder.

| Component | Code Location | Primary Role |
|-----------|---------------|--------------|
| `TTSModel` | [pocket_tts/models/tts_model.py:84]() | Orchestrates text conditioning, auto-regressive generation, and decoding workers. |
| `FlowLMModel` | [pocket_tts/models/flow_lm.py]() | Generates discrete or continuous latent sequences conditioned on text and voice prompts. |
| `MimiModel` | [pocket_tts/models/mimi.py:18]() | Encodes prompt audio to latents and decodes generated latents to audio. |
| `StreamingTransformer` | [pocket_tts/modules/transformer.py:74]() | Provides causal attention and feed-forward blocks with KV caching for real-time inference. |

Sources: [pocket_tts/models/tts_model.py:84-166](), [pocket_tts/models/flow_lm.py](), [pocket_tts/models/mimi.py:18-101](), [pocket_tts/modules/transformer.py:74-131]()

## Architecture and Component Relationships

```mermaid
graph TB
    subgraph "TTSModel Orchestration [pocket_tts/models/tts_model.py]"
        TTS["TTSModel<br/>(tts_model.py:84)"]
    end

    subgraph "Child Components"
        FLM["FlowLMModel<br/>(flow_lm.py)"]
        MIM["MimiModel<br/>(mimi.py:18)"]
        TXT["Text Processing<br/>(text_chunking.py)"]
    end

    subgraph "Shared Modules"
        STR["StreamingTransformer<br/>(transformer.py:74)"]
        ATTN["StreamingMultiheadAttention<br/>(attention.py:122)"]
        STA["StatefulModule / ModelState<br/>(stateful_module.py)"]
    end

    TTS --> TXT
    TTS --> FLM
    TTS --> MIM
    FLM -.->|"uses"| STR
    MIM -.->|"uses"| STR
    STR -.->|"uses"| ATTN
    STA -.->|"persists state for"| FLM
    STA -.->|"persists state for"| MIM
```

**Diagram: Component Relationships and Code Entities**

Sources: [pocket_tts/models/tts_model.py:84-127](), [pocket_tts/models/flow_lm.py](), [pocket_tts/models/mimi.py:18-101](), [pocket_tts/modules/transformer.py:74-131](), [pocket_tts/modules/attention.py:122]()

## 5.1 FlowLMModel

The `FlowLMModel` is responsible for generating latent audio frames conditioned on text embeddings and voice speaker states. It employs a transformer-based architecture combined with flow-matching heads to sample continuous latent representations step-by-step.

For complete details on latent sequence generation, conditioning mechanisms, and flow sampling algorithms, see [FlowLMModel](#5.1).

Sources: [pocket_tts/models/flow_lm.py]()

## 5.2 MimiModel

The `MimiModel` serves a dual role in Pocket TTS: it encodes reference audio prompts into conditioning latents (`encode_to_latent`) and decodes generated latents back into 24kHz audio waveforms (`decode_from_latent`). It wraps SEANet encoder/decoder blocks [pocket_tts/modules/seanet.py]() and projection transformers.

For detailed information on the SEANet structures, quantization layers, and codec pipelines, see [MimiModel](#5.2).

Sources: [pocket_tts/models/mimi.py:18-126](), [pocket_tts/modules/seanet.py]()

## 5.3 Streaming Architecture

To achieve low-latency real-time generation on CPU, Pocket TTS implements a stateful streaming architecture. Classes such as `StreamingTransformer` [pocket_tts/modules/transformer.py:74](), `StreamingMultiheadAttention` [pocket_tts/modules/attention.py:122](), and `StreamingConv1d` maintain internal KV caches and convolutional history buffers through the `ModelState` abstraction.

For details on state persistence, cache management, and incremental updates, see [Streaming Architecture](#5.3).

Sources: [pocket_tts/modules/transformer.py:74-131](), [pocket_tts/modules/attention.py:58-120](), [pocket_tts/modules/stateful_module.py]()

## 5.4 Text Processing

Before text reaches the language model, it undergoes rigorous preprocessing via `split_into_best_sentences()` and `prepare_text_prompt()` (`[pocket_tts/models/text_chunking.py]()`). These utilities normalize punctuation, handle capitalization, pad short inputs, and chunk long strings to fit token limits.

For a comprehensive guide on text tokenization backends, sentence segmentation, and chunking strategies, see [Text Processing](#5.4).

Sources: [pocket_tts/models/text_chunking.py]()

---

