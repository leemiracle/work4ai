<!-- source: DeepWiki mcp.deepwiki.com · repo AstrBotDevs/AstrBot · page 7 Plugin System (Stars) · fetched 2026-11-19 -->

# Plugin System (Stars)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/api/star/__init__.py](astrbot/api/star/__init__.py)
- [astrbot/core/pipeline/bootstrap.py](astrbot/core/pipeline/bootstrap.py)
- [astrbot/core/pipeline/stage_order.py](astrbot/core/pipeline/stage_order.py)
- [astrbot/core/star/__init__.py](astrbot/core/star/__init__.py)
- [astrbot/core/star/register/star.py](astrbot/core/star/register/star.py)
- [astrbot/core/star/star.py](astrbot/core/star/star.py)
- [astrbot/core/star/star_manager.py](astrbot/core/star/star_manager.py)
- [astrbot/core/utils/plugin_kv_store.py](astrbot/core/utils/plugin_kv_store.py)
- [tests/test_plugin_manager.py](tests/test_plugin_manager.py)

</details>



The Plugin System in AstrBot provides an extensibility framework that allows developers to add custom functionality through modular components called "Stars". This system enables plugins to handle messages, register commands, integrate with LLMs as tools, and extend the bot's capabilities without modifying core code.

**Scope**: This document covers plugin architecture, discovery, registration, lifecycle management, event handling, configuration, and marketplace integration.

---

## Plugin Architecture

All plugins inherit from the `Star` base class, which provides automatic registration and common functionality. Metadata for each plugin is encapsulated in `StarMetadata` [astrbot/core/star/star.py:18-88](), which stores information like the plugin's name, version, supported platforms, and required AstrBot version [astrbot/core/star/star.py:24-70](). The metadata also tracks internationalization strings [astrbot/core/star/star.py:72-73]() and custom frontend pages [astrbot/core/star/star.py:75-76]().

Plugin registration is handled via `star_registry` and `star_map` [astrbot/core/star/star.py:9-11]().

Title: Plugin Architecture Overview
```mermaid
graph TB
    ["Star<br/>(astrbot/core/star/base.py)"] --> MyPlugin["MyPlugin(Star)<br/>User-defined plugin"]
    MyPlugin --> ["StarMetadata<br/>(astrbot/core/star/star.py)"]
    
    subgraph "Automatic Registration"
        star_registry["star_registry: list[StarMetadata]<br/>(astrbot/core/star/star.py:9)"]
        star_map["star_map: dict[str, StarMetadata]<br/>(astrbot/core/star/star.py:10)"]
    end
    
    ["Star<br/>(astrbot/core/star/base.py)"] --> star_registry
    ["Star<br/>(astrbot/core/star/base.py)"] --> star_map
    
    subgraph "Plugin Lifecycle"
        initialize["initialize()<br/>Called when plugin activates"]
        terminate["terminate()<br/>Called when plugin deactivates"]
    end
    
    ["Star<br/>(astrbot/core/star/base.py)"] --> initialize
    ["Star<br/>(astrbot/core/star/base.py)"] --> terminate
```
Sources: [astrbot/core/star/star.py:9-88](), [astrbot/core/star/star_manager.py:48-53](), [astrbot/core/star/__init__.py:4-8]()

For details, see [Plugin Architecture and Lifecycle](#7.1).

---

## Plugin Loading and Registration

The `PluginManager` [astrbot/core/star/star_manager.py:191]() discovers plugins from user and built-in plugin directories [astrbot/core/star/star_manager.py:202-209](). During loading, the system checks for `requirements.txt` and performs a pre-check to install missing dependencies via `pip_installer` using a `MissingRequirementsPlan` to minimize redundant installations [astrbot/core/star/star_manager.py:137-189]().

Title: Plugin Loading Logic
```mermaid
graph LR
    PM["PluginManager<br/>(astrbot/core/star/star_manager.py)"]
    
    subgraph "User Plugins"
        UserDir["data/plugins/"]
        PluginA["plugin_a/<br/>├── main.py<br/>├── metadata.yaml<br/>├── requirements.txt<br/>├── _conf_schema.json<br/>└── logo.png"]
    end
    
    subgraph "Built-in Plugins"
        ReservedDir["astrbot/builtin_stars/"]
        PluginB["builtin_plugin/<br/>├── main.py<br/>└── metadata.yaml"]
    end
    
    PM --> UserDir
    PM --> ReservedDir
    UserDir --> PluginA
    ReservedDir --> PluginB
```
Sources: [astrbot/core/star/star_manager.py:137-209](), [tests/test_plugin_manager.py:60-85]()

For details, see [Plugin Loading and Registration](#7.2).

---

## Event Handlers and Command Registration

Plugins use registration mechanisms to bind event hooks and commands, which are managed by the `star_handlers_registry` [astrbot/core/star/star_handler.py:14](). The system supports a wide range of event types defined in `EventType` [astrbot/core/star/star_handler.py:54]() including message events and LLM-related hooks. Metadata about registered handlers is tracked in `StarMetadata` via `star_handler_full_names` [astrbot/core/star/star.py:57-58]().

Title: Handler Registration Flow
```mermaid
graph TB
    subgraph "Natural_Language_Space"
        UserCode["Plugin registers handlers"]
        EventDispatch["Core dispatches events"]
    end

    subgraph "Code_Entity_Space"
        shr["star_handlers_registry<br/>(astrbot/core/star/star_handler.py:14)"]
        SM["StarMetadata<br/>(astrbot/core/star/star.py:18)"]
        ET["EventType enum<br/>(astrbot/core/star/star_handler.py)"]
    end
    
    UserCode --> shr
    EventDispatch --> shr
    shr -- "filters by" --> ET
    SM -- "references" --> shr
```
Sources: [astrbot/core/star/star_manager.py:54](), [astrbot/core/star/star.py:57-58]()

For details, see [Event Handlers and Command Registration](#7.3).

---

## Plugin Configuration and Storage

Plugins define their configuration UI schemas and persistent data is managed via the plugin manager and `PluginKVStoreMixin` [astrbot/core/utils/plugin_kv_store.py:9-28](). The context interface provides seamless access to storage and state across plugin lifecycles.

Sources: [astrbot/core/utils/plugin_kv_store.py:9-28](), [astrbot/core/star/star_manager.py:191-211]()

For details, see [Plugin Configuration and Storage](#7.4).

---

## Plugin Marketplace and Installation

The marketplace allows users to install plugins from remote registries. The installation flow includes git operations via `_PluginUpdater` [astrbot/core/star/star_manager.py:195](), version validation via `PluginVersionUnsupportedError` [astrbot/core/star/star_manager.py:66](), and dependency resolution using `plan_missing_requirements_install` [astrbot/core/star/star_manager.py:142]().

Title: Installation Sequence
```mermaid
sequenceDiagram
    participant UI as "Dashboard UI (ExtensionPage.vue)"
    participant PM as "PluginManager (astrbot/core/star/star_manager.py)"
    participant Updator as "_PluginUpdater (astrbot/core/star/updater.py)"
    participant Pip as "pip_installer (astrbot/core/pip_installer.py)"
    
    UI->>PM: install_plugin()
    PM->>Updator: clone_repository()
    PM->>PM: _install_requirements_with_precheck()
    PM->>Pip: install(requirements_path)
    PM->>PM: load_plugin()
    PM-->>UI: Installation Success
```
Sources: [astrbot/core/star/star_manager.py:137-195](), [astrbot/core/star/updater.py:55]()

For details, see [Plugin Marketplace and Installation](#7.5).

---

## Hot Reload and Development

When enabled via `ASTRBOT_RELOAD=1`, the system watches for file changes in the plugin directories using `awatch` [astrbot/core/star/star_manager.py:58-60](). Upon change detection, it triggers reloading of the affected plugin modules to allow development without full system restarts.

Title: Hot Reload Discovery
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        Change["User saves main.py"]
        HotReload["System reloads plugin"]
    end
    
    subgraph "Code_Entity_Space"
        Watch["awatch(path)<br/>(astrbot/core/star/star_manager.py:58)"]
        Filter["PythonFilter()<br/>(astrbot/core/star/star_manager.py:58)"]
        Reload["PluginManager.reload_plugin()<br/>(astrbot/core/star/star_manager.py)"]
    end
    
    Change --> Watch
    Watch --> Filter
    Filter --> Reload
    Reload --> HotReload
```
Sources: [astrbot/core/star/star_manager.py:57-64]()

For details, see [Hot Reload and Development](#7.6).

---

