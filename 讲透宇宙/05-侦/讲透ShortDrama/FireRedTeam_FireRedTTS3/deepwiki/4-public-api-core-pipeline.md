<!-- source: DeepWiki mcp.deepwiki.com · repo FireRedTeam/FireRedTTS3 · page 4 Public API: Core Pipeline · fetched 2026-11-12 -->

# Public API: Core Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- fireredtts3/core.py

</details>



The **Core Pipeline** represents the top-level interface of the FireRedTTS3 system. It encapsulates the complex orchestration of text processing, neural audio generation, and post-processing into two primary user-facing classes: `FireRedTTS3` (Base) and `FireRedTTS3Instruct`. These classes inherit from `TextFrontendMixin` to provide a unified text normalization and segmentation strategy before passing data to the underlying LLM-DiT backends.

### System Orchestration Overview

The core classes serve as the glue between the **Natural Language Space** (raw user text and instructions) and the **Code Entity Space** (tokenizers, diffusion models, and vocoders). 

The following diagram illustrates how the `FireRedTTS3` classes coordinate these subsystems:

**Core Pipeline Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        InputText["Raw Text Input"]
        AudioPrompt["Reference Audio (Optional)"]
        Instruction["Natural Language Instruction (Instruct Only)"]
    end

    subgraph "Core Pipeline (fireredtts3/core.py)"
        Frontend["TextFrontendMixin._apply_frontend"]
        Loop["Segmented Synthesis Loop"]
        Stitch["cross_fade stitching"]
    end

    subgraph "Code Entity Space"
        TN["TextNormalizer (LLM/WeText)"]
        LLM["FireRedTTS3BaseCore / FireRedTTS3InstructCore"]
        DiT["DiT (Diffusion Transformer)"]
        Vocoder["RedAE (Audio Autoencoder)"]
    end

    InputText --> Frontend
    Frontend --> TN
    TN --> Loop
    AudioPrompt --> Loop
    Instruction --> Loop
    Loop --> LLM
    LLM --> DiT
    DiT --> Vocoder
    Vocoder --> Stitch
    Stitch --> FinalAudio["Final Waveform (24kHz)"]
```
Sources: [fireredtts3/core.py:72-192](), [fireredtts3/core.py:194-207]()

---

### TextFrontendMixin: The Processing Engine

All user-facing classes utilize `TextFrontendMixin` to ensure consistent text handling. This mixin manages the transition from raw strings to cleaned, normalized, and segmented sentences suitable for the autoregressive LLM backbone.

| Feature | Implementation | Description |
| :--- | :--- | :--- |
| **Language Detection** | `_detect_lang` | Uses `FastText` via `LlmTextNormalizer` to identify the input locale [fireredtts3/core.py:115-120](). |
| **Normalization (TN)** | `_normalize_text` | A fallback chain: `LLM-based TN` $\rightarrow$ `WeText` (Chinese/English) $\rightarrow$ `Raw Text` [fireredtts3/core.py:122-143](). |
| **Segmentation** | `_apply_frontend` | Splits long paragraphs into manageable segments based on token counts or character limits to prevent LLM context overflow [fireredtts3/core.py:145-192](). |

Sources: [fireredtts3/core.py:72-192]()

---

### Synthesis and Stitching

Because the LLM backbone has a finite context window, long texts are processed in a segmented loop. The pipeline generates audio for each segment independently and then joins them using a linear cross-fade to ensure smooth transitions and avoid audible clicks.

**Stitching Logic**
The `cross_fade` function [fireredtts3/core.py:47-69]() calculates a linear ramp to blend the tail of segment $A$ with the head of segment $B$.

```mermaid
graph LR
    subgraph "Segment Stitching (cross_fade)"
        A["Segment A"]
        B["Segment B"]
        Ramp["Linear Ramp (torch.linspace)"]
        Overlap["Overlap = (A_tail * fade_out) + (B_head * fade_in)"]
        
        A --> Overlap
        B --> Overlap
        Ramp --> Overlap
        Overlap --> Final["Concatenated Result"]
    end
```
Sources: [fireredtts3/core.py:47-69]()

---

### User-Facing Classes

The FireRedTTS3 library provides two main entry points depending on the desired task:

#### 1. FireRedTTS3 (Base)
Designed for **Zero-Shot Voice Cloning** (In-Context Learning). It takes a short audio prompt and a target text to replicate the speaker's identity and prosody without further instruction.
*   **Key Method**: `generate()`
*   **Details**: For parameters, inference tuning (seed, cfg), and the synthesis loop, see **[FireRedTTS3 Base: Zero-Shot Voice Cloning](#4.1)**.

#### 2. FireRedTTS3Instruct
Designed for **Instruction-Driven Tasks**. It extends the base capabilities by allowing natural language control over voice design and fine-grained editing of existing audio.
*   **Key Methods**: `generate_tts()`, `generate_voice_design()`, `generate_semantic_edit()`, `generate_acoustic_edit()`.
*   **Details**: For ChatML prompt composition and specific task logic, see **[FireRedTTS3Instruct: Instruction-Driven Tasks](#4.2)**.

Sources: [fireredtts3/core.py:194-195](), [fireredtts3/core.py:228-229]()

---

