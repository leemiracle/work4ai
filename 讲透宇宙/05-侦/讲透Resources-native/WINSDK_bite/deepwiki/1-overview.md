<!-- source: DeepWiki mcp.deepwiki.com · repo WINSDK/bite · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [assets/split_source.png](assets/split_source.png)
- [src/main.rs](src/main.rs)

</details>



BiTE is a platform-agnostic executable analysis tool designed for inspecting binary files and their associated debug information. It provides a comprehensive environment for disassembling, analyzing, and exploring executables across multiple architectures and binary formats.

For specific information about building and testing the tool, see [Building and Testing](#5.1). For configuration options, see [Configuration System](#5.2).

## Purpose and Scope

BiTE serves as a modern binary analysis solution with the following core capabilities:

- Disassembly of binary executables for multiple architectures
- Interactive exploration of assembly code, function listings, and source code
- Integration with debug information to provide context and symbol resolution
- Support for various binary formats (ELF, PE, Mach-O)
- Terminal-based command interface for advanced analysis operations

Sources: [README.md:17-19](), [src/main.rs:12-21](), [Cargo.toml:1-13]()

## System Architecture

BiTE follows a modular architecture pattern, organized into multiple workspaces and crates with specific responsibilities. At its core, the application consists of a GUI frontend powered by wgpu and winit, a binary processing backend with support for multiple architecture decoders, and a command system for interactive analysis.

### High-Level Component Diagram

```mermaid
graph TD
    Main["Main Application"]
    UI["UI System"]
    BinaryProc["Binary Processing"]
    CmdSys["Command System"]
    Visual["GUI Visualization"]
    
    Processor["Processor"]
    DebugVault["Debug Information"]
    Decoder["Instruction Decoders"]
    BinFormat["Binary Format Parsers"]
    
    Terminal["Terminal Interface"]
    ExprParser["Expression Parser"]
    
    Panels["Panel System"]
    InfiniteScroll["Infinite Scrolling"]
    Tokenizing["Tokenization"]

    Main --> UI
    UI --> BinaryProc
    UI --> CmdSys
    UI --> Visual
    
    BinaryProc --> Processor
    Processor --> DebugVault
    Processor --> Decoder
    Processor --> BinFormat
    
    CmdSys --> Terminal
    CmdSys --> ExprParser
    
    Visual --> Panels
    Visual --> InfiniteScroll
    Visual --> Tokenizing
```

Sources: [src/main.rs:12-21](), [Cargo.toml:21-39]()

### Workspace Structure

BiTE is organized into multiple crates each with a specific responsibility:

| Crate | Purpose |
|-------|---------|
| `bite` | Main application entry point |
| `gui` | User interface system using wgpu and winit |
| `commands` | Terminal command processing |
| `tokenizing` | Converting binary data to displayable tokens |
| `decoder` | Generic architecture decoder interfaces |
| `decoder-*` | Architecture-specific decoders (x86_64, arm, riscv, mips) |
| `debugvault` | Debug information processing (PDB, DWARF) |
| `processor` | Binary analysis and block generation |
| `processor_shared` | Shared data structures for processing |
| `infinite_scroll` | UI component for scrolling through large data |
| `binformat` | Binary format parsing (ELF, PE, Mach-O) |
| `config` | Application configuration management |

Sources: [Cargo.toml:21-39](), [Cargo.toml:41-52]()

## Binary Analysis Pipeline

The analysis process begins when a binary file is loaded into BiTE. The system detects the binary format, extracts sections and debug information, identifies the architecture, and then processes the code sections using the appropriate decoder.

```mermaid
flowchart LR
    subgraph "Input"
        BinaryFile["Binary File"]
    end
    
    subgraph "Format Detection"
        Parser["Object File Parser"]
        Formats["Format Detection"]
        Parser --> Formats
        Formats -->|ELF| ELFParse["ELF Parser"]
        Formats -->|PE| PEParse["PE Parser"]
        Formats -->|Mach-O| MachOParse["Mach-O Parser"]
    end
    
    subgraph "Information Extraction"
        SectionExtract["Section Extraction"]
        DebugExtract["Debug Info Extraction"]
        ArchDetect["Architecture Detection"]
    end
    
    subgraph "Architecture Processing"
        ArchDetect -->|x86_64| X64Dec["x86_64 Decoder"]
        ArchDetect -->|ARM| ARMDec["ARM Decoder"]
        ArchDetect -->|RISC-V| RISCVDec["RISC-V Decoder"]
        ArchDetect -->|MIPS| MIPSDec["MIPS Decoder"]
    end
    
    subgraph "Block Processing"
        Instructions["Instruction Map"]
        Boundaries["Block Boundaries"]
        BlockBuild["Block Building"]
        Symbols["Symbol Index"]
        
        Instructions --> BlockBuild
        Boundaries --> BlockBuild
        Symbols --> BlockBuild
    end
    
    subgraph "Display"
        Blocks["Blocks"]
        TokenizingProcess["Tokenization"]
        GUI["GUI Display"]
        
        Blocks --> TokenizingProcess
        TokenizingProcess --> GUI
    end
    
    BinaryFile --> Parser
    Formats --> SectionExtract
    Formats --> DebugExtract
    Formats --> ArchDetect
    DebugExtract --> Symbols
    X64Dec --> Instructions
    ARMDec --> Instructions
    RISCVDec --> Instructions
    MIPSDec --> Instructions
    SectionExtract --> Boundaries
    BlockBuild --> Blocks
```

Sources: [README.md:38-66]()

## User Interface System

The GUI is built using wgpu for rendering and winit for windowing. It employs a panel-based interface using the egui library, allowing users to view disassembly, source code, function listings, and interact with the terminal simultaneously.

```mermaid
graph TD
    subgraph "UI Layer"
        UIMain["UI Main Class"]
        PlatformInteg["Platform Integration"]
        PanelManager["Panels Manager"]
        EventQueue["UI Event Queue"]
    end
    
    subgraph "Panels"
        TileTree["Tile Tree"]
        DisasmPanel["Disassembly Panel"]
        FuncPanel["Functions Panel"]
        SrcPanel["Source Code Panel"]
        TermPanel["Terminal Panel"]
    end
    
    subgraph "Rendering"
        WgpuBackend["WGPU Backend"]
        EguiRender["Egui Rendering"]
        InfScroll["Infinite Scroll"]
        TokenRender["Token Rendering"]
    end
    
    subgraph "Command Processing"
        CmdProc["Command Processor"]
        ExpressionParser["Expression Parser"]
    end
    
    UIMain --> PlatformInteg
    UIMain --> PanelManager
    UIMain --> EventQueue
    
    PanelManager --> TileTree
    TileTree --> DisasmPanel
    TileTree --> FuncPanel
    TileTree --> SrcPanel
    TileTree --> TermPanel
    
    PlatformInteg --> WgpuBackend
    PlatformInteg --> EguiRender
    
    DisasmPanel --> InfScroll
    InfScroll --> TokenRender
    
    TermPanel --> CmdProc
    CmdProc --> ExpressionParser
    CmdProc --> EventQueue
```

Sources: [Cargo.toml:41-42]()

## Supported Features

BiTE currently supports:

### Binary Formats
- ELF (Linux, BSD, etc.)
- PE (Windows)
- Mach-O (macOS)

### Architectures
- x86-64
- AArch64/ARMv7
- RISC-V (64-bit and 32-bit)
- MIPS

### Debug Information Formats
- DWARF
- PDB (Program Database)

### Interaction Methods
- Assembly listing exploration
- Interactive terminal
- Function navigation
- Source code integration (when debug info is available)
- Hex binary viewing

Sources: [README.md:38-66]()

## Application Flow

The application starts in `main.rs`, where it initializes the UI system and begins processing the binary file specified by command-line arguments. The UI system handles rendering the interface, while the binary processing is offloaded to a background task to avoid blocking the UI.

```mermaid
sequenceDiagram
    participant Main as "Main"
    participant UI as "UI System"
    participant Processor as "Binary Processor"
    participant Decoder as "Instruction Decoder"
    participant GUI as "GUI Renderer"
    participant Commands as "Command System"
    
    Main->>UI: Initialize
    UI->>Processor: Offload binary processing
    Processor->>Processor: Detect binary format
    Processor->>Processor: Extract sections
    Processor->>Processor: Parse debug info
    Processor->>Decoder: Decode instructions
    Processor->>UI: Return processed data
    
    UI->>GUI: Initialize panels
    UI->>Commands: Initialize terminal
    
    loop UI Loop
        GUI->>GUI: Render panels
        Commands->>Commands: Process user input
        Commands->>UI: Send commands
        UI->>Processor: Execute commands
        Processor->>UI: Return results
        UI->>GUI: Update display
    end
```

Sources: [src/main.rs:12-21]()

## Extension Points

BiTE's modular architecture allows for extensibility in several key areas:

1. **Architecture Support**: New architecture decoders can be added by implementing the decoder traits
2. **Binary Formats**: Additional binary format parsers can be integrated into the binformat module
3. **GUI Panels**: New panel types can be added to provide different views of the binary data
4. **Commands**: The command system can be extended with new commands for additional analysis capabilities

Sources: [Cargo.toml:21-39](), [README.md:38-66]()

## Development Status

BiTE is in active development with many features already implemented and others planned for future releases. The project aims to provide a comprehensive suite of binary analysis capabilities while maintaining a user-friendly interface.

For more details on specific components, refer to the corresponding wiki pages:
- [Binary Analysis Core](#2) for information on the core analysis system
- [Instruction Decoders](#3) for details on architecture-specific decoders
- [GUI System](#4) for information on the user interface

Sources: [README.md:38-66]()

---

