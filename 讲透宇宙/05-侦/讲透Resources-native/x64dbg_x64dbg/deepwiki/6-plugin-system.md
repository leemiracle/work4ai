<!-- source: DeepWiki mcp.deepwiki.com · repo x64dbg/x64dbg · page 6 Plugin System · fetched 2026-11-16 -->

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dbg/_plugins.cpp](src/dbg/_plugins.cpp)
- [src/dbg/_plugins.h](src/dbg/_plugins.h)
- [src/dbg/console.cpp](src/dbg/console.cpp)
- [src/dbg/console.h](src/dbg/console.h)
- [src/dbg/plugin_loader.cpp](src/dbg/plugin_loader.cpp)
- [src/dbg/plugin_loader.h](src/dbg/plugin_loader.h)

</details>



The purpose of this page is to provide a high-level overview of the x64dbg plugin architecture, including plugin loading and lifecycle management, the core C-API, callback types, menu integration, and expression/format function extension points. 

The x64dbg plugin system allows developers to extend the debugger's functionality by loading external DLLs using the `.dp32` (x86) or `.dp64` (x64) extensions [src/dbg/plugin_loader.cpp:73](). Plugins can register custom commands, handle debugger events via callbacks, inject menu items into the GUI, and extend the expression evaluator with custom functions.

As a parent page, this section provides a high-level overview. For deep technical details, see the child pages:
- [Plugin Loader and Lifecycle](#6.1)
- [Plugin C-API and Callbacks](#6.2)

---

### Architecture Overview

The plugin system is primarily managed within the `DBG` layer (`src/dbg/`). The `plugin_loader.cpp` component handles the discovery, storage, and lifecycle of plugins, while `_plugins.cpp` provides the exported C-API that plugins use to interact with the debugger core.

**Plugin Discovery and Registry Architecture**
```mermaid
graph TD
    subgraph "Plugin_Discovery_&_Storage"
        Node1["gPluginList"] --> |"stores"| Node2["std::vector<PLUG_DATA> [src/dbg/plugin_loader.cpp:23]"]
        Node3["gCurPluginHandle"] --> |"tracks"| Node4["int handle [src/dbg/plugin_loader.cpp:33]"]
        Node5["gPluginCallbackList"] --> |"indexes"| Node6["std::vector<PLUG_CALLBACK>[CB_LAST] [src/dbg/plugin_loader.cpp:38]"]
    end

    subgraph "Lifecycle_Functions"
        Node7["pluginload() [src/dbg/plugin_loader.h:69]"]
        Node8["pluginunload() [src/dbg/plugin_loader.h:70]"]
        Node9["pluginloadall() [src/dbg/plugin_loader.h:72]"]
    end

    subgraph "Plugin_Exports"
        Node10["pluginit (PLUGINIT) [src/dbg/plugin_loader.h:7]"]
        Node11["plugsetup (PLUGSETUP) [src/dbg/plugin_loader.h:9]"]
        Node12["plugstop (PLUGSTOP) [src/dbg/plugin_loader.h:8]"]
    end

    Node7 --> Node10
    Node7 --> Node11
    Node7 --> Node2
    Node8 --> Node12
    Node8 --> Node2
    Node9 --> Node7
```
Sources: [src/dbg/plugin_loader.cpp:23-43](), [src/dbg/plugin_loader.h:7-40](), [src/dbg/plugin_loader.cpp:68-73]()

---

### Plugin Lifecycle and Loader

Plugins are loaded from the `plugins` directory relative to the x64dbg executable [src/dbg/plugin_loader.cpp:175-188](). The loader performs discovery, normalization, initialization via `pluginit` (`PLUG_INITSTRUCT`), setup via `plugsetup` (`PLUG_SETUPSTRUCT`), and teardown via `plugstop` [src/dbg/plugin_loader.cpp:80-190](), [src/dbg/plugin_loader.h:7-9](), [src/dbg/_plugins.h:50-71]().

For deep technical details on the loading pipeline, thread safety, and registry management, see [Plugin Loader and Lifecycle](#6.1).

Sources: [src/dbg/plugin_loader.cpp:80-190](), [src/dbg/plugin_loader.h:7-9](), [src/dbg/_plugins.h:50-71]()

---

### The C-API and Callbacks

Plugins interact with x64dbg through a stable C-API exposed via functions prefixed with `_plugin_`. Key capabilities include subscribing to events (`_plugin_registercallback`), registering commands (`_plugin_registercommand`), and adding menu entries (`_plugin_menuadd`) [src/dbg/_plugins.cpp:17-86]().

**Callback Execution Flow**
```mermaid
sequenceDiagram
    participant Engine as "DebuggerEngine [debugger.cpp]"
    participant Loader as "plugin_loader.cpp [plugincbcall]"
    participant Plugin as "PluginDLL [cbPlugin]"

    Engine->>Loader: "plugincbcall(CBTYPE, callbackInfo) [src/dbg/plugin_loader.h:79]"
    Note over Loader: "Iterates gPluginCallbackList [src/dbg/plugin_loader.cpp:38]"
    loop "For each PLUG_CALLBACK in gPluginCallbackList[cbType]"
        Loader->>Plugin: "cbPlugin(cbType, callbackInfo) [src/dbg/plugin_loader.h:46]"
    end
    Plugin-->>Loader: "return"
```
Sources: [src/dbg/plugin_loader.cpp:38](), [src/dbg/plugin_loader.h:42-47](), [src/dbg/plugin_loader.h:79](), [src/dbg/_plugins.cpp:17-20]()

For complete reference on all exported functions, `CBTYPE` enumerations, and plugin best practices, see [Plugin C-API and Callbacks](#6.2).

Sources: [src/dbg/_plugins.h:79-266](), [src/dbg/_plugins.cpp:17-86](), [src/dbg/console.cpp:31-68]()

---

### Extension Points

The plugin system allows extending core x64dbg subsystems:

*   **Expression Functions**: Plugins can register custom functions for the expression engine using `_plugin_registerexprfunction` or `_plugin_registerexprfunctionex` [src/dbg/_plugins.cpp:163-171](), [src/dbg/plugin_loader.h:100-102]().
*   **Format Functions**: Plugins can provide custom string formatting logic via `{type;arg}` syntax using `_plugin_registerformatfunction` [src/dbg/_plugins.cpp:193-196]().

| Function Type | Description | Registration Method |
| :--- | :--- | :--- |
| **Standard Expr** | Basic functions taking a fixed number of `duint` arguments. | `_plugin_registerexprfunction` [src/dbg/_plugins.cpp:163-166]() |
| **Extended Expr** | Functions supporting `ValueType` arguments. | `_plugin_registerexprfunctionex` [src/dbg/_plugins.cpp:168-171]() |
| **Formatting** | Custom string expansion logic for logs/labels. | `_plugin_registerformatfunction` [src/dbg/_plugins.cpp:193-196]() |

Sources: [src/dbg/_plugins.cpp:163-196](), [src/dbg/plugin_loader.h:24-104]()

---

### Summary Table of Plugin Components

| Component | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Loader** | `plugin_loader.cpp` | Manages DLL loading, `PLUG_DATA` storage, and lifecycle exports. |
| **C-API** | `_plugins.cpp` | Wrapper functions exported to plugins (e.g., `_plugin_logprintf`). |
| **Callbacks** | `CBTYPE` / `PLUG_CALLBACK` | Event notification system for debugger state changes. |
| **Menus** | `PLUG_MENU` / `PLUG_MENUENTRY` | Structures for tracking plugin-added UI elements. |
| **Expressions** | `PLUG_EXPRFUNCTION` | Registry for extending the C-like expression evaluator. |

Sources: [src/dbg/plugin_loader.h:12-65](), [src/dbg/_plugins.h:50-71](), [src/dbg/_plugins.cpp:17-201]()

---

## Child Pages
*   [Plugin Loader and Lifecycle](#6.1)
*   [Plugin C-API and Callbacks](#6.2)

---

