<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-Music3 · page 1 MiniMax Music 3 — Overview · fetched 2026-12-14 -->

# MiniMax Music 3 — Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [figures/Music3.png](figures/Music3.png)
- [figures/logo.svg](figures/logo.svg)
- [figures/music3.0-Architecture-Diagram.png](figures/music3.0-Architecture-Diagram.png)

</details>



**MiniMax Music 3** is a high-performance music generation system capable of creating complete, structurally coherent songs up to five minutes in length [README.md:18-20](). The system produces 32 kHz, 16-bit stereo WAV audio featuring expressive vocals and evolving arrangements [README.md:22-22]().

The core innovation of MiniMax Music 3 is its **Hybrid-LM** architecture, which separates long-range musical structure from local acoustic details, and a **Continuous Hidden-State Synthesis** path that preserves richer audio information than discrete tokens alone [README.md:51-63]().

### System Architecture
The generation pipeline follows a hierarchical approach, moving from natural language instructions to discrete semantic tokens, and finally to continuous waveform synthesis.

**High-Level Flow:**
1.  **Input**: The user provides **Lyrics** (with optional section tags like `[Chorus]`) and a **Music Description** [README.md:38-41]().
2.  **Hybrid-LM**:
    *   **Global LLM (8B)**: An 8B parameter model (initialized from Qwen3-8B) that predicts the first RVQ codebook to model long-range semantics [README.md:53-58]().
    *   **Local LLM (0.6B)**: A 0.6B parameter model that predicts the remaining seven acoustic codebooks to restore fine-grained detail [README.md:53-58]().
3.  **Synthesis**: The final hidden states of both LLMs are fused and passed through a **Flow Matching** module (2.4B) and a **Flow-VAE Decoder** (123M) to produce the final audio [README.md:64-80]().

#### Natural Language to Code Entity Mapping
The following diagram illustrates how conceptual components map to specific system entities and deployment configurations.

**System Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Input"
        A["Lyrics & Section Tags"]
        B["Music Description"]
    end

    subgraph "Code Entity Space (Hybrid-LM)"
        C["Global LLM (8B)"]
        D["Local LLM (0.6B)"]
        E["RVQ Tokenizer (8 Layers)"]
        
        C -- "predicts" --> E1["Semantic Codebook (16,384)"]
        D -- "predicts" --> E2["Acoustic Codebooks (7 x 1,024)"]
    end

    subgraph "Synthesis Path"
        F["Hidden-state Fusion"]
        G["Flow Matching (2.4B)"]
        H["Flow-VAE Decoder (123M)"]
    end

    A & B --> C
    C & D --> F
    F --> G --> H
    H --> I["32 kHz Stereo WAV"]
```
Sources: [README.md:51-89]()

### Operational Pipeline
When deployed via the REST API, the system maps these components across multiple GPUs to handle the computational load of the 8B and 2.4B parameter modules.

**Deployment & API Pipeline**
```mermaid
graph LR
    subgraph "API Endpoint: /v1/audio/speech"
        REQ["JSON Request"]
        INS["instructions"]
        INP["input (lyrics)"]
    end

    subgraph "GPU 0: Autoregressive Generation"
        GLB["Qwen3-8B Global LLM"]
        LOC["0.6B Local LLM"]
    end

    subgraph "GPU 1: Waveform Synthesis"
        FM["Flow Matching (2.4B)"]
        VAE["Flow-VAE Decoder"]
    end

    REQ --> INS & INP
    INS & INP --> GLB
    GLB --> LOC
    LOC -- "Fused Hidden States" --> FM
    FM --> VAE
    VAE --> OUT["minimax_music3.wav"]
```
Sources: [README.md:99-129]()

### Structured Control
For precise music generation, the system utilizes a **Structured Caption** format. This format organizes the `instructions` parameter into three distinct categories to ensure the model follows both global style and temporal development [README.md:43-49]().

| Section | Key Elements |
| :--- | :--- |
| **Global Metadata** | Genre, subgenre, BPM, key, scale, emotional progression, and production profile. |
| **Vocal Details** | Gender, timbre, performance style, harmonies, and vocal effects. |
| **Arrangement** | Instruments, groove, percussion, textures, and spatial effects. |

### Navigation
To explore specific areas of the MiniMax Music 3 system, refer to the following pages:

*   **[Model Architecture & Generation Pipeline](#1.1)**: Details on the RVQ tokenization, the training of the Hybrid-LM, and the mathematics of Flow Matching and Flow-VAE synthesis.
*   **[Serving & REST API](#1.2)**: Technical guide for deploying the model using `sgl-omni`, managing multi-GPU environments, and detailed API request/response specifications.
*   **[music-caption-rewriter Skill](#2)**: Documentation for the agent skill that transforms simple user prompts into the high-quality Structured Captions required for optimal generation.
*   **[Genre Reference Library](#3)**: The database of 1,000+ templates and genre routing rules used to provide stylistic consistency.

Sources: [README.md:43-50](), [README.md:91-129]()

---

