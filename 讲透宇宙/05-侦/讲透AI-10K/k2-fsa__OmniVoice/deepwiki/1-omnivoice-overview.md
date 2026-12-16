<!-- source: DeepWiki mcp.deepwiki.com · repo k2-fsa/OmniVoice · page 1 OmniVoice Overview · fetched 2026-11-19 -->

# OmniVoice Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/OmniVoice.ipynb](docs/OmniVoice.ipynb)
- [docs/community-projects.md](docs/community-projects.md)
- [docs/tips.md](docs/tips.md)
- [omnivoice/__init__.py](omnivoice/__init__.py)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



OmniVoice is a state-of-the-art zero-shot multilingual Text-to-Speech (TTS) model supporting more than 600 languages [README.md:17-23](). It is built on a novel diffusion language model architecture that operates over discrete audio tokens, delivering high-quality speech synthesis with superior inference speeds—achieving Real-Time Factors (RTF) as low as 0.025 (40x faster than real-time) [README.md:17-30]().

The system is designed for versatility, offering three distinct generation modes: **Voice Cloning**, **Voice Design**, and **Auto Voice**. It also supports advanced features like inline non-verbal sounds (e.g., `[laughter]`) and fine-grained pronunciation control via Pinyin or phonemes [README.md:23-30]().

### Key Capabilities

*   **Zero-Shot Multilingual TTS**: Supports over 600 languages, providing the broadest language coverage among current zero-shot models [README.md:23-25]().
*   **Voice Cloning**: High-fidelity cloning of a target speaker from a short (3–10s) reference audio clip [README.md:26](), [README.md:143]().
*   **Voice Design**: Generates unique voices based on natural language descriptions (instruct strings) covering gender, age, pitch, style (e.g., whisper), and accents/dialects [README.md:27](), [README.md:151-155]().
*   **Fast Inference**: Optimized diffusion-style architecture allows for rapid generation on both NVIDIA GPUs and Apple Silicon [README.md:29-30](), [README.md:44-62]().

### Architecture Summary

OmniVoice utilizes a diffusion language model architecture. The core model, represented by the `OmniVoice` class, leverages a Qwen-based LLM backbone to perform iterative unmasking and diffusion over multi-codebook discrete audio tokens [README.md:30](), [omnivoice/__init__.py:22-26]().

#### System Logic Flow
The following diagram illustrates how high-level concepts map to specific code entities within the OmniVoice repository.

**Diagram: Logic to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        ["Voice Cloning"] -- "ref_audio" --> D
        ["Voice Design"] -- "instruct" --> D
        ["Auto Voice"] -- "text only" --> D
    end

    subgraph "Code Entity Space"
        D["model.generate()"]
        E["OmniVoice Class"]
        F["OmniVoiceGenerationConfig"]
        G["Whisper ASR (load_asr=True)"]
    end

    E -- "from_pretrained()" --> D
    D -- "uses" --> F
    D -- "optional transcription" --> G
    
    style E stroke-width:4px
    style D stroke-width:4px
```
**Sources:** [README.md:113-180](), [omnivoice/__init__.py:22-26](), [docs/OmniVoice.ipynb:50-51]()

### Technical Components

The codebase is organized into several functional areas:
1.  **Inference Engine**: Managed via the `OmniVoice` class, supporting `from_pretrained()` loading and the `generate()` API which returns `np.ndarray` audio at 24 kHz [README.md:118-133]().
2.  **CLI Tools**: Entrypoints for single inference (`omnivoice-infer`), batch processing (`omnivoice-infer-batch`), and a Gradio web interface (`omnivoice-demo`) [pyproject.toml:57-60]().
3.  **Data Pipeline**: Tools for converting raw audio into discrete tokens and WebDataset shards for scalable training [pyproject.toml:40]().
4.  **Evaluation Suite**: A framework for measuring Word Error Rate (WER), Speaker Similarity (SIM-o), and Naturalness (UTMOS) [pyproject.toml:48-55]().

**Diagram: System Component Overview**
```mermaid
graph LR
    subgraph "User Interfaces"
        ["omnivoice-infer"] --> API
        ["omnivoice-demo"] --> API
        API["OmniVoice.generate()"]
    end

    subgraph "Core Model"
        API --> Backbone["Qwen Backbone"]
        Backbone --> Config["OmniVoiceConfig"]
        Backbone --> Diff["Diffusion Logic"]
    end

    subgraph "Data & Training"
        WDS["WebDataset"] --> Trainer["OmniTrainer"]
        Trainer --> Backbone
    end
```
**Sources:** [README.md:17-30](), [pyproject.toml:32-44](), [pyproject.toml:57-60](), [omnivoice/__init__.py:22-26]()

### Child Pages Map

For detailed technical documentation on specific aspects of OmniVoice, please refer to the following child pages:

| Page | Description |
| :--- | :--- |
| **[Getting Started](#1.1)** | Installation via `pip` or `uv`, hardware requirements (NVIDIA/Apple Silicon), and quick-start code examples for all generation modes. |
| **[Supported Languages](#1.2)** | Detailed overview of the 600+ supported languages and how to specify language IDs during inference. |

---
**Sources:** [README.md:1-201](), [pyproject.toml:1-97](), [omnivoice/__init__.py:1-29]()

---

