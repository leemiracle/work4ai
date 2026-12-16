<!-- source: DeepWiki mcp.deepwiki.com · repo NtQuery/Scylla · page 11 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Scylla.sln](Scylla.sln)
- [Scylla/Scylla.vcxproj](Scylla/Scylla.vcxproj)
- [Scylla/Scylla.vcxproj.filters](Scylla/Scylla.vcxproj.filters)
- [tinyxml/tinyxml.vcxproj](tinyxml/tinyxml.vcxproj)
- [tinyxml/tinyxml.vcxproj.filters](tinyxml/tinyxml.vcxproj.filters)
- [tinyxml/tinyxml.vcxproj.user](tinyxml/tinyxml.vcxproj.user)

</details>



This document provides comprehensive information for developers working on the Scylla codebase, covering project structure, build system configuration, code organization patterns, and development workflows. For information about the overall system architecture and component interactions, see [Core Architecture](#3). For user-facing build instructions and basic usage, see [Getting Started](#2).

## Project Structure and Organization

Scylla is organized as a Visual Studio solution with three main projects that work together to provide the complete reverse engineering toolkit.

### Solution Architecture

```mermaid
graph TB
    subgraph "Scylla.sln"
        SP["Scylla Project<br/>{710434C9-FC4B-4F1D-B318-E10ADC78499F}"]
        DP["diStorm Project<br/>{A4B94DE4-BE0E-4E7D-95E7-7B84E6F117A1}"]
        TP["tinyxml Project<br/>{187A751B-B47D-4A95-9F24-55D3D7ABB570}"]
    end
    
    subgraph "Build Dependencies"
        SP --> DP
        SP --> TP
        DP --> DL["diStorm.lib"]
        TP --> TL["tinyxml.lib"]
        DL --> SE["Scylla.exe"]
        TL --> SE
    end
    
    subgraph "External Dependencies"
        WTL["WTL\\Include<br/>Windows Template Library"]
        WTL --> SP
    end
    
    subgraph "Build Configurations"
        subgraph "Platforms"
            W32["Win32"]
            X64["x64"]
        end
        subgraph "Configurations"
            DBG["Debug"]
            REL["Release"]
        end
    end
    
    SP --> W32
    SP --> X64
    SP --> DBG
    SP --> REL
```

**Sources:** [Scylla.sln:1-52](), [Scylla/Scylla.vcxproj:2-25](), [Scylla/Scylla.vcxproj:71-86]()

### File Organization Structure

The main Scylla project follows a logical organization pattern that separates GUI components from core functionality:

```mermaid
graph TB
    subgraph "Scylla Project Files"
        subgraph "Source Files"
            SGUI["Source Files\\GUI"]
            SHELP["Source Files\\Helper"] 
            SCORE["Source Files\\Core"]
        end
        
        subgraph "Header Files"
            HGUI["Header Files\\GUI"]
            HHELP["Header Files\\Helper"]
            HCORE["Header Files\\Core"]
        end
        
        subgraph "Resource Files"
            RF["Resource Files"]
        end
    end
    
    subgraph "GUI Components"
        SGUI --> MG["MainGui.cpp"]
        SGUI --> AG["AboutGui.cpp"]
        SGUI --> OG["OptionsGui.cpp"]
        SGUI --> PDG["PickDllGui.cpp"]
        SGUI --> DSG["DisassemblerGui.cpp"]
        SGUI --> DMG["DumpMemoryGui.cpp"]
        SGUI --> IH["ImportsHandling.cpp"]
        SGUI --> SC["Scylla.cpp"]
        SGUI --> LOG["Logger.cpp"]
    end
    
    subgraph "Core Engine"
        SCORE --> AR["ApiReader.cpp"]
        SCORE --> PAH["ProcessAccessHelp.cpp"]
        SCORE --> IAS["IATSearch.cpp"]
        SCORE --> PP["PeParser.cpp"]
        SCORE --> IR["ImportRebuilder.cpp"]
        SCORE --> PL["ProcessLister.cpp"]
        SCORE --> DIP["DllInjectionPlugin.cpp"]
        SCORE --> PLG["PluginLoader.cpp"]
        SCORE --> CFG["ConfigurationHolder.cpp"]
    end
    
    subgraph "Helper Utilities"
        SHELP --> DNR["DeviceNameResolver.cpp"]
    end
    
    subgraph "Resources"
        RF --> RC["MainGui.rc"]
        RF --> ICO["*.ico files"]
    end
```

**Sources:** [Scylla/Scylla.vcxproj.filters:22-125](), [Scylla/Scylla.vcxproj:178-211]()

## Build System Configuration

### Compiler and Platform Settings

Scylla uses Visual Studio's MSBuild system with specific configurations optimized for reverse engineering tool development:

| Configuration | Platform Toolset | Runtime Library | Optimization | Debug Info |
|---------------|------------------|-----------------|--------------|------------|
| Debug\|Win32  | v90              | MultiThreadedDebug | Disabled | Full |
| Debug\|x64    | Default          | MultiThreadedDebug | Disabled | Full |
| Release\|Win32| v90              | MultiThreaded | MaxSpeed | None |
| Release\|x64  | Default          | MultiThreaded | MaxSpeed | None |

**Sources:** [Scylla/Scylla.vcxproj:27-50](), [Scylla/Scylla.vcxproj:87-177]()

### Dependency Configuration

The build system is configured with specific include paths and library dependencies:

```mermaid
graph LR
    subgraph "Include Paths"
        WTL["$(SolutionDir)WTL\\Include"]
        TXML["$(SolutionDir)tinyxml"]
        DIST["$(SolutionDir)diStorm\\include"]
    end
    
    subgraph "Library Dependencies"
        DLIB["$(SolutionDir)$(Platform)\\$(Configuration)\\diStorm.lib"]
        TLIB["$(SolutionDir)$(Platform)\\$(Configuration)\\tinyxml.lib"]
    end
    
    subgraph "Manifest Dependencies"
        COMCTL["Microsoft.Windows.Common-Controls v6.0.0.0"]
    end
    
    subgraph "Scylla Build"
        COMP["Compiler"]
        LINK["Linker"]
    end
    
    WTL --> COMP
    TXML --> COMP
    DIST --> COMP
    
    DLIB --> LINK
    TLIB --> LINK
    COMCTL --> LINK
    
    COMP --> LINK
```

**Sources:** [Scylla/Scylla.vcxproj:71-86](), [Scylla/Scylla.vcxproj:94-142]()

### Preprocessor Definitions

The build system uses these key preprocessor definitions:

- **Debug builds**: `WIN32`, `_DEBUG`, `_WINDOWS`
- **Release builds**: `WIN32`, `NDEBUG`, `_WINDOWS`
- **Character set**: Unicode throughout all configurations

**Sources:** [Scylla/Scylla.vcxproj:93-131]()

## Code Organization Patterns

### Component Classification System

Scylla's codebase follows a clear separation of concerns with three main component categories:

```mermaid
graph TB
    subgraph "Application Entry Points"
        MAIN["main.cpp<br/>Application Bootstrap"]
        SCYLLA["Scylla.cpp<br/>Global Orchestrator"]
    end
    
    subgraph "User Interface Layer"
        MAINGUI["MainGui.cpp<br/>Primary Interface"]
        OPTGUI["OptionsGui.cpp<br/>Configuration Dialog"]
        PICKDLL["PickDllGui.cpp<br/>DLL Selection"]
        ABOUT["AboutGui.cpp<br/>Information Dialog"]
        DISASM["DisassemblerGui.cpp<br/>Code Analysis"]
        DUMPMEM["DumpMemoryGui.cpp<br/>Memory Operations"]
        DUMPSEC["DumpSectionGui.cpp<br/>Section Operations"]
        PICKAPI["PickApiGui.cpp<br/>API Selection"]
        DONATE["DonateGui.cpp<br/>Support Dialog"]
    end
    
    subgraph "Core Analysis Engine"
        PROCHELP["ProcessAccessHelp.cpp<br/>Memory & Process Access"]
        APIREADER["ApiReader.cpp<br/>API Resolution"]
        IATSEARCH["IATSearch.cpp<br/>IAT Discovery"]
        IATREF["IATReferenceScan.cpp<br/>Reference Analysis"]
        PEPARSER["PeParser.cpp<br/>PE File Parsing"]
        IMPORTREB["ImportRebuilder.cpp<br/>IAT Reconstruction"]
        PROCLIST["ProcessLister.cpp<br/>Process Enumeration"]
    end
    
    subgraph "Plugin and Extension System"
        PLUGLOAD["PluginLoader.cpp<br/>Plugin Discovery"]
        DLLINJ["DllInjection.cpp<br/>Injection Core"]
        DLLINJPLUG["DllInjectionPlugin.cpp<br/>Plugin Execution"]
    end
    
    subgraph "Data Management"
        IMPHANDLE["ImportsHandling.cpp<br/>Import Tree Management"]
        TREEEXP["TreeImportExport.cpp<br/>XML Serialization"]
        CONFHOLD["ConfigurationHolder.cpp<br/>Settings Management"]
        CONFIG["Configuration.cpp<br/>Config Structures"]
    end
    
    subgraph "Utility Services"
        LOGGER["Logger.cpp<br/>Logging System"]
        DEVNAME["DeviceNameResolver.cpp<br/>Device Path Resolution"]
        STRCONV["StringConversion.cpp<br/>String Utilities"]
        NATIVEAPI["NativeWinApi.cpp<br/>Native API Wrappers"]
        SYSINFO["SystemInformation.cpp<br/>System Detection"]
        ARCH["Architecture.cpp<br/>Architecture Handling"]
        FUNCEXP["FunctionExport.cpp<br/>DLL Export Interface"]
    end
    
    MAIN --> SCYLLA
    SCYLLA --> MAINGUI
    MAINGUI --> PROCHELP
    MAINGUI --> IMPHANDLE
    PROCHELP --> APIREADER
    IMPHANDLE --> TREEEXP
```

**Sources:** [Scylla/Scylla.vcxproj.filters:30-125](), [Scylla/Scylla.vcxproj:178-211]()

### Header File Organization

The header files mirror the source file organization and follow consistent naming conventions:

| Component Category | Header Pattern | Example Headers |
|-------------------|----------------|-----------------|
| GUI Components | `*Gui.h` | `MainGui.h`, `OptionsGui.h`, `PickDllGui.h` |
| Core Analysis | Descriptive names | `ProcessAccessHelp.h`, `ApiReader.h`, `IATSearch.h` |
| Data Structures | Structural names | `Thunks.h`, `Configuration.h` |
| Utilities | Helper names | `Logger.h`, `StringConversion.h`, `multitree.h` |
| Third-party | External names | `hexedit.h` |

**Sources:** [Scylla/Scylla.vcxproj:212-248](), [Scylla/Scylla.vcxproj.filters:127-232]()

## Development Entry Points

### Primary Application Flow

For developers new to the codebase, understanding the main execution flow is crucial:

```mermaid
sequenceDiagram
    participant M as "main.cpp"
    participant S as "Scylla class"
    participant MG as "MainGui class"
    participant PAH as "ProcessAccessHelp"
    participant CH as "ConfigurationHolder"
    
    M->>S: initializeScylla()
    S->>CH: loadConfiguration()
    S->>PAH: initialize()
    S->>MG: create window
    MG->>MG: initializeGUI()
    MG->>PAH: setupProcessAccess()
    
    Note over M,CH: Application ready for user interaction
    
    MG->>PAH: attachToProcess()
    PAH->>MG: processAttached()
    MG->>S: beginAnalysis()
```

**Sources:** Based on class relationships documented in architectural diagrams

### Key Extension Points

Developers looking to extend Scylla functionality should focus on these key interfaces:

| Extension Area | Primary Classes | Entry Methods |
|----------------|-----------------|---------------|
| New GUI Dialogs | Inherit from WTL dialog classes | `DoModal()`, message handlers |
| Process Analysis | `ProcessAccessHelp`, `ApiReader` | `readMemory()`, `resolveApi()` |
| Import Processing | `ImportsHandling`, `ImportRebuilder` | `addImport()`, `rebuildImportTable()` |
| Plugin Development | `PluginLoader`, `DllInjectionPlugin` | `loadPlugin()`, `executePlugin()` |
| File Format Support | `PeParser` | `parseHeaders()`, `dumpProcess()` |

**Sources:** [Scylla/Scylla.vcxproj:178-211]()

## Development Workflow

### Build Process

The recommended build workflow follows this sequence:

1. **Clean Solution**: Remove all intermediate files
2. **Build Dependencies**: Ensure `tinyxml` and `diStorm` build successfully
3. **Build Main Project**: Compile Scylla with dependency libraries
4. **Verify Output**: Check for proper executable generation and manifest embedding

The build system generates these key outputs:

| Configuration | Output Location | Additional Files |
|---------------|-----------------|------------------|
| Debug\|Win32 | `Win32\Debug\Scylla.exe` | `.map`, `.pdb` files |
| Release\|Win32 | `Win32\Release\Scylla.exe` | `.map` file only |
| Debug\|x64 | `x64\Debug\Scylla.exe` | `.map`, `.pdb` files |
| Release\|x64 | `x64\Release\Scylla.exe` | `.map` file only |

**Sources:** [Scylla/Scylla.vcxproj:67-86](), [Scylla/Scylla.vcxproj:101-175]()

### Code Style and Conventions

Based on the existing codebase structure, developers should follow these patterns:

- **File naming**: Pascal case for classes (`MainGui.cpp`), descriptive names for utilities
- **Class organization**: Separate header and implementation files consistently
- **Resource management**: Use RAII patterns, especially for process handles and memory
- **Error handling**: Leverage the `Logger` class for consistent error reporting
- **Configuration**: Use `ConfigurationHolder` for persistent settings

**Sources:** [Scylla/Scylla.vcxproj.filters:1-252]()