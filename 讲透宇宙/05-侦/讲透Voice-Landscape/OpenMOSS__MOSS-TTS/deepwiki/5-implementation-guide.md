<!-- source: DeepWiki mcp.deepwiki.com · repo OpenMOSS/MOSS-TTS · page 5 Implementation Guide · fetched 2026-12-09 -->

# Implementation Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [moss_tts_delay/modeling_moss_tts.py](moss_tts_delay/modeling_moss_tts.py)
- [moss_tts_delay/processing_moss_tts.py](moss_tts_delay/processing_moss_tts.py)
- [moss_tts_local/README.md](moss_tts_local/README.md)
- [moss_tts_local/modeling_moss_tts.py](moss_tts_local/modeling_moss_tts.py)
- [moss_tts_local/processing_moss_tts.py](moss_tts_local/processing_moss_tts.py)
- [moss_tts_realtime/app.py](moss_tts_realtime/app.py)
- [moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py](moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py)

</details>



This document provides a comprehensive technical reference for developers and researchers implementing, extending, or debugging MOSS-TTS models. It covers the internal architecture of the delay-pattern models (`MossTTSDelay`), the hierarchical local transformer models (`MossTTSLocal`), the streaming inference pipeline, and attention implementation details.

For architectural overview and model selection guidance, see [Architecture](#3). For API usage patterns and end-user interfaces, see [User Interfaces](#6).

---

## 5.1 Core Components

The MOSS-TTS implementation is built around specialized model classes, processors, and structured message protocols. While the family shares a common interface, implementations diverge between the **Delay** (multi-head parallel) and **Local** (temporal + depth) architectures.

### Component Architecture (Delay & Realtime)

```mermaid
graph TB
    subgraph "User Input Layer"
        UM["UserMessage"]
        AM["AssistantMessage"]
    end
    
    subgraph "Processing Layer"
        PROC["MossTTSDelayProcessor"]
        NORM["_normalize_message()"]
        UNIFY["_get_unified_codes()"]
        PAD["_pad()"]
        ENC_PATH["encode_audios_from_path()"]
    end
    
    subgraph "Model Layer"
        MODEL["MossTTSDelayModel / MossTTSRealtime"]
        EMB["get_input_embeddings()"]
        LM["language_model: Qwen3Model"]
        EMB_EXT["emb_ext: ModuleList"]
        HEADS["lm_heads: ModuleList"]
    end
    
    subgraph "Generation Layer"
        FWD["forward()"]
        GEN["generate()"]
        STR["MossTTSRealtimeInference"]
    end
    
    subgraph "Audio Tokenizer Layer"
        TOKENIZER["MOSS-Audio-Tokenizer (Cat)"]
        BATCH_ENC["batch_encode()"]
        DECODE["decode()"]
    end
    
    UM --> PROC
    AM --> PROC
    PROC --> NORM
    NORM --> UNIFY
    UNIFY --> PAD
    PAD --> MODEL
    
    PROC --> ENC_PATH
    ENC_PATH --> TOKENIZER
    
    MODEL --> EMB
    EMB --> LM
    EMB --> EMB_EXT
    MODEL --> FWD
    MODEL --> GEN
    FWD --> HEADS
    
    STR --> MODEL
    
    MODEL --> TOKENIZER
    TOKENIZER --> DECODE
```

**Sources:** [moss_tts_delay/modeling_moss_tts.py:159-195](), [moss_tts_delay/processing_moss_tts.py:148-230](), [moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py:35-68]()

### Key Classes

| Class | Purpose | Source |
|:---|:---|:---|
| `MossTTSDelayModel` | Multi-head transformer for 8B models. | [moss_tts_delay/modeling_moss_tts.py:159-165]() |
| `MossTTSLocalTransformer` | Hierarchical temporal+depth model (1.7B). | [moss_tts_local/modeling_moss_tts.py:178-185]() |
| `MossTTSDelayProcessor` | Handles tokenization, audio encoding, and delay patterns. | [moss_tts_delay/processing_moss_tts.py:148-160]() |
| `UserMessage` | Dataclass for structured user prompts and references. | [moss_tts_delay/processing_moss_tts.py:54-63]() |
| `AssistantMessage` | Dataclass for model-generated text and audio codes. | [moss_tts_delay/processing_moss_tts.py:124-127]() |

For details, see [Core Components](#5.1).

---

## 5.2 Generation Pipeline

The generation pipeline handles the transformation of text and audio embeddings through the backbone to predict multi-channel RVQ tokens.

### Forward Pass Logic
The models use an additive embedding strategy where text embeddings from the backbone are summed with audio embeddings from `emb_ext`.

```python
# Additive embedding combination in MossTTSDelay
inputs_embeds = self.language_model.get_input_embeddings()(input_ids[..., 0])
for i, embed_layer in enumerate(self.emb_ext):
    inputs_embeds = inputs_embeds + embed_layer(input_ids[..., i + 1])
```
**Sources:** [moss_tts_delay/modeling_moss_tts.py:196-213]()

### Autoregressive Loop
The `generate()` method manages a complex state machine to handle audio start/stop tokens and the delay pattern scheduling.

1. **Text Sampling:** Predicted from `lm_heads[0]`.
2. **Audio Sampling:** Predicted from `lm_heads[1:n_vq+1]`.
3. **Delay Scheduling:** Logic in `generate()` ensures that audio codes are only sampled when the `delayed_lengths` counter matches the RVQ layer index.

**Sources:** [moss_tts_delay/modeling_moss_tts.py:392-525](), [moss_tts_local/README.md:64-74]()

For details, see [Generation Pipeline](#5.2).

---

## 5.3 Audio Processing

Audio is interfaced through discrete codes generated by the **Cat** (Causal Audio Tokenizer).

### Delay Pattern Mechanism
The `MossTTSDelay` architecture uses a staggered pattern to allow the model to predict multiple RVQ layers in a single forward pass while maintaining causality.

```python
# Staggering codes: VQ_0 starts at T=0, VQ_1 at T=1, etc.
for i in range(codes.shape[1]):
    delayed_tokens[i : i + codes.shape[0], i] = codes[:, i]
```
**Sources:** [moss_tts_delay/processing_moss_tts.py:516-525]()

### Local Transformer Synchronization
In contrast, `MossTTSLocal` uses **Time-Synchronous Generation**. In each time step $t$, the model predicts the entire block of RVQ tokens for that frame using a lightweight **Depth Transformer**.

**Sources:** [moss_tts_local/README.md:11-19](), [moss_tts_local/README.md:71-74]()

### Real-time Streaming
Streaming is implemented via `MossTTSRealtimeStreamingSession`, which utilizes `AudioStreamDecoder` to incrementally convert generated tokens into playable PCM audio.

**Sources:** [moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py:237-250](), [moss_tts_realtime/app.py:200-210]()

For details, see [Audio Processing](#5.3).

---

## 5.4 Attention Implementation

MOSS-TTS dynamically selects the most efficient attention backend based on the available hardware and environment.

### Backend Resolution Logic

```mermaid
graph TD
    START["resolve_attn_implementation()"]
    CUDA{"Is CUDA?"}
    FLASH_INST{"flash_attn installed?"}
    AMP_CAP{"Compute Capability >= 8.0?"}
    DTYPE{"Dtype BF16/FP16?"}
    
    FLASH2["flash_attention_2"]
    SDPA["sdpa (PyTorch)"]
    EAGER["eager"]
    
    START --> CUDA
    CUDA -- No --> EAGER
    CUDA -- Yes --> FLASH_INST
    FLASH_INST -- No --> SDPA
    FLASH_INST -- Yes --> DTYPE
    DTYPE -- No --> SDPA
    DTYPE -- Yes --> AMP_CAP
    AMP_CAP -- Yes --> FLASH2
    AMP_CAP -- No --> SDPA
```

**Sources:** [moss_tts_local/README.md:127-147](), [moss_tts_delay/modeling_moss_tts.py:97-100]()

### Key Implementation Details
- **FlashAttention 2:** Preferred for Ampere+ GPUs (A100, H100, RTX 30/40 series).
- **SDPA:** Uses PyTorch's `scaled_dot_product_attention` which kernels like memory-efficient attention.
- **Eager:** Fallback implementation for CPUs or debugging.

For details, see [Attention Implementation](#5.4).

---

