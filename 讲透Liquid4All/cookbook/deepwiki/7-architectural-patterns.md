<!-- source: DeepWiki mcp.deepwiki.com · repo Liquid4All/cookbook · page 7 Architectural Patterns · fetched 2026-11-26 -->

# Architectural Patterns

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



This page catalogs reusable architectural patterns demonstrated across the Liquid AI Cookbook repository. Each pattern addresses a specific system design concern: client privacy via local-first execution [examples/audio-transcription-cli/README.md:73-75](), multi-step reasoning through agentic loops [README.md:39](), cross-modal unification [README.md:37-40](), standardized tool integration via Model Context Protocol (MCP) [README.md:41](), computational efficiency via dual-model roles [README.md:41](), responsive interfaces through real-time token streaming [README.md:61-62](), and strict safety/routing guarantees via classifier-guided deterministic control [README.md:84]().

Because this is a parent page, it provides a high-level overview of each pattern. For deep technical details, refer to the respective child pages: [Local-First Inference](#7.1), [Agentic Workflows](#7.2), [Multi-Modal Processing](#7.3), [Model Context Protocol (MCP)](#7.4), [Dual-Model Orchestration](#7.5), [Streaming Generation](#7.6), and [Classifier-Guided Deterministic Control](#7.7).

---

## 7.1 Local-First Inference

The local-first inference pattern ensures absolute user privacy, zero cloud API costs, and full offline functionality by running open-weight Liquid Foundation Models (LFMs) directly on user hardware (laptops, desktops, mobile devices, and browsers) [README.md:17](). By utilizing lightweight inference runtimes such as `llama.cpp` [examples/audio-transcription-cli/README.md:94](), ONNX Runtime Web [README.md:48](), and the LEAP Edge SDK [README.md:61](), applications process sensitive user inputs without transmitting data to external servers [examples/audio-transcription-cli/README.md:73-75]().

For comprehensive architectural design, quantization strategies, and hardware acceleration guides, see [Local-First Inference](#7.1).

### Diagram: Natural Language Space to Code Entity Space (Local Inference Pipeline)

Title: Local Inference Pipeline Architecture

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        AudioInput["User Audio Recording (.wav/.mp3)"]
        TranscribedText["Raw Speech Transcript"]
    end
    
    subgraph CodeEntitySpace["Code Entity Space"]
        ConfigEntity["Config<br/>examples/audio-transcription-cli/src/audio_transcription_cli/config.py:10"]
        DownloaderEntity["ModelDownloader<br/>examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:15"]
        WrapperEntity["LFM2AudioWrapper<br/>examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py:12"]
        BinaryExec["llama-liquid-audio-cli<br/>examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:22"]
    end
    
    AudioInput --> ConfigEntity
    ConfigEntity --> DownloaderEntity
    DownloaderEntity --> BinaryExec
    WrapperEntity --> BinaryExec
    BinaryExec --> TranscribedText
```

Sources: [examples/audio-transcription-cli/src/audio_transcription_cli/config.py:10-11](), [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:15-22](), [examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py:12-13]()

---

## 7.2 Agentic Workflows

Agentic workflows implement iterative multi-step reasoning loops where small language models evaluate user requests, invoke structured tools, ingest tool outputs, and refine their responses until the objective is satisfied [README.md:39](). Small models (`LFM2-350M`, `LFM2.5-1.2B-Thinking`) leverage precise prompt engineering, section tags (`<datetime>`, `<rules>`), and constraint compression to maintain stable trajectories during complex tool execution cycles [README.md:39]().

For detailed flowcharts, state management mechanics, and agent prompt design, see [Agentic Workflows](#7.2).

### Diagram: Natural Language Space to Code Entity Space (Agentic Execution Loop)

Title: Agentic Execution Loop Architecture

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        UserPrompt["User Query with Tool Intent"]
        FinalAnswer["Synthesized Final Response"]
    end
    
    subgraph CodeEntitySpace["Code Entity Space"]
        TranscribeMod["transcribe.py<br/>main() / cli()"]
        WrapperMod["LFM2AudioWrapper<br/>transcribe_audio_file()"]
        SubprocessRun["subprocess.run()<br/>model execution"]
    end
    
    UserPrompt --> TranscribeMod
    TranscribeMod --> WrapperMod
    WrapperMod --> SubprocessRun
    SubprocessRun --> FinalAnswer
```

Sources: [examples/audio-transcription-cli/src/audio_transcription_cli/transcribe.py:14-22](), [examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py:33-45]()

---

## 7.3 Multi-Modal Processing

Multi-modal processing patterns unify vision, audio, and text modalities within cohesive application runtimes [README.md:37-40](). Examples like the audio transcription CLI [examples/audio-transcription-cli/README.md:7](), live video captioning [README.md:54](), and the audio car cockpit [README.md:40]() demonstrate how multimodal projectors (`mmproj`), audio vocoders, and speaker tokenizers interface with GGUF runtimes to process non-text inputs efficiently on edge hardware [examples/audio-transcription-cli/README.md:101-105]().

For detailed data pipeline specifications and multi-modal tensor handling, see [Multi-Modal Processing](#7.3).

Sources: [README.md:37-40](), [examples/audio-transcription-cli/README.md:101-105]()

---

## 7.4 Model Context Protocol (MCP)

The Model Context Protocol (MCP) establishes a standardized client-server interface for exposing external tool ecosystems, file system operations, and databases to LFM agents [README.md:41](). By decoupling tool servers (implemented in TypeScript or Python) from the core agent runner via JSON-RPC stdio transports, applications can dynamically discover, curate, and execute dozens of specialized tools safely.

For server specification details and tool surface curation, see [Model Context Protocol (MCP)](#7.4).

Sources: [README.md:41]()

---

## 7.5 Dual-Model Orchestration

Dual-model orchestration solves the accuracy and context bottleneck in complex environments by deploying specialized model tiers: a large, high-capacity model (e.g., `LFM2-24B-A2B`) handles high-level task planning and response synthesis, while a fine-tuned router model (e.g., `LFM2.5-1.2B-Router-FT`) handles fast, precise tool selection [README.md:41](). This separation of concerns preserves context efficiency and maximizes execution accuracy.

For benchmark data and orchestration pipeline topologies, see [Dual-Model Orchestration](#7.5).

Sources: [README.md:41]()

---

## 7.6 Streaming Generation

Streaming generation patterns deliver immediate, token-by-token feedback to user interfaces, ensuring responsive desktop, mobile, and web applications [README.md:61-62](). By leveraging server-sent events or native SDK conversation streams, applications stream partial outputs asynchronously while managing low-latency display mechanics (such as typewriter effects) [examples/audio-transcription-cli/src/audio_transcription_cli/transcribe.py:101-105]().

For streaming API specifications across llama.server and the LEAP Edge SDK, see [Streaming Generation](#7.6).

Sources: [README.md:61-62](), [examples/audio-transcription-cli/src/audio_transcription_cli/transcribe.py:101-105]()

---

## 7.7 Classifier-Guided Deterministic Control

Classifier-guided deterministic control restricts language models strictly to feature extraction and classification roles, delegating all routing decisions, tool gating, and response composition to hard-coded deterministic logic [README.md:84](). This pattern eliminates non-deterministic hallucinations in mission-critical workflows, as exemplified by the Telco Triage reference application and encoder classification pipelines [README.md:84]().

For architectural breakdowns of classifier heads, state reducers, and deterministic answer composers, see [Classifier-Guided Deterministic Control](#7.7).

Sources: [README.md:84]()

---

