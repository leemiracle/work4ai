<!-- source: DeepWiki mcp.deepwiki.com · repo moeru-ai/airi · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apps/stage-tamagotchi/package.json](apps/stage-tamagotchi/package.json)
- [apps/stage-web/package.json](apps/stage-web/package.json)
- [cspell.config.yaml](cspell.config.yaml)
- [docs/README.fr.md](docs/README.fr.md)
- [docs/README.ja-JP.md](docs/README.ja-JP.md)
- [docs/README.ko-KR.md](docs/README.ko-KR.md)
- [docs/README.md](docs/README.md)
- [docs/README.ru-RU.md](docs/README.ru-RU.md)
- [docs/README.vi.md](docs/README.vi.md)
- [docs/README.zh-CN.md](docs/README.zh-CN.md)
- [package.json](package.json)
- [packages/font-cjkfonts-allseto/package.json](packages/font-cjkfonts-allseto/package.json)
- [packages/font-departure-mono/package.json](packages/font-departure-mono/package.json)
- [packages/font-xiaolai/package.json](packages/font-xiaolai/package.json)
- [packages/memory-pgvector/package.json](packages/memory-pgvector/package.json)
- [packages/server-runtime/package.json](packages/server-runtime/package.json)
- [packages/server-sdk/package.json](packages/server-sdk/package.json)
- [packages/server-shared/package.json](packages/server-shared/package.json)
- [packages/stage-ui/package.json](packages/stage-ui/package.json)
- [packages/ui-loading-screens/package.json](packages/ui-loading-screens/package.json)
- [packages/ui-transitions/package.json](packages/ui-transitions/package.json)
- [packages/ui/package.json](packages/ui/package.json)
- [packages/unocss-preset-fonts/package.json](packages/unocss-preset-fonts/package.json)
- [plugins/airi-plugin-web-extension/package.json](plugins/airi-plugin-web-extension/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)

</details>



This document provides a high-level introduction to Project AIRI, an AI-powered virtual companion and VTuber system. It describes the project's purpose, core capabilities, architectural components, and technology stack.

- For detailed information about the system architecture, see [Project Architecture](#1.1).
- For workspace organization and package dependencies, see [Monorepo Structure](#1.2).
- For core technologies and design patterns, see [Key Technologies and Design Patterns](#1.3).
- For environment setup instructions, see [Development Setup](#1.4).

Sources: [README.md:15-18](), [package.json:1-10]()

## What is AIRI?

AIRI (アイリ) is an open-source AI VTuber and virtual companion system inspired by Neuro-sama. It enables users to interact with AI-powered virtual characters capable of chatting, playing games, and operating across multiple platforms, including web browsers, desktop applications, and mobile devices.

Key features include:

- **Conversational AI**: Real-time chat powered by multiple large language model (LLM) providers accessed via the `xsAI` abstraction layer.
- **Game Playing**: Autonomous Minecraft agents using `mineflayer` and related packages.
- **Multi-Platform Presence**: Applications targeting web browsers (`apps/stage-web`), desktop (`apps/stage-tamagotchi`), and mobile devices (`apps/stage-pocket`).
- **Character Rendering**: Support for diverse character models like Live2D, Spine, MMD, and VRM 3D through specialized rendering packages.
- **Voice Interaction**: Integrated voice activity detection, speech-to-text (STT) transcription, and text-to-speech (TTS) synthesis pipelines.

Sources: [README.md:15-18](), [packages/stage-ui/package.json:72-135](), [apps/stage-tamagotchi/package.json:60-80]()

---

## Core System Architecture

AIRI comprises multiple layered subsystems working collectively to deliver a seamless AI companion experience across various platforms.

Diagram: AIRI Core System Components
```mermaid
graph TB
    subgraph "UserInterfaces"
        AppWeb["apps/stage-web"]
        AppTamagotchi["apps/stage-tamagotchi"]
        AppPocket["apps/stage-pocket"]
    end

    subgraph "CorePackages"
        PackageStageUI["packages/stage-ui"]
        PackageServerSDK["packages/server-sdk"]
        PackageServerRuntime["packages/server-runtime"]
    end

    subgraph "AIProviderIntegration"
        XSaiGenText["@xsai/generate-text"]
        XSaiStreamText["@xsai/stream-text"]
    end

    subgraph "CharacterRenderers"
        StageUILive2D["packages/stage-ui-live2d"]
        StageUIThree["packages/stage-ui-three"]
        StageUISpine["packages/stage-ui-spine"]
        StageUIMMD["packages/stage-ui-mmd"]
    end

    AppWeb --> PackageStageUI
    AppTamagotchi --> PackageStageUI
    AppPocket --> PackageStageUI

    PackageStageUI --> PackageServerSDK
    PackageStageUI --> XSaiGenText
    PackageStageUI --> StageUILive2D
    PackageStageUI --> StageUIThree
    PackageStageUI --> StageUISpine
    PackageStageUI --> StageUIMMD

    PackageServerSDK --> PackageServerRuntime
```
Sources: [package.json:28-34](), [packages/stage-ui/package.json:1-120]()

This layered modularity allows easy integration of AI providers, supports various character models, and separates core UI components from runtime server and SDK layers.

---

## Primary Applications

AIRI offers multiple main application variants tailored for different environments and user needs.

Diagram: Application Runtimes and Code Entities
```mermaid
graph LR
    subgraph "BrowserRuntime"
        AppWeb["apps/stage-web"]
        Vite["vite"]
    end

    subgraph "DesktopRuntime"
        AppTamagotchi["apps/stage-tamagotchi"]
        Electron["electron"]
        MoeruEventa["@moeru/eventa"]
    end

    subgraph "MobileRuntime"
        AppPocket["apps/stage-pocket"]
        CapacitorCore["@capacitor/core"]
    end

    AppWeb --> Vite
    AppTamagotchi --> Electron
    AppTamagotchi --> MoeruEventa
    AppPocket --> CapacitorCore
```
Sources: [apps/stage-web/package.json:1-25](), [apps/stage-tamagotchi/package.json:39-100](), [pnpm-workspace.yaml:21-30]()

### Stage Web
A browser-based application built with modern web technologies, running fully in-browser with Progressive Web App (PWA) capabilities. Facilitates interactive virtual character experience accessible via standard web browsers.

See [Stage Web (Browser)](#2.1) for details.

### Stage Tamagotchi
An Electron-based desktop application providing deep native integrations such as voice activity detection and transcription plugins for more responsive and feature-rich interactions.

- Uses `@moeru/eventa` for type-safe inter-process communication (IPC) between Electron main and renderer processes.
- Supports native audio processing capabilities for voice input and transcription.

See [Stage Tamagotchi (Desktop)](#2.2) for details.

### Stage Pocket
Mobile application for iOS and Android built on Capacitor, wrapping web technologies with mobile native bridges to enable AIRI’s AI companion experience on smartphones.

See [Stage Pocket (Mobile)](#2.3) for details.

Sources: [apps/stage-web/package.json:1-25](), [apps/stage-tamagotchi/package.json:39-100](), [pnpm-workspace.yaml:21-30]()

---

## Shared Core and Communication

The package `@proj-airi/stage-ui` (`packages/stage-ui`) constitutes the shared foundational UI layer used by all AIRI applications. It includes UI components, state stores with Pinia, and composables for common behavior.

Real-time communication and server-client interactions rely on the `server-runtime` and `server-sdk` packages, which implement WebSocket-based architectures using the `crossws` library for efficient messaging.

For details, see [stage-ui Package Overview](#3.1) and [Real-time Communication](#3.4).

Sources: [packages/stage-ui/package.json:1-120](), [packages/server-runtime/package.json:1-53](), [packages/server-sdk/package.json:1-46]()

---

## Bridging Natural Language and Code Entities

Below are two diagrams illustrating how AIRI’s natural language system components map to codebase entities, facilitating navigation and understanding.

Diagram: Natural Language AI Conversational System to Code Entity Mapping
```mermaid
graph LR
    NLInput["UserInputAndAIResponse"] --> XSaiAbstraction["xsAI abstraction layer"]
    XSaiAbstraction --> LLMProviders["LLM Providers OpenAI Anthropic Ollama"]
    LLMProviders -->|invoke| ProviderInference["@proj-airi/provider-inference"]

    UserInterface["User Interface"] -->|uses| StageUI["@proj-airi/stage-ui"]
    UserInterface -->|calls| ChatLifecycle["Chat Lifecycle and Hooks"]
```
Sources: [package.json:1-34](), [packages/stage-ui/package.json:1-120]()

Diagram: Natural Language Real-Time Communication to Code Mapping
```mermaid
graph LR
    WSMessages["WebSocket Messages chat context spark"] -->|handled by| ServerRuntime["server-runtime packages/server-runtime"]
    ServerRuntime -->|exposes SDK| ServerSDK["server-sdk packages/server-sdk"]
    ServerSDK -->|used by| AppFrontends["apps/stage-web stage-tamagotchi"]
    IPCComm["IPC communication"] -->|via| MoeruEventa["@moeru/eventa"]
    MultiWindow["Multi-window coordination"] -->|via| PiniaSynced["pinia-plugin-synced plus BroadcastChannel"]
```
Sources: [packages/server-runtime/package.json:1-53](), [packages/server-sdk/package.json:1-46]()

---

This overview introduces the main pillars of AIRI as an AI companion system spanning multiple platforms with extensible AI models, real-time communication infrastructure, and rich character rendering. Further details on architecture, monorepo structure, key technologies, and setup instructions are covered in the linked child pages.

Sources: [README.md:15-18](), [package.json:1-34](), [apps/stage-web/package.json:1-25](), [apps/stage-tamagotchi/package.json:1-100](), [packages/stage-ui/package.json:1-120](), [packages/server-runtime/package.json:1-53](), [packages/server-sdk/package.json:1-46](), [pnpm-workspace.yaml:21-30]()

---

