<!-- source: DeepWiki mcp.deepwiki.com · repo FireRedTeam/FireRedTTS3 · page 8 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- fireredtts3/campp/DTDNN.py
- fireredtts3/llm/dit.py
- fireredtts3/llm/fireredtts3_base.py
- fireredtts3/llm/fireredtts3_instruct.py
- fireredtts3/llm/patch_encoder.py
- fireredtts3/llm/rotary_embedding.py
- fireredtts3/redae/redae.py
- fireredtts3/utils/chatml.py
- fireredtts3/utils/text_tokenizer.py

</details>



This glossary defines technical terms, architectural components, and domain-specific concepts used within the FireRedTTS3 codebase. It serves as a reference for engineers to map conceptual terminology to specific implementation details and classes.

## Core Architectural Components

### RedAE (Audio Autoencoder)
The neural vocoder and feature extractor used to bridge the gap between continuous waveforms and discrete-like latent representations. It performs both encoding (audio to latents) and decoding (latents to audio).
*   **Implementation**: `RedAE` class in [fireredtts3/redae/redae.py:236-247]().
*   **Encoding**: Patchifies 24kHz audio and uses Qwen3-based transformer blocks with CLS-token downsampling to produce 64-dimensional latents at 25Hz [fireredtts3/redae/redae.py:81-102]().
*   **Decoding**: Uses an `ISTFTHead` to reconstruct the waveform from latents via Inverse Short-Time Fourier Transform [fireredtts3/redae/redae.py:182-205]().

### LLM Backbone
 the autoregressive (AR) transformer core that predicts the next "patch" of audio hidden states based on a prefix of text and history audio.
*   **Base Variant**: `FireRedTTS3BaseCore` uses a `Qwen3Model` for causal modeling [fireredtts3/llm/fireredtts3_base.py:92-134]().
*   **Instruct Variant**: `FireRedTTS3InstructCore` uses `Qwen3ForCausalLM` to support text-based CoT (Chain of Thought) planning and instruction following [fireredtts3/llm/fireredtts3_instruct.py:94-133]().

### DiT (Diffusion Transformer)
A flow-matching decoder that takes the hidden states from the LLM Backbone and denoises audio latent patches.
*   **Implementation**: `DiT` class in [fireredtts3/llm/dit.py:152-175]().
*   **Mechanism**: Uses `DiTBlock` modules containing Attention, Convolution (for temporal bias), and Feed-Forward layers, modulated by timestep embeddings via `adaLN_modulation` [fireredtts3/llm/dit.py:90-119]().

### PatchEncoder
A module that aggregates multiple `RedAE` latent frames into a single token suitable for the LLM Backbone's input sequence.
*   **Implementation**: `PatchEncoder` in [fireredtts3/llm/patch_encoder.py:9-40]().
*   **Operation**: It reshapes input latents into groups defined by `patch_size` (default 4), prepends a `[CLS]` token, and processes them through `DiTBlocks` before projecting the `[CLS]` token to the LLM's hidden dimension [fireredtts3/llm/patch_encoder.py:41-64]().

### CAM++ Speaker Embedding
A 512-dimensional vector representing speaker identity, extracted from reference audio.
*   **Implementation**: `CAMPPlus` model in [fireredtts3/campp/DTDNN.py:58-118]().
*   **Wrapper**: `CamppEmbedding` handles Mel-filterbank extraction and model inference [fireredtts3/campp/campp.py:14-23]().

---

## Data Flow and Terminology

### Natural Language to Code Entity Mapping

The following diagram maps the logical synthesis flow to the specific classes and methods in the codebase.

**Synthesis Pipeline Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
    A["Input Text & Audio Prompt"]
    B["Instruction (Instruct Model)"]
    end

    subgraph "Code Entity Space (fireredtts3/core.py)"
    C["FireRedTTS3.generate()"]
    D["FireRedTTS3Instruct.generate_voice_design()"]
    end

    subgraph "Model Backbone (fireredtts3/llm/)"
    E["FireRedTTS3BaseCore._backbone_one_step()"]
    F["FireRedTTS3BaseCore._flow_one_step()"]
    G["PatchEncoder.forward()"]
    H["DiT.forward()"]
    end

    subgraph "Audio Processing (fireredtts3/redae/)"
    I["RedAE.encode()"]
    J["RedAE.decode()"]
    end

    A --> C
    B --> D
    C --> I
    I --> G
    G --> E
    E --> F
    F --> H
    H --> J
```
**Sources**: [fireredtts3/core.py:100-145](), [fireredtts3/llm/fireredtts3_base.py:143-189](), [fireredtts3/redae/redae.py:252-270]()

### Key Domain Terms

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Latents** | The continuous 64-dim representations produced by RedAE. | `redae_dim` in [fireredtts3/llm/fireredtts3_base.py:56]() |
| **Patch** | A group of 4 latent frames (160ms of audio) treated as a single unit by the LLM. | `patch_size` in [fireredtts3/llm/patch_encoder.py:16]() |
| **Flow-Matching** | The ODE-based generative framework used in the DiT to transform noise to latents. | `_flow_one_step` in [fireredtts3/llm/fireredtts3_base.py:156]() |
| **ChatML** | The prompt format used to interleave text and audio placeholders for the Instruct model. | `convert_to_chatml` in [fireredtts3/utils/chatml.py:10]() |
| **TN (Text Normalization)** | The process of converting symbols/numbers to spoken words (e.g., "100" -> "one hundred"). | `TextNormalizer` in [fireredtts3/utils/llm_tn/text_normalizer.py:24]() |
| **RoPE** | Rotary Positional Embeddings used in attention layers for relative position awareness. | `RotaryEmbedding` in [fireredtts3/llm/rotary_embedding.py:8]() |

---

## System Interaction Diagram

This diagram bridges the conceptual "User Task" to the underlying "Code Modules".

**User Task to Code Module Bridge**
```mermaid
graph LR
    subgraph "User Interaction"
    Task1["Voice Cloning"]
    Task2["Voice Design"]
    Task3["Speech Editing"]
    end

    subgraph "Frontend & Utils"
    FE["TextFrontendMixin"]
    TN["TextNormalizer"]
    ML["chatml.py"]
    end

    subgraph "Neural Backends"
    LLM["Qwen3Model"]
    DIT_MOD["DiT"]
    AE["RedAE"]
    CP["CAMPPlus"]
    end

    Task1 --> FE
    Task2 --> ML
    Task3 --> ML
    FE --> TN
    TN --> LLM
    ML --> LLM
    LLM --> DIT_MOD
    CP --"spk_emb"--> DIT_MOD
    DIT_MOD --> AE
```
**Sources**: [fireredtts3/core.py:30-45](), [fireredtts3/utils/chatml.py:80-117](), [fireredtts3/llm/fireredtts3_base.py:118-126]()

---

## Technical Constants

*   **Sample Rate**: 24,000 Hz for the main synthesis pipeline [fireredtts3/redae/redae.py:88]().
*   **Latent Frequency**: 25 Hz (one 64-dim vector per 40ms) [fireredtts3/redae/redae.py:100]().
*   **Speaker Embedding Dim**: 512 [fireredtts3/campp/DTDNN.py:61]().
*   **LLM Hidden Size**: 2048 (Qwen3-1.7B) [fireredtts3/llm/fireredtts3_base.py:30]().
*   **Stop Threshold**: Probability threshold (default 0.5) to terminate AR generation [fireredtts3/llm/fireredtts3_base.py:246]().

**Sources**: [fireredtts3/redae/redae.py:81-110](), [fireredtts3/llm/fireredtts3_base.py:20-50](), [fireredtts3/campp/DTDNN.py:58-80]()