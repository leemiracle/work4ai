<!-- source: DeepWiki mcp.deepwiki.com · repo nextai-translator/nextai-translator · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README-CN.md](README-CN.md)
- [README.md](README.md)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [public/icon.png](public/icon.png)
- [src/common/assets/images/icon-large.png](src/common/assets/images/icon-large.png)
- [src/common/assets/images/icon.png](src/common/assets/images/icon.png)
- [src/common/engines/teamorouter.ts](src/common/engines/teamorouter.ts)

</details>



This document provides a technical introduction to the **nextai-translator** codebase, covering its purpose, architecture, supported platforms, and technology stack. It serves as the entry point for understanding how the multi-platform translation system is structured and how its core features are implemented.

## Purpose and Scope

The **nextai-translator** project is an AI-powered translation tool designed to provide a unified experience across desktop applications, browser extensions, and userscripts. Originally named "openai-translator", the project was renamed following a trademark ownership notice from OpenAI [README.md:1-1]().

The application leverages Large Language Models (LLMs) to perform more than just simple translation, offering text polishing, summarization, and interactive writing assistance [README.md:54-57]().

## Key Capabilities

The system is built around several core subsystems that provide high-level features:

| Feature | Implementation Detail | Platform |
|---------|-----------------------|----------|
| **Translation & Polishing** | Orchestrated by `translate()` [src/common/translate.ts:14-16]() using `TranslateMode` [src/common/translate.ts:18-20](). | All |
| **Multi-Provider AI** | Abstracted via `AbstractEngine` [src/common/engines/index.ts]() supporting OpenAI, Gemini, Claude, and local models like Ollama. | All |
| **OCR (Optical Character Recognition)** | Native integration in Rust (`ocr.rs`) for desktop and `tesseract.js` for browser fallbacks. | Desktop |
| **Writing Assistant** | Real-time text insertion using `writing_command` flow and accessibility APIs [README.md:128-135](). | Desktop |
| **Text-to-Speech (TTS)** | Support for EdgeTTS, WebSpeech, and local MeloTTS/Kokoro models. | All |
| **Vocabulary Management** | Persistent storage using `Dexie` (IndexedDB) with memory aid generation [package.json:64-65](). | All |

Sources: [README.md:64-76](), [package.json:39-115]()

## Multi-Platform Nature

The project uses a shared TypeScript/React frontend that is compiled into different targets using specific Vite configurations.

### Desktop Applications (Tauri)
The desktop version is built on **Tauri 2.x**, utilizing a Rust backend for native system access (global hotkeys, OCR, clipboard) and a React frontend for the UI [package.json:43-51]().
*   **Targets**: Windows (`.exe`), macOS (`.dmg` for Intel/Apple Silicon), and Linux (`.AppImage`/`.deb`) [README.md:85-100]().
*   **Build Command**: `pnpm build-tauri` executes `vite build -c vite.config.tauri.ts` followed by `tauri build` [package.json:9-11]().

### Browser Extensions & Userscripts
*   **Extensions**: Targeted for Chrome and Firefox using `vite.config.chromium.ts` and `vite.config.firefox.ts` [package.json:13-14]().
*   **Userscripts**: Compiled via `vite-plugin-monkey` to run in managers like Tampermonkey [package.json:162]().
*   **Safari**: Includes a native wrapper in `src-safari/` for macOS and iOS deployment.

Sources: [package.json:7-22](), [README.md:21-40]()

## System Data Flow

The following diagram illustrates how a user request flows from the UI through the core logic to the AI providers.

### Bridge: Natural Language to Code Entity Space

```mermaid
graph TD
    subgraph "Frontend (React/TypeScript)"
        UI["Translator UI Component<br/>(src/common/components/Translator)"]
        Hook["useSettings Hook<br/>(src/common/hooks/useSettings.ts)"]
        Store["useTranslatorStore<br/>(src/common/store/translator.ts)"]
    end

    subgraph "Core Logic"
        T_Core["translate() function<br/>(src/common/translate.ts)"]
        L_Det["detectLang() function<br/>(src/common/lang.ts)"]
        Eng_Fac["getEngine() Factory<br/>(src/common/engines/index.ts)"]
    end

    subgraph "Provider Engines"
        OAI["OpenAIEngine class"]
        TR["TeamoRouter class<br/>(src/common/engines/teamorouter.ts)"]
        Claude["ClaudeEngine class"]
    end

    UI -->|1. Request| T_Core
    T_Core -->|2. Detect| L_Det
    T_Core -->|3. Config| Hook
    T_Core -->|4. Instance| Eng_Fac
    Eng_Fac --> OAI
    Eng_Fac --> TR
    Eng_Fac --> Claude
    T_Core -->|5. Stream| UI
    T_Core -->|6. Persist| DB[(Dexie / IndexedDB)]
```
Sources: [src/common/translate.ts:1-50](), [src/common/engines/teamorouter.ts:7-62](), [package.json:64-65]()

## Technology Stack

### Core Frontend Stack
*   **Framework**: React 18.2 with TypeScript [package.json:85, 159]().
*   **State Management**: 
    *   `jotai` for atomic UI state [package.json:74]().
    *   `zustand` for complex translator state [package.json:116]().
    *   `dexie` for local database persistence [package.json:64]().
*   **UI System**: `baseui-sd` component library with `styletron` for atomic CSS-in-JS [package.json:57, 106-107]().
*   **i18n**: `i18next` for multi-language UI support [package.json:70]().

### Native Backend Stack (Desktop)
*   **Language**: Rust (Tauri 2.0).
*   **Plugins**:
    *   `tauri-plugin-global-shortcut`: For system-wide translation triggers [package.json:46]().
    *   `tauri-plugin-updater`: For background updates [package.json:51]().
    *   `tauri-plugin-http`: To bypass CORS in browser-like environments for API calls [package.json:47]().
*   **OCR**: Native binaries for Apple/Intel and Windows Media OCR integration.

Sources: [package.json:39-116](), [README.md:15-20]()

## Project Structure

```
nextai-translator/
├── src/
│   ├── common/             # Shared logic (Engines, Hooks, Components)
│   │   ├── engines/        # LLM Provider implementations
│   │   ├── components/     # Shared React UI
│   │   └── translate.ts    # Main translation orchestration
│   ├── tauri/              # Desktop-specific TS code
│   ├── browser-extension/  # Extension-specific entry points
│   └── userscript/         # Userscript-specific entry points
├── src-tauri/              # Rust source code (Main, OCR, Writing logic)
├── src-safari/             # Safari extension native wrapper
├── clip-extensions/        # PopClip and SnipDo integrations
├── package.json            # Build scripts and dependencies
└── vite.config.*.ts        # Target-specific build configs
```

Sources: [package.json:7-22](), [README.md:128-135]()

## Build and CI/CD
The project uses a sophisticated CI/CD pipeline via GitHub Actions to build artifacts for all platforms simultaneously. This includes:
1.  **Tauri Matrix**: Building for Windows, macOS, and Linux.
2.  **Extension Build**: Generating Chrome and Firefox zip/xpi files.
3.  **WinGet**: Automatically submitting updates to the Windows Package Manager.

Sources: [package.json:9-16](), [README.md:82-155]()

---

