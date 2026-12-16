<!-- source: DeepWiki mcp.deepwiki.com · repo QwenAudio/CosyVoice · page 1 CosyVoice Overview · fetched 2026-11-19 -->

# CosyVoice Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [FAQ.md](FAQ.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [asset/dingding.png](asset/dingding.png)
- [cosyvoice/__init__.py](cosyvoice/__init__.py)
- [cosyvoice/cli/__init__.py](cosyvoice/cli/__init__.py)
- [examples/libritts/cosyvoice/path.sh](examples/libritts/cosyvoice/path.sh)
- [requirements.txt](requirements.txt)

</details>



CosyVoice is an advanced large language model (LLM) based text-to-speech (TTS) system designed for high-quality, zero-shot multilingual speech synthesis [README.md:13-14](). It provides a unified framework for voice cloning, instruction-following synthesis, and cross-lingual speech generation with industry-leading naturalness and prosody [README.md:16-20]().

### Key Capabilities

*   **Zero-Shot Voice Cloning**: Generates speech in the style of any speaker using only a short reference audio clip [README.md:15]().
*   **Multilingual & Cross-Lingual Support**: Supports 9 languages (Chinese, English, Japanese, Korean, German, Spanish, French, Italian, Russian) and over 18 Chinese dialects [README.md:15]().
*   **Instruction-Following**: Allows fine-grained control over emotions, speed, volume, and dialects through natural language instructions or tags [README.md:20]().
*   **Bi-Streaming Inference**: Achieves ultra-low latency (as low as 150ms) by supporting both text-in and audio-out streaming [README.md:19]().
*   **High Fidelity**: Utilizes a multi-stage pipeline involving an LLM for token generation, Conditional Flow Matching (CFM) for acoustic modeling, and a HiFTNet vocoder for waveform synthesis [README.md:13, README.md:48-58]().

### Model Variants

CosyVoice has evolved through three major iterations, each improving upon stability and performance:

| Variant | Parameters | Highlights |
| :--- | :--- | :--- |
| **CosyVoice 1.0** | 300M | Base model for SFT and Instruct modes; introduced flow matching [README.md:9, README.md:48-58](). |
| **CosyVoice 2.0** | 0.5B | Improved stability and multilingual support; added vLLM and TensorRT support [README.md:7, README.md:40-44](). |
| **CosyVoice 3.0** | 0.5B | State-of-the-art (SOTA) consistency and prosody; supports RL-tuned variants for better naturalness [README.md:5, README.md:13, README.md:80-81](). |

### System Architecture Overview

The following diagram illustrates the high-level data flow from input text to synthesized waveform, mapping conceptual stages to the primary code entities responsible for orchestration.

**CosyVoice Inference Pipeline**
```mermaid
graph TD
    subgraph "Input Layer"
        Text["Input Text / Instructions"]
        Ref["Reference Audio (Zero-shot)"]
    end

    subgraph "Frontend [cosyvoice/frontend/]"
        FE["CosyVoiceFrontEnd"]
        TTSFRD["ttsfrd / wetext (Normalization)"]
        SPE["EmbeddingExtractor (CAM++)"]
        TKN["SpeechTokenExtractor (Whisper)"]
    end

    subgraph "Model Core [cosyvoice/cli/cosyvoice.py]"
        AVM["AutoModel / CosyVoiceModel"]
        LLM["TransformerLM / Qwen2LM"]
        CFM["MaskedDiffWithXvec (Flow Matching)"]
        VOC["HiFTGenerator (Vocoder)"]
    end

    Text --> FE
    Ref --> SPE
    Ref --> TKN
    FE --> TTSFRD
    TTSFRD --> AVM
    SPE --> AVM
    TKN --> AVM
    AVM --> LLM
    LLM --> CFM
    CFM --> VOC
    VOC --> Output["Synthesized Audio"]
```
**Sources:** [README.md:13-20](), [README.md:58-60](), [requirements.txt:23-41]()

### Repository Structure

The repository is organized to support both research (training) and production (inference/serving).

**Code Entity Mapping**
```mermaid
graph LR
    Root["/"] --> Bin["bin/ (Training Entrypoints)"]
    Root --> CLI["cli/ (Inference Wrappers)"]
    Root --> Frontend["frontend/ (Normalization & Embeddings)"]
    Root --> Runtime["runtime/ (FastAPI, gRPC, Triton)"]
    Root --> Models["models/ (LLM, Flow, Vocoder Modules)"]
    Root --> Utils["utils/ (Common Helpers)"]

    Bin --> Train["train.py"]
    CLI --> CM["CosyVoiceModel"]
    CLI --> AM["AutoModel"]
    Models --> TLM["TransformerLM"]
    Models --> CFM["MaskedDiffWithXvec"]
    Models --> HIFT["HiFTGenerator"]
```
**Sources:** [README.md:58-60](), [examples/libritts/cosyvoice/path.sh:3](), [FAQ.md:5]()

### Documentation Map

For detailed technical information, please refer to the following child pages:

*   **[Getting Started & Quick Inference](#1.1)**: Installation steps, environment setup (Conda, `requirements.txt`), and basic usage of `example.py` and the Gradio WebUI.
*   **[Inference Modes & API Reference](#1.2)**: Comprehensive guide to `AutoModel` methods, including `inference_sft`, `inference_zero_shot`, and `inference_instruct`, along with streaming configurations.

**Sources:** [README.md:84-132](), [requirements.txt:1-42](), [FAQ.md:1-17]()

---

