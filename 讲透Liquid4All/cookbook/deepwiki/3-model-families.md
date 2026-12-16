<!-- source: DeepWiki mcp.deepwiki.com · repo Liquid4All/cookbook · page 3 Model Families · fetched 2026-11-26 -->

# Model Families

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [examples/audio-transcription-cli/README.md](examples/audio-transcription-cli/README.md)
- [examples/audio-transcription-cli/examples.sh](examples/audio-transcription-cli/examples.sh)
- [examples/audio-transcription-cli/src/audio_transcription_cli/__init__.py](examples/audio-transcription-cli/src/audio_transcription_cli/__init__.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/config.py](examples/audio-transcription-cli/src/audio_transcription_cli/config.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py](examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py](examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/transcribe.py](examples/audio-transcription-cli/src/audio_transcription_cli/transcribe.py)
- [finetuning/notebooks/grpo_with_trl_ifstruct.ipynb](finetuning/notebooks/grpo_with_trl_ifstruct.ipynb)

</details>



This page provides a high-level overview of the Liquid Foundation Model (LFM) families. LFMs are a new generation of generative and bidirectional AI models designed for high performance and efficiency, particularly on edge devices like laptops, phones, and IoT hardware [README.md:17-18]().

For detailed specifications and implementation guides, please refer to the specific child pages:
*   [Text-to-Text Models](#3.1) — Document LFM2 and LFM2.5 text models including Base, Instruct, Thinking, and Tool variants.
*   [Vision-Language Models](#3.2) — Document LFM2-VL / LFM2.5-VL models for image understanding, OCR, and visual reasoning.
*   [Audio Models](#3.3) — Document LFM2-Audio and LFM2.5-Audio models for speech recognition, text-to-speech, and conversation.
*   [Encoder Models](#3.4) — Document the LFM2.5-Encoder bidirectional encoder family (230M/350M, 8k context) and classification tasks.

---

## Model Family Hierarchy

The Liquid AI ecosystem is categorized by modality and reasoning capability. While LFM2 introduced the core hybrid architecture, LFM2.5 expands these capabilities with advanced reasoning (`Thinking`), native audio processing, multimodal vision, and bidirectional encoder representations.

```mermaid
graph TB
    subgraph "Liquid_Foundation_Models"
        direction TB
        LFM_Text["LFM_Text_Family"]
        LFM_Vision["LFM_Vision_Family"]
        LFM_Audio["LFM_Audio_Family"]
        LFM_Encoder["LFM_Encoder_Family"]
    end

    subgraph "Text_Variants"
        LFM_Text --> BaseInstruct["Base_Instruct"]
        LFM_Text --> ThinkingCoT["Thinking_CoT"]
        LFM_Text --> ToolAgentic["Tool_Agentic"]
    end

    subgraph "Vision_Variants"
        LFM_Vision --> Vl16["LFM2.5-VL-1.6B"]
        LFM_Vision --> Vl3["LFM2-VL-3B"]
    end

    subgraph "Audio_Variants"
        LFM_Audio --> Audio15["LFM2.5-Audio-1.5B"]
    end

    subgraph "Encoder_Variants"
        LFM_Encoder --> Enc350["LFM2.5-Encoder-350M"]
        LFM_Encoder --> Enc230["LFM2.5-Encoder-230M"]
    end
```
**Diagram: High-level Model Categorization by Modality**

Sources: [README.md:31-100]()

---

## Text-to-Text Models

The text family includes models ranging from 350M to 24B parameters. These models are optimized for on-device deployment using frameworks like `llama.cpp` and the `LEAP SDK` [README.md:17-18](). Variants include the standard instruction-following models, Chain-of-Thought reasoning models (`Thinking`), and API orchestration models (`Tool`).

For details, see [Text-to-Text Models](#3.1).

Sources: [README.md:39-42](), [finetuning/scripts/unsloth-sft-lfm2.5.py:102-105]()

---

## Vision-Language Models (VLM)

LFM2-VL and LFM2.5-VL models bridge the gap between visual perception and textual reasoning. Ranging from 450M to 3B parameters, they are used for tasks such as OCR, real-time video captioning, and structured data extraction from images [README.md:37-37](), [README.md:54-54]().

For details, see [Vision-Language Models](#3.2).

Sources: [README.md:37-37](), [README.md:54-54](), [examples/vl-webgpu-demo/README.md:40-44]()

---

## Audio Models

The Audio family consists of native multimodal models that handle audio input and output directly, rather than relying on separate STT/TTS pipelines. This allows for lower latency and real-time conversation. LFM2.5-Audio-1.5B supports interleaved audio-text conversations, Automatic Speech Recognition (ASR), and Text-to-Speech (TTS) [README.md:38-38](), [README.md:53-53]().

For details, see [Audio Models](#3.3).

Sources: [README.md:38-38](), [README.md:53-53](), [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:15-32]()

---

## Encoder Models

Unlike generative LFMs, the LFM2.5-Encoder family provides bidirectional representations optimized for tasks such as document classification, embedding generation, and multi-label categorization [README.md:27-27](). Available in 230M and 350M parameter variants with an 8k context window, these models are integrated with specialized fine-tuning workflows [README.md:27-27]().

For details, see [Encoder Models](#3.4).

Sources: [README.md:27-28]()

---

## Bridging Capabilities to Code

The following diagram maps specific model families to the primary application examples and code entry points found in this cookbook repository.

```mermaid
graph LR
    subgraph "Model_Space"
        M1["LFM2.5-1.2B-Thinking"]
        M2["LFM2.5-Audio-1.5B"]
        M3["LFM2.5-VL-1.6B"]
        M4["LFM2.5-Encoder-350M"]
    end

    subgraph "Code_Entity_Space"
        C1["examples/flight-search-assistant/"]
        C2["examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py"]
        C3["examples/vl-webgpu-demo/"]
        C4["examples/lfm-encoder-classification/"]
    end

    M1 --> C1
    M2 --> C2
    M3 --> C3
    M4 --> C4
```
**Diagram: Association of Model Families to Code Entry Points**

Sources: [README.md:35-58](), [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:15-32]()

---

## Deployment and Optimization

The choice of model family is closely tied to the target deployment architecture:
*   **Mobile (iOS/Android):** Use the `LEAP Edge SDK` for optimized NPU/GPU execution on edge devices [README.md:61-61]().
*   **Browser:** Use `WebGPU` and `ONNX Runtime Web` for zero-install client-side inference [README.md:48-48]().
*   **Local Server/CLI:** Use `llama.cpp` with specialized GGUF runner binaries for local CPU/GPU workloads [README.md:38-38](), [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:15-32]().

Sources: [README.md:17-61](), [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:15-32]()

---

