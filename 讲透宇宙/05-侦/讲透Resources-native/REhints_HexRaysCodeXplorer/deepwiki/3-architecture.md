<!-- source: DeepWiki mcp.deepwiki.com · repo REhints/HexRaysCodeXplorer · page 3 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/HexRaysCodeXplorer/CodeXplorer.cpp](src/HexRaysCodeXplorer/CodeXplorer.cpp)
- [src/HexRaysCodeXplorer/Common.h](src/HexRaysCodeXplorer/Common.h)

</details>



This document provides a technical overview of the HexRaysCodeXplorer plugin's internal architecture and design patterns. It covers the core structural components, their relationships, and how the plugin integrates with the IDA Pro environment.

For information about using the plugin's features, see [User Guide](#2). For details about building and extending the plugin, see [Developer Guide](#4).

## System Overview

HexRaysCodeXplorer is implemented as a multi-component IDA Pro plugin that extends the Hex-Rays decompiler with advanced reverse engineering capabilities. The architecture follows a modular design with clear separation between UI integration, analysis engines, and format-specific parsers.

## Core Plugin Architecture

The plugin follows IDA Pro's standard plugin architecture with several key design patterns:

```mermaid
graph TB
    subgraph "IDA Pro Environment"
        IDA_CORE["IDA Pro Core"]
        HEXRAYS_SDK["Hex-Rays Decompiler SDK"]
        IDA_UI["IDA User Interface System"]
    end
    
    subgraph "Plugin Entry Point"
        PLUGIN_T["plugin_t PLUGIN"]
        INIT_FUNC["init()"]
        CODEXPLORER_CTX["codexplorer_ctx_t"]
    end
    
    subgraph "Core Controller"
        CALLBACK_HANDLER["callback()"]
        MENU_HANDLERS["menu_action_handler"]
        HOTKEY_SYSTEM["Hotkey Management"]
    end
    
    subgraph "Analysis Engines"
        TYPE_RECON["TypeReconstructor"]
        OBJECT_EXPLORER["ObjectExplorer"]  
        MICROCODE_EXT["MicrocodeExtractor"]
        CTREE_EXT["CtreeExtractor"]
    end
    
    subgraph "Format Parsers"
        IPARSER["IObjectFormatParser"]
        MSVC_PARSER["MSVCObjectFormatParser"]
        GCC_PARSER["GCCObjectFormatParser"]
    end
    
    IDA_CORE --> PLUGIN_T
    HEXRAYS_SDK --> INIT_FUNC
    IDA_UI --> MENU_HANDLERS
    
    PLUGIN_T --> INIT_FUNC
    INIT_FUNC --> CODEXPLORER_CTX
    INIT_FUNC --> CALLBACK_HANDLER
    
    CALLBACK_HANDLER --> MENU_HANDLERS
    MENU_HANDLERS --> TYPE_RECON
    MENU_HANDLERS --> OBJECT_EXPLORER
    MENU_HANDLERS --> MICROCODE_EXT
    MENU_HANDLERS --> CTREE_EXT
    
    OBJECT_EXPLORER --> IPARSER
    IPARSER --> MSVC_PARSER
    IPARSER --> GCC_PARSER
```

**Plugin Architecture Pattern**

Sources: [src/HexRaysCodeXplorer/CodeXplorer.cpp:829-841](), [src/HexRaysCodeXplorer/CodeXplorer.cpp:736-749](), [src/HexRaysCodeXplorer/CodeXplorer.cpp:761-819]()

## Component Integration Model

The plugin uses a callback-driven architecture that integrates deeply with IDA Pro's event system:

```mermaid
graph LR
    subgraph "Hex-Rays Event System"
        HXE_POPUP["hxe_populating_popup"]
        HXE_DBLCLICK["hxe_double_click"]
        HEXRAYS_CB["hexrays_callback_t"]
    end
    
    subgraph "Action Management"
        ACTION_DESC["action_desc_t[]"]
        ACTION_HANDLER["menu_action_handler"]
        REGISTER_ACTION["register_action()"]
    end
    
    subgraph "UI Integration Points"
        POPUP_MENU["TPopupMenu"]
        VDUI_T["vdui_t"]
        WIDGET_SYSTEM["TWidget System"]
    end
    
    subgraph "Function Handlers"
        DISPLAY_CTREE["display_ctree_graph()"]
        DISPLAY_VTBL["display_vtbl_objects()"]
        RECONSTRUCT_TYPE["reconstruct_type_cb()"]
        EXTRACT_TYPES["extract_all_types()"]
        SHOW_MICRO["display_micvrocode_explorer()"]
    end
    
    HEXRAYS_CB --> HXE_POPUP
    HEXRAYS_CB --> HXE_DBLCLICK
    
    HXE_POPUP --> ACTION_DESC
    ACTION_DESC --> ACTION_HANDLER
    ACTION_HANDLER --> REGISTER_ACTION
    
    ACTION_HANDLER --> DISPLAY_CTREE
    ACTION_HANDLER --> DISPLAY_VTBL
    ACTION_HANDLER --> RECONSTRUCT_TYPE
    ACTION_HANDLER --> EXTRACT_TYPES
    ACTION_HANDLER --> SHOW_MICRO
    
    POPUP_MENU --> VDUI_T
    VDUI_T --> WIDGET_SYSTEM
```

**Event-Driven UI Integration**

The plugin registers a primary callback function that handles Hex-Rays events and dispatches them to appropriate handlers. Each analysis feature is implemented as a separate action with its own handler and keyboard shortcut.

Sources: [src/HexRaysCodeXplorer/CodeXplorer.cpp:598-632](), [src/HexRaysCodeXplorer/CodeXplorer.cpp:663-716](), [src/HexRaysCodeXplorer/CodeXplorer.cpp:705-716]()

## Analysis Engine Architecture

The core analysis functionality is distributed across specialized engines:

```mermaid
graph TB
    subgraph "TypeReconstructor Engine"
        RECON_TYPE_CB["reconstruct_type_cb()"]
        RECON_PARAMS["reconstruct_type_params_t"]
        TYPE_SCANNING["Type Pattern Scanning"]
    end
    
    subgraph "ObjectExplorer Engine" 
        SEARCH_OBJECTS["search_objects()"]
        OBJECT_FORM["object_explorer_form_init()"]
        RETYPES_FORM["re_types_form_init()"]
        FORMAT_PARSER["object_format_parser"]
    end
    
    subgraph "MicrocodeExtractor Engine"
        CLEAR_CFUNCS["clear_cached_cfuncs()"]
        SHOW_MICRO_EXP["show_microcode_explorer()"]
        MICRO_ANALYSIS["Microcode Processing"]
    end
    
    subgraph "CtreeExtractor Engine"
        GRAPH_BUILDER["graph_builder_t"]
        CALLGRAPH_T["callgraph_t"]
        CTREE_VISITOR["ctree_visitor_t"]
        CTREE_DUMPER["ctree_dumper_t"]
    end
    
    subgraph "Common Infrastructure"
        INIT_PARSER["init_object_format_parser()"]
        COMPILER_DETECT["compilerIs()"]
        UTILITY_FUNCS["Utility Functions"]
    end
    
    RECON_TYPE_CB --> RECON_PARAMS
    RECON_PARAMS --> TYPE_SCANNING
    
    SEARCH_OBJECTS --> FORMAT_PARSER
    FORMAT_PARSER --> INIT_PARSER
    INIT_PARSER --> COMPILER_DETECT
    
    GRAPH_BUILDER --> CALLGRAPH_T
    CTREE_VISITOR --> CTREE_DUMPER
    
    COMPILER_DETECT --> UTILITY_FUNCS
```

**Multi-Engine Analysis Architecture**

Each engine operates independently but shares common infrastructure for compiler detection and utility functions. The `graph_builder_t` class demonstrates the plugin's approach to extending Hex-Rays visitor patterns.

Sources: [src/HexRaysCodeXplorer/CodeXplorer.cpp:84-136](), [src/HexRaysCodeXplorer/CodeXplorer.cpp:553-568](), [src/HexRaysCodeXplorer/CodeXplorer.cpp:573-582](), [src/HexRaysCodeXplorer/CodeXplorer.cpp:587-593]()

## Data Flow and Processing Pipeline

The plugin implements a multi-stage processing pipeline for different analysis types:

```mermaid
flowchart TD
    subgraph "Input Sources"
        BINARY["Binary File in IDA"]
        DECOMPILED["Decompiled Functions"]
        USER_ACTION["User Menu Selection"]
    end
    
    subgraph "Processing Dispatch"
        CALLBACK_FUNC["callback(hexrays_event_t)"]
        ACTION_ACTIVATE["action_handler_t::activate()"]
        VDUI_CONTEXT["vdui_t context"]
    end
    
    subgraph "Analysis Routing"
        TYPE_ROUTE["Type Reconstruction Path"]
        OBJECT_ROUTE["Object Explorer Path"] 
        MICRO_ROUTE["Microcode Analysis Path"]
        CTREE_ROUTE["C-tree Analysis Path"]
    end
    
    subgraph "Format-Specific Processing"
        COMPILER_CHECK["compilerIs() Detection"]
        MSVC_PATH["MSVCObjectFormatParser"]
        GCC_PATH["GCCObjectFormatParser"]
    end
    
    subgraph "Output Generation"
        IDA_INTEGRATION["IDA Database Updates"]
        UI_DISPLAY["Custom UI Windows"]
        FILE_EXPORT["File Extraction"]
    end
    
    BINARY --> CALLBACK_FUNC
    DECOMPILED --> VDUI_CONTEXT
    USER_ACTION --> ACTION_ACTIVATE
    
    CALLBACK_FUNC --> TYPE_ROUTE
    ACTION_ACTIVATE --> OBJECT_ROUTE
    ACTION_ACTIVATE --> MICRO_ROUTE
    ACTION_ACTIVATE --> CTREE_ROUTE
    
    TYPE_ROUTE --> COMPILER_CHECK
    OBJECT_ROUTE --> COMPILER_CHECK
    COMPILER_CHECK --> MSVC_PATH
    COMPILER_CHECK --> GCC_PATH
    
    MSVC_PATH --> IDA_INTEGRATION
    GCC_PATH --> IDA_INTEGRATION
    MICRO_ROUTE --> UI_DISPLAY
    CTREE_ROUTE --> UI_DISPLAY
    TYPE_ROUTE --> FILE_EXPORT
```

**Processing Pipeline Architecture**

The plugin uses a dispatch-based architecture where user actions trigger specific analysis paths. Format detection occurs early in the pipeline to route processing to appropriate parsers.

Sources: [src/HexRaysCodeXplorer/CodeXplorer.cpp:598-632](), [src/HexRaysCodeXplorer/CodeXplorer.cpp:553-568](), [src/HexRaysCodeXplorer/CodeXplorer.cpp:679-688]()

## Configuration and Extension Points

The plugin provides multiple configuration and extension mechanisms:

| Component | Configuration Method | Extension Point |
|-----------|---------------------|-----------------|
| Hotkeys | `cfgopt_t g_opts[]` array | [src/HexRaysCodeXplorer/CodeXplorer.cpp:719-731]() |
| Actions | `action_desc_t k_action_descs[]` | [src/HexRaysCodeXplorer/CodeXplorer.cpp:705-716]() |
| Format Parsers | `IObjectFormatParser` interface | Interface-based extension |
| Command Line | `parse_plugin_options()` | [src/HexRaysCodeXplorer/CodeXplorer.cpp:634-659]() |

The plugin supports runtime configuration through IDA's configuration system and command-line parameters for batch processing modes.

Sources: [src/HexRaysCodeXplorer/CodeXplorer.cpp:719-731](), [src/HexRaysCodeXplorer/CodeXplorer.cpp:634-659](), [src/HexRaysCodeXplorer/CodeXplorer.cpp:779-779]()

## Cross-Platform Integration

The architecture handles platform differences through the `Common.h` abstraction layer:

```mermaid
graph TB
    subgraph "Platform Abstraction"
        COMMON_H["Common.h"]
        DLLEXPORT["DLLEXPORT Macros"]
        PLATFORM_INCLUDES["Platform-Specific Includes"]
    end
    
    subgraph "Windows Support"
        WINDOWS_H["windows.h"]
        TCHAR_H["tchar.h"] 
        CLIPBOARD["Clipboard Integration"]
    end
    
    subgraph "Unix Support"
        LINUX_H["Linux.h"]
        GCC_PRAGMA["GCC Diagnostic Pragmas"]
        POSIX_COMPAT["POSIX Compatibility"]
    end
    
    subgraph "SDK Compatibility"
        IDA_SDK_VERSION["IDA_SDK_VERSION Checks"]
        PRINT1_WRAPPER["print1wrapper Template"]
        EA_SIZE_MACRO["EA_SIZE Macro"]
    end
    
    COMMON_H --> DLLEXPORT
    COMMON_H --> PLATFORM_INCLUDES
    
    PLATFORM_INCLUDES --> WINDOWS_H
    PLATFORM_INCLUDES --> LINUX_H
    
    WINDOWS_H --> CLIPBOARD
    LINUX_H --> GCC_PRAGMA
    
    COMMON_H --> IDA_SDK_VERSION
    IDA_SDK_VERSION --> PRINT1_WRAPPER
    IDA_SDK_VERSION --> EA_SIZE_MACRO
```

**Cross-Platform Abstraction Layer**

The `Common.h` header provides a unified interface that abstracts platform and SDK version differences, enabling the same core logic to work across Windows, Linux, and macOS with different IDA SDK versions.

Sources: [src/HexRaysCodeXplorer/Common.h:30-54](), [src/HexRaysCodeXplorer/Common.h:100-135](), [src/HexRaysCodeXplorer/Common.h:43-98]()

---

