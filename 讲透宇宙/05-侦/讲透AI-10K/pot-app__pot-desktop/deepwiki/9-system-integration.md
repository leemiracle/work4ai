<!-- source: DeepWiki mcp.deepwiki.com · repo pot-app/pot-desktop · page 9 System Integration · fetched 2026-11-19 -->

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

