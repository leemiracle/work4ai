<!-- source: DeepWiki mcp.deepwiki.com · repo zodiacon/QuickAsm · page 5 Assembly System · fetched 2026-11-16 -->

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

