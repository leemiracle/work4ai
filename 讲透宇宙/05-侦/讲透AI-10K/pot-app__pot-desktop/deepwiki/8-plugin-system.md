<!-- source: DeepWiki mcp.deepwiki.com · repo pot-app/pot-desktop · page 8 Plugin System · fetched 2026-11-19 -->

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

