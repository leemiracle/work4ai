<!-- source: DeepWiki mcp.deepwiki.com · repo REhints/HexRaysCodeXplorer · page 4 Developer Guide · fetched 2026-11-16 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/HexRaysCodeXplorer/Common.h](src/HexRaysCodeXplorer/Common.h)
- [src/HexRaysCodeXplorer/Makefile.osx](src/HexRaysCodeXplorer/Makefile.osx)
- [src/HexRaysCodeXplorer/makefile.lnx](src/HexRaysCodeXplorer/makefile.lnx)
- [src/HexRaysCodeXplorer/makefile.mac](src/HexRaysCodeXplorer/makefile.mac)
- [src/HexRaysCodeXplorer/makefile7.mac](src/HexRaysCodeXplorer/makefile7.mac)

</details>



This document provides essential information for developers who want to understand, modify, or extend the HexRaysCodeXplorer plugin. It covers the development environment setup, core development infrastructure, platform abstraction mechanisms, and build system overview.

For detailed information about specific development topics, see:
- Build system configuration and compilation: [Build System](#4.1)
- Core APIs and class interfaces: [Core Components and APIs](#4.2) 
- Utility functions and platform support: [Utilities and Platform Support](#4.3)
- Adding new features and parsers: [Extending the Plugin](#4.4)

## Development Environment Requirements

The plugin requires a properly configured development environment with access to the IDA Pro SDK and Hex-Rays Decompiler SDK. The codebase supports multiple platforms and architectures through a sophisticated build system.

### Platform Support Matrix

| Platform | Architecture | Compiler | Output Extension |
|----------|-------------|----------|------------------|
| Windows | 32-bit | MSVC | `.dll` |
| Windows | 64-bit | MSVC | `.dll` |
| Linux | 32-bit | GCC | `.so` |
| Linux | 64-bit | GCC | `.so` |
| macOS | 32-bit | Clang | `.pmc` / `.dylib` |
| macOS | 64-bit | Clang | `.pmc64` / `.dylib` |

### Development Environment Architecture

```mermaid
graph TB
    subgraph "Development Environment"
        DevEnv[Developer Workstation]
        IDA_SDK[IDA Pro SDK]
        HEXRAYS_SDK[Hex-Rays Decompiler SDK]
        BuildTools[Platform Build Tools]
    end
    
    subgraph "Platform Abstraction Layer"
        Common["Common.h"]
        Linux["Linux.h"]
        PlatformMacros["Platform Macros"]
    end
    
    subgraph "SDK Integration Layer"
        IDAHeaders["IDA SDK Headers"]
        HexRaysHeaders["Hex-Rays Headers"]
        SDKWrapper["SDK Version Compatibility"]
    end
    
    subgraph "Build System"
        CMake["CMakeLists.txt"]
        LinuxMake["makefile.lnx"]
        MacMake["makefile7.mac"]
        OSXMake["Makefile.osx"]
    end
    
    DevEnv --> IDA_SDK
    DevEnv --> HEXRAYS_SDK
    DevEnv --> BuildTools
    
    IDA_SDK --> Common
    HEXRAYS_SDK --> Common
    
    Common --> IDAHeaders
    Common --> HexRaysHeaders
    Common --> SDKWrapper
    Common --> Linux
    Common --> PlatformMacros
    
    BuildTools --> CMake
    BuildTools --> LinuxMake
    BuildTools --> MacMake
    BuildTools --> OSXMake
```

Sources: [src/HexRaysCodeXplorer/Common.h:1-154](), [src/HexRaysCodeXplorer/makefile.lnx:1-72](), [src/HexRaysCodeXplorer/makefile7.mac:1-53]()

## Platform Abstraction Infrastructure

The plugin uses a comprehensive platform abstraction system centered around `Common.h`, which handles compiler differences, SDK integration, and cross-platform compatibility.

### Platform Detection and Configuration

```mermaid
flowchart TD
    Compile[Compilation Start] --> PlatformCheck{Platform Detection}
    
    PlatformCheck -->|Windows| WinConfig["Windows Configuration"]
    PlatformCheck -->|Linux| LinuxConfig["Linux Configuration"]  
    PlatformCheck -->|macOS| MacConfig["macOS Configuration"]
    
    WinConfig --> WinMacros["__NT__, DLLEXPORT"]
    LinuxConfig --> LinuxMacros["__LINUX__, GCC diagnostics"]
    MacConfig --> MacMacros["__MAC__, Clang diagnostics"]
    
    WinMacros --> SDKIncludes["SDK Header Includes"]
    LinuxMacros --> SDKIncludes
    MacMacros --> SDKIncludes
    
    SDKIncludes --> IDAHeaders["ida.hpp, hexrays.hpp, etc."]
    SDKIncludes --> VersionCheck["SDK Version Compatibility"]
    
    VersionCheck --> TemplateGen["Template Code Generation"]
    TemplateGen --> CompilerWarnings["Warning Suppression"]
    CompilerWarnings --> Build["Plugin Build"]
```

The platform abstraction handles:

- **Compiler-specific warnings**: Lines [src/HexRaysCodeXplorer/Common.h:44-47]() suppress deprecated declaration warnings for GCC
- **DLL export macros**: [src/HexRaysCodeXplorer/Common.h:30-38]() define platform-specific export declarations
- **SDK version compatibility**: [src/HexRaysCodeXplorer/Common.h:100-104]() handle changes between IDA SDK versions
- **Template compatibility**: [src/HexRaysCodeXplorer/Common.h:106-135]() provide version-agnostic API wrappers

Sources: [src/HexRaysCodeXplorer/Common.h:30-135]()

## SDK Integration and Compatibility Layer

The plugin integrates extensively with both the IDA Pro SDK and Hex-Rays Decompiler SDK through a carefully managed header inclusion system.

### SDK Integration Architecture

```mermaid
graph LR
    subgraph "IDA Pro SDK"
        ida_hpp["ida.hpp"]
        idp_hpp["idp.hpp"] 
        kernwin_hpp["kernwin.hpp"]
        graph_hpp["graph.hpp"]
        loader_hpp["loader.hpp"]
        typeinf_hpp["typeinf.hpp"]
    end
    
    subgraph "Hex-Rays SDK"
        hexrays_hpp["hexrays.hpp"]
        ctree["C-tree APIs"]
        microcode["Microcode APIs"]
    end
    
    subgraph "Common.h Integration"
        PragmaSection["Compiler Pragmas"]
        HeaderIncludes["Header Includes"]
        VersionMacros["Version Macros"]
        TemplateWrappers["Template Wrappers"]
    end
    
    subgraph "Plugin Components"
        CodeXplorer["CodeXplorer.cpp"]
        TypeReconstructor["TypeReconstructor"]
        ObjectExplorer["ObjectExplorer"]
        MicrocodeExtractor["MicrocodeExtractor"]
    end
    
    ida_hpp --> HeaderIncludes
    idp_hpp --> HeaderIncludes
    kernwin_hpp --> HeaderIncludes
    graph_hpp --> HeaderIncludes
    loader_hpp --> HeaderIncludes
    typeinf_hpp --> HeaderIncludes
    hexrays_hpp --> HeaderIncludes
    
    PragmaSection --> HeaderIncludes
    HeaderIncludes --> VersionMacros
    VersionMacros --> TemplateWrappers
    
    TemplateWrappers --> CodeXplorer
    TemplateWrappers --> TypeReconstructor
    TemplateWrappers --> ObjectExplorer
    TemplateWrappers --> MicrocodeExtractor
```

Key integration points include:

- **Warning management**: [src/HexRaysCodeXplorer/Common.h:56-69]() and [src/HexRaysCodeXplorer/Common.h:93-98]() handle compiler-specific warnings from IDA SDK
- **Version compatibility**: The `EA_SIZE` macro [src/HexRaysCodeXplorer/Common.h:100-104]() adapts to SDK version changes
- **Template wrappers**: The `print1wrapper` template [src/HexRaysCodeXplorer/Common.h:116-135]() provides compatibility across SDK versions

Sources: [src/HexRaysCodeXplorer/Common.h:56-152]()

## Development Workflow Overview

The development process follows a cross-platform build workflow that accommodates different development environments and target platforms.

### Build Process Flow

```mermaid
flowchart TD
    EnvSetup["Environment Setup"] --> EnvCheck{"Environment Validation"}
    
    EnvCheck -->|Missing SDK| Error["Error: SDK Paths Required"]
    EnvCheck -->|Valid| PlatformSelect{"Platform Selection"}
    
    PlatformSelect -->|Linux| LinuxBuild["Linux Build Process"]
    PlatformSelect -->|macOS| MacBuild["macOS Build Process"] 
    PlatformSelect -->|Windows| WinBuild["Windows Build Process"]
    
    LinuxBuild --> LinuxCompile["g++ with -fPIC -D__LINUX__"]
    MacBuild --> MacCompile["clang++ with -D__MAC__"]
    WinBuild --> WinCompile["MSVC with Windows flags"]
    
    LinuxCompile --> ArchSelect{"Architecture Selection"}
    MacCompile --> ArchSelect
    WinCompile --> ArchSelect
    
    ArchSelect -->|32-bit| Build32["32-bit Build"]
    ArchSelect -->|64-bit| Build64["64-bit Build"]
    
    Build32 --> Link32["Link with -lida"]
    Build64 --> Link64["Link with -lida64"]
    
    Link32 --> Output32["Output Plugin (.so/.pmc/.dll)"]
    Link64 --> Output64["Output Plugin (.so/.pmc64/.dll)"]
    
    Output32 --> Install["Install to IDA plugins/"]
    Output64 --> Install
```

The build system performs several validation steps:

- **Environment validation**: [src/HexRaysCodeXplorer/makefile.lnx:61-71]() checks for required `IDA_SDK`, `IDA_DIR`, and `EA64` variables
- **Architecture selection**: [src/HexRaysCodeXplorer/makefile.lnx:36-45]() conditionally includes 64-bit flags and libraries
- **Compiler configuration**: Platform-specific compiler flags and library linking

Sources: [src/HexRaysCodeXplorer/makefile.lnx:1-72](), [src/HexRaysCodeXplorer/makefile7.mac:1-53](), [src/HexRaysCodeXplorer/Makefile.osx:1-54]()

## Core Source File Organization

The plugin is organized into discrete functional modules, each handling specific aspects of the reverse engineering process.

### Source File Dependencies

```mermaid
graph TD
    subgraph "Core Plugin Files"
        CodeXplorer["CodeXplorer.cpp"]
        Common["Common.h"]
    end
    
    subgraph "Analysis Engines"
        TypeReconstructor["TypeReconstructor.cpp"]
        ObjectExplorer["ObjectExplorer.cpp"]
        MicrocodeExtractor["MicrocodeExtractor.cpp"]
        CtreeExtractor["CtreeExtractor.cpp"]
    end
    
    subgraph "Format Parsers"
        GCCObjectFormatParser["GCCObjectFormatParser.cpp"]
        MSVCObjectFormatParser["MSVCObjectFormatParser.cpp"]
        IObjectFormatParser["IObjectFormatParser.cpp"]
        GCCTypeInfo["GCCTypeInfo.cpp"]
        GCCVtableInfo["GCCVtableInfo.cpp"]
    end
    
    subgraph "Visualization"
        CtreeGraphBuilder["CtreeGraphBuilder.cpp"]
    end
    
    subgraph "Support Infrastructure"
        TypeExtractor["TypeExtractor.cpp"]
        ReconstructableType["ReconstructableType.cpp"]
        ReconstructedPlace["reconstructed_place_t.cpp"]
        Utility["Utility.cpp"]
        Debug["Debug.cpp"]
    end
    
    Common --> CodeXplorer
    Common --> TypeReconstructor
    Common --> ObjectExplorer
    Common --> MicrocodeExtractor
    Common --> CtreeExtractor
    Common --> GCCObjectFormatParser
    Common --> MSVCObjectFormatParser
    
    CodeXplorer --> TypeReconstructor
    CodeXplorer --> ObjectExplorer
    CodeXplorer --> MicrocodeExtractor
    CodeXplorer --> CtreeExtractor
    
    ObjectExplorer --> GCCObjectFormatParser
    ObjectExplorer --> MSVCObjectFormatParser
    ObjectExplorer --> IObjectFormatParser
    
    GCCObjectFormatParser --> GCCTypeInfo
    GCCObjectFormatParser --> GCCVtableInfo
    
    CtreeExtractor --> CtreeGraphBuilder
    
    TypeReconstructor --> TypeExtractor
    TypeReconstructor --> ReconstructableType
    
    ObjectExplorer --> ReconstructedPlace
    
    CodeXplorer --> Utility
    CodeXplorer --> Debug
```

Each source file serves a specific purpose:

- **CodeXplorer.cpp**: Main plugin entry point and IDA integration
- **Analysis engines**: Core functionality for type reconstruction, object analysis, and code analysis
- **Format parsers**: Handle compiler-specific RTTI and object format parsing
- **Support infrastructure**: Utility functions, debugging, and data structures

Sources: [src/HexRaysCodeXplorer/makefile.lnx:14-29](), [src/HexRaysCodeXplorer/makefile7.mac:9-24]()

## Development Best Practices

When developing with HexRaysCodeXplorer, several key principles should be followed:

### Code Organization Principles

1. **Platform abstraction**: All platform-specific code should go through the abstraction layer in `Common.h`
2. **SDK compatibility**: Use the template wrappers for cross-version compatibility
3. **Modular design**: Keep analysis engines, parsers, and UI components separate
4. **Error handling**: Leverage the Debug infrastructure for consistent error reporting

### Environment Variables Required

| Variable | Purpose | Example |
|----------|---------|---------|
| `IDA_SDK` | Path to IDA Pro SDK | `/opt/ida-sdk` |
| `IDA_DIR` | Path to IDA Pro installation | `/opt/ida-pro` |
| `EA64` | Architecture selection (Linux) | `0` for 32-bit, `1` for 64-bit |

The build system enforces these requirements through validation checks in each makefile.

Sources: [src/HexRaysCodeXplorer/makefile.lnx:62-70](), [src/HexRaysCodeXplorer/makefile7.mac:44-50]()

---

