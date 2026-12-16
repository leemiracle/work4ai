<!-- source: DeepWiki mcp.deepwiki.com · repo buxuku/SmartSub · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Changelog/v3.3.0-release-note.md](Changelog/v3.3.0-release-note.md)
- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [README_JA.md](README_JA.md)
- [docs/docs/changelog.md](docs/docs/changelog.md)
- [docs/docs/features/toolbox.md](docs/docs/features/toolbox.md)
- [docs/docs/guides/engines/qwen3-asr.md](docs/docs/guides/engines/qwen3-asr.md)
- [docs/docs/intro/introduction.md](docs/docs/intro/introduction.md)
- [docs/docs/intro/quickstart.md](docs/docs/intro/quickstart.md)
- [main/helpers/engines/qwenParams.ts](main/helpers/engines/qwenParams.ts)
- [main/helpers/toolbox/audioExtractor.ts](main/helpers/toolbox/audioExtractor.ts)
- [main/helpers/toolbox/bilingualSubtitles.ts](main/helpers/toolbox/bilingualSubtitles.ts)
- [main/helpers/toolbox/embeddedSubtitleExtractor.ts](main/helpers/toolbox/embeddedSubtitleExtractor.ts)
- [main/helpers/toolbox/encodingDetector.ts](main/helpers/toolbox/encodingDetector.ts)
- [main/helpers/toolbox/ipcToolboxHandlers.ts](main/helpers/toolbox/ipcToolboxHandlers.ts)
- [main/helpers/toolbox/subtitleConverter.ts](main/helpers/toolbox/subtitleConverter.ts)
- [main/helpers/toolbox/subtitleSync.ts](main/helpers/toolbox/subtitleSync.ts)
- [main/helpers/toolbox/videoCompressor.ts](main/helpers/toolbox/videoCompressor.ts)
- [renderer/components/resources/QwenModelSection.tsx](renderer/components/resources/QwenModelSection.tsx)
- [resources/WechatIMG428.png](resources/WechatIMG428.png)

</details>



SmartSub (妙幕) is an open-source desktop application built on Electron and Next.js (utilizing Nextron) that provides a comprehensive, end-to-end media localization pipeline: **ASR (Speech-to-Text) → Translation → Proofreading → Dubbing & TTS → Video Composition & Burn-in**. Designed for offline-first operation with local models (`whisper.cpp`, `faster-whisper`, and `sherpa-onnx` variants like FunASR, Qwen3-ASR, FireRedASR, and Parakeet), SmartSub ensures user files remain local while supporting hardware acceleration across NVIDIA CUDA, AMD/Intel Vulkan, and Apple Silicon CoreML/Metal [README.md:27-32](), [README_EN.md:27-32]().

For installation instructions, prebuilt binaries, and development setup, see [Installation and Setup](#1.1). For directory layout, contribution workflows, and OpenSpec proposals, see [Repository Layout and Contributor Workflow](#1.2).

Sources: [README.md:27-32](), [README_EN.md:27-32]()

## Purpose and End-to-End Pipeline

SmartSub orchestrates media localization through modular processing stages. Users can execute individual tools (such as subtitle synchronization, video trimming, or audio extraction) via the offline toolbox [main/helpers/toolbox/ipcToolboxHandlers.ts:62-156]() or run batched pipelines from the task launchpad [docs/docs/intro/quickstart.md:10-23]().

```mermaid
graph TD
    Input[""InputMedia / Subtitles""] --> Transcribe[""TranscriptionStage: whisper.cpp / FunASR / Qwen3-ASR / Parakeet""]
    Transcribe --> Translate[""TranslationStage: 20+ Providers / Ollama""]
    Translate --> Proofread[""ProofreadingWorkbench: Virtualized UI & AI Polish""]
    Proofread --> Dub[""DubbingWorkbench: TTS & Voice Cloning""]
    Dub --> Compose[""VideoMergeStage: FFmpeg Burn-in / Soft-mux""]
    
    subgraph CodeSpace[""Code Entities & Modules""]
        QwenParams[""buildQwenParams() [main/helpers/engines/qwenParams.ts:45-48]""]
        SyncEngine[""executeSubtitleSync() [main/helpers/toolbox/subtitleSync.ts:95-97]""]
        ToolboxIPC[""setupToolboxHandlers() [main/helpers/toolbox/ipcToolboxHandlers.ts:62-62]""]
    end

    Transcribe -.-> QwenParams
    Proofread -.-> SyncEngine
    Input -.-> ToolboxIPC
```

Sources: [README.md:44-98](), [README_EN.md:44-99](), [main/helpers/engines/qwenParams.ts:45-48](), [main/helpers/toolbox/subtitleSync.ts:95-97](), [main/helpers/toolbox/ipcToolboxHandlers.ts:62-62]()

## Technology Stack and Architecture Overview

SmartSub is architected using **Electron** for native desktop integration and **Next.js / Nextron** for the React-based renderer interface. Communication between the renderer process UI (such as `QwenModelSection` [renderer/components/resources/QwenModelSection.tsx:60-62]()) and the main process services occurs via structured IPC channels registered in modular handler files [main/helpers/toolbox/ipcToolboxHandlers.ts:62-62]().

```mermaid
graph TD
    RendererUI[""RendererUI (Next.js / Nextron)""] --> IPCBridge[""Window.ipc.invoke / on""]
    IPCBridge --> MainProcess[""Electron Main Process""]
    
    MainProcess --> ToolHandlers[""setupToolboxHandlers() [main/helpers/toolbox/ipcToolboxHandlers.ts:62-62]""]
    MainProcess --> QwenLogic[""QwenModelSection / qwenParams.ts [main/helpers/engines/qwenParams.ts:45-48]""]
    MainProcess --> SyncLogic[""executeSubtitleSync() [main/helpers/toolbox/subtitleSync.ts:95-97]""]
    
    ToolHandlers --> FileSystem[""Local File System / FFmpeg""]
    QwenLogic --> Storage[""Electron Store / Model Catalog""]
    SyncLogic --> FileSystem
```

Sources: [README.md:1-32](), [renderer/components/resources/QwenModelSection.tsx:60-62](), [main/helpers/engines/qwenParams.ts:45-48](), [main/helpers/toolbox/subtitleSync.ts:95-97](), [main/helpers/toolbox/ipcToolboxHandlers.ts:62-62]()

## Child Pages & Navigation

Detailed documentation for specific subsystems is organized into the following child pages:

- [Installation and Setup](#1.1) — Binary installation, development commands (`yarn dev`), native addons, and mirror configurations.
- [Repository Layout and Contributor Workflow](#1.2) — Directory structure (`main/`, `renderer/`, `types/`, `scripts/`), OpenSpec workflow, and `.cursor` rules.

Sources: [README.md:120-140](), [README_EN.md:120-140]()

---

