# Page: QuickAsm Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [LICENSE.txt](LICENSE.txt)
- [QuickAsm/App.cpp](QuickAsm/App.cpp)
- [QuickAsm/QuickAsm.vcxproj](QuickAsm/QuickAsm.vcxproj)
- [README.md](README.md)

</details>



This document provides instructions for building, configuring, and running QuickAsm from source. It covers dependency management, build configuration, and initial setup required to get the application running.

For information about the overall system architecture and component relationships, see [Architecture Overview](#3). For details about specific UI components and their functionality, see [User Interface Components](#7).

## Prerequisites

QuickAsm is a Windows-native application built with Visual Studio and wxWidgets. The following tools and libraries are required:

### Development Environment
- **Visual Studio 2022** with C++ development tools
- **Windows 10 SDK** (version 10.0 or later)
- **Vcpkg** package manager for dependency management

### Required Libraries
QuickAsm depends on several external libraries that must be installed via Vcpkg:

| Library | Purpose | Vcpkg Package |
|---------|---------|---------------|
| wxWidgets | Cross-platform GUI framework | Manual installation required |
| Capstone Engine | Multi-architecture disassembler | `capstone[x86]:x64-windows` |
| Keystone Engine | Multi-architecture assembler | `keystone:x64-windows` |
| Unicorn Engine | CPU emulator framework | `unicorn:x64-windows` |

### External Tools
- **NASM Assembler** - Optional external assembler binary (`nasm.exe`)

**Sources:** [README.md:1-35](), [QuickAsm/QuickAsm.vcxproj:21-27]()

## Dependency Installation

### Vcpkg Setup

Install the required engines using Vcpkg with both dynamic and static variants:

```cmd
vcpkg install unicorn:x64-windows
vcpkg install unicorn:x64-windows-static
vcpkg install capstone[x86]:x64-windows
vcpkg install capstone[x86]:x64-windows-static
vcpkg install keystone:x64-windows
vcpkg install keystone:x64-windows-static
```

### wxWidgets Installation

wxWidgets requires manual installation:

1. Clone the wxWidgets repository: `git clone https://github.com/wxWidgets/wxWidgets.git`
2. Set the `WXWIN` environment variable to the wxWidgets installation directory
3. Build wxWidgets according to their documentation

**Note:** The project uses a custom wxWidgets build with static CRT linking. You may need to modify project properties to use dynamic CRT linking if using standard wxWidgets builds.

### NASM Installation

For external NASM assembly support:

1. Download NASM from the [official site](https://nasm.us/)
2. Place `nasm.exe` in the output directory alongside the built executable

**Sources:** [README.md:16-30](), [QuickAsm/QuickAsm.vcxproj:141-142]()

## Build Configuration

### Project Structure

```mermaid
graph TB
    Solution["QuickAsm.sln"]
    MainProject["QuickAsm.vcxproj<br/>Main Application"]
    HexViewLib["HexView.vcxproj<br/>Static Library"]
    
    Solution --> MainProject
    Solution --> HexViewLib
    MainProject --> HexViewLib
    
    subgraph "Build Outputs"
        Executable["QuickAsm.exe"]
        StaticLib["HexView.lib"]
    end
    
    MainProject --> Executable
    HexViewLib --> StaticLib
```

### Build Settings

The project supports multiple build configurations:

| Configuration | Platform | CRT Linking | Vcpkg Mode |
|---------------|----------|-------------|------------|
| Debug | x64 | Static (`MultiThreadedDebug`) | Static |
| Release | x64 | Static (`MultiThreaded`) | Static |
| Debug | Win32 | Static (`MultiThreadedDebug`) | Static |
| Release | Win32 | Dynamic | Static |

### Key Preprocessor Definitions

The build system defines platform-specific macros:

- **Debug x64:** `__WXDEBUG__`, `__WXMSW__`, `_DEBUG`, `_WINDOWS`
- **Release x64:** `__WXMSW__`, `NDEBUG`, `_WINDOWS`

**Sources:** [QuickAsm/QuickAsm.vcxproj:73-87](), [QuickAsm/QuickAsm.vcxproj:123-172]()

## Building the Project

### Visual Studio Build

1. Open `QuickAsm.sln` in Visual Studio 2022
2. Ensure Vcpkg integration is configured: `vcpkg integrate install`
3. Select the desired configuration (Debug/Release) and platform (x64 recommended)
4. Build the solution (`Ctrl+Shift+B`)

### Build Dependencies

The build process includes these major components:

```mermaid
graph TB
    subgraph "Source Files"
        AppCpp["App.cpp<br/>Application Entry"]
        MainFrameCpp["MainFrame.cpp<br/>Main Window"]
        AssemblersCpp["KeystoneAssembler.cpp<br/>NasmAssembler.cpp"]
        EnginesCpp["CapstoneEngine.cpp<br/>UnicornEngine.cpp"]
        UICpp["AssemblyEditCtrl.cpp<br/>wxHexView.cpp"]
    end
    
    subgraph "Generated Outputs"
        MainExe["QuickAsm.exe"]
        HexViewLib["HexView.lib"]
    end
    
    subgraph "External Dependencies"
        wxWidgets["wxWidgets Libraries"]
        VcpkgLibs["Vcpkg Libraries<br/>(Capstone, Keystone, Unicorn)"]
        SystemLibs["System Libraries<br/>(comctl32.lib, Rpcrt4.lib)"]
    end
    
    AppCpp --> MainExe
    MainFrameCpp --> MainExe
    AssemblersCpp --> MainExe
    EnginesCpp --> MainExe
    UICpp --> MainExe
    
    HexViewLib --> MainExe
    wxWidgets --> MainExe
    VcpkgLibs --> MainExe
    SystemLibs --> MainExe
```

**Sources:** [QuickAsm/QuickAsm.vcxproj:191-217](), [QuickAsm/QuickAsm.vcxproj:254-258]()

## Running the Application

### Application Initialization

When launched, QuickAsm follows this initialization sequence:

```mermaid
flowchart TD
    Start["Application Start"]
    AppOnInit["App::OnInit()"]
    CoInitialize["CoInitializeEx()<br/>COM Initialization"]
    ArtProvider["LocalArtProvider<br/>Icon System Setup"]
    ConfigLoad["wxConfig::Get()<br/>Load Configuration"]
    MainFrameCreate["MainFrame Creation<br/>1300x900 Window"]
    ShowWindow["frame->Show(true)"]
    
    Start --> AppOnInit
    AppOnInit --> CoInitialize
    CoInitialize --> ArtProvider
    ArtProvider --> ConfigLoad
    ConfigLoad --> MainFrameCreate
    MainFrameCreate --> ShowWindow
```

### Initial Configuration

The application loads configuration settings on startup:

- **Dark Mode Setting:** Read from `DarkMode` registry key (default: 2 for auto-detection)
- **Window Geometry:** Restored from previous session
- **System Options:** `msw.remap` disabled for proper icon handling

### Application Restart

The `App` class includes restart functionality through the `Restart` member variable. When set to `true`, `App::OnExit()` will launch a new instance of the application.

**Sources:** [QuickAsm/App.cpp:7-38]()

## File Organization

The main application files are organized as follows:

| Component | Header | Implementation | Purpose |
|-----------|--------|----------------|---------|
| Application | `App.h` | `App.cpp` | wxWidgets application entry point |
| Main Window | `MainFrame.h` | `MainFrame.cpp` | Central UI orchestrator |
| Assembly Backends | `AssemblerBase.h` | Multiple `.cpp` files | Assembler abstraction and implementations |
| Engines | Various headers | `CapstoneEngine.cpp`, `UnicornEngine.cpp` | External engine wrappers |
| UI Components | Various headers | `AssemblyEditCtrl.cpp`, `wxHexView.cpp` | Specialized controls |

### Project References

The main project depends on:
- **HexView Library:** Static library providing binary data viewing capabilities
- **External Libraries:** Linked through Vcpkg integration

**Sources:** [QuickAsm/QuickAsm.vcxproj:173-190](), [QuickAsm/QuickAsm.vcxproj:254-258]()

## Initial Setup Verification

After successful build and launch, verify the installation by checking:

1. **Application Window:** Main window opens with menu bar and toolbars
2. **Assembly Editor:** Code editor area is visible for assembly input
3. **Status Bar:** Shows application status and mode information
4. **Engine Availability:** Try assembling simple code to verify engine integration

The application should be ready for assembly development workflow including code editing, assembly, disassembly, and emulation features.

**Sources:** [README.md:7-15](), [QuickAsm/App.cpp:23-26]()

---

# Page: Architecture Overview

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

# Page: Core Application Framework

# Core Application Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [QuickAsm/MainFrame.cpp](QuickAsm/MainFrame.cpp)
- [QuickAsm/MainFrame.h](QuickAsm/MainFrame.h)

</details>



This document covers the fundamental application structure of QuickAsm, focusing on the central orchestration patterns and framework architecture that bind together the various subsystems. The framework is built around a single main window that coordinates UI components, assembly engines, and debugging tools through a unified event-driven architecture.

For detailed information about application initialization and configuration management, see [Application Lifecycle](#4.1). For deep technical details about UI layout and event handling within the main window, see [Main Window Orchestration](#4.2).

## Framework Architecture Overview

The QuickAsm application framework follows a centralized orchestration pattern where the `MainFrame` class serves as the primary coordinator for all major subsystems. This design provides a single point of control for managing application state, UI interactions, and cross-component communication.

### Core Framework Structure

```mermaid
graph TB
    subgraph "Application Framework"
        App["App<br/>(wxApp Entry Point)"]
        MainFrame["MainFrame<br/>(Central Orchestrator)"]
        
        subgraph "UI Management Layer"
            MenuBar["wxMenuBar<br/>(m_MenuBar)"]
            ToolBar["wxToolBar<br/>(Toolbar Controls)"]
            StatusBar["StatusBar<br/>(3-Panel Status Display)"]
            Splitters["wxSplitterWindow<br/>(m_Splitter, m_HSplitter)"]
        end
        
        subgraph "Content Areas"
            AsmSource["AssemblyEditCtrl<br/>(m_AsmSource)"]
            DisamSource["AssemblyEditCtrl<br/>(m_DisamSource)"]
            Notebook["wxNotebook<br/>(m_Notebook)"]
            RegistersList["wxListView<br/>(m_RegistersList)"]
            MemoryView["wxHexView<br/>(m_MemoryView)"]
        end
        
        subgraph "Processing Subsystems"
            Assemblers["std::vector<AssemblerBase><br/>(m_Assemblers)"]
            Emulator["UnicornEngine<br/>(m_Emulator)"]
            CapstoneDisasm["CapstoneEngine<br/>(Local Instance)"]
        end
    end
    
    App --> MainFrame
    MainFrame --> MenuBar
    MainFrame --> ToolBar
    MainFrame --> StatusBar
    MainFrame --> Splitters
    
    Splitters --> AsmSource
    Splitters --> DisamSource
    Splitters --> Notebook
    
    Notebook --> RegistersList
    Notebook --> MemoryView
    
    MainFrame --> Assemblers
    MainFrame --> Emulator
    MainFrame --> CapstoneDisasm
    
    style MainFrame fill:#f9f9f9,stroke:#333,stroke-width:3px
```

Sources: [QuickAsm/MainFrame.h:12-89](), [QuickAsm/MainFrame.cpp:34-107]()

### Component Integration Pattern

The framework uses a hub-and-spoke pattern where `MainFrame` acts as the central hub that manages direct relationships with all major components. This architecture enables coordinated updates across the UI when assembly or emulation state changes.

```mermaid
graph LR
    subgraph "Central Coordination"
        MainFrame["MainFrame"]
    end
    
    subgraph "Assembly Pipeline"
        KeystoneAsm["KeystoneAssembler"]
        NasmAsm["NasmAssembler"]
        CapstoneEng["CapstoneEngine"]
    end
    
    subgraph "Execution Environment"
        UnicornEng["UnicornEngine<br/>(m_Emulator)"]
        Memory["std::vector<uint8_t><br/>(m_Memory)"]
        Breakpoints["std::unordered_map<br/>(m_Breakpoints)"]
    end
    
    subgraph "UI State Management"
        EmulatorState["EmulatorState<br/>(m_EmulatorState)"]
        RegViewFilter["DWORD<br/>(m_RegViewFilter)"]
        AsmModeIndex["int<br/>(m_AsmModeIndex)"]
    end
    
    MainFrame --> KeystoneAsm
    MainFrame --> NasmAsm
    MainFrame --> CapstoneEng
    MainFrame --> UnicornEng
    MainFrame --> Memory
    MainFrame --> Breakpoints
    MainFrame --> EmulatorState
    MainFrame --> RegViewFilter
    MainFrame --> AsmModeIndex
    
    UnicornEng -.-> Memory
    UnicornEng -.-> Breakpoints
```

Sources: [QuickAsm/MainFrame.h:42-89](), [QuickAsm/MainFrame.cpp:102-107]()

## Main Window Initialization

The `MainFrame` constructor establishes the foundation for the entire application framework by initializing core data structures, setting up event bindings, and preparing processing engines.

### Initialization Sequence

| Phase | Components | Key Actions |
|-------|------------|-------------|
| **Memory Setup** | `m_Memory` | Allocate 64KB memory buffer |
| **Event Binding** | Event Handlers | Bind menu, toolbar, and UI events |
| **Assembler Setup** | `m_Assemblers` | Initialize Keystone and NASM assemblers |
| **Synchronization** | Win32 Events | Create continue/stop event handles |
| **UI Creation** | Window Components | Defer to `OnCreate` event handler |

Sources: [QuickAsm/MainFrame.cpp:34-107]()

### Event-Driven Architecture

The framework implements a comprehensive event binding system that routes UI interactions to appropriate handler methods. This design ensures consistent behavior across menu items, toolbar buttons, and keyboard shortcuts.

```mermaid
graph TB
    subgraph "Event Sources"
        MenuItems["Menu Items<br/>(wxID_OPEN, wxID_SAVE, etc.)"]
        ToolbarButtons["Toolbar Buttons<br/>(Same IDs as menu)"]
        KeyboardShorts["Keyboard Shortcuts<br/>(F5, F7, F9, etc.)"]
        UIControls["UI Controls<br/>(Assembly editors, hex view)"]
    end
    
    subgraph "Event Routing"
        EventBinder["wxFrame::Bind<br/>(Lambda handlers)"]
    end
    
    subgraph "Handler Methods"
        FileHandlers["File Operations<br/>(DoSaveAs, Load/Save)"]
        AssemblyHandlers["Assembly Operations<br/>(Assemble, Run, Stop)"]
        DebugHandlers["Debug Operations<br/>(ToggleBreakpoint, Step)"]
        UIHandlers["UI Updates<br/>(Enable, ShowRegisters)"]
    end
    
    MenuItems --> EventBinder
    ToolbarButtons --> EventBinder
    KeyboardShorts --> EventBinder
    UIControls --> EventBinder
    
    EventBinder --> FileHandlers
    EventBinder --> AssemblyHandlers
    EventBinder --> DebugHandlers
    EventBinder --> UIHandlers
```

Sources: [QuickAsm/MainFrame.cpp:36-100]()

## State Management System

The framework maintains application state through a collection of member variables that track UI state, execution state, and user preferences. This centralized state management enables consistent UI updates and proper coordination between subsystems.

### Core State Variables

```mermaid
graph LR
    subgraph "Execution State"
        EmulatorState["EmulatorState<br/>m_EmulatorState"]
        CurrentLine["std::atomic<int><br/>m_CurrentLine"]
        CurrentAddress["uint64_t<br/>m_CurrentAddress"]
        BreakpointAddr["std::atomic<uint64_t><br/>m_BreakpointAddress"]
    end
    
    subgraph "UI State"
        AsmModeIndex["int<br/>m_AsmModeIndex"]
        AssemblerIndex["int<br/>m_AssemblerIndex"]
        RegViewFilter["DWORD<br/>m_RegViewFilter"]
        HexViewActive["bool<br/>m_HexViewActive"]
        Modified["bool<br/>m_Modified"]
    end
    
    subgraph "Data State"
        AsmBytes["std::vector<uint8_t><br/>m_AsmBytes"]
        Instructions["std::vector<Instruction><br/>m_Instructions"]
        Memory["std::vector<uint8_t><br/>m_Memory"]
        Breakpoints["std::unordered_map<br/>m_Breakpoints"]
    end
    
    EmulatorState --> CurrentLine
    CurrentLine --> CurrentAddress
    CurrentAddress --> BreakpointAddr
    
    AsmModeIndex --> AssemblerIndex
    AssemblerIndex --> RegViewFilter
    RegViewFilter --> HexViewActive
    
    AsmBytes --> Instructions
    Instructions --> Memory
    Memory --> Breakpoints
```

Sources: [QuickAsm/MainFrame.h:70-89]()

### State Synchronization Patterns

The framework uses several patterns to maintain state consistency across UI components:

- **Centralized Updates**: The `Enable()` method synchronizes menu and toolbar states
- **Event-Driven Refresh**: UI components update automatically via event handlers
- **Cross-Component Coordination**: State changes trigger updates in related components

Sources: [QuickAsm/MainFrame.cpp:369-372](), [QuickAsm/MainFrame.cpp:519-526]()

## Component Communication Framework

The application framework facilitates communication between components through several established patterns that ensure loose coupling while maintaining functional coordination.

### Inter-Component Message Flow

```mermaid
flowchart TD
    subgraph "UI Events"
        UserAction["User Interaction"]
        MenuSelection["Menu/Toolbar Selection"]
        EditorChange["Editor Content Change"]
    end
    
    subgraph "MainFrame Processing"
        EventHandler["Event Handler Method"]
        StateUpdate["Update Internal State"]
        ComponentCoord["Coordinate Components"]
    end
    
    subgraph "Component Updates"
        UIRefresh["UI Component Refresh"]
        EngineOperation["Engine Operation"]
        DisplayUpdate["Display Update"]
    end
    
    UserAction --> EventHandler
    MenuSelection --> EventHandler
    EditorChange --> EventHandler
    
    EventHandler --> StateUpdate
    StateUpdate --> ComponentCoord
    
    ComponentCoord --> UIRefresh
    ComponentCoord --> EngineOperation
    ComponentCoord --> DisplayUpdate
    
    EngineOperation --> StateUpdate
    DisplayUpdate --> UIRefresh
```

Sources: [QuickAsm/MainFrame.cpp:208-226](), [QuickAsm/MainFrame.cpp:291-327]()

### Emulator Integration Framework

The framework provides sophisticated integration with the emulation subsystem through message-based communication and thread synchronization:

```mermaid
graph TB
    subgraph "Main Thread"
        MainFrame["MainFrame<br/>(UI Thread)"]
        MSWWindowProc["MSWWindowProc<br/>(Message Handler)"]
        EventHandlers["Event Handlers<br/>(Run, Stop, etc.)"]
    end
    
    subgraph "Worker Thread"
        RunOnThreadPool["RunOnThreadPool<br/>(Background Execution)"]
        UnicornEngine["UnicornEngine<br/>(CPU Emulation)"]
        HookCode["HookCode<br/>(Breakpoint Detection)"]
    end
    
    subgraph "Synchronization"
        ContinueEvent["m_hContinueEvent<br/>(Win32 Event)"]
        StopEvent["m_hStopEvent<br/>(Win32 Event)"]
        WindowMessages["EmulatorMessage<br/>(PostMessage)"]
    end
    
    EventHandlers --> RunOnThreadPool
    RunOnThreadPool --> UnicornEngine
    UnicornEngine --> HookCode
    
    HookCode --> WindowMessages
    WindowMessages --> MSWWindowProc
    MSWWindowProc --> MainFrame
    
    HookCode --> ContinueEvent
    HookCode --> StopEvent
    EventHandlers --> ContinueEvent
    EventHandlers --> StopEvent
```

Sources: [QuickAsm/MainFrame.cpp:109-143](), [QuickAsm/MainFrame.cpp:395-417](), [QuickAsm/MainFrame.cpp:444-496]()

The framework's architecture provides a solid foundation for the complex interactions required in an assembly development environment, with clear separation of concerns and well-defined communication patterns between components.

---

# Page: Application Lifecycle

# Application Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [QuickAsm/App.cpp](QuickAsm/App.cpp)
- [QuickAsm/App.h](QuickAsm/App.h)
- [QuickAsm/AssemblerBase.cpp](QuickAsm/AssemblerBase.cpp)
- [QuickAsm/AssemblerBase.h](QuickAsm/AssemblerBase.h)

</details>



## Purpose and Scope

This document covers the application lifecycle management in QuickAsm, focusing on the `App` class and its role in initializing, configuring, and terminating the application. The lifecycle includes COM initialization, configuration loading, UI framework setup, and optional restart functionality.

For information about the main window orchestration and UI management, see [Main Window Orchestration](#4.2). For details about the build system and project structure, see [Build System and Project Structure](#8).

## Application Entry Point

The QuickAsm application uses the wxWidgets framework's application model, with the `App` class serving as the primary entry point. The application is declared using the `wxIMPLEMENT_APP(App)` macro, which creates the necessary infrastructure for a wxWidgets application.

### App Class Structure

The `App` class inherits from `wxApp` and implements the core application lifecycle methods:

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `OnInit()` | Application initialization | `bool` |
| `OnExit()` | Application termination | `int` |

The class also maintains a `Restart` flag to control whether the application should restart after termination.

**App Class Definition**
```mermaid
classDiagram
    class wxApp {
        <<framework>>
        +OnInit() bool
        +OnExit() int
    }
    
    class App {
        +OnInit() bool
        +OnExit() int
        +Restart bool
    }
    
    wxApp <|-- App : "inherits"
```

Sources: [QuickAsm/App.h:4-11](), [QuickAsm/App.cpp:7]()

## Application Initialization Process

The `OnInit()` method orchestrates the complete application startup sequence, handling system-level initialization, configuration, and UI setup.

### Initialization Sequence

**Application Startup Flow**
```mermaid
flowchart TD
    Start["Application Start"] --> CoInit["CoInitializeEx()"]
    CoInit --> ArtProvider["wxArtProvider::Push(LocalArtProvider)"]
    ArtProvider --> SysOptions["wxSystemOptions::SetOption()"]
    SysOptions --> Config["wxConfig::Get()"]
    Config --> DarkMode["ReadLong('DarkMode', 2)"]
    DarkMode --> MainFrameCreate["new MainFrame"]
    MainFrameCreate --> FrameSetup["frame->Create() & SetSize()"]
    FrameSetup --> ShowFrame["frame->Show(true)"]
    ShowFrame --> ReturnTrue["return true"]
    
    CoInit --> |"COINIT_APARTMENTTHREADED"| CoInit
    ArtProvider --> |"Custom icon provider"| ArtProvider
    SysOptions --> |"msw.remap = 0"| SysOptions
```

Sources: [QuickAsm/App.cpp:9-28]()

### COM Initialization

The application initializes COM with specific threading model settings:

```cpp
::CoInitializeEx(nullptr, COINIT_APARTMENTTHREADED | COINIT_DISABLE_OLE1DDE);
```

This configuration ensures proper COM operation in apartment-threaded mode while disabling OLE 1.0 DDE for security.

Sources: [QuickAsm/App.cpp:10]()

### Art Provider Setup

The application registers a custom `LocalArtProvider` to manage application-specific icons and visual resources:

```cpp
wxArtProvider::Push(new LocalArtProvider);
```

This provides centralized icon management throughout the application. For more details on the visual resources system, see [Visual Resources and Icons](#7.3).

Sources: [QuickAsm/App.cpp:12]()

### System Configuration

Two key system options are configured during initialization:

1. **Control Remapping**: `wxSystemOptions::SetOption("msw.remap", 0)` disables automatic control remapping on Windows
2. **Dark Mode Support**: Configuration reading prepares for dark mode functionality (currently commented out)

Sources: [QuickAsm/App.cpp:13-21]()

## Configuration Management

The application uses wxWidgets' `wxConfig` system for persistent configuration storage. During initialization, configuration values are read to customize application behavior.

### Configuration Reading Process

```mermaid
sequenceDiagram
    participant App as "App::OnInit()"
    participant Config as "wxConfig"
    participant Registry as "Windows Registry"
    
    App->>Config: wxConfig::Get()
    Config->>Registry: Access application settings
    App->>Config: ReadLong("DarkMode", 2)
    Config-->>App: Return dark mode preference
    Note over App: Dark mode logic currently disabled
```

The configuration system reads the `DarkMode` setting with a default value of `2`, though the dark mode implementation is currently disabled in the code.

Sources: [QuickAsm/App.cpp:14-21]()

## Main Window Creation

After system initialization, the application creates and configures the main window:

### MainFrame Setup Process

| Step | Action | Method/Property |
|------|--------|-----------------|
| 1 | Instantiate | `new MainFrame` |
| 2 | Create window | `frame->Create(nullptr, wxID_ANY, L"Quick Assembler")` |
| 3 | Set dimensions | `frame->SetSize(1300, 900)` |
| 4 | Display | `frame->Show(true)` |

The main window is created with a default size of 1300x900 pixels and the title "Quick Assembler".

Sources: [QuickAsm/App.cpp:23-26]()

## Application Termination and Restart

The `OnExit()` method handles application shutdown and implements an optional restart mechanism.

### Exit Process Flow

**Application Termination Sequence**
```mermaid
flowchart TD
    OnExit["App::OnExit()"] --> CheckRestart{"Restart flag set?"}
    CheckRestart -->|Yes| GetPath["GetModuleFileName()"]
    CheckRestart -->|No| Return["return 0"]
    GetPath --> Execute["wxExecute(path)"]
    Execute --> Return
    
    GetPath --> |"MAX_PATH buffer"| GetPath
    Execute --> |"Launch new instance"| Execute
```

### Restart Functionality

The restart mechanism allows the application to relaunch itself:

1. Check the `Restart` flag
2. If set, retrieve the current executable path using `GetModuleFileName()`
3. Launch a new instance using `wxExecute()`
4. Return from the current instance

```cpp
if (Restart) {
    WCHAR path[MAX_PATH];
    ::GetModuleFileName(nullptr, path, _countof(path));
    wxExecute(path);
}
```

This functionality enables the application to restart itself for configuration changes or updates that require a fresh application state.

Sources: [QuickAsm/App.cpp:31-37]()

## Integration with Application Framework

The `App` class serves as the bridge between the wxWidgets framework and the QuickAsm-specific functionality. It coordinates with several key systems:

### System Dependencies

**Application Framework Integration**
```mermaid
graph TB
    App["App"] --> wxApp["wxApp Framework"]
    App --> LocalArtProvider["LocalArtProvider"]
    App --> wxConfig["wxConfig System"]
    App --> MainFrame["MainFrame"]
    
    wxApp --> |"Application lifecycle"| wxWidgets["wxWidgets Framework"]
    LocalArtProvider --> |"Icon management"| IconSystem["Icon Resources"]
    wxConfig --> |"Settings persistence"| Registry["Windows Registry"]
    MainFrame --> |"UI orchestration"| UISystem["UI Components"]
    
    App --> |"COM initialization"| Windows["Windows API"]
```

The application lifecycle management integrates with:
- **wxWidgets Framework**: Core application and UI infrastructure
- **Windows API**: COM initialization and process management
- **Configuration System**: Persistent settings storage
- **Art Provider System**: Custom icon and resource management
- **MainFrame**: Central UI orchestration hub

Sources: [QuickAsm/App.cpp:1-38](), [QuickAsm/App.h:1-13]()

---

# Page: Main Window Orchestration

# Main Window Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [QuickAsm/MainFrame.cpp](QuickAsm/MainFrame.cpp)
- [QuickAsm/MainFrame.h](QuickAsm/MainFrame.h)

</details>



This document covers the `MainFrame` class and its role as the central coordinator in QuickAsm's architecture. The `MainFrame` serves as the primary window that orchestrates all major subsystems including assembly engines, emulation, disassembly, and user interface components.

For information about application lifecycle and initialization, see [Application Lifecycle](#4.1). For details about individual UI components like the code editor and hex viewer, see [User Interface Components](#7).

## Purpose and Architectural Role

The `MainFrame` class acts as the central hub that coordinates all major subsystems in QuickAsm. Rather than implementing core functionality directly, it orchestrates interactions between specialized components such as assembler backends, the CPU emulator, disassembly engine, and various UI controls.

### MainFrame System Integration

```mermaid
graph TB
    subgraph "MainFrame Orchestration Layer"
        MainFrame["MainFrame<br/>Central Coordinator"]
        EventSystem["Event Handling System"]
        StateManager["Application State Management"]
    end
    
    subgraph "UI Components"
        AsmSource["m_AsmSource<br/>AssemblyEditCtrl"]
        DisamSource["m_DisamSource<br/>AssemblyEditCtrl"]
        RegistersList["m_RegistersList<br/>wxListView"]
        MemoryView["m_MemoryView<br/>wxHexView"]
        Notebook["m_Notebook<br/>wxNotebook"]
        Splitters["m_Splitter, m_HSplitter<br/>wxSplitterWindow"]
    end
    
    subgraph "Processing Engines"
        Assemblers["m_Assemblers<br/>vector<AssemblerBase>"]
        Emulator["m_Emulator<br/>UnicornEngine"]
        Disassembler["CapstoneEngine"]
    end
    
    subgraph "Data Management"
        Instructions["m_Instructions<br/>vector<Instruction>"]
        AsmBytes["m_AsmBytes<br/>vector<uint8_t>"]
        Memory["m_Memory<br/>vector<uint8_t>"]
        Breakpoints["m_Breakpoints<br/>unordered_map"]
    end
    
    MainFrame --> EventSystem
    MainFrame --> StateManager
    
    EventSystem --> AsmSource
    EventSystem --> DisamSource
    EventSystem --> RegistersList
    EventSystem --> MemoryView
    
    MainFrame --> Assemblers
    MainFrame --> Emulator
    MainFrame --> Disassembler
    
    StateManager --> Instructions
    StateManager --> AsmBytes
    StateManager --> Memory
    StateManager --> Breakpoints
    
    MainFrame --> Notebook
    MainFrame --> Splitters
```

Sources: [QuickAsm/MainFrame.h:12-89](), [QuickAsm/MainFrame.cpp:34-107]()

## UI Layout Management

The `MainFrame` creates a sophisticated multi-pane layout using wxWidgets splitter windows and notebook controls to organize the development environment.

### UI Component Hierarchy

```mermaid
graph TB
    MainFrame["MainFrame<br/>wxFrame"]
    
    subgraph "Toolbar Area"
        ToolBar["CreateToolBar()<br/>Main Toolbar"]
        AssemblerCombo["cbAsm<br/>wxComboBox"]
        AddressText["m_AddressText<br/>wxTextCtrl"]
    end
    
    subgraph "Main Content Area"
        VSplitter["m_Splitter<br/>wxSplitterWindow<br/>Vertical Split"]
        
        subgraph "Left Pane"
            AsmEditor["m_AsmSource<br/>AssemblyEditCtrl<br/>Source Code Editor"]
        end
        
        subgraph "Right Pane"
            HSplitter["m_HSplitter<br/>wxSplitterWindow<br/>Horizontal Split"]
            
            subgraph "Top Right"
                DisamEditor["m_DisamSource<br/>AssemblyEditCtrl<br/>Disassembly View"]
            end
            
            subgraph "Bottom Right"
                TabNotebook["m_Notebook<br/>wxNotebook"]
                
                subgraph "Registers Tab"
                    RegToolbar["wxToolBar<br/>Register Filter Tools"]
                    RegList["m_RegistersList<br/>wxListView"]
                end
                
                subgraph "Memory Tab"
                    MemPanel["HexViewPanel"]
                    MemToolbar["wxToolBar<br/>Grouping Tools"]
                    HexView["m_MemoryView<br/>wxHexView"]
                end
                
                subgraph "Breakpoints Tab"
                    BpPanel["wxPanel<br/>Breakpoints"]
                end
            end
        end
    end
    
    MainFrame --> ToolBar
    MainFrame --> VSplitter
    
    ToolBar --> AssemblerCombo
    ToolBar --> AddressText
    
    VSplitter --> AsmEditor
    VSplitter --> HSplitter
    
    HSplitter --> DisamEditor
    HSplitter --> TabNotebook
    
    TabNotebook --> RegToolbar
    TabNotebook --> RegList
    TabNotebook --> MemPanel
    TabNotebook --> BpPanel
    
    MemPanel --> MemToolbar
    MemPanel --> HexView
```

Sources: [QuickAsm/MainFrame.cpp:146-367](), [QuickAsm/MainFrame.cpp:197-268]()

The layout creation occurs in the `OnCreate` method, which establishes the main splitter configuration at [QuickAsm/MainFrame.cpp:197-268](). The vertical splitter separates the source code editor from the analysis panes, while the horizontal splitter divides the disassembly view from the tabbed information panels.

## Event Coordination System

The `MainFrame` implements a sophisticated event handling system that routes commands to appropriate subsystems based on context and application state.

### Event Handler Architecture

```mermaid
graph TB
    subgraph "Event Sources"
        MenuBar["m_MenuBar<br/>wxMenuBar"]
        ToolBar["GetToolBar()<br/>wxToolBar"]
        KeyEvents["Keyboard Shortcuts"]
        UIEvents["UI Component Events"]
    end
    
    subgraph "MainFrame Event Handlers"
        MenuHandler["Menu Event Handlers<br/>Bind(wxEVT_MENU, ...)"]
        ContextRouter["Context-Aware Router<br/>handler lambda"]
        FileHandler["File Operations<br/>OnOpen, OnSave, OnSaveAs"]
        AssemblyHandler["Assembly Operations<br/>OnAssemble"]
        DebugHandler["Debug Operations<br/>OnRun, OnStop, OnStep"]
        ViewHandler["View Operations<br/>Register/Memory Updates"]
    end
    
    subgraph "Target Subsystems"
        AsmSourceTarget["m_AsmSource<br/>ProcessEventLocally"]
        DisamSourceTarget["m_DisamSource<br/>ProcessEventLocally"]
        HexViewTarget["m_MemoryView<br/>ProcessCommand"]
        EmulatorTarget["m_Emulator<br/>Start/Stop/Step"]
        AssemblerTarget["m_Assemblers[index]<br/>Assemble"]
    end
    
    MenuBar --> MenuHandler
    ToolBar --> MenuHandler
    KeyEvents --> MenuHandler
    UIEvents --> MenuHandler
    
    MenuHandler --> ContextRouter
    MenuHandler --> FileHandler
    MenuHandler --> AssemblyHandler
    MenuHandler --> DebugHandler
    MenuHandler --> ViewHandler
    
    ContextRouter --> AsmSourceTarget
    ContextRouter --> DisamSourceTarget
    ContextRouter --> HexViewTarget
    
    AssemblyHandler --> AssemblerTarget
    DebugHandler --> EmulatorTarget
    ViewHandler --> EmulatorTarget
```

Sources: [QuickAsm/MainFrame.cpp:36-107](), [QuickAsm/MainFrame.cpp:39-50]()

The event coordination system uses a context-aware routing mechanism implemented at [QuickAsm/MainFrame.cpp:39-47](), which determines the appropriate target based on the currently focused control:

```cpp
auto handler = [this](auto& e) {
    auto focus = FindFocus();
    if (focus == m_AsmSource || focus == m_DisamSource) {
        focus->GetEventHandler()->ProcessEventLocally(e);
    }
    else if (m_HexViewActive) {
        m_MemoryView->ProcessCommand(e);
    }
};
```

## Assembly and Disassembly Orchestration

The `MainFrame` coordinates the complete assembly workflow, managing multiple assembler backends and integrating disassembly results with the UI.

### Assembly Workflow Coordination

```mermaid
flowchart TD
    UserInput["User Assembly Code<br/>m_AsmSource->GetText()"]
    
    subgraph "MainFrame::Assemble"
        SelectAssembler["Select Assembler<br/>m_Assemblers[m_AssemblerIndex]"]
        ConfigureAssembler["Configure Parameters<br/>SetValue(mode, address)"]
        CallAssemble["assembler->Assemble()"]
        ProcessResults["Process AssemblerResults"]
    end
    
    subgraph "Result Handling"
        CheckError{"results.Error?"}
        DisplayError["Display Error<br/>m_DisamSource->SetText()"]
        ExtractBytes["Extract Bytes<br/>m_AsmBytes = results.Bytes"]
    end
    
    subgraph "MainFrame::Disassemble"
        CreateCapstone["CapstoneEngine cs"]
        DisasmCall["cs.Disassemble()"]
        PopulateInstructions["m_Instructions = result"]
        UpdateUI["Update UI Components"]
    end
    
    subgraph "Emulator Integration"
        OpenEmulator["m_Emulator.Open()"]
        MapMemory["m_Emulator.MapHostMemory()"]
        WriteCode["m_Emulator.WriteMemory()"]
        EnableDebugging["Enable debugging tools"]
    end
    
    UserInput --> SelectAssembler
    SelectAssembler --> ConfigureAssembler
    ConfigureAssembler --> CallAssemble
    CallAssemble --> ProcessResults
    ProcessResults --> CheckError
    
    CheckError -->|Yes| DisplayError
    CheckError -->|No| ExtractBytes
    
    ExtractBytes --> CreateCapstone
    CreateCapstone --> DisasmCall
    DisasmCall --> PopulateInstructions
    PopulateInstructions --> UpdateUI
    
    UpdateUI --> OpenEmulator
    OpenEmulator --> MapMemory
    MapMemory --> WriteCode
    WriteCode --> EnableDebugging
```

Sources: [QuickAsm/MainFrame.cpp:663-688](), [QuickAsm/MainFrame.cpp:690-721]()

The assembly process begins with the `Assemble` method at [QuickAsm/MainFrame.cpp:663-688](), which selects the appropriate assembler backend, configures parameters like CPU mode and base address, and processes the results. Upon successful assembly, the system automatically triggers disassembly at [QuickAsm/MainFrame.cpp:690-721]() to populate the analysis view and prepare the emulator.

## Emulation State Management

The `MainFrame` manages the CPU emulator's lifecycle and coordinates debugging operations including breakpoint management and execution control.

### Emulator State Coordination

```mermaid
stateDiagram-v2
    [*] --> Idle
    
    state "EmulatorState Management" as States {
        Idle --> Running: Run()
        Running --> Breakpoint: BreakpointHit
        Running --> Idle: Stop() / Complete
        Breakpoint --> Running: Continue
        Breakpoint --> Idle: Stop()
    }
    
    state "Threading Coordination" as Threading {
        state "Main Thread" as MainThread {
            UIUpdates: Update UI
            EventHandling: Handle Events
            StateManagement: Manage State
        }
        
        state "Worker Thread" as WorkerThread {
            EmulatorExecution: RunOnThreadPool()
            BreakpointCheck: Hook Code
            MessagePosting: PostMessage()
        }
    }
    
    state "Synchronization" as Sync {
        ContinueEvent: m_hContinueEvent
        StopEvent: m_hStopEvent
        WindowMessages: MSWWindowProc()
    }
```

Sources: [QuickAsm/MainFrame.cpp:395-417](), [QuickAsm/MainFrame.cpp:109-144](), [QuickAsm/MainFrame.h:42-59]()

The emulator state management system uses Windows events for thread synchronization at [QuickAsm/MainFrame.cpp:105-106]() and custom window messages for cross-thread communication handled in `MSWWindowProc` at [QuickAsm/MainFrame.cpp:109-144]().

## Breakpoint Management System

The `MainFrame` implements a comprehensive breakpoint system that integrates with both the UI editor and the CPU emulator.

### Breakpoint Coordination Flow

```mermaid
graph TB
    subgraph "UI Interaction"
        MarginClick["m_DisamSource<br/>wxEVT_STC_MARGINCLICK"]
        ToggleMenu["wxID_TOGGLEBP<br/>Menu/Toolbar"]
        StepOver["wxID_STEPOVER<br/>Temporary Breakpoint"]
    end
    
    subgraph "MainFrame Breakpoint Logic"
        ToggleBreakpoint["ToggleBreakpoint(line)"]
        ValidateLine["Check line < m_Instructions.size()"]
        UIToggle["m_DisamSource->ToggleBreakpoint()"]
        CreateBP["Create BreakpointInfo"]
        StoreBP["m_Breakpoints.insert()"]
        RemoveBP["m_Breakpoints.erase()"]
    end
    
    subgraph "Emulator Integration"
        HookCode["m_Emulator.HookCode()"]
        AddressCheck["Check address in m_Breakpoints"]
        PostMessage["PostMessage(BreakpointHit)"]
        WaitForContinue["WaitForMultipleObjects()"]
    end
    
    subgraph "Breakpoint Data"
        BPStruct["BreakpointInfo<br/>{Address, Line, IsEnabled, OneShot}"]
        BPMap["m_Breakpoints<br/>unordered_map<size_t, BreakpointInfo>"]
    end
    
    MarginClick --> ToggleBreakpoint
    ToggleMenu --> ToggleBreakpoint
    StepOver --> CreateBP
    
    ToggleBreakpoint --> ValidateLine
    ValidateLine --> UIToggle
    UIToggle --> CreateBP
    CreateBP --> StoreBP
    
    StoreBP --> BPMap
    BPMap --> BPStruct
    
    HookCode --> AddressCheck
    AddressCheck --> PostMessage
    PostMessage --> WaitForContinue
```

Sources: [QuickAsm/MainFrame.cpp:498-517](), [QuickAsm/MainFrame.cpp:395-417](), [QuickAsm/MainFrame.h:54-59]()

The breakpoint system manages both persistent and temporary (one-shot) breakpoints. UI interactions trigger the `ToggleBreakpoint` method at [QuickAsm/MainFrame.cpp:503-517](), while emulator integration occurs through the code hook mechanism in `RunOnThreadPool` at [QuickAsm/MainFrame.cpp:395-417]().

## Register and Memory State Synchronization

The `MainFrame` maintains synchronization between the CPU emulator state and the UI display components, providing real-time views of register values and memory contents.

### State Update Coordination

```mermaid
graph TB
    subgraph "Emulator State Sources"
        EmulatorRegs["m_Emulator<br/>ReadReg()"]
        EmulatorMem["m_Emulator<br/>Memory State"]
        StateChanges["Execution Events<br/>Step/Breakpoint/Stop"]
    end
    
    subgraph "MainFrame State Management"
        UpdateEmulatorState["UpdateEmulatorState()"]
        ShowRegisters["ShowRegisters()"]
        SetRegisterValue["SetRegisterValue(i, ri)"]
        FilterRegisters["Apply m_RegViewFilter"]
        SortRegisters["DoSortRegisters()"]
    end
    
    subgraph "UI State Display"
        RegistersList["m_RegistersList<br/>wxListView"]
        MemoryView["m_MemoryView<br/>wxHexView"]
        RegisterDetails["Register Value Details<br/>GetRegisterValueDetails()"]
        MemoryRefresh["m_MemoryView->Refresh()"]
    end
    
    subgraph "Register Information"
        AllRegisters["AllRegisters<br/>Global Register Definitions"]
        RegisterInfo["RegisterInfo<br/>{Name, Size, Category, Id}"]
        RegFilter["m_RegViewFilter<br/>Size-based filtering"]
    end
    
    StateChanges --> UpdateEmulatorState
    UpdateEmulatorState --> ShowRegisters
    ShowRegisters --> FilterRegisters
    FilterRegisters --> AllRegisters
    AllRegisters --> RegisterInfo
    
    ShowRegisters --> SetRegisterValue
    SetRegisterValue --> EmulatorRegs
    SetRegisterValue --> RegisterDetails
    
    RegisterDetails --> RegistersList
    SetRegisterValue --> RegistersList
    
    EmulatorMem --> MemoryRefresh
    MemoryRefresh --> MemoryView
    
    SortRegisters --> RegistersList
```

Sources: [QuickAsm/MainFrame.cpp:519-526](), [QuickAsm/MainFrame.cpp:374-393](), [QuickAsm/MainFrame.cpp:528-551]()

The state synchronization system centers around the `UpdateEmulatorState` method at [QuickAsm/MainFrame.cpp:519-526](), which refreshes all register displays. The `ShowRegisters` method at [QuickAsm/MainFrame.cpp:374-393]() rebuilds the register list based on the current CPU mode and filter settings, while `SetRegisterValue` at [QuickAsm/MainFrame.cpp:528-551]() handles the detailed formatting of individual register values.

---

# Page: Assembly System

# Assembly System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [QuickAsm/App.h](QuickAsm/App.h)
- [QuickAsm/AssemblerBase.cpp](QuickAsm/AssemblerBase.cpp)
- [QuickAsm/AssemblerBase.h](QuickAsm/AssemblerBase.h)
- [QuickAsm/QuickAsm.vcxproj.filters](QuickAsm/QuickAsm.vcxproj.filters)

</details>



## Purpose and Scope

The Assembly System provides the core assembly and disassembly functionality for QuickAsm, serving as the bridge between human-readable assembly code and executable machine code. This system implements a pluggable architecture supporting multiple assembler backends and a unified disassembly engine.

This document covers the overall assembly system architecture, data structures, and integration points. For detailed information about specific assembler implementations, see [Assembler Backends](#5.1). For disassembly functionality, see [Disassembly Engine](#5.2).

## System Architecture

The Assembly System is built around an abstract base class pattern that allows multiple assembler backends to be used interchangeably. The system integrates with external engines through wrapper classes and provides a consistent interface to the rest of the application.

### Assembly System Components

```mermaid
graph TB
    subgraph "Assembly System Core"
        AssemblerBase["AssemblerBase<br/>Abstract Interface"]
        AssemblerResults["AssemblerResults<br/>Output Structure"]
        OptionValue["OptionValue<br/>Configuration Type"]
    end
    
    subgraph "Assembler Implementations"
        KeystoneAssembler["KeystoneAssembler<br/>In-Process Engine"]
        NasmAssembler["NasmAssembler<br/>External Process Engine"]
    end
    
    subgraph "Disassembly System"
        CapstoneEngine["CapstoneEngine<br/>Disassembly Wrapper"]
    end
    
    subgraph "External Engines"
        KeystoneLib["Keystone Engine<br/>Multi-Architecture Assembler"]
        NasmBinary["NASM Binary<br/>x86/x64 Assembler"]
        CapstoneLib["Capstone Engine<br/>Multi-Architecture Disassembler"]
    end
    
    subgraph "Application Integration"
        MainFrame["MainFrame<br/>UI Coordinator"]
        AssemblyEditCtrl["AssemblyEditCtrl<br/>Code Editor"]
        HexView["HexView Components<br/>Binary Display"]
    end
    
    AssemblerBase --> AssemblerResults
    AssemblerBase --> OptionValue
    AssemblerBase <|-- KeystoneAssembler
    AssemblerBase <|-- NasmAssembler
    
    KeystoneAssembler --> KeystoneLib
    NasmAssembler --> NasmBinary
    CapstoneEngine --> CapstoneLib
    
    MainFrame --> AssemblerBase
    MainFrame --> CapstoneEngine
    AssemblyEditCtrl --> MainFrame
    HexView --> MainFrame
```

Sources: [QuickAsm/QuickAsm.vcxproj.filters:19-30](), [QuickAsm/AssemblerBase.h:1-31]()

## Assembly Processing Pipeline

The assembly process follows a standardized pipeline regardless of the backend assembler being used. The system supports both direct string assembly and file-based assembly workflows.

### Assembly Data Flow

```mermaid
flowchart TD
    SourceCode["Assembly Source Code<br/>(std::string)"]
    
    AssemblerBase["AssemblerBase::Assemble()"]
    TempFile["Temporary File Creation<br/>Helpers::GetTempFilePath()"]
    
    AssembleFile["AssemblerBase::AssembleFile()<br/>(Virtual Method)"]
    
    subgraph "Backend Selection"
        KeystoneBackend["KeystoneAssembler<br/>In-Memory Assembly"]
        NasmBackend["NasmAssembler<br/>Process-Based Assembly"]
    end
    
    AssemblerResults["AssemblerResults<br/>{Bytes, OutputFile, Output, Instructions, Error}"]
    
    subgraph "Result Processing"
        MachineCode["std::vector<uint8_t> Bytes"]
        OutputText["std::string Output"]
        ErrorInfo["int Error"]
        InstructionCount["size_t Instructions"]
    end
    
    SourceCode --> AssemblerBase
    AssemblerBase --> TempFile
    TempFile --> AssembleFile
    
    AssembleFile --> KeystoneBackend
    AssembleFile --> NasmBackend
    
    KeystoneBackend --> AssemblerResults
    NasmBackend --> AssemblerResults
    
    AssemblerResults --> MachineCode
    AssemblerResults --> OutputText
    AssemblerResults --> ErrorInfo
    AssemblerResults --> InstructionCount
```

Sources: [QuickAsm/AssemblerBase.h:5-11](), [QuickAsm/AssemblerBase.cpp:14-31]()

## Core Data Structures

The Assembly System defines several key data structures that standardize the interface between different components and assembler backends.

### AssemblerResults Structure

| Field | Type | Purpose |
|-------|------|---------|
| `Bytes` | `std::vector<uint8_t>` | Generated machine code bytes |
| `OutputFile` | `std::wstring` | Path to output file (if applicable) |
| `Output` | `std::string` | Assembler output/error messages |
| `Instructions` | `size_t` | Number of assembled instructions |
| `Error` | `int` | Error code (0 = success) |

### Configuration System

The system uses a flexible configuration mechanism through the `OptionValue` type alias and option storage:

```cpp
using OptionValue = std::variant<int64_t, std::string>;
```

**Configuration Methods:**

| Method | Purpose |
|--------|---------|
| `SetValue(std::string name, OptionValue value)` | Store configuration option |
| `GetValue(std::string_view name)` | Retrieve raw option value |
| `GetIntValue(std::string_view name)` | Get integer option value |
| `GetStringValue(std::string_view name)` | Get string option value |

Sources: [QuickAsm/AssemblerBase.h:5-11,13,22-25](), [QuickAsm/AssemblerBase.cpp:33-51]()

## AssemblerBase Abstract Interface

The `AssemblerBase` class provides the foundation for all assembler implementations, defining the contract that concrete assemblers must fulfill.

### Key Virtual Methods

| Method | Description | Implementation |
|--------|-------------|----------------|
| `AssembleFile(std::wstring const& file)` | Pure virtual - assemble from file | Backend-specific |
| `Assemble(std::string const& source)` | Assemble from string | Base implementation creates temp file |

### Base Class Functionality

The base class provides common functionality shared across all assembler implementations:

- **Name Management**: Each assembler instance has a configurable name via `SetName()` and `GetName()`
- **Option Storage**: Unified configuration system using `std::unordered_map<std::string, OptionValue>`
- **String-to-File Conversion**: Automatic temporary file creation for string-based assembly operations

Sources: [QuickAsm/AssemblerBase.h:15-31](), [QuickAsm/AssemblerBase.cpp:6-31]()

## Error Handling and Results

The Assembly System implements a structured approach to error handling and result reporting through the `AssemblerResults` structure.

### Error Reporting Strategy

```mermaid
flowchart LR
    AssemblyRequest["Assembly Request"]
    ValidationCheck["Input Validation"]
    
    subgraph "Error Conditions"
        EmptySource["Empty Source Code"]
        FileError["File I/O Error"]
        AssemblerError["Assembler Engine Error"]
    end
    
    subgraph "Error Results"
        ErrorFlag["Error = non-zero"]
        OutputMessage["Output = Error Description"]
        EmptyBytes["Bytes = empty vector"]
    end
    
    AssemblyRequest --> ValidationCheck
    ValidationCheck --> EmptySource
    ValidationCheck --> FileError
    ValidationCheck --> AssemblerError
    
    EmptySource --> ErrorFlag
    FileError --> ErrorFlag
    AssemblerError --> ErrorFlag
    
    ErrorFlag --> OutputMessage
    ErrorFlag --> EmptyBytes
```

The system ensures that error conditions are consistently reported through the `Error` field and descriptive messages in the `Output` field, as demonstrated in the base implementation where empty source code results in `Error = true` and `Output = "Error: no source"`.

Sources: [QuickAsm/AssemblerBase.cpp:14-20]()

## Integration with Application Components

The Assembly System integrates with the broader QuickAsm application through well-defined interfaces and is coordinated by the `MainFrame` component.

### Component Relationships

| Component | Relationship | Data Flow |
|-----------|-------------|-----------|
| `MainFrame` | Orchestrates assembly operations | Manages assembler selection and results |
| `AssemblyEditCtrl` | Provides source code | Source text → Assembly System |
| `HexView` components | Display results | Machine code bytes → Hex display |
| `CapstoneEngine` | Reverse operation | Machine code → Disassembly |

The Assembly System serves as a critical component in the complete development workflow, converting user-authored assembly code into executable machine code that can be displayed, analyzed, and executed within the QuickAsm environment.

Sources: [QuickAsm/QuickAsm.vcxproj.filters:19-33]()

---

# Page: Assembler Backends

# Assembler Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [QuickAsm/App.h](QuickAsm/App.h)
- [QuickAsm/AssemblerBase.cpp](QuickAsm/AssemblerBase.cpp)
- [QuickAsm/AssemblerBase.h](QuickAsm/AssemblerBase.h)
- [QuickAsm/NasmAssembler.cpp](QuickAsm/NasmAssembler.cpp)
- [QuickAsm/NasmAssembler.h](QuickAsm/NasmAssembler.h)
- [QuickAsm/NewScrollingDialog.cpp](QuickAsm/NewScrollingDialog.cpp)
- [QuickAsm/NewScrollingDialog.h](QuickAsm/NewScrollingDialog.h)

</details>



This document covers the assembler backend system in QuickAsm, which provides a pluggable architecture for supporting multiple assembly engines. The system abstracts different assembler implementations behind a common interface, allowing users to choose between NASM and Keystone engines for code assembly.

For information about the disassembly process, see [Disassembly Engine](#5.2). For details about the overall assembly system integration, see [Assembly System](#5).

## Architecture Overview

The assembler backend system uses an abstract base class pattern to provide a unified interface for multiple assembler implementations. This design allows QuickAsm to support both external process-based assemblers (NASM) and library-based assemblers (Keystone) through the same API.

### Backend Class Hierarchy

```mermaid
classDiagram
    AssemblerBase <|-- NasmAssembler
    AssemblerBase <|-- KeystoneAssembler
    
    class AssemblerBase {
        <<abstract>>
        +SetName(PCWSTR name)
        +GetName() PCWSTR
        +Assemble(string source) AssemblerResults
        +AssembleFile(wstring file) AssemblerResults*
        +SetValue(string name, OptionValue value)
        +GetValue(string_view name) OptionValue*
        +GetIntValue(string_view name) int64_t*
        +GetStringValue(string_view name) string*
        -m_Options: unordered_map
        -m_Name: wstring
    }
    
    class NasmAssembler {
        +NasmAssembler()
        +AssembleFile(wstring file) AssemblerResults
        +SetNasmPath(wstring path)
        +GetNasmPath() wstring
        -m_NasmPath: wstring
        -m_NasmDir: wstring
    }
    
    class KeystoneAssembler {
        +KeystoneAssembler()
        +AssembleFile(wstring file) AssemblerResults
        -keystone_engine: ks_engine*
    }
    
    class AssemblerResults {
        +Bytes: vector~uint8_t~
        +OutputFile: wstring
        +Output: string
        +Instructions: size_t
        +Error: int
    }
    
    AssemblerBase --> AssemblerResults : returns
    AssemblerBase --> OptionValue : uses
```

Sources: [QuickAsm/AssemblerBase.h:1-31](), [QuickAsm/NasmAssembler.h:1-17]()

### Data Flow Architecture

```mermaid
flowchart TD
    MainFrame["MainFrame"] --> AssemblerChoice{"Assembler Selection"}
    AssemblerChoice -->|"NASM"| NasmAssembler["NasmAssembler"]
    AssemblerChoice -->|"Keystone"| KeystoneAssembler["KeystoneAssembler"]
    
    NasmAssembler --> TempFile["Temporary .asm File"]
    TempFile --> NasmProcess["nasm.exe Process"]
    NasmProcess --> BinaryOutput["Binary .bin File"]
    NasmProcess --> ErrorLog["Error Log File"]
    
    KeystoneAssembler --> KeystoneAPI["Keystone Engine API"]
    KeystoneAPI --> MachineCode["Machine Code Bytes"]
    
    BinaryOutput --> AssemblerResults["AssemblerResults"]
    MachineCode --> AssemblerResults
    ErrorLog --> AssemblerResults
    
    AssemblerResults --> HexView["wxHexView Display"]
    AssemblerResults --> UnicornEngine["UnicornEngine Execution"]
```

Sources: [QuickAsm/NasmAssembler.cpp:20-103](), [QuickAsm/AssemblerBase.h:5-11]()

## AssemblerBase Abstraction

The `AssemblerBase` class serves as the foundation for all assembler implementations, providing common functionality and a consistent interface.

### Core Interface

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `Assemble(string)` | Assemble source code from string | Creates temporary file, calls `AssembleFile` |
| `AssembleFile(wstring)` | Assemble source code from file | Pure virtual, implemented by subclasses |
| `SetValue/GetValue` | Configuration management | Stores options in `unordered_map` |
| `SetName/GetName` | Assembler identification | Simple name storage |

The base class handles the common pattern of converting in-memory source code to temporary files for processing by assembler backends that expect file input.

### Configuration System

The assembler backends support a flexible configuration system using the `OptionValue` variant type:

```cpp
using OptionValue = std::variant<int64_t, std::string>;
```

Common configuration options include:
- `"mode"` - Target architecture (16/32/64 bit)  
- `"address"` - Origin address for code placement

Sources: [QuickAsm/AssemblerBase.h:13-30](), [QuickAsm/AssemblerBase.cpp:14-31]()

## NASM Implementation

The `NasmAssembler` class implements assembly through external process execution of the NASM assembler. This approach provides access to NASM's full feature set while maintaining process isolation.

### Initialization and Path Discovery

The NASM implementation automatically discovers the assembler executable during construction:

[QuickAsm/NasmAssembler.cpp:6-18]()

The constructor searches for `nasm.exe` in the application directory and stores both the executable path and working directory for later use.

### Assembly Process Flow

```mermaid
flowchart TD
    AssembleFile["AssembleFile(wstring file)"] --> CheckPath{"NASM Path Valid?"}
    CheckPath -->|"No"| ReturnError["Return ERROR_FILE_NOT_FOUND"]
    CheckPath -->|"Yes"| ProcessOptions["Process Configuration Options"]
    
    ProcessOptions --> AddBits["Add 'bits N' prefix if mode set"]
    AddBits --> AddOrg["Add 'org ADDRESS' prefix if address set"]
    AddOrg --> CreateTempSrc["Create temporary source file with prefixes"]
    
    CreateTempSrc --> BuildCmdLine["Build command line: nasm -Zlogfile -o output.bin input.asm"]
    BuildCmdLine --> CreateProcess["CreateProcess() with CREATE_NO_WINDOW"]
    CreateProcess --> WaitForProcess["WaitForSingleObject() until completion"]
    
    WaitForProcess --> ParseOutput["Parse error log file"]
    ParseOutput --> AdjustLineNumbers["Adjust line numbers for prefix lines"]
    AdjustLineNumbers --> ReturnResults["Return AssemblerResults"]
```

Sources: [QuickAsm/NasmAssembler.cpp:20-103]()

### Error Handling and Output Processing

The NASM implementation processes assembler output through temporary log files, parsing error messages and adjusting line numbers to account for automatically injected directive prefixes. When configuration options like `mode` or `address` are set, the system prepends corresponding NASM directives (`bits N`, `org ADDRESS`) and compensates for the additional lines when reporting errors.

Sources: [QuickAsm/NasmAssembler.cpp:72-93]()

## Keystone Implementation  

The `KeystoneAssembler` class provides in-process assembly through the Keystone Engine library. While the implementation files are not included in the current file set, the architecture diagrams indicate this backend integrates directly with the Keystone API for faster assembly operations without external process overhead.

The Keystone backend typically provides:
- Direct memory-to-memory assembly
- Support for multiple architectures (x86, x64, ARM, etc.)
- Lower latency compared to process-based assembly
- More granular error reporting

## Results Structure

All assembler backends return results through the `AssemblerResults` structure:

| Field | Type | Purpose |
|-------|------|---------|
| `Bytes` | `vector<uint8_t>` | Assembled machine code bytes |
| `OutputFile` | `wstring` | Path to output binary file (NASM) |
| `Output` | `string` | Error messages or assembly listing |
| `Instructions` | `size_t` | Number of instructions assembled |
| `Error` | `int` | Error code (0 = success) |

The dual output approach supports both in-memory assembly results (`Bytes`) and file-based outputs (`OutputFile`), accommodating different backend capabilities and integration patterns.

Sources: [QuickAsm/AssemblerBase.h:5-11]()

---

# Page: Disassembly Engine

# Disassembly Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [QuickAsm/MainFrame.cpp](QuickAsm/MainFrame.cpp)
- [QuickAsm/QuickAsm.vcxproj.filters](QuickAsm/QuickAsm.vcxproj.filters)

</details>



The Disassembly Engine provides the capability to convert machine code bytes back into human-readable assembly language instructions. This system integrates the Capstone disassembler library to perform multi-architecture disassembly with support for x86/x64 instruction sets in 16-bit, 32-bit, and 64-bit modes.

For information about assembly code generation, see [Assembler Backends](#5.1). For CPU emulation and execution control, see [Unicorn Engine Integration](#6.1).

## Architecture Overview

The disassembly system is built around the `CapstoneEngine` wrapper class that provides a simplified interface to the Capstone disassembler library. The engine integrates tightly with the main application framework through `MainFrame` orchestration.

```mermaid
graph TB
    MainFrame["MainFrame"] --> DisasmTrigger["Disassemble()"]
    DisasmTrigger --> CapstoneEngine["CapstoneEngine"]
    CapstoneEngine --> CapstoneLib["Capstone Library"]
    
    DisasmTrigger --> InputData["Machine Code Bytes"]
    DisasmTrigger --> ModeConfig["Disassembly Mode"]
    DisasmTrigger --> BaseAddress["Base Address"]
    
    CapstoneEngine --> Instructions["std::vector<Instruction>"]
    Instructions --> DisamSource["m_DisamSource (AssemblyEditCtrl)"]
    Instructions --> EmulatorSetup["Emulator Setup"]
    
    subgraph "Input Sources"
        AssembledBytes["Assembled Code"]
        LoadedBinary["Loaded Binary File"]
    end
    
    AssembledBytes --> InputData
    LoadedBinary --> InputData
    
    subgraph "Output Destinations"
        ReadOnlyEditor["Read-only Assembly Editor"]
        BreakpointSystem["Breakpoint Management"]
        ExecutionControl["Execution Control"]
    end
    
    DisamSource --> ReadOnlyEditor
    Instructions --> BreakpointSystem
    Instructions --> ExecutionControl
```

Sources: [QuickAsm/MainFrame.cpp:690-721]()

## CapstoneEngine Integration

The `CapstoneEngine` class serves as the primary interface for disassembly operations. It wraps the Capstone library functionality and provides simplified methods for opening the disassembler, configuring modes, and processing machine code.

```mermaid
classDiagram
    class CapstoneEngine {
        +Open(cs_mode mode) bool
        +Disassemble(data, size, address) vector~Instruction~
        +Close()
        -cs_handle handle
        -cs_insn* insn
    }
    
    class Instruction {
        +Address uint64_t
        +Mnemonic string
        +Operands string  
        +Bytes vector~uint8_t~
    }
    
    class MainFrame {
        +Disassemble(bytes) void
        +Disassemble(data, size) void
        -m_Instructions vector~Instruction~
        -m_AsmModeIndex int
        -m_DisamSource AssemblyEditCtrl*
    }
    
    CapstoneEngine --> Instruction : creates
    MainFrame --> CapstoneEngine : uses
    MainFrame --> Instruction : stores
```

Sources: [QuickAsm/MainFrame.cpp:692-694](), [QuickAsm/QuickAsm.vcxproj.filters:66-67](), [QuickAsm/QuickAsm.vcxproj.filters:110-112]()

## Disassembly Workflow

The disassembly process follows a structured workflow that transforms raw machine code into formatted assembly instructions ready for display and analysis.

### Data Flow Process

```mermaid
flowchart TD
    TriggerDisasm["MainFrame::Disassemble()"] --> ModeCalc["Calculate cs_mode"]
    ModeCalc --> CreateEngine["CapstoneEngine cs"]
    CreateEngine --> OpenEngine["cs.Open(mode)"]
    
    OpenEngine --> CheckSuccess{"Engine Open?"}
    CheckSuccess -->|No| EndProcess["End Process"]
    CheckSuccess -->|Yes| DisasmCall["cs.Disassemble(data, size, address)"]
    
    DisasmCall --> StoreResults["m_Instructions = results"]
    StoreResults --> ClearEditor["m_DisamSource->ClearAll()"]
    ClearEditor --> FormatLoop["Format Each Instruction"]
    
    FormatLoop --> FormatInsn["Format: Address + Mnemonic + Operands + Bytes"]
    FormatInsn --> AppendText["m_DisamSource->AppendText()"]
    AppendText --> NextInsn{"More Instructions?"}
    NextInsn -->|Yes| FormatLoop
    NextInsn -->|No| SetReadOnly["m_DisamSource->SetReadOnly(true)"]
    
    SetReadOnly --> SetupEmulator["Setup UnicornEngine"]
    SetupEmulator --> EnableControls["Enable Debug Controls"]
```

Sources: [QuickAsm/MainFrame.cpp:690-721]()

### Mode Configuration

The disassembly mode is determined based on the current architecture selection in the main interface:

| UI Mode Index | cs_mode Value | Architecture |
|---------------|---------------|--------------|
| 0 (16-bit)    | CS_MODE_16    | x86 16-bit   |
| 1 (32-bit)    | CS_MODE_32    | x86 32-bit   |
| 2 (64-bit)    | CS_MODE_64    | x86-64       |

The mode calculation follows the pattern: `auto mode = 1 << (1 + m_AsmModeIndex);`

Sources: [QuickAsm/MainFrame.cpp:691]()

## Output Formatting and Display

The disassembled instructions are formatted into a human-readable representation that includes address information, instruction mnemonics, operands, and raw byte values.

### Instruction Format Structure

```mermaid
graph LR
    InsnData["Instruction Data"] --> AddressFormat["0x%08X"]
    InsnData --> MnemonicFormat["%-8s"]
    InsnData --> OperandsFormat["%-24s"]
    InsnData --> BytesHeader[";"]
    InsnData --> BytesFormat["%02X per byte"]
    
    AddressFormat --> OutputLine["Formatted Line"]
    MnemonicFormat --> OutputLine
    OperandsFormat --> OutputLine
    BytesHeader --> OutputLine
    BytesFormat --> OutputLine
    
    OutputLine --> DisamSource["m_DisamSource->AppendText()"]
```

The formatting pattern used is:
```
"0x%08X %-8s %-24s ;"
```

This creates output like:
```
0x00001000 mov      rax, rbx                ; 48 89 D8
0x00001003 add      rax, 5                  ; 48 83 C0 05
```

Sources: [QuickAsm/MainFrame.cpp:698-704]()

## Integration Points

### MainFrame Integration

The disassembly engine integrates with several `MainFrame` subsystems:

- **File Loading**: Binary files trigger disassembly when loaded
- **Assembly Results**: Successful assembly operations trigger automatic disassembly
- **Mode Selection**: Architecture mode changes re-trigger disassembly
- **Emulator Setup**: Disassembly results initialize the execution environment
- **Breakpoint System**: Instructions provide address mapping for breakpoints

```mermaid
graph TB
    subgraph "Input Triggers"
        FileLoad["File Load (.bin)"]
        AssemblySuccess["Assembly Success"]
        ModeChange["Architecture Mode Change"]
    end
    
    subgraph "Disassembly Engine"
        MainFrameDisasm["MainFrame::Disassemble()"]
        CapstoneWrapper["CapstoneEngine"]
        InstructionStorage["m_Instructions vector"]
    end
    
    subgraph "Output Integration"
        DisplayUpdate["DisamSource Update"]
        EmulatorInit["UnicornEngine Setup"]
        BreakpointEnable["Breakpoint Controls"]
        DebugControls["Debug UI Enable"]
    end
    
    FileLoad --> MainFrameDisasm
    AssemblySuccess --> MainFrameDisasm
    ModeChange --> MainFrameDisasm
    
    MainFrameDisasm --> CapstoneWrapper
    CapstoneWrapper --> InstructionStorage
    
    InstructionStorage --> DisplayUpdate
    InstructionStorage --> EmulatorInit
    InstructionStorage --> BreakpointEnable
    InstructionStorage --> DebugControls
```

Sources: [QuickAsm/MainFrame.cpp:58](), [QuickAsm/MainFrame.cpp:686](), [QuickAsm/MainFrame.cpp:85-87](), [QuickAsm/MainFrame.cpp:707-718]()

## Error Handling

The disassembly engine includes error handling for common failure scenarios:

- **Engine Initialization**: Failed `cs.Open()` calls result in no disassembly output
- **Invalid Data**: Malformed machine code is handled gracefully by Capstone
- **Memory Constraints**: Large binary files are processed within available memory limits

When disassembly fails, the system maintains a consistent state by clearing instruction storage and disabling execution controls.

Sources: [QuickAsm/MainFrame.cpp:693](), [QuickAsm/MainFrame.cpp:720]()

---

# Page: Emulation and Debugging

# Emulation and Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [QuickAsm/MainFrame.cpp](QuickAsm/MainFrame.cpp)
- [QuickAsm/UnicornEngine.cpp](QuickAsm/UnicornEngine.cpp)
- [QuickAsm/UnicornEngine.h](QuickAsm/UnicornEngine.h)
- [x64Types/x64Types.h](x64Types/x64Types.h)

</details>



This document covers QuickAsm's CPU emulation and debugging capabilities, which allow users to execute assembled x86/x64 code in a controlled environment with full debugging support. The system provides breakpoint management, step-by-step execution, register inspection, and memory viewing capabilities.

For information about the underlying Unicorn Engine integration details, see [Unicorn Engine Integration](#6.1). For specifics about register definitions and CPU state representation, see [Register and CPU State Management](#6.2).

## System Overview

QuickAsm's emulation and debugging system is built around the Unicorn CPU emulation framework, providing a complete debugging environment for x86/x64 assembly code. The system integrates tightly with the main application UI to provide real-time feedback during code execution.

### Emulation Architecture

```mermaid
graph TB
    subgraph "MainFrame Control Layer"
        MainFrame["MainFrame"]
        EmulatorState["EmulatorState<br/>(Idle/Running/Breakpoint)"]
        ThreadPool["Windows ThreadPool<br/>Execution"]
    end
    
    subgraph "Emulation Engine"
        UnicornEngine["UnicornEngine<br/>CPU Emulator"]
        MemoryManager["Memory Management<br/>(MapHostMemory)"]
        RegisterAccess["Register Read/Write<br/>(ReadReg/WriteReg)"]
        CodeHooks["Code Hooks<br/>(HookCode)"]
    end
    
    subgraph "UI Components"
        RegistersList["m_RegistersList<br/>Register Display"]
        MemoryView["m_MemoryView<br/>wxHexView"]
        DisamSource["m_DisamSource<br/>Assembly Display"]
        BreakpointUI["Breakpoint Indicators"]
    end
    
    subgraph "Debugging Infrastructure"
        Breakpoints["m_Breakpoints<br/>std::map<uint64_t, BreakpointInfo>"]
        Instructions["m_Instructions<br/>std::vector<Instruction>"]
        Events["Win32 Events<br/>(Continue/Stop)"]
    end
    
    MainFrame --> UnicornEngine
    MainFrame --> EmulatorState
    MainFrame --> ThreadPool
    
    UnicornEngine --> MemoryManager
    UnicornEngine --> RegisterAccess
    UnicornEngine --> CodeHooks
    
    MainFrame --> RegistersList
    MainFrame --> MemoryView
    MainFrame --> DisamSource
    MainFrame --> BreakpointUI
    
    MainFrame --> Breakpoints
    MainFrame --> Instructions
    MainFrame --> Events
    
    CodeHooks -.-> Breakpoints
    ThreadPool -.-> Events
```

**Sources:** [QuickAsm/MainFrame.cpp:34-107](), [QuickAsm/UnicornEngine.h:150-229]()

### Emulator States and Control Flow

The emulation system operates through three distinct states managed by the `MainFrame` class:

| State | Description | UI Actions Available |
|-------|-------------|----------------------|
| `Idle` | No code execution, ready to start | Run, Assemble |
| `Running` | Code executing on background thread | Stop |
| `Breakpoint` | Execution paused at breakpoint | Run (continue), Stop, Step |

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Running : Run Command<br/>(wxID_RUN)
    Running --> Breakpoint : Breakpoint Hit<br/>(EmulatorMessage::BreakpointHit)
    Running --> Idle : Execution Complete<br/>(EmulatorMessage::RunComplete)
    Running --> Idle : Stop Command<br/>(wxID_STOP)
    Breakpoint --> Running : Continue<br/>(SetEvent m_hContinueEvent)
    Breakpoint --> Idle : Stop<br/>(SetEvent m_hStopEvent)
    
    state Running {
        [*] --> ThreadPoolExecution
        ThreadPoolExecution --> CodeHook : Each Instruction
        CodeHook --> CheckBreakpoint
        CheckBreakpoint --> ContinueExecution : No Breakpoint
        CheckBreakpoint --> WaitForEvent : Breakpoint Found
        WaitForEvent --> ContinueExecution : Continue Event
        WaitForEvent --> StopExecution : Stop Event
    }
```

**Sources:** [QuickAsm/MainFrame.cpp:109-144](), [QuickAsm/MainFrame.cpp:444-496]()

## CPU Emulation Integration

The `UnicornEngine` class provides a C++ wrapper around the Unicorn emulation framework, handling CPU architecture setup, memory management, and execution control.

### Engine Initialization and Setup

```mermaid
sequenceDiagram
    participant MainFrame
    participant UnicornEngine
    participant Memory
    participant Instructions

    MainFrame->>UnicornEngine: Open(CpuArch::x86, mode)
    UnicornEngine->>UnicornEngine: uc_open(arch, mode, &m_UC)
    
    MainFrame->>Memory: Allocate m_Memory (64KB)
    MainFrame->>UnicornEngine: MapHostMemory(0, size, MemProtection::All, m_Memory.data())
    UnicornEngine->>UnicornEngine: uc_mem_map_ptr(address, size, protect, mem)
    
    MainFrame->>UnicornEngine: WriteMemory(address, machineCode, size)
    UnicornEngine->>UnicornEngine: uc_mem_write(address, data, size)
    
    MainFrame->>UnicornEngine: HookCode(HookType::CODE, callback, begin, end)
    UnicornEngine->>UnicornEngine: uc_hook_add(hook, type, callback, userdata, begin, end)
```

**Sources:** [QuickAsm/MainFrame.cpp:707-720](), [QuickAsm/UnicornEngine.cpp:8-14](), [QuickAsm/UnicornEngine.cpp:45-53]()

### Memory and Register Management

The emulation system provides comprehensive access to CPU state through register and memory interfaces:

- **Register Access**: Template-based type-safe register operations via `ReadReg<T>()` and `WriteReg<T>()`
- **Memory Mapping**: Host memory mapping allows direct integration with the hex viewer
- **Memory Protection**: Configurable memory protection settings (`MemProtection` enum)

**Sources:** [QuickAsm/UnicornEngine.h:165-179](), [QuickAsm/UnicornEngine.cpp:35-74]()

## Debugging Features

### Breakpoint Management

QuickAsm implements software breakpoints through the Unicorn code hooking mechanism. Breakpoints are stored in a map structure and checked on every instruction execution.

```mermaid
graph LR
    subgraph "Breakpoint Data Structure"
        BreakpointInfo["BreakpointInfo<br/>struct"]
        Address["uint64_t Address"]
        Line["int Line"]
        OneShot["bool OneShot"]
    end
    
    subgraph "Breakpoint Storage"
        BreakpointMap["m_Breakpoints<br/>std::map<uint64_t, BreakpointInfo>"]
    end
    
    subgraph "UI Integration"
        DisamSource["m_DisamSource<br/>AssemblyEditCtrl"]
        MarginClick["Margin Click Handler"]
        ToggleBreakpoint["ToggleBreakpoint(line)"]
    end
    
    subgraph "Execution Hook"
        CodeHook["HookCode Callback"]
        AddressCheck["Check m_Breakpoints.find(address)"]
        EventWait["WaitForMultipleObjects<br/>(Continue/Stop)"]
    end
    
    BreakpointInfo --> Address
    BreakpointInfo --> Line  
    BreakpointInfo --> OneShot
    
    BreakpointMap --> BreakpointInfo
    
    MarginClick --> ToggleBreakpoint
    ToggleBreakpoint --> BreakpointMap
    DisamSource --> MarginClick
    
    CodeHook --> AddressCheck
    AddressCheck --> EventWait
    AddressCheck --> BreakpointMap
```

**Sources:** [QuickAsm/MainFrame.cpp:503-517](), [QuickAsm/MainFrame.cpp:396-416](), [QuickAsm/MainFrame.cpp:239-243]()

### Step Execution

Step-over functionality is implemented using temporary one-shot breakpoints:

1. Calculate the address of the next instruction after the current one
2. Create a temporary breakpoint with `OneShot = true`
3. Continue execution until the breakpoint is hit
4. Remove the temporary breakpoint automatically

**Sources:** [QuickAsm/MainFrame.cpp:248-255]()

### Execution Control Threading

Emulation runs on a Windows ThreadPool thread to prevent UI blocking, with synchronization through Win32 events:

```mermaid
graph TB
    MainThread["Main UI Thread"]
    EmulationThread["ThreadPool Worker"]
    
    subgraph "Event Synchronization"
        ContinueEvent["m_hContinueEvent<br/>Win32 Event"]
        StopEvent["m_hStopEvent<br/>Win32 Event"]
    end
    
    subgraph "Message Communication"
        PostMessage["PostMessage<br/>EmulatorMessage"]
        MSWWindowProc["MSWWindowProc<br/>Message Handler"]
    end
    
    MainThread -->|"TrySubmitThreadpoolCallback"| EmulationThread
    EmulationThread -->|"WaitForMultipleObjects"| ContinueEvent
    EmulationThread -->|"WaitForMultipleObjects"| StopEvent
    MainThread -->|"SetEvent"| ContinueEvent
    MainThread -->|"SetEvent"| StopEvent
    
    EmulationThread -->|"Breakpoint/Complete/Error"| PostMessage
    PostMessage --> MSWWindowProc
    MSWWindowProc --> MainThread
```

**Sources:** [QuickAsm/MainFrame.cpp:105-107](), [QuickAsm/MainFrame.cpp:395-417](), [QuickAsm/MainFrame.cpp:458-461]()

## State Management and UI Integration

### Register Display and Editing

The register display system provides real-time CPU state visualization with filtering and editing capabilities:

```mermaid
graph LR
    subgraph "Register Definitions"
        AllRegisters["AllRegisters<br/>RegisterInfo Array"]
        RegisterInfo["RegisterInfo Struct<br/>(Name, Size, Category, Id)"]
        RegisterType["RegisterType Enum<br/>(General, Segment, FloatingPoint)"]
    end
    
    subgraph "UI Display"
        RegistersList["m_RegistersList<br/>wxListCtrl"]
        RegViewFilter["m_RegViewFilter<br/>Size Filter Bits"]
        SortIndicator["Sort by Column<br/>(Name, Size, Type)"]
    end
    
    subgraph "Value Management"
        ReadReg["m_Emulator.ReadReg<T>()"]
        WriteReg["m_Emulator.WriteReg<T>()"]
        EditDialog["wxGetTextFromUser<br/>Register Edit Dialog"]
    end
    
    AllRegisters --> RegisterInfo
    RegisterInfo --> RegisterType
    
    RegistersList --> RegViewFilter
    RegistersList --> SortIndicator
    RegistersList --> EditDialog
    
    ReadReg --> RegistersList
    EditDialog --> WriteReg
    WriteReg --> RegistersList
```

**Sources:** [QuickAsm/MainFrame.cpp:374-393](), [QuickAsm/MainFrame.cpp:419-435](), [QuickAsm/MainFrame.cpp:519-551]()

### Memory Viewer Integration

The memory viewer provides real-time visualization of the emulated CPU's memory space through direct host memory mapping:

- **Direct Mapping**: `m_Memory` buffer is mapped directly into the emulated CPU's address space
- **Real-time Updates**: Memory changes during execution are immediately visible in the hex viewer
- **Synchronized Navigation**: Memory viewer automatically scrolls to show the currently executing code

**Sources:** [QuickAsm/MainFrame.cpp:708-711](), [QuickAsm/MainFrame.cpp:34-35](), [QuickAsm/MainFrame.cpp:346-347]()

---

# Page: Unicorn Engine Integration

# Unicorn Engine Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [QuickAsm/UnicornEngine.cpp](QuickAsm/UnicornEngine.cpp)
- [QuickAsm/UnicornEngine.h](QuickAsm/UnicornEngine.h)
- [x64Types/dllmain.cpp](x64Types/dllmain.cpp)
- [x64Types/x64Types.h](x64Types/x64Types.h)
- [x64Types/x64Types.vcxproj](x64Types/x64Types.vcxproj)
- [x64Types/x64Types.vcxproj.filters](x64Types/x64Types.vcxproj.filters)

</details>



The Unicorn Engine Integration provides CPU emulation capabilities for QuickAsm through a C++ wrapper around the Unicorn emulation framework. This system enables execution of assembled x86/x64 code in a controlled environment, supporting debugging, analysis, and testing workflows.

This document covers the `UnicornEngine` wrapper class, CPU state management, memory operations, and execution control. For register definitions and CPU state structures, see [Register and CPU State Management](#6.2). For assembly execution workflows, see [Assembly System](#5).

## Architecture Overview

The Unicorn Engine integration consists of a primary wrapper class that encapsulates the native Unicorn C API, providing type-safe C++ interfaces for CPU emulation operations.

### Component Architecture

```mermaid
graph TB
    subgraph "QuickAsm Application Layer"
        MainFrame["MainFrame"]
        RegisterInfo["RegisterInfo"]
    end
    
    subgraph "Unicorn Integration Layer"
        UnicornEngine["UnicornEngine"]
        CpuContext["UnicornEngine::CpuContext"]
        HookHandle["UnicornEngine::HookHandle"]
    end
    
    subgraph "Type Definitions"
        CpuArch["enum class CpuArch"]
        CpuMode["enum class CpuMode"]
        x86Register["enum class x86Register"]
        MemProtection["enum class MemProtection"]
        HookType["enum class HookType"]
    end
    
    subgraph "x64Types Support"
        x64TypesLib["x64Types.dll"]
        CpuStructures["CR0, CR4, DR6, DR7, IDTR, etc."]
    end
    
    subgraph "Native Unicorn Engine"
        UnicornLib["libunicorn"]
        uc_engine["uc_engine*"]
        uc_context["uc_context*"]
    end
    
    MainFrame --> UnicornEngine
    RegisterInfo --> UnicornEngine
    UnicornEngine --> CpuContext
    UnicornEngine --> HookHandle
    UnicornEngine --> CpuArch
    UnicornEngine --> CpuMode
    UnicornEngine --> x86Register
    UnicornEngine --> MemProtection
    UnicornEngine --> HookType
    UnicornEngine --> x64TypesLib
    x64TypesLib --> CpuStructures
    UnicornEngine --> uc_engine
    CpuContext --> uc_context
    uc_engine --> UnicornLib
    uc_context --> UnicornLib
```

Sources: [QuickAsm/UnicornEngine.h:1-230](), [x64Types/x64Types.h:1-334]()

## Core Classes and Enums

### UnicornEngine Class

The `UnicornEngine` class serves as the primary interface for CPU emulation operations. It maintains a handle to the native Unicorn engine and provides RAII management.

| Method Category | Key Methods | Purpose |
|----------------|-------------|---------|
| Lifecycle | `Open()`, `Close()`, `IsOpen()` | Engine initialization and cleanup |
| Register Operations | `ReadReg()`, `WriteReg()` | CPU register manipulation |
| Memory Management | `MapMemory()`, `WriteMemory()`, `ReadMemory()` | Virtual memory operations |
| Execution Control | `Start()`, `Stop()` | Code execution management |
| Context Management | `SaveContext()`, `RestoreContext()` | CPU state preservation |
| Hook System | `HookCode()`, `Unhook()` | Execution monitoring |

Sources: [QuickAsm/UnicornEngine.h:150-228]()

### Architecture and Mode Enums

```mermaid
graph LR
    subgraph "Architecture Support"
        CpuArch_x86["CpuArch::x86"]
        CpuArch_Arm["CpuArch::Arm"]
        CpuArch_Arm64["CpuArch::Arm64"]
    end
    
    subgraph "x86 Modes"
        CpuMode_16["CpuMode::x86_16"]
        CpuMode_32["CpuMode::x86_32"] 
        CpuMode_64["CpuMode::x86_64"]
    end
    
    subgraph "Endianness"
        LittleEndian["CpuMode::LittleEndian"]
        BigEndian["CpuMode::BigEngian"]
    end
    
    CpuArch_x86 --> CpuMode_16
    CpuArch_x86 --> CpuMode_32
    CpuArch_x86 --> CpuMode_64
```

Sources: [QuickAsm/UnicornEngine.h:3-31]()

### Register Enumeration

The `x86Register` enum provides comprehensive coverage of x86/x64 registers including general-purpose, segment, control, debug, and SIMD registers.

| Register Category | Examples | Count Range |
|------------------|----------|-------------|
| General Purpose | `RAX`, `RBX`, `RCX`, `RDX` | 8-bit to 64-bit variants |
| Segment | `CS`, `DS`, `ES`, `FS`, `GS`, `SS` | 6 registers |
| Control | `CR0`-`CR15` | 16 registers |
| Debug | `DR0`-`DR15` | 16 registers |
| SIMD | `XMM0`-`XMM31`, `YMM0`-`YMM31`, `ZMM0`-`ZMM31` | Vector registers |

Sources: [QuickAsm/UnicornEngine.h:33-91]()

## CPU Emulation Lifecycle

### Initialization and Cleanup

```mermaid
flowchart TD
    Start["Start"] --> Open["Open(CpuArch::x86, CpuMode::x86_64)"]
    Open --> CheckOpen{"IsOpen()?"}
    CheckOpen -->|false| HandleError["Handle uc_err via LastError()"]
    CheckOpen -->|true| SetupMemory["MapMemory() for code/data regions"]
    SetupMemory --> LoadCode["WriteMemory() to load assembled code"]
    LoadCode --> SetRegisters["WriteReg() to initialize CPU state"]
    SetRegisters --> Ready["Ready for Execution"]
    Ready --> Close["Close() on destruction"]
    HandleError --> Close
```

Sources: [QuickAsm/UnicornEngine.cpp:8-21]()

### Memory Management Operations

The engine provides multiple memory management strategies:

| Operation | Method | Purpose |
|-----------|--------|---------|
| Virtual Memory | `MapMemory()` | Allocate emulated memory regions |
| Host Memory Mapping | `MapHostMemory()` | Map host process memory |
| Memory Protection | `ProtectMemory()` | Change memory permissions |
| Memory Cleanup | `UnmapMemory()`, `UnmapAllMemory()` | Release memory regions |

Sources: [QuickAsm/UnicornEngine.cpp:45-83]()

## Register Operations

### Template-Based Register Access

The `UnicornEngine` class provides type-safe register operations using C++ templates:

```cpp
template<typename T> requires std::is_trivially_copyable_v<T>
bool WriteReg(x86Register reg, T value);

template<typename T> requires std::is_trivially_copyable_v<T>  
T ReadReg(x86Register reg) const;
```

This enables operations like:
- `WriteReg(x86Register::RAX, 0x1234567890ABCDEF)`
- `auto raxValue = ReadReg<uint64_t>(x86Register::RAX)`

Sources: [QuickAsm/UnicornEngine.h:165-179]()

### Register Categories and Usage

```mermaid
graph TB
    subgraph "General Purpose Registers"
        GPR64["RAX, RBX, RCX, RDX, RSI, RDI, RSP, RBP"]
        GPR32["EAX, EBX, ECX, EDX, ESI, EDI, ESP, EBP"]
        GPR16["AX, BX, CX, DX, SI, DI, SP, BP"]
        GPR8["AL, BL, CL, DL, AH, BH, CH, DH"]
    end
    
    subgraph "Extended Registers"
        R64["R8-R15"]
        R32["R8D-R15D"] 
        R16["R8W-R15W"]
        R8["R8B-R15B"]
    end
    
    subgraph "Special Registers"
        RIP["RIP - Instruction Pointer"]
        RFLAGS["EFLAGS - Flags Register"]
        SegRegs["CS, DS, ES, FS, GS, SS"]
    end
    
    GPR64 --> GPR32
    GPR32 --> GPR16
    GPR16 --> GPR8
    R64 --> R32
    R32 --> R16
    R16 --> R8
```

Sources: [QuickAsm/UnicornEngine.h:35-90]()

## Execution Control

### Code Execution Management

The execution system provides precise control over code execution with timeout and instruction count limits:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `address` | `uint64_t` | Starting execution address |
| `until` | `uint64_t` | Stop execution address (0 = run indefinitely) |
| `timeout` | `uint64_t` | Execution timeout in microseconds |
| `count` | `size_t` | Maximum instruction count |

Sources: [QuickAsm/UnicornEngine.cpp:85-93]()

### Execution Flow Control

```mermaid
flowchart TD
    Start["Start(address, until, timeout, count)"] --> Execute["uc_emu_start()"]
    Execute --> Running["Code Execution"]
    Running --> CheckStop{"Stop Condition?"}
    CheckStop -->|Breakpoint Hit| HookCallback["Hook Callback Executed"]
    CheckStop -->|Address Reached| StopAddr["Stop at 'until' address"]
    CheckStop -->|Timeout| StopTimeout["Timeout exceeded"]
    CheckStop -->|Count Limit| StopCount["Instruction count reached"]
    CheckStop -->|Manual Stop| StopManual["Stop() called"]
    HookCallback --> CheckContinue{"Continue Execution?"}
    CheckContinue -->|Yes| Running
    CheckContinue -->|No| Stopped["Execution Stopped"]
    StopAddr --> Stopped
    StopTimeout --> Stopped
    StopCount --> Stopped
    StopManual --> Stopped
```

Sources: [QuickAsm/UnicornEngine.cpp:85-93]()

## Hook System

### Code Execution Hooks

The hook system enables monitoring and control of code execution through callback functions:

```mermaid
graph TB
    subgraph "Hook Types"
        CODE["HookType::CODE - Code execution"]
        BLOCK["HookType::BLOCK - Basic blocks"]
        INTR["HookType::INTR - Interrupts"]
        MEM_READ["HookType::MEM_READ - Memory reads"]
        MEM_WRITE["HookType::MEM_WRITE - Memory writes"]
    end
    
    subgraph "Hook Implementation"
        HookCode["HookCode(type, callback, begin, end)"]
        HookHandle["HookHandle struct"]
        CallbackFunction["std::function<void(uint64_t, uint32_t)>"]
        Unhook["Unhook(handle)"]
    end
    
    CODE --> HookCode
    BLOCK --> HookCode
    INTR --> HookCode
    HookCode --> HookHandle
    HookCode --> CallbackFunction
    HookHandle --> Unhook
```

Sources: [QuickAsm/UnicornEngine.h:107-139](), [QuickAsm/UnicornEngine.cpp:142-156]()

### Hook Callback Mechanism

The hook system uses a bridge function to translate between C and C++ callback conventions:

1. User provides `std::function<void(uint64_t, uint32_t)>` callback
2. `HookHandle` stores the callback and hook ID
3. `_CallbackHookCode` static function bridges to user callback
4. Hook is registered with native Unicorn engine

Sources: [QuickAsm/UnicornEngine.cpp:137-149]()

## Context Management

### CPU Context Operations

The `CpuContext` nested class provides CPU state snapshot capabilities:

```mermaid
graph LR
    subgraph "Context Lifecycle"
        AllocContext["AllocContext()"] --> CpuContext["CpuContext object"]
        CpuContext --> Save["Save() - Capture current state"]
        CpuContext --> Restore["Restore() - Apply saved state"]
        Save --> Restore
        CpuContext --> Destructor["~CpuContext() - Cleanup"]
    end
    
    subgraph "Direct Context API"
        SaveContext["SaveContext(ctx)"] --> uc_context_save["uc_context_save()"]
        RestoreContext["RestoreContext(ctx)"] --> uc_context_restore["uc_context_restore()"]
    end
```

Sources: [QuickAsm/UnicornEngine.h:195-207](), [QuickAsm/UnicornEngine.cpp:95-135]()

### Context Use Cases

| Operation | Method | Use Case |
|-----------|--------|----------|
| Debugging Snapshots | `AllocContext()` + `Save()` | Save state at breakpoints |
| Execution Rollback | `Restore()` | Revert to previous state |
| State Comparison | Multiple contexts | Compare execution paths |
| Error Recovery | `SaveContext()` before risky operations | Restore on failure |

Sources: [QuickAsm/UnicornEngine.cpp:103-135]()

## Integration with x64Types

### CPU Structure Definitions

The integration leverages the `x64Types` DLL for detailed CPU structure definitions used in advanced emulation scenarios:

| Structure | Purpose | Key Fields |
|-----------|---------|------------|
| `CR0` | Control Register 0 | `PE`, `PG`, `WP`, `CD`, `NW` |
| `CR4` | Control Register 4 | `VME`, `PVI`, `PSE`, `PAE`, `VMXE` |
| `DR6` | Debug Status Register | `B0`-`B3`, `BD`, `BS`, `BT` |
| `DR7` | Debug Control Register | `L0`-`L3`, `RW0`-`RW3`, `LEN0`-`LEN3` |
| `IDTR` | Interrupt Descriptor Table Register | `Limit`, `Base` |

Sources: [x64Types/x64Types.h:3-334]()

### Memory Management Structures

```mermaid
graph TB
    subgraph "Page Table Entries"
        HardwarePteX86["HardwarePteX86 - 32-bit PTE"]
        HardwarePteX86PAE["HardwarePteX86PAE - PAE PTE"] 
        HardwarePteX64["HardwarePteX64 - 64-bit PTE"]
    end
    
    subgraph "Common PTE Fields"
        Valid["Valid - Page present"]
        Write["Write - Write permission"]
        Execute["NoExecute - Execute permission"]
        PageFrameNumber["PageFrameNumber - Physical address"]
    end
    
    HardwarePteX86 --> Valid
    HardwarePteX86PAE --> Valid
    HardwarePteX64 --> Valid
    HardwarePteX86 --> Write
    HardwarePteX86PAE --> Write
    HardwarePteX64 --> Write
    HardwarePteX64 --> Execute
```

Sources: [x64Types/x64Types.h:219-275]()

### MSR (Model Specific Register) Support

The `MSR` enum provides comprehensive coverage of x86/x64 model-specific registers for advanced system emulation:

| MSR Category | Examples | Purpose |
|--------------|----------|---------|
| System Control | `EFER`, `STAR`, `LSTAR` | System-level configuration |
| SYSENTER/SYSEXIT | `SysenterCs`, `SysenterEsp`, `SysenterEip` | Fast system calls |
| VMX Control | `VmxBasic`, `VmxPinbasedCtls`, `VmxProcBasedCtls` | Virtualization support |
| Memory Management | `MtrrCap`, `MtrrDefType`, `MtrrPhysBaseN` | Memory type range registers |

Sources: [x64Types/x64Types.h:277-333]()

---

# Page: Register and CPU State Management

# Register and CPU State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [QuickAsm/Icons/break.ico](QuickAsm/Icons/break.ico)
- [QuickAsm/RegisterInfo.cpp](QuickAsm/RegisterInfo.cpp)
- [QuickAsm/RegisterInfo.h](QuickAsm/RegisterInfo.h)
- [x64Types/dllmain.cpp](x64Types/dllmain.cpp)
- [x64Types/x64Types.vcxproj](x64Types/x64Types.vcxproj)
- [x64Types/x64Types.vcxproj.filters](x64Types/x64Types.vcxproj.filters)

</details>



This document covers the x86/x64 register definition system and CPU state representation used throughout QuickAsm. The system provides comprehensive register metadata, type categorization, and integration with the CPU emulation engine. For information about the actual CPU emulation functionality, see [Unicorn Engine Integration](#6.1).

## Register Definition System

QuickAsm maintains a comprehensive database of x86/x64 registers through the `RegisterInfo` system. The core component is the `AllRegisters` vector, which contains metadata for all supported CPU registers across different architectures and bit modes.

The `RegisterInfo` struct defines the essential properties of each register:

| Field | Type | Purpose |
|-------|------|---------|
| `Name` | `std::string` | Human-readable register name |
| `Size` | `int` | Register width in bits |
| `Id` | `x86Register` | Unique register identifier |
| `Category` | `RegisterType` | Register type flags |
| `SubReg` | `x86Register` | Parent register (for sub-registers) |
| `StartBit` | `int` | Bit offset within parent register |

```mermaid
graph TB
    AllRegisters["AllRegisters vector"]
    RegisterInfo["RegisterInfo struct"]
    RegisterType["RegisterType enum"]
    x86Register["x86Register enum"]
    
    AllRegisters --> RegisterInfo
    RegisterInfo --> RegisterType
    RegisterInfo --> x86Register
    
    RegisterInfo --> Name["Name: string"]
    RegisterInfo --> Size["Size: int (bits)"]
    RegisterInfo --> Id["Id: x86Register"]
    RegisterInfo --> Category["Category: RegisterType"]
    RegisterInfo --> SubReg["SubReg: x86Register"]
    RegisterInfo --> StartBit["StartBit: int"]
```

**Register Definition Structure**
Sources: [QuickAsm/RegisterInfo.h:24-31](), [QuickAsm/RegisterInfo.cpp:4-154]()

## Register Categories and Types

The system categorizes registers using the `RegisterType` enum with bitwise flags, enabling registers to belong to multiple categories simultaneously.

```mermaid
graph LR
    RegisterType["RegisterType enum"]
    
    RegisterType --> General["General (0x00001000)"]
    RegisterType --> Segment["Segment (0x00002000)"]
    RegisterType --> FloatingPoint["FloatingPoint (0x00004000)"]
    RegisterType --> SSE["SSE (0x00008000)"]
    RegisterType --> Special["Special (0x00010000)"]
    RegisterType --> Control["Control (0x00020000)"]
    RegisterType --> Descriptor["Descriptor (0x00040000)"]
    
    RegisterType --> Bits16["Bits16 (CS_MODE_16)"]
    RegisterType --> Bits32["Bits32 (CS_MODE_32)"]
    RegisterType --> Bits64["Bits64 (CS_MODE_64)"]
    RegisterType --> AllBits["AllBits (16|32|64)"]
```

**Register Type Categorization**
Sources: [QuickAsm/RegisterInfo.h:6-22]()

### Register Hierarchies

The system models register relationships, particularly how smaller registers are subsets of larger ones:

```mermaid
graph TB
    RAX["RAX (64-bit)"]
    EAX["EAX (32-bit)"]
    AX["AX (16-bit)"]
    AL["AL (8-bit, bits 0-7)"]
    AH["AH (8-bit, bits 8-15)"]
    
    RAX --> EAX
    EAX --> AX
    AX --> AL
    AX --> AH
    
    RBX["RBX (64-bit)"]
    EBX["EBX (32-bit)"]
    BX["BX (16-bit)"]
    BL["BL (8-bit)"]
    BH["BH (8-bit)"]
    
    RBX --> EBX
    EBX --> BX
    BX --> BL
    BX --> BH
```

**x86/x64 Register Hierarchy Example**
Sources: [QuickAsm/RegisterInfo.cpp:9-33]()

## Supported Register Sets

The register database includes comprehensive coverage of x86/x64 register sets:

| Register Family | Examples | Purpose |
|----------------|----------|---------|
| **Instruction Pointers** | `IP`, `EIP`, `RIP` | Program counter |
| **General Purpose** | `AX`/`EAX`/`RAX`, `BX`/`EBX`/`RBX` | Data manipulation |
| **Stack Management** | `SP`/`ESP`/`RSP`, `BP`/`EBP`/`RBP` | Stack operations |
| **Index Registers** | `SI`/`ESI`/`RSI`, `DI`/`EDI`/`RDI` | String operations |
| **Segment Registers** | `CS`, `DS`, `ES`, `SS`, `FS`, `GS` | Memory segmentation |
| **Flags Registers** | `FLAGS`, `EFLAGS`, `RFLAGS` | Processor state flags |
| **Extended x64** | `R8`-`R15` with variants | Additional GP registers |
| **Control Registers** | `CR0`, `CR2`, `CR3`, `CR4`, `CR8` | System control |
| **Descriptor Tables** | `GDTR`, `IDTR`, `LDTR`, `TR` | Memory management |
| **SIMD Registers** | `XMM0`-`XMM15` | Vector operations |

Sources: [QuickAsm/RegisterInfo.cpp:5-154]()

## CPU Architecture Support

The system supports multiple CPU architectures through bit mode flags:

```mermaid
graph LR
    subgraph "16-bit Mode"
        IP16["IP"]
        AX16["AX"]
        FLAGS16["FLAGS"]
        CS16["CS, DS, ES, SS"]
    end
    
    subgraph "32-bit Mode"
        EIP32["EIP"]
        EAX32["EAX"]
        EFLAGS32["EFLAGS"]
        SEG32["CS, DS, ES, SS, FS, GS"]
        CR32["CR0-CR4"]
    end
    
    subgraph "64-bit Mode"
        RIP64["RIP"]
        RAX64["RAX"]
        RFLAGS64["RFLAGS"]
        R8_R15["R8-R15"]
        XMM64["XMM0-XMM15"]
        CR64["CR0-CR4, CR8"]
    end
```

**CPU Mode Register Availability**
Sources: [QuickAsm/RegisterInfo.cpp:5-154](), [QuickAsm/RegisterInfo.h:16-20]()

## Integration with Emulation Engine

The register system integrates closely with the Unicorn emulation engine, as evidenced by the inclusion of `UnicornEngine.h` and the use of `x86Register` enumeration that likely maps to Unicorn's register constants.

```mermaid
graph TB
    UnicornEngine["UnicornEngine"]
    RegisterInfo["RegisterInfo System"]
    x86Register["x86Register enum"]
    AllRegisters["AllRegisters vector"]
    
    UnicornEngine --> RegisterInfo
    RegisterInfo --> x86Register
    RegisterInfo --> AllRegisters
    
    subgraph "Register Operations"
        ReadReg["Read Register Value"]
        WriteReg["Write Register Value"]
        GetRegInfo["Get Register Metadata"]
    end
    
    UnicornEngine --> ReadReg
    UnicornEngine --> WriteReg
    RegisterInfo --> GetRegInfo
```

**Register System Integration**
Sources: [QuickAsm/RegisterInfo.h:3](), [QuickAsm/RegisterInfo.cpp:1-3]()

## x64Types Support Library

The system leverages the `x64Types` DLL project to provide architecture-specific type definitions and constants. This separation allows for modular architecture support and potential future expansion to other CPU architectures.

```mermaid
graph LR
    QuickAsm["QuickAsm Application"]
    x64Types["x64Types.dll"]
    RegisterInfo["RegisterInfo System"]
    
    QuickAsm --> x64Types
    QuickAsm --> RegisterInfo
    RegisterInfo --> x64Types
    
    x64Types --> TypeDefs["Architecture Type Definitions"]
    x64Types --> Constants["Register Constants"]
    x64Types --> Enums["CPU Mode Enumerations"]
```

**Architecture Support Library Integration**
Sources: [x64Types/x64Types.vcxproj:1-165](), [x64Types/dllmain.cpp:1-3]()

The register and CPU state management system provides a robust foundation for assembly development, debugging, and emulation within QuickAsm, offering comprehensive coverage of x86/x64 register architectures while maintaining clear relationships between register variants and CPU modes.

---

# Page: User Interface Components

# User Interface Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HexView/HexViewDraw.cpp](HexView/HexViewDraw.cpp)
- [QuickAsm/AssemblyEditCtrl.cpp](QuickAsm/AssemblyEditCtrl.cpp)
- [QuickAsm/HexViewPanel.cpp](QuickAsm/HexViewPanel.cpp)
- [QuickAsm/HexViewPanel.h](QuickAsm/HexViewPanel.h)
- [QuickAsm/wxHexView.cpp](QuickAsm/wxHexView.cpp)

</details>



This section covers the specialized graphical user interface controls that provide assembly development functionality in QuickAsm. These custom UI components extend the basic wxWidgets framework with domain-specific features for assembly code editing, hex data visualization, and visual resource management.

For information about the overall application framework and window orchestration, see [Main Window Orchestration](#4.2). For details about the underlying Win32 HexView control implementation, see [HexView Library](#8.1).

## Component Overview

QuickAsm's user interface is built around three primary custom components that extend standard wxWidgets controls with assembly-specific functionality:

| Component | Base Class | Primary Purpose | Key Features |
|-----------|------------|-----------------|--------------|
| `AssemblyEditCtrl` | `wxStyledTextCtrl` | Assembly code editing | Syntax highlighting, breakpoint management |
| `wxHexView` | `wxControl` | Binary data visualization | Hex/ASCII display, memory editing |
| `HexViewPanel` | `wxPanel` | Hex view hosting | Notification handling, focus management |

## Component Architecture

```mermaid
graph TB
    subgraph "wxWidgets Framework"
        wxStyledTextCtrl["wxStyledTextCtrl"]
        wxControl["wxControl"]  
        wxPanel["wxPanel"]
    end
    
    subgraph "QuickAsm UI Components"
        AssemblyEditCtrl["AssemblyEditCtrl<br/>Assembly Code Editor"]
        wxHexView["wxHexView<br/>Hex Data Wrapper"]
        HexViewPanel["HexViewPanel<br/>Container Panel"]
    end
    
    subgraph "Win32 Native"
        HexViewControl["HexView Control<br/>Native Win32 Implementation"]
    end
    
    subgraph "Interfaces"
        IHexViewNotify["IHexViewNotify<br/>Notification Interface"]
    end
    
    AssemblyEditCtrl --> wxStyledTextCtrl
    wxHexView --> wxControl
    HexViewPanel --> wxPanel
    
    wxHexView --> HexViewControl
    HexViewPanel --> wxHexView
    HexViewPanel --> IHexViewNotify
    
    style AssemblyEditCtrl fill:#e1f5fe
    style wxHexView fill:#e8f5e8
    style HexViewPanel fill:#fff3e0
```

Sources: [QuickAsm/AssemblyEditCtrl.cpp:1-177](), [QuickAsm/wxHexView.cpp:1-207](), [QuickAsm/HexViewPanel.h:1-23]()

## Data Flow and Integration

```mermaid
flowchart TD
    MainFrame["MainFrame<br/>Central Coordinator"]
    
    subgraph "Assembly Editing"
        AssemblyEditCtrl["AssemblyEditCtrl"]
        SyntaxHighlighting["Syntax Highlighting<br/>Keywords & Registers"]
        BreakpointSystem["Breakpoint Management<br/>MarkerAdd/MarkerDelete"]
    end
    
    subgraph "Hex Data Display"
        HexViewPanel["HexViewPanel<br/>Container"]
        wxHexView["wxHexView<br/>wxWidgets Wrapper"]
        HexViewWin32["HexView Control<br/>Win32 Native"]
        BufferData["Shared Buffer<br/>Memory Data"]
    end
    
    subgraph "Event Handling"
        EditEvents["Edit Commands<br/>Cut/Copy/Paste/Undo"]
        HexEvents["Hex View Events<br/>Selection/Navigation"]
        Notifications["MSWOnNotify<br/>Win32 Messages"]
    end
    
    MainFrame --> AssemblyEditCtrl
    MainFrame --> HexViewPanel
    
    AssemblyEditCtrl --> SyntaxHighlighting
    AssemblyEditCtrl --> BreakpointSystem
    AssemblyEditCtrl --> EditEvents
    
    HexViewPanel --> wxHexView
    wxHexView --> HexViewWin32
    wxHexView --> BufferData
    HexViewPanel --> Notifications
    wxHexView --> HexEvents
    
    EditEvents --> MainFrame
    HexEvents --> MainFrame
    Notifications --> MainFrame
```

Sources: [QuickAsm/AssemblyEditCtrl.cpp:88-95](), [QuickAsm/wxHexView.cpp:21-33](), [QuickAsm/HexViewPanel.cpp:12-18]()

## Assembly Editor Features

The `AssemblyEditCtrl` extends `wxStyledTextCtrl` with assembly-specific functionality:

### Syntax Highlighting System

The editor supports comprehensive x86/x64 assembly syntax highlighting with multiple keyword categories:

| Category | Examples | Style Properties |
|----------|----------|------------------|
| CPU Instructions | `mov`, `add`, `jmp`, `call` | Bold, colored based on theme |
| Registers | `eax`, `rbx`, `xmm0`, `ymm1` | Bold formatting |
| Directives | `%define`, `.data`, `section` | Directive-specific coloring |
| Numbers | Hex, decimal, binary values | Distinct numeric styling |
| Comments | `;` and `#` style comments | Muted color scheme |

The keyword definitions are stored in static arrays within the source code at [QuickAsm/AssemblyEditCtrl.cpp:7-86]().

### Breakpoint Management

Breakpoints are implemented using Scintilla markers:

```cpp
bool AssemblyEditCtrl::ToggleBreakpoint(int line) {
    if (MarkerGet(line) & BreakpointMarker) {
        MarkerDelete(line, 1);
        return false;
    }
    MarkerAdd(line, 1);
    return true;
}
```

The breakpoint system uses marker ID 1 with circular visual indicators and configurable colors based on the current theme.

Sources: [QuickAsm/AssemblyEditCtrl.cpp:133-140](), [QuickAsm/AssemblyEditCtrl.cpp:104-107]()

## Hex View System Architecture

The hex viewing system consists of multiple layers that bridge wxWidgets with a native Win32 control:

### Component Layers

```mermaid
graph TB
    subgraph "Application Layer"
        MainFrameHex["MainFrame Integration"]
    end
    
    subgraph "wxWidgets Layer"
        HexViewPanel["HexViewPanel<br/>wxPanel Container"]
        wxHexView["wxHexView<br/>wxControl Wrapper"]
    end
    
    subgraph "Win32 Layer"
        HexViewHWND["HWND m_hWnd<br/>Native Window Handle"]
        HexViewFunctions["HexView_* Functions<br/>C API Interface"]
    end
    
    subgraph "Data Layer"
        SharedBuffer["Shared Buffer<br/>uint8_t* memory"]
        DisplayParams["Display Parameters<br/>Colors, Fonts, Grouping"]
    end
    
    MainFrameHex --> HexViewPanel
    HexViewPanel --> wxHexView
    wxHexView --> HexViewHWND
    wxHexView --> HexViewFunctions
    
    HexViewFunctions --> SharedBuffer
    HexViewFunctions --> DisplayParams
    
    HexViewPanel -.-> "IHexViewNotify<br/>Event Interface"
```

Sources: [QuickAsm/wxHexView.cpp:10-19](), [QuickAsm/HexViewPanel.cpp:8-10]()

### Memory Buffer Integration

The hex view operates on shared memory buffers provided by the application:

```cpp
bool wxHexView::InitSharedBuffer(uint8_t* p, size_t size) {
    return HexView_InitBufShared(m_hWnd, p, size);
}
```

This allows the hex view to display memory contents directly from the emulation engine or assembled code without copying data.

### Display Customization

The hex view supports extensive display customization through various parameters:

| Feature | Method | Description |
|---------|--------|-------------|
| Line Length | `SetLineLength()` | Bytes per display line |
| Grouping | `SetGrouping()` | Byte grouping (1,2,4,8) |
| Colors | `SetColor()` | Foreground/background colors |
| Font | `SetFont()` | Display font configuration |
| Edit Mode | `SetEditMode()` | ReadOnly/Insert/Overwrite |

Sources: [QuickAsm/wxHexView.cpp:52-78](), [QuickAsm/wxHexView.cpp:123-125]()

## Event Processing System

### Edit Command Processing

Both components implement standard edit commands through a unified interface:

```mermaid
flowchart LR
    Commands["Edit Commands<br/>Copy/Cut/Paste/Undo"]
    
    subgraph "AssemblyEditCtrl"
        AsmHandlers["OnEditCopy<br/>OnEditCut<br/>OnEditPaste<br/>OnEditUndo"]
        AsmCapabilities["CanCopy<br/>CanCut<br/>CanPaste<br/>CanUndo"]
    end
    
    subgraph "wxHexView"
        HexProcessor["ProcessCommand"]
        HexOperations["Copy/Cut/Paste<br/>Delete/Undo/Redo"]
    end
    
    Commands --> AsmHandlers
    Commands --> HexProcessor
    
    AsmHandlers --> AsmCapabilities
    HexProcessor --> HexOperations
```

Sources: [QuickAsm/AssemblyEditCtrl.cpp:144-172](), [QuickAsm/wxHexView.cpp:145-199]()

### Win32 Message Handling

The `HexViewPanel` bridges Win32 messages from the native hex view control to the wxWidgets event system:

```cpp
bool HexViewPanel::MSWOnNotify(int idCtrl, WXLPARAM lParam, WXLPARAM* result) {
    auto hdr = (LPNMHDR)lParam;
    if (hdr->hwndFrom == m_pHexView->GetHWND() && m_pNotify) {
        return m_pNotify->OnHexViewNotify(m_pHexView, idCtrl, hdr, result);
    }
    return wxPanel::MSWOnNotify(idCtrl, lParam, result);
}
```

This allows the main application to receive notifications about selection changes, data modifications, and navigation events from the native control.

Sources: [QuickAsm/HexViewPanel.cpp:12-18](), [QuickAsm/HexViewPanel.h:5-7]()

The detailed implementation of each component is covered in the following subsections: [Assembly Code Editor](#7.1), [Hex Data Viewer](#7.2), and [Visual Resources and Icons](#7.3).

---

# Page: Assembly Code Editor

# Assembly Code Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [QuickAsm/AssemblyEditCtrl.cpp](QuickAsm/AssemblyEditCtrl.cpp)
- [QuickAsm/AssemblyEditCtrl.h](QuickAsm/AssemblyEditCtrl.h)

</details>



This document covers the `AssemblyEditCtrl` component, which provides the primary text editing interface for assembly code within QuickAsm. This specialized editor extends wxWidgets' `wxStyledTextCtrl` to offer syntax highlighting, breakpoint management, and assembly-specific editing features.

For information about the broader user interface architecture, see [User Interface Components](#7). For details about how breakpoints integrate with the debugging system, see [Emulation and Debugging](#6).

## Overview

The Assembly Code Editor is implemented as the `AssemblyEditCtrl` class, which serves as QuickAsm's primary code editing component. Built on the Scintilla text editor framework via wxWidgets' `wxStyledTextCtrl`, it provides specialized functionality for x86/x64 assembly programming including comprehensive syntax highlighting, visual breakpoint management, and standard text editing operations.

**Core Architecture**

```mermaid
classDiagram
    class wxStyledTextCtrl {
        +SetLexer()
        +SetKeyWords()
        +StyleSetForeground()
        +MarkerDefine()
        +MarkerAdd()
    }
    
    class AssemblyEditCtrl {
        +Init()
        +ToggleBreakpoint(int line)
        +OnEditCopy()
        +OnEditPaste()
        +OnEditCut()
        +OnMarginClick()
        -BreakpointMarker = 2
    }
    
    wxStyledTextCtrl <|-- AssemblyEditCtrl
    
    class "Scintilla Editor" {
        <<external>>
        "Text Editing Engine"
    }
    
    wxStyledTextCtrl --> "Scintilla Editor"
```

Sources: [QuickAsm/AssemblyEditCtrl.h:3-4](), [QuickAsm/AssemblyEditCtrl.cpp:5]()

## Syntax Highlighting System

The editor implements comprehensive syntax highlighting for x86/x64 assembly language through predefined keyword sets and lexer configuration. The highlighting system categorizes assembly elements into distinct syntax classes for visual differentiation.

**Keyword Categories**

| Category | Style Constant | Example Keywords |
|----------|----------------|------------------|
| CPU Instructions | `wxSTC_ASM_CPUINSTRUCTION` | `mov`, `add`, `call`, `jmp` |
| Math Instructions | `wxSTC_ASM_MATHINSTRUCTION` | `f2xm1`, `fabs`, `fadd` |
| Registers | `wxSTC_ASM_REGISTER` | `eax`, `ebx`, `rax`, `xmm0` |
| Directives | `wxSTC_ASM_DIRECTIVE` | `%define`, `.data`, `section` |
| Numbers | `wxSTC_ASM_NUMBER` | Numeric literals |
| Strings | `wxSTC_ASM_STRING` | String literals |
| Comments | `wxSTC_ASM_COMMENT` | Line and block comments |

**Syntax Highlighting Flow**

```mermaid
flowchart TD
    Init["Init()"] --> SetLexer["SetLexer(wxSTC_LEX_ASM)"]
    SetLexer --> LoadKeywords["Load KeyWords_ASM arrays"]
    LoadKeywords --> SetKeywords["SetKeyWords() for each category"]
    SetKeywords --> CheckTheme["Check system theme"]
    CheckTheme --> ApplyColors["Apply color scheme"]
    
    ApplyColors --> StyleCPU["Style CPU instructions (YELLOW/BLUE)"]
    ApplyColors --> StyleReg["Style registers (WHITE/BLACK, bold)"]
    ApplyColors --> StyleDir["Style directives (ORANGE/BROWN)"]
    ApplyColors --> StyleNum["Style numbers (CYAN/PURPLE)"]
    ApplyColors --> StyleStr["Style strings"]
    ApplyColors --> StyleCom["Style comments (GREEN)"]
    
    style Init fill:#e1f5fe
    style CheckTheme fill:#fff3e0
```

Sources: [QuickAsm/AssemblyEditCtrl.cpp:7-86](), [QuickAsm/AssemblyEditCtrl.cpp:111-131]()

## Breakpoint Management

The editor provides visual breakpoint functionality through Scintilla's marker system, allowing users to set and remove breakpoints by clicking in the symbol margin.

**Breakpoint System Components**

```mermaid
flowchart LR
    User["User clicks margin"] --> MarginClick["OnMarginClick event"]
    MarginClick --> ToggleBreak["ToggleBreakpoint(line)"]
    
    ToggleBreak --> CheckExisting["MarkerGet(line) & BreakpointMarker"]
    CheckExisting -->|Has marker| RemoveMarker["MarkerDelete(line, 1)"]
    CheckExisting -->|No marker| AddMarker["MarkerAdd(line, 1)"]
    
    RemoveMarker --> ReturnFalse["return false"]
    AddMarker --> ReturnTrue["return true"]
    
    subgraph "Visual Setup"
        MarkerDefine["MarkerDefine(1, wxSTC_MARK_CIRCLE)"]
        SetBackground["MarkerSetBackground(1, RGB(128,0,0))"]
        SetMargin["SetMarginBackground(1, RGB(128,128,128))"]
    end
```

The breakpoint system uses marker ID `1` with a circular visual representation and dark red background color. The `BreakpointMarker` constant (value `2`) serves as a bitmask for identifying breakpoint markers.

Sources: [QuickAsm/AssemblyEditCtrl.h:10-14](), [QuickAsm/AssemblyEditCtrl.cpp:133-140](), [QuickAsm/AssemblyEditCtrl.cpp:104-107]()

## Editor Configuration

The editor initialization establishes the visual layout, margins, and basic editing behavior through the `Init()` method.

**Configuration Parameters**

| Setting | Value | Purpose |
|---------|-------|---------|
| Tab Width | 4 spaces | Code indentation |
| Font | Consolas 12pt | Monospace display |
| Margin 0 | Line numbers, 30px width | Line number display |
| Margin 1 | Symbols, 26px width | Breakpoint markers |
| Lexer | `wxSTC_LEX_ASM` | Assembly syntax recognition |

**Initialization Sequence**

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Editor as "AssemblyEditCtrl"
    participant Scintilla as "wxStyledTextCtrl"
    
    App->>Editor: Init()
    Editor->>Scintilla: SetMarginSensitive(1, true)
    Editor->>Scintilla: SetTabWidth(4)
    Editor->>Scintilla: SetMarginType(0, wxSTC_MARGIN_NUMBER)
    Editor->>Scintilla: SetMarginType(1, wxSTC_MARGIN_SYMBOL)
    Editor->>Scintilla: MarkerDefine(1, wxSTC_MARK_CIRCLE)
    Editor->>Scintilla: SetMarginWidth(0, 30)
    Editor->>Scintilla: SetMarginWidth(1, 26)
    Editor->>Scintilla: SetLexer(wxSTC_LEX_ASM)
    Editor->>Scintilla: StyleSetFont(wxSTC_STYLE_DEFAULT, font)
    Editor->>Editor: Apply syntax highlighting
```

Sources: [QuickAsm/AssemblyEditCtrl.cpp:97-131]()

## Event Handling

The editor handles standard editing operations through wxWidgets command events, providing integration with application menus and keyboard shortcuts.

**Supported Edit Operations**

```mermaid
graph TB
    subgraph "Standard Editing"
        Copy["OnEditCopy()"] --> CanCopy["CanCopy() check"]
        Cut["OnEditCut()"] --> CanCut["CanCut() check"]
        Paste["OnEditPaste()"] --> CanPaste["CanPaste() check"]
        Clear["OnEditClear()"] --> ReadOnly["!GetReadOnly() check"]
        Undo["OnEditUndo()"] --> CanUndo["CanUndo() check"]
        Redo["OnEditRedo()"] --> CanRedo["CanRedo() check"]
    end
    
    subgraph "Event Binding"
        BindCopy["Bind(wxEVT_MENU, OnEditCopy, wxID_COPY)"]
        BindCut["Bind(wxEVT_MENU, OnEditCut, wxID_CUT)"]
        BindPaste["Bind(wxEVT_MENU, OnEditPaste, wxID_PASTE)"]
        BindClear["Bind(wxEVT_MENU, OnEditClear, wxID_CLEAR)"]
        BindUndo["Bind(wxEVT_MENU, OnEditUndo, wxID_UNDO)"]
        BindRedo["Bind(wxEVT_MENU, OnEditRedo, wxID_REDO)"]
    end
```

Each edit operation includes validation checks before executing the corresponding Scintilla method, ensuring operations are only performed when appropriate (e.g., paste only when clipboard contains valid data, cut only when text is selected).

Sources: [QuickAsm/AssemblyEditCtrl.cpp:89-95](), [QuickAsm/AssemblyEditCtrl.cpp:144-172]()

## Theme Adaptation

The editor automatically adapts its color scheme based on the system's appearance settings, providing appropriate contrast in both light and dark modes.

**Theme-Aware Color Scheme**

```mermaid
flowchart TD
    GetAppearance["wxSystemSettingsNative::GetAppearance()"] --> CheckDark["IsDark()"]
    
    CheckDark -->|true| DarkTheme["Dark Theme Colors"]
    CheckDark -->|false| LightTheme["Light Theme Colors"]
    
    DarkTheme --> DarkColors["DEFAULT: WHITE<br/>DIRECTIVE: ORANGE<br/>NUMBER: CYAN<br/>CPUINSTRUCTION: YELLOW<br/>COMMENT: GREEN"]
    
    LightTheme --> LightColors["DEFAULT: BLACK<br/>DIRECTIVE: BROWN<br/>NUMBER: PURPLE<br/>CPUINSTRUCTION: BLUE<br/>COMMENT: #008000"]
    
    DarkColors --> ApplyStyles["StyleSetForeground()"]
    LightColors --> ApplyStyles
```

The theming system ensures readability across different system configurations while maintaining consistent syntax element identification through color coding.

Sources: [QuickAsm/AssemblyEditCtrl.cpp:116-128]()

---

# Page: Hex Data Viewer

# Hex Data Viewer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HexView/HexView.vcxproj](HexView/HexView.vcxproj)
- [HexView/HexViewDraw.cpp](HexView/HexViewDraw.cpp)
- [QuickAsm/HexViewPanel.cpp](QuickAsm/HexViewPanel.cpp)
- [QuickAsm/HexViewPanel.h](QuickAsm/HexViewPanel.h)
- [QuickAsm/wxHexView.cpp](QuickAsm/wxHexView.cpp)
- [QuickAsm/wxHexView.h](QuickAsm/wxHexView.h)

</details>



The Hex Data Viewer system provides comprehensive binary data visualization and editing capabilities within QuickAsm. This system consists of a native Win32 hex editor control, a wxWidgets wrapper, and integration components that allow users to view and edit machine code, memory contents, and binary files in hexadecimal format.

For information about the assembly code editor, see [Assembly Code Editor](#7.1). For details about the overall UI architecture, see [User Interface Components](#7).

## System Architecture

The Hex Data Viewer follows a layered architecture with a native Win32 control at its core, wrapped by wxWidgets components for cross-platform compatibility:

**HexView System Architecture**
```mermaid
flowchart TB
    subgraph "Application Layer"
        MainFrame["MainFrame"]
        HexViewPanel["HexViewPanel"]
    end
    
    subgraph "wxWidgets Layer" 
        wxHexView["wxHexView<br/>wxControl wrapper"]
        IHexViewNotify["IHexViewNotify<br/>Notification interface"]
    end
    
    subgraph "Native Win32 Layer"
        HexViewControl["HexView Win32 Control<br/>CreateHexView()"]
        HexViewAPI["HexView API Functions<br/>HexView_SetCurPos()<br/>HexView_SetFont()<br/>HexView_Copy()"]
    end
    
    subgraph "HexView Static Library"
        HexViewCore["HexView Class<br/>Core Implementation"]
        HexViewDraw["Drawing Engine<br/>PaintLine()<br/>FormatLine()"]
        DataSequence["Data Management<br/>sequence.cpp<br/>seqbuf.cpp"]
    end
    
    MainFrame --> HexViewPanel
    HexViewPanel --> wxHexView
    HexViewPanel --> IHexViewNotify
    wxHexView --> HexViewControl
    wxHexView --> HexViewAPI
    HexViewControl --> HexViewCore
    HexViewCore --> HexViewDraw
    HexViewCore --> DataSequence
```

Sources: [HexView/HexView.vcxproj:1-203](), [QuickAsm/wxHexView.h:1-128](), [QuickAsm/HexViewPanel.h:1-23]()

## Core Components

### HexView Static Library

The `HexView` static library implements the core hex editing functionality as a native Win32 control. The library is organized into specialized modules:

| Module | File | Purpose |
|--------|------|---------|
| Core Control | `HexView.cpp` | Main control implementation and window management |
| Rendering | `HexViewDraw.cpp` | Text formatting, color management, and drawing |
| Input Handling | `HexViewKeyboard.cpp`, `HexViewMouse.cpp` | User input processing |
| Navigation | `HexViewScroll.cpp` | Scrolling and viewport management |
| Data Operations | `HexViewFile.cpp`, `HexViewClipboard.cpp` | File I/O and clipboard integration |
| Search | `HexViewFind.cpp` | Pattern searching and highlighting |
| Annotations | `HexViewBookmark.cpp`, `HexViewHighlight.cpp` | Bookmarks and visual highlighting |
| Data Management | `sequence.cpp`, `seqbuf.cpp` | Efficient large file handling |

**HexView Library Structure**
```mermaid
classDiagram
    class HexViewControl {
        +HWND m_hWnd
        +HFONT m_hFont
        +size_w m_nVScrollPos
        +size_w m_nHScrollPos
        +int m_nBytesPerLine
        +FormatLine() size_t
        +PaintLine() int
        +OnPaint() LRESULT
    }
    
    class DataSequence {
        +sequence m_pDataSeq
        +render() size_t
        +size() size_w
        +insert() bool
        +erase() bool
    }
    
    class ColorManager {
        +COLORREF m_ColourList[]
        +SetHexColour() BOOL
        +GetHexColour() COLORREF
        +RealiseColour() COLORREF
    }
    
    class BookmarkSystem {
        +BOOKNODE m_BookHead
        +BOOKNODE m_BookTail
        +FindBookmark() BOOKNODE*
        +AddBookmark() bool
    }
    
    HexViewControl --> DataSequence
    HexViewControl --> ColorManager
    HexViewControl --> BookmarkSystem
```

Sources: [HexView/HexView.vcxproj:171-203](), [HexView/HexViewDraw.cpp:461-557]()

### wxHexView Wrapper

The `wxHexView` class [QuickAsm/wxHexView.h:72-126]() provides a wxWidgets-compatible interface to the native HexView control:

```cpp
class wxHexView : public wxControl {
    // Core functionality
    void SetCurrentPos(uint64_t position);
    size_t GetCurrentPos() const;
    bool InitSharedBuffer(uint8_t* p, size_t size);
    
    // Display configuration
    bool SetStyle(HexViewStyles mask, HexViewStyles style);
    bool SetLineLength(int length);
    bool SetGrouping(int bytes);
    EditMode GetEditMode() const;
    
    // Selection and editing
    bool SetSel(size_t start, size_t end);
    std::pair<size_t, size_t> GetSelection() const;
    bool Copy() const;
    bool Paste();
    bool Cut();
};
```

**Display Style Configuration**
```mermaid
flowchart LR
    subgraph "Format Options"
        FormatHex["HVS_FORMAT_HEX<br/>Hexadecimal"]
        FormatDec["HVS_FORMAT_DEC<br/>Decimal"] 
        FormatOct["HVS_FORMAT_OCT<br/>Octal"]
        FormatBin["HVS_FORMAT_BIN<br/>Binary"]
    end
    
    subgraph "Address Display"
        AddrHex["HVS_ADDR_HEX<br/>Hex addresses"]
        AddrDec["HVS_ADDR_DEC<br/>Decimal addresses"]
        AddrVisible["HVS_ADDR_VISIBLE<br/>Show addresses"]
    end
    
    subgraph "ASCII Column"
        AsciiVisible["HVS_ASCII_VISIBLE<br/>Show ASCII"]
        AsciiShowCtrls["HVS_ASCII_SHOWCTRLS<br/>Show control chars"]
        AsciiShowExtended["HVS_ASCII_SHOWEXTD<br/>Show extended chars"]
    end
    
    wxHexView --> FormatHex
    wxHexView --> AddrHex  
    wxHexView --> AsciiVisible
```

Sources: [QuickAsm/wxHexView.h:5-70](), [QuickAsm/wxHexView.cpp:60-78]()

### HexViewPanel Integration

The `HexViewPanel` class [QuickAsm/HexViewPanel.h:9-22]() serves as a container and notification handler:

```cpp
class HexViewPanel : public wxPanel {
public:
    bool MSWOnNotify(int idCtrl, WXLPARAM lParam, WXLPARAM* result) override;
    LRESULT MSWWindowProc(WXUINT msg, WXWPARAM wParam, WXLPARAM lParam) override;
    void SetHexView(wxHexView* pHexView);
};

struct IHexViewNotify abstract {
    virtual bool OnHexViewNotify(wxHexView* pHexView, int idCtrl, LPNMHDR, WXLPARAM* result) = 0;
};
```

Sources: [QuickAsm/HexViewPanel.h:5-22](), [QuickAsm/HexViewPanel.cpp:12-40]()

## Data Display and Formatting

### Line Formatting System

The hex viewer uses a sophisticated line formatting system implemented in `FormatLine()` [HexView/HexViewDraw.cpp:269-427]():

**Line Formatting Process**
```mermaid
flowchart TD
    InputData["Raw Byte Data<br/>BYTE* data"] --> FormatAddress["FormatAddress()<br/>Generate address column"]
    FormatAddress --> FormatHexUnits["FormatHexUnit()<br/>Convert bytes to hex text"]
    FormatHexUnits --> FormatAscii["Format ASCII Column<br/>Handle control characters"]
    FormatAscii --> ApplyColors["Apply Color Attributes<br/>ATTR* attrList"]
    ApplyColors --> OutputBuffer["Formatted Text Buffer<br/>TCHAR* szBuf"]
    
    subgraph "Color Management"
        GetHighlightCol["GetHighlightCol()<br/>Determine colors"]
        AddAttr["AddAttr()<br/>Set text attributes"]
    end
    
    ApplyColors --> GetHighlightCol
    GetHighlightCol --> AddAttr
```

The system supports multiple data formats through `FormatHexUnit()` [HexView/HexViewDraw.cpp:153-192]():

| Format | Bytes Per Unit | Example Output |
|--------|---------------|----------------|
| `HVS_FORMAT_HEX` | 1,2,4,8 | `FF`, `FFFF`, `FFFFFFFF` |
| `HVS_FORMAT_DEC` | 1 | `255` |
| `HVS_FORMAT_OCT` | 1 | `377` |
| `HVS_FORMAT_BIN` | 1 | `11111111` |

Sources: [HexView/HexViewDraw.cpp:153-192](), [HexView/HexViewDraw.cpp:269-427]()

### Color System

The hex viewer implements a comprehensive color system with support for:

- **Selection highlighting** with multiple selection types (`HVC_SELECTION`, `HVC_SELECTION2`)
- **Data modification tracking** (`HVC_MODIFY`, `HVC_MODIFYSEL`)
- **Search result highlighting** (`HVC_MATCHED`, `HVC_MATCHEDSEL`)
- **Bookmark visualization** (`HVC_BOOKMARK_FG`, `HVC_BOOKMARK_BG`)
- **Address and hex/ASCII column styling**

```cpp
enum class ColorType {
    Background = HVC_BACKGROUND,
    Selection = HVC_SELECTION,
    Address = HVC_ADDRESS,
    Hexodd = HVC_HEXODD,
    Hexeven = HVC_HEXEVEN,
    Ascii = HVC_ASCII,
    Modify = HVC_MODIFY,
    Matched = HVC_MATCHED
};
```

Sources: [QuickAsm/wxHexView.h:44-70](), [HexView/HexViewDraw.cpp:131-151]()

## Edit Modes and Operations

### Edit Mode Support

The hex viewer supports multiple editing modes defined by the `EditMode` enumeration:

| Mode | Value | Description |
|------|-------|-------------|
| `ReadOnly` | `HVMODE_READONLY` | No editing allowed |
| `Insert` | `HVMODE_INSERT` | Insert new bytes |
| `Overwrite` | `HVMODE_OVERWRITE` | Replace existing bytes |
| `QuickSave` | `HVMODE_QUICKSAVE` | Auto-save changes |

### Clipboard Integration

The system provides comprehensive clipboard support through `wxHexView` methods:

```cpp
bool Copy() const;      // Copy selection to clipboard
bool Cut();             // Cut selection to clipboard  
bool Paste();           // Paste from clipboard
bool CanCopy() const;   // Check if copy is possible
bool CanPaste() const;  // Check if paste is possible
```

**Clipboard Operation Flow**
```mermaid
sequenceDiagram
    participant User
    participant wxHexView
    participant HexViewAPI
    participant Clipboard
    
    User->>wxHexView: Copy()
    wxHexView->>wxHexView: CanCopy()
    wxHexView->>HexViewAPI: HexView_Copy(m_hWnd)
    HexViewAPI->>Clipboard: SetClipboardData()
    Clipboard-->>User: Data available
    
    User->>wxHexView: Paste()
    wxHexView->>wxHexView: CanPaste()
    wxHexView->>HexViewAPI: HexView_Paste(m_hWnd)
    HexViewAPI->>Clipboard: GetClipboardData()
    Clipboard-->>HexViewAPI: Binary data
    HexViewAPI-->>User: Data inserted
```

Sources: [QuickAsm/wxHexView.cpp:157-199](), [QuickAsm/wxHexView.h:111-122]()

## Integration with QuickAsm

The Hex Data Viewer integrates with QuickAsm's assembly development workflow by:

1. **Displaying assembled machine code** from the assembler engines
2. **Showing CPU emulator memory contents** during debugging sessions  
3. **Visualizing binary file data** for analysis
4. **Providing hex editing capabilities** for manual code modification

The system receives data through the `InitSharedBuffer()` method, allowing it to display memory-mapped data from the Unicorn Engine emulator or assembled code from the Keystone/NASM assemblers.

Sources: [QuickAsm/wxHexView.cpp:31-33](), [QuickAsm/HexViewPanel.cpp:1-41]()

---

# Page: Visual Resources and Icons

# Visual Resources and Icons

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [QuickAsm/Icons/16bit.ico](QuickAsm/Icons/16bit.ico)
- [QuickAsm/Icons/32bit.ico](QuickAsm/Icons/32bit.ico)
- [QuickAsm/Icons/64bit.ico](QuickAsm/Icons/64bit.ico)
- [QuickAsm/Icons/8.ico](QuickAsm/Icons/8.ico)
- [QuickAsm/Icons/Restart.ico](QuickAsm/Icons/Restart.ico)
- [QuickAsm/Icons/SetNext.ico](QuickAsm/Icons/SetNext.ico)
- [QuickAsm/Icons/StepInto.ico](QuickAsm/Icons/StepInto.ico)
- [QuickAsm/Icons/StepOut.ico](QuickAsm/Icons/StepOut.ico)
- [QuickAsm/Icons/StepOver.ico](QuickAsm/Icons/StepOver.ico)
- [QuickAsm/LocalArtProvider.cpp](QuickAsm/LocalArtProvider.cpp)
- [QuickAsm/QuickAsm.rc](QuickAsm/QuickAsm.rc)
- [QuickAsm/resource.h](QuickAsm/resource.h)

</details>



This document covers the visual resource management system in QuickAsm, specifically focusing on icon handling and the art provider infrastructure. The system provides a centralized way to manage and serve icons throughout the application interface.

For information about other UI components that consume these icons, see [User Interface Components](#7).

## LocalArtProvider Architecture

The `LocalArtProvider` class serves as the central icon management system, implementing wxWidgets' `wxArtProvider` interface to supply custom icons to the application. This provider maintains a mapping between standard wxWidgets art IDs and QuickAsm's custom icon resources.

```mermaid
graph TB
    subgraph "wxWidgets Framework"
        wxArtProvider["wxArtProvider"]
        wxArtID["wxArtID Constants"]
        wxBitmapBundle["wxBitmapBundle"]
    end
    
    subgraph "QuickAsm Icon System"
        LocalArtProvider["LocalArtProvider"]
        IconMapping["iconsMap[] Static Table"]
        ResourceIDs["Resource ID Constants"]
    end
    
    subgraph "Icon Resources"
        IconFiles["Icons/*.ico Files"]
        ResourceFile["QuickAsm.rc"]
        ResourceHeader["resource.h"]
    end
    
    wxArtProvider --> LocalArtProvider
    LocalArtProvider --> IconMapping
    LocalArtProvider --> wxBitmapBundle
    IconMapping --> ResourceIDs
    ResourceIDs --> ResourceHeader
    ResourceFile --> IconFiles
    LocalArtProvider --> ResourceFile
```

**Icon Resolution Flow**

```mermaid
flowchart TD
    Request["UI Component Requests Icon"] --> CreateBitmapBundle["LocalArtProvider::CreateBitmapBundle()"]
    CreateBitmapBundle --> CheckMapping["Check iconsMap[] for Art ID"]
    CheckMapping --> Found{"Mapping Found?"}
    
    Found -->|Yes| GetResource["Get Icon Resource Name"]
    GetResource --> Special{"Special Case?"}
    Special -->|RESTART| UseResourceID["Use IDI_RESTART Resource ID"]
    Special -->|Normal| UseIconName["Use Mapped Icon Name"]
    
    UseResourceID --> CreateBundle["wxIconBundle Creation"]
    UseIconName --> CreateBundle
    CreateBundle --> ReturnBundle["Return wxBitmapBundle"]
    
    Found -->|No| Fallback["wxIconBundle with Art ID"]
    Fallback --> ReturnBundle
```

Sources: [QuickAsm/LocalArtProvider.cpp:1-32](), [QuickAsm/LocalArtProvider.h]()

## Icon Mapping System

The `LocalArtProvider` maintains a static mapping table that associates wxWidgets standard art IDs with QuickAsm's icon resources. This mapping enables consistent icon usage across the application while maintaining compatibility with wxWidgets UI components.

| wxWidgets Art ID | Icon Resource | Description |
|------------------|---------------|-------------|
| `wxART_FILE_OPEN` | `"OPEN"` | File open operations |
| `wxART_UNDO` | `"UNDO"` | Undo operations |
| `wxART_REDO` | `"REDO"` | Redo operations |
| `wxART_COPY` | `"COPY"` | Copy operations |
| `wxART_CUT` | `"CUT"` | Cut operations |
| `wxART_FILE_SAVE` | `"SAVE"` | Save file operations |
| `wxART_FILE_SAVE_AS` | `"SAVEAS"` | Save As operations |
| `wxART_PASTE` | `"PASTE"` | Paste operations |
| `wxART_EDIT` | `"EDIT"` | Edit operations |
| `"RESTART"` | `IDI_RESTART` | Application restart |

The implementation handles special cases where icons reference resource IDs directly rather than named resources:

```cpp
{ "RESTART", wxString::Format("#%d", IDI_RESTART) }
```

Sources: [QuickAsm/LocalArtProvider.cpp:6-20](), [QuickAsm/resource.h:5]()

## Icon Resource Collection

QuickAsm includes a comprehensive set of icon resources organized into several categories:

**File Operations**
- `OPEN` - File opening
- `SAVE` - File saving  
- `SAVEAS` - Save As dialog
- `ASMFILE` - Assembly file type
- `BINARY` - Binary file operations

**Edit Operations**
- `COPY` - Copy to clipboard
- `CUT` - Cut to clipboard
- `PASTE` - Paste from clipboard
- `UNDO` - Undo last action
- `REDO` - Redo last action
- `EDIT` - General editing

**Architecture Indicators**
- `8BIT` - 8-bit architecture mode
- `16BIT` - 16-bit architecture mode  
- `32BIT` - 32-bit architecture mode
- `64BIT` - 64-bit architecture mode

**Debugging Operations**
- `RUN` - Execute program
- `STOP` - Stop execution
- `STEPINTO` - Step into function
- `STEPOUT` - Step out of function
- `STEPOVER` - Step over instruction
- `BREAKPOINT` - Breakpoint management

**Data View Operations**
- `MEMORY` - Memory viewer
- `REGISTERS` - Register viewer
- `1BYTE`, `2BYTES`, `4BYTES`, `8BYTES` - Data size indicators

**Build Operations**
- `BUILD` - Build/compile operations
- `ASMSTUDIO` - Main application icon

Sources: [QuickAsm/QuickAsm.rc:35-159](), [QuickAsm/Icons/]()

## Icon File Organization

The icon assets are stored in the `Icons/` directory as individual `.ico` files. Each icon file contains multiple resolutions to support different display scales and contexts:

```mermaid
graph TD
    IconsDir["Icons/ Directory"]
    
    subgraph "Core Icons"
        Restart["Restart.ico"]
        Open["open.ico"] 
        Save["save.ico"]
        Copy["copy.ico"]
    end
    
    subgraph "Architecture Icons"
        Icon8["8.ico"]
        Icon16["16bit.ico"]
        Icon32["32bit.ico"] 
        Icon64["64bit.ico"]
    end
    
    subgraph "Debug Icons"
        StepInto["StepInto.ico"]
        StepOut["StepOut.ico"]
        StepOver["stepover.ico"]
    end
    
    IconsDir --> Restart
    IconsDir --> Open
    IconsDir --> Save
    IconsDir --> Copy
    IconsDir --> Icon8
    IconsDir --> Icon16
    IconsDir --> Icon32
    IconsDir --> Icon64
    IconsDir --> StepInto
    IconsDir --> StepOut
```

The resource compiler includes these files in the application executable through the resource script definitions. Each icon supports multiple sizes (typically 16x16, 32x32, and 48x48 pixels) to ensure proper display at different UI scales.

Sources: [QuickAsm/Icons/Restart.ico](), [QuickAsm/Icons/64bit.ico](), [QuickAsm/Icons/32bit.ico](), [QuickAsm/Icons/8.ico](), [QuickAsm/Icons/16bit.ico](), [QuickAsm/Icons/StepInto.ico](), [QuickAsm/Icons/StepOut.ico]()

## Integration with wxWidgets UI

The `LocalArtProvider` integrates seamlessly with wxWidgets' art provider system, allowing UI components to request icons using standard art IDs. The system automatically handles icon scaling and format conversion through `wxBitmapBundle` objects.

```mermaid
sequenceDiagram
    participant UI as "UI Component"
    participant Art as "wxArtProvider System"
    participant Local as "LocalArtProvider"
    participant Resource as "Resource System"
    
    UI->>Art: Request Icon (wxART_FILE_OPEN)
    Art->>Local: CreateBitmapBundle(wxART_FILE_OPEN)
    Local->>Local: Lookup in iconsMap[]
    Local->>Resource: Load "OPEN" icon resource
    Resource-->>Local: Return icon data
    Local->>Local: Create wxBitmapBundle
    Local-->>Art: Return wxBitmapBundle
    Art-->>UI: Provide icon bitmap
```

The system supports both named resources and resource ID references, providing flexibility in how icons are stored and accessed within the application binary.

Sources: [QuickAsm/LocalArtProvider.cpp:22-30]()

---

# Page: Build System and Project Structure

# Build System and Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [QuickAsm/QuickAsm.vcxproj](QuickAsm/QuickAsm.vcxproj)
- [QuickAsm/QuickAsm.vcxproj.filters](QuickAsm/QuickAsm.vcxproj.filters)

</details>



This document explains the Visual Studio-based build system, project configurations, dependency management, and source code organization for QuickAsm. It covers the MSBuild project structure, vcpkg integration, and compilation settings that enable QuickAsm to function as a comprehensive x86/x64 assembly development environment.

For information about the individual code components and their relationships, see [Architecture Overview](#3). For details about the HexView library build process, see [HexView Library](#8.1).

## Build System Overview

QuickAsm uses Microsoft Visual Studio 2022 with the v143 platform toolset and MSBuild as its primary build system. The solution consists of a main application project and a supporting static library project, with external dependencies managed through vcpkg.

```mermaid
graph TB
    subgraph "QuickAsm Solution"
        MainProj["QuickAsm.vcxproj<br/>Main Application<br/>ConfigurationType: Application"]
        HexViewProj["HexView.vcxproj<br/>Static Library<br/>ConfigurationType: StaticLibrary"]
    end
    
    subgraph "External Dependencies"
        vcpkg["vcpkg Package Manager"]
        wxWidgets["wxWidgets GUI Framework"]
        Keystone["Keystone Assembler Engine"]
        Capstone["Capstone Disassembler Engine"] 
        Unicorn["Unicorn Emulation Engine"]
    end
    
    subgraph "Build Configurations"
        DebugWin32["Debug|Win32"]
        ReleaseWin32["Release|Win32"]
        DebugX64["Debug|x64"]
        ReleaseX64["Release|x64"]
    end
    
    MainProj --> HexViewProj
    MainProj --> vcpkg
    vcpkg --> wxWidgets
    vcpkg --> Keystone
    vcpkg --> Capstone
    vcpkg --> Unicorn
    
    MainProj --> DebugWin32
    MainProj --> ReleaseWin32
    MainProj --> DebugX64
    MainProj --> ReleaseX64
```

Sources: [QuickAsm/QuickAsm.vcxproj:1-262]()

## Project Configurations

The build system supports four target configurations, each with specific compiler and linker settings optimized for different deployment scenarios.

| Configuration | Platform | Runtime Library | Optimizations | Debug Info | Primary Use Case |
|---------------|----------|-----------------|---------------|------------|------------------|
| Debug\|Win32 | Win32 | MultiThreadedDebug | Disabled | Full | 32-bit development |
| Release\|Win32 | Win32 | MultiThreaded | Enabled | Optimized | 32-bit deployment |
| Debug\|x64 | x64 | MultiThreadedDebug | Disabled | Full | 64-bit development |
| Release\|x64 | x64 | MultiThreaded | Enabled | Optimized | 64-bit deployment |

### Compiler Settings

All configurations use the following common settings:
- **Language Standard**: C++20 (`stdcpp20`)
- **Platform Toolset**: Visual Studio 2022 (v143)
- **Character Set**: Unicode
- **Precompiled Headers**: Enabled with `pch.h`
- **Conformance Mode**: Enabled
- **Warning Level**: Level 3

```mermaid
graph LR
    subgraph "Compilation Pipeline"
        SourceFiles["Source Files<br/>(.cpp, .c)"]
        PCH["pch.h<br/>Precompiled Header"]
        Compiler["MSVC Compiler<br/>C++20 Standard"]
        ObjectFiles["Object Files<br/>(.obj)"]
    end
    
    subgraph "Configuration-Specific Settings"
        DebugSettings["Debug Configurations<br/>SDLCheck: true<br/>RuntimeLibrary: MultiThreadedDebug<br/>Optimizations: Disabled"]
        ReleaseSettings["Release Configurations<br/>WholeProgramOptimization: true<br/>FunctionLevelLinking: true<br/>IntrinsicFunctions: true"]
    end
    
    SourceFiles --> PCH
    PCH --> Compiler
    Compiler --> ObjectFiles
    
    Compiler --> DebugSettings
    Compiler --> ReleaseSettings
```

Sources: [QuickAsm/QuickAsm.vcxproj:88-172]()

## Dependency Management with vcpkg

QuickAsm uses vcpkg for managing external C++ libraries, with static linking configuration to simplify deployment.

### vcpkg Configuration

The project configures vcpkg with static linking for all platforms:

```mermaid
graph TB
    subgraph "vcpkg Configuration"
        VcpkgProps["vcpkg Properties<br/>VcpkgUseStatic: true<br/>VcpkgUseMD: false (Debug)<br/>VcpkgUseMD: default (Release)"]
    end
    
    subgraph "Managed Dependencies"
        wxWidgetsLib["wxWidgets<br/>Cross-platform GUI Toolkit"]
        KeystoneLib["Keystone Engine<br/>Lightweight Multi-arch Assembler"]
        CapstoneLib["Capstone Engine<br/>Multi-arch Disassembler"]
        UnicornLib["Unicorn Engine<br/>Lightweight CPU Emulator"]
    end
    
    subgraph "Additional System Libraries"
        comctl32["comctl32.lib<br/>Windows Common Controls"]
        Rpcrt4["Rpcrt4.lib<br/>RPC Runtime"]
    end
    
    VcpkgProps --> wxWidgetsLib
    VcpkgProps --> KeystoneLib
    VcpkgProps --> CapstoneLib  
    VcpkgProps --> UnicornLib
    
    wxWidgetsLib --> comctl32
    wxWidgetsLib --> Rpcrt4
```

### Library Integration

The build system automatically handles library linking through vcpkg's integration, with additional manual dependencies specified in the linker settings.

Sources: [QuickAsm/QuickAsm.vcxproj:73-87](), [QuickAsm/QuickAsm.vcxproj:139-167]()

## Source Code Organization

The project source code is organized into logical functional groups using Visual Studio filters, providing clear separation of concerns across the assembly development pipeline.

### File Structure by Category

```mermaid
graph TB
    subgraph "Project Root"
        ProjectFiles["QuickAsm.vcxproj<br/>QuickAsm.vcxproj.filters<br/>QuickAsm.rc"]
    end
    
    subgraph "Core Application"
        AppFiles["App.h / App.cpp<br/>MainFrame.h / MainFrame.cpp<br/>pch.h / pch.cpp"]
    end
    
    subgraph "Assembly Pipeline"
        AssemblerFiles["AssemblerBase.h/cpp<br/>KeystoneAssembler.h/cpp<br/>NasmAssembler.h/cpp"]
        DisassemblerFiles["CapstoneEngine.h/cpp"]
        EmulatorFiles["UnicornEngine.h/cpp"]
    end
    
    subgraph "UI Components"
        ControlFiles["AssemblyEditCtrl.h/cpp<br/>wxHexView.h/cpp<br/>HexViewPanel.h/cpp"]
    end
    
    subgraph "Supporting Systems"
        HelperFiles["Helpers.h/cpp<br/>RegisterInfo.h/cpp<br/>LocalArtProvider.h/cpp"]
        CommonFiles["../common/Trace.c"]
    end
    
    subgraph "Resources"
        ResourceFiles["resource.h<br/>targetver.h<br/>App.ico<br/>Icons/*.ico"]
    end
    
    ProjectFiles --> AppFiles
    AppFiles --> AssemblerFiles
    AppFiles --> DisassemblerFiles
    AppFiles --> EmulatorFiles
    AppFiles --> ControlFiles
    AppFiles --> HelperFiles
    AppFiles --> CommonFiles
    AppFiles --> ResourceFiles
```

### Logical Filter Organization

The project uses Visual Studio filters to organize files by functionality rather than physical directory structure:

| Filter | Purpose | Key Files |
|--------|---------|-----------|
| **Assemblers** | Assembly code generation | `AssemblerBase`, `KeystoneAssembler`, `NasmAssembler` |
| **Disassemblers** | Machine code analysis | `CapstoneEngine` |
| **Emulators** | CPU execution simulation | `UnicornEngine` |
| **Controls** | Custom UI components | `wxHexView` |
| **Helpers** | Utility and support code | `Helpers`, `RegisterInfo`, `LocalArtProvider` |
| **Resource Files** | Visual and metadata resources | Icons, resource definitions |

Sources: [QuickAsm/QuickAsm.vcxproj.filters:1-231]()

## Build Dependencies and Linking

The build process involves multiple stages of dependency resolution, from project references to external library linking.

### Project Reference Structure

```mermaid
graph TB
    subgraph "Build Order Resolution"
        HexViewBuild["1. HexView.vcxproj<br/>Static Library Build<br/>Win32 API Integration"]
        MainAppBuild["2. QuickAsm.vcxproj<br/>Main Application Build<br/>Links HexView.lib"]
    end
    
    subgraph "External Library Resolution"
        vcpkgResolve["vcpkg Dependency Resolution<br/>Static Library Variants"]
        SystemLibs["System Libraries<br/>comctl32.lib, Rpcrt4.lib"]
    end
    
    subgraph "Resource Compilation"
        ResourceComp["Resource Compilation<br/>QuickAsm.rc → .res<br/>Icon Embedding"]
    end
    
    HexViewBuild --> MainAppBuild
    vcpkgResolve --> MainAppBuild
    SystemLibs --> MainAppBuild
    ResourceComp --> MainAppBuild
```

### Precompiled Header Strategy

The build system uses `pch.h` as a precompiled header to improve compilation performance:

- **Creation**: `pch.cpp` creates the precompiled header
- **Usage**: All source files use the precompiled header except external files
- **Exception**: `../common/Trace.c` explicitly disables precompiled headers

Sources: [QuickAsm/QuickAsm.vcxproj:207-211](), [QuickAsm/QuickAsm.vcxproj:192-196]()

## Resource Management

QuickAsm includes extensive visual resources organized into a structured icon system for the user interface.

### Icon Asset Organization

The application includes 25+ icon files organized by functionality:

| Category | Icons | Purpose |
|----------|-------|---------|
| **Architecture** | `8.ico`, `16bit.ico`, `32bit.ico`, `64bit.ico` | CPU architecture indicators |
| **Development** | `asm.ico`, `build.ico`, `binary.ico` | Assembly development workflow |
| **Editing** | `copy.ico`, `cut.ico`, `paste.ico`, `undo.ico`, `redo.ico` | Text editing operations |
| **Debugging** | `breakpoint.ico`, `run.ico`, `stepinto.ico`, `stepover.ico`, `stepout.ico`, `stop.ico` | Debug execution control |
| **Data View** | `Memory.ico`, `registers.ico`, `number-1.ico` through `number-8.ico` | Data representation |

### Resource Compilation Process

```mermaid
graph LR
    subgraph "Resource Pipeline"
        IconFiles["Icon Files<br/>(.ico format)<br/>25+ application icons"]
        ResourceScript["QuickAsm.rc<br/>Resource Script<br/>Icon ID mappings"]
        ResourceCompiler["Resource Compiler<br/>rc.exe"]
        ResourceObject["QuickAsm.res<br/>Compiled Resources"]
        FinalBinary["QuickAsm.exe<br/>Embedded Resources"]
    end
    
    IconFiles --> ResourceScript
    ResourceScript --> ResourceCompiler
    ResourceCompiler --> ResourceObject
    ResourceObject --> FinalBinary
```

The resource compiler uses `$(WXWIN)\include` as an additional include directory for wxWidgets resource integration.

Sources: [QuickAsm/QuickAsm.vcxproj:218-253](), [QuickAsm/QuickAsm.vcxproj:141-171]()

---

# Page: HexView Library

# HexView Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HexView/HexView.cpp](HexView/HexView.cpp)
- [HexView/HexView.h](HexView/HexView.h)
- [HexView/HexView.vcxproj](HexView/HexView.vcxproj)

</details>



## Purpose and Scope

The HexView Library is a separate static library component that provides a sophisticated Win32 hex editor control for binary data visualization and editing. This library implements a complete hex viewing system with features including multi-format display, bookmarks, clipboard operations, drag-and-drop support, and extensive customization options.

For information about the wxWidgets-based hex viewing components that wrap this library, see [Hex Data Viewer](#7.2).

## Architecture Overview

The HexView Library is structured as a standalone Win32 control library that can be embedded in any Windows application. It provides both a low-level message-based API and high-level wrapper functions for common operations.

```mermaid
graph TB
    subgraph "HexView Static Library"
        HexViewControl["HexView Control<br/>Win32 Window Class"]
        HexViewClass["HexView C++ Class<br/>Core Implementation"]
        SequenceEngine["Sequence Engine<br/>Data Management"]
        
        subgraph "Feature Modules"
            Bookmarks["HexViewBoomark.cpp<br/>Bookmark System"]
            Clipboard["HexViewClipboard.cpp<br/>Copy/Paste Operations"]
            Drawing["HexViewDraw.cpp<br/>Rendering Engine"]
            FileOps["HexViewFile.cpp<br/>File I/O Operations"]
            FindOps["HexViewFind.cpp<br/>Search Operations"]
            Highlighting["HexViewHighlight.cpp<br/>Selection System"]
            Input["HexViewKeyboard.cpp<br/>HexViewMouse.cpp<br/>Input Handling"]
            Scrolling["HexViewScroll.cpp<br/>Viewport Management"]
        end
        
        subgraph "OLE Integration"
            DataObject["IDataObject.cpp<br/>Clipboard Data"]
            DropSource["IDropSource.cpp<br/>Drag Source"]
            DropTarget["IDropTarget.cpp<br/>Drop Target"]
            EnumFormat["IEnumFormat.cpp<br/>Format Enumeration"]
            StreamIntf["IStream.cpp<br/>Stream Interface"]
        end
        
        subgraph "Data Layer"
            SeqBuf["seqbuf.cpp<br/>Buffer Management"]
            Sequence["sequence.cpp<br/>Data Sequence"]
            SeqBase["seqbase.h<br/>Base Definitions"]
        end
    end
    
    HexViewControl --> HexViewClass
    HexViewClass --> SequenceEngine
    SequenceEngine --> SeqBuf
    SequenceEngine --> Sequence
    
    HexViewClass --> Bookmarks
    HexViewClass --> Clipboard
    HexViewClass --> Drawing
    HexViewClass --> FileOps
    HexViewClass --> FindOps
    HexViewClass --> Highlighting
    HexViewClass --> Input
    HexViewClass --> Scrolling
    
    Clipboard --> DataObject
    Clipboard --> DropSource
    Clipboard --> DropTarget
    Clipboard --> EnumFormat
    Clipboard --> StreamIntf
```

**Sources:** [HexView/HexView.vcxproj:174-199](), [HexView/HexView.h:17-42](), [HexView/HexView.cpp:68-142]()

## Build Configuration

The HexView Library is configured as a static library with support for both 32-bit and 64-bit architectures:

| Configuration | Platform | Output Type | Runtime Library |
|---------------|----------|-------------|-----------------|
| Debug | Win32/x64 | Static Library | MultiThreadedDebug |
| Release | Win32/x64 | Static Library | MultiThreaded |

Key build settings:
- **SEQUENCE64**: Enables 64-bit file size support (files over 4GB)
- **Language Standard**: C++14
- **Character Set**: Unicode
- **Platform Toolset**: v143 (Visual Studio 2022)

The library includes the `../Common` directory for shared headers and uses static linking for vcpkg dependencies.

**Sources:** [HexView/HexView.vcxproj:28-52](), [HexView/HexView.vcxproj:106-162]()

## Core API Structure

The HexView Library exposes its functionality through multiple API layers:

```mermaid
graph TB
    subgraph "API Layers"
        CApi["C API Functions<br/>InitHexView()<br/>CreateHexView()"]
        MessageApi["Message-Based API<br/>HVM_* Messages<br/>Macro Wrappers"]
        ExportedFuncs["Exported Functions<br/>HexView_SetData()<br/>HexView_GetData()<br/>HexView_SetCurSel()"]
    end
    
    subgraph "Window Class System"
        WndClass["WC_HEXVIEW<br/>\"HexView32\""]
        WndProc["HexViewWndProc<br/>Message Router"]
        HexViewObj["HexView Object<br/>Instance Management"]
    end
    
    subgraph "Data Types"
        SizeType["size_w<br/>64-bit Offset Type"]
        BookmarkType["BOOKMARK<br/>Annotation Structure"]
        HexColType["HEXCOL/ATTR<br/>Color Attributes"]
        FmtParams["HEXFMT_PARAMS<br/>Format Parameters"]
    end
    
    CApi --> WndClass
    MessageApi --> WndProc
    ExportedFuncs --> HexViewObj
    
    WndProc --> HexViewObj
    WndClass --> WndProc
    
    HexViewObj --> SizeType
    HexViewObj --> BookmarkType
    HexViewObj --> HexColType
    HexViewObj --> FmtParams
```

**Sources:** [HexView/HexView.h:31-37](), [HexView/HexView.h:257-327](), [HexView/HexView.cpp:1058-1082]()

### Control Styles and Configuration

The library supports extensive customization through style flags:

```mermaid
graph LR
    subgraph "Display Formats"
        HexFormat["HVS_FORMAT_HEX<br/>Hexadecimal"]
        DecFormat["HVS_FORMAT_DEC<br/>Decimal"]
        OctFormat["HVS_FORMAT_OCT<br/>Octal"]
        BinFormat["HVS_FORMAT_BIN<br/>Binary"]
    end
    
    subgraph "Address Styles"
        AddrHex["HVS_ADDR_HEX<br/>Hex Addresses"]
        AddrDec["HVS_ADDR_DEC<br/>Decimal Addresses"]
        AddrInvis["HVS_ADDR_INVISIBLE<br/>Hidden Addresses"]
        AddrColon["HVS_ADDR_ENDCOLON<br/>Address Colon"]
    end
    
    subgraph "ASCII Column"
        AsciiVis["HVS_ASCII_VISIBLE<br/>Show ASCII"]
        AsciiCtrl["HVS_ASCII_SHOWCTRLS<br/>Show Control Chars"]
        AsciiExt["HVS_ASCII_SHOWEXTD<br/>Show Extended Chars"]
        AsciiInvis["HVS_ASCII_INVISIBLE<br/>Hide ASCII"]
    end
    
    subgraph "Editing Features"
        ReadOnly["HVMODE_READONLY<br/>Read-Only Mode"]
        Insert["HVMODE_INSERT<br/>Insert Mode"]
        Overwrite["HVMODE_OVERWRITE<br/>Overwrite Mode"]
        DragDrop["HVS_ENABLEDRAGDROP<br/>Drag & Drop"]
    end
```

**Sources:** [HexView/HexView.h:104-176](), [HexView/HexView.h:172-176]()

## Message-Based API

The control communicates through Windows messages, with over 60 defined message types:

| Message Category | Key Messages | Purpose |
|------------------|--------------|---------|
| **Data Access** | `HVM_SETDATACUR`, `HVM_GETDATACUR` | Read/write data at cursor |
| **Navigation** | `HVM_SETCURPOS`, `HVM_GETCURPOS` | Cursor positioning |
| **Selection** | `HVM_SETSELSTART`, `HVM_GETSELSIZE` | Selection management |
| **File Operations** | `HVM_OPENFILE`, `HVM_SAVEFILE` | File I/O operations |
| **Search** | `HVM_FINDINIT`, `HVM_FINDNEXT` | Search functionality |
| **Bookmarks** | `HVM_ADDBOOKMARK`, `HVM_ENUMBOOKMARK` | Bookmark management |
| **Styling** | `HVM_SETSTYLE`, `HVM_SETCOLOR` | Visual customization |

**Sources:** [HexView/HexView.h:257-327](), [HexView/HexView.cpp:793-1051]()

## Integration with QuickAsm

The HexView Library integrates with the main QuickAsm application through wrapper components:

```mermaid
graph TB
    subgraph "QuickAsm Application"
        MainFrame["MainFrame<br/>Central Orchestrator"]
        HexViewPanel["HexViewPanel<br/>wxWidgets Wrapper"]
        wxHexView["wxHexView<br/>Custom Control"]
    end
    
    subgraph "HexView Static Library"
        HexViewLib["HexView Library<br/>Static Link"]
        HexViewControl["HexView32 Control<br/>Win32 Window"]
        HexViewImpl["HexView Implementation<br/>Core Logic"]
    end
    
    subgraph "Data Sources"
        MemoryData["Memory Data<br/>From Unicorn Engine"]
        AssemblyOutput["Assembly Output<br/>From Assemblers"]
        FileData["File Data<br/>Direct File Access"]
    end
    
    MainFrame --> HexViewPanel
    HexViewPanel --> wxHexView
    wxHexView --> HexViewLib
    HexViewLib --> HexViewControl
    HexViewControl --> HexViewImpl
    
    MemoryData --> HexViewImpl
    AssemblyOutput --> HexViewImpl
    FileData --> HexViewImpl
```

**Sources:** [HexView/HexView.vcxproj:29](), [HexView/HexView.h:39-40](), [HexView/HexView.cpp:1098-1104]()

## Key Features and Capabilities

### Data Management

The library supports multiple data sources and formats:

- **64-bit File Support**: Handles files over 4GB when `SEQUENCE64` is defined
- **Memory Buffers**: Direct buffer viewing with `HVM_INITBUF` and `HVM_INITBUF_SHARED`
- **File Mapping**: Efficient large file handling with memory mapping
- **Undo/Redo**: Complete edit history with `HVM_UNDO` and `HVM_REDO`

### Display Capabilities

Advanced visualization features:

- **Multiple Formats**: Hex, decimal, octal, and binary display modes
- **Configurable Grouping**: 1, 2, 4, or 8-byte column grouping
- **Endianness Support**: Little-endian and big-endian display
- **Color Customization**: 25 configurable color elements
- **Font Control**: Configurable font and spacing

### Editing Operations

Comprehensive editing support:

- **Insert/Overwrite Modes**: Flexible editing behavior
- **Selection Management**: Range selection with multiple selection types
- **Clipboard Integration**: Copy/paste with multiple formats
- **Drag-and-Drop**: OLE drag-and-drop with file support
- **Search and Replace**: Pattern searching with progress feedback

### Bookmark System

Rich annotation capabilities:

- **Persistent Bookmarks**: Saved with optional persistence
- **Color Coding**: Custom foreground and background colors
- **Text Annotations**: Title and description text
- **Enumeration API**: Bookmark iteration and management

**Sources:** [HexView/HexView.h:49-53](), [HexView/HexView.h:79-95](), [HexView/HexView.h:181-194](), [HexView/HexView.cpp:143-182]()

---

# Page: Supporting Utilities

# Supporting Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [QuickAsm/Helpers.cpp](QuickAsm/Helpers.cpp)
- [x64Types/dllmain.cpp](x64Types/dllmain.cpp)
- [x64Types/x64Types.vcxproj](x64Types/x64Types.vcxproj)
- [x64Types/x64Types.vcxproj.filters](x64Types/x64Types.vcxproj.filters)

</details>



This document covers the utility functions, helper classes, and supporting type definitions that provide common functionality across the QuickAsm application. These utilities include file operations, CPU state formatting, and x86/x64 architecture type definitions.

For information about the main application framework, see [Core Application Framework](#4). For details about CPU emulation and register management, see [Emulation and Debugging](#6).

## Overview

The supporting utilities in QuickAsm consist of two main components:

1. **Helpers** - A collection of static utility functions for file operations, register formatting, and CPU state display
2. **x64Types** - A separate DLL providing x86/x64 architecture type definitions and constants

These utilities are designed to be shared across multiple components of the application, providing consistent functionality for common operations.

## Helpers Utility Functions

The `Helpers` class provides static utility functions used throughout the QuickAsm application. These functions handle file operations, register type conversions, and CPU state formatting.

### File Operations

The Helpers class provides fundamental file system operations:

| Function | Purpose | Return Type |
|----------|---------|-------------|
| `GetTempFilePath()` | Creates a temporary file path | `std::wstring` |
| `ReadFileContents()` | Reads entire file into memory | `std::vector<BYTE>` |

The `GetTempFilePath()` function [QuickAsm/Helpers.cpp:5-10]() uses Windows API calls to generate unique temporary file names, while `ReadFileContents()` [QuickAsm/Helpers.cpp:12-22]() provides a simple interface for loading binary file data.

### Register and CPU State Formatting

The Helpers class provides string conversion functions for displaying CPU state information:

| Function | Purpose | Input Type |
|----------|---------|------------|
| `RegisterTypeToString()` | Converts register type enum to display string | `RegisterType` |
| `CPUFlagsToString()` | Formats CPU flags register for display | `uint32_t` |
| `CR0ToString()` | Formats CR0 control register bits | `uint64_t` |

The `RegisterTypeToString()` function [QuickAsm/Helpers.cpp:24-43]() maps register type enumerations to human-readable strings like "General", "Segment", "SSE", etc. The `CPUFlagsToString()` function [QuickAsm/Helpers.cpp:45-72]() decodes individual flag bits (Carry, Parity, Zero, Sign, etc.) and the IOPL field into a readable format.

Sources: [QuickAsm/Helpers.cpp:1-98]()

## x64Types Architecture Definitions

The x64Types project is a separate DLL that provides architecture-specific type definitions and constants for x86/x64 processors. This DLL is configured as a data-only library with no entry point.

### Project Configuration

The x64Types DLL uses the following key configuration settings:

- **Configuration Type**: DynamicLibrary [x64Types/x64Types.vcxproj:30]()
- **No Entry Point**: true [x64Types/x64Types.vcxproj:87]()
- **Character Set**: Unicode [x64Types/x64Types.vcxproj:33]()

This configuration creates a DLL that primarily serves as a container for type definitions and constants rather than executable code.

### Architecture Integration

```mermaid
graph TB
    subgraph "Supporting Utilities"
        Helpers["Helpers Class<br/>Static Utility Functions"]
        x64TypesDLL["x64Types.dll<br/>Architecture Definitions"]
        x64TypesHeader["x64Types.h<br/>Type Definitions"]
    end
    
    subgraph "Core Components"
        MainFrame["MainFrame<br/>Central Orchestrator"]
        UnicornEngine["UnicornEngine<br/>CPU Emulator"]
        RegisterInfo["RegisterInfo<br/>Register Display"]
    end
    
    subgraph "Utility Functions"
        GetTempFilePath["GetTempFilePath()<br/>Temporary File Creation"]
        ReadFileContents["ReadFileContents()<br/>File Reading"]
        RegisterTypeToString["RegisterTypeToString()<br/>Type Formatting"]
        CPUFlagsToString["CPUFlagsToString()<br/>Flag Formatting"]
        CR0ToString["CR0ToString()<br/>Control Register Formatting"]
    end
    
    MainFrame --> Helpers
    UnicornEngine --> x64TypesDLL
    RegisterInfo --> x64TypesDLL
    
    Helpers --> GetTempFilePath
    Helpers --> ReadFileContents
    Helpers --> RegisterTypeToString
    Helpers --> CPUFlagsToString
    Helpers --> CR0ToString
    
    x64TypesHeader --> x64TypesDLL
```

Sources: [QuickAsm/Helpers.cpp:1-98](), [x64Types/x64Types.vcxproj:1-165]()

## Data Flow and Usage Patterns

The supporting utilities follow a consistent pattern of providing shared functionality to higher-level components:

```mermaid
flowchart TD
    subgraph "Application Components"
        MainFrame["MainFrame"]
        UnicornEngine["UnicornEngine"]
        RegisterInfo["RegisterInfo"]
        AssemblerBase["AssemblerBase"]
    end
    
    subgraph "Utility Operations"
        FileOps["File Operations<br/>GetTempFilePath()<br/>ReadFileContents()"]
        RegisterFormatting["Register Formatting<br/>RegisterTypeToString()<br/>CPUFlagsToString()<br/>CR0ToString()"]
        ArchTypes["Architecture Types<br/>RegisterType<br/>CPU Constants"]
    end
    
    MainFrame --> FileOps
    MainFrame --> RegisterFormatting
    
    UnicornEngine --> ArchTypes
    UnicornEngine --> RegisterFormatting
    
    RegisterInfo --> ArchTypes
    RegisterInfo --> RegisterFormatting
    
    AssemblerBase --> FileOps
    
    FileOps --> TempFiles["Temporary Files<br/>Assembly Output"]
    RegisterFormatting --> DisplayStrings["Human-Readable<br/>CPU State"]
    ArchTypes --> TypeSafety["Type-Safe<br/>Architecture Abstraction"]
```

Sources: [QuickAsm/Helpers.cpp:3](), [QuickAsm/Helpers.cpp:24-97]()

## Function Reference

### File Utility Functions

| Function Signature | Description |
|-------------------|-------------|
| `std::wstring GetTempFilePath(PCWSTR name)` | Generates unique temporary file path using Windows API |
| `std::vector<BYTE> ReadFileContents(PCWSTR path)` | Reads entire file contents into byte vector |

### Formatting Functions

| Function Signature | Description |
|-------------------|-------------|
| `PCWSTR RegisterTypeToString(RegisterType type)` | Maps register type enum to display string |
| `wxString CPUFlagsToString(uint32_t value)` | Decodes CPU flags register into readable format |
| `wxString CR0ToString(uint64_t value)` | Formats CR0 control register bits |

### Register Type Mappings

The `RegisterTypeToString()` function supports the following register categories:

- **General**: General-purpose registers (EAX, EBX, etc.)
- **Segment**: Segment registers (CS, DS, ES, etc.)
- **Special**: Special-purpose registers
- **Float**: Floating-point registers
- **SSE**: SSE/AVX registers
- **Control**: Control registers (CR0, CR3, etc.)
- **Descriptor**: Descriptor table registers

Sources: [QuickAsm/Helpers.cpp:24-43]()

## Build Integration

The supporting utilities are integrated into the build system as follows:

- **Helpers**: Compiled directly into the main QuickAsm application
- **x64Types**: Built as a separate DLL and linked at runtime

The x64Types project is configured with precompiled headers [x64Types/x64Types.vcxproj:79]() and uses the Visual Studio 2022 toolset [x64Types/x64Types.vcxproj:32]() for consistency with the main application.

Sources: [x64Types/x64Types.vcxproj:1-165](), [x64Types/x64Types.vcxproj.filters:1-33]()