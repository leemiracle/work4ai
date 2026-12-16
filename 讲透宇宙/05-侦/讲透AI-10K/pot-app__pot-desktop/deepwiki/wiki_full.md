# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.node-version](.node-version)
- [CHANGELOG](CHANGELOG)
- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [README_KR.md](README_KR.md)
- [com.pot_app.pot.metainfo.xml](com.pot_app.pot.metainfo.xml)
- [src-tauri/tauri.conf.json](src-tauri/tauri.conf.json)

</details>



This page guides you through installing Pot Desktop on your platform, configuring the application on first run, and understanding the basic workflow patterns. For detailed architecture information, see [Architecture](#3). For advanced translation features, see [Translation System](#4). For OCR functionality, see [OCR and Recognition](#5).

---

## System Requirements

The application has minimal runtime requirements but varies by platform:

| Platform | Minimum Requirements | Notes |
|----------|---------------------|--------|
| **Windows** | WebView2 Runtime | Bundled in most Windows 10/11 installations |
| **macOS** | macOS 10.15+ | Apple Silicon and Intel supported |
| **Linux** | glibc 2.28+, openssl-1.1 | Debian/Ubuntu packages available |

**For manual compilation:**
- Node.js >= 21 [ .node-version:1-1 ]()
- pnpm >= 8.5.0  
- Rust >= 1.80.0

**Sources:** [README.md:418-427](), [README_EN.md:418-425](), [.node-version:1-1]()

---

## Installation by Platform

### Windows Installation

#### Method 1: Winget (Recommended)

```powershell
winget install Pylogmon.pot
```

The package identifier is `Pylogmon.pot` as configured in the WinGet package manager integration [README.md:181-182]().

#### Method 2: Manual Installation

1. Download the appropriate installer from the [GitHub Releases](https://github.com/pot-app/pot-desktop/releases/latest) page:
   - 64-bit systems: `pot_{version}_x64-setup.exe` [README.md:188-188]()
   - 32-bit systems: `pot_{version}_x86-setup.exe` [README.md:189-189]()
   - ARM64 systems: `pot_{version}_arm64-setup.exe` [README.md:190-190]()

2. Execute the installer.

The installer is built using NSIS and configured in [src-tauri/tauri.conf.json:65-104]() with bundle settings including product name `pot` and identifier `com.pot-app.desktop` [src-tauri/tauri.conf.json:10-70]().

#### Troubleshooting: WebView2 Issues

**Symptom:** Application launches but no window appears, tray icon unresponsive.

**Cause:** Missing or disabled `Microsoft.Web.WebView2` runtime [README.md:198-198]().

**Solution:**
1. Install WebView2 from Microsoft's official distribution.
2. For enterprise environments where WebView2 cannot be installed, download the bundled runtime version: `pot_{version}_{arch}_fix_webview2_runtime-setup.exe` [README.md:200-201]().

**Sources:** [README.md:176-203](), [README_EN.md:176-202](), [src-tauri/tauri.conf.json:10-104]()

---

### macOS Installation

#### Method 1: Homebrew (Recommended)

```bash
# Add the Pot tap
brew tap pot-app/homebrew-tap

# Install
brew install --cask pot
```

#### Method 2: Manual Installation

1. Download the DMG installer from [GitHub Releases](https://github.com/pot-app/pot-desktop/releases/latest):
   - Apple Silicon (M1/M2/M3): `pot_{version}_aarch64.dmg` [README.md:214-214]()
   - Intel processors: `pot_{version}_x64.dmg` [README.md:213-213]()

2. Open the DMG file and drag `pot.app` to the Applications folder.

#### Troubleshooting: Gatekeeper and Code Signing

**Symptom:** "pot cannot be opened because the developer cannot be verified."

**Solution:** As of version 3.0.7, macOS builds are officially code-signed to prevent verification issues [CHANGELOG:5-5](). If issues persist, use `xattr -d com.apple.quarantine /Applications/pot.app` [README.md:224-224]().

**Symptom:** Screenshot issues on macOS.
**Fix:** Version 3.0.7 fixed specific macOS screenshot bugs [CHANGELOG:9-9]().

**Sources:** [README.md:204-244](), [README_EN.md:204-243](), [CHANGELOG:1-11]()

---

### Linux Installation

#### Debian/Ubuntu

```bash
# Install with apt
sudo apt-get install ./pot_{version}_amd64.deb
```

**Required dependencies** (declared in build configuration):
- `libxdo-dev`
- `libxcb1`
- `libxrandr2`
- `tesseract-ocr` (for System OCR on Linux) [src-tauri/tauri.conf.json:83-88]()

#### Arch Linux / Manjaro

Available via AUR as `pot-translation` or `pot-translation-bin` [README.md:256-261]().

#### Flatpak

Available as `com.pot_app.pot` on Flathub [README.md:281-282]().

**Sources:** [README.md:245-287](), [README_EN.md:245-282](), [src-tauri/tauri.conf.json:82-97]()

---

## Manual Compilation

For development or custom builds:

```bash
# Clone repository
git clone https://github.com/pot-app/pot-desktop.git
cd pot-desktop

# Install JavaScript dependencies
pnpm install

# Build/Dev commands (defined in tauri.conf.json)
pnpm dev   # beforeDevCommand: pnpm dev
pnpm build # beforeBuildCommand: pnpm build
```

The build process uses Vite (dev server at `localhost:1420`) and outputs to `../dist` [src-tauri/tauri.conf.json:3-6]().

**Sources:** [src-tauri/tauri.conf.json:1-8]()

---

## First Launch Configuration

### Initial Window and Permissions

On first launch, Pot Desktop initializes the system tray and loads the background daemon.

```mermaid
graph TD
    Launch["First Launch<br/>pot executable"]
    CheckPerms["Permission Check"]
    
    WindowsPerms["Windows:<br/>No special permissions"]
    MacOSPerms["macOS:<br/>Accessibility & Screen Recording"]
    LinuxPerms["Linux:<br/>X11/Wayland dependencies"]
    
    CreateTray["Create System Tray Icon<br/>src-tauri/tauri.conf.json"]
    LoadDaemon["Load Daemon Window<br/>label: 'daemon'"]
    
    Launch --> CheckPerms
    CheckPerms --> WindowsPerms
    CheckPerms --> MacOSPerms
    CheckPerms --> LinuxPerms
    
    WindowsPerms --> CreateTray
    MacOSPerms --> CreateTray
    LinuxPerms --> CreateTray
    
    CreateTray --> LoadDaemon
```

The **Daemon** window is the only window predefined in the Tauri configuration; it runs `daemon.html` and is invisible by default [src-tauri/tauri.conf.json:110-117]().

**Sources:** [src-tauri/tauri.conf.json:110-122]()

---

## Basic Workflow Overview

Pot Desktop provides several primary interaction modes:

```mermaid
graph LR
    subgraph "Input Methods (Natural Language Space)"
        Selection["Selection Translate"]
        Input["Input Translate"]
        Clipboard["Clipboard Monitor"]
        OCR["Screenshot OCR"]
    end
    
    subgraph "Code Entities (Code Entity Space)"
        TWindow["Window: 'translate'"]
        RWindow["Window: 'recognize'"]
        DWindow["Window: 'daemon'"]
        Tray["SystemTray"]
    end
    
    Selection --> TWindow
    Input --> TWindow
    Clipboard --> DWindow
    OCR --> RWindow
    
    Tray --> TWindow
    Tray --> RWindow
```

### Workflow 1: Selection Translation
Select text and press the hotkey. The software captures the selection and opens the translation window [README.md:47-50]().

### Workflow 2: Input Translation
Press the hotkey to call up the translation window, type text, and press Enter [README.md:49-50]().

### Workflow 3: Clipboard Monitoring
Enable via the icon in the translation panel. Any text copied to the clipboard will be automatically translated [README.md:52-55]().

### Workflow 4: Screenshot OCR/Translate
Press the hotkey, select an area, and the software performs OCR (using engines like `Windows.Media.OCR` or `Apple Vision`) and optionally translates the result [README.md:52-55](), [README_EN.md:109-112]().

**Sources:** [README.md:45-56](), [README_EN.md:45-57](), [src-tauri/tauri.conf.json:110-122]()

---

## Core Application Components

### Window Architecture

| Window Label | URL | Role | Config |
|--------------|-----|------|--------|
| `daemon` | `daemon.html` | Background process, event handling | [src-tauri/tauri.conf.json:113-115]() |
| `translate` | (Dynamic) | Main translation interface | Runtime Generated |
| `recognize` | (Dynamic) | OCR result and image display | Runtime Generated |

The application uses a strict Content Security Policy (CSP) allowing `asset:` protocols for local files and `https:` for external services [src-tauri/tauri.conf.json:107-108]().

### Service System

Pot supports parallel execution across multiple service types:
- **Translation:** OpenAI, Gemini, DeepL, etc. [README_EN.md:81-103]()
- **OCR:** System OCR, Baidu, Tencent, etc. [README_EN.md:107-123]()
- **TTS:** Lingva [README_EN.md:127-129]()
- **Collection:** Anki, Eudic [README_EN.md:133-138]()

### Update System
The application includes an auto-updater configured with public key `dW50cnVzdGVk...` and endpoints pointing to GitHub releases [src-tauri/tauri.conf.json:123-131]().

**Sources:** [src-tauri/tauri.conf.json:107-131](), [README_EN.md:81-140]()

---

## External Integration

Pot Desktop listens on a local port for external calls, allowing integration with other productivity tools:

| Tool | Platform | Integration Method |
|------|----------|--------------------|
| **PopClip** | macOS | Extension |
| **SnipDo** | Windows | Extension |
| **Raycast** | macOS | Extension |

**Sources:** [README.md:289-365](), [README_EN.md:286-360]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG](CHANGELOG)
- [com.pot_app.pot.metainfo.xml](com.pot_app.pot.metainfo.xml)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [src-tauri/Cargo.lock](src-tauri/Cargo.lock)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)
- [src-tauri/src/config.rs](src-tauri/src/config.rs)
- [src-tauri/src/main.rs](src-tauri/src/main.rs)
- [src-tauri/src/window.rs](src-tauri/src/window.rs)
- [src-tauri/tauri.conf.json](src-tauri/tauri.conf.json)

</details>



This document explains the high-level architecture of Pot Desktop, including the framework design, component separation, core modules, and data flow patterns. For specific subsystem details, see [Tauri Configuration](#3.1), [Rust Backend Core](#3.2), [Frontend Architecture](#3.3), and [Window System](#3.4).

## Framework Foundation

Pot Desktop is built on the Tauri framework version 1.8, which implements a hybrid architecture combining a lightweight Rust backend with a web-based frontend. This design provides native OS integration while maintaining cross-platform compatibility across Windows, macOS, and Linux.

### Tauri Architecture Pattern

```mermaid
graph TB
    subgraph "Process Architecture"
        MainProcess["Main Process (Rust)<br/>src-tauri/src/main.rs"]
        WebView["WebView Process<br/>Chromium/WebKit"]
    end
    
    subgraph "Frontend Layer"
        React["React Application<br/>src/"]
        Components["UI Components<br/>NextUI + Tailwind"]
        StateManagement["State Management<br/>Jotai atoms"]
    end
    
    subgraph "IPC Bridge"
        Commands["Tauri Commands<br/>src-tauri/src/cmd.rs"]
        Events["Event System<br/>emit/listen"]
        InvokeAPI["invoke() API<br/>@tauri-apps/api"]
    end
    
    subgraph "Backend Core"
        AppHandle["APP: OnceCell<AppHandle><br/>src-tauri/src/main.rs:39"]
        ConfigStore["StoreWrapper<br/>src-tauri/src/config.rs:9"]
        WindowMgr["Window Management<br/>src-tauri/src/window.rs"]
    end
    
    React --> Components
    Components --> StateManagement
    StateManagement --> InvokeAPI
    InvokeAPI --> Commands
    Commands --> AppHandle
    AppHandle --> ConfigStore
    AppHandle --> WindowMgr
    Events --> React
    WebView --> React
    MainProcess --> WebView
    MainProcess --> Commands
```

**Sources:** [src-tauri/src/main.rs:1-161](), [src-tauri/tauri.conf.json:1-133](), [package.json:1-59]()

The architecture uses a single main process that spawns WebView instances for each window. Communication occurs through Tauri's IPC layer using the `invoke()` API from frontend to backend and event emission from backend to frontend.

## Core Application Structure

### Entry Point and Initialization

The application initialization follows a specific bootstrap sequence defined in [src-tauri/src/main.rs:44-161]():

```mermaid
graph TB
    Start["Application Start"] --> PluginInit["Plugin Registration<br/>tauri_plugin_single_instance::init<br/>tauri_plugin_log::Builder<br/>tauri_plugin_autostart::init<br/>tauri_plugin_sql<br/>tauri_plugin_store<br/>tauri_plugin_fs_watch"]
    
    PluginInit --> SystemTray["System Tray Setup<br/>tauri::SystemTray::new()"]
    
    SystemTray --> Setup["setup() Callback"]
    
    Setup --> MacOSCheck{"Target OS?"}
    MacOSCheck -->|macOS| MacOSSetup["set_activation_policy(Accessory)<br/>macos_accessibility_client::application_is_trusted"]
    MacOSCheck -->|Other| GlobalInit
    MacOSSetup --> GlobalInit
    
    GlobalInit["Global Initialization<br/>APP.get_or_init(app.handle)"]
    
    GlobalInit --> ConfigInit["init_config(app)<br/>src-tauri/src/config.rs:11"]
    
    ConfigInit --> FirstRunCheck{"is_first_run()?"}
    FirstRunCheck -->|Yes| ConfigWindow["config_window()<br/>src-tauri/src/window.rs:116"]
    FirstRunCheck -->|No| StateSetup
    ConfigWindow --> StateSetup
    
    StateSetup["State Setup<br/>app.manage(StringWrapper)<br/>app.manage(ClipboardMonitorEnableWrapper)"]
    
    StateSetup --> TrayUpdate["update_tray()"]
    TrayUpdate --> ServerStart["start_server()<br/>HTTP on port 60828"]
    ServerStart --> HotkeyReg["register_shortcut('all')"]
    HotkeyReg --> ProxyCheck{"proxy_enable?"}
    ProxyCheck -->|Yes| SetProxy["set_proxy()"]
    ProxyCheck -->|No| UpdateCheck
    SetProxy --> UpdateCheck
    UpdateCheck["check_update()"] --> LangDetect{"translate_detect_engine == 'local'?"}
    LangDetect -->|Yes| InitLangDetect["init_lang_detect()"]
    LangDetect -->|No| ClipboardStart
    InitLangDetect --> ClipboardStart
    ClipboardStart["start_clipboard_monitor()"] --> InvokeHandler["Register Tauri Commands<br/>tauri::generate_handler!"]
    InvokeHandler --> EventHandler["on_system_tray_event(tray_event_handler)"]
    EventHandler --> BuildRun["build() and run()"]
```

**Sources:** [src-tauri/src/main.rs:44-161](), [src-tauri/src/config.rs:11-27](), [src-tauri/src/window.rs:116-123]()

### Global State Management

The backend uses two primary global state patterns:

1. **Global AppHandle:** Stored in `APP: OnceCell<tauri::AppHandle>` at [src-tauri/src/main.rs:39](), initialized at [src-tauri/src/main.rs:77](). This provides access to the Tauri app context from any Rust module.

2. **Managed State:** Using Tauri's `manage()` API for:
   - `StringWrapper(Mutex<String>)` at [src-tauri/src/main.rs:42]() - stores text to be translated.
   - `StoreWrapper(Mutex<Store<Wry>>)` at [src-tauri/src/config.rs:9]() - persistent configuration store.
   - `ClipboardMonitorEnableWrapper` at [src-tauri/src/main.rs:124-126]() - clipboard monitoring state.

### Module Organization

```mermaid
graph LR
    subgraph "Rust Backend Modules"
        main["main.rs<br/>Entry Point"]
        backup["backup.rs<br/>Backup System"]
        clipboard["clipboard.rs<br/>Clipboard Monitor"]
        cmd["cmd.rs<br/>Tauri Commands"]
        config["config.rs<br/>Configuration"]
        error["error.rs<br/>Error Types"]
        hotkey["hotkey.rs<br/>Global Shortcuts"]
        lang_detect["lang_detect.rs<br/>Language Detection"]
        screenshot["screenshot.rs<br/>Screenshot Capture"]
        server["server.rs<br/>HTTP Server"]
        system_ocr["system_ocr.rs<br/>System OCR"]
        tray["tray.rs<br/>System Tray"]
        updater["updater.rs<br/>Update Check"]
        window["window.rs<br/>Window Management"]
    end
    
    main --> backup
    main --> clipboard
    main --> cmd
    main --> config
    main --> hotkey
    main --> lang_detect
    main --> screenshot
    main --> server
    main --> system_ocr
    main --> tray
    main --> updater
    main --> window
```

**Sources:** [src-tauri/src/main.rs:4-16]()

Each module provides a focused set of functionality exposed through either Tauri commands (in `cmd.rs`) or internal APIs used by other modules.

## Frontend Architecture Overview

The frontend is a React 18 application using modern libraries and patterns:

### Technology Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| Framework | React 18.3.1 | Component rendering |
| UI Library | NextUI 2.4.8 | Pre-built components |
| Styling | Tailwind CSS 3.4.14 | Utility-first CSS |
| State Management | Jotai 2.10.1 | Atomic state management |
| Routing | React Router DOM 6.27.0 | Multi-window routing |
| Build Tool | Vite 5.4.10 | Fast development builds |
| IPC | @tauri-apps/api 1.6.0 | Backend communication |

**Sources:** [package.json:14-46]()

### Frontend Entry Points

The application has multiple HTML entry points corresponding to different window types:

```mermaid
graph TB
    subgraph "HTML Entry Points"
        index["index.html<br/>Translate + Recognize + Config + Updater"]
        daemon["daemon.html<br/>Background Worker Window"]
        screenshot["screenshot.html<br/>Screenshot Overlay"]
    end
    
    subgraph "Window Types"
        translate["Translate Window<br/>label: 'translate'"]
        recognize["Recognize Window<br/>label: 'recognize'"]
        config["Config Window<br/>label: 'config'"]
        updater["Updater Window<br/>label: 'updater'"]
        daemonWin["Daemon Window<br/>label: 'daemon'<br/>--disable-web-security"]
        screenshotWin["Screenshot Window<br/>label: 'screenshot'"]
    end
    
    index --> translate
    index --> recognize
    index --> config
    index --> updater
    daemon --> daemonWin
    screenshot --> screenshotWin
```

**Sources:** [src-tauri/tauri.conf.json:110-118](), [src-tauri/src/window.rs:17-35](), [src-tauri/src/window.rs:61-114]()

## Inter-Process Communication

### Command Registration

Tauri commands are registered in [src-tauri/src/main.rs:130-151]() and implemented across various modules:

```mermaid
graph LR
    subgraph "Frontend Invocations"
        InvokeCall["invoke('command_name', args)"]
    end
    
    subgraph "Registered Commands"
        reload_store["reload_store"]
        get_text["get_text"]
        cut_image["cut_image"]
        get_base64["get_base64"]
        copy_img["copy_img"]
        system_ocr["system_ocr"]
        set_proxy["set_proxy"]
        unset_proxy["unset_proxy"]
        run_binary["run_binary"]
        open_devtools["open_devtools"]
        register_shortcut["register_shortcut_by_frontend"]
        update_tray["update_tray"]
        updater_window["updater_window"]
        screenshot["screenshot"]
        lang_detect["lang_detect"]
        webdav["webdav"]
        local["local"]
        install_plugin["install_plugin"]
        font_list["font_list"]
        aliyun["aliyun"]
    end
    
    InvokeCall --> reload_store
    InvokeCall --> get_text
    InvokeCall --> cut_image
    InvokeCall --> get_base64
    InvokeCall --> copy_img
    InvokeCall --> system_ocr
    InvokeCall --> set_proxy
    InvokeCall --> unset_proxy
    InvokeCall --> run_binary
    InvokeCall --> open_devtools
    InvokeCall --> register_shortcut
    InvokeCall --> update_tray
    InvokeCall --> updater_window
    InvokeCall --> screenshot
    InvokeCall --> lang_detect
    InvokeCall --> webdav
    InvokeCall --> local
    InvokeCall --> install_plugin
    InvokeCall --> font_list
    InvokeCall --> aliyun
```

**Sources:** [src-tauri/src/main.rs:130-151]()

### Event System

Events flow from backend to frontend using Tauri's event system:

| Event Name | Source | Purpose | Target Window |
|------------|--------|---------|---------------|
| `new_text` | [src-tauri/src/window.rs:238]() | Trigger translation | Translate window |
| `new_text` | [src-tauri/src/window.rs:259]() | Input translate mode | Translate window |
| `new_text` | [src-tauri/src/window.rs:268]() | Text translate | Translate window |
| `new_text` | [src-tauri/src/window.rs:280]() | Image translate mode | Translate window |
| `new_image` | [src-tauri/src/window.rs:286]() | OCR result ready | Recognize window |
| `new_image` | [src-tauri/src/window.rs:312]() | OCR image ready | Recognize window |
| `success` | [src-tauri/src/window.rs:362-365]() | Screenshot captured | Screenshot window |
| `reload_plugin_list` | Config changes | Reload plugin registry | All windows |

**Sources:** [src-tauri/src/window.rs:226-401]()

## Configuration System

### Persistent Storage

Configuration uses `tauri-plugin-store` with JSON file storage:

```mermaid
graph TB
    subgraph "Configuration Flow"
        ConfigDir["config_dir()<br/>~/.config/pot/"]
        ConfigFile["config.json<br/>$CONFIG/com.pot-app.desktop/config.json"]
        
        Init["init_config(app)<br/>src-tauri/src/config.rs:11"]
        StoreBuilder["StoreBuilder::new(handle, path)"]
        Load["store.load()"]
        Manage["app.manage(StoreWrapper)"]
        
        GetAPI["get(key) -> Option<Value><br/>src-tauri/src/config.rs:168"]
        SetAPI["set(key, value)<br/>src-tauri/src/config.rs:177"]
        
        StoreAccess["state.0.lock().unwrap()"]
    end
    
    Init --> ConfigDir
    ConfigDir --> ConfigFile
    ConfigFile --> StoreBuilder
    StoreBuilder --> Load
    Load --> Manage
    
    GetAPI --> StoreAccess
    SetAPI --> StoreAccess
    StoreAccess --> ConfigFile
```

**Sources:** [src-tauri/src/config.rs:11-27](), [src-tauri/src/config.rs:168-182]()

### Configuration Keys

The configuration system stores various application settings as key-value pairs. Service lists use arrays of strings with instance identifiers:

- `translate_service_list`: Array of translation service instances (e.g., `["openai@instance1", "deepl@default"]`).
- `recognize_service_list`: Array of OCR service instances.
- `tts_service_list`: Array of TTS service instances.
- `collection_service_list`: Array of vocabulary collection service instances.
- Plugin configurations stored per service type with instance keys.

**Sources:** [src-tauri/src/config.rs:53-138]()

## Window Management Architecture

### Window Creation Pattern

Windows are created dynamically based on mouse position and monitor detection:

```mermaid
graph TB
    CreateWindow["Window Creation Request"]
    
    CreateWindow --> GetMousePos["Mouse::get_mouse_position()<br/>src-tauri/src/window.rs:64"]
    
    GetMousePos --> GetMonitor["get_current_monitor(x, y)<br/>src-tauri/src/window.rs:38"]
    
    GetMonitor --> CheckExisting{"Window exists?"}
    
    CheckExisting -->|Yes| FocusWindow["window.set_focus()<br/>src-tauri/src/window.rs:78"]
    CheckExisting -->|No| BuildNew["build_window(label, title)<br/>src-tauri/src/window.rs:61"]
    
    BuildNew --> SetMonitor["Set window to current monitor<br/>position.x, position.y"]
    
    SetMonitor --> PlatformCheck{"Platform?"}
    
    PlatformCheck -->|macOS| MacOSStyle["TitleBarStyle::Overlay<br/>hidden_title(true)<br/>src-tauri/src/window.rs:97"]
    PlatformCheck -->|Windows/Linux| OtherStyle["transparent(true)<br/>decorations(false)<br/>src-tauri/src/window.rs:102"]
    
    MacOSStyle --> BuildWindow["WindowBuilder.build()"]
    OtherStyle --> BuildWindow
    
    BuildWindow --> ShadowCheck{"Platform != Linux?"}
    ShadowCheck -->|Yes| AddShadow["set_shadow(window, true)<br/>src-tauri/src/window.rs:108"]
    ShadowCheck -->|No| Return
    AddShadow --> Return["Return (Window, existed)"]
```

**Sources:** [src-tauri/src/window.rs:61-114](), [src-tauri/src/window.rs:38-58]()

### Daemon Window Pattern

A special daemon window runs with `--disable-web-security` for plugin isolation:

- Pre-defined in [src-tauri/tauri.conf.json:111-117]().
- Lazy creation at [src-tauri/src/window.rs:17-35]().
- Used for monitor detection and plugin execution.
- Never visible to user.

**Sources:** [src-tauri/tauri.conf.json:111-117](), [src-tauri/src/window.rs:17-35]()

## Service Architecture

### Built-in Services

The application includes built-in services compiled into the binary:

| Service Type | Count | Examples |
|-------------|-------|----------|
| Translation | 22 | `openai`, `deepl`, `google`, `baidu`, `ollama` |
| Recognition | 15 | `system`, `tesseract`, `baidu_ocr`, `tencent_ocr` |
| TTS | 1 | `lingva_tts` |
| Collection | 2 | `anki`, `eudic` |

**Sources:** [src-tauri/src/config.rs:54-95]()

### Plugin System Integration

Plugins extend built-in services using `.potext` packages stored in categorized directories:

```
~/.config/pot/plugins/
├── translate/
│   ├── plugin<hash>/
│   │   ├── info.json
│   │   └── index.js or binary
├── recognize/
│   └── plugin<hash>/
├── tts/
│   └── plugin<hash>/
└── collection/
    └── plugin<hash>/
```

Plugin discovery occurs at [src-tauri/src/config.rs:140-166]() via `get_plugin_list()`.

**Sources:** [src-tauri/src/config.rs:140-166]()

## External Integration Points

### HTTP Server

An HTTP server runs on port 60828 for external application integration:

```mermaid
graph LR
    ExternalApp["External Application"]
    
    ExternalApp -->|"POST /"| TranslateText["Translate Text"]
    ExternalApp -->|"GET /config"| OpenConfig["Open Settings"]
    ExternalApp -->|"GET /selection_translate"| SelectionTranslate["Selection Translate"]
    ExternalApp -->|"GET /input_translate"| InputTranslate["Input Translate"]
    ExternalApp -->|"GET /ocr_recognize"| OCRRecognize["OCR Recognize"]
    ExternalApp -->|"GET /ocr_translate"| OCRTranslate["OCR Translate"]
    
    TranslateText --> TextTranslateFunc["text_translate()<br/>src-tauri/src/window.rs:262"]
    SelectionTranslate --> SelectionTranslateFunc["selection_translate()<br/>src-tauri/src/window.rs:226"]
    InputTranslate --> InputTranslateFunc["input_translate()<br/>src-tauri/src/window.rs:241"]
    OCRRecognize --> OCRRecognizeFunc["ocr_recognize()<br/>src-tauri/src/window.rs:335"]
    OCRTranslate --> OCRTranslateFunc["ocr_translate()<br/>src-tauri/src/window.rs:368"]
```

**Sources:** [src-tauri/src/window.rs:226-401](), [src-tauri/src/main.rs:91]()

### System Integration

Platform-specific integrations:

- **System Tray:** Defined at [src-tauri/tauri.conf.json:119-122](), implemented in `tray.rs`.
- **Global Shortcuts:** Registered via `global-shortcut-all` feature in [src-tauri/Cargo.toml:17]().
- **Clipboard:** Monitored using `arboard` crate [src-tauri/Cargo.toml:34]().
- **Screenshots:** Platform-specific implementations using `screenshots` crate [src-tauri/Cargo.toml:32]().

**Sources:** [src-tauri/Cargo.toml:17-42](), [src-tauri/tauri.conf.json:119-122]()

## Security Architecture

### Content Security Policy

CSP configured in [src-tauri/tauri.conf.json:107-108]():

```
default-src * data: ;
img-src * 'self' asset: https: data: ;
style-src * 'unsafe-inline';
worker-src 'self' blob: ;
script-src * 'unsafe-eval';
```

This policy allows plugin execution and external service calls while maintaining script evaluation capability.

### API Allowlist

The Tauri allowlist at [src-tauri/tauri.conf.json:14-63]() explicitly enables required APIs:

- `shell.all`: Plugin binary execution.
- `http.all`: External API calls with full scope.
- `fs.all`: File system access scoped to `$APPCONFIG` and `$APPCACHE`.
- `clipboard.all`: Text and image clipboard operations.
- `globalShortcut.all`: System-wide hotkey registration.
- `window.all`: Window manipulation.

**Sources:** [src-tauri/tauri.conf.json:14-63](), [src-tauri/tauri.conf.json:106-108]()

## Build Configuration

### Dependency Management

The application uses multiple package managers:

| Layer | Package Manager | Lock File |
|-------|----------------|-----------|
| Rust Backend | Cargo | [src-tauri/Cargo.lock]() |
| Frontend | pnpm | [pnpm-lock.yaml]() |

### Tauri Build Settings

Key build configurations from [src-tauri/tauri.conf.json:2-12]():

- **Dev server:** Vite on `http://localhost:1420`.
- **Dev command:** `pnpm dev`.
- **Build command:** `pnpm build`.
- **Output directory:** `../dist`.
- **Product name:** `pot`.
- **Bundle identifier:** `com.pot-app.desktop`.

**Sources:** [src-tauri/tauri.conf.json:2-12](), [package.json:6-8]()

### Platform-Specific Dependencies

Conditional dependencies based on target OS from [src-tauri/Cargo.toml:44-53]():

- **macOS:** `macos-accessibility-client`, `window-shadows`.
- **Windows:** `windows` crate with Media.OCR features, `window-shadows`.
- **Linux:** X11 related libraries (`libxdo-dev`, `libxcb1`, etc.) defined in bundle settings.

**Sources:** [src-tauri/Cargo.toml:44-53](), [src-tauri/tauri.conf.json:82-97]()

---

# Page: Tauri Configuration

# Tauri Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG](CHANGELOG)
- [com.pot_app.pot.metainfo.xml](com.pot_app.pot.metainfo.xml)
- [src-tauri/icons/icon_mac.ico](src-tauri/icons/icon_mac.ico)
- [src-tauri/tauri.conf.json](src-tauri/tauri.conf.json)
- [src-tauri/tauri.linux.conf.json](src-tauri/tauri.linux.conf.json)
- [src-tauri/tauri.windows.conf.json](src-tauri/tauri.windows.conf.json)
- [src-tauri/webview.arm64.json](src-tauri/webview.arm64.json)
- [src-tauri/webview.x64.json](src-tauri/webview.x64.json)
- [src-tauri/webview.x86.json](src-tauri/webview.x86.json)
- [updater/updater-for-fix-runtime.mjs](updater/updater-for-fix-runtime.mjs)

</details>



This document details the Tauri configuration system used in Pot Desktop. Tauri is a framework for building lightweight, secure desktop applications using web technologies with a Rust backend. The configuration defines permissions, bundling, windows, system tray integration, and update mechanisms for the application.

## Configuration File Overview

The Tauri configuration is defined in `src-tauri/tauri.conf.json`. This file is the central control point for configuring how the Tauri application behaves, what permissions it has, and how it's packaged. Additionally, platform-specific overrides are provided in files like `src-tauri/tauri.windows.conf.json` and `src-tauri/tauri.linux.conf.json`.

```mermaid
flowchart LR
    subgraph "Tauri Configuration Components"
        TauriConfig["tauri.conf.json"] --> Build["build"]
        TauriConfig --> Package["package"]
        TauriConfig --> Tauri["tauri"]
        
        Tauri --> Allowlist["allowlist\n(permissions)"]
        Tauri --> Bundle["bundle\n(packaging)"]
        Tauri --> Security["security\n(CSP policies)"]
        Tauri --> Windows["windows\n(window definitions)"]
        Tauri --> SystemTray["systemTray\n(tray icon)"]
        Tauri --> Updater["updater\n(auto-updates)"]
    end
```

Sources: [src-tauri/tauri.conf.json:1-133]()

## Build and Package Settings

The build and package sections define how the application is built and basic information about the application.

### Build Configuration

The build configuration defines commands to run before development and production builds, as well as paths for the web assets.

| Setting | Value | Description |
|---------|-------|-------------|
| `beforeDevCommand` | `pnpm dev` | Command to run before starting development mode |
| `beforeBuildCommand` | `pnpm build` | Command to run before production build |
| `devPath` | `http://localhost:1420` | Development server URL |
| `distDir` | `../dist` | Output directory for built web assets |
| `withGlobalTauri` | `false` | Whether to expose Tauri API globally |

### Package Information

| Setting | Value | Description |
|---------|-------|-------------|
| `productName` | `pot` | Product name used for executables and packages |
| `version` | `3.0.7` | Current application version |

Sources: [src-tauri/tauri.conf.json:2-12]()

## Permissions System (Allowlist)

Tauri implements a security-focused permissions model where API access is explicitly granted through the allowlist. Pot Desktop uses a broad set of permissions to enable its cross-platform functionality.

```mermaid
flowchart TD
    subgraph "Pot Desktop Permission Model"
        Allowlist["allowlist"]
        
        Allowlist --> Shell["shell\n(command execution)"]
        Allowlist --> Path["path\n(filesystem paths)"]
        Allowlist --> Window["window\n(window controls)"]
        Allowlist --> Clipboard["clipboard\n(text access)"]
        Allowlist --> GlobalShortcut["globalShortcut\n(keyboard shortcuts)"]
        Allowlist --> Notification["notification\n(system notifications)"]
        Allowlist --> HTTP["http\n(network requests)"]
        Allowlist --> OS["os\n(system information)"]
        Allowlist --> Protocol["protocol\n(custom protocols)"]
        Allowlist --> FS["fs\n(file system)"]
        Allowlist --> Dialog["dialog\n(file dialogs)"]
        
        FS --> FSScopes["Scopes:\n$APPCONFIG/**\n$APPCACHE/**"]
        HTTP --> HTTPScopes["Scopes:\nhttp://**\nhttps://**"]
        Protocol --> ProtocolScopes["Scopes:\n$CACHE/**\n$CONFIG/**"]
    end
```

Key permissions include:

- **Shell**: Provides access to execute system commands [src-tauri/tauri.conf.json:16-19]().
- **Clipboard**: Provides access to system clipboard for translation functionality [src-tauri/tauri.conf.json:26-28]().
- **GlobalShortcut**: Allows registration of global keyboard shortcuts [src-tauri/tauri.conf.json:29-31]().
- **HTTP**: Permits network requests to translation and OCR services, scoped to `http://**` and `https://**` [src-tauri/tauri.conf.json:35-42]().
- **FS**: File system access for storing configuration and cache, restricted to `$APPCONFIG` and `$APPCACHE` [src-tauri/tauri.conf.json:53-59]().
- **Protocol**: Enables the `asset` protocol for loading local resources from `$CACHE` and `$CONFIG` [src-tauri/tauri.conf.json:46-52]().

Sources: [src-tauri/tauri.conf.json:14-64]()

## Bundle Configuration

The bundle section defines how the application is packaged for distribution.

### Platform Specifics
- **Linux**: Depends on `libxdo-dev`, `libxcb1`, `libxrandr2`, and `tesseract-ocr` [src-tauri/tauri.conf.json:82-97]().
- **Windows**: Supports `fixedRuntime` for WebView2, allowing the application to bundle a specific version of the WebView2 runtime (e.g., version `109.0.1518.78`) for x64, x86, and arm64 architectures [src-tauri/webview.x64.json:12-15](), [src-tauri/webview.x86.json:12-15](), [src-tauri/webview.arm64.json:12-15]().
- **macOS**: Configured for app signing [CHANGELOG:5]().

### Metadata
- **Identifier**: `com.pot-app.desktop` [src-tauri/tauri.conf.json:70]().
- **License**: GPLv3 [src-tauri/tauri.conf.json:68]().

Sources: [src-tauri/tauri.conf.json:65-105](), [src-tauri/webview.x64.json:7-28](), [src-tauri/tauri.windows.conf.json:7-24]()

## Security Policy

The security section defines the Content Security Policy (CSP) for both development and production environments.

```json
"csp": "default-src * data: ; img-src * 'self' asset: https: data: ; style-src * 'unsafe-inline'; worker-src 'self' blob: ; script-src * 'unsafe-eval';"
```

This CSP allows:
- **img-src**: Images from any origin, `asset:` protocol, and `data:` URIs [src-tauri/tauri.conf.json:107]().
- **script-src**: Scripts from any origin with `unsafe-eval` for dynamic code evaluation [src-tauri/tauri.conf.json:107]().
- **worker-src**: Web workers from `self` and `blob:` URIs [src-tauri/tauri.conf.json:107]().

Sources: [src-tauri/tauri.conf.json:106-109]()

## Window Configuration

Pot Desktop utilizes a multi-window architecture, but only the background `daemon` window is defined statically in the configuration.

| Label | Title | URL | Visibility | Additional Args |
|-------|-------|-----|------------|-----------------|
| `daemon` | Daemon | `daemon.html` | `false` | `--disable-web-security` |

The `daemon` window acts as a background process for handling events and core logic without a visible UI [src-tauri/tauri.conf.json:110-118]().

Sources: [src-tauri/tauri.conf.json:110-118]()

## System Tray Integration

The system tray provides the primary interaction point when windows are closed.

- **Icon Path**: `icons/icon.png` (standard) or `icons/icon.ico` (Windows) [src-tauri/tauri.conf.json:120](), [src-tauri/tauri.windows.conf.json:4]().
- **Icon as Template**: Enabled (`true`) to support macOS theme-aware icons [src-tauri/tauri.conf.json:121]().

Sources: [src-tauri/tauri.conf.json:119-122](), [src-tauri/tauri.windows.conf.json:3-6]()

## Update System

Pot Desktop uses the Tauri updater for automated releases.

```mermaid
flowchart TD
    subgraph "Update Infrastructure"
        Updater["updater"] --> Active["active: true"]
        Updater --> Dialog["dialog: false (custom UI)"]
        Updater --> Endpoints["endpoints"]
        
        Endpoints --> CDN["https://dl.pot-app.com/.../update.json"]
        Endpoints --> GitHub["https://github.com/.../update.json"]
        
        Updater --> Key["pubkey: 5AE41A3CB39C433A..."]
    end
```

For the `fixedRuntime` versions on Windows, a separate manifest `update-fix-runtime.json` is used [src-tauri/webview.x64.json:33](). The update metadata is generated via `updater/updater-for-fix-runtime.mjs` [updater/updater-for-fix-runtime.mjs:20-32]().

Sources: [src-tauri/tauri.conf.json:123-131](), [src-tauri/webview.x64.json:29-37](), [updater/updater-for-fix-runtime.mjs:1-33]()

## Configuration to Code Mapping

The following diagram bridges the configuration keys to the functional areas of the codebase.

```mermaid
flowchart TD
    subgraph "tauri.conf.json"
        AllowlistKey["tauri.allowlist"]
        BundleKey["tauri.bundle"]
        WindowsKey["tauri.windows"]
        UpdaterKey["tauri.updater"]
    end

    subgraph "Application Logic"
        FS_API["FS / Path API"]
        OCR_System["OCR & Tesseract"]
        Daemon_Logic["daemon.html / Background Services"]
        Update_Check["Updater Module"]
    end

    AllowlistKey -- "defines scopes for" --> FS_API
    BundleKey -- "specifies deps for" --> OCR_System
    WindowsKey -- "initializes" --> Daemon_Logic
    UpdaterKey -- "configures" --> Update_Check
```

Sources: [src-tauri/tauri.conf.json:1-133](), [com.pot_app.pot.metainfo.xml:19-38]()

---

# Page: Rust Backend Core

# Rust Backend Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/Cargo.lock](src-tauri/Cargo.lock)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)
- [src-tauri/build.rs](src-tauri/build.rs)
- [src-tauri/src/cmd.rs](src-tauri/src/cmd.rs)
- [src-tauri/src/config.rs](src-tauri/src/config.rs)
- [src-tauri/src/main.rs](src-tauri/src/main.rs)
- [src-tauri/src/window.rs](src-tauri/src/window.rs)
- [src/App.jsx](src/App.jsx)
- [src/window/Config/pages/General/index.jsx](src/window/Config/pages/General/index.jsx)

</details>



The Rust backend core forms the foundational layer of Pot Desktop, implementing the application lifecycle, state management, plugin system initialization, and IPC command handling. This page covers the core Rust modules that power the backend, including the main entry point, global state patterns, configuration management, and Tauri plugin architecture.

For window-specific functionality, see [Window System](#3.4). For frontend architecture and React components, see [Frontend Architecture](#3.3). For Tauri configuration details, see [Tauri Configuration](#3.1).

---

## Application Entry Point and Module Structure

The application entry point is defined in [src-tauri/src/main.rs]() which orchestrates the initialization of all backend subsystems. The file begins with conditional compilation attributes and module declarations:

```rust
#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

mod backup;
mod clipboard;
mod cmd;
mod config;
mod error;
mod hotkey;
mod lang_detect;
mod screenshot;
mod server;
mod system_ocr;
mod tray;
mod updater;
mod window;
```

**Module Organization:**

| Module | Purpose | Key Functionality |
|--------|---------|-------------------|
| `backup` | Backup/restore system | WebDAV, Aliyun, local file backups |
| `clipboard` | Clipboard monitoring | Auto-translate on clipboard changes |
| `cmd` | Tauri command handlers | Frontend-to-backend IPC commands |
| `config` | Configuration management | `tauri-plugin-store` integration |
| `error` | Error handling | Custom error types with `thiserror` |
| `hotkey` | Global shortcuts | Registration and event handling |
| `lang_detect` | Language detection | Local Rust-based detection using `lingua` |
| `screenshot` | Screenshot capture | Platform-specific implementations |
| `server` | HTTP server | Port 60828 for external integrations |
| `system_ocr` | System OCR | Native OCR (Windows OCR, macOS Vision) |
| `tray` | System tray | Menu construction and event handling |
| `updater` | Auto-update system | Update checking and installation |
| `window` | Window management | Multi-window lifecycle and positioning |

**Sources:** [src-tauri/src/main.rs:1-16]()

---

## Global State Management Pattern

The backend uses a global `APP` handle stored in a `OnceCell` to provide application-wide access to the Tauri `AppHandle`. This pattern enables any module to access app resources, emit events, and manage state without passing handles through function parameters.

### State Entity Relationship
The following diagram maps high-level state concepts to the specific Rust structs and static variables used in the backend.

```mermaid
graph TB
    subgraph "Code Entity Space"
        OnceCell["static APP: OnceCell&lt;tauri::AppHandle&gt;<br/>[src-tauri/src/main.rs:39]"]
        StringWrapper["struct StringWrapper(pub Mutex&lt;String&gt;)<br/>[src-tauri/src/main.rs:42]"]
        StoreWrapper["struct StoreWrapper(pub Mutex&lt;Store&lt;Wry&gt;&gt;)<br/>[src-tauri/src/config.rs:9]"]
        ClipboardWrapper["struct ClipboardMonitorEnableWrapper(pub Mutex&lt;String&gt;)<br/>[src-tauri/src/main.rs:124]"]
    end
    
    subgraph "Natural Language Space"
        GlobalHandle["Global Application Handle"]
        TranslationState["Pending Translation Text"]
        PersistentConfig["Persistent Configuration Store"]
        MonitorState["Clipboard Monitor Toggle"]
    end
    
    GlobalHandle --- OnceCell
    TranslationState --- StringWrapper
    PersistentConfig --- StoreWrapper
    MonitorState --- ClipboardWrapper
    
    OnceCell -->|"initialized in"| Setup["setup() closure<br/>[src-tauri/src/main.rs:77]"]
    StringWrapper -->|"managed via"| AppManage["app.manage()<br/>[src-tauri/src/main.rs:87]"]
```

**Key State Types:**

1. **APP Handle** [src-tauri/src/main.rs:39]():
   ```rust
   pub static APP: OnceCell<tauri::AppHandle> = OnceCell::new();
   ```
   Initialized once during setup [src-tauri/src/main.rs:77]() and accessed throughout the codebase via `APP.get().unwrap()`.

2. **StringWrapper** [src-tauri/src/main.rs:42]():
   ```rust
   pub struct StringWrapper(pub Mutex<String>);
   ```
   Stores text pending translation, managed at [src-tauri/src/main.rs:87](). Used in window functions to pass text to the frontend via `get_text` command [src-tauri/src/cmd.rs:12-14]().

3. **StoreWrapper** [src-tauri/src/config.rs:9]():
   ```rust
   pub struct StoreWrapper(pub Mutex<Store<Wry>>);
   ```
   Wraps the `tauri-plugin-store` instance for persistent configuration. Managed during config initialization [src-tauri/src/config.rs:25]().

4. **ClipboardMonitorEnableWrapper** [src-tauri/src/main.rs:124-126]():
   Tracks clipboard monitoring state, initialized from config or defaults to false.

**Sources:** [src-tauri/src/main.rs:39-42](), [src-tauri/src/main.rs:77](), [src-tauri/src/main.rs:87](), [src-tauri/src/main.rs:124-126](), [src-tauri/src/config.rs:9](), [src-tauri/src/cmd.rs:12-14]()

---

## Tauri Plugin Architecture

The application leverages Tauri's plugin system to modularize functionality. Plugins are initialized in the builder chain before setup:

```mermaid
graph LR
    subgraph "Plugin Initialization Flow"
        Builder["tauri::Builder::default()"]
        
        SingleInstance["tauri-plugin-single-instance<br/>Prevents multiple instances"]
        Log["tauri-plugin-log<br/>LogDir + Stdout"]
        Autostart["tauri-plugin-autostart<br/>LaunchAgent (macOS)"]
        SQL["tauri-plugin-sql<br/>SQLite features"]
        Store["tauri-plugin-store<br/>Config persistence"]
        FSWatch["tauri-plugin-fs-watch<br/>File system events"]
        
        SystemTray["SystemTray::new()<br/>System tray initialization"]
        Setup["setup() closure"]
        InvokeHandler["invoke_handler<br/>Command registration"]
        TrayEvents["on_system_tray_event"]
        Build["build() + run()"]
    end
    
    Builder --> SingleInstance
    SingleInstance --> Log
    Log --> Autostart
    Autostart --> SQL
    SQL --> Store
    Store --> FSWatch
    FSWatch --> SystemTray
    SystemTray --> Setup
    Setup --> InvokeHandler
    InvokeHandler --> TrayEvents
    TrayEvents --> Build
```

**Plugin Configuration:**

| Plugin | Source | Purpose | Key Configuration |
|--------|--------|---------|-------------------|
| `single-instance` | [src-tauri/src/main.rs:46-53]() | Prevent multiple app instances | Shows notification if already running |
| `log` | [src-tauri/src/main.rs:54-58]() | Logging to file and stdout | Targets: `LogTarget::LogDir`, `LogTarget::Stdout` |
| `autostart` | [src-tauri/src/main.rs:59-62]() | OS auto-start on login | macOS: `MacosLauncher::LaunchAgent` |
| `sql` | [src-tauri/src/main.rs:63]() | SQLite database support | Used for history storage |
| `store` | [src-tauri/src/main.rs:64]() | Persistent key-value config | Backend for configuration system |
| `fs-watch` | [src-tauri/src/main.rs:65]() | File system monitoring | Plugin directory watching |

**Core Tauri Features** [src-tauri/Cargo.toml:17]():
The Tauri dependency enables extensive features: `dialog-save`, `dialog-open`, `fs-all`, `protocol-asset`, `shell-all`, `clipboard-all`, `os-all`, `http-all`, `http-multipart`, `updater`, `notification-all`, `global-shortcut-all`, `window-all`, `path-all`, `system-tray`, `devtools`.

**Sources:** [src-tauri/src/main.rs:45-66](), [src-tauri/Cargo.toml:17]()

---

## Application Setup Workflow

The `setup()` closure executes during application initialization, orchestrating subsystem initialization in a specific order:

```mermaid
graph TD
    Start["setup() Entry<br/>[src-tauri/src/main.rs:67]"] --> Log["Log: Start App"]
    
    Log --> MacOSCheck{{"#[cfg(target_os = 'macos')]"}}
    MacOSCheck -->|macOS| ActivationPolicy["set_activation_policy<br/>Accessory"]
    MacOSCheck -->|macOS| AccessCheck["Check Accessibility Trust"]
    MacOSCheck -->|Other| GlobalApp
    ActivationPolicy --> GlobalApp
    AccessCheck --> GlobalApp
    
    GlobalApp["Initialize APP handle<br/>APP.get_or_init()"] --> InitConfig["init_config(app)<br/>[src-tauri/src/config.rs:11]"]
    
    InitConfig --> FirstRun{"is_first_run()?"}
    FirstRun -->|true| OpenConfig["config_window()<br/>[src-tauri/src/window.rs:116]"]
    FirstRun -->|false| ManageString
    OpenConfig --> ManageString
    
    ManageString["app.manage<br/>StringWrapper"] --> UpdateTray["update_tray()"]
    
    UpdateTray --> StartServer["start_server()<br/>[src-tauri/src/server.rs]"]
    
    StartServer --> RegisterHotkey["register_shortcut('all')"]
    RegisterHotkey --> HotkeyError{Error?}
    HotkeyError -->|Yes| ShowNotification["Show error notification"]
    HotkeyError -->|No| ProxyCheck
    
    ProxyCheck{"proxy_enable?"} -->|true & host set| SetProxy["set_proxy()<br/>[src-tauri/src/cmd.rs:99]"]
    ProxyCheck -->|false| CheckUpdate
    SetProxy --> CheckUpdate
    
    CheckUpdate["check_update()"] --> LangDetect{"local engine?"}
    
    LangDetect -->|true| InitLangDetect["init_lang_detect()"]
    LangDetect -->|false| ClipboardMonitor
    InitLangDetect --> ClipboardMonitor
    
    ClipboardMonitor["Start Clipboard Monitor<br/>[src-tauri/src/main.rs:127]"] --> ReturnOk["Ok(())"]
```

**Platform-Specific Initialization (macOS):**
- **Activation Policy** [src-tauri/src/main.rs:71](): Set to `Accessory` to prevent dock icon.
- **Accessibility Trust** [src-tauri/src/main.rs:72-74](): Checked using `macos_accessibility_client`.

**Sources:** [src-tauri/src/main.rs:67-129](), [src-tauri/src/config.rs:11](), [src-tauri/src/window.rs:116](), [src-tauri/src/cmd.rs:99]()

---

## Configuration System

The configuration system uses `tauri-plugin-store` to provide persistent key-value storage backed by a JSON file at `~/.config/pot/config.json`:

```mermaid
graph TB
    subgraph "Config Implementation"
        init_config["fn init_config()<br/>[src-tauri/src/config.rs:11]"]
        get_fn["fn get(key: &str)<br/>[src-tauri/src/config.rs:168]"]
        set_fn["fn set(key, value)<br/>[src-tauri/src/config.rs:177]"]
        check_svc["fn check_service_available()<br/>[src-tauri/src/config.rs:53]"]
    end
    
    subgraph "Storage Layer"
        StoreBuilder["tauri_plugin_store::StoreBuilder"]
        StoreFile["config.json"]
    end
    
    init_config --> StoreBuilder
    StoreBuilder --> StoreFile
    get_fn --> StoreFile
    set_fn --> StoreFile
    init_config --> check_svc
```

**Key Functions:**

1. **`init_config(app)`** [src-tauri/src/config.rs:11-27](): Constructs config path from OS config dir + bundle identifier and builds the store.
2. **`get(key: &str) -> Option<Value>`** [src-tauri/src/config.rs:168-175](): Accesses global APP handle and locks the store mutex to retrieve values.
3. **`set<T: Serialize>(key: &str, value: T)`** [src-tauri/src/config.rs:177-182](): Updates the store and immediately calls `store.save()` to persist to disk.
4. **`check_service_available()`** [src-tauri/src/config.rs:53-138](): Validates configured services (OCR, Translation, TTS) against built-in and plugin-provided capabilities.

**Sources:** [src-tauri/src/config.rs:11-188]()

---

## Command Handler System

Tauri commands provide IPC endpoints for frontend-to-backend communication. The `invoke_handler` registers all command functions:

| Command | Purpose | Source |
|----------|----------|--------|
| `get_text` | Retrieves the current string from `StringWrapper` | [src-tauri/src/cmd.rs:12]() |
| `cut_image` | Crops a screenshot saved in the cache directory | [src-tauri/src/cmd.rs:24]() |
| `install_plugin` | Unzips `.potext` files into the plugins directory | [src-tauri/src/cmd.rs:131]() |
| `run_binary` | Executes a plugin's binary command | [src-tauri/src/cmd.rs:179]() |
| `set_proxy` | Configures `http_proxy` environment variables | [src-tauri/src/cmd.rs:99]() |
| `system_ocr` | Invokes native OS OCR capabilities | [src-tauri/src/main.rs:136]() |

**Sources:** [src-tauri/src/main.rs:130-151](), [src-tauri/src/cmd.rs:12-208]()

---

## Window Management Integration

The backend manages multiple windows using the `window` module.

**Window Lifecycle Functions:**

1. **`get_daemon_window()`** [src-tauri/src/window.rs:17-35](): Returns the singleton "daemon" window used for background tasks.
2. **`build_window(label, title)`** [src-tauri/src/window.rs:61-114](): The core constructor that determines monitor placement, handles transparency/decorations, and applies native shadows.
3. **`translate_window()`** [src-tauri/src/window.rs:125-224](): Specialized builder for the translation interface, handling DPI scaling and "follow mouse" positioning logic.

**Sources:** [src-tauri/src/window.rs:17-224]()

---

## Dependency Management

The application relies on a rich ecosystem of Rust crates:

- **Framework**: `tauri` with features like `system-tray`, `global-shortcut-all`, and `updater` [src-tauri/Cargo.toml:17]().
- **System Integration**: `selection` for text capture [src-tauri/Cargo.toml:25](), `arboard` for clipboard [src-tauri/Cargo.toml:34](), and `screenshots` [src-tauri/Cargo.toml:32]().
- **Language**: `lingua` for local language detection [src-tauri/Cargo.toml:35]().
- **Platform-Specific**: `macos-accessibility-client` [src-tauri/Cargo.toml:45]() and `windows` crate for Win32 UI and Media OCR [src-tauri/Cargo.toml:49]().

**Sources:** [src-tauri/Cargo.toml:15-52]()

---

## Application Lifecycle

The application prevents exit on window close to maintain system tray presence [src-tauri/src/main.rs:156-160]():

```rust
.run(|_app_handle, event| {
    if let tauri::RunEvent::ExitRequested { api, .. } = event {
        api.prevent_exit();
    }
});
```

**Sources:** [src-tauri/src/main.rs:156-161]()

---

# Page: Frontend Architecture

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [index.html](index.html)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [src/hooks/useConfig.jsx](src/hooks/useConfig.jsx)
- [src/main.jsx](src/main.jsx)
- [src/services/translate/deepl/Config.jsx](src/services/translate/deepl/Config.jsx)
- [src/services/translate/deepl/index.jsx](src/services/translate/deepl/index.jsx)
- [src/style.css](src/style.css)
- [src/utils/env.js](src/utils/env.js)
- [src/utils/index.js](src/utils/index.js)
- [src/utils/store.js](src/utils/store.js)
- [src/window/Config/components/SideBar/index.jsx](src/window/Config/components/SideBar/index.jsx)
- [src/window/Config/pages/Hotkey/index.jsx](src/window/Config/pages/Hotkey/index.jsx)
- [src/window/Config/routes/index.jsx](src/window/Config/routes/index.jsx)

</details>



## Purpose and Scope

This document describes the React-based frontend architecture of Pot Desktop, including component organization, state management patterns, UI framework integration, and communication with the Tauri backend. For backend architecture details, see [Rust Backend Core](#3.2). For window lifecycle and inter-window communication mechanisms, see [Window System](#3.4).

## Technology Stack

The frontend is built on the following core technologies:

| Technology | Version/Package | Purpose |
|------------|----------------|---------|
| React | 18.3.1 | Component-based UI framework |
| Jotai | 2.10.1 | Atomic state management |
| NextUI | 2.4.8 | React UI component library |
| Tailwind CSS | 3.4.14 | Utility-first CSS framework |
| React Router | 6.27.0 | Client-side routing |
| i18next | 23.16.4 | Internationalization framework |
| Tauri API | 1.6.0 | Native system integration |

**Sources**: [package.json:14-47](), [pnpm-lock.yaml:11-106]()

## Application Entry Point

The application entry is defined in `src/main.jsx`, which initializes the configuration store and environment before rendering the root component.

```javascript
initStore().then(async () => {
    await initEnv();
    const root = ReactDOM.createRoot(document.getElementById('root'));
    root.render(
        <NextUIProvider>
            <NextThemesProvider attribute='class'>
                <App />
            </NextThemesProvider>
        </NextUIProvider>
    );
});
```

The `App` component determines which window to render based on `appWindow.label` and manages global configuration including theme, language, and window-specific styles.

### Application Initialization Flow

```mermaid
graph TB
    MainEntry["src/main.jsx"]
    InitStore["initStore()"]
    InitEnv["initEnv()"]
    NextUIProvider["NextUIProvider"]
    AppComp["App Component"]
    
    MainEntry --> InitStore
    InitStore --> InitEnv
    InitEnv --> NextUIProvider
    NextUIProvider --> AppComp
    
    subgraph "Environment Initialization"
        InitEnv --> OS["osType"]
        InitEnv --> Arch["arch"]
        InitEnv --> Ver["appVersion"]
    end
```

**Sources**: [src/main.jsx:17-28](), [src/utils/env.js:9-14](), [src/utils/store.js:8-16]()

## State Management and Configuration

### Persistent Configuration with useConfig

The application uses a custom `useConfig` hook to bridge `tauri-plugin-store` with React state. This hook ensures that settings are persisted to `config.json` and synchronized across different windows via Tauri events.

```mermaid
graph TD
    subgraph "Frontend State"
        State["React State (property)"]
    end
    
    subgraph "Storage Layer"
        Store["tauri-plugin-store (config.json)"]
    end
    
    subgraph "Event Bus"
        TauriEvent["{key}_changed Event"]
    end

    State -->|"setProperty"| Store
    Store -->|"syncToStore"| TauriEvent
    TauriEvent -->|"listen"| State
```

| Function | File | Description |
|----------|------|-------------|
| `useConfig` | [src/hooks/useConfig.jsx:7]() | Hook for reactive, persistent config items. |
| `syncToStore` | [src/hooks/useConfig.jsx:12]() | Debounced function to save state to disk. |
| `syncToState` | [src/hooks/useConfig.jsx:23]() | Function to update state from store/event. |

**Sources**: [src/hooks/useConfig.jsx:1-60](), [src/utils/store.js:1-16]()

### Global State with Jotai

Jotai is used for ephemeral state that needs to be shared across components within a window, such as the current translation text or plugin lists.

| Atom | Location | Purpose |
|------|----------|---------|
| `sourceTextAtom` | `src/window/Translate/...` | The text currently being translated. |
| `pluginListAtom` | `src/window/Translate/...` | List of loaded external plugins. |

## Window Components and Routing

The application utilizes a multi-window architecture where each Tauri window maps to a specific route or component.

### Configuration Window Routing

The Config window uses `react-router-dom` to navigate between different settings pages.

```mermaid
graph LR
    ConfigSideBar["SideBar"]
    Router["React Router"]
    
    ConfigSideBar -->|"/general"| General["General Settings"]
    ConfigSideBar -->|"/translate"| Translate["Translate Settings"]
    ConfigSideBar -->|"/service"| Service["Service Management"]
    ConfigSideBar -->|"/hotkey"| Hotkey["Hotkey Config"]
    
    Router --> General
    Router --> Translate
    Router --> Service
    Router --> Hotkey
```

**Sources**: [src/window/Config/routes/index.jsx:12-49](), [src/window/Config/components/SideBar/index.jsx:23-122]()

### Hotkey Management

Hotkeys are configured in the frontend and registered in the Rust backend via `invoke`.

| Command | Call Site | Purpose |
|---------|-----------|---------|
| `register_shortcut_by_frontend` | [src/window/Config/pages/Hotkey/index.jsx:101]() | Registers a global shortcut in Rust. |
| `unregister` | [src/window/Config/pages/Hotkey/index.jsx:133]() | Unregisters a shortcut using Tauri API. |

## Service Layer Architecture

The frontend implements a modular service system for translation and OCR providers.

### Service Implementation Pattern (e.g., DeepL)

Each service (like DeepL) provides a `translate` function and a `Config` component for its settings.

```mermaid
graph TD
    subgraph "Service Interface"
        TranslateFunc["translate(text, from, to, options)"]
        ConfigComp["Config(props)"]
    end
    
    subgraph "Implementation (DeepL)"
        Free["translate_by_free"]
        Key["translate_by_key"]
        DeepLX["translate_by_deeplx"]
    end

    TranslateFunc --> Free
    TranslateFunc --> Key
    TranslateFunc --> DeepLX
```

**Key Implementation Details**:
- **HTTP Requests**: Services use `@tauri-apps/api/http` to bypass CORS and use system proxy settings [src/services/translate/deepl/index.jsx:1]().
- **Config UI**: Each service has a dedicated configuration form using NextUI components [src/services/translate/deepl/Config.jsx:17-160]().
- **Testing**: The `Config` component includes a test mechanism that invokes the service before saving [src/services/translate/deepl/Config.jsx:40-52]().

**Sources**: [src/services/translate/deepl/index.jsx:3-16](), [src/services/translate/deepl/Config.jsx:17-160]()

## UI and Styling

### NextUI and Tailwind

The UI is built with NextUI components, styled via Tailwind CSS utility classes.

- **Theme Management**: Integrated via `next-themes` and `NextUIProvider` [src/main.jsx:22-26]().
- **Global Styles**: Defined in `src/style.css`, including scrollbar customization and transparent window backgrounds [src/style.css:10-27]().
- **Responsive Components**: Components like `SideBar` use Tailwind for layout (`flex`, `mx-[12px]`, `overflow-y-auto`) [src/window/Config/components/SideBar/index.jsx:24]().

**Sources**: [src/main.jsx:1-28](), [src/style.css:1-28](), [package.json:15-16]()

---

# Page: Window System

# Window System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/Cargo.lock](src-tauri/Cargo.lock)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)
- [src-tauri/src/config.rs](src-tauri/src/config.rs)
- [src-tauri/src/main.rs](src-tauri/src/main.rs)
- [src-tauri/src/screenshot.rs](src-tauri/src/screenshot.rs)
- [src-tauri/src/window.rs](src-tauri/src/window.rs)
- [src/components/WindowControl/index.jsx](src/components/WindowControl/index.jsx)
- [src/window/Config/index.jsx](src/window/Config/index.jsx)
- [src/window/Screenshot/index.jsx](src/window/Screenshot/index.jsx)
- [src/window/Updater/index.jsx](src/window/Updater/index.jsx)

</details>



The Window System manages the multi-window desktop application architecture of Pot Desktop, handling creation, positioning, lifecycle, and communication between six distinct window types. This system implements dynamic monitor detection, cross-platform window management, and event-based inter-window coordination.

## Window Types and Purposes

Pot Desktop implements six specialized window types, each serving a distinct purpose in the application workflow:

```mermaid
graph TB
    subgraph "Main Workflow Windows"
        Translate["Translate Window<br/>(label: 'translate')<br/>index.html"]
        Recognize["Recognize Window<br/>(label: 'recognize')<br/>index.html"]
    end
    
    subgraph "Configuration Windows"
        Config["Config Window<br/>(label: 'config')<br/>index.html"]
        Updater["Updater Window<br/>(label: 'updater')<br/>index.html"]
    end
    
    subgraph "Utility Windows"
        Screenshot["Screenshot Window<br/>(label: 'screenshot')<br/>index.html"]
        Daemon["Daemon Window<br/>(label: 'daemon')<br/>daemon.html<br/>--disable-web-security"]
    end
    
    Translate -->|"invoke('get_text')"| StringWrapper["StringWrapper<br/>Mutex&lt;String&gt;<br/>Managed State"]
    Screenshot -->|"emit('success')"| Recognize
    Screenshot -->|"emit('success')"| Translate
    
    style Daemon fill:#f5f5f5
```

| Window Label | Purpose | Entry Point | Key Features |
|--------------|---------|-------------|--------------|
| `translate` | Main translation UI | `src/window/Translate/index.jsx` | Draggable service cards, multi-monitor positioning, blur-to-close |
| `recognize` | OCR results display | `src/window/Recognize/index.jsx` | Image preview, text extraction, translate integration |
| `config` | Application settings | `src-tauri/src/window.rs:116-123` | Modal dialog, 800x600 minimum size, centered |
| `updater` | Update management | `src/window/Updater/index.jsx` | 600x400 fixed size, centered, download progress tracking |
| `screenshot` | Region selection | `src/window/Screenshot/index.jsx` | Fullscreen overlay, mouse drag area selection |
| `daemon` | Background processing | `src-tauri/src/window.rs:17-35` | Hidden window, web security disabled for plugin isolation |

**Sources**: [src-tauri/src/window.rs:17-35](), [src-tauri/src/window.rs:116-123](), [src-tauri/src/main.rs:42](), [src/window/Updater/index.jsx:26-30](), [src/window/Screenshot/index.jsx:10-97]()

## Window Creation and Builder Pattern

The window system uses a centralized `build_window` function that implements monitor detection and window positioning based on mouse coordinates.

```mermaid
graph TD
    MousePos["mouse_position::Mouse::get_mouse_position()"]
    MousePos --> GetMonitor["get_current_monitor(x, y)"]
    
    GetMonitor --> CheckMonitors["Iterate daemon_window<br/>.available_monitors()"]
    CheckMonitors --> MonitorMatch{"x,y within<br/>monitor bounds?"}
    MonitorMatch -->|Yes| ReturnMonitor["Return Monitor"]
    MonitorMatch -->|No| PrimaryMonitor["Return primary_monitor()"]
    
    ReturnMonitor --> BuildWindow["build_window(label, title)"]
    PrimaryMonitor --> BuildWindow
    
    BuildWindow --> WindowExists{"get_window(label)<br/>returns Some?"}
    WindowExists -->|Yes| SetFocus["window.set_focus()"]
    WindowExists -->|No| CreateNew["WindowBuilder::new()"]
    
    CreateNew --> SetPosition["set_position(monitor.position)"]
    SetPosition --> PlatformConfig["Platform-specific config"]
    
    PlatformConfig --> MacOS["macOS:<br/>title_bar_style(Overlay)<br/>hidden_title(true)"]
    PlatformConfig --> NonMacOS["Windows/Linux:<br/>transparent(true)<br/>decorations(false)"]
    
    MacOS --> BuildFinal["window.build()"]
    NonMacOS --> BuildFinal
    
    BuildFinal --> AddShadow["set_shadow(true)<br/>(non-Linux)"]
    
    style WindowExists fill:#f5f5f5
    style MousePos fill:#e1f5ff
```

**Sources**: [src-tauri/src/window.rs:38-58](), [src-tauri/src/window.rs:61-114]()

## Translate Window Positioning System

The `translate_window` implements sophisticated positioning logic based on user configuration and monitor geometry. It calculates offsets to ensure the window stays within the visible monitor bounds when spawned at the mouse cursor.

**Configuration Keys**:
- `translate_window_width` (default: 350) [src-tauri/src/window.rs:141-147]()
- `translate_window_height` (default: 420) [src-tauri/src/window.rs:149-154]()
- `translate_window_position`: `"mouse"` (spawn at cursor) or `"pre_state"` (spawn at last position) [src-tauri/src/window.rs:166-170]()
- `translate_window_position_x` / `translate_window_position_y`: Saved coordinates [src-tauri/src/window.rs:206-215]()

**Sources**: [src-tauri/src/window.rs:125-224]()

## Inter-Window Communication

Communication is achieved through Tauri events, managed state, and a built-in HTTP server.

### Event-Based Communication
The system uses `emit` and `listen` for coordination between the Rust backend and React frontend windows.

| Event | Direction | Purpose |
|-------|-----------|---------|
| `success` | Frontend → Frontend | Emitted by `Screenshot` window when area selection is done [src/window/Screenshot/index.jsx:93]() |
| `tauri://update-download-progress` | Backend → Frontend | Tracked by `Updater` window to update progress bar [src/window/Updater/index.jsx:43-53]() |
| `tauri://resize` | System → Frontend | Used by `WindowControl` to toggle maximize/restore icons [src/components/WindowControl/index.jsx:14-21]() |

### Managed State: StringWrapper
The `StringWrapper` struct in `main.rs` holds the global text to be translated, allowing different windows to access the same data via `tauri::State`.

**Sources**: [src-tauri/src/main.rs:42](), [src-tauri/src/main.rs:87]()

### HTTP Server Integration
Pot Desktop starts a local server to receive translation requests from external tools like SnipDo or PopClip.

```mermaid
graph LR
    External["External Tools"]
    External -->|"POST /translate"| Server["tiny_http Server<br/>127.0.0.1:60828"]
    Server -->|"Trigger"| Rust["Rust Backend"]
    Rust -->|"Open"| Win["Translate Window"]
```

**Sources**: [src-tauri/src/main.rs:91](), [src-tauri/Cargo.toml:31]()

## Window Lifecycle Management

### Screenshot Workflow
The screenshot process bridges native capturing with a custom UI for region selection.

1. **Trigger**: `invoke('screenshot')` is called by the `Screenshot` component [src/window/Screenshot/index.jsx:24]().
2. **Capture**: The Rust backend uses the `screenshots` crate to capture the specific monitor [src-tauri/src/screenshot.rs:4-30]().
3. **Storage**: The image is saved to the app cache directory as `pot_screenshot.png` [src-tauri/src/screenshot.rs:22-26]().
4. **Display**: The `Screenshot` window loads this image using `convertFileSrc` [src/window/Screenshot/index.jsx:27]().
5. **Selection**: User drags to select an area; `invoke('cut_image')` is called with coordinates [src/window/Screenshot/index.jsx:92]().

**Sources**: [src-tauri/src/screenshot.rs:4-30](), [src/window/Screenshot/index.jsx:21-32](), [src/window/Screenshot/index.jsx:76-97]()

### Updater Lifecycle
The `Updater` window manages its own visibility and state:
- It checks for updates via `@tauri-apps/api/updater` [src/window/Updater/index.jsx:29]().
- Displays release notes using `ReactMarkdown` [src/window/Updater/index.jsx:92]().
- Handles progress updates and triggers `relaunch()` after installation [src/window/Updater/index.jsx:162]().

**Sources**: [src/window/Updater/index.jsx:17-170]()

### Window Controls
For non-macOS platforms, the `WindowControl` component provides custom buttons for minimize, maximize, and close, calling `appWindow` methods directly.

**Sources**: [src/components/WindowControl/index.jsx:25-55]()

## Platform-Specific Implementation

| Feature | implementation |
|---------|----------------|
| **Shadows** | `window-shadows` crate used for Windows/macOS (except `screenshot` window) [src-tauri/src/window.rs:106-109]() |
| **Transparency** | Enabled for non-macOS platforms in `build_window` [src-tauri/src/window.rs:100-103]() |
| **Title Bar** | macOS uses `Overlay` style; Windows/Linux use custom `WindowControl` [src-tauri/src/window.rs:94-99](), [src/window/Config/index.jsx:68]() |
| **OCR (System)** | Windows uses `Windows.Media.Ocr` via `windows` crate [src-tauri/Cargo.toml:49]() |

**Sources**: [src-tauri/src/window.rs:94-113](), [src/window/Config/index.jsx:68]()

---

# Page: Translation System

# Translation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/i18n/locales/en_US.json](src/i18n/locales/en_US.json)
- [src/i18n/locales/zh_CN.json](src/i18n/locales/zh_CN.json)
- [src/services/translate/index.jsx](src/services/translate/index.jsx)
- [src/window/Recognize/ImageArea/index.jsx](src/window/Recognize/ImageArea/index.jsx)
- [src/window/Translate/components/LanguageArea/index.jsx](src/window/Translate/components/LanguageArea/index.jsx)
- [src/window/Translate/components/SourceArea/index.jsx](src/window/Translate/components/SourceArea/index.jsx)
- [src/window/Translate/components/TargetArea/index.jsx](src/window/Translate/components/TargetArea/index.jsx)
- [src/window/Translate/index.jsx](src/window/Translate/index.jsx)

</details>



## Purpose and Scope

The Translation System is the core workflow of Pot Desktop, responsible for accepting text input through multiple channels, routing it through configured translation services, and delivering results with various output actions. This document covers the overall architecture, data flow, input methods, translation execution, and output handling.

For details on UI components and state atoms, see [Translation UI Components](#4.1). For information on built-in and AI translation services, see [Translation Services](#4.2). For language detection mechanisms, see [Language Detection](#4.3).

## Architecture Overview

The translation system is organized into four main layers: Input, Processing, Execution, and Output. The frontend components manage state using Jotai atoms, while translation services (built-in and plugins) execute in parallel.

```mermaid
graph TB
    subgraph "Input Layer"
        SelectionTranslate["Selection Translate<br/>(Global Hotkey)"]
        InputTranslate["Input Translate<br/>(Manual Entry)"]
        ClipboardMonitor["Clipboard Monitor<br/>(clipboard_monitor config)"]
        ImageTranslate["Image Translate<br/>(OCR → Text)"]
    end
    
    subgraph "Processing Layer"
        SourceArea["SourceArea Component<br/>sourceTextAtom<br/>detectLanguageAtom"]
        LanguageArea["LanguageArea Component<br/>sourceLanguageAtom<br/>targetLanguageAtom"]
        LangDetect["detect() function<br/>src/utils/lang_detect"]
    end
    
    subgraph "Execution Layer"
        TargetAreaInstances["Multiple TargetArea Instances<br/>(translate_service_list)"]
        ServiceRouter["Service Routing Logic<br/>invoke_plugin() or builtin"]
        BuiltinServices["Built-in Services<br/>src/services/translate/*"]
        PluginServices["Plugin Services<br/>~/.config/pot/plugins/translate/*"]
    end
    
    subgraph "Output Layer"
        ResultDisplay["Result Display<br/>(string or structured object)"]
        AutoCopy["Auto Copy<br/>(translate_auto_copy config)"]
        TTSOutput["TTS Output<br/>(lingva_tts service)"]
        HistoryDB["History Database<br/>sqlite:history.db"]
        CollectionServices["Collection Services<br/>(Anki, Eudic)"]
    end
    
    SelectionTranslate --> SourceArea
    InputTranslate --> SourceArea
    ClipboardMonitor --> SourceArea
    ImageTranslate --> SourceArea
    
    SourceArea --> LangDetect
    LangDetect --> LanguageArea
    SourceArea --> TargetAreaInstances
    LanguageArea --> TargetAreaInstances
    
    TargetAreaInstances --> ServiceRouter
    ServiceRouter --> BuiltinServices
    ServiceRouter --> PluginServices
    
    BuiltinServices --> ResultDisplay
    PluginServices --> ResultDisplay
    ResultDisplay --> AutoCopy
    ResultDisplay --> TTSOutput
    ResultDisplay --> HistoryDB
    ResultDisplay --> CollectionServices
```

**Sources:** [src/window/Translate/index.jsx:12-14](), [src/window/Translate/components/SourceArea/index.jsx:52-166](), [src/window/Translate/components/TargetArea/index.jsx:163-317]()

## Data Flow

The translation workflow follows a unidirectional data flow pattern using Jotai atoms for state management. Changes to source atoms trigger reactive updates through the dependency chain.

```mermaid
graph LR
    subgraph "Atom State"
        sourceTextAtom["sourceTextAtom<br/>(source text string)"]
        detectLanguageAtom["detectLanguageAtom<br/>(detected lang code)"]
        sourceLanguageAtom["sourceLanguageAtom<br/>(source lang selection)"]
        targetLanguageAtom["targetLanguageAtom<br/>(target lang selection)"]
    end
    
    subgraph "Triggering Conditions"
        TextChange["Text Change Event"]
        LangChange["Language Change Event"]
        ServiceChange["Service Instance Change"]
        ConfigChange["Config Change<br/>(autoCopy, hideWindow)"]
    end
    
    subgraph "Translation Execution"
        UseEffect["useEffect Hook<br/>(TargetArea:96-124)"]
        TranslateFunc["translate() function<br/>(TargetArea:163-317)"]
        ParallelExec["Parallel Execution<br/>(multiple TargetArea instances)"]
    end
    
    subgraph "Result Handling"
        SetResult["setResult() state update"]
        SetError["setError() state update"]
        SetLoading["setLoading() state update"]
    end
    
    TextChange --> sourceTextAtom
    sourceTextAtom --> UseEffect
    sourceLanguageAtom --> UseEffect
    targetLanguageAtom --> UseEffect
    detectLanguageAtom --> UseEffect
    ConfigChange --> UseEffect
    
    UseEffect --> TranslateFunc
    TranslateFunc --> ParallelExec
    ParallelExec --> SetResult
    ParallelExec --> SetError
    ParallelExec --> SetLoading
```

**Sources:** [src/window/Translate/components/TargetArea/index.jsx:96-124](), [src/window/Translate/components/SourceArea/index.jsx:26-27](), [src/window/Translate/components/LanguageArea/index.jsx:11-12]()

## Input Methods

The translation system supports four distinct input methods, each triggering the same downstream processing pipeline but with different text acquisition mechanisms.

| Input Method | Trigger | Implementation | Text Source |
|--------------|---------|----------------|-------------|
| **Selection Translate** | Global hotkey | `listen('new_text')` event | Selected text from any application |
| **Input Translate** | Manual hotkey | `[INPUT_TRANSLATE]` marker | User types in SourceArea textarea |
| **Clipboard Monitor** | Clipboard change | `clipboard_monitor` config enabled | System clipboard content |
| **Image Translate** | Screenshot OCR | `[IMAGE_TRANSLATE]` marker + `get_base64()` | OCR result from screenshot |

The `handleNewText()` function in `SourceArea` processes all input types:

```mermaid
graph TD
    HandleNewText["handleNewText(text)<br/>(SourceArea:52-166)"]
    CheckMarker{"Check text<br/>marker"}
    InputMode["Set windowType = '[INPUT_TRANSLATE]'<br/>Clear sourceText<br/>Show window"]
    ImageMode["Set windowType = '[IMAGE_TRANSLATE]'<br/>Call OCR service<br/>Extract text"]
    SelectionMode["Set windowType = '[SELECTION_TRANSLATE]'<br/>Process newlines if deleteNewline=true<br/>Set sourceText"]
    DetectLang["detect_language(text)<br/>(SourceArea:21-21)"]
    SyncAtom["syncSourceText()<br/>(triggers translation)"]
    
    HandleNewText --> CheckMarker
    CheckMarker -->|"[INPUT_TRANSLATE]"| InputMode
    CheckMarker -->|"[IMAGE_TRANSLATE]"| ImageMode
    CheckMarker -->|"Normal text"| SelectionMode
    
    ImageMode --> DetectLang
    SelectionMode --> DetectLang
    DetectLang --> SyncAtom
```

**Sources:** [src/window/Translate/components/SourceArea/index.jsx:52-166](), [src/window/Translate/components/SourceArea/index.jsx:21-21]()

## Translation Execution

Translation execution occurs in parallel across multiple `TargetArea` component instances. Each instance corresponds to one service configured in `translate_service_list`. The system distinguishes between built-in services and plugin services using the `serviceInstanceKey` format.

### Service Instance Identification

Service instances follow the pattern `serviceName@randomId` for multi-instance support. Legacy single-instance services use just `serviceName`.

| Instance Type | Key Format | Example | Source |
|---------------|------------|---------|--------|
| Built-in | `serviceName` | `deepl`, `google` | [src/services/translate/index.jsx:1-43]() |
| Plugin | `pluginName` | `custom-plugin` | [src/window/Translate/components/TargetArea/index.jsx:169-170]() |

**Sources:** [src/window/Translate/components/TargetArea/index.jsx:167-170](), [src/services/translate/index.jsx:1-43]()

### Translation Pipeline

Each `TargetArea` instance executes the following pipeline when dependencies change:

```mermaid
graph TD
    TriggerEffect["useEffect Triggered<br/>(sourceText, sourceLanguage,<br/>targetLanguage, etc.)"]
    GenerateID["Generate nanoid<br/>translateID[index] = id"]
    CheckPlugin{"whetherPluginService()<br/>(TargetArea:169)"}
    
    PluginPath["Load Plugin<br/>invoke_plugin('translate', translateServiceName)"]
    PluginLangCheck{"Check language support<br/>in pluginInfo.language"}
    PluginExec["Execute plugin function<br/>func(text, sourceLang, targetLang, options)"]
    
    BuiltinPath["Load Built-in Service<br/>builtinServices[translateServiceName]"]
    BuiltinLangCheck{"Check language support<br/>in Language enum"}
    BuiltinExec["Execute translate()<br/>translate(text, sourceLang, targetLang, options)"]
    
    HandleResult["Promise.then()<br/>setResult(v)<br/>setIsLoading(false)"]
    HandleError["Promise.catch()<br/>setError(e)<br/>setIsLoading(false)"]
    
    TriggerEffect --> GenerateID
    GenerateID --> CheckPlugin
    
    CheckPlugin -->|Plugin| PluginPath
    PluginPath --> PluginLangCheck
    PluginLangCheck -->|Supported| PluginExec
    PluginLangCheck -->|Not Supported| HandleError
    
    CheckPlugin -->|Built-in| BuiltinPath
    BuiltinPath --> BuiltinLangCheck
    BuiltinLangCheck -->|Supported| BuiltinExec
    BuiltinLangCheck -->|Not Supported| HandleError
    
    PluginExec --> HandleResult
    PluginExec --> HandleError
    BuiltinExec --> HandleResult
    BuiltinExec --> HandleError
```

**Sources:** [src/window/Translate/components/TargetArea/index.jsx:163-317](), [src/utils/service_instance.js:49-49]()

### Parallel Execution

The drag-and-drop list of services in the translate window renders multiple `TargetArea` components simultaneously. Each executes independently:

```javascript
// From src/window/Translate/index.jsx:301-315
{translateServiceInstanceList.map((serviceInstanceKey, index) => {
    return (
        <TargetArea
            key={serviceInstanceKey}
            index={index}
            name={serviceInstanceKey}
            translateServiceInstanceList={translateServiceInstanceList}
            pluginList={pluginList}
            serviceInstanceConfigMap={serviceInstanceConfigMap}
            {...provided.dragHandleProps}
            {...provided.draggableProps}
        />
    );
})}
```

**Sources:** [src/window/Translate/index.jsx:301-315]()

### Translation ID Deduplication

To prevent race conditions when source text changes rapidly, each translation attempt generates a unique ID. Results from stale requests are discarded:

```javascript
// From src/window/Translate/components/TargetArea/index.jsx:164-165
let id = nanoid();
translateID[index] = id;

// Later in Promise handler:
if (translateID[index] !== id) return;  // Discard stale result
```

**Sources:** [src/window/Translate/components/TargetArea/index.jsx:164-186]()

## Output Actions

Translation results trigger multiple output actions based on configuration.

### Auto-Copy Modes

The `translate_auto_copy` configuration supports several modes:

| Mode | Behavior | Trigger Condition |
|------|----------|-------------------|
| `disable` | No auto-copy | - |
| `source` | Copy source text | On text input (before translation) |
| `target` | Copy translation result | On translation completion |
| `source_target` | Copy both | On translation completion |

Auto-copy of source text is disabled when `clipboard_monitor` is enabled to prevent infinite loops.

**Sources:** [src/window/Translate/components/TargetArea/index.jsx:107-113](), [src/window/Translate/components/TargetArea/index.jsx:209-231]()

### History Persistence

If `history_disable` is false, completed translations are saved to `sqlite:history.db`:

```javascript
// From src/window/Translate/components/TargetArea/index.jsx:127-148
const addToHistory = async (text, source, target, serviceInstanceKey, result) => {
    const db = await Database.load('sqlite:history.db');
    await db.execute(
        'INSERT into history (text, source, target, service, result, timestamp) VALUES ($1, $2, $3, $4, $5, $6)',
        [text, source, target, serviceInstanceKey, result, Date.now()]
    );
};
```

**Sources:** [src/window/Translate/components/TargetArea/index.jsx:127-148]()

## State Management

The translation system uses Jotai atoms for reactive state management. Atoms are defined in their respective components and shared across the component tree.

### Core Atoms

| Atom | Location | Type | Purpose |
|------|----------|------|---------|
| `sourceTextAtom` | [SourceArea:26]() | `string` | Stores the text to be translated |
| `detectLanguageAtom` | [SourceArea:27]() | `string` | Stores detected language code |
| `sourceLanguageAtom` | [LanguageArea:11]() | `string` | User-selected source language |
| `targetLanguageAtom` | [LanguageArea:12]() | `string` | User-selected target language |

**Sources:** [src/window/Translate/components/SourceArea/index.jsx:26-27](), [src/window/Translate/components/LanguageArea/index.jsx:11-12]()

### Configuration State

Translation behavior is controlled by configuration values loaded via the `useConfig` hook:

| Config Key | Default | Effect |
|------------|---------|--------|
| `translate_auto_copy` | `'disable'` | Controls auto-copy mode |
| `translate_hide_window` | `false` | Auto-hide window after translation |
| `translate_close_on_blur` | `true` | Close window when focus lost |
| `translate_service_list` | `['deepl', 'bing', ...]` | Active translation services |
| `incremental_translate` | `false` | Append new text instead of replacing |
| `dynamic_translate` | `false` | Translate during typing |
| `translate_delete_newline` | `false` | Auto-clean newlines from input |

**Sources:** [src/window/Translate/components/TargetArea/index.jsx:63-79](), [src/window/Translate/components/SourceArea/index.jsx:34-44]()

---

# Page: Translation UI Components

# Translation UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/hooks/useSyncAtom.jsx](src/hooks/useSyncAtom.jsx)
- [src/window/Recognize/ImageArea/index.jsx](src/window/Recognize/ImageArea/index.jsx)
- [src/window/Translate/components/LanguageArea/index.jsx](src/window/Translate/components/LanguageArea/index.jsx)
- [src/window/Translate/components/SourceArea/index.jsx](src/window/Translate/components/SourceArea/index.jsx)
- [src/window/Translate/components/TargetArea/index.jsx](src/window/Translate/components/TargetArea/index.jsx)
- [src/window/Translate/index.jsx](src/window/Translate/index.jsx)

</details>



This document details the React components that make up the Translation window's user interface. These components handle text input, language selection, and translation result display through a state management system based on Jotai atoms.

For the overall translation system architecture and service integration, see [Translation System](#4). For service configuration and management, see [Service Management](#6.2).

## Component Architecture

The Translation window consists of three primary UI components that work together to provide the translation interface:

```mermaid
graph TB
    TranslateWindow["Translate Window<br/>(Translate/index.jsx)"]
    
    SourceArea["SourceArea<br/>Input text component"]
    LanguageArea["LanguageArea<br/>Language selector"]
    TargetArea["TargetArea<br/>Translation results"]
    
    SourceAtoms["sourceTextAtom<br/>detectLanguageAtom"]
    LanguageAtoms["sourceLanguageAtom<br/>targetLanguageAtom"]
    
    DragDrop["DragDropContext<br/>react-beautiful-dnd"]
    
    TranslateWindow --> SourceArea
    TranslateWindow --> LanguageArea
    TranslateWindow --> DragDrop
    DragDrop --> TargetArea
    
    SourceArea --> SourceAtoms
    LanguageArea --> LanguageAtoms
    TargetArea --> SourceAtoms
    TargetArea --> LanguageAtoms
    
    TargetArea -.Multiple Instances.-> TargetArea
```

**Sources:** [src/window/Translate/index.jsx:12-14](), [src/window/Translate/components/SourceArea/index.jsx:26-27](), [src/window/Translate/components/LanguageArea/index.jsx:11-12](), [src/window/Translate/components/TargetArea/index.jsx:54-55]()

## State Management Atoms

The translation UI uses Jotai atoms for reactive state management. These atoms coordinate data flow between components:

| Atom | Exported From | Type | Purpose |
|------|---------------|------|---------|
| `sourceTextAtom` | `SourceArea/index.jsx` | `atom('')` | Stores the input text to be translated |
| `detectLanguageAtom` | `SourceArea/index.jsx` | `atom('')` | Stores the detected language code |
| `sourceLanguageAtom` | `LanguageArea/index.jsx` | `atom()` | Selected source language (or 'auto') |
| `targetLanguageAtom` | `LanguageArea/index.jsx` | `atom()` | Selected target language |

All components read from these atoms using `useAtomValue()` or `useAtom()` hooks, creating a reactive data flow where changes in one component automatically propagate to others.

**Sources:** [src/window/Translate/components/SourceArea/index.jsx:26-27](), [src/window/Translate/components/LanguageArea/index.jsx:11-12](), [src/window/Translate/components/TargetArea/index.jsx:74-76,81]()

## SourceArea Component

The SourceArea component provides the text input interface with the following structure:

```mermaid
graph TB
    SourceArea["SourceArea Component<br/>(SourceArea/index.jsx)"]
    
    TextInput["textarea<br/>ref=textAreaRef"]
    EventListener["Event Listeners<br/>listen()"]
    Actions["Action ButtonGroup"]
    DetectChip["Chip<br/>Detected Language"]
    
    NewTextEvent["new_text event<br/>handleNewText()"]
    KeyDown["onKeyDown<br/>Enter/Escape"]
    
    SpeakBtn["Speak Button<br/>useVoice()"]
    CopyBtn["Copy Button<br/>writeText()"]
    DelNewlineBtn["Delete Newline<br/>transformVarName()"]
    
    SourceArea --> TextInput
    SourceArea --> Actions
    SourceArea --> DetectChip
    
    TextInput --> EventListener
    EventListener --> NewTextEvent
    EventListener --> KeyDown
    
    Actions --> SpeakBtn
    Actions --> CopyBtn
    Actions --> DelNewlineBtn
```

### Input Handling

The component handles three input modes identified by special text patterns in `handleNewText`:

1. **Selection Translate**: Regular text content.
2. **Input Translate**: Triggered by `[INPUT_TRANSLATE]` marker. Clears source text and focuses window [src/window/Translate/components/SourceArea/index.jsx:62-66]().
3. **Image Translate**: Triggered by `[IMAGE_TRANSLATE]` marker. Invokes `get_base64` and processes through OCR services (plugin or builtin) [src/window/Translate/components/SourceArea/index.jsx:67-146]().

### Text Processing Features

- **Delete Newline**: Removes line breaks and normalizes whitespace [src/window/Translate/components/SourceArea/index.jsx:416-430]().
- **Variable Name Transformation**: Converts between naming conventions (snake_case, camelCase, etc.) using `transformVarName()` [src/window/Translate/components/SourceArea/index.jsx:277-346]().
- **Dynamic Translation**: Triggers translation after 1-second delay when typing if `dynamic_translate` is enabled [src/window/Translate/components/SourceArea/index.jsx:262-275]().

### Language Detection

Language detection is triggered automatically using the `detect_language()` function [src/window/Translate/components/SourceArea/index.jsx:257-259](), which calls the `detect()` utility and updates `detectLanguageAtom`.

**Sources:** [src/window/Translate/components/SourceArea/index.jsx:1-478]()

## LanguageArea Component

The LanguageArea component provides language selection and swapping functionality:

```mermaid
graph LR
    SourceDropdown["Source Language<br/>Dropdown"]
    SwapButton["Swap Button<br/>BiTransferAlt"]
    TargetDropdown["Target Language<br/>Dropdown"]
    
    SourceDropdown --> SwapButton
    SwapButton --> TargetDropdown
    
    AutoOption["'auto' option"]
    LanguageList["languageList<br/>(utils/language.js)"]
    
    SourceDropdown --> AutoOption
    SourceDropdown --> LanguageList
    TargetDropdown --> LanguageList
```

### Language Swap Logic

The swap button implements intelligent switching [src/window/Translate/components/LanguageArea/index.jsx:77-97]():
- If source is not 'auto': Swaps source and target.
- If source is 'auto': Uses `detectLanguage` to determine the new target language.

### Language Persistence

When `translate_remember_language` is enabled, selections are persisted to configuration [src/window/Translate/components/LanguageArea/index.jsx:34-39]().

**Sources:** [src/window/Translate/components/LanguageArea/index.jsx:1-129]()

## TargetArea Component

TargetArea handles translation execution and result display. Multiple instances can be rendered for parallel translation.

### Translation Execution

The `translate()` function [src/window/Translate/components/TargetArea/index.jsx:163-317]() manages the lifecycle:

```mermaid
graph TD
    Start["translate()"]
    GenerateID["Generate nanoid<br/>translateID[index] = id"]
    CheckPlugin{"whetherPluginService()"}
    
    InvokePlugin["invoke_plugin()<br/>'translate'"]
    PluginExecute["func(sourceText, ...)<br/>plugin-based execution"]
    
    BuiltinExecute["builtinServices[name].translate()<br/>builtin-based execution"]
    
    HandleResult["setResult()<br/>setIsLoading(false)"]
    AutoCopy["Auto-copy check<br/>(index === 0)"]
    AddHistory["addToHistory()<br/>history.db"]
    
    Start --> GenerateID
    GenerateID --> CheckPlugin
    
    CheckPlugin -->|Plugin| InvokePlugin
    InvokePlugin --> PluginExecute
    
    CheckPlugin -->|Builtin| BuiltinExecute
    
    PluginExecute --> HandleResult
    BuiltinExecute --> HandleResult
    
    HandleResult --> AutoCopy
    HandleResult --> AddHistory
```

### Result Display Formats

The component renders two result formats:
1. **String Results**: Simple text in a read-only textarea [src/window/Translate/components/TargetArea/index.jsx:499-506]().
2. **Structured Results**: Detailed linguistic data including `pronunciations`, `explanations` (definitions), `associations` (synonyms), and example `sentence` blocks [src/window/Translate/components/TargetArea/index.jsx:507-614]().

### Auto-Copy Behavior

The first TargetArea instance (index 0) implements auto-copy based on the `translate_auto_copy` configuration [src/window/Translate/components/TargetArea/index.jsx:209-231,282-304](). Modes include `source`, `target`, and `source_target`.

**Sources:** [src/window/Translate/components/TargetArea/index.jsx:1-1076]()

## Component Interaction Flow

The following sequence diagram illustrates the data flow between components:

```mermaid
sequenceDiagram
    participant S as SourceArea
    participant L as LanguageArea
    participant T as TargetArea
    participant P as invoke_plugin()
    
    S->>S: handleNewText(text)
    S->>S: setSourceText(text)
    S->>S: detect_language(text)
    Note over S,T: Jotai Atoms: sourceTextAtom, detectLanguageAtom
    
    Note over T: useEffect triggers on atom changes
    T->>T: translate()
    T->>P: Call translation provider
    P-->>T: setResult(data)
    
    opt History Storage
        T->>T: addToHistory()
    end
```

**Sources:** [src/window/Translate/components/SourceArea/index.jsx:52-166](), [src/window/Translate/components/TargetArea/index.jsx:96-124,163-317]()

## Drag and Drop Reordering

The main Translate window wraps TargetArea instances in a `DragDropContext` from `react-beautiful-dnd` [src/window/Translate/index.jsx:291-339]().

- **`onDragEnd`**: Reorders the `translateServiceInstanceList` configuration [src/window/Translate/index.jsx:93-97]().
- **Persistence**: The new order is saved via the `useConfig` hook which updates the underlying `tauri-plugin-store`.

**Sources:** [src/window/Translate/index.jsx:86-97,291-339]()

## Action Buttons and Features

### SourceArea Actions
- **Speak**: Uses `useVoice` hook to perform TTS [src/window/Translate/components/SourceArea/index.jsx:180-212]().
- **Copy**: Writes source text to clipboard [src/window/Translate/components/SourceArea/index.jsx:404-415]().
- **Clear**: Resets `sourceTextAtom` [src/window/Translate/components/SourceArea/index.jsx:432-444]().

### TargetArea Actions
- **Speak**: TTS for translated text [src/window/Translate/components/TargetArea/index.jsx:341-368]().
- **Translate Back**: Reverses translation direction using the result as the new source [src/window/Translate/components/TargetArea/index.jsx:666-780]().
- **Collection**: Exports results to collection services (e.g., Anki, Eudic) [src/window/Translate/components/TargetArea/index.jsx:782-861]().

**Sources:** [src/window/Translate/components/SourceArea/index.jsx:387-471](), [src/window/Translate/components/TargetArea/index.jsx:631-861]()

---

# Page: Translation Services

# Translation Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/logo/geminipro.webp](public/logo/geminipro.webp)
- [src-tauri/src/server.rs](src-tauri/src/server.rs)
- [src/hooks/index.jsx](src/hooks/index.jsx)
- [src/hooks/useVoice.jsx](src/hooks/useVoice.jsx)
- [src/i18n/locales/en_US.json](src/i18n/locales/en_US.json)
- [src/i18n/locales/zh_CN.json](src/i18n/locales/zh_CN.json)
- [src/main.jsx](src/main.jsx)
- [src/services/recognize/baidu/index.jsx](src/services/recognize/baidu/index.jsx)
- [src/services/translate/alibaba/Config.jsx](src/services/translate/alibaba/Config.jsx)
- [src/services/translate/alibaba/index.jsx](src/services/translate/alibaba/index.jsx)
- [src/services/translate/baidu/Config.jsx](src/services/translate/baidu/Config.jsx)
- [src/services/translate/baidu/index.jsx](src/services/translate/baidu/index.jsx)
- [src/services/translate/baidu_field/Config.jsx](src/services/translate/baidu_field/Config.jsx)
- [src/services/translate/baidu_field/index.jsx](src/services/translate/baidu_field/index.jsx)
- [src/services/translate/bing/index.jsx](src/services/translate/bing/index.jsx)
- [src/services/translate/bing_dict/Config.jsx](src/services/translate/bing_dict/Config.jsx)
- [src/services/translate/bing_dict/index.jsx](src/services/translate/bing_dict/index.jsx)
- [src/services/translate/bing_dict/info.ts](src/services/translate/bing_dict/info.ts)
- [src/services/translate/caiyun/Config.jsx](src/services/translate/caiyun/Config.jsx)
- [src/services/translate/caiyun/index.jsx](src/services/translate/caiyun/index.jsx)
- [src/services/translate/caiyun/info.ts](src/services/translate/caiyun/info.ts)
- [src/services/translate/cambridge_dict/Config.jsx](src/services/translate/cambridge_dict/Config.jsx)
- [src/services/translate/cambridge_dict/index.jsx](src/services/translate/cambridge_dict/index.jsx)
- [src/services/translate/cambridge_dict/info.ts](src/services/translate/cambridge_dict/info.ts)
- [src/services/translate/chatglm/Config.jsx](src/services/translate/chatglm/Config.jsx)
- [src/services/translate/chatglm/index.jsx](src/services/translate/chatglm/index.jsx)
- [src/services/translate/deepl/Config.jsx](src/services/translate/deepl/Config.jsx)
- [src/services/translate/deepl/index.jsx](src/services/translate/deepl/index.jsx)
- [src/services/translate/geminipro/Config.jsx](src/services/translate/geminipro/Config.jsx)
- [src/services/translate/geminipro/index.jsx](src/services/translate/geminipro/index.jsx)
- [src/services/translate/geminipro/info.ts](src/services/translate/geminipro/info.ts)
- [src/services/translate/google/Config.jsx](src/services/translate/google/Config.jsx)
- [src/services/translate/google/index.jsx](src/services/translate/google/index.jsx)
- [src/services/translate/index.jsx](src/services/translate/index.jsx)
- [src/services/translate/niutrans/Config.jsx](src/services/translate/niutrans/Config.jsx)
- [src/services/translate/niutrans/index.jsx](src/services/translate/niutrans/index.jsx)
- [src/services/translate/ollama/Config.jsx](src/services/translate/ollama/Config.jsx)
- [src/services/translate/ollama/index.jsx](src/services/translate/ollama/index.jsx)
- [src/services/translate/openai/Config.jsx](src/services/translate/openai/Config.jsx)
- [src/services/translate/openai/index.jsx](src/services/translate/openai/index.jsx)
- [src/services/translate/tencent/Config.jsx](src/services/translate/tencent/Config.jsx)
- [src/services/translate/tencent/index.jsx](src/services/translate/tencent/index.jsx)
- [src/services/translate/tencent/info.ts](src/services/translate/tencent/info.ts)
- [src/services/translate/transmart/Config.jsx](src/services/translate/transmart/Config.jsx)
- [src/services/translate/transmart/index.jsx](src/services/translate/transmart/index.jsx)
- [src/services/translate/volcengine/Config.jsx](src/services/translate/volcengine/Config.jsx)
- [src/services/translate/volcengine/index.jsx](src/services/translate/volcengine/index.jsx)
- [src/services/translate/yandex/index.jsx](src/services/translate/yandex/index.jsx)
- [src/services/translate/youdao/Config.jsx](src/services/translate/youdao/Config.jsx)
- [src/services/translate/youdao/index.jsx](src/services/translate/youdao/index.jsx)
- [src/services/tts/lingva/Config.jsx](src/services/tts/lingva/Config.jsx)
- [src/services/tts/lingva/index.jsx](src/services/tts/lingva/index.jsx)
- [src/utils/env.js](src/utils/env.js)
- [src/window/Config/components/SideBar/index.jsx](src/window/Config/components/SideBar/index.jsx)
- [src/window/Config/pages/Hotkey/index.jsx](src/window/Config/pages/Hotkey/index.jsx)
- [src/window/Config/routes/index.jsx](src/window/Config/routes/index.jsx)

</details>



This page documents the translation service system in Pot Desktop, a crucial component that enables users to translate text through various providers. It covers the architecture of the translation service system, available built-in services, configuration patterns, and the plugin system for extending translation capabilities.

## Overview

The translation service system in Pot Desktop provides a modular and extensible way to integrate with numerous translation providers. It allows users to:

- Configure multiple translation services simultaneously.
- Create multiple instances of the same service with different configurations.
- Prioritize and reorder services via drag-and-drop.
- Extend the application with custom translation services via the `.potext` plugin system.

### Translation Service Architecture

The system bridges the frontend React UI with various translation backends (both built-in and external plugins).

```mermaid
flowchart TD
    subgraph "Frontend UI (React/Jotai)"
        MainWin["Translation Window"]
        ConfigWin["src/window/Config/pages/Service"]
    end

    subgraph "Service Management Layer"
        ServiceRegistry["Service Registry (translate_service_list)"]
        InstanceUtil["src/utils/service_instance.ts"]
        ConfigHook["src/hooks/useConfig.jsx"]
    end
    
    subgraph "Service Providers (src/services/translate/)"
        AI_Srv["AI Services (OpenAI, Gemini, Ollama)"]
        Dict_Srv["Dictionary Services (Cambridge, Bing Dict)"]
        Trad_Srv["Traditional APIs (Google, DeepL, Baidu)"]
        Plugin_Srv["External Plugins (.potext)"]
    end

    MainWin -->|"Invokes translate()"| ServiceRegistry
    ConfigWin -->|"Manages instances via"| InstanceUtil
    InstanceUtil -->|"Persists to"| ConfigHook
    ServiceRegistry --> AI_Srv
    ServiceRegistry --> Dict_Srv
    ServiceRegistry --> Trad_Srv
    ServiceRegistry --> Plugin_Srv
```

**Sources:** [src/window/Config/routes/index.jsx:1-51](), [src/services/translate/index.jsx:1-44](), [src/utils/service_instance.ts:1-51]()

## Supported Translation Services

Pot Desktop currently includes 22 built-in translation providers.

### Service Categories

| Category | Providers | Key Features |
| :--- | :--- | :--- |
| **AI Services** | OpenAI, Gemini Pro, Ollama, ChatGLM | Prompt-based, supports streaming [src/services/translate/openai/index.jsx:63-113]() |
| **Traditional** | Google, DeepL, Bing, Yandex, Baidu, Tencent, Alibaba, Volcengine, NiuTrans, Caiyun, Youdao | Fast, reliable API endpoints [src/services/translate/google/index.jsx:15-34]() |
| **Dictionaries** | Bing Dict, Cambridge Dict, ECDICT | Word-level details, pronunciations [src/services/translate/cambridge_dict/index.jsx:34-97]() |
| **Others** | Lingva, Transmart | Open-source or specialized engines [src/services/tts/lingva/index.jsx:3-20]() |

**Sources:** [src/services/translate/index.jsx:1-43](), [src/i18n/locales/en_US.json:129-137]()

## Service Configuration Patterns

Every translation service follows a standardized structure located in `src/services/translate/[provider_name]/`.

### Configuration Structure
1.  **`index.jsx`**: Contains the core `translate` function.
2.  **`Config.jsx`**: The React component for the settings UI.
3.  **`info.ts/js`**: Metadata including service name and supported languages.

### Service Instance Management
Each service instance is identified by a unique key. Since users can add multiple instances of the same service (e.g., two different OpenAI configurations), the system uses the `INSTANCE_NAME_CONFIG_KEY` to distinguish them [src/services/translate/openai/Config.jsx:16]().

```mermaid
sequenceDiagram
    participant UI as Config.jsx
    participant Hook as useConfig.jsx
    participant Store as tauri-plugin-store
    
    UI->>Hook: useConfig(instanceKey, defaultValues)
    Hook->>Store: Load JSON configuration
    Store-->>UI: Return config object
    UI->>UI: User edits API Key/Model
    UI->>Hook: setOpenaiConfig(newConfig)
    Hook->>Store: Persist updated JSON
```

**Sources:** [src/services/translate/openai/Config.jsx:25-48](), [src/hooks/useConfig.jsx:1-50]()

## Implementation Deep Dive

### AI Service: OpenAI Implementation
The OpenAI service (`src/services/translate/openai`) serves as the template for AI-based providers. It supports custom endpoints and prompt templates.

-   **Prompt Templating**: The service replaces `$text`, `$from`, and `$to` placeholders in the user-defined prompt [src/services/translate/openai/index.jsx:34-43]().
-   **Streaming**: If `stream` is enabled, it uses `window.fetch` and a `ReadableStream` reader to update the UI incrementally [src/services/translate/openai/index.jsx:63-113]().
-   **Compatibility**: It handles both standard OpenAI and Azure OpenAI API headers [src/services/translate/openai/index.jsx:45-54]().

### Traditional Service: Google Translate
The Google implementation demonstrates the standard REST API pattern.
-   **Endpoint**: Uses the `gtx` client endpoint [src/services/translate/google/index.jsx:15-34]().
-   **Dual Mode**: Automatically switches between "Translation Mode" (returning strings) and "Dictionary Mode" (returning an object with definitions and examples) based on the API response structure [src/services/translate/google/index.jsx:38-69]().

### Dictionary Service: Cambridge Dictionary
The Cambridge service uses web scraping via `DOMParser` because it lacks a public JSON API.
-   **Data Flow**: Fetches HTML -> Parses with `DOMParser` -> Extracts `.pr.entry-body__el` nodes [src/services/translate/cambridge_dict/index.jsx:55-56]().
-   **Media**: It also extracts pronunciation audio URLs and fetches them as blobs [src/services/translate/cambridge_dict/index.jsx:69-72]().

## Data Flow: Translation Request

```mermaid
flowchart LR
    subgraph "Input"
        Text["'Hello World'"]
        From["'en'"]
        To["'zh_cn'"]
    end

    subgraph "Core Logic (src/services/translate/)"
        Dispatch["index.jsx Dispatcher"]
        Provider["Provider.translate()"]
    end

    subgraph "Transport"
        TauriHttp["@tauri-apps/api/http"]
        Network["External API"]
    end

    Text --> Dispatch
    Dispatch --> Provider
    Provider -->|"fetch()"| TauriHttp
    TauriHttp --> Network
    Network -->|"Response"| Provider
    Provider -->|"Result String/Object"| Text
```

**Sources:** [src/services/translate/index.jsx:1-43](), [src/services/translate/openai/index.jsx:5-20](), [src/services/translate/google/index.jsx:15-34]()

## Service Configuration UI
The `Config.jsx` for each service utilizes `nextui-org/react` components. Common fields include:
-   **Instance Name**: Defined via `INSTANCE_NAME_CONFIG_KEY` [src/services/translate/openai/Config.jsx:98-114]().
-   **Test Connection**: A form submission triggers a test translation of "hello" to verify the API key [src/services/translate/openai/Config.jsx:82-93]().
-   **Help Links**: External documentation links opened via `tauri-apps/api/shell` [src/services/translate/openai/Config.jsx:118-125]().

**Sources:** [src/services/translate/openai/Config.jsx:1-125](), [src/services/translate/deepl/Config.jsx:1-161]()

---

# Page: Language Detection

# Language Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/lang_detect.rs](src-tauri/src/lang_detect.rs)
- [src/i18n/index.jsx](src/i18n/index.jsx)
- [src/i18n/locales/ko_KR.json](src/i18n/locales/ko_KR.json)
- [src/i18n/locales/nb_NO.json](src/i18n/locales/nb_NO.json)
- [src/i18n/locales/nn_NO.json](src/i18n/locales/nn_NO.json)
- [src/i18n/locales/tr_TR.json](src/i18n/locales/tr_TR.json)
- [src/utils/lang_detect.js](src/utils/lang_detect.js)
- [src/utils/language.ts](src/utils/language.ts)
- [src/window/Config/pages/Translate/index.jsx](src/window/Config/pages/Translate/index.jsx)

</details>



This document describes the language detection system in Pot Desktop, which automatically identifies the source language of text to be translated. Language detection is a critical component of the translation workflow, enabling automatic translation without manual language selection.

For information about the overall translation system architecture, see [Translation System](#4). For details on language selection UI components, see [Translation UI Components](#4.1).

## Overview

The language detection system provides seven detection engines: six external web-based services (Baidu, Tencent, Google, Bing, Yandex, NiuTrans) and one local Rust-based implementation using the `lingua` library. Users can select their preferred engine through the translation settings, with Baidu as the default. All engines return standardized language codes that integrate with Pot's internal language representation system defined in `language.ts`.

**Sources**: [src/utils/lang_detect.js:1-335](), [src-tauri/src/lang_detect.rs:1-87](), [src/window/Config/pages/Translate/index.jsx:20-128](), [src/utils/language.ts:3-34]()

## Detection Flow Architecture

The following diagram illustrates the flow from a detection request to the final standardized language code.

```mermaid
graph TD
    User["User Input Text"] --> Detect["detect(text)<br/>lang_detect.js"]
    Detect --> Config["store.get('translate_detect_engine')"]
    Config --> Switch["Engine Switch Statement"]
    
    Switch --> Baidu["baidu_detect(text)<br/>fanyi.baidu.com/langdetect"]
    Switch --> Tencent["tencent_detect(text)<br/>fanyi.qq.com/api/translate"]
    Switch --> Google["google_detect(text)<br/>translate.google.com"]
    Switch --> Bing["bing_detect(text)<br/>api-edge.cognitive.microsofttranslator.com"]
    Switch --> Yandex["yandex_detect(text)<br/>translate.yandex.net"]
    Switch --> NiuTrans["niutrans_detect(text)<br/>test.niutrans.com"]
    Switch --> Local["local_detect(text)<br/>invoke('lang_detect')"]
    
    Local --> RustCmd["lang_detect Tauri Command<br/>src-tauri/src/lang_detect.rs"]
    RustCmd --> Lingua["LanguageDetectorBuilder<br/>lingua crate"]
    
    Baidu --> Map["Language Code Mapping"]
    Tencent --> Map
    Google --> Map
    Bing --> Map
    Yandex --> Map
    NiuTrans --> Map
    Lingua --> Map
    
    Map --> Result["Standardized Language Code<br/>e.g., 'zh_cn', 'en', 'ja'"]
```

**Sources**: [src/utils/lang_detect.js:313-334](), [src-tauri/src/lang_detect.rs:31-86]()

## Detection Engines

### External API Engines

Each external engine uses a different web service API with its own language code format. The system maps these service-specific codes to Pot's internal standardized codes.

| Engine | API Endpoint | Method | Supported Languages | Notes |
|--------|--------------|--------|---------------------|-------|
| Baidu | `fanyi.baidu.com/langdetect` | POST | 28 languages | Default engine; no authentication required |
| Tencent | `fanyi.qq.com/api/translate` | POST | 20 languages | Extracts language from translation response |
| Google | `translate.google.com/translate_a/single` | GET | 24 languages | Uses gtx client for anonymous access |
| Bing | `api-edge.cognitive.microsofttranslator.com/detect` | POST | 28 languages | Requires auth token from edge.microsoft.com |
| Yandex | `translate.yandex.net/api/v1/tr.json/detect` | GET | 22 languages | Uses UUID-based request ID |
| NiuTrans | `test.niutrans.com/NiuTransServer/language` | GET | 30 languages | Most comprehensive language support |

**Sources**: [src/utils/lang_detect.js:7-334]()

### Local Detection Engine

The local engine provides offline language detection using the `lingua` library, eliminating dependency on external services and ensuring privacy.

**Implementation**: [src-tauri/src/lang_detect.rs:31-86]()

**Supported Languages** (22 total):
- Chinese, Japanese, English, Korean
- French, Spanish, German, Russian, Italian, Portuguese, Turkish
- Arabic, Vietnamese, Thai, Indonesian, Malay, Hindi, Mongolian
- Norwegian (Bokmål and Nynorsk), Persian, Ukrainian

**Initialization**: The detector is initialized at application startup via `init_lang_detect()` [src-tauri/src/lang_detect.rs:1-30](), which pre-builds the language model to reduce first-detection latency.

**Command Interface**: Exposed as the Tauri command `lang_detect` that accepts text and returns a language code string.

**Sources**: [src-tauri/src/lang_detect.rs:1-87]()

## Language Code Mapping System

Each detection engine returns language codes in its own format. The system maintains mapping dictionaries to convert these to Pot's standardized codes defined in `languageList`.

### Standardized Language Codes

Pot uses the following internal language code format (partial list):

| Language | Code | Alternative Codes |
|----------|------|-------------------|
| Simplified Chinese | `zh_cn` | - |
| Traditional Chinese | `zh_tw` | - |
| English | `en` | - |
| Japanese | `ja` | - |
| Korean | `ko` | - |
| Portuguese (Portugal) | `pt_pt` | - |
| Portuguese (Brazil) | `pt_br` | - |
| Mongolian | `mn_mo` | - |
| Mongolian (Cyrillic) | `mn_cy` | - |
| Norwegian Bokmål | `nb_no` | - |
| Norwegian Nynorsk | `nn_no` | - |

**Sources**: [src/utils/language.ts:3-34](), [src/i18n/locales/ko_KR.json:57-89]()

### Example Mapping: Baidu Engine

```javascript
const lang_map = {
    zh: 'zh_cn',
    cht: 'zh_tw',
    en: 'en',
    jp: 'ja',
    kor: 'ko',
    fra: 'fr',
    spa: 'es',
    ru: 'ru',
    de: 'de',
    it: 'it',
    tr: 'tr',
    pt: 'pt_pt',
    vie: 'vi',
    id: 'id',
    th: 'th',
    may: 'ms',
    ar: 'ar',
    hi: 'hi',
    nob: 'nb_no',
    nno: 'nn_no',
    per: 'fa',
    ukr: 'uk'
};
```

**Location**: [src/utils/lang_detect.js:8-31]()

Each detection function implements a similar mapping specific to its service's language codes. If the detected language is not in the mapping or detection fails, the system defaults to `'en'` (English).

**Sources**: [src/utils/lang_detect.js:8-307]()

## Configuration Interface

The following diagram bridges the Natural Language Space of user settings to the Code Entity Space.

```mermaid
graph LR
    subgraph "Natural Language Space (UI)"
        Setting["Translation Settings"]
        Label["'Language Identification Engine'"]
        Dropdown["Engine Selector Dropdown"]
    end
    
    subgraph "Code Entity Space (Frontend)"
        TranslateComponent["Translate.jsx<br/>src/window/Config/pages/Translate/index.jsx"]
        UseConfigHook["useConfig('translate_detect_engine')"]
        Store["tauri-plugin-store<br/>config.json"]
    end

    subgraph "Code Entity Space (Backend/Utils)"
        DetectJS["lang_detect.js<br/>src/utils/lang_detect.js"]
        RustCommand["lang_detect<br/>src-tauri/src/lang_detect.rs"]
    end
    
    Setting --> TranslateComponent
    Dropdown --> UseConfigHook
    UseConfigHook --> Store
    Store -.-> DetectJS
    DetectJS -- "invoke('lang_detect')" --> RustCommand
```

**Configuration Key**: `translate_detect_engine`
**Default Value**: `'baidu'`
**UI Location**: Translation Settings page

**Implementation**: [src/window/Config/pages/Translate/index.jsx:20-128]()

The configuration uses the `useConfig` hook pattern to bind the UI dropdown to the persistent configuration store:

```javascript
const [detectEngine, setDetectEngine] = useConfig('translate_detect_engine', 'baidu');
```

The dropdown menu provides options for all seven engines, with localized labels defined in the i18n system (e.g., `t('config.translate.baidu')`).

**Sources**: [src/window/Config/pages/Translate/index.jsx:105-129](), [src/i18n/locales/ko_KR.json:174-181]()

## Detection Engine Implementation Details

### Baidu Detection
- **API**: `https://fanyi.baidu.com/langdetect`
- **Method**: POST with form data (`Body.form`)
- **Request Body**: `{ query: text }`
- **Response**: `{ lan: "zh" }` (service-specific code)

**Implementation**: [src/utils/lang_detect.js:7-48]()

### Tencent Detection
- **API**: `https://fanyi.qq.com/api/translate`
- **Method**: POST with form data
- **Request Body**: `{ sourceText: text }`
- **Response**: `{ translate: { source: "zh" } }`

Extracts the detected language from the translation response's source field.

**Implementation**: [src/utils/lang_detect.js:50-88]()

### Google Detection
- **API**: `https://translate.google.com/translate_a/single`
- **Method**: GET with query parameters
- **Special Parameters**: `client: 'gtx'` for anonymous client access.
- **Response**: Array format where `result[2]` contains the detected language code.

**Implementation**: [src/utils/lang_detect.js:90-143]()

### Bing Detection
- **API**: `https://api-edge.cognitive.microsofttranslator.com/detect`
- **Method**: POST with JSON body
- **Authentication**: Requires a token fetched from `https://edge.microsoft.com/translate/auth` with a specific Edge User-Agent.
- **Request Body**: `[{ Text: text }]`

**Implementation**: [src/utils/lang_detect.js:232-307]()

### Yandex Detection
- **API**: `https://translate.yandex.net/api/v1/tr.json/detect`
- **Method**: GET with query parameters
- **Request Parameters**: `id` (UUID format), `srv: 'android'`, `text`.

**Implementation**: [src/utils/lang_detect.js:191-230]()

### NiuTrans Detection
- **API**: `https://test.niutrans.com/NiuTransServer/language`
- **Method**: GET with query parameters
- **Request Parameters**: `src_text`, `source: 'text'`, `time` (timestamp).

**Implementation**: [src/utils/lang_detect.js:145-189]()

### Local Detection (Rust)

```mermaid
graph TD
    Invoke["invoke('lang_detect', { text })"] --> Command["lang_detect Tauri Command<br/>src-tauri/src/lang_detect.rs"]
    Command --> Builder["LanguageDetectorBuilder::from_languages()"]
    Builder --> Languages["22 Language Enum Values"]
    Builder --> Detector["detector.detect_language_of(text)"]
    Detector --> Match["Match Language Enum"]
    Match --> Zh["Language::Chinese → 'zh_cn'"]
    Match --> Ja["Language::Japanese → 'ja'"]
    Match --> En["Language::English → 'en'"]
    Match --> Others["... 19 more languages"]
    Match --> Default["None → 'en'"]
```

**Crate**: `lingua` (language detection library)
**Architecture**: Statistical language detection using n-gram models.

**Initialization** [src-tauri/src/lang_detect.rs:1-30]():
- Called during application startup.
- Pre-builds detector with 22 languages.
- Warms up with "Hello Language" test string.

**Detection Command** [src-tauri/src/lang_detect.rs:31-86]():
- Returns `Ok(&str)` with language code.
- Falls back to `'en'` if detection fails.

**Sources**: [src-tauri/src/lang_detect.rs:1-87](), [src/utils/lang_detect.js:309-311]()

## Integration with Translation Workflow

Language detection is invoked as part of the translation pipeline when the source language is set to "auto" (automatic detection).

### Detection Trigger Points
1. **Selection Translation**: User selects text and triggers translation hotkey.
2. **Input Translation**: User types or pastes text in the translation window.
3. **Clipboard Translation**: Clipboard monitoring detects new text.

### Usage Pattern
The core `detect` function in `lang_detect.js` acts as the orchestrator, reading the user's preferred engine from the store and calling the corresponding engine function.

**Sources**: [src/utils/lang_detect.js:313-334]()

## Error Handling and Fallbacks

All detection functions implement error handling with a consistent fallback strategy:

1. **Network Errors**: If API request fails (`!res.ok`), return `'en'` (English).
2. **Response Parsing Errors**: If response format is unexpected or code is missing from `lang_map`, return `'en'`.
3. **Rust Command Failure**: The `lang_detect` command returns `Ok("en")` if `detector.detect_language_of(text)` returns `None`.

**Sources**: [src/utils/lang_detect.js:47, 87, 142, 188, 229, 306](), [src-tauri/src/lang_detect.rs:83-85]()

---

# Page: OCR and Recognition

# OCR and Recognition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/logo/eudic.png](public/logo/eudic.png)
- [src/services/collection/eudic/info.ts](src/services/collection/eudic/info.ts)
- [src/services/collection/index.jsx](src/services/collection/index.jsx)
- [src/services/recognize/index.jsx](src/services/recognize/index.jsx)
- [src/services/tts/index.jsx](src/services/tts/index.jsx)
- [src/window/Recognize/ControlArea/index.jsx](src/window/Recognize/ControlArea/index.jsx)
- [src/window/Recognize/TextArea/index.jsx](src/window/Recognize/TextArea/index.jsx)
- [src/window/Recognize/index.jsx](src/window/Recognize/index.jsx)

</details>



This page provides a technical overview of the OCR (Optical Character Recognition) and Recognition system in Pot Desktop. The OCR system enables users to extract text from images, screenshots, and visual sources, supporting both offline and online recognition services. For details about the user interface and interaction flow, see [Recognition UI and Workflow](#5.1). For specific information about individual recognition services and their implementation, see [Recognition Services](#5.2).

## System Architecture

The OCR and Recognition system in Pot Desktop follows a modular architecture where multiple recognition services are registered and made available through a central service registry. This design allows for easy extension and configuration of OCR capabilities.

**High-Level Component Architecture**

```mermaid
graph TB
    subgraph "User Triggers"
        OcrHotkey["OCR Recognize Hotkey"]
        OcrTranslateHotkey["OCR Translate Hotkey"]
        ExternalAPI["HTTP API<br/>127.0.0.1:port/ocr_recognize"]
    end

    subgraph "Screenshot Capture"
        ScreenshotWindow["Screenshot Window"]
        GetBase64["get_base64()<br/>Tauri command"]
        CacheFile["pot_screenshot_cut.png"]
    end

    subgraph "Recognition Window - src/window/Recognize"
        RecognizeIndex["index.jsx<br/>Main container"]
        ImageArea["ImageArea/index.jsx<br/>base64Atom"]
        TextArea["TextArea/index.jsx<br/>textAtom"]
        ControlArea["ControlArea/index.jsx<br/>currentServiceInstanceKeyAtom"]
    end

    subgraph "Recognition Services"
        ServiceRegistry["src/services/recognize/index.jsx<br/>Service implementations"]
        PluginSystem["invoke_plugin('recognize')<br/>src/utils/invoke_plugin"]
        BuiltinServices["Built-in OCR services<br/>system, tesseract, etc."]
        PluginServices["Plugin OCR services<br/>.potext packages"]
    end

    subgraph "Output Actions"
        DisplayText["Display in TextArea"]
        AutoCopy["Auto-copy to clipboard<br/>recognize_auto_copy"]
        TranslateAPI["POST /translate<br/>HTTP API call"]
    end

    OcrHotkey --> ScreenshotWindow
    OcrTranslateHotkey --> ScreenshotWindow
    ExternalAPI --> CacheFile
    
    ScreenshotWindow --> GetBase64
    GetBase64 --> ImageArea
    CacheFile --> GetBase64
    
    ImageArea --> RecognizeIndex
    TextArea --> RecognizeIndex
    ControlArea --> RecognizeIndex
    
    RecognizeIndex --> ServiceRegistry
    ServiceRegistry --> BuiltinServices
    ServiceRegistry --> PluginSystem
    PluginSystem --> PluginServices
    
    BuiltinServices --> TextArea
    PluginServices --> TextArea
    TextArea --> DisplayText
    DisplayText --> AutoCopy
    DisplayText --> TranslateAPI
```

Sources:
- [src/window/Recognize/index.jsx:1-158]()
- [src/window/Recognize/TextArea/index.jsx:20-132]()
- [src/window/Recognize/ControlArea/index.jsx:23-50]()
- [src/services/recognize/index.jsx:1-31]()

## Recognition Capabilities

Pot Desktop supports multiple categories of OCR services through a unified service interface. Services are categorized into built-in modules and external plugins.

**Service Categories and Implementation**

| Category | Services | Implementation Location | Configuration |
|----------|----------|------------------------|---------------|
| **System OCR (Offline)** | Windows.Media.OCR, Apple Vision Framework | [src/services/recognize/system.js]() | `recognize_service_list` config |
| **Local OCR (Offline)** | Tesseract OCR | [src/services/recognize/tesseract.js]() | `recognize_service_list` config |
| **Online API Services** | Baidu, Tencent, Volcengine, iFlytek | [src/services/recognize/index.jsx:19-30]() | Per-service credentials in store |
| **Specialized Recognition** | QR Code, LaTeX | [src/services/recognize/index.jsx:24-31]() | `recognize_service_list` config |
| **Plugin-based** | Custom .potext packages | `plugins/recognize/` directory | [src/window/Recognize/index.jsx:60-81]() |

**Service Selection and Invocation**

```mermaid
graph LR
    ControlArea["ControlArea/index.jsx<br/>currentServiceInstanceKeyAtom"] --> ServiceType{getServiceSouceType?}
    
    ServiceType -->|"ServiceSourceType.BUILTIN"| BuiltinPath["builtinServices[serviceName].recognize()"]
    ServiceType -->|"ServiceSourceType.PLUGIN"| PluginPath["invoke_plugin('recognize', serviceName)"]
    
    BuiltinPath --> Execute["Execute recognition"]
    PluginPath --> Execute
    
    Execute --> TextArea["TextArea/index.jsx<br/>setText(result)"]
```

Sources:
- [src/window/Recognize/TextArea/index.jsx:49-130]()
- [src/window/Recognize/ControlArea/index.jsx:23-50]()
- [src/services/recognize/index.jsx:1-31]()

## Recognition Execution Workflow

The recognition process follows a reactive pattern using Jotai atoms for state management. The `TextArea` component monitors changes to the image and service configuration to trigger recognition.

**Complete Recognition Flow**

```mermaid
sequenceDiagram
    participant ImageArea as "ImageArea<br/>base64Atom"
    participant TextArea as "TextArea<br/>recognizeFlagAtom trigger"
    participant ServiceCheck as "Service Type Check<br/>getServiceSouceType()"
    participant BuiltinExec as "Built-in Execution<br/>builtinServices[name].recognize()"
    participant PluginExec as "Plugin Execution<br/>invoke_plugin('recognize')"
    participant Output as "Text Output<br/>setText(result)"
    participant Actions as "Post-Recognition Actions"

    ImageArea->>TextArea: base64 updated (useEffect dependency)
    TextArea->>ServiceCheck: Check service type
    
    alt ServiceSourceType.PLUGIN
        ServiceCheck->>PluginExec: invoke_plugin('recognize', name)
        PluginExec->>Output: setText(v)
    else ServiceSourceType.BUILTIN
        ServiceCheck->>BuiltinExec: builtinServices[name].recognize()
        BuiltinExec->>Output: setText(v)
    end
    
    alt recognize_delete_newline enabled
        Actions->>Actions: v.replace(/\-\s+/g, '').replace(/\s+/g, ' ')
    end
    
    alt recognize_auto_copy enabled
        Actions->>Actions: writeText(v)
    end
```

**Key State Atoms**

The recognition system uses several Jotai atoms for reactive state management:

| Atom | Location | Purpose |
|------|----------|---------|
| `base64Atom` | [src/window/Recognize/ImageArea/index.jsx:17]() | Stores base64-encoded screenshot |
| `textAtom` | [src/window/Recognize/TextArea/index.jsx:20]() | Stores recognized text result |
| `recognizeFlagAtom` | [src/window/Recognize/ControlArea/index.jsx:25]() | Trigger for re-recognition |
| `currentServiceInstanceKeyAtom` | [src/window/Recognize/ControlArea/index.jsx:23]() | Currently selected service |
| `languageAtom` | [src/window/Recognize/ControlArea/index.jsx:24]() | Target recognition language |
| `pluginListAtom` | [src/window/Recognize/index.jsx:19]() | Available plugin services |

Sources:
- [src/window/Recognize/TextArea/index.jsx:20-132]()
- [src/window/Recognize/ControlArea/index.jsx:23-50]()
- [src/window/Recognize/index.jsx:19-20]()

## Plugin System for OCR

The OCR system is extensible through plugins. These are loaded dynamically from the application's configuration directory.

**Plugin Loading and Registration**

```mermaid
graph TB
    AppConfig["AppConfig Directory"]
    RecognizePlugins["plugins/recognize/"]
    LoadPlugin["loadPluginList()<br/>src/window/Recognize/index.jsx:60-81"]
    
    subgraph "Plugin Package"
        InfoJSON["info.json<br/>metadata & config"]
        IconFile["icon file"]
    end
    
    PluginListAtom["pluginListAtom"]
    ServiceList["ControlArea Dropdown"]
    
    AppConfig --> RecognizePlugins
    RecognizePlugins --> LoadPlugin
    LoadPlugin --> InfoJSON
    InfoJSON --> PluginListAtom
    PluginListAtom --> ServiceList
```

When a plugin service is selected, the recognition is executed via `invoke_plugin`. The system retrieves the specific recognition function and utility set provided by the plugin framework.

Sources:
- [src/window/Recognize/index.jsx:60-81]()
- [src/window/Recognize/TextArea/index.jsx:55-60]()

## Configuration and State Management

The OCR system uses several configuration keys stored via `tauri-plugin-store`. The window lifecycle is managed through event listeners for `tauri://blur` and `tauri://focus` to handle automatic closing behaviors.

**Recognition Configuration Keys**

| Config Key | Type | Default | Purpose |
|------------|------|---------|---------|
| `recognize_service_list` | Array | `['system', 'tesseract']` | List of enabled service instances |
| `recognize_language` | String | `'auto'` | Default recognition language |
| `recognize_auto_copy` | Boolean | `false` | Auto-copy text to clipboard |
| `recognize_delete_newline` | Boolean | `false` | Post-process text to remove line breaks |
| `recognize_close_on_blur` | Boolean | `false` | Close window when it loses focus |

Sources:
- [src/window/Recognize/index.jsx:23-57]()
- [src/window/Recognize/TextArea/index.jsx:25-30]()
- [src/window/Recognize/ControlArea/index.jsx:30-31]()

---

# Page: Recognition UI and Workflow

# Recognition UI and Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/screenshot.rs](src-tauri/src/screenshot.rs)
- [src/window/Recognize/ControlArea/index.jsx](src/window/Recognize/ControlArea/index.jsx)
- [src/window/Recognize/ImageArea/index.jsx](src/window/Recognize/ImageArea/index.jsx)
- [src/window/Recognize/TextArea/index.jsx](src/window/Recognize/TextArea/index.jsx)
- [src/window/Recognize/index.jsx](src/window/Recognize/index.jsx)
- [src/window/Screenshot/index.jsx](src/window/Screenshot/index.jsx)
- [src/window/Translate/components/LanguageArea/index.jsx](src/window/Translate/components/LanguageArea/index.jsx)
- [src/window/Translate/components/SourceArea/index.jsx](src/window/Translate/components/SourceArea/index.jsx)
- [src/window/Translate/components/TargetArea/index.jsx](src/window/Translate/components/TargetArea/index.jsx)
- [src/window/Translate/index.jsx](src/window/Translate/index.jsx)

</details>



This document provides a technical overview of the Optical Character Recognition (OCR) functionality in Pot Desktop, focusing on the user interface components and the screenshot-to-OCR data pipeline.

## 1. OCR System Overview

The OCR system is primarily housed in the `Recognize` window. It provides a specialized UI for image visualization, text extraction, and post-processing operations, supporting multiple engines including system-native OCR, Tesseract, and third-party plugin services.

### Component Architecture

```mermaid
graph TD
    subgraph "RecognizeWindow [src/window/Recognize/index.jsx]"
        RW["Recognize Window Component"]
        IA["ImageArea [src/window/Recognize/ImageArea/index.jsx]"]
        TA["TextArea [src/window/Recognize/TextArea/index.jsx]"]
        CA["ControlArea [src/window/Recognize/ControlArea/index.jsx]"]
        
        RW --> IA
        RW --> TA
        RW --> CA
    end
    
    subgraph "Jotai State Management"
        BA["base64Atom"]
        TXA["textAtom"]
        LA["languageAtom"]
        CSA["currentServiceInstanceKeyAtom"]
        RA["recognizeFlagAtom"]
    end
    
    subgraph "Backend/Native Space"
        SC["screenshot.rs::screenshot"]
        IC["cmd.rs::cut_image"]
        B64["cmd.rs::get_base64"]
    end
    
    IA -- "subscribes" --> BA
    TA -- "subscribes" --> TXA
    CA -- "controls" --> LA
    CA -- "controls" --> CSA
    CA -- "triggers" --> RA
    
    SC --> IC
    IC --> B64
    B64 -- "event: new_image" --> IA
    
    TA -- "triggers OCR via" --> CSA
    TA -- "triggers OCR via" --> LA
    TA -- "triggers OCR via" --> RA
    TA -- "updates" --> TXA
```

Sources:
- [src/window/Recognize/index.jsx:108-157]()
- [src/window/Recognize/ImageArea/index.jsx:12-45]()
- [src/window/Recognize/TextArea/index.jsx:20-132]()
- [src/window/Recognize/ControlArea/index.jsx:23-51]()
- [src-tauri/src/screenshot.rs:4-30]()

## 2. OCR Workflow Process

The OCR functionality follows a specific pipeline from the initial screenshot capture to the final text extraction.

### Screenshot to Recognition Pipeline

```mermaid
sequenceDiagram
    participant User
    participant SW as "Screenshot Window"
    participant RS as "screenshot.rs"
    participant CMD as "cmd.rs"
    participant RW as "Recognize Window"
    participant OCR as "OCR Service (Built-in/Plugin)"
    
    User->>SW: Drag selection area
    SW->>CMD: invoke("cut_image", {left, top, width, height})
    CMD->>CMD: Crop pot_screenshot.png
    SW->>RW: emit("success") / emit("new_image")
    RW->>CMD: invoke("get_base64")
    CMD-->>RW: base64 string
    RW->>RW: Update base64Atom
    Note over RW: TextArea useEffect triggers
    RW->>OCR: Call recognize(base64, lang)
    OCR-->>RW: Return text string
    RW->>RW: Update textAtom
```

Sources:
- [src/window/Screenshot/index.jsx:76-97]()
- [src/window/Recognize/ImageArea/index.jsx:20-30]()
- [src/window/Recognize/TextArea/index.jsx:38-132]()
- [src-tauri/src/screenshot.rs:4-30]()

## 3. UI Components

### 3.1 Recognize Window
The root component for OCR tasks. It manages the window lifecycle, including "close on blur" logic and "always on top" (pinning) states [src/window/Recognize/index.jsx:23-51](). It initializes the plugin list and service configurations on mount [src/window/Recognize/index.jsx:60-97]().

### 3.2 ImageArea Component
Displays the captured image using a Base64 data URI [src/window/Recognize/ImageArea/index.jsx:58]().
- **Native Integration**: Listens for the `new_image` event to refresh the display [src/window/Recognize/ImageArea/index.jsx:40-42]().
- **Copy Feature**: Invokes the native `copy_img` command, passing the natural dimensions of the image [src/window/Recognize/ImageArea/index.jsx:68-73]().

### 3.3 TextArea Component
The primary logic engine for text recognition. It monitors the `base64Atom` and service configuration atoms to trigger OCR [src/window/Recognize/TextArea/index.jsx:38-47]().
- **Service Invocation**: Distinguishes between `ServiceSourceType.PLUGIN` and internal `builtinServices` [src/window/Recognize/TextArea/index.jsx:49-130]().
- **Text Cleaning**: If `recognize_delete_newline` is enabled, it uses regex to remove hyphens and collapse whitespace [src/window/Recognize/TextArea/index.jsx:63-65]().
- **Post-Process**: Handles `autoCopy` logic and system notifications upon successful recognition [src/window/Recognize/TextArea/index.jsx:68-77]().

### 3.4 ControlArea Component
Provides the interactive controls at the bottom of the window.
- **Service/Language Selection**: Uses NextUI Dropdowns to switch the active `currentServiceInstanceKeyAtom` and `languageAtom` [src/window/Recognize/ControlArea/index.jsx:55-146]().
- **External Trigger**: The "Translate" button sends the recognized text to the local HTTP server (port 60828 by default) to open the main Translation window [src/window/Recognize/ControlArea/index.jsx:160-177]().

Sources:
- [src/window/Recognize/index.jsx:108-157]()
- [src/window/Recognize/ImageArea/index.jsx:46-81]()
- [src/window/Recognize/TextArea/index.jsx:134-218]()
- [src/window/Recognize/ControlArea/index.jsx:52-179]()

## 4. State Management with Jotai

The recognition workflow is highly reactive, relying on Jotai atoms to synchronize state across split-pane components.

| Atom Name | Source File | Purpose |
| :--- | :--- | :--- |
| `base64Atom` | `ImageArea/index.jsx` | Holds the raw image data for display and OCR input. |
| `textAtom` | `TextArea/index.jsx` | Holds the final string returned by the OCR engine. |
| `languageAtom` | `ControlArea/index.jsx` | The target language for recognition (e.g., 'zh_cn', 'en'). |
| `currentServiceInstanceKeyAtom` | `ControlArea/index.jsx` | The unique key for the selected OCR service instance. |
| `recognizeFlagAtom` | `ControlArea/index.jsx` | A toggle used to manually re-trigger recognition. |

Sources:
- [src/window/Recognize/ImageArea/index.jsx:12]()
- [src/window/Recognize/TextArea/index.jsx:20]()
- [src/window/Recognize/ControlArea/index.jsx:23-25]()

## 5. Recognition Pipeline Detail

When `TextArea` detects a change in input state, it executes the following logic:

1.  **Identity Verification**: Generates a `nanoid` for the request to prevent race conditions (ensures late-arriving results from previous requests are ignored) [src/window/Recognize/TextArea/index.jsx:51-52]().
2.  **Plugin Check**: Checks `getServiceSouceType(currentServiceInstanceKey)`.
    *   **If Plugin**: Calls `invoke_plugin('recognize', ...)` to get the WASM/JS function and utils [src/window/Recognize/TextArea/index.jsx:55]().
    *   **If Built-in**: Accesses the service directly from `builtinServices` [src/window/Recognize/TextArea/index.jsx:92]().
3.  **Execution**: Calls the `recognize` function with the base64 image and the mapped language code [src/window/Recognize/TextArea/index.jsx:56-59]().
4.  **Clipboard**: If `autoCopy` is true, it calls `@tauri-apps/api/clipboard/writeText` [src/window/Recognize/TextArea/index.jsx:69]().

Sources:
- [src/window/Recognize/TextArea/index.jsx:38-132]()
- [src/utils/service_instance.js:1-50]()

## 6. OCR Configuration Options

| Setting | Default | Description |
| :--- | :--- | :--- |
| `recognize_auto_copy` | `false` | Automatically copy recognized text to clipboard. |
| `recognize_delete_newline` | `false` | Remove line breaks and normalize spaces in output. |
| `recognize_hide_window` | `false` | Hide the recognize window immediately after capture. |
| `recognize_close_on_blur` | `false` | Close the window when focus is lost. |
| `recognize_language` | `'auto'` | Default language for the OCR engine. |
| `recognize_service_list` | `['system', 'tesseract']` | List of active recognition service instances. |

Sources:
- [src/window/Recognize/TextArea/index.jsx:25-27]()
- [src/window/Recognize/index.jsx:55-57]()
- [src/window/Recognize/ControlArea/index.jsx:30-31]()

---

# Page: Recognition Services

# Recognition Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/logo/eudic.png](public/logo/eudic.png)
- [public/logo/iflytek.png](public/logo/iflytek.png)
- [public/logo/niutrans.svg](public/logo/niutrans.svg)
- [public/logo/qrcode.svg](public/logo/qrcode.svg)
- [public/logo/simple_latex.png](public/logo/simple_latex.png)
- [public/logo/tencent_cloud.png](public/logo/tencent_cloud.png)
- [public/tesseract-core-simd-lstm.wasm.js](public/tesseract-core-simd-lstm.wasm.js)
- [public/worker.min.js](public/worker.min.js)
- [src-tauri/resources/ocr-aarch64-apple-darwin](src-tauri/resources/ocr-aarch64-apple-darwin)
- [src-tauri/resources/ocr-x86_64-apple-darwin](src-tauri/resources/ocr-x86_64-apple-darwin)
- [src-tauri/src/system_ocr.rs](src-tauri/src/system_ocr.rs)
- [src/services/collection/eudic/info.ts](src/services/collection/eudic/info.ts)
- [src/services/collection/index.jsx](src/services/collection/index.jsx)
- [src/services/recognize/baidu/info.ts](src/services/recognize/baidu/info.ts)
- [src/services/recognize/baidu_accurate/index.jsx](src/services/recognize/baidu_accurate/index.jsx)
- [src/services/recognize/baidu_accurate/info.ts](src/services/recognize/baidu_accurate/info.ts)
- [src/services/recognize/baidu_img/Config.jsx](src/services/recognize/baidu_img/Config.jsx)
- [src/services/recognize/baidu_img/index.jsx](src/services/recognize/baidu_img/index.jsx)
- [src/services/recognize/baidu_img/info.ts](src/services/recognize/baidu_img/info.ts)
- [src/services/recognize/iflytek/Config.jsx](src/services/recognize/iflytek/Config.jsx)
- [src/services/recognize/iflytek/index.jsx](src/services/recognize/iflytek/index.jsx)
- [src/services/recognize/iflytek/info.ts](src/services/recognize/iflytek/info.ts)
- [src/services/recognize/iflytek_intsig/Config.jsx](src/services/recognize/iflytek_intsig/Config.jsx)
- [src/services/recognize/iflytek_intsig/index.jsx](src/services/recognize/iflytek_intsig/index.jsx)
- [src/services/recognize/iflytek_intsig/info.ts](src/services/recognize/iflytek_intsig/info.ts)
- [src/services/recognize/iflytek_latex/index.jsx](src/services/recognize/iflytek_latex/index.jsx)
- [src/services/recognize/iflytek_latex/info.ts](src/services/recognize/iflytek_latex/info.ts)
- [src/services/recognize/index.jsx](src/services/recognize/index.jsx)
- [src/services/recognize/qrcode/Config.jsx](src/services/recognize/qrcode/Config.jsx)
- [src/services/recognize/qrcode/index.jsx](src/services/recognize/qrcode/index.jsx)
- [src/services/recognize/qrcode/info.ts](src/services/recognize/qrcode/info.ts)
- [src/services/recognize/simple_latex/index.jsx](src/services/recognize/simple_latex/index.jsx)
- [src/services/recognize/simple_latex/info.ts](src/services/recognize/simple_latex/info.ts)
- [src/services/recognize/system/index.jsx](src/services/recognize/system/index.jsx)
- [src/services/recognize/system/info.ts](src/services/recognize/system/info.ts)
- [src/services/recognize/tencent/index.jsx](src/services/recognize/tencent/index.jsx)
- [src/services/recognize/tencent/info.ts](src/services/recognize/tencent/info.ts)
- [src/services/recognize/tencent_accurate/index.jsx](src/services/recognize/tencent_accurate/index.jsx)
- [src/services/recognize/tencent_accurate/info.ts](src/services/recognize/tencent_accurate/info.ts)
- [src/services/recognize/tencent_img/info.ts](src/services/recognize/tencent_img/info.ts)
- [src/services/recognize/tesseract/index.jsx](src/services/recognize/tesseract/index.jsx)
- [src/services/recognize/tesseract/info.ts](src/services/recognize/tesseract/info.ts)
- [src/services/recognize/volcengine/index.jsx](src/services/recognize/volcengine/index.jsx)
- [src/services/recognize/volcengine/info.ts](src/services/recognize/volcengine/info.ts)
- [src/services/recognize/volcengine_multi_lang/index.jsx](src/services/recognize/volcengine_multi_lang/index.jsx)
- [src/services/recognize/volcengine_multi_lang/info.ts](src/services/recognize/volcengine_multi_lang/info.ts)
- [src/services/tts/index.jsx](src/services/tts/index.jsx)

</details>



Recognition Services in Pot Desktop provide Optical Character Recognition (OCR) functionality that extracts text from images, screenshots, and files. This component supports both built-in and plugin-based OCR services with a unified configuration interface.

## Architecture Overview

Recognition Services are organized into a modular system that supports multiple OCR providers. The system bridges the gap between the high-level UI and low-level implementations (local binaries or cloud APIs).

### Data Flow and Service Mapping

```mermaid
graph TD
    subgraph "Frontend Space (React/Jotai)"
        UI["Recognize Window<br/>(src/window/Recognize)"]
        ServiceIndex["Service Dispatcher<br/>(src/services/recognize/index.jsx)"]
    end

    subgraph "Recognition Service Implementation Space"
        System["System OCR Wrapper<br/>(src/services/recognize/system/index.jsx)"]
        Tesseract["Tesseract.js Wrapper<br/>(src/services/recognize/tesseract/index.jsx)"]
        CloudOCR["Cloud OCR Providers<br/>(Baidu, Tencent, Volcengine)"]
    end

    subgraph "Native / External Space"
        RustCore["Rust Backend<br/>(src-tauri/src/system_ocr.rs)"]
        WinSDK["Windows.Media.Ocr"]
        MacBin["Apple Vision Binary<br/>(resources/ocr-arch-apple-darwin)"]
        LinuxBin["Tesseract Binary"]
        WasmWorker["Tesseract WASM Worker<br/>(public/worker.min.js)"]
    end

    UI -- "base64 image" --> ServiceIndex
    ServiceIndex -- "invoke" --> System
    ServiceIndex -- "import" --> Tesseract
    ServiceIndex -- "HTTP Fetch" --> CloudOCR

    System -- "tauri::invoke('system_ocr')" --> RustCore
    RustCore -- "WinRT" --> WinSDK
    RustCore -- "Command::new" --> MacBin
    RustCore -- "Command::new" --> LinuxBin
    
    Tesseract -- "Worker API" --> WasmWorker
```

Sources: [src/services/recognize/index.jsx:1-32](), [src/services/recognize/system/index.jsx:83-108](), [src-tauri/src/system_ocr.rs:3-151](), [src/services/recognize/tesseract/index.jsx:4-17]()

## Built-in Recognition Services

Pot Desktop includes a wide variety of recognition services, categorized by their execution environment:

| Service | Type | Key Code Entity | Implementation Detail |
|---------|------|-----------------|-----------------------|
| **System OCR** | Local | `system_ocr` (Rust) | Uses native OS APIs (WinRT/Vision/Tesseract) |
| **Tesseract** | Local | `Tesseract.recognize` | Runs in browser via WASM (`worker.min.js`) |
| **Baidu OCR** | Cloud | `baidu_ocr` | Standard, Accurate, and Image variants |
| **Tencent OCR** | Cloud | `tencent_ocr` | Standard, Accurate, and Image variants |
| **Volcengine** | Cloud | `volcengine_ocr` | Uses `CryptoJS` for V4 signing |
| **Iflytek** | Cloud | `iflytek_ocr` | Includes LaTeX formula recognition |
| **Specialized** | Local/API | `qrcode` / `simple_latex` | QR decoding and formula extraction |

Sources: [src/services/recognize/index.jsx:1-31](), [src/services/recognize/tesseract/index.jsx:7-11](), [src/services/recognize/volcengine/index.jsx:31-130]()

## Implementation Details

### 1. System OCR (Cross-Platform)
The `system_ocr` implementation is a platform-specific Rust command. It handles the retrieval of screenshots from the cache directory and processes them using the most efficient native method available.

*   **Windows**: Utilizes `windows::Media::Ocr::OcrEngine` for high-performance, offline recognition [src-tauri/src/system_ocr.rs:4-61]().
*   **macOS**: Executes a bundled Swift-based binary (`ocr-aarch64-apple-darwin` or `ocr-x86_64-apple-darwin`) that interfaces with Apple's Vision framework [src-tauri/src/system_ocr.rs:64-104]().
*   **Linux**: Attempts to call the system's `tesseract` binary directly [src-tauri/src/system_ocr.rs:107-151]().

The frontend `system/index.jsx` manages language code mapping (e.g., converting `zh_cn` to `chi_sim` for Linux or `zh-CN` for Windows) [src/services/recognize/system/index.jsx:7-81]().

### 2. Tesseract.js (WASM)
For environments where native OCR is unavailable or as a fallback, the application uses Tesseract.js. It is configured to use local WASM assets to ensure offline capability and privacy.
*   **Worker Path**: `/worker.min.js` [src/services/recognize/tesseract/index.jsx:8]()
*   **Core Path**: `/tesseract-core-simd-lstm.wasm.js` [src/services/recognize/tesseract/index.jsx:9]()

### 3. Cloud OCR (Volcengine Example)
Cloud services like Volcengine require complex request signing. The implementation uses `CryptoJS` to generate HMAC-SHA256 signatures for the `Authorization` header, following the AWS-style V4 signing process [src/services/recognize/volcengine/index.jsx:100-130]().

## Configuration and Service Instances

Recognition services are managed as "instances". Each instance has a unique configuration stored via `useConfig`.

```mermaid
graph LR
    subgraph "Configuration Space"
        Config["useConfig Hook<br/>(src/hooks/useConfig.js)"]
        Store["tauri-plugin-store"]
    end

    subgraph "Service Instance (e.g., Baidu)"
        ConfigUI["Config Component<br/>(src/services/recognize/baidu_img/Config.jsx)"]
        InstanceName["INSTANCE_NAME_CONFIG_KEY"]
        Credentials["appid / secret"]
    end

    ConfigUI --> Config
    Config --> Store
    ConfigUI -- "Test Action" --> RecognizeFn["recognize() function"]
```

### Testing and Validation
Every configuration component (e.g., `BaiduImg/Config.jsx`) includes a test mechanism. It attempts to recognize a hardcoded base64 transparent pixel or sample image to verify the `appid` and `secret` before saving [src/services/recognize/baidu_img/Config.jsx:34-49]().

Sources: [src/services/recognize/baidu_img/Config.jsx:12-23](), [src/services/recognize/volcengine/index.jsx:4-7]()

## Service Selection and Dispatching
The `src/services/recognize/index.jsx` file acts as the central registry. It exports all available services, which are then dynamically loaded by the `Recognize` window based on the user's enabled service list.

```javascript
// src/services/recognize/index.jsx
export const system = _system;
export const tesseract = _tesseract;
export const baidu_ocr = _baidu_ocr;
// ...
```

When a recognition is triggered, the `recognize` function of the chosen service is called with the `base64` image data and the target `language` [src/services/recognize/tesseract/index.jsx:4](), [src/services/recognize/system/index.jsx:6]().

Sources: [src/services/recognize/index.jsx:17-31](), [src/services/recognize/tesseract/index.jsx:4](), [src/services/recognize/system/index.jsx:6]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/cmd.rs](src-tauri/src/cmd.rs)
- [src/App.jsx](src/App.jsx)
- [src/hooks/useConfig.jsx](src/hooks/useConfig.jsx)
- [src/utils/index.js](src/utils/index.js)
- [src/utils/store.js](src/utils/store.js)
- [src/window/Config/pages/General/index.jsx](src/window/Config/pages/General/index.jsx)

</details>



## Purpose and Scope

This document describes the configuration system architecture in Pot Desktop, including persistent storage mechanisms, Rust and JavaScript APIs, configuration categories, and service instance management patterns. The system uses `tauri-plugin-store` for JSON-based persistent storage with thread-safe access patterns.

For UI implementation of service configuration, see [Service Management](#6.2). For backup and restore operations, see [Backup and Restore](#6.3). For detailed UI components, see [Application Settings](#6.1).

## Architecture Overview

The configuration system implements a persistent key-value store with synchronized access across the Rust backend and React frontend. Configuration is stored in a single JSON file and accessed through the `StoreWrapper` state manager.

```mermaid
graph TB
    subgraph Storage["Configuration Storage"]
        ConfigFile["config.json<br/>Platform-specific config dir"]
        PluginStore["tauri_plugin_store::Store<Wry>"]
    end
    
    subgraph RustAPI["Rust Backend API"]
        StoreWrapper["StoreWrapper(Mutex<Store>)"]
        GetFn["get(key: &str)<br/>→ Option<Value>"]
        SetFn["set<T>(key, value)<br/>Auto-saves"]
        InitConfig["init_config(app)<br/>Load/create store"]
        ReloadStore["reload_store()<br/>Force disk sync"]
    end
    
    subgraph FrontendAPI["Frontend Access"]
        UseConfig["useConfig(key, default)<br/>React Hook"]
        StoreUtils["store.get()/set()<br/>Direct access"]
        InitStore["initStore()<br/>FS Watcher Setup"]
    end
    
    subgraph Categories["Configuration Categories"]
        General["General<br/>theme, language, proxy"]
        Translation["Translation<br/>languages, window"]
        Recognition["Recognition<br/>OCR settings"]
        ServiceInstances["Service Instances<br/>name@instanceKey"]
        Hotkeys["Hotkeys<br/>global shortcuts"]
    end
    
    ConfigFile --> PluginStore
    PluginStore --> StoreWrapper
    StoreWrapper --> GetFn
    StoreWrapper --> SetFn
    
    InitConfig --> PluginStore
    ReloadStore --> PluginStore
    
    UseConfig --> StoreUtils
    StoreUtils --> PluginStore
    InitStore --> PluginStore
    
    GetFn -.-> General
    GetFn -.-> Translation
    GetFn -.-> Recognition
    GetFn -.-> ServiceInstances
    GetFn -.-> Hotkeys
```

**Sources**: [src-tauri/src/config.rs:1-189](), [src-tauri/src/main.rs:67-128](), [src/utils/store.js:1-17]()

## Storage Implementation

### File Location and Format

Configuration is persisted as JSON at platform-specific locations. The frontend initializes the store path using `appConfigDir()` and `join()` to target `config.json` within the application's configuration directory.

The store is initialized during application setup in `main.rs` and complemented by `initStore()` in the frontend, which sets up a file system watcher via `tauri-plugin-fs-watch-api` to trigger reloads when the configuration file changes externally.

**Sources**: [src-tauri/src/config.rs:11-27](), [src/utils/store.js:8-16]()

### Thread-Safe Access Pattern

The configuration store is protected by a mutex-wrapped state object in Rust to ensure thread-safe concurrent access. In the frontend, the `Store` instance from `tauri-plugin-store-api` manages IPC communication with the backend store.

The `StoreWrapper` struct definition in Rust:
```rust
pub struct StoreWrapper(pub Mutex<Store<Wry>>);
```

**Sources**: [src-tauri/src/config.rs:9](), [src/utils/store.js:6]()

## Core API Functions

### Rust Backend Functions

#### reload_store()
A `#[tauri::command]` that forces the backend to reload the configuration from disk. This is typically called when the frontend detects a file change.
**Implementation**: [src-tauri/src/cmd.rs:17-21]()

#### get(key: &str) -> Option<Value>
Retrieves a configuration value from the store. Returns `None` if the key doesn't exist.
**Implementation**: [src-tauri/src/config.rs:168-175]()

#### set<T: Serialize>(key: &str, value: T)
Sets a configuration value and immediately persists to disk. Every `set()` call triggers an immediate file write.
**Implementation**: [src-tauri/src/config.rs:177-182]()

### Frontend Hook API

The `useConfig` React hook provides reactive configuration access with automatic persistence and cross-window synchronization via Tauri events.

```javascript
const [value, setValue, getValue] = useConfig(key, defaultValue, options);
```

**Hook behavior**:
- **Initialization**: Syncs state with store on mount [src/hooks/useConfig.jsx:46-57]().
- **Persistence**: The `setProperty` function updates local state and debounces synchronization to the store to prevent excessive I/O [src/hooks/useConfig.jsx:39-43]().
- **Synchronization**: Emits `{key}_changed` events via `emit()` and listens via `listen()` to keep all windows in sync [src/hooks/useConfig.jsx:17-49]().

**Sources**: [src/hooks/useConfig.jsx:7-60](), [src/utils/index.js:1-7]()

## Configuration Categories

### General Application Settings

Managed primarily in the `General` configuration page using `useConfig` hooks.

| Key | Type | Default | Description |
|-----|------|---------|-------------|
| `app_language` | string | `"en"` | UI display language [src/window/Config/pages/General/index.jsx:31]() |
| `app_theme` | string | `"system"` | Theme: `"light"` / `"dark"` / `"system"` [src/window/Config/pages/General/index.jsx:32]() |
| `app_font` | string | `"default"` | Primary font family [src/window/Config/pages/General/index.jsx:33]() |
| `server_port` | number | `60828` | HTTP API server port [src/window/Config/pages/General/index.jsx:30]() |
| `dev_mode` | boolean | `false` | Enable F12 and dev tools [src/window/Config/pages/General/index.jsx:37]() |

**Sources**: [src/window/Config/pages/General/index.jsx:27-44]()

### Network Proxy Configuration

Proxy settings are applied by setting environment variables in the Rust backend.

| Key | Type | Description |
|-----|------|-------------|
| `proxy_enable` | boolean | Toggle system-wide proxy [src/window/Config/pages/General/index.jsx:39]() |
| `proxy_host` | string | Proxy server host [src/window/Config/pages/General/index.jsx:40]() |
| `proxy_port` | number | Proxy server port [src/window/Config/pages/General/index.jsx:41]() |

The `set_proxy` command applies these to `http_proxy`, `https_proxy`, and `all_proxy` environment variables [src-tauri/src/cmd.rs:99-119]().

**Sources**: [src-tauri/src/cmd.rs:99-128](), [src/window/Config/pages/General/index.jsx:39-44]()

## Service Instance Management

### Instance Key Pattern

Services use the pattern `serviceName@instanceKey` to support multiple configurations of the same service. The backend validates these on startup by checking if the corresponding plugin or built-in service is available.

```mermaid
graph LR
    subgraph Config["Config Store"]
        List["translate_service_list"]
    end
    
    subgraph Logic["Validation Logic"]
        Check["check_service_available()"]
        GetPlugins["get_plugin_list()"]
    end
    
    List -->|"Contains"| Entry["openai@primary"]
    Check -->|"Parses"| Entry
    Check -->|"Verifies"| GetPlugins
```

**Sources**: [src-tauri/src/config.rs:29-138]()

### Service Validation

The `check_service_available()` function iterates through `translate_service_list`, `recognize_service_list`, and others to prune entries whose underlying service provider (built-in or plugin) is no longer found on the system.

**Sources**: [src-tauri/src/config.rs:53-138]()

## Configuration Lifecycle

### Initialization

1. **Backend**: `init_config` builds the store and manages the `StoreWrapper` state [src-tauri/src/main.rs:77-80]().
2. **Frontend**: `initStore` sets up the `tauri-plugin-store` instance and file watcher [src/utils/store.js:8-16]().
3. **App Mount**: `App.jsx` calls `store.load()` to ensure data is hydrated before rendering [src/App.jsx:37-39]().

### Runtime Updates

When a user changes a setting in the UI:
1. `useConfig` setter is called.
2. State updates immediately in the local window.
3. `syncToStore` is called (debounced).
4. `store.set()` and `store.save()` persist to disk.
5. `emit()` broadcasts the change to other windows.
6. Other windows receive the event via `listen()` and update their local state [src/hooks/useConfig.jsx:48-51]().

**Sources**: [src/hooks/useConfig.jsx:11-57](), [src/App.jsx:37-39]()

---

# Page: Application Settings

# Application Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/cmd.rs](src-tauri/src/cmd.rs)
- [src-tauri/src/lang_detect.rs](src-tauri/src/lang_detect.rs)
- [src/App.jsx](src/App.jsx)
- [src/hooks/useGetState.jsx](src/hooks/useGetState.jsx)
- [src/main.jsx](src/main.jsx)
- [src/services/translate/deepl/Config.jsx](src/services/translate/deepl/Config.jsx)
- [src/services/translate/deepl/index.jsx](src/services/translate/deepl/index.jsx)
- [src/utils/env.js](src/utils/env.js)
- [src/utils/lang_detect.js](src/utils/lang_detect.js)
- [src/window/Config/components/SideBar/index.jsx](src/window/Config/components/SideBar/index.jsx)
- [src/window/Config/pages/About/index.jsx](src/window/Config/pages/About/index.jsx)
- [src/window/Config/pages/General/index.jsx](src/window/Config/pages/General/index.jsx)
- [src/window/Config/pages/Hotkey/index.jsx](src/window/Config/pages/Hotkey/index.jsx)
- [src/window/Config/pages/Recognize/index.jsx](src/window/Config/pages/Recognize/index.jsx)
- [src/window/Config/pages/Translate/index.jsx](src/window/Config/pages/Translate/index.jsx)
- [src/window/Config/routes/index.jsx](src/window/Config/routes/index.jsx)

</details>



This page documents the primary configuration modules of Pot Desktop, covering general application behavior, translation-specific logic, text recognition (OCR) settings, and global hotkey management.

## Overview

The application settings are managed through a centralized configuration window partitioned into several functional areas. These settings are persisted using the `tauri-plugin-store` and accessed in the frontend via the `useConfig` hook.

## Configuration Data Flow

The following diagram illustrates how a setting (e.g., App Theme) travels from the UI to persistence and system-wide application:

```mermaid
graph TD
    subgraph "Frontend (React)"
        UI["General Page UI"]
        Hook["useConfig Hook"]
        Store["Jotai Atom / Local State"]
    end

    subgraph "Tauri Layer"
        PluginStore["tauri-plugin-store"]
        RustCmd["Rust Commands (cmd.rs)"]
    end

    subgraph "Persistence"
        JSON["config.json"]
    end

    UI --> |"User Interaction"| Hook
    Hook --> Store
    Store --> |"Sync"| PluginStore
    PluginStore --> |"Write"| JSON
    
    JSON --> |"Load on Start"| PluginStore
    PluginStore --> |"Initialize"| Store
    
    UI --> |"Theme Change"| NextThemes["next-themes (setTheme)"]
    UI --> |"Proxy Change"| RustCmd["set_proxy / unset_proxy"]
```

Sources: [src/window/Config/pages/General/index.jsx:26-46](), [src-tauri/src/cmd.rs:98-128](), [src/App.jsx:27-39]()

---

## General Settings

The General settings page handles core application behavior, appearance, and network connectivity.

### Key Components & Logic
- **Auto-start**: Utilizes `tauri-plugin-autostart-api` to toggle application launch on system boot [src/window/Config/pages/General/index.jsx:87-101]().
- **Font Management**: Retrieves system fonts via the `font_list` Rust command and applies them to the document root [src/window/Config/pages/General/index.jsx:75-78]().
- **Proxy Configuration**: Allows users to define HTTP/HTTPS proxies. When enabled, the frontend invokes `set_proxy` in Rust, which modifies environment variables `http_proxy`, `https_proxy`, and `all_proxy` [src-tauri/src/cmd.rs:98-119]().
- **Theme & Language**: Integrates with `next-themes` for Dark/Light/System mode and `i18next` for UI internationalization [src/App.jsx:74-103]().

| Setting Key | Default | Description |
| :--- | :--- | :--- |
| `app_theme` | `system` | UI color mode (light/dark/system) |
| `app_language` | `en` | UI display language |
| `server_port` | `60828` | Local HTTP API port for external integrations |
| `proxy_enable` | `false` | Whether to route requests through a proxy |

Sources: [src/window/Config/pages/General/index.jsx:29-44](), [src/App.jsx:105-114]()

---

## Translation Settings

The Translation settings control the default behavior of the translation engine, including language pairs and detection logic.

### Language Detection
Pot Desktop supports multiple detection engines. If `auto` is selected as the source language, the system uses the engine specified in `translate_detect_engine` [src/window/Config/pages/Translate/index.jsx:17-20]().

- **Remote Engines**: Baidu, Tencent, Google, Niutrans, Yandex, Bing. These use the `fetch` API to query external providers [src/utils/lang_detect.js:7-272]().
- **Local Engine**: A Rust-based implementation using the `lingua` crate for privacy-focused, offline detection [src-tauri/src/lang_detect.rs:31-86]().

### UI Behavior Settings
- **Window Position**: Determines if the translation window appears at the `mouse` position or a `fixed` coordinate [src/window/Config/pages/Translate/index.jsx:28]().
- **Auto Copy**: Automatically copies translation results to the clipboard if enabled [src/window/Config/pages/Translate/index.jsx:21]().

Sources: [src/window/Config/pages/Translate/index.jsx:41-130](), [src/utils/lang_detect.js:1-5]()

---

## Recognition (OCR) Settings

The Recognition settings manage how the application handles image-to-text workflows.

### OCR Pipeline Entity Mapping
This diagram maps the natural language settings to the underlying code entities.

```mermaid
graph LR
    subgraph "User Interface"
        OCR_SET["OCR Settings Page"]
    end

    subgraph "Code Entities"
        HOOK["useConfig('ocr_auto_translate')"]
        CMD_CUT["cut_image (cmd.rs)"]
        CMD_B64["get_base64 (cmd.rs)"]
        STORE["recognize_service_list"]
    end

    OCR_SET -- "Toggle Auto-Translate" --> HOOK
    OCR_SET -- "Manage Engines" --> STORE
    
    subgraph "Rust Backend"
        FS["File System (Cache)"]
    end

    CMD_CUT -- "Saves to" --> FS
    CMD_B64 -- "Reads from" --> FS
```

Sources: [src/window/Config/pages/Recognize/index.jsx:1-50](), [src-tauri/src/cmd.rs:24-75]()

### Core OCR Configurations
- **Auto Translate**: If enabled, the system immediately triggers a translation after OCR text is extracted [src/window/Config/pages/Recognize/index.jsx:18]().
- **Auto Copy**: Automatically copies the recognized text to the system clipboard [src/window/Config/pages/Recognize/index.jsx:17]().
- **OCR Engine**: Managed via `recognize_service_list`. Users can prioritize engines like System OCR or Tesseract.

---

## Hotkey Configuration

Pot Desktop utilizes global shortcuts to trigger core functionalities from anywhere in the OS.

### Registration Workflow
1. **Key Capture**: The `keyDown` function in the frontend captures keyboard events and formats them into Tauri-compatible shortcut strings (e.g., `Ctrl+Shift+A`) [src/window/Config/pages/Hotkey/index.jsx:57-94]().
2. **Conflict Check**: Uses `isRegistered` to ensure the shortcut isn't already claimed by another application [src/window/Config/pages/Hotkey/index.jsx:97-100]().
3. **Rust Binding**: Invokes `register_shortcut_by_frontend` to bind the string to a backend action [src/window/Config/pages/Hotkey/index.jsx:101-112]().

### Standard Hotkeys
| Action | Config Key | Default |
| :--- | :--- | :--- |
| Selection Translate | `hotkey_selection_translate` | (Empty) |
| Input Translate | `hotkey_input_translate` | (Empty) |
| OCR Recognize | `hotkey_ocr_recognize` | (Empty) |
| OCR Translate | `hotkey_ocr_translate` | (Empty) |

Sources: [src/window/Config/pages/Hotkey/index.jsx:49-52](), [src/window/Config/pages/Hotkey/index.jsx:15-46]()

---

# Page: Service Management

# Service Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/collection/anki/Config.jsx](src/services/collection/anki/Config.jsx)
- [src/services/collection/anki/index.jsx](src/services/collection/anki/index.jsx)
- [src/services/collection/eudic/Config.jsx](src/services/collection/eudic/Config.jsx)
- [src/services/collection/eudic/index.jsx](src/services/collection/eudic/index.jsx)
- [src/services/recognize/volcengine/Config.jsx](src/services/recognize/volcengine/Config.jsx)
- [src/services/recognize/volcengine_multi_lang/Config.jsx](src/services/recognize/volcengine_multi_lang/Config.jsx)
- [src/services/translate/youdao/info.ts](src/services/translate/youdao/info.ts)
- [src/utils/service_instance.ts](src/utils/service_instance.ts)
- [src/window/Config/pages/History/index.jsx](src/window/Config/pages/History/index.jsx)
- [src/window/Config/pages/Service/Collection/ConfigModal/index.jsx](src/window/Config/pages/Service/Collection/ConfigModal/index.jsx)
- [src/window/Config/pages/Service/Collection/SelectModal/index.jsx](src/window/Config/pages/Service/Collection/SelectModal/index.jsx)
- [src/window/Config/pages/Service/Collection/ServiceItem/index.jsx](src/window/Config/pages/Service/Collection/ServiceItem/index.jsx)
- [src/window/Config/pages/Service/Collection/index.jsx](src/window/Config/pages/Service/Collection/index.jsx)
- [src/window/Config/pages/Service/PluginConfig/index.jsx](src/window/Config/pages/Service/PluginConfig/index.jsx)
- [src/window/Config/pages/Service/Recognize/ConfigModal/index.jsx](src/window/Config/pages/Service/Recognize/ConfigModal/index.jsx)
- [src/window/Config/pages/Service/Recognize/SelectModal/index.jsx](src/window/Config/pages/Service/Recognize/SelectModal/index.jsx)
- [src/window/Config/pages/Service/Recognize/ServiceItem/index.jsx](src/window/Config/pages/Service/Recognize/ServiceItem/index.jsx)
- [src/window/Config/pages/Service/Recognize/index.jsx](src/window/Config/pages/Service/Recognize/index.jsx)
- [src/window/Config/pages/Service/SelectPluginModal/index.jsx](src/window/Config/pages/Service/SelectPluginModal/index.jsx)
- [src/window/Config/pages/Service/Translate/ConfigModal/index.jsx](src/window/Config/pages/Service/Translate/ConfigModal/index.jsx)
- [src/window/Config/pages/Service/Translate/SelectModal/index.jsx](src/window/Config/pages/Service/Translate/SelectModal/index.jsx)
- [src/window/Config/pages/Service/Translate/ServiceItem/index.jsx](src/window/Config/pages/Service/Translate/ServiceItem/index.jsx)
- [src/window/Config/pages/Service/Translate/index.jsx](src/window/Config/pages/Service/Translate/index.jsx)
- [src/window/Config/pages/Service/Tts/ConfigModal/index.jsx](src/window/Config/pages/Service/Tts/ConfigModal/index.jsx)
- [src/window/Config/pages/Service/Tts/SelectModal/index.jsx](src/window/Config/pages/Service/Tts/SelectModal/index.jsx)
- [src/window/Config/pages/Service/Tts/ServiceItem/index.jsx](src/window/Config/pages/Service/Tts/ServiceItem/index.jsx)
- [src/window/Config/pages/Service/Tts/index.jsx](src/window/Config/pages/Service/Tts/index.jsx)
- [src/window/Config/pages/Service/index.jsx](src/window/Config/pages/Service/index.jsx)

</details>



This document describes the service instance management system in Pot Desktop, which allows users to configure, reorder, and manage multiple instances of translation, recognition, TTS, and collection services. Service management provides a unified interface for both built-in services and external plugins, supporting multi-instance configurations where users can add multiple instances of the same service with different settings (e.g., multiple OpenAI instances with different API keys).

For information about specific service implementations, see [Translation Services](#4.2) and [Recognition Services](#5.2). For the plugin system architecture, see [Plugin System](#8).

## Service Instance Architecture

Service instances are the fundamental unit of service management. Each service instance represents a configured service (either built-in or plugin-based) with its own settings, stored in the configuration system using a unique instance key.

Title: Service Instance Resolution and Storage
```mermaid
graph TB
    subgraph "Configuration Storage (tauri-plugin-store)"
        TranslateList["translate_service_list<br/>['deepl', 'bing', 'google']"]
        RecognizeList["recognize_service_list<br/>['system', 'tesseract']"]
        TtsList["tts_service_list<br/>['lingva_tts']"]
        CollectionList["collection_service_list<br/>[]"]
        
        DeeplConfig["deepl config<br/>{...instance settings}"]
        BingConfig["bing config<br/>{...instance settings}"]
        SystemConfig["system config<br/>{...instance settings}"]
    end
    
    subgraph "Service Instance Keys (src/utils/service_instance.ts)"
        InstanceKey1["'deepl'<br/>(built-in)"]
        InstanceKey2["'plugin-chatgpt@randomid'<br/>(plugin)"]
        InstanceKey3["'openai@randomid'<br/>(named instance)"]
    end
    
    subgraph "Service Resolution (getServiceSouceType / getServiceName)"
        GetServiceName["getServiceName()<br/>Extract service name"]
        GetServiceSourceType["getServiceSouceType()<br/>BUILDIN or PLUGIN"]
        WhetherPlugin["whetherPluginService()<br/>Check if plugin"]
    end
    
    TranslateList --> InstanceKey1
    TranslateList --> InstanceKey2
    TranslateList --> InstanceKey3
    
    InstanceKey1 --> DeeplConfig
    InstanceKey1 --> GetServiceName
    InstanceKey1 --> GetServiceSourceType
    
    GetServiceName --> WhetherPlugin
    GetServiceSourceType --> WhetherPlugin
```

**Sources**: [src/window/Config/pages/Service/Translate/index.jsx:26-33](), [src/utils/service_instance.ts:1-35]()

### Service Instance Lists

Each service type maintains an ordered list of service instance keys in the configuration system:

| Service Type | Config Key | Default Value | Minimum Required |
|-------------|------------|---------------|------------------|
| Translation | `translate_service_list` | `['deepl', 'bing', 'lingva', 'yandex', 'google', 'ecdict']` | 1 |
| Recognition | `recognize_service_list` | `['system', 'tesseract']` | 1 |
| TTS | `tts_service_list` | `['lingva_tts']` | 1 |
| Collection | `collection_service_list` | `[]` | 0 |

The order in these lists determines the display order in the UI and can be modified through drag-and-drop reordering.

**Sources**: [src/window/Config/pages/Service/Translate/index.jsx:26-33](), [src/window/Config/pages/Service/Recognize/index.jsx:26-29](), [src/window/Config/pages/Service/Tts/index.jsx:26](), [src/window/Config/pages/Service/Collection/index.jsx:24]()

### Service Instance Keys

Service instance keys identify individual service instances and follow specific naming patterns defined in `src/utils/service_instance.ts`:

- **Built-in services**: Use the service name directly or with a random ID (e.g., `'deepl'`, `'openai@xyz123'`).
- **Plugin services**: Prefixed with `plugin` (e.g., `'plugin-chatgpt@abc456'`).
- **Multi-instance support**: The function `createServiceInstanceKey(serviceName)` generates a key by appending `@` and a random alphanumeric string to the service name [src/utils/service_instance.ts:27-30]().

Each instance key maps to a separate configuration object in the persistent store, allowing multiple instances of the same service with different settings.

**Sources**: [src/utils/service_instance.ts:13-35](), [src/window/Config/pages/Service/Recognize/ConfigModal/index.jsx:8-11]()

## Service Type Management

The service management UI is organized into tabs for each service type. The parent `Service` component (in `src/window/Config/pages/Service/index.jsx`) loads all available plugins and passes them down.

Title: Plugin Loading and Tab Distribution
```mermaid
graph TB
    ServiceIndex["Service Component<br/>src/window/Config/pages/Service/index.jsx"]
    
    subgraph "Plugin Discovery (src/window/Config/pages/History/index.jsx:95-120)"
        LoadPluginList["loadPluginList()<br/>Scan AppConfig/plugins/"]
        PluginListState["pluginList state<br/>{translate, recognize, tts, collection}"]
        ReloadEvent["'reload_plugin_list' event<br/>Trigger reload"]
    end
    
    subgraph "Service Type Tabs"
        TranslateTab["Translate Tab<br/>src/window/Config/pages/Service/Translate"]
        RecognizeTab["Recognize Tab<br/>src/window/Config/pages/Service/Recognize"]
        TtsTab["Tts Tab<br/>src/window/Config/pages/Service/Tts"]
        CollectionTab["Collection Tab<br/>src/window/Config/pages/Service/Collection"]
    end
    
    ServiceIndex --> LoadPluginList
    LoadPluginList --> PluginListState
    ReloadEvent --> LoadPluginList
    
    PluginListState --> TranslateTab
    PluginListState --> RecognizeTab
    PluginListState --> TtsTab
    PluginListState --> CollectionTab
```

**Sources**: [src/window/Config/pages/Service/index.jsx:1-93](), [src/window/Config/pages/History/index.jsx:95-120]()

### Plugin List Loading

The application scans for external plugins stored in the user's application configuration directory:

1. **Directory Traversal**: Iterates through `plugins/translate`, `plugins/recognize`, etc. [src/window/Config/pages/History/index.jsx:98-101]().
2. **Metadata Parsing**: Reads `info.json` from each plugin folder to get the `display` name and `icon` [src/window/Config/pages/History/index.jsx:103-107]().
3. **Asset Protocol**: Converts local filesystem paths for icons into Tauri-compatible URLs using `convertFileSrc()` [src/window/Config/pages/History/index.jsx:113]().
4. **State Update**: Aggregates plugin info into the `pluginList` state.

**Sources**: [src/window/Config/pages/History/index.jsx:95-120]()

## Service Instance UI Components

Each service type tab follows a consistent component architecture for managing service instances.

Title: UI Component Hierarchy
```mermaid
graph TB
    subgraph "Service Type Component (e.g., Translate)"
        MainContainer["Card Container<br/>NextUI Card"]
        
        subgraph "Drag and Drop Context (react-beautiful-dnd)"
            DragDropContext["DragDropContext<br/>onDragEnd handler"]
            Droppable["Droppable<br/>droppableId='droppable'"]
            
            subgraph "Service Instance Items"
                Draggable1["Draggable<br/>draggableId=instanceKey"]
                ServiceItem1["ServiceItem Component<br/>src/window/Config/pages/Service/Translate/ServiceItem"]
            end
        end
        
        subgraph "Action Buttons"
            AddBuiltin["Add Built-in Button<br/>onPress=onSelectOpen"]
            AddPlugin["Add External Button<br/>onPress=onSelectPluginOpen"]
        end
        
        subgraph "Modals"
            SelectModal["SelectModal<br/>Built-in selection"]
            SelectPluginModal["SelectPluginModal<br/>Plugin management"]
            ConfigModal["ConfigModal<br/>Instance configuration"]
        end
    end
    
    MainContainer --> DragDropContext
    DragDropContext --> Droppable
    Droppable --> Draggable1
    Draggable1 --> ServiceItem1
    
    MainContainer --> AddBuiltin
    MainContainer --> AddPlugin
    
    AddBuiltin --> SelectModal
    AddPlugin --> SelectPluginModal
    ServiceItem1 --> ConfigModal
```

**Sources**: [src/window/Config/pages/Service/Translate/index.jsx:68-161]()

### ServiceItem Component

The `ServiceItem` component (e.g., `src/window/Config/pages/Service/Translate/ServiceItem/index.jsx`) displays individual service instances.

**Key Features**:
- **Reordering Handle**: Uses `RxDragHandleHorizontal` and spreads `dragHandleProps` from the `Draggable` parent [src/window/Config/pages/Service/Translate/ServiceItem/index.jsx:26-31]().
- **Instance Naming**: Uses `getDisplayInstanceName` to prioritize the user-defined `instanceName` over the default service title [src/window/Config/pages/Service/Translate/ServiceItem/index.jsx:42]().
- **Enable/Disable Switch**: For translation services, a `Switch` toggles the `enable` property in the instance configuration [src/window/Config/pages/Service/Translate/ServiceItem/index.jsx:58-64]().
- **Action Buttons**: Edit (opens `ConfigModal`) and Delete (calls `deleteServiceInstance`).

**Sources**: [src/window/Config/pages/Service/Translate/ServiceItem/index.jsx:12-92](), [src/window/Config/pages/Service/Recognize/ServiceItem/index.jsx:18-99]()

## Service Instance Operations

### Adding Built-in Services

Users add built-in services via the `SelectModal`. When a service is selected:
1. `createServiceInstanceKey(serviceName)` generates a new unique key [src/window/Config/pages/Service/SelectPluginModal/index.jsx:55]().
2. The `ConfigModal` is opened for that specific key.
3. Upon saving, the new key is added to the `translate_service_list` (or equivalent) [src/window/Config/pages/Service/Translate/index.jsx:59-66]().

**Sources**: [src/window/Config/pages/Service/Translate/index.jsx:59-66](), [src/utils/service_instance.ts:27-30]()

### Adding External Plugin Services

The `SelectPluginModal` manages `.potext` plugin installation and instance creation.

**Plugin Installation Workflow**:
- **File Selection**: Uses `@tauri-apps/api/dialog` to select `.potext` files [src/window/Config/pages/Service/SelectPluginModal/index.jsx:102-111]().
- **Backend Installation**: Invokes the Rust command `install_plugin` [src/window/Config/pages/Service/SelectPluginModal/index.jsx:113-115]().
- **Reloading**: Emits the `reload_plugin_list` event to refresh the UI [src/window/Config/pages/Service/SelectPluginModal/index.jsx:121]().

**Plugin Uninstallation**:
- Uses `removeDir` with `recursive: true` to delete the plugin from `AppConfig/plugins/{type}/{name}` [src/window/Config/pages/Service/SelectPluginModal/index.jsx:72-75]().

**Sources**: [src/window/Config/pages/Service/SelectPluginModal/index.jsx:71-131]()

### Configuring Service Instances

The `ConfigModal` dynamically renders configuration fields based on whether the service is built-in or a plugin.

**PluginConfig Component**:
For plugins, the `PluginConfig` component (in `src/window/Config/pages/Service/PluginConfig/index.jsx`) dynamically generates inputs based on the plugin's `needs` array [src/window/Config/pages/Service/PluginConfig/index.jsx:55-131]().
- **Input types**: Supports `input` (text fields) and `select` (dropdowns) [src/window/Config/pages/Service/PluginConfig/index.jsx:64-108]().
- **Custom Naming**: Allows setting a custom `instanceName` for the instance [src/window/Config/pages/Service/PluginConfig/index.jsx:32-49]().

**Sources**: [src/window/Config/pages/Service/PluginConfig/index.jsx:13-148](), [src/window/Config/pages/Service/Recognize/ConfigModal/index.jsx:24-25]()

### Deleting Service Instances

Deletion removes the instance key from the list and deletes the associated configuration.
- **Validation**: For critical services (Translate, Recognize, TTS), the system prevents deleting the last remaining instance to ensure functionality [src/window/Config/pages/Service/Translate/index.jsx:51-53]().
- **Cleanup**: Calls `deleteKey(instanceKey)` to remove the configuration object from persistent storage [src/window/Config/pages/Service/Translate/index.jsx:56]().

**Sources**: [src/window/Config/pages/Service/Translate/index.jsx:50-58](), [src/window/Config/pages/Service/Recognize/index.jsx:46-54]()

## Drag and Drop Reordering

Reordering is implemented using `react-beautiful-dnd` and the `onDragEnd` pattern.

**Reorder Logic**:
1. `onDragEnd` is triggered with `source` and `destination` indices [src/window/Config/pages/Service/Translate/index.jsx:44-48]().
2. The `reorder` helper function creates a new array, removes the item from the start index, and splices it into the end index [src/window/Config/pages/Service/Translate/index.jsx:38-43]().
3. `setServiceInstanceList` updates the persistent configuration list.

**Sources**: [src/window/Config/pages/Service/Translate/index.jsx:38-48]()

---

# Page: Backup and Restore

# Backup and Restore

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/backup.rs](src-tauri/src/backup.rs)
- [src-tauri/src/error.rs](src-tauri/src/error.rs)
- [src/hooks/useToastStyle.jsx](src/hooks/useToastStyle.jsx)
- [src/utils/invoke_plugin.js](src/utils/invoke_plugin.js)
- [src/window/Config/pages/Backup/AliyunModal/index.jsx](src/window/Config/pages/Backup/AliyunModal/index.jsx)
- [src/window/Config/pages/Backup/WebDavModal/index.jsx](src/window/Config/pages/Backup/WebDavModal/index.jsx)
- [src/window/Config/pages/Backup/index.jsx](src/window/Config/pages/Backup/index.jsx)
- [src/window/Config/pages/Backup/utils/aliyun.jsx](src/window/Config/pages/Backup/utils/aliyun.jsx)
- [src/window/Config/pages/Backup/utils/local.jsx](src/window/Config/pages/Backup/utils/local.jsx)
- [src/window/Config/pages/Backup/utils/webdav.jsx](src/window/Config/pages/Backup/utils/webdav.jsx)

</details>



## Introduction

The Backup and Restore functionality in Pot Desktop allows users to save and recover their application settings, history, and plugins. This system ensures users can maintain consistent configurations across different machines or recover from data loss. It supports multiple backends including WebDAV, Aliyun cloud storage, and the local file system.

## Architecture Overview

The Backup and Restore system consists of a React frontend component for user interactions, utility modules for different storage providers, and Rust backend functions for heavy file operations and network protocols.

### System Components Diagram

```mermaid
flowchart TD
    subgraph "Frontend Components [src/window/Config/pages/Backup/]"
        BackupUI["Backup UI\n(index.jsx)"]
        WebDavModal["WebDAV Modal\n(WebDavModal/index.jsx)"]
        AliyunModal["Aliyun Modal\n(AliyunModal/index.jsx)"]
    end

    subgraph "Provider Utilities [src/window/Config/pages/Backup/utils/]"
        WebDAVUtil["WebDAV Utilities\n(webdav.jsx)"]
        AliyunUtil["Aliyun Utilities\n(aliyun.jsx)"]
        LocalUtil["Local Storage Utilities\n(local.jsx)"]
    end

    subgraph "Rust Backend Core [src-tauri/src/]"
        BackupAPI["Backup Commands\n(backup.rs)"]
        ErrorType["Error Handling\n(error.rs)"]
    end

    subgraph "External Entities"
        WebDAVServer["WebDAV Server"]
        AliyunCloud["Aliyun Open API"]
        LocalStorage["Local File System"]
    end

    BackupUI --> WebDAVUtil
    BackupUI --> AliyunUtil
    BackupUI --> LocalUtil
    BackupUI --> WebDavModal
    BackupUI --> AliyunModal
    
    WebDAVUtil -- "invoke('webdav')" --> BackupAPI
    AliyunUtil -- "invoke('aliyun')" --> BackupAPI
    LocalUtil -- "invoke('local')" --> BackupAPI
    
    BackupAPI --> WebDAVServer
    BackupAPI --> AliyunCloud
    BackupAPI --> LocalStorage
```

Sources: 
- [src/window/Config/pages/Backup/index.jsx:19-23]()
- [src-tauri/src/backup.rs:1-113]()
- [src/window/Config/pages/Backup/utils/webdav.jsx:1-11]()
- [src/window/Config/pages/Backup/utils/aliyun.jsx:1-15]()
- [src/window/Config/pages/Backup/utils/local.jsx:1-17]()

## Backup Contents

The backup system creates a ZIP archive containing the core data of the application. The logic for gathering these files is implemented in the Rust backend within `webdav` and `local` command handlers.

| File/Folder | Description | Inclusion Logic |
|:---|:---|:---|
| `config.json` | Main application settings | Always included [src-tauri/src/backup.rs:65-66]() |
| `history.db` | SQLite database for translation history | Included if file exists [src-tauri/src/backup.rs:67-70]() |
| `plugins/` | User-installed plugins directory | Recursively added via `WalkDir` [src-tauri/src/backup.rs:71-87]() |

The backup filename is generated in the frontend using the OS type and a timestamp: `{osType}-YYYY-MM-DD-HH-MM-SS.zip` [src/window/Config/pages/Backup/index.jsx:53-55]().

## Storage Providers

### WebDAV
WebDAV support is implemented using the `reqwest_dav` crate [src-tauri/src/backup.rs:4](). The system automatically creates a `/pot-app` directory on the remote server if it doesn't exist [src-tauri/src/backup.rs:23]().

- **Operations**: `list`, `get` (restore), `put` (backup), and `delete` [src-tauri/src/backup.rs:28-112]().
- **Configuration**: Managed via `webdav_url`, `webdav_username`, and `webdav_password` atoms [src/window/Config/pages/Backup/index.jsx:29-31]().

### Aliyun (Alibaba Cloud)
Aliyun integration utilizes the Alipan Open API. The authentication flow is handled primarily in the frontend utility [src/window/Config/pages/Backup/utils/aliyun.jsx]().

- **Authentication**: Uses a QR code flow. The frontend polls `https://openapi.alipan.com/oauth/qrcode/{sid}/status` to detect successful login [src/window/Config/pages/Backup/utils/aliyun.jsx:120-138]().
- **Implementation**: The backup process first creates a local ZIP using the `local` Rust command, then uploads it to Aliyun via the `aliyun` Rust command which handles the raw stream [src/window/Config/pages/Backup/utils/aliyun.jsx:5-15]().

### Local Storage
Local backup uses the Tauri `save` and `open` dialogs to let users choose a path on their machine [src/window/Config/pages/Backup/utils/local.jsx:5-43](). The actual compression and extraction are handled by the `local` function in `backup.rs` [src-tauri/src/backup.rs:116-176]().

## Data Flow: Backup and Restore

### Backup Workflow (Code Entity Space)

```mermaid
sequenceDiagram
    participant UI as "Backup index.jsx"
    participant Util as "webdav.jsx / aliyun.jsx"
    participant Rust as "backup.rs"
    participant Zip as "zip crate"

    UI->>UI: onBackup()
    UI->>Util: backup(params)
    Util->>Rust: invoke("webdav"/"local", {operate: "put"})
    Rust->>Rust: config_dir().join("com.pot-app.desktop")
    Rust->>Zip: ZipWriter::new()
    Rust->>Zip: start_file("config.json")
    Rust->>Rust: WalkDir::new("plugins")
    Rust->>Zip: finish()
    Rust-->>UI: Result<String, Error>
```

Sources:
- [src/window/Config/pages/Backup/index.jsx:50-87]()
- [src-tauri/src/backup.rs:48-99]()
- [src-tauri/src/backup.rs:118-160]()

### Restore Workflow (Code Entity Space)

```mermaid
sequenceDiagram
    participant UI as "WebDavModal.jsx"
    participant Util as "webdav.jsx"
    participant Rust as "backup.rs"
    participant Zip as "zip::read::ZipArchive"

    UI->>Util: get(name)
    Util->>Rust: invoke("webdav", {operate: "get", name})
    Rust->>Rust: client.get(name)
    Rust->>Rust: File::create("archive.zip")
    Rust->>Zip: ZipArchive::new()
    Rust->>Zip: zip.extract(config_dir_path)
    Rust-->>UI: Success Toast
```

Sources:
- [src/window/Config/pages/Backup/WebDavModal/index.jsx:40-61]()
- [src-tauri/src/backup.rs:34-47]()
- [src-tauri/src/backup.rs:161-169]()

## Implementation Details

### Backend Command: `webdav`
The `webdav` function in `src-tauri/src/backup.rs` is an asynchronous Tauri command. It uses a `reqwest_dav::Client` to perform network operations.
- **Archive Logic**: It manually constructs the ZIP by reading `config.json`, `history.db`, and walking the `plugins` directory [src-tauri/src/backup.rs:55-87]().
- **Extraction Logic**: It uses `zip.extract(config_dir_path)` which overwrites existing configuration files with the backup contents [src-tauri/src/backup.rs:45]().

### Error Handling
The system uses a custom `Error` enum in `src-tauri/src/error.rs` that implements `serde::Serialize`. This allows Rust-side errors (IO, Network, ZIP, etc.) to be passed back to the React frontend as strings [src-tauri/src/error.rs:1-41]().

### UI State Management
The UI uses the `useConfig` hook (mapped to `tauri-plugin-store`) to persist credentials and preferences [src/window/Config/pages/Backup/index.jsx:28-34]().
- `backup_type`: Determines which utility is called (`webdav`, `local`, or `aliyun`).
- `uploading`: Local state to manage loading indicators on buttons [src/window/Config/pages/Backup/index.jsx:46]().

Sources:
- [src-tauri/src/backup.rs:1-176]()
- [src/window/Config/pages/Backup/index.jsx:27-180]()
- [src-tauri/src/error.rs:1-30]()
- [src/hooks/useToastStyle.jsx:4-14]()

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/i18n/index.jsx](src/i18n/index.jsx)
- [src/i18n/locales/ar_AE.json](src/i18n/locales/ar_AE.json)
- [src/i18n/locales/de_DE.json](src/i18n/locales/de_DE.json)
- [src/i18n/locales/en_US.json](src/i18n/locales/en_US.json)
- [src/i18n/locales/es_ES.json](src/i18n/locales/es_ES.json)
- [src/i18n/locales/fa_IR.json](src/i18n/locales/fa_IR.json)
- [src/i18n/locales/fr_FR.json](src/i18n/locales/fr_FR.json)
- [src/i18n/locales/he_IL.json](src/i18n/locales/he_IL.json)
- [src/i18n/locales/it_IT.json](src/i18n/locales/it_IT.json)
- [src/i18n/locales/ja_JP.json](src/i18n/locales/ja_JP.json)
- [src/i18n/locales/ko_KR.json](src/i18n/locales/ko_KR.json)
- [src/i18n/locales/nb_NO.json](src/i18n/locales/nb_NO.json)
- [src/i18n/locales/nn_NO.json](src/i18n/locales/nn_NO.json)
- [src/i18n/locales/pt_BR.json](src/i18n/locales/pt_BR.json)
- [src/i18n/locales/pt_PT.json](src/i18n/locales/pt_PT.json)
- [src/i18n/locales/ru_RU.json](src/i18n/locales/ru_RU.json)
- [src/i18n/locales/ta_IN.json](src/i18n/locales/ta_IN.json)
- [src/i18n/locales/tk_TM.json](src/i18n/locales/tk_TM.json)
- [src/i18n/locales/tr_TR.json](src/i18n/locales/tr_TR.json)
- [src/i18n/locales/uk_UA.json](src/i18n/locales/uk_UA.json)
- [src/i18n/locales/zh_CN.json](src/i18n/locales/zh_CN.json)
- [src/i18n/locales/zh_TW.json](src/i18n/locales/zh_TW.json)
- [src/services/translate/index.jsx](src/services/translate/index.jsx)
- [src/utils/language.ts](src/utils/language.ts)

</details>



This document describes the internationalization (i18n) system that provides multi-language support throughout the Pot Desktop application. The i18n system enables the application UI to display in 20+ languages, including Chinese (Simplified/Traditional), English, Japanese, Korean, Russian, French, German, Spanish, Portuguese, Italian, and others.

For configuration of application settings including language selection, see [Application Settings](#6.1).

## Purpose and Scope

The internationalization system provides:
- Multi-language UI support for all application windows and components.
- Translation key management organized by functional area (config, services, translate, recognize).
- Runtime language switching without application restart.
- Fallback language support for locale variants.
- Integration with system tray and all UI components.

## Architecture Overview

The i18n system is built on `i18next` and `react-i18next` libraries, with translation resources organized in JSON locale files.

### i18n Data Flow Diagram

```mermaid
graph TB
    subgraph "i18n_Core"
        i18nConfig["i18n Configuration<br/>src/i18n/index.jsx"]
        i18nInit["i18n.init()<br/>initReactI18next"]
    end
    
    subgraph "Locale_Files"
        zh_CN["zh_CN.json<br/>简体中文"]
        en_US["en_US.json<br/>English"]
        ja_JP["ja_JP.json<br/>日本語"]
        ru_RU["ru_RU.json<br/>Русский"]
        de_DE["de_DE.json<br/>Deutsch"]
        fr_FR["fr_FR.json<br/>Français"]
        es_ES["es_ES.json<br/>Español"]
        pt_BR["pt_BR.json<br/>Português BR"]
        it_IT["it_IT.json<br/>Italiano"]
        other["+ 11 more languages"]
    end
    
    subgraph "React_Integration"
        useTranslation["useTranslation() Hook"]
        tFunction["t('key.path') Function"]
        i18nChange["i18n.changeLanguage()"]
    end
    
    subgraph "UI_Components"
        General["General Settings<br/>src/window/Config/pages/General"]
        Translate["Translate Window<br/>src/window/Translate"]
        Config["Config Pages<br/>Service, Hotkey, etc."]
        Tray["System Tray<br/>invoke('update_tray')"]
    end
    
    subgraph "Storage"
        appLanguage["app_language config<br/>tauri-plugin-store"]
    end
    
    i18nConfig --> i18nInit
    zh_CN --> i18nInit
    en_US --> i18nInit
    ja_JP --> i18nInit
    ru_RU --> i18nInit
    de_DE --> i18nInit
    fr_FR --> i18nInit
    es_ES --> i18nInit
    pt_BR --> i18nInit
    it_IT --> i18nInit
    other --> i18nInit
    
    i18nInit --> useTranslation
    useTranslation --> tFunction
    useTranslation --> i18nChange
    
    tFunction --> General
    tFunction --> Translate
    tFunction --> Config
    tFunction --> Tray
    
    General --> i18nChange
    i18nChange --> appLanguage
    appLanguage --> General
    
    i18nChange --> Tray
```

**Sources**: [src/i18n/index.jsx:1-63](), [src/App.jsx:99-103](), [src/window/Config/pages/General/index.jsx:153-289]()

## Supported Languages

The application currently supports over 20 languages with varying degrees of translation completeness. Key locales include:

| Language Code | Language Name | Locale File | Completeness |
|--------------|---------------|-------------|--------------|
| `zh_cn` | 简体中文 (Simplified Chinese) | `zh_CN.json` | Complete |
| `en` | English | `en_US.json` | Complete |
| `zh_tw` | 繁體中文 (Traditional Chinese) | `zh_TW.json` | Complete |
| `ja` | 日本語 (Japanese) | `ja_JP.json` | Partial |
| `ko` | 한국어 (Korean) | `ko_KR.json` | Partial |
| `ru` | Русский (Russian) | `ru_RU.json` | Complete |
| `fr` | Français (French) | `fr_FR.json` | Complete |
| `de` | Deutsch (German) | `de_DE.json` | Complete |
| `es` | Español (Spanish) | `es_ES.json` | Complete |
| `pt_br` | Português (Brasil) | `pt_BR.json` | Complete |
| `pt_pt` | Português (Portugal) | `pt_PT.json` | Complete |
| `it` | Italiano (Italian) | `it_IT.json` | Complete |
| `tr` | Türkçe (Turkish) | `tr_TR.json` | Minimal |
| `nb_no` | Norsk Bokmål | `nb_NO.json` | Minimal |
| `nn_no` | Norsk Nynorsk | `nn_NO.json` | Minimal |
| `fa` | فارسی (Persian) | `fa_IR.json` | Partial |
| `uk` | Українська (Ukrainian) | `uk_UA.json` | Partial |
| `ar` | العربية (Arabic) | `ar_AE.json` | Partial |
| `he` | עִבְרִית (Hebrew) | `he_IL.json` | Partial |

**Sources**: [src/i18n/index.jsx:39-59](), [src/i18n/locales/](), [src/utils/language.ts:3-34]()

## i18n Configuration

The i18n system is initialized in `src/i18n/index.jsx` using a fallback chain strategy to ensure UI availability even when specific regional translations are missing.

### Fallback Logic Diagram

```mermaid
graph LR
    subgraph "Fallback_Chain"
        direction TB
        zh_tw["zh_tw → zh_cn"]
        zh_cn["zh_cn → zh_tw"]
        pt_pt["pt_pt → pt_br"]
        pt_br["pt_br → pt_pt"]
        nb_no["nb_no → nn_no"]
        nn_no["nn_no → nb_no"]
        default["other → en"]
    end
    
    subgraph "Configuration_Entity"
        fallbackLng["fallbackLng object"]
        debug["debug: false"]
        interpolation["interpolation:<br/>escapeValue: false"]
        resources["resources object<br/>20 language files"]
    end
    
    subgraph "i18next_Library"
        i18next["i18next"]
        initReactI18next["initReactI18next plugin"]
    end
    
    i18next --> initReactI18next
    initReactI18next --> fallbackLng
    initReactI18next --> debug
    initReactI18next --> interpolation
    initReactI18next --> resources
    
    fallbackLng --> zh_tw
    fallbackLng --> zh_cn
    fallbackLng --> pt_pt
    fallbackLng --> pt_br
    fallbackLng --> nb_no
    fallbackLng --> nn_no
    fallbackLng --> default
```

Key configuration features:
- **Fallback languages**: Locale variants fall back to each other (e.g., `zh_tw` → `zh_cn`), with ultimate fallback to `en` [src/i18n/index.jsx:26-34]().
- **Debug mode**: Disabled in production [src/i18n/index.jsx:35]().
- **Interpolation**: HTML escaping disabled to allow formatted text [src/i18n/index.jsx:36-38]().
- **Resources**: All 20+ locale JSON files loaded as translation resources [src/i18n/index.jsx:39-59]().

**Sources**: [src/i18n/index.jsx:25-60]()

## Translation Key Structure

Translation keys are organized hierarchically within each locale JSON file. The structure follows a consistent pattern across all languages.

### Hierarchical Key Map

```mermaid
graph TB
    root["translation root object"]
    
    common["common<br/>Common UI elements"]
    languages["languages<br/>Language names"]
    config["config<br/>Settings UI"]
    services["services<br/>Service configs"]
    translate["translate<br/>Translate window"]
    recognize["recognize<br/>Recognize window"]
    
    root --> common
    root --> languages
    root --> config
    root --> services
    root --> translate
    root --> recognize
    
    common --> common_keys["ok, cancel, save,<br/>write_clipboard,<br/>plugin, clear"]
    
    languages --> lang_keys["auto, zh_cn, zh_tw,<br/>ja, en, ko, fr, es,<br/>ru, de, it, tr, etc."]
    
    config --> general["general<br/>General settings"]
    config --> translate_cfg["translate<br/>Translation settings"]
    config --> recognize_cfg["recognize<br/>Recognition settings"]
    config --> hotkey["hotkey<br/>Hotkey settings"]
    config --> service_cfg["service<br/>Service settings"]
    config --> history["history<br/>History page"]
    config --> backup["backup<br/>Backup settings"]
    config --> about["about<br/>About page"]
    
    services --> translate_svc["translate<br/>22 translation services"]
    services --> recognize_svc["recognize<br/>OCR services"]
    
    translate --> translate_keys["delete_newline, copy"]
```

### Key Sections

| Section | Purpose | Example Keys |
|---------|---------|--------------|
| `common` | Shared UI elements | `ok`, `cancel`, `save`, `clear` [src/i18n/locales/zh_CN.json:3-11]() |
| `languages` | Localized language names | `zh_cn`, `en`, `ja`, `auto` [src/i18n/locales/zh_CN.json:12-44]() |
| `config.general` | App-wide settings | `auto_start`, `app_language`, `app_theme` [src/i18n/locales/zh_CN.json:46-93]() |
| `config.translate` | Translation logic settings | `source_language`, `target_language`, `auto_copy` [src/i18n/locales/zh_CN.json:94-137]() |
| `config.service` | Provider configuration | `add_builtin_service`, `install_plugin` [src/i18n/locales/zh_CN.json:158-174]() |
| `services.translate` | Service-specific labels | `openai.model`, `deepl.api`, `baidu.appid` [src/i18n/locales/fr_FR.json:7-137]() |

**Sources**: [src/i18n/locales/zh_CN.json:1-215](), [src/i18n/locales/en_US.json:1-215](), [src/i18n/locales/fr_FR.json:3-156]()

## Usage in Components

Components access translations using the `useTranslation()` hook from `react-i18next`.

### Basic Translation Pattern

Components retrieve the `t` function to access nested keys:

1. **Import Hook**: `import { useTranslation } from 'react-i18next';`
2. **Initialize**: `const { t, i18n } = useTranslation();`
3. **Access Key**: `t('config.general.title')`

### Dynamic Key Resolution

Dynamic keys are used for lists, such as the language selector or service lists:
- `t(\`languages.${code}\`)` [src/window/Config/pages/General/index.jsx:49-69]()
- `t(\`services.translate.${serviceName}.title\`)` [src/services/translate/index.jsx:1-43]()

### Language Switching Implementation

Language switching is managed in the General settings page:

1. User selects a language from the `app_language` dropdown.
2. The application calls `i18n.changeLanguage(key)` [src/window/Config/pages/General/index.jsx:167-170]().
3. The system tray is updated via `invoke('update_tray', { language: key, ... })` [src/window/Config/pages/General/index.jsx:169]().
4. All UI components re-render automatically due to the `react-i18next` observer.

**Sources**: [src/window/Config/pages/General/index.jsx:153-289](), [src/App.jsx:99-103]()

## Language Flags and Utils

The application provides utility functions and mappings for language handling:

- **Flag Mappings**: Defined in `src/utils/language.ts` to map language codes to country flags (e.g., `en` -> `gb`, `zh_cn` -> `cn`) [src/utils/language.ts:37-68]().
- **Language List**: A centralized list of supported language codes used for generating UI menus [src/utils/language.ts:3-34]().

**Sources**: [src/utils/language.ts:1-69]()

## Localization Workflow

### Selection to UI Update Sequence

```mermaid
sequenceDiagram
    participant User
    participant GeneralPage as "src/window/Config/pages/General"
    participant i18n as "i18next Instance"
    participant Store as "tauri-plugin-store"
    participant Tray as "System Tray (Rust)"
    participant Components as "React UI Components"
    
    User->>GeneralPage: Select "English" in Dropdown
    GeneralPage->>Store: setConfig('app_language', 'en')
    GeneralPage->>i18n: changeLanguage('en')
    i18n->>Components: Broadcast Language Change
    GeneralPage->>Tray: invoke('update_tray', { language: 'en' })
    Components-->>User: UI Re-renders in English
    Tray-->>User: Tray Menu updates to English
```

**Sources**: [src/window/Config/pages/General/index.jsx:167-170](), [src/App.jsx:99-103]()

## Adding New Languages

To add a new language to the system:

1. **Create File**: Add a new JSON file in `src/i18n/locales/` (e.g., `de_DE.json`).
2. **Translate Keys**: Copy the structure from `en_US.json` and provide translations.
3. **Register Resource**: Import the file in `src/i18n/index.jsx` and add it to the `resources` object [src/i18n/index.jsx:39-59]().
4. **Update Utils**: Add the language code to `languageList` and `LanguageFlag` enum in `src/utils/language.ts` [src/utils/language.ts:3-68]().
5. **Update UI**: Add a corresponding `DropdownItem` in the General settings page [src/window/Config/pages/General/index.jsx:172-286]().

**Sources**: [src/i18n/index.jsx:1-63](), [src/utils/language.ts:1-69](), [src/window/Config/pages/General/index.jsx:49-289]()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/backup.rs](src-tauri/src/backup.rs)
- [src-tauri/src/cmd.rs](src-tauri/src/cmd.rs)
- [src-tauri/src/error.rs](src-tauri/src/error.rs)
- [src/App.jsx](src/App.jsx)
- [src/hooks/useToastStyle.jsx](src/hooks/useToastStyle.jsx)
- [src/services/translate/youdao/info.ts](src/services/translate/youdao/info.ts)
- [src/utils/invoke_plugin.js](src/utils/invoke_plugin.js)
- [src/window/Config/pages/Backup/AliyunModal/index.jsx](src/window/Config/pages/Backup/AliyunModal/index.jsx)
- [src/window/Config/pages/Backup/index.jsx](src/window/Config/pages/Backup/index.jsx)
- [src/window/Config/pages/Backup/utils/aliyun.jsx](src/window/Config/pages/Backup/utils/aliyun.jsx)
- [src/window/Config/pages/Backup/utils/local.jsx](src/window/Config/pages/Backup/utils/local.jsx)
- [src/window/Config/pages/Backup/utils/webdav.jsx](src/window/Config/pages/Backup/utils/webdav.jsx)
- [src/window/Config/pages/General/index.jsx](src/window/Config/pages/General/index.jsx)
- [src/window/Config/pages/Service/PluginConfig/index.jsx](src/window/Config/pages/Service/PluginConfig/index.jsx)
- [src/window/Config/pages/Service/Recognize/ConfigModal/index.jsx](src/window/Config/pages/Service/Recognize/ConfigModal/index.jsx)
- [src/window/Config/pages/Service/Recognize/SelectModal/index.jsx](src/window/Config/pages/Service/Recognize/SelectModal/index.jsx)
- [src/window/Config/pages/Service/Recognize/ServiceItem/index.jsx](src/window/Config/pages/Service/Recognize/ServiceItem/index.jsx)
- [src/window/Config/pages/Service/SelectPluginModal/index.jsx](src/window/Config/pages/Service/SelectPluginModal/index.jsx)

</details>



The plugin system enables extensibility across all service categories in Pot Desktop. Users can install third-party plugins packaged as `.potext` files to add new translation providers, OCR engines, text-to-speech services, and vocabulary collection integrations. The system maintains a clear separation between built-in services and plugin services while providing a unified configuration and execution interface.

## Plugin Package Format

Plugins are distributed as `.potext` files, which are ZIP archives containing the plugin implementation and metadata.

### Package Structure

```mermaid
graph TB
    Package[".potext Package<br/>(ZIP Archive)"]
    InfoJSON["info.json<br/>Metadata"]
    Implementation["Implementation Files<br/>main.js and/or Binaries"]
    Icon["icon.png/svg<br/>(optional)"]
    
    Package --> InfoJSON
    Package --> Implementation
    Package --> Icon
    
    InfoJSON --> PluginType["plugin_type: string<br/>(translate/recognize/tts/collection)"]
    InfoJSON --> Display["display: string<br/>Service display name"]
    Implementation --> MainJS["main.js<br/>Required Entry Point"]
```

**Sources:** [src-tauri/src/cmd.rs:135-163]()

### info.json Metadata

The `info.json` file contains essential plugin metadata used during installation and runtime:

| Field | Type | Description |
|-------|------|-------------|
| `plugin_type` | string | Category: `translate`, `recognize`, `tts`, or `collection`. |
| `display` | string | Display name shown in UI. |
| `icon` | string | Relative path to icon file within package. |
| `homepage` | string | URL for the plugin's website. |
| `needs` | array | Configuration schema (inputs/selects) required by the plugin. |

**Sources:** [src-tauri/src/cmd.rs:150-157](), [src/window/Config/pages/Service/PluginConfig/index.jsx:24-55]()

## Plugin Types

The plugin system supports four service categories, each stored in separate directories under the application's configuration path:

- **translate**: Translation services.
- **recognize**: OCR and text recognition services.
- **tts**: Text-to-Speech services.
- **collection**: Vocabulary and flashcard integration services.

**Sources:** [src-tauri/src/cmd.rs:164-169](), [src/utils/invoke_plugin.js:12]()

## Plugin Storage Structure

Plugins are stored in the application configuration directory, organized by type. On installation, the ZIP contents are extracted into a folder named after the filename (minus the extension).

```mermaid
graph TB
    AppConfig["App Config Dir"]
    PluginsDir["plugins/"]
    
    TypeDir["{plugin_type}/<br/>(translate/recognize/...)"]
    PluginFolder["plugin_example/"]
    
    MainJS["main.js"]
    InfoJSON["info.json"]
    Binaries["Binary Executables<br/>(Optional)"]
    
    AppConfig --> PluginsDir
    PluginsDir --> TypeDir
    TypeDir --> PluginFolder
    PluginFolder --> MainJS
    PluginFolder --> InfoJSON
    PluginFolder --> Binaries
```

**Sources:** [src-tauri/src/cmd.rs:164-171](), [src/utils/invoke_plugin.js:10-13]()

## Plugin Lifecycle

### Installation Flow

Installation is handled by the `install_plugin` Tauri command, which validates the package structure before extraction.

```mermaid
sequenceDiagram
    participant UI as SelectPluginModal
    participant Cmd as install_plugin (Rust)
    participant FS as File System
    
    UI->>UI: Open File Dialog (*.potext)
    UI->>Cmd: invoke('install_plugin', {pathList})
    loop For each path
        Cmd->>Cmd: Validate filename starts with 'plugin'
        Cmd->>FS: Open ZipArchive
        Cmd->>Cmd: Read info.json to get plugin_type
        Cmd->>Cmd: Verify main.js exists
        Cmd->>FS: Extract to plugins/{type}/{name}
    end
    Cmd-->>UI: Return success_count
    UI->>UI: emit('reload_plugin_list')
```

**Sources:** [src-tauri/src/cmd.rs:131-176](), [src/window/Config/pages/Service/SelectPluginModal/index.jsx:100-127]()

### Uninstallation Flow

Plugins are removed by deleting their specific directory within the application configuration folder.

**Sources:** [src/window/Config/pages/Service/SelectPluginModal/index.jsx:72-87]()

## Service Instance System

The plugin system uses a service instance architecture. This allows users to create multiple "instances" of the same plugin (e.g., two different OpenAI accounts) with unique configurations.

### Instance Management Logic

Instances are identified by a key. Plugin instances are distinguished from built-in services by their naming convention.

- **Detection**: The system uses `getServiceSouceType` to check if a key belongs to a plugin.
- **UI Rendering**: `ServiceItem` and `ConfigModal` dynamically switch between built-in components and the generic `PluginConfig` component based on this source type.

**Sources:** [src/window/Config/pages/Service/Recognize/ServiceItem/index.jsx:24-27](), [src/window/Config/pages/Service/Recognize/ConfigModal/index.jsx:19-24]()

## Plugin Configuration UI

The `PluginConfig` component renders the configuration interface for any plugin based on the `needs` array defined in its metadata.

| Input Type | UI Element | Usage |
|------------|------------|-------|
| `input` | `Input` | For API keys, endpoints, or user IDs. |
| `select` | `Dropdown` | For selecting models, languages, or modes. |

**Sources:** [src/window/Config/pages/Service/PluginConfig/index.jsx:64-109]()

## Plugin Execution: invoke_plugin

The `invoke_plugin` mechanism is the bridge between the application's JavaScript environment and the plugin's code.

### The `invoke_plugin` Mechanism

When a plugin service is called, the application reads the `main.js` file and executes it using `eval()`, passing a `utils` object that provides access to system APIs.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction["User requests Translation/OCR"]
    end

    subgraph "Code Entity Space"
        InvokePlugin["invoke_plugin.js"]
        MainJS["plugin/main.js"]
        TauriCmd["run_binary (cmd.rs)"]
        
        InvokePlugin -->|eval| MainJS
        MainJS -->|calls| UtilsRun["utils.run()"]
        UtilsRun -->|invokes| TauriCmd
        TauriCmd -->|std::process::Command| Binary["External Binary"]
    end
    
    UserAction --> InvokePlugin
```

**Provided Utilities (`utils`):**
- `tauriFetch`: Perform network requests bypassing CORS.
- `readBinaryFile` / `readTextFile`: Access local files.
- `Database`: Interface with the plugin's SQL database.
- `CryptoJS`: Cryptographic functions.
- `run`: Execute binary files included in the plugin package.
- `osType`: Identify the operating system (`Windows_NT`, `Darwin`, `Linux`).

**Sources:** [src/utils/invoke_plugin.js:9-36](), [src-tauri/src/cmd.rs:179-209]()

### Binary Execution (`run_binary`)

Plugins can include platform-specific binaries. The `run_binary` command executes these files within the plugin's directory. On Windows, it uses `cmd /c` with the `CREATE_NO_WINDOW` flag (`0x08000000`) to prevent terminal popups.

**Sources:** [src-tauri/src/cmd.rs:179-209]()

## Backup Integration

Plugins are considered part of the user's core data. The backup system (supporting WebDAV, Local, and Aliyun) explicitly includes the `plugins` directory when creating or restoring archives.

**Sources:** [src-tauri/src/backup.rs:59-87](), [src-tauri/src/backup.rs:128-156]()

---

# Page: System Integration

# System Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/Cargo.lock](src-tauri/Cargo.lock)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)
- [src-tauri/src/clipboard.rs](src-tauri/src/clipboard.rs)
- [src-tauri/src/config.rs](src-tauri/src/config.rs)
- [src-tauri/src/main.rs](src-tauri/src/main.rs)
- [src-tauri/src/tray.rs](src-tauri/src/tray.rs)
- [src-tauri/src/window.rs](src-tauri/src/window.rs)
- [src-tauri/tauri.macos.conf.json](src-tauri/tauri.macos.conf.json)

</details>



## Purpose and Scope

This document provides an overview of Pot Desktop's native operating system integration features, which enable the application to operate as a system-level utility. System Integration encompasses three primary subsystems: the system tray menu, global keyboard shortcuts, and clipboard monitoring. These integrations allow Pot to remain accessible from anywhere in the operating system without requiring the main window to be visible.

For detailed information about each subsystem, see:
- [System Tray](#9.1) — Document system tray menu construction, event handling, dynamic menu updates, and platform-specific behaviors.
- [Global Hotkeys](#9.2) — Explain global hotkey registration for selection translate, input translate, OCR recognize, and OCR translate.
- [Clipboard Monitor](#9.3) — Detail clipboard monitoring subsystem, `ClipboardMonitorEnableWrapper` state management, and auto-translation workflow.

---

## System Integration Architecture

The system integration layer bridges Pot Desktop's core functionality with native OS features, enabling background operation and system-wide accessibility. All three integration subsystems are initialized during application startup and communicate with the window management system to trigger translation and OCR workflows.

### System Integration Map
The following diagram maps high-level system integration concepts to their corresponding Rust entities and files.

```mermaid
graph TB
    subgraph "Application Setup"
        Main["main.rs::main()"]
        Setup["main.rs::setup()"]
    end
    
    subgraph "System Integration Modules"
        TrayInit["tray.rs<br/>update_tray()"]
        HotkeyInit["hotkey.rs<br/>register_shortcut()"]
        ClipboardInit["clipboard.rs<br/>start_clipboard_monitor()"]
    end
    
    subgraph "Tauri Features"
        TauriSystemTray["Tauri SystemTray API<br/>'system-tray' feature"]
        TauriHotkey["Tauri GlobalShortcut API<br/>'global-shortcut-all' feature"]
        TauriClipboard["Tauri Clipboard API<br/>'clipboard-all' feature"]
    end
    
    subgraph "State Management"
        AppHandle["APP: OnceCell<AppHandle>"]
        ClipboardState["ClipboardMonitorEnableWrapper"]
        StoreWrapper["StoreWrapper (config.rs)"]
    end
    
    subgraph "Action Handlers"
        Windows["window.rs<br/>selection_translate()<br/>input_translate()<br/>ocr_recognize()<br/>ocr_translate()"]
        TrayHandler["tray.rs<br/>tray_event_handler()"]
        Config["config_window()"]
    end
    
    Main --> Setup
    Setup --> TrayInit
    Setup --> HotkeyInit
    Setup --> ClipboardInit
    
    TrayInit --> TauriSystemTray
    HotkeyInit --> TauriHotkey
    ClipboardInit --> TauriClipboard
    
    ClipboardInit --> ClipboardState
    Setup --> StoreWrapper
    
    TauriSystemTray --> TrayHandler
    TauriHotkey --> Windows
    TauriClipboard --> ClipboardInit
    
    TrayHandler --> Windows
    TrayHandler --> Config
    ClipboardInit --> Windows
    
    Setup --> AppHandle
    AppHandle --> TrayInit
    AppHandle --> HotkeyInit
    AppHandle --> ClipboardInit
```

**Sources:** [src-tauri/src/main.rs:44-161](), [src-tauri/Cargo.toml:17](), [src-tauri/src/tray.rs:18-19](), [src-tauri/src/clipboard.rs:7-8]()

---

## Core Components

### Global Application State

The application relies on several thread-safe wrappers to maintain state across the backend.

| Component | Type | Location | Purpose |
|-----------|------|----------|---------|
| `APP` | `OnceCell<tauri::AppHandle>` | [src-tauri/src/main.rs:39]() | Global application handle singleton for accessing Tauri APIs from anywhere |
| `StringWrapper` | `Mutex<String>` | [src-tauri/src/main.rs:42]() | Shared state for text currently being processed |
| `ClipboardMonitorEnableWrapper` | `Mutex<String>` | [src-tauri/src/clipboard.rs:5]() | Atomic state to control the clipboard monitoring loop |
| `StoreWrapper` | `Mutex<Store<Wry>>` | [src-tauri/src/config.rs:9]() | Persistent configuration storage wrapper |

**Sources:** [src-tauri/src/main.rs:39-42](), [src-tauri/src/clipboard.rs:5](), [src-tauri/src/config.rs:9]()

---

## Initialization Sequence

The system integration components are initialized in the `setup` closure within `main()`.

```mermaid
sequenceDiagram
    participant Main as main.rs::main()
    participant Setup as setup closure
    participant Config as config.rs
    participant Tray as tray.rs
    participant Hotkey as hotkey module
    participant Clipboard as clipboard.rs
    
    Main->>Setup: Builder.setup()
    
    Note over Setup: Platform-specific setup (macOS policy)
    Setup->>Setup: APP.get_or_init(app.handle())
    
    Setup->>Config: init_config(app)
    
    Setup->>Tray: update_tray()
    Note over Tray: Localizes and builds SystemTrayMenu
    
    Setup->>Hotkey: register_shortcut("all")
    Note over Hotkey: Binds keys to window actions
    
    Setup->>Setup: app.manage(ClipboardMonitorEnableWrapper)
    Setup->>Clipboard: start_clipboard_monitor()
    Note over Clipboard: Spawns async loop
    
    Setup-->>Main: Initialization complete
```

**Sources:** [src-tauri/src/main.rs:67-128](), [src-tauri/src/tray.rs:18-38]()

---

## Integration Points

### System Tray
The tray serves as the primary persistent UI. It is dynamically updated via `update_tray` to reflect current application settings like language and auto-copy modes. Event handling is centralized in `tray_event_handler`.
For details, see [System Tray](#9.1).

### Global Hotkeys
Hotkeys are registered during startup via `register_shortcut`. These allow users to trigger translation and OCR functions without focusing the app. Failures in registration (e.g., key conflicts) are reported via system notifications.
For details, see [Global Hotkeys](#9.2).

### Clipboard Monitor
The clipboard monitor is an asynchronous task spawned at startup. It polls the system clipboard every 500ms and triggers `text_translate` if the content has changed and monitoring is enabled.
For details, see [Clipboard Monitor](#9.3).

**Sources:** [src-tauri/src/main.rs:93-101](), [src-tauri/src/tray.rs:99-121](), [src-tauri/src/clipboard.rs:7-33]()

---

## Platform-Specific Considerations

The integration behavior varies based on the target operating system:

- **macOS**: Sets `ActivationPolicy::Accessory` to keep the app out of the Dock and checks accessibility permissions via `macos-accessibility-client`. Icons are set as templates for theme support.
- **Windows**: Supports a specific `tray_click_event` configuration for left-click actions on the tray icon.
- **Linux**: Certain visual features like window shadows and tray tooltips are restricted or disabled due to environment limitations.

**Sources:** [src-tauri/src/main.rs:69-75](), [src-tauri/src/tray.rs:60-63](), [src-tauri/src/window.rs:106-109](), [src-tauri/tauri.macos.conf.json:3-6]()

---

## Configuration and State Synchronization

System integration components synchronize their behavior using the persistent store managed in `config.rs`.

| Key | Usage |
|-----|-------|
| `clipboard_monitor` | Read by `start_clipboard_monitor` to determine if the loop should process text. |
| `app_language` | Used by `update_tray` to select the correct localized menu structure. |
| `translate_auto_copy` | Updates the tray menu checkmarks and controls post-translation behavior. |

**Sources:** [src-tauri/src/tray.rs:22-38](), [src-tauri/src/clipboard.rs:11-15](), [src-tauri/src/config.rs:168-182]()

---

# Page: System Tray

# System Tray

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/clipboard.rs](src-tauri/src/clipboard.rs)
- [src-tauri/src/cmd.rs](src-tauri/src/cmd.rs)
- [src-tauri/src/tray.rs](src-tauri/src/tray.rs)
- [src-tauri/tauri.macos.conf.json](src-tauri/tauri.macos.conf.json)
- [src/App.jsx](src/App.jsx)
- [src/window/Config/pages/General/index.jsx](src/window/Config/pages/General/index.jsx)

</details>



The system tray provides persistent access to Pot Desktop's core functionality through a native OS menu. It enables users to quickly trigger translation workflows, toggle settings, and access configuration without opening dedicated windows. The tray icon remains visible in the system notification area and serves as the primary control point for background features.

For information about global hotkeys that complement tray actions, see [Global Hotkeys](#9.2). For clipboard monitoring configuration, see [Clipboard Monitor](#9.3).

## Menu Structure

The system tray menu is constructed in [src-tauri/src/tray.rs]() using Tauri's `SystemTrayMenu` API. The menu follows a consistent structure across all supported languages:

```mermaid
graph TB
    Root["SystemTrayMenu"]
    
    InputTranslate["input_translate<br/>(Input Translate)"]
    ClipboardMonitor["clipboard_monitor<br/>(Clipboard Monitor)<br/>Toggleable"]
    
    AutoCopySubmenu["Auto Copy Submenu"]
    CopySource["copy_source<br/>(Source)"]
    CopyTarget["copy_target<br/>(Target)"]
    CopySourceTarget["copy_source_target<br/>(Source+Target)"]
    CopyDisable["copy_disable<br/>(Disable)"]
    
    Sep1["Separator"]
    
    OCRRecognize["ocr_recognize<br/>(OCR Recognize)"]
    OCRTranslate["ocr_translate<br/>(OCR Translate)"]
    
    Sep2["Separator"]
    
    Config["config<br/>(Config)"]
    CheckUpdate["check_update<br/>(Check Update)"]
    ViewLog["view_log<br/>(View Log)"]
    
    Sep3["Separator"]
    
    Restart["restart<br/>(Restart)"]
    Quit["quit<br/>(Quit)"]
    
    Root --> InputTranslate
    Root --> ClipboardMonitor
    Root --> AutoCopySubmenu
    AutoCopySubmenu --> CopySource
    AutoCopySubmenu --> CopyTarget
    AutoCopySubmenu --> CopySourceTarget
    AutoCopySubmenu --> CopyDisable
    Root --> Sep1
    Root --> OCRRecognize
    Root --> OCRTranslate
    Root --> Sep2
    Root --> Config
    Root --> CheckUpdate
    Root --> ViewLog
    Root --> Sep3
    Root --> Restart
    Root --> Quit
```

**Sources:** [src-tauri/src/tray.rs:206-242]()

### Menu Item Specifications

| Menu Item ID | Function | Type | Default State |
|--------------|----------|------|---------------|
| `input_translate` | Opens input translation window | Action | - |
| `clipboard_monitor` | Toggles clipboard monitoring | Checkbox | From config |
| `copy_source` | Sets auto-copy to source text only | Radio | Selected if mode = "source" |
| `copy_target` | Sets auto-copy to target text only | Radio | Selected if mode = "target" |
| `copy_source_target` | Sets auto-copy to both texts | Radio | Selected if mode = "source_target" |
| `copy_disable` | Disables auto-copy | Radio | Selected if mode = "disable" |
| `ocr_recognize` | Triggers screenshot OCR workflow | Action | - |
| `ocr_translate` | Triggers screenshot translation | Action | - |
| `config` | Opens configuration window | Action | - |
| `check_update` | Opens updater window | Action | - |
| `view_log` | Opens application log directory | Action | - |
| `restart` | Restarts the application | Action | - |
| `quit` | Exits the application | Action | - |

**Sources:** [src-tauri/src/tray.rs:103-118]()

## Dynamic Menu Updates

The `update_tray` command updates the tray menu dynamically based on application state:

```mermaid
graph LR
    TriggerUpdate["update_tray()<br/>Command"]
    
    ReadLanguage["Read app_language<br/>from config"]
    ReadCopyMode["Read translate_auto_copy<br/>from config"]
    ReadClipboard["Read clipboard_monitor<br/>from config"]
    
    SelectBuilder["Select tray_menu_XX()<br/>based on language"]
    
    SetMenu["tray_handle.set_menu()"]
    SetTooltip["tray_handle.set_tooltip()<br/>(macOS, Windows only)"]
    
    UpdateClipboard["set_selected() on<br/>clipboard_monitor item"]
    UpdateCopyMode["set_selected() on<br/>copy mode items"]
    
    TriggerUpdate --> ReadLanguage
    TriggerUpdate --> ReadCopyMode
    TriggerUpdate --> ReadClipboard
    
    ReadLanguage --> SelectBuilder
    SelectBuilder --> SetMenu
    SetMenu --> SetTooltip
    
    ReadClipboard --> UpdateClipboard
    ReadCopyMode --> UpdateCopyMode
```

**Sources:** [src-tauri/src/tray.rs:18-97]()

### Configuration Keys

The tray system reads and writes the following configuration keys:

| Key | Type | Default | Purpose |
|-----|------|---------|---------|
| `app_language` | String | "en" | Determines which `tray_menu_XX()` function to call |
| `translate_auto_copy` | String | "disable" | Controls which auto-copy item is selected |
| `clipboard_monitor` | Boolean | false | Controls clipboard monitor checkbox state |
| `tray_click_event` | String | "config" | (Windows only) Action on tray left-click |

**Sources:** [src-tauri/src/tray.rs:21-38](), [src-tauri/src/tray.rs:65-76]()

### Update Triggers

The `update_tray()` command is invoked in several scenarios:

1. **Language change**: When user changes app language in settings.
2. **Copy mode change**: After auto-copy mode is updated via tray menu ([src-tauri/src/tray.rs:175]()).
3. **Initial setup**: During application startup.
4. **Manual refresh**: After configuration changes.

## Event Handling System

The `tray_event_handler()` function processes all tray interactions:

```mermaid
graph TB
    Event["SystemTrayEvent"]
    
    LeftClick["LeftClick<br/>(Windows only)"]
    MenuClick["MenuItemClick"]
    
    TrayClickAction["on_tray_click()<br/>Read tray_click_event config"]
    ActionSwitch["Execute configured action"]
    
    MenuIdSwitch["Match menu item id"]
    
    InputTranslate["on_input_translate_click()<br/>→ input_translate()"]
    ClipboardToggle["on_clipboard_monitor_click()<br/>Toggle & update state"]
    CopyMode["on_auto_copy_click()<br/>Set config & emit event"]
    OCRRecognize["on_ocr_recognize_click()<br/>→ ocr_recognize()"]
    OCRTranslate["on_ocr_translate_click()<br/>→ ocr_translate()"]
    ConfigWin["on_config_click()<br/>→ config_window()"]
    Update["on_check_update_click()<br/>→ updater_window()"]
    ViewLog["on_view_log_click()<br/>Open log directory"]
    Restart["on_restart_click()<br/>app.restart()"]
    Quit["on_quit_click()<br/>Unregister shortcuts & exit"]
    
    Event --> LeftClick
    Event --> MenuClick
    
    LeftClick --> TrayClickAction
    TrayClickAction --> ActionSwitch
    
    MenuClick --> MenuIdSwitch
    
    MenuIdSwitch --> InputTranslate
    MenuIdSwitch --> ClipboardToggle
    MenuIdSwitch --> CopyMode
    MenuIdSwitch --> OCRRecognize
    MenuIdSwitch --> OCRTranslate
    MenuIdSwitch --> ConfigWin
    MenuIdSwitch --> Update
    MenuIdSwitch --> ViewLog
    MenuIdSwitch --> Restart
    MenuIdSwitch --> Quit
```

**Sources:** [src-tauri/src/tray.rs:99-121]()

### Clipboard Monitor Toggle

The clipboard monitor toggle demonstrates state synchronization across multiple systems:

```mermaid
sequenceDiagram
    participant User
    participant TrayMenu as "clipboard_monitor<br/>MenuItem"
    participant Handler as "on_clipboard_monitor_click()"
    participant Config as "Config System"
    participant State as "ClipboardMonitorEnableWrapper"
    participant Monitor as "Clipboard Monitor Thread"
    
    User->>TrayMenu: Click checkbox
    TrayMenu->>Handler: MenuItemClick event
    Handler->>Config: Read current state
    Config-->>Handler: enable_clipboard_monitor
    Handler->>Handler: Toggle: current = !enable
    Handler->>Config: set("clipboard_monitor", current)
    Handler->>State: Update Mutex<String>
    Note over State: Changes "false" → "true"<br/>or "true" → "false"
    
    alt current == true
        Handler->>Monitor: start_clipboard_monitor()
        Note over Monitor: Spawns async task
    end
    
    Handler->>TrayMenu: set_selected(current)
    Note over TrayMenu: Updates checkmark
```

**Sources:** [src-tauri/src/tray.rs:144-169](), [src-tauri/src/clipboard.rs:5-33]()

### Auto Copy Mode Change

When a user selects an auto-copy mode, the system performs three actions:

1. **Persist to config**: `set("translate_auto_copy", mode)` ([src-tauri/src/tray.rs:173]()).
2. **Emit event**: `app.emit_all("translate_auto_copy_changed", mode)` notifies frontend ([src-tauri/src/tray.rs:174]()).
3. **Update tray menu**: Calls `update_tray()` to refresh radio button selection ([src-tauri/src/tray.rs:175]()).

**Sources:** [src-tauri/src/tray.rs:171-176]()

## Internationalization Support

The tray menu supports 11 languages through dedicated builder functions:

| Language Code | Function Name | Example Item |
|---------------|---------------|--------------|
| `en` | `tray_menu_en()` | "Input Translate" |
| `zh_cn` | `tray_menu_zh_cn()` | "输入翻译" |
| `zh_tw` | `tray_menu_zh_tw()` | "輸入翻譯" |
| `ja` | `tray_menu_ja()` | "翻訳を入力" |
| `ko` | `tray_menu_ko()` | "입력 번역" |
| `fr` | `tray_menu_fr()` | "Traduction d'entrée" |
| `de` | `tray_menu_de()` | "Eingabeübersetzung" |
| `ru` | `tray_menu_ru()` | "Ввод перевода" |
| `pt_br` | `tray_menu_pt_br()` | "Traduzir Entrada" |
| `fa` | `tray_menu_fa()` | "متن" |
| `uk` | `tray_menu_uk()` | "Введення перекладу" |

Each builder function constructs an identical menu structure with localized strings. The menu item IDs remain constant across languages to ensure event handling consistency.

**Sources:** [src-tauri/src/tray.rs:45-58](), [src-tauri/src/tray.rs:206-633]()

### Menu Construction Pattern

All language-specific menu builders follow this pattern:

```rust
fn tray_menu_XX() -> tauri::SystemTrayMenu {
    let input_translate = CustomMenuItem::new("input_translate", "<localized>");
    let clipboard_monitor = CustomMenuItem::new("clipboard_monitor", "<localized>");
    // ... more items
    
    SystemTrayMenu::new()
        .add_item(input_translate)
        .add_item(clipboard_monitor)
        .add_submenu(SystemTraySubmenu::new(
            "<localized submenu title>",
            SystemTrayMenu::new()
                .add_item(copy_source)
                .add_item(copy_target)
                .add_item(copy_source_target)
                .add_native_item(SystemTrayMenuItem::Separator)
                .add_item(copy_disable),
        ))
        .add_native_item(SystemTrayMenuItem::Separator)
        // ... rest of menu
}
```

**Sources:** [src-tauri/src/tray.rs:206-242]()

## Platform-Specific Behaviors

### Windows Left-Click Handler

On Windows, left-clicking the tray icon triggers a configurable action:

```mermaid
graph TB
    LeftClick["SystemTrayEvent::LeftClick<br/>(Windows only)"]
    
    ReadConfig["Read tray_click_event<br/>from config"]
    
    Config["config → config_window()"]
    Translate["translate → input_translate()"]
    OCRRecognize["ocr_recognize → ocr_recognize()"]
    OCRTranslate["ocr_translate → ocr_translate()"]
    Disable["disable → (no action)"]
    
    LeftClick --> ReadConfig
    ReadConfig --> Config
    ReadConfig --> Translate
    ReadConfig --> OCRRecognize
    ReadConfig --> OCRTranslate
    ReadConfig --> Disable
```

**Sources:** [src-tauri/src/tray.rs:101-102](), [src-tauri/src/tray.rs:123-140]()

### macOS Icon Configuration

macOS uses a template icon that adapts to the system theme (light/dark mode):

```json
{
    "tauri": {
        "systemTray": {
            "iconPath": "icons_mac/tray.ico",
            "iconAsTemplate": true
        }
    }
}
```

The `iconAsTemplate: true` setting allows the OS to automatically adjust icon color based on the menu bar appearance.

**Sources:** [src-tauri/tauri.macos.conf.json:3-6]()

### Tooltip Display

The tray tooltip displays the application version, but is not supported on Linux:

```rust
#[cfg(not(target_os = "linux"))]
tray_handle
    .set_tooltip(&format!("pot {}", app_handle.package_info().version))
    .unwrap();
```

**Sources:** [src-tauri/src/tray.rs:60-63]()

## Integration with Core Features

### Window Management

The tray menu directly invokes window creation functions from [src-tauri/src/window.rs]():

- `input_translate()` - Opens the translate window.
- `ocr_recognize()` - Opens screenshot capture + recognize window.
- `ocr_translate()` - Opens screenshot capture + translate window.
- `config_window()` - Opens configuration window.
- `updater_window()` - Opens update management window.

**Sources:** [src-tauri/src/tray.rs:1-7]()

### System Operations

Special operations are integrated into the tray:

**View Log** opens the application log directory using Tauri's shell API:

```rust
fn on_view_log_click(app: &AppHandle) {
    use tauri::api::path::app_log_dir;
    let log_path = app_log_dir(&app.config()).unwrap();
    tauri::api::shell::open(&app.shell_scope(), log_path.to_str().unwrap(), None).unwrap();
}
```

**Restart** calls `app.restart()` which relaunches the application.

**Quit** unregisters all global shortcuts before exiting to prevent orphaned hotkeys:

```rust
fn on_quit_click(app: &AppHandle) {
    app.global_shortcut_manager().unregister_all().unwrap();
    info!("============== Quit App ==============");
    app.exit(0);
}
```

**Sources:** [src-tauri/src/tray.rs:191-204]()

### State Synchronization

The tray menu maintains synchronization with application state through two mechanisms:

1. **Read from config**: Initial state and updates from user settings.
2. **Update via events**: Frontend can trigger `update_tray()` command to refresh menu.

The auto-copy mode change emits a `translate_auto_copy_changed` event that the frontend listens to, ensuring UI consistency across windows and the tray menu.

**Sources:** [src-tauri/src/tray.rs:174]()

---

# Page: Global Hotkeys

# Global Hotkeys

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/Cargo.lock](src-tauri/Cargo.lock)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)
- [src-tauri/src/config.rs](src-tauri/src/config.rs)
- [src-tauri/src/main.rs](src-tauri/src/main.rs)
- [src-tauri/src/window.rs](src-tauri/src/window.rs)
- [src/i18n/locales/en_US.json](src/i18n/locales/en_US.json)
- [src/i18n/locales/zh_CN.json](src/i18n/locales/zh_CN.json)
- [src/main.jsx](src/main.jsx)
- [src/services/translate/deepl/Config.jsx](src/services/translate/deepl/Config.jsx)
- [src/services/translate/deepl/index.jsx](src/services/translate/deepl/index.jsx)
- [src/services/translate/index.jsx](src/services/translate/index.jsx)
- [src/utils/env.js](src/utils/env.js)
- [src/window/Config/components/SideBar/index.jsx](src/window/Config/components/SideBar/index.jsx)
- [src/window/Config/pages/Hotkey/index.jsx](src/window/Config/pages/Hotkey/index.jsx)
- [src/window/Config/routes/index.jsx](src/window/Config/routes/index.jsx)

</details>



Global hotkeys enable users to trigger Pot Desktop's core translation and OCR functions from anywhere in the operating system, without requiring the application window to be focused. The system supports four primary hotkey actions: selection translation, input translation, OCR text recognition, and OCR translation. For information about the actions these hotkeys trigger, see [Window System](#3.4) and [Translation System](#4).

The hotkey system consists of a Rust backend that registers OS-level shortcuts using Tauri's `global-shortcut` API, a React-based configuration interface for users to customize key bindings, and integration points with the window management system to execute the appropriate workflows.

## Hotkey Actions

Pot Desktop supports four distinct global hotkey actions, each mapped to a specific workflow:

| Hotkey Action | Config Key | Default Trigger | Target Function | Description |
|--------------|-----------|-----------------|-----------------|-------------|
| Selection Translate | `hotkey_selection_translate` | None | `selection_translate()` | Captures selected text and opens translate window |
| Input Translate | `hotkey_input_translate` | None | `input_translate()` | Opens translate window for manual text entry |
| OCR Recognize | `hotkey_ocr_recognize` | None | `ocr_recognize()` | Captures screen region and performs OCR |
| OCR Translate | `hotkey_ocr_translate` | None | `ocr_translate()` | Captures screen region, performs OCR, and translates |

**Sources:** [src/i18n/locales/en_US.json:147-156](), [src/i18n/locales/zh_CN.json:147-156](), [src/window/Config/pages/Hotkey/index.jsx:49-52]()

## Architecture Overview

```mermaid
graph TB
    User["User Presses<br/>Hotkey"]
    OS["Operating System<br/>Global Shortcut Handler"]
    
    subgraph "Tauri Backend (Rust)"
        GlobalShortcut["tauri::GlobalShortcut<br/>global-shortcut-all feature"]
        HotkeyModule["hotkey module<br/>hotkey.rs"]
        RegisterAll["register_shortcut('all')<br/>Called at startup"]
        RegisterFrontend["register_shortcut_by_frontend<br/>Tauri command"]
    end
    
    subgraph "Configuration Store"
        ConfigKeys["Config Keys:<br/>hotkey_selection_translate<br/>hotkey_input_translate<br/>hotkey_ocr_recognize<br/>hotkey_ocr_translate"]
    end
    
    subgraph "Window Actions"
        SelectionTranslate["selection_translate()<br/>window.rs"]
        InputTranslate["input_translate()<br/>window.rs"]
        OcrRecognize["ocr_recognize()<br/>window.rs"]
        OcrTranslate["ocr_translate()<br/>window.rs"]
    end
    
    subgraph "Frontend UI"
        HotkeyUI["Hotkey Config Page<br/>pages/Hotkey/index.jsx"]
        KeyDown["keyDown()<br/>Keyboard event handler"]
        UseConfig["useConfig hooks<br/>Read/write config"]
    end
    
    User --> OS
    OS --> GlobalShortcut
    GlobalShortcut --> HotkeyModule
    
    HotkeyModule --> SelectionTranslate
    HotkeyModule --> InputTranslate
    HotkeyModule --> OcrRecognize
    HotkeyModule --> OcrTranslate
    
    RegisterAll --> ConfigKeys
    RegisterFrontend --> ConfigKeys
    ConfigKeys --> HotkeyModule
    
    HotkeyUI --> KeyDown
    KeyDown --> UseConfig
    UseConfig --> ConfigKeys
    HotkeyUI --> RegisterFrontend
```

**Hotkey Registration and Execution Flow**

The architecture follows a two-phase pattern: initialization and runtime execution. During application startup, `register_shortcut("all")` reads the four hotkey configuration keys and registers them with the operating system [src-tauri/src/main.rs:93-101](). When a user presses a registered hotkey, the OS notifies Tauri's global shortcut handler, which invokes the corresponding window action function defined in `window.rs`.

**Sources:** [src-tauri/src/main.rs:9,22,93](), [src-tauri/Cargo.toml:17](), [src-tauri/src/window.rs:1-12]()

## Backend Registration System

The Rust backend manages global shortcut registration through the `hotkey` module [src-tauri/src/main.rs:9](), which integrates with Tauri's `global-shortcut` API enabled via the `global-shortcut-all` feature in `Cargo.toml` [src-tauri/Cargo.toml:17]().

### Initialization Process

```mermaid
sequenceDiagram
    participant App as main.rs setup()
    participant HotkeyMod as hotkey module
    participant Config as config::get()
    participant Tauri as GlobalShortcut API
    participant OS as Operating System
    
    App->>HotkeyMod: register_shortcut("all")
    HotkeyMod->>Config: get("hotkey_selection_translate")
    Config-->>HotkeyMod: "Ctrl+Alt+S"
    HotkeyMod->>Tauri: register("Ctrl+Alt+S", callback)
    Tauri->>OS: Register global shortcut
    
    Note over HotkeyMod,Config: Repeat for other 3 hotkeys
    
    HotkeyMod->>Config: get("hotkey_input_translate")
    HotkeyMod->>Config: get("hotkey_ocr_recognize")
    HotkeyMod->>Config: get("hotkey_ocr_translate")
    
    alt Registration Success
        OS-->>App: Ok(())
    else Registration Failure
        OS-->>App: Err(e)
        App->>App: Show notification
    end
```

**Registration at Startup**

During application setup in `main.rs`, the `register_shortcut("all")` function is called [src-tauri/src/main.rs:93](). The function retrieves each hotkey string from the configuration store using keys like `hotkey_selection_translate` [src/window/Config/pages/Hotkey/index.jsx:49](), then registers them with the OS. If registration fails (e.g., shortcut already in use), a system notification is displayed [src-tauri/src/main.rs:95-101]().

**Sources:** [src-tauri/src/main.rs:93-101](), [src-tauri/src/config.rs:168-175]()

### Runtime Registration Command

The `register_shortcut_by_frontend` Tauri command allows the frontend configuration UI to dynamically register or update hotkeys without requiring an application restart [src-tauri/src/main.rs:141]():

```mermaid
sequenceDiagram
    participant UI as Hotkey Config UI
    participant Invoke as invoke()
    participant Cmd as register_shortcut_by_frontend
    participant Unregister as unregister()
    participant Register as register()
    participant Config as config::set()
    
    UI->>Invoke: register_shortcut_by_frontend({name, shortcut})
    Invoke->>Cmd: Execute command
    Cmd->>Unregister: Unregister old shortcut
    Cmd->>Register: Register new shortcut
    Register-->>Cmd: Result
    alt Success
        Cmd->>Config: set(name, shortcut)
        Cmd-->>UI: Ok(())
    else Failure
        Cmd-->>UI: Err(message)
    end
```

**Dynamic Registration Flow**

When users configure a hotkey through the UI, the frontend calls `register_shortcut_by_frontend` [src-tauri/src/main.rs:141]() with the action name and shortcut string. The backend handles unregistering the old sequence before applying the new one. Successful registration triggers a configuration update via `config::set()` [src-tauri/src/config.rs:177-182]().

**Sources:** [src-tauri/src/main.rs:141](), [src/window/Config/pages/Hotkey/index.jsx:101-112](), [src-tauri/src/config.rs:177-182]()

## Configuration Interface

The frontend provides a dedicated Hotkey configuration page at `/hotkey` within the Config window [src/window/Config/routes/index.jsx:26-28]().

### UI Components

The configuration interface consists of four `Input` components. Each field captures keyboard events when focused, converts combinations to Tauri's format, and allows registration [src/window/Config/pages/Hotkey/index.jsx:117-247]().

### Key Capture Mechanism

```mermaid
graph TB
    UserPressKey["User Presses Key<br/>while input focused"]
    OnKeyDown["onKeyDown event handler"]
    
    subgraph "keyDown() Function"
        PreventDefault["e.preventDefault()"]
        CheckBackspace["e.keyCode === 8?"]
        BuildModifiers["Build modifier string<br/>Ctrl, Shift, Meta, Alt"]
        ParseCode["Parse e.code"]
        KeyMapLookup["Look up in keyMap"]
        CombineString["Combine modifiers + key"]
    end
    
    SetState["setSelectionTranslate(newValue)"]
    DisplayValue["Display in input field"]
    
    UserPressKey --> OnKeyDown
    OnKeyDown --> PreventDefault
    PreventDefault --> CheckBackspace
    
    CheckBackspace -->|Yes| SetState
    CheckBackspace -->|No| BuildModifiers
    
    BuildModifiers --> ParseCode
    ParseCode --> KeyMapLookup
    KeyMapLookup --> CombineString
    CombineString --> SetState
    SetState --> DisplayValue
```

**Key Combination Parsing**

The `keyDown` function intercepts keyboard events and constructs a Tauri-compatible shortcut string [src/window/Config/pages/Hotkey/index.jsx:15-94](). It processes modifiers (Ctrl, Shift, Meta/Command, Alt) and maps the main key code using a `keyMap`. Backspace (keyCode 8) is used to clear the binding [src/window/Config/pages/Hotkey/index.jsx:22]().

**Sources:** [src/window/Config/pages/Hotkey/index.jsx:15-94]()

### Registration Validation

Before registering, the UI checks if the shortcut is already in use using `isRegistered()` from the Tauri API [src/window/Config/pages/Hotkey/index.jsx:96-114]().

## Hotkey Format Specification

Tauri global shortcuts follow the format: `Modifier[+Modifier]+Key`.

### Platform-Specific Modifiers

| Modifier | Windows/Linux | macOS |
|----------|---------------|-------|
| Control | `Ctrl` | `Ctrl` |
| Shift | `Shift` | `Shift` |
| Alt | `Alt` | `Alt` |
| Meta/Windows/Command | `Super` | `Command` |

The frontend detects the OS and uses the appropriate modifier name when constructing hotkey strings [src/window/Config/pages/Hotkey/index.jsx:63-74]().

**Sources:** [src/window/Config/pages/Hotkey/index.jsx:63-74](), [src-tauri/Cargo.toml:44-52]()

## Integration with Application Workflows

Each hotkey maps to a specific function in `window.rs` that initiates a workflow:

### Selection Translation Flow

The `selection_translate()` function uses the `selection` crate [src-tauri/Cargo.toml:25]() to capture text. If successful, it stores the text in the global `StringWrapper` [src-tauri/src/main.rs:42]() and opens the translation window at the mouse position [src-tauri/src/window.rs:125-204]().

### Input Translation Flow

The `input_translate()` function opens the translate window centered on screen, signaling the UI to display an empty input field for manual text entry.

**Sources:** [src-tauri/src/window.rs:125-204](), [src-tauri/src/main.rs:42]()

## Configuration Storage

Hotkey bindings are persisted in the application's configuration store [src-tauri/src/config.rs:11-25]().

| Config Key | Type | Default | Purpose |
|-----------|------|---------|---------|
| `hotkey_selection_translate` | String | `""` | Selection translation shortcut |
| `hotkey_input_translate` | String | `""` | Input translation shortcut |
| `hotkey_ocr_recognize` | String | `""` | OCR recognition shortcut |
| `hotkey_ocr_translate` | String | `""` | OCR translation shortcut |

The `useConfig` hook [src/services/translate/deepl/Config.jsx:20-29]() provides reactive access to these values, persisting changes via `tauri-plugin-store` [src-tauri/Cargo.toml:21]().

**Sources:** [src-tauri/src/config.rs:11-25](), [src/window/Config/pages/Hotkey/index.jsx:49-52](), [src-tauri/Cargo.toml:21]()

---

# Page: Clipboard Monitor

# Clipboard Monitor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/Cargo.lock](src-tauri/Cargo.lock)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)
- [src-tauri/src/clipboard.rs](src-tauri/src/clipboard.rs)
- [src-tauri/src/config.rs](src-tauri/src/config.rs)
- [src-tauri/src/main.rs](src-tauri/src/main.rs)
- [src-tauri/src/tray.rs](src-tauri/src/tray.rs)
- [src-tauri/src/window.rs](src-tauri/src/window.rs)
- [src-tauri/tauri.macos.conf.json](src-tauri/tauri.macos.conf.json)

</details>



The clipboard monitor subsystem provides automatic translation of copied text by continuously polling the system clipboard and triggering translation when new content is detected. This feature enables a hands-free workflow where users can copy text from any application and have it automatically translated without manual intervention.

For information about the translation window that receives clipboard content, see [Translation System](#4). For global hotkey configuration, see [Global Hotkeys](#9.2). For system tray integration, see [System Tray](#9.1).

## Purpose and Architecture

The clipboard monitor implements a polling-based architecture that runs as a background async task. When enabled, it checks the system clipboard every 500 milliseconds for new text content and automatically invokes the translation workflow.

**Sources:** [src-tauri/src/clipboard.rs:7-33]()

### Core Components

| Component | Type | Purpose |
|-----------|------|---------|
| `ClipboardMonitorEnableWrapper` | State Wrapper | Holds monitor enable/disable state in thread-safe `Mutex<String>` [src-tauri/src/clipboard.rs:5]() |
| `start_clipboard_monitor` | Async Function | Spawns background task that polls clipboard at 500ms intervals [src-tauri/src/clipboard.rs:7-33]() |
| `on_clipboard_monitor_click` | Event Handler | Toggles monitor state from system tray menu click [src-tauri/src/tray.rs:144-170]() |
| `clipboard_monitor` | Config Key | Persistent boolean setting stored in config file [src-tauri/src/main.rs:117-123]() |

**Sources:** [src-tauri/src/clipboard.rs:5](), [src-tauri/src/clipboard.rs:7-33](), [src-tauri/src/tray.rs:144-170](), [src-tauri/src/main.rs:117-123]()

### State Management Architecture

```mermaid
graph TB
    ConfigFile["Config System<br/>config.rs"]
    StateWrapper["ClipboardMonitorEnableWrapper<br/>Mutex&lt;String&gt;"]
    TrayMenu["System Tray Menu<br/>tray.rs"]
    MonitorTask["Async Monitor Task<br/>start_clipboard_monitor"]
    
    ConfigFile -->|"get('clipboard_monitor')"| TrayMenu
    TrayMenu -->|"Menu click event"| ClickHandler["on_clipboard_monitor_click"]
    ClickHandler -->|"set('clipboard_monitor', current)"| ConfigFile
    ClickHandler -->|"state.0.lock().replace_range(..)"| StateWrapper
    ClickHandler -->|"if enabled"| MonitorTask
    StateWrapper -->|"try_lock().contains('true')"| MonitorTask
    TrayMenu -->|"set_selected(current)"| Display["Visual State in Tray"]
```

**Sources:** [src-tauri/src/tray.rs:144-170](), [src-tauri/src/clipboard.rs:5](), [src-tauri/src/clipboard.rs:12-14]()

## Activation and Deactivation Workflow

The clipboard monitor can be toggled from the system tray menu. The activation sequence coordinates three state updates: persistent configuration, in-memory state wrapper, and UI feedback.

```mermaid
sequenceDiagram
    participant User
    participant TrayMenu as "System Tray Menu"
    participant Handler as "on_clipboard_monitor_click"
    participant Config as "Config System (config.rs)"
    participant State as "ClipboardMonitorEnableWrapper"
    participant Task as "start_clipboard_monitor"
    
    User->>TrayMenu: Click "Clipboard Monitor"
    TrayMenu->>Handler: MenuItemClick event
    Handler->>Config: get("clipboard_monitor")
    Config-->>Handler: current value (bool)
    Handler->>Handler: current = !enable
    Handler->>Config: set("clipboard_monitor", current)
    Handler->>State: state.0.lock().replace_range(..)
    Handler->>State: Update to current.to_string()
    alt current == true
        Handler->>Task: start_clipboard_monitor(app_handle)
        Task->>Task: Spawn async loop
    end
    Handler->>TrayMenu: set_selected(current)
    TrayMenu-->>User: Visual feedback
```

**Sources:** [src-tauri/src/tray.rs:144-170](), [src-tauri/src/clipboard.rs:7-33]()

### Toggle Handler Implementation

The `on_clipboard_monitor_click` function at [src-tauri/src/tray.rs:144-170]() performs the following operations:

1. **Read Current State:** Retrieves current `clipboard_monitor` value from config, defaulting to `false` [src-tauri/src/tray.rs:145-151]().
2. **Toggle State:** Inverts the boolean value [src-tauri/src/tray.rs:152]().
3. **Update Persistent Config:** Calls `set("clipboard_monitor", current)` to persist new state [src-tauri/src/tray.rs:154]().
4. **Update Runtime State:** Acquires lock on `ClipboardMonitorEnableWrapper` and updates string value via `replace_range` [src-tauri/src/tray.rs:156-161]().
5. **Start Monitor:** If enabling, calls `start_clipboard_monitor(app_handle)` to spawn monitoring task [src-tauri/src/tray.rs:162-164]().
6. **Update UI:** Calls `set_selected(current)` on tray menu item to reflect new state [src-tauri/src/tray.rs:166-169]().

**Sources:** [src-tauri/src/tray.rs:144-170]()

## Monitoring Loop Implementation

The core monitoring logic runs in an asynchronous task spawned by `start_clipboard_monitor`. The loop polls the clipboard at 500-millisecond intervals and maintains a `pre_text` variable to detect changes.

```mermaid
graph TD
    Start["start_clipboard_monitor"]
    Spawn["tauri::async_runtime::spawn"]
    Init["pre_text = ''"]
    Loop["Loop iteration"]
    GetState["handle.state::<br/>ClipboardMonitorEnableWrapper>"]
    TryLock["state.0.try_lock()"]
    CheckEnabled{"clipboard_monitor<br/>.contains('true')?"}
    ReadClip["app_handle.clipboard_manager()<br/>.read_text()"]
    CheckResult{"Result Ok?"}
    CheckSome{"Some(v)?"}
    CheckDiff{"v != pre_text?"}
    Translate["text_translate(v.clone())"]
    UpdatePre["pre_text = v"]
    Sleep["std::thread::sleep(500ms)"]
    Break["Break loop"]
    
    Start --> Spawn
    Spawn --> Init
    Init --> Loop
    Loop --> GetState
    GetState --> TryLock
    TryLock --> CheckEnabled
    CheckEnabled -->|"Yes"| ReadClip
    CheckEnabled -->|"No"| Break
    ReadClip --> CheckResult
    CheckResult -->|"Ok"| CheckSome
    CheckResult -->|"Err"| Sleep
    CheckSome -->|"Some(v)"| CheckDiff
    CheckSome -->|"None"| Sleep
    CheckDiff -->|"Yes"| Translate
    CheckDiff -->|"No"| Sleep
    Translate --> UpdatePre
    UpdatePre --> Sleep
    Sleep --> Loop
```

**Sources:** [src-tauri/src/clipboard.rs:7-33]()

### Polling Interval and Text Comparison

The monitoring loop uses a fixed 500-millisecond polling interval configured at [src-tauri/src/clipboard.rs:30](). This provides a balance between responsiveness and system resource usage.

The deduplication mechanism compares clipboard content against `pre_text`:
- **Initial State:** `pre_text` starts as empty string `""` [src-tauri/src/clipboard.rs:9]().
- **On Change:** When `v != pre_text`, calls `text_translate(v.clone())` [src-tauri/src/clipboard.rs:18-19]().
- **Update Previous:** Sets `pre_text = v` to prevent duplicate triggers [src-tauri/src/clipboard.rs:20]().
- **Persistence:** `pre_text` persists across loop iterations to track last-seen content.

**Sources:** [src-tauri/src/clipboard.rs:7-33]()

## Integration with Translation System

When new clipboard text is detected, the monitor invokes `text_translate` to trigger the translation workflow. This function is imported from the window module.

```mermaid
graph LR
    ClipLoop["Clipboard Monitor Loop<br/>clipboard.rs"]
    TextTranslate["text_translate(text)<br/>window.rs"]
    TranslateWindow["Translate Window<br/>Show & populate"]
    
    ClipLoop -->|"Detected new text"| TextTranslate
    TextTranslate -->|"Open/focus window"| TranslateWindow
```

**Sources:** [src-tauri/src/clipboard.rs:1](), [src-tauri/src/clipboard.rs:19]()

## System Tray Menu Integration

The clipboard monitor toggle appears in the system tray menu across all supported languages. The menu item is created with ID `"clipboard_monitor"` and uses a checkbox-style selection indicator.

### Menu Item Configuration

The menu item is added to every language-specific tray menu function:

| Language | Menu Text | Function |
|----------|-----------|----------|
| English | "Clipboard Monitor" | `tray_menu_en` [src-tauri/src/tray.rs:210]() |
| Chinese (Simplified) | "监听剪切板" | `tray_menu_zh_cn` [src-tauri/src/tray.rs:246]() |
| Chinese (Traditional) | "偵聽剪貼簿" | `tray_menu_zh_tw` [src-tauri/src/tray.rs:285]() |
| Japanese | "クリップボードを監視する" | `tray_menu_ja` [src-tauri/src/tray.rs:324]() |
| Korean | "감청 전단판" | `tray_menu_ko` [src-tauri/src/tray.rs:363]() |
| French | "Surveiller le presse-papiers" | `tray_menu_fr` [src-tauri/src/tray.rs:402-403]() |
| German | "Zwischenablage überwachen" | `tray_menu_de` [src-tauri/src/tray.rs:441]() |
| Russian | "Следить за буфером обмена" | `tray_menu_ru` [src-tauri/src/tray.rs:480]() |
| Portuguese (Brazil) | "Monitorando a área de transferência" | `tray_menu_pt_br` [src-tauri/src/tray.rs:558-559]() |
| Persian | "گوش دادن به تخته برش" | `tray_menu_fa` [src-tauri/src/tray.rs:519]() |
| Ukrainian | "Стежити за буфером обміну" | `tray_menu_uk` [src-tauri/src/tray.rs:598]() |

**Sources:** [src-tauri/src/tray.rs:206-633]()

### Event Routing

The tray event handler at [src-tauri/src/tray.rs:99-121]() routes menu clicks to the appropriate handler:

```rust
SystemTrayEvent::MenuItemClick { id, .. } => match id.as_str() {
    "clipboard_monitor" => on_clipboard_monitor_click(app),
    // ... other menu items
}
```

**Sources:** [src-tauri/src/tray.rs:106]()

### State Synchronization

The `update_tray` command at [src-tauri/src/tray.rs:18-97]() synchronizes the menu item selection state with the configuration:

1. **Read Config:** Retrieves `clipboard_monitor` value at [src-tauri/src/tray.rs:65-71]().
2. **Set Selection:** Updates menu item checked state at [src-tauri/src/tray.rs:73-76]().

**Sources:** [src-tauri/src/tray.rs:65-76]()

## State Wrapper Design

The `ClipboardMonitorEnableWrapper` struct uses a string-based state representation rather than a simple boolean to enable safe cross-thread communication via Tauri's state management.

```rust
pub struct ClipboardMonitorEnableWrapper(pub Mutex<String>);
```

### Design Rationale

| Aspect | Implementation | Reason |
|--------|----------------|--------|
| **Type** | `Mutex<String>` | Thread-safe mutable state accessible from async task and event handlers [src-tauri/src/clipboard.rs:5]() |
| **String Value** | `"true"` or `"false"` | Enables atomic string manipulation via `replace_range` [src-tauri/src/tray.rs:161]() |
| **Lock Strategy** | `try_lock()` | Non-blocking check in monitoring loop prevents deadlocks [src-tauri/src/clipboard.rs:13]() |
| **State Check** | `.contains("true")` | Simple substring check for enabled state [src-tauri/src/clipboard.rs:14]() |

**Sources:** [src-tauri/src/clipboard.rs:5-14](), [src-tauri/src/tray.rs:156-161]()

## Configuration Persistence

The clipboard monitor state persists across application restarts through the configuration system using the `clipboard_monitor` key.

### Initialization Flow

On application startup, the system reads the persisted state and initializes the monitor:

1. **Main Setup:** Reads `clipboard_monitor` config in `main.rs` [src-tauri/src/main.rs:117-123]().
2. **State Management:** Registers `ClipboardMonitorEnableWrapper` with the current boolean as a string [src-tauri/src/main.rs:124-126]().
3. **Task Start:** Invokes `start_clipboard_monitor(app.handle())` [src-tauri/src/main.rs:127]().

**Sources:** [src-tauri/src/main.rs:117-127]()

---

# Page: Update System

# Update System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/package.yml](.github/workflows/package.yml)
- [src-tauri/src/updater.rs](src-tauri/src/updater.rs)
- [src-tauri/tauri.windows.conf.json](src-tauri/tauri.windows.conf.json)
- [src-tauri/webview.arm64.json](src-tauri/webview.arm64.json)
- [src-tauri/webview.x64.json](src-tauri/webview.x64.json)
- [src-tauri/webview.x86.json](src-tauri/webview.x86.json)
- [src/components/WindowControl/index.jsx](src/components/WindowControl/index.jsx)
- [src/window/Config/index.jsx](src/window/Config/index.jsx)
- [src/window/Updater/index.jsx](src/window/Updater/index.jsx)
- [updater/updater-for-fix-runtime.mjs](updater/updater-for-fix-runtime.mjs)
- [updater/updater.mjs](updater/updater.mjs)

</details>



This document details the automatic update system in Pot Desktop. The update system allows users to receive and install new versions of the application without manually downloading and installing them.

## Overview

Pot Desktop uses Tauri's built-in updater mechanism which enables self-updating capabilities across all supported platforms (Windows, macOS, and Linux). The system is configured to be non-intrusive by disabling default dialogs in favor of a custom React-based updater UI.

Key components include:
1. **Updater Window**: A custom React interface for changelog display and progress tracking.
2. **Update Manifests**: JSON files (`update.json`) that define available versions and platform-specific download links.
3. **CDN Proxy**: A download proxy (`dl.pot-app.com`) used to improve download reliability for users in regions with limited GitHub access.
4. **Signature Verification**: Minisign-based cryptographic verification of all update packages.

Sources:
- [src-tauri/webview.x64.json:29-37]()
- [src/window/Updater/index.jsx:17-55]()
- [updater/updater.mjs:1-45]()

## Architecture and Code Entities

The following diagram maps the update workflow to specific code entities and external infrastructure.

```mermaid
flowchart TD
    subgraph "Frontend (React)"
        UpdaterComp["Updater Component\n(src/window/Updater/index.jsx)"]
        CheckUpdate["checkUpdate()"]
        InstallUpdate["installUpdate()"]
    end

    subgraph "Backend (Rust Core)"
        UpdateLogic["updater.rs\n(src-tauri/src/updater.rs)"]
        CheckUpdateFn["check_update()"]
        UpdaterWinFn["updater_window()"]
    end

    subgraph "Tauri Internal"
        TauriUpdater["tauri::updater"]
        TauriEvent["tauri://update-download-progress"]
    end

    subgraph "Remote Infrastructure"
        Manifest["update.json\n(GitHub Release)"]
        CDN["dl.pot-app.com\n(CDN Proxy)"]
    end

    CheckUpdateFn -->|Spawn Task| TauriUpdater
    TauriUpdater -->|Fetch| Manifest
    CheckUpdateFn -->|If Available| UpdaterWinFn
    UpdaterWinFn -->|Create Window| UpdaterComp
    
    UpdaterComp --> CheckUpdate
    CheckUpdate --> TauriUpdater
    
    UpdaterComp --> InstallUpdate
    InstallUpdate -->|Download via| CDN
    TauriUpdater -->|Emit Progress| TauriEvent
    TauriEvent -->|Listen| UpdaterComp
```

**Update System Entity Map**

Sources:
- [src-tauri/src/updater.rs:5-28]()
- [src/window/Updater/index.jsx:2-8]()
- [src/window/Updater/index.jsx:43-53]()
- [updater/updater.mjs:13-24]()

## Update Manifest Generation

The update system requires specially formatted JSON manifests. These are generated automatically during the CI/CD process by Node.js scripts.

### Standard and Fix-Runtime Manifests
Pot Desktop maintains two update tracks:
1. **Standard**: Generated by `updater.mjs` [updater/updater.mjs:4-45]().
2. **Fix-Runtime (Windows)**: Generated by `updater-for-fix-runtime.mjs` [updater/updater-for-fix-runtime.mjs:4-33](). This track bundles a fixed version of the Microsoft WebView2 runtime for environments where the system-wide runtime is missing or incompatible [src-tauri/webview.x64.json:12-15]().

### Manifest Structure
The `updateData` object follows the Tauri updater schema:

| Field | Description | Source |
|-------|-------------|--------|
| `name` | The version tag (e.g., "3.0.0") | [updater/updater.mjs:27]() |
| `notes` | Release notes/changelog fetched from GitHub | [updater/updater.mjs:28]() |
| `pub_date` | ISO timestamp of the release | [updater/updater.mjs:29]() |
| `platforms` | Map of OS-Arch keys to signature and URL | [updater/updater.mjs:30-40]() |

The scripts use `getSignature()` to fetch `.sig` files from the release artifacts to populate the manifest [updater/updater.mjs:81-91]().

Sources:
- [updater/updater.mjs:26-41]()
- [updater/updater-for-fix-runtime.mjs:20-29]()
- [src-tauri/webview.x64.json:33-34]()

## Updater User Interface

The `Updater` component in `src/window/Updater/index.jsx` manages the user interaction during the update process.

### Workflow
1. **Check**: On mount, the window calls `checkUpdate()` [src/window/Updater/index.jsx:29]().
2. **Display**: If an update is available, the manifest body is rendered using `ReactMarkdown` [src/window/Updater/index.jsx:92-131]().
3. **Progress**: The component listens for `tauri://update-download-progress` events to update the `downloaded` and `total` state [src/window/Updater/index.jsx:43-53]().
4. **Installation**: When the user triggers `installUpdate()`, the application downloads and applies the patch [src/window/Updater/index.jsx:159]().
5. **Relaunch**: Upon successful installation, `relaunch()` is called to restart the app [src/window/Updater/index.jsx:162]().

### Visual Components
The UI uses `@nextui-org/react` components:
- `Skeleton`: Shown while fetching update info [src/window/Updater/index.jsx:81-90]().
- `Progress`: Displays download percentage calculated as `(downloaded / total) * 100` [src/window/Updater/index.jsx:136-150]().

Sources:
- [src/window/Updater/index.jsx:17-55]()
- [src/window/Updater/index.jsx:135-150]()
- [src/window/Updater/index.jsx:158-169]()

## Windows WebView2 Handling

Pot Desktop handles the Windows WebView2 requirement through specific build configurations.

```mermaid
graph LR
    subgraph "Standard Windows"
        WinConf["tauri.windows.conf.json"]
        WinConf -->|Mode| Embed["embedBootstrapper"]
    end

    subgraph "Fixed Runtime Windows"
        WebviewConf["webview.x64.json"]
        WebviewConf -->|Mode| Fixed["fixedRuntime"]
        WebviewConf -->|Path| RuntimePath["./Microsoft.WebView2.../"]
    end
```

**WebView2 Installation Modes**

- **Standard**: Uses `embedBootstrapper` which downloads the runtime if missing [src-tauri/tauri.windows.conf.json:12-15]().
- **Fixed**: Points to a local directory containing the runtime files [src-tauri/webview.x64.json:12-15](). This version uses a separate updater endpoint: `update-fix-runtime.json` [src-tauri/webview.x64.json:33-34]().

Sources:
- [src-tauri/tauri.windows.conf.json:12-15]()
- [src-tauri/webview.x64.json:12-15]()
- [src-tauri/webview.x64.json:33-34]()

## Security and Verification

All updates are verified using **Minisign**.
- **Public Key**: Hardcoded in the configuration files under `tauri.updater.pubkey` [src-tauri/webview.x64.json:36]().
- **Signing**: During the GitHub Actions build, the `TAURI_PRIVATE_KEY` and `TAURI_KEY_PASSWORD` secrets are used to sign the artifacts [.github/workflows/package.yml:120-121]().
- **Verification**: The Tauri core automatically verifies the downloaded artifact against the signature provided in the `update.json` manifest before execution.

Sources:
- [src-tauri/webview.x64.json:36]()
- [.github/workflows/package.yml:120-121]()
- [updater/updater.mjs:31]()

---

# Page: Build and Deployment

# Build and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [.github/ISSUE_TEMPLATE/bug.yml](.github/ISSUE_TEMPLATE/bug.yml)
- [.github/ISSUE_TEMPLATE/feature.yml](.github/ISSUE_TEMPLATE/feature.yml)
- [.github/actions/build-for-linux/action.yml](.github/actions/build-for-linux/action.yml)
- [.github/workflows/package.yml](.github/workflows/package.yml)
- [.prettierignore](.prettierignore)
- [.prettierrc.json](.prettierrc.json)
- [postcss.config.js](postcss.config.js)
- [updater/updater.mjs](updater/updater.mjs)
- [vite.config.js](vite.config.js)

</details>



This document describes the build system, CI/CD pipeline, artifact generation, and deployment process for Pot Desktop. It covers how source code is transformed into distributable installers for macOS, Windows, and Linux, as well as how updates are packaged and distributed to end users.

For information about the auto-update mechanism from the user perspective, see [Update System](#10). For cross-platform build configurations specific to Tauri, see [Tauri Configuration](#3.1).

## Overview

The build and deployment process is fully automated through GitHub Actions. A single git tag push triggers the entire workflow, which compiles native binaries for multiple architectures, generates platform-specific installers, signs update packages, publishes releases, and updates external package managers.

### Build Trigger Workflow

```mermaid
graph LR
    subgraph "Trigger"
        Tag["git tag push<br/>(non-'updater')"]
    end
    
    subgraph "Version Extraction"
        GitDescribe["git describe --tags"]
        SedFilter["sed 's/-[0-9]*-.*//g'"]
        VersionOutput["VERSION output variable"]
    end
    
    subgraph "File Updates"
        PackageJSON["package.json"]
        TauriConf["src-tauri/tauri.conf.json"]
        CargoToml["src-tauri/Cargo.toml"]
    end
    
    subgraph "Artifact Creation"
        SourceArtifact["'source' artifact<br/>all files including hidden"]
    end
    
    subgraph "Parallel Jobs"
        MacOS["build-for-macos<br/>2 architectures"]
        Windows["build-for-windows<br/>3 architectures"]
        WindowsFix["build-for-windows-fix-runtime<br/>3 architectures"]
        Linux["build-for-linux<br/>4 architectures"]
        Extension["build-extension<br/>PopClip + SnipDo"]
    end
    
    Tag --> GitDescribe
    GitDescribe --> SedFilter
    SedFilter --> VersionOutput
    VersionOutput --> PackageJSON
    VersionOutput --> TauriConf
    VersionOutput --> CargoToml
    PackageJSON --> SourceArtifact
    TauriConf --> SourceArtifact
    CargoToml --> SourceArtifact
    
    SourceArtifact --> MacOS
    SourceArtifact --> Windows
    SourceArtifact --> WindowsFix
    SourceArtifact --> Linux
    Tag --> Extension
```

**Sources:** [.github/workflows/package.yml:1-43]()

## Version Management

The `change-version` job is the first step in the build pipeline. It extracts the version number from git tags and updates all configuration files to ensure consistency across the build.

### Version Extraction Process

The version is extracted using the following command pattern:

```bash
git describe --tags | sed 's/-[0-9]*-.*//g'
```

This command retrieves the most recent tag and removes any commit-count suffixes, producing a clean semantic version string (e.g., `2.0.0`).

**Sources:** [.github/workflows/package.yml:24-25](), [.github/workflows/package.yml:406-408]()

### Configuration File Updates

The extracted version is written to three critical files:

| File | Update Pattern | Line Reference |
|------|---------------|----------------|
| `package.json` | `"version": "X.Y.Z",` | [.github/workflows/package.yml:28]() |
| `src-tauri/tauri.conf.json` | `"version": "X.Y.Z"` | [.github/workflows/package.yml:30]() |
| `src-tauri/Cargo.toml` | `version = "X.Y.Z"` | [.github/workflows/package.yml:32]() |

All updated files are uploaded as the `source` artifact, which subsequent build jobs download to ensure they compile with consistent version metadata.

**Sources:** [.github/workflows/package.yml:26-42]()

## Platform-Specific Build Jobs

For a deep dive into platform-specific configurations, Docker environments, and signing details, see [Cross-Platform Builds](#11.2).

### macOS Build Job

```mermaid
graph TB
    subgraph "Build Matrix"
        Matrix["platform: macos-latest<br/>targets:<br/>- aarch64-apple-darwin<br/>- x86_64-apple-darwin"]
    end
    
    subgraph "Environment Setup"
        DownloadSource["Download 'source' artifact"]
        Node21["Setup Node.js 21"]
        RustStable["Install Rust stable toolchain"]
        AddTarget["rustup target add"]
        PNPM9["Setup pnpm 9"]
        PNPMInstall["pnpm install"]
        Prettier["pnpm prettier --write ."]
    end
    
    subgraph "Build Secrets"
        TAURI_PRIVATE_KEY["TAURI_PRIVATE_KEY"]
        TAURI_KEY_PASSWORD["TAURI_KEY_PASSWORD"]
        AppleSecrets["APPLE_SIGNING_IDENTITY<br/>APPLE_CERTIFICATE<br/>APPLE_CERTIFICATE_PASSWORD<br/>APPLE_TEAM_ID<br/>APPLE_API_ISSUER<br/>APPLE_API_KEY<br/>APPLE_ID<br/>APPLE_PASSWORD"]
    end
    
    subgraph "Build Command"
        TauriBuild["pnpm tauri build<br/>--target TARGET"]
        ChmodResources["chmod +x src-tauri/resources/*"]
    end
    
    subgraph "Output Artifacts"
        DMG["*.dmg installer"]
        AppTarGz["pot_VERSION_ARCH.app.tar.gz"]
        Signature["pot_VERSION_ARCH.app.tar.gz.sig"]
    end
    
    Matrix --> DownloadSource
    DownloadSource --> Node21
    Node21 --> RustStable
    RustStable --> AddTarget
    AddTarget --> PNPM9
    PNPM9 --> PNPMInstall
    PNPMInstall --> Prettier
    Prettier --> TauriBuild
    
    TAURI_PRIVATE_KEY --> TauriBuild
    TAURI_KEY_PASSWORD --> TauriBuild
    AppleSecrets --> TauriBuild
    
    TauriBuild --> ChmodResources
    ChmodResources --> DMG
    ChmodResources --> AppTarGz
    ChmodResources --> Signature
```

The macOS build produces DMG installers and signed update bundles for both Intel and Apple Silicon architectures.

**Sources:** [.github/workflows/package.yml:88-168]()

### Windows Build Jobs

Windows builds are split into standard and fix-runtime variants. The "fix-runtime" version bundles the Microsoft WebView2 runtime directly into the installer.

**Sources:** [.github/workflows/package.yml:170-298]()

### Linux Build Job

Linux builds use a custom Docker-based build action to handle cross-compilation for `x86_64`, `i686`, `aarch64`, and `armv7`. It produces `.deb`, `.rpm`, and `.AppImage` packages.

**Sources:** [.github/workflows/package.yml:300-378](), [.github/actions/build-for-linux/action.yml:1-18]()

### Extension Build Job

Extensions for PopClip and SnipDo are built using dedicated scripts and uploaded as standalone release assets.

**Sources:** [.github/workflows/package.yml:44-86]()

## CI/CD Pipeline

The CI/CD pipeline manages the lifecycle from code push to artifact distribution. For a detailed breakdown of the workflow logic, parallelization, and release automation, see [CI/CD Pipeline](#11.1).

### Update Manifest Generation

The `updater/updater.mjs` script generates the `update.json` manifest used by the Tauri updater. It fetches the latest release data from GitHub and constructs a JSON object containing download URLs and signatures.

```mermaid
graph TD
    ResolveUpdater["updater.mjs: resolveUpdater()"]
    GetVer["getVersion()"]
    GetLog["getChangeLog()"]
    GetSig["getSignature()"]
    WriteJSON["fs.writeFile('./update.json')"]

    ResolveUpdater --> GetVer
    ResolveUpdater --> GetLog
    ResolveUpdater --> GetSig
    GetVer --> WriteJSON
    GetLog --> WriteJSON
    GetSig --> WriteJSON
```

**Sources:** [updater/updater.mjs:4-45]()

## Distribution Channel Integration

Pot Desktop is distributed through several channels, with automated updates for Homebrew and WinGet.

| Channel | Method | Reference |
|---------|--------|-----------|
| GitHub Releases | `softprops/action-gh-release` | [.github/workflows/package.yml:155-168]() |
| Homebrew Cask | `brew bump-cask-pr` | [.github/workflows/package.yml:431-458]() |
| WinGet | `winget-releaser` | [.github/workflows/package.yml:460-487]() |

## Build Configuration

The frontend build is managed by Vite, configured to support Tauri's requirements.

```javascript
// vite.config.js
export default defineConfig(async () => ({
    server: {
        port: 1420,
        strictPort: true,
    },
    build: {
        rollupOptions: {
            input: {
                index: resolve(__dirname, 'index.html'),
                daemon: resolve(__dirname, 'daemon.html'),
            },
        },
        target: process.env.TAURI_PLATFORM == 'windows' ? 'chrome105' : 'safari11',
    },
}));
```

**Sources:** [vite.config.js:1-34]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [.github/ISSUE_TEMPLATE/bug.yml](.github/ISSUE_TEMPLATE/bug.yml)
- [.github/ISSUE_TEMPLATE/feature.yml](.github/ISSUE_TEMPLATE/feature.yml)
- [.github/actions/build-for-linux/Dockerfile](.github/actions/build-for-linux/Dockerfile)
- [.github/actions/build-for-linux/action.yml](.github/actions/build-for-linux/action.yml)
- [.github/actions/build-for-linux/entrypoint.sh](.github/actions/build-for-linux/entrypoint.sh)
- [.github/actions/build.sh](.github/actions/build.sh)
- [.github/workflows/package.yml](.github/workflows/package.yml)
- [.prettierignore](.prettierignore)
- [.prettierrc.json](.prettierrc.json)
- [postcss.config.js](postcss.config.js)
- [updater/updater.mjs](updater/updater.mjs)
- [vite.config.js](vite.config.js)

</details>



## Purpose and Scope

This document details the automated CI/CD pipeline for Pot Desktop, implemented through GitHub Actions workflows. The pipeline handles version extraction, multi-platform compilation, artifact generation, release management, and distribution to external package managers. For information about the update mechanism that consumes these build artifacts, see [Update System](#10). For platform-specific build configurations and toolchain details, see [Cross-Platform Builds](#11.2).

**Sources:** [.github/workflows/package.yml:1-488]()

## Pipeline Architecture

The CI/CD pipeline is defined in a single GitHub Actions workflow file that orchestrates nine distinct jobs with dependency relationships. The workflow triggers on pushes to the `master` branch and on git tags (excluding the `updater` tag).

```mermaid
graph TB
    Trigger["Workflow Trigger<br/>Push to master or tags"]
    
    ChangeVersion["change-version<br/>Extract version & update files"]
    BuildExt["build-extension<br/>PopClip & SnipDo"]
    
    BuildMac["build-for-macos<br/>2 architectures"]
    BuildWin["build-for-windows<br/>3 architectures"]
    BuildWinFix["build-for-windows-fix-runtime<br/>3 architectures + WebView2"]
    BuildLinux["build-for-linux<br/>4 architectures"]
    
    TriggerDocs["trigger-docs-update<br/>Notify pot-docs"]
    ReleaseUpdate["release-update<br/>Generate update.json"]
    Homebrew["homebrew<br/>Update cask"]
    WinGet["winget<br/>Update package"]
    
    Trigger --> ChangeVersion
    Trigger --> BuildExt
    
    ChangeVersion --> BuildMac
    ChangeVersion --> BuildWin
    ChangeVersion --> BuildWinFix
    ChangeVersion --> BuildLinux
    
    BuildMac --> TriggerDocs
    BuildWin --> TriggerDocs
    BuildLinux --> TriggerDocs
    
    BuildMac --> ReleaseUpdate
    BuildWin --> ReleaseUpdate
    BuildWinFix --> ReleaseUpdate
    BuildLinux --> ReleaseUpdate
    
    BuildMac --> Homebrew
    BuildWin --> WinGet
```

**Job Execution Flow:**
- **change-version** runs first, extracting version information and updating configuration files.
- **build-extension** runs in parallel, independent of version changes.
- All platform build jobs depend on **change-version** completion.
- **trigger-docs-update** waits for all three main build jobs (macOS, Windows, Linux).
- **release-update** waits for all four build jobs including the fix-runtime variant.
- **homebrew** and **winget** jobs run after their respective platform builds.

**Sources:** [.github/workflows/package.yml:1-10](), [.github/workflows/package.yml:380-487]()

## Workflow Triggers and Conditions

The workflow uses conditional execution based on git references to control which jobs run during development versus release.

| Trigger Condition | Behavior | Line Reference |
|------------------|----------|----------------|
| `push: branches: [master]` | All build jobs execute, artifacts uploaded | [.github/workflows/package.yml:3-4]() |
| `push: tags-ignore: [updater]` | All jobs + release uploads | [.github/workflows/package.yml:5]() |
| Tag starts with `refs/tags` | Enable GitHub release creation | [.github/workflows/package.yml:74,156,222,293,359]() |
| Tag starts with `refs/tags` | Trigger downstream jobs | [.github/workflows/package.yml:383,395,435,464]() |

The `tags-ignore: [updater]` prevents the main workflow from triggering when the `updater` tag is updated (which only contains update manifests, not source code).

**Sources:** [.github/workflows/package.yml:2-6]()

## Version Management Job

The **change-version** job extracts version information from git tags and updates multiple configuration files across the codebase. This job runs on `ubuntu-latest` and produces a version output consumed by all build jobs.

```mermaid
graph LR
    GitTag["Git Tag<br/>e.g., 2.10.0"]
    
    ExtractCmd["git describe --tags<br/>sed 's/-[0-9]*-.*//g'"]
    
    UpdatePackage["Update package.json<br/>version field"]
    UpdateTauri["Update tauri.conf.json<br/>version field"]
    UpdateCargo["Update Cargo.toml<br/>version field"]
    
    UploadArtifact["Upload source artifact<br/>name: source"]
    
    OutputVersion["Job Output<br/>VERSION variable"]
    
    GitTag --> ExtractCmd
    ExtractCmd --> UpdatePackage
    ExtractCmd --> UpdateTauri
    ExtractCmd --> UpdateCargo
    ExtractCmd --> OutputVersion
    
    UpdatePackage --> UploadArtifact
    UpdateTauri --> UploadArtifact
    UpdateCargo --> UploadArtifact
```

**Version Extraction Process:**

The version is extracted using shell commands:
```bash
git describe --tags | sed 's/-[0-9]*-.*//g'
```
This strips commit count and hash suffixes from git-describe output, converting `2.10.0-5-g1a2b3c4` to `2.10.0` [[.github/workflows/package.yml:25]]().

**File Updates:**

Three configuration files are modified with the extracted version:

1. **package.json** - Updates the `version` field for npm/pnpm package management [[.github/workflows/package.yml:28]]().
2. **src-tauri/tauri.conf.json** - Updates the Tauri application version [[.github/workflows/package.yml:30]]().
3. **src-tauri/Cargo.toml** - Replaces the placeholder `version = "0.0.0"` with actual version [[.github/workflows/package.yml:32]]().

**Artifact Upload:**

The modified source tree is uploaded as an artifact named `source` using `actions/upload-artifact@v4` with `include-hidden-files: true` to preserve dotfiles [[.github/workflows/package.yml:36-42]](). This artifact is downloaded by all subsequent build jobs.

**Job Outputs:**

The version string is exposed as a job output via `$GITHUB_OUTPUT`:
```yaml
outputs:
    version: ${{ steps.outputstep.outputs.VERSION }}
```
Referenced by other jobs as `${{ needs.change-version.outputs.version }}`.

**Sources:** [.github/workflows/package.yml:9-42]()

## Extension Build Job

The **build-extension** job compiles external integration packages for PopClip (macOS) and SnipDo (Windows) that allow these applications to send text/images to Pot for translation/OCR.

**Build Process:**

1. **PopClip Extension** - Executes `.scripts/popclip/build.sh`, producing `Pot.popclipextz` [[.github/workflows/package.yml:51-55]]().
2. **SnipDo Extension** - Executes `.scripts/snipdo/build.sh`, producing `pot.pbar` [[.github/workflows/package.yml:56-60]]().

Both artifacts are uploaded separately and, on tag releases, uploaded to the GitHub release.

**Sources:** [.github/workflows/package.yml:44-86]()

## macOS Build Jobs

The **build-for-macos** job uses a matrix strategy to build for two architectures in parallel: `aarch64-apple-darwin` (Apple Silicon) and `x86_64-apple-darwin` (Intel).

### Build Configuration Matrix

| Parameter | Values |
|-----------|--------|
| `platform` | `macos-latest` |
| `target` | `aarch64-apple-darwin`, `x86_64-apple-darwin` |

### Build Steps

```mermaid
graph TD
    Download["Download source artifact<br/>actions/download-artifact@v4"]
    
    SetupNode["Setup Node.js 21<br/>actions/setup-node@v4"]
    SetupRust["Install Rust stable<br/>dtolnay/rust-toolchain"]
    AddTarget["rustup target add $target"]
    
    SetupPnpm["Setup pnpm 9<br/>pnpm/action-setup@v4"]
    PnpmInstall["pnpm install"]
    
    Format["pnpm prettier --write ."]
    
    Build["pnpm tauri build<br/>--target $target"]
    
    Rename["Rename .app.tar.gz<br/>Add version & arch suffix"]
    
    UploadDMG["Upload DMG artifact"]
    UploadUpdater["Upload .app.tar.gz + .sig"]
    
    ReleaseUpload["Upload to GitHub Release<br/>if: startsWith(github.ref, 'refs/tags')"]
    
    Download --> SetupNode
    Download --> SetupRust
    SetupRust --> AddTarget
    Download --> SetupPnpm
    
    SetupNode --> PnpmInstall
    SetupPnpm --> PnpmInstall
    AddTarget --> PnpmInstall
    
    PnpmInstall --> Format
    Format --> Build
    
    Build --> Rename
    Rename --> UploadDMG
    Rename --> UploadUpdater
    
    UploadDMG --> ReleaseUpload
    UploadUpdater --> ReleaseUpload
```

### Code Signing and Notarization

The build process uses environment variables for Apple code signing and notarization:
- `TAURI_PRIVATE_KEY` / `TAURI_KEY_PASSWORD` - Tauri update signature.
- `APPLE_SIGNING_IDENTITY` - Developer ID Application certificate.
- `APPLE_CERTIFICATE` / `APPLE_CERTIFICATE_PASSWORD` - P12 certificate.
- `APPLE_TEAM_ID` - Apple Developer team identifier.
- `APPLE_API_ISSUER` / `APPLE_API_KEY` - App Store Connect API.
- `APPLE_ID` / `APPLE_PASSWORD` - Apple ID for notarization.

All secrets are stored in GitHub repository secrets and injected at [[.github/workflows/package.yml:120-129]]().

### Artifact Naming

Files are renamed to include version and architecture:
- **aarch64**: `pot.app.tar.gz` → `pot_{VERSION}_aarch64.app.tar.gz` [[.github/workflows/package.yml:136-137]]().
- **x86_64**: `pot.app.tar.gz` → `pot_{VERSION}_x64.app.tar.gz` [[.github/workflows/package.yml:141-142]]().

### Artifact Types

| Artifact | Path Pattern | Purpose |
|----------|-------------|---------|
| DMG installer | `src-tauri/target/{target}/release/bundle/dmg/*.dmg` | User installation |
| App bundle | `src-tauri/target/{target}/release/bundle/macos/*.app*` | Auto-updater |
| Signature | `src-tauri/target/{target}/release/bundle/macos/*.app.tar.gz.sig` | Update verification |

**Sources:** [.github/workflows/package.yml:88-168]()

## Windows Build Jobs

Windows builds are split into two jobs: **build-for-windows** (standard) and **build-for-windows-fix-runtime** (bundled WebView2).

### Standard Windows Build

Matrix configuration supports three architectures:
- `x86_64-pc-windows-msvc`
- `i686-pc-windows-msvc`
- `aarch64-pc-windows-msvc`

**Build Command:**
```bash
pnpm tauri build -b nsis,updater --target ${{ matrix.target }}
```
The `-b nsis,updater` flag generates both NSIS installer executables and updater `.nsis.zip` packages [[.github/workflows/package.yml:214]]().

### Windows Fix Runtime Build

This variant bundles the Microsoft Edge WebView2 runtime for systems that cannot use the system-installed runtime.

**WebView2 Configuration:**
1. Downloads fixed version (109.0.1518.78) [[.github/workflows/package.yml:274]]().
2. Renames platform-specific JSON config (e.g., `webview.x64.json`) to `tauri.windows.conf.json` [[.github/workflows/package.yml:276-277]]().

**Artifact Renaming:**
Files are renamed to include `_fix_webview2_runtime` suffix to differentiate them from standard installers [[.github/workflows/package.yml:283-285]]().

**Sources:** [.github/workflows/package.yml:170-298]()

## Linux Build Jobs

The **build-for-linux** job builds for four architectures using a custom composite action that runs builds inside Docker containers.

### Architecture Matrix

| Target | Toolchain | Architecture |
|--------|-----------|--------------|
| `x86_64-unknown-linux-gnu` | `stable-x86_64-unknown-linux-gnu` | 64-bit Intel/AMD |
| `i686-unknown-linux-gnu` | `stable-i686-unknown-linux-gnu` | 32-bit Intel/AMD |
| `aarch64-unknown-linux-gnu` | `stable-aarch64-unknown-linux-gnu` | 64-bit ARM |
| `armv7-unknown-linux-gnueabihf` | `stable-armv7-unknown-linux-gnueabihf` | 32-bit ARM |

### Docker-Based Build Process

The build uses a composite action at `.github/actions/build-for-linux/action.yml` which uses a `Dockerfile` and `entrypoint.sh` [[.github/actions/build-for-linux/action.yml:13-14]]().

The `entrypoint.sh` script handles:
1. Installing Node.js and `pnpm` [[.github/actions/build-for-linux/entrypoint.sh:3-6]]().
2. Adding the Rust target and toolchain [[.github/actions/build-for-linux/entrypoint.sh:8-9]]().
3. Installing platform-specific dependencies (GTK, WebKit, etc.) via `apt-get` [[.github/actions/build-for-linux/entrypoint.sh:11-40]]().
4. Executing the final build script `.github/actions/build.sh` [[.github/actions/build-for-linux/entrypoint.sh:44]]().

The `build.sh` script runs `pnpm tauri build` with the specified target and bundles for `.deb` and `.rpm` [[.github/actions/build.sh:4-8]]().

**Sources:** [.github/actions/build-for-linux/action.yml:1-18](), [.github/actions/build-for-linux/entrypoint.sh:1-44](), [.github/actions/build.sh:1-9]()

## Release Update Job

The **release-update** job generates JSON manifests that drive the auto-update system. This job only executes on tag pushes.

### Update Manifest Generation

The `pnpm run updater` command executes `updater/updater.mjs`, which:

1. **Fetches Latest Release Data** - Queries GitHub API for release information [[updater/updater.mjs:48-60]]().
2. **Extracts Version and Changelog** - Pulls version tag and release body [[updater/updater.mjs:47-78]]().
3. **Constructs Download URLs** - Builds CDN-proxied URLs for each platform/architecture [[updater/updater.mjs:13-24]]().
4. **Fetches Signatures** - Downloads `.sig` files for cryptographic verification [[updater/updater.mjs:81-91]]().

### Update Manifest Structure

The generated `update.json` file contains a `platforms` object mapping platform identifiers to their respective signatures and download URLs [[updater/updater.mjs:26-41]]().

**Sources:** [.github/workflows/package.yml:392-429](), [updater/updater.mjs:1-93]()

## External Integrations

### Homebrew Integration
The **homebrew** job updates the Homebrew Cask formula in the `pot-app/homebrew-tap` repository after successful macOS builds using `brew bump-cask-pr` [[.github/workflows/package.yml:431-458]]().

### WinGet Integration
The **winget** job submits package updates to the Windows Package Manager community repository (`microsoft/winget-pkgs`) using the `vedantmgoyal2009/winget-releaser` action [[.github/workflows/package.yml:460-487]]().

## Pipeline Security and Secrets

The workflow requires multiple GitHub repository secrets for secure operations:

| Secret Name | Purpose | Used By |
|-------------|---------|---------|
| `TAURI_PRIVATE_KEY` | Signs update packages | All build jobs |
| `TAURI_KEY_PASSWORD` | Decrypts private key | All build jobs |
| `APPLE_SIGNING_IDENTITY` | macOS code signing identity | macOS builds |
| `APPLE_CERTIFICATE` | P12 certificate base64 | macOS builds |
| `APPLE_CERTIFICATE_PASSWORD` | Certificate password | macOS builds |
| `APPLE_TEAM_ID` | Developer team ID | macOS builds |
| `APPLE_API_ISSUER` | App Store Connect issuer | macOS builds |
| `APPLE_API_KEY` | App Store Connect key | macOS builds |
| `APPLE_ID` | Apple ID email | macOS notarization |
| `APPLE_PASSWORD` | App-specific password | macOS notarization |
| `GITHUB_TOKEN` | Automatic GitHub token | Release uploads, API calls |
| `TOKEN` | Personal access token | External repo updates |

**Sources:** [.github/workflows/package.yml:120-129](), [.github/workflows/package.yml:212-213](), [.github/workflows/package.yml:334-335](), [.github/workflows/package.yml:454]()

---

# Page: Cross-Platform Builds

# Cross-Platform Builds

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/build-for-linux/Dockerfile](.github/actions/build-for-linux/Dockerfile)
- [.github/actions/build-for-linux/entrypoint.sh](.github/actions/build-for-linux/entrypoint.sh)
- [.github/actions/build.sh](.github/actions/build.sh)
- [patches/hyprland.patch](patches/hyprland.patch)
- [src-tauri/icons/icon_mac.ico](src-tauri/icons/icon_mac.ico)
- [src-tauri/tauri.linux.conf.json](src-tauri/tauri.linux.conf.json)
- [src-tauri/tauri.windows.conf.json](src-tauri/tauri.windows.conf.json)
- [src-tauri/webview.arm64.json](src-tauri/webview.arm64.json)
- [src-tauri/webview.x64.json](src-tauri/webview.x64.json)
- [src-tauri/webview.x86.json](src-tauri/webview.x86.json)
- [updater/updater-for-fix-runtime.mjs](updater/updater-for-fix-runtime.mjs)

</details>



## Purpose and Scope

This document details the platform-specific build configurations for Pot Desktop across macOS, Windows, and Linux platforms. It covers architecture support, platform-specific dependencies, code signing, runtime bundling, and cross-compilation strategies. For information about the overall CI/CD pipeline and release automation, see [CI/CD Pipeline](#11.1). For update system configuration, see [Update System](#10).

---

## Supported Platforms and Architectures

Pot Desktop supports multiple operating systems and CPU architectures through parallel build jobs that execute on GitHub Actions runners.

### Platform and Architecture Matrix

| Platform | Architectures | Package Formats | Special Considerations |
|----------|---------------|-----------------|------------------------|
| **macOS** | x86_64 (Intel)<br/>aarch64 (Apple Silicon) | DMG<br/>app.tar.gz (updater) | Code signing required<br/>Notarization required |
| **Windows** | x86_64<br/>i686<br/>aarch64 | NSIS installer<br/>NSIS zip (updater) | WebView2 runtime variants<br/>Cross-compilation support |
| **Linux** | x86_64<br/>i686<br/>aarch64<br/>armv7 | DEB<br/>RPM<br/>AppImage (x86_64 only) | Docker-based cross-compilation<br/>Complex dependency chains |
| **Extensions** | N/A | PopClip (.popclipextz)<br/>SnipDo (.pbar) | macOS/SnipDo only |

**Sources:** [.github/workflows/package.yml:88-378]()

---

## macOS Build Configuration

### Architecture Support

The macOS build job uses a matrix strategy to build for both Intel and Apple Silicon architectures in parallel.

```mermaid
graph TB
    SourceArtifact["Source Artifact<br/>(from change-version job)"]
    
    subgraph BuildMatrix["Matrix: macos-latest runner"]
        x86Target["Target: x86_64-apple-darwin<br/>Toolchain: stable"]
        aarch64Target["Target: aarch64-apple-darwin<br/>Toolchain: stable"]
    end
    
    subgraph BuildProcess["Build Process"]
        SetupNode["Setup Node.js 21"]
        InstallRust["Install Rust Stable<br/>+ target architecture"]
        SetupPnpm["Setup pnpm 9"]
        InstallDeps["pnpm install"]
        CodeFormat["pnpm prettier --write"]
        TauriBuild["pnpm tauri build<br/>--target {architecture}"]
    end
    
    subgraph Secrets["Environment Variables"]
        TauriKey["TAURI_PRIVATE_KEY<br/>TAURI_KEY_PASSWORD"]
        AppleSigning["APPLE_SIGNING_IDENTITY<br/>APPLE_CERTIFICATE<br/>APPLE_CERTIFICATE_PASSWORD"]
        AppleNotarization["APPLE_TEAM_ID<br/>APPLE_API_ISSUER<br/>APPLE_API_KEY<br/>APPLE_ID<br/>APPLE_PASSWORD"]
    end
    
    subgraph Outputs["Build Outputs"]
        DMG["DMG Installer<br/>(distribution)"]
        AppTarGz["pot_{version}_{arch}.app.tar.gz<br/>(updater)"]
        Signature["pot_{version}_{arch}.app.tar.gz.sig<br/>(updater signature)"]
    end
    
    SourceArtifact --> x86Target
    SourceArtifact --> aarch64Target
    
    x86Target --> BuildProcess
    aarch64Target --> BuildProcess
    
    TauriKey --> TauriBuild
    AppleSigning --> TauriBuild
    AppleNotarization --> TauriBuild
    
    TauriBuild --> DMG
    TauriBuild --> AppTarGz
    TauriBuild --> Signature
```

**Sources:** [.github/workflows/package.yml:88-168]()

### Code Signing and Notarization

macOS builds require extensive code signing and notarization configuration to distribute outside the Mac App Store. The build process exports nine environment variables for Apple Developer credentials:

- **Code Signing:** `APPLE_SIGNING_IDENTITY`, `APPLE_CERTIFICATE`, `APPLE_CERTIFICATE_PASSWORD` - Used to sign the application bundle
- **Notarization:** `APPLE_TEAM_ID`, `APPLE_API_ISSUER`, `APPLE_API_KEY`, `APPLE_ID`, `APPLE_PASSWORD` - Used to submit the app to Apple's notarization service
- **Update Signing:** `TAURI_PRIVATE_KEY`, `TAURI_KEY_PASSWORD` - Used to sign update packages

All secrets are stored in GitHub repository secrets and injected during the build step at [.github/workflows/package.yml:120-130]().

### Build Output Renaming

After the Tauri build completes, artifacts are renamed to include version and architecture information:

- **aarch64 build:** `pot.app.tar.gz` → `pot_{version}_aarch64.app.tar.gz` at [.github/workflows/package.yml:134-137]()
- **x86_64 build:** `pot.app.tar.gz` → `pot_{version}_x64.app.tar.gz` at [.github/workflows/package.yml:138-142]()

This naming convention allows the updater system to distinguish between architecture-specific update packages.

**Sources:** [.github/workflows/package.yml:88-168]()

---

## Windows Build Configuration

Windows builds are more complex than other platforms, with two separate build configurations: standard builds and "fix-runtime" builds that bundle a specific WebView2 fixed version.

### Standard Windows Builds

The standard Windows build uses `src-tauri/tauri.windows.conf.json` which specifies `embedBootstrapper` for the `webviewInstallMode` [src-tauri/tauri.windows.conf.json:12-15]().

```mermaid
graph TB
    SourceArtifact["Source Artifact"]
    
    subgraph BuildMatrix["Matrix: windows-latest runner"]
        x64["Target: x86_64-pc-windows-msvc<br/>Toolchain: stable-x86_64"]
        x86["Target: i686-pc-windows-msvc<br/>Toolchain: stable-i686"]
        arm64["Target: aarch64-pc-windows-msvc<br/>Toolchain: stable-aarch64"]
    end
    
    subgraph BuildProcess["Standard Build Process"]
        SetupEnv["Setup Node.js 21<br/>Setup Rust + toolchains<br/>Setup pnpm 9"]
        InstallDeps["pnpm install"]
        Format["pnpm prettier --write"]
        Build["pnpm tauri build<br/>-b nsis,updater<br/>--target {target}"]
    end
    
    subgraph Outputs["Standard Build Outputs"]
        NSISSetup["pot_{version}_{arch}-setup.exe<br/>(installer)"]
        NSISZip["pot_{version}_{arch}-setup.nsis.zip<br/>(updater)"]
        NSISSig["pot_{version}_{arch}-setup.nsis.zip.sig<br/>(signature)"]
    end
    
    SourceArtifact --> x64
    SourceArtifact --> x86
    SourceArtifact --> arm64
    
    x64 --> BuildProcess
    x86 --> BuildProcess
    arm64 --> BuildProcess
    
    Build --> Outputs
```

**Sources:** [.github/workflows/package.yml:170-227](), [src-tauri/tauri.windows.conf.json:1-26]()

### WebView2 Fix-Runtime Builds

The "fix-runtime" variant addresses environments where the WebView2 runtime is not available (e.g., Windows 7 or restricted environments). This build bundles a fixed version of the WebView2 runtime (v109.0.1518.78).

#### Configuration Files
Specific JSON configuration files are used for each architecture to point to the local runtime path:
- **x64:** `src-tauri/webview.x64.json` points to `./Microsoft.WebView2.FixedVersionRuntime.109.0.1518.78.x64/` [src-tauri/webview.x64.json:12-15]()
- **x86:** `src-tauri/webview.x86.json` points to `./Microsoft.WebView2.FixedVersionRuntime.109.0.1518.78.x86/` [src-tauri/webview.x86.json:12-15]()
- **arm64:** `src-tauri/webview.arm64.json` points to `./Microsoft.WebView2.FixedVersionRuntime.109.0.1518.78.arm64/` [src-tauri/webview.arm64.json:12-15]()

#### Fix-Runtime Update Manifest
A dedicated updater script `updater/updater-for-fix-runtime.mjs` generates a separate `update-fix-runtime.json` manifest [updater/updater-for-fix-runtime.mjs:30-32](). This manifest specifically points to the `_fix_webview2_runtime` zip files [updater/updater-for-fix-runtime.mjs:13-18]().

```mermaid
graph TB
    subgraph RuntimePrep["Runtime Preparation"]
        DownloadCAB["Download WebView2 CAB<br/>v109.0.1518.78"]
        ExtractCAB["Expand CAB to src-tauri/"]
        SwapConfig["webview.{arch}.json -> tauri.windows.conf.json"]
    end
    
    subgraph FixBuild["Build Process"]
        TauriBuild["pnpm tauri build"]
        SignZip["Sign fix-runtime zip"]
    end
    
    subgraph ManifestGen["updater-for-fix-runtime.mjs"]
        GetLatest["getVersion()"]
        GetSigs["getSignature()"]
        WriteJson["fs.writeFile('./update-fix-runtime.json')"]
    end
    
    RuntimePrep --> FixBuild
    FixBuild --> ManifestGen
```

**Sources:** [src-tauri/webview.x64.json:1-39](), [src-tauri/webview.x86.json:1-39](), [src-tauri/webview.arm64.json:1-39](), [updater/updater-for-fix-runtime.mjs:1-81]()

---

## Linux Build Configuration

### Docker-Based Cross-Compilation

Linux builds use a custom Docker-based action to support cross-compilation for multiple architectures. This is necessary because GitHub Actions does not provide native ARM runners.

```mermaid
graph TB
    subgraph DockerImage["Docker Base Image"]
        RustBullseye["FROM rust:bullseye"]
        EntrypointScript["COPY entrypoint.sh<br/>ENTRYPOINT /entrypoint.sh"]
    end
    
    subgraph EntrypointSetup["entrypoint.sh Initialization"]
        DownloadNode["Download Node.js v19.8.1"]
        InstallPnpm["npm install pnpm -g"]
        AddRustTarget["rustup target add {target}<br/>rustup toolchain install {toolchain}"]
    end
    
    subgraph ArchitectureSpecific["Architecture-Specific Setup"]
        x86_64["x86_64: Install native libs<br/>libgtk-3-dev, libwebkit2gtk-4.0-dev,<br/>libayatana-appindicator3-dev, etc."]
        i686["i686: Add i386 architecture<br/>Install 32-bit libs<br/>Set PKG_CONFIG_PATH"]
        aarch64["aarch64: Add arm64 architecture<br/>Install cross-compilation toolchain<br/>Set CARGO_TARGET_* env vars"]
        armv7["armv7: Add armhf architecture<br/>Install ARM cross-compiler<br/>Set CC/CXX env vars"]
    end
    
    subgraph BuildExecution["Build Execution"]
        RunBuildScript["bash .github/actions/build.sh"]
    end
    
    DockerImage --> EntrypointSetup
    EntrypointSetup --> ArchitectureSpecific
    
    ArchitectureSpecific --> x86_64
    ArchitectureSpecific --> i686
    ArchitectureSpecific --> aarch64
    ArchitectureSpecific --> armv7
    
    x86_64 --> BuildExecution
    i686 --> BuildExecution
    aarch64 --> BuildExecution
    armv7 --> BuildExecution
```

**Sources:** [.github/actions/build-for-linux/Dockerfile:1-4](), [.github/actions/build-for-linux/entrypoint.sh:1-44]()

### Architecture-Specific Dependencies

The `entrypoint.sh` script manages the complex dependency chains required for Linux builds:

#### x86_64 (Native Build)
Standard native compilation requires GTK, WebKit, and system tray dependencies [ .github/actions/build-for-linux/entrypoint.sh:11-13]().

#### i686 (32-bit x86)
32-bit builds add the i386 architecture and install 32-bit versions of all dependencies, setting `PKG_CONFIG_PATH` to `/usr/lib/i386-linux-gnu/pkgconfig/` [.github/actions/build-for-linux/entrypoint.sh:14-19]().

#### aarch64 (ARM 64-bit)
Requires the `g++-aarch64-linux-gnu` cross-compiler and specific linker environment variables:
- `CARGO_TARGET_AARCH64_UNKNOWN_LINUX_GNU_LINKER=aarch64-linux-gnu-gcc` [.github/actions/build-for-linux/entrypoint.sh:20-29]()

#### armv7 (ARM 32-bit)
Uses `g++-arm-linux-gnueabihf` and sets `PKG_CONFIG_PATH` to `/usr/lib/arm-linux-gnueabihf/pkgconfig` [.github/actions/build-for-linux/entrypoint.sh:30-39]().

### Build Execution
The `.github/actions/build.sh` script performs the final build steps. It uses `sed` to patch `src-tauri/Cargo.toml` to use a vendored version of OpenSSL [ .github/actions/build.sh:3](). It then executes `pnpm tauri build` targeting specific formats (deb, rpm) for cross-compiled targets [.github/actions/build.sh:4-8]().

**Sources:** [.github/actions/build-for-linux/entrypoint.sh:1-44](), [.github/actions/build.sh:1-9]()

---

## Extension Builds

### PopClip and SnipDo Extensions

Pot Desktop provides extensions for PopClip and SnipDo on macOS. These are built by executing scripts in `.scripts/popclip` and `.scripts/snipdo`.

**Sources:** [.github/workflows/package.yml:51-86]()

---

## Platform-Specific Patches

### Hyprland Window Manager Compatibility

A specific patch `patches/hyprland.patch` exists to address window management issues on the Hyprland compositor. It modifies `src/window/Translate/index.jsx` to disable the `tauri://move` event listener, which previously interfered with the blur-to-close timeout [patches/hyprland.patch:1-38]().

---

## Build Output Summary

### Output File Naming Convention

All build artifacts follow a consistent naming pattern. For fix-runtime builds, the name includes `_fix_webview2_runtime` [updater/updater-for-fix-runtime.mjs:13-18]().

### Updater Package References

The standard updater manifest generation script (`updater/updater.mjs`) and the fix-runtime version (`updater/updater-for-fix-runtime.mjs`) reference build outputs using CDN-proxied URLs [updater/updater-for-fix-runtime.mjs:13-18]().

**Sources:** [updater/updater.mjs:13-24](), [updater/updater-for-fix-runtime.mjs:1-81]()

---

# Page: External API Interface

# External API Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.scripts/popclip/Config.plist](.scripts/popclip/Config.plist)
- [.scripts/popclip/Pot.png](.scripts/popclip/Pot.png)
- [.scripts/popclip/Pot.sh](.scripts/popclip/Pot.sh)
- [.scripts/popclip/build.sh](.scripts/popclip/build.sh)
- [.scripts/snipdo/build.sh](.scripts/snipdo/build.sh)
- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [README_KR.md](README_KR.md)
- [src-tauri/src/server.rs](src-tauri/src/server.rs)
- [src/hooks/index.jsx](src/hooks/index.jsx)
- [src/hooks/useVoice.jsx](src/hooks/useVoice.jsx)
- [src/services/recognize/baidu/index.jsx](src/services/recognize/baidu/index.jsx)
- [src/services/translate/cambridge_dict/Config.jsx](src/services/translate/cambridge_dict/Config.jsx)
- [src/services/translate/cambridge_dict/index.jsx](src/services/translate/cambridge_dict/index.jsx)
- [src/services/translate/cambridge_dict/info.ts](src/services/translate/cambridge_dict/info.ts)
- [src/services/tts/lingva/Config.jsx](src/services/tts/lingva/Config.jsx)
- [src/services/tts/lingva/index.jsx](src/services/tts/lingva/index.jsx)

</details>



The External API Interface provides a comprehensive HTTP API that allows external applications to interact with Pot Desktop's translation, OCR, and configuration features. This enables seamless integration with third-party software (like SnipDo or PopClip), automated workflows, and custom shell scripts.

## Overview and Architecture

Pot Desktop includes an HTTP server implemented using the `tiny_http` crate. It listens on `127.0.0.1:port`, where the default port is `60828` [src-tauri/src/server.rs:9-15](). The server is initialized via `start_server()` which spawns a dedicated background thread [src-tauri/src/server.rs:16-31]().

### Architecture Flow: Code Entity Mapping

The following diagram maps the HTTP request lifecycle from external trigger to internal Rust backend functions.

```mermaid
graph TD
    subgraph "External Space"
        ExternalApp["External Tool<br/>(curl/SnipDo/PopClip)"]
    end

    subgraph "Rust Backend (src-tauri/src/server.rs)"
        Server["tiny_http::Server"]
        Handler["http_handle(request: Request)"]
        Router{URL Matcher}
    end

    subgraph "Window Actions (src-tauri/src/window.rs)"
        ST["selection_translate()"]
        IT["input_translate()"]
        OR["ocr_recognize()"]
        OT["ocr_translate()"]
        CW["config_window()"]
        TT["text_translate(content)"]
    end

    ExternalApp -->|"HTTP Request"| Server
    Server --> Handler
    Handler --> Router
    
    Router -->|"/selection_translate"| ST
    Router -->|"/input_translate"| IT
    Router -->|"/ocr_recognize"| OR
    Router -->|"/ocr_translate"| OT
    Router -->|"/config"| CW
    Router -->|"/translate"| TT
```
Sources: [src-tauri/src/server.rs:8-50](), [src-tauri/src/server.rs:52-90]()

## API Endpoints

The Pot Desktop API supports the following endpoints as defined in the `http_handle` function [src-tauri/src/server.rs:34-50]():

| Endpoint | Method | Internal Function | Description |
|----------|--------|-------------------|-------------|
| `/` | POST | `text_translate()` | Translates text provided in the request body [src-tauri/src/server.rs:57-62]() |
| `/translate` | POST | `text_translate()` | Alias for `/` [src-tauri/src/server.rs:39]() |
| `/config` | GET | `config_window()` | Opens the application settings window [src-tauri/src/server.rs:52-55]() |
| `/selection_translate` | GET | `selection_translate()` | Triggers translation of currently selected system text [src-tauri/src/server.rs:64-67]() |
| `/input_translate` | GET | `input_translate()` | Opens the manual input translation window [src-tauri/src/server.rs:69-72]() |
| `/ocr_recognize` | GET | `ocr_recognize()` | Triggers OCR recognition on a new screenshot [src-tauri/src/server.rs:74-81]() |
| `/ocr_translate` | GET | `ocr_translate()` | Triggers OCR followed by translation [src-tauri/src/server.rs:83-90]() |

### Screenshot Parameter Handling
Endpoints for OCR support a `screenshot` query parameter to toggle between built-in capture and external file usage:
*   `?screenshot=false`: Calls `recognize_window()` or `image_translate()`, which typically looks for an existing file in the cache [src-tauri/src/server.rs:75-76](), [src-tauri/src/server.rs:84-85]().
*   `?screenshot=true` (or default): Calls `ocr_recognize()` or `ocr_translate()`, triggering the built-in screenshot utility [src-tauri/src/server.rs:78](), [src-tauri/src/server.rs:87]().

Sources: [src-tauri/src/server.rs:34-50](), [src-tauri/src/server.rs:74-90]()

## Usage Examples

### Shell Integration (curl)
To translate specific text via the command line:
```bash
curl -X POST -d "Hello world" "127.0.0.1:60828/translate"
```
To trigger a selection translation (simulating a hotkey):
```bash
curl "127.0.0.1:60828/selection_translate"
```

### External Screenshot Tools (Linux/Wayland)
On Wayland environments where built-in screenshots may fail, external tools can save to the Pot cache path and then notify the API:

```mermaid
sequenceDiagram
    participant User
    participant Tool as "External Tool (grim/slurp)"
    participant Cache as "pot_screenshot_cut.png"
    participant API as "Pot HTTP Server"
    
    User->>Tool: Execute Capture
    Tool->>Cache: Save to ~/.cache/com.pot-app.desktop/
    User->>API: GET /ocr_recognize?screenshot=false
    API->>Cache: Read Image Data
    API-->>User: Show Recognize Window
```
Sources: [README.md:324-342](), [README_EN.md:332-338]()

## Integration with External Tools

### PopClip (macOS)
The codebase includes scripts for PopClip integration. The `Pot.sh` script executes a curl command to the local API [ .scripts/popclip/Pot.sh](). The configuration defines the extension metadata and action [ .scripts/popclip/Config.plist:1-36]().

### SnipDo (Windows)
The `pot.pbar` extension is built using a PowerShell script (`pot.ps1`) that targets the local HTTP interface [ .scripts/snipdo/build.sh:1]().

## Implementation Details

### Server Lifecycle
The server port is retrieved from the internal configuration store using the key `server_port`. If not found, it defaults to `60828` [src-tauri/src/server.rs:9-14](). If the server fails to bind (e.g., port already in use), a system notification is shown to the user [src-tauri/src/server.rs:19-26]().

### Request Handling
All successful requests return a simple "ok" string with an HTTP 200 status via the `response_ok` helper [src-tauri/src/server.rs:92-95]().

```mermaid
graph LR
    subgraph "server.rs"
        start_server["start_server()"] --> thread["thread::spawn"]
        thread --> loop["incoming_requests() loop"]
        loop --> handle["http_handle()"]
        handle --> resp["response_ok()"]
    end
    
    subgraph "config.rs"
        get_port["get('server_port')"]
    end
    
    start_server -.-> get_port
```
Sources: [src-tauri/src/server.rs:8-32](), [src-tauri/src/server.rs:92-95]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [.github/ISSUE_TEMPLATE/bug.yml](.github/ISSUE_TEMPLATE/bug.yml)
- [.github/ISSUE_TEMPLATE/feature.yml](.github/ISSUE_TEMPLATE/feature.yml)
- [.github/actions/build-for-linux/action.yml](.github/actions/build-for-linux/action.yml)
- [.gitignore](.gitignore)
- [.prettierignore](.prettierignore)
- [.prettierrc.json](.prettierrc.json)
- [.vscode/extensions.json](.vscode/extensions.json)
- [.vscode/launch.json](.vscode/launch.json)
- [.vscode/tasks.json](.vscode/tasks.json)
- [postcss.config.js](postcss.config.js)
- [src-tauri/.gitignore](src-tauri/.gitignore)
- [src/main.jsx](src/main.jsx)
- [src/services/translate/deepl/Config.jsx](src/services/translate/deepl/Config.jsx)
- [src/services/translate/deepl/index.jsx](src/services/translate/deepl/index.jsx)
- [src/utils/env.js](src/utils/env.js)
- [src/window/Config/components/SideBar/index.jsx](src/window/Config/components/SideBar/index.jsx)
- [src/window/Config/pages/Hotkey/index.jsx](src/window/Config/pages/Hotkey/index.jsx)
- [src/window/Config/routes/index.jsx](src/window/Config/routes/index.jsx)
- [vite.config.js](vite.config.js)

</details>



This guide provides essential information for developers contributing to Pot Desktop. It covers the development environment setup, project structure, coding standards, development workflow, and contribution guidelines. For information about the overall architecture, see [Architecture](). For details on the build and CI/CD pipeline, see [Build and Deployment]().

---

## Development Environment Setup

### System Requirements

The following software versions are required to develop Pot Desktop:

| Tool    | Minimum Version | Purpose                           |
|---------|----------------|-----------------------------------|
| Node.js | 18.0.0         | Frontend development and tooling  |
| pnpm    | 8.5.0          | Package management                |
| Rust    | 1.80.0         | Backend compilation               |

**Sources:** [README.md:418-426](), [README_EN.md:418-426]()

### Platform-Specific Dependencies

#### Linux Development Dependencies

On Linux systems, install the following system libraries before development:

```bash
sudo apt-get install -y libgtk-3-dev libwebkit2gtk-4.0-dev \
    libayatana-appindicator3-dev librsvg2-dev patchelf \
    libxdo-dev libxcb1 libxrandr2 libdbus-1-3
```

These libraries provide GTK support, WebView rendering, system tray functionality, and input simulation capabilities required by Tauri.

**Sources:** [README.md:443-446](), [README_EN.md:442-445]()

### Initial Setup Workflow

```mermaid
graph TB
    Clone["Clone Repository<br/>git clone"]
    Install["Install Dependencies<br/>pnpm install"]
    LinuxDeps["Install Linux Deps<br/>apt-get install"]
    Ready["Development Ready"]
    
    Clone --> Install
    Install --> LinuxDeps
    LinuxDeps --> Ready
    Install --> Ready
    
    LinuxDeps -.->|"Linux Only"| Ready
```

**Setup Commands:**

1. Clone the repository:
   ```bash
   git clone https://github.com/pot-app/pot-desktop.git
   cd pot-desktop
   ```

2. Install JavaScript dependencies:
   ```bash
   pnpm install
   ```

3. (Linux only) Install system dependencies as shown above

**Sources:** [README.md:428-446](), [package.json:1-59]()

---

## Project Structure

### Directory Layout

```mermaid
graph TB
    Root["pot-desktop/"]
    
    SrcTauri["src-tauri/<br/>Rust backend"]
    Src["src/<br/>React frontend"]
    Public["public/<br/>Static assets"]
    Github[".github/<br/>CI/CD workflows"]
    
    TauriSrc["src-tauri/src/<br/>Rust source code"]
    TauriConf["src-tauri/tauri.conf.json<br/>Tauri configuration"]
    TauriCargo["src-tauri/Cargo.toml<br/>Rust dependencies"]
    
    SrcWindow["src/window/<br/>Window components"]
    SrcI18n["src/i18n/<br/>Localization"]
    SrcUtils["src/utils/<br/>Utilities"]
    
    Root --> SrcTauri
    Root --> Src
    Root --> Public
    Root --> Github
    
    SrcTauri --> TauriSrc
    SrcTauri --> TauriConf
    SrcTauri --> TauriCargo
    
    Src --> SrcWindow
    Src --> SrcI18n
    Src --> SrcUtils
```

### Key Configuration Files

| File Path | Purpose | Key Contents |
|-----------|---------|--------------|
| `package.json` | JavaScript project manifest | Dependencies, scripts (`dev`, `build`, `tauri`) |
| `pnpm-lock.yaml` | Locked dependency versions | Reproducible builds |
| `vite.config.js` | Frontend build configuration | Multi-page setup, Tauri integration |
| `src-tauri/tauri.conf.json` | Tauri framework configuration | Windows, security, updater settings |
| `src-tauri/Cargo.toml` | Rust project manifest | Backend dependencies |
| `.prettierrc.json` | Code formatting rules | Enforced formatting standards |
| `.prettierignore` | Formatting exclusions | Ignored directories |

**Sources:** [package.json:1-59](), [vite.config.js:1-35](), [src-tauri/tauri.conf.json:1-133](), [.prettierrc.json:1-22]()

---

## Development Workflow

### Development Mode

The development workflow uses hot-reloading for rapid iteration:

```mermaid
graph LR
    Start["pnpm tauri dev"]
    ViteServer["Vite Dev Server<br/>Port 1420"]
    TauriProcess["Tauri Process<br/>Rust backend"]
    HotReload["Hot Reload<br/>on file changes"]
    
    Start --> ViteServer
    Start --> TauriProcess
    ViteServer --> HotReload
    TauriProcess --> HotReload
```

**Command:**
```bash
pnpm tauri dev
```

This command:
- Executes `beforeDevCommand` from `tauri.conf.json` which runs `pnpm dev` [src-tauri/tauri.conf.json:2-7]()
- Starts Vite development server on port 1420 [vite.config.js:13-16]()
- Launches the Tauri application pointing to `http://localhost:1420`
- Enables hot module replacement for frontend changes
- Automatically recompiles Rust code on backend changes

**Sources:** [src-tauri/tauri.conf.json:2-7](), [package.json:6-7](), [vite.config.js:13-16]()

### Build for Production

Production builds create optimized, platform-specific installers:

```bash
pnpm tauri build
```

This command:
- Executes `beforeBuildCommand` which runs `pnpm build` [src-tauri/tauri.conf.json:2-7]()
- Compiles Vite frontend to `dist/` directory with production optimizations
- Compiles Rust backend with release optimizations
- Bundles into platform-specific packages (`.exe`, `.dmg`, `.deb`, `.rpm`, `.AppImage`)

**Build Configuration:**

The Vite build is configured for multi-page support with two entry points:

```javascript
// vite.config.js rollupOptions.input
{
    index: resolve(__dirname, 'index.html'),
    daemon: resolve(__dirname, 'daemon.html')
}
```
[vite.config.js:21-26]()

Target specifications ensure compatibility:
- Windows: `chrome105` (specified in `vite.config.js:28`)
- macOS/Linux: `safari11` (specified in `vite.config.js:28`)

**Sources:** [package.json:8](), [vite.config.js:20-34](), [src-tauri/tauri.conf.json:2-7]()

### Available npm Scripts

| Script | Command | Purpose |
|--------|---------|---------|
| `dev` | `vite` | Start Vite development server |
| `build` | `vite build` | Build production frontend |
| `preview` | `vite preview` | Preview production build |
| `tauri` | `tauri` | Tauri CLI passthrough |
| `updater` | `node updater/updater.mjs` | Generate update manifest |
| `updater:fixRuntime` | `node updater/updater-for-fix-runtime.mjs` | Generate fix-runtime update manifest |

**Sources:** [package.json:6-13]()

---

## Code Formatting Standards

### Prettier Configuration

All code must conform to the Prettier configuration defined in `.prettierrc.json`. The project uses **Prettier 3.3.2** for consistent code formatting across all JavaScript/TypeScript files.

**Formatting Rules:**

| Rule | Value | Description |
|------|-------|-------------|
| `printWidth` | 120 | Maximum line length |
| `tabWidth` | 4 | Indentation size |
| `useTabs` | false | Use spaces, not tabs |
| `semi` | true | Require semicolons |
| `singleQuote` | true | Use single quotes for strings |
| `jsxSingleQuote` | true | Use single quotes in JSX |
| `trailingComma` | "es5" | Trailing commas where valid in ES5 |
| `bracketSpacing` | true | Spaces inside object literals |
| `arrowParens` | "always" | Always include parens around arrow function parameters |
| `endOfLine` | "lf" | Unix-style line endings |
| `singleAttributePerLine` | true | Each JSX attribute on separate line |

**Excluded Paths:**

The following directories are excluded from formatting (`.prettierignore`):
- `asset/`
- `dist/`
- `node_modules/`
- `public/`
- `target/`
- `*-lock*` (lock files)

**Enforcement:**

To format code before committing:
```bash
pnpm prettier --write .
```

**Sources:** [.prettierrc.json:1-22](), [.prettierignore:1-7](), [package.json:54]()

---

## Contributing Guidelines

### Issue Reporting

Pot Desktop uses structured issue templates to ensure consistent and actionable bug reports and feature requests.

#### Bug Report Template

When filing a bug report (`.github/ISSUE_TEMPLATE/bug.yml`), provide:

```mermaid
graph TB
    Title["Concise Title"]
    Desc["Description<br/>Simple problem description"]
    Repro["Reproduction Steps<br/>Step-by-step instructions"]
    Platform["Platform Info<br/>Windows/Linux/MacOS"]
    SysVer["System Version<br/>e.g., Windows 11 22621.1702"]
    WinSys["Window System<br/>(Linux: X11/Wayland)"]
    SoftVer["Software Version<br/>e.g., 3.0.7"]
    Log["Log File<br/>pot.log contents"]
    Additional["Additional Information"]
    
    Title --> Desc
    Desc --> Repro
    Repro --> Platform
    Platform --> SysVer
    SysVer --> WinSys
    WinSys --> SoftVer
    SoftVer --> Log
    Log --> Additional
```

**Required Fields:**
- **Description:** Clear explanation of the issue [ .github/ISSUE_TEMPLATE/bug.yml:16-19]()
- **Reproduction:** Step-by-step instructions to reproduce the behavior [ .github/ISSUE_TEMPLATE/bug.yml:22-25]()
- **Platform:** Windows, Linux, or macOS [ .github/ISSUE_TEMPLATE/bug.yml:28-34]()
- **System Version:** Specific OS version [ .github/ISSUE_TEMPLATE/bug.yml:37-40]()
- **Software Version:** Pot version number [ .github/ISSUE_TEMPLATE/bug.yml:49-52]()

**Sources:** [.github/ISSUE_TEMPLATE/bug.yml:1-60]()

#### Feature Request Template

When suggesting a feature (`.github/ISSUE_TEMPLATE/feature.yml`), provide:

**Required Fields:**
- **Description:** Clear explanation of the proposed feature [ .github/ISSUE_TEMPLATE/feature.yml:16-19]()
- **Application Scenario:** Why this feature is needed [ .github/ISSUE_TEMPLATE/feature.yml:22-25]()

**Sources:** [.github/ISSUE_TEMPLATE/feature.yml:1-30]()

### Code Contribution Workflow

```mermaid
graph TB
    Fork["Fork Repository"]
    Clone["Clone Fork"]
    Branch["Create Feature Branch"]
    Develop["Implement Changes"]
    Format["Format Code<br/>pnpm prettier"]
    Test["Test Locally<br/>pnpm tauri dev"]
    Commit["Commit Changes"]
    Push["Push to Fork"]
    PR["Create Pull Request"]
    
    Fork --> Clone
    Clone --> Branch
    Branch --> Develop
    Develop --> Format
    Format --> Test
    Test --> Commit
    Commit --> Push
    Push --> PR
```

**Sources:** [README.md:418-459](), [README_EN.md:416-457]()

---

## Configuration & UI Implementation Example

When implementing new features (e.g., a translation service or a config page), contributors should follow the existing React component patterns.

### Translation Service Implementation
New services are typically implemented as a directory in `src/services/` containing:
- `index.jsx`: The core translation logic [src/services/translate/deepl/index.jsx:3-16]()
- `Config.jsx`: The configuration UI [src/services/translate/deepl/Config.jsx:17-160]()
- `info.js`: Service metadata

### Config Routing
The settings window uses `react-router-dom` for navigation. New pages should be registered in the route configuration.

```mermaid
graph TD
    subgraph "Navigation Flow"
        SB["SideBar.jsx"] -->|"navigate()"| R["routes/index.jsx"]
        R -->|"renders"| P["Page Component"]
    end

    subgraph "Code Entities"
        SB_C["src/window/Config/components/SideBar/index.jsx"]
        R_C["src/window/Config/routes/index.jsx"]
        H_C["src/window/Config/pages/Hotkey/index.jsx"]
    end

    SB --- SB_C
    R --- R_C
    P --- H_C
```

**Sources:** [src/window/Config/routes/index.jsx:12-49](), [src/window/Config/components/SideBar/index.jsx:24-121](), [src/window/Config/pages/Hotkey/index.jsx:48-185]()

---

## Debugging and Development Tools

### Browser DevTools

To enable browser developer tools in the Tauri application:
1. Run in development mode: `pnpm tauri dev`
2. The DevTools are automatically available in development builds.
3. Production builds disable context menus by default to prevent unwanted DevTools access [src/main.jsx:11-15]().

### Log Files

Application logs are stored in platform-specific locations. When reporting bugs, include relevant log file excerpts [ .github/ISSUE_TEMPLATE/bug.yml:54-57]().

**Sources:** [src/main.jsx:11-15](), [.github/ISSUE_TEMPLATE/bug.yml:54-57]()

---

## Platform-Specific Considerations

### Linux: Wayland vs X11
Linux development and testing should account for both display servers. The bug report template explicitly asks for this information [ .github/ISSUE_TEMPLATE/bug.yml:43-46]().

### macOS & Windows
- **macOS:** OS type is identified as `Darwin` in the codebase for hotkey handling [src/window/Config/pages/Hotkey/index.jsx:70]().
- **Windows:** Specific browser target `chrome105` is used for builds [vite.config.js:28]().

**Sources:** [src/window/Config/pages/Hotkey/index.jsx:70](), [vite.config.js:28](), [.github/ISSUE_TEMPLATE/bug.yml:43-46]()

---

# Page: Glossary

# Glossary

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
- [src-tauri/Cargo.lock](src-tauri/Cargo.lock)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)
- [src-tauri/src/cmd.rs](src-tauri/src/cmd.rs)
- [src-tauri/src/config.rs](src-tauri/src/config.rs)
- [src-tauri/src/main.rs](src-tauri/src/main.rs)
- [src-tauri/src/window.rs](src-tauri/src/window.rs)
- [src-tauri/tauri.conf.json](src-tauri/tauri.conf.json)
- [src/App.jsx](src/App.jsx)
- [src/i18n/locales/en_US.json](src/i18n/locales/en_US.json)
- [src/i18n/locales/zh_CN.json](src/i18n/locales/zh_CN.json)
- [src/services/translate/index.jsx](src/services/translate/index.jsx)
- [src/window/Config/pages/General/index.jsx](src/window/Config/pages/General/index.jsx)
- [src/window/Recognize/ImageArea/index.jsx](src/window/Recognize/ImageArea/index.jsx)
- [src/window/Translate/components/LanguageArea/index.jsx](src/window/Translate/components/LanguageArea/index.jsx)
- [src/window/Translate/components/SourceArea/index.jsx](src/window/Translate/components/SourceArea/index.jsx)
- [src/window/Translate/components/TargetArea/index.jsx](src/window/Translate/components/TargetArea/index.jsx)
- [src/window/Translate/index.jsx](src/window/Translate/index.jsx)

</details>



This glossary defines codebase-specific terms, abbreviations, and domain concepts used within the Pot Desktop project. It serves as a technical reference for onboarding engineers to understand the interaction between the Tauri Rust backend and the React frontend.

## System Architecture Concepts

### Multi-Window Management
Pot Desktop utilizes a multi-window architecture where each functional area (Translation, Recognition, Configuration) is a separate Tauri window instance.

*   **Daemon Window**: A hidden window (`daemon`) used as a background controller. It is responsible for global tasks and coordinate calculations [src-tauri/src/window.rs:17-35]().
*   **Window Labels**: Unique identifiers used by the `AppHandle` to manage window instances. Common labels include `daemon`, `translate`, `config`, `recognize`, and `screenshot` [src-tauri/src/window.rs:61-114]().
*   **Follow Mouse Pattern**: A specific window positioning logic that calculates the current monitor based on physical mouse coordinates to spawn windows (like the translation popup) near the user's cursor [src-tauri/src/window.rs:38-58]().

### State & Communication
*   **AppHandle (Global)**: Stored in a `OnceCell`, this allows any part of the Rust backend to access the Tauri application instance for window management or event emitting [src-tauri/src/main.rs:39-40]().
*   **StringWrapper**: A thread-safe `Mutex<String>` used to share the current text-to-be-translated across different backend modules [src-tauri/src/main.rs:42-42]().
*   **Jotai Atoms**: Frontend state units used for cross-component synchronization (e.g., `sourceTextAtom`, `targetLanguageAtom`) [src/window/Translate/components/TargetArea/index.jsx:74-76]().

**Data Flow: Translation Trigger**
The following diagram illustrates how a translation request moves from a system event to the UI.

Title: Translation Request Data Flow
```mermaid
graph TD
    subgraph "System Space"
        HK["Global Hotkey"] -- "hotkey.rs" --> RSH["register_shortcut"]
        CB["Clipboard Monitor"] -- "clipboard.rs" --> CBM["start_clipboard_monitor"]
    end

    subgraph "Rust Backend (Code Entity Space)"
        RSH --> APP_H["APP: AppHandle"]
        CBM --> APP_H
        APP_H -- "emit('root_translate')" --> EV["Tauri Event System"]
    end

    subgraph "Frontend Space (React/Jotai)"
        EV -- "listen()" --> TR_WIN["Translate Window"]
        TR_WIN --> STA["sourceTextAtom"]
        STA --> TA_COMP["TargetArea Component"]
        TA_COMP -- "invoke_plugin()" --> PL["Plugin System"]
    end
```
Sources: `[src-tauri/src/main.rs:39-128]()`, `[src-tauri/src/window.rs:125-204]()`, `[src/window/Translate/components/TargetArea/index.jsx:96-124]()`

---

## Service & Plugin Terminology

### Service Types
The application categorizes integrations into four primary service types [src/window/Translate/components/TargetArea/index.jsx:45-50]():
1.  **Translate**: Text-to-text translation providers (e.g., OpenAI, DeepL).
2.  **Recognize (OCR)**: Image-to-text recognition (e.g., Tesseract, System OCR).
3.  **TTS**: Text-to-speech synthesis (e.g., Lingva TTS).
4.  **Collection**: External vocabulary/notebanking apps (e.g., Anki, Eudic).

### Plugin System
*   **.potext**: The custom file extension for external plugins [README.md:154-154]().
*   **invoke_plugin**: A frontend utility function that dynamically executes plugin logic, abstracting the difference between built-in and external services [src/window/Translate/components/TargetArea/index.jsx:38-38]().
*   **Service Instance**: A specific configuration of a service. Users can create multiple instances of the same service (e.g., two different OpenAI instances with different API keys) [src/window/Translate/components/TargetArea/index.jsx:55-61]().

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **OCR** | Optical Character Recognition. Converting images to text. | `[src-tauri/src/system_ocr.rs]()` |
| **Tray Event** | Interaction with the system tray icon (left/right click). | `[src-tauri/src/main.rs:152-152]()` |
| **Selection Translate** | The process of getting selected text from other apps via system APIs. | `[src-tauri/Cargo.toml:25-25]()` |
| **WebDAV** | Protocol used for syncing user configuration and history to private clouds. | `[src-tauri/src/main.rs:146-146]()` |
| **WebView2** | The Windows web engine required for the Tauri frontend to render. | `[README.md:198-198]()` |
| **Allowlist** | Security configuration in `tauri.conf.json` defining permitted APIs. | `[src-tauri/tauri.conf.json:14-64]()` |

---

## Configuration & Storage

### Store Keys
The application uses `tauri-plugin-store` for persistence. Key settings include:
*   `translate_auto_copy`: Determines if results are automatically sent to the clipboard [src/window/Translate/components/TargetArea/index.jsx:77-77]().
*   `clipboard_monitor`: Boolean flag for the auto-translate-on-copy feature [src-tauri/src/main.rs:117-123]().
*   `translate_detect_engine`: The engine used to identify source language (e.g., "local", "baidu") [src-tauri/src/main.rs:112-116]().

**System Component Interaction**
This diagram maps logical features to their implementation files and specific Rust/JS entities.

Title: Feature-to-Code Mapping
```mermaid
graph LR
    subgraph "Feature: Screenshot OCR"
        SO["Screenshot OCR"] --> SRC_S["screenshot.rs"]
        SRC_S -- "invoke" --> CMD_S["cmd::screenshot"]
        CMD_S --> WIN_S["window::build_window('screenshot')"]
    end

    subgraph "Feature: Translation"
        TR["Multi-engine Translation"] --> TA_JSX["TargetArea/index.jsx"]
        TA_JSX -- "SQL" --> HIST["history.db"]
        TA_JSX -- "Rust Bridge" --> LD["lang_detect.rs"]
    end

    subgraph "Feature: System Integration"
        SI["System Integration"] --> TRAY["tray.rs::update_tray"]
        SI --> HK_R["hotkey.rs::register_shortcut"]
    end
```
Sources: `[src-tauri/src/main.rs:88-128]()`, `[src-tauri/src/window.rs:61-114]()`, `[src/window/Translate/components/TargetArea/index.jsx:127-148]()`

---

## File Formats
*   **update.json**: Manifest file for the auto-updater containing version info and download signatures [src-tauri/tauri.conf.json:123-131]().
*   **history.db**: A SQLite database managed via `tauri-plugin-sql` storing translation logs [src/window/Translate/components/TargetArea/index.jsx:128-148]().
*   **locales/*.json**: I18n files used by `react-i18next` for UI localization [src/i18n/locales/zh_CN.json:1-44]().

Sources: `[src-tauri/tauri.conf.json:1-133]()`, `[src-tauri/src/main.rs:1-161]()`, `[src-tauri/src/window.rs:1-210]()`, `[src/window/Translate/components/TargetArea/index.jsx:1-190]()`