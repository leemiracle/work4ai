<!-- source: DeepWiki mcp.deepwiki.com · repo cseagle/blc · page 4 Development · fetched 2026-11-16 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [action.cc](action.cc)
- [address.hh](address.hh)
- [blc.vcxproj](blc.vcxproj)
- [blc.vcxproj.filters](blc.vcxproj.filters)
- [cast.cc](cast.cc)
- [xml_tree.cc](xml_tree.cc)

</details>



This section provides information for developers who want to build, modify, or extend the blc plugin. It covers building the plugin from source code, understanding the binary distribution system, and setting up a development environment for different platforms and IDA Pro versions.

For information about the plugin's core architecture and how components work together, see [Core Architecture](#3). For details about integrating with Ghidra's libraries and systems, see [Technical Reference](#5).

## Build System Overview

The blc plugin uses a multi-platform build system supporting both Unix-style Makefiles and Visual Studio projects. The build process compiles the plugin into platform-specific dynamic libraries that integrate with different versions of IDA Pro.

```mermaid
graph TB
    subgraph "Source Files"
        SRC["C++ Source Files<br/>plugin.cc, run.cc, ast.cc<br/>xml_tree.cc, action.cc, cast.cc"]
        HDR["Header Files<br/>*.hh includes"]
    end
    
    subgraph "Build Systems"
        MAKE["Makefile<br/>Unix/Linux/macOS"]
        VCPROJ["blc.vcxproj<br/>Windows Visual Studio"]
    end
    
    subgraph "Dependencies"
        IDASDK["IDA SDK<br/>Headers & Libraries"]
        GHIDRALIB["Ghidra Libraries<br/>Embedded Components"]
    end
    
    subgraph "Output Binaries"
        WINBINS["Windows DLLs<br/>blc.dll, blc64.dll"]
        MACBINS["macOS Libraries<br/>blc.dylib, blc64.dylib"]
        LINUXBINS["Linux Libraries<br/>blc.so, blc64.so"]
    end
    
    SRC --> MAKE
    SRC --> VCPROJ
    HDR --> MAKE
    HDR --> VCPROJ
    
    IDASDK --> MAKE
    IDASDK --> VCPROJ
    GHIDRALIB --> MAKE
    GHIDRALIB --> VCPROJ
    
    MAKE --> MACBINS
    MAKE --> LINUXBINS
    VCPROJ --> WINBINS
```

Sources: [Makefile:1-156](), [blc.vcxproj:1-340]()

## Platform Detection and Configuration

The build system automatically detects the target platform and IDA Pro version, then configures appropriate compiler flags and library paths:

```mermaid
graph LR
    subgraph "Platform Detection"
        PLATFORM["PLATFORM=$(shell uname)"]
        SDKVER["SDKVER Detection<br/>from directory path"]
        IDAVER["IDAVER Parsing<br/>from SDK version"]
    end
    
    subgraph "Configuration Variables"
        LINUX_CFG["Linux Config<br/>PLATFORM_CFLAGS=-D__LINUX__<br/>PLUGIN_EXT=.so/.plx"]
        DARWIN_CFG["macOS Config<br/>PLATFORM_CFLAGS=-D__MAC__<br/>PLUGIN_EXT=.dylib/.pmc"]
        WIN_CFG["Windows Config<br/>Via vcxproj<br/>PLUGIN_EXT=.dll"]
    end
    
    subgraph "Build Outputs"
        BINS32["32-bit Binaries"]
        BINS64["64-bit Binaries"]
    end
    
    PLATFORM --> LINUX_CFG
    PLATFORM --> DARWIN_CFG
    SDKVER --> LINUX_CFG
    SDKVER --> DARWIN_CFG
    IDAVER --> WIN_CFG
    
    LINUX_CFG --> BINS32
    LINUX_CFG --> BINS64
    DARWIN_CFG --> BINS32
    DARWIN_CFG --> BINS64
    WIN_CFG --> BINS32
    WIN_CFG --> BINS64
```

The Makefile uses shell commands to detect the IDA SDK version and configure build parameters accordingly. Key detection logic includes:

- `SDKVER` extraction from directory path using `grep -o -E "idasdk[_a-z]*[0-9]{2,3}"`
- `IDAVER` parsing to determine major version for compatibility
- Platform-specific file extensions and compiler flags

Sources: [Makefile:4-10](), [Makefile:12-57]()

## Source File Organization

The build system compiles a comprehensive set of source files representing the full Ghidra decompiler integration:

| Component Category | Key Files | Purpose |
|-------------------|-----------|---------|
| Plugin Interface | `plugin.cc`, `run.cc` | IDA Pro integration layer |
| Core Decompiler | `action.cc`, `funcdata.cc`, `architecture.cc` | Ghidra decompiler engine |
| AST Processing | `ast.cc`, `xml_tree.cc` | Syntax tree generation and XML handling |
| Address Management | `address.cc`, `space.cc` | Memory address abstraction |
| Type System | `cast.cc`, `type.cc`, `typeop.cc` | Data type management and casting |
| SLEIGH Translation | `sleigh.cc`, `sleighbase.cc`, `translate.cc` | Instruction semantics |

The complete source list is defined in the Makefile `SRCS` variable, containing 93 C++ source files that comprise the entire decompiler system.

Sources: [Makefile:75-93](), [blc.vcxproj:152-242]()

# Building from Source

## Prerequisites

### IDA SDK Setup

The build system requires the IDA SDK to be properly installed and configured:

- Set `IDA_SDK` variable to point to your SDK directory (defaults to `../../`)
- Ensure IDA SDK version matches your target IDA Pro installation
- The SDK path should contain the standard IDA SDK structure with `include/` and library directories

### Compiler Requirements

| Platform | Compiler | Flags |
|----------|----------|-------|
| Linux/macOS | g++ | `-std=c++11 -Wextra -Os -fPIC` |
| Windows | Visual Studio | C++11 support, Multi-threaded runtime |

Sources: [Makefile:1-2](), [Makefile:67](), [blc.vcxproj:67-82]()

## Unix/Linux/macOS Build Process

### Basic Build Commands

```bash
# Build for current platform
make

# Build with specific IDA SDK path
IDA_SDK=/path/to/idasdk make

# Install to IDA plugins directory
make install

# Clean build artifacts
make clean
```

### Architecture-Specific Builds

The Makefile automatically detects and builds appropriate architectures:

```mermaid
graph TB
    subgraph "Build Detection"
        DETECT_IDA["Detect IDA Installation<br/>Linux: /opt/ida-$(IDAVER)<br/>macOS: /Applications/IDA Pro"]
        DETECT_64["Check for 64-bit Support<br/>HAVE_IDA64 detection"]
    end
    
    subgraph "Build Targets"
        BUILD_32["32-bit Build<br/>OBJDIR32/BINARY32"]
        BUILD_64["64-bit Build<br/>OBJDIR64/BINARY64"]
    end
    
    subgraph "Output Files"
        OUT_32["blc.so/blc.dylib"]
        OUT_64["blc64.so/blc64.dylib"]
    end
    
    DETECT_IDA --> BUILD_32
    DETECT_64 --> BUILD_64
    BUILD_32 --> OUT_32
    BUILD_64 --> OUT_64
```

Sources: [Makefile:17-23](), [Makefile:36-57](), [Makefile:101-119]()

### Installation Process

The `make install` target performs automated installation:

1. Copies plugin binaries to IDA plugins directory
2. Extracts SLEIGH specification files from `blc_sleigh_files.tgz`
3. Places files in appropriate IDA Pro installation location

Sources: [Makefile:121-125]()

## Windows Build Process

### Visual Studio Configuration

The Visual Studio project (`blc.vcxproj`) defines two main configurations:

| Configuration | Target | Output | Preprocessor Defines |
|---------------|--------|--------|---------------------|
| Release | 32-bit | `blc.dll` | `__X64__`, `__NT__`, `__IDP__` |
| Release64 | 64-bit | `blc64.dll` | `__EA64__`, `__X64__`, `__NT__`, `__IDP__` |

### Build Dependencies

Windows builds link against:
- `ida.lib` - IDA Pro SDK library
- `zlib.lib` - Compression library 
- Static runtime libraries (`MultiThreaded`)

### Library Search Paths

The project configures different library paths for 32-bit and 64-bit builds:
- 32-bit: `..\..\lib\x64_win_vc_32`, `..\..\lib\x64_win_vc_32_pro`
- 64-bit: `lib\x64`, `..\..\lib\x64_win_vc_64`, `..\..\lib\x64_win_vc_64_pro`

Sources: [blc.vcxproj:58-104](), [blc.vcxproj:105-151]()

# Binary Distribution

The blc plugin provides extensive pre-compiled binary distribution across multiple platforms and IDA Pro versions, organized in a systematic directory structure.

```mermaid
graph TB
    subgraph "Distribution Structure"
        ROOT["bins/"]
        
        subgraph "Platform Directories"
            WIN["win/"]
            MAC["mac/"]  
            LINUX["linux/"]
        end
        
        subgraph "Version Directories"
            IDA70["ida70/"]
            IDA71["ida71/"]
            IDA72["ida72/"]
            IDA73["ida73/"]
            IDA75["ida75/"]
            IDA76["ida76/"]
            IDA82["ida82/"]
        end
        
        subgraph "Binary Files"
            WIN_BINS["blc.dll<br/>blc64.dll"]
            MAC_BINS["blc.dylib<br/>blc64.dylib"]
            LINUX_BINS["blc.so<br/>blc64.so"]
        end
    end
    
    ROOT --> WIN
    ROOT --> MAC
    ROOT --> LINUX
    
    WIN --> IDA70
    WIN --> IDA71
    WIN --> IDA72
    WIN --> IDA73
    WIN --> IDA75
    WIN --> IDA76
    WIN --> IDA82
    
    IDA70 --> WIN_BINS
    MAC --> MAC_BINS
    LINUX --> LINUX_BINS
```

Sources: Based on overall system architecture diagrams

## Platform Support Matrix

| Platform | IDA Versions | 32-bit Binary | 64-bit Binary | Notes |
|----------|--------------|---------------|---------------|-------|
| Windows | 7.0, 7.1, 7.2, 7.3, 7.5, 7.6, 8.2 | `blc.dll` | `blc64.dll` | Most comprehensive support |
| macOS | 7.0, 7.1, 7.2, 7.3, 7.4, 7.5 | `blc.dylib` | `blc64.dylib` | Up to IDA Pro 7.5 |
| Linux | 7.0, 7.1, 7.2, 7.3, 7.5, 7.7 | `blc.so` | `blc64.so` | Extended to 7.7 |

## File Naming Conventions

The binary distribution follows consistent naming patterns:

### Extension Mapping by Platform
- **Windows**: `.dll` (32-bit), `64.dll` (64-bit) 
- **macOS**: `.dylib` (32-bit), `64.dylib` (64-bit)
- **Linux**: `.so` (32-bit), `64.so` (64-bit)

### Legacy IDA 6.x Support
For older IDA Pro versions (6.x), different extensions are used:
- **Windows**: `.plw` (32-bit), `.p64` (64-bit)
- **macOS**: `.pmc` (32-bit), `.pmc64` (64-bit) 
- **Linux**: `.plx` (32-bit), `.plx64` (64-bit)

Sources: [Makefile:25-31](), [Makefile:42-48]()

# Windows Binaries

Windows binary distribution provides the most comprehensive coverage of IDA Pro versions, supporting releases from 7.0 through 8.2.

## Distribution Layout

```
bins/win/
├── ida70/
│   ├── blc.dll
│   └── blc64.dll
├── ida71/
│   ├── blc.dll
│   └── blc64.dll
├── ida72/
│   ├── blc.dll
│   └── blc64.dll
├── ida73/
│   ├── blc.dll
│   └── blc64.dll
├── ida75/
│   ├── blc.dll
│   └── blc64.dll
├── ida76/
│   ├── blc.dll
│   └── blc64.dll
└── ida82/
    ├── blc.dll
    └── blc64.dll
```

## Build Configuration Details

Windows binaries are built using Visual Studio with specific configurations for compatibility:

| Setting | 32-bit Build | 64-bit Build |
|---------|--------------|--------------|
| Platform Toolset | v142 | v142 |
| Runtime Library | MultiThreaded | MultiThreaded |
| Calling Convention | StdCall | StdCall |
| Output File | `blc.dll` | `blc64.dll` |
| Preprocessor | `WIN32`, `__NT__`, `__IDP__`, `__X64__` | `WIN32`, `__NT__`, `__IDP__`, `__EA64__`, `__X64__` |

## Installation Process

1. Copy appropriate DLL files to IDA Pro plugins directory
2. Ensure SLEIGH specification files are available
3. Set `GHIDRA_DIR` environment variable if required

Sources: [blc.vcxproj:19-31](), [blc.vcxproj:51-57]()

# macOS Binaries

macOS binary distribution supports IDA Pro versions 7.0 through 7.5, providing both 32-bit and 64-bit dynamic libraries.

## Distribution Layout

```
bins/mac/
├── ida70/
│   ├── blc.dylib
│   └── blc64.dylib
├── ida71/
│   ├── blc.dylib
│   └── blc64.dylib
├── ida72/
│   ├── blc.dylib
│   └── blc64.dylib
├── ida73/
│   ├── blc.dylib
│   └── blc64.dylib
├── ida74/
│   ├── blc.dylib
│   └── blc64.dylib
└── ida75/
    ├── blc.dylib
    └── blc64.dylib
```

## macOS-Specific Build Configuration

The Makefile detects macOS installations and configures builds accordingly:

```mermaid
graph LR
    subgraph "macOS Detection"
        DETECT["Platform Detection<br/>PLATFORM=Darwin"]
        FIND_IDA["Find IDA Installation<br/>/Applications/IDA Pro $(IDAVER)"]
    end
    
    subgraph "Build Configuration"
        CFLAGS["Compiler Flags<br/>-D__MAC__ -D__UNIX__"]
        LDFLAGS["Linker Flags<br/>-dynamiclib"]
        LIBS["Libraries<br/>-lida -lida64"]
    end
    
    subgraph "Output"
        DYLIB32["blc.dylib"]
        DYLIB64["blc64.dylib"]
    end
    
    DETECT --> FIND_IDA
    FIND_IDA --> CFLAGS
    CFLAGS --> LDFLAGS
    LDFLAGS --> LIBS
    LIBS --> DYLIB32
    LIBS --> DYLIB64
```

## Installation Paths

macOS installations are detected in standard Application directories:
- IDA Pro installations: `/Applications/IDA Pro $(IDAVER)/`
- Plugin installation: `$(IDA)/plugins/`
- Library detection: Search for `libida64.dylib` to determine 64-bit support

Sources: [Makefile:36-57]()

# Linux Binaries

Linux binary distribution supports IDA Pro versions 7.0 through 7.7, extending support beyond other platforms for newer IDA releases.

## Distribution Layout

```
bins/linux/
├── ida70/
│   ├── blc.so
│   └── blc64.so
├── ida71/
│   ├── blc.so
│   └── blc64.so
├── ida72/
│   ├── blc.so
│   └── blc64.so
├── ida73/
│   ├── blc.so
│   └── blc64.so
├── ida75/
│   ├── blc.so
│   └── blc64.so
└── ida77/
    ├── blc.so
    └── blc64.so
```

## Linux Build Configuration

Linux builds use standard shared library conventions with automatic IDA Pro detection:

```mermaid
graph TB
    subgraph "Installation Detection"
        DETECT_OPT["/opt/ida-$(IDAVER)"]
        DETECT_PRO["/opt/idapro-$(IDAVER)"]
        CHECK_64["Check libida64.so<br/>for 64-bit support"]
    end
    
    subgraph "Build Settings"
        CFLAGS_LINUX["-D__LINUX__ -D__UNIX__<br/>-m64 -fPIC"]
        LDFLAGS_LINUX["-shared -s"]
        LIBS_LINUX["-lida -lida64"]
    end
    
    subgraph "Extensions"
        SO_NEW[".so (IDA 7+)"]
        PLX_OLD[".plx (IDA 6.x)"]
    end
    
    DETECT_OPT --> CHECK_64
    DETECT_PRO --> CHECK_64
    CHECK_64 --> CFLAGS_LINUX
    CFLAGS_LINUX --> LDFLAGS_LINUX
    LDFLAGS_LINUX --> SO_NEW
    SO_NEW --> PLX_OLD
```

## Library Paths and Dependencies

Linux builds require proper library path configuration:
- IDA installation paths: `/opt/ida-$(IDAVER)` or `/opt/idapro-$(IDAVER)`
- Library directory: `-L$(IDA)` added to linker flags
- Runtime dependencies: `libida.so`, `libida64.so`

Sources: [Makefile:17-35]()

---

