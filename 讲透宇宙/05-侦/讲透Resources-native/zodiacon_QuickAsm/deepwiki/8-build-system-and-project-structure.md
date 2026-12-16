<!-- source: DeepWiki mcp.deepwiki.com · repo zodiacon/QuickAsm · page 8 Build System and Project Structure · fetched 2026-11-16 -->

# Build System and Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [QuickAsm/QuickAsm.vcxproj](QuickAsm/QuickAsm.vcxproj)
- [QuickAsm/QuickAsm.vcxproj.filters](QuickAsm/QuickAsm.vcxproj.filters)

</details>



This document explains the Visual Studio-based build system, project configurations, dependency management, and source code organization for QuickAsm. It covers the MSBuild project structure, vcpkg integration, and compilation settings that enable QuickAsm to function as a comprehensive x86/x64 assembly development environment.

For information about the individual code components and their relationships, see [Architecture Overview](#3). For details about the HexView library build process, see [HexView Library](#8.1).

## Build System Overview

QuickAsm uses Microsoft Visual Studio 2022 with the v143 platform toolset and MSBuild as its primary build system. The solution consists of a main application project and a supporting static library project, with external dependencies managed through vcpkg.

```mermaid
graph TB
    subgraph "QuickAsm Solution"
        MainProj["QuickAsm.vcxproj<br/>Main Application<br/>ConfigurationType: Application"]
        HexViewProj["HexView.vcxproj<br/>Static Library<br/>ConfigurationType: StaticLibrary"]
    end
    
    subgraph "External Dependencies"
        vcpkg["vcpkg Package Manager"]
        wxWidgets["wxWidgets GUI Framework"]
        Keystone["Keystone Assembler Engine"]
        Capstone["Capstone Disassembler Engine"] 
        Unicorn["Unicorn Emulation Engine"]
    end
    
    subgraph "Build Configurations"
        DebugWin32["Debug|Win32"]
        ReleaseWin32["Release|Win32"]
        DebugX64["Debug|x64"]
        ReleaseX64["Release|x64"]
    end
    
    MainProj --> HexViewProj
    MainProj --> vcpkg
    vcpkg --> wxWidgets
    vcpkg --> Keystone
    vcpkg --> Capstone
    vcpkg --> Unicorn
    
    MainProj --> DebugWin32
    MainProj --> ReleaseWin32
    MainProj --> DebugX64
    MainProj --> ReleaseX64
```

Sources: [QuickAsm/QuickAsm.vcxproj:1-262]()

## Project Configurations

The build system supports four target configurations, each with specific compiler and linker settings optimized for different deployment scenarios.

| Configuration | Platform | Runtime Library | Optimizations | Debug Info | Primary Use Case |
|---------------|----------|-----------------|---------------|------------|------------------|
| Debug\|Win32 | Win32 | MultiThreadedDebug | Disabled | Full | 32-bit development |
| Release\|Win32 | Win32 | MultiThreaded | Enabled | Optimized | 32-bit deployment |
| Debug\|x64 | x64 | MultiThreadedDebug | Disabled | Full | 64-bit development |
| Release\|x64 | x64 | MultiThreaded | Enabled | Optimized | 64-bit deployment |

### Compiler Settings

All configurations use the following common settings:
- **Language Standard**: C++20 (`stdcpp20`)
- **Platform Toolset**: Visual Studio 2022 (v143)
- **Character Set**: Unicode
- **Precompiled Headers**: Enabled with `pch.h`
- **Conformance Mode**: Enabled
- **Warning Level**: Level 3

```mermaid
graph LR
    subgraph "Compilation Pipeline"
        SourceFiles["Source Files<br/>(.cpp, .c)"]
        PCH["pch.h<br/>Precompiled Header"]
        Compiler["MSVC Compiler<br/>C++20 Standard"]
        ObjectFiles["Object Files<br/>(.obj)"]
    end
    
    subgraph "Configuration-Specific Settings"
        DebugSettings["Debug Configurations<br/>SDLCheck: true<br/>RuntimeLibrary: MultiThreadedDebug<br/>Optimizations: Disabled"]
        ReleaseSettings["Release Configurations<br/>WholeProgramOptimization: true<br/>FunctionLevelLinking: true<br/>IntrinsicFunctions: true"]
    end
    
    SourceFiles --> PCH
    PCH --> Compiler
    Compiler --> ObjectFiles
    
    Compiler --> DebugSettings
    Compiler --> ReleaseSettings
```

Sources: [QuickAsm/QuickAsm.vcxproj:88-172]()

## Dependency Management with vcpkg

QuickAsm uses vcpkg for managing external C++ libraries, with static linking configuration to simplify deployment.

### vcpkg Configuration

The project configures vcpkg with static linking for all platforms:

```mermaid
graph TB
    subgraph "vcpkg Configuration"
        VcpkgProps["vcpkg Properties<br/>VcpkgUseStatic: true<br/>VcpkgUseMD: false (Debug)<br/>VcpkgUseMD: default (Release)"]
    end
    
    subgraph "Managed Dependencies"
        wxWidgetsLib["wxWidgets<br/>Cross-platform GUI Toolkit"]
        KeystoneLib["Keystone Engine<br/>Lightweight Multi-arch Assembler"]
        CapstoneLib["Capstone Engine<br/>Multi-arch Disassembler"]
        UnicornLib["Unicorn Engine<br/>Lightweight CPU Emulator"]
    end
    
    subgraph "Additional System Libraries"
        comctl32["comctl32.lib<br/>Windows Common Controls"]
        Rpcrt4["Rpcrt4.lib<br/>RPC Runtime"]
    end
    
    VcpkgProps --> wxWidgetsLib
    VcpkgProps --> KeystoneLib
    VcpkgProps --> CapstoneLib  
    VcpkgProps --> UnicornLib
    
    wxWidgetsLib --> comctl32
    wxWidgetsLib --> Rpcrt4
```

### Library Integration

The build system automatically handles library linking through vcpkg's integration, with additional manual dependencies specified in the linker settings.

Sources: [QuickAsm/QuickAsm.vcxproj:73-87](), [QuickAsm/QuickAsm.vcxproj:139-167]()

## Source Code Organization

The project source code is organized into logical functional groups using Visual Studio filters, providing clear separation of concerns across the assembly development pipeline.

### File Structure by Category

```mermaid
graph TB
    subgraph "Project Root"
        ProjectFiles["QuickAsm.vcxproj<br/>QuickAsm.vcxproj.filters<br/>QuickAsm.rc"]
    end
    
    subgraph "Core Application"
        AppFiles["App.h / App.cpp<br/>MainFrame.h / MainFrame.cpp<br/>pch.h / pch.cpp"]
    end
    
    subgraph "Assembly Pipeline"
        AssemblerFiles["AssemblerBase.h/cpp<br/>KeystoneAssembler.h/cpp<br/>NasmAssembler.h/cpp"]
        DisassemblerFiles["CapstoneEngine.h/cpp"]
        EmulatorFiles["UnicornEngine.h/cpp"]
    end
    
    subgraph "UI Components"
        ControlFiles["AssemblyEditCtrl.h/cpp<br/>wxHexView.h/cpp<br/>HexViewPanel.h/cpp"]
    end
    
    subgraph "Supporting Systems"
        HelperFiles["Helpers.h/cpp<br/>RegisterInfo.h/cpp<br/>LocalArtProvider.h/cpp"]
        CommonFiles["../common/Trace.c"]
    end
    
    subgraph "Resources"
        ResourceFiles["resource.h<br/>targetver.h<br/>App.ico<br/>Icons/*.ico"]
    end
    
    ProjectFiles --> AppFiles
    AppFiles --> AssemblerFiles
    AppFiles --> DisassemblerFiles
    AppFiles --> EmulatorFiles
    AppFiles --> ControlFiles
    AppFiles --> HelperFiles
    AppFiles --> CommonFiles
    AppFiles --> ResourceFiles
```

### Logical Filter Organization

The project uses Visual Studio filters to organize files by functionality rather than physical directory structure:

| Filter | Purpose | Key Files |
|--------|---------|-----------|
| **Assemblers** | Assembly code generation | `AssemblerBase`, `KeystoneAssembler`, `NasmAssembler` |
| **Disassemblers** | Machine code analysis | `CapstoneEngine` |
| **Emulators** | CPU execution simulation | `UnicornEngine` |
| **Controls** | Custom UI components | `wxHexView` |
| **Helpers** | Utility and support code | `Helpers`, `RegisterInfo`, `LocalArtProvider` |
| **Resource Files** | Visual and metadata resources | Icons, resource definitions |

Sources: [QuickAsm/QuickAsm.vcxproj.filters:1-231]()

## Build Dependencies and Linking

The build process involves multiple stages of dependency resolution, from project references to external library linking.

### Project Reference Structure

```mermaid
graph TB
    subgraph "Build Order Resolution"
        HexViewBuild["1. HexView.vcxproj<br/>Static Library Build<br/>Win32 API Integration"]
        MainAppBuild["2. QuickAsm.vcxproj<br/>Main Application Build<br/>Links HexView.lib"]
    end
    
    subgraph "External Library Resolution"
        vcpkgResolve["vcpkg Dependency Resolution<br/>Static Library Variants"]
        SystemLibs["System Libraries<br/>comctl32.lib, Rpcrt4.lib"]
    end
    
    subgraph "Resource Compilation"
        ResourceComp["Resource Compilation<br/>QuickAsm.rc → .res<br/>Icon Embedding"]
    end
    
    HexViewBuild --> MainAppBuild
    vcpkgResolve --> MainAppBuild
    SystemLibs --> MainAppBuild
    ResourceComp --> MainAppBuild
```

### Precompiled Header Strategy

The build system uses `pch.h` as a precompiled header to improve compilation performance:

- **Creation**: `pch.cpp` creates the precompiled header
- **Usage**: All source files use the precompiled header except external files
- **Exception**: `../common/Trace.c` explicitly disables precompiled headers

Sources: [QuickAsm/QuickAsm.vcxproj:207-211](), [QuickAsm/QuickAsm.vcxproj:192-196]()

## Resource Management

QuickAsm includes extensive visual resources organized into a structured icon system for the user interface.

### Icon Asset Organization

The application includes 25+ icon files organized by functionality:

| Category | Icons | Purpose |
|----------|-------|---------|
| **Architecture** | `8.ico`, `16bit.ico`, `32bit.ico`, `64bit.ico` | CPU architecture indicators |
| **Development** | `asm.ico`, `build.ico`, `binary.ico` | Assembly development workflow |
| **Editing** | `copy.ico`, `cut.ico`, `paste.ico`, `undo.ico`, `redo.ico` | Text editing operations |
| **Debugging** | `breakpoint.ico`, `run.ico`, `stepinto.ico`, `stepover.ico`, `stepout.ico`, `stop.ico` | Debug execution control |
| **Data View** | `Memory.ico`, `registers.ico`, `number-1.ico` through `number-8.ico` | Data representation |

### Resource Compilation Process

```mermaid
graph LR
    subgraph "Resource Pipeline"
        IconFiles["Icon Files<br/>(.ico format)<br/>25+ application icons"]
        ResourceScript["QuickAsm.rc<br/>Resource Script<br/>Icon ID mappings"]
        ResourceCompiler["Resource Compiler<br/>rc.exe"]
        ResourceObject["QuickAsm.res<br/>Compiled Resources"]
        FinalBinary["QuickAsm.exe<br/>Embedded Resources"]
    end
    
    IconFiles --> ResourceScript
    ResourceScript --> ResourceCompiler
    ResourceCompiler --> ResourceObject
    ResourceObject --> FinalBinary
```

The resource compiler uses `$(WXWIN)\include` as an additional include directory for wxWidgets resource integration.

Sources: [QuickAsm/QuickAsm.vcxproj:218-253](), [QuickAsm/QuickAsm.vcxproj:141-171]()

---

