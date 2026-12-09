<!-- source: DeepWiki mcp.deepwiki.com · repo OpenMOSS/MOSS-TTS · extra page MossTTSLocal · fetched 2026-12-09 -->

# MossTTSLocal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [moss_tts_local/README.md](moss_tts_local/README.md)
- [moss_tts_local/configuration_moss_tts.py](moss_tts_local/configuration_moss_tts.py)
- [moss_tts_local/modeling_moss_tts.py](moss_tts_local/modeling_moss_tts.py)
- [moss_tts_local/processing_moss_tts.py](moss_tts_local/processing_moss_tts.py)

</details>



This document provides a detailed technical specification of the **MossTTSLocal** architecture, one of three core architecture variants in the MOSS-TTS family. MossTTSLocal is designed for research applications, objective quality benchmarking, and scenarios requiring variable bitrate control. It achieves state-of-the-art speaker similarity metrics through a hierarchical two-stage transformer design.

**Scope**: This page covers the architecture design, generation mechanism, and implementation details of MossTTSLocal. For information about how MossTTSLocal fits into the broader MOSS-TTS ecosystem, see [System Overview](#3.1). For the alternative delay-pattern architecture used in production models, see [MossTTSDelay](#3.3.1). For practical usage examples, see [MOSS-TTS](#4.1).

---

## 1. Architecture Overview

MossTTSLocal employs a **hierarchical two-stage autoregressive framework** that separates temporal modeling from depth modeling. Unlike the delay-pattern architecture which staggers RVQ codes across time steps, MossTTSLocal performs **time-synchronous generation**: at each temporal position $t$, the model predicts all RVQ layers for that audio frame in a single block.

```mermaid
graph TB
    subgraph "Input Stage"
        TEXT["Text Input<br/>(Tokenized)"]
        REF["Reference Audio<br/>(Optional, Encoded to RVQ)"]
    end
    
    subgraph "Global Transformer Stage"
        GLOBAL["Global Transformer<br/>(Qwen3Model Backbone)<br/>Temporal Context Modeling"]
        GLOBAL_OUT["Global Latent g_t<br/>Per-frame representation"]
    end
    
    subgraph "Local Transformer Stage"
        LOCAL["MossTTSLocalTransformer<br/>(4 Blocks, Hidden=1536)<br/>Depth Modeling"]
        RVQ_LAYERS["RVQ Layer Generation<br/>Layer 1 → Layer 2 → ... → Layer K"]
    end
    
    subgraph "Audio Tokenizer"
        CAT["Cat Tokenizer Decoder<br/>32-layer RVQ<br/>12.5Hz frame rate"]
        WAVE["24kHz Waveform"]
    end
    
    TEXT --> GLOBAL
    REF --> GLOBAL
    GLOBAL --> GLOBAL_OUT
    GLOBAL_OUT --> LOCAL
    LOCAL --> RVQ_LAYERS
    RVQ_LAYERS --> CAT
    CAT --> WAVE
```

**Diagram: MossTTSLocal Two-Stage Pipeline**

The architecture consists of two cascaded transformers:

1.  **Global Transformer**: Processes the entire input sequence to model long-range dependencies, linguistic context, and global prosody. It is initialized from the **Qwen3-1.7B** backbone [moss_tts_local/README.md:27]().
2.  **Local Transformer**: Implemented as `MossTTSLocalTransformer` [moss_tts_local/modeling_moss_tts.py:178](), this lightweight module models the coarse-to-fine dependencies between RVQ codebook layers within a single time step [moss_tts_local/README.md:17]().

**Sources**: [moss_tts_local/README.md:1-19](), [moss_tts_local/modeling_moss_tts.py:178-186]()

---

## 2. Technical Specifications

| Feature | Specification |
| :--- | :--- |
| **Backbone Model** | Initialized from **Qwen3-1.7B** |
| **Depth Transformer** | 4 Transformer blocks (`local_num_layers`) |
| **Local Hidden Size** | 1536 (`local_hidden_size`) |
| **Local FFN Size** | 8960 (`local_ffn_hidden_size`) |
| **Audio Tokenizer** | **Cat** (Causal Audio Tokenizer) |
| **Sampling Rate** | 24,000 Hz |
| **Frame Rate** | 12.5 Hz (1s ≈ 12.5 tokens/blocks) |
| **Codebooks** | 32 RVQ layers (10-bit each) |
| **Generation Mode** | Purely Autoregressive (AR) |

**Sources**: [moss_tts_local/README.md:25-33](), [moss_tts_local/configuration_moss_tts.py:79-81]()

---

## 3. Time-Synchronous RVQ Generation

### 3.1 Generation Topology

MossTTSLocal generates audio using a **nested autoregressive structure**:

1.  **Temporal Autoregression**: Frame $t$ depends on all previous frames $t' < t$.
2.  **Depth Autoregression**: Within frame $t$, RVQ layer $k$ depends on the global latent $g_t$ and all preceding layers $1 \dots k-1$ [moss_tts_local/README.md:67-68]().

```mermaid
graph LR
    subgraph "Frame t-1"
        T1L1["RVQ Layer 1"]
        T1L2["RVQ Layer 2"]
        T1LK["RVQ Layer K"]
        T1L1 --> T1L2
        T1L2 -.-> T1LK
    end
    
    subgraph "Frame t"
        GT["Global Latent g_t"]
        TL1["RVQ Layer 1"]
        TL2["RVQ Layer 2"]
        TL3["RVQ Layer 3"]
        TLK["RVQ Layer K"]
        
        GT --> TL1
        TL1 --> TL2
        TL2 --> TL3
        TL3 -.-> TLK
    end
    
    subgraph "Frame t+1"
        T2L1["RVQ Layer 1"]
        T2L2["RVQ Layer 2"]
        T2LK["RVQ Layer K"]
        T2L1 --> T2L2
        T2L2 -.-> T2LK
    end
    
    T1LK -.->|"Temporal Dependency"| GT
    TLK -.->|"Temporal Dependency"| T2L1
```

**Diagram: Nested Autoregressive Dependencies**

### 3.2 Block Structure

At each temporal position $t$, the model emits a **synchronous block** $Y[t]$:
$Y[t] = [ \text{Audio Token Layer}_1, \text{Audio Token Layer}_2, \dots, \text{Audio Token Layer}_K ]$

There is **no cross-step token shifting**; all tokens in the block correspond to the same physical audio frame [moss_tts_local/README.md:71-73]().

**Sources**: [moss_tts_local/README.md:64-75]()

---

## 4. Progressive Sequence Dropout

A distinguishing feature of MossTTSLocal is its support for **Variable Bitrate Synthesis** without architectural changes [moss_tts_local/README.md:39](). This is achieved through **Progressive Sequence Dropout** during training.

### 4.1 Training Strategy

*   With probability $p$, the model randomly samples a prefix length $K \in \{1, \dots, N_q - 1\}$ [moss_tts_local/README.md:42]().
*   RVQ layers beyond $K$ are discarded, forcing the model to learn conditional generation under varying bitrates [moss_tts_local/README.md:43]().
*   This removes the train-test mismatch when decoding at reduced depths [moss_tts_local/README.md:44]().

### 4.2 Inference Control

During inference, users can explicitly control the synthesis bitrate by selecting a depth $K_{infer}$ via the `n_vq_for_inference` parameter [moss_tts_local/README.md:47-51]():

```python
outputs = model.generate(
    input_ids=input_ids,
    attention_mask=attention_mask,
    max_new_tokens=4096,
    n_vq_for_inference=4,  # or 8, 16, 32  
)
```

**Sources**: [moss_tts_local/README.md:37-60]()

---

## 5. Code Implementation

### 5.1 Core Components

The implementation relies on specialized layers to handle the hierarchical structure:

*   **MossTTSRMSNorm**: Custom RMSNorm implementation for stability [moss_tts_local/modeling_moss_tts.py:34-44]().
*   **MossTTSMLP**: An HF-style MLP adapter equivalent to Megatron's SwiGLU FFN, supporting optional pre-normalization [moss_tts_local/modeling_moss_tts.py:47-95]().
*   **MossTTSAttentionWithoutPositionalEmbedding**: A modified attention mechanism that removes positional embeddings for the local transformer, as depth layers do not have the same temporal relationship as sequences [moss_tts_local/modeling_moss_tts.py:126-176]().
*   **MossTTSLocalTransformer**: The depth transformer backbone, inheriting from `Qwen3Model` but replacing standard attention with the position-less variant [moss_tts_local/modeling_moss_tts.py:178-186]().

```mermaid
graph TB
    subgraph "AutoModel Interface"
        AUTOMODEL["AutoModel.from_pretrained()"]
    end
    
    subgraph "MossTTSLocal Implementation"
        MODEL["MossTTSLocalModel<br/>(Conceptual Wrapper)"]
        GLOBAL_BACKBONE["Qwen3Model<br/>Global Backbone"]
        DEPTH_TRANSFORMER["MossTTSLocalTransformer<br/>Local Backbone"]
        
        MODEL --> GLOBAL_BACKBONE
        MODEL --> DEPTH_TRANSFORMER
    end
    
    subgraph "Local Components"
        ATTN["MossTTSAttentionWithoutPositionalEmbedding"]
        MLP["MossTTSMLP<br/>(SwiGLU)"]
        NORM["MossTTSRMSNorm"]
        
        DEPTH_TRANSFORMER --> ATTN
        DEPTH_TRANSFORMER --> MLP
        DEPTH_TRANSFORMER --> NORM
    end
    
    subgraph "Processor"
        PROCESSOR["MossTTSDelayProcessor"]
        USER_MSG["UserMessage"]
        ASST_MSG["AssistantMessage"]
        
        PROCESSOR --> USER_MSG
        PROCESSOR --> ASST_MSG
    end
    
    AUTOMODEL --> MODEL
    PROCESSOR -.->|"prepares BatchFeature for"| MODEL
```

**Diagram: MossTTSLocal Code Entity Space**

### 5.2 Processor and Messages

The `MossTTSDelayProcessor` (reused across variants) handles the transformation of text and audio into the unified format [moss_tts_local/processing_moss_tts.py:148]().

*   **UserMessage**: Encapsulates text, reference audio, and generation instructions [moss_tts_local/processing_moss_tts.py:54](). It uses an internal template to format metadata into a structured string [moss_tts_local/processing_moss_tts.py:65-82]().
*   **AssistantMessage**: Represents the generated output, containing the resulting `audio_codes_list` [moss_tts_local/processing_moss_tts.py:124-133]().

**Sources**: [moss_tts_local/modeling_moss_tts.py:34-186](), [moss_tts_local/processing_moss_tts.py:48-145]()

---

## 6. Evaluation & Performance

The **MossTTSLocal-1.7B** achieves state-of-the-art results on zero-shot TTS benchmarks:

| Metric | Result (Seed-TTS-Eval) |
| :--- | :--- |
| **EN SIM (Speaker Similarity)** | **0.7342** (Highest among open-source models) |
| **ZH SIM (Speaker Similarity)** | **0.7882** (Highest among open-source models) |
| **EN WER (Word Error Rate)** | **1.85%** |
| **ZH CER (Char Error Rate)** | **1.20%** |

**Conclusion**: MossTTSLocal excels in objective reconstruction metrics and speaker identity preservation, making it the ideal choice for research, quality-critical applications, and bitrate-sensitive environments [moss_tts_local/README.md:79-88]().

---

## 7. Architecture Comparison

| Aspect | MossTTSLocal | MossTTSDelay |
| :--- | :--- | :--- |
| **Structure** | Temporal + Depth Transformers | Single Transformer (Multi-head) |
| **Scheduling** | Per-step Synchronous Blocks | Delay-Pattern Scheduling |
| **Bitrate** | Variable (via Dropout) | Fixed (usually full depth) |
| **Streaming** | Naturally streaming-friendly | Requires alignment buffering |
| **Best For** | Research, Quality Benchmarks | Production, Long-form Stability |

**Sources**: [moss_tts_local/README.md:94-100]()

---

