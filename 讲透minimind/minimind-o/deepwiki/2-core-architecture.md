<!-- source: DeepWiki mcp.deepwiki.com · repo jingyaogong/minimind-o · page 2 Core Architecture · fetched 2026-11-26 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)
- [images/architecture.jpg](images/architecture.jpg)
- [images/input_token_layout.jpg](images/input_token_layout.jpg)
- [images/sequence_format.jpg](images/sequence_format.jpg)
- [model/model_minimind.py](model/model_minimind.py)
- [model/model_omni.py](model/model_omni.py)

</details>



The MiniMind-O architecture is designed as an end-to-end multimodal system that integrates text, audio, and vision into a unified processing pipeline. Unlike traditional cascaded systems (ASR + LLM + TTS), MiniMind-O connects multimodal signals directly at the hidden-state level, enabling low-latency streaming interactions and preserving prosodic information [README_en.md:55-63]().

The system is built upon a **Thinker-Talker dual-path** design. The "Thinker" serves as the primary reasoning engine (LLM), while the "Talker" branches off from an intermediate layer to generate speech tokens (Mimi codes) in parallel with text generation [README_en.md:92-93]().

### High-Level System Flow

The following diagram illustrates how input signals are processed through projectors into the shared embedding space and how the dual-path output is generated.

**MiniMind-O I/O Flow and Entity Mapping**
```mermaid
graph TD
    subgraph "Input Modalities"
        A["Audio (SenseVoice-Small)"] -- "MMAudioProjector" --> TS["Thinker Space"]
        V["Vision (SigLIP2)"] -- "MMVisionProjector" --> TS
        T["Text (Tokenizer)"] --> TS
    end

    subgraph "MiniMindOmni Model"
        TS --> THINKER["Thinker (MiniMindModel)"]
        THINKER -- "bridge_layer" --> TALKER["Talker (TalkerModule)"]
    end

    subgraph "Output Modalities"
        THINKER --> OUT_T["Text Tokens (lm_head)"]
        TALKER --> OUT_A["8-Layer Mimi Codes (TalkerHead)"]
    end

    style THINKER stroke-width:2px
    style TALKER stroke-width:2px
```
Sources: [model/model_omni.py:105-122](), [README_en.md:55-63](), [README_en.md:92-94]()

---

### 1. MiniMind Base LLM (Thinker)
The "Thinker" is the core language model backbone, based on the `MiniMindModel` [model/model_minimind.py:165-173](). It is a standard decoder-only Transformer featuring:
*   **Attention:** Grouped-Query Attention (GQA) [model/model_minimind.py:91-109]() with Rotary Positional Embeddings (RoPE) and YaRN scaling [model/model_minimind.py:62-78]().
*   **Normalization:** `RMSNorm` [model/model_minimind.py:50-60]() applied before attention and FFN blocks.
*   **Variants:** Supports both dense and Mixture-of-Experts (MoE) FFN layers via `MiniMindMoE` [model/model_minimind.py:146-163]().

For a deep dive into the transformer blocks and MoE gating, see [MiniMind Base LLM (model_minimind.py)](#2.1).

---

### 2. MiniMind-O Omni Extension
The `MiniMindOmni` class extends the base LLM to handle multimodal inputs and the dual-path output [model/model_omni.py:105-112](). 

*   **Multimodal Projectors:** Frozen encoders (SenseVoice for audio, SigLIP2 for vision) extract features which are mapped to the LLM's `hidden_size` via `MMAudioProjector` [model/model_omni.py:31-41]() and `MMVisionProjector` [model/model_omni.py:44-54]().
*   **The Talker Path:** A `TalkerModule` [model/model_omni.py:88-103]() branches from the Thinker at a specific `bridge_layer` (typically the middle layer) [model/model_omni.py:29-29](). It uses Multi-Token Prediction (MTP) to predict 8 layers of Mimi audio codes simultaneously using a `TalkerHead` with specialized adapters for each codebook layer [model/model_omni.py:57-65]().

For details on the bridge-layer mechanism and audio/vision injection, see [MiniMind-O Omni Extension (model_omni.py)](#2.2).

---

### 3. Tokenizer, Config, and Speaker Assets
The architecture relies on a unified configuration and specialized tokenization to handle modality-specific placeholders.
*   **Config:** `OmniConfig` [model/model_omni.py:10-29]() manages hyperparameters for both the Thinker and Talker, including the `bridge_layer` index and audio vocabulary sizes.
*   **Special Tokens:** The system uses reserved tokens like `<|audio_pad|>` (ID 16) and `<|image_pad|>` (ID 12) to represent multimodal segments within the text stream [model/model_omni.py:16-28]().
*   **Speaker Embeddings:** Audio generation is conditioned on 192-dimensional speaker vectors processed through `spk_proj` [model/model_omni.py:99-99]() to enable zero-shot voice cloning.

For details on the tokenization scheme and speaker asset management, see [Tokenizer, Config, and Speaker Assets](#2.3).

---

### Architectural Component Interaction

This diagram maps the logical architecture to specific code entities within `model_omni.py` and `model_minimind.py`.

**Code Entity Space Architecture**
```mermaid
graph LR
    subgraph "model_omni.py"
        OMNI["MiniMindOmni"]
        T_MOD["TalkerModule"]
        A_PROJ["MMAudioProjector"]
        V_PROJ["MMVisionProjector"]
        T_HEAD["TalkerHead"]
        T_EMB["TalkerEmbedding"]
    end

    subgraph "model_minimind.py"
        BASE["MiniMindModel (Thinker)"]
        BLOCK["MiniMindBlock"]
        MOE["MiniMindMoE"]
    end

    OMNI -- "contains (self.thinker)" --> BASE
    OMNI -- "contains (self.talker)" --> T_MOD
    OMNI -- "uses" --> A_PROJ
    OMNI -- "uses" --> V_PROJ
    
    BASE -- "composed of" --> BLOCK
    BLOCK -- "optional FFN" --> MOE
    
    T_MOD -- "predicts via" --> T_HEAD
    T_MOD -- "embeds via" --> T_EMB
    BASE -- "hidden state @ bridge_layer" --> T_MOD
```
Sources: [model/model_omni.py:88-122](), [model/model_minimind.py:165-200]()

---

