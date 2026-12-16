<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/VibeVoice · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Figures/MOS-preference.png](Figures/MOS-preference.png)
- [Figures/VibeVoice.jpg](Figures/VibeVoice.jpg)
- [Figures/VibeVoice_logo.png](Figures/VibeVoice_logo.png)
- [Figures/VibeVoice_logo_white.png](Figures/VibeVoice_logo_white.png)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [demo/web/index.html](demo/web/index.html)

</details>



## Purpose and Scope

VibeVoice is a family of open-source frontier voice AI models developed by Microsoft, encompassing both **Automatic Speech Recognition (ASR)** and **Text-to-Speech (TTS)** capabilities. This document introduces the core architectural philosophy shared across the VibeVoice family, details the primary model variants—including new streaming ASR capabilities—and provides a technical map of the system's capabilities and implementation strategies.

Sources: [README.md:54-58](), [README.md:27-27]()

## What is VibeVoice

VibeVoice represents a shift toward unified, long-form audio processing. Unlike traditional speech systems that process audio in short, disconnected chunks, VibeVoice is designed for **holistic sequence modeling**. It can handle up to 60 minutes of audio in a single pass for ASR or generate consistent multi-speaker audio for TTS.

### Key Capabilities

*   **Long-form Context**: Support for up to 64K token context windows in ASR tasks [README.md:35-35]().
*   **Rich Transcription**: Joint ASR, diarization, and timestamping (Who, When, What) [README.md:35-35]().
*   **Streaming ASR**: Real-time transcription that emits text per audio chunk while audio is still arriving [README.md:39-39]().
*   **Low Latency TTS**: Real-time streaming TTS with ~200ms first-audible-token latency [README.md:44-44]().
*   **Multilingual Support**: Native support for over 50 languages in ASR and 9+ languages in TTS [README.md:36-36](), [README.md:42-42]().

## Shared Architectural Philosophy

The VibeVoice family is built on a unified technical foundation: **Continuous Speech Tokenizers** combined with a **Next-Token Diffusion** framework.

### The Next-Token Diffusion Framework

VibeVoice leverages a Large Language Model (LLM) backbone (typically from the Qwen2.5 family) to provide high-level semantic understanding and dialogue flow. This is coupled with a diffusion head that generates high-fidelity acoustic details.

**Conceptual Model Architecture**
```mermaid
graph TD
    subgraph "Input Space"
        A["Audio Input (ASR)"]
        T["Text Input (TTS)"]
    end

    subgraph "Tokenization Layer"
        ST["Semantic Tokenizer<br/>(Captures speech semantics)"]
        AT["Acoustic Tokenizer<br/>(7.5 Hz frame rate)"]
    end

    subgraph "Backbone LLM"
        Q["Qwen2.5 Backbone<br/>(0.5B / 1.5B / 7B)"]
    end

    subgraph "Generation Head"
        DH["Diffusion Head<br/>(Next-token diffusion)"]
    end

    A --> ST
    A --> AT
    ST --> Q
    AT --> Q
    T --> Q
    Q --> DH
    DH --> Output["High-Fidelity Audio / Rich Text"]

    style Q stroke-width:4px
```

**Key Technical Components:**
1.  **Continuous Speech Tokenizers**: Operating at an ultra-low frame rate of **7.5 Hz**, these tokenizers (Acoustic and Semantic) preserve audio fidelity while drastically reducing the computational cost of long sequences [README.md:58-58]().
2.  **Backbone LLM**: Models utilize Qwen2.5 variants to understand context. For example, `VibeVoice-ASR-7B` uses a 7B parameter backbone to handle complex multilingual transcriptions [README.md:67-67]().
3.  **Diffusion Head**: Instead of discrete token prediction, VibeVoice uses a diffusion-based approach to model the continuous acoustic space, ensuring natural-sounding results [README.md:58-58]().

Sources: [README.md:54-58]()

## Model Variants

VibeVoice is released in distinct variants optimized for different task directions and scales.

### Model Comparison Table

| Model Variant | Scale | Primary Task | Key Feature | HF Access |
| :--- | :--- | :--- | :--- | :--- |
| **VibeVoice-ASR-7B** | 7B | Speech-to-Text | 60-min single-pass; Rich Transcription | [HF Link](https://huggingface.co/microsoft/VibeVoice-ASR) |
| **VibeVoice-ASR-Streaming** | 7B | Streaming ASR | Continuous transcription; Hotwords support | [HF Link](https://huggingface.co/microsoft/VibeVoice-ASR-Streaming-7B) |
| **VibeVoice-ASR-BitNet** | 7B | CPU ASR | Quantized (I8_S + I2_S) for Edge CPU | [HF Link](https://huggingface.co/microsoft/VibeVoice-ASR-BitNet) |
| **VibeVoice-TTS-1.5B** | 1.5B | Text-to-Speech | 90-min multi-speaker synthesis | [HF Link](https://huggingface.co/microsoft/VibeVoice-1.5B) |
| **VibeVoice-Realtime-0.5B** | 0.5B | Streaming TTS | ~200ms latency; Streaming text input | [HF Link](https://huggingface.co/microsoft/VibeVoice-Realtime-0.5B) |

Sources: [README.md:27-29](), [README.md:65-71]()

### 1. VibeVoice-ASR (Batch & Streaming)
Designed for long-form transcription, these models perform ASR, speaker diarization, and timestamping simultaneously. The **Streaming** variant emits text per audio chunk as speech arrives [README.md:39-39](). Both support **Customized Hotwords**, allowing users to provide technical terms or names to improve recognition accuracy in specialized domains [README.md:35-35]().

### 2. VibeVoice-ASR-BitNet
An edge-optimized version of the ASR model compressed from 4.62 GB to 1.58 GB. It enables real-time inference (RTF < 1) on standard CPUs using 3+ threads without requiring a GPU [README.md:29-29]().

### 3. VibeVoice-Realtime-0.5B
Optimized for speed, this variant uses an interleaved windowed generation design to achieve sub-second latency (~200ms first token). It is ideal for interactive AI agents and supports streaming text input [README.md:44-44]().

## System Implementation Map

The following diagram bridges the high-level concepts to the specific code entities found within the repository.

**Code Entity Mapping**
```mermaid
graph LR
    subgraph "Logical Systems"
        ASR_System["ASR Batch/Streaming"]
        TTS_System["Realtime TTS Service"]
    end

    subgraph "Code Entities"
        V_ASR["VibeVoiceASRForConditionalGeneration"]
        V_STREAM["VibeVoiceStreamingForConditionalGeneration"]
        V_PROC["VibeVoiceTokenizerProcessor"]
        V_CONFIG["VibeVoiceConfig"]
    end

    V_CONFIG --> V_ASR
    V_CONFIG --> V_STREAM
    V_PROC --> ASR_System
    V_ASR --> ASR_System
    V_STREAM --> TTS_System
    
    ASR_System -.->|Env Var| FFMPEG_LIMIT["VIBEVOICE_FFMPEG_MAX_CONCURRENCY"]
    TTS_System -.->|Frontend| WEB_UI["demo/web/index.html"]
```

Sources: [README.md:33-39](), [demo/web/index.html:1-4]()

## Responsible AI and Licensing

VibeVoice is released under the **MIT License** [LICENSE:1-21](). 

The project adheres to strict **Responsible AI Guidelines**. Microsoft removed the VibeVoice-TTS synthesis code from the public repository in September 2025 following discoveries of use cases inconsistent with research intent [README.md:47-47](). Security vulnerabilities should be reported through official Microsoft channels rather than public GitHub issues [SECURITY.md:8-12]().

Sources: [LICENSE:1-21](), [README.md:47-47](), [SECURITY.md:8-12]()

---

