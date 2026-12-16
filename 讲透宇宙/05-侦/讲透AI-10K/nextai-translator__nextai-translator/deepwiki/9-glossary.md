<!-- source: DeepWiki mcp.deepwiki.com · repo nextai-translator/nextai-translator · page 9 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-CN.md](README-CN.md)
- [README.md](README.md)
- [src-tauri/src/main.rs](src-tauri/src/main.rs)
- [src-tauri/src/utils.rs](src-tauri/src/utils.rs)
- [src-tauri/src/windows.rs](src-tauri/src/windows.rs)
- [src-tauri/src/writing.rs](src-tauri/src/writing.rs)
- [src/common/components/ActionForm.tsx](src/common/components/ActionForm.tsx)
- [src/common/components/Settings.tsx](src/common/components/Settings.tsx)
- [src/common/engines/abstract-openai.spec.ts](src/common/engines/abstract-openai.spec.ts)
- [src/common/engines/abstract-openai.ts](src/common/engines/abstract-openai.ts)
- [src/common/engines/azure.ts](src/common/engines/azure.ts)
- [src/common/engines/claude.ts](src/common/engines/claude.ts)
- [src/common/engines/cohere.ts](src/common/engines/cohere.ts)
- [src/common/engines/gemini.ts](src/common/engines/gemini.ts)
- [src/common/engines/kimi.ts](src/common/engines/kimi.ts)
- [src/common/engines/ollama.ts](src/common/engines/ollama.ts)
- [src/common/engines/openai.ts](src/common/engines/openai.ts)
- [src/common/engines/teamorouter.ts](src/common/engines/teamorouter.ts)
- [src/common/i18n/locales/en/translation.json](src/common/i18n/locales/en/translation.json)
- [src/common/i18n/locales/zh-Hans/translation.json](src/common/i18n/locales/zh-Hans/translation.json)
- [src/common/i18n/locales/zh-Hant/translation.json](src/common/i18n/locales/zh-Hant/translation.json)
- [src/common/lang/data.ts](src/common/lang/data.ts)
- [src/common/lang/index.ts](src/common/lang/index.ts)
- [src/common/openai-api-path.spec.ts](src/common/openai-api-path.spec.ts)
- [src/common/openai-api-path.ts](src/common/openai-api-path.ts)
- [src/common/translate.ts](src/common/translate.ts)
- [src/common/types.ts](src/common/types.ts)
- [src/common/utils.ts](src/common/utils.ts)
- [src/tauri/App.tsx](src/tauri/App.tsx)
- [src/tauri/bindings.ts](src/tauri/bindings.ts)
- [src/tauri/index.html](src/tauri/index.html)
- [src/tauri/utils.ts](src/tauri/utils.ts)

</details>



This page provides definitions for codebase-specific terms, technical jargon, and domain concepts used within the `nextai-translator` project. It serves as a reference for onboarding engineers to understand the implementation details and data flow associated with specific terminology.

## Core Domain Terms

### Action
A user-defined or built-in template that defines how the AI should process text. Actions include role prompts, command prompts, and placeholders like `${sourceLang}` and `${targetLang}` [src/common/translate.ts:4](). They are managed via the `actionService` [src/common/components/Settings.tsx:41]() and stored in the local database [src/common/internal-services/db.ts]().
*   **Implementation**: `Action` interface.
*   **UI**: `ActionManager` window [src-tauri/src/windows.rs:24]().

### TranslateMode
An enumeration defining the primary operation requested by the user. Supported modes include `translate`, `polishing`, `summarize`, `analyze`, `explain-code`, and `big-bang` [src/common/translate.ts:9](). The `big-bang` mode is unique as it handles specific article generation prompts [src/common/translate.ts:40-46]().

### QuoteProcessor
A utility class used to wrap and extract text during streaming AI responses to ensure that the translation output is clearly delimited from potential AI "chatter" or metadata [src/common/translate.ts:80](). It generates unique UUID-based tags (e.g., `<a1b2>... </a1b2>`) to wrap the target content [src/common/translate.ts:88-90]().

### Writing Assistant
A feature that allows users to translate text directly within other applications' input fields. It uses the `writing_command` [src-tauri/src/main.rs:51]() to trigger a workflow that captures existing text, translates it, and simulates keystrokes to replace the original text with the translation [src-tauri/src/writing.rs]().

---

## Technical Infrastructure

### Enigo
A cross-platform Rust library used for simulating keyboard and mouse input [src-tauri/src/utils.rs:5](). In this codebase, it is heavily utilized for the **Writing Assistant** and **Clipboard** operations to automate "Select All", "Copy", and "Paste" actions across different Operating Systems [src-tauri/src/utils.rs:22-33]().

### Specta
A library used to generate type-safe TypeScript bindings from Rust code. The generated bindings are located in `src/tauri/bindings.ts` [src-tauri/src/main.rs:56](), allowing the React frontend to call Rust commands with full type safety.

### IPC Server (Local)
A small `tiny_http` server launched within the Tauri backend [src-tauri/src/main.rs:139-161](). It listens for requests from external sources (like PopClip or SnipDo extensions) to trigger translation windows with specific text [src-tauri/src/main.rs:149-157]().

---

## Window Definitions

The application uses a multi-window architecture. Each window is identified by a unique string constant in the Rust backend [src-tauri/src/windows.rs:22-32]().

| Term | Code Identifier | Purpose |
| :--- | :--- | :--- |
| **Translator Window** | `TRANSLATOR_WIN_NAME` | The main UI for translation and chat interactions. |
| **Thumb Window** | `THUMB_WIN_NAME` | A small floating icon that appears near selected text to trigger translation. |
| **Inline Lookup** | `INLINE_LOOKUP_WIN_NAME` | A compact, minimalist window for quick word definitions. |
| **Writing Indicator** | `WRITING_INDICATOR_WIN_NAME` | A HUD (Heads-Up Display) showing translation progress during the Writing Assistant flow. |
| **Screenshot Window** | `SCREENSHOT_WIN_NAME` | A transparent overlay used for area selection during OCR. |

---

## Data Flow Diagrams

### From Natural Language Action to Code Execution
This diagram bridges the concept of a "User Action" (like clicking "Summarize") to the underlying code entities.

```mermaid
graph TD
    User["User clicks 'Summarize'"] -- "Triggers" --> UI["Settings.tsx / ActionForm.tsx"]
    UI -- "Fetches Action Template" --> DB["actionService (IndexedDB)"]
    DB -- "Returns Action Object" --> TM["translate() function in common/translate.ts"]
    TM -- "Interpolates Prompts" --> PE["Prompt Engine"]
    PE -- "Request" --> AE["AbstractEngine / AbstractOpenAI"]
    AE -- "SSE Stream" --> FE["fetchSSE / universal-fetch"]
    FE -- "Raw Tokens" --> QP["QuoteProcessor"]
    QP -- "Cleaned Text" --> UI
    
    subgraph "Code Entity Space"
        TM
        AE
        QP
        DB
    end
```
**Sources:** [src/common/translate.ts:31-35](), [src/common/components/Settings.tsx:129-162](), [src/common/engines/abstract-openai.ts:9-50]()

### Native Input Simulation Flow
This diagram maps the "Writing Assistant" concept to the specific Rust modules and external libraries handling native events.

```mermaid
graph LR
    subgraph "Natural Language Space"
        WA["Writing Assistant Feature"]
    end

    subgraph "Code Entity Space"
        CMD["writing_command (writing.rs)"]
        UTIL["utils.rs"]
        ENIGO["Enigo Library"]
        AS["AppleScript Resources"]
    end

    WA --> CMD
    CMD -- "Simulate Select All" --> UTIL
    UTIL -- "macOS" --> AS
    UTIL -- "Windows/Linux" --> ENIGO
    CMD -- "Streaming Write" --> write_to_input["write_to_input (writing.rs)"]
    write_to_input -- "Keystrokes" --> ENIGO
```
**Sources:** [src-tauri/src/main.rs:51](), [src-tauri/src/utils.rs:37-53](), [src-tauri/src/utils.rs:170-181](), [src-tauri/src/writing.rs]()

---

## Engine & Provider Terms

### AbstractEngine
The base class for all AI provider integrations [src/common/engines/abstract-engine.ts](). It defines the interface for `listModels`, `getModel`, and `createMessage` [src/common/engines/abstract-openai.ts:6-9]().

### TeamoRouter
A specialized provider implementation that acts as an OpenAI-compatible gateway [src/common/engines/teamorouter.ts](). It is one of the recommended providers for users to access multiple models via a single API key [README.md:79]().

### SSE (Server-Sent Events)
The mechanism used for streaming responses from AI providers. The codebase uses a custom `fetchSSE` utility [src/common/utils.ts:2]() and an `eventsource-parser` to handle real-time token updates [src/common/utils.ts:2]().

### OCR (Optical Character Recognition)
The subsystem responsible for extracting text from images. It uses native binaries on macOS/Windows and `tesseract.js` as a fallback [src-tauri/src/ocr.rs](). The flow is initiated by `start_ocr` and finalized by `finish_ocr` [src-tauri/src/main.rs:41]().

---
**Sources:**
- `src/common/translate.ts`: [9-80](), [88-90]()
- `src/common/components/Settings.tsx`: [41](), [129-162]()
- `src-tauri/src/main.rs`: [41](), [51](), [56](), [139-161]()
- `src-tauri/src/windows.rs`: [22-32]()
- `src-tauri/src/utils.rs`: [5](), [22-33](), [37-53](), [170-181]()
- `src/common/engines/abstract-openai.ts`: [6-50]()
- `README.md`: [79]()