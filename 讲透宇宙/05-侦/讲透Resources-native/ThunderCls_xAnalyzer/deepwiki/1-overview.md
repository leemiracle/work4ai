<!-- source: DeepWiki mcp.deepwiki.com · repo ThunderCls/xAnalyzer · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a high-level introduction to xAnalyzer, a static code analysis plugin for the x64dbg/x32dbg debugging platform. It covers the plugin's core purpose, architectural components, and integration mechanisms that enable comprehensive binary analysis capabilities.

For detailed information about specific subsystems, see [Core Systems](#2). For development and build information, see [Development Guide](#3). For complete API coverage documentation, see [API Reference](#4).

## Purpose and Scope

xAnalyzer is a static code analysis plugin designed to enhance the x64dbg/x32dbg debugging experience by automatically identifying and annotating API function calls, their parameters, and data types. The plugin processes disassembled code to provide contextual information similar to OllyDbg's analysis engine, making reverse engineering tasks more efficient.

The plugin supports both x86 and x64 architectures and maintains an extensive knowledge base of over 13,000 API function definitions across nearly 200 Windows DLLs, enabling comprehensive static analysis of Windows executables.

Sources: [README.md:11-11](), [README.md:29-29]()

## System Architecture

```mermaid
graph TB
    subgraph HostDebugger["x64dbg/x32dbg Host Environment"]
        X64DBG["x64dbg.exe / x32dbg.exe"]
        BRIDGE["x64bridge.dll / x32bridge.dll"]
        PLUGINSDK["Plugin SDK Interface"]
    end
    
    subgraph PluginCore["xAnalyzer Plugin Core"]
        PLUGINMAIN["pluginmain.cpp<br/>DLL Entry Point"]
        PLUGINLOGIC["plugin.cpp<br/>Lifecycle Management"]
        XANALYZER["xanalyzer.cpp<br/>Analysis Engine"]
        CONFIGMGR["Configuration System"]
    end
    
    subgraph KnowledgeBase["API Knowledge Base"]
        APIDEFS["apis_def/*.api<br/>13,000+ Function Definitions"]
        HEADERS["apis_def/headers/*.h.api<br/>Data Type Definitions"]
    end
    
    subgraph ExternalLibs["External Libraries"]
        CAPSTONE["Capstone Engine<br/>Disassembly"]
        YARA["Yara Engine<br/>Pattern Matching"]
        JANSSON["Jansson<br/>JSON Processing"]
    end
    
    X64DBG --> BRIDGE
    BRIDGE --> PLUGINSDK
    PLUGINSDK --> PLUGINMAIN
    PLUGINMAIN --> PLUGINLOGIC
    PLUGINLOGIC --> XANALYZER
    XANALYZER --> APIDEFS
    XANALYZER --> HEADERS
    XANALYZER --> CAPSTONE
    XANALYZER --> YARA
    PLUGINLOGIC --> CONFIGMGR
    
    style XANALYZER fill:#f9f,stroke:#333,stroke-width:2px
    style APIDEFS fill:#bbf,stroke:#333,stroke-width:2px
```

**System Architecture Overview**
This diagram shows the relationship between xAnalyzer's core components and their integration with the host debugger environment.

Sources: [README.md:11-11](), [README.md:29-29](), [README.md:92-98]()

## Core Components

### Plugin Integration Layer

The plugin integrates with x64dbg through a standardized plugin interface managed by `pluginmain.cpp` and `plugin.cpp`. The integration provides:

- **DLL Entry Management**: Standard Windows DLL lifecycle through `DllMain`
- **Plugin Lifecycle**: Initialization, setup, and cleanup via `pluginInit`, `pluginSetup`, and `pluginStop` functions
- **Command Registration**: Custom commands like `xanal` and `xanalremove` for manual analysis control
- **UI Integration**: Menu items and context menu entries in the debugger interface

Sources: [README.md:73-89]()

### Analysis Engine

The core analysis functionality resides in `xanalyzer.cpp`, which implements:

- **Instruction Processing**: Linear disassembly analysis with API call detection
- **Boundary Detection**: Function and module scope determination via `GetAnalysisBoundaries`
- **API Resolution**: Function call matching against the definition database through `SearchApiFileForDefinition`
- **Parameter Analysis**: Automatic argument detection and annotation via `SetFunctionParams`
- **Loop Detection**: Control flow analysis for iterative code structures

Sources: [README.md:33-33](), [README.md:75-86]()

### API Definition System

The knowledge base consists of structured definition files that enable comprehensive API recognition:

```mermaid
graph LR
    subgraph ApiDefStructure["API Definition File Structure"]
        DLLFILES["DLL-Specific Files<br/>kernel32.api<br/>ntdll.api<br/>user32.api<br/>shell32.api<br/>~200 modules"]
        HEADERFILES["Header Files<br/>shell.h.api<br/>gdi.h.api<br/>Data Type Definitions"]
    end
    
    subgraph FileFormat["Definition File Format"]
        FUNCDEF["[FunctionName]<br/>1=PARAM_TYPE param1<br/>2=PARAM_TYPE param2<br/>ParamCount=N<br/>Header=header.h.api"]
        TYPEDEF["[DataTypeName]<br/>TypeDisplay=UINT<br/>Type=Flag/Enum<br/>Const1=VALUE_NAME<br/>Value1=0xNNNNNNNN"]
    end
    
    subgraph RuntimeProc["Runtime Processing"]
        LOADER["LoadDefinitionFiles"]
        RESOLVER["API Function Resolver"]
        TYPERESOLVER["Type Resolver"]
    end
    
    DLLFILES --> FUNCDEF
    HEADERFILES --> TYPEDEF
    FUNCDEF --> LOADER
    TYPEDEF --> LOADER
    LOADER --> RESOLVER
    LOADER --> TYPERESOLVER
```

**API Definition System Structure**
Shows how definition files are organized and processed at runtime to enable API recognition.

Sources: [README.md:91-136]()

## Analysis Capabilities

### Automatic Analysis Features

- **Entry Point Analysis**: Automatic analysis trigger when debugger reaches the entry point
- **Extended Analysis**: Deep analysis across entire code sections with configurable depth
- **Function Boundary Detection**: Automatic function scope identification using prologs and epilogs
- **Loop Detection**: Recognition of iterative code structures within function boundaries

### Manual Analysis Options

- **Selection Analysis**: Targeted analysis of user-selected instruction ranges via `xanal selection`
- **Function Analysis**: Complete function analysis from any instruction within the function via `xanal function`
- **Module Analysis**: Full module analysis with extended depth options via `xanal module`
- **Removal Commands**: Cleanup of previous analysis data via `xanalremove` commands

Sources: [README.md:57-71](), [README.md:75-89]()

## Integration Points

```mermaid
graph TD
    subgraph UserInterface["User Interface Integration"]
        MAINMENU["Main Menu Items<br/>Plugins → xAnalyzer"]
        CONTEXTMENU["Context Menus<br/>Disasm/Dump/Stack Windows"]
        COMMANDS["Script Commands<br/>xanal, xanalremove"]
        HOTKEYS["Configurable Hotkeys"]
    end
    
    subgraph DebuggerAPI["x64dbg Plugin API"]
        SCRIPTAPI["Script API Functions<br/>_scriptapi_*"]
        BRIDGEAPI["Bridge API<br/>bridgemain.h"]
        CALLBACKS["Event Callbacks<br/>Breakpoints, Debug Events"]
    end
    
    subgraph AnalysisOutput["Analysis Output"]
        COMMENTS["Auto Comments<br/>Function Parameters"]
        LABELS["Auto Labels<br/>Function Names"]
        SUMMARY["Analysis Summary<br/>Log Window Statistics"]
    end
    
    MAINMENU --> COMMANDS
    CONTEXTMENU --> COMMANDS
    COMMANDS --> SCRIPTAPI
    SCRIPTAPI --> BRIDGEAPI
    BRIDGEAPI --> CALLBACKS
    CALLBACKS --> COMMENTS
    CALLBACKS --> LABELS
    CALLBACKS --> SUMMARY
```

**Plugin Integration Points**
Demonstrates how xAnalyzer interfaces with the x64dbg debugger through various API layers and user interface elements.

Sources: [README.md:53-53](), [README.md:73-89]()

## Configuration and Customization

The plugin provides several configuration options to customize analysis behavior:

| Option | Description | Default |
|--------|-------------|---------|
| **Automatic Analysis** | Launch analysis automatically at entry point | Configurable |
| **Extended Analysis** | Analyze entire code section (resource intensive) | Optional |
| **Analyze Undefined Functions** | Process calls not in definition files | Optional |

These settings are persisted in configuration files and can be modified through the plugin's menu system.

Sources: [README.md:57-71]()

## Build and Distribution

The project uses a continuous integration pipeline that produces platform-specific plugin binaries:

- **x86 Build**: `xAnalyzer.dp32` for 32-bit debugging sessions
- **x64 Build**: `xAnalyzer.dp64` for 64-bit debugging sessions
- **Definition Files**: Complete `apis_def` directory with all API definitions
- **CI/CD**: AppVeyor-based automated building and release management

Sources: [README.md:43-56]()

---

