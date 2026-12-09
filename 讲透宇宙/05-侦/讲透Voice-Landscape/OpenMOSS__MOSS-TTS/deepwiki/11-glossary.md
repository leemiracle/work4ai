<!-- source: DeepWiki mcp.deepwiki.com · repo OpenMOSS/MOSS-TTS · page 11 Glossary · fetched 2026-12-09 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [docs/moss_sound_effect_model_card.md](docs/moss_sound_effect_model_card.md)
- [docs/moss_tts_model_card.md](docs/moss_tts_model_card.md)
- [docs/moss_ttsd_model_card.md](docs/moss_ttsd_model_card.md)
- [docs/moss_voice_generator_model_card.md](docs/moss_voice_generator_model_card.md)
- [moss_tts_delay/llama_cpp/conversion/README.md](moss_tts_delay/llama_cpp/conversion/README.md)
- [moss_tts_delay/llama_cpp/conversion/README_zh.md](moss_tts_delay/llama_cpp/conversion/README_zh.md)
- [moss_tts_delay/llama_cpp/conversion/extract_weights.py](moss_tts_delay/llama_cpp/conversion/extract_weights.py)
- [moss_tts_local/README.md](moss_tts_local/README.md)
- [moss_tts_local/modeling_moss_tts.py](moss_tts_local/modeling_moss_tts.py)
- [moss_tts_local/processing_moss_tts.py](moss_tts_local/processing_moss_tts.py)
- [moss_tts_realtime/app.py](moss_tts_realtime/app.py)
- [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py](moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py)
- [moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py](moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py)

</details>



This page provides definitions for codebase-specific terms, architectural patterns, and domain concepts used throughout the MOSS-TTS project.

## Core Architectural Terms

### Delay Pattern (MossTTSDelay)
An architectural approach where a single Transformer backbone predicts multiple Residual Vector Quantization (RVQ) codebooks using a time-shifted scheduling mechanism. In this pattern, prediction heads for subsequent codebooks are delayed by one or more time steps relative to the previous codebook, allowing the model to capture hierarchical dependencies within a single forward pass [docs/moss_tts_model_card.md:42-45](). It is the primary architecture for `MOSS-TTS-8B`, `MOSS-TTSD`, and `MOSS-SoundEffect` [docs/moss_tts_model_card.md:67-67]().

### Local Transformer (MossTTSLocal)
A hierarchical architecture consisting of a **Global Transformer** (Temporal backbone) and a **Local Transformer** (Depth backbone) [moss_tts_local/README.md:11-17](). Unlike the Delay Pattern, it performs **Time-Synchronous Generation**, predicting all RVQ tokens for a specific frame at once in each time step [moss_tts_local/README.md:13-13](). It supports variable bitrate synthesis through Progressive Sequence Dropout [moss_tts_local/README.md:37-39]().

### Cat (Causal Audio Tokenizer)
The unified discrete audio interface used across the entire MOSS-TTS family. It is a 1.6B parameter model with a 32-layer RVQ that compresses 24kHz audio into a 12.5Hz token stream [README.md:72-75](). It provides the underlying discrete tokens that the LLM backbones predict [moss_tts_local/README.md:18-18]().

### Real-time Architecture (MossTTSRealtime)
A specialized design for voice agents that models multi-turn context by using both historical text and user audio acoustic information [README.md:95-95](). It utilizes KV cache reuse and incremental synthesis to achieve low Time To First Byte (TTFB) latencies (~180ms) [README.md:95-95]().

### RVQ (Residual Vector Quantization)
A quantization technique used by the audio tokenizer to represent continuous audio signals as multiple layers of discrete tokens. MOSS-TTS models typically handle 16 to 32 RVQ layers (codebooks) [moss_tts_local/README.md:32-32](), [docs/moss_ttsd_model_card.md:40-40]().

---
**Sources:** [docs/moss_tts_model_card.md:42-67](), [moss_tts_local/README.md:11-39](), [README.md:72-95](), [docs/moss_ttsd_model_card.md:40-40]()

## Code Entity Mapping

The following diagram maps high-level system concepts to specific classes and files within the codebase.

**System to Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Input/Prompt"]
        B["Audio Stream"]
        C["Model Backbone"]
    end

    subgraph "Code Entity Space"
        A --> D["UserMessage Class"]
        A --> E["MossTTSDelayProcessor"]
        B --> F["AudioStreamDecoder"]
        B --> G["MossTTSRealtimeStreamingSession"]
        C --> H["MossTTSDelayModel"]
        C --> I["MossTTSLocalTransformer"]
    end

    D -- "Defined in" --> D1["moss_tts_local/processing_moss_tts.py"]
    E -- "Defined in" --> E1["moss_tts_local/processing_moss_tts.py"]
    F -- "Defined in" --> F1["moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py"]
    G -- "Defined in" --> G1["moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py"]
    H -- "Implements Delay Pattern" --> H1["moss_tts_delay/modeling_moss_tts.py"]
    I -- "Implements Local Pattern" --> I1["moss_tts_local/modeling_moss_tts.py"]
```
**Sources:** [moss_tts_local/processing_moss_tts.py:54-148](), [moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py:35-35](), [moss_tts_local/modeling_moss_tts.py:178-178]()

## Domain-Specific Terms

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Zero-shot Voice Cloning** | Synthesizing speech in a target voice using only a 3-10s reference clip without fine-tuning. | [docs/moss_tts_model_card.md:25-25]() |
| **Code-switching** | Mixing multiple languages (e.g., Chinese and English) within a single generated sentence. | [docs/moss_tts_model_card.md:34-34]() |
| **GGUF** | A binary file format used by `llama.cpp` for efficient inference and quantization. | [moss_tts_delay/llama_cpp/conversion/README.md:1-5]() |
| **TTFB** | Time To First Byte; the latency from sending text to receiving the first chunk of audio. | [README.md:95-95]() |
| **Progressive Sequence Dropout** | A training technique for `MossTTSLocal` where RVQ layers are randomly discarded to enable variable bitrate inference. | [moss_tts_local/README.md:37-44]() |
| **Streaming Session** | An object managing state (KV cache, buffers) for continuous incremental audio generation. | [moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py:24-24]() |

---
**Sources:** [docs/moss_tts_model_card.md:25-34](), [moss_tts_delay/llama_cpp/conversion/README.md:1-5](), [README.md:95-95](), [moss_tts_local/README.md:37-44]()

## Data Flow: Text to Audio (Streaming)

This diagram illustrates the data transformation from raw text input to PCM audio chunks in the real-time pipeline.

**Streaming Data Flow**
```mermaid
sequenceDiagram
    participant U as User/LLM
    participant S as MossTTSRealtimeStreamingSession
    participant I as MossTTSRealtimeInference
    participant D as AudioStreamDecoder

    U->>S: push_text("Hello world")
    S->>I: prefill() / step()
    Note over I: Uses KV Cache in DynamicCache
    I->>S: Yields [1, 16] Audio Tokens
    S->>D: push_tokens(tokens)
    D->>D: Decode via AudioTokenizer (Cat)
    D->>S: Yields PCM chunks (float32)
    S->>U: drain() -> Audio samples
```
**Sources:** [moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py:35-166](), [moss_tts_realtime/app.py:200-230]()

## Implementation Details

### Message Objects
The codebase uses structured message classes to handle multi-modal inputs:
*   `UserMessage`: Contains `text`, `reference` audio, `instruction`, and metadata like `language` or `tokens` (duration) [moss_tts_local/processing_moss_tts.py:54-62]().
*   `AssistantMessage`: Represents the model's response, containing the generated `audio_codes_list` [moss_tts_local/processing_moss_tts.py:124-133]().

### Inference Backends
1.  **PyTorch**: The native research and development backend [README.md:64-64]().
2.  **llama.cpp**: A C++ implementation using GGUF weights and ONNX audio tokenizers for high-performance, Torch-free deployment [README.md:43-43](), [moss_tts_delay/llama_cpp/conversion/README.md:11-32]().
3.  **SGLang**: A high-throughput serving backend specifically optimized for the `MossTTSDelay` architecture [README.md:40-40]().

---
**Sources:** [moss_tts_local/processing_moss_tts.py:54-133](), [README.md:40-64](), [moss_tts_delay/llama_cpp/conversion/README.md:11-32]()