# Page: Introduction

# Introduction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configure](configure)
- [configure.acr](configure.acr)
- [meson.build](meson.build)

</details>



## Purpose and Scope

This document provides a high-level overview of r2ghidra, a radare2 plugin that integrates Ghidra's decompiler engine to provide advanced binary decompilation capabilities. r2ghidra acts as a bridge between radare2's reverse engineering framework and Ghidra's native C++ decompiler components, enabling users to decompile binary code across multiple architectures without requiring the full Ghidra application.

This introduction covers the plugin's architecture, key features, and core components. For installation procedures, see [Installation and Setup](#2). For detailed usage instructions and command reference, see [User Guide](#3). For in-depth technical documentation of individual components, see [Core Components](#5).

**Sources:** [README.md:1-11]()

## What is r2ghidra?

r2ghidra is a radare2 plugin that integrates the Ghidra decompiler engine to transform binary machine code into readable pseudocode. Unlike traditional integrations that require the full Ghidra application, r2ghidra uses only Ghidra's decompiler C++ libraries (`libdecomp_static.a` and `slgh_static.a`), making it a self-contained, lightweight plugin that operates entirely within radare2's ecosystem.

The plugin operates by translating radare2's internal representations (functions, variables, types, symbols) into formats compatible with Ghidra's decompiler, then formatting the decompiled output for display within radare2's interface. This bidirectional translation occurs across three primary domains: architecture specifications, type systems, and symbol databases.

**Sources:** [README.md:1-11](), [meson.build:88-93]()

## System Architecture Overview

r2ghidra implements a three-tier architecture that separates concerns between radare2's plugin interfaces, translation/adaptation logic, and Ghidra's native decompiler components.

```mermaid
graph TB
    subgraph "Tier 1: radare2 Plugin Interface"
        RCorePlugin["RCorePlugin<br/>(core_ghidra_plugin.c)"]
        RAnalPlugin["RAnalPlugin<br/>(anal_ghidra_plugin.c)"]
        R2Core["radare2 Core<br/>(RCore)"]
    end
    
    subgraph "Tier 2: Bridge/Translation Layer"
        CoreGhidra["core_ghidra.cpp<br/>Command Dispatcher"]
        AnalGhidra["anal_ghidra.cpp<br/>Instruction Analyzer"]
        R2Architecture["R2Architecture.cpp<br/>Architecture Context"]
        R2Scope["R2Scope.cpp<br/>Symbol Translation"]
        R2TypeFactory["R2TypeFactory.cpp<br/>Type System Bridge"]
        ArchMap["ArchMap.cpp<br/>Architecture Mapping"]
        SleighAsm["SleighAsm.cpp<br/>Sleigh Engine Wrapper"]
    end
    
    subgraph "Tier 3: Ghidra Native Components"
        LibDecomp["libdecomp_static.a<br/>Decompiler Engine"]
        SlghStatic["slgh_static.a<br/>Sleigh Processor Specs"]
        SleighDefs["Sleigh Definitions<br/>(*.sla, *.lspec, *.pspec, *.cspec)"]
    end
    
    R2Core --> RCorePlugin
    R2Core --> RAnalPlugin
    RCorePlugin --> CoreGhidra
    RAnalPlugin --> AnalGhidra
    
    CoreGhidra --> R2Architecture
    CoreGhidra --> R2Scope
    CoreGhidra --> R2TypeFactory
    AnalGhidra --> SleighAsm
    R2Architecture --> ArchMap
    
    R2Architecture --> LibDecomp
    SleighAsm --> SlghStatic
    SlghStatic --> SleighDefs
    ArchMap --> SleighDefs
```

**Tier 1** provides the plugin registration mechanism, implementing radare2's `RCorePlugin` and `RAnalPlugin` interfaces to expose decompilation commands (`pdg*`) and instruction analysis capabilities.

**Tier 2** contains the translation logic that converts between radare2 and Ghidra data structures. Each component has a specific responsibility:
- `R2Architecture` creates Ghidra-compatible architecture contexts
- `R2Scope` translates symbol databases
- `R2TypeFactory` converts type definitions
- `ArchMap` maps architecture identifiers
- `SleighAsm` wraps Sleigh instruction processing

**Tier 3** comprises Ghidra's native C++ libraries, linked statically into the plugin. These provide the core decompilation engine and Sleigh processor specifications.

**Sources:** [meson.build:10-24](), [meson.build:97-104](), [meson.build:112-120]()

## Key Features

| Feature | Description | Commands/Components |
|---------|-------------|---------------------|
| **Function Decompilation** | Converts binary machine code to pseudocode C representation | `pdg`, `pdga`, `pdgo` |
| **Multiple Output Formats** | Supports text, JSON, and XML output for integration with other tools | `pdgj`, `pdgx` |
| **P-code Disassembly** | Displays Ghidra's intermediate P-code representation | `pdgsd` |
| **Multi-Architecture Support** | Supports 30+ architectures via Sleigh processor specifications | `pdgs`, `pdgss`, `ArchMap.cpp` |
| **Instruction Analysis** | Provides opcode analysis and ESIL generation through `RAnalPlugin` | `anal_ghidra.cpp`, `SleighAsm.cpp` |
| **Register Profile Generation** | Generates radare2 register profiles from Sleigh specs | `r2ghidra_regs()` |
| **Type System Integration** | Translates radare2 SDB types to Ghidra Datatype objects | `R2TypeFactory.cpp` |
| **Symbol Management** | Maps radare2 functions, flags, and symbols to Ghidra scope model | `R2Scope.cpp` |
| **Comment Preservation** | Maintains user comments during decompilation | `R2CommentDatabase.cpp` |
| **Configurable Behavior** | Extensive configuration options via `r2ghidra.*` eval variables | 11+ config variables |

**Sources:** [README.md:48-83](), [meson.build:10-24]()

## Core Plugin Components

The following diagram maps r2ghidra's functional components to their corresponding source files:

```mermaid
graph TB
    subgraph "Command Interface"
        pdg["pdg command"]
        pdga["pdga command"]
        pdgj["pdgj command"]
        pdgx["pdgx command"]
        pdgsd["pdgsd command"]
        pdgs["pdgs command"]
        pdgp["pdgp command"]
    end
    
    subgraph "Core Implementation"
        core_ghidra_plugin["core_ghidra_plugin.c<br/>RCorePlugin registration"]
        core_ghidra["core_ghidra.cpp<br/>r2ghidra_cmd() dispatcher<br/>Decompile() function"]
        anal_ghidra_plugin["anal_ghidra_plugin.c<br/>RAnalPlugin registration"]
        anal_ghidra["anal_ghidra.cpp<br/>sleigh_op() analysis<br/>sleigh_esil() generator<br/>r2ghidra_regs() profiles"]
    end
    
    subgraph "Translation Components"
        R2Architecture["R2Architecture.cpp<br/>R2Architecture class<br/>buildArchitecture() method"]
        R2LoadImage["R2LoadImage.cpp<br/>R2LoadImage class<br/>Binary data access"]
        R2Scope["R2Scope.cpp<br/>R2Scope class<br/>Symbol database bridge"]
        R2TypeFactory["R2TypeFactory.cpp<br/>R2TypeFactory class<br/>Type system conversion"]
        R2PrintC["R2PrintC.cpp<br/>R2PrintC class<br/>C code formatting"]
        R2CommentDatabase["R2CommentDatabase.cpp<br/>R2CommentDatabase class"]
        ArchMap["ArchMap.cpp<br/>SleighIdFromCore() function"]
    end
    
    subgraph "Sleigh Integration"
        SleighAsm["SleighAsm.cpp<br/>SleighAsm class<br/>Instruction decoding"]
        SleighInstruction["SleighInstruction.cpp<br/>SleighInstruction class"]
        SleighAnalValue["SleighAnalValue.cpp<br/>SleighAnalValue class<br/>Analysis value extraction"]
        PcodeFixup["PcodeFixupPreprocessor.cpp<br/>PcodeFixupPreprocessor class"]
    end
    
    pdg --> core_ghidra
    pdga --> core_ghidra
    pdgj --> core_ghidra
    pdgx --> core_ghidra
    pdgsd --> anal_ghidra
    pdgs --> anal_ghidra
    pdgp --> anal_ghidra
    
    core_ghidra_plugin --> core_ghidra
    anal_ghidra_plugin --> anal_ghidra
    
    core_ghidra --> R2Architecture
    core_ghidra --> R2Scope
    core_ghidra --> R2PrintC
    anal_ghidra --> SleighAsm
    
    R2Architecture --> R2LoadImage
    R2Architecture --> R2TypeFactory
    R2Architecture --> R2CommentDatabase
    R2Architecture --> ArchMap
    
    SleighAsm --> SleighInstruction
    SleighAsm --> SleighAnalValue
    SleighAsm --> PcodeFixup
```

Each source file implements a specific aspect of the bridge between radare2 and Ghidra:

- **Plugin Registration**: `core_ghidra_plugin.c` and `anal_ghidra_plugin.c` implement the minimal C wrappers required by radare2's plugin system
- **Command Dispatching**: `core_ghidra.cpp` contains the `r2ghidra_cmd()` function that routes user commands to appropriate handlers
- **Decompilation**: The `Decompile()` function in `core_ghidra.cpp` orchestrates the complete decompilation pipeline
- **Architecture Adaptation**: `R2Architecture` creates `SleighArchitecture` instances configured for radare2's context
- **Symbol Translation**: `R2Scope` implements Ghidra's `Scope` interface using radare2's symbol database as the backing store
- **Type Conversion**: `R2TypeFactory` implements Ghidra's `TypeFactory` interface, converting radare2 SDB types to `Datatype` objects
- **Instruction Processing**: `SleighAsm` wraps Ghidra's Sleigh translator for instruction decoding and analysis

**Sources:** [meson.build:10-24](), [meson.build:97-104]()

## Technology Stack

r2ghidra is built using the following technologies and dependencies:

| Component | Technology | Purpose |
|-----------|------------|---------|
| **Language** | C++14 | Core implementation language for decompiler integration |
| **Build Systems** | Meson, ACR/Make, CMake | Multi-platform build support |
| **radare2** | r_core, r_anal, r_asm, r_bin | Host framework providing binary analysis infrastructure |
| **Ghidra Libraries** | libdecomp_static.a, slgh_static.a | Static libraries containing decompiler and Sleigh processor specs |
| **XML Parsing** | pugixml | Parsing Ghidra's XML output formats |
| **Compression** | zlib ≥1.2.8 | Binary data decompression for load images |
| **Version Control** | Git submodules | Managing ghidra-native, pugixml, zlib dependencies |

The plugin requires radare2's development headers and libraries at build time, accessed via `pkg-config` on Unix-like systems or manually configured on Windows. Ghidra's native components are built from source as part of the r2ghidra build process, eliminating the need for a separate Ghidra installation.

**Sources:** [meson.build:1-8](), [meson.build:66-67](), [meson.build:80-95](), [configure.acr:1-26]()

## Integration Model

r2ghidra integrates with radare2 through two primary plugin interfaces:

### RCorePlugin Integration

The `RCorePlugin` interface (registered in `core_ghidra_plugin.c`) provides user-facing decompilation commands accessible from radare2's command line:

```
pdg   - Basic decompilation
pdga  - Assembly view (side-by-side)
pdgd  - Debug XML dump
pdgj  - JSON output
pdgo  - Decompilation with offsets
pdgp  - Enable Sleigh-driven plugins
pdgs  - List Sleigh languages
pdgsd - Sleigh P-code disassembly
pdgss - Show matched Sleigh language
pdgx  - XML output
```

These commands are dispatched by the `r2ghidra_cmd()` function in `core_ghidra.cpp`, which invokes the appropriate decompilation or query functions.

### RAnalPlugin Integration

The `RAnalPlugin` interface (registered in `anal_ghidra_plugin.c`) provides instruction-level analysis capabilities:

- **Opcode Analysis**: The `sleigh_op()` function analyzes individual instructions using Sleigh specifications
- **ESIL Generation**: The `sleigh_esil()` function generates radare2's ESIL (Evaluable Strings Intermediate Language) from P-code
- **Register Profiles**: The `r2ghidra_regs()` function generates register profiles for architectures
- **Architecture Info**: Provides architecture-specific information queries

This dual-plugin architecture allows r2ghidra to function both as a high-level decompilation tool and as a low-level instruction analyzer, seamlessly integrating with radare2's analysis workflows.

**Sources:** [meson.build:100-101](), [meson.build:102-103](), [README.md:48-64]()

## Configuration System

r2ghidra's behavior can be customized through radare2's eval variable system. All configuration variables use the `r2ghidra.*` namespace:

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `r2ghidra.casts` | bool | true | Display type casts in decompiled output |
| `r2ghidra.cmt.cpp` | bool | false | Use C++ style comments (`//`) instead of C style (`/* */`) |
| `r2ghidra.cmt.indent` | int | 2 | Indentation level for comments |
| `r2ghidra.indent` | int | 4 | Indentation increment for code blocks |
| `r2ghidra.lang` | string | auto | Override Sleigh language ID (e.g., `x86:LE:32:default`) |
| `r2ghidra.linelen` | int | 120 | Maximum line length before wrapping |
| `r2ghidra.maximplref` | int | 2 | Threshold for explicit variable display |
| `r2ghidra.rawptr` | bool | false | Show unknown globals as raw addresses |
| `r2ghidra.roprop` | int | 0 | Read-only constant propagation level (0-4) |
| `r2ghidra.sleighhome` | string | auto | Path to Sleigh specification files directory |
| `r2ghidra.timeout` | int | 0 | Decompilation timeout in seconds (0=disabled) |
| `r2ghidra.verbose` | bool | false | Enable verbose warning messages |

The `r2ghidra.sleighhome` variable is automatically configured during installation to point to the directory containing Sleigh specification files (`*.sla`, `*.lspec`, `*.pspec`, `*.cspec`). This directory is essential for multi-architecture support.

**Sources:** [README.md:66-82]()

## Licensing

r2ghidra is licensed under the GNU Lesser General Public License version 3 (LGPLv3). This license allows the plugin to be used with both open-source and proprietary radare2 installations, as the LGPL permits dynamic linking with non-LGPL software. For detailed licensing information, see [Licensing](#9).

**Sources:** [meson.build:4](), [README.md:142-144](), [configure.acr:1]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configure](configure)
- [configure.acr](configure.acr)
- [meson.build](meson.build)
- [src/Makefile](src/Makefile)

</details>



This document provides comprehensive guidance for installing r2ghidra and configuring it for use with radare2. It covers the three primary installation methods (r2pm package manager, manual compilation, and pre-built binaries), platform-specific setup procedures, and configuration of runtime options.

For information about building r2ghidra from source using different build systems, see [Build System](#6). For troubleshooting installation issues, see [Debugging and Troubleshooting](#8.1).

---

## Overview of Installation Paths

r2ghidra supports multiple installation approaches to accommodate different user needs and system configurations:

```mermaid
graph TB
    User[User]
    
    subgraph "Installation Methods"
        R2PM["r2pm Package Manager<br/>r2pm -ci r2ghidra"]
        Manual["Manual Build<br/>Meson or ACR/Make"]
        Prebuilt["Pre-built Binaries<br/>GitHub Releases"]
    end
    
    subgraph "Build Systems"
        Meson["Meson/Ninja Build"]
        ACR["ACR/Make Build"]
        CMake["CMake Build"]
    end
    
    subgraph "Installation Targets"
        UserPlugins["User Installation<br/>R2_USER_PLUGINS"]
        SystemPlugins["System Installation<br/>R2_LIBR_PLUGINS"]
    end
    
    subgraph "Plugin Files"
        CorePlugin["core_r2ghidra.so/dll/dylib"]
        Sleigh["r2ghidra_sleigh/<br/>Processor Specs"]
    end
    
    User --> R2PM
    User --> Manual
    User --> Prebuilt
    
    R2PM --> UserPlugins
    Manual --> Meson
    Manual --> ACR
    Manual --> CMake
    Prebuilt --> UserPlugins
    
    Meson --> SystemPlugins
    Meson --> UserPlugins
    ACR --> SystemPlugins
    ACR --> UserPlugins
    
    UserPlugins --> CorePlugin
    SystemPlugins --> CorePlugin
    UserPlugins --> Sleigh
    SystemPlugins --> Sleigh
```

**Sources:** [README.md:12-19](), [README.md:88-130](), [meson.build:30-36](), [configure.acr:18-20]()

---

## Installation Methods

### r2pm Package Manager (Recommended)

The r2pm package manager provides the simplest installation method and automatically handles dependencies, build configuration, and SLEIGHHOME setup:

```bash
# Update r2pm package index
r2pm -U

# Install r2ghidra for current user
r2pm -ci r2ghidra

# Install system-wide (requires root/admin)
r2pm -g -ci r2ghidra
```

The r2pm installation automatically:
- Downloads the latest compatible version
- Compiles from source with appropriate flags
- Installs to `R2_USER_PLUGINS` directory
- Configures SLEIGHHOME path
- Installs precompiled Sleigh processor specifications

**Verification:**

```bash
# Check plugin installation
r2 -H R2_USER_PLUGINS
ls $(r2 -H R2_USER_PLUGINS)/core_r2ghidra.*

# Test decompilation
r2 /bin/ls
[0x00000000]> aaa  # Analyze
[0x00000000]> s main
[0x00000000]> pdg  # Decompile
```

**Sources:** [README.md:14-21](), [README.md:90-91]()

### Manual Build with Meson

Meson provides a modern, cross-platform build system with good Windows support:

```bash
# Clone repository and submodules
git clone --recurse-submodules https://github.com/radareorg/r2ghidra.git
cd r2ghidra

# Configure build
meson setup b

# Compile
meson compile -C b

# Install to system location (requires root)
meson install -C b

# Or install to user location
meson install -C b --destdir ~/.local/share/radare2
```

**Build Configuration:**

The `meson.build` file defines key build parameters:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `version` | 6.0.2 | Plugin version |
| `c_std` | c11 | C standard version |
| `cpp_std` | c++14 | C++ standard version |
| `r2_plugdir` | Auto-detected | Plugin installation directory |

The build system auto-detects the radare2 plugin directory using:
```bash
radare2 -HR2_LIBR_PLUGINS
```

If detection fails, it defaults to `${PREFIX}/lib/radare2/plugins`.

**Sources:** [README.md:122-130](), [meson.build:1-36](), [meson.build:69-76]()

### Manual Build with ACR/Make

The ACR/Make build system provides traditional autoconf-style configuration:

```bash
# Clone repository
git clone --recurse-submodules https://github.com/radareorg/r2ghidra.git
cd r2ghidra

# Optional: Download dependencies offline
./preconfigure

# Configure with radare2 prefix
./configure --prefix=$(r2 -H R2_PREFIX)

# Build
make -j$(nproc)

# Install system-wide
make install

# Or install to user directory
make user-install
```

**Configuration Detection:**

The `configure` script automatically detects:
- Build/host/target system types
- C++ compiler (CXX)
- pkg-config utility
- radare2 installation paths:
  - `R2_PREFIX` - radare2 installation prefix
  - `R2_USER_PLUGINS` - user plugin directory
  - `R2_LIBR_PLUGINS` - system plugin directory

**Sources:** [README.md:110-120](), [configure.acr:1-26](), [configure:480-506]()

### Pre-built Binaries (Windows)

Pre-compiled binaries are available for Windows users:

```bash
# 1. Download latest radare2 for Windows
# From: https://github.com/radareorg/radare2/releases

# 2. Identify plugin directory
r2.exe -hh | findstr R2_USER_PLUGINS

# 3. Download r2ghidra Windows release
# From: https://github.com/radareorg/r2ghidra/releases

# 4. Extract core_r2ghidra.dll to R2_USER_PLUGINS directory

# 5. Verify installation
r2.exe /path/to/binary.exe
[0x00000000]> pdg?
```

**Sources:** [README.md:92-104]()

---

## Platform-Specific Setup

### Dependencies

All platforms require:

| Dependency | Purpose | Detection Method |
|------------|---------|------------------|
| radare2 | Host framework | `pkg-config r_core` |
| pkg-config | Build configuration | `which pkg-config` |
| C++ compiler | Compilation | g++/clang++/MSVC |
| C compiler | Plugin wrappers | gcc/clang/MSVC |
| git | Submodule checkout | `which git` |
| patch | Applying patches | `which patch` |

**Radare2 Development Headers:**

The build requires radare2 development headers. Installation varies by distribution:

```bash
# Debian/Ubuntu
sudo apt install radare2 libradare2-dev

# Fedora/RHEL
sudo dnf install radare2 radare2-devel

# Arch Linux
sudo pacman -S radare2

# macOS (Homebrew)
brew install radare2

# From source (always includes headers)
git clone https://github.com/radareorg/radare2
cd radare2
sys/install.sh
```

**Sources:** [README.md:23-34](), [configure.acr:5-11]()

### Windows

Windows builds require Visual Studio and use Meson as the build system:

```cmd
REM Install prerequisites
REM - Visual Studio 2019 or later
REM - Git for Windows
REM - radare2 for Windows

REM Clone repository
git clone --recurse-submodules https://github.com/radareorg/r2ghidra.git
cd r2ghidra

REM Run preconfigure (sets up VS environment)
preconfigure.bat

REM Configure build
configure.bat

REM Build and package
make.bat
```

**MSVC-Specific Configuration:**

The Meson build detects MSVC and applies Windows-specific settings:

```cpp
// Preprocessor definitions added (meson.build:44-46)
-D_WINDOWS
-D_WIN32
-DZLIB_WINAPI
```

**Library Search Paths:**

```
radare2\lib
C:\radare2\lib
```

The build links against these radare2 libraries:
- r_core, r_io, r_bin, r_cons, r_asm
- r_esil, r_arch, r_flag, r_reg
- r_util, r_anal, r_config

**Sources:** [README.md:132-140](), [meson.build:39-64]()

### macOS

macOS builds work with both native clang and Homebrew gcc:

```bash
# Install Xcode Command Line Tools
xcode-select --install

# Install radare2 via Homebrew
brew install radare2

# Build r2ghidra
git clone --recurse-submodules https://github.com/radareorg/r2ghidra.git
cd r2ghidra
meson setup b
meson compile -C b
meson install -C b
```

**Code Signing:**

On macOS, plugin libraries must be code-signed. The Makefile automatically signs libraries after compilation:

```bash
# Automatic signing during build
codesign -f -s - *.dylib
```

This occurs during the `sign` target invocation.

**Sources:** [README.md:38-44](), [src/Makefile:91-96]()

### Linux

Linux systems use standard build procedures. Distribution-specific package names vary:

```bash
# Debian/Ubuntu
sudo apt install build-essential pkg-config git \
                 radare2 libradare2-dev meson ninja-build

# Fedora/RHEL
sudo dnf install gcc-c++ pkgconfig git \
                 radare2 radare2-devel meson ninja-build

# Arch Linux
sudo pacman -S base-devel git radare2 meson ninja

# Build
git clone --recurse-submodules https://github.com/radareorg/r2ghidra.git
cd r2ghidra
meson setup b
meson compile -C b
sudo meson install -C b
```

**Termux (Android):**

r2ghidra also works on Android via Termux:

```bash
pkg install radare2 clang git
git clone --recurse-submodules https://github.com/radareorg/r2ghidra.git
cd r2ghidra
meson setup b
meson compile -C b
meson install -C b
```

**Sources:** [README.md:38-44]()

---

## Configuration Options

### SLEIGHHOME Directory

The `SLEIGHHOME` directory contains Ghidra's processor specification files required for decompilation. This directory must contain compiled Sleigh files (`*.sla`) and associated language specification files.

**Directory Structure:**

```
SLEIGHHOME/
├── *.sla          # Compiled Sleigh processor specs
├── *.lspec        # Language specifications
├── *.pspec        # Processor specifications
├── *.cspec        # Compiler specifications
└── *.ldefs        # Language definition indices
```

**Configuration Methods:**

```bash
# 1. Set via radare2 config variable
e r2ghidra.sleighhome=/path/to/sleigh

# 2. Compile-time default (set during build)
# In src/Makefile:43
-DR2GHIDRA_SLEIGHHOME_DEFAULT=\"$(R2_USER_PLUGINS)/r2ghidra_sleigh\"

# 3. Environment variable (if needed)
export SLEIGHHOME=/path/to/sleigh
```

**Automatic Setup:**

r2pm and manual installation automatically configure SLEIGHHOME:

```bash
# Default user installation path
~/.local/share/radare2/plugins/r2ghidra_sleigh/

# System installation path
/usr/lib/radare2/plugins/r2ghidra_sleigh/
```

**Sources:** [README.md:84-86](), [src/Makefile:43]()

### Runtime Configuration Variables

r2ghidra behavior is controlled through radare2 configuration variables in the `r2ghidra.*` namespace:

```mermaid
graph LR
    subgraph "Output Formatting"
        Casts["r2ghidra.casts<br/>Show type casts"]
        CmtCpp["r2ghidra.cmt.cpp<br/>C++ comment style"]
        CmtIndent["r2ghidra.cmt.indent<br/>Comment indentation"]
        Indent["r2ghidra.indent<br/>Code indent increment"]
        LineLen["r2ghidra.linelen<br/>Max line length"]
    end
    
    subgraph "Decompiler Behavior"
        Lang["r2ghidra.lang<br/>Override Sleigh ID"]
        MaxImplRef["r2ghidra.maximplref<br/>Max expression refs"]
        RawPtr["r2ghidra.rawptr<br/>Show raw addresses"]
        RoProp["r2ghidra.roprop<br/>Constant propagation"]
    end
    
    subgraph "System Configuration"
        SleighHome["r2ghidra.sleighhome<br/>Processor specs path"]
        Timeout["r2ghidra.timeout<br/>Decompilation timeout"]
        Verbose["r2ghidra.verbose<br/>Warning messages"]
    end
```

**Configuration Variable Reference:**

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `r2ghidra.casts` | bool | true | Display type casts in output |
| `r2ghidra.cmt.cpp` | bool | false | Use C++ (`//`) vs C (`/* */`) comments |
| `r2ghidra.cmt.indent` | int | 4 | Spaces before comments |
| `r2ghidra.indent` | int | 4 | Spaces per indentation level |
| `r2ghidra.lang` | string | auto | Override Sleigh language ID (e.g., `x86:LE:32:default`) |
| `r2ghidra.linelen` | int | 120 | Maximum line length before wrapping |
| `r2ghidra.maximplref` | int | 2 | Max refs before creating explicit variable |
| `r2ghidra.rawptr` | bool | false | Show unknown globals as addresses vs variables |
| `r2ghidra.roprop` | int | 0 | Read-only constant propagation level (0-4) |
| `r2ghidra.sleighhome` | string | auto | Path to Sleigh processor specifications |
| `r2ghidra.timeout` | int | 0 | Kill decompilation after N seconds (0=disabled) |
| `r2ghidra.verbose` | bool | false | Show detailed warning messages |

**Usage Examples:**

```bash
# View all r2ghidra configuration
[0x00000000]> e?r2ghidra.

# Enable verbose output for debugging
[0x00000000]> e r2ghidra.verbose=true

# Force specific architecture
[0x00000000]> e r2ghidra.lang=ARM:LE:32:v8

# Adjust output formatting
[0x00000000]> e r2ghidra.indent=2
[0x00000000]> e r2ghidra.linelen=80
[0x00000000]> e r2ghidra.cmt.cpp=true

# Set custom SLEIGHHOME
[0x00000000]> e r2ghidra.sleighhome=/opt/ghidra/processors

# Enable aggressive constant propagation
[0x00000000]> e r2ghidra.roprop=4
```

**Sources:** [README.md:66-82]()

---

## Installation Verification

After installation, verify r2ghidra functionality:

```bash
# 1. Check plugin is loaded
r2 -
[0x00000000]> pdg?
Usage: pdg  # Native Ghidra decompiler plugin
| pdg           # Decompile current function
| pdga          # Side by side disasm and decompilation
| pdgj          # Dump JSON output
| pdgx          # Dump XML output
| pdgsd N       # Disassemble N instructions with Sleigh
| pdgs          # Display loaded Sleigh Languages
| pdgss         # Display auto-matched Sleigh Language ID
| pdgp          # Enable Sleigh-based plugins

# 2. Check Sleigh languages available
[0x00000000]> pdgs
Available Sleigh Languages:
  x86:LE:32:default
  x86:LE:64:default
  ARM:LE:32:v8
  ...

# 3. Test basic decompilation
[0x00000000]> o /bin/ls
[0x00000000]> aaa
[0x00000000]> s main
[0x00000000]> pdg

# 4. Check configuration
[0x00000000]> e r2ghidra.sleighhome
/home/user/.local/share/radare2/plugins/r2ghidra_sleigh
```

**Common Issues:**

| Symptom | Cause | Solution |
|---------|-------|----------|
| `pdg` command not found | Plugin not installed | Verify plugin in `R2_USER_PLUGINS` |
| No Sleigh languages | SLEIGHHOME not set | Set `r2ghidra.sleighhome` |
| Decompilation fails | Unsupported architecture | Check `pdgss` for matched language |
| Build errors | Missing dependencies | Install radare2-dev packages |

**Sources:** [README.md:46-64](), [README.md:98-104]()

---

## Directory Structure Post-Installation

```mermaid
graph TB
    subgraph "User Installation"
        UserBase["~/.local/share/radare2/plugins/"]
        UserPlugin["core_r2ghidra.so"]
        UserSleigh["r2ghidra_sleigh/"]
    end
    
    subgraph "System Installation"
        SysBase["/usr/lib/radare2/plugins/"]
        SysPlugin["core_r2ghidra.so"]
        SysSleigh["r2ghidra_sleigh/"]
    end
    
    subgraph "Sleigh Files"
        SLA["*.sla<br/>Compiled specs"]
        LSPEC["*.lspec<br/>Language specs"]
        PSPEC["*.pspec<br/>Processor specs"]
        CSPEC["*.cspec<br/>Compiler specs"]
        LDEFS["*.ldefs<br/>Language definitions"]
    end
    
    UserBase --> UserPlugin
    UserBase --> UserSleigh
    SysBase --> SysPlugin
    SysBase --> SysSleigh
    
    UserSleigh --> SLA
    UserSleigh --> LSPEC
    UserSleigh --> PSPEC
    UserSleigh --> CSPEC
    UserSleigh --> LDEFS
    
    SysSleigh --> SLA
    SysSleigh --> LSPEC
    SysSleigh --> PSPEC
    SysSleigh --> CSPEC
    SysSleigh --> LDEFS
```

**File Locations:**

```bash
# User installation
~/.local/share/radare2/plugins/core_r2ghidra.so
~/.local/share/radare2/plugins/r2ghidra_sleigh/

# System installation
/usr/lib/radare2/plugins/core_r2ghidra.so
/usr/lib/radare2/plugins/r2ghidra_sleigh/

# Query actual paths
r2 -H R2_USER_PLUGINS
r2 -H R2_LIBR_PLUGINS
```

**Sources:** [meson.build:30-36](), [configure.acr:18-20](), [src/Makefile:101-123]()

---

# Page: Installation Methods

# Installation Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configure](configure)
- [configure.acr](configure.acr)
- [meson.build](meson.build)
- [src/Makefile](src/Makefile)

</details>



## Purpose and Scope

This document covers the three primary methods for installing r2ghidra: using the r2pm package manager, building manually from source, and installing pre-built binaries. For platform-specific build requirements and setup procedures, see [Platform-Specific Setup](#2.2). For configuration after installation, see [Configuration Options](#2.3).

## Installation Method Overview

r2ghidra supports three installation approaches, each suited to different use cases:

| Method | Use Case | Prerequisites | Installation Time |
|--------|----------|---------------|-------------------|
| **r2pm Package Manager** | End users, quick setup | radare2, internet connection | 5-15 minutes |
| **Manual Build** | Developers, custom configurations | Build tools, dependencies | 15-30 minutes |
| **Pre-built Binaries** | Windows users, offline installation | radare2 installation | < 1 minute |

Sources: [README.md:12-19](), [README.md:92-105](), [README.md:106-141]()

### Installation Method Decision Flow

```mermaid
flowchart TD
    Start["Install r2ghidra"] --> HasR2{"radare2<br/>installed?"}
    HasR2 -->|No| InstallR2["Install radare2<br/>from github.com/radareorg/radare2"]
    HasR2 -->|Yes| Platform{"Platform?"}
    
    Platform -->|Windows| WinChoice{"Build from<br/>source?"}
    WinChoice -->|No| PreBuilt["Use Pre-built Binary"]
    WinChoice -->|Yes| WinBuild["Manual Build<br/>with MSVC"]
    
    Platform -->|"Linux/macOS/BSD"| DevChoice{"Developer or<br/>custom build?"}
    DevChoice -->|No| UseR2pm["Use r2pm<br/>Package Manager"]
    DevChoice -->|Yes| BuildChoice{"Preferred<br/>build system?"}
    
    BuildChoice -->|"Traditional"| UseACR["ACR/Make Build"]
    BuildChoice -->|"Modern"| UseMeson["Meson/Ninja Build"]
    
    InstallR2 --> Platform
    
    PreBuilt --> Done["Installation Complete"]
    WinBuild --> Done
    UseR2pm --> Done
    UseACR --> Done
    UseMeson --> Done
```

Sources: [README.md:12-141]()

## Method 1: r2pm Package Manager Installation

The r2pm package manager provides automated installation and is the recommended method for most users. It handles dependency resolution, building, and installation automatically.

### Basic r2pm Installation

**User Installation (Default):**
```bash
r2pm -U                # Update package database
r2pm -ci r2ghidra      # Clean install r2ghidra
```

**System-Wide Installation:**
```bash
r2pm -U
r2pm -g -ci r2ghidra   # -g flag for global/system installation
```

The r2pm installer automatically:
- Clones the r2ghidra repository with submodules
- Downloads ghidra-native, pugixml, and zlib dependencies
- Detects and uses appropriate build system (Meson preferred)
- Compiles for the current radare2 installation
- Installs to the correct plugin directory
- Sets up SLEIGHHOME directory with processor specifications

Sources: [README.md:14-21]()

### r2pm Installation Paths

```mermaid
flowchart LR
    R2PM["r2pm -ci r2ghidra"] --> CheckMode{"Installation<br/>Mode"}
    
    CheckMode -->|"User (-ci)"| UserPaths["User Installation Paths"]
    CheckMode -->|"System (-g -ci)"| SysPaths["System Installation Paths"]
    
    UserPaths --> UserPlugin["Plugin:<br/>~/.local/share/radare2/plugins/<br/>core_r2ghidra.*"]
    UserPaths --> UserSleigh["Sleigh Specs:<br/>~/.local/share/radare2/plugins/<br/>r2ghidra_sleigh/"]
    
    SysPaths --> SysPlugin["Plugin:<br/>/usr/lib/radare2/plugins/<br/>core_r2ghidra.*"]
    SysPaths --> SysSleigh["Sleigh Specs:<br/>/usr/share/radare2/plugins/<br/>r2ghidra_sleigh/"]
    
    UserPlugin --> Verify["Verify:<br/>r2 -H R2_USER_PLUGINS"]
    SysPlugin --> Verify
```

Sources: [meson.build:30-36](), [src/Makefile:101-125]()

## Method 2: Manual Building from Source

Manual building provides full control over the build process and is required for development work or custom configurations.

### Build System Architecture

r2ghidra supports three build systems, all actively maintained:

```mermaid
flowchart TB
    Source["r2ghidra Source Tree"] --> BuildChoice{"Build System"}
    
    BuildChoice -->|"Traditional"| ACR["ACR/Make"]
    BuildChoice -->|"Modern"| Meson["Meson/Ninja"]
    BuildChoice -->|"Alternative"| CMake["CMake"]
    
    ACR --> ACRFiles["configure.acr<br/>Makefile.acr<br/>src/Makefile"]
    Meson --> MesonFiles["meson.build<br/>meson_options.txt<br/>subprojects/*.wrap"]
    CMake --> CMakeFiles["CMakeLists.txt<br/>cmake/*.cmake"]
    
    ACRFiles --> ACRConfigure["./configure script<br/>generated by ACR"]
    MesonFiles --> MesonSetup["meson setup b/<br/>configures build"]
    
    ACRConfigure --> Make["make<br/>builds plugin"]
    MesonSetup --> Ninja["ninja -C b<br/>builds plugin"]
    
    Make --> Install["make install<br/>or make user-install"]
    Ninja --> MesonInstall["meson install -C b"]
    
    Install --> Plugin["core_r2ghidra.so/dylib/dll"]
    MesonInstall --> Plugin
```

Sources: [README.md:107-141](), [configure.acr:1-27](), [meson.build:1-122]()

### ACR/Make Build Process

The ACR (AutoConf Replacement) build system provides a traditional autoconf-style workflow.

**Prerequisites:**
```bash
# Required tools
radare2                # Must be in PATH
pkg-config            # For dependency detection
git                   # For cloning submodules
make                  # GNU Make
g++ or clang++        # C++14 compatible compiler
```

**Build Steps:**

```bash
# Optional: Download dependencies offline
./preconfigure        # Clones ghidra-native submodule

# Configure build
./configure --prefix=$(r2 -H R2_PREFIX)

# Build
make -j$(nproc)

# Install (choose one)
make install          # System installation (requires root)
make user-install     # User installation (~/.local/share/radare2/plugins)
```

Sources: [README.md:110-120](), [configure.acr:1-27](), [src/Makefile:103-125]()

#### ACR Configuration Process

The `configure` script performs these checks (from [configure:1-568]()):

```mermaid
flowchart TD
    Start["./configure"] --> CheckCXX["Check C++ Compiler<br/>configure:326-343"]
    CheckCXX --> CheckGit["Check git<br/>configure:352-379"]
    CheckGit --> CheckPkg["Check pkg-config<br/>configure:380-413"]
    CheckPkg --> CheckR2Core["Check r_core<br/>configure:414-425"]
    CheckR2Core --> CheckR2Asm["Check r_asm<br/>configure:427-438"]
    CheckR2Asm --> CheckR2Anal["Check r_anal<br/>configure:440-451"]
    CheckR2Anal --> CheckR2Bin["Check r2 binary<br/>configure:452-479"]
    CheckR2Bin --> GetPaths["Query radare2 paths:<br/>R2_PREFIX<br/>R2_USER_PLUGINS<br/>R2_LIBR_PLUGINS"]
    GetPaths --> Generate["Generate config files:<br/>config.mk<br/>config.h<br/>Makefile"]
    Generate --> Done["Configuration Complete"]
```

Sources: [configure:1-568](), [configure.acr:8-26]()

### Meson/Ninja Build Process

Meson provides a modern, fast build system with better cross-platform support, particularly for Windows.

**Build Steps:**

```bash
# Setup build directory
meson setup b

# Compile
meson compile -C b

# Install (automatic permission handling)
meson install -C b
```

Sources: [README.md:122-130](), [meson.build:1-122]()

#### Meson Build Configuration

The Meson build process [meson.build:1-122]() executes these steps:

```mermaid
flowchart TD
    Start["meson setup b"] --> ProjConfig["Project Configuration<br/>meson.build:1-8"]
    ProjConfig --> SourceList["Define Source Lists<br/>meson.build:10-24"]
    SourceList --> DetectR2["Detect radare2<br/>meson.build:30-36"]
    
    DetectR2 --> PlatCheck{"Platform?"}
    
    PlatCheck -->|"MSVC"| MSVCSetup["MSVC Configuration<br/>meson.build:38-64<br/>- Set include paths<br/>- Find r2 libraries<br/>- Define Windows flags"]
    PlatCheck -->|"Unix-like"| PkgConfig["pkg-config r_core<br/>meson.build:66"]
    
    MSVCSetup --> VersionConf
    PkgConfig --> VersionConf["Generate config.h<br/>meson.build:69-76"]
    
    VersionConf --> FindZlib["Find/Build zlib<br/>meson.build:80-85"]
    FindZlib --> SubprojGhidra["Build ghidra-native<br/>meson.build:88-93"]
    SubprojGhidra --> SubprojPugi["Build pugixml<br/>meson.build:95"]
    SubprojPugi --> BuildPlugin["Build core_r2ghidra<br/>meson.build:112-120"]
    BuildPlugin --> Done["Build Complete"]
```

Sources: [meson.build:1-122]()

### Build Dependencies and Subprojects

All build methods require these dependencies:

```mermaid
flowchart LR
    subgraph "External Dependencies"
        R2Core["radare2<br/>r_core library"]
        PkgConf["pkg-config<br/>Dependency detection"]
        CXX["C++ Compiler<br/>C++14 support"]
        Git["git<br/>Clone submodules"]
    end
    
    subgraph "Subproject Dependencies"
        GhidraNative["ghidra-native<br/>subprojects/ghidra-native/<br/>libdecomp_static.a<br/>slgh_static.a"]
        Pugixml["pugixml<br/>subprojects/pugixml/<br/>XML parsing"]
        Zlib["zlib<br/>subprojects/zlib/<br/>Compression"]
    end
    
    subgraph "r2ghidra Components"
        R2GhidraSrc["r2ghidra Sources<br/>R2Architecture.cpp<br/>R2Scope.cpp<br/>R2TypeFactory.cpp<br/>etc."]
        PluginSrc["Plugin Wrappers<br/>core_ghidra.cpp<br/>anal_ghidra.cpp"]
    end
    
    R2Core --> PluginSrc
    GhidraNative --> R2GhidraSrc
    Pugixml --> R2GhidraSrc
    Zlib --> R2GhidraSrc
    
    R2GhidraSrc --> Final["core_r2ghidra.so"]
    PluginSrc --> Final
```

Sources: [meson.build:80-104](), [src/Makefile:1-47](), [README.md:23-35]()

**Dependency Details:**

| Dependency | Purpose | Source | Build Integration |
|------------|---------|--------|-------------------|
| **radare2** | Core r2 libraries and headers | System installation | pkg-config or manual paths |
| **ghidra-native** | Decompiler engine (C++) | Git submodule | Static library linking |
| **pugixml** | XML parsing for decompiled output | Git submodule | Header-only or static |
| **zlib** | Binary compression | System or subproject | Dynamic or static linking |
| **pkg-config** | Build dependency detection | System package | Configure-time |
| **git** | Submodule management | System package | Build-time |

Sources: [meson.build:66-95](), [README.md:23-35]()

### Platform-Specific Build Notes

**Windows with MSVC:**

The Windows build uses a special preconfigure script [README.md:133-140]():

```cmd
preconfigure   REM Detects Visual Studio, downloads submodules
configure      REM Runs meson setup
make           REM Runs ninja and packages result
```

The Meson build automatically handles MSVC configuration [meson.build:39-64](), setting:
- Include paths for radare2 headers
- Library search directories
- Windows-specific defines (`_WINDOWS`, `_WIN32`, `ZLIB_WINAPI`)
- Individual radare2 library linking

Sources: [meson.build:39-64](), [README.md:132-140]()

## Method 3: Pre-built Binary Installation

Pre-built binaries are available for Windows users who want to avoid compilation.

### Windows Binary Installation Process

```mermaid
flowchart TD
    Start["Windows Binary Installation"] --> Download["Download Latest Release<br/>github.com/radareorg/r2ghidra/releases"]
    Download --> Extract["Extract core_r2ghidra.dll<br/>and r2ghidra_sleigh.zip"]
    
    Extract --> FindPath["Find Plugin Directory<br/>r2 -hh | findstr R2_USER_PLUGINS"]
    FindPath --> ShowPath["Example:<br/>C:\\Users\\username\\AppData\\Local\\<br/>radare2\\plugins"]
    
    ShowPath --> CopyDLL["Copy core_r2ghidra.dll<br/>to R2_USER_PLUGINS"]
    CopyDLL --> ExtractSleigh["Extract r2ghidra_sleigh.zip<br/>to R2_USER_PLUGINS/r2ghidra_sleigh/"]
    
    ExtractSleigh --> Verify["Verify Installation<br/>r2 -<br/>pdg?"]
    
    Verify --> Success{"Plugin<br/>loaded?"}
    Success -->|Yes| Done["Installation Complete"]
    Success -->|No| Troubleshoot["Check:<br/>- radare2 version match<br/>- DLL architecture (x64)<br/>- File permissions"]
```

Sources: [README.md:92-105]()

**Installation Commands:**

```cmd
REM Step 1: Find plugin directory
r2 -hh | findstr R2_USER_PLUGINS

REM Step 2: Navigate to plugin directory
cd %R2_USER_PLUGINS%

REM Step 3: Copy downloaded DLL
copy C:\Downloads\core_r2ghidra.dll .

REM Step 4: Extract Sleigh specifications
unzip C:\Downloads\r2ghidra_sleigh-6.0.2.zip

REM Step 5: Verify
r2 -
[0x00000000]> pdg?
```

Sources: [README.md:92-105]()

## Installation Targets and Locations

r2ghidra supports two installation scopes: user-local and system-wide. The installation location affects where plugins are loaded from and who has access.

### Installation Path Resolution

```mermaid
flowchart TD
    Install["Install r2ghidra"] --> Target{"Installation<br/>Target"}
    
    Target -->|"User"| UserBase["User Base Path<br/>r2 -H R2_USER_PLUGINS"]
    Target -->|"System"| SysBase["System Base Path<br/>r2 -H R2_LIBR_PLUGINS"]
    
    UserBase --> UserFiles["User Files:<br/>~/.local/share/radare2/plugins/<br/>├── core_r2ghidra.so<br/>└── r2ghidra_sleigh/<br/>    ├── *.sla<br/>    ├── *.lspec<br/>    ├── *.pspec<br/>    └── *.cspec"]
    
    SysBase --> SysFiles["System Files:<br/>/usr/lib/radare2/plugins/<br/>├── core_r2ghidra.so<br/>└── r2ghidra_sleigh/<br/>    ├── *.sla<br/>    ├── *.lspec<br/>    ├── *.pspec<br/>    └── *.cspec"]
    
    UserFiles --> SetVar["Configuration Variable:<br/>r2ghidra.sleighhome"]
    SysFiles --> SetVar
    
    SetVar --> AutoDetect["Auto-detected at runtime:<br/>src/core_ghidra.cpp"]
```

Sources: [meson.build:30-36](), [src/Makefile:101-125](), [README.md:84-87]()

### Installation Target Comparison

| Aspect | User Installation | System Installation |
|--------|-------------------|---------------------|
| **Permissions** | No root required | Requires root/admin |
| **Location** | `~/.local/share/radare2/plugins/` | `/usr/lib/radare2/plugins/` (Linux)<br/>`C:\radare2\lib\plugins\` (Windows) |
| **r2pm Command** | `r2pm -ci r2ghidra` | `r2pm -g -ci r2ghidra` |
| **Make Target** | `make user-install` | `make install` |
| **Meson Install** | `meson install -C b` (default) | `meson install -C b` (with sudo) |
| **Accessibility** | Current user only | All system users |
| **Updates** | User can update freely | Requires admin for updates |
| **SLEIGHHOME** | `~/.local/share/radare2/plugins/r2ghidra_sleigh` | `/usr/share/radare2/plugins/r2ghidra_sleigh` |

Sources: [src/Makefile:103-125](), [README.md:21]()

### Make Installation Targets

The Makefile [src/Makefile:103-125]() provides these installation targets:

**`make install` (System Installation):**
- Installs to `$(DESTDIR)$(PLUGDIR)` where `PLUGDIR` defaults to `$(R2_LIBR_PLUGINS)`
- Requires root permissions on Unix-like systems
- Removes old `asm*ghidra` and `anal*ghidra` plugins (deprecated)
- On macOS, applies code signing with `codesign -f -s -`

**`make user-install` (User Installation):**
- Overrides `PLUGDIR` to `$(R2_USER_PLUGINS)`
- No special permissions required
- Installs to user's home directory
- Calls standard `make install` with user paths

**`make uninstall` / `make user-uninstall`:**
- Removes plugin libraries matching `*ghidra*.$(R2_LIBEXT)`
- Removes `sleighc` binary from `BINDIR`

Sources: [src/Makefile:103-125]()

## Verification and Post-Installation

After installation, verify r2ghidra is correctly loaded:

```bash
# Check if plugin is loaded
r2 -
[0x00000000]> pdg?
Usage: pdg  # Native Ghidra decompiler plugin
| pdg           # Decompile current function with the Ghidra decompiler
...

# Verify SLEIGHHOME path
[0x00000000]> e r2ghidra.sleighhome
/home/user/.local/share/radare2/plugins/r2ghidra_sleigh

# List available Sleigh languages
[0x00000000]> pdgs
x86:LE:32:default
x86:LE:64:default
ARM:LE:32:v7
AARCH64:LE:64:default
...
```

Sources: [README.md:48-82]()

---

# Page: Platform-Specific Setup

# Platform-Specific Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [Makefile.acr](Makefile.acr)
- [configure](configure)
- [configure.acr](configure.acr)
- [meson.build](meson.build)
- [preconfigure.bat](preconfigure.bat)

</details>



## Purpose and Scope

This document details the platform-specific build requirements, toolchain setup, and configuration procedures for r2ghidra on Windows, macOS, and Linux. For general installation methods and instructions, see [Installation Methods](#2.1). For post-installation configuration options, see [Configuration Options](#2.3).

---

## Platform Overview

r2ghidra supports three primary platforms with distinct build toolchains and requirements. The following table summarizes the key differences:

| Platform | Primary Build System | Compiler | Package Manager | Architecture Support |
|----------|---------------------|----------|-----------------|---------------------|
| Linux | ACR/Make, Meson | GCC/Clang | apt, pkg-config | x86_64, aarch64 |
| macOS | ACR/Make | Clang | Homebrew (optional) | x86_64, arm64 |
| Windows | Meson | MSVC 2019/2022 | pip (Python) | x64 |

Sources: [.github/workflows/ci.yml:14-216](), [meson.build:38-67]()

---

## Linux Setup

### Prerequisites

Linux builds require the following system dependencies:

**Required Packages:**
- `git` - Version control for submodule management
- `pkg-config` or `pkgconf` - Package configuration tool
- `radare2` and `radare2-dev` - Core r2 framework and development headers
- `build-essential` - Standard C/C++ build toolchain (gcc, g++, make)

**Optional (for Meson builds):**
- `python3-pip` - Python package manager
- `ninja` - Fast build system
- `meson` - Build system (≥0.50.1)

### Build Toolchain Configuration

#### ACR/Make Build System

The ACR (Auto Config for Radare) build system is the traditional build method for Linux:

```mermaid
graph TB
    subgraph "ACR/Make Build Flow (Linux)"
        Preconfigure[preconfigure script<br/>Initializes submodules]
        Configure[configure script<br/>Detects dependencies]
        PkgConfig[pkg-config<br/>Resolves r2 libraries]
        Make[make -j4<br/>Builds plugins]
        Install[make install/user-install<br/>Deploys plugins]
    end
    
    Preconfigure --> Configure
    Configure --> PkgConfig
    PkgConfig --> Make
    Make --> Install
    
    Configure -.checks.-> R2Core["r_core<br/>(via pkg-config)"]
    Configure -.checks.-> R2Asm["r_asm<br/>(via pkg-config)"]
    Configure -.checks.-> R2Anal["r_anal<br/>(via pkg-config)"]
```

**ACR Build Steps:**

1. **Submodule initialization:**
   ```bash
   ./preconfigure
   ```
   This initializes the `ghidra-native`, `pugixml`, and `zlib` submodules required for the build.

2. **Configuration:**
   ```bash
   ./configure --prefix=/usr
   ```
   The configure script performs dependency detection and generates `config.mk` and `Makefile`.

3. **Compilation:**
   ```bash
   make -j4
   ```
   Compiles the plugins using parallel jobs.

4. **Installation:**
   ```bash
   make install          # System-wide (/usr/lib/radare2/plugins)
   make user-install     # User-local (~/.local/share/radare2/plugins)
   ```

Sources: [.github/workflows/ci.yml:24-25](), [configure:1-568](), [configure.acr:1-27]()

#### Meson Build System

The Meson build system provides cross-platform build support with better dependency management:

```mermaid
graph TB
    subgraph "Meson Build Flow (Linux)"
        Preconfigure2[preconfigure script<br/>Initializes submodules]
        MesonSetup[meson b<br/>Configure build directory]
        NinjaBuild[ninja -C b<br/>Compile plugins]
        NinjaInstall[ninja -C b install<br/>Deploy to system]
    end
    
    Preconfigure2 --> MesonSetup
    MesonSetup --> NinjaBuild
    NinjaBuild --> NinjaInstall
    
    MesonSetup -.queries.-> R2PlugDir["r2 -HR2_LIBR_PLUGINS<br/>Plugin directory"]
    MesonSetup -.finds.-> R2Dep["r_core dependency<br/>(via pkg-config)"]
```

**Meson Build Steps:**

1. **Install Meson and Ninja:**
   ```bash
   pip install ninja meson
   ```

2. **Configure build:**
   ```bash
   ./preconfigure
   meson b
   ```
   Meson creates a build directory `b/` with configured build files.

3. **Build:**
   ```bash
   ninja -C b
   ```

4. **Install:**
   ```bash
   sudo ninja -C b install
   ```

Sources: [.github/workflows/ci.yml:127-131](), [meson.build:1-122]()

### Dependency Resolution Details

The build system uses `pkg-config` to locate radare2 libraries. The following configuration occurs in the ACR configure script:

- **r_core detection:** [configure:414-425]()
- **r_asm detection:** [configure:427-438]()
- **r_anal detection:** [configure:440-451]()

If `pkg-config` cannot find these packages, the build will fail with a clear error message. Ensure radare2-dev is installed:

```bash
# Debian/Ubuntu
wget https://github.com/radareorg/radare2/releases/download/6.0.2/radare2_6.0.2_amd64.deb
wget https://github.com/radareorg/radare2/releases/download/6.0.2/radare2-dev_6.0.2_amd64.deb
sudo dpkg -i radare2*.deb
```

Sources: [.github/workflows/ci.yml:44-48](), [configure:414-451]()

### Plugin Installation Directories

Linux supports two installation modes:

| Installation Type | Directory | Command | Permission Required |
|------------------|-----------|---------|---------------------|
| System-wide | `/usr/lib/radare2/plugins` | `make install` | Yes (sudo) |
| User-local | `~/.local/share/radare2/plugins` | `make user-install` | No |

The plugin directory is determined by:
- ACR: `r2 -H R2_LIBR_PLUGINS` [configure:498-506]()
- Meson: `radare2 -HR2_LIBR_PLUGINS` [meson.build:30-36]()

Sources: [configure:498-506](), [meson.build:30-36]()

---

## macOS Setup

### Architecture Considerations

macOS builds support both Intel (x86_64) and Apple Silicon (arm64) architectures. The build system uses the `ARCH` environment variable to control the target architecture.

```mermaid
graph TB
    subgraph "macOS Multi-Architecture Build"
        Start[Start Build]
        CheckArch{ARCH variable}
        BuildX64["Build for x86_64<br/>Intel Macs"]
        BuildARM["Build for arm64<br/>Apple Silicon"]
        InstallR2["Install radare2 PKG<br/>sudo installer -pkg"]
        BuildPlugin["Build r2ghidra<br/>./configure && make"]
        CreatePkg["Package r2ghidra<br/>make -C dist/macos"]
        
        Start --> CheckArch
        CheckArch -->|ARCH=x86_64| BuildX64
        CheckArch -->|ARCH=arm64| BuildARM
        BuildX64 --> InstallR2
        BuildARM --> InstallR2
        InstallR2 --> BuildPlugin
        BuildPlugin --> CreatePkg
    end
```

Sources: [.github/workflows/ci.yml:141-183]()

### Prerequisites

**Required Tools:**
- Xcode Command Line Tools (includes clang, make, git)
- radare2 (built from source or installed via package)

**Installation:**
```bash
# Install Xcode Command Line Tools
xcode-select --install

# Clone radare2
git clone --depth=1 --branch 6.0.4 https://github.com/radareorg/radare2
```

Sources: [.github/workflows/ci.yml:155-156]()

### Build Process

#### Building radare2 Package

macOS requires building radare2 as a package first:

```bash
cd radare2
make -C dist/macos ARCH=x86_64  # For Intel Macs
# or
make -C dist/macos ARCH=arm64   # For Apple Silicon
```

Install the generated package:
```bash
sudo installer -pkg dist/macos/*.pkg -target /
```

Sources: [.github/workflows/ci.yml:157-162]()

#### Building r2ghidra

After radare2 is installed:

```bash
./preconfigure
./configure
make -j4
make user-install
```

The `preconfigure` script initializes Git submodules, and `configure` detects the installed radare2 instance.

Sources: [.github/workflows/ci.yml:163-168]()

### Architecture-Specific Packaging

To create distributable packages for each architecture:

```bash
# Set target architecture
export ARCH=x86_64  # or arm64

# Build and package
make -C dist/macos ARCH=$ARCH
make install DESTDIR=/tmp/r2ghidra

# Create tarball
cd /tmp/r2ghidra
tar czvf ../r2ghidra-macos-${ARCH}.tar.gz *
```

This creates architecture-specific artifacts:
- `r2ghidra-6.0.2-macos-x86_64.zip`
- `r2ghidra-6.0.2-macos-arm64.zip`

Sources: [.github/workflows/ci.yml:169-174]()

### Platform-Specific Notes

**Register Profile Generation:** The ACR build system automatically configures architecture-specific settings through the configure script, which detects the target architecture from the build environment.

**Library Paths:** macOS uses `-Wl,-install_name,` instead of `-Wl,-R` for setting library paths [configure:220-224]().

Sources: [configure:220-224]()

---

## Windows Setup

### Build Environment Requirements

Windows builds use the Microsoft Visual C++ (MSVC) compiler with the Meson build system. The build requires:

**Required Software:**
- Microsoft Visual Studio 2019 or 2022 (Community, Professional, Enterprise, or BuildTools)
- Python 3.12 or later
- Git for Windows

**Python Dependencies:**
- `ninja` - Build system
- `meson` - Build configuration
- `wget` - Download utility

Sources: [.github/workflows/ci.yml:186-216](), [preconfigure.bat:1-39]()

### Visual Studio Configuration

```mermaid
graph TB
    subgraph "Windows Build Environment Setup"
        Start[Start preconfigure.bat]
        CheckCL{cl.exe available?}
        FindVS["Search for Visual Studio<br/>2022/2019 editions"]
        VS2022Ent["VS 2022 Enterprise<br/>C:\Program Files\...\2022\Enterprise"]
        VS2022Com["VS 2022 Community<br/>C:\Program Files\...\2022\Community"]
        VS2019Com["VS 2019 Community<br/>C:\Program Files (x86)\...\2019\Community"]
        VS2019Ent["VS 2019 Enterprise"]
        VS2019Prof["VS 2019 Professional"]
        VS2019BT["VS 2019 BuildTools"]
        CallVCVars["Call vcvarsall.bat x64<br/>Set MSVC environment"]
        InitSubmodules["git submodule update --init<br/>Initialize dependencies"]
        Ready[Build Environment Ready]
        
        Start --> CheckCL
        CheckCL -->|Yes| InitSubmodules
        CheckCL -->|No| FindVS
        FindVS --> VS2022Ent
        FindVS --> VS2022Com
        FindVS --> VS2019Com
        FindVS --> VS2019Ent
        FindVS --> VS2019Prof
        FindVS --> VS2019BT
        VS2022Ent --> CallVCVars
        VS2022Com --> CallVCVars
        VS2019Com --> CallVCVars
        VS2019Ent --> CallVCVars
        VS2019Prof --> CallVCVars
        VS2019BT --> CallVCVars
        CallVCVars --> InitSubmodules
        InitSubmodules --> Ready
    end
```

Sources: [preconfigure.bat:9-37]()

### Preconfiguration Script

The `preconfigure.bat` script automates the Visual Studio environment setup:

**Detection Order (by priority):**
1. Existing `cl.exe` in PATH (already configured)
2. Visual Studio 2022 Enterprise
3. Visual Studio 2022 Community
4. Visual Studio 2019 Community
5. Visual Studio 2019 Enterprise
6. Visual Studio 2019 Professional
7. Visual Studio 2019 BuildTools

**Environment Variables Set:**
- `PKG_CONFIG_PATH=%CD%\radare2\lib\pkgconfig` [preconfigure.bat:3]()
- `PATH=%CD%\radare2\bin;%PATH%` [preconfigure.bat:4]()
- `VSARCH=x64` [preconfigure.bat:5]()

Sources: [preconfigure.bat:1-39]()

### Build Process

#### Step 1: Environment Setup

```batch
REM Run preconfigure to initialize environment
preconfigure.bat
```

This script:
1. Initializes Git submodules (`ghidra-native`, `pugixml`, `zlib`)
2. Configures Visual Studio toolchain
3. Sets up PKG_CONFIG_PATH for radare2 detection

Sources: [.github/workflows/ci.yml:207-212](), [preconfigure.bat:7-37]()

#### Step 2: Install Dependencies

```batch
pip install ninja meson wget
```

Sources: [.github/workflows/ci.yml:198-199]()

#### Step 3: Install Radare2

Windows builds use precompiled radare2 binaries:

```batch
python -m wget https://github.com/radareorg/radare2/releases/download/6.0.4/radare2-6.0.4-w64.zip -o r2.zip
python3 -m zipfile -e r2.zip .
mv radare2-6.0.4-w64 radare2
```

This extracts radare2 into a `radare2/` directory in the current path.

Sources: [.github/workflows/ci.yml:201-206]()

#### Step 4: Build r2ghidra

```batch
call preconfigure.bat
call configure.bat
call make.bat
```

The build artifacts are placed in `destdir/r2ghidra-w64.zip`.

Sources: [.github/workflows/ci.yml:208-212]()

### Windows-Specific Build Configuration

The Meson build system applies Windows-specific compiler flags and library detection:

**Compiler Defines:**
```cpp
-D_WINDOWS
-D_WIN32
-DZLIB_WINAPI
```

**Library Search Paths:**
- Local build directory: `{source_dir}\radare2\lib`
- System installation: `C:\radare2\lib`

**Required Libraries (detected via find_library):**
- `r_core`, `r_io`, `r_bin`, `r_cons`, `r_asm`, `r_esil`, `r_arch`, `r_flag`, `r_reg`, `r_util`, `r_anal`, `r_config`

Sources: [meson.build:39-67]()

### Include Directory Configuration

Windows builds require explicit include directories for radare2 headers:

```
radare2/include/libr
radare2/include/libr/sdb
```

This differs from Unix systems where pkg-config automatically provides the correct include paths.

Sources: [meson.build:40-43]()

---

## Platform-Specific Build Variables

### Environment Variable Summary

The following table shows platform-specific environment variables used during builds:

| Variable | Linux | macOS | Windows | Description |
|----------|-------|-------|---------|-------------|
| `CC` | gcc/clang | clang | N/A (MSVC) | C compiler |
| `CXX` | g++/clang++ | clang++ | cl.exe | C++ compiler |
| `PKG_CONFIG` | pkg-config | pkg-config | N/A | Package config tool |
| `ARCH` | Detected | x86_64/arm64 | x64 | Target architecture |
| `PKG_CONFIG_PATH` | System default | System default | `radare2\lib\pkgconfig` | pkg-config search path |
| `PREFIX` | `/usr/local` | `/usr/local` | N/A | Install prefix |
| `R2_PREFIX` | Detected | Detected | `radare2\` | Radare2 installation |

Sources: [configure:187-192](), [preconfigure.bat:3-5](), [meson.build:30-67]()

### Compiler Detection Flow

```mermaid
graph TB
    subgraph "Cross-Platform Compiler Detection"
        Start[Start Configuration]
        Platform{Platform?}
        
        LinuxCompiler["Linux:<br/>Check for g++/clang++<br/>via test compilation"]
        MacOSCompiler["macOS:<br/>Use system clang++<br/>from Xcode"]
        WindowsCompiler["Windows:<br/>Use MSVC cl.exe<br/>from vcvarsall.bat"]
        
        CrossCheck{Cross-compiling?}
        HostPrefix["Use HOST-CXX<br/>(e.g., arm-linux-g++)"]
        SystemCXX["Use system CXX"]
        
        TestCompile["Compile test.cxx:<br/>#include <iostream>"]
        Success[Configuration Complete]
        Fail[Error: Cannot create executables]
        
        Start --> Platform
        Platform -->|Linux| LinuxCompiler
        Platform -->|macOS| MacOSCompiler
        Platform -->|Windows| WindowsCompiler
        
        LinuxCompiler --> CrossCheck
        MacOSCompiler --> CrossCheck
        
        CrossCheck -->|Yes| HostPrefix
        CrossCheck -->|No| SystemCXX
        
        HostPrefix --> TestCompile
        SystemCXX --> TestCompile
        WindowsCompiler --> TestCompile
        
        TestCompile -->|Success| Success
        TestCompile -->|Failure| Fail
    end
```

Sources: [configure:326-343]()

### Plugin Directory Resolution

The installation directory for plugins is determined differently on each platform:

**Resolution Order:**
1. **Query radare2:** `r2 -HR2_LIBR_PLUGINS` returns the configured plugin directory
2. **Fallback (Meson only):** `{prefix}/lib/radare2/plugins`

**Typical Directories:**
- **Linux:** `/usr/lib/radare2/plugins` (system) or `~/.local/share/radare2/plugins` (user)
- **macOS:** `/usr/local/lib/radare2/plugins` (system) or `~/.local/share/radare2/plugins` (user)
- **Windows:** `C:\radare2\lib\radare2\plugins` or user AppData directory

Sources: [meson.build:30-36](), [configure:498-506]()

---

## CI/CD Platform Matrix

The continuous integration system tests all platform combinations to ensure compatibility:

| Job Name | OS | radare2 Source | Build System | Purpose |
|----------|-----|----------------|--------------|---------|
| `r2git` | Ubuntu 22.04 | Git (master) | ACR/Make | Test with latest r2 |
| `linux-deb` | Ubuntu 22.04 | Debian package | ACR/Make | Release builds |
| `linux-meson` | Ubuntu 22.04 | Debian package | Meson | Alternative build system |
| `macos-pkg` (x86_64) | macOS latest | Git (6.0.4) | ACR/Make | Intel Mac builds |
| `macos-pkg` (arm64) | macOS latest | Git (6.0.4) | ACR/Make | Apple Silicon builds |
| `w64` | Windows latest | Binary (6.0.4) | Meson | Windows builds |

Each job performs:
1. Dependency installation
2. Plugin compilation
3. Installation verification
4. Decompilation smoke test: `r2 -qc 'af;pdg' /bin/ls`

Sources: [.github/workflows/ci.yml:14-216]()

---

# Page: Configuration Options

# Configuration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/core_ghidra.cpp](src/core_ghidra.cpp)

</details>



This document provides comprehensive reference for all r2ghidra configuration variables, their effects on decompilation behavior, and how they are implemented in the codebase. Configuration variables control various aspects of the decompilation process including output formatting, optimization behavior, architecture selection, and debugging features.

For information about setting up SLEIGHHOME and Sleigh processor specifications, see [Sleigh Language Management](#3.3). For details on how these configurations affect the internal decompilation pipeline, see [Decompilation Pipeline](#4.2).

## Configuration System Architecture

All r2ghidra configuration variables are prefixed with `r2ghidra.` and are registered with radare2's configuration system during plugin initialization. The configuration system is implemented through the `ConfigVar` class which provides type-safe access to configuration values and optional callback functions for change notifications.

```mermaid
graph TB
    subgraph "Configuration Registration"
        CoreInit["r2ghidra_core_init()"]
        ConfigVars["ConfigVar::vars_all<br/>Static variable list"]
        GetAll["ConfigVar::GetAll()"]
    end
    
    subgraph "Configuration Variables"
        SleighHome["cfg_var_sleighhome<br/>SLEIGHHOME path"]
        SleighID["cfg_var_sleighid<br/>Custom Sleigh ID"]
        Anal["cfg_var_anal<br/>R2 variable analysis"]
        CmtCpp["cfg_var_cmt_cpp<br/>C++ comment style"]
        CmtIndent["cfg_var_cmt_indent<br/>Comment indent"]
        Indent["cfg_var_indent<br/>Code indent"]
        LineLen["cfg_var_linelen<br/>Max line length"]
        MaxImplRef["cfg_var_maximplref<br/>Max implicit refs"]
        RawPtr["cfg_var_rawptr<br/>Raw pointers"]
        Verbose["cfg_var_verbose<br/>Verbose warnings"]
        Casts["cfg_var_casts<br/>Show casts"]
        Fixups["cfg_var_fixups<br/>Pcode fixups"]
        RoProp["cfg_var_roprop<br/>Read-only propagation"]
        Timeout["cfg_var_timeout<br/>Decompilation timeout"]
    end
    
    subgraph "Access Methods"
        GetInt["GetInt(cfg)"]
        GetBool["GetBool(cfg)"]
        GetString["GetString(cfg)"]
        Set["Set(cfg, value)"]
    end
    
    subgraph "radare2 Config System"
        RConfig["RConfig<br/>core->config"]
        r_config_set["r_config_set()"]
        r_config_get["r_config_get()"]
        r_config_set_cb["r_config_set_cb()"]
    end
    
    CoreInit --> GetAll
    GetAll --> ConfigVars
    ConfigVars --> SleighHome
    ConfigVars --> SleighID
    ConfigVars --> Anal
    ConfigVars --> CmtCpp
    ConfigVars --> CmtIndent
    ConfigVars --> Indent
    ConfigVars --> LineLen
    ConfigVars --> MaxImplRef
    ConfigVars --> RawPtr
    ConfigVars --> Verbose
    ConfigVars --> Casts
    ConfigVars --> Fixups
    ConfigVars --> RoProp
    ConfigVars --> Timeout
    
    SleighHome --> r_config_set_cb
    SleighID --> r_config_set
    Anal --> r_config_set
    
    GetInt --> r_config_get
    GetBool --> r_config_get
    GetString --> r_config_get
    Set --> r_config_set
    
    r_config_set_cb --> RConfig
    r_config_set --> RConfig
    r_config_get --> RConfig
```

**Configuration Variable Registration Flow**

Sources: [src/core_ghidra.cpp:34-80](), [src/core_ghidra.cpp:724-764]()

### ConfigVar Class Structure

The `ConfigVar` class provides a type-safe wrapper around radare2's configuration system. Each configuration variable is defined as a static instance with a name, default value, description, and optional callback function.

```mermaid
classDiagram
    class ConfigVar {
        -string name
        -char* defval
        -char* desc
        -ConfigVarCb callback
        -static vector~ConfigVar*~ vars_all
        +ConfigVar(var, defval, desc, callback)
        +GetName() const char*
        +GetDefault() const char*
        +GetDesc() const char*
        +GetCallback() ConfigVarCb
        +GetInt(cfg) ut64
        +GetBool(cfg) bool
        +GetString(cfg) string
        +Set(cfg, value) void
        +static GetAll() vector~ConfigVar*~
    }
    
    class SleighHomeCallback {
        <<function>>
        +SleighHomeConfig(user, data) bool
    }
    
    class RadareConfig {
        <<radare2>>
        +r_config_get(cfg, name)
        +r_config_set(cfg, name, value)
        +r_config_set_cb(cfg, name, value, cb)
    }
    
    ConfigVar --> SleighHomeCallback : uses
    ConfigVar --> RadareConfig : interfaces with
```

**ConfigVar Class and Integration with radare2**

Sources: [src/core_ghidra.cpp:34-55](), [src/core_ghidra.cpp:706-715]()

## Configuration Variables Reference

### Architecture and Processor Selection

#### r2ghidra.sleighhome

| Property | Value |
|----------|-------|
| Type | String (path) |
| Default | `""` (auto-detected) |
| Description | Path to directory containing Sleigh processor specification files |
| Callback | `SleighHomeConfig` |
| Environment Variable | `SLEIGHHOME` |

**Purpose:** Specifies the directory containing Ghidra's Sleigh processor specification files (`*.sla`, `*.lspec`, `*.pspec`, `*.cspec`). When set, the callback function reinitializes the Sleigh architecture system and rescans for available processor definitions.

**Callback Behavior:** When this variable changes, `SleighHomeConfig` is invoked which calls:
- `SleighArchitecture::shutdown()` to clean up existing architecture state
- `SleighArchitecture::specpaths = FileManage()` to reset file paths
- `SleighArchitecture::scanForSleighDirectories()` to discover specification files

**Auto-Detection:** If not explicitly set, r2ghidra attempts to locate SLEIGHHOME automatically through `SleighAsm::getSleighHome()` during initialization.

Sources: [src/core_ghidra.cpp:62](), [src/core_ghidra.cpp:527-537](), [src/core_ghidra.cpp:706-715]()

#### r2ghidra.lang

| Property | Value |
|----------|-------|
| Type | String |
| Default | `""` (auto-detected) |
| Description | Custom Sleigh ID to override automatic architecture detection |
| Format | `architecture:endianness:bits:variant` (e.g., `x86:LE:32:default`) |

**Purpose:** Overrides the automatic Sleigh language selection. When empty, r2ghidra uses `SleighIdFromCore()` to automatically determine the appropriate Sleigh ID based on `asm.arch`, `asm.bits`, `asm.cpu`, and `cfg.bigendian` settings.

**Usage in Code:** The value is retrieved in `Decompile()` and passed to `R2Architecture` constructor, which uses it for Sleigh translator initialization.

Sources: [src/core_ghidra.cpp:63](), [src/core_ghidra.cpp:167]()

### Code Formatting and Style

#### r2ghidra.cmt.cpp

| Property | Value |
|----------|-------|
| Type | Boolean |
| Default | `true` |
| Description | Use C++ style comments (`//`) instead of C style (`/* */`) |

**Effect:** Controls whether `PrintC::setCPlusPlusStyleComments()` or `PrintC::setCStyleComments()` is called in `ApplyPrintCConfig()`.

Sources: [src/core_ghidra.cpp:65](), [src/core_ghidra.cpp:146-149]()

#### r2ghidra.cmt.indent

| Property | Value |
|----------|-------|
| Type | Integer |
| Default | `4` |
| Description | Number of spaces to indent comments from code |

**Effect:** Passed to `PrintC::setLineCommentIndent()` to control comment alignment.

Sources: [src/core_ghidra.cpp:66](), [src/core_ghidra.cpp:158]()

#### r2ghidra.indent

| Property | Value |
|----------|-------|
| Type | Integer |
| Default | `4` |
| Description | Number of spaces per indentation level for code blocks |

**Effect:** Passed to `PrintC::setIndentIncrement()` to control code block indentation.

Sources: [src/core_ghidra.cpp:71](), [src/core_ghidra.cpp:157]()

#### r2ghidra.linelen

| Property | Value |
|----------|-------|
| Type | Integer |
| Default | `120` |
| Description | Maximum line length before wrapping |

**Effect:** Passed to `PrintC::setMaxLineSize()` to control line wrapping behavior.

Sources: [src/core_ghidra.cpp:72](), [src/core_ghidra.cpp:159]()

### Decompilation Behavior

#### r2ghidra.vars

| Property | Value |
|----------|-------|
| Type | Boolean |
| Default | `false` |
| Description | Honor local variable and argument analysis from radare2 |
| Warning | May cause segmentation faults if enabled |

**Purpose:** When enabled, r2ghidra uses radare2's variable analysis results instead of performing its own variable analysis. This is experimental and marked as potentially unstable.

Sources: [src/core_ghidra.cpp:64]()

#### r2ghidra.maximplref

| Property | Value |
|----------|-------|
| Type | Integer |
| Default | `2` |
| Description | Maximum number of references to an expression before showing an explicit variable |

**Effect:** Set via `R2Architecture::max_implied_ref`. Controls when the decompiler creates explicit variables versus inlining expressions. Higher values result in more expression inlining.

Sources: [src/core_ghidra.cpp:73](), [src/core_ghidra.cpp:169]()

#### r2ghidra.rawptr

| Property | Value |
|----------|-------|
| Type | Boolean |
| Default | `true` |
| Description | Show unknown global variables as raw addresses instead of synthetic variable names |

**Effect:** Set via `R2Architecture::setRawPtr()`. When enabled, unresolved global references display as addresses (e.g., `*(0x401000)`) instead of generated names (e.g., `DAT_00401000`).

Sources: [src/core_ghidra.cpp:74](), [src/core_ghidra.cpp:171]()

#### r2ghidra.casts

| Property | Value |
|----------|-------|
| Type | Boolean |
| Default | `false` |
| Description | Show type casts where needed in decompiled output |

**Effect:** Inverted and passed to `R2PrintC::setOptionNoCasts()`. When enabled, explicit type casts are shown in the decompiled code.

Sources: [src/core_ghidra.cpp:76](), [src/core_ghidra.cpp:179-180]()

#### r2ghidra.fixups

| Property | Value |
|----------|-------|
| Type | Boolean |
| Default | `false` |
| Description | Apply P-code fixups for improved decompilation quality |

**Effect:** When enabled, calls `PcodeFixupPreprocessor::fixupSharedReturnJumpToRelocs()` to preprocess the function's P-code before decompilation. Currently handles shared return blocks and jump table relocations.

Sources: [src/core_ghidra.cpp:77](), [src/core_ghidra.cpp:188-190]()

#### r2ghidra.roprop

| Property | Value |
|----------|-------|
| Type | Integer (0-4) |
| Default | `0` |
| Description | Level of read-only constant propagation |

**Effect:** Set via `R2Architecture::readonlypropagate`. Controls how aggressively the decompiler propagates constant values from read-only memory sections. Higher values result in more aggressive propagation.

Sources: [src/core_ghidra.cpp:78](), [src/core_ghidra.cpp:170]()

### Debugging and Diagnostics

#### r2ghidra.verbose

| Property | Value |
|----------|-------|
| Type | Boolean |
| Default | `false` |
| Description | Show verbose warning messages during decompilation |

**Effect:** When enabled, warnings collected in `R2Architecture::getWarnings()` are displayed via `Funcdata::warningHeader()` prefixed with `[r2ghidra]`.

Sources: [src/core_ghidra.cpp:75](), [src/core_ghidra.cpp:208-212]()

#### r2ghidra.timeout

| Property | Value |
|----------|-------|
| Type | Integer (milliseconds) |
| Default | `0` (disabled) |
| Description | Decompilation timeout in milliseconds (Unix only) |

**Effect:** When non-zero on Unix systems, decompilation runs in a forked process with a timeout. If decompilation exceeds the timeout, the process is killed. This prevents infinite loops or extremely long decompilation times from hanging radare2.

**Platform Support:** Only functional on Unix-like systems. On other platforms, a warning is displayed and the timeout is ignored.

Sources: [src/core_ghidra.cpp:79](), [src/core_ghidra.cpp:630-683]()

## Configuration Flow Through Decompilation

The following diagram shows how configuration variables flow through the decompilation process and which components they affect:

```mermaid
graph TB
    subgraph "User Configuration"
        UserCmd["radare2 command:<br/>e r2ghidra.var=value"]
        RConfig["RConfig<br/>core->config"]
    end
    
    subgraph "Configuration Retrieval"
        Decompile["Decompile()<br/>function"]
        ApplyPrintC["ApplyPrintCConfig()"]
        GetInt["ConfigVar::GetInt/Bool/String()"]
    end
    
    subgraph "Architecture Setup"
        R2ArchInit["R2Architecture constructor<br/>cfg_var_sleighid.GetString()"]
        ArchProps["Architecture Properties<br/>max_implied_ref<br/>readonlypropagate<br/>setRawPtr()"]
    end
    
    subgraph "Print Configuration"
        PrintCProps["PrintC Properties<br/>setCPlusPlusStyleComments()<br/>setIndentIncrement()<br/>setLineCommentIndent()<br/>setMaxLineSize()"]
        R2PrintC["R2PrintC<br/>setOptionNoCasts()"]
    end
    
    subgraph "Decompilation Engine"
        Action["Action::perform()<br/>Decompilation analysis"]
        PcodeFixup["PcodeFixupPreprocessor<br/>if cfg_var_fixups"]
        Warnings["Warning Display<br/>if cfg_var_verbose"]
    end
    
    subgraph "Output Generation"
        DocFunction["arch.print->docFunction()"]
        CodeOutput["Formatted C code output"]
    end
    
    UserCmd --> RConfig
    RConfig --> GetInt
    
    Decompile --> GetInt
    GetInt --> R2ArchInit
    GetInt --> ApplyPrintC
    GetInt --> Action
    
    R2ArchInit --> ArchProps
    ArchProps --> Action
    
    ApplyPrintC --> PrintCProps
    ApplyPrintC --> R2PrintC
    
    Action --> PcodeFixup
    Action --> Warnings
    Action --> DocFunction
    
    PrintCProps --> DocFunction
    R2PrintC --> DocFunction
    DocFunction --> CodeOutput
```

**Configuration Data Flow in Decompilation Process**

Sources: [src/core_ghidra.cpp:142-160](), [src/core_ghidra.cpp:162-261]()

## Variable Impact by Component

This table shows which configuration variables affect each major component of r2ghidra:

| Component | Configuration Variables | File Location |
|-----------|------------------------|---------------|
| **R2Architecture** | `sleighhome`, `lang`, `maximplref`, `rawptr`, `roprop` | [src/core_ghidra.cpp:167-172]() |
| **PrintC/R2PrintC** | `cmt.cpp`, `cmt.indent`, `indent`, `linelen`, `casts` | [src/core_ghidra.cpp:142-160](), [src/core_ghidra.cpp:179-180]() |
| **PcodeFixupPreprocessor** | `fixups` | [src/core_ghidra.cpp:188-190]() |
| **Decompilation Flow** | `verbose`, `timeout` | [src/core_ghidra.cpp:208-212](), [src/core_ghidra.cpp:630-683]() |
| **Sleigh System** | `sleighhome`, `lang` | [src/core_ghidra.cpp:706-715]() |

## Usage Examples

### Viewing Current Configuration

To see all r2ghidra configuration variables and their current values:

```
[0x00000000]> e?r2ghidra.
      r2ghidra.casts: Show type casts where needed
    r2ghidra.cmt.cpp: C++ comment style
 r2ghidra.cmt.indent: Comment indent
      r2ghidra.fixups: Apply pcode fixups
     r2ghidra.indent: Indent increment
       r2ghidra.lang: Custom Sleigh ID to override auto-detection
    r2ghidra.linelen: Max line length
 r2ghidra.maximplref: Maximum number of references before showing explicit variable
     r2ghidra.rawptr: Show unknown globals as raw addresses instead of variables
     r2ghidra.roprop: Propagate read-only constants (0,1,2,3,4)
 r2ghidra.sleighhome: SLEIGHHOME
    r2ghidra.timeout: Run decompilation in separate process with timeout
       r2ghidra.vars: Honor local variable/argument analysis from r2
    r2ghidra.verbose: Show verbose warning messages while decompiling
```

### Adjusting Output Formatting

To use C-style comments with wider lines and smaller indentation:

```
e r2ghidra.cmt.cpp=false
e r2ghidra.linelen=160
e r2ghidra.indent=2
pdg
```

### Enabling Verbose Diagnostics

To see detailed warnings during decompilation:

```
e r2ghidra.verbose=true
pdg
```

Warnings will appear as comments in the decompiled output prefixed with `[r2ghidra]`.

### Overriding Architecture Selection

To force a specific Sleigh language regardless of automatic detection:

```
e r2ghidra.lang=x86:LE:64:default
pdg
```

### Setting Decompilation Timeout

To prevent long-running decompilations from hanging (Unix only):

```
e r2ghidra.timeout=5000   # 5 second timeout
pdg
```

### Enabling Type Casts and Fixups

For more explicit decompilation output:

```
e r2ghidra.casts=true
e r2ghidra.fixups=true
pdg
```

## Environment Variables

In addition to configuration variables set through radare2's `e` command, r2ghidra respects the following environment variable:

| Environment Variable | Equivalent Config | Description |
|---------------------|-------------------|-------------|
| `SLEIGHHOME` | `r2ghidra.sleighhome` | Path to Sleigh processor specifications directory |

If both the environment variable and configuration variable are set, the configuration variable takes precedence.

Sources: [src/core_ghidra.cpp:122](), [README.md:122]()

## Configuration Initialization Sequence

The configuration system is initialized during plugin loading:

```mermaid
sequenceDiagram
    participant r2 as "radare2 Core"
    participant init as "r2ghidra_core_init()"
    participant decompLib as "Decompiler Library"
    participant configVars as "ConfigVar::vars_all"
    participant sleighHome as "SetInitialSleighHome()"
    participant callback as "SleighHomeConfig()"
    
    r2->>init: Load plugin
    init->>decompLib: startDecompilerLibrary()
    init->>r2: r_arch_plugin_add()
    init->>r2: r_config_lock(false)
    
    loop For each ConfigVar
        init->>configVars: Get variable definition
        alt Has callback
            init->>r2: r_config_set_cb()
        else No callback
            init->>r2: r_config_set()
        end
        init->>r2: r_config_node_desc()
    end
    
    init->>r2: r_config_lock(true)
    init->>sleighHome: Initialize SLEIGHHOME
    sleighHome->>r2: Check existing value
    alt SLEIGHHOME not set
        sleighHome->>sleighHome: Auto-detect path
        sleighHome->>r2: Set detected path
        r2->>callback: Trigger SleighHomeConfig()
        callback->>decompLib: SleighArchitecture::shutdown()
        callback->>decompLib: scanForSleighDirectories()
    end
```

**Configuration Initialization and Callback Execution**

Sources: [src/core_ghidra.cpp:724-764](), [src/core_ghidra.cpp:527-537](), [src/core_ghidra.cpp:706-715]()

## Implementation Notes

### Thread Safety

Configuration access is protected by `decompiler_mutex`, a recursive mutex that prevents concurrent decompilation operations. The `DecompilerLock` RAII class acquires this mutex at the start of decompilation and releases it upon completion.

Sources: [src/core_ghidra.cpp:82-105]()

### Configuration Persistence

Configuration variables are stored in radare2's configuration system and persist across commands within a session. To make settings permanent across radare2 sessions, add them to `.radare2rc` or the project-specific configuration file.

### Callback Functions

Only `r2ghidra.sleighhome` has an associated callback (`SleighHomeConfig`). This callback is critical because it must reinitialize the entire Sleigh architecture system when the SLEIGHHOME path changes, ensuring that processor specifications are properly reloaded.

Sources: [src/core_ghidra.cpp:706-715]()

---

# Page: User Guide

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core_ghidra.cpp](src/core_ghidra.cpp)
- [test/db/extras/anal_ghidra](test/db/extras/anal_ghidra)
- [test/db/extras/ghidra](test/db/extras/ghidra)
- [test/db/extras/r2ghidra](test/db/extras/r2ghidra)

</details>



This guide provides practical information for using r2ghidra's decompilation and analysis features. It covers the command-line interface, output formats, configuration options, and common workflows for reverse engineering tasks.

For installation procedures, see [Installation and Setup](#2). For architectural details about how r2ghidra integrates with radare2 and Ghidra, see [Architecture and Design](#4).

## Overview

r2ghidra provides the `pdg` family of commands for decompiling binary code into C-like pseudocode. These commands integrate with radare2's analysis framework to leverage function information, symbols, types, and comments from your analysis session.

The typical workflow involves:
1. Loading a binary in radare2
2. Running initial analysis (`aaa`)
3. Navigating to a function
4. Using `pdg` commands to view decompiled output
5. Optionally configuring output formatting or type information

## Command Structure

All r2ghidra commands follow the `pdg` prefix pattern, where additional characters modify the behavior:

```mermaid
graph LR
    User["User Input"] --> CMD["pdg Command"]
    CMD --> Dispatcher["r2ghidra_core_cmd"]
    Dispatcher --> Routes["Command Router"]
    
    Routes --> pdg["pdg<br/>Basic Decompile"]
    Routes --> pdga["pdga<br/>Assembly View"]
    Routes --> pdgj["pdgj<br/>JSON Output"]
    Routes --> pdgx["pdgx<br/>XML Output"]
    Routes --> pdgo["pdgo<br/>Offset View"]
    Routes --> pdgsd["pdgsd<br/>P-code Disasm"]
    Routes --> pdgs["pdgs/pdgL<br/>List Languages"]
    Routes --> pdgss["pdgss<br/>Show Auto Lang"]
    Routes --> pdgp["pdgp<br/>Enable Plugin"]
    Routes --> pdgstar["pdg*<br/>As Comments"]
    Routes --> pdgd["pdgd<br/>Debug XML"]
    
    pdg --> Decompile["Decompile()"]
    pdga --> Decompile
    pdgj --> Decompile
    pdgx --> Decompile
    pdgo --> Decompile
    pdgstar --> Decompile
    pdgd --> Decompile
    
    pdgsd --> Disassemble["Disassemble()"]
    pdgs --> ListSleighLangs["ListSleighLangs()"]
    pdgss --> PrintAutoSleighLang["PrintAutoSleighLang()"]
    pdgp --> EnablePlugin["EnablePlugin()"]
```

Sources: [src/core_ghidra.cpp:583-627](), [src/core_ghidra.cpp:107-130]()

## Basic Decompilation Commands

### Standard Output Modes

| Command | Purpose | Example Use Case |
|---------|---------|------------------|
| `pdg` | Plain decompiled code | Reading function logic |
| `pdgo` | Code with offset annotations | Correlating decompiled code to assembly addresses |
| `pdga` | Side-by-side assembly and code | Understanding how C maps to assembly |
| `pdg*` | Code as r2 comment commands | Annotating disassembly with decompiled statements |

**Example: Basic decompilation**

```
[0x08048540]> s main
[0x08048540]> af
[0x08048540]> pdg

uint main(void)

{
    uchar auStack_7c [120];
    
    sym.imp.printf("IOLI Crackme Level 0x05\n");
    sym.imp.printf("Password: ");
    sym.imp.scanf(0x80486b2,auStack_7c);
    sym.check(auStack_7c);
    return 0;
}
```

Sources: [test/db/extras/r2ghidra:1-25](), [src/core_ghidra.cpp:162-261]()

### Output with Offsets

The `pdgo` command displays address offsets alongside decompiled code, useful for correlating pseudocode with assembly instructions:

```
[0x08048540]> pdgo

                  |
    0x08048540    |uint main(void)
                  |
                  |{
                  |    uchar auStack_7c [120];
                  |    
    0x08048566    |    sym.imp.printf("IOLI Crackme Level 0x05\n");
    0x08048572    |    sym.imp.printf("Password: ");
    0x08048585    |    sym.imp.scanf(0x80486b2,auStack_7c);
    0x08048590    |    sym.check(auStack_7c);
    0x0804859b    |    return 0;
                  |}
```

Sources: [test/db/extras/r2ghidra:27-67](), [src/core_ghidra.cpp:310-327]()

### Side-by-Side Assembly View

The `pdga` command displays assembly instructions alongside decompiled code in two columns:

```
[0x08048540]> pdga

                                                |
    0x08048540 push ebp                         |uint main(void)
                                                |
                                                |{
                                                |    uchar auStack_7c [120];
                                                |    
    0x08048566 call sym.imp.printf              |    sym.imp.printf("IOLI Crackme Level 0x05\n");
    0x08048572 call sym.imp.printf              |    sym.imp.printf("Password: ");
    0x08048585 call sym.imp.scanf               |    sym.imp.scanf(0x80486b2,auStack_7c);
    0x08048590 call sym.check                   |    sym.check(auStack_7c);
    0x0804859b ret                              |    return 0;
                                                |}
```

Sources: [test/db/extras/r2ghidra:27-67](), [src/core_ghidra.cpp:297-309]()

## Structured Data Output

### JSON Format

The `pdgj` command outputs decompiled code with detailed annotations in JSON format, suitable for programmatic processing:

```json
{
  "code": "\nulong main(uint param_1,ulong param_2)\n\n{ ... }",
  "annotations": [
    {
      "start": 7,
      "end": 11,
      "type": "function_name",
      "name": "main",
      "offset": 4198782
    },
    {
      "start": 17,
      "end": 24,
      "type": "function_parameter",
      "name": "param_1"
    }
  ]
}
```

Annotation types include:
- `function_name` - Function identifiers with addresses
- `function_parameter` - Function parameters
- `local_variable` - Local variables
- `global_variable` - Global variable references
- `constant_variable` - Constant values
- `offset` - Instruction addresses
- `syntax_highlight` - Syntax highlighting hints (datatype, keyword, etc.)

Sources: [test/db/extras/r2ghidra:295-720](), [src/core_ghidra.cpp:354-364]()

### XML Format

The `pdgx` command outputs raw XML containing both the function structure and formatted code:

```xml
<result>
  <function name="main" size="92">
    <localdb main="stack" lock="false">
      <symbollist>
        <mapsym>
          <symbol name="auStack_7c" typeref="..."/>
        </mapsym>
      </symbollist>
    </localdb>
    <ast>
      <!-- P-code operations -->
    </ast>
  </function>
  <code>
    <!-- Formatted XML with syntax markup -->
  </code>
</result>
```

Sources: [test/db/extras/r2ghidra:1728-2232](), [src/core_ghidra.cpp:225-234](), [src/core_ghidra.cpp:365-375]()

### Debug XML Output

The `pdgd` command outputs detailed internal state for debugging decompilation issues:

```
[0x08048540]> pdgd
```

This includes the complete Ghidra architecture state, database contents, and context information.

Sources: [src/core_ghidra.cpp:252-260](), [src/core_ghidra.cpp:586-587]()

## Sleigh Language Management

### Listing Available Languages

The `pdgs` or `pdgL` command lists all available Sleigh processor specifications:

```
[0x00000000]> pdgs
6502:LE:16:default
ARM:BE:32:v7
ARM:LE:32:v8
MIPS:BE:32:default
MIPS:LE:64:default
PowerPC:BE:32:default
x86:LE:16:Real Mode
x86:LE:32:default
x86:LE:64:default
...
```

The format is `PROCESSOR:ENDIAN:BITS:VARIANT`.

Sources: [src/core_ghidra.cpp:539-559](), [test/db/extras/ghidra:2266-2394]()

### Auto-Detected Language

The `pdgss` command shows which Sleigh language was automatically selected based on radare2's architecture settings:

```
[0x00000000]> pdgss
x86:LE:32:default:gcc
```

Sources: [src/core_ghidra.cpp:561-573](), [test/db/extras/r2ghidra:1-25]()

### Manually Setting Language

Use the `r2ghidra.lang` configuration variable to override automatic detection:

```
[0x00000000]> e r2ghidra.lang=ARM:LE:32:v8
```

Sources: [src/core_ghidra.cpp:63]()

## P-code Disassembly

The `pdgsd N` command disassembles N instructions and displays the corresponding P-code operations:

```
[0x08048540]> pdgsd 3
0x08048540: PUSH EBP
    (unique,0x20b00,4) = COPY EBP
    ESP = INT_SUB ESP, 0x4
0x08048541: MOV EBP,ESP
    EBP = COPY ESP
0x08048543: SUB ESP,0x88
    CF = INT_LESS ESP, 0x88
    OF = INT_SBORROW ESP, 0x88
    ESP = INT_SUB ESP, 0x88
    ...
```

P-code is Ghidra's intermediate representation showing low-level operations on registers and memory. This is useful for understanding instruction semantics.

Sources: [src/core_ghidra.cpp:496-525](), [test/db/extras/ghidra:2396-2500]()

## Configuration Variables

```mermaid
graph TB
    subgraph "Display Options"
        cmt_cpp["r2ghidra.cmt.cpp<br/>C++ vs C comment style"]
        cmt_indent["r2ghidra.cmt.indent<br/>Comment indentation"]
        indent["r2ghidra.indent<br/>Code indent size"]
        linelen["r2ghidra.linelen<br/>Max line length"]
        casts["r2ghidra.casts<br/>Show/hide type casts"]
    end
    
    subgraph "Analysis Behavior"
        vars["r2ghidra.vars<br/>Use r2 variable analysis"]
        rawptr["r2ghidra.rawptr<br/>Raw addresses vs symbols"]
        maximplref["r2ghidra.maximplref<br/>Implicit reference threshold"]
        roprop["r2ghidra.roprop<br/>Read-only constant propagation"]
    end
    
    subgraph "Advanced Options"
        sleighhome["r2ghidra.sleighhome<br/>Sleigh spec directory"]
        lang["r2ghidra.lang<br/>Override language"]
        verbose["r2ghidra.verbose<br/>Show warnings"]
        fixups["r2ghidra.fixups<br/>Apply P-code fixups"]
        timeout["r2ghidra.timeout<br/>Decompilation timeout"]
    end
    
    Config["Configuration System"] --> Display
    Config --> Analysis
    Config --> Advanced
    
    Display --> cmt_cpp
    Display --> cmt_indent
    Display --> indent
    Display --> linelen
    Display --> casts
    
    Analysis --> vars
    Analysis --> rawptr
    Analysis --> maximplref
    Analysis --> roprop
    
    Advanced --> sleighhome
    Advanced --> lang
    Advanced --> verbose
    Advanced --> fixups
    Advanced --> timeout
```

### Display Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `r2ghidra.cmt.cpp` | `true` | Use C++ style comments (`//`) instead of C style (`/* */`) |
| `r2ghidra.cmt.indent` | `4` | Number of spaces to indent comments |
| `r2ghidra.indent` | `4` | Number of spaces per indentation level |
| `r2ghidra.linelen` | `120` | Maximum characters per line before wrapping |
| `r2ghidra.casts` | `false` | Show explicit type casts in output |

Sources: [src/core_ghidra.cpp:65-76](), [src/core_ghidra.cpp:142-160]()

### Analysis Behavior

| Variable | Default | Description |
|----------|---------|-------------|
| `r2ghidra.vars` | `false` | Honor local variable/argument analysis from radare2 (experimental) |
| `r2ghidra.rawptr` | `true` | Show unknown global variables as raw addresses (e.g., `*0x804c034`) instead of symbol names |
| `r2ghidra.maximplref` | `2` | Maximum references to an expression before creating an explicit variable |
| `r2ghidra.roprop` | `0` | Read-only constant propagation level (0-4, higher = more aggressive) |

**Example: Raw pointer behavior**

```
[0x08049140]> e r2ghidra.rawptr=true
[0x08049140]> pdg
uint sym.get_global_array_entry(void)
{
    return *0x804c034;  // Raw address
}

[0x08049140]> e r2ghidra.rawptr=false
[0x08049140]> pdg
uint sym.get_global_array_entry(void)
{
    return uRam0804c034;  // Symbolic name
}
```

Sources: [src/core_ghidra.cpp:64](), [src/core_ghidra.cpp:74](), [test/db/extras/r2ghidra:233-261]()

### Advanced Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `r2ghidra.sleighhome` | (auto) | Path to Sleigh processor specification directory |
| `r2ghidra.lang` | (auto) | Override automatic Sleigh language detection (e.g., `x86:LE:32:default`) |
| `r2ghidra.verbose` | `false` | Display verbose warning messages during decompilation |
| `r2ghidra.fixups` | `false` | Apply P-code fixups for shared return jump patterns |
| `r2ghidra.timeout` | `0` | Decompilation timeout in milliseconds (UNIX only, 0=disabled) |

Sources: [src/core_ghidra.cpp:62-79]()

## Integration with radare2 Analysis

### Using radare2 Comments

r2ghidra automatically incorporates radare2 comments into decompiled output:

```
[0x08048540]> CCu base64:bWFpbiBzdGFydHMgaGVyZQ== @ 0x08048540
[0x08048540]> CCu base64:cHJpbnRmIGNhbGwgaGVyZQ== @ 0x08048566
[0x08048540]> pdg

uint main(void)
{
    uchar auStack_7c [120];
    
    //main starts here
    //printf call here
    sym.imp.printf("IOLI Crackme Level 0x05\n");
    ...
}
```

Sources: [test/db/extras/ghidra:2502-2533](), [src/core_ghidra.cpp:208-212]()

### Type Information

Use radare2's type commands to improve decompilation output:

```
[0x00000000]> to types.h           # Load type definitions
[0x00000000]> afvt arg1 MyStruct * # Set argument type
[0x00000000]> pdg                  # Decompile with type info
```

Sources: [test/db/extras/r2ghidra:1304-1380](), [test/db/extras/r2ghidra:1382-1470]()

## Common Workflows

### Basic Reverse Engineering Session

```mermaid
sequenceDiagram
    participant User
    participant r2["radare2"]
    participant r2g["r2ghidra"]
    participant Output
    
    User->>r2: Open binary
    User->>r2: aaa (analyze all)
    r2->>r2: Detect functions, symbols
    
    User->>r2: s main (seek to function)
    User->>r2: af (analyze function)
    
    User->>r2g: pdg (decompile)
    r2g->>r2: Query function info
    r2g->>r2: Query symbols
    r2g->>r2: Query types
    r2->>r2g: Function data
    r2g->>r2g: Run Ghidra decompiler
    r2g->>Output: Display C code
    
    User->>r2: Define types/comments
    User->>r2g: pdg (re-decompile)
    r2g->>Output: Display improved code
```

### Comparing Decompilation with Assembly

```bash
# Load binary and analyze
$ r2 binary
[0x00000000]> aaa

# Navigate to function
[0x00000000]> s sym.interesting_function
[0x08048540]> af

# View side-by-side
[0x08048540]> pdga

# View with offsets for correlation
[0x08048540]> pdgo

# Export as JSON for external tools
[0x08048540]> pdgj > output.json
```

### Architecture-Specific Analysis

```bash
# Check detected architecture
[0x00000000]> pdgss
ARM:LE:32:v7

# List available ARM variants
[0x00000000]> pdgs | grep ARM
ARM:BE:32:Cortex
ARM:BE:32:v7
ARM:LE:32:v8
...

# Override if needed
[0x00000000]> e r2ghidra.lang=ARM:LE:32:v8
[0x00000000]> pdg
```

Sources: [test/db/extras/r2ghidra:69-100](), [test/db/extras/r2ghidra:102-161]()

### Exporting Decompiled Code as Comments

The `pdg*` command generates radare2 comment commands that can be used to annotate the disassembly:

```
[0x08048540]> pdg*
CCu base64:c3ltLmltcC5zY2FuZigweDgwNDg2YjIsYXVTdGFja183Yyk= @ 0x8048585
CCu base64:bWFpbg== @ 0x8048540
CCu base64:cmV0dXJuIDA= @ 0x804859b
CCu base64:c3ltLmltcC5wcmludGYoIlBhc3N3b3JkOiAiKQ== @ 0x8048572
...
```

These commands can be executed to permanently add decompiled statements as comments at their corresponding assembly addresses.

Sources: [test/db/extras/r2ghidra:1728-1764](), [src/core_ghidra.cpp:343-353]()

### Enabling Sleigh-based Analysis Plugin

The `pdgp` command switches radare2 to use r2ghidra's Sleigh-based instruction analysis:

```
[0x00000000]> pdgp
[0x00000000]> e asm.arch
r2ghidra
[0x00000000]> e anal.arch  
r2ghidra
```

This enables r2ghidra to provide instruction analysis, ESIL generation, and register profiles based on Sleigh specifications.

Sources: [src/core_ghidra.cpp:575-581](), [test/db/extras/anal_ghidra:1-170]()

## Troubleshooting

### Verbose Mode

Enable verbose mode to see warning messages:

```
[0x00000000]> e r2ghidra.verbose=true
[0x00000000]> pdg
```

Warnings are displayed as comments in the decompiled output when issues are encountered.

Sources: [src/core_ghidra.cpp:75](), [src/core_ghidra.cpp:208-212]()

### Debug XML Output

If decompilation produces unexpected results, use `pdgd` to examine the internal state:

```
[0x00000000]> pdgd > debug.xml
```

This outputs detailed information about the decompiler's view of the function, including symbol tables, P-code operations, and data flow analysis.

Sources: [src/core_ghidra.cpp:252-260]()

### Timeout Protection

For functions that take too long to decompile (UNIX systems only):

```
[0x00000000]> e r2ghidra.timeout=5000  # 5 second timeout
[0x00000000]> pdg
```

The decompilation will run in a separate process and be killed if it exceeds the timeout.

Sources: [src/core_ghidra.cpp:79](), [src/core_ghidra.cpp:630-684]()

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/core_ghidra.cpp](src/core_ghidra.cpp)
- [test/db/extras/anal_ghidra](test/db/extras/anal_ghidra)
- [test/db/extras/ghidra](test/db/extras/ghidra)
- [test/db/extras/r2ghidra](test/db/extras/r2ghidra)

</details>



This page explains the fundamental workflow for using r2ghidra to decompile functions in binary files. It covers the essential commands and usage patterns needed to get decompiled output from analyzed code.

For information about configuring r2ghidra's behavior, see [Configuration Options](#2.3). For comprehensive command reference documentation, see [Command Reference](#3.2).

## Prerequisites

Before decompiling functions with r2ghidra, the following steps must be completed:

1. **Load a binary file** into radare2 (using `r2 <filename>` or opening within an r2 session)
2. **Perform function analysis** on the target function using `af` (analyze function) or `aaa` (analyze all)
3. **Seek to the function** you want to decompile using `s <function_name>` or `s <address>`

Without function analysis, r2ghidra cannot identify function boundaries, calling conventions, or local variables, resulting in decompilation errors.

Sources: [README.md:46-64](), [test/db/extras/r2ghidra:19-25]()

## Basic Decompilation Workflow

The typical workflow for decompiling a function consists of three steps:

```mermaid
graph LR
    A["Open Binary<br/>(r2 binary)"] --> B["Analyze Function<br/>(af / aaa)"]
    B --> C["Seek to Function<br/>(s main)"]
    C --> D["Decompile<br/>(pdg)"]
    D --> E["View Pseudocode<br/>Output"]
```

**Diagram: Basic Decompilation Workflow**

### Minimal Example

```bash
$ r2 /path/to/binary
[0x00000000]> aaa          # Analyze all functions
[0x00000000]> s main       # Seek to main function
[0x00000000]> pdg          # Decompile current function
```

This produces C-like pseudocode output showing the decompiled function.

Sources: [README.md:46-64](), [test/db/extras/r2ghidra:19-25]()

## Command Dispatcher Architecture

```mermaid
graph TB
    User["User Input:<br/>pdg, pdgj, pdga, etc."]
    
    User --> r2ghidra_core_cmd["r2ghidra_core_cmd()<br/>[core_ghidra.cpp:686-704]"]
    
    r2ghidra_core_cmd --> _cmd["_cmd()<br/>[core_ghidra.cpp:629-684]"]
    
    _cmd --> runcmd["runcmd()<br/>[core_ghidra.cpp:583-627]"]
    
    runcmd --> DecompileCmd_DEFAULT["DecompileCmd()<br/>DEFAULT mode<br/>[core_ghidra.cpp:283-401]"]
    runcmd --> DecompileCmd_XML["DecompileCmd()<br/>XML mode"]
    runcmd --> DecompileCmd_JSON["DecompileCmd()<br/>JSON mode"]
    runcmd --> DecompileCmd_DISASM["DecompileCmd()<br/>DISASM mode"]
    runcmd --> DecompileCmd_OFFSET["DecompileCmd()<br/>OFFSET mode"]
    runcmd --> DecompileCmd_STATEMENTS["DecompileCmd()<br/>STATEMENTS mode"]
    runcmd --> Disassemble["Disassemble()<br/>[core_ghidra.cpp:496-525]"]
    runcmd --> ListSleighLangs["ListSleighLangs()<br/>[core_ghidra.cpp:539-559]"]
    
    DecompileCmd_DEFAULT --> Decompile["Decompile()<br/>[core_ghidra.cpp:162-261]"]
    DecompileCmd_XML --> Decompile
    DecompileCmd_JSON --> Decompile
    DecompileCmd_DISASM --> Decompile
    DecompileCmd_OFFSET --> Decompile
    DecompileCmd_STATEMENTS --> Decompile
    
    Decompile --> R2Architecture["R2Architecture<br/>Setup context"]
    Decompile --> GhidraEngine["Ghidra Decompiler<br/>Engine"]
```

**Diagram: Command Processing Flow**

The command dispatcher in `runcmd()` routes commands to appropriate handlers based on the command suffix (e.g., `pdg` → DEFAULT mode, `pdgj` → JSON mode).

Sources: [src/core_ghidra.cpp:583-627](), [src/core_ghidra.cpp:686-704]()

## Core Commands

The primary decompilation command is `pdg`, which has several variants for different output formats:

| Command | Description | Output Format | Typical Use Case |
|---------|-------------|---------------|------------------|
| `pdg` | Basic decompile | Plain C pseudocode | Standard decompilation viewing |
| `pdgj` | JSON output | JSON with annotations | Programmatic access, IDE integration |
| `pdgx` | XML output | Ghidra XML format | Advanced analysis, debugging |
| `pdga` | Assembly side-by-side | Two-column disasm + decompile | Correlating assembly with pseudocode |
| `pdgo` | Decompile with offsets | Pseudocode with address offsets | Mapping code to binary addresses |
| `pdg*` | Comment output | r2 comment commands | Adding decompilation as comments |
| `pdgd` | Debug XML dump | Full debug XML | Troubleshooting decompilation issues |

Sources: [src/core_ghidra.cpp:107-130](), [src/core_ghidra.cpp:583-626]()

## Output Format Examples

### Standard Decompilation (`pdg`)

The default `pdg` command produces C-like pseudocode:

```c
uint main(void)

{
    uchar auStack_7c [120];
    
    sym.imp.printf("IOLI Crackme Level 0x05\n");
    sym.imp.printf("Password: ");
    sym.imp.scanf(0x80486b2,auStack_7c);
    sym.check(auStack_7c);
    return 0;
}
```

The output includes:
- Function signature with return type and parameters
- Local variable declarations with stack offsets
- Function calls with symbolic names (e.g., `sym.imp.printf`)
- Control flow structures (if/else, loops, switches)
- Return statements

Sources: [test/db/extras/r2ghidra:6-17]()

### Assembly Side-by-Side (`pdga`)

The `pdga` command displays assembly instructions alongside corresponding decompiled code:

```
                                            |
    0x08048540 push ebp                     |uint main(void)
                                            |
                                            |{
                                            |    uchar auStack_7c [120];
                                            |    
    0x08048566 call sym.imp.printf          |    sym.imp.printf("IOLI Crackme Level 0x05\n");
    0x08048572 call sym.imp.printf          |    sym.imp.printf("Password: ");
    0x08048585 call sym.imp.scanf           |    sym.imp.scanf(0x80486b2,auStack_7c);
    0x08048590 call sym.check               |    sym.check(auStack_7c);
    0x0804859b ret                          |    return 0;
                                            |}
```

This format is useful for understanding which assembly instructions correspond to each line of decompiled code.

Sources: [test/db/extras/r2ghidra:30-42]()

### Decompile with Offsets (`pdgo`)

The `pdgo` command includes address offsets at the beginning of each statement:

```c
                  |
    0x08048540    |uint main(void)
                  |
                  |{
                  |    uchar auStack_7c [120];
                  |    
    0x08048566    |    sym.imp.printf("IOLI Crackme Level 0x05\n");
    0x08048572    |    sym.imp.printf("Password: ");
    0x08048585    |    sym.imp.scanf(0x80486b2,auStack_7c);
    0x08048590    |    sym.check(auStack_7c);
    0x0804859b    |    return 0;
                  |}
```

This format helps identify the exact binary address where each statement begins, useful for correlating with disassembly or setting breakpoints.

Sources: [test/db/extras/r2ghidra:1745-1757]()

### JSON Output (`pdgj`)

The `pdgj` command produces structured JSON containing both the decompiled code and rich metadata:

```json
{
  "code": "\nulong main(uint param_1,ulong param_2)\n\n{\n    ...",
  "annotations": [
    {
      "start": 7,
      "end": 11,
      "type": "function_name",
      "name": "main",
      "offset": 4198782
    },
    {
      "start": 17,
      "end": 24,
      "type": "function_parameter",
      "name": "param_1"
    },
    ...
  ]
}
```

The JSON format includes:
- **code**: Complete decompiled pseudocode as a string
- **annotations**: Array of metadata for syntax highlighting, variable tracking, and offset mapping

Each annotation specifies character ranges in the code string and associates them with semantic information (variable names, function calls, offsets, types).

Sources: [test/db/extras/r2ghidra:298-713]()

### Comment Output (`pdg*`)

The `pdg*` command generates radare2 comment commands that can be executed to attach decompiled code as comments:

```
CCu base64:c3ltLmltcC5zY2FuZigweDgwNDg2YjIsYXVTdGFja183Yyk= @ 0x8048585
CCu base64:bWFpbg== @ 0x8048540
CCu base64:cmV0dXJuIDA= @ 0x804859b
```

This allows storing decompiled output as inline comments at specific addresses, making the decompilation persistent within the radare2 session.

Sources: [test/db/extras/r2ghidra:1759-1764]()

## Common Workflow Patterns

```mermaid
graph TB
    Start["Start r2 Session"]
    
    Start --> LoadBinary["Load Binary<br/>(r2 binary)"]
    
    LoadBinary --> AnalyzeAll["Analyze All<br/>(aaa)"]
    
    AnalyzeAll --> DecisionPoint{"What to<br/>decompile?"}
    
    DecisionPoint -->|"Known function"| SeekName["Seek by Name<br/>(s main)"]
    DecisionPoint -->|"Current location"| Current["Stay at Current<br/>Address"]
    DecisionPoint -->|"Specific address"| SeekAddr["Seek to Address<br/>(s 0x1234)"]
    
    SeekName --> CheckAnalysis["Check Analysis<br/>(afi)"]
    Current --> CheckAnalysis
    SeekAddr --> AnalyzeFunc["Analyze Function<br/>(af)"]
    
    AnalyzeFunc --> CheckAnalysis
    
    CheckAnalysis --> ChooseFormat{"Choose Output<br/>Format"}
    
    ChooseFormat -->|"Plain text"| PDG["pdg"]
    ChooseFormat -->|"With assembly"| PDGA["pdga"]
    ChooseFormat -->|"With offsets"| PDGO["pdgo"]
    ChooseFormat -->|"JSON for tools"| PDGJ["pdgj"]
    ChooseFormat -->|"As comments"| PDGStar["pdg*"]
    
    PDG --> ViewOutput["View Output"]
    PDGA --> ViewOutput
    PDGO --> ViewOutput
    PDGJ --> ProcessJSON["Process JSON<br/>in Tool"]
    PDGStar --> ExecuteComments["Execute Comment<br/>Commands"]
    
    ProcessJSON --> ViewOutput
    ExecuteComments --> ViewOutput
    
    ViewOutput --> NextAction{"Next Action?"}
    
    NextAction -->|"Decompile another"| DecisionPoint
    NextAction -->|"Adjust settings"| ConfigureE["Configure<br/>(e r2ghidra.*)"]
    NextAction -->|"Done"| End["End Session"]
    
    ConfigureE --> DecisionPoint
```

**Diagram: Complete Usage Workflow**

Sources: [README.md:46-64](), [test/db/extras/r2ghidra:1-100]()

### Pattern 1: Quick Function Inspection

For quickly viewing a known function:

```bash
[0x00000000]> aaa             # Analyze entire binary
[0x00000000]> s main          # Seek to main
[0x00000000]> pdg             # Decompile
```

Sources: [test/db/extras/r2ghidra:19-24]()

### Pattern 2: Exploring with Side-by-Side View

When correlating assembly with high-level code:

```bash
[0x00000000]> s sym.interesting_function
[0x00000000]> af              # Ensure function is analyzed
[0x00000000]> pdga            # View assembly + decompilation
```

Sources: [test/db/extras/r2ghidra:60-66]()

### Pattern 3: Exporting for External Tools

For programmatic processing:

```bash
[0x00000000]> s main
[0x00000000]> af
[0x00000000]> pdgj > main.json    # Export to file
```

The JSON output can be parsed by external tools to extract annotations, variable information, or perform automated analysis.

Sources: [test/db/extras/r2ghidra:715-719]()

### Pattern 4: Architecture Verification

To verify that r2ghidra correctly identified the architecture:

```bash
[0x00000000]> pdgss           # Show auto-detected Sleigh language
x86:LE:32:default:gcc
[0x00000000]> pdgs            # List all available languages
```

The `pdgss` command displays the automatically matched Sleigh Language ID, which determines how instructions are decoded and decompiled. If the wrong architecture is detected, you can override it using the `r2ghidra.lang` configuration variable.

Sources: [test/db/extras/r2ghidra:20](), [src/core_ghidra.cpp:561-573]()

## Supported Architectures

r2ghidra automatically detects the binary architecture and selects the appropriate Sleigh processor specification. Common architectures include:

| Architecture | Sleigh ID Examples | Notes |
|--------------|-------------------|-------|
| x86 32-bit | `x86:LE:32:default:gcc` | Protected mode, default calling convention |
| x86 64-bit | `x86:LE:64:default:gcc` | 64-bit mode with standard ABI |
| x86 16-bit | `x86:LE:16:Real Mode` | Real mode for legacy DOS/BIOS |
| ARM 32-bit | `ARM:LE:32:v7`, `ARM:LE:32:Cortex` | Various ARM versions |
| ARM 64-bit | `AARCH64:LE:64:v8A` | AArch64/ARM64 |
| MIPS | `MIPS:LE:32:default`, `MIPS:BE:64:default` | Both endiannesses, 32/64-bit |
| PowerPC | `PowerPC:BE:32:default`, `PowerPC:BE:64:default` | Big-endian variants |
| RISC-V | `RISCV:LE:32:RV32G`, `RISCV:LE:64:RV64G` | RISC-V with various extensions |

Use `pdgs` to see the complete list of supported architectures available in your r2ghidra installation.

Sources: [test/db/extras/r2ghidra:1-25](), [test/db/extras/r2ghidra:69-161](), [test/db/extras/ghidra:2268-2394]()

## Understanding Decompiled Output

### Variable Naming

r2ghidra generates variable names based on their storage location and usage:

- **Stack variables**: `auStack_7c`, `iStack_10` (array/unsigned, integer, with stack offset)
- **Parameters**: `param_1`, `param_2` (function parameters)
- **Temporary variables**: `iVar1`, `uVar2` (intermediate values)
- **Unaffected registers**: `in_FS_OFFSET` (register values that flow through without modification)

The naming convention includes type hints:
- `au` = array unsigned
- `i` = integer (signed)
- `u` = unsigned
- `p` = pointer

Sources: [test/db/extras/r2ghidra:6-17](), [test/db/extras/r2ghidra:1304-1369]()

### Function Calls

Function calls appear with their symbolic names when available:

- **Standard library**: `sym.imp.printf`, `sym.imp.malloc` (imported functions)
- **Local functions**: `sym.check`, `sym.Aeropause` (user-defined functions)
- **Unknown functions**: `func_0x0804abcd` (functions without symbols)

Addresses are shown for constant operands: `sym.imp.scanf(0x80486b2, auStack_7c)` indicates a format string at address 0x80486b2.

Sources: [test/db/extras/r2ghidra:11-14]()

### Control Flow

The decompiler reconstructs high-level control structures:

**If statements**:
```c
if (iVar2 == 0) {
    param_1[2] = 1;
}
```

**Switch statements**:
```c
switch(uVar1) {
case 0:
    sym.imp.printf("pure");
    break;
case 1:
    sym.imp.printf("reason");
    break;
}
```

**While loops**:
```c
while (uVar2 != 0) {
    *(uVar2 + 0x3ff) = 0x41;
    uVar2 = uVar2 - 1;
}
```

Sources: [test/db/extras/r2ghidra:1344-1361](), [test/db/extras/r2ghidra:208-220]()

## Troubleshooting Common Issues

### Error: "No function at this offset"

This error occurs when attempting to decompile without proper function analysis:

```bash
[0x00000000]> pdg
Ghidra Decompiler Error: No function at this offset
```

**Solution**: Analyze the function first with `af` or `aaa`:

```bash
[0x00000000]> af     # Analyze function at current offset
[0x00000000]> pdg    # Now decompile
```

Sources: [src/core_ghidra.cpp:164-166]()

### Error: "No function in Scope"

This error indicates that the function was analyzed but not properly registered in the Ghidra scope:

```bash
[0x00000000]> af
[0x00000000]> pdg
Ghidra Decompiler Error: No function in Scope
```

**Solution**: This typically indicates a problem with the function boundaries. Try re-analyzing:

```bash
[0x00000000]> af-    # Remove function analysis
[0x00000000]> af     # Re-analyze
[0x00000000]> pdg
```

Sources: [src/core_ghidra.cpp:182-184]()

### Verifying Architecture Detection

If decompilation output looks incorrect, verify the detected architecture:

```bash
[0x00000000]> pdgss
x86:LE:32:default:gcc
```

If the wrong architecture is detected, manually override it:

```bash
[0x00000000]> e r2ghidra.lang=ARM:LE:32:v7
[0x00000000]> pdg
```

Sources: [src/core_ghidra.cpp:561-573](), [README.md:66-82]()

## Next Steps

After mastering basic decompilation:

- **Configure behavior**: See [Configuration Options](#2.3) for customizing output formatting, type display, and analysis depth
- **Explore advanced commands**: See [Command Reference](#3.2) for detailed documentation of all `pdg*` command variants
- **Manage architectures**: See [Sleigh Language Management](#3.3) for working with processor specifications and handling exotic architectures

Sources: [README.md:66-87]()

---

# Page: Command Reference

# Command Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core_ghidra.cpp](src/core_ghidra.cpp)
- [test/db/extras/anal_ghidra](test/db/extras/anal_ghidra)
- [test/db/extras/ghidra](test/db/extras/ghidra)
- [test/db/extras/r2ghidra](test/db/extras/r2ghidra)

</details>



This page documents all `pdg*` commands provided by r2ghidra for decompilation and Sleigh-based analysis. These commands integrate Ghidra's decompiler engine into radare2's command interface.

For information about configuring decompiler behavior, see [Configuration Options](#2.3). For details about the decompilation pipeline internals, see [Decompilation Pipeline](#4.2).

## Overview

All r2ghidra commands begin with the `pdg` prefix. The command must be executed at a valid function location (use `s <address>` to seek and `af` to analyze the function first). The commands produce different output formats and views of the decompiled code.

**Command Dispatch Flow**

```mermaid
graph TB
    User["User Input: pdg*"]
    Dispatch["runcmd()<br/>[core_ghidra.cpp:583-627]"]
    
    User --> Dispatch
    
    Dispatch --> Basic["Basic Decompilation<br/>pdg, pdgj, pdgx, pdg*"]
    Dispatch --> Display["Display Modes<br/>pdgo, pdga"]
    Dispatch --> Sleigh["Sleigh Management<br/>pdgs, pdgss, pdgsd, pdgp"]
    Dispatch --> Debug["Debug Output<br/>pdgd"]
    
    Basic --> DecompileCmd["DecompileCmd()<br/>[core_ghidra.cpp:283-401]"]
    Display --> DecompileCmd
    
    DecompileCmd --> Decompile["Decompile()<br/>[core_ghidra.cpp:162-261]"]
    
    Decompile --> R2Arch["R2Architecture<br/>Architecture Context"]
    Decompile --> GhidraEngine["Ghidra Decompiler<br/>Action Pipeline"]
    Decompile --> Output["Output Formatting<br/>R2PrintC, CodeXML"]
```

Sources: [src/core_ghidra.cpp:583-627](), [src/core_ghidra.cpp:283-401](), [src/core_ghidra.cpp:162-261]()

## Basic Decompilation Commands

### Command Summary Table

| Command | Output Format | Description |
|---------|---------------|-------------|
| `pdg` | C-like code | Default decompilation with syntax highlighting |
| `pdgj` | JSON | Structured output with code and annotations |
| `pdgx` | XML | Complete function XML with P-code details |
| `pdg*` | r2 commands | Decompiled code as `CCu` comment commands |

### pdg - Standard Decompilation

Decompiles the current function and displays C-like pseudocode.

**Example:**
```c
uint main(void)

{
    uchar auStack_7c [120];
    
    sym.imp.printf("IOLI Crackme Level 0x05\n");
    sym.imp.printf("Password: ");
    sym.imp.scanf(0x80486b2,auStack_7c);
    sym.check(auStack_7c);
    return 0;
}
```

The output includes:
- Function signature with inferred return type and parameters
- Local variable declarations with stack offsets
- Decompiled statements with function calls resolved to symbols
- Control flow structures (if/else, loops, switch)

**Implementation:** [src/core_ghidra.cpp:588-589]() dispatches to `DecompileMode::DEFAULT`, which calls [src/core_ghidra.cpp:328-341]() to print the annotated code using `r_codemeta_print()`.

Sources: [src/core_ghidra.cpp:588-589](), [src/core_ghidra.cpp:328-341](), [test/db/extras/r2ghidra:1-25]()

### pdgj - JSON Output

Outputs decompiled code with rich annotation metadata in JSON format. Useful for programmatic consumption and IDE integration.

**Example Structure:**
```json
{
  "code": "\nulong main(uint param_1,ulong param_2)\n\n{ ... }\n",
  "annotations": [
    {
      "start": 1,
      "end": 6,
      "type": "syntax_highlight",
      "syntax_highlight": "datatype"
    },
    {
      "start": 7,
      "end": 11,
      "type": "function_name",
      "name": "main",
      "offset": 4198782
    }
  ]
}
```

**Annotation Types:**
- `function_name` - Function call references with target offset
- `function_parameter` - Parameter usage locations
- `local_variable` - Local variable references
- `global_variable` - Global variable references with offset
- `constant_variable` - String literals and constants with offset
- `syntax_highlight` - Token types (datatype, keyword, etc.)
- `offset` - Instruction offset mapping

**Implementation:** [src/core_ghidra.cpp:594-595]() uses `DecompileMode::JSON`, which outputs via [src/core_ghidra.cpp:354-363]() using `r_codemeta_print_json()`.

Sources: [src/core_ghidra.cpp:594-595](), [src/core_ghidra.cpp:354-363](), [test/db/extras/r2ghidra:295-720]()

### pdgx - XML Output

Generates complete XML representation of the decompiled function, including:
- Function metadata (name, size, prototype)
- Local database (stack layout, variable symbols)
- AST (Abstract Syntax Tree) with operation nodes
- High-level variable information with type data

**Usage:** Primarily for debugging and detailed analysis. The XML format matches Ghidra's internal representation.

**Implementation:** [src/core_ghidra.cpp:591-592]() uses `DecompileMode::XML`, wrapping output in `<result><function>...</function><code>...</code></result>` tags at [src/core_ghidra.cpp:225-233]() and [src/core_ghidra.cpp:366-373]().

Sources: [src/core_ghidra.cpp:591-592](), [src/core_ghidra.cpp:225-233](), [test/db/extras/r2ghidra:1766-1979]()

### pdg* - Comment Export

Exports each decompiled statement as a radare2 comment command (`CCu`), allowing the pseudocode to be stored as annotations in the r2 database.

**Example Output:**
```
CCu base64:c3ltLmltcC5zY2FuZigweDgwNDg2YjIsYXVTdGFja183Yyk= @ 0x8048585
CCu base64:bWFpbg== @ 0x8048540
CCu base64:cmV0dXJuIDA= @ 0x804859b
```

**Use Case:** The commands can be executed to persist decompilation results as comments that display in disassembly view.

**Implementation:** [src/core_ghidra.cpp:600-601]() uses `DecompileMode::STATEMENTS`, outputting via [src/core_ghidra.cpp:343-352]() with `r_codemeta_print_comment_cmds()`.

Sources: [src/core_ghidra.cpp:600-601](), [src/core_ghidra.cpp:343-352](), [test/db/extras/r2ghidra:1759-1764]()

## Display Mode Commands

### pdgo - Decompilation with Offsets

Displays decompilation with address offsets aligned in a left column, mapping each statement to its original instruction address.

**Example:**
```
                  |
    0x08048540    |uint main(void)
                  |
                  |{
                  |    uchar auStack_7c [120];
                  |    
    0x08048566    |    sym.imp.printf("IOLI Crackme Level 0x05\n");
    0x08048572    |    sym.imp.printf("Password: ");
    0x08048585    |    sym.imp.scanf(0x80486b2,auStack_7c);
    0x08048590    |    sym.check(auStack_7c);
    0x0804859b    |    return 0;
                  |}
```

**Features:**
- Each high-level statement shows corresponding instruction offset
- Comments also display with their associated offset
- Addresses are properly aligned even with large base addresses

**Implementation:** [src/core_ghidra.cpp:597-598]() uses `DecompileMode::OFFSET`. The offset display is generated by [src/core_ghidra.cpp:310-326]() using `r_codemeta_line_offsets()` and `r_codemeta_print()`.

Sources: [src/core_ghidra.cpp:597-598](), [src/core_ghidra.cpp:310-326](), [test/db/extras/ghidra:2234-2264]()

### pdga - Assembly Alongside Decompilation

Displays assembly instructions in the left column with corresponding decompiled code on the right, creating a side-by-side view.

**Example:**
```
                                                |
    0x08048540 push ebp                         |uint main(void)
                                                |
                                                |{
                                                |    uchar auStack_7c [120];
                                                |    
    0x08048566 call sym.imp.printf              |    sym.imp.printf("IOLI Crackme Level 0x05\n");
    0x08048572 call sym.imp.printf              |    sym.imp.printf("Password: ");
    0x08048585 call sym.imp.scanf               |    sym.imp.scanf(0x80486b2,auStack_7c);
    0x08048590 call sym.check                   |    sym.check(auStack_7c);
    0x0804859b ret                              |    return 0;
                                                |}
```

**Use Case:** Ideal for understanding how high-level code maps to assembly, useful during reverse engineering and debugging.

**Implementation:** [src/core_ghidra.cpp:617-618]() uses `DecompileMode::DISASM`, outputting via [src/core_ghidra.cpp:297-308]() using `r_codemeta_print_disasm()`.

Sources: [src/core_ghidra.cpp:617-618](), [src/core_ghidra.cpp:297-308](), [test/db/extras/r2ghidra:27-67]()

## Sleigh Language Commands

These commands manage Sleigh processor specifications that define instruction semantics for decompilation.

```mermaid
graph TB
    pdgs["pdgs / pdgL"]
    pdgss["pdgss"]
    pdgsd["pdgsd N"]
    pdgp["pdgp"]
    
    SLEIGHHOME["SLEIGHHOME Directory<br/>*.sla, *.lspec, *.pspec"]
    ArchMap["ArchMap<br/>r2 → Sleigh ID mapping<br/>[src/ArchMap.cpp]"]
    SleighArch["SleighArchitecture<br/>Language Descriptions<br/>[libdecomp]"]
    
    pdgs --> SleighArch
    SleighArch --> SLEIGHHOME
    
    pdgss --> ArchMap
    ArchMap --> |"SleighIdFromCore()"| Detection["Auto-detection<br/>asm.arch, asm.bits<br/>cfg.bigendian"]
    
    pdgsd --> Translate["Sleigh Translator<br/>P-code Generation<br/>[src/core_ghidra.cpp:496-525]"]
    Translate --> SLEIGHHOME
    
    pdgp --> Enable["EnablePlugin()<br/>[core_ghidra.cpp:575-581]"]
    Enable --> |"Set asm.arch=r2ghidra"| R2Config["radare2 Config"]
```

Sources: [src/core_ghidra.cpp:539-573](), [src/ArchMap.cpp]()

### pdgs - List Sleigh Languages

Displays all available Sleigh language specifications found in the `SLEIGHHOME` directory. This is an alias for `pdgL`.

**Example Output:**
```
6502:LE:16:default
ARM:LE:32:v7
ARM:LE:32:v8
MIPS:BE:32:default
PowerPC:BE:32:default
x86:LE:32:default
x86:LE:64:default
```

**Format:** `<arch>:<endian>:<bits>:<variant>[:<compiler>]`

**Implementation:** [src/core_ghidra.cpp:539-559]() calls `R2Architecture::getLanguageDescriptions()` which scans the SLEIGHHOME directory for `*.ldefs` files.

Sources: [src/core_ghidra.cpp:539-559](), [test/db/extras/ghidra:2266-2394]()

### pdgss - Show Auto-detected Language

Displays the Sleigh language ID automatically detected based on radare2's current architecture settings (`asm.arch`, `asm.bits`, `cfg.bigendian`).

**Example:**
```
x86:LE:32:default:gcc
```

**Use Case:** Verify that r2ghidra correctly maps the loaded binary's architecture to a Sleigh specification.

**Implementation:** [src/core_ghidra.cpp:561-573]() calls `SleighIdFromCore()` defined in [src/ArchMap.cpp]() which maps r2 architecture identifiers to Sleigh language IDs.

Sources: [src/core_ghidra.cpp:561-573](), [src/ArchMap.cpp](), [test/db/extras/r2ghidra:19-25]()

### pdgsd N - P-code Disassembly

Disassembles N instructions at the current offset using Sleigh and displays both assembly and the generated P-code operations.

**Example:**
```
0x08048540: push ebp
    (unique,0x20b00,4) = COPY EBP
    ESP = INT_SUB ESP, 0x4

0x08048541: mov ebp, esp
    EBP = COPY ESP

0x08048543: sub esp, 0x88
    CF = INT_LESS ESP, 0x88
    OF = INT_SBORROW ESP, 0x88
    ESP = INT_SUB ESP, 0x88
    SF = INT_SLESS ESP, 0x0
    ZF = INT_EQUAL ESP, 0x0
```

**P-code Operations:** Show Ghidra's intermediate representation (IR) used for decompilation, including:
- Register operations (`COPY`, `INT_ADD`, `INT_SUB`)
- Flag updates (`CF`, `ZF`, `SF`, `OF`)
- Memory access (`LOAD`, `STORE`)
- Temporary variables (`unique` space)

**Implementation:** [src/core_ghidra.cpp:609-610]() calls `Disassemble()` at [src/core_ghidra.cpp:496-525]() which uses `PcodeRawOut` (defined [src/core_ghidra.cpp:418-494]()) to emit P-code.

Sources: [src/core_ghidra.cpp:496-525](), [src/core_ghidra.cpp:418-494](), [test/db/extras/ghidra:2396-2500]()

### pdgp - Enable Sleigh Plugin

Switches radare2's `asm.arch` and `anal.arch` to use r2ghidra's Sleigh-based disassembler and analyzer.

**Effect:**
```
r_config_set(core->config, "r2ghidra.lang", id.c_str());
r_config_set(core->config, "asm.cpu", id.c_str());
r_config_set(core->config, "asm.arch", "r2ghidra");
r_config_set(core->config, "anal.arch", "r2ghidra");
```

**Use Case:** Use Sleigh disassembly/analysis instead of radare2's native plugins. Useful for architectures with better Sleigh support or for consistency with decompilation.

**Implementation:** [src/core_ghidra.cpp:620-621]() calls `EnablePlugin()` at [src/core_ghidra.cpp:575-581]().

Sources: [src/core_ghidra.cpp:575-581](), [src/core_ghidra.cpp:620-621]()

## Debug Commands

### pdgd - Debug XML Dump

Generates a complete XML dump of the architecture state and analysis context. This includes all Ghidra internal structures used during decompilation.

**Output Sections:**
- `<save_state>` - Complete decompiler state
- `<db>` - Symbol database
- `<context_points>` - Processor context tracking
- `<commentdb>` - Comment storage
- `<stringmanage>` - String constant management

**Use Case:** Debugging decompilation issues, understanding Ghidra's internal representation, or filing bug reports.

**Implementation:** [src/core_ghidra.cpp:585-586]() uses `DecompileMode::DEBUG_XML`, encoding the architecture state via [src/core_ghidra.cpp:252-257]() using `arch.encode()`.

Sources: [src/core_ghidra.cpp:585-586](), [src/core_ghidra.cpp:252-257](), [test/db/extras/r2ghidra:1980-2233]()

## Command Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant CorePlugin["core_ghidra_plugin"]
    participant CommandHandler["runcmd()<br/>[core_ghidra.cpp:583]"]
    participant DecompileCmd["DecompileCmd()"]
    participant Decompile["Decompile()"]
    participant R2Arch["R2Architecture"]
    participant GhidraAction["Action Pipeline"]
    participant Output["Output Formatter"]
    
    User->>CorePlugin: pdg* command
    CorePlugin->>CommandHandler: Route command
    
    alt Decompilation command
        CommandHandler->>DecompileCmd: mode = DEFAULT/JSON/XML/etc
        DecompileCmd->>Decompile: Execute decompilation
        Decompile->>R2Arch: Create architecture context
        Decompile->>GhidraAction: action->perform(*func)
        GhidraAction-->>Decompile: Return AST
        Decompile->>Output: Format output
        Output-->>User: Display result
    else Sleigh management
        CommandHandler->>CommandHandler: ListSleighLangs() or<br/>PrintAutoSleighLang() or<br/>Disassemble()
        CommandHandler-->>User: Display result
    end
```

Sources: [src/core_ghidra.cpp:583-684](), [src/core_ghidra.cpp:283-401](), [src/core_ghidra.cpp:162-261]()

## Command Options and Environment

### Required Setup

1. **Analyze function:** Commands require a valid function at the current offset. Use `af` to analyze if needed.
2. **Set SLEIGHHOME:** Either set the `SLEIGHHOME` environment variable or the `r2ghidra.sleighhome` config variable.

### Configuration Variables

The following r2 configuration variables affect command behavior:

| Variable | Default | Description |
|----------|---------|-------------|
| `r2ghidra.sleighhome` | auto-detected | Path to Sleigh specification directory |
| `r2ghidra.lang` | auto-detected | Override Sleigh language ID |
| `r2ghidra.indent` | 4 | Indentation spaces in output |
| `r2ghidra.linelen` | 120 | Maximum line length |
| `r2ghidra.cmt.cpp` | true | Use C++ style comments (//) |
| `r2ghidra.casts` | false | Show explicit type casts |
| `r2ghidra.rawptr` | true | Show raw addresses vs variable names |
| `r2ghidra.verbose` | false | Show decompiler warnings |

**Configuration Details:** See [Configuration Options](#2.3) for complete reference.

Sources: [src/core_ghidra.cpp:62-79](), [src/core_ghidra.cpp:142-160]()

## Error Handling

Commands gracefully handle errors and display messages:

**Example Error:**
```
Ghidra Decompiler Error: No function at this offset
```

**Common Issues:**
1. **No function found:** Ensure you're at a valid function start. Use `af` to analyze.
2. **Missing SLEIGHHOME:** Set environment variable or `r2ghidra.sleighhome` config.
3. **Unsupported architecture:** Check `pdgs` output for available architectures.
4. **Decompilation timeout:** Increase `r2ghidra.timeout` if decompilation is slow.

**Error Handling Implementation:** [src/core_ghidra.cpp:378-399]() catches `LowlevelError` exceptions and formats error messages. JSON mode wraps errors in JSON structure.

Sources: [src/core_ghidra.cpp:273-279](), [src/core_ghidra.cpp:378-399](), [src/core_ghidra.cpp:630-684]()

## Performance Considerations

### Timeout Protection (Unix only)

The `r2ghidra.timeout` variable (in milliseconds) enables forked execution with timeout protection. If decompilation exceeds the timeout, the process is killed.

**Implementation:** [src/core_ghidra.cpp:630-684]() uses `fork()` and `select()` on Unix systems to implement timeout. Not available on Windows.

Sources: [src/core_ghidra.cpp:630-684]()

### Thread Safety

All decompilation commands acquire `decompiler_mutex` (defined [src/core_ghidra.cpp:82-105]()) to prevent concurrent access to Ghidra's decompiler engine, which is not thread-safe.

Sources: [src/core_ghidra.cpp:82-105](), [src/core_ghidra.cpp:264]()

---

# Page: Sleigh Language Management

# Sleigh Language Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ArchMap.cpp](src/ArchMap.cpp)
- [src/ArchMap.h](src/ArchMap.h)
- [src/SleighAsm.cpp](src/SleighAsm.cpp)
- [src/anal_ghidra.cpp](src/anal_ghidra.cpp)
- [src/core_ghidra.cpp](src/core_ghidra.cpp)

</details>



This page describes how to query, configure, and manage Sleigh processor language specifications in r2ghidra. Sleigh is Ghidra's architecture specification system that defines instruction semantics, registers, and calling conventions for various processors.

For information about using decompilation commands, see [Command Reference](#3.2). For architecture-level details about how Sleigh specifications are used internally, see [Sleigh Processor Support](#4.4).

---

## Sleigh Language Overview

Sleigh languages are processor specifications that enable r2ghidra to disassemble and decompile code for different architectures. Each language is identified by a **Sleigh ID**, a colon-separated string with the following format:

```
processor:endianness:bits:variant:compiler
```

**Examples:**
- `x86:LE:64:default:gcc` - x86-64 with GCC conventions
- `ARM:LE:32:v7:gcc` - 32-bit ARM v7
- `AARCH64:LE:64:v8A:gcc` - 64-bit ARM (AArch64)
- `MIPS:BE:32:default:gcc` - Big-endian MIPS

### Sleigh Specification Files

Sleigh languages are defined by four file types stored in the SLEIGHHOME directory:

| File Type | Description | Example |
|-----------|-------------|---------|
| `.ldefs` | Language definition index | Lists all available processors |
| `.pspec` | Processor specification | Register layouts, program counter |
| `.cspec` | Compiler specification | Calling conventions, stack pointer |
| `.sla` | Compiled Sleigh | Pre-compiled instruction semantics |

Sources: [src/SleighAsm.cpp:200-258](), [src/core_ghidra.cpp:62-63]()

---

## Querying Available Languages

### Listing All Languages

Use the `pdgs` command (or its alias `pdgL`) to list all Sleigh languages available in SLEIGHHOME:

```
[0x00000000]> pdgs
6502:BE:16:default:default
6502:LE:16:default:default
68000:BE:32:Coldfire:default
68000:BE:32:MC68020:default
ARM:BE:32:v7:default
ARM:LE:32:v7:default
AARCH64:LE:64:v8A:default
MIPS:BE:32:default:default
MIPS:LE:32:default:default
x86:LE:16:Real Mode:gcc
x86:LE:32:default:gcc
x86:LE:64:default:gcc
...
```

The command collects all `.ldefs` files from SLEIGHHOME and displays their language IDs in sorted order.

**Implementation:** The `ListSleighLangs()` function calls `R2Architecture::getLanguageDescriptions()` to retrieve all available languages and prints their IDs.

Sources: [src/core_ghidra.cpp:539-559]()

---

### Checking Auto-Detected Language

Use `pdgss` to display the Sleigh language that r2ghidra automatically selects based on the current radare2 configuration:

```
[0x00000000]> pdgss
x86:LE:64:default:gcc
```

This shows which Sleigh ID will be used if no manual override is set. The auto-detection process examines:
- `asm.arch` - Architecture name
- `asm.bits` - Bit width (16/32/64)
- `asm.cpu` - CPU variant
- `cfg.bigendian` - Endianness
- Binary format (ELF/PE/Mach-O) - For compiler conventions

Sources: [src/core_ghidra.cpp:561-573](), [src/ArchMap.cpp:202-231]()

---

## SLEIGHHOME Configuration

### What is SLEIGHHOME?

SLEIGHHOME is a configuration variable that points to the directory containing Sleigh processor specifications. It must be set for r2ghidra to function.

**Diagram: SLEIGHHOME Resolution**

```mermaid
flowchart TD
    Start["getSleighHome()"]
    CheckConfig{"r2ghidra.sleighhome<br/>set?"}
    CheckEnv{"SLEIGHHOME env<br/>variable set?"}
    CheckXDG{"Check XDG data dir:<br/>~/.local/share/radare2/<br/>plugins/r2ghidra_sleigh"}
    CheckPrefix{"Check system dir:<br/>/usr/lib/radare2/<br/>R2_VERSION/<br/>r2ghidra_sleigh"}
    CheckDefault{"R2GHIDRA_SLEIGHHOME_DEFAULT<br/>defined?"}
    Error["Throw LowlevelError"]
    Return["Return path"]
    
    Start --> CheckConfig
    CheckConfig -->|Yes| Return
    CheckConfig -->|No| CheckEnv
    CheckEnv -->|Yes| Return
    CheckEnv -->|No| CheckXDG
    CheckXDG -->|Exists| Return
    CheckXDG -->|Not found| CheckPrefix
    CheckPrefix -->|Exists| Return
    CheckPrefix -->|Not found| CheckDefault
    CheckDefault -->|Yes| Return
    CheckDefault -->|No| Error
```

Sources: [src/SleighAsm.cpp:409-467]()

### Default Search Paths

r2ghidra searches the following locations in order:

1. **User configuration**: `r2ghidra.sleighhome` config variable
2. **Environment variable**: `$SLEIGHHOME`
3. **User installation**: `~/.local/share/radare2/plugins/r2ghidra_sleigh`
4. **System installation**: `/usr/lib/radare2/<version>/r2ghidra_sleigh`
5. **Build-time default**: `R2GHIDRA_SLEIGHHOME_DEFAULT` (if defined)

### Setting SLEIGHHOME Manually

Set the path in your radare2 configuration:

```bash
# From command line
r2 -e r2ghidra.sleighhome=/path/to/sleigh binary

# In .radare2rc
echo 'e r2ghidra.sleighhome=/path/to/sleigh' >> ~/.radare2rc

# Or set environment variable
export SLEIGHHOME=/path/to/sleigh
```

**Directory Structure Expected:**

```
$SLEIGHHOME/
├── Processors/
│   ├── ARM/
│   │   └── data/
│   │       └── languages/
│   │           ├── ARM.ldefs
│   │           ├── ARM.pspec
│   │           ├── ARM.sla
│   │           └── ARM.cspec
│   ├── x86/
│   │   └── data/
│   │       └── languages/
│   │           ├── x86.ldefs
│   │           ├── x86-64.pspec
│   │           └── ...
│   └── ...
```

The `scanSleigh()` function recursively searches for `Processors/` directories and collects all `.ldefs` files.

Sources: [src/SleighAsm.cpp:287-333](), [src/core_ghidra.cpp:527-537](), [src/core_ghidra.cpp:706-715]()

---

## Language Selection and Override

### Auto-Detection Process

When no manual override is set, r2ghidra automatically selects a Sleigh language through the following process:

**Diagram: Language Selection Flow**

```mermaid
flowchart TD
    Start["Decompilation requested"]
    CheckOverride{"r2ghidra.lang<br/>configured?"}
    UseOverride["Use r2ghidra.lang<br/>Sleigh ID"]
    CheckArchPlugin{"asm.arch ==<br/>'r2ghidra'?"}
    UseCPU["Use asm.cpu as<br/>Sleigh ID directly"]
    MapArch["SleighIdFromCore():<br/>Map asm.arch to Sleigh"]
    LookupMap{"Architecture in<br/>arch_map?"}
    BuildID["Build Sleigh ID:<br/>processor:endian:bits:flavor:compiler"]
    DetectCompiler["CompilerFromCore():<br/>ELF→gcc, PE→windows,<br/>Mach-O→clang"]
    Error["Throw LowlevelError"]
    InitArch["Initialize R2Architecture<br/>with Sleigh ID"]
    
    Start --> CheckOverride
    CheckOverride -->|Yes| UseOverride
    CheckOverride -->|No| CheckArchPlugin
    UseOverride --> InitArch
    CheckArchPlugin -->|Yes| UseCPU
    CheckArchPlugin -->|No| MapArch
    UseCPU --> InitArch
    MapArch --> LookupMap
    LookupMap -->|Found| BuildID
    LookupMap -->|Not found| Error
    BuildID --> DetectCompiler
    DetectCompiler --> InitArch
```

Sources: [src/core_ghidra.cpp:167](), [src/ArchMap.cpp:202-231]()

### Manual Language Override

Set `r2ghidra.lang` to force a specific Sleigh language:

```bash
# Set language for current session
[0x00000000]> e r2ghidra.lang=x86:LE:32:default:gcc

# Verify it's set
[0x00000000]> e r2ghidra.lang
x86:LE:32:default:gcc

# Now decompile with the specified language
[0x00000000]> pdg
```

This bypasses all auto-detection and uses the exact Sleigh ID provided. This is useful when:
- Analyzing firmware with non-standard configurations
- Working with mixed-architecture binaries
- Testing different processor variants

Sources: [src/core_ghidra.cpp:63]()

### Enabling the Sleigh Plugin

The `pdgp` command sets r2ghidra as the primary analysis and disassembly plugin:

```bash
[0x00000000]> pdgp
```

This command:
1. Detects the appropriate Sleigh language using `SleighIdFromCore()`
2. Sets `r2ghidra.lang` to the detected language
3. Sets `asm.cpu` to the Sleigh ID
4. Sets `asm.arch` to `r2ghidra`
5. Sets `anal.arch` to `r2ghidra`

After running `pdgp`, both disassembly (`pd`) and analysis (`af`) will use Sleigh specifications instead of r2's native plugins.

Sources: [src/core_ghidra.cpp:575-581]()

---

## Architecture Mapping

### Radare2 to Sleigh Translation

The `arch_map` in ArchMap.cpp defines how radare2 architectures map to Sleigh IDs:

**Example Mappings:**

| asm.arch | Sleigh Processor | Notes |
|----------|------------------|-------|
| `x86` | `x86` | Uses "Real Mode" for 16-bit, "default" otherwise |
| `arm` | `ARM` / `AARCH64` | Switches based on bits (32→ARM, 64→AARCH64) |
| `mips` | `MIPS` | Honors bigendian setting |
| `ppc` | `PowerPC` | Maps directly |
| `riscv` | `RISCV` | Maps directly |
| `m68k` | `68000` | Uses CPU-specific flavors (68020, 68030, Coldfire) |
| `avr` | `avr8` / `avr32a` | Switches based on bits |

### Custom Mapping Functions

Some architectures use custom logic to determine the Sleigh flavor:

**x86 Flavor Selection:**
```cpp
// From arch_map
CUSTOM_FLAVOR((RCore *core) {
    return (BITS == 16)? "Real Mode": "default";
})
```

**ARM Architecture Selection:**
```cpp
CUSTOM_BASEID ((RCore *core) {
    return BITS == 64 ? "AARCH64" : "ARM";
})
```

**m68k Flavor Selection:**
```cpp
CUSTOM_FLAVOR ((RCore *core) {
    const char *cpu = r_config_get (core->config, "asm.cpu");
    if (cpu != nullptr) {
        if (std::string("68020") == cpu) return "MC68020";
        if (std::string("68030") == cpu) return "MC68030";
        if (std::string("68060") == cpu) return "Coldfire";
    }
    return "default";
})
```

Sources: [src/ArchMap.cpp:83-178](), [src/ArchMap.cpp:259-282]()

---

## Sleigh Specification Loading

### Initialization Sequence

When r2ghidra initializes a Sleigh language, it follows this sequence:

**Diagram: Sleigh Initialization**

```mermaid
sequenceDiagram
    participant User
    participant core_ghidra["core_ghidra.cpp<br/>Decompile()"]
    participant R2Arch["R2Architecture"]
    participant SleighAsm
    participant FileSystem["SLEIGHHOME<br/>Filesystem"]
    
    User->>core_ghidra: pdg command
    core_ghidra->>R2Arch: new R2Architecture(core, sleigh_id)
    R2Arch->>SleighAsm: scanSleigh(getSleighHome())
    SleighAsm->>FileSystem: Scan for .ldefs files
    FileSystem-->>SleighAsm: List of .ldefs
    SleighAsm->>SleighAsm: loadLanguageDescription()
    SleighAsm->>SleighAsm: resolveArch(sleigh_id)
    SleighAsm->>FileSystem: Load .pspec file
    FileSystem-->>SleighAsm: Processor specification
    SleighAsm->>FileSystem: Load .cspec file
    FileSystem-->>SleighAsm: Compiler specification
    SleighAsm->>FileSystem: Load .sla file
    FileSystem-->>SleighAsm: Compiled Sleigh
    SleighAsm->>SleighAsm: parseProcConfig()<br/>(registers, PC)
    SleighAsm->>SleighAsm: parseCompConfig()<br/>(stack pointer, calling conv)
    SleighAsm-->>R2Arch: Initialized translator
    R2Arch-->>core_ghidra: Ready for decompilation
```

Sources: [src/SleighAsm.cpp:11-58](), [src/SleighAsm.cpp:200-258]()

### Processor Configuration Parsing

The `.pspec` file defines processor-specific information:

**Elements Parsed from .pspec:**
- **Program counter register** (`<programcounter>` element)
- **Context data** (for instruction variants)
- **Register data** (register names and groupings)

**Code Reference:**
```cpp
// parseProcConfig() extracts:
for (;;) {
    uint4 subId = decoder.peekElement();
    if (subId == ELEM_PROGRAMCOUNTER) {
        decoder.openElement();
        pc_name = decoder.readString(ATTRIB_REGISTER);
        decoder.closeElement(subId);
    } else if (subId == ELEM_CONTEXT_DATA) {
        context.decodeFromSpec(decoder);
    }
    // ...
}
```

Sources: [src/SleighAsm.cpp:166-194]()

### Compiler Configuration Parsing

The `.cspec` file defines compiler calling conventions:

**Elements Parsed from .cspec:**
- **Stack pointer** (`<stackpointer>` element)
- **Default prototype** (argument/return register conventions)
- **Calling conventions** (multiple prototypes)

**Example parsed data:**
- `sp_name` - Stack pointer register name
- `arg_names` - Registers used for arguments
- `ret_names` - Registers used for return values

Sources: [src/SleighAsm.cpp:110-126](), [src/SleighAsm.cpp:60-108]()

---

## Troubleshooting

### No Languages Available

**Problem:** `pdgs` shows no languages, or you get:
```
ERROR: No languages available, make sure r2ghidra.sleighhome is set correctly!
```

**Solutions:**
1. Install Sleigh specifications:
   ```bash
   r2pm -ci r2ghidra-sleigh
   ```

2. Verify SLEIGHHOME is set:
   ```bash
   [0x00000000]> e r2ghidra.sleighhome
   ```

3. Check directory structure:
   ```bash
   ls -R ~/.local/share/radare2/plugins/r2ghidra_sleigh/
   ```

4. Manually set the path if needed:
   ```bash
   e r2ghidra.sleighhome=/custom/path/to/sleigh
   ```

Sources: [src/core_ghidra.cpp:543-545]()

---

### Architecture Not Matched

**Problem:** 
```
ERROR: Could not match asm.arch xxx to sleigh arch.
```

**Solutions:**
1. Check if your architecture is in the mapping table:
   ```bash
   [0x00000000]> e asm.arch
   ```

2. Use `pdgss` to see if auto-detection works
3. Manually specify a Sleigh ID:
   ```bash
   e r2ghidra.lang=<processor>:<endian>:<bits>:<flavor>:<compiler>
   ```

4. Enable the r2ghidra plugin directly:
   ```bash
   pdgp
   ```

Sources: [src/ArchMap.cpp:226-230]()

---

### Deprecated Language Warning

**Problem:**
```
ERROR: Language xxx is deprecated
```

**Solution:** The Sleigh language is marked deprecated. Choose an alternative:
```bash
[0x00000000]> pdgs | grep <architecture>
```

Then set the non-deprecated variant with `r2ghidra.lang`.

Sources: [src/SleighAsm.cpp:273-275]()

---

### Wrong Language Selected

**Problem:** Auto-detection selects the wrong variant (e.g., wrong endianness or bit width).

**Solutions:**
1. Check your radare2 settings:
   ```bash
   [0x00000000]> e asm.arch
   [0x00000000]> e asm.bits
   [0x00000000]> e cfg.bigendian
   ```

2. Adjust radare2 configuration if needed
3. Or override with specific language:
   ```bash
   e r2ghidra.lang=ARM:BE:32:v7:gcc
   ```

Sources: [src/ArchMap.cpp:202-231]()

---

## Command Summary

| Command | Description |
|---------|-------------|
| `pdgs` | List all available Sleigh languages |
| `pdgL` | Alias for `pdgs` |
| `pdgss` | Show auto-detected Sleigh language ID |
| `pdgp` | Enable r2ghidra plugin for asm/anal |
| `e r2ghidra.lang` | Get/set Sleigh language override |
| `e r2ghidra.sleighhome` | Get/set SLEIGHHOME path |

Sources: [src/core_ghidra.cpp:107-130](), [src/core_ghidra.cpp:603-616]()

---

# Page: Architecture and Design

# Architecture and Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configure](configure)
- [configure.acr](configure.acr)
- [meson.build](meson.build)
- [src/R2Architecture.cpp](src/R2Architecture.cpp)
- [src/R2Architecture.h](src/R2Architecture.h)
- [src/core_ghidra.cpp](src/core_ghidra.cpp)

</details>



## Purpose and Scope

This page provides a high-level overview of r2ghidra's architecture, design principles, and component organization. It explains how r2ghidra bridges radare2's analysis framework with Ghidra's native decompiler through a sophisticated translation layer.

For implementation details of specific components, see:
- System Architecture details: [System Architecture](#4.1)
- Decompilation workflow: [Decompilation Pipeline](#4.2)
- radare2 integration mechanics: [Plugin Integration](#4.3)
- Processor specification system: [Sleigh Processor Support](#4.4)
- Individual component documentation: [Core Components](#5)

## Three-Tier Architecture

r2ghidra implements a three-tier architecture that separates concerns between radare2's plugin interfaces, translation logic, and Ghidra's native components.

### Architectural Layers

```mermaid
graph TB
    subgraph "Tier 1: radare2 Plugin Interface"
        CorePlugin["core_ghidra_plugin.c<br/>RCorePlugin registration"]
        AnalPlugin["anal_ghidra_plugin.c<br/>RAnalPlugin registration"]
    end
    
    subgraph "Tier 2: Bridge and Translation Layer"
        CoreImpl["core_ghidra.cpp<br/>Command dispatcher<br/>DecompileCmd()"]
        AnalImpl["anal_ghidra.cpp<br/>Instruction analyzer<br/>sleigh_op()"]
        
        R2Arch["R2Architecture<br/>Architecture context<br/>SleighArchitecture subclass"]
        R2Scope["R2Scope<br/>Symbol database translator<br/>Scope subclass"]
        R2TypeFactory["R2TypeFactory<br/>Type system bridge<br/>TypeFactory subclass"]
        R2LoadImage["R2LoadImage<br/>Binary data provider<br/>LoadImage subclass"]
        R2PrintC["R2PrintC<br/>C code formatter<br/>PrintC subclass"]
        R2CommentDB["R2CommentDatabase<br/>Comment storage<br/>CommentDatabase subclass"]
        ArchMap["ArchMap<br/>Architecture mapping<br/>SleighIdFromCore()"]
        SleighAsm["SleighAsm<br/>Sleigh engine wrapper<br/>disassemble()"]
    end
    
    subgraph "Tier 3: Ghidra Native Components"
        LibDecomp["libdecomp_static.a<br/>Funcdata, Action"]
        SlghLib["slgh_static.a<br/>SleighArchitecture<br/>Translate"]
        SleighSpecs["Sleigh Specifications<br/>*.sla, *.pspec<br/>*.cspec, *.ldefs"]
    end
    
    CorePlugin --> CoreImpl
    AnalPlugin --> AnalImpl
    
    CoreImpl --> R2Arch
    CoreImpl --> R2PrintC
    AnalImpl --> SleighAsm
    
    R2Arch --> R2Scope
    R2Arch --> R2TypeFactory
    R2Arch --> R2LoadImage
    R2Arch --> R2CommentDB
    R2Arch --> ArchMap
    
    R2Arch --> LibDecomp
    SleighAsm --> SlghLib
    SlghLib --> SleighSpecs
```

**Tier 1 - radare2 Plugin Interface**: Thin C wrappers that register with radare2's plugin system. These files contain only registration boilerplate and immediately delegate to C++ implementations.

**Tier 2 - Bridge and Translation**: C++ components that translate between radare2 and Ghidra concepts. Each bridge class inherits from a corresponding Ghidra base class and overrides methods to query radare2's internal databases.

**Tier 3 - Ghidra Native**: Pre-compiled Ghidra libraries and processor specifications. r2ghidra uses only Ghidra's C++ decompiler engine, not the full Java application.

**Sources:** [src/core_ghidra_plugin.c](), [src/anal_ghidra_plugin.c](), [src/core_ghidra.cpp:1-27](), [src/R2Architecture.cpp:1-18](), [meson.build:10-24]()

## Core Design Principles

### Architecture Adapter Pattern

`R2Architecture` serves as the central adapter that inherits from Ghidra's `SleighArchitecture` and overrides factory methods to inject r2-specific implementations:

```mermaid
graph LR
    SleighArchitecture["SleighArchitecture<br/>(Ghidra base class)"]
    R2Architecture["R2Architecture<br/>buildLoader()<br/>buildDatabase()<br/>buildTypegrp()<br/>buildCommentDB()"]
    
    R2LoadImage["R2LoadImage"]
    R2Scope["R2Scope"]
    R2TypeFactory["R2TypeFactory"]
    R2CommentDB["R2CommentDatabase"]
    
    SleighArchitecture --> R2Architecture
    R2Architecture --> R2LoadImage
    R2Architecture --> R2Scope
    R2Architecture --> R2TypeFactory
    R2Architecture --> R2CommentDB
```

[R2Architecture.cpp:89-183]() implements the factory pattern by overriding:
- `buildTranslator()` - Loads Sleigh processor specifications
- `buildLoader()` - Creates `R2LoadImage` for binary data access
- `buildDatabase()` - Creates `R2Scope` for symbol management
- `buildTypegrp()` - Creates `R2TypeFactory` for type resolution
- `buildCommentDB()` - Creates `R2CommentDatabase` for comment storage
- `buildCoreTypes()` - Registers fundamental types
- `postSpecFile()` - Configures noreturn functions

**Sources:** [src/R2Architecture.h:16-53](), [src/R2Architecture.cpp:40-47](), [src/R2Architecture.cpp:89-183]()

### Lazy Initialization with DocumentStorage

Ghidra's decompiler uses `DocumentStorage` for XML configuration parsing. r2ghidra creates an empty `DocumentStorage` and relies on Ghidra's default behavior combined with programmatic configuration:

```cpp
// From core_ghidra.cpp:167-172
R2Architecture arch(core, cfg_var_sleighhome.GetString(core->config));
DocumentStorage store = DocumentStorage();
arch.max_implied_ref = cfg_var_maximplref.GetInt(core->config);
arch.readonlypropagate = cfg_var_roprop.GetBool(core->config);
arch.setRawPtr(cfg_var_rawptr.GetBool(core->config));
arch.init(store);
```

The `init()` method triggers the factory pattern, calling each `build*()` method in sequence to construct the architecture's components.

**Sources:** [src/core_ghidra.cpp:162-172]()

### Thread Safety with Recursive Mutex

A global `std::recursive_mutex decompiler_mutex` protects all decompiler operations because Ghidra's decompiler is not thread-safe. `DecompilerLock` is an RAII guard that handles radare2's sleep mode during lock contention:

```cpp
// From core_ghidra.cpp:84-105
class DecompilerLock {
private:
    RCore *_core;
public:
    DecompilerLock(RCore *core) : _core(core) {
        if (!decompiler_mutex.try_lock()) {
            void *bed = r_cons_sleep_begin();
            decompiler_mutex.lock();
            r_cons_sleep_end(bed);
        }
    }
    ~DecompilerLock() {
        decompiler_mutex.unlock();
    }
};
```

**Sources:** [src/core_ghidra.cpp:82-105](), [src/core_ghidra.cpp:264](), [src/core_ghidra.cpp:540]()

## Component Organization

### Command Processing Flow

```mermaid
graph TD
    User["User: 'pdg' command"]
    r2_core["radare2 core<br/>command routing"]
    
    core_plugin["core_ghidra_plugin.c<br/>r2ghidra_core_cmd()"]
    core_impl["core_ghidra.cpp<br/>_cmd() / runcmd()"]
    
    decompile_cmd["DecompileCmd()<br/>Mode: DEFAULT/JSON/XML/<br/>OFFSET/DISASM"]
    decompile_func["Decompile()<br/>Orchestrates decompilation"]
    
    arch_create["R2Architecture()<br/>Create architecture context"]
    func_query["r_anal_get_fcn_in()<br/>Query function at address"]
    
    arch_init["arch.init(store)<br/>Initialize all components"]
    action_perform["action->perform(*func)<br/>Run decompilation"]
    
    print_output["arch.print->docFunction()<br/>Generate output"]
    parse_xml["ParseCodeXML()<br/>Parse to RCodeMeta"]
    format_output["Format output:<br/>text/JSON/XML/disasm"]
    
    User --> r2_core
    r2_core --> core_plugin
    core_plugin --> core_impl
    core_impl --> decompile_cmd
    decompile_cmd --> decompile_func
    
    decompile_func --> arch_create
    decompile_func --> func_query
    decompile_func --> arch_init
    decompile_func --> action_perform
    decompile_func --> print_output
    decompile_func --> parse_xml
    decompile_func --> format_output
```

The command flow demonstrates separation of concerns:
1. **Plugin Registration** ([core_ghidra_plugin.c]()): Minimal C wrapper for r2's plugin API
2. **Command Dispatch** ([core_ghidra.cpp:583-627]()): Route subcommands (`pdg`, `pdgj`, `pdgx`, etc.)
3. **Execution Control** ([core_ghidra.cpp:629-684]()): Handle timeout/fork logic
4. **Decompilation Orchestration** ([core_ghidra.cpp:283-401]()): Create context, run analysis, format output
5. **Core Decompilation** ([core_ghidra.cpp:162-261]()): Interface with Ghidra engine

**Sources:** [src/core_ghidra.cpp:583-684](), [src/core_ghidra.cpp:162-261]()

### Analysis Plugin Architecture

```mermaid
graph TB
    r2_anal["radare2 RAnalPlugin<br/>instruction analysis"]
    
    anal_plugin["anal_ghidra_plugin.c<br/>r_anal_plugin_ghidra"]
    anal_impl["anal_ghidra.cpp<br/>Implementation"]
    
    sleigh_op["sleigh_op()<br/>Analyze single instruction"]
    esil_gen["sleigh_esil()<br/>Generate ESIL"]
    reg_prof["r2ghidra_regs()<br/>Register profile"]
    arch_info["archinfo()<br/>Architecture queries"]
    
    sleigh_asm["SleighAsm class<br/>Sleigh engine wrapper"]
    sleigh_instr["SleighInstruction<br/>Decoded instruction"]
    sleigh_val["SleighAnalValue<br/>Analysis values"]
    
    r2_anal --> anal_plugin
    anal_plugin --> anal_impl
    
    anal_impl --> sleigh_op
    anal_impl --> esil_gen
    anal_impl --> reg_prof
    anal_impl --> arch_info
    
    sleigh_op --> sleigh_asm
    sleigh_asm --> sleigh_instr
    sleigh_instr --> sleigh_val
```

The analysis plugin provides instruction-level services to radare2:
- **sleigh_op()**: Decodes instructions using Sleigh and populates `RAnalOp` structures
- **sleigh_esil()**: Generates ESIL (Evaluable Strings Intermediate Language) from P-code
- **r2ghidra_regs()**: Provides register profiles to radare2
- **archinfo()**: Reports architecture capabilities (endianness, alignment, etc.)

**Sources:** [src/anal_ghidra.cpp](), [src/SleighAsm.h](), [src/SleighInstruction.h](), [src/SleighAnalValue.h]()

## Translation Mappings

### Concept Translation Table

r2ghidra translates between radare2 and Ghidra's distinct conceptual models:

| Concept | radare2 | Ghidra | Bridge Component |
|---------|---------|--------|------------------|
| Architecture | `asm.arch`, `asm.cpu`, `asm.bits` | Sleigh Language ID | `ArchMap::SleighIdFromCore()` |
| Binary Data | `RBin`, `RIO` | `LoadImage` | `R2LoadImage` |
| Symbols | `RAnal`, `RFlag` | `Scope`, `Symbol` | `R2Scope` |
| Types | SDB type database | `Datatype` | `R2TypeFactory` |
| Functions | `RAnalFunction` | `Funcdata` | `R2Scope::queryFunction()` |
| Variables | `RAnalVar` | `Symbol` (in local scope) | `R2Scope::addSymbol()` |
| Comments | `RAnal` metadata | `CommentDatabase` | `R2CommentDatabase` |
| Registers | Register profile | `VarnodeData` | `R2Architecture::registers` |
| Calling Conv. | `cc` (e.g., "cdecl") | `ProtoModel` (e.g., "__cdecl") | `R2Architecture::protoModelFromR2CC()` |

**Sources:** [src/ArchMap.cpp](), [src/R2Architecture.cpp:19-31](), [src/R2Architecture.cpp:49-59](), [src/R2Architecture.cpp:77-87]()

### Architecture Identification

The architecture mapping system translates radare2's configuration to Ghidra Sleigh IDs:

```mermaid
graph LR
    r2cfg["radare2 config:<br/>asm.arch='x86'<br/>asm.bits=64<br/>cfg.bigendian=false"]
    
    archmap["ArchMap.cpp<br/>SleighIdFromCore()"]
    
    sleighid["Sleigh ID:<br/>'x86:LE:64:default'"]
    
    sleigharch["SleighArchitecture<br/>Load processor spec"]
    
    r2cfg --> archmap
    archmap --> sleighid
    sleighid --> sleigharch
```

[ArchMap.cpp]() implements a registry that combines:
- Architecture name (`asm.arch`)
- CPU variant (`asm.cpu`)
- Bit width (`asm.bits`)
- Endianness (`cfg.bigendian`)
- Binary class (`rclass` for PE/ELF specifics)

into a Sleigh language identifier like `x86:LE:64:default` or `ARM:LE:32:v8A`.

**Sources:** [src/ArchMap.cpp](), [src/ArchMap.h]()

### Register Mapping

`R2Architecture` maintains a bidirectional register mapping:

```cpp
// From R2Architecture.cpp:61-75
void R2Architecture::loadRegisters(const Translate *translate) {
    registers = {};
    if (!translate) {
        return;
    }
    std::map<VarnodeData, std::string> regs;
    translate->getAllRegisters(regs);
    for (const auto &reg : regs) {
        registers[reg.second] = reg.first;
        auto lower = tolower(reg.second);
        if (registers.find(lower) == registers.end()) {
            registers[lower] = reg.first;
        }
    }
}
```

This allows conversion from radare2 register names (case-insensitive) to Ghidra's `VarnodeData` addresses. The mapping is populated from Sleigh's register specifications.

**Sources:** [src/R2Architecture.cpp:61-87]()

## Configuration System

### Configuration Variables

r2ghidra uses a unified configuration system through `ConfigVar` objects that register with radare2's `RConfig`:

```mermaid
graph TB
    ConfigVar["ConfigVar class<br/>Name, default, description"]
    
    vars["Configuration variables:<br/>r2ghidra.sleighhome<br/>r2ghidra.lang<br/>r2ghidra.vars<br/>r2ghidra.indent<br/>r2ghidra.casts<br/>..."]
    
    r2config["RConfig<br/>radare2's config system"]
    
    apply["ApplyPrintCConfig()<br/>Configure PrintC"]
    decompile["Decompile()<br/>Read settings"]
    
    ConfigVar --> vars
    vars --> r2config
    r2config --> apply
    r2config --> decompile
```

All configuration variables follow the `r2ghidra.*` namespace convention. The `ConfigVar` class ([core_ghidra.cpp:34-55]()) provides type-safe accessors:
- `GetInt()` - Integer values
- `GetBool()` - Boolean flags  
- `GetString()` - String values

Key configuration variables include:
- `r2ghidra.sleighhome` - Path to Sleigh specifications
- `r2ghidra.lang` - Override Sleigh language ID
- `r2ghidra.vars` - Honor r2's variable analysis
- `r2ghidra.indent` - Code indentation width
- `r2ghidra.casts` - Show/hide type casts
- `r2ghidra.fixups` - Enable P-code fixups
- `r2ghidra.roprop` - Read-only constant propagation level
- `r2ghidra.timeout` - Decompilation timeout (Unix only)

**Sources:** [src/core_ghidra.cpp:34-80](), [src/core_ghidra.cpp:142-160]()

## Memory and Lifecycle Management

### Ghidra Library Initialization

r2ghidra manages Ghidra's global state through `startDecompilerLibrary()` and `shutdownDecompilerLibrary()`:

```mermaid
graph LR
    init["r2ghidra_core_init()<br/>Plugin initialization"]
    
    start["startDecompilerLibrary()<br/>Initialize Ghidra globals"]
    
    config["Configure r2ghidra.*<br/>variables"]
    
    sleigh["SetInitialSleighHome()<br/>Find Sleigh directory"]
    
    fini["r2ghidra_core_fini()<br/>Plugin cleanup"]
    
    shutdown["shutdownDecompilerLibrary()<br/>Clean up Ghidra"]
    
    init --> start
    init --> config
    init --> sleigh
    fini --> shutdown
```

The initialization sequence ([core_ghidra.cpp:724-739]()) ensures Ghidra's library is properly set up before any decompilation occurs. The shutdown sequence ([core_ghidra.cpp:768-772]()) performs cleanup when the plugin is unloaded.

**Sources:** [src/core_ghidra.cpp:724-779]()

### RCoreMutex Pattern

`RCoreMutex` ([src/RCoreMutex.h](), [src/RCoreMutex.cpp]()) provides RAII-style locking for radare2 core access:

```cpp
// Usage pattern throughout r2ghidra
RCoreLock core(getCore());
// radare2 API calls safe within this scope
// Automatically unlocks when core goes out of scope
```

This prevents race conditions when accessing radare2's internal data structures from multiple decompilation threads.

**Sources:** [src/RCoreMutex.h](), [src/RCoreMutex.cpp](), [src/R2Architecture.h:9](), [src/R2Architecture.h:18]()

## Build System Integration

The build system must link against three major dependency groups:

```mermaid
graph TB
    r2ghidra["r2ghidra plugin<br/>core_r2ghidra.so"]
    
    sources["r2ghidra sources:<br/>R2Architecture.cpp<br/>R2Scope.cpp<br/>R2TypeFactory.cpp<br/>core_ghidra.cpp<br/>anal_ghidra.cpp<br/>..."]
    
    r2deps["radare2 dependencies:<br/>r_core, r_anal, r_asm<br/>r_util, r_config, etc."]
    
    ghidradeps["Ghidra dependencies:<br/>libdecomp_static.a<br/>slgh_static.a"]
    
    extdeps["External dependencies:<br/>pugixml<br/>zlib"]
    
    sources --> r2ghidra
    r2deps --> r2ghidra
    ghidradeps --> r2ghidra
    extdeps --> r2ghidra
```

[meson.build:10-120]() defines the build configuration:
- **r2ghidra_sources**: Core bridge implementation files
- **r2ghidra_core_sources**: Plugin entry points and command handlers
- **r_core dependency**: radare2's main library (via pkg-config)
- **libdecomp_static**: Ghidra's decompiler library
- **slgh_static**: Ghidra's Sleigh engine
- **pugixml**: XML parsing for code output
- **zlib**: Compression for Sleigh specifications

**Sources:** [meson.build:10-120](), [configure.acr:1-27]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configure](configure)
- [configure.acr](configure.acr)
- [meson.build](meson.build)
- [src/R2Architecture.cpp](src/R2Architecture.cpp)
- [src/R2Architecture.h](src/R2Architecture.h)
- [src/core_ghidra.cpp](src/core_ghidra.cpp)

</details>



This document describes the overall architecture of r2ghidra, focusing on how components are organized into layers, how they interact, and how the system bridges radare2's analysis framework with Ghidra's decompilation engine. For detailed information about the decompilation pipeline flow, see [Decompilation Pipeline](#4.2). For specifics about plugin registration mechanisms, see [Plugin Integration](#4.3).

## Overview

r2ghidra implements a three-tier architecture that acts as a sophisticated bridge between radare2 and Ghidra's native decompiler components:

1. **Plugin Interface Layer** - Thin registration layer that integrates with radare2's plugin system
2. **Bridge/Translation Layer** - Core components that translate between radare2 and Ghidra representations
3. **Ghidra Native Layer** - Statically linked Ghidra decompiler and Sleigh processor libraries

This design allows r2ghidra to leverage Ghidra's powerful decompilation capabilities while operating entirely within radare2's environment, without requiring the full Ghidra application.

```mermaid
graph TB
    subgraph "Radare2 Core"
        RCore["RCore"]
        RAnalPlugin["RAnalPlugin System"]
        RCorePlugin["RCorePlugin System"]
        RArchPlugin["RArchPlugin System"]
    end
    
    subgraph "Plugin Interface Layer"
        CorePluginC["core_ghidra_plugin.c<br/>RCorePlugin registration"]
        AnalPluginC["anal_ghidra_plugin.c<br/>RAnalPlugin registration"]
    end
    
    subgraph "Bridge/Translation Layer"
        CoreGhidraCpp["core_ghidra.cpp<br/>Command dispatcher"]
        AnalGhidraCpp["anal_ghidra.cpp<br/>Instruction analyzer"]
        R2ArchitectureCpp["R2Architecture.cpp<br/>Architecture adapter"]
        R2ScopeCpp["R2Scope.cpp<br/>Symbol translator"]
        R2TypeFactoryCpp["R2TypeFactory.cpp<br/>Type system bridge"]
        ArchMapCpp["ArchMap.cpp<br/>Architecture mapping"]
        SleighAsmCpp["SleighAsm.cpp<br/>Sleigh wrapper"]
    end
    
    subgraph "Ghidra Native Layer"
        LibDecomp["libdecomp_static.a<br/>Decompiler engine"]
        SlghStatic["slgh_static.a<br/>Sleigh processor"]
        SleighSpecs["Sleigh Specifications<br/>*.sla, *.pspec, *.cspec"]
    end
    
    RCore --> RCorePlugin
    RCore --> RAnalPlugin
    RCorePlugin --> CorePluginC
    RAnalPlugin --> AnalPluginC
    
    CorePluginC --> CoreGhidraCpp
    AnalPluginC --> AnalGhidraCpp
    
    CoreGhidraCpp --> R2ArchitectureCpp
    CoreGhidraCpp --> R2ScopeCpp
    CoreGhidraCpp --> R2TypeFactoryCpp
    AnalGhidraCpp --> SleighAsmCpp
    
    R2ArchitectureCpp --> ArchMapCpp
    R2ArchitectureCpp --> LibDecomp
    SleighAsmCpp --> SlghStatic
    SlghStatic --> SleighSpecs
```

**Sources:** [src/core_ghidra.cpp:1-780](), [src/R2Architecture.cpp:1-184](), [meson.build:1-122]()

## Component Layers

### Plugin Interface Layer

The plugin interface layer consists of thin C wrapper files that register r2ghidra with radare2's plugin system. These files expose the required plugin structures but delegate actual functionality to C++ implementation files.

```mermaid
graph LR
    subgraph "Plugin Registration"
        CorePlugin["core_ghidra_plugin.c"]
        AnalPlugin["anal_ghidra_plugin.c"]
    end
    
    subgraph "Plugin Structures"
        RCorePluginStruct["RCorePlugin struct"]
        RAnalPluginStruct["RAnalPlugin struct"]
    end
    
    subgraph "Exported Functions"
        CoreInit["r2ghidra_core_init()"]
        CoreCmd["r2ghidra_core_cmd()"]
        CoreFini["r2ghidra_core_fini()"]
        AnalOp["sleigh_op()"]
        AnalInfo["archinfo()"]
    end
    
    CorePlugin --> RCorePluginStruct
    AnalPlugin --> RAnalPluginStruct
    
    RCorePluginStruct --> CoreInit
    RCorePluginStruct --> CoreCmd
    RCorePluginStruct --> CoreFini
    
    RAnalPluginStruct --> AnalOp
    RAnalPluginStruct --> AnalInfo
```

**Key Files:**
- `core_ghidra_plugin.c` - Registers the core plugin for command processing
- `anal_ghidra_plugin.c` - Registers the analysis plugin for instruction analysis

**Plugin Registration Flow:**

The initialization process follows radare2's standard plugin lifecycle:

1. **Initialization** (`r2ghidra_core_init`) - Called when r2ghidra loads [src/core_ghidra.cpp:724-765]()
   - Calls `startDecompilerLibrary()` to initialize Ghidra's decompiler library
   - Registers the `r_arch_plugin_ghidra` analysis plugin
   - Sets up configuration variables (`r2ghidra.*` settings)
   - Initializes `SLEIGHHOME` directory

2. **Command Processing** (`r2ghidra_core_cmd`) - Routes `pdg*` commands [src/core_ghidra.cpp:687-704]()
   - Handles all commands starting with `pdg`
   - Dispatches to appropriate handlers based on command suffix

3. **Finalization** (`r2ghidra_core_fini`) - Cleanup on plugin unload [src/core_ghidra.cpp:768-779]()
   - Calls `shutdownDecompilerLibrary()`
   - Thread-safe with `decompiler_mutex` protection

**Sources:** [src/core_ghidra.cpp:687-779](), [src/core_ghidra_plugin.c:1-50](), [src/anal_ghidra_plugin.c:1-50]()

### Bridge/Translation Layer

The bridge layer is the most complex part of r2ghidra, responsible for translating concepts between radare2's representation and Ghidra's internal data structures. Each component has a specific translation responsibility.

#### Component Breakdown

| Component | File | Primary Responsibility |
|-----------|------|------------------------|
| Command Dispatcher | `core_ghidra.cpp` | Routes `pdg*` commands, orchestrates decompilation |
| Architecture Adapter | `R2Architecture.cpp` | Bridges radare2 and Ghidra architecture models |
| Symbol Translator | `R2Scope.cpp` | Translates symbol databases and function scopes |
| Type System Bridge | `R2TypeFactory.cpp` | Converts radare2 types to Ghidra `Datatype` objects |
| Architecture Mapping | `ArchMap.cpp` | Maps radare2 arch identifiers to Sleigh IDs |
| Sleigh Wrapper | `SleighAsm.cpp` | Wraps Ghidra's Sleigh instruction processor |

```mermaid
graph TB
    subgraph "Command Processing"
        CoreGhidra["core_ghidra.cpp"]
        Decompile["Decompile() function"]
        DecompileCmd["DecompileCmd() function"]
        ConfigVars["ConfigVar system"]
    end
    
    subgraph "Architecture Context"
        R2Architecture["R2Architecture class"]
        SleighArchitecture["SleighArchitecture<br/>base class"]
        ProtoModels["ProtoModel mapping"]
        RegisterMap["Register mapping"]
    end
    
    subgraph "Data Translation"
        R2Scope["R2Scope class"]
        R2TypeFactory["R2TypeFactory class"]
        R2LoadImage["R2LoadImage class"]
        R2CommentDB["R2CommentDatabase class"]
    end
    
    subgraph "Architecture Resolution"
        ArchMap["ArchMap"]
        SleighIdFromCore["SleighIdFromCore()"]
    end
    
    CoreGhidra --> Decompile
    CoreGhidra --> DecompileCmd
    CoreGhidra --> ConfigVars
    
    Decompile --> R2Architecture
    R2Architecture --> SleighArchitecture
    R2Architecture --> ProtoModels
    R2Architecture --> RegisterMap
    
    R2Architecture --> R2Scope
    R2Architecture --> R2TypeFactory
    R2Architecture --> R2LoadImage
    R2Architecture --> R2CommentDB
    
    R2Architecture --> ArchMap
    ArchMap --> SleighIdFromCore
```

**Sources:** [src/core_ghidra.cpp:1-780](), [src/R2Architecture.cpp:1-184](), [src/R2Architecture.h:1-56]()

#### R2Architecture - Central Bridge Component

`R2Architecture` extends Ghidra's `SleighArchitecture` and serves as the central coordination point. It overrides key virtual methods to provide radare2-specific implementations:

**Key Responsibilities:**
- **Translator Building** - `buildTranslator()` [src/R2Architecture.cpp:89-93]()
  - Loads Sleigh translator for the target architecture
  - Populates register mapping table

- **Loader Building** - `buildLoader()` [src/R2Architecture.cpp:124-128]()
  - Creates `R2LoadImage` to read binary data from radare2's IO

- **Database Building** - `buildDatabase()` [src/R2Architecture.cpp:130-135]()
  - Creates `R2Scope` as the global symbol scope
  - Attaches to Ghidra's `Database` object

- **Type System Building** - `buildTypegrp()` [src/R2Architecture.cpp:176-179]()
  - Creates `R2TypeFactory` for type resolution
  - Bridges radare2's SDB type system with Ghidra datatypes

- **Comment Database** - `buildCommentDB()` [src/R2Architecture.cpp:181-183]()
  - Creates `R2CommentDatabase` to integrate radare2 comments

**Constructor Context:**
```cpp
R2Architecture::R2Architecture(RCore *core, const std::string &sleigh_id)
    : SleighArchitecture(FilenameFromCore(core), 
                        sleigh_id.empty() ? SleighIdFromCore(core) : sleigh_id, 
                        &std::cout),
      coreMutex(core)
```

The constructor resolves the Sleigh ID either from the explicit parameter or by auto-detecting from radare2's configuration via `SleighIdFromCore()`.

**Sources:** [src/R2Architecture.cpp:40-184](), [src/R2Architecture.h:16-55]()

#### Command Dispatcher Implementation

The `core_ghidra.cpp` file implements command routing through a hierarchical dispatch system:

```mermaid
graph TB
    UserCmd["User Command<br/>'pdg*'"]
    
    CoreCmd["r2ghidra_core_cmd()"]
    Cmd["_cmd() wrapper"]
    RunCmd["runcmd() dispatcher"]
    
    subgraph "Command Handlers"
        PDG["pdg - Default decompile"]
        PDGX["pdgx - XML output"]
        PDGJ["pdgj - JSON output"]
        PDGO["pdgo - Offset view"]
        PDGStar["pdg* - Statements"]
        PDGA["pdga - Disasm view"]
        PDGS["pdgs/pdgL - List langs"]
        PDGSD["pdgsd - P-code disasm"]
        PDGP["pdgp - Enable plugin"]
    end
    
    DecompileFn["Decompile() core function"]
    DecompileCmdFn["DecompileCmd() wrapper"]
    
    UserCmd --> CoreCmd
    CoreCmd --> Cmd
    Cmd --> RunCmd
    
    RunCmd --> PDG
    RunCmd --> PDGX
    RunCmd --> PDGJ
    RunCmd --> PDGO
    RunCmd --> PDGStar
    RunCmd --> PDGA
    RunCmd --> PDGS
    RunCmd --> PDGSD
    RunCmd --> PDGP
    
    PDG --> DecompileCmdFn
    PDGX --> DecompileCmdFn
    PDGJ --> DecompileCmdFn
    PDGO --> DecompileCmdFn
    PDGStar --> DecompileCmdFn
    PDGA --> DecompileCmdFn
    
    DecompileCmdFn --> DecompileFn
```

**Command Handler Details:**

The `runcmd()` function [src/core_ghidra.cpp:583-627]() uses a switch statement to dispatch commands:
- `pdg` - Default decompilation with `DecompileMode::DEFAULT`
- `pdgx` - XML output with `DecompileMode::XML`
- `pdgj` - JSON output with `DecompileMode::JSON`
- `pdgo` - Offset annotations with `DecompileMode::OFFSET`
- `pdg*` - r2 command statements with `DecompileMode::STATEMENTS`
- `pdga` - Side-by-side disassembly with `DecompileMode::DISASM`
- `pdgd` - Debug XML dump with `DecompileMode::DEBUG_XML`
- `pdgs/pdgL` - List available Sleigh languages
- `pdgsd N` - Disassemble N instructions showing P-code
- `pdgss` - Show auto-detected Sleigh language ID
- `pdgp` - Switch to Sleigh-based asm/anal plugins

**Sources:** [src/core_ghidra.cpp:583-684]()

#### Configuration System

r2ghidra uses a custom configuration variable system defined through the `ConfigVar` class [src/core_ghidra.cpp:34-80]():

```mermaid
graph LR
    ConfigVarClass["ConfigVar class"]
    VarsAll["static vars_all vector"]
    
    subgraph "Configuration Variables"
        Sleighhome["r2ghidra.sleighhome"]
        Lang["r2ghidra.lang"]
        Vars["r2ghidra.vars"]
        CmtCpp["r2ghidra.cmt.cpp"]
        Indent["r2ghidra.indent"]
        Linelen["r2ghidra.linelen"]
        Maximplref["r2ghidra.maximplref"]
        Rawptr["r2ghidra.rawptr"]
        Verbose["r2ghidra.verbose"]
        Casts["r2ghidra.casts"]
        Fixups["r2ghidra.fixups"]
        Roprop["r2ghidra.roprop"]
        Timeout["r2ghidra.timeout"]
    end
    
    ConfigVarClass --> VarsAll
    VarsAll --> Sleighhome
    VarsAll --> Lang
    VarsAll --> Vars
    VarsAll --> CmtCpp
    VarsAll --> Indent
    VarsAll --> Linelen
    VarsAll --> Maximplref
    VarsAll --> Rawptr
    VarsAll --> Verbose
    VarsAll --> Casts
    VarsAll --> Fixups
    VarsAll --> Roprop
    VarsAll --> Timeout
```

| Variable | Default | Description |
|----------|---------|-------------|
| `r2ghidra.sleighhome` | "" | Path to Sleigh specifications directory |
| `r2ghidra.lang` | "" | Custom Sleigh ID override (e.g., "x86:LE:32:default") |
| `r2ghidra.vars` | false | Honor r2 variable analysis (may cause instability) |
| `r2ghidra.cmt.cpp` | true | Use C++ style comments (//) vs C style (/* */) |
| `r2ghidra.cmt.indent` | 4 | Comment indentation spaces |
| `r2ghidra.indent` | 4 | Code indentation increment |
| `r2ghidra.linelen` | 120 | Maximum line length |
| `r2ghidra.maximplref` | 2 | Max references before explicit variable |
| `r2ghidra.rawptr` | true | Show unknown globals as raw addresses |
| `r2ghidra.verbose` | false | Show verbose warning messages |
| `r2ghidra.casts` | false | Show type casts |
| `r2ghidra.fixups` | false | Apply P-code fixups |
| `r2ghidra.roprop` | 0 | Read-only constant propagation level (0-4) |
| `r2ghidra.timeout` | 0 | Decompilation timeout in milliseconds (Unix only) |

**Sources:** [src/core_ghidra.cpp:34-80]()

### Ghidra Native Layer

r2ghidra statically links against two core Ghidra libraries that are built from the `ghidra-native` subproject:

```mermaid
graph TB
    subgraph "Build System"
        MesonBuild["meson.build"]
        GhidraSubproject["subproject('ghidra-native')"]
    end
    
    subgraph "Ghidra Native Libraries"
        LibDecompStatic["libdecomp_static.a"]
        SlghStatic["slgh_static.a"]
        GhidraIncs["ghidra include directories"]
    end
    
    subgraph "Library Contents"
        DecompEngine["Decompilation Engine<br/>Action system<br/>Flow analysis<br/>Type inference"]
        SleighEngine["Sleigh Processor<br/>Instruction decoder<br/>P-code translator<br/>Context management"]
    end
    
    subgraph "Processor Specifications"
        SlaFiles["*.sla files<br/>Compiled Sleigh"]
        PspecFiles["*.pspec files<br/>Processor specs"]
        CspecFiles["*.cspec files<br/>Compiler specs"]
        LdefsFiles["*.ldefs files<br/>Language definitions"]
    end
    
    MesonBuild --> GhidraSubproject
    GhidraSubproject --> LibDecompStatic
    GhidraSubproject --> SlghStatic
    GhidraSubproject --> GhidraIncs
    
    LibDecompStatic --> DecompEngine
    SlghStatic --> SleighEngine
    
    SleighEngine --> SlaFiles
    SleighEngine --> PspecFiles
    SleighEngine --> CspecFiles
    SleighEngine --> LdefsFiles
```

**Library Details:**

1. **libdecomp_static.a** - Core decompilation engine
   - Implements Ghidra's decompilation algorithms
   - Provides `Action` framework for analysis passes
   - Handles control flow recovery, data flow analysis, type inference
   - Supports multiple output formats (C, XML, JSON)

2. **slgh_static.a** - Sleigh processor specification engine
   - Decodes instructions according to Sleigh specifications
   - Translates native instructions to P-code intermediate representation
   - Manages processor contexts and state tracking
   - Handles endianness, address spaces, and calling conventions

**Sleigh Specification Files:**

The system loads processor specifications from the `SLEIGHHOME` directory, which is configured via the `r2ghidra.sleighhome` variable. The specifications consist of:

- **Language Definition Files (*.ldefs)** - Index files listing available processors
- **Processor Specification Files (*.pspec)** - Define register layouts, address spaces, and endianness
- **Compiler Specification Files (*.cspec)** - Define calling conventions, stack behavior, return registers
- **Compiled Sleigh Files (*.sla)** - Binary format containing instruction semantics and P-code translations

**Sources:** [meson.build:88-95](), [src/core_ghidra.cpp:527-537]()

## Thread Safety and Locking

r2ghidra implements thread-safe decompilation through a recursive mutex and locking mechanism:

```mermaid
graph TB
    DecompilerMutex["static decompiler_mutex<br/>std::recursive_mutex"]
    
    subgraph "Lock Management"
        DecompilerLockClass["DecompilerLock class"]
        Constructor["Constructor - acquire lock"]
        Destructor["Destructor - release lock"]
        SleepBegin["r_cons_sleep_begin()"]
        SleepEnd["r_cons_sleep_end()"]
    end
    
    subgraph "Protected Operations"
        DecompileFn["Decompile()"]
        ListLangs["ListSleighLangs()"]
        InitFn["r2ghidra_core_init()"]
        FiniFn["r2ghidra_core_fini()"]
    end
    
    DecompilerMutex --> DecompilerLockClass
    DecompilerLockClass --> Constructor
    DecompilerLockClass --> Destructor
    
    Constructor --> SleepBegin
    Destructor --> SleepEnd
    
    DecompilerLockClass --> DecompileFn
    DecompilerLockClass --> ListLangs
    DecompilerLockClass --> InitFn
    DecompilerLockClass --> FiniFn
```

**DecompilerLock Implementation:**

The `DecompilerLock` class [src/core_ghidra.cpp:84-105]() implements RAII-style locking:

- **Constructor** - Attempts to acquire `decompiler_mutex`
  - If lock is not immediately available, calls `r_cons_sleep_begin()` to prevent UI blocking
  - Blocks until lock is acquired
  - Calls `r_cons_sleep_end()` after acquiring lock

- **Destructor** - Releases the mutex when the `DecompilerLock` object goes out of scope

This ensures that:
1. Only one decompilation operation runs at a time
2. The radare2 console remains responsive during waiting
3. Lock is always released, even if exceptions occur
4. Recursive locking is supported (same thread can acquire lock multiple times)

**RCoreMutex Component:**

Additionally, `R2Architecture` uses `RCoreMutex` [src/R2Architecture.h:18]() to manage access to the `RCore` object, ensuring thread-safe interaction with radare2's core data structures during decompilation.

**Sources:** [src/core_ghidra.cpp:82-105](), [src/R2Architecture.h:9-18]()

## Build Integration

The build system integrates all components through Meson, linking static libraries and managing dependencies:

```mermaid
graph TB
    subgraph "Meson Build Configuration"
        MesonBuild["meson.build"]
        R2GhidraSources["r2ghidra_sources list"]
        CoreSources["r2ghidra_core_sources list"]
    end
    
    subgraph "Source Files"
        ArchFiles["R2Architecture.cpp<br/>R2LoadImage.cpp<br/>R2Scope.cpp<br/>R2TypeFactory.cpp"]
        PluginFiles["core_ghidra.cpp<br/>anal_ghidra.cpp<br/>core_ghidra_plugin.c<br/>anal_ghidra_plugin.c"]
        SleighFiles["SleighAsm.cpp<br/>SleighInstruction.cpp<br/>SleighAnalValue.cpp"]
        UtilFiles["ArchMap.cpp<br/>CodeXMLParse.cpp<br/>R2PrintC.cpp<br/>PcodeFixupPreprocessor.cpp"]
    end
    
    subgraph "Dependencies"
        R2Core["r_core dependency"]
        Zlib["zlib dependency"]
        Pugixml["pugixml subproject"]
        GhidraNative["ghidra-native subproject"]
    end
    
    subgraph "Build Target"
        SharedLib["core_r2ghidra.so<br/>shared_library"]
        InstallDir["r2_plugdir installation"]
    end
    
    MesonBuild --> R2GhidraSources
    MesonBuild --> CoreSources
    
    R2GhidraSources --> ArchFiles
    R2GhidraSources --> SleighFiles
    R2GhidraSources --> UtilFiles
    
    CoreSources --> R2GhidraSources
    CoreSources --> PluginFiles
    
    CoreSources --> SharedLib
    
    R2Core --> SharedLib
    Zlib --> SharedLib
    Pugixml --> SharedLib
    GhidraNative --> SharedLib
    
    SharedLib --> InstallDir
```

**Build Process:**

1. **Dependency Resolution:**
   - Detects radare2 via pkg-config (`r_core`)
   - Finds or builds zlib for compression [meson.build:80-85]()
   - Builds pugixml subproject for XML parsing [meson.build:95]()
   - Builds ghidra-native subproject for decompiler libraries [meson.build:88-93]()

2. **Plugin Directory Detection:**
   - Runs `radare2 -HR2_LIBR_PLUGINS` to find plugin installation directory [meson.build:30-36]()
   - Falls back to `${PREFIX}/lib/radare2/plugins` if command fails

3. **Compilation:**
   - Compiles all r2ghidra sources with C++14 standard [meson.build:7]()
   - Links against `libdecomp_static` from ghidra-native [meson.build:114]()
   - Includes Ghidra headers and r2ghidra headers [meson.build:117]()

4. **Installation:**
   - Creates shared library `core_r2ghidra.so` (or `.dll` on Windows)
   - Installs to detected plugin directory [meson.build:119]()

**Platform-Specific Handling:**

On Windows with MSVC [meson.build:39-64]():
- Manually specifies radare2 include directories
- Links against individual radare2 libraries (r_core, r_io, r_bin, etc.)
- Defines Windows-specific macros (`_WINDOWS`, `_WIN32`, `ZLIB_WINAPI`)

**Sources:** [meson.build:1-122](), [configure.acr:1-27](), [configure:1-568]()

## Component Dependencies

The following table summarizes the key dependencies between bridge layer components:

| Component | Depends On | Provides To |
|-----------|-----------|-------------|
| `R2Architecture` | `R2Scope`, `R2TypeFactory`, `R2LoadImage`, `R2CommentDatabase`, `ArchMap` | `Decompile()`, `SleighAsm` |
| `R2Scope` | `R2Architecture`, `R2TypeFactory` | `R2Architecture` (global scope) |
| `R2TypeFactory` | `R2Architecture` | `R2Scope`, `R2Architecture` |
| `ArchMap` | Sleigh specifications | `R2Architecture` (Sleigh ID resolution) |
| `SleighAsm` | `slgh_static.a`, Sleigh specs | `anal_ghidra.cpp` |
| `core_ghidra.cpp` | `R2Architecture`, all bridge components | radare2 core (pdg commands) |
| `anal_ghidra.cpp` | `SleighAsm`, `R2Architecture` | radare2 anal (instruction analysis) |

**Sources:** All component header files and implementation files referenced throughout this document.

---

# Page: Decompilation Pipeline

# Decompilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/R2Architecture.cpp](src/R2Architecture.cpp)
- [src/R2Architecture.h](src/R2Architecture.h)
- [src/R2Scope.cpp](src/R2Scope.cpp)
- [src/R2TypeFactory.cpp](src/R2TypeFactory.cpp)
- [src/R2TypeFactory.h](src/R2TypeFactory.h)
- [src/core_ghidra.cpp](src/core_ghidra.cpp)

</details>



## Purpose and Scope

This document describes the complete decompilation pipeline in r2ghidra, from receiving a user command to producing formatted pseudocode output. It covers the data flow through multiple translation stages, including architecture setup, symbol resolution, type system conversion, P-code generation, and high-level code synthesis.

For information about the overall system architecture and integration layers, see [System Architecture](#4.1). For details on specific components like `R2Architecture`, `R2Scope`, and `R2TypeFactory`, see [Core Components](#5).

## Pipeline Overview

The decompilation pipeline consists of eight major stages that transform binary code into readable pseudocode:

```mermaid
graph TB
    Entry["Command Entry<br/>(pdg command)"]
    Setup["Architecture Setup<br/>(R2Architecture)"]
    Function["Function Resolution<br/>(RAnalFunction)"]
    Symbols["Symbol Translation<br/>(R2Scope)"]
    Types["Type Resolution<br/>(R2TypeFactory)"]
    Pcode["P-code Generation<br/>(Sleigh Translator)"]
    Analysis["Decompilation Analysis<br/>(Ghidra Engine)"]
    Output["Output Formatting<br/>(RCodeMeta)"]
    
    Entry --> Setup
    Setup --> Function
    Function --> Symbols
    Symbols --> Types
    Types --> Pcode
    Pcode --> Analysis
    Analysis --> Output
```

**Sources:** [src/core_ghidra.cpp:162-261]()

## Stage 1: Command Entry and Locking

The pipeline begins when a user executes a `pdg` command. The command handler in `core_ghidra.cpp` dispatches to the appropriate decompilation mode.

### Command Modes

| Command | Mode | Description |
|---------|------|-------------|
| `pdg` | `DEFAULT` | Standard decompiled output |
| `pdgj` | `JSON` | JSON-formatted output |
| `pdgx` | `XML` | Raw XML from decompiler |
| `pdgd` | `DEBUG_XML` | Full debug XML dump |
| `pdgo` | `OFFSET` | Output with address offsets |
| `pdga` | `DISASM` | Side-by-side disassembly view |
| `pdg*` | `STATEMENTS` | Comment commands |

The `DecompilerLock` class ensures thread-safe access to the decompiler, using a recursive mutex to prevent concurrent decompilation:

```mermaid
sequenceDiagram
    participant User
    participant r2ghidra_core_cmd as "r2ghidra_core_cmd"
    participant DecompilerLock
    participant Decompile as "Decompile()"
    
    User->>r2ghidra_core_cmd: "pdg"
    r2ghidra_core_cmd->>DecompilerLock: Acquire lock
    Note over DecompilerLock: Blocks if another<br/>decompilation active
    DecompilerLock->>Decompile: Call with core, addr, mode
    Decompile-->>DecompilerLock: Return RCodeMeta
    DecompilerLock->>r2ghidra_core_cmd: Release lock
    r2ghidra_core_cmd-->>User: Format and display
```

**Sources:** [src/core_ghidra.cpp:82-105](), [src/core_ghidra.cpp:283-401](), [src/core_ghidra.cpp:583-627]()

## Stage 2: Architecture Initialization

The `R2Architecture` object is created to establish the architectural context for decompilation. This bridges radare2's architecture model to Ghidra's Sleigh-based system.

### Initialization Sequence

```mermaid
graph TB
    Create["R2Architecture constructor"]
    SleighId["Determine Sleigh ID<br/>(SleighIdFromCore)"]
    DocStore["Create DocumentStorage"]
    Init["arch.init()"]
    
    subgraph "init() calls"
        BuildTrans["buildTranslator()<br/>(Load Sleigh specs)"]
        BuildLoader["buildLoader()<br/>(Create R2LoadImage)"]
        BuildDB["buildDatabase()<br/>(Create R2Scope)"]
        BuildTypes["buildTypegrp()<br/>(Create R2TypeFactory)"]
        BuildCore["buildCoreTypes()"]
        BuildComm["buildCommentDB()"]
        PostSpec["postSpecFile()<br/>(Configure noreturn)"]
        BuildAct["buildAction()<br/>(Setup action groups)"]
    end
    
    Create --> SleighId
    SleighId --> DocStore
    DocStore --> Init
    Init --> BuildTrans
    BuildTrans --> BuildLoader
    BuildLoader --> BuildDB
    BuildDB --> BuildTypes
    BuildTypes --> BuildCore
    BuildCore --> BuildComm
    BuildComm --> PostSpec
    PostSpec --> BuildAct
```

Key configuration applied during initialization:

- **max_implied_ref**: Maximum expression references before explicit variables ([src/core_ghidra.cpp:169]())
- **readonlypropagate**: Read-only constant propagation level ([src/core_ghidra.cpp:170]())
- **rawptr**: Raw pointer display preference ([src/core_ghidra.cpp:171]())

**Sources:** [src/core_ghidra.cpp:167-172](), [src/R2Architecture.cpp:40-47](), [src/R2Architecture.cpp:89-93](), [src/R2Architecture.cpp:99-111](), [src/R2Architecture.cpp:113-122]()

## Stage 3: Function Resolution

The pipeline locates the target function in radare2's analysis database and creates a corresponding `Funcdata` object in Ghidra's symbol table.

### Function Lookup Process

```mermaid
sequenceDiagram
    participant Decompile
    participant r2_anal as "r_anal_get_fcn_in"
    participant R2Scope
    participant SymbolTab as "symboltab->getGlobalScope()"
    
    Decompile->>r2_anal: Get RAnalFunction at addr
    alt Function not found
        r2_anal-->>Decompile: nullptr
        Decompile->>Decompile: throw LowlevelError
    end
    r2_anal-->>Decompile: RAnalFunction*
    
    Decompile->>SymbolTab: findFunction(addr)
    SymbolTab->>R2Scope: Query or register function
    R2Scope-->>SymbolTab: FunctionSymbol
    SymbolTab-->>Decompile: Funcdata*
```

The function data structure contains:
- Function address and size
- Calling convention (cc/callconv)
- Variables and arguments
- Noreturn flag
- Basic block structure

**Sources:** [src/core_ghidra.cpp:163-166](), [src/core_ghidra.cpp:174-184]()

## Stage 4: Symbol and Scope Translation

`R2Scope` translates radare2's symbol database into Ghidra's scope hierarchy. This is one of the most complex stages, involving XML document construction to describe function signatures, local variables, and arguments.

### Symbol Registration Flow

```mermaid
graph TB
    Start["R2Scope::registerFunction"]
    XML["Build XML Document"]
    
    subgraph "Symbol Processing"
        Vars["Process Variables<br/>(r_anal_var_all_list)"]
        Types["Resolve Types<br/>(R2TypeFactory)"]
        Addrs["Compute Addresses<br/>(stack/register)"]
        Params["Build ParamActive<br/>(argument indices)"]
    end
    
    Proto["Create Prototype<br/>(ProtoModel)"]
    Cache["Add to ScopeInternal cache"]
    Decode["XmlDecode"]
    Return["Return FunctionSymbol"]
    
    Start --> XML
    XML --> Vars
    Vars --> Types
    Types --> Addrs
    Addrs --> Params
    Params --> Proto
    Proto --> Cache
    Cache --> Decode
    Decode --> Return
```

### Variable Address Calculation

Variables are mapped to addresses based on their kind:

| Variable Kind | Address Space | Calculation |
|---------------|---------------|-------------|
| `R_ANAL_VAR_KIND_BPV` | stack space | `(delta + bp_off - extraPop)` relative to stack pointer |
| `R_ANAL_VAR_KIND_REG` | register space | Register offset from `r_reg_index_get` |
| `R_ANAL_VAR_KIND_SPV` | Not supported | Warning emitted |

The `ParamActive` class tracks which parameters are used and determines their indices for the function signature:

**Sources:** [src/R2Scope.cpp:88-437](), [src/R2Scope.cpp:181-216](), [src/R2Scope.cpp:220-259](), [src/R2Scope.cpp:274-396]()

### XML Document Structure

The scope translation builds an XML document representing the function:

```
<mapsym>
  <function name="..." size="1" id="...">
    <addr space="ram" offset="0x..."/>
    <localdb lock="false" main="stack">
      <scope name="...">
        <parent id="..."/>
        <rangelist/>
        <symbollist>
          <mapsym>
            <symbol name="..." typelock="true" cat="0" index="..."/>
            <type>...</type>
            <addr space="stack" offset="..."/>
            <rangelist>...</rangelist>
          </mapsym>
        </symbollist>
      </scope>
    </localdb>
    <prototype extrapop="..." model="...">
      <returnsym>...</returnsym>
    </prototype>
  </function>
</mapsym>
```

**Sources:** [src/R2Scope.cpp:100-432]()

## Stage 5: Type System Translation

`R2TypeFactory` queries radare2's SDB type database and converts types to Ghidra's `Datatype` hierarchy. This handles structs, enums, typedefs, and primitive types.

### Type Resolution Strategy

```mermaid
graph TB
    Query["fromCString()"]
    Check["Check cache<br/>(TypeFactory)"]
    
    subgraph "R2 Type Query"
        Kind["r_type_kind()"]
        Struct["queryR2Struct()"]
        Enum["queryR2Enum()"]
        Typedef["queryR2Typedef()"]
    end
    
    Recur["Recursive resolution<br/>(with stack detection)"]
    Create["Create Datatype"]
    Cache["Add to cache"]
    
    Query --> Check
    Check -->|Not found| Kind
    Check -->|Found| Cache
    
    Kind -->|R_TYPE_STRUCT| Struct
    Kind -->|R_TYPE_ENUM| Enum
    Kind -->|R_TYPE_TYPEDEF| Typedef
    
    Struct --> Recur
    Typedef --> Recur
    Recur --> Create
    Enum --> Create
    Create --> Cache
```

### Struct Translation Example

For a struct in SDB:
```
struct.Point=x,y
struct.Point.x=int,0,0
struct.Point.y=int,4,0
```

The factory creates a `TypeStruct` with `TypeField` entries:

**Sources:** [src/R2TypeFactory.cpp:38-94](), [src/R2TypeFactory.cpp:152-171](), [src/R2TypeFactory.cpp:188-210]()

### Recursion Detection

The type factory maintains a `std::set<std::string>` stack to detect circular type references:

```mermaid
graph LR
    A["Type A<br/>(contains B*)"]
    B["Type B<br/>(contains A*)"]
    Stack["stackTypes set"]
    
    A -->|"insert 'A'"| Stack
    A -->|"resolve B"| B
    B -->|"check 'B'"| Stack
    B -->|"insert 'B'"| Stack
    B -->|"resolve A"| A
    A -->|"'A' already in set!"| Stack
    Stack -->|"Warning: recursion"| A
```

**Sources:** [src/R2TypeFactory.cpp:152-157]()

## Stage 6: P-code Generation

Sleigh translates binary instructions into P-code intermediate representation. The `Translate` interface provides instruction decoding and P-code emission.

### Translation Components

| Component | Purpose |
|-----------|---------|
| `SleighArchitecture` | Manages Sleigh spec loading |
| `Translate` | Instruction decoder interface |
| `PcodeEmit` | P-code operation emitter |
| `PcodeFixupPreprocessor` | Optional P-code optimizations |

### P-code Generation Flow

```mermaid
sequenceDiagram
    participant Func as "Funcdata"
    participant Action as "Action::perform()"
    participant LoadImage as "R2LoadImage"
    participant Translate as "Sleigh Translator"
    participant Pcode as "PcodeOpBank"
    
    Action->>LoadImage: Load instruction bytes
    LoadImage->>Translate: translate->oneInstruction()
    Translate->>Translate: Decode instruction
    Translate->>Pcode: Emit P-code ops
    Note over Pcode: CPUI_LOAD<br/>CPUI_STORE<br/>CPUI_CALL<br/>CPUI_BRANCH<br/>etc.
    
    opt Fixups enabled
        Action->>PcodeFixupPreprocessor: Apply fixups
        Note over PcodeFixupPreprocessor: Shared return jumps<br/>Relocation handling
    end
    
    Pcode-->>Func: P-code basic blocks
```

### P-code Instruction Example

For an x86 instruction `mov eax, [ebx]`:

```
# Binary: 8b 03
# Assembly: mov eax, [ebx]

# P-code:
tmp1 = LOAD ram(ebx)
eax = COPY tmp1
```

The P-code operations use standard opcode types defined in Ghidra's `OpCode` enum (e.g., `CPUI_LOAD`, `CPUI_STORE`, `CPUI_INT_ADD`).

**Sources:** [src/core_ghidra.cpp:188-190](), [src/core_ghidra.cpp:496-525]()

## Stage 7: Decompilation Analysis

The Ghidra decompiler engine performs data flow and control flow analysis on the P-code to produce high-level code constructs. This is orchestrated by the `Action` framework.

### Action Execution

```mermaid
graph TB
    Reset["action->reset()"]
    Perform["action->perform()"]
    
    subgraph "Analysis Actions"
        DF["Data Flow Analysis"]
        CF["Control Flow Structuring"]
        VR["Variable Recovery"]
        TE["Type Propagation"]
        CS["Cast Simplification"]
        CE["Common Subexpression"]
    end
    
    Result["Funcdata with AST"]
    Warnings["Collect Warnings"]
    
    Reset --> Perform
    Perform --> DF
    DF --> CF
    CF --> VR
    VR --> TE
    TE --> CS
    CS --> CE
    CE --> Result
    Result --> Warnings
```

The action groups are configurable:

```cpp
allacts.universalAction(this);
allacts.resetDefaults();
if (rawptr) {
    allacts.cloneGroup("decompile", "decompile-deuglified");
    allacts.removeFromGroup("decompile-deuglified", "fixateglobals");
    allacts.setCurrent("decompile-deuglified");
}
```

When `rawptr` is enabled, the `fixateglobals` action (which creates `uRam0x...` variable names) is removed.

**Sources:** [src/core_ghidra.cpp:186-197](), [src/R2Architecture.cpp:113-122]()

### Sleep Management

During long-running analysis, r2ghidra manages radare2's sleep state to allow user interruption:

```mermaid
sequenceDiagram
    participant Arch as "R2Architecture"
    participant Core as "RCore"
    participant Analysis as "action->perform()"
    
    Arch->>Core: sleepBegin()
    Note over Core: User can interrupt<br/>with Ctrl+C
    Arch->>Analysis: Execute analysis actions
    Analysis-->>Arch: Result
    Arch->>Core: sleepEnd()
    
    alt Exception during analysis
        Analysis-->>Arch: LowlevelError
        Arch->>Core: sleepEndForce()
        Arch-->>Arch: Re-throw error
    end
```

**Sources:** [src/core_ghidra.cpp:185](), [src/core_ghidra.cpp:199-204]()

## Stage 8: Output Generation

The final stage converts the decompiled `Funcdata` into the requested output format. This involves XML generation, parsing, and formatting.

### Output Format Pipeline

```mermaid
graph TB
    DocFunc["arch.print->docFunction()"]
    GenXML["Generate XML to stream"]
    
    subgraph "Mode-Specific Processing"
        XML["XML Mode<br/>(wrap in result tag)"]
        ParseXML["Parse XML<br/>(ParseCodeXML)"]
        RCodeMeta["Create RCodeMeta"]
        Format["Format output"]
    end
    
    Output["Display to user"]
    
    DocFunc --> GenXML
    GenXML --> XML
    GenXML --> ParseXML
    ParseXML --> RCodeMeta
    RCodeMeta --> Format
    XML --> Output
    Format --> Output
```

### RCodeMeta Structure

`RCodeMeta` is radare2's code annotation structure containing:

- **code**: Raw decompiled C code string
- **annotations**: Vector of code annotations (variables, offsets, types)
- **r_codemeta**: Metadata for each line

Output formatting functions:

| Function | Purpose |
|----------|---------|
| `r_codemeta_print()` | Plain text output |
| `r_codemeta_print2()` | Text with offset annotations |
| `r_codemeta_print_disasm()` | Side-by-side disassembly |
| `r_codemeta_print_json()` | JSON representation |
| `r_codemeta_print_comment_cmds()` | Comment commands for `pdg*` |

**Sources:** [src/core_ghidra.cpp:213-260](), [src/core_ghidra.cpp:296-376]()

### PrintC Configuration

The `R2PrintC` class (derived from `PrintC`) formats the output with configurable options:

```mermaid
graph LR
    Config["RConfig variables"]
    
    subgraph "PrintC Settings"
        CPP["r2ghidra.cmt.cpp<br/>(C++ style comments)"]
        Indent["r2ghidra.indent<br/>(indent size)"]
        LineLen["r2ghidra.linelen<br/>(max line length)"]
        CmtIndent["r2ghidra.cmt.indent<br/>(comment indent)"]
        Casts["r2ghidra.casts<br/>(show type casts)"]
    end
    
    PrintC["PrintC/R2PrintC"]
    
    Config --> CPP
    Config --> Indent
    Config --> LineLen
    Config --> CmtIndent
    Config --> Casts
    
    CPP --> PrintC
    Indent --> PrintC
    LineLen --> PrintC
    CmtIndent --> PrintC
    Casts --> PrintC
```

**Sources:** [src/core_ghidra.cpp:142-160](), [src/core_ghidra.cpp:176-181]()

## Error Handling and Warnings

The pipeline uses exception handling and a warning collection system to handle errors gracefully.

### Exception Flow

```mermaid
graph TB
    Try["try block"]
    Decompile["Decompile()"]
    Catch["catch LowlevelError"]
    CreateError["Create error RCodeMeta"]
    Format["Format error message"]
    
    Try --> Decompile
    Decompile -->|Success| Return["Return RCodeMeta"]
    Decompile -->|Exception| Catch
    Catch --> CreateError
    CreateError --> Format
    Format --> Return
```

### Warning Collection

Non-fatal issues are collected as warnings and optionally displayed:

```cpp
if (cfg_var_verbose.GetBool(core->config)) {
    for (const auto &warning : arch.getWarnings()) {
        func->warningHeader("[r2ghidra] " + warning);
    }
}
```

Common warnings include:
- Failed type resolution
- Missing calling conventions
- Variable overlap detection
- Unsupported variable kinds
- Register mapping failures

**Sources:** [src/core_ghidra.cpp:208-212](), [src/core_ghidra.cpp:267-280](), [src/core_ghidra.cpp:378-399]()

## Configuration Variables

The pipeline behavior is controlled by multiple configuration variables:

| Variable | Default | Purpose |
|----------|---------|---------|
| `r2ghidra.sleighhome` | "" | Path to Sleigh specs |
| `r2ghidra.lang` | "" | Override Sleigh language ID |
| `r2ghidra.vars` | false | Use radare2 variable analysis |
| `r2ghidra.maximplref` | 2 | Max implicit references |
| `r2ghidra.rawptr` | true | Raw pointer display |
| `r2ghidra.verbose` | false | Show warnings |
| `r2ghidra.casts` | false | Show type casts |
| `r2ghidra.fixups` | false | Apply P-code fixups |
| `r2ghidra.roprop` | 0 | Read-only propagation level |
| `r2ghidra.timeout` | 0 | Decompilation timeout (Unix only) |

**Sources:** [src/core_ghidra.cpp:61-79]()

## Pipeline Performance Considerations

### Thread Safety

The `DecompilerLock` uses a recursive mutex (`std::recursive_mutex`) to ensure only one decompilation occurs at a time. When blocked, the lock uses radare2's `r_cons_sleep_begin/end` to allow console operations.

### Timeout Mechanism (Unix)

On Unix systems, decompilation can be run in a separate process with a timeout:

```mermaid
sequenceDiagram
    participant Parent as "Parent Process"
    participant Child as "Child Process (fork)"
    participant Pipe
    
    Parent->>Parent: Create pipe
    Parent->>Child: fork()
    
    Child->>Child: Run decompilation
    Child->>Pipe: Write completion marker
    Child->>Child: exit(0)
    
    Parent->>Parent: select() with timeout
    alt Completed before timeout
        Parent->>Pipe: Read completion marker
        Parent->>Parent: Success
    else Timeout
        Parent->>Child: kill(SIGKILL)
        Parent->>Parent: Report timeout
    end
```

**Sources:** [src/core_ghidra.cpp:629-684]()

---

# Page: Plugin Integration

# Plugin Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configure](configure)
- [configure.acr](configure.acr)
- [meson.build](meson.build)
- [src/SleighAsm.cpp](src/SleighAsm.cpp)
- [src/anal_ghidra.cpp](src/anal_ghidra.cpp)
- [src/core_ghidra.cpp](src/core_ghidra.cpp)

</details>



This page explains how r2ghidra integrates with radare2's plugin system through its core and analysis plugin interfaces. It covers plugin registration, command dispatching, analysis hooks, and lifecycle management across different radare2 versions.

For details about the decompilation flow and data translation, see [Decompilation Pipeline](#4.2). For architecture-specific details, see [Sleigh Processor Support](#4.4).

## Plugin System Overview

r2ghidra implements two primary plugin types to integrate with radare2:

| Plugin Type | Purpose | Primary Functions |
|------------|---------|------------------|
| **RCorePlugin** | Command interface for decompilation | `pdg*` command family |
| **RAnalPlugin** (legacy) | Instruction analysis and ESIL generation | Opcode analysis, register profiles |
| **RArchPlugin** (R2 5.8.0+) | Unified architecture/analysis interface | Replaces RAnalPlugin in newer versions |

The plugin architecture follows radare2's modular design where plugins are dynamically loaded shared libraries that register themselves through standardized interfaces. r2ghidra's plugins bridge radare2's analysis framework to Ghidra's native decompiler components.

**Sources:** [src/core_ghidra.cpp:1-780](), [src/anal_ghidra.cpp:1-50](), Diagram 5 from high-level architecture

## Plugin Registration Flow

```mermaid
sequenceDiagram
    participant R2 as radare2 Core
    participant CorePl as core_r2ghidra.so<br/>(Shared Library)
    participant CoreInit as r2ghidra_core_init
    participant ArchReg as r_arch_plugin_add
    participant Config as RConfig System
    
    R2->>CorePl: dlopen() plugin
    CorePl->>CoreInit: Call init function
    CoreInit->>CoreInit: startDecompilerLibrary()
    CoreInit->>ArchReg: Register r_arch_plugin_ghidra
    Note over ArchReg: Adds analysis/arch capabilities
    CoreInit->>Config: Register r2ghidra.* config vars
    Note over Config: sleighhome, lang, verbose,<br/>casts, indent, etc.
    CoreInit->>CoreInit: SetInitialSleighHome(cfg)
    CoreInit-->>R2: Plugin ready
```

**Plugin Entry Points**

The plugin system distinguishes between two radare2 version eras:

**Modern (R2 ≥ 5.9.9):**
```cpp
// Session-based plugin interface
extern "C" bool r2ghidra_core_init(RCorePluginSession *cps)
extern "C" bool r2ghidra_core_cmd(RCorePluginSession *cps, const char *input)
extern "C" bool r2ghidra_core_fini(RCorePluginSession *cps, const char *cmd)
```

**Legacy (R2 < 5.9.9):**
```cpp
// Pointer-based plugin interface
extern "C" int r2ghidra_core_init(void *user, const char *cmd)
extern "C" int r2ghidra_core_cmd(void *user, const char *input)
extern "C" int r2ghidra_core_fini(void *user, const char *cmd)
```

**Sources:** [src/core_ghidra.cpp:687-779](), [src/core_ghidra.cpp:717-765]()

## Core Plugin Implementation

The core plugin provides the `pdg*` command family for decompilation operations.

### Command Dispatcher Architecture

```mermaid
graph TB
    User["User Input:<br/>pdg, pdgj, pdgx, etc."]
    Dispatch["r2ghidra_core_cmd()<br/>[core_ghidra.cpp:687-704]"]
    Timeout["_cmd()<br/>Timeout Handler<br/>[core_ghidra.cpp:629-684]"]
    Router["runcmd()<br/>Command Router<br/>[core_ghidra.cpp:583-627]"]
    
    subgraph Commands["Command Implementations"]
        PDG["pdg: DecompileCmd<br/>DEFAULT mode"]
        PDGJ["pdgj: DecompileCmd<br/>JSON mode"]
        PDGX["pdgx: DecompileCmd<br/>XML mode"]
        PDGA["pdga: DecompileCmd<br/>DISASM mode"]
        PDGSD["pdgsd: Disassemble()<br/>P-code display"]
        PDGS["pdgs: ListSleighLangs()"]
        PDGP["pdgp: EnablePlugin()"]
    end
    
    DecompFunc["Decompile()<br/>[core_ghidra.cpp:162-261]"]
    R2Arch["R2Architecture<br/>Context Setup"]
    GhidraEng["Ghidra Decompiler<br/>Engine"]
    
    User-->Dispatch
    Dispatch-->Timeout
    Timeout-->Router
    Router-->PDG
    Router-->PDGJ
    Router-->PDGX
    Router-->PDGA
    Router-->PDGSD
    Router-->PDGS
    Router-->PDGP
    
    PDG-->DecompFunc
    PDGJ-->DecompFunc
    PDGX-->DecompFunc
    PDGA-->DecompFunc
    
    DecompFunc-->R2Arch
    R2Arch-->GhidraEng
```

**Command Processing Flow**

Commands flow through three layers:

1. **Entry Point** (`r2ghidra_core_cmd`): Validates command prefix "pdg"
2. **Timeout Handler** (`_cmd`): Optional subprocess isolation with timeout
3. **Command Router** (`runcmd`): Dispatches to specific handlers

**Supported Commands:**

| Command | Handler | Output Format |
|---------|---------|---------------|
| `pdg` | `DecompileCmd(DEFAULT)` | Annotated C pseudocode |
| `pdgj` | `DecompileCmd(JSON)` | JSON with metadata |
| `pdgx` | `DecompileCmd(XML)` | Raw XML from decompiler |
| `pdgd` | `DecompileCmd(DEBUG_XML)` | Debug XML dump |
| `pdga` | `DecompileCmd(DISASM)` | Side-by-side disassembly |
| `pdgo` | `DecompileCmd(OFFSET)` | Pseudocode with offsets |
| `pdg*` | `DecompileCmd(STATEMENTS)` | r2 comment commands |
| `pdgsd N` | `Disassemble(N)` | P-code disassembly |
| `pdgs/pdgL` | `ListSleighLangs()` | Available languages |
| `pdgss` | `PrintAutoSleighLang()` | Auto-detected language |
| `pdgp` | `EnablePlugin()` | Enable Sleigh plugins |

**Sources:** [src/core_ghidra.cpp:583-684](), [src/core_ghidra.cpp:107-130]()

### Configuration System

The plugin registers configuration variables with radare2's `RConfig` system during initialization:

```mermaid
graph LR
    Init["r2ghidra_core_init()"]
    ConfigVar["ConfigVar Class<br/>[core_ghidra.cpp:34-56]"]
    Registry["vars_all Vector<br/>Static Registry"]
    
    subgraph Variables["Configuration Variables"]
        V1["r2ghidra.sleighhome"]
        V2["r2ghidra.lang"]
        V3["r2ghidra.vars"]
        V4["r2ghidra.cmt.cpp"]
        V5["r2ghidra.indent"]
        V6["r2ghidra.verbose"]
        V7["r2ghidra.casts"]
        V8["r2ghidra.timeout"]
        More["... and more"]
    end
    
    R2Config["RConfig System"]
    Callback["SleighHomeConfig<br/>Callback"]
    
    Init-->ConfigVar
    ConfigVar-->Registry
    Registry-->V1
    Registry-->V2
    Registry-->V3
    Registry-->V4
    Registry-->V5
    Registry-->V6
    Registry-->V7
    Registry-->V8
    Registry-->More
    
    V1-->Callback
    V1-->R2Config
    V2-->R2Config
    V3-->R2Config
    V4-->R2Config
```

**Configuration Variables:**

Static `ConfigVar` objects are defined at file scope and automatically register themselves:

```cpp
// Example configuration variables
CV cfg_var_sleighhome ("sleighhome",  "",         "SLEIGHHOME", SleighHomeConfig);
CV cfg_var_sleighid   ("lang",        "",         "Custom Sleigh ID to override...");
CV cfg_var_verbose    ("verbose",     "false",    "Show verbose warning messages...");
```

The `SleighHomeConfig` callback at [core_ghidra.cpp:706-715]() reinitializes Sleigh when the home directory changes.

**Sources:** [src/core_ghidra.cpp:34-80](), [src/core_ghidra.cpp:706-715](), [src/core_ghidra.cpp:724-765]()

## Analysis Plugin Implementation

The analysis plugin provides architecture information, instruction analysis, and ESIL generation for radare2's analysis engine.

### Architecture Plugin Registration

```mermaid
graph TB
    CoreInit["r2ghidra_core_init()"]
    ArchPlugin["r_arch_plugin_ghidra<br/>Static Plugin Struct"]
    
    subgraph Plugin["RArchPlugin Structure"]
        Name["name = 'r2ghidra'"]
        Desc["desc = 'Ghidra analysis'"]
        License["license = 'LGPL3'"]
        Arch["arch = 'r2ghidra'"]
        Info["archinfo = archinfo()"]
        Decode["decode = sleigh_op()"]
        Regs["regs = r2ghidra_regs()"]
        ESIL["esil = sleigh_esil()"]
    end
    
    ArchAdd["r_arch_plugin_add()<br/>radare2 API"]
    AnalArch["core->anal->arch<br/>Plugin Registry"]
    
    CoreInit-->ArchPlugin
    ArchPlugin-->Name
    ArchPlugin-->Desc
    ArchPlugin-->License
    ArchPlugin-->Arch
    ArchPlugin-->Info
    ArchPlugin-->Decode
    ArchPlugin-->Regs
    ArchPlugin-->ESIL
    
    ArchPlugin-->ArchAdd
    ArchAdd-->AnalArch
```

**Version Compatibility:**

The plugin adapts to two radare2 plugin systems:

- **R2 ≥ 5.8.9**: Uses `RArchPlugin` (unified architecture interface)
- **R2 < 5.8.9**: Uses `RAnalPlugin` (legacy analysis interface)

The code uses preprocessor conditionals:
```cpp
#if R2_VERSION_NUMBER >= 50809
extern "C" RArchPlugin r_arch_plugin_ghidra;
#else
extern "C" RAnalPlugin r_anal_plugin_ghidra;
#endif
```

**Sources:** [src/core_ghidra.cpp:717-765](), [src/anal_ghidra.cpp:76-130]()

### Instruction Analysis Flow

```mermaid
sequenceDiagram
    participant R2 as radare2 Analysis
    participant SleidArch as slid_arch()<br/>[anal_ghidra.cpp:50-73]
    participant SleighASM as sanal (SleighAsm*)<br/>Global Instance
    participant AnalType as anal_type()<br/>[anal_ghidra.cpp:788-872]
    participant TypeFuncs as anal_type_XXX()<br/>Type-specific analyzers
    
    R2->>SleidArch: archinfo(query)
    SleidArch->>SleidArch: Initialize if needed
    SleidArch->>SleighASM: init(cpu, bits, be)
    Note over SleighASM: Loads Sleigh specs,<br/>initializes translator
    
    R2->>R2: sleigh_op(op, addr, data, len)
    Note over R2: Instruction decode request
    R2->>SleighASM: genOpcode(pcode_slg, addr)
    SleighASM-->>R2: P-code operations
    
    R2->>AnalType: Analyze P-code
    AnalType->>AnalType: Build unique var map
    AnalType->>TypeFuncs: Try anal_type_XCHG()
    TypeFuncs-->>AnalType: Result
    AnalType->>TypeFuncs: Try anal_type_SINGLE()
    TypeFuncs-->>AnalType: Result
    AnalType->>TypeFuncs: Try anal_type_XSWI()
    TypeFuncs-->>AnalType: Result
    AnalType->>TypeFuncs: Try anal_type_MOV()
    TypeFuncs-->>AnalType: Result
    Note over AnalType: Falls through type<br/>detectors until match
    AnalType-->>R2: Set op->type
```

**Analysis Type Detection:**

The `anal_type` function at [anal_ghidra.cpp:788-872]() uses a cascade of type-specific analyzers:

| Analyzer | Operation Types | P-code Keys |
|----------|----------------|-------------|
| `anal_type_XCHG` | `R_ANAL_OP_TYPE_XCHG` | 3x `CPUI_COPY` pattern |
| `anal_type_SINGLE` | `CAST`, `NEW`, `ABS` | Direct P-code mapping |
| `anal_type_XSWI` | `SWI`, `CSWI` | `CPUI_CALLOTHER` |
| `anal_type_XCMP` | `CMP`, `ACMP` | `CPUI_INT_SUB/AND` + `EQUAL` |
| `anal_type_NOR` | `R_ANAL_OP_TYPE_NOR` | `CPUI_INT_OR` + `NEGATE` |
| `anal_type_XPUSH` | `UPUSH`, `RPUSH`, `PUSH` | `CPUI_STORE` to SP |
| `anal_type_POP` | `R_ANAL_OP_TYPE_POP` | `CPUI_LOAD` from SP |
| `anal_type_STORE` | `R_ANAL_OP_TYPE_STORE` | `CPUI_STORE`, `CPUI_COPY` |
| `anal_type_LOAD` | `R_ANAL_OP_TYPE_LOAD` | `CPUI_LOAD`, `CPUI_COPY` |
| `anal_type_XXX` | `ADD`, `SUB`, `MUL`, etc. | Arithmetic P-codes |
| `anal_type_NOT` | `R_ANAL_OP_TYPE_NOT` | `CPUI_INT_NEGATE` |
| `anal_type_MOV` | `R_ANAL_OP_TYPE_MOV` | `CPUI_COPY`, `CPUI_STORE` |

**Sources:** [src/anal_ghidra.cpp:788-872](), [src/anal_ghidra.cpp:185-871]()

### Architecture Information

The `archinfo` function provides architecture-specific information to radare2:

```cpp
extern "C" int archinfo(RArchSession *as, ut32 query) {
    char *arch = slid_arch(Gcore->anal);
    if (sanal != nullptr) {
        switch (query) {
            case R_ARCH_INFO_MAXOP_SIZE: return sanal->maxopsz;
            case R_ARCH_INFO_MINOP_SIZE: return sanal->minopsz;
            case R_ARCH_INFO_CODE_ALIGN:
            case R_ARCH_INFO_DATA_ALIGN: return sanal->alignment;
        }
    }
    return 1;
}
```

This provides:
- **Maximum/minimum opcode sizes**: For instruction boundary detection
- **Alignment requirements**: For proper code analysis

**Sources:** [src/anal_ghidra.cpp:77-130](), [src/SleighAsm.cpp:11-58]()

## Plugin Lifecycle Management

```mermaid
stateDiagram-v2
    [*] --> Unloaded
    Unloaded --> Initializing: dlopen()
    
    state Initializing {
        [*] --> StartLibrary
        StartLibrary --> RegisterArch: startDecompilerLibrary()
        RegisterArch --> ConfigVars: r_arch_plugin_add()
        ConfigVars --> SleighHome: Register r2ghidra.* vars
        SleighHome --> [*]: SetInitialSleighHome()
    }
    
    Initializing --> Ready
    
    state Ready {
        [*] --> Idle
        Idle --> Processing: Command received
        Processing --> Decompiling: pdg* command
        Processing --> Analyzing: Analysis hook
        Decompiling --> Idle
        Analyzing --> Idle
    }
    
    Ready --> Cleanup: Plugin unload
    
    state Cleanup {
        [*] --> Shutdown
        Shutdown --> [*]: shutdownDecompilerLibrary()
    }
    
    Cleanup --> [*]
```

**Initialization Sequence:**

1. **Library Loading** (`dlopen`): radare2 loads `core_r2ghidra.so`
2. **Core Init** (`r2ghidra_core_init`):
   - Calls `startDecompilerLibrary()` to initialize Ghidra components
   - Registers architecture plugin via `r_arch_plugin_add()`
   - Registers all configuration variables
   - Sets initial SLEIGHHOME path
3. **Lazy Initialization**: Sleigh architecture is initialized on first use

**Cleanup Sequence:**

1. **Core Fini** (`r2ghidra_core_fini`):
   - Acquires decompiler mutex
   - Calls `shutdownDecompilerLibrary()`
   - Releases resources

**Thread Safety:**

A recursive mutex `decompiler_mutex` at [core_ghidra.cpp:82]() protects decompiler state. The `DecompilerLock` RAII class at [core_ghidra.cpp:84-105]() automatically handles locking with support for radare2's sleep mechanism during contention.

**Sources:** [src/core_ghidra.cpp:82-105](), [src/core_ghidra.cpp:724-779]()

## Timeout Mechanism

For potentially long-running decompilations, r2ghidra supports process isolation with timeout:

```mermaid
graph TB
    CmdEntry["_cmd()<br/>Entry Point<br/>[core_ghidra.cpp:629]"]
    CheckTimeout["Check r2ghidra.timeout"]
    
    subgraph Unix["Unix Systems Only"]
        Fork["r_sys_fork()"]
        Child["Child Process"]
        Parent["Parent Process"]
        Pipe["Pipe for Completion"]
        Select["select() with Timeout"]
        Kill["kill(pid, 9)"]
    end
    
    Direct["runcmd()<br/>Direct Execution"]
    
    CmdEntry-->CheckTimeout
    CheckTimeout-->|timeout > 0|Fork
    CheckTimeout-->|timeout = 0|Direct
    
    Fork-->Child
    Fork-->Parent
    
    Child-->Direct
    Direct-->Pipe
    Pipe-->|Success byte|Parent
    
    Parent-->Select
    Select-->|Timeout|Kill
    Select-->|Success|Parent
```

**Implementation Details:**

- **Configuration**: Set via `r2ghidra.timeout` (milliseconds)
- **Mechanism**: Uses Unix `fork()`, `pipe()`, and `select()`
- **Isolation**: Child process executes decompilation
- **Signaling**: Child writes completion byte to pipe
- **Termination**: Parent kills child on timeout

**Platform Support:**

- **Unix/Linux/macOS**: Full support via `fork()`
- **Windows**: Falls back to direct execution (no timeout)

**Sources:** [src/core_ghidra.cpp:629-684]()

## Version Compatibility Layer

r2ghidra maintains compatibility across multiple radare2 versions through preprocessor conditionals:

**Major Version Boundaries:**

| Version | Changes | Affected Components |
|---------|---------|---------------------|
| R2 5.7.9 | ESIL subsystem refactored | ESIL generation, type definitions |
| R2 5.8.9 | RArchPlugin introduced | Plugin registration, architecture info |
| R2 5.9.9 | Session-based plugins | Entry point signatures, core access |
| R2 6.0.3 | Codemeta printing changes | Output formatting functions |

**Compatibility Patterns:**

```cpp
// Example: Session vs pointer-based interface
#if R2_VERSION_NUMBER >= 50909
extern "C" bool r2ghidra_core_cmd(RCorePluginSession *cps, const char *input) {
    RCore *core = cps->core;
    // ...
}
#else
extern "C" int r2ghidra_core_cmd(void *user, const char *input) {
    RCore *core = (RCore *) user;
    // ...
}
#endif
```

**Console API Changes:**

Functions that interact with `r_cons` have version-specific calls:
- `r_cons_printf(core->cons, ...)` for R2 ≥ 5.9.9
- `r_cons_printf(...)` for older versions

**Sources:** [src/core_ghidra.cpp:28-30](), [src/core_ghidra.cpp:687-704](), [src/anal_ghidra.cpp:15-25]()

## Build System Integration

The Meson build system compiles r2ghidra as a shared library plugin:

```mermaid
graph LR
    Meson["meson.build"]
    
    subgraph Sources["Source Files"]
        CoreSrc["core_ghidra.cpp<br/>core_ghidra_plugin.c"]
        AnalSrc["anal_ghidra.cpp<br/>anal_ghidra_plugin.c"]
        BridgeSrc["R2Architecture.cpp<br/>R2Scope.cpp<br/>R2TypeFactory.cpp<br/>..."]
    end
    
    subgraph Dependencies["Dependencies"]
        R2Core["r_core<br/>(pkg-config)"]
        GhidraNative["libdecomp_static<br/>(ghidra-native)"]
        PugiXML["pugixml"]
        ZLib["zlib"]
    end
    
    Plugin["core_r2ghidra.so<br/>(Shared Library)"]
    InstallDir["${R2_LIBR_PLUGINS}<br/>or ${PREFIX}/lib/radare2/plugins"]
    
    Meson-->CoreSrc
    Meson-->AnalSrc
    Meson-->BridgeSrc
    
    Meson-->R2Core
    Meson-->GhidraNative
    Meson-->PugiXML
    Meson-->ZLib
    
    CoreSrc-->Plugin
    AnalSrc-->Plugin
    BridgeSrc-->Plugin
    R2Core-->Plugin
    GhidraNative-->Plugin
    PugiXML-->Plugin
    ZLib-->Plugin
    
    Plugin-->InstallDir
```

**Build Configuration:**

The `shared_library` directive at [meson.build:112-120]() creates the plugin with:
- **Output Name**: `core_r2ghidra` (becomes `core_r2ghidra.so`/`.dll`)
- **Installation**: Automatic to radare2 plugin directory
- **Dependencies**: Linked against r2 libraries and Ghidra static libs
- **Standards**: C11 for C code, C++14 for C++ code

**Plugin Discovery:**

radare2 discovers plugins in:
1. System plugin directory: `${R2_LIBR_PLUGINS}` (e.g., `/usr/lib/radare2/plugins`)
2. User plugin directory: `${R2_USER_PLUGINS}` (e.g., `~/.local/share/radare2/plugins`)

**Sources:** [meson.build:97-120](), [configure:480-506]()

## Global State Management

r2ghidra uses minimal global state for plugin coordination:

```mermaid
graph TB
    subgraph Globals["Global Variables"]
        Mutex["decompiler_mutex<br/>std::recursive_mutex<br/>[core_ghidra.cpp:82]"]
        Gcore["Gcore<br/>RCore*<br/>[SleighAsm.cpp:8]"]
        Sanal["sanal<br/>SleighAsm*<br/>[anal_ghidra.cpp:28]"]
    end
    
    subgraph CorePlugin["Core Plugin"]
        CoreCmd["r2ghidra_core_cmd()"]
        CoreInit["r2ghidra_core_init()"]
        Decompile["Decompile()"]
    end
    
    subgraph AnalPlugin["Analysis Plugin"]
        ArchInfo["archinfo()"]
        SleighOp["sleigh_op()"]
        SleidArch["slid_arch()"]
    end
    
    Mutex-->CoreCmd
    Mutex-->CoreInit
    Mutex-->Decompile
    
    Gcore-->CoreInit
    Gcore-->SleidArch
    Gcore-->ArchInfo
    
    Sanal-->SleidArch
    Sanal-->SleighOp
    Sanal-->ArchInfo
```

**Global Variables:**

- **`decompiler_mutex`**: Protects decompiler operations from concurrent access
- **`Gcore`**: Pointer to RCore, set during initialization (legacy R2 < 5.9.9)
- **`sanal`**: Global SleighAsm instance, lazily initialized per architecture

**Rationale:**

Global state is necessary because:
1. radare2's plugin API has limited context passing in older versions
2. Sleigh initialization is expensive and should be cached
3. Thread safety requires centralized synchronization

**Sources:** [src/core_ghidra.cpp:82](), [src/SleighAsm.cpp:7-9](), [src/anal_ghidra.cpp:28]()

---

# Page: Sleigh Processor Support

# Sleigh Processor Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ArchMap.cpp](src/ArchMap.cpp)
- [src/ArchMap.h](src/ArchMap.h)
- [src/R2Architecture.cpp](src/R2Architecture.cpp)
- [src/R2Architecture.h](src/R2Architecture.h)
- [src/SleighAsm.cpp](src/SleighAsm.cpp)
- [src/anal_ghidra.cpp](src/anal_ghidra.cpp)

</details>



This page explains how r2ghidra leverages Ghidra's Sleigh processor specification system to provide multi-architecture support for decompilation and instruction analysis. Sleigh is a domain-specific language for describing processor instruction semantics, which r2ghidra uses to translate machine code into P-code (Ghidra's intermediate representation) and ultimately into decompiled C code.

For information about the overall decompilation pipeline, see [Decompilation Pipeline](#4.2). For details about how architectures are initialized in the decompiler context, see [Architecture Abstraction](#5.3). For the analysis plugin's use of Sleigh for instruction analysis, see [Analysis Plugin](#5.2).

## Sleigh System Overview

Sleigh is Ghidra's instruction semantic specification framework that defines how machine instructions are translated into P-code operations. r2ghidra uses Sleigh to support multiple architectures without requiring architecture-specific C++ code.

```mermaid
graph TB
    subgraph "Sleigh Specification Files"
        LDEFS["Language Definitions<br/>*.ldefs files"]
        PSPEC["Processor Specs<br/>*.pspec files"]
        CSPEC["Compiler Specs<br/>*.cspec files"]
        SLA["Compiled Sleigh<br/>*.sla files"]
    end
    
    subgraph "r2ghidra Components"
        ArchMap["ArchMap<br/>arch_map registry"]
        SleighAsm["SleighAsm<br/>Sleigh engine wrapper"]
        R2Arch["R2Architecture<br/>Decompiler context"]
        AnalGhidra["anal_ghidra<br/>Analysis plugin"]
    end
    
    subgraph "radare2 Configuration"
        Config["asm.arch<br/>asm.cpu<br/>asm.bits<br/>cfg.bigendian"]
    end
    
    subgraph "Sleigh Runtime"
        Trans["Sleigh Translator<br/>P-code generator"]
        Context["ContextInternal<br/>Context database"]
        LoadImage["AsmLoadImage<br/>Binary loader"]
    end
    
    Config --> ArchMap
    ArchMap --> SleighAsm
    
    LDEFS --> SleighAsm
    PSPEC --> SleighAsm
    CSPEC --> SleighAsm
    SLA --> Trans
    
    SleighAsm --> Trans
    SleighAsm --> Context
    SleighAsm --> LoadImage
    
    SleighAsm --> AnalGhidra
    SleighAsm --> R2Arch
    
    Trans --> AnalGhidra
    Trans --> R2Arch
```

**Diagram: Sleigh System Architecture**

The Sleigh system provides:
- **Language-neutral instruction semantics**: One specification supports disassembly, analysis, and decompilation
- **P-code translation**: Machine instructions are translated to a canonical intermediate representation
- **Register definitions**: Complete register layouts including overlapping register relationships
- **Calling conventions**: Parameter passing and return value conventions for each compiler variant
- **Context sensitivity**: Support for processor modes (e.g., ARM Thumb mode)

Sources: [src/SleighAsm.cpp:1-653](), [src/ArchMap.cpp:1-283](), [src/R2Architecture.cpp:1-184]()

## Sleigh Specification Files

Sleigh specifications are organized into four file types, each serving a distinct purpose in defining processor behavior.

### Language Definition Files (*.ldefs)

Language definition files index available processor specifications and their variants. These XML files declare processor families, endianness variants, bit sizes, and compiler flavors.

```mermaid
graph LR
    LDEFS["*.ldefs file"]
    Lang1["Language Entry 1<br/>x86:LE:32:default"]
    Lang2["Language Entry 2<br/>x86:LE:64:default"]
    Lang3["Language Entry 3<br/>ARM:LE:32:v7"]
    
    LDEFS --> Lang1
    LDEFS --> Lang2
    LDEFS --> Lang3
    
    Lang1 --> PSPEC1["x86.pspec"]
    Lang1 --> CSPEC1["x86.cspec"]
    Lang1 --> SLA1["x86.sla"]
    
    Lang2 --> PSPEC2["x86-64.pspec"]
    Lang2 --> CSPEC2["x86-64.cspec"]
    Lang2 --> SLA2["x86-64.sla"]
```

**Diagram: Language Definition Structure**

The `loadLanguageDescription()` function in [src/SleighAsm.cpp:339-367]() parses these files to build the `description` vector containing all available `LanguageDescription` objects. Each entry specifies:
- Processor name (e.g., "x86", "ARM", "MIPS")
- Endianness (BE/LE)
- Address space size (16/32/64 bits)
- Variant/flavor (e.g., "v7", "v8A", "Real Mode")
- References to associated .pspec, .cspec, and .sla files

Sources: [src/SleighAsm.cpp:339-367](), [src/SleighAsm.cpp:373-383]()

### Processor Specification Files (*.pspec)

Processor specifications define the register architecture and processor-specific behaviors. The `parseProcConfig()` function in [src/SleighAsm.cpp:166-194]() extracts:

- **Program counter register**: The PC/IP register name
- **Register definitions**: Complete register set with sizes and offsets
- **Context data**: Processor mode context variables
- **Register groupings**: Logical grouping of related registers

```mermaid
graph TB
    PSPEC["processor_spec<br/>XML root"]
    
    PC["programcounter<br/>register='rip'"]
    RegData["register_data<br/>Register metadata"]
    CtxData["context_data<br/>Mode contexts"]
    
    Reg1["register name='rax'<br/>group='general'"]
    Reg2["register name='eax'<br/>rename='RAX[0,4]'"]
    Reg3["register name='xmm0'<br/>group='xmm'"]
    
    PSPEC --> PC
    PSPEC --> RegData
    PSPEC --> CtxData
    
    RegData --> Reg1
    RegData --> Reg2
    RegData --> Reg3
```

**Diagram: Processor Specification Content**

The context data is particularly important for architectures with mode switches (like ARM Thumb mode or x86 Real Mode), parsed by `context.decodeFromSpec()` at [src/SleighAsm.cpp:183]().

Sources: [src/SleighAsm.cpp:166-194](), [src/SleighAsm.cpp:128-158]()

### Compiler Specification Files (*.cspec)

Compiler specifications define calling conventions and stack management. The `parseCompConfig()` function in [src/SleighAsm.cpp:110-126]() extracts:

- **Stack pointer register**: The SP register name
- **Default prototype**: Argument and return value register assignments
- **Calling conventions**: Named convention variants (cdecl, stdcall, etc.)

```mermaid
graph TB
    CSPEC["compiler_spec<br/>XML root"]
    
    SP["stackpointer<br/>register='rsp'"]
    DefProto["default_proto<br/>Default convention"]
    
    Proto["prototype"]
    Input["input<br/>Argument registers"]
    Output["output<br/>Return registers"]
    
    Arg1["pentry<br/>register='rdi'"]
    Arg2["pentry<br/>register='rsi'"]
    Ret["pentry<br/>register='rax'"]
    
    CSPEC --> SP
    CSPEC --> DefProto
    
    DefProto --> Proto
    Proto --> Input
    Proto --> Output
    
    Input --> Arg1
    Input --> Arg2
    Output --> Ret
```

**Diagram: Compiler Specification Structure**

The `parseProto()` and `parseDefaultProto()` functions at [src/SleighAsm.cpp:60-108]() parse prototype definitions to populate `arg_names` and `ret_names` vectors, excluding floating-point registers.

Sources: [src/SleighAsm.cpp:110-126](), [src/SleighAsm.cpp:60-108]()

### Compiled Sleigh Files (*.sla)

Compiled Sleigh files contain the actual instruction semantics - pattern matching rules and P-code emission specifications. These are binary files compiled from Sleigh source (*.slaspec) and loaded directly by the Sleigh translator at [src/SleighAsm.cpp:38]().

The translator uses these files to:
- Disassemble instructions via `trans.printAssembly()` at [src/SleighAsm.cpp:474]()
- Generate P-code via `trans.oneInstruction()` at [src/SleighAsm.cpp:505]()
- Query instruction properties via `trans.getInstruction()`

Sources: [src/SleighAsm.cpp:200-258](), [src/SleighAsm.cpp:469-514]()

## Architecture Detection and Mapping

r2ghidra maps radare2's architecture identifiers to Sleigh specification IDs through the `ArchMap` system.

```mermaid
graph TB
    subgraph "radare2 Configuration"
        Arch["asm.arch<br/>'x86'"]
        CPU["asm.cpu<br/>'x86.family=6'"]
        Bits["asm.bits<br/>'64'"]
        BE["cfg.bigendian<br/>'false'"]
        RClass["Binary Format<br/>'elf'"]
    end
    
    subgraph "ArchMap Registry"
        Map["arch_map<br/>std::map"]
        Mapper["ArchMapper<br/>for 'x86'"]
    end
    
    subgraph "Sleigh ID Components"
        Proc["Processor<br/>'x86'"]
        End["Endianness<br/>'LE'"]
        Size["Size<br/>'64'"]
        Flavor["Flavor<br/>'default'"]
        Compiler["Compiler<br/>'gcc'"]
    end
    
    SleighID["Sleigh ID<br/>'x86:LE:64:default:gcc'"]
    
    Arch --> Map
    CPU --> Mapper
    Bits --> Mapper
    BE --> Mapper
    RClass --> Compiler
    
    Map --> Mapper
    
    Mapper --> Proc
    Mapper --> End
    Mapper --> Size
    Mapper --> Flavor
    Mapper --> Compiler
    
    Proc --> SleighID
    End --> SleighID
    Size --> SleighID
    Flavor --> SleighID
    Compiler --> SleighID
```

**Diagram: Architecture Mapping Flow**

The `arch_map` registry at [src/ArchMap.cpp:83-178]() contains `ArchMapper` objects for each supported radare2 architecture. Each mapper defines:

- **Base architecture**: Function or constant returning processor name
- **Flavor mapping**: Custom logic for architecture variants
- **Bit size**: Function or constant for address space size
- **Endianness**: Function or constant for byte order
- **Opcode sizing**: Minimum and maximum instruction sizes

### Dynamic Mapping Logic

Some architectures require dynamic flavor selection based on configuration:

```
x86 architecture mapper (lines 84-89):
- Bits == 16 → flavor "Real Mode"
- Otherwise → flavor "default"

ARM architecture mapper (lines 146-157):
- Bits == 64 → processor "AARCH64", flavor "v8A"
- Otherwise → processor "ARM", flavor "v7"

M68K architecture mapper (lines 116-133):
- cpu == "68020" → flavor "MC68020"
- cpu == "68030" → flavor "MC68030"
- cpu == "68060" → flavor "Coldfire"
- Otherwise → flavor "default"
```

The `SleighIdFromCore()` function at [src/ArchMap.cpp:202-231]() orchestrates the mapping:
1. Checks if `asm.arch` is "r2ghidra" (Sleigh-specific plugin mode)
2. If so, uses `SleighIdFromSleighAsmConfig()` for direct Sleigh ID specification
3. Otherwise, looks up in `arch_map` and calls the mapper's `Map()` method
4. Returns full colon-separated Sleigh ID string

Sources: [src/ArchMap.cpp:83-178](), [src/ArchMap.cpp:202-231](), [src/ArchMap.cpp:259-282]()

## SLEIGHHOME Directory Structure

The SLEIGHHOME directory contains all Sleigh processor specifications. The `getSleighHome()` function at [src/SleighAsm.cpp:409-467]() locates this directory through multiple fallback paths:

**Search Order:**
1. `r2ghidra.sleighhome` configuration variable
2. `SLEIGHHOME` environment variable
3. `~/.local/share/radare2/plugins/r2ghidra_sleigh/` (user installation)
4. `/usr/lib/radare2/<version>/r2ghidra_sleigh/` (system installation)
5. Build-time configured `R2GHIDRA_SLEIGHHOME_DEFAULT` path

### Directory Scanning

The `scanSleigh()` function at [src/SleighAsm.cpp:288-333]() recursively scans for processor specifications:

```mermaid
graph TB
    Root["SLEIGHHOME<br/>Root directory"]
    
    Ghidra["Ghidra/<br/>Optional prefix"]
    Proc["Processors/<br/>Processor families"]
    
    X86["x86/<br/>Processor directory"]
    ARM["ARM/<br/>Processor directory"]
    MIPS["MIPS/<br/>Processor directory"]
    
    X86Data["data/"]
    X86Lang["languages/"]
    
    X86Spec["x86.ldefs<br/>x86.pspec<br/>x86.cspec<br/>x86.sla"]
    
    Root --> Ghidra
    Ghidra --> Proc
    
    Proc --> X86
    Proc --> ARM
    Proc --> MIPS
    
    X86 --> X86Data
    X86Data --> X86Lang
    X86Lang --> X86Spec
```

**Diagram: SLEIGHHOME Directory Hierarchy**

The scanner builds a `FileManage` object (stored in `specpaths`) that tracks all directories containing .ldefs files. This accommodates both Ghidra's official directory structure and flattened layouts where all specs are in a single directory.

Sources: [src/SleighAsm.cpp:288-333](), [src/SleighAsm.cpp:409-467]()

## Initialization Process

Sleigh initialization occurs in multiple stages depending on the component being initialized.

### SleighAsm Initialization

The `SleighAsm::init()` method at [src/SleighAsm.cpp:11-29]() initializes the analysis/disassembly engine:

```mermaid
sequenceDiagram
    participant Caller
    participant SleighAsm
    participant Scanner as "scanSleigh"
    participant Collector as "collectSpecfiles"
    participant Resolver as "resolveArch"
    participant Builder as "buildSpecfile"
    participant Trans as "Sleigh Translator"
    
    Caller->>SleighAsm: init(cpu, bits, be, io, cfg)
    
    alt First initialization
        SleighAsm->>Scanner: scanSleigh(SLEIGHHOME)
        Scanner-->>SleighAsm: specpaths populated
        SleighAsm->>Collector: collectSpecfiles()
        Collector-->>SleighAsm: description vector
    end
    
    SleighAsm->>SleighAsm: Compute Sleigh ID
    
    alt Sleigh ID changed
        SleighAsm->>SleighAsm: initInner(io, sleigh_id)
        SleighAsm->>Resolver: resolveArch(sleigh_id)
        Resolver-->>SleighAsm: languageindex
        SleighAsm->>Builder: buildSpecfile(docstorage)
        Builder-->>SleighAsm: Specs loaded
        SleighAsm->>Trans: trans.initialize(docstorage)
        Trans-->>SleighAsm: Translator ready
        SleighAsm->>SleighAsm: parseProcConfig()
        SleighAsm->>SleighAsm: parseCompConfig()
        SleighAsm->>SleighAsm: initRegMapping()
    end
```

**Diagram: SleighAsm Initialization Sequence**

Key steps in `initInner()` at [src/SleighAsm.cpp:31-58]():
1. Create `AsmLoadImage` for binary access
2. Create `DocumentStorage` for XML specs
3. Resolve architecture index with `resolveArch()` at [src/SleighAsm.cpp:265-282]()
4. Build specification files with `buildSpecfile()` at [src/SleighAsm.cpp:200-258]()
5. Initialize Sleigh translator with loaded specs
6. Parse processor config for registers and PC
7. Parse compiler config for stack pointer and calling conventions
8. Query architecture info (min/max opcode size, alignment)
9. Initialize register name mapping for r2 compatibility

Sources: [src/SleighAsm.cpp:11-58](), [src/SleighAsm.cpp:200-258](), [src/SleighAsm.cpp:265-282]()

### R2Architecture Initialization

The decompiler uses `R2Architecture` (derived from `SleighArchitecture`) which follows a different initialization path:

```mermaid
sequenceDiagram
    participant Core as "RCore"
    participant R2Arch as "R2Architecture"
    participant SleighArch as "SleighArchitecture"
    participant Trans as "Translator"
    participant DB as "Database"
    
    Core->>R2Arch: new R2Architecture(core, sleigh_id)
    R2Arch->>SleighArch: SleighArchitecture(filename, sleigh_id)
    SleighArch->>SleighArch: collectSpecFiles()
    
    Note over R2Arch: buildTranslator()
    R2Arch->>SleighArch: buildTranslator(store)
    SleighArch-->>R2Arch: Translate object
    R2Arch->>R2Arch: loadRegisters(translate)
    
    Note over R2Arch: buildLoader()
    R2Arch->>R2Arch: new R2LoadImage(core)
    
    Note over R2Arch: buildDatabase()
    R2Arch->>DB: new Database(this)
    R2Arch->>DB: attachScope(R2Scope)
    
    Note over R2Arch: buildTypegrp()
    R2Arch->>R2Arch: new R2TypeFactory(this)
    
    Note over R2Arch: buildCoreTypes()
    R2Arch->>R2Arch: setCoreType(...)
    
    Note over R2Arch: buildCommentDB()
    R2Arch->>R2Arch: new R2CommentDatabase(this)
```

**Diagram: R2Architecture Initialization Sequence**

The `R2Architecture` constructor at [src/R2Architecture.cpp:40-47]() calls `SleighIdFromCore()` to determine the Sleigh ID, then invokes the base `SleighArchitecture` constructor. The base class handles most Sleigh initialization, with r2-specific overrides for:

- `buildTranslator()` [src/R2Architecture.cpp:89-93](): Loads registers after translator creation
- `buildLoader()` [src/R2Architecture.cpp:124-128](): Uses R2LoadImage for binary access
- `buildDatabase()` [src/R2Architecture.cpp:130-135](): Uses R2Scope for symbol management
- `buildTypegrp()` [src/R2Architecture.cpp:176-179](): Uses R2TypeFactory for type system

Sources: [src/R2Architecture.cpp:40-93](), [src/R2Architecture.cpp:124-135](), [src/R2Architecture.cpp:176-179]()

## Supported Architectures

r2ghidra supports a wide range of architectures through Sleigh specifications. The following table summarizes support defined in the `arch_map` at [src/ArchMap.cpp:83-178]():

| asm.arch | Sleigh Processor | Variants | Bits | Endian | Min/Max Op |
|----------|------------------|----------|------|--------|------------|
| `x86` | x86 | Real Mode / default | 16/32/64 | LE | 1-16 |
| `arm` | ARM / AARCH64 | v7 / v8A | 32/64 | LE/BE | 2-4 |
| `mips` | MIPS | default | 32/64 | LE/BE | 4-4 |
| `ppc` | PowerPC | default | 32/64 | LE/BE | - |
| `riscv` | RISCV | default | 32/64 | LE | - |
| `sparc` | sparc | default | 32/64 | BE | - |
| `m68k` | 68000 | MC68020/30, Coldfire | 32 | BE | - |
| `avr` | avr8 / avr32a | default | 16/32 | LE | - |
| `msp430` | TI_MSP430 | default | 16 | LE | - |
| `6502` | 6502 | default | 16 | LE | - |
| `65c02` | 65c02 | default | 16 | LE | - |
| `8051` | 8051 | default | 16 | BE | - |
| `z80` | z80 | default | 8 | LE | - |
| `dalvik` | Dalvik | default | 32 | LE | 2-10 |
| `java` | JVM | default | varies | BE | - |
| `sh` | SuperH4 | default | 32 | LE/BE | - |
| `v850` | V850 | default | 32 | LE | 2-6 |
| `tricore` | tricore | tc29x/172x/176x | 32 | BE | - |
| `hexagon` | hexagon | default | 32 | LE | - |
| `xtensa` | Xtensa | default | 32 | LE | - |
| `hppa` | pa-risc | default | 32/64 | BE | - |
| `6805` | 6805 | default | 16 | LE | - |
| `cr16` | CR16C | default | 16 | LE | - |
| `mcs96` | MCS96 | default | 16 | LE | - |
| `m8c` | M8C | default | 16 | LE | - |
| `pic24` | PIC-24F | default | 24 | LE | - |
| `stm8` | STM8 | default | 16 | BE | - |
| `toy` | Toy | default | varies | - | - |
| `wasm` | wasm | default | 32 | - | - |

### Compiler Variants

The compiler variant is automatically detected from the binary format through `CompilerFromCore()` at [src/ArchMap.cpp:186-200]():

- **ELF binaries** → gcc compiler
- **PE binaries** → windows compiler
- **Mach-O binaries** → clang compiler

This affects calling convention selection and type sizes in the decompiler.

Sources: [src/ArchMap.cpp:83-178](), [src/ArchMap.cpp:186-200]()

## Register Mapping

Sleigh register names don't always match radare2 conventions. The `initRegMapping()` function at [src/SleighAsm.cpp:516-533]() creates a lowercase mapping from Sleigh register names to r2-compatible names, handling duplicates by appending "_dup" suffixes.

```mermaid
graph LR
    subgraph "Sleigh Translator"
        SleighRegs["getAllRegisters()<br/>VarnodeData map"]
    end
    
    subgraph "Register Mapping"
        RegMap["reg_mapping<br/>unordered_map"]
    end
    
    subgraph "r2 Register Names"
        R2Regs["Lowercase names<br/>Duplicate handling"]
    end
    
    SleighRegs --> RegMap
    RegMap --> R2Regs
    
    Example1["RAX → rax"]
    Example2["EAX → eax"]
    Example3["AX → ax"]
    Example4["unique_0x1000 → unique_0x1000_dup"]
    
    RegMap --> Example1
    RegMap --> Example2
    RegMap --> Example3
    RegMap --> Example4
```

**Diagram: Register Name Mapping**

The mapping is used extensively in:
- Assembly output formatting in `AssemblySlg::dump()` at [src/SleighAsm.cpp:594-613]()
- P-code operand construction in `PcodeSlg::parse_vardata()` at [src/SleighAsm.cpp:615-638]()
- ESIL generation in `sleigh_esil()` at [src/anal_ghidra.cpp:898-1497]()
- Analysis type detection functions throughout [src/anal_ghidra.cpp]()

The `getRegs()` function at [src/SleighAsm.cpp:535-557]() generates a complete register profile for radare2, computing proper offsets that account for overlapping registers.

Sources: [src/SleighAsm.cpp:516-557](), [src/SleighAsm.cpp:594-638](), [src/anal_ghidra.cpp:788-872]()

## P-code Generation

The Sleigh translator generates P-code operations from machine instructions. The `genOpcode()` method at [src/SleighAsm.cpp:502-514]() invokes `trans.oneInstruction()` to produce a `PcodeSlg` object containing the P-code sequence.

```mermaid
graph TB
    Instruction["Machine Instruction<br/>x86: 'add eax, 5'"]
    
    Trans["Sleigh Translator<br/>trans.oneInstruction()"]
    
    PcodeSeq["P-code Sequence"]
    
    Op1["Output: (register, EAX, 4)"]
    Op2["Input0: (register, EAX, 4)"]
    Op3["Input1: (const, 5, 4)"]
    Op4["Type: CPUI_INT_ADD"]
    
    Instruction --> Trans
    Trans --> PcodeSeq
    
    PcodeSeq --> Op1
    PcodeSeq --> Op2
    PcodeSeq --> Op3
    PcodeSeq --> Op4
```

**Diagram: P-code Generation Flow**

P-code operands are classified by address space in `parse_vardata()` at [src/SleighAsm.cpp:615-638]():

| Address Space | PcodeOperand Type | Description |
|---------------|-------------------|-------------|
| `register` | `REGISTER` | Named processor register |
| `unique` | `UNIQUE` | Temporary variable within instruction |
| `ram`/`DATA`/`code` | `RAM` | Memory location |
| `const` | `CONSTANT` | Immediate constant value |

The analysis plugin uses P-code to determine instruction types (MOV, LOAD, STORE, ADD, etc.) through functions like `anal_type_MOV()`, `anal_type_LOAD()`, etc. at [src/anal_ghidra.cpp:185-872]().

Sources: [src/SleighAsm.cpp:502-514](), [src/SleighAsm.cpp:615-638](), [src/anal_ghidra.cpp:185-872]()

## Instruction Analysis

The `sleigh_op()` function in the analysis plugin uses Sleigh-generated P-code for comprehensive instruction analysis:

```mermaid
graph TB
    AnalOp["RAnalOp<br/>Analysis result"]
    
    SleighAsm["SleighAsm<br/>Generate P-code"]
    
    TypeAnalysis["Type Analysis"]
    
    XCHG["anal_type_XCHG"]
    SINGLE["anal_type_SINGLE"]
    XSWI["anal_type_XSWI"]
    XCMP["anal_type_XCMP"]
    XPUSH["anal_type_XPUSH"]
    POP["anal_type_POP"]
    STORE["anal_type_STORE"]
    LOAD["anal_type_LOAD"]
    XXX["anal_type_XXX<br/>ADD/SUB/MUL/etc"]
    MOV["anal_type_MOV"]
    
    AnalOp --> SleighAsm
    SleighAsm --> TypeAnalysis
    
    TypeAnalysis --> XCHG
    TypeAnalysis --> SINGLE
    TypeAnalysis --> XSWI
    TypeAnalysis --> XCMP
    TypeAnalysis --> XPUSH
    TypeAnalysis --> POP
    TypeAnalysis --> STORE
    TypeAnalysis --> LOAD
    TypeAnalysis --> XXX
    TypeAnalysis --> MOV
```

**Diagram: Instruction Type Analysis Flow**

Each analysis function examines P-code patterns to classify instructions:

- **anal_type_MOV** [src/anal_ghidra.cpp:185-240](): COPY operations to registers/memory
- **anal_type_LOAD** [src/anal_ghidra.cpp:242-290](): Memory reads (LOAD/COPY from RAM)
- **anal_type_STORE** [src/anal_ghidra.cpp:292-357](): Memory writes (STORE to RAM)
- **anal_type_XPUSH** [src/anal_ghidra.cpp:382-432](): Stack push operations
- **anal_type_POP** [src/anal_ghidra.cpp:434-497](): Stack pop operations
- **anal_type_XCMP** [src/anal_ghidra.cpp:499-563](): Compare operations (SUB+EQUAL pattern)
- **anal_type_XXX** [src/anal_ghidra.cpp:565-644](): Arithmetic/logical operations
- **anal_type_NOR** [src/anal_ghidra.cpp:646-696](): Bitwise NOR (OR+NEGATE pattern)
- **anal_type_NOT** [src/anal_ghidra.cpp:698-734](): Bitwise NOT (NEGATE)
- **anal_type_XCHG** [src/anal_ghidra.cpp:736-769](): Exchange (three COPY pattern)
- **anal_type_SINGLE** [src/anal_ghidra.cpp:771-786](): Single-operation types (CAST, NEW, ABS)
- **anal_type_XSWI** [src/anal_ghidra.cpp:359-380](): Software interrupts (CALLOTHER)

The `anal_type()` function at [src/anal_ghidra.cpp:788-872]() orchestrates these checks in priority order, building register sets from the assembly operands and tracking unique variable definitions across P-code operations.

Sources: [src/anal_ghidra.cpp:185-872]()

## Architecture Information Queries

The `archinfo()` function at [src/anal_ghidra.cpp:77-130]() provides architecture-specific properties:

```c
R_ARCH_INFO_MINOP_SIZE → sanal->minopsz  // Minimum instruction size
R_ARCH_INFO_MAXOP_SIZE → sanal->maxopsz  // Maximum instruction size
R_ARCH_INFO_CODE_ALIGN → sanal->alignment // Instruction alignment
R_ARCH_INFO_DATA_ALIGN → sanal->alignment // Data alignment
```

These values are computed during SleighAsm initialization:
- `alignment` from `trans.getAlignment()` at [src/SleighAsm.cpp:42]()
- `minopsz` and `maxopsz` from the architecture's Sleigh specification via `ai()` function at [src/ArchMap.cpp:233-257]() or from static values in `arch_map`

Sources: [src/anal_ghidra.cpp:77-130](), [src/SleighAsm.cpp:31-58](), [src/ArchMap.cpp:233-257]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/R2Architecture.cpp](src/R2Architecture.cpp)
- [src/R2Architecture.h](src/R2Architecture.h)
- [src/SleighAsm.cpp](src/SleighAsm.cpp)
- [src/anal_ghidra.cpp](src/anal_ghidra.cpp)
- [src/core_ghidra.cpp](src/core_ghidra.cpp)

</details>



This section provides technical documentation of the major C++ components that implement r2ghidra's core functionality. These components form the bridge between radare2's plugin system and Ghidra's native decompiler engine, handling architecture abstraction, symbol translation, type system conversion, and code generation.

For command-level usage and user-facing features, see [User Guide](#3). For high-level system architecture and design patterns, see [Architecture and Design](#4). For detailed documentation of individual components, see subsections [5.1](#5.1) through [5.6](#5.6).

---

## Component Overview

The core of r2ghidra consists of six major component categories that work together to enable decompilation:

**Component Architecture Diagram**

```mermaid
graph TB
    subgraph "Plugin Registration Layer"
        CorePluginC["core_ghidra_plugin.c<br/>RCorePlugin"]
        AnalPluginC["anal_ghidra_plugin.c<br/>RAnalPlugin"]
    end
    
    subgraph "Command & Analysis Dispatchers"
        CoreGhidra["core_ghidra.cpp<br/>r2ghidra_core_cmd()<br/>DecompileCmd()"]
        AnalGhidra["anal_ghidra.cpp<br/>sleigh_op()<br/>anal_type()"]
    end
    
    subgraph "Architecture & Translation Bridge"
        R2Arch["R2Architecture<br/>SleighArchitecture"]
        SleighAsm["SleighAsm<br/>Sleigh translator"]
        ArchMap["ArchMap<br/>SleighIdFromCore()"]
    end
    
    subgraph "Data Translation Components"
        R2Scope["R2Scope<br/>Symbol database"]
        R2TypeFactory["R2TypeFactory<br/>Type system"]
        R2LoadImage["R2LoadImage<br/>Binary loader"]
        R2PrintC["R2PrintC<br/>Code formatter"]
        R2CommentDB["R2CommentDatabase<br/>Comment storage"]
    end
    
    subgraph "Ghidra Native Libraries"
        LibDecomp["libdecomp_static.a<br/>Decompiler engine"]
        SlghStatic["slgh_static.a<br/>Sleigh processor"]
    end
    
    CorePluginC --> CoreGhidra
    AnalPluginC --> AnalGhidra
    
    CoreGhidra --> R2Arch
    AnalGhidra --> SleighAsm
    
    R2Arch --> R2Scope
    R2Arch --> R2TypeFactory
    R2Arch --> R2LoadImage
    R2Arch --> R2PrintC
    R2Arch --> R2CommentDB
    R2Arch --> ArchMap
    
    SleighAsm --> ArchMap
    
    R2Arch --> LibDecomp
    SleighAsm --> SlghStatic
```

Sources: [src/core_ghidra.cpp:1-780](), [src/anal_ghidra.cpp:1-100](), [src/R2Architecture.cpp:1-184](), [src/SleighAsm.cpp:1-100]()

| Component | Primary File | Purpose |
|-----------|--------------|---------|
| **Core Plugin** | `core_ghidra.cpp` | Command dispatcher, decompilation orchestration, output formatting |
| **Analysis Plugin** | `anal_ghidra.cpp` | Instruction analysis, P-code generation, ESIL translation, register profiles |
| **R2Architecture** | `R2Architecture.cpp` | Bridges radare2 and Ghidra architecture models, manages decompiler context |
| **R2Scope** | `R2Scope.cpp` | Translates radare2 symbol database to Ghidra scope/symbol system |
| **R2TypeFactory** | `R2TypeFactory.cpp` | Converts radare2 SDB types to Ghidra Datatype objects |
| **ArchMap** | `ArchMap.cpp` | Maps radare2 architecture identifiers to Sleigh processor IDs |

---

## Plugin Registration and Lifecycle

The plugin system provides the entry points that integrate r2ghidra into radare2's core and analysis frameworks.

**Plugin Lifecycle Flow**

```mermaid
sequenceDiagram
    participant R2Core as radare2 Core
    participant Init as r2ghidra_core_init()
    participant CoreCmd as r2ghidra_core_cmd()
    participant AnalReg as RAnalPlugin
    participant Decompile as Decompile()
    participant Arch as R2Architecture
    
    R2Core->>Init: Plugin load
    Init->>Init: startDecompilerLibrary()
    Init->>AnalReg: r_arch_plugin_add()
    Init->>Init: ConfigVar registration
    Init->>Init: SetInitialSleighHome()
    Init-->>R2Core: Initialization complete
    
    R2Core->>CoreCmd: pdg command
    CoreCmd->>CoreCmd: DecompilerLock acquire
    CoreCmd->>Decompile: Decompile(core, addr, mode)
    Decompile->>Arch: R2Architecture(core, sleigh_id)
    Arch->>Arch: init(DocumentStorage)
    Decompile->>Arch: arch.allacts.perform(*func)
    Arch-->>Decompile: Decompiled function
    Decompile-->>CoreCmd: RCodeMeta
    CoreCmd-->>R2Core: Formatted output
```

Sources: [src/core_ghidra.cpp:724-765](), [src/core_ghidra.cpp:687-704]()

### Key Functions

**`r2ghidra_core_init()`** [src/core_ghidra.cpp:724-765]()
- Entry point called when plugin loads
- Calls `startDecompilerLibrary()` to initialize Ghidra libraries
- Registers `r_arch_plugin_ghidra` with radare2's analysis engine
- Creates configuration variables (`ConfigVar` instances) for all r2ghidra settings
- Sets initial `SLEIGHHOME` path by calling `SetInitialSleighHome()`

**`r2ghidra_core_cmd()`** [src/core_ghidra.cpp:687-704]()
- Command dispatcher for all `pdg*` commands
- Routes input to `_cmd()` which handles timeout logic
- Calls `runcmd()` to process specific command variants
- Acquires `DecompilerLock` (recursive mutex) to ensure thread safety

**`r2ghidra_core_fini()`** [src/core_ghidra.cpp:768-779]()
- Cleanup function called when plugin unloads
- Calls `shutdownDecompilerLibrary()` to free Ghidra resources

Sources: [src/core_ghidra.cpp:687-779]()

---

## Configuration System

r2ghidra uses a centralized configuration system implemented via the `ConfigVar` class.

**Configuration Variable Architecture**

```mermaid
graph LR
    subgraph "ConfigVar System"
        CVClass["ConfigVar class<br/>name, defval, desc, callback"]
        CVStatic["Static instances<br/>cfg_var_sleighhome<br/>cfg_var_sleighid<br/>cfg_var_verbose<br/>etc."]
        VarsAll["ConfigVar::vars_all<br/>std::vector"]
    end
    
    subgraph "radare2 RConfig"
        RConfig["RConfig *cfg"]
        RConfigNode["RConfigNode instances"]
    end
    
    CVStatic --> VarsAll
    CVClass --> CVStatic
    
    VarsAll --> RConfig
    RConfig --> RConfigNode
    
    RConfigNode -.callback.-> CVClass
```

Sources: [src/core_ghidra.cpp:34-80]()

### Configuration Variables

The `ConfigVar` class [src/core_ghidra.cpp:34-56]() wraps radare2's `RConfig` system:

| Variable | Type | Default | Purpose |
|----------|------|---------|---------|
| `r2ghidra.sleighhome` | string | "" | Path to Sleigh processor definitions (SLEIGHHOME) |
| `r2ghidra.lang` | string | "" | Override auto-detected Sleigh ID (e.g., "x86:LE:32:default") |
| `r2ghidra.vars` | bool | false | Honor r2 variable analysis (may cause instability) |
| `r2ghidra.cmt.cpp` | bool | true | Use C++ style comments (`//`) vs C style (`/* */`) |
| `r2ghidra.cmt.indent` | int | 4 | Comment indentation spaces |
| `r2ghidra.indent` | int | 4 | Code indentation increment |
| `r2ghidra.linelen` | int | 120 | Maximum line length |
| `r2ghidra.maximplref` | int | 2 | Max implicit references before creating explicit variable |
| `r2ghidra.rawptr` | bool | true | Show unknown globals as raw addresses |
| `r2ghidra.verbose` | bool | false | Show verbose warnings during decompilation |
| `r2ghidra.casts` | bool | false | Display explicit type casts |
| `r2ghidra.fixups` | bool | false | Apply P-code fixup preprocessing |
| `r2ghidra.roprop` | int | 0 | Read-only constant propagation level (0-4) |
| `r2ghidra.timeout` | int | 0 | Decompilation timeout in milliseconds (Unix only) |

**Special Configuration: SleighHomeConfig**

The `r2ghidra.sleighhome` variable has a callback function `SleighHomeConfig()` [src/core_ghidra.cpp:706-715]() that:
1. Acquires the decompiler mutex
2. Calls `SleighArchitecture::shutdown()` to clear cached state
3. Resets `SleighArchitecture::specpaths` to empty
4. Scans the new directory for Sleigh specifications via `scanForSleighDirectories()`

Sources: [src/core_ghidra.cpp:34-80](), [src/core_ghidra.cpp:706-715]()

---

## Decompilation Orchestration

The core decompilation process is coordinated by functions in `core_ghidra.cpp`.

**Decompilation Call Flow**

```mermaid
graph TB
    Cmd["DecompileCmd()<br/>mode selection"]
    Lock["DecompilerLock<br/>mutex acquisition"]
    Decompile["Decompile()<br/>main logic"]
    
    ArchInit["R2Architecture arch(core)<br/>create architecture"]
    DocStore["DocumentStorage store<br/>create document storage"]
    ArchInitCall["arch.init(store)<br/>initialize decompiler"]
    GetFunc["arch.symboltab->getGlobalScope()<br/>->findFunction(addr)"]
    
    SetPrint["arch.print->setOutputStream()<br/>configure output"]
    SetLang["arch.setPrintLanguage()<br/>r2-c-language"]
    ApplyConfig["ApplyPrintCConfig()<br/>apply r2ghidra.* settings"]
    
    Action["arch.allacts.getCurrent()"]
    Fixups["PcodeFixupPreprocessor<br/>if cfg_var_fixups"]
    Reset["action->reset(*func)"]
    Perform["action->perform(*func)<br/>run decompiler"]
    
    FormatXML["mode == XML:<br/>XmlEncode"]
    FormatCode["mode == DEFAULT:<br/>ParseCodeXML()"]
    FormatJSON["mode == JSON:<br/>r_codemeta_print_json()"]
    
    Cmd --> Lock
    Lock --> Decompile
    Decompile --> ArchInit
    ArchInit --> DocStore
    DocStore --> ArchInitCall
    ArchInitCall --> GetFunc
    GetFunc --> SetPrint
    SetPrint --> SetLang
    SetLang --> ApplyConfig
    ApplyConfig --> Action
    Action --> Fixups
    Fixups --> Reset
    Reset --> Perform
    Perform --> FormatXML
    Perform --> FormatCode
    Perform --> FormatJSON
```

Sources: [src/core_ghidra.cpp:162-261](), [src/core_ghidra.cpp:283-401]()

### Key Decompilation Functions

**`Decompile(RCore *core, ut64 addr, DecompileMode mode, ...)`** [src/core_ghidra.cpp:162-261]()

This is the central decompilation function. Its workflow:

1. **Function Resolution** [src/core_ghidra.cpp:163-166]()
   - Calls `r_anal_get_fcn_in()` to get `RAnalFunction` at address
   - Throws `LowlevelError` if no function exists

2. **Architecture Setup** [src/core_ghidra.cpp:167-172]()
   - Creates `R2Architecture` instance with `cfg_var_sleighid`
   - Creates `DocumentStorage` for XML spec files
   - Sets configuration: `max_implied_ref`, `readonlypropagate`, `rawptr`
   - Calls `arch.init(store)` to initialize decompiler

3. **Function Lookup** [src/core_ghidra.cpp:174-184]()
   - Gets `Address` object for function in default code space
   - Queries `arch.symboltab->getGlobalScope()->findFunction(faddr)`
   - Configures output stream and print language ("r2-c-language")
   - Applies `PrintC` configuration via `ApplyPrintCConfig()`

4. **P-code Fixups** [src/core_ghidra.cpp:188-190]()
   - If `cfg_var_fixups` enabled, calls `PcodeFixupPreprocessor::fixupSharedReturnJumpToRelocs()`

5. **Decompilation Execution** [src/core_ghidra.cpp:192-204]()
   - Gets current action via `arch.allacts.getCurrent()`
   - Calls `arch.getCore()->sleepBegin()` to handle console interrupts
   - Resets and performs action: `action->reset(*func)`, `action->perform(*func)`
   - Calls `arch.getCore()->sleepEnd()` after completion
   - Wrapped in try-catch for `LowlevelError` exceptions

6. **Output Formatting** [src/core_ghidra.cpp:213-260]()
   - Enables markup for XML/JSON/OFFSET/DISASM modes
   - XML mode: wraps in `<result><function>...</function><code>...</code></result>`
   - Non-XML modes: calls `arch.print->docFunction(func)` then `ParseCodeXML()` to create `RCodeMeta`

**`DecompileCmd(RCore *core, DecompileMode mode)`** [src/core_ghidra.cpp:283-401]()

Wrapper that calls `Decompile()` and formats output:
- `DEFAULT`: calls `r_codemeta_print(code, nullptr)`
- `OFFSET`: calls `r_codemeta_print(code, offsets)` with line offset mapping
- `DISASM`: calls `r_codemeta_print_disasm(code, offsets, anal)` for side-by-side view
- `STATEMENTS`: calls `r_codemeta_print_comment_cmds(code)` for r2 command output
- `JSON`: calls `r_codemeta_print_json(code)`
- `XML`/`DEBUG_XML`: outputs raw XML string

Sources: [src/core_ghidra.cpp:162-401]()

---

## Thread Safety

r2ghidra implements thread safety using a global recursive mutex.

**Thread Synchronization**

```mermaid
graph TB
    GlobalMutex["static std::recursive_mutex<br/>decompiler_mutex"]
    
    LockClass["DecompilerLock class<br/>RAII wrapper"]
    
    Init["r2ghidra_core_init()"]
    Fini["r2ghidra_core_fini()"]
    Cmd["DecompileCmd()"]
    List["ListSleighLangs()"]
    Print["PrintAutoSleighLang()"]
    Config["SleighHomeConfig()"]
    
    GlobalMutex --> LockClass
    
    LockClass --> Cmd
    LockClass --> List
    LockClass --> Print
    
    Init -.lock_guard.-> GlobalMutex
    Fini -.lock_guard.-> GlobalMutex
    Config -.lock_guard.-> GlobalMutex
```

Sources: [src/core_ghidra.cpp:82-105]()

**`DecompilerLock` Class** [src/core_ghidra.cpp:84-105]()

RAII-style mutex lock that:
- Attempts `decompiler_mutex.try_lock()` on construction
- If lock is held, calls `r_cons_sleep_begin()` to notify radare2 console
- Blocks on `decompiler_mutex.lock()` until available
- Calls `r_cons_sleep_end()` after acquiring lock
- Automatically releases mutex in destructor

This prevents concurrent decompilation operations that could corrupt Ghidra's internal state.

Sources: [src/core_ghidra.cpp:82-105]()

---

## Analysis Plugin Architecture

The analysis plugin in `anal_ghidra.cpp` provides instruction-level analysis using Sleigh.

**Analysis Plugin Call Flow**

```mermaid
graph TB
    Plugin["r_arch_plugin_ghidra<br/>RArchPlugin"]
    
    Info["archinfo()<br/>query min/max op sizes"]
    
    SanalInit["slid_arch()<br/>initialize SleighAsm"]
    GetSleighId["slid()<br/>map r2 arch to Sleigh ID"]
    InitSleigh["sanal->init()<br/>load Sleigh specs"]
    
    Op["sleigh_op()<br/>analyze instruction"]
    Disasm["sanal->disassemble()<br/>get mnemonic"]
    GenPcode["sanal->genOpcode()<br/>generate P-code"]
    AnalType["anal_type()<br/>classify operation"]
    
    TypeFuncs["anal_type_MOV()<br/>anal_type_LOAD()<br/>anal_type_STORE()<br/>anal_type_XCMP()<br/>etc."]
    
    Plugin --> Info
    Plugin --> Op
    
    Info --> SanalInit
    Op --> SanalInit
    
    SanalInit --> GetSleighId
    GetSleighId --> InitSleigh
    
    Op --> Disasm
    Op --> GenPcode
    Op --> AnalType
    
    AnalType --> TypeFuncs
```

Sources: [src/anal_ghidra.cpp:1-100](), [src/anal_ghidra.cpp:788-872]()

### Global State

**`static SleighAsm *sanal`** [src/anal_ghidra.cpp:28]()
- Global pointer to `SleighAsm` instance
- Initialized lazily in `slid_arch()` function
- Shared across all analysis operations
- Contains Sleigh translator, register mappings, and configuration

### Key Analysis Functions

**`archinfo(RArchSession *as, ut32 query)`** [src/anal_ghidra.cpp:77-104]()
- Returns architecture information (min/max opcode size, alignment)
- Initializes `sanal` if needed via `slid_arch()`
- Queries: `R_ARCH_INFO_MAXOP_SIZE`, `R_ARCH_INFO_MINOP_SIZE`, `R_ARCH_INFO_CODE_ALIGN`

**`slid_arch(RAnal *anal)`** [src/anal_ghidra.cpp:50-73]()
- Gets CPU, bits, and endianness from `RAnalConfig`
- Calls `slid()` to map radare2 arch string to Sleigh ID
- Creates `SleighAsm` instance if not initialized
- Calls `sanal->init(cpu, bits, be, io, cfg)` to load Sleigh specifications

**`anal_type(RAnal *anal, RAnalOp *anal_op, PcodeSlg &pcode_slg, AssemblySlg &assem)`** [src/anal_ghidra.cpp:788-872]()

Classifies instruction type by analyzing P-code operations:
1. Parses assembly operands to build register set
2. Creates map of unique variable definitions (`midvar_op`)
3. Calls classification functions in priority order:
   - `anal_type_XCHG()` - register exchange
   - `anal_type_SINGLE()` - cast, new, abs
   - `anal_type_XSWI()` - software interrupt
   - `anal_type_XCMP()` - compare operations
   - `anal_type_NOR()` - bitwise NOR
   - `anal_type_XPUSH()` - push (upush/rpush)
   - `anal_type_POP()` - pop from stack
   - `anal_type_STORE()` - memory store
   - `anal_type_LOAD()` - memory load
   - `anal_type_XXX()` - arithmetic/logic (add, sub, mul, div, and, or, xor, shl, shr)
   - `anal_type_NOT()` - bitwise NOT
   - `anal_type_MOV()` - move/copy

Each classification function examines the P-code sequence to identify patterns and set `anal_op->type` accordingly.

Sources: [src/anal_ghidra.cpp:50-104](), [src/anal_ghidra.cpp:788-872]()

---

## R2Architecture Bridge

The `R2Architecture` class extends Ghidra's `SleighArchitecture` to integrate with radare2.

**R2Architecture Component Integration**

```mermaid
graph TB
    R2Arch["R2Architecture<br/>extends SleighArchitecture"]
    
    CoreMutex["RCoreMutex coreMutex<br/>thread-safe RCore access"]
    R2TF["R2TypeFactory *r2TypeFactory_<br/>type conversion"]
    Registers["std::map&lt;string, VarnodeData&gt;<br/>register cache"]
    Warnings["std::vector&lt;string&gt; warnings<br/>warning accumulator"]
    
    Build["Override build methods"]
    BuildTrans["buildTranslator()"]
    BuildLoader["buildLoader()"]
    BuildDB["buildDatabase()"]
    BuildTypes["buildTypegrp()"]
    BuildCore["buildCoreTypes()"]
    BuildComment["buildCommentDB()"]
    PostSpec["postSpecFile()"]
    BuildAction["buildAction()"]
    
    R2Arch --> CoreMutex
    R2Arch --> R2TF
    R2Arch --> Registers
    R2Arch --> Warnings
    
    R2Arch --> Build
    Build --> BuildTrans
    Build --> BuildLoader
    Build --> BuildDB
    Build --> BuildTypes
    Build --> BuildCore
    Build --> BuildComment
    Build --> PostSpec
    Build --> BuildAction
```

Sources: [src/R2Architecture.h:1-56](), [src/R2Architecture.cpp:1-184]()

### Constructor

**`R2Architecture(RCore *core, const std::string &sleigh_id)`** [src/R2Architecture.cpp:40-47]()

Calls base `SleighArchitecture` constructor with:
- Filename from `FilenameFromCore(core)` (binary path from `core->bin->file`)
- Sleigh ID from parameter or auto-detected via `SleighIdFromCore(core)`
- Output stream `&std::cout`
- Stores `core` in `RCoreMutex` wrapper

Also calls:
- `collectSpecFiles(std::cerr)` to gather Sleigh specification files
- `getLanguageDescriptions()` to load available language definitions

### Override Methods

**`buildTranslator(DocumentStorage &store)`** [src/R2Architecture.cpp:89-93]()
- Calls base `SleighArchitecture::buildTranslator(store)`
- Calls `loadRegisters(ret)` to cache register mappings
- Returns `Translate*` instance

**`buildLoader(DocumentStorage &store)`** [src/R2Architecture.cpp:124-128]()
- Locks core via `RCoreLock`
- Creates `R2LoadImage` instance: `loader = new R2LoadImage(getCore(), this)`

**`buildDatabase(DocumentStorage &store)`** [src/R2Architecture.cpp:130-135]()
- Creates `Database` instance with `this` architecture
- Creates `R2Scope` as global scope: `new R2Scope(this)`
- Attaches scope to symbol table via `symboltab->attachScope(globalscope, nullptr)`

**`buildTypegrp(DocumentStorage &store)`** [src/R2Architecture.cpp:176-179]()
- Creates `R2TypeFactory` instance: `r2TypeFactory_ = new R2TypeFactory(this)`
- Assigns to `types` member

**`buildCoreTypes(DocumentStorage &store)`** [src/R2Architecture.cpp:136-174]()
- Defines core types: `void`, `bool`, integer types (`uint8_t`-`uint64_t`, `int8_t`-`int64_t`)
- Defines floating types: `float`, `double`, `float10`, `float16`
- Defines character types: `char`, `wchar`, `char16_t`, `char32_t`
- Calls `types->cacheCoreTypes()` after registration

**`buildCommentDB(DocumentStorage &store)`** [src/R2Architecture.cpp:181-183]()
- Creates `R2CommentDatabase` instance: `commentdb = new R2CommentDatabase(this)`

**`postSpecFile()`** [src/R2Architecture.cpp:99-111]()
- Called after specification files are loaded
- Locks core and iterates through `core->anal->fcns`
- Configures noreturn functions by setting `infd->getFuncProto().setNoReturn(true)`

**`buildAction(DocumentStorage &store)`** [src/R2Architecture.cpp:113-122]()
- Parses extra decompilation rules via `parseExtraRules(store)`
- Creates universal action set via `allacts.universalAction(this)`
- Resets to defaults via `allacts.resetDefaults()`
- If `rawptr` mode enabled:
  - Clones "decompile" group to "decompile-deuglified"
  - Removes "fixateglobals" action (which creates `uRam0x12345` style variables)
  - Sets current action to "decompile-deuglified"

Sources: [src/R2Architecture.cpp:89-183]()

### Helper Methods

**`protoModelFromR2CC(const char *cc)`** [src/R2Architecture.cpp:49-59]()
- Maps radare2 calling convention name to Ghidra `ProtoModel`
- Uses `cc_map` constant: `{"cdecl" → "__cdecl", "fastcall" → "__fastcall", ...}`
- Returns `nullptr` if mapping not found

**`registerAddressFromR2Reg(const char *regname)`** [src/R2Architecture.cpp:77-87]()
- Converts radare2 register name to Ghidra `Address`
- Loads register cache if needed via `loadRegisters(translate)`
- Looks up in `registers` map (case-insensitive)
- Returns invalid `Address()` if not found

**`loadRegisters(const Translate *translate)`** [src/R2Architecture.cpp:61-75]()
- Clears `registers` map
- Calls `translate->getAllRegisters(regs)` to get all register definitions
- Populates `registers` with both original case and lowercase keys

Sources: [src/R2Architecture.cpp:49-87]()

---

## SleighAsm Translation Engine

The `SleighAsm` class wraps Ghidra's Sleigh processor translator for use by the analysis plugin.

**SleighAsm Component Structure**

```mermaid
graph TB
    SA["SleighAsm"]
    
    Members["Member Variables"]
    Loader["AsmLoadImage loader<br/>memory access"]
    Trans["Sleigh trans<br/>instruction translator"]
    Context["ContextInternal context<br/>processor context"]
    DocStore["DocumentStorage docstorage<br/>XML storage"]
    Description["vector&lt;LanguageDescription&gt;<br/>available languages"]
    
    Config["Configuration"]
    SleighID["string sleigh_id<br/>current language"]
    RegMap["unordered_map&lt;string, string&gt;<br/>reg_mapping"]
    SPName["string sp_name<br/>stack pointer"]
    PCName["string pc_name<br/>program counter"]
    ArgNames["vector&lt;string&gt; arg_names<br/>input registers"]
    RetNames["vector&lt;string&gt; ret_names<br/>return registers"]
    
    Methods["Core Methods"]
    Init["init()<br/>initialize for architecture"]
    InitInner["initInner()<br/>setup translator"]
    Disasm["disassemble()<br/>get mnemonic"]
    GenOp["genOpcode()<br/>generate P-code"]
    GetRegs["getRegs()<br/>get register profile"]
    
    SA --> Members
    Members --> Loader
    Members --> Trans
    Members --> Context
    Members --> DocStore
    Members --> Description
    
    SA --> Config
    Config --> SleighID
    Config --> RegMap
    Config --> SPName
    Config --> PCName
    Config --> ArgNames
    Config --> RetNames
    
    SA --> Methods
    Methods --> Init
    Methods --> InitInner
    Methods --> Disasm
    Methods --> GenOp
    Methods --> GetRegs
```

Sources: [src/SleighAsm.cpp:1-653]()

### Initialization

**`init(const char *cpu, int bits, bool bigendian, RIO *io, RConfig *cfg)`** [src/SleighAsm.cpp:11-29]()

Main initialization method:
1. If `description` empty (first time), calls:
   - `scanSleigh(getSleighHome(cfg))` to find Sleigh spec directory
   - `collectSpecfiles()` to load all `.ldefs` files
2. Calls `SleighIdFromSleighAsmConfig()` to determine Sleigh ID from parameters
3. If Sleigh ID changed or first initialization:
   - Calls `initInner(io, new_sleigh_id)` to setup translator

**`initInner(RIO *io, std::string sleigh_id)`** [src/SleighAsm.cpp:31-58]()

Internal initialization:
1. Creates `AsmLoadImage` wrapper around `RIO`
2. Creates `DocumentStorage` for XML documents
3. Calls `resolveArch(sleigh_id)` to find language index in `description` vector
4. Calls `buildSpecfile(docstorage)` to load processor, compiler, and `.sla` files
5. Creates `ContextInternal` and initializes `Sleigh` translator via `trans.initialize(docstorage)`
6. Parses processor config via `parseProcConfig(docstorage)` (gets `pc_name`)
7. Parses compiler config via `parseCompConfig(docstorage)` (gets `sp_name`, `arg_names`, `ret_names`)
8. Sets `alignment`, queries `minopsz`/`maxopsz` via `ai()` function
9. Clears translator cache and calls `initRegMapping()` to build register name map

Sources: [src/SleighAsm.cpp:11-58]()

### Core Operations

**`disassemble(RAnalOp *op, unsigned long long offset)`** [src/SleighAsm.cpp:469-500]()

Disassembles instruction:
1. Creates `AssemblySlg` emit object
2. Creates `Address` for offset in default code space
3. Calls `trans.printAssembly(assem, addr)` to generate mnemonic + body
4. Converts to lowercase and stores in `op->mnemonic`
5. Returns instruction length
6. Catches `BadDataError` and `UnimplError`, sets `op->mnemonic = "invalid"`, returns `alignment`

**`genOpcode(PcodeSlg &pcode_slg, Address &addr)`** [src/SleighAsm.cpp:502-514]()

Generates P-code for instruction:
1. Calls `trans.oneInstruction(pcode_slg, addr)` to translate instruction
2. Returns instruction length on success
3. Catches `BadDataError` and `UnimplError`, returns -1

**`getRegs(void)`** [src/SleighAsm.cpp:535-557]()

Returns register profile:
1. Calls `trans.getAllRegisters(reglist)` to get all register definitions
2. Calculates offsets accounting for register grouping
3. Returns `vector<R2Reg>` with name, size, and offset for each register

**`initRegMapping(void)`** [src/SleighAsm.cpp:516-533]()

Builds register name mapping:
1. Gets all registers via `trans.getAllRegisters(reglist)`
2. Converts each register name to lowercase
3. Handles name collisions by appending "_dup"
4. Populates `reg_mapping` map (original name → lowercase/unique name)

Sources: [src/SleighAsm.cpp:469-557]()

### Sleigh Home Discovery

**`getSleighHome(RConfig *cfg)`** [src/SleighAsm.cpp:409-467]()

Determines SLEIGHHOME path in priority order:
1. User-set `r2ghidra.sleighhome` config variable
2. `SLEIGHHOME` environment variable
3. XDG data directory: `~/.local/share/radare2/plugins/r2ghidra_sleigh`
4. System installation: `/usr/lib/radare2/<version>/r2ghidra_sleigh`
5. Compile-time default: `R2GHIDRA_SLEIGHHOME_DEFAULT`
6. Throws `LowlevelError("Missing r2ghidra_sleigh")` if not found

Calls `r_config_set(cfg, "r2ghidra.sleighhome", path)` when found.

Sources: [src/SleighAsm.cpp:409-467]()

---

## Summary

The core components form a cohesive system that bridges radare2 and Ghidra:

- **Plugin Layer**: `core_ghidra_plugin.c` and `anal_ghidra_plugin.c` register with radare2
- **Command Dispatcher**: `core_ghidra.cpp` orchestrates decompilation via `pdg*` commands
- **Analysis Engine**: `anal_ghidra.cpp` analyzes instructions via Sleigh P-code
- **Architecture Bridge**: `R2Architecture` adapts Ghidra's decompiler to radare2's context
- **Translation Layer**: `SleighAsm` wraps Sleigh for disassembly and P-code generation
- **Data Bridges**: `R2Scope`, `R2TypeFactory`, `R2LoadImage`, `R2PrintC`, `R2CommentDatabase` translate between r2 and Ghidra representations

Each component is documented in detail in subsections [5.1](#5.1) through [5.6](#5.6).

Sources: [src/core_ghidra.cpp:1-780](), [src/anal_ghidra.cpp:1-872](), [src/R2Architecture.cpp:1-184](), [src/R2Architecture.h:1-56](), [src/SleighAsm.cpp:1-653]()

---

# Page: Core Plugin (core_ghidra.cpp)

# Core Plugin (core_ghidra.cpp)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core_ghidra.cpp](src/core_ghidra.cpp)

</details>



The Core Plugin is the primary command interface and orchestration layer for r2ghidra. It implements the `pdg*` command family, manages configuration variables, coordinates the decompilation process, and formats output for various display modes. This component serves as the entry point for user interactions with r2ghidra's decompilation capabilities.

For information about instruction-level analysis and Sleigh integration, see [Analysis Plugin (anal_ghidra.cpp)](#5.2). For details on architecture-specific adaptation, see [Architecture Abstraction (R2Architecture)](#5.3).

## Component Overview

The core plugin implements the `RCorePlugin` interface and provides command-line access to Ghidra's decompiler through radare2's command system. It translates user commands into decompilation operations, manages configuration state, and formats decompiled output according to user preferences.

```mermaid
graph TB
    subgraph "User Interface Layer"
        User["User Input: pdg*"]
        Output["Console Output"]
    end
    
    subgraph "Command Processing"
        CmdEntry["r2ghidra_core_cmd()<br/>[core_ghidra.cpp:687-703]"]
        CmdDispatch["_cmd()<br/>[core_ghidra.cpp:629-684]"]
        RunCmd["runcmd()<br/>[core_ghidra.cpp:583-627]"]
    end
    
    subgraph "Core Operations"
        DecompCmd["DecompileCmd()<br/>[core_ghidra.cpp:283-401]"]
        DecompFunc["Decompile()<br/>[core_ghidra.cpp:162-261]"]
        DecompAPI["r2ghidra_decompile_annotated_code()<br/>[core_ghidra.cpp:263-281]"]
        DisasmFunc["Disassemble()<br/>[core_ghidra.cpp:496-525]"]
    end
    
    subgraph "Configuration"
        ConfigVars["ConfigVar class<br/>[core_ghidra.cpp:34-57]"]
        ConfigNodes["RConfigNode instances"]
        InitConfig["SetInitialSleighHome()<br/>[core_ghidra.cpp:527-537]"]
    end
    
    subgraph "Orchestration"
        R2ArchCreate["R2Architecture creation<br/>[core_ghidra.cpp:167]"]
        FuncdataQuery["Funcdata lookup<br/>[core_ghidra.cpp:175]"]
        ActionPerform["Action perform<br/>[core_ghidra.cpp:197]"]
        PrintFormat["Output formatting"]
    end
    
    subgraph "Thread Safety"
        DecompLock["DecompilerLock<br/>[core_ghidra.cpp:84-105]"]
        Mutex["decompiler_mutex<br/>[core_ghidra.cpp:82]"]
    end
    
    User --> CmdEntry
    CmdEntry --> CmdDispatch
    CmdDispatch --> RunCmd
    RunCmd --> DecompCmd
    RunCmd --> DisasmFunc
    
    DecompCmd --> DecompLock
    DecompAPI --> DecompLock
    DecompLock --> Mutex
    DecompLock --> DecompFunc
    
    DecompFunc --> R2ArchCreate
    R2ArchCreate --> FuncdataQuery
    FuncdataQuery --> ActionPerform
    ActionPerform --> PrintFormat
    
    ConfigVars --> ConfigNodes
    InitConfig --> ConfigNodes
    ConfigNodes --> DecompFunc
    
    PrintFormat --> Output
```

Sources: [src/core_ghidra.cpp:1-780]()

## Configuration System

The configuration system uses a `ConfigVar` class to define and manage all `r2ghidra.*` configuration variables. These variables control decompilation behavior, output formatting, and system paths.

### ConfigVar Class

The `ConfigVar` class [src/core_ghidra.cpp:34-57]() provides a centralized mechanism for declaring configuration variables with default values, descriptions, and optional callbacks.

```mermaid
classDiagram
    class ConfigVar {
        -string name
        -const char* defval
        -const char* desc
        -ConfigVarCb callback
        -static vector~ConfigVar*~ vars_all
        +ConfigVar(var, defval, desc, callback)
        +GetName() string
        +GetDefault() string
        +GetDesc() string
        +GetInt(RConfig*) ut64
        +GetBool(RConfig*) bool
        +GetString(RConfig*) string
        +Set(RConfig*, value) void
        +static GetAll() vector~ConfigVar*~
    }
    
    class RConfig {
        <<radare2>>
    }
    
    class RConfigNode {
        <<radare2>>
        +value
        +desc
    }
    
    ConfigVar --> RConfig : queries
    ConfigVar --> RConfigNode : creates
```

Sources: [src/core_ghidra.cpp:34-57]()

### Configuration Variables

All configuration variables are declared as static `ConfigVar` instances [src/core_ghidra.cpp:61-79]():

| Variable | Default | Purpose |
|----------|---------|---------|
| `r2ghidra.sleighhome` | "" | Path to Sleigh processor specifications directory |
| `r2ghidra.lang` | "" | Custom Sleigh ID override (e.g., `x86:LE:32:default`) |
| `r2ghidra.vars` | false | Honor radare2's local variable/argument analysis |
| `r2ghidra.cmt.cpp` | true | Use C++ comment style (`//` vs `/**/`) |
| `r2ghidra.cmt.indent` | 4 | Indentation spaces for comments |
| `r2ghidra.indent` | 4 | Code indentation increment |
| `r2ghidra.linelen` | 120 | Maximum line length for code formatting |
| `r2ghidra.maximplref` | 2 | Max expression references before explicit variable |
| `r2ghidra.rawptr` | true | Show unknown globals as raw addresses |
| `r2ghidra.verbose` | false | Display verbose decompilation warnings |
| `r2ghidra.casts` | false | Show explicit type casts |
| `r2ghidra.fixups` | false | Apply P-code fixup preprocessing |
| `r2ghidra.roprop` | 0 | Read-only constant propagation level (0-4) |
| `r2ghidra.timeout` | 0 | Decompilation timeout in milliseconds (Unix only) |

Sources: [src/core_ghidra.cpp:61-79]()

## Command Dispatch Architecture

The command dispatch system routes user input through multiple layers, implementing timeout support, thread safety, and error handling.

```mermaid
sequenceDiagram
    participant U as User
    participant Entry as r2ghidra_core_cmd
    participant Cmd as _cmd
    participant Run as runcmd
    participant DecompCmd as DecompileCmd
    participant Lock as DecompilerLock
    participant Decomp as Decompile
    
    U->>Entry: "pdgj" (JSON output)
    Entry->>Entry: Check "pdg" prefix
    Entry->>Cmd: input = "j"
    
    alt timeout > 0 (Unix)
        Cmd->>Cmd: fork() subprocess
        Cmd->>Run: Execute in child
        Cmd->>Cmd: wait with timeout
        alt timeout exceeded
            Cmd->>Cmd: kill(pid, 9)
            Cmd-->>U: "Timeout"
        end
    else no timeout
        Cmd->>Run: Direct execution
    end
    
    Run->>Run: Switch on input[0]
    Run->>DecompCmd: mode = JSON
    DecompCmd->>Lock: Acquire decompiler_mutex
    Lock->>Lock: try_lock() / sleep
    Lock->>Decomp: Execute decompilation
    Decomp-->>DecompCmd: RCodeMeta
    DecompCmd->>DecompCmd: Format as JSON
    Lock->>Lock: Release mutex
    DecompCmd-->>U: JSON output
```

Sources: [src/core_ghidra.cpp:583-703]()

### Command Routing

The `runcmd()` function [src/core_ghidra.cpp:583-627]() routes commands based on the character following "pdg":

| Command | Mode | Function |
|---------|------|----------|
| `pdg` | DEFAULT | Standard decompiled C code |
| `pdgx` | XML | Raw XML output with function encoding |
| `pdgd` | DEBUG_XML | Complete architecture state XML dump |
| `pdgj` | JSON | JSON-formatted decompilation with annotations |
| `pdgo` | OFFSET | Decompiled code with assembly offsets |
| `pdg*` | STATEMENTS | r2 commands to set comments |
| `pdga` | DISASM | Side-by-side disassembly and decompilation |
| `pdgs` | - | List available Sleigh languages |
| `pdgss` | - | Print auto-detected Sleigh language |
| `pdgsd N` | - | Disassemble N instructions with P-code |
| `pdgp` | - | Enable r2ghidra as primary arch plugin |

Sources: [src/core_ghidra.cpp:583-627]()

## Decompilation Process

The `Decompile()` function [src/core_ghidra.cpp:162-261]() orchestrates the complete decompilation pipeline, coordinating architecture setup, symbol resolution, and output formatting.

### Decompilation Flow

```mermaid
graph TB
    Start["Decompile(core, addr, mode)"]
    
    subgraph "Setup Phase"
        GetFunc["r_anal_get_fcn_in()<br/>Query function at address"]
        CreateArch["R2Architecture(core, sleighid)<br/>Create architecture context"]
        InitArch["arch.init(store)<br/>Initialize translator"]
        ConfigArch["Apply configuration:<br/>max_implied_ref, readonlypropagate,<br/>rawptr, print options"]
    end
    
    subgraph "Function Lookup"
        GetFaddr["Address(defaultCodeSpace, addr)<br/>Create Ghidra address"]
        FindFunc["symboltab->findFunction(faddr)<br/>Locate Funcdata"]
        CheckFunc{func != nullptr?}
    end
    
    subgraph "Decompilation Execution"
        GetAction["allacts.getCurrent()<br/>Get decompilation action"]
        ApplyFixups{fixups enabled?}
        Fixup["PcodeFixupPreprocessor::fixupSharedReturnJumpToRelocs()"]
        ActionReset["action->reset(*func)"]
        ActionPerform["action->perform(*func)"]
        HandleWarnings["Process arch.getWarnings()"]
    end
    
    subgraph "Output Generation"
        SetMarkup{mode needs markup?}
        EnableMarkup["print->setMarkup(true)"]
        XMLEnvelope{mode == XML?}
        AddXMLHeader["Encode function + code tags"]
        DocFunction["print->docFunction(func)"]
        ParseXML["ParseCodeXML()<br/>Generate RCodeMeta"]
    end
    
    Start --> GetFunc
    GetFunc --> CreateArch
    CreateArch --> InitArch
    InitArch --> ConfigArch
    ConfigArch --> GetFaddr
    GetFaddr --> FindFunc
    FindFunc --> CheckFunc
    CheckFunc -->|No| Error["throw LowlevelError"]
    CheckFunc -->|Yes| GetAction
    GetAction --> ApplyFixups
    ApplyFixups -->|Yes| Fixup
    ApplyFixups -->|No| ActionReset
    Fixup --> ActionReset
    ActionReset --> ActionPerform
    ActionPerform --> HandleWarnings
    HandleWarnings --> SetMarkup
    SetMarkup -->|Yes| EnableMarkup
    SetMarkup -->|No| XMLEnvelope
    EnableMarkup --> XMLEnvelope
    XMLEnvelope -->|Yes| AddXMLHeader
    XMLEnvelope -->|No| DocFunction
    AddXMLHeader --> DocFunction
    DocFunction --> ParseXML
    ParseXML --> Return["Return RCodeMeta"]
```

Sources: [src/core_ghidra.cpp:162-261]()

### Configuration Application

Configuration variables are applied to the `R2Architecture` instance during setup [src/core_ghidra.cpp:167-181]():

```mermaid
graph LR
    subgraph "Configuration Sources"
        CFG["core->config<br/>RConfig*"]
    end
    
    subgraph "Architecture Properties"
        MaxRef["arch.max_implied_ref<br/>[r2ghidra.maximplref]"]
        RoProp["arch.readonlypropagate<br/>[r2ghidra.roprop]"]
        RawPtr["arch.setRawPtr()<br/>[r2ghidra.rawptr]"]
        PrintLang["arch.setPrintLanguage()<br/>'r2-c-language'"]
    end
    
    subgraph "Print Formatting"
        CmtStyle["setCPlusPlusStyleComments()<br/>[r2ghidra.cmt.cpp]"]
        Indent["setIndentIncrement()<br/>[r2ghidra.indent]"]
        CmtIndent["setLineCommentIndent()<br/>[r2ghidra.cmt.indent]"]
        LineLen["setMaxLineSize()<br/>[r2ghidra.linelen]"]
        Casts["setOptionNoCasts()<br/>![r2ghidra.casts]"]
    end
    
    CFG --> MaxRef
    CFG --> RoProp
    CFG --> RawPtr
    CFG --> PrintLang
    CFG --> CmtStyle
    CFG --> Indent
    CFG --> CmtIndent
    CFG --> LineLen
    CFG --> Casts
```

Sources: [src/core_ghidra.cpp:167-181]()

## Output Formatting

The `DecompileCmd()` function [src/core_ghidra.cpp:283-401]() handles output formatting for different decompilation modes by processing the `RCodeMeta` structure produced by decompilation.

### Output Mode Handlers

```mermaid
graph TB
    DecompCmd["DecompileCmd(core, mode)"]
    Decompile["Decompile()<br/>Returns RCodeMeta*"]
    
    subgraph "Mode Routing"
        Switch{Switch on mode}
    end
    
    subgraph "Output Handlers"
        Disasm["DISASM mode<br/>r_codemeta_line_offsets()<br/>r_codemeta_print_disasm()"]
        Offset["OFFSET mode<br/>r_codemeta_line_offsets()<br/>r_codemeta_print()"]
        Default["DEFAULT mode<br/>r_codemeta_print(nullptr)"]
        Statements["STATEMENTS mode<br/>r_codemeta_print_comment_cmds()"]
        JSON["JSON mode<br/>r_codemeta_print_json()"]
        XML["XML mode<br/>Direct stream output<br/><result><function>..."]
        DebugXML["DEBUG_XML mode<br/>arch.encode(XmlEncode)"]
    end
    
    DecompCmd --> Decompile
    Decompile --> Switch
    Switch --> Disasm
    Switch --> Offset
    Switch --> Default
    Switch --> Statements
    Switch --> JSON
    Switch --> XML
    Switch --> DebugXML
    
    Disasm --> Console["r_cons_print()"]
    Offset --> Console
    Default --> Console
    Statements --> Console
    JSON --> Console
    XML --> Console
    DebugXML --> Console
```

Sources: [src/core_ghidra.cpp:283-401]()

### RCodeMeta Generation

The `ParseCodeXML()` function [src/core_ghidra.cpp:245]() converts Ghidra's markup-enabled XML output into radare2's `RCodeMeta` structure, which contains:

- **Source code text**: Decompiled C code as a string
- **Annotations**: Ranges with associated metadata (variables, addresses, types)
- **Offset mappings**: Relationships between source lines and binary addresses

This intermediate representation enables various display modes:

| Mode | Features |
|------|----------|
| DISASM | Two-column layout with assembly on left, decompiled code on right |
| OFFSET | Annotated output showing binary offsets for each line |
| DEFAULT | Clean decompiled C code with syntax highlighting |
| STATEMENTS | r2 commands like `CCu decompiled line @ addr` for inline comments |
| JSON | Structured data with annotations array |

Sources: [src/core_ghidra.cpp:236-250](), [src/core_ghidra.cpp:296-375]()

## Thread Safety

The decompilation process uses a recursive mutex to ensure thread-safe operation when multiple analyses run concurrently.

### DecompilerLock Class

```mermaid
classDiagram
    class DecompilerLock {
        -RCore* _core
        +DecompilerLock(core)
        +~DecompilerLock()
    }
    
    class RecursiveMutex {
        <<global>>
        +try_lock() bool
        +lock() void
        +unlock() void
    }
    
    class RConsSleep {
        <<radare2>>
        +r_cons_sleep_begin()
        +r_cons_sleep_end()
    }
    
    DecompilerLock --> RecursiveMutex : "decompiler_mutex"
    DecompilerLock --> RConsSleep : uses for blocking
    
    note for DecompilerLock "RAII pattern ensures<br/>automatic unlock on<br/>scope exit"
```

Sources: [src/core_ghidra.cpp:82-105]()

The `DecompilerLock` class [src/core_ghidra.cpp:84-105]() implements RAII-style locking:

1. **Constructor**: Attempts `try_lock()` on the global `decompiler_mutex`
2. **Blocking**: If mutex is held, calls `r_cons_sleep_begin()` to yield control, then blocks on `lock()`
3. **Destructor**: Automatically calls `unlock()` when lock goes out of scope

This ensures:
- Multiple decompilation requests serialize properly
- UI responsiveness during blocking operations
- Automatic cleanup even on exceptions

All entry points that perform decompilation create a `DecompilerLock`:
- `r2ghidra_decompile_annotated_code()` [src/core_ghidra.cpp:264]()
- `DecompileCmd()` [src/core_ghidra.cpp:284]()
- `ListSleighLangs()` [src/core_ghidra.cpp:540]()
- `PrintAutoSleighLang()` [src/core_ghidra.cpp:562]()

Sources: [src/core_ghidra.cpp:82-105](), [src/core_ghidra.cpp:264](), [src/core_ghidra.cpp:284]()

## Sleigh Management Commands

The plugin provides commands for managing Sleigh processor specifications.

### Language Listing

The `ListSleighLangs()` function [src/core_ghidra.cpp:539-559]() enumerates all available Sleigh languages:

```mermaid
graph LR
    Command["pdgs or pdgL"]
    CollectSpecs["R2Architecture::collectSpecFiles()"]
    GetDescs["R2Architecture::getLanguageDescriptions()"]
    Transform["Transform to IDs<br/>lambda: lang.getId()"]
    Sort["std::sort(ids)"]
    ForEach["std::for_each<br/>Print each ID"]
    Output["r_cons_printf()"]
    
    Command --> CollectSpecs
    CollectSpecs --> GetDescs
    GetDescs --> Transform
    Transform --> Sort
    Sort --> ForEach
    ForEach --> Output
```

Sources: [src/core_ghidra.cpp:539-559]()

### Auto-Detection

The `PrintAutoSleighLang()` function [src/core_ghidra.cpp:561-573]() shows the automatically detected Sleigh language ID based on radare2's current binary analysis settings:

```mermaid
graph LR
    Command["pdgss"]
    SleighId["SleighIdFromCore(core)<br/>Queries asm.arch,<br/>asm.bits, etc."]
    Print["r_cons_printf(id)"]
    Error["LowlevelError<br/>R_LOG_WARN"]
    
    Command --> SleighId
    SleighId -->|Success| Print
    SleighId -->|Failure| Error
```

Sources: [src/core_ghidra.cpp:561-573]()

### Plugin Enablement

The `EnablePlugin()` function [src/core_ghidra.cpp:575-581]() configures radare2 to use r2ghidra as the primary analysis and assembly plugin:

```
pdgp
```

This sets:
- `r2ghidra.lang` to the auto-detected Sleigh ID
- `asm.cpu` to the Sleigh ID
- `asm.arch` to "r2ghidra"
- `anal.arch` to "r2ghidra"

Sources: [src/core_ghidra.cpp:575-581]()

## P-code Disassembly

The `Disassemble()` function [src/core_ghidra.cpp:496-525]() provides low-level P-code disassembly through the `pdgsd` command.

### Disassembly Pipeline

```mermaid
sequenceDiagram
    participant Cmd as pdgsd N
    participant Disasm as Disassemble()
    participant Arch as R2Architecture
    participant Trans as Sleigh Translator
    participant AsmEmit as AssemblyRaw
    participant PcodeEmit as PcodeRawOut
    
    Cmd->>Disasm: ops count = N
    Disasm->>Arch: Create & init
    Arch-->>Disasm: Translator instance
    Disasm->>Trans: Loop N times
    
    loop For each instruction
        Trans->>AsmEmit: printAssembly(addr)
        AsmEmit->>AsmEmit: Format: "addr: mnem body"
        AsmEmit-->>Cmd: Console output
        
        Trans->>PcodeEmit: oneInstruction(addr)
        PcodeEmit->>PcodeEmit: Format P-code ops
        PcodeEmit->>PcodeEmit: Handle indirect refs
        PcodeEmit-->>Cmd: Indented P-code
        
        Trans->>Trans: addr += instruction length
    end
```

Sources: [src/core_ghidra.cpp:496-525]()

### P-code Output Classes

Two custom emit classes format the output:

**AssemblyRaw** [src/core_ghidra.cpp:404-416](): Formats assembly instructions
```
<address>: <mnemonic> <operands>
```

**PcodeRawOut** [src/core_ghidra.cpp:418-494](): Formats P-code operations with special handling for:
- Register names via `getTrans()->getRegisterName()`
- Memory references as `*_ptr(address)`
- Constant values from `ConstantSpace`
- Store operations with destination first
- Indirect addressing through dynamic space references

Example output:
```
00401000: mov eax, dword ptr [ebp - 0x4]
    eax = LOAD ram[ebp + 0xfffffffc]
```

Sources: [src/core_ghidra.cpp:404-494]()

## Plugin Lifecycle

The plugin implements standard radare2 plugin initialization and cleanup hooks.

### Initialization Sequence

```mermaid
graph TB
    Init["r2ghidra_core_init()"]
    Lock["Acquire decompiler_mutex"]
    StartLib["startDecompilerLibrary(nullptr)"]
    AddArch["r_arch_plugin_add()<br/>Register r_arch_plugin_ghidra"]
    CreateVars["Loop ConfigVar::GetAll()"]
    RegisterVar["r_config_set_cb() or r_config_set()"]
    SetDesc["r_config_node_desc()"]
    InitHome["SetInitialSleighHome()"]
    Unlock["Release decompiler_mutex"]
    
    Init --> Lock
    Lock --> StartLib
    StartLib --> AddArch
    AddArch --> CreateVars
    CreateVars --> RegisterVar
    RegisterVar --> SetDesc
    SetDesc --> CreateVars
    CreateVars -->|Done| InitHome
    InitHome --> Unlock
```

Sources: [src/core_ghidra.cpp:724-765]()

The initialization [src/core_ghidra.cpp:724-739]() performs:

1. **Library startup**: `startDecompilerLibrary()` initializes Ghidra's decompiler engine
2. **Plugin registration**: Adds `r_arch_plugin_ghidra` to radare2's architecture plugin registry
3. **Configuration setup**: Creates all `r2ghidra.*` config nodes with defaults and descriptions
4. **SLEIGHHOME detection**: Calls `SetInitialSleighHome()` to locate Sleigh specifications

### Finalization

The `r2ghidra_core_fini()` function [src/core_ghidra.cpp:768-778]() cleans up resources:

```mermaid
graph LR
    Fini["r2ghidra_core_fini()"]
    Lock["Acquire decompiler_mutex"]
    Shutdown["shutdownDecompilerLibrary()"]
    Unlock["Release decompiler_mutex"]
    
    Fini --> Lock
    Lock --> Shutdown
    Shutdown --> Unlock
```

Sources: [src/core_ghidra.cpp:768-778]()

## Timeout Support (Unix)

The `_cmd()` function [src/core_ghidra.cpp:629-684]() implements optional timeout support for decompilation operations on Unix systems.

### Timeout Implementation

```mermaid
graph TB
    CheckTimeout{r2ghidra.timeout > 0?}
    Fork["fork() subprocess"]
    ChildExec["Child: runcmd()<br/>Flush to pipe<br/>Write 0x12<br/>exit(0)"]
    ParentWait["Parent: select() with timeout"]
    ReadPipe{Read from pipe?}
    Success["Process completed"]
    Timeout["Timeout exceeded"]
    Kill["kill(pid, 9)"]
    Direct["Direct execution<br/>runcmd()"]
    
    CheckTimeout -->|No or non-Unix| Direct
    CheckTimeout -->|Yes on Unix| Fork
    Fork --> ChildExec
    Fork --> ParentWait
    ParentWait --> ReadPipe
    ReadPipe -->|Received 0x12| Success
    ReadPipe -->|Timeout| Timeout
    Timeout --> Kill
```

Sources: [src/core_ghidra.cpp:629-684]()

The timeout mechanism:
1. **Fork**: Creates a subprocess for decompilation
2. **Pipe**: Establishes IPC channel with `pipe()`
3. **Child**: Executes decompilation, writes completion marker (`0x12`), exits
4. **Parent**: Uses `select()` with timeout to wait for completion
5. **Timeout**: If exceeded, sends `SIGKILL` to child process

This prevents runaway decompilation on pathological functions but is Unix-specific due to reliance on `fork()` and signals.

Sources: [src/core_ghidra.cpp:629-684]()

## Error Handling

The plugin uses C++ exceptions for error propagation, with conditional exception handling based on the `DEBUG_EXCEPTIONS` preprocessor macro.

### Exception Strategy

In production builds (`DEBUG_EXCEPTIONS` undefined), all decompilation entry points wrap operations in try-catch blocks [src/core_ghidra.cpp:194-202](), [src/core_ghidra.cpp:267-280](), [src/core_ghidra.cpp:287-400]():

```mermaid
graph TB
    Entry["Decompilation Entry Point"]
    Try["try block"]
    DecompOp["Decompilation operations"]
    Success["Return RCodeMeta or print"]
    Catch["catch (LowlevelError)"]
    FormatError["Format error message"]
    JSONCheck{mode == JSON?}
    JSONError["Create PJ error object"]
    LogWarn["R_LOG_WARN"]
    Return["Return error RCodeMeta"]
    
    Entry --> Try
    Try --> DecompOp
    DecompOp -->|Success| Success
    DecompOp -->|Exception| Catch
    Catch --> FormatError
    FormatError --> JSONCheck
    JSONCheck -->|Yes| JSONError
    JSONCheck -->|No| LogWarn
    JSONError --> Return
    LogWarn --> Return
```

Sources: [src/core_ghidra.cpp:194-202](), [src/core_ghidra.cpp:267-280](), [src/core_ghidra.cpp:287-400]()

In debug builds (`DEBUG_EXCEPTIONS` defined), exceptions propagate uncaught, allowing debuggers to catch the exact failure point.

## API Export

The plugin exports a public API function for programmatic decompilation from other r2 components:

### r2ghidra_decompile_annotated_code

```cpp
R_API RCodeMeta *r2ghidra_decompile_annotated_code(RCore *core, ut64 addr)
```

[src/core_ghidra.cpp:263-281]()

This function:
- Provides C ABI compatibility for calling from radare2 core
- Returns an `RCodeMeta` structure with decompiled code and annotations
- Handles thread safety via `DecompilerLock`
- Returns an error `RCodeMeta` on exceptions

This API is used by radare2's integrated decompiler interfaces, allowing other plugins and UI components to request decompilation without invoking commands.

Sources: [src/core_ghidra.cpp:263-281]()

---

# Page: Analysis Plugin (anal_ghidra.cpp)

# Analysis Plugin (anal_ghidra.cpp)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/SleighAsm.cpp](src/SleighAsm.cpp)
- [src/anal_ghidra.cpp](src/anal_ghidra.cpp)

</details>



The Analysis Plugin implements radare2's `RAnalPlugin` interface to provide instruction-level analysis capabilities powered by Ghidra's Sleigh processor specifications. This plugin analyzes individual instructions, classifies operation types (MOV, LOAD, JMP, etc.), generates ESIL (Evaluable Strings Intermediate Language) expressions, and provides register profiles for disassembled code. For high-level decompilation orchestration, see [Core Plugin (core_ghidra.cpp)](#5.1). For Sleigh instruction decoding and P-code generation, see [Architecture Abstraction (R2Architecture)](#5.3).

## Plugin Architecture

The analysis plugin serves as the low-level instruction analysis layer in r2ghidra, translating between radare2's analysis framework and Ghidra's Sleigh engine. It registers as an `RAnalPlugin` (or `RArchPlugin` in newer radare2 versions) and provides callbacks for instruction analysis, architecture information queries, register profile generation, and ESIL expression generation.

```mermaid
graph TB
    subgraph "radare2 Analysis Framework"
        RAnal["RAnal<br/>Analysis Context"]
        RAnalOp["RAnalOp<br/>Operation Result"]
        REsil["REsil<br/>ESIL Evaluator"]
    end
    
    subgraph "Analysis Plugin (anal_ghidra.cpp)"
        sleigh_op["sleigh_op()<br/>Main Analysis Entry"]
        archinfo["archinfo()<br/>Architecture Info"]
        r2ghidra_regs["r2ghidra_regs()<br/>Register Profile"]
        
        anal_type["anal_type()<br/>Type Classification"]
        sleigh_esil["sleigh_esil()<br/>ESIL Generation"]
        
        anal_type_MOV["anal_type_MOV()"]
        anal_type_LOAD["anal_type_LOAD()"]
        anal_type_STORE["anal_type_STORE()"]
        anal_type_XXX["anal_type_XXX()<br/>Arithmetic Ops"]
        anal_type_XCMP["anal_type_XCMP()"]
        anal_type_XPUSH["anal_type_XPUSH()"]
        anal_type_POP["anal_type_POP()"]
    end
    
    subgraph "Sleigh Engine"
        sanal["SleighAsm*<br/>Global Instance"]
        SleighTrans["Sleigh::trans<br/>Translator"]
        PcodeSlg["PcodeSlg<br/>P-code Generator"]
        SleighInstruction["SleighInstruction<br/>Decoded Instruction"]
    end
    
    RAnal -->|"analyze instruction"| sleigh_op
    sleigh_op -->|"initialize"| sanal
    sleigh_op -->|"disassemble"| SleighTrans
    sleigh_op -->|"generate P-code"| PcodeSlg
    sleigh_op -->|"get flow type"| SleighInstruction
    
    sleigh_op -->|"classify"| anal_type
    anal_type --> anal_type_MOV
    anal_type --> anal_type_LOAD
    anal_type --> anal_type_STORE
    anal_type --> anal_type_XXX
    anal_type --> anal_type_XCMP
    anal_type --> anal_type_XPUSH
    anal_type --> anal_type_POP
    
    sleigh_op -->|"generate ESIL"| sleigh_esil
    sleigh_esil -->|"process P-code"| PcodeSlg
    
    sleigh_op --> RAnalOp
    
    archinfo -->|"query"| sanal
    r2ghidra_regs -->|"query registers"| sanal
```

**Sources:** [src/anal_ghidra.cpp:1-2271]()

## Global State and Initialization

The plugin maintains a single global `SleighAsm` instance that manages the Sleigh translator and architecture configuration:

```mermaid
graph LR
    sanal["static SleighAsm* sanal<br/>Global Instance"]
    
    sanal_init["sanal_init()<br/>Plugin Init"]
    sanal_fini["sanal_fini()<br/>Plugin Cleanup"]
    
    slid["slid()<br/>Sleigh ID Resolver"]
    slid_arch["slid_arch()<br/>Architecture Setup"]
    
    sanal_init -->|"allocate"| sanal
    sanal_fini -->|"deallocate"| sanal
    
    slid_arch -->|"resolve ID"| slid
    slid_arch -->|"initialize"| sanal
```

The `sanal` global pointer is initialized lazily when the plugin first performs analysis. The `slid_arch()` function resolves radare2's architecture configuration (CPU, bits, endianness) to a Sleigh language ID and initializes the `SleighAsm` instance.

**Key Functions:**
- `slid()` [src/anal_ghidra.cpp:33-48]() - Converts radare2 CPU/bits/endianness to Sleigh ID
- `slid_arch()` [src/anal_ghidra.cpp:50-73]() - Initializes `sanal` with resolved Sleigh ID
- `sanal_init()` [src/anal_ghidra.cpp:2194-2199]() - Plugin initialization callback
- `sanal_fini()` [src/anal_ghidra.cpp:2225-2231]() - Plugin cleanup callback

**Sources:** [src/anal_ghidra.cpp:28-73](), [src/anal_ghidra.cpp:2194-2231]()

## Architecture Information Queries

The `archinfo()` function provides radare2 with architecture-specific metadata such as minimum and maximum instruction sizes and alignment requirements:

| Query Type | Description | Source |
|------------|-------------|--------|
| `R_ARCH_INFO_MINOP_SIZE` | Minimum instruction size | `sanal->minopsz` |
| `R_ARCH_INFO_MAXOP_SIZE` | Maximum instruction size | `sanal->maxopsz` |
| `R_ARCH_INFO_CODE_ALIGN` | Code alignment | `sanal->alignment` |
| `R_ARCH_INFO_DATA_ALIGN` | Data alignment | `sanal->alignment` |

These values are populated during Sleigh initialization by querying the processor specification files.

**Sources:** [src/anal_ghidra.cpp:77-130]()

## Main Analysis Entry Point: sleigh_op()

The `sleigh_op()` function is the primary analysis entry point, performing a complete analysis of a single instruction:

```mermaid
graph TB
    sleigh_op["sleigh_op()<br/>addr, data, len, mask"]
    
    init["slid_arch()<br/>Initialize Sleigh"]
    disasm["trans.printAssembly()<br/>Disassemble"]
    genPcode["sanal->genOpcode()<br/>Generate P-code"]
    getInstr["trans.getInstruction()<br/>Get Instruction"]
    
    flowType{"FlowType?"}
    
    branch["Branch/Jump<br/>Analysis"]
    call["Call<br/>Analysis"]
    ret["Return<br/>Analysis"]
    fallthrough["Fall-through<br/>anal_type()"]
    
    esil{"ESIL<br/>Requested?"}
    sleigh_esil_func["sleigh_esil()<br/>Generate ESIL"]
    
    result["Return<br/>anal_op->size"]
    
    sleigh_op --> init
    init --> disasm
    disasm --> genPcode
    genPcode --> getInstr
    getInstr --> flowType
    
    flowType -->|"BRANCH/JMP"| branch
    flowType -->|"CALL"| call
    flowType -->|"TERMINATOR"| ret
    flowType -->|"FALL_THROUGH"| fallthrough
    
    branch --> esil
    call --> esil
    ret --> esil
    fallthrough --> esil
    
    esil -->|"yes"| sleigh_esil_func
    esil -->|"no"| result
    sleigh_esil_func --> result
```

**Execution Flow:**

1. **Initialization** [src/anal_ghidra.cpp:1492-1502]() - Ensures Sleigh is initialized for the current architecture
2. **Disassembly** [src/anal_ghidra.cpp:1507-1516]() - Decodes instruction mnemonic and sets `anal_op->mnemonic`
3. **P-code Generation** [src/anal_ghidra.cpp:1522-1540]() - Generates P-code operations for the instruction
4. **Flow Analysis** [src/anal_ghidra.cpp:1542-1660]() - Determines instruction flow type (jump, call, return, etc.)
5. **Type Classification** [src/anal_ghidra.cpp:1662]() - For fall-through instructions, classifies operation type
6. **ESIL Generation** [src/anal_ghidra.cpp:1736-1742]() - Optionally generates ESIL expression

**Sources:** [src/anal_ghidra.cpp:1491-1748]()

## Flow Type Analysis

The plugin uses Ghidra's `FlowType` enumeration to determine control flow characteristics. The `SleighInstruction` object provides flow type information that maps to radare2's `RAnalOpType`:

```mermaid
graph LR
    subgraph "Ghidra FlowType"
        TERMINATOR["TERMINATOR"]
        UNCONDITIONAL_JUMP["UNCONDITIONAL_JUMP"]
        CONDITIONAL_JUMP["CONDITIONAL_JUMP"]
        COMPUTED_JUMP["COMPUTED_JUMP"]
        UNCONDITIONAL_CALL["UNCONDITIONAL_CALL"]
        CONDITIONAL_CALL["CONDITIONAL_CALL"]
        COMPUTED_CALL["COMPUTED_CALL"]
        FALL_THROUGH["FALL_THROUGH"]
    end
    
    subgraph "radare2 RAnalOpType"
        RET["R_ANAL_OP_TYPE_RET"]
        JMP["R_ANAL_OP_TYPE_JMP"]
        CJMP["R_ANAL_OP_TYPE_CJMP"]
        IJMP["R_ANAL_OP_TYPE_IJMP"]
        CALL["R_ANAL_OP_TYPE_CALL"]
        CCALL["R_ANAL_OP_TYPE_CCALL"]
        ICALL["R_ANAL_OP_TYPE_ICALL"]
        OTHER["Operation Type<br/>Classification"]
    end
    
    TERMINATOR --> RET
    UNCONDITIONAL_JUMP --> JMP
    CONDITIONAL_JUMP --> CJMP
    COMPUTED_JUMP --> IJMP
    UNCONDITIONAL_CALL --> CALL
    CONDITIONAL_CALL --> CCALL
    COMPUTED_CALL --> ICALL
    FALL_THROUGH --> OTHER
```

**Jump/Branch Handling** [src/anal_ghidra.cpp:1551-1610]():
- Sets `anal_op->jump` to target address from `ins->getFlows()`
- Sets `anal_op->fail` to fall-through address from `ins->getFallThrough()`
- For computed jumps, extracts register information via `getIndirectReg()`

**Call Handling** [src/anal_ghidra.cpp:1611-1657]():
- Similar to jumps but distinguishes direct vs indirect calls
- Sets `anal_op->eob` for terminating calls

**Sources:** [src/anal_ghidra.cpp:1546-1660]()

## Operation Type Classification

For fall-through instructions, the plugin performs detailed P-code analysis to classify the operation type. The `anal_type()` function coordinates this classification:

```mermaid
graph TB
    anal_type["anal_type()<br/>Classify Operation"]
    
    buildRegSet["Build Register Set<br/>Extract registers from assembly"]
    buildMidvarMap["Build Unique Varnode Map<br/>Track temporary values"]
    
    tryXCHG["anal_type_XCHG()"]
    trySINGLE["anal_type_SINGLE()<br/>CAST, NEW, ABS"]
    tryXSWI["anal_type_XSWI()<br/>SWI, CSWI"]
    tryXCMP["anal_type_XCMP()<br/>CMP, ACMP"]
    tryNOR["anal_type_NOR()"]
    tryXPUSH["anal_type_XPUSH()<br/>PUSH, RPUSH, UPUSH"]
    tryPOP["anal_type_POP()"]
    trySTORE["anal_type_STORE()"]
    tryLOAD["anal_type_LOAD()"]
    tryXXX["anal_type_XXX()<br/>ADD, SUB, MUL, etc."]
    tryNOT["anal_type_NOT()"]
    tryMOV["anal_type_MOV()"]
    
    result["Set anal_op->type"]
    
    anal_type --> buildRegSet
    buildRegSet --> buildMidvarMap
    
    buildMidvarMap --> tryXCHG
    tryXCHG -->|"not matched"| trySINGLE
    trySINGLE -->|"not matched"| tryXSWI
    tryXSWI -->|"not matched"| tryXCMP
    tryXCMP -->|"not matched"| tryNOR
    tryNOR -->|"not matched"| tryXPUSH
    tryXPUSH -->|"not matched"| tryPOP
    tryPOP -->|"not matched"| trySTORE
    trySTORE -->|"not matched"| tryLOAD
    tryLOAD -->|"not matched"| tryXXX
    tryXXX -->|"not matched"| tryNOT
    tryNOT -->|"not matched"| tryMOV
    
    tryXCHG -->|"matched"| result
    trySINGLE -->|"matched"| result
    tryXSWI -->|"matched"| result
    tryXCMP -->|"matched"| result
    tryNOR -->|"matched"| result
    tryXPUSH -->|"matched"| result
    tryPOP -->|"matched"| result
    trySTORE -->|"matched"| result
    tryLOAD -->|"matched"| result
    tryXXX -->|"matched"| result
    tryNOT -->|"matched"| result
    tryMOV -->|"matched"| result
```

**Classification Strategy:**

1. **Register Set Extraction** [src/anal_ghidra.cpp:789-800]() - Tokenizes assembly string and identifies which tokens are registers
2. **Unique Varnode Tracking** [src/anal_ghidra.cpp:802-832]() - Builds a map of unique (temporary) varnodes to their defining P-code operations
3. **Pattern Matching** [src/anal_ghidra.cpp:835-871]() - Attempts to match P-code sequences against known operation patterns in priority order

**Sources:** [src/anal_ghidra.cpp:788-872]()

## P-code Pattern Matching

Each operation type detector analyzes the P-code sequence for specific patterns. Here's how key types are detected:

### MOV Operation Detection

The `anal_type_MOV()` function identifies data movement operations by looking for `CPUI_COPY` or `CPUI_STORE` P-code operations:

**Pattern 1: Register/Immediate to Register (CPUI_COPY)**
- Input: register or immediate value
- Output: register (in register set)
- Result: `R_ANAL_OP_TYPE_MOV`

**Pattern 2: Immediate to Memory (CPUI_STORE)**
- Input: immediate value
- Output: memory location
- Result: `R_ANAL_OP_TYPE_MOV`

**Sources:** [src/anal_ghidra.cpp:185-240]()

### LOAD Operation Detection

The `anal_type_LOAD()` function identifies memory read operations:

**Pattern: Memory to Register**
- `CPUI_LOAD`: Reads from memory
- `CPUI_COPY`: Copies memory value to register
- Output: register (in register set)
- Result: `R_ANAL_OP_TYPE_LOAD`

**Sources:** [src/anal_ghidra.cpp:242-290]()

### STORE Operation Detection

The `anal_type_STORE()` function identifies memory write operations:

**Pattern: Register/Immediate to Memory**
- `CPUI_STORE`: Writes to memory
- Input: register or immediate
- Output: memory location
- Result: `R_ANAL_OP_TYPE_STORE`

**Sources:** [src/anal_ghidra.cpp:292-357]()

### Arithmetic Operations Detection

The `anal_type_XXX()` function detects arithmetic and logical operations by matching P-code opcodes:

| P-code Op | R2 Type | Description |
|-----------|---------|-------------|
| `CPUI_INT_ADD` | `R_ANAL_OP_TYPE_ADD` | Addition |
| `CPUI_INT_SUB` | `R_ANAL_OP_TYPE_SUB` | Subtraction |
| `CPUI_INT_MULT` | `R_ANAL_OP_TYPE_MUL` | Multiplication |
| `CPUI_INT_DIV` | `R_ANAL_OP_TYPE_DIV` | Division |
| `CPUI_INT_REM`/`CPUI_INT_SREM` | `R_ANAL_OP_TYPE_MOD` | Modulo |
| `CPUI_INT_OR` | `R_ANAL_OP_TYPE_OR` | Bitwise OR |
| `CPUI_INT_AND` | `R_ANAL_OP_TYPE_AND` | Bitwise AND |
| `CPUI_INT_XOR` | `R_ANAL_OP_TYPE_XOR` | Bitwise XOR |
| `CPUI_INT_LEFT` | `R_ANAL_OP_TYPE_SHL` | Left shift |
| `CPUI_INT_RIGHT` | `R_ANAL_OP_TYPE_SHR` | Right shift |
| `CPUI_INT_SRIGHT` | `R_ANAL_OP_TYPE_SAR` | Arithmetic right shift |

**Sources:** [src/anal_ghidra.cpp:565-644]()

### Stack Operations Detection

**PUSH Detection** [src/anal_ghidra.cpp:382-432]():
- Looks for `CPUI_STORE` where destination uses stack pointer register
- Classifies as `R_ANAL_OP_TYPE_UPUSH` (unknown push)
- Upgrades to `R_ANAL_OP_TYPE_RPUSH` if source is a register

**POP Detection** [src/anal_ghidra.cpp:434-497]():
- Looks for `CPUI_LOAD` where source uses stack pointer or link register
- Result: `R_ANAL_OP_TYPE_POP`
- Special case: loading from `lp` register indicates `R_ANAL_OP_TYPE_RET`

**Sources:** [src/anal_ghidra.cpp:382-497]()

### Compare Operation Detection

The `anal_type_XCMP()` function detects comparison operations by finding subtraction or AND followed by equality check:

```mermaid
graph TB
    findSubOrAnd["Find CPUI_INT_SUB<br/>or CPUI_INT_AND"]
    checkOperands["Check operands<br/>contain registers"]
    trackUnique["Track unique<br/>output varnode"]
    findEqual["Find CPUI_INT_EQUAL<br/>comparing to 0"]
    
    setCMP["Set R_ANAL_OP_TYPE_CMP<br/>or R_ANAL_OP_TYPE_ACMP"]
    
    findSubOrAnd --> checkOperands
    checkOperands --> trackUnique
    trackUnique --> findEqual
    findEqual --> setCMP
```

**Sources:** [src/anal_ghidra.cpp:499-563]()

## ESIL Generation

The `sleigh_esil()` function translates P-code operations into ESIL (Evaluable Strings Intermediate Language) expressions that radare2's emulation engine can execute:

```mermaid
graph TB
    sleigh_esil["sleigh_esil()<br/>Generate ESIL"]
    
    initStack["Initialize<br/>esil_stack"]
    
    processLoop["For each P-code op"]
    
    handleCopy["CPUI_COPY<br/>operand,dst,="]
    handleLoad["CPUI_LOAD<br/>addr,[size]"]
    handleStore["CPUI_STORE<br/>val,addr,=[size]"]
    handleArith["Arithmetic Ops<br/>in0,in1,op"]
    handleCmp["Compare Ops<br/>in0,in1,cmp"]
    handleBranch["Branch Ops<br/>addr,PC,="]
    handleFloat["Float Ops<br/>F-operations"]
    
    stackManage["Manage Unique<br/>Varnode Stack"]
    
    output["ESIL String<br/>anal_op->esil"]
    
    sleigh_esil --> initStack
    initStack --> processLoop
    
    processLoop --> handleCopy
    processLoop --> handleLoad
    processLoop --> handleStore
    processLoop --> handleArith
    processLoop --> handleCmp
    processLoop --> handleBranch
    processLoop --> handleFloat
    
    handleCopy --> stackManage
    handleLoad --> stackManage
    handleStore --> stackManage
    handleArith --> stackManage
    handleCmp --> stackManage
    handleBranch --> stackManage
    handleFloat --> stackManage
    
    stackManage --> processLoop
    processLoop --> output
```

**Key ESIL Translation Patterns:**

**CPUI_COPY** [src/anal_ghidra.cpp:998-1015]():
```
src_operand,dst_register,=
```

**CPUI_LOAD** [src/anal_ghidra.cpp:1016-1036]():
```
address,[size]
```

**CPUI_STORE** [src/anal_ghidra.cpp:1038-1055]():
```
src_operand,address,=[size]
```

**CPUI_INT_ADD** [src/anal_ghidra.cpp:1235-1282]():
```
operand1,operand0,+,mask,&
```

**CPUI_INT_SUB**:
```
operand1,operand0,-,mask,&
```

**CPUI_INT_LEFT**:
```
operand1,operand0,<<,mask,&
```

**CPUI_BRANCH** [src/anal_ghidra.cpp:1064-1081]():
```
target_address,PC,=
```

**CPUI_CBRANCH** [src/anal_ghidra.cpp:1082-1104]():
```
condition,?{,target_address,PC,=,}
```

**Unique Varnode Handling:**

The ESIL generator maintains a stack to track unique (temporary) varnodes. When a unique varnode is referenced, it uses the `PICK` operation to retrieve the value from the stack by index.

**Sources:** [src/anal_ghidra.cpp:898-1473]()

## Register Profile Generation

The `r2ghidra_regs()` (or `get_reg_profile()` in older versions) function generates radare2's register profile string that describes all available registers:

```mermaid
graph TB
    r2ghidra_regs["r2ghidra_regs()<br/>Generate Profile"]
    
    init["slid_arch()<br/>Initialize Sleigh"]
    getRegs["sanal->getRegs()<br/>Get Register List"]
    
    iterRegs["For each register"]
    
    getGroup["Get register group<br/>from reg_group map"]
    getName["Get mapped name<br/>from reg_mapping"]
    
    mapType["Map group to<br/>r2 register type"]
    
    writeEntry["Write profile entry<br/>type name .bits offset 0"]
    
    writePC["Write =PC"]
    writeSP["Write =SP"]
    writeArgs["Write =A0..A9"]
    writeRets["Write =R0..R3"]
    
    hardcoded["append_hardcoded_regs()<br/>Add arch-specific aliases"]
    
    result["Return profile string"]
    
    r2ghidra_regs --> init
    init --> getRegs
    getRegs --> iterRegs
    
    iterRegs --> getGroup
    getGroup --> getName
    getName --> mapType
    mapType --> writeEntry
    
    writeEntry --> iterRegs
    
    iterRegs --> writePC
    writePC --> writeSP
    writeSP --> writeArgs
    writeArgs --> writeRets
    writeRets --> hardcoded
    hardcoded --> result
```

**Register Type Mapping** [src/anal_ghidra.cpp:1784-1836]():

The function maps Sleigh register groups to radare2 register types:

| Sleigh Group | R2 Type | Description |
|--------------|---------|-------------|
| PC, Cx, DCR, STATUS, etc. | `gpr` | General purpose |
| FLAGS, Flags | `flg` | Flags register |
| DEBUG | `drx` | Debug registers |
| ST, FPU | `fpu` | Floating point |
| MMX | `vec64` | MMX registers |
| AVX | `vec256` | AVX registers |

**Profile Format:**

Each register entry follows the format:
```
type    name    .bits    offset    0
```

For example:
```
gpr     rax     .64     0       0
gpr     rbx     .64     8       0
flg     zf      .1      64      0
```

**Special Register Aliases:**

After the main register list, the function writes special register aliases:
- `=PC` - Program counter
- `=SP` - Stack pointer  
- `=A0`..`=A9` - Argument registers
- `=R0`..`=R3` - Return value registers
- `=SN` - Syscall number register (architecture-specific)
- `=BP` - Base pointer (architecture-specific)

The `append_hardcoded_regs()` function [src/anal_ghidra.cpp:1839-1939]() adds architecture-specific aliases based on conventions for each processor family.

**Sources:** [src/anal_ghidra.cpp:1965-2106](), [src/anal_ghidra.cpp:1784-1836](), [src/anal_ghidra.cpp:1839-1939]()

## Custom ESIL Operations

The plugin extends radare2's ESIL instruction set with custom operations needed for P-code translation:

```mermaid
graph LR
    esil_sleigh_init["esil_sleigh_init()"]
    
    PICK["PICK<br/>Stack indexing"]
    POPCOUNT["POPCOUNT<br/>Count set bits"]
    
    sleigh_esil_consts_pick["sleigh_esil_consts_pick()<br/>Implementation"]
    sleigh_esil_popcount["sleigh_esil_popcount()<br/>Implementation"]
    
    esil_sleigh_init -->|"register"| PICK
    esil_sleigh_init -->|"register"| POPCOUNT
    
    PICK --> sleigh_esil_consts_pick
    POPCOUNT --> sleigh_esil_popcount
```

**PICK Operation** [src/anal_ghidra.cpp:2121-2155]():
- Syntax: `index,PICK`
- Function: Retrieves element at `index` from ESIL stack (1-indexed from top)
- Use: Access unique varnodes stored on stack during ESIL generation

**POPCOUNT Operation** [src/anal_ghidra.cpp:2157-2176]():
- Syntax: `value,POPCOUNT`
- Function: Counts number of set bits in value
- Use: Implements `CPUI_POPCOUNT` P-code operation

**Initialization:**

These custom operations are registered during ESIL initialization via the `esil_sleigh_init()` callback [src/anal_ghidra.cpp:2179-2192](), which is invoked through the `r2ghidra_esilcb()` function [src/anal_ghidra.cpp:2207-2223]().

**Sources:** [src/anal_ghidra.cpp:2121-2223]()

## SleighAnalValue Helper Class

The `SleighAnalValue` class (defined in `SleighAnalValue.h`) provides utilities for resolving P-code operands to radare2's `RAnalValue` structures. It tracks register names, memory addresses, immediate values, and register deltas for analysis value representation.

**Key Methods:**
- `resolve_arg()` - Resolves a P-code operand to an analysis value
- `resolve_out()` - Resolves output operand, following through copy chains
- `is_reg()`, `is_mem()`, `is_imm()` - Type checking predicates
- `dup()` - Creates radare2 `RAnalValue` structure

The type detection functions use `SleighAnalValue` to determine if operands are registers or memory locations when classifying operation types.

**Sources:** [src/anal_ghidra.cpp:4](), [src/anal_ghidra.cpp:147-167]()

## Integration with SleighAsm

The analysis plugin relies heavily on the `SleighAsm` class for Sleigh engine interaction:

```mermaid
graph TB
    subgraph "SleighAsm Responsibilities"
        init["init()<br/>Initialize Sleigh"]
        disassemble["disassemble()<br/>Decode instruction"]
        genOpcode["genOpcode()<br/>Generate P-code"]
        check["check()<br/>Validate cache"]
        
        reg_mapping["reg_mapping<br/>Register name map"]
        pc_name["pc_name<br/>PC register"]
        sp_name["sp_name<br/>SP register"]
        arg_names["arg_names<br/>Argument registers"]
        ret_names["ret_names<br/>Return registers"]
        
        trans["Sleigh::trans<br/>Translator"]
        alignment["alignment<br/>Instruction alignment"]
        minopsz["minopsz<br/>Min instruction size"]
        maxopsz["maxopsz<br/>Max instruction size"]
    end
    
    subgraph "Analysis Plugin Usage"
        sleigh_op_usage["sleigh_op()"]
        archinfo_usage["archinfo()"]
        r2ghidra_regs_usage["r2ghidra_regs()"]
        anal_type_usage["anal_type()"]
        sleigh_esil_usage["sleigh_esil()"]
    end
    
    sleigh_op_usage -->|"uses"| init
    sleigh_op_usage -->|"uses"| disassemble
    sleigh_op_usage -->|"uses"| genOpcode
    sleigh_op_usage -->|"uses"| check
    sleigh_op_usage -->|"uses"| trans
    
    archinfo_usage -->|"queries"| alignment
    archinfo_usage -->|"queries"| minopsz
    archinfo_usage -->|"queries"| maxopsz
    
    r2ghidra_regs_usage -->|"queries"| reg_mapping
    r2ghidra_regs_usage -->|"queries"| pc_name
    r2ghidra_regs_usage -->|"queries"| sp_name
    r2ghidra_regs_usage -->|"queries"| arg_names
    r2ghidra_regs_usage -->|"queries"| ret_names
    
    anal_type_usage -->|"uses"| reg_mapping
    anal_type_usage -->|"uses"| sp_name
    
    sleigh_esil_usage -->|"uses"| reg_mapping
    sleigh_esil_usage -->|"uses"| pc_name
```

**Key SleighAsm Members Used:**
- `trans` - Sleigh translator for disassembly and instruction queries
- `reg_mapping` - Maps Sleigh register names to normalized radare2 names
- `pc_name`, `sp_name` - Special register names
- `arg_names`, `ret_names` - Calling convention registers
- `alignment`, `minopsz`, `maxopsz` - Architecture properties

The `SleighAsm::init()` method must be called before any analysis operations. It loads the appropriate Sleigh specification files and initializes the translator based on the target architecture.

**Sources:** [src/anal_ghidra.cpp:28](), [src/SleighAsm.cpp:11-58]()

## Version Compatibility

The analysis plugin includes extensive version compatibility handling for different radare2 releases:

**R2 Version Checks:**
- `R2_VERSION_NUMBER >= 50709` - ESIL namespace changes, deprecation of `RAnalValue` src/dst fields
- `R2_VERSION_NUMBER >= 50809` - `RArchSession` and `RArchPlugin` API changes
- `R2_VERSION_NUMBER >= 50909` - `RCore` access changes, ESIL callback changes

**Conditional Compilation:**
- Type aliases for `RAnalEsil`/`REsil` [src/anal_ghidra.cpp:15-25]()
- Different function signatures for `archinfo()` [src/anal_ghidra.cpp:77-130]()
- Different plugin registration in newer versions [src/anal_ghidra.cpp:1750-1769]()

**Deprecated Features:**
Many newer radare2 versions disable the `src`/`dst` fields in `RAnalOp`, indicated by `#pragma warning` directives throughout the code [src/anal_ghidra.cpp:209-213](), [src/anal_ghidra.cpp:228-232]().

**Sources:** [src/anal_ghidra.cpp:15-25](), [src/anal_ghidra.cpp:77-130](), [src/anal_ghidra.cpp:1750-1769]()

---

# Page: Architecture Abstraction (R2Architecture)

# Architecture Abstraction (R2Architecture)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/R2Architecture.cpp](src/R2Architecture.cpp)
- [src/R2Architecture.h](src/R2Architecture.h)

</details>



## Purpose and Scope

The `R2Architecture` class serves as the central architecture abstraction layer that bridges radare2's binary analysis framework with Ghidra's decompiler engine. It extends Ghidra's `SleighArchitecture` class to create a fully-functional decompiler context that operates on radare2's data structures while leveraging Ghidra's processor specifications and decompilation algorithms.

This page documents the internal architecture of the `R2Architecture` class, its component building process, and how it maps architectural concepts between the two systems. For information about how radare2 architecture identifiers are mapped to Sleigh IDs, see [Architecture Mapping (ArchMap)](#5.6). For details on symbol translation, see [Symbol and Scope Management (R2Scope)](#5.4). For type system bridging, see [Type System (R2TypeFactory)](#5.5).

**Sources:** [src/R2Architecture.h:1-55](), [src/R2Architecture.cpp:1-184]()

## Class Structure and Inheritance

`R2Architecture` inherits from Ghidra's `SleighArchitecture` class, which provides the base infrastructure for processor-specific decompilation. The class maintains a reference to radare2's `RCore` through a thread-safe `RCoreMutex` wrapper and orchestrates the creation of all bridge components.

```mermaid
classDiagram
    class SleighArchitecture {
        <<Ghidra Native>>
        +Translate* translate
        +LoadImage* loader
        +Database* symboltab
        +TypeFactory* types
        +CommentDatabase* commentdb
        +ActionDatabase allacts
        #buildTranslator()
        #buildLoader()
        #buildDatabase()
        #buildTypegrp()
        #buildCoreTypes()
        #buildCommentDB()
        #buildAction()
    }
    
    class R2Architecture {
        -RCoreMutex coreMutex
        -R2TypeFactory* r2TypeFactory_
        -map~string,VarnodeData~ registers
        -vector~string~ warnings
        -bool rawptr
        +R2Architecture(RCore*, string sleigh_id)
        +RCoreMutex* getCore()
        +R2TypeFactory* getTypeFactory()
        +ProtoModel* protoModelFromR2CC(char* cc)
        +Address registerAddressFromR2Reg(char* regname)
        +ContextDatabase* getContextDatabase()
        +void setRawPtr(bool rawptr)
        +void addWarning(string warning)
        #buildTranslator() override
        #buildLoader() override
        #buildDatabase() override
        #buildTypegrp() override
        #buildCoreTypes() override
        #buildCommentDB() override
        #postSpecFile() override
        #buildAction() override
    }
    
    class RCoreMutex {
        <<Thread Safety>>
        -RCore* core
        +lock()
        +unlock()
    }
    
    class R2TypeFactory {
        <<Bridge Component>>
    }
    
    SleighArchitecture <|-- R2Architecture
    R2Architecture *-- RCoreMutex : contains
    R2Architecture *-- R2TypeFactory : creates
```

**Key Members:**

| Member | Type | Purpose |
|--------|------|---------|
| `coreMutex` | `RCoreMutex` | Thread-safe wrapper for `RCore*` providing synchronized access to radare2 |
| `r2TypeFactory_` | `R2TypeFactory*` | Custom type factory that bridges radare2's type system (see [5.5](#5.5)) |
| `registers` | `map<string, VarnodeData>` | Cache of register name to Ghidra VarnodeData mappings |
| `warnings` | `vector<string>` | Accumulated warnings during architecture setup |
| `rawptr` | `bool` | Flag to enable raw pointer mode (affects action pipeline) |

**Sources:** [src/R2Architecture.h:16-53](), [src/R2Architecture.cpp:40-47]()

## Component Building Pipeline

`R2Architecture` overrides multiple protected virtual methods from `SleighArchitecture` to construct bridge components that integrate radare2's data with Ghidra's decompiler. This happens during architecture initialization when the decompiler context is being created.

```mermaid
graph TB
    Init["R2Architecture Constructor"]
    CollectSpecs["collectSpecFiles()<br/>Gather Sleigh specifications"]
    
    subgraph "Component Build Methods"
        BuildTranslator["buildTranslator()<br/>Creates Sleigh translator"]
        BuildLoader["buildLoader()<br/>Creates R2LoadImage"]
        BuildDatabase["buildDatabase()<br/>Creates R2Scope"]
        BuildTypegrp["buildTypegrp()<br/>Creates R2TypeFactory"]
        BuildCoreTypes["buildCoreTypes()<br/>Registers primitive types"]
        BuildCommentDB["buildCommentDB()<br/>Creates R2CommentDatabase"]
        PostSpecFile["postSpecFile()<br/>Configures noreturn functions"]
        BuildAction["buildAction()<br/>Configures action pipeline"]
    end
    
    subgraph "Created Components"
        Translator["Sleigh Translator<br/>P-code generation"]
        Loader["R2LoadImage<br/>Binary loading from RCore"]
        Scope["R2Scope<br/>Symbol database bridge"]
        TypeFactory["R2TypeFactory<br/>Type system bridge"]
        CommentDB["R2CommentDatabase<br/>Comment management"]
        Actions["ActionDatabase<br/>Decompiler pipeline"]
    end
    
    Init --> CollectSpecs
    CollectSpecs --> BuildTranslator
    BuildTranslator --> Translator
    BuildTranslator --> LoadRegisters["loadRegisters()<br/>Cache register mappings"]
    
    CollectSpecs --> BuildLoader
    BuildLoader --> Loader
    
    BuildDatabase --> Scope
    BuildTypegrp --> TypeFactory
    BuildCoreTypes --> TypeFactory
    BuildCommentDB --> CommentDB
    
    PostSpecFile --> NoreturnConfig["Configure noreturn<br/>function properties"]
    
    BuildAction --> Actions
    BuildAction --> RawPtrCheck{"rawptr enabled?"}
    RawPtrCheck -->|Yes| CloneAction["Clone 'decompile' to<br/>'decompile-deuglified'<br/>Remove 'fixateglobals' action"]
    RawPtrCheck -->|No| DefaultAction["Use default<br/>action pipeline"]
```

**Sources:** [src/R2Architecture.cpp:89-183]()

### Build Method Details

| Method | Creates | Purpose |
|--------|---------|---------|
| `buildTranslator()` | Sleigh `Translate*` | Creates the Sleigh instruction translator and caches register mappings via `loadRegisters()` [src/R2Architecture.cpp:89-93]() |
| `buildLoader()` | `R2LoadImage` | Creates the binary loader that reads from radare2's memory [src/R2Architecture.cpp:124-128]() |
| `buildDatabase()` | `R2Scope` | Creates the symbol database scope attached to Ghidra's symbol table [src/R2Architecture.cpp:130-135]() |
| `buildTypegrp()` | `R2TypeFactory` | Creates the type factory for bridging type systems [src/R2Architecture.cpp:176-179]() |
| `buildCoreTypes()` | Core type definitions | Registers primitive types (void, int, float, bool, etc.) [src/R2Architecture.cpp:136-174]() |
| `buildCommentDB()` | `R2CommentDatabase` | Creates the comment database for preserving user annotations [src/R2Architecture.cpp:181-183]() |
| `postSpecFile()` | Configuration | Marks noreturn functions after specs are loaded [src/R2Architecture.cpp:99-111]() |
| `buildAction()` | Action pipeline | Configures the decompiler transformation pipeline [src/R2Architecture.cpp:113-122]() |

**Sources:** [src/R2Architecture.cpp:89-183]()

## Calling Convention Mapping

Radare2 and Ghidra use different naming conventions for calling conventions. `R2Architecture` maintains a static mapping table and provides `protoModelFromR2CC()` to translate radare2's calling convention names to Ghidra's `ProtoModel` objects.

### Calling Convention Map

```mermaid
graph LR
    subgraph "radare2 Names"
        R2_cdecl["cdecl"]
        R2_fastcall["fastcall"]
        R2_ms["ms"]
        R2_stdcall["stdcall"]
        R2_thiscall["cdecl-thiscall-ms"]
        R2_sh32["sh32"]
        R2_amd64["amd64"]
        R2_arm64["arm64"]
        R2_arm32["arm32"]
        R2_arm16["arm16"]
    end
    
    subgraph "Ghidra ProtoModels"
        G_cdecl["__cdecl"]
        G_fastcall["__fastcall"]
        G_stdcall["__stdcall"]
        G_thiscall["__thiscall"]
    end
    
    R2_cdecl --> G_cdecl
    R2_fastcall --> G_fastcall
    R2_ms --> G_fastcall
    R2_stdcall --> G_stdcall
    R2_thiscall --> G_thiscall
    R2_sh32 --> G_stdcall
    R2_amd64 --> G_stdcall
    R2_arm64 --> G_cdecl
    R2_arm32 --> G_stdcall
    R2_arm16 --> G_stdcall
```

**Mapping Table:** The `cc_map` defined at [src/R2Architecture.cpp:20-31]() contains the static mapping:

```cpp
static const std::map<std::string, std::string> cc_map = {
    { "cdecl", "__cdecl" },
    { "fastcall", "__fastcall" },
    { "ms", "__fastcall" },
    { "stdcall", "__stdcall" },
    { "cdecl-thiscall-ms", "__thiscall" },
    { "sh32", "__stdcall" },
    { "amd64", "__stdcall" },
    { "arm64", "__cdecl" },
    { "arm32", "__stdcall" },
    { "arm16", "__stdcall" }
};
```

**Resolution Process:** The `protoModelFromR2CC()` method [src/R2Architecture.cpp:49-59]() performs two-stage lookup:

1. Maps radare2 CC name to Ghidra CC name using `cc_map`
2. Looks up the Ghidra `ProtoModel` in `protoModels` (populated from compiler specs)
3. Returns `nullptr` if either lookup fails

**Sources:** [src/R2Architecture.cpp:20-31](), [src/R2Architecture.cpp:49-59]()

## Register Management

`R2Architecture` maintains a cached mapping between register names and Ghidra's `VarnodeData` structures, which represent register locations in the processor's address space. This enables translation between radare2's register references and Ghidra's internal register representation.

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant R2Arch as "R2Architecture"
    participant Translate as "Sleigh Translator"
    participant Cache as "registers map"
    
    Note over R2Arch: buildTranslator() called during init
    R2Arch->>R2Arch: buildTranslator()
    R2Arch->>R2Arch: loadRegisters(translate)
    R2Arch->>Translate: getAllRegisters()
    Translate-->>R2Arch: map<VarnodeData, string>
    
    loop For each register
        R2Arch->>Cache: Store reg.second -> reg.first
        R2Arch->>R2Arch: tolower(reg.second)
        R2Arch->>Cache: Store lowercase -> reg.first<br/>(if not exists)
    end
    
    Note over Client: Later: Need to resolve register
    Client->>R2Arch: registerAddressFromR2Reg("eax")
    R2Arch->>R2Arch: Ensure registers loaded
    R2Arch->>Cache: Lookup "eax"
    alt Found in cache
        Cache-->>R2Arch: VarnodeData
        R2Arch-->>Client: Address
    else Not found
        R2Arch->>Cache: Lookup tolower("eax")
        Cache-->>R2Arch: VarnodeData
        R2Arch-->>Client: Address
    end
    
    alt Still not found
        R2Arch-->>Client: Invalid Address()
    end
```

### Register Loading Process

The `loadRegisters()` method [src/R2Architecture.cpp:61-75]() is called during translator initialization:

1. Clears the existing `registers` cache
2. Calls `translate->getAllRegisters()` to get all register definitions from Sleigh
3. For each register, stores both the original name and lowercase version
4. Lowercase entries are only added if they don't conflict with existing entries

This dual-storage approach handles case-insensitive lookups while preserving case-sensitive register names.

### Register Address Resolution

The `registerAddressFromR2Reg()` method [src/R2Architecture.cpp:77-87]() translates radare2 register names to Ghidra `Address` objects:

1. Ensures registers are loaded by calling `loadRegisters()` if needed
2. First attempts exact match lookup in cache
3. Falls back to lowercase version if exact match fails
4. Returns invalid `Address()` if register not found

**Sources:** [src/R2Architecture.cpp:61-87]()

## Configuration and Operational Modes

### Raw Pointer Mode

When `rawptr` mode is enabled via `setRawPtr(true)`, the decompiler action pipeline is modified during `buildAction()` [src/R2Architecture.cpp:113-122]():

```cpp
if (rawptr) {
    allacts.cloneGroup("decompile", "decompile-deuglified");
    allacts.removeFromGroup("decompile-deuglified", "fixateglobals");
    allacts.setCurrent("decompile-deuglified");
}
```

This creates an alternate action group called `"decompile-deuglified"` that excludes the `"fixateglobals"` action (`ActionMapGlobals`). The purpose is to prevent creation of synthetic global variables like `uRam0x12345` for raw pointer accesses, improving readability of decompiled output when global variable recovery is not desired.

**Sources:** [src/R2Architecture.cpp:117-121]()

### Warning System

The architecture maintains a warning collection system for diagnostic messages:

| Method | Purpose |
|--------|---------|
| `addWarning(const string &warning)` | Appends a warning message to the warnings vector [src/R2Architecture.h:38]() |
| `getWarnings() const` | Returns all accumulated warnings [src/R2Architecture.h:39]() |

These warnings can be collected during architecture initialization and component building to report non-fatal issues to users.

**Sources:** [src/R2Architecture.h:38-39]()

## Integration with Ghidra Pipeline

### Noreturn Function Configuration

The `postSpecFile()` method [src/R2Architecture.cpp:99-111]() is called after Sleigh specifications are loaded. It iterates through all functions in radare2's analysis database and marks functions as noreturn in Ghidra's function database:

```cpp
void R2Architecture::postSpecFile() {
    RCoreLock core(getCore());
    r_list_foreach_cpp<RAnalFunction>(core->anal->fcns, [&](RAnalFunction *func) {
        if (func->is_noreturn) {
            Funcdata *infd = symboltab->getGlobalScope()->queryFunction(
                Address(getDefaultCodeSpace(), func->addr));
            if (infd) {
                infd->getFuncProto().setNoReturn(true);
            }
        }
    });
}
```

This ensures that radare2's noreturn analysis results are preserved in the decompiler's control flow analysis.

**Sources:** [src/R2Architecture.cpp:99-111]()

### Context Database Access

The `getContextDatabase()` method [src/R2Architecture.cpp:95-97]() provides access to Ghidra's `ContextDatabase`, which stores processor context values (like ARM/Thumb mode) that affect instruction decoding:

```cpp
ContextDatabase *R2Architecture::getContextDatabase() {
    return context;
}
```

This allows components like `R2LoadImage` to query and set context values when loading instructions from different execution modes.

**Sources:** [src/R2Architecture.cpp:95-97]()

## Core Type Initialization

The `buildCoreTypes()` method [src/R2Architecture.cpp:136-174]() registers fundamental C primitive types with Ghidra's type system. This establishes the base type vocabulary used throughout decompilation:

| Type Category | Examples | Type Code |
|---------------|----------|-----------|
| Void | `void` | `TYPE_VOID` |
| Boolean | `bool`, `bool4`, `bool8` | `TYPE_BOOL` |
| Unsigned Integers | `uint8_t`, `uint16_t`, `uint32_t`, `uint64_t` | `TYPE_UINT` |
| Signed Integers | `int8_t`, `int16_t`, `int32_t`, `int64_t`, `int` | `TYPE_INT` |
| Floating Point | `float`, `double`, `float10`, `float16` | `TYPE_FLOAT` |
| Character Types | `char`, `wchar`, `char16_t`, `char32_t` | `TYPE_INT` (signed) |
| Code | `code` | `TYPE_CODE` |
| Unknown | `uchar`, `ushort`, `uint`, `ulong` | `TYPE_UNKNOWN` |

After registering all core types, `cacheCoreTypes()` is called to optimize type lookups.

**Sources:** [src/R2Architecture.cpp:136-174]()

## Thread Safety

All access to radare2's `RCore` structure must be synchronized through the `RCoreMutex` member. The `RCoreLock` RAII guard provides automatic locking/unlocking:

```cpp
RCoreLock core(getCore());
// core->... operations are now thread-safe
```

This ensures that r2ghidra's decompiler threads do not interfere with radare2's main thread or other analysis operations.

**Sources:** [src/R2Architecture.h:18](), [src/R2Architecture.h:31]()

---

# Page: Symbol and Scope Management (R2Scope)

# Symbol and Scope Management (R2Scope)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/R2Scope.cpp](src/R2Scope.cpp)

</details>



## Purpose and Scope

The `R2Scope` component serves as the symbol and scope translation layer between radare2's symbol database and Ghidra's decompiler engine. It translates radare2's functions, variables, flags, and labels into Ghidra-compatible symbol representations, enabling the decompiler to accurately understand program structure, variable locations, and calling conventions.

For architecture-specific context setup, see [R2Architecture](#5.3). For type system translation, see [R2TypeFactory](#5.5).

## Overview

`R2Scope` extends Ghidra's `Scope` class to provide on-demand symbol resolution from radare2's analysis database. Rather than pre-loading all symbols, it queries radare2 dynamically as the decompiler requests symbol information, caching results in an internal `ScopeInternal` instance.

```mermaid
graph TB
    subgraph "radare2 Symbol Database"
        RAnalFunction["RAnalFunction<br/>Function metadata"]
        RAnalVar["RAnalVar<br/>Variables (args, locals)"]
        RFlagItem["RFlagItem<br/>Flags and labels"]
        RCore["RCore<br/>Core context"]
    end
    
    subgraph "R2Scope Translation Layer"
        R2Scope["R2Scope<br/>Main scope manager"]
        Cache["ScopeInternal cache<br/>Cached symbols"]
        RegisterFunc["registerFunction()<br/>Function translation"]
        RegisterFlag["registerFlag()<br/>Flag translation"]
        QueryMethods["Query methods<br/>findAddr, findFunction, etc"]
    end
    
    subgraph "Ghidra Decompiler"
        FunctionSymbol["FunctionSymbol<br/>Decompiler function"]
        Symbol["Symbol<br/>Generic symbols"]
        LabSymbol["LabSymbol<br/>Code labels"]
        ExternRefSymbol["ExternRefSymbol<br/>External references"]
    end
    
    RCore --> R2Scope
    RAnalFunction --> RegisterFunc
    RAnalVar --> RegisterFunc
    RFlagItem --> RegisterFlag
    
    RegisterFunc --> Cache
    RegisterFlag --> Cache
    QueryMethods --> Cache
    
    R2Scope --> QueryMethods
    RegisterFunc --> FunctionSymbol
    RegisterFlag --> Symbol
    Cache --> FunctionSymbol
    Cache --> Symbol
    Cache --> LabSymbol
    Cache --> ExternRefSymbol
```

**Sources:** [src/R2Scope.cpp:15-21](), [src/R2Scope.cpp:88-437](), [src/R2Scope.cpp:439-511]()

## Class Structure

### R2Scope Class

The `R2Scope` class maintains three key components:

| Component | Type | Purpose |
|-----------|------|---------|
| `arch` | `R2Architecture*` | Reference to architecture context for type factory, address spaces |
| `cache` | `ScopeInternal*` | Internal Ghidra scope for caching translated symbols |
| `next_id` | `uint8*` | ID generator for unique symbol identification |

The class inherits from Ghidra's `Scope` base class, implementing its virtual methods to provide radare2-backed symbol resolution.

**Sources:** [src/R2Scope.cpp:15-25]()

### Key Methods

```mermaid
graph LR
    subgraph "Public Query Interface"
        findAddr["findAddr()<br/>Lookup symbol at address"]
        findContainer["findContainer()<br/>Find containing symbol"]
        findFunction["findFunction()<br/>Lookup function"]
        findCodeLabel["findCodeLabel()<br/>Lookup label"]
        findExternalRef["findExternalRef()<br/>Lookup external ref"]
    end
    
    subgraph "R2 Query Layer"
        queryR2["queryR2()<br/>Query by Ghidra Address"]
        queryR2Absolute["queryR2Absolute()<br/>Query by offset"]
        queryR2FunctionLabel["queryR2FunctionLabel()<br/>Query function labels"]
    end
    
    subgraph "Registration Layer"
        registerFunction["registerFunction()<br/>Translate RAnalFunction"]
        registerFlag["registerFlag()<br/>Translate RFlagItem"]
    end
    
    findAddr --> queryR2
    findContainer --> queryR2
    findFunction --> queryR2
    findCodeLabel --> queryR2FunctionLabel
    findExternalRef --> queryR2
    
    queryR2 --> queryR2Absolute
    queryR2Absolute --> registerFunction
    queryR2Absolute --> registerFlag
```

**Sources:** [src/R2Scope.cpp:513-651]()

## Function Translation

### Function Registration Process

The `registerFunction()` method performs the most complex translation, converting radare2's `RAnalFunction` structures into Ghidra `FunctionSymbol` objects. This process uses XML document construction to provide detailed symbol information.

```mermaid
sequenceDiagram
    participant Decompiler as "Ghidra Decompiler"
    participant R2Scope as "R2Scope"
    participant RegisterFunc as "registerFunction()"
    participant RCore as "radare2 Core"
    participant XML as "XML Document Builder"
    participant Cache as "ScopeInternal cache"
    
    Decompiler->>R2Scope: findFunction(addr)
    R2Scope->>RegisterFunc: Create function symbol
    RegisterFunc->>RCore: r_anal_get_function_at()
    RCore-->>RegisterFunc: RAnalFunction*
    
    RegisterFunc->>XML: Create <function> element
    RegisterFunc->>XML: Add function metadata
    
    RegisterFunc->>RCore: Query variables (r2ghidra.vars)
    RCore-->>RegisterFunc: Variable list
    
    RegisterFunc->>RegisterFunc: Process arguments
    RegisterFunc->>RegisterFunc: Process local variables
    RegisterFunc->>RegisterFunc: Build prototype
    
    RegisterFunc->>XML: Finalize document
    RegisterFunc->>Cache: addMapSym(XmlDecode)
    Cache-->>RegisterFunc: FunctionSymbol*
    RegisterFunc-->>R2Scope: FunctionSymbol*
    R2Scope-->>Decompiler: Funcdata*
```

**Sources:** [src/R2Scope.cpp:88-437]()

### XML Document Structure

The function registration builds an XML document with the following structure:

| Element | Attributes | Purpose |
|---------|------------|---------|
| `<mapsym>` | - | Root element for symbol mapping |
| `<function>` | `name`, `size`, `id` | Function metadata |
| `<addr>` | `space`, `offset` | Function address |
| `<localdb>` | `lock`, `main` | Local symbol database |
| `<scope>` | `name` | Function-local scope |
| `<symbollist>` | - | Container for variables |
| `<mapsym>` (nested) | - | Individual variable mappings |
| `<symbol>` | `name`, `typelock`, `cat`, `index` | Variable symbol |
| `<prototype>` | `extrapop`, `model` | Function signature |
| `<returnsym>` | - | Return value specification |

**Sources:** [src/R2Scope.cpp:101-433]()

### Calling Convention Integration

The function translator queries radare2's calling convention and maps it to a Ghidra `ProtoModel`:

```mermaid
graph TB
    FCN["RAnalFunction"]
    CC["fcn->callconv<br/>(or fcn->cc)"]
    ProtoModelQuery["arch->protoModelFromR2CC()"]
    ProtoModel["ProtoModel*"]
    ExtraPop["extraPop calculation"]
    ParamMapping["Parameter trial registration"]
    
    FCN --> CC
    CC --> ProtoModelQuery
    ProtoModelQuery --> ProtoModel
    ProtoModel --> ExtraPop
    ProtoModel --> ParamMapping
    
    Warning1["Warning: CC mismatch"]
    Warning2["Warning: No CC set"]
    
    ProtoModelQuery -.failure.-> Warning1
    CC -.null.-> Warning2
```

The version-dependent macro `CALLCONV(x)` handles API differences between radare2 versions:
- Version ≥ 5.9.9: Uses `fcn->callconv`
- Earlier versions: Uses `fcn->cc`

**Sources:** [src/R2Scope.cpp:154-166]()

## Variable Translation

### Variable Address Calculation

Variables are translated from radare2's representation to Ghidra address spaces. The `addrForVar` lambda function [src/R2Scope.cpp:181-216]() handles three variable kinds:

| Variable Kind | radare2 Type | Address Calculation | Notes |
|---------------|--------------|---------------------|-------|
| `R_ANAL_VAR_KIND_BPV` | Base-pointer relative | `stackSpace->offset(delta + fcn->bp_off - extraPop)` | Adjusted for stack frame |
| `R_ANAL_VAR_KIND_REG` | Register | `arch->registerAddressFromR2Reg(reg->name)` | Mapped through register translation |
| `R_ANAL_VAR_KIND_SPV` | Stack-pointer relative | Not supported | Warning emitted |

Stack variable offsets are calculated considering:
- `var->delta`: Variable's offset from base pointer
- `fcn->bp_off`: Function's base pointer offset
- `extraPop`: Calling convention's extra stack pop value

**Sources:** [src/R2Scope.cpp:181-216]()

### Argument Processing

Arguments undergo multi-stage processing to determine their parameter indices:

```mermaid
graph TB
    Variables["r_anal_var_all_list()"]
    TypeResolution["Resolve types via R2TypeFactory"]
    
    subgraph "Argument Trial System"
        ParamActive["ParamActive object<br/>Trial registration"]
        RegisterTrial["params.registerTrial()<br/>Register each arg location"]
        MarkActive["params.getTrial(i).markActive()"]
        DeriveInputMap["proto->deriveInputMap()<br/>Map to ProtoModel"]
    end
    
    ArgIndex["Calculate paramIndex<br/>by counting used trials"]
    SymbolElement["Create <symbol> with index"]
    PlaceholderGaps["Fill gaps with noname_N args"]
    
    Variables --> TypeResolution
    TypeResolution --> ParamActive
    ParamActive --> RegisterTrial
    RegisterTrial --> MarkActive
    MarkActive --> DeriveInputMap
    DeriveInputMap --> ArgIndex
    ArgIndex --> SymbolElement
    DeriveInputMap --> PlaceholderGaps
```

The system creates placeholder arguments (`noname_0`, `noname_1`, etc.) to fill gaps in the parameter sequence, ensuring consistent argument indexing.

**Sources:** [src/R2Scope.cpp:220-396]()

### Variable Overlap Detection

The translator detects overlapping variables using a `RangeList`:

```mermaid
graph LR
    VarLoop["Iterate variables"]
    CalcRange["Calculate address range<br/>addr to addr+size-1"]
    CheckOverlap["Check RangeList for overlap"]
    
    Decision{"Overlap?"}
    NoOverlap["Add to RangeList<br/>typelock=true"]
    HasOverlap["Emit warning<br/>typelock=false (if not arg)"]
    
    VarLoop --> CalcRange
    CalcRange --> CheckOverlap
    CheckOverlap --> Decision
    Decision -->|No| NoOverlap
    Decision -->|Yes| HasOverlap
```

Overlapping arguments are excluded to prevent decompiler segfaults, while overlapping local variables are allowed with `typelock=false`.

**Sources:** [src/R2Scope.cpp:296-318]()

## Flag Translation

### Flag Registration

The `registerFlag()` method translates radare2 flags into Ghidra symbols. It handles special flag types differently:

```mermaid
graph TB
    Flag["RFlagItem"]
    
    CheckSpace{"flag->space"}
    
    StringSpace["R_FLAGS_FS_STRINGS<br/>String flag"]
    OtherSpace["Other flag type"]
    
    QueryString["Query RBinString from strings_db"]
    DetermineCharType["Determine char type:<br/>char, char16_t, char32_t"]
    CreateArrayType["Create array type:<br/>types->getTypeArray(sz, ptype)"]
    
    DefaultType["Use getTypeCode()"]
    
    AddSymbol["cache->addSymbol(name, type, addr)"]
    SetReadonly["setAttribute(Varnode::readonly)"]
    
    Flag --> CheckSpace
    CheckSpace -->|strings| StringSpace
    CheckSpace -->|other| OtherSpace
    
    StringSpace --> QueryString
    QueryString --> DetermineCharType
    DetermineCharType --> CreateArrayType
    CreateArrayType --> AddSymbol
    AddSymbol --> SetReadonly
    
    OtherSpace --> DefaultType
    DefaultType --> AddSymbol
```

String flags receive special treatment:
- Query `RBinString` from radare2's `strings_db` hash table
- Map string type to character width (`char`, `char16_t`, `char32_t`)
- Create array type with appropriate size
- Mark as read-only

**Sources:** [src/R2Scope.cpp:439-511]()

### Real Name Support

The flag translator respects radare2's `realnames` configuration:

```c
const char *name = (core->flags->realnames && flag->realname) 
    ? flag->realname 
    : flag->name;
```

This allows decompiled code to use real symbol names from debug information when available.

**Sources:** [src/R2Scope.cpp:495-496]()

## Symbol Query Mechanism

### Query Flow

The symbol query system follows a two-tier caching strategy:

```mermaid
graph TB
    DecompilerQuery["Decompiler queries symbol"]
    
    CheckCache{"Check cache"}
    CacheHit["Return cached symbol"]
    CacheMiss["Query radare2"]
    
    QueryR2["queryR2Absolute(addr)"]
    
    CheckFunction{"Is function?"}
    RegisterFunc["registerFunction()"]
    
    CheckFlag{"Is flag?"}
    RegisterFlag["registerFlag()"]
    
    NotFound["Return nullptr"]
    
    AddToCache["Add to cache"]
    ReturnSymbol["Return symbol"]
    
    DecompilerQuery --> CheckCache
    CheckCache -->|Hit| CacheHit
    CheckCache -->|Miss| CacheMiss
    
    CacheMiss --> QueryR2
    QueryR2 --> CheckFunction
    CheckFunction -->|Yes| RegisterFunc
    CheckFunction -->|No| CheckFlag
    
    CheckFlag -->|Yes| RegisterFlag
    CheckFlag -->|No| NotFound
    
    RegisterFunc --> AddToCache
    RegisterFlag --> AddToCache
    AddToCache --> ReturnSymbol
```

**Sources:** [src/R2Scope.cpp:513-553]()

### Query Methods

| Method | Purpose | Caching Behavior |
|--------|---------|------------------|
| `findAddr()` | Find symbol at exact address | Checks cache first, queries R2 if miss |
| `findContainer()` | Find symbol containing address | Uses `findClosestFit()`, queries if needed |
| `findFunction()` | Find function at address | Checks cache, prevents duplicate queries |
| `findExternalRef()` | Find external reference | Cached lookup with fallback |
| `findCodeLabel()` | Find code label | Special query via `queryR2FunctionLabel()` |

The system prevents duplicate queries by checking `cache->findContainer()` before calling `queryR2()`, ensuring that if an address was already queried (even if no symbol was found), it won't be queried again.

**Sources:** [src/R2Scope.cpp:573-647]()

### Label Query

Function labels are queried separately through radare2's label API:

```mermaid
graph LR
    FindLabel["findCodeLabel(addr)"]
    CheckCache["cache->findCodeLabel()"]
    
    CacheCheck{"Found?"}
    ReturnCached["Return cached"]
    
    CheckQueried["cache->findAddr()<br/>Was addr queried?"]
    QueriedCheck{"Queried?"}
    
    QueryLabel["queryR2FunctionLabel()"]
    GetFunction["r_anal_get_fcn_in()"]
    GetLabel["r_anal_function_get_label_at()"]
    AddCodeLabel["cache->addCodeLabel()"]
    
    FindLabel --> CheckCache
    CheckCache --> CacheCheck
    CacheCheck -->|Yes| ReturnCached
    CacheCheck -->|No| CheckQueried
    CheckQueried --> QueriedCheck
    QueriedCheck -->|Yes| QueryLabel
    QueryLabel --> GetFunction
    GetFunction --> GetLabel
    GetLabel --> AddCodeLabel
```

This handles radare2's function-local labels (e.g., loop labels, case labels) used for control flow.

**Sources:** [src/R2Scope.cpp:555-571](), [src/R2Scope.cpp:635-647]()

## Address Space Mapping

### Address Space Handling

`R2Scope` operates on Ghidra's address space model and maps queries to radare2's offset-based system:

```mermaid
graph TB
    GhidraAddr["Ghidra Address<br/>(space, offset)"]
    
    CheckSpace{"addr.getSpace()"}
    
    CodeSpace["DefaultCodeSpace"]
    DataSpace["DefaultDataSpace"]
    OtherSpace["Other space"]
    
    QueryR2Abs["queryR2Absolute(offset)"]
    ReturnNull["Return nullptr"]
    
    GhidraAddr --> CheckSpace
    CheckSpace -->|code| CodeSpace
    CheckSpace -->|data| DataSpace
    CheckSpace -->|register/stack/etc| OtherSpace
    
    CodeSpace --> QueryR2Abs
    DataSpace --> QueryR2Abs
    OtherSpace --> ReturnNull
```

Only code and data space addresses are translated to radare2 queries. Register and stack space symbols are handled through variable translation.

**Sources:** [src/R2Scope.cpp:548-553]()

## Version Compatibility

### API Version Handling

The code includes conditional compilation for radare2 API changes:

| Version Check | Affected Code | Change |
|---------------|---------------|--------|
| `R2_VERSION_NUMBER >= 50909` | Function calling convention | `fcn->callconv` vs `fcn->cc` |
| `R2_VERSION_NUMBER >= 50909` | Flag/string offset | `flag->addr` vs `flag->offset` |
| `R2_VERSION_NUMBER >= 50609` | Default size calculation | `anal->config->bits` vs `anal->bits` |
| `R2_VERSION_NUMBER < 50809` | Bin file object access | `bf->o` vs `bf->bo` |
| `R2_VERSION_NUMBER < 40600` | Label query | Different function signature |

These macros ensure compatibility across multiple radare2 versions while maintaining clean code.

**Sources:** [src/R2Scope.cpp:154-158](), [src/R2Scope.cpp:221-225](), [src/R2Scope.cpp:452-465](), [src/R2Scope.cpp:497-501](), [src/R2Scope.cpp:562-566]()

## Integration with R2Architecture

`R2Scope` depends heavily on `R2Architecture` for:

| Dependency | Usage |
|------------|-------|
| `arch->getCore()` | Access radare2 core for queries |
| `arch->getTypeFactory()` | Type translation for variables |
| `arch->getDefaultCodeSpace()` | Address space for functions/flags |
| `arch->getStackSpace()` | Stack variable address calculations |
| `arch->protoModelFromR2CC()` | Calling convention mapping |
| `arch->registerAddressFromR2Reg()` | Register variable translation |
| `arch->addWarning()` | Error reporting to user |

All radare2 core access is protected by `RCoreLock` to ensure thread safety.

**Sources:** [src/R2Scope.cpp:90](), [src/R2Scope.cpp:159-199](), [src/R2Scope.cpp:230-233]()

## Configuration

### User Configuration

Symbol translation respects the `r2ghidra.vars` configuration variable:

```c
if (r_config_get_b (core->config, "r2ghidra.vars")) {
    r_anal_var_all_list (core->anal, fcn);
}
```

When enabled, radare2's variable analysis is invoked before function registration, providing the decompiler with local variable and argument information.

**Sources:** [src/R2Scope.cpp:176-178]()

### ARM Thumb Mode Handling

For 16-bit ARM functions, the translator sets the TMode context:

```c
if (fcn->bits == 16 && !r2Arch.compare ("arm")) {
    ContextDatabase *cdb = arch->getContextDatabase ();
    cdb->setVariable ("TMode", Address(arch->getDefaultCodeSpace(), fcn->addr), 1);
}
```

This ensures correct instruction decoding for ARM Thumb mode.

**Sources:** [src/R2Scope.cpp:104-107]()

---

# Page: Type System (R2TypeFactory)

# Type System (R2TypeFactory)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/R2TypeFactory.cpp](src/R2TypeFactory.cpp)
- [src/R2TypeFactory.h](src/R2TypeFactory.h)

</details>



## Purpose and Scope

This document describes `R2TypeFactory`, the component responsible for bridging radare2's type system to Ghidra's type representation. `R2TypeFactory` translates type definitions stored in radare2's SDB (Simple Database) into Ghidra `Datatype` objects, enabling the decompiler to understand and utilize type information from radare2's analysis.

For information about how types are used during decompilation, see [R2Architecture](#5.3). For symbol and function signature handling, see [R2Scope](#5.4).

**Sources:** [src/R2TypeFactory.h:1-42](), [src/R2TypeFactory.cpp:1-26]()

---

## Component Overview

`R2TypeFactory` extends Ghidra's `TypeFactory` base class and serves as an adapter between two distinct type systems:

- **Radare2 Type System**: Uses SDB key-value storage with custom serialization format for structs, enums, and typedefs
- **Ghidra Type System**: Object-oriented type hierarchy with `Datatype` base class and specialized subclasses

```mermaid
graph TB
    subgraph "Radare2 Type Storage"
        SDB["Sdb Database<br/>(core->anal->sdb_types)"]
        StructDB["struct.{name}<br/>struct.{name}.{member}"]
        EnumDB["enum.{name}<br/>RList&lt;RTypeEnum&gt;"]
        TypedefDB["typedef.{name}"]
    end
    
    subgraph "R2TypeFactory Bridge"
        Factory["R2TypeFactory"]
        QueryR2["queryR2()"]
        QueryStruct["queryR2Struct()"]
        QueryEnum["queryR2Enum()"]
        QueryTypedef["queryR2Typedef()"]
        FindById["findById()"]
        RecursionDetect["stackTypes<br/>recursion detection"]
    end
    
    subgraph "Ghidra Type System"
        TypeFactory["TypeFactory<br/>(base class)"]
        Datatype["Datatype"]
        TypeStruct["TypeStruct"]
        TypeEnum["TypeEnum"]
        TypeTypedef["Datatype with typedef name"]
    end
    
    SDB --> StructDB
    SDB --> EnumDB
    SDB --> TypedefDB
    
    StructDB --> QueryStruct
    EnumDB --> QueryEnum
    TypedefDB --> QueryTypedef
    
    QueryStruct --> QueryR2
    QueryEnum --> QueryR2
    QueryTypedef --> QueryR2
    
    QueryR2 --> FindById
    FindById --> Factory
    Factory --> RecursionDetect
    
    QueryStruct --> TypeStruct
    QueryEnum --> TypeEnum
    QueryTypedef --> TypeTypedef
    
    TypeStruct --> Datatype
    TypeEnum --> Datatype
    TypeTypedef --> Datatype
    
    Factory -.extends.-> TypeFactory
```

**Sources:** [src/R2TypeFactory.h:16-39](), [src/R2TypeFactory.cpp:14-25]()

---

## Class Structure

The `R2TypeFactory` class hierarchy and key members:

| Member | Type | Purpose |
|--------|------|---------|
| `arch` | `R2Architecture*` | Reference to parent architecture for core access and warnings |
| `queryR2Struct()` | Private method | Query struct definitions from SDB |
| `queryR2Enum()` | Private method | Query enum definitions from SDB |
| `queryR2Typedef()` | Private method | Query typedef definitions from SDB |
| `queryR2()` | Private method | Dispatch to appropriate query method based on type kind |
| `findById()` | Protected override | Override TypeFactory to check r2 types after basic types |
| `fromCString()` | Public method | Convert C type strings to Datatype (currently disabled) |

**Sources:** [src/R2TypeFactory.h:16-39]()

---

## Type Resolution Flow

The type resolution process follows a hierarchical lookup strategy with recursion detection:

```mermaid
sequenceDiagram
    participant Client as "Decompiler/R2Scope"
    participant Factory as "R2TypeFactory"
    participant Base as "TypeFactory<br/>(base class)"
    participant SDB as "Radare2 SDB"
    participant Stack as "stackTypes Set"
    
    Client->>Factory: findById(name, id, size)
    Factory->>Stack: Initialize empty stackTypes
    Factory->>Base: findById() for basic types
    
    alt Basic type found
        Base-->>Factory: Return basic Datatype
        Factory-->>Client: Return Datatype
    else Not a basic type
        Base-->>Factory: Return nullptr
        Factory->>Factory: queryR2(name, stackTypes)
        Factory->>Stack: Check if name in stackTypes
        
        alt Recursion detected
            Stack-->>Factory: Name already in set
            Factory->>Factory: addWarning("Recursion detected")
            Factory-->>Client: Return nullptr
        else No recursion
            Stack-->>Factory: Name not in set
            Factory->>Stack: Insert name
            Factory->>SDB: r_type_kind(name)
            SDB-->>Factory: Type kind
            
            alt R_TYPE_STRUCT
                Factory->>Factory: queryR2Struct()
            else R_TYPE_ENUM
                Factory->>Factory: queryR2Enum()
            else R_TYPE_TYPEDEF
                Factory->>Factory: queryR2Typedef()
            end
            
            Factory-->>Client: Return resolved Datatype
        end
    end
```

**Sources:** [src/R2TypeFactory.cpp:173-186](), [src/R2TypeFactory.cpp:152-171]()

---

## Struct Type Resolution

Struct types are stored in SDB with a hierarchical key structure. The resolution process parses SDB entries and constructs `TypeStruct` objects with fields.

### SDB Struct Storage Format

Radare2 stores struct definitions using the following key patterns:

- `struct.{name}` → Comma-separated list of member names
- `struct.{name}.{member}` → Member definition: `type,offset,array_count`

### Struct Query Implementation

The `queryR2Struct()` method performs the following steps:

```mermaid
graph TB
    Start["queryR2Struct(name)"]
    GetMembers["Query SDB for<br/>struct.{name}"]
    CheckMembers{"Members<br/>found?"}
    CreateStruct["getTypeStruct(name)"]
    IterateMembers["Iterate member names"]
    QueryMember["Query SDB for<br/>struct.{name}.{member}"]
    ParseTokens["Parse tokens:<br/>type, offset, count"]
    ResolveType["fromCString(type)<br/>with stackTypes"]
    CreateArray{"Array<br/>count > 0?"}
    GetArray["getTypeArray(count, type)"]
    CreateField["Create TypeField:<br/>{offset, offset, name, type}"]
    SetFields["setFields(fields, struct)"]
    ReturnStruct["Return TypeStruct*"]
    ReturnNull["Return nullptr"]
    
    Start --> GetMembers
    GetMembers --> CheckMembers
    CheckMembers -->|No| ReturnNull
    CheckMembers -->|Yes| CreateStruct
    CreateStruct --> IterateMembers
    IterateMembers --> QueryMember
    QueryMember --> ParseTokens
    ParseTokens --> ResolveType
    ResolveType --> CreateArray
    CreateArray -->|Yes| GetArray
    CreateArray -->|No| CreateField
    GetArray --> CreateField
    CreateField --> IterateMembers
    IterateMembers -->|Done| SetFields
    SetFields --> ReturnStruct
```

### Example Struct Resolution

For a struct like `struct point { int x; int y; }`, the SDB contains:

```
struct.point = x,y
struct.point.x = int32_t,0,0
struct.point.y = int32_t,4,0
```

The method parses each member, resolves member types recursively, and constructs `TypeField` objects:

| Field | Offset | Type | Array Count |
|-------|--------|------|-------------|
| `x` | 0 | `int32_t` | 0 |
| `y` | 4 | `int32_t` | 0 |

**Sources:** [src/R2TypeFactory.cpp:38-94](), [src/R2TypeFactory.cpp:28-36]()

---

## Enum Type Resolution

Enum types in radare2 are queried using the `r_type_get_enum()` API, which returns an `RList` of `RTypeEnum` members.

### Enum Query Process

```mermaid
graph TB
    Start["queryR2Enum(name)"]
    GetMembers["r_type_get_enum()<br/>from sdb_types"]
    CheckList{"RList<br/>found?"}
    InitVectors["Initialize vectors:<br/>namelist, vallist, assignlist"]
    Iterate["r_list_foreach_cpp<br/>&lt;RTypeEnum&gt;"]
    ParseValue["Parse member->val<br/>to uintb"]
    AddToVectors["Add to:<br/>namelist, vallist, assignlist"]
    CheckEmpty{"Vectors<br/>empty?"}
    CreateEnum["getTypeEnum(name)"]
    AssignValues["TypeEnum::assignValues()<br/>create namemap"]
    SetEnum["setEnumValues(namemap)"]
    FreeList["r_list_free(members)"]
    ReturnEnum["Return TypeEnum*"]
    ReturnNull["Return nullptr"]
    
    Start --> GetMembers
    GetMembers --> CheckList
    CheckList -->|No| ReturnNull
    CheckList -->|Yes| InitVectors
    InitVectors --> Iterate
    Iterate --> ParseValue
    ParseValue --> AddToVectors
    AddToVectors --> Iterate
    Iterate -->|Done| FreeList
    FreeList --> CheckEmpty
    CheckEmpty -->|Yes| ReturnNull
    CheckEmpty -->|No| CreateEnum
    CreateEnum --> AssignValues
    AssignValues --> SetEnum
    SetEnum --> ReturnEnum
```

### Enum Member Processing

Each `RTypeEnum` member contains:
- `name`: Member identifier
- `val`: String representation of value (parsed with `std::stoull`)

All enum values from radare2 have explicit assignments (`assignlist` always contains `true`), as radare2's type system always stores explicit values.

**Sources:** [src/R2TypeFactory.cpp:96-131]()

---

## Typedef Resolution

Typedef resolution follows a two-step process: resolve the target type, then create a typedef wrapper.

### Typedef Query Implementation

```mermaid
graph LR
    Start["queryR2Typedef(name)"]
    QuerySDB["Query SDB for<br/>typedef.{name}"]
    CheckTarget{"Target<br/>found?"}
    ResolveTarget["fromCString(target)<br/>with stackTypes"]
    CheckResolved{"Resolved?"}
    CreateTypedef["getTypedef(resolved, name)"]
    SetName["setName(typedefd, name)<br/>setName(resolved, old_name)"]
    ReturnTypedef["Return Datatype*"]
    ReturnNull["Return nullptr"]
    
    Start --> QuerySDB
    QuerySDB --> CheckTarget
    CheckTarget -->|No| ReturnNull
    CheckTarget -->|Yes| ResolveTarget
    ResolveTarget --> CheckResolved
    CheckResolved -->|No| ReturnNull
    CheckResolved -->|Yes| CreateTypedef
    CreateTypedef --> SetName
    SetName --> ReturnTypedef
```

The method performs special name management to ensure both the typedef and its target type remain accessible in Ghidra's name tree:

1. Create typedef pointing to resolved type
2. `setName(typedefd, name)` - Sets typedef name (removes old name from tree)
3. `setName(resolved, old_name)` - Re-adds target type's name to tree

**Sources:** [src/R2TypeFactory.cpp:133-150]()

---

## Recursion Detection

Type definitions can be recursive (e.g., linked lists with self-referential pointers). `R2TypeFactory` uses a `stackTypes` set to detect and prevent infinite recursion.

### Recursion Detection Mechanism

```mermaid
graph TB
    Entry["Type resolution requested<br/>for type T"]
    CheckStack{"Is T in<br/>stackTypes?"}
    Warn["addWarning('Recursion detected')"]
    ReturnNull["Return nullptr"]
    AddToStack["stackTypes.insert(T)"]
    Resolve["Resolve type T<br/>(may query nested types)"]
    RemoveFromStack["stackTypes.erase(T)<br/>(implicit via scope)"]
    Return["Return Datatype"]
    
    Entry --> CheckStack
    CheckStack -->|Yes| Warn
    Warn --> ReturnNull
    CheckStack -->|No| AddToStack
    AddToStack --> Resolve
    Resolve --> RemoveFromStack
    RemoveFromStack --> Return
```

### Stack Type Propagation

The `stackTypes` set is passed through the resolution chain:

```
findById(name) 
  → findById(name, id, sz, stackTypes={})
    → queryR2(name, stackTypes)
      → queryR2Struct(name, stackTypes)
        → fromCString(memberType, stackTypes)
          → findById(memberType, stackTypes)
```

Each nested type resolution receives the same `stackTypes` reference, ensuring recursion is detected across the entire call chain.

**Sources:** [src/R2TypeFactory.cpp:152-171](), [src/R2TypeFactory.cpp:38-94]()

---

## Integration Points

### R2Architecture Integration

`R2TypeFactory` is owned by `R2Architecture` and requires access to the radare2 core:

```mermaid
graph LR
    R2Arch["R2Architecture"]
    Factory["R2TypeFactory"]
    Core["RCore<br/>(via getCore())"]
    Sdb["Sdb*<br/>(core->anal->sdb_types)"]
    Warnings["addWarning()"]
    
    R2Arch -->|owns| Factory
    Factory -->|arch->getCore()| Core
    Core --> Sdb
    Factory -->|arch->addWarning()| Warnings
```

Key integration methods:

| Method | Purpose |
|--------|---------|
| `arch->getCore()` | Acquire `RCoreLock` and access radare2 core |
| `arch->addWarning(msg)` | Report type resolution warnings to user |

### R2Scope Integration

`R2Scope` uses `R2TypeFactory` when resolving function signatures and variable types. The factory is accessed through the parent `Architecture` object.

**Sources:** [src/R2TypeFactory.cpp:39](), [src/R2TypeFactory.cpp:69](), [src/R2TypeFactory.cpp:91]()

---

## C String Type Parsing (Disabled)

The `fromCString()` method is intended to parse C type strings into `Datatype` objects, but this functionality is currently disabled:

```cpp
#define R2G_USE_CTYPE 0
```

When `R2G_USE_CTYPE` is enabled, the method would use radare2's `RParseCType` API to parse C type declarations. The commented code at [src/R2TypeFactory.cpp:213-264]() shows the intended implementation for handling:

- Identifier types (structs, enums, basic types)
- Pointer types
- Array types
- Union types (with error handling)

Currently, `fromCString()` simply returns `nullptr` when called with the feature disabled.

**Sources:** [src/R2TypeFactory.cpp:8-11](), [src/R2TypeFactory.cpp:188-210]()

---

## Error Handling and Warnings

`R2TypeFactory` handles type resolution failures gracefully by issuing warnings through `R2Architecture::addWarning()` and returning `nullptr`:

| Failure Scenario | Warning Message | Location |
|-----------------|-----------------|----------|
| Recursive type definition | `"Recursion detected while creating type {name}"` | [src/R2TypeFactory.cpp:154]() |
| Member type resolution failure | `"Failed to match type {type} of member {member} in struct {name}"` | [src/R2TypeFactory.cpp:69]() |
| Empty struct | `"Struct {name} has no fields."` | [src/R2TypeFactory.cpp:85]() |
| Struct parsing error | `"Failed to load struct {name} from sdb."` | [src/R2TypeFactory.cpp:91]() |
| Enum loading error | `"Failed to load {name}"` | [src/R2TypeFactory.cpp:128]() |

Warnings appear in radare2's console/log, allowing users to identify type system issues that may affect decompilation quality.

**Sources:** [src/R2TypeFactory.cpp:69](), [src/R2TypeFactory.cpp:85](), [src/R2TypeFactory.cpp:91](), [src/R2TypeFactory.cpp:128](), [src/R2TypeFactory.cpp:154]()

---

## Type Factory Lifecycle

```mermaid
sequenceDiagram
    participant Arch as "R2Architecture"
    participant Factory as "R2TypeFactory"
    participant Ghidra as "TypeFactory<br/>(base)"
    
    Note over Arch,Factory: Construction
    Arch->>Factory: new R2TypeFactory(arch)
    Factory->>Ghidra: TypeFactory(arch)
    Note over Factory: Initialize arch pointer
    
    Note over Arch,Factory: Type Resolution
    loop For each type needed
        Arch->>Factory: findById(name)
        Factory->>Factory: Check base types
        Factory->>Factory: Check r2 types
        Factory-->>Arch: Return Datatype or nullptr
    end
    
    Note over Arch,Factory: Destruction
    Arch->>Factory: ~R2TypeFactory()
    Factory->>Ghidra: ~TypeFactory()
```

The factory is created during `R2Architecture` initialization and persists for the lifetime of the architecture context. It maintains its own cache of resolved types within the base `TypeFactory` infrastructure.

**Sources:** [src/R2TypeFactory.cpp:14-25]()

---

## Limitations and Future Work

### Current Limitations

1. **No C Type Parsing**: The `fromCString()` method is disabled (`R2G_USE_CTYPE = 0`), limiting the ability to parse arbitrary C type declarations
2. **Limited Union Support**: Union types are not supported in the decompiler (see commented code at [src/R2TypeFactory.cpp:219-223]())
3. **No Type Validation**: The factory does not validate type consistency or detect size mismatches between r2 and Ghidra representations
4. **Single-threaded**: Uses `RCoreLock` which serializes access to radare2's core

### Potential Enhancements

- Enable C type string parsing for more flexible type import
- Add type size validation to detect mismatches
- Implement caching to reduce SDB queries
- Support function pointer types
- Handle complex types like volatile/const qualifiers

**Sources:** [src/R2TypeFactory.cpp:8-11](), [src/R2TypeFactory.cpp:188-210]()

---

# Page: Architecture Mapping (ArchMap)

# Architecture Mapping (ArchMap)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ArchMap.cpp](src/ArchMap.cpp)
- [src/ArchMap.h](src/ArchMap.h)

</details>



## Purpose and Scope

The Architecture Mapping system (`ArchMap`) is responsible for translating radare2's architecture configuration to Ghidra-compatible Sleigh processor specification identifiers. This translation enables r2ghidra to correctly initialize Ghidra's decompiler with the appropriate processor semantics for the target binary.

The ArchMap system reads radare2 configuration variables (`asm.arch`, `asm.bits`, `asm.cpu`, `cfg.bigendian`) and binary metadata to construct a Sleigh ID string that uniquely identifies a processor specification. For information about how the Sleigh processor specifications themselves are loaded and used, see [Sleigh Processor Support](#4.4). For information about how the resulting architecture context is used in decompilation, see [Architecture Abstraction (R2Architecture)](#5.3).

Sources: [src/ArchMap.h:1-29](), [src/ArchMap.cpp:1-283]()

---

## Architecture Mapping Flow

The architecture mapping process involves querying radare2's configuration and binary metadata, applying architecture-specific mapping logic, and constructing a Sleigh ID that conforms to Ghidra's specification format.

```mermaid
graph TB
    RCore["RCore"]
    Config["Configuration<br/>asm.arch<br/>asm.bits<br/>asm.cpu<br/>cfg.bigendian"]
    BinInfo["Binary Metadata<br/>RBinInfo<br/>rclass"]
    
    SleighIdFromCore["SleighIdFromCore()"]
    ArchMapLookup["arch_map lookup"]
    ArchMapper["ArchMapper"]
    
    BaseMapper["Mapper Components"]
    ArchMap["arch: Mapper&lt;string&gt;"]
    FlavorMap["flavor: Mapper&lt;string&gt;"]
    BitsMap["bits: Mapper&lt;ut64&gt;"]
    EndianMap["big_endian: Mapper&lt;bool&gt;"]
    
    CompilerFromCore["CompilerFromCore()"]
    CompilerMap["compiler_map"]
    
    SleighID["Sleigh ID String<br/>processor:endian:bits:flavor:compiler"]
    
    RCore --> Config
    RCore --> BinInfo
    RCore --> SleighIdFromCore
    
    SleighIdFromCore --> ArchMapLookup
    Config --> ArchMapLookup
    
    ArchMapLookup --> ArchMapper
    ArchMapper --> BaseMapper
    
    BaseMapper --> ArchMap
    BaseMapper --> FlavorMap
    BaseMapper --> BitsMap
    BaseMapper --> EndianMap
    
    Config --> ArchMap
    Config --> FlavorMap
    Config --> BitsMap
    Config --> EndianMap
    
    ArchMapper --> CompilerFromCore
    BinInfo --> CompilerFromCore
    CompilerFromCore --> CompilerMap
    
    ArchMap --> SleighID
    FlavorMap --> SleighID
    BitsMap --> SleighID
    EndianMap --> SleighID
    CompilerMap --> SleighID
```

**Architecture Mapping Data Flow**

The `SleighIdFromCore()` function serves as the main entry point, querying the `arch_map` registry using `asm.arch` to find the appropriate `ArchMapper`. Each `ArchMapper` contains mapper components that resolve processor name, flavor, bits, and endianness. Compiler information is determined separately via `CompilerFromCore()` by examining the binary format. All components are concatenated into the final Sleigh ID.

Sources: [src/ArchMap.cpp:202-231](), [src/ArchMap.h:14-24]()

---

## Core Components

### Mapper Template System

The mapper system provides a flexible way to specify both constant and dynamic (computed) values for architecture properties. Each mapper can either hold a constant value or a function that computes the value from `RCore`.

```mermaid
classDiagram
    class BaseMapper~T~ {
        -function~T(RCore*)~ func
        +BaseMapper(function)
        +BaseMapper(T constant)
        +Map(RCore*) T
    }
    
    class Mapper~string~ {
        +Mapper(string constant)
        +Mapper(char* constant)
        +Mapper(function)
    }
    
    class Mapper~ut64~ {
        +Mapper(ut64 constant)
        +Mapper(function)
    }
    
    class Mapper~bool~ {
        +Mapper(bool constant)
        +Mapper(function)
    }
    
    class Mapper~int~ {
        +Mapper(int constant)
        +Mapper(function)
    }
    
    BaseMapper~T~ <|-- Mapper~string~
    BaseMapper~T~ <|-- Mapper~ut64~
    BaseMapper~T~ <|-- Mapper~bool~
    BaseMapper~T~ <|-- Mapper~int~
```

**Mapper Template Hierarchy**

The template specializations allow type-safe mapping of different property types. String mappers support both `std::string` and C-string constants for convenience.

Sources: [src/ArchMap.cpp:14-32]()

### ArchMapper Class

The `ArchMapper` class encapsulates all mapping information for a specific architecture, including processor name, flavor variant, bit width, endianness, and instruction size constraints.

| Property | Type | Description |
|----------|------|-------------|
| `arch` | `Mapper<std::string>` | Base processor name (e.g., "ARM", "x86", "MIPS") |
| `flavor` | `Mapper<std::string>` | Variant identifier (e.g., "v7", "v8A", "Real Mode") |
| `bits` | `Mapper<ut64>` | Architecture bit width (16, 32, 64) |
| `big_endian` | `Mapper<bool>` | Endianness specification |
| `minopsz` | `int` | Minimum instruction size in bytes |
| `maxopsz` | `int` | Maximum instruction size in bytes |

The `Map()` method constructs the Sleigh ID by concatenating all mapped components:

```
<arch>:<endian>:<bits>:<flavor>:<compiler>
```

Sources: [src/ArchMap.cpp:41-73]()

### Default Mappers

Two default mappers provide standard behavior for common properties:

- **`big_endian_mapper_default`**: Reads `cfg.bigendian` from radare2 configuration
- **`bits_mapper_default`**: Reads `asm.bits` from radare2 configuration

These defaults are used when an architecture doesn't require custom logic for these properties.

Sources: [src/ArchMap.cpp:34-39]()

---

## Sleigh ID Format

The Sleigh ID is a colon-delimited string with five components:

```
<processor>:<endianness>:<bits>:<flavor>:<compiler>
```

### Component Breakdown

| Component | Example Values | Source |
|-----------|----------------|--------|
| **Processor** | `ARM`, `AARCH64`, `x86`, `MIPS`, `PowerPC` | Mapped from `asm.arch` and potentially `asm.bits` |
| **Endianness** | `LE`, `BE` | From `cfg.bigendian` or architecture-specific logic |
| **Bits** | `16`, `32`, `64` | From `asm.bits` or architecture-specific logic |
| **Flavor** | `default`, `v7`, `v8A`, `Real Mode`, `MC68020` | From `asm.cpu` or architecture-specific logic |
| **Compiler** | `gcc`, `windows`, `clang` | From binary format (`rclass`) |

### Example Sleigh IDs

```
x86:LE:64:default:gcc           # 64-bit x86 Linux
x86:LE:32:default:windows       # 32-bit x86 Windows
x86:LE:16:Real Mode:gcc         # 16-bit x86 real mode
ARM:LE:32:v7:gcc                # 32-bit ARM v7
AARCH64:LE:64:v8A:clang         # 64-bit ARM v8 (macOS)
MIPS:BE:32:default:gcc          # 32-bit MIPS big-endian
PowerPC:BE:64:default:gcc       # 64-bit PowerPC big-endian
```

Sources: [src/ArchMap.cpp:66-72]()

---

## Architecture Registry

The `arch_map` is a static registry mapping radare2 architecture names to `ArchMapper` instances. This table shows the supported architectures and their mapping characteristics:

| asm.arch | Processor | Default Bits | Default Endian | Special Logic |
|----------|-----------|--------------|----------------|---------------|
| `x86` | `x86` | Variable | LE | Real Mode flavor for 16-bit |
| `arm` | `ARM`/`AARCH64` | 32/64 | Variable | Switches processor based on bits |
| `mips` | `MIPS` | Variable | Variable | Standard mapping |
| `ppc` | `PowerPC` | Variable | Variable | Standard mapping |
| `riscv` | `RISCV` | Variable | Variable | Standard mapping |
| `m68k` | `68000` | 32 | LE | CPU-specific flavors (68020, 68030, Coldfire) |
| `tricore` | `tricore` | 32 | BE | CPU-specific flavors (tc29x, tc172x, tc176x) |
| `avr` | `avr8`/`avr32a` | 16/32 | LE | Switches processor based on bits |
| `sparc` | `sparc` | Variable | Variable | Standard mapping |
| `dalvik` | `Dalvik` | 32 | LE | Android bytecode |
| `java` | `JVM` | Variable | BE | Java bytecode |
| `6502` | `6502` | 16 | LE | Classic 8-bit processor |
| `z80` | `z80` | 8 | LE | Classic 8-bit processor |

Sources: [src/ArchMap.cpp:83-178]()

### Architecture Entry Structure

Each entry in `arch_map` follows this pattern:

```cpp
{ "arch_name", {
    arch_mapper,
    flavor_mapper,
    bits_mapper,
    big_endian_mapper,
    minopsz,
    maxopsz
}}
```

Simple architectures use constant values:

```cpp
{ "dalvik", { "Dalvik", "default", 32, false, 2, 10 }}
```

Complex architectures use lambda functions for dynamic mapping:

```cpp
{ "arm", {
    CUSTOM_BASEID((RCore *core) {
        return BITS == 64 ? "AARCH64" : "ARM";
    }),
    CUSTOM_FLAVOR((RCore *core) {
        return BITS == 64 ? "v8A" : "v7";
    }),
    // ... additional parameters
}}
```

Sources: [src/ArchMap.cpp:83-178]()

---

## Custom Mapping Logic

Several architectures require dynamic mapping based on runtime configuration. These examples demonstrate the flexibility of the mapper system.

### x86 Architecture: Real Mode Detection

The x86 architecture uses different processor flavors based on bit width:

```mermaid
graph LR
    asmarch["asm.arch = x86"]
    asmbits["asm.bits"]
    
    check16{"bits == 16?"}
    realmode["flavor = Real Mode"]
    default["flavor = default"]
    
    sleighid16["x86:LE:16:Real Mode:compiler"]
    sleighid32["x86:LE:32:default:compiler"]
    sleighid64["x86:LE:64:default:compiler"]
    
    asmarch --> check16
    asmbits --> check16
    
    check16 -->|"Yes"| realmode
    check16 -->|"No"| default
    
    realmode --> sleighid16
    default --> sleighid32
    default --> sleighid64
```

**x86 Real Mode Detection Logic**

Sources: [src/ArchMap.cpp:84-89]()

### ARM Architecture: 32-bit vs 64-bit

ARM uses completely different processor identifiers and flavors based on bit width:

| asm.bits | Processor | Flavor | Result |
|----------|-----------|--------|--------|
| 32 | `ARM` | `v7` | `ARM:LE:32:v7:gcc` |
| 64 | `AARCH64` | `v8A` | `AARCH64:LE:64:v8A:gcc` |

The mapping uses custom lambdas for both processor and flavor:

Sources: [src/ArchMap.cpp:146-157]()

### m68k Architecture: CPU Variant Flavors

The m68k architecture maps `asm.cpu` values to specific Sleigh flavors:

| asm.cpu | Sleigh Flavor | Notes |
|---------|---------------|-------|
| `68020` | `MC68020` | Motorola 68020 variant |
| `68030` | `MC68030` | Motorola 68030 variant |
| `68060` | `Coldfire` | Maps to Coldfire (may not be accurate) |
| (other) | `default` | Generic 68000 |

Sources: [src/ArchMap.cpp:116-133]()

### TriCore Architecture: CPU-Specific Variants

TriCore supports multiple CPU variants via `asm.cpu`:

| asm.cpu | Sleigh Flavor |
|---------|---------------|
| `tc29x` | `tc29x` |
| `tc172x` | `tc172x` |
| `tc176x` | `tc176x` |
| (other) | `default` |

Sources: [src/ArchMap.cpp:134-145]()

---

## Compiler Detection

The compiler component of the Sleigh ID is determined by examining the binary format class (`rclass` field in `RBinInfo`). This helps Ghidra select appropriate calling conventions and ABI specifications.

### Compiler Mapping Table

| Binary Format (rclass) | Compiler ID | Typical Usage |
|------------------------|-------------|---------------|
| `elf` | `gcc` | Linux, Unix, embedded systems |
| `pe` | `windows` | Windows executables and DLLs |
| `mach0` | `clang` | macOS and iOS binaries |

### Compiler Detection Flow

```mermaid
graph TB
    Core["RCore"]
    BinInfo["r_bin_get_info()"]
    CheckInfo{"info && info->rclass?"}
    CompilerMap["compiler_map lookup"]
    DefaultGCC["Return 'gcc'"]
    EmptyString["Return ''"]
    Result["Compiler string"]
    
    Core --> BinInfo
    BinInfo --> CheckInfo
    
    CheckInfo -->|"No"| EmptyString
    CheckInfo -->|"Yes"| CompilerMap
    
    CompilerMap -->|"Found"| Result
    CompilerMap -->|"Not Found"| EmptyString
    
    Core -->|"nullptr"| DefaultGCC
    DefaultGCC --> Result
    EmptyString --> Result
```

**Compiler Detection Logic in CompilerFromCore()**

The function returns an empty string if the binary format is unknown, allowing the default to be selected by Ghidra. If `RCore` is null, it defaults to "gcc".

Sources: [src/ArchMap.cpp:180-200]()

---

## Main Entry Points

### SleighIdFromCore()

The primary function for obtaining a Sleigh ID from the current radare2 configuration.

**Process Flow:**

1. **Language Collection**: Calls `R2Architecture::collectSpecFiles()` to discover available processor specifications
2. **Language Descriptions**: Retrieves `LanguageDescription` list via `getLanguageDescriptions()`
3. **Architecture Check**: Examines `asm.arch` configuration
4. **Special Case**: If `asm.arch == "r2ghidra"`, delegates to `SleighIdFromSleighAsmConfig()` for explicit Sleigh configuration
5. **Standard Mapping**: Otherwise, looks up `asm.arch` in `arch_map` and calls `ArchMapper::Map()`
6. **Error Handling**: Throws `LowlevelError` if architecture is not found in registry

Sources: [src/ArchMap.cpp:202-231]()

### SleighIdFromSleighAsmConfig()

Handles Sleigh ID construction when using r2ghidra's dedicated Sleigh assembly plugin (when `asm.arch == "r2ghidra"`).

**Behavior:**

1. **Complete ID Check**: If `asm.cpu` contains a colon (`:`) and has text after it, returns it verbatim as a complete Sleigh ID
2. **Registry Fallback**: Attempts to look up `asm.cpu` in `arch_map` for known architectures
3. **Short Form Search**: Searches `LanguageDescription` list for a processor matching the CPU name, constructing a Sleigh ID from explicit configuration parameters
4. **Passthrough**: If no match found, returns the CPU string unchanged

This function enables direct specification of Sleigh IDs via `asm.cpu` when more precise control is needed.

Sources: [src/ArchMap.cpp:259-282]()

### Architecture Info Query (ai)

The `ai()` function provides architecture information queries for the analysis plugin:

**Supported Queries:**

| Query Constant | Return Value |
|----------------|--------------|
| `R_ARCH_INFO_MINOP_SIZE` / `R_ARCH_INFO_MIN_OP_SIZE` | Minimum instruction size |
| `R_ARCH_INFO_MAXOP_SIZE` / `R_ARCH_INFO_MAX_OP_SIZE` | Maximum instruction size |

These values are used by radare2's analysis framework to determine instruction boundaries and optimize disassembly.

Sources: [src/ArchMap.cpp:233-257]()

---

## Integration with R2Architecture

The ArchMap system is used by `R2Architecture` during initialization to configure the Ghidra decompiler with the correct processor specification.

```mermaid
sequenceDiagram
    participant R2Arch as "R2Architecture"
    participant ArchMap as "SleighIdFromCore()"
    participant CollectSpec as "collectSpecFiles()"
    participant ArchMapReg as "arch_map registry"
    participant CompDetect as "CompilerFromCore()"
    participant Sleigh as "SleighArchitecture"
    
    R2Arch->>ArchMap: Get Sleigh ID
    ArchMap->>CollectSpec: Discover spec files
    CollectSpec-->>ArchMap: Available languages
    
    ArchMap->>ArchMapReg: Lookup asm.arch
    ArchMapReg-->>ArchMap: ArchMapper
    
    ArchMap->>CompDetect: Determine compiler
    CompDetect-->>ArchMap: Compiler string
    
    ArchMap-->>R2Arch: Sleigh ID string
    
    R2Arch->>Sleigh: Initialize with Sleigh ID
    Sleigh-->>R2Arch: Configured architecture
```

**Architecture Initialization Sequence**

The `R2Architecture` constructor calls `SleighIdFromCore()` early in its initialization to determine which processor specification to load. The resulting Sleigh ID is passed to Ghidra's `SleighArchitecture` to configure instruction decoding, P-code generation, and decompilation semantics.

Sources: [src/ArchMap.h:14-19]()

---

## Adding New Architectures

To add support for a new architecture, create an entry in the `arch_map` with appropriate mapping logic.

### Simple Architecture Example

For architectures with fixed properties:

```cpp
{ "newarch", {
    "NewArchProcessor",    // Processor name
    "default",            // Flavor
    32,                   // Bits
    true,                 // Big endian
    4,                    // Min instruction size
    4                     // Max instruction size
}}
```

### Complex Architecture Example

For architectures requiring dynamic configuration:

```cpp
{ "newarch", {
    CUSTOM_BASEID((RCore *core) {
        // Select processor based on configuration
        return (BITS == 64) ? "NewArch64" : "NewArch32";
    }),
    CUSTOM_FLAVOR((RCore *core) {
        // Select flavor based on asm.cpu
        const char *cpu = r_config_get(core->config, "asm.cpu");
        if (cpu && strcmp(cpu, "variant1") == 0) {
            return "variant1";
        }
        return "default";
    }),
    CUSTOM_BITS((RCore *core) {
        return BITS;
    }),
    big_endian_mapper_default,
    minopsz_value,
    maxopsz_value
}}
```

### Requirements

1. **Sleigh Specifications**: Corresponding `.sla`, `.pspec`, `.cspec`, and `.ldefs` files must exist in `SLEIGHHOME`
2. **Processor Name**: Must match the processor name in Ghidra's language definitions
3. **Flavor**: Must correspond to a defined compiler spec variant
4. **Testing**: Verify the mapping produces valid Sleigh IDs that can be loaded by Ghidra

Sources: [src/ArchMap.cpp:83-178]()

---

## Architecture-Specific Constants

The header defines several preprocessor macros for convenience in mapper definitions:

| Macro | Expansion | Purpose |
|-------|-----------|---------|
| `BITS` | `r_config_get_i(core->config, "asm.bits")` | Read current bit width |
| `CUSTOM_BASEID(lambda)` | `std::function<std::string(RCore *)>(lambda)` | Define processor mapper |
| `CUSTOM_FLAVOR(lambda)` | `std::function<std::string(RCore *)>(lambda)` | Define flavor mapper |
| `CUSTOM_BITS(lambda)` | `std::function<ut64(RCore *)>(lambda)` | Define bits mapper |

These macros reduce boilerplate when defining custom mapping logic in the `arch_map` registry.

Sources: [src/ArchMap.cpp:75-80]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [COPYING](COPYING)
- [configure](configure)
- [configure.acr](configure.acr)
- [meson.build](meson.build)
- [src/Makefile](src/Makefile)

</details>



This document describes the build infrastructure for r2ghidra, including the supported build systems, dependency management, compilation targets, and installation procedures. The build system is responsible for compiling r2ghidra's C++ sources, linking against Ghidra's native decompiler libraries and radare2, and producing the final plugin binaries.

For information about the CI/CD pipeline and automated builds, see [CI/CD Pipeline](#6.4). For platform-specific installation instructions, see [Platform-Specific Setup](#2.2).

---

## Build System Overview

r2ghidra supports three distinct build systems to accommodate different development environments and packaging requirements:

| Build System | Primary Use Case | Status |
|--------------|-----------------|---------|
| **Meson** | Modern cross-platform builds, Windows MSVC | Primary |
| **ACR/Make** | Traditional Unix-like systems, packaging | Active |
| **CMake** | Alternative cross-platform option | Limited |

The dual Meson/ACR approach provides flexibility: Meson offers superior cross-platform support and MSVC integration, while ACR/Make provides a traditional autoconf-like experience for Unix users and package maintainers.

**Sources:** [meson.build:1-122](), [configure.acr:1-27](), [src/Makefile:1-126]()

---

## Build System Architecture

```mermaid
graph TB
    subgraph "Build Configuration"
        MesonBuild["meson.build<br/>Main build definition"]
        ConfigureACR["configure.acr<br/>ACR template"]
        ConfigureScript["configure<br/>Generated shell script"]
        SrcMakefile["src/Makefile<br/>Build rules"]
    end
    
    subgraph "Source Organization"
        R2GhidraSources["R2Architecture.cpp<br/>R2LoadImage.cpp<br/>R2Scope.cpp<br/>R2TypeFactory.cpp<br/>etc."]
        PluginSources["anal_ghidra.cpp<br/>core_ghidra.cpp<br/>anal_ghidra_plugin.c<br/>core_ghidra_plugin.c"]
    end
    
    subgraph "Dependency Management"
        Subprojects["Git Submodules"]
        GhidraNative["ghidra-native<br/>libdecomp_static.a<br/>slgh_static.a"]
        Pugixml["pugixml<br/>XML parsing"]
        Zlib["zlib<br/>Compression"]
    end
    
    subgraph "Dependency Detection"
        PkgConfig["pkg-config / pkgconf"]
        R2Detection["radare2 -H queries<br/>R2_LIBR_PLUGINS<br/>R2_USER_PLUGINS<br/>R2_PREFIX"]
    end
    
    subgraph "Build Outputs"
        CorePlugin["core_r2ghidra.so/.dylib/.dll<br/>Main plugin binary"]
        SleighC["sleighc<br/>Optional tool"]
        ConfigH["config.h<br/>Version info"]
    end
    
    MesonBuild --> R2GhidraSources
    MesonBuild --> PluginSources
    ConfigureACR --> ConfigureScript
    ConfigureScript --> SrcMakefile
    SrcMakefile --> R2GhidraSources
    SrcMakefile --> PluginSources
    
    MesonBuild --> GhidraNative
    MesonBuild --> Pugixml
    MesonBuild --> Zlib
    SrcMakefile --> GhidraNative
    SrcMakefile --> Pugixml
    
    MesonBuild --> PkgConfig
    ConfigureScript --> PkgConfig
    ConfigureScript --> R2Detection
    
    R2GhidraSources --> CorePlugin
    PluginSources --> CorePlugin
    GhidraNative --> CorePlugin
    Pugixml --> CorePlugin
    Zlib --> CorePlugin
    
    MesonBuild --> ConfigH
    ConfigureScript --> ConfigH
```

**Sources:** [meson.build:1-122](), [configure.acr:1-27](), [src/Makefile:1-126]()

---

## Meson Build System

### Configuration

The Meson build is defined in `meson.build` at the repository root. It declares the project with C++14 as the minimum standard:

[meson.build:1-8]()

The version is synchronized with the ACR configuration at `6.0.2`.

### Source Organization

r2ghidra sources are organized into two primary groups:

**Core r2ghidra Sources** (common components):
[meson.build:10-24]()

**Plugin Sources** (radare2 integration):
[meson.build:97-104]()

### Dependency Resolution

#### radare2 Detection

Meson detects the radare2 plugin directory by executing radare2 at configure time:

[meson.build:30-36]()

This determines where the compiled plugin will be installed.

#### Platform-Specific radare2 Linking

For MSVC on Windows, Meson manually links individual radare2 libraries since pkg-config may not be available:

[meson.build:39-64]()

On Unix-like systems, Meson uses the standard pkg-config dependency:

[meson.build:65-67]()

#### Subproject Dependencies

Meson handles dependencies through subprojects using the `subproject()` function:

**zlib** (with fallback to bundled version):
[meson.build:80-85]()

**ghidra-native** (Ghidra decompiler libraries):
[meson.build:88-93]()

**pugixml** (XML parsing):
[meson.build:95]()

### Build Target

The main build target is the shared library plugin:

[meson.build:112-120]()

Key aspects:
- Links with `libdecomp_static` from ghidra-native
- Includes Ghidra and r2ghidra headers
- Depends on r_core, zlib, and pugixml
- Installs to the detected radare2 plugin directory

### Version Configuration

Meson generates `config.h` from the template:

[meson.build:69-76]()

**Sources:** [meson.build:1-122]()

---

## ACR/Make Build System

### ACR Configuration

ACR (AutoConf Replacement) provides an autoconf-like configuration experience. The configuration template is defined in `configure.acr`:

[configure.acr:1-27]()

Key configuration checks:
- `LANG_CXX!` - Requires C++ compiler
- `PKGCFG!` - Checks for r_core, r_asm, r_anal via pkg-config
- `CHKPRG!` - Verifies git and r2 are available
- `EXEC!` - Executes radare2 to query installation paths

### Generated Configure Script

The `configure` shell script is generated from `configure.acr` using the ACR tool:

[configure:1-6]()

The configure script:
1. Detects the build/host/target system
2. Searches for required tools (C++ compiler, pkg-config, git, r2)
3. Queries radare2 for plugin directories using `-H` flags
4. Generates `config.mk` and `config.h` with detected values

### Makefile Build Rules

The main Makefile in `src/Makefile` defines the build process:

#### Source Variables

[src/Makefile:6-26]()

#### Dependency Handling

The Makefile includes `deps.mk` from the ghidra subdirectory:

[src/Makefile:4]()

And references pugixml sources:

[src/Makefile:28-35]()

#### Compilation Flags

[src/Makefile:43-57]()

Notable flags:
- `-DR2GHIDRA_SLEIGHHOME_DEFAULT` sets the default Sleigh directory
- `-fPIC` enables position-independent code for shared libraries
- C++11 standard required

#### Build Targets

**Main plugin target:**
[src/Makefile:83-85]()

**Additional targets:**
- `clean` - Removes build artifacts
- `plugins` - Builds plugin and runs code signing
- `asan` - Builds with AddressSanitizer for debugging
- `sign`/`macsign` - Code signs the binary on macOS

#### Installation Targets

[src/Makefile:103-125]()

Installation targets:
- `install` - System-wide installation to `$(PLUGDIR)`
- `user-install` - User-local installation to `$(R2_USER_PLUGINS)`
- `uninstall` / `user-uninstall` - Removal targets

**Sources:** [configure.acr:1-27](), [configure:1-568](), [src/Makefile:1-126]()

---

## Dependency Management

### Dependency Hierarchy

```mermaid
graph TB
    subgraph "External Dependencies"
        R2["radare2<br/>Required via pkg-config"]
        Git["git<br/>Required for submodules"]
        PkgConfig["pkg-config/pkgconf<br/>Dependency detection"]
    end
    
    subgraph "Git Submodules"
        GhidraNativeRepo["ghidra-native<br/>Git submodule"]
        PugixmlRepo["pugixml<br/>Git submodule"]
        ZlibRepo["zlib<br/>Git submodule"]
    end
    
    subgraph "Build Libraries"
        LibDecomp["libdecomp_static.a<br/>Ghidra decompiler"]
        SlghStatic["slgh_static.a<br/>Sleigh engine"]
        PugixmlLib["pugixml.o<br/>XML parser"]
        ZlibLib["zlib<br/>Compression"]
    end
    
    subgraph "r2ghidra Plugin"
        CorePlugin["core_r2ghidra.so"]
    end
    
    R2 --> CorePlugin
    Git --> GhidraNativeRepo
    Git --> PugixmlRepo
    Git --> ZlibRepo
    
    GhidraNativeRepo --> LibDecomp
    GhidraNativeRepo --> SlghStatic
    PugixmlRepo --> PugixmlLib
    ZlibRepo --> ZlibLib
    
    LibDecomp --> CorePlugin
    SlghStatic --> CorePlugin
    PugixmlLib --> CorePlugin
    ZlibLib --> CorePlugin
    
    PkgConfig --> R2
```

**Sources:** [meson.build:30-95](), [configure.acr:6-21](), [src/Makefile:4-35]()

### radare2 Dependencies

The build system requires several radare2 libraries, detected via pkg-config:

**Required packages:**
- `r_core` - Core radare2 functionality
- `r_asm` - Assembly/disassembly
- `r_anal` - Analysis framework

**MSVC-specific libraries** (when pkg-config unavailable):
[meson.build:51-63]()

### Subproject Dependencies

#### ghidra-native

The ghidra-native submodule provides Ghidra's decompiler and Sleigh engine as static libraries. Meson extracts these components:

[meson.build:88-93]()

Variables obtained:
- `ghidra_incs` - Include directories
- `libdecomp_static` - Static decompiler library
- `slgh_static` - Static Sleigh library

#### pugixml

Lightweight XML parser used for processing decompiled code output:

[meson.build:95]()
[src/Makefile:28-35]()

#### zlib

Compression library with fallback to bundled version:

[meson.build:80-85]()

**Sources:** [meson.build:30-95](), [configure.acr:9-21](), [src/Makefile:4-35]()

---

## Build Configuration and Detection

### radare2 Path Detection

Both build systems query radare2 to discover installation paths:

**Meson approach:**
[meson.build:30-36]()

**ACR approach:**
[configure.acr:18-20]()

These commands extract:
- `R2_PREFIX` - radare2 installation prefix
- `R2_USER_PLUGINS` - User plugin directory (`~/.local/share/radare2/plugins`)
- `R2_LIBR_PLUGINS` - System plugin directory (`/usr/lib/radare2/plugins`)

### Compiler Detection

**ACR/configure checks:**
[configure:326-343]()

The configure script:
1. Checks for a C++ compiler (with cross-compilation support)
2. Verifies the compiler can create executables
3. Tests the C preprocessor
4. Detects the host system type

### pkg-config Detection

[configure:380-412]()

The script searches for either `pkg-config` or `pkgconf` and verifies required packages are available.

**Sources:** [meson.build:30-36](), [configure.acr:9-20](), [configure:315-451]()

---

## Build Outputs and Installation

### Build Products

| Output | Description | Installation Path |
|--------|-------------|-------------------|
| `core_r2ghidra.so` (Linux) | Main plugin shared library | `$(R2_LIBR_PLUGINS)` or `$(R2_USER_PLUGINS)` |
| `core_r2ghidra.dylib` (macOS) | Main plugin shared library | `$(R2_LIBR_PLUGINS)` or `$(R2_USER_PLUGINS)` |
| `core_r2ghidra.dll` (Windows) | Main plugin DLL | `$(R2_LIBR_PLUGINS)` or `$(R2_USER_PLUGINS)` |
| `sleighc` | Optional Sleigh compiler tool | `$(BINDIR)` |
| `config.h` | Version configuration header | Build directory |

### Installation Paths

```mermaid
graph LR
    subgraph "Installation Modes"
        SystemInstall["System Install<br/>make install"]
        UserInstall["User Install<br/>make user-install"]
    end
    
    subgraph "System Paths"
        SysPlugins["R2_LIBR_PLUGINS<br/>/usr/lib/radare2/plugins"]
        SysBin["BINDIR<br/>/usr/bin"]
    end
    
    subgraph "User Paths"
        UserPlugins["R2_USER_PLUGINS<br/>~/.local/share/radare2/plugins"]
        UserBin["R2PM_BINDIR<br/>~/.local/share/radare2/prefix/bin"]
    end
    
    SystemInstall --> SysPlugins
    SystemInstall --> SysBin
    UserInstall --> UserPlugins
    UserInstall --> UserBin
```

### System Installation

[src/Makefile:103-113]()

System installation:
1. Installs `sleighc` to `$(BINDIR)`
2. Copies plugin to `$(PLUGDIR)` (defaults to `R2_LIBR_PLUGINS`)
3. Removes legacy `asm_*` and `anal_*` plugin variants
4. Code signs binaries on macOS

### User Installation

[src/Makefile:119-122]()

User installation:
1. Removes legacy plugin variants
2. Installs to `R2_USER_PLUGINS` instead of system directory
3. Installs `sleighc` to r2pm's bin directory

User installation is preferred for development and testing as it doesn't require root privileges.

**Sources:** [src/Makefile:59-125](), [meson.build:112-120]()

---

## Platform-Specific Handling

### Windows (MSVC)

Meson provides special handling for Microsoft Visual C++:

[meson.build:39-64]()

Windows-specific considerations:
- Defines `_WINDOWS`, `_WIN32`, `ZLIB_WINAPI` preprocessor macros
- Manually includes radare2 headers from `radare2/include/libr`
- Links individual radare2 libraries instead of using pkg-config
- Searches for libraries in `radare2\lib` and `C:\radare2\lib`

### macOS

**Code Signing:**
[src/Makefile:91-96]()

macOS builds automatically code sign the plugin using the `codesign` tool if available. This is required for the plugin to load on modern macOS versions with System Integrity Protection.

**Library Extension:**
[src/Makefile:59]()

The build system queries radare2 for the correct library extension (`.dylib` on macOS).

### Linux

Linux builds use standard shared library conventions (`.so` extension) and rely on pkg-config for dependency detection. No special handling is required beyond standard Unix conventions.

**Sources:** [meson.build:39-67](), [src/Makefile:59-96]()

---

## Build Flags and Options

### Compiler Flags

#### C/C++ Standards

[meson.build:7]()
[src/Makefile:54]()

Minimum standards:
- C11 for C code
- C++14 for Meson builds
- C++11 for Makefile builds

#### Warning and Debug Flags

[src/Makefile:44-52]()

Notable flags:
- `-fPIC` - Position-independent code for shared libraries
- `-Wshadow` - Warn about variable shadowing
- `-w` - Suppress warnings from dependencies

#### Preprocessor Defines

The Sleigh home directory is configured at compile time:

[src/Makefile:43]()

This defines where r2ghidra searches for Sleigh processor specifications by default.

### Build Variants

#### Debug Builds

Uncomment these lines for debug builds:

[src/Makefile:50-52]()

#### AddressSanitizer Builds

[src/Makefile:79-81]()

The `asan` target builds with AddressSanitizer enabled and automatically installs to user plugins for testing.

**Sources:** [meson.build:7-8](), [src/Makefile:43-81]()

---

## Build Process Flow

### Meson Build Flow

```mermaid
graph TB
    Setup["meson setup build"]
    Compile["meson compile -C build"]
    Install["meson install -C build"]
    
    Setup --> DetectR2["Query radare2 paths"]
    Setup --> ConfigSubprojects["Configure subprojects:<br/>ghidra-native<br/>pugixml<br/>zlib"]
    Setup --> GenConfigH["Generate config.h"]
    
    DetectR2 --> Compile
    ConfigSubprojects --> BuildGhidra["Build libdecomp_static.a<br/>slgh_static.a"]
    ConfigSubprojects --> BuildPugixml["Build pugixml.o"]
    ConfigSubprojects --> BuildZlib["Build zlib"]
    
    BuildGhidra --> Compile
    BuildPugixml --> Compile
    BuildZlib --> Compile
    GenConfigH --> Compile
    
    Compile --> CompileSources["Compile r2ghidra sources:<br/>R2Architecture.cpp<br/>R2Scope.cpp<br/>etc."]
    Compile --> CompilePlugins["Compile plugin sources:<br/>anal_ghidra.cpp<br/>core_ghidra.cpp"]
    
    CompileSources --> LinkPlugin["Link core_r2ghidra.so"]
    CompilePlugins --> LinkPlugin
    BuildGhidra --> LinkPlugin
    BuildPugixml --> LinkPlugin
    BuildZlib --> LinkPlugin
    
    LinkPlugin --> Install
    Install --> CopyPlugin["Copy to R2_LIBR_PLUGINS"]
```

**Sources:** [meson.build:1-122]()

### Make Build Flow

```mermaid
graph TB
    Configure["./configure"]
    Make["make"]
    Install["make install / user-install"]
    
    Configure --> CheckCompiler["Check C++ compiler"]
    Configure --> CheckTools["Check git, r2, pkg-config"]
    Configure --> CheckPkgs["Verify r_core, r_asm, r_anal"]
    Configure --> QueryR2["Query R2_PREFIX<br/>R2_USER_PLUGINS<br/>R2_LIBR_PLUGINS"]
    
    CheckCompiler --> GenConfig["Generate config.mk<br/>config.h<br/>Makefile"]
    CheckTools --> GenConfig
    CheckPkgs --> GenConfig
    QueryR2 --> GenConfig
    
    GenConfig --> Make
    Make --> BuildPugixml["Build pugixml.o"]
    Make --> BuildGhidra["Build Ghidra objects<br/>(via deps.mk)"]
    Make --> BuildR2Ghidra["Build r2ghidra objects"]
    Make --> BuildPlugins["Build plugin objects"]
    
    BuildPugixml --> Link["Link core_ghidra.so"]
    BuildGhidra --> Link
    BuildR2Ghidra --> Link
    BuildPlugins --> Link
    
    Link --> Sign["Code sign (macOS)"]
    Sign --> Install
    Install --> CopyFiles["Copy plugin to PLUGDIR<br/>Copy sleighc to BINDIR"]
```

**Sources:** [configure.acr:1-27](), [configure:1-568](), [src/Makefile:1-126]()

---

## Common Build Commands

### Meson

```bash
# Setup build directory
meson setup build

# Compile
meson compile -C build

# Install system-wide
sudo meson install -C build

# Install to user directory
meson install -C build --destdir ~/.local
```

### ACR/Make

```bash
# Configure
./configure

# Build
make -j$(nproc)

# Install system-wide
sudo make install

# Install to user directory
make user-install

# Clean
make clean
```

### Platform-Specific Examples

**Windows (Meson + MSVC):**
```bash
meson setup build --backend=vs
meson compile -C build
meson install -C build
```

**macOS (Make):**
```bash
./configure
make -j$(sysctl -n hw.ncpu)
make user-install
```

**Linux (Meson):**
```bash
meson setup build --prefix=/usr
ninja -C build
sudo ninja -C build install
```

**Sources:** [meson.build:1-122](), [src/Makefile:1-126]()

---

# Page: Build System Overview

# Build System Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [COPYING](COPYING)
- [configure](configure)
- [configure.acr](configure.acr)
- [meson.build](meson.build)
- [src/Makefile](src/Makefile)

</details>



This document provides a comprehensive overview of r2ghidra's build infrastructure. It compares the three supported build systems (Meson, ACR/Make, and CMake), explains their architecture, and provides guidance on selecting the appropriate build system for different use cases.

For detailed instructions on using specific build systems, see [Meson Build](#6.2) and [ACR/Make Build](#6.3). For information about the CI/CD pipeline and automated builds, see [CI/CD Pipeline](#6.4).

## Purpose and Scope

r2ghidra supports three distinct build systems to accommodate different development environments and platform requirements. This page explains the role and design of each build system, their integration with external dependencies, and the artifacts they produce. The goal is to help developers and packagers choose the most appropriate build system for their needs.

## Build System Comparison

r2ghidra provides three build system options, each with distinct characteristics and use cases:

| Build System | Primary Files | Best For | Platform Support | Dependency Handling |
|--------------|--------------|----------|------------------|---------------------|
| **Meson** | [meson.build:1-122]() | Modern development, cross-platform builds, CI/CD | Linux, macOS, Windows (MSVC) | Automatic via subprojects and pkg-config |
| **ACR/Make** | [configure.acr:1-27](), [src/Makefile:1-126]() | Traditional Unix workflows, system integration | Linux, macOS, BSD | Manual via pkg-config and git submodules |
| **CMake** | Not in repository | Third-party packaging (experimental) | Cross-platform | Varies by packager implementation |

**Sources:** [meson.build:1-8](), [configure.acr:1-4]()

## Build System Architecture

The following diagram illustrates how each build system orchestrates the compilation process:

```mermaid
graph TB
    subgraph "Meson Build System"
        MesonBuild["meson.build<br/>Project Definition"]
        MesonConfigure["meson setup<br/>Configuration Phase"]
        MesonCompile["ninja/meson compile<br/>Build Phase"]
        
        MesonBuild --> MesonConfigure
        MesonConfigure --> MesonCompile
    end
    
    subgraph "ACR/Make Build System"
        ConfigureACR["configure.acr<br/>Build Template"]
        ACRGenerate["./configure<br/>Script Generation"]
        ConfigMK["config.mk<br/>Generated Config"]
        SrcMakefile["src/Makefile<br/>Build Rules"]
        MakeCompile["make<br/>Build Execution"]
        
        ConfigureACR --> ACRGenerate
        ACRGenerate --> ConfigMK
        ConfigMK --> SrcMakefile
        SrcMakefile --> MakeCompile
    end
    
    subgraph "Common Dependencies"
        R2Core["radare2<br/>r_core pkg-config"]
        GhidraNative["ghidra-native<br/>subproject/submodule"]
        PugiXML["pugixml<br/>subproject/submodule"]
        ZLib["zlib<br/>system or subproject"]
    end
    
    subgraph "Build Artifacts"
        CorePlugin["core_r2ghidra.so/dylib/dll<br/>Main Plugin"]
        SleighC["sleighc<br/>Sleigh Compiler Tool"]
    end
    
    MesonCompile --> CorePlugin
    MesonCompile --> SleighC
    MakeCompile --> CorePlugin
    MakeCompile --> SleighC
    
    MesonConfigure --> R2Core
    MesonConfigure --> GhidraNative
    MesonConfigure --> PugiXML
    MesonConfigure --> ZLib
    
    ACRGenerate --> R2Core
    SrcMakefile --> GhidraNative
    SrcMakefile --> PugiXML
    SrcMakefile --> ZLib
```

**Sources:** [meson.build:1-122](), [configure.acr:1-27](), [src/Makefile:1-126]()

## Meson Build System

Meson is the recommended build system for modern development and provides the most streamlined build experience.

### Configuration and Build Flow

The Meson build system uses a declarative configuration defined in [meson.build:1-122](). The build process follows these phases:

1. **Project Definition** ([meson.build:1-8]()): Defines project metadata, version `6.0.2`, and language requirements (C11, C++14)
2. **Dependency Resolution** ([meson.build:66-95]()): Locates radare2 via pkg-config, manages subprojects for ghidra-native, pugixml, and zlib
3. **Plugin Directory Detection** ([meson.build:30-36]()): Automatically determines radare2 plugin installation directory using `radare2 -HR2_LIBR_PLUGINS`
4. **Library Compilation** ([meson.build:112-120]()): Builds shared library `core_r2ghidra` linking all components

### Source Organization

The Meson build compiles sources in logical groups:

```mermaid
graph LR
    subgraph "r2ghidra_sources"
        R2Arch["R2Architecture.cpp"]
        R2Load["R2LoadImage.cpp"]
        R2Scope["R2Scope.cpp"]
        R2Type["R2TypeFactory.cpp"]
        ArchMap["ArchMap.cpp"]
        SleighAsm["SleighAsm.cpp"]
        Other["+ 8 more files"]
    end
    
    subgraph "r2ghidra_core_sources"
        AnalPlugin["anal_ghidra_plugin.c"]
        AnalGhidra["anal_ghidra.cpp"]
        CorePlugin["core_ghidra_plugin.c"]
        CoreGhidra["core_ghidra.cpp"]
    end
    
    subgraph "External Dependencies"
        LibDecomp["libdecomp_static.a<br/>from ghidra-native"]
        SlghStatic["slgh_static.a<br/>from ghidra-native"]
        PugiDep["pugixml_dep"]
        ZLibDep["zlib_dep"]
    end
    
    r2ghidra_sources --> r2ghidra_core_sources
    r2ghidra_core_sources --> CoreR2Ghidra["shared_library('core_r2ghidra')"]
    LibDecomp --> CoreR2Ghidra
    PugiDep --> CoreR2Ghidra
    ZLibDep --> CoreR2Ghidra
```

**Sources:** [meson.build:10-24](), [meson.build:97-120]()

### Platform-Specific Handling

Meson provides special handling for Windows/MSVC builds ([meson.build:38-64]()):

- Adds Windows-specific preprocessor definitions: `_WINDOWS`, `_WIN32`, `ZLIB_WINAPI`
- Includes additional radare2 header paths for MSVC compatibility
- Manually links radare2 libraries (`r_core`, `r_io`, `r_bin`, etc.) when pkg-config is unavailable
- Searches for libraries in `radare2\lib` and `C:\radare2\lib`

On Unix-like systems, radare2 is located via pkg-config: `dependency('r_core')` ([meson.build:66]())

**Sources:** [meson.build:38-67]()

## ACR/Make Build System

The ACR (AutoConf Replacement) build system provides a traditional Unix build experience similar to autotools but with simpler configuration.

### Configuration Generation

The ACR build system uses a two-stage process:

```mermaid
graph TD
    ConfigureACR["configure.acr<br/>Template File"]
    GenerateScript["acr tool<br/>Script Generator"]
    ConfigureScript["./configure<br/>Shell Script"]
    RunConfigure["./configure execution<br/>Environment Detection"]
    
    GeneratedFiles["Generated Files"]
    ConfigMK["config.mk<br/>Make Variables"]
    ConfigH["config.h<br/>C/C++ Defines"]
    Makefile["Makefile<br/>Build Rules"]
    
    ConfigureACR --> GenerateScript
    GenerateScript --> ConfigureScript
    ConfigureScript --> RunConfigure
    
    RunConfigure --> GeneratedFiles
    GeneratedFiles --> ConfigMK
    GeneratedFiles --> ConfigH
    GeneratedFiles --> Makefile
    
    ConfigMK --> SrcMakefile["src/Makefile<br/>Actual Build"]
```

The [configure.acr:1-27]() file defines:
- **Package metadata** ([configure.acr:1-3]()): Name `r2ghidra`, version `6.0.2`
- **Language requirements** ([configure.acr:5]()): C++ compiler check
- **Tool dependencies** ([configure.acr:6-12]()): git, pkg-config, radare2
- **Runtime queries** ([configure.acr:18-20]()): Retrieves `R2_PREFIX`, `R2_USER_PLUGINS`, `R2_LIBR_PLUGINS` from radare2
- **Output files** ([configure.acr:24]()): Generates `config.mk`, `config.h`, and `Makefile`

**Sources:** [configure.acr:1-27](), [configure:1-568]()

### Makefile Build Rules

The [src/Makefile:1-126]() implements the actual build process:

#### Source File Organization

```mermaid
graph LR
    subgraph "Core Sources"
        R2GhidraSrcs["R2GHIDRA_SRCS<br/>14 C++ files"]
        R2GPlugSrcs["R2G_PLUG_SRCS<br/>Plugin wrappers"]
    end
    
    subgraph "Dependency Sources"
        GhidraDeps["ghidra/deps.mk<br/>GHIDRA_OBJS"]
        PugiSrcs["pugixml.cpp<br/>XML parser"]
    end
    
    subgraph "Compiled Objects"
        R2GhidraObjs["R2GHIDRA_OBJS"]
        R2GPluginObjs["R2G_PLUGIN_OBJS"]
        GhidraObjs["GHIDRA_OBJS"]
        PugiObjs["PUGIXML_OBJS"]
    end
    
    subgraph "Final Artifacts"
        CorePlugin["core_ghidra.so/dylib<br/>Shared Library"]
    end
    
    R2GhidraSrcs --> R2GhidraObjs
    R2GPlugSrcs --> R2GPluginObjs
    GhidraDeps --> GhidraObjs
    PugiSrcs --> PugiObjs
    
    R2GhidraObjs --> CorePlugin
    R2GPluginObjs --> CorePlugin
    GhidraObjs --> CorePlugin
    PugiObjs --> CorePlugin
```

**Sources:** [src/Makefile:6-27](), [src/Makefile:77-85]()

#### Compilation Flags

The Makefile sets comprehensive compilation flags ([src/Makefile:43-57]()):

- **Default Sleigh Home** ([src/Makefile:43]()): `-DR2GHIDRA_SLEIGHHOME_DEFAULT=\"$(R2_USER_PLUGINS)/r2ghidra_sleigh\"`
- **Include Paths** ([src/Makefile:47-48]()): Ghidra decompiler headers and local source directory
- **Language Standard** ([src/Makefile:54]()): `-std=c++11`
- **Position Independent Code** ([src/Makefile:45]()): `-fPIC` for shared library compilation
- **radare2 Integration** ([src/Makefile:55]()): `$(R2_CFLAGS)` from pkg-config

#### Installation Targets

The Makefile provides multiple installation targets:

| Target | Installation Directory | Purpose |
|--------|----------------------|---------|
| `install` | `$(DESTDIR)$(PLUGDIR)` | System-wide installation |
| `user-install` | `$(R2_USER_PLUGINS)` | User-local installation |
| `uninstall` | `$(PLUGDIR)` | Remove system installation |
| `user-uninstall` | `$(R2_USER_PLUGINS)` | Remove user installation |

The install process ([src/Makefile:103-113]()):
1. Installs `sleighc` tool to `$(BINDIR)`
2. Copies plugin libraries to plugin directory
3. Removes old `asm_ghidra` and `anal_ghidra` plugins (deprecated)
4. Code-signs libraries on macOS if `/usr/bin/codesign` is available

**Sources:** [src/Makefile:101-125]()

## Dependency Management

Both build systems manage the same set of dependencies but with different approaches:

### Required Dependencies

```mermaid
graph TB
    subgraph "External Dependencies"
        R2["radare2<br/>r_core, r_asm, r_anal"]
        Git["git<br/>Submodule management"]
        PkgConfig["pkg-config/pkgconf<br/>Dependency discovery"]
        Compiler["C++14 Compiler<br/>gcc, clang, MSVC"]
    end
    
    subgraph "Bundled Dependencies"
        GhidraNative["ghidra-native<br/>Decompiler & Sleigh"]
        PugiXML["pugixml<br/>XML Parsing"]
        ZLib["zlib<br/>Compression"]
    end
    
    subgraph "Build Systems"
        Meson["Meson Build"]
        ACRMake["ACR/Make Build"]
    end
    
    R2 --> Meson
    R2 --> ACRMake
    PkgConfig --> Meson
    PkgConfig --> ACRMake
    Git --> ACRMake
    Compiler --> Meson
    Compiler --> ACRMake
    
    GhidraNative --> Meson
    GhidraNative --> ACRMake
    PugiXML --> Meson
    PugiXML --> ACRMake
    ZLib --> Meson
    ZLib --> ACRMake
```

**Sources:** [meson.build:66-95](), [configure.acr:9-12](), [src/Makefile:4]()

### Meson Dependency Handling

Meson handles dependencies declaratively:

- **radare2** ([meson.build:66-67]()): Via `dependency('r_core')` using pkg-config
- **zlib** ([meson.build:80-85]()): First tries system zlib, falls back to subproject if not found (version ≥1.2.8 required)
- **ghidra-native** ([meson.build:88-93]()): Always built as subproject, provides `libdecomp_static` and `slgh_static` targets
- **pugixml** ([meson.build:95]()): Built as subproject, provides `pugixml_dep` dependency

### ACR/Make Dependency Handling

The ACR/Make system uses a more manual approach:

- **radare2** ([configure.acr:9-12]()): Detected via pkg-config for `r_core`, `r_asm`, and `r_anal` packages
- **radare2 paths** ([configure.acr:18-20]()): Runtime queries determine installation directories
- **ghidra-native** ([src/Makefile:4]()): Included via `../ghidra/deps.mk` which defines `GHIDRA_OBJS`
- **pugixml** ([src/Makefile:28-35]()): Compiled from `subprojects/pugixml/src/pugixml.cpp`
- **zlib**: Assumed to be available on system (linked via `LDFLAGS`)

**Sources:** [meson.build:66-95](), [configure.acr:9-20](), [src/Makefile:4](), [src/Makefile:28-35]()

## Build Artifacts

Both build systems produce the same core artifacts:

### Plugin Library

The main artifact is the radare2 plugin library:

| Platform | Filename | Build Variable |
|----------|----------|----------------|
| Linux/BSD | `core_r2ghidra.so` | `R2_LIBEXT=so` |
| macOS | `core_r2ghidra.dylib` | `R2_LIBEXT=dylib` |
| Windows | `core_r2ghidra.dll` | `R2_LIBEXT=dll` |

The plugin library ([meson.build:112-120]()) contains:
- **Core plugin interface**: `core_ghidra_plugin.c` and `core_ghidra.cpp`
- **Analysis plugin interface**: `anal_ghidra_plugin.c` and `anal_ghidra.cpp`
- **Bridge components**: R2Architecture, R2Scope, R2TypeFactory, R2LoadImage
- **Sleigh integration**: SleighAsm, SleighInstruction, SleighAnalValue
- **Supporting classes**: ArchMap, R2PrintC, R2CommentDatabase
- **Ghidra decompiler**: Statically linked from `libdecomp_static.a`
- **XML support**: PugiXML for parsing decompiled output

**Sources:** [meson.build:112-120](), [src/Makefile:83-85]()

### Sleigh Compiler Tool

The `sleighc` tool (referenced in [src/Makefile:74](), [src/Makefile:105]()) is a command-line utility for compiling Sleigh processor specifications, though its build rules are defined in the ghidra-native subproject.

**Sources:** [src/Makefile:74](), [src/Makefile:105]()

## Platform Support Matrix

r2ghidra's build systems support multiple platforms with varying capabilities:

| Platform | Meson | ACR/Make | Notes |
|----------|-------|----------|-------|
| **Linux (x86_64)** | ✓ Primary | ✓ Primary | Debian packages available |
| **Linux (aarch64)** | ✓ | ✓ | Cross-compilation supported |
| **macOS (x86_64)** | ✓ | ✓ Primary | Code signing automatic |
| **macOS (arm64)** | ✓ | ✓ Primary | Native Apple Silicon support |
| **Windows (x64)** | ✓ Primary (MSVC) | Limited | MSVC build via Meson recommended |
| **FreeBSD** | ✓ | ✓ | Standard Unix build |
| **WSL** | ✓ | ✓ | Treated as Linux |

### Platform-Specific Build Notes

**Windows/MSVC** ([meson.build:38-64]()):
- Requires Visual Studio toolchain
- Manually locates radare2 libraries in `radare2\lib` or `C:\radare2\lib`
- Defines `_WINDOWS`, `_WIN32`, and `ZLIB_WINAPI` preprocessor macros
- Includes radare2 headers from `radare2\include\libr`

**macOS** ([src/Makefile:91-96](), [src/Makefile:111-113]()):
- Automatic code signing with `codesign -f -s -` if available
- Uses `-Wl,-install_name,` for library install names
- Separate builds for x86_64 and arm64 architectures

**Unix/Linux** ([configure:220-224]()):
- Uses `-Wl,-R` for rpath settings
- Standard pkg-config integration
- Supports sandboxed installations via `--sprefix`

**Sources:** [meson.build:38-64](), [src/Makefile:91-96](), [configure:220-224]()

## Choosing a Build System

### Use Meson When:

- **Developing actively** on Linux, macOS, or Windows
- **Cross-compiling** for different architectures
- **Integrating with modern IDEs** (VS Code, CLion, Visual Studio)
- **Building on Windows** with MSVC toolchain
- **Working with CI/CD** pipelines that support Meson
- **Needing fast, incremental builds** via Ninja backend

### Use ACR/Make When:

- **Packaging for Unix distributions** (Debian, FreeBSD ports)
- **Building on systems without Meson** (older Linux distributions)
- **Preferring traditional autotools-style workflows**
- **Debugging build issues** with familiar Make syntax
- **Creating source tarballs** for distribution
- **Integrating with existing Make-based build systems**

### Use CMake When:

- **Packaging for third-party distributions** that require CMake
- **Integrating into larger CMake-based projects**

Note: CMake support is experimental and maintained by third parties. The Meson and ACR/Make build systems are the officially supported options.

**Sources:** [meson.build:1-8](), [configure.acr:1-4]()

## Build System Maintenance

Both build systems maintain synchronized version numbers:

- **Version String**: `6.0.2` defined in [meson.build:6]() and [configure.acr:2]()
- **Version Configuration**: Generated into `config.h` via [meson.build:69-76]() or [configure.acr:22]()
- **Version Macro**: `R2GHIDRA_VERSION` used throughout the codebase

Changes to source files, dependencies, or compilation flags must be synchronized between [meson.build]() and [src/Makefile]() to ensure consistent builds across platforms.

**Sources:** [meson.build:6](), [meson.build:69-76](), [configure.acr:2](), [configure.acr:22]()

---

# Page: Meson Build

# Meson Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configure](configure)
- [configure.acr](configure.acr)
- [meson.build](meson.build)

</details>



This document provides comprehensive technical documentation for the Meson build system configuration in r2ghidra. It covers project configuration, dependency management, platform-specific adaptations, and installation procedures.

For information about the ACR/Make build system, see [ACR/Make Build](#6.3). For an overview comparing all build systems, see [Build System Overview](#6.1).

## Purpose and Scope

The Meson build system in r2ghidra provides a modern, cross-platform alternative to the ACR/Make build system. It handles compilation of C++ bridge code, integration with Ghidra native libraries, management of external dependencies, and installation of the plugin into radare2's plugin directory. The primary build file is [meson.build:1-122]().

---

## Project Definition and Configuration

The Meson build begins with project metadata and compilation standards defined at the top of the build file.

### Project Metadata

```
project(
  'r2ghidra',
  ['c', 'cpp'],
  license : 'LGPL3',
  meson_version : '>=0.50.1',
  version : '6.0.2',
  default_options : ['c_std=c11', 'cpp_std=c++14']
)
```

| Configuration | Value | Purpose |
|--------------|-------|---------|
| `meson_version` | `>=0.50.1` | Minimum Meson version required |
| `version` | `6.0.2` | Project version embedded in output |
| `default_options` | `c_std=c11`, `cpp_std=c++14` | Compilation standard requirements |
| `license` | `LGPL3` | Plugin license |

The version is also used to generate a configuration header through [meson.build:69-76]().

**Sources:** [meson.build:1-8]()

### Version Configuration Generation

```mermaid
graph LR
    ProjectVersion["meson.project_version()"] --> VersionConf["versionconf<br/>configuration_data"]
    VersionConf --> ConfigH["config.h<br/>Generated Header"]
    ConfigAcr["config.h.acr<br/>Template File"] --> ConfigFile["configure_file()"]
    VersionConf --> ConfigFile
    ConfigFile --> ConfigH
    ConfigH --> CompilationUnits["C++ Source Files"]
```

The version string from `meson.project_version()` is injected into [config.h.acr]() to produce a generated `config.h` header containing the `R2GHIDRA_VERSION` macro.

**Sources:** [meson.build:69-76]()

---

## Source Organization

The build system organizes source files into logical groups for different build targets.

### Core Source Files

The primary r2ghidra bridge implementation consists of:

```
r2ghidra_sources = [
  'src/R2Architecture.cpp',
  'src/R2LoadImage.cpp',
  'src/R2Scope.cpp',
  'src/R2TypeFactory.cpp',
  'src/R2CommentDatabase.cpp',
  'src/CodeXMLParse.cpp',
  'src/ArchMap.cpp',
  'src/R2PrintC.cpp',
  'src/RCoreMutex.cpp',
  'src/SleighAnalValue.cpp',
  'src/SleighAsm.cpp',
  'src/SleighInstruction.cpp',
  'src/PcodeFixupPreprocessor.cpp',
]
```

These files implement the bridge layer between radare2 and Ghidra components, as documented in [Architecture Abstraction](#5.3), [Symbol and Scope Management](#5.4), and [Type System](#5.5).

### Plugin Source Files

The complete plugin combines bridge sources with plugin registration code:

```
r2ghidra_core_sources = [
  r2ghidra_sources,
  'src/anal_ghidra_plugin.c',
  'src/anal_ghidra.cpp',
  'src/core_ghidra_plugin.c',
  'src/core_ghidra.cpp',
]
```

**Sources:** [meson.build:10-24](), [meson.build:97-104]()

---

## Dependency Management

The Meson build handles multiple external dependencies through a combination of system packages, pkg-config, and subprojects.

### Dependency Resolution Flow

```mermaid
graph TB
    subgraph "radare2 Dependencies"
        PkgConfig["pkg-config Detection"] --> R2Core["r_core dependency"]
        RunCommand["run_command(['radare2','-HR2_LIBR_PLUGINS'])"] --> PluginDir["r2_plugdir<br/>Installation Path"]
        Compiler["meson.get_compiler('cpp')"] --> MSVCCheck{"compiler.id == 'msvc'?"}
        MSVCCheck -->|Yes| ManualLibs["Manual r_* library lookup<br/>in radare2/lib and C:\radare2\lib"]
        MSVCCheck -->|No| R2Core
        ManualLibs --> R2CoreDeps["r_core, r_io, r_bin, r_cons,<br/>r_asm, r_esil, r_arch, r_flag,<br/>r_reg, r_util, r_anal, r_config"]
    end
    
    subgraph "External Dependencies"
        ZlibDep["dependency('zlib')"] --> ZlibFound{"found()?"}
        ZlibFound -->|No| ZlibSubproject["subproject('zlib')"]
        ZlibFound -->|Yes| ZlibUsage["zlib"]
        ZlibSubproject --> ZlibUsage
    end
    
    subgraph "Ghidra Native Subproject"
        GhidraSubproject["subproject('ghidra-native')"] --> LibdecompStatic["libdecomp_static<br/>Static Library"]
        GhidraSubproject --> SlghStatic["slgh_static<br/>Static Library"]
        GhidraSubproject --> GhidraIncs["ghidra_incs<br/>Include Directories"]
    end
    
    subgraph "XML Parser"
        PugixmlSubproject["subproject('pugixml')"] --> PugixmlDep["pugixml_dep"]
    end
```

**Sources:** [meson.build:30-95]()

### Platform-Specific Dependency Handling

The build system uses different strategies for Windows (MSVC) versus Unix-like systems.

#### Unix-like Systems (Linux, macOS, BSDs)

On non-MSVC platforms, radare2 dependencies are resolved through pkg-config:

```python
r_core = dependency('r_core')
```

This single dependency declaration pulls in all required radare2 libraries through their pkg-config metadata.

The plugin installation directory is detected by running radare2:

```python
res = run_command(['radare2','-HR2_LIBR_PLUGINS'], capture:true, check:false)
if res.returncode() == 0
  r2_plugdir = res.stdout().strip()
else
  prefix = get_option('prefix')
  r2_plugdir = prefix + '/lib/radare2/plugins'
endif
```

**Sources:** [meson.build:30-36](), [meson.build:66]()

#### Windows (MSVC)

The MSVC build requires manual library discovery and additional preprocessor definitions:

| Configuration | Purpose |
|--------------|---------|
| Include directories | `radare2/include/libr`, `radare2/include/libr/sdb` added to search path |
| Preprocessor defines | `_WINDOWS`, `_WIN32`, `ZLIB_WINAPI` set for Windows builds |
| Library search paths | `meson.current_source_dir() + '\radare2\lib'`, `C:\radare2\lib` |
| Manual library linking | Each radare2 library (`r_core`, `r_io`, `r_bin`, etc.) found individually |

The MSVC-specific configuration:

```python
if cpp.get_id() == 'msvc'
  incdirs += [
    'radare2/include/libr',
    'radare2/include/libr/sdb',
  ]
  add_global_arguments('-D_WINDOWS', language:'cpp')
  add_global_arguments('-D_WIN32', language:'cpp')
  add_global_arguments('-DZLIB_WINAPI', language:'cpp')
  r2libdir = [
    meson.current_source_dir() + '\\radare2\\lib',
    'C:\\radare2\\lib'
  ]
  r_core = [
    cpp.find_library('r_core', dirs: r2libdir),
    cpp.find_library('r_io', dirs: r2libdir),
    # ... (10 more libraries)
  ]
```

**Sources:** [meson.build:38-67]()

### Subproject Dependencies

Three external libraries are managed as Meson subprojects:

#### zlib

Compression library required for binary loading. The build attempts to find a system zlib first, falling back to building from the subproject:

```python
zlib = dependency('zlib', version : '>=1.2.8', required: false)
if not zlib.found()
  zlib_proj = subproject('zlib', default_options: ['default_library=static', 'werror=false'])
  zlib = zlib_proj.get_variable('zlib_dep')
  meson.override_dependency('zlib', zlib)
endif
```

**Sources:** [meson.build:80-85]()

#### ghidra-native

The Ghidra decompiler engine, built as static libraries. This subproject provides:

- `libdecomp_static` - Decompiler analysis engine
- `slgh_static` - Sleigh processor specification compiler
- `ghidra_incs` - Include directories for Ghidra headers

```python
ghidra = subproject('ghidra-native', default_options: ['default_library=static', 'werror=false'])
ghidra_incs = ghidra.get_variable('incs')
libdecomp_static = ghidra.get_variable('libdecomp_static')
slgh_static = ghidra.get_variable('slgh_static')
```

**Sources:** [meson.build:88-93]()

#### pugixml

XML parser used for code printing functionality:

```python
pugixml = subproject('pugixml').get_variable('pugixml_dep')
```

**Sources:** [meson.build:95]()

---

## Build Targets

The Meson configuration defines a single shared library target that serves as the r2ghidra plugin.

### Plugin Shared Library Build

```mermaid
graph TB
    subgraph "Source Inputs"
        CoreSources["r2ghidra_core_sources<br/>Bridge + Plugin Sources"]
    end
    
    subgraph "Dependencies"
        LibdecompStatic["libdecomp_static<br/>Ghidra Decompiler"]
        R2Core["r_core<br/>radare2 Libraries"]
        Zlib["zlib<br/>Compression"]
        Pugixml["pugixml<br/>XML Parser"]
    end
    
    subgraph "Include Directories"
        GhidraIncs["ghidra_incs<br/>Ghidra Headers"]
        R2GhidraIncdirs["r2ghidra_incdirs<br/>src/"]
    end
    
    subgraph "Build Configuration"
        SharedLibrary["shared_library('core_r2ghidra')"]
        StdOverride["override_options:<br/>c_std=c11<br/>cpp_std=c++14"]
    end
    
    CoreSources --> SharedLibrary
    LibdecompStatic --> SharedLibrary
    R2Core --> SharedLibrary
    Zlib --> SharedLibrary
    Pugixml --> SharedLibrary
    GhidraIncs --> SharedLibrary
    R2GhidraIncdirs --> SharedLibrary
    StdOverride --> SharedLibrary
    
    SharedLibrary --> OutputLib["core_r2ghidra.so / .dll / .dylib"]
    OutputLib --> Installation["install: true<br/>install_dir: r2_plugdir"]
```

The shared library target configuration:

```python
r2ghidra_core_plugin = shared_library('core_r2ghidra',
  r2ghidra_core_sources,
  link_with: libdecomp_static,
  dependencies: [r_core, zlib, pugixml],
  override_options : ['c_std=c11', 'cpp_std=c++14'],
  include_directories: [ghidra_incs, r2ghidra_incdirs],
  install: true,
  install_dir: r2_plugdir
)
```

| Parameter | Value | Purpose |
|-----------|-------|---------|
| Target name | `core_r2ghidra` | Output filename base (e.g., `core_r2ghidra.so`) |
| `link_with` | `libdecomp_static` | Static linking of Ghidra decompiler |
| `dependencies` | `r_core`, `zlib`, `pugixml` | Dynamic dependencies |
| `override_options` | C11/C++14 standards | Ensure consistent compilation standards |
| `install` | `true` | Enable automatic installation |
| `install_dir` | `r2_plugdir` | Install to radare2 plugin directory |

**Sources:** [meson.build:112-120]()

---

## Include Directory Configuration

The build system configures multiple include directory layers to access headers from r2ghidra, radare2, and Ghidra.

### Include Directory Hierarchy

```mermaid
graph TB
    subgraph "r2ghidra Include Directories"
        R2GhidraBase["'src/'<br/>Base include path"]
        R2GhidraIncdirs["include_directories([incdirs])<br/>r2ghidra_incdirs"]
        R2GhidraBase --> R2GhidraIncdirs
    end
    
    subgraph "radare2 Include Directories (MSVC only)"
        R2InclLibr["'radare2/include/libr'"]
        R2InclSdb["'radare2/include/libr/sdb'"]
        MSVCCheck{"cpp.get_id() == 'msvc'"}
        MSVCCheck -->|Yes| R2InclLibr
        MSVCCheck -->|Yes| R2InclSdb
        R2InclLibr --> IncdirsList["incdirs list"]
        R2InclSdb --> IncdirsList
        IncdirsList --> R2GhidraIncdirs
    end
    
    subgraph "Ghidra Include Directories"
        GhidraSubproject["subproject('ghidra-native')"] --> GhidraIncs["ghidra_incs<br/>Ghidra header paths"]
    end
    
    subgraph "Compilation"
        CompileUnit["C++ Source Compilation"] --> IncludeAll["include_directories:<br/>[ghidra_incs, r2ghidra_incdirs]"]
        R2GhidraIncdirs --> IncludeAll
        GhidraIncs --> IncludeAll
    end
```

On Unix-like systems, radare2 headers are found through pkg-config metadata. On Windows (MSVC), they must be explicitly added to the include path.

**Sources:** [meson.build:26-28](), [meson.build:38-46](), [meson.build:78](), [meson.build:91](), [meson.build:117]()

---

## Installation Configuration

The plugin installation process integrates with radare2's plugin discovery mechanism.

### Installation Directory Resolution

The build system determines the installation path through a runtime query to radare2:

1. **Runtime Detection (Preferred)**: Execute `radare2 -HR2_LIBR_PLUGINS` to get the actual plugin directory
2. **Fallback**: Use `<prefix>/lib/radare2/plugins` if radare2 is not available or fails

```python
res = run_command(['radare2','-HR2_LIBR_PLUGINS'], capture:true, check:false)
if res.returncode() == 0
  r2_plugdir = res.stdout().strip()
else
  prefix = get_option('prefix')
  r2_plugdir = prefix + '/lib/radare2/plugins'
endif
```

### Installation Paths by Platform

| Platform | Typical Installation Path |
|----------|--------------------------|
| Linux (system) | `/usr/lib/radare2/plugins/` |
| Linux (user) | `~/.local/lib/radare2/plugins/` |
| macOS (Homebrew) | `/usr/local/lib/radare2/plugins/` |
| macOS (user) | `~/.local/lib/radare2/plugins/` |
| Windows | `C:\radare2\lib\radare2\plugins\` |

The actual path depends on where radare2 reports its plugin directory. The shared library installation is configured with:

```python
install: true,
install_dir: r2_plugdir
```

**Sources:** [meson.build:30-36](), [meson.build:118-119]()

---

## Build Process Execution

### Standard Build Commands

To configure and build r2ghidra with Meson:

```bash
# Configure build directory
meson setup build

# Compile
meson compile -C build

# Install
meson install -C build
```

### Build Options

Common Meson options that affect r2ghidra builds:

| Option | Purpose | Example |
|--------|---------|---------|
| `--prefix` | Set installation prefix | `--prefix=/usr/local` |
| `--buildtype` | Set optimization level | `--buildtype=release` |
| `--default-library` | Library type (shared/static) | `--default-library=shared` |
| `-Dcpp_std` | Override C++ standard | `-Dcpp_std=c++17` |

Example release build:

```bash
meson setup build --buildtype=release --prefix=/usr/local
meson compile -C build
sudo meson install -C build
```

**Sources:** [meson.build:1-122]()

---

## Cross-Platform Build Matrix

The Meson build system is tested across multiple platforms in the CI/CD pipeline as documented in [CI/CD Pipeline](#6.4).

### Platform Support Summary

```mermaid
graph LR
    MesonBuild["meson.build"]
    
    subgraph "Unix-like Platforms"
        Linux["Linux<br/>pkg-config based"]
        MacOS["macOS<br/>pkg-config based"]
        BSD["BSD<br/>pkg-config based"]
    end
    
    subgraph "Windows Platform"
        MSVC["Windows/MSVC<br/>Manual lib discovery"]
    end
    
    MesonBuild --> Linux
    MesonBuild --> MacOS
    MesonBuild --> BSD
    MesonBuild --> MSVC
    
    Linux --> SharedLib["core_r2ghidra.so"]
    MacOS --> DylibLib["core_r2ghidra.dylib"]
    BSD --> BSDLib["core_r2ghidra.so"]
    MSVC --> DLLLib["core_r2ghidra.dll"]
```

The key platform differences are:

1. **Dependency Resolution**: pkg-config (Unix) vs. manual library search (MSVC)
2. **Include Paths**: Automatic (Unix) vs. explicit configuration (MSVC)
3. **Preprocessor Defines**: Platform-specific macros (`_WINDOWS`, `ZLIB_WINAPI`) on Windows
4. **Output Format**: `.so` (Linux/BSD), `.dylib` (macOS), `.dll` (Windows)

**Sources:** [meson.build:38-67]()

---

## Comparison with ACR Build System

While this document focuses on Meson, understanding the differences with ACR helps in choosing the appropriate build system.

| Aspect | Meson | ACR/Make |
|--------|-------|----------|
| Configuration | Declarative, Python-like DSL | Shell scripts with autoconf-style macros |
| Dependency detection | Built-in pkg-config, subprojects | Manual pkg-config calls in configure |
| Platform handling | Compiler ID detection | Shell conditionals |
| Build speed | Parallel by default (Ninja) | Make parallel flags required |
| User interface | Modern progress display | Traditional make output |
| IDE integration | Native VS Code, VS support | Manual IDE configuration |

For details on the ACR build system, see [ACR/Make Build](#6.3).

**Sources:** [meson.build:1-122](), [configure.acr:1-27]()

---

# Page: ACR/Make Build

# ACR/Make Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile.acr](Makefile.acr)
- [preconfigure.bat](preconfigure.bat)
- [src/Makefile](src/Makefile)

</details>



## Purpose and Scope

This document describes the ACR/Make build system for r2ghidra, which provides an autoconf-style build infrastructure using GNU Make. ACR (AutoConf Replacement) is a lightweight alternative to autoconf that generates `config.mk` files through a `configure` script. This build system is primarily used on Unix-like systems (Linux, macOS, BSD) and offers fine-grained control over the compilation process.

For information about the alternative Meson build system, see [6.2](#6.2). For an overview comparing all build systems, see [6.1](#6.1). For CI/CD pipeline automation that uses these build systems, see [6.4](#6.4).

## Build System Architecture

The ACR/Make build system consists of three layers: configuration, compilation, and installation. The configuration phase generates platform-specific build settings, the compilation phase builds object files and shared libraries, and the installation phase deploys plugins and resources to their target locations.

```mermaid
graph TB
    subgraph "Configuration Phase"
        configure["configure script"]
        config_mk["config.mk<br/>(generated)"]
        r2_detect["radare2 detection<br/>r2 -H queries"]
        deps_mk["ghidra/deps.mk<br/>(ghidra-native paths)"]
    end
    
    subgraph "Compilation Phase"
        makefile_acr["Makefile.acr<br/>(top-level coordinator)"]
        src_makefile["src/Makefile<br/>(main build)"]
        ghidra_makefile["ghidra/Makefile<br/>(sleigh install)"]
        
        r2ghidra_srcs["R2GHIDRA_SRCS<br/>R2Architecture.cpp, R2Scope.cpp, etc."]
        plugin_srcs["R2G_PLUG_SRCS<br/>core_ghidra.cpp, anal_ghidra.cpp"]
        pugixml_srcs["PUGIXML_SRCS<br/>pugixml.cpp"]
        ghidra_objs["GHIDRA_OBJS<br/>(from deps.mk)"]
        
        core_plugin["core_ghidra.$(R2_LIBEXT)"]
        sleighc["sleighc executable"]
    end
    
    subgraph "Installation Phase"
        install_targets["install targets"]
        plugdir["PLUGDIR<br/>(system: R2_LIBR_PLUGINS)<br/>(user: R2_USER_PLUGINS)"]
        bindir["BINDIR<br/>(executable path)"]
        sleigh_dir["r2ghidra_sleigh/<br/>(processor definitions)"]
    end
    
    configure --> config_mk
    configure --> r2_detect
    config_mk --> makefile_acr
    deps_mk --> src_makefile
    
    makefile_acr --> src_makefile
    makefile_acr --> ghidra_makefile
    
    src_makefile --> r2ghidra_srcs
    src_makefile --> plugin_srcs
    src_makefile --> pugixml_srcs
    src_makefile --> ghidra_objs
    
    r2ghidra_srcs --> core_plugin
    plugin_srcs --> core_plugin
    pugixml_srcs --> core_plugin
    ghidra_objs --> core_plugin
    
    src_makefile --> sleighc
    
    core_plugin --> install_targets
    sleighc --> install_targets
    
    install_targets --> plugdir
    install_targets --> bindir
    ghidra_makefile --> sleigh_dir
```

**Sources:** [Makefile.acr:1-55](), [src/Makefile:1-126]()

## Configuration Phase

The configuration phase uses the `configure` script to detect the system environment and generate platform-specific build settings. This script queries radare2 for installation paths, library extensions, and compiler flags, then writes these values to `config.mk`.

### Configuration Variables

The generated `config.mk` file contains essential build configuration:

| Variable | Purpose | Detection Method |
|----------|---------|------------------|
| `R2_CFLAGS` | radare2 include paths and flags | `pkg-config --cflags r_core` |
| `R2_LDFLAGS` | radare2 library linking flags | `pkg-config --libs r_core` |
| `R2_LIBEXT` | Shared library extension | `r2 -H R2_LIBEXT` (`.so`, `.dylib`, `.dll`) |
| `R2_LIBR_PLUGINS` | System plugin directory | `r2 -H R2_LIBR_PLUGINS` |
| `R2_USER_PLUGINS` | User plugin directory | `r2 -H R2_USER_PLUGINS` |
| `GHIDRA_HOME` | Sleigh processor specs location | Configuration option |
| `GHIDRA_DECOMPILER` | ghidra-native decompiler path | Submodule path |

**Sources:** [Makefile.acr:1-2](), [src/Makefile:3-4](), [src/Makefile:59]()

### Windows Configuration

On Windows, the `preconfigure.bat` script must be run before the standard configuration process. This script performs Visual Studio environment detection and Git submodule initialization:

```mermaid
graph TB
    preconfigure["preconfigure.bat"]
    
    subgraph "Visual Studio Detection"
        check_cl["Check if 'cl' command exists"]
        vs2022_ent["VS 2022 Enterprise"]
        vs2022_com["VS 2022 Community"]
        vs2019_com["VS 2019 Community"]
        vs2019_ent["VS 2019 Enterprise"]
        vs2019_pro["VS 2019 Professional"]
        vs2019_build["VS 2019 BuildTools"]
        vcvarsall["vcvarsall.bat x64"]
    end
    
    subgraph "Environment Setup"
        pkg_config["Set PKG_CONFIG_PATH"]
        path_setup["Add radare2\\bin to PATH"]
        git_submodule["git submodule update --init"]
    end
    
    preconfigure --> check_cl
    check_cl -->|not found| vs2022_ent
    check_cl -->|not found| vs2022_com
    check_cl -->|not found| vs2019_com
    check_cl -->|not found| vs2019_ent
    check_cl -->|not found| vs2019_pro
    check_cl -->|not found| vs2019_build
    
    vs2022_ent --> vcvarsall
    vs2022_com --> vcvarsall
    vs2019_com --> vcvarsall
    vs2019_ent --> vcvarsall
    vs2019_pro --> vcvarsall
    vs2019_build --> vcvarsall
    
    vcvarsall --> pkg_config
    pkg_config --> path_setup
    path_setup --> git_submodule
```

**Sources:** [preconfigure.bat:1-38]()

## Build Targets

The ACR/Make system provides multiple build targets for different use cases:

### Primary Build Targets

| Target | Command | Purpose |
|--------|---------|---------|
| `all` | `make` | Build all plugins and sleighc executable |
| `c` | `make c` | Quick parallel build of source files only |
| `clean` | `make clean` | Remove all build artifacts |
| `asan` | `make asan` | Build with AddressSanitizer for debugging |
| `plugins` | (internal) | Build plugin shared libraries and sign on macOS |

**Sources:** [Makefile.acr:6-8](), [Makefile.acr:10-11](), [Makefile.acr:20-21](), [src/Makefile:74-75]()

### Installation Targets

```mermaid
graph LR
    subgraph "System Installation"
        install["make install"]
        system_plugdir["DESTDIR/PLUGDIR<br/>(R2_LIBR_PLUGINS)"]
        system_bindir["DESTDIR/BINDIR"]
    end
    
    subgraph "User Installation"
        user_install["make user-install"]
        user_plugdir["R2_USER_PLUGINS<br/>(~/.local/share/radare2/plugins)"]
        user_bindir["R2PM_BINDIR<br/>(~/.local/share/radare2/prefix/bin)"]
    end
    
    subgraph "Uninstallation"
        uninstall["make uninstall"]
        user_uninstall["make user-uninstall"]
    end
    
    install --> system_plugdir
    install --> system_bindir
    user_install --> user_plugdir
    user_install --> user_bindir
    
    uninstall -.removes.-> system_plugdir
    user_uninstall -.removes.-> user_plugdir
```

| Target | Command | Installation Location |
|--------|---------|----------------------|
| `install` | `make install` | System-wide (`PLUGDIR=$(R2_LIBR_PLUGINS)`) |
| `uninstall` | `make uninstall` | Remove from system-wide location |
| `user-install` | `make user-install` | User-local (`PLUGDIR=$(R2_USER_PLUGINS)`) |
| `user-uninstall` | `make user-uninstall` | Remove from user-local location |

**Sources:** [src/Makefile:103-113](), [src/Makefile:119-125](), [Makefile.acr:41-43]()

### Distribution Targets

| Target | Command | Output |
|--------|---------|--------|
| `dist` | `make dist` | Creates `r2ghidra_sleigh-$(VERSION).zip` with precompiled Sleigh specs |
| `purge` | `make purge` | Clean and uninstall from all locations |

**Sources:** [Makefile.acr:47-51](), [Makefile.acr:13-15]()

## Source Compilation

The compilation process in [src/Makefile]() orchestrates building multiple source categories into a unified plugin.

### Source Organization

```mermaid
graph TB
    subgraph "Source Categories"
        r2ghidra_srcs["R2GHIDRA_SRCS<br/>(r2ghidra bridge layer)"]
        plugin_srcs["R2G_PLUG_SRCS<br/>(plugin interface)"]
        pugixml_srcs["PUGIXML_SRCS<br/>(XML parser)"]
        ghidra_objs["GHIDRA_OBJS<br/>(ghidra-native)"]
    end
    
    subgraph "R2GHIDRA_SRCS Components"
        r2arch["R2Architecture.cpp"]
        r2scope["R2Scope.cpp"]
        r2typefactory["R2TypeFactory.cpp"]
        r2loadimage["R2LoadImage.cpp"]
        r2commentdb["R2CommentDatabase.cpp"]
        r2printc["R2PrintC.cpp"]
        archmap["ArchMap.cpp"]
        codexmlparse["CodeXMLParse.cpp"]
        pcodefixup["PcodeFixupPreprocessor.cpp"]
        rcoremutex["RCoreMutex.cpp"]
        sleigh_files["SleighAsm.cpp<br/>SleighInstruction.cpp<br/>SleighAnalValue.cpp"]
    end
    
    subgraph "R2G_PLUG_SRCS Components"
        core_ghidra["core_ghidra.cpp"]
        anal_ghidra["anal_ghidra.cpp"]
        core_plugin["core_ghidra_plugin.o"]
        anal_plugin["anal_ghidra_plugin.o"]
    end
    
    subgraph "Compilation Output"
        r2ghidra_objs["R2GHIDRA_OBJS<br/>(.o files)"]
        plugin_objs["R2G_PLUGIN_OBJS<br/>(.o files)"]
        pugixml_obj["PUGIXML_OBJS<br/>(pugixml.o)"]
    end
    
    subgraph "Final Plugin"
        core_plugin_lib["core_ghidra.$(R2_LIBEXT)"]
    end
    
    r2ghidra_srcs --> r2arch
    r2ghidra_srcs --> r2scope
    r2ghidra_srcs --> r2typefactory
    r2ghidra_srcs --> r2loadimage
    r2ghidra_srcs --> r2commentdb
    r2ghidra_srcs --> r2printc
    r2ghidra_srcs --> archmap
    r2ghidra_srcs --> codexmlparse
    r2ghidra_srcs --> pcodefixup
    r2ghidra_srcs --> rcoremutex
    r2ghidra_srcs --> sleigh_files
    
    plugin_srcs --> core_ghidra
    plugin_srcs --> anal_ghidra
    plugin_srcs --> core_plugin
    plugin_srcs --> anal_plugin
    
    r2arch --> r2ghidra_objs
    r2scope --> r2ghidra_objs
    r2typefactory --> r2ghidra_objs
    archmap --> r2ghidra_objs
    sleigh_files --> r2ghidra_objs
    
    core_ghidra --> plugin_objs
    anal_ghidra --> plugin_objs
    
    pugixml_srcs --> pugixml_obj
    
    r2ghidra_objs --> core_plugin_lib
    plugin_objs --> core_plugin_lib
    pugixml_obj --> core_plugin_lib
    ghidra_objs --> core_plugin_lib
```

**Sources:** [src/Makefile:6-26](), [src/Makefile:28-31](), [src/Makefile:40-41]()

### Compiler Flags

The build system configures extensive compiler flags for compatibility and correctness:

```mermaid
graph LR
    subgraph "Base Flags"
        cflags["CFLAGS"]
        cxxflags["CXXFLAGS"]
    end
    
    subgraph "Required Flags"
        pic["-fPIC<br/>(position independent)"]
        std_cpp11["-std=c++11<br/>(C++11 standard)"]
        wshadow["-Wshadow<br/>(shadow warnings)"]
        no_warnings["-w<br/>(suppress warnings)"]
    end
    
    subgraph "Include Paths"
        ghidra_inc["-I$(GHIDRA_DECOMPILER)<br/>(ghidra headers)"]
        pugixml_inc["-I$(PUGIXML_HOME)<br/>(pugixml headers)"]
        current_dir["-I.<br/>(current directory)"]
    end
    
    subgraph "Defines"
        sleighhome_def["-DR2GHIDRA_SLEIGHHOME_DEFAULT"]
    end
    
    subgraph "radare2 Integration"
        r2_cflags["R2_CFLAGS<br/>(from pkg-config)"]
        r2_ldflags["R2_LDFLAGS<br/>(linking flags)"]
    end
    
    cflags --> pic
    cflags --> wshadow
    cflags --> no_warnings
    cflags --> ghidra_inc
    cflags --> pugixml_inc
    cflags --> current_dir
    cflags --> sleighhome_def
    cflags --> r2_cflags
    
    cxxflags --> std_cpp11
    cxxflags --> cflags
    
    r2_cflags --> r2_ldflags
```

**Sources:** [src/Makefile:37](), [src/Makefile:43-58]()

### Linking Process

The final plugin is created by linking all object files together:

```mermaid
graph LR
    subgraph "Object Dependencies"
        r2ghidra_objs["R2GHIDRA_OBJS"]
        ghidra_objs["GHIDRA_OBJS"]
        pugixml_objs["PUGIXML_OBJS"]
        core_obj["core_ghidra.o"]
        anal_obj["anal_ghidra.o"]
        core_plugin_obj["core_ghidra_plugin.o"]
        anal_plugin_obj["anal_ghidra_plugin.o"]
    end
    
    subgraph "Linker"
        cxx_linker["$(CXX) -shared"]
        ldflags["R2_LDFLAGS + LDFLAGS"]
    end
    
    subgraph "Output"
        core_ghidra_lib["core_ghidra.$(R2_LIBEXT)"]
    end
    
    r2ghidra_objs --> cxx_linker
    ghidra_objs --> cxx_linker
    pugixml_objs --> cxx_linker
    core_obj --> cxx_linker
    anal_obj --> cxx_linker
    core_plugin_obj --> cxx_linker
    anal_plugin_obj --> cxx_linker
    
    ldflags --> cxx_linker
    cxx_linker --> core_ghidra_lib
```

The linker command at [src/Makefile:83-85]() combines all object files with the `-shared` flag to produce a dynamically loadable plugin.

**Sources:** [src/Makefile:77](), [src/Makefile:83-85]()

## Platform-Specific Features

### macOS Code Signing

On macOS, the build system automatically signs all compiled dynamic libraries to satisfy system security requirements:

```mermaid
graph TB
    build_complete["Plugin compilation complete"]
    check_codesign["Check for /usr/bin/codesign"]
    
    subgraph "Code Signing"
        sign_target["make sign/macsign"]
        codesign_cmd["codesign -f -s - *.dylib"]
    end
    
    install_target["make install"]
    install_sign["codesign -f -s - $(DESTDIR)$(PLUGDIR)/*.dylib"]
    
    build_complete --> check_codesign
    check_codesign -->|exists| sign_target
    check_codesign -->|missing| install_target
    sign_target --> codesign_cmd
    codesign_cmd --> install_target
    install_target --> install_sign
```

The signing uses ad-hoc signatures (`-s -`) which are sufficient for local development and testing. Production releases may use proper developer certificates.

**Sources:** [src/Makefile:91-96](), [src/Makefile:111-113]()

### Library Extension Detection

The build system dynamically detects the appropriate shared library extension for the platform:

| Platform | `R2_LIBEXT` Value | Plugin Name |
|----------|-------------------|-------------|
| Linux | `.so` | `core_ghidra.so` |
| macOS | `.dylib` | `core_ghidra.dylib` |
| Windows | `.dll` | `core_ghidra.dll` |

This value is queried from radare2 at [src/Makefile:59]() using `r2 -H R2_LIBEXT`.

**Sources:** [src/Makefile:59-67]()

## Installation Mechanics

The installation process handles multiple artifacts and supports both system-wide and user-local installations.

### Installation Flow

```mermaid
graph TB
    subgraph "Installation Targets"
        install["make install"]
        user_install["make user-install"]
    end
    
    subgraph "Plugin Installation"
        create_plugdir["mkdir -p $(DESTDIR)$(PLUGDIR)"]
        remove_old["rm -f old *ghidra*.$(R2_LIBEXT)"]
        copy_plugins["cp -f *.$(R2_LIBEXT) $(DESTDIR)$(PLUGDIR)"]
        remove_legacy["rm -f asm*ghidra* anal*ghidra*"]
    end
    
    subgraph "Binary Installation"
        create_bindir["mkdir -p $(DESTDIR)$(BINDIR)"]
        copy_sleighc["cp -f sleighc $(DESTDIR)$(BINDIR)"]
    end
    
    subgraph "Sleigh Installation"
        ghidra_install["make -C ghidra install"]
        sleigh_data["Copy *.sla, *.lspec, *.pspec, *.cspec"]
    end
    
    subgraph "Code Signing (macOS)"
        sign_installed["codesign -f -s - $(DESTDIR)$(PLUGDIR)/*.$(R2_LIBEXT)"]
    end
    
    install --> create_plugdir
    install --> create_bindir
    user_install --> create_plugdir
    user_install --> create_bindir
    
    create_plugdir --> remove_old
    remove_old --> copy_plugins
    copy_plugins --> remove_legacy
    remove_legacy --> sign_installed
    
    create_bindir --> copy_sleighc
    
    install --> ghidra_install
    ghidra_install --> sleigh_data
```

**Sources:** [src/Makefile:103-113](), [src/Makefile:119-122](), [Makefile.acr:41-43]()

### User Installation Override

User installations redirect plugin and binary paths to user-writable directories:

```makefile
user-install:
    rm -f $(PLUGDIR)/asm*ghidra*.$(R2_LIBEXT)
    rm -f $(PLUGDIR)/anal*ghidra*.$(R2_LIBEXT)
    $(MAKE) install PLUGDIR=$(R2_USER_PLUGINS) BINDIR=$(shell r2pm -H R2PM_BINDIR)
```

This mechanism at [src/Makefile:119-122]() overrides `PLUGDIR` and `BINDIR` variables to point to user-local paths, typically `~/.local/share/radare2/plugins/` and `~/.local/share/radare2/prefix/bin/`.

**Sources:** [src/Makefile:119-125]()

### Legacy Plugin Cleanup

The installation process explicitly removes legacy separate `asm_ghidra` and `anal_ghidra` plugins at [src/Makefile:109-110](), [src/Makefile:120-121](). This ensures that only the unified `core_ghidra` plugin is installed, preventing conflicts from older installation methods.

**Sources:** [src/Makefile:109-110](), [src/Makefile:120-121]()

## Build Dependencies

The ACR/Make system relies on several external dependencies and generated files:

### Dependency Chain

```mermaid
graph TB
    subgraph "Configuration Dependencies"
        configure_script["configure script"]
        config_mk["config.mk"]
        ghidra_deps["ghidra/deps.mk"]
    end
    
    subgraph "Source Dependencies"
        ghidra_native["ghidra-native submodule<br/>(libdecomp_static.a, slgh_static.a)"]
        pugixml["pugixml submodule<br/>(XML parser)"]
        zlib["zlib<br/>(compression, optional)"]
    end
    
    subgraph "Build-time Dependencies"
        radare2["radare2<br/>(headers + libraries)"]
        pkgconfig["pkg-config"]
        cxx_compiler["C++ compiler<br/>(g++, clang++, cl.exe)"]
        make["GNU Make"]
    end
    
    subgraph "Generated Files"
        ghidra_processors["ghidra-processors.txt"]
        object_files[".o object files"]
    end
    
    configure_script --> config_mk
    ghidra_native --> ghidra_deps
    
    config_mk --> make
    ghidra_deps --> make
    
    radare2 --> pkgconfig
    pkgconfig --> config_mk
    
    ghidra_native --> cxx_compiler
    pugixml --> cxx_compiler
    cxx_compiler --> object_files
    
    ghidra_processors --> make
```

**Sources:** [Makefile.acr:1](), [src/Makefile:3-4](), [src/Makefile:28-31]()

### ghidra-processors.txt

The `ghidra-processors.txt` file is created from a default template and configures which processor specifications to compile. It is generated by [Makefile.acr:17-18]():

```makefile
ghidra-processors.txt:
    cp -f ghidra-processors.txt.default ghidra-processors.txt
```

This file is a prerequisite for the main build target, ensuring processor definitions are available before compilation begins.

**Sources:** [Makefile.acr:6](), [Makefile.acr:17-18]()

## Build Workflow Example

A typical build and installation workflow using ACR/Make:

```bash
# 1. Configure the build
./configure --prefix=/usr/local

# 2. Build plugins
make -j4

# 3. Install system-wide (requires root)
sudo make install

# OR: Install to user directory
make user-install

# 4. Verify installation
r2 -H R2_USER_PLUGINS  # Check plugin directory
ls ~/.local/share/radare2/plugins/*ghidra*
```

For developers working on the source:

```bash
# Quick iterative development cycle
make clean
make c  # Parallel build of source only
make user-install

# Address Sanitizer debugging
make asan  # Builds with -fsanitize=address
```

**Sources:** [Makefile.acr:6-8](), [Makefile.acr:10-11](), [Makefile.acr:20-21](), [src/Makefile:79-81]()

## Comparison with Meson Build

The ACR/Make build system differs from Meson in several key aspects:

| Aspect | ACR/Make | Meson |
|--------|----------|-------|
| **Configuration** | Shell-based `configure` script | Python-based `meson setup` |
| **Build Specification** | Makefiles with variable substitution | Declarative `meson.build` files |
| **Parallel Builds** | Manual `-j` flag | Automatic parallelization |
| **Cross-compilation** | Manual compiler toolchain setup | Built-in cross-file support |
| **Platform Support** | Unix-centric (requires MSYS2 on Windows) | Native Windows, Unix, macOS |
| **Dependency Tracking** | Make's timestamp-based | Ninja's graph-based |

The ACR/Make system is preferred for traditional Unix development workflows and provides more direct control over the build process. Meson offers better Windows support and faster incremental builds.

**Sources:** [Makefile.acr:1-55](), [src/Makefile:1-126]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)

</details>



## Purpose and Scope

This document describes the GitHub Actions-based CI/CD pipeline for r2ghidra, which automates building, testing, and releasing the plugin across multiple platforms and configurations. The pipeline validates compatibility with different radare2 installation methods, tests multiple build systems, and generates distribution artifacts for Linux, macOS, and Windows.

For information about the individual build systems being tested, see [Build System Overview](#6.1), [Meson Build](#6.2), and [ACR/Make Build](#6.3). For testing procedures, see [Test Suite Overview](#7.1).

---

## Pipeline Architecture

The CI/CD pipeline is defined in [.github/workflows/ci.yml]() and consists of nine distinct jobs that run on different operating systems and build configurations.

```mermaid
graph TB
    subgraph "Trigger Events"
        PushMaster["Push to master branch"]
        PushTag["Push version tag<br/>(e.g., 5.9.0)"]
        PR["Pull Request"]
    end
    
    subgraph "Build Jobs"
        R2Git["r2git<br/>ubuntu-22.04"]
        LinuxDeb["linux-deb<br/>ubuntu-22.04"]
        LinuxMeson["linux-meson<br/>ubuntu-22.04"]
        LinuxAsan["linux-asan<br/>(disabled)"]
        
        MacOSx64["macos-pkg<br/>x86_64"]
        MacOSarm["macos-pkg<br/>arm64"]
        
        Windows["w64<br/>windows-latest"]
        
        Tarball["tarball<br/>ubuntu-22.04"]
    end
    
    subgraph "Release Pipeline"
        CheckRelease["check_release<br/>Validate tag format"]
        Release["release<br/>Create GitHub Release"]
    end
    
    PushMaster --> R2Git
    PushMaster --> LinuxDeb
    PushMaster --> LinuxMeson
    PushMaster --> MacOSx64
    PushMaster --> MacOSarm
    PushMaster --> Windows
    PushMaster --> Tarball
    
    PR --> R2Git
    PR --> LinuxDeb
    PR --> LinuxMeson
    PR --> MacOSx64
    PR --> MacOSarm
    PR --> Windows
    PR --> Tarball
    
    PushTag --> R2Git
    PushTag --> LinuxDeb
    PushTag --> MacOSx64
    PushTag --> Tarball
    
    LinuxDeb --> CheckRelease
    MacOSx64 --> CheckRelease
    MacOSarm --> CheckRelease
    
    CheckRelease --> Release
```

**Sources:** [.github/workflows/ci.yml:6-13]()

---

## Build Matrix Overview

The pipeline tests r2ghidra across multiple dimensions: operating systems, radare2 installation methods, and build systems.

| Job Name | OS | radare2 Source | Build System | Purpose |
|----------|-----|----------------|--------------|---------|
| `r2git` | ubuntu-22.04 | Git clone (master) | ACR/Make | Validate against latest r2 development |
| `linux-deb` | ubuntu-22.04 | Debian package 6.0.2 | ACR/Make | Test stable r2 release, create artifacts |
| `linux-meson` | ubuntu-22.04 | Debian package 6.0.4 | Meson | Validate Meson build system |
| `macos-pkg` (x86_64) | macos-latest | Build from source 6.0.4 | ACR/Make | macOS Intel distribution |
| `macos-pkg` (arm64) | macos-latest | Build from source 6.0.4 | ACR/Make | macOS Apple Silicon distribution |
| `w64` | windows-latest | Binary package 6.0.4 | Meson/MSVC | Windows distribution |
| `tarball` | ubuntu-22.04 | Debian package 6.0.2 | N/A | Source distribution |
| `linux-asan` | ubuntu-22.04 | Git clone 6.0.4 | ACR/Make | Memory error detection (disabled) |

**Sources:** [.github/workflows/ci.yml:3-4](), [.github/workflows/ci.yml:15-216]()

---

## Job Details

### r2git: Continuous Integration Build

The `r2git` job validates r2ghidra against the latest radare2 development code. This ensures compatibility with upcoming radare2 changes.

```mermaid
graph LR
    Checkout["Checkout r2ghidra<br/>actions/checkout@v5"]
    CloneR2["Clone radare2<br/>git clone --depth=1"]
    InstallR2["Install radare2<br/>sys/install.sh /usr"]
    BuildACR["Build with ACR<br/>./preconfigure && ./configure"]
    UserInstall["User Installation<br/>make user-install"]
    TestUser["Test: ~/.local/share<br/>r2 -qc 'af;pdg' /bin/ls"]
    SystemInstall["System Installation<br/>make install"]
    TestSystem["Test: /usr/lib<br/>r2 -qc 'af;pdg' /bin/ls"]
    Package["Build Debian Package<br/>make -C dist/debian"]
    RunTests["Run Test Suite<br/>make -C test"]
    
    Checkout --> CloneR2
    CloneR2 --> InstallR2
    InstallR2 --> BuildACR
    BuildACR --> UserInstall
    UserInstall --> TestUser
    TestUser --> SystemInstall
    SystemInstall --> TestSystem
    TestSystem --> Package
    Package --> RunTests
```

**Key Steps:**
- Clones radare2 from `https://github.com/radareorg/radare2` (master branch, depth=1)
- Builds and installs radare2 to `/usr` using `sys/install.sh`
- Builds r2ghidra with ACR: `./preconfigure && ./configure --prefix=/usr && make -j4`
- Tests both user-local (`~/.local/share/radare2/plugins`) and system-wide (`/usr/lib/radare2/plugins`) installations
- Validates installation by running `r2 -qc 'af;pdg' /bin/ls` and checking for `entry0` in output
- Creates Debian package and runs full test suite

**Sources:** [.github/workflows/ci.yml:15-35]()

---

### linux-deb: Stable Build and Artifact Generation

The `linux-deb` job builds against a stable radare2 release and generates distribution artifacts including Debian packages and precompiled Sleigh specifications.

```mermaid
graph TB
    Checkout["Checkout r2ghidra"]
    DownloadR2["Download radare2<br/>radare2_6.0.2_amd64.deb<br/>radare2-dev_6.0.2_amd64.deb"]
    InstallDeb["Install with dpkg<br/>sudo dpkg -i *.deb"]
    BuildTest["Build and Test<br/>(same as r2git)"]
    
    subgraph "Artifact Generation"
        BuildDeb["Create Debian Package<br/>make -C dist/debian"]
        UploadDeb["Upload Artifact: linux-deb<br/>dist/debian/*.deb"]
        
        PrecompSleigh["Precompile Sleigh<br/>make dist"]
        UploadSleigh["Upload Artifact: linux-acr-ok<br/>r2ghidra_sleigh-*.zip"]
    end
    
    Checkout --> DownloadR2
    DownloadR2 --> InstallDeb
    InstallDeb --> BuildTest
    BuildTest --> BuildDeb
    BuildDeb --> UploadDeb
    BuildTest --> PrecompSleigh
    PrecompSleigh --> UploadSleigh
```

**Artifacts Produced:**
1. **Debian Package**: `r2ghidra_VERSION_amd64.deb` - Contains compiled plugin
2. **Sleigh Archive**: `r2ghidra_sleigh-VERSION.zip` - Precompiled Sleigh processor specifications

The Sleigh archive is particularly important as it contains pre-compiled `.sla` files for all supported architectures, enabling faster installation on end-user systems.

**Sources:** [.github/workflows/ci.yml:37-71]()

---

### linux-meson: Build System Validation

The `linux-meson` job validates the Meson build system implementation.

```mermaid
graph LR
    Checkout["Checkout"]
    DownloadR2["Download R2<br/>radare2_6.0.4_amd64.deb<br/>radare2-dev_6.0.4_amd64.deb"]
    InstallR2["Install R2<br/>sudo dpkg -i"]
    InstallMeson["Install Meson/Ninja<br/>pip install meson ninja"]
    Build["Configure and Build<br/>./preconfigure<br/>meson b<br/>ninja -C b"]
    Install["Install<br/>sudo ninja -C b install"]
    
    Checkout --> DownloadR2
    DownloadR2 --> InstallR2
    InstallR2 --> InstallMeson
    InstallMeson --> Build
    Build --> Install
```

**Note:** Testing is currently disabled for Meson builds ([.github/workflows/ci.yml:132-139]()) due to installation path issues. The job validates that the Meson build completes successfully but does not verify runtime functionality.

**Sources:** [.github/workflows/ci.yml:113-139]()

---

### macos-pkg: macOS Distribution Builds

The `macos-pkg` job runs as a matrix build targeting both Intel (x86_64) and Apple Silicon (arm64) architectures. Each architecture is built separately on `macos-latest` runners.

```mermaid
graph TB
    Checkout["Checkout r2ghidra"]
    CloneR2["Clone radare2<br/>git clone --depth=1<br/>--branch 6.0.4"]
    
    subgraph "Architecture Matrix"
        BuildR2x64["Build R2 pkg<br/>make -C radare2/dist/macos<br/>ARCH=x86_64"]
        BuildR2arm["Build R2 pkg<br/>make -C radare2/dist/macos<br/>ARCH=arm64"]
    end
    
    InstallR2["Install R2<br/>sudo installer -pkg"]
    
    BuildR2G["Build r2ghidra<br/>./preconfigure<br/>./configure<br/>make -j4"]
    
    UserInstall["User Install<br/>make user-install"]
    
    subgraph "Package Creation"
        PkgMacOS["Create macOS Package<br/>make -C dist/macos ARCH=$$ARCH"]
        InstallDest["Install to DESTDIR<br/>make install DESTDIR=/tmp/r2ghidra"]
        CreateTar["Create Tarball<br/>tar czvf r2ghidra-macos-$$ARCH.tar.gz"]
    end
    
    Test["Test Decompilation<br/>r2 -qc 'af;pdg' test/bins/rec"]
    
    Upload["Upload Artifact<br/>macos-pkg-$$ARCH<br/>r2ghidra-6.0.4-macos-$$ARCH.zip"]
    
    Checkout --> CloneR2
    CloneR2 --> BuildR2x64
    CloneR2 --> BuildR2arm
    BuildR2x64 --> InstallR2
    BuildR2arm --> InstallR2
    InstallR2 --> BuildR2G
    BuildR2G --> UserInstall
    UserInstall --> PkgMacOS
    PkgMacOS --> InstallDest
    InstallDest --> CreateTar
    CreateTar --> Test
    Test --> Upload
```

**Architecture-Specific Details:**
- The build matrix is defined at [.github/workflows/ci.yml:145-149]()
- Each architecture gets a separate artifact: `macos-pkg-x86_64` and `macos-pkg-arm64`
- radare2 is built from source for the target architecture using the `ARCH` environment variable
- Test validation uses `test/bins/rec` binary and checks for `csu_init` in decompiled output

**Sources:** [.github/workflows/ci.yml:141-183]()

---

### w64: Windows Build

The Windows build uses MSVC compiler with Meson build system on `windows-latest` runners.

```mermaid
graph TB
    Checkout["Checkout r2ghidra<br/>actions/checkout@v5"]
    SetupPython["Setup Python 3.12<br/>actions/setup-python@v6"]
    SetupMSVC["Setup MSVC Toolchain<br/>ilammy/msvc-dev-cmd@v1<br/>arch: x64"]
    InstallDeps["Install Dependencies<br/>pip install ninja meson wget"]
    DownloadR2["Download radare2<br/>radare2-6.0.4-w64.zip"]
    ExtractR2["Extract R2<br/>python3 -m zipfile -e"]
    Build["Build r2ghidra<br/>preconfigure.bat<br/>configure.bat<br/>make.bat"]
    Upload["Upload Artifact: w64<br/>destdir/r2ghidra-w64.zip"]
    
    Checkout --> SetupPython
    SetupPython --> SetupMSVC
    SetupMSVC --> InstallDeps
    InstallDeps --> DownloadR2
    DownloadR2 --> ExtractR2
    ExtractR2 --> Build
    Build --> Upload
```

**Windows-Specific Details:**
- Uses Windows batch scripts: `preconfigure.bat`, `configure.bat`, `make.bat`
- Requires Python wget module to download radare2 binary release
- MSVC x64 toolchain is configured via `ilammy/msvc-dev-cmd` action
- Output is packaged in `destdir/r2ghidra-w64.zip`

**Sources:** [.github/workflows/ci.yml:185-216]()

---

### tarball: Source Distribution

The `tarball` job creates source distribution archives in both `.tar.xz` and `.zip` formats.

```mermaid
graph LR
    Checkout["Checkout"]
    InstallR2["Install radare2<br/>radare2_6.0.2_amd64.deb<br/>radare2-dev_6.0.2_amd64.deb"]
    BuildTar["Create Tarballs<br/>make -C dist/tarball"]
    Upload["Upload Artifact: tarball<br/>r2ghidra-VERSION.tar.xz<br/>r2ghidra-VERSION.zip"]
    
    Checkout --> InstallR2
    InstallR2 --> BuildTar
    BuildTar --> Upload
```

**Sources:** [.github/workflows/ci.yml:73-90]()

---

## Testing Strategy

Testing is integrated into the build jobs at multiple stages:

### Smoke Test Pattern

Most jobs use a consistent smoke test to verify basic functionality:

```bash
R2_DEBUG=1 r2 -qc 'af;pdg' /bin/ls | tee a.txt && grep entry0 a.txt
```

This test:
1. Analyzes functions in `/bin/ls`: `af` command
2. Decompiles the current function: `pdg` command  
3. Captures output to `a.txt`
4. Verifies that `entry0` symbol appears in decompiled output

**Sources:** [.github/workflows/ci.yml:27](), [.github/workflows/ci.yml:52]()

### Installation Testing

The `r2git` and `linux-deb` jobs test both installation methods:
1. **User Installation**: Plugins installed to `~/.local/share/radare2/plugins/` via `make user-install`
2. **System Installation**: Plugins installed to `/usr/lib/radare2/plugins/` via `sudo make install`

Each installation is verified with the smoke test to ensure the plugin loads correctly from both locations.

**Sources:** [.github/workflows/ci.yml:25-31](), [.github/workflows/ci.yml:50-56]()

### Full Test Suite

The `r2git` job runs the complete test suite with `make -C test` after successful smoke tests. This validates decompilation accuracy across multiple test cases and architectures.

**Sources:** [.github/workflows/ci.yml:34-35]()

### Architecture-Specific Tests

The macOS job uses a different test binary and validation pattern:

```bash
r2 -qc 'af;pdg' test/bins/rec | tee a.txt
grep csu_init a.txt
```

This tests the `test/bins/rec` binary and verifies that the `csu_init` function is successfully decompiled.

**Sources:** [.github/workflows/ci.yml:176-178]()

---

## Artifact Management

Artifacts are collected using `actions/upload-artifact@v5` and organized by job name.

### Artifact Inventory

| Artifact Name | Contents | Producing Job | Purpose |
|--------------|----------|---------------|---------|
| `linux-deb` | `r2ghidra_VERSION_amd64.deb` | linux-deb | Debian/Ubuntu installation |
| `linux-acr-ok` | `r2ghidra_sleigh-VERSION.zip` | linux-deb | Precompiled Sleigh specs |
| `macos-pkg-x86_64` | `r2ghidra-VERSION-macos-x86_64.zip` | macos-pkg | macOS Intel package |
| `macos-pkg-arm64` | `r2ghidra-VERSION-macos-arm64.zip` | macos-pkg | macOS Apple Silicon package |
| `tarball` | `r2ghidra-VERSION.tar.xz`, `r2ghidra-VERSION.zip` | tarball | Source distribution |
| `w64` | `r2ghidra-w64.zip` | w64 | Windows binaries |

**Sources:** [.github/workflows/ci.yml:59-71](), [.github/workflows/ci.yml:179-183](), [.github/workflows/ci.yml:86-90](), [.github/workflows/ci.yml:213-216]()

### Artifact Download

Artifacts are automatically downloaded during the release process using `actions/download-artifact@v6`, which places them in `dist/artifacts/` organized by artifact name.

**Sources:** [.github/workflows/ci.yml:253-256]()

---

## Release Automation

The release process is triggered when a version tag (starting with a digit) is pushed to the repository.

```mermaid
graph TB
    PushTag["Push Version Tag<br/>(e.g., 5.9.0)"]
    
    subgraph "check_release Job"
        CheckoutCode["Checkout with History<br/>fetch-depth: 0"]
        ValidateTag["Validate Tag Format<br/>git describe --exact-match<br/>awk '/^[0-9]+\.[0-9]+/'"]
        SetOutput["Set Outputs<br/>is_release: yes/no<br/>tag_name: X.Y.Z"]
    end
    
    subgraph "release Job"
        CondCheck["Condition Check<br/>is_release == 'yes'"]
        ExtractVersion["Extract Version<br/>./configure -qV"]
        PrepareNotes["Create Release Notes<br/>echo Release > RELEASE_NOTES.md"]
        DownloadArtifacts["Download All Artifacts<br/>actions/download-artifact@v6"]
        CreateRelease["Create GitHub Release<br/>softprops/action-gh-release@v2"]
    end
    
    subgraph "Uploaded Files"
        DebFile["r2ghidra_VERSION_amd64.deb"]
        SleighFile["r2ghidra_sleigh-VERSION.zip"]
        MacX64["r2ghidra-VERSION-macos-x86_64.zip"]
        MacArm["r2ghidra-VERSION-macos-arm64.zip"]
        TarXZ["r2ghidra-VERSION.tar.xz"]
        Zip["r2ghidra-VERSION.zip"]
    end
    
    PushTag --> CheckoutCode
    CheckoutCode --> ValidateTag
    ValidateTag --> SetOutput
    SetOutput --> CondCheck
    CondCheck --> ExtractVersion
    ExtractVersion --> PrepareNotes
    PrepareNotes --> DownloadArtifacts
    DownloadArtifacts --> CreateRelease
    
    CreateRelease --> DebFile
    CreateRelease --> SleighFile
    CreateRelease --> MacX64
    CreateRelease --> MacArm
    CreateRelease --> TarXZ
    CreateRelease --> Zip
```

### Release Workflow Details

**check_release Job:**
- Depends on `linux-deb` and `macos-pkg` jobs completing successfully
- Checks if the tag matches numeric version pattern (e.g., `5.9.0`)
- Uses `git describe --exact-match --tags` to validate the tag
- Outputs `is_release=yes` and `tag_name=X.Y.Z` if valid, otherwise `is_release=no`

**release Job:**
- Only runs if `is_release == 'yes'` from `check_release`
- Extracts version using `./configure -qV` 
- Downloads all artifacts to `dist/artifacts/`
- Creates GitHub release with `softprops/action-gh-release@v2`
- Uploads six distribution files to the release
- Release is marked as non-draft and non-prerelease

**Sources:** [.github/workflows/ci.yml:218-273]()

### Version Extraction

The version is extracted using the configure script:

```bash
echo "branch=`./configure -qV`" >> $GITHUB_OUTPUT
```

This output is then used in file paths to match artifacts with the correct version number.

**Sources:** [.github/workflows/ci.yml:248-250]()

---

## Trigger Conditions

The pipeline triggers are defined at the workflow level:

```yaml
on:
  push:
    branches:
      - master
    tags:
      - '[0-9]*.*.*'
  pull_request:
```

### Trigger Behavior

| Event | Branches/Tags | Jobs Run | Artifacts Uploaded | Release Created |
|-------|---------------|----------|-------------------|----------------|
| Push to `master` | master branch | All build jobs | Yes | No |
| Pull Request | Any branch | All build jobs | Yes | No |
| Push tag `X.Y.Z` | Numeric tag | All build jobs | Yes | Yes (if valid) |

**Note:** The `w64` job is currently excluded from the `check_release` dependencies ([.github/workflows/ci.yml:227]()), meaning Windows builds don't block release creation.

**Sources:** [.github/workflows/ci.yml:6-12](), [.github/workflows/ci.yml:218-241]()

---

## Environment Variables

Global environment variables are defined at the workflow level:

```yaml
env:
  R2V: 6.0.4
```

The `R2V` variable specifies the radare2 version used for most builds. This allows easy version updates across all jobs by modifying a single value.

Individual jobs can override or extend the environment:
- `macos-pkg` sets `ARCH` from the build matrix
- Jobs use `GITHUB_OUTPUT`, `GITHUB_TOKEN`, and other GitHub Actions built-in variables

**Sources:** [.github/workflows/ci.yml:3-4](), [.github/workflows/ci.yml:148-149]()

---

## Disabled Jobs

### linux-asan: Address Sanitizer Build

The Address Sanitizer build is currently disabled via conditional:

```yaml
if: ${{ false }}  # disable for now
```

This job would build r2ghidra with address sanitizer instrumentation to detect memory errors. When enabled, it:
- Builds radare2 from git (version 6.0.4 tag)
- Compiles r2ghidra with `make asan`
- Builds Sleigh specs with `make -C src sleigh-build`
- Runs the standard smoke test

The job is preserved in the workflow but skipped during execution.

**Sources:** [.github/workflows/ci.yml:92-111]()

---

# Page: Testing and Quality Assurance

# Testing and Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [test/db/extras/anal_ghidra](test/db/extras/anal_ghidra)
- [test/db/extras/ghidra](test/db/extras/ghidra)
- [test/db/extras/r2ghidra](test/db/extras/r2ghidra)

</details>



This document describes the test suite, testing infrastructure, and quality assurance processes for r2ghidra. It covers the organization of test cases, the CI/CD pipeline that validates changes across multiple platforms, and patterns for writing and running tests. For information about the build system that produces the artifacts being tested, see [Build System](#6).

## Test Suite Overview

r2ghidra uses radare2's test framework for automated testing. The test suite validates decompilation functionality, instruction analysis, architecture support, output formatting, and integration with radare2's features across multiple platforms and architectures.

### Test Framework and Structure

Tests are organized in the `test/db/extras/` directory following radare2's test specification format. Each test case consists of:

- **NAME**: Test identifier
- **FILE**: Binary file to test against (from `test/bins/`)
- **ARGS**: Optional command-line arguments
- **EXPECT**: Expected output
- **CMDS**: Radare2 commands to execute
- **RUN**: Marker indicating end of test case

**Test Organization Structure**

```mermaid
graph TB
    TestRoot["test/"]
    
    TestRoot --> DB["db/"]
    TestRoot --> Bins["bins/"]
    
    DB --> ExtrasDir["extras/"]
    
    ExtrasDir --> R2Ghidra["r2ghidra<br/>(Decompilation Tests)"]
    ExtrasDir --> AnalGhidra["anal_ghidra<br/>(Analysis Tests)"]
    ExtrasDir --> Ghidra["ghidra<br/>(General Tests)"]
    
    Bins --> ELF["elf/<br/>crackme0x05, hello_world"]
    Bins --> DecTest["dectest32, dectest64"]
    Bins --> MachO["mach0/arg"]
    Bins --> MZ["mz/unzip.exe"]
    Bins --> PRG["prg/t01.prg"]
    Bins --> Others["rec, strings, hello-arm"]
    
    R2Ghidra --> DecompTests["Basic Decompilation<br/>Output Formats<br/>Configuration Options"]
    AnalGhidra --> AnalTests["Instruction Analysis<br/>ESIL Generation<br/>Opcode Types"]
    Ghidra --> IntegTests["Integration Tests<br/>Type System<br/>Comments"]
    
    style TestRoot fill:#f9f9f9
    style DB fill:#f0f0f0
    style ExtrasDir fill:#e8e8e8
```

Sources: [test/db/extras/r2ghidra:1-2392](), [test/db/extras/anal_ghidra:1-257](), [test/db/extras/ghidra:1-2639]()

### Running Tests

Tests are executed using radare2's test runner through the Makefile:

```bash
# Run all tests
make -C test

# Tests are also run in CI pipeline
```

The test runner compares actual command output against expected output, reporting any mismatches as failures.

Sources: [.github/workflows/ci.yml:34-35]()

## Test Categories

### Decompilation Tests

Located in [test/db/extras/r2ghidra]() and [test/db/extras/ghidra](), these tests validate core decompilation functionality across various architectures and binary formats.

**Architecture Coverage**

| Architecture | Test Files | Features Tested |
|--------------|------------|-----------------|
| x86 (16/32/64-bit) | crackme0x05, hello_world, unzip.exe | Basic decompilation, Real Mode, 64-bit addressing |
| ARM/AARCH64 | hello-arm | ARM-specific constructs, v7/v8A variants |
| 6502 | t01.prg | 8-bit architecture, stack operations |
| MIPS, PowerPC, RISC-V | Various | Endianness variants, calling conventions |
| x86 Real Mode | unzip.exe | Segmented addressing, 16-bit operations |

Example test case structure from [test/db/extras/r2ghidra:1-26]():

```
NAME=x86_32
FILE=bins/elf/crackme0x05
EXPECT=<<EOF
x86:LE:32:default:gcc

uint main(void)

{
    uchar auStack_7c [120];
    
    sym.imp.printf("IOLI Crackme Level 0x05\n");
    sym.imp.printf("Password: ");
    sym.imp.scanf(0x80486b2,auStack_7c);
    sym.check(auStack_7c);
    return 0;
}

EOF
CMDS=<<EOF
pdgss
s main
af
pdg
EOF
RUN
```

Sources: [test/db/extras/r2ghidra:1-100](), [test/db/extras/ghidra:1-100]()

### Output Format Tests

Tests validate multiple output formats provided by the `pdg*` command family:

**Output Format Test Matrix**

| Command | Format | Test Location | Purpose |
|---------|--------|---------------|---------|
| `pdg` | Plain C text | [test/db/extras/r2ghidra:1-26]() | Human-readable decompilation |
| `pdga` | Assembly-annotated | [test/db/extras/r2ghidra:27-67]() | Side-by-side assembly/C view |
| `pdgj` | JSON with annotations | [test/db/extras/r2ghidra:295-720]() | Machine-parseable with metadata |
| `pdgx` | XML AST | [test/db/extras/ghidra:1728-2230]() | Full Ghidra decompiler output |
| `pdgsd` | P-code disassembly | [test/db/extras/r2ghidra:2394-2500]() | Low-level IR representation |
| `pdg*` | radare2 commands | [test/db/extras/ghidra:1758-1765]() | Comment injection format |
| `pdgo` | Offset-annotated | [test/db/extras/r2ghidra:2232-2262]() | Per-line address mapping |

Sources: [test/db/extras/r2ghidra:27-67](), [test/db/extras/r2ghidra:295-720](), [test/db/extras/ghidra:1728-2639]()

### Analysis Plugin Tests

Located in [test/db/extras/anal_ghidra](), these tests validate the `anal_ghidra.cpp` plugin functionality including instruction analysis, ESIL generation, and opcode metadata.

**Analysis Test Pattern**

```mermaid
graph LR
    WriteOp["wx<br/>(Write Opcode)"]
    Disasm["pd 1<br/>(Disassemble)"]
    Analyze["ao<br/>(Analyze Op)"]
    Verify["grep type<br/>(Verify Type)"]
    
    WriteOp --> Disasm
    Disasm --> Analyze
    Analyze --> Verify
    
    Verify --> Types["Operation Types:<br/>mov, cmp, load,<br/>store, add, sub,<br/>mul, div, etc."]
```

Example from [test/db/extras/anal_ghidra:1-73]():

```
NAME=x86:LE:32:default:gcc
ARGS=-a x86
FILE=malloc://2048
EXPECT=<<EOF
            0x00000000      89e1           mov ecx, esp
type: mov
----
            0x00000000      a168a00408     mov eax, dword [0x804a068]
type: mov
----
EOF
CMDS=<<EOF
e asm.cpu=x86
e asm.bits=32
pdga
wx 89e1
pd 1
ao | grep type
?e ----
wx a168a00408
pd 1
ao | grep type
?e ----
EOF
RUN
```

Sources: [test/db/extras/anal_ghidra:1-257]()

### Configuration and Feature Tests

Tests validate r2ghidra configuration options and advanced features:

**Configuration Test Coverage**

| Feature | Configuration | Test File | Line Range |
|---------|---------------|-----------|------------|
| Raw pointer display | `r2ghidra.rawptr` | test/db/extras/r2ghidra | [233-261]() |
| Global variable naming | `r2ghidra.rawptr` | test/db/extras/r2ghidra | [263-293]() |
| Variable annotations | JSON output | test/db/extras/r2ghidra | [295-720]() |
| Type system | `to`, `afvb`, `afvt` | test/db/extras/r2ghidra | [1304-1380]() |
| Comment integration | `CCu` | test/db/extras/ghidra | [2502-2567]() |
| Architecture switching | `pdga`, `pdgss` | test/db/extras/r2ghidra | [27-67]() |

Sources: [test/db/extras/r2ghidra:233-293](), [test/db/extras/ghidra:2502-2567]()

## CI/CD Pipeline

The GitHub Actions CI/CD pipeline defined in [.github/workflows/ci.yml]() performs comprehensive multi-platform testing on every push and pull request.

**CI/CD Pipeline Architecture**

```mermaid
graph TB
    Trigger["Git Push/PR<br/>Tag Push"]
    
    Trigger --> Jobs["Parallel Jobs"]
    
    Jobs --> R2Git["r2git<br/>ubuntu-22.04"]
    Jobs --> LinuxDeb["linux-deb<br/>ubuntu-22.04"]
    Jobs --> LinuxMeson["linux-meson<br/>ubuntu-22.04"]
    Jobs --> MacOSPkg["macos-pkg<br/>macos-latest<br/>x86_64 + arm64"]
    Jobs --> W64["w64<br/>windows-latest"]
    
    R2Git --> R2GitSteps["1. Clone radare2 from git<br/>2. Build with ACR<br/>3. User install<br/>4. Test oneliner<br/>5. System install<br/>6. Test oneliner<br/>7. Run test suite"]
    
    LinuxDeb --> LinuxDebSteps["1. Install r2 from .deb<br/>2. Build with ACR<br/>3. Test installations<br/>4. Package for Debian<br/>5. Precompile Sleigh<br/>6. Upload artifacts"]
    
    LinuxMeson --> LinuxMesonSteps["1. Install r2 from .deb<br/>2. Build with Meson<br/>3. System install<br/>4. (Tests disabled)"]
    
    MacOSPkg --> MacOSSteps["1. Build r2 .pkg<br/>2. Install r2<br/>3. Build r2ghidra<br/>4. User install<br/>5. Test binary<br/>6. Package & upload"]
    
    W64 --> W64Steps["1. Download r2 zip<br/>2. Build with MSVC<br/>3. Upload artifact"]
    
    R2GitSteps --> TestSuccess["Test Suite Pass"]
    LinuxDebSteps --> ArtifactsReady["Artifacts Ready"]
    MacOSSteps --> ArtifactsReady
    W64Steps --> ArtifactsReady
    
    ArtifactsReady --> CheckRelease["check_release<br/>(on tag push)"]
    CheckRelease --> Release["release<br/>(numeric tags only)"]
    
    Release --> PublishArtifacts["Publish to GitHub:<br/>- .deb packages<br/>- Sleigh specs<br/>- macOS packages<br/>- Tarballs"]
```

Sources: [.github/workflows/ci.yml:1-274]()

### Build Matrix Strategy

The CI pipeline tests r2ghidra against multiple radare2 installation methods and build systems:

**Testing Matrix**

| Job | OS | r2 Source | Build System | Purpose |
|-----|----|-----------|--------------|---------| 
| `r2git` | Ubuntu 22.04 | Git HEAD | ACR/Make | Test against latest r2 development |
| `linux-deb` | Ubuntu 22.04 | Debian packages (6.0.2) | ACR/Make | Test with stable r2 release |
| `linux-meson` | Ubuntu 22.04 | Debian packages (6.0.4) | Meson | Test Meson build system |
| `macos-pkg` | macOS Latest | Git tag (6.0.4) | ACR/Make | Test on macOS (x86_64 + arm64) |
| `w64` | Windows Latest | Release zip (6.0.4) | MSVC/Meson | Test on Windows |

Sources: [.github/workflows/ci.yml:15-217]()

### Test Execution in CI

**r2git Job Test Flow**

```mermaid
sequenceDiagram
    participant CI as "GitHub Actions"
    participant R2 as "radare2 Build"
    participant R2G as "r2ghidra Build"
    participant Tests as "Test Suite"
    
    CI->>R2: git clone --depth=1 radare2
    CI->>R2: sys/install.sh /usr
    R2-->>CI: radare2 installed (system)
    
    CI->>R2G: ./preconfigure && ./configure
    CI->>R2G: make -j4
    CI->>R2G: make user-install
    R2G-->>CI: Installed to ~/.local/share/radare2/plugins
    
    CI->>Tests: R2_DEBUG=1 r2 -qc 'af;pdg' /bin/ls
    Tests-->>CI: Check for "entry0" in output
    
    CI->>R2G: make user-uninstall
    CI->>R2G: sudo make install
    R2G-->>CI: Installed to /usr/lib/radare2/plugins
    
    CI->>Tests: R2_DEBUG=1 r2 -qc 'af;pdg' /bin/ls
    Tests-->>CI: Check for "entry0" in output
    
    CI->>Tests: make -C test
    Tests-->>CI: Full test suite results
```

Sources: [.github/workflows/ci.yml:15-35]()

Key test commands executed:

- **Oneliner test**: `R2_DEBUG=1 r2 -qc 'af;pdg' /bin/ls | tee a.txt && grep entry0 a.txt` validates basic decompilation [.github/workflows/ci.yml:27-31]()
- **Full suite**: `make -C test` runs all test cases in [test/db/extras/]() [.github/workflows/ci.yml:34-35]()

### Artifact Generation

The `linux-deb` job produces distributable artifacts:

1. **Debian Package**: `r2ghidra_VERSION_amd64.deb` [.github/workflows/ci.yml:57-64]()
2. **Sleigh Specifications**: `r2ghidra_sleigh-VERSION.zip` - precompiled Sleigh processor specs [.github/workflows/ci.yml:65-71]()

These artifacts are uploaded and published on tagged releases [.github/workflows/ci.yml:237-273]().

Sources: [.github/workflows/ci.yml:37-91]()

## Test Examples and Patterns

### Basic Decompilation Test Pattern

A typical decompilation test follows this structure:

1. Select architecture and binary
2. Perform analysis (`af` or `aaa`)
3. Optionally configure type information
4. Execute decompilation command
5. Verify expected output

**Example: x86-64 Decompilation** from [test/db/extras/r2ghidra:69-100]():

```
NAME=x86_64
FILE=bins/elf/hello_world
CMDS=<<EOF
pdgss          # Set Sleigh language automatically
s main         # Seek to main function
af             # Analyze function
pdg            # Decompile to C
EOF
EXPECT=<<EOF
x86:LE:64:default:gcc

void main(void)
{
    int iVar1;
    int iVar2;
    int64_t iVar3;
    
    iVar1 = sym.imp.strlen(0x8d4);
    iVar2 = sym.imp.strlen(0x8da);
    iVar3 = sym.imp.malloc(iVar2 + iVar1 + 1);
    if (iVar3 != 0) {
        sym.imp.strcpy(iVar3,0x8d4);
        sym.imp.strcat(iVar3,0x8da);
        sym.imp.puts(iVar3);
        sym.imp.free(iVar3);
    }
    return;
}
EOF
```

Sources: [test/db/extras/r2ghidra:69-100]()

### Multi-Architecture Testing Pattern

Tests validate consistent behavior across architectures by testing the same functionality on different platforms:

**Example: Architecture Variants** from [test/db/extras/r2ghidra:1-230]():

- x86-32: [1-26]() - Tests 32-bit x86 with gcc calling convention
- x86-64: [69-100]() - Tests 64-bit x86 with extended addressing
- x86-16 Real Mode: [102-161]() - Tests segmented 16-bit mode
- 6502: [197-230]() - Tests 8-bit architecture with different conventions

Sources: [test/db/extras/r2ghidra:1-230]()

### Type System Integration Tests

Complex tests validate r2ghidra's integration with radare2's type system:

**Type System Test Flow** from [test/db/extras/r2ghidra:1304-1380]():

```mermaid
graph TD
    LoadTypes["to bins/types.h<br/>(Load Type Definitions)"]
    Analysis["aaa<br/>(Auto Analysis)"]
    SetVarTypes["afvb 8 bright Bright *<br/>afvb 12 argc int32_t<br/>afvb 16 argv const char **<br/>(Set Variable Types)"]
    Decompile["pdg<br/>(Decompile with Types)"]
    Verify["Verify:<br/>- Struct member access<br/>- Pointer arithmetic<br/>- Type-correct operations"]
    
    LoadTypes --> Analysis
    Analysis --> SetVarTypes
    SetVarTypes --> Decompile
    Decompile --> Verify
```

The test validates:
- Struct type resolution
- Typedef handling
- Function parameter types
- Local variable types

Sources: [test/db/extras/r2ghidra:1304-1380](), [test/db/extras/ghidra:1304-1470]()

### JSON Annotation Tests

Tests validate the JSON output format with rich annotation metadata:

**Annotation Types Tested** from [test/db/extras/r2ghidra:295-720]():

| Annotation Type | Purpose | Test Coverage |
|-----------------|---------|---------------|
| `syntax_highlight` | Datatype/keyword coloring | All tokens |
| `function_name` | Function references with offsets | Function calls |
| `function_parameter` | Parameter usage tracking | Signature and body |
| `local_variable` | Local variable references | All scopes |
| `global_variable` | Global data references | Memory accesses |
| `constant_variable` | Literal values and strings | Constants |
| `offset` | Address mapping | Per-statement |

Example structure from [test/db/extras/r2ghidra:295-326]():

```json
{
  "code": "\nulong main(uint param_1,ulong param_2)\n\n{...",
  "annotations": [
    {
      "start": 1,
      "end": 6,
      "type": "syntax_highlight",
      "syntax_highlight": "datatype"
    },
    {
      "start": 7,
      "end": 11,
      "type": "function_name",
      "name": "main",
      "offset": 4198782
    }
  ]
}
```

Sources: [test/db/extras/r2ghidra:295-720](), [test/db/extras/ghidra:295-1302]()

### P-code Disassembly Tests

Tests validate the low-level P-code (SLEIGH intermediate representation) output:

**P-code Test Pattern** from [test/db/extras/r2ghidra:2394-2500]():

```
NAME=pdgsd
FILE=bins/elf/crackme0x05
CMDS=<<EOF
s main
pi 8                    # Print 8 instructions
?e -----
pdgsd 8~!STORE         # P-code disassembly, filter out STORE ops
EOF
EXPECT=<<EOF
0x08048540: PUSH EBP
    (unique,0x20b00,4) = COPY EBP
    ESP = INT_SUB ESP, 0x4
0x08048541: MOV EBP,ESP
    EBP = COPY ESP
...
EOF
```

P-code operations tested:
- `COPY`, `INT_SUB`, `INT_ADD` - Arithmetic
- `INT_LESS`, `INT_EQUAL` - Comparisons
- `INT_AND`, `INT_OR` - Bitwise operations
- `INT_RIGHT`, `INT_SCARRY` - Shifts and flags

Sources: [test/db/extras/r2ghidra:2394-2500]()

### Edge Cases and Error Handling

**Special Cases Tested**:

1. **Raw Pointer Display** [test/db/extras/r2ghidra:233-261]() - Tests `r2ghidra.rawptr` configuration for showing literal addresses vs. symbol names

2. **Recursive Types** [test/db/extras/ghidra:2568-2596]() - Tests linked list and self-referential struct handling

3. **String Encodings** [test/db/extras/ghidra:2598-2638]() - Tests UTF-8, UTF-16, and wide string support

4. **Bad Instruction Data** [test/db/extras/r2ghidra:1705-1726]() - Tests handling of invalid/truncated instructions

5. **Comment Integration** [test/db/extras/ghidra:2502-2567]() - Tests preservation of radare2 comments in decompiled output

Sources: [test/db/extras/r2ghidra:233-261](), [test/db/extras/ghidra:1705-2638]()

## Quality Assurance Practices

### Test Coverage Areas

The test suite provides comprehensive coverage across multiple dimensions:

**Coverage Matrix**

```mermaid
graph TB
    Coverage["Test Coverage"]
    
    Coverage --> Functional["Functional Testing"]
    Coverage --> Integration["Integration Testing"]
    Coverage --> Platform["Platform Testing"]
    Coverage --> Regression["Regression Testing"]
    
    Functional --> FunctionalAreas["- Decompilation accuracy<br/>- Output formats<br/>- Configuration options<br/>- Command variants"]
    
    Integration --> IntegrationAreas["- Type system (to/afvt)<br/>- Comments (CCu)<br/>- Analysis (af/aaa)<br/>- Symbol resolution"]
    
    Platform --> PlatformAreas["- Ubuntu 22.04<br/>- macOS (x86_64/arm64)<br/>- Windows 64-bit<br/>- Multiple r2 versions"]
    
    Regression --> RegressionAreas["- Previous bugs<br/>- Architecture regressions<br/>- Format compatibility<br/>- API stability"]
```

Sources: [.github/workflows/ci.yml:1-274](), [test/db/extras/r2ghidra:1-2392]()

### Testing Workflow

**Developer Testing Process**:

1. **Local Testing**: Run `make -C test` before committing changes
2. **PR Validation**: CI automatically runs full test suite on pull requests
3. **Multi-Platform Check**: All platform jobs must pass before merge
4. **Release Validation**: Tagged commits trigger artifact generation and comprehensive testing

**Test Failure Investigation**:

When tests fail, the pipeline provides:
- Exact command that failed [.github/workflows/ci.yml:27-31]()
- Expected vs actual output comparison
- Debug output when `R2_DEBUG=1` is enabled
- Build logs for each platform

Sources: [.github/workflows/ci.yml:15-274]()

### Test Maintenance

**Adding New Tests**:

1. Create test binary in `test/bins/` (if needed)
2. Add test case to appropriate file in `test/db/extras/`
3. Follow naming convention: descriptive NAME with architecture/feature
4. Include expected output inline or in heredoc format
5. Test locally with `make -C test`
6. Verify CI passes on pull request

**Test Organization Principles**:

- `r2ghidra`: Primary decompilation functionality tests
- `anal_ghidra`: Analysis plugin specific tests (instruction analysis, ESIL)
- `ghidra`: Integration tests with radare2 features (types, comments, formats)

Sources: [test/db/extras/r2ghidra:1-10](), [test/db/extras/anal_ghidra:1-10](), [test/db/extras/ghidra:1-10]()

---

# Page: Test Suite Overview

# Test Suite Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/db/extras/anal_ghidra](test/db/extras/anal_ghidra)
- [test/db/extras/ghidra](test/db/extras/ghidra)
- [test/db/extras/r2ghidra](test/db/extras/r2ghidra)

</details>



## Purpose and Scope

This document describes the test suite for r2ghidra, covering test organization, test formats, and execution procedures. The test suite validates decompilation functionality, architecture support, and plugin integration across multiple platforms and binary formats. For details on extending r2ghidra with custom functionality, see [Extending r2ghidra](#8.2). For information on debugging failed tests, see [Debugging and Troubleshooting](#8.1).

## Test Framework

r2ghidra uses radare2's built-in test framework, which executes command sequences against binary files and compares actual output to expected results. Tests are defined in structured text files under the `test/db/extras/` directory.

### Test File Locations

| Test File | Purpose | Primary Focus |
|-----------|---------|---------------|
| `test/db/extras/r2ghidra` | Core decompilation tests | `pdg*` commands, output formats, type handling |
| `test/db/extras/anal_ghidra` | Analysis plugin tests | Instruction analysis, ESIL generation, opcode types |
| `test/db/extras/ghidra` | Decompilation feature tests | Advanced features, annotations, edge cases |

Sources: [test/db/extras/r2ghidra](), [test/db/extras/anal_ghidra](), [test/db/extras/ghidra]()

## Test Case Structure

Each test case follows a standardized format with multiple sections:

```
NAME=<test_name>
FILE=<binary_path>
ARGS=<optional_arguments>
EXPECT=<<EOF
<expected_output>
EOF
CMDS=<<EOF
<radare2_commands>
EOF
RUN
```

### Test Section Definitions

```mermaid
graph TB
    TestCase["Test Case Block"]
    
    NAME["NAME<br/>Test identifier"]
    FILE["FILE<br/>Binary file path"]
    ARGS["ARGS<br/>Optional CLI args"]
    EXPECT["EXPECT<br/>Expected output"]
    CMDS["CMDS<br/>Command sequence"]
    RUN["RUN<br/>Execution marker"]
    
    TestCase --> NAME
    TestCase --> FILE
    TestCase --> ARGS
    TestCase --> EXPECT
    TestCase --> CMDS
    TestCase --> RUN
    
    NAME --> |"identifies"| TestID["Unique test name"]
    FILE --> |"specifies"| BinFile["bins/elf/crackme0x05<br/>bins/dectest32<br/>bins/mach0/arg"]
    ARGS --> |"configures"| Runtime["-a x86<br/>-B 0x1000000000000000"]
    EXPECT --> |"defines"| Output["Plain text<br/>JSON<br/>XML"]
    CMDS --> |"executes"| R2Cmds["pdg<br/>pdgj<br/>pdgx<br/>pdga"]
```

Sources: [test/db/extras/r2ghidra:1-25](), [test/db/extras/r2ghidra:69-100]()

## Test Categories

### Decompilation Tests

Tests for the core decompilation pipeline implemented in [src/core_ghidra.cpp]():

**Basic Decompilation:**
- Plain text output via `pdg` command
- Assembly view via `pdga` command  
- Architecture identification via `pdgss` command

**Output Format Tests:**
- JSON output via `pdgj` command (annotations, offsets, syntax highlighting)
- XML output via `pdgx` command (AST representation, save state)
- Comment integration via `pdg*` commands

**Type System Tests:**
- Function parameter types
- Local variable types
- Global variable handling
- Typedef resolution
- Struct and enum handling

Example test validating JSON annotation output:

Sources: [test/db/extras/r2ghidra:295-720](), [test/db/extras/ghidra:295-720]()

### Architecture Support Tests

```mermaid
graph TB
    subgraph "Architecture Tests"
        X86Tests["x86 Tests"]
        ARMTests["ARM Tests"]
        MIPSTests["MIPS Tests"]
        OtherTests["Other Architectures"]
    end
    
    subgraph "x86 Variants"
        X86_16["x86:LE:16:Real Mode"]
        X86_32["x86:LE:32:default:gcc"]
        X86_64["x86:LE:64:default:gcc"]
    end
    
    subgraph "ARM Variants"
        ARM_32["ARM:LE:32:v7"]
        AARCH64["AARCH64:LE:64:v8A"]
    end
    
    subgraph "Other Architectures"
        MIPS["MIPS:LE:32:default"]
        PPC["PowerPC:BE:32:default"]
        RISCV["RISCV:LE:64:default"]
        V850["V850:LE:32:default"]
        Arch6502["6502:LE:16:default"]
    end
    
    X86Tests --> X86_16
    X86Tests --> X86_32
    X86Tests --> X86_64
    
    ARMTests --> ARM_32
    ARMTests --> AARCH64
    
    OtherTests --> MIPS
    OtherTests --> PPC
    OtherTests --> RISCV
    OtherTests --> V850
    OtherTests --> Arch6502
```

Architecture tests verify correct Sleigh language selection and decompilation across processor variants. Test binaries are located in the `bins/` directory hierarchy.

Sources: [test/db/extras/r2ghidra:1-25](), [test/db/extras/r2ghidra:69-100](), [test/db/extras/r2ghidra:102-161](), [test/db/extras/r2ghidra:197-230]()

### Analysis Plugin Tests

Tests for instruction-level analysis implemented in [src/anal_ghidra.cpp]() and [src/SleighAsm.cpp]():

**Instruction Type Classification:**
```
type: mov      # Data movement
type: load     # Memory read
type: store    # Memory write  
type: cmp      # Comparison
type: add      # Arithmetic
type: mul      # Multiplication
type: div      # Division
```

**ESIL Generation:**
Tests validate ESIL (Evaluable Strings Intermediate Language) generation from Sleigh P-code for use in radare2's analysis framework.

**Register Profile Tests:**
Verify correct register mapping for architecture variants via the `r2ghidra_regs` function.

Sources: [test/db/extras/anal_ghidra:1-170](), [test/db/extras/anal_ghidra:172-192](), [test/db/extras/anal_ghidra:194-256]()

## Running Tests

### Command Execution Flow

```mermaid
graph LR
    TestFile["Test File<br/>test/db/extras/r2ghidra"]
    TestRunner["radare2 Test Runner<br/>r2r"]
    R2Process["radare2 Process"]
    R2Ghidra["r2ghidra Plugin"]
    Output["Test Output"]
    Compare["Output Comparison"]
    Result["Pass/Fail Result"]
    
    TestFile --> |"parsed by"| TestRunner
    TestRunner --> |"spawns"| R2Process
    R2Process --> |"loads"| R2Ghidra
    R2Ghidra --> |"executes CMDS"| Output
    Output --> |"compared to EXPECT"| Compare
    Compare --> Result
```

### Test Execution Commands

Tests are executed using radare2's test runner (`r2r`):

```bash
# Run all r2ghidra tests
r2r test/db/extras/r2ghidra

# Run specific test file
r2r test/db/extras/anal_ghidra

# Run tests matching pattern
r2r -F x86_64 test/db/extras/

# Verbose output for debugging
r2r -v test/db/extras/r2ghidra
```

Sources: Based on standard radare2 test framework conventions

## Test Examples and Patterns

### Basic Decompilation Test Pattern

```
NAME=x86_32
FILE=bins/elf/crackme0x05
EXPECT=<<EOF
x86:LE:32:default:gcc

uint main(void)

{
    uchar auStack_7c [120];
    
    sym.imp.printf("IOLI Crackme Level 0x05\n");
    sym.imp.printf("Password: ");
    sym.imp.scanf(0x80486b2,auStack_7c);
    sym.check(auStack_7c);
    return 0;
}

EOF
CMDS=<<EOF
pdgss
s main
af
pdg
EOF
RUN
```

This test validates:
1. Architecture detection via `pdgss` (outputs `x86:LE:32:default:gcc`)
2. Function analysis via `af`
3. Decompilation via `pdg`
4. Variable identification (local buffer `auStack_7c`)
5. Function call preservation

Sources: [test/db/extras/r2ghidra:1-25]()

### JSON Output Test Pattern

Tests for annotated JSON output include verification of:
- Function name annotations with offsets
- Local variable annotations
- Parameter annotations  
- Global variable annotations
- Syntax highlighting metadata

Example annotation structure:
```json
{
  "code": "...",
  "annotations": [
    {
      "start": 7,
      "end": 11,
      "type": "function_name",
      "name": "main",
      "offset": 4198782
    }
  ]
}
```

Sources: [test/db/extras/r2ghidra:295-720]()

### Configuration Option Tests

```mermaid
graph TB
    ConfigTest["Configuration Test"]
    
    RawPtr["r2ghidra.rawptr"]
    ColorOpt["scr.color"]
    ArchOpt["asm.arch/asm.bits"]
    
    RawPtrOn["rawptr=1<br/>Display: *0x804c034"]
    RawPtrOff["rawptr=0<br/>Display: uRam0804c034"]
    
    ColorOn["color=3<br/>ANSI colors enabled"]
    ColorOff["color=0<br/>Plain text output"]
    
    ConfigTest --> RawPtr
    ConfigTest --> ColorOpt
    ConfigTest --> ArchOpt
    
    RawPtr --> RawPtrOn
    RawPtr --> RawPtrOff
    
    ColorOpt --> ColorOn
    ColorOpt --> ColorOff
```

Sources: [test/db/extras/r2ghidra:233-261](), [test/db/extras/r2ghidra:263-293]()

### Multi-Architecture Test Pattern

Tests validate consistent decompilation behavior across architectures using equivalent binaries:

| Architecture | Test Binary | Key Features |
|--------------|-------------|--------------|
| x86:LE:16:Real Mode | `bins/mz/unzip.exe` | 16-bit segmented memory model |
| x86:LE:32:default | `bins/elf/crackme0x05` | Standard 32-bit calling convention |
| x86:LE:64:default | `bins/elf/hello_world` | 64-bit registers and addressing |
| 6502:LE:16:default | `bins/prg/t01.prg` | 8-bit processor with page wrapping |
| ARM:LE:32:v7 | `bins/hello-arm` | ARM instruction set |

Sources: [test/db/extras/r2ghidra:102-161](), [test/db/extras/r2ghidra:197-230]()

### Complex Feature Tests

**Type Resolution Test (`aeropause32`):**
- Custom type definitions via `to bins/types.h`
- Function parameter type annotations via `afvb`
- Struct member access decompilation
- Typedef handling

**Comment Integration Test:**
Tests verify comment preservation in decompiled output via `CCu` (comment user) commands with base64-encoded text.

**P-code Disassembly Test:**
The `pdgsd` command outputs raw Sleigh P-code operations for debugging:
```
0x08048540: PUSH EBP
    (unique,0x20b00,4) = COPY EBP
    ESP = INT_SUB ESP, 0x4
```

Sources: [test/db/extras/r2ghidra:1304-1380](), [test/db/extras/r2ghidra:2502-2533](), [test/db/extras/r2ghidra:2396-2500]()

## Test Coverage Matrix

```mermaid
graph TB
    subgraph "Command Coverage"
        PDG["pdg - Plain text"]
        PDGA["pdga - Assembly view"]
        PDGJ["pdgj - JSON output"]
        PDGX["pdgx - XML output"]
        PDGSD["pdgsd - P-code disasm"]
        PDGS["pdgs - List languages"]
        PDGO["pdgo - Offset annotations"]
    end
    
    subgraph "Feature Coverage"
        Types["Type System"]
        Symbols["Symbol Resolution"]
        Comments["Comment Integration"]
        Annotations["Code Annotations"]
        Strings["String Literals"]
    end
    
    subgraph "Architecture Coverage"
        x86["x86 (16/32/64)"]
        ARM["ARM/AARCH64"]
        MIPS["MIPS"]
        PowerPC["PowerPC"]
        RISCV["RISC-V"]
        Other["Other (6502, V850, etc.)"]
    end
    
    PDG --> Types
    PDG --> Symbols
    PDG --> Comments
    
    PDGJ --> Annotations
    PDGO --> Annotations
    
    Types --> x86
    Types --> ARM
    
    Symbols --> x86
    Symbols --> MIPS
    Symbols --> PowerPC
```

Sources: [test/db/extras/r2ghidra]() (entire file), [test/db/extras/anal_ghidra]() (entire file)

## Test Binaries

Test binaries are located in the `bins/` directory and organized by format:

| Directory | Binary Formats | Example Files |
|-----------|----------------|---------------|
| `bins/elf/` | ELF executables | `crackme0x05`, `hello_world` |
| `bins/mach0/` | Mach-O executables | `arg` |
| `bins/mz/` | DOS MZ executables | `unzip.exe` |
| `bins/prg/` | Commodore PRG files | `t01.prg` |
| `bins/` (root) | Test-specific binaries | `dectest32`, `dectest64`, `rec`, `strings` |

Sources: [test/db/extras/r2ghidra:2-3](), [test/db/extras/r2ghidra:70-71](), [test/db/extras/r2ghidra:103-104]()

## Adding New Tests

To add a new test case:

1. **Create test binary** - Place in appropriate `bins/` subdirectory
2. **Define test case** - Add to relevant test file with NAME/FILE/EXPECT/CMDS/RUN structure
3. **Verify expected output** - Run command sequence manually to capture correct output
4. **Execute test** - Run via `r2r` to validate

Example minimal test:
```
NAME=new_feature_test
FILE=bins/elf/test_binary
EXPECT=<<EOF
expected decompilation output
EOF
CMDS=<<EOF
s main
af
pdg
EOF
RUN
```

Sources: Based on test file structure patterns in [test/db/extras/r2ghidra:1-25]()

---

# Page: Test Examples and Patterns

# Test Examples and Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/db/extras/anal_ghidra](test/db/extras/anal_ghidra)
- [test/db/extras/ghidra](test/db/extras/ghidra)
- [test/db/extras/r2ghidra](test/db/extras/r2ghidra)

</details>



This page documents the test patterns, examples, and testing strategies used in the r2ghidra test suite. It provides concrete examples of how different decompilation features, architectures, and edge cases are verified through automated tests.

For information about the overall test framework and how to run tests, see [Test Suite Overview](#7.1). For build system integration of tests, see [CI/CD Pipeline](#6.4).

## Purpose and Scope

The r2ghidra test suite follows a structured pattern for verifying decompilation accuracy, architecture support, type system handling, and output formatting across diverse scenarios. Tests are organized in database files (`test/db/extras/`) using a command-expect format where radare2 commands are executed against binary files and their output is compared to expected results.

This document focuses on:
- Test file structure and execution model
- Common test patterns and their purposes
- Representative examples from each test category
- Edge cases and complex scenarios

## Test File Structure

### Test Case Format

Each test follows a standardized structure defined in the test database files:

```
NAME=<test_name>
FILE=<binary_path>
ARGS=<optional_arguments>
EXPECT=<<EOF
<expected_output>
EOF
CMDS=<<EOF
<radare2_commands>
EOF
RUN
```

**Structure Components:**

| Component | Purpose | Example |
|-----------|---------|---------|
| `NAME` | Test identifier | `x86_32`, `aeropause64 (many features combined)` |
| `FILE` | Target binary for analysis | `bins/elf/crackme0x05`, `bins/dectest32` |
| `ARGS` | Optional r2 arguments | `-a x86`, `-B 0x1000000000000000` |
| `EXPECT` | Expected command output | Decompiled code, JSON, XML, or command output |
| `CMDS` | r2 commands to execute | `pdg`, `pdgj`, `pdga`, `pdgx`, etc. |
| `RUN` | Test execution marker | Signals test framework to execute |

Sources: [test/db/extras/r2ghidra:1-67](), [test/db/extras/anal_ghidra:1-24](), [test/db/extras/ghidra:1-25]()

## Test Execution Flow

```mermaid
graph TD
    TestDB["Test Database File<br/>(test/db/extras/*)"]
    Parser["Test Parser<br/>Reads NAME/FILE/CMDS/EXPECT"]
    R2Start["radare2 Launch<br/>Load binary with ARGS"]
    CmdExec["Command Execution<br/>Execute CMDS sequence"]
    OutputCap["Output Capture<br/>Collect stdout/stderr"]
    Compare["Output Comparison<br/>Compare with EXPECT"]
    Result["Test Result<br/>PASS or FAIL"]
    
    TestDB --> Parser
    Parser --> R2Start
    R2Start --> CmdExec
    CmdExec --> OutputCap
    OutputCap --> Compare
    Compare --> Result
    
    CmdExec -->|"pdg, pdgj, pdga, etc"| Decompile["r2ghidra Decompilation<br/>core_ghidra.cpp"]
    CmdExec -->|"ao, pd, etc"| Analyze["r2ghidra Analysis<br/>anal_ghidra.cpp"]
```

Sources: [test/db/extras/r2ghidra:1-230]()

## Test Categories and Patterns

### Architecture Coverage Tests

Architecture tests verify that r2ghidra correctly decompiles binaries for different processor architectures using the appropriate Sleigh specifications.

```mermaid
graph LR
    subgraph "Architecture Test Pattern"
        ArchTest["Architecture Test"]
        SetArch["Set asm.arch & asm.bits"]
        LoadBin["Load binary with pdgss"]
        Decompile["Execute pdg command"]
        VerifyLang["Verify Sleigh language ID"]
        VerifyOutput["Verify decompiled output"]
    end
    
    ArchTest --> SetArch
    SetArch --> LoadBin
    LoadBin --> Decompile
    Decompile --> VerifyLang
    Decompile --> VerifyOutput
    
    Examples["Test Examples"]
    Examples --> X86_32["x86:LE:32:default:gcc<br/>bins/elf/crackme0x05"]
    Examples --> X86_64["x86:LE:64:default:gcc<br/>bins/elf/hello_world"]
    Examples --> ARM["ARM:LE:32:v7<br/>bins/hello-arm"]
    Examples --> AARCH64["AARCH64:LE:64:v8A<br/>analysis tests"]
    Examples --> C6502["6502:LE:16:default<br/>bins/prg/t01.prg"]
    Examples --> V850["V850:LE:32:default<br/>custom opcodes"]
```

**Example: x86 32-bit Test**

```
NAME=x86_32
FILE=bins/elf/crackme0x05
EXPECT=<<EOF
x86:LE:32:default:gcc

uint main(void)
{
    uchar auStack_7c [120];
    
    sym.imp.printf("IOLI Crackme Level 0x05\n");
    sym.imp.printf("Password: ");
    sym.imp.scanf(0x80486b2,auStack_7c);
    sym.check(auStack_7c);
    return 0;
}
EOF
CMDS=<<EOF
pdgss
s main
af
pdg
EOF
RUN
```

This test verifies:
1. Correct Sleigh language detection (`x86:LE:32:default:gcc`)
2. Function signature extraction (`uint main(void)`)
3. Local variable identification (`uchar auStack_7c [120]`)
4. Function call recognition (`sym.imp.printf`, `sym.imp.scanf`)
5. Return statement handling

Sources: [test/db/extras/r2ghidra:1-25](), [test/db/extras/ghidra:1-25]()

**Example: 6502 Test**

```
NAME=6502
FILE=bins/prg/t01.prg
ARGS=-F prg
EXPECT=<<EOF
6502:LE:16:default:

void fcn.0000080e(void)
{
    uchar uVar1;
    uint8_t uVar2;
    
    uVar2 = 0xff;
    do {
        *(uVar2 + 0x3ff) = 0x41;
        uVar1 = *0x824;
        uVar2 = uVar2 - 1;
    } while (uVar2 != 0);
    uVar2 = 0xff;
    do {
        *(uVar2 + 0xd7ff) = uVar1;
        uVar2 = uVar2 - 1;
    } while (uVar2 != 0);
    return;
}
EOF
```

This demonstrates exotic architecture support with loop detection and pointer arithmetic specific to 8-bit architectures.

Sources: [test/db/extras/r2ghidra:197-230]()

### Output Format Tests

Output format tests verify that r2ghidra produces correct output in various formats: plain text, annotated with offsets, JSON, XML, and P-code disassembly.

| Command | Purpose | Output Format |
|---------|---------|---------------|
| `pdg` | Basic decompilation | Plain C-like pseudocode |
| `pdga` | Annotated decompilation | Assembly offsets + pseudocode |
| `pdgj` | JSON decompilation | JSON with annotations array |
| `pdgx` | XML decompilation | Ghidra XML format |
| `pdgo` | Offset decompilation | Addresses aligned with code |
| `pdgsd` | P-code disassembly | Low-level P-code operations |
| `pdgs` | List Sleigh languages | Available processor specs |
| `pdg*` | Comment commands | r2 command output |

**Example: Assembly Annotation Test (pdga)**

```
NAME=x86_32
FILE=bins/elf/crackme0x05
EXPECT=<<EOF
                                                |
    0x08048540 push ebp                         |uint main(void)
                                                |
                                                |{
                                                |    uchar auStack_7c [120];
                                                |    
    0x08048566 call sym.imp.printf              |    sym.imp.printf("IOLI Crackme Level 0x05\n");
    0x08048572 call sym.imp.printf              |    sym.imp.printf("Password: ");
    0x08048585 call sym.imp.scanf               |    sym.imp.scanf(0x80486b2,auStack_7c);
    0x08048590 call sym.check                   |    sym.check(auStack_7c);
    0x0804859b ret                              |    return 0;
                                                |}
EOF
CMDS=<<EOF
s main
af
pdga
EOF
```

This format is useful for correlating decompiled code with assembly instructions for debugging purposes.

Sources: [test/db/extras/r2ghidra:27-67]()

**Example: JSON Annotation Test (pdgj)**

The JSON format includes detailed annotation information for syntax highlighting, variable tracking, and offset mapping:

```json
{
  "code": "\nulong main(uint param_1,ulong param_2)\n\n{...}",
  "annotations": [
    {
      "start": 1,
      "end": 6,
      "type": "syntax_highlight",
      "syntax_highlight": "datatype"
    },
    {
      "start": 7,
      "end": 11,
      "type": "function_name",
      "name": "main",
      "offset": 4198782
    },
    ...
  ]
}
```

Annotation types include:
- `syntax_highlight`: Datatypes, keywords, function names, variables
- `function_name`: Function references with offsets
- `function_parameter`: Parameter identifiers
- `local_variable`: Stack and register variables
- `global_variable`: Global memory references
- `constant_variable`: Literal values and string constants
- `offset`: Address references in code

Sources: [test/db/extras/r2ghidra:295-720]()

**Example: P-code Disassembly Test (pdgsd)**

```
NAME=pdgsd
FILE=bins/elf/crackme0x05
CMDS=<<EOF
s main
pi 8
?e -----
pdgsd 8~!STORE
EOF
```

Output shows low-level P-code operations:

```
0x08048540: PUSH EBP
    (unique,0x20b00,4) = COPY EBP
    ESP = INT_SUB ESP, 0x4
0x08048541: MOV EBP,ESP
    EBP = COPY ESP
0x08048543: SUB ESP,0x88
    CF = INT_LESS ESP, 0x88
    OF = INT_SBORROW ESP, 0x88
    ESP = INT_SUB ESP, 0x88
    SF = INT_SLESS ESP, 0x0
    ZF = INT_EQUAL ESP, 0x0
```

This is useful for understanding how Sleigh translates machine instructions to intermediate representation.

Sources: [test/db/extras/r2ghidra:2394-2500](), [test/db/extras/ghidra:2396-2500]()

### Type System Tests

Type system tests verify correct handling of C types, structures, pointers, typedefs, and type annotations.

```mermaid
graph TB
    TypeTests["Type System Tests"]
    
    TypeTests --> Basic["Basic Types<br/>rawptr, global flag"]
    TypeTests --> Struct["Struct Types<br/>aeropause32/64"]
    TypeTests --> Typedef["Typedef Resolution<br/>BrightPtr, BrightTypedefd"]
    TypeTests --> Annot["Type Annotations<br/>pdgj output"]
    TypeTests --> Recursive["Recursive Types<br/>linked lists"]
    TypeTests --> Strings["String Types<br/>char*, char16_t*, wchar_t*"]
    
    Basic --> RawPtrTest["r2ghidra.rawptr=1<br/>*0x804c034 vs uRam0804c034"]
    Struct --> CustomTypes["to bins/types.h<br/>afvb bright Bright *"]
    Typedef --> TypedefPtr["BrightPtr vs BrightTypedefd *"]
    Annot --> JSONAnno["function_parameter<br/>local_variable<br/>global_variable"]
    Recursive --> LinkedList["LL struct with next ptr<br/>KillList function"]
    Strings --> UTF16["char16_t * L\"...\"]
```

**Example: Raw Pointer Configuration**

```
NAME=rawptr
FILE=bins/dectest32
CMDS=<<EOF
s sym.get_global_array_entry
af
e r2ghidra.rawptr=1
pdg
?e --
e r2ghidra.rawptr=0
pdg
EOF
```

With `r2ghidra.rawptr=1`:
```c
uint sym.get_global_array_entry(void)
{
    return *0x804c034;
}
```

With `r2ghidra.rawptr=0`:
```c
uint sym.get_global_array_entry(void)
{
    return uRam0804c034;
}
```

The `r2ghidra.rawptr` configuration controls whether global variables are displayed as raw memory addresses or synthesized variable names.

Sources: [test/db/extras/r2ghidra:233-261]()

**Example: Complex Type Test (aeropause32)**

```
NAME=aeropause32 (many features combined)
FILE=bins/dectest32
CMDS=<<EOF
aaa
to bins/types.h
s sym.Aeropause
afvb 8 bright Bright *
afvb 12 argc int32_t
afvb 16 argv const char **
pdg
EOF
```

This test demonstrates:
- Loading custom type definitions with `to bins/types.h`
- Setting parameter types with `afvb` (analyze function variable base)
- Complex struct usage (`Bright *`)
- Pointer arithmetic and dereferencing (`**param_1`, `*(*param_1 + 4)`)
- Switch statement decompilation
- Enum value handling

Sources: [test/db/extras/r2ghidra:1304-1380]()

**Example: Typedef Resolution**

```
NAME=typedef
FILE=bins/dectest32
CMDS=<<EOF
aaa
to bins/types.h
s sym.Aeropause
afvb 8 bright BrightPtr
afvb 12 argc Bright *
afvb 16 argv const char **
pdg
?e --
afvb 8 bright BrightTypedefd *
afvb 12 argc int32_t
afvb 16 argv const char **
pdg
?e --
afvb 8 bright BrightTypedefdPtr
pdg
EOF
```

Tests three typedef scenarios:
1. `BrightPtr` - typedef for pointer type
2. `BrightTypedefd *` - pointer to typedef'd type
3. `BrightTypedefdPtr` - typedef of pointer to typedef

All three produce identical decompilation output, verifying correct typedef resolution.

Sources: [test/db/extras/r2ghidra:1472-1684]()

**Example: Recursive Type Test**

```
NAME=recursive type
FILE=bins/rec
CMDS=<<EOF
to bins/types_rec.h
aaa
s sym.KillList
afvt arg1 LL
afvt ptr LL
pdg
EOF
EXPECT=<<EOF
void sym.KillList(int64_t param_1)
{
    int64_t iVar1;
    ulong uStack_20;
    
    uStack_20 = param_1;
    while (uStack_20 != 0) {
        iVar1 = *(uStack_20 + 8);
        sym.imp.free(uStack_20);
        uStack_20 = iVar1;
    }
    return;
}
EOF
```

This verifies handling of recursive structures (linked lists) where a struct contains a pointer to itself.

Sources: [test/db/extras/r2ghidra:2568-2596](), [test/db/extras/ghidra:2568-2596]()

### Analysis Plugin Tests

Analysis plugin tests verify instruction-level analysis, ESIL generation, and opcode classification.

```mermaid
graph LR
    AnalTests["Analysis Tests<br/>anal_ghidra.cpp"]
    
    AnalTests --> OpType["Opcode Type<br/>Classification"]
    AnalTests --> ESIL["ESIL Generation<br/>sleigh_esil"]
    AnalTests --> RegProfile["Register Profile<br/>r2ghidra_regs"]
    
    OpType --> Types["mov, cmp, add, sub<br/>mul, div, shr, shl<br/>or, and, xor, etc"]
    ESIL --> ESILOps["r7,NUM,r6,NUM,-,..."]
    RegProfile --> Regs["x86, ARM, AARCH64<br/>V850, etc"]
    
    Example1["x86:LE:32:default:gcc<br/>wx 89e1; ao | grep type"]
    Example2["AARCH64:LE:64:v8A:gcc<br/>ldr/str operations"]
    Example3["v850 cmp/ld.w<br/>ESIL pseudo-code"]
```

**Example: x86 Instruction Analysis**

```
NAME=x86:LE:32:default:gcc
ARGS=-a x86
FILE=malloc://2048
CMDS=<<EOF
e asm.cpu=x86
e asm.bits=32
pdga
wx 89e1
pd 1
ao | grep type
?e ----
wx a168a00408
pd 1
ao | grep type
...
EOF
```

Test cases verify correct operation type classification:
- `mov ecx, esp` → `type: mov`
- `mov eax, dword [0x804a068]` → `type: mov`
- `cmp eax, 0x53` → `type: cmp`
- `test eax, eax` → `type: acmp` (arithmetic compare)
- `push ebp` → `type: rpush` (register push)
- `int 0x80` → `type: swi` (software interrupt)

Sources: [test/db/extras/anal_ghidra:1-170]()

**Example: AARCH64 Load/Store Analysis**

```
NAME=AARCH64:LE:64:v8A:gcc
FILE=malloc://2048
CMDS=<<EOF
e asm.cpu=AARCH64:LE:64:v8A:gcc
e asm.arch=r2ghidra
wx 298947f9
pd 1
ao | grep type
?e ----
wx 690200f9 @ 0x200
pd 1 @ 0x200
ao @ 0x200| grep type
EOF
```

Output:
```
ldr x9, [x9, #0xf10]
type: load
----
str x9, [x19]
type: store
```

Sources: [test/db/extras/anal_ghidra:172-192]()

**Example: V850 ESIL Generation**

```
NAME=v850cmp
CMDS=<<EOF
e asm.cpu=v850
e asm.bits=32
e asm.arch=r2ghidra
pdga
e anal.arch
e anal.cpu
wx e731
ao 1
EOF
```

Output includes detailed ESIL pseudo-code for the V850 `cmp r7, r6` instruction:

```
esil: r7,NUM,r6,NUM,-,1,32,1,<<,-,&,4294967287,psw,NUM,&,1,32,1,<<,-,&,r7,NUM,r6,NUM,<,DUP,3,2,PICK,<<,...
```

This demonstrates r2ghidra's ability to generate ESIL (Evaluable Strings Intermediate Language) for architectures supported by Sleigh.

Sources: [test/db/extras/anal_ghidra:194-224]()

### Feature Integration Tests

Feature integration tests verify complex scenarios that combine multiple r2ghidra capabilities.

**Example: Comment Integration**

```
NAME=comments
FILE=bins/elf/crackme0x05
CMDS=<<EOF
CCu base64:bWFpbiBzdGFydHMgaGVyZQ== @ 0x08048540
CCu base64:cHJpbnRmIGNhbGwgaGVyZQ== @ 0x08048566
CCu base64:bWFpbiByZXR1cm5zIGhlcmU= @ 0x0804859b
CCu base64:c2NhbmYgY2FsbCBoZXJl @ 0x08048585
s main
af
pdg
EOF
```

Expected output shows comments integrated into decompiled code:

```c
uint main(void)
{
    uchar auStack_7c [120];
    
    //main starts here
    //printf call here
    sym.imp.printf("IOLI Crackme Level 0x05\n");
    sym.imp.printf("Password: ");
    //scanf call here
    sym.imp.scanf(0x80486b2,auStack_7c);
    sym.check(auStack_7c);
    //main returns here
    return 0;
}
```

This verifies that radare2 comments (set with `CCu`) are properly imported into the decompilation output via R2CommentDatabase.

Sources: [test/db/extras/r2ghidra:2502-2533](), [test/db/extras/ghidra:2502-2566]()

**Example: String Type Handling**

```
NAME=strings
FILE=bins/strings
CMDS=<<EOF
aaa
afvt arg1 char16_t * @ sym.use_utf16
pdg @ main
EOF
EXPECT=<<EOF
ulong main(void)
{
    sym.imp.puts("Hello this is a regular string\n");
    sym.use_utf16(L"Henlo completely obsolete encoding\n");
    sym.imp.fputws(L"This is a wiiiiiiiiiiiide string\n",_reloc.stdout);
    return 0;
}
EOF
```

This test verifies:
1. Regular string literal handling (`"..."`)
2. Wide string prefix notation (`L"..."`)
3. UTF-16 parameter type annotation (`char16_t *`)
4. Correct type display for string constants

Sources: [test/db/extras/r2ghidra:2598-2638](), [test/db/extras/ghidra:2598-2639]()

## Test Pattern Summary

```mermaid
graph TB
    TestPatterns["Test Pattern Categories"]
    
    TestPatterns --> Arch["Architecture Tests<br/>69 Sleigh languages"]
    TestPatterns --> Output["Output Format Tests<br/>7 format variants"]
    TestPatterns --> Types["Type System Tests<br/>10+ type scenarios"]
    TestPatterns --> Anal["Analysis Tests<br/>20+ operation types"]
    TestPatterns --> Feature["Feature Integration<br/>Comments, strings, etc"]
    
    Arch --> ArchImpl["ArchMap.cpp<br/>R2Architecture<br/>Sleigh specs"]
    Output --> OutputImpl["core_ghidra.cpp<br/>R2PrintC<br/>Annotation system"]
    Types --> TypeImpl["R2TypeFactory<br/>R2Scope<br/>Type resolution"]
    Anal --> AnalImpl["anal_ghidra.cpp<br/>SleighAsm<br/>ESIL generation"]
    Feature --> FeatureImpl["R2CommentDatabase<br/>String handling<br/>Integration layer"]
    
    style Arch fill:#f9f9f9
    style Output fill:#f9f9f9
    style Types fill:#f9f9f9
    style Anal fill:#f9f9f9
    style Feature fill:#f9f9f9
```

### Common Test Patterns

| Pattern | Purpose | Example Tests | Key Files |
|---------|---------|---------------|-----------|
| **Basic Decompilation** | Verify correct pseudocode generation | `x86_32`, `x86_64`, `6502` | [core_ghidra.cpp]() |
| **Architecture Variants** | Test different processor modes | `x86_16 Real Mode`, `ARM v7 vs v8` | [ArchMap.cpp]() |
| **Type Application** | Apply custom types to functions | `aeropause32`, `aeropause64` | [R2TypeFactory.cpp]() |
| **Configuration Toggle** | Test config variable effects | `rawptr`, `pdgo align` | [core_ghidra.cpp]() |
| **Output Format** | Verify all output modes | `pdg`, `pdga`, `pdgj`, `pdgx` | [R2PrintC.cpp]() |
| **Edge Cases** | Handle unusual scenarios | `recursive type`, `Nodup function` | Multiple components |
| **ESIL Generation** | Verify intermediate representation | `v850cmp`, `v850load` | [anal_ghidra.cpp]() |

Sources: [test/db/extras/r2ghidra:1-2638](), [test/db/extras/anal_ghidra:1-257](), [test/db/extras/ghidra:1-2639]()

## Complex Test Scenarios

### Multi-Feature Test: aeropause64

The `aeropause64` test demonstrates nearly all r2ghidra features in a single function:

```c
void sym.Aeropause(int64_t *param_1,uint param_2,ulong param_3)
{
    uint32_t uVar1;
    int iVar2;
    int64_t iVar3;
    
    iVar3 = sym.imp.malloc(0x10);
    *param_1 = iVar3;
    **param_1 = param_2;
    *(*param_1 + 8) = param_3;
    if (**param_1 < 2) {
        *(param_1 + 2) = 0;
    }
    else {
        param_1[1] = *(*(*param_1 + 8) + 8);
        iVar2 = sym.imp.strcmp(param_1[1],"the  ");
        if (iVar2 == 0) {
            *(param_1 + 2) = 1;
        }
        else {
            iVar2 = sym.imp.strcmp(param_1[1],"dark");
            if (iVar2 == 0) {
                *(param_1 + 2) = 2;
            }
            else {
                iVar2 = sym.imp.strcmp(param_1[1],"third");
                if (iVar2 == 0) {
                    *(param_1 + 2) = 3;
                }
                else {
                    *(param_1 + 2) = 1000000;
                }
            }
        }
    }
    uVar1 = *(param_1 + 2);
    if (uVar1 < 5) {
    //switch table (5 cases) at 0x402088
        switch(uVar1) {
        case 0:
            sym.imp.printf("pure");
            break;
        case 1:
            sym.imp.printf("reason");
            break;
        case 2:
            sym.imp.printf("revolution");
            break;
        case 3:
            sym.imp.printf("echoes");
            break;
        case 4:
            sym.imp.printf("wall");
        }
    }
    else if (uVar1 == 1000000) {
        sym.imp.printf("million");
    }
    sym.PrintAmbassador(param_1[2]);
    return;
}
```

**Features Demonstrated:**

1. **Custom Type Assignment**: Parameters annotated with custom types (`Bright *`, `char **`)
2. **Pointer Arithmetic**: Multi-level dereferences (`**param_1`, `*(*param_1 + 8)`)
3. **Array Indexing**: Pointer as array (`param_1[1]`, `param_1[2]`)
4. **Control Flow**: Nested if-else chains, switch statement
5. **Switch Detection**: Comment indicating switch table location
6. **Function Calls**: External functions (`malloc`, `strcmp`, `printf`)
7. **Type Inference**: Local variables with inferred types (`uint32_t uVar1`)
8. **String Literals**: Inline string constants in function calls
9. **Large Constants**: Non-contiguous enum values (`1000000`)

Sources: [test/db/extras/r2ghidra:1382-1470](), [test/db/extras/ghidra:1382-1470]()

### Code Printing with Full Context

The "code printing" test demonstrates all output formats for comprehensive code analysis:

```
NAME=code printing
FILE=bins/elf/crackme0x05
CMDS=<<EOF
s main
af
e scr.color=0
pdg       # Plain decompilation
?e --
pdgo      # Offset annotations
?e --
pdg*      # Comment commands
?e --
pdgx~!id=,<addr   # XML output (filtered)
?e --
pdgd~!id=,protectedMode   # Debug XML (filtered)
EOF
```

This single test produces:
1. **Plain C code** - Standard decompilation
2. **Annotated code** - Assembly offsets aligned with pseudocode
3. **Command output** - r2 commands to recreate comments
4. **XML structure** - Full Ghidra XML with AST, types, symbols
5. **Debug XML** - Complete state including context and P-code

Sources: [test/db/extras/r2ghidra:1728-2230](), [test/db/extras/ghidra:1728-2232]()

## Test Coverage Map

```mermaid
graph TB
    subgraph "Core Decompilation"
        CoreTests["core_ghidra.cpp Tests"]
        CoreTests --> DecompBasic["Basic decompilation<br/>x86_32, x86_64"]
        CoreTests --> DecompArch["Architecture support<br/>6502, ARM, MIPS, etc"]
        CoreTests --> DecompFormat["Output formats<br/>pdg, pdga, pdgj, pdgx"]
    end
    
    subgraph "Analysis Integration"
        AnalTests["anal_ghidra.cpp Tests"]
        AnalTests --> OpClass["Operation types<br/>mov, cmp, load, store"]
        AnalTests --> ESILGen["ESIL generation<br/>V850, AARCH64"]
        AnalTests --> RegProf["Register profiles<br/>Architecture-specific"]
    end
    
    subgraph "Type System"
        TypeTests["R2TypeFactory Tests"]
        TypeTests --> TypeBasic["Basic types<br/>rawptr, global flag"]
        TypeTests --> TypeStruct["Structures<br/>aeropause, typedef"]
        TypeTests --> TypeRecur["Recursive types<br/>linked lists"]
        TypeTests --> TypeString["String types<br/>char16_t, wchar_t"]
    end
    
    subgraph "Symbol Resolution"
        SymTests["R2Scope Tests"]
        SymTests --> SymLocal["Local variables<br/>Stack, register vars"]
        SymTests --> SymGlobal["Global variables<br/>_obj.*, uRam*"]
        SymTests --> SymFunc["Function symbols<br/>sym.*, func_0x*"]
    end
    
    subgraph "Feature Integration"
        IntTests["Integration Tests"]
        IntTests --> IntComments["Comment handling<br/>CCu integration"]
        IntTests --> IntAnnot["Annotations<br/>JSON output"]
        IntTests --> IntComplex["Complex scenarios<br/>aeropause64"]
    end
```

Sources: [test/db/extras/r2ghidra:1-2638](), [test/db/extras/anal_ghidra:1-257]()

## Writing New Tests

### Test Design Guidelines

When creating new tests for r2ghidra:

1. **Name Descriptively**: Use names that indicate architecture, feature, or scenario
   - Good: `x86_64_switch_table`, `arm_thumb_mode`, `type_annotation_json`
   - Avoid: `test1`, `mytest`, `broken`

2. **Minimize Binary Size**: Use small, focused test binaries that demonstrate specific features
   - Prefer: Purpose-built test binaries in `test/bins/`
   - Avoid: Large production binaries

3. **Test One Concept**: Each test should verify a single feature or scenario
   - Good: Separate tests for `pdg`, `pdgj`, `pdgx` output
   - Avoid: Combining unrelated features in one test

4. **Use Deterministic Output**: Ensure output is stable across runs
   - Filter out: Timestamps, memory addresses (when variable), version strings
   - Keep: Function signatures, variable names, control flow structure

5. **Document Expected Behavior**: Include comments in EXPECT block when non-obvious
   - Example: `//switch table (5 cases) at 0x804a070`

### Test Pattern Template

```
NAME=<feature>_<architecture>_<scenario>
FILE=bins/<category>/<binary>
ARGS=<optional_r2_args>
EXPECT=<<EOF
<expected_output>
EOF
CMDS=<<EOF
# Setup commands
e asm.arch=<architecture>
e asm.bits=<bitsize>
pdga  # Enable Sleigh if needed

# Analysis commands
aaa   # Auto-analysis if needed
s <address_or_symbol>
af    # Analyze function

# Type annotations (if applicable)
to bins/types.h
afvt <var> <type>

# Main test command
pdg   # Or pdgj, pdgx, pdgsd, etc.
EOF
RUN
```

Sources: [test/db/extras/r2ghidra:1-2638]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/SleighAsm.cpp](src/SleighAsm.cpp)
- [src/anal_ghidra.cpp](src/anal_ghidra.cpp)
- [src/core_ghidra.cpp](src/core_ghidra.cpp)
- [test/db/extras/anal_ghidra](test/db/extras/anal_ghidra)
- [test/db/extras/ghidra](test/db/extras/ghidra)
- [test/db/extras/r2ghidra](test/db/extras/r2ghidra)

</details>



This page covers advanced usage scenarios for r2ghidra, including debugging decompilation issues, analyzing intermediate representations, and extending the plugin with custom architectures or output formats. For basic usage commands, see [User Guide](#3). For architectural details of the plugin system, see [Architecture and Design](#4).

## Debugging and Troubleshooting

### Verbose Mode and Warning Messages

The `r2ghidra.verbose` configuration variable enables detailed warning output during decompilation, helping diagnose issues with the decompilation process.

```bash
# Enable verbose warnings
e r2ghidra.verbose=true
pdg
```

When enabled, warnings are added to the decompiled function output using Ghidra's `warningHeader()` mechanism, prefixed with `[r2ghidra]`. Common warnings include:

- Unresolved type references
- Missing symbol information
- Architecture-specific translation issues
- Register mapping conflicts

The verbose mode is implemented in [src/core_ghidra.cpp:208-212]() where warnings accumulated during analysis are attached to the decompiled function.

**Example workflow:**

```mermaid
graph LR
    User["User Command<br/>pdg @ function"] --> Config["Check<br/>r2ghidra.verbose"]
    Config --> Decompile["Decompile<br/>core_ghidra.cpp"]
    Decompile --> Arch["R2Architecture<br/>Analysis"]
    Arch --> Warnings["Collect Warnings"]
    Warnings --> Output["Attach to Function<br/>func->warningHeader()"]
    Output --> Display["Display with Code"]
```

Sources: [src/core_ghidra.cpp:75](), [src/core_ghidra.cpp:208-212]()

### XML Output Inspection

r2ghidra provides two XML output modes for debugging the decompilation process:

| Command | Mode | Purpose |
|---------|------|---------|
| `pdgx` | XML output | Outputs both function metadata and decompiled code as XML |
| `pdgd` | Debug XML | Dumps complete architectural context including Sleigh state |

**XML Output Structure (`pdgx`):**

The `pdgx` command produces structured XML containing:
- Function encoding with full Funcdata representation
- High P-code operations
- Decompiled C code with markup annotations

```xml
<result>
  <function>
    <!-- Funcdata encoding -->
  </function>
  <code>
    <!-- Decompiled pseudocode with markup -->
  </code>
</result>
```

Implementation details in [src/core_ghidra.cpp:225-234]() show the encoding process using `XmlEncode` to serialize the function state.

**Debug XML Output (`pdgd`):**

The debug XML dumps the entire architecture state:

```bash
s main
af
pdgd > arch_debug.xml
```

This outputs complete Sleigh architecture information including:
- Loaded processor specifications
- Memory space definitions
- Register mappings
- Active context settings

The architecture encoding is performed by [src/core_ghidra.cpp:252-256]() using `arch.encode(enc)`.

Sources: [src/core_ghidra.cpp:132-140](), [src/core_ghidra.cpp:225-260]()

### P-code Analysis

P-code is Ghidra's intermediate representation. The `pdgsd` command disassembles instructions to P-code for low-level debugging.

```bash
# Disassemble 10 instructions with P-code
pdgsd 10
```

**P-code Output Format:**

```mermaid
graph TB
    Instruction["Assembly Instruction<br/>0x00400000: mov eax, [rbp-0x8]"]
    PCodes["P-code Operations"]
    
    Instruction --> PCodes
    
    PCodes --> Op1["(unique,0x3000,8) = LOAD<br/>ram,[rbp + 0xfffffffffffffff8]"]
    PCodes --> Op2["eax = COPY<br/>(unique,0x3000,4)"]
    
    Op1 --> Vars1["Input: rbp, 0xfffffffffffffff8<br/>Output: unique space"]
    Op2 --> Vars2["Input: unique space<br/>Output: eax register"]
```

**P-code Emitter Implementation:**

The `PcodeRawOut` class ([src/core_ghidra.cpp:418-494]()) implements custom P-code printing with special handling for:

- Register space: Prints register names via `getRegisterName()`
- RAM space: Shows memory dereferences as `byte_ptr()`, `word_ptr()`, etc.
- Constant space: Direct constant values
- Unique space: Temporary variables as `(unique,offset,size)`

```cpp
void dump(const Address &addr, OpCode opc, VarnodeData *outvar, 
          VarnodeData *vars, int4 isize) override
```

**Common P-code Operations:**

| OpCode | Meaning | Example |
|--------|---------|---------|
| `CPUI_COPY` | Register/memory copy | `eax = COPY ebx` |
| `CPUI_LOAD` | Load from memory | `tmp = LOAD ram, [rbp-8]` |
| `CPUI_STORE` | Store to memory | `STORE ram, [rbp-8], eax` |
| `CPUI_INT_ADD` | Integer addition | `result = INT_ADD op1, op2` |
| `CPUI_CALL` | Function call | `CALL 0x400500` |
| `CPUI_BRANCH` | Unconditional jump | `BRANCH 0x400600` |

The full disassembly process in [src/core_ghidra.cpp:496-525]() uses Ghidra's `Translate::oneInstruction()` to generate P-code and `Translate::printAssembly()` for assembly output.

Sources: [src/core_ghidra.cpp:118](), [src/core_ghidra.cpp:418-525]()

### Common Issues and Solutions

**Architecture Detection Failures:**

```mermaid
graph TD
    Issue["Error: No sleigh specification"]
    
    Issue --> Check1["Check asm.arch setting"]
    Issue --> Check2["Check asm.bits setting"]
    Issue --> Check3["Verify SLEIGHHOME"]
    
    Check1 --> ArchMap["ArchMap.cpp<br/>Architecture Mapping"]
    Check2 --> ArchMap
    Check3 --> SleighHome["r2ghidra.sleighhome<br/>Configuration"]
    
    ArchMap --> Verify["Verify with:<br/>pdgss (show detected)<br/>pdgs (list available)"]
    SleighHome --> VerifyPath["Check paths:<br/>$SLEIGHHOME<br/>~/.local/share/radare2/plugins"]
```

**Solutions:**

1. **Verify architecture detection:**
```bash
# Show auto-detected Sleigh language
pdgss

# List all available languages
pdgs

# Manually set Sleigh ID if auto-detection fails
e r2ghidra.lang=x86:LE:64:default:gcc
```

2. **Fix SLEIGHHOME:**
```bash
# Check current setting
e r2ghidra.sleighhome

# Set manually if not found
e r2ghidra.sleighhome=/usr/lib/radare2/5.9.0/r2ghidra_sleigh

# Or set environment variable
export SLEIGHHOME=/path/to/sleigh
```

The SLEIGHHOME resolution logic in [src/SleighAsm.cpp:409-467]() checks multiple locations in order:
1. User-set `r2ghidra.sleighhome` config
2. `SLEIGHHOME` environment variable  
3. XDG data directory (`~/.local/share/radare2/plugins/r2ghidra_sleigh`)
4. System installation path (`/usr/lib/radare2/*/r2ghidra_sleigh`)
5. Build-time default (`R2GHIDRA_SLEIGHHOME_DEFAULT`)

**Type System Issues:**

When decompilation shows incorrect types:

```bash
# Load type definitions
to /path/to/types.h

# Define custom types in radare2 type system
td "struct MyStruct { int field1; char* field2; };"

# Set function argument types
afvr rdi param struct MyStruct *
```

The R2TypeFactory ([src/R2TypeFactory.cpp]()) translates radare2 SDB types to Ghidra datatypes during decompilation.

Sources: [src/SleighAsm.cpp:409-467](), [src/ArchMap.cpp](), [src/core_ghidra.cpp:561-573]()

## Extending r2ghidra

### Adding Custom Architectures

r2ghidra uses Ghidra's Sleigh system for multi-architecture support. Adding a new architecture requires providing Sleigh specification files.

**Sleigh File Structure:**

```mermaid
graph TB
    subgraph "Sleigh Specification Files"
        LDEFS["*.ldefs<br/>Language Definitions<br/>Index of processors"]
        PSPEC["*.pspec<br/>Processor Spec<br/>Register layout, PC"]
        CSPEC["*.cspec<br/>Compiler Spec<br/>Calling conventions"]
        SLA["*.sla<br/>Compiled Sleigh<br/>Instruction semantics"]
    end
    
    subgraph "r2ghidra Components"
        ArchMap["ArchMap.cpp<br/>r2→Sleigh mapping"]
        SleighAsm["SleighAsm.cpp<br/>Sleigh loader"]
        R2Arch["R2Architecture.cpp<br/>Context adapter"]
    end
    
    LDEFS --> SleighAsm
    PSPEC --> SleighAsm
    CSPEC --> SleighAsm
    SLA --> SleighAsm
    
    SleighAsm --> R2Arch
    ArchMap --> R2Arch
    
    R2Arch --> Decompile["Decompilation Engine"]
```

**File Loading Process:**

The [src/SleighAsm.cpp:200-258]() `buildSpecfile()` function loads specifications in order:

1. **Processor Spec** (`.pspec`): Defines registers, program counter, context variables
2. **Compiler Spec** (`.cspec`): Defines calling conventions, stack pointer, parameter passing
3. **Sleigh File** (`.sla`): Contains compiled instruction semantics

**Example: Adding a Custom Architecture**

1. Create Sleigh specification files in `$SLEIGHHOME`:
```
languages/
├── myarch.ldefs          # Language index
├── myarch.pspec          # Processor definition
├── myarch.cspec          # Calling conventions
└── myarch.sla            # Compiled semantics
```

2. Define language in `.ldefs`:
```xml
<?xml version="1.0" encoding="UTF-8"?>
<language_definitions>
  <language processor="MyArch"
            endian="little"
            size="32"
            variant="default"
            version="1.0"
            slafile="myarch.sla"
            processorspec="myarch.pspec"
            id="myarch:LE:32:default">
    <description>My Custom Architecture</description>
    <compiler name="gcc" spec="myarch.cspec" id="gcc"/>
  </language>
</language_definitions>
```

3. Map radare2 architecture names in [src/ArchMap.cpp]():

Add to `SleighIdFromSleighAsmConfig()` function to map r2's `asm.arch` to your Sleigh ID:

```cpp
if (arch == "myarch") {
    return "myarch:LE:32:default:gcc";
}
```

4. Verify loading:
```bash
e asm.arch=myarch
e asm.bits=32
pdgs | grep myarch     # Should list your architecture
pdgss                  # Should show myarch:LE:32:default:gcc
```

**Processor Spec Elements:**

The `.pspec` file defines ([src/SleighAsm.cpp:166-194]()):
- Program counter register (`<programcounter register="pc"/>`)
- Context variables for instruction modes
- Register grouping and display names
- Default memory spaces

**Compiler Spec Elements:**

The `.cspec` file defines ([src/SleighAsm.cpp:110-126]()):
- Stack pointer register
- Calling convention prototypes (register vs stack parameters)
- Return value locations
- Callee-saved registers

Sources: [src/SleighAsm.cpp:200-258](), [src/SleighAsm.cpp:265-282](), [src/ArchMap.cpp]()

### Customizing Output Formatting

The decompiled output format is controlled through configuration variables and the `R2PrintC` class.

**Configuration Variables for Formatting:**

```mermaid
graph LR
    subgraph "Configuration Variables"
        CMT_CPP["r2ghidra.cmt.cpp<br/>C++ style comments"]
        CMT_INDENT["r2ghidra.cmt.indent<br/>Comment indent (default: 4)"]
        INDENT["r2ghidra.indent<br/>Code indent (default: 4)"]
        LINELEN["r2ghidra.linelen<br/>Max line length (default: 120)"]
        CASTS["r2ghidra.casts<br/>Show type casts"]
        RAWPTR["r2ghidra.rawptr<br/>Raw addresses vs variables"]
    end
    
    subgraph "PrintC Application"
        ApplyConfig["ApplyPrintCConfig()<br/>core_ghidra.cpp:142-160"]
        R2PrintC["R2PrintC<br/>Custom formatter"]
    end
    
    CMT_CPP --> ApplyConfig
    CMT_INDENT --> ApplyConfig
    INDENT --> ApplyConfig
    LINELEN --> ApplyConfig
    CASTS --> R2PrintC
    RAWPTR --> R2PrintC
    
    ApplyConfig --> R2PrintC
    R2PrintC --> Output["Formatted Output"]
```

**Example Customization:**

```bash
# Use C-style comments instead of C++
e r2ghidra.cmt.cpp=false

# Wider indentation
e r2ghidra.indent=8
e r2ghidra.cmt.indent=8

# Shorter lines for narrow terminals
e r2ghidra.linelen=80

# Show explicit casts
e r2ghidra.casts=true

# Show raw addresses instead of variable names
e r2ghidra.rawptr=true
```

**Effect Comparison:**

| Setting | Default Output | Modified Output |
|---------|---------------|-----------------|
| `cmt.cpp=true` | `// This is a comment` | `/* This is a comment */` |
| `rawptr=false` | `return uRam0804c034;` | `return *0x804c034;` |
| `casts=true` | `func(param);` | `func((type)param);` |

The configuration application in [src/core_ghidra.cpp:142-160]() sets PrintC options:

```cpp
void ApplyPrintCConfig(RConfig *cfg, PrintC *print_c) {
    if (cfg_var_cmt_cpp.GetBool(cfg)) {
        print_c->setCPlusPlusStyleComments();
    } else {
        print_c->setCStyleComments();
    }
    print_c->setIndentIncrement(cfg_var_indent.GetInt(cfg));
    print_c->setLineCommentIndent(cfg_var_cmt_indent.GetInt(cfg));
    print_c->setMaxLineSize(cfg_var_linelen.GetInt(cfg));
}
```

**Custom Print Languages:**

The architecture uses `arch.setPrintLanguage("r2-c-language")` ([src/core_ghidra.cpp:177]()) to select the R2PrintC formatter, which extends Ghidra's PrintC with r2-specific features like:
- RCodeMeta annotation generation
- Integration with r2's type system
- Symbol name resolution from r2's database

Sources: [src/core_ghidra.cpp:61-80](), [src/core_ghidra.cpp:142-160](), [src/R2PrintC.cpp]()

### Integration with radare2 Workflows

r2ghidra provides multiple integration points for custom workflows and automation.

**Plugin API Integration:**

```mermaid
graph TB
    subgraph "radare2 Plugin APIs"
        RCorePlugin["RCorePlugin<br/>Command handling"]
        RAnalPlugin["RAnalPlugin<br/>Analysis ops"]
        RArchPlugin["RArchPlugin<br/>Arch queries"]
    end
    
    subgraph "r2ghidra Implementation"
        CoreGhidra["core_ghidra.cpp<br/>r2ghidra_core_cmd()"]
        AnalGhidra["anal_ghidra.cpp<br/>sleigh_op()"]
        SleighAsm["SleighAsm.cpp<br/>archinfo()"]
    end
    
    subgraph "Extension Points"
        CustomCmds["Custom Commands<br/>Filter pdg* output"]
        AnalHooks["Analysis Hooks<br/>Type inference"]
        ConfigCallbacks["Config Callbacks<br/>Dynamic setup"]
    end
    
    RCorePlugin --> CoreGhidra
    RAnalPlugin --> AnalGhidra
    RArchPlugin --> SleighAsm
    
    CoreGhidra --> CustomCmds
    AnalGhidra --> AnalHooks
    CoreGhidra --> ConfigCallbacks
```

**Command Integration Example:**

The plugin command handler ([src/core_ghidra.cpp:686-703]()) can be extended by wrapping or filtering output:

```bash
# Create custom wrapper command
"(mypdg,pdg;?e ---custom footer---)"

# Use in scripts
mypdg @ main > decompile_main.c

# Or integrate with r2pipe
```

**Analysis Integration:**

The sleigh_op function ([src/anal_ghidra.cpp]()) provides instruction-level analysis used by r2's analysis engine. Custom analysis can:

1. Hook into RAnalOp generation
2. Extend ESIL generation from P-code
3. Add custom type inference rules

**P-code Fixup System:**

The `PcodeFixupPreprocessor` ([src/PcodeFixupPreprocessor.cpp]()) provides a hook for custom P-code transformations:

```mermaid
graph LR
    Input["Raw P-code<br/>from Sleigh"] --> Check["r2ghidra.fixups<br/>config check"]
    Check -->|enabled| Fixup["PcodeFixupPreprocessor<br/>fixupSharedReturnJumpToRelocs()"]
    Check -->|disabled| Direct["Direct to<br/>Decompiler"]
    Fixup --> Transform["Transform P-code<br/>Fix shared returns"]
    Transform --> Direct
```

Enable with:
```bash
e r2ghidra.fixups=true
pdg
```

The fixup in [src/core_ghidra.cpp:188-190]() handles architecture-specific P-code patterns like shared return trampolines.

**Configuration Callback System:**

Custom setup logic can be triggered via configuration callbacks. Example: SLEIGHHOME changes trigger re-initialization ([src/core_ghidra.cpp:706-715]()):

```cpp
bool SleighHomeConfig(void *user, void *data) {
    std::lock_guard<std::recursive_mutex> lock(decompiler_mutex);
    RConfigNode *node = reinterpret_cast<RConfigNode *>(data);
    SleighArchitecture::shutdown();
    SleighArchitecture::specpaths = FileManage();
    if (R_STR_ISNOTEMPTY(node->value)) {
        SleighArchitecture::scanForSleighDirectories(node->value);
    }
    return true;
}
```

Register callbacks in the ConfigVar constructor ([src/core_ghidra.cpp:42-43]()).

**Batch Processing Integration:**

```bash
# Decompile all functions to directory
r2 -qc 'aaa; afl~[0] | xargs -I {} r2 -qc "s {}; pdg > {}.c"' binary

# Generate JSON for all functions
r2 -qc 'aaa; afl~[0] | xargs -I {} r2 -qc "s {}; pdgj"' binary > all_functions.json

# Compare decompilation with radare2 disassembly
r2 -qc 'aaa; s main; pdga' binary
```

Sources: [src/core_ghidra.cpp:686-703](), [src/core_ghidra.cpp:706-715](), [src/PcodeFixupPreprocessor.cpp](), [src/anal_ghidra.cpp:788-872]()

---

# Page: Debugging and Troubleshooting

# Debugging and Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core_ghidra.cpp](src/core_ghidra.cpp)
- [test/db/extras/anal_ghidra](test/db/extras/anal_ghidra)
- [test/db/extras/ghidra](test/db/extras/ghidra)
- [test/db/extras/r2ghidra](test/db/extras/r2ghidra)

</details>



This page provides guidance for diagnosing and resolving issues with r2ghidra decompilation. It covers verbose output, specialized debugging commands, XML/P-code inspection, and systematic approaches to troubleshooting architecture-specific problems.

For general usage instructions, see [Basic Usage](#3.1). For configuration options, see [Configuration Options](#2.3). For architecture support details, see [Sleigh Processor Support](#4.4).

## Common Decompilation Issues

r2ghidra can encounter various issues during decompilation. Understanding the error types helps diagnose problems quickly.

### Error Categories

| Error Type | Description | Common Causes |
|------------|-------------|---------------|
| `LowlevelError` | Ghidra decompiler internal error | Invalid instruction data, unsupported constructs |
| Architecture mismatch | Wrong Sleigh language selected | Incorrect `asm.arch`/`asm.bits` settings |
| Missing function | "No function at this offset" | Function not analyzed, wrong offset |
| Symbol resolution | Type/scope translation failures | Incomplete radare2 analysis, corrupted SDB |
| Timeout | Process killed after timeout | Complex function, `r2ghidra.timeout` too low |

**Error Handling Flow:**

```mermaid
graph TB
    CMD["pdg Command"] --> LOCK["DecompilerLock"]
    LOCK --> TRY["try block"]
    TRY --> DECOMPILE["Decompile()"]
    DECOMPILE --> ARCH["R2Architecture::init()"]
    DECOMPILE --> SCOPE["R2Scope symbol query"]
    DECOMPILE --> ACTION["action->perform()"]
    
    ARCH --> ARCHERR["Architecture Error"]
    SCOPE --> SCOPEERR["Symbol Error"]
    ACTION --> ACTIONERR["Decompiler Error"]
    
    ARCHERR --> CATCH["catch LowlevelError"]
    SCOPEERR --> CATCH
    ACTIONERR --> CATCH
    
    CATCH --> ERRFMT{Output Format?}
    ERRFMT -->|JSON| JSONERR["PJ error object"]
    ERRFMT -->|Text| LOGERR["R_LOG_WARN"]
    
    JSONERR --> OUTPUT["Console output"]
    LOGERR --> OUTPUT
    
    TRY --> SUCCESS["Successful decompile"]
    SUCCESS --> OUTPUT
```

Sources: [src/core_ghidra.cpp:162-261](), [src/core_ghidra.cpp:283-401]()

### Quick Diagnostics

```bash
# Check which Sleigh language is being used
pdgss

# List available Sleigh languages
pdgs

# Enable verbose mode to see warnings
e r2ghidra.verbose=true
pdg

# Check if function exists and is analyzed
afl | grep <address>
pdf @ <address>
```

Sources: [src/core_ghidra.cpp:561-573](), [src/core_ghidra.cpp:539-559]()

## Verbose Mode and Warning Messages

The `r2ghidra.verbose` configuration variable enables detailed warning output during decompilation. These warnings come from Ghidra's analysis engine and highlight potential issues.

### Enabling Verbose Mode

```bash
# Enable verbose warnings
e r2ghidra.verbose=true

# Decompile with warnings
pdg
```

Warnings are injected into the decompiled function output as special comments via `func->warningHeader()`, prefixed with `[r2ghidra]`.

**Verbose Mode Implementation:**

```mermaid
graph TB
    VERBOSE["cfg_var_verbose.GetBool()"]
    DECOMPILE["Decompile() function"]
    PERFORM["action->perform()"]
    WARNINGS["arch.getWarnings()"]
    
    VERBOSE --> CHECK{Verbose enabled?}
    DECOMPILE --> PERFORM
    PERFORM --> WARNINGS
    
    CHECK -->|true| ITERATE["Iterate warnings"]
    CHECK -->|false| SKIP["Skip warnings"]
    
    ITERATE --> HEADER["func->warningHeader()"]
    HEADER --> PREFIX["Add [r2ghidra] prefix"]
    PREFIX --> OUTPUT["Inject into output"]
    
    SKIP --> OUTPUT
```

Sources: [src/core_ghidra.cpp:75](), [src/core_ghidra.cpp:208-212]()

### Common Warning Types

| Warning | Meaning | Action |
|---------|---------|--------|
| "Globals starting with '_' overlap" | Symbol overlap in global scope | Check symbol naming, use `r2ghidra.rawptr` |
| "Control flow encountered bad instruction data" | Invalid/corrupted instruction | Verify binary integrity, check architecture |
| "Bad instruction - Truncating control flow" | Disassembly failure mid-function | Review instruction at failure point |
| Register/type inference warnings | Type system conflicts | Manually annotate types with `afvt` |

Sources: [test/db/extras/r2ghidra:1707-1726]()

## Debugging Output Formats

r2ghidra provides multiple output formats specifically designed for debugging. Each reveals different aspects of the decompilation process.

### Command Reference

| Command | Purpose | Use Case |
|---------|---------|----------|
| `pdg` | Standard decompiled C code | Normal usage |
| `pdgj` | JSON with annotations | Programmatic access, IDE integration |
| `pdgx` | XML with function metadata | Deep inspection, custom parsing |
| `pdgd` | Debug XML (full state) | Troubleshooting decompiler state |
| `pdgsd N` | P-code disassembly (N instructions) | Low-level instruction analysis |
| `pdgo` | Code with offsets | Mapping C code to assembly |

**Output Format Selection:**

```mermaid
graph LR
    RUNCMD["runcmd()"] --> SWITCH{Command suffix}
    
    SWITCH -->|"" empty| DEFAULT["DecompileMode::DEFAULT"]
    SWITCH -->|"j"| JSON["DecompileMode::JSON"]
    SWITCH -->|"x"| XML["DecompileMode::XML"]
    SWITCH -->|"d"| DEBUG["DecompileMode::DEBUG_XML"]
    SWITCH -->|"o"| OFFSET["DecompileMode::OFFSET"]
    SWITCH -->|"a"| DISASM["DecompileMode::DISASM"]
    SWITCH -->|"sd"| PCODE["Disassemble()"]
    
    DEFAULT --> DECOMPILE["DecompileCmd()"]
    JSON --> DECOMPILE
    XML --> DECOMPILE
    DEBUG --> DECOMPILE
    OFFSET --> DECOMPILE
    DISASM --> DECOMPILE
    
    PCODE --> SLEIGH["PcodeRawOut emit"]
```

Sources: [src/core_ghidra.cpp:583-627](), [src/core_ghidra.cpp:132-140]()

### XML Output (pdgx)

The `pdgx` command generates XML containing both function metadata and annotated code. This is useful for inspecting the decompiler's internal representation.

```bash
pdgx @ main
```

**XML Structure:**
```xml
<result>
  <function>
    <function name="..." size="...">
      <localdb><!-- Variable scope info --></localdb>
      <ast><!-- Abstract syntax tree --></ast>
      <highlist><!-- High-level variable info --></highlist>
      <prototype><!-- Function signature --></prototype>
    </function>
  </function>
  <code>
    <function>
      <!-- Annotated C code with XML markup -->
    </function>
  </code>
</result>
```

Sources: [src/core_ghidra.cpp:225-260](), [test/db/extras/r2ghidra:1766-1979]()

### Debug XML (pdgd)

The `pdgd` command generates comprehensive XML representing the entire decompiler state, including register tracking, context points, and string management.

```bash
pdgd @ main
```

This output includes:
- **Type groups**: Complete type database
- **Database state**: Symbol mappings, property changepoints
- **Context points**: Register states at all program points
- **Comment database**: All code comments
- **String management**: String literal tracking

Sources: [src/core_ghidra.cpp:252-257](), [test/db/extras/r2ghidra:1980-2232]()

### P-code Disassembly (pdgsd)

The `pdgsd` command shows Ghidra's P-code intermediate representation for a specified number of instructions. P-code is Ghidra's architecture-independent IR.

```bash
# Disassemble 8 instructions and show P-code
pdgsd 8
```

**P-code Output Format:**
```
0x08048540: PUSH EBP
    (unique,0x20b00,4) = COPY EBP
    ESP = INT_SUB ESP, 0x4

0x08048541: MOV EBP,ESP
    EBP = COPY ESP
```

Each instruction shows:
- Address and disassembly
- P-code operations with storage locations
- Type information (register, unique, const spaces)

**P-code Generation Flow:**

```mermaid
graph TB
    DISASM["Disassemble()"] --> ARCH["R2Architecture::init()"]
    ARCH --> TRANS["trans = arch.translate"]
    TRANS --> EMIT["PcodeRawOut emit"]
    
    DISASM --> LOOP["For each instruction"]
    LOOP --> PRINT["trans->printAssembly()"]
    LOOP --> TRANSLATE["trans->oneInstruction()"]
    
    TRANSLATE --> EMIT
    EMIT --> VARDATA["print_vardata()"]
    VARDATA --> SPACE{Varnode space}
    
    SPACE -->|register/mem| REG["getRegisterName()"]
    SPACE -->|ram| PTR["byte/word/dword_ptr()"]
    SPACE -->|const| CONST["ConstantSpace::printRaw()"]
    SPACE -->|unique| UNIQUE["Print (unique,offset,size)"]
    
    REG --> OUTPUT["Console output"]
    PTR --> OUTPUT
    CONST --> OUTPUT
    UNIQUE --> OUTPUT
```

Sources: [src/core_ghidra.cpp:496-525](), [src/core_ghidra.cpp:418-494](), [test/db/extras/r2ghidra:2396-2500]()

### JSON Output (pdgj)

The `pdgj` command outputs decompiled code with rich annotations in JSON format. This is ideal for tool integration and programmatic processing.

```bash
pdgj @ main
```

**JSON Structure:**
```json
{
  "code": "\nulong main(void)\n\n{ ... }",
  "annotations": [
    {
      "start": 7,
      "end": 11,
      "type": "function_name",
      "name": "main",
      "offset": 4198782
    }
  ]
}
```

Annotation types include:
- `function_name`: Function calls
- `function_parameter`: Function parameters
- `local_variable`: Local variables
- `global_variable`: Global variable references
- `constant_variable`: Constants/literals
- `offset`: Instruction addresses
- `syntax_highlight`: Syntax elements (keywords, datatypes)

Sources: [src/core_ghidra.cpp:354-364](), [test/db/extras/r2ghidra:295-720]()

## Configuration Variables for Debugging

Several configuration variables affect decompiler behavior and can help isolate issues.

### Key Debug Configuration

| Variable | Default | Purpose |
|----------|---------|---------|
| `r2ghidra.verbose` | `false` | Show warnings in output |
| `r2ghidra.sleighhome` | auto | SLEIGHHOME path for processor specs |
| `r2ghidra.lang` | auto | Override Sleigh language ID |
| `r2ghidra.timeout` | `0` | Timeout in ms (Unix only) |
| `r2ghidra.rawptr` | `true` | Show raw addresses vs symbolic names |
| `r2ghidra.fixups` | `false` | Apply P-code fixups |

**Architecture Override Workflow:**

```mermaid
graph TB
    AUTO["Automatic Detection"] --> SYSINFO["RBinInfo + asm.arch/bits"]
    SYSINFO --> ARCHMAP["ArchMap::getArch()"]
    ARCHMAP --> SLEIGHID["Sleigh ID"]
    
    OVERRIDE["Manual Override"] --> GETLANG["cfg_var_sleighid.GetString()"]
    GETLANG --> CHECK{Empty string?}
    
    CHECK -->|yes| AUTO
    CHECK -->|no| SLEIGHID
    
    SLEIGHID --> R2ARCH["R2Architecture constructor"]
    R2ARCH --> VALIDATE{Valid Sleigh ID?}
    
    VALIDATE -->|yes| INIT["Architecture initialized"]
    VALIDATE -->|no| ERROR["LowlevelError thrown"]
```

Sources: [src/core_ghidra.cpp:56-79](), [src/core_ghidra.cpp:167]()

### Using Manual Architecture Override

When automatic detection fails or selects the wrong variant:

```bash
# List all available Sleigh languages
pdgs

# Check auto-detected language
pdgss

# Override with specific language
e r2ghidra.lang=x86:LE:64:default:gcc
pdg

# For ARM with specific variant
e r2ghidra.lang=ARM:LE:32:v7
pdg

# For PowerPC VLE
e r2ghidra.lang=PowerPC:BE:64:VLE-32addr
pdg
```

Sources: [src/core_ghidra.cpp:539-573](), [test/db/extras/r2ghidra:2266-2394]()

## Systematic Debugging Workflow

When encountering decompilation failures, follow this systematic approach:

```mermaid
graph TB
    FAIL["Decompilation Fails"] --> ERRTYPE{Error Type?}
    
    ERRTYPE -->|"No function"| ANALYZE["Run 'af' or 'aaa'"]
    ERRTYPE -->|LowlevelError| VERBOSE["Enable verbose mode"]
    ERRTYPE -->|Timeout| TIMEOUT["Increase r2ghidra.timeout"]
    ERRTYPE -->|Wrong output| ARCH["Check architecture"]
    
    ANALYZE --> RETRY1["Retry pdg"]
    
    VERBOSE --> WARNINGS["Read warning messages"]
    WARNINGS --> BADDATA{Bad instruction data?}
    BADDATA -->|yes| HEXDUMP["Examine bytes at offset"]
    BADDATA -->|no| SYMBOLS["Check symbol resolution"]
    
    HEXDUMP --> CORRUPT{Data corrupted?}
    CORRUPT -->|yes| FIXBINARY["Fix binary/mapping"]
    CORRUPT -->|no| WRONGARCH["Wrong architecture?"]
    
    TIMEOUT --> COMPLEX["Simplify function or disable fixups"]
    
    ARCH --> CHECKARCH["pdgss - check detected arch"]
    CHECKARCH --> LISTARCH["pdgs - list available"]
    LISTARCH --> OVERRIDE["e r2ghidra.lang=..."]
    OVERRIDE --> RETRY2["Retry pdg"]
    
    SYMBOLS --> TYPES["Check type definitions"]
    TYPES --> SDB["afvt / to type file"]
    
    WRONGARCH --> OVERRIDE
    FIXBINARY --> RETRY1
    SDB --> RETRY2
    COMPLEX --> RETRY2
```

Sources: [src/core_ghidra.cpp:162-261](), [src/core_ghidra.cpp:283-401]()

### Step-by-Step Debugging Process

**1. Verify Basic Setup**

```bash
# Check function exists
afl | grep <address>

# Check architecture settings
e asm.arch
e asm.bits
e asm.cpu

# Check detected Sleigh language
pdgss
```

**2. Enable Detailed Output**

```bash
# Enable verbose mode
e r2ghidra.verbose=true

# Try decompilation and read warnings
pdg
```

**3. Inspect Low-Level Representation**

```bash
# Check P-code for first 10 instructions
pdgsd 10

# Check assembly correspondence
pdgo

# Export full debug XML
pdgd > debug.xml
```

**4. Test Alternative Configurations**

```bash
# Try disabling fixups
e r2ghidra.fixups=false
pdg

# Try raw pointers
e r2ghidra.rawptr=true
pdg

# Try different type propagation
e r2ghidra.roprop=0
pdg
```

**5. Examine Function Context**

```bash
# Check function signature
afi

# Check variable types
afv

# Manually set parameter types if needed
afvr rdi param1 int
afvr rsi param2 char*
pdg
```

Sources: [src/core_ghidra.cpp:142-160](), [test/db/extras/r2ghidra:1-100]()

## Architecture-Specific Issues

Different architectures have unique challenges. Understanding common issues helps rapid diagnosis.

### Common Architecture Problems

| Architecture | Issue | Solution |
|--------------|-------|----------|
| x86 Real Mode | Wrong segment registers | Use `x86:LE:16:Real Mode` |
| ARM | Thumb vs ARM mode confusion | Check `asm.bits`, try ARM:LE:32:v7 variants |
| MIPS | Endianness detection | Explicitly set BE/LE in r2ghidra.lang |
| PowerPC | VLE vs standard encoding | Try PowerPC:BE:64:VLE-32addr |
| x86-64 | Windows vs System V ABI | Use x86:LE:64:default:gcc for correct calling convention |

**Architecture Detection Chain:**

```mermaid
graph TB
    BININFO["RBinInfo"] --> RCLASS["rclass field"]
    BININFO --> MACHINE["machine field"]
    BININFO --> BITS["bits field"]
    
    CONFIG["radare2 Config"] --> ARCH["asm.arch"]
    CONFIG --> CPUVAR["asm.cpu"]
    CONFIG --> BITSVAR["asm.bits"]
    CONFIG --> ENDIAN["cfg.bigendian"]
    
    RCLASS --> ARCHMAP["ArchMap::getArch()"]
    MACHINE --> ARCHMAP
    BITS --> ARCHMAP
    ARCH --> ARCHMAP
    CPUVAR --> ARCHMAP
    BITSVAR --> ARCHMAP
    ENDIAN --> ARCHMAP
    
    ARCHMAP --> LOOKUP["Lookup in archMapClassSpecs"]
    ARCHMAP --> LOOKUPCPU["Lookup in archMapCpuSpecs"]
    
    LOOKUP --> RESULT["Sleigh Language ID"]
    LOOKUPCPU --> RESULT
    
    RESULT --> SLEIGH["SleighArchitecture::loadSpecs()"]
```

Sources: [test/db/extras/r2ghidra:1-100](), [test/db/extras/r2ghidra:102-161]()

### Testing Architecture Variants

```bash
# For x86-16 Real Mode issues
e r2ghidra.lang=x86:LE:16:Real Mode
pdg

# For ARM Cortex variants
pdgs | grep ARM
e r2ghidra.lang=ARM:LE:32:Cortex
pdg

# For MIPS endianness
e r2ghidra.lang=MIPS:BE:32:default
pdg
e r2ghidra.lang=MIPS:LE:32:default
pdg

# For RISCV with compressed instructions
e r2ghidra.lang=RISCV:LE:32:RV32IC
pdg
```

Sources: [test/db/extras/r2ghidra:2266-2394]()

## Interpreting P-code Operations

Understanding P-code operations helps diagnose low-level decompilation issues. P-code is Ghidra's architecture-independent intermediate representation.

### P-code Space Types

| Space | Description | Example |
|-------|-------------|---------|
| `register` | Physical register | `EAX`, `R0`, `RAX` |
| `const` | Constant value | `0x4`, `0x10` |
| `unique` | Temporary variable | `(unique,0x20b00,4)` |
| `ram` | Memory location | `byte_ptr(0x804a068)` |
| `stack` | Stack location | `(stack,0xffffff84)` |

### Common P-code Operations

| Operation | Meaning | Example |
|-----------|---------|---------|
| `COPY` | Direct assignment | `EAX = COPY 0x0` |
| `INT_ADD` | Integer addition | `EAX = INT_ADD EAX, 0xf` |
| `INT_SUB` | Integer subtraction | `ESP = INT_SUB ESP, 0x4` |
| `LOAD` | Memory read | `EAX = LOAD ram(ESP)` |
| `STORE` | Memory write | `STORE ram(ESP), EAX` |
| `INT_EQUAL` | Equality comparison | `ZF = INT_EQUAL EAX, 0x0` |
| `CBRANCH` | Conditional branch | `CBRANCH (dst), condition` |
| `CALL` | Function call | `CALL (target)` |

**P-code Variable Resolution:**

```mermaid
graph TB
    VARNODE["VarnodeData"] --> SPACE["data.space"]
    SPACE --> CHECK{Space type?}
    
    CHECK -->|register/mem| GETREG["getTrans()->getRegisterName()"]
    CHECK -->|ram| MEMPTR["Format as byte/word/dword_ptr()"]
    CHECK -->|const| PRINTCONST["ConstantSpace::printRaw()"]
    CHECK -->|unique| PRINTUNIQ["Print (space,offset,size)"]
    
    GETREG --> OUTPUT["Formatted P-code"]
    MEMPTR --> OUTPUT
    PRINTCONST --> OUTPUT
    PRINTUNIQ --> OUTPUT
    
    OUTPUT --> EMIT["PcodeRawOut::dump()"]
```

Sources: [src/core_ghidra.cpp:422-450](), [test/db/extras/r2ghidra:2397-2500]()

### Reading P-code Output

Example P-code disassembly:
```
0x08048543: SUB ESP,0x88
    CF = INT_LESS ESP, 0x88
    OF = INT_SBORROW ESP, 0x88
    ESP = INT_SUB ESP, 0x88
    SF = INT_SLESS ESP, 0x0
    ZF = INT_EQUAL ESP, 0x0
```

This shows:
1. Original instruction: `SUB ESP, 0x88`
2. Flag updates: Carry (CF), Overflow (OF), Sign (SF), Zero (ZF)
3. Main operation: `ESP = INT_SUB ESP, 0x88`
4. Side effects: All flag computations

If decompilation fails, check P-code for:
- Invalid memory accesses
- Undefined registers
- Malformed control flow
- Unexpected operand types

Sources: [test/db/extras/r2ghidra:2396-2500]()

## Common Error Scenarios and Solutions

### Scenario 1: "No function at this offset"

**Symptom:** Error message when running `pdg`

**Diagnosis:**
```bash
# Check if function exists
afl @ <address>
```

**Solution:**
```bash
# Analyze function
af @ <address>

# Or analyze all functions
aaa

# Then retry
pdg @ <address>
```

Sources: [src/core_ghidra.cpp:163-166]()

### Scenario 2: Incorrect Architecture Decompilation

**Symptom:** Nonsensical decompiled code, wrong register names

**Diagnosis:**
```bash
# Check detected architecture
pdgss

# Check radare2 settings
e asm.arch
e asm.bits
```

**Solution:**
```bash
# List compatible architectures
pdgs | grep <pattern>

# Override with correct architecture
e r2ghidra.lang=<correct-sleigh-id>

# Retry
pdg
```

Sources: [src/core_ghidra.cpp:561-573]()

### Scenario 3: "Control flow encountered bad instruction data"

**Symptom:** Warning in output, truncated decompilation

**Diagnosis:**
```bash
# Enable verbose to see exact location
e r2ghidra.verbose=true
pdg

# Check bytes at failure point
px 32 @ <failed-address>

# Check disassembly
pd 10 @ <failed-address>
```

**Solution:**
- If data in code section: Define as data (`Cd`)
- If corrupted binary: Repair binary file
- If architecture mismatch: Correct Sleigh language
- If intentional padding: Adjust function boundaries

Sources: [test/db/extras/r2ghidra:1707-1726]()

### Scenario 4: Timeout on Complex Functions

**Symptom:** Process killed, timeout message

**Diagnosis:**
```bash
# Check function size
afi @ <address>
```

**Solution:**
```bash
# Increase timeout (Unix only)
e r2ghidra.timeout=10000

# Or disable fixups which can be expensive
e r2ghidra.fixups=false

# Or break function into smaller pieces
# (manually adjust function boundaries)
```

Sources: [src/core_ghidra.cpp:79](), [src/core_ghidra.cpp:630-684]()

### Scenario 5: Type Resolution Failures

**Symptom:** Generic types (int, uint), incorrect pointer types

**Diagnosis:**
```bash
# Check current type database
tk

# Check function variables
afv
```

**Solution:**
```bash
# Load type header
to <path-to-types.h>

# Manually set variable types
afvt <var-name> <type>
afvr <reg> <name> <type>

# For function parameters
afvr rdi param1 char*
afvr rsi param2 int

# Retry decompilation
pdg
```

Sources: [test/db/extras/r2ghidra:2568-2596]()

## Timeout Configuration (Unix Systems)

The `r2ghidra.timeout` configuration implements process-based timeout on Unix systems using fork/exec.

**Timeout Implementation:**

```mermaid
graph TB
    CHECK["r2ghidra.timeout > 0?"] --> UNIX{Unix system?}
    UNIX -->|yes| PIPE["Create pipe()"]
    UNIX -->|no| WARN["R_LOG_WARN unsupported"]
    
    PIPE --> FORK["r_sys_fork()"]
    FORK --> CHILD["Child process"]
    FORK --> PARENT["Parent process"]
    
    CHILD --> RUNCMD["Execute decompilation"]
    RUNCMD --> FLUSH["Flush output"]
    FLUSH --> SIGNAL["Write 0x12 to pipe"]
    SIGNAL --> EXIT["exit(0)"]
    
    PARENT --> SELECT["select() with timeout"]
    SELECT --> COMPLETED{Pipe readable?}
    
    COMPLETED -->|yes| READ["Read 0x12"]
    COMPLETED -->|no| KILL["kill(pid, 9)"]
    
    READ --> SUCCESS["Return output"]
    KILL --> TIMEOUT["Print Timeout"]
    
    WARN --> DIRECT["Run directly"]
    DIRECT --> SUCCESS
```

Sources: [src/core_ghidra.cpp:630-684]()

**Usage:**
```bash
# Set 5 second timeout
e r2ghidra.timeout=5000
pdg @ <complex-function>

# Disable timeout
e r2ghidra.timeout=0
```

Note: Timeout spawns a new process, losing any cached state. First decompilation will be slower than subsequent ones.

Sources: [src/core_ghidra.cpp:630-684]()

---

# Page: Extending r2ghidra

# Extending r2ghidra

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configure](configure)
- [configure.acr](configure.acr)
- [meson.build](meson.build)
- [src/ArchMap.cpp](src/ArchMap.cpp)
- [src/ArchMap.h](src/ArchMap.h)
- [src/R2Architecture.cpp](src/R2Architecture.cpp)
- [src/R2Architecture.h](src/R2Architecture.h)

</details>



This document covers extension points and customization mechanisms in r2ghidra, including adding support for new architectures, customizing output formatting, and integrating custom components into the build system. For information about debugging decompilation issues, see [Debugging and Troubleshooting](#8.1). For details on the core architecture components themselves, see [Core Components](#5).

## Architecture Extension System

The primary extension point in r2ghidra is the architecture support system, which allows new processor architectures to be added through Sleigh specifications and architecture mappings.

### Architecture Mapping Registry

The `ArchMap` system translates radare2's architecture identifiers (`asm.arch`, `asm.cpu`, `asm.bits`) into Ghidra-compatible Sleigh identifiers. The core of this system is the `arch_map` registry defined in [src/ArchMap.cpp:83-178]().

```mermaid
graph TB
    subgraph "radare2 Configuration"
        AsmArch["asm.arch<br/>(e.g., 'arm')"]
        AsmCpu["asm.cpu<br/>(e.g., 'cortex')"]
        AsmBits["asm.bits<br/>(e.g., 64)"]
        CfgBigEndian["cfg.bigendian"]
    end
    
    subgraph "ArchMap Registry"
        ArchMapLookup["arch_map<br/>std::map<string, ArchMapper>"]
        ArchMapper["ArchMapper<br/>- arch: Mapper<string><br/>- flavor: Mapper<string><br/>- bits: Mapper<ut64><br/>- big_endian: Mapper<bool>"]
    end
    
    subgraph "Sleigh Identifier"
        SleighId["Sleigh ID Format:<br/>PROCESSOR:ENDIAN:BITS:FLAVOR:COMPILER<br/>e.g., 'AARCH64:LE:64:v8A:gcc'"]
    end
    
    subgraph "Compiler Detection"
        BinInfo["RBinInfo<br/>rclass field"]
        CompilerMap["compiler_map<br/>- elf -> gcc<br/>- pe -> windows<br/>- mach0 -> clang"]
    end
    
    AsmArch --> ArchMapLookup
    ArchMapLookup --> ArchMapper
    AsmCpu --> ArchMapper
    AsmBits --> ArchMapper
    CfgBigEndian --> ArchMapper
    BinInfo --> CompilerMap
    
    ArchMapper --> SleighId
    CompilerMap --> SleighId
    
    SleighId --> R2Architecture["R2Architecture<br/>SleighArchitecture"]
```

**Sources:** [src/ArchMap.cpp:83-178](), [src/ArchMap.cpp:180-200](), [src/ArchMap.h:14-26]()

### Adding a New Architecture

To add support for a new architecture, two main modifications are required: registering the architecture in the `arch_map` and ensuring Sleigh specifications are available.

#### Step 1: Register in arch_map

Add an entry to the `arch_map` in [src/ArchMap.cpp:83-178](). The basic structure is:

```cpp
{ "arch_name", {
    "SLEIGH_PROCESSOR_NAME",
    "default_flavor",
    bits_value_or_mapper,
    big_endian_value_or_mapper,
    min_opcode_size,
    max_opcode_size
}}
```

**Simple Architecture Example:**

For a straightforward architecture with fixed parameters, use constant values:

| Parameter | Description | Example |
|-----------|-------------|---------|
| Architecture key | radare2 `asm.arch` value | `"z80"` |
| Processor name | Ghidra Sleigh processor | `"z80"` |
| Flavor | Processor variant | `"default"` |
| Bits | Architecture word size | `8` |
| Endianness | Byte order | `false` (little-endian) |
| Min opcode size | Minimum instruction bytes | `1` |
| Max opcode size | Maximum instruction bytes | `4` |

**Sources:** [src/ArchMap.cpp:110](), [src/ArchMap.cpp:94-98]()

#### Step 2: Custom Architecture Mappers

For architectures that require dynamic configuration based on radare2 settings, use custom mappers with lambda functions:

```mermaid
graph TB
    subgraph "Mapper Types"
        BaseMapper["BaseMapper<T><br/>std::function<T(RCore*)>"]
        MapperString["Mapper<string>"]
        MapperUt64["Mapper<ut64>"]
        MapperBool["Mapper<bool>"]
        MapperInt["Mapper<int>"]
    end
    
    subgraph "Predefined Mappers"
        BitsMapperDefault["bits_mapper_default<br/>reads asm.bits from core->config"]
        BigEndianMapperDefault["big_endian_mapper_default<br/>reads cfg.bigendian"]
    end
    
    subgraph "Custom Mapper Macros"
        CustomBaseid["CUSTOM_BASEID(lambda)<br/>Define processor name logic"]
        CustomFlavor["CUSTOM_FLAVOR(lambda)<br/>Define flavor selection"]
        CustomBits["CUSTOM_BITS(lambda)<br/>Define bit width calculation"]
    end
    
    subgraph "Example: ARM Architecture"
        ArmMapper["ARM ArchMapper:<br/>- BASEID: BITS==64 ? 'AARCH64' : 'ARM'<br/>- FLAVOR: BITS==64 ? 'v8A' : 'v7'<br/>- BITS: BITS==64 ? 64 : 32"]
    end
    
    BaseMapper --> MapperString
    BaseMapper --> MapperUt64
    BaseMapper --> MapperBool
    BaseMapper --> MapperInt
    
    CustomBaseid --> ArmMapper
    CustomFlavor --> ArmMapper
    CustomBits --> ArmMapper
    
    BitsMapperDefault -.default.-> ArmMapper
```

**ARM Architecture Example** [src/ArchMap.cpp:146-157]():

The ARM architecture demonstrates switching between ARM32 and AARCH64 based on `asm.bits`:

- **CUSTOM_BASEID**: Returns `"AARCH64"` when `asm.bits=64`, otherwise `"ARM"`
- **CUSTOM_FLAVOR**: Returns `"v8A"` for 64-bit, `"v7"` for 32-bit
- **CUSTOM_BITS**: Normalizes to either 64 or 32 bits

**M68K Family Example** [src/ArchMap.cpp:116-133]():

The M68K architecture demonstrates CPU-specific flavor selection based on `asm.cpu`:

- Reads `asm.cpu` configuration
- Maps specific CPU values (`"68020"`, `"68030"`, `"68060"`) to Ghidra flavors
- Falls back to `"default"` for unrecognized CPUs

**Sources:** [src/ArchMap.cpp:14-32](), [src/ArchMap.cpp:34-39](), [src/ArchMap.cpp:41-73](), [src/ArchMap.cpp:76-80]()

#### Step 3: Sleigh Specification Files

Sleigh specifications must be available in the `SLEIGHHOME` directory. The required files are:

| File Type | Extension | Purpose |
|-----------|-----------|---------|
| Language Definitions | `.ldefs` | Index of available processors |
| Processor Specs | `.pspec` | Register layout and address spaces |
| Compiler Specs | `.cspec` | Calling conventions and ABI |
| Compiled Sleigh | `.sla` | Instruction semantics (binary format) |

These files are provided by the `ghidra-native` subproject and are automatically located during r2ghidra initialization. To add a custom architecture, either:

1. **Extend ghidra-native subproject**: Add your `.slaspec`, `.pspec`, `.cspec`, and `.ldefs` files to the ghidra-native repository
2. **Custom SLEIGHHOME**: Set the `r2ghidra.sleighhome` configuration to point to a directory containing your specifications

**Sources:** Diagram 4 in high-level architecture overview, [src/R2Architecture.cpp:44-46]()

### Architecture Mapper Implementation Details

The `ArchMapper` class encapsulates the mapping logic:

```mermaid
classDiagram
    class ArchMapper {
        -Mapper~string~ arch
        -Mapper~string~ flavor
        -Mapper~bool~ big_endian
        -Mapper~ut64~ bits
        +int minopsz
        +int maxopsz
        +Map(RCore*) string
    }
    
    class Mapper~T~ {
        -function~T(RCore*)~ func
        +Map(RCore*) T
    }
    
    class SleighIdFromCore {
        +SleighIdFromCore(RCore*) string
        +SleighIdFromSleighAsmConfig() string
    }
    
    class CompilerFromCore {
        +CompilerFromCore(RCore*) string
    }
    
    ArchMapper --> Mapper : contains
    SleighIdFromCore --> ArchMapper : uses
    ArchMapper --> CompilerFromCore : calls
    
    note for ArchMapper "Map() produces:<br/>arch:ENDIAN:bits:flavor:compiler"
    note for SleighIdFromCore "Entry point for arch resolution"
```

The `SleighIdFromCore()` function [src/ArchMap.cpp:202-231]() is the primary entry point:

1. Collects available Sleigh language descriptions from `SLEIGHHOME`
2. Reads `asm.arch` from radare2 configuration
3. Handles special case for `r2ghidra` arch (Sleigh assembly plugin)
4. Looks up architecture in `arch_map` registry
5. Calls `ArchMapper::Map()` to generate the full Sleigh ID string

**Sources:** [src/ArchMap.cpp:202-231](), [src/ArchMap.cpp:259-282](), [src/ArchMap.cpp:41-73]()

## Calling Convention Extensions

Calling conventions are mapped through the `cc_map` in R2Architecture, which translates radare2 calling convention names to Ghidra's `ProtoModel` identifiers.

### Extending the Calling Convention Map

The `cc_map` is defined in [src/R2Architecture.cpp:20-31]():

| radare2 CC | Ghidra ProtoModel | Notes |
|------------|-------------------|-------|
| `cdecl` | `__cdecl` | Standard C calling convention |
| `fastcall` | `__fastcall` | Register-based parameters |
| `ms` | `__fastcall` | Microsoft fastcall |
| `stdcall` | `__stdcall` | Pascal-style convention |
| `cdecl-thiscall-ms` | `__thiscall` | C++ member functions |
| `amd64` | `__stdcall` | AMD64 ABI |
| `arm32`/`arm64`/`arm16` | `__stdcall`/`__cdecl` | ARM variants |

To add a new calling convention mapping:

1. Add an entry to the `cc_map` static map
2. Ensure the corresponding `ProtoModel` exists in the Sleigh compiler specification (`.cspec` file)
3. The `protoModelFromR2CC()` method [src/R2Architecture.cpp:49-59]() will resolve the mapping

**Sources:** [src/R2Architecture.cpp:20-31](), [src/R2Architecture.cpp:49-59]()

## Type System Extensions

The type system bridge is implemented through `R2TypeFactory`, which converts radare2's SDB type database to Ghidra's `Datatype` objects. Extension points include:

### Custom Core Types

Core types are registered in the `buildCoreTypes()` method [src/R2Architecture.cpp:136-174](). To add new core types:

```mermaid
graph LR
    subgraph "R2Architecture Initialization"
        BuildTypegrp["buildTypegrp()<br/>creates R2TypeFactory"]
        BuildCoreTypes["buildCoreTypes()<br/>registers core types"]
    end
    
    subgraph "Type Registration"
        SetCoreType["types->setCoreType()<br/>parameters:<br/>- name: string<br/>- size: int<br/>- metatype: type_metatype<br/>- chartype: bool"]
    end
    
    subgraph "Type Categories"
        Primitives["Primitive Types:<br/>void, bool, int, uint"]
        FloatingPoint["Floating Point:<br/>float, double, float10"]
        Characters["Character Types:<br/>char, wchar, char16_t"]
        Special["Special Types:<br/>code"]
    end
    
    BuildTypegrp --> BuildCoreTypes
    BuildCoreTypes --> SetCoreType
    SetCoreType --> Primitives
    SetCoreType --> FloatingPoint
    SetCoreType --> Characters
    SetCoreType --> Special
    
    SetCoreType --> CacheTypes["cacheCoreTypes()<br/>finalizes registration"]
```

The `TYPE_*` metatypes are defined by Ghidra's type system:
- `TYPE_VOID`: Void type
- `TYPE_BOOL`: Boolean type
- `TYPE_INT`: Signed integer
- `TYPE_UINT`: Unsigned integer
- `TYPE_FLOAT`: Floating-point
- `TYPE_CODE`: Code/function pointer
- `TYPE_UNKNOWN`: Unresolved type

**Sources:** [src/R2Architecture.cpp:136-174](), [src/R2Architecture.cpp:176-179]()

### Type Factory Customization

To implement custom type resolution logic, extend the `R2TypeFactory` class:

1. Create a subclass of `R2TypeFactory`
2. Override type resolution methods for custom behavior
3. Replace the factory in `buildTypegrp()` [src/R2Architecture.cpp:176-179]()

The type factory is accessible via `R2Architecture::getTypeFactory()` [src/R2Architecture.h:33]().

**Sources:** [src/R2Architecture.cpp:176-179](), [src/R2Architecture.h:33]()

## Output Format Customization

Output formatting is handled by multiple components depending on the output mode requested.

```mermaid
graph TB
    subgraph "Command Layer"
        PDG["pdg - Text output"]
        PDGJ["pdgj - JSON output"]
        PDGX["pdgx - XML output"]
        PDGA["pdga - Assembly annotated"]
    end
    
    subgraph "Formatting Components"
        R2PrintC["R2PrintC<br/>C code emission"]
        CodeXMLParse["CodeXMLParse<br/>XML parsing and annotation"]
        EmitXML["emitXML()<br/>Ghidra's XML emitter"]
        EmitJSON["JSON serialization<br/>Manual formatting"]
    end
    
    subgraph "External Dependencies"
        PugiXML["pugixml library<br/>XML parsing"]
    end
    
    PDG --> R2PrintC
    PDGX --> EmitXML
    PDGX --> CodeXMLParse
    PDGA --> CodeXMLParse
    PDGJ --> EmitJSON
    
    CodeXMLParse --> PugiXML
    R2PrintC --> PugiXML
    
    R2PrintC -.used by.-> CodeXMLParse
```

**Sources:** [meson.build:95](), Diagram 5 in high-level architecture overview

### Customizing C Code Output

The `R2PrintC` class formats decompiled code as C. To customize formatting:

1. Extend the `R2PrintC` class with custom formatting methods
2. Modify C code emission in the print methods
3. Register your custom printer in the decompilation pipeline

The printer interfaces with the `pugixml` library for XML-based code representation.

**Sources:** [meson.build:18](), [meson.build:95]()

## Build System Integration

Adding new components to r2ghidra requires modifications to the build system. r2ghidra supports three build systems: Meson, ACR/Make, and CMake.

### Adding Source Files to Meson Build

The Meson build system is configured in [meson.build:1-122](). To add new source files:

```mermaid
graph TB
    subgraph "Source Lists"
        R2GhidraSources["r2ghidra_sources<br/>Core bridge components<br/>[meson.build:10-24]"]
        CorePluginSources["r2ghidra_core_sources<br/>Plugin implementation<br/>[meson.build:97-104]"]
        SleighcSources["sleighc_sources<br/>Sleigh compiler wrapper<br/>[meson.build:106-110]"]
    end
    
    subgraph "Build Targets"
        CorePlugin["core_r2ghidra<br/>shared_library"]
    end
    
    subgraph "Dependencies"
        GhidraNative["ghidra-native subproject<br/>libdecomp_static, slgh_static"]
        PugiXML["pugixml subproject"]
        ZLib["zlib dependency"]
        R2Core["r_core dependency<br/>pkg-config"]
    end
    
    R2GhidraSources --> CorePluginSources
    CorePluginSources --> CorePlugin
    SleighcSources -.optional.-> CorePlugin
    
    GhidraNative --> CorePlugin
    PugiXML --> CorePlugin
    ZLib --> CorePlugin
    R2Core --> CorePlugin
    
    CorePlugin --> InstallDir["Install to r2_plugdir"]
```

**Adding a New Source File:**

1. **For core bridge components** (architecture adapters, loaders, etc.), add to `r2ghidra_sources`:
   ```python
   r2ghidra_sources = [
     'src/R2Architecture.cpp',
     'src/YourNewComponent.cpp',  # Add here
     # ...
   ]
   ```

2. **For plugin-level code** (commands, analysis), add to `r2ghidra_core_sources`:
   ```python
   r2ghidra_core_sources = [
     r2ghidra_sources,
     'src/core_ghidra.cpp',
     'src/your_new_plugin.cpp',  # Add here
   ]
   ```

3. **Update include directories** if needed in `incdirs` [meson.build:26-28]()

**Sources:** [meson.build:10-24](), [meson.build:97-110](), [meson.build:112-120]()

### Adding to ACR Build System

The ACR (AutoConf Replacement) build system uses [configure.acr:1-27]() and generated Makefiles. To add source files:

1. Modify `configure.acr` to add configuration checks if your component has new dependencies
2. Update the Makefile templates (`.acr` files) to include your source files
3. Regenerate the build system with `./configure`

The ACR system is primarily used for UNIX-like systems and macOS builds.

**Sources:** [configure.acr:1-27](), [configure:1-568]()

### Integration with CI/CD

The GitHub Actions CI pipeline automatically tests new components across platforms. The pipeline configuration is in `.github/workflows/`:

| Workflow | Purpose | Platforms |
|----------|---------|-----------|
| `linux-acr.yml` | ACR build on Linux | Ubuntu latest |
| `linux-deb.yml` | Debian package build | Ubuntu with r2 packages |
| `linux-meson.yml` | Meson build on Linux | Ubuntu latest |
| `macos.yml` | macOS builds | x86_64 and arm64 |
| `w64.yml` | Windows build | Windows with MSVC |

New source files are automatically included if added to the appropriate Meson lists. No CI changes are required unless adding new dependencies.

**Sources:** Diagram 3 in high-level architecture overview

## Configuration Variable Extensions

r2ghidra exposes configuration through radare2's `r2ghidra.*` namespace. To add new configuration variables:

### Defining Configuration Variables

Configuration variables are accessed through `RCore->config`:

```cpp
// Reading configuration
bool verbose = r_config_get_b(core->config, "r2ghidra.verbose");
const char *sleighhome = r_config_get(core->config, "r2ghidra.sleighhome");

// Setting defaults during plugin initialization
r_config_set_b(core->config, "r2ghidra.newfeature", true);
r_config_set(core->config, "r2ghidra.custompath", "/default/path");
```

Configuration variables should follow the naming convention `r2ghidra.<component>.<setting>` for organization.

**Sources:** [src/R2Architecture.cpp:35](), [src/ArchMap.cpp:217]()

## Register Profile Extensions

Custom register profiles can be added for architecture-specific register layouts. The register system is built in `buildTranslator()` [src/R2Architecture.cpp:89-93]():

```mermaid
graph TB
    subgraph "Register Loading"
        BuildTranslator["buildTranslator()<br/>Called during arch init"]
        LoadRegisters["loadRegisters()<br/>Populates register map"]
    end
    
    subgraph "Register Map"
        RegistersMap["registers<br/>map<string, VarnodeData>"]
        LowercaseMap["Lowercase aliases<br/>for case-insensitive lookup"]
    end
    
    subgraph "Register Resolution"
        GetAllRegisters["translate->getAllRegisters()<br/>From Sleigh specs"]
        RegisterAddress["registerAddressFromR2Reg()<br/>Resolves r2 reg names"]
    end
    
    BuildTranslator --> LoadRegisters
    LoadRegisters --> GetAllRegisters
    GetAllRegisters --> RegistersMap
    RegistersMap --> LowercaseMap
    
    RegisterAddress --> RegistersMap
```

The `registers` map [src/R2Architecture.cpp:62-75]() stores both original register names and lowercase variants for flexible lookup. Custom architectures automatically inherit register definitions from their Sleigh `.pspec` files.

**Sources:** [src/R2Architecture.cpp:61-93](), [src/R2Architecture.h:21]()

## Advanced Extension Patterns

### Custom Architecture Subclassing

For architectures requiring extensive customization beyond mapper functions, subclass `R2Architecture`:

```cpp
class CustomR2Architecture : public R2Architecture {
public:
    CustomR2Architecture(RCore *core, const string &sleigh_id)
        : R2Architecture(core, sleigh_id) {}
    
protected:
    void postSpecFile() override {
        R2Architecture::postSpecFile();
        // Custom post-processing
    }
    
    void buildAction(DocumentStorage &store) override {
        // Custom decompilation pipeline
    }
};
```

Key overridable methods:

| Method | Purpose | Override Use Case |
|--------|---------|-------------------|
| `buildTranslator()` | Create Sleigh translator | Custom instruction semantics |
| `buildLoader()` | Create binary loader | Custom memory layout |
| `buildDatabase()` | Create symbol database | Custom symbol resolution |
| `buildCoreTypes()` | Register primitive types | Additional type primitives |
| `postSpecFile()` | Post-initialization setup | Custom function attributes |
| `buildAction()` | Configure analysis pipeline | Custom analysis passes |

**Sources:** [src/R2Architecture.h:44-52](), [src/R2Architecture.cpp:89-123]()

### P-code Fixup Preprocessor

The `PcodeFixupPreprocessor` allows custom transformations of P-code operations before decompilation. This is useful for architecture-specific optimizations or workarounds:

1. Create a custom preprocessor implementing P-code transformation logic
2. Register it in the architecture initialization
3. It will be invoked during instruction translation

**Sources:** [meson.build:23]()

## Extension Checklist

When adding a new extension to r2ghidra:

- [ ] Add architecture mapping to `arch_map` in [src/ArchMap.cpp]()
- [ ] Ensure Sleigh specifications (`.sla`, `.pspec`, `.cspec`, `.ldefs`) are available
- [ ] Add source files to [meson.build]() `r2ghidra_sources` or `r2ghidra_core_sources`
- [ ] Add calling convention mappings to `cc_map` if needed
- [ ] Register custom core types in `buildCoreTypes()` if needed
- [ ] Update register profiles if custom register layout required
- [ ] Test across supported platforms using CI/CD pipeline
- [ ] Document configuration variables in `r2ghidra.*` namespace
- [ ] Verify integration with radare2's analysis framework

**Sources:** Throughout document, synthesized from [src/ArchMap.cpp](), [src/R2Architecture.cpp](), [meson.build]()

---

# Page: Licensing

# Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [COPYING](COPYING)

</details>



This document explains the licensing terms for r2ghidra, including the GNU Lesser General Public License version 3 (LGPLv3) under which the project is distributed, implications for users and developers, requirements for distribution and modification, and the licenses of third-party dependencies.

For information about building and distributing r2ghidra, see [Build System](#6). For information about extending r2ghidra functionality, see [Extending r2ghidra](#8.2).

---

## License Overview

r2ghidra is distributed under the **GNU Lesser General Public License version 3 (LGPLv3)**. This license is specified in the [COPYING:1-2]() file at the root of the repository.

The LGPLv3 is a permissive copyleft license that allows r2ghidra to be used as a library component in both open-source and proprietary applications, while requiring that modifications to r2ghidra itself remain open source.

### Key License Characteristics

| Aspect | Requirement |
|--------|-------------|
| **Use** | Permitted for any purpose, commercial or non-commercial |
| **Modification** | Allowed; modified versions must be distributed under LGPLv3 |
| **Distribution** | Must include license text and source code or installation information |
| **Linking** | Proprietary applications may link dynamically without source disclosure |
| **Patent Grant** | Includes implicit patent license from contributors |
| **Warranty** | Provided "as-is" with no warranty |

**Diagram: r2ghidra License Hierarchy**

```mermaid
graph TB
    subgraph "r2ghidra Project"
        r2ghidra["r2ghidra<br/>LGPLv3"]
        CorePlugin["core_ghidra.cpp<br/>LGPLv3"]
        AnalPlugin["anal_ghidra.cpp<br/>LGPLv3"]
        R2Arch["R2Architecture.cpp<br/>LGPLv3"]
        R2Scope["R2Scope.cpp<br/>LGPLv3"]
        R2TypeFactory["R2TypeFactory.cpp<br/>LGPLv3"]
        SleighAsm["SleighAsm.cpp<br/>LGPLv3"]
    end
    
    subgraph "External Dependencies"
        GhidraNative["ghidra-native<br/>Apache 2.0"]
        Pugixml["pugixml<br/>MIT"]
        Zlib["zlib<br/>zlib License"]
        Radare2["radare2<br/>LGPLv3"]
    end
    
    subgraph "User Application"
        ProprietaryApp["Proprietary Application<br/>Any License"]
        OpenSourceApp["Open Source Application<br/>Any License"]
    end
    
    r2ghidra --> CorePlugin
    r2ghidra --> AnalPlugin
    r2ghidra --> R2Arch
    r2ghidra --> R2Scope
    r2ghidra --> R2TypeFactory
    r2ghidra --> SleighAsm
    
    r2ghidra --> GhidraNative
    r2ghidra --> Pugixml
    r2ghidra --> Zlib
    r2ghidra --> Radare2
    
    ProprietaryApp -.dynamic linking.-> r2ghidra
    OpenSourceApp -.static/dynamic linking.-> r2ghidra
```

Sources: [COPYING:1-166]()

---

## GNU Lesser General Public License v3

The LGPLv3 is based on the GNU General Public License version 3 (GPLv3) with additional permissions that make it suitable for library use. The license text in [COPYING:9-11]() states:

> "This version of the GNU Lesser General Public License incorporates the terms and conditions of version 3 of the GNU General Public License, supplemented by the additional permissions listed below."

### License Definitions

The LGPLv3 defines several key terms in [COPYING:13-41]():

| Term | Definition | Implication |
|------|------------|-------------|
| **The Library** | r2ghidra itself, including all source files | Subject to LGPLv3 terms |
| **Application** | Any work that uses r2ghidra's interface but is not based on it | Can be under any license |
| **Combined Work** | A work produced by combining/linking an Application with r2ghidra | Special linking provisions apply |
| **Linked Version** | The particular version of r2ghidra used in a Combined Work | Determines compatibility requirements |
| **Minimal Corresponding Source** | Source code for the Combined Work, excluding Application code | Only r2ghidra modifications must be disclosed |
| **Corresponding Application Code** | Object/source code for the Application itself | Does not need to be disclosed |

### Exception to Section 3 of GPLv3

The most important provision is in [COPYING:42-45]():

> "You may convey a covered work under sections 3 and 4 of this License without being bound by section 3 of the GNU GPL."

This means that unlike GPLv3, **LGPLv3 does not require applications that use r2ghidra to be open source**. This exception is what distinguishes LGPL from GPL and makes r2ghidra suitable for integration into proprietary software.

**Diagram: License Requirements by Usage Scenario**

```mermaid
graph TB
    subgraph "Usage Scenarios"
        UseAsIs["Use r2ghidra unmodified<br/>via dynamic linking"]
        ModifyR2ghidra["Modify r2ghidra source<br/>and distribute"]
        StaticLink["Statically link r2ghidra<br/>into application"]
        CreateDerivative["Create derivative work<br/>based on r2ghidra"]
    end
    
    subgraph "Requirements: Use As-Is"
        DynamicReq1["No source disclosure<br/>for your application"]
        DynamicReq2["Allow users to replace<br/>r2ghidra library"]
        DynamicReq3["Include copyright notices<br/>in documentation"]
    end
    
    subgraph "Requirements: Modifications"
        ModReq1["Distribute modified source<br/>under LGPLv3"]
        ModReq2["Document all changes<br/>prominently"]
        ModReq3["Provide install instructions<br/>if required"]
    end
    
    subgraph "Requirements: Static Linking"
        StaticReq1["Provide object files<br/>for relinking"]
        StaticReq2["OR: Use shared library<br/>mechanism instead"]
        StaticReq3["Include full license<br/>text"]
    end
    
    subgraph "Requirements: Derivative Works"
        DerivReq1["Entire work must be<br/>LGPLv3 or compatible"]
        DerivReq2["Disclose full source<br/>code"]
        DerivReq3["Cannot add further<br/>restrictions"]
    end
    
    UseAsIs --> DynamicReq1
    UseAsIs --> DynamicReq2
    UseAsIs --> DynamicReq3
    
    ModifyR2ghidra --> ModReq1
    ModifyR2ghidra --> ModReq2
    ModifyR2ghidra --> ModReq3
    
    StaticLink --> StaticReq1
    StaticLink --> StaticReq2
    StaticLink --> StaticReq3
    
    CreateDerivative --> DerivReq1
    CreateDerivative --> DerivReq2
    CreateDerivative --> DerivReq3
```

Sources: [COPYING:42-127]()

---

## Implications for Users

### Using r2ghidra As-Is

If you use r2ghidra without modification, you have minimal obligations:

1. **No Source Disclosure Required**: Your application source code does not need to be disclosed
2. **Dynamic Linking Preferred**: Load r2ghidra as a plugin to radare2 (the standard use case)
3. **Include Copyright Notices**: Include attribution in your documentation or about dialog

The typical usage pattern—installing r2ghidra via `r2pm` or package managers and using it through radare2's plugin system—fully complies with the license without any additional requirements.

### Commercial Use

r2ghidra can be used in commercial applications without restriction. The LGPLv3 explicitly permits commercial use, and dynamic linking (the standard integration method) does not require disclosing your proprietary application source code.

### Redistribution

If you redistribute r2ghidra (unmodified), you must:

1. **Include License Text**: Distribute the complete [COPYING:1-166]() file
2. **Preserve Copyright Notices**: Maintain all existing copyright headers
3. **Provide Source Access**: Either include source or provide instructions to obtain it

Sources: [COPYING:79-127]()

---

## Implications for Developers

### Modifying r2ghidra

If you modify r2ghidra source code and distribute your modified version, the requirements from [COPYING:47-61]() apply:

1. **License Modifications Under LGPLv3**: All changes must be released under LGPLv3
2. **Document Changes**: Clearly mark what was modified and when
3. **Provide Source Code**: Make the complete modified source available
4. **Maintain Functionality**: If your changes add new dependencies on application-provided functions, ensure graceful degradation

#### Example: Adding Custom Output Format

If you modify [core_ghidra.cpp]() to add a custom decompilation output format and distribute binaries:

- ✅ **Allowed**: Modifications can be distributed
- ⚠️ **Required**: Modified source must be provided under LGPLv3
- ⚠️ **Required**: Changes must be documented
- ✅ **Allowed**: Can be used in proprietary applications via dynamic linking

### Creating Derivative Works

A derivative work is one that incorporates substantial portions of r2ghidra code rather than just linking to it. Examples include:

- Copying classes like `R2Architecture` or `R2Scope` into a different project
- Creating a new decompiler that reuses significant r2ghidra code
- Forking r2ghidra to create a different tool

**Requirements for derivative works:**
- Entire derivative must be licensed under LGPLv3 or GPL-compatible license
- Cannot add additional restrictions
- Must provide complete source code

### Combined Works and Linking

The [COPYING:79-127]() section on Combined Works provides detailed requirements for applications that link with r2ghidra:

**Diagram: Linking Scenarios and Requirements**

```mermaid
graph TB
    subgraph "Dynamic Linking (Recommended)"
        DynLink["Application loads r2ghidra<br/>at runtime via radare2 plugin system"]
        DynReq1["Application can be<br/>any license"]
        DynReq2["Users can replace<br/>r2ghidra.so/dll"]
        DynReq3["Include copyright notice<br/>in application"]
        DynReq4["Provide copy of LGPLv3<br/>with distribution"]
    end
    
    subgraph "Static Linking"
        StatLink["Application embeds<br/>r2ghidra code"]
        StatReq1["Must provide object files<br/>for relinking"]
        StatReq2["OR: Switch to shared<br/>library mechanism"]
        StatReq3["Include installation<br/>information"]
        StatReq4["Minimal Corresponding Source<br/>must be available"]
    end
    
    subgraph "Header-Only Use"
        HeaderUse["Application includes<br/>r2ghidra headers"]
        HeaderReq1["If only using definitions:<br/>no restrictions"]
        HeaderReq2["If using substantial code<br/>from headers: LGPLv3 applies"]
        HeaderReq3["Must include copyright<br/>notice"]
    end
    
    DynLink --> DynReq1
    DynLink --> DynReq2
    DynLink --> DynReq3
    DynLink --> DynReq4
    
    StatLink --> StatReq1
    StatLink --> StatReq2
    StatLink --> StatReq3
    StatLink --> StatReq4
    
    HeaderUse --> HeaderReq1
    HeaderUse --> HeaderReq2
    HeaderUse --> HeaderReq3
```

Sources: [COPYING:79-127]()

### Object Code and Installation Information

If statically linking, [COPYING:99-126]() requires providing either:

**Option 4d0**: Convey the Minimal Corresponding Source and Corresponding Application Code in a form suitable for relinking

**Option 4d1**: Use a suitable shared library mechanism (dynamic linking)

Most developers should choose **Option 4d1** (dynamic linking), which is the standard r2ghidra deployment model.

---

## Dependency Licenses

r2ghidra depends on several third-party libraries, each with its own license:

### Dependency License Summary

| Dependency | License | Type | Compatibility |
|------------|---------|------|---------------|
| **ghidra-native** | Apache License 2.0 | Permissive | ✅ LGPLv3 compatible |
| **pugixml** | MIT License | Permissive | ✅ LGPLv3 compatible |
| **zlib** | zlib License | Permissive | ✅ LGPLv3 compatible |
| **radare2** | LGPLv3 | Copyleft | ✅ Same license |

### ghidra-native (Apache 2.0)

The Ghidra decompiler components (`libdecomp_static.a`, `slgh_static.a`) are licensed under Apache License 2.0. This is a permissive license compatible with LGPLv3. Key provisions:

- ✅ Commercial use allowed
- ✅ Modification allowed
- ✅ Distribution allowed
- ⚠️ Patent grant included
- ⚠️ Must preserve copyright notices

The Apache 2.0 license does not impose copyleft requirements, so linking with LGPLv3 code (r2ghidra) is permitted.

### pugixml (MIT License)

Used in [R2PrintC]() for XML parsing. MIT License is highly permissive:

- ✅ Commercial use allowed
- ✅ Modification allowed
- ✅ Distribution allowed
- ✅ Sublicensing allowed
- ⚠️ Must include copyright notice

### zlib (zlib License)

Used in [R2LoadImage]() for compression. Similar to MIT License:

- ✅ Commercial use allowed
- ✅ Modification allowed
- ✅ Distribution allowed
- ⚠️ Must acknowledge use in documentation

### radare2 (LGPLv3)

r2ghidra is a plugin for radare2, which is also LGPLv3. Since both use the same license, there are no compatibility concerns.

**Diagram: License Compatibility Flow**

```mermaid
graph LR
    subgraph "Permissive Dependencies"
        Apache["ghidra-native<br/>Apache 2.0"]
        MIT["pugixml<br/>MIT"]
        Zlib["zlib<br/>zlib"]
    end
    
    subgraph "r2ghidra Layer"
        R2Ghidra["r2ghidra<br/>LGPLv3"]
    end
    
    subgraph "Host Application"
        R2["radare2<br/>LGPLv3"]
    end
    
    subgraph "User Application"
        App["Your Application<br/>Any License"]
    end
    
    Apache -->|"Compatible"| R2Ghidra
    MIT -->|"Compatible"| R2Ghidra
    Zlib -->|"Compatible"| R2Ghidra
    
    R2Ghidra -->|"Plugin Interface"| R2
    
    App -->|"Dynamic Link"| R2
    App -->|"Uses Plugin"| R2Ghidra
```

Sources: Repository structure (ghidra-native, third-party directories)

---

## Distribution Requirements

### Binary Distribution

When distributing compiled r2ghidra binaries (e.g., `.so`, `.dll`, `.dylib` files):

**Required Components:**

1. **License Text**: Include complete [COPYING:1-166]() file
2. **Copyright Notices**: Preserve all copyright headers from source files
3. **Attribution**: Credit r2ghidra project and contributors
4. **Source Access**: Provide source code or written offer to provide it

**Optional but Recommended:**

- Include README with build instructions
- Document any configuration or dependencies
- Provide link to official repository: https://github.com/radareorg/r2ghidra

### Source Distribution

When distributing source code (e.g., via `git clone` or tarballs):

**Required:**
- Include [COPYING]() file in distribution root
- Preserve all copyright headers in source files
- Include build system files ([meson.build](), [Makefile.acr]())
- Maintain git submodule references if applicable

### Package Distribution

When creating packages (e.g., `.deb`, `.rpm`, `.pkg` files):

**Required:**
- Package metadata must declare LGPLv3 license
- Include license file in package documentation directory
- Provide source package or repository reference
- Respect packaging system conventions for license placement

Example from Debian packaging:
- License file: `/usr/share/doc/r2ghidra/copyright`
- Source reference in package control file

Sources: [COPYING:1-166]()

---

## Modification Requirements

### Source Code Modifications

When modifying r2ghidra source files, [COPYING:47-61]() requires:

1. **Mark Changes**: Add comments indicating what changed and when
2. **Preserve Headers**: Maintain existing copyright headers
3. **Add Your Copyright**: You may add your copyright for substantial contributions
4. **Document New Features**: Update documentation to reflect changes

**Example Modification Header:**

```cpp
// Original copyright preserved from R2Architecture.cpp
// Modified 2024 by Your Name <your@email.com>
// Changes: Added support for new architecture XYZ
```

### Contribution Requirements

If contributing modifications back to the r2ghidra project:

- Contributions are accepted under LGPLv3
- You retain copyright but grant LGPLv3 license
- Maintainers may require Developer Certificate of Origin (DCO)
- Follow project contribution guidelines in repository

### Forking and Derivative Projects

If creating a fork or derivative:

**Permitted:**
- Create public fork under LGPLv3
- Modify extensively for different purposes
- Distribute modified versions

**Required:**
- License fork under LGPLv3 or compatible
- Clearly identify as modified version
- Provide complete source code
- Cannot use "r2ghidra" name for incompatible forks (trademark considerations)

---

## Compliance Checklist

### For Users of Unmodified r2ghidra

- [ ] Using r2ghidra through radare2 plugin system (dynamic linking)
- [ ] No modifications to r2ghidra source code
- [ ] Copyright notices included in application documentation (if redistributing)
- [ ] License file provided with any r2ghidra distribution

### For Developers Modifying r2ghidra

- [ ] All modifications documented in source code
- [ ] Modified source code released under LGPLv3
- [ ] Complete source code provided with binary distributions
- [ ] [COPYING]() file included in all distributions
- [ ] Changes do not add incompatible license requirements
- [ ] Installation/build instructions provided

### For Static Linking Scenarios

- [ ] Object files provided for relinking, OR
- [ ] Shared library mechanism used instead
- [ ] Installation Information provided (if applicable)
- [ ] Minimal Corresponding Source available
- [ ] Full license text included with distribution

### For Commercial Distributions

- [ ] Dynamic linking method used (recommended)
- [ ] Copyright notices in product documentation
- [ ] License file accessible to users
- [ ] No additional restrictions imposed on r2ghidra
- [ ] Source code available (for r2ghidra modifications only)

---

## Frequently Asked Questions

### Can I use r2ghidra in closed-source commercial software?

**Yes.** When using r2ghidra via dynamic linking (the standard plugin model), your application can remain closed-source. You only need to:
- Include copyright notices
- Provide the r2ghidra license file
- Allow users to update the r2ghidra library independently

### Do I need to open-source my radare2 scripts that use r2ghidra?

**No.** Scripts and automation that call r2ghidra functionality are considered "Applications" under [COPYING:22-25](), not derivative works. They can remain proprietary.

### What if I modify r2ghidra for internal use only?

If modifications are **never distributed** outside your organization, you are not required to share the source code. However, if you deploy modified r2ghidra to customers or partners, source disclosure is required.

### Can I sell products that include r2ghidra?

**Yes.** LGPLv3 does not restrict commercial use or commercial distribution. You can sell products that include r2ghidra as long as you comply with the license terms (include license file, allow library replacement, etc.).

### How do I provide "Installation Information"?

For [COPYING:116-126](), Installation Information means:
- Build instructions for relinking the application with modified r2ghidra
- Toolchain and compiler information
- Any special procedures needed to install a modified r2ghidra library

If using dynamic linking, this typically means documenting the library search path and plugin installation directory.

### Are Ghidra's Sleigh specifications covered by LGPLv3?

Sleigh specifications (`.sla`, `.pspec`, `.cspec` files) from ghidra-native are covered by Apache License 2.0, not LGPLv3. These files can be used and distributed under Apache 2.0 terms.

---

## Legal Disclaimer

This document provides a technical explanation of r2ghidra's licensing and is not legal advice. For legal questions about license compliance, consult with a qualified attorney. The official license terms are contained in [COPYING:1-166](), and in case of any discrepancy between this documentation and the license file, the license file takes precedence.

For licensing questions specific to your use case, you may contact the r2ghidra maintainers at https://github.com/radareorg/r2ghidra.

Sources: [COPYING:1-166]()