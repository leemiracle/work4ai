<!-- source: DeepWiki mcp.deepwiki.com · repo encounter/objdiff · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [objdiff-core/README.md](objdiff-core/README.md)

</details>



objdiff is a local diffing tool designed specifically for decompilation projects. It enables developers to compare relocatable object files (.o) to validate decompilation accuracy by showing differences between target ("expected") and base ("actual") objects. The tool is inspired by [decomp.me](https://decomp.me) and [asm-differ](https://github.com/simonlindholm/asm-differ) but offers expanded functionality as a standalone application that can work across entire projects.

For detailed development and build instructions, see [Development and Build Process](#1.2).

## System Purpose

objdiff helps decompilation projects by:

1. Comparing entire object files - both functions (code) and data
2. Supporting automated builds and rebuilds on source changes
3. Providing immediate visual feedback on match accuracy
4. Organizing and tracking progress across multiple object files within a project
5. Offering multiple interfaces (GUI, CLI, and web) to suit different workflows

## Architecture Overview

objdiff is structured as a Rust workspace with a core library and multiple interface implementations:

```mermaid
graph TD
    subgraph "Core Library"
        ObjdiffCore["objdiff-core"]
        CoreParsing["Object Parsing"]
        CoreDiff["Diff Engine"]
        CoreArch["Architecture Modules"]
        CoreConfig["Configuration"]
        
        ObjdiffCore --> CoreParsing
        ObjdiffCore --> CoreDiff
        ObjdiffCore --> CoreArch
        ObjdiffCore --> CoreConfig
        
        CoreArch --> MIPS["MIPS"]
        CoreArch --> ARM["ARM"]
        CoreArch --> X86["x86"]
        CoreArch --> PPC["PowerPC"]
        CoreArch --> SH["SuperH"]
        CoreArch --> ARM64["ARM64"]
    end
    
    subgraph "User Interfaces"
        CLI["objdiff-cli"]
        GUI["objdiff-gui"]
        WASM["objdiff-wasm"]
    end
    
    CLI --> ObjdiffCore
    GUI --> ObjdiffCore
    WASM --> ObjdiffCore
    
    subgraph "Project Files"
        ProjConfig["objdiff.json"]
        SourceFiles["Source Code"]
        ObjFiles["Object Files"]
    end
    
    ProjConfig --> CoreConfig
    SourceFiles --> CLI
    SourceFiles --> GUI
    ObjFiles --> CoreParsing
```

Sources: [Cargo.toml:1-23](), [README.md:6-25](), [objdiff-core/README.md:1-17]()

## Key Features

objdiff offers a comprehensive set of features for decompilation projects:

| Feature | Description |
|---------|-------------|
| Object Comparison | Compares entire object files, both functions and data |
| Symbol Demangling | Built-in demangling for C++ (CodeWarrior, Itanium & MSVC) |
| Auto Rebuild | Automatically rebuilds objects when source files change |
| Project Integration | Configurable via JSON configuration file |
| Search & Filter | Quickly search through objects and functions |
| Visual Highlighting | Click to highlight all instances of values and registers |
| Multiple Interfaces | GUI, CLI, and Web interfaces for different workflows |

Sources: [README.md:8-16]()

## Supported Architectures

objdiff supports multiple CPU architectures commonly found in decompilation projects:

```mermaid
graph LR
    objdiff["objdiff"] --> MIPS["MIPS<br>(N64, PS1, PS2, PSP)"]
    objdiff --> ARM["ARM<br>(GBA, DS, 3DS)"]
    objdiff --> ARM64["ARM64<br>(Switch)"]
    objdiff --> PPC["PowerPC<br>(GameCube, Wii)"]
    objdiff --> SH["SuperH<br>(Saturn, Dreamcast)"]
    objdiff --> X86["x86<br>(COFF only)"]
```

Sources: [README.md:17-25](), [objdiff-core/README.md:11-16]()

## System Components

The objdiff system consists of the following main components:

1. **objdiff-core**: The central library implementing object parsing, diffing, and architecture support.
2. **objdiff-cli**: Command-line interface for integrating into scripts and CI/CD pipelines.
3. **objdiff-gui**: Graphical interface for interactive diffing and project navigation.
4. **objdiff-wasm**: WebAssembly module enabling web-based usage.

```mermaid
flowchart TD
    subgraph "Object Diffing Process"
        Start["Start Diff"] --> LoadObjects["Load Object Files"]
        LoadObjects --> ParseObjs["Parse Objects"]
        ParseObjs --> DetectArch["Detect Architecture"]
        DetectArch --> DisasmCode["Disassemble Code"]
        DisasmCode --> CompareSymbols["Compare Symbols"]
        CompareSymbols --> ShowResults["Display Results"]
    end
    
    subgraph "Building Process"
        WatchFiles["Watch Source Files"] --> DetectChange["Detect Changes"]
        DetectChange --> RunBuild["Run Build Command"]
        RunBuild --> LoadObjects
    end
    
    subgraph "Configuration"
        ReadConfig["Read objdiff.json"] --> GetBuildConfig["Get Build Settings"]
        ReadConfig --> GetPaths["Get Object Paths"]
        ReadConfig --> GetWatchPatt["Get Watch Patterns"]
        GetBuildConfig --> RunBuild
        GetPaths --> LoadObjects
        GetWatchPatt --> WatchFiles
    end
```

Sources: [README.md:52-71](), [Cargo.toml:1-9]()

## Project Structure

The objdiff project is organized as a Rust workspace containing multiple crates:

```mermaid
classDiagram
    class Workspace {
        objdiff-core
        objdiff-cli
        objdiff-gui
        objdiff-wasm
    }
    
    class ObjdiffCore {
        +parser module
        +diff module
        +architecture modules
        +config module
    }
    
    class ObjdiffCLI {
        +diff command
        +report command
        +watch mode
    }
    
    class ObjdiffGUI {
        +function diff view
        +symbol list view
        +data diff view
        +configuration UI
    }
    
    class ObjdiffWASM {
        +JavaScript API
        +web bindings
    }
    
    Workspace *-- ObjdiffCore
    Workspace *-- ObjdiffCLI
    Workspace *-- ObjdiffGUI
    Workspace *-- ObjdiffWASM
    
    ObjdiffCore <-- ObjdiffCLI
    ObjdiffCore <-- ObjdiffGUI
    ObjdiffCore <-- ObjdiffWASM
```

Sources: [Cargo.toml:1-9](), [.github/workflows/build.yaml:97-268]()

## Build and Release Process

objdiff uses GitHub Actions for CI/CD, building across multiple platforms including:

- Linux (x86_64, i686, aarch64)
- Windows (x86_64, i686, aarch64)
- macOS (x86_64, aarch64)

The project builds three main components:
1. The CLI tool (`objdiff-cli`)
2. The GUI application (`objdiff`)
3. The WebAssembly module (`objdiff-wasm`)

This ensures that objdiff is available on all major platforms and in multiple forms to suit various usage scenarios.

Sources: [.github/workflows/build.yaml:97-268]()

## Configuration System

Projects can use an `objdiff.json` configuration file to automate the diffing process. The configuration specifies:

- Build system settings (make, ninja, etc.)
- Objects to compare
- File watch patterns
- Project-specific metadata

```mermaid
graph TD
    ConfigFile["objdiff.json"] --> |"Defines"| BuildSettings["Build Settings<br>custom_make, custom_args"]
    ConfigFile --> |"Defines"| BuildFlags["Build Flags<br>build_target, build_base"]
    ConfigFile --> |"Defines"| WatchPatterns["Watch Patterns<br>*.c, *.h, etc."]
    ConfigFile --> |"Defines"| Units["Comparison Units<br>target_path, base_path"]
    
    BuildSettings --> BuildCmd["Build Command"]
    BuildFlags --> BuildCmd
    WatchPatterns --> FileWatcher["File Watcher"]
    Units --> ObjectList["Object List in UI"]
    
    BuildCmd --> |"Builds"| ObjectFiles["Object Files"]
    FileWatcher --> |"Triggers"| BuildCmd
    ObjectFiles --> |"Analyzed by"| DiffEngine["Diff Engine"]
    DiffEngine --> |"Creates"| Results["Diff Results"]
    Results --> |"Displayed in"| UI["User Interface"]
    ObjectList --> |"Selects"| BuildCmd
```

Sources: [README.md:74-158]()

## Using objdiff

objdiff operates by comparing two relocatable object files:

1. A **target object** (expected output) usually generated from assembly
2. A **base object** (actual output) compiled from your source code

The tool helps verify that the decompiled source code, when compiled, produces an object file that matches the original binary. This validation is critical for ensuring the accuracy of decompilation efforts.

Sources: [README.md:52-71]()

---

