<!-- source: DeepWiki mcp.deepwiki.com · repo x64dbg/TitanEngine · page 7 Build System and Configuration · fetched 2026-11-16 -->

# Build System and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [TitanEngine/LzmaDec.h](TitanEngine/LzmaDec.h)
- [TitanEngine/LzmaTypes.h](TitanEngine/LzmaTypes.h)
- [TitanEngine/TitanEngine.cbp](TitanEngine/TitanEngine.cbp)
- [TitanEngine/distorm.h](TitanEngine/distorm.h)
- [TitanEngine/distorm_x86.lib](TitanEngine/distorm_x86.lib)

</details>



This document covers the build system configuration, dependencies, and development environment setup for TitanEngine. It focuses on the Code::Blocks project configuration, external library integration, and compilation settings required to build the TitanEngine DLL.

For information about the core DLL initialization and architecture, see [DLL Structure and Initialization](#2.1). For details about external library integration and usage, see [Dependencies and External Libraries](#7.2).

## Build System Overview

TitanEngine uses Code::Blocks as its primary build system, configured through the `TitanEngine.cbp` project file. The build system supports dual-architecture compilation targeting both x32 and x64 platforms using Microsoft Visual C++ compilers.

### Code::Blocks Project Configuration

The main project file defines two build targets with architecture-specific settings:

```mermaid
graph TB
    subgraph "TitanEngine.cbp"
        ProjectFile["TitanEngine Project File"]
        
        subgraph "Build Targets"
            X32["x32 Target<br/>Output: ../Release/x32/TitanEngine.dll"]
            X64["x64 Target<br/>Output: ../Release/x64/TitanEngine.dll"]
        end
        
        subgraph "Compiler Settings"
            MSVC10["msvc10<br/>(x32 builds)"]
            MSVC2010X64["microsoft_visual_c_2010_x64<br/>(x64 builds)"]
        end
        
        subgraph "Preprocessor Definitions"
            WIN32["/DWIN32"]
            NDEBUG["/DNDEBUG"] 
            WINDOWS["/D_WINDOWS"]
            USRDLL["/D_USRDLL"]
            EXPORTS["/DUNPACKERENGINE_EXPORTS"]
        end
    end
    
    ProjectFile --> X32
    ProjectFile --> X64
    X32 --> MSVC10
    X64 --> MSVC2010X64
    X32 --> WIN32
    X32 --> NDEBUG
    X32 --> WINDOWS
    X32 --> USRDLL
    X32 --> EXPORTS
    X64 --> WIN32
    X64 --> NDEBUG
    X64 --> WINDOWS
    X64 --> USRDLL
    X64 --> EXPORTS
```

**Sources:** [TitanEngine/TitanEngine.cbp:1-158]()

### Build Target Configuration

Each build target generates a DLL with import library and definition file:

| Target | Output Path | Object Directory | Compiler | Type |
|--------|-------------|------------------|----------|------|
| x32 | `../Release/x32/TitanEngine.dll` | `obj/x32` | `msvc10` | DLL (type 3) |
| x64 | `../Release/x64/TitanEngine.dll` | `obj/x64` | `microsoft_visual_c_2010_x64` | DLL (type 3) |

Both targets automatically generate:
- Import library (`.a` file)
- Definition file (`.def` file) 
- Static library (enabled via `createStaticLib="1"`)

**Sources:** [TitanEngine/TitanEngine.cbp:9-51]()

## External Dependencies and Linking

TitanEngine integrates several external libraries through static linking during compilation:

```mermaid
graph LR
    subgraph "TitanEngine Build"
        TitanEngineDLL["TitanEngine.dll"]
    end
    
    subgraph "External Libraries"
        ScyllaX86["scylla_wrapper_x86.lib"]
        ScyllaX64["scylla_wrapper_x64.lib"]
        DistormX86["distorm_x86.lib"]
        DistormX64["distorm_x64.lib"]
        Imagehlp["Imagehlp.lib"]
        Psapi["psapi.lib"]
    end
    
    subgraph "System Libraries"
        User32["user32"]
        Advapi32["advapi32"]
        Comdlg32["comdlg32"]
        Shell32["shell32"]
    end
    
    subgraph "Architecture-Specific Linking"
        X32Build["x32 Target"]
        X64Build["x64 Target"]
    end
    
    X32Build --> ScyllaX86
    X32Build --> DistormX86
    X64Build --> ScyllaX64
    X64Build --> DistormX64
    
    TitanEngineDLL --> Imagehlp
    TitanEngineDLL --> Psapi
    TitanEngineDLL --> User32
    TitanEngineDLL --> Advapi32
    TitanEngineDLL --> Comdlg32
    TitanEngineDLL --> Shell32
```

### Architecture-Specific Dependencies

The x32 target links against:
- `scylla_wrapper_x86.lib` - Import reconstruction functionality
- `distorm_x86.lib` - x86 disassembly engine

The x64 target links against:
- `scylla_wrapper_x64.lib` - Import reconstruction functionality  
- `distorm_x64.lib` - x64 disassembly engine

**Sources:** [TitanEngine/TitanEngine.cbp:25-49]()

### System Library Dependencies

Both targets link against standard Windows system libraries:
- `Imagehlp.lib` - PE file manipulation
- `psapi.lib` - Process status API
- `user32` - Windows user interface
- `advapi32` - Advanced Windows API
- `comdlg32` - Common dialogs
- `shell32` - Shell functionality

**Sources:** [TitanEngine/TitanEngine.cbp:53-58]()

## Source File Organization

The project includes extensive source file organization across multiple functional modules:

```mermaid
graph TB
    subgraph "Core Files"
        TitanEngineMain["TitanEngine.cpp"]
        StdAfx["stdafx.cpp"]
        ResourceFile["TitanEngine.rc"]
    end
    
    subgraph "Global Modules"
        GlobalEngine["Global.Engine.cpp"]
        GlobalBreakpoints["Global.Breakpoints.cpp"]
        GlobalDebugger["Global.Debugger.cpp"]
        GlobalGarbage["Global.Garbage.cpp"]
        GlobalHelper["Global.Helper.cpp"]
        GlobalInjector["Global.Injector.cpp"]
        GlobalLibrarian["Global.Librarian.cpp"]
        GlobalMapping["Global.Mapping.cpp"]
        GlobalRealigner["Global.Realigner.cpp"]
        GlobalThreader["Global.Threader.cpp"]
    end
    
    subgraph "TitanEngine Modules"
        EngineBreakpoints["TitanEngine.Breakpoints.cpp"]
        EngineDebugger["TitanEngine.Debugger.cpp"]
        EngineDisassembler["TitanEngine.Disassembler.cpp"]
        EngineDumper["TitanEngine.Dumper.cpp"]
        EngineImporter["TitanEngine.Importer.cpp"]
        EngineStatic["TitanEngine.Static.cpp"]
    end
    
    subgraph "External Libraries"
        LzmaDec["LzmaDec.cpp"]
        LzmaTypes["LzmaTypes.h"]
        Distorm["distorm.h"]
        ScyllaWrapper["scylla_wrapper.h"]
    end
```

**Sources:** [TitanEngine/TitanEngine.cbp:59-151]()

## Integrated Libraries

### diStorm3 Disassembly Engine

TitanEngine integrates diStorm3 for instruction disassembly with 64-bit offset support:

```cpp
// From distorm.h
#define SUPPORT_64BIT_OFFSET
typedef unsigned __int64 OFFSET_INTEGER;

// Decode modes supported
typedef enum {
    Decode16Bits = 0, 
    Decode32Bits = 1, 
    Decode64Bits = 2
} _DecodeType;
```

The library provides both text formatting and raw instruction decomposition through functions like `distorm_decode64` and `distorm_decompose64`.

**Sources:** [TitanEngine/distorm.h:38-41](), [TitanEngine/distorm.h:442-453]()

### LZMA Decompression Support

TitanEngine includes LZMA decompression capabilities through integrated headers:

```cpp
// Core LZMA decoder structure
typedef struct {
    CLzmaProps prop;
    CLzmaProb* probs;
    Byte* dic;
    const Byte* buf;
    UInt32 range, code;
    SizeT dicPos;
    SizeT dicBufSize;
    // ... additional fields
} CLzmaDec;
```

The LZMA integration supports multiple decompression interfaces including dictionary, buffer, and one-call modes.

**Sources:** [TitanEngine/LzmaDec.h:46-65](), [TitanEngine/LzmaTypes.h:109-153]()

## Development Environment Requirements

### Compiler Configuration

The build system requires Microsoft Visual Studio 2010 compilers:
- `msvc10` for x32 builds
- `microsoft_visual_c_2010_x64` for x64 builds

### Preprocessor Definitions

All builds use consistent preprocessor definitions:
- `WIN32` - Windows platform targeting
- `NDEBUG` - Release configuration 
- `_WINDOWS` - Windows subsystem
- `_USRDLL` - User DLL export specification
- `DUNPACKERENGINE_EXPORTS` - Engine export definitions

**Sources:** [TitanEngine/TitanEngine.cbp:17-22](), [TitanEngine/TitanEngine.cbp:38-44]()

### Build Output Structure

The build system organizes outputs into architecture-specific directories:

```
Release/
├── x32/
│   ├── TitanEngine.dll
│   ├── TitanEngine.a      (import library)
│   └── TitanEngine.def    (definition file)
└── x64/
    ├── TitanEngine.dll
    ├── TitanEngine.a      (import library)
    └── TitanEngine.def    (definition file)
```

Object files are separated into `obj/x32` and `obj/x64` directories to prevent build conflicts between architectures.

**Sources:** [TitanEngine/TitanEngine.cbp:10-11](), [TitanEngine/TitanEngine.cbp:32-33]()

---

