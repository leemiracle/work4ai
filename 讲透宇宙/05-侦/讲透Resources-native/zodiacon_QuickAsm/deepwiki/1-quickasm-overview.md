<!-- source: DeepWiki mcp.deepwiki.com · repo zodiacon/QuickAsm · page 1 QuickAsm Overview · fetched 2026-11-16 -->

# QuickAsm Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [LICENSE.txt](LICENSE.txt)
- [QuickAsm/pch.h](QuickAsm/pch.h)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of QuickAsm, an experimental x86/x64 assembly development environment that integrates multiple assembly engines, disassembly capabilities, and CPU emulation functionality. QuickAsm serves as a complete development platform for assembly language programming, combining code editing, assembling, disassembling, debugging, and execution capabilities in a single wxWidgets-based application.

For detailed information about specific subsystems, see [Architecture Overview](#3), [Core Application Framework](#4), [Assembly System](#5), [Emulation and Debugging](#6), and [User Interface Components](#7).

## System Architecture Overview

QuickAsm implements a modular architecture centered around the `MainFrame` class, which orchestrates multiple specialized subsystems. The application integrates three major external engines through wrapper classes and provides a rich set of custom UI components for assembly development.

```mermaid
graph TB
    subgraph "Application Layer"
        App["App"]
        MainFrame["MainFrame"]
    end
    
    subgraph "UI Components"
        AssemblyEditCtrl["AssemblyEditCtrl"]
        wxHexView["wxHexView"]
        HexViewPanel["HexViewPanel"]
        RegisterInfo["RegisterInfo"]
        LocalArtProvider["LocalArtProvider"]
    end
    
    subgraph "Assembly Engines"
        AssemblerBase["AssemblerBase"]
        KeystoneAssembler["KeystoneAssembler"]
        NasmAssembler["NasmAssembler"]
    end
    
    subgraph "Processing Engines"
        CapstoneEngine["CapstoneEngine"]
        UnicornEngine["UnicornEngine"]
    end
    
    subgraph "External Libraries"
        keystone_h["keystone/keystone.h"]
        capstone_h["capstone/capstone.h"]
        unicorn_h["unicorn/unicorn.h"]
        wxWidgets["wxWidgets Framework"]
        nasm_exe["nasm.exe"]
    end
    
    subgraph "Supporting Libraries"
        HexViewLib["HexView Static Library"]
        x64TypesLib["x64Types"]
        HelpersLib["Helpers"]
    end
    
    App --> MainFrame
    MainFrame --> AssemblyEditCtrl
    MainFrame --> wxHexView
    MainFrame --> HexViewPanel
    MainFrame --> RegisterInfo
    MainFrame --> LocalArtProvider
    MainFrame --> AssemblerBase
    MainFrame --> CapstoneEngine
    MainFrame --> UnicornEngine
    
    AssemblerBase --> KeystoneAssembler
    AssemblerBase --> NasmAssembler
    
    KeystoneAssembler --> keystone_h
    NasmAssembler --> nasm_exe
    CapstoneEngine --> capstone_h
    UnicornEngine --> unicorn_h
    
    wxHexView --> HexViewLib
    UnicornEngine --> x64TypesLib
    MainFrame --> HelpersLib
    
    AssemblyEditCtrl --> wxWidgets
    wxHexView --> wxWidgets
    HexViewPanel --> wxWidgets
    MainFrame --> wxWidgets
```

Sources: [README.md:3-15](), [QuickAsm/pch.h:3-25]()

## Key Features and Capabilities

QuickAsm provides a comprehensive set of features for x86/x64 assembly development:

| Feature Category | Capabilities | Implementation |
|------------------|-------------|----------------|
| **Code Editing** | ASM file editing, opening, saving with undo/redo support | `AssemblyEditCtrl` with syntax highlighting |
| **Assembly** | Dual assembler support (NASM and Keystone Engine) | `AssemblerBase`, `NasmAssembler`, `KeystoneAssembler` |
| **Disassembly** | Machine code to assembly conversion | `CapstoneEngine` wrapper |
| **Emulation** | CPU emulation and code execution | `UnicornEngine` wrapper |
| **Debugging** | Breakpoint management, register/memory manipulation | Integrated debugging system |
| **Visualization** | Register display, memory/hex viewing | `RegisterInfo`, `wxHexView`, `HexViewPanel` |

### Assembly Engine Support

The system supports two distinct assembly approaches:

- **Keystone Engine Integration**: In-process assembly through the `KeystoneAssembler` class, providing fast assembly without external dependencies
- **NASM External Process**: Traditional NASM assembler integration via `NasmAssembler`, requiring `nasm.exe` in the output directory

Sources: [README.md:7-14](), [README.md:18-27]()

## Technology Stack and Dependencies

QuickAsm is built on a foundation of established libraries and frameworks, managed through vcpkg for consistent dependency resolution.

### Core Framework
- **wxWidgets**: Cross-platform GUI framework providing the application foundation
- **STL/Standard C++**: Modern C++ features including `std::string`, `std::vector`, `std::unordered_map`, `std::memory`

### External Engines
- **Unicorn Engine**: Multi-architecture CPU emulator framework
- **Capstone Engine**: Multi-architecture disassembler framework  
- **Keystone Engine**: Multi-architecture assembler framework
- **NASM**: Traditional x86/x64 assembler (external binary)

### Supporting Libraries
- **Windows Implementation Library (WIL)**: Resource management and Windows API helpers
- **HexView Static Library**: Custom hex data visualization components

Sources: [QuickAsm/pch.h:1-25](), [README.md:16-29]()

## Core Component Relationships

The following diagram illustrates the data flow and component interactions within QuickAsm, showing how user input progresses through the system's processing pipeline.

```mermaid
flowchart TD
    UserInput["User Assembly Code"] --> AssemblyEditCtrl["AssemblyEditCtrl<br/>(Code Editor)"]
    
    AssemblyEditCtrl --> MainFrame["MainFrame<br/>(Central Orchestrator)"]
    
    MainFrame --> AssemblerChoice{"Assembler Selection"}
    AssemblerChoice -->|"Keystone"| KeystoneAssembler["KeystoneAssembler"]
    AssemblerChoice -->|"NASM"| NasmAssembler["NasmAssembler"]
    
    KeystoneAssembler --> MachineCode["Machine Code<br/>(Binary Output)"]
    NasmAssembler --> MachineCode
    
    MachineCode --> ProcessingPath{"Processing Direction"}
    
    ProcessingPath -->|"Display"| wxHexView["wxHexView<br/>(Hex Viewer)"]
    ProcessingPath -->|"Disassemble"| CapstoneEngine["CapstoneEngine<br/>(Disassembler)"]
    ProcessingPath -->|"Execute"| UnicornEngine["UnicornEngine<br/>(CPU Emulator)"]
    
    CapstoneEngine --> DisassemblyOutput["Disassembled Code"]
    DisassemblyOutput --> AssemblyEditCtrl
    
    UnicornEngine --> RegisterInfo["RegisterInfo<br/>(CPU State Display)"]
    UnicornEngine --> MemoryState["Memory State Updates"]
    MemoryState --> wxHexView
    
    UnicornEngine --> BreakpointSystem["Breakpoint Management"]
    BreakpointSystem --> MainFrame
    
    MainFrame --> LocalArtProvider["LocalArtProvider<br/>(UI Resources)"]
```

### Component Integration Points

The `MainFrame` class serves as the primary integration hub, coordinating interactions between:

- **Input/Output Components**: `AssemblyEditCtrl` for code editing, `wxHexView` and `HexViewPanel` for data visualization
- **Processing Engines**: `AssemblerBase` abstraction layer managing `KeystoneAssembler` and `NasmAssembler` implementations
- **Analysis Tools**: `CapstoneEngine` for disassembly, `UnicornEngine` for emulation and debugging
- **Supporting Systems**: `RegisterInfo` for CPU state management, `LocalArtProvider` for UI resources

Sources: [README.md:9-14](), [QuickAsm/pch.h:22-24]()

## Development Workflow

QuickAsm supports a comprehensive assembly development cycle:

1. **Code Editing**: Users write assembly code in the `AssemblyEditCtrl` component with syntax highlighting
2. **Assembly**: Code is processed through either `KeystoneAssembler` or `NasmAssembler` to generate machine code
3. **Visualization**: Generated machine code is displayed in `wxHexView` components for inspection
4. **Analysis**: `CapstoneEngine` can disassemble machine code back to human-readable assembly
5. **Execution**: `UnicornEngine` provides CPU emulation for code execution and debugging
6. **Debugging**: Breakpoint management, register manipulation, and memory inspection through integrated tools

This workflow is supported by the modular architecture, allowing users to iterate between editing, assembly, and debugging phases efficiently.

Sources: [README.md:9-14](), [QuickAsm/pch.h:3-25]()

---

