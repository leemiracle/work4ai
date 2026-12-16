<!-- source: DeepWiki mcp.deepwiki.com · repo jianchang512/pyvideotrans · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [cli.py](cli.py)
- [docs/README_CN.md](docs/README_CN.md)
- [docs/about.md](docs/about.md)
- [sp.py](sp.py)
- [test.py](test.py)
- [videotrans/configure/contants.py](videotrans/configure/contants.py)
- [videotrans/translator/_minimax.py](videotrans/translator/_minimax.py)

</details>



**pyVideoTrans** is a comprehensive open-source video translation and dubbing tool designed to convert videos from one language to another. It provides a complete automated workflow that integrates speech recognition, subtitle translation, multi-role AI dubbing, and audio-video synchronization.

Sources: [README.md:9-21](), [sp.py:1-8]()

## Purpose and Capabilities

The application serves as a bridge between diverse AI technologies, offering a unified interface for both local offline models and mainstream online APIs.

- **🎥 Fully Automatic Video Translation**: A one-click workflow encompassing Speech Recognition (ASR) -> Subtitle Translation -> Speech Synthesis (TTS) -> Video Synthesis [README.md:32-32]().
- **🎙️ Transcription & Diarization**: Batch converts media to SRT subtitles with support for **Speaker Diarization** to distinguish between different speakers [README.md:33-33]().
- **🗣️ Multi-Role Dubbing & Voice Cloning**: Assigns distinct AI voices to different speakers and supports zero-shot voice cloning using models like **F5-TTS, CosyVoice, and GPT-SoVITS** [README.md:34-35]().
- **🖥️ Interactive Editing**: Features an interactive pipeline where users can pause and manually proofread results at the recognition, translation, or dubbing stages [README.md:40-40]().
- **💻 Headless Operation**: Includes a robust Command Line Interface (CLI) for server deployment and batch processing [README.md:41-42](), [cli.py:14-54]().

Sources: [README.md:28-44](), [cli.py:14-54]()

## System Architecture

The pyVideoTrans system is built with a modular architecture that separates the user interface from the core processing logic, managed through a multi-stage pipeline.

### Natural Language to Code Mapping
The following diagram bridges the high-level functional concepts to the specific code entities that implement them.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        User["User Interface"]
        Task["Translation Task"]
        Config["Configuration"]
    end

    subgraph "Code Entity Space"
        SP["sp.py (Entry)"]
        CLI["cli.py (Entry)"]
        MW["MainWindow (main_win.py)"]
        TC["TaskCfg (Task Configuration Dataclass)"]
        CFG["AppCfg / AppSettings (config.py)"]
        Worker["Worker Threads (9 Stages)"]
    end

    User --> SP
    User --> CLI
    SP --> MW
    CLI --> TC
    MW --> TC
    TC --> CFG
    TC --> Worker
```
Sources: [sp.py:146-163](), [cli.py:14-54](), [videotrans/configure/config.py:1-30]()

## Key Subsystems

The application is organized into several specialized systems that handle the complexities of media processing and AI service integration.

### Core Processing Pipeline
The core logic revolves around a 9-stage pipeline (prepare, recogn, diariz, trans, dubbing, align, recogn2pass, assembling, task_done) that coordinates various AI providers.

```mermaid
flowchart LR
    Input["Video/Audio"] --> ASR["Speech Recognition\n(Faster-Whisper, Qwen3-ASR)"]
    ASR --> MT["Machine Translation\n(DeepSeek, ChatGPT, Google)"]
    MT --> TTS["Text-to-Speech\n(Edge-TTS, CosyVoice, Azure)"]
    TTS --> Sync["Audio-Video Sync\n(FFmpeg, SpeedRate)"]
    Sync --> Output["Translated Video"]

    subgraph "Providers"
        ASR_P["BaseRecogn"]
        MT_P["BaseTrans"]
        TTS_P["BaseTTS"]
    end

    ASR -.-> ASR_P
    MT -.-> MT_P
    TTS -.-> TTS_P
```
Sources: [README.md:132-147](), [videotrans/configure/contants.py:41-61](), [videotrans/translator/_minimax.py:7-20]()

### Configuration & Settings
Settings are managed through persistent JSON files: `cfg.json` for global application settings and `params.json` for task-specific parameters. The system includes a sophisticated proxy management layer with a `no_proxy` whitelist for Chinese cloud providers to ensure stable API connectivity.
Sources: [videotrans/configure/contants.py:72-112](), [.gitignore:35-41]()

## Wiki Navigation

This wiki is structured to provide both high-level conceptual overviews and deep technical details:

- **[Installation and Setup](#1.1)** — Covers environment prerequisites (Python 3.10+, FFmpeg), dependency management with `uv`, and GPU acceleration (CUDA) configuration.
- **[Features and Capabilities](#1.2)** — Detailed breakdown of supported ASR, MT, and TTS providers, as well as the specialized utility toolkit.
- **[Architecture Overview](#1.3)** — In-depth look at the internal class structures, the 9-stage worker pipeline, and the cross-thread signaling system.

For developers looking to extend the system, please refer to the **Core System** and **Video Processing Pipeline** sections for implementation details on base classes like `BaseTrans` and `BaseTTS`.

Sources: [README.md:62-130](), [cli.py:15-180]()

---

