<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/VoxCPM · page 4 Core Concepts · fetched 2026-11-19 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/voxcpm/core.py](src/voxcpm/core.py)

</details>



This document explains the fundamental concepts and usage patterns in VoxCPM. It covers the key mechanisms that enable zero-shot voice cloning, voice design, text-to-speech generation, and parameter-based control. For detailed architecture information, see [Architecture](#5). For API-level documentation, see [Python API](#3.1).

## Overview

VoxCPM is a **tokenizer-free** text-to-speech system that generates speech by modeling continuous representations via an end-to-end **diffusion autoregressive architecture**. This design bypasses discrete tokenization to achieve highly natural synthesis.

**VoxCPM2** (the current major release) introduces several core advancements:
1. **Voice Design** — Creating new voices from natural language descriptions alone.
2. **Controllable Voice Cloning** — Adjusting the style (speed, emotion) of a cloned voice using text instructions.
3. **48kHz High-Fidelity Audio** — Native studio-quality output via an asymmetric `AudioVAEV2` [src/voxcpm/model/voxcpm2.py:28-30]().
4. **Multilingual Support** — Native support for 30 languages and various Chinese dialects.

Sources: [README.md:37-50](), [src/voxcpm/core.py:66-73]()

---

## Voice Cloning and Voice Design

VoxCPM2 offers three distinct modes for defining the vocal identity of the generated speech. These range from zero-shot replication of an existing speaker to the creative synthesis of a non-existent person.

### Generation Modes

| Mode | Input Requirements | Key Feature |
| :--- | :--- | :--- |
| **Voice Design** | Natural language description in `text` | Create a brand-new voice (e.g., "A middle-aged man with a deep, raspy voice"). |
| **Controllable Cloning** | `reference_wav_path` + optional style text | Clone a timbre from audio while steering emotion or pace via text. |
| **Ultimate Cloning** | `prompt_wav_path` + `prompt_text` | Seamlessly continue from reference audio, preserving every nuance (timbre, rhythm, style). |

### Data Flow for Voice Identity

```mermaid
graph TD
    subgraph "Input Space"
        RefWav["reference_wav_path<br/>(16kHz/48kHz Audio)"]
        Desc["Voice Description<br/>(Natural Language)"]
        PromptWav["prompt_wav_path<br/>(Reference Audio)"]
        PromptTxt["prompt_text<br/>(Transcript)"]
    end

    subgraph "Code Entity Space"
        VoxCPM["VoxCPM Class<br/>src/voxcpm/core.py"]
        V2Model["VoxCPM2Model<br/>src/voxcpm/model/voxcpm2.py"]
        LocEnc["VoxCPMLocEnc<br/>src/voxcpm/model/voxcpm2.py"]
        ZipEnh["ZipEnhancer<br/>src/voxcpm/zipenhancer.py"]
    end

    RefWav --> ZipEnh
    ZipEnh -->|"Cleaned 16k"| LocEnc
    Desc --> V2Model
    PromptWav --> LocEnc
    PromptTxt --> V2Model
    
    LocEnc -->|"Acoustic Context"| V2Model
    V2Model -->|"Diffusion Process"| AudioOut["48kHz Audio Output"]
```
**Diagram: Mapping Input Sources to Code Entities for Voice Identity**

For details on requirements for prompt audio and how the model captures vocal characteristics, see [Voice Cloning and Voice Design](#4.1).

Sources: [README.md:44-47](), [src/voxcpm/core.py:160-185](), [src/voxcpm/model/voxcpm2.py:12-25]()

---

## Text Input Modes

VoxCPM supports a wide range of text inputs, from standard multilingual prose to specialized phonetic controls.

### Input Formatting
- **Control Instructions**: In VoxCPM2, style or voice descriptions are passed as a parenthetical prefix in the `text` argument (e.g., `"(A cheerful young woman) Hello there!"`) [src/voxcpm/core.py:160-165]().
- **Phoneme Support**: Users can provide precise pronunciation using `{}` brackets for pinyin or phonetic markers.
- **Normalization**: The system utilizes a pipeline to handle numbers, abbreviations, and markdown cleaning before passing data to the language model backbone.

### Multilingual and Dialect Support
The system automatically detects and synthesizes 30 languages and various Chinese dialects (e.g., Cantonese, Sichuanese, Wu) without requiring explicit language tags [README.md:52-56]().

```mermaid
graph LR
    subgraph "Text Processing Pipeline"
        Raw["Raw Input Text"]
        Clean["clean_markdown()<br/>split_paragraph()"]
        Norm["TextNormalizer<br/>src/voxcpm/text_normalize.py"]
        
        Raw --> Clean
        Clean --> Norm
        Norm -->|"Normalized String"| LM["MiniCPMModel<br/>src/voxcpm/model/voxcpm.py"]
    end
```
**Diagram: Text Processing Flow in VoxCPM**

For details on formula support, control instruction syntax, and dialect handling, see [Text Input Modes](#4.2).

Sources: [README.md:43-56](), [src/voxcpm/core.py:160-162](), [src/voxcpm/model/voxcpm.py:20-25]()

---

## Generation Parameters

The synthesis process is governed by several parameters that trade off quality, speed, and adherence to the prompt.

### Key Parameters
- **`cfg_value`**: Controls Classifier-Free Guidance. Higher values (e.g., 2.0-3.0) force the model to follow the prompt/description more strictly, while lower values allow for more natural variation [src/voxcpm/core.py:173-175]().
- **`inference_timesteps`**: The number of steps for the diffusion process (e.g., 10 steps for speed, 20+ for quality) [src/voxcpm/core.py:176-178]().
- **`retry_badcase`**: A logic gate that detects "unstoppable speech" or synthesis failures and automatically retries the generation [src/voxcpm/core.py:192-194]().

### Parameter Summary Table

| Parameter | Recommended Range | Impact |
| :--- | :--- | :--- |
| `cfg_value` | 1.5 — 2.5 | Adherence to voice design/cloning vs. naturalness. |
| `inference_timesteps` | 5 — 25 | Generation speed vs. audio detail/clarity. |
| `max_len` | 10 — 4096 | Maximum length of generated acoustic features. |

For detailed trade-offs and recommended settings for specific use cases, see [Generation Parameters](#4.3).

Sources: [README.md:108-113](), [src/voxcpm/core.py:166-185](), [src/voxcpm/model/voxcpm.py:83-90]()

---

## Core Usage Patterns

The following table summarizes how the high-level `VoxCPM` class methods relate to the core concepts.

| Method | Concept | Description |
| :--- | :--- | :--- |
| `from_pretrained` | Model Loading | Factory method to load weights (VoxCPM1.5 or VoxCPM2) and denoisers [src/voxcpm/core.py:107-120](). |
| `generate` | Batch Synthesis | Synthesizes the full text and returns a single NumPy array [src/voxcpm/core.py:154-158](). |
| `generate_streaming` | Real-time Synthesis | Yields audio chunks as they are generated for low-latency playback [src/voxcpm/core.py:228-232](). |
| `build_prompt_cache` | Performance | Pre-calculates acoustic features for a voice to speed up subsequent generations [src/voxcpm/model/voxcpm.py:130-135](). |

Sources: [src/voxcpm/core.py:107-235](), [src/voxcpm/model/voxcpm.py:130-140]()

---

