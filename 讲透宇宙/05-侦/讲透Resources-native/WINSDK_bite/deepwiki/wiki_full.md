# Page: Overview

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

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui/Cargo.toml](gui/Cargo.toml)
- [gui/src/lib.rs](gui/src/lib.rs)
- [gui/src/winit_backend.rs](gui/src/winit_backend.rs)
- [processor/Cargo.toml](processor/Cargo.toml)
- [processor/src/blocks.rs](processor/src/blocks.rs)
- [processor/src/lib.rs](processor/src/lib.rs)
- [processor_shared/src/lib.rs](processor_shared/src/lib.rs)
- [src/main.rs](src/main.rs)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the BiTE binary analysis tool's architecture, explaining how its core components interact to analyze binary files and present them in a user-friendly interface. It covers the high-level organization, communication pathways, key subsystems, and fundamental data structures.

For details on the codebase organization and workspace structure, see [Project Structure](#1.2). For specific information on individual subsystems, refer to [Binary Analysis Core](#2), [Instruction Decoders](#3), or [GUI System](#4).

## High-Level System Overview

BiTE is designed with clear separation between user interface, binary processing, and instruction decoding systems. The application follows a layered architecture where the GUI delegates binary analysis work to a dedicated processing subsystem, ensuring a responsive user experience even when analyzing large binaries.

### Main Component Architecture

```mermaid
graph TD
    Main["Main Application"] --> UI["UI System"]
    UI --> BinaryProcessing["Binary Processing"]
    UI --> CommandSystem["Command System"]
    UI --> Visualization["GUI Visualization"]
    
    BinaryProcessing --> Processor["Processor"]
    Processor --> DebugVault["Debug Information"]
    Processor --> Decoder["Instruction Decoders"]
    Processor --> BinFormat["Binary Format Parsers"]
    
    CommandSystem --> Terminal["Terminal Interface"]
    CommandSystem --> ExprParser["Expression Parser"]
    
    Visualization --> Panels["Panels"]
    Visualization --> InfiniteScroll["Infinite Scroll"]
    Visualization --> Tokenizing["Tokenization"]
    
    Decoder --> TokenStream["Token Stream"]
    Tokenizing --> TokenStream
    TokenStream --> Panels
```

Sources:
- [src/main.rs:12-21]()
- [gui/src/lib.rs:87-137]()
- [processor/src/lib.rs:129-174]()

The application flow begins in `main.rs`, which creates a new `UI` instance and initiates binary processing for files specified by command-line arguments. The UI system manages user interaction and visualization, while the `Processor` performs the actual binary analysis in a background thread, communicating results back to the UI through an event queue.

### Application Initialization Flow

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant UI as "gui::UI"
    participant Proc as "processor::Processor"
    participant EventLoop as "EventLoop"
    
    Main->>+UI: UI::new()
    UI-->>-Main: ui
    Main->>+UI: offload_binary_processing(path)
    UI->>+Proc: thread::spawn(Processor::parse)
    Proc-->>-UI: UIEvent::BinaryLoaded/Failed
    Main->>+UI: run()
    UI->>+EventLoop: event_loop.run()
    loop Event Loop
        EventLoop->>UI: handle events
        UI->>UI: handle_ui_events()
        UI->>UI: render
    end
```

Sources:
- [src/main.rs:12-21]()
- [gui/src/lib.rs:139-159]()
- [gui/src/lib.rs:211-268]()

## Binary Analysis Pipeline

The binary analysis process begins with loading and parsing a binary file. The system automatically detects file formats, extracts debug information, and uses architecture-specific decoders to analyze the binary content.

### Processing Pipeline

```mermaid
flowchart LR
    BinaryFile["Binary File"] --> Parser["Object::parse()"]
    Parser --> FormatParsers["Format Detection"]
    
    FormatParsers --> ELFParser["elf::ElfDebugInfo::parse()"]
    FormatParsers --> PEParser["pe::PeDebugInfo::parse()"]
    FormatParsers --> MachOParser["macho::MachoDebugInfo::parse()"]
    
    FormatParsers --> Sections["Section Extraction"]
    FormatParsers --> DebugInfo["Debug Info Extraction"]
    FormatParsers --> DetectArch["Architecture Detection"]
    
    DebugInfo --> Symbols["Symbol Index (Index::parse)"]
    
    DetectArch --> X64Decoder["x64::Decoder"]
    DetectArch --> ARMDecoder["armv7::Decoder"]
    DetectArch --> AArch64Decoder["aarch64::Decoder"]
    DetectArch --> RISCVDecoder["riscv::Decoder"]
    DetectArch --> MIPSDecoder["mips::Decoder"]
    
    Sections --> SectionMap["Sections Vec"]
    X64Decoder --> Instructions["instructions AddressMap"]
    ARMDecoder --> Instructions
    AArch64Decoder --> Instructions
    RISCVDecoder --> Instructions
    MIPSDecoder --> Instructions
    
    SectionMap --> BlockBoundaries["compute_block_boundaries()"]
    Instructions --> BlockParsing["parse_blocks()"]
    BlockBoundaries --> BlockParsing
    Symbols --> BlockParsing
    
    BlockParsing --> Blocks["Vec<Block>"]
    Blocks --> Tokenization["block.tokenize()"]
    Tokenization --> Display["GUI Display"]
```

Sources:
- [processor/src/lib.rs:176-428]()
- [processor/src/blocks.rs:191-290]()

The `Processor::parse` method is the entry point for binary analysis. It:

1. Opens and memory-maps the binary file
2. Uses the `object` crate to parse the binary format
3. Extracts sections, debug information, and symbols based on the binary format
4. Determines the architecture and selects the appropriate instruction decoder
5. Decodes instructions and tracks errors in address-mapped collections
6. Computes block boundaries for efficient display

## Data Structure Model

BiTE uses several key data structures to represent analyzed binaries and facilitate efficient rendering.

### Core Data Structures

```mermaid
classDiagram
    class Processor {
        +entrypoint: PhysAddr
        +path: PathBuf
        +index: Index
        +sections: Vec<Section>
        +segments: Vec<Segment>
        +errors: AddressMap<Error>
        +instructions: AddressMap<Instruction>
        +parse(path) -> Result<Self, Error>
        +parse_blocks(addr) -> Vec<Block>
    }
    
    class Section {
        +name: String
        +ident: &'static str
        +kind: SectionKind
        -bytes: &'static [u8]
        +start: PhysAddr
        +end: PhysAddr
    }
    
    class AddressMap~T~ {
        +mapping: Vec<Addressed<T>>
        +search(addr) -> Result<usize, usize>
    }
    
    class Addressed~T~ {
        +addr: usize
        +item: T
    }
    
    class Block {
        +addr: usize
        +content: BlockContent
        +len() -> usize
        +tokenize(stream) -> void
    }
    
    class BlockContent {
        <<enum>>
        +SectionStart{section}
        +SectionEnd{section}
        +Label{symbol}
        +Instruction{inst, bytes}
        +Error{err, bytes}
        +CString{bytes}
        +Got{size, symbol}
        +Pointer{value, symbol}
        +DataStructure{ident, fields}
        +Bytes{bytes}
    }
    
    class Instruction {
        <<union>>
        +x86: x86::Instruction
        +x64: x64::Instruction
        +riscv: riscv::Instruction
        +mips: mips::Instruction
        +armv7: armv7::Instruction
        +aarch64: aarch64::Instruction
    }
    
    Processor *-- "many" Section
    Processor *-- "many" AddressMap
    AddressMap *-- "many" Addressed
    Addressed -- Instruction: contains
    Processor -- Block: creates
    Block *-- BlockContent
```

Sources:
- [processor/src/lib.rs:34-42]()
- [processor/src/lib.rs:129-174]()
- [processor_shared/src/lib.rs:9-46]()
- [processor/src/blocks.rs:16-53]()

The key data structures include:

1. `Processor`: The central class that manages the analysis state
2. `Section`: Represents a section in the binary (code, data, etc.)
3. `AddressMap<T>`: Maps addresses to items for efficient lookup by address
4. `Block`: A unit of content to be displayed in the UI
5. `BlockContent`: The actual content of a block (instruction, label, etc.)
6. `Instruction`: A union type that can hold instructions for any supported architecture

## GUI System Architecture

BiTE's GUI system is built on cross-platform libraries to provide a consistent experience across operating systems. It uses Winit for window management, WGPU for graphics rendering, and Egui for UI widgets.

### GUI Component Hierarchy

```mermaid
graph TD
    UI["UI (gui::UI)"] --> Platform["Platform"]
    UI --> Panels["panes::Panels"]
    UI --> UiQueue["UiQueue"]
    
    Platform --> Unix["Unix::Arch"]
    Platform --> Windows["Windows::Arch"]
    Platform --> WinitBackend["winit_backend::Platform"]
    Platform --> WgpuBackend["wgpu_backend::Instance"]
    Platform --> EguiRender["wgpu_backend::egui::Pipeline"]
    
    Panels --> TileTree["Tile Tree"]
    Panels --> PanelTypes["Panel Types"]
    
    PanelTypes --> DisassemblyPane["Disassembly Listing"]
    PanelTypes --> FunctionsPane["Functions List"]
    PanelTypes --> SourceCodePane["Source Code"]
    PanelTypes --> TerminalPane["Terminal"]
    
    DisassemblyPane --> InfiniteScroll["infinite_scroll"]
    TerminalPane --> CommandProcessor["Command Processor"]
    
    InfiniteScroll --> ListingRenderer["Listing Renderer"]
    ListingRenderer --> TokenStream["Token Stream"]
    
    CommandProcessor --> ExpressionParser["Expression Parser"]
    CommandProcessor --> UIEvents["UI Events"]
    UIEvents --> UiQueue
```

Sources:
- [gui/src/lib.rs:87-137]()
- [gui/src/winit_backend.rs:18-96]()
- [gui/Cargo.toml:6-34]()

The UI system is centered around the `UI` struct, which manages:

1. Platform-specific components (Windows/Unix)
2. Window and event loop management through Winit
3. A panel system for organizing different views
4. Graphics rendering through WGPU
5. UI widgets through Egui
6. Event handling and communication through queues

The event loop is the heart of the UI system, handling window events, UI events, and rendering:

```rust
pub fn run(mut self) {
    // ...
    let _ = event_loop.run(move |mut event, target| {
        // pass the winit events to the platform integration
        self.platform.handle_event(self.window, &mut event);

        self.handle_ui_events();

        let events = self.platform.unprocessed_events();
        self.panels.handle_events(events);

        let cmds = self.panels.terminal().take_commands().to_vec();
        if !self.process_commands(&cmds) {
            target.exit();
        }

        // Event handling and rendering
    });
}
```

## Instruction Decoding System

BiTE supports multiple processor architectures through a unified decoder interface. Each architecture implements the `Decodable` trait with its own instruction representation.

### Decoder Architecture

```mermaid
classDiagram
    class Decodable {
        <<trait>>
        +type Instruction: Decoded
        +decode(reader: &mut Reader) -> Result<Self::Instruction, Error>
        +max_width() -> usize
    }
    
    class Decoded {
        <<trait>>
        +width() -> usize
        +tokenize(symbols: &Index) -> Vec<Token>
        +update_rel_addrs(addr: usize, prev_inst: Option<&Self>)
    }
    
    class Reader {
        -start: *const u8
        -position: *const u8
        -end: *const u8
        +next() -> Option<u8>
        +mark()
        +offset() -> usize
    }
    
    class x86_64_Decoder {
        +decode(reader: &mut Reader) -> Result<Instruction, Error>
    }
    
    class ARM_Decoder {
        +decode(reader: &mut Reader) -> Result<Instruction, Error>
    }
    
    class RISCV_Decoder {
        +decode(reader: &mut Reader) -> Result<Instruction, Error>
    }
    
    class MIPS_Decoder {
        +decode(reader: &mut Reader) -> Result<Instruction, Error>
    }
    
    Decodable <|.. x86_64_Decoder
    Decodable <|.. ARM_Decoder
    Decodable <|.. RISCV_Decoder
    Decodable <|.. MIPS_Decoder
```

Sources:
- [processor/src/lib.rs:34-42]()
- [processor/src/lib.rs:287-313]()

The instruction decoding system uses a trait-based approach for extension:

1. The `Decodable` trait defines the interface for decoders
2. Each architecture implements this trait with its specialized decoder
3. The `Processor` selects the appropriate decoder based on the binary's architecture
4. A union type `Instruction` stores decoded instructions for any architecture
5. Function pointers handle dispatch to architecture-specific operations

## Event System and Communication

BiTE uses several event mechanisms to manage communication between subsystems:

1. `UIEvent`: High-level events for binary loading and navigation
2. `WinitEvent`: Events related to window management
3. `UiQueue`: Thread-safe queue for passing UI events
4. `WinitQueue`: Queue for window-related events

### Event Flow

```mermaid
flowchart TD
    MainThread["Main Thread"] --> |"Creates"| UI["UI System"]
    MainThread --> |"Starts"| ProcessingThread["Processing Thread"]
    
    ProcessingThread --> |"UIEvent::BinaryLoaded"| UiQueue["UiQueue"]
    ProcessingThread --> |"UIEvent::BinaryFailed"| UiQueue
    
    UIInteraction["User Interaction"] --> |"Input Events"| WinitBackend["Winit Backend"]
    WinitBackend --> WinitQueue["WinitQueue"]
    
    Terminal["Terminal"] --> |"Commands"| CommandProcessor["Command Processor"]
    CommandProcessor --> |"UIEvent"| UiQueue
    
    UiQueue --> UI
    WinitQueue --> UI
    
    UI --> |"Updates"| Panels["Panels"]
    UI --> |"Renders"| Display["WGPU Renderer"]
```

Sources:
- [gui/src/lib.rs:48-85]()
- [gui/src/lib.rs:139-159]()
- [gui/src/lib.rs:160-209]()

## Tokenization and Display

The output of binary analysis is rendered through a tokenization system that converts raw data into colorized, structured text:

1. `Block.tokenize()` converts block content into tokens
2. `TokenStream` manages a collection of tokens with associated metadata
3. The UI system renders these tokens using an infinite scroll view

## Conclusion

BiTE's architecture is designed for extensibility and performance. The separation of UI and processing logic, thread-based concurrency model, and trait-based decoder architecture allow for easy extension to support new architectures and binary formats.

For more detailed information on specific subsystems, refer to:
- [Binary Analysis Core](#2) for details on the processor system
- [Instruction Decoders](#3) for information on the decoder implementations
- [GUI System](#4) for details on the user interface

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)

</details>



## Purpose

This document outlines the organization of the BiTE (Binary Tool for Exploration) codebase, including its workspace structure, crate relationships, and dependencies. It serves as a map to help developers navigate and understand the system organization. For information about the system's functional architecture, see [Architecture Overview](#1.1).

## Workspace Organization

BiTE is structured as a Rust workspace with a main crate and multiple supporting crates, each responsible for a specific aspect of functionality.

### Crate Structure Diagram

```mermaid
graph TD
    Bite["bite (Main Crate)"] --> Commands["commands"]
    Bite --> GUI["gui"]
    Bite --> Debugvault["debugvault"]
    Bite --> Log["log"]
    
    GUI --> InfiniteScroll["infinite_scroll"]
    GUI --> Processor["processor"]
    GUI --> Tokenizing["tokenizing"]
    
    Processor --> ProcessorShared["processor_shared"]
    Processor --> Binformat["binformat"]
    
    Debugvault --> Binformat
    Debugvault --> Tokenizing
    Debugvault --> ProcessorShared
    
    Commands --> Debugvault
    
    Decoder["decoder"] <-- "implements" --> DecoderX86["decoder-x86_64"]
    Decoder <-- "implements" --> DecoderARM["decoder-arm"]
    Decoder <-- "implements" --> DecoderRISCV["decoder-riscv"]
    Decoder <-- "implements" --> DecoderMIPS["decoder-mips"]
    
    Processor --> Debugvault
    Processor --> Decoder
    
    Config["config"] --- GUI
    Config --- Commands
    Config --- DecoderX86
    Config --- DecoderARM
    Config --- DecoderRISCV
    Config --- DecoderMIPS
```

Sources: [Cargo.toml:21-39](), [Cargo.toml:7-13]()

## Crate Responsibilities

The following table outlines the key crates and their primary responsibilities:

| Crate | Purpose |
|-------|---------|
| `bite` | Main application entry point and integration |
| `commands` | Command processing and expression parsing |
| `debugvault` | Debug information extraction and symbol management |
| `decoder` | Architecture-agnostic instruction decoder traits |
| `decoder-x86_64` | x86_64 architecture instruction decoder |
| `decoder-arm` | ARM architecture instruction decoder |
| `decoder-riscv` | RISC-V architecture instruction decoder |
| `decoder-mips` | MIPS architecture instruction decoder |
| `gui` | Graphical user interface and visualization |
| `log` | Logging and error reporting |
| `processor` | Binary analysis and disassembly engine |
| `processor_shared` | Common definitions shared between processor components |
| `tokenizing` | Converting instructions to displayable tokens |
| `binformat` | Binary format (ELF, PE, Mach-O) parsing |
| `config` | Configuration management and settings |
| `infinite_scroll` | Efficient scrolling for large disassembly listings |

Sources: [Cargo.toml:21-39]()

## Main Workspace Structure

The main workspace is defined in the root `Cargo.toml` file, which specifies all member crates and common dependencies. The workspace uses a resolver to manage dependency resolution consistently across all crates.

```
[workspace]
resolver = "2"
members = [
    "log",
    "gui",
    "commands",
    "tokenizing",
    "decoder",
    "decoder-x86_64",
    "decoder-arm",
    "decoder-riscv",
    "decoder-mips",
    "debugvault",
    "processor",
    "processor_shared",
    "infinite_scroll",
    "binformat",
    "config"
]
```

Common dependencies are defined in the workspace section to ensure consistent versions across all crates:

```
[workspace.dependencies]
egui = { version = "0.27", features = ["bytemuck"], default-features = false }
rfd = "0.14"
crossbeam-queue = "0.3"
object = "0.32"
gimli = "0.28"
pdb = { git = "https://github.com/WINSDK/pdb-rs" }
once_cell = "1.18"
nix = { git = "https://github.com/mbyzhang/nix" }
memmap2 = "0.9"
dirs = "5"
```

Sources: [Cargo.toml:21-52]()

## Component Relationships

The following diagram shows the key components and their relationships in code:

```mermaid
flowchart TD
    Bite["bite::main()"] --> GUI["gui::Application"]
    Bite --> Debugvault["debugvault::DebugInfoManager"]
    
    GUI --> PanelSystem["gui::panels::PanelManager"]
    GUI --> UISystem["gui::ui::UIState"]
    GUI --> CommandProcessor["commands::CommandProcessor"]
    
    PanelSystem --> DisassemblyPanel["gui::panels::DisassemblyPanel"]
    PanelSystem --> TerminalPanel["gui::panels::TerminalPanel"]
    PanelSystem --> FunctionsPanel["gui::panels::FunctionsPanel"]
    
    DisassemblyPanel --> InfiniteScroll["infinite_scroll::InfiniteList"]
    DisassemblyPanel --> TokenRenderer["gui::listing::TokenRenderer"]
    
    TerminalPanel --> CommandProcessor
    
    CommandProcessor --> Debugvault
    CommandProcessor --> ExprParser["commands::expr::Parser"]
    
    Debugvault --> BinaryProcessor["processor::Processor"]
    BinaryProcessor --> BinaryParser["binformat::BinaryParser"]
    BinaryProcessor --> InstructionDecoder["decoder::Decodable"]
    
    InstructionDecoder <-- "implements" --> X86Decoder["decoder_x86_64::X86Decoder"]
    InstructionDecoder <-- "implements" --> ARMDecoder["decoder_arm::ARMDecoder"]
    InstructionDecoder <-- "implements" --> RISCVDecoder["decoder_riscv::RISCVDecoder"]
    InstructionDecoder <-- "implements" --> MIPSDecoder["decoder_mips::MIPSDecoder"]
    
    BinaryParser --> ELFParser["binformat::elf::ELFParser"]
    BinaryParser --> PEParser["binformat::pe::PEParser"]
    BinaryParser --> MachOParser["binformat::macho::MachOParser"]
    
    Debugvault --> DWARFParser["debugvault::dwarf::DWARFParser"]
    Debugvault --> PDBParser["debugvault::pdb::PDBParser"]
    Debugvault --> SymbolIndex["debugvault::SymbolIndex"]
    
    TokenRenderer --> TokenStream["tokenizing::TokenStream"]
    X86Decoder --> TokenStream
    ARMDecoder --> TokenStream
    RISCVDecoder --> TokenStream
    MIPSDecoder --> TokenStream
```

Sources: [Cargo.toml:7-13](), [Cargo.toml:21-39]()

## Directory Structure

The project follows the standard Rust workspace layout with each crate in its own directory:

```
bite/
├── Cargo.toml             # Workspace definition and main crate metadata
├── src/                   # Main application source code
├── commands/              # Command system implementation
│   ├── Cargo.toml
│   └── src/
├── debugvault/            # Debug information processing
│   ├── Cargo.toml
│   └── src/
├── decoder/               # Decoder trait definitions
│   ├── Cargo.toml
│   └── src/
├── decoder-x86_64/        # x86_64 instruction decoder
│   ├── Cargo.toml
│   └── src/
├── decoder-arm/           # ARM instruction decoder
│   ├── Cargo.toml
│   └── src/
├── decoder-riscv/         # RISC-V instruction decoder
│   ├── Cargo.toml
│   └── src/
├── decoder-mips/          # MIPS instruction decoder
│   ├── Cargo.toml
│   └── src/
├── gui/                   # GUI system
│   ├── Cargo.toml
│   └── src/
├── log/                   # Logging utilities
│   ├── Cargo.toml
│   └── src/
├── processor/             # Binary processing engine
│   ├── Cargo.toml
│   └── src/
├── processor_shared/      # Shared processor definitions
│   ├── Cargo.toml
│   └── src/
├── tokenizing/            # Tokenization utilities
│   ├── Cargo.toml
│   └── src/
├── binformat/             # Binary format parsers
│   ├── Cargo.toml
│   └── src/
├── config/                # Configuration management
│   ├── Cargo.toml
│   └── src/
└── infinite_scroll/       # Infinite scrolling component
    ├── Cargo.toml
    └── src/
```

Sources: [Cargo.toml:21-39]()

## Binary Analysis Pipeline

The binary analysis subsystem spans several crates with the following relationships:

```mermaid
flowchart LR
    BinaryFile["Binary File Input"] --> BinaryParser["binformat::BinaryParser"]
    
    BinaryParser --> FormatDetection["Format Detection"]
    FormatDetection --> ELFParser["binformat::elf::ELFParser"]
    FormatDetection --> PEParser["binformat::pe::PEParser"]
    FormatDetection --> MachOParser["binformat::macho::MachOParser"]
    
    ELFParser --> SectionExtraction["Section Extraction"]
    PEParser --> SectionExtraction
    MachOParser --> SectionExtraction
    
    ELFParser --> DebugExtraction["Debug Info Extraction"]
    PEParser --> DebugExtraction
    MachOParser --> DebugExtraction
    
    DebugExtraction --> DWARFParser["debugvault::dwarf::DWARFParser"]
    DebugExtraction --> PDBParser["debugvault::pdb::PDBParser"]
    
    DWARFParser --> SymbolIndex["debugvault::SymbolIndex"]
    PDBParser --> SymbolIndex
    
    SectionExtraction --> ArchDetection["Architecture Detection"]
    
    ArchDetection --> X86Decoder["decoder_x86_64::X86Decoder"]
    ArchDetection --> ARMDecoder["decoder_arm::ARMDecoder"]
    ArchDetection --> RISCVDecoder["decoder_riscv::RISCVDecoder"]
    ArchDetection --> MIPSDecoder["decoder_mips::MIPSDecoder"]
    
    X86Decoder --> Instructions["processor::Instructions"]
    ARMDecoder --> Instructions
    RISCVDecoder --> Instructions
    MIPSDecoder --> Instructions
    
    Instructions --> BlockGeneration["processor::BlockGeneration"]
    SectionExtraction --> BlockGeneration
    SymbolIndex --> BlockGeneration
    
    BlockGeneration --> Blocks["processor::Blocks"]
    Blocks --> Tokenization["tokenizing::Tokenize"]
    Tokenization --> TokenStream["tokenizing::TokenStream"]
    TokenStream --> Display["gui::listing::Rendering"]
```

Sources: [Cargo.toml:28-33](), [Cargo.toml:34-37]()

## GUI System Architecture

The GUI system integrates several components:

```mermaid
flowchart TD
    Application["gui::Application"] --> Platform["gui::platform::Platform"]
    Application --> PanelManager["gui::panels::PanelManager"]
    Application --> EventQueue["gui::ui::EventQueue"]
    
    Platform --> WinitBackend["gui::platform::winit::WinitPlatform"]
    Platform --> WgpuRenderer["gui::platform::wgpu::WgpuRenderer"]
    Platform --> EguiIntegration["gui::platform::egui::EguiIntegration"]
    
    PanelManager --> TileTree["gui::panels::TileTree"]
    PanelManager --> PanelRegistry["gui::panels::PanelRegistry"]
    
    PanelRegistry --> DisassemblyPanel["gui::panels::DisassemblyPanel"]
    PanelRegistry --> FunctionsPanel["gui::panels::FunctionsPanel"]
    PanelRegistry --> SourcePanel["gui::panels::SourcePanel"]
    PanelRegistry --> TerminalPanel["gui::panels::TerminalPanel"]
    
    DisassemblyPanel --> InfiniteScroll["infinite_scroll::InfiniteList"]
    DisassemblyPanel --> TokenRenderer["gui::listing::TokenRenderer"]
    
    TerminalPanel --> CommandProcessor["commands::CommandProcessor"]
    
    TokenRenderer --> TokenStream["tokenizing::TokenStream"]
    CommandProcessor --> EventQueue
```

Sources: [Cargo.toml:25](), [Cargo.toml:11]()

## Cross-Platform Support

BiTE is designed to build and run on multiple platforms. The CI pipeline demonstrates this multi-platform support:

| Platform | Build Command | Test Command | Dependencies |
|----------|---------------|-------------|--------------|
| Linux    | `cargo build --release` | `cargo test --workspace --lib` | libgtk-3-dev |
| macOS    | `cargo build --release` | `cargo test --workspace --lib` | None |
| Windows  | `cargo build --release` | `cargo test --workspace --lib` | None |

On Windows, the build process includes additional resource handling:

```toml
[target.'cfg(windows)'.build-dependencies]
winres = "0.1"
```

Sources: [.github/workflows/ci.yml:8-110](), [Cargo.toml:18-19]()

## Performance Optimizations

The project includes several performance optimizations:

```toml
[profile.release]
lto = 'thin'
```

This enables Link Time Optimization in release builds, which can improve performance.

The infinite scroll component allows efficient rendering of large disassembly listings without loading the entire content into memory.

Sources: [Cargo.toml:15-16](), [Cargo.toml:36]()

## External Library Dependencies

BiTE relies on several external libraries:

| Library | Purpose | Used By |
|---------|---------|---------|
| egui    | Immediate-mode GUI toolkit | gui |
| wgpu    | GPU-accelerated rendering | gui |
| winit   | Cross-platform windowing | gui |
| object  | Binary file parsing | binformat, debugvault |
| gimli   | DWARF debug info parsing | debugvault |
| pdb     | Windows PDB format parsing | debugvault |
| memmap2 | Memory-mapped file access | debugvault, processor |
| nix     | POSIX API bindings | bite |
| rfd     | Native file dialogs | gui, log |

Sources: [Cargo.toml:41-52](), [Cargo.toml:7-13]()

## Development Workflow

For information about building, testing, and contributing to the project, refer to [Building and Testing](#5.1). The configuration system is described in [Configuration System](#5.2).

---

# Page: Binary Analysis Core

# Binary Analysis Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/config.toml](.cargo/config.toml)
- [binformat/Cargo.toml](binformat/Cargo.toml)
- [binformat/src/elf.rs](binformat/src/elf.rs)
- [binformat/src/lib.rs](binformat/src/lib.rs)
- [binformat/src/macho.rs](binformat/src/macho.rs)
- [binformat/src/pe.rs](binformat/src/pe.rs)
- [debugvault/src/dwarf.rs](debugvault/src/dwarf.rs)
- [debugvault/src/lib.rs](debugvault/src/lib.rs)
- [debugvault/src/pdb.rs](debugvault/src/pdb.rs)
- [decoder-arm/src/armv7/thumb.rs](decoder-arm/src/armv7/thumb.rs)
- [processor/Cargo.toml](processor/Cargo.toml)
- [processor/src/blocks.rs](processor/src/blocks.rs)
- [processor/src/lib.rs](processor/src/lib.rs)
- [processor_shared/src/lib.rs](processor_shared/src/lib.rs)

</details>



This document covers the binary analysis system that powers BiTE. The Binary Analysis Core is responsible for loading, parsing, and analyzing binary files in various formats, extracting debug information, and providing a structured representation that can be visualized in the BiTE interface. For information about the specific instruction decoders, see [Instruction Decoders](#3).

## Overview

The Binary Analysis Core serves as the foundation of BiTE's analysis capabilities, providing the following key functions:

- Binary file format parsing (ELF, PE, Mach-O)
- Architecture detection and instruction decoding
- Debug information extraction and symbol resolution
- Section and segment identification
- Block-based content organization for display

```mermaid
graph TD
    subgraph "Binary Analysis Pipeline"
        BinaryFile["Binary File"] --> Processor["Processor"]
        Processor --> FormatParsing["Format Parsing"]
        Processor --> DebugInfo["Debug Information"]
        Processor --> InstructionDecoding["Instruction Decoding"]
        Processor --> BlockGeneration["Block Generation"]
        
        FormatParsing --> SectionExtraction["Section Extraction"]
        DebugInfo --> SymbolIndex["Symbol Index"]
        InstructionDecoding --> InstructionMap["Instruction Map"]
        
        SectionExtraction --> BlockGeneration
        SymbolIndex --> BlockGeneration
        InstructionMap --> BlockGeneration
        
        BlockGeneration --> TokenizedBlocks["Tokenized Blocks"]
    end
```

Sources: [processor/src/lib.rs](). [processor/src/blocks.rs]()

## Architecture

The Binary Analysis Core centers around the `Processor` struct, which orchestrates the entire analysis process and provides a unified interface for accessing binary information.

```mermaid
classDiagram
    class Processor {
        +entrypoint: PhysAddr
        +path: PathBuf
        +index: Index
        -sections: Vec~Section~
        -segments: Vec~Segment~
        -errors: AddressMap~Error~
        -instructions: AddressMap~Instruction~
        +parse(path: Path) -> Result~Self, Error~
        +instruction_tokens(instruction, symbols) -> Vec~Token~
        +instruction_by_addr(addr) -> Option~&Instruction~
        +error_by_addr(addr) -> Option~&Error~
        +section_by_addr(addr) -> Option~&Section~
        +compute_block_boundaries() -> Vec~usize~
        +parse_blocks(addr) -> Vec~Block~
    }
    
    class Index {
        +syms: AddressMap~Arc~Symbol~~
        +file_attrs: AddressMap~FileAttr~
        +prefixes: PrefixMatcher
        +parse(obj, path, syms) -> Result~Self, Error~
        +get_sym_by_addr(addr) -> Option~Arc~Symbol~~
        +get_file_by_addr(addr) -> Option~&FileAttr~
    }
    
    class Section {
        +name: String
        +ident: &'static str
        +kind: SectionKind
        -bytes: &'static [u8]
        +start: PhysAddr
        +end: PhysAddr
    }
    
    class Block {
        +addr: usize
        +content: BlockContent
        +len() -> usize
        +tokenize(&mut TokenStream)
    }
    
    class BlockContent {
        <<enum>>
        +SectionStart{section}
        +SectionEnd{section}
        +Label{symbol}
        +Instruction{inst, bytes}
        +Error{err, bytes}
        +CString{bytes}
        +Got{size, symbol}
        +Pointer{value, symbol}
        +DataStructure{ident, fields}
        +Bytes{bytes}
    }
    
    Processor --> "1" Index
    Processor --> "*" Section
    Processor ..> "creates" Block
    Block --> "1" BlockContent
```

Sources: [processor/src/lib.rs:130-174](), [debugvault/src/lib.rs:114-129](), [processor/src/blocks.rs:16-76]()

### Binary Analysis Workflow

The Binary Analysis Core follows a structured workflow to analyze binary files:

```mermaid
flowchart TD
    Start["Load Binary File"] --> DetectFormat["Detect Binary Format"]
    DetectFormat --> ParseSections["Parse Sections and Segments"]
    ParseSections --> ExtractDebug["Extract Debug Information"]
    ExtractDebug --> BuildSymbolIndex["Build Symbol Index"]
    BuildSymbolIndex --> DetectArch["Detect Architecture"]
    DetectArch --> DecodeInstructions["Decode Instructions"]
    DecodeInstructions --> GenerateBlocks["Generate Blocks"]
    GenerateBlocks --> End["Analysis Complete"]
```

Sources: [processor/src/lib.rs:177-428]()

## Processor System

The `Processor` struct is the core component that manages the binary analysis process. It's implemented in [processor/src/lib.rs:130-507]() and provides the following key capabilities:

1. **Binary Loading**: Loads and maps the binary file into memory
2. **Format Detection**: Identifies the binary format (ELF, PE, Mach-O)
3. **Section Analysis**: Extracts and categorizes sections from the binary
4. **Instruction Decoding**: Decodes instructions based on the detected architecture
5. **Symbol Resolution**: Builds a symbol index for resolving addresses to names
6. **Block Generation**: Creates displayable blocks from the binary content

### Binary Format Parsing

The Binary Analysis Core supports multiple binary formats through specific parsers:

| Format | Description | Implementation |
|--------|-------------|----------------|
| ELF | Executable and Linkable Format (Linux/Unix) | [binformat/src/elf.rs]() |
| PE | Portable Executable (Windows) | [binformat/src/pe.rs]() |
| Mach-O | Mach Object (macOS) | [binformat/src/macho.rs]() |

The format parsing process extracts key information:

```mermaid
graph TD
    FormatParser["Format Parser"] --> Sections["Sections"]
    FormatParser --> Segments["Segments"]
    FormatParser --> Symbols["Symbols"]
    FormatParser --> EntryPoint["Entry Point"]
    FormatParser --> ImportTable["Import Table"]
    
    Sections --> CodeSections["Code Sections"]
    Sections --> DataSections["Data Sections"]
    Sections --> DebugSections["Debug Sections"]
```

Sources: [processor/src/lib.rs:188-220](), [binformat/src/lib.rs]()

## Debug Information Processing

The Debug Information system, encapsulated in the `debugvault` crate, handles extracting and processing debug information from binary files.

```mermaid
graph TD
    DebugVault["Debug Vault"] --> SymbolExtraction["Symbol Extraction"]
    DebugVault --> SourceMapping["Source Mapping"]
    DebugVault --> SymbolDemangling["Symbol Demangling"]
    
    SymbolExtraction --> DwarfParser["DWARF Parser"]
    SymbolExtraction --> PdbParser["PDB Parser"]
    
    SourceMapping --> FileAttributes["File Attributes"]
    
    SymbolDemangling --> MsvcDemangler["MSVC Demangler"]
    SymbolDemangling --> ItaniumDemangler["Itanium Demangler"]
    SymbolDemangling --> RustDemangler["Rust Demangler"]
    
    DwarfParser --> SymbolIndexing["Symbol Indexing"]
    PdbParser --> SymbolIndexing
    
    SymbolIndexing --> PrefixMatcher["Prefix Matcher"]
```

Sources: [debugvault/src/lib.rs:114-284](), [debugvault/src/dwarf.rs](), [debugvault/src/pdb.rs]()

### Symbol Index

The Symbol Index (`Index` struct) provides efficient access to symbolic information:

1. **Symbol Resolution**: Maps addresses to symbol names
2. **Source Mapping**: Maps addresses to source file locations
3. **Fast Lookup**: Uses address maps and prefix matchers for efficient queries

The symbol index is built during the initial parsing phase and is used throughout the analysis process to provide meaningful names for addresses in the binary.

Sources: [debugvault/src/lib.rs:130-203]()

## Block System

The Block system organizes binary content into displayable units, each representing a logical element in the binary.

```mermaid
flowchart TD
    ComputeBoundaries["Compute Block Boundaries"] --> SectionBoundaries["Section Boundaries"]
    ComputeBoundaries --> InstructionBoundaries["Instruction Boundaries"]
    ComputeBoundaries --> SymbolBoundaries["Symbol Boundaries"]
    
    SectionBoundaries --> BlockList["Block List"]
    InstructionBoundaries --> BlockList
    SymbolBoundaries --> BlockList
    
    BlockList --> ParseBlock["Parse Block at Address"]
    ParseBlock --> DetermineSectionType["Determine Section Type"]
    
    DetermineSectionType -- "Code" --> ParseCodeBlock["Parse Code Block"]
    DetermineSectionType -- "Data" --> ParseDataBlock["Parse Data Block"]
    DetermineSectionType -- "String" --> ParseStringBlock["Parse String Block"]
    
    ParseCodeBlock --> CheckInstruction["Check for Instruction"]
    CheckInstruction -- "Found" --> CreateInstructionBlock["Create Instruction Block"]
    CheckInstruction -- "Not Found" --> CheckError["Check for Error"]
    CheckError -- "Found" --> CreateErrorBlock["Create Error Block"]
    CheckError -- "Not Found" --> CreateBytesBlock["Create Bytes Block"]
    
    ParseDataBlock --> DetermineDataType["Determine Data Type"]
    DetermineDataType -- "Pointer" --> CreatePointerBlock["Create Pointer Block"]
    DetermineDataType -- "Structure" --> CreateStructureBlock["Create Structure Block"]
    
    ParseStringBlock --> CreateStringBlock["Create String Block"]
```

Sources: [processor/src/blocks.rs:191-590]()

### Block Types

The `BlockContent` enum defines different types of blocks that can be displayed:

| Block Type | Description | Implementation |
|------------|-------------|----------------|
| SectionStart/End | Marks section boundaries | [processor/src/blocks.rs:17-22]() |
| Label | Named symbol | [processor/src/blocks.rs:23-25]() |
| Instruction | Decoded instruction | [processor/src/blocks.rs:26-29]() |
| Error | Error during decoding | [processor/src/blocks.rs:30-33]() |
| CString | Null-terminated string | [processor/src/blocks.rs:34-36]() |
| Got | Global Offset Table entry | [processor/src/blocks.rs:37-40]() |
| Pointer | Memory pointer | [processor/src/blocks.rs:41-44]() |
| DataStructure | Structured data type | [processor/src/blocks.rs:45-49]() |
| Bytes | Raw byte data | [processor/src/blocks.rs:50-52]() |

Each block type provides specific tokenization logic for proper display in the user interface.

Sources: [processor/src/blocks.rs:16-52](), [processor/src/blocks.rs:78-188]()

## Instruction Handling

The Binary Analysis Core handles instructions through a unified interface, regardless of the specific architecture:

```mermaid
classDiagram
    class Instruction {
        <<union>>
        +x86: ManuallyDrop~x86_64::protected_mode::Instruction~
        +x64: ManuallyDrop~x86_64::long_mode::Instruction~
        +riscv: ManuallyDrop~riscv::Instruction~
        +mips: ManuallyDrop~mips::Instruction~
        +armv7: ManuallyDrop~arm::armv7::Instruction~
        +aarch64: ManuallyDrop~arm::armv8::a64::Instruction~
    }
    
    class Processor {
        -instruction_tokens: fn(&Instruction, &Index) -> Vec~Token~
        -instruction_width: fn(&Instruction) -> usize
        +instruction_tokens(&self, instruction, symbols) -> Vec~Token~
        +instruction_width(&self, instruction) -> usize
    }
    
    Processor --> Instruction
```

The `Instruction` union type allows the processor to handle instructions from different architectures through a common interface. Function pointers are set up during initialization to handle architecture-specific operations like tokenization and width calculation.

Sources: [processor/src/lib.rs:35-42](), [processor/src/lib.rs:430-438]()

### Architecture Detection and Instruction Decoding

The processor detects the binary's architecture and sets up the appropriate decoder:

```mermaid
flowchart TD
    DetectArch["Detect Architecture"] --> ChooseDecoder["Choose Decoder"]
    
    ChooseDecoder -- "x86" --> X86Decoder["x86 Decoder"]
    ChooseDecoder -- "x86_64" --> X64Decoder["x64 Decoder"]
    ChooseDecoder -- "ARM" --> ARMDecoder["ARM Decoder"]
    ChooseDecoder -- "AArch64" --> AArch64Decoder["AArch64 Decoder"]
    ChooseDecoder -- "RISC-V" --> RISCVDecoder["RISC-V Decoder"]
    ChooseDecoder -- "MIPS" --> MIPSDecoder["MIPS Decoder"]
    
    X86Decoder --> DecodeInstructions["Decode Instructions"]
    X64Decoder --> DecodeInstructions
    ARMDecoder --> DecodeInstructions
    AArch64Decoder --> DecodeInstructions
    RISCVDecoder --> DecodeInstructions
    MIPSDecoder --> DecodeInstructions
    
    DecodeInstructions --> InstructionList["Instruction List"]
```

The instruction decoding process is implemented through the `impl_recursion!` macro, which sets up the appropriate decoder for the detected architecture and processes each code section. For detailed information on the specific instruction decoders, see [Instruction Decoders](#3).

Sources: [processor/src/lib.rs:287-399]()

## Integration with Other Systems

The Binary Analysis Core integrates with other components of BiTE:

```mermaid
graph TD
    BinaryAnalysisCore["Binary Analysis Core"] --> UISystem["UI System"]
    BinaryAnalysisCore --> CommandSystem["Command System"]
    
    BinaryAnalysisCore --> Tokenization["Tokenization"]
    Tokenization --> UISystem
    
    BinaryAnalysisCore --> BlockGeneration["Block Generation"]
    BlockGeneration --> InfiniteScroll["Infinite Scroll"]
    
    CommandSystem --> ProcessorQueries["Processor Queries"]
    ProcessorQueries --> BinaryAnalysisCore
```

1. **UI System**: The blocks and tokens generated by the Binary Analysis Core are displayed in the UI
2. **Command System**: Commands can query the Binary Analysis Core for information about the binary
3. **Tokenization**: Instructions and other elements are tokenized for display
4. **Infinite Scroll**: The block system enables efficient scrolling through large binaries

Sources: [processor/src/lib.rs](), [processor/src/blocks.rs]()

## Summary

The Binary Analysis Core provides the foundation for BiTE's binary analysis capabilities. It handles the parsing of binary files, extraction of debug information, decoding of instructions, and generation of displayable blocks. Through its unified interface, it enables higher-level components to access and visualize binary content, regardless of the specific binary format or target architecture.

The system is designed to be extensible, supporting multiple binary formats (ELF, PE, Mach-O) and architectures (x86, x86_64, ARM, AArch64, RISC-V, MIPS). Its modular design allows for the addition of new formats and architectures as needed.

For more detailed information on specific aspects of the Binary Analysis Core, see:
- [Processor System](#2.1)
- [Debug Information Processing](#2.2)
- [Binary Format Parsing](#2.3)

---

# Page: Processor System

# Processor System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [processor/Cargo.toml](processor/Cargo.toml)
- [processor/src/blocks.rs](processor/src/blocks.rs)
- [processor/src/lib.rs](processor/src/lib.rs)
- [processor_shared/src/lib.rs](processor_shared/src/lib.rs)

</details>



The Processor System is the core component responsible for binary analysis within BiTE. It handles loading, parsing, and analyzing binary files across multiple architectures and formats. This system provides a unified interface for working with different binary formats (ELF, PE, Mach-O) and instruction set architectures (x86, ARM, RISC-V, etc.), generating a structured representation of the binary that can be efficiently queried and displayed in the UI.

For information on debug information processing specifically, see [Debug Information Processing](#2.2).
For details on the binary format parsing, see [Binary Format Parsing](#2.3).

## Architecture Overview

The Processor System sits at the heart of BiTE's binary analysis capabilities, interfacing with multiple subsystems:

```mermaid
flowchart TD
    UI["UI System"] --> Processor["Processor System"]
    
    Processor --> DebugVault["Debug Information Vault"]
    Processor --> BinParsers["Binary Format Parsers"]
    Processor --> Decoders["Instruction Decoders"]
    
    subgraph "Processor System"
        ProcessorCore["Processor Core"]
        BlockSystem["Block Generation"]
        SectionSystem["Section Management"]
    end
    
    ProcessorCore --> SectionSystem
    ProcessorCore --> BlockSystem
    
    BinParsers --> ELF["ELF Parser"]
    BinParsers --> PE["PE Parser"]
    BinParsers --> MachO["Mach-O Parser"]
    
    Decoders --> X86["x86/x64 Decoder"]
    Decoders --> ARM["ARM/AArch64 Decoder"]
    Decoders --> RISC["RISC-V Decoder"]
    Decoders --> MIPS["MIPS Decoder"]
```

Sources: [processor/src/lib.rs:128-170](), [processor/Cargo.toml:6-20]()

## Key Components

The Processor System consists of several key components that work together to analyze binary files:

### Processor

The `Processor` is the main class that orchestrates the binary analysis process. It maintains the state of the analyzed binary, including sections, symbols, instructions, and errors.

```mermaid
classDiagram
    class Processor {
        +entrypoint: PhysAddr
        +path: PathBuf
        +index: Index
        -_file: File
        -_mmap: Mmap
        -sections: Vec~Section~
        -segments: Vec~Segment~
        -errors: AddressMap~Error~
        -instructions: AddressMap~Instruction~
        -max_instruction_width: usize
        -arch: Architecture
        -endianness: Endianness
        +parse(path: P) -> Result~Self, Error~
        +instruction_tokens(instruction: Instruction, symbols: Index) -> Vec~Token~
        +instruction_width(instruction: Instruction) -> usize
        +error_by_addr(addr: PhysAddr) -> Option~Error~
        +instruction_by_addr(addr: PhysAddr) -> Option~Instruction~
        +section_by_addr(addr: PhysAddr) -> Option~Section~
        +parse_blocks(addr: usize) -> Vec~Block~
        +compute_block_boundaries() -> Vec~usize~
    }
```

Sources: [processor/src/lib.rs:129-174](), [processor/src/lib.rs:176-486]()

### Address Types and Maps

The system uses two types of addresses: physical addresses (in the file) and virtual addresses (in memory when loaded).

```mermaid
classDiagram
    class AddressMap~T~ {
        +mapping: Vec~Addressed~T~~
        +search(addr: usize) -> Result~usize, usize~
        +extend(other: Self)
    }
    
    class Addressed~T~ {
        +addr: usize
        +item: T
    }
    
    AddressMap --> Addressed : contains
```

Sources: [processor_shared/src/lib.rs:118-156](), [processor_shared/src/lib.rs:158-185]()

### Section and Segment

Sections and segments are parts of the binary file with specific characteristics:

```mermaid
classDiagram
    class Section {
        +name: String
        +ident: &'static str
        +kind: SectionKind
        -bytes: &'static [u8]
        +start: PhysAddr
        +end: PhysAddr
        +bytes() -> &[u8]
        +bytes_by_addr(addr: PhysAddr, len: usize) -> &[u8]
        +read_at~T: Pod~(addr: PhysAddr) -> Result~&T, ()~
    }
    
    class Segment {
        +name: String
        +start: PhysAddr
        +end: PhysAddr
    }
    
    class SectionKind {
        <<enumeration>>
        Raw
        Code
        Ptr32/Ptr64
        CString
        Debug
        ...
    }
    
    Section --> SectionKind
```

Sources: [processor_shared/src/lib.rs:9-45](), [processor_shared/src/lib.rs:47-103](), [processor_shared/src/lib.rs:105-115]()

### Block System

Blocks are the smallest units of content in the binary display:

```mermaid
classDiagram
    class Block {
        +addr: usize
        +content: BlockContent
        +len() -> usize
        +tokenize(stream: &mut TokenStream)
    }
    
    class BlockContent {
        <<enumeration>>
        SectionStart {section: Section}
        SectionEnd {section: Section}
        Label {symbol: Arc~Symbol~}
        Instruction {inst: Vec~Token~, bytes: String}
        Error {err: ErrorKind, bytes: String}
        CString {bytes: Vec~u8~}
        Got {size: usize, symbol: Arc~Symbol~}
        Pointer {value: u64, symbol: Option~Arc~Symbol~~}
        DataStructure {ident: &'static str, fields: Vec~...~}
        Bytes {bytes: Vec~u8~}
    }
    
    Block --> BlockContent
```

Sources: [processor/src/blocks.rs:15-53](), [processor/src/blocks.rs:55-188]()

## Binary Analysis Process

The Processor's `parse` method is the entry point for binary analysis. Here's how it works:

```mermaid
flowchart TB
    Start["parse(path)"] --> Open["Open binary file"]
    Open --> Map["Memory map the file"]
    Map --> Detect["Detect binary format"]
    Detect --> ParseDebug["Parse debug information"]
    ParseDebug --> BuildIndex["Build symbol index"]
    BuildIndex --> DetectArch["Detect architecture"]
    DetectArch --> Decode["Decode instructions"]
    Decode --> Sort["Sort instructions and errors"]
    Sort --> Return["Return Processor instance"]
    
    subgraph "Architecture-specific decoding"
        Decode --> X86["x86 decoder"]
        Decode --> X64["x64 decoder"]
        Decode --> AArch64["AArch64 decoder"]
        Decode --> ARMv7["ARMv7 decoder"]
        Decode --> RISCV["RISC-V decoder"]
        Decode --> MIPS["MIPS decoder"]
    end
```

The parsing process:

1. Opens and memory maps the binary file
2. Detects the binary format (ELF, PE, Mach-O)
3. Extracts sections, segments, and symbols
4. Builds a symbol index for fast lookups
5. Determines the instruction set architecture
6. Decodes instructions in code sections
7. Sorts instructions and errors by address
8. Returns a ready-to-use Processor instance

Sources: [processor/src/lib.rs:177-428]()

## Block Generation and Boundaries

The Processor generates blocks for display in the UI through the `parse_blocks` and `compute_block_boundaries` methods:

```mermaid
flowchart TB
    ComputeBoundaries["compute_block_boundaries()"] --> PerSection["Compute boundaries for each section"]
    PerSection --> Merge["Merge and sort boundaries"]
    
    ParseBlocks["parse_blocks(addr)"] --> GetSection["Find section containing address"]
    GetSection --> CheckSectionBoundary["Check if address is section boundary"]
    CheckSectionBoundary --> DetermineKind["Determine section kind"]
    
    DetermineKind --> Code["Code section?"]
    DetermineKind --> CString["CString section?"]
    DetermineKind --> Pointer["Pointer section?"]
    DetermineKind --> DataStructure["Data structure section?"]
    DetermineKind --> Generic["Generic section"]
    
    Code --> Instruction["Create instruction block"]
    Code --> ErrorBlock["Create error block"]
    Code --> BytesBlock["Create bytes block"]
    
    CString --> StringBlock["Create string block"]
    Pointer --> PointerBlock["Create pointer block"]
    DataStructure --> StructBlock["Create data structure block"]
    Generic --> BytesGeneric["Create bytes block"]
```

Block generation depends on section type:
- **Code sections**: Generate instruction blocks, error blocks, or raw bytes
- **String sections**: Generate C-string blocks
- **Pointer sections**: Generate pointer blocks, possibly with symbol references
- **Data structure sections**: Generate structured data blocks (e.g., ELF symbols, PE exception directories)
- **Generic sections**: Generate raw byte blocks

Sources: [processor/src/blocks.rs:207-297](), [processor/src/blocks.rs:431-447]()

## Section Processing

The Processor processes different section types using specialized methods:

| Section Kind | Processing Method | Block Type |
|--------------|-------------------|------------|
| Code | `parse_code` | Instruction, Error, Bytes |
| CString | `parse_cstring` | CString |
| Ptr32/Ptr64 | `parse_pointer` | Pointer |
| Got32/Got64 | `parse_got` | Got |
| ExceptionDirEntry | `parse_datastructure` | DataStructure |
| Elf32Sym/Elf64Sym | `parse_datastructure` | DataStructure |
| Elf32Dyn/Elf64Dyn | `parse_datastructure` | DataStructure |
| Others | Default processing | Bytes |

Sources: [processor/src/blocks.rs:262-294](), [processor/src/blocks.rs:299-428]()

## Architecture Agnostic Design

The Processor system is designed to be architecture-agnostic, using a union type for instructions and function pointers for architecture-specific operations:

```mermaid
classDiagram
    class Instruction {
        <<union>>
        +x86: ManuallyDrop~x86::Instruction~
        +x64: ManuallyDrop~x64::Instruction~
        +riscv: ManuallyDrop~riscv::Instruction~
        +mips: ManuallyDrop~mips::Instruction~
        +armv7: ManuallyDrop~armv7::Instruction~
        +aarch64: ManuallyDrop~aarch64::Instruction~
    }
```

The Processor uses function pointers to handle architecture-specific operations:
- `instruction_tokens`: Function to tokenize an instruction
- `instruction_width`: Function to get the width of an instruction

This design allows the Processor to work with multiple architectures without needing to know the details of each architecture.

Sources: [processor/src/lib.rs:35-42](), [processor/src/lib.rs:287-315]()

## Error Handling

The Processor has a comprehensive error type for handling various failure modes:

```mermaid
classDiagram
    class Error {
        <<enumeration>>
        IO(std::io::Error)
        Object(object::Error)
        Debug(debugvault::Error)
        NotAnExecutable
        DecompressionFailed(object::Error)
        UnknownArchitecture(object::Architecture)
    }
```

Sources: [processor/src/lib.rs:24-33]()

## Usage Example

The typical usage flow of the Processor System:

1. Parse a binary file:
   ```rust
   let processor = Processor::parse("path/to/binary")?;
   ```

2. Get block boundaries for display:
   ```rust
   let boundaries = processor.compute_block_boundaries();
   ```

3. Generate blocks at a specific address for display:
   ```rust
   let blocks = processor.parse_blocks(address);
   ```

4. Lookup information by address:
   ```rust
   if let Some(instruction) = processor.instruction_by_addr(address) {
       // Process instruction
   } else if let Some(error) = processor.error_by_addr(address) {
       // Handle error
   }
   
   if let Some(section) = processor.section_by_addr(address) {
       // Process section
   }
   ```

Sources: [processor/src/lib.rs:177-428](), [processor/src/lib.rs:440-485](), [processor/src/blocks.rs:207-297]()

---

# Page: Debug Information Processing

# Debug Information Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/config.toml](.cargo/config.toml)
- [debugvault/src/dwarf.rs](debugvault/src/dwarf.rs)
- [debugvault/src/lib.rs](debugvault/src/lib.rs)
- [debugvault/src/pdb.rs](debugvault/src/pdb.rs)
- [decoder-arm/src/armv7/thumb.rs](decoder-arm/src/armv7/thumb.rs)

</details>



This document details the debug information processing system in BiTE, which is responsible for extracting, parsing, and providing access to debug information from various binary formats. Debug information includes symbol names, source file locations, and line numbers, which allow BiTE to display meaningful information about binary code rather than raw addresses. This system integrates with the [Binary Format Parsing](#2.3) components to access debug sections and the [Processor System](#2.1) to provide symbol information during analysis.

## Debug Information Model

### Debug Information Flow

```mermaid
flowchart TD
    binary["Binary File"] --> processor["Processor"]
    processor --> debugExtract["Debug Information Extraction"]
    
    debugExtract --> dwarfParser["DWARF Parser"]
    debugExtract --> pdbParser["PDB Parser"]
    
    dwarfParser --> symbolIndex["Symbol Index"]
    pdbParser --> symbolIndex
    
    symbolIndex --> address["Address to Symbol Mapping"]
    symbolIndex --> source["Address to Source Mapping"]
    symbolIndex --> search["Symbol Search (Prefix Tree)"]
    
    address --> disasm["Disassembly Display"]
    source --> srcView["Source Code View"]
    search --> funcList["Function List"]
```

Sources: [debugvault/src/lib.rs:113-128](debugvault/src/lib.rs:113-128)

### Symbol Structure

Debug information is centered around symbols, which represent named entities in the binary (primarily functions). The `Symbol` structure encapsulates all symbol-related information:

```mermaid
classDiagram
    class Symbol {
        +name: TokenStream
        +name_as_str: Arc<str>
        +module: Option<String>
        +is_intrinsics: bool
        +name() -> &[Token]
        +module() -> Option<&str>
        +as_str() -> &str
        +intrinsic() -> bool
        +imported() -> bool
    }
    
    class TokenStream {
        +tokens() -> &[Token]
    }
    
    Symbol --> TokenStream
```

The `Symbol` structure provides:
- A tokenized representation of the symbol name (`TokenStream`) for syntax highlighting
- A string representation for quick access and comparison
- Module information for imported symbols (from shared libraries or DLLs)
- Flags to identify compiler-generated artifacts

Sources: [debugvault/src/lib.rs:36-98](debugvault/src/lib.rs:36-98)

### Source File Mapping

BiTE maps binary addresses to source code locations through the `FileAttr` structure:

```
struct FileAttr {
    path: Arc<Path>,
    line: usize,
    column_start: usize,
    column_end: usize,
}
```

This structure links machine code addresses to specific locations in source files, enabling BiTE to show source code alongside disassembly.

Sources: [debugvault/src/lib.rs:29-34](debugvault/src/lib.rs:29-34)

### Debug Information Index

The `Index` structure serves as the central repository for all debug information:

```mermaid
classDiagram
    class Index {
        +syms: AddressMap<Arc<Symbol>>
        +file_attrs: AddressMap<FileAttr>
        +prefixes: PrefixMatcher
        -named_len: usize
        +parse(obj, path, syms) -> Result<Self>
        +get_sym_by_addr(addr) -> Option<Arc<Symbol>>
        +get_file_by_addr(addr) -> Option<&FileAttr>
        +get_func_by_name(name) -> Option<usize>
    }
    
    class AddressMap {
        +mapping: Vec<Addressed<T>>
        +search(addr) -> Result<usize>
    }
    
    class Addressed {
        +addr: usize
        +item: T
    }
    
    class PrefixMatcher {
        +insert(symbol)
        +reorder()
    }
    
    Index --> AddressMap
    AddressMap --> Addressed
    Index --> PrefixMatcher
```

The `Index` provides:
- Address-to-symbol mapping (`syms`)
- Address-to-file mapping (`file_attrs`)
- Efficient symbol searching via the prefix tree (`prefixes`)
- Methods for looking up debug information by address or name

Sources: [debugvault/src/lib.rs:113-284](debugvault/src/lib.rs:113-284)

## Debug Format Processing

BiTE supports multiple debug formats through specialized parsers:

```mermaid
flowchart TD
    obj["Object File"] --> detect{"Detect Debug Format"}
    
    detect -->|DWARF| dwarf["DWARF Parser"]
    detect -->|PDB| pdb["PDB Parser"]
    detect -->|macOS| dsym["macOS dSYM Handler"]
    
    dwarf --> index["Debug Information Index"]
    pdb --> index
    dsym --> dwarf
    
    subgraph "DWARF Processing"
        dwarf --> dwarfUnits["Parse DWARF Units"]
        dwarfUnits --> dwarfLines["Extract Line Programs"]
        dwarfLines --> dwarfFiles["Map File Paths"]
    end
    
    subgraph "PDB Processing"
        pdb --> pdbModules["Parse PDB Modules"]
        pdbModules --> pdbSymbols["Extract Symbols"]
        pdbSymbols --> pdbLines["Extract Line Numbers"]
    end
```

Sources: [debugvault/src/lib.rs:131-196](debugvault/src/lib.rs:131-196)

### DWARF Processing

The DWARF parser extracts debug information from DWARF sections in ELF and other binary formats:

1. Parses DWARF units and sections using the gimli library
2. Handles relocations to correctly resolve addresses
3. Extracts line number program information
4. Maps source file paths to addresses

The `Dwarf` structure manages this process and produces a mapping from addresses to source file information.

Sources: [debugvault/src/dwarf.rs:44-74](debugvault/src/dwarf.rs:44-74), [debugvault/src/dwarf.rs:322-428](debugvault/src/dwarf.rs:322-428)

### PDB Processing

The PDB parser handles Microsoft's Program Database format:

1. Locates and opens the PDB file associated with a PE binary
2. Parses both global symbols and module-specific symbols
3. Maps PDB addresses to binary addresses using address maps
4. Extracts source file and line number information

PDB processing is optimized for performance through parallel processing, with each thread handling a subset of PDB modules.

Sources: [debugvault/src/pdb.rs:23-31](debugvault/src/pdb.rs:23-31), [debugvault/src/pdb.rs:93-128](debugvault/src/pdb.rs:93-128)

### Platform-Specific Handling: macOS dSYM

BiTE includes special handling for macOS debug symbols (dSYM):

1. Checks for an existing dSYM bundle next to the binary
2. If not found, attempts to generate one using the bundled dsymutil
3. Loads DWARF information from the dSYM bundle
4. Merges this information with any debug information found in the binary itself

This ensures that macOS binaries with externalized debug information are properly handled.

Sources: [debugvault/src/lib.rs:286-331](debugvault/src/lib.rs:286-331)

## Symbol Processing and Demangling

After extracting raw symbols from debug information, BiTE processes them:

```mermaid
flowchart LR
    raw["Raw Symbol"] --> detect{"Detect Mangling Type"}
    
    detect -->|C++/Itanium| itanium["Itanium Demangler"]
    detect -->|MSVC| msvc["MSVC Demangler"]
    detect -->|Rust| rust["Rust Demangler"]
    detect -->|None| pass["Pass-through"]
    
    itanium --> tokenize["Tokenize Symbol"]
    msvc --> tokenize
    rust --> tokenize
    pass --> tokenize
    
    tokenize --> filter{"Filter Intrinsics"}
    
    filter -->|Keep| index["Add to Symbol Index"]
    filter -->|Discard| discard["Discard"]
```

Symbol processing includes:
1. Demangling compiler-mangled names (for C++, Rust, etc.)
2. Tokenizing the symbol name for syntax highlighting
3. Identifying compiler-generated intrinsics
4. Creating the final `Symbol` structure with additional metadata

Sources: [debugvault/src/lib.rs:174-191](debugvault/src/lib.rs:174-191)

## Performance Optimizations

Debug information processing is optimized for performance in several ways:

### Parallel Computation

BiTE uses parallel processing for compute-intensive operations:

```rust
parallel_compute(syms.mapping, &mut this.syms, |Addressed { addr, item }| {
    let demangled = demangler::parse(item.name);
    let is_intrinsics = is_name_an_intrinsic(item.name);
    let name_as_str = String::from_iter(demangled.tokens().iter().map(|t| &t.text[..]));
    let name_as_str = Arc::from(name_as_str);
    let symbol = Symbol {
        name_as_str,
        name: demangled,
        module: item.module.map(|x| x.to_string()),
        is_intrinsics,
    };

    log::PROGRESS.step();
    Addressed {
        addr: *addr,
        item: Arc::new(symbol),
    }
});
```

The `parallel_compute` function distributes work across multiple threads, significantly improving processing speed for large binaries.

Sources: [debugvault/src/lib.rs:173-191](debugvault/src/lib.rs:173-191), [debugvault/src/lib.rs:333-373](debugvault/src/lib.rs:333-373)

### Path Caching

Path strings are deduplicated using an intern map to reduce memory usage:

```rust
// Try to use cached path if possible, prevents extra allocations.
// A path is uniquely identified by it's comp_dir, directory id and it's file id.
let key = id << 48 | row.file_index() << 24 | file.directory_index();
let path = match path_cache.get(&key) {
    Some(cached) => cached,
    None => {
        let mut path = comp_dir.clone();
        // ... build path ...
        path_cache.add(key, &path)
    }
};
```

This optimization is particularly important for debug information, which often contains many references to the same file paths.

Sources: [debugvault/src/dwarf.rs:396-412](debugvault/src/dwarf.rs:396-412)

### Efficient Symbol Lookup

The system builds a specialized prefix tree for efficient symbol searching:

```rust
fn build_prefix_tree(&mut self) {
    log::PROGRESS.set("Building prefix tree", self.syms.len() + 1);

    // Radix-prefix tree for fast lookups.
    for Addressed { item: func, .. } in self.syms.iter() {
        self.prefixes.insert(func);
        log::PROGRESS.step();
    }

    self.prefixes.reorder();
    log::PROGRESS.step();
}
```

This enables fast substring and prefix searches when users are looking for specific functions or symbols.

Sources: [debugvault/src/lib.rs:232-243](debugvault/src/lib.rs:232-243)

## Integration with BiTE

The Debug Information Processing system integrates with the rest of BiTE through a clean API:

```mermaid
flowchart TD
    processor["Processor"] -->|"Loads Binary"| debug["Debug Information Processing"]
    debug -->|"Symbol Index"| tokenization["Tokenization System"]
    debug -->|"Source Mapping"| display["Display System"]
    
    tokenization -->|"Tokenized Instructions"| panels["UI Panels"]
    display -->|"Source Code"| panels
    
    debug -->|"Function List"| funcPanel["Functions Panel"]
    debug -->|"Symbol Search"| commandSystem["Command System"]
```

Key integration points include:

1. **Processor Integration**: The processor loads binaries and extracts debug information
2. **UI Integration**: Debug information enhances the display of disassembled code with symbol names
3. **Source View Integration**: Source file mapping enables the source code panel
4. **Search Integration**: The prefix tree enables efficient symbol searching in the command system

The `Index` class provides methods that other components use to access debug information:
- `get_sym_by_addr(addr)`: Looks up symbols by address
- `get_file_by_addr(addr)`: Looks up source file information by address
- `get_func_by_name(name)`: Looks up functions by name

Sources: [debugvault/src/lib.rs:253-265](debugvault/src/lib.rs:253-265)

## Error Handling

The debug information system includes robust error handling to deal with missing or corrupted debug data:

```rust
pub enum Error {
    Object(object::Error),
    Dwarf(dwarf::Error),
    Pdb(::pdb::Error),
    Imports(object::Error),
}
```

When errors occur during debug information parsing, they are logged but don't prevent BiTE from analyzing the binary - the system will continue with whatever information could be successfully extracted.

Sources: [debugvault/src/lib.rs:21-26](debugvault/src/lib.rs:21-26), [debugvault/src/lib.rs:145-152](debugvault/src/lib.rs:145-152)

---

# Page: Binary Format Parsing

# Binary Format Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binformat/Cargo.toml](binformat/Cargo.toml)
- [binformat/src/elf.rs](binformat/src/elf.rs)
- [binformat/src/lib.rs](binformat/src/lib.rs)
- [binformat/src/macho.rs](binformat/src/macho.rs)
- [binformat/src/pe.rs](binformat/src/pe.rs)

</details>



## Purpose and Scope

This document describes the Binary Format Parsing subsystem in BiTE, which is responsible for analyzing and extracting information from different executable file formats (ELF, PE, and Mach-O). The subsystem handles format detection, section extraction, symbol parsing, and debug information extraction. This information serves as the foundation for higher-level analysis performed by the [Processor System](#2.1) and is used for disassembly and debugging purposes.

Sources: [binformat/src/lib.rs:1-12]()

## Architecture Overview

The Binary Format Parsing subsystem consists of a modular architecture that supports multiple binary formats through a common interface. Each format parser extracts sections, symbols, imports, and other metadata from binary files.

```mermaid
graph TD
    BinaryFile["Binary File"] --> FormatParser["Format Parser"]
    FormatParser --> |"Format Detection"| Formats["Format-Specific Parsers"]
    
    Formats --> ELF["ElfDebugInfo"]
    Formats --> PE["PeDebugInfo"]
    Formats --> MachO["MachoDebugInfo"]
    
    ELF --> CommonOutputs["Common Outputs"]
    PE --> CommonOutputs
    MachO --> CommonOutputs
    
    CommonOutputs --> Sections["Sections"]
    CommonOutputs --> Symbols["Symbol Tables"]
    CommonOutputs --> DebugInfo["Debug Information"]
    CommonOutputs --> ImportTables["Import Tables"]
    
    Sections --> |"Used by"| Processor["Processor"]
    Symbols --> |"Used by"| Processor
    DebugInfo --> |"Used by"| Processor
    ImportTables --> |"Used by"| Processor
```

The subsystem provides a unified interface through format-specific debug info structures that extract and normalize information from different binary formats into common data structures used by the rest of the system.

Sources: [binformat/src/lib.rs:1-117](), [binformat/src/elf.rs:1-20](), [binformat/src/pe.rs:1-25](), [binformat/src/macho.rs:1-25]()

## Common Data Structures

The Binary Format Parsing subsystem uses several common data structures to represent parsed binary information:

| Data Structure | Purpose | File |
|----------------|---------|------|
| `RawSymbol` | Represents a symbol with name and optional module | `lib.rs` |
| `Section` | Represents a binary section with metadata | `processor_shared` |
| `AddressMap` | Maps addresses to items (symbols, etc.) | `processor_shared` |

The core `RawSymbol` structure represents a symbol extracted from a binary:

```
struct RawSymbol<'data> {
    name: &'data str,
    module: Option<&'data str>,
}
```

Sources: [binformat/src/lib.rs:8-11]()

## Format-Specific Parsers

### ELF Format Parser

The ELF (Executable and Linkable Format) parser handles binaries commonly found on Linux and Unix-like systems.

```mermaid
classDiagram
    class ElfDebugInfo {
        +obj: &ElfFile
        +sections: Vec~Section~
        +syms: AddressMap~RawSymbol~
        +parse()
        +parse_symbols()
        +parse_imports()
    }
    
    class ElfSectionTypes {
        SHT_NULL
        SHT_PROGBITS
        SHT_SYMTAB
        SHT_STRTAB
        SHT_RELA
        SHT_HASH
        SHT_DYNAMIC
        SHT_NOTE
        SHT_NOBITS
        SHT_REL
        SHT_DYNSYM
        ...
    }
    
    ElfDebugInfo --> "1" ElfSectionTypes: handles
```

Key features of the ELF parser:
- Parses all standard ELF section types
- Extracts symbol tables and dynamic linking information
- Processes relocations for imported symbols
- Identifies code and data sections
- Maps sections to appropriate visualization types

Sources: [binformat/src/elf.rs:1-200]()

### PE Format Parser

The PE (Portable Executable) parser handles Windows executable files.

```mermaid
classDiagram
    class PeDebugInfo {
        +obj: &PeFile
        +sections: Vec~Section~
        +syms: AddressMap~RawSymbol~
        +parse()
        +parse_symbols()
        +parse_imports()
    }
    
    class PESectionCharacteristics {
        IMAGE_SCN_CNT_CODE
        IMAGE_SCN_CNT_INITIALIZED_DATA
        IMAGE_SCN_CNT_UNINITIALIZED_DATA
        IMAGE_SCN_LNK_INFO
        IMAGE_SCN_LNK_REMOVE
        IMAGE_SCN_LNK_COMDAT
        IMAGE_SCN_GPREL
        IMAGE_SCN_MEM_PURGEABLE
        IMAGE_SCN_MEM_16BIT
        ...
    }
    
    PeDebugInfo --> "1" PESectionCharacteristics: handles
```

Key features of the PE parser:
- Parses PE header and section tables
- Extracts import tables for dynamically linked functions
- Identifies exception directories (.pdata sections)
- Distinguishes between code and data sections
- Processes DWARF debug information (if present)

Sources: [binformat/src/pe.rs:1-182]()

### Mach-O Format Parser

The Mach-O (Mach Object) parser handles macOS and iOS executable files.

```mermaid
classDiagram
    class MachoDebugInfo {
        +obj: &MachOFile
        +base_addr: u64
        +dylibs: Vec~&str~
        +syms: AddressMap~RawSymbol~
        +sections: Vec~Section~
        +parse()
        +parse_load_cmds()
        +parse_dylid_info()
        +parse_base_addr()
        +parse_global_syms()
    }
    
    class MachOSectionTypes {
        S_REGULAR
        S_ZEROFILL
        S_CSTRING_LITERALS
        S_4BYTE_LITERALS
        S_8BYTE_LITERALS
        S_LITERAL_POINTERS
        S_NON_LAZY_SYMBOL_POINTERS
        S_LAZY_SYMBOL_POINTERS
        S_SYMBOL_STUBS
        S_MOD_INIT_FUNC_POINTERS
        S_MOD_TERM_FUNC_POINTERS
        ...
    }
    
    MachoDebugInfo --> "1" MachOSectionTypes: handles
```

Key features of the Mach-O parser:
- Processes Mach-O headers and load commands
- Handles chained fixups for modern macOS binaries
- Parses dynamic linking information
- Extracts symbols from symbol tables
- Identifies and categorizes different section types
- Special handling for thread-local storage sections

Sources: [binformat/src/macho.rs:1-300](), [binformat/src/macho.rs:300-859]()

## Parsing Process

The binary format parsing process follows these general steps:

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Parser as "Format Parser"
    participant Object as "Object Module"
    participant Sections as "Section Parser"
    participant Symbols as "Symbol Parser"
    participant Imports as "Import Parser"
    
    Client->>Parser: parse(binary_data)
    Parser->>Object: detect_format(binary_data)
    Object-->>Parser: format_object
    
    Parser->>Sections: parse_sections(format_object)
    Sections-->>Parser: sections
    
    Parser->>Symbols: parse_symbols(format_object)
    Symbols-->>Parser: symbols
    
    Parser->>Imports: parse_imports(format_object)
    Imports-->>Parser: imports
    
    Parser-->>Client: format_specific_debug_info
```

### Format Detection

The system relies on the `object` crate to detect and parse different binary formats. The appropriate parser is selected based on the detected format:

- ELF: `ElfDebugInfo`
- PE: `PeDebugInfo`
- Mach-O: `MachoDebugInfo`

Sources: [binformat/src/lib.rs:3-6]()

### Section Extraction

Each format parser extracts section information from the binary, including:

| Section Attribute | Description |
|-------------------|-------------|
| Name | Section name (e.g., `.text`, `.data`) |
| Address range | Start and end addresses of the section |
| Content | Raw bytes of section content |
| Kind | Type classification (Code, Data, Debug, etc.) |
| Identifier | Format-specific type identifier |

For example, the ELF parser processes sections like this:

```
fn parse_sections<'data, Elf: FileHeader>(obj: &'data ElfFile<'data, Elf>) -> Vec<Section> {
    // Iterate through section headers and extract information
    // Map section types to SectionKind values
    // Handle special sections (DWARF, GOT, etc.)
}
```

Sources: [binformat/src/elf.rs:133-261](), [binformat/src/pe.rs:140-182](), [binformat/src/macho.rs:288-401]()

### Symbol Parsing

All format parsers extract symbols from the binary's symbol tables. The common `parse_symbol_table` function handles basic symbol extraction, while format-specific code handles special symbols:

```
fn parse_symbol_table<'data, Obj: Object<'data, 'data>>(
    obj: &'data Obj,
) -> AddressMap<RawSymbol<'data>> {
    // Extract symbols from the object file
    // Create RawSymbol instances
}
```

Sources: [binformat/src/lib.rs:13-34](), [binformat/src/elf.rs:97-106](), [binformat/src/pe.rs:104-113](), [binformat/src/macho.rs:251-261]()

### Import Table Processing

Each format parser processes import tables differently:

- ELF: Processes dynamic relocations and dynamic symbol tables
- PE: Processes the import directory and thunks
- Mach-O: Processes load commands, dylib references, and chained fixups

For example, the PE import table processing:

```
fn parse_imports(&mut self) -> Result<(), object::Error> {
    // Find the import table
    // Iterate through import descriptors (modules)
    // Extract function names and addresses
    // Add symbols for imported functions
}
```

Sources: [binformat/src/elf.rs:33-95](), [binformat/src/pe.rs:39-102](), [binformat/src/macho.rs:142-191](), [binformat/src/macho.rs:572-859]()

## Special Case: Mach-O Chained Fixups

A particularly complex aspect of binary parsing is handling Mach-O chained fixups, which are used in modern macOS binaries for linking:

```mermaid
flowchart TD
    chainedFixups["Chained Fixups LC"] --> header["Parse Fixups Header"]
    header --> imports["Extract Imports"]
    header --> fixups["Process Fixup Chains"]
    
    imports --> importTable["Parse Import Table"]
    importTable --> symbolTable["Create Symbol Table"]
    
    fixups --> segInfo["Process Segment Info"]
    segInfo --> pageStarts["Process Page Starts"]
    pageStarts --> chains["Follow Pointer Chains"]
    chains --> bind["Handle Bind Pointers"]
    chains --> rebase["Handle Rebase Pointers"]
    
    bind --> symbolTable
```

The chained fixups parser navigates complex data structures to extract imported symbols and their addresses. It handles different pointer formats and binding types used on various Apple platforms.

Sources: [binformat/src/macho.rs:8-89](), [binformat/src/macho.rs:572-859]()

## Integration with Processor System

The binary format parsing subsystem integrates with the [Processor System](#2.1) by providing it with:

1. Section information used for instruction decoding
2. Symbol tables used for address resolution
3. Debug information used for source mapping
4. Import tables used for understanding external dependencies

This information forms the foundation for higher-level analysis performed by the processor system.

Sources: [binformat/src/lib.rs:1-12]()

## Summary

The Binary Format Parsing subsystem provides a flexible architecture for supporting multiple binary formats with a common interface. It extracts essential information from binaries (sections, symbols, imports, debug info) and normalizes this data for use by higher-level components of BiTE. The format-specific parsers handle the unique characteristics of ELF, PE, and Mach-O formats while presenting a unified view to the rest of the system.

---

# Page: Instruction Decoders

# Instruction Decoders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decoder-x86_64/src/long_mode/display.rs](decoder-x86_64/src/long_mode/display.rs)
- [decoder-x86_64/src/long_mode/mod.rs](decoder-x86_64/src/long_mode/mod.rs)
- [decoder-x86_64/src/protected_mode/display.rs](decoder-x86_64/src/protected_mode/display.rs)
- [decoder-x86_64/src/protected_mode/mod.rs](decoder-x86_64/src/protected_mode/mod.rs)
- [decoder/src/lib.rs](decoder/src/lib.rs)

</details>



The Instruction Decoders system provides the core functionality for parsing binary machine code instructions from various CPU architectures. This subsystem is responsible for transforming raw bytes from a binary file into structured instruction objects that can be analyzed, displayed, and processed by other components of BiTE. 

For information about the processor system that uses these decoders, see [Processor System](#2.1).

## Architecture Overview

The decoder system uses a trait-based architecture that allows for a consistent interface across multiple CPU architectures while permitting architecture-specific implementations. This design makes it easy to extend BiTE with new architecture support while reusing common infrastructure.

### Instruction Decoder Architecture

```mermaid
classDiagram
    class Decodable {
        <<trait>>
        +type Instruction: Decoded
        +decode(reader: &mut Reader) -> Result
        +max_width() -> usize
    }
    
    class Decoded {
        <<trait>>
        +width() -> usize
        +tokens(symbols: &Index) -> Vec~Token~
        +update_rel_addrs(addr, prev_inst)
    }
    
    class Reader {
        -start: *const u8
        -position: *const u8
        -end: *const u8
        -mark: *const u8
        +next() -> Option~u8~
        +mark()
        +offset() -> usize
    }
    
    class ToTokens {
        <<trait>>
        +tokenize(stream, symbols)
    }
    
    class X86_64Decoder {
        +decode(reader) -> Result
    }
    
    class ARMDecoder {
        +decode(reader) -> Result
    }
    
    class RISCVDecoder {
        +decode(reader) -> Result
    }
    
    class MIPSDecoder {
        +decode(reader) -> Result
    }
    
    Decodable <|.. X86_64Decoder
    Decodable <|.. ARMDecoder
    Decodable <|.. RISCVDecoder
    Decodable <|.. MIPSDecoder
    
    Decoded --|> ToTokens
    
    X86_64Decoder --> "X86_64Instruction"
    ARMDecoder --> "ARMInstruction"
    RISCVDecoder --> "RISCVInstruction"
    MIPSDecoder --> "MIPSInstruction"
```

Sources: [decoder/src/lib.rs:59-78]()

## Core Decoding Framework

The core framework provides the shared interfaces and utilities needed by all architecture-specific decoders.

### Decoder Traits

The decoder system is built around two primary traits:

1. **Decodable**: Implemented by architecture-specific decoder types. Provides methods to decode instruction bytes into structured instruction objects.

2. **Decoded**: Implemented by architecture-specific instruction types. Defines properties and behaviors that all decoded instructions must provide.

```mermaid
flowchart TD
    A["Input Binary"] --> B["Reader~bytes~"]
    B --> C["Decoder.decode()"]
    
    C --> D{"Success?"}
    D -->|"Yes"| E["Instruction Object"]
    D -->|"No"| F["Error"]
    
    E --> G["Tokenization"]
    G --> H["Display"]
    
    subgraph "Decodable Trait"
        C
    end
    
    subgraph "Decoded Trait"
        E --> I["width()"]
        E --> J["tokenize()"]
        E --> K["update_rel_addrs()"]
    end
```

The key traits are defined in the decoder crate:

- **Decodable**: A trait that defines how to decode binary instructions
  ```rust
  pub trait Decodable {
      type Instruction: Decoded;
      fn decode(&self, reader: &mut Reader) -> Result<Self::Instruction, Error>;
      fn max_width(&self) -> usize;
  }
  ```

- **Decoded**: A trait that defines properties and behaviors of decoded instructions
  ```rust
  pub trait Decoded: ToTokens {
      fn width(&self) -> usize;
      fn tokens(&self, symbols: &Index) -> Vec<Token>;
      fn update_rel_addrs(&mut self, addr: usize, prev_inst: Option<&Self>);
  }
  ```

- **ToTokens**: A trait for converting instructions to display tokens
  ```rust
  pub trait ToTokens {
      fn tokenize(&self, stream: &mut TokenStream, symbols: &Index);
  }
  ```

Sources: [decoder/src/lib.rs:59-71](), [decoder/src/lib.rs:73-78]()

### Reader Implementation

The `Reader` struct provides a safe and efficient way to read binary data while decoding instructions. It maintains internal pointers to manage the current position, marking positions for later reference, and handling buffer bounds.

```mermaid
classDiagram
    class Reader {
        -start: *const u8
        -position: *const u8
        -end: *const u8
        -mark: *const u8
        +new(data: &[u8]) -> Reader
        +next() -> Option~u8~
        +next_n(buf: &mut [u8]) -> Option~()~
        +mark()
        +offset() -> usize
        +total_offset() -> usize
    }
```

Key methods of the `Reader` include:
- `next()`: Retrieve the next byte from the input stream
- `mark()`: Mark the current position for later reference
- `offset()`: Determine how many bytes were consumed since the last mark

Sources: [decoder/src/lib.rs:80-158]()

### Error Handling

The decoder framework includes a robust error handling system to gracefully handle unexpected or invalid instruction encodings.

```mermaid
classDiagram
    class Error {
        +kind: ErrorKind
        -size: u8
        +new(kind: ErrorKind, size: usize) -> Self
        +size() -> usize
    }
    
    class ErrorKind {
        <<enum>>
        InvalidOpcode
        InvalidOperand
        InvalidPrefixes
        InvalidRegister
        ExhaustedInput
        TooLong
        IncompleteDecoder
        Incomplete
        Nonconforming
        Undefined
        Unpredictable
    }
    
    Error *-- ErrorKind
```

The error system categorizes decoding errors into specific kinds, helping tools understand exactly what went wrong during decoding.

Sources: [decoder/src/lib.rs:8-57]()

## Architecture-Specific Decoders

The framework supports multiple CPU architectures through specialized decoders. Each architecture implements the common interfaces while handling its unique instruction encoding.

### x86_64 Decoder

The x86_64 decoder handles both 32-bit (protected mode) and 64-bit (long mode) x86 instructions.

```mermaid
classDiagram
    class Instruction {
        +regs[]: RegSpec
        +opcode: Opcode
        +operand_count: u8
        +operands[]: OperandSpec
        +width(): usize
        +opcode(): Opcode
        +operand(idx): Operand
    }
    
    class RegSpec {
        +num: u8
        +bank: RegisterBank
        +class(): RegisterClass
        +width(): u8
        +name(): &'static str
    }
    
    class Operand {
        <<enum>>
        +ImmediateI8(i8)
        +ImmediateU8(u8)
        +Register(RegSpec)
        +DisplacementU32(u32)
        +DisplacementU64(u64)
        +RegDeref(RegSpec)
        +RegDisp(RegSpec, i32)
        +...
    }
    
    class Opcode {
        <<enum>>
        +ADD
        +SUB
        +MOV
        +CALL
        +JMP
        +...
    }
    
    Instruction *-- "1..n" RegSpec
    Instruction o-- "1" Opcode
    Instruction o-- "0..n" Operand
    Operand o-- RegSpec
```

The x86_64 decoder handles the complex encoding of x86 instructions, including prefixes, operand decoding, and instruction validation.

Sources: [decoder-x86_64/src/long_mode/mod.rs:359-486](), [decoder-x86_64/src/protected_mode/mod.rs:304-396]()

### Register Specifications

Each architecture has a specific system for representing CPU registers. The `RegSpec` structure encapsulates register information, including:

- Register number
- Register bank/class (e.g., general purpose, floating point, vector)
- Register width and properties

```mermaid
classDiagram
    class RegSpec {
        +num: u8
        +bank: RegisterBank
        +num() -> u8
        +class() -> RegisterClass
        +name() -> &'static str
        +width() -> u8
    }
    
    class RegisterClass {
        +kind: RegisterBank
        +name() -> &'static str
        +width() -> u8
    }
    
    class RegisterBank {
        <<enum>>
        +Q, D, W, B, rB
        +CR, DR, S
        +X, Y, Z
        +ST, MM, K
        +RIP, EIP, RFlags, EFlags
    }
    
    RegSpec *-- RegisterBank
    RegisterClass *-- RegisterBank
```

The x86_64 implementation has a rich set of registers across multiple classes, including general-purpose registers, segment registers, vector registers, and special-purpose registers.

Sources: [decoder-x86_64/src/long_mode/mod.rs:30-348](), [decoder-x86_64/src/protected_mode/mod.rs:30-291]()

## Instruction Representation

Each decoded instruction is represented as a structured object with properties like:

- Opcode: The specific operation to be performed
- Operands: The data or registers the instruction operates on
- Width: The size of the instruction in bytes
- Machine-specific flags and prefixes

### Operands System

Operands represent the arguments to machine instructions and can take many forms depending on the architecture.

```mermaid
classDiagram
    class Operand {
        <<enum>>
        +ImmediateI8(i8)
        +ImmediateU8(u8)
        +ImmediateI16(i16)
        +ImmediateU16(u16)
        +ImmediateI32(i32)
        +ImmediateI64(i64)
        +Register(RegSpec)
        +RegDeref(RegSpec)
        +RegDisp(RegSpec, i32)
        +RegIndexBaseScaleDisp(RegSpec, RegSpec, u8, i32)
        +...
        +is_memory() -> bool
        +width() -> Option~u8~
    }
    
    class OperandTokenization {
        +tokenize(stream, symbols, imm_override)
        +tokenize_symbolic(stream, symbols, addr) -> bool
    }
    
    Operand -- OperandTokenization
```

The operand system is particularly rich in the x86 architecture, supporting complex addressing modes like base+index+scale+displacement.

Sources: [decoder-x86_64/src/long_mode/mod.rs:359-814](), [decoder-x86_64/src/protected_mode/mod.rs:304-756]()

## Tokenization and Display

The decoder system includes functionality to convert decoded instructions into displayable tokens, including support for resolving symbolic addresses and formatting with appropriate syntax.

```mermaid
flowchart TD
    A["Decoded Instruction"] --> B["tokenize()"]
    B --> C["TokenStream"]
    
    C --> D{"Memory Operand?"}
    D -->|"Yes"| E["Format [reg+offset]"]
    D -->|"No"| F["Format based on type"]
    
    F --> G{"Immediate Value?"}
    G -->|"Yes"| H["Try symbolic resolution"]
    G -->|"No"| I["Format as register/etc."]
    
    H --> J{"Symbol Found?"}
    J -->|"Yes"| K["Show symbol name"]
    J -->|"No"| L["Show hex value"]
    
    E --> M["Final TokenStream"]
    K --> M
    L --> M
    I --> M
```

The tokenization system converts instructions into a stream of styled tokens that can be rendered in the UI, with support for:

- Syntax highlighting
- Symbol resolution (converting addresses to function/variable names)
- Architecture-specific formatting conventions

Sources: [decoder-x86_64/src/long_mode/display.rs:262-712](), [decoder-x86_64/src/protected_mode/display.rs:254-661]()

### Hex Encoding

The decoder implements efficient methods for formatting immediate values and addresses as hexadecimal strings:

- `encode_hex`: For signed integer values
- `encode_uhex`: For unsigned integer values

These functions generate hexadecimal representations with appropriate prefixes and padding.

Sources: [decoder/src/lib.rs:182-264]()

## Integration with BiTE

The instruction decoders play a critical role in BiTE's binary analysis pipeline:

```mermaid
flowchart LR
    A["Binary File"] --> B["File Format Detection"]
    B --> C["Section Extraction"]
    C --> D["Architecture Detection"]
    
    D --> E["Select Appropriate Decoder"]
    E --> F["Decode Instructions"]
    F --> G["Build Instruction Map"]
    G --> H["Create Code Blocks"]
    H --> I["Tokenize for Display"]
    I --> J["Render in GUI"]
    
    subgraph "Instruction Decoders System"
        E
        F
        G
    end
```

The decoded instructions feed into the higher-level analysis components of BiTE, enabling features like:

- Disassembly listings
- Control flow analysis
- Cross-references
- Function identification

## Supporting New Architectures

To add support for a new CPU architecture, implement the following components:

1. Create a new decoder crate that implements the `Decodable` trait
2. Define instruction, operand, and register types specific to the architecture
3. Implement the `Decoded` trait for the instruction type
4. Add appropriate display/tokenization functionality
5. Integrate with architecture detection in the processor system

The modular design makes it straightforward to extend BiTE with support for additional architectures while maintaining a consistent user experience.

Sources: [decoder/src/lib.rs:73-78]()

---

# Page: Decoder Framework

# Decoder Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decoder-mips/src/tests.rs](decoder-mips/src/tests.rs)
- [decoder-riscv/src/tests.rs](decoder-riscv/src/tests.rs)
- [decoder-x86_64/src/long_mode/tests/evex_generated.rs](decoder-x86_64/src/long_mode/tests/evex_generated.rs)
- [decoder-x86_64/src/long_mode/tests/mod.rs](decoder-x86_64/src/long_mode/tests/mod.rs)
- [decoder-x86_64/src/protected_mode/tests/evex_generated.rs](decoder-x86_64/src/protected_mode/tests/evex_generated.rs)
- [decoder-x86_64/src/protected_mode/tests/mod.rs](decoder-x86_64/src/protected_mode/tests/mod.rs)
- [decoder/src/lib.rs](decoder/src/lib.rs)

</details>



The Decoder Framework provides the foundation for binary instruction decoding in BiTE. It defines a set of traits, structures, and utilities that enable architecture-specific decoders (such as x86_64, ARM, RISC-V, and MIPS) to share common functionality while implementing their specific instruction set architectures. For information about specific architecture implementations, see [x86/x86_64 Decoder](#3.2), [ARM/AArch64 Decoder](#3.3), and [RISC-V and MIPS Decoders](#3.4).

Sources: [decoder/src/lib.rs:1-5]()

## Core Components

The Decoder Framework consists of three key traits that form the basis of the decoding pipeline:

```mermaid
classDiagram
    class ToTokens {
        <<trait>>
        +tokenize(stream: &mut TokenStream, symbols: &Index)
    }
    
    class Decoded {
        <<trait>>
        +width() -> usize
        +tokens(symbols: &Index) -> Vec<Token>
        +update_rel_addrs(addr: usize, prev_inst: Option<&Self>)
    }
    
    class Decodable {
        <<trait>>
        +type Instruction: Decoded
        +decode(reader: &mut Reader) -> Result<Self::Instruction, Error>
        +max_width() -> usize
    }
    
    class Error {
        +kind: ErrorKind
        -size: u8
        +new(kind: ErrorKind, size: usize) -> Self
        +size() -> usize
    }
    
    class ErrorKind {
        <<enum>>
        +InvalidOpcode
        +InvalidOperand
        +InvalidPrefixes
        +InvalidRegister
        +ExhaustedInput
        +TooLong
        +IncompleteDecoder
        +Incomplete
        +Nonconforming
        +Undefined
        +Unpredictable
    }
    
    class Reader {
        -start: *const u8
        -position: *const u8
        -end: *const u8
        -mark: *const u8
        +new(data: &[u8]) -> Self
        +next() -> Option<u8>
        +next_n(buf: &mut [u8]) -> Option<()>
        +mark()
        +offset() -> usize
        +total_offset() -> usize
    }
    
    Decoded --|> ToTokens
    Decodable --> Decoded : "produces"
    Decodable --> Reader : "uses"
    Decodable --> Error : "may return"
```

Title: Decoder Framework Class Diagram

Sources: [decoder/src/lib.rs:59-78](), [decoder/src/lib.rs:7-57](), [decoder/src/lib.rs:80-157]()

### ToTokens Trait

The `ToTokens` trait is the most fundamental trait in the framework. It defines how decoded instructions are transformed into a stream of tokens for display or analysis:

```rust
pub trait ToTokens {
    fn tokenize(&self, stream: &mut TokenStream, symbols: &Index);
}
```

This trait is used by both the `Decoded` trait and by architecture-specific instruction implementations to create a standardized representation of instructions.

Sources: [decoder/src/lib.rs:59-61]()

### Decoded Trait

The `Decoded` trait represents a decoded instruction. It extends `ToTokens` and adds methods for determining the instruction's width, obtaining tokenized representations, and updating relative addresses:

```rust
pub trait Decoded: ToTokens {
    fn width(&self) -> usize;
    fn tokens(&self, symbols: &Index) -> Vec<Token> {
        let mut stream = TokenStream::new();
        self.tokenize(&mut stream, symbols);
        stream.inner
    }
    fn update_rel_addrs(&mut self, addr: usize, prev_inst: Option<&Self>);
}
```

All architecture-specific instruction representations implement this trait to provide a consistent interface for the rest of the BiTE system.

Sources: [decoder/src/lib.rs:63-71]()

### Decodable Trait

The `Decodable` trait defines the interface for components that can decode instructions from a binary stream:

```rust
pub trait Decodable {
    type Instruction: Decoded;
    
    fn decode(&self, reader: &mut Reader) -> Result<Self::Instruction, Error>;
    fn max_width(&self) -> usize;
}
```

Each architecture decoder (x86_64, ARM, RISC-V, MIPS) implements this trait to provide architecture-specific instruction decoding capability.

Sources: [decoder/src/lib.rs:73-78]()

### Reader

The `Reader` struct manages binary data reading operations during the decoding process:

```rust
pub struct Reader<'data> {
    start: *const u8,
    position: *const u8,
    end: *const u8,
    mark: *const u8,
    _marker: core::marker::PhantomData<&'data [u8]>,
}
```

Key methods include:
- `next()`: Reads the next byte from the stream
- `next_n()`: Reads multiple bytes at once
- `mark()`: Sets a marker at the current position for offset calculations
- `offset()`: Computes the offset from the last marked position
- `total_offset()`: Computes the offset from the start of the stream

Sources: [decoder/src/lib.rs:80-157]()

### Error Handling

The framework includes a comprehensive error handling system through the `Error` and `ErrorKind` types. These allow decoders to report specific issues encountered during the decoding process.

```rust
pub struct Error {
    pub kind: ErrorKind,
    size: u8,
}

pub enum ErrorKind {
    InvalidOpcode,
    InvalidOperand,
    InvalidPrefixes,
    InvalidRegister,
    ExhaustedInput,
    TooLong,
    IncompleteDecoder,
    Incomplete,
    Nonconforming,
    Undefined,
    Unpredictable,
}
```

Sources: [decoder/src/lib.rs:7-57]()

## Decoding Process

The decoding process in BiTE follows a consistent pattern across all supported architectures. The following diagram illustrates how binary data flows through the decoding components:

```mermaid
flowchart LR
    Binary["Binary Data"] --> Reader
    
    subgraph "Decoder Framework"
        Reader --> |"bytes"| Decodable
        Decodable --> |"decode()"| Result
        Result --> |"Ok"| Instruction["Instruction: Decoded"]
        Result --> |"Err"| DecodingError["Error"]
        
        Instruction --> |"tokenize()"| TokenStream
        Instruction --> |"width()"| InstructionSize["Instruction Size"]
        Instruction --> |"update_rel_addrs()"| RelativeAddrs["Update Relative Addresses"]
    end
    
    TokenStream --> Display["Display/UI"]
    InstructionSize --> Analysis["Analysis"]
    RelativeAddrs --> Analysis
```

Title: Instruction Decoding Process Flow

Sources: [decoder/src/lib.rs:63-71](), [decoder/src/lib.rs:73-78](), [decoder/src/lib.rs:80-157]()

The key steps in the decoding process are:

1. A `Reader` is created with the binary data to be decoded.
2. The architecture-specific decoder (implementing `Decodable`) uses the reader to fetch bytes and decode an instruction.
3. If successful, a decoded instruction is returned (implementing `Decoded`).
4. The decoded instruction can be tokenized for display, provide its size, or update relative addresses.
5. If unsuccessful, an `Error` with a specific `ErrorKind` is returned.

The following example shows a typical decoding pattern used in the test files:

```rust
let mut reader = decoder::Reader::new(bytes);
let decoder = architecture_specific::Decoder::default();
let symbols = debugvault::Index::default();

match decoder.decode(&mut reader) {
    Ok(instruction) => {
        let mut stream = tokenizing::TokenStream::new();
        instruction.tokenize(&mut stream, &symbols);
        // Use the tokenized instruction...
    }
    Err(error) => {
        // Handle the error...
    }
}
```

Sources: [decoder-mips/src/tests.rs:5-20](), [decoder-riscv/src/tests.rs:65-87](), [decoder-x86_64/src/protected_mode/tests/evex_generated.rs:25-65]()

## Integration with BiTE

The Decoder Framework plays a central role in BiTE's binary analysis capabilities. It sits between the binary format parsers and the visualization system, enabling the extraction of meaningful instruction information from raw binary data.

```mermaid
graph TB
    BinaryFile[("Binary File")] --> Parser["Object File Parser"]
    Parser --> DetectArch["Architecture Detection"]
    
    subgraph "Decoder Framework"
        direction LR
        DetectArch --> |"x86_64"| X64Decoder["x86_64 Decoder"]
        DetectArch --> |"ARM"| ARMDecoder["ARM Decoder"]
        DetectArch --> |"RISC-V"| RISCVDecoder["RISC-V Decoder"]
        DetectArch --> |"MIPS"| MIPSDecoder["MIPS Decoder"]
        
        X64Decoder --> |"implements"| DecodableTrait["Decodable Trait"]
        ARMDecoder --> |"implements"| DecodableTrait
        RISCVDecoder --> |"implements"| DecodableTrait
        MIPSDecoder --> |"implements"| DecodableTrait
        
        DecodableTrait --> |"produces"| DecodedInstructions["Decoded Instructions"]
    end
    
    DecodedInstructions --> TokenStream["Token Stream"]
    TokenStream --> Tokenization["Tokenization"]
    Tokenization --> Display["Display in GUI"]
    
    DecodedInstructions --> BlockParsing["Block Parsing"]
    BlockParsing --> Blocks["Blocks"]
    Blocks --> Analysis["Analysis"]
```

Title: Decoder Framework in BiTE Architecture

Sources: [decoder/src/lib.rs:59-78]()

Each architecture-specific decoder implements the `Decodable` trait, allowing BiTE to handle multiple architectures through a unified interface. When binary data is loaded, the system:

1. Detects the architecture
2. Selects the appropriate decoder
3. Uses the decoder to transform binary data into structured instruction representations
4. Passes the decoded instructions to other components for display and analysis

## Utility Functions

The Decoder Framework also provides utility functions for data representation, particularly for working with hexadecimal values:

- `encode_hex(imm: i64) -> String`: Encodes a signed 64-bit integer as a hexadecimal string with "0x" prefix
- `encode_uhex(imm: u64) -> String`: Encodes an unsigned 64-bit integer as a hexadecimal string with "0x" prefix

These functions are optimized for performance and are used throughout BiTE for consistent representation of numeric values.

Sources: [decoder/src/lib.rs:182-264]()

## Testing the Framework

The framework includes a comprehensive test suite that verifies both the common components and the architecture-specific implementations. Tests typically:

1. Create a `Reader` with test bytes
2. Use an architecture-specific decoder to decode instructions
3. Tokenize the instructions
4. Verify that the tokenized output matches expected values

These tests help ensure that all decoders correctly implement the framework interfaces and produce accurate instruction representations.

Sources: [decoder-mips/src/tests.rs:1-46](), [decoder-riscv/src/tests.rs:1-899](), [decoder-x86_64/src/protected_mode/tests/evex_generated.rs:1-1134](), [decoder-x86_64/src/long_mode/tests/mod.rs:1-596]()

## Summary

The Decoder Framework forms the backbone of BiTE's instruction decoding capabilities. Through its traits, structures, and utilities, it provides:

1. A consistent interface for architecture-specific decoders
2. Efficient binary data reading with the `Reader` class
3. Standardized error handling
4. A unified approach to instruction representation and tokenization

These components work together to enable BiTE's multi-architecture binary analysis capabilities, bridging the gap between raw binary data and meaningful instruction representations that can be displayed and analyzed.

---

# Page: x86/x86_64 Decoder

# x86/x86_64 Decoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decoder-x86_64/src/long_mode/display.rs](decoder-x86_64/src/long_mode/display.rs)
- [decoder-x86_64/src/long_mode/mod.rs](decoder-x86_64/src/long_mode/mod.rs)
- [decoder-x86_64/src/protected_mode/display.rs](decoder-x86_64/src/protected_mode/display.rs)
- [decoder-x86_64/src/protected_mode/mod.rs](decoder-x86_64/src/protected_mode/mod.rs)

</details>



## Overview

The x86/x86_64 Decoder is a core component of BiTE's binary analysis system, responsible for parsing raw binary instruction bytes and transforming them into structured representations of x86 and x86_64 instructions. This component handles the complex encoding schemes of the x86 instruction set, including operand decoding, register identification, and instruction classification.

This document details the architecture and implementation of the decoder, focusing on how it processes both 32-bit (x86) and 64-bit (x86_64) instruction formats. For information about the general decoder framework, see [Decoder Framework](#3.1), and for other architecture-specific decoders, see [ARM/AArch64 Decoder](#3.3) and [RISC-V and MIPS Decoders](#3.4).

## Architecture

The decoder is implemented as two parallel modules - one for 32-bit protected mode (x86) and another for 64-bit long mode (x86_64). Both share similar internal structures but are optimized for their respective instruction set variants.

```mermaid
flowchart TD
    subgraph "x86/x86_64 Decoder"
        Reader["Reader"] --> Decoder["Decoder"]
        Decoder --> |decode| Instruction["Instruction"]
        Instruction --> |tokenize| TokenStream["Token Stream"]
    end

    subgraph "Instruction Components"
        OperandSpec["OperandSpec"]
        Operand["Operand"]
        RegSpec["RegSpec"]
        RegisterBank["RegisterBank"]
        RegisterClass["RegisterClass"]
        Opcode["Opcode"]
        Prefixes["Prefixes"]
        
        Instruction -.- OperandSpec
        Instruction -.- Opcode
        Instruction -.- Prefixes
        OperandSpec --> Operand
        Operand -.- RegSpec
        RegSpec -.- RegisterBank
        RegSpec --> RegisterClass
    end
```

Sources: [decoder-x86_64/src/long_mode/mod.rs:13-1083](), [decoder-x86_64/src/protected_mode/mod.rs:13-1002]()

### Key Components

1. **Reader**: Provides a byte-level view of the binary data being decoded.
2. **Decoder**: The main decoding engine with architecture-specific implementation.
3. **Instruction**: A complete decoded instruction with opcode, operands, and metadata.
4. **RegSpec**: Represents a register, including its type and index.
5. **Operand**: Represents various operand types (registers, immediates, memory references).
6. **TokenStream**: Used for displaying/formatting the decoded instruction.

## Register Representation

The decoder uses a sophisticated register representation system to handle the diverse register types in x86/x86_64 architecture.

```mermaid
classDiagram
    class RegSpec {
        +num: u8
        +bank: RegisterBank
        +num() u8
        +class() RegisterClass
        +name() str
        +width() u8
    }
    
    class RegisterClass {
        +kind: RegisterBank
        +name() str
        +width() u8
    }
    
    RegSpec --> RegisterClass
    RegisterClass --> RegisterBank
    
    class RegisterBank {
        <<enumeration>>
        Q
        D
        W
        B
        rB
        CR
        DR
        S
        X
        Y
        Z
        ST
        MM
        K
        EIP/RIP
        EFlags/RFlags
    }
```

Sources: [decoder-x86_64/src/long_mode/mod.rs:30-347](), [decoder-x86_64/src/protected_mode/mod.rs:30-291]()

The register system is organized as follows:

- **RegSpec**: The main register type that combines:
  - `num`: The register number (index)
  - `bank`: The register bank (type/class)
  
- **RegisterBank**: An enumeration of all possible register types:
  - General-purpose registers (byte, word, dword, qword)
  - SIMD registers (XMM, YMM, ZMM)
  - Control registers
  - Debug registers
  - Segment registers
  - Special registers (flags, instruction pointer)

- **RegisterClass**: A wrapper around RegisterBank that provides utility methods:
  - Getting the register width
  - Getting a human-readable name

The system is flexible enough to represent all x86/x86_64 registers, including:
- General purpose registers (RAX/EAX/AX/AL, etc.)
- Extended registers (R8-R15 and variants)
- SIMD registers (XMM, YMM, ZMM)
- Legacy FPU registers (ST(0)-ST(7))
- Control and debug registers
- Special registers (RIP/EIP, RFLAGS/EFLAGS)

## Operand System

The decoder represents instruction operands through a sophisticated type system that captures the complexity of x86/x86_64 addressing modes.

```mermaid
flowchart TD
    subgraph "Operand Types"
        direction TB
        Imm["Immediate Values"] --> |types| ImmTypes["ImmediateI8/U8\nImmediateI16/U16\nImmediateI32/U32\nImmediateI64/U64"]
        Reg["Register Operands"] --> |types| RegTypes["Register\nRegisterMaskMerge\nRegisterMaskMergeSae"]
        Mem["Memory Operands"] --> |types| MemTypes["DisplacementU32/U64\nRegDeref\nRegDisp\nRegScale\nRegIndexBase\nRegIndexBaseDisp\nRegScaleDisp\nRegIndexBaseScale\nRegIndexBaseScaleDisp"]
        AVX["AVX-512 Extensions"] --> |types| AVXTypes["*Masked variants"]
    end

    subgraph "Internal Representation"
        direction TB
        OperandSpec["OperandSpec\n(compact internal enum)"]
        Operand["Operand\n(public-facing enum)"]
        
        OperandSpec --> |from_spec| Operand
    end
```

Sources: [decoder-x86_64/src/long_mode/mod.rs:365-814](), [decoder-x86_64/src/protected_mode/mod.rs:304-756]()

### Operand Types

The operand system handles the following types:

1. **Immediate Values**: Constants embedded in the instruction
   - Different sizes: 8-bit, 16-bit, 32-bit, 64-bit
   - Both signed and unsigned variants

2. **Register Operands**: Direct register references
   - Basic register references
   - AVX-512 extended formats with masking and merging options

3. **Memory Operands**: References to memory locations
   - Simple displacements
   - Register dereferences
   - Base + displacement
   - Base + index
   - Base + index + displacement
   - Base + index × scale
   - Base + index × scale + displacement
   - AVX-512 variants with mask registers

The decoder uses a two-stage system for representing operands:

1. **OperandSpec**: A compact internal representation used during decoding
2. **Operand**: A comprehensive public-facing enum with full information

The conversion from OperandSpec to Operand happens via the `from_spec` method, which constructs the full operand representation based on the instruction context.

## Instruction Decoding Process

The x86/x86_64 decoder processes binary instructions through a multi-stage pipeline:

```mermaid
flowchart LR
    RawBytes["Raw Bytes"] --> Reader["Reader"]
    Reader --> |"parse prefixes"| Prefixes["Instruction Prefixes"]
    Prefixes --> |"decode opcode"| Opcode["Opcode"]
    Opcode --> |"parse ModR/M"| ModRM["ModR/M Byte"]
    ModRM --> |"decode operands"| Operands["Operand Specs"]
    Operands --> |"construct"| Instruction["Complete Instruction"]
    Instruction --> |"from_spec"| FullOperands["Full Operands"]
```

Sources: [decoder-x86_64/src/long_mode/mod.rs:7-17](), [decoder-x86_64/src/protected_mode/mod.rs:7-17]()

The decoder handles several complex aspects of x86 instruction format:

1. **Prefixes**: Including REX prefixes in x86_64, segment overrides, operand-size overrides, and VEX/EVEX prefixes for SIMD instructions

2. **Opcode Decoding**: Handling the complex x86 opcode space, including:
   - One and two-byte opcodes
   - Three-byte opcodes (0F 38 xx, 0F 3A xx)
   - Opcode extensions via ModR/M.reg field

3. **ModR/M and SIB Bytes**: Parsing the ModR/M byte to determine:
   - Register operands
   - Memory addressing modes
   - SIB (Scale-Index-Base) byte interpretation for complex addressing

4. **Displacement and Immediate Fields**: Extracting immediate values and memory displacements of various sizes

The decoder is capable of handling the full x86/x86_64 instruction set, including:
- Legacy instructions
- SSE/SSE2/SSE3/SSE4 instructions
- AVX/AVX2 instructions
- AVX-512 instructions
- Special instructions (SYSCALL, SYSENTER, etc.)

## Display and Tokenization

The decoder includes a sophisticated display system that converts decoded instructions into readable text representations.

```mermaid
flowchart TD
    Instruction["Instruction"] --> |"tokenize"| TokenStream["Token Stream"]
    
    subgraph "Tokenization Components"
        OpTokenizer["Opcode Tokenization"]
        OperandTokenizer["Operand Tokenization"]
        RegTokenizer["Register Name Resolution"]
        SymbolResolver["Symbol Resolution"]
        
        TokenStream --> OpTokenizer
        TokenStream --> OperandTokenizer
        OperandTokenizer --> RegTokenizer
        OperandTokenizer --> SymbolResolver
    end
    
    TokenStream --> FinalDisplay["Formatted Display"]
```

Sources: [decoder-x86_64/src/long_mode/display.rs:193-1633](), [decoder-x86_64/src/protected_mode/display.rs:193-1633]()

Key aspects of the display system:

1. **Register Names**: Stored in a lookup table that maps register indices to human-readable names
   ```
   "rax", "rcx", "rdx", "rbx", "rsp", "rbp", "rsi", "rdi", "r8", "r9"...
   ```

2. **Opcode Names**: Stored in a mnemonic table that maps opcode enum values to instruction names
   ```
   "add", "or", "adc", "sbb", "and", "xor", "sub", "cmp"...
   ```

3. **Operand Formatting**: Specialized formatting for different operand types:
   - Register operands: e.g., `rax`, `xmm0`
   - Immediate values: e.g., `0x1234`
   - Memory operands: e.g., `[rax + rcx*4 + 0x20]`
   - AVX-512 extensions: e.g., `zmm0{k1}{z}{sae}`

4. **Symbol Resolution**: Ability to replace raw addresses with symbolic names from debug information

## x86 vs x86_64 Differences

The decoder maintains separate implementations for 32-bit (x86) and 64-bit (x86_64) modes, with key differences:

| Feature | x86 (Protected Mode) | x86_64 (Long Mode) |
|---------|----------------------|-------------------|
| Register width | 32-bit (EAX, EBX, etc.) | 64-bit (RAX, RBX, etc.) |
| Extended registers | Not available | R8-R15 and derivatives |
| REX prefixes | Not used | Used for register extension |
| Address size | 32-bit max | 64-bit |
| Instruction pointer | EIP | RIP |
| Flags register | EFLAGS | RFLAGS |
| Default operand size | 32-bit | 32-bit (requires REX.W for 64-bit) |

Sources: [decoder-x86_64/src/long_mode/mod.rs:226-248](), [decoder-x86_64/src/protected_mode/mod.rs:226-241]()

## Handling Advanced Features

The decoder includes comprehensive support for modern x86 instruction set extensions:

### SIMD Extensions

- **SSE/SSE2/SSE3/SSE4**: XMM registers and operations
- **AVX/AVX2**: YMM registers and VEX-encoded instructions
- **AVX-512**: ZMM registers, mask registers (k0-k7), and EVEX-encoded instructions

### AVX-512 Specific Features

```mermaid
classDiagram
    class AVX512Features {
        Mask registers (k0-k7)
        Masking operations
        Zeroing/Merging mode
        Static rounding mode
        Broadcast/Embedded broadcast
        Compressed displacements
    }
    
    class MergeMode {
        <<enumeration>>
        Merge
        Zero
    }
    
    class SaeMode {
        <<enumeration>>
        RoundNearest
        RoundDown
        RoundUp
        RoundZero
    }
    
    AVX512Features --> MergeMode
    AVX512Features --> SaeMode
```

Sources: [decoder-x86_64/src/long_mode/mod.rs:545-590](), [decoder-x86_64/src/protected_mode/mod.rs:465-504]()

The decoder handles complex AVX-512 features including:
- Mask register operations with merging/zeroing semantics
- SAE (Suppress All Exceptions) modes
- Custom rounding modes
- Complex operand combinations with masking

## Conclusion

The x86/x86_64 decoder is a sophisticated component that handles the complex instruction encoding of the x86 architecture family. By providing a structured representation of instructions, it enables BiTE to perform detailed analysis of x86 and x86_64 binaries. The decoder's modular design allows it to handle both 32-bit and 64-bit variants while sharing common code where appropriate.

---

# Page: ARM/AArch64 Decoder

# ARM/AArch64 Decoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decoder-arm/src/armv7.rs](decoder-arm/src/armv7.rs)
- [decoder-arm/src/armv8/a64.rs](decoder-arm/src/armv8/a64.rs)

</details>



The ARM/AArch64 Decoder is a component of the BiTE binary analysis tool responsible for decoding ARM and AArch64 (ARM 64-bit) instructions from binary data. This decoder handles both 32-bit ARM (ARMv7 and earlier) and 64-bit ARM (ARMv8/AArch64) instruction sets, supporting various instruction formats, encodings, and special features of the architecture. For information about other architecture decoders, see [Decoder Framework](#3.1) and [x86/x86_64 Decoder](#3.2).

## Overview

The ARM/AArch64 Decoder implements the `Decodable` trait from the decoder framework, providing functionality to decode raw binary data into structured instruction representations. It handles:

- 32-bit ARM instructions (ARMv7 and earlier)
- 16-bit and 32-bit Thumb instructions (compact encoding for ARMv7)
- 32-bit AArch64 instructions (ARMv8)

The decoder also handles instruction aliasing, condition codes, and specialized instruction transformations that make the disassembly more readable for humans.

```mermaid
flowchart TD
    BinaryData["Binary Data"] --> Reader["Reader Object"]
    Reader --> DecoderSelection["Decoder Selection"]
    DecoderSelection -->|ARMv7 & Earlier| ARMv7Decoder["ARMv7/Thumb Decoder"]
    DecoderSelection -->|ARMv8/AArch64| AArch64Decoder["AArch64 Decoder"]
    ARMv7Decoder --> InstructionObject["ARM Instruction Object"]
    AArch64Decoder --> InstructionObject
    InstructionObject --> Tokenization["Instruction Tokenization"]
    Tokenization --> DisplayOutput["Formatted Display Output"]
```

Sources: [decoder-arm/src/armv7.rs:2822-2836](), [decoder-arm/src/armv8/a64.rs:222-228]()

## Architecture Components

The ARM/AArch64 Decoder is organized into two main components:

1. **ARMv7 Decoder**: Handles 32-bit ARM and Thumb instructions for ARMv7 and earlier
2. **AArch64 Decoder**: Handles 64-bit ARM instructions for ARMv8/AArch64

Both decoders implement the `Decodable` trait from the decoder framework, which provides a common interface for all architecture decoders in BiTE.

```mermaid
classDiagram
    class Decodable {
        <<trait>>
        +type Instruction: Decoded
        +decode(reader: &mut Reader) -> Result<Self::Instruction, Error>
        +max_width() -> usize
    }
    
    class Decoded {
        <<trait>>
        +width() -> usize
        +tokenize(symbols: &Index) -> Vec<Token>
        +update_rel_addrs(addr: usize, prev_inst: Option<&Self>)
    }
    
    class AArch64Instruction {
        +opcode: Opcode
        +operands: [Operand; 4]
        +tokenize(stream: &TokenStream, symbols: &Index)
        +update_rel_addrs(addr: usize, prev_inst: Option<&Self>)
    }
    
    class ARMv7Instruction {
        +condition: ConditionCode
        +opcode: Opcode
        +operands: [Operand; 4]
        +s: bool
        +wide: bool
        +thumb_w: bool
        +thumb: bool
        +tokenize(stream: &TokenStream, symbols: &Index)
        +update_rel_addrs(addr: usize, prev_inst: Option<&Self>)
    }
    
    class ARMv7Decoder {
        +mode: DecodeMode
        +version: ARMVersion
        +should_is_must: bool
        +thumb: bool
        +decode(reader: &mut Reader) -> Result<Instruction, Error>
    }
    
    class AArch64Decoder {
        +decode(reader: &mut Reader) -> Result<Instruction, Error>
    }
    
    Decodable <|.. ARMv7Decoder
    Decodable <|.. AArch64Decoder
    Decoded <|.. AArch64Instruction
    Decoded <|.. ARMv7Instruction
    ARMv7Decoder --> ARMv7Instruction: produces
    AArch64Decoder --> AArch64Instruction: produces
```

Sources: [decoder-arm/src/armv7.rs:2610-2835](), [decoder-arm/src/armv8/a64.rs:8-14]()

## Instruction Representation

### AArch64 (ARMv8) Instruction Structure

AArch64 instructions are represented by the `Instruction` struct in the `armv8/a64.rs` file. Each instruction consists of:

1. **Opcode**: The operation performed by the instruction (ADD, SUB, MOV, etc.)
2. **Operands**: Up to 4 operands used by the instruction (registers, immediates, memory addresses)

```
Instruction {
    opcode: Opcode,
    operands: [Operand; 4]
}
```

The `Opcode` enum contains over 2000 instruction variants, representing the entire AArch64 instruction set.

Sources: [decoder-arm/src/armv8/a64.rs:222-228](), [decoder-arm/src/armv8/a64.rs:1500-2091]()

### ARMv7 Instruction Structure

ARMv7 instructions have a more complex structure due to additional features like condition codes and Thumb mode:

```
Instruction {
    condition: ConditionCode,   // Condition for execution (EQ, NE, etc.)
    opcode: Opcode,             // Operation performed
    operands: [Operand; 4],     // Instruction operands
    s: bool,                    // Whether the instruction updates status flags
    wide: bool,                 // Whether this is a 32-bit Thumb instruction
    thumb_w: bool,              // Whether the .w suffix should be displayed
    thumb: bool                 // Whether this was decoded from Thumb mode
}
```

Sources: [decoder-arm/src/armv7.rs:1842-1859](), [decoder-arm/src/armv7.rs:946-1166]()

### Operand Types

Both decoders support various operand types that reflect ARM architecture's rich addressing modes:

| Operand Type | Description | Example |
|--------------|-------------|---------|
| Register | General-purpose register | r0, x1, sp |
| Immediate | Constant value | #0x1234 |
| Memory | Memory address access | [r0], [sp, #4] |
| Shifted Register | Register with shift | r0, lsl #2 |
| Register List | List of registers | {r0-r3, lr} |
| PC-Relative | PC-relative address | $+0x20 |
| Special Registers | Status/control registers | cpsr, spsr |

Sources: [decoder-arm/src/armv7.rs:1565-1641](), [decoder-arm/src/armv8/a64.rs:171-217]()

## Decoding Process

The decoding process follows these general steps:

```mermaid
flowchart LR
    BinaryData["Binary Data"] --> Reader["Reader Object"]
    Reader --> ExtractOpFields["Extract Opcode Fields"]
    ExtractOpFields --> DetermineInstType["Determine Instruction Type"]
    DetermineInstType --> DecodeOperands["Decode Operands"]
    DecodeOperands --> CreateInstruction["Create Instruction Object"]
    CreateInstruction --> AliasTransformation["Apply Instruction Aliasing"]
    AliasTransformation --> RelAddressUpdate["Update Relative Addresses"]
    RelAddressUpdate --> FinalInstruction["Final Instruction Object"]
```

Sources: [decoder-arm/src/armv7.rs:2837-3066](), [decoder-arm/src/armv8/a64.rs:230-278]()

### Thumb Mode Decoding

For ARMv7, the decoder supports Thumb mode, which uses a more compact 16-bit instruction encoding. The decoder detects Thumb mode and applies special decoding logic:

1. The `Decoder` has a `thumb` flag that determines the decoding mode
2. Thumb instructions can be either 16-bit or 32-bit
3. 32-bit Thumb instructions are identified by specific bit patterns
4. The decoder sets appropriate flags (wide, thumb_w) for proper display

Sources: [decoder-arm/src/armv7.rs:2695-2701](), [decoder-arm/src/armv7.rs:2838-2846]()

### Instruction Aliasing

Both ARM and AArch64 have many instruction aliases for improved readability. For example:

| Original | Alias | Condition |
|----------|-------|-----------|
| `orr r0, zr, r1` | `mov r0, r1` | When first source is zero register |
| `adds zr, r0, r1` | `cmn r0, r1` | When destination is zero register |
| `subs zr, r0, r1` | `cmp r0, r1` | When destination is zero register |
| `ldmia sp!, {r0-r3}` | `pop {r0-r3}` | When base is sp with writeback |

The decoder identifies these patterns and transforms them into the more common alias forms during tokenization.

Sources: [decoder-arm/src/armv8/a64.rs:381-407](), [decoder-arm/src/armv8/a64.rs:429-457](), [decoder-arm/src/armv7.rs:2219-2278]()

## Features and Capabilities

### Instruction Set Support

The decoder supports various ARM instruction sets and versions:

| Decoder | Instruction Sets | Word Size | Features |
|---------|------------------|-----------|----------|
| ARMv7 | ARMv4, ARMv5, ARMv6, ARMv7 | 32-bit | Thumb mode, NEON, VFP |
| AArch64 | ARMv8-A | 64-bit | A64 instruction set |

The ARMv7 decoder provides specific factory methods to create decoders for different ARM versions:

```
Decoder::armv4()         // ARMv4 instructions only
Decoder::armv5()         // ARMv5 instructions only
Decoder::armv6()         // ARMv6 instructions only
Decoder::armv7()         // ARMv7 instructions only
Decoder::armv7_thumb()   // ARMv7 Thumb mode
```

Sources: [decoder-arm/src/armv7.rs:2712-2802]()

### Relative Address Resolution

The decoder can resolve PC-relative addresses into absolute addresses during disassembly. This is handled by the `update_rel_addrs` method, which:

1. Takes the current instruction address
2. Calculates the target address for branch instructions
3. Updates branch target operands with the calculated absolute address
4. Special handling for instructions like `ADR` and `ADRP` that compute addresses

This helps improve readability as users see the actual target addresses rather than offsets.

Sources: [decoder-arm/src/armv7.rs:2070-2102](), [decoder-arm/src/armv8/a64.rs:236-277]()

## Integration with BiTE

The ARM/AArch64 Decoder integrates with the BiTE system through several mechanisms:

```mermaid
flowchart TD
    BinaryFile["Binary File"] --> Parser["Object File Parser"]
    Parser --> ArchDetection["Architecture Detection"]
    ArchDetection -->|ARM/AArch64| ARMDecoder["ARM/AArch64 Decoder"]
    ARMDecoder --> Instructions["Instruction Map"]
    Instructions --> Blocks["Blocks"]
    Blocks --> Tokenization["Tokenization"]
    Tokenization --> TokenStream["Token Stream"]
    TokenStream --> Display["Display in GUI"]
```

### Tokenization for Display

The decoder includes tokenization functionality that converts decoded instructions into color-coded token streams for display in the BiTE UI. This is implemented through the `ToTokens` trait and the `tokenize` method:

1. The decoder generates a detailed representation of each instruction
2. This representation is converted into tokens with appropriate colors
3. The UI system uses these tokens to display the disassembly

Sources: [decoder-arm/src/armv8/a64.rs:290-1455](), [decoder-arm/src/armv7.rs:2114-2515]()

### Symbol Resolution

The decoder integrates with BiTE's symbol index to:

1. Replace raw addresses with symbol names when available
2. Make the disassembly more meaningful by showing function names
3. Allow cross-referencing between different parts of the binary

This is handled during the tokenization process, which checks if addresses correspond to known symbols.

Sources: [decoder-arm/src/armv7.rs:1749-1795]()

## Conclusion

The ARM/AArch64 Decoder is a sophisticated component of BiTE that handles the complex instruction sets of ARM architectures. It provides accurate decoding of ARM and AArch64 instructions while offering enhanced readability through instruction aliasing and symbol resolution. The decoder's output feeds into BiTE's visualization system, enabling effective binary analysis of ARM-based software.

---

# Page: RISC-V and MIPS Decoders

# RISC-V and MIPS Decoders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decoder-mips/src/lib.rs](decoder-mips/src/lib.rs)
- [decoder-mips/src/tests.rs](decoder-mips/src/tests.rs)
- [decoder-riscv/src/lib.rs](decoder-riscv/src/lib.rs)
- [decoder-riscv/src/tests.rs](decoder-riscv/src/tests.rs)
- [decoder-x86_64/src/lib.rs](decoder-x86_64/src/lib.rs)
- [decoder-x86_64/src/long_mode/tests/evex_generated.rs](decoder-x86_64/src/long_mode/tests/evex_generated.rs)
- [decoder-x86_64/src/long_mode/tests/mod.rs](decoder-x86_64/src/long_mode/tests/mod.rs)
- [decoder-x86_64/src/protected_mode/tests/evex_generated.rs](decoder-x86_64/src/protected_mode/tests/evex_generated.rs)
- [decoder-x86_64/src/protected_mode/tests/mod.rs](decoder-x86_64/src/protected_mode/tests/mod.rs)

</details>



This document details the implementation of the RISC-V and MIPS instruction decoders in the BiTE binary analysis tool. These decoders are responsible for translating binary instructions into a structured representation that can be further processed and displayed in the UI. For information about other architecture decoders, see [Decoder Framework](#3.1), [x86/x86_64 Decoder](#3.2), and [ARM/AArch64 Decoder](#3.3).

## Decoder Architecture Overview

The RISC-V and MIPS decoders form part of BiTE's instruction decoding system, implementing the common `Decodable` trait defined in the decoder framework.

```mermaid
classDiagram
    class Decodable {
        <<trait>>
        +type Instruction: Decoded
        +decode(reader: &mut Reader) -> Result<Self::Instruction, Error>
        +max_width() -> usize
    }
    
    class Decoded {
        <<trait>>
        +width() -> usize
        +tokenize(symbols: &Index) -> Vec<Token>
        +update_rel_addrs(addr: usize, prev_inst: Option<&Self>)
    }
    
    class RISCV_Decoder {
        +is_64: bool
        +decode(reader: &mut Reader) -> Result<Instruction, Error>
        +max_width() -> usize
    }
    
    class MIPS_Decoder {
        +decode(reader: &mut Reader) -> Result<Instruction, Error>
        +max_width() -> usize
    }
    
    class RISCV_Instruction {
        +opcode: Opcode
        +operands: [Operand; 3]
        +operand_count: usize
        +len: usize
        +tokenize(symbols: &Index) -> Vec<Token>
        +width() -> usize
    }
    
    class MIPS_Instruction {
        +mnemomic: &'static str
        +operands: [Cow<'static, str>; 3]
        +operand_count: usize
        +tokenize(symbols: &Index) -> Vec<Token>
        +width() -> usize
    }
    
    Decodable <|.. RISCV_Decoder
    Decodable <|.. MIPS_Decoder
    Decoded <|.. RISCV_Instruction
    Decoded <|.. MIPS_Instruction
    RISCV_Decoder --> RISCV_Instruction
    MIPS_Decoder --> MIPS_Instruction
```

Sources: [decoder-riscv/src/lib.rs:784-794](), [decoder-mips/src/lib.rs:83-96](), [decoder-riscv/src/lib.rs:752-777](), [decoder-mips/src/lib.rs:68-81]()

## Decoder Processing Flow

Both decoders implement a similar workflow for processing instructions, though their internal mechanisms differ due to the architecture-specific characteristics.

```mermaid
flowchart TB
    Input["Binary Instruction Stream"] --> Reader["Reader"]
    Reader --> Decoder["Architecture Decoder\n(RISC-V or MIPS)"]
    Decoder --> Format["Determine Instruction Format"]
    Format --> Fields["Extract Instruction Fields"]
    Fields --> Validate["Validate Operands/Registers"]
    Validate --> Create["Create Instruction Object"]
    Create --> PostProcess["Post-process (e.g., RISC-V pseudo-op mapping)"]
    PostProcess --> Instruction["Structured Instruction"]
    Instruction --> Tokenize["Tokenize for Display"]
    Tokenize --> Output["Token Stream for UI"]
```

Sources: [decoder-riscv/src/lib.rs:796-970](), [decoder-mips/src/lib.rs:98-245]()

## RISC-V Decoder Implementation

The RISC-V decoder is capable of decoding both RV32GC and RV64GC instruction sets, which include both 32-bit standard instructions and 16-bit compressed instructions.

### RISC-V Register Model

The RISC-V architecture defines a set of 32 integer registers and 32 floating-point registers.

```mermaid
classDiagram
    class Register {
        <<enum>>
        Zero, Ra, Sp, Gp, Tp
        T0, T1, T2
        S0, S1
        A0-A7
        S2-S11
        T3-T6
        Ft0-Ft11
        Fs0-Fs11
        Fa0-Fa7
        +as_str() -> &'static str
        +get(num: u32) -> Result<Self, ErrorKind>
        +get_int(num: u16) -> Result<Self, ErrorKind>
        +get_fp(num: u16) -> Result<Self, ErrorKind>
    }
```

Sources: [decoder-riscv/src/lib.rs:28-92]()

### RISC-V Operand Types

RISC-V instructions operate on three types of operands:

```mermaid
classDiagram
    class Operand {
        <<enum>>
        Nothing
        Register(Register)
        Immediate(i32)
        +tokenize(&mut TokenStream, &Index)
    }
```

Sources: [decoder-riscv/src/lib.rs:725-750]()

### RISC-V Instruction Decoding Process

The RISC-V decoder implements a multi-step process:

1. Check if the instruction is compressed (16-bit) by examining the lowest 2 bits
2. For compressed instructions, decode based on specific bit patterns
3. For standard 32-bit instructions, decode based on the opcode field
4. Map to pseudo-operations for better readability

```mermaid
flowchart TB
    Start["Input Bytes"] --> Check{"Is Compressed?\n(bits 0-1 != 11)"}
    Check -->|Yes| CompressedDecode["Decode as 16-bit\nCompressed Instruction"]
    Check -->|No| StandardDecode["Decode as 32-bit\nStandard Instruction"]
    
    CompressedDecode --> Opcode1["Determine Opcode\nBased on Bits 0-1 and 13-15"]
    StandardDecode --> Opcode2["Extract Opcode\nFrom Bits 0-6"]
    
    Opcode1 --> Fields1["Extract Fields\nBased on Instruction Format"]
    Opcode2 --> Fields2["Extract Fields\nBased on Instruction Format"]
    
    Fields1 --> Map["Map to Pseudo-Operation\nIf Applicable"]
    Fields2 --> Map
    
    Map --> Instruction["Create Structured\nInstruction"]
```

Sources: [decoder-riscv/src/lib.rs:796-970]()

### RISC-V Pseudo-Operation Mapping

One notable feature of the RISC-V decoder is its ability to map raw instructions to more readable pseudo-operations. For example:

| Original Instruction | Condition | Mapped Pseudo-Operation |
|----------------------|-----------|-------------------------|
| `addi rd, zero, imm` | - | `li rd, imm` |
| `addi rd, rs, 0` | - | `mv rd, rs` |
| `xori rd, rs, -1` | - | `not rd, rs` |
| `sub rd, zero, rs` | - | `neg rd, rs` |
| `beq rs, zero, offset` | - | `beqz rs, offset` |

This mapping is implemented through a lookup table that defines transformations for various instructions.

Sources: [decoder-riscv/src/lib.rs:996-1203]()

## MIPS Decoder Implementation

The MIPS decoder handles MIPS V instructions, which are all 32 bits in width.

### MIPS Register Model

The MIPS architecture defines 32 general-purpose registers, each with a specific name and purpose.

```mermaid
classDiagram
    class Register {
        <<enum>>
        Zero, At
        V0, V1
        A0-A3
        T0-T9
        S0-S7
        K0, K1
        Gp, Sp, Fp, Ra
    }
```

Sources: [decoder-mips/src/lib.rs:35-45]()

### MIPS Instruction Formats

MIPS instructions follow three primary formats:

```mermaid
classDiagram
    class Format {
        <<enum>>
        R "Register Format"
        I "Immediate Format"
        J "Jump Format"
    }
    
    class TableInstruction {
        mnemomic: &'static str
        desc: &'static str
        format: &'static [usize]
    }
```

The decoder uses this format information to properly interpret the bit patterns in the instruction.

Sources: [decoder-mips/src/lib.rs:55-66]()

### MIPS Instruction Decoding Process

The MIPS decoder follows these steps:

1. Special case handling for NOP (`0x00000000`) and BREAK instructions
2. Determine the instruction format based on the opcode field (bits 26-31)
3. For R-type instructions, extract fields: rs, rt, rd, shamt, funct
4. For I-type instructions, extract fields: rs, rt, immediate
5. For J-type instructions, extract fields: immediate (address)
6. Map fields to operands based on the instruction's format specification

```mermaid
flowchart TB
    Start["Input Bytes"] --> Special{"Special Case?\n(NOP or BREAK)"}
    Special -->|Yes| SpecialCase["Handle Special Case"]
    Special -->|No| Format["Determine Format\nBased on Opcode"]
    
    Format -->|R-Type| RType["Extract R-Type Fields:\nrs, rt, rd, shamt, funct"]
    Format -->|I-Type| IType["Extract I-Type Fields:\nrs, rt, immediate"]
    Format -->|J-Type| JType["Extract J-Type Fields:\nimmediate (address)"]
    
    RType --> MapR["Map Fields to Operands\nBased on R-Type Format"]
    IType --> MapI["Map Fields to Operands\nBased on I-Type Format"]
    JType --> MapJ["Map Fields to Operands\nBased on J-Type Format"]
    
    MapR --> Create["Create Instruction\nwith Mnemonic and Operands"]
    MapI --> Create
    MapJ --> Create
    SpecialCase --> Create
```

Sources: [decoder-mips/src/lib.rs:98-245]()

### MIPS Instruction Tables

The MIPS decoder uses predefined tables for each instruction format to determine how to interpret and display instructions:

- R-Type instructions table contains 44 entries
- I-Type instructions table contains 44 entries
- J-Type instructions table contains 4 entries

Each entry includes the mnemonic, description, and format specification indicating the order of operands.

Sources: [decoder-mips/src/lib.rs:396-448](), [decoder-mips/src/lib.rs:450-495]()

## Tokenization for Display

Both decoders implement the `ToTokens` trait, which transforms the structured instruction into a token stream that can be displayed in the UI. This involves:

1. Adding the mnemonic/opcode with appropriate syntax highlighting
2. Adding a space separator
3. Adding each operand with appropriate syntax highlighting based on its type (register, immediate, etc.)
4. Adding commas between operands

```mermaid
flowchart LR
    Instruction["Decoded Instruction"] --> Opcode["Add Opcode/Mnemonic\nwith Highlighting"]
    Opcode --> Space["Add Space"]
    Space --> Operands["Add Operands\nwith Highlighting"]
    Operands --> Separator["Add Separators\nBetween Operands"]
    Separator --> TokenStream["Complete Token Stream"]
```

Sources: [decoder-riscv/src/lib.rs:973-992](), [decoder-mips/src/lib.rs:247-271]()

## Testing Infrastructure

Both decoders include comprehensive test suites that validate their ability to correctly decode and display instructions:

- The RISC-V decoder tests use a unique approach that compiles actual RISC-V assembly code with `rustc` targeting RISC-V, then extracts the generated binary code and verifies that it can be correctly decoded.
- The MIPS decoder uses a more straightforward approach with hardcoded test cases.

This testing infrastructure ensures that the decoders handle real-world code correctly.

Sources: [decoder-riscv/src/tests.rs:1-899](), [decoder-mips/src/tests.rs:1-46]()

## Integration with BiTE

The RISC-V and MIPS decoders integrate with the rest of BiTE through the common decoder interface, allowing them to be used seamlessly alongside other architecture decoders. When a binary is loaded, the appropriate decoder is selected based on the detected architecture, and the decoded instructions are then processed through the tokenization system for display in the UI.

## Limitations and Future Work

- The RISC-V decoder currently supports RV32GC and RV64GC instruction sets, but could be extended to support other extensions.
- The MIPS decoder implements the MIPS V instruction set, but could be extended to support other MIPS variants.
- Neither decoder currently implements full symbolic resolution for branch targets, which could improve the readability of disassembled code.

---

# Page: GUI System

# GUI System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui/Cargo.toml](gui/Cargo.toml)
- [gui/src/lib.rs](gui/src/lib.rs)
- [gui/src/winit_backend.rs](gui/src/winit_backend.rs)
- [src/main.rs](src/main.rs)
- [tokenizing/src/lib.rs](tokenizing/src/lib.rs)

</details>



## Purpose and Scope

The GUI System provides the graphical user interface for the BiTE binary analysis tool. It handles window management, event processing, panel organization, and rendering of binary analysis results. This page documents the architecture and components of the GUI system, including its platform integration, event handling, and visual presentation features.

For information about the Binary Analysis Core that processes the files displayed in the GUI, see [Binary Analysis Core](#2). For details on how instructions and data are decoded before display, see [Instruction Decoders](#3).

## GUI Architecture Overview

The BiTE GUI system is built on a modern graphics stack using the following key technologies:
- **winit** - Window creation and event handling
- **wgpu** - Graphics API abstraction layer
- **egui** - Immediate-mode GUI framework

The GUI architecture follows a platform-abstraction model with distinct implementations for different operating systems, while maintaining a unified interface for the application.

```mermaid
graph TD
    subgraph "Main UI System"
        UI["UI"]
        Platform["winit_backend::Platform"]
        Panels["panes::Panels"]
        WGPU["wgpu_backend::Instance"]
        EguiPipeline["wgpu_backend::egui::Pipeline"]
        UiQueue["UiQueue"]
    end

    subgraph "Platform Abstraction"
        PlatformImpl["Platform Implementation"]
        Unix["unix::Arch"] --> PlatformImpl
        Windows["windows::Arch"] --> PlatformImpl
    end

    subgraph "Events"
        EventLoop["winit::event_loop::EventLoop"]
        WinitEvents["Window Events"]
        UIEvents["Application Events"]
    end

    UI --> Platform
    UI --> Panels
    UI --> WGPU
    UI --> EguiPipeline
    UI --> UiQueue
    UI --> PlatformImpl
    UI --> EventLoop
    
    EventLoop --> WinitEvents
    UiQueue --> UIEvents
    
    WinitEvents --> Platform
    UIEvents --> Panels
```

Sources: [gui/src/lib.rs:87-96](), [gui/src/lib.rs:98-137]()

## Core Components

### UI Class

The `UI` struct serves as the main entry point and coordinator for the GUI system. It initializes and manages all major components including the window, rendering pipeline, and panels.

Key responsibilities:
- Window creation and management
- Event processing
- Binary file loading and processing
- Panel management and rendering

```mermaid
classDiagram
    class UI {
        -arch: Arch
        -window: &'static Window
        -event_loop: Option<EventLoop<WinitEvent>>
        -panels: Panels
        -instance: wgpu_backend::Instance
        -egui_render_pass: wgpu_backend::egui::Pipeline
        -platform: winit_backend::Platform
        -ui_queue: Arc<UiQueue>
        +new() Result<Self, Error>
        +offload_binary_processing(path: PathBuf)
        +handle_ui_events()
        +run(self)
    }
```

Sources: [gui/src/lib.rs:87-96](), [gui/src/lib.rs:98-137]()

### Event System

The GUI system utilizes a dual event system:
1. `WinitEvent` - For window and OS-level events
2. `UIEvent` - For application-level events (e.g., binary loading, navigation)

These events are managed through separate queues:
- `WinitQueue` - For window events
- `UiQueue` - For application events

```mermaid
flowchart TB
    subgraph "Event Sources"
        WindowEvents["Window Events\n(resize, input, etc)"]
        AppEvents["Application Events\n(binary loaded, navigation)"]
    end
    
    subgraph "Event Queues"
        WinitQueue["WinitQueue"]
        UIQueue["UiQueue"]
    end
    
    subgraph "Handlers"
        WindowHandler["Window/OS Event Handling"]
        UIHandler["Application Event Handling"]
    end
    
    WindowEvents --> WinitQueue
    AppEvents --> UIQueue
    
    WinitQueue --> WindowHandler
    UIQueue --> UIHandler
    
    WindowHandler --> UI
    UIHandler --> UI
```

Sources: [gui/src/lib.rs:48-54](), [gui/src/lib.rs:56-62](), [gui/src/lib.rs:64-85]()

## Platform Integration

The GUI system uses platform-specific implementations to handle OS integration while providing a unified interface to the application. This abstraction is managed through the `Arch` type, which has different implementations for Unix and Windows.

```mermaid
classDiagram
    class Arch {
        +create_event_loop() Result<EventLoop, Error>
        +create_window(title: &str, width: u32, height: u32, event_loop: &EventLoop) Result<Window, Error>
        +fullscreen(window: &Window)
    }
    
    class UnixArch {
        +new()
        +create_event_loop()
        +create_window()
        +fullscreen()
    }
    
    class WindowsArch {
        +new(descriptor: ArchDescriptor)
        +create_event_loop()
        +create_window()
        +fullscreen()
    }
    
    Arch <|-- UnixArch
    Arch <|-- WindowsArch
```

Sources: [gui/src/lib.rs:14-18](), [gui/src/lib.rs:100-113]()

## Winit Backend

The `Platform` class in the winit backend provides the integration between egui and the winit windowing library. It handles window events, input management, and clipboard operations.

Key functionalities:
- Event translation (winit events to egui events)
- Input handling (keyboard, mouse, touch)
- Scale factor management
- Clipboard integration

```mermaid
flowchart TD
    WinitEvent["winit::event::Event"] --> Platform["winit_backend::Platform"]
    Platform --> EventHandler["handle_event()"]
    Platform --> BeginFrame["begin_frame()"]
    Platform --> EndFrame["end_frame()"]
    
    EventHandler --> InputEvents["Input Event Processing"]
    EventHandler --> WindowEvents["Window Event Processing"]
    
    InputEvents --> Keyboard["Keyboard Events"]
    InputEvents --> Mouse["Mouse Events"]
    InputEvents --> Touch["Touch Events"]
    
    BeginFrame --> EguiContext["egui::Context"]
    EndFrame --> EguiOutput["egui::FullOutput"]
    EguiOutput --> WindowCursor["Update Window Cursor"]
    EguiOutput --> ClipboardOps["Clipboard Operations"]
```

Sources: [gui/src/winit_backend.rs:17-37](), [gui/src/winit_backend.rs:112-327]()

## Panel System

The panel system organizes the user interface into different functional areas like disassembly, functions list, source code, and terminal. The system uses a tile-based layout that allows for flexible organization and resizing of panels.

```mermaid
graph TD
    subgraph "Panels"
        PanelsManager["panes::Panels"]
        Terminal["Terminal Panel"]
        Disassembly["Disassembly Panel"]
        Functions["Functions Panel"]
        Source["Source Code Panel"]
        Logging["Logging Panel"]
    end
    
    PanelsManager --> Terminal
    PanelsManager --> Disassembly
    PanelsManager --> Functions
    PanelsManager --> Source
    PanelsManager --> Logging
    
    Disassembly --> InfiniteScroll["infinite_scroll"]
    Terminal --> CommandProc["Command Processing"]
    
    CommandProc --> UIEvents["UI Events"]
    UIEvents --> UiQueue["UiQueue"]
```

Sources: [gui/src/lib.rs:122](), [gui/src/lib.rs:161-209]()

## Tokenization System

The tokenization system is responsible for converting instruction data and other content into visual tokens that can be displayed in the GUI. It provides consistent visual styling for different types of content.

```mermaid
classDiagram
    class Token {
        +text: MaybeStatic
        +color: Color32
        +from_str(text: &'static str, color: Color32) Self
        +from_string(text: String, color: Color32) Self
    }
    
    class TokenStream {
        +inner: Vec<Token>
        +new() Self
        +push_token(token: Token)
        +push(text: &'static str, color: Color32)
        +push_owned(text: String, color: Color32)
        +clear()
    }
    
    class MaybeStatic {
        <<enum>>
        Dynamic(Arc<str>)
        Static(&'static str)
    }
    
    TokenStream --> "0..*" Token
    Token --> "1" MaybeStatic
```

Sources: [tokenizing/src/lib.rs:49-131]()

## Rendering Pipeline

The rendering pipeline is based on wgpu and provides hardware-accelerated rendering through modern graphics APIs. The pipeline integrates with egui to render the immediate-mode GUI.

```mermaid
flowchart TD
    UI["UI::run()"] --> EventLoop["Event Loop"]
    EventLoop --> RedrawEvent["WindowEvent::RedrawRequested"]
    RedrawEvent --> Draw["instance.draw()"]
    
    Draw --> BeginFrame["platform.begin_frame()"]
    Draw --> RenderPanels["panels.render()"]
    Draw --> EndFrame["platform.end_frame()"]
    Draw --> RenderEgui["egui_render_pass.render()"]
    
    BeginFrame --> EguiContext["egui::Context"]
    RenderPanels --> PanelContents["Panel Contents"]
    EndFrame --> RenderCommands["egui::FullOutput"]
    RenderEgui --> WgpuSubmit["wgpu::Queue::submit"]
```

Sources: [gui/src/lib.rs:211-267]()

## Event Flow and Application Loop

The application loop is the heart of the GUI system, processing events and updating the UI accordingly. It handles both system events from winit and application events from the UI queue.

```mermaid
flowchart TB
    subgraph "Application Loop"
        RunMethod["UI::run()"]
        EventLoop["EventLoop::run()"]
        
        HandleEvents["platform.handle_event()"]
        HandleUIEvents["handle_ui_events()"]
        ProcessCommands["process_commands()"]
        
        DrawUI["instance.draw()"]
    end
    
    RunMethod --> EventLoop
    EventLoop --> HandleEvents
    EventLoop --> HandleUIEvents
    EventLoop --> ProcessCommands
    
    HandleEvents --> WindowEvents["Window Events"]
    HandleUIEvents --> BinaryEvents["Binary Processing Events"]
    HandleUIEvents --> NavigationEvents["Navigation Events"]
    
    WindowEvents --> |"RedrawRequested"| DrawUI
    
    DrawUI --> UpdateUI["Update and Render UI"]
```

The main event loop processes several types of events:
1. Window events (resize, input, etc.)
2. User events (custom winit events)
3. UI events (binary loading, navigation, etc.)
4. Application commands

Sources: [gui/src/lib.rs:211-267]()

## Binary Processing Integration

The GUI system integrates with the binary processing system through an offloaded processing model. When a binary file is selected, the processing is delegated to a separate thread to keep the UI responsive.

```mermaid
sequenceDiagram
    participant UI as "UI"
    participant UiQueue as "UiQueue"
    participant WorkerThread as "Worker Thread"
    participant Processor as "processor::Processor"
    participant Panels as "panes::Panels"
    
    UI->>UI: offload_binary_processing(path)
    UI->>Panels: start_loading()
    UI->>WorkerThread: spawn thread for processing
    
    WorkerThread->>Processor: Processor::parse(&path)
    
    alt Successful parsing
        Processor-->>WorkerThread: Ok(processor)
        WorkerThread->>UiQueue: push(UIEvent::BinaryLoaded)
    else Error parsing
        Processor-->>WorkerThread: Err(error)
        WorkerThread->>UiQueue: push(UIEvent::BinaryFailed)
    end
    
    UI->>UiQueue: handle_ui_events()
    UiQueue-->>UI: UIEvent::BinaryLoaded/Failed
    
    alt Binary loaded
        UI->>Panels: stop_loading()
        UI->>Panels: load_binary(processor)
    else Binary failed
        UI->>Panels: stop_loading()
        UI->>UI: log error
    end
```

Sources: [gui/src/lib.rs:139-158](), [gui/src/lib.rs:160-209]()

## Cross-Platform Considerations

The GUI system implements platform-specific features for different operating systems:

| Feature | Windows | macOS | Linux |
|---------|---------|-------|-------|
| Window Creation | windows::Arch | unix::Arch | unix::Arch |
| Menu Bar | Native Windows | muda library | N/A |
| Keyboard Shortcuts | Ctrl+X/C/V | Command+X/C/V | Ctrl+X/C/V |
| CJK Font Support | msyh.ttc | Hiragino Sans GB | NotoSansCJK |

Sources: [gui/src/lib.rs:100-113](), [gui/src/winit_backend.rs:379-420]()

## Initialization and Startup

The application startup process initializes the GUI system and begins loading the specified binary file:

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant UI as "UI"
    participant EventLoop as "EventLoop"
    participant Window as "Window"
    
    Main->>UI: UI::new()
    UI->>EventLoop: create_event_loop()
    UI->>Window: create_window()
    UI->>UI: create panels, instance, platform
    UI-->>Main: UI instance
    
    Main->>UI: offload_binary_processing(path)
    Main->>UI: run()
    
    UI->>EventLoop: run(event_handler)
    EventLoop->>UI: process events loop
```

The initialization sequence:
1. Create the event loop and window
2. Initialize platform-specific components
3. Create UI components (panels, rendering backend)
4. Start binary processing if a path is provided
5. Enter the main event loop

Sources: [src/main.rs:12-21](), [gui/src/lib.rs:98-137]()

---

# Page: UI Architecture

# UI Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui/Cargo.toml](gui/Cargo.toml)
- [gui/src/lib.rs](gui/src/lib.rs)
- [gui/src/winit_backend.rs](gui/src/winit_backend.rs)
- [src/main.rs](src/main.rs)

</details>



## Purpose and Scope

This document describes the architecture of the User Interface (UI) system in BiTE. It covers the core UI components, event handling mechanisms, platform integration, and rendering pipeline. For information about specific panel types and their layout management, see [Panels and Layout](#4.3). For details on the terminal interface and command processing, see [Terminal and Commands](#4.4).

## Overview

The BiTE UI system provides a cross-platform graphical interface for binary analysis. It leverages the Winit library for window management, WGPU for hardware-accelerated rendering, and EGUI for immediate-mode GUI components. The UI architecture is designed to handle user interactions, manage different views of binary data, and integrate with the binary processing backend.

```mermaid
graph TD
    subgraph "UI System"
        UI["UI Main Class"]
        Platform["Platform Integration"]
        Panels["Panels Manager"]
        EventSystem["Event System"]
        Rendering["Rendering Pipeline"]
    end

    UI --> Platform
    UI --> Panels
    UI --> EventSystem
    UI --> Rendering

    subgraph "Platform Integration"
        WinitBackend["Winit Backend"]
        PlatformImpl["Platform-specific Implementation"]
    end

    Platform --> WinitBackend
    Platform --> PlatformImpl

    subgraph "Event System"
        WinitQueue["WinitQueue"]
        UIQueue["UiQueue"]
        EventHandling["Event Handling"]
    end

    EventSystem --> WinitQueue
    EventSystem --> UIQueue
    EventSystem --> EventHandling

    subgraph "Rendering Pipeline"
        WGPU["WGPU Backend"]
        EGUI["EGUI Integration"]
    end

    Rendering --> WGPU
    Rendering --> EGUI

    subgraph "Panels Manager"
        TileTree["Tile Tree"]
        PanelTypes["Panel Types"]
    end

    Panels --> TileTree
    Panels --> PanelTypes

    BinaryProcessing["Binary Processing"] --> UIQueue
    UI --> BinaryProcessing
```

Sources: [gui/src/lib.rs:87-96](), [gui/src/lib.rs:18-23](), [gui/Cargo.toml:9-14]()

## Core Components

### UI Class

The UI class (`UI`) is the central component that initializes and manages the entire UI system. It coordinates between platform-specific implementations, panel management, event handling, and rendering.

```mermaid
classDiagram
    class UI {
        -arch: Arch
        -window: &'static Window
        -event_loop: Option<EventLoop<WinitEvent>>
        -panels: Panels
        -instance: wgpu_backend::Instance
        -egui_render_pass: wgpu_backend::egui::Pipeline
        -platform: winit_backend::Platform
        -ui_queue: Arc<UiQueue>
        +new() Result<Self, Error>
        +offload_binary_processing(path: PathBuf)
        -handle_ui_events()
        +run(self)
    }
```

The UI class is responsible for:
- Creating the application window
- Initializing platform-specific components
- Setting up the rendering pipeline
- Managing the event loop
- Coordinating binary processing

Sources: [gui/src/lib.rs:87-96](), [gui/src/lib.rs:98-137](), [gui/src/lib.rs:211-269]()

### Event System

The event system consists of two main event queues and several event types:

1. **WinitQueue**: Handles window-related events like close requests, window dragging, etc.
2. **UiQueue**: Manages application-specific events such as binary loading or navigation.

```mermaid
classDiagram
    class WinitEvent {
        <<enum>>
        CloseRequest
        DragWindow
        Fullscreen
        Minimize
    }

    class UIEvent {
        <<enum>>
        BinaryRequested(PathBuf)
        BinaryFailed(processor::Error)
        BinaryLoaded(processor::Processor)
        GotoAddr(usize)
    }

    class WinitQueue {
        -inner: winit::event_loop::EventLoopProxy<WinitEvent>
        +push(event: WinitEvent)
    }

    class UiQueue {
        -inner: crossbeam_queue::ArrayQueue<UIEvent>
        +push(event: UIEvent)
    }

    WinitQueue --> WinitEvent: "handles"
    UiQueue --> UIEvent: "handles"
```

The event system allows for asynchronous communication between different parts of the application, including between the UI thread and background processing threads.

Sources: [gui/src/lib.rs:48-85](), [gui/src/lib.rs:160-209]()

## UI Event Flow

The UI event flow describes how input events and application events are processed through the system.

```mermaid
sequenceDiagram
    participant User
    participant Winit as "Winit Event Loop"
    participant Platform as "Platform Integration"
    participant UI as "UI Class"
    participant Panels as "Panels Manager"
    participant BinaryProcessor as "Binary Processor"

    User->>Winit: Input Event
    Winit->>Platform: handle_event()
    Platform->>UI: Event Processed
    UI->>Panels: handle_events()
    
    BinaryProcessor->>UI: Push UIEvent
    UI->>UI: handle_ui_events()
    UI->>Panels: Update based on UIEvent
    
    UI->>Winit: Request Redraw
    Winit->>UI: WindowEvent::RedrawRequested
    UI->>Platform: begin_frame()
    UI->>Panels: ui()
    UI->>Platform: end_frame()
    UI->>UI: Draw Frame
```

Key event handling steps:
1. User input is captured by the Winit event loop
2. The Platform integration converts Winit events to EGUI events
3. The UI class processes these events and updates panels accordingly
4. Background processes can push events to the UI queue
5. UI events are processed and may trigger UI updates
6. The UI requests a redraw when needed

Sources: [gui/src/lib.rs:211-269](), [gui/src/winit_backend.rs:112-328]()

## Rendering Pipeline

The rendering pipeline is built on WGPU for hardware-accelerated graphics and EGUI for immediate-mode GUI rendering.

```mermaid
graph TD
    subgraph "Rendering Process"
        BeginFrame["Platform.begin_frame()"]
        PanelsUI["Panels.ui()"]
        EndFrame["Platform.end_frame()"]
        Draw["Instance.draw()"]
        Present["WGPU Present"]
    end

    BeginFrame --> PanelsUI
    PanelsUI --> EndFrame
    EndFrame --> Draw
    Draw --> Present

    subgraph "WGPU Backend"
        Surface["WGPU Surface"]
        RenderPass["WGPU Render Pass"]
        Device["WGPU Device"]
        SwapChain["WGPU SwapChain"]
    end

    Draw --> Surface
    Surface --> RenderPass
    RenderPass --> SwapChain
    Device --> RenderPass

    subgraph "EGUI Integration"
        RenderPass --> EGUIRenderer["EGUI Renderer"]
        EGUIRenderer --> Textures["EGUI Textures"]
        EGUIRenderer --> Meshes["EGUI Meshes"]
    end
```

The rendering pipeline handles:
- Creating and managing WGPU resources
- Converting EGUI primitives to WGPU commands
- Managing textures and render passes
- Presenting the final frame to the screen

Sources: [gui/src/lib.rs:236-247](), [gui/Cargo.toml:10-14]()

## Platform Integration

BiTE supports multiple platforms through platform-specific abstractions and implementations.

```mermaid
classDiagram
    class Arch {
        <<trait>>
        +create_event_loop() -> Result<EventLoop<WinitEvent>, Error>
        +create_window(title: &str, width: u32, height: u32, event_loop: &EventLoop<WinitEvent>) -> Result<Window, Error>
        +fullscreen(window: &Window)
    }

    class WindowsArch {
        +new(descriptor: ArchDescriptor) -> Self
        +fullscreen(window: &Window)
        +clipboard(window: &Window) -> Box<dyn ClipboardProvider>
    }

    class UnixArch {
        +new() -> Self
        +fullscreen(window: &Window)
        +clipboard(window: &Window) -> Box<dyn ClipboardProvider>
    }

    Arch <|.. WindowsArch: "implements"
    Arch <|.. UnixArch: "implements"

    class Platform {
        -scale_factor: f32
        -context: egui::Context
        -raw_input: egui::RawInput
        -modifier_state: ModifiersState
        -pointer_pos: Option<egui::Pos2>
        -clipboard: Box<dyn ClipboardProvider>
        +new(window: &Window) -> Self
        +handle_event(window: &Window, event: &mut Event<WinitEvent>)
        +begin_frame()
        +end_frame(window: Option<&Window>) -> egui::FullOutput
    }
```

The platform integration provides:
- Window creation and management
- Input event handling
- Clipboard integration
- Platform-specific customizations
- Display scaling management

Sources: [gui/src/lib.rs:14-19](), [gui/src/winit_backend.rs:17-97]()

## UI-Binary Processing Integration

The UI system integrates with the binary processing backend through asynchronous processing and event-based communication.

```mermaid
sequenceDiagram
    participant UI
    participant Thread as "Background Thread"
    participant Processor as "Processor"
    participant UIQueue
    participant Panels

    UI->>UI: offload_binary_processing(path)
    UI->>Panels: start_loading()
    UI->>Thread: spawn new thread
    
    Thread->>Processor: Processor::parse(path)
    
    alt Processing Successful
        Processor-->>Thread: Ok(processor)
        Thread->>UIQueue: push(UIEvent::BinaryLoaded(processor))
    else Processing Failed
        Processor-->>Thread: Err(error)
        Thread->>UIQueue: push(UIEvent::BinaryFailed(error))
    end
    
    UI->>UIQueue: poll events
    UIQueue-->>UI: UIEvent
    
    alt Binary Loaded
        UI->>Panels: stop_loading()
        UI->>Panels: load_binary(processor)
    else Binary Failed
        UI->>Panels: stop_loading()
        UI->>UI: log error
    end
```

Key aspects of the integration:
- Binary processing is offloaded to background threads to keep the UI responsive
- Events are used to communicate processing results back to the UI
- The UI updates its state and display based on processing results
- Error handling ensures the UI remains usable even when processing fails

Sources: [gui/src/lib.rs:139-158](), [gui/src/lib.rs:160-209](), [src/main.rs:12-21]()

## Implementation Details

### UI Initialization

The UI initialization process creates all necessary components for the UI system:

1. Create the event loop
2. Create the window
3. Initialize platform-specific components
4. Create the panels manager
5. Initialize the WGPU instance
6. Set up the EGUI render pass
7. Initialize the platform integration

This setup provides a complete UI environment ready to handle user input and display binary analysis results.

Sources: [gui/src/lib.rs:98-137](), [src/main.rs:18-20]()

### Event Handling

Event handling in BiTE follows these steps:

1. Events from Winit are processed by the platform integration
2. Platform integration converts Winit events to EGUI events
3. EGUI events are passed to panels for processing
4. UI events from the queue are processed by the UI class
5. Based on events, UI state is updated and redraws are requested

The event handling system allows for responsive UI interaction and smooth integration with background processing.

Sources: [gui/src/lib.rs:211-269](), [gui/src/winit_backend.rs:112-328]()

### Custom Fonts and UI Styling

BiTE's UI includes custom font handling for proper display of various character sets:

1. The default font is Hack for monospace text
2. An icon font is included for UI elements
3. Platform-specific CJK fonts are detected and loaded when available
4. Font settings can be customized through the UI style

This ensures that BiTE can display text correctly across different languages and character sets.

Sources: [gui/src/winit_backend.rs:37-62](), [gui/src/winit_backend.rs:379-420]()

## Conclusion

The UI architecture of BiTE provides a flexible, cross-platform interface for binary analysis. It combines modern rendering technologies with efficient event handling to create a responsive user experience. The layered design allows for platform-specific optimizations while maintaining a consistent API for the rest of the application.

---

# Page: Platform Integration

# Platform Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/iconx256.png](assets/iconx256.png)
- [assets/iconx64.png](assets/iconx64.png)
- [gui/Cargo.toml](gui/Cargo.toml)
- [gui/src/lib.rs](gui/src/lib.rs)
- [gui/src/panes/functions.rs](gui/src/panes/functions.rs)
- [gui/src/panes/listing.rs](gui/src/panes/listing.rs)
- [gui/src/panes/mod.rs](gui/src/panes/mod.rs)
- [gui/src/panes/source_code.rs](gui/src/panes/source_code.rs)
- [gui/src/unix.rs](gui/src/unix.rs)
- [gui/src/wgpu_backend/mod.rs](gui/src/wgpu_backend/mod.rs)
- [gui/src/windows.rs](gui/src/windows.rs)
- [gui/src/winit_backend.rs](gui/src/winit_backend.rs)

</details>



This page documents how BiTE integrates with different operating system platforms through its windowing and rendering systems. It explains the cross-platform architecture that allows BiTE to run on Windows, macOS, and Linux while providing a consistent user experience. This includes window management, event handling, and graphics rendering.

For information about the UI's panel layout system, see [Panels and Layout](#4.3). For details on the overall UI architecture, see [UI Architecture](#4.1).

## Architecture Overview

The platform integration layer sits between the BiTE application and the underlying operating system. It abstracts platform-specific details to provide a consistent interface for window management, user input, and rendering.

```mermaid
graph TD
    subgraph "BiTE Platform Integration"
        UI["UI"] --> Arch["Platform-specific Arch"]
        UI --> Window["Window"]
        UI --> EventLoop["Event Loop"]
        UI --> WgpuBackend["WGPU Backend"]
        UI --> EguiRender["Egui Render Pass"]
        UI --> WinitPlatform["Winit Platform"]
        
        Arch --> UnixArch["Unix::Arch"]
        Arch --> WindowsArch["Windows::Arch"]
        
        WgpuBackend --> Device["Graphics Device"]
        WgpuBackend --> Surface["Drawing Surface"]
        
        WinitPlatform --> EventTranslation["Event Translation"]
        WinitPlatform --> InputHandling["Input Handling"]
    end
    
    subgraph "External Libraries"
        Window --> Winit["Winit (Windowing)"]
        EventLoop --> Winit
        WgpuBackend --> WGPU["WGPU (Graphics)"]
        EguiRender --> Egui["Egui (UI Framework)"]
        
        Winit --> OS["Operating System APIs"]
        WGPU --> GPU["GPU/Graphics APIs"]
    end
    
    OS --> Windows["Windows API"]
    OS --> MacOS["macOS APIs"]
    OS --> Linux["Linux/X11/Wayland"]
    
    GPU --> Vulkan["Vulkan"]
    GPU --> Metal["Metal"]
    GPU --> DirectX["DirectX"]
```

Sources: [gui/src/lib.rs:87-136](), [gui/src/unix.rs:2-13](), [gui/src/windows.rs:1-13](), [gui/src/wgpu_backend/mod.rs:25-45]()

## Core Components

The platform integration system consists of several key components that work together:

### UI Struct

The `UI` struct serves as the main container for all platform integration components:

```mermaid
classDiagram
    class UI {
        -arch: Arch
        -window: &'static Window
        -event_loop: Option<EventLoop<WinitEvent>>
        -panels: panes::Panels
        -instance: wgpu_backend::Instance
        -egui_render_pass: wgpu_backend::egui::Pipeline
        -platform: winit_backend::Platform
        -ui_queue: Arc<UiQueue>
        +new() Result<Self, Error>
        +run(self)
        -handle_ui_events()
    }
```

The `UI` struct initializes the platform-specific architecture, window, event loop, and rendering components. It also handles the main application loop and UI event processing.

Sources: [gui/src/lib.rs:87-96](), [gui/src/lib.rs:98-137](), [gui/src/lib.rs:211-268]()

### Platform-specific Architecture

The `Arch` trait is implemented differently for each supported platform (Windows, macOS, Linux) to handle platform-specific functionality:

```mermaid
classDiagram
    class Arch {
        <<interface>>
        +create_event_loop() Result<EventLoop<WinitEvent>, Error>
        +create_window(title, width, height, event_loop) Result<Window, Error>
        +fullscreen(window: &Window)
        +clipboard(window: &Window) Box<dyn ClipboardProvider>
    }
    
    class UnixArch {
        +new() Self
        +create_event_loop() Result<EventLoop<WinitEvent>, Error>
        +create_window(...) Result<Window, Error>
        +fullscreen(window: &Window)
        +clipboard(window: &Window) Box<dyn ClipboardProvider>
    }
    
    class WindowsArch {
        +new(ArchDescriptor) Self
        +create_event_loop() Result<EventLoop<WinitEvent>, Error>
        +create_window(...) Result<Window, Error>
        +fullscreen(window: &Window)
        +clipboard(window: &Window) Box<dyn ClipboardProvider>
    }
    
    Arch <|.. UnixArch
    Arch <|.. WindowsArch
```

Each platform implementation provides methods for:
- Creating an event loop
- Creating a window with platform-specific decorations and behaviors
- Toggling fullscreen mode
- Accessing the clipboard

Sources: [gui/src/unix.rs:164-214](), [gui/src/windows.rs:34-145]()

### Windowing System Integration

BiTE uses the `winit` library to handle cross-platform windowing. The `winit_backend::Platform` struct translates between winit events and egui events:

```mermaid
graph TD
    subgraph "Winit Integration"
        Platform["winit_backend::Platform"] --> Context["egui::Context"]
        Platform --> RawInput["egui::RawInput"]
        Platform --> Events["Event Translation"]
        Platform --> Input["Input Handling"]
        
        Events --> KeyboardEvents["Keyboard Events"]
        Events --> MouseEvents["Mouse Events"]
        Events --> TouchEvents["Touch Events"]
        Events --> WindowEvents["Window Events"]
        
        Input --> Modifiers["Modifier Keys"]
        Input --> PointerPosition["Pointer Position"]
        Input --> TouchTracking["Touch Tracking"]
        Input --> Clipboard["Clipboard Operations"]
    end
```

The platform integration handles various types of input events:
- Keyboard input (including shortcuts)
- Mouse/pointer input
- Touch input
- Window events (resize, focus, etc.)

Sources: [gui/src/winit_backend.rs:17-95](), [gui/src/winit_backend.rs:113-328]()

### Graphics Rendering System

The graphics rendering system uses WGPU to provide cross-platform GPU acceleration:

```mermaid
graph TD
    Instance["wgpu_backend::Instance"] --> Device["wgpu::Device"]
    Instance --> Queue["wgpu::Queue"]
    Instance --> Surface["wgpu::Surface"]
    Instance --> SurfaceConfig["wgpu::SurfaceConfiguration"]
    Instance --> StagingBelt["wgpu::util::StagingBelt"]
    
    Instance --> BackendSelection["Graphics Backend Selection"]
    BackendSelection --> Vulkan["Vulkan (Windows/Linux)"]
    BackendSelection --> Metal["Metal (macOS)"]
    BackendSelection --> Fallback["Fallback Backends"]
    
    Instance --> DrawProcess["Draw Process"]
    DrawProcess --> CommandEncoder["Command Encoder"]
    DrawProcess --> FrameRender["Frame Rendering"]
    DrawProcess --> TextureUpdates["Texture Updates"]
    DrawProcess --> ScreenResize["Screen Resize Handling"]
```

The `wgpu_backend::Instance` handles:
- Selecting the appropriate graphics backend for the platform
- Creating and configuring the GPU device and surface
- Managing the rendering pipeline
- Adapting to screen size changes

Sources: [gui/src/wgpu_backend/mod.rs:25-45](), [gui/src/wgpu_backend/mod.rs:47-120](), [gui/src/wgpu_backend/mod.rs:122-187]()

## Platform-specific Features

### macOS Integration

On macOS, BiTE integrates with the native menu bar system:

- Creates a standard application menu
- Provides window-specific menu entries
- Handles menu events through a custom event channel

```mermaid
graph TD
    MacOS["macOS::Arch"] --> MenuBar["MenuBar"]
    MenuBar --> AppMenu["Application Menu"]
    MenuBar --> EditMenu["Edit Menu"]
    MenuBar --> WindowMenu["Window Menu"]
    
    AppMenu --> Open["Open Binary"]
    AppMenu --> Services["Services"]
    AppMenu --> Quit["Quit"]
    
    EditMenu --> Copy["Copy"]
    EditMenu --> Cut["Cut"]
    EditMenu --> Paste["Paste"]
    
    WindowMenu --> Panels["Panel Selection"]
    WindowMenu --> Fullscreen["Toggle Fullscreen"]
    
    MacOS --> MenuEventChannel["Menu Event Channel"]
    MenuEventChannel --> UIEventHandling["UI Event Handling"]
```

Sources: [gui/src/unix.rs:9-160]()

### Windows Integration

On Windows, BiTE uses Win32 API calls for advanced window management:

- Custom window styles
- Window position and size management
- Monitor information querying for proper fullscreen handling

```mermaid
graph TD
    WindowsArch["Windows::Arch"] --> WindowStyles["Window Styles"]
    WindowsArch --> WindowPosition["Window Position"]
    WindowsArch --> MonitorInfo["Monitor Information"]
    
    WindowStyles --> NormalStyle["Normal Window Style"]
    WindowStyles --> FullscreenStyle["Fullscreen Style"]
    
    WindowPosition --> SavePosition["Save/Restore Position"]
    WindowPosition --> WorkAreaPosition["Position in Work Area"]
    
    MonitorInfo --> GetMonitor["Get Current Monitor"]
    MonitorInfo --> GetWorkArea["Get Work Area"]
    
    WindowsArch --> Win32API["Win32 API Calls"]
    Win32API --> SetWindowLongPtr["SetWindowLongPtrW"]
    Win32API --> SetWindowPos["SetWindowPos"]
    Win32API --> GetMonitorInfoW["GetMonitorInfoW"]
```

Sources: [gui/src/windows.rs:34-145]()

## Event System

BiTE uses an event-driven architecture to handle user input and system events:

```mermaid
sequenceDiagram
    participant OS as Operating System
    participant Winit as Winit Event Loop
    participant UI as UI struct
    participant Platform as winit_backend::Platform
    participant Panels as panes::Panels
    participant Renderer as WGPU Renderer
    
    OS->>Winit: OS Events
    Winit->>UI: Event<WinitEvent>
    UI->>Platform: handle_event(event)
    
    alt Window Event
        Platform->>Platform: Convert to egui event
        Platform->>UI: Store in platform.raw_input.events
    else User Event
        UI->>UI: Process WinitEvent
    else About To Wait
        UI->>UI: Request redraw
    end
    
    UI->>UI: handle_ui_events()
    UI->>Panels: handle_events(events)
    UI->>Panels: process_commands()
    
    alt RedrawRequested
        UI->>Platform: update_time()
        UI->>Platform: begin_frame()
        UI->>Panels: draw(&context)
        UI->>Platform: end_frame()
        UI->>Renderer: draw(window, platform, render_pass, panels)
        Renderer->>OS: Present frame
    end
```

The event system handles two main types of events:
1. **WinitEvents**: Window-related events (close, drag, fullscreen, minimize)
2. **UIEvents**: Application-level events (binary loading, navigation, etc.)

Sources: [gui/src/lib.rs:48-62](), [gui/src/lib.rs:217-266](), [gui/src/winit_backend.rs:113-328]()

## Egui Integration

BiTE uses egui as its UI toolkit, with custom integration to the windowing and rendering systems:

```mermaid
graph TD
    subgraph "Egui Integration"
        WinitPlatform["winit_backend::Platform"] --> EguiContext["egui::Context"]
        WinitPlatform --> InputTranslation["Input Translation"]
        WinitPlatform --> FrameLifecycle["Frame Lifecycle"]
        
        InputTranslation --> WinitToEgui["winit_to_egui_key_code()"]
        InputTranslation --> EguiModifiers["winit_to_egui_modifiers()"]
        InputTranslation --> CursorHandling["egui_to_winit_cursor_icon()"]
        
        FrameLifecycle --> BeginFrame["begin_frame()"]
        FrameLifecycle --> EndFrame["end_frame()"]
        FrameLifecycle --> TimeUpdate["update_time()"]
    end
    
    WinitPlatform --> RenderOutput["egui::FullOutput"]
    RenderOutput --> WgpuEgui["wgpu_backend::egui::Pipeline"]
    WgpuEgui --> TextureManagement["Texture Management"]
    WgpuEgui --> BufferUpdates["Buffer Updates"]
    WgpuEgui --> RenderPass["Execute Render Pass"]
```

The egui integration handles:
- Event translation between winit and egui
- UI frame lifecycle (begin/end frame)
- Rendering egui widgets via WGPU
- Cursor icon management
- Time tracking for animations

Sources: [gui/src/winit_backend.rs:17-95](), [gui/src/winit_backend.rs:336-366](), [gui/src/winit_backend.rs:423-548]()

## Initialization Flow

The initialization process for the platform integration system follows this sequence:

```mermaid
sequenceDiagram
    participant App as Application
    participant UI as UI struct
    participant Arch as Platform Arch
    participant Winit as Winit
    participant WGPU as WGPU Backend
    
    App->>UI: UI::new()
    UI->>Arch: create_event_loop()
    Arch->>Winit: EventLoopBuilder::with_user_event()
    Winit-->>UI: EventLoop<WinitEvent>
    
    UI->>Arch: create_window(title, width, height, event_loop)
    Arch->>Winit: WindowBuilder::new()
    Winit-->>UI: Window
    
    UI->>Arch: new() (platform-specific init)
    
    UI->>UI: Create UiQueue
    UI->>UI: Create WinitQueue
    UI->>UI: Create Panels
    
    UI->>WGPU: Instance::new(window)
    WGPU->>WGPU: Select graphics backend
    WGPU->>WGPU: Create device and surface
    WGPU->>WGPU: Configure surface
    WGPU-->>UI: wgpu_backend::Instance
    
    UI->>WGPU: Create egui::Pipeline
    UI->>UI: Create winit_backend::Platform
    
    UI-->>App: Ready to run()
```

Sources: [gui/src/lib.rs:98-137]()

## Main Application Loop

The main application loop processes events and updates the UI:

```mermaid
sequenceDiagram
    participant UI as UI struct
    participant EventLoop as Event Loop
    participant Platform as winit_backend::Platform
    participant Panels as panes::Panels
    participant WGPU as WGPU Backend
    
    UI->>EventLoop: run()
    
    loop Event Loop
        EventLoop->>UI: Event
        UI->>Platform: handle_event(window, event)
        UI->>UI: handle_ui_events()
        
        UI->>Panels: handle_events(platform.unprocessed_events())
        UI->>Panels: process_commands()
        
        alt Window Events
            UI->>UI: Handle specific window events
        else User Events (WinitEvent)
            UI->>UI: Handle custom user events
        else AboutToWait
            UI->>UI: Request window redraw
        end
        
        alt RedrawRequested
            UI->>Platform: update_time()
            UI->>WGPU: draw(window, platform, egui_render_pass, panels)
            WGPU->>Platform: begin_frame()
            WGPU->>Panels: draw()
            WGPU->>Platform: end_frame()
            WGPU->>WGPU: Execute render pass
        end
    end
```

Sources: [gui/src/lib.rs:211-268]()

## Custom Font Loading

The platform integration also handles loading custom fonts, including CJK (Chinese, Japanese, Korean) fonts for international support:

```mermaid
graph TD
    PlatformInit["Platform Initialization"] --> FontLoading["Font Loading"]
    FontLoading --> DefaultFonts["Load Default Fonts"]
    FontLoading --> IconFont["Load Icons Font"]
    FontLoading --> CJKFont["Load CJK Font"]
    
    CJKFont --> DetectOS["Detect OS"]
    DetectOS --> WindowsFont["Windows: msyh.ttc"]
    DetectOS --> MacOSFont["macOS: Hiragino Sans GB"]
    DetectOS --> LinuxFont["Linux: Noto Sans CJK"]
    
    FontLoading --> SetFontsToEgui["Set Fonts in egui"]
```

The system attempts to find appropriate CJK fonts on each platform to ensure proper text rendering for international users.

Sources: [gui/src/winit_backend.rs:42-58](), [gui/src/winit_backend.rs:379-419]()

## Graphics Backend Selection

BiTE selects the appropriate graphics backend based on the platform:

| Platform | Primary Backend | Fallback |
|----------|----------------|----------|
| Windows  | Vulkan         | Any available |
| Linux    | Vulkan         | Any available |
| macOS    | Metal          | Any available |

Sources: [gui/src/wgpu_backend/mod.rs:35-39](), [gui/src/wgpu_backend/mod.rs:47-57]()

## Error Handling

The platform integration system defines several error types to handle various failure scenarios:

| Error Type | Description |
|------------|-------------|
| WindowCreation | Failed to create window |
| SurfaceCreation | Failed to create WGPU surface |
| AdapterRequest | Failed to request GPU adapter |
| DeviceRequest | Failed to request GPU device |
| InvalidTextureId | Invalid egui texture ID |
| PngDecode | Failed to decode PNG image |
| PngFormat | Invalid PNG format |
| NotFound | File not found |
| EventLoopCreation | Failed to create event loop |

Sources: [gui/src/lib.rs:34-44]()

## Clipboard Integration

BiTE integrates with the system clipboard on each platform:

- Windows: Uses the ClipboardContext from copypasta
- macOS: Uses the ClipboardContext from copypasta
- Linux: Uses a special case for Wayland, falling back to standard clipboard for X11

This allows for copy/paste operations between the application and the system.

Sources: [gui/src/unix.rs:196-213](), [gui/src/windows.rs:141-145](), [gui/src/winit_backend.rs:360-363]()

## Conclusion

The platform integration layer provides a crucial abstraction that allows BiTE to run consistently across multiple operating systems. By leveraging winit, wgpu, and egui, the application achieves cross-platform compatibility while still integrating with platform-specific features when necessary. This architecture separates the core functionality of the application from the platform-specific details, making it easier to maintain and extend.

---

# Page: Panels and Layout

# Panels and Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/Cargo.toml](config/Cargo.toml)
- [config/src/lib.rs](config/src/lib.rs)
- [example_config.yaml](example_config.yaml)
- [gui/src/panes/functions.rs](gui/src/panes/functions.rs)
- [gui/src/panes/listing.rs](gui/src/panes/listing.rs)
- [gui/src/panes/mod.rs](gui/src/panes/mod.rs)
- [gui/src/panes/source_code.rs](gui/src/panes/source_code.rs)
- [gui/src/unix.rs](gui/src/unix.rs)
- [gui/src/wgpu_backend/mod.rs](gui/src/wgpu_backend/mod.rs)
- [gui/src/windows.rs](gui/src/windows.rs)

</details>



This document explains the panel and layout system in BiTE, detailing how the various GUI components are organized, displayed, and managed. The panel system provides a flexible interface for viewing different aspects of binary analysis, including disassembly, functions, source code, and logs. For information about the overall UI architecture, see [UI Architecture](#4.1). For details on terminal implementation, see [Terminal and Commands](#4.4).

## Overview

BiTE's GUI uses a flexible, tile-based panel system allowing users to view and interact with different aspects of the binary analysis simultaneously. The system supports tabbed layouts, resizing, and panel navigation while maintaining a consistent look and feel across the application.

```mermaid
graph TD
    UI["UI System"] --> Panels["Panels Manager"]
    Panels --> TileTree["Tile Tree"]
    Panels --> PanelTypes["Panel Types"]
    
    PanelTypes --> DisassemblyPane["Disassembly Listing"]
    PanelTypes --> FunctionsPane["Functions List"]
    PanelTypes --> SourceCodePane["Source Code"]
    PanelTypes --> LoggingPane["Logging"]
    
    DisassemblyPane --> InfiniteScroll["Infinite Scroll"]
    InfiniteScroll --> ScrollLoaders["Start/End Loaders"]
    
    Panels --> EventHandling["Event Handling"]
    EventHandling --> UIQueue["UI Event Queue"]
    EventHandling --> WinitQueue["Winit Event Queue"]
```

Sources: [gui/src/panes/mod.rs:1-464]()

## Panel Architecture

The panel system is built on the foundation of the `egui_tiles` library, which provides flexible tiling window capabilities. This architecture allows panels to be arranged in tabs, resized, and rearranged as needed.

### Core Components

```mermaid
classDiagram
    class Panels {
        -tree: Tree<Identifier>
        -panes: Tabs
        -ui_queue: Arc<UiQueue>
        -winit_queue: WinitQueue
        -loading: bool
        +new()
        +draw()
        +goto_window()
        +load_binary()
        +listing()
    }
    
    class Tabs {
        -mapping: BTreeMap<Identifier, PanelKind>
        -terminal: Terminal
        -processor: Option<Arc<Processor>>
        -donut: Donut
        +new()
    }
    
    class PanelKind {
        <<enum>>
        Disassembly(listing::Listing)
        Functions(functions::Functions)
        Source(source_code::Source)
        Logging
    }
    
    class Tree {
        -root: TileId
        -tiles: Tiles<Identifier>
        +ui()
        +active_tiles()
    }
    
    Panels o-- Tabs : contains
    Tabs o-- PanelKind : contains
    Panels o-- Tree : contains
    
    class Display {
        <<trait>>
        +show(ui: &mut egui::Ui)
    }
    
    Display <|.. Listing
    Display <|.. Functions
    Display <|.. Source
```

Sources: [gui/src/panes/mod.rs:28-140](), [gui/src/panes/mod.rs:223-402]()

The panel system is managed by two main classes:

1. `Panels`: The top-level manager that orchestrates all panel interactions
2. `Tabs`: Stores the mapping between panel identifiers and their implementations

Each panel type is represented by a variant in the `PanelKind` enum, which contains the specific implementation for that panel type. All panel types implement a common `Display` trait (via the `show` method), allowing consistent rendering.

## Panel Types

BiTE includes several specialized panel types, each serving a different purpose in binary analysis:

| Panel Type | Purpose | Key Features |
|------------|---------|--------------|
| Disassembly | Display disassembled instructions | Infinite scrolling, instruction highlighting, navigation |
| Functions | List all functions in the binary | Function name display, address reference, filtering |
| Source Code | Show source code when debug info is available | Syntax highlighting, line numbering, source navigation |
| Logging | Display application logs | Real-time updates, auto-scrolling |
| Terminal | Command input and output | Command history, expression evaluation |

Sources: [gui/src/panes/mod.rs:22-29](), [gui/src/panes/listing.rs:12-164](), [gui/src/panes/functions.rs:9-63](), [gui/src/panes/source_code.rs:16-183]()

### Disassembly Panel

The Disassembly panel is one of the most complex, using an infinite scrolling system to efficiently display large binaries:

```mermaid
sequenceDiagram
    participant User
    participant Listing as "Listing Panel"
    participant Processor as "Processor"
    participant ScrollSystem as "Infinite Scroll"
    participant BlockParseSystem as "Block Parser"
    
    User->>Listing: View/Scroll
    Listing->>ScrollSystem: Request visible blocks
    ScrollSystem->>Processor: Request block data
    Processor->>BlockParseSystem: Parse blocks at address
    BlockParseSystem-->>Processor: Return parsed blocks
    Processor-->>ScrollSystem: Return blocks
    ScrollSystem-->>Listing: Display blocks
    Listing-->>User: Render instructions
    
    User->>Listing: Click on reference
    Listing->>Processor: Jump to address
    Processor->>BlockParseSystem: Parse blocks at new address
    BlockParseSystem-->>Processor: Return parsed blocks
    Processor-->>Listing: Update view
    Listing-->>ScrollSystem: Reset view position
    ScrollSystem-->>Listing: Redraw with new content
    Listing-->>User: Display new location
```

Sources: [gui/src/panes/listing.rs:12-164](), [gui/src/panes/listing.rs:223-303]()

The Disassembly panel uses the `InfiniteScroll` component that loads blocks of instructions on demand as the user scrolls, making it efficient for very large binaries. It provides:

- Colored syntax highlighting for instructions
- Navigation via clickable references
- Jump history (back/forward navigation)
- Section markers and labels

## Layout Management

BiTE uses a tile tree system to organize panels in a flexible layout:

```mermaid
graph TD
    Root["Root (Tab Container)"] --> Tab1["Tab 1"]
    Root --> Tab2["Tab 2"]
    Root --> Tab3["Tab 3"]
    
    Tab1 --> DisassemblyPane["Disassembly Pane"]
    Tab2 --> FunctionsPane["Functions Pane"]
    Tab3 --> SourcePane["Source Pane"]
    
    subgraph "Layout Operations"
        AddTab["Add Tab"]
        SplitH["Split Horizontally"]
        SplitV["Split Vertically"]
        CloseTab["Close Tab"]
        MoveTab["Move Tab"]
    end
```

Sources: [gui/src/panes/mod.rs:139-158](), [gui/src/panes/mod.rs:242-277]()

The layout system:

1. Creates a tree of tiles, with the root typically being a tab container
2. Allows adding, removing, and navigating between tabs
3. Supports keyboard shortcuts for panel navigation (Ctrl+Tab)
4. Provides platform-specific window controls on Windows and Linux
5. Maintains panel state across layout changes

### Panel Behavior Implementation

The `Tabs` struct implements the `egui_tiles::Behavior` trait, which defines how panels appear and interact with the user:

```mermaid
classDiagram
    class Behavior {
        <<trait>>
        +tab_title_for_pane()
        +tab_bg_color()
        +tab_bar_color()
        +drag_preview_color()
        +tab_bar_height()
        +gap_width()
        +min_size()
        +simplification_options()
        +pane_ui()
    }
    
    class Tabs {
        -mapping: BTreeMap<Identifier, PanelKind>
        -terminal: Terminal
        -processor: Option<Arc<Processor>>
        -donut: Donut
    }
    
    Behavior <|.. Tabs
```

Sources: [gui/src/panes/mod.rs:52-128]()

This implementation controls:
- Tab appearance (titles, colors, height)
- Panel rendering via the `pane_ui` method
- Panel dragging behavior
- Minimum panel size
- Layout simplification rules

## Panel Creation and Navigation

Panels are typically created when needed and added to the layout system:

1. The disassembly and functions panels are created when a binary is loaded
2. The source code panel is created when source code is available from debug information
3. The logging panel is always available

```mermaid
flowchart TD
    Start["Application Start"] --> CreatePanels["Create Initial Panels"]
    CreatePanels --> AddLogging["Add Logging Panel"]
    
    LoadBinary["Load Binary"] --> AddDisassembly["Add Disassembly Panel"]
    LoadBinary --> AddFunctions["Add Functions Panel"]
    
    HasDebugInfo{"Has Debug Info?"} --> |Yes| AddSource["Add Source Panel"]
    LoadBinary --> HasDebugInfo
    
    UserAction["User Action"] --> GotoWindow["Go to Window/Tab"]
    GotoWindow --> FindExisting{"Panel Exists?"}
    FindExisting --> |Yes| ActivateTab["Activate Tab"]
    FindExisting --> |No| CreateNewTab["Create New Tab"]
    CreateNewTab --> InsertPanel["Insert Panel"]
    InsertPanel --> ActivateTab
```

Sources: [gui/src/panes/mod.rs:202-223](), [gui/src/panes/mod.rs:242-277]()

### Panel Navigation

Users can navigate between panels using several methods:

1. Clicking on tabs
2. Using the Windows menu (Windows/Linux)
3. Using keyboard shortcuts (Ctrl+Tab)
4. Through cross-references (clicking on a function in the disassembly opens it)

Panel navigation is handled through the `goto_window` method, which either activates an existing panel or creates a new one if needed.

## Styling and Appearance

Panel styling is controlled by the configuration system, which supports customizable colors for different panel elements:

| Element | Configuration |
|---------|---------------|
| Panel Background | `bg_primary` and `bg_secondary` |
| Tab Bar | `bg_secondary` |
| Code Highlighting | Various token-specific colors |
| Selection | `highlight` |

Sources: [config/src/lib.rs:10-89](), [example_config.yaml:1-41]()

The appearance settings are loaded from a configuration file and provide consistent styling across all panels. The default configuration includes color schemes for both code highlighting and UI elements.

## Platform Integration

The panel system adapts to different platforms with platform-specific implementations:

### Windows and Linux

On Windows and Linux, the panel system includes a top bar with application menus and window controls:

```mermaid
graph TD
    TopBar["Top Bar"] --> FileMenu["File Menu"]
    TopBar --> WindowsMenu["Windows Menu"]
    TopBar --> Controls["Window Controls"]
    
    FileMenu --> Open["Open"]
    FileMenu --> Exit["Exit"]
    
    WindowsMenu --> DisassemblyOption["Disassembly"]
    WindowsMenu --> FunctionsOption["Functions"]
    WindowsMenu --> SourceOption["Source"]
    WindowsMenu --> LoggingOption["Logging"]
    
    Controls --> Close["Close"]
    Controls --> Maximize["Maximize"]
    Controls --> Minimize["Minimize"]
```

Sources: [gui/src/panes/mod.rs:279-358](), [gui/src/windows.rs:17-146]()

### macOS

On macOS, the panel system integrates with the native menu bar:

```mermaid
graph TD
    MenuBar["Native Menu Bar"] --> AppMenu["App Menu"]
    MenuBar --> EditMenu["Edit Menu"]
    MenuBar --> WindowMenu["Window Menu"]
    
    AppMenu --> Services["Services"]
    AppMenu --> Hide["Hide"]
    AppMenu --> Open["Open"]
    AppMenu --> Quit["Quit"]
    
    EditMenu --> Copy["Copy"]
    EditMenu --> Cut["Cut"]
    EditMenu --> Paste["Paste"]
    
    WindowMenu --> DisassemblyOption["Disassembly"]
    WindowMenu --> FunctionsOption["Functions"]
    WindowMenu --> SourceOption["Source"]
    WindowMenu --> LoggingOption["Logging"]
    WindowMenu --> Fullscreen["Fullscreen"]
```

Sources: [gui/src/unix.rs:9-137]()

## Event Handling

The panel system processes two types of events:

1. UI events (like navigating to an address)
2. Winit events (like window resizing or closing)

These events are processed through dedicated event queues, allowing asynchronous communication between panels and the rest of the application.

Sources: [gui/src/panes/mod.rs:134-137](), [gui/src/panes/mod.rs:230-231]()

## Rendering and Drawing

The panel system is rendered through a multi-stage process:

1. Begin drawing with the WGPU backend
2. Draw each panel based on its state
3. Handle events and update panel state
4. Render the results to the screen

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Panels as "Panels"
    participant WGPU as "WGPU Backend"
    participant Egui as "Egui"
    
    App->>Panels: draw(context)
    Panels->>Panels: handle_events()
    Panels->>Egui: begin_frame()
    Panels->>Panels: draw_panels()
    Panels->>Egui: end_frame()
    Egui->>WGPU: render_pass.execute()
    WGPU->>App: present()
```

Sources: [gui/src/wgpu_backend/mod.rs:122-187](), [gui/src/panes/mod.rs:402-463]()

The rendering process ensures that all panels are displayed correctly, with appropriate styling and content.

## Conclusion

BiTE's panel and layout system provides a flexible and efficient interface for binary analysis, allowing users to view and navigate different aspects of a binary simultaneously. The system's modular design makes it easy to extend with new panel types while maintaining a consistent look and feel across the application.

---

# Page: Terminal and Commands

# Terminal and Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [commands/src/debug.rs](commands/src/debug.rs)
- [commands/src/gui.rs](commands/src/gui.rs)
- [debugvault/Cargo.toml](debugvault/Cargo.toml)
- [gui/src/interp.rs](gui/src/interp.rs)
- [gui/src/widgets/terminal.rs](gui/src/widgets/terminal.rs)

</details>



This document describes the terminal interface and command system of the BiTE Binary Analysis Tool. The terminal allows users to interact with the tool through a command-line interface, execute commands, navigate through binaries, and perform various operations on the loaded targets.

For information about how the terminal is visually displayed in the UI, see [Panels and Layout](#4.3). For details on tokenization of command output, see [Tokenization and Display](#4.5).

## 1. Command System Overview

The command system in BiTE allows users to interact with the application through a text-based interface. Commands follow a simple syntax where each command starts with a command name followed by optional arguments. The system supports various commands for binary analysis tasks, file navigation, and UI operations.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        UserInput["User Input"]
        CommandExecution["Command Execution"]
        OutputFeedback["Output Feedback"]
    end

    subgraph "Code Entity Space"
        CommandParse["Command::parse()"]
        CommandEnum["Command Enum"]
        ErrorHandling["Error Handling"]
        UIProcessCmd["UI::process_cmd()"]
        TerminalWidget["Terminal Widget"]
    end

    UserInput -->|"Text Input"| TerminalWidget
    TerminalWidget -->|"Parse input"| CommandParse
    CommandParse -->|"Success"| CommandEnum
    CommandParse -->|"Failure"| ErrorHandling
    CommandEnum -->|"Execute"| UIProcessCmd
    UIProcessCmd -->|"Output"| OutputFeedback
```

Sources: [commands/src/gui.rs:15-24](), [gui/src/interp.rs:10-70](), [gui/src/widgets/terminal.rs:107-114]()

### 1.1 Command Processing Flow

When a user enters a command in the terminal, it goes through several stages of processing:

1. **Input Capture**: The terminal widget captures user input and maintains the current command text
2. **Command Parsing**: When a command is committed (Enter key), it is parsed into a structured `Command` enum
3. **Command Execution**: The parsed command is executed by the UI system, which may update the application state
4. **Output Generation**: Results or errors are printed back to the terminal

```mermaid
sequenceDiagram
    participant User
    participant Terminal as "Terminal Widget"
    participant Parser as "Command Parser"
    participant UI as "UI Command Processor"
    participant Application as "Application State"

    User->>Terminal: Enter command text
    Terminal->>Terminal: Record input
    Terminal->>Parser: Parse command
    alt Valid Command
        Parser->>UI: Return Command enum
        UI->>Application: Execute command
        Application-->>UI: Return result
        UI->>Terminal: Display result
    else Invalid Command
        Parser-->>Terminal: Return error with suggestions
        Terminal->>Terminal: Display error
    end
    Terminal-->>User: Show response
```

Sources: [gui/src/widgets/terminal.rs:346-396](), [gui/src/interp.rs:11-71]()

## 2. Available Commands

BiTE provides a set of core commands for interacting with the application. These commands are defined in the `Command` enum in [commands/src/gui.rs:15-24]().

| Command      | Syntax         | Description                                 |
|--------------|----------------|---------------------------------------------|
| `pwd`        | `pwd`          | Display the current working directory       |
| `cd`         | `cd <path>`    | Change the current directory                |
| `quit`       | `quit` or `q`  | Exit the program                            |
| `goto`       | `goto <expr>`  | Jump to code/data at the specified address  |
| `clear`      | `clear`        | Clear the terminal output                   |
| `help`       | `help` or `?`  | Display help information                    |

Help text is defined as a constant in [commands/src/gui.rs:6-13]().

### 2.1 Command Implementation

Commands are implemented in the `UI::process_cmd` method in [gui/src/interp.rs:11-71](). Each command triggers specific functionality:

- `Load`: Loads a binary file for analysis
- `PrintPath`: Displays the current working directory
- `ChangeDir`: Changes the current directory
- `Goto`: Jumps to a specific address in the loaded binary
- `Quit`: Exits the application
- `Clear`: Clears the terminal output
- `Help`: Displays command help information

Sources: [gui/src/interp.rs:15-68]()

## 3. Command Expression Language

The `goto` command uses an expression language that allows for complex address calculations. This language is defined in [commands/src/debug.rs]() and supports:

- Numeric literals (decimal and hexadecimal)
- Symbol references (function names from debug information)
- Mathematical expressions with operators (+, -, *, /, %)
- Parenthesized expressions for grouping

```mermaid
flowchart TD
    subgraph "Expression Grammar"
        direction LR
        Input["Input"] --> WS1["Whitespace"]
        WS1 --> Expr["Expression"]
        Expr --> WS2["Whitespace"]
        
        Expr --> Compound["Compound Expression"]
        Expr --> Number["Number"]
        Expr --> Symbol["Symbol"]
        
        Number --> NegInt["Negative Integer"]
        Number --> PosInt["Positive Integer"]
        Number --> NegHex["Negative Hex"]
        Number --> PosHex["Positive Hex"]
        
        Compound --> ExprOp["Expression Operator Expression"]
        Compound --> ParenExpr["( Expression )"]
        
        ExprOp --> Add["+"]
        ExprOp --> Sub["-"]
        ExprOp --> Mul["*"]
        ExprOp --> Div["/"]
        ExprOp --> Mod["%"]
    end
```

### 3.1 Expression Evaluation

Expressions are parsed into an AST (Abstract Syntax Tree) and then evaluated. The evaluation process:

1. Parses the expression string into an AST structure
2. Resolves symbol references using the debug information index
3. Applies operations in the correct order of precedence
4. Returns the final calculated address

Examples of valid expressions:

- `0x1000` - Jump to address 0x1000
- `main` - Jump to the main function
- `main + 16` - Jump to 16 bytes after the start of main
- `2 * 0x100` - Jump to address 0x200
- `(func_start + 10) * 2` - Complex calculation with parentheses

Sources: [commands/src/debug.rs:45-485](), [commands/src/debug.rs:486-542]()

## 4. Terminal UI Implementation

The terminal UI is implemented as a widget in the GUI system. It handles text input, command history, autocompletion, and display of command output.

```mermaid
classDiagram
    class Terminal {
        -prompt: String
        -commands: Vec<String>
        -commands_unprocessed: usize
        -command_position: usize
        -cursor_position: usize
        -reset_cursor: bool
        -autocomplete: Autocomplete
        +new() Terminal
        +should_reset_cursor() bool
        +clear()
        +take_commands() &[String]
        +record_input(events, index) usize
        +show(ui) Response
    }
    
    class Autocomplete {
        -cmd: usize
        -cmd_suggestions: Vec<String>
        -term: usize
        -term_suggestions: Vec<String>
        +update_term_suggestion()
        +update_cmd_suggestion()
        +cmd_suggestion() Option<&str>
        +term_suggestion() Option<&str>
        +next_cmd()
        +next_term()
        +clear()
    }
    
    Terminal *-- Autocomplete
```

Sources: [gui/src/widgets/terminal.rs:37-105](), [gui/src/widgets/terminal.rs:107-115]()

### 4.1 Input Handling

The terminal widget captures keyboard and text input events and processes them accordingly:

- Text input is appended to the current command
- Special keys (Enter, Backspace, Arrow keys, etc.) trigger specific actions
- Key combinations (Ctrl+A, Ctrl+E, etc.) provide advanced editing functionality

The `record_input` method in [gui/src/widgets/terminal.rs:348-505]() is responsible for handling all input events.

### 4.2 Command History

The terminal maintains a history of previously entered commands, allowing users to navigate through them using the up and down arrow keys. Command history is also persisted to disk and loaded when the application starts.

- History is stored in `DATA_DIR/bite/bite_history`
- Up/down arrow keys navigate through command history
- Only non-empty commands are stored in history
- History is limited to the last 300 commands

Sources: [gui/src/widgets/terminal.rs:12-35](), [gui/src/widgets/terminal.rs:322-344]()

### 4.3 Autocompletion

The terminal provides two types of autocompletion:

1. **Command Autocompletion**: Suggests possible commands based on partial input
2. **Path Autocompletion**: For commands that take file or directory paths

Autocompletion is triggered by:
- Tab key for cycling through command suggestions
- Automatic suggestions as the user types

```mermaid
flowchart TD
    UserInput["User Input"] --> CommandParse["Command::parse"]
    CommandParse -->|"Error with suggestions"| Suggestions["Suggestion List"]
    Suggestions --> Display["Display Suggestions"]
    UserInput -->|"Path prefix"| PathMatching["Path Matching Algorithm"]
    PathMatching --> PathSuggestions["Path Suggestions"]
    PathSuggestions --> Display
    
    Display --> UserSelect["User Selects with Tab"]
    UserSelect --> Replace["Replace Input with Suggestion"]
```

Sources: [commands/src/gui.rs:234-306](), [gui/src/widgets/terminal.rs:96-100](), [gui/src/widgets/terminal.rs:359-376]()

## 5. Error Handling and Command Feedback

When a command fails to parse or execute, the system provides helpful error messages and suggestions. For unknown commands, it suggests similar commands using a Levenshtein distance algorithm.

| Error Type | Description | Example Feedback |
|------------|-------------|-----------------|
| Missing argument | Required argument not provided | "Expected 'path'." |
| Unknown command | Command not recognized | "Command 'goto' is unknown, did you mean 'goto'?" |
| Invalid path | File or directory doesn't exist | "Path "/nonexistent" doesn't exist." |
| Path type error | Wrong path type (file vs directory) | "Path "/etc" isn't a file." |
| Expression error | Invalid or unresolvable expression | "Unknown symbol 'nonexistent_function'." |

Sources: [commands/src/gui.rs:37-57](), [commands/src/gui.rs:84-115](), [commands/src/debug.rs:52-70]()

## 6. Integration with Debug Information

The command system integrates with the debug information system to resolve symbols in expressions. This allows users to refer to functions, variables, and other symbols by name in commands like `goto`.

```mermaid
flowchart LR
    subgraph "Command Expression"
        ExprParser["Expression Parser"]
        SymbolReference["Symbol Reference"]
    end
    
    subgraph "Debug Information"
        DebugIndex["Index"]
        SymbolDatabase["Symbol Database"]
        PrefixTrie["Prefix Trie"]
    end
    
    ExprParser --> SymbolReference
    SymbolReference -->|"Lookup"| DebugIndex
    DebugIndex -->|"Search"| SymbolDatabase
    SymbolReference -->|"Autocomplete"| PrefixTrie
    PrefixTrie -->|"Suggestions"| SymbolReference
```

Symbol resolution works by:
1. Identifying symbol references in expressions
2. Looking up the symbols in the debug information index
3. Resolving to actual addresses in the binary
4. Using these addresses in command execution

For autocompletion, a prefix trie data structure is used to efficiently find symbol suggestions based on partial input.

Sources: [commands/src/debug.rs:457-467](), [commands/src/debug.rs:516-526]()

This integration enables a powerful command interface that allows users to navigate and analyze binaries using human-readable symbol names rather than raw memory addresses.

---

# Page: Tokenization and Display

# Tokenization and Display

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [debugvault/bin/dsymutil_aarch64](debugvault/bin/dsymutil_aarch64)
- [debugvault/bin/dsymutil_x86_64](debugvault/bin/dsymutil_x86_64)
- [debugvault/src/prefix.rs](debugvault/src/prefix.rs)
- [gui/src/style.rs](gui/src/style.rs)
- [gui/src/widgets/donut.rs](gui/src/widgets/donut.rs)
- [gui/src/widgets/mod.rs](gui/src/widgets/mod.rs)
- [gui/src/widgets/text_edit.rs](gui/src/widgets/text_edit.rs)
- [gui/src/widgets/text_select.rs](gui/src/widgets/text_select.rs)
- [infinite_scroll/src/egui_inbox.rs](infinite_scroll/src/egui_inbox.rs)
- [tokenizing/src/lib.rs](tokenizing/src/lib.rs)

</details>



The Tokenization and Display system is a core part of BiTE's GUI infrastructure that transforms raw instruction data and other binary information into visually structured, color-coded text for display. This system bridges the gap between the raw binary data processing pipeline and what the user sees on screen, providing a readable and navigable interface for binary analysis.

This page covers how BiTE represents text using tokens, processes these tokens for display, and renders them in the UI. For information about the panels system that contains these displays, see [Panels and Layout](#4.3).

## Token System Architecture

The token system provides a structured way to represent colored text elements that will be displayed in the UI. Each piece of text (like an instruction opcode, register name, or memory address) is represented as a token with a specific color to aid visual comprehension.

```mermaid
classDiagram
    class Token {
        +text: MaybeStatic
        +color: Color32
        +from_str(text: &'static str, color: Color32) -> Self
        +from_string(text: String, color: Color32) -> Self
    }
    
    class MaybeStatic {
        +Dynamic(Arc<str>)
        +Static(&'static str)
    }
    
    class TokenStream {
        +inner: Vec<Token>
        +new() -> Self
        +push_token(token: Token)
        +push(text: &'static str, color: Color32)
        +push_owned(text: String, color: Color32)
        +clear()
    }
    
    Token --> MaybeStatic : contains
    TokenStream --> Token : contains
```

The core components of the token system are:

1. **Token**: A struct that pairs a text string with a color value
2. **MaybeStatic**: An enum that optimizes memory usage by distinguishing between static and dynamic strings
3. **TokenStream**: A collection of tokens that represents a complete line or block of formatted text

Sources: [tokenizing/src/lib.rs:49-131]()

### Token

The `Token` struct is the basic building block of the display system:

```rust
pub struct Token {
    pub text: MaybeStatic,
    pub color: Color32,
}
```

Tokens can be created either from static strings (using `from_str`) or from dynamically allocated strings (using `from_string`). The distinction is important for memory optimization - static strings don't require additional memory allocation.

Sources: [tokenizing/src/lib.rs:67-96]()

### MaybeStatic

The `MaybeStatic` enum optimizes memory usage by distinguishing between static strings (which have a 'static lifetime and don't need to be copied) and dynamic strings (which are stored in an Arc for efficient sharing):

```rust
pub enum MaybeStatic {
    Dynamic(Arc<str>),
    Static(&'static str),
}
```

This approach reduces memory allocation for common strings (like instruction mnemonics) while still allowing for dynamic content (like calculated addresses or user input).

Sources: [tokenizing/src/lib.rs:49-65]()

### TokenStream

The `TokenStream` struct serves as a container for a sequence of tokens, representing a complete line or block of formatted text:

```rust
pub struct TokenStream {
    pub inner: Vec<Token>,
}
```

TokenStream provides methods for adding tokens and converting the entire stream to a string. It's used throughout BiTE to represent tokenized instructions, data, and other text elements.

Sources: [tokenizing/src/lib.rs:98-131]()

## Color System

The token system includes a predefined set of colors that are used to distinguish different types of elements in the displayed text. The color scheme is inspired by IBM's design language and provides visual distinction between different types of instruction components.

```mermaid
graph TD
    subgraph "Color System"
        Colors["colors module"]
        WHITE["WHITE - Text, symbols"]
        GREEN["GREEN - Functions, valid elements"]
        GRAY35["GRAY35 - Dark background elements"]
        GRAY60["GRAY60 - Medium background elements"]
        GRAYAA["GRAYAA - Light background elements"]
    end
    
    Colors --> WHITE
    Colors --> GREEN
    Colors --> GRAY35
    Colors --> GRAY60
    Colors --> GRAYAA
```

The system includes planned support for uniform coloring of different instruction types:
- Arithmetic operations
- Stack operations
- Control flow operations
- Data operations
- Comparison operations
- Registers
- Addresses and symbols
- Function names
- Numerical values

Sources: [tokenizing/src/lib.rs:7-47]()

## Display Widgets

BiTE's display system uses specialized widgets to render tokenized text in the user interface. The core display widgets are `TextEdit` and `TextSelection`.

```mermaid
classDiagram
    class TextEdit {
        +text: &mut dyn TextBuffer
        +hint_text: WidgetText
        +show(ui: &mut Ui) -> TextEditOutput
        +ui(self, ui: &mut Ui) -> Response
    }
    
    class TextEditOutput {
        +response: Response
        +galley: Arc<Galley>
        +text_draw_pos: Pos2
        +text_clip_rect: Rect
        +state: TextEditState
        +cursor_range: Option<CursorRange>
    }
    
    class TextEditState {
        +cursor_range: Option<CursorRange>
        +ccursor_range: Option<CCursorRange>
        +singleline_offset: f32
    }
    
    class TextSelection {
        +font: FontId
        +text: String
        +precomputed: Option<&LayoutJob>
    }
    
    TextEdit --> TextEditOutput : produces
    TextEditOutput --> TextEditState : contains
    TextSelection ..> TextEdit : uses
```

### TextEdit Widget

The `TextEdit` widget is the primary component for displaying editable text in BiTE. It's a heavily customized version of the egui `TextEdit` widget, tailored for displaying binary analysis data. Key features include:

- Support for both editable and read-only text display
- Customizable appearance (fonts, colors, margins)
- Selection capabilities with copy/paste support
- Integration with BiTE's tokenization system

The `TextEdit` widget processes token streams and renders them as galley text, handling user interactions like selection and scrolling.

Sources: [gui/src/widgets/text_edit.rs:105-513]()

### TextSelection Widget

The `TextSelection` widget provides specialized functionality for selecting (but not editing) text. It's particularly useful for displaying read-only content like disassembled code that users may want to select and copy. It works by wrapping a `TextEdit` in read-only mode, with optimizations for display performance.

Sources: [gui/src/widgets/text_select.rs:10-89]()

## Visualization Process

The complete visualization process involves several steps to transform raw binary data into a visually appealing and informative display.

```mermaid
flowchart TD
    subgraph "Instruction Decoding Layer"
        Decoder["Architecture Decoders"]
        Instructions["Decoded Instructions"]
    end
    
    subgraph "Tokenization Layer"
        TokenizeFn["tokenize() method"]
        TokenStream["TokenStream"]
    end
    
    subgraph "Display Layer"
        Layout["Text Layout Engine"]
        TextEdit["TextEdit Widget"]
        UI["Display in UI Panels"]
    end
    
    Decoder --> Instructions
    Instructions --> TokenizeFn
    TokenizeFn --> TokenStream
    TokenStream --> Layout
    Layout --> TextEdit
    TextEdit --> UI
```

The process follows these steps:

1. **Instruction Decoding**: Architecture-specific decoders convert raw binary data into instruction objects
2. **Tokenization**: Each instruction's `tokenize()` method generates a TokenStream
3. **Layout**: The TokenStream is processed into a text layout (galley)
4. **Rendering**: The `TextEdit` widget renders the layout in the UI

For architecture-specific details of how instructions are decoded before tokenization, see [Decoder Framework](#3.1).

Sources: [tokenizing/src/lib.rs:67-131](), [gui/src/widgets/text_edit.rs:499-513]()

## Style and Visual Representation

BiTE's tokenization and display system includes a consistent style system that ensures visual coherence across the application.

```mermaid
classDiagram
    class Style {
        +separator_width: f32
        +selection_color: Color32
        +tab_rounding: Rounding
        +active_text_color: Color32
        +text_color: Color32
    }
    
    class EGUI {
        +spacing: Spacing
        +visuals: Visuals
        +wrap: Option<bool>
        +text_styles: Map<TextStyle, FontId>
    }
    
    Style --> "uses" EGUI
```

The styling system defines:

- Text colors for active and inactive elements
- Selection highlighting colors
- Font families and sizes for different text elements
- Spacing and layout parameters

Sources: [gui/src/style.rs:7-135]()

## Display Components Interaction

The tokenization and display system interacts with multiple components of BiTE to create a cohesive user interface. The following diagram illustrates how these components interact:

```mermaid
flowchart TD
    subgraph "Binary Data Sources"
        BinaryFile["Binary File"]
        DebuggingInfo["Debug Information"]
    end
    
    subgraph "Processing Components"
        Processor["Processor"]
        Decoder["Architecture Decoders"]
        SymbolIndex["Symbol Index"]
    end
    
    subgraph "Tokenization System"
        Token["Token"]
        TokenStream["TokenStream"]
        Colors["Color System"]
    end
    
    subgraph "Display Components"
        TextEdit["TextEdit Widget"]
        TextSelection["TextSelection Widget"]
        Panels["UI Panels"]
    end
    
    BinaryFile --> Processor
    DebuggingInfo --> SymbolIndex
    Processor --> Decoder
    Decoder --> TokenStream
    SymbolIndex --> TokenStream
    Token --> TokenStream
    Colors --> Token
    TokenStream --> TextEdit
    TokenStream --> TextSelection
    TextEdit --> Panels
    TextSelection --> Panels
```

This interaction allows BiTE to:

1. Load and analyze binary files
2. Decode instructions specific to the binary's architecture
3. Tokenize the decoded instructions with appropriate syntax highlighting
4. Display the tokenized text in the UI with interactive features like selection and copying

Sources: [tokenizing/src/lib.rs:98-131](), [gui/src/widgets/text_edit.rs:105-513](), [gui/src/widgets/text_select.rs:10-89]()

## Performance Considerations

The tokenization and display system is designed with performance in mind, using several optimizations:

1. **Memory Efficiency**: The `MaybeStatic` enum reduces unnecessary allocations
2. **Lazy Rendering**: Only visible content is processed and rendered
3. **Reuse of Text Layouts**: Text layouts (galleys) are cached and reused when possible
4. **Efficient Token Storage**: Token streams are pre-allocated with expected capacity

These optimizations ensure that BiTE can handle large binary files with complex instruction sets while maintaining a responsive user interface.

Sources: [tokenizing/src/lib.rs:49-65](), [gui/src/widgets/text_edit.rs:519-822]()

## Integration with Infinite Scroll

The tokenization and display system integrates with BiTE's infinite scroll system to display large amounts of data efficiently.

```mermaid
flowchart TD
    subgraph "Data Sources"
        Instructions["Instruction Stream"]
        DataBlocks["Data Blocks"]
    end
    
    subgraph "Virtualization Layer"
        InfiniteScroll["Infinite Scroll"]
        VirtualItems["Virtual Items"]
    end
    
    subgraph "Display Layer"
        TokenStream["TokenStream"]
        TextEdit["TextEdit Widget"]
        UI["UI Panels"]
    end
    
    Instructions --> InfiniteScroll
    DataBlocks --> InfiniteScroll
    InfiniteScroll --> VirtualItems
    VirtualItems --> TokenStream
    TokenStream --> TextEdit
    TextEdit --> UI
```

The infinite scroll system virtualizes the display, only creating tokens and rendering text for the currently visible portion of the data. This allows BiTE to handle very large binaries without performance degradation.

For details on the infinite scroll implementation, see [UI Architecture](#4.1).

Sources: [infinite_scroll/src/egui_inbox.rs:11-318](), [gui/src/widgets/text_edit.rs:426-497]()

## Conclusion

The Tokenization and Display system is a crucial part of BiTE that bridges the gap between raw binary data and human-readable visualization. By breaking down instructions and data into tokens with appropriate colors and formatting, it makes binary analysis more intuitive and efficient.

The system's integration with other components of BiTE, such as the processor, decoder, and UI panels, creates a cohesive user experience that allows analysts to navigate and understand complex binaries with ease.

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [README.md](README.md)
- [assets/split_source.png](assets/split_source.png)

</details>



This guide provides information for developers who want to contribute to the BiTE binary analysis tool. It covers setup, building, testing, and development best practices. For specific module details, please refer to other sections of the documentation like [Binary Analysis Core](#2) or [GUI System](#4).

## Setting Up the Development Environment

Before contributing to BiTE, you'll need to set up your development environment.

### Prerequisites

- Rust toolchain (stable version)
- Git
- Platform-specific dependencies:
  - Ubuntu/Debian: `libgtk-3-dev`
  - macOS: No additional dependencies
  - Windows: No additional dependencies

### Clone and Initial Setup

```
git clone https://github.com/WINSDK/bite.git
cd bite
```

## Building and Testing

BiTE uses Cargo, Rust's package manager and build system, for building and testing.

### Building

To build the project:

```
cargo build
```

For release builds:

```
cargo install --path .
```

### Testing

To run the test suite:

```
cargo test --workspace --lib
```

```mermaid
flowchart TD
    A["Development Workflow"]
    A --> B["Clone Repository"]
    B --> C["Install Dependencies"]
    C --> D["Build with Cargo"]
    D --> E["Run Tests"]
    E --> F["Make Changes"]
    F --> G["Run Tests Again"]
    G --> H["Submit PR"]
```

Sources: [README.md:33-36](), [.github/workflows/ci.yml:22-23](), [.github/workflows/ci.yml:82]()

### Platform-Specific Considerations

BiTE is designed to be cross-platform and can be developed on Linux, macOS, and Windows.

```mermaid
flowchart LR
    A["Platform Requirements"]
    A --> B["Linux/Ubuntu"]
    A --> C["macOS"]
    A --> D["Windows"]
    
    B --> B1["libgtk-3-dev required"]
    B --> B2["cargo build --release"]
    B --> B3["cargo test --workspace --lib"]
    
    C --> C1["No special dependencies"]
    C --> C2["cargo build --release"]
    C --> C3["cargo test --workspace --lib"]
    
    D --> D1["No special dependencies"]
    D --> D2["cargo build --release"]
    D --> D3["cargo test --workspace --lib"]
```

Sources: [.github/workflows/ci.yml:21](), [.github/workflows/ci.yml:61](), [.github/workflows/ci.yml:82](), [.github/workflows/ci.yml:96](), [.github/workflows/ci.yml:110]()

## Project Structure

BiTE is organized into a workspace with multiple crates, each responsible for different aspects of the system.

```mermaid
classDiagram
    class bite {
        Main entry point
        UI initialization
    }
    
    class binary_formats {
        ELF parser
        PE parser
        Mach-O parser
    }
    
    class debuginfo {
        DWARF parser
        PDB parser
        Symbol extraction
    }
    
    class decoders {
        x86_64 decoder
        ARM decoder
        RISC-V decoder
        MIPS decoder
    }
    
    class processor {
        Binary analysis
        Block generation
    }
    
    class ui {
        GUI components
        Panels management
        Terminal
    }
    
    bite --> binary_formats
    bite --> debuginfo
    bite --> decoders
    bite --> processor
    bite --> ui
    processor --> binary_formats
    processor --> debuginfo
    processor --> decoders
```

Sources: [README.md:17-19]()

## Building Components

The following diagram shows the main components that need to be built and their dependencies:

```mermaid
graph TD
    subgraph "Core Components"
        A["binary_formats"]
        B["debuginfo"]
        C["decoders"]
        D["processor"]
    end
    
    subgraph "UI Components"
        E["ui"]
        F["terminal"]
        G["panels"]
    end
    
    subgraph "Main Application"
        H["bite"]
    end
    
    A --> D
    B --> D
    C --> D
    D --> H
    E --> H
    F --> E
    G --> E
```

Sources: [README.md:33-36]()

## Configuration System

BiTE allows customization of various aspects of the application through a configuration system.

### Configuration File

The configuration file controls the application's appearance and behavior, including:

- UI themes and colors
- Default panel layouts
- Architecture-specific settings
- Tokenization preferences

### Runtime Configuration

Configuration can be modified at runtime through:

1. Command line arguments
2. Terminal commands within the application
3. UI settings panels

## Logging and Progress Reporting

BiTE includes a comprehensive logging and progress reporting system to aid in development and debugging.

### Logging Levels

BiTE uses standard logging levels:

| Level | Purpose |
|-------|---------|
| ERROR | Critical issues that prevent operation |
| WARN  | Issues that don't stop operation but need attention |
| INFO  | General information about operation |
| DEBUG | Detailed information for debugging |
| TRACE | Very detailed tracing information |

### Progress Reporting

For long-running operations like large binary analysis, BiTE implements a progress reporting system:

```mermaid
sequenceDiagram
    participant OP as "Operation"
    participant PR as "ProgressReporter"
    participant UI as "UI System"
    
    OP->>PR: start(total_steps)
    PR->>UI: update_progress(0, total)
    loop For each step
        OP->>PR: step()
        PR->>UI: update_progress(current, total)
    end
    OP->>PR: complete()
    PR->>UI: update_progress(total, total)
```

## Continuous Integration

BiTE uses GitHub Actions for continuous integration to ensure code quality across multiple platforms.

```mermaid
flowchart TD
    A["GitHub Actions CI"]
    A --> B["Ubuntu Workflow"]
    A --> C["macOS Workflow"]
    A --> D["Windows Workflow"]
    
    B --> B1["Setup Rust"]
    B1 --> B2["Install Dependencies"]
    B2 --> B3["Build"]
    B3 --> B4["Test"]
    
    C --> C1["Setup Rust"]
    C1 --> C2["Build"]
    C2 --> C3["Test"]
    
    D --> D1["Setup Rust"]
    D1 --> D2["Build"]
    D2 --> D3["Test"]
```

Sources: [.github/workflows/ci.yml:1-111]()

## Contributing Guidelines

### Code Style

BiTE follows Rust's standard code style enforced by `rustfmt`. Before submitting a pull request, ensure your code is formatted:

```
cargo fmt
```

### Pull Request Process

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests to ensure everything works
5. Submit a pull request

### Adding Support for New Architectures

When adding support for a new architecture:

1. Implement the `Decodable` trait for the architecture
2. Create instruction decoders and implement the `Decoded` trait
3. Add format-specific parsing if needed
4. Update the processor to detect and handle the new architecture
5. Add tests with binary samples for the architecture

```mermaid
flowchart LR
    A["New Architecture Support"]
    A --> B["Implement Decodable trait"]
    A --> C["Create instruction decoders"]
    A --> D["Implement Decoded trait"]
    A --> E["Add binary format parsing"]
    A --> F["Update processor"]
    A --> G["Add tests"]
```

Sources: [README.md:53-57]()

## Feature Development Roadmap

The project has several features planned for future implementation:

| Feature | Status | Description |
|---------|--------|-------------|
| Assembly byte patching | Planned | Edit binary instructions directly |
| Debugging frontends | Planned | Integrate with GDB, LLDB, WinDbg |
| Assembly listing lifting | In Progress | Creating labels for relative jumps |

Sources: [README.md:38-65]()

This development guide provides the foundation for contributing to BiTE. For more specific information about individual subsystems, refer to the relevant documentation sections like [Building and Testing](#5.1), [Configuration System](#5.2), or [Logging and Progress Reporting](#5.3).

---

# Page: Building and Testing

# Building and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [decoder-mips/src/tests.rs](decoder-mips/src/tests.rs)
- [decoder-riscv/src/tests.rs](decoder-riscv/src/tests.rs)
- [decoder-x86_64/src/long_mode/tests/evex_generated.rs](decoder-x86_64/src/long_mode/tests/evex_generated.rs)
- [decoder-x86_64/src/long_mode/tests/mod.rs](decoder-x86_64/src/long_mode/tests/mod.rs)
- [decoder-x86_64/src/protected_mode/tests/evex_generated.rs](decoder-x86_64/src/protected_mode/tests/evex_generated.rs)
- [decoder-x86_64/src/protected_mode/tests/mod.rs](decoder-x86_64/src/protected_mode/tests/mod.rs)

</details>



This document provides instructions for building the BiTE binary analysis tool and running its test suite. It covers build requirements, compilation steps, and test methodologies across different supported platforms.

## Building Requirements

BiTE is written in Rust and has the following dependencies:

| Platform | Dependencies |
|----------|-------------|
| Linux    | `libgtk-3-dev` |
| macOS    | None additional |
| Windows  | None additional |

A stable Rust toolchain is required for building.

## Building Instructions

```bash
# On Linux, first install dependencies
sudo apt-get install libgtk-3-dev

# Build on any platform
cargo build --release
```

The compiled binary will be located at:
- Linux/macOS: `target/release/bite`
- Windows: `target\release\bite.exe`

Sources: [.github/workflows/ci.yml:21-23]()

## Continuous Integration

BiTE uses GitHub Actions for continuous integration, with separate jobs for building and testing on Ubuntu, macOS, and Windows. The CI workflow ensures that all code changes pass tests across all supported platforms.

```mermaid
flowchart TD
    CI["CI Workflow"] --> BuildUbuntu["Build on Ubuntu"]
    CI --> BuildMacOS["Build on macOS"]
    CI --> BuildWindows["Build on Windows"]
    CI --> TestUbuntu["Test on Ubuntu"]
    CI --> TestMacOS["Test on macOS"]
    CI --> TestWindows["Test on Windows"]
    
    BuildUbuntu --> InstallDeps["Install libgtk-3-dev"]
    InstallDeps --> BuildReleaseUbuntu["cargo build --release"]
    
    BuildMacOS --> BuildReleaseMacOS["cargo build --release"]
    
    BuildWindows --> BuildReleaseWindows["cargo build --release"]
    
    TestUbuntu --> InstallTestDeps["Install dependencies"]
    InstallTestDeps --> RunTestsUbuntu["cargo test --workspace --lib"]
    
    TestMacOS --> RunTestsMacOS["cargo test --workspace --lib"]
    
    TestWindows --> RunTestsWindows["cargo test --workspace --lib"]
```

Sources: [.github/workflows/ci.yml:8-110]()

## Test Framework

### Running Tests

To run the full test suite:

```bash
# Install required RISC-V target for tests
rustup target add riscv64gc-unknown-none-elf

# Run all library tests
cargo test --workspace --lib
```

Sources: [.github/workflows/ci.yml:76-82]()

### Decoder Testing Architecture

BiTE implements specialized testing strategies for each architecture decoder:

```mermaid
flowchart TD
    TestFramework["Test Framework"] --> MIPSTests["MIPS Decoder Tests"]
    TestFramework --> RISCVTests["RISC-V Decoder Tests"]
    TestFramework --> X86Tests["x86_64 Decoder Tests"]
    
    MIPSTests --> TestDisplay["test_display()"]
    MIPSTests --> BinaryToAsm["Binary to Assembly Verification"]
    
    RISCVTests --> CompileASM["Compile Assembly with rustc"]
    CompileASM --> ExtractBinary["Extract Binary Instructions"]
    ExtractBinary --> DecodeInstructions["Decode with BiTE Decoder"]
    DecodeInstructions --> VerifyOutput["Verify Against Expected"]
    
    X86Tests --> LongMode["Long Mode Tests"]
    X86Tests --> ProtectedMode["Protected Mode Tests"]
    
    LongMode --> FeatureDetection["CPU Feature Detection"]
    LongMode --> InstructionDecoding["Instruction Decoding Tests"]
    
    ProtectedMode --> ProtectedFeatures["CPU Feature Detection"]
    ProtectedMode --> ProtectedDecoding["Instruction Decoding Tests"]
```

Sources: [decoder-mips/src/tests.rs:5-20](), [decoder-riscv/src/tests.rs:6-89](), [decoder-x86_64/src/protected_mode/tests/evex_generated.rs:6-74](), [decoder-x86_64/src/long_mode/tests/evex_generated.rs:11-78](), [decoder-x86_64/src/long_mode/tests/mod.rs:13-34]()

## Testing Approaches

BiTE employs three main testing strategies:

### 1. Direct Binary Decoding

The most basic testing approach verifies that binary machine code correctly decodes to the expected assembly representation. This is used for all architectures.

```rust
// Test that the provided binary bytes decode to the expected assembly string
test_display(&[0x09, 0x00, 0x00, 0x00], "j 0x0");
```

Sources: [decoder-mips/src/tests.rs:22-45]()

### 2. CPU Feature Testing (x86_64)

For x86_64, tests verify that instructions requiring specific CPU features (like AVX-512) are properly decoded only when those features are enabled:

```rust
// Test with different CPU feature sets enabled
test_display_under(&Decoder::minimal().with_avx512(), bytes, text);
test_display_under(&Decoder::default(), bytes, text);
test_invalid_under(&Decoder::minimal(), bytes);
```

Sources: [decoder-x86_64/src/protected_mode/tests/evex_generated.rs:67-78](), [decoder-x86_64/src/long_mode/tests/evex_generated.rs:72-78]()

### 3. Round-trip Compilation Testing (RISC-V)

RISC-V tests use a sophisticated approach that:

1. Compiles RISC-V assembly code using `rustc`
2. Extracts the compiled binary instructions 
3. Decodes them back to assembly using BiTE's decoder
4. Verifies the output matches expected assembly

```rust
// Compile and test RISC-V code
let decoded = decode_instructions!(
    "
    .global _start
    _start:
        li a0, 0
        ret
    "
);

let expected = [
    "c.li a0, 0",
    "ret",
];

// Compare expected vs actual decoded instructions
for (expected, actual) in expected.iter().zip(decoded) {
    if *expected != actual {
        panic!("instructions don't match");
    }
}
```

This approach provides very thorough testing by verifying that BiTE can correctly decode real-world compiled code.

Sources: [decoder-riscv/src/tests.rs:6-121]()

## Test File Organization

BiTE organizes tests by architecture decoder:

| Architecture | Test File(s) |
|--------------|-------------|
| MIPS | `decoder-mips/src/tests.rs` |
| RISC-V | `decoder-riscv/src/tests.rs` |
| x86_64 (Protected Mode) | `decoder-x86_64/src/protected_mode/tests/evex_generated.rs` |
| x86_64 (Long Mode) | `decoder-x86_64/src/long_mode/tests/evex_generated.rs` <br> `decoder-x86_64/src/long_mode/tests/mod.rs` |

Sources: [decoder-mips/src/tests.rs:1](), [decoder-riscv/src/tests.rs:1](), [decoder-x86_64/src/protected_mode/tests/evex_generated.rs:1](), [decoder-x86_64/src/long_mode/tests/evex_generated.rs:1](), [decoder-x86_64/src/long_mode/tests/mod.rs:1]()

## Adding New Tests

### For MIPS Tests

```rust
#[test]
fn instruction_test() {
    test_display(&[0x09, 0x00, 0x00, 0x00], "j 0x0");
}
```

Sources: [decoder-mips/src/tests.rs:22-25]()

### For x86_64 Tests

```rust
#[test]
fn x86_test() {
    // Standard instruction test
    test_display(&[0x33, 0x08], "xor ecx, dword [rax]");
    
    // For AVX instructions with feature detection:
    test_avx_full(&[0x62, 0xf1, 0x7c, 0x8d, 0x10, 0xca], "vmovups xmm1{k5}{z}, xmm2");
}
```

Sources: [decoder-x86_64/src/long_mode/tests/mod.rs:77-82](), [decoder-x86_64/src/protected_mode/tests/evex_generated.rs:67-73]()

### For RISC-V Tests

Use the `decode_instructions!` macro with assembly code:

```rust
#[test]
fn riscv_test() -> Result<(), Box<dyn std::error::Error>> {
    let decoded = decode_instructions!(
        "
        .global _start
        _start:
            li a0, 0
            ret
        "
    );

    let expected = [
        "c.li a0, 0",
        "ret",
    ];

    // Compare expected vs actual output
    for (expected, actual) in expected.iter().zip(decoded) {
        if *expected != actual {
            panic!("instructions don't match");
        }
    }

    Ok(())
}
```

Sources: [decoder-riscv/src/tests.rs:91-121]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/Cargo.toml](config/Cargo.toml)
- [config/src/lib.rs](config/src/lib.rs)
- [example_config.yaml](example_config.yaml)
- [gui/src/style.rs](gui/src/style.rs)
- [gui/src/widgets/donut.rs](gui/src/widgets/donut.rs)
- [gui/src/widgets/mod.rs](gui/src/widgets/mod.rs)
- [gui/src/widgets/text_select.rs](gui/src/widgets/text_select.rs)

</details>



The Configuration System in BiTE provides a mechanism for customizing the appearance and behavior of the user interface. It focuses primarily on color scheme customization, allowing users to define colors for syntax highlighting, UI elements, backgrounds, and other visual components. This system loads user preferences from a YAML configuration file and makes them accessible throughout the application.

Sources: [config/src/lib.rs:1-294](), [example_config.yaml:1-41]()

## Configuration File Location

BiTE looks for a configuration file at a platform-specific standard location:

- Linux/Windows: `$HOME/.local/share/bite/config.yaml`
- macOS: `$HOME/Library/Application Support/bite/config.yaml`

If no configuration file is found or if parsing fails, the system falls back to default values defined in the code.

Sources: [example_config.yaml:1-3](), [config/src/lib.rs:255-277]()

## Configuration System Architecture

The configuration system is implemented in the `config` crate and provides global access to user preferences across the application.

### Configuration Loading Process

```mermaid
flowchart TD
    A["Application Start"] --> B["Config::parse()"]
    B --> C["Find Config Directory"]
    C --> D["Read config.yaml"]
    D --> E{"File Found?"}
    E -->|"Yes"| F["Parse YAML with serde"]
    E -->|"No"| G["Use Default Values"]
    F --> H{"Parse Success?"}
    H -->|"Yes"| I["Create Config Struct"]
    H -->|"No"| J["Log Warning"]
    J --> G
    G --> I
    I --> K["Store in static CONFIG"]
    K --> L["Access via CONFIG throughout application"]
```

The configuration is loaded once at startup and stored in a static variable using `once_cell::sync::Lazy`, making it accessible from anywhere in the codebase.

Sources: [config/src/lib.rs:255-277](), [config/src/lib.rs:3-3]()

## Configuration Data Structure

The configuration data is organized in a hierarchical structure of Rust structs that are deserialized from YAML:

```mermaid
classDiagram
    Config o-- Colors
    Colors o-- SourceColors
    Colors o-- AsmColors
    
    class Config {
        +colors: Colors
        +parse() static Config
    }
    
    class Colors {
        +src: SourceColors
        +asm: AsmColors
        +comment: Color32
        +address: Color32
        +brackets: Color32
        +bytes: Color32
        +delimiter: Color32
        +bg_primary: Color32
        +bg_secondary: Color32
        +get_by_style(style: &str) Color32
    }
    
    class SourceColors {
        +keyword: Color32
        +tipe: Color32
        +field: Color32
        +function: Color32
        +operator: Color32
        +string: Color32
        +variable: Color32
        +constant: Color32
        +highlight: Color32
    }
    
    class AsmColors {
        +section: Color32
        +opcode: Color32
        +component: Color32
        +register: Color32
        +label: Color32
        +segment: Color32
        +invalid: Color32
        +pointer: Color32
        +expr: Color32
        +immediate: Color32
        +annotation: Color32
        +primitive: Color32
        +string: Color32
    }
```

This structure directly maps to the YAML configuration file format, making it intuitive to understand and modify.

Sources: [config/src/lib.rs:10-88]()

## Configuration File Format

The configuration file uses YAML format with a structure that mirrors the Rust data structures:

```yaml
colors:
  # Source code syntax highlighting colors
  src:
    keyword: "#ff5900"    # Keywords like 'if', 'while', etc.
    tipe: "#faa51b"       # Type names
    field: "#288cc7"      # Field/property names
    function: "#02ed6e"   # Function names
    operator: "#ffa500"   # Operators
    string: "#02ed6e"     # String literals
    variable: "#d46ccb"   # Variable names
    constant: "#9b51c2"   # Constants
    highlight: "#ff6400"  # Highlighted elements
  
  # Assembly code syntax highlighting colors
  asm:
    section: "#3ebce6"     # Section names
    opcode: "#ffffff"      # Instruction opcodes
    component: "#f56281"   # Components in function names
    register: "#f56281"    # Register names
    label: "#3ebce6"       # Labels
    segment: "#02ed6e"     # Segment names
    invalid: "#ff1fff"     # Invalid elements
    pointer: "#ff4343"     # Pointer references
    expr: "#999999"        # Expressions
    immediate: "#3ebce6"   # Immediate values
    annotation: "#3ebce6"  # Annotations
    primitive: "#69b5a9"   # Primitive types
    string: "#e6ab3e"      # String literals in assembly
  
  # General UI colors
  brackets: "#606060"      # Brackets and parentheses
  comment: "#a0a0a0"       # Comments
  address: "#404040"       # Memory addresses
  bytes: "#02ed6e"         # Raw byte values
  delimiter: "#a0a0a0"     # Delimiters
  bg_primary: "#303030"    # Primary background
  bg_secondary: "#2d2d2d"  # Secondary background
```

Colors are specified as hex strings (e.g., `"#ff5900"`) and are parsed into `egui::Color32` values.

Sources: [example_config.yaml:4-41]()

## Default Values

The system provides default values for all configuration options through the `defaults` module in `config/src/lib.rs`. These defaults are used when:

1. The configuration file is not found
2. The file is found but has parsing errors
3. Specific settings are missing from the file

For example:

```rust
pub fn keyword() -> Color32 {
    Color32::from_rgb(0xff, 0x59, 0x00)
}

pub fn tipe() -> Color32 {
    Color32::from_rgb(0xfa, 0xa5, 0x1b)
}
```

The `serde` attributes on the configuration structs specify which default function to use for each field:

```rust
#[derive(Debug, Deserialize)]
pub struct SourceColors {
    #[serde(default = "defaults::keyword", deserialize_with = "color32")]
    pub keyword: Color32,
    #[serde(default = "defaults::tipe", deserialize_with = "color32")]
    pub tipe: Color32,
    // ... more fields
}
```

Sources: [config/src/lib.rs:144-253](), [config/src/lib.rs:38-58]()

## Color Parsing

The configuration system uses a custom deserializer function to parse hex color strings into `egui::Color32` values:

```rust
fn color32<'de, D: Deserializer<'de>>(deserializer: D) -> Result<Color32, D::Error> {
    struct ColorParsing;
    impl<'de> Visitor<'de> for ColorParsing {
        type Value = Color32;

        fn expecting(&self, formatter: &mut fmt::Formatter) -> fmt::Result {
            formatter.write_str("expected hex color values")
        }

        fn visit_str<E: de::Error>(self, s: &str) -> Result<Self::Value, E> {
            Color32::from_hex(s).map_err(|err| E::custom(format!("{err:?}")))
        }
    }

    deserializer.deserialize_str(ColorParsing)
}
```

This function is used in the `#[serde(deserialize_with = "color32")]` attributes on color fields.

Sources: [config/src/lib.rs:279-294]()

## Usage in the UI System

The configuration is accessed throughout the application via the global `CONFIG` variable:

```rust
pub static CONFIG: Lazy<Config> = Lazy::new(Config::parse);
```

### Application Styling

```mermaid
flowchart TD
    A["CONFIG global variable"] --> B["gui/src/style.rs"]
    B --> C["EGUI global style"]
    B --> D["STYLE global constants"]
    C --> E["Widget styling"]
    C --> F["Panel colors"]
    C --> G["Text styles"]
    C --> H["Selection colors"]
    D --> I["UI element properties"]
```

The `EGUI` and `STYLE` globals in `gui/src/style.rs` define the application's visual appearance based on the configuration:

```rust
pub static EGUI: Lazy<egui::Style> = Lazy::new(|| egui::Style {
    visuals: Visuals {
        widgets: Widgets {
            noninteractive: WidgetVisuals {
                bg_fill: CONFIG.colors.bg_secondary,
                // ...
            },
            // ...
        },
        window_fill: CONFIG.colors.bg_primary,
        panel_fill: CONFIG.colors.bg_primary,
        // ...
    },
    // ...
});
```

Sources: [config/src/lib.rs:3-3](), [gui/src/style.rs:24-135]()

### Syntax Highlighting

The `Colors` struct provides a `get_by_style` method that maps text style names to appropriate colors:

```mermaid
flowchart LR
    A["Tokenization System"] --> B["Colors::get_by_style()"]
    B --> C{"Style Matcher"}
    C -->|"keyword*"| D["src.keyword"]
    C -->|"function*"| E["src.function"]
    C -->|"type*"| F["src.tipe"]
    C -->|"variable*"| G["src.variable"]
    C -->|"comment*"| H["comment"]
    C -->|"string*"| I["src.string"]
    C -->|"number*"| J["src.constant"]
    C -->|"missing"| K["defaults::anything()"]
```

This method is used by the tokenization system to determine the appropriate color for each syntax element when rendering code in the UI.

Sources: [config/src/lib.rs:90-139]()

## Customizing BiTE

To customize BiTE's appearance:

1. Create a `config.yaml` file in the appropriate directory for your platform
2. Define your color preferences following the format shown above
3. Restart BiTE to apply the changes

If your configuration file has syntax errors or missing values, BiTE will log a warning and fall back to default values for those settings.

The example configuration file provided in the repository (`example_config.yaml`) can be used as a starting point for customization.

Sources: [example_config.yaml:1-41](), [config/src/lib.rs:255-277]()

---

# Page: Logging and Progress Reporting

# Logging and Progress Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [log/src/lib.rs](log/src/lib.rs)
- [log/src/progress.rs](log/src/progress.rs)

</details>



This document details BiTE's logging and progress reporting systems, which provide mechanisms for recording application events, displaying error messages, and reporting task progress to users. These systems are essential for debugging, error handling, and providing visual feedback during time-consuming operations.

## System Overview

The BiTE logging and progress reporting systems consist of two primary components:

1. **Logging System**: A centralized logging facility that manages message recording with support for colored text and various logging levels.
2. **Progress Reporting System**: A progress bar implementation that displays the status of ongoing operations.

```mermaid
flowchart TD
    subgraph "Logging System"
        LOGGER["LOGGER (global instance)"]
        LogMacros["Logging Macros (trace!, complex!, etc.)"]
        LoggerClass["Logger<N> Class"]
        
        LogMacros -->|"writes to"| LOGGER
        LOGGER -->|"implemented as"| LoggerClass
    end
    
    subgraph "Progress Reporting System"
        PROGRESS["PROGRESS (global instance)"]
        ProgressBar["ProgressBar Class"]
        ProgressMethods["Methods (set, step, show)"]
        
        PROGRESS -->|"implemented as"| ProgressBar
        ProgressBar -->|"provides"| ProgressMethods
    end
    
    subgraph "Integration Points"
        UIComponents["UI Components"]
        ErrorSystem["Error Dialogs"]
        
        LOGGER -->|"displayed in"| UIComponents
        LOGGER -->|"generates"| ErrorSystem
        PROGRESS -->|"displayed in"| UIComponents
    end
    
    Application["Application Code"] -->|"uses"| LogMacros
    Application -->|"updates"| PROGRESS
```

Sources: [log/src/lib.rs:1-363](), [log/src/progress.rs:1-91]()

## Logging System

The logging system provides a centralized mechanism for recording application events with support for different colors and severity levels.

### Logger Implementation

The core of the logging system is the `Logger<N>` struct, which maintains a circular buffer of message segments with associated colors:

```mermaid
classDiagram
    class "Logger<N>" {
        -segments: [(String, Color); N]
        -head: usize
        -len: usize
        +new(): Logger<N>
        +append(line: String, color: Color)
        +clear()
        -segments(): Iterator<Item = &Segment>
        +format(): LayoutJob
    }
    
    class "Color" {
        <<enumeration>>
        Red
        Green
        Blue
        Yellow
        White
        Gray
    }
    
    "Logger<N>" -- "Color"
```

The global `LOGGER` instance is a thread-safe `RwLock<Logger<1000>>` that can store up to 1000 message segments. The circular buffer implementation automatically removes oldest messages when the buffer is full.

Sources: [log/src/lib.rs:293-363]()

### Logging Macros

BiTE provides several macros for different logging purposes:

| Macro | Purpose | Implementation |
|-------|---------|----------------|
| `trace!` | Basic logging | Appends a white message to the logger |
| `complex!` | Multi-color logging | Appends multiple segments with different colors |
| `time!` | Performance timing | Times an expression and logs its duration |
| `error!` | Fatal error reporting | Shows error dialog and exits the application |
| `warning!` | Warning reporting | Shows warning dialog |
| `exit!` | Application exit | Shows dialog and exits gracefully |

Example usage of the `complex!` macro for multi-color logging:

```rust
complex!(
    w "Processing file ", // white text
    y file_path,          // yellow text
    w " with size ",      // white text
    g size_bytes          // green text
);
```

Sources: [log/src/lib.rs:11-291]()

### Error Handling

The logging system integrates with a dialog-based error reporting mechanism that provides visual feedback to users:

```mermaid
flowchart TD
    ErrorMacro["error! macro"] -->|"formats message"| MessageDialog["MessageDialog"]
    WarningMacro["warning! macro"] -->|"formats message"| MessageDialog
    ExitMacro["exit! macro"] -->|"formats message"| MessageDialog
    
    MessageDialog -->|"shows"| DialogWindow["Error/Warning Dialog Window"]
    
    ErrorMacro -->|"calls"| Exit["std::process::exit(1)"]
    ErrorMacro -->|"debug builds"| Breakpoint["int3 instruction (debugger breakpoint)"]
    ExitMacro -->|"calls"| GracefulExit["std::process::exit(0)"]
```

Sources: [log/src/lib.rs:31-110]()

## Progress Reporting System

The progress reporting system provides visual feedback for long-running operations.

### ProgressBar Implementation

The core component is the `ProgressBar` struct:

```mermaid
classDiagram
    class "ProgressBar" {
        -desc: RwLock<&'static str>
        -steps_done: AtomicUsize
        -step_count: AtomicUsize
        -size: egui::Vec2
        -bg_col: egui::Color32
        -fg_col: egui::Color32
        +new(): ProgressBar
        +unset()
        +set(desc: &'static str, step_count: usize)
        +step()
        +step_n(n: usize)
        +show(ui: &mut egui::Ui)
    }
```

The global `PROGRESS` static provides a shared instance that can be accessed from anywhere in the application.

Sources: [log/src/progress.rs:5-91](), [log/src/lib.rs:8]()

### Progress Bar Rendering

The progress bar is rendered with three components:

1. A filled bar representing completion percentage
2. A spinner animation indicating activity
3. Text showing the description and progress count

```mermaid
flowchart LR
    subgraph "ProgressBar.show()"
        LoadState["Load current state"] --> Calculate["Calculate progress fraction"]
        Calculate --> AllocateSpace["Allocate UI space"]
        AllocateSpace --> DrawBG["Draw background bar"]
        DrawBG --> DrawFG["Draw filled portion"]
        DrawFG --> DrawSpinner["Draw spinner animation"]
        DrawSpinner --> DrawText["Draw text with progress count"]
    end
```

Sources: [log/src/progress.rs:49-91]()

## Usage Patterns

### Logging Usage

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Macros as "Logging Macros"
    participant Logger as "LOGGER"
    participant UI as "UI Components"
    
    App->>Macros: trace!("Starting operation")
    Macros->>Logger: append("Starting operation", White)
    App->>Macros: complex!(w "Found ", g "10", w " items")
    Macros->>Logger: append("Found ", White)
    Macros->>Logger: append("10", Green)
    Macros->>Logger: append(" items", White)
    
    Note over App,Logger: Later, during UI rendering
    UI->>Logger: format()
    Logger-->>UI: LayoutJob with formatted content
    UI->>UI: Display formatted log
```

### Progress Reporting Usage

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Progress as "PROGRESS"
    participant UI as "UI Components"
    
    App->>Progress: set("Processing files", 100)
    
    loop For each file
        App->>App: Process file
        App->>Progress: step()
    end
    
    Note over App,Progress: During UI rendering
    UI->>Progress: show(ui)
    Progress->>UI: Render progress bar
```

Sources: [log/src/lib.rs:121-131](), [log/src/progress.rs:30-47]()

## Integration with UI

The logging and progress reporting systems integrate with the BiTE GUI system (covered in section [4]()) through:

1. The `Logger.format()` method, which converts log messages to an `egui::LayoutJob` for rendering
2. The `ProgressBar.show()` method, which renders the progress bar within an `egui::Ui`

```mermaid
flowchart TD
    subgraph "UI System"
        PanelTypes["Panel Types"] --> TerminalPane["Terminal Pane"]
        PanelTypes --> StatusPane["Status Bar"]
    end
    
    subgraph "Logging System"
        LOGGER
    end
    
    subgraph "Progress System"
        PROGRESS
    end
    
    LOGGER -->|"format() -> LayoutJob"| TerminalPane
    PROGRESS -->|"show(ui)"| StatusPane
```

Sources: [log/src/lib.rs:336-362](), [log/src/progress.rs:49-91]()

## Best Practices

### Logging Best Practices

1. Use `trace!` for general informational messages
2. Use `complex!` for formatted messages that require visual differentiation
3. Use `time!` to measure performance of critical operations
4. Use `error!` for fatal errors that require application termination
5. Use `warning!` for non-fatal issues that should be brought to user attention

### Progress Reporting Best Practices

1. Call `PROGRESS.set()` at the beginning of a long-running operation
2. Ensure the `step_count` accurately reflects the total work
3. Call `PROGRESS.step()` or `PROGRESS.step_n()` as work is completed
4. For operations where the total work is unknown, use a large step count and update frequently

Sources: [log/src/lib.rs:11-110](), [log/src/progress.rs:30-47]()