<!-- source: DeepWiki mcp.deepwiki.com · repo zodiacon/QuickAsm · page 3 Architecture Overview · fetched 2026-11-16 -->

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [QuickAsm/MainFrame.cpp](QuickAsm/MainFrame.cpp)
- [QuickAsm/QuickAsm.vcxproj.filters](QuickAsm/QuickAsm.vcxproj.filters)
- [QuickAsm/pch.h](QuickAsm/pch.h)

</details>



This document provides a comprehensive overview of QuickAsm's system architecture, illustrating how the main components interact to create a complete x86/x64 assembly development environment. The architecture demonstrates a modular design with clear separation of concerns between user interface, assembly processing, disassembly, and emulation subsystems.

For detailed information about specific components, see [Core Application Framework](#4) for the main application structure, [Assembly System](#5) for assembler and disassembler details, [Emulation and Debugging](#6) for CPU emulation capabilities, and [User Interface Components](#7) for specialized GUI controls.

## System Architecture Overview

The QuickAsm architecture follows a layered approach with `MainFrame` serving as the central orchestrator that coordinates all subsystems. The system integrates multiple external engines through wrapper classes and provides a unified interface for assembly development.

### High-Level Component Structure

```mermaid
graph TB
    subgraph "Application Layer"
        App["App<br/>wxApp Entry Point"]
        MainFrame["MainFrame<br/>Central Orchestrator"]
    end
    
    subgraph "UI Framework Layer"
        AssemblyEditCtrl["AssemblyEditCtrl<br/>Code Editor"]
        wxHexView["wxHexView<br/>Memory Viewer"]
        RegisterInfo["RegisterInfo<br/>CPU State Display"]
        LocalArtProvider["LocalArtProvider<br/>Icon Management"]
    end
    
    subgraph "Processing Layer"
        AssemblerBase["AssemblerBase<br/>Abstract Interface"]
        KeystoneAssembler["KeystoneAssembler<br/>Keystone Wrapper"]
        NasmAssembler["NasmAssembler<br/>NASM Wrapper"]
        CapstoneEngine["CapstoneEngine<br/>Disassembly Engine"]
        UnicornEngine["UnicornEngine<br/>CPU Emulator"]
    end
    
    subgraph "External Engines"
        Keystone["Keystone Engine<br/>Multi-arch Assembler"]
        NASM["NASM Binary<br/>External Process"]
        Capstone["Capstone Engine<br/>Disassembler"]
        Unicorn["Unicorn Engine<br/>CPU Emulator"]
    end
    
    subgraph "Support Systems"
        Helpers["Helpers<br/>Utility Functions"]
        HexViewLib["HexView Library<br/>Binary Display"]
        x64Types["x64Types DLL<br/>Architecture Definitions"]
    end
    
    App --> MainFrame
    MainFrame --> AssemblyEditCtrl
    MainFrame --> wxHexView
    MainFrame --> RegisterInfo
    MainFrame --> LocalArtProvider
    MainFrame --> AssemblerBase
    MainFrame --> CapstoneEngine
    MainFrame --> UnicornEngine
    MainFrame --> Helpers
    
    AssemblerBase --> KeystoneAssembler
    AssemblerBase --> NasmAssembler
    
    KeystoneAssembler --> Keystone
    NasmAssembler --> NASM
    CapstoneEngine --> Capstone
    UnicornEngine --> Unicorn
    
    wxHexView --> HexViewLib
    UnicornEngine --> x64Types
    RegisterInfo --> x64Types
```

**Sources:** [QuickAsm/MainFrame.cpp:1-107](), [QuickAsm/QuickAsm.vcxproj.filters:1-232](), [QuickAsm/pch.h:1-26]()

### Core Architectural Patterns

QuickAsm employs several key architectural patterns:

| Pattern | Implementation | Purpose |
|---------|----------------|---------|
| **Central Orchestrator** | `MainFrame` class | Coordinates all subsystems and manages application state |
| **Abstract Factory** | `AssemblerBase` with concrete implementations | Supports multiple assembler backends |
| **Wrapper/Adapter** | Engine wrapper classes | Provides unified interface to external libraries |
| **Observer** | wxWidgets event system | Handles UI events and state changes |
| **Strategy** | Pluggable assembler selection | Allows runtime switching between NASM and Keystone |

**Sources:** [QuickAsm/MainFrame.cpp:102-103](), [QuickAsm/AssemblerBase.h](), [QuickAsm/KeystoneAssembler.h](), [QuickAsm/NasmAssembler.h]()

## Data Flow Architecture

The system processes assembly code through a well-defined pipeline from source code to executable machine code, with multiple paths for analysis and debugging.

### Assembly Processing Pipeline

```mermaid
flowchart TD
    UserInput["User Input<br/>Assembly Source"] --> AssemblyEditCtrl["AssemblyEditCtrl<br/>m_AsmSource"]
    
    AssemblyEditCtrl --> MainFrame["MainFrame<br/>Central Coordinator"]
    
    MainFrame --> AssemblerSelection{"Assembler Selection<br/>m_AssemblerIndex"}
    AssemblerSelection -->|"Index 0"| KeystoneAssembler["KeystoneAssembler<br/>In-Process"]
    AssemblerSelection -->|"Index 1"| NasmAssembler["NasmAssembler<br/>External Process"]
    
    KeystoneAssembler --> MachineCode["Machine Code<br/>m_AsmBytes"]
    NasmAssembler --> MachineCode
    
    MachineCode --> ProcessingBranch{"Processing Branch"}
    
    ProcessingBranch -->|"Display"| HexDisplay["wxHexView<br/>m_MemoryView"]
    ProcessingBranch -->|"Disassemble"| CapstoneEngine["CapstoneEngine<br/>cs.Disassemble()"]
    ProcessingBranch -->|"Execute"| UnicornEngine["UnicornEngine<br/>m_Emulator"]
    
    CapstoneEngine --> InstructionList["Instruction List<br/>m_Instructions"]
    InstructionList --> DisassemblyDisplay["AssemblyEditCtrl<br/>m_DisamSource"]
    
    UnicornEngine --> CPUState["CPU State<br/>Registers & Memory"]
    CPUState --> RegisterDisplay["RegisterInfo<br/>m_RegistersList"]
    CPUState --> MemoryDisplay["Memory Updates<br/>m_Memory"]
    MemoryDisplay --> HexDisplay
    
    UnicornEngine --> BreakpointSystem["Breakpoint System<br/>m_Breakpoints"]
    BreakpointSystem --> DebugControl["Debug Control<br/>Step/Continue"]
```

**Sources:** [QuickAsm/MainFrame.cpp:663-688](), [QuickAsm/MainFrame.cpp:690-721](), [QuickAsm/MainFrame.cpp:444-474]()

### Event-Driven State Management

The application uses an event-driven architecture where user interactions trigger state updates across multiple subsystems:

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Assembling : "Assemble Command<br/>wxID_ASSEMBLE"
    Assembling --> Idle : "Assembly Complete<br/>Success/Error"
    Assembling --> Ready : "Assembly Success<br/>m_AsmBytes populated"
    
    Ready --> Running : "Run Command<br/>wxID_RUN"
    Ready --> Stepping : "Step Command<br/>wxID_STEPOVER"
    
    Running --> Breakpoint : "Breakpoint Hit<br/>EmulatorMessage::BreakpointHit"
    Running --> Idle : "Execution Complete<br/>EmulatorMessage::RunComplete"
    Running --> Idle : "Stop Command<br/>wxID_STOP"
    
    Breakpoint --> Running : "Continue<br/>SetEvent(m_hContinueEvent)"
    Breakpoint --> Idle : "Stop<br/>SetEvent(m_hStopEvent)"
    
    Stepping --> Ready : "Step Complete"
    Stepping --> Breakpoint : "Step to Breakpoint"
```

**Sources:** [QuickAsm/MainFrame.cpp:109-144](), [QuickAsm/MainFrame.cpp:444-496]()

## Engine Integration Architecture

QuickAsm integrates with four major external engines through a consistent wrapper pattern that provides unified interfaces while maintaining the flexibility of each engine.

### Multi-Engine Integration Pattern

```mermaid
graph TB
    subgraph "QuickAsm Application"
        MainFrame["MainFrame<br/>Engine Coordinator"]
        
        subgraph "Wrapper Layer"
            KeystoneAssembler["KeystoneAssembler<br/>ks_engine wrapper"]
            NasmAssembler["NasmAssembler<br/>Process wrapper"]
            CapstoneEngine["CapstoneEngine<br/>cs_engine wrapper"]
            UnicornEngine["UnicornEngine<br/>uc_engine wrapper"]
        end
        
        subgraph "Abstract Interfaces"
            AssemblerBase["AssemblerBase<br/>Common interface"]
        end
    end
    
    subgraph "External Libraries"
        KeystoneLib["Keystone Library<br/>keystone.dll"]
        NasmBinary["NASM Executable<br/>nasm.exe"]
        CapstoneLib["Capstone Library<br/>capstone.dll"]
        UnicornLib["Unicorn Library<br/>unicorn.dll"]
    end
    
    MainFrame --> AssemblerBase
    MainFrame --> CapstoneEngine
    MainFrame --> UnicornEngine
    
    AssemblerBase --> KeystoneAssembler
    AssemblerBase --> NasmAssembler
    
    KeystoneAssembler -.->|"Direct API calls"| KeystoneLib
    NasmAssembler -.->|"Process execution"| NasmBinary
    CapstoneEngine -.->|"Direct API calls"| CapstoneLib
    UnicornEngine -.->|"Direct API calls"| UnicornLib
```

**Sources:** [QuickAsm/MainFrame.cpp:102-103](), [QuickAsm/KeystoneAssembler.h](), [QuickAsm/NasmAssembler.h](), [QuickAsm/CapstoneEngine.h](), [QuickAsm/UnicornEngine.h]()

### Engine Capability Matrix

| Engine | Purpose | Integration Type | Key Features |
|--------|---------|------------------|--------------|
| **Keystone** | Assembly | In-process library | Multi-architecture support, fast execution |
| **NASM** | Assembly | External process | Advanced macro support, compatibility |
| **Capstone** | Disassembly | In-process library | Detailed instruction analysis |
| **Unicorn** | Emulation | In-process library | CPU state manipulation, breakpoints |

**Sources:** [QuickAsm/pch.h:22-24](), [QuickAsm/MainFrame.cpp:664-665]()

## Component Interaction Patterns

The system demonstrates sophisticated interaction patterns between components, particularly in the coordination of UI updates and state synchronization.

### UI Coordination Pattern

```mermaid
sequenceDiagram
    participant User
    participant AssemblyEditCtrl as "AssemblyEditCtrl<br/>m_AsmSource"
    participant MainFrame as "MainFrame<br/>Orchestrator"
    participant Assembler as "AssemblerBase<br/>Selected Engine"
    participant CapstoneEngine as "CapstoneEngine<br/>Disassembler"
    participant UnicornEngine as "UnicornEngine<br/>Emulator"
    participant DisasmView as "AssemblyEditCtrl<br/>m_DisamSource"
    
    User->>AssemblyEditCtrl: "Type assembly code"
    AssemblyEditCtrl->>MainFrame: "wxEVT_STC_UPDATEUI"
    MainFrame->>MainFrame: "Enable(wxID_ASSEMBLE, true)"
    
    User->>MainFrame: "Click Assemble (F7)"
    MainFrame->>Assembler: "Assemble(text)"
    Assembler-->>MainFrame: "AssemblerResults"
    MainFrame->>MainFrame: "m_AsmBytes = results.Bytes"
    
    MainFrame->>CapstoneEngine: "Disassemble(m_AsmBytes)"
    CapstoneEngine-->>MainFrame: "m_Instructions"
    MainFrame->>DisasmView: "SetText(disassembly)"
    
    MainFrame->>UnicornEngine: "Open(arch, mode)"
    MainFrame->>UnicornEngine: "WriteMemory(instructions)"
    MainFrame->>MainFrame: "Enable(wxID_RUN, true)"
```

**Sources:** [QuickAsm/MainFrame.cpp:208-226](), [QuickAsm/MainFrame.cpp:663-688](), [QuickAsm/MainFrame.cpp:690-721]()

### Memory and Register Synchronization

The system maintains consistent views of CPU state across multiple UI components through a centralized update mechanism:

```mermaid
graph LR
    subgraph "State Sources"
        UnicornEngine["UnicornEngine<br/>m_Emulator"]
        Memory["Memory Buffer<br/>m_Memory"]
    end
    
    subgraph "Synchronization Hub"
        UpdateEmulatorState["UpdateEmulatorState()<br/>Central Update"]
        ShowRegisters["ShowRegisters()<br/>Register Refresh"]
    end
    
    subgraph "UI Components"
        RegistersList["RegistersList<br/>m_RegistersList"]
        HexView["wxHexView<br/>m_MemoryView"]
        StatusBar["StatusBar<br/>Current State"]
    end
    
    UnicornEngine --> UpdateEmulatorState
    Memory --> UpdateEmulatorState
    
    UpdateEmulatorState --> ShowRegisters
    UpdateEmulatorState --> RegistersList
    UpdateEmulatorState --> HexView
    UpdateEmulatorState --> StatusBar
    
    ShowRegisters --> RegistersList
```

**Sources:** [QuickAsm/MainFrame.cpp:519-526](), [QuickAsm/MainFrame.cpp:374-393](), [QuickAsm/MainFrame.cpp:528-551]()

## Extensibility and Modularity

The architecture supports extensibility through well-defined interfaces and modular design principles. New assemblers can be added by implementing the `AssemblerBase` interface, and new UI components can be integrated through the existing event system.

### Plugin Architecture for Assemblers

The `AssemblerBase` abstraction enables runtime selection and easy addition of new assembler backends:

```mermaid
classDiagram
    class AssemblerBase {
        <<abstract>>
        +SetValue(key, value)
        +Assemble(text) AssemblerResults
        #ValidateSettings() bool
    }
    
    class KeystoneAssembler {
        -ks_engine* engine
        +Assemble(text) AssemblerResults
        +SetValue(key, value)
    }
    
    class NasmAssembler {
        -string nasmPath
        +Assemble(text) AssemblerResults
        +SetValue(key, value)
    }
    
    class MainFrame {
        -vector~unique_ptr~AssemblerBase~~ m_Assemblers
        -int m_AssemblerIndex
        +Assemble(text)
    }
    
    AssemblerBase <|-- KeystoneAssembler
    AssemblerBase <|-- NasmAssembler
    MainFrame --> AssemblerBase : "uses"
```

**Sources:** [QuickAsm/MainFrame.cpp:102-103](), [QuickAsm/MainFrame.cpp:664](), [QuickAsm/AssemblerBase.h]()

This architecture provides a solid foundation for a comprehensive assembly development environment while maintaining clean separation of concerns and extensibility for future enhancements.

---

