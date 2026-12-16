<!-- source: DeepWiki mcp.deepwiki.com · repo pot-app/pot-desktop · page 6 Configuration System · fetched 2026-11-19 -->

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

