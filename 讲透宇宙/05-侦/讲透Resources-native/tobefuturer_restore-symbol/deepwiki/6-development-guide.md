<!-- source: DeepWiki mcp.deepwiki.com · repo tobefuturer/restore-symbol · page 6 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [makefile](makefile)
- [source/restore-symbol.pch](source/restore-symbol.pch)

</details>



This document provides essential information for developers contributing to the restore-symbol project. It covers the development environment setup, build system architecture, and project configuration details needed to effectively work on the codebase.

For information about using the restore-symbol tool as an end user, see [Getting Started](#2). For detailed technical documentation of the core systems, see [Core Symbol Restoration Engine](#3) and [Symbol Processing System](#4).

## Development Environment Requirements

The restore-symbol project requires a macOS development environment with the following components:

| Component | Purpose | Requirements |
|-----------|---------|-------------|
| Xcode | Primary build system and IDE | Xcode command line tools |
| Git | Source control and submodule management | Git 2.0+ with submodule support |
| Make | Build orchestration | GNU Make or compatible |
| Foundation Framework | Core runtime dependencies | macOS SDK |

The project uses a hybrid build approach combining make-based orchestration with Xcode's `xcodebuild` for compilation.

Sources: [makefile:1-17]()

## Build System Overview

The build system architecture centers around a makefile that orchestrates Git submodule initialization, Xcode compilation, and cleanup operations.

### Build Process Flow

```mermaid
flowchart TD
    Start["make restore-symbol"] --> Clean["rm -rf TMP_FILE"]
    Clean --> SubmoduleInit["git submodule update --init --recursive"]
    SubmoduleInit --> XcodeBuild["xcodebuild -project restore-symbol.xcodeproj"]
    XcodeBuild --> BuildConfig["Target: restore-symbol<br/>Configuration: Release<br/>Jobs: 4"]
    BuildConfig --> OutputDir["CONFIGURATION_BUILD_DIR: pwd"]
    OutputDir --> Cleanup["rm -rf TMP_FILE"]
    Cleanup --> Binary["restore-symbol executable"]
    
    Binary --> CleanTarget["make clean"]
    CleanTarget --> FullCleanup["rm -rf restore-symbol + TMP_FILE"]
```

Sources: [makefile:6-11](), [makefile:14-15]()

### Temporary Files and Build Artifacts

The build system manages several categories of temporary files and artifacts:

```mermaid
graph TB
    subgraph "Build Artifacts (TMP_FILE)"
        LibA["libMachObjC.a<br/>Static library from class-dump"]
        DSYM["restore-symbol.dSYM/<br/>Debug symbols"]
        BuildDir["build/<br/>Intermediate build files"]
        ClassDumpBuild["class-dump/build/<br/>Submodule build artifacts"]
    end
    
    subgraph "Git Ignored Files"
        Binary["restore-symbol<br/>Final executable"]
        XcodeGen["Generated Xcode files<br/>*.xcuserstate, build/"]
        OSFiles["System files<br/>*.DS_Store, ._*"]
        DevFiles["Development files<br/>*.swp, __pycache__/"]
    end
    
    subgraph "Cleanup Operations"
        MakeClean["make clean<br/>Full cleanup"]
        BuildClean["Build-time cleanup<br/>After xcodebuild"]
    end
    
    LibA --> BuildClean
    DSYM --> BuildClean
    BuildDir --> BuildClean
    ClassDumpBuild --> BuildClean
    
    Binary --> MakeClean
    LibA --> MakeClean
    DSYM --> MakeClean
    BuildDir --> MakeClean
    ClassDumpBuild --> MakeClean
```

Sources: [makefile:4](), [.gitignore:1](), [.gitignore:27-45]()

## Git Submodule Integration

The project uses Git submodules to integrate the class-dump dependency, which provides Mach-O analysis capabilities essential for symbol restoration.

### Submodule Initialization Process

The build system automatically handles submodule initialization through the makefile:

```mermaid
sequenceDiagram
    participant Make as makefile
    participant Git as "git submodule"
    participant ClassDump as "class-dump submodule"
    participant Xcode as xcodebuild
    
    Make->>Git: update --init --recursive
    Git->>ClassDump: Initialize if not present
    Git->>ClassDump: Update to tracked commit
    ClassDump-->>Git: Submodule ready
    Git-->>Make: Submodules initialized
    Make->>Xcode: Begin build process
```

The `--init --recursive` flags ensure that:
- Submodules are initialized if not already present
- All nested submodules are also initialized
- The process is idempotent for subsequent builds

Sources: [makefile:9]()

## Xcode Project Configuration

### Build Targets and Configuration

The Xcode project uses a focused build configuration optimized for release distribution:

| Build Setting | Value | Purpose |
|---------------|-------|---------|
| Target | `restore-symbol` | Main executable target |
| Configuration | `Release` | Optimized for distribution |
| Jobs | `4` | Parallel compilation |
| Build Directory | `$(shell pwd)` | Output to project root |

Sources: [makefile:10]()

### Prefix Header Configuration

The project uses a prefix header to establish common imports and definitions across all compilation units:

```mermaid
graph TB
    PCH["restore-symbol.pch"] --> Foundation["Foundation/Foundation.h<br/>Core system frameworks"]
    PCH --> CDExt["CDExtensions.h<br/>class-dump integration"]
    PCH --> CmdDef["__cmd macro<br/>__PRETTY_FUNCTION__"]
    
    Foundation --> AllUnits["All .m/.mm files<br/>Automatic inclusion"]
    CDExt --> AllUnits
    CmdDef --> AllUnits
```

The prefix header serves three primary functions:
1. **System Framework Access**: Provides `Foundation.h` for basic Objective-C runtime features
2. **class-dump Integration**: Includes `CDExtensions.h` for Mach-O analysis capabilities  
3. **Debug Utilities**: Defines `__cmd` macro for consistent function name logging

Sources: [source/restore-symbol.pch:14-16]()

## Development Workflow

### Standard Development Cycle

For developers working on the restore-symbol project, the typical workflow follows this pattern:

```mermaid
flowchart LR
    Code["Edit source files"] --> Build["make restore-symbol"]
    Build --> Test["Test executable"]
    Test --> Debug{Debug needed?}
    Debug -->|Yes| Code
    Debug -->|No| Clean["make clean"]
    Clean --> Commit["git commit"]
```

### Important Development Considerations

**Submodule Management**: The class-dump integration requires careful handling of Git submodules. Developers should be aware that:
- The makefile automatically initializes submodules during build
- Manual submodule updates may be needed when tracking upstream changes
- Submodule state affects build reproducibility

**Build Artifact Management**: The build system generates several types of artifacts that are automatically cleaned:
- Static libraries (`libMachObjC.a`) from the class-dump submodule
- Debug symbols (`restore-symbol.dSYM/`) for debugging support
- Intermediate build files in the `build/` directory

**Xcode Integration**: While the primary build uses the makefile, the underlying Xcode project provides:
- IDE support for development and debugging
- Dependency management for the class-dump integration
- Release configuration optimization

Sources: [makefile:1-17](), [.gitignore:1-111](), [source/restore-symbol.pch:1-18]()

---

