<!-- source: DeepWiki mcp.deepwiki.com · repo moeru-ai/airi · page 3 Core Packages · fetched 2026-11-19 -->

# Core Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/stage-tamagotchi/package.json](apps/stage-tamagotchi/package.json)
- [apps/stage-web/package.json](apps/stage-web/package.json)
- [cspell.config.yaml](cspell.config.yaml)
- [package.json](package.json)
- [packages/font-cjkfonts-allseto/package.json](packages/font-cjkfonts-allseto/package.json)
- [packages/font-departure-mono/package.json](packages/font-departure-mono/package.json)
- [packages/font-xiaolai/package.json](packages/font-xiaolai/package.json)
- [packages/memory-pgvector/package.json](packages/memory-pgvector/package.json)
- [packages/server-runtime/package.json](packages/server-runtime/package.json)
- [packages/server-sdk/package.json](packages/server-sdk/package.json)
- [packages/server-shared/package.json](packages/server-shared/package.json)
- [packages/stage-ui/histoire.config.ts](packages/stage-ui/histoire.config.ts)
- [packages/stage-ui/package.json](packages/stage-ui/package.json)
- [packages/stage-ui/src/components/index.ts](packages/stage-ui/src/components/index.ts)
- [packages/stage-ui/src/stores/index.ts](packages/stage-ui/src/stores/index.ts)
- [packages/stage-ui/src/stores/settings/controls-island.ts](packages/stage-ui/src/stores/settings/controls-island.ts)
- [packages/stage-ui/src/stores/settings/index.ts](packages/stage-ui/src/stores/settings/index.ts)
- [packages/ui-loading-screens/package.json](packages/ui-loading-screens/package.json)
- [packages/ui-panes/README.md](packages/ui-panes/README.md)
- [packages/ui-panes/env.d.ts](packages/ui-panes/env.d.ts)
- [packages/ui-panes/package.json](packages/ui-panes/package.json)
- [packages/ui-panes/src/index.ts](packages/ui-panes/src/index.ts)
- [packages/ui-panes/src/workbench/index.ts](packages/ui-panes/src/workbench/index.ts)
- [packages/ui-panes/src/workbench/workbench-tab.vue](packages/ui-panes/src/workbench/workbench-tab.vue)
- [packages/ui-panes/src/workbench/workbench.story.vue](packages/ui-panes/src/workbench/workbench.story.vue)
- [packages/ui-panes/src/workbench/workbench.vue](packages/ui-panes/src/workbench/workbench.vue)
- [packages/ui-panes/tsconfig.json](packages/ui-panes/tsconfig.json)
- [packages/ui-transitions/package.json](packages/ui-transitions/package.json)
- [packages/ui/package.json](packages/ui/package.json)
- [packages/unocss-preset-fonts/package.json](packages/unocss-preset-fonts/package.json)
- [plugins/airi-plugin-web-extension/package.json](plugins/airi-plugin-web-extension/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)

</details>



This page provides a high-level overview of the core shared packages powering all AIRI applications and runtimes. Located predominantly in the `packages/` directory, these modules supply foundational UI components, AI provider integrations, real-time communication protocols, audio pipelines, character rendering drivers, and persistent storage mechanisms.

For deep technical details, implementation specifics, and API references, refer to the respective child pages linked in each section below.

---

## Package Organization and Workspace Architecture

AIRI’s monorepo is managed using a `pnpm` workspace, defined in `pnpm-workspace.yaml`, organizing shared libraries, applications, and plugins in a modular fashion. Dependency versions are centrally controlled via workspace catalogs, ensuring consistent versions across the codebase [pnpm-workspace.yaml:1-45]().

The shared core packages are structured to optimize reusability and separation of concerns, forming distinct layers such as UI, communication, audio processing, character systems, and storage.

Title: AIRI Package Dependency Graph
```mermaid
graph TB
    subgraph "Frontend Applications"
        StageWeb["@proj-airi/stage-web"]
        StageTamagotchi["@proj-airi/stage-tamagotchi"]
    end
    
    subgraph "Frontend Core Packages"
        StageUI["@proj-airi/stage-ui"]
        UI["@proj-airi/ui"]
        StageLayouts["@proj-airi/stage-layouts"]
        StagePages["@proj-airi/stage-pages"]
    end
    
    subgraph "Communication Layer"
        ServerSDK["@proj-airi/server-sdk"]
        ServerRuntime["@proj-airi/server-runtime"]
        ServerShared["@proj-airi/server-shared"]
    end
    
    subgraph "Storage & Memory"
        DrizzleDuckDB["@proj-airi/drizzle-duckdb-wasm"]
        PGLite["@electric-sql/pglite"]
        PGVector["@electric-sql/pglite-pgvector"]
    end
    
    subgraph "Character & Media"
        Audio["@proj-airi/audio"]
        PipelinesAudio["@proj-airi/pipelines-audio"]
        ModelDriverLipsync["@proj-airi/model-driver-lipsync"]
        StageUILive2D["@proj-airi/stage-ui-live2d"]
        StageUIThree["@proj-airi/stage-ui-three"]
        StageUISpine["@proj-airi/stage-ui-spine"]
        StageUIMMD["@proj-airi/stage-ui-mmd"]
        StageUITachie["@proj-airi/stage-ui-tachie"]
    end

    StageWeb --> StageUI
    StageTamagotchi --> StageUI
    
    StageUI --> UI
    StageUI --> StageLayouts
    StageUI --> StagePages
    StageUI --> ServerSDK
    StageUI --> DrizzleDuckDB
    StageUI --> Audio
    StageUI --> PipelinesAudio
    StageUI --> ModelDriverLipsync
    StageUI --> StageUILive2D
    StageUI --> StageUIThree
    StageUI --> StageUISpine
    StageUI --> StageUIMMD
    StageUI --> StageUITachie
    
    ServerSDK --> ServerShared
    ServerRuntime --> ServerShared
```

Sources: [pnpm-workspace.yaml:1-57](), [packages/stage-ui/package.json:1-108](), [apps/stage-tamagotchi/package.json:30-81](), [apps/stage-web/package.json:30-110](), [packages/server-sdk/package.json:1-46](), [packages/server-runtime/package.json:1-53](), [packages/server-shared/package.json:1-42]()

---

## Communication and Server Subsystems

AIRI's communication system bridges frontend applications with backend runtimes and plugins via strongly-typed event contracts. This layer relies on WebSocket channels for real-time bidirectional communication.

Core server-related packages include:
- `@proj-airi/server-sdk`: Client-side SDK for interacting with AIRI server components [packages/server-sdk/package.json:1-6]().
- `@proj-airi/server-runtime`: Backend runtime environments implementing AIRI services [packages/server-runtime/package.json:1-6]().
- `@proj-airi/server-shared`: Shared types and utilities for server components [packages/server-shared/package.json:1-6]().

Title: Communication Layer Entity Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        ClientApp["Client Application UI"]
        ServerCore["Server Runtime Logic"]
        ProtocolDef["Event Protocol Definitions"]
    end

    subgraph "Code Entity Space"
        SDK["@proj-airi/server-sdk"]
        Runtime["@proj-airi/server-runtime"]
        Shared["@proj-airi/server-shared"]
    end

    ClientApp --> SDK
    ServerCore --> Runtime
    ProtocolDef --> Shared

    SDK --> Runtime
    SDK -->|"Uses types and utilities"| Shared
    Runtime -->|"Implements server logic conforming to"| Shared
```

Sources: [packages/server-sdk/package.json:1-46](), [packages/server-runtime/package.json:1-53](), [packages/server-shared/package.json:1-42]()

---

## Shared Package Overview by Subsystem

### 3.1 stage-ui Package Overview

This package is the main UI foundation for AIRI’s stage applications. It contains core Vue 3 components, Pinia stores, composables, and features supporting stage pages, layouts, and shared utilities. It integrates effectful composables, AI inference adapters, and provider abstractions to deliver interactive UI and chat scenarios.

For comprehensive details, see the child page [stage-ui Package Overview](#3.1).

Sources: [packages/stage-ui/package.json:1-61]()

---

### 3.2 AI Provider System

AIRI supports over 40 AI providers across LLM (Large Language Models), Text-to-Speech (TTS), and Speech-to-Text (STT) categories through the `provider-inference` package and related provider modules.

This provider system handles metadata, configuration, authentication credentials, capability detection, and dynamic routing to supported AI services like OpenAI, Anthropic, Ollama, ElevenLabs, Azure, VoiceVox, and native transcription options.

For implementation and provider details, consult the [AI Provider System](#3.2) page.

Sources: [packages/stage-ui/package.json:99-105]()

---

### 3.3 Chat Orchestration

The chat orchestration system manages message lifecycle, session stores, chat history UI, and interaction with AI providers. It supports tool calling, the Model Context Protocol (MCP) for tool execution, context management with runtime prompt injection, and multi-step agentic patterns.

See [Chat Orchestration](#3.3) for architecture and operational flow within AIRI chat.

Sources: [packages/stage-ui/package.json:47-57]()

---

### 3.4 Real-time Communication

Built atop WebSocket protocols, the real-time communication subsystem synchronizes server and multiple frontends using connection lifecycle management, event contracts, and broadcast synchronization techniques.

Built with packages like `server-runtime`, `server-sdk`, `better-ws`, and `server-shared`, it supports multi-window coordination via technologies such as BroadcastChannel and Web Locks API.

Details are covered in [Real-time Communication](#3.4).

Sources: [packages/server-runtime/package.json:41-52]()

---

### 3.5 Audio Processing Pipeline

This subsystem implements a voice input pipeline including Voice Activity Detection (VAD) with `@ricky0123/vad-web` and Silero ORT, streaming and batch speech recognition using Whisper adapters, and text-to-speech synthesis with SSML and emotional lip sync integration.

Packages involved include `@proj-airi/audio`, `@proj-airi/pipelines-audio`, and `@proj-airi/stream-kit`.

Refer to the [Audio Processing Pipeline](#3.5) page for details.

Sources: [apps/stage-web/package.json:30-47]()

---

### 3.6 Character Systems

AIRI supports complex visual characters rendered with multiple graphical systems:

- Live2D: 2D model loading, zip/OPFS handling, and motion mapping.
- VRM 3D: Integration with TresJS and Three.js for 3D avatars.
- Spine, MMD, Tachie: Additional skeletal and sprite animation systems.
- MediaPipe face tracking: Real-time facial expression driving models.

These systems are coordinated by the character orchestrator, supporting autonomous behavior with the spark protocol for notifications and commands.

Title: Character System Entity Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        AvatarRendering["Character Visual Rendering"]
        MotionTracking["Facial and Motion Tracking"]
        AutonomousBehavior["Character Event Coordination"]
    end

    subgraph "Code Entity Space"
        Live2DPkg["@proj-airi/stage-ui-live2d"]
        ThreePkg["@proj-airi/stage-ui-three"]
        MediaPipePkg["@proj-airi/model-driver-mediapipe"]
        StageUIPkg["@proj-airi/stage-ui"]
    end

    AvatarRendering --> Live2DPkg
    AvatarRendering --> ThreePkg
    MotionTracking --> MediaPipePkg
    AutonomousBehavior --> StageUIPkg
```

Details appear in the [Character Systems](#3.6) page.

Sources: [packages/stage-ui/package.json:100-112]()

---

### 3.7 Internationalization (i18n)

A modular localization framework powers 9 languages across settings, stage UI, tamagotchi, docs, and authentication namespaces. It utilizes YAML-based structure files and Crowdin integration for translation workflow.

For comprehensive details, see [Internationalization (i18n)](#3.7).

Sources: [packages/stage-ui/package.json:98]()

---

### 3.8 Data Storage and Databases

The storage architecture employs technologies like DuckDB WASM, ElectricSQL PGLite, pgvector, and Drizzle ORM to support efficient client and server vector memory storage and database interactions.

See the [Data Storage and Databases](#3.8) page for information.

Sources: [packages/stage-ui/package.json:94](), [packages/memory-pgvector/package.json:22-27]()

---

### 3.9 UI Component Library

The `@proj-airi/ui` package and its companions (`ui-transitions`, `ui-loading-screens`, `unocss-preset-fonts`) provide reusable UI elements, form components (combobox, select, field), RadioCardManySelect, VoiceCardManySelect, and comprehensive styling systems.

This library supports consistent look and feel across AIRI’s UI layers.

For more, see [UI Component Library](#3.9).

Sources: [packages/ui/package.json:1-35]()

---

### 3.10 Plugin System

This system comprises the plugin SDK, plugin protocol, and lifecycle management, allowing AIRI to be dynamically extended via external plugins and integrations.

Key packages include `@proj-airi/plugin-sdk`, `plugin-protocol`, and `plugin-sdk-tamagotchi`.

Details are in [Plugin System](#3.10).

Sources: [packages/server-shared/package.json:40]()

---

### 3.11 Character Card Specification (CCC)

The CCC package implements the Character Card Spec v3, enabling structured AI character persona definitions, greetings, and extension mechanisms via the `airi-card` store.

For full specs and usage, see [Character Card Specification (CCC)](#3.11).

Sources: [packages/stage-ui/package.json:90]()

---

### 3.12 Screenshot and Documentation Capture (Vishot)

Vishot packages provide automated screenshot capture and documentation generation workflows using runtime runners and scenario definitions, supporting both browser and Electron environments.

See [Screenshot and Documentation Capture (Vishot)](#3.12) for further reading.

Sources: [package.json:45-68]()

---

### 3.13 Onboarding, Auth and Account UI

This includes onboarding dialogues, authentication stores and libraries, linked accounts management, profile switching, and sign-in pages that operate consistently across web, desktop, and mobile.

For implementation specifics, see [Onboarding, Auth and Account UI](#3.13).

Sources: [packages/stage-ui/package.json:144]()

---

### 3.14 Developer Tools and Diagnostics

Developer tooling includes pages and utilities such as performance playgrounds, IO tracing, plugin host debug, vision/screen capture, and widget invocation tracing. These tools run within `stage-shared`.

For details, consult [Developer Tools and Diagnostics](#3.14).

Sources: [packages/stage-ui/package.json:107]()

---

End of core packages overview.

Sources:  
[package.json:1-117](), [pnpm-workspace.yaml:1-60](),  
[packages/stage-ui/package.json:1-108](), [apps/stage-tamagotchi/package.json:30-81](),  
[apps/stage-web/package.json:30-110](), [packages/server-sdk/package.json:1-46](),  
[packages/server-runtime/package.json:1-53](), [packages/server-shared/package.json:1-42](),  
[packages/ui/package.json:1-35](), [packages/memory-pgvector/package.json:1-31]()

---

