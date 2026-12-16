# Page: Overview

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

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-CN.md](README-CN.md)
- [README.md](README.md)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [src-tauri/Cargo.lock](src-tauri/Cargo.lock)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)
- [src/common/engines/teamorouter.ts](src/common/engines/teamorouter.ts)

</details>



## Purpose and Scope

This document describes the high-level architecture of the nextai-translator application, including its multi-platform design, layered component structure, and the interaction between frontend and backend systems. It covers the core architectural principles that enable the codebase to compile to multiple deployment targets (desktop applications, browser extensions, and userscripts) from a unified source.

For details on specific platform implementations, see:
- **Multi-Platform Deployment** [Multi-Platform Deployment](#2.1) — Explains the build strategies for Tauri, browser extensions, and userscripts.
- **Frontend Architecture** [Frontend Architecture](#2.2) — Covers the React component structure, Styletron UI, and shared state management.
- **Backend Architecture** [Backend Architecture](#2.3) — Details the Rust/Tauri backend, command system, and native OS integrations.

---

## Architectural Overview

The nextai-translator follows a **unified codebase, multi-target deployment** architecture. The system is structured in three distinct layers that compile differently based on the target platform:

1.  **Shared Business Logic** (TypeScript) - Translation engine, AI provider integration, language detection, and state management.
2.  **Platform-Specific UI** (TypeScript/React) - Adapts to Tauri windows, browser extension popups, or userscript injection.
3.  **Platform-Specific Backend** (Rust for desktop, Browser APIs for extensions) - Native OS integration or browser API access.

```mermaid
graph TB
    subgraph "Source Code Repository"
        SharedLogic["Shared Business Logic<br/>src/common/*<br/>(TypeScript)"]
        TauriUI["Tauri UI Layer<br/>src/tauri/*<br/>(TypeScript/React)"]
        BrowserUI["Browser Extension UI<br/>src/browser-extension/*<br/>(TypeScript/React)"]
        RustBackend["Rust Backend<br/>src-tauri/src/*<br/>(Rust)"]
    end
    
    subgraph "Build Targets"
        Desktop["Desktop Apps<br/>(Tauri)"]
        Extension["Browser Extensions<br/>(Chrome/Firefox)"]
        Userscript["Userscripts<br/>(Tampermonkey)"]
    end
    
    SharedLogic --> TauriUI
    SharedLogic --> BrowserUI
    SharedLogic --> Userscript
    
    TauriUI --> Desktop
    RustBackend --> Desktop
    
    BrowserUI --> Extension
    
    style SharedLogic fill:#f9f9f9
    style Desktop fill:#e1f5ff
    style Extension fill:#ffe1e1
    style Userscript fill:#e1ffe1
```

**Sources:** [package.json:7-22](), [src-tauri/Cargo.toml:1-81](), [README.md:46-52]()

---

## Layered Architecture

The application implements a strict layered architecture with clear separation of concerns, bridging high-level translation features to low-level provider implementations and native commands.

### Architecture Diagram: Component Layers

```mermaid
graph TB
    subgraph "UI Layer (React/Styletron)"
        TranslatorComp["Translator Component<br/>src/common/components/Translator"]
        SettingsComp["Settings Component<br/>src/common/components/Settings"]
        WindowMgmt["Window Management<br/>src/tauri/windows/*"]
    end
    
    subgraph "Business Logic Layer"
        TranslateEngine["Translation Engine<br/>src/common/translate.ts"]
        LangDetection["Language Detection<br/>src/common/lang.ts"]
        ActionSystem["Action System<br/>src/common/hooks/useAction"]
    end
    
    subgraph "State Management Layer"
        SettingsState["Settings State<br/>src/common/hooks/useSettings"]
        JotaiAtoms["Jotai Atoms<br/>src/common/store/*"]
        ZustandStore["Zustand Store<br/>src/common/store"]
        IndexedDBLayer["IndexedDB<br/>src/common/db.ts"]
    end
    
    subgraph "AI Provider Layer"
        TeamoRouter["TeamoRouter Engine<br/>src/common/engines/teamorouter.ts"]
        AbstractOpenAI["AbstractOpenAI Base<br/>src/common/engines/abstract-openai.ts"]
    end
    
    subgraph "Platform Integration Layer"
        TauriCommands["Tauri Commands<br/>src-tauri/src/main.rs"]
        BrowserAPIs["Browser APIs<br/>chrome.* / browser.*"]
    end
    
    TranslatorComp --> TranslateEngine
    TranslatorComp --> SettingsState
    TranslatorComp --> ActionSystem
    
    TranslateEngine --> TeamoRouter
    TeamoRouter --"extends"--> AbstractOpenAI
    
    SettingsState --> IndexedDBLayer
    WindowMgmt --> TauriCommands
    
    TranslatorComp --> JotaiAtoms
    ActionSystem --> ZustandStore
```

**Sources:** [src/common/engines/teamorouter.ts:7-62](), [package.json:39-116](), [src-tauri/Cargo.toml:17-62]()

---

## Frontend-Backend Communication

### Desktop (Tauri): IPC Bridge

The Tauri desktop application uses a type-safe IPC (Inter-Process Communication) bridge. Commands and events are generated using `tauri-specta` to ensure that TypeScript calls to Rust functions are verified at compile time.

```mermaid
sequenceDiagram
    participant React as "React Frontend<br/>(TypeScript)"
    participant Bindings as "Generated Bindings<br/>src/tauri/bindings.ts"
    participant IPC as "Tauri IPC<br/>(JSON-RPC)"
    participant RustCmd as "Rust Commands<br/>src-tauri/src/*.rs"
    participant OS as "OS APIs (Windows/macOS/Linux)"
    
    React->>Bindings: commands.screenshot()
    Bindings->>IPC: Serialize command + args
    IPC->>RustCmd: #[tauri::command] invocation
    RustCmd->>OS: Native Screen Capture / OCR
    OS-->>RustCmd: Result Data
    RustCmd-->>IPC: Return value
    IPC-->>Bindings: Deserialize result
    Bindings-->>React: Promise resolves
```

**Command Registration:** 
- The backend utilizes `specta` [src-tauri/Cargo.toml:60]() and `tauri-specta` [src-tauri/Cargo.toml:62]() to export Rust function signatures to the frontend.
- Common native tasks like clipboard access, input simulation via `enigo` [src-tauri/Cargo.toml:23](), and OCR are exposed through these commands.

**Sources:** [src-tauri/Cargo.toml:60-62](), [package.json:43-51]()

---

## State Management Architecture

The application employs a **hybrid state management strategy** using multiple libraries optimized for different data lifecycles:

| State Type | Library | Purpose |
| :--- | :--- | :--- |
| **Settings** | React Context + `localStorage` | User preferences, API keys, and provider configs. |
| **UI State** | `Jotai` atoms | Component-level reactive state (e.g., visibility, toggles). |
| **Translator State** | `Zustand` | Complex translation workflow state. |
| **Persistent Data** | `Dexie` (IndexedDB) | Translation history, vocabulary books, and custom actions. |

**Sources:** [package.json:74](), [package.json:116](), [package.json:64-65]()

---

## Window Management System (Desktop)

The Tauri application uses a multi-window architecture where each window type serves a specific purpose, routed via a centralized `App.tsx` router.

```mermaid
graph TB
    subgraph "Frontend Window Router"
        AppEntry["App.tsx<br/>Window Router"]
    end
    
    subgraph "Window Targets"
        Translator["translator<br/>TranslatorWindow.tsx"]
        Settings["settings<br/>SettingsWindow.tsx"]
        Screenshot["screenshot<br/>ScreenshotWindow.tsx"]
        History["history<br/>HistoryWindow.tsx"]
    end
    
    subgraph "Rust Backend Management"
        TauriMain["main.rs<br/>App initialization"]
        WindowsRS["windows.rs<br/>Window lifecycle"]
    end
    
    AppEntry -->|"window.label"| Translator
    AppEntry --> Settings
    AppEntry --> Screenshot
    AppEntry --> History
    
    TauriMain --> WindowsRS
    WindowsRS -->|"Native Window Creation"| Translator
```

**Sources:** [package.json:43-51](), [src-tauri/Cargo.toml:20]()

---

## Build Pipeline and Multi-Platform Distribution

The build system leverages `vite` and `pnpm` to manage different configurations for each deployment target.

### Build Configuration Matrix

| Target | Build Tool | Script | Config File |
| :--- | :--- | :--- | :--- |
| **Desktop (Tauri)** | Tauri CLI + Vite | `pnpm build-tauri` | `vite.config.tauri.ts` |
| **Chrome Extension** | Vite | `pnpm dev-chromium` | `vite.config.chromium.ts` |
| **Firefox Extension** | Vite | `pnpm dev-firefox` | `vite.config.firefox.ts` |
| **Userscript** | Vite | `pnpm build-userscript` | `vite-plugin-monkey` |

**Sources:** [package.json:7-22](), [package.json:160-162]()

---

## Summary

The `nextai-translator` architecture achieves cross-platform deployment by abstracting business logic into a shared TypeScript layer while utilizing platform-specific backends (Rust for Desktop, WebExtension APIs for Browsers). This ensures that features like **TeamoRouter** integration [src/common/engines/teamorouter.ts:7]() or the **Dexie** database [package.json:64]() remain consistent across all supported environments.

---

# Page: Multi-Platform Deployment

# Multi-Platform Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.prettierrc.js](.prettierrc.js)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [src/common/components/Markdown.spec.tsx](src/common/components/Markdown.spec.tsx)
- [src/common/components/Markdown.tsx](src/common/components/Markdown.tsx)
- [src/common/polyfills/tauri.ts](src/common/polyfills/tauri.ts)
- [src/common/polyfills/userscript.ts](src/common/polyfills/userscript.ts)
- [src/index.d.ts](src/index.d.ts)
- [tsconfig.json](tsconfig.json)
- [vite.config.chromium.ts](vite.config.chromium.ts)
- [vite.config.firefox.ts](vite.config.firefox.ts)
- [vite.config.tauri.ts](vite.config.tauri.ts)
- [vite.config.userscript.ts](vite.config.userscript.ts)

</details>



This document describes how the nextai-translator codebase compiles to multiple deployment targets from a single shared codebase. It covers the build system architecture, platform-specific configurations, and the CI/CD pipeline that produces desktop applications, browser extensions, and userscripts.

For information about desktop-specific features and native integrations, see [Desktop Application (Tauri)](#4). For details on the browser extension implementation, see [Browser Extension](#5).

## Deployment Strategy Overview

The nextai-translator project employs a "write once, deploy everywhere" architecture where a shared TypeScript/React frontend codebase compiles to three distinct distribution channels:

| Distribution Channel | Target Platforms | Build Tool | Output Formats |
|---------------------|------------------|------------|----------------|
| Desktop Application | Windows, macOS (Intel/ARM), Linux | Tauri + Vite | `.exe`, `.msi`, `.dmg`, `.AppImage`, `.deb` |
| Browser Extension | Chrome, Firefox, Safari | Vite + web extension plugins | `.zip` (Chrome), `.xpi` (Firefox) |
| Userscript | Tampermonkey, Greasemonkey | Vite + monkey plugin | `.user.js` |

The frontend code is platform-agnostic, with conditional compilation for platform-specific features through runtime detection utilities and platform-specific polyfills located in `src/common/polyfills/`.

**Sources:** [package.json:1-212](), [src/common/polyfills/tauri.ts:1-146](), [src/common/polyfills/userscript.ts:1-125]()

## Build System Architecture

The build system uses **Vite** as the primary bundler with platform-specific configurations. Each target platform has a dedicated Vite configuration file that defines entry points, plugins, and build targets.

```mermaid
graph TB
    subgraph "Source Code"
        TSX["TypeScript/React<br/>src/common/<br/>src/tauri/<br/>src/browser-extension/"]
        Rust["Rust Backend<br/>src-tauri/src/"]
    end
    
    subgraph "Build Configurations"
        ViteTauri["vite.config.tauri.ts"]
        ViteChrome["vite.config.chromium.ts"]
        ViteFirefox["vite.config.firefox.ts"]
        ViteUserscript["vite.config.userscript.ts"]
    end
    
    subgraph "Build Tools"
        TauriBuilder["tauri build<br/>Rust compiler"]
        ViteBundler["vite build<br/>JavaScript bundler"]
    end
    
    subgraph "Artifacts"
        DesktopApps["Desktop Installers<br/>.exe .dmg .AppImage"]
        ChromeExt["chromium.zip"]
        FirefoxExt["firefox.zip → .xpi"]
        Userscript["nextai-translator.user.js"]
    end
    
    TSX --> ViteTauri
    TSX --> ViteChrome
    TSX --> ViteFirefox
    TSX --> ViteUserscript
    Rust --> TauriBuilder
    
    ViteTauri --> ViteBundler
    ViteChrome --> ViteBundler
    ViteFirefox --> ViteBundler
    ViteUserscript --> ViteBundler
    
    ViteBundler --> DesktopApps
    TauriBuilder --> DesktopApps
    ViteBundler --> ChromeExt
    ViteBundler --> FirefoxExt
    ViteBundler --> Userscript
```

### Build Scripts

The `package.json` defines distinct build scripts for each platform:

| Script | Purpose | Command |
|--------|---------|---------|
| `build-tauri-renderer` | Compile frontend for Tauri | `tsc && vite build -c vite.config.tauri.ts` |
| `build-tauri` | Build complete Tauri app | `npm run build-tauri-renderer && tauri build` |
| `build-browser-extension` | Build Chrome/Firefox extensions | `tsc && make build-browser-extension` |
| `build-userscript` | Build Tampermonkey script | `make build-userscript` |
| `dev-tauri` | Development mode for desktop | `tauri dev` |
| `dev-chromium` | Development mode for Chrome | `vite -c vite.config.chromium.ts` |
| `dev-firefox` | Development mode for Firefox | `NODE_ENV=development vite build -c vite.config.firefox.ts --watch` |

**Sources:** [package.json:7-22]()

## Platform-Specific Polyfills

To maintain a unified frontend while targeting vastly different environments, the codebase uses a polyfill strategy. This allows shared code to use a consistent `IBrowser` interface for storage, runtime messages, and network requests.

### Tauri Polyfill (`tauri.ts`)
The Tauri polyfill bridges the browser-like `storage.sync` and `fetch` calls to the Rust backend.
- **Storage**: Uses `commands.getConfigContent` to read and `writeTextFile` to update `config.json` atomically via a write-then-rename pattern [src/common/polyfills/tauri.ts:9-45]().
- **Fetch**: Uses `@tauri-apps/plugin-http` to bypass browser CORS and apply system-level proxy settings [src/common/polyfills/tauri.ts:138-146]().

### Userscript Polyfill (`userscript.ts`)
The userscript polyfill maps standard browser extension APIs to Tampermonkey's `GM_*` APIs.
- **Storage**: Maps `storage.sync.get/set` to `GM.getValue` and `GM.setValue` [src/common/polyfills/userscript.ts:5-19]().
- **Network**: Uses `GM_xmlhttpRequest` to perform cross-origin requests, supporting both streaming and text responses [src/common/polyfills/userscript.ts:83-125]().

**Sources:** [src/common/polyfills/tauri.ts:1-146](), [src/common/polyfills/userscript.ts:1-125]()

## Desktop Application Build (Tauri)

Desktop builds use Tauri 2.x. The `vite.config.tauri.ts` configures Vite to produce a bundle compatible with native WebViews (WebView2 on Windows, WebKit on macOS/Linux).

- **Targets**: Optimized for `es2020`, `chrome87`, and `safari14` [vite.config.tauri.ts:27]().
- **Entry Points**: Defines `index.html` and a `dummy.html` for window management [vite.config.tauri.ts:33-36]().
- **Output**: Bundles into `dist/tauri` [vite.config.tauri.ts:38]().

```mermaid
graph LR
    subgraph "Frontend Build"
        TSC["tsc<br/>Type checking"] --> Vite["vite build<br/>-c vite.config.tauri.ts"]
        Vite --> DistTauri["dist/tauri/<br/>index.html<br/>assets/*.js"]
    end
    
    subgraph "Backend Build"
        RustSrc["src-tauri/src/*.rs"] --> Cargo["cargo tauri build"]
        TauriConf["src-tauri/tauri.conf.json"] --> Cargo
    end
    
    DistTauri --> Cargo
    
    subgraph "Platform Binaries"
        Cargo --> Windows["Windows<br/>.exe .msi"]
        Cargo --> MacOS["macOS<br/>.dmg .app"]
        Cargo --> Linux["Linux<br/>.AppImage .deb"]
    end
```

**Sources:** [vite.config.tauri.ts:9-42](), [package.json:9-12]()

## Browser Extension Build

Browser extensions for Chrome and Firefox use `@samrum/vite-plugin-web-extension` to handle manifest generation and asset bundling.

- **Chromium**: Targeted at `chrome105` [vite.config.chromium.ts:27]().
- **Manifest**: Generated dynamically via `getManifest('chromium')` [vite.config.chromium.ts:17]().
- **Output**: Bundles into `dist/browser-extension/chromium` [vite.config.chromium.ts:30]().

**Sources:** [vite.config.chromium.ts:1-34](), [package.json:13-15]()

## Shared Logic and UI Rendering

The application uses a shared `Markdown` component to render AI responses consistently across all platforms. This component integrates `react-markdown` with custom renderers for `CodeBlock` and `PhoneticText`.

- **Markdown Rendering**: Uses `remark-gfm` for table support [src/common/components/Markdown.tsx:110]().
- **Theming**: Integrated with `useTheme` to adapt to platform-specific dark/light modes [src/common/components/Markdown.tsx:45]().
- **Code Highlighting**: Uses a custom `CodeBlock` component to handle syntax highlighting in AI responses [src/common/components/Markdown.tsx:153]().

**Sources:** [src/common/components/Markdown.tsx:1-184](), [src/common/components/Markdown.spec.tsx:21-30]()

## Internationalization (i18n)

The build process includes localization files for multiple languages. The `tsconfig.json` includes `es2015` and `DOM` libraries to support `i18next` and browser-based language detection [tsconfig.json:4]().

**Sources:** [tsconfig.json:1-27](), [package.json:70-72]()

## Development Workflows

For local development, the `package.json` provides scripts that handle platform-specific environment variables and watchers:

- `dev-tauri`: Runs `tauri dev` which manages the Rust backend and Vite frontend concurrently [package.json:12]().
- `dev-firefox`: Sets `NODE_ENV=development` and enables watch mode to handle Firefox's extension reload requirements [package.json:14]().

**Sources:** [package.json:7-23]()

---

# Page: Frontend Architecture

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/common/components/Form/form.ts](src/common/components/Form/form.ts)
- [src/common/components/Form/item.tsx](src/common/components/Form/item.tsx)
- [src/common/components/GlobalSuspense.tsx](src/common/components/GlobalSuspense.tsx)
- [src/common/components/Settings.tsx](src/common/components/Settings.tsx)
- [src/common/components/Translator.tsx](src/common/components/Translator.tsx)
- [src/common/hooks/useCurrentThemeType.ts](src/common/hooks/useCurrentThemeType.ts)
- [src/common/hooks/useSettings.ts](src/common/hooks/useSettings.ts)
- [src/common/hooks/useTheme.ts](src/common/hooks/useTheme.ts)
- [src/common/hooks/useThemeDetector.ts](src/common/hooks/useThemeDetector.ts)
- [src/common/hooks/useThemeType.ts](src/common/hooks/useThemeType.ts)
- [src/common/store.ts](src/common/store.ts)
- [src/common/types.ts](src/common/types.ts)
- [src/common/utils.ts](src/common/utils.ts)

</details>



**Purpose:** This document describes the frontend implementation of nextai-translator, covering the React/TypeScript component structure, state management strategy, styling system, and platform adaptation layer. For backend Rust/Tauri integration, see [Backend Architecture](2.3). For multi-platform deployment details, see [Multi-Platform Deployment](2.1).

---

## Technology Stack

The frontend is built with the following core technologies:

| Technology | Version | Purpose |
|------------|---------|---------|
| React | 18.2.0 | UI framework |
| TypeScript | 5.x | Type safety and developer experience |
| Styletron | 1.5.0 | Atomic CSS-in-JS engine |
| JSS | 10.x | Component-level styling |
| BaseUI | 12.2.4 | Component library (Base Web fork) |
| Jotai | 2.8.0 | Atomic state management |
| Zustand | 4.4.0 | Flux-like store |
| Dexie | 3.2.3 | IndexedDB wrapper |
| i18next | 23.4.4 | Internationalization |
| Vite | 4.x | Build tool and dev server |

**Sources:** [src/common/components/Translator.tsx:4-8](), [src/common/store.ts:1](), [src/common/store/setting.ts:1]()

---

## Component Hierarchy

The application follows a hierarchical component structure with platform-specific wrappers at the top level.

### Component Relationship Diagram
```mermaid
graph TB
    subgraph "Platform Entry Points"
        TauriEntry["TranslatorWindow.tsx<br/>(Tauri Desktop)"]
        BrowserEntry["Browser Extension<br/>Content Script"]
        UserscriptEntry["Userscript<br/>Entry Point"]
    end
    
    subgraph "Window Management Layer"
        WindowComp["Window.tsx<br/>Platform wrapper"]
        TitlebarContainer["TitlebarContainer<br/>Drag region + controls"]
    end
    
    subgraph "Core Application Components"
        Translator["Translator.tsx<br/>Main component"]
        InnerTranslator["InnerTranslator<br/>Core logic"]
    end
    
    subgraph "Feature Components"
        Settings["Settings.tsx<br/>Configuration UI"]
        InnerSettings["InnerSettings<br/>Settings implementation"]
        ActionManager["ActionManager<br/>Custom prompts"]
        TranslationHistory["TranslationHistory<br/>History browser"]
        Vocabulary["Vocabulary<br/>Word collection"]
        Markdown["Markdown<br/>Result renderer"]
    end
    
    subgraph "UI Primitives"
        BaseProvider["BaseProvider<br/>Theme context"]
        StyletronProvider["StyletronProvider<br/>CSS engine"]
        ErrorBoundary["ErrorBoundary<br/>Error handling"]
    end
    
    TauriEntry --> WindowComp
    WindowComp --> Translator
    
    Translator --> BaseProvider
    Translator --> StyletronProvider
    Translator --> ErrorBoundary
    Translator --> InnerTranslator
    
    InnerTranslator --> Settings
    InnerTranslator --> ActionManager
    InnerTranslator --> TranslationHistory
    InnerTranslator --> Vocabulary
    InnerTranslator --> Markdown
    
    Settings --> InnerSettings
```
**Sources:** [src/common/components/Translator.tsx:498-514](), [src/common/components/Translator.tsx:516-560](), [src/common/components/Settings.tsx:36]()

---

## State Management Architecture

The frontend employs a **hybrid state management strategy** with three distinct mechanisms for different data types and scopes.

### Data Flow & State Entities
```mermaid
graph TB
    subgraph "Global UI State - Jotai"
        showSettingsAtom["showSettingsAtom<br/>Settings visibility"]
    end
    
    subgraph "Shared Logic State - Zustand"
        useTranslatorStore["useTranslatorStore<br/>translatedText, isTranslating"]
    end
    
    subgraph "Persistent Config - Custom Hook"
        useSettings["useSettings()<br/>Settings retrieval & sync"]
        ISettings["ISettings interface"]
    end
    
    subgraph "Persistent Data - Dexie"
        vocabularyService["vocabularyService"]
        actionService["actionService"]
        historyService["historyService"]
        DexieDB["IndexedDB (db.ts)"]
    end
    
    Translator["Translator Component"]
    
    Translator --> showSettingsAtom
    Translator --> useTranslatorStore
    Translator --> useSettings
    Translator --> vocabularyService
    Translator --> actionService
    Translator --> historyService
    
    useSettings --> ISettings
    vocabularyService --> DexieDB
    actionService --> DexieDB
    historyService --> DexieDB
```

### State Management Patterns

| Mechanism | Use Cases | Key Entities |
|-----------|-----------|-----------|
| **Jotai Atoms** | Global UI visibility and modal states | `showSettingsAtom` [src/common/store/setting.ts:1]() |
| **Zustand Store** | Translator-specific shared state (streaming text) | `useTranslatorStore` [src/common/store.ts:9-13]() |
| **useSettings Hook** | Persistent configuration via SWR and `getSettings` | `useSettings` [src/common/hooks/useSettings.ts:7-29]() |
| **Dexie + useLiveQuery** | Reactive database queries for history and actions | `historyService`, `actionService` [src/common/components/Translator.tsx:59-62]() |
| **Local React Hooks** | Component-internal transient state | `useState`, `useReducer` [src/common/components/Translator.tsx:1]() |

**Sources:** [src/common/store.ts:9-13](), [src/common/hooks/useSettings.ts:7-29](), [src/common/store/setting.ts:1](), [src/common/utils.ts:132-255]()

---

## Styling System

The application uses a **dual styling approach** combining Styletron for the component library and JSS for custom layout styles.

### Theme Management
Theme values are managed via the `useTheme` hook, which resolves the `themeType` (light/dark/followSystem) and provides the corresponding BaseUI theme object.

| Property | Source | Purpose |
|----------|--------|---------|
| `themeType` | `useCurrentThemeType` | Resolved theme mode ('light' or 'dark') |
| `theme` | `useTheme` | BaseUI Theme object with color tokens |
| `isDark` | `useThemeDetector` | System-level media query listener |

**Sources:** [src/common/hooks/useTheme.ts:5-9](), [src/common/hooks/useCurrentThemeType.ts:6-18](), [src/common/hooks/useThemeDetector.ts:3-19]()

### Style Implementation
1.  **Styletron:** Powers the `BaseProvider` and `baseui-sd` components. [src/common/components/Translator.tsx:4-6]()
2.  **JSS:** Used for component-specific styles via `createUseStyles`. [src/common/components/Translator.tsx:127-437]()
3.  **IThemedStyleProps:** Interface used to inject theme tokens into JSS style functions. [src/common/types.ts:41-46]()

---

## Core Components

### Translator Component
The `Translator` component ([src/common/components/Translator.tsx]()) is the application's centerpiece, managing the translation lifecycle, UI interactions, and streaming results.

**Key Features:**
- **Streaming UI:** Updates `translatedText` incrementally as tokens arrive from the engine. [src/common/components/Translator.tsx:83]()
- **Action System:** Integrates `actionService` to allow users to switch between "Translate", "Polish", or custom user-defined modes. [src/common/components/Translator.tsx:59]()
- **Language Management:** Handles source language detection and target language selection. [src/common/lang.ts:16]()

**Sources:** [src/common/components/Translator.tsx:1-100]()

### Settings Component
The `Settings` component ([src/common/components/Settings.tsx]()) provides a comprehensive configuration interface.

- **Form Infrastructure:** Built using a custom `createForm` wrapper around `rc-field-form`. [src/common/components/Form/form.ts:114-127]()
- **Provider Configuration:** Dynamically renders fields based on the selected AI provider (e.g., OpenAI, Claude, Ollama). [src/common/components/Settings.tsx:45]()
- **TTS Voices:** Manages voice selection and testing for various TTS engines. [src/common/components/Settings.tsx:32-37]()

**Sources:** [src/common/components/Settings.tsx:1-120](), [src/common/components/Form/form.ts:114-127]()

---

## Platform Adaptation Layer

The frontend abstracts platform-specific APIs (Tauri, Browser Extension, Userscript) into a unified interface.

### Browser API Abstraction
The `IBrowser` interface defines the expected shape of storage and runtime APIs. [src/common/types.ts:32-36]()

| Environment | Storage Implementation | API Bridge |
|-------------|------------------------|------------|
| **Tauri** | `@tauri-apps/plugin-fs` | `tauriBrowser` polyfill |
| **Extension** | `chrome.storage.sync` | `webextension-polyfill` |
| **Userscript** | `GM_setValue` / `GM_getValue` | `userscriptBrowser` polyfill |

**Sources:** [src/common/utils.ts:262-308](), [src/common/types.ts:32-36]()

### Feature Detection
Utilities like `isTauri()`, `isBrowserExtensionContentScript()`, and `isUserscript()` are used throughout the UI to toggle platform-specific features like Global Hotkeys or Window Effects.

**Sources:** [src/common/utils.ts:275-308]()

---

## Data Flow Patterns

### Settings Update Cycle
```mermaid
sequenceDiagram
    participant UI as "Settings Form"
    participant Hook as "useSettings"
    participant Utils as "utils.ts"
    participant Storage as "Platform Storage"
    
    UI->>Hook: setSettings(newSettings)
    Hook->>Hook: mutate(optimisticData)
    Hook->>Utils: setSettings(newSettings)
    Utils->>Storage: browser.storage.sync.set()
    Storage-->>Utils: Success
    Utils-->>Hook: Update cache
```
**Sources:** [src/common/hooks/useSettings.ts:14-22](), [src/common/utils.ts:32]()

### Translation Streaming Flow
1.  User enters text in the `Textarea` [src/common/components/Translator.tsx:7]().
2.  `useTranslatorStore` updates `isTranslating` to true [src/common/store.ts:17]().
3.  The `translate()` orchestration function is called [src/common/translate.ts:17]().
4.  Chunks are received and dispatched to `setStoreTranslatedText` [src/common/store.ts:16]().
5.  UI re-renders the `Markdown` component with updated content [src/common/components/Translator.tsx:71]().

**Sources:** [src/common/components/Translator.tsx:83](), [src/common/store.ts:9-17]()

---

# Page: Backend Architecture

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/Cargo.lock](src-tauri/Cargo.lock)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)
- [src-tauri/capabilities/migrated.json](src-tauri/capabilities/migrated.json)
- [src-tauri/gen/schemas/capabilities.json](src-tauri/gen/schemas/capabilities.json)
- [src-tauri/gen/schemas/plugin-manifests.json](src-tauri/gen/schemas/plugin-manifests.json)
- [src-tauri/src/config.rs](src-tauri/src/config.rs)
- [src-tauri/src/main.rs](src-tauri/src/main.rs)
- [src-tauri/src/tray.rs](src-tauri/src/tray.rs)
- [src-tauri/src/windows.rs](src-tauri/src/windows.rs)
- [src-tauri/tauri.conf.json](src-tauri/tauri.conf.json)
- [src/tauri/bindings.ts](src/tauri/bindings.ts)
- [src/tauri/index.tsx](src/tauri/index.tsx)
- [src/tauri/legacy-tauri-ipc.ts](src/tauri/legacy-tauri-ipc.ts)

</details>



This document describes the Rust/Tauri backend architecture of nextai-translator, including its module structure, command/event system, platform-specific integrations, and IPC bridge to the TypeScript frontend. For information about frontend components and React architecture, see [Frontend Architecture](2.2). For desktop-specific features like OCR and writing mode, see [Desktop Application (Tauri)](4).

---

## Module Structure

The backend is organized into specialized modules, each handling a specific domain of functionality. The entry point is `main.rs`, which initializes the Tauri runtime, registers commands/events, and orchestrates module lifecycles.

```mermaid
graph TB
    subgraph "Entry Point"
        MainRS["main.rs<br/>Tauri initialization<br/>Command registration<br/>Event handlers"]
    end
    
    subgraph "Window Management Layer"
        WindowsRS["windows.rs<br/>get_translator_window()<br/>show_thumb()<br/>recover_webview_visibility()"]
    end
    
    subgraph "System Integration Layer"
        UtilsRS["utils.rs<br/>select_all()<br/>copy()/paste()<br/>get_selected_text_by_clipboard()"]
        InsertionRS["insertion.rs<br/>remember_active_window()<br/>focus_window()<br/>insert_translation_into_previous_input()"]
        TrayRS["tray.rs<br/>create_tray()<br/>TRAY_EVENT_REGISTERED"]
    end
    
    subgraph "Feature Modules"
        WritingRS["writing.rs<br/>writing_command()<br/>write_to_input()<br/>finish_writing()"]
        OCRRS["ocr.rs<br/>screenshot()<br/>start_ocr()<br/>finish_ocr()"]
        FetchRS["fetch.rs<br/>fetch_stream()<br/>Proxy support"]
        LangRS["lang.rs<br/>detect_lang()"]
        TTSRS["tts.rs<br/>synthesize_local_tts()"]
    end
    
    subgraph "Configuration & State"
        ConfigRS["config.rs<br/>get_config()<br/>CONFIG_CACHE<br/>ProxyConfig"]
    end
    
    MainRS --> WindowsRS
    MainRS --> UtilsRS
    MainRS --> TrayRS
    MainRS --> WritingRS
    MainRS --> OCRRS
    MainRS --> FetchRS
    MainRS --> ConfigRS
    MainRS --> TTSRS
    
    WritingRS --> UtilsRS
    WritingRS --> InsertionRS
    OCRRS --> WindowsRS
    OCRRS --> InsertionRS
    InsertionRS --> UtilsRS
    
    WindowsRS --> ConfigRS
    FetchRS --> ConfigRS
    TrayRS --> ConfigRS
    TrayRS --> WindowsRS
```

**Sources:** [src-tauri/src/main.rs:1-16]()

---

## Tauri Command and Event System

The backend exposes commands (Rust → TypeScript invocations) and events (bidirectional pub/sub messages) through Tauri's IPC bridge. Commands are registered via `tauri_specta` for type-safe TypeScript bindings.

### Command Registration

Commands are defined in Rust modules and exposed to the frontend via the `tauri::Builder`. The `tauri-specta` crate generates the `bindings.ts` file to ensure type safety.

| Command | Module | Purpose |
|---------|--------|---------|
| `get_config_content` | `config.rs` | Retrieve configuration JSON [src-tauri/src/config.rs:97-103]() |
| `get_update_result` | `main.rs` | Get current update status and version info [src-tauri/src/main.rs:116-121]() |
| `show_translator_window_with_selected_text_command` | `windows.rs` | Capture selection and open translator [src-tauri/src/windows.rs:126-157]() |
| `writing_command` | `writing.rs` | Initiate writing mode orchestration [src-tauri/src/main.rs:51]() |
| `write_to_input` | `writing.rs` | Stream text to the focused application [src-tauri/src/main.rs:51]() |
| `fetch_stream` | `fetch.rs` | Proxy-aware HTTP streaming for AI providers [src-tauri/src/main.rs:39]() |
| `detect_lang` | `lang.rs` | Language detection using `whatlang` [src-tauri/src/main.rs:40]() |
| `synthesize_local_tts` | `tts.rs` | Local text-to-speech synthesis [src-tauri/src/main.rs:42]() |
| `recover_webview_visibility` | `windows.rs` | Fix WebKit throttling on Windows/macOS [src-tauri/src/windows.rs:599-603]() |

**Sources:** [src/tauri/bindings.ts:5-130]()

### Event System

Events use `tauri_specta::Event` for type-safe emission and listening.

```mermaid
graph LR
    subgraph "Frontend TypeScript"
        FrontendListen["events.pinnedFromTrayEvent.listen()"]
        FrontendEmit["events.configUpdatedEvent.emit()"]
    end
    
    subgraph "Tauri IPC Bridge"
        IPC["JSON-RPC over IPC<br/>Serialization/Deserialization"]
    end
    
    subgraph "Backend Rust"
        PinnedEvent["PinnedFromTrayEvent::emit()<br/>tray.rs:113"]
        ConfigEvent["ConfigUpdatedEvent::listen()"]
    end
    
    FrontendEmit --> IPC
    IPC --> ConfigEvent
    
    PinnedEvent --> IPC
    IPC --> FrontendListen
```

**Event Types:**

| Event | Direction | Purpose |
|-------|-----------|---------|
| `ConfigUpdatedEvent` | Bidirectional | Notify configuration changed [src-tauri/src/config.rs:9-10]() |
| `PinnedFromTrayEvent` | Backend → Frontend | Tray pin button clicked [src-tauri/src/tray.rs:20-23]() |
| `PinnedFromWindowEvent` | Frontend → Backend | Window pin state changed [src-tauri/src/tray.rs:25-28]() |
| `CheckUpdateResultEvent` | Backend → Frontend | Update check result [src/tauri/bindings.ts:166]() |

**Sources:** [src/tauri/bindings.ts:134-146]()

---

## Core Backend Modules

### main.rs - Application Lifecycle

The entry point orchestrates application initialization:

- **Tokio Runtime**: A custom multi-threaded runtime is initialized via `init_tokio_runtime()` and set as the Tauri async runtime [src-tauri/src/main.rs:89-112]().
- **Global State**: Uses `OnceCell` and `Mutex` for app-wide state like `APP_HANDLE`, `ALWAYS_ON_TOP`, and `UPDATE_RESULT` [src-tauri/src/main.rs:65-82]().
- **IPC Server**: A `tiny_http` server is launched to handle external text selection requests (e.g., from browser extensions or userscripts) [src-tauri/src/main.rs:139-161]().
- **Mouse Hook**: `bind_mouse_hook()` utilizes the `mouce` crate to detect selection gestures (press/release duration and distance) to trigger the floating thumb icon [src-tauri/src/main.rs:163-220]().

**Sources:** [src-tauri/src/main.rs:65-220]()

### windows.rs - Window Management

Manages the lifecycle and positioning of multiple specialized windows.

| Window Name | ID | Purpose |
|-------------|----|---------|
| `TRANSLATOR_WIN_NAME` | "translator" | Main translation UI [src-tauri/src/windows.rs:22]() |
| `THUMB_WIN_NAME` | "thumb" | Floating selection icon [src-tauri/src/windows.rs:26]() |
| `WRITING_INDICATOR_WIN_NAME` | "writing_indicator" | HUD for writing mode status [src-tauri/src/windows.rs:30]() |
| `INLINE_LOOKUP_WIN_NAME` | "inline_lookup" | Compact lookup window [src-tauri/src/windows.rs:28]() |

**Key Behaviors:**
- **Positioning**: `position_translator_window_to_cursor()` ensures windows appear near the user's focus [src-tauri/src/windows.rs:480-530]().
- **Visibility Recovery**: `recover_webview_visibility()` is a self-healing hook for WebKit throttling issues [src-tauri/src/windows.rs:599-603]().

**Sources:** [src-tauri/src/windows.rs:22-32](), [src-tauri/src/windows.rs:599-603]()

### config.rs - Configuration Management

Handles JSON persistence and in-memory caching of user settings.

- **Persistence**: Config is stored in the user's config directory (e.g., `xyz.yetone.apps.openai-translator/config.json`) [src-tauri/src/config.rs:105-133]().
- **Caching**: `CONFIG_CACHE` (a `Mutex<Option<Config>>`) prevents repeated disk I/O [src-tauri/src/config.rs:52-73]().
- **Migrations**: Automatically migrates configuration from older directory names (`nextai-translator`) to the current identifier [src-tauri/src/config.rs:111-131]().

**Sources:** [src-tauri/src/config.rs:52-133]()

---

## Platform Integration

The backend leverages platform-specific APIs to provide a native experience.

### Window Capabilities
The application defines granular permissions for its windows in `capabilities/migrated.json`, allowing access to core Tauri features like `tray`, `global-shortcut`, and `fs` [src-tauri/capabilities/migrated.json:15-167]().

### Tray Management
The `tray.rs` module dynamically builds the system tray menu. It updates labels (e.g., "Pin" to "Unpin") based on the `ALWAYS_ON_TOP` state and displays update notifications [src-tauri/src/tray.rs:38-80]().

```mermaid
graph TD
    subgraph "Tray Interaction"
        TrayEvent["tray.on_menu_event()"]
        TrayClick["tray.on_tray_icon_event()"]
    end
    
    subgraph "Actions"
        ShowTrans["show_translator_window()"]
        TogglePin["set_translator_window_always_on_top()"]
        OCR["ocr()"]
        UpdateTray["create_tray() - rebuild menu"]
    end
    
    TrayEvent -->|"'show'"| ShowTrans
    TrayEvent -->|"'pin'"| TogglePin
    TogglePin --> UpdateTray
    TrayClick -->|"'LeftClick'"| ShowTrans
```

**Sources:** [src-tauri/src/tray.rs:88-129]()

### Native Dependencies
The project utilizes several low-level Rust crates for system integration:
- **`enigo`**: For keyboard input simulation (used in writing mode) [src-tauri/Cargo.toml:23]().
- **`active-win-pos-rs`**: To track the previously active window before focusing the translator [src-tauri/Cargo.toml:47]().
- **`windows-rs`**: Provides direct access to Windows Win32 and WinRT APIs (e.g., `Media_Ocr`) [src-tauri/Cargo.toml:77]().

**Sources:** [src-tauri/Cargo.toml:22-77]()

---

# Page: Core Features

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

# Page: Translation System

# Translation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/common/__tests__/translate.test.ts](src/common/__tests__/translate.test.ts)
- [src/common/components/ActionForm.tsx](src/common/components/ActionForm.tsx)
- [src/common/components/Translator.tsx](src/common/components/Translator.tsx)
- [src/common/engines/claude.ts](src/common/engines/claude.ts)
- [src/common/engines/cohere.ts](src/common/engines/cohere.ts)
- [src/common/engines/gemini.ts](src/common/engines/gemini.ts)
- [src/common/engines/kimi.ts](src/common/engines/kimi.ts)
- [src/common/lang/data.ts](src/common/lang/data.ts)
- [src/common/lang/index.ts](src/common/lang/index.ts)
- [src/common/translate.ts](src/common/translate.ts)
- [vite.config.ts](vite.config.ts)

</details>



## Purpose and Scope

This document describes the **Translation System**, which is the core feature of nextai-translator. It covers how translation requests are orchestrated, how prompts are generated for different translation modes, and how streaming responses from AI providers are processed and displayed. It highlights the logic within the `translate()` orchestration function, the `QuoteProcessor` for cleaning AI output, and the reactive state management in the `Translator` component.

For information about AI provider implementations, see [AI Provider Integration](3.2). For language detection mechanisms, see [Language Detection and Management](3.3). For custom user-defined translation modes, see [Action System](3.5).

---

## Translation Pipeline Overview

The translation system follows a multi-stage pipeline from user input to final translated output.

**Translation Data Flow**

```mermaid
graph TB
    UserInput["User Input<br/>(editableText)"]
    TranslatorComponent["Translator Component<br/>src/common/components/Translator.tsx"]
    DetectLang["detectLang()<br/>src/common/lang/index.ts"]
    GetAction["Action Resolution<br/>(activateAction)"]
    TranslateFunc["translate()<br/>src/common/translate.ts"]
    PromptGen["Prompt Generation<br/>(rolePrompt, commandPrompt)"]
    Engine["getEngine()<br/>Provider Engine"]
    Stream["Streaming Response<br/>(onMessage callback)"]
    QuoteProc["QuoteProcessor<br/>processText()"]
    State["State Updates<br/>(setTranslatedText)"]
    Display["UI Display<br/>(translatedText)"]
    History["History Persistence<br/>historyService"]
    Vocabulary["Vocabulary Auto-Collect<br/>vocabularyService"]
    
    UserInput --> TranslatorComponent
    TranslatorComponent --> DetectLang
    DetectLang --> GetAction
    GetAction --> TranslateFunc
    TranslateFunc --> PromptGen
    PromptGen --> Engine
    Engine --> Stream
    Stream --> QuoteProc
    QuoteProc --> State
    State --> Display
    Display --> History
    Display --> Vocabulary
```

Sources: [src/common/components/Translator.tsx:1104-1281](), [src/common/translate.ts:196-418]()

---

## Core Components

### translate() Function

The `translate()` function in [src/common/translate.ts:196-418]() is the central orchestrator that converts a translation query into prompts and coordinates with AI providers. It handles the logic for different `TranslateMode` types and handles thinking budget configurations for reasoning models [src/common/translate.ts:210-222]().

**Function Signature:**
`export async function translate(query: TranslateQuery)` [src/common/translate.ts:196-196]()

**Key Interfaces:**

| Interface | Purpose | Location |
|-----------|---------|----------|
| `TranslateQuery` | Input parameters for translation | [src/common/translate.ts:48-48]() |
| `BaseTranslateQuery` | Standard translation request | [src/common/translate.ts:25-38]() |
| `TranslateQueryBigBang` | Special mode for article generation | [src/common/translate.ts:40-46]() |
| `TranslateMode` | Supported translation modes | [src/common/translate.ts:9-9]() |

**TranslateQuery Structure:**

```mermaid
classDiagram
    class BaseTranslateQuery {
        +string text
        +boolean writing
        +string selectedWord
        +LangCode detectFrom
        +LangCode detectTo
        +TranslateMode mode
        +Action action
        +function onMessage
        +function onError
        +function onFinish
        +function onStatusCode
        +AbortSignal signal
    }
    
    class TranslateQueryBigBang {
        +string text
        +string articlePrompt
        +TranslateMode mode
        +function onMessage
        +function onError
        +function onFinish
        +AbortSignal signal
    }
    
    class TranslateQuery {
        <<union>>
    }
    
    TranslateQuery <|-- BaseTranslateQuery
    TranslateQuery <|-- TranslateQueryBigBang
```

Sources: [src/common/translate.ts:25-48]()

### Translator Component

The `Translator` component in [src/common/components/Translator.tsx]() manages the UI state, user interactions, and translation lifecycle. It utilizes a `useTranslatorStore` for global state [src/common/components/Translator.tsx:83-83]() and an `LRUCache` to store results [src/common/components/Translator.tsx:100-107]().

**Key State Variables:**

| State Variable | Type | Purpose |
|----------------|------|---------|
| `editableText` | string | Input text to translate |
| `translatedText` | string | Accumulated translation output |
| `isLoading` | boolean | Translation in progress flag |
| `activateAction` | Action | Current translation mode/action |
| `sourceLang` | LangCode | Detected source language |
| `targetLang` | LangCode | Target translation language |
| `isWordMode` | boolean | Single word translation mode |

Sources: [src/common/components/Translator.tsx:838-974]()

---

## Translation Modes

The system supports built-in translation modes and custom user-defined actions.

**Supported Modes:**
The `TranslateMode` type includes `translate`, `polishing`, `summarize`, `analyze`, `explain-code`, and `big-bang` [src/common/translate.ts:9-9]().

**Mode Selection Flow:**

```mermaid
graph TB
    Settings["settings.defaultTranslateMode"]
    CheckMode{"Mode Type?"}
    BuiltIn["Built-in Mode<br/>(translate, polish, etc.)"]
    ActionID["Action ID<br/>(numeric)"]
    ActionMode["Action Mode String<br/>(non-numeric)"]
    GetByMode["actionService.getByMode()"]
    GetByID["actionService.get()"]
    SetAction["setActivateAction()"]
    
    Settings --> CheckMode
    CheckMode -->|"Built-in"| BuiltIn
    CheckMode -->|"Numeric ID"| ActionID
    CheckMode -->|"Mode String"| ActionMode
    BuiltIn --> SetAction
    ActionID --> GetByID
    ActionMode --> GetByMode
    GetByID --> SetAction
    GetByMode --> SetAction
```

Sources: [src/common/components/Translator.tsx:667-678]()

---

## Prompt Generation

Prompt generation transforms user input and translation parameters into structured prompts for LLMs.

### Prompt Structure

Every translation request consists of three prompt components: `rolePrompt`, `commandPrompt`, and `contentPrompt` [src/common/translate.ts:204-206]().

**Prompt Component Flow:**

```mermaid
graph LR
    subgraph "Prompt Components"
        Role["rolePrompt<br/>(System Message)"]
        Command["commandPrompt<br/>(User Instruction)"]
        Content["contentPrompt<br/>(Text to Process)"]
    end
    
    subgraph "Final Message"
        Combined["Combined Prompt:<br/>Only reply the result...<br/>commandPrompt:<br/>contentPrompt"]
    end
    
    Role --> Engine["engine.sendMessage()"]
    Command --> Combined
    Content --> Combined
    Combined --> Engine
```

Sources: [src/common/translate.ts:196-418]()

### Translation Mode Prompts

The `translate` mode has sophisticated logic that adapts based on text characteristics, such as whether the input is a single word or a long sentence [src/common/translate.ts:249-356]().

**isAWord Detection:**
The system uses `Intl.Segmenter` to detect if text is a single word [src/common/translate.ts:57-66]().

### Custom Action Prompts

Custom actions allow variable substitution for `${sourceLang}`, `${targetLang}`, and `${text}` [src/common/components/ActionForm.tsx:114-140](). If `${text}` is used in the prompt, the system avoids redundant injection in the final content payload [src/common/translate.ts:237-247]().

---

## Streaming Response Handling

The translation system processes AI responses incrementally via streaming callbacks.

### QuoteProcessor

The `QuoteProcessor` class handles special quote markers inserted by the system to track specific text segments. It filters out these markers from the streaming output using a buffering strategy [src/common/translate.ts:80-192]().

**QuoteProcessor Algorithm:**

```mermaid
graph TB
    Init["QuoteProcessor()"]
    GenID["Generate UUID-based quote ID"]
    SetMarkers["quoteStart = '<uuid>'<br/>quoteEnd = '</uuid>'"]
    
    ProcessDelta["processTextDelta(delta)"]
    CheckStart{"Matches<br/>quoteStart?"}
    BufferStart["Buffer incomplete start"]
    RemoveStart["Remove from output"]
    CheckEnd{"Matches<br/>quoteEnd?"}
    BufferEnd["Buffer incomplete end"]
    RemoveEnd["Remove from output"]
    Output["Return processed text"]
    
    Init --> GenID
    GenID --> SetMarkers
    SetMarkers --> ProcessDelta
    
    ProcessDelta --> CheckStart
    CheckStart -->|"Partial"| BufferStart
    CheckStart -->|"Complete"| RemoveStart
    CheckStart -->|"No match"| CheckEnd
    RemoveStart --> CheckEnd
    BufferStart --> CheckEnd
    
    CheckEnd -->|"Partial"| BufferEnd
    CheckEnd -->|"Complete"| RemoveEnd
    CheckEnd -->|"No match"| Output
    RemoveEnd --> Output
    BufferEnd --> Output
```

Sources: [src/common/translate.ts:80-192](), [src/common/__tests__/translate.test.ts:4-162]()

---

## Translation State Management

The `translateText` function in the `Translator` component manages the entire translation lifecycle, including caching and history persistence [src/common/components/Translator.tsx:1104-1281]().

### Cache Key Generation

Translation results are cached using a composite key that includes the provider, model, action, languages, and the text itself [src/common/components/Translator.tsx:1212-1216]().

### Performance Optimizations

1.  **LRU Cache**: An in-memory cache stores up to 500 entries to avoid redundant API calls [src/common/components/Translator.tsx:100-107]().
2.  **Abort Controllers**: Each request uses an `AbortController` to enable cancellation when parameters change or the component unmounts [src/common/components/Translator.tsx:1283-1295]().
3.  **Translation ID Tracking**: A rolling counter prevents race conditions from concurrent translation updates [src/common/components/Translator.tsx:1110-1114]().

Sources: [src/common/components/Translator.tsx:97-107](), [src/common/components/Translator.tsx:1104-1295]()

---

# Page: AI Provider Integration

# AI Provider Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/fetch.rs](src-tauri/src/fetch.rs)
- [src/browser-extension/manifest.ts](src/browser-extension/manifest.ts)
- [src/common/assets/images/cerebras.svg](src/common/assets/images/cerebras.svg)
- [src/common/assets/images/deepseek.svg](src/common/assets/images/deepseek.svg)
- [src/common/assets/images/openrouter.svg](src/common/assets/images/openrouter.svg)
- [src/common/components/ActionForm.tsx](src/common/components/ActionForm.tsx)
- [src/common/components/icons/CerebrasIcon.tsx](src/common/components/icons/CerebrasIcon.tsx)
- [src/common/components/icons/DeepSeekIcon.tsx](src/common/components/icons/DeepSeekIcon.tsx)
- [src/common/components/icons/LiteLLMIcon.tsx](src/common/components/icons/LiteLLMIcon.tsx)
- [src/common/components/icons/OpenRouterIcon.tsx](src/common/components/icons/OpenRouterIcon.tsx)
- [src/common/engines/abstract-engine.ts](src/common/engines/abstract-engine.ts)
- [src/common/engines/abstract-openai.spec.ts](src/common/engines/abstract-openai.spec.ts)
- [src/common/engines/abstract-openai.ts](src/common/engines/abstract-openai.ts)
- [src/common/engines/azure.ts](src/common/engines/azure.ts)
- [src/common/engines/cerebras.ts](src/common/engines/cerebras.ts)
- [src/common/engines/chatglm.ts](src/common/engines/chatglm.ts)
- [src/common/engines/chatgpt.ts](src/common/engines/chatgpt.ts)
- [src/common/engines/claude.ts](src/common/engines/claude.ts)
- [src/common/engines/cohere.ts](src/common/engines/cohere.ts)
- [src/common/engines/deepseek.ts](src/common/engines/deepseek.ts)
- [src/common/engines/gemini.ts](src/common/engines/gemini.ts)
- [src/common/engines/groq.ts](src/common/engines/groq.ts)
- [src/common/engines/index.ts](src/common/engines/index.ts)
- [src/common/engines/interfaces.ts](src/common/engines/interfaces.ts)
- [src/common/engines/kimi.ts](src/common/engines/kimi.ts)
- [src/common/engines/litellm.spec.ts](src/common/engines/litellm.spec.ts)
- [src/common/engines/litellm.ts](src/common/engines/litellm.ts)
- [src/common/engines/minimax.ts](src/common/engines/minimax.ts)
- [src/common/engines/moonshot.ts](src/common/engines/moonshot.ts)
- [src/common/engines/ollama.ts](src/common/engines/ollama.ts)
- [src/common/engines/openai.ts](src/common/engines/openai.ts)
- [src/common/engines/openrouter.ts](src/common/engines/openrouter.ts)
- [src/common/lang/data.ts](src/common/lang/data.ts)
- [src/common/lang/index.ts](src/common/lang/index.ts)
- [src/common/openai-api-path.spec.ts](src/common/openai-api-path.spec.ts)
- [src/common/openai-api-path.ts](src/common/openai-api-path.ts)
- [src/common/translate.ts](src/common/translate.ts)

</details>



## Purpose and Scope

This document describes the AI provider integration architecture in nextai-translator. It covers the abstract engine interface, concrete provider implementations, factory instantiation, authentication mechanisms, and streaming communication patterns. The provider system allows the application to interface with multiple Large Language Model (LLM) services through a unified API.

For information about how translation requests are orchestrated and prompts are constructed, see [3.1 Translation System](). For configuration and settings management, see [3.4 Settings and Configuration]().

---

## Architecture Overview

The provider integration follows the **Strategy pattern** with an abstract base class that all concrete provider implementations extend. This design allows adding new AI providers without modifying existing translation logic.

### Core Components

| Component | File Path | Purpose |
|-----------|-----------|---------|
| `AbstractEngine` | [src/common/engines/abstract-engine.ts]() | Base class defining the provider interface |
| `AbstractOpenAI` | [src/common/engines/abstract-openai.ts]() | Base class for OpenAI-compatible providers (DeepSeek, Groq, etc.) |
| `getEngine()` | [src/common/engines/index.ts:96-99]() | Factory function that instantiates the appropriate provider |
| `IMessageRequest` | [src/common/engines/interfaces.ts]() | Request interface for streaming messages |
| `IModel` | [src/common/engines/interfaces.ts]() | Model metadata structure |
| `translate()` | [src/common/translate.ts:196-418]() | Translation orchestrator that invokes providers |

### Engine Instantiation Flow

```mermaid
graph TB
    TranslateFunc["translate() function<br/>[translate.ts:196]"]
    GetSettings["getSettings()<br/>[utils.ts]"]
    GetEngineFunc["getEngine(provider)<br/>[engines/index.ts:96]"]
    AbstractEngine["AbstractEngine<br/>[engines/abstract-engine.ts]"]
    
    OpenAI["OpenAI<br/>extends AbstractOpenAI"]
    Gemini["Gemini<br/>extends AbstractEngine"]
    Claude["Claude<br/>extends AbstractEngine"]
    Azure["Azure<br/>extends AbstractOpenAI"]
    ChatGPT["ChatGPT<br/>extends AbstractEngine"]
    Ollama["Ollama<br/>extends AbstractOpenAI"]
    DeepSeek["DeepSeek<br/>extends AbstractOpenAI"]
    
    SendMessage["engine.sendMessage(request)<br/>Streaming API call"]
    
    TranslateFunc --> GetSettings
    GetSettings --> GetEngineFunc
    GetEngineFunc --> AbstractEngine
    
    AbstractEngine --> OpenAI
    AbstractEngine --> Gemini
    AbstractEngine --> Claude
    AbstractEngine --> Azure
    AbstractEngine --> ChatGPT
    AbstractEngine --> Ollama
    AbstractEngine --> DeepSeek
    
    OpenAI --> SendMessage
    Gemini --> SendMessage
    Claude --> SendMessage
    Azure --> SendMessage
    ChatGPT --> SendMessage
    Ollama --> SendMessage
```

**Sources:** [src/common/translate.ts:6-7](), [src/common/engines/index.ts:76-99](), [src/common/engines/abstract-openai.ts:9]()

---

## Abstract OpenAI Base Class

The `AbstractOpenAI` class serves as a robust foundation for the majority of providers, handling the complexities of OpenAI's evolving API, including the transition to the `Responses` API for reasoning models.

### Key Logic: Responses API vs Chat Completions
The class dynamically determines whether to use the traditional `/v1/chat/completions` endpoint or the newer `/v1/responses` endpoint based on the model name and URL configuration [src/common/engines/abstract-openai.ts:14-26]().

*   **Reasoning Models:** Models like `o1`, `o3`, or `gpt-5-pro` are automatically routed to the Responses API with appropriate `reasoning_effort` settings [src/common/engines/abstract-openai.ts:160-168]().
*   **Prompt Construction:** For Responses API, `rolePrompt` becomes `instructions` and `commandPrompt` becomes `input` [src/common/engines/abstract-openai.ts:245-246](). For Chat API, they are concatenated into a user message [src/common/engines/abstract-openai.ts:266-269]().

### Model Listing
`listModels` supports both dynamic fetching from `/v1/models` and a fallback static list for environments without API support (controlled by `settings.noModelsAPISupport`) [src/common/engines/abstract-openai.ts:51-85]().

**Sources:** [src/common/engines/abstract-openai.ts:10-49, 144-175]()

---

## Provider Implementations

### Gemini Provider
Gemini integration uses Google's specialized SSE format (`alt=sse`) and requires specific safety settings to be disabled for translation tasks [src/common/engines/gemini.ts:9-26]().

*   **Thinking Budget:** Gemini 2.0 Pro models support dynamic thinking, configured via `thinkingBudget: -1` [src/common/engines/gemini.ts:79-83]().
*   **Endpoint:** Uses `/v1beta/models/{model}:streamGenerateContent` [src/common/engines/gemini.ts:71]().

**Sources:** [src/common/engines/gemini.ts:65-100]()

### Claude Provider
Claude uses Anthropic's Messages API with specific headers like `anthropic-version` and `anthropic-dangerous-direct-browser-access` [src/common/engines/claude.ts:39-47]().

*   **Thinking Support:** Supports Claude 3.7's thinking feature by enabling `budget_tokens` in the request body [src/common/engines/claude.ts:59-64]().
*   **Event Handling:** Parses `content_block_delta` for text and ignores `thinking_delta` to provide a clean translation output [src/common/engines/claude.ts:89-93]().

**Sources:** [src/common/engines/claude.ts:49-68, 88-97]()

### ChatGPT Web Provider
This provider bridges the browser's web session to the translator, requiring a complex "Arkose" challenge token and "Sentinel" chat requirements [src/common/engines/chatgpt.ts:16-68]().

*   **Proof Token:** Generates a cryptographic proof token using SHA3-512 to satisfy OpenAI's anti-bot measures [src/common/engines/chatgpt.ts:70-100]().
*   **Session Access:** Fetches the `accessToken` directly from the ChatGPT session API [src/common/engines/chatgpt.ts:106-128]().

**Sources:** [src/common/engines/chatgpt.ts:163-200]()

---

## Streaming and Network Utility

### fetchSSE()
The `fetchSSE` utility is the backbone of the provider system. It abstracts the platform-specific fetch implementation (Desktop vs Extension) and provides a unified event-driven interface for Server-Sent Events.

```mermaid
sequenceDiagram
    participant Engine as Provider Engine
    participant SSE as fetchSSE() [utils.ts]
    participant UniFetch as getUniversalFetch()
    participant API as LLM API
    
    Engine->>SSE: Request(URL, Body, onMessage)
    SSE->>UniFetch: fetch(URL, { stream: true })
    UniFetch->>API: HTTP POST
    loop SSE Stream
        API-->>UniFetch: Chunk
        UniFetch-->>SSE: Raw String
        SSE->>SSE: Parse "data: "
        SSE->>Engine: onMessage(data)
    end
```

### Tauri Backend Fetch
On the desktop platform, requests are proxied through Rust to bypass CORS and handle system-level proxy settings [src-tauri/src/fetch.rs:44]().

*   **Stream ID:** Every fetch is assigned a unique ID to track and potentially abort the stream from the frontend [src-tauri/src/fetch.rs:119-129]().
*   **Proxy Logic:** Rust implementation reads the application config to apply HTTP/HTTPS proxies and basic authentication [src-tauri/src/fetch.rs:53-83]().

**Sources:** [src-tauri/src/fetch.rs:44-167](), [src/common/utils.ts:5](), [src/common/universal-fetch.ts]()

---

## Model Metadata Management

The application maintains a centralized mapping of providers to their respective UI icons and class implementations.

| Provider | Icon Entity | Implementation Class |
| :--- | :--- | :--- |
| **OpenAI** | `RiOpenaiFill` | `OpenAI` |
| **Gemini** | `FaGoogle` | `Gemini` |
| **Claude** | `ClaudeIcon` | `Claude` |
| **Ollama** | `OllamaIcon` | `Ollama` |
| **Azure** | `VscAzureDevops` | `Azure` |
| **DeepSeek** | `DeepSeekIcon` | `DeepSeek` |

**Sources:** [src/common/engines/index.ts:56-94]()

---

## Error Handling Pattern

Every provider must implement a standardized error mapping to ensure UI consistency.

1.  **Status Code Capture:** The `onStatusCode` callback is triggered as soon as headers are received [src/common/engines/chatgpt.ts:166]().
2.  **SSE Error Events:** The `fetchSSE` `onError` handler catches network-level failures and non-200 responses [src/common/engines/claude.ts:108-142]().
3.  **Content Filtering:** Specific providers like ChatGLM detect "intervene" status (content filtering) and report it as a specific error [src/common/engines/chatglm.ts:219-224]().

**Sources:** [src/common/engines/gemini.ts:135-170](), [src/common/engines/claude.ts:103-107]()

---

# Page: Language Detection and Management

# Language Detection and Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.eslintrc.js](.eslintrc.js)
- [src-tauri/src/lang.rs](src-tauri/src/lang.rs)
- [src/common/components/ActionForm.tsx](src/common/components/ActionForm.tsx)
- [src/common/engines/claude.ts](src/common/engines/claude.ts)
- [src/common/engines/cohere.ts](src/common/engines/cohere.ts)
- [src/common/engines/gemini.ts](src/common/engines/gemini.ts)
- [src/common/engines/kimi.ts](src/common/engines/kimi.ts)
- [src/common/geo-data.ts](src/common/geo-data.ts)
- [src/common/geo.ts](src/common/geo.ts)
- [src/common/i18n.js](src/common/i18n.js)
- [src/common/i18n/locales/ko/translation.json](src/common/i18n/locales/ko/translation.json)
- [src/common/lang/data.ts](src/common/lang/data.ts)
- [src/common/lang/index.ts](src/common/lang/index.ts)
- [src/common/traditional-or-simplified.ts](src/common/traditional-or-simplified.ts)
- [src/common/translate.ts](src/common/translate.ts)
- [typos.toml](typos.toml)

</details>



## Purpose and Scope

This document describes the language detection and management system in nextai-translator. The system handles 84+ languages with support for automatic language detection using four different engines, language-specific configuration for translation prompts, and special handling for language variants and writing systems. For information about how detected languages are used in translation prompts, see [Translation System](3.1). For AI provider integration details, see [AI Provider Integration](3.2).

## Language Code System

The application uses a standardized `LangCode` type to identify languages throughout the codebase. This type union includes 84+ language codes following a combination of ISO 639-1 standards and custom codes for language variants.

### Supported Language Codes

| Category | Language Codes | Notes |
|----------|---------------|-------|
| **English Variants** | `en`, `en-US`, `en-GB`, `en-CA`, `en-AU` | Source-only variants for different English dialects |
| **Chinese Variants** | `zh-Hans`, `zh-Hant`, `yue`, `lzh`, `jdbhw`, `xdbhw` | Simplified, Traditional, Cantonese, Classical, Modern Standard, Contemporary |
| **CJK Languages** | `ja`, `ko`, `ko-banmal` | Japanese, Korean formal, Korean informal |
| **European Languages** | `fr`, `de`, `es`, `it`, `ru`, `pt`, `nl`, `pl` | Major European languages |
| **RTL Languages** | `ar`, `fa`, `he`, `ur`, `ug` | Right-to-left script languages |
| **Other Languages** | 60+ additional codes | See [src/common/lang/data.ts:26-376]() for complete list |

The `LangCode` type is defined as a discriminated union at [src/common/lang/index.ts:12-84](). Language variants (like `en-US`, `zh-Hant`, `ko-banmal`) use extended codes to distinguish regional or stylistic differences.

**Sources:** [src/common/lang/index.ts:12-84](), [src/common/lang/data.ts:26-376]()

## Language Configuration Architecture

Each language has a detailed configuration object that controls translation behavior, prompt generation, and UI presentation. The configuration system is defined by the `Config` interface and stored in the `LANG_CONFIGS` record.

### Bridge: Natural Language Space to Code Entity Space

The following diagram maps how linguistic concepts (like text direction or pronunciation guides) are represented by specific TypeScript interfaces and functions.

```mermaid
graph TB
    subgraph "Natural Language Concepts"
        Dir["Writing Direction (RTL/LTR)"]
        Pron["Pronunciation Guide"]
        Role["Translator Identity"]
        Variant["Dialect/Variant"]
    end

    subgraph "Code Entity Space (src/common/lang/)"
        LC["LangCode (Type)"]
        Iconfig["Config (Interface)"]
        LConfigs["LANG_CONFIGS (Data Object)"]
        GetLC["getLangConfig() (Function)"]
    end

    Dir -.->|direction| Iconfig
    Pron -.->|phoneticNotation| Iconfig
    Role -.->|rolePrompt| Iconfig
    Variant -.->|isVariant| Iconfig

    Iconfig --> LConfigs
    LC --> LConfigs
    LConfigs --> GetLC
```
**Sources:** [src/common/lang/data.ts:3-24](), [src/common/lang/index.ts:12-84]()

### Configuration Properties

The `Config` interface defines the following properties for each language:

| Property | Type | Purpose |
|----------|------|---------|
| `name` | `string` | Display name in native language (e.g., "Français", "日本語") |
| `nameEn` | `string` | English display name (e.g., "French", "Japanese") |
| `isVariant` | `boolean` | Whether this is a variant of another language (default `false`) |
| `isSource` | `boolean` | Can be used as source language for translation (default `true`) |
| `isTarget` | `boolean` | Can be used as target language for translation (default `true`) |
| `direction` | `'ltr' \| 'rtl'` | Text direction: left-to-right or right-to-left (default `'ltr'`) |
| `rolePrompt` | `string` | Custom role prompt for translator (default empty) |
| `genCommandPrompt` | `function` | Generates translation command based on source language |
| `phoneticNotation` | `string \| false` | Name of transcription system (e.g., "IPA", "Pinyin") or `false` if not applicable |

The `getLangConfig()` function merges default values with language-specific overrides to ensure all properties are present [src/common/lang/index.ts:362-377]().

**Sources:** [src/common/lang/data.ts:3-24](), [src/common/lang/index.ts:362-377]()

## Language Detection Engines

The application provides four different language detection engines, selectable by the user through the `languageDetectionEngine` setting. Each engine has different strengths in accuracy, speed, and network requirements.

### Detection Workflow

```mermaid
graph TD
    Text["Input Text"] --> Detect["detectLang()"]
    Detect --> Choice{"Engine Setting?"}
    
    Choice -->|"google"| G["googleDetectLang()"]
    Choice -->|"bing"| B["bingDetectLang()"]
    Choice -->|"baidu"| Ba["baiduDetectLang()"]
    Choice -->|"local/default"| L["localDetectLang()"]

    G --> Map["LangMap Mapping"]
    B --> Map
    Ba --> Map
    L --> Map

    Map --> CJK{"is zh?"}
    CJK -->|"yes"| Trad["isTraditional()"]
    Trad --> Result
    CJK -->|"no"| Result["LangCode Result"]
```
**Sources:** [src/common/lang/index.ts:342-360](), [src/common/traditional-or-simplified.ts:11-13]()

### Tiered Detection Strategy

1.  **Google Detection Engine**: Uses the Google Translate `gtx` client endpoint. It maps Google-specific codes (e.g., `zh-CN`) to internal `LangCode` [src/common/lang/index.ts:102-154]().
2.  **Bing/Microsoft Engine**: Implements a two-step process: fetching an auth token from the Edge translation endpoint and then calling the Cognitive Services API [src/common/lang/index.ts:156-206]().
3.  **Baidu Engine**: Utilizes the `fanyi.baidu.com/langdetect` endpoint, mapping Baidu's unique identifiers (e.g., `fra` for French) to standard codes [src/common/lang/index.ts:208-246]().
4.  **Local Detection Engine**: A character-based heuristic engine using Unicode ranges. It is the default fallback and operates entirely client-side [src/common/lang/index.ts:248-340]().

**Sources:** [src/common/lang/index.ts:102-360]()

### Local Detection Logic

The `localDetectLang` function performs frequency analysis on character ranges. It truncates input to 200 characters for performance [src/common/lang/index.ts:249-251](). It includes specific disambiguation logic for Chinese vs. Japanese (based on CJK Unified Ideographs) and Latin-based languages (English, Spanish, French, German) [src/common/lang/index.ts:319-331]().

**Sources:** [src/common/lang/index.ts:248-340]()

## Integration with Translation System

Language detection and configuration are deeply integrated into the translation pipeline in `src/common/translate.ts`.

### Word Mode Detection

The system uses `Intl.Segmenter` (where available) via the `isAWord` function to determine if a query should be treated as a dictionary lookup rather than a sentence translation [src/common/translate.ts:57-66]().

### Prompt Construction

The translation orchestration uses language metadata to build AI prompts:
-   **Phonetic Notation**: Requests transcription (e.g., IPA, Pinyin) based on `phoneticNotation` in `LANG_CONFIGS` [src/common/translate.ts:269-333]().
-   **RTL Support**: The `direction` property informs the UI and prompt constraints [src/common/lang/data.ts:9]().
-   **Custom Roles**: Specialized roles like "senior scholar" for Classical Chinese are injected via `rolePrompt` [src/common/lang/data.ts:87]().

**Sources:** [src/common/translate.ts:57-333](), [src/common/lang/data.ts:1-96]()

## Summary of Key Entities

| Code Entity | File | Description |
|-------------|------|-------------|
| `LangCode` | [src/common/lang/index.ts]() | Union type of all supported language identifiers. |
| `LANG_CONFIGS` | [src/common/lang/data.ts]() | Central registry of language metadata. |
| `detectLang` | [src/common/lang/index.ts]() | Orchestrator for detection engine selection. |
| `isTraditional` | [src/common/traditional-or-simplified.ts]() | Helper for Chinese script variant detection. |
| `QuoteProcessor` | [src/common/translate.ts]() | Utility to handle quoted segments in streaming translations. |

**Sources:** [src/common/lang/index.ts:1-385](), [src/common/lang/data.ts:1-376](), [src/common/translate.ts:80-93](), [src/common/traditional-or-simplified.ts:11-13]()

---

# Page: Settings and Configuration

# Settings and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/config.rs](src-tauri/src/config.rs)
- [src-tauri/src/tray.rs](src-tauri/src/tray.rs)
- [src-tauri/tauri.conf.json](src-tauri/tauri.conf.json)
- [src/common/components/GlobalSuspense.tsx](src/common/components/GlobalSuspense.tsx)
- [src/common/components/Settings.tsx](src/common/components/Settings.tsx)
- [src/common/constants.ts](src/common/constants.ts)
- [src/common/hooks/useCurrentThemeType.ts](src/common/hooks/useCurrentThemeType.ts)
- [src/common/hooks/useSettings.ts](src/common/hooks/useSettings.ts)
- [src/common/hooks/useTheme.ts](src/common/hooks/useTheme.ts)
- [src/common/hooks/useThemeDetector.ts](src/common/hooks/useThemeDetector.ts)
- [src/common/hooks/useThemeType.ts](src/common/hooks/useThemeType.ts)
- [src/common/types.ts](src/common/types.ts)
- [src/common/utils.ts](src/common/utils.ts)

</details>



This document covers the settings and configuration management system in nextai-translator. It describes how user preferences are stored, accessed, and synchronized across different deployment platforms, as well as the UI components that enable users to modify these settings.

## Overview

The application uses a dual-layer configuration system:

1.  **User Settings** (`ISettings`): Stored via platform-specific storage abstractions, containing AI provider credentials, UI preferences, and feature toggles. [src/common/types.ts:52-159]()
2.  **Desktop Configuration** (`Config`): Tauri-specific settings stored in `config.json`, primarily for system-level integrations like hotkeys and window behavior. [src-tauri/src/config.rs:37-50]()

Settings are accessed through a platform-agnostic abstraction layer that adapts to the runtime environment (browser extension, userscript, or Tauri desktop app).

**Sources:** [src/common/types.ts:52-159](), [src-tauri/src/config.rs:37-50](), [src/common/utils.ts:132-255]()

## Settings Persistence Architecture

### Platform Storage Abstraction
The settings system uses the `IBrowser` interface to abstract storage operations across platforms. The `getBrowser()` function returns platform-specific implementations of the `storage.sync` API. [src/common/types.ts:8-36]()

**Data Access Layer Diagram**
```mermaid
graph TB
    subgraph "Frontend Layer"
        SettingsUI["Settings.tsx"]
        useSettings["useSettings() Hook"]
    end
    
    subgraph "Data Access Layer"
        getSettings["getSettings() Function"]
        setSettings["setSettings() Function"]
        settingKeys["settingKeys Registry"]
    end
    
    subgraph "Platform Implementation"
        TauriPolyfill["Tauri Polyfill<br/>(File System)"]
        WebExtAPI["WebExtension API<br/>(storage.sync)"]
        UserscriptAPI["Userscript Polyfill<br/>(GM.setValue)"]
    end

    SettingsUI --> useSettings
    useSettings --> getSettings
    useSettings --> setSettings
    getSettings --> settingKeys
    getSettings --> TauriPolyfill
    getSettings --> WebExtAPI
    getSettings --> UserscriptAPI
```
**Sources:** [src/common/types.ts:32-36](), [src/common/utils.ts:41-130](), [src/common/hooks/useSettings.ts:7-29]()

### Desktop Configuration (Rust Backend)
In the Tauri desktop application, a secondary configuration layer handles system-level settings. The `CONFIG_CACHE` provides thread-safe access to these settings via a `Mutex`. [src-tauri/src/config.rs:52]()

**Desktop Config Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        UserPrefs["User Preferences"]
        HotkeyMap["Global Hotkeys"]
        ProxySettings["Proxy Config"]
    end

    subgraph "Code Entity Space"
        ConfigStruct["struct Config"]
        ConfigUpdatedEvent["ConfigUpdatedEvent"]
        get_config["get_config()"]
        CONFIG_CACHE["CONFIG_CACHE (Mutex)"]
        ConfigJSON["config.json"]
    end

    UserPrefs -.-> ConfigStruct
    HotkeyMap -.-> ConfigStruct
    ProxySettings -.-> ConfigStruct
    ConfigStruct --> get_config
    get_config --> CONFIG_CACHE
    CONFIG_CACHE --> ConfigJSON
    ConfigUpdatedEvent -.->|"Triggers Re-binding"| HotkeyMap
```
**Sources:** [src-tauri/src/config.rs:9-52](), [src-tauri/src/config.rs:54-87]()

## Settings Data Model

The `ISettings` interface defines all user-configurable options. Key categories include:

| Setting Category | Key Fields | Type | Description |
|:---|:---|:---|:---|
| **AI Provider** | `provider`, `apiKeys`, `apiURL`, `apiModel` | `Provider`, `string` | Active AI service and credentials. [src/common/types.ts:54-58]() |
| **Azure OpenAI** | `azureAPIKeys`, `azureAPIURL`, `azureAPIModel` | `string` | Azure-specific configuration. [src/common/types.ts:60-63]() |
| **Google Gemini** | `geminiAPIKey`, `geminiAPIURL`, `geminiAPIModel` | `string` | Gemini API configuration. [src/common/types.ts:70-72]() |
| **Claude** | `claudeAPIKey`, `claudeAPIURL`, `claudeThinking` | `string`, `boolean` | Anthropic Claude configuration. [src/common/types.ts:132-136, 156-157]() |
| **Ollama** | `ollamaAPIURL`, `ollamaAPIModel` | `string` | Local model configuration. [src/common/types.ts:122-125]() |
| **UI Preferences** | `themeType`, `fontSize`, `uiFontSize` | `ThemeType`, `number` | Visual customization. [src/common/types.ts:88, 152-153]() |
| **Desktop Hotkeys** | `hotkey`, `ocrHotkey`, `writingHotkey` | `string` | Global keyboard shortcuts. [src/common/types.ts:81-87]() |
| **Network** | `proxy.enabled`, `proxy.protocol`, `proxy.server` | `ProxyConfig` | HTTP/HTTPS proxy settings. [src/common/types.ts:110-120]() |

### Default Values and Migrations
The `getSettings()` function performs runtime schema migrations and populates defaults. For example, if `EdgeTTS` is selected as a provider, it is automatically migrated to `LocalTTS` because the public endpoint was deprecated. [src/common/utils.ts:185-189]()

**Common Defaults:**
* `defaultAPIURL`: `https://api.openai.com` [src/common/utils.ts:11]()
* `defaultProvider`: `OpenAI` [src/common/utils.ts:13]()
* `defaultTargetLanguage`: `zh-Hans` [src/common/utils.ts:22]()
* `defaulti18n`: `en` [src/common/utils.ts:26]()

## Settings UI Implementation

The `Settings.tsx` component is the primary interface for configuration management. It utilizes `baseui-sd` for the UI components and `Jotai`/`SWR` for state management.

### Key UI Sub-systems
* **API Model Selector**: Fetches available models from the selected provider via the engine abstraction layer. [src/common/components/Settings.tsx:769-920]()
* **TTS Voice Management**: Manages language-to-voice mappings for EdgeTTS and LocalTTS. [src/common/components/Settings.tsx:314-673]()
* **Theme Management**: The `useThemeType` and `useCurrentThemeType` hooks handle switching between Light, Dark, and "Follow System" modes. [src/common/hooks/useThemeType.ts:4-18](), [src/common/hooks/useCurrentThemeType.ts:6-18]()

**Sources:** [src/common/components/Settings.tsx:1-2400](), [src/common/hooks/useTheme.ts:5-9]()

## Desktop Configuration and Proxy

### config.json Lifecycle
On desktop, the application maintains `config.json` in the platform-specific app config directory (e.g., `xyz.yetone.apps.openai-translator`). [src-tauri/src/config.rs:105-109]()

1.  **Reading**: `get_config_content_by_app` reads the file and handles corrupted JSON by renaming it to `.corrupted` and resetting to defaults. [src-tauri/src/config.rs:134-150]()
2.  **Migration**: If an old directory name exists (e.g., `nextai-translator`), the backend automatically moves files to the new identifier. [src-tauri/src/config.rs:111-129]()
3.  **Caching**: The `CONFIG_CACHE` prevents repeated disk I/O. [src-tauri/src/config.rs:71-73]()

### Proxy Configuration
The desktop application supports HTTP/HTTPS proxies with optional Basic Authentication. [src-tauri/src/config.rs:18-33]()

**Proxy Implementation Logic**
```mermaid
graph TB
    subgraph "Frontend Input"
        UI_ProxyServer["Proxy Server/Port Input"]
        UI_ProxyAuth["Basic Auth Fields"]
    end

    subgraph "Rust Config Mapping"
        ProxyConfig["struct ProxyConfig"]
        BasicAuth["struct BasicAuth"]
    end

    subgraph "Network Layer"
        ReqwestClient["Reqwest Client Builder"]
        ProxyAll["reqwest::Proxy::all()"]
    end

    UI_ProxyServer --> ProxyConfig
    UI_ProxyAuth --> BasicAuth
    ProxyConfig --> ReqwestClient
    BasicAuth --> ProxyAll
    ProxyAll --> ReqwestClient
```
**Sources:** [src-tauri/src/config.rs:25-33](), [src/common/types.ts:110-120]()

## Settings Hooks and React State

The application uses `useSWR` to manage settings state with support for optimistic updates.

*   **`useSettings()`**: The primary hook for accessing and updating `ISettings`. It provides a `setSettings` function that performs an optimistic UI update before revalidation. [src/common/hooks/useSettings.ts:7-29]()
*   **`useThemeType()`**: Specifically tracks the user's preferred theme setting. [src/common/hooks/useThemeType.ts:4-18]()
*   **`useThemeDetector()`**: A low-level hook that listens to the browser's `prefers-color-scheme` media query. [src/common/hooks/useThemeDetector.ts:3-19]()

**Sources:** [src/common/hooks/useSettings.ts:7-29](), [src/common/hooks/useThemeDetector.ts:3-19](), [src/common/hooks/useTheme.ts:5-9]()

---

# Page: Action System

# Action System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/browser-extension/popup/index.css](src/browser-extension/popup/index.css)
- [src/common/components/ActionForm.tsx](src/common/components/ActionForm.tsx)
- [src/common/components/ActionManager.tsx](src/common/components/ActionManager.tsx)
- [src/common/components/Form/index.module.css](src/common/components/Form/index.module.css)
- [src/common/components/Toaster.tsx](src/common/components/Toaster.tsx)
- [src/common/components/Vocabulary.tsx](src/common/components/Vocabulary.tsx)
- [src/common/engines/claude.ts](src/common/engines/claude.ts)
- [src/common/engines/cohere.ts](src/common/engines/cohere.ts)
- [src/common/engines/gemini.ts](src/common/engines/gemini.ts)
- [src/common/engines/kimi.ts](src/common/engines/kimi.ts)
- [src/common/internal-services/action.ts](src/common/internal-services/action.ts)
- [src/common/lang/data.ts](src/common/lang/data.ts)
- [src/common/lang/index.ts](src/common/lang/index.ts)
- [src/common/services/action.ts](src/common/services/action.ts)
- [src/common/translate.ts](src/common/translate.ts)

</details>



The Action System provides a flexible prompt template mechanism that allows users to define and switch between different text processing modes. Actions control how input text is processed by AI providers through customizable role and command prompts. This system powers both built-in translation modes (translate, polish, summarize, explain-code, big-bang) and user-defined custom processing workflows.

For information about the translation execution pipeline, see [Translation System](#3.1). For AI provider integration details, see [AI Provider Integration](#3.2).

## Purpose and Scope

The Action System enables:
- **Mode switching**: Users can quickly switch between translation, polishing, summarization, code explanation, and custom modes.
- **Prompt customization**: Each action defines specific role and command prompts sent to AI providers.
- **Extensibility**: Users can create unlimited custom actions with their own prompt templates.
- **UI integration**: Actions appear as clickable buttons in the translator interface.
- **Persistence**: Actions are stored in IndexedDB and synchronized across sessions.

## Action Data Model

Actions are stored as database records with the following structure:

Title: Action Data Entity
```mermaid
erDiagram
    Action {
        number id PK "Unique identifier"
        string mode "Built-in mode: translate, polishing, etc."
        string name "Display name in UI"
        string icon "React-icon identifier"
        string rolePrompt "System role instructions"
        string commandPrompt "User task template"
        string outputRenderingFormat "markdown or latex"
        string groups "Categorization tags"
        number idx "Sort order for display"
    }
```

### Action Properties

| Property | Type | Description |
|----------|------|-------------|
| `id` | number | Unique identifier for custom actions. [src/common/internal-services/db:73-73]() |
| `mode` | TranslateMode | Built-in mode identifier (e.g., `translate`, `polishing`). [src/common/translate.ts:9-9]() |
| `name` | string | Display name shown in UI. [src/common/internal-services/db:75-75]() |
| `icon` | string | Icon name from `react-icons` library. [src/common/internal-services/db:76-76]() |
| `rolePrompt` | string | System-level prompt defining AI's persona. [src/common/internal-services/db:77-77]() |
| `commandPrompt` | string | User-level prompt template with placeholders. [src/common/internal-services/db:78-78]() |
| `idx` | number | Numerical index for manual sorting in the UI. [src/common/internal-services/db:81-81]() |

**Sources:** [src/common/internal-services/db:72-84](), [src/common/translate.ts:9-38]()

## Built-in vs Custom Actions

### Built-in Actions

The system supports several hardcoded modes defined in the `TranslateMode` type: [src/common/translate.ts:9-9](). These include:
- `translate`: Standard translation.
- `polishing`: Text refinement and grammar correction.
- `summarize`: Condensing text.
- `explain-code`: Specialized prompts for programming snippets.
- `big-bang`: Creative writing or expansion tasks.

### Custom Actions

Custom actions are user-defined and stored in the `actions` table of the IndexedDB. They allow for arbitrary prompt templates and are managed via the `ActionManager` UI. [src/common/components/ActionManager.tsx:157-160]()

## Action Service and UI Management

### ActionManager UI

The `ActionManager` component handles the display and orchestration of actions. It uses `useLiveQuery` to reactively update the list when the database changes. [src/common/components/ActionManager.tsx:157-157]()

Title: Action Management Data Flow
```mermaid
graph TB
    subgraph "UI Layer [ActionManager.tsx]"
        AM["ActionManager Component"]
        AF["ActionForm Component"]
    end

    subgraph "Service Layer [action.ts]"
        AS["actionService"]
    end

    subgraph "Persistence [db.ts]"
        DB[("IndexedDB (actions table)")]
    end

    AM -- "list()" --> AS
    AS -- "Dexie Query" --> DB
    AF -- "create() / update()" --> AS
    AS -- "db.actions.put()" --> DB
    AM -- "delete()" --> AS
    AS -- "db.actions.delete()" --> DB
```

**Sources:** [src/common/components/ActionManager.tsx:1-207](), [src/common/services/action.ts:1-6]()

### ActionForm and Placeholder Interpolation

The `ActionForm` component allows users to define the `commandPrompt`. These prompts support variable interpolation, which occurs during the translation request preparation in `translate.ts`.

Key placeholders include:
- `{{text}}`: The source text provided by the user.
- `{{sourceLang}}`: The name of the detected source language.
- `{{targetLang}}`: The name of the target language.

**Sources:** [src/common/components/ActionForm.tsx:1-100](), [src/common/translate.ts:448]()

## Prompt Construction Pipeline

When a translation is triggered, the `translate` function uses the `Action` object to build the final message for the AI engine.

Title: Prompt Construction Pipeline
```mermaid
sequenceDiagram
    participant UI as "Translator UI"
    participant T as "translate.ts"
    participant QP as "QuoteProcessor"
    participant E as "AbstractEngine (e.g., Gemini)"

    UI->>T: translate(query)
    Note over T: Extracts action.rolePrompt<br/>and action.commandPrompt
    T->>QP: new QuoteProcessor()
    Note over T: Substitutes {{text}} with user input
    T->>E: sendMessage(IMessageRequest)
    Note over E: Combines rolePrompt + commandPrompt
    E-->>T: Streamed Chunks
    T-->>UI: onMessage(content)
```

### Quote Handling

To ensure the AI strictly follows instructions and identifies the content to be processed, the `QuoteProcessor` class generates unique XML-like tags (e.g., `<abcd>...</abcd>`) to wrap the input text. [src/common/translate.ts:80-93](). This prevents "prompt injection" where the input text might contain commands that trick the AI.

**Sources:** [src/common/translate.ts:80-155](), [src/common/engines/gemini.ts:85-100](), [src/common/engines/claude.ts:49-58]()

## Built-in Mode Specifics

The system treats some modes with specialized logic:
- **Big Bang**: A specialized mode that might use an `articlePrompt` instead of standard text. [src/common/translate.ts:40-46]()
- **Thinking Budget**: For models like Claude 3.7 or Gemini 2.0 Pro, the action system can trigger "thinking" modes by setting a `thinkingBudget`. [src/common/translate.ts:68-78](), [src/common/engines/claude.ts:59-68](), [src/common/engines/gemini.ts:79-83]()

## History and Vocabulary Integration

Actions are linked to the history and vocabulary systems to provide context for saved items.
- **Vocabulary**: When words are collected, the system can generate example sentences or stories based on specific prompts. [src/common/components/Vocabulary.tsx:208-215]()
- **History**: Every entry in the history table stores the `actionId` or `mode` used to generate it, allowing users to filter past translations by the specific "Action" that created them.

**Sources:** [src/common/components/Vocabulary.tsx:189-215](), [src/common/internal-services/db:40-60]()

---

# Page: History and Vocabulary

# History and Vocabulary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/browser-extension/background/index.ts](src/browser-extension/background/index.ts)
- [src/browser-extension/popup/index.css](src/browser-extension/popup/index.css)
- [src/common/background/eventnames.ts](src/common/background/eventnames.ts)
- [src/common/background/fetch.spec.ts](src/common/background/fetch.spec.ts)
- [src/common/background/fetch.ts](src/common/background/fetch.ts)
- [src/common/background/services/history.ts](src/common/background/services/history.ts)
- [src/common/components/ActionManager.tsx](src/common/components/ActionManager.tsx)
- [src/common/components/Form/index.module.css](src/common/components/Form/index.module.css)
- [src/common/components/Toaster.tsx](src/common/components/Toaster.tsx)
- [src/common/components/TranslationHistory.tsx](src/common/components/TranslationHistory.tsx)
- [src/common/components/Vocabulary.tsx](src/common/components/Vocabulary.tsx)
- [src/common/internal-services/db.ts](src/common/internal-services/db.ts)
- [src/common/internal-services/history.ts](src/common/internal-services/history.ts)
- [src/common/services/history.ts](src/common/services/history.ts)
- [src/common/services/wordLookup.spec.ts](src/common/services/wordLookup.spec.ts)
- [src/common/services/wordLookup.ts](src/common/services/wordLookup.ts)
- [src/tauri/windows/HistoryWindow.tsx](src/tauri/windows/HistoryWindow.tsx)

</details>



## Purpose and Scope

This document covers the translation history tracking system, vocabulary collection features, and data persistence layer in nextai-translator. These systems enable users to retain translation context and curate personal word lists using IndexedDB (via Dexie) for cross-session data retention. This page details the service architecture, word lookup mechanisms, and the UI components for reviewing history and vocabulary.

## Overview

The application utilizes IndexedDB to maintain three primary persistent collections:
1.  **Translation History**: Automatic recording of all translation requests, results, and metadata (provider, model, token usage).
2.  **Vocabulary Collection**: User-managed list of words/phrases with review counts and definitions.
3.  **Actions**: User-defined translation modes and prompt templates (covered in [Action System](#3.5)).

These collections are managed through a centralized service layer that abstracts platform-specific storage details, particularly for browser extensions where database operations are proxied to the background script.

## Data Persistence (IndexedDB & Dexie)

The codebase uses **Dexie.js** to manage IndexedDB. The database is named `openai-translator` [src/common/internal-services/db.ts:58]().

### Database Schema
The schema has evolved through several versions to include history and action metadata:
*   **Vocabulary**: `word` (Primary Key), `reviewCount`, `description`, `updatedAt`, `createdAt` [src/common/internal-services/db.ts:64]().
*   **History**: `++id` (Auto-increment), `createdAt`, `updatedAt`, `text`, `translatedText`, `sourceLang`, `targetLang`, `actionId`, `actionMode`, `favorite` [src/common/internal-services/db.ts:67-68]().

### Platform Abstraction
Because browser extensions cannot access the same IndexedDB instance from content scripts and popups reliably, the system uses an internal service pattern:
1.  **Internal Services**: Direct Dexie operations (e.g., `historyInternalService`) [src/browser-extension/background/index.ts:7]().
2.  **Background Proxy**: In browser extensions, `browser.runtime.onMessage` listens for `BackgroundEventNames.historyService` and calls the internal service in the background worker [src/browser-extension/background/index.ts:137-144]().
3.  **Frontend Services**: Components call a unified `historyService` which handles the message passing logic [src/common/components/TranslationHistory.tsx:11]().

Sources: [src/common/internal-services/db.ts:52-70](), [src/browser-extension/background/index.ts:137-164](), [src/common/background/eventnames.ts]()

## History System

### Data Flow and Persistence
Translations are persisted via `historyService.create` or `historyService.update`. The system captures full context, including the AI provider and model used.

**Natural Language to Code Mapping:**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction["User finishes a translation"]
        HistoryView["User browses history"]
    end

    subgraph "Code Entity Space"
        Service["historyService (services/history.ts)"]
        InternalSvc["historyInternalService (internal-services/history.ts)"]
        DB["LocalDB (internal-services/db.ts)"]
        UI["TranslationHistory Component"]
        
        UserAction --> Service
        Service -->|"Message Passing (Extensions)"| InternalSvc
        InternalSvc -->|"Dexie put/add"| DB
        DB -->|"useLiveQuery"| UI
        HistoryView --> UI
    end
```
Sources: [src/common/internal-services/db.ts:34-50](), [src/common/components/TranslationHistory.tsx:11-12]()

### Translation History UI
The `TranslationHistory` component provides a searchable interface for past translations.
*   **Search/Filtering**: Supports text search and filtering by "Favorites Only" or specific "Actions" [src/common/components/TranslationHistory.tsx:166-175]().
*   **Reactivity**: Uses `useLiveQuery` to automatically update the list when new translations are added to the DB [src/common/components/TranslationHistory.tsx:12]().
*   **Restoration**: Users can click a restore button to send a `history:restore` event, bringing an old translation back into the main translator view [src/tauri-apps/windows/HistoryWindow.tsx:26-28]().

Sources: [src/common/components/TranslationHistory.tsx:157-224](), [src/tauri/windows/HistoryWindow.tsx:12-41]()

## Vocabulary System

### Word Lookup (Dictionary Integration)
When a single word is translated, the system can perform a supplementary lookup using the Free Dictionary API.
*   **Function**: `lookupEnglishWord(word)` [src/common/services/wordLookup.ts:69]().
*   **Parsing**: `parseDictionaryResponse` extracts part of speech, definitions, and examples [src/common/services/wordLookup.ts:34-67]().
*   **Caching**: Results are cached in a local `Map` to prevent redundant network requests [src/common/services/wordLookup.ts:32]().

### Vocabulary Collection and Review
The `Vocabulary` component manages the "Wordbook".
*   **Collection**: Users can "star" a word, which triggers `vocabularyService.putItem` [src/common/components/Vocabulary.tsx:22]().
*   **Review/Spaced Repetition**: Each item tracks `reviewCount`. The UI allows "Random" review sessions where users can cycle through words using a dice icon [src/common/components/Vocabulary.tsx:93-114]().
*   **AI Integration**: The "Story" or "Sentence" features use the AI to generate contextual examples for the collected words [src/common/components/Vocabulary.tsx:208-215]().

**Vocabulary Logic Flow:**
```mermaid
sequenceDiagram
    participant UI as Vocabulary Component
    participant VS as vocabularyService
    participant Dict as Dictionary API
    participant DB as IndexedDB (Dexie)

    UI->>Dict: lookupEnglishWord("apple")
    Dict-->>UI: WordLookupPreview (meanings, phonetic)
    UI->>VS: putItem(VocabularyItem)
    VS->>DB: vocabulary.put(item)
    DB-->>UI: useLiveQuery updates list
```
Sources: [src/common/services/wordLookup.ts:69-90](), [src/common/components/Vocabulary.tsx:189-220]()

## Data Export and Utilities

### CSV Export
Both History and Vocabulary data can be exported to CSV files.
*   **Utility**: The system processes rows into a CSV string, handling quotes and line breaks.
*   **Platform Specifics**: On Desktop (Tauri), it uses `@tauri-apps/plugin-fs` to write directly to the disk. In browser extensions, it generates a Data URI and triggers a browser download.

### Metadata Management
The `ActionManager` component allows users to organize the "Actions" (modes) stored in the database.
*   **Reordering**: Uses `baseui-sd/dnd-list` for drag-and-drop reordering, which updates the `idx` property in the database [src/common/components/ActionManager.tsx:11]().
*   **Persistence**: `actionService.list()` is reactively bound to the UI [src/common/components/ActionManager.tsx:157]().

Sources: [src/common/components/ActionManager.tsx:152-208](), [src/common/internal-services/db.ts:17-32]()

## Summary of Services

| Service | File Path | Primary Responsibility |
| :--- | :--- | :--- |
| `historyService` | `src/common/services/history.ts` | Orchestrates history persistence across platforms. |
| `vocabularyService` | `src/common/services/vocabulary.ts` | Manages word collection and review metadata. |
| `actionService` | `src/common/services/action.ts` | Manages custom prompts and translation modes. |
| `wordLookup` | `src/common/services/wordLookup.ts` | Fetches dictionary definitions for English words. |
| `LocalDB` | `src/common/internal-services/db.ts` | Dexie database definition and schema migrations. |

Sources: [src/common/internal-services/db.ts:52-79](), [src/common/services/wordLookup.ts:1-12]()

---

# Page: Desktop Application (Tauri)

# Desktop Application (Tauri)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/main.rs](src-tauri/src/main.rs)
- [src-tauri/src/utils.rs](src-tauri/src/utils.rs)
- [src-tauri/src/windows.rs](src-tauri/src/windows.rs)
- [src-tauri/src/writing.rs](src-tauri/src/writing.rs)
- [src/tauri/App.tsx](src/tauri/App.tsx)
- [src/tauri/bindings.ts](src/tauri/bindings.ts)
- [src/tauri/index.html](src/tauri/index.html)
- [src/tauri/utils.ts](src/tauri/utils.ts)

</details>



## Purpose and Scope

This document describes the Tauri-based desktop application implementation of nextai-translator. The Tauri application provides native operating system integration, including global hotkeys, system tray, clipboard access, window management, OCR, and cross-application text insertion. 

For information about the frontend React components and translation logic shared across platforms, see [Frontend Architecture](#2.2). For details about AI provider integration, see [AI Provider Integration](#3.2). For platform-specific features like OCR and writing assistance, see the child pages linked below.

---

## Application Architecture

The Tauri desktop application follows a hybrid architecture with a Rust backend handling system-level operations and a TypeScript/React frontend providing the user interface. Communication occurs through Tauri's IPC (Inter-Process Communication) system using commands (frontend→backend) and events (backend→frontend).

**Application Initialization Flow**

```mermaid
flowchart TB
    Start["main() entry point"]
    InitTokio["init_tokio_runtime()"]
    
    BuildApp["Build Tauri app<br/>with plugins"]
    
    SetupPlugins["Initialize plugins:<br/>aptabase, notification,<br/>autostart, updater,<br/>global-shortcut"]
    
    SetupHandler["Setup app.setup()"]
    
    MountEvents["Mount specta events"]
    InitHandle["Store APP_HANDLE"]
    CreateTray["create_tray()"]
    
    CreateWindows["Create initial windows:<br/>- thumb window<br/>- translator window"]
    
    CheckPerms["query_accessibility_permissions()"]
    
    LaunchIPC["Launch IPC server<br/>(tiny_http)"]
    
    RunApp["app.run()"]
    
    BindHotkeys["bind_mouse_hook()"]
    
    Start --> InitTokio
    InitTokio --> BuildApp
    
    BuildApp --> SetupPlugins
    SetupPlugins --> SetupHandler
    
    SetupHandler --> MountEvents
    MountEvents --> InitHandle
    InitHandle --> CreateTray
    CreateTray --> CreateWindows
    CreateWindows --> CheckPerms
    CheckPerms --> LaunchIPC
    LaunchIPC --> RunApp
    
    RunApp --> BindHotkeys
```

**Sources:** [src-tauri/src/main.rs:317-584]()

The application entry point performs these initialization steps:

1. **Tokio Runtime Setup** - Creates a custom multi-threaded Tokio runtime via `init_tokio_runtime` and sets it as Tauri's async runtime [src-tauri/src/main.rs:89-112]().
2. **System Information** - Queries CPU vendor ID using `sysinfo` to determine hardware capabilities [src-tauri/src/main.rs:29-30](), [src-tauri/src/main.rs:67-67]().
3. **Plugin Initialization** - Configures Tauri plugins for analytics (`tauri-plugin-aptabase`), notifications, autostart, and global shortcuts [src-tauri/src/main.rs:30-31](), [src-tauri/src/main.rs:59-59]().
4. **Specta Bindings** - Generates TypeScript bindings from Rust command/event definitions using `tauri-specta` [src-tauri/src/main.rs:33-33](), [src-tauri/src/main.rs:328-368]().
5. **IPC Server** - Launches a background thread running a `tiny_http` server to handle external text selection requests from PopClip or SnipDo [src-tauri/src/main.rs:139-161]().

---

## Window Management System

The application manages multiple specialized windows. Each window type follows a lazy creation pattern where windows are created on first access and reused thereafter.

**Window Entity Mapping**

```mermaid
classDiagram
    class AppRouter {
        <<TypeScript>>
        +translator
        +settings
        +action_manager
        +thumb
        +updater
        +screenshot
        +history
        +inline_lookup
        +quick_translator
        +writing_indicator
    }
    class RustWindows {
        <<Rust>>
        +TRANSLATOR_WIN_NAME
        +SETTINGS_WIN_NAME
        +ACTION_MANAGER_WIN_NAME
        +THUMB_WIN_NAME
        +INLINE_LOOKUP_WIN_NAME
        +WRITING_INDICATOR_WIN_NAME
    }
    AppRouter ..> RustWindows : matches label
```

**Sources:** [src/tauri/App.tsx:14-25](), [src-tauri/src/windows.rs:22-32]()

### Key Window Subsystems
- **Multi-Window Architecture**: The `App.tsx` router maps Tauri window labels to React components [src/tauri/App.tsx:27-30]().
- **Visibility Optimization**: Windows are often hidden rather than closed to improve performance, with specific logic for WebView2 visibility recovery on Windows [src-tauri/src/windows.rs:127-129]().
- **Positioning**: The translator window can be positioned near the cursor or restored to its previous position based on user settings [src-tauri/src/windows.rs:126-157]().

For details, see [Window Management](#4.1).

---

## System Integration Features

### Global Hotkeys
System-wide keyboard shortcuts are managed via `tauri-plugin-global-shortcut`. Hotkeys are bound for main translation, OCR, and writing assistant modes [src/tauri/utils.ts:31-144](). Re-binding occurs automatically when settings are saved [src/tauri/utils.ts:146-153]().

For details, see [Global Hotkeys](#4.6).

### System Tray Integration
The application resides in the system tray, providing a menu for quick actions and status updates (e.g., update availability) [src-tauri/src/tray.rs:38-74](). It responds to `ConfigUpdatedEvent` to rebuild the menu when hotkeys or settings change [src-tauri/src/main.rs:34-34]().

For details, see [System Tray Integration](#4.2).

### Clipboard and Input Simulation
The application interacts with other desktop programs by reading the clipboard and simulating keystrokes using the `enigo` crate [src-tauri/src/utils.rs:5-5](). On macOS, AppleScript resources are used for high-fidelity copy/paste/select-all operations [src-tauri/src/utils.rs:36-53]().

For details, see [Clipboard and Input Simulation](#4.3).

### OCR and Writing Assistant
- **OCR System**: Captures screenshots and performs optical character recognition using native platform APIs or Tesseract.js fallback [src-tauri/src/ocr.rs:41-41]().
- **Writing Assistant**: Streams AI-generated text directly into the active application's input field using `write_to_input` [src-tauri/src/writing.rs:51-51]().

For details, see [OCR System](#4.4) and [Writing Assistant](#4.5).

---

## IPC Command and Event System

Communication between the TypeScript frontend and Rust backend uses Tauri's command/event architecture with type-safe bindings.

**IPC Bridge Mapping**

| Command (TS) | Rust Implementation | Purpose |
|--------------|---------------------|---------|
| `commands.writingCommand` | `writing_command()` | Initiates text replacement flow [src-tauri/src/writing.rs:108-180]() |
| `commands.startOcr` | `start_ocr()` | Triggers screenshot capture [src-tauri/src/ocr.rs:167-175]() |
| `commands.fetchStream` | `fetch_stream()` | Proxied HTTP streaming [src-tauri/src/fetch.rs:39-39]() |
| `commands.getUpdateResult` | `get_update_result()` | Polls background update status [src-tauri/src/main.rs:116-121]() |

**Sources:** [src/tauri/bindings.ts:5-130](), [src-tauri/src/main.rs:329-350]()

---

## Update System
The application features an automatic update mechanism that checks for new versions in the background. It uses `tauri-plugin-updater` and displays results via a dedicated `UpdaterWindow` [src-tauri/src/main.rs:76-87]().

For details, see [Update System](#4.7).

---

## Backend Modules

The Rust backend is organized into focused modules:

- **`config.rs`**: Manages configuration persistence and the `ConfigUpdatedEvent` [src-tauri/src/main.rs:38-38]().
- **`fetch.rs`**: Handles streaming network requests, essential for AI chat responses [src-tauri/src/main.rs:39-39]().
- **`insertion.rs`**: Manages window focus memory and text insertion into external apps [src-tauri/src/main.rs:21-23]().
- **`utils.rs`**: Provides cross-platform utilities for input simulation and clipboard management [src-tauri/src/utils.rs:1-240]().

**Sources:** [src-tauri/src/main.rs:6-16]()

---

# Page: Window Management

# Window Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/main.rs](src-tauri/src/main.rs)
- [src-tauri/src/windows.rs](src-tauri/src/windows.rs)
- [src/common/hooks/useMemoWindow.ts](src/common/hooks/useMemoWindow.ts)
- [src/common/hooks/usePinned.ts](src/common/hooks/usePinned.ts)
- [src/common/universal-fetch.ts](src/common/universal-fetch.ts)
- [src/tauri/bindings.ts](src/tauri/bindings.ts)
- [src/tauri/components/Window.tsx](src/tauri/components/Window.tsx)
- [src/tauri/windows/QuickTranslatorWindow.tsx](src/tauri/windows/QuickTranslatorWindow.tsx)
- [src/tauri/windows/ThumbWindow.tsx](src/tauri/windows/ThumbWindow.tsx)
- [src/tauri/windows/TranslatorWindow.tsx](src/tauri/windows/TranslatorWindow.tsx)
- [src/tauri/windows/WritingIndicatorWindow.tsx](src/tauri/windows/WritingIndicatorWindow.tsx)

</details>



This document describes the window management system in the desktop Tauri application, including window types, lifecycle management, positioning strategies, and platform-specific behaviors.

For information about system tray integration and menu management, see [4.2](). For global hotkeys that trigger window visibility, see [4.6]().

---

## Overview

The window management system orchestrates multiple specialized windows in the Tauri desktop application. Each window serves a distinct purpose and has its own lifecycle, positioning behavior, and visual properties. The system uses a lazy initialization pattern where windows are created on first access and persist throughout the application's lifetime, being shown/hidden as needed rather than created/destroyed.

The implementation is split between Rust backend code that handles native window operations ([src-tauri/src/windows.rs]()) and TypeScript/React frontend code that renders window content ([src/tauri/App.tsx](), [src/tauri/windows/]()).

Sources: [src-tauri/src/windows.rs:1-644](), [src/tauri/bindings.ts:5-130]()

---

## Window Types and Identifiers

The application manages several distinct window types, each identified by a constant string label. These labels are used for window registration, retrieval, and routing.

**Window Type Registry**

```mermaid
graph TB
    subgraph "Window Constants (windows.rs)"
        TRANSLATOR["TRANSLATOR_WIN_NAME<br/>'translator'"]
        SETTINGS["SETTINGS_WIN_NAME<br/>'settings'"]
        ACTION_MGR["ACTION_MANAGER_WIN_NAME<br/>'action_manager'"]
        UPDATER["UPDATER_WIN_NAME<br/>'updater'"]
        THUMB["THUMB_WIN_NAME<br/>'thumb'"]
        HISTORY["HISTORY_WIN_NAME<br/>'history'"]
        INLINE["INLINE_LOOKUP_WIN_NAME<br/>'inline_lookup'"]
        QUICK["QUICK_TRANSLATOR_WIN_NAME<br/>'quick_translator'"]
        WRITING["WRITING_INDICATOR_WIN_NAME<br/>'writing_indicator'"]
        SCREENSHOT["SCREENSHOT_WIN_NAME<br/>'screenshot'"]
    end
    
    subgraph "React Components (App.tsx / windows/)"
        TranslatorComp["TranslatorWindow"]
        SettingsComp["SettingsWindow"]
        ActionMgrComp["ActionManagerWindow"]
        UpdaterComp["UpdaterWindow"]
        ThumbComp["ThumbWindow"]
        HistoryComp["HistoryWindow"]
        QuickComp["QuickTranslatorWindow"]
        WritingComp["WritingIndicatorWindow"]
    end
    
    TRANSLATOR --> TranslatorComp
    SETTINGS --> SettingsComp
    ACTION_MGR --> ActionMgrComp
    UPDATER --> UpdaterComp
    THUMB --> ThumbComp
    HISTORY --> HistoryComp
    QUICK --> QuickComp
    WRITING --> WritingComp
```

Sources: [src-tauri/src/windows.rs:22-32](), [src/tauri/windows/TranslatorWindow.tsx:31-200](), [src/tauri/windows/QuickTranslatorWindow.tsx:21-86]()

| Window | Constant | Purpose | Implementation |
|--------|----------|---------|----------------|
| **Translator** | `TRANSLATOR_WIN_NAME` | Main translation interface | [src/tauri/windows/TranslatorWindow.tsx]() |
| **Quick Translator** | `QUICK_TRANSLATOR_WIN_NAME` | Floating context-aware lookup | [src/tauri/windows/QuickTranslatorWindow.tsx]() |
| **Writing Indicator** | `WRITING_INDICATOR_WIN_NAME` | HUD for writing assistance progress | [src/tauri/windows/WritingIndicatorWindow.tsx]() |
| **Thumb** | `THUMB_WIN_NAME` | Small icon shown on text selection | [src/tauri/windows/ThumbWindow.tsx]() |
| **Settings** | `SETTINGS_WIN_NAME` | Configuration UI | - |
| **Action Manager** | `ACTION_MANAGER_WIN_NAME` | Custom action/prompt editor | - |
| **History** | `HISTORY_WIN_NAME` | Translation history browser | - |

Sources: [src-tauri/src/windows.rs:22-32](), [src/tauri/windows/WritingIndicatorWindow.tsx:162-230]()

---

## Window Lifecycle Management

### Lazy Initialization Pattern

Windows follow a lazy initialization pattern implemented through `get_*_window()` functions. Each function checks if a window with the given label already exists using `handle.get_webview_window()`. If found, the existing window is unminimized and returned. If not found, a new window is built using `WebviewWindowBuilder`.

**Window Retrieval Flow**

```mermaid
sequenceDiagram
    participant Caller
    participant GetWindow as "get_translator_window()"
    participant AppHandle as "APP_HANDLE"
    participant Builder as "WebviewWindowBuilder"
    participant Window as "WebviewWindow"
    
    Caller->>GetWindow: Request window
    GetWindow->>AppHandle: get_webview_window("translator")
    
    alt Window exists
        AppHandle-->>GetWindow: Some(window)
        GetWindow->>Window: unminimize()
        GetWindow->>Window: set_focus()
        GetWindow-->>Caller: Return existing window
    else Window does not exist
        AppHandle-->>GetWindow: None
        GetWindow->>Builder: new(handle, "translator", url)
        GetWindow->>Builder: Configure size, resizability, etc.
        Builder->>Builder: build_window()
        Builder-->>GetWindow: New window
        GetWindow-->>Caller: Return new window
    end
```

Sources: [src-tauri/src/windows.rs:364-460](), [src-tauri/src/windows.rs:470-497]()

### WebView2 Visibility Optimization (Windows)

On Windows, hidden WebView2 windows continue to consume CPU for CSS animations. The application implements two optimizations:
1. **Conditional Rendering**: `QuickTranslatorWindow` and `WritingIndicatorWindow` use internal `tick` or `visible` state to delay mounting heavy sub-components until the window is actually shown. [src/tauri/windows/QuickTranslatorWindow.tsx:78-80](), [src/tauri/windows/WritingIndicatorWindow.tsx:171-172]()
2. **Self-Healing Visibility**: A watchdog in `Window.tsx` detects if the browser thinks it's hidden while the user is interacting with it, calling `recover_webview_visibility` to force a re-evaluation. [src/tauri/components/Window.tsx:186-215]()

Sources: [src/tauri/components/Window.tsx:186-215](), [src/tauri/bindings.ts:127-129]()

### Window State Operations

**Showing and Hiding**

The translator window uses a platform-specific hiding mechanism. On macOS, `tauri::AppHandle::hide` is called to ensure the application menu bar and focus are handled correctly. [src-tauri/src/windows.rs:166-183]()

**Thumb Window Special Behavior**

The thumb window (small icon shown on text selection) has unique state management:
- `show_thumb(x, y)`: Shows at coordinates.
- `close_thumb()`: Hides by moving to (-100, -100) and removing always-on-top. [src-tauri/src/windows.rs:203-214]()
- `delete_thumb()`: Closes/destroys the window. [src-tauri/src/windows.rs:191-201]()

---

## Window Positioning Strategies

### Monitor Detection

The system determines the current monitor based on mouse cursor position using `get_current_monitor()`. This function iterates through all available monitors and finds which one contains the mouse coordinates. [src-tauri/src/windows.rs:56-90]()

### Translator Window Positioning

The translator window supports three positioning modes:
1. **Restore Previous**: Restores last saved position and size from `localStorage` via `useMemoWindow`. [src/common/hooks/useMemoWindow.ts:25-52]()
2. **Mouse Position**: Places near mouse, adjusted to stay within monitor bounds via `position_translator_window_to_cursor`. [src-tauri/src/windows.rs:413-451]()
3. **Center**: Centers window on current monitor. [src-tauri/src/windows.rs:388-390]()

```mermaid
flowchart TD
    Start["Position at mouse"]
    GetMouse["Get mouse coords"]
    GetWindowSize["Get window size"]
    GetMonitor["Get monitor bounds"]
    
    Start --> GetMouse
    GetMouse --> GetWindowSize
    GetWindowSize --> GetMonitor
    
    InitPos["window_pos = mouse_pos"]
    GetMonitor --> InitPos
    
    CheckRight{"window_x + width > monitor_right?"}
    InitPos --> CheckRight
    
    CheckRight -->|Yes| AdjustRight["window_x = monitor_right - width"]
    CheckRight -->|No| CheckBottom
    AdjustRight --> CheckBottom
    
    CheckBottom{"window_y + height > monitor_bottom?"}
    CheckBottom -->|Yes| AdjustBottom["window_y = monitor_bottom - height"]
    CheckBottom -->|No| SetPosition
    AdjustBottom --> SetPosition
    
    SetPosition["set_position(window_pos)"]
```

Sources: [src-tauri/src/windows.rs:413-451](), [src/common/hooks/useMemoWindow.ts:19-64]()

---

## Platform-Specific Window Configuration

### macOS AppKit Constraints

On macOS, windows use `TitleBarStyle::Overlay` and `hidden_title(true)` to achieve a modern native look. [src-tauri/src/windows.rs:320-330]()
The `Window.tsx` component also applies `NSWindow` collection behaviors to ensure the window can join all spaces/workspaces. [src-tauri/src/windows.rs:295-318]()

### Visual Effects

Background effects are applied in `Window.tsx` based on the user's `enableBackgroundBlur` setting:
- **macOS**: `Effect.WindowBackground` with a 12px radius. [src/tauri/components/Window.tsx:162-165]()
- **Windows**: `Effect.Mica` (Windows 11 material). [src/tauri/components/Window.tsx:167-168]()

Sources: [src/tauri/components/Window.tsx:147-175]()

---

## Frontend Window Routing

### Component Mapping

The `App.tsx` component acts as the top-level router, mapping the Tauri window label to a specific React component.

```typescript
// From src/tauri/App.tsx
const windowsMap: Record<string, typeof TranslatorWindow> = {
    translator: TranslatorWindow,
    action_manager: ActionManagerWindow,
    settings: SettingsWindow,
    thumb: ThumbWindow,
    updater: UpdaterWindow,
    screenshot: ScreenshotWindow,
    history: HistoryWindow,
    inline_lookup: TranslatorWindow,
    quick_translator: QuickTranslatorWindow,
    writing_indicator: WritingIndicatorWindow,
}
```

Sources: [src/tauri/App.tsx:11-23]()

### Window Initialization Hook

The `useMemoWindow` hook handles size and position persistence. It listens for `onMoved` and `onResized` events to save the window state to `localStorage`. [src/common/hooks/useMemoWindow.ts:74-91]()

---

## Always-On-Top State Management

The translator window supports an "always-on-top" (pinned) state stored in the global `ALWAYS_ON_TOP` atomic boolean. [src-tauri/src/main.rs:66]()

**Pin State Synchronization**

```mermaid
sequenceDiagram
    participant UI as "Frontend UI"
    participant Hook as "usePinned.ts"
    participant Rust as "windows.rs"
    
    UI->>Hook: setPinned(true)
    Hook->>Hook: emit('pinned-from-window-event')
    Hook-->>Rust: Tauri Event
    Rust->>Rust: window.set_always_on_top(true)
    Rust->>Rust: ALWAYS_ON_TOP.store(true)
    
    Note over Rust: Tray can also trigger this
    Rust->>Hook: emit('pinned-from-tray-event')
    Hook->>UI: Update state
```

Sources: [src-tauri/src/windows.rs:100-116](), [src/common/hooks/usePinned.ts:6-41](), [src/tauri/bindings.ts:30-32]()

---

## Window Commands and Events

### Key Functions

| Function | File | Description |
|----------|------|-------------|
| `show_translator_window` | [src-tauri/src/windows.rs]() | Core logic for creating/showing the main window. |
| `show_writing_indicator` | [src-tauri/src/windows.rs]() | Positions and shows the HUD below the input caret. |
| `recover_webview_visibility` | [src-tauri/src/windows.rs]() | Fixes WebView2 throttling issues on Windows. |
| `useMemoWindow` | [src/common/hooks/useMemoWindow.ts]() | Frontend hook for size/position persistence. |

Sources: [src-tauri/src/windows.rs:126-157](), [src-tauri/src/windows.rs:596-618](), [src/common/hooks/useMemoWindow.ts:19-64]()

---

# Page: System Tray Integration

# System Tray Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/config.rs](src-tauri/src/config.rs)
- [src-tauri/src/main.rs](src-tauri/src/main.rs)
- [src-tauri/src/tray.rs](src-tauri/src/tray.rs)
- [src-tauri/src/windows.rs](src-tauri/src/windows.rs)
- [src-tauri/tauri.conf.json](src-tauri/tauri.conf.json)
- [src/tauri/bindings.ts](src/tauri/bindings.ts)

</details>



## Purpose and Scope

This document describes the system tray integration for the desktop Tauri application. The system tray provides persistent access to the application through an icon in the operating system's tray/notification area, offering quick access to common functions and settings without requiring the main window to be visible.

For information about window management and display behavior, see [Window Management](4.1). For information about global hotkeys that complement tray actions, see [Global Hotkeys](4.6).

---

## Overview

The system tray integration provides a menu-driven interface accessible from the OS notification area. The tray menu dynamically updates based on application state (pin status, update availability, configuration changes) and supports both menu-based interaction and direct icon click handling.

The implementation consists of:
- A single tray icon defined in `tauri.conf.json` [src-tauri/tauri.conf.json:84-88]()
- Dynamic menu construction in `tray.rs` [src-tauri/src/tray.rs:38-83]()
- Event-driven updates triggered by state changes like `ConfigUpdatedEvent` [src-tauri/src/config.rs:9-10]()
- Platform-specific icon rendering (template mode for macOS) [src-tauri/tauri.conf.json:86-86]()

**Sources:** [src-tauri/src/tray.rs:1-130](), [src-tauri/tauri.conf.json:84-88]()

---

## Tray Menu Structure

The system tray menu contains primary items organized into two logical groups, with dynamic text for updates and pinning status.

| Menu Item | Hotkey | Action | Dynamic |
|-----------|--------|--------|---------|
| Check for Updates | - | `show_updater_window()` | Text changes when update available [src-tauri/src/tray.rs:49-53]() |
| Settings | Cmd/Ctrl+, | `show_settings_window()` | Static hotkey [src-tauri/src/tray.rs:54-54]() |
| OCR | Config-driven | `ocr()` | Hotkey from `config.ocr_hotkey` [src-tauri/src/tray.rs:55-55]() |
| Show | Config-driven | `show_translator_window()` | Hotkey from `config.display_window_hotkey` [src-tauri/src/tray.rs:56-56]() |
| Hide | - | `window.hide()` | Static [src-tauri/src/tray.rs:57-57]() |
| Pin / Unpin | - | `set_translator_window_always_on_top()` | Text toggles with `ALWAYS_ON_TOP` [src-tauri/src/tray.rs:59-61]() |
| Quit | - | `app.exit(0)` | Platform-specific implementation [src-tauri/src/tray.rs:63-66]() |

### Natural Language to Code Entity Space: Tray Components

```mermaid
graph TD
    TrayIcon["System Tray Icon<br/>(tauri.conf.json: trayIcon)"]
    
    subgraph "Menu Items (tray.rs)"
        CheckUpdates["Check for Updates<br/>MenuItem::with_id('check_for_updates')"]
        Settings["Settings<br/>MenuItem::with_id('settings')"]
        OCR["OCR<br/>MenuItem::with_id('ocr')"]
        Show["Show<br/>MenuItem::with_id('show')"]
        Hide["Hide<br/>PredefinedMenuItem::hide"]
        Pin["Pin/Unpin<br/>MenuItem::with_id('pin')"]
        Separator["Separator<br/>PredefinedMenuItem::separator"]
        Quit["Quit<br/>PredefinedMenuItem::quit"]
    end
    
    subgraph "Backend Entities (main.rs / windows.rs)"
        ShowUpdater["show_updater_window()"]
        ShowSettings["show_settings_window()"]
        TriggerOCR["ocr()"]
        ShowTranslator["show_translator_window()"]
        AlwaysOnTop["ALWAYS_ON_TOP (AtomicBool)"]
        TogglePin["set_translator_window_always_on_top()"]
    end
    
    TrayIcon --> CheckUpdates
    TrayIcon --> Settings
    TrayIcon --> OCR
    TrayIcon --> Show
    TrayIcon --> Hide
    TrayIcon --> Pin
    TrayIcon --> Separator
    TrayIcon --> Quit
    
    CheckUpdates --> ShowUpdater
    Settings --> ShowSettings
    OCR --> TriggerOCR
    Show --> ShowTranslator
    Pin --> TogglePin
    TogglePin -.-> AlwaysOnTop
```

**Sources:** [src-tauri/src/tray.rs:38-80](), [src-tauri/src/windows.rs:100-116]()

---

## Initialization and Lifecycle

The tray initialization occurs during application setup and is re-triggered whenever the configuration or UI state (like pinning) changes.

```mermaid
sequenceDiagram
    participant Main as main.rs
    participant Tray as tray::create_tray
    participant Config as config::get_config
    participant Menu as tauri::menu::Menu
    participant TrayIcon as app.tray_by_id("tray")
    
    Main->>Tray: create_tray(&app_handle)
    Tray->>Config: get_config()
    Config-->>Tray: Config (hotkeys)
    
    Note over Tray: Check UPDATE_RESULT Mutex
    alt Update Available
        Tray->>Tray: set_text("💡 New version available!")
    end
    
    Note over Tray: Check ALWAYS_ON_TOP Atomic
    alt Pinned
        Tray->>Tray: set_text("Unpin")
    end
    
    Tray->>Menu: Menu::with_items(items)
    Tray->>TrayIcon: tray.set_menu(menu)
    
    Note over Tray: Check TRAY_EVENT_REGISTERED
    alt First Run
        Tray->>TrayIcon: on_menu_event(...)
        Tray->>TrayIcon: on_tray_icon_event(...)
    end
```

**Key Lifecycle States:**
- **`TRAY_EVENT_REGISTERED`**: An `AtomicBool` ensuring that menu event handlers are only attached once, even if the menu is rebuilt multiple times [src-tauri/src/tray.rs:36, 84-87]().
- **`UPDATE_RESULT`**: A `Mutex` holding the current update status, used to modify the "Check for Updates" menu item text [src-tauri/src/main.rs:82-85, src-tauri/src/tray.rs:49-53]().
- **`ALWAYS_ON_TOP`**: An `AtomicBool` used to toggle between "Pin" and "Unpin" labels [src-tauri/src/main.rs:66, src-tauri/src/tray.rs:59-61]().

**Sources:** [src-tauri/src/tray.rs:38-130](), [src-tauri/src/main.rs:65-87]()

---

## Event-Driven Updates

The tray menu is not static; it responds to events from the frontend and internal background tasks.

### Pin State Synchronization
The application uses two events to keep the tray menu and the translator window in sync regarding the "Always on Top" (pin) status:
1. **`PinnedFromTrayEvent`**: Emitted when the user toggles pinning via the tray menu [src-tauri/src/tray.rs:21-23, 112-113]().
2. **`PinnedFromWindowEvent`**: Emitted when the user toggles pinning via the window's UI button [src-tauri/src/tray.rs:26-28]().

Both events trigger a call to `create_tray()` to refresh the menu text [src-tauri/src/tray.rs:114]().

### Configuration Lifecycle (`ConfigUpdatedEvent`)
When the user saves new settings in the frontend:
1. The frontend emits `ConfigUpdatedEvent` [src-tauri/src/config.rs:9-10]().
2. The Rust backend listens for this event.
3. It calls `clear_config_cache()` to drop the stale `CONFIG_CACHE` [src-tauri/src/config.rs:91-93]().
4. It calls `create_tray()` to rebuild the menu with updated hotkey labels [src-tauri/src/tray.rs:55-56]().

### Update Status
The `set_update_result` function in `main.rs` updates the `UPDATE_RESULT` global and emits an `update-status-changed` event [src-tauri/src/main.rs:84-87](). This logic ensures that if an update is found by the background loop, the tray menu is updated to notify the user.

**Sources:** [src-tauri/src/tray.rs:20-34](), [src-tauri/src/main.rs:84-87](), [src-tauri/src/config.rs:9-10, 91-93]()

---

## Interaction Handling

### Icon Click Behavior
The tray icon handles left clicks directly, separate from the right-click context menu.
- **Left Click**: Triggers `show_translator_window(false, false, true)` after calling `remember_active_window()` [src-tauri/src/tray.rs:119-126]().
- **Menu Suppression**: `tray.set_show_menu_on_left_click(false)` is called to prevent the menu from appearing on left click, allowing the window-show logic to take precedence [src-tauri/src/tray.rs:127]().

### Menu Event Routing
The `on_menu_event` handler routes item IDs to their respective logic:
- **`"check_for_updates"`**: Calls `show_updater_window()` [src-tauri/src/tray.rs:89-91]().
- **`"settings"`**: Calls `show_settings_window()` [src-tauri/src/tray.rs:92-94]().
- **`"ocr"`**: Calls `ocr()` [src-tauri/src/tray.rs:95-97]().
- **`"pin"`**: Calls `set_translator_window_always_on_top()` and emits `PinnedFromTrayEvent` [src-tauri/src/tray.rs:109-115]().

### Entity Interaction Map

```mermaid
graph LR
    subgraph "Tray Events (tray.rs)"
        OnMenu["on_menu_event"]
        OnIcon["on_tray_icon_event"]
    end

    subgraph "Commands & Logic (windows.rs / main.rs)"
        Remember["remember_active_window()"]
        ShowTrans["show_translator_window()"]
        SetTop["set_translator_window_always_on_top()"]
    end

    subgraph "Events (bindings.ts)"
        ConfigUpd["ConfigUpdatedEvent"]
        PinTray["PinnedFromTrayEvent"]
    end

    OnIcon -- "Left Click" --> Remember
    Remember --> ShowTrans
    OnMenu -- "pin ID" --> SetTop
    SetTop --> PinTray
    ConfigUpd -- "Trigger" --> Rebuild["create_tray()"]
```

**Sources:** [src-tauri/src/tray.rs:88-129](), [src-tauri/src/windows.rs:100-116](), [src-tauri/src/main.rs:22-23]()

---

## Configuration and Resources

The tray icon is statically defined in the Tauri configuration:
- **Path**: `icons/favicon.ico` [src-tauri/tauri.conf.json:87]().
- **macOS Template**: `iconAsTemplate: true` ensures the icon remains visible in both light and dark menu bar modes on macOS [src-tauri/tauri.conf.json:86]().

**Sources:** [src-tauri/tauri.conf.json:84-88]()

---

# Page: Clipboard and Input Simulation

# Clipboard and Input Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/resources/backspace.applescript](src-tauri/resources/backspace.applescript)
- [src-tauri/resources/copy.applescript](src-tauri/resources/copy.applescript)
- [src-tauri/resources/get-selected-text-by-ax.applescript](src-tauri/resources/get-selected-text-by-ax.applescript)
- [src-tauri/resources/left.applescript](src-tauri/resources/left.applescript)
- [src-tauri/resources/paste.applescript](src-tauri/resources/paste.applescript)
- [src-tauri/resources/select-all.applescript](src-tauri/resources/select-all.applescript)
- [src-tauri/src/utils.rs](src-tauri/src/utils.rs)
- [src-tauri/src/writing.rs](src-tauri/src/writing.rs)
- [src/tauri/App.tsx](src/tauri/App.tsx)
- [src/tauri/index.html](src/tauri/index.html)
- [src/tauri/utils.ts](src/tauri/utils.ts)

</details>



This page documents the cross-platform clipboard access and keyboard input simulation subsystem used by the desktop application. This system enables the translator to interact with other applications by reading selected text and inserting translated content.

For information about how these capabilities are used for cross-application text insertion, see the Writing Assistant page ([4.5]()). For OCR text extraction, see OCR System ([4.4]()).

---

## Purpose and Architecture

The clipboard and input simulation system provides low-level platform integration for:
1. Reading selected text from other applications via clipboard manipulation or Accessibility APIs.
2. Simulating keyboard input (typing, navigation, selection).
3. Managing clipboard state to preserve user data.
4. Platform-specific implementations (macOS AppleScript/AX, Windows/Linux enigo).

The system is implemented primarily in [src-tauri/src/utils.rs]() and uses the `enigo` crate for keyboard simulation and `arboard` for clipboard access. On macOS, many operations delegate to AppleScript or the Accessibility Framework for better compatibility and non-destructive reading.

**Sources:** [src-tauri/src/utils.rs:1-166](), [src-tauri/src/writing.rs:29-33]()

---

## Library Dependencies

The system relies on several Rust crates for cross-platform compatibility:

| Crate | Purpose | Platform |
|-------|---------|----------|
| `enigo` | Keyboard input simulation | All (with `xdo` feature on Linux) |
| `arboard` | Clipboard read/write with image support | All |
| `accessibility-sys-ng` | macOS Accessibility API bindings | macOS only |
| AppleScript | Native macOS automation via `.applescript` files | macOS only |

The AppleScript files are stored in `resources/` and invoked via `osascript`:
- `select-all.applescript` [src-tauri/resources/select-all.applescript:1-11]()
- `copy.applescript` [src-tauri/resources/copy.applescript:1-11]()
- `paste.applescript` [src-tauri/resources/paste.applescript:1-11]()
- `left.applescript` / `right.applescript` [src-tauri/resources/left.applescript:1-9]()
- `backspace.applescript` [src-tauri/resources/backspace.applescript:1-9]()

**Sources:** [src-tauri/src/utils.rs:2-5](), [src-tauri/src/utils.rs:40-52](), [src-tauri/src/utils.rs:70-84]()

---

## Architecture Diagram

```mermaid
graph TB
    subgraph "Frontend (TypeScript/React)"
        A["App.tsx Router"]
        B["WritingAssistant Flow"]
    end
    
    subgraph "Rust Backend (writing.rs / utils.rs)"
        C["writing_command()"]
        D["get_input_text()"]
        E["INPUT_LOCK Mutex"]
        F["Platform Abstraction"]
    end
    
    subgraph "Platform Implementation"
        G["enigo (Win/Linux)"]
        H["AppleScript (macOS)"]
        I["Accessibility AX (macOS)"]
    end
    
    subgraph "System APIs"
        J["OS Clipboard"]
        K["Keyboard Driver"]
        L["Accessibility Tree"]
    end
    
    A -->|"Route to"| B
    B -->|"Invoke"| C
    C -->|"Calls"| D
    D -->|"Acquires"| E
    D -->|"Delegates to"| F
    
    F -->|"Native Keys"| G
    F -->|"osascript"| H
    F -->|"AXSelectedText"| I
    
    G --> K
    H --> K
    I --> L
    J -.-> D
```

**Sources:** [src-tauri/src/writing.rs:98-180](), [src-tauri/src/utils.rs:18-55](), [src/tauri/App.tsx:14-30]()

---

## Synchronization and Thread Safety

All input operations are protected by mutexes to prevent race conditions during simulation:

```mermaid
graph LR
    A["SELECT_ALL: Mutex<()>"] -->|"Protects"| B["select_all()"]
    C["INPUT_LOCK: Mutex<()>"] -->|"Protects"| D["left_arrow_click()<br/>right_arrow_click()<br/>backspace_click()"]
    E["COPY_PASTE: Mutex<()>"] -->|"Protects"| F["copy()<br/>paste()"]
```

These mutexes ensure that concurrent operations (e.g., from hotkeys and background writing tasks) do not interleave keystrokes. Each operation acquires a lock guard before executing.

**Sources:** [src-tauri/src/utils.rs:18,55,166](), [src-tauri/src/writing.rs:59-69]()

---

## Text Extraction Pipeline

The system uses a tiered strategy to extract text from the focused application, prioritizing non-destructive methods.

### 1. macOS Accessibility (AX)
On macOS, the system first attempts to read directly from the Accessibility tree using `get_selected_text_via_ax()` and `get_focused_text_via_ax()`. This avoids hijacking the clipboard and prevents the "flicker" of a Select-All command.
- **Source:** [src-tauri/src/writing.rs:134-157]()
- **Resource:** [src-tauri/resources/get-selected-text-by-ax.applescript:1-55]()

### 2. Clipboard Fallback
If AX fails (e.g., in apps like Mail or custom Electron inputs), it falls back to `get_selected_text_by_clipboard()`.
1. Saves current clipboard content.
2. Simulates `copy()` (Cmd+C/Ctrl+C).
3. Reads the new content.
4. Restores original clipboard.

**Sources:** [src-tauri/src/writing.rs:159-180](), [src-tauri/src/utils.rs:238-305]()

---

## Keyboard Input Simulation

### Platform-Specific Implementations

| Operation | macOS (AppleScript) | Windows/Linux (Enigo) |
|-----------|---------------------|-----------------------|
| **Select All** | `select-all.applescript` [src-tauri/src/utils.rs:37-53]() | `Key::Control` + `Key::A` [src-tauri/src/utils.rs:22-33]() |
| **Copy** | `copy.applescript` [src-tauri/src/utils.rs:184-201]() | `Key::Control` + `Key::C` [src-tauri/src/utils.rs:170-181]() |
| **Paste** | `paste.applescript` [src-tauri/src/utils.rs:219-236]() | `Key::Control` + `Key::V` [src-tauri/src/utils.rs:205-216]() |
| **Navigation** | `left/right.applescript` [src-tauri/src/utils.rs:67-113]() | `Key::LeftArrow` / `Key::RightArrow` [src-tauri/src/utils.rs:57-93]() |

### Modifier Key Management
The `up_control_keys()` function is called before major simulations to ensure no modifier keys (Shift, Alt, Ctrl, Cmd) are stuck in a "Pressed" state, which would corrupt the simulated keystrokes.

**Sources:** [src-tauri/src/utils.rs:145-164]()

---

## Writing Assistant Integration

The Writing Assistant uses `INPUT_LOCK` to stream translated text into external applications.

```mermaid
sequenceDiagram
    participant W as writing_command()
    participant U as utils.rs
    participant E as Enigo/AppleScript
    
    W->>U: get_writing_anchor_rect()
    W->>U: select_all()
    U->>E: Simulate Cmd+A / Ctrl+A
    W->>U: get_selected_text_by_clipboard()
    Note over W: Start streaming translation...
    W->>E: enigo.text(chunk)
```

**Sources:** [src-tauri/src/writing.rs:108-143](), [src-tauri/src/writing.rs:182-200]()

### First Chunk Logic
To ensure clean replacement of text, the system tracks `IS_FIRST_CHUNK`. If the user had no selection, it issues a `select_all()` command immediately before the first chunk of translated text is typed, ensuring the original text is overwritten rather than appended to.

**Sources:** [src-tauri/src/writing.rs:42-56](), [src-tauri/src/writing.rs:182-210]()

---

## macOS Accessibility Frame Validation

On macOS, the system validates that the translation UI should appear by checking if the mouse is near the actual text selection bounds. This uses `kAXBoundsForRangeParameterizedAttribute` to get screen coordinates of the text.

**Sources:** [src-tauri/src/utils.rs:323-409]()

---

# Page: OCR System

# OCR System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/build.rs](src-tauri/build.rs)
- [src-tauri/resources/bin/ocr_apple](src-tauri/resources/bin/ocr_apple)
- [src-tauri/resources/bin/ocr_intel](src-tauri/resources/bin/ocr_intel)
- [src-tauri/src/insertion.rs](src-tauri/src/insertion.rs)
- [src-tauri/src/ocr.rs](src-tauri/src/ocr.rs)
- [src-tauri/tests/fixtures/ocr-fixture.png](src-tauri/tests/fixtures/ocr-fixture.png)
- [src/tauri/windows/ScreenshotWindow.tsx](src/tauri/windows/ScreenshotWindow.tsx)

</details>



## Purpose and Scope

This document describes the OCR (Optical Character Recognition) system in the desktop Tauri application. The OCR system enables users to capture screenshots and extract text from images, which can then be translated. This feature is primarily a desktop capability; for browser-based environments, the system utilizes a `tesseract.js` fallback (not covered in this desktop-focused section).

The OCR system leverages native platform APIs where possible: **Windows Media.Ocr** for Windows and the **macOS Vision framework** for macOS.

---

## System Overview

The OCR workflow varies by platform. On Windows, it involves a specialized `ScreenshotWindow` UI for region selection. On macOS, it executes pre-compiled native binaries that handle both capture and recognition.

**High-Level OCR Workflow**

```mermaid
sequenceDiagram
    participant User
    participant TrayMenu as "tray.rs"
    participant OCRModule as "ocr.rs"
    participant UI as "ScreenshotWindow.tsx"
    participant OCREngine as "Native OCR Engine"
    participant Utils as "utils.rs"
    participant Translator as "Translator Window"

    User->>TrayMenu: "Click OCR menu item"
    TrayMenu->>OCRModule: "ocr()"
    OCRModule->>OCRModule: "do_ocr()"
    
    alt target_os = "windows"
        OCRModule->>UI: "show_screenshot_window()"
        UI->>OCRModule: "screenshot(x, y)"
        OCRModule-->>UI: "fullscreen.png"
        User->>UI: "Drag to select region"
        UI->>OCRModule: "cut_image(l, t, w, h)"
        UI->>OCRModule: "finish_ocr()"
        OCRModule->>OCREngine: "Windows::Media::Ocr"
    else target_os = "macos"
        OCRModule->>OCREngine: "Execute ocr_intel/ocr_apple binary"
        Note over OCREngine: "Uses macOS Vision API"
    end
    
    OCREngine-->>OCRModule: "Recognized text string"
    OCRModule->>Utils: "send_text(content)"
    OCRModule->>OCRModule: "remember_active_window()"
    OCRModule->>Translator: "show_translator_window()"
    Translator-->>User: "Display with extracted text"
```

**Sources:**
- [src-tauri/src/ocr.rs:158-163]()
- [src-tauri/src/ocr.rs:133-156]()
- [src/tauri/windows/ScreenshotWindow.tsx:43-50]()
- [src/tauri/windows/ScreenshotWindow.tsx:138-140]()

---

## Core OCR Module Architecture

The OCR functionality is implemented in `src-tauri/src/ocr.rs` with platform-specific conditional compilation. It coordinates between screenshot capture, image manipulation, and native API calls.

### Association of System Components to Code Entities

```mermaid
graph TB
    subgraph "Frontend UI (React)"
        SW["ScreenshotWindow.tsx"]
        Hooks["useEffect / useState"]
    end
    
    subgraph "Tauri Commands (ocr.rs)"
        cmd_ss["screenshot()"]
        cmd_cut["cut_image()"]
        cmd_finish["finish_ocr()"]
    end
    
    subgraph "Image Handling"
        SS_Crate["screenshots crate"]
        Img_Crate["image crate"]
        Cache["AppCache/ocr_images/"]
    end

    subgraph "Native OCR Drivers"
        WinOCR["Windows::Media::Ocr"]
        MacOCR["Vision.framework (ocr_apple/ocr_intel)"]
    end

    SW -- "Invoke" --> cmd_ss
    SW -- "Invoke" --> cmd_cut
    SW -- "Invoke" --> cmd_finish
    
    cmd_ss -- "capture()" --> SS_Crate
    SS_Crate -- "save" --> Cache
    cmd_cut -- "sub_image()" --> Img_Crate
    Img_Crate -- "save cut.png" --> Cache
    
    cmd_finish -- "Read cut.png" --> WinOCR
    WinOCR -- "Recognized Text" --> Utils["utils::send_text()"]
```

**Sources:**
- [src-tauri/src/ocr.rs:11-69]()
- [src-tauri/src/ocr.rs:73-151]()
- [src/tauri/windows/ScreenshotWindow.tsx:138-140]()

---

## Screenshot and Image Processing

The application uses the `screenshots` crate to capture the display and the `image` crate for cropping the specific area selected by the user.

### Screenshot Capture
The `screenshot(x, y)` command identifies the correct monitor based on coordinates and saves a full-screen PNG to the application's cache directory.

```rust
// [src-tauri/src/ocr.rs:73-151]
pub fn screenshot(x: i32, y: i32) {
    let screens = Screen::all().unwrap();
    let screen = screens.iter().find(|s| s.display_info.x == x && s.display_info.y == y).unwrap();
    let image = screen.capture().unwrap();
    let buffer = image.to_png(Compression::Fast).unwrap();
    // Saves to {AppCache}/ocr_images/fullscreen.png
}
```

### Region Cropping
The `cut_image(left, top, width, height)` command opens the `fullscreen.png`, performs a sub-image crop, and saves it as `cut.png`.

```rust
// [src-tauri/src/ocr.rs:11-69]
pub fn cut_image(left: u32, top: u32, width: u32, height: u32) {
    let mut img = image::open(&image_file_path).unwrap();
    let (img_width, img_height) = img.dimensions();
    // Clamping logic to prevent sub_image panics
    let width = width.min(img_width - left);
    let height = height.min(img_height - top);
    let img2 = img.sub_image(left, top, width, height);
    img2.to_image().save(&new_image_file_path).unwrap();
}
```

**Sources:**
- [src-tauri/src/ocr.rs:46-68]()
- [src-tauri/src/ocr.rs:129-150]()

---

## ScreenshotWindow UI

The `ScreenshotWindow` component provides the interactive overlay for region selection.

1.  **Initialization**: Upon mount, it triggers the `screenshot` command for the current monitor [src/tauri/windows/ScreenshotWindow.tsx:35-51]().
2.  **Display**: It loads the captured `fullscreen.png` via `convertFileSrc` and displays it at 100% width/height [src/tauri/windows/ScreenshotWindow.tsx:55-76]().
3.  **Interaction**:
    *   `onMouseDown`: Sets the starting coordinates [src/tauri/windows/ScreenshotWindow.tsx:99-107]().
    *   `onMouseMove`: Updates the selection rectangle dimensions [src/tauri/windows/ScreenshotWindow.tsx:108-114]().
    *   `onMouseUp`: Calculates the DPI-scaled coordinates and invokes `cutImage` followed by `finishOcr` [src/tauri/windows/ScreenshotWindow.tsx:115-146]().

**Sources:**
- [src/tauri/windows/ScreenshotWindow.tsx:122-127]()
- [src/tauri/windows/ScreenshotWindow.tsx:138-139]()

---

## Platform-Specific Implementations

### Windows (Media.Ocr)
Windows integration uses the `windows` crate to access native WinRT APIs. It requires `SoftwareBitmap` objects decoded from the `cut.png` file.

```rust
// [src-tauri/src/ocr.rs:166-215]
fn recognize_cut_file(image_file_path: &Path) -> Result<String, String> {
    let file = StorageFile::GetFileFromPathAsync(&HSTRING::from(path))?.get()?;
    let stream = file.OpenAsync(FileAccessMode::Read)?.get()?;
    let decoder = BitmapDecoder::CreateWithIdAsync(BitmapDecoder::PngDecoderId()?, &stream)?.get()?;
    let bitmap = decoder.GetSoftwareBitmapAsync()?.get()?;
    
    let engine = OcrEngine::TryCreateFromUserProfileLanguages().map_err(|e| ...)?;
    let result = engine.RecognizeAsync(&bitmap)?.get()?;
    // Concatenate lines into final string
}
```

**Sources:**
- [src-tauri/src/ocr.rs:179-201]()
- [src-tauri/src/ocr.rs:210-214]()

### macOS (Vision Framework)
On macOS, the system executes one of two bundled binaries located in the resources directory: `ocr_intel` or `ocr_apple`. These binaries are linked against the `Vision` framework [src-tauri/build.rs:3]().

```rust
// [src-tauri/src/ocr.rs:133-156]
pub fn do_ocr() -> Result<(), Box<dyn std::error::Error>> {
    let mut rel_path = "resources/bin/ocr_intel".to_string();
    if *crate::CPU_VENDOR.lock() == "Apple" {
        rel_path = "resources/bin/ocr_apple".to_string();
    }
    // ... resolve path and execute Command ...
}
```

**Sources:**
- [src-tauri/src/ocr.rs:136-140]()
- [src-tauri/build.rs:2-3]()

---

## State Management and Focus

A critical step in the OCR flow is `remember_active_window()`. Because the OCR process involves creating a new window (Windows) or executing a shell command, the application must track which window was active *before* the OCR started to allow for later text insertion.

```rust
// [src-tauri/src/insertion.rs:17-31]
pub fn remember_active_window() {
    if let Ok(window) = get_active_window() {
        if !is_translator_process(&window) {
            *PREVIOUS_ACTIVE_WINDOW.lock() = Some(window);
        }
    }
}
```

This is called immediately after successful text recognition in `ocr.rs` [src-tauri/src/ocr.rs:118-120](), [src-tauri/src/ocr.rs:158-160]().

**Sources:**
- [src-tauri/src/insertion.rs:11]()
- [src-tauri/src/insertion.rs:18-24]()
- [src-tauri/src/ocr.rs:118-120]()

---

# Page: Writing Assistant

# Writing Assistant

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/ax_context.rs](src-tauri/src/ax_context.rs)
- [src-tauri/src/utils.rs](src-tauri/src/utils.rs)
- [src-tauri/src/writing.rs](src-tauri/src/writing.rs)
- [src/common/components/QuickTranslator.tsx](src/common/components/QuickTranslator.tsx)
- [src/tauri/App.tsx](src/tauri/App.tsx)
- [src/tauri/index.html](src/tauri/index.html)
- [src/tauri/utils.ts](src/tauri/utils.ts)
- [src/tauri/windows/QuickTranslatorWindow.tsx](src/tauri/windows/QuickTranslatorWindow.tsx)
- [src/tauri/windows/WritingIndicatorWindow.tsx](src/tauri/windows/WritingIndicatorWindow.tsx)

</details>



## Purpose and Scope

The Writing Assistant is a desktop-only feature that enables cross-application text translation and insertion. It allows users to translate or polish text directly within any text input field across the operating system without switching windows. The system captures context from the active application, performs translations via AI providers, and streams the translated content back into the target input using keyboard simulation.

This document covers the `writing_command` flow, incremental streaming, the Writing Indicator HUD, and the use of Accessibility (AX) APIs for robust text retrieval.

---

## System Overview

The Writing Assistant has transitioned from a decorative in-place status indicator to a non-destructive floating HUD. This change prevents "character eating" bugs caused by simulated backspaces on complex graphemes (like emojis) [src-tauri/src/writing.rs:4-21]().

### Data Flow: From Trigger to Insertion

```mermaid
graph TB
    subgraph "Natural Language Space"
        User["User triggers<br/>writingHotkey"]
        Input["Text in external App<br/>(e.g., Slack, Browser)"]
    end

    subgraph "Code Entity Space"
        Command["writing_command()<br/>src-tauri/src/writing.rs"]
        AX["Accessibility APIs<br/>src-tauri/src/utils.rs"]
        Engine["Translation Engine<br/>src/common/translate.ts"]
        Indicator["WritingIndicatorWindow<br/>src/tauri/windows/WritingIndicatorWindow.tsx"]
        Enigo["Enigo / AppleScript<br/>src-tauri/src/utils.rs"]
    end

    User -->|Hotkey| Command
    Command -->|AX Read| AX
    AX -->|Source Text| Command
    Command -->|Event: writing-text| Engine
    Engine -->|Chunk Stream| Command
    Command -->|Show HUD| Indicator
    Command -->|Simulate Keys| Enigo
    Enigo -->|Final Text| Input
```

**Sources:** [src-tauri/src/writing.rs:1-28](), [src-tauri/src/writing.rs:108-180]()

---

## Text Retrieval and Anchor Detection

The Writing Assistant uses a tiered strategy to retrieve text and detect the visual position (anchor) of the input field.

### Accessibility (AX) Integration
On macOS, the system prefers reading directly from the Accessibility tree. This avoids clipboard hijacking and "select-all" flashes [src-tauri/src/writing.rs:127-133]().

1.  **Selection Read:** `get_selected_text_via_ax()` attempts to read `kAXSelectedTextAttribute` [src-tauri/src/ax_context.rs:197-203]().
2.  **Full Value Read:** `get_focused_text_via_ax()` reads `kAXValueAttribute` if no selection exists [src-tauri/src/ax_context.rs:215-220]().
3.  **Fallback:** If AX fails, it falls back to `get_selected_text_by_clipboard` which simulates ⌘C [src-tauri/src/writing.rs:159-160]().

### Anchor Rect Detection
To place the Writing Indicator HUD correctly, the system snapshots the "anchor rect" (the bounding box of the selection or focused element) using `get_writing_anchor_rect()` [src-tauri/src/writing.rs:123](). This is cached in `CACHED_ANCHOR` and later used by the frontend to position the window [src-tauri/src/writing.rs:62-69]().

**Sources:** [src-tauri/src/writing.rs:127-179](), [src-tauri/src/ax_context.rs:187-230]()

---

## Incremental Writing and State Machine

The assistant uses a state machine to handle the transition from the existing text to the new AI-generated text.

### First Chunk State Machine
The `IS_FIRST_CHUNK` flag and `FirstChunkMode` enum determine how the system clears the existing text before typing the new content [src-tauri/src/writing.rs:42-56]().

| Mode | Trigger | Action |
| :--- | :--- | :--- |
| `ReplaceSelection` | User had text selected | Simply start typing; selection is overwritten [src-tauri/src/writing.rs:50](). |
| `SelectAllThenType` | No selection; rewriting field | Issue ⌘A (select-all) immediately before the first chunk [src-tauri/src/writing.rs:53](). |

### The Writing Guard
To prevent race conditions where multiple hotkey presses trigger overlapping typing, the `WritingGuard` struct manages the `IS_WRITING` mutex [src-tauri/src/writing.rs:71-96]().

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Writing: writing_command()
    Writing --> FirstChunk: write_to_input(chunk 1)
    FirstChunk --> SelectAll: if SelectAllThenType
    FirstChunk --> Typing: if ReplaceSelection
    SelectAll --> Typing
    Typing --> Typing: Subsequent chunks
    Typing --> Idle: finish_writing()
```

**Sources:** [src-tauri/src/writing.rs:41-56](), [src-tauri/src/writing.rs:182-225]()

---

## Writing Indicator HUD

The `WritingIndicatorWindow` is a specialized HUD (Heads-Up Display) that provides visual feedback during the streaming process.

### Architecture
- **Rust Side:** Creates a `HudWindow` with macOS vibrancy/frosted glass effect [src-tauri/src/writing.rs:17]().
- **React Side:** Renders minimal foreground content (Pen icon, "Translating..." label, pulsing dots) [src/tauri/windows/WritingIndicatorWindow.tsx:5-29]().
- **Performance:** Animations (CSS keyframes) are only enabled when the window is visible to save CPU, particularly on Windows WebView2 [src/tauri/windows/WritingIndicatorWindow.tsx:165-171]().

### Lifecycle Events
1.  `writing-indicator-start`: Triggered by `writing_command` in Rust. Sets the target language label [src/tauri/windows/WritingIndicatorWindow.tsx:197-201]().
2.  `writing-indicator-finish`: Triggered when the AI stream ends. Morphs the pen icon into a green checkmark [src/tauri/windows/WritingIndicatorWindow.tsx:123-142](), [src/tauri/windows/WritingIndicatorWindow.tsx:202-210]().

**Sources:** [src/tauri/windows/WritingIndicatorWindow.tsx:162-220](), [src/tauri/App.tsx:24]()

---

## Platform-Specific Implementation

### Keyboard Simulation
The system uses the `enigo` crate for cross-platform input, but wraps it in platform-specific logic in `utils.rs`.

| Operation | macOS Implementation | Windows/Linux Implementation |
| :--- | :--- | :--- |
| **Select All** | `osascript` + `select-all.applescript` [src-tauri/src/utils.rs:37-53]() | `enigo.key(Key::Control, ...)` [src-tauri/src/utils.rs:22-33]() |
| **Navigation** | `osascript` + `left/right.applescript` [src-tauri/src/utils.rs:67-113]() | `enigo.key(Key::LeftArrow, ...)` [src-tauri/src/utils.rs:58-93]() |
| **Typing** | `enigo.key(Key::Unicode(c), ...)` [src-tauri/src/writing.rs:215]() | `enigo.key(Key::Unicode(c), ...)` [src-tauri/src/writing.rs:215]() |

### Input Lock
All input simulation is protected by a static `INPUT_LOCK` Mutex to ensure that keystrokes from different threads (or rapid user triggers) do not interleave [src-tauri/src/utils.rs:55]().

**Sources:** [src-tauri/src/utils.rs:18-166](), [src-tauri/src/writing.rs:182-236]()

---

## Configuration and Hotkeys

Writing Assistant hotkeys are managed in the frontend and registered via the `tauri-plugin-global-shortcut`.

- **Binding:** `bindWritingHotkey` reads the user's configuration and maps the shortcut to `commands.writingCommand()` [src/tauri/utils.ts:123-144]().
- **Settings Update:** When settings are saved, `onSettingsSave` re-binds the hotkey to ensure changes take effect immediately [src/tauri/utils.ts:146-153]().

**Sources:** [src/tauri/utils.ts:123-153](), [src-tauri/src/writing.rs:108-115]()

---

# Page: Global Hotkeys

# Global Hotkeys

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/utils.rs](src-tauri/src/utils.rs)
- [src-tauri/src/writing.rs](src-tauri/src/writing.rs)
- [src/common/components/Settings.tsx](src/common/components/Settings.tsx)
- [src/common/types.ts](src/common/types.ts)
- [src/common/utils.ts](src/common/utils.ts)
- [src/tauri/App.tsx](src/tauri/App.tsx)
- [src/tauri/index.html](src/tauri/index.html)
- [src/tauri/utils.ts](src/tauri/utils.ts)

</details>



This document describes the global hotkey system for the desktop application, which enables system-wide keyboard shortcuts to trigger translator features even when the application is not focused.

## Purpose and Scope

The global hotkey system allows users to define keyboard shortcuts that work system-wide across all applications. These shortcuts trigger various translation features including text selection translation, window display, OCR translation, and writing assistance. The system handles hotkey registration, validation, conflict detection, and rebinding when configuration changes.

**Sources**: [src/tauri/utils.ts:31-153](), [src/common/types.ts:81-87]()

## System Architecture

The global hotkey system consists of three main layers: a frontend registration layer using Tauri's global shortcut plugin, a configuration layer persisting hotkey definitions, and a command execution layer that performs the actual functionality.

### Hotkey Data Flow

The following diagram maps the relationship between the configuration settings, the binding logic, and the native commands they trigger.

```mermaid
graph TB
    subgraph "Frontend Layer - TypeScript [src/tauri/utils.ts]"
        Settings["ISettings Object<br/>(hotkey, ocrHotkey, etc.)"]
        BindingFunctions["Binding Logic<br/>bindHotkey()<br/>bindWritingHotkey()<br/>bindOCRHotkey()"]
        Validator["isMissingNormalKey()"]
        GlobalShortcut["@tauri-apps/plugin-global-shortcut<br/>register()<br/>unregister()"]
    end
    
    subgraph "Command Execution - Rust [src-tauri/src/]"
        ShowTranslatorCmd["show_translator_window_with_selected_text_command()"]
        OCRCmd["start_ocr()"]
        WritingCmd["writing_command()"]
    end
    
    Settings --> BindingFunctions
    BindingFunctions --> Validator
    Validator --> GlobalShortcut
    
    GlobalShortcut -- "Trigger" --> ShowTranslatorCmd
    GlobalShortcut -- "Trigger" --> OCRCmd
    GlobalShortcut -- "Trigger" --> WritingCmd
    
    ShowTranslatorCmd --> ClipboardUtils["utils.rs<br/>get_selected_text_by_clipboard()"]
    WritingCmd --> WritingLogic["writing.rs<br/>do_write_to_input()"]
```

**Sources**: [src/tauri/utils.ts:31-153](), [src/common/types.ts:81-87](), [src-tauri/src/writing.rs:106-180](), [src-tauri/src/utils.rs:238-250]()

## Hotkey Types

The system supports several distinct hotkey types defined in the `ISettings` interface, each triggering different application functionality:

| Hotkey Type | `ISettings` Field | Binding Function | Triggered Command | Purpose |
|-------------|-------------------|------------------|-------------------|---------|
| **Main Translator** | `hotkey` | `bindHotkey()` | `showTranslatorWindowWithSelectedTextCommand()` | Captures selected text and opens translator window |
| **Display Window** | `displayWindowHotkey` | `bindDisplayWindowHotkey()` | `showTranslatorWindowCommand()` | Shows/focuses translator window without text capture |
| **OCR** | `ocrHotkey` | `bindOCRHotkey()` | `startOcr()` | Initiates screenshot-based OCR translation |
| **Quick Translator** | `quickTranslatorHotkey` | `bindQuickTranslatorHotkey()` | `showQuickTranslatorWindowCommand()` | Opens the lightweight Quick Translator HUD |
| **Writing Assistant** | `writingHotkey` | `bindWritingHotkey()` | `writingCommand()` | Activates writing assistant mode for the active input |

**Sources**: [src/common/types.ts:81-87](), [src/tauri/utils.ts:31-144]()

## Hotkey Registration Lifecycle

Hotkeys are managed through a reactive lifecycle that ensures shortcuts are always in sync with user settings.

```mermaid
sequenceDiagram
    participant UI as Settings UI
    participant Utils as tauri/utils.ts
    participant Plugin as tauri-plugin-global-shortcut
    participant Command as Rust Backend

    UI->>Utils: onSettingsSave(oldSettings)
    Note over Utils: Emits configUpdatedEvent
    Utils->>Plugin: unregister(oldHotkey)
    Utils->>Utils: isMissingNormalKey(newHotkey)
    
    alt Valid Key Combo
        Utils->>Plugin: register(newHotkey, callback)
        Note right of Plugin: System-wide listener active
    else Invalid (Modifiers Only)
        Utils->>UI: sendNotification("Cannot bind hotkey")
    end

    Note over Plugin: User presses Hotkey
    Plugin->>Command: commands.writingCommand() / startOcr()
```

**Sources**: [src/tauri/utils.ts:146-153](), [src/tauri/utils.ts:31-52]()

## Validation and Error Handling

### Modifier Key Detection
The validation system ensures hotkeys contain at least one non-modifier key to prevent invalid configurations that could lock up the system keyboard. The list of modifier keys includes `OPTION`, `ALT`, `CONTROL`, `COMMAND`, `SUPER`, `SHIFT`, and their platform-agnostic aliases like `CMDORCTRL` [src/tauri/utils.ts:7-20]().

The `isMissingNormalKey` function tokenizes the hotkey string by `+` and verifies that at least one token is a standard key [src/tauri/utils.ts:26-29]().

### Registration Conflict Handling
Before registering a new hotkey, the system checks if it is already registered using `isRegistered()` [src/tauri/utils.ts:44](). If a conflict exists or an old key is being replaced, `unregister()` is called first to ensure a clean state [src/tauri/utils.ts:33]().

**Sources**: [src/tauri/utils.ts:7-52]()

## Initialization and Updates

### Application Startup
Hotkeys are initialized when the application starts. The main window components trigger the initial binding to ensure global shortcuts are active immediately upon launch.

### Settings Update Flow
When a user saves new settings in `src/common/components/Settings.tsx`, the `onSettingsSave` hook is triggered [src/tauri/utils.ts:146-153](). This function:
1. Emits a `configUpdatedEvent` via the Tauri bridge [src/tauri/utils.ts:147]().
2. Sequentially calls binding functions for all hotkey types, passing the `oldSettings` to allow for proper unregistration of previous shortcuts [src/tauri/utils.ts:148-152]().

**Sources**: [src/tauri/utils.ts:146-153](), [src/common/components/Settings.tsx:1-200]()

## Implementation Details

### Command Execution
When a hotkey is triggered, the TypeScript callback invokes a Rust command through the `commands` bridge:
- **Writing**: `commands.writingCommand()` snapshot's the current focused element's position (anchor rect) before triggering the translation flow [src-tauri/src/writing.rs:108-123]().
- **OCR**: `commands.startOcr()` triggers the native screenshot utility [src/tauri/utils.ts:94]().
- **Selection**: `commands.showTranslatorWindowWithSelectedTextCommand()` uses simulated keystrokes (via `enigo` or AppleScript) to copy text to the clipboard for processing [src-tauri/src/utils.rs:238-250]().

### Platform Agnosticism
The system uses aliases like `COMMANDORCONTROL` [src/tauri/utils.ts:16]() to allow the same configuration string to work across macOS (Command) and Windows/Linux (Control).

**Sources**: [src/tauri/utils.ts:7-20](), [src-tauri/src/writing.rs:108-123](), [src-tauri/src/utils.rs:238-250]()

---

# Page: Update System

# Update System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/winget.yml](.github/workflows/winget.yml)
- [src-tauri/src/main.rs](src-tauri/src/main.rs)
- [src-tauri/src/windows.rs](src-tauri/src/windows.rs)
- [src/common/components/SpeakerIcon.tsx](src/common/components/SpeakerIcon.tsx)
- [src/common/highlight-in-textarea/index.ts](src/common/highlight-in-textarea/index.ts)
- [src/common/tts/edge-tts.ts](src/common/tts/edge-tts.ts)
- [src/common/tts/index.ts](src/common/tts/index.ts)
- [src/common/tts/types.ts](src/common/tts/types.ts)
- [src/tauri/bindings.ts](src/tauri/bindings.ts)
- [src/tauri/windows/UpdaterWindow.tsx](src/tauri/windows/UpdaterWindow.tsx)

</details>



## Purpose and Scope

This document describes the automatic update system for the desktop Tauri application, including update checking, signature verification, and installation. The update system periodically checks GitHub Releases for new versions and provides users with notifications and installation options through the UI.

For general desktop application architecture, see [Desktop Architecture](2.3). For window management details, see [Window Management](4.1). For system tray integration, see [System Tray Integration](4.2).

---

## Architecture Overview

The update system is built on the `tauri-plugin-updater` plugin and integrates with GitHub Releases. It consists of periodic background checks, cryptographic signature verification, and platform-specific installation mechanisms.

### Update System Entity Map

The following diagram bridges natural language concepts to specific code entities within the update subsystem.

```mermaid
graph TB
    subgraph "Natural Language Space"
        Check["'Check for Updates'"]
        Result["Update Metadata"]
        Notifier["Update Notification"]
        WinGet["WinGet Distribution"]
    end

    subgraph "Code Entity Space (Rust/TS)"
        Check --> get_update_result["get_update_result() [main.rs]"]
        Check --> show_updater_window["show_updater_window() [windows.rs]"]
        Result --> UpdateResult["UpdateResult struct [main.rs]"]
        Result --> UPDATE_RESULT["UPDATE_RESULT Mutex [main.rs]"]
        Notifier --> set_update_result["set_update_result() [main.rs]"]
        Notifier --> UpdateStatusEvent["'update-status-changed' event [main.rs]"]
        WinGet --> winget_yml["winget.yml [GitHub Actions]"]
    end
```

**Sources:** [src-tauri/src/main.rs:74-87](), [src-tauri/src/main.rs:114-121](), [src-tauri/src/windows.rs:577-643](), [.github/workflows/winget.yml:1-15]()

---

## Update Result Storage

The update system uses a global `UPDATE_RESULT` mutex to store the latest update check result, which is accessed by multiple parts of the application.

### UpdateResult Structure

The `UpdateResult` struct contains information about available updates:

| Field | Type | Description |
|-------|------|-------------|
| `version` | `String` | New version number available |
| `current_version` | `String` | Currently installed version |
| `body` | `Option<String>` | Release notes/changelog |

The global state uses a triple-option pattern: `Mutex<Option<Option<UpdateResult>>>` [src-tauri/src/main.rs:82]():
- Outer `Option`: `None` = not yet checked, `Some` = check completed.
- Inner `Option`: `None` = no update available, `Some(UpdateResult)` = update available.

**Sources:** [src-tauri/src/main.rs:74-82]()

### State Management and Events

When an update status changes, the application uses `set_update_result` to update the global mutex and notify the frontend via the `update-status-changed` event [src-tauri/src/main.rs:84-87]().

Frontend code retrieves the update result via the `get_update_result` command:

```rust
#[tauri::command]
#[specta::specta]
fn get_update_result() -> (bool, Option<UpdateResult>) {
    if UPDATE_RESULT.lock().is_none() {
        return (false, None);
    }
    return (true, UPDATE_RESULT.lock().clone().unwrap());
}
```

**Sources:** [src-tauri/src/main.rs:114-121](), [src/tauri/bindings.ts:9-11]()

---

## Update Checking Flow

The system performs update checks at two points in the application lifecycle: on startup and periodically in the background.

```mermaid
sequenceDiagram
    participant App as "Tauri App"
    participant Checker as "Update Checker"
    participant GitHub as "GitHub Releases API"
    participant State as "UPDATE_RESULT (Rust)"
    participant Tray as "System Tray (Rust)"
    participant UI as "UpdaterWindow (React)"
    
    Note over App,UI: Background Loop (Every 10 Minutes)
    loop Every 600 seconds
        App->>Checker: updater.check()
        Checker->>GitHub: GET latest.json
        GitHub-->>Checker: Update manifest
        
        alt Update Found
            Checker->>State: set_update_result(Some(UpdateResult))
            State->>Tray: Recreate tray with 💡 indicator
        else No Update
            Checker->>State: set_update_result(None)
            State->>Tray: Recreate tray (Standard)
        end
    end
```

**Sources:** [src-tauri/src/main.rs:456-485](), [src-tauri/src/tray.rs:40-51]()

### Startup Check Implementation

The startup check runs when the application receives `RunEvent::Ready` [src-tauri/src/main.rs:519](). It runs asynchronously to avoid blocking the main thread. If an update is found and `automatic_check_for_updates` is enabled in the user's config, the `show_updater_window()` function is called after a 3-second delay [src-tauri/src/main.rs:536-543]().

### Background Check Loop

The background loop spawns during application setup and checks every 10 minutes (600 seconds) [src-tauri/src/main.rs:456-485](). If an update is detected or cleared, `tray::create_tray` is called to refresh the UI status in the system menu [src-tauri/src/main.rs:470]().

---

## Updater UI (UpdaterWindow)

The `UpdaterWindow` component [src/tauri/windows/UpdaterWindow.tsx:51]() provides the visual interface for the update process.

### UI Features
- **Release Note Parsing:** The `parseUpdateItems` function [src/tauri/windows/UpdaterWindow.tsx:23-37]() handles hard-wrapped release notes from GitHub, identifying bullet points and merging continuation lines.
- **State Synchronization:** On mount, it calls `commands.getUpdateResult()` to check existing state [src/tauri/windows/UpdaterWindow.tsx:66]().
- **Manual Trigger:** It listens for `events.checkUpdateResultEvent` and emits `events.checkUpdateEvent` to force a check [src/tauri/windows/UpdaterWindow.tsx:76-85]().
- **Progress Tracking:** During download, it uses `ProgressBarRounded` to show installation progress [src/tauri/windows/UpdaterWindow.tsx:10]().

### Data Flow for UI Updates

```mermaid
graph LR
    subgraph "Backend (Rust)"
        CheckEvent["check-update-event"]
        CheckCmd["get_update_result"]
    end
    
    subgraph "Frontend (React)"
        UW["UpdaterWindow.tsx"]
        Hooks["useEffect / useState"]
    end
    
    UW -- "Invoke" --> CheckCmd
    UW -- "Emit" --> CheckEvent
    CheckCmd -- "Return [exists, result]" --> UW
    CheckEvent -- "Triggers check" --> BackendLogic["Updater Logic"]
    BackendLogic -- "Emit check-update-result-event" --> UW
```

**Sources:** [src/tauri/windows/UpdaterWindow.tsx:64-90](), [src/tauri/bindings.ts:9-11]()

---

## WinGet Distribution

In addition to the built-in Tauri updater, the application is distributed via **WinGet** for Windows users.

The release process is automated via a GitHub Action (`winget.yml`) that triggers whenever a new release is published [.github/workflows/winget.yml:2-4]().

- **Identifier:** `yetone.OpenAITranslator` [.github/workflows/winget.yml:12]()
- **Installer Type:** Restricted to `.msi` files [.github/workflows/winget.yml:14]()
- **Automation:** Uses `winget-releaser` to submit manifests to the official WinGet repository [.github/workflows/winget.yml:10]().

**Sources:** [.github/workflows/winget.yml:1-15]()

---

## System Tray Integration

The system tray provides a visual indicator for updates. The "Check for Updates..." menu item text is dynamically modified in `src-tauri/src/tray.rs`.

```rust
let check_for_updates_i = MenuItem::with_id(
    app,
    "check_for_updates",
    "Check for Updates...",
    true,
    None::<String>,
)?;
if let Some(Some(_)) = *UPDATE_RESULT.lock() {
    check_for_updates_i
        .set_text("💡 New version available!")
        .unwrap();
}
```

When clicked, the tray event handler invokes `show_updater_window()` [src-tauri/src/tray.rs:84]().

**Sources:** [src-tauri/src/tray.rs:40-51](), [src-tauri/src/tray.rs:82-85]()

---

# Page: Browser Extension

# Browser Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e/common.ts](e2e/common.ts)
- [e2e/fixtures.ts](e2e/fixtures.ts)
- [e2e/hotkey.spec.ts](e2e/hotkey.spec.ts)
- [e2e/index.spec.ts](e2e/index.spec.ts)
- [e2e/test.html](e2e/test.html)
- [playwright.config.ts](playwright.config.ts)
- [src/browser-extension/background/index.ts](src/browser-extension/background/index.ts)
- [src/browser-extension/common.ts](src/browser-extension/common.ts)
- [src/browser-extension/content_script/InnerContainer.tsx](src/browser-extension/content_script/InnerContainer.tsx)
- [src/browser-extension/content_script/TitleBar.tsx](src/browser-extension/content_script/TitleBar.tsx)
- [src/browser-extension/content_script/consts.ts](src/browser-extension/content_script/consts.ts)
- [src/browser-extension/content_script/index.tsx](src/browser-extension/content_script/index.tsx)
- [src/browser-extension/manifest.ts](src/browser-extension/manifest.ts)
- [src/browser-extension/options/index.css](src/browser-extension/options/index.css)
- [src/browser-extension/options/index.html](src/browser-extension/options/index.html)
- [src/browser-extension/options/index.tsx](src/browser-extension/options/index.tsx)
- [src/browser-extension/popup/index.html](src/browser-extension/popup/index.html)
- [src/browser-extension/popup/index.tsx](src/browser-extension/popup/index.tsx)
- [src/common/background/eventnames.ts](src/common/background/eventnames.ts)
- [src/common/background/fetch.spec.ts](src/common/background/fetch.spec.ts)
- [src/common/background/fetch.ts](src/common/background/fetch.ts)
- [src/common/background/services/history.ts](src/common/background/services/history.ts)
- [src/common/components/ErrorFallback.tsx](src/common/components/ErrorFallback.tsx)
- [src/common/components/LogoWithText.tsx](src/common/components/LogoWithText.tsx)
- [src/common/components/icons/LiteLLMIcon.tsx](src/common/components/icons/LiteLLMIcon.tsx)
- [src/common/engines/index.ts](src/common/engines/index.ts)
- [src/common/engines/litellm.spec.ts](src/common/engines/litellm.spec.ts)
- [src/common/engines/litellm.ts](src/common/engines/litellm.ts)
- [src/common/hooks/global.ts](src/common/hooks/global.ts)
- [src/common/hooks/usePromotionNeverDisplay.ts](src/common/hooks/usePromotionNeverDisplay.ts)
- [src/common/hooks/usePromotionShowed.ts](src/common/hooks/usePromotionShowed.ts)
- [src/common/internal-services/db.ts](src/common/internal-services/db.ts)
- [src/common/services/promotion.ts](src/common/services/promotion.ts)
- [src/common/user-event.ts](src/common/user-event.ts)

</details>



## Purpose and Scope

This document describes the browser extension architecture for nextai-translator, supporting Chrome, Firefox, and Safari. It covers the manifest configuration, the service worker background process, content script injection for in-page translation, and E2E testing.

For platform-specific details, see the following child pages:
- [Chrome and Firefox Extensions](#5.1) — Details on the `webextension-polyfill` abstraction, manifest V3 configuration, and the fetch proxy.
- [Safari Extension](#5.2) — Details on the Swift/WKWebView bridge for macOS and iOS.
- [Clip Extensions (PopClip and SnipDo)](#5.3) — Integrations for desktop clipboard managers.

---

## Architecture Overview

The extension utilizes a shared React/TypeScript frontend that is bundled into different targets. The core logic is split between a **Background Service Worker** (handling network requests and storage) and **Content Scripts** (handling UI injection and DOM interactions).

### Component Interaction

```mermaid
graph TD
    subgraph "Browser Extension Components"
        ContentScript["Content Script<br/>(index.tsx)"]
        Background["Background Service Worker<br/>(background/index.ts)"]
        Popup["Popup UI<br/>(popup/index.tsx)"]
        Options["Options Page<br/>(options/index.tsx)"]
    end

    subgraph "Core Logic"
        Translator["Translator Component"]
        Settings["Settings System"]
        FetchProxy["backgroundFetch Proxy"]
    end

    ContentScript -->|"Message Passing"| Background
    Popup -->|"Message Passing"| Background
    Options -->|"Storage API"| Background
    
    ContentScript --> Translator
    Popup --> Translator
    Options --> Settings
    
    Translator --> FetchProxy
    FetchProxy -->|"Runtime.connect"| Background
```

**Sources:** [src/browser-extension/manifest.ts:29-40](), [src/browser-extension/background/index.ts:104-122](), [src/common/background/fetch.ts:49-54]()

---

## Background Service Worker

The background script acts as a central hub for the extension. It manages context menus, listens for global commands (hotkeys), and provides a proxy for streaming network requests to bypass CORS limitations in content scripts.

### Fetch Proxy System

Because content scripts are restricted by the Same-Origin Policy, the extension uses a `backgroundFetch` utility [src/common/background/fetch.ts:32-119]() that communicates with the service worker via `browser.runtime.connect` [src/browser-extension/background/index.ts:104-122](). This allows streaming responses from AI providers to be piped back to the UI.

### Event Handling

The service worker listens for specific `BackgroundEventNames` [src/common/background/eventnames.ts:1-10]() to perform internal service calls:
- **Vocabulary/History**: Calls `vocabularyInternalService` or `historyInternalService` [src/browser-extension/background/index.ts:139-144]().
- **Storage**: Proxies `getItem` and `setItem` calls to `browser.storage.local` [src/browser-extension/background/index.ts:145-155]().
- **Commands**: Handles the `open-popup` command to create a new extension window [src/browser-extension/background/index.ts:166-175]().

**Sources:** [src/browser-extension/background/index.ts:35-102](), [src/common/background/fetch.ts:32-119](), [src/browser-extension/background/index.ts:137-164]()

---

## Content Script Injection

The content script is injected into every page [src/browser-extension/manifest.ts:29-36](). It is responsible for detecting text selection and rendering the translation interface within a Shadow DOM to prevent style leakage from the host website.

### UI Components

- **Popup Thumb**: A small icon that appears near the text selection [src/browser-extension/content_script/index.tsx:145-186]().
- **Popup Card**: The main translation interface, wrapped in an `InnerContainer` [src/browser-extension/content_script/InnerContainer.tsx:41-124]() which handles positioning and draggability using `@floating-ui/dom`.
- **TitleBar**: Provides controls for pinning the window and closing it [src/browser-extension/content_script/TitleBar.tsx:1-50]().

### DOM Isolation

The script uses `getContainer()` to create a host element and attaches a `shadowRoot` [src/browser-extension/content_script/index.tsx:69-83](). Styles are injected via `Styletron` and `JssProvider` to ensure the UI remains consistent regardless of the parent page's CSS [src/browser-extension/content_script/index.tsx:102-120]().

**Sources:** [src/browser-extension/content_script/index.tsx:64-85](), [src/browser-extension/content_script/InnerContainer.tsx:52-73](), [src/browser-extension/content_script/index.tsx:114-139]()

---

## Manifest Configuration

The extension manifest defines the permissions and entry points for the browser.

| Field | Purpose |
|-------|---------|
| `manifest_version` | Set to `3` for modern browser standards [src/browser-extension/manifest.ts:6](). |
| `permissions` | Includes `storage`, `contextMenus`, and `webRequest` [src/browser-extension/manifest.ts:42](). |
| `host_permissions` | Grants access to AI provider domains (e.g., `openai.com`, `deepseek.com`) and analytics [src/browser-extension/manifest.ts:54-74](). |
| `commands` | Defines the `open-popup` shortcut (default: `Ctrl+Shift+Y`) [src/browser-extension/manifest.ts:44-52](). |

**Sources:** [src/browser-extension/manifest.ts:1-90]()

---

## E2E Testing with Playwright

The extension is tested using Playwright to ensure hotkeys and UI components function correctly across different web environments.

- **Hotkey Testing**: `e2e/hotkey.spec.ts` verifies that recording a shortcut in the options page [e2e/hotkey.spec.ts:7-18]() correctly triggers the popup card on a test page [e2e/hotkey.spec.ts:20-35]().
- **Fixtures**: Custom fixtures handle the loading of the extension into the browser instance for automated testing [e2e/fixtures.ts:1-32]().

**Sources:** [e2e/hotkey.spec.ts:1-35](), [playwright.config.ts:1-9]()

---

# Page: Chrome and Firefox Extensions

# Chrome and Firefox Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e/common.ts](e2e/common.ts)
- [e2e/hotkey.spec.ts](e2e/hotkey.spec.ts)
- [e2e/index.spec.ts](e2e/index.spec.ts)
- [src/browser-extension/background/index.ts](src/browser-extension/background/index.ts)
- [src/browser-extension/common.ts](src/browser-extension/common.ts)
- [src/browser-extension/content_script/InnerContainer.tsx](src/browser-extension/content_script/InnerContainer.tsx)
- [src/browser-extension/content_script/TitleBar.tsx](src/browser-extension/content_script/TitleBar.tsx)
- [src/browser-extension/content_script/consts.ts](src/browser-extension/content_script/consts.ts)
- [src/browser-extension/content_script/index.tsx](src/browser-extension/content_script/index.tsx)
- [src/browser-extension/content_script/utils.ts](src/browser-extension/content_script/utils.ts)
- [src/browser-extension/manifest.ts](src/browser-extension/manifest.ts)
- [src/browser-extension/options/index.css](src/browser-extension/options/index.css)
- [src/browser-extension/options/index.html](src/browser-extension/options/index.html)
- [src/browser-extension/options/index.tsx](src/browser-extension/options/index.tsx)
- [src/browser-extension/popup/index.html](src/browser-extension/popup/index.html)
- [src/browser-extension/popup/index.tsx](src/browser-extension/popup/index.tsx)
- [src/common/background/eventnames.ts](src/common/background/eventnames.ts)
- [src/common/background/fetch.spec.ts](src/common/background/fetch.spec.ts)
- [src/common/background/fetch.ts](src/common/background/fetch.ts)
- [src/common/background/services/history.ts](src/common/background/services/history.ts)
- [src/common/components/ErrorFallback.tsx](src/common/components/ErrorFallback.tsx)
- [src/common/components/LogoWithText.tsx](src/common/components/LogoWithText.tsx)
- [src/common/components/icons/LiteLLMIcon.tsx](src/common/components/icons/LiteLLMIcon.tsx)
- [src/common/engines/index.ts](src/common/engines/index.ts)
- [src/common/engines/litellm.spec.ts](src/common/engines/litellm.spec.ts)
- [src/common/engines/litellm.ts](src/common/engines/litellm.ts)
- [src/common/hooks/global.ts](src/common/hooks/global.ts)
- [src/common/hooks/usePromotionNeverDisplay.ts](src/common/hooks/usePromotionNeverDisplay.ts)
- [src/common/hooks/usePromotionShowed.ts](src/common/hooks/usePromotionShowed.ts)
- [src/common/internal-services/db.ts](src/common/internal-services/db.ts)
- [src/common/services/promotion.ts](src/common/services/promotion.ts)
- [src/common/user-event.ts](src/common/user-event.ts)

</details>



The browser extension target for NextAI Translator provides seamless translation and AI-assisted text manipulation directly within web pages. It leverages a shared core architecture with the desktop application while utilizing the `webextension-polyfill` abstraction to maintain compatibility across Chromium-based browsers (Chrome, Edge, Brave) and Firefox.

## Manifest Configuration

The extension's capabilities and structure are defined in `src/browser-extension/manifest.ts`. This configuration dynamically generates the `manifest.json` for both Chromium and Firefox targets, handling platform-specific differences like background script declaration formats [src/browser-extension/manifest.ts:77-88]().

| Key | Description | Implementation |
| :--- | :--- | :--- |
| `manifest_version` | Uses Version 3 (MV3) for modern security and performance [src/browser-extension/manifest.ts:6](). | `manifest_version: 3` |
| `content_scripts` | Injects the translator UI into all web pages [src/browser-extension/manifest.ts:29-36](). | `src/browser-extension/content_script/index.tsx` |
| `background` | Service worker for API proxying and cross-context state [src/browser-extension/manifest.ts:38-40](). | `src/browser-extension/background/index.ts` |
| `permissions` | Required APIs for storage, context menus, and proxying [src/browser-extension/manifest.ts:42](). | `storage`, `contextMenus`, `webRequest` |
| `host_permissions` | Allows the extension to bypass CORS for specific AI providers [src/browser-extension/manifest.ts:54-74](). | e.g., `*.openai.com`, `*.deepseek.com` |

**Sources:** [src/browser-extension/manifest.ts:1-90]()

## Content Script Architecture

The content script is the primary interface for users, responsible for detecting text selection and rendering the translation overlay. It uses a Shadow DOM to isolate the translator's styles from the host page, preventing CSS leakage [src/browser-extension/content_script/index.tsx:67-83]().

### UI Injection Flow

The content script monitors user events and manages two main UI components:
1.  **Popup Thumb**: A small icon that appears near the selected text [src/browser-extension/content_script/index.tsx:153-184]().
2.  **Popup Card**: The main translation interface containing the `Translator` component [src/browser-extension/content_script/index.tsx:116-139]().

### Entity Mapping: Natural Language to Code
This diagram maps the visual elements a user interacts with to their specific React components and DOM identifiers.

```mermaid
graph TD
    subgraph "Natural Language Space (User View)"
        A["Selected Text"]
        B["Floating Icon"]
        C["Translation Window"]
        D["Settings Link"]
    end

    subgraph "Code Entity Space"
        A -- "Triggers" --> E["showPopupThumb()"]
        B -- "popupThumbID" --> F["src/browser-extension/content_script/index.tsx"]
        C -- "InnerContainer" --> G["src/browser-extension/content_script/InnerContainer.tsx"]
        C -- "Translator" --> H["src/common/components/Translator.tsx"]
        D -- "openOptionsPage" --> I["BackgroundEventNames.openOptionsPage"]
    end
```

**Sources:** [src/browser-extension/content_script/index.tsx:5-22](), [src/browser-extension/content_script/index.tsx:87-143](), [src/browser-extension/content_script/InnerContainer.tsx:41-124]()

## Background Service Worker

The background script acts as a central hub for tasks that cannot be performed in the content script due to security restrictions or lifecycle limitations.

### Fetch Proxying
To circumvent CORS restrictions and handle streaming responses from AI providers, the extension uses a fetch proxy. The content script calls `backgroundFetch`, which establishes a `Runtime.Port` connection to the background worker [src/common/background/fetch.ts:49-54]().

1.  **Request**: `backgroundFetch` sends a `BackgroundFetchRequestMessage` with the URL and options [src/common/background/fetch.ts:51-54]().
2.  **Execution**: The background script performs the actual `fetch()` call [src/browser-extension/background/index.ts:48]().
3.  **Streaming**: As data arrives, the background worker reads from the `response.body` reader and sends chunks back to the content script via `port.postMessage` [src/browser-extension/background/index.ts:80-90]().
4.  **Reconstruction**: The content script uses a `ReadableStream` to reconstruct the response for the frontend [src/common/background/fetch.ts:56-111]().

### Service Dispatching
The background script routes messages to internal services for persistence and settings:
*   **Vocabulary**: `vocabularyInternalService` [src/browser-extension/background/index.ts:139-140]().
*   **History**: `historyInternalService` [src/browser-extension/background/index.ts:143-144]().
*   **Actions**: `actionInternalService` [src/browser-extension/background/index.ts:141-142]().

### Event Flow: Streaming Translation
This diagram traces the flow of a translation request from the UI through the background proxy.

```mermaid
sequenceDiagram
    participant UI as "Translator Component"
    participant CF as "backgroundFetch (src/common/background/fetch.ts)"
    participant BG as "Background Worker (src/browser-extension/background/index.ts)"
    participant AI as "AI Provider API"

    UI->>CF: call backgroundFetch(url, options)
    CF->>BG: port.postMessage({ type: 'open', details })
    BG->>AI: native fetch(url, options)
    AI-->>BG: Response Stream
    loop Each Chunk
        BG->>CF: port.postMessage({ data: chunk })
        CF->>UI: controller.enqueue(chunk)
    end
    BG->>CF: port.disconnect()
```

**Sources:** [src/common/background/fetch.ts:32-119](), [src/browser-extension/background/index.ts:35-122](), [src/browser-extension/background/index.ts:137-164]()

## UI Components

### Popup and Options Pages
*   **Popup**: A lightweight version of the translator that opens from the browser toolbar [src/browser-extension/popup/index.tsx:28]().
*   **Options**: A full-page settings interface that renders the `Settings` component [src/browser-extension/options/index.tsx:54-59](). It includes logic to handle promotion IDs passed from the background script [src/browser-extension/options/index.tsx:37-49]().

### InnerContainer and TitleBar
The `InnerContainer` provides the structural wrapper for the content script popup, utilizing `react-draggable` for movement and `floating-ui` for initial positioning relative to text selection [src/browser-extension/content_script/InnerContainer.tsx:112-123](). The `TitleBar` provides controls for pinning the window and closing it [src/browser-extension/content_script/index.tsx:125]().

**Sources:** [src/browser-extension/popup/index.tsx:16-31](), [src/browser-extension/options/index.tsx:29-62](), [src/browser-extension/content_script/InnerContainer.tsx:41-124]()

---

# Page: Safari Extension

# Safari Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-safari/Shared (App)/Base.lproj/Main.html](src-safari/Shared (App)/Base.lproj/Main.html)
- [src-safari/Shared (App)/Resources/Script.js](src-safari/Shared (App)/Resources/Script.js)
- [src-safari/Shared (App)/ViewController.swift](src-safari/Shared (App)/ViewController.swift)
- [src-safari/macOS (App)/Base.lproj/Main.storyboard](src-safari/macOS (App)/Base.lproj/Main.storyboard)

</details>



The Safari extension for NextAI Translator provides translation and writing assistance directly within the Safari browser on macOS and iOS. Unlike Chrome and Firefox extensions which use a background service worker, the Safari implementation is a **Safari Web Extension** bundled inside a native Swift app wrapper. This architecture allows the extension to leverage native APIs for configuration management and system-level interactions.

### Project Structure and Wrapper
The Safari-specific code is located in the `src-safari/` directory. It uses a shared codebase for the app wrapper across macOS and iOS, while the actual extension logic (content scripts and popups) is compiled from the shared TypeScript frontend.

*   **`Shared (App)/`**: Contains the logic for the native application that hosts the extension.
*   **`macOS (App)/` & `iOS (App)/`**: Platform-specific entry points and storyboards.
*   **`Shared (Extension)/`**: The location where the compiled web extension (manifest, JS, CSS) is embedded.

### Native Bridge: ViewController
The `ViewController` class serves as the primary bridge between the native Swift environment and the web-based UI of the app wrapper. It manages a `WKWebView` that displays instructions to the user on how to enable the extension.

#### Key Responsibilities:
1.  **Platform Detection**: It identifies whether the app is running on macOS or iOS to display appropriate instructions `[src-safari/Shared (App)/ViewController.swift:10-17]()`.
2.  **Extension State Monitoring**: On macOS, it uses `SFSafariExtensionManager` to check if the extension is currently enabled in Safari `[src-safari/Shared (App)/ViewController.swift:45-58]()`.
3.  **JavaScript Communication**: It uses `WKScriptMessageHandler` to listen for messages from the web view, specifically the `open-preferences` command `[src-safari/Shared (App)/ViewController.swift:62-79]()`.

#### Communication Flow: App to Safari
The following diagram illustrates how the native application interacts with the Safari Extension settings.

**Diagram: Native to Extension Management Flow**
```mermaid
graph TD
    subgraph "Native App Space (Swift)"
        VC["ViewController"]
        SEM["SFSafariExtensionManager"]
        SA["SFSafariApplication"]
    end

    subgraph "WebView Space (HTML/JS)"
        M_HTML["Main.html"]
        S_JS["Script.js"]
    end

    VC -- "loadFileURL(Main.html)" --> M_HTML
    VC -- "evaluateJavaScript(show(state))" --> S_JS
    S_JS -- "window.webkit.messageHandlers.controller.postMessage('open-preferences')" --> VC
    VC -- "showPreferencesForExtension()" --> SA
    VC -- "getStateOfSafariExtension()" --> SEM
```
**Sources:** `[src-safari/Shared (App)/ViewController.swift:21-81]()`, `[src-safari/Shared (App)/Resources/Script.js:1-27]()`.

### App Wrapper UI Logic
The app wrapper uses a simple HTML/JS interface to guide users. The `Main.html` file contains placeholders for different platform states (iOS vs. macOS, enabled vs. disabled) `[src-safari/Shared (App)/Base.lproj/Main.html:14-18]()`.

The `Script.js` file provides the `show` function, which is called by the Swift `ViewController` to toggle CSS classes and update text content based on the extension's status:
*   **`show(platform, enabled, ...)`**: Toggles `platform-ios`, `platform-mac`, `state-on`, and `state-off` classes on the document body `[src-safari/Shared (App)/Resources/Script.js:1-21]()`.
*   **`openPreferences()`**: Sends a message back to the Swift controller via `webkit.messageHandlers.controller.postMessage('open-preferences')` when the user clicks the "Quit and Open Safari Settings" button `[src-safari/Shared (App)/Resources/Script.js:23-25]()`.

### Extension Implementation
The Safari extension itself is a standard Web Extension. The shared logic from the main repository is compiled into the extension's resources.

| Component | Description | Implementation Detail |
| :--- | :--- | :--- |
| **Manifest** | Defines the extension capabilities and permissions. | Located in the generated extension bundle. |
| **Messaging** | Communication between content scripts and background. | Uses `browser.runtime` via `webextension-polyfill`. |
| **UI** | Popup and Options pages. | Rendered via React, same as Chrome/Firefox versions. |

### Data Flow: User Interaction
This diagram maps the code entities involved when a user interacts with the native app wrapper to manage the Safari extension.

**Diagram: User Action Code Mapping**
```mermaid
sequenceDiagram
    participant User
    participant JS as "Script.js"
    participant VC as "ViewController.swift"
    participant Safari as "SafariServices (Native)"

    User->>JS: Clicks <button class="open-preferences">
    Note over JS: openPreferences() [src-safari/Shared (App)/Resources/Script.js:23]
    JS->>VC: postMessage("open-preferences")
    Note over VC: userContentController(_:didReceive:) [src-safari/Shared (App)/ViewController.swift:62]
    VC->>Safari: showPreferencesForExtension(withIdentifier:)
    Note over VC: SFSafariApplication.showPreferencesForExtension [src-safari/Shared (App)/ViewController.swift:68]
    Safari-->>User: Opens Safari Extension Settings
    VC->>VC: NSApplication.shared.terminate(nil)
```
**Sources:** `[src-safari/Shared (App)/ViewController.swift:62-79]()`, `[src-safari/Shared (App)/Resources/Script.js:23-27]()`.

### Platform Specifics
*   **macOS**: The app is a standard `NSViewController` `[src-safari/Shared (App)/ViewController.swift:16]()`. It can programmatically open Safari's extension preferences and terminate itself to ensure the user goes to the correct settings pane.
*   **iOS**: The app is a `UIViewController` `[src-safari/Shared (App)/ViewController.swift:12]()`. Due to iOS sandbox restrictions, it primarily provides visual instructions as it cannot programmatically open the specific Safari Extensions settings deep-link in the same way as macOS. Scrolling is disabled in the `WKWebView` to make it feel like a native utility view `[src-safari/Shared (App)/ViewController.swift:31]()`.

**Sources:**
- `[src-safari/Shared (App)/ViewController.swift:1-81]()`
- `[src-safari/Shared (App)/Resources/Script.js:1-28]()`
- `[src-safari/Shared (App)/Base.lproj/Main.html:1-20]()`
- `[src-safari/macOS (App)/Base.lproj/Main.storyboard:1-107]()`

---

# Page: Clip Extensions (PopClip and SnipDo)

# Clip Extensions (PopClip and SnipDo)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLIP-EXTENSIONS-CN.md](CLIP-EXTENSIONS-CN.md)
- [CLIP-EXTENSIONS.md](CLIP-EXTENSIONS.md)
- [clip-extensions/popclip/Config.plist](clip-extensions/popclip/Config.plist)
- [clip-extensions/popclip/icon.png](clip-extensions/popclip/icon.png)
- [clip-extensions/popclip/nextai-translator.sh](clip-extensions/popclip/nextai-translator.sh)
- [clip-extensions/snipdo/icon.png](clip-extensions/snipdo/icon.png)
- [clip-extensions/snipdo/nextai-translator.json](clip-extensions/snipdo/nextai-translator.json)

</details>



NextAI Translator provides deep integration with desktop clipboard managers to overcome the lack of a unified system-level API for retrieving selected text across different applications [CLIP-EXTENSIONS.md:8-10](). By leveraging the plugin architectures of **PopClip** (macOS) and **SnipDo** (Windows), the application offers a seamless "clip-to-translate" experience that avoids common clipboard clutter and macOS alert sounds associated with simulated keyboard shortcuts [CLIP-EXTENSIONS.md:10-10]().

## System Integration Architecture

The clip extensions act as a bridge between the host operating system's text selection and the NextAI Translator desktop application. Instead of using standard clipboard APIs, these extensions capture the selected text and transmit it to the application via a local Inter-Process Communication (IPC) mechanism [clip-extensions/popclip/nextai-translator.sh:1-3]().

### Data Flow: Selection to Translation

The following diagram illustrates how selected text travels from a third-party application through the clip extension to the main translator engine.

**Selection Capture and IPC Bridge**
```mermaid
graph TD
    subgraph "Host OS (macOS/Windows)"
        UserSelection["User selects text in App"]
        Manager["Clip Manager (PopClip / SnipDo)"]
    end

    subgraph "Clip Extension"
        Script["Bridge Script (sh / ps1)"]
        Config["Config (plist / json)"]
    end

    subgraph "NextAI Translator Desktop"
        IPCServer["IPC Server (Unix Socket / Named Pipe)"]
        MainApp["Main Application Logic"]
    end

    UserSelection --> Manager
    Manager -- "Triggers" --> Script
    Script -- "Reads" --> Config
    Script -- "HTTP POST (Text Data)" --> IPCServer
    IPCServer --> MainApp
```
**Sources:** [CLIP-EXTENSIONS.md:8-10](), [clip-extensions/popclip/nextai-translator.sh:1-9](), [clip-extensions/snipdo/nextai-translator.json:1-12]()

## macOS Integration: PopClip

PopClip integration is implemented using a standard `.popclipext` bundle structure, defined by a `Config.plist` and a shell script bridge [clip-extensions/popclip/Config.plist:5-15]().

### Implementation Details
*   **Configuration**: The `Extension Identifier` is set to `xyz.yetone.apps.openai-translator.clip-extensions.popclip` [clip-extensions/popclip/Config.plist:28-28]().
*   **Execution**: When the user clicks the NextAI Translator icon in the PopClip bar, it executes `nextai-translator.sh` [clip-extensions/popclip/Config.plist:8-9]().
*   **Communication**: The script uses `curl` to send the environment variable `$POPCLIP_TEXT` to the application's Unix socket located at `/tmp/openai-translator.sock` [clip-extensions/popclip/nextai-translator.sh:1-3]().
*   **App Lifecycle**: If the IPC request fails (indicating the app is not running), the script attempts to launch the application using `open -g -a NextAI\ Translator` before retrying [clip-extensions/popclip/nextai-translator.sh:5-9]().

**PopClip Code Entity Mapping**
```mermaid
graph LR
    subgraph "PopClip Environment"
        ENV["$POPCLIP_TEXT"]
    end

    subgraph "clip-extensions/popclip/"
        SH["nextai-translator.sh"]
        PLIST["Config.plist"]
    end

    subgraph "Tauri Backend"
        Socket["/tmp/openai-translator.sock"]
    end

    PLIST -- "Defines Action" --> SH
    ENV -- "Injected into" --> SH
    SH -- "curl --unix-socket" --> Socket
```
**Sources:** [clip-extensions/popclip/Config.plist:5-15](), [clip-extensions/popclip/nextai-translator.sh:1-9]()

## Windows Integration: SnipDo

SnipDo (formerly known as CopyQ or similar bar tools on Windows) integration follows a similar pattern but utilizes PowerShell for the bridge and a JSON manifest [clip-extensions/snipdo/nextai-translator.json:1-12]().

### Implementation Details
*   **Manifest**: The `nextai-translator.json` file defines the extension's metadata and points to the execution script [clip-extensions/snipdo/nextai-translator.json:2-10]().
*   **Action**: The primary action is linked to `nextai-translator.ps1` [clip-extensions/snipdo/nextai-translator.json:9-9]().
*   **Distribution**: The extension is packaged as a `.pbar` file for one-click installation [CLIP-EXTENSIONS.md:43-44]().

**Sources:** [clip-extensions/snipdo/nextai-translator.json:1-12](), [CLIP-EXTENSIONS.md:40-45]()

## Installation and Usage

The extensions are distributed as pre-packaged binaries available in the project releases [CLIP-EXTENSIONS.md:19-19](), [CLIP-EXTENSIONS.md:43-43]().

### Summary of Extension Files

| Platform | Extension Type | Configuration File | Bridge Script | Package Format |
| :--- | :--- | :--- | :--- | :--- |
| **macOS** | PopClip | `Config.plist` | `nextai-translator.sh` | `.popclipextz` |
| **Windows** | SnipDo | `nextai-translator.json` | `nextai-translator.ps1` | `.pbar` |

### Manual Installation Steps
1.  **macOS**: Double-click `nextai-translator.popclipextz`. PopClip will prompt to install the "NextAI Translator" action [CLIP-EXTENSIONS.md:20-20]().
2.  **Windows**: Double-click `nextai-translator.pbar`. Enable the extension within the SnipDo settings page [CLIP-EXTENSIONS.md:44-45]().

**Sources:** [CLIP-EXTENSIONS.md:12-61](), [clip-extensions/popclip/Config.plist:1-36](), [clip-extensions/snipdo/nextai-translator.json:1-12]()

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/common/geo-data.ts](src/common/geo-data.ts)
- [src/common/geo.ts](src/common/geo.ts)
- [src/common/i18n.js](src/common/i18n.js)
- [src/common/i18n/locales/en/translation.json](src/common/i18n/locales/en/translation.json)
- [src/common/i18n/locales/ja/translation.json](src/common/i18n/locales/ja/translation.json)
- [src/common/i18n/locales/ko/translation.json](src/common/i18n/locales/ko/translation.json)
- [src/common/i18n/locales/th/translation.json](src/common/i18n/locales/th/translation.json)
- [src/common/i18n/locales/tr/translation.json](src/common/i18n/locales/tr/translation.json)
- [src/common/i18n/locales/zh-Hans/translation.json](src/common/i18n/locales/zh-Hans/translation.json)
- [src/common/i18n/locales/zh-Hant/translation.json](src/common/i18n/locales/zh-Hant/translation.json)
- [typos.toml](typos.toml)

</details>



This document describes the internationalization (i18n) system in nextai-translator, which provides multi-language support for the user interface across all deployment targets (desktop, browser extensions, and userscripts). The system utilizes `i18next` for translation management and `react-i18next` for integration with the React frontend.

For information about language detection for translation purposes (e.g., detecting the source language of a user's text), see [Language Detection and Management](). This page focuses specifically on UI localization.

---

## System Implementation

The i18n system is initialized in `src/common/i18n.js`. It leverages several `i18next` plugins to handle language detection and backend loading, though resources are primarily bundled directly for performance across platforms.

### Initialization and Data Flow

The system is configured with `fallbackLng: 'en'` to ensure that if a translation key is missing in a specific locale, the English version is shown [src/common/i18n.js:42-44]().

**i18n Architecture**

```mermaid
graph TB
    subgraph "Locale JSON Files"
        EnJSON["en/translation.json"]
        ZhHansJSON["zh-Hans/translation.json"]
        ZhHantJSON["zh-Hant/translation.json"]
        JaJSON["ja/translation.json"]
        KoJSON["ko/translation.json"]
        ThJSON["th/translation.json"]
        TrJSON["tr/translation.json"]
    end
    
    subgraph "src/common/i18n.js"
        I18nInit["i18n.init()"]
        Resources["Resources Object"]
        Detector["LanguageDetector"]
    end
    
    subgraph "React Frontend"
        UseTrans["useTranslation hook"]
        TFunc["t() function"]
        TransComp["Trans Component"]
    end
    
    EnJSON & ZhHansJSON & ZhHantJSON & JaJSON & KoJSON & ThJSON & TrJSON --> Resources
    Resources --> I18nInit
    Detector --> I18nInit
    I18nInit --> UseTrans
    UseTrans --> TFunc
    TFunc --> TransComp
```

**Sources:** [src/common/i18n.js:1-55]()

---

## Supported Languages

The application currently supports seven locales. Each locale is defined by a `translation.json` file containing key-value pairs where the key is the English source string and the value is the localized version.

| Language Code | Language Name | Source File |
|--------------|---------------|-------------|
| `en` | English | [src/common/i18n/locales/en/translation.json:1-221]() |
| `zh-Hans` | Simplified Chinese | [src/common/i18n/locales/zh-Hans/translation.json:1-221]() |
| `zh-Hant` | Traditional Chinese | [src/common/i18n/locales/zh-Hant/translation.json:1-221]() |
| `ja` | Japanese | [src/common/i18n/locales/ja/translation.json:1-207]() |
| `ko` | Korean | [src/common/i18n/locales/ko/translation.json:1-209]() |
| `th` | Thai | [src/common/i18n/locales/th/translation.json:1-206]() |
| `tr` | Turkish | [src/common/i18n/locales/tr/translation.json:1-207]() |

**Sources:** [src/common/i18n.js:7-37]()

---

## Geo-Fencing for OpenAI Regions

A critical component of the i18n and localization system is the geo-fencing check implemented in `src/common/geo.ts`. Because OpenAI restricts access in certain countries, the application includes a mechanism to warn users if their IP address is detected in an unsupported region.

### Implementation Details
The `getIpLocationInfo` function uses a "universal fetch" to query OpenAI's CDN trace endpoint (`https://chat.openai.com/cdn-cgi/trace`) [src/common/geo.ts:40-45](). This endpoint returns raw text including a `loc` field representing the ISO country code [src/common/geo.ts:19-48]().

The detected code is then checked against `ALLOWED_COUNTRY_CODES`, a `Set` of supported regions exported from `src/common/geo-data.ts` [src/common/geo.ts:51](), [src/common/geo-data.ts:1-165]().

**Geo-Check Data Flow**

```mermaid
sequenceDiagram
    participant UI as "Settings/Warning UI"
    participant Geo as "src/common/geo.ts"
    participant Fetch as "getUniversalFetch"
    participant OpenAI as "chat.openai.com/cdn-cgi/trace"
    participant Data as "src/common/geo-data.ts"

    UI->>Geo: getIpLocationInfo()
    Geo->>Fetch: fetch(traceUrl)
    Fetch->>OpenAI: GET Request
    OpenAI-->>Fetch: Trace Response (text)
    Fetch-->>Geo: Raw Response
    Geo->>Geo: parseResponse()
    Geo->>Data: Check ALLOWED_COUNTRY_CODES.has(loc)
    Geo-->>UI: Return { supported: boolean, name: string }
```

**Sources:** [src/common/geo.ts:28-54](), [src/common/geo-data.ts:1-165]()

---

## Translation File Structure

The JSON files use standard `i18next` features including interpolation and pluralization support.

### Interpolation
Variables are wrapped in double curly braces. For example, to show the number of collected words:
- `en`: `"{{collectTotal}} words are collected"` [src/common/i18n/locales/en/translation.json:60]()
- `zh-Hans`: `"已收藏 {{collectTotal}} 个单词"` [src/common/i18n/locales/zh-Hans/translation.json:60]()

### React Component Embedding
Strings can contain tags like `<0></0>` which are replaced by React components at runtime via the `<Trans />` component. This is used for links in warnings:
- `en`: `"You are directly connecting to OpenAI from {{name}}, which is not a <0>supported region</0> of OpenAI."` [src/common/i18n/locales/en/translation.json:58]()

### Key Categorization
Although the JSON is flat, keys are logically grouped:
- **Actions**: `Translate`, `Summarize`, `Polishing` [src/common/i18n/locales/en/translation.json:2-4]()
- **Settings**: `Theme`, `i18n`, `Hotkey` [src/common/i18n/locales/en/translation.json:32-34]()
- **Prompts**: `Role Prompt`, `Command Prompt` [src/common/i18n/locales/en/translation.json:96-99]()

---

## Adding New UI Strings

To add a new string to the UI, developers must:

1.  **Add the key to English**: Insert the new key-value pair into `src/common/i18n/locales/en/translation.json`.
2.  **Add to Locales**: Add the translation to other language files (e.g., `zh-Hans`, `ja`).
3.  **Usage in Code**:
    - For functional components: Use the `useTranslation` hook: `const { t } = useTranslation();`.
    - Call the function: `t('New Key Name')`.
4.  **Handle Dynamic Data**: Use the second argument for interpolation: `t('Update sth', { 0: 'Settings' })` [src/common/i18n/locales/en/translation.json:120]().

**Note on Spell Checking**: The project uses `typos.toml` to manage spell checking. The `src/common/geo-data.ts` and Turkish translations are explicitly excluded from strict spell checking to avoid false positives on country codes and specific linguistic constructs [typos.toml:7]().

**Sources:** [src/common/i18n/locales/en/translation.json:1-221](), [typos.toml:1-7]()

---

# Page: Build and Release

# Build and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/lint.yaml](.github/workflows/lint.yaml)
- [.github/workflows/playwright.yml](.github/workflows/playwright.yml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [.github/workflows/test-build.yaml](.github/workflows/test-build.yaml)
- [.github/workflows/unit-test.yaml](.github/workflows/unit-test.yaml)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This document describes the build system and release automation for nextai-translator. It covers the build targets (desktop applications, browser extensions, userscripts), the CI/CD pipeline, and the multi-platform release process. For information about setting up the development environment, see [Development Setup](#7.1). For details on the release workflow and distribution channels, see [Release Process](#7.2).

## Build Targets and Outputs

The nextai-translator codebase compiles to several distinct distribution formats from a shared TypeScript/React frontend and Rust/Tauri backend. The build system uses Vite with platform-specific configurations to produce different artifacts.

### Build Target Matrix

| Target | Build Command | Configuration | Output Format | Distribution |
|--------|--------------|---------------|---------------|--------------|
| Desktop (Windows) | `build-tauri` | `vite.config.tauri.ts` | `.exe`, `.msi`, `.nsis` | GitHub Releases, WinGet |
| Desktop (macOS) | `build-tauri` | `vite.config.tauri.ts` | `.dmg`, `.app` | GitHub Releases, Intel + ARM64 |
| Desktop (Linux) | `build-tauri` | `vite.config.tauri.ts` | `.AppImage`, `.deb` | GitHub Releases |
| Browser Extension (Chrome) | `build-browser-extension` | `vite.config.chromium.ts` | `chromium.zip` | Chrome Web Store |
| Browser Extension (Firefox) | `build-browser-extension` | `vite.config.firefox.ts` | `firefox.zip` | Firefox Add-ons |
| Userscript | `build-userscript` | `vite.config.userscript.ts` | `.user.js` | GitHub Releases |
| PopClip Extension | `build-popclip-extension` | `Makefile` | `.popclipextz` | GitHub Releases |
| SnipDo Extension | `build-snipdo-extension` | `Makefile` | `.pbar` | GitHub Releases |

**Sources:** [package.json:9-16](), [Makefile:12-29]()

### Build System Architecture

```mermaid
graph TB
    subgraph "Source Code"
        TS["TypeScript/React Frontend<br/>src/**/*.tsx"]
        Rust["Rust Backend<br/>src-tauri/**/*.rs"]
        Config["Build Configurations"]
    end
    
    subgraph "Build Tools"
        PNPM["pnpm<br/>Package Manager"]
        Vite["Vite<br/>Frontend Bundler"]
        TauriCLI["tauri-cli<br/>Desktop Builder"]
        Cargo["Cargo<br/>Rust Toolchain"]
        Make["Makefile<br/>Build Orchestration"]
    end
    
    subgraph "Build Scripts"
        BuildTauriRenderer["build-tauri-renderer<br/>tsc && vite build"]
        BuildTauri["build-tauri<br/>tauri build"]
        BuildBrowser["build-browser-extension<br/>make build-browser-extension"]
        BuildUserscript["build-userscript<br/>make build-userscript"]
    end
    
    subgraph "Vite Configurations"
        ViteTauri["vite.config.tauri.ts<br/>Desktop target"]
        ViteChromium["vite.config.chromium.ts<br/>Chromium extension"]
        ViteFirefox["vite.config.firefox.ts<br/>Firefox extension"]
    end
    
    subgraph "Output Artifacts"
        TauriDist["dist/tauri/<br/>Compiled frontend"]
        TauriApps["src-tauri/target/release/<br/>Desktop apps"]
        BrowserDist["dist/browser-extension/<br/>chromium.zip, firefox.zip"]
        UserscriptDist["dist/<br/>*.user.js"]
    end
    
    TS --> Vite
    Config --> Vite
    PNPM --> Vite
    
    BuildTauriRenderer --> ViteTauri
    BuildBrowser --> ViteChromium
    BuildBrowser --> ViteFirefox
    
    ViteTauri --> TauriDist
    ViteChromium --> BrowserDist
    ViteFirefox --> BrowserDist
    
    TauriDist --> BuildTauri
    Rust --> BuildTauri
    
    BuildTauri --> TauriCLI
    BuildTauri --> Cargo
    
    TauriCLI --> TauriApps
    
    Make --> BuildUserscript
    BuildUserscript --> UserscriptDist
    
    Make --> BuildBrowser
```

**Diagram: Build System Data Flow**

The build system follows a two-stage process for desktop applications: first, the frontend is compiled with Vite via the `build-tauri-renderer` script, then the Tauri CLI bundles the frontend with the Rust backend via `build-tauri`. Browser extensions and userscripts are built independently using platform-specific Vite configurations managed by a `Makefile`.

**Sources:** [package.json:9-16](), [.github/workflows/release.yaml:82-88](), [.github/workflows/release.yaml:172-193](), [Makefile:12-20]()

## Build Commands and Scripts

The `package.json` file defines all build commands used in development and CI/CD. These scripts orchestrate the various build tools and configurations.

### Core Build Scripts

```mermaid
graph LR
    subgraph "package.json scripts"
        BuildTauriRenderer["build-tauri-renderer<br/>tsc && vite build -c vite.config.tauri.ts"]
        BuildTauri["build-tauri<br/>build-tauri-renderer && tauri build"]
        DevTauri["dev-tauri<br/>tauri dev"]
        BuildBrowser["build-browser-extension<br/>tsc && make build-browser-extension"]
        BuildUserscript["build-userscript<br/>make build-userscript"]
        DevChromium["dev-chromium<br/>vite -c vite.config.chromium.ts"]
        DevFirefox["dev-firefox<br/>vite build -c vite.config.firefox.ts --watch"]
    end
    
    BuildTauri --> BuildTauriRenderer
    BuildTauriRenderer --> TSC["TypeScript Compiler"]
    BuildTauriRenderer --> ViteTauri["Vite Build<br/>Tauri Config"]
    
    BuildBrowser --> TSC2["TypeScript Compiler"]
    BuildBrowser --> MakeBrowser["make build-browser-extension"]
    
    BuildUserscript --> MakeUserscript["make build-userscript"]
```

**Diagram: Build Command Dependencies**

**Sources:** [package.json:7-22]()

### TypeScript Compilation

All build processes begin with TypeScript compilation (`tsc`) to ensure type safety before bundling. The TypeScript compiler checks the entire codebase. Vite handles the actual transpilation and bundling.

**Sources:** [package.json:9](), [package.json:15](), [.github/workflows/lint.yaml:75]()

### Platform-Specific Build Requirements

The build system requires different dependencies based on the target platform:

**Linux (Ubuntu 22.04):**
- GTK 3 development libraries (`libgtk-3-dev`)
- WebKit2GTK (`libwebkit2gtk-4.1-dev` or `4.0`)
- libappindicator3
- X11 development libraries (`libx11-dev`, `libxdo-dev`)
- GStreamer (for media support)

**macOS:**
- Xcode Command Line Tools
- Rust target: `aarch64-apple-darwin` (for Apple Silicon) and `x86_64-apple-darwin`

**Windows:**
- MSVC toolchain (included with Rust)
- Windows SDK

**Sources:** [.github/workflows/release.yaml:140-145](), [.github/workflows/release.yaml:147-150](), [.github/workflows/test-build.yaml:31-40]()

## CI/CD Pipeline Architecture

The project uses GitHub Actions for continuous integration and automated releases. The pipeline consists of several workflows that run on different triggers.

### GitHub Actions Workflows

```mermaid
graph TB
    subgraph "Triggers"
        PushMain["Push to main"]
        PullRequest["Pull Request"]
        TagPush["Tag Push<br/>v*.*.*"]
        ManualDispatch["Manual Dispatch"]
    end
    
    subgraph "Workflows"
        Lint[".github/workflows/lint.yaml<br/>Code Quality Checks"]
        UnitTest[".github/workflows/unit-test.yaml<br/>Test Execution"]
        TestBuild[".github/workflows/test-build.yaml<br/>Test Builds"]
        Release[".github/workflows/release.yaml<br/>Production Release"]
        Playwright[".github/workflows/playwright.yml<br/>E2E Tests"]
    end
    
    subgraph "Lint Jobs"
        TyposCheck["typos-check<br/>Spell checking"]
        Clippy["clippy<br/>Rust linting"]
        Rustfmt["rustfmt<br/>Rust formatting"]
        ESLint["eslint<br/>TS/React linting"]
    end
    
    subgraph "Release Jobs"
        CreateRelease["create-release<br/>Draft GitHub Release"]
        BuildTauriRenderer["build-tauri-renderer<br/>Compile frontend"]
        BuildTauri["build-tauri<br/>Build desktop apps"]
        BuildClipExt["build-clip-extension<br/>PopClip/SnipDo"]
        BuildBrowserExt["build-browser-extension<br/>Chrome/Firefox/Userscript"]
        PublishRelease["publish-release<br/>Publish release"]
    end
    
    PushMain --> Lint
    PushMain --> UnitTest
    PullRequest --> Lint
    PullRequest --> UnitTest
    TagPush --> Release
    ManualDispatch --> TestBuild
    
    Lint --> TyposCheck
    Lint --> Clippy
    Lint --> Rustfmt
    Lint --> ESLint
    
    Release --> CreateRelease
    CreateRelease --> BuildTauriRenderer
    CreateRelease --> BuildClipExt
    CreateRelease --> BuildBrowserExt
    
    BuildTauriRenderer --> BuildTauri
    
    BuildTauri --> PublishRelease
    BuildClipExt --> PublishRelease
    BuildBrowserExt --> PublishRelease
```

**Diagram: CI/CD Workflow Architecture**

**Sources:** [.github/workflows/lint.yaml:1-78](), [.github/workflows/unit-test.yaml:1-31](), [.github/workflows/test-build.yaml:1-93](), [.github/workflows/release.yaml:1-341](), [.github/workflows/playwright.yml:1-37]()

### Lint Workflow

The lint workflow ensures code quality through four parallel checks:

1. **Typos Check**: Uses `crate-ci/typos` to detect spelling errors in source code and documentation.
2. **Clippy**: Rust linter that catches common mistakes and enforces best practices in `src-tauri`.
3. **Rustfmt**: Ensures consistent Rust code formatting.
4. **ESLint**: Lints TypeScript/React code and runs type checks via `pnpm tsc`.

**Sources:** [.github/workflows/lint.yaml:12-78]()

### Unit and E2E Test Workflows

- **Unit Test**: Runs the project's test suite using Vitest via `pnpm test`.
- **Playwright Tests**: Executes end-to-end tests for the browser extension target. It builds the Chromium extension and runs tests against it.

**Sources:** [.github/workflows/unit-test.yaml:12-31](), [.github/workflows/playwright.yml:30-37]()

## Release Process

The release process is triggered by pushing a version tag matching the pattern `v*.*.*`. The workflow creates a draft release, builds all artifacts in parallel, and publishes them.

### Release Workflow Jobs

The `release.yaml` workflow uses a matrix strategy for desktop builds to handle multiple operating systems and architectures simultaneously.

**Platform Matrix:**

| OS | Architecture | Rust Target |
|----|--------------|-------------|
| `ubuntu-latest` | x86_64 | `x86_64-unknown-linux-gnu` |
| `macos-latest` | x86_64 | `x86_64-apple-darwin` |
| `macos-latest` | aarch64 | `aarch64-apple-darwin` |
| `windows-latest` | x86_64 | `x86_64-pc-windows-msvc` |

**Sources:** [.github/workflows/release.yaml:97-110]()

### Build and Versioning

1. **Version Synchronization**: The workflow updates version strings in `tauri.conf.json` and `package.json` using `make change-version change-package-version`.
2. **Frontend Compilation**: `build-tauri-renderer` generates the static assets in `dist/tauri/`.
3. **Desktop Bundling**: `tauri-action` consumes the renderer assets and compiles the Rust backend into native binaries.
4. **Extension Packaging**: The `Makefile` orchestrates the creation of `.popclipextz` and `.pbar` files by zipping extension source directories.

**Sources:** [.github/workflows/release.yaml:76-83](), [.github/workflows/release.yaml:155-180](), [Makefile:6-29]()

## Build Environment Requirements

### Tool Versions

| Tool | CI Version | Purpose |
|------|---------|---------|
| pnpm | 8.6.0 | Package manager (CI) |
| Node.js | 18 | JavaScript runtime |
| Rust | nightly | Tauri backend compilation |
| Tauri CLI | 2.8.4 | Desktop app builder |

**Sources:** [.github/workflows/release.yaml:54-68](), [.github/workflows/release.yaml:163](), [package.json:5]()

For more details on setting up these tools locally, see [Development Setup](#7.1). For a deep dive into the GitHub Actions pipeline steps, see [Release Process](#7.2).

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [.prettierrc.js](.prettierrc.js)
- [Makefile](Makefile)
- [e2e/fixtures.ts](e2e/fixtures.ts)
- [e2e/test.html](e2e/test.html)
- [package.json](package.json)
- [playwright.config.ts](playwright.config.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [src/common/components/Markdown.spec.tsx](src/common/components/Markdown.spec.tsx)
- [src/common/components/Markdown.tsx](src/common/components/Markdown.tsx)
- [src/index.d.ts](src/index.d.ts)
- [tsconfig.json](tsconfig.json)
- [vite.config.chromium.ts](vite.config.chromium.ts)
- [vite.config.firefox.ts](vite.config.firefox.ts)
- [vite.config.tauri.ts](vite.config.tauri.ts)

</details>



This document describes how to configure a local development environment for nextai-translator, including prerequisites, repository setup, and running the application in development mode across different platforms (desktop, browser extensions, and userscripts). For information about the CI/CD pipeline and production release process, see [Release Process](#7.2). For details on the multi-platform architecture, see [Multi-Platform Deployment](#2.1).

## Prerequisites

The project requires different tooling depending on which platform you're developing for:

### Common Requirements (All Platforms)

| Tool | Version | Purpose |
|------|---------|---------|
| Node.js | ≥18.0.0 | JavaScript runtime |
| pnpm | 9.1.3 | Package manager |
| Git | Latest | Version control |

### Desktop Development Additional Requirements

| Tool | Version | Purpose |
|------|---------|---------|
| Rust | Latest stable | Tauri backend compilation |
| Tauri CLI | ^2.8.4 | Desktop app build tooling |
| Platform-specific tools | - | See platform notes below |

**Platform-Specific Notes:**

- **Windows**: Visual Studio Build Tools or Visual Studio Community with C++ development tools.
- **macOS**: Xcode Command Line Tools (`xcode-select --install`).
- **Linux**: Development packages for `libgtk-3-dev`, `libwebkit2gtk-4.0-dev`, `libayatana-appindicator3-dev`, and `libssl-dev`.

Sources: [package.json:5](), [package.json:121]()

## Repository Setup

### 1. Clone Repository

```bash
git clone https://github.com/nextai-translator/nextai-translator.git
cd nextai-translator
```

### 2. Install Dependencies

The project uses **pnpm** as its package manager. Do not use npm or yarn as the lock file format is incompatible.

```bash
# Install pnpm globally if not already installed
npm install -g pnpm@9.1.3

# Install project dependencies
pnpm install
```

This installs all dependencies specified in [package.json:39-167]() including React 18.2.0, TypeScript 5.1.6, and various Tauri plugins.

### 3. Git Hooks Setup

The project automatically configures git hooks on install via the `prepare` script:

```bash
pnpm exec simple-git-hooks
```

This sets up `pre-commit` hooks defined in [package.json:24-32]() that run `lint-staged` to ensure code quality before commits are finalized.

Sources: [package.json:8](), [package.json:24-32](), [package.json:158]()

## Development Environment Diagram

The following diagram maps the development tools to the specific code entities they manage during the local development lifecycle.

```mermaid
graph TB
    subgraph "Natural Language Space"
        Dev["Developer"]
        Linter["Code Quality"]
        BuildSystem["Build System"]
    end

    subgraph "Code Entity Space"
        PNPM["pnpm@9.1.3"]
        Hooks["simple-git-hooks"]
        Vite["vite.config.tauri.ts"]
        TauriCLI["@tauri-apps/cli"]
        ESLint["eslint"]
        Prettier["prettier"]
        
        ScriptDevTauri["dev-tauri script"]
        ScriptDevChromium["dev-chromium script"]
    end

    Dev --> PNPM
    PNPM --> Hooks
    Hooks --> ESLint
    Hooks --> Prettier
    
    Dev --> ScriptDevTauri
    ScriptDevTauri --> TauriCLI
    TauriCLI --> Vite
    
    Dev --> ScriptDevChromium
    ScriptDevChromium --> Vite
```

Sources: [package.json:7-22](), [package.json:24-32](), [vite.config.tauri.ts:9-42]()

## Development Scripts Overview

The project provides different development commands for each platform target:

| Script | Command | Target |
|--------|---------|--------|
| `dev-tauri` | `tauri dev` | Desktop application with Rust backend and HMR frontend |
| `dev-chromium` | `vite -c vite.config.chromium.ts` | Chrome/Edge extension with dev server |
| `dev-firefox` | `vite build -c vite.config.firefox.ts --watch` | Firefox extension with watch mode |
| `dev-tauri-renderer` | `vite -c vite.config.tauri.ts --force` | Frontend-only development for desktop |

Sources: [package.json:10-14]()

## Running in Development Mode

### Desktop Application (Tauri)

The desktop app runs the Vite development server for the frontend and compiles the Rust backend with hot-reload support:

```bash
pnpm run dev-tauri
```

**Configuration Details:**
- **Port:** The development server is locked to port `3333` with `strictPort: true` to ensure the Tauri backend can consistently locate the frontend [vite.config.tauri.ts:18-21]().
- **Environment:** Prefixes `VITE_` and `TAURI_` are allowed for environment variables [vite.config.tauri.ts:24]().
- **Build Target:** Targets `es2020`, `chrome87`, and `safari14` to support modern JavaScript features like async generators [vite.config.tauri.ts:26-27]().

### Browser Extension - Chrome/Chromium

Runs a Vite development server optimized for Chrome extension development using `@samrum/vite-plugin-web-extension`:

```bash
pnpm run dev-chromium
```

**What happens:**
1. Vite starts with config from `vite.config.chromium.ts` [vite.config.chromium.ts:11-34]().
2. The `getManifest('chromium')` function generates the `manifest.json` dynamically [vite.config.chromium.ts:17]().
3. Output is directed to `dist/browser-extension/chromium` [vite.config.chromium.ts:30]().

### Browser Extension - Firefox

Firefox extension development uses watch mode because Firefox handles temporary extensions differently than Chromium:

```bash
pnpm run dev-firefox
```

Sources: [package.json:14](), [vite.config.firefox.ts:1-34]()

## Code Quality Tools

### Linting and Formatting Pipeline

The project enforces strict code quality via a `lint-staged` pipeline. When a developer attempts to commit code, the following flow occurs:

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Git as Git Hook
    participant LS as lint-staged
    participant E as ESLint
    participant P as Prettier

    Dev->>Git: git commit
    Git->>LS: Trigger pre-commit
    LS->>E: eslint "src/**/*.{ts,tsx}" --cache
    E-->>LS: Status
    LS->>P: prettier --write --cache
    P-->>LS: Status
    LS-->>Git: Success/Failure
    Git-->>Dev: Commit result
```

Sources: [package.json:24-32](), [package.json:20-22]()

### Configuration Files
- **ESLint:** Configured to check `.ts` and `.tsx` files in the `src` directory [package.json:20]().
- **Prettier:** Rules defined in `.prettierrc.js` including `singleQuote: true`, `semi: false`, and `tabWidth: 4` [.prettierrc.js:1-12]().
- **TypeScript:** The `tsconfig.json` enforces `strict: true` and includes both `src` and `src-tauri` for type checking [tsconfig.json:3-26]().

## Build Scripts and Toolchain

The `Makefile` serves as a high-level orchestrator for complex build tasks, especially for extensions and userscripts.

| Target | Command | Description |
|--------|---------|-------------|
| `build-browser-extension` | `make build-browser-extension` | Builds both Chromium and Firefox versions and zips them [Makefile:12-16](). |
| `build-userscript` | `make build-userscript` | Compiles the Tampermonkey script via `vite.config.userscript.ts` [Makefile:18-19](). |
| `build-popclip-extension` | `make build-popclip-extension` | Packages the PopClip extension for macOS [Makefile:21-25](). |
| `clean` | `make clean` | Removes the `dist` directory [Makefile:3-4](). |

Sources: [Makefile:1-29](), [package.json:15-17]()

## Testing

### Unit Testing
Unit tests are powered by `vitest` and target logic within the `src` directory.
- **Command:** `pnpm run test` [package.json:18]().
- **Example:** `Markdown.spec.tsx` tests the GFM table rendering and phonetic integration [src/common/components/Markdown.spec.tsx:21-96]().

### End-to-End (E2E) Testing
Playwright is used for full-stack integration testing.
- **Command:** `pnpm run test:e2e` [package.json:19]().
- **Configuration:** `playwright.config.ts` manages browser contexts and test execution.

Sources: [package.json:18-19](), [src/common/components/Markdown.spec.tsx:1-96]()

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/lint.yaml](.github/workflows/lint.yaml)
- [.github/workflows/playwright.yml](.github/workflows/playwright.yml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [.github/workflows/test-build.yaml](.github/workflows/test-build.yaml)
- [.github/workflows/unit-test.yaml](.github/workflows/unit-test.yaml)
- [.github/workflows/winget.yml](.github/workflows/winget.yml)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [scripts/release.py](scripts/release.py)

</details>



## Overview

This document describes the automated release pipeline for `nextai-translator`, which generates distribution artifacts for multiple platforms through a single GitHub Actions workflow. The release process compiles desktop applications (Windows, macOS, Linux), browser extensions (Chrome, Firefox), userscripts, and clip extensions (PopClip, SnipDo) from a unified codebase.

For information about the development build process, see [Development Setup](#7.1). For details on the multi-platform deployment architecture, see [Multi-Platform Deployment](#2.1).

**Sources:** [.github/workflows/release.yaml:1-341]()

---

## Release Workflow Trigger

The release workflow is triggered automatically when a Git tag matching the pattern `v\d+\.\d+\.\d+` (e.g., `v1.2.3`) is pushed to the repository. The tag version must follow semantic versioning without a "v" prefix in the actual version numbers used throughout the build process.

```bash
# Example tag creation and push
git tag -a v1.2.3 -m "Release version 1.2.3 with bug fixes"
git push origin v1.2.3
```

The workflow extracts the version number using `battila7/get-version-action@v2` and retrieves the tag's annotated message to use as the release body.

**Sources:** [.github/workflows/release.yaml:3-6](), [.github/workflows/release.yaml:20-30]()

---

## Release Pipeline Architecture

The release pipeline consists of five sequential jobs with dependency relationships:

```mermaid
graph TB
    subgraph "Stage 1: Initialization"
        CreateRelease["create-release<br/>(release.yaml:8-40)"]
    end
    
    subgraph "Stage 2: Frontend Build"
        BuildRenderer["build-tauri-renderer<br/>(release.yaml:41-89)"]
    end
    
    subgraph "Stage 3: Platform Builds"
        BuildTauri["build-tauri matrix<br/>(release.yaml:90-194)"]
        BuildClip["build-clip-extension<br/>(release.yaml:195-236)"]
        BuildBrowser["build-browser-extension<br/>(release.yaml:237-320)"]
    end
    
    subgraph "Stage 4: Publication"
        Publish["publish-release<br/>(release.yaml:321-341)"]
    end
    
    subgraph "Post-Release"
        WinGet["Publish to WinGet<br/>(winget.yml:1-16)"]
    end
    
    CreateRelease --> BuildRenderer
    CreateRelease --> BuildClip
    CreateRelease --> BuildBrowser
    
    BuildRenderer --> BuildTauri
    
    BuildTauri --> Publish
    BuildClip --> Publish
    BuildBrowser --> Publish
    
    Publish -.-> WinGet
    
    style CreateRelease fill:#f9f9f9
    style BuildRenderer fill:#f9f9f9
    style Publish fill:#f9f9f9
```

**Workflow Stages:**

1.  **create-release**: Creates a draft GitHub release using `ncipollo/release-action@v1`. It outputs `release_id` and `release_upload_url` for subsequent jobs [release.yaml:8-40]().
2.  **build-tauri-renderer**: Compiles the React frontend via `pnpm build-tauri-renderer` [release.yaml:83](). This build is shared across all desktop platforms via `actions/upload-artifact` [release.yaml:85-89]().
3.  **Parallel Builds**: 
    *   **build-tauri**: Matrix build for Linux, macOS (x64/ARM), and Windows [release.yaml:97-111]().
    *   **build-clip-extension**: Packages PopClip (`.popclipextz`) and SnipDo (`.pbar`) [release.yaml:211-235]().
    *   **build-browser-extension**: Compiles Chromium/Firefox extensions and userscripts [release.yaml:272-319]().
4.  **publish-release**: Converts the draft to a public release using the GitHub API [release.yaml:321-341]().
5.  **WinGet Submission**: A separate workflow `winget.yml` triggers on `released` types to publish the `.msi` to the WinGet repository [winget.yml:1-16]().

**Sources:** [.github/workflows/release.yaml:8-341](), [.github/workflows/winget.yml:1-15]()

---

## Desktop Application Build Matrix

The `build-tauri` job uses a strategy matrix to compile native applications for four platform/architecture combinations:

| Platform | Architecture | Rust Target | Runner | Output Formats |
|----------|-------------|-------------|---------|----------------|
| **Linux** | x86_64 | `x86_64-unknown-linux-gnu` | `ubuntu-latest` | `.deb`, `.AppImage` |
| **macOS (Intel)** | x86_64 | `x86_64-apple-darwin` | `macos-latest` | `.app`, `.dmg` |
| **macOS (Apple Silicon)** | aarch64 | `aarch64-apple-darwin` | `macos-latest` | `.app`, `.dmg` |
| **Windows** | x86_64 | `x86_64-pc-windows-msvc` | `windows-latest` | `.exe`, `.msi`, `.nsis` |

**Platform-Specific Dependencies:**

*   **Linux**: Installs `libgtk-3-dev`, `libwebkit2gtk-4.1-dev`, and GStreamer plugins [release.yaml:143-145]().
*   **macOS**: Adds the `aarch64-apple-darwin` target for ARM builds [release.yaml:150]().
*   **Tauri Action**: Uses `tauri-apps/tauri-action@v0` to orchestrate the Rust build and release asset upload [release.yaml:173-193]().

**Sources:** [.github/workflows/release.yaml:97-112](), [.github/workflows/release.yaml:143-150](), [.github/workflows/release.yaml:173-193]()

---

## Release Helper Scripts

The repository includes a Python utility `scripts/release.py` to automate tag creation and release note generation.

```mermaid
graph TD
    subgraph "scripts/release.py"
        GV["get_current_version_from_tag()"]
        NV["generate_new_version()"]
        RN["generate_release_note()"]
        CT["create_new_tag()"]
    end

    GV --> NV
    GV --> RN
    NV --> CT
    RN --> CT
    CT --> GitTag["git tag -a vX.X.X"]
```

**Key Functions:**
*   `get_current_version_from_tag()`: Fetches tags and describes the latest one to find the current version [scripts/release.py:4-13]().
*   `generate_new_version()`: Increments the patch version (e.g., 0.1.0 -> 0.1.1) unless a `VERSION` env var is provided [scripts/release.py:15-26]().
*   `generate_release_note()`: Aggregates git logs since the last tag, filtering for prefixes like `fix`, `feat`, `docs`, etc. [scripts/release.py:28-58]().
*   `create_new_tag()`: Executes `git tag` and `git push` [scripts/release.py:59-63]().

**Sources:** [scripts/release.py:1-69]()

---

## Makefile Build Targets

The `Makefile` centralizes build commands for non-Tauri artifacts and version synchronization.

| Target | Implementation |
|--------|----------------|
| `change-version` | Updates `version` in `src-tauri/tauri.conf.json` using `sed` [Makefile:6-7](). |
| `change-package-version` | Updates `version` in `package.json` [Makefile:9-10](). |
| `build-browser-extension` | Runs Vite for Chromium and Firefox, then zips results [Makefile:12-16](). |
| `build-userscript` | Runs Vite with the userscript config [Makefile:18-19](). |
| `build-popclip-extension` | Copies assets from `clip-extensions/popclip/` and zips as `.popclipextz` [Makefile:21-25](). |
| `build-snipdo-extension` | Zips assets from `clip-extensions/snipdo/` as `.pbar` [Makefile:27-29](). |

**Sources:** [Makefile:1-29]()

---

## Automated Update System Integration

The Tauri desktop applications support automatic updates via the `tauri-plugin-updater`:

```mermaid
graph TB
    App["Desktop Application"] -- "Checks" --> End["GitHub latest.json"]
    End -- "Manifest" --> Verify["Signature Verification"]
    Verify -- "Success" --> Download["Download Asset"]
    Download -- "Update" --> Install["Install & Restart"]

    subgraph "tauri.conf.json"
        UP["updater: { active: true }"]
        PK["pubkey: '...'"]
    end
```

**Update Configuration:**
*   **Endpoints**: Points to the GitHub release's `latest.json` [src-tauri/tauri.conf.json:17-19]().
*   **Verification**: Uses a public key (`pubkey`) to verify signed update bundles [src-tauri/tauri.conf.json:24]().
*   **Windows Mode**: Configured for `passive` installation [src-tauri/tauri.conf.json:21-23]().

**Sources:** [src-tauri/tauri.conf.json:16-25](), [.github/workflows/release.yaml:181]()

---

## WinGet Distribution

Once a release is published, the `winget.yml` workflow triggers:
*   **Trigger**: `release: released` [winget.yml:3-4]().
*   **Action**: `vedantmgoyal2009/winget-releaser@v2` [winget.yml:10]().
*   **Target**: Specifically looks for `.msi` installers using the regex `'\.msi$'` [winget.yml:14]().
*   **Identifier**: `yetone.OpenAITranslator` [winget.yml:12]().

**Sources:** [.github/workflows/winget.yml:1-15]()

---

# Page: Text-to-Speech (TTS) System

# Text-to-Speech (TTS) System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/common/components/PhoneticText.tsx](src/common/components/PhoneticText.tsx)
- [src/common/components/SpeakerIcon.tsx](src/common/components/SpeakerIcon.tsx)
- [src/common/highlight-in-textarea/index.css](src/common/highlight-in-textarea/index.css)
- [src/common/highlight-in-textarea/index.ts](src/common/highlight-in-textarea/index.ts)
- [src/common/i18n/locales/en/translation.json](src/common/i18n/locales/en/translation.json)
- [src/common/i18n/locales/zh-Hans/translation.json](src/common/i18n/locales/zh-Hans/translation.json)
- [src/common/i18n/locales/zh-Hant/translation.json](src/common/i18n/locales/zh-Hant/translation.json)
- [src/common/tts/edge-tts.ts](src/common/tts/edge-tts.ts)
- [src/common/tts/index.ts](src/common/tts/index.ts)
- [src/common/tts/local-tts.ts](src/common/tts/local-tts.ts)
- [src/common/tts/speech-segments.spec.ts](src/common/tts/speech-segments.spec.ts)
- [src/common/tts/speech-segments.ts](src/common/tts/speech-segments.ts)
- [src/common/tts/types.ts](src/common/tts/types.ts)
- [src/tauri/windows/UpdaterWindow.tsx](src/tauri/windows/UpdaterWindow.tsx)

</details>



The Text-to-Speech (TTS) system in `nextai-translator` provides a multi-engine architecture for audio synthesis. It supports high-quality local models (MeloTTS, Kokoro), system-native voices via WebSpeech, and cloud-based synthesis. The system includes advanced features like real-time word highlighting and automatic text segmentation for long passages.

## System Architecture

The TTS system is orchestrated through a central `doSpeak` function which routes requests to specific providers based on user settings and language support.

### TTS Provider Pipeline
```mermaid
graph TD
    A["UI (SpeakerIcon / PhoneticText)"] --> B["doSpeak() [src/common/tts/index.ts]"]
    B --> C{Provider Type?}
    C -- "LocalTTS (Tauri)" --> D["localSpeak() [src/common/tts/local-tts.ts]"]
    C -- "WebSpeech (Browser)" --> E["speechSynthesis.speak()"]
    C -- "EdgeTTS (Legacy)" --> F["EdgeTTS Engine"]
    
    D --> G["synthesize_local_tts (Rust Command)"]
    G --> H["MeloTTS / Kokoro Models"]
    H --> I["AudioBuffer Playback"]
    
    I --> J["onWordBoundary Callback"]
    E --> J
    J --> K["UI Highlight Update"]
```
**Sources:** [src/common/tts/index.ts:97-169](), [src/common/tts/local-tts.ts:116-129](), [src/common/tts/local-tts.ts:196-205]()

## TTS Providers

The system supports three primary synthesis engines:

| Provider | Implementation | Platform | Characteristics |
| :--- | :--- | :--- | :--- |
| **LocalTTS** | `local-tts.ts` | Desktop (Tauri) | Uses MeloTTS (Chinese/English) and Kokoro (English). High quality, offline. |
| **WebSpeech** | Browser API | All | Uses system-installed voices. No download required. |
| **EdgeTTS** | `edge-tts.ts` | All | Cloud-based Microsoft Edge voices (Legacy/Fallback). |

### Local TTS Engine
The `LocalTTS` engine is the default for desktop users. It leverages Rust-based synthesis exposed via the `synthesize_local_tts` Tauri command [src/common/tts/local-tts.ts:169](). 

Key features include:
- **Language Support:** Specifically optimized for `en`, `zh-Hans`, `zh-Hant`, `yue`, and `lzh` [src/common/tts/local-tts.ts:18]().
- **Audio Context Management:** Uses a singleton `AudioContext` with an idle-suspend mechanism to save resources after 5 seconds of inactivity [src/common/tts/local-tts.ts:23-83]().
- **Silence Detection:** Analyzes the `AudioBuffer` to find the "audible window," ensuring word highlighting matches the actual sound rather than the raw buffer duration [src/common/tts/local-tts.ts:180-194]().

## Text Segmentation and Timing

To handle long translations and provide visual feedback, the system performs complex text processing before synthesis.

### Speech Segmentation Pipeline
```mermaid
graph LR
    subgraph "Text Processing"
    A["Raw Text"] --> B["stripMarkdownForSpeech"]
    B --> C["splitSpeechText"]
    C --> D["segmentSpeechText"]
    end
    
    subgraph "Timing Estimation"
    D --> E["estimateWordWeight"]
    D --> F["estimatePauseWeight"]
    E & F --> G["getSpeechWordStarts"]
    end
    
    G --> H["Word Boundary Events"]
```
**Sources:** [src/common/tts/speech-segments.ts:64-78](), [src/common/tts/local-tts.ts:129-157]()

1.  **Markdown Stripping:** Removes code blocks, links, and formatting symbols that shouldn't be spoken [src/common/tts/local-tts.ts:85-103]().
2.  **Chunking:** Splits text into manageable sentences. If a sentence exceeds `MAX_CHUNK_LENGTH_ZH` (30 chars) or `MAX_CHUNK_LENGTH_EN` (80 chars), it is further split at word boundaries [src/common/tts/local-tts.ts:19-20](), [src/common/tts/local-tts.ts:109-127]().
3.  **Weighting:** Estimates the duration of words based on syllable count (for Latin scripts) or character count (for Han scripts) to project word boundary timings [src/common/tts/speech-segments.ts:83-103]().

## UI Components

### SpeakerIcon and SpeakerMotion
The `SpeakerIcon` component manages the local state of a specific TTS request, including loading (spinner) and speaking (animated waves) states [src/common/components/SpeakerIcon.tsx:34-36](). It uses an `AbortController` to stop playback if the component unmounts or the user clicks again [src/common/components/SpeakerIcon.tsx:52-59]().

### PhoneticText and Highlighting
The `PhoneticText` component parses translation results to identify phonetic notations (e.g., `· /.../`) and example sentences [src/common/components/PhoneticText.tsx:9-16](). It integrates with the TTS system to provide real-time word highlighting using the `readingWordStyle` [src/common/components/PhoneticText.tsx:145-150]().

For input fields, the `HighlightInTextarea` class creates a synchronized backdrop behind the `textarea` to render highlights without interfering with user input [src/common/highlight-in-textarea/index.ts:15-64]().

**Sources:** [src/common/components/SpeakerIcon.tsx:84-134](), [src/common/components/PhoneticText.tsx:170-220](), [src/common/highlight-in-textarea/index.ts:157-170]()

## Local Model Management
The desktop application manages the lifecycle of local TTS models.
- **Detection:** `isLocalTTSLanguage` checks if the requested language is supported by the built-in MeloTTS/Kokoro engines [src/common/tts/local-tts.ts:29-31]().
- **Voices:** `fetchLocalVoices` returns a static list of available local service URIs like `melo-tts-zh-en` and `kokoro-en` [src/common/tts/local-tts.ts:33-64]().
- **Invocation:** Synthesis is performed by calling the Rust backend via `invoke('synthesize_local_tts', ...)` which returns a base64 encoded audio string [src/common/tts/local-tts.ts:168-170]().

**Sources:** [src/common/tts/local-tts.ts:29-64](), [src/common/tts/local-tts.ts:168-170]()

---

# Page: Glossary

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