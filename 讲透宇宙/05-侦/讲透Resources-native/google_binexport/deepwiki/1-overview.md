<!-- source: DeepWiki mcp.deepwiki.com · repo google/binexport · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [cmake/BinExportDeps.cmake](cmake/BinExportDeps.cmake)
- [ida/CMakeLists.txt](ida/CMakeLists.txt)
- [java/ghidra_scripts/BinExport.java](java/ghidra_scripts/BinExport.java)

</details>



BinExport is a framework for exporting disassembly data from multiple disassemblers into a common format used for binary analysis. It serves as the exporter component of [BinDiff](https://www.zynamics.com/software.html), providing plugins for IDA Pro, Binary Ninja, and Ghidra that convert disassembly information into a standardized Protocol Buffer format. For detailed information about installing BinExport plugins, see [Installation](#1.2).

## Purpose and Scope

BinExport enables cross-disassembler binary analysis by:

1. Extracting disassembled code, functions, basic blocks, and references
2. Converting architecture-specific instructions to a normalized representation
3. Generating Protocol Buffer files (.BinExport) for use with binary diffing tools
4. Supporting consistent binary analysis across different disassembly platforms

Sources: [README.md:25-36]()

## High-Level Architecture

```mermaid
graph TD
    subgraph "Core Libraries"
        binexport_core["binexport_core Library"]
        binexport_reader["binexport_reader Library"]
        binexport_shared["binexport_shared Library"]
    end
    
    subgraph "Disassembler Plugins"
        ida_plugin["IDA Pro Plugin\nida/main_plugin.cc"]
        bn_plugin["Binary Ninja Plugin\nbinaryninja/main_plugin.cc"]
        ghidra_plugin["Ghidra Plugin\njava/ghidra_scripts/BinExport.java"]
    end
    
    subgraph "Tools"
        binexport2dump["binexport2dump Tool"]
    end
    
    subgraph "Data Format"
        proto["BinExport2 Protobuf Format\nbinexport2.proto"]
    end
    
    binexport_core --> ida_plugin
    binexport_core --> bn_plugin
    binexport_shared --> binexport_core
    binexport_shared --> binexport_reader
    
    ida_plugin --> proto
    bn_plugin --> proto
    ghidra_plugin --> proto
    
    binexport_reader --> binexport2dump
    
    proto -.-> binexport_reader
```

BinExport is organized into three main library components:
- `binexport_shared`: Common utilities and base functionality
- `binexport_core`: Core data model and export functionality
- `binexport_reader`: Library for reading and processing BinExport files

These libraries support plugins for multiple disassemblers and tools that operate on the BinExport format.

Sources: [CMakeLists.txt:121-144](), [CMakeLists.txt:222-277](), [CMakeLists.txt:290-305]()

## Disassembler Integration

```mermaid
graph TB
    subgraph "Disassemblers"
        IDA["IDA Pro"]
        BN["Binary Ninja"]
        Ghidra["Ghidra"]
    end
    
    subgraph "Plugins"
        IDAPlugin["`IDA Plugin
        - ParseInstructionIdaMetaPc
        - ExportIdb
        - Names resolution`"]
        
        BNPlugin["`Binary Ninja Plugin
        - ParseInstructionBinaryNinja
        - ExportBinaryView`"]
        
        GhidraPlugin["`Ghidra Plugin
        - BinExport2Builder
        - Java implementation`"]
    end
    
    subgraph "Common Export Process"
        FlowAnalysis["Flow Graph Analysis"]
        CallGraphAnalysis["Call Graph Analysis"]
        Writer["BinExport2Writer"]
    end
    
    BinExport[".BinExport File Format"]
    
    IDA --> IDAPlugin
    BN --> BNPlugin
    Ghidra --> GhidraPlugin
    
    IDAPlugin --> FlowAnalysis
    BNPlugin --> FlowAnalysis
    GhidraPlugin --> FlowAnalysis
    
    FlowAnalysis --> CallGraphAnalysis
    CallGraphAnalysis --> Writer
    Writer --> BinExport
```

BinExport integrates with three major disassemblers:

1. **IDA Pro**: Native C++ plugin with specialized parsers for different architectures (x86/x64, ARM, MIPS, PowerPC, Dalvik)
2. **Binary Ninja**: Native C++ plugin using Binary Ninja's API
3. **Ghidra**: Java-based extension using Ghidra's API

Each plugin extracts disassembly data from its host platform and converts it to the common BinExport format.

Sources: [ida/CMakeLists.txt:36-52](), [java/ghidra_scripts/BinExport.java:37-117]()

## Data Model and Flow

```mermaid
classDiagram
    class BinExport2 {
        Meta meta_information
        Expression[] expression
        Operand[] operand
        Instruction[] instruction
        BasicBlock[] basic_block
        FlowGraph[] flow_graph
        CallGraph call_graph
    }
    
    class Instruction {
        Address address
        string mnemonic
        Operands operands
        uint32_t flags
    }
    
    class FlowGraph {
        Function[] functions
        FlowGraphEdge[] edges
    }
    
    class CallGraph {
        Functions functions
        Edges edges
        Comments comments
    }
    
    class Function {
        Address entry_point
        BasicBlock[] basic_blocks
        FlowGraphEdge[] edges
        string name
    }
    
    class BasicBlock {
        Instruction[] instructions
        Address entry_point
    }
    
    BinExport2 -- Expression
    BinExport2 -- Operand
    BinExport2 -- Instruction
    BinExport2 -- BasicBlock
    BinExport2 -- FlowGraph
    BinExport2 -- CallGraph
    
    CallGraph -- Function
    FlowGraph -- Function
    Function -- BasicBlock
    BasicBlock -- Instruction
```

BinExport uses a hierarchical data model to represent disassembled code. The main components are:

- **Instructions**: Individual assembly instructions with address, mnemonic, and operands
- **Basic Blocks**: Sequences of instructions with a single entry and exit point
- **Functions**: Collections of basic blocks with defined entry points
- **Flow Graphs**: Control flow representations of functions and their connections
- **Call Graphs**: Higher-level view of function calls

The data is organized into a Protocol Buffer format defined in `binexport2.proto`.

Sources: [CMakeLists.txt:222-262]()

## Data Flow Through the System

```mermaid
flowchart TD
    subgraph "Input Sources"
        IDA["IDA Pro Database (.idb/.i64)"]
        BN["Binary Ninja Database"]
        Ghidra["Ghidra Program"]
    end
    
    subgraph "Analysis"
        EntryPoints["Entry Points Collection"]
        FlowAnalysis["Flow Analysis\nInstructions, Basic Blocks, Functions"]
        CallGraph["Call Graph Construction"]
    end
    
    subgraph "Data Transformation"
        BinExport2Writer["BinExport2Writer\nExpressions, Operands, Instructions\nBasic Blocks, Flow/Call Graphs"]
        Protobuf["Protocol Buffer Serialization"]
    end
    
    subgraph "Output"
        BinExportFile[".BinExport File"]
        TextDump["Text Dump (.txt)\n(IDA only)"]
        Statistics["Statistics (.statistics)\n(IDA only)"]
    end
    
    subgraph "Consumers"
        BinDiff["BinDiff Tool"]
        Reader["binexport_reader"]
        DumpTool["binexport2dump"]
    end
    
    IDA --> EntryPoints
    BN --> EntryPoints
    Ghidra --> EntryPoints
    
    EntryPoints --> FlowAnalysis
    FlowAnalysis --> CallGraph
    CallGraph --> BinExport2Writer
    
    BinExport2Writer --> Protobuf
    Protobuf --> BinExportFile
    BinExport2Writer --> TextDump
    BinExport2Writer --> Statistics
    
    BinExportFile --> BinDiff
    BinExportFile --> Reader
    Reader --> DumpTool
```

The data flow through BinExport follows these steps:

1. **Input Processing**: The disassembler plugin extracts raw disassembly information
2. **Analysis**: Entry points are identified, and flow analysis creates control flow graphs
3. **Transformation**: Data is converted to BinExport format via `BinExport2Writer`
4. **Serialization**: Protocol Buffers serialize the data into a `.BinExport` file
5. **Consumption**: Tools like BinDiff or binexport2dump read and process the data

Sources: [CMakeLists.txt:221-263](), [java/ghidra_scripts/BinExport.java:95-108]()

## Supported Features

The following table summarizes the features supported by BinExport across different disassemblers:

| Feature | IDA Pro | Binary Ninja | Ghidra |
|---------|---------|--------------|--------|
| Basic instruction export | ✓ | ✓ | ✓ |
| Function detection | ✓ | ✓ | ✓ |
| Comment export | ✓ | ✓ | ✓ |
| Call graph export | ✓ | ✓ | ✓ |
| Statistics generation | ✓ | - | - |
| Text dump export | ✓ | - | - |
| IDA Pro compatibility options | N/A | - | ✓ |
| Multiple architectures support | ✓ | ✓ | ✓ |

Sources: [README.md:112-117](), [java/ghidra_scripts/BinExport.java:66-73]()

## Build System

BinExport uses CMake as its build system, supporting Linux, macOS, and Windows platforms. The build structure is organized around the following components:

```mermaid
graph LR
    subgraph "CMake Configuration"
        CMakeLists["Root CMakeLists.txt"]
        BinExportDeps["cmake/BinExportDeps.cmake"]
        FindIdaSdk["cmake/FindIdaSdk.cmake"]
        CompileOptions["cmake/CompileOptions.cmake"]
        idaCMake["ida/CMakeLists.txt"]
    end
    
    subgraph "Dependencies"
        Protobuf["Protocol Buffers"]
        Abseil["Abseil C++ Libraries"]
        Boost["Boost Libraries"]
        BN["Binary Ninja API"]
        IdaSdk["IDA SDK"]
    end
    
    CMakeLists --> BinExportDeps
    CMakeLists --> FindIdaSdk
    
    BinExportDeps --> Protobuf
    BinExportDeps --> Abseil
    BinExportDeps --> Boost
    BinExportDeps --> BN
    FindIdaSdk --> IdaSdk
```

The build system automatically downloads and configures dependencies including:
- Protocol Buffers (v3.14+)
- Abseil C++ libraries
- Binary Ninja API (when enabled)
- GoogleTest (for testing)

IDA SDK must be provided separately when building the IDA Pro plugin.

Sources: [CMakeLists.txt:15-29](), [cmake/BinExportDeps.cmake:51-156](), [README.md:235-245]()

## Cross-platform Support

BinExport supports multiple platforms with specialized build processes:

| Platform | Compiler Requirements | Build System |
|----------|------------------------|--------------|
| Linux    | GCC 9+ or recent Clang | CMake with optional Ninja |
| macOS    | Xcode 15.1 recommended | CMake with optional Ninja/XCode |
| Windows  | Visual Studio 2019+    | CMake with Visual Studio generator |

For detailed build instructions for each platform, see the [Build System](#2) wiki page.

Sources: [README.md:242-246](), [README.md:250-470]()

---

