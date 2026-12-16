<!-- source: DeepWiki mcp.deepwiki.com · repo OpenMOSS/MOSS-TTSD · page 9 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- README_zh.md
- generation_utils.py
- legacy/v0.7/README.md
- scripts/fuse_moss_tts_delay_with_codec.py
- scripts/processing_moss_tts_delay_with_codec.py

</details>



This page provides definitions and technical context for codebase-specific terms, jargon, and domain concepts used throughout the MOSS-TTSD project. It is intended for onboarding engineers to understand the relationship between the mathematical concepts of the model and their concrete implementation in the code.

## Core Concepts

### MossTTSDelay
The primary 8-billion parameter dialogue generation model. It is built upon a Qwen-based foundation and is designed to transform text scripts into multi-speaker conversational audio [README.md:29-36](). Unlike traditional TTS models that focus on single-speaker monologues, MossTTSDelay is architected to handle the rhythm, turn-taking, and persona maintenance of up to 5 speakers [README.md:39-43]().

### MOSS-Audio-Tokenizer (XY-Tokenizer)
A neural audio codec system that serves as the bridge between raw audio waveforms and discrete tokens. It uses a 32kHz high-quality output and provides both semantic and acoustic representations [README.md:49-52]().
*   **Implementation:** The model architecture includes encoders, a ResidualVQ (Residual Vector Quantization) block, and a Vocos-based vocoder for waveform reconstruction.
*   **Code Pointer:** Initialized via `AutoProcessor` using the `codec_path` parameter [README.md:106-110]().

### Delay-Pattern
The specific token interleaving strategy used by the model to handle multiple codebooks from the audio codec. In a multi-codebook setup (where $N$ codebooks represent different levels of acoustic detail), the delay pattern shifts tokens in time so that the model can predict them sequentially or in parallel streams while maintaining temporal alignment.
*   **Implementation:** Managed during inference through the `MossTTSDelayWithCodecProcessor` which handles unified code generation [scripts/processing_moss_tts_delay_with_codec.py:101-105]().

### Speaker Tags
Specialized tokens (e.g., `[S1]`, `[S2]`, `[S3]`, `[S4]`, `[S5]`) used to denote different participants in a dialogue script. These tags instruct the model to switch its internal state to the corresponding speaker's identity and prosody [README.md:39-43]().
*   **Normalization:** The `normalize_text` function converts various numeric formats (like `[1]`) into standard `[S1]` tags [generation_utils.py:12-14]().
*   **Merging:** Consecutive identical tags are merged to ensure clean generation sequences [generation_utils.py:155-176]().

---

## Code Entity Mapping

The following diagram maps high-level system components to their specific class and function implementations within the repository.

**System to Code Entity Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Text Script"]
        B["Reference Audio"]
        C["Dialogue Generation"]
    end

    subgraph "Code Entity Space"
        A -->|"normalize_text()"| D["generation_utils.py"]
        B -->|"encode_audios_from_wav()"| E["AutoProcessor"]
        C -->|"MossTTSDelay"| F["language_model"]
        
        E --> G["MOSS-Audio-Tokenizer"]
        F --> H["lm_heads (Multi-Codebook)"]
        
        D --> I["_merge_consecutive_speaker_tags"]
    end
    
    subgraph "Deployment Entities"
        J["SGLang Fusion"] --> K["fuse_moss_tts_delay_with_codec.py"]
        K --> L["MossTTSDelayWithCodecProcessor"]
    end
```
**Sources:** [README.md:101-122](), [generation_utils.py:12-76](), [scripts/fuse_moss_tts_delay_with_codec.py:24-29]()

---

## Technical Terms & Jargon

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **Continuation Workflow** | The process of providing reference audio and its transcript as a "prefix" so the model continues generating in that specific voice. | [README.md:89-91]() |
| **Zero-Shot Voice Cloning** | Synthesizing a new speaker's voice using only 10-20 seconds of unseen reference audio without fine-tuning. | [README.md:43-43]() |
| **SGLang Fusion** | The process of merging the `MossTTSDelay` model weights with the `codec_model` weights into a single checkpoint for optimized inference. | [scripts/fuse_moss_tts_delay_with_codec.py:18-20]() |
| **ResidualVQ (RVQ)** | A quantization technique where audio is represented by multiple layers (codebooks) of indices, each refining the residual error of the previous. | [scripts/processing_moss_tts_delay_with_codec.py:75-77]() |
| **TTFA** | Time-to-First-Audio. An optimization metric for streaming inference to minimize the delay before the first chunk of audio is heard. | [README.md:53-53]() |

---

## Data Flow: From Script to Waveform

This diagram illustrates the internal data flow, highlighting how text and audio prompts are processed by the core classes.

**Dialogue Generation Data Flow**
```mermaid
sequenceDiagram
    participant U as User Input (JSONL)
    participant P as MossTTSDelayWithCodecProcessor
    participant M as MossTTSDelay (LLM)
    participant C as MOSS-Audio-Tokenizer (Codec)
    
    U->>P: Text + Prompt Audio
    Note over P: normalize_text()
    P->>C: encode_audios_from_wav()
    C-->>P: Audio Tokens (Codebooks)
    P->>M: Unified Input Tokens (Text + Audio)
    Note over M: Generate next tokens via Delay-Pattern
    M-->>P: Predicted Audio Tokens
    P->>C: detokenize / decode()
    C-->>U: Final Waveform (32kHz)
```
**Sources:** [README.md:146-180](), [scripts/processing_moss_tts_delay_with_codec.py:82-125](), [generation_utils.py:12-57]()

---

## Evaluation and Parameters

### Sampling Arguments
The model uses standard LLM sampling parameters, but with specific defaults tuned for audio prosody. These are resolved in a priority chain: CLI Arguments > `generation_config.json` > Hardcoded Fallbacks [generation_utils.py:194-217]().
*   **Temperature:** Controls the diversity of the prosody (Default: 1.1) [generation_utils.py:197-197]().
*   **Top_P:** Nucleus sampling to ensure high-probability token selection (Default: 0.9) [generation_utils.py:198-198]().
*   **Repetition Penalty:** Prevents the model from getting stuck in acoustic loops (Default: 1.1) [generation_utils.py:200-200]().

### Special Tokens
*   `[laugh]` / `[笑]`: Tokens used to trigger expressive laughter in the output [generation_utils.py:29-30]().
*   `audio_start_token` / `audio_end_token`: Boundary markers used in the unified sequence to separate text from acoustic data [scripts/processing_moss_tts_delay_with_codec.py:27-28]().

**Sources:** [generation_utils.py:194-217](), [scripts/processing_moss_tts_delay_with_codec.py:24-36]()