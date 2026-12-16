<!-- source: DeepWiki mcp.deepwiki.com · repo NtQuery/Scylla · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Plugins/Sources/scyllatoimprectree.rar](Plugins/Sources/scyllatoimprectree.rar)
- [README.md](README.md)
- [Scylla.sln](Scylla.sln)
- [Scylla/Scylla.vcxproj](Scylla/Scylla.vcxproj)
- [Scylla/Scylla.vcxproj.filters](Scylla/Scylla.vcxproj.filters)
- [Scylla/main.cpp](Scylla/main.cpp)
- [tinyxml/tinyxml.vcxproj](tinyxml/tinyxml.vcxproj)
- [tinyxml/tinyxml.vcxproj.filters](tinyxml/tinyxml.vcxproj.filters)
- [tinyxml/tinyxml.vcxproj.user](tinyxml/tinyxml.vcxproj.user)

</details>



This document provides essential information for building, configuring, and using Scylla for the first time. It covers the build process, operating modes, basic usage patterns, and project structure. For detailed information about specific subsystems, refer to the Core Architecture documentation ([3](#3)).

## Prerequisites and Building

Scylla is designed as a Windows-native application built with Visual Studio. The solution supports both x86 and x64 architectures with Debug and Release configurations.

### Build Requirements

| Component | Purpose | Location |
|-----------|---------|----------|
| Visual Studio 2010+ | Primary build environment | Solution file at root |
| WTL (Windows Template Library) | GUI framework | `WTL\Include` directory |
| diStorm3 | Disassembly engine | `diStorm` project |
| TinyXML | XML processing | `tinyxml` project |

### Build Process

The solution uses a dependency-based build system where the main `Scylla` project depends on two static libraries:

```mermaid
graph TD
    ScyllaSln["Scylla.sln"] --> ScyllaProj["Scylla Project"]
    ScyllaSln --> DiStormProj["diStorm Project"]
    ScyllaSln --> TinyXMLProj["tinyxml Project"]
    
    ScyllaProj --> DiStormLib["diStorm.lib"]
    ScyllaProj --> TinyXMLLib["tinyxml.lib"]
    
    DiStormProj --> DiStormLib
    TinyXMLProj --> TinyXMLLib
    
    ScyllaProj --> ScyllaExe["Scylla.exe"]
    ScyllaProj --> ScyllaDll["Scylla.dll"]
```

**Build Configuration Targets:**

1. **Debug|Win32** - 32-bit debug build with debug symbols
2. **Release|Win32** - 32-bit optimized build  
3. **Debug|x64** - 64-bit debug build with debug symbols
4. **Release|x64** - 64-bit optimized build

The build system automatically handles library dependencies and generates both executable and DLL outputs in the appropriate platform directories.

Sources: [Scylla.sln:1-52](), [Scylla/Scylla.vcxproj:1-266](), [tinyxml/tinyxml.vcxproj:1-166]()

## Understanding Scylla's Operating Modes

Scylla operates in two distinct modes determined at build-time through project configuration:

### Application Entry Points and Initialization

```mermaid
graph TD
    WinMain["_tWinMain()"] --> AddExceptionHandler["AddExceptionHandler()"]
    AddExceptionHandler --> InitializeGui["InitializeGui()"]
    
    DllMain["DllMain()"] --> DLL_PROCESS_ATTACH["DLL_PROCESS_ATTACH"]
    DLL_PROCESS_ATTACH --> AddExceptionHandlerDll["AddExceptionHandler()"]
    AddExceptionHandlerDll --> InitializeDll["InitializeDll()"]
    
    InitializeGui --> CoInitialize["CoInitialize()"]
    CoInitialize --> AtlInitCommonControls["AtlInitCommonControls()"]
    AtlInitCommonControls --> ScyllaInitAsGuiApp["Scylla::initAsGuiApp()"]
    ScyllaInitAsGuiApp --> MainGuiCreate["MainGui::Create()"]
    
    InitializeDll --> ScyllaInitAsDll["Scylla::initAsDll()"]
    ScyllaInitAsDll --> SetDllMode["IsDllMode = true"]
```

### GUI Application Mode

When built as an executable (`ConfigurationType=Application`), Scylla operates as a standalone Windows application:

- **Entry Point**: `_tWinMain()` function in [main.cpp:21-26]()
- **Initialization**: Calls `InitializeGui()` which sets up COM, ATL controls, and creates the main window
- **User Interface**: Full-featured GUI with process selection, import analysis, and reconstruction tools
- **Global State**: Sets `IsDllMode = false` and initializes `pMainGui` pointer

### DLL Library Mode  

When built as a dynamic library (`ConfigurationType=DynamicLibrary`), Scylla provides programmatic access:

- **Entry Point**: `DllMain()` function handles `DLL_PROCESS_ATTACH` 
- **Initialization**: Calls `InitializeDll()` which sets module handle and DLL mode flag
- **API Surface**: Exports functions for programmatic import reconstruction (see [DLL Export Interface](#9))
- **Global State**: Sets `IsDllMode = true` and stores `hDllModule` handle

Sources: [main.cpp:21-99](), [Scylla/Scylla.vcxproj:27-49]()

## Basic Usage Workflow

### GUI Application Workflow

The typical workflow for using Scylla as a GUI application follows this pattern:

```mermaid
flowchart TD
    Start["Launch Scylla.exe"] --> SelectProcess["Select Target Process"]
    SelectProcess --> AttachProcess["Attach to Process Memory"]
    
    AttachProcess --> SetOEP["Set Original Entry Point"]
    SetOEP --> IATSearch["IAT Auto Search (Ctrl+I)"]
    
    IATSearch --> GetImports["Get Imports (Ctrl+G)"]
    GetImports --> ValidateTree["Validate Import Tree"]
    
    ValidateTree --> ChooseOutput{Choose Output}
    ChooseOutput --> DumpProcess["Dump Process (Ctrl+D)"]
    ChooseOutput --> FixDump["Fix Dump (Ctrl+F)"]
    ChooseOutput --> SaveTree["Save Tree (Ctrl+S)"]
    ChooseOutput --> LoadTree["Load Tree (Ctrl+O)"]
    
    DumpProcess --> PEFile["Reconstructed PE File"]
    FixDump --> FixedPE["Fixed PE File"]
    SaveTree --> XMLFile["Import Tree XML"]
    LoadTree --> ValidateTree
```

### Key User Actions and Keyboard Shortcuts

The application provides extensive keyboard shortcuts for efficient operation:

| Shortcut | Action | Function |
|----------|--------|----------|
| `Ctrl+I` | IAT Autosearch | Automatically locate Import Address Table |
| `Ctrl+G` | Get Imports | Resolve and populate import tree |
| `Ctrl+D` | Dump Process | Extract process memory to PE file |
| `Ctrl+F` | Fix Dump | Repair extracted PE file |
| `Ctrl+R` | PE Rebuild | Reconstruct PE with new import table |
| `Ctrl+S` | Save Tree | Export import tree to XML |
| `Ctrl+O` | Load Tree | Import tree from XML |
| `Ctrl+T` | Autotrace | Plugin-based automatic analysis |

Sources: [README.md:43-54]()

## Project Structure and Dependencies

### Solution Architecture

The Scylla solution is organized into three main projects with clear separation of concerns:

```mermaid
graph TB
    subgraph "Solution Components"
        MainProject["Scylla Project<br/>(Main Application)"]
        DiStormProject["diStorm Project<br/>(Disassembly Engine)"]
        TinyXMLProject["tinyxml Project<br/>(XML Processing)"]
    end
    
    subgraph "Build Outputs"
        ScyllaExe["Scylla.exe / Scylla.dll"]
        DiStormLib["diStorm.lib"]
        TinyXMLLib["tinyxml.lib"]
    end
    
    subgraph "External Dependencies"
        WTLHeaders["WTL Headers<br/>(GUI Framework)"]
        WindowsSDK["Windows SDK<br/>(System APIs)"]
    end
    
    MainProject --> DiStormLib
    MainProject --> TinyXMLLib
    MainProject --> WTLHeaders
    MainProject --> WindowsSDK
    MainProject --> ScyllaExe
    
    DiStormProject --> DiStormLib
    TinyXMLProject --> TinyXMLLib
```

### Core File Organization

The main Scylla project contains approximately 50 source files organized into logical categories:

| Category | Purpose | Key Files |
|----------|---------|-----------|
| **Application Core** | Main entry points and orchestration | `main.cpp`, `Scylla.cpp` |
| **GUI Components** | User interface dialogs and controls | `MainGui.cpp`, `OptionsGui.cpp`, `PickDllGui.cpp` |
| **Process Analysis** | Memory access and process interaction | `ProcessAccessHelp.cpp`, `ProcessLister.cpp` |
| **Import Management** | IAT discovery and reconstruction | `IATSearch.cpp`, `ImportsHandling.cpp`, `ImportRebuilder.cpp` |
| **PE Operations** | Portable Executable file handling | `PeParser.cpp` |
| **Plugin System** | Extensibility and DLL injection | `PluginLoader.cpp`, `DllInjectionPlugin.cpp` |
| **Utilities** | Configuration, logging, and helpers | `ConfigurationHolder.cpp`, `Logger.cpp` |

### Build Configuration Details

Each project uses specific preprocessor definitions and library configurations:

- **Character Set**: Unicode (`_UNICODE`, `UNICODE`)
- **Runtime Library**: Multi-threaded static linking (`/MT` for Release, `/MTd` for Debug)
- **Platform Toolset**: Visual Studio 2008 (`v90`) for x86, default for x64
- **Additional Dependencies**: Automatic linking to `diStorm.lib` and `tinyxml.lib`

The build system generates map files and debug information for troubleshooting, with platform-specific output directories under the solution root.

Sources: [Scylla/Scylla.vcxproj.filters:1-253](), [Scylla/Scylla.vcxproj:94-175]()

## System Requirements and Compatibility

### Operating System Support

Scylla is designed primarily for Windows 7 x64, with varying levels of support for other Windows versions:

| Platform | Support Level | Notes |
|----------|---------------|-------|
| **Windows 7 x64** | Full Support | Recommended platform |
| **Windows 7 x86** | Full Support | Complete functionality |
| **Windows Vista** | Partial Support | May work with limitations |
| **Windows XP x64** | Limited Support | Known API resolution issues |
| **Windows XP x86** | Limited Support | Basic functionality only |

### Known Limitations

Several platform-specific issues may affect functionality:

- **Windows 7**: Occasional `GetProcAddress` resolution failures due to `apphelp.dll` IAT entries
- **Windows XP x64**: API bugs prevent 100% correct import reconstruction
- **Plugin Compatibility**: Some ImpREC plugins require DllMain return value fixes for Vista/7

Sources: [README.md:15-41]()

## Next Steps

After building and launching Scylla successfully, consider exploring these areas:

1. **Core Architecture** ([3](#3)) - Understanding the overall system design and component interactions
2. **User Interface** ([4](#4)) - Detailed GUI component documentation and usage patterns  
3. **Process Analysis** ([5](#5)) - In-depth coverage of process attachment and memory analysis
4. **Import Address Table Management** ([6](#6)) - The core functionality for IAT reconstruction
5. **Plugin System** ([8](#8)) - Extending Scylla with custom analysis plugins

For immediate hands-on experience, try attaching to a simple Windows process and experimenting with the IAT search and import resolution features using the keyboard shortcuts outlined above.

---

