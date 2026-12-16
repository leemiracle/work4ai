<!-- source: DeepWiki mcp.deepwiki.com · repo solemnwarning/rehex · page 5 Developer Guide · fetched 2026-11-16 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/mac-ci.yml](.github/workflows/mac-ci.yml)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [Makefile.osx](Makefile.osx)
- [Makefile.win](Makefile.win)
- [include/gcc-win-include/wingdi.h](include/gcc-win-include/wingdi.h)
- [msvc/all-tests/all-tests.vcxproj](msvc/all-tests/all-tests.vcxproj)
- [msvc/all-tests/all-tests.vcxproj.filters](msvc/all-tests/all-tests.vcxproj.filters)
- [msvc/rehex.vcxproj](msvc/rehex.vcxproj)
- [msvc/rehex.vcxproj.filters](msvc/rehex.vcxproj.filters)
- [msvc/resources/resources.vcxproj.filters](msvc/resources/resources.vcxproj.filters)
- [res/SOURCES.md](res/SOURCES.md)
- [tools/mac-build-dependencies.sh](tools/mac-build-dependencies.sh)

</details>



This guide provides essential information for developers interested in contributing to REHex (Reverse Engineer's Hex Editor). It covers the build process, development environment setup, project structure, and testing procedures across different platforms.

For user-oriented documentation, see the [Overview](#1).

## Development Environment Setup

### Prerequisites

To build REHex from source, you'll need the following dependencies:

- C++ compiler with C++11/C++20 support (depending on Botan version)
- wxWidgets 3.x (built with support for base, core, aui, propgrid, adv, and net)
- Botan 2.x or 3.x (cryptographic library) 
- Capstone (disassembly framework)
- Jansson (JSON library)
- Lua 5.3 or compatible
- GNU Libunistring
- pkg-config (for dependency detection)

Additionally, platform-specific tools may be required:

- Windows: Visual Studio or MinGW
- macOS: Xcode command line tools
- Linux: GTK development libraries

Sources: [Makefile:73-85](), [tools/mac-build-dependencies.sh:17-63]()

### Build System Overview

```mermaid
graph TD
    subgraph "Build Process"
        A["Configuration Detection"]
        B["Dependency Resolution"]
        C["Resource Generation"]
        D["Compilation"]
        E["Linking"]
        F["Testing"]
        G["Installation"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G

    subgraph "Build Configurations"
        Debug["Debug Build"]
        Release["Release Build"]
        Profile["Profile Build"]
    end

    D --> Debug
    D --> Release
    D --> Profile
```

Sources: [Makefile:73-125]()

## Building REHex

REHex uses a GNU Make-based build system with platform-specific extensions for Windows and macOS.

### Building on Linux/Unix

```bash
# Default release build
make -j$(nproc)

# Debug build
make BUILD_TYPE=debug -j$(nproc)

# Run tests
make check

# Install
make install
```

Sources: [Makefile:165-182]()

### Building on Windows

#### Using Visual Studio

1. Open the solution file `msvc/rehex.sln` in Visual Studio
2. Select the desired configuration (Debug/Release)
3. Build the solution

#### Using MinGW

```bash
# Build with MinGW
make -f Makefile.win -j$(nproc)

# Create a distribution package
make -f Makefile.win windist
```

Sources: [Makefile.win:1-62](), [msvc/rehex.vcxproj:1-411]()

### Building on macOS

```bash
# Set up dependencies
source tools/mac-build-dependencies.sh

# Build the application bundle
make -f Makefile.osx -j$(sysctl -n hw.logicalcpu)

# Create a DMG file
make -f Makefile.osx REHex.dmg
```

Sources: [Makefile.osx:1-114](), [tools/mac-build-dependencies.sh:1-50](), [.github/workflows/mac-ci.yml:1-46]()

## Project Structure

```mermaid
graph LR
    subgraph "Repository Components"
        Source["src/ - Source Code"]
        Include["include/ - Headers"]
        Resources["res/ - Resources"]
        Tests["tests/ - Test Suite"]
        Tools["tools/ - Build Tools"]
        Plugins["plugins/ - Plugin Modules"]
        WxLua["wxLua/ - Lua Bindings"]
    end

    subgraph "Build Outputs"
        Application["rehex - Main Application"]
        TestExe["all-tests - Test Suite"]
        PluginLibs["Plugin Libraries"]
    end

    Source --> Application
    Include --> Application
    Resources --> Application
    WxLua --> Application
    Source --> TestExe
    Tests --> TestExe
    Plugins --> PluginLibs
```

Sources: [Makefile:337-452](), [Makefile:453-615]()

### Key Components

```mermaid
classDiagram
    class Document {
        +Buffer buffer
        +Read/write operations
        +Metadata management
        +Undo/redo functionality
    }
    
    class Buffer {
        +Data storage
        +File I/O
        +Memory management
    }
    
    class DocumentCtrl {
        +UI representation
        +Rendering
        +User interaction
    }
    
    class MainWindow {
        +Application window
        +Menu handling
        +Tab management
    }
    
    class ToolPanel {
        +Tool functionality
        +UI elements
    }
    
    class PluginSystem {
        +Plugin loading
        +Lua integration
    }
    
    Document --> Buffer
    DocumentCtrl --> Document
    MainWindow --> DocumentCtrl
    MainWindow --> ToolPanel
    MainWindow --> PluginSystem
```

Sources: [Makefile:337-452]()

## Resource Generation

REHex embeds various resources (images, text files) into the binary. The build system handles this automatically using the `embed` tool.

```mermaid
graph TD
    subgraph "Resource Generation Process"
        PNGFiles["PNG Files (.png)"]
        GIFFiles["GIF Files (.gif)"]
        TextFiles["Text Files (.txt, .lua)"]
        EmbedTool["embed Tool"]
        CSource["C Source Files (.c)"]
        HeaderFiles["Header Files (.h)"]
        ApplicationBuild["Application Build"]
    end

    PNGFiles --> EmbedTool
    GIFFiles --> EmbedTool
    TextFiles --> EmbedTool
    EmbedTool --> CSource
    EmbedTool --> HeaderFiles
    CSource --> ApplicationBuild
    HeaderFiles --> ApplicationBuild
```

Sources: [Makefile:641-671](), [Makefile:617-621]()

## Testing

REHex uses Google Test for unit testing. The test suite is built as a separate executable.

```bash
# Build and run tests
make check
```

The test suite covers many components including:

- Buffer operations
- Document functionality
- UI components
- Data structures
- Plugins

Sources: [Makefile:174-181](), [Makefile:458-611]()

## Lua Integration

REHex uses wxLua to provide Lua scripting capabilities. The build system generates bindings automatically.

```mermaid
graph TD
    subgraph "Lua Integration"
        LuaBindingsDef["Binding Definitions (.i, .lua)"]
        wxLuaBindings["wxLua Binding Generator"]
        BindingsCPP["Generated C++ Bindings"]
        PluginLoader["LuaPluginLoader"]
        REHexAPI["REHex Lua API"]
    end

    LuaBindingsDef --> wxLuaBindings
    wxLuaBindings --> BindingsCPP
    BindingsCPP --> PluginLoader
    PluginLoader --> REHexAPI
```

Sources: [Makefile:653-660](), [Makefile:662-664]()

## Platform Compatibility

REHex supports multiple platforms with platform-specific adaptations:

### Linux/Unix
- Standard build process
- Native GTK integration

### Windows
- Visual Studio project files for MSVC
- MinGW support via Makefile.win
- Special considerations for resource compilation

### macOS
- Native application bundle generation
- Special handling for universal binary (arm64/x86_64)
- DMG creation script

Sources: [Makefile:127-135](), [Makefile.win:1-62](), [Makefile.osx:1-114](), [tools/mac-build-dependencies.sh:61-63]()

## Contributing Guidelines

When contributing to REHex:

1. Ensure your code compiles on all supported platforms
2. Write tests for new functionality
3. Update documentation as needed
4. Format code consistently with the existing style
5. Follow the GitHub pull request workflow

### Debugging and Profiling

REHex supports different build types to help with development:

- Debug builds (`BUILD_TYPE=debug`): Include debugging symbols
- Release builds (`BUILD_TYPE=release`): Optimized with `-O2`
- Profile builds (`BUILD_TYPE=profile`): Include profiling information

Sources: [Makefile:101-121]()

## Dependencies Management

Dependencies are handled differently across platforms:

- Linux: pkg-config for detection, system packages
- Windows: Bundled with source or via Visual Studio property sheets
- macOS: Script-based dependency building (`mac-build-dependencies.sh`)

The macOS dependency script builds universal binaries supporting both Intel and Apple Silicon architectures.

Sources: [tools/mac-build-dependencies.sh:1-1033](), [.github/workflows/mac-ci.yml:22-29]()

---

