<!-- source: DeepWiki mcp.deepwiki.com · repo google/binexport · page 4 Disassembler Integration · fetched 2026-11-16 -->

# Disassembler Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [cmake/BinExportDeps.cmake](cmake/BinExportDeps.cmake)
- [ida/CMakeLists.txt](ida/CMakeLists.txt)
- [java/ghidra_scripts/BinExport.java](java/ghidra_scripts/BinExport.java)

</details>



This page provides an overview of how BinExport integrates with different disassemblers to extract and transform binary analysis data into the unified BinExport format. The integration architecture allows BinExport to support multiple disassemblers while maintaining a consistent data model and output format.

For specific integration details of individual disassemblers, see:
- [IDA Pro Plugin](#4.1)
- [Binary Ninja Plugin](#4.2)
- [Ghidra Plugin](#4.3)

## Integration Architecture

BinExport's architecture is designed to accommodate different disassembler platforms through a plugin-based approach. Each supported disassembler has a dedicated plugin or extension that interfaces with the disassembler's API to extract binary analysis data and convert it to the common BinExport format.

```mermaid
graph TB
    subgraph "Disassemblers"
        IDA["IDA Pro"]
        BN["Binary Ninja"]
        Ghidra["Ghidra"]
    end
    
    subgraph "Plugins"
        IDAPlugin["IDA Plugin<br>(C++)"]
        BNPlugin["Binary Ninja Plugin<br>(C++)"]
        GhidraPlugin["Ghidra Plugin<br>(Java)"]
    end
    
    subgraph "Core Libraries"
        CoreLib["binexport_core"]
        SharedLib["binexport_shared"]
    end
    
    subgraph "Output"
        BinExport[".BinExport File<br>(Protocol Buffer)"]
    end
    
    IDA --> IDAPlugin
    BN --> BNPlugin
    Ghidra --> GhidraPlugin
    
    IDAPlugin --> CoreLib
    BNPlugin --> CoreLib
    
    CoreLib --> BinExport
    SharedLib --> CoreLib
    GhidraPlugin --> BinExport
```

Sources: [CMakeLists.txt:280-287](), [java/ghidra_scripts/BinExport.java:16-37]()

## Common Components and Data Flow

Regardless of the disassembler, the integration follows a common pattern for extracting and processing disassembly data:

```mermaid
flowchart TD
    subgraph "Disassembler-Specific"
        DisAPI["Disassembler API"]
        PluginInit["Plugin Initialization"]
        DataExtraction["Extract Disassembly Data"]
    end
    
    subgraph "Common Processing"
        EntryPoints["Entry Point Collection"]
        FlowAnalysis["Flow Analysis"]
        CallGraphConstruction["Call Graph Construction"]
        BinExport2Writer["BinExport2Writer"]
    end
    
    subgraph "Output"
        ProtoBuf["Protocol Buffer Serialization"]
        OutputFile[".BinExport File"]
    end
    
    DisAPI --> PluginInit
    PluginInit --> DataExtraction
    DataExtraction --> EntryPoints
    EntryPoints --> FlowAnalysis
    FlowAnalysis --> CallGraphConstruction
    CallGraphConstruction --> BinExport2Writer
    BinExport2Writer --> ProtoBuf
    ProtoBuf --> OutputFile
```

Sources: [CMakeLists.txt:221-262](), [ida/CMakeLists.txt:36-52]()

## Core Data Model

All disassembler integrations map their native data structures to BinExport's core data model, which includes:

| Component | Description | Relevant Classes |
|-----------|-------------|-----------------|
| Instructions | Disassembled machine code instructions | `Instruction`, `Expression`, `Operand` |
| Basic Blocks | Sequences of instructions with a single entry and exit point | `BasicBlock` |
| Functions | Named collections of basic blocks | `Function` |
| Flow Graphs | Control flow within functions | `FlowGraph`, `Edge` |
| Call Graphs | Relationships between functions | `CallGraph` |
| References | Cross-references between addresses | `AddressReferences` |
| Comments | User annotations | `Comment` |

Sources: [CMakeLists.txt:222-262]()

## Disassembler-Specific Integration

Each disassembler requires specific handling due to differences in APIs, data models, and programming languages:

```mermaid
classDiagram
    class DisassemblerIntegration {
        +ExtractData()
        +MapToCommonModel()
        +ExportToProtobuf()
    }
    
    class IDAProIntegration {
        +ParseInstructionIdaMetaPc()
        +ExportIdb()
        +ResolveNames()
    }
    
    class BinaryNinjaIntegration {
        +ParseInstructionBinaryNinja()
        +ExportBinaryView()
    }
    
    class GhidraIntegration {
        +BinExport2Builder
        +MapGhidraAddresses()
        +TranslateInstructions()
    }
    
    DisassemblerIntegration <|-- IDAProIntegration
    DisassemblerIntegration <|-- BinaryNinjaIntegration
    DisassemblerIntegration <|-- GhidraIntegration
```

Sources: [ida/CMakeLists.txt:16-29](), [CMakeLists.txt:280-287](), [java/ghidra_scripts/BinExport.java:94-107]()

### IDA Pro Integration

The IDA Pro plugin is implemented in C++ and hooks into IDA's SDK. It supports multiple processor architectures and handles IDA-specific data structures.

Key components:
- Architecture-specific instruction parsing (ARM, MIPS, PPC, x86/x64)
- IDB database export functionality
- Name resolution for function and variable names

Sources: [ida/CMakeLists.txt:36-52]()

### Binary Ninja Integration

The Binary Ninja plugin is also implemented in C++ and interfaces with Binary Ninja's API to extract disassembly information.

Key components:
- Binary Ninja instruction parsing
- BinaryView export functionality

Sources: [CMakeLists.txt:285-287]()

### Ghidra Integration

Unlike the other plugins, Ghidra integration is implemented in Java using Ghidra's scripting API.

Key components:
- `BinExport2Builder` class for constructing the export format
- Optional IDA Pro compatibility features:
  - Address offset adjustment
  - Mnemonic remapping
  - Namespace handling for function names

Sources: [java/ghidra_scripts/BinExport.java:94-115]()

## Data Transformation Process

The transformation of disassembler-specific data into the BinExport format follows these steps:

```mermaid
flowchart LR
    subgraph "Input"
        DisassemblerData["Disassembler Data"]
    end
    
    subgraph "Processing"
        direction TB
        InstructionParsing["Instruction Parsing"]
        BasicBlockConstruction["Basic Block Construction"]
        FunctionRecognition["Function Recognition"]
        FlowGraphAnalysis["Flow Graph Analysis"]
        CallGraphConstruction["Call Graph Construction"]
    end
    
    subgraph "Output"
        BinExport2Writer["BinExport2Writer"]
        ProtoBuf["Protocol Buffer"]
        ExportFile[".BinExport File"]
    end
    
    DisassemblerData --> InstructionParsing
    InstructionParsing --> BasicBlockConstruction
    BasicBlockConstruction --> FunctionRecognition
    FunctionRecognition --> FlowGraphAnalysis
    FlowGraphAnalysis --> CallGraphConstruction
    CallGraphConstruction --> BinExport2Writer
    BinExport2Writer --> ProtoBuf
    ProtoBuf --> ExportFile
```

Sources: [CMakeLists.txt:227-257](), [binexport2_writer.cc]()

## Configuration and Build System Integration

Each disassembler integration is configured in the build system to allow selective building of plugins:

```mermaid
flowchart TD
    subgraph "CMake Configuration"
        CMakeOptions["BinExportOptions.cmake"]
        CMakeDeps["BinExportDeps.cmake"]
    end
    
    subgraph "Integration Controls"
        IDAOption["BINEXPORT_ENABLE_IDAPRO"]
        BNOption["BINEXPORT_ENABLE_BINARYNINJA"]
        GhidraOption["Java/Gradle Build"]
    end
    
    subgraph "Build Outputs"
        IDAPlugin["IDA Pro Plugin (.so/.dll/.dylib)"]
        BNPlugin["Binary Ninja Plugin (.so/.dll/.dylib)"]
        GhidraPlugin["Ghidra Plugin (.jar)"]
    end
    
    CMakeOptions --> IDAOption
    CMakeOptions --> BNOption
    
    IDAOption -- "ON" --> IDAPlugin
    IDAOption -- "OFF" --> DisableIDA["IDA Plugin Disabled"]
    
    BNOption -- "ON" --> BNPlugin
    BNOption -- "OFF" --> DisableBN["Binary Ninja Plugin Disabled"]
    
    GhidraOption --> GhidraPlugin
```

Sources: [CMakeLists.txt:87-92](), [CMakeLists.txt:280-287](), [cmake/BinExportDeps.cmake:103-143]()

## Plugin Naming Conventions

BinExport plugins follow a consistent naming convention that includes the major version number:

| Disassembler | Plugin Name Format | Example |
|--------------|-------------------|---------|
| IDA Pro | `binexport<version>_ida` | `binexport12_ida.dll` |
| IDA Pro (64-bit) | `binexport<version>_ida64` | `binexport12_ida64.dll` |
| Binary Ninja | `binexport<version>_binaryninja` | `binexport12_binaryninja.dll` |
| Ghidra | `BinExport.jar` | `BinExport.jar` |

Sources: [CMakeLists.txt:87-92](), [java/ghidra_scripts/BinExport.java:40]()

## Dependencies

The disassembler integrations rely on several external dependencies:

| Dependency | Purpose | Used By |
|------------|---------|---------|
| IDA SDK | IDA Pro API access | IDA Pro plugin |
| Binary Ninja API | Binary Ninja API access | Binary Ninja plugin |
| Ghidra API | Ghidra API access | Ghidra plugin |
| Protocol Buffers | Serialization format | All plugins |
| Abseil | Modern C++ utilities | C++ plugins |
| Boost | Additional C++ utilities | C++ plugins |

Sources: [cmake/BinExportDeps.cmake:52-156]()

## Summary

BinExport's disassembler integration architecture provides a flexible framework for supporting multiple disassemblers while maintaining a consistent data model and output format. Each integration adapts to the specific disassembler's API and data structures, but follows a common pattern for extracting, processing, and exporting binary analysis data.

For more detailed information on the core data model used by BinExport, see [Data Model](#3).

---

