<!-- source: DeepWiki mcp.deepwiki.com · repo nextai-translator/nextai-translator · page 3 Core Features · fetched 2026-11-19 -->

# Core Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/common/components/Translator.tsx](src/common/components/Translator.tsx)
- [src/common/i18n/locales/en/translation.json](src/common/i18n/locales/en/translation.json)
- [src/common/i18n/locales/zh-Hans/translation.json](src/common/i18n/locales/zh-Hans/translation.json)
- [src/common/i18n/locales/zh-Hant/translation.json](src/common/i18n/locales/zh-Hant/translation.json)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the core features available in nextai-translator. These features form the foundation of the application's translation and text processing capabilities, available across all deployment platforms (desktop, browser extension, userscript).

For detailed information about specific feature implementations, see:
- [Translation System](#3.1) — How translation requests work, prompt generation, and streaming responses.
- [AI Provider Integration](#3.2) — Abstract engine architecture and integration with OpenAI, Gemini, Claude, Ollama, and others.
- [Language Detection and Management](#3.3) — Language code system, detection engines, and configurations.
- [Settings and Configuration](#3.4) — Settings UI, configuration persistence, and user preferences.
- [Action System](#3.5) — Custom actions, prompt templates, and user-defined translation modes.
- [History and Vocabulary](#3.6) — Translation history, vocabulary collection, and data persistence with IndexedDB.

For platform-specific features (OCR, Writing Assistant, Global Hotkeys), see [Desktop Application (Tauri)](#4).

---

## Feature Overview

The application provides six primary feature categories that work together to deliver translation and text processing capabilities:

| Feature Category | Key Components | Storage | Platform Availability |
|-----------------|----------------|---------|----------------------|
| Translation System | `translate()`, `TranslateMode`, streaming | Memory/Cache | All platforms |
| AI Provider Integration | `getEngine()`, `AbstractEngine`, 7+ providers | Settings | All platforms |
| Language Management | `detectLang()`, 55 languages, 4 detection engines | Settings | All platforms |
| Action System | `actionService`, custom prompts, `Action` DB table | IndexedDB | All platforms |
| History & Vocabulary | `historyService`, `vocabularyService`, collections | IndexedDB | All platforms |
| Text-to-Speech | `speakTextAudio()`, EdgeTTS, WebSpeech, Local | Settings | All platforms |

Sources: [src/common/components/Translator.tsx:1-200](), [src/common/translate.ts:1-50](), [src/common/services/history.ts:1-20]()

---

## Core Feature Architecture

The following diagram illustrates how core features interact within the main `Translator` component and associated services.

### System Interaction Diagram
```mermaid
graph TB
    subgraph "UI Layer (Translator.tsx)"
        Editor["editorRef (HTMLTextAreaElement)"]
        State["Translator State (Jotai/Zustand)"]
        ActionUI["ActionManager Component"]
    end
    
    subgraph "Orchestration"
        TranslateFn["translate() function"]
        LangDetect["detectLang()"]
    end
    
    subgraph "Engines & Providers"
        EngineFactory["getEngine()"]
        ProviderImpl["AbstractEngine Implementations"]
    end
    
    subgraph "Data Services (Dexie)"
        DB[("IndexedDB")]
        History["historyService"]
        Vocab["vocabularyService"]
        ActionSvc["actionService"]
    end

    Editor --> LangDetect
    LangDetect --> TranslateFn
    TranslateFn --> EngineFactory
    EngineFactory --> ProviderImpl
    
    TranslateFn -.-> History
    TranslateFn -.-> Vocab
    ActionUI --> ActionSvc
    ActionSvc --> DB
    History --> DB
    Vocab --> DB
    State --> ActionUI
```
Sources: [src/common/components/Translator.tsx:500-1000](), [src/common/translate.ts:10-100](), [src/common/engines/index.ts:1-50](), [src/common/services/action.ts:1-6]()

---

## Translation Modes

The application supports distinct translation modes, each optimized for different text processing tasks. All modes utilize the same underlying AI provider infrastructure but apply different system prompts.

### Supported Modes

| Mode | Identifier | Purpose |
|------|-----------|---------|
| Translate | `translate` | Bidirectional language translation |
| Polish | `polishing` | Text refinement and improvement |
| Summarize | `summarize` | Content summarization |
| Analyze | `analyze` | Text analysis and breakdown |
| Explain Code | `explain-code` | Code explanation |
| Big Bang | `big-bang` | Content generation from prompts |

### Mode Configuration
Translation modes are represented as `Action` objects stored in IndexedDB. The `TranslateMode` type defines the valid identifiers used throughout the pipeline [src/common/translate.ts:17-17]().

Sources: [src/common/i18n/locales/en/translation.json:2-7](), [src/common/internal-services/db.ts:10-30]()

---

## Translation Data Flow

The following sequence diagram shows the complete data flow when a user initiates a translation via the `Translator` component.

### Translation Sequence
```mermaid
sequenceDiagram
    participant U as User
    participant T as Translator Component
    participant L as detectLang()
    participant P as translate() Pipeline
    participant E as AbstractEngine
    participant S as Streaming SSE

    U->>T: Input Text / Trigger
    T->>L: Detect Language
    L-->>T: langCode
    T->>P: translate(query, options)
    P->>E: getEngine(settings.provider)
    E->>S: fetchSSE(url, options)
    
    loop Chunks
        S-->>P: stream token
        P-->>T: onMessage(text)
        T-->>U: Update UI (Markdown/Latex)
    end
    
    P->>T: onFinished()
```
Sources: [src/common/components/Translator.tsx:860-950](), [src/common/translate.ts:100-250](), [src/common/engines/index.ts:30-60]()

---

## AI Provider Integration

The application abstracts AI provider integration through an engine architecture that supports multiple LLM services. This allows users to switch providers without changing application logic.

### Provider Architecture
Providers are managed by the `getEngine` factory [src/common/engines/index.ts:50-70](), which returns an implementation of `AbstractEngine`. Supported providers include OpenAI, Claude, Gemini, Ollama, and local models.

For detailed provider configuration and API integration, see [AI Provider Integration](#3.2).

Sources: [src/common/engines/index.ts:1-99](), [src/common/components/Translator.tsx:95-96]()

---

## Language Detection and Management

The application supports 55+ languages with automatic detection capabilities using multiple engines (Google, Baidu, Bing, and local `tinyld`).

### Automatic Target Selection
When in `translate` mode, the system automatically selects an appropriate target language based on the detected source. For example, if the source is Chinese, it defaults to English, otherwise it uses `settings.defaultTargetLanguage` [src/common/components/Translator.tsx:866-907]().

For comprehensive language configuration details, see [Language Detection and Management](#3.3).

Sources: [src/common/lang.ts:1-100](), [src/common/components/Translator.tsx:16-16]()

---

## Action System

The Action System enables users to create custom translation modes with personalized prompts. Actions are stored in IndexedDB and managed through the `ActionManager` component [src/common/components/ActionManager.tsx]().

### Custom Prompts
Users can define `rolePrompt` and `commandPrompt` for their actions. The system supports placeholders like `${sourceLang}` and `${targetLang}` which are interpolated during the translation pipeline.

For custom action creation and management, see [Action System](#3.5).

Sources: [src/common/services/action.ts:1-6](), [src/common/i18n/locales/en/translation.json:95-101]()

---

## History and Vocabulary Management

Translation history and vocabulary collections are persisted to IndexedDB using Dexie, providing cross-session data retention.

### Automatic Collection
When `settings.autoCollect` is enabled and the system detects a single word is being translated, it automatically adds the item to the vocabulary service [src/common/components/Translator.tsx:1061-1150]().

### Review and Export
- **Vocabulary**: Supports review counts, definitions, and context tracking.
- **Export**: Data can be exported to CSV via `exportToCsv()` [src/common/utils.ts:27-27]().

For detailed data persistence implementation, see [History and Vocabulary](#3.6).

Sources: [src/common/services/vocabulary.ts:1-7](), [src/common/services/history.ts:1-40](), [src/common/components/Vocabulary.tsx:1-100]()

---

## Text-to-Speech (TTS)

The application provides text-to-speech functionality for both original and translated text.

### TTS Providers
- **EdgeTTS**: High-quality cloud-based synthesis.
- **WebSpeech**: Native browser-based synthesis.
- **Local TTS**: Support for MeloTTS and Kokoro models (Desktop).

The `SpeakerIcon` component handles the UI state and triggers the synthesis pipeline [src/common/components/SpeakerIcon.tsx]().

For detailed TTS implementation, see [Text-to-Speech (TTS) System](#8).

Sources: [src/common/components/Translator.tsx:93-93](), [src/common/i18n/locales/en/translation.json:140-152]()

---

