<!-- source: DeepWiki mcp.deepwiki.com · repo pot-app/pot-desktop · page 3 Architecture · fetched 2026-11-19 -->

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

