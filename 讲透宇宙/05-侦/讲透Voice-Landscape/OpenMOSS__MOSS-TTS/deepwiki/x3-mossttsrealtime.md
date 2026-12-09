<!-- source: DeepWiki mcp.deepwiki.com · repo OpenMOSS/MOSS-TTS · extra page MossTTSRealtime · fetched 2026-12-09 -->

# MossTTSRealtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/moss_tts_realtime_model_card.md](docs/moss_tts_realtime_model_card.md)
- [moss_tts_realtime/mossttsrealtime/configuration_mossttsrealtime.py](moss_tts_realtime/mossttsrealtime/configuration_mossttsrealtime.py)
- [moss_tts_realtime/mossttsrealtime/modeling_mossttsrealtime.py](moss_tts_realtime/mossttsrealtime/modeling_mossttsrealtime.py)

</details>



**MossTTSRealtime** is a specialized neural architecture for low-latency, context-aware streaming text-to-speech synthesis. It models multi-turn dialogue context by conditioning speech generation on both textual and acoustic history from previous conversation turns, enabling natural and coherent voice agent interactions [docs/moss_tts_realtime_model_card.md:2-4](). This page documents the architectural design, core components, and streaming synthesis mechanisms.

For information about the production model built on this architecture, see [MOSS-TTS-Realtime](4.4). For the other two architecture variants in the MOSS-TTS family, see [MossTTSDelay](3.3.1) and [MossTTSLocal](3.3.2).

---

## Architecture Overview

MossTTSRealtime implements a hierarchical transformer architecture consisting of a backbone language model (based on Qwen3) and a local transformer that generates audio tokens autoregressively [moss_tts_realtime/mossttsrealtime/modeling_mossttsrealtime.py:81-99](). The architecture is specifically designed to support incremental text input and streaming audio output while maintaining conversation context across multiple turns [docs/moss_tts_realtime_model_card.md:10-10]().

**Key Design Principles:**

- **Hierarchical Input Processing**: Text tokens and audio tokens are processed at different levels; the backbone handles global context while the local transformer handles fine-grained RVQ generation [moss_tts_realtime/mossttsrealtime/modeling_mossttsrealtime.py:134-171]().
- **Multi-Turn Context Modeling**: The system conditions speech generation on both prior textual dialogue and previous acoustic responses [docs/moss_tts_realtime_model_card.md:13-13]().
- **KV Cache Reuse**: Maintains conversation state across turns for efficient low-latency generation [docs/moss_tts_realtime_model_card.md:17-17]().
- **Streaming-First Design**: Optimized for Time-To-First-Byte (TTFB) and Real-Time Factor (RTF) in interactive applications [docs/moss_tts_realtime_model_card.md:36-41]().

### System Architecture Diagram

```mermaid
graph TB
    subgraph "MossTTSRealtime Model Structure"
        INPUT["Hierarchical Input<br/>[Batch, Seq, RVQ+1]"]
        EMBED["nn.ModuleList[Embedding]<br/>(1 text + 16 audio)"]
        BACKBONE["language_model<br/>(Qwen3Model)"]
        LOCAL["local_transformer<br/>(MossTTSRealtimeLocalTransformer)"]
        OUTPUT["Audio Token Logits<br/>(16 RVQ heads)"]
    end
    
    subgraph "Data Flow"
        T_IN["Text Tokens<br/>(Channel 0)"]
        A_IN["Audio RVQ Codes<br/>(Channels 1-16)"]
        SUM["Element-wise Sum<br/>of Embeddings"]
    end
    
    T_IN --> EMBED
    A_IN --> EMBED
    EMBED --> SUM
    SUM --> BACKBONE
    BACKBONE -- "last_hidden_state" --> LOCAL
    LOCAL --> OUTPUT
```

**Sources:** [moss_tts_realtime/mossttsrealtime/modeling_mossttsrealtime.py:80-109](), [docs/moss_tts_realtime_model_card.md:23-27]()

---

## Key Components

The MossTTSRealtime system is implemented through specialized classes that manage the transformer hierarchy and the streaming lifecycle.

### Core Class Hierarchy

```mermaid
graph TB
    subgraph "Model Components"
        M_MAIN["MossTTSRealtime<br/>(modeling_mossttsrealtime.py)"]
        M_LOCAL["MossTTSRealtimeLocalTransformer<br/>(modeling_mossttsrealtime_local.py)"]
        M_CFG["MossTTSRealtimeConfig<br/>(configuration_mossttsrealtime.py)"]
    end
    
    subgraph "Inference & Streaming"
        I_INF["MossTTSRealtimeInference<br/>(inferencer.py)"]
        I_SES["MossTTSRealtimeStreamingSession<br/>(streaming_mossttsrealtime.py)"]
        I_DEC["AudioStreamDecoder<br/>(streaming_mossttsrealtime.py)"]
    end
    
    M_CFG --> M_MAIN
    M_MAIN --> M_LOCAL
    M_MAIN --> I_INF
    I_INF --> I_SES
    I_SES --> I_DEC
```

| Component | Code Entity | Purpose |
|-----------|-------------|---------|
| **Backbone** | `self.language_model` | A `Qwen3Model` that processes the fused text-audio embeddings [moss_tts_realtime/mossttsrealtime/modeling_mossttsrealtime.py:97-97](). |
| **Local Head** | `self.local_transformer` | A `MossTTSRealtimeLocalTransformerForCausalLM` that predicts RVQ codes [moss_tts_realtime/mossttsrealtime/modeling_mossttsrealtime.py:98-98](). |
| **Embeddings** | `self.embed_tokens` | A `nn.ModuleList` containing one text embedding and 16 audio embeddings (one per RVQ layer) [moss_tts_realtime/mossttsrealtime/modeling_mossttsrealtime.py:84-96](). |
| **Configuration** | `MossTTSRealtimeConfig` | Manages nested configs for both the language backbone and local transformer [moss_tts_realtime/mossttsrealtime/configuration_mossttsrealtime.py:85-114](). |

**Sources:** [moss_tts_realtime/mossttsrealtime/modeling_mossttsrealtime.py:80-99](), [moss_tts_realtime/mossttsrealtime/configuration_mossttsrealtime.py:85-114]()

---

## Hierarchical Input Design

MossTTSRealtime employs a unique hierarchical input structure where text tokens and audio tokens occupy different "channels" in a multi-dimensional input tensor.

### Input Tensor Structure

The model expects an `input_ids` tensor of shape `[batch, sequence_length, rvq + 1]` [moss_tts_realtime/mossttsrealtime/modeling_mossttsrealtime.py:101-109](). 

- **Channel 0**: Contains text vocabulary IDs.
- **Channels 1 to 16**: Contain audio RVQ code IDs.

The `get_input_embeddings` method performs the fusion:
1. It retrieves the text embedding from `embed_tokens[0]` using the IDs in channel 0 [moss_tts_realtime/mossttsrealtime/modeling_mossttsrealtime.py:104-104]().
2. It iterates through channels 1 to 16, retrieving audio embeddings from `embed_tokens[1:]` and adding them element-wise to the text embedding [moss_tts_realtime/mossttsrealtime/modeling_mossttsrealtime.py:105-108]().

### Local Transformer Prediction

While the backbone processes the sequence globally, the `local_transformer` handles the fine-grained generation of the 16 RVQ layers. During inference, the backbone's `last_hidden_state` is passed to the local transformer to condition the generation of audio codes for the current time step [moss_tts_realtime/mossttsrealtime/modeling_mossttsrealtime.py:158-165]().

**Sources:** [moss_tts_realtime/mossttsrealtime/modeling_mossttsrealtime.py:101-109](), [moss_tts_realtime/mossttsrealtime/modeling_mossttsrealtime.py:158-165]()

---

## Streaming and Multi-Turn Workflow

The system is optimized for real-time interaction through incremental processing and KV cache management.

### Streaming Session Lifecycle

The `MossTTSRealtimeStreamingSession` (found in `streaming_mossttsrealtime.py`) coordinates the flow between incoming text and outgoing audio chunks.

1. **Initialization**: The session is initialized with a `MossTTSRealtimeInference` object.
2. **Turn Reset**: `reset_turn()` prepares the model for a new dialogue turn. It can optionally reset the KV cache (`reset_cache=True`) or reuse it for multi-turn context [docs/moss_tts_realtime_model_card.md:169-171]().
3. **Incremental Text**: `push_text()` accepts text deltas from an LLM. Once a prefill threshold (e.g., 12 tokens) is reached, audio generation begins [docs/moss_tts_realtime_model_card.md:43-45]().
4. **Drain and Flush**: `drain()` continues generating audio until an EOS token is hit, and the `AudioStreamDecoder` flushes the final waveform chunks [docs/moss_tts_realtime_model_card.md:141-143]().

### Performance Metrics

On a single L20 GPU with `torch.compile` enabled:
- **TTFB (Time To First Byte)**: ~180ms [docs/moss_tts_realtime_model_card.md:41-41]().
- **RTF (Real-Time Factor)**: ~0.51 [docs/moss_tts_realtime_model_card.md:41-41]().
- **Combined Latency**: When paired with an LLM (e.g., Qwen3.5-9B), the total time to start speaking is approximately 377ms [docs/moss_tts_realtime_model_card.md:45-45]().

**Sources:** [docs/moss_tts_realtime_model_card.md:36-45](), [docs/moss_tts_realtime_model_card.md:169-171]()

---

## Configuration and Hyperparameters

The architecture is configured via `MossTTSRealtimeConfig`, which encapsulates the parameters for both the 1.7B backbone and the 200M local transformer.

### Default Local Transformer Parameters
The local transformer is a smaller, high-speed module designed for RVQ prediction:
- **Hidden Size**: 2048 [moss_tts_realtime/mossttsrealtime/configuration_mossttsrealtime.py:42-42]().
- **Layers**: 4 [moss_tts_realtime/mossttsrealtime/configuration_mossttsrealtime.py:44-44]().
- **Attention Heads**: 16 [moss_tts_realtime/mossttsrealtime/configuration_mossttsrealtime.py:46-46]().
- **Intermediate Size**: 6144 [moss_tts_realtime/mossttsrealtime/configuration_mossttsrealtime.py:45-45]().

### Recommended Decoding Settings
For optimal speech quality and naturalness:
- **Temperature**: 0.8 [docs/moss_tts_realtime_model_card.md:33-33]().
- **Top_p**: 0.6 [docs/moss_tts_realtime_model_card.md:33-33]().
- **Top_k**: 30 [docs/moss_tts_realtime_model_card.md:33-33]().
- **Repetition Penalty**: 1.1 (with a window of 50) [docs/moss_tts_realtime_model_card.md:33-33]().

**Sources:** [moss_tts_realtime/mossttsrealtime/configuration_mossttsrealtime.py:35-83](), [docs/moss_tts_realtime_model_card.md:30-33]()

---

