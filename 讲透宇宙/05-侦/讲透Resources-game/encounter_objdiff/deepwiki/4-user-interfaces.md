<!-- source: DeepWiki mcp.deepwiki.com · repo encounter/objdiff · page 4 User Interfaces · fetched 2026-11-16 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [deny.toml](deny.toml)
- [objdiff-cli/Cargo.toml](objdiff-cli/Cargo.toml)
- [objdiff-cli/src/main.rs](objdiff-cli/src/main.rs)
- [objdiff-gui/Cargo.toml](objdiff-gui/Cargo.toml)
- [objdiff-wasm/Cargo.toml](objdiff-wasm/Cargo.toml)
- [objdiff-wasm/package-lock.json](objdiff-wasm/package-lock.json)
- [objdiff-wasm/package.json](objdiff-wasm/package.json)

</details>



This document provides an overview of the three user interfaces available in objdiff: the command-line interface (CLI), graphical user interface (GUI), and WebAssembly interface (WASM). For information about the core architecture that powers these interfaces, see [Core Architecture](#2).

## Interface Overview

objdiff provides three distinct interfaces, all powered by the same core library (`objdiff-core`), which allows users to interact with the diffing engine in different environments:

1. **CLI Interface** (`objdiff-cli`) - A terminal-based interface for command-line operations
2. **GUI Interface** (`objdiff-gui`) - A desktop application with a graphical interface 
3. **WASM Interface** (`objdiff-wasm`) - A WebAssembly module for browser-based integration

```mermaid
graph TD
    subgraph "Interface Layer"
        CLI["objdiff-cli"]
        GUI["objdiff-gui"]
        WASM["objdiff-wasm"]
    end
    
    subgraph "Core Library"
        Core["objdiff-core"]
        Diffing["Diff Engine"]
        Parsing["Object Parsing"]
        ArchModules["Architecture Modules"]
        
        Core --> Diffing
        Core --> Parsing
        Core --> ArchModules
    end
    
    CLI --> Core
    GUI --> Core
    WASM --> Core
    
    User1["Command Line Users"] -.-> CLI
    User2["Desktop App Users"] -.-> GUI
    User3["Web Users"] -.-> WASM
```

Sources: [Cargo.toml:1-23](), [objdiff-cli/Cargo.toml:1-32](), [objdiff-gui/Cargo.toml:1-86](), [objdiff-wasm/Cargo.toml:1-41]()

## CLI Interface

The command-line interface enables users to perform diffing operations directly from a terminal. It's implemented in the `objdiff-cli` package and provides commands for diffing object files and generating reports.

### Command Structure

The CLI interface has two main commands:

- `diff` - Performs a comparison between object files
- `report` - Generates formatted reports from diff results

```mermaid
flowchart LR
    Start["objdiff-cli"] --> Options["Global Options"]
    Start --> Commands["Commands"]
    
    Options --> ChangeDir["--chdir/-C: 
    Change working directory"]
    Options --> LogLevel["--log-level/-L:
    Set minimum log level"]
    Options --> Version["--version/-V:
    Print version info"]
    Options --> NoColor["--no-color:
    Disable colored output"]
    
    Commands --> Diff["diff"]
    Commands --> Report["report"]
    
    Diff --> DiffOptions["Diff command options"]
    Report --> ReportOptions["Report command options"]
```

The CLI supports several global options:

| Option | Short | Description |
|--------|-------|-------------|
| `--chdir` | `-C` | Change working directory |
| `--log-level` | `-L` | Set minimum log level (error, warn, info, debug, trace) |
| `--version` | `-V` | Print version information and exit |
| `--no-color` | - | Disable color output |

Sources: [objdiff-cli/src/main.rs:65-82](), [objdiff-cli/src/main.rs:85-90]()

### CLI Implementation

The CLI is built using the `argp` crate for argument parsing and uses the `tracing-subscriber` crate for logging. The main entry point initializes the environment, processes global options, and dispatches to the appropriate command implementation.

```mermaid
flowchart TB
    subgraph "objdiff-cli"
        Main["main()"] --> ArgParse["Parse Arguments"]
        ArgParse --> SetupLogging["Configure Logging"]
        SetupLogging --> CommandDispatch["Dispatch Command"]
        
        CommandDispatch --> Diff["cmd::diff::run()"]
        CommandDispatch --> Report["cmd::report::run()"]
        
        Diff --> DiffViews["TUI Views"]
        Report --> ReportOutput["Report Generation"]
    end
    
    Diff --> CoreDiff["objdiff-core Diff Engine"]
    Report --> CoreReport["objdiff-core Report System"]
```

The CLI interface uses a TUI (Text-based User Interface) powered by the `ratatui` and `crossterm` libraries to display interactive views for viewing diff results.

Sources: [objdiff-cli/src/main.rs:85-150](), [objdiff-cli/Cargo.toml:15-31]()

## GUI Interface

The graphical user interface provides a desktop application with interactive views for comparing object files. It's implemented in the `objdiff-gui` package using the egui/eframe framework.

### GUI Architecture

The GUI application is built with the `eframe` framework, which supports multiple rendering backends:

- WGPU (WebGPU) backend
- OpenGL (glow) backend

```mermaid
graph TD
    subgraph "objdiff-gui"
        App["Application State"]
        Views["UI Views"]
        Config["Configuration System"]
    end
    
    subgraph "Rendering"
        EFrame["eframe"]
        Egui["egui"]
        Backends["Rendering Backends"]
        
        EFrame --> Egui
        EFrame --> Backends
        Backends --> WGPU["WGPU Backend"]
        Backends --> Glow["OpenGL (glow) Backend"]
    end
    
    App --> Core["objdiff-core"]
    App --> Views
    App --> Config
    Views --> EFrame
```

Sources: [objdiff-gui/Cargo.toml:20-74]()

### Main GUI Components

The GUI provides several view modes and components:

1. **Function Diff View** - Compare assembly code between functions
2. **Symbol List View** - Browse and search for symbols in the object files
3. **Data Diff View** - Visualize differences in data sections
4. **Configuration UI** - Configure project settings and diff options

```mermaid
flowchart TD
    subgraph "GUI Components"
        MainWindow["Main Window"] --> NavBar["Navigation Bar"]
        MainWindow --> Workspace["Workspace Area"]
        MainWindow --> StatusBar["Status Bar"]
        
        NavBar --> SymbolList["Symbol List View"]
        NavBar --> ProjectExplorer["Project Explorer"]
        
        Workspace --> FunctionView["Function Diff View"]
        Workspace --> DataView["Data Diff View"]
        Workspace --> ConfigView["Configuration View"]
    end
    
    FunctionView --> CodeCompare["Code Comparison"]
    FunctionView --> AssemblyHighlighting["Assembly Syntax Highlighting"]
    
    DataView --> HexView["Hex View"]
    DataView --> BinaryDiff["Binary Difference Highlighting"]
    
    ConfigView --> ProjectSettings["Project Settings"]
    ConfigView --> DiffSettings["Diff Settings"]
    ConfigView --> ArchSettings["Architecture-specific Settings"]
```

Sources: [objdiff-gui/Cargo.toml:20-74]()

## WebAssembly Interface

The WebAssembly interface allows objdiff to be used in web browsers and JavaScript applications. It's implemented in the `objdiff-wasm` package and exposes the core functionality through a JavaScript API.

### WASM Architecture

The WASM interface is built using WebAssembly and the WIT (WebAssembly Interface Types) specification. It uses the `wit-bindgen` crate to generate JavaScript bindings.

```mermaid
flowchart TD
    subgraph "objdiff-wasm"
        WasmModule["WASM Module"]
        WitBindings["WIT Bindings"]
        JsInterop["JS Interop Layer"]
    end
    
    subgraph "JavaScript Environment"
        JsAPI["JavaScript API"]
        NPMPackage["NPM Package"]
    end
    
    WasmModule --> Core["objdiff-core"]
    WasmModule --> WitBindings
    WitBindings --> JsInterop
    JsInterop --> JsAPI
    JsAPI --> NPMPackage
    
    User["Web Application"] --> NPMPackage
```

Sources: [objdiff-wasm/Cargo.toml:15-41](), [objdiff-wasm/package.json:1-32]()

### Building and Distribution

The WASM interface is built using specific tools:

- Uses `cargo` with the `wasm32-wasip2` target to build the WebAssembly module
- Uses `jco transpile` (from @bytecodealliance/jco) to generate optimized JavaScript bindings
- Publishes to NPM with TypeScript type definitions

```mermaid
flowchart LR
    subgraph "Build Process"
        RustCode["Rust Code"]
        WasmBuild["Build WASM"]
        Transpile["JCO Transpile"]
        LibBuild["Build JS Library"]
        NPMPackage["NPM Package"]
        
        RustCode --> WasmBuild
        WasmBuild --> Transpile
        Transpile --> LibBuild
        LibBuild --> NPMPackage
    end
```

Sources: [objdiff-wasm/package.json:20-25]()

## Interface Comparison

The following table summarizes the key differences between the three interfaces:

| Feature | CLI (objdiff-cli) | GUI (objdiff-gui) | WASM (objdiff-wasm) |
|---------|------------------|-------------------|---------------------|
| **Primary Use Case** | Command-line automation | Interactive exploration | Web integration |
| **UI Framework** | ratatui/crossterm | egui/eframe | JavaScript/Browser |
| **Input Method** | Command arguments | File dialogs & UI | JavaScript API calls |
| **View Capabilities** | Text-based, limited interactivity | Rich interactive views | Host application dependent |
| **Platform Support** | All platforms with terminal | Desktop platforms | Web browsers |
| **Dependencies** | Minimal | GUI framework | Web runtime |

Sources: [objdiff-cli/Cargo.toml:15-31](), [objdiff-gui/Cargo.toml:26-74](), [objdiff-wasm/package.json:10-31]()

## Integration Between Interfaces

All three interfaces share the same core library, ensuring consistent diffing results across platforms. Project configurations are compatible between the CLI and GUI interfaces, allowing workflows to be shared between them.

```mermaid
graph TD
    subgraph "Shared Components"
        Core["objdiff-core"]
        ConfigFormat["Project Configuration Format"]
        DiffResults["Diff Result Format"]
    end
    
    subgraph "Interfaces"
        CLI["objdiff-cli"]
        GUI["objdiff-gui"]
        WASM["objdiff-wasm"]
    end
    
    Core --> CLI
    Core --> GUI
    Core --> WASM
    
    ConfigFormat --> CLI
    ConfigFormat --> GUI
    
    CLI --> DiffResults
    GUI --> DiffResults
    WASM --> DiffResults
```

Sources: [Cargo.toml:1-23](), [objdiff-cli/Cargo.toml:21](), [objdiff-gui/Cargo.toml:39](), [objdiff-wasm/Cargo.toml:28-31]()

---

