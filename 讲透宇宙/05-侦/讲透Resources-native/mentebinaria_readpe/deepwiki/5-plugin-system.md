<!-- source: DeepWiki mcp.deepwiki.com · repo mentebinaria/readpe · page 5 Plugin System · fetched 2026-11-16 -->

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/config.h](include/config.h)
- [include/pev_api.h](include/pev_api.h)
- [include/plugin.h](include/plugin.h)
- [include/plugins.h](include/plugins.h)
- [src/config.c](src/config.c)
- [src/dylib.c](src/dylib.c)
- [src/output.c](src/output.c)
- [src/output_plugin.c](src/output_plugin.c)
- [src/pev_api.c](src/pev_api.c)
- [src/plugins.c](src/plugins.c)

</details>



The Plugin System provides an extensible architecture for adding new output formats and extending functionality in the readpe PE analysis toolkit. The system enables dynamic loading of shared libraries that implement specific interfaces, primarily focused on output format plugins that convert analysis results into different formats (text, CSV, XML, HTML, JSON).

For information about the core analysis tools that use this plugin system, see [Core PE Analysis Tools](#2). For details about the build system that compiles plugins, see [Build System](#4).

## Plugin Architecture Overview

The plugin system consists of several interconnected components that handle discovery, loading, initialization, and lifecycle management of plugins.

```mermaid
graph TB
    subgraph "Configuration System"
        config_t["pev_config_t"]
        plugins_path["plugins_path"]
    end
    
    subgraph "Plugin Management"
        plugins_load["plugins_load()"]
        plugins_load_all["plugins_load_all()"]
        plugins_unload_all["plugins_unload_all()"]
        plugin_entry["plugins_entry_t"]
    end
    
    subgraph "Dynamic Library Interface"
        dylib_load["dylib_load()"]
        dylib_get_symbol["dylib_get_symbol()"]
        dylib_unload["dylib_unload()"]
        dylib_t["dylib_t"]
    end
    
    subgraph "Plugin API Contract"
        plugin_loaded["plugin_loaded()"]
        plugin_initialize["plugin_initialize()"]
        plugin_shutdown["plugin_shutdown()"]
        plugin_unloaded["plugin_unloaded()"]
    end
    
    subgraph "Core API Provider"
        pev_api_t["pev_api_t"]
        output_plugin_api["output_plugin_api_t"]
        pev_api_ptr["pev_api_ptr()"]
    end
    
    subgraph "Output Format Registry"
        format_t["format_t"]
        output_plugin_register_format["output_plugin_register_format()"]
        g_registered_formats["g_registered_formats"]
    end
    
    config_t --> plugins_path
    plugins_path --> plugins_load_all
    plugins_load_all --> plugins_load
    plugins_load --> dylib_load
    dylib_load --> dylib_t
    plugins_load --> dylib_get_symbol
    dylib_get_symbol --> plugin_initialize
    dylib_get_symbol --> plugin_shutdown
    plugin_initialize --> pev_api_ptr
    pev_api_ptr --> pev_api_t
    pev_api_t --> output_plugin_api
    output_plugin_api --> output_plugin_register_format
    output_plugin_register_format --> g_registered_formats
    g_registered_formats --> format_t
    plugins_unload_all --> plugin_shutdown
    plugin_shutdown --> dylib_unload
```

**Plugin Discovery and Loading Flow**

Sources: [src/plugins.c:61-117](), [src/config.c:148-178](), [include/plugins.h:45-48]()

## Plugin Loading Mechanism

The plugin loading system discovers and loads dynamic libraries from configured directories, resolving required symbols and managing the plugin lifecycle.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant PM as "plugins_load_all()"
    participant PL as "plugins_load()"
    participant DL as "dylib_load()"
    participant Plugin as "Plugin Library"
    participant API as "pev_api_ptr()"
    
    App->>PM: plugins_load_all(config)
    PM->>PM: plugins_load_all_from_directory()
    loop "For each .so/.dylib/.dll file"
        PM->>PL: plugins_load(path)
        PL->>DL: dylib_load(library, path)
        DL-->>PL: Success/Failure
        PL->>DL: dylib_get_symbol("plugin_initialize")
        DL-->>PL: function pointer
        PL->>DL: dylib_get_symbol("plugin_shutdown") 
        DL-->>PL: function pointer
        PL->>Plugin: plugin_loaded() [optional]
        Plugin-->>PL: status
        PL->>API: pev_api_ptr()
        API-->>PL: pev_api_t*
        PL->>Plugin: plugin_initialize(api)
        Plugin-->>PL: status
        Note over PL: Add to g_loaded_plugins
    end
```

**Symbol Resolution and Validation**

The plugin loader performs symbol resolution to ensure plugins implement the required interface:

| Symbol | Required | Purpose |
|--------|----------|---------|
| `plugin_loaded` | No | Called after library loading |
| `plugin_initialize` | Yes | Plugin initialization with API |
| `plugin_shutdown` | Yes | Plugin cleanup |
| `plugin_unloaded` | No | Called before library unloading |

Sources: [src/plugins.c:83-94](), [src/dylib.c:84-95](), [include/plugin.h:47-50]()

## Plugin API Contract

Plugins must implement a standardized interface and receive a `pev_api_t` structure containing function pointers to interact with the core system.

```mermaid
classDiagram
    class pev_api_t {
        +output_plugin_api_t* output
    }
    
    class output_plugin_api_t {
        +output_cmdline()
        +output_plugin_register_format()
        +output_plugin_unregister_format()
        +escape_count_chars_ex()
        +escape_ex()
        +escape_ex_quoted()
        +escape()
        +escape_quoted()
    }
    
    class Plugin_Interface {
        <<interface>>
        +plugin_loaded() int
        +plugin_initialize(pev_api_t*) int
        +plugin_shutdown() void
        +plugin_unloaded() void
    }
    
    class format_t {
        +format_id_t id
        +char* name
        +output_fn_t output_fn
        +entity_table_t entities_table
    }
    
    pev_api_t --> output_plugin_api_t
    Plugin_Interface --> pev_api_t : receives
    output_plugin_api_t --> format_t : registers
```

**API Structure Definition**

The `pev_api_t` structure provides plugins with access to core functionality:

- **Output API**: String escaping, format registration, and output management
- **Command Line Access**: Access to the original command line that invoked the tool

Sources: [include/pev_api.h:45-47](), [src/pev_api.c:42-54](), [src/output_plugin.c:170-182]()

## Output Format Plugin Architecture

Output format plugins register themselves with the output system to handle specific output formats like CSV, XML, HTML, and JSON.

```mermaid
graph TB
    subgraph "Output System Core"
        output_init["output_init()"]
        output_set_format["output_set_format()"]
        output_keyval["output_keyval()"]
        g_format["g_format (current)"]
        g_registered_formats["g_registered_formats (SLIST)"]
    end
    
    subgraph "Format Registry"
        format_entry_t["format_entry_t"]
        format_t["format_t"]
        _lookup_format_by_id["_lookup_format_by_id()"]
        output_plugin_register_format["output_plugin_register_format()"]
    end
    
    subgraph "Plugin Registration Flow"
        plugin_initialize["plugin_initialize()"]
        register_call["Register format_t"]
        output_fn["output_fn callback"]
    end
    
    subgraph "Output Processing"
        output_type_e["output_type_e"]
        output_scope_t["output_scope_t"]
        entities_table["entities_table_t"]
        escape_functions["escape_*() functions"]
    end
    
    plugin_initialize --> register_call
    register_call --> output_plugin_register_format
    output_plugin_register_format --> format_entry_t
    format_entry_t --> g_registered_formats
    format_entry_t --> format_t
    format_t --> output_fn
    format_t --> entities_table
    output_keyval --> g_format
    g_format --> output_fn
    output_fn --> escape_functions
    _lookup_format_by_id --> g_registered_formats
    output_set_format --> _lookup_format_by_id
```

**Format Structure Components**

Each output format plugin registers a `format_t` structure containing:

| Field | Type | Purpose |
|-------|------|---------|
| `id` | `format_id_t` | Unique format identifier |
| `name` | `char*` | Format name for CLI selection |
| `output_fn` | `output_fn_t` | Callback for processing output |
| `entities_table` | `entity_table_t` | Character escape mappings |

Sources: [src/output.c:100-111](), [src/output.c:59-64](), [include/output_plugin.h]()

## Plugin Configuration and Discovery

The plugin system uses configuration files and environment settings to determine plugin locations and loading behavior.

```mermaid
graph TB
    subgraph "Configuration Sources"
        default_config["DEFAULT_CONFIG_FILENAME"]
        home_config["~/.config/pev/pev.conf"]
        plugins_dir_config["plugins_dir setting"]
    end
    
    subgraph "Default Paths"
        pluginsdir_macro["PLUGINSDIR macro"]
        platform_defaults["Platform-specific defaults"]
        cygwin_local[".\\plugins (Cygwin)"]
        unix_system["/usr/local/lib/pev/plugins"]
    end
    
    subgraph "Discovery Process"
        pev_load_config["pev_load_config()"]
        plugins_load_all_from_directory["plugins_load_all_from_directory()"]
        readdir["readdir() scanning"]
        file_extension_check["Extension filtering"]
    end
    
    subgraph "Platform Extensions"
        linux_so[".so (Linux/BSD)"]
        macos_dylib[".dylib (macOS)"]
        windows_dll[".dll (Cygwin)"]
    end
    
    default_config --> pev_load_config
    home_config --> pev_load_config
    pev_load_config --> plugins_dir_config
    plugins_dir_config --> plugins_load_all_from_directory
    pluginsdir_macro --> platform_defaults
    platform_defaults --> plugins_load_all_from_directory
    plugins_load_all_from_directory --> readdir
    readdir --> file_extension_check
    file_extension_check --> linux_so
    file_extension_check --> macos_dylib
    file_extension_check --> windows_dll
```

**Configuration Resolution Order**

1. Current directory: `pev.conf`
2. User home: `~/.config/pev/pev.conf`
3. Default fallback: `PLUGINSDIR` compile-time macro

**Platform-Specific Library Extensions**

The plugin discovery process filters files based on platform-specific shared library extensions:

- **Linux/BSD**: `.so` files [src/plugins.c:185]()
- **macOS**: `.dylib` files [src/plugins.c:187]()
- **Windows/Cygwin**: `.dll` files [src/plugins.c:189]()

Sources: [src/config.c:51-58](), [src/config.c:148-178](), [src/plugins.c:142-220]()

## Plugin Lifecycle Management

The plugin system manages the complete lifecycle from loading through unloading, ensuring proper cleanup and resource management.

```mermaid
stateDiagram-v2
    [*] --> Discovered: "File found in plugins directory"
    Discovered --> Loading: "plugins_load()"
    Loading --> SymbolResolution: "dylib_get_symbol()"
    SymbolResolution --> ValidationFailed: "Required symbols missing"
    SymbolResolution --> Loaded: "All symbols found"
    Loaded --> LoadCallback: "plugin_loaded() [optional]"
    LoadCallback --> LoadFailed: "Callback returns < 0"
    LoadCallback --> Initializing: "Callback success"
    Loaded --> Initializing: "No load callback"
    Initializing --> InitCallback: "plugin_initialize(api)"
    InitCallback --> InitFailed: "Callback returns < 0"
    InitCallback --> Active: "Initialization success"
    Active --> Shutting: "plugins_unload_all()"
    Shutting --> ShutdownCallback: "plugin_shutdown()"
    ShutdownCallback --> UnloadCallback: "plugin_unloaded() [optional]"
    UnloadCallback --> LibraryUnload: "dylib_unload()"
    ShutdownCallback --> LibraryUnload: "No unload callback"
    LibraryUnload --> [*]: "Plugin fully unloaded"
    
    ValidationFailed --> [*]: "Plugin rejected"
    LoadFailed --> [*]: "Plugin rejected"
    InitFailed --> [*]: "Plugin rejected"
```

**Error Handling and Cleanup**

The plugin system implements comprehensive error handling at each lifecycle stage:

| Stage | Error Condition | Cleanup Action |
|-------|-----------------|----------------|
| Symbol Resolution | Missing required symbols | `dylib_unload()`, free entry |
| Load Callback | Returns negative value | `dylib_unload()`, free entry |
| Initialization | Returns negative value | `dylib_unload()`, free entry |
| Shutdown | Any stage failure | Continue with remaining plugins |

**Plugin Entry Management**

Each loaded plugin is tracked in a `plugins_entry_t` structure containing:
- Dynamic library handle (`dylib_t`)
- Function pointers to plugin callbacks
- Linked list linkage for the global plugin registry

Sources: [src/plugins.c:50-57](), [src/plugins.c:119-133](), [src/plugins.c:226-233]()

---

