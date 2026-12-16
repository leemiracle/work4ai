<!-- source: DeepWiki mcp.deepwiki.com · repo moeru-ai/airi · page 6 Glossary · fetched 2026-11-19 -->

# Glossary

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
- [packages/i18n/src/locales/en/settings.yaml](packages/i18n/src/locales/en/settings.yaml)
- [packages/i18n/src/locales/es/server/auth.yaml](packages/i18n/src/locales/es/server/auth.yaml)
- [packages/i18n/src/locales/es/settings.yaml](packages/i18n/src/locales/es/settings.yaml)
- [packages/i18n/src/locales/fr/settings.yaml](packages/i18n/src/locales/fr/settings.yaml)
- [packages/i18n/src/locales/ja/settings.yaml](packages/i18n/src/locales/ja/settings.yaml)
- [packages/i18n/src/locales/ko/settings.yaml](packages/i18n/src/locales/ko/settings.yaml)
- [packages/i18n/src/locales/ru/settings.yaml](packages/i18n/src/locales/ru/settings.yaml)
- [packages/i18n/src/locales/vi/settings.yaml](packages/i18n/src/locales/vi/settings.yaml)
- [packages/i18n/src/locales/zh-Hans/settings.yaml](packages/i18n/src/locales/zh-Hans/settings.yaml)
- [packages/i18n/src/locales/zh-Hant/settings.yaml](packages/i18n/src/locales/zh-Hant/settings.yaml)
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



This page is a LEAF page. It provides definitions of codebase-specific terms, jargon, and abbreviations that an onboarding engineer needs to know when working with the AIRI codebase. It maps natural language concepts and domain terminology to specific code entities, package names, and architectural patterns.

Sources: [README.md:15-17](), [pnpm-workspace.yaml:23-32]()

---

## Core Concepts

### AIRI
**A**rtificial **I**ntelligence **R**eality **I**nterface. The overarching project name for the AI-powered virtual character/companion system [README.md:15-15](). It aims to recreate virtual characters like Neuro-sama and bring them into the real world [README.md:17-17]().

Sources: [README.md:15-15](), [README.md:17-17]()

### Stage
The top-level application environment and deployment target. AIRI organizes its frontend applications into distinct "Stages":
*   **Stage Web**: The browser-based interface, defined under `apps/stage-web` [apps/stage-web/package.json:2-2]().
*   **Stage Tamagotchi**: The Electron-based desktop application, defined under `apps/stage-tamagotchi` [apps/stage-tamagotchi/package.json:2-2]().
*   **Stage Pocket**: The mobile application powered by Capacitor, typically found under `apps/stage-pocket`.
*   **Kirie**: The host runtime utilizing CEF WebView via Kirie addons for native desktop rendering [pnpm-workspace.yaml:23-32](). This is specifically `apps/stage-tamagotchi-kirie`.

Sources: [apps/stage-web/package.json:2-2](), [apps/stage-tamagotchi/package.json:2-2](), [pnpm-workspace.yaml:23-32]()

### Consciousness (Module)
The Large Language Model (LLM) orchestration layer. It is responsible for processing incoming context and generating text responses. In the UI state layer, it is managed via Pinia stores and integrates with inference adapters [packages/stage-ui/package.json:50-58](). It utilizes `@xsai` for model generation and streaming [packages/stage-ui/package.json:141-147]().

Sources: [packages/stage-ui/package.json:50-58](), [packages/stage-ui/package.json:141-147]()

### Spark Protocol
A specialized communication protocol used for autonomous behavior (`spark:notify`, `spark:command`), allowing characters to react to environment changes or trigger internal actions without direct user input. This is part of the character orchestrator system.

Sources: [pnpm-workspace.yaml:23-32]()

### Character Card (CCC)
Refers to the **Character Card Spec v3** implementation (`@proj-airi/ccc`), which standardizes the schema for defining an AI persona, including greeting messages, personality descriptions, and metadata [packages/stage-ui/package.json:95-95]().

Sources: [packages/stage-ui/package.json:95-95]()

### Flux
A virtual currency and usage credit system used for billing AI service consumption. In user settings, it exposes configuration elements for balance checking and recharging [packages/i18n/src/locales/zh-Hans/settings.yaml:49-50](). This is often displayed in the onboarding flow [packages/i18n/src/locales/en/settings.yaml:55-56]().

Sources: [packages/i18n/src/locales/zh-Hans/settings.yaml:49-50](), [packages/i18n/src/locales/en/settings.yaml:55-56]()

---

## Package Glossary

| Package Name | Description | Key Code Entities |
| :--- | :--- | :--- |
| `@proj-airi/stage-ui` | Primary UI library containing Vue components, Pinia stores, and composables shared across web and desktop. | `useChatStore` [packages/stage-ui/package.json:50-58]() |
| `@proj-airi/server-runtime` | Backend logic for AIRI, providing WebSocket communication and module registry. | `AiriServer` [apps/stage-tamagotchi/package.json:113-113]() |
| `@proj-airi/server-sdk` | Client-side SDK for interacting with the AIRI backend server. | `AiriClient` [apps/stage-tamagotchi/package.json:114-114]() |
| `@xsai` | Lightweight AI provider wrappers for LLM, TTS, and STT inference. | `ChatProvider` [apps/stage-tamagotchi/package.json:151-154]() |
| `@moeru/eventa` | Event-driven communication library used for IPC and cross-window synchronization. | `createContext` [apps/stage-tamagotchi/package.json:91-91]() |
| `@ergosphere-it/electron` | A dependency injection framework used in the Electron main process for service initialization. | `lifecycle` [apps/stage-tamagotchi/package.json:43-43]() |

Sources: [apps/stage-tamagotchi/package.json:43-43](), [apps/stage-tamagotchi/package.json:91-91](), [apps/stage-tamagotchi/package.json:113-114](), [apps/stage-tamagotchi/package.json:151-154](), [packages/stage-ui/package.json:50-58]()

---

## AI & Audio Terminology

### VAD (Voice Activity Detection)
The subsystem used to detect when a user starts and stops speaking. AIRI uses `@ricky0123/vad-web` and Silero VAD via ONNX Runtime (`onnxruntime-web`) for audio boundary detection [pnpm-lock.yaml:2709-2709]() [apps/stage-web/package.json:85-85]().

Sources: [pnpm-lock.yaml:2709-2709](), [apps/stage-web/package.json:85-85]()

### TTS & STT
*   **TTS (Text-to-Speech)**: Speech synthesis module supporting ElevenLabs, Azure, VoiceVox, and local Kokoro options via `@xsai/generate-speech` [apps/stage-tamagotchi/package.json:151-151]().
*   **STT (Speech-to-Text)**: Transcription providers supporting Whisper and streaming transcription adapters, often using `@xsai-transformers/transcription` or `@xsai-apple-speech/transcription` [apps/stage-tamagotchi/package.json:145-145](), [apps/stage-tamagotchi/package.json:147-147]().

Sources: [apps/stage-tamagotchi/package.json:145-145](), [apps/stage-tamagotchi/package.json:147-147](), [apps/stage-tamagotchi/package.json:151-151]()

---

## Architectural Diagrams

### Natural Language to Code Entity Mapping: Chat & Audio Flow
This diagram bridges the conceptual audio-to-chat interaction space to the underlying code entities.

```mermaid
graph TD
    User["UserVoiceInput"] -- "AudioStream" --> VAD["packages/audio/src/vad/"]
    VAD -- "SpeechSegment" --> STT["packages/pipelines-audio/src/transcription/"]
    STT -- "TextString" --> ChatStore["packages/stage-ui/src/stores/ai/chat-llm/"]
    ChatStore -- "PromptContext" --> LLM["packages/provider-inference/src/providers/chat/"]
    LLM -- "StreamedText" --> TTS["packages/provider-inference/src/providers/speech/"]
    TTS -- "AudioBuffer" --> LipSync["packages/model-driver-lipsync/"]
    LipSync -- "Visemes" --> Renderer["packages/stage-ui-live2d/ or packages/stage-ui-three/"]
```
Sources: [packages/stage-ui/package.json:50-61](), [apps/stage-web/package.json:44-46](), [apps/stage-tamagotchi/package.json:108-108](), [packages/stage-ui/package.json:104-104](), [packages/stage-ui/package.json:107-107](), [packages/stage-ui/package.json:112-112]()

### System Mapping: Desktop Tamagotchi Architecture
This diagram maps runtime components in the desktop Electron/Kirie environment to their package identifiers.

```mermaid
graph LR
    subgraph MainProcess["Electron Main Process"]
        MainEntry["apps/stage-tamagotchi/src/main/index.ts"]
        DI["@ergosphere-it/electron"]
        IPCMain["@moeru/eventa"]
    end

    subgraph RendererProcess["Electron Renderer Process"]
        UI["@proj-airi/stage-ui"]
        Store["Pinia Stores"]
        IPCRenderer["@moeru/eventa"]
    end

    MainEntry -- "boot" --> DI
    MainEntry -- "setup" --> IPCMain
    IPCMain <--- "eventa IPC" ---> IPCRenderer
    IPCRenderer --- UI
    UI --- Store
```
Sources: [apps/stage-tamagotchi/package.json:43-43](), [apps/stage-tamagotchi/package.json:91-91](), [packages/stage-ui/package.json:2-2]()

---

## Minecraft Bot Specifics

### Brain
The central cognitive loop for the autonomous Minecraft agent, managing internal state, event prioritization, and decision-making cycles. This is typically found in `services/minecraft-bot/src/brain.ts`.

Sources: [pnpm-workspace.yaml:23-32]()

### JS Planner
A secure VM sandbox where the LLM generates and executes JavaScript control code for automated agent movement and interaction. This is implemented using `vieval` [pnpm-workspace.yaml:26-26]() and `vm2`.

Sources: [pnpm-workspace.yaml:26-26]()

### Safety Mechanisms
*   **No-Action Budget**: Prevents the bot from idling indefinitely by tracking turns without activity.
*   **Error Burst Guard**: Monitors error frequencies within a set window of turns to prevent runaway failure loops.

Sources: [pnpm-workspace.yaml:23-32]()

---

## Infrastructure & Backend

### MCP (Model Context Protocol)
AIRI implements MCP via `@modelcontextprotocol/sdk` to bridge AI agents with tools, home automation integrations, and system-level execution contexts [pnpm-lock.yaml:149-149](). This is used in `packages/stage-ui/src/tools/mcp.ts` [packages/stage-ui/package.json:48-48]().

Sources: [pnpm-lock.yaml:149-149](), [packages/stage-ui/package.json:48-48]()