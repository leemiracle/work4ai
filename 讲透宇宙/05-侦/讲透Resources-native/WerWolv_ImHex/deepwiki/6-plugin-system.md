<!-- source: DeepWiki mcp.deepwiki.com · repo WerWolv/ImHex · page 6 Plugin System · fetched 2026-11-16 -->

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/imhex.desktop](dist/imhex.desktop)
- [dist/imhex.mime.xml](dist/imhex.mime.xml)
- [lib/libimhex/include/hex/api/plugin_manager.hpp](lib/libimhex/include/hex/api/plugin_manager.hpp)
- [lib/libimhex/include/hex/plugin.hpp](lib/libimhex/include/hex/plugin.hpp)
- [lib/libimhex/source/api/plugin_manager.cpp](lib/libimhex/source/api/plugin_manager.cpp)
- [lib/libimhex/source/subcommands/subcommands.cpp](lib/libimhex/source/subcommands/subcommands.cpp)
- [plugins/builtin/CMakeLists.txt](plugins/builtin/CMakeLists.txt)
- [plugins/builtin/include/content/command_line_interface.hpp](plugins/builtin/include/content/command_line_interface.hpp)
- [plugins/builtin/source/content/command_line_interface.cpp](plugins/builtin/source/content/command_line_interface.cpp)
- [plugins/builtin/source/content/views/fullscreen/view_fullscreen_save_editor.cpp](plugins/builtin/source/content/views/fullscreen/view_fullscreen_save_editor.cpp)
- [plugins/builtin/source/plugin_builtin.cpp](plugins/builtin/source/plugin_builtin.cpp)

</details>



## Purpose and Scope

This document provides a high-level overview of ImHex's plugin architecture, which enables modular extensibility of the application through dynamically loaded or statically linked modules. The architecture allows developers to extend almost every aspect of the application, from data providers and UI views to custom Pattern Language functions, visualizers, and CLI subcommands.

For detailed guides and reference material, please refer to the child pages:
- **[Plugin Development](#6.1)** — Guide to creating ImHex plugins using `add_imhex_plugin` and `IMHEX_PLUGIN_SETUP`.
- **[Built-in Plugins](#6.2)** — Overview of shipped plugins like `builtin`, `ui`, `fonts`, `visualizers`, `hashes`, and `diffing`.
- **[Script Loader & MCP Integration](#6.3)** — C# scripting via CoreCLR and Model Context Protocol (MCP) support.
- **[Disassembler & Remote Plugins](#6.4)** — Capstone-based disassembler and remote SSH/SFTP providers.

---

## Plugin Architecture Overview

ImHex supports two main linking modes, configured via the `IMHEX_STATIC_LINK_PLUGINS` CMake option [lib/libimhex/include/hex/plugin.hpp:52-60]().

### Dynamic Loading (Default)
Plugins are compiled as separate modules (`.hexplug` for module plugins or `.hexpluglib` for shared library plugins) and loaded dynamically at runtime using platform-specific loaders [lib/libimhex/source/api/plugin_manager.cpp:22-46]().

### Static Linking
All plugins are compiled as static libraries and linked directly into the main binary. This is primarily used for WebAssembly (Emscripten) builds or restricted enterprise environments.

| Linking Mode | Library Type | File Extension | Description |
|--------------|--------------|----------------|-------------|
| Dynamic (Module) | `MODULE` | `.hexplug` | Standard runtime-loaded plugin [lib/libimhex/source/api/plugin_manager.cpp:64-85]() |
| Dynamic (Shared) | `SHARED` | `.hexpluglib` | Library plugin exposing shareable headers |
| Static | `STATIC` | `.hexpluglib` | Embedded directly into the executable |

Sources: [lib/libimhex/include/hex/plugin.hpp:52-60](), [lib/libimhex/source/api/plugin_manager.cpp:22-46]()

---

## Plugin Discovery and Loading Pipeline

The `hex::PluginManager` class manages the lifecycle of plugins, scanning designated directories for loadable binaries and resolving exported C-style symbols [lib/libimhex/source/api/plugin_manager.cpp:71-110]().

Title: Plugin Loading Flow
```mermaid
graph TB
    subgraph "Natural Language Space"
        UserDir["Plugin Directory"]
        LoadPath["Plugin Load Paths"]
    end

    subgraph "Code Entity Space"
        PM["hex::PluginManager::load()"]
        Plugin["hex::Plugin"]
        Loader["loadLibrary()"]
        Init["initializePlugin()"]
    end

    LoadPath -->|Scanned by| PM
    UserDir -->|Contains files| Loader
    PM -->|Instantiates| Plugin
    Plugin -->|Invokes| Init
```

Sources: [lib/libimhex/source/api/plugin_manager.cpp:22-85](), [lib/libimhex/include/hex/api/plugin_manager.hpp:164-196]()

---

## Plugin Structure and Setup Macros

Plugins use standardized preprocessor macros defined in `hex/plugin.hpp` to expose their metadata and entry points to `PluginManager` [lib/libimhex/include/hex/plugin.hpp:80-120]().

- `IMHEX_PLUGIN_SETUP(name, author, description)`: Defines standard metadata and `initializePlugin()` for external plugins [lib/libimhex/include/hex/plugin.hpp:80-81]().
- `IMHEX_PLUGIN_SETUP_BUILTIN(name, author, description)`: Marks a plugin as an internal built-in component [lib/libimhex/include/hex/plugin.hpp:85-87]().

For details on authoring custom plugins, see [Plugin Development](#6.1). For details on the default built-in components, see [Built-in Plugins](#6.2).

Sources: [lib/libimhex/include/hex/plugin.hpp:80-120](), [plugins/builtin/source/plugin_builtin.cpp:48-113]()

---

## Command Line Interface (CLI) Integration

Plugins can register custom command-line subcommands using the `IMHEX_PLUGIN_SUBCOMMANDS()` macro [plugins/builtin/source/plugin_builtin.cpp:18-46](). The `hex::subcommands::processArguments()` function parses incoming arguments and routes them to the appropriate subcommand callback [lib/libimhex/source/subcommands/subcommands.cpp:35-126]().

| Subcommand Macro Field | Code Entity / Function | Description |
|------------------------|------------------------|-------------|
| `"help"` | `handleHelpCommand` [plugins/builtin/source/plugin_builtin.cpp:19]() | Prints CLI usage info |
| `"open"` | `handleOpenCommand` [plugins/builtin/source/plugin_builtin.cpp:26]() | Opens files in ImHex |
| `"mcp"` | `handleMCPCommand` [plugins/builtin/source/plugin_builtin.cpp:44]() | Starts the Model Context Protocol server |

Sources: [plugins/builtin/source/plugin_builtin.cpp:18-46](), [lib/libimhex/source/subcommands/subcommands.cpp:35-126]()

---

## Child Pages

For detailed information on specific aspects of the plugin system, refer to the following sub-pages:

- **[Plugin Development](#6.1)**
- **[Built-in Plugins](#6.2)**
- **[Script Loader & MCP Integration](#6.3)**
- **[Disassembler & Remote Plugins](#6.4)**

---

