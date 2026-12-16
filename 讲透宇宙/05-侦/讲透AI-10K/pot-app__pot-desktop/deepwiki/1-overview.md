<!-- source: DeepWiki mcp.deepwiki.com · repo pot-app/pot-desktop · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG](CHANGELOG)
- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [README_KR.md](README_KR.md)
- [com.pot_app.pot.metainfo.xml](com.pot_app.pot.metainfo.xml)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [src-tauri/tauri.conf.json](src-tauri/tauri.conf.json)

</details>



Pot Desktop is a cross-platform desktop application for text translation and optical character recognition (OCR). It provides real-time translation through multiple service providers, system-level OCR capabilities, and a plugin architecture for extensibility. The application runs on Windows, macOS, and Linux, with support for both X11 and Wayland display servers.

Sources: [README.md:1-73](), [README_EN.md:1-73](), [src-tauri/tauri.conf.json:1-133]()

---

## Technology Stack

Pot Desktop implements a hybrid architecture using Tauri, which combines a Rust backend with a JavaScript/React frontend.

**System Architecture Overview**
```mermaid
graph TB
    subgraph "Frontend Stack"
        React["React 18.3.1<br/>(UI Framework)"]
        NextUI["NextUI 2.4.8<br/>(Component Library)"]
        Jotai["Jotai 2.10.1<br/>(State Management)"]
        I18next["i18next 23.16.4<br/>(Internationalization)"]
        TailwindCSS["Tailwind CSS 3.4.14<br/>(Styling)"]
    end
    
    subgraph "Backend Stack"
        Tauri["Tauri 1.6.8<br/>(Framework)"]
        Rust["Rust<br/>(Core Runtime)"]
        TauriPlugins["Tauri Plugins<br/>store, sql, autostart, log"]
    end
    
    subgraph "Build System"
        Vite["Vite 5.4.10<br/>(Frontend Build)"]
        PnPm["pnpm 9.0.0+<br/>(Package Manager)"]
        Cargo["Cargo<br/>(Rust Build)"]
    end
    
    subgraph "External Services"
        TranslationAPIs["Translation APIs<br/>22 providers"]
        OCRAPIs["OCR APIs<br/>16 providers"]
        LLMs["LLM Services<br/>OpenAI, Ollama, Gemini"]
    end
    
    React --> NextUI
    React --> Jotai
    React --> I18next
    NextUI --> TailwindCSS
    
    React --> Tauri
    Tauri --> Rust
    Tauri --> TauriPlugins
    
    Vite --> React
    PnPm --> Vite
    Cargo --> Rust
    
    Tauri --> TranslationAPIs
    Tauri --> OCRAPIs
    Tauri --> LLMs
```

**Technology Stack Mapping**

| Component | Technology | Version | Purpose |
|-----------|-----------|---------|---------|
| **Frontend Framework** | React | 18.3.1 | UI rendering and component composition |
| **UI Components** | NextUI | 2.4.8 | Pre-built accessible components |
| **State Management** | Jotai | 2.10.1 | Atomic state with atoms pattern |
| **Backend Framework** | Tauri | 1.6.8 | Native platform integration |
| **Backend Runtime** | Rust | 1.80.0+ | Core application logic |
| **HTTP Client** | `@tauri-apps/api` | 1.6.0 | Frontend-backend IPC |
| **Styling** | Tailwind CSS | 3.4.14 | Utility-first CSS framework |
| **Build Tool** | Vite | 5.4.10 | Frontend bundling and dev server |
| **Package Manager** | pnpm | 9.0.0 | Dependency management |

Sources: [package.json:1-59](), [pnpm-lock.yaml:1-135](), [src-tauri/tauri.conf.json:1-133]()

---

## Application Architecture

Pot Desktop follows a three-tier architecture with clear separation between presentation, business logic, and system integration layers.

**Code Entity & System Map**
```mermaid
graph TB
    subgraph "Window Layer (src-tauri/tauri.conf.json)"
        TranslateWindow["Translate Window<br/>Main translation interface"]
        RecognizeWindow["Recognize Window<br/>OCR results display"]
        ConfigWindow["Config Window<br/>Settings management"]
        UpdaterWindow["Updater Window<br/>Update UI"]
        ScreenshotWindow["Screenshot Window<br/>Region selection"]
        DaemonWindow["Daemon Window<br/>daemon.html<br/>--disable-web-security"]
    end
    
    subgraph "State Layer (src/store/)"
        Atoms["Jotai Atoms<br/>sourceTextAtom<br/>targetLanguageAtom"]
        TauriStore["tauri-plugin-store-api<br/>Persistent config"]
        SQLite["tauri-plugin-sql-api<br/>History DB"]
    end
    
    subgraph "Service Layer"
        BuiltinServices["Built-in Services<br/>22 translate<br/>16 recognize"]
        PluginSystem["Plugin System<br/>.potext packages<br/>invoke_plugin"]
    end
    
    subgraph "System Layer (src-tauri/src/)"
        SystemTray["System Tray<br/>tray.rs"]
        GlobalShortcuts["Global Shortcuts<br/>shortcut.rs"]
        ClipboardMonitor["Clipboard Monitor<br/>clipboard.rs"]
        HTTPServer["HTTP Server<br/>Port 60828"]
    end
    
    TranslateWindow --> Atoms
    ConfigWindow --> TauriStore
    
    TranslateWindow --> BuiltinServices
    TranslateWindow --> PluginSystem
    
    SystemTray --> TranslateWindow
    GlobalShortcuts --> TranslateWindow
    ClipboardMonitor --> TranslateWindow
    HTTPServer --> TranslateWindow
    
    DaemonWindow --> PluginSystem
```

**Core Components**

| Component | Location | Purpose |
|-----------|----------|---------|
| **Main Process** | `src-tauri/src/main.rs` | Application entry point, Tauri setup |
| **Window Definition** | `src-tauri/tauri.conf.json` | Window labels (e.g., `daemon`) and security policies |
| **State Atoms** | `src/store/atoms.ts` | Jotai state definitions for reactive UI |
| **Plugin API** | `package.json` | Dependencies for plugin support (e.g., `tauri-plugin-store-api`) |

Sources: [src-tauri/tauri.conf.json:110-118](), [package.json:14-46](), [src-tauri/tauri.conf.json:13-64]()

---

## Feature Overview

Pot Desktop provides four primary workflows: text translation, screenshot OCR, clipboard monitoring, and external API integration.

| Feature | Input Method | Trigger | Output |
|---------|-------------|---------|--------|
| **Selection Translate** | Text selection + hotkey | Global shortcut | Translation window with parallel results |
| **Input Translate** | Manual text entry | Global shortcut | Translation window |
| **Screenshot OCR** | Screen region selection | Global shortcut | Text extraction display |
| **Screenshot Translate** | Screen region selection | Global shortcut | OCR + translation combined |
| **Clipboard Monitor** | Clipboard change detection | Toggle in UI | Auto-translation on copy |
| **External API** | HTTP request to port 60828 | External application | Programmatic access |

Sources: [README.md:45-56](), [README_EN.md:47-57]()

---

## Service Ecosystem

Pot Desktop integrates with over 40 built-in services and supports unlimited custom services through its JavaScript-based plugin system.

**Service Categories**

| Category | Count | Examples | Plugin Support |
|----------|-------|----------|----------------|
| **Translation** | 22 built-in | OpenAI, Gemini, Ollama, DeepL, Google, Baidu | Yes |
| **Recognition** | 16 built-in | System OCR, Tesseract.js, Baidu, Tencent | Yes |
| **Text-to-Speech** | 1 built-in | Lingva TTS | Yes |
| **Collection** | 2 built-in | Anki, Eudic | Yes |

**Multi-Instance Support**: Version 3.0+ allows multiple instances of the same service with different configurations (e.g., multiple OpenAI instances with different API keys).

Sources: [README.md:77-141](), [README_EN.md:77-140](), [com.pot_app.pot.metainfo.xml:14-38](), [com.pot_app.pot.metainfo.xml:95-99]()

---

## Plugin System Architecture

The plugin system uses `.potext` packages (ZIP archives) containing JavaScript implementations and metadata. As of version 3.x, the application uses a JavaScript-based plugin system.

**Plugin Workflow Diagram**
```mermaid
graph TB
    subgraph "Plugin Structure (.potext)"
        InfoJSON["info.json<br/>Metadata & Config Schema"]
        MainJS["main.js<br/>Implementation Logic"]
    end
    
    subgraph "Installation & Loading"
        Install["Install via Preferences<br/>Service Settings"]
        PluginDir["Storage Directory<br/>$APPCONFIG/plugins/"]
    end
    
    subgraph "Runtime Execution"
        InvokePlugin["invoke_plugin<br/>Rust-to-JS Bridge"]
        UtilsAPI["Plugin Utils<br/>fetch, crypto, storage"]
    end
    
    InfoJSON --> Install
    MainJS --> Install
    Install --> PluginDir
    PluginDir --> InvokePlugin
    InvokePlugin --> UtilsAPI
```

**Plugin Lifecycle**
1. **Installation**: Users install `.potext` files via the "Service Settings" menu.
2. **Storage**: Plugins are extracted to the application configuration directory.
3. **Execution**: The backend uses an `invoke_plugin` mechanism to execute JavaScript logic within the Tauri environment.

Sources: [README.md:144-169](), [README_EN.md:144-169](), [com.pot_app.pot.metainfo.xml:96-98]()

---

## Distribution and Versioning

**Current Version**: 3.0.7 (as of 2025-05-10)

**Update Mechanism**
- **Updater Endpoints**: The application checks for updates via `https://dl.pot-app.com/.../update.json`.
- **Security**: Updates are verified using a Minisign public key.
- **Auto-Update**: Managed via the `tauri.updater` configuration.

**Platform Support**
- **Windows**: Supports x64, x86, and arm64. Provides a specialized build for systems missing WebView2.
- **macOS**: Signed and notarized DMG/App bundles for Intel and Apple Silicon.
- **Linux**: Supports Deb, RPM, AppImage, and Flatpak. Specific dependencies include `libxdo-dev` and `tesseract-ocr`.

Sources: [CHANGELOG:1-11](), [src-tauri/tauri.conf.json:9-12](), [src-tauri/tauri.conf.json:123-131](), [src-tauri/tauri.conf.json:82-97](), [README.md:176-287]()

---

## External API Interface

Pot Desktop exposes a local HTTP API on port `60828` to facilitate integration with external workflow tools like SnipDo, PopClip, or custom scripts.

**API Capabilities**
- **Trigger Actions**: Programmatically trigger selection translation, input translation, or OCR.
- **Manual Data**: Send text directly to the translation window.
- **Screenshot Integration**: Accept file paths for externally captured screenshots to bypass built-in capture limitations (common in Wayland).

Sources: [README.md:290-365](), [README_EN.md:286-361](), [com.pot_app.pot.metainfo.xml:28-29]()

---

