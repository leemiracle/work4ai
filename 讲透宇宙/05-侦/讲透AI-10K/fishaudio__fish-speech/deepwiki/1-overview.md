<!-- source: DeepWiki mcp.deepwiki.com · repo fishaudio/fish-speech · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/en/index.md](docs/en/index.md)
- [docs/zh/index.md](docs/zh/index.md)

</details>



## Purpose and Scope

Fish Speech is an advanced, LLM-based multilingual text-to-speech (TTS) and voice-cloning system designed to bridge natural language text input with high-fidelity audio waveform generation [README.md:1-44](). It supports dozens of languages, low-latency production streaming, precise prosody manipulation via inline natural-language tags, and zero-shot voice cloning [README.md:84-98]().

This page serves as the high-level parent overview of the system. For deeper technical explorations, please refer to the child pages:
- **System Architecture**: Detailed breakdown of S2-Pro's DualAR transformer and Drama 3's FishOmni MoE models, configuration detection, and unified runtimes. For details, see [System Architecture](#1.1).
- **Project Structure**: Repository layout, key source directories (`fish_speech/`, `tools/`), configuration files, and tooling. For details, see [Project Structure](#1.2).

**Sources:** [README.md:1-121](), [docs/en/index.md:1-120]()

## Flagship Models

Fish Speech features two primary flagship model lines, both of which are automatically detected from their respective `config.json` files and served through a unified runtime and command-line interface [README.md:73-81]().

| Model | Size / Architecture | HuggingFace Weights | Primary Focus |
|-------|--------------------|---------------------|---------------|
| **Drama 3** | 35B-A3B (3B active per token, MoE) [README.md:77]() | [HuggingFace (`fishaudio/drama-3`)](https://huggingface.co/fishaudio/drama-3) [README.md:33-35]() | Multi-character scene production, multi-turn director revision, local audio editing/infilling, and long-form conversational synthesis [README.md:84-97](). |
| **S2-Pro** | 4B parameters (DualAR transformer) | [HuggingFace (`fishaudio/s2-pro`)](https://huggingface.co/fishaudio/s2-pro) [README.md:36-38]() | High-speed multilingual inference, zero-shot voice cloning, and production-grade streaming [README.md:116-121](). |

**Sources:** [README.md:73-81](), [docs/en/index.md:69-76]()

## Key Capabilities

The system provides a comprehensive suite of speech generation and editing capabilities:
- **Voice Cloning:** Rapid zero-shot voice cloning using 10–30 seconds of reference audio, achieving state-of-the-art cross-lingual cloning error rates (CER / WER) [README.md:93-97]().
- **Inline Natural-Language Tags:** Fine-grained control over emotion, prosody, and style using inline tags such as `[whisper]`, `[angry]`, and `[laughing]` [README.md:98]().
- **Multi-Speaker Production:** Native multi-speaker and script-style multi-character scene generation [README.md:88]().
- **Infilling and Local Editing:** Precise audio editing (e.g., replacing individual words or phrases) while preserving surrounding timbre and acoustic continuity (supported natively in Drama 3) [README.md:89]().
- **Streaming and Low Latency:** Production-grade streaming architectures supporting integration with advanced inference backends like SGLang-Omni and vLLM-Omni [README.md:63-65]().

**Sources:** [README.md:84-111](), [docs/en/index.md:80-107]()

## Licensing Notice

The codebase and its associated model weights are released under the **FISH AUDIO COMMUNITY LICENSE** (see `LICENSE`), while S2-Pro weights remain under the Fish Audio Research License [README.md:47-50](). Commercial use is subject to the revenue thresholds and licensing terms outlined in `LICENSE`.

**Sources:** [README.md:47-50](), [LICENSE:1-34]()

## Natural Language to Code Entity Mapping

The following diagrams map high-level natural language concepts and system features to their concrete code entities within the repository.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        LC["VoiceCloningAndInlining"]
        MC["MultiCharacterSceneAndRevision"]
    end

    subgraph "CodeEntitySpace"
        Engine["TTSInferenceEngine<br/>fish_speech/inference_engine/"]
        ModelMgr["ModelManager<br/>tools/api_server.py"]
        TextProc["FishTokenizer<br/>fish_speech/tokenizer.py"]
        ModelDir["fish_speech/models/"]
    end

    LC --> TextProc
    MC --> Engine
    Engine --> ModelMgr
    ModelMgr --> ModelDir
```
**Model and Component Mapping Diagram**

**Sources:** [README.md:73-81](), [fish_speech/inference_engine/]()

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL_Gen["TextToSpeechGeneration"]
    end

    subgraph "CodeEntitySpace"
        CLI["CLI Entrypoint<br/>tools/llama/generate.py"]
        API["API Server Routes<br/>tools/api_server.py"]
        Backbone["FishOmni / DualARTransformer<br/>fish_speech/models/"]
        Codec["DAC Decoder<br/>fish_speech/models/dac/"]
    end

    NL_Gen --> CLI
    NL_Gen --> API
    CLI --> Backbone
    API --> Backbone
    Backbone --> Codec
```
**Inference Pipeline Mapping Diagram**

**Sources:** [README.md:55-81](), [tools/api_server.py]()

---

