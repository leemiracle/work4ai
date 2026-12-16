# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [docs/docs/advanced/hardware-acceleration.md](docs/docs/advanced/hardware-acceleration.md)
- [docs/docs/download.md](docs/docs/download.md)
- [docs/docs/faq.md](docs/docs/faq.md)
- [docs/docs/intro/installation.md](docs/docs/intro/installation.md)
- [docs/docusaurus.config.ts](docs/docusaurus.config.ts)
- [docs/src/components/DownloadCards/index.tsx](docs/src/components/DownloadCards/index.tsx)
- [docs/src/pages/index.tsx](docs/src/pages/index.tsx)
- [electron-builder.yml](electron-builder.yml)
- [extraResources/addons/.gitkeep](extraResources/addons/.gitkeep)
- [main/helpers/buildInfo.ts](main/helpers/buildInfo.ts)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [renderer/components/toolbox/embeddedSubtitles/EmbeddedSubtitlePanel.tsx](renderer/components/toolbox/embeddedSubtitles/EmbeddedSubtitlePanel.tsx)
- [scripts/ensure-native.mjs](scripts/ensure-native.mjs)
- [scripts/fetch-sherpa-native.mjs](scripts/fetch-sherpa-native.mjs)
- [scripts/fetch-whisper-addon.mjs](scripts/fetch-whisper-addon.mjs)
- [scripts/inject-build-info.js](scripts/inject-build-info.js)
- [scripts/lib/native-download.mjs](scripts/lib/native-download.mjs)
- [yarn.lock](yarn.lock)

</details>



## Purpose and Scope

This document details the installation, development environment bootstrap, native addon retrieval, and system configuration for **SmartSub (妙幕)**. It covers both end-user deployment via prebuilt binaries across operating systems and developer workflows utilizing `yarn dev`, `yarn build`, and native addon fetch scripts (`scripts/fetch-whisper-addon.mjs`, `scripts/fetch-sherpa-native.mjs`).

Sources: [`package.json:10-17`](package.json), [`docs/docs/intro/installation.md:1-20`](docs/docs/intro/installation.md)

---

## System Requirements and Unified Package Architecture

As of version 3.x, SmartSub utilizes a **unified installation package per platform** instead of separate GPU-variant builds [docs/docs/intro/installation.md:18-20](). Hardware acceleration options (NVIDIA CUDA, Vulkan for AMD/Intel, and Apple CoreML/Metal) are dynamically detected and fetched post-installation or managed within the application runtime.

| Component | Minimum Requirement | Recommended |
|-----------|---------------------|------------|
| Operating System | Windows 10/11 (64-bit), macOS 11.0+, Linux x64 | Latest stable OS release |
| RAM | 4 GB | 8 GB+ for concurrent tasks and larger models |
| Disk Space | 1 GB (plus storage for downloaded ASR/TTS models) | 5 GB+ |
| GPU (Optional) | NVIDIA GPU / Apple Silicon / Vulkan-compatible | NVIDIA RTX series or Apple M-series |

Sources: [`docs/docs/intro/installation.md:10-20`](docs/docs/intro/installation.md)

---

## Package Selection and Download

End users can download prebuilt binaries from the official [Download Page](docs/docs/download.md) or GitHub Releases [`docs/docs/intro/installation.md:31`]. 

```mermaid
graph TD
    Start["User Selects Platform"] --> OS{"Operating System?"}
    OS -->|"Windows x64"| Win["windows-x64 (.exe)"]
    OS -->|"macOS Apple Silicon"| MacArm["mac-arm64 (.dmg / Homebrew)"]
    OS -->|"macOS Intel"| MacIntel["mac-x64 (.dmg)"]
    OS -->|"Linux x64"| Linux["linux-x64 (.deb / AppImage)"]

    Win --> PostWin["Vulkan/CUDA fetched at runtime"]
    MacArm --> PostMac["CoreML / Metal auto-enabled"]
    MacIntel --> PostMacIntel["CPU inference mode"]
    Linux --> PostLinux["AppImage / dpkg install"]
```

Sources: [`docs/docs/intro/installation.md:22-30`](docs/docs/intro/installation.md), [`docs/src/pages/index.tsx:120-125`](docs/src/pages/index.tsx)

---

## Developer Setup and Build Scripts

For contributors and developers running from source, the build and development pipeline is orchestrated via `package.json` scripts and `nextron` [package.json:10-17]().

```mermaid
flowchart TD
    Repo["git clone repository"] --> Install["yarn install"]
    Install --> PostInstall["postinstall: electron-builder install-app-deps & ensure-native.mjs"]
    PostInstall --> DevReady["Development Environment Ready"]
    
    DevReady --> RunDev["yarn dev (nextron)"]
    DevReady --> FetchAddons["yarn native:fetch (whisper & sherpa addons)"]
    DevReady --> BuildApp["yarn build (nextron build --no-pack)"]

    subgraph CodeEntities ["Code Entity Mapping"]
        PostInstall --> ScriptEnsure["scripts/ensure-native.mjs"]
        FetchAddons --> ScriptWhisper["scripts/fetch-whisper-addon.mjs"]
        FetchAddons --> ScriptSherpa["scripts/fetch-sherpa-native.mjs"]
        BuildApp --> BuildInfo["main/helpers/buildInfo.ts"]
    end
```

### Key Developer Commands

- **`yarn dev`**: Launches Nextron in development mode with live reloading for both Electron main process and Next.js renderer [`package.json:11`].
- **`yarn build`**: Compiles TypeScript and builds application bundles without full packaging [`package.json:15`].
- **`yarn native:fetch`**: Executes both `scripts/fetch-sherpa-native.mjs` and `scripts/fetch-whisper-addon.mjs` to download platform-specific native binaries into `extraResources/` [`package.json:53-55`].

Sources: [`package.json:8-17`](package.json), [`.gitignore:19-22`]()

---

## Native Addon Fetching and Build-Info Injection

Because native binaries (such as `whisper.cpp` addon `.node` files and `sherpa-onnx` dynamic libraries) are platform-specific and heavy, they are excluded from Git repository version control [`.gitignore:19-22`] and retrieved dynamically.

1. **Whisper Addon Fetching**: `scripts/fetch-whisper-addon.mjs` downloads precompiled `addon.node` bindings into `extraResources/addons/` based on target architecture and platform [`package.json:54`].
2. **Sherpa Native Fetching**: `scripts/fetch-sherpa-native.mjs` populates `extraResources/sherpa/native/` with required ONNX runtime libraries [`package.json:53`].
3. **Build Information Injection**: Prior to packaging, `scripts/inject-build-info.js` writes build metadata (platform, architecture, build timestamp) into `package.json`, which is subsequently read at runtime by `main/helpers/buildInfo.ts` [`main/helpers/buildInfo.ts:17-30`].

Sources: [`.gitignore:19-22`](.gitignore), [`main/helpers/buildInfo.ts:1-49`](main/helpers/buildInfo.ts), [`package.json:53-55`](package.json)

---

## Configuration, Storage Roots, and Environment Mirrors

SmartSub stores user preferences, model pointers, and task metadata using `electron-store` combined with localized paths under the user's application data directory.

- **Storage Root (`storageRoot`)**: Manages working directories for active task projects, cached transcriptions, and temporary audio extractions.
- **Network Mirrors**: During CI releases and localized builds, environment variables such as `ELECTRON_MIRROR` and `ELECTRON_BUILDER_HTTP_TIMEOUT` ensure stable asset acquisition [`.github/workflows/release.yml:15-16`].

Sources: [`electron-builder.yml:1-12`](electron-builder.yml), [`.github/workflows/release.yml:14-16`](.github/workflows/release.yml)

---

# Page: Repository Layout and Contributor Workflow

# Repository Layout and Contributor Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor/rules/code-standards.mdc](.cursor/rules/code-standards.mdc)
- [.cursor/rules/development-guide.mdc](.cursor/rules/development-guide.mdc)
- [.cursor/rules/features.mdc](.cursor/rules/features.mdc)
- [.cursor/rules/project-structure.mdc](.cursor/rules/project-structure.mdc)
- [docs/package.json](docs/package.json)
- [docs/yarn.lock](docs/yarn.lock)
- [openspec/changes/archive/2026-07-28-add-ai-subtitle-refine/.openspec.yaml](openspec/changes/archive/2026-07-28-add-ai-subtitle-refine/.openspec.yaml)
- [openspec/changes/archive/2026-07-28-add-ai-subtitle-refine/design.md](openspec/changes/archive/2026-07-28-add-ai-subtitle-refine/design.md)
- [openspec/changes/archive/2026-07-28-add-ai-subtitle-refine/proposal.md](openspec/changes/archive/2026-07-28-add-ai-subtitle-refine/proposal.md)
- [openspec/changes/archive/2026-07-28-add-ai-subtitle-refine/specs/ai-subtitle-correction/spec.md](openspec/changes/archive/2026-07-28-add-ai-subtitle-refine/specs/ai-subtitle-correction/spec.md)
- [openspec/changes/archive/2026-07-28-add-ai-subtitle-refine/specs/ai-subtitle-segmentation/spec.md](openspec/changes/archive/2026-07-28-add-ai-subtitle-refine/specs/ai-subtitle-segmentation/spec.md)
- [openspec/changes/archive/2026-07-28-add-ai-subtitle-refine/tasks.md](openspec/changes/archive/2026-07-28-add-ai-subtitle-refine/tasks.md)
- [openspec/specs/ai-subtitle-correction/spec.md](openspec/specs/ai-subtitle-correction/spec.md)
- [openspec/specs/ai-subtitle-segmentation/spec.md](openspec/specs/ai-subtitle-segmentation/spec.md)

</details>



## Purpose and Scope
This section maps the physical directory tree, build configuration files, governance workflows via OpenSpec, AI assistant rules (`.cursor/`), and the Docusaurus documentation infrastructure of the SmartSub (妙幕) desktop application. SmartSub uses an Electron + Next.js (Nextron) architecture [.cursor/rules/project-structure.mdc:8](). This document provides technical maintainers with a complete reference for locating codebase entities, adhering to coding standards, and proposing architectural changes.

---

## 1. Repository Directory Structure
The repository is structured into distinct functional zones separating the Electron backend main process, Next.js frontend renderer, shared type definitions, test harnesses, documentation, and feature proposals.

```
SmartSub/
├── main/                 # Electron main process backend code
├── renderer/             # Next.js frontend application (workbenches, UI shells)
├── types/                # Shared TypeScript definitions and data interfaces
├── scripts/              # Build, test, and maintenance task runners
├── docs/                 # Docusaurus v3 documentation source site
├── openspec/             # OpenSpec change proposals and system specifications
├── resources/            # Static assets and runtime templates
└── extraResources/       # Bundled binary addons (FFmpeg, whisper.cpp, runtime tools)
```

- `main/`: Contains background services, IPC handlers, window management, and native integration scripts [.cursor/rules/development-guide.mdc:35]().
- `renderer/`: Contains React components, pages under `renderer/pages/`, UI components, and localization bundles under `renderer/public/locales` [.cursor/rules/project-structure.mdc:10]().
- `types/`: Houses global TypeScript interfaces ensuring type safety across IPC boundaries [.cursor/rules/project-structure.mdc:13]().
- `scripts/`: Automated testing and validation scripts (e.g., `test:refine`, `check:i18n`).
- `docs/`: Docusaurus site configuration and Markdown wiki pages [docs/package.json:5-15]().
- `openspec/`: Change proposals (`proposal.md`), capability delta specifications (`spec.md`), and execution checklists (`tasks.md`) [openspec/changes/archive/2026-07-28-add-ai-subtitle-refine/proposal.md:1]().

### Diagram: Repository Structure and Process Bridge
```mermaid
graph TD
    Root["SmartSub Root"] --> Main["main/ (Electron Main Process)"]
    Root --> Renderer["renderer/ (Next.js Renderer Process)"]
    Root --> Types["types/ (TypeScript Definitions)"]
    Root --> Scripts["scripts/ (Test & Build Harnesses)"]
    Root --> Docs["docs/ (Docusaurus Site)"]
    Root --> OpenSpec["openspec/ (Governance & Specifications)"]
    
    Main --> MainIPC["ipcHandlers.ts / fileProcessor.ts"]
    Renderer --> RendererUI["Proofreading Workbench / TaskWizard"]
    Types --> TypeShared["Cue / TaskProject / Subtitle Interfaces"]
    
    classDef default font-family:monospace;
    class Root,Main,Renderer,Types,Scripts,Docs,OpenSpec,MainIPC,RendererUI,TypeShared default;
```
**Sources:** [.cursor/rules/project-structure.mdc:6-17](), [docs/package.json:5-48]()

---

## 2. Key Configuration and Build Files
Build orchestration and compilation rules are driven by root-level configuration files [.cursor/rules/project-structure.mdc:18-22]():

- `package.json`: Defines workspace dependencies, development scripts (`yarn dev`, `yarn build`), and test runners [.cursor/rules/development-guide.mdc:12-23]().
- `nextron.config.js`: Coordinates Next.js compilation with Electron's main process entry point [.cursor/rules/project-structure.mdc:20]().
- `electron-builder.yml`: Configures desktop packaging targets for Windows, macOS, and Linux, specifying packaging rules for `extraResources/` [.cursor/rules/project-structure.mdc:21]().
- `tsconfig.json`: Enforces TypeScript strict mode across both `main/` and `renderer/` [..cursor/rules/code-standards.mdc:10]() paths [.cursor/rules/project-structure.mdc:22]().

**Sources:** [.cursor/rules/project-structure.mdc:18-22](), [.cursor/rules/development-guide.mdc:10-23]()

---

## 3. OpenSpec Change-Proposal Process
SmartSub uses **OpenSpec** to manage breaking changes and feature additions. Proposals follow a structured directory lifecycle under `openspec/changes/` before merging into formal capabilities under `openspec/specs/`.

For example, the feature `add-ai-subtitle-refine` followed this lifecycle:
1. `proposal.md`: Defines the *Why*, *What Changes*, and *Impact* analysis [openspec/changes/archive/2026-07-28-add-ai-subtitle-refine/proposal.md:1-34]().
2. `specs/`: Contains delta specifications for new capabilities like `ai-subtitle-segmentation` [openspec/changes/archive/2026-07-28-add-ai-subtitle-refine/specs/ai-subtitle-segmentation/spec.md:1]() and `ai-subtitle-correction` [openspec/changes/archive/2026-07-28-add-ai-subtitle-refine/specs/ai-subtitle-correction/spec.md:1]().
3. `tasks.md`: Granular checklist tracking pure functions, engine sidecars, UI integration, and regression testing [openspec/changes/archive/2026-07-28-add-ai-subtitle-refine/tasks.md:1-65]().

### Diagram: OpenSpec Change Governance Pipeline
```mermaid
graph LR
    Prop["proposal.md (Why & What)"] --> DeltaSpec["specs/ (Capability Deltas)"]
    DeltaSpec --> Tasks["tasks.md (Execution Checklist)"]
    Tasks --> Implementation["Code Implementation (main/ & renderer/)"]
    Implementation --> Archive["openspec/changes/archive/"]

    classDef default font-family:monospace;
    class Prop,DeltaSpec,Tasks,Implementation,Archive default;
```
**Sources:** [openspec/changes/archive/2026-07-28-add-ai-subtitle-refine/proposal.md:1-34](), [openspec/changes/archive/2026-07-28-add-ai-subtitle-refine/tasks.md:1-65]()

---

## 4. Cursor IDE Rules Integration
Development assistance rules are maintained under `.cursor/rules/` to guide IDE behavior and enforce repository conventions:

- `.cursor/rules/project-structure.mdc`: Maps main directories and configuration files [.cursor/rules/project-structure.mdc:1-22]().
- `.cursor/rules/development-guide.mdc`: Details environment setup (`yarn install`, `yarn dev`), build flags (`yarn build`), and debugging techniques [.cursor/rules/development-guide.mdc:1-50]().
- `.cursor/rules/code-standards.mdc`: Enforces TypeScript strict typing, React functional components with Hooks, Tailwind CSS styling, PascalCase/camelCase naming conventions, and Prettier formatting [.cursor/rules/code-standards.mdc:1-47]().
- `.cursor/rules/features.mdc`: Documents core features, translation provider integrations, hardware acceleration (CUDA/CoreML), and i18n setup [.cursor/rules/features.mdc:1-45]().

**Sources:** [.cursor/rules/project-structure.mdc:1-22](), [.cursor/rules/development-guide.mdc:1-50](), [.cursor/rules/code-standards.mdc:1-47](), [.cursor/rules/features.mdc:1-45]()

---

## 5. Documentation Site and Scripts Infrastructure
The documentation site located in `docs/` is built using **Docusaurus v3** (`@docusaurus/core: 3.7.0`) [docs/package.json:18](). 

Key documentation and script commands defined in [docs/package.json:5-15]():
- `yarn start`: Launches the local Docusaurus development server [docs/package.json:7]().
- `yarn build`: Compiles static HTML/assets for production deployment [docs/package.json:8]().
- `yarn typecheck`: Executes TypeScript compiler checks across the documentation codebase [docs/package.json:15]().

**Sources:** [docs/package.json:1-49]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/background.ts](main/background.ts)
- [main/helpers/fileProcessor.ts](main/helpers/fileProcessor.ts)
- [main/helpers/ipcHandlers.ts](main/helpers/ipcHandlers.ts)
- [main/helpers/taskManager.ts](main/helpers/taskManager.ts)
- [main/helpers/whisper.ts](main/helpers/whisper.ts)
- [renderer/components/CommandPalette.tsx](renderer/components/CommandPalette.tsx)
- [renderer/components/Layout.tsx](renderer/components/Layout.tsx)
- [renderer/components/tasks/TaskGridList.tsx](renderer/components/tasks/TaskGridList.tsx)
- [renderer/components/tasks/TaskRowList.tsx](renderer/components/tasks/TaskRowList.tsx)
- [renderer/components/tasks/stageUtils.ts](renderer/components/tasks/stageUtils.ts)
- [renderer/pages/[locale]/tasks/[type].tsx](renderer/pages/[locale]/tasks/[type].tsx)
- [renderer/public/locales/en/tasks.json](renderer/public/locales/en/tasks.json)
- [renderer/public/locales/zh/tasks.json](renderer/public/locales/zh/tasks.json)
- [types/types.ts](types/types.ts)

</details>



This document provides a high-level overview of the SmartSub (妙幕) desktop application's system architecture, explaining how the main Electron process and the Next.js/React renderer process interact, how inter-process communication (IPC) is structured, and how persistent storage and bootstrap are managed. 

As a PARENT page, this document summarizes core architectural domains and links to dedicated child pages for deep technical specifications:
- For background lifecycle, custom protocols, preload bridges, and IPC registration modules, see [Main Process Bootstrap and IPC Layer](#2.1).
- For packaging, `electron-builder` configuration, CI workflows, and native addon fetching, see [Build and Release System](#2.2).
- For storage roots, `electron-store` schemas, system info discovery, and GPU selection, see [Storage, Paths and System Info](#2.3).

Sources: [main/background.ts:1-97](), [main/helpers/ipcHandlers.ts:1-42]()

## Overview and Process Boundaries

SmartSub follows a standard Electron multi-process architecture consisting of a single **Main Process** controlling operating system integrations, hardware acceleration, and disk I/O, alongside one or more **Renderer Processes** managing the user interface.

```mermaid
graph TD
    User["User Interface"] --> Renderer["Renderer Process\n\"renderer/\" (Next.js/React)"]
    Renderer <-->|"IPC Bridge / preload.js"| IPC["Electron IPC Channels"]
    IPC <--> Main["Main Process\n\"main/background.ts\""]
    
    Main --> TaskManager["Task Management\n\"main/helpers/taskManager.ts\""]
    Main --> FileProc["File Processing\n\"main/helpers/fileProcessor.ts\""]
    Main --> Store["Configuration Storage\n\"main/helpers/storeManager.ts\""]
```

Sources: [main/background.ts:11-25](), [renderer/components/Layout.tsx:1-50]()

---

## 2.1 Main Process Bootstrap and IPC Layer

The main process initializes via `main/background.ts`, setting up libuv thread pool sizing, environment variables, privileged custom file protocols like `media://`, and app lifecycle hooks [main/background.ts:1-110](). Inter-process communication relies on modular IPC handlers registered during bootstrap.

For a comprehensive breakdown of the background lifecycle, the `media://` protocol handler, preload security bridges, and individual handler modules (`ipcHandlers`, `ipcStoreHandlers`, `ipcEngineHandlers`, etc.), see [Main Process Bootstrap and IPC Layer](#2.1).

Sources: [main/background.ts:11-59](), [main/helpers/ipcHandlers.ts:1-93]()

---

## 2.2 Build and Release System

SmartSub packages its application bundle and native binaries using `electron-builder`, paired with GitHub Actions workflows for automated cross-platform releases. Build-time scripts inject version metadata and fetch required native platform runtimes (such as Whisper addons or Python environments).

For details on configuration parameters, Homebrew tap sync, GitCode synchronization, and native addon bundling, see [Build and Release System](#2.2).

Sources: [main/helpers/whisper.ts:1-32]()

---

## 2.3 Storage, Paths and System Info

Application configuration and persistent state are managed via `electron-store` and a unified storage root architecture [main/helpers/storeManager.ts](). The application automatically detects system capabilities, CUDA device availability, and allocates dedicated model and runtime directories.

For schema definitions, path resolution logic, and GPU/CUDA device selection mechanisms, see [Storage, Paths and System Info](#2.3).

Sources: [main/background.ts:147-178](), [types/types.ts:16-74]()

---

# Page: Main Process Bootstrap and IPC Layer

# Main Process Bootstrap and IPC Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/background.ts](main/background.ts)
- [main/helpers/addonManager.ts](main/helpers/addonManager.ts)
- [main/helpers/addonVersions.ts](main/helpers/addonVersions.ts)
- [main/helpers/ipcAddonHandlers.ts](main/helpers/ipcAddonHandlers.ts)
- [main/helpers/logger.ts](main/helpers/logger.ts)
- [main/helpers/taskManager.ts](main/helpers/taskManager.ts)
- [main/helpers/updater.ts](main/helpers/updater.ts)
- [main/helpers/whisper.ts](main/helpers/whisper.ts)
- [main/preload.ts](main/preload.ts)
- [renderer/components/CommandPalette.tsx](renderer/components/CommandPalette.tsx)
- [renderer/components/DeleteModel.tsx](renderer/components/DeleteModel.tsx)
- [renderer/components/Layout.tsx](renderer/components/Layout.tsx)
- [renderer/components/LogDialog.tsx](renderer/components/LogDialog.tsx)
- [renderer/pages/_app.tsx](renderer/pages/_app.tsx)

</details>



## Purpose and Scope
This page documents the initialization sequence, process boundary architecture, inter-process communication (IPC) patterns, and supporting infrastructure of the Electron main process in SmartSub. It details the entry point lifecycle managed by `main/background.ts`, the custom `media://` protocol implementation, the context-isolated preload bridge (`main/preload.ts`), IPC handler modularization, diagnostic logging, and the auto-updater subsystem.

---

## 1. Main Process Bootstrap Lifecycle (`background.ts`)

The main process execution begins in `main/background.ts`, which orchestrates thread pool expansion, environment loading, hardware acceleration detection, protocol registration, and application window creation [main/background.ts:1-194]().

### Initialization Sequence
1. **Thread Pool Enlargement**: The very first import configures the `libuv` thread pool size (`uvThreadPool`) to optimize concurrent asynchronous I/O operations before any event loop initialization [main/background.ts:1-2]().
2. **Environment & App Branding**: Loads development environment variables from `.env.development.local` and applies early macOS app display naming [main/background.ts:4-9, 103-104]().
3. **Privileged Protocol Registration**: Registers the custom `media://` scheme as privileged prior to the `app.ready` event [main/background.ts:86-97]().
4. **CUDA Device Enumeration & Selection**: Upon `app.whenReady()`, reads persisted settings via `store.get('settings')`, enumerates available NVIDIA GPUs via `enumerateNvidiaGpus()`, resolves selection validity, and applies CUDA device configuration before starting any Python runtime or native addons [main/background.ts:144-178]().
5. **Lifecycle & Cleanup Handlers**: Registers window close behaviors, work item store flushing, and graceful shutdown routines for background video downloader schedulers, toolbox processes, and Python runtimes during `before-quit` [main/background.ts:113-142]().

```mermaid
graph TD
    A["Node.js Entry Point"] --> B["import ./helpers/uvThreadPool"]
    B --> C["protocol.registerSchemesAsPrivileged media://"]
    C --> D["app.whenReady() Event"]
    D --> E["enumerateNvidiaGpus & applyCudaDeviceSelection"]
    E --> F["setupIpcHandlers & setupStoreHandlers"]
    F --> G["setupAutoUpdater & createWindow"]

    style A fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
```
*Sources: [main/background.ts:1-178]()*

---

## 2. Custom `media://` Protocol

To allow the renderer process to play and inspect local video and audio assets securely without running into strict Content Security Policy (CSP) or CORS constraints, SmartSub registers a custom file protocol `media://`.

### Implementation Details
* **Privileges Configuration**: Registered with `bypassCSP: true`, `stream: true`, `supportFetchAPI: true`, and `corsEnabled: true` [main/background.ts:86-97]().
* **Request Handling**: Intercepts requests matching `media://`, strips query parameters used for playback cache busting (such as regenerated dubbed audio timestamps), URL-decodes the file path, and streams the local file [main/background.ts:188-194]().

```mermaid
graph LR
    A["Renderer Video Element"] -->|"fetch / src"| B["media:// Protocol Handler"]
    B --> C["Strip Query Cache-Busters"]
    C --> D["decodeURIComponent Path"]
    D --> E["Node.js fs / protocol callback"]

    style A fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
```
*Sources: [main/background.ts:86-97, 188-194]()*

---

## 3. Preload Bridge and IPC Architecture

SmartSub enforces strict context isolation. The renderer communicates with the main process exclusively via a secure preload script (`main/preload.ts`) exposing a typed `window.ipc` bridge through `contextBridge` [main/preload.ts:1-43]().

### Preload API Exposure
The `window.ipc` object exposes the following methods to the renderer:
* `proofreadDraft.read(key)` & `write(key, raw)`: Synchronous IPC calls for draft persistence [main/preload.ts:10-17]().
* `send(channel, value)`: One-way asynchronous messaging [main/preload.ts:18-20]().
* `invoke(channel, ...args)`: Request-response asynchronous invocation returning a `Promise` [main/preload.ts:21-23]().
* `getPathForFile(file)`: Secure file path extraction for Electron 32+ compatibility utilizing `webUtils.getPathForFile` [main/preload.ts:24-27]().
* `on(channel, callback)`: Event subscription listener returning an unsubscription cleanup function [main/preload.ts:28-36]().
* `platform`: Exposes `process.platform` directly to avoid user-agent sniffing [main/preload.ts:37-38]().

```mermaid
graph TD
    subgraph "Renderer Process"
      A["Layout.tsx / CommandPalette.tsx"] -->|"window.ipc.invoke('getWorkItems')"| B["main/preload.ts"]
    end
    subgraph "Main Process"
      B -->|"ipcRenderer.invoke"| C["ipcMain.handle Router"]
      C --> D["ipcStoreHandlers / workItemStore"]
      C --> E["ipcEngineHandlers / pythonRuntime"]
    end

    style A fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
```
*Sources: [main/preload.ts:1-43](), [renderer/components/CommandPalette.tsx:73]()*

---

## 4. IPC Handler Registration Modules

Main process capabilities are modularized into dedicated initialization functions called during bootstrap.

| Handler Module | Source File | Responsibilities |
| :--- | :--- | :--- |
| **Store Handlers** | `main/helpers/storeManager.ts` | Configuration persistence (`electron-store`), settings reads/writes, and log message routing [main/background.ts:18]() |
| **Work Item Handlers** | `main/helpers/workItemHandlers.ts` | CRUD operations for tasks, work items, and pipeline state synchronization [main/background.ts:24]() |
| **Engine Handlers** | `main/helpers/ipcEngineHandlers.ts` | ASR and translation engine execution, subprocess control, and model discovery [main/background.ts:52-54]() |
| **Recipe Handlers** | `main/helpers/ipcRecipeHandlers.ts` | Preset pipeline recipe management [main/background.ts:25]() |
| **Glossary Handlers** | `main/helpers/ipcGlossaryHandlers.ts` | Custom translation glossary storage and lookup management [main/background.ts:26]() |
| **Dubbing & Voice Handlers** | `main/helpers/ipcDubbingHandlers.ts`, `ipcVoiceCloneHandlers.ts` | TTS synthesis, voice roster management, and voice cloning cascades [main/background.ts:37, 39]() |
| **Toolbox & Video Handlers** | `main/helpers/toolbox/ipcToolboxHandlers.ts`, `ipcVideoDownloadHandlers.ts` | Subtitle extraction utilities, format conversion, and yt-dlp downloader scheduling [main/background.ts:40-45]() |

*Sources: [main/background.ts:15-59]()*

---

## 5. Logging and Diagnostics

The logging subsystem (`main/helpers/logger.ts`) captures diagnostic output, timestamps, and log levels (`info`, `warning`, `error`), sanitizes sensitive credentials or paths, persists them via `logStorage.ts`, and broadcasts real-time log entries to all open browser windows via the `'newLog'` IPC event channel [main/helpers/logger.ts:1-29]().

```mermaid
graph TD
    A["Application Component / Subprocess"] -->|"logMessage(msg, type)"| B["main/helpers/logger.ts"]
    B --> C["sanitizeLogMessage(msgStr)"]
    C --> D["appendLog(newLog) -> File Storage"]
    C --> E["BrowserWindow.getAllWindows()"]
    E -->|"webContents.send('newLog', newLog)"| F["LogDialog.tsx (Renderer)"]

    style A fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
```
*Sources: [main/helpers/logger.ts:1-29](), [renderer/components/LogDialog.tsx:89-100]()*

---

## 6. Auto-Updater Subsystem

Managed by `main/helpers/updater.ts`, the auto-updater integrates with `electron-updater` to check for releases without intrusive native popups [main/helpers/updater.ts:1-167]().

### Key Behaviors
* **Manual Download Control**: `autoUpdater.autoDownload` is set to `false` to let users review update statuses via the renderer's `UpdateDialog` component [main/helpers/updater.ts:7, 66-73]().
* **Update Channels**: Locked to the `'latest'` stability channel and `allowPrerelease` is disabled to prevent 404 errors on missing metadata files when evaluating bare release tags [main/helpers/updater.ts:37-44]().
* **IPC Bridge Integration**: Exposes IPC handlers for `'check-for-updates'`, `'download-update'`, and `'install-update'`, while dispatching asynchronous state notifications (`checking`, `available`, `downloading`, `downloaded`, `error`) to the renderer [main/helpers/updater.ts:62-152]().

*Sources: [main/helpers/updater.ts:1-167]()*

---

# Page: Build and Release System

# Build and Release System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [docs/docs/features/subtitle-translation.md](docs/docs/features/subtitle-translation.md)
- [docs/docs/guides/translation/deepseek.md](docs/docs/guides/translation/deepseek.md)
- [electron-builder.yml](electron-builder.yml)
- [extraResources/addons/.gitkeep](extraResources/addons/.gitkeep)
- [main/helpers/buildInfo.ts](main/helpers/buildInfo.ts)
- [main/helpers/providerMigration.ts](main/helpers/providerMigration.ts)
- [main/helpers/subtitleRefine/segmentationRunner.ts](main/helpers/subtitleRefine/segmentationRunner.ts)
- [main/translate/constants/index.ts](main/translate/constants/index.ts)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [renderer/components/resources/ProvidersTab.tsx](renderer/components/resources/ProvidersTab.tsx)
- [renderer/components/toolbox/embeddedSubtitles/EmbeddedSubtitlePanel.tsx](renderer/components/toolbox/embeddedSubtitles/EmbeddedSubtitlePanel.tsx)
- [resources/preview/home-en.png](resources/preview/home-en.png)
- [resources/preview/home.png](resources/preview/home.png)
- [resources/preview/merge-en.png](resources/preview/merge-en.png)
- [resources/preview/merge.png](resources/preview/merge.png)
- [resources/preview/profread-en.png](resources/preview/profread-en.png)
- [scripts/ensure-native.mjs](scripts/ensure-native.mjs)
- [scripts/fetch-sherpa-native.mjs](scripts/fetch-sherpa-native.mjs)
- [scripts/fetch-whisper-addon.mjs](scripts/fetch-whisper-addon.mjs)
- [scripts/inject-build-info.js](scripts/inject-build-info.js)
- [scripts/lib/gitcode-sync.sh](scripts/lib/gitcode-sync.sh)
- [scripts/lib/native-download.mjs](scripts/lib/native-download.mjs)
- [scripts/sync-gitcode.sh](scripts/sync-gitcode.sh)
- [scripts/test-provider-fallback.ts](scripts/test-provider-fallback.ts)
- [scripts/test-provider-test-flow.cjs](scripts/test-provider-test-flow.cjs)
- [yarn.lock](yarn.lock)

</details>



This page documents the build and release system for SmartSub, explaining how the application is compiled, packaged, and distributed across multiple platforms with hardware acceleration and native addon management. For information about the overall system architecture, see [System Architecture](#2).

## Overview

SmartSub uses Electron Builder for packaging the application and GitHub Actions for automating the build, test, and release workflows. The system supports multiple platforms (macOS ARM64/Intel, Windows x64, Linux x64) with integrated fetching of native speech recognition add-ons (whisper.cpp and sherpa-onnx) and build-info injection.

```mermaid
flowchart TD
    subgraph "Build Trigger"
        GitTag["Git Tag (v*)"]
        ManualDispatch["Workflow Dispatch"]
    end

    subgraph "GitHub Actions"
        CIWorkflow["CI Workflow (.github/workflows/ci.yml)"]
        ReleaseWorkflow["Release Workflow (.github/workflows/release.yml)"]
        MatrixBuild["Build Matrix"]
    end

    subgraph "Build Preparation"
        WhisperFetch["Whisper Addon Fetch\nscripts/fetch-whisper-addon.mjs"]
        SherpaFetch["Sherpa Native Fetch\nscripts/fetch-sherpa-native.mjs"]
        BuildInfo["Inject Build Info\nscripts/inject-build-info.js"]
    end

    subgraph "Packaging"
        ElectronBuilder["Electron Builder\nelectron-builder.yml"]
    end

    subgraph "Output Artifacts"
        MacBuilds["macOS Builds\n- ARM64 (.dmg/.zip)\n- Intel (.dmg/.zip)"]
        WinBuilds["Windows Build\n- NSIS Installer (.exe)"]
        LinuxBuilds["Linux Build\n- AppImage / .deb"]
    end

    GitTag --> ReleaseWorkflow
    ManualDispatch --> ReleaseWorkflow
    ReleaseWorkflow --> MatrixBuild
    MatrixBuild --> WhisperFetch
    MatrixBuild --> SherpaFetch
    WhisperFetch --> BuildInfo
    SherpaFetch --> BuildInfo
    BuildInfo --> ElectronBuilder
    ElectronBuilder --> MacBuilds
    ElectronBuilder --> WinBuilds
    ElectronBuilder --> LinuxBuilds
```

Sources: [.github/workflows/release.yml:1-124](), [.github/workflows/ci.yml:1-106](), [package.json:53-55]()

## Release Workflow Architecture

The release workflow is triggered upon pushing a version tag matching `v*` or via manual dispatch. It spawns parallel jobs across supported operating systems and architectures.

```mermaid
graph TD
    TagPush["Tag Push (v*)"] --> Workflow["release.yml Workflow"]
    
    Workflow --> BuildMatrix["Build Matrix Configuration"]
    
    BuildMatrix --> MacArm["macOS arm64 (macos-latest)"]
    BuildMatrix --> MacIntel["macOS x64 (macos-15-intel)"]
    BuildMatrix --> WinX64["Windows x64 (windows-2022)"]
    BuildMatrix --> LinuxX64["Linux x64 (ubuntu-22.04)"]
    
    subgraph "Build Process Steps"
        Checkout["1. Checkout Repository"]
        SetupNode["2. Setup Node.js (v22.14.0)"]
        FetchWhisper["3. Fetch Whisper Addon (scripts/fetch-whisper-addon.mjs)"]
        InjectInfo["4. Inject Build Info (scripts/inject-build-info.js)"]
        InstallDeps["5. Install Dependencies (yarn install --frozen-lockfile)"]
        CompileApp["6. Compile Application (yarn build)"]
        FetchSherpa["7. Prepare Sherpa Native Libs (yarn sherpa:fetch)"]
        RunBuilder["8. Build Electron App (electron-builder)"]
        SizeCheck["9. Bundle Size Gate (yarn size:check)"]
        UploadArtifacts["10. Stage & Upload Artifacts"]
    end
    
    MacArm & MacIntel & WinX64 & LinuxX64 --> Checkout
    Checkout --> SetupNode
    SetupNode --> FetchWhisper
    FetchWhisper --> InjectInfo
    InjectInfo --> InstallDeps
    InstallDeps --> CompileApp
    CompileApp --> FetchSherpa
    FetchSherpa --> RunBuilder
    RunBuilder --> SizeCheck
    SizeCheck --> UploadArtifacts
```

Sources: [.github/workflows/release.yml:10-124]()

## Build Configurations and Matrix

The build matrix defines the supported target platforms and architectures, configured in `.github/workflows/release.yml`:

| Platform | OS Runner | Architecture | Artifact Suffix | Targets |
|----------|-----------|--------------|-----------------|---------|
| macOS    | macos-latest | arm64 | macos-arm64 | dmg, zip |
| macOS    | macos-15-intel | x64 | macos-x64 | dmg, zip |
| Windows  | windows-2022 | x64 | windows-x64 | nsis (.exe) |
| Linux    | ubuntu-22.04 | x64 | linux-x64 | AppImage, deb |

Sources: [.github/workflows/release.yml:19-46]()

## Native Addon and Resource Preparation

SmartSub relies on native addons for high-performance audio processing (whisper.cpp and sherpa-onnx). These are fetched dynamically during the build phase to keep the Git repository lightweight.

```mermaid
sequenceDiagram
    participant GH as "GitHub Actions"
    participant Script1 as "scripts/fetch-whisper-addon.mjs"
    participant Script2 as "scripts/fetch-sherpa-native.mjs"
    participant Build as "electron-builder"
    
    GH->>Script1: Run with --arch=${matrix.arch}
    Script1->>Script1: Download whisper native binary
    Script1->>Build: Place in extraResources/addons/
    
    GH->>Script2: Run yarn sherpa:fetch
    Script2->>Script2: Download sherpa-onnx native libraries
    Script2->>Build: Place in extraResources/sherpa/native/
    
    GH->>Build: Execute electron-builder packaging
    Note over Build: Packs extraResources alongside ASAR bundle
```

Sources: [.github/workflows/release.yml:56-82](), [electron-builder.yml:27-42]()

## Electron Builder Configuration

Packaging is controlled by `electron-builder.yml`, which defines application metadata, publishing targets, and directory filters.

```mermaid
graph TD
    subgraph "electron-builder.yml"
        Meta["Metadata & Identifiers\n- appId: com.example.smartsub\n- productName: SmartSub"]
        
        subgraph "Targets by Platform"
            MacT["macOS: dmg, zip\n- NSMicrophoneUsageDescription"]
            WinT["Windows: nsis\n- Requested Execution Level: asInvoker"]
            LinuxT["Linux: AppImage, deb\n- Category: AudioVideo"]
        end
        
        subgraph "Resource Bundling"
            ExtraRes["extraResources/\n- python-review/\n- addons/\n- ggml-silero-v6.2.0.bin\n- sherpa/"]
            AsarUnpack["asarUnpack:\n- ffmpeg-static binaries"]
        end
    end
    
    Meta --> MacT & WinT & LinuxT
    MacT & WinT & LinuxT --> ExtraRes
    WinT --> AsarUnpack
```

Sources: [electron-builder.yml:1-107]()

## Artifact Naming and Release Channels

Artifacts follow strict naming conventions defined in `electron-builder.yml` to ensure clarity across releases:

- **macOS**: `${productName}_Mac_${version}_${arch}.${ext}` [electron-builder.yml:20]()
- **Windows**: `${productName}_Windows_${version}_${arch}.${ext}` [electron-builder.yml:63]()
- **Linux**: `${productName}_Linux_${version}_${arch}.${ext}` [electron-builder.yml:73]()

Published assets are uploaded via the `publish_release` job in GitHub Actions using `softprops/action-gh-release` after merging update YAML descriptors (`latest.yml`, `latest-mac.yml`, etc.) across all platform matrices [.github/workflows/release.yml:133-187]().

Sources: [.github/workflows/release.yml:133-187](), [electron-builder.yml:20](), [electron-builder.yml:63](), [electron-builder.yml:73]()

## Build Environment Variables

The build and release pipelines rely on several environment variables configured in GitHub Actions or local execution scripts:

| Variable | Description | Usage Context |
|----------|-------------|---------------|
| `ELECTRON_BUILDER_HTTP_TIMEOUT` | Extends HTTP timeout for large artifact downloads (6000000ms) | [.github/workflows/release.yml:15]() |
| `ELECTRON_MIRROR` | Custom mirror URL for Electron binaries (`https://npmmirror.com/mirrors/electron/`) | [.github/workflows/release.yml:16]() |
| `BUILD_PLATFORM` | Target platform mapping (`darwin`, `win32`, `linux`) | Build info injection script [.github/workflows/release.yml:63-67]() |
| `BUILD_ARCH` | Target architecture (`arm64`, `x64`) | Build info injection and addon fetching [.github/workflows/release.yml:68]() |

Sources: [.github/workflows/release.yml:14-16](), [.github/workflows/release.yml:63-68]()

---

# Page: Storage, Paths and System Info

# Storage, Paths and System Info

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/helpers/cudaDeviceSelection.ts](main/helpers/cudaDeviceSelection.ts)
- [main/helpers/cudaUtils.ts](main/helpers/cudaUtils.ts)
- [main/helpers/download/fetchJson.ts](main/helpers/download/fetchJson.ts)
- [main/helpers/download/resumeIntegrity.ts](main/helpers/download/resumeIntegrity.ts)
- [main/helpers/fasterWhisperModelDownloader.ts](main/helpers/fasterWhisperModelDownloader.ts)
- [main/helpers/fireRedModelCatalog.ts](main/helpers/fireRedModelCatalog.ts)
- [main/helpers/funasrModelCatalog.ts](main/helpers/funasrModelCatalog.ts)
- [main/helpers/modelCatalog.ts](main/helpers/modelCatalog.ts)
- [main/helpers/modelImport.ts](main/helpers/modelImport.ts)
- [main/helpers/pythonRuntime/legacyCleanup.ts](main/helpers/pythonRuntime/legacyCleanup.ts)
- [main/helpers/qwenModelCatalog.ts](main/helpers/qwenModelCatalog.ts)
- [main/helpers/qwenModelDownloader.ts](main/helpers/qwenModelDownloader.ts)
- [main/helpers/storagePaths.ts](main/helpers/storagePaths.ts)
- [main/helpers/systemInfoManager.ts](main/helpers/systemInfoManager.ts)
- [openspec/specs/unified-storage-root/spec.md](openspec/specs/unified-storage-root/spec.md)
- [renderer/components/resources/ModelLibrarySection.tsx](renderer/components/resources/ModelLibrarySection.tsx)
- [renderer/components/settings/GpuAccelerationCard.tsx](renderer/components/settings/GpuAccelerationCard.tsx)
- [renderer/components/settings/gpu/GpuDeviceSelector.tsx](renderer/components/settings/gpu/GpuDeviceSelector.tsx)
- [renderer/components/settings/gpu/GpuStatusHero.tsx](renderer/components/settings/gpu/GpuStatusHero.tsx)
- [renderer/lib/fasterWhisperModels.json](renderer/lib/fasterWhisperModels.json)
- [scripts/test-storage-paths.ts](scripts/test-storage-paths.ts)
- [types/addon.ts](types/addon.ts)

</details>



## Purpose and Scope
This page details the underlying architecture for unified storage management, path resolution hierarchies, model/runtime directory layouts, and hardware capability detection (including GPU/CUDA environments and device selection) in SmartSub. It covers how the application manages persistent user data, isolates engine models across different vendors (GGML, CTranslate2, Sherpa-ONNX variants), safeguards against invalid CJK path configurations, and configures hardware acceleration bindings for transcription engines.

---

## 1. Unified Storage Root and Path Resolution

SmartSub implements a unified storage hierarchy that allows users to redirect all engine models, runtime environments, and temporary files under a single user-chosen root directory (`storageRoot`), while preserving granular overrides for individual engines.

### Storage Resolution Hierarchy
The path resolution follows a strict three-tier priority order:
1. **Engine-Specific Override**: Direct user configuration pointing to a custom directory for a specific model family (e.g., `fasterWhisperModelsPath`).
2. **Unified Storage Root (`storageRoot`)**: Combined with predefined subpaths for each storage kind.
3. **Default Base (`userData`)**: Fallback location inside Electron's application user data directory.

The pure resolution logic is decoupled from Electron APIs to enable isolated unit testing [main/helpers/storagePaths.ts:4-12]():

- `resolveStorageLocation`: Evaluates overrides, `storageRoot`, and default paths, returning both the resolved absolute path and its source (`override`, `storageRoot`, or `default`) [main/helpers/storagePaths.ts:50-75]().
- `resolveModelRoot`: Maps specific `StorageKind` types (`ggml`, `ct2`, `funasr`, `qwen`, `firered`, `parakeet`, `tts`) to their corresponding override keys and subpaths [main/helpers/storagePaths.ts:102-113]().
- `resolvePyEnginesRoot`: Resolves the self-contained Python runtime directory (`py-engines`), following `storageRoot` or falling back to `userData` [main/helpers/storagePaths.ts:122-131]().
- `resolveTempDir`: Determines temporary file directories with a three-tier setup (custom temp toggle, `storageRoot/temp`, or system temp) [main/helpers/storagePaths.ts:139-158]().

### CJK Path Sanitization
To prevent native runtime failures in Python-based inference subprocesses that struggle with non-ASCII paths, the storage path layer enforces strict CJK character validation. Any configuration patch containing CJK characters in storage path keys is automatically rejected or scrubbed [main/helpers/storagePaths.ts:173-191]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UserConfiguredStorageRoot"]
        B["EngineSpecificOverride"]
        C["DefaultUserDataPath"]
    end

    subgraph "CodeEntitySpace"
        D["resolveStorageLocation(input)"]
        E["resolveModelRoot(kind, settings, userDataPath)"]
        F["resolvePyEnginesRoot(settings, userDataPath)"]
        G["sanitizeStoragePathPatch(patch)"]
    end

    A --> D
    B --> E
    C --> D
    D --> E
    D --> F
    G -->|"Rejects CJK Paths"| D
```
*Figure 1: Mapping user storage preferences to `storagePaths.ts` resolution functions.*

**Sources:** `main/helpers/storagePaths.ts`, `scripts/test-storage-paths.ts`

---

## 2. Model Catalogs, Layouts, and Importers

Model directories adhere to specific structural schemas to ensure compatibility with underlying inference backends (whisper.cpp, CTranslate2, and Sherpa-ONNX).

### CTranslate2 (faster-whisper) Layout and Migration
Faster-whisper models are structured using a HuggingFace Hub-compatible caching layout (`{fasterWhisperModelsPath}/hub/models--*`) [main/helpers/modelCatalog.ts:35-44](). 
- `migrateLegacyCt2Layout`: Automatically migrates legacy flat model folders to the standard `hub/` subdirectory upon startup [main/helpers/modelCatalog.ts:47-60]().
- `inspectCt2ModelSnapshot`: Validates model snapshots by checking required files (`model.bin`, `config.json`) and parsing configuration arrays (`lang_ids`, `suppress_ids`, `suppress_ids_begin`) [main/helpers/modelImport.ts:95-156](), [main/helpers/modelCatalog.ts:71-96]().

### Model Layout Validation
To guard against partial downloads, corrupted archives, or mismatched model slot imports, `modelImport.ts` provides strict file verification helpers:
- `validateModelLayout`: Ensures all required relative files exist, are regular non-symbolic links, and have a non-zero size [main/helpers/modelImport.ts:36-49]().
- `validateModelLayoutWithSizes`: Enforces exact byte-size expectations for files to prevent smaller model variants from occupying larger model slots [main/helpers/modelImport.ts:55-70]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        H["ModelDirectoryInput"]
        I["SnapshotVerification"]
    end

    subgraph "CodeEntitySpace"
        J["validateModelLayout(srcDir, requiredFiles)"]
        K["validateCt2ModelSnapshot(snapshotDir)"]
        L["inspectCt2SnapshotRoot(snapshotRoot)"]
    end

    H --> J
    I --> K
    K --> L
```
*Figure 2: Model layout validation data flow across inspection and catalog modules.*

**Sources:** `main/helpers/modelCatalog.ts`, `main/helpers/modelImport.ts`, `main/helpers/systemInfoManager.ts`

---

## 3. System Info and GPU / CUDA Detection

SmartSub probes system hardware capabilities asynchronously to configure hardware acceleration for local inference engines (such as whisper.cpp and ONNX runtimes).

### Hardware Acceleration Profiles
System capabilities are compiled into structured environment objects defined in `types/addon.ts`:
- `GpuEnvironment`: Aggregates platform specs, Apple Silicon indicators, enumerated `GpuInfo` lists, Vulkan runtime presence, and NVIDIA-specific CUDA diagnostics [types/addon.ts:172-185]().
- `CudaEnvironment`: Combines `CudaToolkitInfo` (detected via `nvcc --version`) and `GpuCudaSupport` (probed via `nvidia-smi` queries) with recommendation logic [types/addon.ts:159-167]().

### Asynchronous Probing (`cudaUtils.ts`)
To prevent blocking the Electron main process event loop during cold starts, GPU and CUDA checks are executed asynchronously [main/helpers/cudaUtils.ts:10-15]():
- `getCudaToolkitInfo`: Invokes `nvcc --version` with a 5-second timeout to resolve the installed CUDA Toolkit version [main/helpers/cudaUtils.ts:61-103]().
- `getGpuCudaSupport`: Executes machine-readable `nvidia-smi --query-gpu=name,driver_version` commands alongside table regex fallback parsing to extract driver versions, maximum supported CUDA versions, and GPU identifiers [main/helpers/cudaUtils.ts:109-208]().
- `getDevSimulationConfig`: Allows developers to simulate specific GPU and CUDA toolkit configurations via environment variables (`DEV_SIMULATE_CUDA`, `DEV_SIMULATE_GPU_CUDA_VERSION`, etc.) [main/helpers/cudaUtils.ts:34-55]().

**Sources:** `main/helpers/cudaUtils.ts`, `types/addon.ts`, `renderer/components/settings/GpuAccelerationCard.tsx`

---

## 4. CUDA Device Selection and Environment Injection

When multiple NVIDIA GPUs are present in a host system, SmartSub allows users to select a specific physical device for inference workflows.

### Device Visibility Control (`cudaDeviceSelection.ts`)
The CUDA device selection module manages process-level environment variables to route computation to the user's preferred GPU [main/helpers/cudaDeviceSelection.ts:11-44]():
- `rememberInheritedCudaVisibility`: Captures the initial `CUDA_VISIBLE_DEVICES` environment state upon startup, guarding it with internal markers (`SMARTSUB_CUDA_SELECTION_MANAGED`) [main/helpers/cudaDeviceSelection.ts:11-15]().
- `applyCudaDeviceSelection`: Applies the persisted GPU selection to `process.env.CUDA_VISIBLE_DEVICES`. Child processes and spawned utility runtimes (whisper.cpp, sherpa-onnx, faster-whisper) inherit this environment, causing the targeted physical card to appear as logical device `0` [main/helpers/cudaDeviceSelection.ts:26-44]().
- `resolveStartupCudaDeviceSelection`: Validates persisted device selections against current GPU enumeration snapshots during application boot, clearing stale assignments if the targeted GPU is missing [main/helpers/cudaDeviceSelection.ts:65-82]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        M["UserSelectedGpuDevice"]
        N["ProcessInitialization"]
    end

    subgraph "CodeEntitySpace"
        O["rememberInheritedCudaVisibility(env)"]
        P["sanitizeSelectedCudaDevice(selectedDevice)"]
        Q["applyCudaDeviceSelection(selectedDevice, env)"]
        R["resolveStartupCudaDeviceSelection(selectedDevice, enumeration)"]
    end

    M --> P
    N --> O
    P --> Q
    R -->|"Validates UUID/Index"| Q
    Q -->|"Sets CUDA_VISIBLE_DEVICES"| S["ChildInferenceProcesses"]
```
*Figure 3: CUDA device selection mapping system configurations to environment variable injections.*

**Sources:** `main/helpers/cudaDeviceSelection.ts`, `types/gpuDevice.ts`, `renderer/components/settings/gpu/GpuStatusHero.tsx`

---

# Page: Audio Processing and Subtitle Generation

# Audio Processing and Subtitle Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/helpers/audioProcessor.ts](main/helpers/audioProcessor.ts)
- [main/helpers/builtinAudioChunking.ts](main/helpers/builtinAudioChunking.ts)
- [main/helpers/engines/builtinEngine.ts](main/helpers/engines/builtinEngine.ts)
- [main/helpers/engines/cloudProviderGate.ts](main/helpers/engines/cloudProviderGate.ts)
- [main/helpers/engines/localCliEngine.ts](main/helpers/engines/localCliEngine.ts)
- [main/helpers/engines/transcribeGate.ts](main/helpers/engines/transcribeGate.ts)
- [main/helpers/fileUtils.ts](main/helpers/fileUtils.ts)
- [main/helpers/subtitleSegmentation.ts](main/helpers/subtitleSegmentation.ts)
- [main/helpers/subtitleTiming.ts](main/helpers/subtitleTiming.ts)
- [main/helpers/transcriptionRouter.ts](main/helpers/transcriptionRouter.ts)
- [main/helpers/wavWindowEnergy.ts](main/helpers/wavWindowEnergy.ts)
- [main/service/asr/elevenlabsUtils.ts](main/service/asr/elevenlabsUtils.ts)
- [renderer/hooks/useIpcCommunication.tsx](renderer/hooks/useIpcCommunication.tsx)
- [scripts/longgap/run-outcomes.ts](scripts/longgap/run-outcomes.ts)
- [scripts/longgap/run.ts](scripts/longgap/run.ts)
- [scripts/test-engine-units.ts](scripts/test-engine-units.ts)

</details>



## Purpose and Scope

This page provides a high-level overview of SmartSub's audio processing and subtitle generation architecture. The end-to-end pipeline handles raw media ingestion, audio extraction via FFmpeg [main/helpers/audioProcessor.ts:54-154](), intelligent engine routing across local runtimes and cloud services, and token-level subtitle segmentation into readable time-coded cues [main/helpers/subtitleSegmentation.ts:1-18](). 

As this is a parent documentation page, it outlines core concepts and control flow. For deep technical details, implementation specifics, and configuration parameters, please refer to the respective child pages:
- [Whisper Model Management](#3.1)
- [Transcription Engines](#3.2)
- [Subtitle Segmentation and Timing](#3.3)
- [Speaker Diarization and Manuscript Matching](#3.4)

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        A["Audio Extraction"] --> B["Engine Routing"]
        B --> C["Subtitle Segmentation"]
    end
    subgraph "CodeEntitySpace"
        D["extractAudio() <br/> main/helpers/audioProcessor.ts"] --> E["transcribeBuiltin() <br/> main/helpers/engines/builtinEngine.ts"]
        E --> F["groupTokenCues() <br/> main/helpers/subtitleSegmentation.ts"]
    end
    A --> D
    B --> E
    C --> F
```
Sources: [main/helpers/audioProcessor.ts:54-154](), [main/helpers/engines/builtinEngine.ts:60-80](), [main/helpers/subtitleSegmentation.ts:1-18]()

---

## 3.1 Whisper Model Management

SmartSub maintains a local catalog of whisper.cpp models [scripts/test-engine-units.ts:100-108]() to support offline, hardware-accelerated speech recognition. The model manager handles downloading binaries from official sources and mirror catalogs, verifying SHA/integrity checksums, and staging CoreML encoder specialization files (`.mlmodelc`) for Apple Silicon ANE acceleration [main/helpers/engines/builtinEngine.ts:112-122]().

For detailed information regarding model storage paths, quantization variants, mirror fallbacks, and import wizards, see [Whisper Model Management](#3.1).

Sources: [scripts/test-engine-units.ts:100-108](), [main/helpers/engines/builtinEngine.ts:112-122]()

---

## 3.2 Transcription Engines

The application utilizes a modular transcription adapter architecture (`TranscriptionEngineAdapter`) [main/helpers/engines/types.ts]() that abstracts underlying speech recognition backends. This permits seamless routing between:
- Builtin high-performance `whisper.cpp` native addons with VAD support [main/helpers/engines/builtinEngine.ts:60-184]()
- Python-based `faster-whisper` runtimes managed via isolated virtual environments [scripts/test-engine-units.ts:20-30]()
- `sherpa-onnx` model families including FunASR, Qwen3-ASR, FireRedASR, and Parakeet [scripts/test-engine-units.ts:71-96]()
- Cloud ASR providers (OpenAI, Volcengine, Aliyun, ElevenLabs, etc.) [scripts/test-engine-units.ts:178-200]()

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        Router["Engine Dispatcher"] --> Builtin["Builtin whisper.cpp"]
        Router --> Python["Faster-Whisper / Sherpa-ONNX"]
        Router --> Cloud["Cloud ASR Providers"]
    end
    subgraph "CodeEntitySpace"
        RD["transcribeBuiltin() <br/> main/helpers/engines/builtinEngine.ts"] --> WA["loadWhisperAddon() <br/> main/helpers/whisper.ts"]
        RD --> SG["groupTokenCues() <br/> main/helpers/subtitleSegmentation.ts"]
    end
    Builtin --> RD
    WA --> SG
```
Sources: [scripts/test-engine-units.ts:20-31](), [main/helpers/engines/builtinEngine.ts:60-80](), [main/helpers/whisper.ts:244-285]()

For configuration schemas, variant switching, and protocol version checks, see [Transcription Engines](#3.2).

---

## 3.3 Subtitle Segmentation and Timing

Once raw tokens or transcripts are emitted by ASR backends, SmartSub processes them through a rigorous timing and segmentation pipeline. This transforms continuous character or word streams into readable subtitle blocks (`TokenTriple` arrays) [main/helpers/subtitleSegmentation.ts:20-21]() by applying:
- Segment-aware VAD boundary mapping and silence clipping [main/helpers/subtitleSegmentation.ts:1-18]()
- Dynamic grouping based on gap thresholds, soft punctuation rules, and visual width constraints [main/helpers/subtitleSegmentation.ts:31-50]()
- Short-cue merging and minimum display duration guardrails [main/helpers/subtitleSegmentation.ts:154-168]()
- Word timeline sidecar generation and AI-driven subtitle refinement [main/helpers/engines/builtinEngine.ts:53-54]()

For details regarding timecode parsing, CJK visual width calculations (`visualWidth`), and punctuation realignment, see [Subtitle Segmentation and Timing](#3.3).

Sources: [main/helpers/subtitleSegmentation.ts:1-18](), [main/helpers/engines/builtinEngine.ts:53-54]()

---

## 3.4 Speaker Diarization and Manuscript Matching

For multi-speaker media or complex audio tracks, SmartSub supports speaker clustering algorithms to attribute cues to distinct speaker rosters. Additionally, reference manuscripts can be aligned against generated ASR timelines to correct terminology drift and structure long-form transcripts.

For details on speaker embedding clusters, roster management, and alignment algorithms, see [Speaker Diarization and Manuscript Matching](#3.4).

Sources: [scripts/test-engine-units.ts:150-168]()

---

# Page: Whisper Model Management

# Whisper Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/background.ts](main/background.ts)
- [main/helpers/download/fetchJson.ts](main/helpers/download/fetchJson.ts)
- [main/helpers/download/resumeIntegrity.ts](main/helpers/download/resumeIntegrity.ts)
- [main/helpers/fasterWhisperModelDownloader.ts](main/helpers/fasterWhisperModelDownloader.ts)
- [main/helpers/modelCatalog.ts](main/helpers/modelCatalog.ts)
- [main/helpers/modelImport.ts](main/helpers/modelImport.ts)
- [main/helpers/qwenModelCatalog.ts](main/helpers/qwenModelCatalog.ts)
- [main/helpers/qwenModelDownloader.ts](main/helpers/qwenModelDownloader.ts)
- [main/helpers/systemInfoManager.ts](main/helpers/systemInfoManager.ts)
- [main/helpers/taskManager.ts](main/helpers/taskManager.ts)
- [main/helpers/whisper.ts](main/helpers/whisper.ts)
- [prettier.config.cjs](prettier.config.cjs)
- [renderer/components/CommandPalette.tsx](renderer/components/CommandPalette.tsx)
- [renderer/components/DownModel.tsx](renderer/components/DownModel.tsx)
- [renderer/components/DownModelButton.tsx](renderer/components/DownModelButton.tsx)
- [renderer/components/Layout.tsx](renderer/components/Layout.tsx)
- [renderer/components/Models.tsx](renderer/components/Models.tsx)
- [renderer/components/resources/ModelLibrarySection.tsx](renderer/components/resources/ModelLibrarySection.tsx)
- [renderer/hooks/useLocalStorageState.tsx](renderer/hooks/useLocalStorageState.tsx)
- [renderer/lib/engineModels.ts](renderer/lib/engineModels.ts)
- [renderer/lib/fasterWhisperModels.json](renderer/lib/fasterWhisperModels.json)
- [renderer/lib/utils.ts](renderer/lib/utils.ts)
- [renderer/pages/[locale]/modelsControl.tsx](renderer/pages/[locale]/modelsControl.tsx)
- [renderer/public/locales/en/modelsControl.json](renderer/public/locales/en/modelsControl.json)
- [renderer/public/locales/zh/modelsControl.json](renderer/public/locales/zh/modelsControl.json)

</details>



## Purpose and Scope

This document provides a detailed explanation of how SmartSub manages Whisper models used for speech recognition and subtitle generation. It covers model storage, installation, download, deletion, and hardware acceleration integration. For information about using these models to generate subtitles, see [Audio Processing and Subtitle Generation](#3).

## Overview

The Whisper Model Management system enables users to download, manage, and use various versions of OpenAI's Whisper models for speech recognition. These models are used to generate subtitles from audio content and vary in size, accuracy, and language support capabilities.

```mermaid
flowchart TD
    User["User"] --> ModelsPage["Models Control Page"]
    ModelsPage --> ModelDownload["Download Model"]
    ModelsPage --> ModelDelete["Delete Model"]
    ModelsPage --> ModelImport["Import Model"]
    
    ModelDownload --> WhisperHelper["whisper.ts Helper"]
    ModelDelete --> WhisperHelper
    ModelImport --> WhisperHelper
    
    WhisperHelper --> ModelStorage["Models Directory"]
    
    subgraph "Hardware Acceleration"
        WhisperHelper --> CUDA["CUDA Detection"]
        WhisperHelper --> CoreML["CoreML Support"]
    end
    
    ModelStorage --> ModelLoading["Model Loading"]
    CUDA --> ModelLoading
    CoreML --> ModelLoading
    
    ModelLoading --> SubtitleGeneration["Subtitle Generation"]
```

Sources: [main/helpers/whisper.ts](), [renderer/pages/[locale]/modelsControl.tsx]()

## Model Storage and Organization

Whisper models are stored locally in a dedicated directory within the application's user data path. Each model is stored as a binary file with a specific naming convention.

### Model Path Configuration

The system determines the models path using the following logic:

```mermaid
flowchart TD
    Start["Start"] --> CheckSettings["Check User Settings"]
    CheckSettings --> HasCustomPath{"Has custom\nmodels path?"}
    HasCustomPath -->|"Yes"| UseCustomPath["Use custom path"]
    HasCustomPath -->|"No"| UseDefaultPath["Use default path:\nuserData/whisper-models"]
    UseCustomPath --> CreateDirIfNeeded["Create directory\nif needed"]
    UseDefaultPath --> CreateDirIfNeeded
    CreateDirIfNeeded --> ReturnPath["Return path"]
```

Sources: [main/helpers/whisper.ts:11-28]()

### Model File Structure

Models are stored with a consistent naming convention:
- Regular models: `ggml-{model_name}.bin`
- CoreML models: `ggml-{model_name}-encoder.mlmodelc` (directory)

The system can distinguish between regular and quantized models (models with compression to reduce size) using the naming pattern.

Sources: [main/helpers/whisper.ts:227-239]()

## Available Models

SmartSub supports various Whisper models with different sizes and capabilities:

| Model | Size | CoreML Support | Description |
|-------|------|----------------|-------------|
| tiny | 75 MB | Yes | Smallest model, fastest but less accurate |
| tiny.en | 77.7 MB | Yes | English-optimized tiny model |
| base | 148 MB | Yes | Basic model with reasonable accuracy |
| base.en | 148 MB | Yes | English-optimized base model |
| small | 488 MB | Yes | Better accuracy, medium speed |
| small.en | 488 MB | Yes | English-optimized small model |
| medium | 1.53 GB | Yes | High accuracy, slower processing |
| medium.en | 1.53 GB | Yes | English-optimized medium model |
| large-v1 | 3.09 GB | Yes | Original large model |
| large-v2 | 3.09 GB | Yes | Improved large model |
| large-v3 | 3.1 GB | Yes | Latest large model |
| large-v3-turbo | 1.62 GB | Yes | Optimized large model |

Additionally, quantized versions with suffixes like `-q5_1` and `-q8_0` are available with smaller file sizes.

Sources: [renderer/lib/utils.ts:8-174]()

## Model Download System

The model download system allows users to download models from either the official Hugging Face repository or a mirror site for faster downloads in certain regions.

### Download Process Flow

```mermaid
sequenceDiagram
    participant User
    participant ModelsPage as "Models Control UI"
    participant DownModel as "DownModel Component"
    participant IPC as "IPC Channel"
    participant WhisperHelper as "whisper.ts Helper"
    participant HuggingFace as "HuggingFace/Mirror"
    
    User->>ModelsPage: Select model to download
    User->>ModelsPage: Choose download source
    ModelsPage->>DownModel: Initiate download
    DownModel->>IPC: Invoke "downloadModel"
    IPC->>WhisperHelper: Call downloadModelSync()
    
    WhisperHelper->>WhisperHelper: Check if model exists
    WhisperHelper->>WhisperHelper: Determine if CoreML needed
    
    WhisperHelper->>HuggingFace: Request model file
    HuggingFace-->>WhisperHelper: Stream model data
    
    alt Needs CoreML and is Apple Silicon
        WhisperHelper->>HuggingFace: Request CoreML model
        HuggingFace-->>WhisperHelper: Stream CoreML data
        WhisperHelper->>WhisperHelper: Extract CoreML archive
    end
    
    WhisperHelper->>IPC: Send progress updates
    IPC->>DownModel: Update download progress
    DownModel->>ModelsPage: Update UI
    
    WhisperHelper-->>IPC: Download complete
    IPC-->>DownModel: Notify completion
    DownModel-->>ModelsPage: Update model list
    ModelsPage-->>User: Show success message
```

Sources: [main/helpers/whisper.ts:68-187](), [renderer/components/DownModel.tsx]()

### Download Source Selection

Users can choose between two download sources:
1. **Hugging Face Official** (`huggingface.co`) - The official repository
2. **HF Mirror** (`hf-mirror.com`) - A mirror site that may provide faster downloads in certain regions

The selected source is stored in local storage for future downloads.

Sources: [renderer/pages/[locale]/modelsControl.tsx:54-58]()

## Hardware Acceleration Support

SmartSub intelligently selects the appropriate hardware acceleration for Whisper models based on the platform and available hardware.

### Hardware Detection and Addon Selection

```mermaid
flowchart TD
    Start["loadWhisperAddon()"] --> CheckPlatform{"What platform?"}
    
    CheckPlatform -->|"Windows with CUDA enabled"| CheckCUDA{"CUDA\navailable?"}
    CheckCUDA -->|"Yes"| LoadCUDAAddon["Load CUDA addon"]
    CheckCUDA -->|"No"| LoadNoCUDAAddon["Load no-CUDA addon"]
    
    CheckPlatform -->|"Apple Silicon"| CheckCoreML{"CoreML model\nexists?"}
    CheckCoreML -->|"Yes"| LoadCoreMLAddon["Load CoreML addon"]
    CheckCoreML -->|"No"| LoadStandardAddon["Load standard addon"]
    
    CheckPlatform -->|"Other"| LoadStandardAddon
    
    LoadCUDAAddon --> LoadModule["Load native module"]
    LoadNoCUDAAddon --> LoadModule
    LoadCoreMLAddon --> LoadModule
    LoadStandardAddon --> LoadModule
    
    LoadModule --> ReturnWhisper["Return whisper function"]
```

Sources: [main/helpers/whisper.ts:244-285]()

### Acceleration Options

1. **CUDA Acceleration** - Used on Windows with compatible NVIDIA GPUs
2. **CoreML Acceleration** - Used on macOS with Apple Silicon (M1/M2/M3)
3. **Standard Processing** - Used when no hardware acceleration is available or required

For CoreML acceleration, special model files with `.mlmodelc` extension are required alongside the standard model files.

Sources: [main/helpers/whisper.ts:74-98](), [main/helpers/whisper.ts:244-285]()

## Model Management User Interface

The Models Control page provides a user interface for managing Whisper models, allowing users to:
- View installed models
- Download new models
- Delete existing models
- Import manually downloaded models
- Copy download links for manual downloading

### UI Components

```mermaid
flowchart TD
    ModelsPage["Models Control Page"] --> ModelsList["Models List Table"]
    ModelsPage --> DownloadSource["Download Source Selector"]
    ModelsPage --> ImportButton["Import Model Button"]
    
    ModelsList --> ModelRow["Model Row"]
    
    ModelRow --> ModelName["Model Name"]
    ModelRow --> DownloadLinks["Download Links"]
    ModelRow --> ModelSize["Model Size"]
    ModelRow --> ActionButton["Action Button"]
    
    ActionButton -->|"Model not installed"| DownloadButton["Download Button"]
    ActionButton -->|"Model installed"| DeleteButton["Delete Button"]
    
    DownloadButton --> DownloadProcess["Download Process"]
    DeleteButton --> DeleteModel["Delete Model"]
```

Sources: [renderer/pages/[locale]/modelsControl.tsx](), [renderer/components/DownModel.tsx](), [renderer/components/DownModelButton.tsx]()

## Model Operations

### Listing Installed Models

The system scans the models directory to identify installed models by looking for files that match the pattern `ggml-*.bin`. The function removes the prefix and suffix to display just the model name.

Sources: [main/helpers/whisper.ts:30-42]()

### Deleting Models

When a user deletes a model, the system:
1. Removes the main model file (e.g., `ggml-small.bin`)
2. If present, removes the CoreML model directory (e.g., `ggml-small-encoder.mlmodelc`)

```javascript
// Delete a model and its CoreML counterpart if it exists
export const deleteModel = async (model) => {
  const modelsPath = getPath('modelsPath');
  const modelPath = path.join(modelsPath, `ggml-${model}.bin`);
  const coreMLModelPath = path.join(
    modelsPath,
    `ggml-${model}-encoder.mlmodelc`
  );

  // Delete both the main model file and the CoreML model directory if they exist
  // ...
}
```

Sources: [main/helpers/whisper.ts:44-66]()

### Importing Models

Users can import manually downloaded models through the UI. The system will:
1. Open a file dialog for selecting a model file
2. Copy the selected file to the models directory
3. Update the models list to show the newly imported model

Sources: [renderer/pages/[locale]/modelsControl.tsx:76-88]()

## Integration with Subtitle Generation

Whisper models are loaded by the subtitle generation system using the following workflow:

1. The system determines which model to use based on user selection
2. It checks for hardware acceleration availability
3. It loads the appropriate whisper addon based on platform and acceleration
4. The selected model is used to process audio and generate subtitles

The model management system ensures that the correct models are available for this process.

Sources: [main/helpers/whisper.ts:244-285]()

## Internationalization

The model management UI supports multiple languages through i18n:

| Key | English | Chinese |
|-----|---------|---------|
| modelManagement | Model Management | 模型管理 |
| modelManagementDesc | You can manage your models here, download, delete, or import | 在这里您可以下载、删除或导入模型 |
| modelPath | Model Path | 模型路径 |
| switchDownloadSource | Switch Download Source | 切换下载源 |
| domesticMirror | Domestic Mirror (Faster) | 国内加速源（更快） |
| officialSource | HuggingFace Official Source (Slower) | HuggingFace官方源(较慢) |
| importModel | Import Model | 导入模型 |

Sources: [renderer/public/locales/en/modelsControl.json](), [renderer/public/locales/zh/modelsControl.json]()

## System Initialization

The model management system is initialized when the application starts:

1. The paths are set up based on user settings or defaults
2. The system scans for installed models
3. The UI is populated with available models and their status

This initialization happens both in the main process (for file operations) and the renderer process (for UI display).

Sources: [main/background.ts]()

---

# Page: Transcription Engines

# Transcription Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Changelog/v3.2.0-release-note.md](Changelog/v3.2.0-release-note.md)
- [docs/docs/guides/engines/parakeet.md](docs/docs/guides/engines/parakeet.md)
- [extraResources/sherpa/README.md](extraResources/sherpa/README.md)
- [extraResources/sherpa/vendor/json-result.js](extraResources/sherpa/vendor/json-result.js)
- [extraResources/sherpa/vendor/non-streaming-asr.js](extraResources/sherpa/vendor/non-streaming-asr.js)
- [extraResources/sherpa/worker/sherpa-worker.js](extraResources/sherpa/worker/sherpa-worker.js)
- [main/helpers/engines/cloudAsrEngine.ts](main/helpers/engines/cloudAsrEngine.ts)
- [main/helpers/engines/cloudAsrShared.ts](main/helpers/engines/cloudAsrShared.ts)
- [main/helpers/engines/fasterWhisperEngine.ts](main/helpers/engines/fasterWhisperEngine.ts)
- [main/helpers/engines/fireRedEngine.ts](main/helpers/engines/fireRedEngine.ts)
- [main/helpers/engines/funasrEngine.ts](main/helpers/engines/funasrEngine.ts)
- [main/helpers/engines/parakeetEngine.ts](main/helpers/engines/parakeetEngine.ts)
- [main/helpers/engines/qwenEngine.ts](main/helpers/engines/qwenEngine.ts)
- [main/helpers/engines/qwenText.ts](main/helpers/engines/qwenText.ts)
- [main/helpers/ipcEngineHandlers.ts](main/helpers/ipcEngineHandlers.ts)
- [main/helpers/parakeetModelCatalog.ts](main/helpers/parakeetModelCatalog.ts)
- [main/helpers/pythonRuntime/downloader.ts](main/helpers/pythonRuntime/downloader.ts)
- [main/helpers/pythonRuntime/paths.ts](main/helpers/pythonRuntime/paths.ts)
- [main/helpers/pythonRuntime/runtimeImporter.ts](main/helpers/pythonRuntime/runtimeImporter.ts)
- [main/helpers/sherpaOnnx/sherpaConfig.ts](main/helpers/sherpaOnnx/sherpaConfig.ts)
- [main/helpers/sherpaOnnx/sherpaFunasrRuntime.ts](main/helpers/sherpaOnnx/sherpaFunasrRuntime.ts)
- [main/service/asr/deepgramUtils.ts](main/service/asr/deepgramUtils.ts)
- [main/service/asr/gladia.ts](main/service/asr/gladia.ts)
- [main/service/asr/gladiaUtils.ts](main/service/asr/gladiaUtils.ts)
- [main/service/asr/index.ts](main/service/asr/index.ts)
- [main/service/asr/testConnection.ts](main/service/asr/testConnection.ts)
- [renderer/components/resources/EngineModelTab.tsx](renderer/components/resources/EngineModelTab.tsx)
- [renderer/components/resources/engines/panels/CloudProviderPanel.tsx](renderer/components/resources/engines/panels/CloudProviderPanel.tsx)
- [renderer/components/resources/engines/panels/FasterWhisperPanel.tsx](renderer/components/resources/engines/panels/FasterWhisperPanel.tsx)
- [renderer/components/tasks/AdvancedSheet.tsx](renderer/components/tasks/AdvancedSheet.tsx)
- [renderer/lib/providerPanelUtils.ts](renderer/lib/providerPanelUtils.ts)
- [renderer/public/locales/en/resources.json](renderer/public/locales/en/resources.json)
- [renderer/public/locales/zh/resources.json](renderer/public/locales/zh/resources.json)
- [scripts/test-qwen-scaffold.cjs](scripts/test-qwen-scaffold.cjs)
- [scripts/test-sherpa-json-result.cjs](scripts/test-sherpa-json-result.cjs)
- [types/asrProvider.ts](types/asrProvider.ts)
- [types/engine.ts](types/engine.ts)

</details>



This page documents the transcription engine adapter architecture in SmartSub (妙幕). The application relies on a unified adapter pattern (`TranscriptionEngineAdapter`) to route audio processing requests across multiple local runtimes (builtin whisper.cpp, CTranslate2-backed faster-whisper, and sherpa-onnx local model families) as well as cloud-based ASR providers.

```mermaid
graph TD
  A["TaskProcessor"] --> B["TranscriptionEngineAdapter"]
  B --> C["builtin (whisper.cpp)"]
  B --> D["faster-whisper (Python Runtime)"]
  B --> E["sherpa-onnx Families"]
  B --> F["Cloud ASR Providers"]

  E --> E1["FunASR (funasrEngine.ts)"]
  E --> E2["Qwen3-ASR (qwenEngine.ts)"]
  E --> E3["FireRedASR (fireRedEngine.ts)"]
  E --> E4["Parakeet (parakeetEngine.ts)"]
  
  D --> D1["PyEngineDownloader (downloader.ts)"]

  classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: [main/helpers/engines/fasterWhisperEngine.ts:43-45](), [main/helpers/engines/qwenEngine.ts:175-207](), [main/helpers/pythonRuntime/downloader.ts:194-211]()*

---

## 1. Engine Adapter Architecture

SmartSub abstracts all transcription backends behind the `TranscriptionEngineAdapter` interface (`[main/helpers/engines/fasterWhisperEngine.ts:43-45]()`). Each adapter implements availability checks, prewarming routines, transcription execution, and cancellation handling. The main process registers these adapters and manages execution state through IPC handlers in `[main/helpers/ipcEngineHandlers.ts:34-204]()`.

```mermaid
graph LR
  subgraph "Engine Space"
    T["TranscriptionEngineAdapter"] --> F["fasterWhisperEngine.ts"]
    T --> Q["qwenEngine.ts"]
    T --> FU["funasrEngine.ts"]
    T --> FR["fireRedEngine.ts"]
    T --> P["parakeetEngine.ts"]
  end

  subgraph "IPC & Runtime Layer"
    H["ipcEngineHandlers.ts"] --> T
    R["PyEngineDownloader"] --> F
  end

  classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: [main/helpers/engines/fasterWhisperEngine.ts:43-45](), [main/helpers/engines/qwenEngine.ts:175-207](), [main/helpers/ipcEngineHandlers.ts:34-204](), [main/helpers/pythonRuntime/downloader.ts:194-211]()*

---

## 2. Builtin whisper.cpp

The default transcription engine is built around `whisper.cpp`, utilizing GGML quantized models (`[renderer/public/locales/zh/resources.json:25-32]()`). It provides hardware acceleration tuned for Apple Silicon (M-series chips via CoreML encoders) and runs efficiently on older or low-memory systems without external dependencies or Python runtimes.

*Sources: [renderer/public/locales/zh/resources.json:25-32]()*

---

## 3. faster-whisper Python Runtime

The `faster-whisper` engine uses CTranslate2 for high-speed transcription and downloads models on demand from HuggingFace (`[renderer/public/locales/zh/resources.json:33-95]()`). It operates via a self-contained Python runtime managed by `PyEngineDownloader` (`[main/helpers/pythonRuntime/downloader.ts:194-211]()`). 

For details on runtime downloads, checksum verifications, parked staging layouts, and variant switching (`cpu` vs `cuda`), see [Python Runtime Management](#3.2.1).

*Sources: [main/helpers/engines/fasterWhisperEngine.ts:144-192](), [main/helpers/pythonRuntime/downloader.ts:194-211](), [renderer/public/locales/zh/resources.json:33-95]()*

---

## 4. sherpa-onnx Families (FunASR, Qwen3-ASR, FireRedASR, Parakeet)

The local multi-model engine family shares a unified `sherpa-onnx` native runtime bundled directly with the application (`[renderer/public/locales/zh/resources.json:96-110]()`). Different model families differ only in their model weights and parameter configurations:
- **FunASR**: Includes SenseVoice and Paraformer models, providing specialized Chinese/multilingual speech recognition with built-in inverse text normalization (`ITN`) and punctuation (`[renderer/public/locales/zh/resources.json:133-174]()`).
- **Qwen3-ASR**: Uses `qwenEngine.ts` combined with Silero VAD to segment and transcribe audio (`[main/helpers/engines/qwenEngine.ts:75-173]()`).
- **FireRedASR**: Managed via `fireRedEngine.ts` (`[main/helpers/engines/fireRedEngine.ts]`).
- **Parakeet**: NVIDIA Parakeet models managed via `parakeetEngine.ts` (`[main/helpers/engines/parakeetEngine.ts]`).

*Sources: [main/helpers/engines/qwenEngine.ts:75-173](), [renderer/public/locales/zh/resources.json:96-110]()*

---

## 5. Cloud ASR Providers

In addition to local inference, SmartSub supports cloud-based transcription providers through uniform service adapters (`[main/helpers/engines/cloudAsrEngine.ts]`). These integrate external APIs such as OpenAI-compatible endpoints, Deepgram (`[main/service/asr/deepgramUtils.ts]()`), Gladia, and other commercial STT services, handling request authentication, streaming/batch formatting, and fallback logic.

*Sources: [main/helpers/engines/cloudAsrEngine.ts](), [main/service/asr/deepgramUtils.ts:1-127]*

---

# Page: Python Runtime Management

# Python Runtime Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/helpers/ipcEngineHandlers.ts](main/helpers/ipcEngineHandlers.ts)
- [main/helpers/pythonRuntime/downloader.ts](main/helpers/pythonRuntime/downloader.ts)
- [main/helpers/pythonRuntime/paths.ts](main/helpers/pythonRuntime/paths.ts)
- [main/helpers/pythonRuntime/runtimeImporter.ts](main/helpers/pythonRuntime/runtimeImporter.ts)
- [renderer/components/resources/EngineModelTab.tsx](renderer/components/resources/EngineModelTab.tsx)
- [renderer/components/resources/FunasrModelSection.tsx](renderer/components/resources/FunasrModelSection.tsx)
- [renderer/components/resources/engines/panels/FasterWhisperPanel.tsx](renderer/components/resources/engines/panels/FasterWhisperPanel.tsx)
- [renderer/lib/funasrDownloadError.ts](renderer/lib/funasrDownloadError.ts)
- [renderer/public/locales/en/resources.json](renderer/public/locales/en/resources.json)
- [renderer/public/locales/zh/resources.json](renderer/public/locales/zh/resources.json)
- [types/engine.ts](types/engine.ts)

</details>



## Purpose and Scope
This page documents the technical design, lifecycle management, and architecture of the `PyEngineDownloader` subsystem in SmartSub (`妙幕`). The Python runtime management layer handles mirrored downloads, cryptographic checksum verifications, staging and parked directories, variant switching (between CPU and CUDA builds), local runtime imports, and protocol version compatibility checks. 

This is specifically tailored for the self-contained `faster-whisper` Python runtime environment, which bundles an embedded Python interpreter, required site-packages, and the execution bridge (`main.py`) inside a unified local distribution [main/helpers/pythonRuntime/downloader.ts:1-228](), [main/helpers/pythonRuntime/paths.ts:74-77](), [types/engine.ts:83-84]().

---

## 1. Subsystem Architecture & Core Entities

The Python runtime layer bridges the Electron main process with isolated Python interpreter processes via IPC communication and structured file layout conventions.

```mermaid
graph TD
    UI["Renderer UI (FasterWhisperPanel.tsx)"] -->|IPC: start-py-engine-download| IPC["Main IPC Layer (ipcEngineHandlers.ts)"]
    IPC --> DL["PyEngineDownloader (downloader.ts)"]
    DL --> MD["MirrorDownloader (mirrorDownloader.ts)"]
    MD --> NET[(GitHub / Ghproxy / GitCode)]
    DL --> STG["Staging & Scratch Root (.cache)"]
    STG --> VFY["Runtime Compatibility & Checksum Verification"]
    VFY -->|Success| RT["Active Engine Directory (storageRoot/py-engines/faster-whisper)"]
    VFY -->|Variant Switch| PRK["Parked Directory (.parked/faster-whisper-variant)"]
```
*Diagram 1: Natural Language Space to Code Entity Space mapping for the Python Runtime download and staging flow.*

Sources: 
- `main/helpers/pythonRuntime/downloader.ts` [main/helpers/pythonRuntime/downloader.ts:1-228]()
- `main/helpers/ipcEngineHandlers.ts` [main/helpers/ipcEngineHandlers.ts:34-102]()
- `types/engine.ts` [types/engine.ts:83-84]()

---

## 2. Downloader Lifecycle & Mirrored Downloads

The `PyEngineDownloader` class manages the state machine for fetching, extracting, and activating runtime payloads.

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Downloading: start-py-engine-download IPC
    Downloading --> Extracting: Download Complete & Checksum Validated
    Extracting --> Verifying: Tarball Extracted to Staging
    Verifying --> Completed: verifyRuntimeCompatibility passes
    Verifying --> Error: Compatibility or Checksum Failure
    Completed --> Idle: Atomic Rename to Target Directory
    Error --> Idle: Cleanup Staging
```
*Diagram 2: State machine of `PyEngineDownloader`.*

### Download Sources and Fallback Routing
Mirrored downloads leverage `MirrorDownloader` [main/helpers/pythonRuntime/downloader.ts:52-52]() supporting multiple base registries (`github`, `ghproxy`, `gitcode`) [main/helpers/pythonRuntime/paths.ts:52-57](). The artifact naming pattern incorporates platform suffix details and variant overrides:
- **CPU Variant**: Universal distribution, smaller footprint (~210MB) [renderer/components/resources/engines/panels/FasterWhisperPanel.tsx:50-50]().
- **CUDA Variant**: Full GPU build bundled with `cuBLAS`/`cuDNN` libraries for NVIDIA architectures (`windows-x64` / `linux-x64`), larger footprint (~1.4GB) [renderer/components/resources/engines/panels/FasterWhisperPanel.tsx:51-51](), [main/helpers/pythonRuntime/paths.ts:30-36]().

Sources:
- `main/helpers/pythonRuntime/downloader.ts` [main/helpers/pythonRuntime/downloader.ts:194-228]()
- `main/helpers/pythonRuntime/paths.ts` [main/helpers/pythonRuntime/paths.ts:20-57]()
- `renderer/components/resources/engines/panels/FasterWhisperPanel.tsx` [renderer/components/resources/engines/panels/FasterWhisperPanel.tsx:47-53]()

---

## 3. Staging, Scratch Directories, and Atomic Operations

To prevent partial writes, corruption, or Windows file locking conflicts during updates, runtime packages are staged inside scratch directories on the same physical volume as the target installation [main/helpers/pythonRuntime/downloader.ts:73-89]().

| Directory Function | Path Expression | Purpose |
| :--- | :--- | :--- |
| **Scratch Root** | `<pyEnginesRoot>/.cache` | Isolated scratch root ensuring atomic `fs.renameSync` operations [main/helpers/pythonRuntime/downloader.ts:74-76]() |
| **Downloads Dir**| `<pyEnginesRoot>/.cache/downloads` | Stores temporary archive files (`.tar.gz`) [main/helpers/pythonRuntime/downloader.ts:78-80]() |
| **Staging Dir**  | `<pyEnginesRoot>/.cache/staging/<engineId>` | Extraction workspace prior to structural validation [main/helpers/pythonRuntime/downloader.ts:82-84]() |
| **Previous Dir** | `<pyEnginesRoot>/.cache/previous/<engineId>` | Backup staging location during upgrades for automatic rollback [main/helpers/pythonRuntime/downloader.ts:86-89]() |
| **Parked Dir**   | `<pyEnginesRoot>/.parked/<engineId>-<variant>` | Holds alternative runtime variants for instant switching [main/helpers/pythonRuntime/paths.ts:144-160]() |

Sources:
- `main/helpers/pythonRuntime/downloader.ts` [main/helpers/pythonRuntime/downloader.ts:73-94]()
- `main/helpers/pythonRuntime/paths.ts` [main/helpers/pythonRuntime/paths.ts:144-160]()

---

## 4. Variant Switching and Parking Logic

SmartSub permits users to toggle between `cpu` and `cuda` runtime variants without triggering redundant network downloads if a previously installed variant was parked [renderer/components/resources/engines/panels/FasterWhisperPanel.tsx:88-90](), [types/engine.ts:26-30]().

When switching variants:
1. The current active runtime directory is verified for integrity [main/helpers/pythonRuntime/paths.ts:120-126]().
2. The system checks if the target variant exists within `.parked/` [main/helpers/pythonRuntime/paths.ts:166-173]().
3. If parked, an atomic directory swap rotates the current runtime into `.parked/` and promotes the parked directory to active status.
4. If absent, a download sequence is initiated for the target variant.

Sources:
- `types/engine.ts` [types/engine.ts:26-30]()
- `main/helpers/pythonRuntime/paths.ts` [main/helpers/pythonRuntime/paths.ts:120-173]()
- `renderer/components/resources/engines/panels/FasterWhisperPanel.tsx` [renderer/components/resources/engines/panels/FasterWhisperPanel.tsx:88-90]()

---

## 5. Protocol Version Checks and Compatibility Validation

Before a staging directory is promoted to active production, `verifyRuntimeCompatibility` executes a rigorous series of sanity checks [main/helpers/pythonRuntime/runtimeImporter.ts:175-184]().

```mermaid
graph TD
    STG["Staging Directory Extraction"] --> L1["1. Platform Manifest Match"]
    L1 --> L2["2. OS Interpreter Format Check"]
    L2 --> L3["3. Binary Architecture Heuristics (Mach-O/ELF/PE)"]
    L3 --> L4["4. Integrity Check (python.exe / main.py / site-packages)"]
    L4 --> L5["5. Protocol Version Range Validation"]
    L5 -->|Valid| ACT["Promote to Active Runtime"]
    L5 -->|Invalid| REJ["Abort and Return Error"]
```
*Diagram 3: Compatibility verification pipeline (`verifyRuntimeCompatibility`).*

### Protocol Version Enforcement
The remote manifest and local package include a `protocolVersion` field [types/engine.ts:45-71](). If an engine requires a newer communication protocol than supported by the current SmartSub application binary, the IPC registration layer rejects the installation, preventing protocol mismatches between Node.js and the Python subprocess [renderer/public/locales/en/resources.json:90-90]().

Sources:
- `main/helpers/pythonRuntime/runtimeImporter.ts` [main/helpers/pythonRuntime/runtimeImporter.ts:175-222]()
- `types/engine.ts` [types/engine.ts:39-81]()
- `renderer/public/locales/en/resources.json` [renderer/public/locales/en/resources.json:90-90]()

---

# Page: Subtitle Segmentation and Timing

# Subtitle Segmentation and Timing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/helpers/engines/builtinEngine.ts](main/helpers/engines/builtinEngine.ts)
- [main/helpers/subtitleCorrectionService.ts](main/helpers/subtitleCorrectionService.ts)
- [main/helpers/subtitleRefine/wordSources.ts](main/helpers/subtitleRefine/wordSources.ts)
- [main/helpers/subtitleRefineStage.ts](main/helpers/subtitleRefineStage.ts)
- [main/helpers/subtitleSegmentation.ts](main/helpers/subtitleSegmentation.ts)
- [main/service/asr/elevenlabsUtils.ts](main/service/asr/elevenlabsUtils.ts)
- [renderer/components/TaskControls.tsx](renderer/components/TaskControls.tsx)
- [renderer/components/tasks/AiRefineControl.tsx](renderer/components/tasks/AiRefineControl.tsx)
- [renderer/components/tasks/wizard/TaskWizard.tsx](renderer/components/tasks/wizard/TaskWizard.tsx)
- [renderer/lib/subtitleRefineValidation.ts](renderer/lib/subtitleRefineValidation.ts)
- [scripts/longgap/run-outcomes.ts](scripts/longgap/run-outcomes.ts)
- [scripts/longgap/run.ts](scripts/longgap/run.ts)
- [scripts/test-engine-units.ts](scripts/test-engine-units.ts)
- [scripts/test-refine-units.ts](scripts/test-refine-units.ts)
- [scripts/test-refine-validation.ts](scripts/test-refine-validation.ts)

</details>



## Purpose and Scope
This page details the implementation of subtitle segmentation, timing alignment, token-to-cue grouping, Voice Activity Detection (VAD) boundaries, short-cue merging, minimum display duration rules, word timeline sidecars, and the AI-driven subtitle refinement pipeline in SmartSub (`妙幕`). 

The subtitle segmentation architecture bridges raw token outputs or segment-level ASR streams from local engines (`whisper.cpp`, faster-whisper, sherpa-onnx families) or cloud providers into clean, readable, professional subtitle cues.

---

## 1. Token-to-Cue Grouping and Segmentation Pipeline

The core segmentation logic resides in `main/helpers/subtitleSegmentation.ts` [main/helpers/subtitleSegmentation.ts:1-] and is executed across both built-in and external engine pipelines. 

When an ASR engine runs with token timestamps enabled (e.g., `token_timestamps: true, max_len: 0` in `main/helpers/engines/builtinEngine.ts` [main/helpers/engines/builtinEngine.ts:165] ), the application receives a stream of raw tokens `NativeToken`:

```typescript
export interface NativeToken {
  text: string;
  t0: number; // Milliseconds
  t1: number; // Milliseconds
  p?: number; // Confidence probability
}
```

The transformation pipeline converts raw token arrays into SRT-compatible triples (`TokenTriple`: `[startStr, endStr, text]`) through the following ordered stages:

```mermaid
graph TD
    A["Raw Tokens (NativeToken[])"] --> B["tokensToTriples()"]
    B --> C["clampTriplesToSpeechSegments()"]
    C --> D["groupTokenCues()"]
    D --> E["mergeShortCues()"]
    E --> F["enforceMinDisplayDuration()"]
    F --> G["Final Subtitle Cues (TokenTriple[])"]

  subgraph "Code Entities"
    B
    C
    D
    E
    F
  end
```
*Sources: `scripts/test-engine-units.ts`, `main/helpers/subtitleSegmentation.ts`*

### Key Functions & Implementation

- **`tokensToTriples()`**: Maps raw token durations and texts into initial millisecond-precision intervals.
- **`clampTriplesToSpeechSegments()`**: Absorbs tokens that cross silence gaps back into valid VAD speech boundaries.
- **`groupTokenCues()`**: Groups tokens using configurable limits defined in `GroupTokenCuesOptions`:
  - `maxGapSeconds` (default: `0.5`s): Triggers a split when adjacent tokens exceed this gap (natural pauses/silence).
  - `maxDurationSeconds` (default: `8`s): Hard limit on maximum cue duration.
  - `maxWidth` / `softMaxWidth`: Visual width limitations calculated via East-Asian-Width approximation (`visualWidth()`), where CJK and full-width characters count as `2` and others as `1`.
- **`mergeShortCues()`**: Merges single-character or micro-fragments into adjacent cues to prevent flashing subtitles.
- **`enforceMinDisplayDuration()`**: Enforces minimum readable display duration guards.

---

## 2. VAD and Speech Boundary Handling

SmartSub incorporates Voice Activity Detection (VAD) both at the C++ addon level (`ggml-silero-v6.2.0.bin`) and via isolated worker runtimes (`sherpa-onnx` silero VAD). 

```mermaid
graph TD
    A["Audio File Input"] --> B["VAD Engine Detects Speech Intervals"]
    B --> C["vadSegmentsToSpeech()"]
    C --> D["clampCuesToDominantSegments()"]
    D --> E["dropCuesInDeepSilence()"]
    E --> F["Trimmed Subtitle Timeline"]

  subgraph "Code Entities"
    C -->|main/helpers/subtitleSegmentation.ts| D
    D -->|main/helpers/subtitleSegmentation.ts| E
  end
```
*Sources: `scripts/test-engine-units.ts`, `main/helpers/subtitleSegmentation.ts`*

- **`vadSegmentsToSpeech()`**: Converts raw VAD timestamp markers into structured speech time domains.
- **`clampCuesToDominantSegments()`**: Aligns boundary edges of generated cues with dominant VAD speech blocks, preventing drift into unvoiced regions.
- **`dropCuesInDeepSilence()`**: Filters out hallucinated text generated during deep acoustic silence intervals.

---

## 3. Word Timeline Sidecars

To support interactive proofreading, waveform alignment, and karaoke-style rendering, SmartSub produces word timeline sidecar files alongside subtitle outputs.

```mermaid
graph TD
    A["Engine Raw Tokens / Timed Words"] --> B["refineWordsFromNativeTokens()"]
    B --> C["refineWordsFromTimedWords()"]
    C --> D["writeWordTimelineSidecar()"]
    D --> E["Sidecar JSON File (*.words.json)"]

  subgraph "Code Entities"
    B -->|main/helpers/subtitleRefine/wordSources.ts| C
    C -->|main/helpers/subtitleRefine/wordSources.ts| D
    D -->|main/helpers/wordTimelineSidecar.ts| E
  end
```
*Sources: `main/helpers/subtitleRefine/wordSources.ts`, `main/helpers/wordTimelineSidecar.ts`*

The converters transform engine-specific formats into unified `RefineWord` units containing millisecond boundaries and confidence metrics (`p`), which are serialized into sidecar assets.

---

## 4. AI Subtitle Refinement Pipeline

The AI subtitle refinement pipeline (`main/helpers/subtitleRefineStage.ts`) executes after initial ASR transcription and before translation or final formatting. It consists of two sequential passes: **AI Semantic Segmentation** and **AI Text Correction**.

```mermaid
graph TD
    A["ASR SRT Output"] --> B["runSubtitleRefineStage()"]
    B --> C["resolveRefineProvider()"]
    C --> D["Pass A: runAiSegmentation()"]
    D --> E["Pass B: runAiCorrection()"]
    E --> F["Atomic File Replacement"]
    
  subgraph "Code Entities"
    B -->|main/helpers/subtitleRefineStage.ts| C
    C -->|main/helpers/subtitleRefineStage.ts| D
    D -->|main/helpers/subtitleRefine/segmentationRunner.ts| E
    E -->|main/helpers/subtitleRefine/correctionRunner.ts| F
  end
```
*Sources: `main/helpers/subtitleRefineStage.ts`, `renderer/lib/subtitleRefineValidation.ts`*

### Service Resolution and Validation
- **`resolveRefineProvider()`**: Inspects task configuration (`formData`). If `refineProvider` is set to `'follow-translation'`, it resolves to the active AI translation provider. Otherwise, it loads the explicitly configured AI provider from the electron-store.
- **`validateRefineProviderConfig()`**: Validates configuration readiness in the UI (`renderer/lib/subtitleRefineValidation.ts`), ensuring that active AI features have correctly configured AI-backed providers with valid API keys before task execution is permitted by `TaskControls.tsx` and `TaskWizard.tsx`.
- **Degraded Fallback**: If the refine provider is unconfigured or encounters an unhandled runtime error during processing, the pipeline gracefully logs a warning, skips refinement, assigns `refineSubtitleError`, and continues the pipeline without failing the task.

---

## 5. Summary Table of Key Segmentation and Timing Modules

| Module Path | Primary Role | Key Exports |
| :--- | :--- | :--- |
| `main/helpers/subtitleSegmentation.ts` | Token-to-cue grouping, VAD clamping, duration limits | `groupTokenCues`, `tokensToTriples`, `enforceMinDisplayDuration` |
| `main/helpers/subtitleRefineStage.ts` | Orchestration of AI segmentation and text correction passes | `runSubtitleRefineStage`, `resolveRefineProvider`, `getRefineStageConfig` |
| `renderer/lib/subtitleRefineValidation.ts`| UI readiness checks and error message localization for AI refinement | `validateRefineProviderConfig`, `getRefineValidationErrorMessage` |
| `main/helpers/subtitleRefine/wordSources.ts` | Normalization of engine tokens/words to unified timeline structures | `refineWordsFromNativeTokens`, `refineWordsFromTimedWords`, `collectSuspectWords` |

*Sources: `scripts/test-engine-units.ts`, `main/helpers/subtitleSegmentation.ts`, `main/helpers/subtitleRefineStage.ts`, `renderer/lib/subtitleRefineValidation.ts`*

---

# Page: Speaker Diarization and Manuscript Matching

# Speaker Diarization and Manuscript Matching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/helpers/dubbing/textNormalization.ts](main/helpers/dubbing/textNormalization.ts)
- [main/helpers/manuscriptMatching.ts](main/helpers/manuscriptMatching.ts)
- [main/helpers/manuscriptMatchingStage.ts](main/helpers/manuscriptMatchingStage.ts)
- [main/helpers/speakerDiarization/alignment.ts](main/helpers/speakerDiarization/alignment.ts)
- [main/helpers/taskProcessor.ts](main/helpers/taskProcessor.ts)
- [renderer/components/tasks/ManuscriptControl.tsx](renderer/components/tasks/ManuscriptControl.tsx)
- [scripts/test-manuscript-matching.ts](scripts/test-manuscript-matching.ts)
- [scripts/test-speaker-diarization.ts](scripts/test-speaker-diarization.ts)
- [types/index.ts](types/index.ts)
- [types/speakerDiarization.ts](types/speakerDiarization.ts)
- [types/taskSnapshot.ts](types/taskSnapshot.ts)

</details>



This section details the technical implementation of speaker diarization (clustering speakers from audio and aligning them to subtitle cues) and reference manuscript matching (aligning raw text manuscripts to existing ASR timelines without altering timestamp invariants). These features enhance localization quality by attributing dialogue to specific speakers and correcting ASR phonetic errors using authoritative source documents.

---

## 1. Speaker Diarization and Cue Alignment

Speaker diarization processes extracted media audio to segment speech regions by distinct speakers (typically via `sherpa-onnx` runtime backends) and maps these temporal intervals to timed subtitle cues [main/helpers/speakerDiarization/alignment.ts:1-7]().

### Data Structures and Normalization
Native diarization segments are defined with start times, end times, and zero-based speaker IDs [main/helpers/speakerDiarization/alignment.ts:9-13](). Subtitle cues are expressed in milliseconds [main/helpers/speakerDiarization/alignment.ts:1-7]().
* `SpeakerDiarizationSegment`: `{ start: number, end: number, speaker: number }` [main/helpers/speakerDiarization/alignment.ts:9-13]()
* `TimedSubtitleCue`: `{ startMs: number, endMs: number, text: string }` [main/helpers/speakerDiarization/alignment.ts:15-19]()
* `SpeakerAssignment`: `{ speakers: number[], coveredSeconds: number }` [main/helpers/speakerDiarization/alignment.ts:21-26]()

Segments are validated and sorted using `normalizeDiarizationSegments()` [main/helpers/speakerDiarization/alignment.ts:60-74](), which discards negative durations, invalid indices, or non-finite numbers.

### Temporal Overlap Assignment
The function `alignSpeakersToCues()` computes the overlap between each subtitle cue interval and sorted diarization segments [main/helpers/speakerDiarization/alignment.ts:76-140](). It ranks speakers by their total covered duration within the cue window.
* **Primary Speaker**: The speaker with the maximum overlap, provided their coverage exceeds both `minCoverageSeconds` and `minCoverageRatio` [main/helpers/speakerDiarization/alignment.ts:114-123]().
* **Overlapping Speakers**: Secondary speakers meeting `overlapMinSeconds` and `overlapRelativeRatio` thresholds are appended to support multi-speaker turns [main/helpers/speakerDiarization/alignment.ts:125-133]().

```mermaid
graph TD
  subcode["TimedSubtitleCue[]"] --> align["alignSpeakersToCues()"]
  seg["SpeakerDiarizationSegment[]"] --> normalize["normalizeDiarizationSegments()"]
  normalize --> align
  align --> rank["Rank Overlap By Speaker"]
  rank --> primary["Select Primary Speaker (>minCoverage)"]
  rank --> secondary["Select Secondary Speakers (overlapRatio)"]
  primary --> assign["SpeakerAssignment[]"]
  secondary --> assign
  assign --> annotate["annotateCuesWithSpeakers()"]
  annotate --> out["[Speaker 1 + Speaker 2] Text"]

  classDef default font-family:sans-serif;
```
*Sources: [main/helpers/speakerDiarization/alignment.ts:60-140](), [main/helpers/speakerDiarization/alignment.ts:166-181]()*

### Sidecar Metadata and Subtitle Embedding
Speaker rosters are managed via one-based IDs (`Speaker 1`, `Speaker 2`) [main/helpers/speakerDiarization/alignment.ts:142-146]() to remain language-neutral. 
* `speakerIdsForCues()` produces sidecar metadata arrays for downstream consumers [main/helpers/speakerDiarization/alignment.ts:152-160]().
* `annotateCuesWithSpeakers()` prepends clean, idempotent prefix labels to cue text [main/helpers/speakerDiarization/alignment.ts:166-181]().
* `shouldEmbedSpeakerLabels()` governs whether speaker prefixes are permanently baked into output subtitle files or retained solely in metadata sidecars [types/speakerDiarization.ts:35-42]().
* `supportsSpeakerDiarizationTask()` and `enforceSpeakerDiarizationTaskBoundary()` ensure text-only or translation-only tasks strip diarization configurations [types/speakerDiarization.ts:93-117]().

Sources: [main/helpers/speakerDiarization/alignment.ts:1-181](), [types/speakerDiarization.ts:1-117]()

---

## 2. Reference Manuscript Matching Architecture

Reference manuscript matching aligns an external, clean text document (`.txt`, `.md`, `.markdown`) against generated ASR transcripts. This corrects phonetic misrecognitions while guaranteeing that subtitle timestamps remain perfectly untouched [scripts/test-manuscript-matching.ts:3-12]().

### Configuration and Selection
Manuscripts can be configured globally or scoped per file [main/helpers/manuscriptMatching.ts:133-173](). `getManuscriptConfig()` resolves path priorities, handling explicit `__none__` bypass tokens [main/helpers/manuscriptMatching.ts:143-164]().
* `ManuscriptConfig`: `{ path: string, name: string }` [main/helpers/manuscriptMatching.ts:29-32]()
* `LoadedManuscript`: Extends config with raw text, pre-segmented units, encoding metadata, and character bounds [main/helpers/manuscriptMatching.ts:34-42]().
* `ManuscriptSelectionPayload`: Lightweight IPC payload sent to the renderer without full manuscript text body [main/helpers/manuscriptMatching.ts:44-49]().

### Robust File Reading and Decoding
`readManuscriptFile()` (and underlying `decodeManuscriptBuffer()`) enforces strict safety bounds:
* File size restrictions (`MANUSCRIPT_MAX_BYTES` = 1 MiB) [main/helpers/manuscriptMatching.ts:5]()
* Character and unit count limits (`MANUSCRIPT_MAX_COMPARABLE_CHARS` = 500,000; `MANUSCRIPT_MAX_UNITS` = 20,000) [main/helpers/manuscriptMatching.ts:6-7]()
* Encoding fallbacks supporting BOM detection for UTF-8, UTF-16LE, UTF-16BE, and a deterministic fallback to `GB18030`/`GBK` for legacy Chinese text files on Windows [main/helpers/manuscriptMatching.ts:192-230]().

### Normalization and Segmentation
Markdown files are cleaned via `normalizeManuscriptText()`, removing YAML frontmatter block markers, HTML comments, and link URLs while preserving visible headings, lists, and prose [main/helpers/manuscriptMatching.ts:236-247](). Text is subsequently broken into segment units optimized for sentence-level alignment [scripts/test-manuscript-matching.ts:7]().

```mermaid
graph TD
  file["Raw Manuscript File"] --> read["readManuscriptFile()"]
  read --> decode["decodeManuscriptBuffer() [UTF-8 / UTF-16 / GB18030]"]
  decode --> check["Validate Size & Limits (<1MiB)"]
  check --> norm["normalizeManuscriptText(markdown = true)"]
  norm --> strip["Strip Frontmatter & URL Links"]
  strip --> seg["segmentManuscript()"]
  seg --> units["LoadedManuscript.units[]"]

  classDef default font-family:sans-serif;
```
*Sources: [main/helpers/manuscriptMatching.ts:1-247](), [scripts/test-manuscript-matching.ts:1-34]*

---

## 3. Manuscript-to-Timeline Alignment Engine

The core alignment algorithm (`matchManuscriptToCues()`) resolves discrepancies between ASR output and source manuscripts using monotonic sequence matching, fuzzy sub-segment comparisons, and far-anchor recovery [scripts/test-manuscript-matching.ts:8]().

### Stage Pipeline Execution
The task processor executes manuscript matching as a non-fatal post-ASR stage via `runManuscriptMatchingStage()` [main/helpers/manuscriptMatchingStage.ts:75-215]().

```mermaid
graph TD
  start["runManuscriptMatchingStage()"] --> load["Read SRT & Manuscript Files"]
  load --> parse["parseSubtitleCues()"]
  parse --> match["matchManuscriptToCues(sourceCues, manuscriptText)"]
  match --> check{"Replaced Cues > 0?"}
  check -->|No| degrade["Degrade to Warning (Keep ASR)"]
  check -->|Yes| timeline{"Timeline Invariant Valid?"}
  timeline -->|Violation| degrade
  timeline -->|Valid| atomic["atomicReplaceTextFile()"]
  atomic --> done["Stage Completed (done)"]

  classDef default font-family:sans-serif;
```
*Sources: [main/helpers/manuscriptMatchingStage.ts:75-215]()*

### Invariants and Safety Degradation
To prevent data corruption, `runManuscriptMatchingStage()` enforces strict validation guards:
1. **Zero Replacement Check**: If no high-confidence matches are discovered (`outcome.replacedCues === 0`), the stage degrades gracefully to a warning state, preserving original ASR text [main/helpers/manuscriptMatchingStage.ts:148-151]().
2. **Timeline Invariant Check**: The start and end timestamps of every modified cue must match the original ASR parsed timestamps down to the millisecond [main/helpers/manuscriptMatchingStage.ts:152-164]().
3. **Atomic Replacement**: File modifications are written via `atomicReplaceTextFile()`, ensuring disk operations are flushed safely before atomic renaming [main/helpers/manuscriptMatchingStage.ts:193-195]().

Sources: [main/helpers/manuscriptMatching.ts:1-1274](), [main/helpers/manuscriptMatchingStage.ts:1-216]()

---

## 4. Integration with Dubbing and TTS

When speaker diarization or dubbing pipelines consume subtitle cues, formatting markers must be isolated from synthesized speech text.

`normalizeDubbingSpeechText()` strips speaker label prefixes (such as `[Speaker 1]`) prior to passing text to Text-to-Speech (TTS) engines, ensuring speech synthesizers do not vocalize metadata tags while preserving genuine bracketed stage directions [main/helpers/dubbing/textNormalization.ts:9-12]() [scripts/test-speaker-diarization.ts:118-134]().

Sources: [main/helpers/dubbing/textNormalization.ts:1-12](), [scripts/test-speaker-diarization.ts:1-357]()

---

# Page: Translation System

# Translation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/helpers/providerManager.ts](main/helpers/providerManager.ts)
- [main/helpers/utils.ts](main/helpers/utils.ts)
- [main/translate/index.ts](main/translate/index.ts)
- [main/translate/services/ai.ts](main/translate/services/ai.ts)
- [main/translate/services/api.ts](main/translate/services/api.ts)
- [main/translate/services/translationProvider.ts](main/translate/services/translationProvider.ts)
- [main/translate/types/index.ts](main/translate/types/index.ts)
- [renderer/pages/[locale]/translateControl.tsx](renderer/pages/[locale]/translateControl.tsx)
- [renderer/public/locales/en/common.json](renderer/public/locales/en/common.json)
- [renderer/public/locales/en/translateControl.json](renderer/public/locales/en/translateControl.json)
- [renderer/public/locales/zh/common.json](renderer/public/locales/zh/common.json)
- [renderer/public/locales/zh/translateControl.json](renderer/public/locales/zh/translateControl.json)
- [types/provider.ts](types/provider.ts)

</details>



The Translation System handles the conversion of subtitle content between languages using diverse translation providers, ranging from traditional machine translation APIs to advanced large language models (LLMs). It manages batching, concurrency, formatting, glossary injection, alignment validation, and post-processing.

This is a parent page providing a high-level overview. For deep technical details, refer to the child pages:
- [Translation Providers](#4.1) — Covers provider metadata, configuration persistence, schema migration [main/helpers/providerManager.ts:1-68](), fallback chains [main/translate/services/translationProvider.ts:38-64](), rate limiting, and individual service implementations.
- [AI Batch Translation and Alignment](#4.2) — Covers echo anchoring, JSON schema structured output [types/provider.ts:43-55](), spot repair [main/translate/services/ai.ts:82-168](), untranslated detection [main/translate/services/ai.ts:32-34](), and thinking-mode controls.
- [Glossaries and Custom Prompts](#4.3) — Covers glossary storage, matching, conflict resolution [main/translate/services/translationProvider.ts:87-95](), prompt templates [types/provider.ts:210-241](), and custom request parameters.

Sources: [main/helpers/providerManager.ts:1-68](), [main/translate/services/translationProvider.ts:38-95](), [types/provider.ts:43-241]()

## 1. Subtitle Translation Pipeline and Architecture

The translation pipeline starts when `translate()` [main/translate/index.ts:40-49]() reads a raw subtitle file, parses entries via `parseSubtitleEntries()` [main/translate/index.ts:116-119](), and dispatches them through `translateWithProvider()` [main/translate/services/translationProvider.ts:66-81](). Depending on whether the selected provider is AI-powered (`provider.isAi`), execution routes to either `handleAIBatchTranslation()` [main/translate/services/ai.ts:170-211]() or `handleAPIBatchTranslation()` [main/translate/services/api.ts:27-34]().

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace ["Natural Language Translation Domain"]
        UserSubtitles["Raw Subtitle File (.srt/.vtt)"] --> Parser["Subtitle Parser"]
        Parser --> Dispatcher["Provider Dispatcher"]
        Dispatcher --> AIPath["AI Contextual Translation"]
        Dispatcher --> APIPath["Traditional MT API"]
        AIPath --> OutputWriter["Post-Processing & File Writer"]
        APIPath --> OutputWriter
    end

    subgraph CodeEntitySpace ["Code Entity Mapping"]
        Parser --> ParseFn["parseSubtitleEntries() [main/helpers/subtitleFormats.ts]"]
        Dispatcher --> TransProvider["translateWithProvider() [main/translate/services/translationProvider.ts:66]"]
        TransProvider --> AIBatch["handleAIBatchTranslation() [main/translate/services/ai.ts:170]"]
        TransProvider --> APIBatch["handleAPIBatchTranslation() [main/translate/services/api.ts:27]"]
        AIBatch --> RepairFn["repairSubtitleEntry() [main/translate/services/ai.ts:100]"]
        OutputWriter --> TranslateMain["translate() [main/translate/index.ts:40]"]
    end
```

Sources: [main/translate/index.ts:40-120](), [main/translate/services/translationProvider.ts:66-157](), [main/translate/services/ai.ts:100-211](), [main/translate/services/api.ts:27-34]()

## 2. Translation Provider Integration

Providers are cataloged in `TRANSLATOR_MAP` [main/translate/services/translationProvider.ts:41-64](), mapping identifiers like `openai`, `volc`, `baidu`, `deeplx`, and `autoFree` to their corresponding service functions. Providers support fallback chains [main/translate/services/translationProvider.ts:38-64]() and automatic retries in case of rate-limiting or service degradation.

```mermaid
flowchart LR
    subgraph NaturalLanguageSpace ["Provider Dispatch & Fallback"]
        Config["Provider Config"] --> MapLook["TRANSLATOR_MAP Lookup"]
        MapLook --> Primary["Primary Provider Execution"]
        Primary -.-> |Failure / Quota Exceeded| Fallback["ProviderFallbackRunner"]
        Fallback --> Backup["Backup Service Instance"]
    end

    subgraph CodeEntitySpace ["Code Entity Mapping"]
        MapLook --> TransMap["TRANSLATOR_MAP [main/translate/services/translationProvider.ts:41]"]
        Primary --> AIOrAPI["handleAIBatchTranslation() / handleAPIBatchTranslation()"]
        Fallback --> FallbackRunner["ProviderFallbackRunner [main/translate/services/providerFallback.ts]"]
    end
```

For detailed information on individual service implementations, metadata, configuration forms, and fallback management, see [Translation Providers](#4.1).

Sources: [main/translate/services/translationProvider.ts:38-64](), [main/translate/services/ai.ts:170-211](), [main/translate/services/api.ts:27-34]()

## 3. AI Batch Processing, Alignment, and Refinement

AI-based translation groups subtitles into dynamic batches [main/translate/services/ai.ts:199-211]() and injects system prompts [types/provider.ts:210-241]() along with glossary context. To prevent model drift, merging, or line-skipping, the system enforces echo anchoring (`src`/`tr` keys) [types/provider.ts:205-241]() combined with strict JSON schema validation. When a translation fails validation or returns untranslated text [main/translate/services/ai.ts:32-34](), `repairSubtitleEntry()` [main/translate/services/ai.ts:100-168]() performs targeted spot repair.

For deep technical details on echo anchoring, JSON schema generation, and untranslated detection, see [AI Batch Translation and Alignment](#4.2).

Sources: [types/provider.ts:205-241](), [main/translate/services/ai.ts:32-211]()

## 4. Glossaries, Prompt Templates, and Custom Parameters

To maintain domain-specific consistency, active glossary entries are resolved via `getActiveGlossaryResolution()` [main/translate/services/translationProvider.ts:88-95]() and embedded into prompts. Users can override default system and user prompts or supply custom HTTP headers and body parameters via `CustomParameterConfig` [types/provider.ts:59-68]().

For detailed documentation on glossary storage, conflict resolution, and custom parameter editing, see [Glossaries and Custom Prompts](#4.3).

Sources: [main/translate/services/translationProvider.ts:87-95](), [types/provider.ts:59-68]()

---

# Page: Translation Providers

# Translation Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/helpers/providerManager.ts](main/helpers/providerManager.ts)
- [main/helpers/utils.ts](main/helpers/utils.ts)
- [main/service/aliyun.ts](main/service/aliyun.ts)
- [main/service/azure.ts](main/service/azure.ts)
- [main/service/azureOpenai.ts](main/service/azureOpenai.ts)
- [main/service/baidu.ts](main/service/baidu.ts)
- [main/service/bingFree.ts](main/service/bingFree.ts)
- [main/service/deeplx.ts](main/service/deeplx.ts)
- [main/service/doubao.ts](main/service/doubao.ts)
- [main/service/google.ts](main/service/google.ts)
- [main/service/googleFree.ts](main/service/googleFree.ts)
- [main/service/index.ts](main/service/index.ts)
- [main/service/ollama.ts](main/service/ollama.ts)
- [main/service/openai.ts](main/service/openai.ts)
- [main/service/qwenMt.ts](main/service/qwenMt.ts)
- [main/service/thinkingControl.ts](main/service/thinkingControl.ts)
- [main/service/volc.ts](main/service/volc.ts)
- [main/translate/services/fallback.ts](main/translate/services/fallback.ts)
- [main/translate/services/translationProvider.ts](main/translate/services/translationProvider.ts)
- [main/translate/utils/rateLimiter.ts](main/translate/utils/rateLimiter.ts)
- [renderer/pages/[locale]/translateControl.tsx](renderer/pages/[locale]/translateControl.tsx)
- [renderer/public/locales/en/common.json](renderer/public/locales/en/common.json)
- [renderer/public/locales/en/translateControl.json](renderer/public/locales/en/translateControl.json)
- [renderer/public/locales/zh/common.json](renderer/public/locales/zh/common.json)
- [renderer/public/locales/zh/translateControl.json](renderer/public/locales/zh/translateControl.json)
- [scripts/test-free-translators.cjs](scripts/test-free-translators.cjs)
- [scripts/test-qwen-mt.ts](scripts/test-qwen-mt.ts)
- [scripts/test-thinking-control.ts](scripts/test-thinking-control.ts)
- [scripts/test-translation-cancel.ts](scripts/test-translation-cancel.ts)
- [scripts/test-translation-proxy.cjs](scripts/test-translation-proxy.cjs)
- [types/provider.ts](types/provider.ts)

</details>



## Purpose and Scope

This document specifies the translation provider system in SmartSub, covering provider metadata structures, configuration schemas, version migration lifecycles (`providerVersion`), runtime fallback chains, rate-limiting strategies, and individual backend service implementations (including OpenAI, Ollama, Azure OpenAI, Volcengine, Baidu, Aliyun, DeepLX, free translation aggregators, and Qwen-MT).

For details on how translation fits into the broader media pipeline, see [Translation System](#4).

Sources: [types/provider.ts:1-68](), [main/helpers/providerManager.ts:1-16](), [main/translate/services/translationProvider.ts:1-64]()

---

## Translation Provider Architecture & Service Dispatch

The translation routing layer centers on `translateWithProvider`, which resolves active glossary entries, sets up execution signals via `getTaskSignal()`, instantiates a `ProviderFallbackRunner`, and dispatches requests to either AI-based batch handlers or traditional API handlers based on `provider.isAi`.

```mermaid
graph TD
    subgraph "Translation Dispatch Layer [main/translate/services/translationProvider.ts]"
        A["translateWithProvider"] --> B{{"provider.isAi"}}
        B -->|True| C["handleAIBatchTranslation"]
        B -->|False| D["handleAPIBatchTranslation"]
        A --> E["ProviderFallbackRunner"]
    end
    
    subgraph "Service Implementation Map [TRANSLATOR_MAP]"
        C --> F["openaiTranslator"]
        C --> G["ollamaTranslator"]
        C --> H["azureOpenaiTranslator"]
        D --> I["volcTranslator"]
        D --> J["baiduTranslator"]
        D --> K["aliyunTranslator"]
        D --> L["deeplxTranslator"]
        D --> M["createFallbackTranslator (autoFree)"]
        D --> N["qwenMtTranslator"]
    end
    
    E -->|Failure/Quota Exceeded| O["Retry Next Fallback Instance"]

    Sources: [main/translate/services/translationProvider.ts:41-157]()
```

Sources: [main/translate/services/translationProvider.ts:41-157]()

---

## Provider Metadata, Configuration and Types

Providers are typed using `ProviderType` and `Provider` interfaces. Fields define configuration keys, label translations, UI input types (`text`, `password`, `url`, `number`, `switch`, `select`, `chain`), and validation boundaries.

```mermaid
classDiagram
    class ProviderType {
        +string id
        +string name
        +ProviderField[] fields
        +boolean isBuiltin
        +boolean isAi
        +string group
    }
    
    class ProviderField {
        +string key
        +string label
        +string type
        +boolean required
        +any defaultValue
        +string tips
    }
    
    class Provider {
        +string id
        +string name
        +string type
        +boolean isAi
        +string[] fallbackProviderIds
    }
    
    class ExtendedProvider {
        +CustomParameterConfig customParameters
    }
    
    ProviderType "1" --> "*" ProviderField : contains
    Provider <|-- ExtendedProvider : extends
```

Sources: [types/provider.ts:1-68]()

---

## Configuration Migration and Versioning (`providerVersion`)

Provider configurations stored in `electron-store` undergo schema validation and version migration managed by `getAndInitializeProviders()`. The current version tracker `CURRENT_PROVIDER_VERSION` is set to `25`.

```mermaid
sequenceDiagram
    participant UI as Renderer UI
    participant PM as providerManager.ts
    participant Store as electron-store
    
    UI->>PM: getAndInitializeProviders()
    PM->>Store: get("translationProviders")
    PM->>Store: get("providerVersion")
    
    alt savedVersion === CURRENT_PROVIDER_VERSION (25)
        PM-->>UI: Return normalized providers
    else savedVersion < CURRENT_PROVIDER_VERSION
        PM->>PM: migrateProviders(savedProviders)
        PM->>Store: set("translationProviders", migrated)
        PM->>Store: set("providerVersion", 25)
        PM-->>UI: Return migrated providers
    end

    Sources: [main/helpers/providerManager.ts:15-48]()
```

Key migration milestones tracked by `CURRENT_PROVIDER_VERSION`:
* **v21**: Prompt upgrade introducing the `src`/`tr` echo-anchoring protocol and `echoAnchoring` default.
* **v22**: `enableThinking` switch defaulting to false.
* **v23**: Independent Qwen-MT provider registration.
* **v24**: Same-type fallback instance chains (`normalizeFallbackProviderIds`).
* **v25**: AI batch size and concurrency tuning.

Sources: [main/helpers/providerManager.ts:10-16](), [types/provider.ts:189-246]()

---

## Fallback Chains and Rate Limiting

### Fallback Mechanism
When a primary provider instance fails or exceeds quota, `ProviderFallbackRunner` intercepts the failure and iterates through `fallbackProviderIds` restricted to matching `type` instances.
For the default free provider (`autoFree`), a predefined fallback chain is invoked: `['bingFree', 'googleFree', 'deeplx']`.

```typescript
export const DEFAULT_FREE_FALLBACK_CHAIN = ['bingFree', 'googleFree', 'deeplx'];
```

### Rate Limiting
APIs with strict QPS (Queries Per Second) thresholds—such as Tencent Cloud or NiuTrans—utilize internal rate limiters (`main/translate/utils/rateLimiter.ts`) enforcing configurable request interval pacing (e.g., `TENCENT_DEFAULT_REQUEST_INTERVAL_SECONDS = 0.25`).

Sources: [main/translate/services/translationProvider.ts:38-39](), [types/provider.ts:123](), [main/translate/utils/rateLimiter.ts:1-1]()

---

## Individual Service Implementations

### 1. OpenAI and OpenAI-Compatible Adapters (`openai.ts`)
Handles standard OpenAI endpoints as well as compatible services (DeepSeek, DeerAPI, SiliconFlow, Gemini compatible endpoints, and custom relays).
* **Base URL Normalization**: `normalizeOpenAIBaseURL` strips trailing `/chat/completions` paths and flags misuse of `/models` endpoints.
* **Structured Output Fallback**: Dynamically toggles through `STRUCTURED_OUTPUT_MODES` (`json_schema` → `json_object` → `disabled`) when endpoints reject JSON schema constraints.
* **Thinking Parameter Integration**: Injects or suppresses reasoning flags (`reasoning_effort` or `think` blocks) via `thinkingControl.ts`.

Sources: [main/service/openai.ts:46-163]()

### 2. Ollama Local LLM Adapter (`ollama.ts`)
Interfaces with local instances over `/api/chat` (with automatic upgrade fallback from legacy `/api/generate` endpoints).
* **Context Windows**: Explicitly injects `num_ctx: 8192` into request options to prevent translation truncation during large batch processing.
* **Schema Handling**: Combines native `format` constraints with minimized system prompt instructions to preserve context length.

Sources: [main/service/ollama.ts:66-175]()

### 3. Azure OpenAI Adapter (`azureOpenai.ts`)
Parses Azure deployment URL structures (`deployments/{deploymentName}/chat/completions`) and manages API version compatibility (requiring `>= 2023.12` for `json_schema` structured outputs).

Sources: [main/service/azureOpenai.ts:36-158]()

### 4. Traditional Cloud APIs (Baidu, Volc, Aliyun, Tencent, Xunfei, NiuTrans)
* **Baidu / Volc / Aliyun**: Batch-oriented API translators handling segmented arrays up to specific limits (Baidu max 18, Volc max 16, Aliyun recommended 15).
* **Tencent / Xunfei / NiuTrans**: Single-segment text APIs (`batchSize = 1`) coupled with interval delays to maintain time-code alignment.

Sources: [renderer/public/locales/zh/translateControl.json:49-65]()

### 5. DeepLX and Free Translators (`deeplx.ts`, `bingFree.ts`, `googleFree.ts`)
* **DeepLX**: Communicates with a local server deployment (default `http://localhost:1188/translate`).
* **Free Translators**: Aggregated fallback runners (`autoFree`) routing through Bing and Google free web endpoints.

Sources: [renderer/public/locales/zh/translateControl.json:78-80](), [main/translate/services/translationProvider.ts:38-58]()

### 6. Qwen-MT Specialized Service (`qwenMt.ts`)
A dedicated DashScope machine translation engine sending specialized translation options (`translation_options`) alongside raw source strings.

Sources: [main/translate/services/translationProvider.ts:28](), [renderer/public/locales/zh/translateControl.json:92-93]()

---

## Security and Credential Sanitization

In order to prevent credential leaks in log outputs, the logging pipeline applies `sanitizeObject` and `sanitizeLogMessage` from `main/helpers/utils.ts`. These utilities scan for sensitive keys (e.g., `apikey`, `secret`, `token`, `authorization`) and mask their values (retaining only the first and last 2 characters).

```mermaid
graph TD
    subgraph "Logging Pipeline [main/helpers/utils.ts]"
        A["Log Payload Input"] --> B["sanitizeLogMessage"]
        B --> C{{"JSON or Key Match?"}}
        C -->|Yes| D["maskValue (Keep 2 chars, mask middle)"]
        C -->|No| E["Pass Through"]
        D --> F["Sanitized Log Output"]
        E --> F
    end

    Sources: [main/helpers/utils.ts:13-153]()
```

Sources: [main/helpers/utils.ts:13-153]()

---

# Page: AI Batch Translation and Alignment

# AI Batch Translation and Alignment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/service/azureOpenai.ts](main/service/azureOpenai.ts)
- [main/service/ollama.ts](main/service/ollama.ts)
- [main/service/openai.ts](main/service/openai.ts)
- [main/service/thinkingControl.ts](main/service/thinkingControl.ts)
- [main/translate/index.ts](main/translate/index.ts)
- [main/translate/services/ai.ts](main/translate/services/ai.ts)
- [main/translate/services/api.ts](main/translate/services/api.ts)
- [main/translate/services/providerFallback.ts](main/translate/services/providerFallback.ts)
- [main/translate/types/index.ts](main/translate/types/index.ts)
- [main/translate/utils/alignment.ts](main/translate/utils/alignment.ts)
- [main/translate/utils/file.ts](main/translate/utils/file.ts)
- [main/translate/utils/similarity.ts](main/translate/utils/similarity.ts)
- [main/translate/utils/subtitle.ts](main/translate/utils/subtitle.ts)
- [main/translate/utils/untranslated.ts](main/translate/utils/untranslated.ts)
- [openspec/changes/archive/2026-07-28-detect-untranslated-ai-output/design.md](openspec/changes/archive/2026-07-28-detect-untranslated-ai-output/design.md)
- [openspec/changes/archive/2026-07-28-detect-untranslated-ai-output/proposal.md](openspec/changes/archive/2026-07-28-detect-untranslated-ai-output/proposal.md)
- [openspec/changes/archive/2026-07-28-detect-untranslated-ai-output/specs/ai-translation-alignment/spec.md](openspec/changes/archive/2026-07-28-detect-untranslated-ai-output/specs/ai-translation-alignment/spec.md)
- [openspec/changes/archive/2026-07-28-detect-untranslated-ai-output/tasks.md](openspec/changes/archive/2026-07-28-detect-untranslated-ai-output/tasks.md)
- [openspec/specs/ai-translation-alignment/spec.md](openspec/specs/ai-translation-alignment/spec.md)
- [scripts/test-ai-untranslated-flow.cjs](scripts/test-ai-untranslated-flow.cjs)
- [scripts/test-alignment-e2e.ts](scripts/test-alignment-e2e.ts)
- [scripts/test-thinking-control.ts](scripts/test-thinking-control.ts)
- [scripts/test-translation-proxy.cjs](scripts/test-translation-proxy.cjs)

</details>



The SmartSub AI batch translation system orchestrates asynchronous, chunked subtitle translation across various LLM providers (OpenAI, Ollama, Azure, etc.). It implements robust alignment mechanisms—such as echo anchoring, dynamic JSON schemas, automatic untranslated detection, targeted spot repair, and thinking-mode parameter control—to prevent drift, missing translations, and context window overflow.

---

## 1. Batch Translation Pipeline and Concurrency

The entry point for AI batch translation is `handleAIBatchTranslation` located in `main/translate/services/ai.ts`. It receives raw subtitle cues, normalizes the requested batch size against `BATCH_SCHEMA_MAX_PROPERTIES`, partitions the cues into batches, and runs them according to configured concurrency limits using `runTranslationBatchesInOrder`.

```mermaid
graph TD
    A["Raw Subtitles Array" ___ main/translate/services/ai.ts:170-175] --> B["normalizeBatchSize & BATCH_SCHEMA_MAX_PROPERTIES" ___ main/translate/services/ai.ts:184-192]
    B --> C["createTranslationBatches" ___ main/translate/services/ai.ts:199-199]
    C --> D["resolveBatchConcurrency" ___ main/translate/services/ai.ts:206-209]
    D --> E["runTranslationBatchesInOrder" ___ main/translate/services/ai.ts:43-44]
    E --> F["Translator Service Call (OpenAI/Ollama/Azure)" ___ main/translate/services/ai.ts:120-126]
    F --> G["parseAIAnchoredTranslationResponse" ___ main/translate/services/ai.ts:131-131]
    G --> H["validateAnchoredBatch & repairSubtitleEntry" ___ main/translate/services/ai.ts:26-30]

    classDef code fill:#f5f5f5,stroke:#333,stroke-width:1px;
    class A,B,C,D,E,F,G,H code;
```
*Sources: `main/translate/services/ai.ts:1-211`*

---

## 2. Echo Anchoring and Structured Output

To combat line-merging, omission, and index-slippage errors common in batch LLM translation, SmartSub relies on **Echo Anchoring** (`provider.echoAnchoring !== false` in `main/translate/services/ai.ts`) combined with dynamically generated JSON schemas (`makeBatchSchema` in `main/translate/constants/schema.ts`). 

Instead of returning a simple array or unkeyed strings, the prompt instructs the model to echo back the source text or identifier keys in a strict JSON schema mapped per batch.

```typescript
// Subtitle definition used in batch processing
export interface Subtitle {
  id: string;
  startEndTime: string;
  content: string[];
}
```
*Sources: `main/translate/types/index.ts:5-9`*, `main/translate/services/ai.ts:182-183`

When communicating with providers like OpenAI (`main/service/openai.ts`), Ollama (`main/service/ollama.ts`), or Azure OpenAI (`main/service/azureOpenai.ts`), the system enforces structured output modes (`json_schema` or `json_object`). If a provider rejects the schema format, a shared fallback runner (`runWithStructuredOutputFallback`) safely downgrades the request mode without crashing the pipeline.

```mermaid
graph TD
    A["Translation Request" ___ main/service/openai.ts:221-225] --> B{"Structured Output Mode" ___ main/service/openai.ts:153-163}
    B -- "json_schema" --> C["zodResponseFormat or Dynamic Schema" ___ main/service/openai.ts:218-220]
    B -- "json_object" --> D["JSON Mode Request" ___ main/service/ollama.ts:41-41]
    C --> E["API Call Execution" ___ main/service/openai.ts:222-226]
    D --> E
    E --> F{"Is Format Unsupported Error?" ___ main/service/ollama.ts:54-64}
    F -- "Yes" --> G["runWithStructuredOutputFallback Downgrade" ___ main/service/ollama.ts:132-155]
    F -- "No" --> H["Return Parsed JSON Content" ___ main/service/ollama.ts:162-170]

    classDef code fill:#f5f5f5,stroke:#333,stroke-width:1px;
    class A,B,C,D,E,F,G,H code;
```
*Sources: `main/service/openai.ts:153-222`, `main/service/ollama.ts:33-64`, `main/service/azureOpenai.ts:36-58`*

---

## 3. Untranslated Output Detection and Spot Repair

During batch processing, models may occasionally copy source text directly into the target field without translating it (an issue frequently observed in models processing specific language pairs, as tracked in issue #283). SmartSub automatically flags and rectifies these instances using utility functions defined in `main/translate/utils/untranslated.ts` and `main/translate/utils/alignment.ts`.

### Untranslated Detection Logic
`isLikelyUntranslated` checks whether the target string matches the source string across language scripts, accounting for case, punctuation, and character length exemptions (e.g., proper nouns, numbers, URLs).

### Spot Repair
When an entry is flagged as untranslated or missing, `repairSubtitleEntry` (`main/translate/services/ai.ts`) constructs an individual repair prompt and attempts single-item translations up to `REPAIR_MAX_ATTEMPTS`:

```typescript
async function repairSubtitleEntry(
  params: RepairEntryParams,
): Promise<string | undefined> {
  // Iterates up to REPAIR_MAX_ATTEMPTS, verifying output with isLikelyUntranslated
}
```
*Sources: `main/translate/services/ai.ts:100-112`, `main/translate/services/ai.ts:135-154`*

---

## 4. Thinking-Mode Control and Parameter Safety

Reasoning models (such as DeepSeek-Reasoning, Qwen3 mixed series, and OpenAI o1/o3/o5) consume extra tokens and introduce latency by outputting internal "thinking" blocks. Subtitle translation requires high throughput and minimal latency; thus, SmartSub implements centralized thinking-mode control via `main/service/thinkingControl.ts`.

```mermaid
graph TD
    A["Provider Configuration Input" ___ main/service/thinkingControl.ts:24-31] --> B{"enableThinking === true?" ___ main/service/thinkingControl.ts:99-99}
    B -- "Yes" --> C["Return undefined (Keep Thinking)" ___ main/service/thinkingControl.ts:99-99]
    B -- "No" --> D{"Is Thinking-Only Model?" ___ main/service/thinkingControl.ts:100-100}
    D -- "Yes" --> E["Return undefined (Skip Params)" ___ main/service/thinkingControl.ts:100-100}
    D -- "No" --> F{"Has Cached Parameter Rejection?" ___ main/service/thinkingControl.ts:101-101}
    F -- "Yes" --> G["Return undefined (Skip L1)" ___ main/service/thinkingControl.ts:101-101}
    F -- "No" --> H["resolveThinkingParams (L1 Mapping)" ___ main/service/thinkingControl.ts:107-147]
    H --> I["Inject Provider-Specific Stop Params (e.g., enable_thinking: false)" ___ main/service/thinkingControl.ts:108-146]

    classDef code fill:#f5f5f5,stroke:#333,stroke-width:1px;
    class A,B,C,D,E,F,G,H,I code;
```
*Sources: `main/service/thinkingControl.ts:24-148`*

### Key Mechanisms in `thinkingControl.ts`:
1. **L1 Parameter Injection (`resolveThinkingParams`)**: Identifies provider type or API URL and injects parameters like `enable_thinking: false` (Dashscope/SiliconFlow), `thinking: { type: 'disabled' }` (Volcengine), `think: false` (Ollama), or `reasoning_effort: 'none'` (Gemini/OpenAI).
2. **Session-Level Rejection Cache (`markThinkingParamRejected`)**: If an endpoint rejects an unsupported thinking parameter with a `400` or `422` error (`isThinkingParamRejectedError`), the failure is cached for the session. Subsequent requests skip the parameter automatically to prevent batch execution stalls.
3. **L2 Soft Switch (`appendNoThinkSoftSwitch`)**: For models like Qwen3 where parameter flags might fail or be unsupported, a prompt-level suffix (`/no_think`) is appended as a fallback.
4. **Response Metadata Tracking (`TranslationResponseMeta`)**: Captures reasoning token usage and `<think>` tag presence in responses for diagnostic testing panels (`scripts/test-thinking-control.ts`).

*Sources: `main/service/thinkingControl.ts:38-71`, `main/service/thinkingControl.ts:153-212`, `main/translate/types/index.ts:55-63`*

---

## 5. Provider Fallback and Request Scheduling

To guarantee high availability during long batch operations, SmartSub wraps translation calls with `ProviderFallbackRunner` (`main/translate/services/providerFallback.ts`). If a primary provider encounters a rate limit, network timeout, or configuration error, the runner shifts execution to backup providers matching the same service type while sanitizing sensitive credentials from logs.

```typescript
export class ProviderFallbackRunner {
  // Manages fallback candidate arrays, active index tracking, 
  // and slot acquisition via providerRequestScheduler.
}
```
*Sources: `main/translate/services/providerFallback.ts:72-110`, `main/translate/services/providerFallback.ts:111-172`*

---

# Page: Glossaries and Custom Prompts

# Glossaries and Custom Prompts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [docs/docs/advanced/custom-prompts.md](docs/docs/advanced/custom-prompts.md)
- [docs/subtitle-quality-review-plan.md](docs/subtitle-quality-review-plan.md)
- [main/glossary/core.ts](main/glossary/core.ts)
- [main/helpers/glossaryManager.ts](main/helpers/glossaryManager.ts)
- [main/helpers/ipcGlossaryHandlers.ts](main/helpers/ipcGlossaryHandlers.ts)
- [main/helpers/ipcProofreadHandlers.ts](main/helpers/ipcProofreadHandlers.ts)
- [main/helpers/parameterProcessor.ts](main/helpers/parameterProcessor.ts)
- [main/helpers/qualityReviewStore.ts](main/helpers/qualityReviewStore.ts)
- [renderer/components/CustomParameterEditor.tsx](renderer/components/CustomParameterEditor.tsx)
- [renderer/components/DynamicParameterInput.tsx](renderer/components/DynamicParameterInput.tsx)
- [renderer/components/ParameterKvTable.tsx](renderer/components/ParameterKvTable.tsx)
- [renderer/components/ProviderForm.tsx](renderer/components/ProviderForm.tsx)
- [renderer/components/glossary/GlossaryManager.tsx](renderer/components/glossary/GlossaryManager.tsx)
- [renderer/components/proofread/ContextGlossary.tsx](renderer/components/proofread/ContextGlossary.tsx)
- [renderer/hooks/useGlossaries.ts](renderer/hooks/useGlossaries.ts)
- [renderer/lib/parameterValueUtils.ts](renderer/lib/parameterValueUtils.ts)
- [renderer/public/locales/en/glossary.json](renderer/public/locales/en/glossary.json)
- [renderer/public/locales/en/parameters.json](renderer/public/locales/en/parameters.json)
- [renderer/public/locales/zh/glossary.json](renderer/public/locales/zh/glossary.json)
- [renderer/public/locales/zh/parameters.json](renderer/public/locales/zh/parameters.json)
- [scripts/test-custom-parameters.cjs](scripts/test-custom-parameters.cjs)
- [scripts/test-glossary.ts](scripts/test-glossary.ts)
- [types/glossary.ts](types/glossary.ts)

</details>



## Purpose and Scope
This page details SmartSub's translation support systems: the translation glossary storage, priority-based matching and conflict resolution pipeline, template-based AI system/user prompts with variable injection, and the dynamic parameter editor (`CustomParameterEditor`) and backend processor (`ParameterProcessor`) for configuring provider-specific headers and request body settings.

---

## 1. Glossary Storage, Normalization, and Scoping
Glossaries in SmartSub are persisted inside the Electron store via `storeManager.ts` and managed through `glossaryManager.ts`. Each glossary contains metadata (name, description, enablement state, project scoping, and relative order) and an array of translation entries (`source`, `target`, and optional `note`).

When glossaries are read from storage, `normalizeGlossaries` performs robust sanitization: invalid records are dropped, missing properties fall back to safe defaults, strings are cleaned and length-limited according to `GLOSSARY_LIMITS`, and the remaining items are sorted stably by their `order` property [main/glossary/core.ts:38-113]().

```mermaid
graph TD
    RawStore[""electron-store""] -->|Raw JSON Data| Normalize[""normalizeGlossaries()""]
    Normalize -->|Validate Types & Truncate Strings| CleanEntries[""Sanitized Glossary Array""]
    CleanEntries -->|Sort by order & index| SortedGlossaries[""Stable Priority Stream""]

    classDef default stroke:#333,fill:none;
```
Sources: `main/glossary/core.ts:38-113` [main/glossary/core.ts:38-113]()

Project-scoped glossaries (`projectId`) restrict entries to specific task items, while global glossaries apply universally. Project-scoped glossaries take precedence over global ones during resolution [main/glossary/core.ts:142-160]().

---

## 2. Glossary Matching, Conflict Resolution, and Prompt Injection
Before sending a translation batch to an AI provider, SmartSub resolves all enabled glossaries into a single ordered stream of unique translation rules using `resolveEnabledGlossaryEntries` [main/glossary/core.ts:142-181]().

### Conflict Resolution Pipeline
1. **Filtering**: Glossaries where `enabled` is false or whose `projectId` does not match the current work item context are filtered out [main/glossary/core.ts:150-155]().
2. **Sorting**: Project-scoped glossaries are prioritized over global ones, followed by their configured `order` index [main/glossary/core.ts:156-160]().
3. **Deduplication**: Source terms are normalized using NFKC normalization and lowercased (`glossarySourceKey`) [main/glossary/core.ts:134-136](). If duplicate source terms appear across different glossaries, the first occurrence wins, and subsequent occurrences are captured as a `GlossaryConflict` entry [main/glossary/core.ts:146-178]().
4. **Fingerprinting**: `glossaryConflictFingerprint` generates a stable hash representing active conflicts to suppress duplicate log warnings [main/glossary/core.ts:184-205]().

```mermaid
graph TD
    InputGlossaries[""listGlossaries()""] -->|Filter Enabled & Project Scope| Scoped[""Scoped Glossaries""]
    Scoped -->|Sort Priority: Project > Global > Order| Sorted[""Ordered Glossary Stream""]
    Sorted -->|Extract Entries & Normalize Source Key| CheckDup{{"Duplicate Source Key?"}}
    CheckDup -->|First Encounter| Keep[""Retained in Entries Array""]
    CheckDup -->|Subsequent Encounter| Conflict[""Recorded in Conflicts Array""]
    Keep --> Resolution[""GlossaryResolution (entries, conflicts)""]

    classDef default stroke:#333,fill:none;
```
Sources: `main/glossary/core.ts:134-205` [main/glossary/core.ts:134-205]()

---

## 3. AI Prompt Templates and Variable Substitution
SmartSub provides customizable system and user prompt templates for AI translation providers. Templates support dynamic variable substitution at runtime [docs/docs/advanced/custom-prompts.md:10-25]().

### Supported Template Variables
| Variable | Description | Example |
| :--- | :--- | :--- |
| `${sourceLanguage}` | Human-readable source language name | `English`, `Japanese` |
| `${targetLanguage}` | Human-readable target language name | `Simplified Chinese`, `French` |
| `${content}` | The batch of subtitle cues to translate | `(Batch JSON payload)` |
| `${glossary}` | Matched glossary entries injected into the system prompt | `SmartSub → 妙幕` |

Prompt templates are rendered using `renderTemplate` [main/glossary/core.ts:10](). Glossary terms and echo-anchoring alignment prompts are automatically injected into the prompt block by background orchestration services without requiring manual user configuration [docs/docs/advanced/custom-prompts.md:27-29]().

Sources: `docs/docs/advanced/custom-prompts.md:10-29` [docs/docs/advanced/custom-prompts.md:10-29](), `main/glossary/core.ts:10-10` [main/glossary/core.ts:10-10]()

---

## 4. Custom Parameter Editor and Backend Processor
SmartSub permits precise control over model behavior through the `CustomParameterEditor` renderer component and the `ParameterProcessor` backend engine [renderer/components/CustomParameterEditor.tsx:76-132](), [main/helpers/parameterProcessor.ts:118-156]().

### Custom Parameter Management Flow
The `CustomParameterEditor` manages HTTP request headers and request body parameters via inline key-value tables (`ParameterKvTable`) [renderer/components/CustomParameterEditor.tsx:76-116](). It includes automatic navigation guards to track unsaved changes, JSON import/export utilities, and real-time validation across types (String, Integer, Float, Boolean, Array, Object) [renderer/components/CustomParameterEditor.tsx:117-132]().

```mermaid
graph TD
    UserUI[""CustomParameterEditor Component""] -->|Edit K/V Table & JSON| Draft[""Parameter Table Draft""]
    Draft -->|Navigation Guard Check| Unsaved{{"Unsaved Changes?"}}
    Unsaved -->|Yes| Prompt[""Prompt User / Auto-Save""]
    Unsaved -->|No| Flush[""flushEditor()""]
    Flush -->|IPC / Store Write| Backend[""ParameterProcessor""]

    classDef default stroke:#333,fill:none;
```
Sources: `renderer/components/CustomParameterEditor.tsx:76-132` [renderer/components/CustomParameterEditor.tsx:76-132]()

### Backend Parameter Processing & Provider Formatting
The `ParameterProcessor` static class processes custom parameter configurations, validates them against schema definitions, substitutes template variables, and handles provider-specific parameter transformations (such as mapping thinking-mode configurations for Volcengine versus Aliyun) [main/helpers/parameterProcessor.ts:118-224]().

```mermaid
graph TD
    InputProvider[""ExtendedProvider""] -->|customParameters| Processor[""ParameterProcessor.processCustomParameters()""]
    Processor -->|Process Headers| Headers[""Processed Headers (with Template Substitution)""]
    Processor -->|Process Body Parameters| BodyCheck{{"Parameter Key == 'thinking'?"}}
    BodyCheck -->|Volcengine Provider| VolcFormat[""Transform to object: { type: value }""]
    BodyCheck -->|Aliyun Provider| AliyunFormat[""Transform to boolean: enable_thinking""]
    BodyCheck -->|Standard Provider| Standard[""Pass-through Body Parameters""]
    VolcFormat --> FinalBody[""Processed Request Body""]
    AliyunFormat --> FinalBody
    Standard --> FinalBody

    classDef default stroke:#333,fill:none;
```
Sources: `main/helpers/parameterProcessor.ts:118-224` [main/helpers/parameterProcessor.ts:118-224]()

---

# Page: File Processing Pipeline

# File Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/helpers/audioProcessor.ts](main/helpers/audioProcessor.ts)
- [main/helpers/builtinAudioChunking.ts](main/helpers/builtinAudioChunking.ts)
- [main/helpers/fileProcessor.ts](main/helpers/fileProcessor.ts)
- [main/helpers/fileUtils.ts](main/helpers/fileUtils.ts)
- [main/helpers/ipcHandlers.ts](main/helpers/ipcHandlers.ts)
- [main/helpers/subtitleTiming.ts](main/helpers/subtitleTiming.ts)
- [main/helpers/wavWindowEnergy.ts](main/helpers/wavWindowEnergy.ts)
- [renderer/components/tasks/TaskGridList.tsx](renderer/components/tasks/TaskGridList.tsx)
- [renderer/components/tasks/TaskRowList.tsx](renderer/components/tasks/TaskRowList.tsx)
- [renderer/components/tasks/stageUtils.ts](renderer/components/tasks/stageUtils.ts)
- [renderer/hooks/useIpcCommunication.tsx](renderer/hooks/useIpcCommunication.tsx)
- [renderer/pages/[locale]/tasks/[type].tsx](renderer/pages/[locale]/tasks/[type].tsx)
- [renderer/public/locales/en/tasks.json](renderer/public/locales/en/tasks.json)
- [renderer/public/locales/zh/tasks.json](renderer/public/locales/zh/tasks.json)
- [types/types.ts](types/types.ts)

</details>



## Purpose and Scope

The **File Processing Pipeline** orchestrates the end-to-end transformation of input media and subtitle files into polished deliverables across SmartSub (`妙幕`). Implemented primarily in `main/helpers/fileProcessor.ts`, it sequences stages such as audio extraction, transcription routing, subtitle refinement, manuscript matching, translation, speaker diarization, exporting, dubbing, and video composition [main/helpers/fileProcessor.ts:1-67]().

As a parent page, this document provides a high-level overview of the pipeline architecture, task stages, progress reporting, and error handling. For deep technical implementation details, consult the child pages:
- **Media Handling**: FFmpeg wrappers, audio extraction/chunking, format parsing/detection, embedded subtitle probing, and encoding detection. For details, see [Media Handling: FFmpeg, Audio Extraction and Formats](#5.1).
- **Subtitle Export and Deliverables**: Subtitle output configuration, deliverable path identity, export stages, and work item migration. For details, see [Subtitle Export and Deliverables](#5.2).
- **Dubbing and Video Composition Stages**: TTS synthesis, alignment/speed curves, ASS style burn-in, and compose configuration derivation. For details, see [Dubbing and Video Composition Stages](#5.3).

Sources:
- [main/helpers/fileProcessor.ts:1-67]()

---

## Pipeline Architecture and Stage Sequencing

The pipeline executes tasks via worker routines that inspect user configuration (`formData`) and file properties (`IFiles`) to determine active stages. The sequence is defined in stage utility modules (`renderer/components/tasks/stageUtils.ts`) and executed in the main process.

```mermaid
flowchart TD
    subgraph NaturalLanguage["Natural Language Concept"]
        A[""Audio Extraction & Transcription""]
        B[""Subtitle Translation & Refinement""]
        C[""Deliverable Export & Dubbing""]
    end

    subgraph CodeSpace["Code Entity Space"]
        D[""extractAudioFromVideo() / routeTranscription()""]
        E[""translateSubtitle() / runSubtitleRefineStage()""]
        F[""runSubtitleExportStage() / runDubStage() / runComposeStage()""]
    end

    A --> D
    B --> E
    C --> F
```
*Diagram 1: Natural Language to Code Entity Space mapping for pipeline stages.*

Sources:
- [renderer/components/tasks/stageUtils.ts:27-101]()
- [main/helpers/fileProcessor.ts:88-225]()

### Pipeline Execution Flow

When a user triggers a run from the renderer interface (`renderer/pages/[locale]/tasks/[type].tsx`), files flow through the pipeline stages sequentially. Each file status (`IFiles`) is tracked and reported back over IPC channels (`renderer/hooks/useIpcCommunication.tsx`).

```mermaid
flowchart TD
    Start[""processFileImpl()""] --> Ext[""extractAudioFromVideo [main/helpers/audioProcessor.ts:159]()""]
    Ext --> Trans[""routeTranscription [main/helpers/fileProcessor.ts:95]()""]
    Trans --> Refine{"AI Refine / Manuscript Match?"}
    Refine -->|Yes| RefineStage[""runSubtitleRefineStage() [main/helpers/fileProcessor.ts:39]()""]
    Refine -->|No| TransLate{"Translate Needed?"}
    RefineStage --> TransLate
    TransLate -->|Yes| TransStage[""translateSubtitle() [main/helpers/fileProcessor.ts:142]()""]
    TransLate -->|No| Diar{"Speaker Diarization?"}
    TransStage --> Diar
    Diar -->|Yes| DiarStage[""runSpeakerDiarizationStage() [main/helpers/fileProcessor.ts:61]()""]
    Diar -->|No| Export[""runSubtitleExportStage() [main/helpers/fileProcessor.ts:33]()""]
    DiarStage --> Export
    Export --> Dub{"Dubbing Enabled?"}
    Dub -->|Yes| DubStage[""runDubStage() [main/helpers/fileProcessor.ts:46]()""]
    Dub -->|No| Compose{"Compose Video?"}
    DubStage --> Compose
    Compose -->|Yes| ComposeStage[""runComposeStage() [main/helpers/fileProcessor.ts:47]()""]
    Compose -->|No| Finish[""Task Complete""]
    ComposeStage --> Finish
```
*Diagram 2: End-to-end stage execution sequence mapped to codebase entities.*

Sources:
- [main/helpers/fileProcessor.ts:33-67]()
- [main/helpers/audioProcessor.ts:159-178]()

---

## 5.1 Media Handling: FFmpeg, Audio Extraction and Formats

Input media processing relies heavily on external binaries (FFmpeg) wrapped via `fluent-ffmpeg` and custom native probing routines. The system identifies media and subtitle extensions (`MEDIA_EXTENSIONS`, `SUBTITLE_EXTENSIONS`), probes embedded subtitle streams (`probeEmbeddedSubtitles`), and extracts 16kHz mono PCM WAV audio (`extractAudio`) for Whisper and downstream engines.

For comprehensive details on FFmpeg wrappers, audio extraction chunking, subtitle format detection, and embedded stream probing, see [Media Handling: FFmpeg, Audio Extraction and Formats](#5.1).

Sources:
- [main/helpers/ipcHandlers.ts:43-102]()
- [main/helpers/audioProcessor.ts:54-209]()

---

## 5.2 Subtitle Export and Deliverables

Once transcription, refinement, and translation conclude, the pipeline enters the export phase. It manages output naming templates (`resolveSubtitleOutputFormats`), ensures sidecar persistence (`readProofreadDataFile`), and anchors checkpoints (`subtitleExportCheckpoint`) so that export retries never re-trigger expensive ASR or translation steps.

For full documentation on output configuration, deliverable path identity, export stages, and work item migration, see [Subtitle Export and Deliverables](#5.2).

Sources:
- [types/types.ts:89-130]()
- [main/helpers/fileProcessor.ts:33]()

---

## 5.3 Dubbing and Video Composition Stages

For advanced pipelines resulting in audio-visual deliverables, optional post-processing stages execute after translation. The **Dub stage** coordinates Text-to-Speech (TTS) synthesis, alignment, and speed curve adjustments. The **Compose stage** coordinates ASS subtitle style generation, subtitle burn-in or soft-muxing, and hardware-accelerated video encoding.

For detailed coverage of TTS providers, alignment curves, ASS styles, and compose configurations, see [Dubbing and Video Composition Stages](#5.3).

Sources:
- [main/helpers/fileProcessor.ts:46-47]()
- [renderer/public/locales/zh/tasks.json:86-107]()

---

## Task Integration, Progress Reporting and Error Handling

The pipeline reports progress and errors through IPC event emitters (`taskStatusChange`, `taskProgressChange`, `taskErrorChange`), which are synchronized with the UI using `useIpcCommunication` [renderer/hooks/useIpcCommunication.tsx:73-155]().

```typescript
function onError(event, file, key, error) {
  const errorMsg = error?.message || error?.toString() || '未知错误';
  logMessage(`${key} error: ${errorMsg}`, 'error');
  event.sender.send('taskStatusChange', file, key, 'error');
  event.sender.send('taskErrorChange', file, key, errorMsg);

  createMessageSender(event.sender).send('message', {
    type: 'error',
    message: errorMsg,
  });
}
```
*Code snippet: Task error handling and reporting structure [main/helpers/fileProcessor.ts:72-83]().*

Sources:
- [main/helpers/fileProcessor.ts:72-83]()
- [renderer/hooks/useIpcCommunication.tsx:73-155]()
- [types/types.ts:89-190]()

---

# Page: Media Handling: FFmpeg, Audio Extraction and Formats

# Media Handling: FFmpeg, Audio Extraction and Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/helpers/audioProcessor.ts](main/helpers/audioProcessor.ts)
- [main/helpers/builtinAudioChunking.ts](main/helpers/builtinAudioChunking.ts)
- [main/helpers/ffmpeg.ts](main/helpers/ffmpeg.ts)
- [main/helpers/fileUtils.ts](main/helpers/fileUtils.ts)
- [main/helpers/languageDetector.ts](main/helpers/languageDetector.ts)
- [main/helpers/messageHandler.ts](main/helpers/messageHandler.ts)
- [main/helpers/subtitleDetector.ts](main/helpers/subtitleDetector.ts)
- [main/helpers/subtitleFormats.ts](main/helpers/subtitleFormats.ts)
- [main/helpers/subtitleTiming.ts](main/helpers/subtitleTiming.ts)
- [main/helpers/wavWindowEnergy.ts](main/helpers/wavWindowEnergy.ts)
- [renderer/hooks/useIpcCommunication.tsx](renderer/hooks/useIpcCommunication.tsx)

</details>



## Purpose and Scope
This page documents the media handling infrastructure of the SmartSub (妙幕) desktop application, focusing on FFmpeg wrapper integration (`fluent-ffmpeg` and `ffmpeg-static`), mono 16kHz PCM audio extraction and streaming chunking routines, subtitle format parsing and detection (`subtitleFormats.ts`), embedded subtitle stream probing (`embeddedSubtitleParser.ts`), and error translation utilities.

---

## 1. FFmpeg Wrappers and Audio Extraction Architecture

SmartSub leverages `ffmpeg-static` bundled binaries and `fluent-ffmpeg` to process media containers. In packaged builds, binaries are unpacked from `app.asar` to `app.asar.unpacked` to allow direct execution by child processes `[main/helpers/audioProcessor.ts:26-28]().`

### Core Extraction Workflow
The audio extraction helper converts arbitrary video or audio containers into standardized 16kHz, mono, 16-bit little-endian PCM WAV streams (`pcm_s16le`) required by downstream speech recognition engines.

```mermaid
graph TD
  A["Video Input filePath"] --> B["ffmpeg() fluent-ffmpeg Wrapper"]
  B --> C["Audio Frequency: 16000Hz"]
  B --> D["Audio Channels: 1 (Mono)"]
  B --> E["Audio Codec: pcm_s16le"]
  C & D & E --> F["Output WAV File: tempAudioFile"]
  
  sub5.1_a["main/helpers/audioProcessor.ts"]:::code
  sub5.1_b["main/helpers/ffmpeg.ts"]:::code
  
  classDef code fill:#f5f5f5,stroke:#333,stroke-width:1px;
```
*Diagram 1: FFmpeg Audio Extraction Pipeline Mapping (`extractAudio`)*

### Implementation Details & Cancellation Control
- **Progress Calculation**: Because `fluent-ffmpeg`'s native `progress.percent` can return `undefined` across certain platform-specific builds, progress is computed dynamically by reading `codecData` to obtain total duration in seconds, then calculating ratios via `timemarkToSeconds(progress.timemark)` `[main/helpers/audioProcessor.ts:82-116]()`.
- **Cancellation Routing**: Active `fluent-ffmpeg` commands are mapped by file UUID in `runningCommands`. When a task is cancelled, `killFfmpegForFiles()` dispatches a `SIGKILL` signal, purges partial output files, and rejects the promise with a `TaskCancelledError` `[main/helpers/audioProcessor.ts:31-49, 125-136]()`.

Sources:
- `main/helpers/audioProcessor.ts`
- `main/helpers/ffmpeg.ts`
- `main/helpers/fileUtils.ts`

---

## 2. Audio Chunking and Memory Safeguards

For extraordinarily large media files (such as 4+ hour live streams or lectures), passing entire raw buffers into whisper memory structures causes memory exhaustion or allocation faults. SmartSub applies a two-tier splitting strategy.

```mermaid
graph TD
  A["Media Duration Check"] --> B{"> BUILTIN_CHUNK_ACTIVATE_SECONDS (14400s)?"}
  B -- "No" --> C["Process Entire Audio Stream Directly"]
  B -- "Yes" --> D["planEvenChunkTargets() -> 1-Hour Windows"]
  D --> E["windowFrameDb() Window RMS Energy Analysis"]
  E --> F["pickSilenceCut() -> ±45s Silence Run Selection"]
  F --> G["boundariesFromCuts() -> Validated Chunk Segments"]
  G --> H["Sequential Addon Transcription & Offset Re-padding"]

  sub5.2_a["main/helpers/builtinAudioChunking.ts"]:::code
  sub5.2_b["main/helpers/wavWindowEnergy.ts"]:::code

  classDef code fill:#f5f5f5,stroke:#333,stroke-width:1px;
```
*Diagram 2: Audio Chunking and Silence-Aligned Splitting Mechanism*

### Key Chunking Parameters (`builtinAudioChunking.ts`)
- `BUILTIN_CHUNK_TARGET_SECONDS`: `3600` (1-hour target chunks to balance memory safety and model reload overhead).
- `BUILTIN_CHUNK_ACTIVATE_SECONDS`: `14400` (4-hour activation threshold; files below this skip slicing entirely) `[main/helpers/builtinAudioChunking.ts:22-29]()`.
- `CUT_SEARCH_WINDOW_SECONDS`: `45` (search radius around target cuts to find acoustic silences) `[main/helpers/builtinAudioChunking.ts:31]()`.
- **Windowed Energy Profiling**: Instead of parsing gigabytes of WAV headers into memory all at once, `windowFrameDb` reads exact file segments using `fs.openSync` and `fs.readSync` to calculate local 20ms frame RMS decibel levels `[main/helpers/wavWindowEnergy.ts:27-92]()`.

Sources:
- `main/helpers/builtinAudioChunking.ts`
- `main/helpers/wavWindowEnergy.ts`
- `main/helpers/subtitleTiming.ts`

---

## 3. Subtitle Formats, Parsing and Detection

SmartSub standardizes internal cue representations using zero-dependency, pure functional utilities located in `subtitleFormats.ts`.

### Supported Formats & Internal Representation
- **Formats**: `srt` (SubRip), `vtt` (WebVTT), `ass`/`ssa` (Advanced SubStation Alpha), `lrc` (Lyrics), and `txt` (plain text export without timestamps) `[main/helpers/subtitleFormats.ts:5-10, 36-42]()`.
- **Time Precision**: Internal processing represents timestamps uniformly in **milliseconds** (`startMs`, `endMs`) to avoid rounding errors common in string manipulation `[main/helpers/subtitleFormats.ts:11-12]()`.
- **Compatibility Bridge**: Parsed outputs map to the application's standard `SubtitleEntry` model:
  ```ts
  export interface SubtitleEntry {
    id: string;
    startEndTime: string; // SRT style range string
    content: string[];    // Multi-line text array
  }
  ```
  `[main/helpers/subtitleFormats.ts:30-34]()`

### Format Detection Logic
Format detection evaluates file extension mapping (`detectSubtitleFormatByExtension`) and inspects file headers or timing strings (`detectSubtitleContentFormat`) to recover misnamed files (e.g., a `.vtt` file saved with a `.txt` extension) `[main/helpers/subtitleFormats.ts:75-124]()`.

Similarly, `subtitleDetector.ts` and `languageDetector.ts` scan parent directories for paired subtitle files, classifying source versus translated tracks via filename patterns (`.en.srt`, `_zh.srt`, etc.) or user task language configurations `[main/helpers/subtitleDetector.ts:43-67, 141-184]()`.

Sources:
- `main/helpers/subtitleFormats.ts`
- `main/helpers/subtitleDetector.ts`
- `main/helpers/languageDetector.ts`

---

## 4. Embedded Subtitle Probing

To extract soft subtitles embedded inside media containers (MKV, MP4 streams), SmartSub executes a non-blocking FFmpeg inspection routine via `spawn`.

```mermaid
sequenceDiagram
  participant UI as "Renderer / Task Runner"
  participant AP as "audioProcessor.ts"
  participant SP as "embeddedSubtitleParser.ts"
  participant FF as "FFmpeg Binary"

  UI->>AP: probeEmbeddedSubtitles(videoPath)
  AP->>SP: spawn(ffmpegPath, ['-hide_banner', '-i', videoPath])
  activate FF
  FF-->>SP: stderr stream (Stream #0:2[en]: Subtitle: srt ...)
  deactivate FF
  SP->>SP: parseSubtitleStreams(stderr)
  SP-->>AP: EmbeddedSubtitleStream[]
  AP-->>UI: Resolved subtitle tracks
```
*Diagram 3: Embedded Subtitle Probing Flow*

- **Process Isolation**: The probing function spawns FFmpeg with `-i` without an output destination. FFmpeg exits with a non-zero exit code due to the missing output, which is treated as normal behavior.
- **Timeouts**: A strict timeout (default 15,000ms) forcefully terminates the child process using `SIGKILL` if the container metadata read hangs `[main/helpers/audioProcessor.ts:184-210]()`.

Sources:
- `main/helpers/audioProcessor.ts`
- `main/helpers/embeddedSubtitleParser.ts` (referenced)
- `main/helpers/ffmpegErrorUtils.ts` (referenced)

---

# Page: Subtitle Export and Deliverables

# Subtitle Export and Deliverables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/features/subtitle-generation.md](docs/docs/features/subtitle-generation.md)
- [main/helpers/ipcSubtitleMergeHandlers.ts](main/helpers/ipcSubtitleMergeHandlers.ts)
- [main/helpers/subtitleDeliverables.ts](main/helpers/subtitleDeliverables.ts)
- [main/helpers/subtitleExportStage.ts](main/helpers/subtitleExportStage.ts)
- [main/helpers/subtitleMerger.ts](main/helpers/subtitleMerger.ts)
- [main/helpers/subtitlePathIdentity.ts](main/helpers/subtitlePathIdentity.ts)
- [main/helpers/workItemMigration.ts](main/helpers/workItemMigration.ts)
- [renderer/components/subtitleMerge/MergeButton.tsx](renderer/components/subtitleMerge/MergeButton.tsx)
- [renderer/components/subtitleMerge/SubtitleMergePanel.tsx](renderer/components/subtitleMerge/SubtitleMergePanel.tsx)
- [renderer/components/subtitleMerge/hooks/useSubtitleMerge.ts](renderer/components/subtitleMerge/hooks/useSubtitleMerge.ts)
- [renderer/components/tasks/InlineConfigBar.tsx](renderer/components/tasks/InlineConfigBar.tsx)
- [renderer/components/tasks/SnapshotConfigBar.tsx](renderer/components/tasks/SnapshotConfigBar.tsx)
- [renderer/public/locales/en/subtitleMerge.json](renderer/public/locales/en/subtitleMerge.json)
- [renderer/public/locales/zh/subtitleMerge.json](renderer/public/locales/zh/subtitleMerge.json)
- [scripts/test-subtitle-output-ui.cjs](scripts/test-subtitle-output-ui.cjs)
- [scripts/test-subtitle-output.cjs](scripts/test-subtitle-output.cjs)
- [types/subtitleMerge.ts](types/subtitleMerge.ts)
- [types/subtitleOutput.ts](types/subtitleOutput.ts)

</details>



## Purpose and Scope
This page details the implementation of subtitle export configurations, multi-format deliverable generation, path identity safety verification, pipeline execution stages, work item migration across legacy storage formats, and subtitle composition integration within SmartSub.

---

## 1. Subtitle Output Configuration and Formats

SmartSub supports simultaneous output generation across multiple subtitle formats. The supported formats are defined in `types/subtitleOutput.ts` as `SUBTITLE_OUTPUT_FORMATS`: `srt`, `vtt`, `ass`, `lrc`, and `txt` [types/subtitleOutput.ts:1-7](). 

Users can configure desired output formats via task UI controls (`InlineConfigBar.tsx` and `SnapshotConfigBar.tsx`). The configuration parser function `resolveSubtitleOutputFormats` normalizes user choices, defaulting back to `srt` if no valid formats are requested [types/subtitleOutput.ts:17-29]().

```mermaid
title "Subtitle Output Configuration Architecture"
graph TD
  UserInterface["InlineConfigBar.tsx / SnapshotConfigBar.tsx"] -->|Passes Configuration| ConfigParser["resolveSubtitleOutputFormats() types/subtitleOutput.ts:17"]
  ConfigParser -->|Validates Against| Formats["SUBTITLE_OUTPUT_FORMATS types/subtitleOutput.ts:1"]
  Formats -->|Emits Array| OutputCollection["subtitleOutputFilesToSave() types/subtitleOutput.ts:51"]
  OutputCollection -->|Tracks Deliverables| FileMetadata["SubtitleOutputFiles types/subtitleOutput.ts:36"]

  sub-natural["Natural Language Space: Task Configuration UI"]
  sub-code["Code Entity Space: types/subtitleOutput.ts"]
  sub-natural --- sub-code
```
*Sources: `types/subtitleOutput.ts`, `renderer/components/tasks/InlineConfigBar.tsx`, `renderer/components/tasks/SnapshotConfigBar.tsx`*

---

## 2. Deliverable Path Identity and Safety Checks

To prevent file overwrite collisions between source files, intermediate checkpoints, and exported deliverables, SmartSub uses path identity functions (`createSubtitlePathIdentity`) in `main/helpers/subtitlePathIdentity.ts`.

Path identity tracking evaluates directory `inode`, filesystem device IDs (`dev`), and OS case sensitivity to map unique keys for every export target [main/helpers/subtitlePathIdentity.ts:10-69](). Deliverable writing (`writeSubtitleDeliverables`) validates input protection sets and ensures atomic text file replacements using helper modules [main/helpers/subtitleDeliverables.ts:37-151]().

```mermaid
title "Deliverable Path Identity Verification Workflow"
graph TD
  Start[("writeSubtitleDeliverables() main/helpers/subtitleDeliverables.ts:37")] --> Identify["createSubtitlePathIdentity() main/helpers/subtitlePathIdentity.ts:39"]
  Identify --> StatCheck["operations.stat() & isCaseSensitive() main/helpers/subtitlePathIdentity.ts:10"]
  StatCheck --> KeyGen["Generate Inode/Name Key Pairs"]
  KeyGen --> OverwriteCheck{"Protected Key Overlap?"}
  OverwriteCheck -->|Yes| ErrorOut["Throw Overlap Error main/helpers/subtitleDeliverables.ts:66"]
  OverwriteCheck -->|No| AtomicWrite["atomicReplaceTextFile() main/helpers/subtitleDeliverables.ts:137"]
  AtomicWrite --> Result["Return SubtitleDeliverableResult[] main/helpers/subtitleDeliverables.ts:150"]

  sub-natural["Natural Language Space: Conflict Guard"]
  sub-code["Code Entity Space: writeSubtitleDeliverables()"]
  sub-natural --- sub-code
```
*Sources: `main/helpers/subtitlePathIdentity.ts`, `main/helpers/subtitleDeliverables.ts`*

---

## 3. The Export Stage Execution Pipeline

The export stage is orchestrated by `runSubtitleExportStage` in `main/helpers/subtitleExportStage.ts`. This stage operates strictly on persisted task checkpoints and does not perform re-translation or re-recognition [main/helpers/subtitleExportStage.ts:18-23]().

```mermaid
title "Export Stage Execution Flow"
graph TD
  Entry["runSubtitleExportStage() main/helpers/subtitleExportStage.ts:18"] --> CheckpointVerify["Verify subtitleExportCheckpoint main/helpers/subtitleExportStage.ts:27"]
  CheckpointVerify --> FormatResolve["resolveSubtitleOutputFormats() types/subtitleOutput.ts:17"]
  FormatResolve --> BuildRequests["Build SubtitleDeliverableRequest[] main/helpers/subtitleExportStage.ts:37"]
  BuildRequests --> WriteFiles["writeSubtitleDeliverables() main/helpers/subtitleDeliverables.ts:37"]
  WriteFiles --> UpdateMeta["updateProofreadDataOutputs() main/helpers/proofreadData.ts"]
  UpdateMeta --> Cleanup["Unlink Intermediate SRTs & Clear Checkpoint main/helpers/subtitleExportStage.ts:108"]
  Cleanup --> Done["Dispatch taskFileChange IPC event"]
```
*Sources: `main/helpers/subtitleExportStage.ts`, `main/helpers/subtitleDeliverables.ts`*

---

## 4. Work Item Migration and State Persistence

To ensure compatibility across upgrades, legacy task projects and proofread tasks are migrated to uniform `WorkItem` structures via `migrateLegacyStoresToWorkItems` [main/helpers/workItemMigration.ts:123-141]().

```mermaid
title "Work Item Migration Architecture"
graph TD
  LegacyInput["WorkItemMigrationInput main/helpers/workItemMigration.ts:111"] -->|TaskProjects| TaskMap["taskProjectToWorkItem() main/helpers/workItemMigration.ts:79"]
  LegacyInput -->|ProofreadTasks| ProofMap["proofreadTaskToWorkItem() main/helpers/workItemMigration.ts:94"]
  TaskMap --> DeriveStatus["derivePipelineWorkItemStatus() main/helpers/workItemMigration.ts:40"]
  DeriveStatus --> SortResult["Sort by updatedAt Descending main/helpers/workItemMigration.ts:132"]
  SortResult --> FinalItems["WorkItemMigrationResult main/helpers/workItemMigration.ts:116"]
```
*Sources: `main/helpers/workItemMigration.ts`*

---

## 5. Subtitle Composition and Merge Bridge

When subtitles are merged back into videos or prepared for soft/hard-mux rendering, `main/helpers/subtitleMerger.ts` manages filters, force-style formatting (`buildForceStyle`), and safe subtitle copies (`createSafeSubtitleCopy`) [main/helpers/subtitleMerger.ts:52-128]().

IPC handlers defined in `main/helpers/ipcSubtitleMergeHandlers.ts` route merge commands into the unified composition engine queue (`enqueueCompose`), broadcasting job progress back to the renderer [main/helpers/ipcSubtitleMergeHandlers.ts:82-217]().

```mermaid
title "Subtitle Composition and IPC Integration"
graph TD
  UIRequest["Renderer Merge Action"] --> IPCReceive["subtitleMerge:startMerge main/helpers/ipcSubtitleMergeHandlers.ts:165"]
  IPCReceive --> Validate["Verify File Paths exist"]
  Validate --> ConfigConvert["mergeConfigToComposeConfig() main/helpers/ipcSubtitleMergeHandlers.ts:52"]
  ConfigConvert --> QueueEnq["enqueueCompose() main/helpers/compose/composeQueue.ts"]
  QueueEnq --> ProgressBroadcast["broadcast() subtitleMerge:progress main/helpers/ipcSubtitleMergeHandlers.ts:88"]
```
*Sources: `main/helpers/subtitleMerger.ts`, `main/helpers/ipcSubtitleMergeHandlers.ts`*

---

# Page: Dubbing and Video Composition Stages

# Dubbing and Video Composition Stages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/helpers/dubbing/alignment.ts](main/helpers/dubbing/alignment.ts)
- [main/helpers/dubbing/audioPipeline.ts](main/helpers/dubbing/audioPipeline.ts)
- [main/helpers/dubbing/dubbingProcessor.ts](main/helpers/dubbing/dubbingProcessor.ts)
- [main/helpers/dubbing/language.ts](main/helpers/dubbing/language.ts)
- [main/helpers/dubbing/sessionStore.ts](main/helpers/dubbing/sessionStore.ts)
- [main/helpers/dubbing/synthesisIdentity.ts](main/helpers/dubbing/synthesisIdentity.ts)
- [main/helpers/dubbing/ttsLanguageRules.ts](main/helpers/dubbing/ttsLanguageRules.ts)
- [main/helpers/ipcDubbingHandlers.ts](main/helpers/ipcDubbingHandlers.ts)
- [main/helpers/pipeline/composeStage.ts](main/helpers/pipeline/composeStage.ts)
- [main/helpers/pipeline/deriveComposeConfig.ts](main/helpers/pipeline/deriveComposeConfig.ts)
- [main/helpers/pipeline/dubStage.ts](main/helpers/pipeline/dubStage.ts)
- [main/service/tts/azure.ts](main/service/tts/azure.ts)
- [main/service/tts/azureUtils.ts](main/service/tts/azureUtils.ts)
- [main/service/tts/elevenlabs.ts](main/service/tts/elevenlabs.ts)
- [main/service/tts/elevenlabsTtsUtils.ts](main/service/tts/elevenlabsTtsUtils.ts)
- [scripts/dubbing/audio-poc.ts](scripts/dubbing/audio-poc.ts)
- [scripts/dubbing/e2e-poc.ts](scripts/dubbing/e2e-poc.ts)
- [scripts/dubbing/test-dubbing-units.ts](scripts/dubbing/test-dubbing-units.ts)
- [scripts/pipeline/test-pipeline-units.ts](scripts/pipeline/test-pipeline-units.ts)
- [types/dubbing.ts](types/dubbing.ts)

</details>



## Purpose and Scope
This page details the technical implementation of the media localization pipeline's final stages within SmartSub (妙幕): the **Dubbing Stage** and the **Video Composition Stage**. It covers text source materialization, session lifecycle management in `dubbingProcessor.ts` [main/helpers/dubbing/dubbingProcessor.ts:1-221](), slot-based time alignment and speed curves in `alignment.ts` [main/helpers/dubbing/alignment.ts:1-236](), WAV-based audio pipeline operations in `audioPipeline.ts` [main/helpers/dubbing/audioPipeline.ts:1-224](), and matrix derivation for rendering deliverables in `deriveComposeConfig.ts` [main/helpers/pipeline/deriveComposeConfig.ts:1-214]().

---

## 1. Dubbing Stage Architecture and Session Lifecycle

The dubbing subsystem transforms parsed subtitle cues into synchronized speech tracks (`.wav` or `.mp3`) through stateful sessions managed by `dubbingProcessor.ts` [main/helpers/dubbing/dubbingProcessor.ts:1-221]() and persisted via `sessionStore.ts` [main/helpers/dubbing/sessionStore.ts:1-208](). 

Sessions are isolated in directories under the global sessions root (`<sessionsRoot>/<sessionId>/`), which contains per-line synthesized WAV artifacts and a `session.json` metadata record. Crucially, calling `dispose` on a session does not delete disk files, ensuring that reopening a project restores row states, audio paths, and calibration data.

### Natural Language to Code Entity Bridge: Dubbing Execution Pipeline
The following diagram maps the conceptual dubbing workflow phases to their corresponding code entities in the main process codebase.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["Subtitle Cues & Translated Text"] --> B["Speaker Role Assignment"]
        B --> C["TTS Synthesis & Timing Alignment"]
        C --> D["Track Mixing & Video Muxing"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        A --> E["pickDubTextSource() / materializeDubSubtitle()"]:::file
        B --> F["resolveDubbingVoiceId() / primaryDubbingSpeakerId()"]:::func
        C --> G["computeSlots() / runDubbingBatch() / wavDurationMs()"]:::func
        D --> H["deriveComposeConfig() / enqueueCompose()"]:::func
    end

    classDef file fill:none,stroke:#000,stroke-width:1px;
    classDef func fill:none,stroke:#000,stroke-dasharray: 5 5;
```
*Sources: [main/helpers/dubbing/dubbingProcessor.ts:1-221](), [main/helpers/pipeline/dubStage.ts:1-137](), [main/helpers/pipeline/deriveComposeConfig.ts:1-214]()*

Session states are encapsulated within the `DubbingSession` interface, tracking line-level `SessionCue` instances, speaker voice maps, speaker settings, and abort controllers [main/helpers/dubbing/dubbingProcessor.ts:142-173]().

```typescript
export interface DubbingSession {
  id: string;
  subtitlePath: string;
  subtitleHash: string;
  videoPath?: string;
  mediaDurationMs: number;
  cues: SessionCue[];
  speakers: DubbingSpeaker[];
  speakerVoiceMap: DubbingSpeakerVoiceMap;
  speakerSettings?: DubbingSpeakerSettingsMap;
  workDir: string;
  running: boolean;
  abort: AbortController | null;
  calibration: RateCalibration;
  workItemId?: string;
}
```

*Sources: [main/helpers/dubbing/dubbingProcessor.ts:142-173](), [types/dubbing.ts:21-37]()*

---

## 2. TTS Synthesis, Alignment, and Speed Curves

When subtitle cues are synthesized, the engine determines whether the audio fits into the allocated time window using a multi-layered slot-calculation and speed-adjustment mechanism located in `alignment.ts` [main/helpers/dubbing/alignment.ts:1-236]() and `audioPipeline.ts` [main/helpers/dubbing/audioPipeline.ts:1-224]().

### Slot Calculation and Silence Borrowing
`computeSlots` parses subtitle intervals, validates boundaries, and computes available gaps by inspecting adjacent cue start times and media duration bounds [main/helpers/dubbing/alignment.ts:47-122](). 

```mermaid
graph TD
    InputCues["AlignCue[] Array"] --> Sort["Sort by startMs ascending"]
    Sort --> BuildPrefix["Compute Prefix Maxima & Bounded End"]
    BuildPrefix --> CalcSlots["computeSlots(): Determine slotMs & availableGapMs"]
    CalcSlots --> CheckOverlap["Detect overlapNext & Silence Gaps"]
    CheckOverlap --> OutputSlots["CueSlot[] Result"]
```
*Sources: [main/helpers/dubbing/alignment.ts:47-122]*

If speech exceeds the native subtitle duration, users can explicitly invoke **silence borrowing** via `borrowFollowingSilence`, extending the cue slot up to the available gap without overlapping subsequent dialogue [main/helpers/ipcDubbingHandlers.ts:25-26]().

### Speech Rates and Duration Estimation
To avoid dependency on heavy external tools like `ffprobe`, SmartSub directly inspects RIFF/WAVE headers via `readWavInfo` to measure exact durations [main/helpers/dubbing/audioPipeline.ts:132-211](). Duration estimation distinguishes between CJK characters and Latin alphabetic characters, applying separate baseline speeds (e.g., 4.1 CJK chars/sec vs 17.3 Latin chars/sec) [main/helpers/dubbing/alignment.ts:127-159]().

```typescript
export const DEFAULT_SPEECH_RATES: SpeechRates = {
  cjkCharsPerSec: 4.1,
  latinCharsPerSec: 17.3,
};
```
*Sources: [main/helpers/dubbing/alignment.ts:127-137]()*

Runtime calibration dynamically refines future estimations by tracking the ratio of cumulative measured durations versus estimated durations across successfully synthesized rows [main/helpers/dubbing/alignment.ts:165-195]().

*Sources: [main/helpers/dubbing/alignment.ts:47-236](), [main/helpers/dubbing/audioPipeline.ts:132-224]()*

---

## 3. Pipeline Dubbing Integration and Text Source Materialization

In automated multi-stage file processing pipelines (`dubStage.ts`), the task execution flow materializes text from translations or proofreading sidecars before launching headless sessions [main/helpers/pipeline/dubStage.ts:1-137]().

### Text Source Selection Logic
`pickDubTextSource` resolves the active text source according to priority rules:
1. Pure translation intermediate artifacts (`tempTranslatedSrtFile`) [scripts/pipeline/test-pipeline-units.ts:86-96]().
2. Rebuilt text from proofread sidecar JSON data (`proofreadDataFile`) if intermediates are missing [scripts/pipeline/test-pipeline-units.ts:98-110]().
3. Pure translation deliverable (`translatedSrtFile`) [scripts/pipeline/test-pipeline-units.ts:112-120]().
4. Source subtitle files for non-translated tasks [scripts/pipeline/test-pipeline-units.ts:133-140]().

To prevent race conditions during batch execution, `dubStageMutex` ensures cross-task serialization of local TTS engine processes [main/helpers/pipeline/dubStage.ts:55-55]().

*Sources: [main/helpers/pipeline/dubStage.ts:1-137](), [scripts/pipeline/test-pipeline-units.ts:80-162]()*

---

## 4. Video Composition Stage and Config Derivation

The composition stage (`composeStage.ts`) takes upstream media, dub tracks, and shifted subtitles to generate final video deliverables [main/helpers/pipeline/composeStage.ts:1-124](). Configuration derivation is handled by pure functions in `deriveComposeConfig.ts` [main/helpers/pipeline/deriveComposeConfig.ts:1-214]().

### Natural Language to Code Entity Bridge: Compose Stage Derivation
The following diagram maps high-level user composition options to the underlying matrix derivation functions.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        L1["User Prefers Hard Subtitles / Soft Subtitles / None"] --> L2["With or Without Dubbed Track"]
        L2 --> L3["Deliverable Output Path & Codec Selection"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        L1 --> F1["deriveComposeConfig() / compose.subtitle"]:::func
        L2 --> F2["pickComposeSubtitle() / file.dubbedTrackPath"]:::func
        L3 --> F3["finalOutputPath() / ENCODER_MODES"]:::func
    end

    classDef func fill:none,stroke:#000,stroke-dasharray: 5 5;
```
*Sources: [main/helpers/pipeline/deriveComposeConfig.ts:1-214]()*

### Derivation Rules Matrix
`deriveComposeConfig` enforces the following deterministic matrix rules:
* **Audio Handling**: If a valid `dubbedTrackPath` exists, `audio` mode is set to `replace` with the track path; otherwise, it remains `keep` [main/helpers/pipeline/deriveComposeConfig.ts:182-184]().
* **Subtitle Priority**: Subtitle selection prioritizes shifted subtitles (`shiftedSubtitlePath` generated during dub time-stretching) over translated subtitle files and raw source files [main/helpers/pipeline/deriveComposeConfig.ts:78-105]().
* **Burn-in Control**: Specifying `compose.subtitle = 'none'` requires a valid dubbed track; otherwise, derivation rejects the configuration with `none-without-dub` [main/helpers/pipeline/deriveComposeConfig.ts:187-189](). Soft subtitles (`soft`) automatically force the output container to `.mkv` [main/helpers/pipeline/deriveComposeConfig.ts:205-207]().
* **Deliverable Naming**: Output files follow the naming convention `<stem>-final.<ext>`, incrementing numeric suffixes (`-final-2`, `-final-3`) if the destination file already exists [main/helpers/pipeline/deriveComposeConfig.ts:108-122]().

*Sources: [main/helpers/pipeline/deriveComposeConfig.ts:1-214](), [main/helpers/pipeline/composeStage.ts:1-124]()*

---

## 5. IPC and UI Workbench Binding

IPC communication for the dubbing workbench is registered under the `dubbing:` namespace in `ipcDubbingHandlers.ts` [main/helpers/ipcDubbingHandlers.ts:1-7](). 

### IPC Handler Operations
Renderer interactions invoke asynchronous methods that proxy requests to session manager methods:
* `dubbing:create` / `dubbing:restore`: Initializes or reloads a `DubbingSession` for a work item [main/helpers/ipcDubbingHandlers.ts:17-18]().
* `dubbing:run`: Executes row synthesis batches and streams live progress updates back via `dubbing:progress` IPC events [main/helpers/ipcDubbingHandlers.ts:23-23]().
* `dubbing:export`: Triggers final track assembly and export [main/helpers/ipcDubbingHandlers.ts:32-32]().

Power save blockers are automatically acquired during active dubbing batches via `acquireTaskPowerSaveBlocker` to prevent system sleep during long synthesis jobs [main/helpers/ipcDubbingHandlers.ts:13-15]().

*Sources: [main/helpers/ipcDubbingHandlers.ts:1-1106]()*

---

# Page: Task Management System

# Task Management System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/background.ts](main/background.ts)
- [main/helpers/dubbing/textNormalization.ts](main/helpers/dubbing/textNormalization.ts)
- [main/helpers/speakerDiarization/alignment.ts](main/helpers/speakerDiarization/alignment.ts)
- [main/helpers/taskManager.ts](main/helpers/taskManager.ts)
- [main/helpers/taskProcessor.ts](main/helpers/taskProcessor.ts)
- [main/helpers/whisper.ts](main/helpers/whisper.ts)
- [renderer/components/CommandPalette.tsx](renderer/components/CommandPalette.tsx)
- [renderer/components/Layout.tsx](renderer/components/Layout.tsx)
- [scripts/test-speaker-diarization.ts](scripts/test-speaker-diarization.ts)
- [types/index.ts](types/index.ts)
- [types/speakerDiarization.ts](types/speakerDiarization.ts)
- [types/taskSnapshot.ts](types/taskSnapshot.ts)

</details>



The Task Management System coordinates work items, project state persistence, configuration snapshots, recipes, stage scheduling, and human review gates [main/helpers/taskManager.ts:1-206](), [types/taskSnapshot.ts:1-46](). It serves as the orchestrator between user intent, wizard-driven task configuration, and backend execution pipelines.

For deep technical details, see the child pages:
- [Task Wizard and Configuration Surfaces](#6.1) — TaskWizard, InlineConfigBar/SnapshotConfigBar, AdvancedSheet, AI refine controls and validation of task configuration.
- [Task Execution, Progress and Gates](#6.2) — Stage state machine, taskManager persistence, progress/status IPC events, gate docking for subtitle and dubbing review, completion banner and logs.

```mermaid
flowchart TD
    User["User"] --> Wizard["Task Wizard & Configuration Surfaces"]
    Wizard --> Snapshot["Task Snapshot & Recipes"]
    Snapshot --> Manager["Task Manager & Persistence"]
    Manager --> Execution["Stage Scheduling & Execution"]
    Execution --> Gates["Human Review Gates"]
```
Sources: [main/helpers/taskManager.ts:1-206](), [types/taskSnapshot.ts:1-46]()

---

## Task Projects, Work Items, and Recipes

SmartSub models user operations around persistent work items and task projects (`TaskProject` / `WorkItem`). Work items encapsulate file lists, pipeline metadata, and configuration snapshots that allow tasks to survive application restarts and system crashes [main/helpers/taskManager.ts:53-106]().

Recipes and configuration snapshots freeze execution parameters once a pipeline starts (especially for complex workflows involving dubbing, composition, or speaker diarization) [types/taskSnapshot.ts:1-34](). This ensures that retries or background processing operate against a deterministic, immutable state.

```mermaid
flowchart LR
    WorkItem["WorkItem Store"] --> Project["TaskProject Mapping"]
    Project --> PipelineFiles["Pipeline Files State"]
    PipelineFiles --> Snapshot["PinnableTaskConfigSnapshot"]
```
Sources: [main/helpers/taskManager.ts:35-50](), [types/taskSnapshot.ts:7-16]()

Sources: [main/helpers/taskManager.ts:1-206](), [types/taskSnapshot.ts:1-46]()

---

## 6.1 Task Wizard and Configuration Surfaces

The configuration architecture relies on guided wizards (`TaskWizard`), inline bars (`InlineConfigBar`/`SnapshotConfigBar`), and advanced sheets (`AdvancedSheet`) to capture user requirements. Validation rules enforce boundaries between text-only tasks, transcription pipelines, and advanced dubbing flows.

For detailed information on form components, validation logic, and AI refinement controls, see [Task Wizard and Configuration Surfaces](#6.1).

Sources: [types/taskSnapshot.ts:1-46](), [types/speakerDiarization.ts:93-117]()

---

## 6.2 Task Execution, Progress and Gates

Task execution is governed by a stage state machine managed in the main process via `taskManager` and `taskProcessor`. Progress and status IPC events stream telemetry back to the renderer, while gate docking mechanisms halt execution for subtitle and dubbing human review before final composition and export.

For detailed information on the stage state machine, persistence, IPC events, and review gates, see [Task Execution, Progress and Gates](#6.2).

Sources: [main/helpers/taskProcessor.ts:32-66](), [main/helpers/taskManager.ts:53-106]()

---

# Page: Task Wizard and Configuration Surfaces

# Task Wizard and Configuration Surfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/features/subtitle-generation.md](docs/docs/features/subtitle-generation.md)
- [main/helpers/subtitleDeliverables.ts](main/helpers/subtitleDeliverables.ts)
- [main/helpers/subtitleExportStage.ts](main/helpers/subtitleExportStage.ts)
- [main/helpers/subtitlePathIdentity.ts](main/helpers/subtitlePathIdentity.ts)
- [main/helpers/subtitleRefineStage.ts](main/helpers/subtitleRefineStage.ts)
- [main/helpers/workItemMigration.ts](main/helpers/workItemMigration.ts)
- [renderer/components/TaskControls.tsx](renderer/components/TaskControls.tsx)
- [renderer/components/tasks/AiRefineControl.tsx](renderer/components/tasks/AiRefineControl.tsx)
- [renderer/components/tasks/InlineConfigBar.tsx](renderer/components/tasks/InlineConfigBar.tsx)
- [renderer/components/tasks/ManuscriptRowBadge.tsx](renderer/components/tasks/ManuscriptRowBadge.tsx)
- [renderer/components/tasks/SnapshotConfigBar.tsx](renderer/components/tasks/SnapshotConfigBar.tsx)
- [renderer/components/tasks/wizard/TaskWizard.tsx](renderer/components/tasks/wizard/TaskWizard.tsx)
- [renderer/lib/filePairing.ts](renderer/lib/filePairing.ts)
- [renderer/lib/subtitleRefineValidation.ts](renderer/lib/subtitleRefineValidation.ts)
- [scripts/recipes/test-recipe-units.ts](scripts/recipes/test-recipe-units.ts)
- [scripts/test-refine-validation.ts](scripts/test-refine-validation.ts)
- [scripts/test-subtitle-output-ui.cjs](scripts/test-subtitle-output-ui.cjs)
- [scripts/test-subtitle-output.cjs](scripts/test-subtitle-output.cjs)
- [types/subtitleOutput.ts](types/subtitleOutput.ts)

</details>



## Purpose and Scope

This page documents the technical architecture, component composition, data flow, and validation mechanisms of the SmartSub task creation system. It covers `TaskWizard`, active editing controls (`InlineConfigBar`, `AdvancedSheet`), read-only immutable configuration snapshots (`SnapshotConfigBar`), specialized AI subtitle refinement components (`AiRefineControl`), and rigorous readiness validation (`validateRefineProviderConfig`).

---

## 1. TaskWizard Architecture and State Management

The `TaskWizard` (`[renderer/components/tasks/wizard/TaskWizard.tsx:1-169]()`) provides a unified, target-driven, single-screen configuration surface for creating media localization tasks. It supports multiple input morphologies: pure media (initiating ASR), pure subtitles (initiating translation or dubbing), and hybrid media-subtitle pairs (skipping transcription via auto or manual pairing).

State is managed locally through `useUnifiedTaskConfig` and finalized into an immutable task snapshot via `buildTaskSnapshotFromConfig` (`[renderer/components/TaskControls.tsx:11-115]`) prior to dispatching through `useTaskSubmission`.

```mermaid
graph TD
    subcode["Code Entity Space"]
    NL["Natural Language Space"]

    NL -->|"Drop Media / Subtitles"| TW["TaskWizard.tsx"]
    NL -->|"Configure Goals"| UTC["useUnifiedTaskConfig()"]
    NL -->|"Build Immutable Record"| BTS["buildTaskSnapshotFromConfig()"]
    NL -->|"Execute Dispatch"| TCS["useTaskSubmission.submit()"]

    TW -->|FormData| BTS
    BTS -->|Task Snapshot| TCS
    TCS -->|IPC Invocation| IPC["window.ipc.invoke('submitTask')"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: [renderer/components/tasks/wizard/TaskWizard.tsx:1-169](), [renderer/components/TaskControls.tsx:1-153]()

---

## 2. Inline Configuration vs. Snapshot Configuration Surfaces

Depending on whether a task is being authored or has already been dispatched, SmartSub switches between two distinct configuration surfaces:

1. **`InlineConfigBar` (`[renderer/components/tasks/InlineConfigBar.tsx:1-215]`)**: Used during active task authoring. Allows dynamic manipulation of translation engines, target languages, AI models, and inline tool triggers.
2. **`SnapshotConfigBar` (`[renderer/components/tasks/SnapshotConfigBar.tsx:1-202]`)**: Used once a task is locked or running. Renders a read-only configuration summary derived from the immutable task snapshot (`IFormData`), preventing global setting mutations from corrupting active jobs.

```mermaid
graph TD
    subcode["Code Entity Space"]

    ICB["InlineConfigBar.tsx"] -->|Form Dirty Changes| HVAL["form.setValue(name, val)"]
    TCS["TaskControls.tsx"] -->|Dispatch Trigger| BSNAP["buildTaskSnapshotFromConfig(formData)"]
    BSNAP -->|Immutable Payload| SCB["SnapshotConfigBar.tsx"]

    SCB -->|Read Snapshot| SITEM["SummaryItem() (Render Only)"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: [renderer/components/tasks/InlineConfigBar.tsx:1-215](), [renderer/components/tasks/SnapshotConfigBar.tsx:1-202](), [renderer/components/TaskControls.tsx:1-153]()

---

## 3. Advanced Sheet and Auxiliary Controls

Advanced configurations are encapsulated within `AdvancedSheet`, invoked from the configuration bars to manage fine-grained operational parameters such as Silero VAD sensitivity, hardware acceleration flags, ASS styling presets, and character separation boundaries (`[renderer/lib/filePairing.ts:1-125]`).

### File Pairing Mechanics
When handling hybrid inputs, `pairMediaWithSubtitlesManual` and `pairMediaWithSubtitles` pair media files with auxiliary subtitle or manuscript inputs using prefix-matching and exact-stem algorithms.

| Pairing Mode | Function | Selection Priority |
| :--- | :--- | :--- |
| **Exact Stem** | `pairMediaWithSubtitles` | `subtitle.fileName === media.fileName` |
| **Language Suffix** | `pairMediaWithSubtitles` | `subtitle.fileName.startsWith(media.fileName + '.')` |
| **Manual Override** | `pairMediaWithSubtitlesManual` | `manualPairs` Map lookup (first-come, first-served) |

Sources: [renderer/lib/filePairing.ts:1-125]()

---

## 4. AI Refine Controls and Configuration Validation

AI subtitle refinement introduces two serial passes after ASR transcription: semantic segmentation (`aiSegmentation`) and text correction (`aiCorrection`) (`[main/helpers/subtitleRefineStage.ts:1-52]`).

The UI control surface `AiRefineControl` (`[renderer/components/tasks/AiRefineControl.tsx:1-203]`) binds directly to these flags. Configuration validity is computed centrally via `validateRefineProviderConfig` (`[renderer/lib/subtitleRefineValidation.ts:1-45]`).

```mermaid
graph TD
    subcode["Code Entity Space"]

    ARC["AiRefineControl.tsx"] -->|User Toggle| VAL["validateRefineProviderConfig()"]
    VAL -->|Valid / Invalid| STAT["RefineValidationResult"]
    STAT -->|Error Reason Codes| ERRMSG["getRefineValidationErrorMessage()"]
    
    STAT -->|Execution Path| SRS["subtitleRefineStage.ts"]
    SRS -->|Pass A: Segmentation| SRUN["runAiSegmentation()"]
    SRS -->|Pass B: Correction| CRUN["runAiCorrection()"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: [renderer/components/tasks/AiRefineControl.tsx:1-203](), [renderer/lib/subtitleRefineValidation.ts:1-183](), [main/helpers/subtitleRefineStage.ts:1-52]()

### Refine Validation Rules
1. **Inactive State**: If both `aiSegmentation` and `aiCorrection` are false, validation passes immediately (`valid: true`) (`[renderer/lib/subtitleRefineValidation.ts:59-68]`).
2. **Follow-Translation Mode**: If `refineProvider` is set to `'follow-translation'`:
   - Translation must be active (`translateOn = true`) (`[renderer/lib/subtitleRefineValidation.ts:76-87]`).
   - The selected translation provider must be an AI/LLM model (`isAi = true`) (`[renderer/lib/subtitleRefineValidation.ts:103-113]`).
   - The provider must be fully configured (`isProviderConfigured`) (`[renderer/lib/subtitleRefineValidation.ts:115-125]`).
3. **Explicit Provider Mode**: Validates that the explicitly chosen provider exists in `providers`, has `isAi = true`, and passes configuration readiness checks (`[renderer/lib/subtitleRefineValidation.ts:138-174]`).

Sources: [renderer/lib/subtitleRefineValidation.ts:32-183]()

---

# Page: Task Execution, Progress and Gates

# Task Execution, Progress and Gates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/helpers/dubbing/textNormalization.ts](main/helpers/dubbing/textNormalization.ts)
- [main/helpers/fileProcessor.ts](main/helpers/fileProcessor.ts)
- [main/helpers/ipcHandlers.ts](main/helpers/ipcHandlers.ts)
- [main/helpers/speakerDiarization/alignment.ts](main/helpers/speakerDiarization/alignment.ts)
- [main/helpers/taskProcessor.ts](main/helpers/taskProcessor.ts)
- [main/helpers/windowChrome.ts](main/helpers/windowChrome.ts)
- [renderer/components/tasks/CompletionBanner.tsx](renderer/components/tasks/CompletionBanner.tsx)
- [renderer/components/tasks/LogPanel.tsx](renderer/components/tasks/LogPanel.tsx)
- [renderer/components/tasks/TaskGridList.tsx](renderer/components/tasks/TaskGridList.tsx)
- [renderer/components/tasks/TaskRowList.tsx](renderer/components/tasks/TaskRowList.tsx)
- [renderer/components/tasks/stageUtils.ts](renderer/components/tasks/stageUtils.ts)
- [renderer/pages/[locale]/tasks/[type].tsx](renderer/pages/[locale]/tasks/[type].tsx)
- [renderer/public/locales/en/tasks.json](renderer/public/locales/en/tasks.json)
- [renderer/public/locales/zh/tasks.json](renderer/public/locales/zh/tasks.json)
- [renderer/styles/globals.css](renderer/styles/globals.css)
- [scripts/test-speaker-diarization.ts](scripts/test-speaker-diarization.ts)
- [types/index.ts](types/index.ts)
- [types/speakerDiarization.ts](types/speakerDiarization.ts)
- [types/taskSnapshot.ts](types/taskSnapshot.ts)
- [types/types.ts](types/types.ts)
- [types/windowChrome.ts](types/windowChrome.ts)

</details>



This page details the core task execution pipeline in SmartSub (妙幕), covering the stage state machine, background task management, IPC event distribution, project persistence, human review gates, and their corresponding renderer UI visualizations.

---

## 1. Stage State Machine & File Lifecycle

The lifecycle of any media or subtitle item (`IFiles`) processed by SmartSub is governed by a discrete stage state machine. Every execution stage transitions through four primary statuses: `pending`, `loading`, `done`, and `error`. 

Depending on the task type (e.g., video-to-subtitles, translation, dubbing, or full composition) and configuration snapshots, `getFileStages` dynamically computes the ordered sequence of stages a file must traverse [renderer/components/tasks/stageUtils.ts:27-101]().

```mermaid
graph TD
    subGraph ["Stage Lifecycle State Machine"]
    Pending["\"pending (Initial)\""] -->|Task Start| Loading["\"loading (Active)\""]
    Loading -->|Success| Done["\"done (Completed)\""]
    Loading -->|Exception| Error["\"error (Failed)\""]
    Loading -->|User Action| Cancelled["\"Cancelled / Interrupted\""]
    Done -->|Retry Trigger| Loading
    Error -->|Retry Action| Loading
```
*Figure 1.1: Stage status transitions handled by `stageUtils.ts` and `fileProcessor.ts`.*

The standard stages defined in the type system and utility layers include:
- `extractAudio`: Audio extraction via FFmpeg wrappers [renderer/components/tasks/stageUtils.ts:43-44]().
- `extractSubtitle`: Transcription via Whisper or engine adapters [renderer/components/tasks/stageUtils.ts:45]().
- `refineSubtitle`: Optional AI semantic segmentation or text correction [renderer/components/tasks/stageUtils.ts:46-53]().
- `manuscriptMatch`: Alignment of reference text/manuscripts against ASR timelines [renderer/components/tasks/stageUtils.ts:54-70]().
- `translateSubtitle`: Subtitle translation across configured providers [renderer/components/tasks/stageUtils.ts:72-74]().
- `speakerDiarization`: Speaker clustering and separation [renderer/components/tasks/stageUtils.ts:76-86]().
- `exportSubtitle`: Subtitle serialization and saving to disk check [renderer/components/tasks/stageUtils.ts:87-92]().
- `dubbing`: TTS synthesis and audio track generation [renderer/components/tasks/stageUtils.ts:94-96]().
- `composeVideo`: Final video rendering with burned-in or soft subtitles [renderer/components/tasks/stageUtils.ts:97-99]().

Sources: [renderer/components/tasks/stageUtils.ts:5-101](), [types/types.ts:89-190]().

---

## 2. Task Execution, Concurrency, and Persistence

Execution of tasks is coordinated by `taskProcessor.ts` and `fileProcessor.ts`. The background process manages execution queues, project runtimes, concurrency limits, and system power blockers [main/helpers/taskProcessor.ts:69-180]().

### Project Runtime and Concurrency
The system groups queues by project identifiers. Each project maintains a `ProjectRuntime` tracking active file counts, execution sets, pause/cancel states, and completion statistics [main/helpers/taskProcessor.ts:75-88]().

```mermaid
graph TD
    TaskSubmission["\"Task Submission (TaskPage)\""] -->|Enqueue| TaskQueue["\"processingQueue (taskProcessor.ts)\""]
    TaskQueue -->|Dispatch| EnsureRuntime["\"ensureRuntime(projectId)\""]
    EnsureRuntime -->|Concurrency Check| ProcessFile["\"processFileImpl (fileProcessor.ts)\""]
    ProcessFile -->|Emit Events| WrapEvent["\"wrapTaskEvent(event)\""]
    WrapEvent -->|Persist Store| TaskManager["\"applyTaskEventToProjects()\""]
    WrapEvent -->|IPC Sender| Renderer["\"Renderer IPC Listeners\""]
```
*Figure 2.1: Task execution flow from renderer submission to main process dispatch and store persistence.*

### Event Mirroring and Store Persistence
To ensure that execution states are not lost when users navigate away from the active task view, `wrapTaskEvent` intercepts all task-related IPC events (`taskStatusChange`, `taskProgressChange`, `taskFileChange`, `taskActivityChange`, `taskErrorChange`) and mirrors them directly into the task project storage via `applyTaskEventToProjects` [main/helpers/taskProcessor.ts:44-67]().

Sources: [main/helpers/taskProcessor.ts:44-180](), [main/helpers/fileProcessor.ts:1-243]().

---

## 3. IPC Events and Status Flow

The communication between the main execution engine and the renderer interface relies on a set of standardized IPC channels. 

| Channel Name | Payload Structure | Description |
| :--- | :--- | :--- |
| `taskStatusChange` | `(file, stageKey, status)` | Updates the execution status (`pending`, `loading`, `done`, `error`) of a specific file stage. |
| `taskProgressChange` | `(file, stageKey, progress)` | Reports numerical progress percentage (0–100) for active stages like translation or transcription. |
| `taskFileChange` | `(file)` | Broadcasts full object mutations for an `IFiles` item (e.g., sidecar updates, failure arrays). |
| `taskActivityChange` | `(file, activity)` | Reports fine-grained activity descriptions (e.g., "preparing", "translating batch 3"). |
| `taskErrorChange` | `(file, stageKey, errorMsg)` | Propagates error strings to the UI log and badge state. |
| `taskComplete` | `({ projectId, status })` | Signals that a project queue has finished executing or has been cancelled. |

Sources: [main/helpers/fileProcessor.ts:70-83](), [main/helpers/taskProcessor.ts:32-38](), [main/helpers/taskProcessor.ts:186-196]().

---

## 4. Human Review Gates (Subtitle & Dubbing)

SmartSub supports human-in-the-loop review checkpoints (gates) to pause pipelines before irreversible actions like dubbing synthesis or final video composition [renderer/components/tasks/stageUtils.ts:153-184]().

### Gate Docking Logic
During pipeline progression, `shouldDockAtSubtitleGate` and `shouldDockAtDubbingGate` evaluate whether a file has reached a review point [main/helpers/fileProcessor.ts:49-51](). 
- **Subtitle Gate (`subtitleGate`)**: Docks after subtitle extraction/translation stages, pausing before dubbing or video composition begins [renderer/components/tasks/stageUtils.ts:210-215]().
- **Dubbing Gate (`dubbingGate`)**: Docks after the dubbing stage, pausing for user listen-confirmation before final video composition [renderer/components/tasks/stageUtils.ts:216-220]().

When a file docks at a gate, its status becomes `review`. The user can inspect outputs via the proofreading workbench or dubbing workbench, and subsequently release the gate via `releasePipelineGate` to automatically resume execution [renderer/pages/[locale]/tasks/[type].tsx:49]().

```mermaid
graph TD
    SubStage["\"Subtitle / Translation Stage\""] --> CheckSubtitleGate{"\"shouldDockAtSubtitleGate()?\""}
    CheckSubtitleGate -->|Yes| SubGateReview["\"subtitleGate = 'review' (Docked)\""]
    CheckSubtitleGate -->|No| NextStage["\"Proceed to Dubbing / Compose\""]
    SubGateReview -->|User Action: Release| SubGatePassed["\"subtitleGate = 'passed'\""]
    SubGatePassed --> NextStage
```
*Figure 4.1: Subtitle gate docking and release sequence.*

Sources: [main/helpers/fileProcessor.ts:48-52](), [renderer/components/tasks/stageUtils.ts:153-216](), [renderer/pages/[locale]/tasks/[type].tsx:49]().

---

## 5. UI Integration: Rails, Completion Banners, and Logs

The renderer displays execution state through interactive components rendered inside task pages (`renderer/pages/[locale]/tasks/[type].tsx`).

### Rail Chips and Status Rendering
`TaskRowList` and `TaskGridList` render the file's stage rail using `RailChips` [renderer/components/tasks/TaskRowList.tsx:76-119](). The rail alternates between stage execution chips and diamond-shaped gate indicators [renderer/components/tasks/stageUtils.ts:187-216](). Icons and text colors dynamically reflect status (`pending`, `loading`, `done`, `error`, `review`) [renderer/components/tasks/TaskRowList.tsx:95-116, 166-174]().

### Completion Banner and Log Panel
- **`CompletionBanner`**: Appears upon project completion or cancellation, allowing users to quickly open output directories or reset task views [renderer/pages/[locale]/tasks/[type].tsx:84]().
- **`LogPanel`**: Displays real-time logging messages emitted during task execution, capturing warnings, errors, and progress milestones [renderer/pages/[locale]/tasks/[type].tsx:85]().

Sources: [renderer/pages/[locale]/tasks/[type].tsx:77-86](), [renderer/components/tasks/TaskRowList.tsx:1-197](), [renderer/components/tasks/stageUtils.ts:103-216]().

---

# Page: User Interface Components

# User Interface Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/background.ts](main/background.ts)
- [main/helpers/taskManager.ts](main/helpers/taskManager.ts)
- [main/helpers/whisper.ts](main/helpers/whisper.ts)
- [renderer/components/CommandPalette.tsx](renderer/components/CommandPalette.tsx)
- [renderer/components/Layout.tsx](renderer/components/Layout.tsx)
- [renderer/components/ThemeToggle.tsx](renderer/components/ThemeToggle.tsx)
- [renderer/components/launchpad/EnvReadiness.tsx](renderer/components/launchpad/EnvReadiness.tsx)
- [renderer/components/launchpad/WorkItemList.tsx](renderer/components/launchpad/WorkItemList.tsx)
- [renderer/components/resources/engines/EngineOverviewPanel.tsx](renderer/components/resources/engines/EngineOverviewPanel.tsx)
- [renderer/components/subtitleMerge/FileSelector.tsx](renderer/components/subtitleMerge/FileSelector.tsx)
- [renderer/components/subtitleMerge/VideoPreview.tsx](renderer/components/subtitleMerge/VideoPreview.tsx)
- [renderer/components/ui/badge.tsx](renderer/components/ui/badge.tsx)
- [renderer/components/ui/button.tsx](renderer/components/ui/button.tsx)
- [renderer/components/ui/card.tsx](renderer/components/ui/card.tsx)
- [renderer/components/ui/dialog.tsx](renderer/components/ui/dialog.tsx)
- [renderer/components/ui/dropdown-menu.tsx](renderer/components/ui/dropdown-menu.tsx)
- [renderer/components/ui/input.tsx](renderer/components/ui/input.tsx)
- [renderer/components/ui/panel.tsx](renderer/components/ui/panel.tsx)
- [renderer/components/ui/select.tsx](renderer/components/ui/select.tsx)
- [renderer/components/ui/switch.tsx](renderer/components/ui/switch.tsx)
- [renderer/components/ui/tabs.tsx](renderer/components/ui/tabs.tsx)
- [renderer/components/ui/textarea.tsx](renderer/components/ui/textarea.tsx)
- [renderer/pages/[locale]/home.tsx](renderer/pages/[locale]/home.tsx)
- [renderer/pages/[locale]/subtitleMerge.tsx](renderer/pages/[locale]/subtitleMerge.tsx)
- [renderer/public/locales/en/launchpad.json](renderer/public/locales/en/launchpad.json)
- [renderer/public/locales/zh/launchpad.json](renderer/public/locales/zh/launchpad.json)
- [renderer/tailwind.config.js](renderer/tailwind.config.js)

</details>



## Purpose and Scope

This document provides a high-level overview of the user interface (UI) components in the SmartSub desktop application. It covers the renderer process shell, including the primary layout structure, side navigation groups, the launchpad interface, global command palette, the theme/design system, and shared UI primitives. 

As a parent page, this section summarizes the overall renderer architecture and links to dedicated feature workbenches and management interfaces:
- For subtitle editing hooks, waveform integration, and virtualized cue lists, see [Proofreading Workbench](#7.1).
- For dubbing cues, speaker voices, and TTS runtimes, see [Dubbing Workbench and TTS](#7.2).
- For voice cloning wizards and reference transcription, see [Voice Cloning](#7.3).
- For utilities, subtitle merging, and video downloading, see [Toolbox, Subtitle Merge and Video Download](#7.4).
- For engine management, model libraries, and cloud provider forms, see [Resources and Provider Management UI](#7.5).

Sources: [renderer/components/Layout.tsx:90-192](), [renderer/pages/[locale]/home.tsx:1-125]()

## Renderer Shell and Layout Architecture

The SmartSub application shell is structured around a persistent vertical sidebar (`Layout`) that wraps all Next.js pages [renderer/components/Layout.tsx:211-246](). The navigation is divided into three distinct functional groups: task-oriented pipelines (`NAV_TASK_ITEMS`), configuration sections (`NAV_CONFIG_ITEMS`), and application settings (`NAV_SETTINGS_ITEM`) [renderer/components/Layout.tsx:98-184]().

```mermaid
graph TD
    subgraph "Renderer Shell Space (Layout.tsx)"
        Layout["Layout Component"] --> NavTask["NAV_TASK_ITEMS (home, download, tasks/, proofread, subtitleMerge, dubbing, toolbox)"]
        Layout --> NavConfig["NAV_CONFIG_ITEMS (engines, translation, glossary, ttsServices)"]
        Layout --> NavSettings["NAV_SETTINGS_ITEM (settings)"]
        Layout --> ActivityCenter["ActivityCenter & Toaster"]
    end

    subgraph "Page Routing & Prefetch"
        Layout --> NextRouter["Next.js Router / [locale]"]
        NextRouter --> Prefetch["PREFETCH_NAMESPACES ('common', 'home', 'tasks', 'settings', etc.)"]
    end
```

Sources: [renderer/components/Layout.tsx:98-208]()

## Launchpad and Recent Tasks

The launchpad serves as the primary landing interface (`LaunchpadPage` in `renderer/pages/[locale]/home.tsx`), combining workflow recipe cards, drag-and-drop file ingestion (`GlobalDropOverlay`), an environment readiness monitor (`EnvReadiness`), and recent task lists (`WorkItemList`) [renderer/pages/[locale]/home.tsx:158-200]().

```mermaid
graph TD
    subgraph "Launchpad Space"
        Launchpad["LaunchpadPage"] --> DropOverlay["GlobalDropOverlay"]
        Launchpad --> RecipeCards["BUILTIN_RECIPES / TaskRecipe Cards"]
        Launchpad --> Readiness["EnvReadiness Panel"]
        Launchpad --> RecentList["WorkItemList Component"]
    end

    subgraph "Main Process Interop"
        DropOverlay --> IPCInvoke["window.ipc.invoke('getWorkItems')"]
        RecentList --> IPCRename["window.ipc.invoke('renameTaskProject')"]
    end
```

Sources: [renderer/pages/[locale]/home.tsx:6-71](), [renderer/components/launchpad/EnvReadiness.tsx:24-34](), [renderer/components/launchpad/WorkItemList.tsx:36-51]()

## Global Command Palette and Shortcuts

Global navigation and secondary actions are accessible via the command palette (`CommandPalette` component), triggered by keyboard shortcuts or UI action hooks [renderer/components/CommandPalette.tsx:41-65](). It indexes recent task projects, navigation routes (`nav`), and application diagnostic dialogs [renderer/components/CommandPalette.tsx:100-118]().

```mermaid
graph TD
    subgraph "Command Palette Space"
        CmdPalette["CommandPalette Component"] --> CmdInput["CommandInput"]
        CmdPalette --> CmdList["CommandList"]
        CmdList --> GroupNav["CommandGroup (Navigation Routes)"]
        CmdList --> GroupRecent["CommandGroup (Recent WorkItems)"]
        CmdList --> GroupActions["CommandGroup (Theme, Logs, Shortcuts, FAQ)"]
    end

    subgraph "Execution Flow"
        GroupNav --> NavRoute["router.push(href)"]
        GroupRecent --> OpenWorkItem["window.ipc.invoke('getWorkItems')"]
        GroupActions --> DialogTrigger["Run Deferred Dialogs / Theme Toggle"]
    end
```

Sources: [renderer/components/CommandPalette.tsx:41-219]()

## Design System, Theming and UI Primitives

SmartSub utilizes a TailwindCSS-driven design system (`renderer/tailwind.config.js`) built on top of Radix UI primitives and shadcn/ui components [renderer/tailwind.config.js:1-124](). It supports zero-bundling system fonts, custom dark/light color variables (`--background`, `--primary`, `--chrome`), and accessible dialog primitives (`DialogContent`, `DropdownMenu`) [renderer/components/ui/dialog.tsx:30-52]().

```mermaid
graph TD
    subgraph "Design System Layer"
        TailwindCfg["renderer/tailwind.config.js"] --> ThemeColors["CSS HSL Theme Variables"]
        TailwindCfg --> FontStacks["System & Mono Font Stacks"]
    end

    subgraph "Component Primitives"
        Radix["Radix UI Primitives"] --> Shadcn["shadcn/ui Components (Dialog, Dropdown, Tabs, Button)"]
        Shadcn --> RendererShell["Renderer Shell & Workbenches"]
    end
```

Sources: [renderer/tailwind.config.js:1-124](), [renderer/components/ui/dialog.tsx:1-120]()

## Feature Workbenches

For detailed implementation and component breakdown of individual workbenches, refer to the child pages:
- [Proofreading Workbench](#7.1)
- [Dubbing Workbench and TTS](#7.2)
- [Voice Cloning](#7.3)
- [Toolbox, Subtitle Merge and Video Download](#7.4)
- [Resources and Provider Management UI](#7.5)

Sources: [renderer/components/Layout.tsx:98-184]()

---

# Page: Proofreading Workbench

# Proofreading Workbench

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/features/proofreading.md](docs/docs/features/proofreading.md)
- [main/helpers/proofreadData.ts](main/helpers/proofreadData.ts)
- [main/helpers/proofreadStore.ts](main/helpers/proofreadStore.ts)
- [renderer/components/__tests__/InlineAiSettings.test.tsx](renderer/components/__tests__/InlineAiSettings.test.tsx)
- [renderer/components/__tests__/SpeechGapContext.test.tsx](renderer/components/__tests__/SpeechGapContext.test.tsx)
- [renderer/components/__tests__/SubtitleKeyboard.test.tsx](renderer/components/__tests__/SubtitleKeyboard.test.tsx)
- [renderer/components/__tests__/TaskMessages.test.tsx](renderer/components/__tests__/TaskMessages.test.tsx)
- [renderer/components/__tests__/TimecodeInput.test.tsx](renderer/components/__tests__/TimecodeInput.test.tsx)
- [renderer/components/proofread/InlineAiSettings.tsx](renderer/components/proofread/InlineAiSettings.tsx)
- [renderer/components/proofread/InlineAiToolbar.tsx](renderer/components/proofread/InlineAiToolbar.tsx)
- [renderer/components/proofread/ProofreadEditor.tsx](renderer/components/proofread/ProofreadEditor.tsx)
- [renderer/components/proofread/ProofreadFileList.tsx](renderer/components/proofread/ProofreadFileList.tsx)
- [renderer/components/proofread/ProofreadImport.tsx](renderer/components/proofread/ProofreadImport.tsx)
- [renderer/components/proofread/QualityReviewPanel.module.css](renderer/components/proofread/QualityReviewPanel.module.css)
- [renderer/components/proofread/QualityReviewPanel.tsx](renderer/components/proofread/QualityReviewPanel.tsx)
- [renderer/components/proofread/SpeakerCueControl.tsx](renderer/components/proofread/SpeakerCueControl.tsx)
- [renderer/components/proofread/SpeakerToolbar.tsx](renderer/components/proofread/SpeakerToolbar.tsx)
- [renderer/components/subtitle/SubtitleEditToolbar.tsx](renderer/components/subtitle/SubtitleEditToolbar.tsx)
- [renderer/components/subtitle/SubtitleList.tsx](renderer/components/subtitle/SubtitleList.tsx)
- [renderer/components/subtitle/VideoPlayer.tsx](renderer/components/subtitle/VideoPlayer.tsx)
- [renderer/hooks/useStandaloneSubtitles.ts](renderer/hooks/useStandaloneSubtitles.ts)
- [renderer/hooks/useSubtitleHistory.ts](renderer/hooks/useSubtitleHistory.ts)
- [renderer/hooks/useSubtitles.ts](renderer/hooks/useSubtitles.ts)
- [renderer/hooks/useVideoPlayer.ts](renderer/hooks/useVideoPlayer.ts)
- [renderer/lib/proofreadUtils.ts](renderer/lib/proofreadUtils.ts)
- [renderer/pages/[locale]/proofread.tsx](renderer/pages/[locale]/proofread.tsx)
- [renderer/public/locales/en/home.json](renderer/public/locales/en/home.json)
- [renderer/public/locales/zh/home.json](renderer/public/locales/zh/home.json)
- [scripts/e2e/proofread-context-glossary.mjs](scripts/e2e/proofread-context-glossary.mjs)
- [scripts/e2e/quality-review-media.mjs](scripts/e2e/quality-review-media.mjs)
- [scripts/test-proofread-speakers.ts](scripts/test-proofread-speakers.ts)
- [types/proofread.ts](types/proofread.ts)
- [types/proofreadData.ts](types/proofreadData.ts)

</details>



### Purpose and Scope

The Proofreading Workbench provides an integrated environment for human-in-the-loop verification, correction, and enhancement of generated subtitles and transcriptions. It combines a virtualized subtitle editor, synchronized media playback with a custom `media://` protocol [renderer/components/subtitle/VideoPlayer.tsx:109](), audio waveform visualization, command-pattern undo-redo history [renderer/hooks/useSubtitleHistory.ts:1-5]() with minimal range-diff memory overhead, proofread sidecar synchronization (`.smartsub-proofread`) [main/helpers/proofreadData.ts:88](), quality diagnostics, and inline AI tools.

Sources: `renderer/components/proofread/ProofreadEditor.tsx:1-1098` [renderer/components/proofread/ProofreadEditor.tsx](), `renderer/hooks/useStandaloneSubtitles.ts:1-198` [renderer/hooks/useStandaloneSubtitles.ts]().

---

## 1. Workbench Architecture and State Orchestration

The workbench entry point is `ProofreadEditor`, which aggregates configuration parameters from file inputs and instantiates domain-specific hooks and view components [renderer/components/proofread/ProofreadEditor.tsx:81-167](). It coordinates standalone subtitle state [renderer/hooks/useStandaloneSubtitles.ts:102](), video playback synchronization [renderer/hooks/useVideoPlayer.ts:32](), quality review inspection [renderer/hooks/useQualityReview.ts](), and inline AI prompt interactions [renderer/hooks/useInlineAi.ts]().

```mermaid
graph TD
    PE["ProofreadEditor"] --> US["useStandaloneSubtitles"]
    PE --> UV["useVideoPlayer"]
    PE --> UQ["useQualityReview"]
    PE --> UAI["useInlineAi"]
    US --> SL["SubtitleList"]
    US --> ST["SubtitleEditToolbar"]
    UV --> VP["VideoPlayer"]
    UV --> WT["WaveformTimeline"]
    UQ --> QRP["QualityReviewPanel"]
    UAI --> IAT["InlineAiToolbar"]

    style PE fill:#fff,stroke:#333,stroke-width:2px
    style US fill:#fff,stroke:#333,stroke-width:2px
    style UV fill:#fff,stroke:#333,stroke-width:2px
    style SL fill:#fff,stroke:#333,stroke-width:2px
    style VP fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 1: Proofreading Workbench Component and Hook Topology bridging natural concepts to React entities.*

Sources: `renderer/components/proofread/ProofreadEditor.tsx:81-189` [renderer/components/proofread/ProofreadEditor.tsx]().

---

## 2. Substate Management and Undo-Redo History

Subtitle editing operations are managed by `useStandaloneSubtitles`, which handles local dirty tracking, draft recovery, and persistence to proofread sidecars [renderer/hooks/useStandaloneSubtitles.ts:102-198](). 

Undo-redo capabilities are powered by `useSubtitleHistory`, implementing a command pattern based on contiguous range diffs (`computeRangeDiff`) rather than full array snapshots [renderer/hooks/useSubtitleHistory.ts:1-96](). This reduces memory consumption from $O(n \times \text{history})$ to $O(\text{modified rows} \times \text{history})$ [renderer/hooks/useSubtitleHistory.ts:1-5]().

```mermaid
graph LR
    SubBefore["Subtitles Before"] --> Compute["computeRangeDiff"]
    SubAfter["Subtitles After"] --> Compute
    Compute --> RC["RangeCommand (start, removed, inserted)"]
    RC --> Push["useSubtitleHistory.push()"]
    Push --> Stack["Commands Ref Stack"]

    style Compute fill:#fff,stroke:#333,stroke-width:2px
    style RC fill:#fff,stroke:#333,stroke-width:2px
    style Stack fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 2: Range-diff command generation data flow in `useSubtitleHistory`.*

Sources: `renderer/hooks/useSubtitleHistory.ts:1-123` [renderer/hooks/useSubtitleHistory.ts](), `renderer/hooks/useStandaloneSubtitles.ts:102-198` [renderer/hooks/useStandaloneSubtitles.ts]().

---

## 3. Virtualized Subtitle Rendering and Editing

Large subtitle documents are rendered efficiently using `@tanstack/react-virtual` inside `SubtitleList` [renderer/components/subtitle/SubtitleList.tsx:1-14](). Rows support both a compact preview mode and an expanded active editing mode containing textareas for source and target content, inline time editing via `TimeRangeEditor`, speaker assignments, and inline AI review cards [renderer/components/subtitle/SubtitleList.tsx:204-234]().

```mermaid
graph TD
    SL["SubtitleList"] --> UVirt["useVirtualizer (@tanstack/react-virtual)"]
    UVirt --> VirtualItems["Virtual Items Window"]
    VirtualItems --> Row["SubtitleRow (memoized)"]
    Row --> TRE["TimeRangeEditor"]
    Row --> SCC["SpeakerCueControl"]
    Row --> IAR["InlineAiReview"]

    style SL fill:#fff,stroke:#333,stroke-width:2px
    style UVirt fill:#fff,stroke:#333,stroke-width:2px
    style Row fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 3: Virtualization and row-level component hierarchy.*

Sources: `renderer/components/subtitle/SubtitleList.tsx:1-234` [renderer/components/subtitle/SubtitleList.tsx]().

---

## 4. Media Integration: Video Player and Waveform Timeline

Media playback is handled by `VideoPlayer` wrapping `ReactPlayer`, configured with a custom `media://` URI scheme to safely stream local media files across the Electron IPC security boundary [renderer/components/subtitle/VideoPlayer.tsx:107-109](). 

Active subtitle tracking is optimized using binary search (`findSubtitleIndexAtTime`) to locate cues by playback timestamp without linear scans on every progress tick [renderer/hooks/useVideoPlayer.ts:13-30]().

```mermaid
sequenceDiagram
    participant VP as VideoPlayer
    participant HVP as useVideoPlayer
    participant SL as SubtitleList

    VP->>HVP: handleProgress({ playedSeconds })
    HVP->>HVP: findSubtitleIndexAtTime(mergedSubtitles, currentTime)
    HVP->>PE: setCurrentSubtitleIndex(index)
    PE->>SL: Scroll and highlight active cue
```
*Sequence 1: Playback progress synchronization loop.*

Sources: `renderer/hooks/useVideoPlayer.ts:1-67` [renderer/hooks/useVideoPlayer.ts](), `renderer/components/subtitle/VideoPlayer.tsx:1-125` [renderer/components/subtitle/VideoPlayer.tsx]().

---

## 5. Proofread Sidecar Data and Persistence

Proofread state—including metadata, speaker rosters, subtitle cues, and quality review warnings—is stored in a versioned JSON sidecar (`ProofreadDataFileV2`) located under `.smartsub-proofread` [main/helpers/proofreadData.ts:88](), [types/proofreadData.ts:77-84]().

| Field / Structure | Type | Description |
| :--- | :--- | :--- |
| `version` | `number` | Schema version (`2`) [types/proofreadData.ts:17]() |
| `meta` | `ProofreadDataMeta` | File paths, languages, and layout configuration [types/proofreadData.ts:39-51]() |
| `speakers` | `SpeakerInfo[]` | Stable IDs, display names, colors, and auto-naming flags [types/proofreadData.ts:30-37]() |
| `cues` | `ProofreadDataCue[]` | Array of subtitle items with timings, text, status, and speaker IDs [types/proofreadData.ts:53-69]() |

Sources: `main/helpers/proofreadData.ts:1-89` [main/helpers/proofreadData.ts](), `types/proofreadData.ts:1-84` [types/proofreadData.ts]().

---

## 6. Quality Review and Inline AI Tooling

Quality diagnostics check for reading speed violations, line length bounds, and missed speech segments [renderer/public/locales/zh/home.json:28-32](). The `useInlineAi` hook manages batch and single-cue prompt execution (such as polishing text or shortening sentences) through configured translation providers, comparing before and proposed text side-by-side in `InlineAiReview` [renderer/components/subtitle/SubtitleList.tsx:45]().

Sources: `renderer/public/locales/zh/home.json:28-84` [renderer/public/locales/zh/home.json](), `renderer/components/subtitle/SubtitleList.tsx:45-52` [renderer/components/subtitle/SubtitleList.tsx]().

---

# Page: Dubbing Workbench and TTS

# Dubbing Workbench and TTS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/features/tts-dubbing.md](docs/docs/features/tts-dubbing.md)
- [extraResources/sherpa/worker/tts-config.js](extraResources/sherpa/worker/tts-config.js)
- [extraResources/sherpa/worker/tts-worker.js](extraResources/sherpa/worker/tts-worker.js)
- [main/helpers/dubbing/speakerMetadata.ts](main/helpers/dubbing/speakerMetadata.ts)
- [main/helpers/sherpaOnnx/ttsRuntime.ts](main/helpers/sherpaOnnx/ttsRuntime.ts)
- [main/helpers/ttsModelCatalog.ts](main/helpers/ttsModelCatalog.ts)
- [main/helpers/ttsModelDownloader.ts](main/helpers/ttsModelDownloader.ts)
- [main/helpers/ttsProviderManager.ts](main/helpers/ttsProviderManager.ts)
- [main/service/tts/edge.ts](main/service/tts/edge.ts)
- [main/service/tts/index.ts](main/service/tts/index.ts)
- [main/service/tts/openaiCompatible.ts](main/service/tts/openaiCompatible.ts)
- [main/service/tts/testConnection.ts](main/service/tts/testConnection.ts)
- [main/service/tts/types.ts](main/service/tts/types.ts)
- [renderer/components/dubbing/DubbingActionBar.tsx](renderer/components/dubbing/DubbingActionBar.tsx)
- [renderer/components/dubbing/DubbingConfigPanel.tsx](renderer/components/dubbing/DubbingConfigPanel.tsx)
- [renderer/components/dubbing/DubbingCueList.tsx](renderer/components/dubbing/DubbingCueList.tsx)
- [renderer/components/dubbing/DubbingFileBar.tsx](renderer/components/dubbing/DubbingFileBar.tsx)
- [renderer/components/dubbing/DubbingPanel.tsx](renderer/components/dubbing/DubbingPanel.tsx)
- [renderer/components/dubbing/DubbingSpeakerVoices.tsx](renderer/components/dubbing/DubbingSpeakerVoices.tsx)
- [renderer/components/tts/TtsProviderPanel.tsx](renderer/components/tts/TtsProviderPanel.tsx)
- [renderer/hooks/useDubbing.ts](renderer/hooks/useDubbing.ts)
- [renderer/pages/[locale]/dubbing.tsx](renderer/pages/[locale]/dubbing.tsx)
- [renderer/public/locales/en/dubbing.json](renderer/public/locales/en/dubbing.json)
- [renderer/public/locales/zh/dubbing.json](renderer/public/locales/zh/dubbing.json)
- [scripts/dubbing/speed-curve.mjs](scripts/dubbing/speed-curve.mjs)
- [scripts/voice-clone/utility-smoke-main.js](scripts/voice-clone/utility-smoke-main.js)
- [types/ttsProvider.ts](types/ttsProvider.ts)

</details>



## Purpose and Scope
This page covers the technical implementation of the SmartSub (妙幕) Dubbing Workbench and Text-to-Speech (TTS) infrastructure. It details the renderer-side state management (`useDubbing`), the UI workspace components (`DubbingPanel`, `DubbingCueList`, `DubbingConfigPanel`, `DubbingSpeakerVoices`), the cloud/online TTS provider adapter architecture (`types/ttsProvider.ts`, `main/service/tts/`), and the local multi-process sherpa-onnx TTS runtime (`main/helpers/sherpaOnnx/ttsRuntime.ts`, `extraResources/sherpa/worker/tts-worker.js`).

Sources:
- `renderer/hooks/useDubbing.ts:1-2208` [renderer/hooks/useDubbing.ts]()
- `renderer/components/dubbing/DubbingPanel.tsx:1-727` [renderer/components/dubbing/DubbingPanel.tsx]()
- `types/ttsProvider.ts:1-942` [types/ttsProvider.ts]()
- `main/helpers/sherpaOnnx/ttsRuntime.ts:1-272` [main/helpers/sherpaOnnx/ttsRuntime.ts]()

---

## Workbench Architecture and State Flow
The dubbing workspace is structured around a single-state hook (`useDubbing`) located in `renderer/hooks/useDubbing.ts` [renderer/hooks/useDubbing.ts:1-4]() which unifies subtitle files, video tracks, session persistence, engine configuration, per-cue synthesis state, progress tracking, and export workflows.

The page container is instantiated at `renderer/pages/[locale]/dubbing.tsx` [renderer/pages/[locale]/dubbing.tsx:11-47](), which parses URL query parameters (`subtitle`, `video`, `session`, `workItem`, `gateProject`, `gateFile`) and mounts the `DubbingPanel` component [renderer/components/dubbing/DubbingPanel.tsx:64-72]().

```mermaid
graph TD
  A["DubbingPage:[renderer/pages/[locale]/dubbing.tsx]()"] --> B["DubbingPanel:[renderer/components/dubbing/DubbingPanel.tsx]()"]
  B --> C["useDubbing:[renderer/hooks/useDubbing.ts]()"]
  B --> D["DubbingConfigPanel:[renderer/components/dubbing/DubbingConfigPanel.tsx]()"]
  B --> E["DubbingCueList:[renderer/components/dubbing/DubbingCueList.tsx]()"]
  B --> F["DubbingActionBar:[renderer/components/dubbing/DubbingActionBar.tsx]()"]
  C --> G["useDubbingCueDrafts:[renderer/hooks/useDubbing.ts]()"]
  C --> H["useVoicePreview:[renderer/hooks/useVoicePreview.ts]()"]
```

Sources:
- `renderer/hooks/useDubbing.ts:1-78` [renderer/hooks/useDubbing.ts]()
- `renderer/pages/[locale]/dubbing.tsx:11-47` [renderer/pages/[locale]/dubbing.tsx]()
- `renderer/components/dubbing/DubbingPanel.tsx:64-84` [renderer/components/dubbing/DubbingPanel.tsx]()

---

## TTS Provider Ecosystem and Routing
SmartSub supports both cloud-based online TTS services and offline local engines. Service definitions, configuration schemas, capabilities, and request limits are declared in `types/ttsProvider.ts` [types/ttsProvider.ts:1-112]().

Supported provider types include:
- `openaiCompatible`: Generic endpoints supporting `/audio/speech` (e.g., OpenAI, SiliconFlow) [types/ttsProvider.ts:91-180]()
- `edge`: Reverse-engineered Microsoft Edge TTS browser endpoints (marked as unstable/free trial) [types/ttsProvider.ts:92-227]()
- `azureSpeech`: Official Microsoft Azure Speech Service (700+ voices, SSML prosody rate support) [types/ttsProvider.ts:93]()
- `elevenlabs`: ElevenLabs multilingual and cloning APIs [types/ttsProvider.ts:94]()
- `volcengine`: Volcengine / Doubao TTS [types/ttsProvider.ts:95]()

### Single Segment Request Contract
All engines—whether local worker utilities or cloud providers—adhere to the unified `TtsSegmentRequest` contract defined in `types/ttsProvider.ts` [types/ttsProvider.ts:36-50](), outputting 16-bit PCM WAV files to `outWavPath` for alignment and measurement.

```mermaid
graph TD
  A["DubbingWorkflow:[renderer/hooks/useDubbing.ts]()"] --> B["TtsServiceDispatcher:[main/service/tts/index.ts]()"]
  B --> C["OpenAICompatible:[main/service/tts/openaiCompatible.ts]()"]
  B --> D["EdgeTts:[main/service/tts/edge.ts]()"]
  B --> E["SherpaLocalRuntime:[main/helpers/sherpaOnnx/ttsRuntime.ts]()"]
  C --> F["OutputFile:outWavPath"]
  D --> F
  E --> F
```

Sources:
- `types/ttsProvider.ts:1-180` [types/ttsProvider.ts]()
- `renderer/hooks/useDubbing.ts:1-50` [renderer/hooks/useDubbing.ts]()

---

## Local Sherpa TTS Runtime and Worker Architecture
Local offline synthesis (Kokoro, VITS, ZipVoice clone) is handled by an independent process pool managed via `SherpaTtsRuntime` in `main/helpers/sherpaOnnx/ttsRuntime.ts` [main/helpers/sherpaOnnx/ttsRuntime.ts:73-85]().

To protect the Electron main process from native crashes during `dlopen` or ONNX runtime failures (such as `SIGTRAP` on heavy memory allocations), local TTS execution is delegated to isolated Electron `utilityProcess` instances running `extraResources/sherpa/worker/tts-worker.js` [main/helpers/sherpaOnnx/ttsRuntime.ts:65-72, 122-134]().

```mermaid
graph TD
  A["SherpaTtsRuntime:[main/helpers/sherpaOnnx/ttsRuntime.ts]()"] --> B["UtilityProcessPool:TTS_POOL_MAX=3"]
  B --> C["TtsWorker1:[extraResources/sherpa/worker/tts-worker.js]()"]
  B --> D["TtsWorker2:[extraResources/sherpa/worker/tts-worker.js]()"]
  C --> E["OfflineTtsInstance:sherpa.OfflineTts"]
  D --> E
```

Sources:
- `main/helpers/sherpaOnnx/ttsRuntime.ts:1-272` [main/helpers/sherpaOnnx/ttsRuntime.ts]()
- `extraResources/sherpa/worker/tts-worker.js:1-223` [extraResources/sherpa/worker/tts-worker.js]()

---

## Speaker Management and Voice Assignment
The `DubbingSpeakerVoices` component allows users to assign distinct voices to individual speakers identified during diarization or translation manuscripts [renderer/components/dubbing/DubbingSpeakerVoices.tsx:1-50]().

Metadata helpers in `main/helpers/dubbing/speakerMetadata.ts` manage speaker roster mapping, fallback resolution to global voices, and conflict detection when speaker clusters merge or change [renderer/hooks/useDubbing.ts:33-41]().

Sources:
- `renderer/components/dubbing/DubbingSpeakerVoices.tsx:1-40` [renderer/components/dubbing/DubbingSpeakerVoices.tsx]()
- `renderer/hooks/useDubbing.ts:25-50` [renderer/hooks/useDubbing.ts]()

---

# Page: Voice Cloning

# Voice Cloning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/helpers/ipcVoiceCloneHandlers.ts](main/helpers/ipcVoiceCloneHandlers.ts)
- [main/helpers/voiceClone/referenceTranscribeUtils.ts](main/helpers/voiceClone/referenceTranscribeUtils.ts)
- [main/helpers/voiceClone/referenceTranscriber.ts](main/helpers/voiceClone/referenceTranscriber.ts)
- [main/service/tts/elevenlabsVoiceClone.ts](main/service/tts/elevenlabsVoiceClone.ts)
- [main/service/tts/elevenlabsVoiceCloneUtils.ts](main/service/tts/elevenlabsVoiceCloneUtils.ts)
- [openspec/changes/archive/2026-07-09-voice-clone-usability-pack/.openspec.yaml](openspec/changes/archive/2026-07-09-voice-clone-usability-pack/.openspec.yaml)
- [openspec/changes/archive/2026-07-09-voice-clone-usability-pack/proposal.md](openspec/changes/archive/2026-07-09-voice-clone-usability-pack/proposal.md)
- [openspec/changes/archive/2026-07-09-voice-clone-usability-pack/specs/tts-local-engine/spec.md](openspec/changes/archive/2026-07-09-voice-clone-usability-pack/specs/tts-local-engine/spec.md)
- [openspec/changes/archive/2026-07-09-voice-clone-usability-pack/specs/voice-clone/spec.md](openspec/changes/archive/2026-07-09-voice-clone-usability-pack/specs/voice-clone/spec.md)
- [openspec/changes/archive/2026-07-09-voice-clone-usability-pack/tasks.md](openspec/changes/archive/2026-07-09-voice-clone-usability-pack/tasks.md)
- [openspec/changes/archive/2026-07-29-expand-clone-ref-asr-cascade/.openspec.yaml](openspec/changes/archive/2026-07-29-expand-clone-ref-asr-cascade/.openspec.yaml)
- [openspec/changes/archive/2026-07-29-expand-clone-ref-asr-cascade/design.md](openspec/changes/archive/2026-07-29-expand-clone-ref-asr-cascade/design.md)
- [openspec/changes/archive/2026-07-29-expand-clone-ref-asr-cascade/proposal.md](openspec/changes/archive/2026-07-29-expand-clone-ref-asr-cascade/proposal.md)
- [openspec/changes/archive/2026-07-29-expand-clone-ref-asr-cascade/specs/voice-clone/spec.md](openspec/changes/archive/2026-07-29-expand-clone-ref-asr-cascade/specs/voice-clone/spec.md)
- [openspec/changes/archive/2026-07-29-expand-clone-ref-asr-cascade/tasks.md](openspec/changes/archive/2026-07-29-expand-clone-ref-asr-cascade/tasks.md)
- [openspec/specs/tts-local-engine/spec.md](openspec/specs/tts-local-engine/spec.md)
- [openspec/specs/voice-clone/spec.md](openspec/specs/voice-clone/spec.md)
- [renderer/components/tts/ClonedVoicePanel.tsx](renderer/components/tts/ClonedVoicePanel.tsx)
- [renderer/components/tts/TtsServicesTab.tsx](renderer/components/tts/TtsServicesTab.tsx)
- [renderer/components/voiceClone/CloneVoiceWizard.tsx](renderer/components/voiceClone/CloneVoiceWizard.tsx)
- [renderer/hooks/useClonedVoices.ts](renderer/hooks/useClonedVoices.ts)
- [renderer/public/locales/en/voiceClone.json](renderer/public/locales/en/voiceClone.json)
- [renderer/public/locales/zh/voiceClone.json](renderer/public/locales/zh/voiceClone.json)
- [scripts/voice-clone/test-voice-clone-units.ts](scripts/voice-clone/test-voice-clone-units.ts)
- [types/voiceClone.ts](types/voiceClone.ts)

</details>



## Purpose and Scope
This page details the technical implementation of SmartSub's **Voice Cloning** subsystem (section 7.3). It covers the four-step clone wizard (`CloneVoiceWizard.tsx`), the reference audio quality inspection pipeline (`referenceAudio.ts`), the transcription fallback cascade (`referenceTranscriber.ts`), multi-engine integrations (Local ZipVoice, Volcengine, and ElevenLabs), and cloned voice lifecycle management (`ClonedVoicePanel.tsx`, `voiceCloneManager.ts`, and `ipcVoiceCloneHandlers.ts`).

---

## 1. Clone Voice Wizard Architecture & Multi-Step Flow

The voice creation interface is built as a four-step modal wizard (`CloneVoiceWizard.tsx`) managed through the `voiceClone:` IPC namespace (`ipcVoiceCloneHandlers.ts`). 

```mermaid
graph TD
    subgraph Natural Language Space
        A["Step 1: Choose Source"] --> B["Step 2: Segment & Quality Check"]
        B --> C["Step 3: Reference Text (Local Engine Only)"]
        C --> D["Step 4: Naming & Engine Authorization"]
    end

    subgraph Code Entity Space
        A -->|Invoke| E["ipcMain.handle('voiceClone:pickSource')<br/>main/helpers/ipcVoiceCloneHandlers.ts"]
        B -->|Analyze| F["analyzeCloneSource()<br/>main/helpers/voiceClone/cloneAudioPipeline.ts"]
        C -->|Transcribe| G["transcribeReferenceRange()<br/>main/helpers/voiceClone/referenceTranscriber.ts"]
        D -->|Save & Train| H["saveClonedVoice() / trainVolcCloneVoice()<br/>main/helpers/voiceClone/voiceCloneManager.ts"]
    end

    Sources: renderer/components/voiceClone/CloneVoiceWizard.tsx, main/helpers/ipcVoiceCloneHandlers.ts
```

### Wizard Step Breakdown
1. **Step 1 (Source)**: Users can select local audio/video files via file dialog, import from recent work items (`collectRecent`), or record via the microphone component (`MicRecorder`). Supported formats include mp3, wav, m4a, mp4, mkv, etc. [`renderer/components/voiceClone/CloneVoiceWizard.tsx:87-130`]()
2. **Step 2 (Segment & Inspection)**: Displays energy waveforms and high-level quality metrics. When subtitle data is present, users can click a subtitle cue to automatically absorb neighboring cues up to the engine's ideal duration limit (`absorbCuesFrom`). [`types/voiceClone.ts:196-238`]()
3. **Step 3 (Reference Text)**: Applies only to local engines (e.g., `zipvoice`). It prefills text from subtitles, triggers the transcription cascade, or accepts manual input. [`renderer/components/voiceClone/CloneVoiceWizard.tsx:174-182`]()
4. **Step 4 (Save & Authorize)**: Requires mandatory legal authorization check, handles engine-specific configurations (such as Volcengine `speakerId` or ElevenLabs server-side noise removal), and triggers sample synthesis. [`renderer/components/voiceClone/CloneVoiceWizard.tsx:183-188`]()

Sources: renderer/components/voiceClone/CloneVoiceWizard.tsx, main/helpers/ipcVoiceCloneHandlers.ts, types/voiceClone.ts

---

## 2. Reference Audio Processing and Quality Inspection Pipeline

The reference audio validation pipeline is structured around three core phases: **analyze**, **inspect**, and **prepare**. Logic is structured as pure functions verified by unit tests (`scripts/voice-clone/test-voice-clone-units.ts`).

```mermaid
graph TD
    subgraph Natural Language Space
        L1["Raw Media Input"] --> L2["Phase 1: Analyze Frames & VAD"]
        L2 --> L3["Phase 2: Real-time Quality Inspection"]
        L3 --> L4["Phase 3: Prepare Final Reference WAV"]
    end

    subgraph Code Entity Space
        L1 --> E1["analyzeSampleFrames()<br/>main/helpers/voiceClone/referenceAudio.ts"]
        L2 --> E2["buildQualityReport()<br/>main/helpers/voiceClone/referenceAudio.ts"]
        L3 --> E3["prepareCloneReference()<br/>main/helpers/voiceClone/cloneAudioPipeline.ts"]
    end

    Sources: scripts/voice-clone/test-voice-clone-units.ts, types/voiceClone.ts
```

### Quality Metrics and Severity Levels
The quality report (`VoiceQualityReport`) computes duration, speech ratio, RMS level, peak level, clipping ratio, and estimated SNR (`estimateSnrDb`). Issues are categorized into three severities:
- `error`: Blocks progression (e.g., missing speech or effective speech < 3 seconds). [`openspec/specs/voice-clone/spec.md:32-36`]()
- `warning`: Warns users but permits creation (e.g., low SNR, clipping, low speech ratio). [`openspec/specs/voice-clone/spec.md:37-41`]()
- `info`: Handled automatically (e.g., low volume gain, silence compression). [`openspec/specs/voice-clone/spec.md:43-46`]()

| Engine | Min Speech Duration (`minSpeechMs`) | Ideal Range (`idealMinMs` - `idealMaxMs`) | Hard Upper Limit (`maxMs`) |
| :--- | :--- | :--- | :--- |
| **ZipVoice** | 3,000 ms | 5,000 – 8,000 ms | 10,000 ms |
| **Volcengine** | 5,000 ms | 10,000 – 25,000 ms | 30,000 ms |
| **ElevenLabs** | 5,000 ms | 30,000 – 120,000 ms | 180,000 ms |

Sources: scripts/voice-clone/test-voice-clone-units.ts, types/voiceClone.ts, openspec/specs/voice-clone/spec.md

---

## 3. Reference Audio Transcription Cascade

When reference text is needed for local cloning engines, SmartSub executes a prioritized transcription cascade (`referenceTranscriber.ts`) to convert the selected audio range to text without initiating a full pipeline run.

```mermaid
graph TD
    subgraph Natural Language Space
        S["Start Transcription"] --> T1["1. Local FunASR / SenseVoice"]
        T1 -->|Not Ready| T2["2. Local faster-whisper"]
        T2 -->|Not Ready| T3["3. Local whisper.cpp"]
        T3 -->|Not Ready| T4["4. Configured Cloud ASR"]
        T4 -->|Unavailable| T5["5. Fallback: Manual Input"]
    end

    subgraph Code Entity Space
        S --> C1["transcribeReferenceRange()<br/>main/helpers/voiceClone/referenceTranscriber.ts"]
    end

    Sources: main/helpers/voiceClone/referenceTranscriber.ts, openspec/specs/voice-clone/spec.md
```

The cascade attempts each engine sequentially. If local engines fail or are not installed, it falls back to cloud providers or prompts the user for manual typing.

Sources: main/helpers/voiceClone/referenceTranscriber.ts, openspec/specs/voice-clone/spec.md

---

## 4. Multi-Engine Implementation: Local ZipVoice, Volcengine, and ElevenLabs

SmartSub coordinates three distinct voice cloning backends through shared interfaces:

1. **Local ZipVoice (`zipvoice`)**: Uses the `zipvoice-distill-zh-en` local model. Zero-shot cloning requires both reference audio and exact reference text. Supports local GTCRN noise reduction and quality steps (`numSteps` 4 or 8). [`openspec/specs/tts-local-engine/spec.md:54-101`]()
2. **Volcengine Clone 2.0 (`volcengine`)**: Uploads reference audio to ByteDance's open speech endpoint (`volcengineVoiceClone.ts`) using API keys and training credentials (`X-Api-App-Key` and `X-Api-Access-Token`). It polls training statuses (`POST /api/v3/tts/voice_clone`) with non-blocking timeouts. [`openspec/specs/voice-clone/spec.md:171-182`]()
3. **ElevenLabs Instant Clone (`elevenlabs`)**: Communicates with ElevenLabs via multipart form uploads (`addElevenVoice` in `elevenlabsVoiceClone.ts`), returning an instant `voice_id` without polling. [`main/service/tts/elevenlabsVoiceClone.ts:45-83`]()

```mermaid
graph TD
    subgraph Natural Language Space
        Req["Clone Synthesis Request"] --> EngineSelect{Engine Type?}
        EngineSelect -->|zipvoice| Local["Local inference via sherpa-onnx"]
        EngineSelect -->|volcengine| Volc["Cloud training & poll status"]
        EngineSelect -->|elevenlabs| Eleven["Instant IVC upload"]
    end

    subgraph Code Entity Space
        Local --> E1["synthesizeSampleFor()<br/>main/helpers/ipcVoiceCloneHandlers.ts"]
        Volc --> E2["trainVolcCloneVoice()<br/>main/service/tts/volcengineVoiceClone.ts"]
        Eleven --> E3["addElevenVoice()<br/>main/service/tts/elevenlabsVoiceClone.ts"]
    end

    Sources: main/helpers/ipcVoiceCloneHandlers.ts, main/service/tts/elevenlabsVoiceClone.ts, openspec/specs/voice-clone/spec.md
```

Sources: main/helpers/ipcVoiceCloneHandlers.ts, main/service/tts/elevenlabsVoiceClone.ts, openspec/specs/tts-local-engine/spec.md, openspec/specs/voice-clone/spec.md

---

## 5. Cloned Voice Management, Persistence, and State Handling

Cloned voices are stored in a dedicated electron-store key (`clonedVoices`), while raw assets (such as `ref.wav` and `sample.wav`) reside in isolated directories under `userData/voiceClones/<id>/`.

```mermaid
graph TD
    subgraph Natural Language Space
        U["User Action in Panel"] --> R1["Rename Voice"]
        U --> R2["Regenerate Sample"]
        U --> R3["Export / Import Voice Pack"]
        U --> R4["Delete Voice (Local & Cloud)"]
    end

    subgraph Code Entity Space
        R1 --> F1["renameClonedVoice()<br/>main/helpers/voiceClone/voiceCloneManager.ts"]
        R2 --> F2["previewVoice()<br/>main/helpers/dubbing/dubbingProcessor.ts"]
        R3 --> F3["buildSvoicePackage() / parseSvoicePackage()<br/>types/voiceClone.ts"]
        R4 --> F4["removeClonedVoice()<br/>main/helpers/voiceClone/voiceCloneManager.ts"]
    end

    Sources: renderer/components/tts/ClonedVoicePanel.tsx, types/voiceClone.ts
```

### Management Panel Interface
The `ClonedVoicePanel` component provides granular controls for existing voices:
- Playback controls for preview samples and reference audio.
- Display of quality reports, SNR estimates, and remaining Volcengine training quotas.
- Deletion logic that safely removes local folders and offers optional synchronization to delete remote ElevenLabs cloud slots. [`renderer/components/tts/ClonedVoicePanel.tsx:71-152`]()

Sources: renderer/components/tts/ClonedVoicePanel.tsx, types/voiceClone.ts

---

# Page: Toolbox, Subtitle Merge and Video Download

# Toolbox, Subtitle Merge and Video Download

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/features/toolbox.md](docs/docs/features/toolbox.md)
- [docs/docs/intro/introduction.md](docs/docs/intro/introduction.md)
- [main/helpers/ipcSubtitleMergeHandlers.ts](main/helpers/ipcSubtitleMergeHandlers.ts)
- [main/helpers/ipcVideoDownloadHandlers.ts](main/helpers/ipcVideoDownloadHandlers.ts)
- [main/helpers/subtitleMerger.ts](main/helpers/subtitleMerger.ts)
- [main/helpers/toolbox/audioExtractor.ts](main/helpers/toolbox/audioExtractor.ts)
- [main/helpers/toolbox/bilingualSubtitles.ts](main/helpers/toolbox/bilingualSubtitles.ts)
- [main/helpers/toolbox/embeddedSubtitleExtractor.ts](main/helpers/toolbox/embeddedSubtitleExtractor.ts)
- [main/helpers/toolbox/encodingDetector.ts](main/helpers/toolbox/encodingDetector.ts)
- [main/helpers/toolbox/ipcToolboxHandlers.ts](main/helpers/toolbox/ipcToolboxHandlers.ts)
- [main/helpers/toolbox/subtitleConverter.ts](main/helpers/toolbox/subtitleConverter.ts)
- [main/helpers/toolbox/subtitleSync.ts](main/helpers/toolbox/subtitleSync.ts)
- [main/helpers/toolbox/videoCompressor.ts](main/helpers/toolbox/videoCompressor.ts)
- [main/helpers/videoDownload/cookieImport.ts](main/helpers/videoDownload/cookieImport.ts)
- [main/helpers/videoDownload/cookieProfileStore.ts](main/helpers/videoDownload/cookieProfileStore.ts)
- [main/helpers/videoDownload/engineAdapter.ts](main/helpers/videoDownload/engineAdapter.ts)
- [main/helpers/videoDownload/luxAdapter.ts](main/helpers/videoDownload/luxAdapter.ts)
- [main/helpers/videoDownload/parsers.ts](main/helpers/videoDownload/parsers.ts)
- [main/helpers/videoDownload/scheduler.ts](main/helpers/videoDownload/scheduler.ts)
- [main/helpers/videoDownload/ytDlpAdapter.ts](main/helpers/videoDownload/ytDlpAdapter.ts)
- [openspec/changes/archive/2026-07-23-add-downloader-cookie-import/.openspec.yaml](openspec/changes/archive/2026-07-23-add-downloader-cookie-import/.openspec.yaml)
- [openspec/changes/archive/2026-07-23-add-downloader-cookie-import/design.md](openspec/changes/archive/2026-07-23-add-downloader-cookie-import/design.md)
- [openspec/changes/archive/2026-07-23-add-downloader-cookie-import/proposal.md](openspec/changes/archive/2026-07-23-add-downloader-cookie-import/proposal.md)
- [openspec/changes/archive/2026-07-23-add-downloader-cookie-import/specs/downloader-management/spec.md](openspec/changes/archive/2026-07-23-add-downloader-cookie-import/specs/downloader-management/spec.md)
- [openspec/changes/archive/2026-07-23-add-downloader-cookie-import/tasks.md](openspec/changes/archive/2026-07-23-add-downloader-cookie-import/tasks.md)
- [openspec/specs/downloader-management/spec.md](openspec/specs/downloader-management/spec.md)
- [openspec/specs/video-download/spec.md](openspec/specs/video-download/spec.md)
- [renderer/components/download/CookieProfilesDialog.tsx](renderer/components/download/CookieProfilesDialog.tsx)
- [renderer/components/download/DownloadPanel.tsx](renderer/components/download/DownloadPanel.tsx)
- [renderer/components/subtitleMerge/MergeButton.tsx](renderer/components/subtitleMerge/MergeButton.tsx)
- [renderer/components/subtitleMerge/SubtitleMergePanel.tsx](renderer/components/subtitleMerge/SubtitleMergePanel.tsx)
- [renderer/components/subtitleMerge/hooks/useSubtitleMerge.ts](renderer/components/subtitleMerge/hooks/useSubtitleMerge.ts)
- [renderer/public/locales/en/download.json](renderer/public/locales/en/download.json)
- [renderer/public/locales/en/subtitleMerge.json](renderer/public/locales/en/subtitleMerge.json)
- [renderer/public/locales/zh/download.json](renderer/public/locales/zh/download.json)
- [renderer/public/locales/zh/subtitleMerge.json](renderer/public/locales/zh/subtitleMerge.json)
- [scripts/test-video-download.ts](scripts/test-video-download.ts)
- [types/download.ts](types/download.ts)
- [types/subtitleMerge.ts](types/subtitleMerge.ts)

</details>



This page documents the technical implementation of the SmartSub (妙幕) utilities workbench (`7.4`), covering standalone **Toolbox utilities** (embedded subtitle extraction, format conversion, timeline synchronization, and video compression), the **Subtitle Merge and Burn-In panel** (soft/hard multiplexing, ASS styling, and queue integration), and the **Video Downloader** subsystem powered by `yt-dlp` and `lux` with site cookie profile management.

---

## 1. Toolbox Utilities

The standalone toolbox subsystem provides direct manipulation tools for media and subtitle files without forcing users through the full ASR-to-compose pipeline. It resides under `main/helpers/toolbox/`.

### Core Modules
* **Embedded Subtitle Extraction (`embeddedSubtitleExtractor.ts`)**: Probes media containers using `ffprobe` to locate embedded text or bitmap subtitle streams (`mov_text`, `srt`, `ass`, `subrip`), and extracts them into standalone `.srt` or `.vtt` sidecars using FFmpeg stream mapping (`-map 0:s:`).
* **Subtitle Format Conversion (`subtitleConverter.ts`)**: Parses and serializes subtitle ASTs across multiple formats, supporting bidirectional translation between SRT, VTT, ASS, LRC, and JSON cue blocks.
* **Timeline Synchronization (`subtitleSync.ts`)**: Implements time-shifting, stretch/compression scaling coefficients, and reference audio cross-correlation alignment to fix offset drift across entire subtitle files.
* **Video Compression (`videoCompressor.ts`)**: Wraps FFmpeg hardware/software encoders to re-encode video payloads with target bitrate, resolution scaling, or constant CRF constraints while preserving or re-attaching sidecar streams.

```
Sources: [main/helpers/toolbox/embeddedSubtitleExtractor.ts](), [main/helpers/toolbox/subtitleConverter.ts](), [main/helpers/toolbox/subtitleSync.ts](), [main/helpers/toolbox/videoCompressor.ts]()
```

---

## 2. Subtitle Burn-In and Merge Panel

The subtitle merge subsystem enables soft-muxing (multiplexing streams into an MKV/MP4 container) or hard-muxing (burning stylized text directly into the video frames via libass). It bridges the renderer interface (`SubtitleMergePanel.tsx`) with backend IPC handlers (`main/helpers/ipcSubtitleMergeHandlers.ts`) and the unified compose queue.

### Architecture and Data Flow
When a user triggers a merge or burn-in operation, the renderer sends a `MergeConfig` payload over IPC. The main process handler `setupSubtitleMergeHandlers` translates this configuration into a `ComposeConfig` before enqueueing it into the rendering pipeline `enqueueCompose`.

```mermaid
graph TD
  subgraph "Renderer Process"
    A["SubtitleMergePanel.tsx"] -->|Invoke| B["window.ipc.invoke('subtitleMerge:startMerge', config)"]
  end

  subgraph "Main Process"
    B -->|Calls| C["main/helpers/ipcSubtitleMergeHandlers.ts"]
    C -->|Transforms| D["mergeConfigToComposeConfig()"]
    D -->|Enqueues| E["main/helpers/compose/composeQueue.ts"]
    E -->|Executes| F["main/helpers/subtitleMerger.ts"]
    F -->|Spawns| G["ffmpeg (fluent-ffmpeg)"]
  end

  style A fill:none,stroke:#000,stroke-width:1px
  style C fill:none,stroke:#000,stroke-width:1px
  style D fill:none,stroke:#000,stroke-width:1px
  style E fill:none,stroke:#000,stroke-width:1px
  style F fill:none,stroke:#000,stroke-width:1px
  style G fill:none,stroke:#000,stroke-width:1px
```
> **Figure 1**: Subtitle Merge IPC and Compose Queue Data Flow.

### Style Derivation and ASS Generation
For burn-in tasks utilizing SRT, VTT, or LRC sources, the subsystem generates an Advanced SubStation Alpha (`.ass`) document dynamically using `buildAssForSubtitle` [main/helpers/subtitleMerger.ts:149-204](). It normalizes font family aliases, checks local font availability (`fontResolver.ts`), and resolves embedded font attachments into memory maps.

```typescript
// Example: Converting MergeConfig to ComposeConfig in ipcSubtitleMergeHandlers.ts
function mergeConfigToComposeConfig(
  config: MergeConfig,
  outputPath: string,
): ComposeConfig {
  return {
    videoPath: config.videoPath,
    outputPath,
    subtitle:
      config.outputMode === 'softmux'
        ? { mode: 'soft', subtitlePath: config.subtitlePath }
        : {
            mode: 'hard',
            subtitlePath: config.subtitlePath,
            style: config.style,
            videoQuality: config.videoQuality,
            encoderMode: config.encoderMode,
          },
    audio: config.audioTrack
      ? {
          mode: config.audioTrack.mode,
          trackPath: config.audioTrack.trackPath,
          duckRatio: config.audioTrack.duckRatio,
        }
      : { mode: 'keep' },
  };
}
```

```
Sources: [main/helpers/ipcSubtitleMergeHandlers.ts:51-76](), [main/helpers/subtitleMerger.ts:149-204](), [renderer/components/subtitleMerge/SubtitleMergePanel.tsx]()
```

---

## 3. Video Downloader Engine & Architecture

The video downloader component handles batch URL intake, domain-based engine routing between `yt-dlp` and `lux`, preflight metadata extraction, progress parsing, and downstream task handoffs.

### Engine Routing and Adapters
URLs are processed by `routeEngines` in `types/download.ts`, which evaluates hostname matches against `LUX_PREFERRED_DOMAINS` (such as Douyin, Xigua, Xiaohongshu, and Kuaishou) [types/download.ts:198-237](). YouTube and Bilibili default to `yt-dlp` for superior anonymous 1080p+ stream availability.

```mermaid
graph TD
  A["DownloadPanel.tsx (URL Input)"] -->|Extracts| B["extractUrls() (types/download.ts)"]
  B -->|Routes| C["routeEngines() (types/download.ts)"]
  C -->|Auto / Manual| D{"Selected Engine"}
  D -->|yt-dlp| E["ytDlpAdapter.ts"]
  D -->|lux| F["luxAdapter.ts"]
  E -->|Spawns Binary| G["runProcess() (engineAdapter.ts)"]
  F -->|Spawns Binary| G
  G -->|Parses Output| H["parsers.ts"]
  H -->|Emits Progress| I["scheduler.ts"]
  I -->| IPC Event | J["DownloadPanel.tsx (Progress UI)"]

  style A fill:none,stroke:#000,stroke-width:1px
  style B fill:none,stroke:#000,stroke-width:1px
  style C fill:none,stroke:#000,stroke-width:1px
  style D fill:none,stroke:#000,stroke-width:1px
  style E fill:none,stroke:#000,stroke-width:1px
  style F fill:none,stroke:#000,stroke-width:1px
  style G fill:none,stroke:#000,stroke-width:1px
  style H fill:none,stroke:#000,stroke-width:1px
  style I fill:none,stroke:#000,stroke-width:1px
  style J fill:none,stroke:#000,stroke-width:1px
```
> **Figure 2**: Video Downloader Execution & Routing Pipeline.

### Stream Parsing and Robust Path Restoration
Because Windows console outputs from PyInstaller-frozen binaries (`yt-dlp`) may use ANSI code pages that corrupt non-ASCII filenames, the parser relies on JSON ASCII-escaped path sentinels (`%(filepath)j`) [main/helpers/videoDownload/parsers.ts:78-100]().

* **Progress Parsing**: `parseYtDlpProgressLine` inspects lines prefixed with `SMARTSUB-DL;` to extract percentage, speed, and ETA values [main/helpers/videoDownload/parsers.ts:25-42]().
* **Subtitle Claims**: `claimSubtitleFileNames` pairs downloaded subtitle tracks with media files based on matching filename stems and language codes [main/helpers/videoDownload/parsers.ts:160-185]().

```
Sources: [types/download.ts:170-237](), [main/helpers/videoDownload/engineAdapter.ts](), [main/helpers/videoDownload/ytDlpAdapter.ts](), [main/helpers/videoDownload/parsers.ts:25-185](), [renderer/components/download/DownloadPanel.tsx]()
```

---

## 4. Cookie Profiles & Authenticated Downloads

To download age-restricted or member-only high-resolution videos, SmartSub provides an isolated site cookie profile manager (`cookieProfileStore.ts` and `cookieImport.ts`).

### Import Sources and Isolation
Cookies can be ingested through three distinct mechanisms:
1. **Browser Extraction (`importCookiesFromBrowser`)**: Invokes `yt-dlp --cookies-from-browser` against a supported browser (Chrome, Edge, Firefox, Safari, Brave) into an isolated `0o700` temporary directory, parses the resulting Netscape cookie text, and filters entries by domain before storing them [main/helpers/videoDownload/cookieImport.ts:92-168]().
2. **File Import (`importCookiesFromFile`)**: Reads a pre-exported Netscape format `cookies.txt` file.
3. **Paste Import (`importCookiesFromPaste`)**: Synthesizes Netscape cookie rows from raw `name=value` strings using the profile's primary domain [main/helpers/videoDownload/cookieImport.ts:65-85]().

### Process-Level Isolation via Temporary Cookie Copies
To prevent race conditions where multiple concurrent download processes write back to the same cookie jar, `createCookieTempFile` decrypts and copies profile cookies to a unique session-scoped temporary file (`smartsub-cookies-*.uuid.txt`) with strict `0o600` permissions [main/helpers/videoDownload/engineAdapter.ts:90-109](). These temporary files are cleaned up automatically by `cleanupCookieTempFile` or application-level teardown handlers [main/helpers/videoDownload/engineAdapter.ts:111-135]().

```
Sources: [main/helpers/videoDownload/cookieImport.ts](), [main/helpers/videoDownload/cookieProfileStore.ts](), [main/helpers/videoDownload/engineAdapter.ts:90-135](), [renderer/components/download/CookieProfilesDialog.tsx]()
```

---

# Page: Resources and Provider Management UI

# Resources and Provider Management UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [Changelog/v3.4.0-release-note.md](Changelog/v3.4.0-release-note.md)
- [docs/docs/advanced/custom-prompts.md](docs/docs/advanced/custom-prompts.md)
- [main/helpers/ipcEngineHandlers.ts](main/helpers/ipcEngineHandlers.ts)
- [main/helpers/parameterProcessor.ts](main/helpers/parameterProcessor.ts)
- [main/helpers/pythonRuntime/downloader.ts](main/helpers/pythonRuntime/downloader.ts)
- [main/helpers/pythonRuntime/paths.ts](main/helpers/pythonRuntime/paths.ts)
- [main/helpers/pythonRuntime/runtimeImporter.ts](main/helpers/pythonRuntime/runtimeImporter.ts)
- [renderer/components/CustomParameterEditor.tsx](renderer/components/CustomParameterEditor.tsx)
- [renderer/components/DynamicParameterInput.tsx](renderer/components/DynamicParameterInput.tsx)
- [renderer/components/Models.tsx](renderer/components/Models.tsx)
- [renderer/components/ParameterKvTable.tsx](renderer/components/ParameterKvTable.tsx)
- [renderer/components/ProviderBrandIcon.tsx](renderer/components/ProviderBrandIcon.tsx)
- [renderer/components/ProviderForm.tsx](renderer/components/ProviderForm.tsx)
- [renderer/components/resources/EngineModelTab.tsx](renderer/components/resources/EngineModelTab.tsx)
- [renderer/components/resources/engines/panels/FasterWhisperPanel.tsx](renderer/components/resources/engines/panels/FasterWhisperPanel.tsx)
- [renderer/lib/engineModels.ts](renderer/lib/engineModels.ts)
- [renderer/lib/parameterValueUtils.ts](renderer/lib/parameterValueUtils.ts)
- [renderer/public/images/providers/elevenlabs.svg](renderer/public/images/providers/elevenlabs.svg)
- [renderer/public/images/providers/microsoft-color.svg](renderer/public/images/providers/microsoft-color.svg)
- [renderer/public/images/providers/openai.svg](renderer/public/images/providers/openai.svg)
- [renderer/public/locales/en/parameters.json](renderer/public/locales/en/parameters.json)
- [renderer/public/locales/en/resources.json](renderer/public/locales/en/resources.json)
- [renderer/public/locales/zh/parameters.json](renderer/public/locales/zh/parameters.json)
- [renderer/public/locales/zh/resources.json](renderer/public/locales/zh/resources.json)
- [scripts/test-custom-parameters.cjs](scripts/test-custom-parameters.cjs)
- [types/engine.ts](types/engine.ts)

</details>



## Purpose and Scope
This page documents the technical implementation of the SmartSub Resources and Provider Management UI (`EngineModelTab.tsx`). It covers the master-slave UI layout for local transcription engines, model library catalogs, cloud ASR/translation/TTS providers, dynamic provider forms (`ProviderForm.tsx`), custom parameter editing (`CustomParameterEditor.tsx`), brand icon resolution, and the underlying Electron IPC handlers and Python runtime downloaders (`downloader.ts`, `paths.ts`, `runtimeImporter.ts`).

---

## 1. Master-Slave Navigation and Layout
The Resources view is structured around a master-slave dual-column architecture implemented in `renderer/components/resources/EngineModelTab.tsx`. The left column organizes navigation into local transcription engines and cloud dictation providers, while the right column renders context-specific configuration and runtime management panels.

- **View State Management**: The active view is persisted using `useLocalStorageState` with identifier validation `isEngineViewId` [renderer/components/resources/EngineModelTab.tsx:126-130]().
- **Local Engines**: Includes built-in `whisper.cpp` (`BuiltinPanel.tsx`), `faster-whisper` (`FasterWhisperPanel.tsx`), local sherpa-onnx model families (`SherpaEngineGroupPanel.tsx`), and local CLI tools (`LocalCliPanel.tsx`).
- **Cloud Providers**: Data-driven dynamic list of cloud ASR, translation, and TTS instances managed through `useAsrProviders` [renderer/components/resources/EngineModelTab.tsx:51,164]().

```mermaid
graph TD
  A["EngineModelTab"] --> B["LeftColumnNavigation"]
  A --> C["RightColumnPanels"]
  B --> D["OverviewPanel"]
  B --> E["BuiltinPanel"]
  B --> F["FasterWhisperPanel"]
  B --> G["SherpaEngineGroupPanel"]
  B --> H["CloudProviderPanel"]
  C --> I["RuntimeStatusMonitor"]
  C --> J["DownloadSourcePopover"]
```
*Sources: [renderer/components/resources/EngineModelTab.tsx:34-43,120-177]*

---

## 2. Python Runtime and Engine Management
The `faster-whisper` engine relies on a self-contained Python runtime environment (including an embedded interpreter, `site-packages`, and `main.py`). The download, staging, and lifecycle processes are managed in the main process by `PyEngineDownloader`.

### Key Classes and Functions
- `PyEngineDownloader`: Manages downloads through `MirrorDownloader`, emits progress events over IPC (`py-engine-download-progress`), and handles atomic installation [main/helpers/pythonRuntime/downloader.ts:194-228]().
- **Path Resolution**: `getPyEnginesRoot()` and `getEngineDir()` resolve runtime storage paths under `storageRoot` or `userData` [main/helpers/pythonRuntime/paths.ts:90-100](). Variant switching utilizes parked directories (`getParkedEngineDir()`) for instant swapping [main/helpers/pythonRuntime/paths.ts:144-160]().
- **Compatibility Checks**: `verifyRuntimeCompatibility()` validates staging layouts, binary architectures (Mach-O, ELF, PE), manifest versions, and protocol version boundaries [main/helpers/pythonRuntime/runtimeImporter.ts:175-222]().

```mermaid
graph TD
  A["RendererTriggerDownload"] --> B["ipcEngineHandlers.start-py-engine-download"]
  B --> C["PyEngineDownloader.download"]
  C --> D["MirrorDownloader"]
  D --> E["ExtractToScratchRoot"]
  E --> F["runtimeImporter.normalizeStagingLayout"]
  F --> G["runtimeImporter.verifyRuntimeCompatibility"]
  G --> H["AtomicRenameToEngineDir"]
```
*Sources: [main/helpers/pythonRuntime/downloader.ts:194-228](), [main/helpers/ipcEngineHandlers.ts:64-102](), [main/helpers/pythonRuntime/runtimeImporter.ts:10-50,175-222]()*

### IPC Handlers for Engines
The main process exposes engine operations via `registerEngineIpcHandlers()` [main/helpers/ipcEngineHandlers.ts:34-216]():
- `get-engine-status`: Queries availability across all engine adapters [main/helpers/ipcEngineHandlers.ts:35-53]().
- `start-py-engine-download`: Initiates background runtime retrieval with active task concurrency checks (`isTranscriptionBusy`) [main/helpers/ipcEngineHandlers.ts:64-102]().
- `uninstall-py-engine`: Shuts down active runtimes and purges engine and parked variant directories [main/helpers/ipcEngineHandlers.ts:169-204]().
- `import-py-engine`: Handles local runtime file imports [main/helpers/ipcEngineHandlers.ts:207-216]().

*Sources: [main/helpers/ipcEngineHandlers.ts:34-216]*

---

## 3. Cloud Providers and Provider Forms
Cloud-based ASR, translation, and TTS providers are configured via dynamic form schemas rendered through `ProviderForm`.

- **Field Rendering**: `ProviderForm` maps `ProviderField[]` descriptors into interactive UI inputs, handling password visibility toggling, API URL configuration, and model selection [renderer/components/ProviderForm.tsx:70-151]().
- **Model Discovery**: Dynamically queries local `Ollama` endpoints (`/api/tags`) and OpenAI-compatible providers (`/models`) to populate searchable model drop-downs [renderer/components/ProviderForm.tsx:153-204]().
- **Brand Icons**: Associated visual brand assets (e.g., OpenAI, ElevenLabs, Microsoft) are resolved using `ProviderBrandIcon`.

```mermaid
graph TD
  A["ProviderFormProps"] --> B["BasicFieldsFilter"]
  A --> C["BatchRowFieldsFilter"]
  A --> D["AdvancedFieldsFilter"]
  B --> E["DynamicInputRender"]
  E --> F["OllamaModelFetcher"]
  E --> G["OpenAICompatModelFetcher"]
```
*Sources: [renderer/components/ProviderForm.tsx:70-204]*

---

## 4. Custom Parameter Editor and Configuration Persistence
Advanced provider configurations—such as custom HTTP request headers and custom request body parameters—are managed through `CustomParameterEditor`.

- **State Hook**: Uses `useParameterConfig` to load, modify, and flush custom parameter maps [renderer/components/CustomParameterEditor.tsx:76-139]().
- **Navigation Guard**: Integrates with `useNavigationGuard` to prevent data loss on unsaved changes, prompting users or executing automated flushes [renderer/components/CustomParameterEditor.tsx:127-132]().
- **KV Table Editing**: Supports key-value pairs with automatic type inference (`inferTypeFromValue`), JSON array/object validation, and draft buffering (`ParameterKvTable`) [renderer/components/CustomParameterEditor.tsx:66-74]().

```mermaid
graph TD
  A["CustomParameterEditor"] --> B["useParameterConfig"]
  B --> C["ParameterTableDraft"]
  C --> D["HeaderAndBodyValidation"]
  D --> E["FlushToStorePersistence"]
  D --> F["NavigationGuardCheck"]
```
*Sources: [renderer/components/CustomParameterEditor.tsx:76-139]*

---

## 5. System Entity Mapping Diagrams

The following diagrams bridge natural language concepts to concrete code entities in the codebase.

### Diagram 1: Engine Download & Runtime Pipeline
```mermaid
graph TD
  NL_UserClick["User Clicks Engine Download"] --> Code_Panel["FasterWhisperPanel.tsx"]
  Code_Panel --> Code_Handler["ipcEngineHandlers.ts: start-py-engine-download"]
  Code_Handler --> Code_Downloader["downloader.ts: PyEngineDownloader.download"]
  Code_Downloader --> Code_Importer["runtimeImporter.ts: verifyRuntimeCompatibility"]
  Code_Importer --> Code_Paths["paths.ts: getEngineDir"]
```
*Sources: [renderer/components/resources/engines/panels/FasterWhisperPanel.tsx:123](), [main/helpers/ipcEngineHandlers.ts:64](), [main/helpers/pythonRuntime/downloader.ts:194](), [main/helpers/pythonRuntime/runtimeImporter.ts:175](), [main/helpers/pythonRuntime/paths.ts:98]*

### Diagram 2: Provider Form & Custom Parameter Subsystem
```mermaid
graph TD
  NL_ConfigureProvider["Configure AI Provider Form"] --> Code_Form["ProviderForm.tsx"]
  Code_Form --> Code_ParamEditor["CustomParameterEditor.tsx"]
  Code_ParamEditor --> Code_ParamHook["useParameterConfig.ts"]
  Code_ParamHook --> Code_KvTable["ParameterKvTable.tsx"]
  Code_KvTable --> Code_Utils["parameterValueUtils.ts"]
```
*Sources: [renderer/components/ProviderForm.tsx:80](), [renderer/components/CustomParameterEditor.tsx:76](), [renderer/components/ParameterKvTable.tsx](), [renderer/lib/parameterValueUtils.ts]*

---

# Page: Settings and Configuration

# Settings and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/helpers/configExporter.ts](main/helpers/configExporter.ts)
- [main/helpers/ipcStoreHandlers.ts](main/helpers/ipcStoreHandlers.ts)
- [main/helpers/store/index.ts](main/helpers/store/index.ts)
- [main/helpers/store/types.ts](main/helpers/store/types.ts)
- [main/helpers/storeManager.ts](main/helpers/storeManager.ts)
- [renderer/pages/[locale]/settings.tsx](renderer/pages/[locale]/settings.tsx)
- [renderer/public/locales/en/settings.json](renderer/public/locales/en/settings.json)
- [renderer/public/locales/zh/settings.json](renderer/public/locales/zh/settings.json)

</details>



This page provides a high-level overview of the settings and configuration system in SmartSub (`妙幕`), which manages persisted user preferences, application paths, network options, and hardware acceleration features. Settings are bound to an `electron-store` schema and surfaced via the settings workbench interface [renderer/pages/[locale]/settings.tsx:1-100]().

As a parent page, this document summarizes the primary configuration domains. For detailed technical information regarding the store schema, validation, IPC synchronization, and export/import encryption, see [Settings Store and IPC Handlers](#8.1). For details on GPU modes, device selection, and hardware acceleration runtimes, see [Hardware Acceleration Settings](#8.2).

Sources: [main/helpers/store/index.ts:1-52](), [renderer/pages/[locale]/settings.tsx:1-100]()

---

## Settings Architecture and Data Flow

The settings system connects user adjustments in the renderer interface to persistent storage in the main process through typed IPC channels and `electron-store`.

```mermaid
graph TD
    UI["SettingsUI\nrenderer/pages/[locale]/settings.tsx"] -->|"invoke('setSettings')"| IPC["IPCBridge\nmain/helpers/ipcStoreHandlers.ts"]
    IPC -->|"store.set('settings')"| Store["ElectronStore\nmain/helpers/store/index.ts"]
    Store -->|"Persists"| Config["ConfigFile\nconfig.json"]
    
    subgraph "Subsystem Side Effects"
        Config -->|"Proxy Routing"| Proxy["proxyManager.ts"]
        Config -->|"Power Blocker"| Power["powerSaveManager.ts"]
        Config -->|"Menu Rebuild"| Menu["menu.ts"]
    end
    
    Sources_Graph["Sources: main/helpers/store/index.ts:1-52, renderer/pages/[locale]/settings.tsx:1-100"]
```

Sources: [main/helpers/store/index.ts:1-52](), [renderer/pages/[locale]/settings.tsx:1-100](), [main/helpers/ipcStoreHandlers.ts:25-30]()

---

## Core Configuration Domains

SmartSub consolidates user configuration into several distinct domains managed through the application settings:

1. **General & Localization**: Controls interface language (`settings.language`) [main/helpers/store/types.ts:46](), custom user-defined language codes (`settings.customLanguages`) [main/helpers/store/types.ts:48](), and task list view modes [main/helpers/store/types.ts:154]().
2. **Storage and Paths**: Manages the unified storage root (`settings.storageRoot`), individual model path overrides [main/helpers/store/types.ts:68-116](), and temporary file directories (`settings.customTempDir`) [main/helpers/store/types.ts:76-77]().
3. **Hardware Acceleration**: Configures GPU modes (`settings.gpuMode`), CUDA device selection (`settings.selectedCudaDevice`), and Apple Silicon acceleration options (`settings.macAccelMode`) [main/helpers/store/types.ts:51-62](). For full details, see [Hardware Acceleration Settings](#8.2).
4. **Network and Proxies**: Sets global HTTP proxies (`settings.proxyMode`, `settings.proxyUrl`) [main/helpers/store/types.ts:145-148]() and customizable download endpoints/mirrors for models and binary components (`settings.downloadEndpoints`) [main/helpers/store/types.ts:151-152]().

For deep technical insights into store defaults, validation routines, sanitization patches, and side-effect triggers (such as runtime shutdowns or menu rebuilds), see [Settings Store and IPC Handlers](#8.1).

Sources: [main/helpers/store/types.ts:43-171](), [renderer/public/locales/en/settings.json:1-72]()

---

## Configuration Portability and Encryption

SmartSub supports exporting and importing application settings, translation provider credentials, and glossaries into portable `.vsm` archive files. 

```mermaid
graph LR
    Export["exportConfig()\nmain/helpers/configExporter.ts"] -->|"AES-256-GCM + PBKDF2"| File[".vsm Archive File"]
    File -->|"importConfig()"| Decrypt["Decrypt & Validate\nmain/helpers/configExporter.ts"]
    Decrypt -->|"Sanitize & Merge"| Store["ElectronStore\nmain/helpers/store/index.ts"]

    Sources_Portability["Sources: main/helpers/configExporter.ts:1-132"]
```

To secure sensitive API keys and provider tokens, configuration export packages data using `aes-256-gcm` authenticated encryption combined with `pbkdf2` key derivation (`100,000` iterations) [main/helpers/configExporter.ts:1-35](). Machine-local paths and hardware identifiers (such as `modelsPath`, `storageRoot`, and `selectedCudaDevice`) are automatically stripped or isolated during export to ensure portability across different host environments [main/helpers/configExporter.ts:75-92]().

Sources: [main/helpers/configExporter.ts:1-132]()

---

# Page: Settings Store and IPC Handlers

# Settings Store and IPC Handlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/helpers/configExporter.ts](main/helpers/configExporter.ts)
- [main/helpers/fireRedModelCatalog.ts](main/helpers/fireRedModelCatalog.ts)
- [main/helpers/funasrModelCatalog.ts](main/helpers/funasrModelCatalog.ts)
- [main/helpers/ipcStoreHandlers.ts](main/helpers/ipcStoreHandlers.ts)
- [main/helpers/pythonRuntime/legacyCleanup.ts](main/helpers/pythonRuntime/legacyCleanup.ts)
- [main/helpers/storagePaths.ts](main/helpers/storagePaths.ts)
- [main/helpers/store/index.ts](main/helpers/store/index.ts)
- [main/helpers/store/types.ts](main/helpers/store/types.ts)
- [main/helpers/storeManager.ts](main/helpers/storeManager.ts)
- [openspec/specs/unified-storage-root/spec.md](openspec/specs/unified-storage-root/spec.md)
- [renderer/pages/[locale]/settings.tsx](renderer/pages/[locale]/settings.tsx)
- [renderer/public/locales/en/settings.json](renderer/public/locales/en/settings.json)
- [renderer/public/locales/zh/settings.json](renderer/public/locales/zh/settings.json)
- [scripts/test-storage-paths.ts](scripts/test-storage-paths.ts)

</details>



This page documents the settings persistence layer, schema definitions, IPC communication handlers, validation routines, configuration sanitization, side-effect orchestration, and encrypted portability features in SmartSub. It details how user configurations and application preferences are managed between the Electron main process and the React renderer interface.

---

## 1. Electron Store Schema and Persistence Layer

SmartSub uses `electron-store` to persist user settings, provider credentials, and task preferences locally on disk [main/helpers/store/index.ts:1](). The root store schema is defined by `StoreType`, segregating translation providers, ASR/TTS instances, global settings, task view modes, and merge preferences [main/helpers/store/types.ts:35-174]().

The store is instantiated with default values designed to handle cross-platform differences (such as Apple Silicon vs. NVIDIA/Windows configurations for local Whisper command lines) [main/helpers/store/index.ts:5-52]().

```mermaid
graph TD
  A["StoreInstantiation"] --> B["StoreTypeSchema"]
  B --> C["settings"]
  B --> D["translationProviders"]
  B --> E["asrProviders"]
  B --> F["ttsProviders"]
  B --> G["userConfig"]
  
  C --> H["store.get('settings')"]
  H --> I["main/helpers/store/index.ts"]
  
  Sources: ["main/helpers/store/index.ts:9-52", "main/helpers/store/types.ts:35-174"]
```

### Key Store Properties
* **`settings`**: Holds global configuration items including `language`, `gpuMode`, `storageRoot`, `maxContext`, `useVAD`, VAD thresholds, proxy modes, and application close behavior [main/helpers/store/types.ts:44-171]().
* **`translationProviders`**: Array of configured translation backend definitions (OpenAI, Ollama, DeepLX, etc.) [main/helpers/store/types.ts:36]().
* **`asrProviders` & `ttsProviders`**: Cloud speech recognition and speech synthesis instances carrying sensitive API keys [main/helpers/store/types.ts:38-40]().

Sources: [main/helpers/store/index.ts:1-52](), [main/helpers/store/types.ts:35-174]()

---

## 2. IPC Handlers, Validation, and Sanitization

Inter-process communication for settings and provider updates is set up via `setupStoreHandlers()` in `main/helpers/ipcStoreHandlers.ts` [main/helpers/ipcStoreHandlers.ts:47-193](). During main process initialization, legacy migrations and path normalizations are executed.

### Storage Path Normalization and CJK Protection
To support a unified storage root (`storageRoot`) while avoiding path issues on non-UTF-8 Windows environments, store patches are sanitized against CJK characters [openspec/specs/unified-storage-root/spec.md:5-11]().

```mermaid
graph TD
  A["IPCRequest: setSettings"] --> B["sanitizeStoragePathPatch"]
  B --> C{"Contains CJK Characters?"}
  C -->|Yes| D["Reject/Delete Path Key & Log Warning"]
  C -->|No| E["Persist to electron-store"]
  
  Sources: ["main/helpers/storagePaths.ts:173-191", "openspec/specs/unified-storage-root/spec.md:61-79"]
```

* **`sanitizeStoragePathPatch`**: Scans storage keys (`storageRoot`, model overrides, `customTempDir`) and strips any values containing CJK characters to protect local engine loading [main/helpers/storagePaths.ts:173-191]().
* **`isFactoryDefaultGgmlPath`**: Automatically normalizes legacy absolute `modelsPath` values matching the factory default so they participate in unified storage root cascading [main/helpers/storagePaths.ts:197-204]().

Sources: [main/helpers/ipcStoreHandlers.ts:47-82](), [main/helpers/storagePaths.ts:173-204]()

---

## 3. Configuration Side Effects

Modifying critical settings through IPC triggers immediate architectural side effects to update network routing, process lifecycles, power management, and application menus.

```mermaid
graph TD
  A["SettingsUpdated"] --> B["applyProxyFromSettings"]
  A --> C["syncTaskPowerSaveBlocker"]
  A --> D["shutdownPythonRuntime"]
  A --> E["rebuildAppMenu"]
  
  B --> F["Configures http-proxy-agent / Global Agent"]
  C --> D2["Manages OS Sleep Prevention"]
  D --> E2["Stops Active Python/CT2 Subprocesses"]
  E --> F2["Updates Window/App Menus"]
  
  Sources: ["main/helpers/ipcStoreHandlers.ts:25-28", "main/helpers/storeManager.ts:1-4"]
```

### Side Effect Handlers
* **Network Proxy**: `applyProxyFromSettings` applies proxy configurations when `proxyMode` is set to `custom`, routing download endpoints and online translation requests [main/helpers/ipcStoreHandlers.ts:27]().
* **Power Management**: `syncTaskPowerSaveBlocker` engages or disengages OS-level sleep blockers based on active background translation or transcription tasks and `preventSleepDuringTask` preferences [main/helpers/ipcStoreHandlers.ts:28]().
* **Runtime Shutdown**: `shutdownPythonRuntime` terminates active Python worker processes whenever model roots or faster-whisper runtimes are modified, preventing file handle locks [main/helpers/ipcStoreHandlers.ts:26]().
* **Menu Rebuild**: `rebuildAppMenu` reconstructs native Electron application menus on language or preference alterations [main/helpers/ipcStoreHandlers.ts:25]().

Sources: [main/helpers/ipcStoreHandlers.ts:24-28]()

---

## 4. Configuration Export and Import with Encryption

Portability of settings, glossaries, custom parameters, and translation provider templates is handled by `configExporter.ts` using authenticated encryption [main/helpers/configExporter.ts:1-92]().

### Cryptographic Specification
* **Algorithm**: `aes-256-gcm` with random initialization vectors (`IV_LENGTH = 12`) and authentication tags [main/helpers/configExporter.ts:14-41]().
* **Key Derivation**: Passwords are stretched using `crypto.pbkdf2Sync` with `100,000` iterations and `sha512` over a `16`-byte random salt [main/helpers/configExporter.ts:12-34]().
* **Magic Header**: Exported `.vsm` files are serialized with a `VSM_CONFIG` magic identifier and format versioning [main/helpers/configExporter.ts:10-24]().

```mermaid
graph LR
  A["collectExportData"] --> B["JSON.stringify"]
  B --> C["encryptData: AES-256-GCM + PBKDF2"]
  C --> D["Save Dialog (.vsm File)"]
  
  D --> E["importConfig"]
  E --> F["decryptData"]
  F --> G["validateImportData"]
  G --> H["sanitizeStoragePathPatch & store.set"]
  
  Sources: ["main/helpers/configExporter.ts:75-92", "main/helpers/configExporter.ts:134-214"]
```

During import, machine-local properties such as selected CUDA hardware UUIDs, temporary directory overrides, and system storage roots are purposefully excluded or overridden to prevent path traversal issues on different host machines [main/helpers/configExporter.ts:208-214]().

Sources: [main/helpers/configExporter.ts:1-218]()

---

# Page: Hardware Acceleration Settings

# Hardware Acceleration Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/helpers/addonManager.ts](main/helpers/addonManager.ts)
- [main/helpers/addonVersions.ts](main/helpers/addonVersions.ts)
- [main/helpers/cudaDeviceSelection.ts](main/helpers/cudaDeviceSelection.ts)
- [main/helpers/cudaUtils.ts](main/helpers/cudaUtils.ts)
- [main/helpers/ipcAddonHandlers.ts](main/helpers/ipcAddonHandlers.ts)
- [main/helpers/updater.ts](main/helpers/updater.ts)
- [renderer/components/launchpad/EnvReadiness.tsx](renderer/components/launchpad/EnvReadiness.tsx)
- [renderer/components/launchpad/WorkItemList.tsx](renderer/components/launchpad/WorkItemList.tsx)
- [renderer/components/resources/engines/EngineOverviewPanel.tsx](renderer/components/resources/engines/EngineOverviewPanel.tsx)
- [renderer/components/settings/GpuAccelerationCard.tsx](renderer/components/settings/GpuAccelerationCard.tsx)
- [renderer/components/settings/gpu/GpuDeviceSelector.tsx](renderer/components/settings/gpu/GpuDeviceSelector.tsx)
- [renderer/components/settings/gpu/GpuStatusHero.tsx](renderer/components/settings/gpu/GpuStatusHero.tsx)
- [renderer/components/subtitleMerge/FileSelector.tsx](renderer/components/subtitleMerge/FileSelector.tsx)
- [renderer/components/subtitleMerge/VideoPreview.tsx](renderer/components/subtitleMerge/VideoPreview.tsx)
- [renderer/components/ui/panel.tsx](renderer/components/ui/panel.tsx)
- [renderer/pages/[locale]/subtitleMerge.tsx](renderer/pages/[locale]/subtitleMerge.tsx)
- [renderer/public/locales/en/launchpad.json](renderer/public/locales/en/launchpad.json)
- [renderer/public/locales/zh/launchpad.json](renderer/public/locales/zh/launchpad.json)
- [types/addon.ts](types/addon.ts)

</details>



The purpose of this page is to document the technical implementation of hardware acceleration settings within the SmartSub (妙幕) desktop application. This subsystem manages GPU execution modes, NVIDIA CUDA device enumeration and selection, macOS Apple Silicon acceleration (`Metal` and `CoreML`), native addon binary versioning, and system environment readiness tracking.

---

## 1. GPU Modes and Architecture Control

SmartSub abstracts underlying hardware acceleration backends into configurable user preferences and runtime states defined in `types/addon.ts`. Users on Windows and Linux can choose between three distinct GPU modes: `auto`, `gpu-only`, and `cpu-only` [types/addon.ts:28-30]().

*   `auto`: SmartSub inspects the hardware environment via system probes and attempts to initialize the most performant available GPU backend (CUDA or Vulkan), falling back gracefully to CPU processing if acceleration fails.
*   `gpu-only`: Enforces hardware acceleration. If a compatible GPU or required runtime addon (e.g., CUDA DLLs or shared objects) cannot be loaded, the execution fails rather than silently falling back to CPU [renderer/components/settings/gpu/GpuStatusHero.tsx:95-99]().
*   `cpu-only`: Completely bypasses GPU discovery and forces standard CPU-based execution [renderer/components/settings/gpu/GpuStatusHero.tsx:91-93]().

The active runtime execution engine resolves to one of several `WhisperBackend` variants: `cuda`, `vulkan`, `cpu`, `metal`, `coreml`, or a user-supplied `custom` binary path [types/addon.ts:55-62]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["User GPU Mode Setting"] --> B["GpuMode ('auto' | 'gpu-only' | 'cpu-only')"]
    end

    subgraph "CodeEntitySpace"
        B --> C["GpuAccelerationCard.tsx"]
        C --> D["ipcMain.handle('get-gpu-environment')"]
        D --> E["cudaUtils.ts getGpuCudaSupport()"]
        E --> F["WhisperBackend ('cuda' | 'vulkan' | 'cpu' | 'metal' | 'coreml')"]
    end

    F --> G["Execution Engine Runtime"]

    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style G fill:#f9f9f9,stroke:#333,stroke-width:1px
```
*Sources: [types/addon.ts:28-62](), [renderer/components/settings/GpuAccelerationCard.tsx:60-120](), [main/helpers/cudaUtils.ts:109-208]()*

---

## 2. CUDA Device Selection and Environment Probing

To prevent UI thread freezes during cold starts, GPU and CUDA discovery routines execute asynchronously in the main process [main/helpers/cudaUtils.ts:9-13](). Synchronous execution of system inspection commands (`nvcc --version` and `nvidia-smi`) can block the Electron event loop for several seconds.

### Asynchronous Probing (`cudaUtils.ts`)
The main process exposes helper functions that wrap child process execution using `promisify(exec)` [main/helpers/cudaUtils.ts:1-14]:
*   `getCudaToolkitInfo()`: Probes the local system for the NVIDIA CUDA Toolkit via `nvcc --version` [main/helpers/cudaUtils.ts:61-103]().
*   `getGpuCudaSupport()`: Queries `nvidia-smi` using machine-readable CSV formatting (`--query-gpu=name,driver_version`) to identify driver versions, max supported CUDA versions, and attached NVIDIA hardware [main/helpers/cudaUtils.ts:109-208]().

### Multi-GPU Selection (`cudaDeviceSelection.ts`)
On multi-GPU systems, users can target a specific physical NVIDIA card via `GpuDeviceSelector` [renderer/components/settings/gpu/GpuDeviceSelector.tsx:42-45](). The selection is enforced globally across child utility processes by mutating `CUDA_VISIBLE_DEVICES` via `applyCudaDeviceSelection()` [main/helpers/cudaDeviceSelection.ts:26-44]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        H1["Select Target NVIDIA GPU"] --> H2["Persisted GPU UUID / Index"]
    end

    subgraph "CodeEntitySpace"
        H2 --> H3["GpuDeviceSelector.tsx onDeviceChange()"]
        H3 --> H4["cudaDeviceSelection.ts applyCudaDeviceSelection()"]
        H4 --> H5["process.env.CUDA_VISIBLE_DEVICES"]
        H5 --> H6["Child Processes (whisper.cpp / faster-whisper)"]
    end

    style H1 fill:#f9f9f9,stroke:#333,stroke-width:1px
    style H6 fill:#f9f9f9,stroke:#333,stroke-width:1px
```
*Sources: [main/helpers/cudaUtils.ts:61-208](), [main/helpers/cudaDeviceSelection.ts:26-44](), [renderer/components/settings/gpu/GpuDeviceSelector.tsx:29-97]()*

---

## 3. macOS Acceleration (Metal & CoreML)

On macOS systems running on Apple Silicon (`darwin` + `arm64`), hardware acceleration behavior differs from Windows and Linux. Intel-based Macs support CPU execution only, whereas Apple Silicon devices support two specialized acceleration modes governed by `MacAccelMode` [types/addon.ts:33-37]():

*   `auto`: Prioritizes Apple Neural Engine (`CoreML`) execution when model encoders (`.mlmodelc`) are present, falling back dynamically to `Metal` GPU acceleration if CoreML compilation fails or is unavailable.
*   `metal`: Forces direct `Metal` GPU execution for tensor operations, bypassing CoreML encoder compilation.

These parameters are retrieved via IPC handlers during settings synchronization and displayed within the GPU status card component [renderer/components/settings/GpuAccelerationCard.tsx:130-131]().

*Sources: [types/addon.ts:33-37](), [renderer/components/settings/GpuAccelerationCard.tsx:105-135]() *

---

## 4. Addon Versions and Runtime Management

Local execution runtimes rely on native Node modules (`addon.node`) and platform-specific shared libraries (`.dll` on Windows, `.so` on Linux) stored within the user data directory (`userData/addons`) [main/helpers/addonManager.ts:1-18]().

### Version Catalogs and Configuration
The application defines supported CUDA target versions in `AVAILABLE_CUDA_VERSIONS` (`11.8.0`, `12.2.0`, `12.4.0`, `13.0.2`) alongside the `vulkan` variant [types/addon.ts:8-23](). 

The `addonManager.ts` module manages local installations, validation checks, and mutual exclusivity between managed version packs and custom `.node` file paths [main/helpers/addonManager.ts:183-224]():
*   `getAddonConfig()` / `saveAddonConfig()`: Persists installed addon metadata and active selections to `addon-config.json` [main/helpers/addonManager.ts:30-58]().
*   `registerInstalledAddon()`: Verifies checksums, detects dependency libraries (`hasDependentLibs()`), and updates the local catalog registry upon successful download [main/helpers/addonManager.ts:86-102,156-178]().
*   `selectAddonVersion()` / `setCustomAddonPath()`: Implements mutually exclusive state management ensuring users activate either a managed version variant or an external custom binary path [main/helpers/addonManager.ts:183-224]().

*Sources: [types/addon.ts:8-25](), [main/helpers/addonManager.ts:1-240]()*

---

## 5. UI Components and Environment Readiness

Hardware acceleration status and configuration options are surfaced across multiple React components in the renderer workspace:

*   `GpuAccelerationCard`: Manages global GPU state, fetches hardware diagnostics (`get-gpu-environment`), handles version downloading sheets, and controls upgrade prompts [renderer/components/settings/GpuAccelerationCard.tsx:54-166]().
*   `GpuStatusHero`: Renders a top-level status banner displaying real-time execution tones (`green`, `yellow`, `neutral`, `gray`), active backend names, and driver advisories [renderer/components/settings/gpu/GpuStatusHero.tsx:38-145]().
*   `GpuDeviceSelector`: Conditionally rendered on multi-GPU systems to let users assign active CUDA devices [renderer/components/settings/gpu/GpuDeviceSelector.tsx:29-43]().
*   `EnvReadiness`: Aggregates dispersed system readiness metrics (Model, GPU acceleration, Translation, Voice/TTS) into a launchpad sidebar dashboard [renderer/components/launchpad/EnvReadiness.tsx:24-34]().

*Sources: [renderer/components/settings/GpuAccelerationCard.tsx:45-166](), [renderer/components/settings/gpu/GpuStatusHero.tsx:24-145](), [renderer/components/settings/gpu/GpuDeviceSelector.tsx:19-43](), [renderer/components/launchpad/EnvReadiness.tsx:20-34]()*

---

# Page: Internationalization (i18n)

# Internationalization (i18n)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/helpers/providerManager.ts](main/helpers/providerManager.ts)
- [main/helpers/utils.ts](main/helpers/utils.ts)
- [main/preload.ts](main/preload.ts)
- [main/translate/services/translationProvider.ts](main/translate/services/translationProvider.ts)
- [renderer/components/DeleteModel.tsx](renderer/components/DeleteModel.tsx)
- [renderer/components/settings/CustomLanguageManager.tsx](renderer/components/settings/CustomLanguageManager.tsx)
- [renderer/hooks/useCustomLanguages.ts](renderer/hooks/useCustomLanguages.ts)
- [renderer/pages/[locale]/translateControl.tsx](renderer/pages/[locale]/translateControl.tsx)
- [renderer/pages/_app.tsx](renderer/pages/_app.tsx)
- [renderer/public/locales/en/common.json](renderer/public/locales/en/common.json)
- [renderer/public/locales/en/translateControl.json](renderer/public/locales/en/translateControl.json)
- [renderer/public/locales/zh/common.json](renderer/public/locales/zh/common.json)
- [renderer/public/locales/zh/translateControl.json](renderer/public/locales/zh/translateControl.json)
- [types/provider.ts](types/provider.ts)

</details>



This page details the internationalization (i18n) architecture of SmartSub, covering locale-based routing under `renderer/pages/[locale]`, JSON bundle organization via `next-i18next`, custom language management, and runtime translation handling.

Sources: [renderer/pages/_app.tsx:1-34](), [renderer/hooks/useCustomLanguages.ts:1-37]()

## Locale Routing and Bootstrap

SmartSub uses the Next.js pages router with dynamic locale segments under `renderer/pages/[locale]/`. The application's root component in `renderer/pages/_app.tsx` wraps the UI tree with `appWithTranslation` from `next-i18next`, ensuring locale bundles are loaded according to the active route segment.

```mermaid
graph TD
    User["User Request"] -->|"URL /en/... or /zh/..."| NextRouter["Next.js Router"]
    NextRouter -->|"Route [locale]"| PageComponent["renderer/pages/[locale]/..."]
    PageComponent -->|"AppWrapper"| App["renderer/pages/_app.tsx"]
    App -->|"appWithTranslation"| I18nProvider["next-i18next Provider"]
    I18nProvider -->|"Load Namespaces"| Locales["renderer/public/locales/[locale]/"]
```

Sources: [renderer/pages/_app.tsx:1-34](), [renderer/pages/[locale]/translateControl.tsx:1-21]()

## Locale JSON Bundles and Namespaces

UI translation files are stored as JSON bundles under `renderer/public/locales/`. They are separated by locale codes (such as `en` and `zh`) and feature namespaces (`common`, `settings`, `translateControl`) to optimize bundle delivery and modularity.

```mermaid
graph TD
    subgraph "Locales Root"
        EN["renderer/public/locales/en/"]
        ZH["renderer/public/locales/zh/"]
    end
    subgraph "Namespaces"
        EN --> CommonEN["common.json"]
        EN --> TC_EN["translateControl.json"]
        ZH --> CommonZH["common.json"]
        ZH --> TC_ZH["translateControl.json"]
    end
```

Sources: [renderer/public/locales/en/common.json:1-172](), [renderer/public/locales/zh/common.json:1-217](), [renderer/public/locales/en/translateControl.json:1-79](), [renderer/public/locales/zh/translateControl.json:1-105]()

## Custom Language Management

SmartSub provides a dynamic language extension mechanism through the `useCustomLanguages` hook and `CustomLanguageManager` component. Users can define custom target languages which are sanitized, checked against built-in language codes, and stored in the Electron persistence layer.

```mermaid
sequenceDiagram
    participant User as "User"
    participant Manager as "CustomLanguageManager.tsx"
    participant Hook as "useCustomLanguages.ts"
    participant Store as "Electron Store (getSettings)"
    
    User->>Manager: Add/Remove Custom Language
    Manager->>Hook: Validate & Sanitize
    Hook->>Store: Persist via IPC invoke('setSettings')
    Store->>Hook: Updated Settings
    Hook->>Manager: Render Updated Language List
```

Sources: [renderer/hooks/useCustomLanguages.ts:1-37](), [renderer/components/settings/CustomLanguageManager.tsx:1-251]()

## Adding New Translations and Locales

To introduce a new UI language or expand translation coverage:
1. Create a new locale folder under `renderer/public/locales/<locale_code>/`.
2. Provide the required namespace JSON files (`common.json`, `translateControl.json`, etc.).
3. Register the locale code in validation utilities and configuration mappings where required.

Sources: [renderer/public/locales/en/common.json:73-124](), [renderer/public/locales/zh/common.json:73-124]()

---

# Page: Error Handling, Logging and Testing

# Error Handling, Logging and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/helpers/engines/builtinEngine.ts](main/helpers/engines/builtinEngine.ts)
- [main/helpers/logger.ts](main/helpers/logger.ts)
- [main/helpers/subtitleSegmentation.ts](main/helpers/subtitleSegmentation.ts)
- [main/service/asr/elevenlabsUtils.ts](main/service/asr/elevenlabsUtils.ts)
- [renderer/components/LogDialog.tsx](renderer/components/LogDialog.tsx)
- [scripts/longgap/run-outcomes.ts](scripts/longgap/run-outcomes.ts)
- [scripts/longgap/run.ts](scripts/longgap/run.ts)
- [scripts/test-engine-units.ts](scripts/test-engine-units.ts)

</details>



SmartSub (妙幕) provides a robust diagnostic and quality assurance framework spanning runtime error handling, structured file logging, credential sanitization, diagnostic UI dialogs, and comprehensive test harnesses. This parent page provides a high-level overview of application diagnostics and quality assurance.

```mermaid
flowchart TD
    subgraph "Diagnostics & Logging"
        A["main/helpers/logger.ts"] --> B["Log Storage & Rotation"]
        A --> C["Credential Sanitization"]
        D["renderer/components/LogDialog.tsx"] --> E["IPC Log Queries"]
    end

    subgraph "Quality Assurance & Testing"
        F["scripts/test-engine-units.ts"] --> G["Engine Unit Harnesses"]
        H["scripts/longgap/run-outcomes.ts"] --> I["Real-device Long-gap Tests"]
    end

    A -->|"IPC newLog"| D
    G & I -->|"Regression Guard"| J["Engine & Pipeline Validation"]
```
Sources: [main/helpers/logger.ts:1-29](), [renderer/components/LogDialog.tsx:41-130](), [scripts/test-engine-units.ts:1-13]()

## 10.1 Logging and Diagnostics

The logging subsystem captures runtime events, warnings, and errors across the main and background processes, formatting them into sanitized log records. The core logging utility is implemented in `logMessage` within `main/helpers/logger.ts`, which ensures that sensitive information such as API credentials and tokens are scrubbed via `sanitizeLogMessage` before being persisted to disk or broadcasted to renderer windows via IPC (`newLog`) [main/helpers/logger.ts:1-29]().

Users can inspect historical and real-time logs directly within the application using the log viewer dialog (`renderer/components/LogDialog.tsx`), which supports date filtering, severity selection, log copying, and log clearing [renderer/components/LogDialog.tsx:41-130](). 

For details on log storage, rotation, credential sanitization, and user-facing error messaging, see [Logging and Diagnostics](#10.1).

Sources: [main/helpers/logger.ts:1-29](), [renderer/components/LogDialog.tsx:41-130]()

## 10.2 Test and Script Infrastructure

Quality assurance in SmartSub relies on a suite of unit tests, standalone verification harnesses, and script-based regression checks located under `scripts/`. These include pure-logic test suites like `scripts/test-engine-units.ts` that validate transcription parameter mappings, time formatting, VAD settings, protocol support, and subtitle segmentation rules without requiring Electron or native model dependencies [scripts/test-engine-units.ts:1-13]().

Additionally, specialized diagnostic harnesses such as `scripts/longgap/run-outcomes.ts` provide real-device benchmarking for subtitle outcome presets under long audio gaps and complex background noise conditions [scripts/longgap/run-outcomes.ts:1-35](). 

For details on unit harnesses, renderer test suites, end-to-end `.mjs` scripts, and CI checks, see [Test and Script Infrastructure](#10.2).

Sources: [scripts/test-engine-units.ts:1-13](), [scripts/longgap/run-outcomes.ts:1-35]()

---

# Page: Logging and Diagnostics

# Logging and Diagnostics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/helpers/ffmpeg.ts](main/helpers/ffmpeg.ts)
- [main/helpers/logger.ts](main/helpers/logger.ts)
- [main/helpers/messageHandler.ts](main/helpers/messageHandler.ts)
- [main/helpers/providerManager.ts](main/helpers/providerManager.ts)
- [main/helpers/utils.ts](main/helpers/utils.ts)
- [main/translate/services/translationProvider.ts](main/translate/services/translationProvider.ts)
- [renderer/components/LogDialog.tsx](renderer/components/LogDialog.tsx)
- [renderer/pages/[locale]/translateControl.tsx](renderer/pages/[locale]/translateControl.tsx)
- [renderer/public/locales/en/common.json](renderer/public/locales/en/common.json)
- [renderer/public/locales/en/translateControl.json](renderer/public/locales/en/translateControl.json)
- [renderer/public/locales/zh/common.json](renderer/public/locales/zh/common.json)
- [renderer/public/locales/zh/translateControl.json](renderer/public/locales/zh/translateControl.json)
- [types/provider.ts](types/provider.ts)

</details>



## Purpose and Scope

The Logging and Diagnostics subsystem of SmartSub provides centralized application logging, automatic credential sanitization, log persistence and rotation, an interactive log viewer dialog (`LogDialog`), and real-time log broadcasting over Inter-Process Communication (IPC). This subsystem enables developers and users to diagnose transcription pipeline failures, translation API errors, and hardware acceleration issues without exposing sensitive user secrets (such as API keys and tokens).

Sources: `[main/helpers/logger.ts:1-30]`, `[main/helpers/utils.ts:13-153]`, `[renderer/components/LogDialog.tsx:1-227]()`

---

## Core Logging Infrastructure (`logger.ts`)

The backend logging orchestrator is defined in `main/helpers/logger.ts`. It exports a primary logging function, `logMessage`, which accepts string messages or `Error` objects along with a severity level (`'info'`, `'error'`, or `'warning'`).

When `logMessage` is invoked:
1. It normalizes `Error` instances into string messages using `message.message` [main/helpers/logger.ts:11-12]().
2. It sanitizes the message content to redact any sensitive keys or tokens via `sanitizeLogMessage` [main/helpers/logger.ts:15]().
3. It associates the log entry with the active task context (`projectId`) if executing within a scoped task worker [main/helpers/logger.ts:17-22]().
4. It appends the log record to the active storage file via `appendLog` [main/helpers/logger.ts:24]().
5. It broadcasts the log entry in real-time to all active Electron renderer windows using `window.webContents.send('newLog', newLog)` [main/helpers/logger.ts:26-28]().

```mermaid
title "Log Generation and Broadcasting Flow"
graph TD
    A["Caller Code"] -->|"logMessage(msg, type)"| B["main/helpers/logger.ts"]
    B -->|"sanitizeLogMessage()"| C["main/helpers/utils.ts"]
    B -->|"getTaskContext()"| D["Task Context (projectId)"]
    B -->|"appendLog(newLog)"| E["Log Storage / Rotation"]
    B -->|"window.webContents.send('newLog')"| F["Electron Renderer Windows"]
```

Sources: `[main/helpers/logger.ts:1-29]()`

---

## Credential Sanitization Engine (`utils.ts`)

To prevent accidental leakage of API keys, bearer tokens, or database secrets into log files and telemetry, `main/helpers/utils.ts` implements a comprehensive sanitization pipeline.

### Sensitive Fields and Masking Logic
The engine maintains a lowercase list of sensitive field descriptors (`SENSITIVE_FIELDS`), including fields like `apikey`, `apisecret`, `secret`, `password`, `token`, `authorization`, `bearer`, and `privatekey` [main/helpers/utils.ts:13-34]().

The `sanitizeObject` and `maskValue` functions inspect objects recursively (up to a default max depth of 10):
- If a key matches any entry in `SENSITIVE_FIELDS`, its value is passed to `maskValue` [main/helpers/utils.ts:91-94]().
- The `maskValue` function preserves the first and last visible characters (calculating up to 2 characters based on string length) and replaces the inner section with `****` [main/helpers/utils.ts:51-65]().

```mermaid
title "Sanitization Pipeline Architecture"
graph TD
    A["Raw Message / Object"] --> B["sanitizeLogMessage()"]
    B --> C["JSON Pattern Matcher"]
    C -->|Valid JSON| D["sanitizeObject()"]
    D --> E["isSensitiveField() Check"]
    E -->|Match| F["maskValue() (Retains 2 chars, replaces middle with ****)"]
    E -->|No Match| G["Preserve Value"]
    B --> H["Regex Pattern Matcher (key: value)"]
    H --> F
```

Sources: `[main/helpers/utils.ts:13-153]()`

---

## Log Storage and Rotation

Log entries are persisted on disk grouped by local calendar dates (e.g., `YYYY-MM-DD`). 
- **Log Retrieval**: The renderer can query logs by date, record count limit (`limit`), and log type (`all`, `error`, `warning`) via IPC invocations (`getLogs` and `getLogDates`) [renderer/components/LogDialog.tsx:68-82]().
- **File Management**: Logs older than the retention threshold are automatically rotated or purged by the underlying storage manager, while today's active log stream is kept immediately accessible for debugging.

Sources: `[renderer/components/LogDialog.tsx:33-86]()`

---

## Diagnostic User Interface (`LogDialog.tsx`)

The renderer provides an interactive log viewer dialog (`LogDialog.tsx`) built on top of Radix UI primitives and Tailwind CSS.

### Key UI Features and State Management
- **Date Selection**: Users can select historical log files via a dropdown populated by `window.ipc.invoke('getLogDates')` [renderer/components/LogDialog.tsx:44, 68-71]().
- **Limit & Type Filtering**: Supports selecting row limits (`50`, `100`, `200`) and severity filters (`all`, `error`, `warning`) [renderer/components/LogDialog.tsx:46-47, 152-179]().
- **Live Stream Subscription**: When viewing the current date (`todayLocalDate()`), the component subscribes to the `newLog` IPC event channel (`window.ipc.on('newLog', handleNewLog)`) to append incoming logs in real-time with auto-scrolling [renderer/components/LogDialog.tsx:50-100]().
- **Clipboard Export & Clearing**: Provides quick actions to copy formatted logs to the system clipboard or clear stored logs [renderer/components/LogDialog.tsx:102-130]().

```mermaid
title "Log Viewer Component and IPC Integration"
graph TD
    A["LogDialog.tsx"] -->|"ipc.invoke('getLogDates')"| B["Main Process Storage"]
    A -->|"ipc.invoke('getLogs')"| B
    A -->|"ipc.on('newLog')"| C["IPC Bridge (preload.ts)"]
    C -->|"Broadcast"| D["main/helpers/logger.ts"]
    A -->|"User Action: Copy / Clear"| E["Clipboard / Store Mutation"]
```

Sources: `[renderer/components/LogDialog.tsx:1-227]()`

---

## User-Facing Error Messaging and Localization

Errors caught during task execution or engine initialization are formatted and translated into localized user messages. Translation bundles (`renderer/public/locales/zh/common.json` and `renderer/public/locales/en/common.json`) define user-facing strings for log actions, error filters, and notification banners.

| Translation Key | Chinese (`zh`) | English (`en`) |
| :--- | :--- | :--- |
| `logs` | 日志 | Logs |
| `logsDesc` | 查看应用运行日志与系统消息，用于排查问题 | View application logs and system messages for debugging |
| `clearLogs` | 清空日志 | Clear Logs |
| `copyLogs` | 复制日志 | Copy Logs |
| `logTypeError` | 仅错误 | Errors only |
| `logTypeWarning` | 仅警告 | Warnings only |

Sources: `[renderer/public/locales/zh/common.json:149-161]`, `[renderer/public/locales/en/common.json:149-161]()`

---

# Page: Test and Script Infrastructure

# Test and Script Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [docs/docs/features/subtitle-translation.md](docs/docs/features/subtitle-translation.md)
- [docs/docs/guides/translation/deepseek.md](docs/docs/guides/translation/deepseek.md)
- [main/helpers/engines/builtinEngine.ts](main/helpers/engines/builtinEngine.ts)
- [main/helpers/providerMigration.ts](main/helpers/providerMigration.ts)
- [main/helpers/subtitleRefine/segmentationRunner.ts](main/helpers/subtitleRefine/segmentationRunner.ts)
- [main/helpers/subtitleSegmentation.ts](main/helpers/subtitleSegmentation.ts)
- [main/service/asr/elevenlabsUtils.ts](main/service/asr/elevenlabsUtils.ts)
- [main/translate/constants/index.ts](main/translate/constants/index.ts)
- [renderer/components/__tests__/SubtitleKeyboard.test.tsx](renderer/components/__tests__/SubtitleKeyboard.test.tsx)
- [renderer/components/proofread/InlineAiToolbar.tsx](renderer/components/proofread/InlineAiToolbar.tsx)
- [renderer/components/proofread/QualityReviewPanel.tsx](renderer/components/proofread/QualityReviewPanel.tsx)
- [renderer/components/resources/ProvidersTab.tsx](renderer/components/resources/ProvidersTab.tsx)
- [scripts/e2e/proofread-context-glossary.mjs](scripts/e2e/proofread-context-glossary.mjs)
- [scripts/e2e/quality-review-media.mjs](scripts/e2e/quality-review-media.mjs)
- [scripts/e2e/quality-review.mjs](scripts/e2e/quality-review.mjs)
- [scripts/longgap/run-outcomes.ts](scripts/longgap/run-outcomes.ts)
- [scripts/longgap/run.ts](scripts/longgap/run.ts)
- [scripts/test-engine-units.ts](scripts/test-engine-units.ts)
- [scripts/test-provider-fallback.ts](scripts/test-provider-fallback.ts)
- [scripts/test-provider-test-flow.cjs](scripts/test-provider-test-flow.cjs)
- [scripts/test-quality-review-state.tsx](scripts/test-quality-review-state.tsx)

</details>



This page documents the test harnesses, script infrastructure, automated CI pipelines, renderer unit tests, and end-to-end (E2E) verification scripts that safeguard code quality across the SmartSub (妙幕) desktop codebase.

---

## 1. CI Checks and GitHub Actions Workflow

The continuous integration (CI) pipeline runs on GitHub Actions [`[.github/workflows/ci.yml:1-12]`]() and validates every pull request and push to the `main` branch. The primary `app` job executes on `ubuntu-22.04` using Node.js [-.github/workflows/ci.yml:16-26]() and enforces i18n key parity, type checking, comprehensive unit/integration test suites, and application compilation [-.github/workflows/ci.yml:34-105]().

The CI execution sequence includes:
- **Localization and Types**: Runs `yarn check:i18n` and `yarn typecheck` for both main and renderer processes [-.github/workflows/ci.yml:34-38]().
- **Parameter & Renderer Tests**: Executes `yarn test:renderer` and `yarn test:parameter-persistence` [-.github/workflows/ci.yml:40-43]().
- **Engine & Core Logic Units**: Executes pure logic harnesses via `yarn test:engines` [-.github/workflows/ci.yml:51-53]().
- **Translation & AI Parsers**: Runs translation parser tests (`yarn test:translate-parser`), glossary (`yarn test:glossary`), structured output fallback, custom parameters, and translation proxy integration tests [-.github/workflows/ci.yml:59-82]().
- **Dubbing & Voice Cloning**: Invokes `npm run test:dubbing --if-present`, `yarn test:mimo-audio`, and `yarn test:voice-clone` [-.github/workflows/ci.yml:95-103]().
- **Build Verification**: Compiles the Electron application via `yarn build` [-.github/workflows/ci.yml:104-105]().

```mermaid
graph TD
  A["Pull Request / Push"] --> B["ci.yml app Job"]
  B --> C["yarn check:i18n"]
  B --> D["yarn typecheck"]
  B --> E["yarn test:renderer"]
  B --> F["yarn test:engines"]
  B --> G["yarn test:glossary"]
  B --> H["yarn test:translation-proxy"]
  B --> I["yarn build"]
  
  subsources: [".github/workflows/ci.yml:1-105"]
```
*Sources: [.github/workflows/ci.yml:1-105]()*

---

## 2. Engine and Core Logic Unit Harnesses

The `scripts/test-engine-units.ts` script acts as a comprehensive test harness for pure engine and transcription logic without requiring Electron runtime bindings or physical AI models [scripts/test-engine-units.ts:3-13](). It validates core helper modules including time formatting, language normalization, and VAD settings in `transcribeShared.ts` [scripts/test-engine-units.ts:14-19](), ggml-to-CT2 model mapping [scripts/test-engine-units.ts:26](), Python protocol support [scripts/test-engine-units.ts:27-31](), runtime parking and variant switching [scripts/test-engine-units.ts:33-36](), and token-to-cue subtitle segmentation logic [scripts/test-engine-units.ts:154-168]().

```mermaid
graph TD
  subgraph Natural_Language_Space ["Natural Language Space"]
    NL1["Engine Unit Verification"]
    NL2["Subtitle Token Aggregation"]
    NL3["Model Mapping & Protocol Support"]
  end

  subgraph Code_Entity_Space ["Code Entity Space"]
    CE1["scripts/test-engine-units.ts"]
    CE2["main/helpers/subtitleSegmentation.ts"]
    CE3["main/helpers/engines/transcribeShared.ts"]
    CE4["main/helpers/engines/modelMap.ts"]
    CE5["main/helpers/pythonRuntime/protocolSupport.ts"]
  end

  NL1 --> CE1
  NL2 --> CE2
  NL3 --> CE3
  NL3 --> CE4
  NL3 --> CE5

  classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Subtitle Segmentation Code Association:* `groupTokenCues` and `tokensToTriples` in `main/helpers/subtitleSegmentation.ts` parse millisecond tokens into `TokenTriple` structures while enforcing gap limits and visual widths [main/helpers/subtitleSegmentation.ts:20-50]().

*Sources: [scripts/test-engine-units.ts:1-222](), [main/helpers/subtitleSegmentation.ts:1-50]()*

---

## 3. Provider, Translation, and Fallback Test Harnesses

The translation system relies on robust fallback handlers, error classifiers, and configuration migrations tested via specialized harnesses like `scripts/test-provider-fallback.ts` [scripts/test-provider-fallback.ts:1-20](). 

Key behaviors verified by these harnesses:
- **Fallback Runner Switching**: `ProviderFallbackRunner` successfully switches to secondary backup providers on rate-limit errors (e.g., HTTP 429) and sticks to successful fallbacks [scripts/test-provider-fallback.ts:38-74]().
- **Non-Fallback Errors**: Bad requests (e.g., HTTP 400 unsupported language) do not trigger fallback switching [scripts/test-provider-fallback.ts:76-100]().
- **Error Classification**: `isFallbackEligibleError` correctly identifies 429, network failures, timeouts, and quota errors while ignoring user cancellations (`TASK_CANCELLED`) and missing credentials [scripts/test-provider-fallback.ts:179-222]().
- **Provider Migration**: `migrateProviders` in `main/helpers/providerMigration.ts` upgrades legacy provider records while preserving custom user parameters and rate-limit defaults [main/helpers/providerMigration.ts:97-197]().

*Sources: [scripts/test-provider-fallback.ts:1-224](), [main/helpers/providerMigration.ts:97-197]()*

---

## 4. Renderer Component and Keyboard Unit Tests

Renderer components and user interaction workflows are tested using `@testing-library/react` and virtualizer mocks [renderer/components/__tests__/SubtitleKeyboard.test.tsx:1-31](). 

For instance, `renderer/components/__tests__/SubtitleKeyboard.test.tsx` validates keyboard navigation across virtualized subtitle lists, tab ordering, `Cmd+Enter` row commits, IME compose handling, and retry intents for AI-assisted subtitle suggestions [renderer/components/__tests__/SubtitleKeyboard.test.tsx:118-188](). Similarly, components like `QualityReviewPanel.tsx` coordinate issue filtering and virtualized error inspection [renderer/components/proofread/QualityReviewPanel.tsx:118-172]().

*Sources: [renderer/components/__tests__/SubtitleKeyboard.test.tsx:1-188](), [renderer/components/proofread/QualityReviewPanel.tsx:118-172]()*

---

## 5. End-to-End (E2E) Media and Quality Review Scripts

End-to-end `.mjs` scripts located in `scripts/e2e/` (such as `quality-review.mjs`, `quality-review-media.mjs`, and `proofread-context-glossary.mjs`) test integrated workflows involving media handling, glossary resolution, and quality inspection gates.

```mermaid
graph TD
  subgraph Natural_Language_Space ["Natural Language Space"]
    E2E1["Quality Review & Media E2E Flow"]
    E2E2["Proofread Context Glossary Flow"]
  end

  subgraph Code_Entity_Space ["Code Entity Space"]
    SC1["scripts/e2e/quality-review.mjs"]
    SC2["scripts/e2e/quality-review-media.mjs"]
    SC3["scripts/e2e/proofread-context-glossary.mjs"]
    SC4["renderer/components/proofread/QualityReviewPanel.tsx"]
  end

  E2E1 --> SC1
  E2E1 --> SC2
  E2E2 --> SC3
  E2E1 --> SC4

  classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [scripts/e2e/quality-review.mjs](), [scripts/e2e/proofread-context-glossary.mjs](), [renderer/components/proofread/QualityReviewPanel.tsx:1-70]()*

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Changelog/v3.3.0-release-note.md](Changelog/v3.3.0-release-note.md)
- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [README_JA.md](README_JA.md)
- [docs/docs/guides/engines/qwen3-asr.md](docs/docs/guides/engines/qwen3-asr.md)
- [main/helpers/engines/builtinEngine.ts](main/helpers/engines/builtinEngine.ts)
- [main/helpers/engines/qwenParams.ts](main/helpers/engines/qwenParams.ts)
- [main/helpers/fileProcessor.ts](main/helpers/fileProcessor.ts)
- [main/helpers/ipcHandlers.ts](main/helpers/ipcHandlers.ts)
- [main/helpers/providerManager.ts](main/helpers/providerManager.ts)
- [main/helpers/subtitleSegmentation.ts](main/helpers/subtitleSegmentation.ts)
- [main/helpers/utils.ts](main/helpers/utils.ts)
- [main/service/asr/elevenlabsUtils.ts](main/service/asr/elevenlabsUtils.ts)
- [main/translate/services/translationProvider.ts](main/translate/services/translationProvider.ts)
- [renderer/components/resources/QwenModelSection.tsx](renderer/components/resources/QwenModelSection.tsx)
- [renderer/components/tasks/TaskGridList.tsx](renderer/components/tasks/TaskGridList.tsx)
- [renderer/components/tasks/TaskRowList.tsx](renderer/components/tasks/TaskRowList.tsx)
- [renderer/components/tasks/stageUtils.ts](renderer/components/tasks/stageUtils.ts)
- [renderer/pages/[locale]/tasks/[type].tsx](renderer/pages/[locale]/tasks/[type].tsx)
- [renderer/pages/[locale]/translateControl.tsx](renderer/pages/[locale]/translateControl.tsx)
- [renderer/public/locales/en/common.json](renderer/public/locales/en/common.json)
- [renderer/public/locales/en/tasks.json](renderer/public/locales/en/tasks.json)
- [renderer/public/locales/en/translateControl.json](renderer/public/locales/en/translateControl.json)
- [renderer/public/locales/zh/common.json](renderer/public/locales/zh/common.json)
- [renderer/public/locales/zh/tasks.json](renderer/public/locales/zh/tasks.json)
- [renderer/public/locales/zh/translateControl.json](renderer/public/locales/zh/translateControl.json)
- [resources/WechatIMG428.png](resources/WechatIMG428.png)
- [scripts/longgap/run-outcomes.ts](scripts/longgap/run-outcomes.ts)
- [scripts/longgap/run.ts](scripts/longgap/run.ts)
- [scripts/test-engine-units.ts](scripts/test-engine-units.ts)
- [types/provider.ts](types/provider.ts)
- [types/types.ts](types/types.ts)

</details>



## Purpose and Scope
This page defines the core codebase-specific terms, architectural concepts, runtime mechanisms, and domain-specific data structures used across the SmartSub (妙幕) desktop application. It provides exact code pointers, functional roles, and maps high-level concepts to underlying implementation entities.

---

## 1. Core Application & Architecture Frameworks

### SmartSub / 妙幕
* **Definition**: The root desktop application name and open-source project combining an end-to-end media localization pipeline (speech transcription, translation, proofreading, text-to-speech dubbing, and video composition) into a single Electron-based runtime [README.md:5-30]().
* **Code Pointers**: 
  * Main application entry and packaging: [README.md:1-32]()
  * Brand localization and string bundles: [renderer/public/locales/zh/common.json:194]()

Sources:
* [README.md:1-32]()
* [renderer/public/locales/zh/common.json:194-194]()

### Nextron
* **Definition**: The hybrid desktop framework uniting Next.js (for the renderer process user interface) and Electron (for the Node.js main process, window management, and native integration).
* **Code Pointers**:
  * Renderer routing layout: [renderer/pages/[locale]/tasks/[type].tsx:1-10]()
  * Main background bootstrap configuration.

Sources:
* [README.md:29-30]()
* [renderer/pages/[locale]/tasks/[type].tsx:1-10]()

### media:// Protocol
* **Definition**: A custom registered Electron protocol handler used by the main process to securely stream local media files (videos, audio tracks) into the renderer's video players and waveform components without breaching local file-access restrictions.
* **Code Pointers**:
  * Main process bootstrap and protocol registration.

Sources:
* [README.md:29-31]()

### storageRoot
* **Definition**: The centralized base directory path configured on the user's machine where local Whisper models, Python runtimes, downloaded dependencies, and project caches are persisted.
* **Code Pointers**:
  * Store manager and path resolution logic.

Sources:
* [README.md:94-98]()

---

## 2. Task Models & Execution Pipeline

### Work Item / TaskProject
* **Definition**: A structured JSON representation of an active user job containing task type metadata, input files, active configuration snapshots, and step progress.
* **Code Pointers**:
  * Task persistence hooks and save keys: [renderer/pages/[locale]/tasks/[type].tsx:72-76]()
  * Pipeline work item validation: [main/helpers/ipcHandlers.ts:33-35]()

Sources:
* [renderer/pages/[locale]/tasks/[type].tsx:72-76]()
* [main/helpers/ipcHandlers.ts:33-35]()

### Stage
* **Definition**: An individual, sequential processing step within the overarching file processing pipeline (e.g., audio extraction, transcription, AI refinement, translation, export, dubbing, and composition).
* **Code Pointers**:
  * Pipeline stage orchestrator: [main/helpers/fileProcessor.ts:33-47]()

Sources:
* [main/helpers/fileProcessor.ts:33-47]()

### Gate
* **Definition**: A synchronization checkpoint in the task execution machine that pauses execution to wait for explicit human review and confirmation before advancing to subsequent stages (such as subtitle proofreading or dub audition).
* **Code Pointers**:
  * Gate docking logic: [main/helpers/fileProcessor.ts:49-53]()
  * Gate release operations: [renderer/pages/[locale]/tasks/[type].tsx:49-50]()

Sources:
* [main/helpers/fileProcessor.ts:49-53]()
* [renderer/pages/[locale]/tasks/[type].tsx:49-50]()

### Compose Stage
* **Definition**: The final assembly stage of the pipeline responsible for executing FFmpeg wrappers to burn-in hard subtitles or mux soft subtitle tracks and replace audio streams with synthesized TTS voice tracks.
* **Code Pointers**:
  * Compose stage execution: [main/helpers/fileProcessor.ts:47-47]()

Sources:
* [main/helpers/fileProcessor.ts:47-47]()

---

## Natural Language to Code Mapping: Pipeline Execution

The following diagram illustrates how natural-language task goals map to concrete execution functions and gates in the main process codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Video Localization Task"] --> B["Subtitle Generation"]
        B --> C["Human Subtitle Review Gate"]
        C --> D["AI Translation & Refinement"]
        D --> E["Video Composition & Burn-in"]
    end

    subgraph "Code Entity Space"
        A --> F["TaskPage component\n[renderer/pages/[locale]/tasks/[type].tsx:104]()"]
        F --> G["processFileImpl\n[main/helpers/fileProcessor.ts:230]()"]
        G --> H["routeTranscription\n[main/helpers/fileProcessor.ts:95]()"]
        H --> I["shouldDockAtSubtitleGate\n[main/helpers/fileProcessor.ts:49]()"]
        I --> J["translateSubtitle\n[main/helpers/fileProcessor.ts:141]()"]
        J --> K["runComposeStage\n[main/helpers/fileProcessor.ts:47]()"]
    end
```
Sources:
* [renderer/pages/[locale]/tasks/[type].tsx:104-110]()
* [main/helpers/fileProcessor.ts:47-95]()
* [main/helpers/fileProcessor.ts:141-230]()

---

## 3. Transcription, Segmentation, and Audio Processing

### VAD (Voice Activity Detection)
* **Definition**: A signal-processing mechanism used to detect speech boundaries, separate silent gaps from active speech chunks, and prevent hallucination loops in ASR models.
* **Code Pointers**:
  * VAD settings and configuration builders: [scripts/test-engine-units.ts:18-18]()
  * Sherpa VAD config: [scripts/test-engine-units.ts:122-123]()

Sources:
* [scripts/test-engine-units.ts:18-18]()
* [scripts/test-engine-units.ts:122-123]()

### TokenTriple
* **Definition**: A data tuple structure (`[start, end, text]`) representing word-level or token-level boundary timestamps generated during ASR decoding.
* **Code Pointers**:
  * Token triple conversion and segmentation helpers: [scripts/test-engine-units.ts:154-168]()

Sources:
* [scripts/test-engine-units.ts:154-168]()

### ITN (Inverse Text Normalization)
* **Definition**: Text normalization rules applied to convert spoken number words, symbols, and dates into standard written forms (e.g., converting "twenty twenty four" into "2024").

Sources:
* [README.md:56-62]()

### Diarization
* **Definition**: Speaker clustering and segmentation process that identifies "who spoke when" across multi-speaker audio tracks, aligning speaker IDs to subtitle cues.
* **Code Pointers**:
  * Speaker diarization stage execution: [main/helpers/fileProcessor.ts:61-61]()
  * Diarization support check: [main/helpers/fileProcessor.ts:64-64]()

Sources:
* [main/helpers/fileProcessor.ts:61-67]()

### Toolbox Queue
* **Definition**: A collection of utilities integrated into the toolbox view for embedded subtitle extraction, format conversion, timeline synchronization, and media compression.
* **Code Pointers**:
  * Embedded subtitle extraction: [main/helpers/fileProcessor.ts:10-12]()

Sources:
* [main/helpers/fileProcessor.ts:10-12]()
* [renderer/public/locales/zh/common.json:16-16]()

---

## Natural Language to Code Mapping: Transcription & Segmentation

The following diagram maps high-level acoustic terms to the underlying segmentation and timing functions.

```mermaid
graph TD
    subgraph "Natural Language Space"
        L1["Raw Audio Stream"] --> L2["Voice Activity Detection (VAD)"]
        L2 --> L3["Token Alignment & TokenTriples"]
        L3 --> L4["Subtitle Cue Grouping"]
    end

    subgraph "Code Entity Space"
        L1 --> C1["extractAudioFromVideo\n[main/helpers/fileProcessor.ts:9]()"]
        C1 --> C2["getVadSettings / buildVadConfig\n[scripts/test-engine-units.ts:18]()"]
        C2 --> C3["tokensToTriples\n[scripts/test-engine-units.ts:154]()"]
        C3 --> C4["groupTokenCues\n[scripts/test-engine-units.ts:156]()"]
    end
```
Sources:
* [main/helpers/fileProcessor.ts:9-12]()
* [scripts/test-engine-units.ts:18-18]()
* [scripts/test-engine-units.ts:154-156]()

---

## 4. Translation and Proofreading Mechanisms

### Proofread Sidecar
* **Definition**: A persistent sidecar data file linked to a media or task item that stores granular proofreading rows, speaker rosters, undo/redo history, and review edits separate from the raw exported subtitle files.
* **Code Pointers**:
  * Proofread file reading and updating: [main/helpers/fileProcessor.ts:35-37]()
  * IPC proofread data handlers: [main/helpers/ipcHandlers.ts:19-22]()

Sources:
* [main/helpers/fileProcessor.ts:35-37]()
* [main/helpers/ipcHandlers.ts:19-22]()

### Echo Anchoring
* **Definition**: A translation prompt and validation design pattern where LLM providers are instructed to return a structured JSON object containing both the verbatim source echo (`src`) and the target translation (`tr`) to prevent sliding, hallucination, or cue merging.
* **Code Pointers**:
  * Prompt echo anchoring verification: [types/provider.ts:244-246]()
  * Default system prompt structure: [types/provider.ts:210-241]()

Sources:
* [types/provider.ts:210-246]()

### Spot Repair
* **Definition**: Error-handling and retry logic that tracks individual translation line failures (`translationFailures`) and re-translates uncompleted or erroneous segments without discarding successful batch results.
* **Code Pointers**:
  * Translation failure logging and tracking: [main/helpers/fileProcessor.ts:193-200]()

Sources:
* [main/helpers/fileProcessor.ts:193-200]()

### Fallback Chain
* **Definition**: An automatic provider redundancy sequence where an active translation or ASR instance, upon encountering rate limits or failures, falls through to pre-configured backup provider IDs of the same type.
* **Code Pointers**:
  * Provider fallback configuration: [types/provider.ts:38-39]()
  * Translate parameter dispatch: [main/helpers/fileProcessor.ts:145-179]()

Sources:
* [types/provider.ts:38-39]()
* [main/helpers/fileProcessor.ts:145-179]()

### Glossary Resolution
* **Definition**: The dynamic injection and matching of domain-specific terminology glossaries into system prompt placeholders (`${glossary}`) prior to dispatching translation requests to AI providers.
* **Code Pointers**:
  * Historical prompt templates with glossary variables: [types/provider.ts:191-194]()
  * Default prompt template expansion: [types/provider.ts:221-221]()

Sources:
* [types/provider.ts:191-221]()

---

## 5. Engines, Runtimes, and Hardware Acceleration

### Sherpa-onnx
* **Definition**: An open-source speech recognition and text-to-speech engine family utilized for offline transcription (FunASR, Qwen3-ASR, FireRedASR, Parakeet) and local TTS generation.
* **Code Pointers**:
  * Sherpa engine identifier checks: [scripts/test-engine-units.ts:174-174]()
  * Recognizer configuration builders: [scripts/test-engine-units.ts:123-128]()

Sources:
* [scripts/test-engine-units.ts:123-128]()
* [scripts/test-engine-units.ts:174-174]()

### Parked Runtime
* **Definition**: A runtime process management state where previous Python environment slots are held or swapped out during dynamic engine variant switching (e.g., switching between CPU and CUDA environments).
* **Code Pointers**:
  * Runtime parking and slot disposal planning: [scripts/test-engine-units.ts:33-36]()

Sources:
* [scripts/test-engine-units.ts:33-36]()

### Protocol Version
* **Definition**: A version compatibility contract regulating communication between the Electron main process and embedded Python engine workers, checked during installation and startup gatekeeping.
* **Code Pointers**:
  * Protocol support and version limits: [scripts/test-engine-units.ts:28-31]()

Sources:
* [scripts/test-engine-units.ts:28-31]()

### CoreML mlmodelc
* **Definition**: Apple's compiled model format for Neural Engine and GPU acceleration on macOS, requiring a one-time compilation phase upon first execution.
* **Code Pointers**:
  * First-run compilation UI hint constants: [renderer/public/locales/zh/common.json:191-192]()

Sources:
* [renderer/public/locales/zh/common.json:191-192]()

### Outcome Presets
* **Definition**: Configuration mapping that resolves effective user settings into final display and subtitle generation outcomes (such as bilingual formatting or formatting options).
* **Code Pointers**:
  * Outcome resolution helpers: [scripts/test-engine-units.ts:170-176]()

Sources:
* [scripts/test-engine-units.ts:170-176]()

### Voice Clone
* **Definition**: Zero-shot voice cloning capabilities leveraging reference audio transcription cascades (via ZipVoice, ElevenLabs, or Volcano Engine) to replicate speaker timbres for TTS dubbing.
* **Code Pointers**:
  * Voice clone workflow integration and descriptions.

Sources:
* [README.md:81-81]()

---
*Sources:*
* [README.md]()
* [scripts/test-engine-units.ts]()
* [main/helpers/fileProcessor.ts]()
* [types/provider.ts]()
* [main/helpers/ipcHandlers.ts]()
* [renderer/public/locales/zh/common.json]()